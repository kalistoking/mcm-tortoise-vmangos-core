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

#include "scriptPCH.h"
#include "ruins_of_ahnqiraj.h"

enum
{
    EMOTE_AGGRO             =  11441,
    EMOTE_MANA_FULL         =  11473,
    EMOTE_DRAIN             =  11474,

    SPELL_TRAMPLE           = 15550,
    SPELL_DOUBLE_ATTACK     = 18941,
    SPELL_RESET_MANA        = 23777,
    SPELL_ARCANEERUPTION    = 25672,
    SPELL_DRAINMANA         = 25754,
    SPELL_SUMMON_MANA_FIEND = 25684,
    SPELL_ENERGIZE          = 25685,
    SPELL_DROP_OBSIDIAN     = 27631,
    SPELL_RANDOM_AGGRO      = 25680,

    NPC_MANA_FIEND          = 15527,
};


// Spell script for 25684 - casts the three individual summon spells
struct MoamSummonManaFiends : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx != EFFECT_INDEX_0)
            return true;

        Unit* caster = spell->m_casterUnit;
        if (!caster)
            return true;

        float const baseAngle = caster->GetOrientation();
        struct { uint32 spellId; float offset; } fiends[] =
        {
            { 25681, 0.0f },
            { 25682,  M_PI_F / 2 },
            { 25683, -M_PI_F / 2 }
        };

        for (auto const& f : fiends)
        {
            Position pos;
            caster->GetFirstCollisionPosition(pos, 10.0f, baseAngle + f.offset);
            caster->CastSpell(pos.x, pos.y, pos.z, f.spellId, true);
        }
        return true;
    }
};

SpellScript* GetScript_MoamSummonManaFiends(SpellEntry const*)
{
    return new MoamSummonManaFiends();
}


void AddSC_boss_moam()
{
    Script* pNewScript = new Script;
    pNewScript->Name = "spell_moam_summon_mana_fiends";
    pNewScript->GetSpellScript = &GetScript_MoamSummonManaFiends;
    pNewScript->RegisterSelf();
}
