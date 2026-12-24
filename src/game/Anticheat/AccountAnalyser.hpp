#ifndef MANGOS_ACCOUNT_ANALYSER_H
#define MANGOS_ACCOUNT_ANALYSER_H

#include "Common.h"

#include <array>
#include <atomic>
#include <functional>
#include <memory>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class QueryResult;
class WorldSession;

// what one login says about the computer behind it
struct AnalysisInfo
{
    uint32 fingerprint = 0;
    std::string ipAddress;
    std::string cpuType;
    uint32 activeCpus = 0;
    uint32 totalCpus = 0;
    uint32 pageSize = 0;
    uint32 timeZoneBias = 0;
    uint32 suiteMask = 0;
    uint32 mitPolicies = 0;
    uint32 numPhysicalPages = 0;
    uint32 sharedDataFlags = 0;
    uint32 unparkedCpuCount = 0;
    uint32 enclaveMask = 0;
    uint32 qpcData = 0;
    bool useExtendedData = false;
    bool useCpuData = false;

    // the hardware print, stored as system_fingerprint_usage.extendedHash
    std::size_t GetHash() const;
};

// Compares the computer of a login with the ones the account used before, and bans the accounts that show up with a
// hardware print on the auto ban list. Everything but the constructor runs on the world thread.
class AccountAnalyser
{
    public:
        explicit AccountAnalyser(WorldSession* session);

        // asks for the history of the account; done once, when the session first updates
        void LoadFromDB();
        // judges the current sample; comes back later if the history is not there yet
        void Initialize();
        void Update();

        void Enable() { m_enabled = true; }
        AnalysisInfo& GetCurrentSample() { return m_currentSample; }

        // startup: fills the hashes the log lacks and reads the marked and auto banned prints
        static void CheckExtendedHashes();
        static void MarkExtendedPrint(uint64 extendedPrint);
        static void AddAutoBanExtendedPrint(uint64 extendedPrint);

    private:
        static void LoadFingerprintsCallback(std::unique_ptr<QueryResult> result, uint32 accountId);
        static void LoadIPHistoryCallback(std::unique_ptr<QueryResult> result, uint32 accountId);

        static constexpr int LoadSteps = 2;

        WorldSession* m_session;
        uint32 m_accountId;
        int m_loadStep = 0;
        bool m_loadRequested = false;

        std::vector<AnalysisInfo> m_loadedSamples;
        std::unordered_set<uint32> m_fingerprintSampleLookup;
        std::unordered_map<std::string, std::pair<uint32, bool>> m_ipHistory;

        AnalysisInfo m_currentSample;
        bool m_enabled = false;                             // only if the client sent anything to compare

        uint32 m_totalLogins = 0;
        uint32 m_rescheduleTime = 0;

        static std::unordered_set<uint64> s_markedExtendedPrints;
        static std::unordered_set<uint64> s_autoBannedPrints;
};

#endif
