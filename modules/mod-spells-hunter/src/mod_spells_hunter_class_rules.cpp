// SPDX-License-Identifier: GPL-2.0-or-later
// Hunter class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "SpellEntry.h"
#include "Player.h"

namespace mod_spells_hunter
{
namespace
{
// exclusivity groups (McmHookSpellClassTraits::group)
constexpr uint32 GROUP_STING = 4;
constexpr uint32 GROUP_ASPECT = 6;

// one aspect per hunter, and ranks of one do not stack between hunters
void Aspect(McmHookSpellClassTraits& h)
{
    h.group = GROUP_ASPECT;
    h.group_rules = EXCLUSIVE_GROUP_ONE_PER_CASTER | EXCLUSIVE_GROUP_ONE_RANK_PER_TARGET;
}

// What the generic spell code is to do for this class's spells (SpellClassTraits, SpellDefines.h).
void SpellTraits(McmHookSpellClassTraits& h)
{
    SpellEntry const& spell = *static_cast<SpellEntry const*>(h.spell_info);
    // the one hunter aspect with the generic family
    if (spell.SpellFamilyName == SPELLFAMILY_GENERIC && (spell.Extra & SPELL_EXTRA_ASPECT))
        Aspect(h);
    if (spell.SpellFamilyName != SPELLFAMILY_HUNTER)
        return;

    // Explosive and Immolation Trap effects and the Frost Trap aura proc although an aura casts them
    if (spell.IsFitToFamilyMask<CF_HUNTER_FIRE_TRAP_EFFECTS, CF_HUNTER_FROST_TRAP_AURA>())
        h.traits |= SPELL_CLASS_CAN_TRIGGER_PROCS;

    // the traps' effects count as a trap going off (Entrapment)
    if (spell.IsFitToFamilyMask<CF_HUNTER_FIRE_TRAP_EFFECTS, CF_HUNTER_FREEZING_TRAP_EFFECT, CF_HUNTER_FROST_TRAP_AURA>())
        h.traits |= SPELL_CLASS_TRAP_ACTIVATION;

    if (spell.DmgClass != SPELL_DAMAGE_CLASS_MELEE)
        h.traits |= SPELL_CLASS_USES_RANGED_AP;

    // after patch 1.8 a parry opens the hunter's own aura state (Counterattack)
    if (spell.HasAttribute(SPELL_ATTR_EX2_ENABLE_AFTER_PARRY))
        h.caster_aura_state = AURA_STATE_HUNTER_PARRY;

    // only stings are poisons; the aspects, without Auto Shot and Trueshot Aura
    if (spell.Dispel == DISPEL_POISON)
    {
        h.group = GROUP_STING;
        h.group_rules = EXCLUSIVE_GROUP_ONE_PER_CASTER;
    }
    else if ((spell.Extra & SPELL_EXTRA_ASPECT) && !(spell.Extra & SPELL_EXTRA_NOT_ASPECT))
        Aspect(h);
}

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
            case MCM_HOOK_SPELL_CLASS_TRAITS:
            {
                if (args->size < sizeof(McmHookSpellClassTraits))
                    return false;
                SpellTraits(*static_cast<McmHookSpellClassTraits*>(const_cast<McmHookArgs*>(args)));
                return true;
            }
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
    McmWantHook(MCM_HOOK_SPELL_CLASS_TRAITS);
    McmWantHook(MCM_HOOK_PLAYER_KEEPS_PETS);
    McmWantHook(MCM_HOOK_REACTIVE_DEFENSE);
    McmWantHook(MCM_HOOK_UNIT_ATTACK_OUTCOME);
}
}
