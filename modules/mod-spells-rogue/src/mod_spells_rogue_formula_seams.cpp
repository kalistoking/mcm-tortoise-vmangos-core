// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "SpellAuras.h"

namespace mod_spells_rogue
{
namespace
{
class SpellsRogueFormulaSeams : public WorldScript
{
public:
    SpellsRogueFormulaSeams() : WorldScript("mod-spells-rogue_SpellsRogueFormulaSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if ((id != MCM_HOOK_DOT_BASE_DAMAGE) || args->size < sizeof(McmHookAuraFormula))
            return false;
        auto* h = static_cast<McmHookAuraFormula*>(const_cast<McmHookArgs*>(args));
        Aura* aura = static_cast<Aura*>(h->aura);
        SpellEntry const* spell = aura->GetSpellProto();

#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_11_2
        Unit* caster = static_cast<Unit*>(h->caster);
        if (spell->SpellFamilyName != SPELLFAMILY_ROGUE)
            return false;

        // Rupture: AP * cp / 100, at most three combo points
        if (spell->IsFitToFamilyMask<CF_ROGUE_RUPTURE>())
        {
            if (Player* player = caster->ToPlayer())
            {
                uint8 const cp = std::min<uint8>(player->GetComboPoints(), 3);
                h->value += player->GetTotalAttackPowerValue(BASE_ATTACK) * cp / 100;
            }
        }
        else if (spell->IsFitToFamilyMask<CF_ROGUE_GARROTE>())
            h->value += caster->GetTotalAttackPowerValue(BASE_ATTACK) * 0.03f;
#endif
        return true;
    }
};
}

void AddSC_mod_spells_rogue_formula_seams()
{
    new SpellsRogueFormulaSeams();
    McmWantHook(MCM_HOOK_DOT_BASE_DAMAGE);
}
}
