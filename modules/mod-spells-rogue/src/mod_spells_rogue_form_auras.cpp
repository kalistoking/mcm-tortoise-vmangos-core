// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_rogue
{
namespace
{
// Stealth cancelled by hand also removes the Vanish buff
struct spell_rogue_stealth_cancel : public AuraScript
{
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        if (apply || aura->GetRemoveMode() != AURA_REMOVE_BY_CANCEL)
            return;

        aura->GetTarget()->RemoveAurasDueToSpellByCancel(11327);
        aura->GetTarget()->RemoveAurasDueToSpellByCancel(11329);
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

void AddSC_mod_spells_rogue_form_auras()
{
    RegisterFormAura("spell_rogue_stealth_cancel", &NewFormAura<spell_rogue_stealth_cancel>);
}
}
