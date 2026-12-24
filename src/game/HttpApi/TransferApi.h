#ifndef TRANSFER_API_H
#define TRANSFER_API_H

#include "Common.h"

#include <functional>
#include <future>
#include <map>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

namespace httplib { class SSLServer; }

// HTTPS API of the Tortoise server for character transfers between realms:
// POST /transfer/init dumps a character, POST /transfer/proceed imports it.
// Requests are carried out on the world thread.
class TransferApi
{
public:
    static TransferApi* instance();

    void Start();
    void Stop();
    void Update(uint32 diff);

private:
    struct Job
    {
        std::function<std::string()> run;
        std::promise<std::string> reply;
    };

    struct Import
    {
        uint32 delay;
        uint32 guid;
        uint32 oldGuid;
    };

    std::string RunOnWorldThread(std::function<std::string()> const& run);
    std::string InitTransfer(uint32 guid);
    std::string ProceedTransfer(std::string const& data, uint32 accountId, uint32 oldGuid);
    void FinishImport(Import const& import);

    std::unique_ptr<httplib::SSLServer> m_server;
    std::thread m_thread;
    std::string m_key;

    std::mutex m_lock;
    std::vector<std::shared_ptr<Job>> m_jobs;
    bool m_stopped = true;

    std::vector<Import> m_imports;
    std::map<std::string, time_t> m_importedNames;
};

#define sTransferApi (TransferApi::instance())

#endif
