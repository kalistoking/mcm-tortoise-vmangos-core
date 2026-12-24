/*
 * Auteur        : Chakor
 * All rights reserved */

/* ScriptData
SDName: Duskwood
SD%Complete: 100
SDComment: Quest support: 252
SDCategory: Duskwood
EndScriptData */

/* ContentData
npc_lord_ello_ebonlocke
EndContentData */

#include "scriptPCH.h"
#include "CreatureGroups.h"

enum NightmareCorruptionData
{
    SPELL_SOUL_CORRUPTION = 25805,
    SPELL_CREATURE_OF_NIGHTMARE = 25806,
    SPELL_SWELL_OF_SOULS = 21307,

    NPC_TWILIGHT_CORRUPTER = 15625,

    QUEST_NIGHTMARE_CORRUPTION = 8735,
};



enum TwilightCorrupterData
{
    AGGRO_TEXT = 11269
};



/*
 * Watcher Blomberg (Stitches event support)
 */

enum WatcherBlombergData
{
    NPC_WATCHER_DODDS   = 888,
    NPC_WATCHER_PAIGE   = 499,
    SAY_LOOK_ALIVE      = 16,
    FACTION_COMBAT      = 56
};



/*
 * Watcher Selkin (Stitches event support)
 */

struct npc_watcher_selkinAI : npc_escortAI
{
    explicit npc_watcher_selkinAI(Creature* pCreature) : npc_escortAI(pCreature)
    {
        npc_watcher_selkinAI::Reset();
    }

    void Reset() override
    {
        m_creature->SetWalk(false);
    }

    void WaypointReached(uint32 /*uiPoint*/) override { }
};




/*
* Sirra Von'Indi
*/

enum SiraVonIndiData
{
    NPC_STITCHES = 412,

    QUEST_WAIT_FOR_SIRRA_TO_FINISH = 401
};

struct npc_sirra_vonindiAI : ScriptedAI
{
    explicit npc_sirra_vonindiAI(Creature* pCreature) : ScriptedAI(pCreature)
    {
        npc_sirra_vonindiAI::Reset();
        npc_sirra_vonindiAI::ResetCreature();
    }

    ObjectGuid m_stitchesGuid;
    uint32 m_uiTimer;
    bool m_bCanSummon;

    void Reset() override { }

    void ResetCreature() override
    {
        m_bCanSummon = false;
        m_uiTimer = 3000;
    }

    void StitchesDied()
    {
        m_uiTimer = 10 * MINUTE * IN_MILLISECONDS;
        m_stitchesGuid.Clear();
    }

    bool SummonStitches();

    void LaunchStitches(Creature* pStitches) const;

    void UpdateAI(uint32 const uiDiff) override
    {
        if (!m_stitchesGuid && !m_bCanSummon)
        {
            if (m_uiTimer < uiDiff)
                m_bCanSummon = true;
            else
                m_uiTimer -= uiDiff;
        }

        ScriptedAI::UpdateAI(uiDiff);
    }
};

/*
 * Stitches
 */

enum StitchesData
{
    NPC_WATCHER_CORWIN      = 1204,
    NPC_WATCHER_SARYS       = 1203,
    NPC_TOWN_CRIER          = 468,
    NPC_WATCHER_HUTCHINS    = 1001,
    NPC_WATCHER_BLOMBERG    = 1000,
    NPC_WATCHER_CUTFORD     = 1436,
    NPC_WATCHER_MERANT      = 1098,
    NPC_WATCHER_GELWIN      = 1099,
    NPC_WATCHER_SELKIN      = 1100,
    NPC_WATCHER_THAYER      = 1101,

    STITCHES_YELL_1         = 277,
    STITCHES_YELL_2         = 278,
    TOWNCRIER_YELL_1        = 89,
    TOWNCRIER_YELL_2        = 90,
    TOWNCRIER_YELL_3        = 91,
    TOWNCRIER_YELL_4        = 92,
    TOWNCRIER_YELL_5        = 93,
    CUTFORD_YELL            = 276,

