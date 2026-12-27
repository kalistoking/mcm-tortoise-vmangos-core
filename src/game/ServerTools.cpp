#include "ServerTools.h"

#include "AccountMgr.h"
#include "Chat.h"
#include "Mcm/McmHookCall.h"
#include "Config/Config.h"
#include "Creature.h"
#include "Database/DatabaseEnv.h"
#include "Group.h"
#include "Item.h"
#include "Log.h"
#include "Map.h"
#include "ObjectAccessor.h"
#include "ObjectMgr.h"
#include "Player.h"
#include "PlayerDump.h"
#include "Timer.h"
#include "World.h"
#include "WorldSession.h"

#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>

#ifdef WIN32
#include <windows.h>
#include <direct.h>
#else
#include <dirent.h>
#include <sys/stat.h>
#include <sys/types.h>
#endif

ServerTools sServerTools;

void ServerTools::Initialize()
{
    CharacterDatabase.Execute("DELETE FROM `whisper_targets` WHERE `time` + 604800 < UNIX_TIMESTAMP()");

    m_enabled = sWorld.getConfig(CONFIG_BOOL_SUSPICIOUS_ENABLE);
    m_movementEnabled = sWorld.getConfig(CONFIG_BOOL_SUSPICIOUS_MOVEMENT_ENABLE);
    m_fishingEnabled = sWorld.getConfig(CONFIG_BOOL_SUSPICIOUS_FISHING_ENABLE);
    m_npcKilledEnabled = sWorld.getConfig(CONFIG_BOOL_SUSPICIOUS_NPC_KILLED_ENABLE);
    m_movementThreshold = sWorld.getConfig(CONFIG_FLOAT_SUSPICIOUS_MOVEMENT_SPEED);

    m_dumpDirectory = sConfig.GetStringDefault("PDumpDir", "pdump");
#ifdef WIN32
    _mkdir(m_dumpDirectory.c_str());
#else
    mkdir(m_dumpDirectory.c_str(), 0750);
#endif
    LoadOldDumps();
    m_stop = false;
    m_dumpThread = std::thread(&ServerTools::DumpWorker, this);
}

void ServerTools::Stop()
{
    {
        std::lock_guard<std::mutex> guard(m_dumpLock);
        m_stop = true;
    }
    m_dumpWake.notify_all();
    if (m_dumpThread.joinable())
        m_dumpThread.join();
}

// ---------------------------------------------------------------------------------------------------------------------
// Whisper targets

bool ServerTools::CanWhisper(uint32 accountId, uint32 targetGuid, uint32 accountLevel)
{
    uint32 const maxTargets = sWorld.getConfig(CONFIG_UINT32_WHISPER_TARGETS_MAX);
    if (!maxTargets || accountLevel >= sWorld.getConfig(CONFIG_UINT32_WHISPER_TARGETS_BYPASS_LEVEL))
        return true;

    std::lock_guard<std::mutex> guard(m_whisperLock);

    auto found = m_whisperTargets.find(accountId);
    if (found == m_whisperTargets.end())
    {
        found = m_whisperTargets.emplace(accountId, std::unordered_map<uint32, time_t>()).first;
        if (std::unique_ptr<QueryResult> result = CharacterDatabase.PQuery("SELECT `target_guid`, `time` FROM `whisper_targets` WHERE `account` = %u", accountId))
        {
            do
            {
                Field* fields = result->Fetch();
                found->second[fields[0].GetUInt32()] = fields[1].GetUInt32();
            }
            while (result->NextRow());
        }
    }

    auto& targets = found->second;
    if (targets.find(targetGuid) != targets.end())
        return true;

    time_t const now = time(nullptr);
    if (targets.size() >= maxTargets)
    {
        time_t const decay = sWorld.getConfig(CONFIG_UINT32_WHISPER_TARGETS_DECAY);
        for (auto itr = targets.begin(); itr != targets.end();)
        {
            if (now - itr->second >= decay)
            {
                CharacterDatabase.PExecute("DELETE FROM `whisper_targets` WHERE `account` = %u AND `target_guid` = %u", accountId, itr->first);
                itr = targets.erase(itr);
            }
            else
                ++itr;
        }
    }

    if (targets.size() >= maxTargets)
        return false;

    targets[targetGuid] = now;
    CharacterDatabase.PExecute("REPLACE INTO `whisper_targets` (`account`, `target_guid`, `time`) VALUES (%u, %u, %u)", accountId, targetGuid, uint32(now));
    return true;
}

