// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_event_darkmoon_faire
{
namespace
{
// Cannon Prep
struct spell_darkmoon_cannon_prep : public AuraScript
{
    void OnAfterApply(Aura* aura, bool apply) override
    {
        if (!apply || aura->GetModifier()->m_auraname != SPELL_AURA_PERIODIC_TRIGGER_SPELL)
            return;

        if (GameObject* cannon = ToGameObject(aura->GetRealCaster()))
            cannon->m_Events.AddLambdaEventAtOffset([cannon]() { cannon->SendGameObjectCustomAnim(); }, 3600);
    }

    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        spellInfo = sSpellMgr.GetSpellEntry(24731);
    }
};

// Steam Tonk: Nitrous Boost costs mana while it runs
struct spell_darkmoon_tonk_nitrous : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        Unit* target = aura->GetTarget();
        if (target->GetPower(POWER_MANA) >= 10)
        {
            target->ModifyPower(POWER_MANA, -10);
            target->SendEnergizeSpellLog(target, 27746, -10, POWER_MANA);
        }
        else
            target->RemoveAurasDueToSpell(27746);
        spellInfo = nullptr;
    }
};

// Steam Tank Passive: the mana comes back
struct spell_darkmoon_tonk_passive : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        Unit* target = aura->GetTarget();
        uint32 const mana = target->GetPower(POWER_MANA);
        if (mana < 100)
            target->ModifyPower(POWER_MANA, mana > 90 ? (100 - mana) : 10);
        spellInfo = nullptr;
    }
};

template <class T>
AuraScript* NewPeriodicAura(SpellEntry const*)
{
    return new T();
}

void RegisterPeriodicAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_event_darkmoon_faire_periodic_auras()
{
    RegisterPeriodicAura("spell_darkmoon_cannon_prep", &NewPeriodicAura<spell_darkmoon_cannon_prep>);
    RegisterPeriodicAura("spell_darkmoon_tonk_nitrous", &NewPeriodicAura<spell_darkmoon_tonk_nitrous>);
    RegisterPeriodicAura("spell_darkmoon_tonk_passive", &NewPeriodicAura<spell_darkmoon_tonk_passive>);
}
}
