// SPDX-License-Identifier: GPL-2.0-or-later
// Stranglethorn Vale: Bom'bay's voodoo.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "SpellMgr.h"

namespace mod_zone_stranglethorn_vale
{
namespace
{
struct spell_bombay_voodoo : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || unitTarget->GetTypeId() != TYPEID_PLAYER)
            return false;

        uint32 spellId = PickRandomValue(16707, 16708, 16709, 16711, 16712, 16713, 16716);
        spell->m_caster->CastSpell(unitTarget, spellId, true, nullptr, nullptr, spell->GetOriginalCasterGuid(), spell->m_spellInfo);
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
    Add("spell_bombay_voodoo", &NewSpellEffectScript<spell_bombay_voodoo>);
}
}
