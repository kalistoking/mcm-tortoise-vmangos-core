// SPDX-License-Identifier: GPL-2.0-or-later
// The six-zone Scourge Invasion (Mouth of Kel'Thuzad, city attacks): the alternative scheduler, chosen with mod-event-scourge-invasion.Driver.
#include "scriptPCH.h"
#include "GameEventMgr.h"
#include "scourge_invasion_ids.h"
#include "scourge_invasion_classic.h"
#include "MapManager.h"
#include "MapPersistentStateMgr.h"
#include "WaypointManager.h"
#include "GridSearchers.h"
#include "Utilities/Random.h"
#include <chrono>
#include <random>
#include <limits>

namespace mod_event_scourge_invasion_classic
{

struct ScourgeInvasionEvent : WorldEvent
{
    ScourgeInvasionEvent();

    void Update() override;
    uint32 GetZoneTime(uint32 zoneId);
    void LogNextZoneTime();
    void EnableAndStartEvent(uint16 event_id);
    void DisableAndStopEvent(uint16 event_id);
    void HandleDefendedZones();
    void Enable() override;
    void Disable() override;
    uint32 GetNextUpdateDelay() override;

private:
    struct InvasionZone
    {
        uint32 map = 0;
        uint32 zoneId = 0;
        uint32 remainingVar = 0;
        uint32 necroAmount = 0;
        ObjectGuid mouthGuid;
        Position mouthPos;
    };

    struct CityAttack
    {
        uint32 map = 0;
        uint32 zoneId = 0;
        ObjectGuid pallidGuid;
        uint32 spawnLocationId = 0;
        std::vector<Position> pallidPos;
    };

    bool invasion1Loaded;
    bool invasion2Loaded;
    bool invasion3Loaded;
    bool invasion4Loaded;
    bool invasion5Loaded;
    bool invasion6Loaded;

    bool undercityLoaded;
    bool stormwindLoaded;

    void HandleActiveZone(uint32 attackTimeVar, uint32 zoneId, uint32 remainingVar, time_t now);
    void HandleActiveCity(uint32 attackTimeVar, time_t now, uint32 zoneId);

    bool OnEnable(uint32 zoneId, uint32 attackTimeVar);

    void StartNewInvasionIfTime(uint32 timeVariable, uint32 zoneVariable);
    void StartNewCityAttackIfTime(uint32 timeVariable, uint32 zoneVariable);
    bool ResumeInvasion(uint32 zoneId);
    bool SummonMouth(InvasionZone* zone);
    bool SummonPallid(CityAttack* zone, uint32 spawnLocId);

    Map* GetMap(uint32 mapId, Position const& invZone);
    bool isValidZoneId(uint32 zoneId);
    bool isActiveZone(uint32 zoneId);
    uint32 GetActiveZones();
    InvasionZone* GetInvasionZone(uint32 zoneId);
    CityAttack* GetCityZone(uint32 zoneId);

    void UpdateWorldState();

