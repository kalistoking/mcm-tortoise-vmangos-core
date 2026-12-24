// SPDX-License-Identifier: GPL-2.0-or-later
// Silverpine Forest: the Pyrewood transformation.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_zone_silverpine_forest
{
namespace
{
struct spell_pyrewood_transformation : public SpellScript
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

        switch (unitTarget->GetEntry())
        {
            case 1891: // Pyrewood Watcher
                unitTarget->ToCreature()->UpdateEntry(1892);
                break;
            case 1892: // Moonrage Watcher
                unitTarget->ToCreature()->UpdateEntry(1891);
                break;
            case 1893: // Moonrage Sentry
                unitTarget->ToCreature()->UpdateEntry(1894);
                break;
            case 1894: // Pyrewood Sentry
                unitTarget->ToCreature()->UpdateEntry(1893);
                break;
            case 1895: // Pyrewood Elder
                unitTarget->ToCreature()->UpdateEntry(1896);
                break;
            case 1896: // Moonrage Elder
                unitTarget->ToCreature()->UpdateEntry(1895);
                break;
            case 3528: // Pyrewood Armorer
                unitTarget->ToCreature()->UpdateEntry(3529);
                break;
            case 3529: // Moonrage Armorer
                unitTarget->ToCreature()->UpdateEntry(3528);
                break;
            case 3530: // Pyrewood Tailor
                unitTarget->ToCreature()->UpdateEntry(3531);
                break;
            case 3531: // Moonrage Tailor
                unitTarget->ToCreature()->UpdateEntry(3530);
                break;
            case 3532: // Pyrewood Leatherworker
                unitTarget->ToCreature()->UpdateEntry(3533);
                break;
            case 3533: // Moonrage Leatherworker
                unitTarget->ToCreature()->UpdateEntry(3532);
                break;
            default:
                return false;
        };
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
    Add("spell_pyrewood_transformation", &NewSpellEffectScript<spell_pyrewood_transformation>);
}
}
