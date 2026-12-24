// SPDX-License-Identifier: GPL-2.0-or-later
// The War Effort's counters in a player's world states (MCM_HOOK_PLAYER_WORLD_STATES).
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "events/war_effort_state.h"

namespace mod_event_war_effort
{
namespace
{
class WarEffortWorldStates : public WorldScript
{
public:
    WarEffortWorldStates() : WorldScript("mod-event-war-effort_world_states") {}
    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id != MCM_HOOK_PLAYER_WORLD_STATES || !args || args->size < sizeof(McmHookPlayerWorldStates))
            return false;
        auto const* hit = static_cast<McmHookPlayerWorldStates const*>(args);
        if (!sGameEventMgr.IsActiveEvent(EVENT_WAR_EFFORT))
            return false;
        BuildWarEffortWorldStates(*static_cast<std::vector<std::pair<uint32, int32>>*>(hit->states));
        return true;
    }
};
} // namespace

void AddWarEffortWorldStates()
{
    new WarEffortWorldStates();
    McmWantHook(MCM_HOOK_PLAYER_WORLD_STATES);
}
} // namespace mod_event_war_effort
