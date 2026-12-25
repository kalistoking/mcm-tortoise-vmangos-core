// SPDX-License-Identifier: GPL-2.0-or-later
// Shaman class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "Totem.h"
#include "Item.h"

namespace mod_spells_shaman
{
namespace
{
class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-shaman_ClassRules") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_TOTEM_SPELL_HIT:
            {
                if (args->size < sizeof(McmHookTotemSpellHit))
                    return false;
                auto* h = static_cast<McmHookTotemSpellHit*>(const_cast<McmHookArgs*>(args));
                // a shaman's fire totem hits with its owner's bonus
                Unit* totem = static_cast<Unit*>(h->totem);
                Player* owner = static_cast<Player*>(h->owner);
                SpellEntry const* spell = static_cast<SpellEntry const*>(h->spell_info);
                if (owner->GetClass() == CLASS_SHAMAN &&
                    static_cast<Unit*>(owner->GetTotem(TOTEM_SLOT_FIRE)) == totem &&
                    (spell->GetSpellSchoolMask() & SPELL_SCHOOL_MASK_FIRE) &&
                    spell->HasEffect(SPELL_EFFECT_SCHOOL_DAMAGE))
                    h->bonus += int32(owner->m_modSpellHitChance);
                return true;
            }
            case MCM_HOOK_TOTEM_SPELL_CRIT:
            {
                if (args->size < sizeof(McmHookTotemSpellCrit))
                    return false;
                auto* h = static_cast<McmHookTotemSpellCrit*>(const_cast<McmHookArgs*>(args));
                // a shaman's fire totem crits with its owner's chance
                Unit* totem = static_cast<Unit*>(h->totem);
                Player* owner = static_cast<Player*>(h->owner);
                SpellEntry const* spell = static_cast<SpellEntry const*>(h->spell_info);
                if (owner->GetClass() == CLASS_SHAMAN &&
                    static_cast<Unit*>(owner->GetTotem(TOTEM_SLOT_FIRE)) == totem &&
                    (spell->GetSpellSchoolMask() & SPELL_SCHOOL_MASK_FIRE) &&
                    spell->HasEffect(SPELL_EFFECT_SCHOOL_DAMAGE))
                    h->chance = owner->GetSpellCritPercent(GetFirstSchoolInMask(SpellSchoolMask(h->school_mask)));
                return true;
            }
            case MCM_HOOK_ENCHANT_TOTEM:
            {
                if (args->size < sizeof(McmHookEnchantTotem))
                    return false;
                auto* h = static_cast<McmHookEnchantTotem*>(const_cast<McmHookArgs*>(args));
                // Rockbiter Weapon
                Player* player = static_cast<Player*>(h->player);
                if (player->GetClass() != CLASS_SHAMAN)
                    return true;
                Item* item = static_cast<Item*>(h->item);
                float const addValue = float(h->amount * item->GetProto()->Delay / 1000.0f);
                if (item->GetSlot() == EQUIPMENT_SLOT_MAINHAND)
                    player->HandleStatModifier(UNIT_MOD_DAMAGE_MAINHAND, TOTAL_VALUE, addValue, h->apply != 0);
                else if (item->GetSlot() == EQUIPMENT_SLOT_OFFHAND)
                    player->HandleStatModifier(UNIT_MOD_DAMAGE_OFFHAND, TOTAL_VALUE, addValue, h->apply != 0);
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_shaman_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_TOTEM_SPELL_HIT);
    McmWantHook(MCM_HOOK_TOTEM_SPELL_CRIT);
    McmWantHook(MCM_HOOK_ENCHANT_TOTEM);
}
}
