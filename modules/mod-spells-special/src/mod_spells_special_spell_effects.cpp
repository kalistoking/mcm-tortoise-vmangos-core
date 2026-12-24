// SPDX-License-Identifier: GPL-2.0-or-later
// Racials, holidays, creature spells shared by many zones and other spells no narrower module owns.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "Player.h"
#include "Group.h"
#include "GameEventMgr.h"
#include "SpellMgr.h"
#include "WorldSession.h"
#include "Opcodes.h"

namespace mod_spells_special
{
namespace
{
struct spell_racial_berserking : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        if (!spell->m_casterUnit)
            return false;

        uint32 healthPct = uint32(spell->m_casterUnit->GetHealthPercent());
        int32 meleeMod = 10;
        if (healthPct <= 40)
            meleeMod = 30;
        if (healthPct < 100 && healthPct > 40)
            meleeMod = 10 + (100 - healthPct) / 3;

        // FIXME: custom spell required this aura state by some unknown reason, we not need remove it anyway
        spell->m_casterUnit->ModifyAuraState(AURA_STATE_BERSERKING, true);
        spell->m_casterUnit->CastCustomSpell(spell->m_casterUnit, 26635, meleeMod, meleeMod, meleeMod, true, nullptr);
        return false;
    }
};

struct spell_racial_blood_fury : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Player* pPlayer = spell->m_caster->ToPlayer();
        if (!pPlayer)
            return false;

#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_8_4
        pPlayer->CastSpell(pPlayer, 23230, true);
#endif

        spell->damage = int32(spell->damage * (pPlayer->GetInt32Value(UNIT_FIELD_ATTACK_POWER)) / 100);
        if (spell->damage > 0)
            pPlayer->CastCustomSpell(pPlayer, 23234, (int32)(spell->damage), {}, {}, true, nullptr);
        return false;
    }
};

struct spell_creature_hate_to_zero : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || !spell->m_casterUnit)
            return false;

        spell->m_casterUnit->GetThreatManager().modifyThreatPercent(unitTarget, -100);
        return false;
    }
};

struct spell_creature_knock_away : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || !spell->m_casterUnit)
            return false;

        spell->m_casterUnit->GetThreatManager().modifyThreatPercent(unitTarget, -100);

        return false;
    }
};

struct spell_creature_mana_burn_area : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget->GetPowerType() != POWER_MANA)
            return false;

        spell->m_caster->CastSpell(unitTarget, 25779, true);
        return false;
    }
};

struct spell_spirit_healer_res : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget)
            return false;

        Unit* caster = spell->GetAffectiveCaster();

        if (caster && caster->GetTypeId() == TYPEID_PLAYER)
        {
            WorldPacket data(SMSG_SPIRIT_HEALER_CONFIRM, 8);
            data << unitTarget->GetObjectGuid();
            ((Player*)caster)->GetSession()->SendPacket(&data);
        }
        return false;
    }
};

struct spell_holiday_cheer_mistletoe : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || unitTarget->GetTypeId() != TYPEID_PLAYER)
            return false;

        spell->m_caster->CastSpell(unitTarget, urand(0, 1) ? 26206 : 26207, true);
        return false;
    }
};

struct spell_winter_wondervolt_trap : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || !spell->m_caster->IsWithinDist(unitTarget, INTERACTION_DISTANCE))
            return false;

        uint32 spells[4] = {26272, 26157, 26273, 26274};

        // check presence
        for (uint32 spell : spells)
            if (unitTarget->HasAura(spell))
                unitTarget->RemoveAurasDueToSpellByCancel(spell);

        unitTarget->CastSpell(unitTarget, spells[urand(0, 3)], true);
        return false;
    }
};

struct spell_force_target_bow : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget)
            unitTarget->HandleEmote(EMOTE_ONESHOT_BOW);
        return false;
    }
};

struct spell_force_self_bow : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        if (spell->m_casterUnit)
            spell->m_casterUnit->HandleEmote(EMOTE_ONESHOT_BOW);
        return false;
    }
};

