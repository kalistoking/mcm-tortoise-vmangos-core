// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"
#include "Mcm/McmExtensions.h"

namespace mod_miscellaneous
{
namespace
{
// Waiting to Resurrect
struct spell_waiting_to_resurrect : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (!apply)
            return false;

        Unit* target = aura->GetTarget();
        if (Player* player = target->ToPlayer())
        {
            target->CombatStop();
            target->GetHostileRefManager().deleteReferences();

            // for cases where aura would re-apply and player is no longer in BG
            if (!player->InBattleGround() && !player->InGurubashiArena(true))
                player->RemoveAurasDueToSpell(2584);
        }
        return true;
    }
};

// Party Fever
struct spell_party_fever : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (!apply)
            return false;

        if (Player* player = aura->GetTarget()->ToPlayer())
            if (!player->IsInCombat())
                player->HandleEmoteCommand(EMOTE_STATE_DANCE);
        return true;
    }
};

// Party Time!
struct spell_party_time : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (!apply)
            return false;

        aura->SetDummyTick(10 * IN_MILLISECONDS);
        return true;
    }

    void OnPeriodicDummy(Aura* aura) override
    {
        Unit* target = aura->GetTarget();
        target->CastStop();
        target->AttackStop();
        target->HandleEmoteCommand(PickRandomValue(EMOTE_ONESHOT_APPLAUD, EMOTE_ONESHOT_CHEER, EMOTE_ONESHOT_CHICKEN, EMOTE_ONESHOT_LAUGH, EMOTE_ONESHOT_DANCE));
    }
};

// Self Visual - Sleep Until Cancelled (DND)
struct spell_sleep_until_cancelled : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
        {
            Unit* target = aura->GetTarget();
            target->m_Events.AddLambdaEventAtOffset([target]
            {
                target->HandleEmoteState(EMOTE_STATE_SLEEP);
                target->SetStandState(UNIT_STAND_STATE_SLEEP);
            }, 500);
        }
        return true;
    }
};

// Stoned
struct spell_stoned : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        Unit* caster = aura->GetCaster();
        if (caster && caster->GetTypeId() == TYPEID_UNIT)
        {
            if (apply)
            {
                caster->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_NOT_SELECTABLE);
                caster->AddUnitState(UNIT_STATE_ROOT);
            }
            else
            {
                caster->ClearUnitState(UNIT_STATE_ROOT | UNIT_STATE_PENDING_ROOT);
                caster->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_NOT_SELECTABLE);
            }
        }
        return true;
    }
};

// Suppression: the creature advances its event phase
struct spell_suppression_phase : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (!apply)
            return false;

        if (Creature* creature = aura->GetTarget()->ToCreature())
        {
            // Using script command to avoid including EventAI header.
            ScriptInfo si;
            si.command = SCRIPT_COMMAND_SET_PHASE;
            si.setPhase.phase = 1;
            si.setPhase.mode = SO_SETPHASE_INCREMENT;
            creature->GetMap()->ScriptCommandStartDirect(si, creature, creature);
        }
        return true;
    }
};

// Undying Soul: the dummy aura of the Unstuck command
struct spell_undying_soul : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            return false;

        if (aura->GetRemoveMode() != AURA_REMOVE_BY_EXPIRE)
            return true;

        Unit* caster = aura->GetCaster();
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!player || !player->IsAlive() || player->IsInCombat() || player->IsTaxiFlying())
            return true;

        player->AddAura(SPELL_ID_PASSIVE_RESURRECTION_SICKNESS); // Add Resurrection Sickness
        if (sObjectMgr.GetClosestGraveYard(player->GetPositionX(), player->GetPositionY(), player->GetPositionZ(), player->GetMapId(), player->GetTeam()))
            player->DealDamage(player, player->GetHealth(), nullptr, DIRECT_DAMAGE, SPELL_SCHOOL_MASK_NORMAL, nullptr, false);
        else if (WorldSafeLocsEntry const* grave = player->GetTeamId() == TEAM_HORDE ? McmWorldSafeLocOnMap(10, 1) : McmWorldSafeLocOnMap(4, 0))
        {
            // If there is no nearby graveyard, player's ghost would spawn at the same spot.
            player->SetHealth(1);
            player->TeleportTo(grave->map_id, grave->x, grave->y, grave->z, sObjectMgr.GetWorldSafeLocFacing(grave->ID), 0);
        }
        return true;
    }
};

// Love is in the Air: Cologne and Perfume
struct spell_love_is_in_the_air_scent : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (Player* player = aura->GetTarget()->ToPlayer())
        {
            // these are delayed to avoid crash when using
            // perfume while you already have cologne or vice versa
            if (apply)
                player->m_Events.AddLambdaEventAtOffset([player]() { player->CastSpell(player, 26802, true); }, 1); // Detect Amore
            else
                player->m_Events.AddLambdaEventAtOffset([player]() { player->RemoveAurasDueToSpell(26802); }, 1);
        }
        return true;
    }
};

