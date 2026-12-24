// SPDX-License-Identifier: GPL-2.0-or-later
// Hunter: taming.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_spells_hunter
{
namespace
{
struct spell_hunter_tame_beast_channel : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        if (!spell->GetOriginalCaster() || spell->GetOriginalCaster()->GetTypeId() != TYPEID_PLAYER)
            return false;

        Creature* channelTarget = spell->GetOriginalCaster()->GetMap()->GetCreature(spell->GetOriginalCaster()->GetChannelObjectGuid());

        if (!channelTarget)
            return false;

        spell->GetOriginalCaster()->CastSpell(channelTarget, 13481, true, nullptr, nullptr, spell->GetOriginalCasterGuid(), spell->m_spellInfo);
        return false;
    }
};

struct spell_hunter_tame_despawn_caster : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (Creature* pCreature = ToCreature(unitTarget))
            pCreature->DespawnOrUnsummon();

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
    Add("spell_hunter_tame_beast_channel", &NewSpellEffectScript<spell_hunter_tame_beast_channel>);
    Add("spell_hunter_tame_despawn_caster", &NewSpellEffectScript<spell_hunter_tame_despawn_caster>);
}
}
