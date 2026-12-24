// Westfall's two night and day schedulers: Leprithus and the Rotten Ghouls spawn at night, the Moonbrook graveyard
// vultures (Fleshrippers) in daylight. Both are world events of the core's game event pass, registered from the
// module's loader.
#include "scriptPCH.h"
#include "GameEventMgr.h"

#include <ctime>

namespace mod_zone_westfall
{
    enum LeprithusEventState
    {
        LEPRITHUS_EVENT_NONE = 0,
        LEPRITHUS_EVENT_ONGOING = 150
    };

    enum MoonbrookEventState
    {
        MOONBROOK_EVENT_NONE = 0,
        MOONBROOK_EVENT_ONGOING = 151
    };

    // The game event pass adds a second to the delay it is given; asking for the seconds to the next
    // minute keeps the change of the hour within a minute of the clock.
    static uint32 SecondsToNextMinute()
    {
        return 60 - uint32(time(nullptr) % 60);
    }

    /*
    * Leprithus (rare) & Rotten Ghouls spawn at night
    */

    struct Leprithus : WorldEvent
    {
        Leprithus() : WorldEvent(LEPRITHUS_EVENT_ONGOING) {}

        void Update() override;
        void Enable() override;
        void Disable() override;
        uint32 GetNextUpdateDelay() override { return SecondsToNextMinute(); }

    private:
        LeprithusEventState GetLeprithusState();
    };

    void Leprithus::Update()
    {
        auto event = GetLeprithusState();

        if (event == LEPRITHUS_EVENT_ONGOING)
        {
            if (!sGameEventMgr.IsActiveEvent(LEPRITHUS_EVENT_ONGOING))
                sGameEventMgr.StartEvent(LEPRITHUS_EVENT_ONGOING, true);
        }
        else if (sGameEventMgr.IsActiveEvent(LEPRITHUS_EVENT_ONGOING))
            sGameEventMgr.StopEvent(LEPRITHUS_EVENT_ONGOING, true);
    }

    void Leprithus::Enable()
    {

    }

    void Leprithus::Disable()
    {
        if (sGameEventMgr.IsActiveEvent(LEPRITHUS_EVENT_ONGOING))
            sGameEventMgr.StopEvent(LEPRITHUS_EVENT_ONGOING, true);
    }

    LeprithusEventState Leprithus::GetLeprithusState()
    {
        time_t const now = time(nullptr);
        std::tm const tmv = *localtime(&now);

        if (tmv.tm_hour >= 22 || tmv.tm_hour <= 9)
            return LEPRITHUS_EVENT_ONGOING;

        return LEPRITHUS_EVENT_NONE;
    }

    /*
    * Moonbrook graveyard vultures(Fleshrippers) spawn at daylight
    */

    struct Moonbrook : WorldEvent
    {
        Moonbrook() : WorldEvent(MOONBROOK_EVENT_ONGOING) {}

        void Update() override;
        void Enable() override;
        void Disable() override;
        uint32 GetNextUpdateDelay() override { return SecondsToNextMinute(); }

    private:
        MoonbrookEventState GetMoonbrookState();
    };

    void Moonbrook::Update()
    {
        auto event = GetMoonbrookState();

        if (event == MOONBROOK_EVENT_ONGOING)
        {
            if (!sGameEventMgr.IsActiveEvent(MOONBROOK_EVENT_ONGOING))
                sGameEventMgr.StartEvent(MOONBROOK_EVENT_ONGOING, true);
        }
        else if (sGameEventMgr.IsActiveEvent(MOONBROOK_EVENT_ONGOING))
            sGameEventMgr.StopEvent(MOONBROOK_EVENT_ONGOING, true);
    }

    void Moonbrook::Enable()
    {

    }

    void Moonbrook::Disable()
    {
        if (sGameEventMgr.IsActiveEvent(MOONBROOK_EVENT_ONGOING))
            sGameEventMgr.StopEvent(MOONBROOK_EVENT_ONGOING, true);
    }

    MoonbrookEventState Moonbrook::GetMoonbrookState()
    {
        time_t const now = time(nullptr);
        std::tm const tmv = *localtime(&now);

        if (tmv.tm_hour < 21 && tmv.tm_hour > 9)
            return MOONBROOK_EVENT_ONGOING;

        return MOONBROOK_EVENT_NONE;
    }

    // Each scheduler starts and stops its own event; the core's window loop leaves them alone.
    bool AddWestfallSchedulers()
    {
        bool ok = true;

        Leprithus* leprithus = new Leprithus();
        if (!sGameEventMgr.AddHardcodedEvent(leprithus))
        {
            delete leprithus;
            ok = false;
        }

        Moonbrook* moonbrook = new Moonbrook();
        if (!sGameEventMgr.AddHardcodedEvent(moonbrook))
        {
            delete moonbrook;
            ok = false;
        }

        return ok;
    }
}
