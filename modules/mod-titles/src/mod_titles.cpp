// SPDX-License-Identifier: GPL-2.0-or-later
// The title system of TortoiseWoW as a module: the table `character_titles`, the title addon (TW_TITLES), the city
// protector titles and the titles a character earns (Tortoise Player::HasEarnedTitle, AwardTitle, SendEarnedTitles,
// ChangeTitle). The core has no titles; what a character shows is byte 2 of PLAYER_BYTES_3.
// Tortoise checks the earned titles at login and at the events that change them; this module checks them at login and
// every few seconds of play, so no event is missed.
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Chat.h"
#include "Config/Config.h"
#include "ReputationMgr.h"
#include "HonorMgr.h"
#include "Mcm/McmStore.h"
#include "mod_titles_api.h"
#include "../../mod-challenge-modes/src/mod_challenge_modes_api.h"
#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <set>

namespace mod_titles
{
    constexpr uint32 CHECK_INTERVAL = 10 * IN_MILLISECONDS;
    constexpr uint32 LOREKEEPER_QUESTS = 1700;
    constexpr uint32 SEEKER_QUESTS = 2800;
    constexpr int32 BROADCAST_SEEKER_OF_KNOWLEDGE = 50305;
    constexpr uint32 CAT_PETS[] = { 10673, 10674, 10675, 10676, 10677, 10678, 10679, 15648, 49513, 30152, 49503 };
    constexpr uint32 FROG_PETS[] = { 10701, 10703, 10702, 10704, 23811, 57200, 57201, 57202, 57203, 57204, 57205, 57207, 57208 };

    struct TitleState
    {
        bool loaded = false;
        std::set<uint8> titles;
        uint8 active = 0;
        uint32 timer = CHECK_INTERVAL;
    };

    TitleState& State(Player* player)
    {
        TitleState& state = McmObjectData<TitleState>(player, "mod-titles.state");
        if (!state.loaded)
        {
            state.loaded = true;
            std::unique_ptr<QueryResult> result(CharacterDatabase.PQuery("SELECT `title`, `active` FROM `character_titles` WHERE `guid` = %u", player->GetGUIDLow()));
            if (result)
            {
                do
                {
                    Field* fields = result->Fetch();
                    uint8 const title = fields[0].GetUInt8();
                    state.titles.insert(title);
                    if (fields[1].GetUInt8())
                        state.active = title;
                } while (result->NextRow());
            }
        }
        return state;
    }

    bool HasTitle(Player* player, uint8 title)
    {
        return title == TITLE_NONE || State(player).titles.count(title) > 0;
    }

    // Tortoise Player::SendAddonMessage
    void SendAddonMessage(Player* player, std::string const& prefix, std::string const& message)
    {
        if (!player->GetSession())
            return;
        WorldPacket data;
        std::string const text = prefix + "\t" + message;
        ChatHandler::BuildChatPacket(data, CHAT_MSG_GUILD, text.c_str(), LANG_ADDON, player->GetChatTag(), player->GetObjectGuid(), player->GetName());
        player->GetSession()->SendPacket(&data);
    }

    void SendEarnedTitles(Player* player)
    {
        TitleState& state = State(player);
        std::string text = "TW_AVAILABLE_TITLES:0:";
        text += player->GetByteValue(PLAYER_BYTES_3, 2) == 0 ? "1;" : "0;";
        for (uint8 title : state.titles)
            text += std::to_string(title) + ":" + std::to_string(state.active == title ? 1 : 0) + ";";
        text.pop_back();
        SendAddonMessage(player, "TWT_TITLES", text);
    }

    void ChangeTitle(Player* player, uint8 title)
    {
        TitleState& state = State(player);
        if (!HasTitle(player, title))
            ChatHandler(player).PSendSysMessage("You have not earned that title.");
        else
        {
            player->SetByteValue(PLAYER_BYTES_3, 2, title);
            state.active = title;
            CharacterDatabase.PExecute("UPDATE `character_titles` SET `active` = 0 WHERE `guid` = %u", player->GetGUIDLow());
            CharacterDatabase.PExecute("UPDATE `character_titles` SET `active` = 1 WHERE `guid` = %u AND `title` = %u", player->GetGUIDLow(), uint32(title));
        }
        SendEarnedTitles(player);
    }

    void RemoveTitle(Player* player, uint8 title)
    {
        TitleState& state = State(player);
        if (!state.titles.erase(title))
            return;
        CharacterDatabase.PExecute("DELETE FROM `character_titles` WHERE `guid` = %u AND `title` = %u", player->GetGUIDLow(), uint32(title));
        ChangeTitle(player, TITLE_NONE);
    }

