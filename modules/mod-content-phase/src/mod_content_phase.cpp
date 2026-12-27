// SPDX-License-Identifier: GPL-2.0-or-later
// The content phase of TortoiseWoW (Progression.ContentPhase) closes what a later phase opens: entrances
// (tw_x_areatrigger_teleport.required_phase, MCM_HOOK_AREATRIGGER_TELEPORT) and game events
// (tw_x_game_event.required_phase, disabled before the event system starts).
#include "scriptPCH.h"
#include "Config/Config.h"
#include "GameEventMgr.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"
#include <memory>
#include <unordered_map>

namespace mod_content_phase
{
    // mangos_string: "... available in phase %u"
    int32 const LANG_INSTANCE_AVAILABLE_IN_PHASE = 60;

    // area trigger id -> required phase, filled once at startup
    std::unordered_map<uint32, uint32> g_entrancePhase;

    // The tables exist only in a world converted from the Tortoise source, and the core asserts on a query of a missing table.
    bool HasTable(char const* name)
    {
        std::unique_ptr<QueryResult> table(WorldDatabase.PQuery("SHOW TABLES LIKE '%s'", name));
        if (table)
            return true;
        sLog.outString("[mod-content-phase] no table %s: its content has no phase", name);
        return false;
    }

    void LoadEntrances()
    {
        g_entrancePhase.clear();
        if (!HasTable("tw_x_areatrigger_teleport"))
            return;
        // the row of the content patch, the way ObjectMgr picks the areatrigger_teleport row
        std::unique_ptr<QueryResult> result(WorldDatabase.PQuery(
            "SELECT `id`, `required_phase` FROM `tw_x_areatrigger_teleport` t1 "
            "WHERE `patch`=(SELECT max(`patch`) FROM `tw_x_areatrigger_teleport` t2 WHERE t1.`id`=t2.`id` && `patch` <= %u) "
            "&& `required_phase` > 0", uint32(sWorld.GetContentPatch())));
        if (result)
        {
            do
            {
                Field* fields = result->Fetch();
                g_entrancePhase[fields[0].GetUInt32()] = fields[1].GetUInt32();
            } while (result->NextRow());
        }
        sLog.outString("[mod-content-phase] %u entrances have a content phase, the world is in phase %u", uint32(g_entrancePhase.size()), sWorld.GetContentPhase());
    }

    void DisableEvents()
    {
        if (!HasTable("tw_x_game_event"))
            return;
        std::unique_ptr<QueryResult> result(WorldDatabase.PQuery(
            "SELECT `entry` FROM `tw_x_game_event` WHERE `required_phase` > %u", sWorld.GetContentPhase()));
        uint32 count = 0;
        if (result)
        {
            do
            {
                uint16 const eventId = result->Fetch()[0].GetUInt16();
                if (!sGameEventMgr.IsValidEvent(eventId))
                    continue;
                // in memory only: the database keeps its own value for a world of a later phase
                sGameEventMgr.EnableEvent(eventId, false, false);
                ++count;
            } while (result->NextRow());
        }
        sLog.outString("[mod-content-phase] %u game events wait for a later content phase", count);
    }

    class ContentPhaseWorld : public WorldScript
    {
    public:
        ContentPhaseWorld() : WorldScript("mod-content-phase_world") {}

        // after the game events are read and before GameEventMgr::Initialize starts them
        void OnLoadCustomDatabaseTable() override
        {
            LoadEntrances();
            DisableEvents();
        }

        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            if (id != MCM_HOOK_AREATRIGGER_TELEPORT || !args || args->size < sizeof(McmHookAreaTriggerTeleport))
                return false;
            auto* h = static_cast<McmHookAreaTriggerTeleport*>(const_cast<McmHookArgs*>(args));
            auto const itr = g_entrancePhase.find(h->trigger);
            if (itr == g_entrancePhase.end() || itr->second <= sWorld.GetContentPhase())
                return false;

            // players count the phases from 1
            WorldSession* session = static_cast<Player*>(h->player)->GetSession();
            session->SendAreaTriggerMessage(session->GetMangosString(LANG_INSTANCE_AVAILABLE_IN_PHASE), itr->second + 1);
            h->refuse = 1;
            return true;
        }
    };
}

void Addmod_content_phaseScripts()
{
    if (!sConfig.GetBoolDefault("mod-content-phase.Enable", true))
    {
        sLog.outString("[mod-content-phase] disabled by mod-content-phase.Enable");
        return;
    }
    McmWantHook(MCM_HOOK_AREATRIGGER_TELEPORT);
    new mod_content_phase::ContentPhaseWorld();
}
