/*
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

#include "scriptPCH.h"
#include "Utilities/EventMap.h"
#include "deadmines.h"

enum DeadMinesEvents : uint16
{
    EVENT_IRON_DOOR_ALARM1   = 1,
    EVENT_IRON_DOOR_ALARM2   = 2,
    EVENT_GUNPOWDER_OVERSEER = 3
};

static uint32 const aIronDoorAlarmRunners[] = { GUID_IRON_DOOR_ALARM_1, GUID_IRON_DOOR_ALARM_2, GUID_IRON_DOOR_ALARM_3 };



bool AreaTrigger_at_dmf_chest_dm(Player* pPlayer, AreaTriggerEntry const* pAt)
{
    // Darkmoon chest visible only for players on the quest
    if (pPlayer->GetQuestStatus(QUEST_FORTUNE_AWAITS) == QUEST_STATUS_COMPLETE)
    {
        if (GameObject* pGo = pPlayer->FindNearestGameObject(GO_DMF_CHEST, 100.0f))
            pGo->SetVisible(true);
    }

    return false;
}

void AddSC_instance_deadmines()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "at_dmf_chest_dm";
    newscript->pAreaTrigger = &AreaTrigger_at_dmf_chest_dm;
    newscript->RegisterSelf();
}
