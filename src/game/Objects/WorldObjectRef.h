#pragma once

#include "Creature.h"
#include "GameObject.h"
#include "Map.h"
#include "MapManager.h"
#include "ObjectAccessor.h"
#include "Player.h"

// What a delayed event keeps of an object other than the one whose queue it sits on: how to find it again, not its
// address. The object may be gone by the time the event runs; every Get can return nullptr.
class WorldObjectRef
{
public:
    explicit WorldObjectRef(WorldObject const* object) :
        m_guid(object ? object->GetObjectGuid() : ObjectGuid()),
        m_mapId(object ? object->GetMapId() : 0),
        m_instanceId(object ? object->GetInstanceId() : 0) {}

    Creature* GetCreature() const
    {
        Map* map = GetMap();
        return map ? map->GetCreature(m_guid) : nullptr;
    }

    GameObject* GetGameObject() const
    {
        Map* map = GetMap();
        return map ? map->GetGameObject(m_guid) : nullptr;
    }

    Player* GetPlayer() const { return m_guid ? ObjectAccessor::FindPlayer(m_guid) : nullptr; }

    // for a target that can be either
    Unit* GetUnit() const
    {
        if (m_guid.IsPlayer())
            return GetPlayer();
        return GetCreature();
    }

private:
    Map* GetMap() const { return m_guid ? sMapMgr.FindMap(m_mapId, m_instanceId) : nullptr; }

    ObjectGuid m_guid;
    uint32 m_mapId;
    uint32 m_instanceId;
};
