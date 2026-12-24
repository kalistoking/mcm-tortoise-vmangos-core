// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_event_lord_kazzak
{
namespace
{
// Mark of Kazzak: explodes on a target with no mana left to drain
struct spell_mark_of_kazzak : public AuraScript
{
    void OnPeriodicTickEnd(Aura* aura) override
    {
        Unit* target = aura->GetTarget();
        if (!target->IsAlive() || target->GetPower(POWER_MANA))
            return;

        target->CastSpell(target, 21058, true);
        aura->GetHolder()->SetAuraDuration(0);
    }
};

template <class T>
AuraScript* NewApplyAura(SpellEntry const*)
{
    return new T();
}

void RegisterApplyAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_event_lord_kazzak_apply_auras()
{
    RegisterApplyAura("spell_mark_of_kazzak", &NewApplyAura<spell_mark_of_kazzak>);
}
}
