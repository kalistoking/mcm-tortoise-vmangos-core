// SPDX-License-Identifier: GPL-2.0-or-later
// Emerald Sanctum's scripts, registered from the module: all of map 807's C++ is here -- the first move: the
// trash and Erennius, the second move the instance, Solnius and the auras' dispel
// counterpart. The legacy Script + RegisterSelf registers each under the world database's name.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_emerald_sanctum
{
    void AddSC_sanctum_creatures();
    void AddSC_instance_emerald_sanctum();
    void AddSC_boss_solnius();
    void AddSC_emerald_sanctum_spells();
}

namespace
{
class EmeraldSanctumChestSeams : public WorldScript
{
public:
    EmeraldSanctumChestSeams() : WorldScript("mod-emerald-sanctum_EmeraldSanctumChestSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_GO_LOOT_SNAPSHOT:
            {
                if (args->size < sizeof(McmHookGoLootSnapshot))
                    return false;
                auto* h = static_cast<McmHookGoLootSnapshot*>(const_cast<McmHookArgs*>(args));
                // Favor of Erennius (Solnius): only the players in the map at its spawn may loot it
                if (h->entry == 2020042)
                    h->snapshot = 1;
                return true;
            }
        }
        return false;
    }
};
}

void Addmod_emerald_sanctumScripts()
{
    // conf/mod-emerald-sanctum.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-emerald-sanctum.Enable", true))
    {
        sLog.outString("[mod-emerald-sanctum] disabled by mod-emerald-sanctum.Enable -- no script registered");
        return;
    }
    if (ModuleCppEnabled("mod-emerald-sanctum"))
    {
        mod_emerald_sanctum::AddSC_sanctum_creatures();
        mod_emerald_sanctum::AddSC_instance_emerald_sanctum();
        mod_emerald_sanctum::AddSC_boss_solnius();
    }
    mod_emerald_sanctum::AddSC_emerald_sanctum_spells();
    McmWantHook(MCM_HOOK_GO_LOOT_SNAPSHOT);
    new EmeraldSanctumChestSeams();
    sLog.outString("[mod-emerald-sanctum] Emerald Sanctum's scripts registered from the module");
}
