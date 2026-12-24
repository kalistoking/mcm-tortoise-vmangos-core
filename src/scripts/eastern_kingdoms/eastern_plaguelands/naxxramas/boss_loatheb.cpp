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

enum LoathebData
{
    SPELL_CORRUPTED_MIND  = 29201, // this triggers the following spells on targets (based on class): 29185, 29194, 29196, 29198
    SPELL_POISON_AURA     = 29865,
    SPELL_INEVITABLE_DOOM = 29204,
    SPELL_REMOVE_CURSE    = 30281, // He periodically removes all curses on himself
    SPELL_FUNGAL_BLOOM    = 29232, // Cast by spores

    NPC_SPORE             = 16286
};

enum Events
{
    EVENT_SUMMON_SPORE = 1,
    EVENT_CORRUPTED_MIND,
    EVENT_POISON_AURA,
    EVENT_INEVITABLE_DOOM,
    EVENT_REMOVE_CURSE
};

// Can't really see much of a system in where the spores spawn.
// In guides it say "oposite side of where the majority of the raid stands".
// Unless this is a snapshot check by the boss on pull, which it dosent seem to be based on videos,
// it simply seems like one of 2 (potentially 4) location is chosed at random on pull, after that it's
// constantly spawning there throughout the fight.
// Presumably spell 29234 was used, it has a radius of 70yd. Can't figure out exactly how it would have been used though.
static constexpr float SporeLocs[2][3] = 
{
    {2951.0f, -4016.0f, 274.0f},
    {2870.0f, -3978.0f, 274.0f}
};

static constexpr uint8 MAX_STALKS_UP = 6;









// 29201 - Corrupted Mind (Loatheb)
struct LoathebCorruptedMindAoEScript : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetUnitTarget())
        {
            // Loatheb Corrupted Mind triggered sub spells
            uint32 spellid;
            switch (spell->GetUnitTarget()->GetClass())
            {
                // priests should be getting 29185, but it triggers on dmg effects as well, don't know why.
                // stealing druid version for priests until anyone has a reason priests cant smite.s
                case CLASS_PRIEST:  spellid = 29194; break;//29185; break;
                case CLASS_DRUID:   spellid = 29194; break;
                case CLASS_PALADIN: spellid = 29196; break;
                case CLASS_SHAMAN:  spellid = 29198; break;
                default: return false;
            }
            spell->m_caster->CastSpell(spell->GetUnitTarget(), spellid, true);
        }
        return true;
    }
};

SpellScript* GetScript_LoathebCorruptedMindAoE(SpellEntry const*)
{
    return new LoathebCorruptedMindAoEScript();
}

void AddSC_boss_loatheb()
{
    Script* pNewScript;
    pNewScript = new Script;
    pNewScript->Name = "spell_loatheb_corrupted_mind_aoe";
    pNewScript->GetSpellScript = &GetScript_LoathebCorruptedMindAoE;
    pNewScript->RegisterSelf();
}
