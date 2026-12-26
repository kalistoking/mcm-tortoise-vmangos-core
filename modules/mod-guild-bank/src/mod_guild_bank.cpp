// SPDX-License-Identifier: GPL-2.0-or-later
// The guild bank of Tortoise WoW: the client's Turtle_GuildBankUI talks to the server in TW_GUILDBANK addon messages while a
// vault keeper is selected. GuildBank.cpp is the bank itself; this file is what the Tortoise core did around it: a bank and an
// inferno bank per guild, the addon messages, the save every minute and at shutdown, guild disband and rank removal.
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Mcm/McmExtensions.h"
#include "Mcm/McmHooks.h"
#include "Chat.h"
#include "Config/Config.h"
#include "Guild.h"
#include "GuildMgr.h"
#include "ObjectAccessor.h"
#include "GuildBank.h"
#include "../../mod-hardcore/src/mod_hardcore_api.h"

#include <cstring>
#include <memory>
#include <mutex>
#include <unordered_map>

namespace
{
    struct Banks
    {
        std::unique_ptr<GuildBank> normal;
        std::unique_ptr<GuildBank> inferno;     // of the characters that are hardcore for good
    };

    std::unordered_map<uint32, Banks> g_banks;  // guild id -> its banks, loaded at first use
    std::mutex g_lock;                          // chat is handled off the world thread too
    uint32 g_saveTimer = 0;

    uint32 const SAVE_INTERVAL = 60 * IN_MILLISECONDS;

    Banks& BanksOf(Guild* guild)
    {
        Banks& banks = g_banks[guild->GetId()];
        if (!banks.normal)
        {
            banks.normal = std::make_unique<GuildBank>(false);
            banks.normal->SetGuild(guild);
            banks.inferno = std::make_unique<GuildBank>(true);
            banks.inferno->SetGuild(guild);
        }
        return banks;
    }

    void SaveAll()
    {
        std::lock_guard<std::mutex> guard(g_lock);
        for (auto& entry : g_banks)
        {
            entry.second.normal->SaveToDB();
            entry.second.inferno->SaveToDB();
        }
    }

    void Send(Player* player, std::string const& message)
    {
        WorldPacket data;
        std::string text = "TW_GUILDBANK\t" + message;
        ChatHandler::BuildChatPacket(data, CHAT_MSG_GUILD, text.c_str(), LANG_ADDON, player->GetChatTag(), player->GetObjectGuid(), player->GetName());
        player->GetSession()->SendPacket(&data);
    }

    class GuildBankPlayer : public PlayerScript
    {
    public:
        GuildBankPlayer() : PlayerScript("mod-guild-bank_player", { PLAYERHOOK_ON_ADDON_MESSAGE }) {}

        bool OnAddonMessage(Player* player, std::string const& msg) override
        {
            if (!player || !player->GetSession() || !strstr(msg.c_str(), "TW_GUILDBANK"))
                return false;
            if (!sConfig.GetBoolDefault("mod-guild-bank.Enable", true))
                return false;

            bool const inferno = mod_hardcore::IsInferno(player);
            if (mod_hardcore::IsHardcore(player) && !inferno)
            {
                Send(player, "Access:Error:HC");
                return true;
            }

            Guild* guild = player->GetGuildId() ? sGuildMgr.GetGuildById(player->GetGuildId()) : nullptr;
            if (!guild)
            {
                Send(player, "Player:Unguilded");
                return true;
            }

            std::lock_guard<std::mutex> guard(g_lock);
            Banks& banks = BanksOf(guild);
            (inferno ? banks.inferno : banks.normal)->HandleAddonMessages(msg, player);
            return true;
        }
    };

    class GuildBankWorld : public WorldScript
    {
    public:
        GuildBankWorld() : WorldScript("mod-guild-bank_world") {}

        void OnUpdate(uint32 diff) override
        {
            g_saveTimer += diff;
            if (g_saveTimer < SAVE_INTERVAL)
                return;
            g_saveTimer = 0;
            SaveAll();
        }

        void OnShutdown() override
        {
            SaveAll();
        }

        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            if (id != MCM_HOOK_GUILD_DEL_RANK || !args || args->size < sizeof(McmHookGuildDelRank))
                return false;
            McmHookGuildDelRank const* h = static_cast<McmHookGuildDelRank const*>(args);
            Guild* guild = static_cast<Guild*>(h->guild);
            // only the guild master removes ranks: the tab updates go out in the master's name
            Player* master = ObjectAccessor::FindPlayer(guild->GetLeaderGuid());
            std::lock_guard<std::mutex> guard(g_lock);
            Banks& banks = BanksOf(guild);
            banks.normal->UpdateMinranks(h->rank, master);
            banks.inferno->UpdateMinranks(h->rank, master);
            return false;
        }
    };

    class GuildBankGuild : public GuildScript
    {
    public:
        GuildBankGuild() : GuildScript("mod-guild-bank_guild") {}

        void OnDisband(Guild* guild) override
        {
            std::lock_guard<std::mutex> guard(g_lock);
            Banks& banks = BanksOf(guild);
            banks.normal->DeleteFromDB();
            banks.inferno->DeleteFromDB();
            g_banks.erase(guild->GetId());
        }
    };
}

void Addmod_guild_bankScripts()
{
    new GuildBankPlayer();
    new GuildBankWorld();
    new GuildBankGuild();
    McmWantHook(MCM_HOOK_GUILD_DEL_RANK);
}
