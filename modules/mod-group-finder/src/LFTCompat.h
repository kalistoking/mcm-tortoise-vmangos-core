// SPDX-License-Identifier: GPL-2.0-or-later
// What the group finder asks of the Tortoise core and this core answers another way.
#pragma once

#include "Common.h"
#include "Chat.h"
#include "Player.h"
#include "ScriptMgr.h"
#include "ScriptObjects.h"
#include "WorldPacket.h"
#include "WorldSession.h"
#include "../../mod-hardcore/src/mod_hardcore_api.h"

#include <cstdlib>
#include <string>

namespace mod_group_finder
{
    // ScriptMgr::IsBotManaged / GetBotRoles
    inline bool IsBotManaged(Player* player)
    {
        bool managed = false;
        if (player)
            ScriptRegistry<PlayerScript>::ForEachEnabledHookWithReturn(PLAYERHOOK_IS_MANAGED_BOT, [&](PlayerScript* script)
            {
                managed = script->IsManagedBot(player);
                return managed;
            });
        return managed;
    }

    inline uint8 GetBotRoles(Player* player)
    {
        uint8 roles = 0;
        if (player)
            ScriptRegistry<PlayerScript>::ForEachEnabledHookWithReturn(PLAYERHOOK_GET_BOT_ROLES, [&](PlayerScript* script)
            {
                roles = script->GetBotRoles(player);
                return roles != 0;
            });
        return roles;
    }

    // Player::SendAddonMessage
    inline void SendAddonMessage(Player* player, char const* prefix, std::string const& message)
    {
        WorldPacket data;
        std::string const text = std::string(prefix) + "\t" + message;
        ChatHandler::BuildChatPacket(data, CHAT_MSG_GUILD, text.c_str(), LANG_ADDON, player->GetChatTag(), player->GetObjectGuid(), player->GetName());
        player->GetSession()->SendPacket(&data);
    }

    // Player::HandleHardcoreInteraction(target, true) == Allowed
    inline bool HardcoreAllows(Player const* player, Player const* target)
    {
        bool const hardcore = mod_hardcore::IsHardcore(player);
        if (hardcore != mod_hardcore::IsHardcore(target))
            return false;
        return !hardcore || std::abs(int32(player->GetLevel()) - int32(target->GetLevel())) <= 5;
    }
}
