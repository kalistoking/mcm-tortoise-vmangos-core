// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_zone_azshara
{
namespace
{
// Azuregos: Mark of Frost
struct spell_azuregos_mark_of_frost : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            return false;

        Unit* target = aura->GetTarget();
        if (aura->GetRemoveMode() == AURA_REMOVE_BY_DEATH)
            target->CastSpell(target, 23182, true, nullptr, aura);
        return true;
    }
};

template <class T>
AuraScript* NewDummyAura(SpellEntry const*)
{
    return new T();
}

void RegisterDummyAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_zone_azshara_dummy_auras()
{
    RegisterDummyAura("spell_azuregos_mark_of_frost", &NewDummyAura<spell_azuregos_mark_of_frost>);
}
}
