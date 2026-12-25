// SPDX-License-Identifier: GPL-2.0-or-later
// Warlock class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "SpellEntry.h"
#include "Player.h"
#include "Pet.h"
#include "Creature.h"

namespace mod_spells_warlock
{
namespace
{
// exclusivity groups (McmHookSpellClassTraits::group)
constexpr uint32 GROUP_CURSE = 5;
constexpr uint32 GROUP_WARLOCK_ARMOR = 8;

// What the generic spell code is to do for this class's spells (SpellClassTraits, SpellDefines.h).
void SpellTraits(McmHookSpellClassTraits& h)
{
    SpellEntry const& spell = *static_cast<SpellEntry const*>(h.spell_info);
    // Demon Skin and Demon Armor, and spells a data row puts with them: one on a target
    if ((spell.Extra & SPELL_EXTRA_WARLOCK_ARMOR) && spell.SpellFamilyName != SPELLFAMILY_POTION)
    {
        h.group = GROUP_WARLOCK_ARMOR;
        h.group_rules = EXCLUSIVE_GROUP_ONE_PER_TARGET;
    }
    if (spell.SpellFamilyName != SPELLFAMILY_WARLOCK)
        return;

    // Rain of Fire and Hellfire triggers proc although an aura casts them
    if (spell.IsFitToFamilyMask<CF_WARLOCK_RAIN_OF_FIRE, CF_WARLOCK_HELLFIRE>())
        h.traits |= SPELL_CLASS_CAN_TRIGGER_PROCS;

    if (spell.IsFitToFamilyMask<CF_WARLOCK_HEALTHSTONE>())
        h.traits |= SPELL_CLASS_FLAT_CRIT_CHANCE;

    // Sacrifice: the voidwalker's death is what the warlock wants
    if (spell.IsFitToFamilyMask<CF_WARLOCK_VOIDWALKER_SPELLS>())
        h.traits |= SPELL_CLASS_POSITIVE_INSTAKILL;

    // only curses: one per warlock, ranks do not stack between warlocks
    if (spell.Dispel == DISPEL_CURSE)
    {
        h.group = GROUP_CURSE;
        h.group_rules = EXCLUSIVE_GROUP_ONE_PER_CASTER | EXCLUSIVE_GROUP_ONE_RANK_PER_TARGET;
    }
}

class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-warlock_ClassRules") {}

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
            case MCM_HOOK_OLD_MOUNT_SPELLS:
            {
                if (args->size < sizeof(McmHookOldMountSpells))
                    return false;
                auto* h = static_cast<McmHookOldMountSpells*>(const_cast<McmHookArgs*>(args));
                // the warlock mounts of the old riding skill
                Player* player = static_cast<Player*>(h->player);
                if (player->HasSpell(5784u))
                    h->riding = 1;
                if (player->HasSpell(23161u))
                    h->epic = 1;
                return true;
            }
            case MCM_HOOK_ENSLAVED_DEMON_MASTER:
            {
                if (args->size < sizeof(McmHookEnslavedDemonMaster))
                    return false;
                auto* h = static_cast<McmHookEnslavedDemonMaster*>(const_cast<McmHookArgs*>(args));
                // a warlock's enslaved demon is a pet of theirs
                if (static_cast<Player*>(h->player)->GetClass() == CLASS_WARLOCK)
                    h->answer = 1;
                return true;
            }
            case MCM_HOOK_PET_PERMANENT:
            {
                if (args->size < sizeof(McmHookPetPermanent))
                    return false;
                auto* h = static_cast<McmHookPetPermanent*>(const_cast<McmHookArgs*>(args));
                // a warlock's demon stays: it has a pet tab and survives mounting and teleports
                if (static_cast<Player*>(h->owner)->GetClass() == CLASS_WARLOCK &&
                    static_cast<Pet*>(h->pet)->GetCreatureInfo()->type == CREATURE_TYPE_DEMON)
                    h->permanent = 1;
                return true;
            }
            case MCM_HOOK_WAND_USER:
            {
                if (args->size < sizeof(McmHookWandUser))
                    return false;
                auto* h = static_cast<McmHookWandUser*>(const_cast<McmHookArgs*>(args));
                // Warlocks fight with wands
                if (static_cast<Unit*>(h->unit)->GetClass() == CLASS_WARLOCK)
                    h->answer = 1;
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_warlock_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_SPELL_CLASS_TRAITS);
    McmWantHook(MCM_HOOK_OLD_MOUNT_SPELLS);
    McmWantHook(MCM_HOOK_ENSLAVED_DEMON_MASTER);
    McmWantHook(MCM_HOOK_PET_PERMANENT);
    McmWantHook(MCM_HOOK_WAND_USER);
}
}