    void AwardTitle(Player* player, uint8 title)
    {
        if (HasTitle(player, title))
            return;

        TitleState& state = State(player);
        CharacterDatabase.PExecute("INSERT INTO `character_titles` (`guid`, `title`) VALUES (%u, %u)", player->GetGUIDLow(), uint32(title));
        SendAddonMessage(player, "TWT_TITLES", "newTitle:" + std::to_string(title));
        state.titles.insert(title);

        // the only title the player has: it is enabled
        if (state.titles.size() == 1)
        {
            ChangeTitle(player, title);
            return;
        }
        SendEarnedTitles(player);
    }

    template <size_t N>
    bool KnowsAll(Player const* player, uint32 const (&spells)[N])
    {
        for (uint32 spell : spells)
            if (!player->HasSpell(spell))
                return false;
        return true;
    }

    uint32 RewardedQuests(Player* player)
    {
        uint32 count = 0;
        for (auto const& itr : player->GetQuestStatusMap())
            if (itr.second.uState != QUEST_DELETED && itr.second.m_rewarded)
                ++count;
        return count;
    }

    // Tortoise Player::HasEarnedTitle. Cartographer comes from mod-cartographer, Hero of Azeroth from mod-challenge-modes.
    void CheckEarnedTitles(Player* player)
    {
        TitleState& state = State(player);
        auto check = [&](uint8 title, auto&& earned)
        {
            if (!state.titles.count(title) && earned())
                AwardTitle(player, title);
        };
        bool const maxLevel = player->GetLevel() >= PLAYER_MAX_LEVEL;
        auto atMaxLevelWith = [&](Challenges challenge) { return maxLevel && HasChallenge(player, challenge); };

        check(TITLE_SULFURON_CHAMPION, [&] { return player->HasItemCount(17182, 1, true); });
        check(TITLE_SCARAB_LORD, [&] { return player->HasSpell(26656); });
        check(TITLE_STILL_ALIVE, [&] { return !maxLevel && mod_hardcore::GetStatus(player) == mod_hardcore::HARDCORE_STATUS_ALIVE; });
        check(TITLE_IMMORTAL, [&] { return mod_hardcore::GetStatus(player) == mod_hardcore::HARDCORE_STATUS_IMMORTAL; });
        check(TITLE_STORMWIELDER, [&] { return player->HasItemCount(19019, 1, true); });
        check(TITLE_GUARDIAN_OF_TIRISFAL, [&]
        {
            return player->HasItemCount(22589, 1, true) || player->HasItemCount(22630, 1, true) ||
                   player->HasItemCount(22631, 1, true) || player->HasItemCount(22632, 1, true);
        });
        if (!state.titles.count(TITLE_LOREKEEPER) || !state.titles.count(TITLE_SEEKER_OF_KNOWLEDGE))
        {
            uint32 const quests = RewardedQuests(player);
            check(TITLE_LOREKEEPER, [&] { return quests >= LOREKEEPER_QUESTS; });
            if (!state.titles.count(TITLE_SEEKER_OF_KNOWLEDGE) && quests >= SEEKER_QUESTS)
            {
                AwardTitle(player, TITLE_SEEKER_OF_KNOWLEDGE);
                sWorld.SendWorldText(BROADCAST_SEEKER_OF_KNOWLEDGE, player->GetName());
            }
        }
        check(TITLE_DIPLOMAT, [&]
        {
            // Timbermaw Hold, Cenarion Circle, Thorium Brotherhood
            return player->GetReputationRank(576) == REP_EXALTED && player->GetReputationRank(609) == REP_EXALTED &&
                   player->GetReputationRank(59) == REP_EXALTED;
        });
        check(TITLE_CRAZY_CAT_LADY, [&] { return KnowsAll(player, CAT_PETS); });
        check(TITLE_GRAND_FROGUS, [&] { return KnowsAll(player, FROG_PETS); });
        check(TITLE_BLOODTHIRSTY, [&] { return player->GetHonorMgr().GetStoredHK() >= 250000; });
        check(TITLE_THE_WANDERER, [&] { return atMaxLevelWith(CHALLENGE_VAGRANT_MODE); });
        check(TITLE_CRAFTMASTER, [&] { return atMaxLevelWith(CHALLENGE_CRAFTMASTER); });
        check(TITLE_BREWMASTER, [&] { return atMaxLevelWith(CHALLENGE_BREWMASTER); });
        check(TITLE_SWINE_SLAYER, [&] { return atMaxLevelWith(CHALLENGE_BOARING_MODE); });
    }

    class TitlesPlayer : public PlayerScript
    {
    public:
        TitlesPlayer() : PlayerScript("mod-titles_player", { PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEVEL_CHANGED, PLAYERHOOK_ON_UPDATE, PLAYERHOOK_ON_ADDON_MESSAGE, PLAYERHOOK_ON_DELETE, PLAYERHOOK_ON_LEARN_SPELL }) {}

