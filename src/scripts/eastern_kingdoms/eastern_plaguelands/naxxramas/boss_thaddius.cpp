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
SDName: Boss_Thaddius
SD%Complete:
SDComment:
SDCategory:
EndScriptData */

/* ContentData
boss_thaddius
npc_tesla_coil
boss_stalagg
boss_feugen
EndContentData */

#include "scriptPCH.h"
#include "naxxramas.h"
#include <random>
#include <algorithm>

enum eStalaggFeugen
{
    // Stalagg
    SAY_STAL_AGGRO          = 13083,
    SAY_STAL_SLAY           = 13085,
    SAY_STAL_DEATH          = 13084,

    // Feugen
    SAY_FEUG_AGGRO          = 13023,
    SAY_FEUG_SLAY           = 13025,
    SAY_FEUG_DEATH          = 13024,

    SPELL_WARSTOMP          = 28125,
    SPELL_FLASH             = 28127, // TODO: stun spell supposedly used by feugen? Cant find any sources for it
    SPELL_POWERSURGE        = 28134,
    SPELL_STATIC_FIELD      = 28135,
    SPELL_MAGNETIC_PULL     = 28337
};

enum addEvents
{
    EVENT_WARSTOMP = 1,
    EVENT_STATIC_FIELD,
    EVENT_POWERSURGE,
    EVENT_MAGNETIC_PULL
};

enum eThaddius
{
    SAY_AGGRO_1 = 13086,
    SAY_AGGRO_2 = 13087,
    SAY_AGGRO_3 = 13088,

    SAY_SLAY    = 13096,
    SAY_ELECT   = 13090,
    SAY_DEATH   = 13089,

    SPELL_THADIUS_SPAWN             = 28160,
    SPELL_THADIUS_LIGHTNING_VISUAL  = 28136,
    SPELL_BALL_LIGHTNING            = 28299,
    SPELL_CHAIN_LIGHTNING           = 28167,
    SPELL_BESERK                    = 27680,

    SPELL_POLARITY_SHIFT            = 28089,

    SPELL_POSITIVE_CHARGE_APPLY     = 28059,
    SPELL_POSITIVE_CHARGE_TICK      = 28062,
    SPELL_POSITIVE_CHARGE_AMP       = 29659,

    SPELL_NEGATIVE_CHARGE_APPLY     = 28084,
    SPELL_NEGATIVE_CHARGE_TICK      = 28085,
    SPELL_NEGATIVE_CHARGE_AMP       = 29660
};

enum eCoils
{
    EMOTE_LOSING_LINK = 12156, // not sure if existed in vanilla
    EMOTE_TESLA_OVERLOAD = 12178, // confirmed existed in vanilla

    SPELL_FEUGEN_CHAIN = 28111,
    SPELL_STALAGG_CHAIN = 28096,
    SPELL_FEUGEN_TESLA_PASSIVE = 28109,
    SPELL_STALAGG_TESLA_PASSIVE = 28097,
    SPELL_SHOCK_OVERLOAD = 28159,
    SPELL_SHOCK = 28099
};

enum eStalagFeugen
{
    eSTALAGG = 0,
    eFEUGEN = 1
};

enum ThaddiusPhase
{
    THAD_NOT_STARTED,
    THAD_PHASE1,
    THAD_TRANSITION,
    THAD_PHASE2
};

enum thaddiusEvents
{
    EVENT_SHIFT = 1,                // polarity shift
    EVENT_SHIFT_TALK,               // polarity shift yell (hack? couldn't find any event for cast finish)
    EVENT_CHAIN,                    // chain lightning
    EVENT_BERSERK,                  // enrage timer
    EVENT_REVIVE_FEUGEN,            // timer until feugen is revived (if stalagg still lives)
    EVENT_REVIVE_STALAGG,           // timer until stalagg is revived (if feugen still lives)
    EVENT_TRANSITION_1,             // timer until overload emote
    EVENT_TRANSITION_2,             // timer until thaddius gets zapped by the coils
    EVENT_TRANSITION_3,             // timer until thaddius engages
    EVENT_ENABLE_BALL_LIGHTNING,    // grace period after thaddius aggro after which he starts being a baller (e.g. tossing ball lightning at out of range targets)

