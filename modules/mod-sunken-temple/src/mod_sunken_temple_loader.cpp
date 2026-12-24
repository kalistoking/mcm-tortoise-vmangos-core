// SPDX-License-Identifier: GPL-2.0-or-later
// Sunken Temple's scripts, registered from the module: the core has no copy of them (a later step moved the instance and the header in).
// The legacy Script + RegisterSelf registers each under the script_name the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_sunken_temple
{
    void AddSC_sunken_temple();
    void AddSC_instance_sunken_temple();
}

namespace mod_sunken_temple
{
void AddSC_mod_sunken_temple_dummy_auras();
}

void Addmod_sunken_templeScripts()
{
    // conf/mod-sunken-temple.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-sunken-temple.Enable", true))
    {
        sLog.outString("[mod-sunken-temple] disabled by mod-sunken-temple.Enable -- no script registered");
        return;
    }
    mod_sunken_temple::AddSC_mod_sunken_temple_dummy_auras();
    if (ModuleCppEnabled("mod-sunken-temple"))
    {
        mod_sunken_temple::AddSC_sunken_temple();
        mod_sunken_temple::AddSC_instance_sunken_temple();
    }
    sLog.outString("[mod-sunken-temple] Sunken Temple's scripts registered from the module");
}
