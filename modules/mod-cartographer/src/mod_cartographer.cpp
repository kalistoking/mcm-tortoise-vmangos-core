// SPDX-License-Identifier: GPL-2.0-or-later
// Cartographer: every area of the `cartographer` table explored -> the player is told once; `.cartographer` lists what is left.
// The explorer of every area gets the Cartographer title (mod-titles).
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"
#include "Chat.h"
#include "Maps/Map.h"
#include "../../mod-titles/src/mod_titles_api.h"
#include <cstring>
#include <memory>

namespace
{
    uint32 g_mask[PLAYER_EXPLORED_ZONES_SIZE];
    std::vector<uint32> g_areas;

    void LoadAreas()
    {
        memset(g_mask, 0, sizeof(g_mask));
        g_areas.clear();
        std::unique_ptr<QueryResult> result(WorldDatabase.Query("SELECT `area_id` FROM `cartographer`"));
        if (!result)
            return;
        do
        {
            uint32 id = result->Fetch()[0].GetUInt32();
            AreaEntry const* area = sAreaStorage.LookupEntry<AreaEntry>(id);
            if (!area || area->ExploreFlag / 32 >= PLAYER_EXPLORED_ZONES_SIZE)
            {
                sLog.outErrorDb("cartographer: area %u does not exist or has no explore flag.", id);
                continue;
            }
            g_mask[area->ExploreFlag / 32] |= (1u << (area->ExploreFlag % 32));
            g_areas.push_back(id);
        } while (result->NextRow());
        sLog.outString("Loaded %u cartographer areas.", uint32(g_areas.size()));
    }

    bool Explored(Player const* p, AreaEntry const* area)
    {
        return (p->GetUInt32Value(PLAYER_EXPLORED_ZONES_1 + area->ExploreFlag / 32) & (1u << (area->ExploreFlag % 32))) != 0;
    }

    bool HasAll(Player const* p)
    {
        for (uint32 i = 0; i < PLAYER_EXPLORED_ZONES_SIZE; ++i)
            if ((p->GetUInt32Value(PLAYER_EXPLORED_ZONES_1 + i) & g_mask[i]) != g_mask[i])
                return false;
        return !g_areas.empty();
    }

    bool HandleCartographer(ChatHandler* handler, char* /*args*/)
    {
        Player* player = handler->GetSession() ? handler->GetSession()->GetPlayer() : nullptr;
        if (!player)
            return false;
        // as TortoiseWoW: explore flags are counted, not areas; the next one is the highest flag still missing
        uint32 left = 0;
        uint32 lastFlag = 0;
        for (uint32 flag = 0; flag < PLAYER_EXPLORED_ZONES_SIZE * 32; ++flag)
        {
            uint32 const bit = 1u << (flag % 32);
            if ((g_mask[flag / 32] & bit) && !(player->GetUInt32Value(PLAYER_EXPLORED_ZONES_1 + flag / 32) & bit))
            {
                ++left;
                lastFlag = flag;
            }
        }
        if (!left)
        {
            handler->PSendSysMessage("You have explored all areas.");
            return true;
        }
        handler->PSendSysMessage("You have %u areas left to explore.", left);
        for (auto itr = sAreaStorage.begin<AreaEntry>(); itr != sAreaStorage.end<AreaEntry>(); ++itr)
        {
            AreaEntry const* area = *itr;
            if (area->ExploreFlag != lastFlag)
                continue;
            AreaEntry const* zone = area->ZoneId ? sAreaStorage.LookupEntry<AreaEntry>(area->ZoneId) : nullptr;
            if (zone)
                handler->PSendSysMessage("Next: %s (%s)", area->Name, zone->Name);
            else
                handler->PSendSysMessage("Next: %s", area->Name);
            break;
        }
        return true;
    }

    ChatCommand Row(char const* name, uint8 sec, bool console, bool (*fn)(ChatHandler*, char*), char const* help)
    {
        ChatCommand c(name, sec, console, nullptr, help, nullptr);
        c.ModuleHandler = fn;
        return c;
    }
    ChatCommand End() { return ChatCommand(nullptr, 0, false, nullptr, "", nullptr); }

    class ModCartographerWorld : public WorldScript
    {
    public:
        ModCartographerWorld() : WorldScript("mod-cartographer_world", { WORLDHOOK_ON_LOAD_CUSTOM_DATABASE_TABLE }) {}
        void OnLoadCustomDatabaseTable() override { LoadAreas(); }
        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            if (id != MCM_HOOK_PLAYER_EXPLORE_AREA || !args || args->size < sizeof(McmHookPlayerExploreArea))
                return false;
            auto const* hit = static_cast<McmHookPlayerExploreArea const*>(args);
            Player* player = static_cast<Player*>(hit->player);
            if (!player || !(g_mask[hit->explore_flag / 32 % PLAYER_EXPLORED_ZONES_SIZE] & (1u << (hit->explore_flag % 32))))
                return false;
            if (HasAll(player))
            {
                ChatHandler(player).SendSysMessage("Congratulations! You have explored every area: you are a Cartographer.");
                mod_titles::Award(player, mod_titles::TITLE_CARTOGRAPHER);
            }
            return true;
        }
    };

    class ModCartographerPlayer : public PlayerScript
    {
    public:
        ModCartographerPlayer() : PlayerScript("mod-cartographer_player", { PLAYERHOOK_ON_LOGIN }) {}
        void OnLogin(Player* player) override
        {
            if (HasAll(player))
                mod_titles::Award(player, mod_titles::TITLE_CARTOGRAPHER);
        }
    };

    class ModCartographerCommands : public CommandScript
    {
    public:
        ModCartographerCommands() : CommandScript("mod-cartographer_commands") {}
        std::vector<ChatCommand> GetCommands() const override
        {
            static ChatCommand table[] = { Row("cartographer", SEC_PLAYER, false, &HandleCartographer, "Syntax: .cartographer\nShows how many areas are left to explore and the next one."), End() };
            return { table[0] };
        }
    };
}

void Addmod_cartographerScripts()
{
    new ModCartographerWorld();
    new ModCartographerPlayer();
    new ModCartographerCommands();
}
