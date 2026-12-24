// SPDX-License-Identifier: GPL-2.0-or-later
// Western Plaguelands's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_zone_western_plaguelands
{
    void AddSC_western_plaguelands();
}

namespace
{
class WesternPlaguelandsSeams : public WorldScript
{
public:
    WesternPlaguelandsSeams() : WorldScript("mod-zone-western-plaguelands_WesternPlaguelandsSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_CREATURE_ADD_COMMAND:
            {
                if (args->size < sizeof(McmHookCreatureAddCommand))
                    return false;
                auto* h = static_cast<McmHookCreatureAddCommand*>(const_cast<McmHookArgs*>(args));
                if (h->entry == 1842)   // Highlord Taelan Fordring
                    h->refuse = 1;
                return true;
            }
            case MCM_HOOK_CREATURE_DELETE_COMMAND:
            {
                if (args->size < sizeof(McmHookCreatureDeleteCommand))
                    return false;
                auto* h = static_cast<McmHookCreatureDeleteCommand*>(const_cast<McmHookArgs*>(args));
                if (h->entry == 1842)   // Highlord Taelan Fordring
                    h->refuse = 1;
                return true;
            }
        }
        return false;
    }
};
}

void Addmod_zone_western_plaguelandsScripts()
{
    // conf/mod-zone-western-plaguelands.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-zone-western-plaguelands.Enable", true))
    {
        sLog.outString("[mod-zone-western-plaguelands] disabled by mod-zone-western-plaguelands.Enable -- no script registered");
        return;
    }
    if (ModuleCppEnabled("mod-zone-western-plaguelands"))
    {
        mod_zone_western_plaguelands::AddSC_western_plaguelands();
    }
    // the rows cannot say this, so it does not follow the C++ switch
    McmWantHook(MCM_HOOK_CREATURE_ADD_COMMAND);
    McmWantHook(MCM_HOOK_CREATURE_DELETE_COMMAND);
    new WesternPlaguelandsSeams();
    sLog.outString("[mod-zone-western-plaguelands] Western Plaguelands's scripts registered from the module");
}
