// SPDX-License-Identifier: GPL-2.0-or-later
// The restore vendor: a creature with npc flag 0x40000000 sells back, at their buy price, the items a player has destroyed.
// A destroyed item is kept 30 days in `character_destroyed_items` (rare or better, or one that starts a quest).
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Database/DatabaseEnv.h"
#include "World.h"
#include "Chat.h"
#include "Language.h"

#include <memory>
#include <sstream>
#include <unordered_set>

namespace
{
    constexpr uint32 NPC_FLAG_ITEM_RESTORE = 0x40000000;
    constexpr uint32 KEEP_SECONDS = 30 * DAY;

    // items a loot table gives only to a player on the quest: never restored
    std::unordered_set<uint32> g_questItems;

    bool Restorable(ItemPrototype const* proto)
    {
        if (proto->Duration || g_questItems.count(proto->ItemId))
            return false;
        for (auto const& spell : proto->Spells)
            if (spell.SpellId && spell.SpellCharges > 0)
                return false;
        return true;
    }

    class ItemRestoreWorld : public WorldScript
    {
    public:
        ItemRestoreWorld() : WorldScript("mod_item_restore_world", { WORLDHOOK_ON_STARTUP }) {}
        void OnStartup() override
        {
            g_questItems.clear();
            static char const* const lootTables[] = { "creature_loot_template", "disenchant_loot_template", "fishing_loot_template",
                "gameobject_loot_template", "item_loot_template", "mail_loot_template", "pickpocketing_loot_template",
                "reference_loot_template", "skinning_loot_template" };
            for (char const* table : lootTables)
            {
                std::unique_ptr<QueryResult> result(WorldDatabase.PQuery("SELECT DISTINCT `item` FROM `%s` WHERE `ChanceOrQuestChance` < 0 AND `mincountOrRef` > 0", table));
                if (!result)
                    continue;
                do
                    g_questItems.insert(result->Fetch()[0].GetUInt32());
                while (result->NextRow());
            }
            CharacterDatabase.PExecute("DELETE FROM `character_destroyed_items` WHERE (`time` + %u) < " UI64FMTD, KEEP_SECONDS, uint64(sWorld.GetGameTime()));
        }
    };

    class ItemRestorePlayer : public PlayerScript
    {
    public:
        ItemRestorePlayer() : PlayerScript("mod_item_restore_player", { PLAYERHOOK_ON_DESTROY_ITEM_REQUEST,
            PLAYERHOOK_CAN_LIST_VENDOR_INVENTORY, PLAYERHOOK_CAN_BUY_FROM_VENDOR, PLAYERHOOK_ON_SEE_NPC_FLAGS, PLAYERHOOK_ON_DELETE }) {}

        void OnDestroyItemRequest(Player* player, Item* item, uint32 count) override
        {
            ItemPrototype const* proto = item->GetProto();
            if (!Restorable(proto) || proto->DisplayInfoID == 33537)        // Signet Ring of the Bronze Dragonflight
                return;
            if (count > item->GetCount() || proto->Map || proto->Area || (proto->Quality < ITEM_QUALITY_RARE && !proto->StartQuest))
                return;
            CharacterDatabase.PExecute("INSERT INTO `character_destroyed_items` (`player_guid`, `item_entry`, `stack_count`, `time`) VALUES (%u, %u, %u, " UI64FMTD ")",
                player->GetGUIDLow(), proto->ItemId, count ? count : item->GetCount(), uint64(sWorld.GetGameTime()));
        }

        bool OnVendorListRequest(Player* player, ObjectGuid vendorGuid) override
        {
            if (!player->GetNPCIfCanInteractWith(vendorGuid, NPC_FLAG_ITEM_RESTORE))
                return false;

            std::unique_ptr<QueryResult> result(CharacterDatabase.PQuery("SELECT `item_entry`, `stack_count` FROM `character_destroyed_items` WHERE `player_guid`=%u ORDER BY `time` DESC LIMIT 128",
                player->GetGUIDLow()));
            if (!result)
            {
                player->GetSession()->SendNotification("You do not have any items that can be restored.");
                return true;
            }

            WorldPacket data(SMSG_LIST_INVENTORY);
            data << vendorGuid;
            uint8 count = 0;
            size_t const countPos = data.wpos();
            data << uint8(count);
            do
            {
                Field* fields = result->Fetch();
                uint32 const itemId = fields[0].GetUInt32();
                uint32 const stackCount = fields[1].GetUInt32();
                ItemPrototype const* proto = sObjectMgr.GetItemPrototype(itemId);
                if (!proto || !Restorable(proto))
                    continue;
                ++count;
                data << uint32(count);
                data << uint32(itemId);
                data << uint32(proto->DisplayInfoID);
                data << uint32(1);
                data << uint32(proto->BuyPrice * stackCount);
                data << uint32(proto->MaxDurability);
                data << uint32(stackCount);
            }
            while (result->NextRow() && count < MAX_VENDOR_ITEMS);
            data.put<uint8>(countPos, count);
            player->GetSession()->SendPacket(&data);
            return true;
        }

