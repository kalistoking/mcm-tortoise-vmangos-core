// The easter eggs' scripts, registered from the module.
// The legacy Script + RegisterSelf registers each under the script_name the world
// database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_event_easter
{
    void AddSC_event_easter();
}

void Addmod_event_easterScripts()
{
    // conf/mod-event-easter.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-event-easter.Enable", true))
    {
        sLog.outString("[mod-event-easter] disabled by mod-event-easter.Enable -- no script registered");
        return;
    }
    // Neither script has a rows form (rows_cpp_names.txt), so both are registered with mod-event-easter.Cpp on or off.
    mod_event_easter::AddSC_event_easter();
    sLog.outString("[mod-event-easter] the easter eggs' scripts registered from the module%s",
        ModuleCppEnabled("mod-event-easter") ? "" : " (C++ off, but they have no rows form)");
}
