// SPDX-License-Identifier: GPL-2.0-or-later
// Transmogrification (TW_TRANSMOG addon protocol). A character learns the appearance of every item it equips; a Fashion Coin
// (item 51217) lets it show a learned appearance on an equipped item of a compatible type. The appearance is stored per item
// instance (`mod_transmog_item`) and shown by changing the entry the core writes into PLAYER_VISIBLE_ITEM_* (McmRegisterVisibleItemEntry);
// no clone item templates exist, the client sees the source item's own entry.
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Mcm/McmExtensions.h"
#include "Mcm/McmHooks.h"
#include "Chat.h"
#include "Language.h"
#include <cstdlib>
#include <cstring>
#include <memory>

#include <map>
#include <set>
#include <unordered_map>
#include <vector>
#include "Mail.h"

namespace
{
    uint32 const FASHION_COIN = 51217;
    uint32 const NPC_FLAG_TRANSMOG = 0x10000000;                   // Tortoise UNIT_NPC_FLAG_TRANSMOG (the fashionistas)

    struct Applied { uint32 owner; uint32 source; };
    std::unordered_map<uint32, Applied> g_applied;                 // item guid low -> appearance
    std::unordered_map<uint32, std::set<uint32>> g_collection;     // character guid low -> learned item entries

    uint8 const Slots[] =
    {
        EQUIPMENT_SLOT_HEAD, EQUIPMENT_SLOT_SHOULDERS, EQUIPMENT_SLOT_BODY, EQUIPMENT_SLOT_CHEST, EQUIPMENT_SLOT_WAIST,
        EQUIPMENT_SLOT_LEGS, EQUIPMENT_SLOT_FEET, EQUIPMENT_SLOT_WRISTS, EQUIPMENT_SLOT_HANDS, EQUIPMENT_SLOT_BACK,
        EQUIPMENT_SLOT_MAINHAND, EQUIPMENT_SLOT_OFFHAND, EQUIPMENT_SLOT_RANGED, EQUIPMENT_SLOT_TABARD
    };

    uint8 ClientSlot(uint8 s)
    {
        switch (s)
        {
            case EQUIPMENT_SLOT_HEAD: return 1;
            case EQUIPMENT_SLOT_SHOULDERS: return 3;
            case EQUIPMENT_SLOT_BODY: return 4;
            case EQUIPMENT_SLOT_CHEST: return 5;
            case EQUIPMENT_SLOT_WAIST: return 6;
            case EQUIPMENT_SLOT_LEGS: return 7;
            case EQUIPMENT_SLOT_FEET: return 8;
            case EQUIPMENT_SLOT_WRISTS: return 9;
            case EQUIPMENT_SLOT_HANDS: return 10;
            case EQUIPMENT_SLOT_BACK: return 15;
            case EQUIPMENT_SLOT_MAINHAND: return 16;
            case EQUIPMENT_SLOT_OFFHAND: return 17;
            case EQUIPMENT_SLOT_RANGED: return 18;
            case EQUIPMENT_SLOT_TABARD: return 19;
        }
        return 0;
    }

    bool TransmogType(uint32 type)
    {
        switch (type)
        {
            case INVTYPE_HEAD: case INVTYPE_SHOULDERS: case INVTYPE_BODY: case INVTYPE_CHEST: case INVTYPE_WAIST: case INVTYPE_LEGS:
            case INVTYPE_FEET: case INVTYPE_WRISTS: case INVTYPE_HANDS: case INVTYPE_CLOAK: case INVTYPE_ROBE: case INVTYPE_TABARD:
            case INVTYPE_SHIELD: case INVTYPE_HOLDABLE: case INVTYPE_WEAPON: case INVTYPE_2HWEAPON: case INVTYPE_WEAPONMAINHAND:
            case INVTYPE_WEAPONOFFHAND: case INVTYPE_RANGED: case INVTYPE_RANGEDRIGHT: case INVTYPE_THROWN:
                return true;
        }
        return false;
    }

