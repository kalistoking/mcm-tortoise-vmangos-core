// SPDX-License-Identifier: GPL-2.0-or-later
// The event ids, saved variables and world states this module uses.
#pragma once

#include "GameEventMgr.h"
#include "ObjectMgr.h"

enum WarEffortEventStage
{
    WAR_EFFORT_STAGE_COLLECTION = 0,
    WAR_EFFORT_STAGE_READY = 1,
    WAR_EFFORT_STAGE_MOVE_1 = 2,
    WAR_EFFORT_STAGE_MOVE_2 = 3,
    WAR_EFFORT_STAGE_MOVE_3 = 4,
    WAR_EFFORT_STAGE_MOVE_4 = 5,
    WAR_EFFORT_STAGE_MOVE_5 = 6,
    WAR_EFFORT_STAGE_GONG_WAIT = 7,
    WAR_EFFORT_STAGE_GONG_RUNG = 8,
    WAR_EFFORT_STAGE_BATTLE = 9,
    WAR_EFFORT_STAGE_CH_ATTACK = 10,
    WAR_EFFORT_STAGE_FINALBATTLE = 11,
    WAR_EFFORT_STAGE_COMPLETE = 12,
};

enum
{
    WAR_EFFORT_COLLECTION_TRANSITION_TIME = 10 * MINUTE,
    WAR_EFFORT_MOVE_TRANSITION_TIME = DAY,
    WAR_EFFORT_GONG_DURATION = 10 * HOUR,
    WAR_EFFORT_CH_ATTACK_TIME = 4 * HOUR,
    WAR_EFFORT_FINAL_BATTLE_TIME = 4 * HOUR,
    WAR_EFFORT_TEXT_CRYSTALS = 11432,
    WAR_EFFORT_TEXT_BATTLE_OVER = 11649,
    WAR_EFFORT_ASHI_REWARD = 0x01,
    WAR_EFFORT_ZORA_REWARD = 0x02,
    WAR_EFFORT_REGAL_REWARD = 0x04,
    VAR_WE_ALLIANCE_COPPER = 30024,
    VAR_WE_HORDE_COPPER = 30025,
    VAR_WE_ALLIANCE_PURPLELOTUS = 30026,
    VAR_WE_HORDE_PURPLELOTUS = 30027,
    VAR_WE_ALLIANCE_THICKLEATHER = 30028,
    VAR_WE_HORDE_THICKLEATHER = 30029,
    VAR_WE_ALLIANCE_SPOTYELLOW = 30030,
    VAR_WE_HORDE_SPOTYELLOW = 30031,
    VAR_WE_ALLIANCE_RUNEBANDAGE = 30032,
    VAR_WE_HORDE_RUNEBANDAGE = 30033,
    VAR_WE_STAGE = 30050,
    VAR_WE_STAGE_TRANSITION_TIME = 30051,
    VAR_WE_GONG_TIME = 30052,
    VAR_WE_AUTOCOMPLETE_TIME = 30054,
    VAR_WE_HIVE_REWARD = 30055,
    WS_WE_TRANSITION_DAYS_REMAINING = 2113,
};

inline char const* WarEffortStageToString(uint32 stage)
{
    switch (stage)
    {
        case WAR_EFFORT_STAGE_COLLECTION:
            return "Collection of Materials";
        case WAR_EFFORT_STAGE_READY:
            return "Material Collection Ready";
        case WAR_EFFORT_STAGE_MOVE_1:
            return "Moving to Silithus Day 1";
        case WAR_EFFORT_STAGE_MOVE_2:
            return "Moving to Silithus Day 2";
        case WAR_EFFORT_STAGE_MOVE_3:
            return "Moving to Silithus Day 3";
        case WAR_EFFORT_STAGE_MOVE_4:
            return "Moving to Silithus Day 4";
        case WAR_EFFORT_STAGE_MOVE_5:
            return "Moving to Silithus Day 5";
        case WAR_EFFORT_STAGE_GONG_WAIT:
            return "Waiting for Gong to be Rung";
        case WAR_EFFORT_STAGE_GONG_RUNG:
            return "Gong has been Rung";
        case WAR_EFFORT_STAGE_BATTLE:
            return "Battle at Gate";
        case WAR_EFFORT_STAGE_CH_ATTACK:
            return "Cenarion Hold Attack";
        case WAR_EFFORT_STAGE_FINALBATTLE:
            return "Final Battle";
        case WAR_EFFORT_STAGE_COMPLETE:
            return "Completed";
    }
    return "UNKNOWN";
}
