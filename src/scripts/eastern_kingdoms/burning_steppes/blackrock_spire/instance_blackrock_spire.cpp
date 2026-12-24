/* Copyright (C) 2006 - 2010 ScriptDev2 <https://scriptdev2.svn.sourceforge.net/>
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
SDName: instance_blackrock_spire
SD%Complete: 50
SDComment: To really get this instance working, many encounters will need more love - and also the DB content is surely not yet perfect.
SDCategory: Blackrock Spire
EndScriptData */

#include "scriptPCH.h"
#include "blackrock_spire.h"
#include "WaypointManager.h"
#include "CreatureGroups.h"

//#define DEBUG_ON

enum
{
    AREATRIGGER_ENTER_UBRS      = 2046,
    AREATRIGGER_STADIUM         = 2026,

    // Arena event dialogue intro and outro - handled by instance
    SAY_NEFARIUS_INTRO_1        = 5635,
    SAY_NEFARIUS_INTRO_2        = 5640,
    SAY_NEFARIUS_LOSE1          = 5709,
    SAY_REND_ATTACK             = 5722,
    SAY_NEFARIUS_WARCHIEF       = 5720,
    SAY_NEFARIUS_PACING         = 5721,
    SAY_NEFARIUS_VICTORY        = 5824,

    // Arena event random taunt - handled on creature death
    SAY_NEFARIUS_TAUNT1         = 5665,
    SAY_NEFARIUS_TAUNT2         = 5671,
    SAY_NEFARIUS_TAUNT3         = 5666,
    SAY_NEFARIUS_TAUNT4         = 5667,
    SAY_NEFARIUS_TAUNT5         = 5668,
    SAY_NEFARIUS_TAUNT6         = 5669,
    SAY_NEFARIUS_TAUNT7         = 5664,
    SAY_NEFARIUS_TAUNT8         = 5719,
    SAY_REND_TAUNT1             = 5672,
    SAY_REND_TAUNT2             = 5678,
    SAY_REND_TAUNT3             = 5673,
    SAY_REND_TAUNT4             = 5674,

    WAYPOINT_ID_STADIUM         = 10442,
};

/* Areatrigger
1470 Instance Entry
1628 LBRS, between Spiders and Ogres
1946 LBRS, ubrs pre-quest giver (1)
1986 LBRS, ubrs pre-quest giver (2)
1987 LBRS, ubrs pre-quest giver (3)
2026 UBRS, stadium event trigger
2046 UBRS, way to upper
2066 UBRS, The Beast - Exit (to the dark chamber)
2067 UBRS, The Beast - Entry
2068 LBRS, fall out of map
3726 UBRS, entrance to BWL
*/

static uint32 const aStadiumSpectators[12] =
{
    NPC_BLACKHAND_VETERAN, NPC_BLACKHAND_VETERAN, NPC_BLACKHAND_VETERAN, NPC_BLACKHAND_ELITE, NPC_BLACKHAND_VETERAN, NPC_BLACKHAND_VETERAN,
    NPC_BLACKHAND_VETERAN, NPC_BLACKHAND_VETERAN, NPC_BLACKHAND_VETERAN, NPC_BLACKHAND_ELITE, NPC_BLACKHAND_VETERAN, NPC_BLACKHAND_VETERAN
};

static Position const aSpectatorsSpawnLocs[12] =
{
    { 163.3209f, -340.9818f, 111.0216f, 4.818223f },
    { 164.2471f, -339.0313f, 111.0368f, 1.413717f },
    { 161.124f, -339.5178f, 111.0381f, 3.001966f },
    { 162.5045f, -337.8101f, 111.0367f, 4.13643f },
    { 160.9896f, -337.7715f, 111.0368f, 1.117011f },
    { 161.8347f, -335.7923f, 111.0352f, 2.286381f },
    { 113.9726f, -366.0805f, 116.9195f, 6.252025f },
    { 112.7245f, -368.9635f, 116.9307f, 4.677482f },
    { 110.5757f, -368.2123f, 116.9278f, 4.310963f },
    { 109.3343f, -366.4785f, 116.9261f, 2.740167f },
    { 110.1331f, -363.9824f, 116.9272f, 0.5235988f },
    { 111.9971f, -363.0948f, 116.929f, 5.951573f },
};

