// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "GameEventMgr.h"
#include "ObjectMgr.h"
#include <array>
#include <algorithm>
#include <cstdio>
#include <map>
#include <memory>

namespace mod_event_mirage_raceway
{


enum
{
    // Quests:
    QUEST_GOBLIN_TEST_RACE = 50310,
    QUEST_GNOME_TEST_RACE = 50312,
    QUEST_GOBLIN_REAL_RACE = 50311,
    QUEST_GNOME_REAL_RACE = 50313,
    QUEST_RACE_AGAINST_TIME = 50316,

    // Spells:
    SPELL_SALT_FLATS_RACE_SLOW = 6601,
    SPELL_SALT_FLATS_RACE_SPEED = 6600,
    SPELL_DAMAGE_CAR = 7084,
    SPELL_EXPLOSIVE_SHEEP_PASSIVE = 4051,
    SPELL_EXPLOSIVE_SHEEP = 4050,
    SPELL_BOMB = 5134,
    SPELL_GNOME_CAR = 50061,
    SPELL_GOBLIN_CAR = 50062,
    SPELL_ROOT_SELF = 20548,
    SPELL_SELF_EXPLOSION = 5162,

    // GameObjects:
    GO_CHECKPOINT = 1000039,

    // Races
    RACE_REAL = 1,
    RACE_TEST = 2,

    // Misc:
    ALREADY_REGISTERED_TXTID = 50212,
    MUSIC_RACE = 30215,
};

constexpr float SheepAcceptanceRadius = 4.4f;
constexpr float SheepAcceptanceRadiusSqr = SheepAcceptanceRadius * SheepAcceptanceRadius;

inline std::pair<uint32, uint32> GetQuestsForRace(uint32 raceId)
{
    switch (raceId)
    {
        case RACE_REAL:
            return { QUEST_GOBLIN_REAL_RACE, QUEST_GNOME_REAL_RACE };
        case RACE_TEST:
            return { QUEST_GOBLIN_TEST_RACE, QUEST_GNOME_TEST_RACE };
    }
    return {};
}

inline uint32 GetMountForRacer(Player* pPlayer, uint32 raceId)
{
    auto quests = GetQuestsForRace(raceId);

    if (pPlayer->GetQuestStatus(quests.first) == QUEST_STATUS_INCOMPLETE)
        return SPELL_GOBLIN_CAR;

    return SPELL_GNOME_CAR;
}

struct RaceCheckpoint
{
    uint32 Id;
    Position pos;
    Position camPos;
};

struct RaceCreature
{
    uint32 entry;
    Position pos;
    uint8 chance;
};

struct RaceGameobject
{
    uint32 entry;
    Position pos;
    uint8 chance;
};

static std::map<uint32 /*raceId*/, std::vector<RaceCheckpoint>> racesCheckpoints;
static std::map<uint32 /*raceId*/, std::vector< RaceCreature>> racesCreatures;
static std::map<uint32 /*raceId*/, std::vector< RaceGameobject>> racesGameobjects;

enum
{
    // Object data (index: value):
    DATA_RACE_RUNNING = 0,  // the manager: 1 while its race runs
    DATA_RACER = 2,         // the player: the race id while queued, RACER_BASE * race id + his marks while racing
    RACER_BASE = 1000,
    RACER_WINNER = 999,     // RACER_BASE * race id + RACER_WINNER: the race's winner, credited when it ends
};

constexpr float MaxStartDistance = 100.0f;

inline int32 RacingValue(uint32 raceId)
{
    return int32(RACER_BASE * raceId);
}

// The players on the map whose racer data is at least low and below high, in the map's order.
static std::vector<Player*> GetPlayersByRacerData(Map* pMap, int32 low, int32 high)
{
    std::vector<Player*> players;
    for (auto const& itr : pMap->GetPlayers())
    {
        if (Player* pPlayer = itr.getSource())
        {
            int32 const data = pPlayer->GetScriptData(DATA_RACER);
            if (data >= low && data < high)
                players.push_back(pPlayer);
        }
    }

    return players;
}

inline std::vector<Player*> GetQueue(Map* pMap, uint32 raceId)
{
    return GetPlayersByRacerData(pMap, int32(raceId), int32(raceId) + 1);
}

inline std::vector<Player*> GetRacers(Map* pMap, uint32 raceId)
{
    return GetPlayersByRacerData(pMap, RacingValue(raceId), RacingValue(raceId + 1));
}

// The racers of every race.
inline std::vector<Player*> GetAllRacers(Map* pMap)
{
    return GetPlayersByRacerData(pMap, RacingValue(RACE_REAL), RacingValue(RACE_TEST + 1));
}

struct go_race_checkpoint : public GameObjectAI
{
    explicit go_race_checkpoint(GameObject* pGo) : GameObjectAI(pGo)
    {
    }