    std::vector<InvasionZone> invasionPoints;
    std::vector<CityAttack> attackPoints;
    int previousRemainingCounts[6];
    int previousVictories;
};

ScourgeInvasionEvent::ScourgeInvasionEvent()
    :WorldEvent(GAME_EVENT_SCOURGE_INVASION),
    invasion1Loaded(false),
    invasion2Loaded(false),
    invasion3Loaded(false),
    invasion4Loaded(false),
    invasion5Loaded(false),
    invasion6Loaded(false)
{
    memset(&previousRemainingCounts[0], -1, sizeof(int) * 6);
    previousVictories = -1;

    // At start up VARIABLE_SI_LATEST_ATTACK_ZONE
    sObjectMgr.InitSavedVariable(VARIABLE_TANARIS_ATTACK_TIME, time(nullptr));
    sObjectMgr.InitSavedVariable(VARIABLE_BLASTED_LANDS_ATTACK_TIME, time(nullptr));
    sObjectMgr.InitSavedVariable(VARIABLE_EASTERN_PLAGUELANDS_ATTACK_TIME, time(nullptr));
    sObjectMgr.InitSavedVariable(VARIABLE_BURNING_STEPPES_ATTACK_TIME, time(nullptr));
    sObjectMgr.InitSavedVariable(VARIABLE_WINTERSPRING_ATTACK_TIME, time(nullptr));
    sObjectMgr.InitSavedVariable(VARIABLE_AZSHARA_ATTACK_TIME, time(nullptr));
    sObjectMgr.InitSavedVariable(VARIABLE_SI_UNDERCITY_TIME, time(nullptr));
    sObjectMgr.InitSavedVariable(VARIABLE_SI_STORMWIND_TIME, time(nullptr));

    sObjectMgr.InitSavedVariable(VARIABLE_SI_ATTACK_COUNT, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_LAST_ATTACK_ZONE, 0);

    sObjectMgr.InitSavedVariable(VARIABLE_SI_AZSHARA_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_BLASTED_LANDS_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_BURNING_STEPPES_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_TANARIS_REMAINING, 0);
    sObjectMgr.InitSavedVariable(VARIABLE_SI_WINTERSPRING_REMAINING, 0);

    InvasionZone winterspring;
    {
        winterspring.map = 1;
        winterspring.zoneId = ZONEID_WINTERSPRING;
        winterspring.remainingVar = VARIABLE_SI_WINTERSPRING_REMAINING;
        winterspring.necroAmount = 3;
        winterspring.mouthPos = Position(7736.56f, -4033.75f, 696.327f, 5.51524f);
    }

    InvasionZone tanaris;
    {
        tanaris.map = 1;
        tanaris.zoneId = ZONEID_TANARIS;
        tanaris.remainingVar = VARIABLE_SI_TANARIS_REMAINING;
        tanaris.necroAmount = 3;
        tanaris.mouthPos = Position(-8352.68f, -3972.68f, 10.0753f, 2.14675f);
    }

    InvasionZone azshara;
    {
        azshara.map = 1;
        azshara.zoneId = ZONEID_AZSHARA;
        azshara.remainingVar = VARIABLE_SI_AZSHARA_REMAINING;
        azshara.necroAmount = 2;
        azshara.mouthPos = Position(3273.75f, -4276.98f, 125.509f, 5.44543f);
    }

    InvasionZone blasted_lands;
    {
        blasted_lands.map = 0;
        blasted_lands.zoneId = ZONEID_BLASTED_LANDS;
        blasted_lands.remainingVar = VARIABLE_SI_BLASTED_LANDS_REMAINING;
        blasted_lands.necroAmount = 2;
        blasted_lands.mouthPos = Position(-11429.3f, -3327.82f, 7.73628f, 1.0821f);
    }

    InvasionZone eastern_plaguelands;
    {
        eastern_plaguelands.map = 0;
        eastern_plaguelands.zoneId = ZONEID_EASTERN_PLAGUELANDS;
        eastern_plaguelands.remainingVar = VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING;
        eastern_plaguelands.necroAmount = 2;
        eastern_plaguelands.mouthPos = Position(2014.55f, -4934.52f, 73.9846f, 0.0698132f);
    }

    InvasionZone burning_steppes;
    {
        burning_steppes.map = 0;
        burning_steppes.zoneId = ZONEID_BURNING_STEPPES;
        burning_steppes.remainingVar = VARIABLE_SI_BURNING_STEPPES_REMAINING;
        burning_steppes.necroAmount = 2;
        burning_steppes.mouthPos = Position(-8229.53f, -1118.11f, 144.012f, 6.17846f);
    }

    invasionPoints.push_back(winterspring);
    invasionPoints.push_back(tanaris);
    invasionPoints.push_back(azshara);
    invasionPoints.push_back(blasted_lands);
    invasionPoints.push_back(eastern_plaguelands);
    invasionPoints.push_back(burning_steppes);

    CityAttack undercity;
    {
        undercity.map = 0;
        undercity.zoneId = ZONEID_UNDERCITY;
        undercity.pallidPos.emplace_back(1595.87f, 440.539f, -46.3349f, 2.28207f); // Royal Quarter
        undercity.pallidPos.emplace_back(1659.2f, 265.988f, -62.1788f, 3.64283f); // Trade Quarter
    }

    CityAttack stormwind;
    {
        stormwind.map = 0;
        stormwind.zoneId = ZONEID_STORMWIND;
        stormwind.pallidPos.emplace_back(-8578.15f, 886.382f, 87.3148f, 0.586275f); // Stormwind Keep
        stormwind.pallidPos.emplace_back(-8578.15f, 886.382f, 87.3148f, 0.586275f); // Trade District
    }

    attackPoints.push_back(undercity);
    attackPoints.push_back(stormwind);
}

void ScourgeInvasionEvent::LogNextZoneTime()
{
    if (GetActiveZones() > 1)
        return;

    time_t now = time(nullptr);
    uint32 timer = 0;
    uint32 zoneid = 0;

    for (const auto& invasionPoint : invasionPoints)
    {
        if (invasionPoint.zoneId == sObjectMgr.GetSavedVariable(VARIABLE_SI_LAST_ATTACK_ZONE))
            continue;

        Map* mapPtr = GetMap(invasionPoint.map, invasionPoint.mouthPos);

        if (!mapPtr)
            continue;

        Creature* pMouth = mapPtr->GetCreature(invasionPoint.mouthGuid);

        if (pMouth)
            continue;

        uint32 newtime = GetZoneTime(invasionPoint.zoneId);

        if ((newtime < timer || timer == 0) && newtime > 0)
        {
            timer = newtime;
            zoneid = invasionPoint.zoneId;
        }
    }

    // Every zone is either active or was the last one attacked, so there is nothing to announce.
    // Without this the subtraction below would report a nonsense number of minutes.
    if (!timer)
        return;

    time_t newtimeToNextAttack = timer > now ? timer - now : 0;
    sLog.Out(LOG_BASIC, LOG_LVL_BASIC, "[Scourge Invasion Event] Next invasion zone %d is in %d minutes.", zoneid, uint32(newtimeToNextAttack / 60));
}

uint32 ScourgeInvasionEvent::GetZoneTime(uint32 zoneId)
{
    uint32 time = 0;

    if (!isValidZoneId(zoneId))
        return time;

    time = sObjectMgr.GetSavedVariable((GAME_EVENT_SCOURGE_INVASION * 1000) + zoneId);

    return time;
}

void ScourgeInvasionEvent::EnableAndStartEvent(uint16 event_id)
{
    if (!sGameEventMgr.IsActiveEvent(event_id))
    {
        if (!sGameEventMgr.IsEnabled(event_id))
            sGameEventMgr.EnableEvent(event_id, true);

        sGameEventMgr.StartEvent(event_id);
    }
}

void ScourgeInvasionEvent::DisableAndStopEvent(uint16 event_id)
{
    // Disabling comes first: EnableEvent only reaches the hardcoded Disable() hook while the
    // event is still active, and StopEvent on its own never calls it.
    if (sGameEventMgr.IsEnabled(event_id))
        sGameEventMgr.EnableEvent(event_id, false);

    if (sGameEventMgr.IsActiveEvent(event_id))
        sGameEventMgr.StopEvent(event_id);
}

void ScourgeInvasionEvent::HandleDefendedZones()
{
    uint32 victories = 0;
    victories = sObjectMgr.GetSavedVariable(VARIABLE_SI_ATTACK_COUNT);

    if (victories < 50) {
        DisableAndStopEvent(GAME_EVENT_SCOURGE_INVASION_50_INVASIONS);
        DisableAndStopEvent(GAME_EVENT_SCOURGE_INVASION_100_INVASIONS);
        DisableAndStopEvent(GAME_EVENT_SCOURGE_INVASION_150_INVASIONS);
    }
    else if (victories >= 50 && victories < 100)
        EnableAndStartEvent(GAME_EVENT_SCOURGE_INVASION_50_INVASIONS);
    else if (victories >= 100 && victories < 150) {
        DisableAndStopEvent(GAME_EVENT_SCOURGE_INVASION_50_INVASIONS);
        EnableAndStartEvent(GAME_EVENT_SCOURGE_INVASION_100_INVASIONS);
    }
    else if (victories >= 150) {
        DisableAndStopEvent(GAME_EVENT_SCOURGE_INVASION);
        DisableAndStopEvent(GAME_EVENT_SCOURGE_INVASION_50_INVASIONS);
        DisableAndStopEvent(GAME_EVENT_SCOURGE_INVASION_100_INVASIONS);
        EnableAndStartEvent(GAME_EVENT_SCOURGE_INVASION_INVASIONS_DONE);
        EnableAndStartEvent(GAME_EVENT_SCOURGE_INVASION_150_INVASIONS);
    }
}

void ScourgeInvasionEvent::Update()
{
    if (!sGameEventMgr.IsActiveEvent(GAME_EVENT_SCOURGE_INVASION))
        sGameEventMgr.StartEvent(GAME_EVENT_SCOURGE_INVASION, true);

    time_t now = time(nullptr);
    uint32 victories = sObjectMgr.GetSavedVariable(VARIABLE_SI_ATTACK_COUNT);

    for (CityAttack& zone : attackPoints)
    {
        if (zone.zoneId == ZONEID_UNDERCITY)
            HandleActiveCity(VARIABLE_SI_UNDERCITY_TIME, now, zone.zoneId);
        else if (zone.zoneId == ZONEID_STORMWIND)
            HandleActiveCity(VARIABLE_SI_STORMWIND_TIME, now, zone.zoneId);
    }

    if (!invasion1Loaded)
        invasion1Loaded = OnEnable(ZONEID_TANARIS, VARIABLE_TANARIS_ATTACK_TIME);

    if (!invasion2Loaded)
        invasion2Loaded = OnEnable(ZONEID_BLASTED_LANDS, VARIABLE_BLASTED_LANDS_ATTACK_TIME);

    if (!invasion3Loaded)
        invasion3Loaded = OnEnable(ZONEID_EASTERN_PLAGUELANDS, VARIABLE_EASTERN_PLAGUELANDS_ATTACK_TIME);

    if (!invasion4Loaded)
        invasion4Loaded = OnEnable(ZONEID_BURNING_STEPPES, VARIABLE_BURNING_STEPPES_ATTACK_TIME);

    if (!invasion5Loaded)
        invasion5Loaded = OnEnable(ZONEID_WINTERSPRING, VARIABLE_WINTERSPRING_ATTACK_TIME);

    if (!invasion6Loaded)
        invasion6Loaded = OnEnable(ZONEID_AZSHARA, VARIABLE_AZSHARA_ATTACK_TIME);

    // Waiting until all invasions have been loaded. OnEnable will return true
    // if no invasions are supposed to be started, so this will only be the case if any of the
    // maps required for a current invasionZone were not yet loaded
    if (!invasion1Loaded || !invasion2Loaded || !invasion3Loaded || !invasion4Loaded || !invasion5Loaded || !invasion6Loaded)
        return;

    for (InvasionZone& zone : invasionPoints)
    {
        uint32 TEMP_SI_ATTACK_TIME = 0;
        uint32 TEMP_SI_ATTACK_ZONE = 0;

        switch (zone.zoneId)
        {
            case ZONEID_TANARIS:
                TEMP_SI_ATTACK_TIME = VARIABLE_TANARIS_ATTACK_TIME;
                break;
            case ZONEID_BLASTED_LANDS:
                TEMP_SI_ATTACK_TIME = VARIABLE_BLASTED_LANDS_ATTACK_TIME;
                break;
            case ZONEID_EASTERN_PLAGUELANDS:
                TEMP_SI_ATTACK_TIME = VARIABLE_EASTERN_PLAGUELANDS_ATTACK_TIME;
                break;
            case ZONEID_BURNING_STEPPES:
                TEMP_SI_ATTACK_TIME = VARIABLE_BURNING_STEPPES_ATTACK_TIME;
                break;
            case ZONEID_WINTERSPRING:
                TEMP_SI_ATTACK_TIME = VARIABLE_WINTERSPRING_ATTACK_TIME;
                break;
            case ZONEID_AZSHARA:
                TEMP_SI_ATTACK_TIME = VARIABLE_AZSHARA_ATTACK_TIME;
                break;
        }

        HandleActiveZone(TEMP_SI_ATTACK_TIME, zone.zoneId, zone.remainingVar, now);
    }

    HandleDefendedZones();
    UpdateWorldState();
    LogNextZoneTime();
}

uint32 ScourgeInvasionEvent::GetNextUpdateDelay()
{
    return 20;
}

void ScourgeInvasionEvent::Enable()
{
    invasion1Loaded = OnEnable(ZONEID_TANARIS, VARIABLE_TANARIS_ATTACK_TIME);
    invasion2Loaded = OnEnable(ZONEID_BLASTED_LANDS, VARIABLE_BLASTED_LANDS_ATTACK_TIME);
    invasion3Loaded = OnEnable(ZONEID_EASTERN_PLAGUELANDS, VARIABLE_EASTERN_PLAGUELANDS_ATTACK_TIME);
    invasion4Loaded = OnEnable(ZONEID_BURNING_STEPPES, VARIABLE_BURNING_STEPPES_ATTACK_TIME);
    invasion5Loaded = OnEnable(ZONEID_WINTERSPRING, VARIABLE_WINTERSPRING_ATTACK_TIME);
    invasion6Loaded = OnEnable(ZONEID_AZSHARA, VARIABLE_AZSHARA_ATTACK_TIME);

    UpdateWorldState();
}

void ScourgeInvasionEvent::Disable()
{
    for (InvasionZone& zone : invasionPoints)
    {
        if (!zone.mouthGuid)
            continue;

        Map* mapPtr = GetMap(zone.map, zone.mouthPos);
        if (!mapPtr)
            continue;

        Creature* pMouth = mapPtr->GetCreature(zone.mouthGuid);

        if (!pMouth)
            continue;

        pMouth->RemoveFromWorld();
        pMouth->DeleteLater();
    }

    for (CityAttack& zone : attackPoints)
    {
        if (!zone.pallidGuid)
            continue;

        Map* mapPtr = GetMap(zone.map, zone.pallidPos[zone.spawnLocationId]);
        if (!mapPtr)
            continue;

        Creature* pPallid = mapPtr->GetCreature(zone.pallidGuid);

        if (!pPallid)
            continue;

        pPallid->RemoveFromWorld();
        pPallid->DeleteLater();
    }

    sObjectMgr.SetSavedVariable(VARIABLE_TANARIS_ATTACK_TIME, time(nullptr), true);
    sObjectMgr.SetSavedVariable(VARIABLE_BLASTED_LANDS_ATTACK_TIME, time(nullptr), true);
    sObjectMgr.SetSavedVariable(VARIABLE_EASTERN_PLAGUELANDS_ATTACK_TIME, time(nullptr), true);
    sObjectMgr.SetSavedVariable(VARIABLE_BURNING_STEPPES_ATTACK_TIME, time(nullptr), true);
    sObjectMgr.SetSavedVariable(VARIABLE_WINTERSPRING_ATTACK_TIME, time(nullptr), true);
    sObjectMgr.SetSavedVariable(VARIABLE_AZSHARA_ATTACK_TIME, time(nullptr), true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_UNDERCITY_TIME, time(nullptr), true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_STORMWIND_TIME, time(nullptr), true);

    sObjectMgr.SetSavedVariable(VARIABLE_SI_AZSHARA_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_BLASTED_LANDS_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_BURNING_STEPPES_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_TANARIS_REMAINING, 0, true);
    sObjectMgr.SetSavedVariable(VARIABLE_SI_WINTERSPRING_REMAINING, 0, true);

    sGameEventMgr.StopEvent(GAME_EVENT_SCOURGE_INVASION_WINTERSPRING, true);
    sGameEventMgr.StopEvent(GAME_EVENT_SCOURGE_INVASION_TANARIS, true);
    sGameEventMgr.StopEvent(GAME_EVENT_SCOURGE_INVASION_AZSHARA, true);
    sGameEventMgr.StopEvent(GAME_EVENT_SCOURGE_INVASION_BLASTED_LANDS, true);
    sGameEventMgr.StopEvent(GAME_EVENT_SCOURGE_INVASION_EASTERN_PLAGUELANDS, true);
    sGameEventMgr.StopEvent(GAME_EVENT_SCOURGE_INVASION_BURNING_STEPPES, true);

    UpdateWorldState();
}

Map* ScourgeInvasionEvent::GetMap(uint32 mapId, Position const& invZone)
{
    uint32 instId = sMapMgr.GetContinentInstanceId(mapId, invZone.x, invZone.y);
    Map* pMap = sMapMgr.FindMap(mapId, instId);
    if (!pMap)
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::GetMap found no map with mapId %u, x: %g, y: %g.", mapId, invZone.x, invZone.y);
    return pMap;
}

void ScourgeInvasionEvent::HandleActiveZone(uint32 attackTimeVar, uint32 zoneId, uint32 remainingVar, time_t now)
{
    uint32 t = sObjectMgr.GetSavedVariable(attackTimeVar);

    InvasionZone* zone = GetInvasionZone(zoneId);
    if (!zone)
        return;

    Map* pMap = GetMap(zone->map, zone->mouthPos);
    if (!pMap)
        return;

    Creature* pMouth = zone->mouthGuid ? pMap->GetCreature(zone->mouthGuid) : nullptr;

    if (zone->zoneId != zoneId)
        return;

    // Calculate the next possible attack between ZONE_ATTACK_TIMER_MIN and ZONE_ATTACK_TIMER_MAX.
    uint32 ZONE_ATTACK_TIMER = urand(ZONE_ATTACK_TIMER_MIN, ZONE_ATTACK_TIMER_MAX);
    time_t next_attack = now + ZONE_ATTACK_TIMER;
    time_t timeToNextAttack = next_attack - now;

    // Handles the inactive zone, without a Mouth of Kel'Thuzad summoned (which spawns the whole zone event).
    if (!pMouth)
    {
        // If more than one zones are alreay being attacked, set the timer again to ZONE_ATTACK_TIMER.
        // Only once it has run out: ZONE_ATTACK_TIMER is rerolled on every update, so writing it
        // unconditionally moves the next attack further away forever and dirties `worldstates` every tick.
        if (t < now && GetActiveZones() > 1)
            sObjectMgr.SetSavedVariable(attackTimeVar, now + ZONE_ATTACK_TIMER, true);

        // Try to start the zone if attackTimeVar is 0.
        StartNewInvasionIfTime(attackTimeVar, zoneId);
    }
    // Handles the active zone that has no necropolis left.
    else if (t < now && sObjectMgr.GetSavedVariable(remainingVar) == 0)
    {
        sObjectMgr.SetSavedVariable(attackTimeVar, now + ZONE_ATTACK_TIMER, true);
        sObjectMgr.SetSavedVariable(VARIABLE_SI_ATTACK_COUNT, sObjectMgr.GetSavedVariable(VARIABLE_SI_ATTACK_COUNT) + 1, true);
        sObjectMgr.SetSavedVariable(VARIABLE_SI_LAST_ATTACK_ZONE, zoneId, true);

        sLog.Out(LOG_BASIC, LOG_LVL_BASIC, "[Scourge Invasion Event] The Scourge has been defeated in %d, next attack starting in %d minutes.", zoneId, uint32(timeToNextAttack / 60));
        sLog.Out(LOG_BASIC, LOG_LVL_BASIC, "[Scourge Invasion Event] %d victories", sObjectMgr.GetSavedVariable(VARIABLE_SI_ATTACK_COUNT));

        if (pMouth)
            pMouth->AI()->OnScriptEventHappened(EVENT_MOUTH_OF_KELTHUZAD_ZONE_STOP);
        else
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::HandleActiveZone ObjectGuid %d not found.", zone->mouthGuid);
    }
}

void ScourgeInvasionEvent::HandleActiveCity(uint32 attackTimeVar, time_t now, uint32 zoneId)
{
    // if this zone remaining var is already 0, it means we are waiting for the time to start a new event
    uint32 t = sObjectMgr.GetSavedVariable(attackTimeVar);

    CityAttack* zone = GetCityZone(zoneId);
    if (!zone)
        return;

    Creature* pPallid = nullptr;
    if (zone->pallidGuid)
    {
        if (Map* pMap = GetMap(zone->map, zone->pallidPos[zone->spawnLocationId]))
        {
            pPallid = pMap->GetCreature(zone->pallidGuid);
        }
    }

    // No Pallid found and the timer is over.
    if (!pPallid && t < now)
        StartNewCityAttackIfTime(attackTimeVar, zoneId);
}

// Will return false if we were supposed to resume an invasion, but ResumeInvasion() returned false.
// In all other cases returns true
bool ScourgeInvasionEvent::OnEnable(uint32 zoneId, uint32 attackTimeVar)
{
    uint32 current1 = zoneId;

    if (!isValidZoneId(current1))
    {
        // if the stored attackzone variable is not valid, we make sure a new attack is started
        sObjectMgr.SetSavedVariable(attackTimeVar, 0);
        StartNewInvasionIfTime(attackTimeVar, zoneId);
    }
    else
    {
        InvasionZone* oldZone = GetInvasionZone(current1);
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
                sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::OnEnable starting new invasion as oldZone could not be found.");
            StartNewInvasionIfTime(attackTimeVar, zoneId);
        }
    }
    return true;
}

