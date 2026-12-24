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

// Rewritten completely by Gemt

#include "scriptPCH.h"
#include "naxxramas.h"
#include "Duration.h"

#include <algorithm>

// https://pastebin.com/AXPeUXub
// pastbin link above has various noted timers and sources. Not much useful, but it's some of my notes
// from when researching the encounter.

// Regarding summoning add spells, there are a few spells which summon both two types of mobs,
// or multiple of the same mob in different locations with the same spell. However
// our core does not support multiple spell target coordinates due to limitations with the DB, so
// we have to use the spells which summon a single creature.

enum eSpell
{
    SPELL_TP_CENTER           = 29231,
    SPELL_TP_BALC             = 29216,
    SPELL_CRIPPLE             = 29212, // used on players where noth blinked FROM
    SPELL_CURSE_PLAGUEBRINGER = 29213,
    SPELL_IMMUNE_ALL          = 29230, // used on TP to balc

    SPELL_BLINK_1 = 29208,
    SPELL_BLINK_2 = 29209,
    SPELL_BLINK_3 = 29210,
    SPELL_BLINK_4 = 29211,

    SPELL_SUM_WARR_SW = 29247,
    SPELL_SUM_WARR_NW = 29248,
    SPELL_SUM_WARR_NE = 29249,

    SPELL_SUM_CHAMP_SW1 = 29217,
    SPELL_SUM_CHAMP_SW2 = 29224,
    SPELL_SUM_CHAMP_SW3 = 29225,
    SPELL_SUM_CHAMP_SW4 = 29227,

    SPELL_SUM_CHAMP_W   = 29238,

    SPELL_SUM_CHAMP_NW1 = 29255,
    SPELL_SUM_CHAMP_NW2 = 29267,
    SPELL_SUM_CHAMP_NW3 = 29257,

    SPELL_SUM_CHAMP_NE1 = 29258,
    SPELL_SUM_CHAMP_NE2 = 29262,

    SPELL_SUM_GUARD_NE = 29226,
    SPELL_SUM_GUARD_NW = 29239,
    SPELL_SUM_GUARD_SW1 = 29256,
    SPELL_SUM_GUARD_SW2 = 29268
};

static uint32 const ChampionSpells[10] =
{
    //g1
    SPELL_SUM_CHAMP_SW1,
    SPELL_SUM_CHAMP_SW2,
    SPELL_SUM_CHAMP_SW3,
    SPELL_SUM_CHAMP_SW4,
    //g2
    SPELL_SUM_CHAMP_W,
    SPELL_SUM_CHAMP_NW1,
    SPELL_SUM_CHAMP_NW2,
    SPELL_SUM_CHAMP_NW3,
    //g3
    SPELL_SUM_CHAMP_NE1,
    SPELL_SUM_CHAMP_NE2
};

static uint8 const g1_start = 0, g1_size = 4;
static uint8 const g2_start = 4, g2_size = 4;
static uint8 const g3_start = 8, g3_size = 2;

enum eScriptText
{
    SAY_AGGRO1                          = 13061,
    SAY_AGGRO2                          = 13062,
    SAY_AGGRO3                          = 13063,
    SAY_SUMMON                          = 13067,

    SAY_SLAY1                           = 13065,
    SAY_SLAY2                           = 13066,
    SAY_DEATH                           = 13064
};

enum eNPCs
{
    NPC_PLAGUED_GUARDIAN  = 16981,
    NPC_PLAGUED_CONSTRUCT = 16982, // unknown if this was ever used
    NPC_PLAGUED_CHAMPION  = 16983,
    NPC_PLAGUED_WARRIOR   = 16984
};

enum eEvents
{
    EVENT_BLINK = 1,
    EVENT_CURSE,
    EVENT_TP_BALC,
    EVENT_TP_GROUND,
    EVENT_RMV_INVULN,
    EVENT_BALC_ADDS,
    EVENT_WARRIORS
};



// 29213 - Curse of the Plaguebringer (Naxxramas, Noth the Plaguebringer)
struct NothCurseOfThePlaguebringerScript : SpellScript
{
    void OnSetTargetMap(Spell* /*spell*/, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& /*unMaxTargets*/, bool& selectClosestTargets) const final
    {
        selectClosestTargets = true;
    }
};

SpellScript* GetScript_NothCurseOfThePlaguebringer(SpellEntry const*)
{
    return new NothCurseOfThePlaguebringerScript();
}

void AddSC_boss_noth()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_noth_curse_of_the_plaguebringer";
    pNewScript->GetSpellScript = &GetScript_NothCurseOfThePlaguebringer;
    pNewScript->RegisterSelf();
}
