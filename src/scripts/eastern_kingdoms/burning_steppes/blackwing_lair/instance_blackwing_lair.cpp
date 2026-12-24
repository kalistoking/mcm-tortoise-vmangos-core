/* Copyright (C) 2009 - 2010 ScriptDevZero <http://github.com/scriptdevzero/scriptdevzero>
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
#include "blackwing_lair.h"

static const Position EggSpawnCoords[] =
{
    {-7579.49f, -1051.48f, 408.157f, 0.523599f},
    {-7563.15f, -1088.71f, 413.381f, -0.453786f},
    {-7568.27f, -1097.68f, 413.381f, 2.79253f},
    {-7578.64f, -1089.95f, 413.381f, 2.21657f},
    {-7568.62f, -1086.58f, 413.381f, 0.855211f},
    {-7572.49f, -1095.03f, 413.381f, -2.86234f},
    {-7569.38f, -1079.73f, 413.381f, -2.68781f},
    {-7576.92f, -1083.69f, 413.381f, -2.89725f},
    {-7580.80f, -1067.29f, 408.490f, -2.98451f},
    {-7592.38f, -1035.68f, 408.157f, 1.62316f},
    {-7588.84f, -1053.79f, 408.157f, -1.72788f},
    {-7597.53f, -1094.54f, 408.490f, 2.37365f},
    {-7594.37f, -1102.90f, 408.490f, -0.907571f},
    {-7584.68f, -1075.84f, 408.490f, 3.01942f},
    {-7601.14f, -1077.11f, 408.218f, -1.27409f},
    {-7599.00f, -1044.77f, 408.157f, -1.02974f},
    {-7604.36f, -1060.25f, 408.157f, -2.77507f},
    { -7618.1f, -1069.33f, 408.490f, -1.32645f},
    {-7619.76f, -1058.94f, 408.490f, 1.81514f},
    {-7586.36f, -1024.43f, 408.490f, -2.93215f},
    {-7609.94f, -1035.11f, 408.490f, -1.93731f},
    {-7628.32f, -1044.57f, 408.490f, -0.174533f},
    {-7592.35f, -1010.84f, 408.490f, -2.54818f},
    {-7611.60f, -1020.32f, 413.381f, 3.08923f},
    {-7626.69f, -1011.71f, 413.381f, 0.226893f},
    {-7577.84f, -1035.97f, 408.490f, -1.11701f},
    {-7564.89f, -1058.87f, 408.490f, 2.28638f},
    {-7566.00f, -1045.93f, 408.490f, 3.05433f},
    {-7554.42f, -1061.50f, 408.490f, -2.28638f},
    {-7549.48f, -1069.96f, 408.490f, -0.523599f},
};

enum
{
    AT_ORB_OF_COMMAND           = 3847,
    AT_ENTER_VAEL_ROOM          = 3626,

    EGGS_COUNT                  = 30,

    SPELL_NATURE_IMMUNITY       = 7941,
    SPELL_FROST_IMMUNITY        = 7940,
    SPELL_FIRE_IMMUNITY         = 7942,
    SPELL_ARCANE_IMMUNITY       = 33020, // Spell_mod
    SPELL_MIND_EXHAUSTION       = 23958,
    SPELL_WARMING_FLAMES        = 23040,
    SPELL_SUPPRESSION_AURA      = 22247,

    GO_DOOR_RAZORGORE_ENTER     = 176964,
    GO_DOOR_RAZORGORE_EXIT      = 176965,
    GO_DOOR_NEFARIAN            = 176966,
    GO_DOOR_CHROMAGGUS_ENTER    = 179115,
    GO_DOOR_CHROMAGGUS_SIDE     = 179116,
    GO_LEVER_CHROMAGGUS_SIDE    = 179148,
    GO_DOOR_CHROMAGGUS_EXIT     = 179117,
    GO_DOOR_VAELASTRASZ         = 179364,
    GO_DOOR_LASHLAYER           = 179365,
    GO_BLACK_DRAGON_EGG         = 177807,
    GO_ORB_OF_DOMINATION        = 177808,
    GO_SUPPRESSION_ENGINE       = 179784,

    GOSSIP_OPTION_NEFARIUS      = 6045,

    CONDITION_SCEPTER_FAIL      = 1,
    CONDITION_SCEPTER_WIN       = 2,

    SAY_DEATH                   = 9591,

    QUEST_BLACKHANDS_COMMAND    = 7761
};

void NefariusGossipOptionClicked(Creature* pCreature);





enum EggsOfRaz : uint32
{
    SAY_EGGS_BROKEN_1 = 9961,
    SAY_EGGS_BROKEN_2 = 9962,
    SAY_EGGS_BROKEN_3 = 9963
};



/*###############
## go_suppression
################*/

