// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_item
{
namespace
{
// Netherwind Focus: one charge
struct spell_item_netherwind_focus : public AuraScript
{
    void OnBeforeRealApply(Aura* aura, bool apply) override
    {
        if (apply && aura->GetTarget()->IsPlayer())
            aura->GetHolder()->SetAuraCharges(1);
    }
};

template <class T>
AuraScript* NewChargeAura(SpellEntry const*)
{
    return new T();
}

void RegisterChargeAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_spells_item_charge_auras()
{
    RegisterChargeAura("spell_item_netherwind_focus", &NewChargeAura<spell_item_netherwind_focus>);
}
}
