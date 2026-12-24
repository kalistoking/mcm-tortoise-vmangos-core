// SPDX-License-Identifier: GPL-2.0-or-later
// Stratholme: Atiesh.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_stratholme
{
namespace
{
struct spell_atiesh_breath_of_sargeras : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && spell->m_caster)
            spell->m_caster->CastSpell(unitTarget, 28342, true);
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
    Add("spell_atiesh_breath_of_sargeras", &NewSpellEffectScript<spell_atiesh_breath_of_sargeras>);
}
}
