// SPDX-License-Identifier: GPL-2.0-or-later
// Blackwing Lair's scripts, registered from the module: the core has no copy of them. The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_blackwing_lair
{
    void AddSC_blackwing_lair_trash();
    void AddSC_boss_broodlord();
    void AddSC_boss_ebonroc();
    void AddSC_boss_firemaw();
    void AddSC_boss_flamegor();
    void AddSC_blackwing_lair_death_talon_captain();
    void AddSC_boss_vael();
    void AddSC_boss_razorgore();
    void AddSC_boss_chromaggus();
    void AddSC_boss_nefarian();
    void AddSC_boss_victor_nefarius();
    void AddSC_instance_blackwing_lair();
}

namespace
{
// Periodic damage that rolls its resists like a direct spell (video and log proof), not at a tenth of the chance.
class BlackwingLairResists : public WorldScript
{
public:
    BlackwingLairResists() : WorldScript("mod-blackwing-lair_BlackwingLairResists") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_DOT_FULL_RESIST || args->size < sizeof(McmHookDotFullResist))
            return false;
        auto* h = static_cast<McmHookDotFullResist*>(const_cast<McmHookArgs*>(args));
        switch (h->spell_id)
        {
            case 22442:     // Death Talon Hatcher's Growing Flames
            case 23461:     // Vaelastrasz's Flame Breath
                h->full_resist = 1;
                break;
        }
        return true;
    }
};

// Chromaggus's Time Lapse makes its targets a secondary focus.
class BlackwingLairTimeLapse : public WorldScript
{
public:
    BlackwingLairTimeLapse() : WorldScript("mod-blackwing-lair_BlackwingLairTimeLapse") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_AURA_SECONDARY_FOCUS || args->size < sizeof(McmHookAuraSecondaryFocus))
            return false;
        auto* h = static_cast<McmHookAuraSecondaryFocus*>(const_cast<McmHookArgs*>(args));
        switch (h->spell_id)
        {
            case 23310:
            case 23312:
                h->secondary = 1;
                break;
        }
        return true;
    }
};
}

namespace mod_blackwing_lair
{
void AddSC_mod_blackwing_lair_periodic_auras();
}

namespace mod_blackwing_lair
{
void AddSC_mod_blackwing_lair_charge_auras();
}

void Addmod_blackwing_lairScripts()
{
    // conf/mod-blackwing-lair.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-blackwing-lair.Enable", true))
    {
        sLog.outString("[mod-blackwing-lair] disabled by mod-blackwing-lair.Enable -- no script registered");
        return;
    }
    mod_blackwing_lair::AddSC_mod_blackwing_lair_charge_auras();
    mod_blackwing_lair::AddSC_mod_blackwing_lair_periodic_auras();
    if (ModuleCppEnabled("mod-blackwing-lair"))
    {
        mod_blackwing_lair::AddSC_blackwing_lair_trash();
        mod_blackwing_lair::AddSC_boss_broodlord();
        mod_blackwing_lair::AddSC_boss_ebonroc();
        mod_blackwing_lair::AddSC_boss_firemaw();
        mod_blackwing_lair::AddSC_boss_flamegor();
        mod_blackwing_lair::AddSC_blackwing_lair_death_talon_captain();
        mod_blackwing_lair::AddSC_boss_vael();
        mod_blackwing_lair::AddSC_boss_razorgore();
        mod_blackwing_lair::AddSC_boss_chromaggus();
    }
    mod_blackwing_lair::AddSC_boss_nefarian();
    if (ModuleCppEnabled("mod-blackwing-lair"))
    {
        mod_blackwing_lair::AddSC_boss_victor_nefarius();
        mod_blackwing_lair::AddSC_instance_blackwing_lair();
    }
    // the rows cast these spells too, so this does not follow the C++ switch
    McmWantHook(MCM_HOOK_DOT_FULL_RESIST);
    new BlackwingLairResists();
    McmWantHook(MCM_HOOK_AURA_SECONDARY_FOCUS);
    new BlackwingLairTimeLapse();
    sLog.outString("[mod-blackwing-lair] Blackwing Lair's scripts registered from the module");
}
