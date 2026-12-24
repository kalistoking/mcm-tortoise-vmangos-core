// SPDX-License-Identifier: GPL-2.0-or-later
// The War Effort's GM commands: they read and write the event's saved state.
#include "scriptPCH.h"
#include "Chat.h"
#include "ScriptObjects.h"
#include "Config/Config.h"
#include "events/war_effort_state.h"
#include "war_effort_collector.h"
#include <cstdlib>
#include "war_effort_ids.h"

namespace mod_event_war_effort
{
namespace
{
// The next number of the arguments; false when there is none.
bool NextUInt32(char** args, uint32& value)
{
    if (!args || !*args)
        return false;
    char* end = nullptr;
    unsigned long const parsed = std::strtoul(*args, &end, 10);
    if (end == *args || (*end && *end != ' '))
        return false;
    value = uint32(parsed);
    while (*end == ' ')
        ++end;
    *args = end;
    return true;
}

bool HandleInfo(ChatHandler* handler, char* /*args*/)
{
    sGameEventMgr.Update();

    uint32 stage = sObjectMgr.GetSavedVariable(VAR_WE_STAGE, WAR_EFFORT_STAGE_COLLECTION);
    handler->PSendSysMessage("Stage: %s (%u)", WarEffortStageToString(stage), stage);

    uint32 lastStageTransitionTime = sObjectMgr.GetSavedVariable(VAR_WE_STAGE_TRANSITION_TIME, 0);
    handler->PSendSysMessage("Last Transition Time: %s (%u)", TimeToTimestampStr(lastStageTransitionTime).c_str(), lastStageTransitionTime);

    uint32 gongRingTime = sObjectMgr.GetSavedVariable(VAR_WE_GONG_TIME, 0);
    handler->PSendSysMessage("Gong Ring Time: %s (%u)", TimeToTimestampStr(gongRingTime).c_str(), gongRingTime);

    switch (stage)
    {
        case WAR_EFFORT_STAGE_COLLECTION:
        {
            uint32 lastAutoCompleteTime = sObjectMgr.GetSavedVariable(VAR_WE_AUTOCOMPLETE_TIME, 0);
            handler->PSendSysMessage("Last Auto Complete Time: %s (%u)", TimeToTimestampStr(lastAutoCompleteTime).c_str(), lastAutoCompleteTime);

            uint32 nextAutoCompleteIn = uint32(sConfig.GetIntDefault("WarEffortResourceCompletePeriod", 86400)) - (time(nullptr) - lastAutoCompleteTime);
            handler->PSendSysMessage("Next Auto Complete In: %s", secsToTimeString(nextAutoCompleteIn).c_str());

            uint32 remainingResources = 0;

            // Check all totals. If we're at the limit, start the moving.
            for (int i = 0; i < NUM_SHARED_OBJECTIVES; ++i)
            {
                WarEffortStockInfo info;
                if (GetWarEffortStockInfo(SharedObjectives[i].itemId, info, TEAM_ALLIANCE))
                {
                    ItemPrototype const* pProto = sObjectMgr.GetItemPrototype(SharedObjectives[i].itemId);

                    if (info.count < info.required)
                    {
                        ++remainingResources;
                        handler->PSendSysMessage("Alliance %s: %u / %u", handler->GetItemLink(pProto).c_str(), info.count, info.required);
                    }
                }

                if (GetWarEffortStockInfo(SharedObjectives[i].itemId, info, TEAM_HORDE))
                {
                    ItemPrototype const* pProto = sObjectMgr.GetItemPrototype(SharedObjectives[i].itemId);

                    if (info.count < info.required)
                    {
                        ++remainingResources;
                        handler->PSendSysMessage("Horde %s: %u / %u", handler->GetItemLink(pProto).c_str(), info.count, info.required);
                    }
                }
            }

            for (int i = 0; i < NUM_FACTION_OBJECTIVES; ++i)
            {
                WarEffortStockInfo info;
                if (GetWarEffortStockInfo(AllianceObjectives[i].itemId, info))
                {
                    ItemPrototype const* pProto = sObjectMgr.GetItemPrototype(AllianceObjectives[i].itemId);

                    if (info.count < info.required)
                    {
                        ++remainingResources;
                        handler->PSendSysMessage("Alliance %s: %u / %u", handler->GetItemLink(pProto).c_str(), info.count, info.required);
                    }
                }

                if (GetWarEffortStockInfo(HordeObjectives[i].itemId, info))
                {
                    ItemPrototype const* pProto = sObjectMgr.GetItemPrototype(HordeObjectives[i].itemId);

                    if (info.count < info.required)
                    {
                        ++remainingResources;
                        handler->PSendSysMessage("Horde %s: %u / %u", handler->GetItemLink(pProto).c_str(), info.count, info.required);
                    }
                }
            }

            handler->PSendSysMessage("Total Remaining Resources: %u", remainingResources);

            break;
        }
        case WAR_EFFORT_STAGE_MOVE_1:
        case WAR_EFFORT_STAGE_MOVE_2:
        case WAR_EFFORT_STAGE_MOVE_3:
        case WAR_EFFORT_STAGE_MOVE_4:
        case WAR_EFFORT_STAGE_MOVE_5:
        {
            uint32 nextAutoCompleteIn = WAR_EFFORT_MOVE_TRANSITION_TIME - (time(nullptr) - lastStageTransitionTime);
            handler->PSendSysMessage("Next Transition In: %s", secsToTimeString(nextAutoCompleteIn).c_str());
            break;
        }
        case WAR_EFFORT_STAGE_BATTLE:
        {
            uint32 nextTransitionIn = WAR_EFFORT_CH_ATTACK_TIME - (time(nullptr) - lastStageTransitionTime);
            handler->PSendSysMessage("Next Transition In: %s", secsToTimeString(nextTransitionIn).c_str());
            break;
        }
        case WAR_EFFORT_STAGE_CH_ATTACK:
        {
            uint32 nextTransitionIn = WAR_EFFORT_FINAL_BATTLE_TIME - (time(nullptr) - lastStageTransitionTime);
            handler->PSendSysMessage("Next Transition In: %s", secsToTimeString(nextTransitionIn).c_str());
            break;
        }
        case WAR_EFFORT_STAGE_FINALBATTLE:
        {
            uint32 nextTransitionIn = WAR_EFFORT_GONG_DURATION - (time(nullptr) - gongRingTime);
            handler->PSendSysMessage("Next Transition In: %s", secsToTimeString(nextTransitionIn).c_str());
            break;
        }
    }

    return true;
}

bool HandleSetGongTime(ChatHandler* handler, char* args)
{
    uint32 gongTime;
    if (!NextUInt32(&args, gongTime))
        return false;

    sObjectMgr.SetSavedVariable(VAR_WE_GONG_TIME, gongTime, true);
    handler->PSendSysMessage("War effort gong ring time set to '%s' (%u).", TimeToTimestampStr(gongTime).c_str(), gongTime);
    sGameEventMgr.Update();

    return true;
}

bool HandleSetStage(ChatHandler* handler, char* args)
{
    uint32 stage;
    if (!NextUInt32(&args, stage))
        return false;

    sObjectMgr.SetSavedVariable(VAR_WE_STAGE, stage, true);
    sObjectMgr.SetSavedVariable(VAR_WE_STAGE_TRANSITION_TIME, time(nullptr), true);
    handler->PSendSysMessage("War effort stage set to '%s' (%u).", WarEffortStageToString(stage), stage);
    sGameEventMgr.Update();

    return true;
}

bool HandleGetResource(ChatHandler* handler, char* args)
{
    uint32 resourceId = 0;
    uint32 team;

    if (!NextUInt32(&args, resourceId))
        return false;

    if (!NextUInt32(&args, team))
        team = 0;

    if (team > 1)
        return false;

    auto PrintResources = [handler](WarEffortStockInfo &info)
    {
        double Progress = (double)info.count / (double)info.required;
        handler->PSendSysMessage("\"%s\" [%u] Current [%u] Required [%u] Completed: %.03f", info.proto->Name1, info.proto->ItemId, info.count, info.required, Progress);
    };

    WarEffortStockInfo info;
    if (!GetWarEffortStockInfo(resourceId, info, TeamId(team)))
    {
        handler->PSendSysMessage("Error: resource with id \"%d\" not found", resourceId);
        return false;
    }

    PrintResources(info);

    return true;
}

bool HandleSetResource(ChatHandler* handler, char* args)
{
    uint32 resourceId = 0;
    uint32 resourceAmount = 0;
    uint32 team = 0;

    if (!NextUInt32(&args, resourceId))
    {
        handler->PSendSysMessage("Usage example .wareffortset 3575 1245");
        return false;
    }

    if (!NextUInt32(&args, resourceAmount))
    {
        handler->PSendSysMessage("Usage example .wareffortset 3575 1245");
        return false;
    }

    if (!NextUInt32(&args, team))
        team = 0;

    if (team > 1)
        return false;

    WarEffortStockInfo info;
    if (!GetWarEffortStockInfo(resourceId, info, TeamId(team)))
    {
        handler->PSendSysMessage("Error: resource with id \"%d\" not found", resourceId);
        return false;
    }

    uint32 PreviousResourceCount = info.count;
    sObjectMgr.SetSavedVariable(info.currentVar, resourceAmount, true);
    double Progress = (double)resourceAmount / (double)info.required;
    handler->PSendSysMessage("\"%s\" Previous count [%u] New count [%u] Completed: %.03f", info.proto->Name1, PreviousResourceCount, resourceAmount, Progress);
    return true;
}

ChatCommand Row(char const* name, uint8 sec, bool (*fn)(ChatHandler*, char*), ChatCommand* children = nullptr)
{
    ChatCommand command(name, sec, true, nullptr, "", children);
    command.ModuleHandler = fn;
    return command;
}

class WarEffortCommands : public CommandScript
{
public:
    WarEffortCommands() : CommandScript("mod-event-war-effort_commands") {}
    std::vector<ChatCommand> GetCommands() const override
    {
        static ChatCommand sub[] =
        {
            Row("info",        SEC_DEVELOPER, &HandleInfo),
            Row("setgongtime", SEC_DEVELOPER, &HandleSetGongTime),
            Row("setstage",    SEC_DEVELOPER, &HandleSetStage),
            Row("getresource", SEC_DEVELOPER, &HandleGetResource),
            Row("setresource", SEC_DEVELOPER, &HandleSetResource),
            Row(nullptr,       0,             nullptr)
        };
        return { Row("wareffort", SEC_DEVELOPER, nullptr, sub),
                 Row("wareffortget", SEC_ADMINISTRATOR, &HandleGetResource),
                 Row("wareffortset", SEC_ADMINISTRATOR, &HandleSetResource) };
    }
};
} // namespace

void AddWarEffortCommands()
{
    new WarEffortCommands();
}
} // namespace mod_event_war_effort