// Permanent Feign Death
struct spell_permanent_feign_death : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        Unit* target = aura->GetTarget();
        if (target->GetTypeId() == TYPEID_UNIT)
            target->SetFeignDeath(apply);
        return true;
    }
};

// Frostwolf and Alterac Ram Aura DND: the ram follows its player
struct spell_battle_ram_follow : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
        {
            aura->SetDummyTick(2 * IN_MILLISECONDS);
            return true;
        }

        if (Creature* ram = ToCreature(aura->GetCaster()))
            if (ram->IsAlive() && !ram->HasCreatureState(CSTATE_DESPAWNING))
                ram->DespawnOrUnsummon(2000);
        return true;
    }

    void OnPeriodicDummy(Aura* aura) override
    {
        Player* player = aura->GetTarget()->ToPlayer();
        if (!player)
            return;

        Creature* ram = ToCreature(aura->GetCaster());
        if (!ram) // ram is gone somehow
        {
            aura->GetHolder()->SetAuraDuration(1);
            return;
        }

        if (player->IsDead() || ram->IsDead() || !ram->IsWithinDistInMap(player, 50.0f))
        {
            ram->DespawnOrUnsummon(1000);
            aura->GetHolder()->SetAuraDuration(1);
            return;
        }

        switch (ram->GetMotionMaster()->GetCurrentMovementGeneratorType())
        {
            case IDLE_MOTION_TYPE:
            case RANDOM_MOTION_TYPE:
            case WAYPOINT_MOTION_TYPE:
                ram->GetMotionMaster()->MoveFollow(player, 3.0f, 0);
                break;
            default:
                break;
        }
    }
};

// Intoxicating Venom
struct spell_intoxicating_venom : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (!apply)
            return false;

        aura->SetDummyTick(1000);
        return true;
    }

    void OnPeriodicDummy(Aura* aura) override
    {
        Unit* target = aura->GetTarget();
        if (!target->IsInCombat())
            return;

        uint32 const roll = urand(0, 99);
        if (roll < 7)
            target->CastSpell(target, 8379, true, nullptr, aura);     // Disarm
        else if (roll < 14)
            target->CastSpell(target, 6869, true, nullptr, aura);     // Fall Down
    }
};

// Midsummer ribbon pole channel
struct spell_midsummer_ribbon_pole : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            aura->SetDummyTick(3000);
        return false;
    }

    void OnPeriodicDummy(Aura* aura) override
    {
        Unit* target = aura->GetTarget();
        int ribbonCount = 0;
        for (auto const& itr : target->GetSpellAuraHolderMap())
        {
            if (ribbonCount >= 2)
                break;
            uint32 const id = itr.second->GetId();
            if (id == 29705 || id == 29726 || id == 29727) // Red, Purple, Green
                ++ribbonCount;
        }

        if (ribbonCount > 1)
            target->CastSpell(aura->GetCaster(), 29175, true); // Midsummer Pole Buff
    }
};

template <class T>
AuraScript* NewDummyAura(SpellEntry const*)
{
    return new T();
}

void RegisterDummyAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_miscellaneous_dummy_auras()
{
    RegisterDummyAura("spell_waiting_to_resurrect", &NewDummyAura<spell_waiting_to_resurrect>);
    RegisterDummyAura("spell_party_fever", &NewDummyAura<spell_party_fever>);
    RegisterDummyAura("spell_party_time", &NewDummyAura<spell_party_time>);
    RegisterDummyAura("spell_sleep_until_cancelled", &NewDummyAura<spell_sleep_until_cancelled>);
    RegisterDummyAura("spell_stoned", &NewDummyAura<spell_stoned>);
    RegisterDummyAura("spell_suppression_phase", &NewDummyAura<spell_suppression_phase>);
    RegisterDummyAura("spell_undying_soul", &NewDummyAura<spell_undying_soul>);
    RegisterDummyAura("spell_love_is_in_the_air_scent", &NewDummyAura<spell_love_is_in_the_air_scent>);
    RegisterDummyAura("spell_permanent_feign_death", &NewDummyAura<spell_permanent_feign_death>);
    RegisterDummyAura("spell_battle_ram_follow", &NewDummyAura<spell_battle_ram_follow>);
    RegisterDummyAura("spell_intoxicating_venom", &NewDummyAura<spell_intoxicating_venom>);
    RegisterDummyAura("spell_midsummer_ribbon_pole", &NewDummyAura<spell_midsummer_ribbon_pole>);
}
}
