/*
* Copyright (C) 2005-2011 MaNGOS <http://getmangos.com/>
* Copyright (C) 2009-2011 MaNGOSZero <https://github.com/mangos/zero>
* Copyright (C) 2011-2016 Nostalrius <https://nostalrius.org>
* Copyright (C) 2017- Light's Hope Project <https://github.com/LightsHope>
*
* This program is free software; you can redistribute it and/or modify
* it under the terms of the GNU General Public License as published by
* the Free Software Foundation; either version 2 of the License, or
* (at your option) any later version.
*
* This program is distributed in the hope that it will be useful,
* but WITHOUT ANY WARRANTY; without even the implied warranty of
* MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
* GNU General Public License for more details.
*
* You should have received a copy of the GNU General Public License
* along with this program; if not, write to the Free Software
* Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA
*/

#include "scriptPCH.h"
#include "Config/Config.h"
#include "events/war_effort_state.h"
#include "war_effort_ids.h"
#include <array>

void BuildWarEffortWorldStates(std::vector<std::pair<uint32, int32>>& states)
{
    for (int i = 0; i < NUM_FACTION_OBJECTIVES; ++i)
    {
        uint32 amount = sObjectMgr.GetSavedVariable(AllianceObjectives[i].currentVar, 0);

        states.emplace_back(AllianceObjectives[i].wsCurrent, amount);
        states.emplace_back(AllianceObjectives[i].wsRequired, AllianceObjectives[i].required);

        amount = sObjectMgr.GetSavedVariable(HordeObjectives[i].currentVar, 0);
        states.emplace_back(HordeObjectives[i].wsCurrent, amount);
        states.emplace_back(HordeObjectives[i].wsRequired, HordeObjectives[i].required);
    }

    for (int i = 0; i < NUM_SHARED_OBJECTIVES; ++i)
    {
        uint32 allianceContrib = GetTeamStock(SharedObjectives[i].itemId, TEAM_ALLIANCE);
        uint32 hordeContrib = GetTeamStock(SharedObjectives[i].itemId, TEAM_HORDE);

        states.emplace_back(SharedObjectives[i].wsAllianceCurrent, allianceContrib);
        states.emplace_back(SharedObjectives[i].wsHordeCurrent, hordeContrib);
        states.emplace_back(SharedObjectives[i].wsRequired, SharedObjectives[i].required);
    }
    WarEffortGameEvents activeEvent;
    if ((activeEvent = GetActiveTransportEvent()) != EVENT_WAR_EFFORT_TERMINATOR)
    {
        uint32 daysRemaining = 5;
        switch (activeEvent)
        {
            case EVENT_WAR_EFFORT_TRANSITION_DAY1:
                daysRemaining = 5;
                break;
            case EVENT_WAR_EFFORT_TRANSITION_DAY2:
                daysRemaining = 4;
                break;
            case EVENT_WAR_EFFORT_TRANSITION_DAY3:
                daysRemaining = 3;
                break;
            case EVENT_WAR_EFFORT_TRANSITION_DAY4:
                daysRemaining = 2;
                break;
            case EVENT_WAR_EFFORT_TRANSITION_DAY5:
                daysRemaining = 1;
        }

        states.emplace_back(WORLDSTATE_TRANSITION_DAYS_REMAINING, daysRemaining);
    }
}

// Will automatically add resources to all pools at a rate of 10% per call,
// which can be adjusted by a multiplier in the world config
void AutoCompleteWarEffortProgress()
{
    float rate = sConfig.GetFloatDefault("Rate.WarEffortResourceComplete", 0.0f);

    if (!rate)
        return;

    sLog.Out(LOG_SCRIPTS, LOG_LVL_MINIMAL, "[WarEffortEvent] Auto-completing war effort progress. Rate: %0.2f", rate);

    for (int i = 0; i < NUM_FACTION_OBJECTIVES; ++i)
    {
        AutoCompleteWarEffortResource(AllianceObjectives[i].itemId, AllianceObjectives[i].required,
            AllianceObjectives[i].currentVar, rate, TEAM_ALLIANCE);

        AutoCompleteWarEffortResource(HordeObjectives[i].itemId, HordeObjectives[i].required,
            HordeObjectives[i].currentVar, rate, TEAM_HORDE);
    }

    for (int i = 0; i < NUM_SHARED_OBJECTIVES; ++i)
    {
        uint32 allianceVar = GetSharedSavedVar(SharedObjectives[i].itemId, TEAM_ALLIANCE);
        uint32 hordeVar = GetSharedSavedVar(SharedObjectives[i].itemId, TEAM_HORDE);

        AutoCompleteWarEffortResource(SharedObjectives[i].itemId, SharedObjectives[i].required, allianceVar, rate, TEAM_ALLIANCE);
        AutoCompleteWarEffortResource(SharedObjectives[i].itemId, SharedObjectives[i].required, hordeVar, rate, TEAM_HORDE);
    }

    sLog.Out(LOG_SCRIPTS, LOG_LVL_MINIMAL, "[WarEffortEvent] Auto-complete done");
}

