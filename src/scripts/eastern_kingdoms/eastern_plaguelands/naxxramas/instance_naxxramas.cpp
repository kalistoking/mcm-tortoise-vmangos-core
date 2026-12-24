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
SDName: Instance_Naxxramas
SD%Complete:
SDComment:
SDCategory: Naxxramas
EndScriptData */

#include "scriptPCH.h"
#include "naxxramas.h"
#include "InstanceStatistics.h"
#include "Geometry.h"

enum NaxxEvents
{
    EVENT_BIGGLESWORTH_DIED_YELL = 1,
    EVENT_THADDIUS_SCREAM,
    EVENT_WINGBOSS_DEAD,

    EVENT_KT_LK_DIALOGUE_1,
    EVENT_KT_LK_DIALOGUE_2,
    EVENT_KT_LK_DIALOGUE_3,
    EVENT_KT_LK_DIALOGUE_4,
    EVENT_KT_LK_DIALOGUE_5,
    EVENT_KT_LK_DIALOGUE_GATE_OPEN,

    EVENT_SUMMON_FROGGER_WAVE,

    EVENT_4HM_DIALOGUE_1, // Sir Zeliek yells: Invaders! Cease this foolish venture at once! Turn away while you still can!
    EVENT_4HM_DIALOGUE_2, // Lady Blaumeux yells: Come, Zeliek, do not drive them out. Not until we've had our fun!
    EVENT_4HM_DIALOGUE_3, // Highlord Mograine yells: Enough prattling. Let them come. We shall grind their bones to dust.
    EVENT_4HM_DIALOGUE_4, // Lady Blaumeux yells: I do hope they stay long enough for me to... introduce myself.
    EVENT_4HM_DIALOGUE_5, // Sir Zeliek yells: Perhaps they will come to their senses... and run away as fast as they can.
    EVENT_4HM_DIALOGUE_6, // Thane Korth'azz yells: I've heard about enough a' yer snivelin'!Shut your flytrap before I shut it for ye'!
    EVENT_4HM_DIALOGUE_7, // Highlord Mograine yells: Conserve your anger. Harness your rage. You will all have outlets for your frustrations soon enough.

    EVENT_DKWING_INTRO_2,
    EVENT_DKWING_INTRO_3,
    EVENT_DKWING_INTRO_4,

    EVENT_SPAWN_SAPPHIRON
};






static const G3D::Vector2 DK_DOOR_A(2600.15f, -3008.61f);
static const G3D::Vector2 DK_DOOR_B(2579.34f, -3029.44f);

































enum
{
    SPELL_INVISIBILITY_AND_STEALTH_DETECTION = 18950,
    SPELL_STONESKIN = 28995, // Periodic Heal and Damage Immunity
    SPELL_GARGOYLE_STONEFORM_VISUAL = 29153, // Dummy Aura
    SPELL_ACID_VOLLEY = 29325,

    BCT_STRANGE_NOISE = 10755, // %s emits a strange noise.
};

static G3D::Vector2 const plagueWingEntrancePos[2] =
{
    { 2971.66f, -3481.36f },
    { 2958.53f, -3468.17f }
};










enum OmarionMisc
{
    QUEST_OMARIONS_HANDBOOK = 9233,

    BC_TAILOR_TEXT        = 12251, // I am a master tailor, Omarion.
    BC_BLACKSMITH_TEXT    = 12269, // I am a master blacksmith, Omarion.
    BC_LEATHERWORKER_TEXT = 12257, // I am a master leatherworker, Omarion.
    BC_NO_CRAFT_TEXT      = 12279, // Omarion, I am not a craftsman. Can you still help me?
    BC_CLOSE_NO_CRAFTER   = 12281, // Thank you, Omarion. You have taken a fatal blow for the team on this day.
    BC_CLOSE_CRAFTER      = 12270, // I need to go. Evil stirs. Die well, Omarion.

    GOSSIP_MENU_INTRO   = 8507,
    GOSSIP_MENU_CRAFTER = 8508,
    GOSSIP_MENU_NOCRAFT = 8516,

    GOSSIP_OPT_NOT_CRAFTSMAN   = 1,

    GOSSIP_SELECT_TAILOR  = GOSSIP_ACTION_INFO_DEF + 1,
    GOSSIP_SELECT_BS      = GOSSIP_ACTION_INFO_DEF + 2,
    GOSSIP_SELECT_LW      = GOSSIP_ACTION_INFO_DEF + 3,
    GOSSIP_SELECT_NOCRAFT = GOSSIP_ACTION_INFO_DEF + 4,

    GOSSIP_SELECT_CRAFT_BEGIN     = GOSSIP_ACTION_INFO_DEF + 10,

    GOSSIP_SELECT_GLACIAL_GLOVES  = GOSSIP_SELECT_CRAFT_BEGIN + 1,  // tailor honored
    GOSSIP_SELECT_GLACIAL_WRISTS  = GOSSIP_SELECT_CRAFT_BEGIN + 2,  // tailor honored
    GOSSIP_SELECT_GLACIAL_CHEST   = GOSSIP_SELECT_CRAFT_BEGIN + 3,  // tailor exalted
    GOSSIP_SELECT_GLACIAL_CLOAK   = GOSSIP_SELECT_CRAFT_BEGIN + 4,  // tailor exalted

