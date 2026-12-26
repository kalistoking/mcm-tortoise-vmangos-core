// SPDX-License-Identifier: GPL-2.0-or-later
// rows layer: the starters of the rows layer's own tables (area trigger, map player, aura, instance hook rows) and the polygon test.
// Ported from the TW core's ScriptMgr; the generic script is started through Map::ScriptsStart.
#include "McmTwDefine.h"
#include "McmScriptCommon.h"
#include "McmProfile.h"
#include "Spells/Spell.h"
#include "Spells/SpellAuras.h"
#include "ScriptMgr.h"
#include "Map.h"
#include "Player.h"
#include "Objects/GameObject.h"
#include "Conditions.h"

static bool StartGenericScriptOnPlayer(Player* pPlayer, Map* pMap, uint32 scriptId, bool atOnceOnly)
{
    auto const script = sGenericScripts.find(scriptId);
    if (script == sGenericScripts.end())
        return false;
    if (!atOnceOnly)
    {
        pMap->ScriptsStart(sGenericScripts, scriptId, pPlayer->GetObjectGuid(), pPlayer->GetObjectGuid());
        return true;
    }
    // The TW at-once semantics, used where the player is gone from the map when the queue runs (map leave): the steps with no delay run
    // inside the call with the player as source, the rest are queued as they are (a player no longer in the map resolves to nothing there).
    ScriptPickedTargets picked;
    for (auto const& step : script->second)
    {
        if (step.first == 0 && !(step.second.raw.data[4] & SF_GENERAL_DELAY_MS))
            pMap->ScriptCommandStartDirect(step.second, pPlayer, pPlayer, &picked);
        else
            pMap->ScriptCommandStart(step.second, step.first, pPlayer->GetObjectGuid(), pPlayer->GetObjectGuid());
    }
    return true;
}

void McmTwScripts::StartAreaTriggerGenericScripts(Player* pPlayer, uint32 triggerId) const
{
    auto const range = m_areaTriggerGenericScripts.equal_range(triggerId);
    for (auto itr = range.first; itr != range.second; ++itr)
    {
        AreaTriggerGenericScript const& row = itr->second;
        if ((row.flags & AT_GENERIC_ALIVE_ONLY) && !pPlayer->IsAlive())
            continue;
        if ((row.flags & AT_GENERIC_NOT_GM) && pPlayer->IsGameMaster())
            continue;
        if (row.conditionId && !IsConditionSatisfied(row.conditionId, pPlayer, pPlayer->GetMap(), pPlayer, CONDITION_FROM_AREATRIGGER))
        {
            sLog.Out(LOG_BASIC, LOG_LVL_DETAIL, "[mod-tortoise-db-scripts] area trigger %u: condition %u not met, script %u not started", triggerId, row.conditionId, row.scriptId);
            continue;
        }
        bool const started = StartGenericScriptOnPlayer(pPlayer, pPlayer->GetMap(), row.scriptId, false);
        sLog.Out(LOG_BASIC, LOG_LVL_DETAIL, "[mod-tortoise-db-scripts] area trigger %u: script %u %s", triggerId, row.scriptId, started ? "started" : "not found");
    }
}


std::vector<McmTwScripts::GameObjectUseGenericScript> const* McmTwScripts::GetGameObjectUseGenericScripts(GameObject const* go) const
{
    auto const itr = m_gameObjectUseGenericScripts.find(go->GetEntry());
    // a bound C++ script does what the rows stand in for
    if (itr == m_gameObjectUseGenericScripts.end() || sScriptMgr.HasGameObjectScript(go))
        return nullptr;
    return &itr->second;
}

bool McmTwScripts::UseGameObjectGenericScripts(GameObject* go, Unit* user) const
{
    auto const* rows = GetGameObjectUseGenericScripts(go);
    if (!rows)
        return false;

    // a gate row whose condition fails ends the use before any row's script starts
    for (GameObjectUseGenericScript const& row : *rows)
        if ((row.flags & GO_USE_GATE) && !IsConditionSatisfied(row.conditionId, user, go->GetMap(), go, CONDITION_FROM_GO_USE))
            return true;

    bool handled = false;
    for (GameObjectUseGenericScript const& row : *rows)
    {
        if (row.flags & (GO_USE_ON_RESPAWN | GO_USE_ON_SUMMON))
            continue;
        if (row.scriptId == 0)
            continue;
        // handled whether or not the condition passes (the C++ OnUse the row replaces always returned true)
        if (row.flags & GO_USE_HANDLED)
            handled = true;
        if (row.conditionId && !IsConditionSatisfied(row.conditionId, user, go->GetMap(), go, CONDITION_FROM_GO_USE))
            continue;
        // the C++ OnUse that returns false on a state: handled only when the condition passed
        if (row.flags & GO_USE_HANDLED_IF_MET)
            handled = true;
        go->GetMap()->ScriptsStart(sGenericScripts, row.scriptId, go->GetObjectGuid(), user->GetObjectGuid());
    }
    return handled;
}

