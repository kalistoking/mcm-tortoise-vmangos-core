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
SDName: Instance_Shadowfang_Keep
SD%Complete: 100
SDComment:
SDCategory: Shadowfang Keep
EndScriptData */

#include "scriptPCH.h"

enum
{
    TYPE_FREE_NPC           = 1,
    TYPE_RETHILGORE         = 2,
    TYPE_FENRUS             = 3,
    TYPE_NANDOS             = 4,
    TYPE_INTRO              = 5,
    TYPE_VOIDWALKER         = 6,
    MAX_ENCOUNTER           = 6,

    NPC_BARON_SILVERLAINE   = 3887,
    NPC_CMD_SPRINGVALE      = 4278,
    NPC_ASH                 = 3850,
    NPC_ADA                 = 3849,
    NPC_ARUGAL              = 10000,                        //"Arugal" says intro text
    NPC_ARCHMAGE_ARUGAL     = 4275,                         //"Archmage Arugal" does Fenrus event
    NPC_FENRUS              = 4274,                         //used to summon Arugal in Fenrus event
    NPC_VINCENT             = 4444,                         //Vincent should be "dead" is Arugal is done the intro already
    NPC_NANDOS              = 3927,
    NPC_WOLF_GUARD          = 3854,                         //Baron Silverlaine and Commander Springvale patrol

    GO_COURTYARD_DOOR       = 18895,                        //door to open when talking to NPC's
    GO_SORCERER_DOOR        = 18972,                        //door to open when Fenrus the Devourer dies
    GO_ARUGAL_DOOR          = 18971,                        //door to open when Wolf Master Nandos dies
    GO_ARUGAL_FOCUS         = 18973,                        //this generates the lightning visual in the Fenrus event

    SOUND_FENRUS_AGGRO      = 6017,                         //Fenrus howls on aggro A_FenrusAggro in sound entries
};



// 7057 - Haunting Spirits
struct HauntingSpiritsScript : public AuraScript
{
    void OnBeforeApply(Aura* aura, bool apply) final
    {
        if (apply && aura->GetEffIndex() == EFFECT_INDEX_0)
            aura->SetPeriodicTimer(5 * IN_MILLISECONDS);
    }

    void OnPeriodicDummy(Aura* aura) final
    {
        if (roll_chance_i(5)) // 5% chance every tick
        {
            aura->GetTarget()->CastSpell(aura->GetTarget(), 7067, true); // Summon Haunting Spirit
        }
    }
};

AuraScript* GetScript_HauntingSpirits(SpellEntry const*)
{
    return new HauntingSpiritsScript();
}

void AddSC_instance_shadowfang_keep()
{
    Script* newscript;
    newscript = new Script;
    newscript->Name = "spell_haunting_spirits";
    newscript->GetAuraScript = &GetScript_HauntingSpirits;
    newscript->RegisterSelf();
}
