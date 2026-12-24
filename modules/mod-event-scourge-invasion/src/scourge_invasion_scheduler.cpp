// SPDX-License-Identifier: GPL-2.0-or-later
// The Scourge Invasion scheduler: two necropolis attacks on two zones at a time, the zone counters and their world states.
#include "scriptPCH.h"
#include "GameEventMgr.h"
#include "scourge_invasion_ids.h"
#include "events/event_naxxramas.h"
#include "MapManager.h"
#include "MapPersistentStateMgr.h"
#include "GridSearchers.h"
#include <chrono>
#include <random>

namespace mod_event_scourge_invasion
{

struct ScourgeInvasionEvent : WorldEvent
{
    ScourgeInvasionEvent();

    void Update() override;
    void Enable() override;
    void Disable() override;
    uint32 GetNextUpdateDelay() override;

private:
    struct InvasionXYZ {
        InvasionXYZ(float x, float y, float z)
            : x(x), y(y), z(z) {}
        float x, y, z;
    };

    struct InvasionNecropolis {
        InvasionNecropolis(float x, float y, float z, float o)
            : x(x), y(y), z(z), o(o) {}
        float x, y, z, o;
        std::vector<InvasionXYZ> shards;

        ObjectGuid relayGuid;
    };

    struct InvasionZone
    {
        uint32 map;
        uint32 zoneId;
        uint32 remainingVar;
        std::vector<InvasionNecropolis> points;
    };

    bool invasion1Loaded;
    bool invasion2Loaded;

    void HandleActiveZone(uint32 attackTimeVar, uint32 attackZoneVar, uint32 remainingVar, time_t now, uint32 zoneId);

    bool OnEnable(uint32 attackZoneVar, uint32 attackTimeVar);

    void StartNewInvasionIfTime(uint32 timeVariable, uint32 zoneVariable);
    bool ResumeInvasion(uint32 zoneId);
    bool SummonNecropolis(Map* pMap, InvasionNecropolis& point);

    Map* GetMap(uint32 mapId, const InvasionNecropolis& invZone);
    bool isValidZoneId(uint32 zoneId);
    InvasionZone* GetZone(uint32 zoneId);
    uint32 GetNewRandomZone(uint32 curr1, uint32 curr2);

    void UpdateWorldState();

