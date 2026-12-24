// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_zulgurub
{
namespace
{
// Hakkar's Blood Siphon
struct spell_hakkar_blood_siphon : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            return false;

        aura->GetTarget()->RemoveAurasDueToSpell(24321); // Poisonous Blood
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

void AddSC_mod_zulgurub_dummy_auras()
{
    RegisterDummyAura("spell_hakkar_blood_siphon", &NewDummyAura<spell_hakkar_blood_siphon>);
}
}