// ---------------------------------------------------------------------------------------------------------------------
// Item log

void ServerTools::LogItem(Player const* player, Item const* item, LogItemAction action, uint32 count)
{
    if (!player || !item)
        return;

    ItemPrototype const* proto = item->GetProto();
    if (proto->Quality < sWorld.getConfig(CONFIG_UINT32_ITEM_RESTORE_LOG_QUALITY) &&
        !(proto->Class == ITEM_CLASS_QUEST && sWorld.getConfig(CONFIG_BOOL_ITEM_RESTORE_LOG_QUEST_ITEMS)))
        return;

    CharacterDatabase.PExecute("INSERT INTO `character_item_logs` (`playerLowGuid`, `itemLowGuid`, `itemEntry`, `itemCount`, `action`, `timestamp`) VALUES (%u, %u, %u, %u, %u, %u)",
        player->GetGUIDLow(), item->GetGUIDLow(), item->GetEntry(), count ? count : item->GetCount(), uint32(action), uint32(time(nullptr)));
}

void ServerTools::ShowItemLog(ChatHandler& handler, uint32 playerGuid, uint32 itemEntry, uint32 limit)
{
    static char const* const names[] = { "looted", "traded away", "received in trade", "mailed", "received by mail", "auctioned", "deleted", "sold", "disenchanted" };

    std::unique_ptr<QueryResult> result = CharacterDatabase.PQuery(
        "SELECT `itemLowGuid`, `itemEntry`, `itemCount`, `action`, FROM_UNIXTIME(`timestamp`) FROM `character_item_logs` "
        "WHERE `playerLowGuid` = %u AND (%u = 0 OR `itemEntry` = %u) ORDER BY `timestamp` DESC LIMIT %u",
        playerGuid, itemEntry, itemEntry, limit);
    if (!result)
    {
        handler.SendSysMessage("No item log entries.");
        return;
    }

    do
    {
        Field* fields = result->Fetch();
        uint32 const action = fields[3].GetUInt32();
        handler.PSendSysMessage("%s: item %u (guid %u) x%u %s", fields[4].GetCppString().c_str(), fields[1].GetUInt32(),
            fields[0].GetUInt32(), fields[2].GetUInt32(), action < 9 ? names[action] : "?");
    }
    while (result->NextRow());
}

// ---------------------------------------------------------------------------------------------------------------------
// Backups

void ServerTools::BackupCharacterInventory()
{
    if (!sWorld.getConfig(CONFIG_BOOL_BACKUP_CHARACTER_INVENTORY))
        return;

    CharacterDatabase.DirectPExecute("TRUNCATE `character_inventory_copy`");
    CharacterDatabase.DirectPExecute("INSERT INTO `character_inventory_copy` SELECT * FROM `character_inventory`");
}

// Old dumps: delete the expired ones and the older duplicates of the same week, remember the rest.
void ServerTools::LoadOldDumps()
{
    std::vector<std::string> names;
#ifdef WIN32
    WIN32_FIND_DATAA data;
    HANDLE handle = FindFirstFileA((m_dumpDirectory + "\\Char*.bak").c_str(), &data);
    if (handle != INVALID_HANDLE_VALUE)
    {
        do
            names.push_back(data.cFileName);
        while (FindNextFileA(handle, &data));
        FindClose(handle);
    }
#else
    if (DIR* dir = opendir(m_dumpDirectory.c_str()))
    {
        while (dirent* entry = readdir(dir))
            names.push_back(entry->d_name);
        closedir(dir);
    }
#endif

    uint32 const keepDays = sWorld.getConfig(CONFIG_UINT32_AUTO_PDUMP_DELETE_AFTER_DAYS);
    std::lock_guard<std::mutex> guard(m_dumpLock);
    for (std::string const& name : names)
    {
        uint32 guid = 0;
        uint32 stamp = 0;
        if (std::sscanf(name.c_str(), "Char%u-%u.bak", &guid, &stamp) != 2)
            continue;

        bool const expired = keepDays && time_t(stamp) + time_t(keepDays) * DAY < time(nullptr);
        auto known = m_dumpTimes.find(guid);
        bool const duplicate = known != m_dumpTimes.end() && std::abs(long(known->second - time_t(stamp))) < long(WEEK);
        if (expired || duplicate)
            std::remove((m_dumpDirectory + "/" + name).c_str());
        else
            m_dumpTimes[guid] = stamp;
    }
}

