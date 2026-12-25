// SPDX-License-Identifier: GPL-2.0-or-later
// Druid class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"

namespace mod_spells_druid
{
namespace
{
class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-druid_ClassRules") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_SHAPESHIFT_CHANGE:
            {
                if (args->size < sizeof(McmHookShapeshiftAura))
                    return false;
                auto* h = static_cast<McmHookShapeshiftAura*>(const_cast<McmHookArgs*>(args));
                // a druid leaving a form goes back to mana, and the rage is gone
                Unit* unit = static_cast<Unit*>(h->unit);
                if (!h->apply && unit->GetClass() == CLASS_DRUID)
                {
                    unit->SetPowerType(POWER_MANA);
                    unit->SetPower(POWER_RAGE, 0);
                }
                return true;
            }
            case MCM_HOOK_SELECTION_DROPS_COMBO:
            {
                if (args->size < sizeof(McmHookPlayerQuery))
                    return false;
                auto* h = static_cast<McmHookPlayerQuery*>(const_cast<McmHookArgs*>(args));
                if (static_cast<Player*>(h->player)->GetClass() == CLASS_DRUID)
                    h->answer = 1;
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_druid_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_SHAPESHIFT_CHANGE);
    McmWantHook(MCM_HOOK_SELECTION_DROPS_COMBO);
}
}
