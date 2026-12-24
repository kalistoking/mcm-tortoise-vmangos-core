/* Copyright (C) 2006 - 2011 ScriptDev2 <http://www.scriptdev2.com/>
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
#include "blackwing_lair.h"

enum Nefarian : uint32
{
    SAY_AGGRO                   = 9973,
    SAY_SHADOWFLAME             = 9974,
    SAY_RAISE_SKELETONS         = 9883,
    SAY_SLAY                    = 9972,
    SAY_DEATH                   = 9971,

    SAY_MAGE                    = 9850,
    SAY_WARRIOR                 = 9855,
    SAY_DRUID                   = 9851,
    SAY_PRIEST                  = 9848,
    SAY_PALADIN                 = 9853,
    SAY_SHAMAN                  = 9854,
    SAY_WARLOCK                 = 9852,
    SAY_HUNTER                  = 9849,
    SAY_ROGUE                   = 9856,

    SPELL_SHADOWFLAME_PASSIV    = 22992,
    SPELL_SHADOWFLAME           = 22539,
    SPELL_BELLOWING_ROAR        = 22686,
    SPELL_VEIL_OF_SHADOW        = 22687, // old spell id 7068 -> wrong
    SPELL_CLEAVE                = 20691,
    SPELL_TAIL_LASH             = 23364,
    SPELL_BONE_CONTRUST         = 23363,
    SPELL_RAISE_DRAKONID        = 23362,

    SPELL_MAGE                  = 23410, // wild magic
    SPELL_WARRIOR               = 23397, // beserk
    SPELL_DRUID                 = 23398, // cat form
    SPELL_PRIEST                = 23401, // corrupted healing
    SPELL_PALADIN               = 23418, // syphon blessing
    SPELL_SHAMAN                = 23425, // totems
    SPELL_CORRUPTED_TOTEM       = 23424,
    SPELL_WARLOCK               = 23427, // infernals -> should trigger 23426
    SPELL_HUNTER                = 23436, // bow broke
    SPELL_ROGUE                 = 23414, // Paralise

    SPELL_POLYMORPH             = 23603,
    SPELL_HOVER                 = 17131,

    SPELL_WINDFURY_TOTEM_PASSIVE         = 10612,
    SPELL_WINDFURY_TOTEM                 = 10610,
    NPC_CORRUPTED_INFERNAL               = 14668,
    NPC_CORRUPTED_STONESKIN_TOTEM_VI     = 14663,
    NPC_CORRUPTED_HEALING_STREAM_TOTEM_V = 14664,
    NPC_CORRUPTED_WINDFURY_TOTEM_III     = 14666,
    NPC_CORRUPTED_FIRE_NOVA_TOTEM_V      = 14662,
};




enum
{
    SPELL_ROOT_SELF      = 17507,
    SPELL_AVOIDANCE      = 23198,
    SPELL_STONESKIN      = 10405,
    SPELL_HEALING_STREAM = 10461,
};



// 23424 - Nefarian Class Call Shaman Corrupted Totems
struct NefarianCorruptedTotemsScript : SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->m_casterUnit)
        {
            uint32 spellId = PickRandomValue(23419, 23420, 23422, 23423);
            spell->m_casterUnit->CastSpell(spell->m_casterUnit, spellId, true);
        }
        return true;
    }
};

SpellScript* GetScript_NefarianCorruptedTotems(SpellEntry const*)
{
    return new NefarianCorruptedTotemsScript();
}

// 22992 - Shadow Flame
// When Nefarian lands at the start of Phase 2 of his encounter he will use an AoE Shadowflame.
// This spell does about 1000 initial shadow damage, but applies a deadly DoT if an Onyxia Scale Cloak is not equipped.
// Players can avoid getting hit by hiding behind Nefarians throne.
struct NefarianShadowFlamePassiveScript : SpellScript
{
    static constexpr uint32 SPELL_SHADOWFLAME_TRIGGER = 22986;

    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->m_casterUnit && spell->GetUnitTarget())
            spell->m_casterUnit->CastSpell(spell->GetUnitTarget(), SPELL_SHADOWFLAME_TRIGGER, true);
        return true;
    }
};

SpellScript* GetScript_NefarianShadowFlamePassive(SpellEntry const*)
{
    return new NefarianShadowFlamePassiveScript();
}

// 23427 - Nefarian Class Call Warlock
// Each Warlock will summon 2 hostile Corrupted Infernals.
// They will stun and do damage to the Warlocks and anyone near them.
struct NefarianClassCallWarlockScript : SpellScript
{
    static constexpr uint32 SPELL_SUMMON_INFERNALS = 23426;

    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx != EFFECT_INDEX_0)
            return true;

        Unit* target = spell->GetUnitTarget();
        if (!target)
            return true;

        // Each Warlock summons 2 Corrupted Infernals
        target->CastSpell(target, SPELL_SUMMON_INFERNALS, true);
        target->CastSpell(target, SPELL_SUMMON_INFERNALS, true);
        return true;
    }
};

SpellScript* GetScript_NefarianClassCallWarlock(SpellEntry const*)
{
    return new NefarianClassCallWarlockScript();
}

// 23414 - Nefarian Class Call Rogue
// Paralyze and teleport player to random position near Nefarian
struct NefarianClassCallRogueScript : SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx != EFFECT_INDEX_0)
            return true;

        Player* target = ToPlayer(spell->GetUnitTarget());
        if (!target)
            return true;

        Unit* caster = spell->m_casterUnit;
        if (InstanceData* instance = target->GetInstanceData())
            caster = target->GetMap()->GetCreature(instance->GetData64(DATA_NEFARIAN_GUID));
        if (!caster)
            return true;

        // Teleport player to a random position near caster (Nefarian)
        // Use GetFirstCollisionPosition to avoid teleporting into walls/obstacles
        float angle = frand(0, M_PI_F * 2);
        Position pos;
        caster->GetFirstCollisionPosition(pos, 5.0f, angle);
        WorldLocation loc;
        loc.x = pos.x;
        loc.y = pos.y;
        loc.z = pos.z;
        loc.o = angle - M_PI_F;
        loc.mapId = caster->GetMapId();
        target->TeleportTo(loc);
        return true;
    }
};

SpellScript* GetScript_NefarianClassCallRogue(SpellEntry const*)
{
    return new NefarianClassCallRogueScript();
}

// 23410 - Nefarian Class Call Mage - Wild Magic
// Randomly cast Wild Polymorph on raid members, polymorphing them
struct NefarianClassCallMageAuraScript : public AuraScript
{
    void OnBeforeApply(Aura* aura, bool apply) final
    {
        if (apply && aura->GetEffIndex() == EFFECT_INDEX_0)
        {
            aura->SetPeriodicTimer(5 * IN_MILLISECONDS);
        }
    }

    void OnPeriodicTickEnd(Aura* aura) final
    {
        Unit* mage = aura->GetTarget();
        if (!mage || !mage->IsPlayer())
            return;

        Player* pMage = mage->ToPlayer();
        if (!pMage->IsAlive() ||
            pMage->HasAura(SPELL_POLYMORPH))
            return;

        Map* pMap = pMage->GetMap();
        if (!pMap)
            return;

        // Use GetMap()->GetPlayers() instead of group to prevent exploit where mage
        // could leave group to avoid casting polymorph on members
        Map::PlayerList const& players = pMap->GetPlayers();
        if (players.isEmpty())
            return;

        std::vector<Player*> possibleTargets;
        for (const auto& itr : players)
        {
            Player* pPlayer = itr.getSource();
            if (!pPlayer ||
                !pPlayer->IsAlive() ||
                !pPlayer->IsInWorld() ||
                // pPlayer == pMage || // Skip self
                pPlayer->HasAura(SPELL_POLYMORPH) ||
                !pMage->IsWithinDist(pPlayer, 60.0f))
                continue;

            possibleTargets.push_back(pPlayer);
        }

        if (possibleTargets.empty())
            return;

        Player* polymorphTarget = possibleTargets[urand(0, possibleTargets.size() - 1)];
        if (polymorphTarget)
        {
            pMage->InterruptNonMeleeSpells(false);
            pMage->CastSpell(polymorphTarget, SPELL_POLYMORPH, false);
        }
    }
};

AuraScript* GetScript_NefarianClassCallMage(SpellEntry const*)
{
    return new NefarianClassCallMageAuraScript();
}

// 23603 - Nefarian Class Call Mage - Polymorph (Transform Display-ID)
struct NefarianPolymorphAuraScript : public AuraScript
{
    void OnAfterApply(Aura* aura, bool apply) final
    {
        if (!apply)
            return;

        if (aura->GetEffIndex() != EFFECT_INDEX_1)
            return;

        Unit* target = aura->GetTarget();

        // Randomly select one of three display IDs for the polymorph transform
        uint32 display_id = 0;
        int rand = urand(0, 2);
        switch (rand)
        {
            case 0:
                display_id = 1060;
                break;
            case 1:
                display_id = 4473;
                break;
            case 2:
                display_id = 7898;
                break;
        }

        if (display_id)
        {
            target->SetDisplayId(display_id);
            target->SetTransformScale(1.0f);
        }
    }
};

AuraScript* GetScript_NefarianPolymorph(SpellEntry const*)
{
    return new NefarianPolymorphAuraScript();
}

void AddSC_boss_nefarian()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_nefarian_corrupted_totems";
    pNewScript->GetSpellScript = &GetScript_NefarianCorruptedTotems;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_nefarian_shadow_flame_passive";
    pNewScript->GetSpellScript = &GetScript_NefarianShadowFlamePassive;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_nefarian_class_call_warlock";
    pNewScript->GetSpellScript = &GetScript_NefarianClassCallWarlock;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_nefarian_class_call_rogue";
    pNewScript->GetSpellScript = &GetScript_NefarianClassCallRogue;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_nefarian_class_call_mage";
    pNewScript->GetAuraScript = &GetScript_NefarianClassCallMage;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_nefarian_polymorph";
    pNewScript->GetAuraScript = &GetScript_NefarianPolymorph;
    pNewScript->RegisterSelf();
}
