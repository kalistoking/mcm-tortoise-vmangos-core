// SPDX-License-Identifier: GPL-2.0-or-later
// Miscellaneous's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_miscellaneous
{
    void AddSC_areatrigger_scripts();
    void AddSC_custom_exploration_triggers();
    void AddSC_CUSTOM_SPELL();
    void AddSC_gardening();
    void AddSC_go_scripts();
    void AddSC_item_orb_of_draconic_energy();
    void AddSC_jewelcrafting();
    void AddSC_npc_ptr();
    void AddSC_random_scripts_0();
    void AddSC_random_scripts_1();
    void AddSC_random_scripts_2();
    void AddSC_random_scripts_3();
    void AddSC_boss_omen();
    void AddSC_npc_loothelper();
    void AddSC_chronoboon_world_buffs();
    void AddSC_honor_rank_display();
    void AddSC_loothelper_command();
    void AddSC_miscellaneous_auras();
    void AddSC_miscellaneous_player_auras();
    void AddSC_miscellaneous_player_rules();
}

namespace
{
// Clean Up Stink Bomb fails without a stink bomb.
class MiscellaneousStinkBomb : public WorldScript
{
public:
    MiscellaneousStinkBomb() : WorldScript("mod-miscellaneous_MiscellaneousStinkBomb") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_SPELL_SCRIPT_GO_REQUIRED || args->size < sizeof(McmHookSpellScriptGoRequired))
            return false;
        auto* h = static_cast<McmHookSpellScriptGoRequired*>(const_cast<McmHookArgs*>(args));
        switch (h->spell_id)
        {
            case 24973:
                h->required = 1;
                break;
        }
        return true;
    }
};
}

namespace mod_miscellaneous
{
void AddSC_mod_miscellaneous_dummy_auras();
}

namespace mod_miscellaneous
{
void AddSC_mod_miscellaneous_periodic_auras();
}

void Addmod_miscellaneousScripts()
{
    // conf/mod-miscellaneous.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-miscellaneous.Enable", true))
    {
        sLog.outString("[mod-miscellaneous] disabled by mod-miscellaneous.Enable -- no script registered");
        return;
    }
    mod_miscellaneous::AddSC_mod_miscellaneous_periodic_auras();
    mod_miscellaneous::AddSC_mod_miscellaneous_dummy_auras();
    mod_miscellaneous::AddSC_areatrigger_scripts();
    mod_miscellaneous::AddSC_custom_exploration_triggers();
    mod_miscellaneous::AddSC_CUSTOM_SPELL();
    mod_miscellaneous::AddSC_gardening();
    mod_miscellaneous::AddSC_go_scripts();
    mod_miscellaneous::AddSC_item_orb_of_draconic_energy();
    mod_miscellaneous::AddSC_jewelcrafting();
    mod_miscellaneous::AddSC_npc_ptr();
    mod_miscellaneous::AddSC_random_scripts_0();
    mod_miscellaneous::AddSC_random_scripts_1();
    mod_miscellaneous::AddSC_random_scripts_2();
    mod_miscellaneous::AddSC_random_scripts_3();
    mod_miscellaneous::AddSC_boss_omen();
    mod_miscellaneous::AddSC_npc_loothelper();
    mod_miscellaneous::AddSC_chronoboon_world_buffs();
    mod_miscellaneous::AddSC_honor_rank_display();
    mod_miscellaneous::AddSC_loothelper_command();
    mod_miscellaneous::AddSC_miscellaneous_auras();
    mod_miscellaneous::AddSC_miscellaneous_player_auras();
    mod_miscellaneous::AddSC_miscellaneous_player_rules();
    McmWantHook(MCM_HOOK_SPELL_SCRIPT_GO_REQUIRED);
    new MiscellaneousStinkBomb();
    sLog.outString("[mod-miscellaneous] Miscellaneous's scripts registered from the module");
}
