/*
 * Copyright (C) 2005-2011 MaNGOS <http://getmangos.com/>
 * Copyright (C) 2009-2011 MaNGOSZero <https://github.com/mangos/zero>
 * Copyright (C) 2011-2016 Nostalrius <https://nostalrius.org>
 * Copyright (C) 2016-2017 Elysium Project <https://github.com/elysium-project>
 *
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program; if not, write to the Free Software
 * Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA
 */

#ifndef MANGOS_GAMEEVENT_MGR_H
#define MANGOS_GAMEEVENT_MGR_H

#include "Common.h"
#include "SharedDefines.h"
#include "Platform/Define.h"
#include "Policies/Singleton.h"

#define max_ge_check_delay 86400                            // 1 day in seconds
#define default_year_length 525600                          // 365 days in minutes

class Creature;
class GameObject;
class MapPersistentState;

enum SilithusPVPEventState
{
    SILITHUS_PVP_EVENT_OFF    = 0,
    SILITHUS_PVP_EVENT_ON     = 103
};

struct GameEventData
{
    GameEventData() : start(1), end(0), occurence(0), length(0), holiday_id(HOLIDAY_NONE), hardcoded(0), disabled(0), leapDays(0)
    {
    }

    time_t start;
    time_t end;
    uint32 occurence;                                       // Delay in minutes between occurences of the event
    uint32 length;                                          // Length in minutes of the event
    HolidayIds holiday_id;
    std::string description;
    uint8 hardcoded;
    uint8 disabled;
    uint8 leapDays;                                         // Leap days between current and start date

    bool isValid() const { return length > 0; }
};

struct GameEventCreatureData
{
    uint32 entry_id;
    uint32 display_id;
    uint32 equipment_id;
    uint32 spell_id_start;
    uint32 spell_id_end;
};

struct GameEventMail
{
    GameEventMail() : raceMask(0), questId(0), mailTemplateId(0), senderEntry(0) {}
    GameEventMail(uint32 _raceMask, uint32 _quest, uint32 _mailTemplateId, uint32 _senderEntry)
        : raceMask(_raceMask), questId(_quest), mailTemplateId(_mailTemplateId), senderEntry(_senderEntry) {}

    uint32 raceMask;
    uint32 questId;                                         // quest must be rewarded if set
    uint32 mailTemplateId;
    uint32 senderEntry;
};

struct WorldEvent
{
    explicit WorldEvent(uint16 eventId) : m_eventId(eventId) {}
    virtual ~WorldEvent() {}

    uint16 m_eventId;

    virtual void Update() {}
    virtual void Enable() {}
    virtual void Disable() {}
    virtual uint32 GetNextUpdateDelay() { return max_ge_check_delay; }
};

typedef std::pair<uint32, GameEventCreatureData> GameEventCreatureDataPair;
typedef std::vector<WorldEvent*> HardcodedEventList;

class GameEventMgr
{
    public:
        GameEventMgr();
        ~GameEventMgr();
        typedef std::set<uint16> ActiveEvents;
        typedef std::vector<GameEventData> GameEventDataMap;
        ActiveEvents const& GetActiveEventList() const { return m_ActiveEvents; } // not thread-safe to use outside of world update
        GameEventDataMap const& GetEventMap() const { return mGameEvent; }
        bool CheckOneGameEvent(uint16 entry, time_t currenttime) const;
        uint32 NextCheck(uint16 entry) const;
        void LoadFromDB();
        void Initialize(MapPersistentState* state);         // called at new MapPersistentState object create
        uint32 Update(ActiveEvents const* activeAtShutdown = nullptr);

        void UpdateSilithusPVP(); // TODO - check this event
        void SetSilithusPVPEventCompleted(bool state);
        bool GetSilithusPVPEventCompleted() const;

        bool IsValidEvent(uint16 event_id) const { return event_id < mGameEvent.size() && mGameEvent[event_id].isValid(); }
        bool IsActiveEvent(uint16 event_id) const { return m_ActiveEvents.find(event_id) != m_ActiveEvents.end(); }
        bool IsActiveHoliday(HolidayIds id);
        uint32 Initialize();
        void StartEvent(uint16 event_id, bool overwrite = false, bool resume = false);
        void StopEvent(uint16 event_id, bool overwrite = false);
        void EnableEvent(uint16 event_id, bool enable);
        void EnableEvent(uint16 event_id, bool enable, bool updateDB);
        bool IsEnabled(uint16 event_id);
        template<typename T>
        int16 GetGameEventId(uint32 guid_or_poolid);

