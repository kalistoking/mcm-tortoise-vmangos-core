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
#include "CreatureEventAI.h"
#include "world_event_wareffort.h"
#include <array>

void BuildWarEffortWorldStates(std::vector<std::pair<uint32, int32>>& states)
{
    for (int i = 0; i < NUM_FACTION_OBJECTIVES; ++i)
    {
        uint32 amount = sObjectMgr.GetSavedVariable(AllianceObjectives[i].currentVar, 0);

        FillInitialWorldState(states, AllianceObjectives[i].wsCurrent, amount);
        FillInitialWorldState(states, AllianceObjectives[i].wsRequired, AllianceObjectives[i].required);

        amount = sObjectMgr.GetSavedVariable(HordeObjectives[i].currentVar, 0);
        FillInitialWorldState(states, HordeObjectives[i].wsCurrent, amount);
        FillInitialWorldState(states, HordeObjectives[i].wsRequired, HordeObjectives[i].required);
    }

    for (int i = 0; i < NUM_SHARED_OBJECTIVES; ++i)
    {
        uint32 allianceContrib = GetTeamStock(SharedObjectives[i].itemId, TEAM_ALLIANCE);
        uint32 hordeContrib = GetTeamStock(SharedObjectives[i].itemId, TEAM_HORDE);

        FillInitialWorldState(states, SharedObjectives[i].wsAllianceCurrent, allianceContrib);
        FillInitialWorldState(states, SharedObjectives[i].wsHordeCurrent, hordeContrib);
        FillInitialWorldState(states, SharedObjectives[i].wsRequired, SharedObjectives[i].required);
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

        FillInitialWorldState(states, WS_WE_TRANSITION_DAYS_REMAINING, daysRemaining);
    }
}