    std::vector<InvasionZone> invasionPoints;
    int previousRemainingCounts[6];
};

ScourgeInvasionEvent::ScourgeInvasionEvent()
    :WorldEvent(GAME_EVENT_SCOURGE_INVASION),
    invasion1Loaded(false),
    invasion2Loaded(false)
{
    memset(&previousRemainingCounts[0], -1, sizeof(int) * 6);

    // At start up
    sObjectMgr.InitSavedVariable(VARIABLE_NAXX_ATTACK_TIME1, time(nullptr));
    sObjectMgr.InitSavedVariable(VARIABLE_NAXX_ATTACK_TIME2, time(nullptr));

    sObjectMgr.InitSavedVariable(VARIABLE_NAXX_ATTACK_ZONE1, ZONEID_TANARIS);
    sObjectMgr.InitSavedVariable(VARIABLE_NAXX_ATTACK_ZONE2, ZONEID_BLASTED_LANDS);

    sObjectMgr.InitSavedVariable(VARIABLE_NAXX_ATTACK_COUNT, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_NAXX_ELITE_ID, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_NAXX_ELITE_PYLON, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_NAXX_ELITE_SPAWNTIME, 0);

    sObjectMgr.InitSavedVariable(VARIABLE_SI_AZSHARA_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_BLASTED_LANDS_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_BURNING_STEPPES_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_TANARIS_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_WINTERSPRING_REMAINING, 0);

    InvasionZone winterspring;
    {
        winterspring.map = 1;
        winterspring.zoneId = 618;
        winterspring.remainingVar = VARIABLE_SI_WINTERSPRING_REMAINING;
        InvasionNecropolis winterspring_south(6239.81f, -4686.73f, 836.33f, 4.54077f);
        winterspring_south.shards.emplace_back(InvasionXYZ(6103.85f, -4866.65f, 751.32f));

        InvasionNecropolis winterspring_west(6556.0f, -3543.0f, 802.0f, 4.98462f);
        winterspring_west.shards.emplace_back(InvasionXYZ(6713.51f, -3469.41f, 677.56f));

        InvasionNecropolis winterspring_north(7719.0f, -3986.0f, 800.0f, 0.418224f);
        winterspring_north.shards.emplace_back(InvasionXYZ(7923.70f, -3876.93f, 695.59f));

        winterspring.points.push_back(winterspring_south);
        winterspring.points.push_back(winterspring_west);
        winterspring.points.push_back(winterspring_north);
    }

    InvasionZone tanaris;
    {
        tanaris.map = 1;
        tanaris.zoneId = 440;
        tanaris.remainingVar = VARIABLE_SI_TANARIS_REMAINING;
        InvasionNecropolis tanaris_north(-7340.0f, -3650.0f, 80.0f, 1.06578f);
        tanaris_north.shards.emplace_back(InvasionXYZ(-7303.60f, -3955.87f, 11.22f));
        tanaris_north.shards.emplace_back(InvasionXYZ(-7433.11f, -3775.77f, 11.00f));
        tanaris_north.shards.emplace_back(InvasionXYZ(-7256.72f, -3560.59f, 11.01f));

        InvasionNecropolis tanaris_se(-8371.75f, -3905.45f, 89.935f, 2.56196f);
        tanaris_se.shards.emplace_back(InvasionXYZ(-8221.29f, -3856.80f, 12.70f));
        tanaris_se.shards.emplace_back(InvasionXYZ(-8490.22f, -3978.88f, 22.50f));
        tanaris_se.shards.emplace_back(InvasionXYZ(-8337.22f, -4042.02f, 9.60f));

        InvasionNecropolis tanaris_sw(-8634.0f, -2457.0f, 110.0f, 3.98353f);
        tanaris_sw.shards.emplace_back(InvasionXYZ(-8804.99f, -2568.08f, 12.13f));
        tanaris_sw.shards.emplace_back(InvasionXYZ(-8434.97f, -2308.05f, 22.07f));
        tanaris_sw.shards.emplace_back(InvasionXYZ(-8503.57f, -2652.94f, 35.16f));
        
        tanaris.points.push_back(tanaris_north);
        tanaris.points.push_back(tanaris_se);
        tanaris.points.push_back(tanaris_sw);
    }

    InvasionZone azshara;
    {
        azshara.map = 1;
        azshara.zoneId = 16;
        azshara.remainingVar = VARIABLE_SI_AZSHARA_REMAINING;
        InvasionNecropolis azshara_west(3312.67f, -4222.19f, 189.273f, 4.46068f);
        azshara_west.shards.emplace_back(InvasionXYZ(3301.32f, -4412.29f, 106.27f));
        azshara_west.shards.emplace_back(InvasionXYZ(3597.53f, -4130.86f, 103.94f));
        azshara_west.shards.emplace_back(InvasionXYZ(3012.86f, -4129.63f, 101.63f));

        InvasionNecropolis azshara_east(3476.38f, -5894.99f, 65.3272f, 3.13728f);
        azshara_east.shards.emplace_back(InvasionXYZ(3493.62f, -5714.52f, 6.25f));
        
        azshara.points.push_back(azshara_west);
        azshara.points.push_back(azshara_east);
    }

    InvasionZone blasted_lands;
    {
        blasted_lands.map = 0;
        blasted_lands.zoneId = 4;
        blasted_lands.remainingVar = VARIABLE_SI_BLASTED_LANDS_REMAINING;
        InvasionNecropolis west(-11165.0f, -2754.0f, 184.0f, 3.7687f);
        west.shards.emplace_back(InvasionXYZ(-11023.10f, -2783.82f, 4.45f));
        west.shards.emplace_back(InvasionXYZ(-11209.70f, -2996.59f, 3.60f));
        west.shards.emplace_back(InvasionXYZ(-11392.05f, -2828.37f, -2.26f));

        InvasionNecropolis east(-11405.4f, -3309.0f, 109.0f, 5.54368f);
        east.shards.emplace_back(InvasionXYZ(-11524.50f, -3283.21f, 8.67f));
        east.shards.emplace_back(InvasionXYZ(-11212.70f, -3350.82f, 5.10f));
        east.shards.emplace_back(InvasionXYZ(-11255.01f, -3141.52f, 3.42f));

        blasted_lands.points.push_back(west);
        blasted_lands.points.push_back(east);
    }

    InvasionZone epl;
    {
        epl.map = 0;
        epl.zoneId = 139;
        epl.remainingVar = VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING;
        InvasionNecropolis east(2137.01f, -4965.35f, 155.75f, 5.45317f);
        east.shards.emplace_back(InvasionXYZ(2074.32f, -5136.34f, 82.55f));
        east.shards.emplace_back(InvasionXYZ(2340.41f, -4965.81f, 70.44f));
        east.shards.emplace_back(InvasionXYZ(1974.08f, -4731.53f, 98.30f));

        InvasionNecropolis west(1862.4f, -2973.06f, 139.255f, 2.49221f);
        west.shards.emplace_back(InvasionXYZ(1727.18f, -3000.94f, 74.75f));
        west.shards.emplace_back(InvasionXYZ(1844.59f, -2841.12f, 78.61f));
        west.shards.emplace_back(InvasionXYZ(1931.41f, -3108.38f, 87.80f));

        epl.points.push_back(east);
        epl.points.push_back(west);
    }

    InvasionZone burning_steppes;
    {
        burning_steppes.map = 0;
        burning_steppes.zoneId = 46;
        burning_steppes.remainingVar = VARIABLE_SI_BURNING_STEPPES_REMAINING;
        InvasionNecropolis west(-8164.61f, -1080.49f, 214.897f, 3.19532f);
        west.shards.emplace_back(InvasionXYZ(-8361.96f, -1229.09f, 189.17f));
        west.shards.emplace_back(InvasionXYZ(-7976.42f, -980.56f, 130.40f));
        west.shards.emplace_back(InvasionXYZ(-8406.90f, -987.45f, 190.22f));

        InvasionNecropolis east(-7768.16f, -2474.53f, 208.228f, 5.58291f);
        east.shards.emplace_back(InvasionXYZ(-7698.81f, -2245.05f, 140.10f));
        east.shards.emplace_back(InvasionXYZ(-7573.12f, -2594.49f, 138.48f));
        east.shards.emplace_back(InvasionXYZ(-7978.83f, -2389.21f, 123.36f));
        
        burning_steppes.points.push_back(west);
        burning_steppes.points.push_back(east);
    }

    invasionPoints.push_back(winterspring);
    invasionPoints.push_back(tanaris);
    invasionPoints.push_back(azshara);
    invasionPoints.push_back(blasted_lands);
    invasionPoints.push_back(epl);
    invasionPoints.push_back(burning_steppes);
}

void ScourgeInvasionEvent::Update()
{
    if (!sGameEventMgr.IsActiveEvent(GAME_EVENT_SCOURGE_INVASION))
        sGameEventMgr.StartEvent(GAME_EVENT_SCOURGE_INVASION, true);

    uint32 current1 = sObjectMgr.GetSavedVariable(VARIABLE_NAXX_ATTACK_ZONE1);
    uint32 current2 = sObjectMgr.GetSavedVariable(VARIABLE_NAXX_ATTACK_ZONE2);
    
    if (!invasion1Loaded)
        invasion1Loaded = OnEnable(VARIABLE_NAXX_ATTACK_ZONE1, VARIABLE_NAXX_ATTACK_TIME1);

    if(!invasion2Loaded)
        invasion2Loaded = OnEnable(VARIABLE_NAXX_ATTACK_ZONE2, VARIABLE_NAXX_ATTACK_TIME2);

    // Waiting until both invasions have been loaded. OnEnable will return true
    // if no invasions are supposed to be started, so this will only be the case if any of the 
    // maps required for a current invasionZone were not yet loaded
    if (!invasion1Loaded || !invasion2Loaded)
        return;

    time_t now = time(nullptr);

    for (auto& invasionPoint : invasionPoints)
    {
        uint32 numNecrosAlive = 0;
        for (auto& point : invasionPoint.points)
        {
            Map* mapPtr = GetMap(invasionPoint.map, point);
            if (!mapPtr)
            {
                sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::Update no map for zone %d", invasionPoint.map);
                continue;
            }

            Creature* pRelay = mapPtr->GetCreature(point.relayGuid);
            if (!pRelay)
                point.relayGuid = 0;
            else
                ++numNecrosAlive;
        }


        // If this is an active invasion zone, and there are no necropolises alive,
        // we initialize the cooldown variable which will make a new zone active at
        // now + NECROPOLIS_ATTACK_TIMER
        if (numNecrosAlive == 0 && invasionPoint.zoneId == current1)
        {
            HandleActiveZone(VARIABLE_NAXX_ATTACK_TIME1, VARIABLE_NAXX_ATTACK_ZONE1, invasionPoint.remainingVar, now, invasionPoint.zoneId);
        }
        else if (numNecrosAlive == 0 && invasionPoint.zoneId == current2)
        {
            HandleActiveZone(VARIABLE_NAXX_ATTACK_TIME2, VARIABLE_NAXX_ATTACK_ZONE2, invasionPoint.remainingVar, now, invasionPoint.zoneId);
        }

        sObjectMgr.SetSavedVariable(invasionPoint.remainingVar, numNecrosAlive, true);
    }
       
    UpdateWorldState();
}

uint32 ScourgeInvasionEvent::GetNextUpdateDelay()
{
    return 20;
}

void ScourgeInvasionEvent::Enable()
{
    invasion1Loaded = OnEnable(VARIABLE_NAXX_ATTACK_ZONE1, VARIABLE_NAXX_ATTACK_TIME1);
    invasion2Loaded = OnEnable(VARIABLE_NAXX_ATTACK_ZONE2, VARIABLE_NAXX_ATTACK_TIME2);

    UpdateWorldState();
}

void ScourgeInvasionEvent::Disable()
{
    for (InvasionZone& zone : invasionPoints)
    {
        for (InvasionNecropolis& necro : zone.points)
        {
            if (!necro.relayGuid)
                continue;
            Map* pMap = GetMap(zone.map, necro);
            if (!pMap)
                continue;

            Creature* pRelay = pMap->GetCreature(necro.relayGuid);
            if (!pRelay)
                continue;
            std::list<Creature*> shardList;
            GetCreatureListWithEntryInGrid(shardList, pRelay, { NPC_NECROTIC_SHARD, NPC_DAMAGED_NECROTIC_SHARD }, 400.0f);
            for (Creature* pShard : shardList)
                pShard->DeleteLater();
            std::list<GameObject*> necropolisList;
            GetGameObjectListWithEntryInGrid(necropolisList, pRelay, GOBJ_NECROPOLIS, 100.0f);
            for (GameObject* pNecro : necropolisList)
                pNecro->DeleteLater();
            
            // Getting list of relays as well, in case there's been some double enable/disabling going on 
            // and we have more than one relay alive
            std::list<Creature*> relayList;
            GetCreatureListWithEntryInGrid(relayList, pRelay, NPC_NECROPOLIS_RELAY, 100.0f);
            for (Creature* p2Relay : relayList)
                p2Relay->DeleteLater();
            
            necro.relayGuid = 0;
        }
    }
    
    sObjectMgr.SetSavedVariable(VARIABLE_NAXX_ATTACK_TIME1, time(nullptr), true);
    sObjectMgr.SetSavedVariable(VARIABLE_NAXX_ATTACK_TIME2, time(nullptr), true);

    sObjectMgr.SetSavedVariable(VARIABLE_SI_AZSHARA_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_BLASTED_LANDS_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_BURNING_STEPPES_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_TANARIS_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_WINTERSPRING_REMAINING, 0, true);

    UpdateWorldState();
}

Map * ScourgeInvasionEvent::GetMap(uint32 mapId, const InvasionNecropolis & invZone)
{
    uint32 instId = sMapMgr.GetContinentInstanceId(mapId, invZone.x, invZone.y);
    Map* pMap = sMapMgr.FindMap(mapId, instId);
    if(!pMap)
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::GetMap found no map with mapId %d, x: %d, y: %d", mapId, invZone.x, invZone.y);
    return pMap;
}

void ScourgeInvasionEvent::HandleActiveZone(uint32 attackTimeVar, uint32 attackZoneVar, uint32 remainingVar, time_t now, uint32 zoneId)
{
    uint32 t = sObjectMgr.GetSavedVariable(attackTimeVar);
    // if this zone remaining var is already 0, it means we are waiting for the time to start a new event
    if (sObjectMgr.GetSavedVariable(remainingVar) == 0)
    {
        StartNewInvasionIfTime(attackTimeVar, attackZoneVar);
    }
    // if previous remaining variable for this zone was not already 0, and the timer for next
    // attack is less than now, its time to set it for next attack
    else if (t < now)
    {
        time_t next_attack = now + NECROPOLIS_ATTACK_TIMER;
        time_t timeToNextAttack = next_attack - now;
        sObjectMgr.SetSavedVariable(attackTimeVar, now + NECROPOLIS_ATTACK_TIMER, true);
        sObjectMgr.SetSavedVariable(VARIABLE_NAXX_ATTACK_COUNT, sObjectMgr.GetSavedVariable(VARIABLE_NAXX_ATTACK_COUNT) + 1, true);

        sLog.outBasic("[Scourge Invasion Event] zone %d cleared, next invasion starting in %d minutes", zoneId, uint32(timeToNextAttack/60));
        sLog.outBasic("[Scourge Invasion Event] %d victories", sObjectMgr.GetSavedVariable(VARIABLE_NAXX_ATTACK_COUNT));
    }
}

// Will return false if we were supposed to resume an invasion, but ResumeInvasion() returned false.
// In all other cases returns true
bool ScourgeInvasionEvent::OnEnable(uint32 attackZoneVar, uint32 attackTimeVar)
{
    uint32 current1 = sObjectMgr.GetSavedVariable(attackZoneVar);

    if (!isValidZoneId(current1))
    {
        // if the stored attackzone variable is not valid, we make sure a new attack is started
        sObjectMgr.SetSavedVariable(attackTimeVar, 0);
        StartNewInvasionIfTime(attackTimeVar, attackZoneVar);
    }
    else
    {
        InvasionZone* oldZone = GetZone(current1);
        // If there were remaining necropolises in the old zone before shutdown, we
        // restore that zone
        if (oldZone && sObjectMgr.GetSavedVariable(oldZone->remainingVar) > 0)
        {
            return ResumeInvasion(current1);
        }
        // Otherwise we start a new Invasion
        else 
        {
            if (!oldZone)
                sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::OnEnable starting new invasion as oldZone could not be found");
            StartNewInvasionIfTime(attackTimeVar, attackZoneVar);
        }
    }

    return true;
}

// Will initialize an invasion in a new, random, zone if the cooldown is up. If somehow the maps for the
// chosen zone is unavailable the invasion will simply not be started, and a new attempt will be made next update
void ScourgeInvasionEvent::StartNewInvasionIfTime(uint32 timeVariable, uint32 zoneVariable)
{
    time_t now = time(nullptr);
    // Not yet time
    if (now < sObjectMgr.GetSavedVariable(timeVariable))
        return;

    uint32 zoneId = GetNewRandomZone(sObjectMgr.GetSavedVariable(VARIABLE_NAXX_ATTACK_ZONE1), 
                                     sObjectMgr.GetSavedVariable(VARIABLE_NAXX_ATTACK_ZONE2));

    if (!isValidZoneId(zoneId))
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::StartNewInvasionIfTime with invalid zoneID: %d", zoneId);
        return;
    }

