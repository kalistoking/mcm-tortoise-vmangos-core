#include "Antispam.h"

#include "Channel.h"
#include "ChannelMgr.h"
#include "Chat.h"
#include "Config/Config.h"
#include "Database/DatabaseEnv.h"
#include "Log.h"
#include "MasterPlayer.h"
#include "ObjectAccessor.h"
#include "World.h"
#include "WorldSession.h"

#include <algorithm>

Antispam sAntispam;

namespace
{
    enum NormalizeFlags
    {
        NF_CUT_COLOR        = 0x001,
        NF_REPLACE_WORDS    = 0x002,
        NF_CUT_SPACE        = 0x004,
        NF_CUT_CTRL         = 0x008,
        NF_CUT_PUNCT        = 0x010,
        NF_CUT_NUMBERS      = 0x020,
        NF_REPLACE_UNICODE  = 0x040,
        NF_REMOVE_REPEATS   = 0x080,
        NF_REMOVE_NON_LATIN = 0x100
    };

    uint32 const ANTISPAM_CHAT_CHANNEL_BIT = 2;            // bit of Antispam.ChatMask for channels

    template<class S>
    void ReplaceEvery(S& text, S const& from, S const& to)
    {
        if (from.empty())
            return;
        for (size_t pos = text.find(from); pos != S::npos; pos = text.find(from, pos + to.size()))
            text.replace(pos, from.size(), to);
    }
}

void Antispam::loadData()
{
    m_blackList.clear();
    m_regexBlackList.clear();
    if (auto result = LoginDatabase.Query("SELECT `word`, `regex` FROM `antispam_blacklist`"))
    {
        do
        {
            Field* fields = result->Fetch();
            if (fields[1].GetUInt8())
            {
                try
                {
                    m_regexBlackList.emplace_back(fields[0].GetCppString());
                }
                catch (std::regex_error const&)
                {
                    sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Antispam: bad pattern '%s' in `antispam_blacklist`.", fields[0].GetString());
                }
            }
            else
                m_blackList.insert(fields[0].GetCppString());
        }
        while (result->NextRow());
    }

    m_replacements.clear();
    if (auto result = LoginDatabase.Query("SELECT `from`, `to` FROM `antispam_replacement`"))
    {
        do
        {
            Field* fields = result->Fetch();
            m_replacements[fields[0].GetCppString()] = fields[1].GetCppString();
        }
        while (result->NextRow());
    }

    m_scores[TYPE_NORMALIZED].clear();
    m_scores[TYPE_ORIGINAL].clear();
    if (auto result = LoginDatabase.Query("SELECT `word`, `score`, `type` FROM `antispam_scores`"))
    {
        do
        {
            Field* fields = result->Fetch();
            if (fields[2].GetUInt8() < TYPE_MAX)
                m_scores[fields[2].GetUInt8()][fields[0].GetCppString()] = fields[1].GetInt32();
        }
        while (result->NextRow());
    }

    m_unicode.clear();
    if (auto result = LoginDatabase.Query("SELECT `from`, `to` FROM `antispam_unicode`"))
    {
        do
        {
            Field* fields = result->Fetch();
            m_unicode[std::wstring(1, wchar_t(fields[0].GetUInt32()))] = std::wstring(1, wchar_t(fields[1].GetUInt32()));
        }
        while (result->NextRow());
    }

    sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, ">> Antispam: %u words, %u patterns, %u replacements, %u scores, %u unicode symbols",
        uint32(m_blackList.size()), uint32(m_regexBlackList.size()), uint32(m_replacements.size()),
        uint32(m_scores[TYPE_NORMALIZED].size() + m_scores[TYPE_ORIGINAL].size()), uint32(m_unicode.size()));
}

void Antispam::loadConfig()
{
    m_enabled             = sConfig.GetBoolDefault("Antispam.Enable", true);
    m_banEnabled          = sConfig.GetBoolDefault("Antispam.BanEnable", false);
    m_maxRestrictionLevel = sConfig.GetIntDefault("Antispam.MaxRestrictionLevel", 20);
    m_originalMask        = sConfig.GetIntDefault("Antispam.OriginalNormalizeMask", 0);
    m_fullMask            = sConfig.GetIntDefault("Antispam.FullyNormalizeMask", 0);
    m_scoreThreshold      = sConfig.GetIntDefault("Antispam.ScoreThreshold", 4);
    m_chatMask            = sConfig.GetIntDefault("Antispam.ChatMask", 0);
    m_detectThreshold     = sConfig.GetIntDefault("Antispam.DetectThreshold", 3);
    m_repeatCount         = sConfig.GetIntDefault("Antispam.RepeatCount", 5);
    m_updateTimer         = sConfig.GetIntDefault("Antispam.UpdateTimer", 60000);
    m_blockSize           = sConfig.GetIntDefault("Antispam.MessageBlockSize", 5);
    m_frequencyTime       = float(std::max(1, sConfig.GetIntDefault("Antispam.FrequencyTime", 3)));
    m_frequencyCount      = float(sConfig.GetIntDefault("Antispam.FrequencyCount", 3));
    m_timer = m_updateTimer;

    if (m_enabled)
        loadData();
}

