// SPDX-License-Identifier: GPL-2.0-or-later
// Tortoise item spell scripts as a module for the MCM core: registration entry.
// The script bodies are in mod_spells_item_*.cpp, one file per item group.
#include "mod_spells_item.h"
#include "ScriptObjects.h"
#include "SpellEntry.h"
#include "Mcm/McmHooks.h"

namespace
{
class ItemStackSeams : public WorldScript
{
public:
    ItemStackSeams() : WorldScript("mod-spells-item_ItemStackSeams") {}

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
                auto* h = static_cast<McmHookSpellClassTraits*>(const_cast<McmHookArgs*>(args));
                // potions crit with a fixed chance and do not replace each other for having the same effects
                if (static_cast<SpellEntry const*>(h->spell_info)->SpellFamilyName == SPELLFAMILY_POTION)
                    h->traits |= SPELL_CLASS_FLAT_CRIT_CHANCE | SPELL_CLASS_NOT_EXCLUSIVE_BY_EFFECTS;
                return true;
            }
            case MCM_HOOK_SPELL_STACK:
            {
                if (args->size < sizeof(McmHookSpellStack))
                    return false;
                auto* h = static_cast<McmHookSpellStack*>(const_cast<McmHookArgs*>(args));
                auto const is = [h](uint32 a, uint32 b) { return (h->spell_id1 == a && h->spell_id2 == b) || (h->spell_id1 == b && h->spell_id2 == a); };
                // Dream Herald does not stack with Thunderfury
                if (is(48004, 21992) || is(48004, 27648))
                    h->result = 1;
                // Dreamshard Elixir and Greater Arcane Elixir, the nature protection potions and Elixir of Greater Nature Power
                else if (is(17539, 45427) || is(17546, 45988) || is(7254, 45988))
                    h->result = 0;
                return true;
            }
        }
        return false;
    }
};
}

namespace mod_spells_item
{
    void AddSC_spell_effects();
}

namespace
{
class EvilTwinSummon : public WorldScript
{
public:
    EvilTwinSummon() : WorldScript("mod-spells-item_EvilTwinSummon") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_SUMMON_PLAYER || args->size < sizeof(McmHookSummonPlayer))
            return false;
        auto* h = static_cast<McmHookSummonPlayer*>(const_cast<McmHookArgs*>(args));
        // Evil Twin: the offer never reaches the player, the summoner does not see that
        if (static_cast<Player*>(h->target)->HasAura(23445))
            h->refuse = 1;
        return true;
    }
};
}

// Tortoise spell_item.cpp:1505 (AddSC_item_spell_scripts)
namespace mod_spells_item
{
void AddSC_mod_spells_item_dummy_auras();
}

namespace mod_spells_item
{
void AddSC_mod_spells_item_periodic_auras();
}

namespace mod_spells_item
{
void AddSC_mod_spells_item_apply_auras();
}

namespace mod_spells_item
{
void AddSC_mod_spells_item_charge_auras();
}

namespace mod_spells_item
{
void AddSC_mod_spells_item_form_auras();
}

void Addmod_spells_itemScripts()
{
    using namespace mod_spells_item;
    // conf/mod-spells-item.conf: off, nothing is registered -- the core's own item spell scripts stay bound.
    if (!sConfig.GetBoolDefault("mod-spells-item.Enable", true))
    {
        sLog.outString("[mod-spells-item] disabled by mod-spells-item.Enable -- no script registered");
        return;
    }
    mod_spells_item::AddSC_spell_effects();
    // the core has no copy of this case, so it does not follow the C++ switch
    McmWantHook(MCM_HOOK_SUMMON_PLAYER);
    new EvilTwinSummon();
    mod_spells_item::AddSC_mod_spells_item_form_auras();
    mod_spells_item::AddSC_mod_spells_item_charge_auras();
    mod_spells_item::AddSC_mod_spells_item_apply_auras();
    mod_spells_item::AddSC_mod_spells_item_periodic_auras();
    mod_spells_item::AddSC_mod_spells_item_dummy_auras();
    RegisterItemProcsA();
    RegisterItemProcsB();
    RegisterItemGadgets();
    RegisterItemQuest();
    RegisterItemSummons();
    RegisterItemMisc();
    RegisterItemCoreProcs();
    McmWantHook(MCM_HOOK_SPELL_STACK);
    McmWantHook(MCM_HOOK_SPELL_CLASS_TRAITS);
    new ItemStackSeams();
    sLog.outString("[mod-spells-item] Tortoise item spell scripts registered from the module");
}
