/*
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#ifndef MCM_DISCORD_TYPES_H
#define MCM_DISCORD_TYPES_H

// Plain types of the Discord integration. No server and no Discord library headers: this file is
// shared by the game (also when the integration is not built), the bot logic and the DPP transport.

#include <cstdint>
#include <functional>
#include <set>
#include <string>
#include <vector>

namespace mcmdiscord
{
    using Id = std::uint64_t;

    // One configurable destination channel per kind of message.
    enum class Alert
    {
        Anticheat,          // cheat reports, warden failures, marked hardware prints
        Suspicious,         // suspicious statistics
        AccountAnalysis,    // login rating of the account analyser
        ModeratorLog,       // commands and chat of staff below developer level
        GmLog,              // commands and chat of developers and administrators
        Ticket,             // new GM tickets
        NoGmOnline,         // the last GM logged out
        Count
    };

    struct Settings
    {
        std::string token;
        Id serverId = 0;
        Id channels[static_cast<int>(Alert::Count)] = {};
        Id accountAnalysisPingRole = 0;
        Id noGmOnlinePingRole = 0;
        std::set<Id> commandChannels;
        std::set<Id> commandRoles;

        Id ChannelOf(Alert kind) const { return channels[static_cast<int>(kind)]; }

        // Commands exist only when the server, at least one channel and at least one role are set.
        bool CommandsConfigured() const { return serverId && !commandChannels.empty() && !commandRoles.empty(); }
    };

    // Who sent something to the bot, and from where.
    struct Caller
    {
        Id userId = 0;
        std::string userName;
        Id serverId = 0;
        Id channelId = 0;
        std::vector<Id> roles;
    };

    // The one gate in front of every command and of the login form.
    inline bool IsCommandAllowed(Settings const& settings, Caller const& caller)
    {
        if (!settings.CommandsConfigured() || !caller.userId || caller.serverId != settings.serverId)
            return false;

        if (!settings.commandChannels.count(caller.channelId))
            return false;

        for (Id role : caller.roles)
            if (role && settings.commandRoles.count(role))
                return true;

        return false;
    }

    struct Answer
    {
        std::vector<std::string> parts;     // each fits into one Discord message
        bool onlyCaller = false;            // honoured for slash commands and forms only
    };

    using Responder = std::function<void(Answer const&)>;

    struct Request
    {
        enum class Kind { Command, Logs, Login };

        Kind kind = Kind::Command;
        Caller caller;
        std::string first;                  // Command: the server command; Logs: log name; Login: account name
        std::string second;                 // Login: password
        std::uint32_t chars = 0;            // Logs: how much of the end of the log
        bool onlyCaller = false;
        Responder respond;
    };

    struct Outgoing
    {
        Id channelId = 0;
        std::string text;
        Id pingRole = 0;                    // the only mention the message may trigger
    };

    // The connection to Discord. Implemented with D++ in DiscordTransportDpp.cpp and by a fake in the test.
    class Transport
    {
        public:
            struct Events
            {
                std::function<void(Request)> onRequest;             // may be called from any thread
                std::function<void(std::string const&)> onLog;      // may be called from any thread
            };

            virtual ~Transport() = default;

            virtual bool Start(Settings const& settings, Events events) = 0;
            // thread safe; does nothing once stopped
            virtual void Send(Outgoing message) = 0;
            virtual void Stop() = 0;
    };

    Transport* CreateDppTransport();
}

#endif
