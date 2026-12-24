// httplib first: it brings in the Windows socket headers itself
#include "httplib/httplib.h"

#include "TransferApi.h"

#include "AccountMgr.h"
#include "Config/Config.h"
#include "Database/DatabaseEnv.h"
#include "Item.h"
#include "Log.h"
#include "Mail.h"
#include "ObjectMgr.h"
#include "Player.h"
#include "PlayerDump.h"
#include "World.h"

#include <nlohmann/json.hpp>

#include <chrono>
#include <cstdio>
#include <fstream>

#ifdef _WIN32
#include <direct.h>
#else
#include <sys/stat.h>
#endif

namespace
{
    uint32 const ITEM_SHELL_COINS          = 81118;
    uint32 const SHELL_COIN_PRICE_PER_COIN = 20;            // copper, times the coins in the world
    uint32 const ITEM_FASHION_COIN         = 51217;
    uint32 const IMPORT_FINISH_DELAY       = 5000;          // ms, for the import transaction to be written
}

TransferApi* TransferApi::instance()
{
    static TransferApi api;
    return &api;
}

void TransferApi::Start()
{
    if (!sConfig.GetBoolDefault("HttpApi.Enable", false))
        return;

    // no built-in key: this API reads and creates characters
    m_key = sConfig.GetStringDefault("HttpApi.TransferKey", "");
    if (m_key.empty())
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "HttpApi.Enable is set but HttpApi.TransferKey is empty, the HTTP API is not started.");
        return;
    }

    std::string const certificate = sConfig.GetStringDefault("Api.CertificatePath", "turtle.cer");
    std::string const privateKey = sConfig.GetStringDefault("ApiPrivateKeyPath", "turtle.pkey");
    std::string const address = sConfig.GetStringDefault("HttpApi.BindIP", "127.0.0.1");
    int const port = sConfig.GetIntDefault("HttpApi.BindPort", 50000);

    m_server.reset(new httplib::SSLServer(certificate.c_str(), privateKey.c_str()));
    if (!m_server->is_valid() || !m_server->bind_to_port(address.c_str(), port))
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "HTTP API not started: check %s, %s and %s:%i.", certificate.c_str(), privateKey.c_str(), address.c_str(), port);
        m_server.reset();
        return;
    }

    auto const handle = [this](httplib::Request const& request, httplib::Response& response, bool proceed)
    {
        if (request.get_header_value("X-API-Key") != m_key)
        {
            response.status = 403;
            response.set_content("Forbidden.", "text/plain");
            return;
        }

        nlohmann::json const body = nlohmann::json::parse(request.body, nullptr, false);
        auto const number = [&body](char const* name) { return body.is_object() && body.count(name) && body[name].is_number_unsigned(); };
        bool const valid = proceed
            ? number("targetAccountId") && number("source_guid") && body.count("data") && body["data"].is_string()
            : number("lowGuid");
        if (!valid)
        {
            response.set_content("Bad JSON.", "text/plain");
            return;
        }

        std::function<std::string()> job;
        if (proceed)
        {
            std::string const data = body["data"].get<std::string>();
            uint32 const account = body["targetAccountId"].get<uint32>();
            uint32 const oldGuid = body["source_guid"].get<uint32>();
            job = [this, data, account, oldGuid] { return ProceedTransfer(data, account, oldGuid); };
        }
        else
        {
            uint32 const guid = body["lowGuid"].get<uint32>();
            job = [this, guid] { return InitTransfer(guid); };
        }

        response.set_content(RunOnWorldThread(job), "application/json");
    };

    m_server->Post("/transfer/init", [handle](httplib::Request const& request, httplib::Response& response) { handle(request, response, false); });
    m_server->Post("/transfer/proceed", [handle](httplib::Request const& request, httplib::Response& response) { handle(request, response, true); });

    {
        std::lock_guard<std::mutex> guard(m_lock);
        m_stopped = false;
    }
    m_thread = std::thread([this] { m_server->listen_after_bind(); });
    sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "HTTP API listens on %s:%i.", address.c_str(), port);
}

void TransferApi::Stop()
{
    {
        std::lock_guard<std::mutex> guard(m_lock);
        m_stopped = true;
        for (auto const& job : m_jobs)
            job->reply.set_value("Server stopping.");
        m_jobs.clear();
    }

    if (m_server)
        m_server->stop();
    if (m_thread.joinable())
        m_thread.join();
    m_server.reset();
}

std::string TransferApi::RunOnWorldThread(std::function<std::string()> const& run)
{
    std::shared_ptr<Job> job = std::make_shared<Job>();
    job->run = run;
    std::future<std::string> reply = job->reply.get_future();
    {
        std::lock_guard<std::mutex> guard(m_lock);
        if (m_stopped)
            return "Server stopping.";
        m_jobs.push_back(job);
    }
    return reply.get();
}

void TransferApi::Update(uint32 diff)
{
    std::vector<std::shared_ptr<Job>> jobs;
    {
        std::lock_guard<std::mutex> guard(m_lock);
        jobs.swap(m_jobs);
    }
    for (auto const& job : jobs)
        job->reply.set_value(job->run());

    for (auto itr = m_imports.begin(); itr != m_imports.end();)
    {
        if (itr->delay > diff)
        {
            itr->delay -= diff;
            ++itr;
            continue;
        }
        FinishImport(*itr);
        itr = m_imports.erase(itr);
    }
}

