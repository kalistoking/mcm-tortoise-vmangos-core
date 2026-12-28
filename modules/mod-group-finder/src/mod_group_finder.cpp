// SPDX-License-Identifier: GPL-2.0-or-later
// The group finder of Tortoise WoW: the client's Turtle_GroupUI talks to the server in TW_LFG addon messages. LFTMgr.h,
// LFTMgr.cpp, LFTQeueue.cpp and LFTUserGroups.cpp are the Tortoise core's src/game/LFT; this file is what that core did
// around them: the addon messages, the update of every world tick and the logout.
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Config/Config.h"
#include "ObjectAccessor.h"
#include "Mcm/McmExtensions.h"
#include "Mcm/McmHooks.h"
#include "LFTCompat.h"
#include "LFTMgr.h"

#include <cstring>
#include <mutex>
#include <vector>

namespace mod_group_finder
{
    struct Request
    {
        ObjectGuid player;
        uint32 type;
        std::string message;
    };

    // Addon messages are handled off the world thread, the finder forms groups and writes to every player: the messages
    // wait for the next world tick.
    std::mutex g_lock;
    std::vector<Request> g_requests;

    void OnAddonMessage(McmHookAddonMessage* hook)
    {
        static char const PREFIX[] = "TW_LFG\t";
        static char const ROLECHECK[] = "C2C_ROLECHECK_RESPONSE";
        Player* player = static_cast<Player*>(hook->player);

        if (strncmp(hook->message, PREFIX, sizeof(PREFIX) - 1) == 0)
        {
            // what LFTManager::HandleAddonMessage returns, known before it runs
            char const* const command = hook->message + sizeof(PREFIX) - 1;
            size_t const length = strcspn(command, ";");
            bool const toTheGroup = length == sizeof(ROLECHECK) - 1 && strncmp(command, ROLECHECK, length) == 0;
            hook->handled = !length || (!toTheGroup && hook->type == CHAT_MSG_GUILD);
            if (length && (toTheGroup || hook->type == CHAT_MSG_GUILD))
            {
                std::lock_guard<std::mutex> guard(g_lock);
                g_requests.push_back({ player->GetObjectGuid(), hook->type, hook->message });
            }
            if (hook->handled)
                return;
        }

        // a hardcore character does not take part in the player-to-player LFT addon (TW_ is the server's own)
        if (strncmp(hook->message, "TW_", 3) != 0 && strstr(hook->message, "LFT") && mod_hardcore::IsHardcore(player))
            hook->handled = 1;
    }

    ApiTable const API =
    {
        [](Player* player, std::vector<std::string> const& instances, uint8 roleMask) { return sLFTMgr.QueuePlayer(player, instances, roleMask); },
        [](ObjectGuid const& guid) { return sLFTMgr.LeaveQueue(guid); },
        [](ObjectGuid const& guid) { return sLFTMgr.IsQueued(guid); },
        [](ObjectGuid const& guid) { return sLFTMgr.IsInOffer(guid); },
        [](ObjectGuid const& guid) { return sLFTMgr.AcceptOffer(guid); },
        []() { return sLFTMgr.GetQueuedPlayers(); },
    };

    class GroupFinderWorld : public WorldScript
    {
    public:
        GroupFinderWorld() : WorldScript("mod-group-finder_world", { WORLDHOOK_ON_UPDATE }) {}

        void OnUpdate(uint32 diff) override
        {
            std::vector<Request> requests;
            {
                std::lock_guard<std::mutex> guard(g_lock);
                requests.swap(g_requests);
            }
            for (Request const& request : requests)
                if (Player* player = ObjectAccessor::FindPlayer(request.player))
                    sLFTMgr.HandleAddonMessage(player, request.type, request.message);

            sLFTMgr.Update(diff);
        }

        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            if (id == MCM_HOOK_ADDON_MESSAGE && args && args->size >= sizeof(McmHookAddonMessage))
                OnAddonMessage(static_cast<McmHookAddonMessage*>(const_cast<McmHookArgs*>(args)));
            else if (id == MOD_GROUP_FINDER_API_HOOK && args && args->size >= sizeof(ApiQuery))
                static_cast<ApiQuery*>(const_cast<McmHookArgs*>(args))->table = &API;
            return false;
        }
    };

    class GroupFinderPlayer : public PlayerScript
    {
    public:
        GroupFinderPlayer() : PlayerScript("mod-group-finder_player", { PLAYERHOOK_ON_LOGOUT }) {}

        void OnLogout(Player* player) override
        {
            sLFTMgr.OnPlayerLogout(player->GetObjectGuid());
        }
    };
}

void Addmod_group_finderScripts()
{
    if (!sConfig.GetBoolDefault("mod-group-finder.Enable", true))
    {
        sLog.outString("[mod-group-finder] disabled by mod-group-finder.Enable -- the group finder window gets no answer");
        return;
    }
    McmWantHook(MCM_HOOK_ADDON_MESSAGE);
    new mod_group_finder::GroupFinderWorld();
    new mod_group_finder::GroupFinderPlayer();
    sLog.outString("[mod-group-finder] group finder registered");
}
