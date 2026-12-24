// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "SpellAuras.h"

namespace mod_spells_druid
{
namespace
{
class SpellsDruidFormulaSeams : public WorldScript
{
public:
    SpellsDruidFormulaSeams() : WorldScript("mod-spells-druid_SpellsDruidFormulaSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if ((id != MCM_HOOK_DOT_BASE_DAMAGE && id != MCM_HOOK_AURA_STAT_CHANGED) || args->size < sizeof(McmHookAuraFormula))
            return false;
        auto* h = static_cast<McmHookAuraFormula*>(const_cast<McmHookArgs*>(args));
        Aura* aura = static_cast<Aura*>(h->aura);
        SpellEntry const* spell = aura->GetSpellProto();

        if (id == MCM_HOOK_AURA_STAT_CHANGED)
        {
            // Faerie Fire also keeps its target from hiding
            if (spell->SpellIconID == 109 && spell->IsFitToFamily<SPELLFAMILY_DRUID, CF_DRUID_FAERIE_FIRE>())
            {
                Unit* target = static_cast<Unit*>(h->target);
                target->ApplySpellDispelImmunity(spell, DISPEL_STEALTH, h->apply != 0);
                target->ApplySpellDispelImmunity(spell, DISPEL_INVISIBILITY, h->apply != 0);
            }
            return true;
        }

#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_11_2
        // Rip: AP * cp / 100, at most four combo points
        Player* player = static_cast<Unit*>(h->caster)->ToPlayer();
        if (player && spell->SpellFamilyName == SPELLFAMILY_DRUID && spell->IsFitToFamilyMask<CF_DRUID_RIP_BITE>())
        {
            uint8 const cp = std::min<uint8>(player->GetComboPoints(), 4);
            h->value += player->GetTotalAttackPowerValue(BASE_ATTACK) * cp / 100;
        }
#endif
        return true;
    }
};
}

void AddSC_mod_spells_druid_formula_seams()
{
    new SpellsDruidFormulaSeams();
    McmWantHook(MCM_HOOK_DOT_BASE_DAMAGE);
    McmWantHook(MCM_HOOK_AURA_STAT_CHANGED);
}
}
