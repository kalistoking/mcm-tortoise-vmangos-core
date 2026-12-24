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
SDName: Blackrock_Depths
SD%Complete: 80
SDComment: Quest support: 4001, 4342, 7604. Vendor Lokhtos Darkbargainer.
SDCategory: Blackrock Depths
EndScriptData */

/* ContentData
go_shadowforge_brazier
at_ring_of_law
npc_grimstone
mob_phalanx
npc_lokhtos_darkbargainer
go_dark_keeper_portrait
go_thunderbrew_laguer_keg
go_relic_coffer_door
npc_watchman_doomgrip
npc_ribbly_fermevanne
npc_golem_lord_argelmach
npc_GorShak
*/

#include "scriptPCH.h"
#include "blackrock_depths.h"
#include "CreatureGroups.h"

/*######
## go_shadowforge_brazier
######*/


/*######
## npc_grimstone
######*/

enum
{
    //4 or 6 in total? 1+2+1 / 2+2+2 / 3+3. Depending on this, code should be changed.
    MAX_MOB_AMOUNT      = 8,

    SAY_GRIMSTONE_ARENA1    = 5441,
    SAY_GRIMSTONE_ARENA2    = 5442,
    SAY_GRIMSTONE_ARENA3    = 5443,
    SAY_GRIMSTONE_ARENA4    = 5444,
    SAY_GRIMSTONE_ARENA5    = 5445,
    SAY_GRIMSTONE_ARENA6    = 5446,

    SPELL_GRIMSTONE_TELEPORT = 6422,
};

uint32 RingMob[] =
{
    8925,                                                   // Dredge Worm
    8926,                                                   // Deep Stinger
    8927,                                                   // Dark Screecher
    8928,                                                   // Burrowing Thundersnout
    8933,                                                   // Cave Creeper
    8932,                                                   // Borer Beetle
};

uint32 RingBoss[] =
{
    9027,                                                   // Gorosh
    9028,                                                   // Grizzle
    9029,                                                   // Eviscerator
    9030,                                                   // Ok'thor
    9031,                                                   // Anub'shiah
    9032,                                                   // Hedrum
};

/*######
## npc_grimstone
######*/




/*######
## mob_phalanx
######*/

enum
{
    SPELL_THUNDERCLAP       = 15588,
    SPELL_FIREBALLVOLLEY    = 15285,
    SPELL_MIGHTYBLOW        = 14099,

    YELL_PHALANX_AGGRO      = 5300
};



/*######
## npc_mistress_nagmara
######*/

enum
{
    GOSSIP_ITEM_NAGMARA         = 5040,
    GOSSIP_ID_NAGMARA           = 2727,
    GOSSIP_ID_NAGMARA_2         = 2729,
    SPELL_POTION_LOVE           = 14928,
    SPELL_NAGMARA_ROCKNOT       = 15064,

    SAY_NAGMARA_1               = 5000,
    SAY_NAGMARA_2               = 5001,
    TEXTEMOTE_NAGMARA           = 5002,
    TEXTEMOTE_ROCKNOT           = 5003,

    QUEST_POTION_LOVE           = 4201
};






/*######
## npc_rocknot
######*/

enum
{
    SAY_GOT_BEER       = 5172,
    SAY_MORE_BEER      = 5166,
    SAY_BARREL_1       = 5167,
    SAY_BARREL_2       = 5168,
    SAY_BARREL_3       = 5169,

    SPELL_DRUNKEN_RAGE = 14872,

    QUEST_ALE          = 4295
};

static float const aPosNagmaraRocknot[3] = {878.1779f, -222.0662f, -49.96714f};





/*######
## go_dark_keeper_portrait
######*/

enum
{
    NPC_DARK_KEEPER_VORFALK    = 9437,
    NPC_DARK_KEEPER_BETHEK     = 9438,
    NPC_DARK_KEEPER_UGGEL      = 9439,
    NPC_DARK_KEEPER_ZIMREL     = 9441,
    NPC_DARK_KEEPER_OFGUT      = 9442,
    NPC_DARK_KEEPER_PELVER     = 9443,

    GO_VORFALK                 = 164820,
    GO_BETHEK                  = 164821,
    GO_UGGEL                   = 164822,
    GO_ZIMREL                  = 164823,
    GO_OFGUT                   = 164824,
    GO_PELVER                  = 164825,
};


/*######
## go_thunderbrew_laguer_keg
######*/

enum
{
    NPC_HURLEY             = 9537,
    NPC_HURLEY_CRONY       = 9541,
};


/*######
## go_relic_coffer_door
######*/

enum
{
    RUINEPOIGNE_ENTRY    = 9476,
};


/*######
## npc_watchman_doomgrip
######*/

#define SPELL_BOIRE_LA_POTION_DE_SOINS    15504
#define SPELL_FRACASSER_ARMURE    11971
#define NPC_WARBRINGER_CONSTRUCT    8905



/*######
## npc_golem_lord_argelmach
######*/

#define SPELL_BOUCLIER_DE_FOUDRE    15507
#define SPELL_CHAINE_D_ECLAIRES    15305
#define SPELL_HORION    15605



/*######
## at_shadowforge_bridge
######*/

