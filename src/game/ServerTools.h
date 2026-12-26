/*
 * Server tools of the Tortoise core: whisper target limits, item log for restores, automatic character
 * dumps, the daily inventory copy and the suspicious activity statistics.
 */

#ifndef MANGOS_SERVER_TOOLS_H
#define MANGOS_SERVER_TOOLS_H

#include "Common.h"
#include "ObjectGuid.h"

#include <atomic>
#include <condition_variable>
#include <ctime>
#include <map>
#include <mutex>
#include <set>
#include <string>
#include <thread>
#include <unordered_map>

class Player;
class Unit;
class Item;
class MovementInfo;
class ChatHandler;

enum class LogItemAction : uint32
{
    Looted,
    Traded,
    TradeReceived,
    Mailed,
    MailReceived,
    Auctioned,
    Deleted,
    Sold,
    Disenchanted
};

enum class SuspiciousDetector
{
    All,
    Movement,
    Fishing,
    NpcKilled
};

class ServerTools
{
    public:
        void Initialize();                                  // after the config and the databases are up
        void Stop();

        // WhisperTargets.*, kept in `characters`.`whisper_targets`
        bool CanWhisper(uint32 accountId, uint32 targetGuid, uint32 accountLevel);

        // ItemRestoreLog.*, `characters`.`character_item_logs`
        void LogItem(Player const* player, Item const* item, LogItemAction action, uint32 count = 0);
        void ShowItemLog(ChatHandler& handler, uint32 playerGuid, uint32 itemEntry, uint32 limit);

        // BackupCharacterInventory, `characters`.`character_inventory_copy`
        void BackupCharacterInventory();

        // AutoPDump.*
        void ScheduleDumpAtCharEnum(uint32 guid, uint32 level);
        bool IsCharacterLocked(uint32 guid);

        // Suspicious.*
        void OnNpcKilled(Player* player, Unit* victim);
        void OnFishingAttempt(Player* player);
        void OnMovement(Player* player);
        void SetDetector(SuspiciousDetector which, bool on);
        void SetMovementDetectValue(float value) { m_movementThreshold = value; }
        float GetMovementDetectValue() const { return m_movementThreshold; }
        void Whitelist(ObjectGuid guid);
        std::set<ObjectGuid> GetWhitelist();
        void PrintActiveFishers(ChatHandler& handler);

    private:
        struct Tracker
        {
            uint32 mapId = 0;
            float x = 0.0f;
            float y = 0.0f;
            uint32 sampleTime = 0;
            uint32 lastMoveTime = 0;
            bool reportedSpeed = false;
        };
        struct Fishing
        {
            uint32 start = 0;
            uint32 last = 0;
            bool reported = false;
        };

        void Report(char const* type, Player* player, uint32 param1, uint32 param2, char const* note = nullptr);
        bool IsAloneInDungeon(Player* player);
        void DumpWorker();
        void LoadOldDumps();

        std::mutex m_whisperLock;
        std::unordered_map<uint32 /*accountId*/, std::unordered_map<uint32 /*targetGuid*/, time_t>> m_whisperTargets;

        std::mutex m_dumpLock;
        std::condition_variable m_dumpWake;
        std::set<uint32> m_dumpPending;
        std::set<uint32> m_dumpLocked;
        std::map<uint32, time_t> m_dumpTimes;              // newest dump of a character
        std::thread m_dumpThread;
        std::atomic<bool> m_stop{false};
        std::string m_dumpDirectory;

        std::mutex m_suspiciousLock;
        std::unordered_map<uint32, Tracker> m_trackers;
        std::unordered_map<uint32, Fishing> m_fishing;
        std::set<ObjectGuid> m_whitelist;
        bool m_enabled = false;
        bool m_movementEnabled = false;
        bool m_fishingEnabled = false;
        bool m_npcKilledEnabled = false;
        float m_movementThreshold = 100.0f;
};

extern ServerTools sServerTools;

#endif
