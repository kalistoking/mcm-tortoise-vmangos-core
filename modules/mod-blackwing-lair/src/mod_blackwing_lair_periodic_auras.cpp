// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_blackwing_lair
{
namespace
{
// Brood Affliction: Bronze, a quarter of the ticks stun
struct spell_brood_affliction_bronze : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        if (urand(0, 3) < 1)
            aura->GetTarget()->CastSpell(aura->GetTarget(), 23171, true, nullptr, aura);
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

void AddSC_mod_blackwing_lair_periodic_auras()
{
    RegisterPeriodicAura("spell_brood_affliction_bronze", &NewPeriodicAura<spell_brood_affliction_bronze>);
}
}
