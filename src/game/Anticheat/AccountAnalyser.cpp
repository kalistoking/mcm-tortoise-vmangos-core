#include "AccountAnalyser.hpp"

#include "AccountMgr.h"
#include "Mcm/McmHookCall.h"
#include "Player.h"
#include "Database/DatabaseEnv.h"
#include "Database/DatabaseImpl.h"
#include "Language.h"
#include "Timer.h"
#include "World.h"
#include "WorldSession.h"

std::unordered_set<uint64> AccountAnalyser::s_markedExtendedPrints;
std::unordered_set<uint64> AccountAnalyser::s_autoBannedPrints;

namespace
{
    char const* const sampleColumns =
        "`id`, `fingerprint`, `ip`, `cputype`, `activecpus`, `totalcpus`, `pagesize`, `timezoneBias`, `suiteMask`, "
        "`mitigationPolicies`, `numberPhysicalPages`, `sharedDataFlags`, `unparkedProcessorCount`, `enclaveFeatureMask`, `qpcData`";

    AnalysisInfo ReadSample(Field* fields)
    {
        AnalysisInfo info;
        info.fingerprint      = fields[1].GetUInt32();
        info.ipAddress        = fields[2].GetCppString();
        info.cpuType          = fields[3].GetCppString();
        info.activeCpus       = fields[4].GetUInt32();
        info.totalCpus        = fields[5].GetUInt32();
        info.pageSize         = fields[6].GetUInt32();
        info.timeZoneBias     = fields[7].GetUInt32();
        info.suiteMask        = fields[8].GetUInt32();
        info.mitPolicies      = fields[9].GetUInt32();
        info.numPhysicalPages = fields[10].GetUInt32();
        info.sharedDataFlags  = fields[11].GetUInt32();
        info.unparkedCpuCount = fields[12].GetUInt32();
        info.enclaveMask      = fields[13].GetUInt32();
        info.qpcData          = fields[14].GetUInt32();

        info.useExtendedData = info.pageSize || info.timeZoneBias || info.suiteMask || info.mitPolicies || info.numPhysicalPages
            || info.sharedDataFlags || info.unparkedCpuCount || info.enclaveMask || info.qpcData;
        info.useCpuData = !info.cpuType.empty();
        return info;
    }

    std::array<uint32, 11> Attributes(AnalysisInfo const& info)
    {
        return { info.activeCpus, info.totalCpus, info.pageSize, info.timeZoneBias, info.suiteMask, info.mitPolicies,
            info.numPhysicalPages, info.sharedDataFlags, info.unparkedCpuCount, info.enclaveMask, info.qpcData };
    }

    // in the order of Attributes(); a different value of each attribute adds its weight once
    uint32 const attributeWeights[11] = { 40, 40, 50, 150, 150, 0, 100, 30, 30, 70, 120 };

    void SendAnalysisNotice(std::string const& message)
    {
        sWorld.SendGMText(LANG_GM_ANNOUNCE_COLOR, "Analysis", message.c_str());
    }
}

std::size_t AnalysisInfo::GetHash() const
{
    if (!useExtendedData)
        return 0;

    std::size_t seed = 0;
    for (uint32 value : Attributes(*this))
        seed ^= std::hash<uint32>{}(value) + 0x9e3779b9 + (seed << 6) + (seed >> 2);
    return seed;
}

AccountAnalyser::AccountAnalyser(WorldSession* session) : m_session(session), m_accountId(session->GetAccountId())
{
}

void AccountAnalyser::LoadFromDB()
{
    if (!m_enabled || m_loadRequested)
        return;
    m_loadRequested = true;

    LogsDatabase.AsyncPQuery(&AccountAnalyser::LoadFingerprintsCallback, m_accountId,
        "SELECT %s FROM `system_fingerprint_usage` WHERE `account` = %u", sampleColumns, m_accountId);
    LoginDatabase.AsyncPQuery(&AccountAnalyser::LoadIPHistoryCallback, m_accountId,
        "SELECT `account_ip`, `login_count`, SUM(`login_count`) FROM `account_ip_logins` WHERE `account_id` = %u ORDER BY `login_count` DESC", m_accountId);
}

