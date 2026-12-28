#include "CoreDataTables.h"
#include "Database/DatabaseEnv.h"
#include "Log.h"

#include <cmath>
#include <functional>
#include <memory>

CoreDataTables sCoreDataTables;

namespace
{
uint32 ForEachRow(char const* sql, std::function<void(Field*)> const& read)
{
    std::unique_ptr<QueryResult> result(WorldDatabase.Query(sql));
    uint32 count = 0;
    if (result)
    {
        do
        {
            read(result->Fetch());
            ++count;
        }
        while (result->NextRow());
    }
    return count;
}
}

void CoreDataTables::Load()
{
    m_mountSpots.clear();
    m_ghostForms.clear();
    m_raceChangeSpells.clear();
    m_raceCapitals.clear();
    m_oppositeRaces.clear();
    m_discountFactions.clear();
    m_keptAuraItems.clear();
    m_casterRules.clear();
    m_threatTotemIcons.clear();
    m_ghostSightAuras.clear();
    m_petDismissModels.clear();

    uint32 count = 0;
    count += ForEachRow("SELECT `display_id`, `x`, `y`, `z`, `radius` FROM `transport_mount_spot`", [this](Field* f)
    {
        m_mountSpots.push_back({ f[0].GetUInt32(), f[1].GetFloat(), f[2].GetFloat(), f[3].GetFloat(), f[4].GetFloat() });
    });
    count += ForEachRow("SELECT `known_spell`, `form_spell` FROM `race_ghost_form`", [this](Field* f)
    {
        m_ghostForms.push_back({ f[0].GetUInt32(), f[1].GetUInt32() });
    });
    count += ForEachRow("SELECT `class`, `race`, `slot`, `spell_id` FROM `race_change_spell`", [this](Field* f)
    {
        std::vector<uint32>& spells = m_raceChangeSpells[{ f[0].GetUInt8(), f[1].GetUInt8() }];
        uint32 const slot = f[2].GetUInt8();
        if (spells.size() <= slot)
            spells.resize(slot + 1, 0);
        spells[slot] = f[3].GetUInt32();
    });
    count += ForEachRow("SELECT `race`, `faction_id`, `map_id`, `zone_id`, `x`, `y`, `z`, `o` FROM `race_capital`", [this](Field* f)
    {
        m_raceCapitals[f[0].GetUInt8()] = { f[1].GetUInt32(), f[2].GetUInt32(), f[3].GetUInt32(),
                                            f[4].GetFloat(), f[5].GetFloat(), f[6].GetFloat(), f[7].GetFloat() };
    });
    count += ForEachRow("SELECT `race`, `opposite_race` FROM `race_opposite`", [this](Field* f)
    {
        m_oppositeRaces[f[0].GetUInt8()] = f[1].GetUInt8();
    });
    count += ForEachRow("SELECT `faction_id` FROM `vendor_discount_faction`", [this](Field* f)
    {
        m_discountFactions.insert(f[0].GetUInt32());
    });
    count += ForEachRow("SELECT `item_id` FROM `item_kept_aura`", [this](Field* f)
    {
        m_keptAuraItems.insert(f[0].GetUInt32());
    });
    count += ForEachRow("SELECT `class`, `spell_id`, `caster` FROM `class_caster_rule`", [this](Field* f)
    {
        m_casterRules.push_back({ f[0].GetUInt8(), f[1].GetUInt32(), f[2].GetUInt8() != 0 });
    });
    count += ForEachRow("SELECT `icon_id` FROM `totem_threat_icon`", [this](Field* f)
    {
        m_threatTotemIcons.insert(f[0].GetUInt32());
    });
    count += ForEachRow("SELECT `spell_id` FROM `ghost_sight_aura`", [this](Field* f)
    {
        m_ghostSightAuras.push_back(f[0].GetUInt32());
    });
    count += ForEachRow("SELECT `summon_spell`, `model_id` FROM `pet_dismiss_sound`", [this](Field* f)
    {
        m_petDismissModels[f[0].GetUInt32()] = f[1].GetUInt32();
    });

    sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, ">> Loaded %u rows of the id rule tables", count);
}

bool CoreDataTables::IsTransportMountSpot(uint32 displayId, float x, float y, float z) const
{
    for (MountSpot const& spot : m_mountSpots)
    {
        if (spot.displayId != displayId)
            continue;
        float const dx = x - spot.x;
        float const dy = y - spot.y;
        float const dz = z - spot.z;
        if (std::sqrt(dx * dx + dy * dy + dz * dz) < spot.radius)
            return true;
    }
    return false;
}

std::vector<uint32> const& CoreDataTables::GetRaceChangeSpells(uint8 classId, uint8 race) const
{
    static std::vector<uint32> const none;
    auto const itr = m_raceChangeSpells.find({ classId, race });
    return itr != m_raceChangeSpells.end() ? itr->second : none;
}

CoreDataTables::RaceCapital const* CoreDataTables::GetRaceCapital(uint8 race) const
{
    auto const itr = m_raceCapitals.find(race);
    return itr != m_raceCapitals.end() ? &itr->second : nullptr;
}

uint8 CoreDataTables::GetOppositeRace(uint8 race) const
{
    auto const itr = m_oppositeRaces.find(race);
    return itr != m_oppositeRaces.end() ? itr->second : 0;
}

uint32 CoreDataTables::GetPetDismissModel(uint32 summonSpellId) const
{
    auto const itr = m_petDismissModels.find(summonSpellId);
    return itr != m_petDismissModels.end() ? itr->second : 0;
}
