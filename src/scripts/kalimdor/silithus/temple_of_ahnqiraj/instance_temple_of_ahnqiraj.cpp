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
SDName: Instance_Temple_of_Ahnqiraj
SD%Complete: 80
SDComment:
SDCategory: Temple of Ahn'Qiraj
EndScriptData */

#include "scriptPCH.h"
#include "temple_of_ahnqiraj.h"

static constexpr uint32 CTHUN_WHISPER_MUTE_DURATION = 60000 * 10;
static constexpr uint32 CTHUN_FIRST_WHISPER         = 90000;
static constexpr uint32 CTHUN_WHISPER_FREQ_MIN      = 30000;
static constexpr uint32 CTHUN_WHISPER_FREQ_MAX      = 60000;

enum eTwinsDeathTexts {
    SAY_VEKLOR_DEATH    = 11452, //my brother...nO!
    SAY_VEKNILASH_DEATH = 11454 // Vek'loor, i feel your pain! 
};
static const SIDialogueEntry twinsDeathDialogue[] =
{
    { SAY_VEKNILASH_DEATH,  NPC_VEKNILASH, 3000 }, //todo: 3000 is just a guess
    { SAY_VEKLOR_DEATH,     NPC_VEKLOR,    0 }, 
    { 0, 0, 0 }
};

enum eTwinsDialogueEntries
{
    EMOTE_EYE_INTRO         = 11700,
    EVENT_EYE_TURN_AROUND   = 1,
    EVENT_EMPERORS_RISE     = 2,
    SAY_EMPERORS_INTRO_1    = 11702, // Only flesh and bone. .. 
    SAY_EMPERORS_INTRO_2    = 11706, // Where are your manners...
    SAY_EMPERORS_INTRO_3    = 11707, // There will be pain...
    SAY_EMPERORS_INTRO_4    = 11708, // Oh so much pain...
    SAY_EMPERORS_INTRO_5    = 11709, // Come, little ones...
    SAY_EMPERORS_INTRO_6    = 11710, // The feast of souls...
};

// Sources:
// https://www.youtube.com/watch?v=anDqSl-_y9Y
// https://www.youtube.com/watch?v=drIsWEJkkHs
// Before start:  The eye should be turned away from the trigger, and emperors should be kneeling. 
//           +0:  Trigger reached - emote happens
//           +2:  The eye turns around and the emperors rise up to standing state.
//           +7:  The eye despawns and emperors begins the dialogue
static const SIDialogueEntry aIntroDialogue[] =
{
    { EMOTE_EYE_INTRO,       NPC_MASTERS_EYE, 2000 }, // Trigger reached, emote happens. last 2 seconds
    { EVENT_EYE_TURN_AROUND, NPC_MASTERS_EYE, 1000 }, // Eye turns around, 
    { EVENT_EMPERORS_RISE,   NPC_MASTERS_EYE, 5000 }, // emperors rise up one second later
    { SAY_EMPERORS_INTRO_1,  NPC_VEKLOR,      7000 }, // Eye despawns, first line of dialogue 5 seconds later
    { SAY_EMPERORS_INTRO_2,  NPC_VEKNILASH,   8000 },
    { SAY_EMPERORS_INTRO_3,  NPC_VEKLOR,      3000 },
    { SAY_EMPERORS_INTRO_4,  NPC_VEKNILASH,   3000 },
    { SAY_EMPERORS_INTRO_5,  NPC_VEKLOR,      3000 },
    { SAY_EMPERORS_INTRO_6,  NPC_VEKNILASH,   0 },
    { 0, 0, 0 }
};































// 26457 - Drain Mana (Obsidian Eradicator)
// 26559 - Drain Mana (Obsidian Nullifier)
struct AQ40DrainManaScript : SpellScript
{
    void OnSetTargetMap(Spell* spell, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const final
    {
        unMaxTargets = 12;
    }

    bool OnCheckTarget(Spell const* /*spell*/, Unit* target, SpellEffectIndex /*eff*/) const final
    {
        // Avoid targeting players with no mana
        if (target->GetPowerType() != POWER_MANA || target->GetPowerPercent(POWER_MANA) < 1.0f)
            return false;
        return true;
    }
};

SpellScript* GetScript_AQ40DrainMana(SpellEntry const*)
{
    return new AQ40DrainManaScript();
}

void AddSC_instance_temple_of_ahnqiraj()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_aq40_drain_mana";
    pNewScript->GetSpellScript = &GetScript_AQ40DrainMana;
    pNewScript->RegisterSelf();
}
