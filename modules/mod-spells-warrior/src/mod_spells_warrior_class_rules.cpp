// SPDX-License-Identifier: GPL-2.0-or-later
// Warrior class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"

namespace mod_spells_warrior
{
namespace
{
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
                    player->CastSpell(player, SPELL_ID_PASSIVE_BATTLE_STANCE, true);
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
    McmWantHook(MCM_HOOK_COMBO_POINT_ERROR);
    McmWantHook(MCM_HOOK_UNIT_ATTACK_OUTCOME);
    McmWantHook(MCM_HOOK_REACTIVE_COMBO_END);
    McmWantHook(MCM_HOOK_PLAYER_SPELLS_LOADED);
}
}
