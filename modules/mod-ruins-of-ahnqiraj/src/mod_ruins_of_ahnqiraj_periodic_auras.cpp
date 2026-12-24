// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_ruins_of_ahnqiraj
{
namespace
{
// Consume: a tenth of the health
struct spell_consume_damage : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        Unit* target = aura->GetTriggerTarget();
        ObjectGuid const casterGuid = aura->GetSpellProto()->HasAttribute(SPELL_ATTR_WEARER_CASTS_PROC_TRIGGER) ? aura->GetTarget()->GetObjectGuid() : aura->GetCasterGuid();
        int32 damage = target->GetMaxHealth() * 10 / 100;
        target->CastCustomSpell(target, 25373, damage, {}, {}, true, nullptr, aura, casterGuid);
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

void AddSC_mod_ruins_of_ahnqiraj_periodic_auras()
{
    RegisterPeriodicAura("spell_consume_damage", &NewPeriodicAura<spell_consume_damage>);
}
}