struct go_ai_suppression : public GameObjectAI
{
    go_ai_suppression(GameObject* go) : GameObjectAI(go), m_uiFumeTimer(urand(0, 5 * IN_MILLISECONDS)) {}

    uint32 m_uiFumeTimer;

    bool OnUse(Unit* /*user*/) override
    {
        ScriptedInstance* pInstance = (ScriptedInstance*)me->GetMap()->GetInstanceData();
        if (!pInstance)
            return false;

        // As long as Broodlord Lashlayer is alive, the GO will rearm on a random timer from 30 sec to 2 min
        // It will not rearm for the instance lifetime after Broodlord Lashlayer death
        if (me->GetGoState() == GO_STATE_READY)
        {
            if (pInstance->GetData(TYPE_LASHLAYER) != DONE)
                m_uiFumeTimer = urand(30, 2 * MINUTE) * IN_MILLISECONDS;
            else
                m_uiFumeTimer = WEEK * IN_MILLISECONDS;

            me->SetFlag(GAMEOBJECT_FLAGS, GO_FLAG_IN_USE);
            me->SetGoState(GO_STATE_ACTIVE);
            me->SetLootState(GO_READY);
        }
        
        return true;
    }

    // Visual effects for each GO is played on a 5 seconds timer. Sniff show that the GO should also be used (trap spell is cast).
    void UpdateAI(const uint32 uiDiff) override
    {
        if (m_uiFumeTimer)
        {
            if (m_uiFumeTimer <= uiDiff)
            {
                if (me->GetGoState() == GO_STATE_READY)
                {
                    me->SendGameObjectCustomAnim();
                    me->CastSpell(nullptr, me->GetGOInfo()->trap.spellId, true);
                }
                else
                {
                    me->RemoveFlag(GAMEOBJECT_FLAGS, GO_FLAG_IN_USE);
                    me->SetGoState(GO_STATE_READY);
                }

                m_uiFumeTimer = 5 * IN_MILLISECONDS;
            }
            else
                m_uiFumeTimer -= uiDiff;
        }
    }
};

GameObjectAI* GetAI_go_suppression(GameObject* go)
{
    return new go_ai_suppression(go);
}

// 22247 - Suppression Aura
struct BWLSuppressionAuraScript : SpellScript
{
    bool OnCheckTarget(Spell const* /*spell*/, Unit* target, SpellEffectIndex /*eff*/) const final
    {
        return !target->HasStealthAura();
    }
};

SpellScript* GetScript_BWLSuppressionAura(SpellEntry const*)
{
    return new BWLSuppressionAuraScript();
}



/*######
## npc_death_talon
######*/

enum
{
    SPELL_CLEAVE                = 15284,
    SPELL_WARSTOMP              = 24375,
    SPELL_FIREBLAST             = 20623,
    SPELL_BROODPOWER_BLUE       = 22285,
    SPELL_BROODPOWER_BLACK      = 22287,
    SPELL_BROODPOWER_BRONZE     = 22286,
    SPELL_BROODPOWER_RED        = 22283,
    SPELL_BROODPOWER_GREEN      = 22288,

    SPELL_FIRE_VULNERABILITY    = 22277,
    SPELL_FROST_VULNERABILITY   = 22278,
    SPELL_SHADOW_VULNERABILITY  = 22279,
    SPELL_NATURE_VULNERABILITY  = 22280,
    SPELL_ARCANE_VULNERABILITY  = 22281
};



enum
{
    SPELL_BOMB          = 22334,
    SPELL_POISON_BOTTLE = 22335
};





void AddSC_instance_blackwing_lair()
{
    Script* pNewscript;
    pNewscript = new Script;
    pNewscript->Name = "go_suppression";
    pNewscript->GOGetAI = &GetAI_go_suppression;
    pNewscript->RegisterSelf();

    pNewscript = new Script;
    pNewscript->Name = "spell_bwl_suppression_aura";
    pNewscript->GetSpellScript = &GetScript_BWLSuppressionAura;
    pNewscript->RegisterSelf();

}