    GOSSIP_SELECT_POLAR_GLOVES    = GOSSIP_SELECT_CRAFT_BEGIN + 5,  // LW honored
    GOSSIP_SELECT_POLAR_WRISTS    = GOSSIP_SELECT_CRAFT_BEGIN + 6, // LW honored
    GOSSIP_SELECT_POLAR_CHEST     = GOSSIP_SELECT_CRAFT_BEGIN + 7, // LW exalted

    GOSSIP_SELECT_ICYSCALE_GLOVES = GOSSIP_SELECT_CRAFT_BEGIN + 8, // LW honored
    GOSSIP_SELECT_ICYSCALE_WRISTS = GOSSIP_SELECT_CRAFT_BEGIN + 9, // LW honored
    GOSSIP_SELECT_ICYSCALE_CHEST  = GOSSIP_SELECT_CRAFT_BEGIN + 10, // LW exalted

    GOSSIP_SELECT_ICEBANE_GLOVES  = GOSSIP_SELECT_CRAFT_BEGIN + 11, // BS exalted
    GOSSIP_SELECT_ICEBANE_WRISTS  = GOSSIP_SELECT_CRAFT_BEGIN + 12, // BS exalted
    GOSSIP_SELECT_ICEBANE_CHEST   = GOSSIP_SELECT_CRAFT_BEGIN + 13, // BS exalted

    GOSSIP_CLOSE = 100
};




// 29153 - Gargoyle Stoneform Visual
struct GargoyleStoneformScript : public AuraScript
{
    void OnBeforeApply(Aura* aura, bool apply) final
    {
        if (apply)
        {
            // using stand state 9 in sniff
            aura->GetTarget()->SetStandState(MAX_UNIT_STAND_STATE);
            aura->GetTarget()->SetFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_NOT_SELECTABLE);
        }
        else // on remove
        {
            aura->GetTarget()->SetStandState(UNIT_STAND_STATE_STAND);
            aura->GetTarget()->RemoveFlag(UNIT_FIELD_FLAGS, UNIT_FLAG_NOT_SELECTABLE);
        }
    }
};

AuraScript* GetScript_GargoyleStoneform(SpellEntry const*)
{
    return new GargoyleStoneformScript();
}

// 27831 - Shadow Bolt Volley (Naxx, Unrelenting Rider)
struct UnrelentingRiderShadowBoltVolleyScript : SpellScript
{
    bool OnCheckTarget(Spell const* /*spell*/, Unit* target, SpellEffectIndex /*eff*/) const final
    {
        // Shadow Bolt volley which should only target players with the Shadow Mark debuff
        if (!target->HasAura(27825)) // Shadow Mark
            return false;
        return true;
    }
};

SpellScript* GetScript_UnrelentingRiderShadowBoltVolley(SpellEntry const*)
{
    return new UnrelentingRiderShadowBoltVolleyScript();
}

void AddSC_instance_naxxramas()
{
    Script* pNewScript;


    pNewScript = new Script;
    pNewScript->Name = "spell_gargoyle_stoneform";
    pNewScript->GetAuraScript = &GetScript_GargoyleStoneform;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_unrelenting_rider_shadow_bolt_volley";
    pNewScript->GetSpellScript = &GetScript_UnrelentingRiderShadowBoltVolley;
    pNewScript->RegisterSelf();
}

Creature* instance_naxxramas::GetClosestAnchorForGoth(Creature* pSource, bool bRightSide)
{
    std::list<Creature* > lList;

    for (const auto& itr : m_mGothTriggerMap)
    {
        if (!itr.second.bIsAnchorHigh)
            continue;

        if (itr.second.bIsRightSide != bRightSide)
            continue;

        if (Creature* pCreature = instance->GetCreature(itr.first))
            lList.push_back(pCreature);
    }

    if (!lList.empty())
    {
        lList.sort(ObjectDistanceOrder(pSource));
        return lList.front();
    }

    return nullptr;
}

void instance_naxxramas::GetGothSummonPointCreatures(std::list<Creature*> &lList, bool bRightSide)
{
    for (const auto& itr : m_mGothTriggerMap)
    {
        if (itr.second.bIsAnchorHigh)
            continue;

        if (itr.second.bIsRightSide != bRightSide)
            continue;

        if (Creature* pCreature = instance->GetCreature(itr.first))
            lList.push_back(pCreature);
    }
}

bool instance_naxxramas::IsInRightSideGothArea(Unit const* pUnit)
{
    if (GameObject* pCombatGate = GetSingleGameObjectFromStorage(GO_MILI_GOTH_COMBAT_GATE))
        return (pCombatGate->GetPositionY() >= pUnit->GetPositionY());

    sLog.Out(LOG_SCRIPTS, LOG_LVL_ERROR, "left/right side check, Gothik combat area failed.");
    return true;
}

void instance_naxxramas::ToggleKelThuzadWindows(bool setOpen)
{
    for (int i = GO_KT_WINDOW_1; i <= GO_KT_WINDOW_4; i++)
    {
        if (GameObject* pGo = GetSingleGameObjectFromStorage(i))
            pGo->SetGoState(setOpen ? GO_STATE_ACTIVE : GO_STATE_READY);
    }
}
