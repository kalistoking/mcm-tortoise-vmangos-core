// SPDX-License-Identifier: GPL-2.0-or-later
// The chat commands and addon requests of the TortoiseWoW 1.18.1 client: .queststatuses, .radio, .account email, .guild leader,
// .copy, .guildname and .petname (the shop's tokens), TW_CHAT_MSG_WHISPER, TW_TIME and TW_UI, and the key of the client's own addons. The commands and the whisper follow the TortoiseWoW server; TW_TIME and TW_UI follow
// what the client's own Lua sends and reads. See README.md.
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Chat.h"
#include "Group.h"
#include "Guild.h"
#include "GuildMgr.h"
#include "World.h"
#include "WorldSession.h"
#include "Mcm/McmExtensions.h"
#include "Mcm/McmHooks.h"
#include "Pet.h"
#include "Player.h"
#include "../../mod-challenge-modes/src/mod_challenge_modes_api.h"
#include "Config/Config.h"

#include <array>
#include <cctype>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <memory>
#include <string>

namespace
{
    // An addon message on the guild channel, from the player to themselves or from another player.
    void SendAddon(Player* to, char const* prefix, std::string const& message, Player const* from = nullptr)
    {
        if (!from)
            from = to;
        std::string const text = std::string(prefix) + "\t" + message;
        WorldPacket data;
        ChatHandler::BuildChatPacket(data, CHAT_MSG_GUILD, text.c_str(), LANG_ADDON, from->GetChatTag(), from->GetObjectGuid(), from->GetName());
        to->GetSession()->SendPacket(&data);
    }

    // The argument helpers of ChatHandler are protected; a derived class may name them.
    struct Args : ChatHandler
    {
        static char* Literal(ChatHandler* handler, char** args)
        {
            return (handler->*&Args::ExtractLiteralArg)(args, nullptr);
        }
        static bool PlayerTarget(ChatHandler* handler, char** args, Player** player, ObjectGuid* guid, std::string* name)
        {
            return (handler->*&Args::ExtractPlayerTarget)(args, player, guid, name, false);
        }
        static char* Quoted(ChatHandler* handler, char** args)
        {
            return (handler->*&Args::ExtractQuotedArg)(args, false);
        }
        static void SentError(ChatHandler* handler)
        {
            (handler->*&Args::SetSentErrorMessage)(true);
        }
    };

    bool Fail(ChatHandler* handler, char const* text)
    {
        handler->SendSysMessage(text);
        Args::SentError(handler);
        return false;
    }

    // ---- chat commands ----

    bool HandleQuestStatuses(ChatHandler* handler, char* /*args*/)
    {
        constexpr size_t MaxMessageSize = 2000;

        Player* player = handler->GetSession()->GetPlayer();
        std::string ids;
        for (auto const& quest : player->GetQuestStatusMap())
        {
            if (quest.second.m_rewarded && quest.second.m_status != QUEST_STATUS_NONE)
                ids += std::to_string(quest.first) + " ";

            if (ids.length() >= MaxMessageSize)
            {
                SendAddon(player, "TWQUEST", ids);
                ids.clear();
            }
        }
        SendAddon(player, "TWQUEST", ids);      // also when empty: the addon waits for an answer
        return true;
    }

    bool HandleRadio(ChatHandler* handler, char* args)
    {
        char const* station = Args::Literal(handler, &args);
        if (!station)
            return false;

        uint32 music = 0;
        if (!strcmp(station, "1"))
            music = 60401;
        else if (!strcmp(station, "2"))
            music = 60423;
        else
            return false;

        Player* player = handler->GetSession()->GetPlayer();
        player->PlayDirectMusic(music, player);
        return true;
    }

