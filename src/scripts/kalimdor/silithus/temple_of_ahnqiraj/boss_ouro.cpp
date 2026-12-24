/*
 * Copyright (C) 2006-2011 ScriptDev2 <http://www.scriptdev2.com/>
 * Copyright (C) 2010-2011 ScriptDev0 <http://github.com/mangos-zero/scriptdev0>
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

/* ScriptData
SDName: Boss_Ouro
SD%Complete: 90
SDComment: Some minor adjustments may be required
SDCategory: Temple of Ahn'Qiraj
EndScriptData */

#include "scriptPCH.h"
#include "temple_of_ahnqiraj.h"

enum
{
    // ground spells
    SPELL_SWEEP                = 26103,
    SPELL_SANDBLAST            = 26102,
    SPELL_BOULDER              = 26616,
    SPELL_BERSERK              = 26615,

    // emerge spells
    SPELL_BIRTH                = 26262,                        // The Birth Animation
    SPELL_GROUND_RUPTURE       = 26100,                        // spell not confirmed
    SPELL_SUMMON_BASE          = 26133,                        // summons gameobject 180795
    SPELL_DESPAWN_BASE         = 26594,

    // submerge spells
    SPELL_SUBMERGE_VISUAL      = 26063,
    SPELL_SUMMON_OURO_MOUNDS   = 26058,                     // summons 5 dirt mounds
    SPELL_SUMMON_TRIGGER       = 26284,

    // SPELL_SUMMON_OURO_TRIGG = 26642,
    SPELL_SUMMON_OURO          = 26061,                     // used by the script to summon the boss directly
    //SPELL_QUAKE              = 26093,

    // other spells - not used
    SPELL_SUMMON_SCARABS       = 26060,                     // triggered after 30 secs - cast by the Dirt Mounds
    SPELL_DIRTMOUND_PASSIVE    = 26092,                     // casts 26093 every 1 sec
    // SPELL_SET_OURO_HEALTH   = 26075,                     // removed from DBC
    // SPELL_SAVE_OURO_HEALTH  = 26076,                     // removed from DBC
    // SPELL_TELEPORT_TRIGGER  = 26285,                     // removed from DBC
    // SPELL_SUBMERGE_TRIGGER  = 26104,                     // removed from DBC
    SPELL_SUMMON_OURO_MOUND    = 26617,
    // SPELL_SCARABS_PERIODIC  = 26619,                     // cast by the Dirt Mounds in order to spawn the scarabs - removed from DBC

    // summoned npcs
    // NPC_OURO_SCARAB         = 15718,                  // summoned by Dirt Mounds
    NPC_OURO_TRIGGER           = 15717,
    NPC_DIRT_MOUND             = 15712,
};

/*
 * Sand Blast and sweep timers are based on June 2006 values (20-25s) as shown in
 * https://www.youtube.com/watch?v=REmX3uRTFkQ. The video is slightly sped up, so time was counted by the ticking of buffs on the player.
 * More confirmation from classic sniffs https://i.imgur.com/YIA8veT.png
 */
uint32 const SUBMERGE_ANIMATION_INVIS    = 2000;
uint32 const SWEEP_TIMER                 = 20500;









struct go_sandworm_baseAI: public GameObjectAI
{
    go_sandworm_baseAI(GameObject* pGo) : GameObjectAI(pGo), m_bActive(true) {}

    bool m_bActive;

    bool OnUse(Unit* pUser) override
    {
        WorldLocation loc;
        pUser->GetObjectScale();
        pUser->GetPosition(loc);

        if (m_bActive)
        {
            m_bActive = false;
            me->SendGameObjectCustomAnim();
        }
        else
        {
            me->SetRespawnTime(0);
            me->Delete();
        }
        return false;
    }
};

GameObjectAI* GetAIgo_sandworm_base(GameObject *pGo)
{
    return new go_sandworm_baseAI(pGo);
}

void AddSC_boss_ouro()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "go_sandworm_base";
    pNewScript->GOGetAI = &GetAIgo_sandworm_base;
    pNewScript->RegisterSelf();
}
