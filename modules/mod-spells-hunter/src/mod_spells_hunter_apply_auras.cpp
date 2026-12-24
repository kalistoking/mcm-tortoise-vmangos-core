// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_hunter
{
namespace
{
// Wyvern Sting: the damage over time begins when the sleep ends
struct spell_hunter_wyvern_sting_sleep : public AuraScript
{
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        Unit* target = aura->GetTarget();
        if (apply || target->HasAuraType(SPELL_AURA_MOD_STUN))
            return;

        Unit* caster = aura->GetCaster();
        if (!caster || !caster->IsPlayer())
            return;

        uint32 const spellId = aura->GetId() == 19386 ? 24131 : (aura->GetId() == 24132 ? 24134 : 24135);
        if (SpellEntry const* spellInfo = sSpellMgr.GetSpellEntry(spellId))
            caster->CastSpell(target, spellInfo, true, nullptr, aura);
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

void AddSC_mod_spells_hunter_apply_auras()
{
    RegisterApplyAura("spell_hunter_wyvern_sting_sleep", &NewApplyAura<spell_hunter_wyvern_sting_sleep>);
}
}