    // Tortoise checks the subclass number for armor too; every armor subclass it can wear passes
    bool TransmogSubClass(uint32 sub)
    {
        switch (sub)
        {
            case ITEM_SUBCLASS_WEAPON_AXE: case ITEM_SUBCLASS_WEAPON_AXE2: case ITEM_SUBCLASS_WEAPON_BOW: case ITEM_SUBCLASS_WEAPON_GUN:
            case ITEM_SUBCLASS_WEAPON_MACE: case ITEM_SUBCLASS_WEAPON_MACE2: case ITEM_SUBCLASS_WEAPON_POLEARM: case ITEM_SUBCLASS_WEAPON_SWORD:
            case ITEM_SUBCLASS_WEAPON_SWORD2: case ITEM_SUBCLASS_WEAPON_STAFF: case ITEM_SUBCLASS_WEAPON_FIST: case ITEM_SUBCLASS_WEAPON_MISC:
            case ITEM_SUBCLASS_WEAPON_DAGGER: case ITEM_SUBCLASS_WEAPON_CROSSBOW: case ITEM_SUBCLASS_WEAPON_WAND:
                return true;
        }
        return false;
    }

    bool Transmoggable(ItemPrototype const* p)
    {
        return TransmogType(p->InventoryType) && TransmogSubClass(p->SubClass);
    }

    bool ChestOrRobe(uint32 t) { return t == INVTYPE_CHEST || t == INVTYPE_ROBE; }
    bool OneHand(uint32 s) { return s == ITEM_SUBCLASS_WEAPON_AXE || s == ITEM_SUBCLASS_WEAPON_MACE || s == ITEM_SUBCLASS_WEAPON_SWORD; }
    bool TwoHand(uint32 s) { return s == ITEM_SUBCLASS_WEAPON_AXE2 || s == ITEM_SUBCLASS_WEAPON_MACE2 || s == ITEM_SUBCLASS_WEAPON_SWORD2; }

    bool ValidFor(ItemPrototype const* src, ItemPrototype const* dest)
    {
        if (!src || !dest)
            return false;
        if (src->Class == ITEM_CLASS_WEAPON && dest->Class == ITEM_CLASS_WEAPON)
        {
            if (dest->SubClass == ITEM_SUBCLASS_WEAPON_FIST && src->SubClass == ITEM_SUBCLASS_WEAPON_FIST)
            {
                if (dest->InventoryType == INVTYPE_WEAPON || dest->InventoryType == INVTYPE_WEAPONMAINHAND)
                    return src->InventoryType == INVTYPE_WEAPON || src->InventoryType == INVTYPE_WEAPONMAINHAND;
                if (dest->InventoryType == INVTYPE_WEAPONOFFHAND)
                    return src->InventoryType == INVTYPE_WEAPONOFFHAND;
            }
            if (dest->InventoryType == INVTYPE_RANGED || dest->InventoryType == INVTYPE_RANGEDRIGHT)
                return dest->InventoryType == src->InventoryType && dest->SubClass == src->SubClass;
            if (dest->SubClass == ITEM_SUBCLASS_WEAPON_DAGGER) return src->SubClass == ITEM_SUBCLASS_WEAPON_DAGGER;
            if (dest->SubClass == ITEM_SUBCLASS_WEAPON_STAFF) return src->SubClass == ITEM_SUBCLASS_WEAPON_STAFF;
            if (dest->SubClass == ITEM_SUBCLASS_WEAPON_POLEARM) return src->SubClass == ITEM_SUBCLASS_WEAPON_POLEARM;
            if (OneHand(dest->SubClass)) return OneHand(src->SubClass);
            if (TwoHand(dest->SubClass)) return TwoHand(src->SubClass);
            return false;
        }
        if (ChestOrRobe(dest->InventoryType))
            return ChestOrRobe(src->InventoryType);
        return src->InventoryType == dest->InventoryType;
    }

    // an appearance is known when the character learned any item with the same display, class and subclass
    bool Has(Player* p, uint32 entry)
    {
        ItemPrototype const* n = sObjectMgr.GetItemPrototype(entry);
        if (!n)
            return true;
        for (uint32 id : g_collection[p->GetGUIDLow()])
        {
            ItemPrototype const* c = sObjectMgr.GetItemPrototype(id);
            if (c && c->DisplayInfoID == n->DisplayInfoID && c->Class == n->Class && c->SubClass == n->SubClass)
                return true;
        }
        return false;
    }