    bool HandleAccountEmail(ChatHandler* handler, char* args)
    {
        char const* oldEmail = Args::Literal(handler, &args);
        char const* newEmail = Args::Literal(handler, &args);
        char const* newEmailAgain = Args::Literal(handler, &args);
        if (!oldEmail || !newEmail || !newEmailAgain)
            return false;

        if (!strcmp(oldEmail, newEmail))
            return Fail(handler, "New email must be different than old.");
        if (strcmp(newEmail, newEmailAgain))
            return Fail(handler, "Email confirmation doesn't match.");

        uint32 const accountId = handler->GetSession()->GetAccountId();
        std::unique_ptr<QueryResult> result(LoginDatabase.PQuery("SELECT `email` FROM `account` WHERE `id` = %u", accountId));
        if (!result || result->Fetch()[0].GetCppString() != oldEmail)
            return Fail(handler, "Old email doesn't match.");
        if (!strchr(newEmail, '@'))
            return Fail(handler, "New email is not valid.");

        std::string escaped = newEmail;
        LoginDatabase.escape_string(escaped);
        if (!LoginDatabase.PExecute("UPDATE `account` SET `email` = '%s' WHERE `id` = %u", escaped.c_str(), accountId))
            return Fail(handler, "Email could not be changed.");

        handler->SendSysMessage("Email changed.");
        return true;
    }

    bool HandleGuildLeader(ChatHandler* handler, char* args)
    {
        Player* player = nullptr;
        ObjectGuid guid;
        std::string name;
        if (!Args::PlayerTarget(handler, &args, &player, &guid, &name))
            return false;

        Guild* guild = player ? sGuildMgr.GetGuildById(player->GetGuildId()) : sGuildMgr.GetPlayerGuild(guid.GetCounter());
        if (!guild)
            return Fail(handler, "Player is not in a guild.");
        if (guild->GetLeaderGuid() == guid)
            return Fail(handler, "Player is already the guild leader.");

        MemberSlot* newLeader = guild->GetMemberSlot(guid);
        MemberSlot* oldLeader = guild->GetMemberSlot(guild->GetLeaderGuid());
        if (!newLeader || !oldLeader)
            return Fail(handler, "The guild has no such member.");

        guild->SetLeader(guid);
        oldLeader->ChangeRank(GR_OFFICER);
        guild->BroadcastEvent(GE_LEADER_CHANGED, oldLeader->Name.c_str(), newLeader->Name.c_str());

        handler->PSendSysMessage("Leader of \"%s\" changed to %s.", guild->GetName().c_str(), name.c_str());
        return true;
    }

    // ---- shop tokens ----

    // sold by mod-shop (80699 also comes with a race change); each command takes one
    constexpr uint32 ITEM_GUILD_NAME_TOKEN = 80499;
    constexpr uint32 ITEM_PET_NAME_TOKEN = 80555;
    constexpr uint32 ITEM_APPEARANCE_TOKEN = 80699;
    constexpr uint32 DISPLAY_INVISIBLE = 15435;

    void TakeToken(Player* player, uint32 entry)
    {
        player->DestroyItemCount(entry, 1, true, false, true);
        player->SaveToDB();     // with the appearance and the pet: a crash must not leave the token spent for nothing
    }

    bool HandlePetName(ChatHandler* handler, char* /*args*/)
    {
        Player* player = handler->GetSession()->GetPlayer();
        char const* refusal = nullptr;
        Pet* pet = player->GetPet();
        if (player->GetClass() != CLASS_HUNTER)
            refusal = "Only the Hunters can name their pets!";
        else if (!player->HasItemCount(ITEM_PET_NAME_TOKEN))
            refusal = "You don't have [Pet Name Change Token].";
        else if (!pet || pet->GetPetType() != HUNTER_PET)       // the rename itself takes only a hunter pet
            refusal = "Please summon your pet first.";
        else if (pet->HasFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PET_RENAME))
            refusal = "Pet renaming is already enabled and do so by right-clicking on your portrait.";

        if (refusal)
        {
            handler->GetSession()->SendNotification("%s", refusal);
            Args::SentError(handler);
            return false;
        }

