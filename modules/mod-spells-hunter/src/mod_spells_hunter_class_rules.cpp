// SPDX-License-Identifier: GPL-2.0-or-later
// Hunter class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"

namespace mod_spells_hunter
{
namespace
{
class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-hunter_ClassRules") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_PLAYER_KEEPS_PETS:
            {
                if (args->size < sizeof(McmHookPlayerQuery))
                    return false;
                auto* h = static_cast<McmHookPlayerQuery*>(const_cast<McmHookArgs*>(args));
                if (static_cast<Player*>(h->player)->GetClass() == CLASS_HUNTER)
                    h->answer = 1;
                return true;
            }
            case MCM_HOOK_REACTIVE_DEFENSE:
            {
                if (args->size < sizeof(McmHookReactiveDefense))
                    return false;
                auto* h = static_cast<McmHookReactiveDefense*>(const_cast<McmHookArgs*>(args));
                // a hunter's parry opens Counterattack, not Mongoose Bite's defense state
                Unit* unit = static_cast<Unit*>(h->unit);
                if (h->outcome != PROC_EX_PARRY || unit->GetClass() != CLASS_HUNTER)
                    return true;
                Unit* attacker = static_cast<Unit*>(h->target);
                unit->ModifyAuraState(AURA_STATE_HUNTER_PARRY, true);
                unit->StartReactiveTimer(REACTIVE_HUNTER_PARRY, attacker->GetObjectGuid());
                if (Player* me = unit->ToPlayer())
                    me->AddComboPoints(attacker, 1);
                h->skip = 1;
                return true;
            }
            case MCM_HOOK_UNIT_ATTACK_OUTCOME:
            {
                if (args->size < sizeof(McmHookUnitAttackOutcome))
                    return false;
                auto* h = static_cast<McmHookUnitAttackOutcome*>(const_cast<McmHookArgs*>(args));
                // Kill Command on a critical hit, by the hunter or by the hunter's pet
                if (h->is_victim || !(h->proc_extra & PROC_EX_CRITICAL_HIT) || !h->target)
                    return false;
                Unit* unit = static_cast<Unit*>(h->unit);
                Unit* victim = static_cast<Unit*>(h->target);
                if (unit->IsPlayer() && unit->GetClass() == CLASS_HUNTER)
                {
                    unit->ModifyAuraState(AURA_STATE_CRIT, true);
                    unit->StartReactiveTimer(REACTIVE_CRIT, victim->GetObjectGuid());
                }
                else if (Unit* owner = unit->GetOwner())
                {
                    if (owner->IsPlayer() && owner->GetClass() == CLASS_HUNTER)
                    {
                        owner->ModifyAuraState(AURA_STATE_PET_CRIT, true);
                        owner->StartReactiveTimer(REACTIVE_PET_CRIT, victim->GetObjectGuid());
                    }
                }
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_hunter_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_PLAYER_KEEPS_PETS);
    McmWantHook(MCM_HOOK_REACTIVE_DEFENSE);
    McmWantHook(MCM_HOOK_UNIT_ATTACK_OUTCOME);
}
}
