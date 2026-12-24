/*
 * Copyright (C) 2008-2010 TrinityCore <http://www.trinitycore.org/>
 * Copyright (C) 2006-2009 ScriptDev2 <https://scriptdev2.svn.sourceforge.net/>
 *
 * This program is free software; you can redistribute it and/or modify it
 * under the terms of the GNU General Public License as published by the
 * Free Software Foundation; either version 2 of the License, or (at your
 * option) any later version.
 *
 * This program is distributed in the hope that it will be useful, but WITHOUT
 * ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
 * FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
 * more details.
 *
 * You should have received a copy of the GNU General Public License along
 * with this program. If not, see <http://www.gnu.org/licenses/>.
 */

#include "scriptPCH.h"
#include "zulfarrak.h"

/*######
## npc_sergeant_bly
######*/

enum blyAndCrewFactions
{
    FACTION_HOSTILE           = 14,
    FACTION_FRIENDLY          = 35,  //while in cages (so the trolls won't attack them while they're caged)
    FACTION_FREED             = 250  //after release (so they'll be hostile towards trolls)
};

enum blySays
{
    SAY_1       = 3882,
    SAY_2       = 3884,
    SAY_WEEGLI  = 3811
};

enum blySpells
{
    SPELL_SHIELD_BASH          = 11972,
    SPELL_REVENGE              = 12170
};

#define GOSSIP_BLY                  "That's it! I'm tired of helping you out.  It's time we settled things on the battlefield!"






/*######
+## go_troll_cage
+######*/




/*######
## npc_weegli_blastfuse
######*/

enum weegliSpells
{
    SPELL_BOMB                 = 8858,
    SPELL_GOBLIN_LAND_MINE     = 21688,
    SPELL_SHOOT                = 6660,
    SPELL_WEEGLIS_BARREL       = 10772
};

enum weegliSays
{
    SAY_WEEGLI_OHNO      = 3744,
    SAY_WEEGLI_OK_I_GO   = 3785,
    SAY_CHIEF_UKORZ_DOOR = 6067
};

#define GOSSIP_WEEGLI               "Will you blow up that door now?"







/*######
## go_shallow_grave
######*/

enum
{
    ZOMBIE = 7286,
    DEAD_HERO = 7276,
    ZOMBIE_CHANCE = 65,
    DEAD_HERO_CHANCE = 10
};


/*######
## go_table_theka
######*/


/*######
## ward_zumrah
######*/



/*######
## at_zumrah
######*/

enum
{
    NPC_WITCH_DOCTOR_ZUMRAH = 7271,
    ZUMRAH_HOSTILE_FACTION  = 37,

    SAY_ZUMRAH_TRIGGER      = 3622,
    SAY_ZUMRAH_YELL         = 6221,
    SAY_ZUMRAH_KILLED       = 6222
};


/*######
## at_antusul
######*/

enum
{
    NPC_ANTUSUL            = 8127,
    NPS_SULITHUZ_BROODLING = 8138,
    SAY_ANTUSUL_TRIGGER    = 4166,
};

bool OnTrigger_at_antusul(Player* pPlayer, AreaTriggerEntry const *at)
{
    Creature* pAntusul = pPlayer->FindNearestCreature(NPC_ANTUSUL, 100.0f);

    if (!pAntusul || !pAntusul->IsAlive() || pAntusul->IsInCombat())
        return false;

    InstanceData* pInstance = pAntusul->GetInstanceData();
    if (!pInstance || pInstance->GetData(EVENT_ANTUSUL) != NOT_STARTED)
        return false;
    
    pInstance->SetData(EVENT_ANTUSUL, IN_PROGRESS);
    DoScriptText(SAY_ANTUSUL_TRIGGER, pAntusul);
    pAntusul->m_Events.AddLambdaEventAtOffset([pAntusul]()
    {
        // World of Warcraft Client Patch 1.12.0 (2006-08-22)
        // - Antu'sul's Sul'lithuz Broodlings now only hatch 4 at a time and are
        //   significantly weaker.
        uint32 count = sWorld.GetWowPatch() < WOW_PATCH_112 ? 2 : 1;
        for (uint32 i = 0; i < count; ++i)
        {
            if (Creature* pBroodling = pAntusul->SummonCreature(NPS_SULITHUZ_BROODLING, 1823.415161f, 748.297485f, 20.794931f, 3.944444f, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN))
                pBroodling->SetInCombatWithZone(true);
            if (Creature* pBroodling = pAntusul->SummonCreature(NPS_SULITHUZ_BROODLING, 1786.019165f, 743.399048f, 15.481779f, 6.108652f, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN))
                pBroodling->SetInCombatWithZone(true);
            if (Creature* pBroodling = pAntusul->SummonCreature(NPS_SULITHUZ_BROODLING, 1827.460571f, 738.032410f, 19.131363f, 3.385939f, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN))
                pBroodling->SetInCombatWithZone(true);
            if (Creature* pBroodling = pAntusul->SummonCreature(NPS_SULITHUZ_BROODLING, 1810.196533f, 749.873230f, 17.597878f, 4.555309f, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN))
                pBroodling->SetInCombatWithZone(true);
        }
        
        if (pAntusul->IsAlive() && !pAntusul->IsInCombat())
            pAntusul->GetMotionMaster()->MovePoint(0, 1805.133667f, 740.349304f, 14.763382f, MOVE_PATHFINDING | MOVE_RUN_MODE);

    }, BATCHING_INTERVAL * 3);

    return true;
}

void AddSC_zulfarrak()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "at_antusul";
    newscript->pAreaTrigger = &OnTrigger_at_antusul;
    newscript->RegisterSelf();
}