void AccountAnalyser::LoadFingerprintsCallback(std::unique_ptr<QueryResult> result, uint32 accountId)
{
    WorldSession* session = sWorld.FindSession(accountId);
    if (!session)
        return;

    AccountAnalyser& analyser = session->GetAnalyser();
    if (result)
    {
        do
        {
            AnalysisInfo info = ReadSample(result->Fetch());
            analyser.m_fingerprintSampleLookup.insert(info.fingerprint);
            analyser.m_loadedSamples.push_back(std::move(info));
        }
        while (result->NextRow());
    }
    ++analyser.m_loadStep;
}

void AccountAnalyser::LoadIPHistoryCallback(std::unique_ptr<QueryResult> result, uint32 accountId)
{
    WorldSession* session = sWorld.FindSession(accountId);
    if (!session)
        return;

    AccountAnalyser& analyser = session->GetAnalyser();
    if (result)
    {
        uint32 totalLogins = 0;
        do
        {
            Field* fields = result->Fetch();
            std::string const ip = fields[0].GetCppString();
            uint32 const loginCount = fields[1].GetUInt32();
            if (!totalLogins)
                totalLogins = fields[2].GetUInt32();

            bool const trusted = loginCount >= totalLogins / 100 * sWorld.getConfig(CONFIG_UINT32_ACCOUNT_TRUSTED_IP_PERCENTAGE);
            analyser.m_ipHistory.insert({ ip, { loginCount, trusted } });
        }
        while (result->NextRow());
        analyser.m_totalLogins = totalLogins;
    }
    ++analyser.m_loadStep;
}

void AccountAnalyser::Update()
{
    if (m_rescheduleTime && WorldTimer::getMSTime() >= m_rescheduleTime)
    {
        m_rescheduleTime = 0;
        Initialize();
    }
}

void AccountAnalyser::Initialize()
{
    if (!m_enabled)
        return;

    if (m_loadStep != LoadSteps)                            // not loaded yet, try again in 500 ms
    {
        LoadFromDB();
        m_rescheduleTime = WorldTimer::getMSTime() + 500;
        return;
    }

    uint64 const extendedPrint = m_currentSample.GetHash();
    sAccountMgr.SetExtendedFingerprint(m_accountId, extendedPrint);

    if (s_markedExtendedPrints.count(extendedPrint))
    {
        std::string const notice = "Marked extended print logged in! " + std::to_string(extendedPrint) + " on account " + m_session->GetUsername()
            + " (ID " + std::to_string(m_accountId) + "). IP " + m_session->GetRemoteAddress() + ".";
        SendAnalysisNotice(notice);
        McmStaffAlert(MCM_STAFF_ALERT_CHEAT, notice.c_str());
    }

    if (s_autoBannedPrints.count(extendedPrint))
    {
        std::string const username = m_session->GetUsername();
        SendAnalysisNotice("Account " + username + " (" + std::to_string(m_accountId) + ") auto-banned for HWprint " + std::to_string(extendedPrint));
        sWorld.BanAccount(BAN_ACCOUNT, username, 0, "Auto-Ban HWprint " + std::to_string(extendedPrint), "Console");
        return;
    }

    if (m_totalLogins < 20 || m_loadedSamples.size() < 20)
        return;

    // a login from a trusted address is not looked at any further
    if (sWorld.getConfig(CONFIG_BOOL_ANALYSIS_ALLOW_RELAXED_IP))
    {
        // the addresses of the history are not compared: any trusted entry lets a current IPv4 address through, as in Tortoise
        uint32 octets[4] = {};
        if (sscanf(m_currentSample.ipAddress.c_str(), "%u.%u.%u.%u", &octets[0], &octets[1], &octets[2], &octets[3]) == 4 && octets[0] && octets[1])
            for (auto const& itr : m_ipHistory)
                if (itr.second.second)
                    return;
    }
    else
    {
        auto const itr = m_ipHistory.find(m_currentSample.ipAddress);
        if (itr != m_ipHistory.end() && itr->second.second)
            return;
    }

    uint32 susRating = 0;
    bool const detailedReport = sWorld.getConfig(CONFIG_BOOL_ANALYSIS_DO_SHARED_DATA_DETAILED_REPORT);

    if (!m_fingerprintSampleLookup.count(m_currentSample.fingerprint))
        susRating += sWorld.getConfig(CONFIG_UINT32_ANALYSIS_NO_FINGERPRINT_MATCH_WEIGHT);

    if (!m_currentSample.useExtendedData)
        susRating += sWorld.getConfig(CONFIG_UINT32_ANALYSIS_NO_EXTENDED_DATA_WEIGHT);
    else
    {
        bool foundHash = false;
        for (AnalysisInfo const& sample : m_loadedSamples)
        {
            if (sample.GetHash() == extendedPrint)
            {
                foundHash = true;
                break;
            }
        }

        if (foundHash && sWorld.getConfig(CONFIG_BOOL_ANALYSIS_STOP_ON_CORRECT_EXTENDED_DATA))
            return;

        if (!foundHash && !detailedReport)
            susRating += sWorld.getConfig(CONFIG_UINT32_ANALYSIS_NO_EXTENDED_DATA_MATCH_WEIGHT);
    }

    if (!m_currentSample.useCpuData)
        susRating += sWorld.getConfig(CONFIG_UINT32_ANALYSIS_NO_CPU_DATA_WEIGHT);
    else if (!detailedReport)
    {
        bool foundCpuType = false;
        for (AnalysisInfo const& sample : m_loadedSamples)
        {
            if (sample.cpuType == m_currentSample.cpuType)
            {
                foundCpuType = true;
                break;
            }
        }

        if (!foundCpuType)
            susRating += sWorld.getConfig(CONFIG_UINT32_ANALYSIS_NO_CPU_DATA_MATCH_WEIGHT);
    }

    if (detailedReport)
    {
        bool processed[11] = {};
        std::array<uint32, 11> const current = Attributes(m_currentSample);
        for (AnalysisInfo const& sample : m_loadedSamples)
        {
            std::array<uint32, 11> const loaded = Attributes(sample);
            for (size_t i = 0; i < loaded.size(); ++i)
            {
                if (!processed[i] && loaded[i] != current[i])
                {
                    susRating += attributeWeights[i];
                    processed[i] = true;
                }
            }
        }
    }

    if (McmHookWanted(MCM_HOOK_ACCOUNT_RATING))
    {
        std::string const character = m_session->GetPlayerName();
        McmHookAccountRating rating;
        McmHookInit(rating, MCM_HOOK_ACCOUNT_RATING);
        rating.character = character.c_str();
        rating.guid_low = m_session->GetPlayer() ? m_session->GetPlayer()->GetGUIDLow() : 0;
        rating.account_id = m_accountId;
        rating.rating = susRating;
        rating.threshold = sWorld.getConfig(CONFIG_UINT32_ANALYSIS_WARNING_THRESHOLD);
        McmFireHook(rating);
    }

    if (susRating >= sWorld.getConfig(CONFIG_UINT32_ANALYSIS_WARNING_THRESHOLD) && sWorld.getConfig(CONFIG_BOOL_ANALYSIS_AUTOMATIC_PUNISHMENT))
        m_session->MarkSuspicious();
}

