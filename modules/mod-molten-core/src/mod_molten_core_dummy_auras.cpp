// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_molten_core
{
namespace
{
// Ragnaros: the submerge visual
struct spell_ragnaros_submerge_visual : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (!apply)
            return false;

        if (Unit* caster = aura->GetCaster())
        {
            caster->CastSpell(caster, 21107, true); // Ragnaros Submerge Fade
            caster->CastSpell(caster, 21859, true); // Ragnaros Submerge Effect
            caster->RemoveAurasDueToSpell(26234);   // Need remove Submerge Visual after apply
        }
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

void AddSC_mod_molten_core_dummy_auras()
{
    RegisterDummyAura("spell_ragnaros_submerge_visual", &NewDummyAura<spell_ragnaros_submerge_visual>);
}
}
