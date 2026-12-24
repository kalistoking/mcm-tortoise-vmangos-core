/*
 * Copyright (C) 2005-2011 MaNGOS <http://getmangos.com/>
 * Copyright (C) 2009-2011 MaNGOSZero <https://github.com/mangos/zero>
 * Copyright (C) 2011-2016 Nostalrius <https://nostalrius.org>
 * Copyright (C) 2016-2017 Elysium Project <https://github.com/elysium-project>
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

#ifndef MANGOS_WORLDSTATES_H
#define MANGOS_WORLDSTATES_H

#include "Platform/Define.h"
#include "Progression.h"
#include "ByteBuffer.h"

#include <utility>
#include <vector>

enum WorldStates
{
    // Silithus Outdoor PvP

    WS_OPVP_SI_GATHERED_A                       = 2313,
    WS_OPVP_SI_GATHERED_H                       = 2314,
    WS_OPVP_SI_SILITHYST_MAX                    = 2317,

    // Eastern Plaguelands Outdoor PvP

    WS_EASTWALL_TOWER_ALLIANCE                  = 2354, // Blue Tower icon on map
    WS_EASTWALL_TOWER_HORDE                     = 2356, // Red Tower icon on map
    WS_EASTWALL_TOWER_ALLIANCE_PROGRESSING      = 2357, // Blue Tower icon on map
    WS_EASTWALL_TOWER_HORDE_PROGRESSING         = 2358, // Red Tower icon on map
    WS_EASTWALL_TOWER_ALLIANCE_CONTESTED        = 2359, // Grey Tower icon on map
    WS_EASTWALL_TOWER_HORDE_CONTESTED           = 2360, // Grey Tower icon on map
    WS_EASTWALL_TOWER_NEUTRAL                   = 2361, // Grey Tower icon on map

    WS_NORTHPASS_TOWER_ALLIANCE                 = 2372, // Blue Tower icon on map
    WS_NORTHPASS_TOWER_HORDE                    = 2373, // Red Tower icon on map
    WS_NORTHPASS_TOWER_ALLIANCE_PROGRESSING     = 2364, // Blue Tower icon on map
    WS_NORTHPASS_TOWER_HORDE_PROGRESSING        = 2365, // Red Tower icon on map
    WS_NORTHPASS_TOWER_ALLIANCE_CONTESTED       = 2362, // Grey Tower icon on map
    WS_NORTHPASS_TOWER_HORDE_CONTESTED          = 2363, // Grey Tower icon on map
    WS_NORTHPASS_TOWER_NEUTRAL                  = 2352, // Grey Tower icon on map

    WS_PLAGUEWOOD_TOWER_ALLIANCE                = 2370, // Blue Tower icon on map
    WS_PLAGUEWOOD_TOWER_HORDE                   = 2371, // Red Tower icon on map
    WS_PLAGUEWOOD_TOWER_ALLIANCE_PROGRESSING    = 2368, // Blue Tower icon on map
    WS_PLAGUEWOOD_TOWER_HORDE_PROGRESSING       = 2369, // Red Tower icon on map
    WS_PLAGUEWOOD_TOWER_ALLIANCE_CONTESTED      = 2366, // Grey Tower icon on map
    WS_PLAGUEWOOD_TOWER_HORDE_CONTESTED         = 2367, // No Tower icon on map, 2367 is not working client side ".debug send worldstate 2367 1"
    WS_PLAGUEWOOD_TOWER_NEUTRAL                 = 2353, // Grey Tower icon on map

    WS_CROWN_GUARD_TOWER_ALLIANCE               = 2378, // Blue Tower icon on map
    WS_CROWN_GUARD_TOWER_HORDE                  = 2379, // Red Tower icon on map
    WS_CROWN_GUARD_TOWER_ALLIANCE_PROGRESSING   = 2376, // Blue Tower icon on map
    WS_CROWN_GUARD_TOWER_HORDE_PROGRESSING      = 2377, // Red Tower icon on map
    WS_CROWN_GUARD_TOWER_ALLIANCE_CONTESTED     = 2374, // Grey Tower icon on map
    WS_CROWN_GUARD_TOWER_HORDE_CONTESTED        = 2375, // Grey Tower icon on map
    WS_CROWN_GUARD_TOWER_NEUTRAL                = 2355, // Grey Tower icon on map

    WS_UI_TOWER_SLIDER_DISPLAY                  = 2426,
    WS_UI_TOWER_SLIDER_POSITION                 = 2427,
    WS_UI_TOWER_SLIDER_N                        = 2428,

    WS_UI_TOWER_COUNT_ALLIANCE                  = 2327,
    WS_UI_TOWER_COUNT_HORDE                     = 2328,
};

// helper functions for world state list fill
inline void FillInitialWorldState(std::vector<std::pair<uint32, int32>>& states, uint32 state, uint32 value)
{
    states.push_back({ state, value });
}

inline void FillInitialWorldState(std::vector<std::pair<uint32, int32>>& states, uint32 state, int32 value)
{
    states.push_back({ state, value });
}

inline void FillInitialWorldState(std::vector<std::pair<uint32, int32>>& states, uint32 state, bool value)
{
    states.push_back({ state, value ? 1 : 0 });
}

#endif