void AccountAnalyser::CheckExtendedHashes()
{
    if (auto result = LogsDatabase.PQuery("SELECT %s FROM `system_fingerprint_usage` WHERE `extendedHash` = 0 AND `suiteMask` != 0", sampleColumns))
    {
        do
        {
            Field* fields = result->Fetch();
            LogsDatabase.DirectPExecute("UPDATE `system_fingerprint_usage` SET `extendedHash` = " UI64FMTD " WHERE `id` = %u",
                uint64(ReadSample(fields).GetHash()), fields[0].GetUInt32());
        }
        while (result->NextRow());
    }

    if (auto result = LoginDatabase.Query("SELECT `extendedPrint` FROM `hwprint_marks`"))
    {
        do
            s_markedExtendedPrints.insert(result->Fetch()[0].GetUInt64());
        while (result->NextRow());
    }

    if (auto result = LoginDatabase.Query("SELECT `extendedPrint` FROM `hwprint_autobans`"))
    {
        do
            s_autoBannedPrints.insert(result->Fetch()[0].GetUInt64());
        while (result->NextRow());
    }
}

void AccountAnalyser::MarkExtendedPrint(uint64 extendedPrint)
{
    if (s_markedExtendedPrints.insert(extendedPrint).second)
        LoginDatabase.PExecute("REPLACE INTO `hwprint_marks` (`extendedPrint`) VALUES (" UI64FMTD ")", extendedPrint);
}

void AccountAnalyser::AddAutoBanExtendedPrint(uint64 extendedPrint)
{
    if (s_autoBannedPrints.insert(extendedPrint).second)
        LoginDatabase.PExecute("REPLACE INTO `hwprint_autobans` (`extendedPrint`) VALUES (" UI64FMTD ")", extendedPrint);
}