    SPELL_AURA_OF_ROT       = 3106
};

struct Coords
{
    uint32 entry;
    float x, y, z, o;
};

static const Coords Watchman[] = 
{
    { NPC_WATCHER_HUTCHINS, -10912.09f, -394.11f, 41.11f, 5.93f },
    { NPC_WATCHER_BLOMBERG, -10909.53f, -397.48f, 41.14f, 5.93f },

    { NPC_WATCHER_CUTFORD,  -10910.27f, -519.03f, 52.99f, 5.93f },

    { NPC_WATCHER_SELKIN,   -10618.22f, -1185.36f, 28.58f, 5.93f },
    { NPC_WATCHER_GELWIN,   -10618.90f, -1182.15f, 28.57f, 5.93f },
    { NPC_WATCHER_MERANT,   -10616.64f, -1181.67f, 28.49f, 5.93f },
    { NPC_WATCHER_THAYER,   -10615.99f, -1184.56f, 28.46f, 5.93f },

    { NPC_WATCHER_SARYS,    -10574.31f, -1179.06f, 28.03f, 3.05f },
    { NPC_WATCHER_CORWIN,   -10575.13f, -1170.07f, 28.25f, 3.61f }
};

struct npc_stitchesAI : npc_escortAI
{
    explicit npc_stitchesAI(Creature* pCreature) : npc_escortAI(pCreature)
    {
        npc_stitchesAI::Reset();
    }

    ObjectGuidSet m_watchmenGuids;
    ObjectGuid m_townCrierGuid, m_sirraVonIndiGuide;
    uint32 m_uiAuraOfRotTimer;
    uint32 m_uiLaunchTimer;
    bool m_bLaunchChecked;

    void Reset() override
    {
        m_uiAuraOfRotTimer = 0;
        m_uiLaunchTimer = 10000;
        m_bLaunchChecked = false;
    }

    void JustDied(Unit* /*pKiller*/) override
    {
        auto pTownCrier = m_creature->GetMap()->GetCreature(m_townCrierGuid);
        if (pTownCrier && pTownCrier->IsAlive())
            pTownCrier->MonsterYellToZone(TOWNCRIER_YELL_5);

        DespawnWatchers();

        if (auto pSirra = m_creature->GetMap()->GetCreature(m_sirraVonIndiGuide))
        {
            if (auto pSirraAI = static_cast<npc_sirra_vonindiAI*>(pSirra->AI()))
                pSirraAI->StitchesDied();
        }
    }

    void KilledUnit(Unit* pUnit) override
    {
        if (pUnit && (pUnit->GetEntry() == NPC_WATCHER_SELKIN))
        {
            auto pTownCrier = m_creature->GetMap()->GetCreature(m_townCrierGuid);
            if (pTownCrier && pTownCrier->IsAlive())
                pTownCrier->MonsterYellToZone(TOWNCRIER_YELL_3);
        }
    }

    void DespawnWatchers()
    {
        for (const auto& guid : m_watchmenGuids)
        {
            if (auto pWatchman = m_creature->GetMap()->GetCreature(guid))
                pWatchman->DespawnOrUnsummon();
        }
        m_watchmenGuids.clear();
    }

    Creature* SummonWatchman(uint8 index) const
    {
        Creature* pWatchman = m_creature->SummonCreature(Watchman[index].entry,
            Watchman[index].x,
            Watchman[index].y,
            Watchman[index].z,
            Watchman[index].o, TEMPSUMMON_DEAD_DESPAWN, WEEK * IN_MILLISECONDS, true);
        if (pWatchman)
        {
            pWatchman->SetCorpseDelay(HOUR);
            pWatchman->SetRespawnDelay(WEEK);
        }
        return pWatchman;
    }

