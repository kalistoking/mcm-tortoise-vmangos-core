// Player rules of Tortoise that need no row: each hangs on a player or packet hook.
#include "scriptPCH.h"
#include "Player.h"
#include "ScriptObjects.h"
#include "WorldSession.h"

namespace mod_miscellaneous
{
namespace
{
// Equipping an off-hand item from a bag puts a two-handed weapon away first.
class MiscellaneousOffhandOverTwoHander : public ServerScript
{
public:
    MiscellaneousOffhandOverTwoHander() : ServerScript("mod_miscellaneous_offhand_over_two_hander", { SERVERHOOK_CAN_PACKET_RECEIVE }) {}

    bool CanPacketReceive(WorldSession* session, WorldPacket const& packet) override
    {
        if (packet.GetOpcode() != CMSG_AUTOEQUIP_ITEM || packet.size() < 2)
            return true;

        Player* player = session->GetPlayer();
        if (!player || !player->IsInWorld())
            return true;

        Item* item = player->GetItemByPos(packet[0], packet[1]);
        if (!item)
            return true;

        uint32 const type = item->GetProto()->InventoryType;
        if (type != INVTYPE_SHIELD && type != INVTYPE_WEAPONOFFHAND && type != INVTYPE_HOLDABLE)
            return true;

        Item* mainHand = player->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_MAINHAND);
        if (mainHand && mainHand->GetProto()->InventoryType == INVTYPE_2HWEAPON)
            player->AutoUnequipItemFromSlot(EQUIPMENT_SLOT_MAINHAND);
        return true;
    }
};

class MiscellaneousPlayerRules : public PlayerScript
{
public:
    MiscellaneousPlayerRules() : PlayerScript("mod_miscellaneous_player_rules", { PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_PLAYER_RELEASED_GHOST, PLAYERHOOK_ON_CREATURE_KILL }) {}

    // A character of a staff account knows the staff tool spells (checked at every login).
    void OnLogin(Player* player) override
    {
        if (player->GetSession()->GetSecurity() < SEC_MODERATOR)
            return;

        for (uint32 spell : { 56043, 56044, 56045, 56046, 56047, 46028, 46012, 46001, 11, 7 })
            if (sSpellMgr.GetSpellEntry(spell) && !player->HasSpell(spell))
                player->LearnSpell(spell, true);
    }

    // A raid member whose kill counts for no quest is told why.
    void OnCreatureKill(Player* player, Creature* killed) override
    {
        Group const* group = player->GetGroup();
        if (!group || !group->isRaidGroup())
            return;

        for (auto const& status : player->GetQuestStatusMap())
        {
            uint32 const questId = status.first;
            Quest const* quest = status.second.m_status == QUEST_STATUS_INCOMPLETE ? sObjectMgr.GetQuestTemplate(questId) : nullptr;
            if (!quest || quest->GetType() == QUEST_TYPE_RAID || quest->HasQuestFlag(QUEST_FLAGS_RAID) || sWorld.getConfig(CONFIG_BOOL_QUEST_IGNORE_RAID))
                continue;

            for (int i = 0; i < QUEST_OBJECTIVES_COUNT; ++i)
            {
                if (quest->ReqCreatureOrGOId[i] != int32(killed->GetEntry()))
                    continue;

                std::string title = quest->GetTitle();
                int const locale = player->GetSession()->GetSessionDbLocaleIndex();
                if (QuestLocale const* text = locale >= 0 ? sObjectMgr.GetQuestLocale(questId) : nullptr)
                    if (text->Title.size() > size_t(locale) && !text->Title[locale].empty())
                        title = text->Title[locale];
                player->GetSession()->SendNotification("You did not get quest progress for %s because you are in a Raid.", title.c_str());
            }
        }
    }

    // Waits for the graveyard teleport to finish (the ghost has left the place of death), then moves it beside the camp.
    static void MoveWhenReleased(Player* player, Position const& death, uint32 tries)
    {
        player->m_Events.AddLambdaEventAtOffset([player, death, tries]()
        {
            if (player->IsAlive() || !tries)
                return;

            if (player->IsBeingTeleported() || player->GetDistance3dToCenter(death.x, death.y, death.z) < 5.0f)
                MoveWhenReleased(player, death, tries - 1);
            else
                player->TeleportTo(1, 1788.58f, 1335.74f, 144.35f, 4.0f);
        }, 100);
    }

    // A goblin that releases in the Venture Company camp comes back beside it, not at the graveyard.
    void OnPlayerReleasedGhost(Player* player) override
    {
        if (player->GetAreaId() != 4011 || player->GetRace() != RACE_GOBLIN)
            return;

        // the graveyard teleport follows this hook, so move the ghost once it has arrived there
        MoveWhenReleased(player, player->GetPosition(), 100);
    }
};
}

void AddSC_miscellaneous_player_rules()
{
    new MiscellaneousOffhandOverTwoHander();
    new MiscellaneousPlayerRules();
}
}
