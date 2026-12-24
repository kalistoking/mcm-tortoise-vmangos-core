// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_druid
{
namespace
{
// Predatory Strikes
struct spell_druid_predatory_strikes : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        Player* player = aura->GetTarget()->ToPlayer();
        if (!player)
            return false;

        player->UpdateAttackPowerAndDamage();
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

void AddSC_mod_spells_druid_dummy_auras()
{
    RegisterDummyAura("spell_druid_predatory_strikes", &NewDummyAura<spell_druid_predatory_strikes>);
}
}
