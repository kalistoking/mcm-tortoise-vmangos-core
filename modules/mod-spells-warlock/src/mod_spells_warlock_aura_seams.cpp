// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "SpellAuras.h"

namespace mod_spells_warlock
{
namespace
{
class SpellsWarlockAuraSeams : public WorldScript
{
public:
    SpellsWarlockAuraSeams() : WorldScript("mod-spells-warlock_SpellsWarlockAuraSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id != MCM_HOOK_MANA_LEECHED || args->size < sizeof(McmHookManaLeeched))
            return false;
        auto* h = static_cast<McmHookManaLeeched*>(const_cast<McmHookArgs*>(args));
        Unit* caster = static_cast<Unit*>(h->caster);

        // Improved Drain Mana
        if (Aura* rank2 = caster->GetAura(18393, EFFECT_INDEX_0))
        {
            h->damageSpell = rank2->GetHolder()->GetSpellProto();
            h->damageShare = 0.3f;
        }
        else if (Aura* rank1 = caster->GetAura(17864, EFFECT_INDEX_0))
        {
            h->damageSpell = rank1->GetHolder()->GetSpellProto();
            h->damageShare = 0.15f;
        }
        return true;
    }
};
}

void AddSC_mod_spells_warlock_aura_seams()
{
    new SpellsWarlockAuraSeams();
    McmWantHook(MCM_HOOK_MANA_LEECHED);
}
}