    void AddToFormation(Creature* pLeader, Creature* pAdd) const
    {
        if (!pLeader || !pAdd)
            return;

        pAdd->JoinCreatureGroup(pLeader, 4.0f, pLeader->GetAngle(pAdd) - (pAdd)->GetOrientation(),
            OPTION_FORMATION_MOVE | OPTION_AGGRO_TOGETHER | OPTION_EVADE_TOGETHER);
    }

    void JustSummoned(Creature* pSummoned) override
    {
        m_watchmenGuids.insert(pSummoned->GetObjectGuid());

        switch (pSummoned->GetEntry())
        {
            case NPC_WATCHER_HUTCHINS:
                pSummoned->SetWalk(false);
                pSummoned->GetMotionMaster()->MovePoint(0, -10905.52f, -374.1f, 39.88f, MOVE_PATHFINDING);
                pSummoned->SetCombatStartPosition(-10905.52f, -374.1f, 39.88f);
                pSummoned->SetHomePosition(-10905.52f, -374.1f, 39.88f, 0.0f); 
                break;
            case NPC_WATCHER_BLOMBERG:
                pSummoned->SetWalk(false);
                pSummoned->GetMotionMaster()->MovePoint(0, -10902.211914f, -375.488495f, 40.000954f, MOVE_PATHFINDING);
                pSummoned->SetCombatStartPosition(-10902.211914f, -375.488495f, 40.000954f);
                pSummoned->SetHomePosition(-10902.211914f, -375.488495f, 40.000954f, 0.0f);
                break;
            case NPC_WATCHER_SELKIN:
                if (auto pSummonedAI = static_cast<npc_watcher_selkinAI*>(pSummoned->AI()))
                    pSummonedAI->Start(true);
                break;
        }
    }

    void SummonedCreatureJustDied(Creature* pSummoned) override
    {
        m_watchmenGuids.erase(pSummoned->GetObjectGuid());
    }

    void WaypointReached(uint32 uiPoint) override
    {
        switch (uiPoint)
        {
            case 10:
            case 29:
                m_creature->MonsterYellToZone(STITCHES_YELL_1);
                break;
            case 30:
                {
                    auto pTownCrier = m_creature->GetMap()->GetCreature(m_townCrierGuid);
                    if (pTownCrier && pTownCrier->IsAlive())
                        pTownCrier->MonsterYellToZone(TOWNCRIER_YELL_1);
                }
                break;
            case 31:
                SummonWatchman(0);
                SummonWatchman(1);
                break;
            case 34:
                if (Creature* pCatford = m_creature->FindNearestCreature(NPC_WATCHER_CUTFORD, 300.0f))
                {
                    m_watchmenGuids.insert(pCatford->GetObjectGuid());
                    pCatford->SetWalk(false);
                    if (pCatford->GetDistance2d(m_creature) > 40.0f)
                    {
                        pCatford->GetMotionMaster()->MovePoint(0, -10904.632f, -425.087f, 42.189217f, MOVE_PATHFINDING);
                        pCatford->SetCombatStartPosition(-10904.632f, -425.087f, 42.189217f);
                        pCatford->SetHomePosition(-10904.632f, -425.087f, 42.189217f, 0.0f);
                    }
                    else
                        pCatford->AI()->AttackStart(m_creature);
                }
                break;
            case 35:
            {
                auto pTownCrier = m_creature->GetMap()->GetCreature(m_townCrierGuid);
                if (pTownCrier && pTownCrier->IsAlive())
                    pTownCrier->MonsterYellToZone(TOWNCRIER_YELL_2);
            }
            break;
            case 39:
            {
                auto pLeader = SummonWatchman(3);
                AddToFormation(pLeader, SummonWatchman(4));
                AddToFormation(pLeader, SummonWatchman(5));
                AddToFormation(pLeader, SummonWatchman(6));
                pLeader->SetWalk(false);             
            }
            break;
            case 61:
            {
                m_creature->MonsterYellToZone(STITCHES_YELL_1);
                SummonWatchman(7);
                SummonWatchman(8);
                auto pTownCrier = m_creature->GetMap()->GetCreature(m_townCrierGuid);
                if (pTownCrier && pTownCrier->IsAlive())
                    pTownCrier->MonsterYellToZone(TOWNCRIER_YELL_4);
            }
            break;
            case 65:
                m_creature->SetHomePosition(m_creature->GetPositionX(), m_creature->GetPositionY(), m_creature->GetPositionZ(), 1.64f);
                Stop();
                m_creature->GetMotionMaster()->MoveRandom();
                break;
        }
    }

