// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "SpellAuras.h"

namespace mod_spells_priest
{
namespace
{
class SpellsPriestFormulaSeams : public WorldScript
{
public:
    SpellsPriestFormulaSeams() : WorldScript("mod-spells-priest_SpellsPriestFormulaSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if ((id != MCM_HOOK_ABSORB_BONUS && id != MCM_HOOK_PERIODIC_BASE_DAMAGE) || args->size < sizeof(McmHookAuraFormula))
            return false;
        auto* h = static_cast<McmHookAuraFormula*>(const_cast<McmHookArgs*>(args));
        Aura* aura = static_cast<Aura*>(h->aura);
        SpellEntry const* spell = aura->GetSpellProto();

        if (spell->SpellFamilyName != SPELLFAMILY_PRIEST)
            return false;

        if (id == MCM_HOOK_ABSORB_BONUS)
        {
            // Power Word: Shield gains a tenth of the healing bonus
            if (spell->IsFitToFamilyMask<CF_PRIEST_POWER_WORD_SHIELD>())
                h->value = static_cast<Unit*>(h->caster)->SpellBaseHealingBonusDone(spell->GetSpellSchoolMask()) * 0.1f;
        }
        // Starshards grows with its ticks
        else if (spell->IsFitToFamily<SPELLFAMILY_PRIEST, CF_PRIEST_STARSHARDS>())
            h->value += std::max((-1 + (int(aura->GetAuraTicks()) - 1) / 2) * (spell->CalculateSimpleValue(EFFECT_INDEX_0) / 3.0), 0.0);
        return true;
    }
};

// Spirit of Redemption: 20711 the talent, 27827 the spirit, 27965 the damage that ends it
class SpellsPriestRedemption : public WorldScript
{
public:
    SpellsPriestRedemption() : WorldScript("mod-spells-priest_SpellsPriestRedemption") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id == MCM_HOOK_BG_OBJECT_REFUSED && args->size >= sizeof(McmHookBgObject))
        {
            auto* h = static_cast<McmHookBgObject*>(const_cast<McmHookArgs*>(args));
            Player* player = static_cast<Player*>(h->player);
            if (player->GetClass() == CLASS_PRIEST && player->HasAura(27827))
                h->refuse = 1;
            return true;
        }
        if ((id != MCM_HOOK_KILL_REFUSED && id != MCM_HOOK_KILL_NO_HONOR && id != MCM_HOOK_DEATH_REPLACED) || args->size < sizeof(McmHookKill))
            return false;

        auto* h = static_cast<McmHookKill*>(const_cast<McmHookArgs*>(args));
        Unit* victim = static_cast<Unit*>(h->victim);
        SpellEntry const* spell = static_cast<SpellEntry const*>(h->spell_info);
        bool const ownEnding = spell && spell->Id == 27965;

        if (id == MCM_HOOK_KILL_REFUSED)
        {
            // the spirit is not killed a second time
            if (victim->HasAura(27827))
                h->answer = 1;
        }
        else if (id == MCM_HOOK_KILL_NO_HONOR)
        {
            if (ownEnding)
                h->answer = 1;
        }
        else
        {
            Player* priest = victim->ToPlayer();
            if (!priest || priest->GetClass() != CLASS_PRIEST || ownEnding || !priest->HasAura(20711))
                return true;

            priest->InterruptNonMeleeSpells(false);

            // the self-resurrection of the real death survives the removal of the auras
            uint32 resurrectSpell = priest->GetUInt32Value(PLAYER_SELF_RES_SPELL);
            if (!resurrectSpell)
                resurrectSpell = priest->SelectResurrectionSpellId();

            priest->RemoveAllAurasOnDeath();
            priest->SetUInt32Value(PLAYER_SELF_RES_SPELL, resurrectSpell);
            priest->CastCustomSpell(priest, 27827, priest->GetMaxHealth(), {}, {}, true);
            h->answer = 1;
        }
        return true;
    }
};
}

void AddSC_mod_spells_priest_formula_seams()
{
    new SpellsPriestFormulaSeams();
    McmWantHook(MCM_HOOK_ABSORB_BONUS);
    McmWantHook(MCM_HOOK_PERIODIC_BASE_DAMAGE);
    new SpellsPriestRedemption();
    McmWantHook(MCM_HOOK_BG_OBJECT_REFUSED);
    McmWantHook(MCM_HOOK_KILL_REFUSED);
    McmWantHook(MCM_HOOK_KILL_NO_HONOR);
    McmWantHook(MCM_HOOK_DEATH_REPLACED);
}
}
