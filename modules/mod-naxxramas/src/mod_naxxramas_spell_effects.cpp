// SPDX-License-Identifier: GPL-2.0-or-later
// Naxxramas.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "Player.h"
#include "ThreatManager.h"

namespace mod_naxxramas
{
namespace
{
struct spell_naxx_arcane_cloaking : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && unitTarget->GetTypeId() == TYPEID_PLAYER)
            // Naxxramas Entry Flag Effect DND
            spell->m_caster->CastSpell(unitTarget, 29296, true);

        return false;
    }
};

struct spell_thaddius_tesla_effect : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!spell->m_casterUnit)
            return false;

        if (unitTarget->GetTypeId() != TYPEID_UNIT)
            return false;

        // only the coil's own add (15929 Stalagg, 15930 Feugen): the spell is an area one and also hits Thaddius and the coil,
        // and dropping their threat lists resets the whole encounter in the middle of the transition

        if (spell->m_casterUnit->GetVictim() && !spell->m_casterUnit->IsWithinDistInMap(unitTarget, 60.0f))
        {
            // Cast Shock on nearby targets
            if (Unit* pTarget = ((Creature*)spell->m_casterUnit)->SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 0))
                unitTarget->CastSpell(pTarget, 28099, false);
        }
        else
        {
            // "Evade"
            unitTarget->RemoveAurasDueToSpell(spell->m_spellInfo->Id == 28098 ? 28097 : 28109);
            unitTarget->DeleteThreatList();
            unitTarget->CombatStop(true);
            // Recast chain (Stalagg Chain or Feugen Chain
            unitTarget->CastSpell(spell->m_casterUnit, spell->m_spellInfo->Id == 28098 ? 28096 : 28111, false);
        }
        return false;
    }
};

struct spell_kelthuzad_chains : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        if (!spell->m_casterUnit)
            return false;

        // Select maintank + 4 random targets
        std::vector<Unit*> viableTargets;
        ThreatList const& tl = spell->m_casterUnit->GetThreatManager().getThreatList();
        for (auto const& itr : tl)
        {
            if (Player* pPlayer = itr->getTarget()->ToPlayer())
            {
                if (pPlayer->IsAlive())
                    viableTargets.push_back(pPlayer);
            }
        }

        int numTargets = std::min(int(viableTargets.size()) - 1, 5); // leaving 1 target not MCed to avoid reset due to all MCed

        // always MC maintank
        if (Unit* maintank = spell->m_casterUnit->GetVictim())
        {
            auto it = std::find(viableTargets.begin(), viableTargets.end(), maintank);
            if (it != viableTargets.end())
                viableTargets.erase(it);
            numTargets -= 1;
            maintank->RemoveAurasDueToSpell(27819); // remove Detonate Mana aura
            maintank->CastSpell(maintank, 28409, true); // modifies scale
            spell->m_casterUnit->CastSpell(maintank, 28410, true); // applies dmg and healing mod, as well as the charm itself
        }

        for (int i = 0; i < numTargets; i++)
        {
            int rand = irand(0, viableTargets.size() - 1);
            Unit* target = viableTargets[rand];
            viableTargets.erase(viableTargets.begin() + rand);

            target->RemoveAurasDueToSpell(27819); // remove Detonate Mana aura
            target->CastSpell(target, 28409, true); // modifies scale
            spell->m_casterUnit->CastSpell(target, 28410, true); // applies dmg and healing mod, as well as the charm itself
        }
        return false;
    }
};

struct spell_sapphiron_summon_blizzard : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget)
            return false;

        unitTarget->CastSpell(unitTarget, 28561, true, nullptr, nullptr, spell->m_caster->GetObjectGuid());
        return false;
    }
};

struct spell_faerlina_widows_embrace_kill : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        if (spell->m_casterUnit && spell->m_casterUnit->IsAlive())
            spell->m_casterUnit->Kill(spell->m_casterUnit, nullptr);
        return false;
    }
};

struct spell_sapphiron_despawn_ice_block : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && unitTarget->IsPlayer())
        {
            unitTarget->RemoveAurasDueToSpell(31800); // Icebolt immunity spell
            unitTarget->RemoveAurasDueToSpell(28522); // Icebolt stun/damage spell
        }
        return false;
    }
};

template <class T>
SpellScript* NewSpellEffectScript(SpellEntry const*)
{
    return new T();
}

void Add(char const* name, SpellScript* (*getter)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetSpellScript = getter;
    script->RegisterSelf();
}
}

void AddSC_spell_effects()
{
    Add("spell_naxx_arcane_cloaking", &NewSpellEffectScript<spell_naxx_arcane_cloaking>);
    Add("spell_thaddius_tesla_effect", &NewSpellEffectScript<spell_thaddius_tesla_effect>);
    Add("spell_kelthuzad_chains", &NewSpellEffectScript<spell_kelthuzad_chains>);
    Add("spell_sapphiron_summon_blizzard", &NewSpellEffectScript<spell_sapphiron_summon_blizzard>);
    Add("spell_faerlina_widows_embrace_kill", &NewSpellEffectScript<spell_faerlina_widows_embrace_kill>);
    Add("spell_sapphiron_despawn_ice_block", &NewSpellEffectScript<spell_sapphiron_despawn_ice_block>);
}
}