    sLog.outBasic("Starting new invasion in zone %d", zoneId);
    sObjectMgr.SetSavedVariable(zoneVariable, zoneId, true);

    InvasionZone* zone = GetZone(zoneId);
    if (!zone) return;

    for (auto& necro : zone->points)
    {
        Map* mapPtr = GetMap(zone->map, necro);
        // If any of the required maps are not available we return. Will cause the invasion to be started
        // on next update instead
        if (!mapPtr)
        {
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::StartNewInvasionIfTime unable to access required map (%d). Retrying next update", zone->map);
            return;
        }
    }

    uint32 num_necropolises_remaining = 0;
    for (auto& necro : zone->points)
    {
        Map* mapPtr = GetMap(zone->map, necro);
        if (!mapPtr) {
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::StartNewInvasionIfTime unable to access map %d", zone->map);
            continue;
        }
        if (mapPtr && SummonNecropolis(mapPtr, necro))
            ++num_necropolises_remaining;
    }
    
    // Setting num remaining directly
    sObjectMgr.SetSavedVariable(zone->remainingVar, num_necropolises_remaining, true);
}

// Will return false if a required map was not available. In all other cases returns true.
bool ScourgeInvasionEvent::ResumeInvasion(uint32 zoneId)
{
    // Dont have a save variable to know which necropolises had already been destroyed, so we
    // just summon the same amount, but not necessarily the same necropolises
    sLog.outBasic("Resuming Scourge invasion in zone %d", zoneId);
    InvasionZone* zone = GetZone(zoneId);
    if (!zone) {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::ResumeInvasion somehow magically could not find InvasionZone object for zoneId: %d", zoneId);
        return false;
    }
    
    uint32 num_necropolises_remaining = sObjectMgr.GetSavedVariable(zone->remainingVar);
    if (num_necropolises_remaining > zone->points.size())
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::ResumeInvasion for zone %d had %d necropolises remaining, but zone only has %d points",
            zone->zoneId, num_necropolises_remaining, zone->points.size());
        num_necropolises_remaining = zone->points.size();
    }

    // Just making sure we can access all maps before starting the invasion
    for (uint32 i = 0; i < num_necropolises_remaining; i++)
    {
        InvasionNecropolis& necro = zone->points[i];
        if (!GetMap(zone->map, necro))
        {
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::ResumeInvasion map %d not accessible. Retry next update", zone->map);
            return false;
        }
    }

    for (uint32 i = 0; i < num_necropolises_remaining; i++)
    {
        InvasionNecropolis& necro = zone->points[i];
        Map* mapPtr = GetMap(zone->map, necro);
        if (!mapPtr)
        {
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::ResumeInvasion failed getting map, even after making sure they were loaded....");
            continue;
        }

        SummonNecropolis(mapPtr, necro);
    }
    return true;
}

