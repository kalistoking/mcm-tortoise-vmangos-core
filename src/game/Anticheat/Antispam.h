#ifndef ANTISPAM_H
#define ANTISPAM_H

#include "Anticheat.h"

#include <ctime>
#include <map>
#include <mutex>
#include <regex>
#include <set>
#include <unordered_map>
#include <vector>

// Chat spam filter of the Tortoise server: channel messages of low level characters are held,
// checked against the word lists and against flooding, and posted on the next world update.
class Antispam : public AntispamInterface
{
public:
    void loadData() override;
    void loadConfig() override;

    std::string normalizeMessage(std::string const& msg, uint32 mask = 0) override;
    bool processMessage(std::string const& msg, uint32 language, uint32 type, PlayerPointer from, std::string const& channelName) override;
    void update(uint32 diff) override;

    void mute(uint32 accountId) override;
    void unmute(uint32 accountId) override;
    void showMuted(WorldSession* session) override;

private:
    enum DetectType { DETECT_STANDARD, DETECT_SEPARATED, DETECT_FLOOD };
    enum { TYPE_NORMALIZED = 0, TYPE_ORIGINAL = 1, TYPE_MAX = 2 };

    struct Message
    {
        ObjectGuid from;
        uint32 account;
        Team team;
        uint32 language;
        std::string channel;
        std::string text;
        uint32 count;
        time_t time;
    };

    struct Counter
    {
        uint32 count;
        uint32 timeDiff;
        time_t timeLast;
        bool detect;
    };

    bool IsSpam(std::string const& text);
    bool CheckMessage(Message const& message);              // true: the message may be posted
    void Sanction(Message const& message, DetectType type);
    void EchoToSender(Message const& message);
    void Post(Message const& message);

    bool m_enabled = false;
    bool m_banEnabled = false;
    uint32 m_maxRestrictionLevel = 20;
    uint32 m_originalMask = 0;
    uint32 m_fullMask = 0;
    uint32 m_scoreThreshold = 4;
    uint32 m_chatMask = 0;
    uint32 m_detectThreshold = 3;
    uint32 m_repeatCount = 5;
    uint32 m_updateTimer = 60000;
    uint32 m_timer = 60000;
    uint32 m_blockSize = 5;
    float m_frequencyCount = 3.0f;
    float m_frequencyTime = 3.0f;

    std::set<std::string> m_blackList;
    std::vector<std::regex> m_regexBlackList;
    std::map<std::string, std::string> m_replacements;
    std::map<std::string, int32> m_scores[TYPE_MAX];
    std::map<std::wstring, std::wstring> m_unicode;

    std::set<uint32> m_muted;
    std::unordered_map<uint32, uint32> m_detections;
    std::unordered_map<uint32, Message> m_blocks;            // by sender
    std::unordered_map<uint32, Counter> m_counters;
    std::unordered_map<uint32, std::vector<std::string>> m_history;

    std::mutex m_queueLock;
    std::vector<Message> m_queue;
};

extern Antispam sAntispam;

#endif
