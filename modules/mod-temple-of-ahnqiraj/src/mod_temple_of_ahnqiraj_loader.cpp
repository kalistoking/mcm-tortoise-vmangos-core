// SPDX-License-Identifier: GPL-2.0-or-later
// Temple Of Ahnqiraj's scripts, registered from the module.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_temple_of_ahnqiraj
{
    void AddSC_temple_of_ahnqiraj_hatchling();
    void AddSC_temple_of_ahnqiraj_huhuran();
    void AddSC_temple_of_ahnqiraj_mindslayer();
    void AddSC_temple_of_ahnqiraj_ouro_mounds();
    void AddSC_temple_of_ahnqiraj_viscidus_globs();
    void AddSC_boss_ouro();
    void AddSC_boss_cthun();
    void AddSC_boss_viscidus();
    void AddSC_boss_fankriss();
    void AddSC_boss_huhuran();
    void AddSC_bug_trio();
    void AddSC_boss_sartura();
    void AddSC_boss_skeram();
    void AddSC_boss_twinemperors();
    void AddSC_mob_anubisath_sentinel();
    void AddSC_instance_temple_of_ahnqiraj();
    void AddSC_viscidus_freeze_aura();
}

namespace
{
// Periodic damage that rolls its resists like a direct spell (video and log proof), not at a tenth of the chance.
class TempleOfAhnqirajResists : public WorldScript
{
public:
    TempleOfAhnqirajResists() : WorldScript("mod-temple-of-ahnqiraj_TempleOfAhnqirajResists") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_DOT_FULL_RESIST || args->size < sizeof(McmHookDotFullResist))
            return false;
        auto* h = static_cast<McmHookDotFullResist*>(const_cast<McmHookArgs*>(args));
        switch (h->spell_id)
        {
            case 25812:     // Lord Kri's Toxic Volley
                h->full_resist = 1;
                break;
        }
        return true;
    }
};

// Shadow Storm only hits those who stand away from the caster.
class TempleOfAhnqirajShadowStorm : public WorldScript
{
public:
    TempleOfAhnqirajShadowStorm() : WorldScript("mod-temple-of-ahnqiraj_TempleOfAhnqirajShadowStorm") {}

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

namespace mod_temple_of_ahnqiraj
{
    void AddSC_spell_effects();
void AddSC_mod_temple_of_ahnqiraj_dummy_auras();
}

namespace mod_temple_of_ahnqiraj
{
void AddSC_mod_temple_of_ahnqiraj_periodic_auras();
}

namespace mod_temple_of_ahnqiraj
{
void AddSC_mod_temple_of_ahnqiraj_apply_auras();
}

void Addmod_temple_of_ahnqirajScripts()
{
    // conf/mod-temple-of-ahnqiraj.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-temple-of-ahnqiraj.Enable", true))
    {
        sLog.outString("[mod-temple-of-ahnqiraj] disabled by mod-temple-of-ahnqiraj.Enable -- no script registered");
        return;
    }
    mod_temple_of_ahnqiraj::AddSC_spell_effects();
    mod_temple_of_ahnqiraj::AddSC_mod_temple_of_ahnqiraj_apply_auras();
    mod_temple_of_ahnqiraj::AddSC_mod_temple_of_ahnqiraj_periodic_auras();
    mod_temple_of_ahnqiraj::AddSC_mod_temple_of_ahnqiraj_dummy_auras();
    mod_temple_of_ahnqiraj::AddSC_temple_of_ahnqiraj_ouro_mounds();
    mod_temple_of_ahnqiraj::AddSC_viscidus_freeze_aura();
    if (ModuleCppEnabled("mod-temple-of-ahnqiraj"))
    {
        mod_temple_of_ahnqiraj::AddSC_temple_of_ahnqiraj_hatchling();
        mod_temple_of_ahnqiraj::AddSC_temple_of_ahnqiraj_huhuran();
        mod_temple_of_ahnqiraj::AddSC_temple_of_ahnqiraj_mindslayer();
        mod_temple_of_ahnqiraj::AddSC_temple_of_ahnqiraj_viscidus_globs();
        mod_temple_of_ahnqiraj::AddSC_boss_ouro();
        mod_temple_of_ahnqiraj::AddSC_boss_cthun();
        mod_temple_of_ahnqiraj::AddSC_boss_viscidus();
        mod_temple_of_ahnqiraj::AddSC_boss_fankriss();
        mod_temple_of_ahnqiraj::AddSC_boss_huhuran();
        mod_temple_of_ahnqiraj::AddSC_bug_trio();
        mod_temple_of_ahnqiraj::AddSC_boss_sartura();
        mod_temple_of_ahnqiraj::AddSC_boss_skeram();
        mod_temple_of_ahnqiraj::AddSC_boss_twinemperors();
        mod_temple_of_ahnqiraj::AddSC_mob_anubisath_sentinel();
        mod_temple_of_ahnqiraj::AddSC_instance_temple_of_ahnqiraj();
    }
    // the rows cast these spells too, so this does not follow the C++ switch
    McmWantHook(MCM_HOOK_DOT_FULL_RESIST);
    new TempleOfAhnqirajResists();
    McmWantHook(MCM_HOOK_SPELL_TARGET_MIN_DISTANCE);
    new TempleOfAhnqirajShadowStorm();
    sLog.outString("[mod-temple-of-ahnqiraj] Temple Of Ahnqiraj's scripts registered from the module");
}