void ServerTools::ScheduleDumpAtCharEnum(uint32 guid, uint32 level)
{
    if (level <= sWorld.getConfig(CONFIG_UINT32_AUTO_PDUMP_MIN_CHAR_LEVEL))
        return;

    std::lock_guard<std::mutex> guard(m_dumpLock);
    auto known = m_dumpTimes.find(guid);
    if (known != m_dumpTimes.end() && time(nullptr) - known->second < time_t(WEEK))
        return;

    m_dumpPending.insert(guid);
    m_dumpLocked.insert(guid);
    m_dumpWake.notify_one();
}

bool ServerTools::IsCharacterLocked(uint32 guid)
{
    std::lock_guard<std::mutex> guard(m_dumpLock);
    return m_dumpLocked.count(guid) != 0;
}

void ServerTools::DumpWorker()
{
    CharacterDatabase.ThreadStart();
    while (!m_stop)
    {
        // Woken as soon as a dump is asked for: the character cannot be entered until it is written.
        std::set<uint32> pending;
        {
            std::unique_lock<std::mutex> guard(m_dumpLock);
            m_dumpWake.wait(guard, [this] { return m_stop || !m_dumpPending.empty(); });
            if (m_stop)
                break;
            pending.swap(m_dumpPending);
        }

        for (uint32 guid : pending)
        {
            time_t const now = time(nullptr);
            std::string const file = m_dumpDirectory + "/Char" + std::to_string(guid) + "-" + std::to_string(uint32(now)) + ".bak";
            if (PlayerDumpWriter().WriteDump(file, guid) != DUMP_SUCCESS)
                sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Failed to dump character %u.", guid);

            std::lock_guard<std::mutex> guard(m_dumpLock);
            m_dumpLocked.erase(guid);
            m_dumpTimes[guid] = now;
        }
    }
    CharacterDatabase.ThreadEnd();
}

// ---------------------------------------------------------------------------------------------------------------------
// Suspicious activity

void ServerTools::SetDetector(SuspiciousDetector which, bool on)
{
    switch (which)
    {
        case SuspiciousDetector::All: m_enabled = on; break;
        case SuspiciousDetector::Movement: m_movementEnabled = on; break;
        case SuspiciousDetector::Fishing: m_fishingEnabled = on; break;
        case SuspiciousDetector::NpcKilled: m_npcKilledEnabled = on; break;
    }
}

void ServerTools::Whitelist(ObjectGuid guid)
{
    std::lock_guard<std::mutex> guard(m_suspiciousLock);
    m_whitelist.insert(guid);
}

std::set<ObjectGuid> ServerTools::GetWhitelist()
{
    std::lock_guard<std::mutex> guard(m_suspiciousLock);
    return m_whitelist;
}

// Tells the game masters who asked for it (.sus notify).
void ServerTools::Report(char const* type, Player* player, uint32 param1, uint32 param2, char const* note)
{
    {
        std::lock_guard<std::mutex> guard(m_suspiciousLock);
        if (m_whitelist.count(player->GetObjectGuid()))
            return;
    }

    std::string message = std::string("[Suspicious]: Player: |cffffc0c0|Hplayer:") + player->GetName() + "|h[" + player->GetName() + "]|h|r" +
        " IP: " + player->GetSession()->GetRemoteAddress() +
        " Account ID: " + std::to_string(player->GetSession()->GetAccountId()) +
        " Action: " + type +
        " Param 1: " + std::to_string(param1) +
        " Param 2: " + std::to_string(param2);
    if (note)
        message += std::string(" ") + note;

    sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "%s", message.c_str());
    McmStaffAlert(MCM_STAFF_ALERT_SUSPICIOUS, message.c_str());

    for (auto const& itr : sWorld.GetAllSessions())
    {
        WorldSession* session = itr.second;
        if (session && session->GetPlayer() && session->GetPlayer()->IsInWorld() && session->GetSecurity() > SEC_PLAYER &&
            (session->GetAccountFlags() & ACCOUNT_FLAG_SHOW_SUSPICIOUS))
            ChatHandler(session).SendSysMessage(message.c_str());
    }
}

