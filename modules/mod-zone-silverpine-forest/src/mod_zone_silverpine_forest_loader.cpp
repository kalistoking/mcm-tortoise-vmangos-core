// SPDX-License-Identifier: GPL-2.0-or-later
// Silverpine Forest's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_zone_silverpine_forest
{
    void AddSC_silverpine_forest();
}

namespace mod_zone_silverpine_forest
{
    void AddSC_spell_effects();
}

void Addmod_zone_silverpine_forestScripts()
{
    // conf/mod-zone-silverpine-forest.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-zone-silverpine-forest.Enable", true))
    {
        sLog.outString("[mod-zone-silverpine-forest] disabled by mod-zone-silverpine-forest.Enable -- no script registered");
        return;
    }
    mod_zone_silverpine_forest::AddSC_spell_effects();
    if (ModuleCppEnabled("mod-zone-silverpine-forest"))
    {
        mod_zone_silverpine_forest::AddSC_silverpine_forest();
    }
    sLog.outString("[mod-zone-silverpine-forest] Silverpine Forest's scripts registered from the module");
}
