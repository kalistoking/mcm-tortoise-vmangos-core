// SPDX-License-Identifier: GPL-2.0-or-later
// mod-discord: optional Discord alerts and GM commands (README.md). Built in full only with the CMake option
// USE_DISCORD_BOT; without it the module is empty. With DiscordBot.Enable = 0 (the default) it registers nothing.
// What is posted, where, and who may run what is decided here; the core only offers generic hooks.

#ifdef USE_DISCORD_BOT

#include "AccountMgr.h"
#include "Chat.h"
#include "Config/Config.h"
#include "DiscordBot.h"
#include "DiscordText.h"
#include "GMTicketMgr.h"
#include "Log.h"
#include "Mcm/McmHooks.h"
#include "ObjectGuid.h"
#include "Player.h"
#include "ScriptObjects.h"
#include "World.h"
#include "WorldSession.h"

#include <atomic>
#include <chrono>
#include <cstdio>
#include <memory>
#include <mutex>
#include <vector>

using namespace mcmdiscord;

namespace
{
    constexpr std::size_t MaxCommandOutput = 64 * 1024;
    constexpr std::size_t MaxAlertParts = 3;
    constexpr std::size_t MaxQueuedRequests = 100;

    class ServerHost : public Host
    {
        public:
            std::uint32_t CheckLogin(std::string const& name, std::string const& password) override
            {
                std::string account = name;
                if (account.empty() || password.empty() || account.size() > MAX_ACCOUNT_STR || password.size() > MAX_ACCOUNT_STR
                    || !AccountMgr::normalizeString(account))
                    return 0;

                uint32 const id = sAccountMgr.GetId(account);
                if (!id || sAccountMgr.IsAccountBanned(id) || !sAccountMgr.CheckPassword(id, password, account))
                    return 0;

                return id;
            }

            std::uint32_t AccountLevel(std::uint32_t accountId) override
            {
                if (sAccountMgr.IsAccountBanned(accountId))
                    return 0;

                uint32 const level = sAccountMgr.GetSecurity(accountId);
                // nothing from Discord ever runs with the console's level
                return level < SEC_CONSOLE ? level : uint32(SEC_ADMINISTRATOR);
            }

            void RunCommand(std::uint32_t accountId, std::uint32_t level, std::string const& command,
                std::function<void(bool, std::string const&)> done) override
            {
                auto* pending = new Pending{ std::string(), std::move(done) };
                sWorld.QueueCliCommand(new CliCommandHolder(accountId, AccountTypes(level), pending, command.c_str(), &Print, &Finished));
            }

            bool ReadLog(std::string const& name, std::uint32_t chars, std::string& out) override
            {
                struct LogName { char const* name; char const* key; char const* file; };
                LogName const logs[] =
                {
                    { "server",     "LogFile.Basic",              "Server.log" },
                    { "chat",       "LogFile.Chat",               "Chat.log" },
                    { "char",       "LogFile.Char",               "Char.log" },
                    { "gm",         "LogFile.Gm",                 "" },
                    { "gmcritical", "LogFile.GmCriticalCommands", "gm_critical.log" },
                    { "anticheat",  "LogFile.Anticheat",          "Anticheat.log" },
                    { "ra",         "LogFile.Ra",                 "Ra.log" },
                    { "dberrors",   "LogFile.DBError",            "DBErrors.log" },
                    { "scripts",    "LogFile.Scripts",            "Scripts.log" },
                    { "perf",       "LogFile.Performance",        "Perf.log" },
                };

                // with time stamps in the file names, or one GM log per account, there is no single file to read
                if (sConfig.GetBoolDefault("LogFile.TimeStamp", false))
                    return false;

                for (LogName const& log : logs)
                {
                    if (name != log.name)
                        continue;

                    std::string const file = sConfig.GetStringDefault(log.key, log.file);
                    if (file.empty() || (name == "gm" && sConfig.GetBoolDefault("GmLogPerAccount", false)))
                        return false;

                    std::string path = sConfig.GetStringDefault("LogsDir", "");
                    if (!path.empty() && path.back() != '/' && path.back() != '\\')
                        path += '/';

                    return ReadTail(path + file, chars, out);
                }
                return false;
            }

            void Audit(std::string const& line) override
            {
                sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[Discord] %s", line.c_str());
            }

            std::uint64_t Now() override
            {
                return std::chrono::duration_cast<std::chrono::seconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
            }

        private:
            struct Pending
            {
                std::string output;
                std::function<void(bool, std::string const&)> done;
            };