static Position const aSpectatorsTargetLocs[12] =
{
    { 160.619f, -395.826f, 121.9752f, -1.502597f },
    { 162.1428f, -395.1175f, 121.9751f, -1.67753f },
    { 158.6822f, -395.7097f, 121.9753f, -1.787977f },
    { 164.384f, -395.3787f, 121.9751f, -1.502597f },
    { 156.9669f, -395.2188f, 121.9752f, -1.678662f },
    { 166.2515f, -395.0366f, 121.975f, -1.791467f },
    { 143.814f, -396.7092f, 121.9753f, -1.40136f },
    { 145.3893f, -396.1959f, 121.9752f, -1.419479f },
    { 142.1598f, -396.0284f, 121.9752f, -1.661444f },
    { 147.7274f, -396.3042f, 121.9753f, -1.40136f },
    { 139.9446f, -396.7277f, 121.9753f, -1.428414f },
    { 149.3754f, -395.7497f, 121.9753f, -1.714769f },
};

static Position const aStadiumLocs[7] =
{
    {210.00f, -420.30f, 110.94f, 3.14f},                    // dragons summon location
    {211.762f,-397.58f, 111.18f, 4.74f},                    // Gyth summon location
    {163.62f, -420.33f, 110.47f, 0.0f},                     // center of the stadium location (for movement)
    {164.63f, -444.04f, 121.97f, 3.22f},                    // Lord Nefarius summon position
    {161.01f, -443.73f, 121.97f, 6.26f},                    // Rend summon position
    {164.64f, -443.30f, 121.97f, 1.61f},                    // Nefarius move position
    {165.74f, -466.46f, 116.80f, 0.0f},                     // Rend move position
};

// Stadium event description
static uint32 const aStadiumEventNpcs[MAX_STADIUM_WAVES][MAX_STADIUM_MOBS_PER_WAVE] =
{
    {NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_DRAGON, 0},
    {NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_DRAGON, 0},
    {NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_DRAGON, NPC_BLACKHAND_HANDLER, 0},
    {NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_DRAGON, NPC_BLACKHAND_HANDLER, 0},
    {NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_DRAGON, NPC_BLACKHAND_HANDLER},
    {NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_DRAGON, NPC_CHROMATIC_DRAGON, NPC_BLACKHAND_HANDLER},
    {NPC_CHROMATIC_WHELP, NPC_CHROMATIC_WHELP, NPC_CHROMATIC_DRAGON, NPC_CHROMATIC_DRAGON, NPC_BLACKHAND_HANDLER},
};

static const SIDialogueEntry aStadiumDialogue[] =
{
    {NPC_LORD_VICTOR_NEFARIUS,  0,                          1000},
    {SAY_NEFARIUS_INTRO_1,      NPC_LORD_VICTOR_NEFARIUS,   7000},
    {SAY_NEFARIUS_INTRO_2,      NPC_LORD_VICTOR_NEFARIUS,   5000},
    {NPC_BLACKHAND_HANDLER,     0,                          0},
    {SAY_NEFARIUS_LOSE1,        NPC_LORD_VICTOR_NEFARIUS,   3000},
    {SAY_REND_ATTACK,           NPC_REND_BLACKHAND,         2000},
    {SAY_NEFARIUS_WARCHIEF,     NPC_LORD_VICTOR_NEFARIUS,   3000},
    {SAY_NEFARIUS_PACING,       NPC_LORD_VICTOR_NEFARIUS,   0},
    {SAY_NEFARIUS_VICTORY,      NPC_LORD_VICTOR_NEFARIUS,   5000},
    {NPC_REND_BLACKHAND,        0,                          0},
    {0, 0, 0},
};












enum
{
    SAY_ROOKERY_EVENT_START = 5538
};












// 15748 - Freeze Rookery Egg
// 16028 - Freeze Rookery Egg - Prototype
struct UBRSFreezeRookeryEggScript : SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetGOTarget())
        {
            if (spell->GetGOTarget()->getLootState() == GO_READY)
                spell->GetGOTarget()->UseDoorOrButton(0, true);
            return false;
        }
        return true;
    }
};

SpellScript* GetScript_UBRSFreezeRookeryEgg(SpellEntry const*)
{
    return new UBRSFreezeRookeryEggScript();
}

void AddSC_instance_blackrock_spire()
{
    Script* pNewScript;
    pNewScript = new Script;
    pNewScript->Name = "spell_ubrs_freeze_rookery_egg";
    pNewScript->GetSpellScript = &GetScript_UBRSFreezeRookeryEgg;
    pNewScript->RegisterSelf();
}
