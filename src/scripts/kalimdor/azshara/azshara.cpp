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
SDName: Azshara
SD%Complete: 90
SDComment: Quest support: 2744, 3141
SDCategory: Azshara
EndScriptData */

/* ContentData
go_southfury_moonstone
mobs_spitelashes
EndContentData */

#include "scriptPCH.h"
#include "World.h"

//--Alita MAWS
enum
{
    SPELL_DARK_WATER = 25743,
    SPELL_FRENZY     = 19812,
    SPELL_RAMPAGE    = 25744,
    EMOTE_THE_BEAST_RETURNS = 11160,
    GO_BAY_OF_STORMS = 180670,
    FACTION_MONSTER  = 14,
};

struct Locations
{
    float x, y, z;
};

// out of combat waypoints
static Locations ronde[] =
{
    { 3525.413330f, -6673.905273f, -20.0f }, // because of the animation that falls I said to myself hop in the water. Not used.
    { 3561.725098f, -6647.203613f, -7.5f },  // between 57 and 58 meters from the maelstom // spawn
    { 3569.491211f, -6601.534668f, -7.5f },
    { 3567.581787f, -6601.534668f, -7.5f },

    { 3556.089844f, -6580.337402f, -7.5f },
    { 3535.929199f, -6566.029785f, -7.5f },
    { 3512.707275f, -6560.118164f, -7.5f },
    { 3481.141113f, -6564.093262f, -7.5f },

    { 3471.087158f, -6577.640137f, -7.5f },
    { 3457.589844f, -6601.105957f, -7.5f },
    { 3455.857666f, -6626.840820f, -7.5f },
    { 3464.808838f, -6650.078613f, -7.5f },

    { 3482.844238f, -6667.317383f, -7.5f },
    { 3506.620361f, -6675.020020f, -7.5f },
    { 3525.413330f, -6673.905273f, -7.5f }
};


//--

struct go_bay_of_stormsAI : public GameObjectAI
{
    go_bay_of_stormsAI(GameObject* go) : GameObjectAI(go)
    {
        m_animId = 0;
        m_playAnimTimer = 1000;
    }

    uint32 m_animId;
    uint32 m_playAnimTimer;

    void UpdateAI(uint32 const diff) override
    {
        if (m_playAnimTimer < diff)
        {
            m_playAnimTimer = urand(3000, 8000);
            me->SendGameObjectCustomAnim(m_animId);

            if (m_animId >= 2)
                m_animId = 0;
            else
                m_animId++;
        }
        else
            m_playAnimTimer -= diff;
    }
};

GameObjectAI* GetAI_go_bay_of_storms(GameObject* gameobject)
{
    return new go_bay_of_stormsAI(gameobject);
}

void AddSC_azshara()
{
    Script* newscript;

    //--

    newscript = new Script;
    newscript->Name = "go_bay_of_storms";
    newscript->GOGetAI = &GetAI_go_bay_of_storms;
    newscript->RegisterSelf();
}