static float const aGuardSpawnPositions[2][4] =
{
    {642.3660f, -274.5155f, -43.10918f, 0.4712389f},                // First guard spawn position
    {740.1137f, -283.3448f, -42.75082f, 2.8623400f}                 // Second guard spawn position
};

enum
{
    NPC_ANVILRAGE_GUARDMAN             = 8891,
    SAY_GUARD_AGGRO                    = 5271
};



/*######
## boss_plugger_spazzring
######*/

enum
{
    SAY_OOC_1                       = 5310,
    SAY_OOC_2                       = 5308,
    SAY_OOC_3                       = 5307,
    SAY_OOC_4                       = 5309,

    YELL_STOLEN_1                   = 5054,
    YELL_STOLEN_2                   = 5053,
    YELL_STOLEN_3                   = 5055,
    
    YELL_AGRRO_1                    = 5060,
    YELL_AGRRO_2                    = 5267,
    YELL_PICKPOCKETED               = 5266,

    // spells
    SPELL_BANISH                    = 8994,
    SPELL_CURSE_OF_TONGUES          = 13338,
    SPELL_DEMON_ARMOR               = 13787,
    SPELL_IMMOLATE                  = 12742,
    SPELL_SHADOW_BOLT               = 12739,
    SPELL_PICKPOCKET                = 921,
};

static int const aRandomSays[] = { SAY_OOC_1, SAY_OOC_2, SAY_OOC_3, SAY_OOC_4 };

static int const aRandomYells[] = { YELL_STOLEN_1, YELL_STOLEN_2, YELL_STOLEN_3 };



/*######
## go_bar_ale_mug
######*/



/*######
## quest_jail_break
######*/

enum
{
    SAY_DUGHAL_FREE             = 5210,
    SAY_WINDSOR_AGGRO1          = 5253,
    SAY_WINDSOR_AGGRO2          = 5252,
    SAY_WINDSOR_AGGRO3          = 5250,
    SAY_WINDSOR_1               = 5205,
    SAY_WINDSOR_4_1             = 5207,
    SAY_WINDSOR_4_2             = 5230,
    SAY_WINDSOR_4_3             = 5213,
    SAY_WINDSOR_6               = 5214,
    SAY_WINDSOR_9               = 5215,

    SAY_REGINALD_WINDSOR_0_1    = 5216,
    SAY_REGINALD_WINDSOR_0_2    = 5217,
    SAY_REGINALD_WINDSOR_5_1    = 5222,
    SAY_REGINALD_WINDSOR_5_2    = 5223,
    SAY_REGINALD_WINDSOR_5_3    = 5265,
    SAY_REGINALD_WINDSOR_7_1    = 5224,
    SAY_REGINALD_WINDSOR_7_2    = 5225,
    SAY_REGINALD_WINDSOR_7_3    = 5227,
    SAY_REGINALD_WINDSOR_7_4    = 5249,
    SAY_REGINALD_WINDSOR_13_1   = 5228,
    SAY_REGINALD_WINDSOR_13_2   = 5249,
    SAY_REGINALD_WINDSOR_13_3   = 5229,
    SAY_REGINALD_WINDSOR_14_1   = 5230,
    SAY_REGINALD_WINDSOR_14_2   = 5221,
    SAY_REGINALD_WINDSOR_20_1   = 5231,
    SAY_REGINALD_WINDSOR_20_2   = 5232,

    SAY_TOBIAS_FREE             = 5218,

    SAY_SHILL_DINGER            = 5203,
    SAY_CREST_KILLER            = 5258,
    SAY_OGRABISI                = 5199,

    NPC_REGINALD_WINDSOR        = 9682,
    NPC_DUGHAL                  = 9022,
    NPC_TOBIAS                  = 9679,

    SPELL_WINDSORS_FRENZY       = 15167
};












// 27673 - Five Fat Finger Exploding Heart Technique
struct FiveFatFingerExplodingHeartTechniqueScript : public AuraScript
{
    Position m_originalPosition;

    void OnAuraInit(Aura* aura) final
    {
        m_originalPosition = aura->GetTarget()->GetPosition();
    }

    void OnPeriodicTrigger(Aura* aura, Unit* caster, Unit* target, WorldObject* targetObject, SpellEntry const*& spellInfo) final
    {
        if (aura->GetStackAmount() < 5)
            return;

        // 5 steps 5 yards?
        if (aura->GetTarget()->GetDistance(m_originalPosition) >= 5.0f)
            spellInfo = sSpellMgr.GetSpellEntry(27676); // Exploding Heart
    }

    void OnPeriodicTickEnd(Aura* aura) final
    {
        if (aura->GetStackAmount() < 5)
            return;

        // 5 steps 5 yards?
        if (aura->GetTarget()->GetDistance(m_originalPosition) >= 5.0f)
            aura->GetTarget()->RemoveAurasDueToSpell(aura->GetId());
    }
};

AuraScript* GetScript_FiveFatFingerExplodingHeartTechnique(SpellEntry const*)
{
    return new FiveFatFingerExplodingHeartTechniqueScript();
}

void AddSC_blackrock_depths()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "spell_five_fat_finger_exploding_heart_technique";
    newscript->GetAuraScript = &GetScript_FiveFatFingerExplodingHeartTechnique;
    newscript->RegisterSelf();
}
