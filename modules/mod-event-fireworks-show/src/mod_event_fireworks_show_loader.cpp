// SPDX-License-Identifier: GPL-2.0-or-later
// Fireworks Show's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_event_fireworks_show
{
    void AddSC_event_fireworks();
    bool AddFireworksShowScheduler();
    bool AddToastingGobletsScheduler();
}

void Addmod_event_fireworks_showScripts()
{
    // conf/mod-event-fireworks-show.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-event-fireworks-show.Enable", true))
    {
        sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[mod-event-fireworks-show] disabled by mod-event-fireworks-show.Enable -- no script registered");
        return;
    }
    if (ModuleCppEnabled("mod-event-fireworks-show"))
    {
        mod_event_fireworks_show::AddSC_event_fireworks();
    }
    // The schedulers have no rows form, so they run with the C++ switch off too.
    bool const showOk = mod_event_fireworks_show::AddFireworksShowScheduler();
    bool const gobletsOk = mod_event_fireworks_show::AddToastingGobletsScheduler();
    if (!showOk || !gobletsOk)
        sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[mod-event-fireworks-show] a scheduler was refused (see the error above): show %s, goblets %s",
            showOk ? "registered" : "refused", gobletsOk ? "registered" : "refused");
    sLog.outString("[mod-event-fireworks-show] Fireworks Show's scripts registered from the module");
}
