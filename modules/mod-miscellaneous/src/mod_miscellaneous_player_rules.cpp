// Player rules of Tortoise that need no row: each hangs on a player or packet hook.
#include "scriptPCH.h"
#include "Player.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"
#include "Pet.h"
#include "Spell.h"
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

// A dead pet, a demon or a possessed creature cannot be summoned on a transport.
class MiscellaneousTransportSummons : public WorldScript
{
public:
    MiscellaneousTransportSummons() : WorldScript("mod_miscellaneous_transport_summons") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_SPELL_CHECK_CAST || args->size < sizeof(McmHookSpellCheckCast))
            return false;

        auto* hook = static_cast<McmHookSpellCheckCast*>(const_cast<McmHookArgs*>(args));
        Spell* spell = static_cast<Spell*>(hook->spell);
        if (!spell->m_casterUnit || !spell->m_casterUnit->GetTransport())
            return false;

        for (int i = 0; i < MAX_EFFECT_INDEX; ++i)
        {
            uint32 const effect = spell->m_spellInfo->Effect[i];
            // without a dead pet the core gives its own reason
            if (effect == SPELL_EFFECT_SUMMON_DEAD_PET && (!spell->m_casterUnit->GetPet() || spell->m_casterUnit->GetPet()->IsAlive()))
                continue;

            if (effect == SPELL_EFFECT_SUMMON_DEAD_PET || effect == SPELL_EFFECT_SUMMON_DEMON || effect == SPELL_EFFECT_SUMMON_POSSESSED)
            {
                hook->result = SPELL_FAILED_NOT_ON_TRANSPORT;
                return true;
            }
        }
        return false;
    }
};

// Boarding a ship or a zeppelin sends the player's pet away (its reagents come back) and the companion pet too.
class MiscellaneousBoardingPets : public WorldScript
{
public:
    MiscellaneousBoardingPets() : WorldScript("mod_miscellaneous_boarding_pets") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_PLAYER_GRACE_EVENT || args->size < sizeof(McmHookPlayerGraceEvent))
            return false;

        // fired for each movement on a transport; the player is not its passenger yet only at the one that boards it
        auto const* hook = static_cast<McmHookPlayerGraceEvent const*>(args);
        Player* player = static_cast<Player*>(hook->player);
        if (hook->stage != 1 || !player || player->GetTransport())
            return false;

        ObjectGuid const& transportGuid = player->m_movementInfo.GetTransportGuid();
        if (!transportGuid.IsMOTransport() || !player->GetMap()->GetTransport(transportGuid))
            return false;

        if (Pet* pet = player->GetPet())
            pet->Unsummon(PET_SAVE_REAGENTS, player);
        if (Pet* companion = player->GetMiniPet())
            companion->Unsummon(PET_SAVE_AS_DELETED, player);
        return false;
    }
};

// The Winter Veil quest "Jolly Holly Dances Prolly": a player who drinks alcohol gets drunk (the dance is npc_chihkoa's half).
class MiscellaneousJollyHollyDrink : public WorldScript
{
public:
    MiscellaneousJollyHollyDrink() : WorldScript("mod_miscellaneous_jolly_holly_drink") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_SPELL_HIT_UNIT || args->size < sizeof(McmHookSpellHitUnit))
            return false;

        auto const* hit = static_cast<McmHookSpellHitUnit const*>(args);
        SpellEntry const* spell = static_cast<SpellEntry const*>(hit->spell_info);
        if (!spell || !spell->HasEffect(SPELL_EFFECT_INEBRIATE))
            return false;

        Player* player = static_cast<Unit*>(hit->target)->ToPlayer();
        if (!player || player->GetQuestStatus(QUEST_JOLLY_HOLLY) != QUEST_STATUS_INCOMPLETE)
            return false;

        if (CreatureInfo const* credit = sObjectMgr.GetCreatureTemplate(CREDIT_GET_DRUNK))
            player->KilledMonster(credit, ObjectGuid());
        return false;
    }

private:
    enum
    {
        QUEST_JOLLY_HOLLY = 50328,
        CREDIT_GET_DRUNK  = 70010,
    };
};

