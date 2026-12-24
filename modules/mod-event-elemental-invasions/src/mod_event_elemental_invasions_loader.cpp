// SPDX-License-Identifier: GPL-2.0-or-later
// Elemental Invasions's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_event_elemental_invasions
{
    void AddSC_elemental_invasions();
    void AddElementalInvasionsScheduler();
}

void Addmod_event_elemental_invasionsScripts()
{
    // conf/mod-event-elemental-invasions.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-event-elemental-invasions.Enable", true))
    {
        sLog.outString("[mod-event-elemental-invasions] disabled by mod-event-elemental-invasions.Enable -- no script registered");
        return;
    }
    if (ModuleCppEnabled("mod-event-elemental-invasions"))
    {
        mod_event_elemental_invasions::AddSC_elemental_invasions();
    }
    // The scheduler has no rows form, so it runs with the C++ switch off too.
    mod_event_elemental_invasions::AddElementalInvasionsScheduler();
    sLog.outString("[mod-event-elemental-invasions] Elemental Invasions's scripts registered from the module");
}