void McmTwScripts::RespawnGameObjectGenericScripts(GameObject* go) const
{
    auto const* rows = GetGameObjectUseGenericScripts(go);
    if (!rows)
        return;
    for (GameObjectUseGenericScript const& row : *rows)
    {
        if (!(row.flags & GO_USE_ON_RESPAWN))
            continue;
        if (row.conditionId && !IsConditionSatisfied(row.conditionId, go, go->GetMap(), go, CONDITION_FROM_GO_USE))
            continue;
        go->GetMap()->ScriptsStart(sGenericScripts, row.scriptId, go->GetObjectGuid(), go->GetObjectGuid());
    }
}

void McmTwScripts::SummonGameObjectGenericScripts(GameObject* go, Unit* summoner) const
{
    auto const* rows = GetGameObjectUseGenericScripts(go);
    if (!rows || !summoner || !go->IsInWorld())
        return;
    for (GameObjectUseGenericScript const& row : *rows)
    {
        if (!(row.flags & GO_USE_ON_SUMMON))
            continue;
        if (row.conditionId && !IsConditionSatisfied(row.conditionId, summoner, go->GetMap(), go, CONDITION_FROM_GO_USE))
            continue;
        go->GetMap()->ScriptsStart(sGenericScripts, row.scriptId, go->GetObjectGuid(), summoner->GetObjectGuid());
    }
}

void McmTwScripts::StartMapPlayerScripts(Player* pPlayer, Map* pMap, MapPlayerScriptEvent event) const
{
    if (m_mapPlayerScripts.empty())
        return;

    auto const range = m_mapPlayerScripts.equal_range(pMap->GetId() * 2 + event);
    for (auto itr = range.first; itr != range.second; ++itr)
    {
        AreaTriggerGenericScript const& row = itr->second;
        if ((row.flags & AT_GENERIC_ALIVE_ONLY) && !pPlayer->IsAlive())
            continue;
        if ((row.flags & AT_GENERIC_NOT_GM) && pPlayer->IsGameMaster())
            continue;
        if (row.conditionId && !IsConditionSatisfied(row.conditionId, pPlayer, pMap, pPlayer, ConditionSource(13)))
            continue;
        StartGenericScriptOnPlayer(pPlayer, pMap, row.scriptId, event == MAP_PLAYER_LEAVE);
    }
}

// the tick rows of a map (map_player_script event 2) -- the Ashbringer poll every 5 s from the instance's creation
// Each row has its own countdown, put back at its interval less the overshoot when it runs out; the row then runs
// for every player in the map who passes its flags and condition (the first only, with AT_GENERIC_FIRST_ONLY), the player as source and target.
void McmTwScripts::UpdateMapPlayerTicks(Map* pMap, std::vector<uint32>& timers, uint32 diff) const
{
    auto const rows = m_mapPlayerTickScripts.find(pMap->GetId());
    if (rows == m_mapPlayerTickScripts.end())
        return;

    if (timers.size() != rows->second.size())               // the map's first update (or the rows were read again)
    {
        timers.clear();
        for (AreaTriggerGenericScript const& row : rows->second)
            timers.push_back(row.interval);
    }

    for (size_t i = 0; i < rows->second.size(); ++i)
    {
        AreaTriggerGenericScript const& row = rows->second[i];
        if (timers[i] > diff)
        {
            timers[i] -= diff;
            continue;
        }
        // The next tick keeps the period: the part of this update past the tick counts towards it (the rows count ticks, e.g. the
        // C'Thun stomach's 50 x 100 ms acid, which a put-back without the overshoot stretched by one update per tick). An update longer
        // than the interval runs the row once and keeps the phase.
        timers[i] = row.interval - (diff - timers[i]) % row.interval;

        // The scripts started below may add or remove players: take the list first.
        std::vector<ObjectGuid> players;
        Map::PlayerList const& playerList = pMap->GetPlayers();
        for (Map::PlayerList::const_iterator itr = playerList.begin(); itr != playerList.end(); ++itr)
            if (Player* pPlayer = itr->getSource())
                if (pPlayer->IsInWorld())
                    players.push_back(pPlayer->GetObjectGuid());

        for (ObjectGuid const& guid : players)
        {
            Player* pPlayer = pMap->GetPlayer(guid);
            if (!pPlayer || !pPlayer->IsInWorld())
                continue;
            if ((row.flags & AT_GENERIC_ALIVE_ONLY) && !pPlayer->IsAlive())
                continue;
            if ((row.flags & AT_GENERIC_NOT_GM) && pPlayer->IsGameMaster())
                continue;
            if (row.conditionId && !IsConditionSatisfied(row.conditionId, pPlayer, pMap, pPlayer, ConditionSource(13)))
                continue;
            StartGenericScriptOnPlayer(pPlayer, pMap, row.scriptId, false);
            if (row.flags & AT_GENERIC_FIRST_ONLY)
                break;
        }
    }
}



