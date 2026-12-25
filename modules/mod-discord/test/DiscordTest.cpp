/*
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

// The bot logic against a fake game server: who may run what, logins, limits and message splitting.

#include "DiscordBot.h"
#include "DiscordText.h"

#include <cstdio>

using namespace mcmdiscord;

namespace
{
    int failed = 0;

    void Check(bool ok, char const* what, int line)
    {
        if (!ok)
        {
            std::printf("FAILED line %d: %s\n", line, what);
            ++failed;
        }
    }
#define CHECK(x) Check((x), #x, __LINE__)

    class FakeHost : public Host
    {
        public:
            std::map<std::uint32_t, std::uint32_t> levels = { {1, 1}, {2, 5}, {3, 0} };
            std::vector<std::string> run, audit;
            std::uint32_t lastLevel = 0;
            std::uint32_t lastChars = 0;
            std::uint64_t now = 1000;

            std::uint32_t CheckLogin(std::string const& name, std::string const& password) override
            {
                if (password != "right")
                    return 0;
                return name == "mod" ? 1 : name == "dev" ? 2 : name == "player" ? 3 : 0;
            }
            std::uint32_t AccountLevel(std::uint32_t id) override { return levels[id]; }
            void RunCommand(std::uint32_t, std::uint32_t level, std::string const& command,
                std::function<void(bool, std::string const&)> done) override
            {
                run.push_back(command);
                lastLevel = level;
                done(true, command == "quiet" ? "" : "output of " + command);
            }
            bool ReadLog(std::string const& name, std::uint32_t chars, std::string& out) override
            {
                lastChars = chars;
                out = "log text";
                return name == "server";
            }
            void Audit(std::string const& line) override { audit.push_back(line); }
            std::uint64_t Now() override { return now; }
    };

    Settings Configured()
    {
        Settings settings;
        settings.serverId = 10;
        settings.commandChannels = { 20 };
        settings.commandRoles = { 30 };
        return settings;
    }

    Caller Allowed()
    {
        Caller caller;
        caller.userId = 1;
        caller.userName = "someone";
        caller.serverId = 10;
        caller.channelId = 20;
        caller.roles = { 31, 30 };
        return caller;
    }

    std::string Ask(Bot& bot, Request::Kind kind, std::string const& first, std::string const& second = "",
        Caller const& caller = Allowed(), std::uint32_t chars = 0)
    {
        std::string answer;
        Request request;
        request.kind = kind;
        request.caller = caller;
        request.first = first;
        request.second = second;
        request.chars = chars;
        request.respond = [&answer](Answer const& a) { for (std::string const& part : a.parts) answer += part; };
        bot.Handle(request);
        return answer;
    }

    void TestGate()
    {
        Caller const good = Allowed();
        CHECK(IsCommandAllowed(Configured(), good));
        CHECK(!IsCommandAllowed(Settings(), good));                 // nothing configured
        CHECK(!IsCommandAllowed(Settings(), Caller()));

        Settings s = Configured(); s.serverId = 0;
        CHECK(!IsCommandAllowed(s, good));
        s = Configured(); s.commandChannels.clear();
        CHECK(!IsCommandAllowed(s, good));
        s = Configured(); s.commandRoles.clear();
        CHECK(!IsCommandAllowed(s, good));

        Caller c = good; c.serverId = 11;
        CHECK(!IsCommandAllowed(Configured(), c));
        c = good; c.serverId = 0;                                   // direct message
        CHECK(!IsCommandAllowed(Configured(), c));
        c = good; c.channelId = 21;
        CHECK(!IsCommandAllowed(Configured(), c));
        c = good; c.roles = { 31 };
        CHECK(!IsCommandAllowed(Configured(), c));
        c = good; c.roles.clear();
        CHECK(!IsCommandAllowed(Configured(), c));
        c = good; c.userId = 0;
        CHECK(!IsCommandAllowed(Configured(), c));

        // the bot refuses by itself, also the login form
        Settings const none;
        FakeHost host;
        Bot closed(none, host);
        CHECK(Ask(closed, Request::Kind::Login, "dev", "right") == "Not enough rights.");
        CHECK(Ask(closed, Request::Kind::Command, "server info") == "Not enough rights.");
        CHECK(Ask(closed, Request::Kind::Logs, "server") == "Not enough rights.");
        CHECK(host.run.empty());
    }

    void TestLoginAndCommands()
    {
        Settings const settings = Configured();
        FakeHost host;
        Bot bot(settings, host);

        CHECK(Ask(bot, Request::Kind::Command, "server info") == "Log in with /login first.");
        CHECK(Ask(bot, Request::Kind::Login, "player", "right") == "Wrong credentials, or not a staff account.");
        CHECK(Ask(bot, Request::Kind::Login, "mod", "wrong") == "Wrong credentials, or not a staff account.");
        CHECK(host.run.empty());
        CHECK(Ask(bot, Request::Kind::Login, "mod", "right") == "Successfully logged in.");
        CHECK(Ask(bot, Request::Kind::Command, ".server info\nshutdown") == "output of server info");
        CHECK(host.run.size() == 1 && host.lastLevel == 1);
        CHECK(Ask(bot, Request::Kind::Command, "quiet") == "Command executed. No output was generated.");
        CHECK(Ask(bot, Request::Kind::Logs, "server") == "Not enough rights.");

        // another Discord user does not share the login
        Caller other = Allowed();
        other.userId = 2;
        CHECK(Ask(bot, Request::Kind::Command, "server info", "", other) == "Log in with /login first.");

        // a login does not survive the loss of the role or of the account's level
        Caller demoted = Allowed();
        demoted.roles.clear();
        CHECK(Ask(bot, Request::Kind::Command, "server info", "", demoted) == "Not enough rights.");
        host.levels[1] = 0;
        CHECK(Ask(bot, Request::Kind::Command, "server info") == "Not enough rights.");
        host.levels[1] = 1;
        CHECK(Ask(bot, Request::Kind::Command, "server info") == "Log in with /login first.");

        // passwords stay out of the audit lines
        CHECK(Ask(bot, Request::Kind::Login, "dev", "right") == "Successfully logged in.");
        Ask(bot, Request::Kind::Command, "account set password someone s3cret s3cret");
        for (std::string const& line : host.audit)
            CHECK(line.find("s3cret") == std::string::npos && line.find("right") == std::string::npos);

        CHECK(Ask(bot, Request::Kind::Logs, "server", "", Allowed(), 100) == "log text");
        CHECK(host.lastChars == 100);
        Ask(bot, Request::Kind::Logs, "server", "", Allowed(), 1000000);
        CHECK(host.lastChars == Bot::MaxLogChars);
        CHECK(Ask(bot, Request::Kind::Logs, "../mangosd.conf") == "No such log, or it is not written.");
    }

    void TestLoginLimit()
    {
        Settings const settings = Configured();
        FakeHost host;
        Bot bot(settings, host);

        for (std::uint32_t i = 0; i < Bot::MaxLoginFailures; ++i)
            Ask(bot, Request::Kind::Login, "dev", "wrong");
        CHECK(Ask(bot, Request::Kind::Login, "dev", "right") == "Too many failed logins. Try again later.");
        host.now += Bot::LoginFailureWindow;
        CHECK(Ask(bot, Request::Kind::Login, "dev", "right") == "Successfully logged in.");
    }

    void TestText()
    {
        CHECK(ParseId("123456789012345678", nullptr) == 123456789012345678ULL);
        CHECK(ParseId("", nullptr) == 0);
        CHECK(ParseId("0", nullptr) == 0);
        std::vector<std::string> bad;
        CHECK(ParseId("12a", &bad) == 0);
        CHECK(ParseId("99999999999999999999999", &bad) == 0);
        CHECK(bad.size() == 2);
        CHECK(ParseIdList("1, 2;3 x 0", &bad) == (std::set<Id>{ 1, 2, 3 }));

        CHECK(CleanText("|cffff0000red|r |Hitem:1:0|h[Thing]|h") == "red [Thing]");
        CHECK(CleanText("a\xff\r\nb") == "a?\nb");

        CHECK(SplitMessage("", 3).empty());
        CHECK(SplitMessage("short", 3) == std::vector<std::string>{ "short" });
        std::string lines;
        for (int i = 0; i < 1000; ++i)
            lines += "line " + std::to_string(i) + "\n";
        std::vector<std::string> parts = SplitMessage(lines, 3);
        CHECK(parts.size() == 3);
        for (std::string const& part : parts)
            CHECK(!part.empty() && part.size() <= MaxMessageLength);

        // a long line is not cut inside a character
        std::string accents;
        for (int i = 0; i < 3000; ++i)
            accents += "\xc3\xa9";
        for (std::string const& part : SplitMessage(accents, 10, 101))
            CHECK(part.size() <= 101 && CleanText(part) == part);
    }
}

int main()
{
    TestGate();
    TestLoginAndCommands();
    TestLoginLimit();
    TestText();
    std::printf(failed ? "%d checks failed\n" : "all checks passed\n", failed);
    return failed ? 1 : 0;
}
