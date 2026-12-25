// SPDX-License-Identifier: GPL-2.0-or-later
// The War Effort, registered from the module: the event's state, scheduler, GM commands, world states and NPC scripts.
// The core has no copy of them. The legacy Script + RegisterSelf registers each under
// the script_name the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_event_war_effort
{
    void AddWarEffortCommands();
    void AddWarEffortWorldStates();
    void AddSC_war_effort();
    void AddWarEffortScheduler();
}

void Addmod_event_war_effortScripts()
{
    // conf/mod-event-war-effort.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-event-war-effort.Enable", true))
    {
        sLog.outString("[mod-event-war-effort] disabled by mod-event-war-effort.Enable -- no script registered");
        return;
    }
    // The GM commands and the world states have no rows form either.
    mod_event_war_effort::AddWarEffortCommands();
    mod_event_war_effort::AddWarEffortWorldStates();
    if (ModuleCppEnabled("mod-event-war-effort"))
    {
        mod_event_war_effort::AddSC_war_effort();
    }
    // The scheduler has no rows form, so it runs with the C++ switch off too.
    mod_event_war_effort::AddWarEffortScheduler();
    sLog.outString("[mod-event-war-effort] the War Effort's NPC scripts registered from the module");
}