    uint32 m_point = 0;
    uint32 m_raceId = 0; // 0: not summoned by a race manager (a world spawn), left alone
    ObjectGuidSet m_marked;

    void UpdateAI(uint32 const uiDiff) override
    {
        if (!m_raceId)
        {
            GameObjectAI::UpdateAI(uiDiff);
            return;
        }

        std::vector<Player*> const racers = GetRacers(me->GetMap(), m_raceId);
        if (racers.empty())
        {
            // printf("Remove point %u\n", m_point);
            me->AddObjectToRemoveList();
            return;
        }

        for (Player* pRacer : racers)
        {
            if (pRacer->IsWithinDist(me, 15.0f) &&
                m_marked.find(pRacer->GetObjectGuid()) == m_marked.end())
            {
                printf("%s reaches point %u\n", pRacer->GetName(), m_point);
                me->DestroyForPlayer(pRacer);
                m_marked.insert(pRacer->GetObjectGuid());
                pRacer->SetScriptData(DATA_RACER, pRacer->GetScriptData(DATA_RACER) + 1);
            }
        }

        GameObjectAI::UpdateAI(uiDiff);
    }
};

GameObjectAI* GetAI_go_race_checkpoint(GameObject* gameobject)
{
    return new go_race_checkpoint(gameobject);
}

struct npc_race_manager : public ScriptedAI
{
    npc_race_manager(Creature* InCreature, uint32 raceId, uint32 requiredPlayers) : ScriptedAI(InCreature)
    {
        m_raceId = raceId;
        m_requiredPlayers = requiredPlayers;
        LoadRacesFromDb();
    }

    uint32 m_raceId = 0;
    uint32 m_requiredPlayers = 2;

    void LoadRacesFromDb()
    {
        racesCheckpoints[m_raceId].clear();
        racesCreatures[m_raceId].clear();
        racesGameobjects[m_raceId].clear();

        // load waypoints
        std::unique_ptr<QueryResult> raceData = WorldDatabase.PQuery("SELECT `raceid`, `id`, `positionx`, `positiony`, `positionz`, `cameraposx`, `cameraposy`, `cameraposz`"
            "FROM `miraclerace_checkpoint` WHERE `raceid` = %u ORDER BY `id` ASC", m_raceId);

        if (raceData == nullptr)
        {
            sLog.outError("Can't initialize race data");
            return;
        }

        Field* fields = raceData->Fetch();
        do
        {
            uint32 raceId = fields[0].GetUInt32();

            uint32 id = fields[1].GetUInt32();
            float PosX = fields[2].GetFloat();
            float PosY = fields[3].GetFloat();
            float PosZ = fields[4].GetFloat();
            float CameraPosX = fields[5].GetFloat();
            float CameraPosY = fields[6].GetFloat();
            float CameraPosZ = fields[7].GetFloat();
            Position Pos(PosX, PosY, PosZ, 0.0f);
            Position CameraPos(CameraPosX, CameraPosY, CameraPosZ, 0.0f);

            racesCheckpoints[raceId].emplace_back(RaceCheckpoint{ id , Pos, CameraPos });
        } while (raceData->NextRow());

        raceData.reset();

        // load creatures
        raceData = WorldDatabase.PQuery("SELECT `raceid`, `entry`, `chance`, `positionx`, `positiony`, `positionz`"
            "FROM `miraclerace_creaturespool` WHERE `raceid` = %u", m_raceId);

        if (raceData != nullptr)
        {
            fields = raceData->Fetch();

            do
            {
                uint32 raceId = fields[0].GetUInt32();
                uint32 entry = fields[1].GetUInt32();
                uint32 chance = fields[2].GetUInt32();
                chance = std::min(chance, 100u);
                float PosX = fields[3].GetFloat();
                float PosY = fields[4].GetFloat();
                float PosZ = fields[5].GetFloat();
                Position pos(PosX, PosY, PosZ, 0.0f);

                racesCreatures[raceId].emplace_back(RaceCreature{ entry, pos, uint8(chance) });
            } while (raceData->NextRow());
        }

        raceData.reset();

        // load gameobjects
        raceData = WorldDatabase.PQuery("SELECT `raceid`, `entry`, `chance`, `positionx`, `positiony`, `positionz`"
            "FROM `miraclerace_gameobject` WHERE `raceid` = %u", m_raceId);

        if (raceData != nullptr)
        {
            fields = raceData->Fetch();

            do
            {
                uint32 raceId = fields[0].GetUInt32();
                uint32 entry = fields[1].GetUInt32();
                uint32 chance = fields[2].GetUInt32();
                chance = std::min(chance, 100u);
                float PosX = fields[3].GetFloat();
                float PosY = fields[4].GetFloat();
                float PosZ = fields[5].GetFloat();
                Position pos(PosX, PosY, PosZ, 0.0f);

                racesGameobjects[raceId].emplace_back(RaceGameobject{ entry, pos, uint8(chance) });
            } while (raceData->NextRow());
        }

        raceData.reset();
    }

