
#include "scriptPCH.h"
#include "zulgurub.h"

enum
{
    SPELL_THROW              =   16075,
    SPELL_AXE_FLURRY         =   24018,
    SPELL_FRENZY             =    8269,
};



enum
{
    SPELL_THUNDERCLAP        =   15588,
    SPELL_FEAR               =   16508,
    SPELL_ENRAGE             =    8269,
    SPELL_KNOCKBACK          =   11130,
};










enum
{
    SPELL_WILL_OF_HAKKAR = 24178,
};

struct npc_jinxed_voodoo_pileAI : public ScriptedAI
{
    npc_jinxed_voodoo_pileAI(Creature* pCreature) : ScriptedAI(pCreature)
    {
        Reset();
    }

    bool m_castedMindControl;

    void Reset() override
    {
        m_castedMindControl = false;
    }

    void UpdateAI(uint32 const uiDiff) override
    {
        if (m_creature->GetCharmGuid().IsEmpty())
        {
            if (m_castedMindControl)
            {
                m_creature->DoKillUnit();
                return;
            }

            if (Player* pPlayer = m_creature->FindNearestPlayer(5))
            {
                if (m_creature->CastSpell(pPlayer, SPELL_WILL_OF_HAKKAR, false) == SPELL_CAST_OK)
                {
                    m_castedMindControl = true;
                    m_creature->SetInCombatWithZone(true);
                    return;
                }
            }
        }
    }
};

CreatureAI* GetAI_npc_jinxed_voodoo_pile(Creature* pCreature)
{
    return new npc_jinxed_voodoo_pileAI(pCreature);
}

void AddSC_zg_trash()
{
    Script* newscript;

    /*
    newscript = new Script;
    newscript->Name = "npc_gurubashi_axethrower";
    newscript->GetAI = &GetAI_GurubashiAxeThrower;
    newscript->RegisterSelf();
    */
    newscript = new Script;
    newscript->Name = "npc_jinxed_voodoo_pile";
    newscript->GetAI = &GetAI_npc_jinxed_voodoo_pile;
    newscript->RegisterSelf();

    /*
    newscript = new Script;
    newscript->Name = "npc_fils_hakkar";
    newscript->GetAI = &GetAI_npc_fils_hakkar;
    newscript->RegisterSelf();
    */
}
