// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_event_lord_kazzak
{
namespace
{
// Twisted Reflection
struct spell_twisted_reflection : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit* victim, uint32, int32, Aura* aura, SpellEntry const*, uint32, uint32, uint32 cooldown) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_DUMMY)
            return {};

        int32 basepoints[MAX_EFFECT_INDEX] = {0, 0, 0};
        return owner->TriggerProccedSpell(victim, basepoints, 21064u, nullptr, aura, cooldown);
    }
};

template <class T>
AuraScript* GetAuraScript(SpellEntry const*)
{
    return new T();
}
}

void AddSC_lord_kazzak_auras()
{
    Script* script0 = new Script;
    script0->Name = "spell_twisted_reflection";
    script0->GetAuraScript = &GetAuraScript<spell_twisted_reflection>;
    script0->RegisterSelf();
}
}
