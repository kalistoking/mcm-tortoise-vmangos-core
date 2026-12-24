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
SDName: Ungoro_Crater
SD%Complete: 100
SDComment: Quest support: 4245, 4491
SDCategory: Un'Goro Crater
EndScriptData */

/* ContentData
npc_ringo
EndContentData */

#include "scriptPCH.h"

/*######
## npc_ame01
######*/

enum
{
    SAY_AME_START           = 5062,
    SAY_AME_PROGRESS        = 5063,
    SAY_AME_END             = 5156,
    SAY_AME_AGGRO1          = 5158,
    SAY_AME_AGGRO2          = 5159,
    SAY_AME_AGGRO3          = 5157,

    QUEST_CHASING_AME       = 4245
};




/*####
# npc_ringo
####*/

enum
{
    SAY_RIN_START_1             = 5391,
    SAY_RIN_START_2             = 5392,

    SAY_FAINT_1                 = 5396,
    SAY_FAINT_2                 = 5397,
    SAY_FAINT_3                 = 5394,
    SAY_FAINT_4                 = 5395,

    SAY_WAKE_1                  = 5400,
    SAY_WAKE_2                  = 5399,
    SAY_WAKE_3                  = 5398,
    SAY_WAKE_4                  = 5401,

    SAY_RIN_END_1               = 5402,
    SAY_SPR_END_2               = 5405,
    SAY_RIN_END_3               = 5403,
    EMOTE_RIN_END_4             = 5393,
    SAY_RIN_END_6               = 5404,
    SAY_SPR_END_7               = 5406,

    SPELL_REVIVE_RINGO          = 15591,
    QUEST_A_LITTLE_HELP         = 4491,
    NPC_SPRAGGLE                = 9997
};




/*######
## at_scent_larkorwi
######*/

enum
{
    QUEST_SCENT_OF_LARKORWI     = 4291,
    NPC_LARKORWI_MATE           = 9683
};


enum
{
    SPELL_MERGING_OOZES = 16032,
    NPC_PRIMAL_OOZE = 6557
};



enum
{
    SPELL_FOOLS_PLIGHT              = 23504,
    SPELL_CHAIN_LIGHTNING           = 23206,
    SPELL_TEMPTRESS_KISS            = 23205,
    SPELL_SILENCE                   = 23207,
    
    EMOTE_SILENCE                   = 9762,

    NPC_SIMONE_THE_INCONSPICUOUS    = 14527,
    NPC_SIMONE_THE_SEDUCTRESS       = 14533,
    NPC_PRECIOUS                    = 14528,
    NPC_PRECIOUS_THE_DEVOURER       = 14538,
    NPC_THE_CLEANER                 = 14503,

    QUEST_STAVE_OF_THE_ANCIENTS     = 7636
};

#define GOSSIP_ITEM                 "Show me your real face, demon."

/*######
## npc_precious_the_devourer 14538
######*/



/*######
## npc_simone_seductress 14533
######*/



/*######
## npc_simone_the_inconspicuous 14527
######*/





// 23206 - Chain Lightning (Simone the Seductress)
struct SimoneSeductressChainLightningScript : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetUnitTarget())
        {
            // reduce damage by 75% if target has Aspect of the Wild (Rank 2)
            if (spell->GetUnitTarget()->HasAura(20190))
                spell->damage *= 0.25;
        }
        return true;
    }
};

SpellScript* GetScript_SimoneSeductressChainLightning(SpellEntry const*)
{
    return new SimoneSeductressChainLightningScript();
}

void AddSC_ungoro_crater()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "spell_simone_seductress_chain_lightning";
    newscript->GetSpellScript = &GetScript_SimoneSeductressChainLightning;
    newscript->RegisterSelf();
}
