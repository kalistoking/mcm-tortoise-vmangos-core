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

/*
Full rewrite by Gemt

Current semi-unknowns:
The aoe manaburn; not seen it used in videos, despite all original vanilla guides mentioning it.
Probably because its pretty much a wipe if ranged/healers are hit by it.
While Decrepit fever is very aggressive on its cooldown after a dance phase, the mana burn does not seem to be,
so we should give "plenty" of time for casters to get to the platform, and tank to move the boss away.

Chain pull radius for adds in encounter gauntlet is a bit of a guesswork with some hacks to override
the default, static, callForHelp radius.

*/

#include "scriptPCH.h"
#include "naxxramas.h"

enum HeiganData
{
    PHASE_GROUND            = 1,
    PHASE_PLATFORM          = 2,

    SAY_AGGRO1              = 13041,
    SAY_AGGRO2              = 13042,
    SAY_AGGRO3              = 13043,
    SAY_SLAY                = 13045,

    SAY_TAUNT1              = 13046,
    SAY_TAUNT2              = 13047,
    SAY_TAUNT3              = 13048,
    SAY_TAUNT4              = 13050,
    SAY_CHANNELING          = 13049,
    SAY_DEATH               = -1533118, // need find correct bct id!

    EMOTE_TELEPORT          = -1533136, // need find correct bct id!
    EMOTE_RETURN            = -1533137, // need find correct bct id!

    SPELL_ERUPTION          = 29371,
    SPELL_PLAGUE_WAVE       = 30243,

    //Spells by boss
    SPELL_DECREPIT_FEVER    = 29998,
    SPELL_PLAGUE_CLOUD      = 29350,
    SPELL_TELEPORT_SELF     = 30211,
    SPELL_MANABURN          = 29310,

    NPC_PLAGUE_WAVE         = 17293
};

enum Events
{
    EVENT_FEVER = 1,
    EVENT_ERUPT,
    EVENT_DANCE,
    EVENT_DANCE_END,
    EVENT_TAUNT,
    EVENT_DOOR_CLOSE,
    EVENT_MANABURN,
    EVENT_PORT_PLAYER
};

enum Phases
{
    PHASE_FIGHT = 1,
    PHASE_DANCE
};

//static uint32 const firstEruptionDBGUID = 533048;
static uint8 const numSections = 4;
/*static uint8 const numEruptions[numSections] = { // count of sequential GO DBGUIDs in the respective section of the room
    15,
    25,
    23,
    13
};*/

// in tunnel
static constexpr float safespotFissures[3][3] =
{
    {2747.0f, -3754.0f, 274.0f},
    {2805.8f, -3695.88f, 273.61f},
    {2812.95f, -3703.52f, 273.61f},
};

static constexpr float sect1SafeSpot[3][3] =
{
    { 2799.5f, -3691.0f, 273.62f },
    { 2810.67f, -3706.06f, 275.0f },
    { 2803.51f, -3697.42f, 274.1f }
};

static constexpr float sect2SafeSpot[3] = { 2790.51f, -3690.45f, 273.622f };
static constexpr float sect3SafeSpot[3] = { 2778.40f, -3702.645f, 273.621f };
static constexpr float sect4SafeSpot[3][3] =
{
    { 2777.2f, -3712.41f, 273.63f },
    { 2783.06f, -3717.7f, 273.63f },
    { 2791.62f, -3726.04f, 273.63f },
};



// 29310 - Mana Burn (Heigan, naxxramas)
struct HeiganManaBurnScript : SpellScript
{
    void OnSetTargetMap(Spell* /*spell*/, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& radius, uint32& /*unMaxTargets*/, bool& /*selectClosestTargets*/) const final
    {
        // Without a bigger raidus its possible to tank heigan in one corner of the platform, and have ranged stay in the other corner
        radius = 28.0f;
    }
};

SpellScript* GetScript_HeiganManaBurn(SpellEntry const*)
{
    return new HeiganManaBurnScript();
}

void AddSC_boss_heigan()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_heigan_mana_burn";
    pNewScript->GetSpellScript = &GetScript_HeiganManaBurn;
    pNewScript->RegisterSelf();
}