std::string Antispam::normalizeMessage(std::string const& msg, uint32 mask)
{
    std::string result = msg;

    if (!mask)
        mask = m_fullMask;

    if (mask & NF_CUT_COLOR)
    {
        static std::regex const color("(\\|c\\w{8})");
        static std::regex const link("(\\|H[\\w|\\W]{1,}\\|h)");
        result = std::regex_replace(result, color, "");
        ReplaceEvery(result, std::string("|h|r"), std::string());
        result = std::regex_replace(result, link, "");
    }

    if (mask & NF_REPLACE_WORDS)
        for (auto const& replacement : m_replacements)
            ReplaceEvery(result, replacement.first, replacement.second);

    if (mask & NF_CUT_CTRL)
    {
        static std::regex const ctrl("([[:cntrl:]]+)");
        result = std::regex_replace(result, ctrl, "");
    }

    if (mask & NF_CUT_PUNCT)
    {
        static std::regex const punct("([[:punct:]]+)");
        result = std::regex_replace(result, punct, "");
    }

    if (mask & NF_CUT_SPACE)
    {
        static std::regex const space("(\\s+|_)");
        result = std::regex_replace(result, space, "");
    }

    if (mask & NF_CUT_NUMBERS)
    {
        static std::regex const digits("(\\d+)");
        result = std::regex_replace(result, digits, "");
    }

    if (mask & NF_REPLACE_UNICODE)
    {
        std::wstring wide;
        Utf8toWStr(result, wide);
        wstrToUpper(wide);

        if (!isBasicLatinString(wide, true))
        {
            for (auto const& symbol : m_unicode)
                ReplaceEvery(wide, symbol.first, symbol.second);

            if (mask & NF_REMOVE_NON_LATIN)
                wide.erase(std::remove_if(wide.begin(), wide.end(),
                    [](wchar_t c) { return !isBasicLatinCharacter(c) && !isNumeric(c); }), wide.end());
        }

        result = std::string(wide.begin(), wide.end());
    }
    else
        std::transform(result.begin(), result.end(), result.begin(), ::toupper);

    if (mask & NF_REMOVE_REPEATS)
        result.erase(std::unique(result.begin(), result.end()), result.end());

    return result;
}

bool Antispam::processMessage(std::string const& msg, uint32 language, uint32 /*type*/, PlayerPointer from, std::string const& channelName)
{
    if (!m_enabled || from->IsGameMaster() || from->GetLevel() > m_maxRestrictionLevel)
        return true;

    if (m_chatMask && !(m_chatMask & (1 << ANTISPAM_CHAT_CHANNEL_BIT)))
        return true;

    Message message;
    message.from = from->GetObjectGuid();
    message.account = from->GetSession()->GetAccountId();
    message.team = from->GetTeam();
    message.language = language;
    message.channel = channelName;
    message.text = msg;
    message.count = 1;
    message.time = time(nullptr);

    std::lock_guard<std::mutex> guard(m_queueLock);
    m_queue.push_back(message);
    return false;
}

void Antispam::update(uint32 diff)
{
    if (m_timer <= diff)
    {
        m_timer = m_updateTimer;
        m_muted.clear();
        m_blocks.clear();
        m_counters.clear();
        m_history.clear();
    }
    else
        m_timer -= diff;

    std::vector<Message> queue;
    {
        std::lock_guard<std::mutex> guard(m_queueLock);
        queue.swap(m_queue);
    }

    for (auto const& message : queue)
        if (!m_muted.count(message.account) && CheckMessage(message))
            Post(message);
}

