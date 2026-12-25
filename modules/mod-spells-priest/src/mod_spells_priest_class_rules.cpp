// SPDX-License-Identifier: GPL-2.0-or-later
// Priest class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "SpellEntry.h"
#include "Player.h"

namespace mod_spells_priest
{
namespace
{
constexpr uint32 GROUP_WELL_FED = 19;                    // McmHookSpellClassTraits::group

// What the generic spell code is to do for this class's spells (SpellClassTraits, SpellDefines.h).
void SpellTraits(McmHookSpellClassTraits& h)
{
    SpellEntry const& spell = *static_cast<SpellEntry const*>(h.spell_info);
    if (spell.SpellFamilyName != SPELLFAMILY_PRIEST)
        return;

    // Touch of Weakness and Devouring Plague proc although an aura casts them
    if (spell.IsFitToFamilyMask<CF_PRIEST_TOUCH_OF_WEAKNESS, CF_PRIEST_DEVOURING_PLAGUE>())
        h.traits |= SPELL_CLASS_CAN_TRIGGER_PROCS;

    if (spell.IsFitToFamilyMask<CF_PRIEST_MIND_VISION>())
        h.traits |= SPELL_CLASS_STALKS_ANY_TARGET;

    // the "Well Fed" buff of Blessed Sunfruit, Blessed Sunfruit Juice and Alterac Spring Water
    if ((spell.Attributes & SPELL_ATTR_ALLOW_WHILE_SITTING) && spell.HasSpellInterruptFlag(SPELL_INTERRUPT_FLAG_COMBAT) &&
        (spell.Extra & SPELL_EXTRA_WELL_FED))
    {
        h.group = GROUP_WELL_FED;
        h.group_rules = EXCLUSIVE_GROUP_ONE_PER_TARGET;
    }
}

class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-priest_ClassRules") {}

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
            case MCM_HOOK_WAND_USER:
            {
                if (args->size < sizeof(McmHookWandUser))
                    return false;
                auto* h = static_cast<McmHookWandUser*>(const_cast<McmHookArgs*>(args));
                // Priests fight with wands
                if (static_cast<Unit*>(h->unit)->GetClass() == CLASS_PRIEST)
                    h->answer = 1;
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_priest_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_SPELL_CLASS_TRAITS);
    McmWantHook(MCM_HOOK_WAND_USER);
}
}
