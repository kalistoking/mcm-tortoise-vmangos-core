// Rules the core applies that are content or client facts, read from the world database (ObjectMgr::LoadWorldRules).
// A rule that has no row does not apply. The modules that own the content bring the rows of their maps.
#ifndef MANGOS_WORLD_RULES_H
#define MANGOS_WORLD_RULES_H

#include "Common.h"

#include <map>
#include <set>
#include <unordered_map>
#include <vector>

struct MapTrait                                             // map_trait
{
    bool mountAllowed = false;
    bool dropUnreachableThreat = false;
    bool hiddenInWho = false;
    bool noMovementSample = false;
    float undermapZ = 0.0f;                                 // 0: none
    int32 loginExitMap = -1;                                // -1: none
    float loginExitX = 0.0f, loginExitY = 0.0f, loginExitZ = 0.0f, loginExitO = 0.0f;
    int32 timeOffset = 0;                                   // seconds the clock of the map is ahead of the server's
};

struct MovementForbiddenArea                                // movement_forbidden_area
{
    uint32 mapId;
    uint32 team;                                            // 0: both
    bool waitingBattlegroundOnly;
    bool airborneAllowed;
    uint8 axis;                                             // 0 x, 1 y, 2 z
    bool above;
    float value;
};

struct WmoGroupFlag                                         // wmo_group_flag, -1: any
{
    int32 mapId;
    int32 rootId;
    int32 groupId;
    uint32 mogpFlags;
};

struct ShapeshiftDisplay                                    // shapeshift_display
{
    uint32 displayAlliance;
    uint32 displayHorde;
    int32 displayCreature;                                  // -1: by the team of the race
    float scale;
};

struct WorldRules
{
    std::unordered_map<uint32, MapTrait> maps;
    std::vector<MovementForbiddenArea> forbiddenAreas;
    std::set<std::pair<uint32, uint32>> transportAreas;     // zone, area (0: the whole zone)
    std::vector<WmoGroupFlag> wmoGroupFlags;                // rows for every map first, so that a map's row wins
    std::set<uint32> buttonsNeedingLos;                     // display ids
    std::set<uint32> displaysWithoutTransportPath;
    std::unordered_map<uint32, uint32> gameObjectRespawnDelays;     // entry
    std::multimap<uint32, uint32> transportPathRefreshes;   // taxi path, keyframe
    std::unordered_map<uint32, uint32> auctionHouses;       // faction template
    std::map<std::pair<uint32, uint32>, uint32> trainerRefusalTexts;    // trainer type, trainer class
    std::unordered_map<uint32, uint32> factionFallbacks;
    std::map<std::pair<uint32, uint32>, ShapeshiftDisplay> shapeshiftDisplays;  // form, native model (0: any other)
    std::unordered_map<uint32, uint32> spellChainCorrections;       // spell, next rank (0: in no chain)
    std::map<uint32, bool> duelArenaAreas;                  // area, outer ring
};

#endif