    uint32 m_countdownTimer = 0;
    uint32 m_countdownCount = 0;
    ObjectGuidSet m_starters;

    void Reset() override
    {
    }

    void SpawnRaceObjects(uint32 raceId)
    {
        for (uint32 i = 1; i < racesCheckpoints[raceId].size(); i++)
        {
            RaceCheckpoint const& point = racesCheckpoints[raceId][i];
            if (GameObject* pGo = m_creature->SummonGameObject(GO_CHECKPOINT, point.pos.x, point.pos.y, point.pos.z, point.pos.o))
            {
                if (go_race_checkpoint* pAI = dynamic_cast<go_race_checkpoint*>(pGo->AI()))
                {
                    pAI->m_point = i;
                    pAI->m_raceId = raceId;
                }
            }
        }

        for (auto const& itr : racesCreatures[raceId])
        {
            if (roll_chance_u(itr.chance))
            {
                m_creature->SummonCreature(itr.entry, itr.pos.x, itr.pos.y, itr.pos.z, itr.pos.o, TEMPSUMMON_TIMED_COMBAT_OR_CORPSE_DESPAWN, 300000, true);
            }
        }

        for (auto const& itr : racesGameobjects[raceId])
        {
            if (roll_chance_u(itr.chance))
            {
                m_creature->SummonGameObject(itr.entry, itr.pos.x, itr.pos.y, itr.pos.z, itr.pos.o);
            }
        }
    }

    void StartRace()
    {
        m_creature->SetScriptData(DATA_RACE_RUNNING, 1);
        m_creature->SetActiveObjectState(true);
        m_countdownCount = 0;
        m_starters.clear();

        RaceCheckpoint const& startPoint = racesCheckpoints[m_raceId][0];
        uint32 count = 1;
        for (Player* pRacer : GetQueue(m_creature->GetMap(), m_raceId))
        {
            pRacer->CombatStop(true);
            pRacer->RemoveSpellsCausingAura(SPELL_AURA_MOUNTED);
            pRacer->RemoveSpellsCausingAura(SPELL_AURA_TRANSFORM);
            pRacer->NearLandTo(startPoint.pos.x, startPoint.pos.y + (count % 2 != 0 ? 2 : -2), startPoint.pos.z, M_PI_F * m_raceId);
            pRacer->CastSpell(pRacer, GetMountForRacer(pRacer, m_raceId), true);
            pRacer->AddAura(SPELL_ROOT_SELF);
            pRacer->GetSession()->SendAreaTriggerMessage("THREE");
            pRacer->PlayDirectMusic(MUSIC_RACE);
            pRacer->SetScriptData(DATA_RACER, RacingValue(m_raceId));
            m_starters.insert(pRacer->GetObjectGuid());
            count++;
        }

        SpawnRaceObjects(m_raceId);
        m_countdownTimer = 3000;
    }

    void EndRace()
    {
        m_creature->MonsterYell("The race has ended!");

        auto quests = GetQuestsForRace(m_raceId);
        for (Player* pRacer : GetRacers(m_creature->GetMap(), m_raceId))
        {
            // Only the winner is credited, and only for his own team's quest
            if (pRacer->GetScriptData(DATA_RACER) == RacingValue(m_raceId) + RACER_WINNER)
                pRacer->AreaExploredOrEventHappens(GetMountForRacer(pRacer, m_raceId) == SPELL_GOBLIN_CAR ? quests.first : quests.second);

            pRacer->RemoveAurasDueToSpell(SPELL_GNOME_CAR);
            pRacer->RemoveAurasDueToSpell(SPELL_GOBLIN_CAR);
            pRacer->RemoveAurasDueToSpell(SPELL_ROOT_SELF);
            pRacer->SetScriptData(DATA_RACER, 0);
        }

        m_starters.clear();
        m_creature->SetScriptData(DATA_RACE_RUNNING, 0);
        m_creature->SetActiveObjectState(false);
    }

