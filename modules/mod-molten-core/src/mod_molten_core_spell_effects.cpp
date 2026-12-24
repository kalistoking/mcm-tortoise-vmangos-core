// SPDX-License-Identifier: GPL-2.0-or-later
// Molten Core: Magmadar's lava bombs.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_molten_core
{
namespace
{
struct spell_magmadar_lava_bomb_19411 : public SpellScript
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

        unitTarget->CastSpell(unitTarget, 20494, true);
        return false;
    }
};

struct spell_magmadar_lava_bomb_20474 : public SpellScript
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

        unitTarget->CastSpell(unitTarget, 20495, true);
        return false;
    }
};

struct spell_shazzrah_gate : public SpellScript
{
    void OnSetTargetMap(Spell* /*spell*/, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const override
    {
        unMaxTargets = 1;
    }

    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        // Gate of Shazzrah
        if (Unit* target = spell->GetUnitTarget())
            spell->m_caster->CastSpell(target, 23139, true);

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
    Add("spell_shazzrah_gate", &NewSpellEffectScript<spell_shazzrah_gate>);
    Add("spell_magmadar_lava_bomb_19411", &NewSpellEffectScript<spell_magmadar_lava_bomb_19411>);
    Add("spell_magmadar_lava_bomb_20474", &NewSpellEffectScript<spell_magmadar_lava_bomb_20474>);
}
}