// An item bound to an area or a map does not go into the bank.
class MiscellaneousBankBoundItems : public ServerScript
{
public:
    MiscellaneousBankBoundItems() : ServerScript("mod_miscellaneous_bank_bound_items", { SERVERHOOK_CAN_PACKET_RECEIVE }) {}

    bool CanPacketReceive(WorldSession* session, WorldPacket const& packet) override
    {
        Player* player = session->GetPlayer();
        if (!player || !player->IsInWorld())
            return true;

        switch (packet.GetOpcode())
        {
            case CMSG_AUTOBANK_ITEM:
                return packet.size() < 2 || !Refuses(player, packet[0], packet[1]);
            case CMSG_SPLIT_ITEM:   // source bag and slot, destination bag and slot
                return packet.size() < 4 || !Player::IsBankPos(packet[2], packet[3]) || !Refuses(player, packet[0], packet[1]);
            case CMSG_SWAP_ITEM:    // destination bag and slot, source bag and slot
                return packet.size() < 4 || Allows(player, packet[2], packet[3], packet[0], packet[1]);
            case CMSG_SWAP_INV_ITEM:
                return packet.size() < 2 || Allows(player, INVENTORY_SLOT_BAG_0, packet[0], INVENTORY_SLOT_BAG_0, packet[1]);
            default:
                return true;
        }
    }

private:
    // either of two swapped items may be the one that ends up in the bank
    static bool Allows(Player* player, uint8 srcBag, uint8 srcSlot, uint8 dstBag, uint8 dstSlot)
    {
        if (Player::IsBankPos(dstBag, dstSlot) && !Player::IsBankPos(srcBag, srcSlot))
            return !Refuses(player, srcBag, srcSlot);
        if (Player::IsBankPos(srcBag, srcSlot) && !Player::IsBankPos(dstBag, dstSlot))
            return !Refuses(player, dstBag, dstSlot);
        return true;
    }

    static bool Refuses(Player* player, uint8 bag, uint8 slot)
    {
        Item* item = player->GetItemByPos(bag, slot);
        if (!item || (!item->GetProto()->Area && !item->GetProto()->Map))
            return false;

        player->SendEquipError(EQUIP_ERR_ITEM_DOESNT_GO_INTO_BAG, item);
        return true;
    }
};

// The client's own cancel does not stop the looting of an insignia.
class MiscellaneousInsigniaCancel : public ServerScript
{
public:
    MiscellaneousInsigniaCancel() : ServerScript("mod_miscellaneous_insignia_cancel", { SERVERHOOK_CAN_PACKET_RECEIVE }) {}

    bool CanPacketReceive(WorldSession* /*session*/, WorldPacket const& packet) override
    {
        if (packet.GetOpcode() != CMSG_CANCEL_CAST || packet.size() < 4)
            return true;

        uint32 const spellId = packet[0] | packet[1] << 8 | packet[2] << 16 | uint32(packet[3]) << 24;
        return spellId != 22027;
    }
};

// Two commands of the pet bar: attack does not pull through walls and gates, dismiss gives the summon's reagents back.
class MiscellaneousPetCommands : public ServerScript
{
public:
    MiscellaneousPetCommands() : ServerScript("mod_miscellaneous_pet_commands", { SERVERHOOK_CAN_PACKET_RECEIVE }) {}

    bool CanPacketReceive(WorldSession* session, WorldPacket const& packet) override
    {
        if (packet.GetOpcode() != CMSG_PET_ACTION || packet.size() < 20)
            return true;

        Player* player = session->GetPlayer();
        if (!player || !player->IsInWorld() || player->IsCharmed())
            return true;

        ObjectGuid petGuid;
        ObjectGuid targetGuid;
        uint32 action;
        WorldPacket data(packet);
        data >> petGuid >> action >> targetGuid;
        if (UNIT_ACTION_BUTTON_TYPE(action) != ACT_COMMAND)
            return true;

        // whatever the core refuses by itself is left to it
        Unit* unit = player->GetMap()->GetUnit(petGuid);
        if (!unit || !unit->IsAlive() || unit->GetCharmerOrOwnerGuid() != player->GetObjectGuid() ||
            !unit->GetCharmInfo() || !unit->GetCharmInfo()->IsEnabled())
            return true;

        switch (UNIT_ACTION_BUTTON_ACTION(action))
        {
            case COMMAND_ATTACK:
            {
                Unit* target = targetGuid.IsEmpty() ? nullptr : player->GetMap()->GetUnit(targetGuid);
                return !target || !PullsThroughWall(player, unit, target);
            }
            case COMMAND_DISMISS:
            {
                // hunter pets are dismissed with a spell
                Pet* pet = unit->ToPet();
                if (!pet || pet->GetPetType() == HUNTER_PET)
                    return true;

                pet->SendPetDismissSound();
                pet->Unsummon(PET_SAVE_REAGENTS, player);
                return false;
            }
            default:
                return true;
        }
    }

private:
    static bool PullsThroughWall(Player* player, Unit* pet, Unit* target)
    {
        return player->GetMap()->IsDungeon() && !target->IsInCombat() &&
               player->IsValidAttackTarget(target) && !player->HasAuraType(SPELL_AURA_MOD_PACIFY) &&
               pet->GetTransport() == target->GetTransport() &&
               !player->IsWithinLOSInMap(target) && !pet->IsWithinLOSInMap(target);
    }
};

