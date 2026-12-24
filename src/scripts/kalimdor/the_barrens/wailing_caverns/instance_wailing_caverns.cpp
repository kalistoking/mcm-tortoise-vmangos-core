/*
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program; if not, write to the Free Software
 * Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA
 */

#include "scriptPCH.h"

// Unlocks the escort without the four lords.
// #define DEBUG_DISCIPLE

// Index of the saved instance data. The DB scripts set and check 0-5 and DATA_DISCIPLE_REGEN.
enum WailingCavernsData : uint32
{
    TYPE_ANACONDRA                = 0,
    TYPE_COBRAHN                  = 1,
    TYPE_PYTHAS                   = 2,
    TYPE_SERPENTIS                = 3,
    TYPE_DISCIPLE                 = 4,
    TYPE_MUTANUS                  = 5,
    TYPE_KRESH                    = 6,
    TYPE_SKUM                     = 7,
    TYPE_VERDAN                   = 8,
    WAILING_CAVERNS_MAX_ENCOUNTER = 9,

    // Not saved. The escort DB scripts set it to 0 while the players protect the Disciple (circle, ritual), so an
    // evade between two attacks does not heal him up, and back to 1 afterwards.
    DATA_DISCIPLE_REGEN           = 9
};

enum WailingCaverns : uint32
{
    YELL_NARALEX_CAN_BE_AWAKENED = 2101,

    NPC_KRESH                    = 3653,
    NPC_LORD_COBRAHN             = 3669,
    NPC_LORD_PYTHAS              = 3670,
    NPC_LADY_ANACONDRA           = 3671,
    NPC_LORD_SERPENTIS           = 3673,
    NPC_SKUM                     = 3674,
    NPC_DISCIPLE_OF_NARALEX      = 3678,
    NPC_VERDAN_THE_EVERLIVING    = 5775,

    GO_DMF_CHEST                 = 180055,

    QUEST_FORTUNE_AWAITS         = 7944,

    FACTION_FRIENDLY_TO_ALL      = 35
};

struct WailingCavernsBoss
{
    uint32 entry;
    uint32 type;
};

static WailingCavernsBoss const WailingCavernsBosses[] =
{
    { NPC_LADY_ANACONDRA,        TYPE_ANACONDRA },
    { NPC_LORD_COBRAHN,          TYPE_COBRAHN   },
    { NPC_LORD_PYTHAS,           TYPE_PYTHAS    },
    { NPC_LORD_SERPENTIS,        TYPE_SERPENTIS },
    { NPC_KRESH,                 TYPE_KRESH     },
    { NPC_SKUM,                  TYPE_SKUM      },
    { NPC_VERDAN_THE_EVERLIVING, TYPE_VERDAN    }
};



// Darkmoon chest visible only for players on the quest
bool AreaTrigger_at_dmf_chest_wc(Player* pPlayer, AreaTriggerEntry const* /*pAt*/)
{
    if (pPlayer->GetQuestStatus(QUEST_FORTUNE_AWAITS) == QUEST_STATUS_COMPLETE)
    {
        if (GameObject* pGo = pPlayer->FindNearestGameObject(GO_DMF_CHEST, 100.0f))
        {
            pGo->SetVisible(true);
        }
    }

    return false;
}

void AddSC_instance_wailing_caverns()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "at_dmf_chest_wc";
    newscript->pAreaTrigger = &AreaTrigger_at_dmf_chest_wc;
    newscript->RegisterSelf();
}