    EVENT_POLARITY_CHANGE
};

//static constexpr uint32 ADDS_RESPAWN_TIMER = 5000;      // adds respawn after 5 sec if not both area killed in that window.

static constexpr uint32 ENRAGE_TIMER = 1000 * 60 * 5;   // 5 min enrage once p2 starts



static constexpr float addPositions[2][4] =
{
    { 3449.03f, -2934.74f, 312.18f, 5.41f },
    { 3508.85f, -2994.08f, 312.18f, 2.33f },
};
static constexpr float teslaCoilPositions[2][3] =
{
    //{ 3487.76f, -2911.2f, 319.406f },
    { 3487.10f, -2911.50f, 319.526f },
    { 3527.81f, -2952.38f, 319.526f }
};










// 28059 - Positive Charge (Thaddius)
struct ThaddiusPositiveChargeAuraScript : public AuraScript
{
    enum
    {
        SPELL_POSITIVE_CHARGE_APPLY = 28059,
        SPELL_POSITIVE_CHARGE_AMP   = 29659
    };

    void OnPeriodicTrigger(Aura* /*aura*/, Unit* /*caster*/, Unit* target, WorldObject* /*targetObject*/, SpellEntry const*& /*spellInfo*/) final
    {
        // Only process in Naxxramas to avoid performance issues
        if (target->GetMap()->GetId() != MAP_NAXXRAMAS)
            return;

        int numStacks = 0;
        // Finding the amount of other players within 13yd that has the same polarity
        Map::PlayerList const& pList = target->GetMap()->GetPlayers();
        for (auto const& it : pList)
        {
            Player* pPlayer = it.getSource();
            if (pPlayer->GetGUID() == target->GetGUID())
                continue;
            if (pPlayer->IsDead())
                continue;
            // 2d distance should be good enough
            if (pPlayer->HasAura(SPELL_POSITIVE_CHARGE_APPLY) && target->GetDistance2d(pPlayer) < 13.0f)
            {
                ++numStacks;
            }
        }
        if (numStacks > 0)
        {
            if (!target->HasAura(SPELL_POSITIVE_CHARGE_AMP))
                target->AddAura(SPELL_POSITIVE_CHARGE_AMP);
            target->GetAura(SPELL_POSITIVE_CHARGE_AMP, EFFECT_INDEX_0)->GetHolder()->SetStackAmount(numStacks);
        }
        else
        {
            target->RemoveAurasDueToSpell(SPELL_POSITIVE_CHARGE_AMP);
        }
    }

    void OnAfterApply(Aura* aura, bool apply) final
    {
        if (apply)
            return;

        if (aura->GetEffIndex() != EFFECT_INDEX_0)
            return;

        Unit* target = aura->GetTarget();
        // Remove amplify effect on remove
        if (target->HasAura(SPELL_POSITIVE_CHARGE_AMP))
            target->RemoveAurasDueToSpell(SPELL_POSITIVE_CHARGE_AMP);
    }
};

AuraScript* GetScript_ThaddiusPositiveChargeAura(SpellEntry const*)
{
    return new ThaddiusPositiveChargeAuraScript();
}

// 28084 - Negative Charge (Thaddius)
struct ThaddiusNegativeChargeAuraScript : public AuraScript
{
    enum
    {
        SPELL_NEGATIVE_CHARGE_APPLY = 28084,
        SPELL_NEGATIVE_CHARGE_AMP   = 29660
    };

