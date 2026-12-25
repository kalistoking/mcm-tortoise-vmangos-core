// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_miscellaneous
{
namespace
{
// Thaumaturgy Channel
struct spell_thaumaturgy_channel : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        spellInfo = sSpellMgr.GetSpellEntry(21029);
    }

    // the channel ends with one more cast, however it ends
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        if (apply)
            return;

        if (Unit* caster = aura->GetCaster())
            caster->CastSpell(caster, 21029, true, nullptr, aura);
    }
};

// Restoration: a tenth of health and mana
struct spell_restoration_tick : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        Unit* target = aura->GetTriggerTarget();
        target->DealHeal(target, target->GetMaxHealth() / 10, aura->GetSpellProto());

        if (int32 mana = target->GetMaxPower(POWER_MANA))
            target->EnergizeBySpell(target, 23493, mana / 10, POWER_MANA);
        spellInfo = nullptr;
    }
};

// Forsaken Skills: a random one of the skill spells
struct spell_forsaken_skills : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        aura->GetTarget()->CastSpell(aura->GetTarget(), urand(0, 14) + 7038, true, nullptr, aura);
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

void AddSC_mod_miscellaneous_periodic_auras()
{
    RegisterPeriodicAura("spell_thaumaturgy_channel", &NewPeriodicAura<spell_thaumaturgy_channel>);
    RegisterPeriodicAura("spell_restoration_tick", &NewPeriodicAura<spell_restoration_tick>);
    RegisterPeriodicAura("spell_forsaken_skills", &NewPeriodicAura<spell_forsaken_skills>);
}
}