    void Send(Player* player, std::string const& message)
    {
        WorldPacket data;
        std::string text = "TW_TRANSMOG\t" + message;
        ChatHandler::BuildChatPacket(data, CHAT_MSG_GUILD, text.c_str(), LANG_ADDON, player->GetChatTag(), player->GetObjectGuid(), player->GetName());
        player->GetSession()->SendPacket(&data);
    }

    void Learn(Player* p, uint32 entry)
    {
        ItemPrototype const* proto = sObjectMgr.GetItemPrototype(entry);
        if (!proto || !Transmoggable(proto) || Has(p, entry))
            return;
        g_collection[p->GetGUIDLow()].insert(entry);
        CharacterDatabase.PExecute("INSERT IGNORE INTO `character_transmogs` (`guid`, `itemId`) VALUES (%u, %u)", p->GetGUIDLow(), entry);
        Send(p, "NewTransmog:" + std::to_string(entry));
    }

    uint32 VisibleEntry(Item const* item, uint32 entry)
    {
        auto itr = g_applied.find(item->GetGUIDLow());
        return itr == g_applied.end() ? entry : itr->second.source;
    }

    void Refresh(Player* p, uint8 slot)
    {
        if (Item* item = p->GetItemByPos(INVENTORY_SLOT_BAG_0, slot))
            p->SetVisibleItemSlot(slot, item);
    }

    // fields of a "Command:a:b:c" text, starting at the command
    std::vector<std::string> Fields(std::string const& msg, char const* command)
    {
        std::vector<std::string> out;
        std::size_t pos = msg.find(command);
        if (pos == std::string::npos)
            return out;
        std::string rest = msg.substr(pos);
        std::size_t start = 0;
        while (true)
        {
            std::size_t c = rest.find(':', start);
            out.push_back(rest.substr(start, c == std::string::npos ? std::string::npos : c - start));
            if (c == std::string::npos)
                break;
            start = c + 1;
        }
        return out;
    }

    // 0 ok, 1 no item, 2 bad slot, 3 not learned, 4 no source, 5 not valid, 11 no coin
    uint8 Apply(Player* p, uint8 slot, uint32 sourceEntry)
    {
        if (slot >= EQUIPMENT_SLOT_END)
            return 2;
        Item* dest = p->GetItemByPos(INVENTORY_SLOT_BAG_0, slot);
        if (!dest || !dest->GetProto())
            return 1;
        if (sourceEntry)
        {
            if (!p->HasItemCount(FASHION_COIN, 1))
                return 11;
            if (!Has(p, sourceEntry))
                return 3;
            ItemPrototype const* src = sObjectMgr.GetItemPrototype(sourceEntry);
            if (!src)
                return 4;
            if (!ValidFor(src, dest->GetProto()))
                return 5;
            p->DestroyItemCount(FASHION_COIN, 1, true);
            g_applied[dest->GetGUIDLow()] = { p->GetGUIDLow(), sourceEntry };
            CharacterDatabase.PExecute("REPLACE INTO `mod_transmog_item` (`item_guid`, `owner_guid`, `source_item`) VALUES (%u, %u, %u)",
                dest->GetGUIDLow(), p->GetGUIDLow(), sourceEntry);
        }
        else
        {
            g_applied.erase(dest->GetGUIDLow());
            CharacterDatabase.PExecute("DELETE FROM `mod_transmog_item` WHERE `item_guid` = %u", dest->GetGUIDLow());
        }
        // Tortoise binds on apply and on reset
        if (!dest->IsSoulBound())
            dest->SetBinding(true);
        Refresh(p, slot);
        dest->SetState(ITEM_CHANGED, p);
        return 0;
    }

    std::string Status(Player* p)
    {
        std::string s;
        for (uint8 slot : Slots)
        {
            Item* item = p->GetItemByPos(INVENTORY_SLOT_BAG_0, slot);
            auto itr = item ? g_applied.find(item->GetGUIDLow()) : g_applied.end();
            if (itr != g_applied.end())
                s += std::to_string(ClientSlot(slot)) + ":" + std::to_string(itr->second.source) + ",";
            else
                s += "0:0,";
        }
        s.pop_back();
        return s;
    }

