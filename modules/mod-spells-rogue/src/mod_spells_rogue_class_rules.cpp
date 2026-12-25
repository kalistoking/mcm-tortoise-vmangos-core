// SPDX-License-Identifier: GPL-2.0-or-later
// Rogue class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "SpellEntry.h"
#include "Player.h"

namespace mod_spells_rogue
{
namespace
{
// the one second cooldown of a rogue's weapon swap (patch 1.9 on)
constexpr uint32 SPELL_WEAPON_SWITCH_COOLDOWN_1_0S = 6123;

// What the generic spell code is to do for this class's spells (SpellClassTraits, SpellDefines.h).
void SpellTraits(McmHookSpellClassTraits& h)
{
    SpellEntry const& spell = *static_cast<SpellEntry const*>(h.spell_info);
    if (spell.SpellFamilyName != SPELLFAMILY_ROGUE)
        return;

    // Sap decides about the rogue's stealth itself and is not delayed like crowd control
    if (spell.IsFitToFamilyMask<CF_ROGUE_SAP>())
        h.traits |= SPELL_CLASS_KEEPS_STEALTH_ON_HIT | SPELL_CLASS_NOT_CROWD_CONTROL;
    // Stealth: the ranks the core recasts for a script
    if (spell.IsFitToFamilyMask(uint64(0x0000000000400000)))
        h.traits |= SPELL_CLASS_STEALTH_RECAST;
}

class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-rogue_ClassRules") {}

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
            case MCM_HOOK_REACTIVE_DEFENSE:
            {
                if (args->size < sizeof(McmHookReactiveDefense))
                    return false;
                auto* h = static_cast<McmHookReactiveDefense*>(const_cast<McmHookArgs*>(args));
                // a rogue's dodge opens no defense state (Riposte is for parries)
                if (h->outcome == PROC_EX_DODGE && static_cast<Unit*>(h->unit)->GetClass() == CLASS_ROGUE)
                    h->skip = 1;
                return true;
            }
            case MCM_HOOK_WEAPON_SWAP_COOLDOWN:
            {
                if (args->size < sizeof(McmHookWeaponSwapCooldown))
                    return false;
                auto* h = static_cast<McmHookWeaponSwapCooldown*>(const_cast<McmHookArgs*>(args));
                if (static_cast<Player*>(h->player)->GetClass() == CLASS_ROGUE)
                    h->spell_id = SPELL_WEAPON_SWITCH_COOLDOWN_1_0S;
                return true;
            }
            case MCM_HOOK_SELECTION_DROPS_COMBO:
            {
                if (args->size < sizeof(McmHookPlayerQuery))
                    return false;
                auto* h = static_cast<McmHookPlayerQuery*>(const_cast<McmHookArgs*>(args));
                if (static_cast<Player*>(h->player)->GetClass() == CLASS_ROGUE)
                    h->answer = 1;
                return true;
            }
            case MCM_HOOK_PICKPOCKET_LOOTER:
            {
                if (args->size < sizeof(McmHookPlayerQuery))
                    return false;
                auto* h = static_cast<McmHookPlayerQuery*>(const_cast<McmHookArgs*>(args));
                if (static_cast<Player*>(h->player)->GetClass() == CLASS_ROGUE)
                    h->answer = 1;
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_rogue_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_SPELL_CLASS_TRAITS);
    McmWantHook(MCM_HOOK_REACTIVE_DEFENSE);
    McmWantHook(MCM_HOOK_WEAPON_SWAP_COOLDOWN);
    McmWantHook(MCM_HOOK_SELECTION_DROPS_COMBO);
    McmWantHook(MCM_HOOK_PICKPOCKET_LOOTER);
}
}
