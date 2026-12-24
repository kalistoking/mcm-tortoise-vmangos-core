/*
 *
 */

#include "scriptPCH.h"
#include "ScriptedPetAI.h"
#include "boss_dragon_of_nightmare.h"
#include "HardcodedEvents.h"

uint32 GetDrakeVar(uint32 entry)
{
    switch (entry)
    {
        case NPC_YSONDRE:  return VAR_PERM_1;
        case NPC_LETHON:   return VAR_PERM_2;
        case NPC_EMERISS:  return VAR_PERM_3;
        default:           return VAR_PERM_4; // Taerar
    }
}







/*
 *
 */


/*
 *
 */

go_putrid_shroomAI::go_putrid_shroomAI(GameObject* pGo) : GameObjectAI(pGo)
{
    m_uiDespawnTimer = 2 * MINUTE*IN_MILLISECONDS + 1000;
}

void go_putrid_shroomAI::UpdateAI(uint32 const uiDiff)
{
    if (m_uiDespawnTimer < uiDiff)
        me->Delete();
    else
        m_uiDespawnTimer -= uiDiff;
}





GameObjectAI* GetAI_go_putrid_shroom(GameObject* pGo)
{
    return new go_putrid_shroomAI(pGo);
}


// 24781 - Dream Fog (Emerald Dragons)
struct EmeraldDragonsDreamFogScript : SpellScript
{
    void OnSetTargetMap(Spell* spell, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const final
    {
        unMaxTargets = 1;
    }
};

SpellScript* GetScript_EmeraldDragonsDreamFog(SpellEntry const*)
{
    return new EmeraldDragonsDreamFogScript();
}

void AddSC_dragons_of_nightmare()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "go_putrid_shroom";
    pNewScript->GOGetAI = &GetAI_go_putrid_shroom;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_emerald_dragons_dream_fog";
    pNewScript->GetSpellScript = &GetScript_EmeraldDragonsDreamFog;
    pNewScript->RegisterSelf();
}
