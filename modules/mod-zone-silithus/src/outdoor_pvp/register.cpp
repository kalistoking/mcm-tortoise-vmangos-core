// SPDX-License-Identifier: GPL-2.0-or-later
// Silithus's outdoor PvP, registered when the module loads; the maps created later get it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "World.h"

void AddSC_outdoorpvp_si();

namespace mod_zone_silithus
{
void RegisterOutdoorPvPSilithus()
{
#if SUPPORTED_CLIENT_BUILD > CLIENT_BUILD_1_11_2
    if (sWorld.GetWowPatch() >= WOW_PATCH_112 && sConfig.GetBoolDefault("OutdoorPvP.SI.Enable", true))
        AddSC_outdoorpvp_si();
#endif
}
}