void ScourgeInvasionEvent::StartNewCityAttackIfTime(uint32 timeVariable, uint32 zoneID)
{
    time_t now = time(nullptr);

    // Not yet time
    if (now < sObjectMgr.GetSavedVariable(timeVariable))
        return;

    uint32 zoneId = zoneID;

    sLog.Out(LOG_BASIC, LOG_LVL_BASIC, "[Scourge Invasion Event] Starting new City attack in zone %d.", zoneId);

    CityAttack* zone = GetCityZone(zoneId);

    if (!zone)
        return;

    uint32 spawnLocId = (urand(0, zone->pallidPos.size() - 1));

    if (SummonPallid(zone, spawnLocId))
        sLog.Out(LOG_BASIC, LOG_LVL_BASIC, "[Scourge Invasion Event] Pallid Horror summoned in zone %d.", zoneId);
    else
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::StartNewCityAttackIfTime unable to spawn pallid in %d.", zone->map);
}

// Will initialize an invasion in a new, random, zone if the cooldown is up. If somehow the maps for the
// chosen zone is unavailable the invasion will simply not be started, and a new attempt will be made next update
void ScourgeInvasionEvent::StartNewInvasionIfTime(uint32 timeVariable, uint32 zoneId)
{
    time_t now = time(nullptr);

    // Not yet time
    if (now < sObjectMgr.GetSavedVariable(timeVariable))
        return;

    //uint32 zoneId = GetNewRandomZone();
    if (!isValidZoneId(zoneId))
        return;

    if (isActiveZone(zoneId))
        return;

    // Don't attack same zone as before.
    if (zoneId == sObjectMgr.GetSavedVariable(VARIABLE_SI_LAST_ATTACK_ZONE))
        return;

    // If we have at least one victory and more than 1 active zones stop here.
    if (GetActiveZones() > 1 && sObjectMgr.GetSavedVariable(VARIABLE_SI_ATTACK_COUNT) > 0)
        return;

    sLog.Out(LOG_BASIC, LOG_LVL_BASIC, "[Scourge Invasion Event] Starting new invasion in %d.", zoneId);

    InvasionZone* zone = GetInvasionZone(zoneId);

    if (!zone)
        return;

    if (SummonMouth(zone))
        sObjectMgr.SetSavedVariable(zone->remainingVar, zone->necroAmount, true);
    else
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::StartNewInvasionIfTime unable to spawn mouth in %d.", zone->map);
}

