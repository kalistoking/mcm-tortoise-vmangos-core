// SPDX-License-Identifier: GPL-2.0-or-later
// The hidden lake of the Wetlands gives no fish.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"

namespace mod_zone_wetlands
{
namespace
{
class HiddenLake : public WorldScript
{
public:
    HiddenLake() : WorldScript("mod-zone-wetlands_HiddenLake") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_FISHING_LOOT || args->size < sizeof(McmHookFishingLoot))
            return false;
        auto* h = static_cast<McmHookFishingLoot*>(const_cast<McmHookArgs*>(args));
        if (h->area == 11 && static_cast<Player*>(h->player)->IsWithinDist2d(-4074.74f, -1315.79f, 100.0f))
            h->none = 1;
        return true;
    }
};
}

void AddSC_fishing()
{
    new HiddenLake();
    McmWantHook(MCM_HOOK_FISHING_LOOT);
}
}
