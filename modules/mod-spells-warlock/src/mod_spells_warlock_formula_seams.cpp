// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "Creature.h"
#include "SpellAuras.h"

namespace mod_spells_warlock
{
namespace
{
class SpellsWarlockFormulaSeams : public WorldScript
{
public:
    SpellsWarlockFormulaSeams() : WorldScript("mod-spells-warlock_SpellsWarlockFormulaSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if ((id != MCM_HOOK_ABSORB_BONUS && id != MCM_HOOK_PERIODIC_BASE_DAMAGE &&
             id != MCM_HOOK_CHANNEL_DEATH_ITEM && id != MCM_HOOK_PERIODIC_HEAL_COST) || args->size < sizeof(McmHookAuraFormula))
            return false;
        auto* h = static_cast<McmHookAuraFormula*>(const_cast<McmHookArgs*>(args));
        Aura* aura = static_cast<Aura*>(h->aura);
        SpellEntry const* spell = aura->GetSpellProto();

        if (id == MCM_HOOK_PERIODIC_HEAL_COST)
        {
            // Health Funnel already cost its caster health
            if (spell->SpellFamilyName == SPELLFAMILY_WARLOCK && spell->IsFitToFamilyMask<CF_WARLOCK_HEALTH_FUNNEL>())
                h->value = 0.0f;
        }
        else if (id == MCM_HOOK_CHANNEL_DEATH_ITEM)
        {
            // one soul fragment when Shadowburn and Drain Soul sit on the same target; a Soul Shard needs a
            // target worth experience or honor that its caster tapped
            Player* caster = static_cast<Unit*>(h->caster)->ToPlayer();
            Unit* victim = static_cast<Unit*>(h->target);
            if (!caster)
                return true;
            if (spell->SpellFamilyName == SPELLFAMILY_WARLOCK && victim->HasAuraTypeByCaster(SPELL_AURA_CHANNEL_DEATH_ITEM, caster->GetObjectGuid()))
                h->value = 1.0f;
            else if (spell->EffectItemType[aura->GetEffIndex()] == 6265 &&
                     (!caster->IsHonorOrXPTarget(victim) || (victim->GetTypeId() == TYPEID_UNIT && !victim->ToCreature()->IsTappedBy(caster))))
                h->value = 1.0f;
        }
        else if (id == MCM_HOOK_ABSORB_BONUS)
        {
            // Shadow Ward gains a tenth of the spell power
            if (spell->SpellFamilyName == SPELLFAMILY_WARLOCK && spell->SpellIconID == 207 && spell->Category == 56)
                h->value = static_cast<Unit*>(h->caster)->SpellBaseDamageBonusDone(spell->GetSpellSchoolMask()) * 0.1f;
        }
        // Curse of Agony: the last third is stronger. A bound aura script does it itself.
        else if (spell->IsFitToFamily<SPELLFAMILY_WARLOCK, CF_WARLOCK_CURSE_OF_AGONY>() && !aura->GetHolder()->GetAuraScript())
            h->value += std::max((-1 + (int(aura->GetAuraTicks()) - 1) / 4) * (spell->CalculateSimpleValue(EFFECT_INDEX_0) / 2.0), 0.0);
        return true;
    }
};
}

namespace
{
// a Soulstone on a dead player offers the resurrection of its rank
class SpellsWarlockSoulstone : public WorldScript
{
public:
    SpellsWarlockSoulstone() : WorldScript("mod-spells-warlock_SpellsWarlockSoulstone") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id != MCM_HOOK_SELF_RESURRECT_CHOICE || args->size < sizeof(McmHookSelfResurrectChoice))
            return false;
        auto* h = static_cast<McmHookSelfResurrectChoice*>(const_cast<McmHookArgs*>(args));
        if (h->priority >= 2)
            return true;

        for (auto const& aura : static_cast<Player*>(h->player)->GetAurasByType(SPELL_AURA_DUMMY))
        {
            if (aura->GetSpellProto()->SpellVisual != 99 || aura->GetSpellProto()->SpellIconID != 92)
                continue;
            uint32 effect = 0;
            switch (aura->GetId())
            {
                case 20707: effect = 3026;  break;  // rank 1
                case 20762: effect = 20758; break;  // rank 2
                case 20763: effect = 20759; break;  // rank 3
                case 20764: effect = 20760; break;  // rank 4
                case 20765: effect = 20761; break;  // rank 5
                default:
                    sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Unhandled spell %u: S.Resurrection", aura->GetId());
                    continue;
            }
            h->spell_id = effect;
            h->priority = 2;
            break;
        }
        return true;
    }
};
}

void AddSC_mod_spells_warlock_formula_seams()
{
    new SpellsWarlockSoulstone();
    McmWantHook(MCM_HOOK_SELF_RESURRECT_CHOICE);
    new SpellsWarlockFormulaSeams();
    McmWantHook(MCM_HOOK_ABSORB_BONUS);
    McmWantHook(MCM_HOOK_PERIODIC_BASE_DAMAGE);
    McmWantHook(MCM_HOOK_CHANNEL_DEATH_ITEM);
    McmWantHook(MCM_HOOK_PERIODIC_HEAL_COST);
}
}
