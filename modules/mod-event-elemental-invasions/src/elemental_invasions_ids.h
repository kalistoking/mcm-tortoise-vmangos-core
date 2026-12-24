// SPDX-License-Identifier: GPL-2.0-or-later
// The event ids, saved variables and world states this module uses.
#pragma once

#include "GameEventMgr.h"
#include "ObjectMgr.h"

enum
{
    EVENT_INVASION = 13,
    EVENT_FIRE = 68,
    EVENT_AIR = 69,
    EVENT_EARTH = 70,
    EVENT_WATER = 71,
    EVENT_BOSS_F = 72,
    EVENT_BOSS_A = 73,
    EVENT_BOSS_E = 74,
    EVENT_BOSS_W = 75,
    BOSS_A_GUID = 58000,
    BOSS_W_GUID = 1184054,
    BOSS_F_GUID = 58300,
    BOSS_E_GUID = 58100,
    VAR_FIRE = 30008,
    VAR_WATER = 30009,
    VAR_EARTH = 30010,
    VAR_AIR = 30011,
    VAR_FIRE_KILLS = 30012,
    VAR_WATER_KILLS = 30013,
    VAR_EARTH_KILLS = 30014,
    VAR_AIR_KILLS = 30015,
    VAR_INVAS_TIMER = 30016,
    VAR_DELAY_FIRE = 30017,
    VAR_DELAY_WATER = 30018,
    VAR_DELAY_EARTH = 30019,
    VAR_DELAY_AIR = 30020,
    STAGE_BOSS = 5,
    STAGE_BOSS_DOWN = 6,
    EVENT_IND_FIRE = 0,
    EVENT_IND_AIR = 1,
    EVENT_IND_EARTH = 2,
    EVENT_IND_WATER = 3,
};
