// SPDX-License-Identifier: GPL-2.0-or-later
// Moonglade's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"
#include "ModuleCpp.h"

namespace mod_zone_moonglade
{
    void AddSC_moonglade();
}

namespace
{
class MoongladeSeams : public WorldScript
{
public:
    MoongladeSeams() : WorldScript("mod-zone-moonglade_MoongladeSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_DOT_FULL_RESIST || args->size < sizeof(McmHookDotFullResist))
            return false;
        auto* h = static_cast<McmHookDotFullResist*>(const_cast<McmHookArgs*>(args));
        if (h->spell_id == 24818)   // the green dragons' Noxious Breath
            h->full_resist = 1;
        return true;
    }
};
}

void Addmod_zone_moongladeScripts()
{
    // conf/mod-zone-moonglade.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-zone-moonglade.Enable", true))
    {
        sLog.outString("[mod-zone-moonglade] disabled by mod-zone-moonglade.Enable -- no script registered");
        return;
    }
    if (ModuleCppEnabled("mod-zone-moonglade"))
    {
        mod_zone_moonglade::AddSC_moonglade();
    }
    // the rows cast the spell too, so this does not follow the C++ switch
    McmWantHook(MCM_HOOK_DOT_FULL_RESIST);
    new MoongladeSeams();
    sLog.outString("[mod-zone-moonglade] Moonglade's scripts registered from the module");
}
