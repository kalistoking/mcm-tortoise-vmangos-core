// SPDX-License-Identifier: GPL-2.0-or-later
// Blackrock Depths: summoning Theldren.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "InstanceData.h"

namespace mod_blackrock_depths
{
namespace
{
struct spell_brd_summon_theldren : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!spell->GetOriginalCaster())
            return false;

        if (InstanceData* pInst = spell->GetOriginalCaster()->GetInstanceData())
            pInst->CustomSpellCasted(27517, spell->GetOriginalCaster(), unitTarget);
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
    Add("spell_brd_summon_theldren", &NewSpellEffectScript<spell_brd_summon_theldren>);
}
}