struct spell_ribbon_pole_channel : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (Player* pPlayerTarget = ToPlayer(unitTarget))
            pPlayerTarget->CastSpell(pPlayerTarget, PickRandomValue(29705, 29726, 29727), false);
        return false;
    }
};

struct spell_love_air_guard : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || unitTarget->GetTypeId() != TYPEID_PLAYER)
            return false;

        if (unitTarget->HasAura(26898)) // Heartbroken
            return false;

        if (!((Player*)unitTarget)->HasItemCount(21815, 1, false)) // Love Token
            return false;

        // Guard spellIds map [Pledge of Friendship , Pledge of Adoration]
        std::map<uint32, std::vector<uint32>> loveAirSpellsMapForFaction = {
                {11, {27242, 27510}},   // Stormwind
                {85, {27247, 27507}},   // Orgrimmar
                {57, {27244, 27506}},   // Ironforge
                {68, {27246, 27515}},   // Undercity Guardian
                {71, {27246, 27515}},   // Undercity Seeker
                {79, {27245, 27504}},   // Darnassus
                {105, {27248, 27513}}   // Thunderbluff
        };

        auto itr = loveAirSpellsMapForFaction.find(spell->m_caster->GetFactionTemplateId());
        if (itr == loveAirSpellsMapForFaction.end())
            return false;

        if (itr->second.size() < 2)
            return false;

        uint32 adorationOrFriendship = itr->second[0];
        uint32 adoredOrBroken = 26680;      // Adored as default.

        static ObjectGuidSet talkedToPlayers1;

        // Sets 1 in 6 chance to cast Heartbroken.
        if (!urand(0, 5) && !unitTarget->HasAura(26680) &&
            talkedToPlayers1.find(unitTarget->GetObjectGuid()) != talkedToPlayers1.end())
        {
            adoredOrBroken = 26898;     // Heartbroken.
        }
        else if (!unitTarget->HasAura(26680))
        {
            adorationOrFriendship = itr->second[1];    // Pledge of Adoration for related faction.
        }
        else
        {
            adorationOrFriendship = itr->second[0];    // Pledge of Friendship for related faction.
        }

        talkedToPlayers1.insert(unitTarget->GetObjectGuid());

        if (!unitTarget->HasAura(adoredOrBroken))
            unitTarget->CastSpell(unitTarget, adoredOrBroken, false);           // Cast Adored or Broken.

        if (adoredOrBroken == 26898)
            return false;

        unitTarget->CastSpell(unitTarget, adorationOrFriendship, true);     // Get a Pledge.
        unitTarget->CastSpell(unitTarget, 26879, true);                     // Remove Amorous.

        return false;
    }
};

struct spell_love_air_citizen : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || unitTarget->GetTypeId() != TYPEID_PLAYER)
            return false;

        // Civilian spellIds map [Gift of Friendship , Gift of Adoration]
        std::map<uint32, std::vector<uint32>> loveAirSpellsMapForFaction = {
                {12, {27525, 27509}},   // Stormwind
                {29, {27523, 27505}},   // Orgrimmar orcs
                {55, {27520, 27503}},   // Ironforge dwarves
                {68, {27529, 27512}},   // Undercity
                {80, {27519, 26901}},   // Darnassus
                {104, {27524, 27511}},  // Thunderbluff
                {126, {27523, 27505}},  // Orgrimmar trolls
                {875, {27520, 27503}}   // Ironforge gnomes
        };

        auto itr = loveAirSpellsMapForFaction.find(spell->m_caster->GetFactionTemplateId());
        if (itr == loveAirSpellsMapForFaction.end())
            return false;

        if (itr->second.size() < 2)
            return false;

        uint32 adorationOrFriendship = itr->second[0];
        uint32 adoredOrBroken = 26680;      // Adored as default.

        static ObjectGuidSet talkedToPlayers2;

        // Sets 1 in 6 chance to cast Heartbroken.
        if (!urand(0, 5) && !unitTarget->HasAura(26680) &&
            talkedToPlayers2.find(unitTarget->GetObjectGuid()) != talkedToPlayers2.end())
        {
            adoredOrBroken = 26898;     // Heartbroken.
        }
        else if (!unitTarget->HasAura(26680))
        {
            adorationOrFriendship = itr->second[1];    // Gift of Adoration for related faction
        }
        else
        {
            adorationOrFriendship = itr->second[0];    // Gift of Friendship for related faction
        }

        talkedToPlayers2.insert(unitTarget->GetObjectGuid());

        if (!unitTarget->HasAura(adoredOrBroken))
            unitTarget->CastSpell(unitTarget, adoredOrBroken, false);           // Cast Adored or Broken.

        if (adoredOrBroken == 26898)
            return false;

        unitTarget->CastSpell(unitTarget, adorationOrFriendship, true);     // Get a Pledge.
        unitTarget->CastSpell(unitTarget, 26879, true);                     // Remove Amorous.

        return false;
    }
};

