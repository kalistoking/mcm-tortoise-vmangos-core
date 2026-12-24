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
SDName: Arathi Highlands
SD%Complete: 100
SDComment: Quest support: 665
SDCategory: Arathi Highlands
EndScriptData */

/* ContentData
npc_professor_phizzlethorpe
EndContentData */

#include "scriptPCH.h"

/*######
## npc_professor_phizzlethorpe
######*/

enum
{
    SAY_PROGRESS_1          = 845,
    SAY_PROGRESS_2          = 846,
    SAY_PROGRESS_3          = 847,
    EMOTE_PROGRESS_4        = 848,
    SAY_AGGRO               = 859,
    SAY_PROGRESS_5          = 849,
    SAY_PROGRESS_6          = 850,
    SAY_PROGRESS_7          = 851,
    EMOTE_PROGRESS_8        = 889,
    SAY_PROGRESS_9          = 890,

    QUEST_SUNKEN_TREASURE   = 665,
    ENTRY_VENGEFUL_SURGE    = 2776
};




/*####
# npc_shakes_o_breen
####*/

enum
{
    QUEST_DEATH_FROM_BELOW     = 667,

    NPC_DAGGERSPINE_RAIDER     = 2595,
    NPC_DAGGERSPINE_SORCERESS  = 2596,

    BREEN_YELL_1 = 6372,
    NAGA_YELL_1  = 854,
    BREEN_SAY_2  = 863,
};

static float m_afNagaCoord[4][4] =
{
    { -2154.049f, -1969.738f, 15.371f, 5.54f },
    { -2157.606f, -1972.530f, 15.552f, 5.54f },
    { -2157.533f, -1968.904f, 15.410f, 5.54f },
    { -2109.839f, -2017.029f, 6.0080f, 5.54f },
};




/*######
## npc_kinelory
######*/

enum
{
    SAY_START               = 816,
    SAY_REACH_BOTTOM        = 817,
    SAY_AGGRO_KINELORY      = 897,
    SAY_AGGRO_JORELL        = 896,
    SAY_WATCH_BACK          = 818,
    EMOTE_BELONGINGS        = 819,
    SAY_DATA_FOUND          = 821,
    SAY_ESCAPE              = 822,
    SAY_FINISH              = 892,
    EMOTE_HAND_PACK         = 891,

    SPELL_REJUVENATION      = 3627,
    SPELL_BEAR_FORM         = 4948,

    NPC_JORELL              = 2733,
    NPC_QUAE                = 2712,

    QUEST_HINTS_NEW_PLAGUE  = 660
};




struct go_arathi_cannon_fireAI : public GameObjectAI
{
    go_arathi_cannon_fireAI(GameObject* pGo) : GameObjectAI(pGo) { }

    bool OnUse(Unit* user) override
    {
        // disable trap
        return true;
    }
};

GameObjectAI* GetAIgo_arathi_cannon_fire(GameObject *pGo)
{
    return new go_arathi_cannon_fireAI(pGo);
}

struct DeathFromBelowCannonFireScript : SpellScript
{
    bool OnCheckTarget(Spell const* /*spell*/, Unit* target, SpellEffectIndex /*eff*/) const final
    {
        return !target->IsCharmerOrOwnerPlayerOrPlayerItself();
    }
};

SpellScript* GetScript_DeathFromBelowCannonFire(SpellEntry const*)
{
    return new DeathFromBelowCannonFireScript();
}

void AddSC_arathi_highlands()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "go_arathi_cannon_fire";
    newscript->GOGetAI = &GetAIgo_arathi_cannon_fire;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "spell_death_from_below_cannon_fire";
    newscript->GetSpellScript = &GetScript_DeathFromBelowCannonFire;
    newscript->RegisterSelf();
}
