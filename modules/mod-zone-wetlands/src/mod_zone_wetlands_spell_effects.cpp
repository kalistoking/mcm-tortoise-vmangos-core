// SPDX-License-Identifier: GPL-2.0-or-later
// Wetlands: Curse of the Eye.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_zone_wetlands
{
namespace
{
struct spell_wetlands_curse_of_the_eye : public SpellScript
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

        uint32 spellId = (unitTarget->GetGender() == GENDER_MALE) ? 10651 : 10653;

        spell->m_caster->CastSpell(unitTarget, spellId, true);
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
    Add("spell_wetlands_curse_of_the_eye", &NewSpellEffectScript<spell_wetlands_curse_of_the_eye>);
}
}
