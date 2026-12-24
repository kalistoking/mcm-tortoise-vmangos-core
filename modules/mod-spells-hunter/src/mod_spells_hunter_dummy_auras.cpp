// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_hunter
{
namespace
{
// Quest taming channels
struct spell_hunter_tame_quest : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        Unit* target = aura->GetTarget();
        if (apply || !target->IsAlive())
            return false;

        if (aura->GetRemoveMode() != AURA_REMOVE_BY_CHANNEL)
            return true;

        Unit* caster = aura->GetCaster();
        if (!caster || !caster->IsAlive())
            return true;

        uint32 finalSpellId = 0;
        switch (aura->GetId())
        {
            case 19548:
                finalSpellId = 19597;
                break;
            case 19674:
                finalSpellId = 19677;
                break;
            case 19687:
                finalSpellId = 19676;
                break;
            case 19688:
                finalSpellId = 19678;
                break;
            case 19689:
                finalSpellId = 19679;
                break;
            case 19692:
                finalSpellId = 19680;
                break;
            case 19693:
                finalSpellId = 19684;
                break;
            case 19694:
                finalSpellId = 19681;
                break;
            case 19696:
                finalSpellId = 19682;
                break;
            case 19697:
                finalSpellId = 19683;
                break;
            case 19699:
                finalSpellId = 19685;
                break;
            case 19700:
                finalSpellId = 19686;
                break;
            default:
                break;
        }

        if (finalSpellId)
            caster->CastSpell(target, finalSpellId, true, nullptr, aura);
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

void AddSC_mod_spells_hunter_dummy_auras()
{
    RegisterDummyAura("spell_hunter_tame_quest", &NewDummyAura<spell_hunter_tame_quest>);
}
}