    // the number the addon shows next to the collected ones: every appearance the game has for this class and slot
    // (Tortoise ObjectMgr::FillPossibleTransmogs and GetPossibleTransmogs)
    uint32 PossibleTransmogs(uint8 playerClass, ItemPrototype const* dest)
    {
        static std::map<uint32, std::set<uint32>> displays;   // class, subclass, inventory type -> display ids
        auto key = [](uint32 itemClass, uint32 sub, uint32 type) { return (itemClass << 16) | (sub << 8) | type; };
        if (displays.empty())
            for (auto const& itr : sObjectMgr.GetItemPrototypeMap())
            {
                ItemPrototype const* p = &itr.second;
                if ((p->Name1 && strstr(p->Name1, "Monster - ")) || !TransmogType(p->InventoryType) || !TransmogSubClass(p->SubClass))
                    continue;
                displays[key(p->Class, p->SubClass, p->InventoryType)].insert(p->DisplayInfoID);
            }
        auto size = [&](uint32 sub, uint32 type) -> uint32
        {
            auto itr = displays.find(key(dest->Class, sub, type));
            return itr == displays.end() ? 0 : uint32(itr->second.size());
        };
        uint32 const type = dest->InventoryType;
        uint32 const sub = dest->SubClass;
        uint32 n = 0;
        if (dest->Class == ITEM_CLASS_ARMOR)
        {
            if (type == INVTYPE_BODY || type == INVTYPE_TABARD)
                return size(ITEM_SUBCLASS_ARMOR_MISC, type);
            if (sub == ITEM_SUBCLASS_ARMOR_SHIELD)
                return (playerClass == CLASS_SHAMAN || playerClass == CLASS_PALADIN || playerClass == CLASS_WARRIOR) ? size(sub, type) : 0;
            uint32 heaviest = 0;
            switch (playerClass)
            {
                case CLASS_PRIEST: case CLASS_WARLOCK: case CLASS_MAGE: heaviest = ITEM_SUBCLASS_ARMOR_CLOTH; break;
                case CLASS_DRUID: case CLASS_ROGUE: heaviest = ITEM_SUBCLASS_ARMOR_LEATHER; break;
                case CLASS_HUNTER: case CLASS_SHAMAN: heaviest = ITEM_SUBCLASS_ARMOR_MAIL; break;
                case CLASS_WARRIOR: case CLASS_PALADIN: heaviest = ITEM_SUBCLASS_ARMOR_PLATE; break;
            }
            for (uint32 armor = ITEM_SUBCLASS_ARMOR_CLOTH; armor <= heaviest; ++armor)
                n += ChestOrRobe(type) ? size(armor, INVTYPE_ROBE) + size(armor, INVTYPE_CHEST) : size(armor, type);
            return n;
        }
        if (dest->Class != ITEM_CLASS_WEAPON)
            return 0;
        auto anyHand = [&](uint32 s) { return size(s, INVTYPE_WEAPON) + size(s, INVTYPE_WEAPONMAINHAND) + size(s, INVTYPE_WEAPONOFFHAND); };
        if (OneHand(sub) && (type == INVTYPE_WEAPON || type == INVTYPE_WEAPONMAINHAND || type == INVTYPE_WEAPONOFFHAND))
            n += anyHand(ITEM_SUBCLASS_WEAPON_AXE) + anyHand(ITEM_SUBCLASS_WEAPON_MACE) + anyHand(ITEM_SUBCLASS_WEAPON_SWORD);
        if (type == INVTYPE_2HWEAPON && TwoHand(sub))
            n += size(ITEM_SUBCLASS_WEAPON_AXE2, type) + size(ITEM_SUBCLASS_WEAPON_MACE2, type) + size(ITEM_SUBCLASS_WEAPON_SWORD2, type);
        if (sub == ITEM_SUBCLASS_WEAPON_FIST && (type == INVTYPE_WEAPON || type == INVTYPE_WEAPONMAINHAND))
            n += size(sub, INVTYPE_WEAPON) + size(sub, INVTYPE_WEAPONMAINHAND);
        if (sub == ITEM_SUBCLASS_WEAPON_FIST && type == INVTYPE_WEAPONOFFHAND)
            n += size(sub, type);
        if (sub == ITEM_SUBCLASS_WEAPON_DAGGER && (type == INVTYPE_WEAPON || type == INVTYPE_WEAPONMAINHAND || type == INVTYPE_WEAPONOFFHAND))
            n += anyHand(sub);
        if (sub == ITEM_SUBCLASS_WEAPON_STAFF || sub == ITEM_SUBCLASS_WEAPON_POLEARM || sub == ITEM_SUBCLASS_WEAPON_WAND ||
            sub == ITEM_SUBCLASS_WEAPON_BOW || sub == ITEM_SUBCLASS_WEAPON_GUN || sub == ITEM_SUBCLASS_WEAPON_CROSSBOW ||
            sub == ITEM_SUBCLASS_WEAPON_MISC)
            n += size(sub, type);
        return n;
    }