// Will return false if a required map was not available. In all other cases returns true.
bool ScourgeInvasionEvent::ResumeInvasion(uint32 zoneId)
{
    // Dont have a save variable to know which necropolises had already been destroyed, so we
    // just summon the same amount, but not necessarily the same necropolises
    sLog.Out(LOG_BASIC, LOG_LVL_BASIC, "[Scourge Invasion Event] Resuming Scourge invasion in zone %d", zoneId);
    InvasionZone* zone = GetInvasionZone(zoneId);
    if (!zone)
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::ResumeInvasion somehow magically could not find InvasionZone object for zoneId: %d.", zoneId);
        return false;
    }

    return SummonMouth(zone);
}

bool ScourgeInvasionEvent::SummonPallid(CityAttack* zone, uint32 spawnLocId)
{
    // Remove old pallid if required.
    if (zone->pallidGuid)
    {
        if (Map* pMap = GetMap(zone->map, zone->pallidPos[zone->spawnLocationId]))
        {
            if (Creature* pPallid = pMap->GetCreature(zone->pallidGuid))
                pPallid->RemoveFromWorld();
        }
    }

    Position const& position = zone->pallidPos[spawnLocId];
    Map* pMap = GetMap(zone->map, position);

    // If any of the required maps are not available we return. Will cause the invasion to be started
    // on next update instead
    if (!pMap)
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::SummonPallid unable to access required map (%d). Retrying next update.", zone->map);
        return false;
    }

    if (Creature* pPallid = pMap->SummonCreature(PickRandomValue(NPC_PALLID_HORROR, NPC_PATCHWORK_TERROR), position.x, position.y, position.z, position.o, TEMPSUMMON_DEAD_DESPAWN, 0, true))
    {
        pPallid->GetMotionMaster()->Clear(false, true);

        uint32 pathID = 0;
        if (pPallid->GetZoneId() == ZONEID_UNDERCITY)
            pathID = spawnLocId == 0 ? 149702 : 149701;
        else
            pathID = spawnLocId == 0 ? 151901 : 151902;

        pPallid->GetMotionMaster()->MoveWaypoint(0, PATH_FROM_SPECIAL, 0, 0, pathID, false);

        zone->pallidGuid = pPallid->GetObjectGuid();
        zone->spawnLocationId = spawnLocId;
    }
    else
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::SummonPallid failed summoning Pallid Horror.");
        return false;
    }

    return true;
}

