// SPDX-License-Identifier: GPL-2.0-or-later
// Hillsbrad Foothills's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_zone_hillsbrad_foothills
{
    void AddSC_hillsbrad_foothills();
}

void Addmod_zone_hillsbrad_foothillsScripts()
{
    // conf/mod-zone-hillsbrad-foothills.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-zone-hillsbrad-foothills.Enable", true))
    {
        sLog.outString("[mod-zone-hillsbrad-foothills] disabled by mod-zone-hillsbrad-foothills.Enable -- no script registered");
        return;
    }
    // Neither script has a rows form (rows_cpp_names.txt), so both are registered with mod-zone-hillsbrad-foothills.Cpp on or off.
    mod_zone_hillsbrad_foothills::AddSC_hillsbrad_foothills();
    sLog.outString("[mod-zone-hillsbrad-foothills] Hillsbrad Foothills's scripts registered from the module%s",
        ModuleCppEnabled("mod-zone-hillsbrad-foothills") ? "" : " (C++ off, but they have no rows form)");
}
