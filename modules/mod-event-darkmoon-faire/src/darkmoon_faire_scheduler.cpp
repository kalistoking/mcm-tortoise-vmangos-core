// SPDX-License-Identifier: GPL-2.0-or-later
// The Darkmoon Faire's scheduler: which of the faire's four game events runs this week.
// It is a world event of the core's game event pass, registered from the module's loader.
#include "scriptPCH.h"
#include "GameEventMgr.h"
#include "McmLab.h"

#include <ctime>

namespace mod_event_darkmoon_faire
{
    enum DarkmoonState
    {
        DARKMOON_NONE = 0,
        DARKMOON_A2_INSTALLATION = 23,
        DARKMOON_A2 = 4,
        DARKMOON_H2_INSTALLATION = 24,
        DARKMOON_H2 = 5,
    };

    static const uint16 DMFValidEvent[] =
    {
        DARKMOON_A2_INSTALLATION, DARKMOON_A2,
        DARKMOON_H2_INSTALLATION, DARKMOON_H2
    };

    struct DarkmoonFaire : WorldEvent
    {
        DarkmoonFaire() : WorldEvent(DARKMOON_A2) {}

        void Update() override;
        void Enable() override;
        void Disable() override;
        uint32 GetNextUpdateDelay() override;

    private:
        DarkmoonState GetDarkmoonState();
    };

    void DarkmoonFaire::Update()
    {
        auto event = GetDarkmoonState();

        // Stops first: an object shared by two of these events survives the hand-over only if the
        // stop of the old owner runs before the start of the new one.
        for (uint16 i : DMFValidEvent)
        {
            if (!sGameEventMgr.IsValidEvent(i))
                continue;

            if (i != event && sGameEventMgr.IsActiveEvent(i))
                sGameEventMgr.StopEvent(i, true);
        }

        for (uint16 i : DMFValidEvent)
        {
            if (!sGameEventMgr.IsValidEvent(i))
                continue;

            if (i == event && !sGameEventMgr.IsActiveEvent(i))
                sGameEventMgr.StartEvent(i, true);
        }
    }

    void DarkmoonFaire::Enable()
    {

    }

    void DarkmoonFaire::Disable()
    {

    }

    // The game event pass adds a second to the delay it is given; asking for the seconds to the next
    // minute keeps a change of week or of the Wednesday within a minute of the clock.
    uint32 DarkmoonFaire::GetNextUpdateDelay()
    {
        return 60 - uint32(time(nullptr) % 60);
    }

    DarkmoonState DarkmoonFaire::GetDarkmoonState()
    {
        std::tm const tmv = McmLabLocalTime();
        int weekOfTheYear = (((tmv.tm_yday - tmv.tm_wday + 7) / 7)) + 1;

        // Even week of the year = Horde, otherwise Alliance
        bool isHorde = weekOfTheYear % 2 == 0;

        if (tmv.tm_wday == 3) // Wednesday is installation time! :P
            return isHorde ? DARKMOON_H2_INSTALLATION : DARKMOON_A2_INSTALLATION;
        else
            return isHorde ? DARKMOON_H2 : DARKMOON_A2;
    }

    // The scheduler starts and stops all four events itself, so the core's window loop leaves them alone.
    bool AddDarkmoonFaireScheduler()
    {
        DarkmoonFaire* scheduler = new DarkmoonFaire();
        std::vector<uint16> driven(std::begin(DMFValidEvent), std::end(DMFValidEvent));
        if (sGameEventMgr.AddHardcodedEvent(scheduler, driven))
            return true;
        delete scheduler;
        return false;
    }
}
