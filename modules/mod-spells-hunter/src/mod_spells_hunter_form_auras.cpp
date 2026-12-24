// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_hunter
{
namespace
{
// Scorpid Sting: Improved Scorpid Sting also takes stamina
struct spell_hunter_scorpid_sting : public AuraScript
{
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        if (aura->GetModifier()->m_miscvalue != STAT_STRENGTH)
            return;

        Unit* target = aura->GetTarget();
        if (!apply)
        {
            target->RemoveAurasDueToSpell(19486, aura->GetHolder());
            return;
        }

        Unit* caster = aura->GetCaster();
        if (!caster)
            return;

        int32 percent = 0;
        for (auto const& classScript : caster->GetAurasByType(SPELL_AURA_OVERRIDE_CLASS_SCRIPTS))
        {
            switch (classScript->GetModifier()->m_miscvalue)
            {
                case 2388: percent = 10; break; // Rank 1
                case 2389: percent = 20; break; // Rank 2
                case 2390: percent = 30; break; // Rank 3
            }
            if (percent)
                break;
        }

        if (int32 const stamina = int32(aura->GetModifier()->m_amount) * percent / 100)
            caster->CastCustomSpell(target, 19486, stamina, {}, {}, true);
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

void AddSC_mod_spells_hunter_form_auras()
{
    RegisterFormAura("spell_hunter_scorpid_sting", &NewFormAura<spell_hunter_scorpid_sting>);
}
}
