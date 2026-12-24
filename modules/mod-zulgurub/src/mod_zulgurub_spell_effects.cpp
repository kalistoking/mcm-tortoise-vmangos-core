// SPDX-License-Identifier: GPL-2.0-or-later
// Zul'Gurub: Hakkar.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "InstanceData.h"

namespace mod_zulgurub
{
namespace
{
struct spell_hakkar_blood_siphon : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        enum
        {
            SPELL_BLOODSIPHON_STUN       = 24324,
            SPELL_BLOODSIPHON_DAMAGE     = 24323,
            SPELL_BLOODSIPHON_HEAL       = 24322,
            SPELL_POISONOUS_BLOOD        = 24321
        };
        if (!unitTarget || !unitTarget->IsAlive() || !spell->m_casterUnit)
            return false;

        if (unitTarget->HasAura(SPELL_POISONOUS_BLOOD))
            unitTarget->CastSpell(spell->m_casterUnit, SPELL_BLOODSIPHON_DAMAGE, true);
        else
            unitTarget->CastSpell(spell->m_casterUnit, SPELL_BLOODSIPHON_HEAL, true);
        return false;
    }
};

struct spell_hakkar_power_down : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        if (!spell->m_casterUnit)
            return false;

        if (Map* pMap = spell->m_casterUnit->GetMap())
            if (InstanceData* pInstance = pMap->GetInstanceData())
                pInstance->SetData(0, 0);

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
    Add("spell_hakkar_blood_siphon", &NewSpellEffectScript<spell_hakkar_blood_siphon>);
    Add("spell_hakkar_power_down", &NewSpellEffectScript<spell_hakkar_power_down>);
}
}
