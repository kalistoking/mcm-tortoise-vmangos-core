// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "SpellAuras.h"

namespace mod_spells_paladin
{
namespace
{
class SpellsPaladinFormulaSeams : public WorldScript
{
public:
    SpellsPaladinFormulaSeams() : WorldScript("mod-spells-paladin_SpellsPaladinFormulaSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id == MCM_HOOK_HEALING_TAKEN_FLAT && args->size >= sizeof(McmHookHealingTakenFlat))
        {
            BlessingOfLight(static_cast<McmHookHealingTakenFlat*>(const_cast<McmHookArgs*>(args)));
            return true;
        }
        if ((id != MCM_HOOK_PERIODIC_BASE_DAMAGE && id != MCM_HOOK_AURA_STAT_CHANGED) || args->size < sizeof(McmHookAuraFormula))
            return false;
        auto* h = static_cast<McmHookAuraFormula*>(const_cast<McmHookArgs*>(args));
        Aura* aura = static_cast<Aura*>(h->aura);
        SpellEntry const* spell = aura->GetSpellProto();

        if (id == MCM_HOOK_PERIODIC_BASE_DAMAGE)
        {
            // Consecration recalculates its damage on each tick
            if (spell->IsFitToFamily<SPELLFAMILY_PALADIN, CF_PALADIN_CONSECRATION>())
                h->value = static_cast<Unit*>(h->caster)->SpellDamageBonusDone(static_cast<Unit*>(h->target), spell, aura->GetEffIndex(),
                           aura->GetBasePoints(), DOT, aura->GetStackAmount());
        }
        // Seal of the Crusader attacks faster and hits softer, at the same damage per second
        else if (spell->IsFitToFamily<SPELLFAMILY_PALADIN, CF_PALADIN_SEAL_OF_THE_CRUSADER>() &&
                 aura->GetModifier()->m_auraname == SPELL_AURA_MOD_ATTACKSPEED)
        {
            float const amount = aura->GetModifier()->m_amount;
            static_cast<Unit*>(h->target)->HandleStatModifier(UNIT_MOD_DAMAGE_MAINHAND, TOTAL_PCT, (-100.0f * amount) / (amount + 100.0f), h->apply != 0);
        }
        return true;
    }

private:
    // Blessing of Light dummy effects: healing taken from Holy Light and Flash of Light
    static void BlessingOfLight(McmHookHealingTakenFlat* h)
    {
        SpellEntry const* heal = static_cast<SpellEntry const*>(h->spell_info);
        if (!heal->IsFitToFamily<SPELLFAMILY_PALADIN, CF_PALADIN_FLASH_OF_LIGHT1, CF_PALADIN_HOLY_LIGHT2>())
            return;

        for (auto const& i : static_cast<Unit*>(h->target)->GetAurasByType(SPELL_AURA_DUMMY))
        {
            if (!i->GetSpellProto()->IsFitToFamilyMask<CF_PALADIN_BLESSINGS>() || i->GetSpellProto()->SpellVisual != 300)
                continue;
            // Holy Light
            if (heal->IsFitToFamilyMask<CF_PALADIN_HOLY_LIGHT2>() && i->GetEffIndex() == EFFECT_INDEX_0)
                h->bonus += i->GetModifier()->m_amount;
            // Flash of Light
            else if (heal->IsFitToFamilyMask<CF_PALADIN_FLASH_OF_LIGHT1>() && i->GetEffIndex() == EFFECT_INDEX_1)
                h->bonus += i->GetModifier()->m_amount;
        }
    }
};
}

void AddSC_mod_spells_paladin_formula_seams()
{
    new SpellsPaladinFormulaSeams();
    McmWantHook(MCM_HOOK_PERIODIC_BASE_DAMAGE);
    McmWantHook(MCM_HOOK_AURA_STAT_CHANGED);
    McmWantHook(MCM_HOOK_HEALING_TAKEN_FLAT);
}
}
