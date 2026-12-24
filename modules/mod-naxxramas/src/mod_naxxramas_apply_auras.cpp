// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"
#include "PlayerAI.h"

namespace mod_naxxramas
{
namespace
{
// Chains of Kel'Thuzad: an area charm; the charmed player also uses its helpful spells
struct spell_kelthuzad_chains : public AuraScript
{
    bool IsAoeCharm(Aura* /*aura*/) override
    {
        return true;
    }

    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        Player* player = aura->GetTarget()->ToPlayer();
        Unit* caster = aura->GetCaster();
        if (apply && player && player->AI() && caster && caster->IsCreature() && player->GetCharmerGuid() == caster->GetObjectGuid())
            player->AI()->enablePositiveSpells = true;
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

void AddSC_mod_naxxramas_apply_auras()
{
    RegisterApplyAura("spell_kelthuzad_chains", &NewApplyAura<spell_kelthuzad_chains>);
}
}
