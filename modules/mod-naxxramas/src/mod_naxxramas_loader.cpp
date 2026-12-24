// SPDX-License-Identifier: GPL-2.0-or-later
// Naxxramas's scripts, registered from the module.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"
#include "ScriptObjects.h"
#include "Spell.h"
#include "SpellAuras.h"
#include "Mcm/McmHooks.h"

namespace mod_naxxramas
{
    void AddSC_naxxramas_crypt_guards();
    void AddSC_naxxramas_faerlina_rp();
    void AddSC_naxxramas_plague_cloud();
    void AddSC_naxxramas_shadow_fissure();
    void AddSC_naxxramas_spirits_slimes();
    void AddSC_naxxramas_zombie_chow();
    void AddSC_naxxramas_gargoyles_warriors();
    void AddSC_naxxramas_maggots();
    void AddSC_naxxramas_grobbulus();
    void AddSC_naxxramas_faerlina();
    void AddSC_naxxramas_omarion();
    void AddSC_boss_anubrekhan();
    void AddSC_boss_four_horsemen();
    void AddSC_boss_faerlina();
    void AddSC_boss_gluth();
    void AddSC_boss_gothik();
    void AddSC_boss_kelthuzad();
    void AddSC_boss_loatheb();
    void AddSC_boss_maexxna();
    void AddSC_boss_noth();
    void AddSC_boss_heigan();
    void AddSC_boss_patchwerk();
    void AddSC_boss_grobbulus();
    void AddSC_boss_thaddius();
    void AddSC_boss_razuvious();
    void AddSC_boss_sapphiron();
    void AddSC_instance_naxxramas();
}

namespace
{
class NaxxramasChestSeams : public WorldScript
{
public:
    NaxxramasChestSeams() : WorldScript("mod-naxxramas_NaxxramasChestSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_GO_LOOT_SNAPSHOT:
            {
                if (args->size < sizeof(McmHookGoLootSnapshot))
                    return false;
                auto* h = static_cast<McmHookGoLootSnapshot*>(const_cast<McmHookArgs*>(args));
                // Four Horsemen Chest: only the players in the map at its spawn may loot it
                if (h->entry == 181366)
                    h->snapshot = 1;
                return true;
            }
        }
        return false;
    }
};
}

namespace
{
// Periodic damage that rolls its resists like a direct spell (video and log proof), not at a tenth of the chance.
class NaxxramasResists : public WorldScript
{
public:
    NaxxramasResists() : WorldScript("mod-naxxramas_NaxxramasResists") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_DOT_FULL_RESIST || args->size < sizeof(McmHookDotFullResist))
            return false;
        auto* h = static_cast<McmHookDotFullResist*>(const_cast<McmHookArgs*>(args));
        switch (h->spell_id)
        {
            case 28531:     // Sapphiron's Frost Aura
            case 28882:     // Mograine's Righteous Fire
                h->full_resist = 1;
                break;
        }
        return true;
    }
};
}

namespace
{
// Loatheb's Corrupted Mind: a healer under it (class script 4327) cannot cast a heal, dispel or shield.
class NaxxramasCorruptedMind : public WorldScript
{
public:
    NaxxramasCorruptedMind() : WorldScript("mod-naxxramas_NaxxramasCorruptedMind") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args || id != MCM_HOOK_SPELL_CHECK_CAST || args->size < sizeof(McmHookSpellCheckCast))
            return false;
        auto* h = static_cast<McmHookSpellCheckCast*>(const_cast<McmHookArgs*>(args));
        Spell* spell = static_cast<Spell*>(h->spell);
        SpellEntry const* info = spell->m_spellInfo;
        if (!spell->m_casterUnit ||
            (info->SpellFamilyName != SPELLFAMILY_DRUID && info->SpellFamilyName != SPELLFAMILY_PRIEST &&
             info->SpellFamilyName != SPELLFAMILY_SHAMAN && info->SpellFamilyName != SPELLFAMILY_PALADIN))
            return false;
        if (!info->IsHealSpell() &&
            !info->IsDispel() && // there is nothing to purge on Loatheb, whoever the target is
            !info->IsFitToFamily<SPELLFAMILY_PALADIN, CF_PALADIN_HOLY_SHOCK>() &&
            !info->IsFitToFamily<SPELLFAMILY_PRIEST, CF_PRIEST_HOLY_NOVA1>() && // the cast spell is the damage part, the heal is triggered
            !info->IsFitToFamily<SPELLFAMILY_PRIEST, CF_PRIEST_POWER_WORD_SHIELD>())
            return false;
        for (Aura const* aura : spell->m_casterUnit->GetAurasByType(SPELL_AURA_OVERRIDE_CLASS_SCRIPTS))
        {
            if (aura->GetModifier()->m_miscvalue == 4327)
            {
                h->result = SPELL_FAILED_FIZZLE;
                return true;
            }
        }
        return false;
    }
};
}