        bool OnVendorBuyRequest(Player* player, ObjectGuid vendorGuid, uint32 itemId) override
        {
            Creature* vendor = player->GetNPCIfCanInteractWith(vendorGuid, NPC_FLAG_ITEM_RESTORE);
            ItemPrototype const* proto = sObjectMgr.GetItemPrototype(itemId);
            if (!vendor || !proto)
                return false;

            std::unique_ptr<QueryResult> result(CharacterDatabase.PQuery("SELECT `stack_count`, `time` FROM `character_destroyed_items` WHERE `player_guid`=%u AND `item_entry`=%u LIMIT 1",
                player->GetGUIDLow(), itemId));
            if (result)
            {
                Field* fields = result->Fetch();
                uint32 const stackCount = fields[0].GetUInt32();
                uint64 const timestamp = fields[1].GetUInt64();
                uint32 const price = proto->BuyPrice * stackCount;
                if (player->GetMoney() < price)
                {
                    player->SendBuyError(BUY_ERR_NOT_ENOUGHT_MONEY, vendor, itemId, 0);
                    return true;
                }
                if (Item* item = player->StoreNewItemInInventorySlot(itemId, stackCount))
                {
                    item->SetBinding(true);
                    player->SendNewItem(item, stackCount, true, false);
                    player->LogModifyMoney(-int32(price), "BuyItem", vendorGuid, itemId);
                    CharacterDatabase.DirectPExecute("DELETE FROM `character_destroyed_items` WHERE `player_guid`=%u AND `item_entry`=%u AND `stack_count`=%u AND `time`=" UI64FMTD " LIMIT 1",
                        player->GetGUIDLow(), itemId, stackCount, timestamp);
                    return true;
                }
            }
            player->SendBuyError(BUY_ERR_CANT_FIND_ITEM, vendor, itemId, 0);
            return true;
        }

        // the client knows no such flag: it sees a vendor
        void OnSeeNpcFlags(Player const* /*player*/, Creature const* /*creature*/, uint32& flags) override
        {
            if (flags & NPC_FLAG_ITEM_RESTORE)
                flags = (flags & ~NPC_FLAG_ITEM_RESTORE) | UNIT_NPC_FLAG_VENDOR;
        }

        void OnDelete(ObjectGuid guid, uint32 /*accountId*/) override
        {
            CharacterDatabase.PExecute("DELETE FROM `character_destroyed_items` WHERE `player_guid`=%u", guid.GetCounter());
        }
    };

    // .list destroyeditems <name>: what the character can still buy back
    bool HandleListDestroyedItems(ChatHandler* handler, char* args)
    {
        // ChatHandler::SetSentErrorMessage is protected; its member pointer is reachable through a derived class
        struct ChatAccess : ChatHandler
        {
            static void MarkErrorSent(ChatHandler* handler)
            {
                void (ChatHandler::*mark)(bool) = &ChatAccess::SetSentErrorMessage;
                (handler->*mark)(true);
            }
        };

        std::string const typed = args;
        std::string name = typed;
        normalizePlayerName(name);
        ObjectGuid const guid = sObjectMgr.GetPlayerGuidByName(name);
        if (guid.IsEmpty())
        {
            handler->SendSysMessage(LANG_PLAYER_NOT_FOUND);
            ChatAccess::MarkErrorSent(handler);
            return false;
        }

        std::unique_ptr<QueryResult> result(CharacterDatabase.PQuery("SELECT `item_entry`, `stack_count`, `time` FROM `character_destroyed_items` WHERE `player_guid`=%u ORDER BY `time` LIMIT 128", guid.GetCounter()));
        if (!result)
        {
            handler->SendSysMessage(LANG_COMMAND_NOITEMFOUND);
            ChatAccess::MarkErrorSent(handler);
            return false;
        }

        handler->PSendSysMessage("Destroyed items for %s:\n", typed.c_str());
        do
        {
            Field* fields = result->Fetch();
            uint32 const itemId = fields[0].GetUInt32();
            uint32 const stackCount = fields[1].GetUInt32();
            time_t const destroyedTime = fields[2].GetUInt64();

            std::string const stacks = stackCount > 1 ? " x " + std::to_string(stackCount) : "";
            std::string const age = secsToTimeString(sWorld.GetGameTime() - destroyedTime, true);

            ItemPrototype const* proto = sObjectMgr.GetItemPrototype(itemId);
            if (!proto)
                handler->PSendSysMessage("%u - [UNKNOWN]%s (%s ago)", itemId, stacks.c_str(), age.c_str());
            else if (handler->GetSession())
            {
                std::ostringstream link;
                link << "|c" << std::hex << ItemQualityColors[proto->Quality] << "|Hitem:" << std::to_string(proto->ItemId) << ":0:0:0:0:0:0:0|h[" << proto->Name1 << "]|h|r";
                handler->PSendSysMessage("%u - %s%s (%s ago)", itemId, link.str().c_str(), stacks.c_str(), age.c_str());
            }
            else
                handler->PSendSysMessage("%u - %s%s (%s ago)", itemId, std::string(proto->Name1).c_str(), stacks.c_str(), age.c_str());
        }
        while (result->NextRow());

        return true;
    }

    class ItemRestoreCommands : public CommandScript
    {
    public:
        ItemRestoreCommands() : CommandScript("mod_item_restore_commands") {}
        std::vector<ChatCommand> GetCommands() const override
        {
            static ChatCommand listTable[] =
            {
                { "destroyeditems", SEC_TICKETMASTER, true, nullptr, "Syntax: .list destroyeditems <name>\nShows the items the character destroyed and can still buy back.", nullptr },
                { nullptr, 0, false, nullptr, "", nullptr }
            };
            listTable[0].ModuleHandler = &HandleListDestroyedItems;
            return { ChatCommand("list", SEC_TICKETMASTER, true, nullptr, "", listTable) };
        }
    };
}

void Addmod_item_restoreScripts()
{
    new ItemRestoreWorld();
    new ItemRestorePlayer();
    new ItemRestoreCommands();
}
