// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_temple_of_ahnqiraj
{
namespace
{
// Vekniss Wasp: Itch
struct spell_vekniss_wasp_itch : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            return false;

        if (aura->GetRemoveMode() == AURA_REMOVE_BY_EXPIRE)
            if (Unit* caster = aura->GetCaster())
                caster->CastSpell(aura->GetTarget(), aura->GetId() == 25185 ? 25187 : 26078, true);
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

void AddSC_mod_temple_of_ahnqiraj_dummy_auras()
{
    RegisterDummyAura("spell_vekniss_wasp_itch", &NewDummyAura<spell_vekniss_wasp_itch>);
}
}