void McmTwScripts::StartAuraEventScripts(Aura* aura, AuraEvent event) const
{
    if (m_auraEventScripts.empty())
        return;

    // The key first: every aura's apply, remove and tick comes here, and most have no row.
    auto const range = m_auraEventScripts.equal_range(AuraEventKey(aura->GetId(), aura->GetEffIndex(), event));
    if (range.first == range.second)
        return;

    // A unit leaving the world has no map to run the steps on.
    Unit* target = aura->GetTarget();
    if (!target->IsInWorld())
        return;

    Unit* caster = aura->GetCaster();
    Map* map = target->GetMap();
    for (auto itr = range.first; itr != range.second; ++itr)
    {
        auto const script = sGenericScripts.find(itr->second);
        if (script == sGenericScripts.end())
            continue;
        {
            map->ScriptsStart(sGenericScripts, script->first, target->GetObjectGuid(), caster ? caster->GetObjectGuid() : ObjectGuid());   // GAP: the TW at-once step semantics are not on this core
            continue;
        }
    }
}

// the dispel effect, before it removes the holder (where a module's OnDispel runs). Source = the
// dispelled unit, target = the holder's caster if found, as for the other events; per holder, once per dispel.
void McmTwScripts::StartAuraDispelScripts(SpellAuraHolder* holder) const
{
    if (m_auraDispelScripts.empty())
        return;

    auto const range = m_auraDispelScripts.equal_range(holder->GetId());
    if (range.first == range.second)
        return;

    Unit* firstTarget = holder->GetTarget();
    if (!firstTarget->IsInWorld())
        return;

    // The holder is not touched after this: a step can remove the aura or kill the unit. The unit and the caster are
    // found again by guid before every step, as a step that kills or removes one must not leave a pointer to it.
    RunAuraDispelRange(range.first, range.second, firstTarget, holder->GetCasterGuid());
}

// event 6: the same scripts as event 4, started once the dispel effect has removed the holder (or its dispelled stacks), so a step that
// kills the unit finds no aura of the spell left to remove (and fires no event 5 for it). Source = the dispelled unit, target = the caster.
void McmTwScripts::StartAuraDispelAfterScripts(uint32 spellId, Unit* target, ObjectGuid casterGuid) const
{
    if (m_auraDispelAfterScripts.empty())
        return;

    auto const range = m_auraDispelAfterScripts.equal_range(spellId);
    if (range.first == range.second)
        return;

    if (!target->IsInWorld())
        return;

    RunAuraDispelRange(range.first, range.second, target, casterGuid);
}

void McmTwScripts::RunAuraDispelRange(std::unordered_multimap<uint32, uint32>::const_iterator first, std::unordered_multimap<uint32, uint32>::const_iterator last, Unit* firstTarget, ObjectGuid casterGuid) const
{
    Map* map = firstTarget->GetMap();
    ObjectGuid const targetGuid = firstTarget->GetObjectGuid();
    for (auto itr = first; itr != last; ++itr)
    {
        auto const script = sGenericScripts.find(itr->second);
        if (script == sGenericScripts.end())
            continue;
        {
            map->ScriptsStart(sGenericScripts, script->first, targetGuid, casterGuid);   // GAP: the TW at-once step semantics are not on this core
            continue;
        }
    }
}



