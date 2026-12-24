// SPDX-License-Identifier: GPL-2.0-or-later
// The Toasting Goblets scheduler: the goblets event (39) runs in minutes 10-20 of the hours the Fireworks show
// is up (6 PM to 6 AM) while the New Year or the Lunar New Year is active. It is a world event of the core's game
// event pass, registered from the module's loader.
#include "scriptPCH.h"
#include "GameEventMgr.h"
#include "McmLab.h"

#include <ctime>

namespace mod_event_fireworks_show
{
    enum
    {
        EVENT_NEW_YEAR          = 34,
        EVENT_LUNAR_NEW_YEAR    = 38,
        EVENT_TOASTING_GOBLETS  = 39
    };

    /*
    * Post Firework Show Toasting Goblets
    */

    struct ToastingGoblets : WorldEvent
    {
        ToastingGoblets() : WorldEvent(EVENT_TOASTING_GOBLETS) {}

        void Update() override;
        void Enable() override;
        void Disable() override;

        // The game event pass adds a second to the delay it is given; asking for the seconds to the next
        // minute keeps the start and the stop of the window within a minute of the clock.
        uint32 GetNextUpdateDelay() override { return 60 - uint32(time(nullptr) % 60); }

    private:
        bool ShouldEnable() const;
    };

    void ToastingGoblets::Update()
    {
        if (sGameEventMgr.IsActiveEvent(EVENT_TOASTING_GOBLETS))
        {
            if (!ShouldEnable())
                sGameEventMgr.StopEvent(EVENT_TOASTING_GOBLETS, true);
        }
        else
        {
            if (ShouldEnable())
                sGameEventMgr.StartEvent(EVENT_TOASTING_GOBLETS, true);

        }
    }

    void ToastingGoblets::Enable()
    {

    }

    void ToastingGoblets::Disable()
    {
        if (sGameEventMgr.IsActiveEvent(EVENT_TOASTING_GOBLETS))
            sGameEventMgr.StopEvent(EVENT_TOASTING_GOBLETS, true);
    }

    bool ToastingGoblets::ShouldEnable() const
    {
        if (!(sGameEventMgr.IsActiveEvent(EVENT_NEW_YEAR) ||
            sGameEventMgr.IsActiveEvent(EVENT_LUNAR_NEW_YEAR)))
            return false;

        std::tm const tmv = McmLabLocalTime();

        // Fireworks happen only between 6 PM and 6 AM.
        if ((tmv.tm_hour > 6) && (tmv.tm_hour < 18))
            return false;

        return tmv.tm_min >= 10 && tmv.tm_min <= 20;
    }

    bool AddToastingGobletsScheduler()
    {
        ToastingGoblets* goblets = new ToastingGoblets();
        if (sGameEventMgr.AddHardcodedEvent(goblets))
            return true;
        delete goblets;
        return false;
    }
}
