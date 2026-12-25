// SPDX-License-Identifier: GPL-2.0-or-later
// Paladin class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "SpellEntry.h"
#include "Player.h"
#include "mod_spells_paladin_groups.h"

namespace mod_spells_paladin
{
namespace
{
// What the generic spell code is to do for this class's spells (SpellClassTraits, SpellDefines.h).
void SpellTraits(McmHookSpellClassTraits& h)
{
    SpellEntry const& spell = *static_cast<SpellEntry const*>(h.spell_info);
    if (spell.SpellFamilyName != SPELLFAMILY_PALADIN)
        return;

    if (spell.IsFitToFamilyMask<CF_PALADIN_HOLY_SHOCK>())
        h.traits |= SPELL_CLASS_CAN_TRIGGER_PROCS;

    // Flash of Light and Holy Light are heals
    if (spell.IsFitToFamilyMask<CF_PALADIN_FLASH_OF_LIGHT2>() || spell.IsFitToFamilyMask<CF_PALADIN_HOLY_LIGHT2>())
        h.traits |= SPELL_CLASS_HEAL;

    // the weapon's damage bonuses count for the seals
    if (spell.IsFitToFamilyMask<CF_PALADIN_SEALS>())
        h.traits |= SPELL_CLASS_DONE_MODS_OF_MELEE_SCHOOL;

    // Seal of Righteousness is the only paladin spell of the melee damage class
    if (spell.DmgClass == SPELL_DAMAGE_CLASS_MELEE)
        h.traits |= SPELL_CLASS_NO_TAKEN_BONUS;

    // judgements last as long as the paladin keeps hitting
    if (spell.AttributesEx3 & SPELL_ATTR_EX3_ALWAYS_HIT)
        h.traits |= SPELL_CLASS_REFRESHED_BY_CASTER_MELEE;

    // no other paladin spell has a seal's family flags
    if (spell.IsFitToFamilyMask<CF_PALADIN_SEAL_OF_THE_CRUSADER, CF_PALADIN_SEAL_OF_COMMAND, CF_PALADIN_SEALS>())
        h.group = GROUP_SEAL;
    else if (spell.IsFitToFamilyMask(uint64(0x0000000010000100)))
        h.group = GROUP_BLESSING;
    else if ((spell.IsFitToFamilyMask(uint64(0x0000000020180400)) && spell.baseLevel != 0) || (spell.Extra & SPELL_EXTRA_JUDGEMENT))
        h.group = GROUP_JUDGEMENT;
    else
    {
        // only paladin auras are party area auras
        for (uint32 effect : spell.Effect)
            if (effect == SPELL_EFFECT_APPLY_AREA_AURA_PARTY)
                h.group = GROUP_AURA;
    }

    switch (h.group)
    {
        // one seal at a time, and the paladin with one may judge
        case GROUP_SEAL:
            h.group_rules = EXCLUSIVE_GROUP_ONE_PER_TARGET | EXCLUSIVE_GROUP_NEVER_STACK;
            h.group_aura_state = AURA_STATE_JUDGEMENT;
            break;
        // one blessing and one aura per paladin, ranks do not stack between paladins
        case GROUP_BLESSING:
        case GROUP_AURA:
            h.group_rules = EXCLUSIVE_GROUP_ONE_PER_CASTER | EXCLUSIVE_GROUP_ONE_RANK_PER_TARGET;
            break;
        // the same for judgements, and a paladin keeps one of them out
        case GROUP_JUDGEMENT:
            h.group_rules = EXCLUSIVE_GROUP_ONE_PER_CASTER | EXCLUSIVE_GROUP_ONE_RANK_PER_TARGET | EXCLUSIVE_GROUP_SINGLE_TARGET;
            break;
    }
}

class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-paladin_ClassRules") {}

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
            case MCM_HOOK_HEAL_THREAT:
            {
                if (args->size < sizeof(McmHookHealThreat))
                    return false;
                auto* h = static_cast<McmHookHealThreat*>(const_cast<McmHookArgs*>(args));
                // a paladin's heals cause half the threat
                if (static_cast<Unit*>(h->caster)->GetClass() == CLASS_PALADIN)
                    h->factor = 0.25f;
                return true;
            }
            case MCM_HOOK_OLD_MOUNT_SPELLS:
            {
                if (args->size < sizeof(McmHookOldMountSpells))
                    return false;
                auto* h = static_cast<McmHookOldMountSpells*>(const_cast<McmHookArgs*>(args));
                // the paladin mounts of the old riding skill
                Player* player = static_cast<Player*>(h->player);
                if (player->HasSpell(13819u))
                    h->riding = 1;
                if (player->HasSpell(23214u))
                    h->epic = 1;
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_paladin_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_SPELL_CLASS_TRAITS);
    McmWantHook(MCM_HOOK_HEAL_THREAT);
    McmWantHook(MCM_HOOK_OLD_MOUNT_SPELLS);
}
}