// Will automatically add resources to all pools at a rate of 10% per call,
// which can be adjusted by a multiplier in the world config
void AutoCompleteWarEffortProgress()
{
    float rate = sWorld.getConfig(CONFIG_FLOAT_RATE_WAR_EFFORT_RESOURCE);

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

uint32 GetWarEffortGossipTextId(uint32 item, TeamId team, bool objectiveReached)
{
    WarEffortGossip gossip = GetWarEffortGossip(item);

    uint32 gossipTextId = 0;
    switch (team)
    {
        case TEAM_ALLIANCE:
        {
            if (objectiveReached)
                gossipTextId = gossip.completeTextAlliance;
            else
                gossipTextId = gossip.progressTextAlliance;
            break;
        }
        case TEAM_HORDE:
        {
            if (objectiveReached)
                gossipTextId = gossip.completeTextHorde;
            else
                gossipTextId = gossip.progressTextHorde;
            break;
        }
        default:
            break;
    }

    // Gossip def is missing (0)
    if (!gossipTextId)
        gossipTextId = 2;

    return gossipTextId;
}

const WarEffortGossip& GetWarEffortGossip(uint32 item)
{
    for (const auto& i : WarEffortGossipText)
    {
        if (item == i.itemId)
            return i;
    }

    sLog.Out(LOG_SCRIPTS, LOG_LVL_ERROR, "Cannot find war effort gossip text for the given item %u", item);

    return WarEffortGossipText[0];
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

/*###
## npc_AQwar_collector
###*/

// UPDATE `creature_template` SET `script_name` = 'npc_AQwar_collector' WHERE `subname` like '%collector%' and subname not like '%ancestry%';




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


/*#####
## npc_resonating_Crystal
######*/

// UPDATE `creature_template` SET `script_name` = 'npc_resonating_Crystal' WHERE `entry` = 15769;

enum
{
    GO_RESONATING_CRYSTAL_FORMATION = 180810,

    MAX_SIGHT_DISTANCE = 55,

    // C'Thun's Mind Control has varying strengths based on location
    WHISPERINGS_OF_CTHUN_0 = 26259, // (10-21) Barrens
    WHISPERINGS_OF_CTHUN_1 = 26258, // (21-41) 1K Needles
    WHISPERINGS_OF_CTHUN_2 = 26195, // (30-41) Desolace?
    WHISPERINGS_OF_CTHUN_3 = 26197, // (41-51) Feralas/Tanaris/Un'Goro
    WHISPERINGS_OF_CTHUN_4 = 26198, // (51-71) Silithus

    ZONE_BARRENS = 17,
    ZONE_THOUSAND_NEEDLES = 400,
    ZONE_DESOLACE = 405,
    ZONE_FERALAS = 357,
    ZONE_TANARIS = 440,
    ZONE_UN_GORO = 490,
    ZONE_SILITHUS = 1377,
};



const static G3D::Vector3 ironforgeInfantryOrigin = { -6969.21f, 962.33f, 11.88f };
//const static G3D::Vector3 orgrimmarInfantryOrigin = { -6978.96f, 940.72f, 12.65f }; // Units kinda mashed together. Looks cool, but a bit messy
const static G3D::Vector3 orgrimmarInfantryOrigin = { -6975.30f, 940.14f, 13.14f };
const static G3D::Vector3 saurfangWaveIncomingPosition = { -6985.67f, 956.06f, 10.21f };

enum
{
    BCT_SAURFANG_FRIENDLY_DIED_EMOTE = 11525,
    BCT_SAURFANG_FRIENDLY_DIED_SAY1 = 11526,
    BCT_SAURFANG_FRIENDLY_DIED_SAY2 = 11529,

    SPELL_SF_VENGEANCE = 26331,
    NPC_SAURFANG = 14720
};









const static G3D::Vector3 priestessOrigin = { -6952.21f, 955.01f, 15.83f };
const static G3D::Vector3 priestessEnd = { -6968.14f, 926.90f, 11.83f };

// Nasty way to increment the index for each successive priestess spawn
static uint8 priestessIndex = 0;



enum
{
    BCT_SAURFANG_SPEECH1         = 11620,
    BCT_SAURFANG_SPEECH2         = 11621,
    BCT_SAURFANG_SPEECH3         = 11622,
    BCT_SAURFANG_SPEECH4         = 11623,
    BCT_SAURFANG_SPEECH5         = 11624,
    BCT_SAURFANG_SPEECH6         = 11625,
    BCT_SAURFANG_SPEECH7         = 11626,
    BCT_SAURFANG_SPEECH8         = 11627,
    BCT_SAURFANG_SPEECH9         = 11628,
    BCT_SAURFANG_SPEECH10        = 11629,
    BCT_SAURFANG_SPEECH11        = 11630,
    BCT_SAURFANG_SPEECH12        = 11631,
    BCT_SAURFANG_SPEECH13        = 11646,
    BCT_SAURFANG_SPEECH14        = 11647,
    BCT_SAURFANG_FINAL_BATTLE    = 11619,

    BCT_SAURFANG_AGGRO1          = 11527, // guessed
    BCT_SAURFANG_AGGRO2          = 11528, // guessed
    BCT_SAURFANG_AGGRO3          = 11538, // sniffed
    BCT_SAURFANG_AGGRO4          = 11540, // sniffed
    BCT_SAURFANG_AGGRO5          = 11541, // guessed
    BCT_SAURFANG_AGGRO6          = 11614, // sniffed
    BCT_SAURFANG_AGGRO7          = 11615, // sniffed
    BCT_SAURFANG_AGGRO8          = 11616, // sniffed
    BCT_SAURFANG_AGGRO9          = 11648, // sniffed

    BCT_SAURFANG_KILLED_UNIT     = 7237,  // sniffed
    BCT_SAURFANG_RAGE            = 11563, // sniffed
    BCT_SAURFANG_BATTLE_WON      = 11651, // sniffed

    SPELL_SF_TERRIFYING_ROAR        = 14100,
    SPELL_SF_CLEAVE                 = 16044,
    SPELL_SF_CHARGE                 = 15749,
    SPELL_SF_MORTAL_STRIKE          = 24573,
    SPELL_SF_SAURFANG_RAGE          = 26341,

    FACTION_MIGHT_OF_KALIMDOR       = 777,
};

static constexpr uint32 saurfangSpeech[] = { BCT_SAURFANG_SPEECH1, BCT_SAURFANG_SPEECH2, BCT_SAURFANG_SPEECH3, BCT_SAURFANG_SPEECH4, BCT_SAURFANG_SPEECH5, BCT_SAURFANG_SPEECH6, BCT_SAURFANG_SPEECH7, BCT_SAURFANG_SPEECH8, BCT_SAURFANG_SPEECH9, BCT_SAURFANG_SPEECH10, BCT_SAURFANG_SPEECH11, BCT_SAURFANG_SPEECH12, BCT_SAURFANG_SPEECH13, BCT_SAURFANG_SPEECH14 };

std::array<Position, 12> const saurfangGatePath
{{
    { -7002.48f, 967.38f, 6.70f, 3.15f },
    { -7205.49f, 967.08f, 0.95f, 2.9f },
    { -7265.48f, 995.34f, 2.55f, 3.16f },
    { -7418.73f, 1000.99f, 0.91f, 2.91f },
    { -7661.01f, 1052.23f, 4.82f, 2.32f },
    { -7759.05f, 1164.64f, 0.02f, 2.22f },
    { -7810.24f, 1275.49f, -11.08f, 2.72f },
    { -7909.35f, 1319.05f, -7.79f, 2.32f },
    { -7952.77f, 1377.95f, 2.94f, 1.38f },
    { -7933.09f, 1490.65f, -6.62f, 2.68f },
    { -8014.01f, 1532.97f, 2.81f, 3.10f },
    { -8079.99f, 1523.19f, 2.61f, 3.15f }
}};



enum
{
    NPC_COLOSSAL_ANUBISATH = 15743,
    NPC_QIRAJI_DESTROYER = 15744,

    BCT_QIRAJI_SUMMONED_1 = 11536,
    BCT_QIRAJI_SUMMONED_2 = 11611,
    BCT_QIRAJI_SUMMONED_3 = 11612,
    BCT_QIRAJI_SUMMONED_4 = 11613,
};