            static void Print(void* arg, char const* text)
            {
                Pending* pending = static_cast<Pending*>(arg);
                if (text && pending->output.size() < MaxCommandOutput)
                    pending->output += text;
            }

            static void Finished(void* arg, bool success)
            {
                std::unique_ptr<Pending> pending(static_cast<Pending*>(arg));
                pending->done(success, pending->output);
            }

            static bool ReadTail(std::string const& path, std::uint32_t chars, std::string& out)
            {
                std::unique_ptr<FILE, int (*)(FILE*)> file(fopen(path.c_str(), "rb"), &fclose);
                if (!file || fseek(file.get(), 0, SEEK_END))
                    return false;

                long const size = ftell(file.get());
                if (size < 0)
                    return false;

                long const length = size < long(chars) ? size : long(chars);
                if (fseek(file.get(), size - length, SEEK_SET))
                    return false;

                out.resize(length);
                out.resize(length ? fread(&out[0], 1, length, file.get()) : 0);
                return true;
            }
    };

    struct State
    {
        Settings settings;
        ServerHost host;
        std::unique_ptr<Bot> bot;
        std::unique_ptr<Transport> transport;       // kept until exit: other threads may still hold it
        std::atomic<bool> running{ false };
        bool analysisAlways = false;

        std::mutex requestLock;
        std::vector<Request> requests;
    };

    State& GetState()
    {
        static State state;
        return state;
    }

    Id ReadId(char const* key, std::vector<std::string>& bad)
    {
        return ParseId(sConfig.GetStringDefault(key, ""), &bad);
    }

