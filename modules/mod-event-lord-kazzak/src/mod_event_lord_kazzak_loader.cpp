// SPDX-License-Identifier: GPL-2.0-or-later
// Lord Kazzak's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_event_lord_kazzak
{
    void AddSC_boss_lord_kazzak();
    void AddSC_lord_kazzak_auras();
}

namespace mod_event_lord_kazzak
{
void AddSC_mod_event_lord_kazzak_apply_auras();
}

void Addmod_event_lord_kazzakScripts()
{
    // conf/mod-event-lord-kazzak.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-event-lord-kazzak.Enable", true))
    {
        sLog.outString("[mod-event-lord-kazzak] disabled by mod-event-lord-kazzak.Enable -- no script registered");
        return;
    }
    mod_event_lord_kazzak::AddSC_mod_event_lord_kazzak_apply_auras();
    // the rows cast the spell too, so this does not follow the C++ switch
    mod_event_lord_kazzak::AddSC_lord_kazzak_auras();
    if (ModuleCppEnabled("mod-event-lord-kazzak"))
    {
        mod_event_lord_kazzak::AddSC_boss_lord_kazzak();
    }
    sLog.outString("[mod-event-lord-kazzak] Lord Kazzak's scripts registered from the module");
}
