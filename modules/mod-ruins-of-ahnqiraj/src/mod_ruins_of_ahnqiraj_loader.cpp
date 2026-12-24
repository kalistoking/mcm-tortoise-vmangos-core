// SPDX-License-Identifier: GPL-2.0-or-later
// Ruins Of Ahnqiraj's scripts, registered from the module: the module
// holds the whole of the map's C++. The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_ruins_of_ahnqiraj
{
    void AddSC_boss_kurinnaxx();
    void AddSC_boss_moam();
    void AddSC_ruins_of_ahnqiraj_trash();
    void AddSC_ruins_of_ahnqiraj_guardian_tornado();
    void AddSC_boss_ayamiss();
    void AddSC_boss_buru();
    void AddSC_boss_ossirian();
    void AddSC_ruins_of_ahnqiraj();
    void AddSC_instance_ruins_of_ahnqiraj();
}

namespace
{
// Shadow Storm only hits those who stand away from the caster.
class RuinsOfAhnqirajShadowStorm : public WorldScript
{
public:
    RuinsOfAhnqirajShadowStorm() : WorldScript("mod-ruins-of-ahnqiraj_RuinsOfAhnqirajShadowStorm") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_SPELL_TARGET_MIN_DISTANCE || args->size < sizeof(McmHookSpellTargetMinDistance))
            return false;
        auto* h = static_cast<McmHookSpellTargetMinDistance*>(const_cast<McmHookArgs*>(args));
        switch (h->spell_id)
        {
            case 14297:
            case 26546:
            case 26555:
                h->min_distance = 25.0f;
                break;
        }
        return true;
    }
};
}

namespace mod_ruins_of_ahnqiraj
{
    void AddSC_spell_effects();
void AddSC_mod_ruins_of_ahnqiraj_periodic_auras();
}

void Addmod_ruins_of_ahnqirajScripts()
{
    // conf/mod-ruins-of-ahnqiraj.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-ruins-of-ahnqiraj.Enable", true))
    {
        sLog.outString("[mod-ruins-of-ahnqiraj] disabled by mod-ruins-of-ahnqiraj.Enable -- no script registered");
        return;
    }
    mod_ruins_of_ahnqiraj::AddSC_spell_effects();
    mod_ruins_of_ahnqiraj::AddSC_mod_ruins_of_ahnqiraj_periodic_auras();
    if (ModuleCppEnabled("mod-ruins-of-ahnqiraj"))
    {
        mod_ruins_of_ahnqiraj::AddSC_boss_kurinnaxx();
        mod_ruins_of_ahnqiraj::AddSC_boss_moam();
        mod_ruins_of_ahnqiraj::AddSC_ruins_of_ahnqiraj_trash();
        mod_ruins_of_ahnqiraj::AddSC_ruins_of_ahnqiraj_guardian_tornado();
        mod_ruins_of_ahnqiraj::AddSC_boss_ayamiss();
        mod_ruins_of_ahnqiraj::AddSC_boss_buru();
        mod_ruins_of_ahnqiraj::AddSC_boss_ossirian();
    }
    mod_ruins_of_ahnqiraj::AddSC_ruins_of_ahnqiraj();
    if (ModuleCppEnabled("mod-ruins-of-ahnqiraj"))
    {
        mod_ruins_of_ahnqiraj::AddSC_instance_ruins_of_ahnqiraj();
    }
    // the rows cast the spell too, so this does not follow the C++ switch
    McmWantHook(MCM_HOOK_SPELL_TARGET_MIN_DISTANCE);
    new RuinsOfAhnqirajShadowStorm();
    sLog.outString("[mod-ruins-of-ahnqiraj] Ruins Of Ahnqiraj's scripts registered from the module");
}
