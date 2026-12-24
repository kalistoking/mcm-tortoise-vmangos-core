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
SDName: Boss_Huhuran
SD%Complete: 100
SDComment:
SDCategory: Temple of Ahn'Qiraj
EndScriptData */

#include "scriptPCH.h"
#include "temple_of_ahnqiraj.h"

enum
{
    EMOTE_GENERIC_FRENZY_KILL   = 7797,
    EMOTE_GENERIC_BERSERK       = 4428,

    SPELL_ACIDSPIT              = 26050,
    SPELL_FRENZY                = 26051,
    SPELL_NOXIOUSPOISON         = 26053,
    SPELL_BERSERK               = 26068,
    SPELL_WYVERNSTING           = 26180
};



// 26180 - Wyvern Sting (AQ40, Princess Huhuran)
struct HuhuranWyvernStingScript : SpellScript
{
    void OnSetTargetMap(Spell* /*spell*/, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& /*unMaxTargets*/, bool& selectClosestTargets) const final
    {
        selectClosestTargets = true;
    }
};

SpellScript* GetScript_HuhuranWyvernSting(SpellEntry const*)
{
    return new HuhuranWyvernStingScript();
}

// 26052 - Poison Bolt Volley (AQ40, Princess Huhuran)
struct HuhuranPoisonBoltVolleyScript : SpellScript
{
    void OnSetTargetMap(Spell* /*spell*/, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& /*unMaxTargets*/, bool& selectClosestTargets) const final
    {
        selectClosestTargets = true;
    }
};

SpellScript* GetScript_HuhuranPoisonBoltVolley(SpellEntry const*)
{
    return new HuhuranPoisonBoltVolleyScript();
}

void AddSC_boss_huhuran()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "spell_huhuran_wyvern_sting";
    newscript->GetSpellScript = &GetScript_HuhuranWyvernSting;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "spell_huhuran_poison_bolt_volley";
    newscript->GetSpellScript = &GetScript_HuhuranPoisonBoltVolley;
    newscript->RegisterSelf();
}