        GameEventCreatureData const* GetCreatureUpdateDataForActiveEvent(uint32 lowguid) const;
        HardcodedEventList mGameEventHardcodedList;

        // Registers a world event. Its owner is the dynamic module whose loader is
        // running (ScriptMgr::GetRegisteringModule), else "<core>": a statically
        // linked module and a registration outside a module loader count as core and
        // are never dropped. Every id in alsoDriven is an event this WorldEvent starts
        // and stops itself; the window loop leaves those ids alone too.
        // Returns false (and logs) for a null event, an id without a game_event row, or
        // an id already driven by another owner. The same dynamic module registering
        // again (a `module load` of a newer build without an unload) replaces its entry.
        bool AddHardcodedEvent(WorldEvent* event, std::vector<uint16> const& alsoDriven = {});

        // Drops every world event registered by moduleName and restores the rows'
        // own hardcoded flags. The objects are not deleted: an unloaded module's
        // library stays in memory. Returns the count dropped.
        uint32 RemoveHardcodedEventsOfModule(std::string const& moduleName);

        // Who drives the event: the owner's name ("<core>" or a module) when the id is
        // among some owner's driven ids, else an empty string (the window or schedule).
        std::string const& GetEventOwner(uint16 eventId) const;

        // The calendar rule of an event that no world event drives: a condition tree evaluated at every events pass
        // (game_event_schedule). While the hold condition is true the event is left as it is.
        struct GameEventSchedule
        {
            uint32 condition = 0;                           // game_event_schedule.condition_id; 0 = no schedule row
            uint32 holdCondition = 0;                       // game_event_schedule.hold_condition_id; 0 = no hold
        };
        void LoadScheduleConditions();                      // after the conditions are loaded
        GameEventSchedule const* GetEventSchedule(uint16 eventId) const;   // nullptr when the event has no schedule row
    private:
        struct HardcodedEventOwner
        {
            WorldEvent* event;
            std::string module;                             // "<core>" or the dynamic module's name; never empty
            std::vector<uint16> driven;                     // m_eventId first, then alsoDriven
            std::vector<uint8> savedHardcoded;              // the rows' flags before the registration, same order
        };
        std::vector<HardcodedEventOwner> m_hardcodedEventOwners;
        std::vector<GameEventSchedule> m_eventSchedule;     // indexed by event id
        void WakeEventsPass();
        bool m_IsSilithusEventCompleted;
        void ApplyNewEvent(uint16 event_id, bool resume);
        void UnApplyEvent(uint16 event_id);
        void GameEventSpawn(int16 event_id);
        void GameEventUnspawn(int16 event_id);
        void UpdateCreatureData(int16 event_id, bool activate);
        void UpdateEventQuests(uint16 event_id, bool activate);
        void SendEventMails(int16 event_id);
    protected:
        typedef std::vector<uint32> GuidList;
        typedef std::vector<uint16> IdList;
        typedef std::vector<GuidList> GameEventGuidMap;
        typedef std::vector<IdList> GameEventIdMap;
        typedef std::vector<GameEventCreatureDataPair> GameEventCreatureDataList;
        typedef std::vector<GameEventCreatureDataList> GameEventCreatureDataMap;
        typedef std::multimap<uint32, uint32> GameEventCreatureDataPerGuidMap;
        typedef std::pair<GameEventCreatureDataPerGuidMap::const_iterator,GameEventCreatureDataPerGuidMap::const_iterator> GameEventCreatureDataPerGuidBounds;

        typedef std::vector<uint32> QuestList;
        typedef std::vector<QuestList> GameEventQuestMap;
        GameEventQuestMap mGameEventQuests;                 // events size, only positive event case

        GameEventCreatureDataMap mGameEventCreatureData;    // events size, only positive event case
        GameEventCreatureDataPerGuidMap mGameEventCreatureDataPerGuid;

        typedef std::vector<GameEventMail> MailList;
        typedef std::vector<MailList> GameEventMailMap;
        GameEventMailMap  mGameEventMails;                  // events*2-1

        GameEventGuidMap  mGameEventCreatureGuids;          // events*2-1
        GameEventGuidMap  mGameEventGameobjectGuids;        // events*2-1
        GameEventIdMap    mGameEventSpawnPoolIds;           // events size, only positive event case
        GameEventDataMap  mGameEvent;
        ActiveEvents m_ActiveEvents;
        bool m_IsGameEventsInit;
};

#define sGameEventMgr MaNGOS::Singleton<GameEventMgr>::Instance()

#endif
