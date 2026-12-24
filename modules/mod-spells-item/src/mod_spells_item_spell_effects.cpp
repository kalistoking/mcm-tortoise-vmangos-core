// SPDX-License-Identifier: GPL-2.0-or-later
// Item spells: the effects of their dummy and script-effect spells.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "Player.h"
#include "Group.h"
#include "Spell.h"
#include "SpellMgr.h"

namespace mod_spells_item
{
namespace
{
struct spell_item_universal_remote : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!spell->GetOriginalCaster())
            return false;

        // Random spell
        uint32 randomSpell = urand(0, 2);
        switch (randomSpell)
        {
            case 0:
                spell->GetOriginalCaster()->CastSpell(unitTarget, 8345, true);
                break;
            case 1:
                spell->GetOriginalCaster()->CastSpell(unitTarget, 8346, true);
                break;
            case 2:
                unitTarget->CastSpell(unitTarget, 8599, true);
                break;
            default:
                spell->GetOriginalCaster()->CastSpell(unitTarget, 8346, true);
                break;
        }
        return false;
    }
};

struct spell_item_shrink_ray : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!spell->GetOriginalCaster())
            return false;
        /* Source: http://www.wowwiki.com/Gnomish_Shrink_Ray
            Not implemented yet:
            Make every attacking enemy bigger
            Make every attacking enemy smaller
            Give shield-wielding enemies "Improved Blocking" for 30 seconds (this shows no visible effect other than target is hit by the ray)
            13003 - Shrink Ray (single target)
            13010 - Shrink (TARGET_ENUM_UNITS_PARTY_WITHIN_CASTER_RANGE)
            13004 - Grow  (TARGET_ENUM_UNITS_PARTY_WITHIN_CASTER_RANGE)
         */
        uint32 r = urand(0, 99);
        // Normal behavior
        if (r > 15)
            spell->GetOriginalCaster()->CastSpell(unitTarget, 13003, true);
        else if (r > 13) // Make the user bigger
        {
            spell->GetOriginalCaster()->AddAura(13004);
            spell->GetOriginalCaster()->SendSpellGo(spell->GetOriginalCaster(), 13004);
        }
        else if (r > 11) // Make the user smaller
        {
            spell->GetOriginalCaster()->AddAura(13010);
            spell->GetOriginalCaster()->SendSpellGo(spell->GetOriginalCaster(), 13010);
        }
        else if (r > 9) // Make the target bigger
        {
            unitTarget->AddAura(13004);
            spell->GetOriginalCaster()->SendSpellGo(unitTarget, 13004);
        }
        else if (r > 4) // Make the user's entire party smaller
            spell->GetOriginalCaster()->CastSpell(unitTarget, 13010, true);
        else // Make the user's entire party bigger
            spell->GetOriginalCaster()->CastSpell(unitTarget, 13004, true);
        return true;
    }
};

struct spell_item_mind_control_cap : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!spell->GetOriginalCaster())
            return false;

        // [WowWiki] Possible malfunctions
        // - Fails with no effect, but cooldown is trigged.
        // - User becomes mind controlled by target. However, if the Gnomish Mind Control Cap is used while in a shapeshift form (such as cat form), this effect does not trigger.
        switch (urand(0, 5))
        {
            case 0:
                break;
            case 1:
                if (spell->GetOriginalCaster()->GetShapeshiftForm() == FORM_NONE)
                    unitTarget->CastSpell(spell->GetOriginalCaster(), 13181, true);
                break;
            default:
                spell->GetOriginalCaster()->CastSpell(unitTarget, 13181, true);
                break;
        }
        return false;
    }
};

struct spell_item_six_demon_bag : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget)
            return false;

        Unit* newTarget = unitTarget;
        uint32 spellId;
        uint32 roll = urand(0, 99);
        if (roll < 25)                          // Fireball (25% chance)
            spellId = 11921;
        else if (roll < 50)                     // Frostbolt (25% chance)
            spellId = 13322;
        else if (roll < 70)                     // Chain Lighting (20% chance)
            spellId = 21179;
        else if (roll < 77)                     // Polymorph (10% chance, 7% to target)
            spellId = 13323;
        else if (roll < 80)                     // Polymorph (10% chance, 3% to self, backfire)
        {
            spellId = 13323;
            newTarget = spell->m_casterUnit;
        }
        else if (roll < 95)                     // Enveloping Winds (15% chance)
            spellId = 25189;
        else                                    // Summon Felhund minion (5% chance)
        {
            spellId = 14642;
            newTarget = spell->m_casterUnit;
        }

        if (newTarget)
            spell->m_caster->CastSpell(newTarget, spellId, true, spell->m_CastItem);
        return false;
    }
};

