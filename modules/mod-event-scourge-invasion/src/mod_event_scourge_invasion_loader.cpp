// SPDX-License-Identifier: GPL-2.0-or-later
// Scourge Invasion's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_event_scourge_invasion
{
    void AddScourgeInvasionWorldStates();
    void AddSC_event_scourge_invasion();
    void AddScourgeInvasionScheduler();
}

namespace mod_event_scourge_invasion_classic
{
    void AddClassicScourgeInvasionScheduler();
}

void Addmod_event_scourge_invasionScripts()
{
    // conf/mod-event-scourge-invasion.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-event-scourge-invasion.Enable", true))
    {
        sLog.outString("[mod-event-scourge-invasion] disabled by mod-event-scourge-invasion.Enable -- no script registered");
        return;
    }
    // The world states have no rows form either.
    mod_event_scourge_invasion::AddScourgeInvasionWorldStates();
    if (ModuleCppEnabled("mod-event-scourge-invasion"))
    {
        mod_event_scourge_invasion::AddSC_event_scourge_invasion();
    }
    // The scheduler has no rows form, so it runs with the C++ switch off too.
    if (sConfig.GetStringDefault("mod-event-scourge-invasion.Driver", "necropolis") == "classic")
        mod_event_scourge_invasion_classic::AddClassicScourgeInvasionScheduler();
    else
        mod_event_scourge_invasion::AddScourgeInvasionScheduler();
    sLog.outString("[mod-event-scourge-invasion] Scourge Invasion's scripts registered from the module");
}
