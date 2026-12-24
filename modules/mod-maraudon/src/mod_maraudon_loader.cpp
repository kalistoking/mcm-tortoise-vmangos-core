// SPDX-License-Identifier: GPL-2.0-or-later
// Maraudon's scripts, registered from the module: the core has no copy of them (a later step moved Celebras the Redeemed in).
// The legacy Script + RegisterSelf registers each under the script_name the world database gives it.
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"
#include "Config/Config.h"
#include "ModuleCpp.h"

namespace mod_maraudon
{
    void AddSC_boss_celebras_the_cursed();
    void AddSC_boss_landslide();
    void AddSC_boss_noxxion();
    void AddSC_boss_ptheradras();
    void AddSC_instance_maraudon();
    void AddSC_celebras_spirit();
}

namespace
{
class LarvaSpewerTrap : public WorldScript
{
public:
    LarvaSpewerTrap() : WorldScript("mod-maraudon_LarvaSpewerTrap") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_SPELL_OPEN_TRAP || args->size < sizeof(McmHookSpellOpenTrap))
            return false;
        auto* h = static_cast<McmHookSpellOpenTrap*>(const_cast<McmHookArgs*>(args));
        GameObject* go = static_cast<GameObject*>(h->game_object);
        if (go->GetEntry() != 178559)   // Larva Spewer
            return false;

        // Alternative state = destroyed
        go->SetGoState(GO_STATE_ACTIVE_ALTERNATIVE);
        if (go->GetInstanceData())
            go->GetInstanceData()->SetData(0 /*TYPE_LARVA_SPEWER*/, 3 /*DONE*/);
        h->handled = 1;
        return true;
    }
};
}

void Addmod_maraudonScripts()
{
    // conf/mod-maraudon.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-maraudon.Enable", true))
    {
        sLog.outString("[mod-maraudon] disabled by mod-maraudon.Enable -- no script registered");
        return;
    }
    // the core has no copy of this case, so it does not follow the C++ switch
    McmWantHook(MCM_HOOK_SPELL_OPEN_TRAP);
    new LarvaSpewerTrap();
    if (ModuleCppEnabled("mod-maraudon"))
    {
        mod_maraudon::AddSC_boss_celebras_the_cursed();
        mod_maraudon::AddSC_boss_landslide();
        mod_maraudon::AddSC_boss_noxxion();
        mod_maraudon::AddSC_boss_ptheradras();
        mod_maraudon::AddSC_instance_maraudon();
        mod_maraudon::AddSC_celebras_spirit();
    }
    sLog.outString("[mod-maraudon] Maraudon's scripts registered from the module");
}