struct spell_item_destroy_rocket_boots : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        spell->m_caster->CastSpell(unitTarget, 8893, true);
        return false;
    }
};

struct spell_item_bending_shinbone : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        if (!spell->GetItemTarget() && spell->m_caster->GetTypeId() != TYPEID_PLAYER)
            return false;

        uint32 spellId = (urand(1, 5) == 1) ? 8854 : 8855;
        spell->m_casterUnit->CastSpell(spell->m_casterUnit, spellId, true, nullptr);
        return false;
    }
};

struct spell_item_piccolo_dance : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || unitTarget->GetTypeId() != TYPEID_PLAYER)
            return false;

        unitTarget->HandleEmoteCommand(EMOTE_STATE_DANCE);

        return false;
    }
};

struct spell_item_snowball_knockdown : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && spell->m_caster && unitTarget->IsPlayer() && spell->m_caster->IsPlayer())
        {
            if (!unitTarget->HasAura(21354) &&                                      // Has no Snowball Resistant aura
                unitTarget->ToPlayer()->IsInSameRaidWith(spell->m_caster->ToPlayer()))     // Is grouped with target
            {
                unitTarget->CastSpell(unitTarget, 21167, true);
            }
        }
        return false;
    }
};

struct spell_item_hourglass_sand : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        if (spell->m_casterUnit)
            spell->m_casterUnit->RemoveAurasDueToSpell(23170); // Brood Affliction: Bronze
        return false;
    }
};

struct spell_item_gift_of_life : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        if (spell->m_casterUnit)
        {
            int32 LifegivingGemHealthMod = int32(spell->m_casterUnit->GetMaxHealth() * 0.15f);
            spell->m_casterUnit->CastCustomSpell(spell->m_casterUnit, 23782, LifegivingGemHealthMod, {}, {}, true, nullptr);
        }
        return false;
    }
};

struct spell_item_friendship_bracelet : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && spell->m_casterUnit && unitTarget->HasAura(26898))
        {
            unitTarget->RemoveAurasDueToSpell(26898);        // Remove Heartbroken
            unitTarget->CastSpell(unitTarget, 26921, true);  // Create Bracelet
            spell->m_casterUnit->CastSpell(spell->m_casterUnit, 26664, true);      // Cast The Power of Friendship
        }
        return false;
    }
};

struct spell_item_cupid_dart : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && spell->m_caster && unitTarget->IsPlayer())
        {
            if (!unitTarget->GetMiniPet())
                unitTarget->CastSpell(unitTarget, 27570, true);
        }
        return false;
    }
};

struct spell_item_bag_of_candies : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        if (spell->m_casterUnit)
        {
            uint32 spellId = PickRandomValue(26668, 26670, 26671, 26672, 26673, 26674, 26675, 26676);
            spell->m_casterUnit->CastSpell(spell->m_casterUnit, spellId, true);
        }
        return false;
    }
};

struct spell_item_hallows_end_treat : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        if (!spell->m_casterUnit)
            return false;

        uint32 spellId = PickRandomValue(24924, 24925, 24926, 24927);
        spell->m_casterUnit->CastSpell(spell->m_casterUnit, spellId, true);
        return false;
    }
};

struct spell_item_mistletoe : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget)
            return false;

        unitTarget->HandleEmote(EMOTE_ONESHOT_CHEER);
        return false;
    }
};

struct spell_item_heroes_tribute : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        if (spell->m_caster->GetTypeId() != TYPEID_PLAYER)
            return false;

        uint8 race = spell->m_casterUnit->GetRace();
        uint32 spellId = 0;

        switch (spell->m_spellInfo->Id)
        {
            case 24194:
                switch (race)
                {
                    case RACE_HUMAN:
                    case RACE_HIGH_ELF:
                        spellId = 24105;
                        break;
                    case RACE_DWARF:
                        spellId = 24107;
                        break;
                    case RACE_NIGHTELF:
                        spellId = 24108;
                        break;
                    case RACE_GNOME:
                        spellId = 24106;
                        break;
                }
                break;
            case 24195:
                switch (race)
                {
                    case RACE_ORC:
                    case RACE_GOBLIN:
                        spellId = 24104;
                        break;
                    case RACE_UNDEAD:
                        spellId = 24103;
                        break;
                    case RACE_TAUREN:
                        spellId = 24102;
                        break;
                    case RACE_TROLL:
                        spellId = 24101;
                        break;
                }
                break;
        }

        if (spellId)
            spell->m_casterUnit->CastSpell(spell->m_casterUnit, spellId, true);

        return false;
    }
};

