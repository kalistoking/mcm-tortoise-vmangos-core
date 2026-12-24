// The easter eggs: the loot roll of the egg item (script item_easter_egg), the ledger of what each character
// got from it (characters.character_egg_loot) and the refund gossip of the egg hunter (script npc_egg_hunter):
// a looted item can be given back once for shop tokens. mod-hardcore reads the same ledger when it pays a dead
// hardcore character's shop purchases back.
#include "scriptPCH.h"
#include "Bag.h"
#include "Config/Config.h"
#include <algorithm>
#include <cmath>
#include <functional>
#include <map>
#include <memory>

namespace mod_event_easter
{

namespace
{

enum
{
    GOSSIP_REFUND_EGG_ITEMS = 64000,        // npc_text
    EGG_REFUND_TOKENS       = 40
};

struct PlayerEggLoot
{
    uint32 Id;
    uint32 PlayerGuid;
    uint32 ItemId;
    uint32 ItemGuid;
    bool Refunded;
};

std::unordered_map<uint32, std::vector<PlayerEggLoot>> playerEggLoot;
uint32 currentEggId = 0;

void LoadPlayerEggLoot()
{
    playerEggLoot.clear();

    auto result = std::unique_ptr<QueryResult>(CharacterDatabase.Query("SELECT `id`, `player_guid`, `item_entry`, `item_guid`, `refunded` FROM `character_egg_loot`"));

    if (result)
    {
        do {
            auto fields = result->Fetch();
            PlayerEggLoot loot{ fields[0].GetUInt32(), fields[1].GetUInt32(), fields[2].GetUInt32(), fields[3].GetUInt32(), fields[4].GetBool() };
            playerEggLoot[loot.PlayerGuid].push_back(std::move(loot));
        } while (result->NextRow());
    }

    result = std::unique_ptr<QueryResult>(CharacterDatabase.Query("SELECT MAX(`id`) FROM `character_egg_loot`"));

    if (result)
        currentEggId = (*result)[0].GetUInt32();
}

// The shop's price of an item (world `shop_items`), 0 when the shop of this realm does not sell it: rows with a price,
// in an existing category, not locked to the other region (1 Europe, 2 China); the first row of an item counts.
uint32 GetShopPrice(uint32 itemId)
{
    static std::unordered_map<uint32, uint32> prices;
    static bool loaded = false;
    if (!loaded)
    {
        loaded = true;
        uint32 const region = sConfig.GetBoolDefault("NiHao", false) ? 2 : 1;
        auto result = std::unique_ptr<QueryResult>(WorldDatabase.PQuery("SELECT i.`item`, i.`price` FROM `shop_items` i "
            "JOIN `shop_categories` c ON c.`id` = i.`category` WHERE i.`price` > 0 AND i.`region_locked` IN (0, %u) ORDER BY i.`id`", region));
        if (result)
        {
            do {
                auto fields = result->Fetch();
                prices.emplace(fields[0].GetUInt32(), fields[1].GetUInt32());
            } while (result->NextRow());
        }
    }
    auto itr = prices.find(itemId);
    return itr != prices.end() ? itr->second : 0;
}

// The backpack, equipment, keyring and the content of the bags; not the bank.
void ApplyForAllItems(Player* player, std::function<void(Item*)> const& func)
{
    for (int i = EQUIPMENT_SLOT_START; i < INVENTORY_SLOT_ITEM_END; ++i)
        if (Item* item = player->GetItemByPos(INVENTORY_SLOT_BAG_0, i))
            func(item);

    for (int i = KEYRING_SLOT_START; i < KEYRING_SLOT_END; ++i)
        if (Item* item = player->GetItemByPos(INVENTORY_SLOT_BAG_0, i))
            func(item);

    for (int i = INVENTORY_SLOT_BAG_START; i < INVENTORY_SLOT_BAG_END; ++i)
    {
        if (Bag* bag = static_cast<Bag*>(player->GetItemByPos(INVENTORY_SLOT_BAG_0, i)))
            for (uint32 slot = 0; slot < bag->GetBagSize(); ++slot)
                if (Item* item = player->GetItemByPos(uint8(i), uint8(slot)))
                    func(item);
    }
}

// The looted item of a record, while it is in the bags and not equipped.
Item* FindLootedItem(Player* player, uint32 itemGuid)
{
    Item* targetItem = nullptr;
    ApplyForAllItems(player, [&targetItem, itemGuid](Item* item)
        {
            if (!targetItem && item->GetGUIDLow() == itemGuid && !item->IsEquipped())
                targetItem = item;
        });
    return targetItem;
}

bool GossipHello_EggRefundNPC(Player* player, Creature* creature)
{
    auto& eggItems = playerEggLoot[player->GetGUIDLow()];

    uint32 count = 0;
    for (const auto& eggLoot : eggItems)
    {
        if (!eggLoot.Refunded && FindLootedItem(player, eggLoot.ItemGuid))
        {
            if (ItemPrototype const* pProto = sObjectMgr.GetItemPrototype(eggLoot.ItemId))
            {
                std::string name = pProto->Name1 ? pProto->Name1 : "";
                int loc_idx = player->GetSession()->GetSessionDbLocaleIndex();
                if (loc_idx >= 0)
                {
                    ItemLocale const* il = sObjectMgr.GetItemLocale(pProto->ItemId);
                    if (il)
                    {
                        if (il->Name.size() > size_t(loc_idx) && !il->Name[loc_idx].empty())
                            name = il->Name[loc_idx];
                    }
                }
                std::string msg = name;
                msg += " -> 40 tokens";
                player->ADD_GOSSIP_ITEM(GOSSIP_ICON_MONEY_BAG, msg.c_str(), GOSSIP_SENDER_MAIN, eggLoot.Id);

                if (++count >= GOSSIP_MAX_MENU_ITEMS)
                    break;
            }
        }
    }
    player->SEND_GOSSIP_MENU(GOSSIP_REFUND_EGG_ITEMS, creature->GetGUID());

    return true;
}

bool GossipSelect_EggRefundNPC(Player* player, Creature* /*creature*/, uint32 /*uiSender*/, uint32 action)
{
    auto& eggLoot = playerEggLoot[player->GetGUIDLow()];

    auto itr = std::find_if(eggLoot.begin(), eggLoot.end(), [action](PlayerEggLoot& loot) { return action == loot.Id; });
    if (itr != eggLoot.end())
    {
        Item* targetItem = FindLootedItem(player, itr->ItemGuid);
        if (!itr->Refunded && targetItem)
        {
            player->DestroyItem(targetItem->GetBagSlot(), targetItem->GetSlot(), true);
            itr->Refunded = true;
            LoginDatabase.PExecute("UPDATE `shop_coins` SET `coins` = (`coins`+%u) WHERE `id` = %u", uint32(EGG_REFUND_TOKENS), player->GetSession()->GetAccountId());
            CharacterDatabase.PExecute("UPDATE `character_egg_loot` SET `refunded` = 1 WHERE `id` = %u", itr->Id);
        }
        player->SaveInventoryAndGoldToDB();
    }

    player->CLOSE_GOSSIP_MENU();

    return true;
}

bool ItemUseSpell_easter_egg(Player* player, Item* item, SpellCastTargets const&)
{
    static std::map<uint32, uint32> weightedDrops;

    static uint32 currentKey = 0;

    if (!currentKey)
    {
        std::vector<uint32> possibleItemIds =
        {
            12303, 13582, 13584, 18768, 23193, 23705, 50003, 50004, 50005, 50007,
            50009, 50011, 50081, 50399, 50400, 50407, 50602, 51421, 51700, 51715,
            51891, 60982, 69001, 69002, 69004, 69006, 80430, 80449, 81081, 81082,
            81085, 81091, 81102, 81152, 81153, 81155, 81158, 81207, 81231, 81232,
            81234, 81235, 81236, 81258, 83150, 83300, 83301, 83302,
            92011, 92012, 92013, 92014, 92016, 92017, 92018, 92019
        };

        if (sConfig.GetBoolDefault("NiHao", false))
        {
            //clouds on CN
            possibleItemIds.push_back(81239);
            possibleItemIds.push_back(81240);
        }

        for (uint32 itemId : possibleItemIds)
        {
            uint32 price = GetShopPrice(itemId);
            if (!price)
            {
                //Shop-exclusive drops, semi-hardcoded for now.
                uint32 normalPets[] = { 13582, 50081, 69001, 69002, 81152, 92016};
                uint32 shirts[] = { 92011, 92012, 92013, 92014, 92019 };

                if (std::find(std::begin(normalPets), std::end(normalPets), itemId) != std::end(normalPets))
                    price = 100;
                else if (itemId == 51700 || itemId == 51891) // special pets
                    price = 150;
                else if (std::find(std::begin(shirts), std::end(shirts), itemId) != std::end(shirts))
                    price = 250;
                else if (itemId == 60982) // socks
                    price = 300;
                else //mounts
                    price = 300;
            }

            currentKey += static_cast<uint32>(ceil(10'000 / price));
            weightedDrops[currentKey] = itemId;
        }
    }

    uint32 rand = urand(0, currentKey);
    auto itr = weightedDrops.lower_bound(rand);

    if (itr != weightedDrops.end())
    {
        auto lootedItem = player->AddItem(itr->second);
        if (lootedItem)
        {
            uint32 eggId = ++currentEggId;
            player->DestroyItem(item->GetBagSlot(), item->GetSlot(), true);
            playerEggLoot[player->GetGUIDLow()].push_back(PlayerEggLoot{ eggId, player->GetGUIDLow(), lootedItem->GetEntry(), lootedItem->GetGUIDLow(), false });
            CharacterDatabase.PExecute("INSERT INTO `character_egg_loot` (`id`, `player_guid`, `item_entry`, `item_guid`, `refunded`) VALUES (%u, %u, %u, %u, 0)",
                eggId, player->GetGUIDLow(), lootedItem->GetEntry(), lootedItem->GetGUIDLow());
            player->SaveInventoryAndGoldToDB();
        }
        else
            ChatHandler(player).SendSysMessage("Try again!");
    }

    return true;
}

} // namespace

void AddSC_event_easter()
{
    LoadPlayerEggLoot();

    Script* newscript = new Script;
    newscript->Name = "item_easter_egg";
    newscript->pItemUseSpell = &ItemUseSpell_easter_egg;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "npc_egg_hunter";
    newscript->pGossipHello = &GossipHello_EggRefundNPC;
    newscript->pGossipSelect = &GossipSelect_EggRefundNPC;
    newscript->RegisterSelf();
}

} // namespace mod_event_easter
