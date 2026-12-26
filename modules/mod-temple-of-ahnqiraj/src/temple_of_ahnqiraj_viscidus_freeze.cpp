// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"
#include "Mcm/McmExtensions.h"

namespace mod_temple_of_ahnqiraj
{
namespace
{
// Viscidus Freeze: the hits that shatter the frozen boss
struct spell_viscidus_freeze : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit* victim, uint32, int32, Aura* aura, SpellEntry const* procSpell, uint32, uint32, uint32 cooldown) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_DUMMY)
            return {};

        // only physical hits count; the wand shot is marked as physical and does not
        if (procSpell && (GetSchoolMask(procSpell->School) != SPELL_SCHOOL_MASK_NORMAL || procSpell->Id == 5019))
            return SPELL_AURA_PROC_FAILED;

        int32 const hits = ++aura->GetModifier()->m_amount;
        if (hits == 50)
            DoScriptText(-1531044, owner);        // begins to crack
        else if (hits == 100)
            DoScriptText(-1531045, owner);        // looks ready to shatter
        else if (hits == 150)
        {
            owner->RemoveAurasDueToSpell(25937);
            int32 basepoints[MAX_EFFECT_INDEX] = {0, 0, 0};
            return owner->TriggerProccedSpell(victim, basepoints, 25938u, nullptr, aura, cooldown);
        }

        return SPELL_AURA_PROC_OK;
    }

    // The core starts no aura rows for an aura with an AuraScript: the thaw (the freeze removed) starts them here.
    // With the C++ boss they only write object data that it does not read.
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        if (apply)
            return;

        if (McmWorldHooks const* hooks = McmGetWorldHooks())
            if (hooks->auraEvent)
                hooks->auraEvent(aura, 1);
    }
};

template <class T>
AuraScript* GetAuraScript(SpellEntry const*)
{
    return new T();
}
}

void AddSC_viscidus_freeze_aura()
{
    Script* script0 = new Script;
    script0->Name = "spell_viscidus_freeze";
    script0->GetAuraScript = &GetAuraScript<spell_viscidus_freeze>;
    script0->RegisterSelf();
}
}
