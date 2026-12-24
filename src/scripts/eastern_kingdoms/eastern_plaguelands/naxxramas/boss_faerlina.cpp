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

#include "scriptPCH.h"
#include "naxxramas.h"

enum FaerlinaData
{
    SAY_PULL                    = 12856, // slay them in the masters name
    SAY_ENRAGE1                 = 12857, // you cannot hide from me!
    SAY_ENRAGE2                 = 12858, // kneel before me, worm!
    SAY_ENRAGE3                 = 12859, // Run while you can!
    SAY_SLAY1                   = 12854, // You have failed!
    SAY_SLAY2                   = 12855, // Pathethic Wretch
    SAY_DEATH                   = 12853, // the master... will avenge me!

    SPELL_POSIONBOLT_VOLLEY     = 28796,
    SPELL_ENRAGE                = 28798, 

    SPELL_RAINOFFIRE            = 28794,    //Not sure if targeted AoEs work if casted directly upon a pPlayer

    SPELL_WIDOWS_EMBRACE        = 28732,    // Used by worshippers. ToDo: Spell does NOT add the attackspeed reduction, or is it just castspeed?

    MOB_FOLLOWER                = 16505,    // TODO: should aoe silence (small range, 8-10yd)
    MOB_WORSHIPPER              = 16506
};

/*
https://www.youtube.com/watch?v=pVjB7pCX3XM
https://www.youtube.com/watch?v=iTUc8xUeLgw
^ Around 7-10sec cooldown. Times she's not casting it for 30+sec she is silenced by worshipper sacrifice.
  Might be fixed 8sec cast, but slightly delayed sometimes due to rain of fire or other reasons.
*/

static uint32 const INITIAL_POISONBOLT_VOLLEY_CD = 8000;

/*
https://www.youtube.com/watch?v=pVjB7pCX3XM
https://www.youtube.com/watch?v=iTUc8xUeLgw
^ in both videos, happens somewhere between 8 and 20 seconds, though mostly between 8 and 12.
  possibly a rain we dont see when it happens after 20sec

  Initial cd seems to be around 16sec
*/

static uint32 const RAINOFFIRE_INITIAL_CD = 16000;




// 28796 - Poison Bolt Volley (Naxx, Faerlina)
struct FaerlinaPoisonBoltVolleyScript : SpellScript
{
    void OnSetTargetMap(Spell* spell, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const final
    {
        unMaxTargets = 10;
    }
};

SpellScript* GetScript_FaerlinaPoisonBoltVolley(SpellEntry const*)
{
    return new FaerlinaPoisonBoltVolleyScript();
}

void AddSC_boss_faerlina()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_faerlina_poison_bolt_volley";
    pNewScript->GetSpellScript = &GetScript_FaerlinaPoisonBoltVolley;
    pNewScript->RegisterSelf();
}
