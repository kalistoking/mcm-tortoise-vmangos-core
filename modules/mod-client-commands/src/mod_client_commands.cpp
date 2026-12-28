// SPDX-License-Identifier: GPL-2.0-or-later
// The chat commands and addon requests of the TortoiseWoW 1.18.1 client: .queststatuses, .radio, .start, .unstuck, .account email, .guild leader,
// .copy, .guildname and .petname (the shop's tokens), .character diffitems, TW_BUFF, TW_CHAT_MSG_WHISPER, TW_TIME and TW_UI, and the key of the client's own addons. The commands and the whisper follow the TortoiseWoW server; TW_TIME and TW_UI follow
// what the client's own Lua sends and reads. See README.md.
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Chat.h"
#include "Group.h"
#include "Guild.h"
#include "GuildMgr.h"
#include "World.h"
#include "DBCStructure.h"
#include "ObjectMgr.h"
#include "WorldSession.h"
#include "Mcm/McmExtensions.h"
#include "Mcm/McmHooks.h"
#include "Pet.h"
#include "Player.h"
#include "SpellAuras.h"
#include "SpellMgr.h"
#include "Database/DatabaseEnv.h"
#include "../../mod-challenge-modes/src/mod_challenge_modes_api.h"
#include "Config/Config.h"
#include "Language.h"