bool ScourgeInvasionEvent::SummonNecropolis(Map * pMap, InvasionNecropolis & point)
{
    Creature* pRelay = pMap->SummonCreature(NPC_NECROPOLIS_RELAY, point.x, point.y, point.z - 11.5f, point.o, TEMPSUMMON_MANUAL_DESPAWN, 0, true);
    if (!pRelay) {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::SummonNecropolis failed summoning relay");
        return false;
    }
    point.relayGuid = pRelay->GetObjectGuid();

    GameObject* pNecropolis = pRelay->SummonGameObject(GOBJ_NECROPOLIS, point.x, point.y, point.z, point.o);
    if (!pNecropolis) {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::SummonNecropolis failed summoning necropolis");
        return false;
    }

    for (const auto& shard : point.shards)
    {
        pRelay->SummonCreature(NPC_NECROTIC_SHARD, shard.x, shard.y, shard.z, 0,
            TEMPSUMMON_CORPSE_TIMED_DESPAWN, 60000, true);
    }
    return true;
}

bool ScourgeInvasionEvent::isValidZoneId(uint32 zoneId)
{
    for (const auto& invasionPoint : invasionPoints)
        if (invasionPoint.zoneId == zoneId)
            return true;

    return false;
}

ScourgeInvasionEvent::InvasionZone* ScourgeInvasionEvent::GetZone(uint32 zoneId)
{
    for (auto& invasionPoint : invasionPoints)
    {
        if (invasionPoint.zoneId == zoneId)
            return &invasionPoint;
    }

    sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::GetZone unknown zoneid: %d", zoneId);
    return nullptr;
}

