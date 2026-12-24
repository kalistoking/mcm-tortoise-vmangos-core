/* Copyright (C) 2006 - 2009 ScriptDev2 <https://scriptdev2.svn.sourceforge.net/>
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

/* ScriptData
SDName: Dustwallow_Marsh
SD%Complete: 95
SDComment: Quest support: 558, 1324. Vendor Nat Pagle
SDCategory: Dustwallow Marsh
EndScriptData */

/* ContentData
npc_lady_jaina_proudmoore
npc_cassa_crimsonwing
EndContentData */

#include "scriptPCH.h"

//-----------------------------------------------------------------------------
// Full quest event implementation (Missing Diplomat part 14 id:1265).
// Author: Kampeador
//-----------------------------------------------------------------------------
static Position const tervoshSpawnPoint = { -3476.860840f, -4106.740723f, 17.107151f, 5.420159f };

enum
{
    QUEST_MISSING_DIPLO_PT14 = 1265, // quest id
    QUEST_MISSING_DIPLO_PT16 = 1324, // quest id
    TERVOSH_SPAWN_DURATION = 60000, // 60 sec blizzlike value
    TERVOSH_SAY_ON_QUEST_MD_PT14 = 1751, // Go with grace, and may the Lady's magic protect you.
    NPC_SENTRY_POINT_GUARD = 5085, // all guards around Tervosh will salute.
    NPC_TERVOSH = 4967,

    SPELL_TELEPORT_VISUAL1 = 7141, // A visual spell effect when Tervosh arrives
    SPELL_TELEPORT_VISUAL2 = 7077, // A visual spell effect when Tervosh returns back
    SPELL_PROUDMOORES_DEFENSE = 7120, // player characters will receive a buff, once quest is completed

    // script phases:
    MDQP_PREPARE_TO_ARRIVE = 0, // Very rare. It occurs when a new player arrives during MDQP_TELEPORT_BACK in previous event.
    MDQP_ARRIVE = 1, // Tervosh arrives.
    MDQP_GUARDS_SALUTE = 2, // All Sentry Point guards withing 10 yards start facing Tervosh and use EMOTE_ONESHOT_SALUTE emote
    MDQP_GUARDS_RESTORE_MOVEMENT = 3, // Currently unused, core does this automatically.
    MDQP_WAITING = 4, // Wait for despawn
    MDQP_TELEPORT_BACK = 5  // Tervosh despawn during this phase
};





/*######
## npc_lady_jaina_proudmoore
######*/

enum
{
    QUEST_JAINAS_AUTOGRAPH       = 558,
    QUEST_MISSING_DIPLO_PT17     = 1267,
    NPC_SUMMONED_WATER_ELEMENTAL = 10955,
    SPELL_JAINA_FIREBALL         = 20678,
    SPELL_JAINA_FIREBLAST        = 20679,
    SPELL_JAINA_BLIZZARD         = 20680,
    SPELL_JAINA_WATER_ELEMENTAL  = 20681,
    SPELL_JAINA_TELEPORT         = 20682,
    SPELL_JAINAS_AUTOGRAPH       = 23122
};

#define GOSSIP_ITEM_JAINA "I know this is rather silly but i have a young ward who is a bit shy and would like your autograph."





/*######
## npc_cassa_crimsonwing
######*/

enum
{
    QUEST_SURVEY_ALCAZ          = 11142,
    SPELL_ALCAZ_SURVEY          = 42295
};

#define GOSSIP_RIDE             "<Ride the gryphons to Survey Alcaz Island>"



/*####
# Alita
# npc_stinky_ignatz
####*/

enum
{
    QUEST_STINKYS_ESCAPE_A   = 1222,
    QUEST_STINKYS_ESCAPE_H   = 1270,
    SAY_IGNATZ_START         = 1610,
    SAY_IGNATZ_0             = 1611,
    SAY_IGNATZ_1             = 1612,
    SAY_IGNATZ_2             = 1614,
    SAY_IGNATZ_3             = 1615,
    SAY_IGNATZ_4             = 1617,
    SAY_IGNATZ_END           = 1618,
    SAY_IGNATZ_AGGRO_1       = 1630,
    SAY_IGNATZ_AGGRO_2       = 1631,
    GOBJ_BOGBEAN_PLANT       = 20939
};




/*
 * Emberstrife
 */

enum
{
    EMOTE_GENERIC_FRENZY_KILL   = 7797,
    EMOTE_GENERIC_IS_WEAKENED   = 11476,

    SPELL_FRENZY                = 8269,
    SPELL_CLEAVE                = 19983,
    SPELL_FLAME_BREATH          = 9573
};



/*
 * Unforged Seal of Ascension (Emberstrife support)
 */



/*
 * Forged Seal of Ascension (Emberstrife support)
 */

struct go_forged_sealAI : GameObjectAI
{
    explicit go_forged_sealAI(GameObject* pGo) : GameObjectAI(pGo)
    {
        m_uiDespawnTimer = 3 * MINUTE * IN_MILLISECONDS;
    }

    uint32 m_uiDespawnTimer;

    void UpdateAI(uint32 const uiDiff) override
    {
        if (m_uiDespawnTimer < uiDiff)
            me->Delete();
        else
            m_uiDespawnTimer -= uiDiff;
    }
};

GameObjectAI* GetAI_go_forged_seal(GameObject* pGo)
{
    return new go_forged_sealAI(pGo);
}

/*######
##
######*/

void AddSC_dustwallow_marsh()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "go_forged_seal";
    newscript->GOGetAI = &GetAI_go_forged_seal;
    newscript->RegisterSelf();
}
