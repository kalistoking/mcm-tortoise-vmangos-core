// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_shaman
{
namespace
{
// Ghost Wolf replaces Water Walking
struct spell_shaman_ghost_wolf : public AuraScript
{
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        Unit* caster = aura->GetCaster();
        if (!apply || aura->GetEffIndex() != EFFECT_INDEX_0 || !caster)
            return;

        if (Aura* waterWalking = caster->GetAura(546, EFFECT_INDEX_0))
            caster->RemoveAura(waterWalking);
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

void AddSC_mod_spells_shaman_charge_auras()
{
    RegisterChargeAura("spell_shaman_ghost_wolf", &NewChargeAura<spell_shaman_ghost_wolf>);
}
}