// Which transform displays may mount: some keep their look, others are taken off first (they have no mount animation).
class MiscellaneousMountForms : public WorldScript
{
public:
    MiscellaneousMountForms() : WorldScript("mod_miscellaneous_mount_forms") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_UNIT_MOUNT_FORM || args->size < sizeof(McmHookUnitMountForm))
            return false;

        auto* hook = static_cast<McmHookUnitMountForm*>(const_cast<McmHookArgs*>(args));
        Unit* unit = static_cast<Unit*>(hook->unit);
        switch (unit->GetDisplayId())
        {
            case 278:   case 1643:  case 3293:  case 4212:  case 4213:  case 4214:  case 4215:  case 4232:
            case 4233:  case 4234:  case 4245:  case 4313:  case 4494:  case 4729:  case 4730:  case 6630:
            case 6779:  case 7102:  case 7170:  case 7175:  case 7185:  case 7209:  case 7809:  case 7874:
            case 8847:  case 9553:  case 9752:  case 10008: case 10381: case 10651: case 10744: case 11675:
            case 11689: case 15094: case 15095: case 15096: case 15097: case 15458: case 18251:
                break;
            case 150:   case 522:   case 523:   case 524:   case 876:   case 2176:  case 4629:  case 6631:
            case 6746:  case 7922:  case 8053:  case 8782:  case 9591:  case 10728: case 10750: case 10923:
            case 10924: case 10925: case 10926: case 10994: case 12030: case 14368: case 16259:
                unit->DeMorph();
                break;
            default:
                return false;
        }
        hook->allow = 1;
        return true;
    }
};

class MiscellaneousPlayerRules : public PlayerScript
{
public:
    MiscellaneousPlayerRules() : PlayerScript("mod_miscellaneous_player_rules", { PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_PLAYER_RELEASED_GHOST, PLAYERHOOK_ON_CREATURE_KILL, PLAYERHOOK_ON_MAP_CHANGED }) {}

    // A character of a staff account knows the staff tool spells (checked at every login).
    void OnLogin(Player* player) override
    {
        if (player->GetSession()->GetSecurity() < SEC_MODERATOR)
            return;

        for (uint32 spell : { 56043, 56044, 56045, 56046, 56047, 46028, 46012, 46001, 11, 7 })
            if (sSpellMgr.GetSpellEntry(spell) && !player->HasSpell(spell))
                player->LearnSpell(spell, true);
    }

    // Entering a raid cancels a pending group invite, so it cannot be accepted inside to get round a raid reset.
    void OnMapChanged(Player* player) override
    {
        if (player->GetMap()->IsRaid())
            player->UninviteFromGroup();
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
    new MiscellaneousInsigniaCancel();
    new MiscellaneousBankBoundItems();
    new MiscellaneousPetCommands();
    McmWantHook(MCM_HOOK_SPELL_CHECK_CAST);
    new MiscellaneousTransportSummons();
    McmWantHook(MCM_HOOK_PLAYER_GRACE_EVENT);
    new MiscellaneousBoardingPets();
    new MiscellaneousJollyHollyDrink();
    McmWantHook(MCM_HOOK_UNIT_MOUNT_FORM);
    new MiscellaneousMountForms();

}
}
