/*
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

// The connection to Discord, made with D++. Its events arrive on D++ threads: they are only turned into
// Requests here, the game server handles them on its own thread.

#include "DiscordTypes.h"

#include <dpp/dpp.h>

#include <memory>
#include <mutex>
#include <sstream>

namespace mcmdiscord
{
    namespace
    {
        char const* const LoginForm = "mcm-login";
        char const* const Refusal = "Not enough rights.";

        // nothing in a message mentions anyone, except the one role asked for
        dpp::message& OnlyMention(dpp::message& message, Id role)
        {
            std::vector<dpp::snowflake> roles;
            if (role)
                roles.push_back(role);
            message.set_allowed_mentions(false, false, false, false, {}, roles);
            return message;
        }

        dpp::message Plain(std::string const& text, bool onlyCaller)
        {
            dpp::message message(text);
            OnlyMention(message, 0);
            if (onlyCaller)
                message.set_flags(dpp::m_ephemeral);
            return message;
        }

        Caller MakeCaller(dpp::user const& user, dpp::snowflake server, dpp::snowflake channel, dpp::guild_member const& member)
        {
            Caller caller;
            caller.userId = user.id;
            caller.userName = user.username;
            caller.serverId = server;
            caller.channelId = channel;
            for (dpp::snowflake const& role : member.get_roles())
                caller.roles.push_back(role);
            return caller;
        }

        std::string Refused(Caller const& caller)
        {
            return "Refused Discord user " + caller.userName + " (" + std::to_string(caller.userId) + ") in channel " + std::to_string(caller.channelId);
        }

        class DppTransport : public Transport
        {
            public:
                ~DppTransport() override { Stop(); }

                bool Start(Settings const& settings, Events events) override
                {
                    m_settings = settings;
                    m_events = std::move(events);

                    try
                    {
                        // reading message texts needs the privileged "Message Content" intent
                        std::uint32_t intents = dpp::i_default_intents;
                        if (m_settings.CommandsConfigured())
                            intents |= dpp::i_message_content;

                        auto cluster = std::make_unique<dpp::cluster>(m_settings.token, intents);
                        cluster->on_log([this](dpp::log_t const& event)
                        {
                            if (event.severity >= dpp::ll_warning)
                                m_events.onLog(event.message);
                        });

                        // without the full command settings the bot only sends alerts
                        if (m_settings.CommandsConfigured())
                        {
                            cluster->on_ready([this](dpp::ready_t const&) { RegisterCommands(); });
                            cluster->on_slashcommand([this](dpp::slashcommand_t const& event) { OnSlashCommand(event); });
                            cluster->on_form_submit([this](dpp::form_submit_t const& event) { OnForm(event); });
                            cluster->on_message_create([this](dpp::message_create_t const& event) { OnMessage(event); });
                        }

                        {
                            std::lock_guard<std::mutex> lock(m_lock);
                            m_cluster = std::move(cluster);
                        }
                        m_cluster->start(dpp::st_return);
                        return true;
                    }
                    catch (std::exception const& e)
                    {
                        m_events.onLog(std::string("Could not connect: ") + e.what());
                        Stop();
                        return false;
                    }
                }

                void Send(Outgoing message) override
                {
                    std::lock_guard<std::mutex> lock(m_lock);
                    if (!m_cluster || !message.channelId)
                        return;

                    dpp::message out(message.channelId, message.text);
                    OnlyMention(out, message.pingRole);
                    m_cluster->message_create(out, [this, out](dpp::confirmation_callback_t const& result)
                    {
                        if (result.is_error())
                            Retry(out, result.get_error().message);
                    });
                }

                void Stop() override
                {
                    std::unique_ptr<dpp::cluster> cluster;
                    {
                        std::lock_guard<std::mutex> lock(m_lock);
                        cluster = std::move(m_cluster);
                    }
                    // outside the lock: this waits for the D++ threads, which may be inside Send
                    if (cluster)
                        cluster->shutdown();
                }

            private:
                void Retry(dpp::message const& message, std::string const& error)
                {
                    std::lock_guard<std::mutex> lock(m_lock);
                    if (!m_cluster)
                        return;

                    m_events.onLog("Sending a message failed, trying once more: " + error);
                    m_cluster->message_create(message, [this](dpp::confirmation_callback_t const& result)
                    {
                        if (result.is_error())
                            m_events.onLog("Sending a message failed: " + result.get_error().message);
                    });
                }

                void RegisterCommands()
                {
                    if (!dpp::run_once<struct McmRegisterCommands>())
                        return;

                    std::lock_guard<std::mutex> lock(m_lock);
                    if (!m_cluster)
                        return;

                    dpp::snowflake const application = m_cluster->me.id;

                    dpp::slashcommand login("login", "Log in with your game account", application);

                    dpp::slashcommand gm("gm", "Run a server command", application);
                    gm.add_option(dpp::command_option(dpp::co_string, "command", "Command without the leading dot", true));
                    gm.add_option(dpp::command_option(dpp::co_boolean, "selfonly", "Only you see the answer", false));

                    dpp::slashcommand logs("logs", "Show the end of a server log", application);
                    logs.add_option(dpp::command_option(dpp::co_string, "log", "server, chat, char, gm, anticheat, ...", true));
                    logs.add_option(dpp::command_option(dpp::co_integer, "chars", "Number of characters", false));

                    // only in the configured server, never globally
                    m_cluster->guild_bulk_command_create({ login, gm, logs }, m_settings.serverId,
                        [this](dpp::confirmation_callback_t const& result)
                        {
                            if (result.is_error())
                                m_events.onLog("Could not register the commands: " + result.get_error().message);
                        });
                }

                void OnSlashCommand(dpp::slashcommand_t const& event)
                {
                    Caller const caller = MakeCaller(event.command.usr, event.command.guild_id, event.command.channel_id, event.command.member);
                    if (!IsCommandAllowed(m_settings, caller))
                    {
                        m_events.onLog(Refused(caller));
                        event.reply(Plain(Refusal, true));
                        return;
                    }

                    std::string const name = event.command.get_command_name();
                    if (name == "login")
                    {
                        // a form, so that the password is never written into a channel
                        dpp::interaction_modal_response form(LoginForm, "Game account");
                        form.add_component(dpp::component().set_type(dpp::cot_text).set_id("account")
                            .set_label("Account name").set_text_style(dpp::text_short).set_max_length(16));
                        form.add_row();
                        form.add_component(dpp::component().set_type(dpp::cot_text).set_id("password")
                            .set_label("Password").set_text_style(dpp::text_short).set_max_length(16));
                        event.dialog(form);
                        return;
                    }

                    Request request;
                    request.caller = caller;
                    if (name == "gm")
                    {
                        request.kind = Request::Kind::Command;
                        request.first = Text(event.get_parameter("command"));
                        auto const selfOnly = event.get_parameter("selfonly");
                        request.onlyCaller = std::holds_alternative<bool>(selfOnly) && std::get<bool>(selfOnly);
                    }
                    else if (name == "logs")
                    {
                        request.kind = Request::Kind::Logs;
                        request.first = Text(event.get_parameter("log"));
                        auto const chars = event.get_parameter("chars");
                        if (std::holds_alternative<std::int64_t>(chars) && std::get<std::int64_t>(chars) > 0)
                            request.chars = std::uint32_t((std::min<std::int64_t>)(std::get<std::int64_t>(chars), 1000000));
                    }
                    else
                        return;

                    Deferred(event, std::move(request));
                }

                void OnForm(dpp::form_submit_t const& event)
                {
                    if (event.custom_id != LoginForm)
                        return;

                    Caller const caller = MakeCaller(event.command.usr, event.command.guild_id, event.command.channel_id, event.command.member);
                    if (!IsCommandAllowed(m_settings, caller))
                    {
                        m_events.onLog(Refused(caller));
                        event.reply(Plain(Refusal, true));
                        return;
                    }

                    Request request;
                    request.kind = Request::Kind::Login;
                    request.caller = caller;
                    request.onlyCaller = true;
                    ReadForm(event.components, request);

                    Deferred(event, std::move(request));
                }

                // ".gm <command>" and ".logs <log> [chars]" written as ordinary messages, also with "/"
                void OnMessage(dpp::message_create_t const& event)
                {
                    std::string const& content = event.msg.content;
                    if (event.msg.author.is_bot() || content.size() < 2 || (content[0] != '.' && content[0] != '/'))
                        return;

                    std::size_t const space = content.find(' ');
                    std::string const word = content.substr(1, space == std::string::npos ? std::string::npos : space - 1);
                    if (word != "gm" && word != "logs" && word != "login")
                        return;

                    Caller const caller = MakeCaller(event.msg.author, event.msg.guild_id, event.msg.channel_id, event.msg.member);
                    if (!IsCommandAllowed(m_settings, caller))
                    {
                        m_events.onLog(Refused(caller));
                        // silent outside the configured server and channels
                        if (caller.serverId == m_settings.serverId && m_settings.commandChannels.count(caller.channelId))
                            Send({ caller.channelId, Refusal, 0 });
                        return;
                    }

                    if (word == "login")
                    {
                        Send({ caller.channelId, "Use the /login command. Do not write a password into a channel.", 0 });
                        return;
                    }

                    std::string const rest = space == std::string::npos ? std::string() : content.substr(space + 1);
                    Request request;
                    request.caller = caller;
                    if (word == "gm")
                    {
                        request.kind = Request::Kind::Command;
                        request.first = rest;
                    }
                    else
                    {
                        request.kind = Request::Kind::Logs;
                        std::istringstream arguments(rest);
                        arguments >> request.first >> request.chars;
                    }

                    Id const channel = caller.channelId;
                    request.respond = [this, channel](Answer const& answer)
                    {
                        for (std::string const& part : answer.parts)
                            Send({ channel, part, 0 });
                    };
                    m_events.onRequest(std::move(request));
                }

                // the fields come in rows or on their own
                static void ReadForm(std::vector<dpp::component> const& components, Request& request)
                {
                    for (dpp::component const& field : components)
                    {
                        if (field.custom_id == "account")
                            request.first = Text(field.value);
                        else if (field.custom_id == "password")
                            request.second = Text(field.value);
                        ReadForm(field.components, request);
                    }
                }

                // command options and form fields are different variants, both with a string
                template <class Variant>
                static std::string Text(Variant const& value)
                {
                    return std::holds_alternative<std::string>(value) ? std::get<std::string>(value) : std::string();
                }

                // Discord wants an answer at once: acknowledge, then hand the request to the server
                template <class Event>
                void Deferred(Event const& event, Request request)
                {
                    std::string const token = event.command.token;
                    bool const onlyCaller = request.onlyCaller;
                    request.respond = [this, token](Answer const& answer)
                    {
                        SendAnswer(token, std::make_shared<Answer>(answer), 0);
                    };

                    // only once Discord has the acknowledgement can the answer replace it
                    event.thinking(onlyCaller, [this, request](dpp::confirmation_callback_t const& result)
                    {
                        if (result.is_error())
                            m_events.onLog("Could not acknowledge a command: " + result.get_error().message);
                        else
                            m_events.onRequest(request);
                    });
                }

                // the parts one after another, so that they arrive in order
                void SendAnswer(std::string const& token, std::shared_ptr<Answer> answer, std::size_t index)
                {
                    std::lock_guard<std::mutex> lock(m_lock);
                    if (!m_cluster || index >= answer->parts.size())
                        return;

                    dpp::message const message = Plain(answer->parts[index], answer->onlyCaller);
                    auto const next = [this, token, answer, index](dpp::confirmation_callback_t const& result)
                    {
                        if (result.is_error())
                            m_events.onLog("Could not send an answer: " + result.get_error().message);
                        else
                            SendAnswer(token, answer, index + 1);
                    };

                    if (index == 0)
                        m_cluster->interaction_response_edit(token, message, next);
                    else
                        m_cluster->interaction_followup_create(token, message, next);
                }

                Settings m_settings;
                Events m_events;
                std::mutex m_lock;                          // guards m_cluster
                std::unique_ptr<dpp::cluster> m_cluster;
        };
    }

    Transport* CreateDppTransport()
    {
        return new DppTransport();
    }
}
