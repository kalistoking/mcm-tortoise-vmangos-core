/*
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#ifndef MCM_DISCORD_BOT_H
#define MCM_DISCORD_BOT_H

#include "DiscordTypes.h"

#include <map>
#include <string>

namespace mcmdiscord
{
    // What the bot needs from the game server. Every call comes from the thread that calls Bot::Handle.
    class Host
    {
        public:
            virtual ~Host() = default;

            // account id for a correct name and password of an account that is not banned, else 0
            virtual std::uint32_t CheckLogin(std::string const& name, std::string const& password) = 0;
            // the account's level now; 0 for a player or a banned account
            virtual std::uint32_t AccountLevel(std::uint32_t accountId) = 0;
            virtual void RunCommand(std::uint32_t accountId, std::uint32_t level, std::string const& command,
                std::function<void(bool, std::string const&)> done) = 0;
            virtual bool ReadLog(std::string const& name, std::uint32_t chars, std::string& out) = 0;
            virtual void Audit(std::string const& line) = 0;
            virtual std::uint64_t Now() = 0;    // seconds, monotonic
    };

    // Commands of the bot: who may use them, the account logins and what each command does. Not thread safe.
    class Bot
    {
        public:
            static constexpr std::uint32_t MinCommandLevel = 1;     // any staff account
            static constexpr std::uint32_t MinLogsLevel = 5;        // developer
            static constexpr std::uint32_t MaxLoginFailures = 5;    // per Discord user, then locked for the window
            static constexpr std::uint64_t LoginFailureWindow = 900;
            static constexpr std::uint32_t MaxLogChars = 8000;
            static constexpr std::size_t MaxAnswerParts = 10;

            Bot(Settings const& settings, Host& host) : m_settings(settings), m_host(host) {}

            void Handle(Request const& request);

        private:
            struct Failures
            {
                std::uint32_t count = 0;
                std::uint64_t since = 0;
            };

            void Login(Request const& request);
            void Command(Request const& request, std::uint32_t accountId);
            void Logs(Request const& request, std::uint32_t accountId);
            static void Reply(Request const& request, std::string const& text);

            Settings const& m_settings;
            Host& m_host;
            std::map<Id, std::uint32_t> m_sessions;     // Discord user -> account; until the server stops
            std::map<Id, Failures> m_failures;
    };
}

#endif
