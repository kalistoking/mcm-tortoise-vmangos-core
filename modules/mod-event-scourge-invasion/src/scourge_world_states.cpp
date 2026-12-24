// SPDX-License-Identifier: GPL-2.0-or-later
// The invasion's counters and map icons in a player's world states (MCM_HOOK_PLAYER_WORLD_STATES).
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"

namespace mod_event_scourge_invasion
{
namespace
{
constexpr uint32 GAME_EVENT_SCOURGE_INVASION = 17;
constexpr uint32 VARIABLE_SI_ATTACK_COUNT = (GAME_EVENT_SCOURGE_INVASION * 1000) + 0;
constexpr uint32 VARIABLE_SI_AZSHARA_REMAINING = (GAME_EVENT_SCOURGE_INVASION * 1000) + (92);
constexpr uint32 VARIABLE_SI_BLASTED_LANDS_REMAINING = (GAME_EVENT_SCOURGE_INVASION * 1000) + (93);
constexpr uint32 VARIABLE_SI_BURNING_STEPPES_REMAINING = (GAME_EVENT_SCOURGE_INVASION * 1000) + (95);
constexpr uint32 VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING = (GAME_EVENT_SCOURGE_INVASION * 1000) + (94);
constexpr uint32 VARIABLE_SI_TANARIS_REMAINING = (GAME_EVENT_SCOURGE_INVASION * 1000) + (91);
constexpr uint32 VARIABLE_SI_WINTERSPRING_REMAINING = (GAME_EVENT_SCOURGE_INVASION * 1000) + (90);
constexpr uint32 WS_SI_AZSHARA_INVADED = 2260;
constexpr uint32 WS_SI_AZSHARA_REMAINING = 2279;
constexpr uint32 WS_SI_BATTLES_WON = 2219;
constexpr uint32 WS_SI_BLASTED_LANDS_INVADED = 2261;
constexpr uint32 WS_SI_BLASTED_LANDS_REMAINING = 2280;
constexpr uint32 WS_SI_BURNING_STEPPES_INVADED = 2262;
constexpr uint32 WS_SI_BURNING_STEPPES_REMAINING = 2281;
constexpr uint32 WS_SI_EASTERN_PLAGUELANDS_INVADED = 2264;
constexpr uint32 WS_SI_PLAGUELANDS_REMAINING = 2282;
constexpr uint32 WS_SI_TANARIS_INVADED = 2263;
constexpr uint32 WS_SI_TANARIS_REMAINING = 2283;
constexpr uint32 WS_SI_WINTERSPRING_INVADED = 2259;
constexpr uint32 WS_SI_WINTERSPRING_REMAINING = 2284;

void Add(std::vector<std::pair<uint32, int32>>& states, uint32 id, int32 value)
{
    states.emplace_back(id, value);
}

class ScourgeInvasionWorldStates : public WorldScript
{
public:
    ScourgeInvasionWorldStates() : WorldScript("mod-event-scourge-invasion_world_states") {}
    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id != MCM_HOOK_PLAYER_WORLD_STATES || !args || args->size < sizeof(McmHookPlayerWorldStates))
            return false;
        auto const* hit = static_cast<McmHookPlayerWorldStates const*>(args);
        if (!sGameEventMgr.IsActiveEvent(GAME_EVENT_SCOURGE_INVASION))
            return false;
        auto& states = *static_cast<std::vector<std::pair<uint32, int32>>*>(hit->states);

        int victories = sObjectMgr.GetSavedVariable(VARIABLE_SI_ATTACK_COUNT);
        int remainingAzshara = sObjectMgr.GetSavedVariable(VARIABLE_SI_AZSHARA_REMAINING);
        int remainingBlastedLands = sObjectMgr.GetSavedVariable(VARIABLE_SI_BLASTED_LANDS_REMAINING);
        int remainingBurningSteppes = sObjectMgr.GetSavedVariable(VARIABLE_SI_BURNING_STEPPES_REMAINING);
        int remainingEasternPlaguelands = sObjectMgr.GetSavedVariable(VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING);
        int remainingTanaris = sObjectMgr.GetSavedVariable(VARIABLE_SI_TANARIS_REMAINING);
        int remainingWinterspring = sObjectMgr.GetSavedVariable(VARIABLE_SI_WINTERSPRING_REMAINING);

        Add(states, WS_SI_AZSHARA_INVADED,             remainingAzshara > 0 ? 1 : 0);
        Add(states, WS_SI_BLASTED_LANDS_INVADED,       remainingBlastedLands > 0 ? 1 : 0);
        Add(states, WS_SI_BURNING_STEPPES_INVADED,     remainingBurningSteppes > 0 ? 1 : 0);
        Add(states, WS_SI_EASTERN_PLAGUELANDS_INVADED, remainingEasternPlaguelands > 0 ? 1 : 0);
        Add(states, WS_SI_TANARIS_INVADED,             remainingTanaris > 0 ? 1 : 0);
        Add(states, WS_SI_WINTERSPRING_INVADED,        remainingWinterspring > 0 ? 1 : 0);

        // Battles & remaining necropolisses
        Add(states, WS_SI_BATTLES_WON,               victories);
        Add(states, WS_SI_AZSHARA_REMAINING,         remainingAzshara);
        Add(states, WS_SI_BLASTED_LANDS_REMAINING,   remainingBlastedLands);
        Add(states, WS_SI_BURNING_STEPPES_REMAINING, remainingBurningSteppes);
        Add(states, WS_SI_PLAGUELANDS_REMAINING,     remainingEasternPlaguelands);
        Add(states, WS_SI_TANARIS_REMAINING,         remainingTanaris);
        Add(states, WS_SI_WINTERSPRING_REMAINING,    remainingWinterspring);
        return true;
    }
};
} // namespace

void AddScourgeInvasionWorldStates()
{
    new ScourgeInvasionWorldStates();
    McmWantHook(MCM_HOOK_PLAYER_WORLD_STATES);
}
} // namespace mod_event_scourge_invasion
