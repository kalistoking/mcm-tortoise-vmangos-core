// SPDX-License-Identifier: GPL-2.0-or-later
// Un'Goro Crater: merging oozes.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_zone_ungoro_crater
{
namespace
{
struct spell_ungoro_merging_oozes : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && spell->m_caster && unitTarget->IsCreature() && spell->m_caster->IsCreature())
        {
            // Summon Gargantuan Ooze
            spell->m_caster->SummonCreature(9621, 0.0f, 0.0f, 0.0f, 0.0f, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 420000);
            ((Creature*)spell->m_caster)->DespawnOrUnsummon();
            ((Creature*)unitTarget)->DespawnOrUnsummon();
        }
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
    Add("spell_ungoro_merging_oozes", &NewSpellEffectScript<spell_ungoro_merging_oozes>);
}
}
