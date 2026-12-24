// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_item
{
namespace
{
// Arcane Shroud: stronger above level 60
struct spell_item_arcane_shroud : public AuraScript
{
    void OnBeforeRealApply(Aura* aura, bool /*apply*/) override
    {
        int const levelDiff = int(aura->GetTarget()->GetLevel()) - 60;
        if (levelDiff > 0)
            aura->GetModifier()->m_amount = std::trunc(aura->GetModifier()->m_amount + 2 * levelDiff);
    }
};

// The Eye of Diminution: stronger above level 60
struct spell_item_eye_of_diminution : public AuraScript
{
    void OnBeforeRealApply(Aura* aura, bool /*apply*/) override
    {
        int const levelDiff = int(aura->GetTarget()->GetLevel()) - 60;
        if (levelDiff > 0)
            aura->GetModifier()->m_amount = std::trunc(aura->GetModifier()->m_amount + levelDiff);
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

void AddSC_mod_spells_item_apply_auras()
{
    RegisterApplyAura("spell_item_arcane_shroud", &NewApplyAura<spell_item_arcane_shroud>);
    RegisterApplyAura("spell_item_eye_of_diminution", &NewApplyAura<spell_item_eye_of_diminution>);
}
}
