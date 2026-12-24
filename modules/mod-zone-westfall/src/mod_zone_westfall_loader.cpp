// SPDX-License-Identifier: GPL-2.0-or-later
// Westfall's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_zone_westfall
{
    void AddSC_westfall();
    bool AddWestfallSchedulers();
}

void Addmod_zone_westfallScripts()
{
    // conf/mod-zone-westfall.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-zone-westfall.Enable", true))
    {
        sLog.outString("[mod-zone-westfall] disabled by mod-zone-westfall.Enable -- no script registered");
        return;
    }
    if (ModuleCppEnabled("mod-zone-westfall"))
    {
        mod_zone_westfall::AddSC_westfall();
        if (mod_zone_westfall::AddWestfallSchedulers())
            sLog.outString("[mod-zone-westfall] Westfall's scripts and schedulers registered from the module");
        else
            sLog.outString("[mod-zone-westfall] a Westfall scheduler was refused (see the error above); the scripts are registered");
    }
}
