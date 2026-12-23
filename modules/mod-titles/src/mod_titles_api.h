// SPDX-License-Identifier: GPL-2.0-or-later
// The titles of mod-titles for other modules. Header-only: it reaches mod-titles through its WorldScript (a private
// hook id answered with a table of functions), so a module that includes it links nothing of mod-titles. Without
// mod-titles, or with mod-titles.Enable = 0, the calls do nothing.
#pragma once

#include "Player.h"
#include "ScriptMgr.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"

namespace mod_titles
{

// The titles of Tortoise's title system that the server itself hands out (Tortoise Player.h, enum Titles).
// The ids 1-10 are the city protector titles: the race of the character.
enum Title : uint8
{
    TITLE_NONE                 = 0,
    TITLE_SCARAB_LORD          = 15,
    TITLE_CARTOGRAPHER         = 17,
    TITLE_STILL_ALIVE          = 18,
    TITLE_CRAFTMASTER          = 29,
    TITLE_SWINE_SLAYER         = 40,
    TITLE_SEEKER_OF_KNOWLEDGE  = 42,
    TITLE_GRAND_FROGUS         = 43,
    TITLE_THE_WANDERER         = 44,
    TITLE_BREWMASTER           = 45,
    TITLE_CRAZY_CAT_LADY       = 46,
    TITLE_BLOODTHIRSTY         = 47,
    TITLE_STORMWIELDER         = 48,
    TITLE_SULFURON_CHAMPION    = 49,
    TITLE_GUARDIAN_OF_TIRISFAL = 50,
    TITLE_IMMORTAL             = 52,
    TITLE_LOREKEEPER           = 63,
    TITLE_DIPLOMAT             = 64,
    TITLE_HERO_OF_AZEROTH      = 67,
};

// A hook id above MCM_HOOK_WANT_LIMIT: never fired by the core, only by this header.
constexpr uint32 MOD_TITLES_API_HOOK = 0x54490001;

struct ApiTable
{
    uint32 size;
    bool (*has)(Player* player, uint8 title);
    void (*award)(Player* player, uint8 title);      // nothing when the character has it
    void (*remove)(Player* player, uint8 title);
    void (*change)(Player* player, uint8 title);     // the shown title, 0 = none
};

struct ApiQuery : McmHookArgs
{
    ApiTable const* table;                          // out
};

inline ApiTable const* Api()
{
    static ApiTable const* const table = []()
    {
        ApiQuery query;
        query.size = sizeof(query);
        query.id = MOD_TITLES_API_HOOK;
        query.table = nullptr;
        ScriptRegistry<WorldScript>::ForEach([&](WorldScript* script)
        {
            if (!query.table)
                script->OnMcmHook(query.id, &query);
        });
        return query.table;
    }();
    return table;
}

inline bool Has(Player* player, uint8 title)
{
    ApiTable const* api = Api();
    return api && player ? api->has(player, title) : false;
}

inline void Award(Player* player, uint8 title)
{
    ApiTable const* api = Api();
    if (api && player)
        api->award(player, title);
}

inline void Remove(Player* player, uint8 title)
{
    ApiTable const* api = Api();
    if (api && player)
        api->remove(player, title);
}

inline void Change(Player* player, uint8 title)
{
    ApiTable const* api = Api();
    if (api && player)
        api->change(player, title);
}

}
