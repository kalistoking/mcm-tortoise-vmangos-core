// SPDX-License-Identifier: GPL-2.0-or-later
// Rogue class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"

namespace mod_spells_rogue
{
namespace
{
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
                    h->spell_id = SPELL_ID_WEAPON_SWITCH_COOLDOWN_1_0s;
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
    McmWantHook(MCM_HOOK_REACTIVE_DEFENSE);
    McmWantHook(MCM_HOOK_WEAPON_SWAP_COOLDOWN);
    McmWantHook(MCM_HOOK_SELECTION_DROPS_COMBO);
    McmWantHook(MCM_HOOK_PICKPOCKET_LOOTER);
}
}
