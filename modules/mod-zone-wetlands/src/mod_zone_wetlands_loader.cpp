// SPDX-License-Identifier: GPL-2.0-or-later
// Wetlands's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_zone_wetlands
{
    void AddSC_wetlands();
}

namespace mod_zone_wetlands
{
    void AddSC_spell_effects();
}

namespace mod_zone_wetlands
{
    void AddSC_fishing();
}

void Addmod_zone_wetlandsScripts()
{
    // conf/mod-zone-wetlands.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-zone-wetlands.Enable", true))
    {
        sLog.outString("[mod-zone-wetlands] disabled by mod-zone-wetlands.Enable -- no script registered");
        return;
    }
    mod_zone_wetlands::AddSC_spell_effects();
    mod_zone_wetlands::AddSC_fishing();
    if (ModuleCppEnabled("mod-zone-wetlands"))
    {
        mod_zone_wetlands::AddSC_wetlands();
    }
    sLog.outString("[mod-zone-wetlands] Wetlands's scripts registered from the module");
}
