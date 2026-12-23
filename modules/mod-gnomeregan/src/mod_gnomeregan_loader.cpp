// SPDX-License-Identifier: GPL-2.0-or-later
// Gnomeregan's scripts, registered from the module: the Matrix Punchographs, the instance, Emi Shortfuse, Kernobee,
// Thermaplugg and the face buttons. Module scripts register after the core's, so for the names both define
// (instance_gnomeregan, boss_thermaplugg, go_gnomeface_button) the module's Tortoise script is the one that runs.
#include "scriptPCH.h"
#include "Config/Config.h"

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
    mod_gnomeregan::AddSC_gnomeregan_punchograph();
    mod_gnomeregan::AddSC_gnomeregan();
    mod_gnomeregan::AddSC_boss_thermaplugg();
    mod_gnomeregan::AddSC_instance_gnomeregan();
    sLog.outString("[mod-gnomeregan] Gnomeregan's scripts registered from the module");
}
