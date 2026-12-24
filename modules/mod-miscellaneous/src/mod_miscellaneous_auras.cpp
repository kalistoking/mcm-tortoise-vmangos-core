// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_miscellaneous
{
namespace
{
// Illusion Passive
struct spell_illusion_passive : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit*, uint32, int32, Aura* aura, SpellEntry const*, uint32, uint32, uint32) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_DUMMY)
            return {};

        if (Creature* creature = owner->ToCreature())
            creature->DespawnOrUnsummon(1);
        return SPELL_AURA_PROC_OK;
    }
};

// Curse of Mending
struct spell_curse_of_mending : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit* victim, uint32, int32, Aura* aura, SpellEntry const* procSpell, uint32, uint32, uint32 cooldown) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_PROC_TRIGGER_SPELL)
            return {};

        // a positive spell that belongs on the other side of the hit
        SpellEntry const* triggerSpell = sSpellMgr.GetSpellEntry(aura->GetSpellProto()->EffectTriggerSpell[aura->GetEffIndex()]);
        if (!triggerSpell)
            return SPELL_AURA_PROC_FAILED;

        int32 basepoints[MAX_EFFECT_INDEX] = {0, 0, 0};
        return owner->TriggerProccedSpell(victim, basepoints, triggerSpell, nullptr, aura, cooldown, owner->GetObjectGuid(), procSpell);
    }
};

template <class T>
AuraScript* GetAuraScript(SpellEntry const*)
{
    return new T();
}
}

void AddSC_miscellaneous_auras()
{
    Script* script0 = new Script;
    script0->Name = "spell_illusion_passive";
    script0->GetAuraScript = &GetAuraScript<spell_illusion_passive>;
    script0->RegisterSelf();
    Script* script1 = new Script;
    script1->Name = "spell_curse_of_mending";
    script1->GetAuraScript = &GetAuraScript<spell_curse_of_mending>;
    script1->RegisterSelf();
}
}