    void ReadSettings(State& state)
    {
        std::vector<std::string> bad;
        Settings& settings = state.settings;

        settings.token = sConfig.GetStringDefault("DiscordBot.Token", "");
        settings.serverId = ReadId("DiscordBot.ServerId", bad);

        char const* const channelKeys[] =
        {
            "DiscordBot.Channel.Anticheat", "DiscordBot.Channel.Suspicious", "DiscordBot.Channel.AccountAnalysis",
            "DiscordBot.Channel.ModeratorLog", "DiscordBot.Channel.GmLog", "DiscordBot.Channel.Ticket",
            "DiscordBot.Channel.NoGmOnline"
        };
        static_assert(sizeof(channelKeys) / sizeof(*channelKeys) == static_cast<std::size_t>(Alert::Count), "one key per alert");
        for (int i = 0; i < static_cast<int>(Alert::Count); ++i)
            settings.channels[i] = ReadId(channelKeys[i], bad);

        settings.accountAnalysisPingRole = ReadId("DiscordBot.PingRole.AccountAnalysis", bad);
        settings.noGmOnlinePingRole = ReadId("DiscordBot.PingRole.NoGmOnline", bad);
        settings.commandChannels = ParseIdList(sConfig.GetStringDefault("DiscordBot.Commands.ChannelIds", ""), &bad);
        settings.commandRoles = ParseIdList(sConfig.GetStringDefault("DiscordBot.Commands.RoleIds", ""), &bad);
        state.analysisAlways = sConfig.GetBoolDefault("DiscordBot.AccountAnalysis.AlwaysSend", false);

        for (std::string const& entry : bad)
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "[Discord] \"%s\" in a DiscordBot.* setting is not an id and is ignored.", entry.c_str());
    }

    bool Wants(Alert kind)
    {
        State& state = GetState();
        return state.running && state.settings.ChannelOf(kind);
    }

    // any thread; game markup is removed, nothing in the text can mention anyone
    void Send(Alert kind, std::string const& text)
    {
        if (!Wants(kind))
            return;

        State& state = GetState();
        for (std::string& part : SplitMessage(CleanText(text), MaxAlertParts))
            state.transport->Send({ state.settings.ChannelOf(kind), std::move(part), 0 });
    }

    void Start()
    {
        State& state = GetState();
        if (state.transport)
            return;

        ReadSettings(state);
        if (state.settings.token.empty())
        {
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "[Discord] DiscordBot.Enable is set but DiscordBot.Token is empty. Not started.");
            return;
        }

        if (!state.settings.CommandsConfigured())
            sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[Discord] Commands are off: they need DiscordBot.ServerId, DiscordBot.Commands.ChannelIds and DiscordBot.Commands.RoleIds.");

        Transport::Events events;
        events.onRequest = [](Request request)
        {
            State& state = GetState();
            std::lock_guard<std::mutex> lock(state.requestLock);
            if (state.requests.size() < MaxQueuedRequests)
                state.requests.push_back(std::move(request));
        };
        events.onLog = [](std::string const& line)
        {
            sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[Discord] %s", line.c_str());
        };

        state.bot.reset(new Bot(state.settings, state.host));
        state.transport.reset(CreateDppTransport());
        if (!state.transport->Start(state.settings, std::move(events)))
        {
            sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "[Discord] The bot could not be started.");
            return;
        }

        state.running = true;
        sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[Discord] Bot started.");
    }

    // also the .discbot stop command
    void Stop()
    {
        State& state = GetState();
        if (!state.running.exchange(false))
            return;

        state.transport->Stop();
        sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "[Discord] Bot stopped.");
    }

    // world thread: runs what came in from Discord
    void Update()
    {
        State& state = GetState();
        if (!state.running)
            return;

        std::vector<Request> requests;
        {
            std::lock_guard<std::mutex> lock(state.requestLock);
            requests.swap(state.requests);
        }

        for (Request const& request : requests)
            state.bot->Handle(request);
    }

    // a message that may ping one role
    void Ping(Alert kind, Id role, std::string const& before, std::string const& after)
    {
        State& state = GetState();
        std::string const ping = role ? "<@&" + std::to_string(role) + "> " : std::string();
        state.transport->Send({ state.settings.ChannelOf(kind), before + ping + after, role });
    }

    void AccountRating(McmHookAccountRating const& rating)
    {
        if (!Wants(Alert::AccountAnalysis))
            return;

        State& state = GetState();
        std::string const text = std::string("Character ") + rating.character + "(" + std::to_string(rating.guid_low)
            + ")/ Account ID(" + std::to_string(rating.account_id) + ") logged in from un-trusted IP. Suspicion rating "
            + std::to_string(rating.rating) + " / " + std::to_string(rating.threshold);

        if (state.analysisAlways)
            Send(Alert::AccountAnalysis, text);

        if (rating.rating >= rating.threshold)
            Ping(Alert::AccountAnalysis, state.settings.accountAnalysisPingRole, "", "WARNING! " + CleanText(text) + ". THRESHOLD BROKEN.");
    }

    // commands and chat of staff go to one of two channels
    Alert StaffChannel(uint32 lowestStaffLevel)
    {
        return lowestStaffLevel < SEC_DEVELOPER ? Alert::ModeratorLog : Alert::GmLog;
    }

    void CommandLogged(McmHookCommandLogged const& hook)
    {
        WorldSession* session = static_cast<WorldSession*>(hook.session);
        Player* player = session->GetPlayer();
        Alert const channel = StaffChannel(session->GetSecurity());
        if (!player || !Wants(channel))
            return;

        // the arguments of account commands may hold passwords
        std::string const name = hook.command;
        std::string const shown = name.compare(0, 7, "account") == 0 ? name + " ..." : std::string(hook.line);
        Send(channel, "Command: " + shown + " [Player: " + player->GetName() + " (Account: " + std::to_string(session->GetAccountId())
            + ") X: " + std::to_string(player->GetPositionX()) + " Y: " + std::to_string(player->GetPositionY())
            + " Z: " + std::to_string(player->GetPositionZ()) + " Map: " + std::to_string(player->GetMapId())
            + " Selected: " + player->GetSelectionGuid().GetString() + "]");
    }

    // chat from or to staff
    void ChatLogged(McmHookChatLogged const& hook)
    {
        WorldSession* session = static_cast<WorldSession*>(hook.session);
        uint32 const sender = session->GetSecurity();
        uint32 const target = hook.target_level;
        if (sender <= SEC_PLAYER && target <= SEC_PLAYER)
            return;

        Alert const channel = StaffChannel(sender < target ? sender : target);
        if (!Wants(channel))
            return;

        std::string line = std::string("[") + hook.type;
        if (hook.channel_name)
            line += std::string(":") + hook.channel_name;
        else if (hook.channel_id)
            line += ":" + std::to_string(hook.channel_id);
        line += std::string("] ") + hook.sender_name + ":" + std::to_string(hook.sender_guid_low);
        if (hook.target_name)
            line += std::string(" -> ") + hook.target_name + ":" + std::to_string(hook.target_guid_low);
        Send(channel, line + " : " + hook.message);
    }

    class ModDiscordWorld : public WorldScript
    {
    public:
        ModDiscordWorld() : WorldScript("mod-discord_world", { WORLDHOOK_ON_STARTUP, WORLDHOOK_ON_UPDATE, WORLDHOOK_ON_SHUTDOWN }) {}

        void OnStartup() override { Start(); }
        void OnUpdate(uint32 /*diff*/) override { Update(); }
        void OnShutdown() override { Stop(); }

        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            switch (id)
            {
                case MCM_HOOK_CHAT_LOGGED:
                    ChatLogged(*static_cast<McmHookChatLogged const*>(args));
                    return true;
                case MCM_HOOK_COMMAND_LOGGED:
                    CommandLogged(*static_cast<McmHookCommandLogged const*>(args));
                    return true;
                case MCM_HOOK_STAFF_ALERT:
                {
                    auto const& alert = *static_cast<McmHookStaffAlert const*>(args);
                    Send(alert.kind == MCM_STAFF_ALERT_SUSPICIOUS ? Alert::Suspicious : Alert::Anticheat, alert.text);
                    return true;
                }
                case MCM_HOOK_ACCOUNT_RATING:
                    AccountRating(*static_cast<McmHookAccountRating const*>(args));
                    return true;
                default:
                    return false;
            }
        }
    };

    class ModDiscordPlayer : public PlayerScript
    {
    public:
        ModDiscordPlayer() : PlayerScript("mod-discord_player", { PLAYERHOOK_ON_BEFORE_LOGOUT }) {}

        // the last account of developer level or above is leaving
        void OnBeforeLogout(Player* player) override
        {
            WorldSession* session = player->GetSession();
            if (session->GetSecurity() < SEC_DEVELOPER || !Wants(Alert::NoGmOnline))
                return;

            for (auto const& itr : sWorld.GetAllSessions())
                if (itr.second->GetSecurity() >= SEC_DEVELOPER && itr.second->GetAccountId() != session->GetAccountId())
                    return;

            Ping(Alert::NoGmOnline, GetState().settings.noGmOnlinePingRole, "ALERT ", ", last GM just logged out.");
        }
    };

    class ModDiscordTicket : public TicketScript
    {
    public:
        ModDiscordTicket() : TicketScript("mod-discord_ticket") {}

        void OnTicketCreate(uint32 ticketId) override
        {
            if (!Wants(Alert::Ticket))
                return;

            GmTicket* ticket = sTicketMgr->GetTicket(ticketId);
            if (!ticket)
                return;

            Player* player = ticket->GetPlayer();
            std::string const guid = player ? ":" + std::to_string(player->GetGUIDLow()) : std::string();
            Send(Alert::Ticket, "New ticket " + std::to_string(ticketId) + " created by " + ticket->GetPlayerName() + guid
                + ". Message: " + ticket->GetMessage());
        }
    };

    // until the next start of the server
    bool HandleDiscBotStop(ChatHandler* /*handler*/, char* /*args*/)
    {
        Stop();
        return true;
    }

    class ModDiscordCommands : public CommandScript
    {
    public:
        ModDiscordCommands() : CommandScript("mod-discord_commands") {}

        std::vector<ChatCommand> GetCommands() const override
        {
            static ChatCommand children[] =
            {
                Row("stop", &HandleDiscBotStop, nullptr),
                Row(nullptr, nullptr, nullptr)
            };
            return { Row("discbot", nullptr, children) };
        }

    private:
        static ChatCommand Row(char const* name, bool (*handler)(ChatHandler*, char*), ChatCommand* children)
        {
            ChatCommand row(name, name ? SEC_ADMINISTRATOR : 0, name != nullptr, nullptr, "", children);
            row.ModuleHandler = handler;
            return row;
        }
    };
}

#endif

void Addmod_discordScripts()
{
#ifdef USE_DISCORD_BOT
    if (!sConfig.GetBoolDefault("DiscordBot.Enable", false))
        return;

    McmWantHook(MCM_HOOK_CHAT_LOGGED);
    McmWantHook(MCM_HOOK_COMMAND_LOGGED);
    McmWantHook(MCM_HOOK_STAFF_ALERT);
    McmWantHook(MCM_HOOK_ACCOUNT_RATING);
    new ModDiscordWorld();
    new ModDiscordPlayer();
    new ModDiscordTicket();
    new ModDiscordCommands();
#endif
}

#if defined(USE_DISCORD_BOT) && defined(MCM_MODULE_DLL)
// The connection's threads run code of this library and only the world's update and shutdown hooks serve and end them,
// so the module is taken in and out by a restart only: a library with this entry is refused by "module load|unload".
#ifdef _WIN32
extern "C" __declspec(dllexport) void McmRegisterExtensions() {}
#else
extern "C" __attribute__((visibility("default"))) void McmRegisterExtensions() {}
#endif
#endif
