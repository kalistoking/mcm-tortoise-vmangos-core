// SPDX-License-Identifier: GPL-2.0-or-later
// Darkmoon Faire's scripts, registered from the module.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_event_darkmoon_faire
{
    void AddSC_event_darkmoon_faire();
    void AddSC_npc_sayge();
    bool AddDarkmoonFaireScheduler();
}

namespace mod_event_darkmoon_faire
{
    void AddSC_spell_effects();
void AddSC_mod_event_darkmoon_faire_periodic_auras();
}

void Addmod_event_darkmoon_faireScripts()
{
    // conf/mod-event-darkmoon-faire.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-event-darkmoon-faire.Enable", true))
    {
        sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[mod-event-darkmoon-faire] disabled by mod-event-darkmoon-faire.Enable -- no script registered");
        return;
    }
    mod_event_darkmoon_faire::AddSC_spell_effects();
    mod_event_darkmoon_faire::AddSC_mod_event_darkmoon_faire_periodic_auras();
    if (ModuleCppEnabled("mod-event-darkmoon-faire"))
    {
        mod_event_darkmoon_faire::AddSC_event_darkmoon_faire();
        mod_event_darkmoon_faire::AddSC_npc_sayge();
    }
    if (mod_event_darkmoon_faire::AddDarkmoonFaireScheduler())
        sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[mod-event-darkmoon-faire] Darkmoon Faire's scripts and scheduler registered from the module");
    else
        sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[mod-event-darkmoon-faire] Darkmoon Faire's scheduler was refused (see the error above); its scripts are registered");
}