#include <array>
#include <cctype>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <cwctype>
#include <fstream>
#include <map>
#include <memory>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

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

    // ---- start and unstuck ----

    enum : uint32
    {
        SPELL_UNDYING_SOUL = 20939,         // dummy aura of .unstuck; its script is in mod-miscellaneous
    };

    bool HandleStart(ChatHandler* handler, char* /*args*/)
    {
        Player* player = handler->GetSession()->GetPlayer();
        if (player->IsTaxiFlying() || player->IsInCombat())
        {
            handler->SendSysMessage(player->IsTaxiFlying() ? LANG_YOU_IN_FLIGHT : LANG_YOU_IN_COMBAT);
            Args::SentError(handler);
            return false;
        }

        player->CastSpell(player, 7355, false);     // Stuck
        return true;
    }

    bool HandleUnstuck(ChatHandler* handler, char* /*args*/)
    {
        Player* player = handler->GetSession()->GetPlayer();
        if (!player)
            return false;

        SpellEntry const* spell = sSpellMgr.GetSpellEntry(SPELL_UNDYING_SOUL);
        if (player->IsInCombat() || player->InBattleGround() || player->IsTaxiFlying() || !player->IsSpellReady(spell) ||
                player->GetDeathState() == CORPSE || player->GetLevel() < 10)
        {
            handler->SendSysMessage(LANG_UNSTUCK_UNAVAILABLE);
            return false;
        }

        if (player->IsAlive())
        {
            player->CastSpell(player, SPELL_UNDYING_SOUL, false);
            handler->SendSysMessage(LANG_UNSTUCK_ALIVE);
        }
        else
        {
            player->AddAura(SPELL_ID_PASSIVE_RESURRECTION_SICKNESS);
            if (spell)
                player->AddCooldown(spell, nullptr, false, HOUR * IN_MILLISECONDS);
            WorldSafeLocsEntry const* grave = sObjectMgr.GetClosestGraveYard(player->GetPositionX(), player->GetPositionY(),
                player->GetPositionZ(), player->GetMapId(), player->GetTeam());
            if (!grave)     // none near: Horde to the Barrens, Alliance to Westfall
                grave = player->GetTeamId() == TEAM_HORDE ? McmWorldSafeLocOnMap(10, 1) : McmWorldSafeLocOnMap(4, 0);
            if (grave)
                player->TeleportTo(grave->map_id, grave->x, grave->y, grave->z, sObjectMgr.GetWorldSafeLocFacing(grave->ID), 0);
            handler->SendSysMessage(LANG_UNSTUCK_DEAD);
        }

        sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "Player %s (guid %u) used unstuck command at map %u (%f, %f, %f).",
            player->GetName(), player->GetGUIDLow(), player->GetMapId(), player->GetPositionX(), player->GetPositionY(), player->GetPositionZ());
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
        // TortoiseWoW refuses every name that is a part of the own name
        std::wstring part;
        if (!Utf8toWStr(name, part))
            return false;
        for (wchar_t& chr : part)
            chr = wchar_t(std::towlower(chr));
        if (Utf8FitTo(player->GetName(), part))
            return Fail(handler, "You must specify a name of a character different than yourself!");
        if (player->IsInCombat() || player->InBattleGround() || player->HasSpellCooldown(SPELL_UNDYING_SOUL) ||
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

    // ---- staff commands ----

    using ItemEntries = std::map<uint32 /*guid*/, uint32 /*entry*/>;

    ItemEntries LoadItemEntries(char const* table, uint32 guidLow)
    {
        ItemEntries items;
        std::unique_ptr<QueryResult> result(CharacterDatabase.PQuery("SELECT `item`, `item_template` FROM `%s` WHERE `guid`=%u", table, guidLow));
        if (result)
        {
            do
            {
                Field* fields = result->Fetch();
                items.insert({ fields[0].GetUInt32(), fields[1].GetUInt32() });
            } while (result->NextRow());
        }
        return items;
    }

    // the items of `items` that `others` lacks
    void SendMissingItems(ChatHandler* handler, ItemEntries const& items, ItemEntries const& others)
    {
        for (auto const& item : items)
        {
            if (others.find(item.first) != others.end())
                continue;

            ItemPrototype const* proto = sObjectMgr.GetItemPrototype(item.second);
            if (!proto)
                handler->PSendSysMessage("%u - [UNKNOWN]", item.second);
            else if (handler->GetSession())
            {
                std::ostringstream link;
                link << "|c" << std::hex << ItemQualityColors[proto->Quality] << "|Hitem:" << std::to_string(proto->ItemId)
                     << ":0:0:0:0:0:0:0|h[" << proto->Name1 << "]|h|r";
                handler->PSendSysMessage("%u - %s", item.second, link.str().c_str());
            }
            else
                handler->PSendSysMessage("%u - %s", item.second, proto->Name1);
        }
    }

    // against `character_inventory_copy`, the inventories as the last honor maintenance left them
    bool HandleCharacterDiffItems(ChatHandler* handler, char* args)
    {
        char* nameArg = Args::Literal(handler, &args);
        if (!nameArg)
            return false;

        Player* target = nullptr;
        ObjectGuid guid;
        std::string name;
        if (!Args::PlayerTarget(handler, &nameArg, &target, &guid, &name))
            return false;

        ItemEntries const current = LoadItemEntries("character_inventory", guid.GetCounter());
        ItemEntries const copied = LoadItemEntries("character_inventory_copy", guid.GetCounter());

        handler->PSendSysMessage("Newly obtained items for %s:", name.c_str());
        SendMissingItems(handler, current, copied);
        handler->PSendSysMessage("No longer owned items for %s:", name.c_str());
        SendMissingItems(handler, copied, current);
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

    // ---- TW_BUFF: the auras of the selected creature ----

    // Neither the icon names nor the aura tooltips are kept by the core. Filled at startup, only read afterwards.
    std::unordered_map<uint32, std::string> g_spellIcons;      // SpellIcon.dbc id -> texture
    std::unordered_map<uint32, std::string> g_auraTooltips;    // spell -> spell_template.auraDescription

    void LoadSpellIcons()
    {
        std::string const path = sWorld.GetDataPath() + "dbc/SpellIcon.dbc";
        std::ifstream file(path, std::ios::binary);
        char magic[4] = {};
        uint32 header[4] = {};      // records, fields, record size, string block size
        file.read(magic, sizeof(magic));
        file.read(reinterpret_cast<char*>(header), sizeof(header));
        if (!file || memcmp(magic, "WDBC", 4) != 0 || header[1] != 2 || header[2] != 8)
        {
            sLog.outError("[mod-client-commands] %s is missing or not a SpellIcon.dbc -- TW_BUFF sends no icons", path.c_str());
            return;
        }

        std::vector<uint32> records(size_t(header[0]) * 2);             // id, offset of the texture
        std::vector<char> strings(size_t(header[3]) + 1, '\0');
        file.read(reinterpret_cast<char*>(records.data()), records.size() * sizeof(uint32));
        file.read(strings.data(), header[3]);
        if (!file)
        {
            sLog.outError("[mod-client-commands] %s is cut short -- TW_BUFF sends no icons", path.c_str());
            return;
        }

        for (size_t i = 0; i < records.size(); i += 2)
            if (records[i + 1] < header[3])
                g_spellIcons[records[i]] = &strings[records[i + 1]];
    }

    void LoadAuraTooltips()
    {
        std::unique_ptr<QueryResult> result(WorldDatabase.PQuery("SELECT `entry`, `auraDescription` FROM `spell_template` t1 "
            "WHERE `build`=(SELECT max(`build`) FROM `spell_template` t2 WHERE t1.`entry`=t2.`entry` && `build` <= %u) "
            "AND `auraDescription` <> ''", SUPPORTED_CLIENT_BUILD));
        if (!result)
            return;

        do
        {
            Field* fields = result->Fetch();
            g_auraTooltips[fields[0].GetUInt32()] = fields[1].GetCppString();
        } while (result->NextRow());
    }

    // As TortoiseWoW's Creature::GetDebuffs: "TW_BUFF:icon|stacks|dispel|name|duration|tooltip|spell#...". Without an aura
    // TortoiseWoW sends "TW_BUFF:TW_BUFF:", and so does this.
    std::string DescribeAuras(Creature const* creature)
    {
        std::string list;
        for (auto const& entry : creature->GetSpellAuraHolderMap())
        {
            SpellAuraHolder const* holder = entry.second;
            SpellEntry const* spell = sSpellMgr.GetSpellEntry(holder->GetId());
            if (!spell)
                continue;

            auto const icon = g_spellIcons.find(spell->SpellIconID);
            auto const tooltip = g_auraTooltips.find(holder->GetId());
            list += (icon != g_spellIcons.end() ? icon->second : std::string()) +
                "|" + std::to_string(holder->GetStackAmount()) +
                "|" + std::to_string(spell->Dispel) +
                "|" + spell->SpellName[sWorld.GetDefaultDbcLocale()].c_str() +
                "|" + std::to_string(holder->GetAuraDuration()) +
                "|" + (tooltip != g_auraTooltips.end() ? tooltip->second : std::string()) +
                "|" + std::to_string(holder->GetId()) +
                "#";
        }

        if (list.empty())
            list = "TW_BUFF:0";
        list.pop_back();
        return "TW_BUFF:" + list;
    }

    void RequestAuras(Player* asker)
    {
        // chat is handled beside the map updates; a creature's auras are read on the world thread
        sWorld.GetMessager().AddMessage([askerGuid = asker->GetObjectGuid()](World* /*world*/)
        {
            Player* player = sObjectMgr.GetPlayer(askerGuid);
            if (!player || !player->IsInWorld())
                return;
            if (Creature const* target = player->GetSelectedCreature())
                SendAddon(player, "TW_BUFF", DescribeAuras(target));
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
            if (StartsWith(msg, "TW_BUFF"))
            {
                RequestAuras(from);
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

    // TortoiseWoW's `.server info`: a player sees no core revision and no queue numbers, everyone sees the server's time.
    class ModClientCommandsServerInfo : public AllCommandScript
    {
    public:
        ModClientCommandsServerInfo() : AllCommandScript("mod-client-commands_server_info") {}

        bool CanExecuteCommand(ChatHandler* handler, char const* command, char const* args) override
        {
            if (strcmp(command, "server") || !args || strcmp(args, "info"))
                return true;

            bool const player = handler->GetSession() && handler->GetSession()->GetSecurity() == SEC_PLAYER;
            if (player)
            {
                handler->PSendSysMessage("Players online: %i. Max online: %i.",
                    int32(sWorld.GetActiveSessionCount()), int32(sWorld.GetMaxActiveSessionCount()));
                handler->PSendSysMessage(LANG_UPTIME, secsToTimeString(sWorld.GetUptime()).c_str());
            }

            time_t const now = sWorld.GetGameTime();
            tm local = {};
#ifdef _WIN32
            localtime_s(&local, &now);
#else
            localtime_r(&now, &local);
#endif
            char text[32];
            std::strftime(text, sizeof(text), "%a, %d.%m.%Y %H:%M:%S", &local);
            handler->PSendSysMessage("Server Time: %s", text);
            return !player;     // staff: the core's lines follow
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

        void OnStartup() override
        {
            LoadSpellIcons();
            LoadAuraTooltips();
        }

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
            static ChatCommand character[] =
            {
                ChatCommand("diffitems", SEC_MODERATOR, true, nullptr,
                    "Syntax: .character diffitems $name\r\nList the items the character got and lost since the last inventory copy.", nullptr),
                End()
            };
            character[0].ModuleHandler = &HandleCharacterDiffItems;
            return
            {
                Row("copy", SEC_PLAYER, &HandleCopy, "Syntax: .copy $name\r\nTake the appearance of your character of that name (Appearance Change Token)."),
                Row("guildname", SEC_PLAYER, &HandleGuildName, "Syntax: .guildname \"$name\"\r\nRename your guild (Guild Name Change Token)."),
                Row("petname", SEC_PLAYER, &HandlePetName, "Syntax: .petname\r\nAllow to rename your pet (Pet Name Change Token)."),
                Row("queststatuses", SEC_PLAYER, &HandleQuestStatuses, "Syntax: .queststatuses\r\nSend the turned-in quests to your addons."),
                Row("radio", SEC_PLAYER, &HandleRadio, "Syntax: .radio 1|2\r\nPlay a radio station."),
                Row("start", SEC_PLAYER, &HandleStart, ""),
                Row("unstuck", SEC_PLAYER, &HandleUnstuck, ""),
                ChatCommand("account", SEC_PLAYER, false, nullptr, "", account),
                ChatCommand("character", SEC_MODERATOR, true, nullptr, "", character),
                ChatCommand("guild", SEC_DEVELOPER, false, nullptr, "", guild),
            };
        }
    };
}

void Addmod_client_commandsScripts()
{
    new ModClientCommandsPlayer();
    new ModClientCommandsCommands();
    new ModClientCommandsServerInfo();
    if (LoadAddonKey())
    {
        McmWantHook(MCM_HOOK_ADDON_KEY);
        new ModClientCommandsWorld();
    }
}
