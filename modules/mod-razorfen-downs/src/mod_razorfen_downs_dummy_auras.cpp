// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_razorfen_downs
{
namespace
{
// Belnistrasz's idol shutdown visual
struct spell_belnistrasz_idol_shutdown : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            return false;

        if (aura->GetRemoveMode() != AURA_REMOVE_BY_DEATH)
            if (Unit* caster = aura->GetCaster())
                caster->CastSpell(caster, 12816, true);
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

void AddSC_mod_razorfen_downs_dummy_auras()
{
    RegisterDummyAura("spell_belnistrasz_idol_shutdown", &NewDummyAura<spell_belnistrasz_idol_shutdown>);
}
}