std::string TransferApi::InitTransfer(uint32 guid)
{
    PlayerCacheData const* player = sObjectMgr.GetPlayerDataByGUID(guid);
    if (!player)
        return "Bad Account.";

    auto account = LoginDatabase.PQuery("SELECT UNIX_TIMESTAMP(`joindate`) FROM `account` WHERE `id` = %u", player->uiAccount);
    if (!account)
        return "Bad Account.";

    if (account->Fetch()[0].GetUInt64() > uint64(sConfig.GetIntDefault("HttpApi.TransferAccountCreatedBefore", 1696122966)))
        return "Account too new.";

    // shell coins do not travel, they are paid out in money
    if (auto coins = CharacterDatabase.PQuery("SELECT SUM(`count`) FROM `item_instance` WHERE `item_id` = %u AND `owner_guid` = %u GROUP BY `owner_guid`", ITEM_SHELL_COINS, guid))
    {
        uint32 const count = coins->Fetch()[0].GetUInt32();
        // the coin price is the shell coin module's; without it the coins travel as items
        if (auto world = DatabaseHasTable(CharacterDatabase, "mod_shell_coin") ? CharacterDatabase.Query("SELECT `count` FROM `mod_shell_coin` WHERE `id` = 1") : nullptr)
        {
            uint32 const money = world->Fetch()[0].GetUInt32() * SHELL_COIN_PRICE_PER_COIN * count;
            CharacterDatabase.DirectPExecute("UPDATE `characters` SET `money` = `money` + %u WHERE `guid` = %u", money, guid);
            CharacterDatabase.DirectPExecute("DELETE FROM `item_instance` WHERE `item_id` = %u AND `owner_guid` = %u", ITEM_SHELL_COINS, guid);
        }
    }

    // transmogrification is lost in the transfer, fashion coins make up for it
    if (auto transmogs = DatabaseHasTable(CharacterDatabase, "mod_transmog_item") ? CharacterDatabase.PQuery("SELECT COUNT(*) FROM `mod_transmog_item` WHERE `owner_guid` = %u", guid) : nullptr)
    {
        if (uint32 const count = transmogs->Fetch()[0].GetUInt32())
        {
            MailDraft draft(std::string("Fashion coins"), std::string("Fashion coins"));
            if (Item* item = Item::CreateItem(ITEM_FASHION_COIN, count))
            {
                item->SaveToDB();
                draft.AddItem(item);
            }
            draft.SendMailTo(MailReceiver(ObjectGuid(HIGHGUID_PLAYER, guid)), MailSender(MAIL_NORMAL, uint32(0), MAIL_STATIONERY_GM));
        }
    }

    nlohmann::json reply;
    reply["transferStatus"] = true;
    reply["data"] = PlayerDumpWriter().GetDump(guid);
    reply["realmId"] = realmID;
    return reply.dump(-1, ' ', false, nlohmann::json::error_handler_t::replace);
}

std::string TransferApi::ProceedTransfer(std::string const& data, uint32 accountId, uint32 oldGuid)
{
    std::string const directory = sConfig.GetStringDefault("PDumpDir", "pdump");
#ifdef _WIN32
    _mkdir(directory.c_str());
#else
    mkdir(directory.c_str(), 0750);
#endif

    uint32 const guid = sObjectMgr.GeneratePlayerLowGuid();
    std::string const file = directory + "/transfer_" + std::to_string(accountId) + "_" + std::to_string(guid) + ".dump";
    {
        std::ofstream out(file.c_str());
        out << data;
    }

    DumpReturn const result = PlayerDumpReader().LoadDump(file, accountId, "", guid);
    sLog.Out(LOG_BASIC, LOG_LVL_MINIMAL, "Transfer to account %u: new character %u, result %u.", accountId, guid, uint32(result));

    if (result == DUMP_SUCCESS)
    {
        std::remove(file.c_str());
        m_imports.push_back({ IMPORT_FINISH_DELAY, guid, oldGuid });
    }

    nlohmann::json reply;
    reply["transferResult"] = uint32(result);
    return reply.dump();
}

void TransferApi::FinishImport(Import const& import)
{
    auto result = CharacterDatabase.PQuery("SELECT `name` FROM `characters` WHERE `guid` = %u", import.guid);
    if (!result)
    {
        sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "Transfer: character %u was not written.", import.guid);
        return;
    }
    std::string const name = result->Fetch()[0].GetCppString();

    // marks the character, the first login takes away what may not be transferred
    CharacterDatabase.PExecute("UPDATE `characters` SET `custom_flags` = `custom_flags` | %u WHERE `guid` = %u", uint32(CUSTOM_PLAYER_FLAG_WAS_TRANSFERRED), import.guid);
    if (import.oldGuid && DatabaseHasTable(LoginDatabase, "shop_logs"))
        LoginDatabase.PExecute("UPDATE `shop_logs` SET `guid` = %u WHERE `guid` = %u", import.guid, import.oldGuid);

    // the same character imported twice within a minute is taken off the account
    auto const previous = m_importedNames.find(name);
    if (previous != m_importedNames.end() && time(nullptr) - previous->second < MINUTE)
        CharacterDatabase.PExecute("UPDATE `characters` SET `account` = 0 WHERE `guid` = %u", import.guid);
    m_importedNames[name] = time(nullptr);

    sObjectMgr.LoadPlayerCacheData(import.guid);
}