struct spell_item_ashbringer_call : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        if (!spell->m_caster || !spell->m_caster->IsPlayer())
            return false;
        uint32 ashbringerSound = PickRandomValue(8906,8907,8908,8920,8921,8922,8923,8924,8925,8926,8927,8928);
        spell->m_caster->PlayDirectSound(ashbringerSound, spell->m_caster->ToPlayer());
        return false;
    }
};

struct spell_item_unstable_power_remove_stack : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        unitTarget->RemoveAuraHolderFromStack(24659);
        return false;
    }
};

struct spell_item_persistent_shield_trigger : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        // can be used for different aura triggering, so select by aura
        if (!spell->m_triggeredByAuraSpell || !unitTarget)
            return false;

        switch (spell->m_triggeredByAuraSpell->Id)
        {
            case 26467:                         // Persistent Shield
                spell->m_caster->CastCustomSpell(unitTarget, 26470, (int32)spell->damage, {}, {}, true);
                break;
            default:
                sLog.Out(LOG_BASIC, LOG_LVL_ERROR, "EffectDummy: Non-handled case for spell 13567 for triggered aura %u", spell->m_triggeredByAuraSpell->Id);
                break;
        }
        return false;
    }
};

struct spell_item_crystal_prison : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || !unitTarget->IsAlive() || unitTarget->GetTypeId() != TYPEID_UNIT || ((Creature*)unitTarget)->IsPet())
            return false;

        Creature* creatureTarget = (Creature*)unitTarget;
        if (creatureTarget->IsPet())
            return false;

        GameObject* pGameObj = new GameObject;

        Map* map = creatureTarget->GetMap();

        // create before death for get proper coordinates
        if (!pGameObj->Create(map->GenerateLocalLowGuid(HIGHGUID_GAMEOBJECT), 179644, map,
                              creatureTarget->GetPositionX(), creatureTarget->GetPositionY(), creatureTarget->GetPositionZ(),
                              creatureTarget->GetOrientation(), 0.0f, 0.0f, 0.0f, 0.0f, GO_ANIMPROGRESS_DEFAULT, GO_STATE_READY))
        {
            delete pGameObj;
            return false;
        }

        pGameObj->SetRespawnTime(creatureTarget->GetRespawnTime() - time(nullptr));
        pGameObj->SetOwnerGuid(spell->m_caster->GetObjectGuid());
        //Pose un soucis(Maxinus)
        // pGameObj->SetUInt32Value(GAMEOBJECT_LEVEL, spell->m_caster->GetLevel());
        pGameObj->SetSpellId(spell->m_spellInfo->Id);
        pGameObj->SetWorldMask(spell->m_caster->GetWorldMask());

        creatureTarget->ForcedDespawn();

        sLog.Out(LOG_BASIC, LOG_LVL_DEBUG, "AddObject at SpellEfects.cpp EffectDummy");
        map->Add(pGameObj);

        pGameObj->SendObjectSpawnAnim();

        return false;
    }
};

struct spell_item_symbol_of_life : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || unitTarget->GetTypeId() != TYPEID_UNIT)
            return false;

        ((Creature*)unitTarget)->SetDeathState(JUST_ALIVED);
        return false;
    }
};

struct spell_item_polly_eats_ecac : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget || !unitTarget->IsCreature())
            return false;

        // Summon Polly Jr.
        unitTarget->CastSpell(unitTarget, 9998, true);
        static_cast<Creature*>(unitTarget)->ForcedDespawn(100);
        return false;
    }
};

struct spell_item_explosive_sheep : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* pOwner = spell->m_casterUnit ? spell->m_casterUnit->GetCharmerOrOwner() : nullptr;
        if (pOwner && pOwner->GetTypeId() == TYPEID_PLAYER)
        {
            uint32 spellid = spell->m_casterUnit->GetUInt32Value(UNIT_CREATED_BY_SPELL);
            SpellEntry const* spellInfo = sSpellMgr.GetSpellEntry(spellid);
            if (spellInfo)
                pOwner->AddCooldown(spellInfo);
        }
        return false;
    }
};

