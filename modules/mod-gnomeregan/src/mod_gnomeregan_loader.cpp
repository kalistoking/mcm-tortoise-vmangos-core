// SPDX-License-Identifier: GPL-2.0-or-later
// Gnomeregan's scripts, registered from the module: the Matrix Punchographs, the instance, Emi Shortfuse, Kernobee,
// Thermaplugg and the face buttons. The core registers none of these names, so with the module off they find no
// script and the world database's rows run in their place.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_gnomeregan
{
    void AddSC_gnomeregan_punchograph();
    void AddSC_gnomeregan();
    void AddSC_boss_thermaplugg();
    void AddSC_instance_gnomeregan();
}

void Addmod_gnomereganScripts()
{
    // conf/mod-gnomeregan.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-gnomeregan.Enable", true))
    {
        sLog.outString("[mod-gnomeregan] disabled by mod-gnomeregan.Enable -- no script registered");
        return;
    }
    if (ModuleCppEnabled("mod-gnomeregan"))
    {
        mod_gnomeregan::AddSC_gnomeregan_punchograph();
        mod_gnomeregan::AddSC_gnomeregan();
        mod_gnomeregan::AddSC_boss_thermaplugg();
        mod_gnomeregan::AddSC_instance_gnomeregan();
    }
    sLog.outString("[mod-gnomeregan] Gnomeregan's scripts registered from the module");
}
