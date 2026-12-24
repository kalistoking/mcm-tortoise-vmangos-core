// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_sunken_temple
{
namespace
{
// Hex of Jammal'an
struct spell_hex_of_jammalan : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            return false;

        Unit* target = aura->GetTarget();
        target->CastSpell(target, 12480, true, nullptr, aura);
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

void AddSC_mod_sunken_temple_dummy_auras()
{
    RegisterDummyAura("spell_hex_of_jammalan", &NewDummyAura<spell_hex_of_jammalan>);
}
}