// Nobody else of the group who moved in the last few minutes is on the same map.
bool ServerTools::IsAloneInDungeon(Player* player)
{
    Group* group = player->GetGroup();
    if (!group)
        return true;

    uint32 const now = WorldTimer::getMSTime();
    for (GroupReference* itr = group->GetFirstMember(); itr; itr = itr->next())
    {
        Player* member = itr->getSource();
        if (!member || member == player || member->FindMap() != player->FindMap())
            continue;

        std::lock_guard<std::mutex> guard(m_suspiciousLock);
        auto tracker = m_trackers.find(member->GetGUIDLow());
        if (tracker != m_trackers.end() && WorldTimer::getMSTimeDiff(tracker->second.lastMoveTime, now) < 5 * MINUTE * IN_MILLISECONDS)
            return false;
    }
    return true;
}

void ServerTools::OnNpcKilled(Player* player, Unit* victim)
{
    if (!m_enabled || !m_npcKilledEnabled || player->IsGameMaster() || !player->GetMap()->IsDungeon())
        return;

    Creature* creature = victim->ToCreature();
    if (!creature || !creature->IsElite() || player->GetLevel() >= victim->GetLevel() + 3 || !IsAloneInDungeon(player))
        return;

    Report("KILL_ELITE", player, creature->GetEntry(), 0, creature->GetName());
}

void ServerTools::OnFishingAttempt(Player* player)
{
    if (!m_enabled || !m_fishingEnabled)
        return;

    bool report = false;
    uint32 start = 0;
    uint32 const now = WorldTimer::getMSTime();
    {
        std::lock_guard<std::mutex> guard(m_suspiciousLock);
        Fishing& fishing = m_fishing[player->GetGUIDLow()];
        // A new session after a minute without an attempt
        if (!fishing.start || WorldTimer::getMSTimeDiff(fishing.last, now) > 1 * MINUTE * IN_MILLISECONDS)
        {
            fishing.start = now;
            fishing.reported = false;
        }
        fishing.last = now;
        start = fishing.start;
        if (!fishing.reported && WorldTimer::getMSTimeDiff(fishing.start, now) > 30 * MINUTE * IN_MILLISECONDS)
            report = fishing.reported = true;
    }

    if (report)
        Report("FISHING_TOO_LONG", player, start, now);
}

// Speed over at least a second of the reported positions.
void ServerTools::OnMovement(Player* player)
{
    if (!m_enabled)
        return;

    uint32 speed = 0;
    bool report = false;
    uint32 const now = WorldTimer::getMSTime();
    {
        std::lock_guard<std::mutex> guard(m_suspiciousLock);
        Tracker& tracker = m_trackers[player->GetGUIDLow()];
        tracker.lastMoveTime = now;

        uint32 const diff = WorldTimer::getMSTimeDiff(tracker.sampleTime, now);
        bool const restart = !tracker.sampleTime || tracker.mapId != player->GetMapId() || player->IsTaxiFlying() ||
            player->GetTransport() || sObjectMgr.GetMapTrait(player->GetMapId()).noMovementSample;
        if (!restart && diff <= 1000)
            return;

        if (!restart)
        {
            float const dx = player->GetPositionX() - tracker.x;
            float const dy = player->GetPositionY() - tracker.y;
            float const velocity = std::sqrt(dx * dx + dy * dy) * 1000.0f / diff;
            if (m_movementEnabled && !tracker.reportedSpeed && !player->IsGameMaster() && velocity > m_movementThreshold)
            {
                report = tracker.reportedSpeed = true;
                speed = uint32(std::lround(velocity));
            }
        }
        tracker.mapId = player->GetMapId();
        tracker.x = player->GetPositionX();
        tracker.y = player->GetPositionY();
        tracker.sampleTime = now;
    }

    if (report)
        Report("MOVING_TOO_FAST", player, speed, uint32(std::lround(m_movementThreshold)));
}

void ServerTools::PrintActiveFishers(ChatHandler& handler)
{
    uint32 const now = WorldTimer::getMSTime();
    std::lock_guard<std::mutex> guard(m_suspiciousLock);
    for (auto const& itr : m_fishing)
    {
        if (WorldTimer::getMSTimeDiff(itr.second.last, now) > 1 * MINUTE * IN_MILLISECONDS)
            continue;

        if (Player* fisher = sObjectMgr.GetPlayer(ObjectGuid(HIGHGUID_PLAYER, itr.first)))
            handler.PSendSysMessage("Player: %s Start fishing %u Last attempt %u", fisher->GetName(),
                WorldTimer::getMSTimeDiff(itr.second.start, now) / IN_MILLISECONDS,
                WorldTimer::getMSTimeDiff(itr.second.last, now) / IN_MILLISECONDS);
    }
}

