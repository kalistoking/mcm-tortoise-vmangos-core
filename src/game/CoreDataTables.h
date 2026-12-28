// World tables of the rules the engine reads by id: places, items, factions and spells that are data, not code.
// Loaded once at startup, read-only afterwards.
#ifndef MANGOS_CORE_DATA_TABLES_H
#define MANGOS_CORE_DATA_TABLES_H

#include "Common.h"

#include <array>
#include <map>
#include <set>
#include <utility>
#include <vector>

class CoreDataTables
{
    public:
        struct MountSpot { uint32 displayId; float x, y, z, radius; };              // transport_mount_spot
        struct GhostForm { uint32 knownSpell; uint32 formSpell; };                  // race_ghost_form
        struct RaceCapital { uint32 factionId; uint32 mapId; uint32 zoneId; float x, y, z, o; };   // race_capital
        struct CasterRule { uint8 classId; uint32 spellId; bool caster; };          // class_caster_rule

        void Load();

        bool IsTransportMountSpot(uint32 displayId, float x, float y, float z) const;
        std::vector<GhostForm> const& GetGhostForms() const { return m_ghostForms; }
        std::vector<uint32> const& GetRaceChangeSpells(uint8 classId, uint8 race) const;    // by slot, 0 = none
        RaceCapital const* GetRaceCapital(uint8 race) const;
        uint8 GetOppositeRace(uint8 race) const;                                            // race_opposite, 0: none
        bool IsDiscountFaction(uint32 factionId) const { return m_discountFactions.count(factionId) != 0; }
        bool ItemKeepsAuras(uint32 itemId) const { return m_keptAuraItems.count(itemId) != 0; }
        std::vector<CasterRule> const& GetCasterRules() const { return m_casterRules; }
        bool IsThreatTotemIcon(uint32 iconId) const { return m_threatTotemIcons.count(iconId) != 0; }
        std::vector<uint32> const& GetGhostSightAuras() const { return m_ghostSightAuras; }
        uint32 GetPetDismissModel(uint32 summonSpellId) const;                             // 0: the display's model

    private:
        std::vector<MountSpot> m_mountSpots;
        std::vector<GhostForm> m_ghostForms;
        std::map<std::pair<uint8, uint8>, std::vector<uint32>> m_raceChangeSpells;
        std::map<uint8, RaceCapital> m_raceCapitals;
        std::map<uint8, uint8> m_oppositeRaces;
        std::set<uint32> m_discountFactions;
        std::set<uint32> m_keptAuraItems;
        std::vector<CasterRule> m_casterRules;
        std::set<uint32> m_threatTotemIcons;
        std::vector<uint32> m_ghostSightAuras;
        std::map<uint32, uint32> m_petDismissModels;
};

extern CoreDataTables sCoreDataTables;

#endif
