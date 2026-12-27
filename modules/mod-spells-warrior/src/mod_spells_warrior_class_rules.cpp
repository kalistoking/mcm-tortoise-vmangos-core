// SPDX-License-Identifier: GPL-2.0-or-later
// Warrior class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "SpellEntry.h"
#include "Player.h"

namespace mod_spells_warrior
{
namespace
{
constexpr uint32 SPELL_PASSIVE_BATTLE_STANCE = 2457;
constexpr uint32 GROUP_SHOUT = 12;                        // McmHookSpellClassTraits::group

// What the generic spell code is to do for this class's spells (SpellClassTraits, SpellDefines.h).
void SpellTraits(McmHookSpellClassTraits& h)
{
    SpellEntry const& spell = *static_cast<SpellEntry const*>(h.spell_info);
    if (spell.SpellFamilyName != SPELLFAMILY_WARRIOR)
        return;

    // Execute is never dodged or resisted and lands with the spell batch
    if (spell.IsFitToFamilyMask<CF_WARRIOR_EXECUTE>())
        h.traits |= SPELL_CLASS_NEVER_AVOIDED | SPELL_CLASS_MUST_DELAY;

    // Retaliation's counterattack is cast by the aura and still triggers procs
    if (spell.IsFitToFamilyMask<CF_WARRIOR_RETALIATION>())
        h.traits |= SPELL_CLASS_CAN_TRIGGER_PROCS;

    if (spell.SpellFamilyFlags & uint64(0x00008000010000))
    {
        // one shout per warrior
        h.group = GROUP_SHOUT;
        h.group_rules = EXCLUSIVE_GROUP_ONE_PER_CASTER;
    }
}

class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-warrior_ClassRules") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
#if SUPPORTED_CLIENT_BUILD <= CLIENT_BUILD_1_6_1
            // before patch 1.7 a stance change cancels what the new stance cannot cast
            case MCM_HOOK_SHAPESHIFT_BOOSTED:
            {
                if (args->size < sizeof(McmHookShapeshiftAura))
                    return false;
                auto* h = static_cast<McmHookShapeshiftAura*>(const_cast<McmHookArgs*>(args));
                Unit* target = static_cast<Unit*>(h->unit);
                if (!h->apply || target->GetTypeId() != TYPEID_PLAYER || target->GetClass() != CLASS_WARRIOR)
                    return true;
                Unit::SpellAuraHolderMap& auras = target->GetSpellAuraHolderMap();
                for (auto itr = auras.begin(); itr != auras.end();)
                {
                    if (!itr->second->IsPassive() && itr->second->GetSpellProto()->GetErrorAtShapeshiftedCast(ShapeshiftForm(h->form)) != SPELL_CAST_OK)
                    {
                        target->RemoveAurasDueToSpell(itr->second->GetId());
                        itr = auras.begin();
                    }
                    else
                        ++itr;
                }
                return true;
            }
#endif
            case MCM_HOOK_SPELL_CLASS_TRAITS:
            {
                if (args->size < sizeof(McmHookSpellClassTraits))
                    return false;
                SpellTraits(*static_cast<McmHookSpellClassTraits*>(const_cast<McmHookArgs*>(args)));
                return true;
            }
            case MCM_HOOK_COMBO_POINT_ERROR:
            {
                if (args->size < sizeof(McmHookComboPointError))
                    return false;
                auto* h = static_cast<McmHookComboPointError*>(const_cast<McmHookArgs*>(args));
                // warriors have no real combo points client side: Overpower's use is marked by them
                if (static_cast<Unit*>(h->caster)->GetClass() == CLASS_WARRIOR)
                    h->result = SPELL_FAILED_BAD_TARGETS;
                return true;
            }
            case MCM_HOOK_UNIT_ATTACK_OUTCOME:
            {
                if (args->size < sizeof(McmHookUnitAttackOutcome))
                    return false;
                auto* h = static_cast<McmHookUnitAttackOutcome*>(const_cast<McmHookArgs*>(args));
                // Overpower on the victim's dodge
                Unit* unit = static_cast<Unit*>(h->unit);
                if (h->is_victim || !(h->proc_extra & PROC_EX_DODGE) || !h->target || !unit->IsPlayer() || unit->GetClass() != CLASS_WARRIOR)
                    return false;
                Unit* victim = static_cast<Unit*>(h->target);
                static_cast<Player*>(unit)->AddComboPoints(victim, 1);
                unit->StartReactiveTimer(REACTIVE_OVERPOWER, victim->GetObjectGuid());
                return true;
            }
            case MCM_HOOK_REACTIVE_COMBO_END:
            {
                if (args->size < sizeof(McmHookUnit))
                    return false;
                auto* h = static_cast<McmHookUnit*>(const_cast<McmHookArgs*>(args));
                Unit* unit = static_cast<Unit*>(h->unit);
                if (unit->IsPlayer() && unit->GetClass() == CLASS_WARRIOR)
                    static_cast<Player*>(unit)->ClearComboPoints();
                return true;
            }
            case MCM_HOOK_PLAYER_SPELLS_LOADED:
            {
                if (args->size < sizeof(McmHookUnit))
                    return false;
                auto* h = static_cast<McmHookUnit*>(const_cast<McmHookArgs*>(args));
                // A warrior without a saved stance gets Battle Stance. Only after the spells: learning 2457 casts it itself
                // (SPELL_ATTR_EX_CAST_WHEN_LEARNED), and a second cast would hit the cooldown of the first.
                Player* player = static_cast<Unit*>(h->unit)->ToPlayer();
                if (player && player->GetClass() == CLASS_WARRIOR && !player->HasAuraType(SPELL_AURA_MOD_SHAPESHIFT))
                    player->CastSpell(player, SPELL_PASSIVE_BATTLE_STANCE, true);
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_warrior_class_rules()
{
    new ClassRules();
#if SUPPORTED_CLIENT_BUILD <= CLIENT_BUILD_1_6_1
    McmWantHook(MCM_HOOK_SHAPESHIFT_BOOSTED);
#endif
    McmWantHook(MCM_HOOK_SPELL_CLASS_TRAITS);
    McmWantHook(MCM_HOOK_COMBO_POINT_ERROR);
    McmWantHook(MCM_HOOK_UNIT_ATTACK_OUTCOME);
    McmWantHook(MCM_HOOK_REACTIVE_COMBO_END);
    McmWantHook(MCM_HOOK_PLAYER_SPELLS_LOADED);
}
}
