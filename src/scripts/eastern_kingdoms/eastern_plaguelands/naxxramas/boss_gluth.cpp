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
SDName: Boss_Gluth
SD%Complete:
SDComment:
SDCategory: Naxxramas
EndScriptData */

#include "scriptPCH.h"
#include "naxxramas.h"

static float const aZombieSummonLoc[3][3] =
{
    { 3267.9f, -3172.1f, 297.42f },
    { 3253.2f, -3132.3f, 297.42f },
    { 3308.3f, -3185.8f, 297.42f },
};

enum GluthData
{
    EMOTE_FRENZY            = 1191,

    SPELL_DOUBLE_ATTACK     = 19818, // Added on reset in cmangos, not sure why

    SPELL_MORTALWOUND       = 25646,
    SPELL_DECIMATE          = 28374,
    SPELL_DECIMATE_OTHER    = 28375,
    SPELL_FRENZY            = 28371,
    SPELL_BERSERK           = 26662,
    SPELL_TERRIFYING_ROAR   = 29685,

    //SPELL_ZOMBIE_CHOW_SEARCH = 28235, // triggers 28236 every 3 sec, manually implemented instead
    //SPELL_CALL_ALL_ZOMBIE    = 29681, // triggers 29682 every 3 sec, manually implemented instead

    NPC_ZOMBIE_CHOW         = 16360,
    SPELL_INFECTED_WOUND    = 29307
};

enum eGLuthEvents
{
    EVENT_MORTAL_WOUND = 1,
    EVENT_DECIMATE,
    EVENT_FRENZY,
    EVENT_SUMMON,
    EVENT_BERSERK,
    EVENT_TERRIFYING_ROAR,
    EVENT_ZOMBIE_SEARCH,
    EVENT_EVADE_CHECK
};

static constexpr uint32 MORTAL_WOUND_CD  = 10000;   // verified by: https://www.youtube.com/watch?v=RAPiZgo-pNA
static constexpr uint32 DECIMATE_CD      = 105000;  // todo: Might be +- 5 seconds
static constexpr uint32 FRENZY_CD        = 10000;   // verified by: https://www.youtube.com/watch?v=RAPiZgo-pNA
static constexpr uint32 SUMMON_CD        = 6000;    // verified by dbc spell 28216
static constexpr uint32 BERSERK_CD       = 330000;  // todo: verify (15 sec after third decimate)
static constexpr uint32 FEAR_CD          = 20000;   // verified by: https://www.youtube.com/watch?v=RAPiZgo-pNA
static constexpr uint32 ZOMBIE_SEARCH_CD = 3000;    // dbc confirms this one





// 28375 - Decimate (Gluth)
struct GluthDecimateScript : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetUnitTarget())
        {
            // damage should put target at maximum 5% hp, but not reduce it below that
            spell->damage = std::max(0, int32(spell->GetUnitTarget()->GetHealth() - uint32(spell->GetUnitTarget()->GetMaxHealth() * 0.05f)));
        }
        return true;
    }
};

SpellScript* GetScript_GluthDecimate(SpellEntry const*)
{
    return new GluthDecimateScript();
}

void AddSC_boss_gluth()
{
    Script* NewScript;
    NewScript = new Script;
    NewScript->Name = "spell_gluth_decimate";
    NewScript->GetSpellScript = &GetScript_GluthDecimate;
    NewScript->RegisterSelf();
}
