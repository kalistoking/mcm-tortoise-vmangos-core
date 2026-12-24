// SPDX-License-Identifier: GPL-2.0-or-later
// Molten Core's scripts, registered from the module: the module holds the whole of the map's C++.
// The legacy Script + RegisterSelf registers each under the script_name the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_molten_core
{
    void AddSC_boss_garr();
    void AddSC_boss_gehennas();
    void AddSC_boss_golemagg();
    void AddSC_boss_lucifron();
    void AddSC_boss_magmadar();
    void AddSC_boss_shazzrah();
    void AddSC_boss_sulfuron();
    void AddSC_molten_core();
    void AddSC_boss_incindis();
    void AddSC_molten_core_runes();
    void AddSC_boss_majordomo();
    void AddSC_boss_baron_geddon();
    void AddSC_boss_thane();
    void AddSC_boss_twin_golems();
    void AddSC_boss_ragnaros();
    void AddSC_instance_molten_core();
}

namespace
{
class MoltenCoreChestSeams : public WorldScript
{
public:
    MoltenCoreChestSeams() : WorldScript("mod-molten-core_MoltenCoreChestSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_GO_LOOT_SNAPSHOT:
            {
                if (args->size < sizeof(McmHookGoLootSnapshot))
                    return false;
                auto* h = static_cast<McmHookGoLootSnapshot*>(const_cast<McmHookArgs*>(args));
                // Cache of the Firelord (Majordomo Executus): only the players in the map at its spawn may loot it
                if (h->entry == 179703)
                    h->snapshot = 1;
                return true;
            }
        }
        return false;
    }
};
}

namespace
{
// Periodic damage that rolls its resists like a direct spell (video and log proof), not at a tenth of the chance.
class MoltenCoreResists : public WorldScript
{
public:
    MoltenCoreResists() : WorldScript("mod-molten-core_MoltenCoreResists") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_DOT_FULL_RESIST || args->size < sizeof(McmHookDotFullResist))
            return false;
        auto* h = static_cast<McmHookDotFullResist*>(const_cast<McmHookArgs*>(args));
        switch (h->spell_id)
        {
            case 20564:     // Ragnaros' Elemental Fire
                h->full_resist = 1;
                break;
        }
        return true;
    }
};
}

namespace
{
// Before patch 1.3 a player who died in Molten Core revived at Blackrock Depths through this trigger.
class MoltenCoreCorpseTrigger : public WorldScript
{
public:
    MoltenCoreCorpseTrigger() : WorldScript("mod-molten-core_MoltenCoreCorpseTrigger") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_CORPSE_AREA_TRIGGER || args->size < sizeof(McmHookCorpseAreaTrigger))
            return false;
        auto* h = static_cast<McmHookCorpseAreaTrigger*>(const_cast<McmHookArgs*>(args));
        if (sWorld.GetWowPatch() > WOW_PATCH_102 || h->corpseMap != MAP_MOLTEN_CORE || h->trigger != 1466)
            return false;
        Player* player = static_cast<Player*>(h->player);
        player->ResurrectPlayer(0.5f);
        player->SpawnCorpseBones();
        player->TeleportTo(MAP_BLACKROCK_DEPTHS, 458.32f, 26.52f, -70.67f, 4.95f);
        h->handled = 1;
        return true;
    }
};
}

namespace mod_molten_core
{
    void AddSC_spell_effects();
void AddSC_mod_molten_core_dummy_auras();
}

void Addmod_molten_coreScripts()
{
    // conf/mod-molten-core.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-molten-core.Enable", true))
    {
        sLog.outString("[mod-molten-core] disabled by mod-molten-core.Enable -- no script registered");
        return;
    }
    mod_molten_core::AddSC_spell_effects();
    mod_molten_core::AddSC_mod_molten_core_dummy_auras();
    if (ModuleCppEnabled("mod-molten-core"))
    {
        mod_molten_core::AddSC_boss_garr();
        mod_molten_core::AddSC_boss_gehennas();
        mod_molten_core::AddSC_boss_golemagg();
        mod_molten_core::AddSC_boss_lucifron();
        mod_molten_core::AddSC_boss_magmadar();
        mod_molten_core::AddSC_boss_shazzrah();
        mod_molten_core::AddSC_boss_sulfuron();
        mod_molten_core::AddSC_molten_core();
    }
    mod_molten_core::AddSC_boss_incindis();
    if (ModuleCppEnabled("mod-molten-core"))
    {
        mod_molten_core::AddSC_molten_core_runes();
        mod_molten_core::AddSC_boss_majordomo();
        mod_molten_core::AddSC_boss_baron_geddon();
        mod_molten_core::AddSC_boss_thane();
        mod_molten_core::AddSC_boss_twin_golems();
        mod_molten_core::AddSC_boss_ragnaros();
        mod_molten_core::AddSC_instance_molten_core();
    }
    // the rows cannot say this, so it does not follow the C++ switch
    McmWantHook(MCM_HOOK_GO_LOOT_SNAPSHOT);
    new MoltenCoreChestSeams();
    // the rows cast these spells too, so this does not follow the C++ switch
    McmWantHook(MCM_HOOK_DOT_FULL_RESIST);
    new MoltenCoreResists();
    McmWantHook(MCM_HOOK_CORPSE_AREA_TRIGGER);
    new MoltenCoreCorpseTrigger();
    sLog.outString("[mod-molten-core] Molten Core's scripts registered from the module");
}