    void OnPeriodicTrigger(Aura* /*aura*/, Unit* /*caster*/, Unit* target, WorldObject* /*targetObject*/, SpellEntry const*& /*spellInfo*/) final
    {
        // Only process in Naxxramas to avoid performance issues
        if (target->GetMap()->GetId() != MAP_NAXXRAMAS)
            return;

        int numStacks = 0;
        // Finding the amount of other players within 13yd that has the same polarity
        Map::PlayerList const& pList = target->GetMap()->GetPlayers();
        for (auto const& it : pList)
        {
            Player* pPlayer = it.getSource();
            if (pPlayer->GetGUID() == target->GetGUID())
                continue;
            if (pPlayer->IsDead())
                continue;
            // 2d distance should be good enough
            if (pPlayer->HasAura(SPELL_NEGATIVE_CHARGE_APPLY) && target->GetDistance2d(pPlayer) < 13.0f)
            {
                ++numStacks;
            }
        }
        if (numStacks > 0)
        {
            if (!target->HasAura(SPELL_NEGATIVE_CHARGE_AMP))
                target->AddAura(SPELL_NEGATIVE_CHARGE_AMP);
            target->GetAura(SPELL_NEGATIVE_CHARGE_AMP, EFFECT_INDEX_0)->GetHolder()->SetStackAmount(numStacks);
        }
        else
        {
            target->RemoveAurasDueToSpell(SPELL_NEGATIVE_CHARGE_AMP);
        }
    }

    void OnAfterApply(Aura* aura, bool apply) final
    {
        if (apply)
            return;

        if (aura->GetEffIndex() != EFFECT_INDEX_0)
            return;

        Unit* target = aura->GetTarget();
        // Remove amplify effect on remove
        if (target->HasAura(SPELL_NEGATIVE_CHARGE_AMP))
            target->RemoveAurasDueToSpell(SPELL_NEGATIVE_CHARGE_AMP);
    }
};

AuraScript* GetScript_ThaddiusNegativeChargeAura(SpellEntry const*)
{
    return new ThaddiusNegativeChargeAuraScript();
}

// 28062 - Positive Charge (Thaddius)
struct ThaddiusPositiveChargeScript : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetUnitTarget())
        {
            // Target also has positive charge, so no damage
            if (spell->GetUnitTarget()->HasAura(28059))
                spell->damage = 0;
        }
        return true;
    }
};

SpellScript* GetScript_ThaddiusPositiveCharge(SpellEntry const*)
{
    return new ThaddiusPositiveChargeScript();
}

// 28085 - Negative Charge (Thaddius)
struct ThaddiusNegativeChargeScript : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetUnitTarget())
        {
            // Target also has negative charge, so no damage
            if (spell->GetUnitTarget()->HasAura(28084))
                spell->damage = 0;
        }
        return true;
    }
};

SpellScript* GetScript_ThaddiusNegativeCharge(SpellEntry const*)
{
    return new ThaddiusNegativeChargeScript();
}

// 28337 - Magnetic Pull (Thaddius)
struct ThaddiusMagneticPullScript : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetUnitTarget())
        {
            float speedXY = float(spell->m_spellInfo->EffectMiscValue[effIdx]) * 0.1f;
            float speedZ = spell->GetUnitTarget()->GetDistance(spell->m_caster) / speedXY * 0.5f * 20.0f;
            spell->GetUnitTarget()->KnockBackFrom(spell->m_caster, -speedXY, speedZ);
            return false;
        }
        return true;
    }
};

SpellScript* GetScript_ThaddiusMagneticPull(SpellEntry const*)
{
    return new ThaddiusMagneticPullScript();
}

void AddSC_boss_thaddius()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_thaddius_positive_charge";
    pNewScript->GetSpellScript = &GetScript_ThaddiusPositiveCharge;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_thaddius_negative_charge";
    pNewScript->GetSpellScript = &GetScript_ThaddiusNegativeCharge;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_thaddius_magnetic_pull";
    pNewScript->GetSpellScript = &GetScript_ThaddiusMagneticPull;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_thaddius_positive_charge_aura";
    pNewScript->GetAuraScript = &GetScript_ThaddiusPositiveChargeAura;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_thaddius_negative_charge_aura";
    pNewScript->GetAuraScript = &GetScript_ThaddiusNegativeChargeAura;
    pNewScript->RegisterSelf();
}
