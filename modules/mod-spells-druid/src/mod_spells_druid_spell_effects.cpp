// SPDX-License-Identifier: GPL-2.0-or-later
// Druid: Nature's Bounty.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_spells_druid
{
namespace
{
struct spell_druid_natures_bounty : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        switch(unitTarget->GetPowerType())
        {
            case POWER_RAGE :
                unitTarget->CastSpell(unitTarget, 27783, true);
                break;
            case POWER_ENERGY :
                unitTarget->CastSpell(unitTarget, 27784, true);
                break;
            case POWER_MANA :
                unitTarget->CastSpell(unitTarget, 27782, true);
                break;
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
    Add("spell_druid_natures_bounty", &NewSpellEffectScript<spell_druid_natures_bounty>);
}
}
