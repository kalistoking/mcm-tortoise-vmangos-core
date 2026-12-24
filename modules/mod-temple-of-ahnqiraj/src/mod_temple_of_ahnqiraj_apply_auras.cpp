// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_temple_of_ahnqiraj
{
namespace
{
// Princess Huhuran: Wyvern Sting takes the closest targets
struct spell_huhuran_wyvern_sting_targets : public SpellScript
{
    void OnSetTargetMap(Spell* /*spell*/, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& /*unMaxTargets*/, bool& selectClosestTargets) const override
    {
        selectClosestTargets = true;
    }
};

// and a dispelled sting poisons its target
struct spell_huhuran_wyvern_sting : public AuraScript
{
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        if (apply || aura->GetRemoveMode() != AURA_REMOVE_BY_DISPEL)
            return;

        Unit* target = aura->GetTarget();
        if (Unit* caster = aura->GetCaster())
            caster->CastSpell(target, 26233, true);
        else
            target->CastSpell(target, 26233, true);
    }
};

SpellScript* NewWyvernStingSpell(SpellEntry const*)
{
    return new spell_huhuran_wyvern_sting_targets();
}

AuraScript* NewWyvernStingAura(SpellEntry const*)
{
    return new spell_huhuran_wyvern_sting();
}
}

void AddSC_mod_temple_of_ahnqiraj_apply_auras()
{
    Script* script = new Script;
    script->Name = "spell_huhuran_wyvern_sting";
    script->GetSpellScript = &NewWyvernStingSpell;
    script->GetAuraScript = &NewWyvernStingAura;
    script->RegisterSelf();
}
}