bool McmTwScripts::IsInsideScriptPolygon(ScriptPolygon const& polygon, float x, float y)
{
    bool inside = false;
    uint32 const pointCount = uint32(polygon.xs.size());

    for (uint32 i = 0, j = pointCount - 1; i < pointCount; j = i++)
    {
        float const firstX = polygon.xs[i];
        float const firstY = polygon.ys[i];
        float const secondX = polygon.xs[j];
        float const secondY = polygon.ys[j];

        if ((firstY > y) != (secondY > y) &&
            x < (secondX - firstX) * (y - firstY) / (secondY - firstY) + firstX)
            inside = !inside;
    }

    return inside;
}

void McmTwScripts::StartInstanceHookScripts(Map* pMap, InstanceHookEvent event, uint32 entry, WorldObject* source, WorldObject* target) const
{
    if (m_instanceHookScripts.empty())
        return;

    // The key first: every creature of the dungeon comes here, and most have no row.
    auto const rows = m_instanceHookScripts.find(InstanceHookKey(pMap->GetId(), event, entry));
    if (rows == m_instanceHookScripts.end())
        return;

    // A step run now can kill or remove the source or the target: both are found again by guid before every row and
    // every step, as for an aura's dispel rows.
    ObjectGuid const sourceGuid = source->GetObjectGuid();
    ObjectGuid const targetGuid = target ? target->GetObjectGuid() : ObjectGuid();
    // GameObject::AddToWorld calls the gameobject create hook after the object is in the map's guid store but before
    // Object::AddToWorld marks it in world: that event takes the object as found (its steps all wait for the next update).
    bool const beingAdded = event == INSTANCE_HOOK_GAMEOBJECT_CREATE;
    auto const find = [pMap, sourceGuid, targetGuid, beingAdded](WorldObject*& src, WorldObject*& tgt)
    {
        src = pMap->GetWorldObject(sourceGuid);
        if (!src || (!beingAdded && !src->IsInWorld()))
            return false;
        tgt = targetGuid.IsEmpty() ? nullptr : (targetGuid == sourceGuid ? src : pMap->GetWorldObject(targetGuid));
        return true;
    };

    for (InstanceHookScript const& row : rows->second)
    {
        if (!find(source, target))
            return;
        if (row.conditionId && !IsConditionSatisfied(row.conditionId, target, pMap, source, ConditionSource(15)))
            continue;

        // A creature or a gameobject is created inside AddToWorld, often while its grid is loading: its steps all wait for the
        // map's next script update, where a summon or a search does not touch a grid being loaded.
        if (event == INSTANCE_HOOK_CREATURE_CREATE || event == INSTANCE_HOOK_GAMEOBJECT_CREATE)
        {
            pMap->ScriptsStart(sGenericScripts, row.scriptId, sourceGuid, targetGuid);
            continue;
        }

        // A creature's death and a spell cast are queued: their steps run at the end of the map update.
        // A player's death runs its undelayed steps in the call: OnPlayerDeath comes before the player's death state is set, and
        // steps run after it find a player off every threat list, who is not shown a new creature until his release timer starts.
        // The later steps are scheduled; a step at once that aborts stops the rest.
        auto const script = sGenericScripts.find(row.scriptId);
        if (script == sGenericScripts.end())
            continue;
        if (event != INSTANCE_HOOK_PLAYER_DEATH)
        {
            pMap->ScriptsStart(sGenericScripts, script->first, sourceGuid, targetGuid);   // GAP: the TW at-once step semantics are not on this core
            continue;
        }

        ScriptPickedTargets picked;
        for (auto const& step : script->second)
        {
            if (step.first != 0 || (step.second.raw.data[4] & (SF_GENERAL_DELAY_MS | SF_GENERAL_HOLD_WHILE_PLAYER_GONE)))
            {
                pMap->ScriptCommandStart(step.second, step.first, sourceGuid, targetGuid);
                continue;
            }
            if (!find(source, target))
                return;
            if (pMap->ScriptCommandStartDirect(step.second, source, target, &picked))
                break;
        }
    }
}

