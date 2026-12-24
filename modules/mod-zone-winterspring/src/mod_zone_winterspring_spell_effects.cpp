// SPDX-License-Identifier: GPL-2.0-or-later
// Winterspring: Ranshalla.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_zone_winterspring
{
namespace
{
struct spell_ranshalla_traps : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget)
            unitTarget->RemoveAurasDueToSpellByCancel(18953);
        return false;
    }
};

struct spell_ranshalla_despawn : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (Creature* pRanshalla = ToCreature(unitTarget))
            pRanshalla->ForcedDespawn();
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
    Add("spell_ranshalla_traps", &NewSpellEffectScript<spell_ranshalla_traps>);
    Add("spell_ranshalla_despawn", &NewSpellEffectScript<spell_ranshalla_despawn>);
}
}