bool ScourgeInvasionEvent::SummonMouth(InvasionZone* zone)
{
    Map* pMap = GetMap(zone->map, zone->mouthPos);
    if (!pMap)
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::SummonMouth unable to access required map (%d). Retrying next update.", zone->map);
        return false;
    }

    // Remove old mouth if required.
    if (Creature* pMouth = pMap->GetCreature(zone->mouthGuid))
        pMouth->RemoveFromWorld();

    Position const& position = zone->mouthPos;
    if (Creature* pMouth = pMap->SummonCreature(NPC_MOUTH_OF_KELTHUZAD, position.x, position.y, position.z, position.o, TEMPSUMMON_DEAD_DESPAWN, 0, true))
    {
        pMouth->AI()->OnScriptEventHappened(EVENT_MOUTH_OF_KELTHUZAD_ZONE_START);
        zone->mouthGuid = pMouth->GetObjectGuid();
    }
    else
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::SummonMouth failed summoning Mouth of Kel'Thuzad.");
        return false;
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

bool ScourgeInvasionEvent::isActiveZone(uint32 zoneId)
{
    for (const auto& invasionPoint : invasionPoints)
    {
        if (invasionPoint.zoneId == zoneId)
        {
            Map* mapPtr = GetMap(invasionPoint.map, invasionPoint.mouthPos);
            if (!mapPtr)
            {
                sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::isValidZoneId no map for zone %d.", invasionPoint.map);
                continue;
            }

            Creature* pMouth = mapPtr->GetCreature(invasionPoint.mouthGuid);
            if (pMouth)
                return true;
        }
    }
    return false;
}