// ---------------------------------------------------------------------------------------------------------------------
// Commands

bool ChatHandler::HandleSuspiciousEnableCommand(char* args)
{
    bool on;
    if (!ExtractOnOff(&args, on))
        return false;
    sServerTools.SetDetector(SuspiciousDetector::All, on);
    PSendSysMessage("Suspicious statistic global detection is %s", on ? "on" : "off");
    return true;
}

bool ChatHandler::HandleSuspiciousMovementEnableCommand(char* args)
{
    bool on;
    if (!ExtractOnOff(&args, on))
        return false;
    sServerTools.SetDetector(SuspiciousDetector::Movement, on);
    PSendSysMessage("Suspicious statistic movement anomaly detection is %s", on ? "on" : "off");
    return true;
}

bool ChatHandler::HandleSuspiciousFishingEnableCommand(char* args)
{
    bool on;
    if (!ExtractOnOff(&args, on))
        return false;
    sServerTools.SetDetector(SuspiciousDetector::Fishing, on);
    PSendSysMessage("Suspicious statistic fishing detection is %s", on ? "on" : "off");
    return true;
}

bool ChatHandler::HandleSuspiciousKilledNpcCommand(char* args)
{
    bool on;
    if (!ExtractOnOff(&args, on))
        return false;
    sServerTools.SetDetector(SuspiciousDetector::NpcKilled, on);
    PSendSysMessage("Suspicious statistic NPC kill detection is %s", on ? "on" : "off");
    return true;
}

bool ChatHandler::HandleSuspiciousMovementValueCommand(char* args)
{
    float value;
    if (!ExtractFloat(&args, value))
    {
        PSendSysMessage("Current detection value is %f", sServerTools.GetMovementDetectValue());
        return true;
    }
    sServerTools.SetMovementDetectValue(value);
    PSendSysMessage("Suspicious statistic movement detection value set to %f", value);
    return true;
}

bool ChatHandler::HandleSuspiciousWhitelistCommand(char* args)
{
    char* name = ExtractQuotedOrLiteralArg(&args);
    if (!name)
    {
        SendSysMessage("All players in list:");
        for (ObjectGuid const& guid : sServerTools.GetWhitelist())
        {
            std::string playerName;
            if (sObjectMgr.GetPlayerNameByGUID(guid, playerName))
                SendSysMessage(playerName.c_str());
        }
        return true;
    }

    ObjectGuid const guid = sObjectMgr.GetPlayerGuidByName(name);
    if (guid.IsEmpty())
    {
        PSendSysMessage("Can't find guid for player %s", name);
        return false;
    }
    sServerTools.Whitelist(guid);
    PSendSysMessage("Adding player %s to whitelist", name);
    return true;
}

bool ChatHandler::HandleSuspiciousNotifyCommand(char* args)
{
    bool on;
    if (!ExtractOnOff(&args, on))
        return false;

    uint32 const flag = ACCOUNT_FLAG_SHOW_SUSPICIOUS;
    uint32 const flags = m_session->GetAccountFlags();
    m_session->SetAccountFlags(on ? flags | flag : flags & ~flag);
    LoginDatabase.PExecute("UPDATE `account` SET `flags` = (`flags` & ~%u) | %u WHERE `id` = %u",
        flag, on ? flag : 0u, m_session->GetAccountId());
    PSendSysMessage("Suspicious statistic messages will be %s", on ? "shown" : "hidden");
    return true;
}

bool ChatHandler::HandleSuspiciousFishersCommand(char* /*args*/)
{
    sServerTools.PrintActiveFishers(*this);
    return true;
}

// .itemlog <player> [item entry] [count]
bool ChatHandler::HandleItemLogCommand(char* args)
{
    char* name = ExtractQuotedOrLiteralArg(&args);
    if (!name)
        return false;

    ObjectGuid const guid = sObjectMgr.GetPlayerGuidByName(name);
    if (guid.IsEmpty())
    {
        PSendSysMessage("Can't find guid for player %s", name);
        return false;
    }

    uint32 itemEntry = 0;
    uint32 limit = 20;
    ExtractUInt32(&args, itemEntry);
    ExtractUInt32(&args, limit);
    sServerTools.ShowItemLog(*this, guid.GetCounter(), itemEntry, limit);
    return true;
}
