// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_blackwing_lair
{
namespace
{
// Burning Adrenaline: the victim explodes on death
struct spell_vaelastrasz_burning_adrenaline : public AuraScript
{
    void OnAfterApply(Aura* aura, bool apply) override
    {
        if (!apply && aura->GetModifier()->m_auraname == SPELL_AURA_PERIODIC_TRIGGER_SPELL && aura->GetRemoveMode() == AURA_REMOVE_BY_DEATH)
            aura->GetTarget()->CastSpell(aura->GetTarget(), 23478, true);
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

void AddSC_mod_blackwing_lair_charge_auras()
{
    RegisterChargeAura("spell_vaelastrasz_burning_adrenaline", &NewChargeAura<spell_vaelastrasz_burning_adrenaline>);
}
}
