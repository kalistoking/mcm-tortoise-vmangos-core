// SPDX-License-Identifier: GPL-2.0-or-later
// The exclusivity groups that belong to no class: food and drink, well fed buffs, flasks, tracking and the slows. The core
// asks for them only for a spell no class module put into a group.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "Config/Config.h"
#include "ScriptObjects.h"
#include "SpellAuraDefines.h"
#include "SpellEntry.h"
#include "SpellMgr.h"

namespace mod_spells_vanilla_rules
{
namespace
{
// McmHookSpellClassTraits::group
constexpr uint32 GROUP_TRACKER = 7;
constexpr uint32 GROUP_FLASK = 16;
constexpr uint32 GROUP_WELL_FED = 19;
constexpr uint32 GROUP_FOOD = 20;
constexpr uint32 GROUP_DRINK = 21;
constexpr uint32 GROUP_FOOD_AND_DRINK = 22;
constexpr uint32 GROUP_ATTACK_SLOW = 23;
constexpr uint32 GROUP_MOVEMENT_SLOW = 24;

constexpr uint64 Bit(uint32 group) { return uint64(1) << group; }

void OnePerTarget(McmHookSpellClassTraits& h, uint32 group, uint64 conflicts = 0, uint32 extraRules = 0)
{
    h.group = group;
    h.group_rules = EXCLUSIVE_GROUP_ONE_PER_TARGET | extraRules;
    h.group_conflicts = conflicts;                          // 0: only the group itself
}

// food and drink replace their own kind, and the spells that are both
void Food(McmHookSpellClassTraits& h) { OnePerTarget(h, GROUP_FOOD, Bit(GROUP_FOOD) | Bit(GROUP_FOOD_AND_DRINK)); }
void Drink(McmHookSpellClassTraits& h) { OnePerTarget(h, GROUP_DRINK, Bit(GROUP_DRINK) | Bit(GROUP_FOOD_AND_DRINK)); }
void FoodAndDrink(McmHookSpellClassTraits& h)
{
    OnePerTarget(h, GROUP_FOOD_AND_DRINK, Bit(GROUP_FOOD) | Bit(GROUP_DRINK) | Bit(GROUP_FOOD_AND_DRINK));
}

// the elixirs of the spell_elixir table that are flasks or food buffs
bool Elixir(McmHookSpellClassTraits& h, uint32 spellId)
{
    uint32 const mask = sSpellMgr.GetSpellElixirMask(spellId);
    if ((mask & ELIXIR_FLASK_MASK) == ELIXIR_FLASK_MASK)    // flasks must have all bits set
        OnePerTarget(h, GROUP_FLASK);
    else if (mask & ELIXIR_WELL_FED)
        OnePerTarget(h, GROUP_WELL_FED);
    else
        return false;
    return true;
}

void GeneralGroup(McmHookSpellClassTraits& h)
{
    SpellEntry const& spell = *static_cast<SpellEntry const*>(h.spell_info);
    if (spell.SpellFamilyName == SPELLFAMILY_GENERIC)
    {
        if (spell.HasAuraInterruptFlag(AURA_INTERRUPT_STANDING_CANCELS))
        {
            bool food = false;
            bool drink = false;
            for (uint32 aura : spell.EffectApplyAuraName)
            {
                if (aura == SPELL_AURA_MOD_REGEN || aura == SPELL_AURA_OBS_MOD_HEALTH)
                    food = true;
                else if (aura == SPELL_AURA_MOD_POWER_REGEN || aura == SPELL_AURA_OBS_MOD_MANA)
                    drink = true;
            }

            if (food && drink)
                return FoodAndDrink(h);
            if (food)
                return Food(h);
            if (drink)
                return Drink(h);
        }
        // Well Fed buffs (exclusive with each other, not with the food that gives them)
        else if (spell.AttributesEx2 & SPELL_ATTR_EX2_RETAIN_ITEM_CAST)
            return OnePerTarget(h, GROUP_WELL_FED);
    }
    else if (spell.SpellFamilyName == SPELLFAMILY_POTION)
    {
        Elixir(h, spell.Id);                                // a potion is nothing else
        return;
    }

    // tracking spells (without Well Fed and some others that are always allowed)
    if ((spell.HasAura(SPELL_AURA_TRACK_CREATURES) || spell.HasAura(SPELL_AURA_TRACK_RESOURCES) ||
            spell.HasAura(SPELL_AURA_TRACK_STEALTHED)) &&
            ((spell.AttributesEx & SPELL_ATTR_EX_NO_AUTOCAST_AI) || (spell.Attributes & SPELL_ATTR_ALLOW_WHILE_MOUNTED)))
        return OnePerTarget(h, GROUP_TRACKER);

    // elixirs can have different families, but potion most of course
    if (Elixir(h, spell.Id))
        return;

    // attack speed reduction
    if (spell.HasSingleAura(SPELL_AURA_MOD_MELEE_HASTE))
        for (uint8 i = 0; i < MAX_EFFECT_INDEX; ++i)
            if (AuraType(spell.EffectApplyAuraName[i]) == SPELL_AURA_MOD_MELEE_HASTE && spell.EffectBasePoints[i] < 0)
                return OnePerTarget(h, GROUP_ATTACK_SLOW, 0, EXCLUSIVE_GROUP_WEAKER_REFUSED);

    // movement speed reduction; dazes are not affected
    if (spell.HasSingleAura(SPELL_AURA_MOD_DECREASE_SPEED) && !(spell.AttributesEx & SPELL_ATTR_EX_PREVENTS_ANIM))
        return OnePerTarget(h, GROUP_MOVEMENT_SLOW, 0, EXCLUSIVE_GROUP_WEAKER_REFUSED);
}

class GeneralGroups : public WorldScript
{
public:
    GeneralGroups() : WorldScript("mod-spells-vanilla-rules_GeneralGroups") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_SPELL_GENERAL_GROUP || args->size < sizeof(McmHookSpellClassTraits))
            return false;
        GeneralGroup(*static_cast<McmHookSpellClassTraits*>(const_cast<McmHookArgs*>(args)));
        return true;
    }
};
}

void AddSC_general_groups()
{
    new GeneralGroups();
    McmWantHook(MCM_HOOK_SPELL_GENERAL_GROUP);
}
}

void Addmod_spells_vanilla_rulesScripts()
{
    if (!sConfig.GetBoolDefault("mod-spells-vanilla-rules.Enable", true))
        return;

    mod_spells_vanilla_rules::AddSC_general_groups();
}
