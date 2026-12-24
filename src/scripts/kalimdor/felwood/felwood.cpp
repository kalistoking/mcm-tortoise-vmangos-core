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
SDName: Felwood
SD%Complete: 95
SDComment: Quest support: related to 4101/4102 (To obtain Cenarion Beacon)
SDCategory: Felwood
EndScriptData */

/* ContentData
npcs_riverbreeze_and_silversky
EndContentData */

#include "scriptPCH.h"

enum
{
    SPELL_CURSED    = 13483,
    SPELL_TAINTED   = 3335,
    SPELL_QUEST_CURSED_JAR  = 15698,
    SPELL_QUEST_TAINTED_JAR = 15699
};

/*###############
# Cursed Oose
################*/



/*###############
# Tainted Oose
################*/



//================================SD2 IMPORT DEC 2014====================================================

/*####
# npc_captured_arkonarin
####*/

enum
{
    SAY_ESCORT_START                = 6433,
    SAY_FIRST_STOP                  = 6456,
    SAY_SECOND_STOP                 = 6457,
    SAY_AGGRO                       = 6801,
    SAY_FOUND_EQUIPMENT             = 6458,
    SAY_ESCAPE_DEMONS               = 6460,
    SAY_FRESH_AIR                   = 6461,
    SAY_TREY_BETRAYER               = 6466,
    SAY_TREY                        = 6463,
    SAY_TREY_ATTACK                 = 6802,
    SAY_ESCORT_COMPLETE             = 6468,

    SPELL_STRENGTH_ARKONARIN        = 18163,
    SPELL_MORTAL_STRIKE             = 16856,
    SPELL_CLEAVE                    = 15496,

    QUEST_ID_RESCUE_JAEDENAR        = 5203,
    NPC_JAEDENAR_LEGIONNAIRE        = 9862,
    NPC_SPIRT_TREY                  = 11141,
    GO_ARKONARIN_CHEST              = 176225,
    GO_ARKONARIN_CAGE               = 176306,

    NPC_ARKO_NARIN                  = 11018
};




/*####
# npc_arei
####*/

enum
{
    SAY_AREI_ESCORT_START           = 5004,
    SAY_ATTACK_IRONTREE             = 5474,
    SAY_ATTACK_TOXIC_HORROR         = 5005,
    SAY_EXIT_WOODS                  = 5473,
    SAY_CLEAR_PATH                  = 5008,//NPC_AREI,   4000
    SAY_ASHENVALE                   = 5023,
    SAY_TRANSFORM                   = 5026,
    SAY_LIFT_CURSE                  = 5029,
    SAY_AREI_ESCORT_COMPLETE        = 5036,

    SPELL_WITHER_STRIKE             = 5337,//5000
    SPELL_AREI_TRANSFORM            = 14888,

    NPC_AREI                        = 9598,
    NPC_TOXIC_HORROR                = 7132,
    NPC_IRONTREE_WANDERER           = 7138,
    NPC_IRONTREE_STOMPER            = 7139,
    QUEST_ID_ANCIENT_SPIRIT         = 4261,
};




// Corrupted plants





/*####
# at_irontree_wood
####*/

enum
{
    NPC_VARTRUS_THE_ANCIENT = 14524,
    NPC_STOME_THE_ANCIENT   = 14525,
    NPC_HASTAT_THE_ANCIENT  = 14526,

    QUEST_THE_ANCIENT_LEAF  = 7632,

    AT_IRONTREE_WOOD        = 3587
};


// 6946 - Curse of the Bleakheart
struct CurseOfTheBleakheartScript : public AuraScript
{
    void OnBeforeApply(Aura* aura, bool apply) final
    {
        if (apply && aura->GetEffIndex() == EFFECT_INDEX_0)
            aura->SetPeriodicTimer(5 * IN_MILLISECONDS);
    }

    void OnPeriodicDummy(Aura* aura) final
    {
        if (roll_chance_i(5))
            aura->GetTarget()->CastSpell(aura->GetTarget(), 6945, true, nullptr, aura);
    }
};

AuraScript* GetScript_CurseOfTheBleakheart(SpellEntry const*)
{
    return new CurseOfTheBleakheartScript();
}

void AddSC_felwood()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "spell_curse_of_bleakheart";
    newscript->GetAuraScript = &GetScript_CurseOfTheBleakheart;
    newscript->RegisterSelf();
}