struct spell_love_air_amorous_timer : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget->GetTypeId() != TYPEID_PLAYER)
        {
            unitTarget->SetFlag(UNIT_NPC_FLAGS, UNIT_NPC_FLAG_GOSSIP); // Add gossip flag for NPC missing it
            unitTarget->CastSpell(unitTarget, spell->m_spellInfo->Id == 26870 ? 26869 : 27741, true); // Apply aura instantly
        }
        return false;
    }
};

struct spell_love_air_end_check : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        if (spell->m_casterUnit && !sGameEventMgr.IsActiveEvent(8))
        {
            spell->m_casterUnit->RemoveAurasDueToSpell(26870); // Amorous Timer, Standard Test
            spell->m_casterUnit->RemoveAurasDueToSpell(27742); // Amorous Timer, Standard
            spell->m_casterUnit->RemoveAurasDueToSpell(26869); // Amorous
            spell->m_casterUnit->RemoveAurasDueToSpell(27654); // Love is in the Air Test
            spell->m_casterUnit->RemoveAurasDueToSpell(27741); // Love is in the Air
        }
        return false;
    }
};

struct spell_love_air_remove_amorous : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        unitTarget->RemoveAurasDueToSpell(26869);
        return false;
    }
};

template <class T>
SpellScript* NewSpellEffectScript(SpellEntry const*)
{
    return new T();
}

void Add(char const* name, SpellScript* (*getter)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetSpellScript = getter;
    script->RegisterSelf();
}
}

void AddSC_spell_effects()
{
    Add("spell_racial_berserking", &NewSpellEffectScript<spell_racial_berserking>);
    Add("spell_racial_blood_fury", &NewSpellEffectScript<spell_racial_blood_fury>);
    Add("spell_creature_hate_to_zero", &NewSpellEffectScript<spell_creature_hate_to_zero>);
    Add("spell_creature_knock_away", &NewSpellEffectScript<spell_creature_knock_away>);
    Add("spell_creature_mana_burn_area", &NewSpellEffectScript<spell_creature_mana_burn_area>);
    Add("spell_spirit_healer_res", &NewSpellEffectScript<spell_spirit_healer_res>);
    Add("spell_holiday_cheer_mistletoe", &NewSpellEffectScript<spell_holiday_cheer_mistletoe>);
    Add("spell_winter_wondervolt_trap", &NewSpellEffectScript<spell_winter_wondervolt_trap>);
    Add("spell_force_target_bow", &NewSpellEffectScript<spell_force_target_bow>);
    Add("spell_force_self_bow", &NewSpellEffectScript<spell_force_self_bow>);
    Add("spell_ribbon_pole_channel", &NewSpellEffectScript<spell_ribbon_pole_channel>);
    Add("spell_love_air_guard", &NewSpellEffectScript<spell_love_air_guard>);
    Add("spell_love_air_citizen", &NewSpellEffectScript<spell_love_air_citizen>);
    Add("spell_love_air_amorous_timer", &NewSpellEffectScript<spell_love_air_amorous_timer>);
    Add("spell_love_air_end_check", &NewSpellEffectScript<spell_love_air_end_check>);
    Add("spell_love_air_remove_amorous", &NewSpellEffectScript<spell_love_air_remove_amorous>);
}
}