uint32 ScourgeInvasionEvent::GetActiveZones()
{
    int i = 0;
    for (const auto& invasionPoint : invasionPoints)
    {
        Map* mapPtr = GetMap(invasionPoint.map, invasionPoint.mouthPos);
        if (!mapPtr)
        {
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::GetActiveZones no map for zone %d.", invasionPoint.map);
            continue;
        }

        Creature* pMouth = mapPtr->GetCreature(invasionPoint.mouthGuid);
        if (pMouth)
            i++;
    }
    return i;
}

ScourgeInvasionEvent::CityAttack* ScourgeInvasionEvent::GetCityZone(uint32 zoneId)
{
    for (auto& attackPoint : attackPoints)
    {
        if (attackPoint.zoneId == zoneId)
            return &attackPoint;
    }
    sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::GetZone unknown zoneid: %d.", zoneId);
    return nullptr;
}

ScourgeInvasionEvent::InvasionZone* ScourgeInvasionEvent::GetInvasionZone(uint32 zoneId)
{
    for (auto& invasionPoint : invasionPoints)
    {
        if (invasionPoint.zoneId == zoneId)
            return &invasionPoint;
    }
    sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "ScourgeInvasionEvent::GetZone unknown zoneid: %d.", zoneId);
    return nullptr;
}

