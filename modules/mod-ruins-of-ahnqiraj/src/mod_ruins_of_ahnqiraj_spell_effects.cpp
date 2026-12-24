// SPDX-License-Identifier: GPL-2.0-or-later
// Ahn'Qiraj: Buru's egg explosion and the obsidian family's drain mana.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "SpellMgr.h"

namespace mod_ruins_of_ahnqiraj
{
namespace
{
struct spell_buru_egg_explosion : public SpellScript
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

        if (!spell->GetOriginalCaster())
            return false;

        int32 damage;
        if (unitTarget->IsPlayer()) // damage from 100 - 500 based on proximity - max range 25
            damage = int32(100 + ((25 - std::min(spell->GetOriginalCaster()->GetCombatDistance(unitTarget), 25.f)) / 25.f) * 400);
        else if (unitTarget->GetEntry() == 15370) // buru
        {
            damage = int32(unitTarget->GetHealth() * 15 / 100); // 15% hp for buru

            if (unitTarget->GetVictim())
                unitTarget->GetThreatManager().modifyThreatPercent(unitTarget->GetVictim(), -100);
        }
        else
            return false;

        spell->GetOriginalCaster()->CastCustomSpell(unitTarget, 5255, damage, {}, {}, true);
        return false;
    }
};

struct spell_obsidian_drain_mana_back : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        spell->m_caster->CastSpell(unitTarget, 26639, true);
        return false;
    }
};

struct spell_obsidian_nullifier_drain_mana : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        spell->m_caster->CastSpell(unitTarget, 25671, true);
        return false;
    }
};

struct spell_obsidian_eradicator_drain_mana : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        spell->m_caster->CastSpell(unitTarget, 25755, true);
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
    Add("spell_buru_egg_explosion", &NewSpellEffectScript<spell_buru_egg_explosion>);
    Add("spell_obsidian_drain_mana_back", &NewSpellEffectScript<spell_obsidian_drain_mana_back>);
    Add("spell_obsidian_nullifier_drain_mana", &NewSpellEffectScript<spell_obsidian_nullifier_drain_mana>);
    Add("spell_obsidian_eradicator_drain_mana", &NewSpellEffectScript<spell_obsidian_eradicator_drain_mana>);
}
}
