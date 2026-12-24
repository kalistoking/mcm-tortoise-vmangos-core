/* Copyright (C) 2006 - 2009 ScriptDev2 <https://scriptdev2.svn.sourceforge.net/>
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

/* ScriptData
SDName: Instance_Scarlet_Monastery
SD%Complete: 50
SDComment:
SDCategory: Scarlet Monastery
EndScriptData */

#include "scriptPCH.h"
#include "Utilities/EventMap.h"
#include "scarlet_monastery.h"

enum AshbringerEventMisc
{
    NPC_SCARLET_SORCERER = 4294,
    NPC_SCARLET_MYRIDON = 4295,
    NPC_SCARLET_DEFENDER = 4298,
    NPC_SCARLET_CHAPLAIN = 4299,
    NPC_SCARLET_WIZARD = 4300,
    NPC_SCARLET_CENTURION = 4301,    
    NPC_SCARLET_CHAMPION = 4302,
    NPC_SCARLET_ABBOT = 4303,
    NPC_SCARLET_MONK = 4540,

    NPC_FAIRBANKS = 4542,
    NPC_COMMANDER_MOGRAINE = 3976,
    NPC_INQUISITOR_WHITEMANE = 3977,
    NPC_HIGHLORD_MOGRAINE = 16062,
    NPC_VORREL_SENGUTZ = 3981,

    GO_CHAPEL_DOOR   = 104591,
    GO_HIGH_INQUISITOR_DOOR = 104600,

    SAY_COMMANDER1  = 12390,
    SAY_COMMANDER2  = 12470,
    SAY_COMMANDER3  = 12472,
    SAY_ASHBRINGER1 = 12469,
    SAY_ASHBRINGER2 = 12471,
    SAY_ASHBRINGER3 = 12473,
    YELL_COMMANDER  = 12389,
    YELL_WHITEMANE  = 2973,

    SPELL_AB_EFFECT_000 = 28441,
    SPELL_FORGIVENESS = 28697,
    SPELL_MOGRAINE_COMETH_DND = 28688,
    SPELL_ASHBRINGER = 28282,

    MODEL_HIGHLORD_MOGRAINE = 16180,

    STAGE_MOGRAINE_NOT_STARTED = 0,
    STAGE_MOGRAINE_IN_PROGRESS = 1,
    STAGE_MOGRAINE_DIED_ONCE   = 2,
    STAGE_MOGRAINE_REVIVED     = 3,
    STAGE_MOGRAINE_DONE        = 4,

};

enum eEvents
{
    EVENT_KNEEL = 1,
    EVENT_TALK1,
    EVENT_SUMMON,
    EVENT_TALK2,
    EVENT_STAND,
    EVENT_TALK3,
    EVENT_TALK4,
    EVENT_SECOND_DOUBT,
    EVENT_POINT,
    EVENT_ROAR,
    EVENT_TALK5,
    EVENT_SPELL,
    EVENT_FORGIVEN,
    EVENT_DESPAWN
};



bool AreaTrigger_at_cathedral_entrance(Player* player, AreaTriggerEntry const* areaTrigger)
{
    if (areaTrigger->id == 4089)
    {
        if (!player->HasAura(SPELL_ASHBRINGER))
            return false;

        ScriptedInstance* pInstance = (ScriptedInstance*)player->GetInstanceData();
        if (!pInstance || pInstance->GetData(TYPE_ASHBRINGER_EVENT) != NOT_STARTED)
            return false;

        pInstance->SetData(TYPE_ASHBRINGER_EVENT, IN_PROGRESS);
        if (Creature* pMograine = pInstance->GetCreature(pInstance->GetData64(DATA_MOGRAINE)))
            if (pMograine->IsAlive())
                DoScriptText(YELL_COMMANDER, pMograine, player);

        return true;
    }
    return false;
}

void AddSC_instance_scarlet_monastery()
{
    Script* newscript;
    newscript = new Script;
    newscript->Name = "at_cathedral_entrance";
    newscript->pAreaTrigger = &AreaTrigger_at_cathedral_entrance;
    newscript->RegisterSelf();
}