    void Aggro(Unit* /*pWho*/) override
    {
        if (!urand(0, 3))
            m_creature->MonsterYell(STITCHES_YELL_2);
    }

    void UpdateEscortAI(uint32 const uiDiff) override
    {
        if (!m_bLaunchChecked)
        {
            if (m_uiLaunchTimer < uiDiff)
            {
                if (!HasEscortState(STATE_ESCORT_ESCORTING))
                {
                    sLog.Out(LOG_SCRIPTS, LOG_LVL_ERROR, "[Duskwood.Stitches] Emergency launch.");
                    Start();
                }

                m_bLaunchChecked = true;
            }
            else
                m_uiLaunchTimer -= uiDiff;            
        }

        if (!m_creature->SelectHostileTarget() || !m_creature->GetVictim())
            return;

        if (m_uiAuraOfRotTimer < uiDiff)
        {
            if (DoCastSpellIfCan(m_creature->GetVictim(), SPELL_AURA_OF_ROT) == CAST_OK)
                m_uiAuraOfRotTimer = 3000;
        }
        else
        {
            m_uiAuraOfRotTimer -= uiDiff;
            DoMeleeAttackIfReady();
        }  
    }
};


/*
 * Sirra Von'Indi
 */

bool npc_sirra_vonindiAI::SummonStitches()
{
    if (m_creature->GetMap()->GetCreature(m_stitchesGuid))
        return false;

    if (!m_bCanSummon)
        return false;

    if (auto pStitches = m_creature->SummonCreature(NPC_STITCHES, -10277.63f, 54.27f, 42.2f, 4.22f, TEMPSUMMON_DEAD_DESPAWN, 0, true))
    {
        m_bCanSummon = false;
        m_stitchesGuid = pStitches->GetObjectGuid();
        pStitches->SetObjectScale(2.0f);

        LaunchStitches(pStitches);
        return true;
    }

    return false;
}

void npc_sirra_vonindiAI::LaunchStitches(Creature* pStitches) const
{
    if (auto stitchesAI = static_cast<npc_stitchesAI*>(pStitches->AI()))
    {
        if (auto pTownCrier = m_creature->FindNearestCreature(NPC_TOWN_CRIER, 400.0f))
            stitchesAI->m_townCrierGuid = pTownCrier->GetObjectGuid();

        stitchesAI->m_sirraVonIndiGuide = m_creature->GetObjectGuid();

        stitchesAI->Start();
    }
    else
        sLog.Out(LOG_SCRIPTS, LOG_LVL_ERROR, "[Duskwood.Stitches] Failed to cast AI.");
}

CreatureAI* GetAI_npc_sirra_vonindi(Creature* pCreature)
{
    return new npc_sirra_vonindiAI(pCreature);
}

bool QuestRewarded_npc_sirra_vonindi(Player* pPlayer, Creature* pCreature, Quest const* pQuest)
{
    if (pQuest->GetQuestId() == QUEST_WAIT_FOR_SIRRA_TO_FINISH)
    {
        if (auto pCreatureAI = static_cast<npc_sirra_vonindiAI*>(pCreature->AI()))
            return !pCreatureAI->SummonStitches();
    }

    return false;
}

void AddSC_duskwood()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "npc_sirra_vonindi";
    newscript->GetAI = &GetAI_npc_sirra_vonindi;
    newscript->pQuestRewardedNPC = &QuestRewarded_npc_sirra_vonindi;
    newscript->RegisterSelf();

}
