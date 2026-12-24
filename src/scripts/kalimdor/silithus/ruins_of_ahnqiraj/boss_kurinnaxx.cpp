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
    EMOTE_FRENZY            = 2384,

    GO_TRAP                 =   180647,

    SPELL_MORTALWOUND       =   25646,
    SPELL_SUMMON_SANDTRAP   =   26524,
    SPELL_ENRAGE            =   26527,
    SPELL_WIDE_SLASH        =   25814,
    SPELL_TRASH             =   3391,

    SAY_BREACHED            =   11720
};


// Spell script for 26524 - drops a sand trap under a random raid member
struct KurinnaxxSandTrap : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx != EFFECT_INDEX_0)
            return true;

        Creature* caster = spell->m_casterUnit ? spell->m_casterUnit->ToCreature() : nullptr;
        if (!caster)
            return true;

        if (Unit* pTarget = caster->SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 0))
        {
            caster->SummonGameObject(GO_TRAP, pTarget->GetPositionX(), pTarget->GetPositionY(), pTarget->GetPositionZ(), 0, 0, 0, 0, 0, 0);
        }

        return false;
    }
};

SpellScript* GetScript_KurinnaxxSandTrap(SpellEntry const*)
{
    return new KurinnaxxSandTrap();
}


void AddSC_boss_kurinnaxx()
{
    Script* pNewScript = new Script;
    pNewScript->Name = "spell_kurinnaxx_sand_trap";
    pNewScript->GetSpellScript = &GetScript_KurinnaxxSandTrap;
    pNewScript->RegisterSelf();
}
