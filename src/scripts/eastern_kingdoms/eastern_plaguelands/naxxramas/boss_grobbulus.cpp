/* This file is part of the ScriptDev2 Project. See AUTHORS file for Copyright information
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
SDName: Boss_Grobbulus
SD%Complete: 80
SDComment: Timer need more care; Spells of Adds (Posion Cloud) need Mangos Fixes, and further handling
SDCategory: Naxxramas
EndScriptData

*/

#include "scriptPCH.h"
#include "naxxramas.h"

/*Poison Cloud 26590
Slime Spray 28157
Fallout slime 28218
Mutating Injection 28169
Enrages 26527*/

#include "naxxramas.h"

enum GrobbulusData
{
    SPELL_SLIME_STREAM       = 28137,
    SPELL_MUTATING_INJECTION = 28169,
    SPELL_SLIME_SPRAY        = 28157,
    SPELL_BERSERK            = 26662,
    SPELL_POISON_CLOUD       = 28240, // Summons a poison cloud npc
    SPELL_MUTAGEN_EXPLOSION  = 28206,
    //SPELL_POISON_CLOUD_PASSIVE  = 28158, // the visual poison cloud, triggers 28241 every second
    //SPELL_DISEASE_CLOUD         = 28362, // triggers ~300 dmg every 3 sec in 10yd radius, used by fallout slimes EventAI
    SPELL_BOMBARD_SLIME      = 28280, // todo: should spawn a slime at the room before patch every patroll round, if any are dead.

    NPC_FALLOUT_SLIME        = 16290,
    NPC_POISON_CLOUD         = 16363
};

enum eGrobbulusEvents
{
    EVENT_MUTATING_INJECTION = 1,
    EVENT_POISON_CLOUD,
    EVENT_SLIME_SPRAY,
    EVENT_BERSERK
};

 //return urand(20000, 25000); }
static constexpr uint32 BERSERK_TIMER = 12 * 60 * 1000; // 12 minute enrage

static constexpr uint32 SLIMESTREAM_REPEAT_CD   = 1500; // used every 1500ms if current target is out of melee range



// 28169 - Mutating Injection (Grobbulus)
struct GrobbulusMutatingInjectionScript : public AuraScript
{
    void OnBeforeApply(Aura* aura, bool apply) final
    {
        if (!apply) // on remove
        {
            if (Unit* pCaster = aura->GetCaster())
            {
                if (aura->GetRemoveMode()  == AuraRemoveMode::AURA_REMOVE_BY_DISPEL)
                {
                    // Mutagen Explosion
                    pCaster->CastSpell(aura->GetTarget(), SPELL_MUTAGEN_EXPLOSION, true);
                }
                else
                {
                    // Mutagen Explosion
                    pCaster->CastSpell(aura->GetTarget(), SPELL_MUTAGEN_EXPLOSION, true, nullptr, aura);
                }
            }

            // Poison Cloud
            aura->GetTarget()->CastSpell(aura->GetTarget(), SPELL_POISON_CLOUD, true, nullptr, aura);
        }
    }
};

AuraScript* GetScript_GrobbulusMutatingInjection(SpellEntry const*)
{
    return new GrobbulusMutatingInjectionScript();
}

// 28241 - Poison (Grobbulus Cloud)
struct GrobbulusCloudPoisonScript : SpellScript
{
    void OnSetTargetMap(Spell* spell, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& radius, uint32& /*unMaxTargets*/, bool& /*selectClosestTargets*/) const final
    {
        // Spell states 30yd radius, which you would think is the max radius once its all grown,
        // however, the visual of the spell goes no further than ~20yd, so lets stop it there.
        // It will instantly get a 2(?) yd radius, and grow to 20 from there
        if (spell->m_casterUnit)
        {
            if (SpellAuraHolder* auraHolder = spell->m_casterUnit->GetSpellAuraHolder(28158))
            {
                const int maxDur = auraHolder->GetAuraMaxDuration();
                const int currTick = maxDur - auraHolder->GetAuraDuration();
                radius = 18.0f / maxDur * currTick + 2;
                //radius = 0.5f * (60000 - auraHolder->GetAuraDuration()) * 0.001f;
            }
        }
    }
};

SpellScript* GetScript_GrobbulusCloudPoison(SpellEntry const*)
{
    return new GrobbulusCloudPoisonScript();
}

// 28206 - Mutagen Explosion (Grobbulus)
struct GrobbulusMutagenExplosionScript : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetUnitTarget())
        {
            // All sources say the explosion should do around 4.5k physical dmg if it runs out,
            // but "less" if dispelled. I have been able to find different variations of this spell,
            // so the hack has become to set m_triggeredBySpellInfo when casting this spell from Aura::HandleAuraDummy
            // when 28169 expires, and NOT set m_triggeredBySpellInfo 28169 is dispelled.
            if (spell->m_triggeredBySpellInfo)
                spell->damage = spell->damage * 1.5f;
            else
                spell->damage = spell->damage / 1.5f;
        }
        return true;
    }
};

SpellScript* GetScript_GrobbulusMutagenExplosion(SpellEntry const*)
{
    return new GrobbulusMutagenExplosionScript();
}

void AddSC_boss_grobbulus()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_grobbulus_mutating_injection";
    pNewScript->GetAuraScript = &GetScript_GrobbulusMutatingInjection;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_grobbulus_cloud_poison";
    pNewScript->GetSpellScript = &GetScript_GrobbulusCloudPoison;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_grobbulus_mutagen_explosion";
    pNewScript->GetSpellScript = &GetScript_GrobbulusMutagenExplosion;
    pNewScript->RegisterSelf();
}
