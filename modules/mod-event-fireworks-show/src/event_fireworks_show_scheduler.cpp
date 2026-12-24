// SPDX-License-Identifier: GPL-2.0-or-later
// The Fireworks show's scheduler: the show event (6) runs in the first ten minutes of the hours between 6 PM and
// 6 AM while the New Year, the Lunar New Year, July 4th or September 30th is active. It is a world event of the
// core's game event pass, registered from the module's loader.
#include "scriptPCH.h"
#include "GameEventMgr.h"
#include "McmLab.h"

#include <ctime>

namespace mod_event_fireworks_show
{
    enum
    {
        EVENT_FIREWORKS         = 6,
        EVENT_NEW_YEAR          = 34,
        EVENT_LUNAR_NEW_YEAR    = 38,
        EVENT_TOASTING_GOBLETS  = 39,
        EVENT_JULY_4TH          = 41,
        EVENT_SEPTEMBER_30TH    = 42,

        FIREWORKS_DURATION      = 10
    };

    /*
     * Fireworks Show
     */

    struct FireworksShow : WorldEvent
    {
        FireworksShow() : WorldEvent(EVENT_FIREWORKS) {}

        void Update() override;
        void Enable() override;
        void Disable() override;

        // The game event pass adds a second to the delay it is given; asking for the seconds to the next
        // minute keeps the start and the stop of the show within a minute of the clock.
        uint32 GetNextUpdateDelay() override { return 60 - uint32(time(nullptr) % 60); }

    private:
        bool IsHourBeginning(uint8 minutes = FIREWORKS_DURATION) const;
    };

    void FireworksShow::Update()
    {
        if (sGameEventMgr.IsActiveEvent(EVENT_NEW_YEAR) ||
            sGameEventMgr.IsActiveEvent(EVENT_LUNAR_NEW_YEAR) ||
            sGameEventMgr.IsActiveEvent(EVENT_JULY_4TH) ||
            sGameEventMgr.IsActiveEvent(EVENT_SEPTEMBER_30TH))
        {
            if (sGameEventMgr.IsActiveEvent(EVENT_FIREWORKS))
            {
                if (!IsHourBeginning())
                    sGameEventMgr.StopEvent(EVENT_FIREWORKS);
            }
            else
            {
                if (IsHourBeginning())
                    sGameEventMgr.StartEvent(EVENT_FIREWORKS);
            }
        }
        else if (sGameEventMgr.IsActiveEvent(EVENT_FIREWORKS))
            sGameEventMgr.StopEvent(EVENT_FIREWORKS);
    }

    void FireworksShow::Enable()
    {

    }

    void FireworksShow::Disable()
    {
        if (sGameEventMgr.IsActiveEvent(EVENT_FIREWORKS))
            sGameEventMgr.StopEvent(EVENT_FIREWORKS);

        if (sGameEventMgr.IsActiveEvent(EVENT_NEW_YEAR) || sGameEventMgr.IsActiveEvent(EVENT_LUNAR_NEW_YEAR))
        {
            if (IsHourBeginning(20) && !sGameEventMgr.IsActiveEvent(EVENT_TOASTING_GOBLETS))
                sGameEventMgr.StartEvent(EVENT_TOASTING_GOBLETS, true);
        }
    }

    bool FireworksShow::IsHourBeginning(uint8 minutes) const
    {
        std::tm const tmv = McmLabLocalTime();

        // Fireworks happen only between 6 PM and 6 AM.
        if ((tmv.tm_hour > 6) && (tmv.tm_hour < 18))
            return false;

        return tmv.tm_min < minutes;
    }

    bool AddFireworksShowScheduler()
    {
        FireworksShow* show = new FireworksShow();
        if (sGameEventMgr.AddHardcodedEvent(show))
            return true;
        delete show;
        return false;
    }
}
