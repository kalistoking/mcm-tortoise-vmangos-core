// SPDX-License-Identifier: GPL-2.0-or-later
// The dungeon queue of mod-group-finder for other modules. Header-only, reached through the module's WorldScript (a
// private hook id answered with a table of functions), so a module that includes it links nothing of mod-group-finder.
// Without mod-group-finder (not built, unloaded or Enable = 0) Api() is null. World thread only.
#pragma once

#include "Common.h"
#include "ObjectGuid.h"
#include "ScriptMgr.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

#include <ctime>
#include <string>
#include <vector>

class Player;

namespace mod_group_finder
{
    struct QueuedInfo
    {
        ObjectGuid guid;
        std::string name;
        std::string className;
        uint32 level = 0;
        uint32 team = 0;
        bool isHardcore = false;
        std::vector<std::string> instances;
        uint8 roleMask = 0;
        uint8 assignedRole = 0;
        time_t joinTime = 0;
    };

    // A hook id above MCM_HOOK_WANT_LIMIT: never fired by the core, only by this header.
    constexpr uint32 MOD_GROUP_FINDER_API_HOOK = 0x47460001;

    struct ApiTable
    {
        bool (*queuePlayer)(Player* player, std::vector<std::string> const& instances, uint8 roleMask);
        bool (*leaveQueue)(ObjectGuid const& guid);
        bool (*isQueued)(ObjectGuid const& guid);
        bool (*isInOffer)(ObjectGuid const& guid);
        bool (*acceptOffer)(ObjectGuid const& guid);
        std::vector<QueuedInfo> (*getQueuedPlayers)();
    };

    struct ApiQuery : McmHookArgs
    {
        ApiTable const* table;      // out
    };

    // Asked every time, never kept: the module can be unloaded and loaded again while the server runs.
    inline ApiTable const* Api()
    {
        ApiQuery query;
        query.size = sizeof(query);
        query.id = MOD_GROUP_FINDER_API_HOOK;
        query.table = nullptr;
        ScriptRegistry<WorldScript>::ForEach([&](WorldScript* script)
        {
            if (!query.table)
                script->OnMcmHook(query.id, &query);
        });
        return query.table;
    }
}