        void OnLogin(Player* player) override
        {
            CheckEarnedTitles(player);

            // the weekly city protector title is the race of the character
            if (player->IsCityProtector())
                AwardTitle(player, player->GetRace());
            else
                RemoveTitle(player, player->GetRace());

            player->SetByteValue(PLAYER_BYTES_3, 2, State(player).active);
        }

        void OnLevelChanged(Player* player, uint8 /*oldLevel*/) override
        {
            CheckEarnedTitles(player);
        }

        // the last companion of a collection gives its title at once, as Tortoise's companion item does
        void OnLearnSpell(Player* player, uint32 spellId) override
        {
            if (std::find(std::begin(CAT_PETS), std::end(CAT_PETS), spellId) != std::end(CAT_PETS) ||
                std::find(std::begin(FROG_PETS), std::end(FROG_PETS), spellId) != std::end(FROG_PETS))
                CheckEarnedTitles(player);
        }

        void OnUpdate(Player* player, uint32 diff) override
        {
            TitleState& state = State(player);
            if (state.timer > diff)
            {
                state.timer -= diff;
                return;
            }
            state.timer = CHECK_INTERVAL;
            CheckEarnedTitles(player);
        }

        // the title addon asks for the list and picks the shown title
        bool OnAddonMessage(Player* from, std::string const& msg) override
        {
            if (!from || !from->GetSession() || !strstr(msg.c_str(), "TW_TITLES"))
                return false;

            if (char const* change = strstr(msg.c_str(), "ChangeTitle:"))
            {
                std::string digits;
                for (char const* p = change + 12; *p && isdigit(uint8(*p)); ++p)
                    digits += *p;
                if (digits.empty() || digits.length() > 3)
                    return true;
                ChangeTitle(from, uint8(std::min(255, atoi(digits.c_str()))));
                return true;
            }
            if (strstr(msg.c_str(), "Titles:List"))
                SendEarnedTitles(from);
            return true;
        }

        void OnDelete(ObjectGuid guid, uint32 /*accountId*/) override
        {
            CharacterDatabase.PExecute("DELETE FROM `character_titles` WHERE `guid` = %u", guid.GetCounter());
        }
    };

    ApiTable const g_api = { sizeof(ApiTable), &HasTitle, &AwardTitle, &RemoveTitle, &ChangeTitle };

    class TitlesWorld : public WorldScript
    {
    public:
        TitlesWorld() : WorldScript("mod-titles_world", { WORLDHOOK_ON_STARTUP }) {}

        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            if (id != MOD_TITLES_API_HOOK || !args || args->size < sizeof(ApiQuery))
                return false;
            static_cast<ApiQuery*>(const_cast<McmHookArgs*>(args))->table = &g_api;
            return true;
        }
    };
}

namespace mod_titles
{
    // .modify title <id> -- gives the selected player a title, -<id> takes it away (Tortoise HandleModifyTitleCommand)
    bool HandleModifyTitle(ChatHandler* handler, char* args)
    {
        // the selected player, the GM without a selection
        Player* self = handler->GetSession()->GetPlayer();
        ObjectGuid const guid = self->GetSelectionGuid();
        Player* target = guid ? sObjectMgr.GetPlayer(guid) : self;
        if (!target)
        {
            handler->PSendSysMessage("You must select a player.");
            return false;
        }
        int const title = atoi(args);
        if (title < 0)
            RemoveTitle(target, uint8(-title));
        else
            AwardTitle(target, uint8(title));
        return true;
    }

    class TitlesCommands : public CommandScript
    {
    public:
        TitlesCommands() : CommandScript("mod-titles_commands") {}
        std::vector<ChatCommand> GetCommands() const override
        {
            static ChatCommand title("title", SEC_DEVELOPER, false, nullptr, "Syntax: .modify title <id>", nullptr);
            title.ModuleHandler = &HandleModifyTitle;
            static ChatCommand modifyTable[] = { title, ChatCommand(nullptr, 0, false, nullptr, "", nullptr) };
            return { ChatCommand("modify", SEC_DEVELOPER, false, nullptr, "", modifyTable) };
        }
    };
}

void Addmod_titlesScripts()
{
    if (!sConfig.GetBoolDefault("mod-titles.Enable", true))
    {
        sLog.outString("[mod-titles] disabled by mod-titles.Enable -- no script registered");
        return;
    }

    CharacterDatabase.DirectExecute("CREATE TABLE IF NOT EXISTS `character_titles` (`guid` int(10) unsigned NOT NULL DEFAULT 0, `title` int(10) unsigned NOT NULL DEFAULT 0, `active` tinyint(4) NOT NULL DEFAULT 0, PRIMARY KEY (`guid`, `title`)) ENGINE=InnoDB DEFAULT CHARSET=utf8");
    new mod_titles::TitlesPlayer();
    new mod_titles::TitlesWorld();
    new mod_titles::TitlesCommands();
    sLog.outString("[mod-titles] titles and the title addon registered");
}