    void SendAvailable(Player* p, uint8 clientSlot, uint32 destEntry)
    {
        ItemPrototype const* dest = sObjectMgr.GetItemPrototype(destEntry);
        if (!dest)
        {
            Send(p, "SendAvailableTransmogs:Error:CantFindProto");
            return;
        }
        std::vector<uint32> list;
        for (uint32 id : g_collection[p->GetGUIDLow()])
            if (ValidFor(sObjectMgr.GetItemPrototype(id), dest))
                list.push_back(id);
        uint32 const total = PossibleTransmogs(p->GetClass(), dest);
        if (list.empty())
            list.push_back(0);
        std::string head = "AvailableTransmogs:" + std::to_string(clientSlot) + ":" + std::to_string(total) + ":";
        Send(p, head + "start");
        std::string msg = head;
        bool any = false;
        for (uint32 id : list)
        {
            msg += std::to_string(id) + ":";
            any = true;
            if (msg.length() > 1000)
            {
                msg.pop_back();
                Send(p, msg);
                msg = head;
                any = false;
            }
        }
        if (any)
        {
            msg.pop_back();
            Send(p, msg);
        }
        Send(p, head + "end");
    }

    // The appearance of itemId is gone: out of the collection (memory and character_transmogs) and off every item of the player
    // that shows it (mod_transmog_item); an equipped one is redrawn.
    void RemoveAppearance(Player* p, uint32 itemId)
    {
        uint32 const guid = p->GetGUIDLow();
        g_collection[guid].erase(itemId);
        CharacterDatabase.PExecute("DELETE FROM `character_transmogs` WHERE `guid` = %u AND `itemId` = %u", guid, itemId);

        std::vector<uint32> items;
        for (auto const& entry : g_applied)
            if (entry.second.owner == guid && entry.second.source == itemId)
                items.push_back(entry.first);
        for (uint32 itemGuid : items)
        {
            g_applied.erase(itemGuid);
            CharacterDatabase.PExecute("DELETE FROM `mod_transmog_item` WHERE `item_guid` = %u", itemGuid);
            if (Item* item = p->GetItemByGuid(ObjectGuid(HIGHGUID_ITEM, itemGuid)))
            {
                item->SetState(ITEM_CHANGED, p);
                if (item->IsEquipped())
                    Refresh(p, uint8(item->GetSlot()));
            }
        }
    }

    class TransmogPlayer : public PlayerScript
    {
    public:
        TransmogPlayer() : PlayerScript("mod-transmog_player", { PLAYERHOOK_ON_ADDON_MESSAGE, PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LOGOUT }) {}

        void OnLogin(Player* p) override
        {
            uint32 guid = p->GetGUIDLow();
            std::set<uint32>& coll = g_collection[guid];
            coll.clear();
            if (std::unique_ptr<QueryResult> r{ CharacterDatabase.PQuery("SELECT `itemId` FROM `character_transmogs` WHERE `guid` = %u", guid) })
                do coll.insert(r->Fetch()[0].GetUInt32()); while (r->NextRow());
            if (std::unique_ptr<QueryResult> r{ CharacterDatabase.PQuery("SELECT `item_guid`, `source_item` FROM `mod_transmog_item` WHERE `owner_guid` = %u", guid) })
                do
                {
                    Field* f = r->Fetch();
                    g_applied[f[0].GetUInt32()] = { guid, f[1].GetUInt32() };
                } while (r->NextRow());
            for (uint8 slot : Slots)
                Refresh(p, slot);
        }

        void OnLogout(Player* p) override
        {
            uint32 guid = p->GetGUIDLow();
            g_collection.erase(guid);
            for (auto itr = g_applied.begin(); itr != g_applied.end();)
                itr = itr->second.owner == guid ? g_applied.erase(itr) : ++itr;
        }

