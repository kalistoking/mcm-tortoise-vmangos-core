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
SDName: Uldaman
SD%Complete: 100
SDComment: Quest support: 2278 + 1 trash mob.
SDCategory: Uldaman
EndScriptData */

/* ContentData
mob_jadespine_basilisk
EndContentData */

#include "scriptPCH.h"
#include "uldaman.h"

/*######
 ## go_keystone_chamber
 ######*/


struct mob_stone_keeperAI : public ScriptedAI
{
    mob_stone_keeperAI(Creature* pCreature) : ScriptedAI(pCreature)
    {
        instance = (ScriptedInstance*)pCreature->GetInstanceData();
        Reset();
    }
    
    ScriptedInstance* instance;
    
    uint32 m_uiTrample_Timer;

    void Reset() override
    {
        m_uiTrample_Timer = urand(4000, 9000);
    }

    void EnterEvadeMode() override
    {
        if (Unit* target = me->SelectNearestHostileUnitInAggroRange(true))
        {
            AttackStart(target);
            return;
        }
        Reset();
        if (instance)
            instance->SetData(ULDAMAN_ENCOUNTER_STONE_KEEPERS, FAIL);
    }

    void JustDied(Unit* pWho) override
    {
        if (instance)
            instance->SetData(ULDAMAN_ENCOUNTER_STONE_KEEPERS, IN_PROGRESS);
    }

    void UpdateAI(uint32 const diff) override
    {
        if (!m_creature->SelectHostileTarget() || !m_creature->GetVictim())
        {
            return;
        }
        if (m_uiTrample_Timer < diff)
        {
            if (DoCastSpellIfCan(m_creature->GetVictim(), SPELL_TRAMPLE) == CAST_OK)
            {
                m_uiTrample_Timer = urand(4000, 10000);
            }
        }
        else m_uiTrample_Timer -= diff;

        DoMeleeAttackIfReady();
    }
};

CreatureAI* GetAI_mob_stone_keeper(Creature* pCreature)
{
    return new mob_stone_keeperAI(pCreature);
}


/*######
## mob_jadespine_basilisk
######*/





// 10258 - Awaken Vault Warder (Uldaman)
struct UldamanAwakenVaultWarderScript : SpellScript
{
    void OnSetTargetMap(Spell* spell, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const final
    {
        unMaxTargets = 2;
    }
};

SpellScript* GetScript_UldamanAwakenVaultWarder(SpellEntry const*)
{
    return new UldamanAwakenVaultWarderScript();
}

void AddSC_uldaman()
{
    Script* newscript;


    newscript = new Script;
    newscript->Name = "mob_stone_keeper";
    newscript->GetAI = &GetAI_mob_stone_keeper;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "spell_uldaman_awaken_vault_warder";
    newscript->GetSpellScript = &GetScript_UldamanAwakenVaultWarder;
    newscript->RegisterSelf();
}