bool Antispam::CheckMessage(Message const& message)
{
    uint32 const sender = message.from.GetCounter();
    std::vector<std::string>& history = m_history[sender];
    history.push_back(message.text);

    auto const reject = [this, &message](Message const& found, DetectType type)
    {
        Sanction(found, type);
        EchoToSender(message);
        return false;
    };

    auto counter = m_counters.find(sender);
    if (counter == m_counters.end())
    {
        m_counters[sender] = { 1, 0, message.time, false };
        if (IsSpam(message.text))
            return reject(message, DETECT_STANDARD);
        if (!m_frequencyCount)
            m_blocks[sender] = message;
        return true;
    }

    Counter& state = counter->second;
    ++state.count;
    state.timeDiff += uint32(message.time - state.timeLast);
    state.timeLast = message.time;

    if (std::count(history.begin(), history.end(), message.text) > int32(m_repeatCount))
    {
        Sanction(message, DETECT_FLOOD);
        return false;
    }

    float const coefficient = m_frequencyCount / m_frequencyTime;
    if (!(state.detect || !m_frequencyCount ||
        (state.count >= m_frequencyCount && (state.count / coefficient) > state.timeDiff)))
        return IsSpam(message.text) ? reject(message, DETECT_STANDARD) : true;

    state.detect = true;

    // frequent sender: the words may be spread over several messages
    auto block = m_blocks.find(sender);
    if (block == m_blocks.end())
    {
        if (IsSpam(message.text))
            return reject(message, DETECT_STANDARD);
        m_blocks[sender] = message;
        return true;
    }

    block->second.text += message.text;
    ++block->second.count;
    if (IsSpam(block->second.text))
    {
        Message const whole = block->second;
        m_blocks.erase(block);
        return reject(whole, DETECT_SEPARATED);
    }

    if (block->second.count == m_blockSize)
        m_blocks.erase(block);
    return true;
}

bool Antispam::IsSpam(std::string const& text)
{
    std::string const full = normalizeMessage(text);
    std::string const original = normalizeMessage(text, m_originalMask);

    for (auto const& word : m_blackList)
        if (original.find(word) != std::string::npos || full.find(word) != std::string::npos)
            return true;

    for (auto const& pattern : m_regexBlackList)
        if (std::regex_search(original, pattern) || std::regex_search(full, pattern))
            return true;

    int32 score = 0;
    for (auto const& word : m_scores[TYPE_NORMALIZED])
        if (full.find(word.first) != std::string::npos)
            score += word.second;
    for (auto const& word : m_scores[TYPE_ORIGINAL])
        if (original.find(word.first) != std::string::npos)
            score += word.second;

    return score > int32(m_scoreThreshold);
}

void Antispam::Sanction(Message const& message, DetectType type)
{
    static char const* const names[] = { "standard", "separated", "flood" };
    sLog.Out(LOG_ANTICHEAT, LOG_LVL_BASIC, "Antispam [Acc %u][Char %u][%s] %s",
        message.account, message.from.GetCounter(), names[type], message.text.c_str());

    mute(message.account);
    ChannelMgr::AnnounceBothFactionsChannel("ChatSpam", message.from, message.text.c_str());

    if (++m_detections[message.account] >= m_detectThreshold && m_banEnabled)
        sWorld.BanAccount(message.account, HOUR, "Spam detected. See details in logs.", "Antispam");
}

// the spammer still sees the message, so does not learn that it was swallowed
void Antispam::EchoToSender(Message const& message)
{
    MasterPlayer* sender = ObjectAccessor::FindMasterPlayer(message.from);
    if (!sender)
        return;

    WorldPacket data;
    ChatHandler::BuildChatPacket(data, CHAT_MSG_CHANNEL, message.text.c_str(), LANG_UNIVERSAL, sender->GetChatTag(),
        message.from, nullptr, ObjectGuid(), "", message.channel.c_str(), 0);
    sender->GetSession()->SendPacket(&data);
}

void Antispam::Post(Message const& message)
{
    if (!ObjectAccessor::FindMasterPlayer(message.from))
        return;

    if (ChannelMgr* manager = channelMgr(message.team))
        if (Channel* channel = manager->GetJoinChannel(message.channel))
            channel->Say(message.from, message.text.c_str(), message.language);
}

void Antispam::mute(uint32 accountId)
{
    m_muted.insert(accountId);
}

void Antispam::unmute(uint32 accountId)
{
    m_muted.erase(accountId);
    m_detections.erase(accountId);
}

void Antispam::showMuted(WorldSession* session)
{
    ChatHandler handler(session);
    handler.SendSysMessage(m_muted.empty() ? "No muted spamers" : "Muted spamers accounts list:");
    for (uint32 accountId : m_muted)
        handler.PSendSysMessage("%u", accountId);
}