        bool OnAddonMessage(Player* from, std::string const& msg) override
        {
            if (!from || !from->GetSession() || !strstr(msg.c_str(), "TW_TRANSMOG"))
                return false;
            // only at a transmogrifier; without one the message is swallowed, as in Tortoise
            if (!from->FindNearestInteractableNpcWithFlag(NPC_FLAG_TRANSMOG))
                return true;
            if (strstr(msg.c_str(), "DoTransmog:"))
            {
                auto f = Fields(msg, "DoTransmog:");
                if (f.size() != 4)
                    Send(from, "DoTransmog:Error:WrongSyntax(" + msg + ")");
                else
                    Send(from, "TransmogResult:" + f[1] + ":" + f[3] + ":" + std::to_string(Apply(from, uint8(atoi(f[1].c_str())), uint32(atoi(f[2].c_str())))));
            }
            else if (strstr(msg.c_str(), "ResetTransmog:"))
            {
                auto f = Fields(msg, "ResetTransmog:");
                if (f.size() != 3)
                    Send(from, "ResetTransmog:Error:WrongSyntax(" + msg + ")");
                else
                    Send(from, "ResetResult:" + f[1] + ":" + f[2] + ":" + std::to_string(Apply(from, uint8(atoi(f[1].c_str())), 0)));
            }
            else if (strstr(msg.c_str(), "GetAvailableTransmogsItemIDs:"))
            {
                auto f = Fields(msg, "GetAvailableTransmogsItemIDs:");
                if (f.size() != 4)
                    Send(from, "GetAvailableTransmogsItemIDs:Error:WrongSyntax(" + msg + ")");
                else
                    SendAvailable(from, uint8(atoi(f[1].c_str())), uint32(atoi(f[3].c_str())));
            }
            else if (strstr(msg.c_str(), "GetTransmogStatus"))
                Send(from, "TransmogStatus:" + Status(from));
            else if (strstr(msg.c_str(), "GetSetsStatus:"))
                Send(from, "SetsStatus:1");
            return true;
        }
    };