        pet->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_PET_RENAME);
        handler->GetSession()->SendNotification("Success! Rename your pet by right-clicking on your portrait.");
        TakeToken(player, ITEM_PET_NAME_TOKEN);
        return true;
    }

    bool HandleGuildName(ChatHandler* handler, char* args)
    {
        Player* player = handler->GetSession()->GetPlayer();
        if (!player->GetGuildId() || player->GetRank() != GR_GUILDMASTER)
        {
            handler->GetSession()->SendNotification("You must be a guild master of your guild to use this service!");
            return false;
        }
        if (!player->HasItemCount(ITEM_GUILD_NAME_TOKEN))
        {
            handler->GetSession()->SendNotification("You must purchase [Guild Name Change Token] first.");
            Args::SentError(handler);
            return false;
        }
        if (!*args)
            return false;

        char const* quoted = Args::Quoted(handler, &args);
        if (!quoted)
            return false;

        std::string name = quoted;
        if (name.empty())
        {
            handler->SendSysMessage("Guild name must be at least 1 character long.");
            return false;
        }
        for (unsigned char chr : name)
            if (!std::isalpha(chr) && chr != ' ')
            {
                handler->SendSysMessage("Guild name contains invalid characters.");
                return false;
            }

        Guild* guild = sGuildMgr.GetGuildById(player->GetGuildId());
        if (!guild)
            return Fail(handler, "Guild not found.");
        if (sGuildMgr.GetGuildByName(name))
        {
            handler->GetSession()->SendNotification("A guild with the name '%s' already exists.", name.c_str());
            Args::SentError(handler);
            return false;
        }

        guild->Rename(name);
        handler->SendSysMessage("Your guild has been successfully renamed. Players must log out and log back in to see the changes.");
        TakeToken(player, ITEM_GUILD_NAME_TOKEN);
        return true;
    }

    // the face of another character of the same race
    bool HandleCopy(ChatHandler* handler, char* args)
    {
        if (!*args)
            return Fail(handler, "You must specify the name of the character you want to look like.");

        Player* player = handler->GetSession()->GetPlayer();
        if (!player->HasItemCount(ITEM_APPEARANCE_TOKEN))
            return Fail(handler, "You must purchase [Appearance Change Token] first.");

        std::string name = args;
        if (!normalizePlayerName(name))
            return false;
        if (name == player->GetName())
            return Fail(handler, "You must specify a name of a character different than yourself!");
        if (player->IsInCombat() || player->InBattleGround() || player->HasSpellCooldown(20939) ||
                player->GetDeathState() == CORPSE || player->IsBeingTeleported())
            return Fail(handler, "You can not change your appearance yet.");

        std::string escaped = name;
        CharacterDatabase.escape_string(escaped);
        std::unique_ptr<QueryResult> result(CharacterDatabase.PQuery("SELECT `race`, `gender`, `skin`, `face`, `hair_style`, "
            "`hair_color`, `facial_hair`, `guid` FROM `characters` WHERE `name` = '%s'", escaped.c_str()));
        if (!result)
            return Fail(handler, "You must specify the name of the character you want to look like.");

        Field* fields = result->Fetch();
        // the database compares names without case, accents and trailing spaces
        if (fields[7].GetUInt32() == player->GetGUIDLow())
            return Fail(handler, "You must specify a name of a character different than yourself!");
        if (fields[0].GetUInt8() != player->GetRace())
            return Fail(handler, "It should be a character of the same race.");

        player->SetByteValue(UNIT_FIELD_BYTES_0, 2, fields[1].GetUInt8());
        player->SetByteValue(PLAYER_BYTES, PLAYER_BYTES_OFFSET_SKIN_ID, fields[2].GetUInt8());
        player->SetByteValue(PLAYER_BYTES, PLAYER_BYTES_OFFSET_FACE_ID, fields[3].GetUInt8());
        player->SetByteValue(PLAYER_BYTES, PLAYER_BYTES_OFFSET_HAIR_STYLE_ID, fields[4].GetUInt8());
        player->SetByteValue(PLAYER_BYTES, PLAYER_BYTES_OFFSET_HAIR_COLOR_ID, fields[5].GetUInt8());
        player->SetByteValue(PLAYER_BYTES_2, PLAYER_BYTES_2_OFFSET_FACIAL_STYLE, fields[6].GetUInt8());
        TakeToken(player, ITEM_APPEARANCE_TOKEN);

        // invisible for a moment, so that the client builds the model again
        player->SetDisplayId(DISPLAY_INVISIBLE);
        player->m_Events.AddLambdaEventAtOffset([player]() { player->DeMorph(); }, 250);
        handler->PSendSysMessage("Appearance successfully changed to player %s. Please log out and back in.", name.c_str());
        return true;
    }

    // ---- addon requests ----

    // "TW_CHAT_MSG_WHISPER<Name>\ttext"; the receiver gets everything behind '>', the tab included
    void WhisperAddon(Player* from, std::string const& msg)
    {
        char const* const prefix = "TW_CHAT_MSG_WHISPER";

        size_t const close = msg.find('>');
        size_t const open = msg.find('<');
        if (close == std::string::npos || open == std::string::npos || open + 1 >= close || close + 1 >= msg.length())
        {
            SendAddon(from, prefix, "SyntaxError:WrongDestination");
            return;
        }

        std::string name = msg.substr(open + 1, close - open - 1);
        if (!normalizePlayerName(name))
            return;

        if (Player* to = sObjectMgr.GetPlayer(name.c_str()))
            SendAddon(to, prefix, msg.substr(close + 1), from);
        else
            SendAddon(from, prefix, "Error:CantFindPlayer:" + name);
    }

    void SendServerTime(Player* player)
    {
        time_t const now = time(nullptr);
        tm local = {};
#ifdef _WIN32
        localtime_s(&local, &now);
#else
        localtime_r(&now, &local);
#endif
        char text[8];
        snprintf(text, sizeof(text), "%02d:%02d", local.tm_hour, local.tm_min);
        SendAddon(player, "TW_TIME", text);
    }

    // The client's order (Turtle_AvailableChallenges), which is not that of the Challenges enum: Lunatic comes before Craftmaster.
    constexpr Challenges ClientChallengeOrder[] =
    {
        CHALLENGE_SLOW_AND_STEADY,
        CHALLENGE_EXHAUSTION_MODE,
        CHALLENGE_WAR_MODE,
        CHALLENGE_HARDCORE,
        CHALLENGE_VAGRANT_MODE,
        CHALLENGE_BOARING_MODE,
        CHALLENGE_LUNATIC,
        CHALLENGE_CRAFTMASTER,
        CHALLENGE_BREWMASTER,
        CHALLENGE_HEROIC,
    };

    void SendChallenges(Player* asker, ObjectGuid targetGuid, std::string const& guidText)
    {
        Player* target = sObjectMgr.GetPlayer(targetGuid);
        if (!target || (!asker->IsInVisibleList(target) && !(asker->GetGroup() && asker->GetGroup()->IsMember(targetGuid))))
            return;

        uint32 mask = 0;
        for (uint32 i = 0; i < sizeof(ClientChallengeOrder) / sizeof(ClientChallengeOrder[0]); ++i)
            if (HasChallenge(target, ClientChallengeOrder[i]))
                mask |= 1u << i;

        // the client compares the guid as text, so it gets back the one it sent
        if (mask)
            SendAddon(asker, "RESPONSE_PLAYER_CHALLENGES", guidText + ":" + std::to_string(mask));
    }

    void RequestChallenges(Player* asker, std::string const& guidText)
    {
        char* end = nullptr;
        ObjectGuid const targetGuid(uint64(strtoull(guidText.c_str(), &end, 16)));
        if (guidText.empty() || guidText.length() > 18 || *end || !targetGuid.IsPlayer())
            return;

        // chat is handled beside the map updates; another player's state is read on the world thread
        sWorld.GetMessager().AddMessage([askerGuid = asker->GetObjectGuid(), targetGuid, guidText](World* /*world*/)
        {
            if (Player* player = sObjectMgr.GetPlayer(askerGuid))
                SendChallenges(player, targetGuid, guidText);
        });
    }

    bool StartsWith(std::string const& text, char const* start)
    {
        return text.compare(0, strlen(start), start) == 0;
    }

    class ModClientCommandsPlayer : public PlayerScript
    {
    public:
        ModClientCommandsPlayer() : PlayerScript("mod-client-commands_player", { PLAYERHOOK_ON_ADDON_MESSAGE }) {}

        bool OnAddonMessage(Player* from, std::string const& msg) override
        {
            if (!from || !from->GetSession())
                return false;

            if (StartsWith(msg, "TW_CHAT_MSG_WHISPER"))
            {
                WhisperAddon(from, msg);
                return true;
            }
            if (StartsWith(msg, "TW_TIME\t"))
            {
                SendServerTime(from);
                return true;
            }
            static std::string const challenges = "TW_UI\tREQUEST_PLAYER_CHALLENGES;";
            if (StartsWith(msg, challenges.c_str()))
            {
                RequestChallenges(from, msg.substr(challenges.length()));
                return true;
            }
            return false;
        }
    };

    std::array<uint8, 256> g_addonKey;

    // mod-client-commands.AddonKey, 512 hexadecimal digits. False: no key is sent.
    bool LoadAddonKey()
    {
        std::string const text = sConfig.GetStringDefault("mod-client-commands.AddonKey", "");
        if (text.empty())
            return false;
        if (text.size() != g_addonKey.size() * 2 || text.find_first_not_of("0123456789abcdefABCDEF") != std::string::npos)
        {
            sLog.outError("[mod-client-commands] mod-client-commands.AddonKey is not 512 hexadecimal digits -- no key is sent");
            return false;
        }
        for (size_t i = 0; i < g_addonKey.size(); ++i)
            g_addonKey[i] = uint8(std::stoul(text.substr(i * 2, 2), nullptr, 16));
        return true;
    }

    // The client loads Turtle_General and Turtle_GroupUI as its own only when the login answer brings their public key.
    // Runs on the network thread.
    class ModClientCommandsWorld : public WorldScript
    {
    public:
        ModClientCommandsWorld() : WorldScript("mod-client-commands_world") {}

        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            if (id != MCM_HOOK_ADDON_KEY || !args || args->size < sizeof(McmHookAddonKey))
                return false;
            auto* hook = static_cast<McmHookAddonKey*>(const_cast<McmHookArgs*>(args));
            if (!strcmp(hook->name, "Turtle_General") || !strcmp(hook->name, "Turtle_GroupUI"))
                hook->key = g_addonKey.data();
            return false;
        }
    };

    ChatCommand Row(char const* name, uint8 sec, bool (*fn)(ChatHandler*, char*), char const* help)
    {
        ChatCommand c(name, sec, false, nullptr, help, nullptr);
        c.ModuleHandler = fn;
        return c;
    }
    ChatCommand End() { return ChatCommand(nullptr, 0, false, nullptr, "", nullptr); }

    class ModClientCommandsCommands : public CommandScript
    {
    public:
        ModClientCommandsCommands() : CommandScript("mod-client-commands_commands") {}

        std::vector<ChatCommand> GetCommands() const override
        {
            static ChatCommand account[] =
            {
                Row("email", SEC_PLAYER, &HandleAccountEmail, "Syntax: .account email $oldEmail $newEmail $newEmail\r\nChange the email of your account."),
                End()
            };
            static ChatCommand guild[] =
            {
                Row("leader", SEC_DEVELOPER, &HandleGuildLeader, "Syntax: .guild leader [$playerName]\r\nMake the named or selected player the leader of their guild."),
                End()
            };
            return
            {
                Row("copy", SEC_PLAYER, &HandleCopy, "Syntax: .copy $name\r\nTake the appearance of your character of that name (Appearance Change Token)."),
                Row("guildname", SEC_PLAYER, &HandleGuildName, "Syntax: .guildname \"$name\"\r\nRename your guild (Guild Name Change Token)."),
                Row("petname", SEC_PLAYER, &HandlePetName, "Syntax: .petname\r\nAllow to rename your pet (Pet Name Change Token)."),
                Row("queststatuses", SEC_PLAYER, &HandleQuestStatuses, "Syntax: .queststatuses\r\nSend the turned-in quests to your addons."),
                Row("radio", SEC_PLAYER, &HandleRadio, "Syntax: .radio 1|2\r\nPlay a radio station."),
                ChatCommand("account", SEC_PLAYER, false, nullptr, "", account),
                ChatCommand("guild", SEC_DEVELOPER, false, nullptr, "", guild),
            };
        }
    };
}

void Addmod_client_commandsScripts()
{
    new ModClientCommandsPlayer();
    new ModClientCommandsCommands();
    if (LoadAddonKey())
    {
        McmWantHook(MCM_HOOK_ADDON_KEY);
        new ModClientCommandsWorld();
    }
}