void AutoCompleteWarEffortResource(uint32 resourceId, uint32 required, uint32 savedVar, float rate, TeamId team)
{
    std::string teamStr;
    switch (team)
    {
        case TEAM_HORDE:
            teamStr = "Horde";
            break;
        case TEAM_ALLIANCE:
            teamStr = "Alliance";
            break;
    }

    uint32 amount = sObjectMgr.GetSavedVariable(savedVar, 0);
    if (amount >= required)
        return;

    uint32 increase = (uint32)(required * rate);
    if (amount + increase > required)
        increase = required - amount;

    amount += increase;

    sObjectMgr.SetSavedVariable(savedVar, amount, true);
    sLog.Out(LOG_SCRIPTS, LOG_LVL_MINIMAL, "[WarEffortEvent] %s resource %u (saved var: %u) incremented by %u to %u (goal: %u)",
        teamStr.c_str(), resourceId, savedVar, increase, amount, required);
}

uint32 GetSharedSavedVar(uint32 item, TeamId team)
{
    uint32 var = 0;
    if (team > 1)
    {
        sLog.Out(LOG_SCRIPTS, LOG_LVL_ERROR, "Invalid team specified for shared War Effort stock, %u", team);
        return 0;
    }

    switch (team)
    {
        case TEAM_ALLIANCE:
        {
            switch (item)
            {
            case 2840:
                var = VAR_WE_ALLIANCE_COPPER;
                break;
            case 8831:
                var = VAR_WE_ALLIANCE_PURPLELOTUS;
                break;
            case 4304:
                var = VAR_WE_ALLIANCE_THICKLEATHER;
                break;
            case 6887:
                var = VAR_WE_ALLIANCE_SPOTYELLOW;
                break;
            case 14529:
                var = VAR_WE_ALLIANCE_RUNEBANDAGE;
                break;
            default:
                sLog.Out(LOG_SCRIPTS, LOG_LVL_ERROR, "Invalid item %u for shared War Effort stock", item);
                break;
            }
            break;
        }
        case TEAM_HORDE:
        {
            switch (item)
            {
            case 2840:
                var = VAR_WE_HORDE_COPPER;
                break;
            case 8831:
                var = VAR_WE_HORDE_PURPLELOTUS;
                break;
            case 4304:
                var = VAR_WE_HORDE_THICKLEATHER;
                break;
            case 6887:
                var = VAR_WE_HORDE_SPOTYELLOW;
                break;
            case 14529:
                var = VAR_WE_HORDE_RUNEBANDAGE;
                break;
            default:
                sLog.Out(LOG_SCRIPTS, LOG_LVL_ERROR, "Invalid item %u for shared War Effort stock", item);
                break;
            }
            break;
        }
        default:
            break;
    }

    return var;
}

uint32 GetTeamStock(uint32 item, TeamId team)
{
    return sObjectMgr.GetSavedVariable(GetSharedSavedVar(item, team), 0);
}

WarEffortGameEvents GetActiveTransportEvent()
{
    static WarEffortGameEvents transportEvents[5] = {
        EVENT_WAR_EFFORT_TRANSITION_DAY1,
        EVENT_WAR_EFFORT_TRANSITION_DAY2,
        EVENT_WAR_EFFORT_TRANSITION_DAY3,
        EVENT_WAR_EFFORT_TRANSITION_DAY4,
        EVENT_WAR_EFFORT_TRANSITION_DAY5
    };

    // Return highest most active event
    for (int i = 4; i >= 0; --i)
    {
        if (sGameEventMgr.IsActiveEvent(transportEvents[i]))
            return transportEvents[i];
    }

    return EVENT_WAR_EFFORT_TERMINATOR;
}

bool GetWarEffortStockInfo(uint32 resourceId, WarEffortStockInfo &info, TeamId team)
{
    bool found = false;
    for (int i = 0; i < NUM_SHARED_OBJECTIVES && !found; ++i)
    {
        if (SharedObjectives[i].itemId == resourceId)
        {
            found = true;
            info.count = GetTeamStock(resourceId, team);
            info.required = SharedObjectives[i].required;
            info.proto = sObjectMgr.GetItemPrototype(resourceId);
            info.currentVar = GetSharedSavedVar(resourceId, team);
        }
    }

    for (int i = 0; i < NUM_FACTION_OBJECTIVES && !found; ++i)
    {
        if (AllianceObjectives[i].itemId == resourceId)
        {
            found = true;
            info.count = sObjectMgr.GetSavedVariable(AllianceObjectives[i].currentVar, 0);
            info.required = AllianceObjectives[i].required;
            info.proto = sObjectMgr.GetItemPrototype(resourceId);
            info.currentVar = resourceId;
        }
        else if (HordeObjectives[i].itemId == resourceId)
        {
            found = true;
            info.count = sObjectMgr.GetSavedVariable(HordeObjectives[i].currentVar, 0);
            info.required = HordeObjectives[i].required;
            info.proto = sObjectMgr.GetItemPrototype(resourceId);
            info.currentVar = resourceId;
        }
    }

    return found;
}
