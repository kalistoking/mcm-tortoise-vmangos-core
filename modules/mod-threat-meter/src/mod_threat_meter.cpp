// SPDX-License-Identifier: GPL-2.0-or-later
// Threat meter of the Turtle client: the addon sends "TWT_UDTSv4" on party or raid chat and gets the threat list
// of the selected elite creature back ("TWTv4=name:tanking:threat:percent:melee;...", with "_TM" also "#TMTv1=...").
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Chat.h"
#include "Group.h"
#include "ThreatManager.h"
#include "WorldSession.h"

#include <cmath>
#include <cstdlib>
#include <cstring>
#include <list>
#include <string>

namespace
{
    // Tortoise ThreatManager::UnitDetailedThreatSituation.
    std::string ThreatPercent(float threat, int tankThreat, bool isMelee)
    {
        float pct = threat * 100 / (tankThreat * (isMelee ? 1.1 : 1.3));
        pct = float(int(pct * 10 + .5)) / 10;
        return std::to_string(pct > 100 ? 100.0f : pct);
    }

    Unit* TankOf(Creature* creature)
    {
        HostileReference* ref = creature->GetThreatManager().getCurrentVictim();
        return ref ? ref->getTarget() : nullptr;
    }

    void SendThreat(Creature* creature, Player* requester, int limit, bool tankMode)
    {
        if (!creature->IsInCombat() || !creature->IsElite() || !creature->IsAlive())
            return;

        if (!requester->IsAlive() || !requester->GetGroup())
            return;

        Unit* tank = TankOf(creature);
        if (!tank || creature->GetThreatManager().isThreatListEmpty())
            return;

        ThreatList const& threatList = creature->GetThreatManager().getThreatList();

        int const tankThreat = int(std::round(creature->GetThreatManager().getThreat(tank)));
        if (tankThreat <= 0)
            return;

        int myPos = -1;
        for (HostileReference* ref : threatList)
        {
            ++myPos;
            if (ref->getTarget() == requester)
                break;
        }

        std::string packet = "TWTv4=";
        int position = -1;
        for (HostileReference* ref : threatList)
        {
            ++position;

            // at most "limit" rows, the last one being the requester when they are below the limit
            if (myPos < limit && position >= limit)
                continue;
            if (myPos >= limit && position > limit - 2 && position != myPos)
                continue;

            int const threat = int(std::round(ref->getThreat()));
            if (threat <= 0 || !ref->getTarget())
                continue;

            bool const isTanking = ref->getTarget() == tank;
            bool const isMelee = ref->getSourceUnit()->CanReachWithMeleeAutoAttack(ref->getTarget());

            packet += std::string(ref->getTarget()->GetName()) + ":";
            packet += std::to_string(int(isTanking)) + ":";
            packet += std::to_string(threat) + ":";
            packet += (isTanking ? std::to_string(100.0f) : ThreatPercent(float(threat), tankThreat, isMelee)) + ":";
            packet += std::to_string(int(isMelee));
            packet += ";";
        }

        if (packet.length() > 3096)
            return;
        packet.pop_back();

        // Tank mode: for up to five other elites within 5 yards that attack the requester, the runner-up on threat.
        if (tankMode)
        {
            std::list<std::string> rows;
            uint32 nearby = 0;
            for (Unit* attacker : requester->GetAttackers())
            {
                Creature* other = attacker->ToCreature();
                if (!other || !requester->IsWithinDistInMap(other, 5.0f))
                    continue;
                ++nearby;

                if (rows.size() > 4 || !other->CanHaveThreatList() || !other->IsElite() || !other->IsInCombat())
                    continue;
                if (other->GetThreatManager().isThreatListEmpty() || TankOf(other) != requester)
                    continue;

                ThreatList const& list = other->GetThreatManager().getThreatList();
                if (list.size() < 2)
                    continue;

                auto second = list.begin();
                if ((*second)->getTarget() == requester)
                    ++second;

                int const myThreat = int(std::round(other->GetThreatManager().getThreat(requester)));
                if (myThreat <= 0 || !(*second)->getTarget())
                    continue;

                bool const isMelee = (*second)->getSourceUnit()->CanReachWithMeleeAutoAttack((*second)->getTarget());
                rows.push_back(std::string(other->GetName()) + ":" + std::to_string(other->GetGUIDLow()) + ":" +
                    (*second)->getTarget()->GetName() + ":" + ThreatPercent((*second)->getThreat(), myThreat, isMelee));
            }

            if (nearby >= 2 && rows.size() > 1)
            {
                packet += "#TMTv1=";
                for (std::string const& row : rows)
                    packet += row + ";";
                packet.pop_back();
            }
        }

        if (packet.length() > 3096)
            return;

        WorldPacket data;
        std::string const text = "TWT \t" + packet;
        ChatHandler::BuildChatPacket(data, requester->GetGroup()->isRaidGroup() ? CHAT_MSG_RAID : CHAT_MSG_PARTY,
            text.c_str(), LANG_ADDON, requester->GetChatTag(), requester->GetObjectGuid(), requester->GetName());
        requester->GetSession()->SendPacket(&data);
    }

    class ModThreatMeterPlayer : public PlayerScript
    {
    public:
        ModThreatMeterPlayer() : PlayerScript("mod-threat-meter_player", { PLAYERHOOK_ON_ADDON_MESSAGE }) {}

        bool OnAddonMessage(Player* from, std::string const& msg) override
        {
            if (!from || !from->GetSession() || !strstr(msg.c_str(), "TWT_UDTSv4"))
                return false;

            if (from->IsGameMaster())
                return true;

            Creature* target = from->GetSelectedCreature();
            if (!target || !target->CanHaveThreatList())
                return true;

            int limit = 4;
            size_t const pos = msg.find("limit=");
            if (pos != std::string::npos)
            {
                size_t const digit = msg.find_first_of("0123456789", pos + 6);
                if (digit == std::string::npos || digit > pos + 7)
                    return true;
                limit = atoi(msg.substr(digit, pos + 8 - digit).c_str());
            }
            if (limit <= 0 || limit > 15)
                return true;

            SendThreat(target, from, limit, msg.find("_TM") != std::string::npos);
            return true;
        }
    };
}

void Addmod_threat_meterScripts()
{
    new ModThreatMeterPlayer();
}