    void UpdateAI(uint32 const uiDiff) override
    {
        // Check if we can start a race
        if (!m_creature->GetScriptData(DATA_RACE_RUNNING))
        {
            if (GetQueue(m_creature->GetMap(), m_raceId).size() >= m_requiredPlayers)
            {
                // The dead, the flying and the far leave the queue
                for (Player* pPlayer : GetQueue(m_creature->GetMap(), m_raceId))
                {
                    if (!pPlayer->IsAlive() ||
                        pPlayer->GetMotionMaster()->GetCurrentMovementGeneratorType() == FLIGHT_MOTION_TYPE ||
                        !pPlayer->IsWithinDist(m_creature, MaxStartDistance))
                        pPlayer->SetScriptData(DATA_RACER, 0);
                }

                if (GetQueue(m_creature->GetMap(), m_raceId).size() >= m_requiredPlayers)
                    StartRace();
            }
        }
        else
        {
            // A racer who left the map ends the race
            for (auto const& guid : m_starters)
            {
                if (!m_creature->GetMap()->GetPlayer(guid))
                {
                    EndRace();
                    return;
                }
            }

            std::vector<Player*> const racers = GetRacers(m_creature->GetMap(), m_raceId);

            for (Player* pRacer : racers)
            {
                if (!pRacer->IsAlive())
                {
                    EndRace();
                    return;
                }

                if (!pRacer->HasAura(SPELL_GNOME_CAR) && !pRacer->HasAura(SPELL_GOBLIN_CAR))
                {
                    m_creature->MonsterYell("$n cancelled the race!", 0, pRacer);
                    EndRace();
                    return;
                }
            }

            if (m_countdownTimer)
            {
                if (m_countdownTimer < uiDiff)
                    m_countdownTimer = 0;
                else
                    m_countdownTimer -= uiDiff;

                switch (m_countdownCount)
                {
                    case 0:
                    {
                        if (m_countdownTimer <= 2000)
                        {
                            for (Player* pRacer : racers)
                                pRacer->GetSession()->SendAreaTriggerMessage("TWO");
                            m_countdownCount++;
                        }
                        break;
                    }
                    case 1:
                    {
                        if (m_countdownTimer <= 1000)
                        {
                            for (Player* pRacer : racers)
                                pRacer->GetSession()->SendAreaTriggerMessage("ONE");
                            m_countdownCount++;
                        }
                        break;
                    }
                    case 2:
                    {
                        if (m_countdownTimer <= 0)
                        {
                            for (Player* pRacer : racers)
                                pRacer->GetSession()->SendAreaTriggerMessage("THE RACE HAS BEGUN");
                            m_countdownCount++;
                        }
                        break;
                    }
                }
            }

            // A racer with every checkpoint marked wins
            int32 const finish = RacingValue(m_raceId) + int32(racesCheckpoints[m_raceId].size()) - 1;
            bool hasWinner = false;
            for (Player* pRacer : racers)
            {
                if (pRacer->GetScriptData(DATA_RACER) == finish)
                {
                    hasWinner = true;
                    m_creature->MonsterYell("$n has won the race!", 0, pRacer);
                    pRacer->AreaExploredOrEventHappens(QUEST_RACE_AGAINST_TIME);
                    pRacer->SetScriptData(DATA_RACER, RacingValue(m_raceId) + RACER_WINNER);
                }
            }

            if (hasWinner)
                EndRace();
        }

        ScriptedAI::UpdateAI(uiDiff);
    }

};

struct go_speed_up : public GameObjectAI
{
    explicit go_speed_up(GameObject* pGo) : GameObjectAI(pGo)
    {
    }

    void UpdateAI(uint32 const uiDiff) override
    {
        std::vector<Player*> const racers = GetAllRacers(me->GetMap());
        if (racers.empty())
        {
            me->AddObjectToRemoveList();
            return;
        }

        for (Player* pRacer : racers)
        {
            if (pRacer->IsWithinDist(me, 5.0f))
            {
                pRacer->CastSpell(pRacer, SPELL_SALT_FLATS_RACE_SPEED, true);
                me->DestroyForPlayer(pRacer);
            }
        }

        GameObjectAI::UpdateAI(uiDiff);
    }
};

#define INVISIBLE_TRIGGER_ID 14495

struct npc_race_sheep : public ScriptedAI
{
    npc_race_sheep(Creature* InCreature) : ScriptedAI(InCreature) {}

    void Reset() override
    {
        m_creature->EnableMoveInLosEvent();
    }

