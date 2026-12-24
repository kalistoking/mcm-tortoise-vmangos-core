// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_zulgurub
{
namespace
{
// Razzashi Serpent: the poison puts its target to sleep when it runs out
struct spell_razzashi_tranquilizing_poison : public AuraScript
{
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        if (!apply && aura->GetEffIndex() == EFFECT_INDEX_0 && aura->GetRemoveMode() == AURA_REMOVE_BY_EXPIRE)
            aura->GetTarget()->CastSpell(aura->GetTarget(), 24004, true);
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

void AddSC_mod_zulgurub_apply_auras()
{
    RegisterApplyAura("spell_razzashi_tranquilizing_poison", &NewApplyAura<spell_razzashi_tranquilizing_poison>);
}
}
