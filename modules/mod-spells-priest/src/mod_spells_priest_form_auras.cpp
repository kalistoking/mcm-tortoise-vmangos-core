// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_priest
{
namespace
{
// Spirit of Redemption: full health and mana while it lasts, death at its end
struct spell_priest_spirit_of_redemption : public AuraScript
{
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        Unit* target = aura->GetTarget();
        if (apply)
        {
            // set stand state (expected in this form)
            if (target->IsPlayer() && !target->IsStandingUp())
                target->SetStandState(UNIT_STAND_STATE_STAND);

            target->SetPower(POWER_MANA, target->GetMaxPower(POWER_MANA));
            target->SetInvincibilityHpThreshold(target->GetMaxHealth());

            // cast visual on next tick
            target->m_Events.AddLambdaEventAtOffset([target]() { target->CastSpell(target, 25100, true); }, BATCHING_INTERVAL);
            return;
        }

        target->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_STUNNED);
        target->m_Events.AddLambdaEventAtOffset([target]()
        {
            target->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_STUNNED);
            target->SetInvincibilityHpThreshold(0);
            target->CastSpell(target, 27965, true);
        }, BATCHING_INTERVAL);
    }
};

template <class T>
AuraScript* NewFormAura(SpellEntry const*)
{
    return new T();
}

void RegisterFormAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_spells_priest_form_auras()
{
    RegisterFormAura("spell_priest_spirit_of_redemption", &NewFormAura<spell_priest_spirit_of_redemption>);
}
}