    class TransmogWorld : public WorldScript
    {
    public:
        TransmogWorld() : WorldScript("mod-transmog_world") {}

        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            if (id == MCM_HOOK_CHAR_DELETE && args->size >= sizeof(McmHookCharDelete))
            {
                // only a character that is really gone, whatever deleted it; a hidden one can be restored
                McmHookCharDelete const* h = static_cast<McmHookCharDelete const*>(args);
                if (h->final_delete || h->force_final)
                {
                    CharacterDatabase.PExecute("DELETE FROM `character_transmogs` WHERE `guid` = %u", h->guid_low);
                    CharacterDatabase.PExecute("DELETE FROM `mod_transmog_item` WHERE `owner_guid` = %u", h->guid_low);
                }
                return false;
            }
            if (id == MCM_HOOK_PLAYER_REMOVE_TRANSMOGS_TO_ITEM && args->size >= sizeof(McmHookPlayerRemoveTransmogs))
            {
                // an item was refunded: its appearance leaves the collection and every item that shows it goes back to its own look
                McmHookPlayerRemoveTransmogs const* h = static_cast<McmHookPlayerRemoveTransmogs const*>(args);
                if (Player* p = static_cast<Player*>(h->player))
                    RemoveAppearance(p, h->item_id);
                return true;
            }
            if (id != MCM_HOOK_PLAYER_EQUIP_ITEM || args->size < sizeof(McmHookPlayerEquipItem))
                return false;
            McmHookPlayerEquipItem const* h = static_cast<McmHookPlayerEquipItem const*>(args);
            Player* p = static_cast<Player*>(h->player);
            Item* item = static_cast<Item*>(h->item);
            if (p && item && g_collection.count(p->GetGUIDLow()))
                Learn(p, item->GetEntry());
            return false;
        }
    };

    bool HandleClear(ChatHandler* handler, char* /*args*/)
    {
        Player* me = handler->GetSession() ? handler->GetSession()->GetPlayer() : nullptr;
        Player* target = me ? ObjectAccessor::FindPlayer(me->GetSelectionGuid()) : nullptr;
        if (!target)
            return false;
        uint32 guid = target->GetGUIDLow();
        g_collection[guid].clear();
        CharacterDatabase.PExecute("DELETE FROM `character_transmogs` WHERE `guid` = %u", guid);
        handler->PSendSysMessage("Transmog collection of %s cleared.", target->GetName());
        return true;
    }

    // .tmogdelete <itemId> [character]: takes one learned appearance out of the collection (without a name the selected player, or the game master with nothing selected)
    bool HandleDeleteAppearance(ChatHandler* handler, char* args)
    {
        char* idText = args ? strtok(args, " ") : nullptr;
        uint32 const itemId = idText ? uint32(strtoul(idText, nullptr, 10)) : 0;
        if (!itemId)
            return false;
        Player* target = nullptr;
        ObjectGuid guid;
        if (char* name = strtok(nullptr, " "))
        {
            std::string playerName = name;
            if (!normalizePlayerName(playerName))
                return false;
            guid = sObjectMgr.GetPlayerGuidByName(playerName);
            target = ObjectAccessor::FindPlayer(guid);
        }
        else if (Player* me = handler->GetSession() ? handler->GetSession()->GetPlayer() : nullptr)
        {
            target = me->GetSelectionGuid() ? ObjectAccessor::FindPlayer(me->GetSelectionGuid()) : me;
            guid = target ? target->GetObjectGuid() : ObjectGuid();
        }
        if (!guid)
        {
            handler->SendSysMessage(LANG_PLAYER_NOT_FOUND);
            return true;
        }
        if (target)
            g_collection[target->GetGUIDLow()].erase(itemId);
        CharacterDatabase.PExecute("DELETE FROM `character_transmogs` WHERE `guid` = %u AND `itemId` = %u", guid.GetCounter(), itemId);
        handler->PSendSysMessage("Deleted item %u from player's collection.", itemId);
        return true;
    }

    ChatCommand Row(char const* name, uint8 sec, bool console, bool (*fn)(ChatHandler*, char*), char const* help)
    {
        ChatCommand c(name, sec, console, nullptr, help, nullptr);
        c.ModuleHandler = fn;
        return c;
    }

    ChatCommand End() { return ChatCommand(nullptr, 0, false, nullptr, "", nullptr); }

    class TransmogCommands : public CommandScript
    {
    public:
        TransmogCommands() : CommandScript("mod-transmog_commands") {}
        std::vector<ChatCommand> GetCommands() const override
        {
            static ChatCommand sub[] = { Row("clear", SEC_GAMEMASTER, false, &HandleClear, "Syntax: .transmog clear"), End() };
            static ChatCommand top[] = { ChatCommand("transmog", SEC_GAMEMASTER, false, nullptr, "", sub), End() };
            static ChatCommand forget[] = { Row("tmogdelete", SEC_DEVELOPER, false, &HandleDeleteAppearance, "Syntax: .tmogdelete $itemId [$character]"), End() };
            return { top[0], forget[0] };
        }
    };
}

namespace
{
class TransmogTransferSeams : public WorldScript
{
public:
    TransmogTransferSeams() : WorldScript("mod-transmog_TransmogTransferSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_TRANSFER_EXPORT:
            {
                if (args->size < sizeof(McmHookTransferExport))
                    return false;
                auto* h = static_cast<McmHookTransferExport*>(const_cast<McmHookArgs*>(args));
                // transmogrification is lost in the transfer, fashion coins (51217) make up for it
                if (auto transmogs = CharacterDatabase.PQuery("SELECT COUNT(*) FROM `mod_transmog_item` WHERE `owner_guid` = %u", h->guid_low))
                {
                    if (uint32 const count = transmogs->Fetch()[0].GetUInt32())
                    {
                        MailDraft draft(std::string("Fashion coins"), std::string("Fashion coins"));
                        if (Item* item = Item::CreateItem(51217, count))
                        {
                            item->SaveToDB();
                            draft.AddItem(item);
                        }
                        draft.SendMailTo(MailReceiver(ObjectGuid(HIGHGUID_PLAYER, h->guid_low)), MailSender(MAIL_NORMAL, uint32(0), MAIL_STATIONERY_GM));
                    }
                }
                return true;
            }
        }
        return false;
    }
};
}

void Addmod_transmogScripts()
{
    new TransmogPlayer();
    new TransmogWorld();
    new TransmogCommands();
    McmRegisterVisibleItemEntry(&VisibleEntry);
    McmWantHook(MCM_HOOK_TRANSFER_EXPORT);
    new TransmogTransferSeams();
}