    void UpdateAI(const uint32 deltaTime) override
    {
        std::vector<Player*> const racers = GetAllRacers(me->GetMap());
        if (racers.empty())
        {
            me->DespawnOrUnsummon();
            return;
        }

        for (Player* pRacer : racers)
        {
            if (pRacer->IsWithinDist(me, 3.0f))
            {
                if (!pRacer->HasAura(4079)) // Cloaking
                {
                    pRacer->AddAura(SPELL_SALT_FLATS_RACE_SLOW);

                    me->CastSpell(me->GetPositionX(), me->GetPositionY(), me->GetPositionZ(), SPELL_SELF_EXPLOSION, true);
                    me->DespawnOrUnsummon(1000);
                    return;
                }
            }
        }

        ScriptedAI::UpdateAI(deltaTime);
    }
};

// The controller hangs below the player it was told to follow. Nothing in the world data or in any script tells it one.
struct npc_car_controller : public ScriptedAI
{
    npc_car_controller(Creature* InCreature) : ScriptedAI(InCreature)
    {
        Reset();
    }

    ObjectGuid targetGuid;

    uint32 BackTimer;
    static constexpr uint32 TickInterval = 3 * IN_MILLISECONDS;

    void UpdateAI(const uint32 delta) override
    {
        if (BackTimer < delta)
        {
            BackTimer = TickInterval;

            if (!targetGuid.IsEmpty())
            {
                // only a player on the controller's own map: a near teleport cannot take it to another one
                if (Player* pl = me->GetMap()->GetPlayer(targetGuid))
                {
                    me->NearTeleportTo(pl->GetPositionX(), pl->GetPositionY(), pl->GetPositionZ() - 7.0f, 0.0f);
                }
            }
        }
        else
        {
            BackTimer -= delta;
        }
    }

    void Reset() override
    {
        BackTimer = TickInterval;
    }

    void InformGuid(ObjectGuid playerGuid, uint32 = 0) override
    {
        targetGuid = playerGuid;
    }
};

struct npc_landing_siteAI : public ScriptedAI
{
    npc_landing_siteAI(Creature* c) : ScriptedAI(c)
    {
        Reset();
    }

    void Reset() override
    {
        m_creature->EnableMoveInLosEvent();
    }

    void MoveInLineOfSight(Unit* pWho) override
    {
        if (pWho && pWho->IsPlayer())
        {
            if (Player* player = pWho->ToPlayer())
            {
                if (m_creature->IsWithinDistInMap(pWho, 200.0F) && pWho->GetMountID() == 18510 && !pWho->HasAura(130))
                {
                    me->MonsterSay("Ugh, another one\xE2\x80\xA6 Welcome to tha Mirage Raceway, $N!", 0U, pWho);
                    me->MonsterWhisper("Ya go ahead and talk to Jizzle Grikbot or Gregor Fizzwuzz ta git ya on track in all manner of meanings.", pWho);
                    me->HandleEmoteCommand(EMOTE_ONESHOT_SALUTE);
                }
            }
        }
    }
};

GameObjectAI* GetAI_go_speed_up(GameObject* gameobject)
{
    return new go_speed_up(gameobject);
}

CreatureAI* GetAI_npc_race_sheep(Creature* creature)
{
    return new npc_race_sheep(creature);
}

CreatureAI* GetAI_npc_car_controller(Creature* creature)
{
    return new npc_car_controller(creature);
}

CreatureAI* GetAI_npc_landing_site(Creature* creature)
{
    return new npc_landing_siteAI(creature);
}

CreatureAI* GetAI_npc_daisy(Creature* creature)
{
    return new npc_race_manager(creature, RACE_REAL, 2);
}

CreatureAI* GetAI_npc_dolores_say(Creature* creature)
{
    return new npc_race_manager(creature, RACE_TEST, 1);
}

void AddSC_mirage_raceway()
{
    Script *newscript;

    newscript = new Script;
    newscript->Name = "npc_daisy";
    newscript->GetAI = &GetAI_npc_daisy;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "npc_dolores";
    newscript->GetAI = &GetAI_npc_dolores_say;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "go_speed_up";
    newscript->GOGetAI = &GetAI_go_speed_up;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "go_race_checkpoint";
    newscript->GOGetAI = &GetAI_go_race_checkpoint;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "npc_race_sheep";
    newscript->GetAI = GetAI_npc_race_sheep;
    newscript->RegisterSelf();
}

// The scripts no rows can say: registered whatever the C++ switch says.
void AddSC_mirage_raceway_without_rows()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "npc_car_controller";
    newscript->GetAI = &GetAI_npc_car_controller;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "npc_landing_site";
    newscript->GetAI = &GetAI_npc_landing_site;
    newscript->RegisterSelf();
}

} // namespace mod_event_mirage_raceway
