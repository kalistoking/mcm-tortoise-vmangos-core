// SPDX-License-Identifier: GPL-2.0-or-later
// Mage class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "SpellAuraDefines.h"
#include "SpellEntry.h"
#include "Player.h"
#include "Spell.h"

namespace mod_spells_mage
{
namespace
{
// exclusivity groups (McmHookSpellClassTraits::group)
constexpr uint32 GROUP_MAGE_ARMOR = 9;
constexpr uint32 GROUP_POLYMORPH = 11;

// What the generic spell code is to do for this class's spells (SpellClassTraits, SpellDefines.h).
void SpellTraits(McmHookSpellClassTraits& h)
{
    SpellEntry const& spell = *static_cast<SpellEntry const*>(h.spell_info);
    if (spell.SpellFamilyName != SPELLFAMILY_MAGE)
        return;

    // the Arcane Missiles channel: its caster-targeted aura goes to the unit the cast was aimed at
    if (spell.IsFitToFamilyMask<CF_MAGE_ARCANE_MISSILES_CHANNEL>())
        h.traits |= SPELL_CLASS_CHANNEL_AT_UNIT_TARGET;

    // Arcane Missiles and Blizzard triggers proc although an aura casts them
    if (spell.IsFitToFamilyMask(uint64(0x0000000000200080)))
        h.traits |= SPELL_CLASS_CAN_TRIGGER_PROCS;

    // exactly these flags: some spells (Polymorph...) have every bit set
    if (spell.SpellFamilyFlags == uint64(0x40800))
        h.traits |= SPELL_CLASS_PROCS_AS_DAMAGE;

    // Ignite's damage comes from damage that had the bonuses already
    if (spell.IsFitToFamilyMask<CF_MAGE_IGNITE>())
        h.traits |= SPELL_CLASS_NO_DONE_BONUS;

    // the armors: family flags 18 (Molten), 25 (Frost/Ice), 28 (Mage)
    if (spell.SpellFamilyFlags & uint64(0x12000000))
    {
        h.group = GROUP_MAGE_ARMOR;
        h.group_rules = EXCLUSIVE_GROUP_ONE_PER_TARGET;
    }
    else if (spell.EffectApplyAuraName[EFFECT_INDEX_0] == SPELL_AURA_MOD_CONFUSE && spell.PreventionType == SPELL_PREVENTION_TYPE_SILENCE)
    {
        // Polymorph: one on a target, one out per mage, and the sheep counts as polymorphed
        h.group = GROUP_POLYMORPH;
        h.group_rules = EXCLUSIVE_GROUP_ONE_PER_TARGET | EXCLUSIVE_GROUP_SINGLE_TARGET | EXCLUSIVE_GROUP_TRANSFORM_IS_POLYMORPH;
    }
}

class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-mage_ClassRules") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_SPELL_CLASS_TRAITS:
            {
                if (args->size < sizeof(McmHookSpellClassTraits))
                    return false;
                SpellTraits(*static_cast<McmHookSpellClassTraits*>(const_cast<McmHookArgs*>(args)));
                return true;
            }
            case MCM_HOOK_TRANS_DOOR_CHECK:
            {
                if (args->size < sizeof(McmHookTransDoorCheck))
                    return false;
                auto* h = static_cast<McmHookTransDoorCheck*>(const_cast<McmHookArgs*>(args));
                // mages cannot open portals in battlegrounds
                Unit* caster = static_cast<Unit*>(h->caster);
                SpellEntry const* spell = static_cast<SpellEntry const*>(h->spell_info);
                if (caster->IsPlayer() && caster->GetClass() == CLASS_MAGE && !(spell->Traits & SPELL_TRAIT_BATTLEGROUND_PORTAL) &&
                    static_cast<Player*>(caster)->InBattleGround())
                {
                    h->refuse = 1;
                    h->result = SPELL_FAILED_NOT_HERE;
                }
                return true;
            }
            case MCM_HOOK_WAND_USER:
            {
                if (args->size < sizeof(McmHookWandUser))
                    return false;
                auto* h = static_cast<McmHookWandUser*>(const_cast<McmHookArgs*>(args));
                // Mages fight with wands
                if (static_cast<Unit*>(h->unit)->GetClass() == CLASS_MAGE)
                    h->answer = 1;
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_mage_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_SPELL_CLASS_TRAITS);
    McmWantHook(MCM_HOOK_TRANS_DOOR_CHECK);
    McmWantHook(MCM_HOOK_WAND_USER);
}
}
