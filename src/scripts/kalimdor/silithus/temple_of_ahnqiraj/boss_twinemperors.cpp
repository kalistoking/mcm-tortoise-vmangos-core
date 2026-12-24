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
SDName: Boss_Twinemperors
SD%Complete:
SDComment: uncertain which dialogue should be used on enrage
SDCategory: Temple of Ahn'Qiraj
Rewrtten by Gemt
EndScriptData */

#include "scriptPCH.h"
#include "temple_of_ahnqiraj.h"




enum eSpells
{
    SPELL_BERSERK               = 26662,

    SPELL_TWIN_TELEPORT_SCRIPT  = 799,   // should have a script effect, dosent seem to have one.
    SPELL_TWIN_TELEPORT_MSG     = 800,   // CTRA watches for this spell to start its teleport timer
    SPELL_TWIN_TELEPORT_VISUAL  = 26638,

    SPELL_HEAL_BROTHER          = 7393,


    // Vek'nilash
    SPELL_UPPERCUT              = 26007,
    SPELL_UNBALANCING_STRIKE    = 26613,
    SPELL_MUTATE_BUG            = 802,
    SPELL_DOUBLE_ATTACK         = 18943, // 50% chance. Based on sniff provided by Tobschinski (https://github.com/LightsHope/server/pull/1208#issuecomment-356985526)

    // Vek'lor
    SPELL_SHADOWBOLT            = 26006,
    SPELL_BLIZZARD              = 26607,
    SPELL_ARCANEBURST           = 568,
    SPELL_EXPLODEBUG            = 804,

    BUG_TYPE_1                  = 15316,
    BUG_TYPE_2                  = 15317,

    SPELL_PIERCE_ARMOR          = 6016,
    SPELL_ACID_SPIT             = 26050,

    // bugs, seems to be defined in db?
    // Virulet Posion
    // Explode Bug
    // Mute Bugs
};

// NO SNIFFED BROADCAST_TEXT DATA EXISTS FOR MOST OF THESE!!
enum eScriptTexts
{
    SAY_VEKLOR_AGGRO_1   = -1531019, // its too late to turn away
    SAY_VEKLOR_AGGRO_2   = 11453,    // you will not escape death
    SAY_VEKLOR_KILL_1    = -1531020, // prepare to embrace oblivion
    SAY_VEKLOR_KILL_2    = -1531021, // like a fly in a web
    SAY_VEKLOR_KILL_3    = -1531022, // your brash arrogance
    SAY_VEKLOR_SPECIAL   = -1531025, // to decorate our halls (wipe)

    SAY_VEKNILASH_AGGRO_1 = -1531026, // ah, lambs to the slaughter
    SAY_VEKNILASH_AGGRO_2 = -1531027, // let none survive
    SAY_VEKNILASH_AGGRO_3 = -1531028, // join me brother, there is blood to be shed
    SAY_VEKNILASH_AGGRO_4 = -1531029, // look brother, fresh bloood
    SAY_VEKNILASH_SLAY    = 11455,    // your fate is sealed
    SAY_VEKNILASH_SPECIAL = -1531032, // Shall be your undoing (wipe)

    //death is handled by instance_temple_of_ahnqiraj.cpp
    //NOTE: according to wowwiki, the *_SLAY emotes are used during enrage,
    //      while "Oblivion will engulf you", "Like a fly in a web" and "your brash arrogance"
    //      is used on killing player. Not been able to confirm this.
};

// Shared constants
static constexpr uint32 PULL_RANGE                  = 50;
static constexpr uint32 ENRAGE_TIMER                = 60 * 60000;

static constexpr uint32 JUST_TELEPORTED_FREEZE      = 2000;     // Emperor is "frozen", aka not doing anything, for this long after TP
static constexpr uint32 AFTER_TELEPORT_THREAT       = 3000;     // Threat added to nearest player after TP. TODO: correct amount?