void ScourgeInvasionEvent::UpdateWorldState()
{
    // Updating map icon worlstate
    int VICTORIES = sObjectMgr.GetSavedVariable(VARIABLE_SI_ATTACK_COUNT);

    int REMAINING_AZSHARA = sObjectMgr.GetSavedVariable(VARIABLE_SI_AZSHARA_REMAINING);
    int REMAINING_BLASTED_LANDS = sObjectMgr.GetSavedVariable(VARIABLE_SI_BLASTED_LANDS_REMAINING);
    int REMAINING_BURNING_STEPPES = sObjectMgr.GetSavedVariable(VARIABLE_SI_BURNING_STEPPES_REMAINING);
    int REMAINING_EASTERN_PLAGUELANDS = sObjectMgr.GetSavedVariable(VARIABLE_SI_EASTERN_PLAGUELANDS_REMAINING);
    int REMAINING_TANARIS = sObjectMgr.GetSavedVariable(VARIABLE_SI_TANARIS_REMAINING);
    int REMAINING_WINTERSPRING = sObjectMgr.GetSavedVariable(VARIABLE_SI_WINTERSPRING_REMAINING);

    if (previousVictories != VICTORIES ||
        previousRemainingCounts[0] != REMAINING_AZSHARA ||
        previousRemainingCounts[1] != REMAINING_BLASTED_LANDS ||
        previousRemainingCounts[2] != REMAINING_BURNING_STEPPES ||
        previousRemainingCounts[3] != REMAINING_EASTERN_PLAGUELANDS ||
        previousRemainingCounts[4] != REMAINING_TANARIS ||
        previousRemainingCounts[5] != REMAINING_WINTERSPRING)
    {
        previousVictories = VICTORIES;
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

        pl->SendUpdateWorldState(WS_SI_AZSHARA_INVADED, REMAINING_AZSHARA > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WS_SI_BLASTED_LANDS_INVADED, REMAINING_BLASTED_LANDS > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WS_SI_BURNING_STEPPES_INVADED, REMAINING_BURNING_STEPPES > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WS_SI_EASTERN_PLAGUELANDS_INVADED, REMAINING_EASTERN_PLAGUELANDS > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WS_SI_TANARIS_INVADED, REMAINING_TANARIS > 0 ? 1 : 0);
        pl->SendUpdateWorldState(WS_SI_WINTERSPRING_INVADED, REMAINING_WINTERSPRING > 0 ? 1 : 0);

        pl->SendUpdateWorldState(WS_SI_BATTLES_WON, VICTORIES);
        pl->SendUpdateWorldState(WS_SI_AZSHARA_REMAINING, REMAINING_AZSHARA);
        pl->SendUpdateWorldState(WS_SI_BLASTED_LANDS_REMAINING, REMAINING_BLASTED_LANDS);
        pl->SendUpdateWorldState(WS_SI_BURNING_STEPPES_REMAINING, REMAINING_BURNING_STEPPES);
        pl->SendUpdateWorldState(WS_SI_PLAGUELANDS_REMAINING, REMAINING_EASTERN_PLAGUELANDS);
        pl->SendUpdateWorldState(WS_SI_TANARIS_REMAINING, REMAINING_TANARIS);
        pl->SendUpdateWorldState(WS_SI_WINTERSPRING_REMAINING, REMAINING_WINTERSPRING);
    }
}

void AddClassicScourgeInvasionScheduler()
{
    sGameEventMgr.AddHardcodedEvent(new ScourgeInvasionEvent());
}

} // namespace mod_event_scourge_invasion_classic
