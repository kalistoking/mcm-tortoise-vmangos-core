// SPDX-License-Identifier: GPL-2.0-or-later
// Temple of Ahn'Qiraj: Viscidus, C'Thun and the two teleports.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_temple_of_ahnqiraj
{
namespace
{
struct spell_viscidus_explode : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        if (!spell->m_casterUnit)
            return false;

        if (spell->m_casterUnit->GetHealthPercent() < 5.0f) // Only way to kill this boss
        {
            spell->m_casterUnit->CastSpell(spell->m_casterUnit, 26003, true);
            return false;
        }

        // Stop combat
        spell->m_casterUnit->CombatStop();

        // Fake death
        //spell->m_casterUnit->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_FEING_DEATH);
        spell->m_casterUnit->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_SPAWNING);
        spell->m_casterUnit->SetFlag(UNIT_DYNAMIC_FLAGS, UNIT_DYNFLAG_DEAD);
        spell->m_casterUnit->AddUnitState(UNIT_STATE_FEIGN_DEATH);

        // Summon globs
        spell->m_casterUnit->CastSpell(spell->m_casterUnit, 25885, true);

        return false;
    }
};

struct spell_viscidus_suicide : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        if (!spell->m_casterUnit)
            return false;

        if (!spell->m_casterUnit->IsAlive())
            return false;

        spell->m_casterUnit->CastSpell(spell->m_casterUnit, 26002, true);
        return false;
    }
};

struct spell_cthun_rotate_trigger : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget)
            return false;

        unitTarget->CastSpell(unitTarget, urand(0, 1) ? 26009 : 26136, true);
        return false;
    }
};

struct spell_cthun_despawn_tentacles : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget)
            spell->m_caster->DealDamage(unitTarget, unitTarget->GetMaxHealth(), nullptr, DIRECT_DAMAGE, SPELL_SCHOOL_MASK_NONE, nullptr, false);

        return false;
    }
};

struct spell_aq40_teleport_twin_emperors : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && unitTarget->IsPlayer())
            unitTarget->CastSpell(unitTarget, 29181, true);
        return false;
    }
};

struct spell_aq40_teleport_final_chamber : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && unitTarget->IsPlayer())
            unitTarget->CastSpell(unitTarget, 29190, true);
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
    Add("spell_viscidus_explode", &NewSpellEffectScript<spell_viscidus_explode>);
    Add("spell_viscidus_suicide", &NewSpellEffectScript<spell_viscidus_suicide>);
    Add("spell_cthun_rotate_trigger", &NewSpellEffectScript<spell_cthun_rotate_trigger>);
    Add("spell_cthun_despawn_tentacles", &NewSpellEffectScript<spell_cthun_despawn_tentacles>);
    Add("spell_aq40_teleport_twin_emperors", &NewSpellEffectScript<spell_aq40_teleport_twin_emperors>);
    Add("spell_aq40_teleport_final_chamber", &NewSpellEffectScript<spell_aq40_teleport_final_chamber>);
}
}