namespace mod_naxxramas
{
    void AddSC_spell_effects();
void AddSC_mod_naxxramas_periodic_auras();
}

namespace mod_naxxramas
{
void AddSC_mod_naxxramas_apply_auras();
}

namespace mod_naxxramas
{
void AddSC_mod_naxxramas_aura_seams();
}

void Addmod_naxxramasScripts()
{
    // conf/mod-naxxramas.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-naxxramas.Enable", true))
    {
        sLog.outString("[mod-naxxramas] disabled by mod-naxxramas.Enable -- no script registered");
        return;
    }
    mod_naxxramas::AddSC_spell_effects();
    mod_naxxramas::AddSC_mod_naxxramas_apply_auras();
    mod_naxxramas::AddSC_mod_naxxramas_periodic_auras();
    if (ModuleCppEnabled("mod-naxxramas"))
    {
        mod_naxxramas::AddSC_naxxramas_crypt_guards();
        mod_naxxramas::AddSC_naxxramas_faerlina_rp();
        mod_naxxramas::AddSC_naxxramas_plague_cloud();
        mod_naxxramas::AddSC_naxxramas_shadow_fissure();
        mod_naxxramas::AddSC_naxxramas_spirits_slimes();
        mod_naxxramas::AddSC_naxxramas_zombie_chow();
        mod_naxxramas::AddSC_naxxramas_gargoyles_warriors();
        mod_naxxramas::AddSC_naxxramas_maggots();
        mod_naxxramas::AddSC_naxxramas_grobbulus();
        mod_naxxramas::AddSC_naxxramas_faerlina();
        mod_naxxramas::AddSC_naxxramas_omarion();
        mod_naxxramas::AddSC_boss_anubrekhan();
        mod_naxxramas::AddSC_boss_four_horsemen();
    }
    mod_naxxramas::AddSC_boss_faerlina();
    mod_naxxramas::AddSC_boss_gluth();
    if (ModuleCppEnabled("mod-naxxramas"))
    {
        mod_naxxramas::AddSC_boss_gothik();
    }
    mod_naxxramas::AddSC_boss_kelthuzad();
    mod_naxxramas::AddSC_boss_loatheb();
    mod_naxxramas::AddSC_boss_maexxna();
    mod_naxxramas::AddSC_boss_noth();
    mod_naxxramas::AddSC_boss_heigan();
    if (ModuleCppEnabled("mod-naxxramas"))
    {
        mod_naxxramas::AddSC_boss_patchwerk();
    }
    mod_naxxramas::AddSC_boss_grobbulus();
    mod_naxxramas::AddSC_boss_thaddius();
    if (ModuleCppEnabled("mod-naxxramas"))
    {
        mod_naxxramas::AddSC_boss_razuvious();
    }
    mod_naxxramas::AddSC_boss_sapphiron();
    mod_naxxramas::AddSC_instance_naxxramas();
    McmWantHook(MCM_HOOK_GO_LOOT_SNAPSHOT);
    new NaxxramasChestSeams();
    // the rows cast these spells too, so this does not follow the C++ switch
    McmWantHook(MCM_HOOK_DOT_FULL_RESIST);
    new NaxxramasResists();
    McmWantHook(MCM_HOOK_SPELL_CHECK_CAST);
    new NaxxramasCorruptedMind();
    sLog.outString("[mod-naxxramas] Naxxramas's scripts registered from the module");
    mod_naxxramas::AddSC_mod_naxxramas_aura_seams();
}
