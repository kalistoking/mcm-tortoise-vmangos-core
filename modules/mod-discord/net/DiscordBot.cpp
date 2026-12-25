/*
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#include "DiscordBot.h"
#include "DiscordText.h"

namespace mcmdiscord
{
    namespace
    {
        std::string Who(Caller const& caller)
        {
            return "Discord user " + caller.userName + " (" + std::to_string(caller.userId) + ")";
        }
    }

    void Bot::Reply(Request const& request, std::string const& text)
    {
        if (!request.respond)
            return;

        Answer answer;
        answer.parts = SplitMessage(CleanText(text), MaxAnswerParts);
        if (answer.parts.empty())
            answer.parts.push_back("Command executed. No output was generated.");
        answer.onlyCaller = request.onlyCaller;
        request.respond(answer);
    }

    void Bot::Handle(Request const& request)
    {
        if (!IsCommandAllowed(m_settings, request.caller))
        {
            m_host.Audit("Refused " + Who(request.caller) + " in channel " + std::to_string(request.caller.channelId));
            Reply(request, "Not enough rights.");
            return;
        }

        if (request.kind == Request::Kind::Login)
        {
            Login(request);
            return;
        }

        auto const session = m_sessions.find(request.caller.userId);
        if (session == m_sessions.end())
        {
            Reply(request, "Log in with /login first.");
            return;
        }

        if (request.kind == Request::Kind::Logs)
            Logs(request, session->second);
        else
            Command(request, session->second);
    }

    void Bot::Login(Request const& request)
    {
        std::uint64_t const now = m_host.Now();
        Failures& failures = m_failures[request.caller.userId];
        if (failures.count && now - failures.since >= LoginFailureWindow)
            failures = Failures();

        if (failures.count >= MaxLoginFailures)
        {
            Reply(request, "Too many failed logins. Try again later.");
            return;
        }

        std::uint32_t const accountId = m_host.CheckLogin(request.first, request.second);
        if (!accountId || m_host.AccountLevel(accountId) < MinCommandLevel)
        {
            if (!failures.count++)
                failures.since = now;
            m_host.Audit("Failed login of " + Who(request.caller));
            // the same answer for a wrong password and for a player account
            Reply(request, "Wrong credentials, or not a staff account.");
            return;
        }

        m_failures.erase(request.caller.userId);
        m_sessions[request.caller.userId] = accountId;
        m_host.Audit(Who(request.caller) + " logged in as account " + std::to_string(accountId));
        Reply(request, "Successfully logged in.");
    }

    void Bot::Command(Request const& request, std::uint32_t accountId)
    {
        std::uint32_t const level = m_host.AccountLevel(accountId);
        if (level < MinCommandLevel)
        {
            m_sessions.erase(request.caller.userId);
            Reply(request, "Not enough rights.");
            return;
        }

        std::string command = request.first;
        while (!command.empty() && (command.front() == ' ' || command.front() == '.' || command.front() == '!'))
            command.erase(command.begin());

        // one server command per request
        std::size_t const lineEnd = command.find_first_of("\r\n");
        if (lineEnd != std::string::npos)
            command.resize(lineEnd);

        if (command.empty())
        {
            Reply(request, "No command given.");
            return;
        }

        // the arguments of account commands may hold passwords: only the command words go to the log
        std::string logged = command;
        if (logged.rfind("acc", 0) == 0)
            logged = logged.substr(0, logged.find(' ')) + " ...";

        m_host.Audit(Who(request.caller) + " runs as account " + std::to_string(accountId) + ": " + logged);

        Request reply = request;
        m_host.RunCommand(accountId, level, command, [reply](bool /*success*/, std::string const& output)
        {
            Reply(reply, output);
        });
    }

    void Bot::Logs(Request const& request, std::uint32_t accountId)
    {
        if (m_host.AccountLevel(accountId) < MinLogsLevel)
        {
            Reply(request, "Not enough rights.");
            return;
        }

        std::uint32_t const chars = request.chars && request.chars < MaxLogChars ? request.chars : MaxLogChars;
        std::string text;
        if (!m_host.ReadLog(request.first, chars, text))
        {
            Reply(request, "No such log, or it is not written.");
            return;
        }

        m_host.Audit(Who(request.caller) + " reads log " + request.first);
        Reply(request, text.empty() ? "The log is empty." : text);
    }
}
