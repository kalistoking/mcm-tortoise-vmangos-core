// SPDX-License-Identifier: GPL-2.0-or-later
// the Dragons of Nightmare's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_event_dragons_of_nightmare
{
    void AddSC_dragons_of_nightmare();
    void AddDragonsOfNightmareScheduler();
}

namespace
{
class DragonsOfNightmareSeams : public WorldScript
{
public:
    DragonsOfNightmareSeams() : WorldScript("mod-event-dragons-of-nightmare_DragonsOfNightmareSeams") {}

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

// Lethon's Shadow Bolt Whirl: each of the eight spells covers its own sector around the dragon.
class ShadowBoltWhirl : public WorldScript
{
public:
    ShadowBoltWhirl() : WorldScript("mod-event-dragons-of-nightmare_ShadowBoltWhirl") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_SPELL_CONE_ARC || args->size < sizeof(McmHookSpellConeArc))
            return false;
        auto* h = static_cast<McmHookSpellConeArc*>(const_cast<McmHookArgs*>(args));
        float step;
        switch (h->spell_id)
        {
            case 24820: step = 0.0f; break;
            case 24821: step = 1.0f; break;
            case 24822: step = 2.0f; break;
            case 24823: step = 3.0f; break;
            case 24835: step = -4.0f; break;
            case 24836: step = -3.0f; break;
            case 24837: step = -2.0f; break;
            case 24838: step = -1.0f; break;
            default:
                return false;
        }
        h->use_arc = 1;
        h->angle = step * M_PI_F / 4.0f;
        h->arc = 2.0f * M_PI_F / 3.0f;
        return true;
    }
};
}

namespace mod_event_dragons_of_nightmare
{
void AddSC_mod_event_dragons_of_nightmare_dummy_auras();
    void AddSC_spell_effects();
}

namespace
{
class DreamFogKnockBack : public WorldScript
{
public:
    DreamFogKnockBack() : WorldScript("mod-event-dragons-of-nightmare_DreamFogKnockBack") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_KNOCK_BACK || args->size < sizeof(McmHookKnockBack))
            return false;
        auto* h = static_cast<McmHookKnockBack*>(const_cast<McmHookArgs*>(args));
        // Dream Fog's sleep would pin the target: it goes first, so the knock back launches them
        static_cast<Unit*>(h->target)->RemoveAurasDueToSpell(24778);
        return true;
    }
};
}

namespace mod_event_dragons_of_nightmare
{
void AddSC_mod_event_dragons_of_nightmare_periodic_auras();
}

void Addmod_event_dragons_of_nightmareScripts()
{
    // conf/mod-event-dragons-of-nightmare.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-event-dragons-of-nightmare.Enable", true))
    {
        sLog.outString("[mod-event-dragons-of-nightmare] disabled by mod-event-dragons-of-nightmare.Enable -- no script registered");
        return;
    }
    mod_event_dragons_of_nightmare::AddSC_spell_effects();
    // the core has no copy of this case, so it does not follow the C++ switch
    McmWantHook(MCM_HOOK_KNOCK_BACK);
    new DreamFogKnockBack();
    mod_event_dragons_of_nightmare::AddSC_mod_event_dragons_of_nightmare_periodic_auras();
    mod_event_dragons_of_nightmare::AddSC_mod_event_dragons_of_nightmare_dummy_auras();
    mod_event_dragons_of_nightmare::AddSC_dragons_of_nightmare();
    // The scheduler has no rows form, so it runs with the C++ switch off too.
    mod_event_dragons_of_nightmare::AddDragonsOfNightmareScheduler();
    // the rows cast the spell too, so this does not follow the C++ switch
    McmWantHook(MCM_HOOK_DOT_FULL_RESIST);
    new DragonsOfNightmareSeams();
    McmWantHook(MCM_HOOK_SPELL_CONE_ARC);
    new ShadowBoltWhirl();
    sLog.outString("[mod-event-dragons-of-nightmare] the Dragons of Nightmare's scripts registered from the module");
}