uint32 ScourgeInvasionEvent::GetNewRandomZone(uint32 curr1, uint32 curr2)
{
    std::vector<uint32> validZones;
    for (const auto& invasionPoint : invasionPoints)
    {
        if (invasionPoint.zoneId != curr1 && invasionPoint.zoneId != curr2)
            validZones.push_back(invasionPoint.zoneId);
    }

    if (validZones.empty())
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::GetNewRandomZone no valid zones");
        return 0;
    }
    
    return validZones[urand(0, validZones.size() - 1)];
}

void ScourgeInvasionEvent::UpdateWorldState()
{
    // Updating map icon worlstate
    int VICTORIES = sObjectMgr.GetSavedVariable(VARIABLE_NAXX_ATTACK_COUNT);
    
    int REMAINING_AZSHARA = sObjectMgr.GetSavedVariable(VARIABLE_SI_AZSHARA_REMAINING);
    int REMAINING_BLASTED_LANDS = sObjectMgr.GetSavedVariable(VARIABLE_SI_BLASTED_LANDS_REMAINING);
    int REMAINING_BURNING_STEPPES = sObjectMgr.GetSavedVariable(VARIABLE_SI_BURNING_STEPPES_REMAINING);
    int REMAINING_EASTERN_PLAGUELANDS = sObjectMgr.GetSavedVariable(VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING);
    int REMAINING_TANARIS = sObjectMgr.GetSavedVariable(VARIABLE_SI_TANARIS_REMAINING);
    int REMAINING_WINTERSPRING = sObjectMgr.GetSavedVariable(VARIABLE_SI_WINTERSPRING_REMAINING);
    
    
    if (previousRemainingCounts[0] != REMAINING_AZSHARA ||
        previousRemainingCounts[1] != REMAINING_BLASTED_LANDS ||
        previousRemainingCounts[2] != REMAINING_BURNING_STEPPES ||
        previousRemainingCounts[3] != REMAINING_EASTERN_PLAGUELANDS ||
        previousRemainingCounts[4] != REMAINING_TANARIS ||
        previousRemainingCounts[5] != REMAINING_WINTERSPRING) 
    {
        previousRemainingCounts[0] = REMAINING_AZSHARA;
        previousRemainingCounts[1] = REMAINING_BLASTED_LANDS;
        previousRemainingCounts[2] = REMAINING_BURNING_STEPPES;
        previousRemainingCounts[3] = REMAINING_EASTERN_PLAGUELANDS;
        previousRemainingCounts[4] = REMAINING_TANARIS;
        previousRemainingCounts[5] = REMAINING_WINTERSPRING;
    }
    else
    {
        // If its all the same we dont need to update players
        return;
    }
    HashMapHolder<Player>::MapType& m = sObjectAccessor.GetPlayers();
    for (const auto& itr : m)
    {
        Player* pl = itr.second;
        // do not process players which are not in world
        if (!pl->IsInWorld())
            continue;

        pl->SendUpdateWorldState(WORLDSTATE_AZSHARA, REMAINING_AZSHARA > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WORLDSTATE_BLASTED_LANDS, REMAINING_BLASTED_LANDS > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WORLDSTATE_BURNING_STEPPES, REMAINING_BURNING_STEPPES > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WORLDSTATE_EASTERN_PLAGUELANDS, REMAINING_EASTERN_PLAGUELANDS > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WORLDSTATE_TANARIS, REMAINING_TANARIS > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WORLDSTATE_WINTERSPRING, REMAINING_WINTERSPRING > 0 ? 1 : 0);


        pl->SendUpdateWorldState(WORLDSTATE_SI_BATTLES_WON, VICTORIES);
        pl->SendUpdateWorldState(WORLDSTATE_SI_AZSHARA_REMAINING, REMAINING_AZSHARA);
        pl->SendUpdateWorldState(WORLDSTATE_SI_BLASTED_LANDS_REMAINING, REMAINING_BLASTED_LANDS);
        pl->SendUpdateWorldState(WORLDSTATE_SI_BURNING_STEPPES_REMAINING, REMAINING_BURNING_STEPPES);
        pl->SendUpdateWorldState(WORLDSTATE_SI_EASTERN_PLAGUELANDS, REMAINING_EASTERN_PLAGUELANDS);
        pl->SendUpdateWorldState(WORLDSTATE_SI_TANARIS, REMAINING_TANARIS);
        pl->SendUpdateWorldState(WORLDSTATE_SI_WINTERSPRING, REMAINING_WINTERSPRING);
    }
}

void AddScourgeInvasionScheduler()
{
    sGameEventMgr.AddHardcodedEvent(new ScourgeInvasionEvent());
}

} // namespace mod_event_scourge_invasion
