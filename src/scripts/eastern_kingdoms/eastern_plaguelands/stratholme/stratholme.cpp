/* ContentData
go_gauntlet_gate
mob_freed_soul
mob_restless_soul
mobs_spectral_ghostly_citizen
EndContentData */

#include "scriptPCH.h"
#include "stratholme.h"

enum : uint32
{
    SAY_CRYSTAL_DESTROYED      = 6527,
    SAY_ALL_CRYSTALS_DESTROYED = 6289,
    NPC_POSTMASTER_MALOWN      = 11143,
};

/*######
## go_gauntlet_gate (this is the _first_ of the gauntlet gates, two exist)
######*/


/*######
## go_stratholme_postbox
######*/


/*######
## mob_freed_soul
######*/



/*######
## mob_restless_soul
######*/

#define SPELL_EGAN_BLASTER  17368
#define SPELL_SOUL_FREED    17370
#define QUEST_RESTLESS_SOUL 5282
#define ENTRY_RESTLESS      11122
#define ENTRY_FREED         11136



/*######
## mobs_spectral_ghostly_citizen
######*/

enum
{
    SPELL_HAUNTING_PHANTOM  = 16336,
    SPELL_SLAP              = 6754
};



/*######
## mobs_cristal_zuggurat
######*/



/*######
## mobs_rat_pestifere
######*/



/*######
## SUPPLY CRATE
######*/



// 16336 - Haunting Phantoms
struct HauntingPhantomsScript : public AuraScript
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
            if (urand(0, 1))
            {
                aura->GetTarget()->CastSpell(aura->GetTarget(), 16334, true); // Summon Spiteful Phantom
            }
            else
            {
                aura->GetTarget()->CastSpell(aura->GetTarget(), 16335, true); // Summon Wrath Phantom
            }
        }
    }
};

AuraScript* GetScript_HauntingPhantoms(SpellEntry const*)
{
    return new HauntingPhantomsScript();
}

// 16381 - Summon Rockwing Gargoyles
struct EyeOfNaxxramasSummonRockwingGargoylesScript : SpellScript
{
    void OnSummon(Spell* spell, Creature* summon) const final
    {
        if (spell->m_casterUnit)
        {
            if (Unit* pTarget = spell->m_casterUnit->GetAttackerForHelper())
                summon->AI()->AttackStart(pTarget);
        }
    }
};

SpellScript* GetScript_EyeOfNaxxramasSummonRockwingGargoyles(SpellEntry const*)
{
    return new EyeOfNaxxramasSummonRockwingGargoylesScript();
}

void AddSC_stratholme()
{
    Script* newscript;

    /*
    newscript = new Script;
    newscript->Name = "mobs_rat_pestifere";
    newscript->GetAI = &GetAI_mobs_rat_pestifere;
    newscript->RegisterSelf();
    */

    newscript = new Script;
    newscript->Name = "spell_haunting_phantoms";
    newscript->GetAuraScript = &GetScript_HauntingPhantoms;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "spell_eye_of_naxxramas_summon_rockwing_gargoyles";
    newscript->GetSpellScript = &GetScript_EyeOfNaxxramasSummonRockwingGargoyles;
    newscript->RegisterSelf();
}