struct spell_item_winter_veil_minipet : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        if (Player* player = spell->m_caster->ToPlayer())
        {
            /* Set which npc entry should we check later to see if we should despawn the pet
               or just summon a new one */
            uint32 entryToCheck;
            switch (spell->m_spellInfo->Id) {
                case 26532: // Green Helper
                    entryToCheck = 15698;
                    break;
                case 26541: // Red Helper
                    entryToCheck = 15705;
                    break;
                case 26469: // Tiny Snowman
                    entryToCheck = 15710;
                    break;
                case 26528: // Winter Reindeer
                    entryToCheck = 15706;
                    break;
                default:
                    return false;
            }
            // Remove minipet without consuming a snowball (only if it's the same pet)
            if (player->GetMiniPet() && player->GetMiniPet()->GetEntry() == entryToCheck)
            {
                player->RemoveMiniPet();
                return false;
            }
        }
        return true;
    }
};

struct spell_item_dark_iron_mug : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget->HasAura(14823) || unitTarget->GetEntry() == 14871)
            return false;

        if (spell->GetOriginalCasterGuid() && spell->GetOriginalCasterGuid().IsGameObject())
        {
            if (GameObject* pMug = unitTarget->GetMap()->GetGameObject(spell->GetOriginalCasterGuid()))
            {
                float fX, fY, fZ;
                pMug->GetContactPoint(unitTarget, fX, fY, fZ);
                unitTarget->GetMotionMaster()->MovePoint(1, fX, fY, fZ, MOVE_WALK_MODE);
                spell->m_caster->SummonGameObject(165738, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 30000);
            }
        }
        return false;
    }
};

struct spell_item_attract_jubjub : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (GameObject* pMug = spell->m_caster->FindNearestGameObject(165578, 3.0f))
        {
            float fX, fY, fZ;
            pMug->GetContactPoint(unitTarget, fX, fY, fZ);
            unitTarget->GetMotionMaster()->MovePoint(1, fX, fY, fZ, MOVE_WALK_MODE);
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
    Add("spell_item_universal_remote", &NewSpellEffectScript<spell_item_universal_remote>);
    Add("spell_item_shrink_ray", &NewSpellEffectScript<spell_item_shrink_ray>);
    Add("spell_item_mind_control_cap", &NewSpellEffectScript<spell_item_mind_control_cap>);
    Add("spell_item_six_demon_bag", &NewSpellEffectScript<spell_item_six_demon_bag>);
    Add("spell_item_destroy_rocket_boots", &NewSpellEffectScript<spell_item_destroy_rocket_boots>);
    Add("spell_item_bending_shinbone", &NewSpellEffectScript<spell_item_bending_shinbone>);
    Add("spell_item_piccolo_dance", &NewSpellEffectScript<spell_item_piccolo_dance>);
    Add("spell_item_snowball_knockdown", &NewSpellEffectScript<spell_item_snowball_knockdown>);
    Add("spell_item_hourglass_sand", &NewSpellEffectScript<spell_item_hourglass_sand>);
    Add("spell_item_gift_of_life", &NewSpellEffectScript<spell_item_gift_of_life>);
    Add("spell_item_friendship_bracelet", &NewSpellEffectScript<spell_item_friendship_bracelet>);
    Add("spell_item_cupid_dart", &NewSpellEffectScript<spell_item_cupid_dart>);
    Add("spell_item_bag_of_candies", &NewSpellEffectScript<spell_item_bag_of_candies>);
    Add("spell_item_hallows_end_treat", &NewSpellEffectScript<spell_item_hallows_end_treat>);
    Add("spell_item_mistletoe", &NewSpellEffectScript<spell_item_mistletoe>);
    Add("spell_item_heroes_tribute", &NewSpellEffectScript<spell_item_heroes_tribute>);
    Add("spell_item_ashbringer_call", &NewSpellEffectScript<spell_item_ashbringer_call>);
    Add("spell_item_unstable_power_remove_stack", &NewSpellEffectScript<spell_item_unstable_power_remove_stack>);
    Add("spell_item_persistent_shield_trigger", &NewSpellEffectScript<spell_item_persistent_shield_trigger>);
    Add("spell_item_crystal_prison", &NewSpellEffectScript<spell_item_crystal_prison>);
    Add("spell_item_symbol_of_life", &NewSpellEffectScript<spell_item_symbol_of_life>);
    Add("spell_item_polly_eats_ecac", &NewSpellEffectScript<spell_item_polly_eats_ecac>);
    Add("spell_item_explosive_sheep", &NewSpellEffectScript<spell_item_explosive_sheep>);
    Add("spell_item_winter_veil_minipet", &NewSpellEffectScript<spell_item_winter_veil_minipet>);
    Add("spell_item_dark_iron_mug", &NewSpellEffectScript<spell_item_dark_iron_mug>);
    Add("spell_item_attract_jubjub", &NewSpellEffectScript<spell_item_attract_jubjub>);
}
}