static constexpr uint32 TELEPORTTIME_MIN_CD         = 30000;    // Shortest possible cooldown on teleport
static constexpr uint32 TELEPORTTIME_MAX_CD         = 40000;    // Longest possible cooldown on teleport

static constexpr uint32 TRY_HEAL_FREQUENCY          = 0;        // How ofthen will the emperors TRY to heal eachother, 0 for every update
static constexpr uint32 SUCCESS_HEAL_FREQUENCY      = 1500;     // How ofthen will the emperors actually heal, when in range of each other
//static constexpr float  HEAL_BROTHER_AMOUNT         = 30000.0f; // How much do they heal when in heal-range
static constexpr float  HEAL_BROTHER_RANGE          = 60.0f;

static constexpr uint32 RESPAWN_BUG_FREQUENCY       = 10000;    // How often do we try to respawn a dead bug
//static constexpr float  RESPAWN_BUG_DISTANCE        = 50.0f;    // How far away do we look for dead bugs for respawning
static constexpr float  BUG_SPELL_MAX_DIST          = 20.0f;    // Max distance a bug can be for the twin to choose it

// Vek'nilash constants
static constexpr uint32 UPPERCUT_MIN_CD             = 14000;
static constexpr uint32 UPPERCUT_MAX_CD             = 29000;
static constexpr uint32 UNBALANCING_STRIKE_MIN_CD   = 8000;
static constexpr uint32 UNBALANCING_STRIKE_MAX_CD   = 18000;
static constexpr uint32 MUTATE_BUG_MIN_CD           = 10000;
static constexpr uint32 MUTATE_BUG_MAX_CD           = 15000;

// Vek'lor constants
static constexpr float  ARCANE_BURST_RANGE          = 10.0f;    // How close must a player be if VL should cast AB
static constexpr uint32 ARCANE_BURST_MIN_CD         = 5000;
static constexpr uint32 ARCANE_BURST_MAX_CD         = 10000;
static constexpr uint32 BLIZZARD_MIN_CD             = 15000;    // todo: no source on blizzard cooldown. Duration is 10s
static constexpr uint32 BLIZZARD_MAX_CD             = 20000;
static constexpr uint32 VEKLOR_DIST                 = 20;       // Vek'lor chase to this distance
static constexpr uint32 SHADOWBOLT_RANGED_MIN_CD    = 1800;
static constexpr uint32 SHADOWBOLT_RANGED_MAX_CD    = 2500;
static constexpr uint32 SHADOWBOLT_MELEE_MIN_CD     = 2000;
static constexpr uint32 SHADOWBOLT_MELEE_MAX_CD     = 10000;
static constexpr uint32 VEKLOR_PULL_YELL_DELAY      = 3000;     // Vek'lors pull yell happens after Vek'nilash
static constexpr uint32 EXPLODE_BUG_MIN_CD          = 7000;
static constexpr uint32 EXPLODE_BUG_MAX_CD          = 10000;









// 802 -  Mutate Bug (AQ40, Emperor Vek'nilash)
struct EmperorMutateBugScript : SpellScript
{
    void OnSetTargetMap(Spell* spell, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const final
    {
        unMaxTargets = 1;
    }
};

SpellScript* GetScript_EmperorMutateBug(SpellEntry const*)
{
    return new EmperorMutateBugScript();
}

// 804 -  Explode Bug (AQ40, Emperor Vek'lor)
struct EmperorExplodeBugScript : SpellScript
{
    void OnSetTargetMap(Spell* spell, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const final
    {
        unMaxTargets = 1;
    }
};

SpellScript* GetScript_EmperorExplodeBug(SpellEntry const*)
{
    return new EmperorExplodeBugScript();
}

void AddSC_boss_twinemperors()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "spell_emperor_mutate_bug";
    newscript->GetSpellScript = &GetScript_EmperorMutateBug;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "spell_emperor_explode_bug";
    newscript->GetSpellScript = &GetScript_EmperorExplodeBug;
    newscript->RegisterSelf();
}
