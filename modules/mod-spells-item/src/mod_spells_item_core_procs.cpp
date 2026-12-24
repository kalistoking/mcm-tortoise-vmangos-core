// SPDX-License-Identifier: GPL-2.0-or-later
// Item procs that need more than the spell data.
#include "mod_spells_item.h"
#include "Spells/Spell.h"

namespace mod_spells_item
{
namespace
{
// The item whose aura procs, when the owner is a player who still has it.
Item* ProcCastItem(Unit* owner, Aura* aura)
{
    Player* player = owner->ToPlayer();
    return player && aura->GetCastItemGuid() ? player->GetItemByGuid(aura->GetCastItemGuid()) : nullptr;
}

// a spell that gains from spell power
bool UsesSpellPower(SpellEntry const* spell)
{
    for (float coefficient : spell->EffectBonusCoefficient)
        if (coefficient > 0)
            return true;
    return false;
}

// Zandalarian Hero Charm
struct spell_item_unstable_power_charm : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        Unit* target = aura->GetTarget();
        if (!apply)
            target->RemoveAurasDueToSpell(24659);
        else if (Unit* caster = aura->GetCaster())
            caster->CastSpell(target, 24659, true, nullptr, nullptr, aura->GetCasterGuid());
        return true;
    }

    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit*, uint32, int32, Aura* aura, SpellEntry const* procSpell, uint32, uint32, uint32) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_DUMMY)
            return {};

        // Holy Nova both heals and damages, so it must not use two charges
        if (procSpell && !procSpell->IsFitToFamilyMask<CF_PRIEST_HOLY_NOVA1>() && UsesSpellPower(procSpell))
            owner->RemoveAuraHolderFromStack(24659);
        return SPELL_AURA_PROC_OK;
    }
};

struct spell_item_restless_strength_charm : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        Unit* target = aura->GetTarget();
        if (!apply)
            target->RemoveAurasDueToSpell(24662);
        else if (Unit* caster = aura->GetCaster())
            caster->CastSpell(target, 24662, true, nullptr, nullptr, aura->GetCasterGuid());
        return true;
    }

    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit*, uint32, int32, Aura* aura, SpellEntry const*, uint32, uint32, uint32) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_DUMMY)
            return {};

        owner->RemoveAuraHolderFromStack(24662);
        return SPELL_AURA_PROC_OK;
    }
};

struct spell_item_zandalarian_unstable_power : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit*, uint32, int32, Aura* aura, SpellEntry const* procSpell, uint32, uint32, uint32) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_MOD_DAMAGE_DONE)
            return {};

        // the aura school mask must match the spell school; melee hits and spells that are neither
        // direct damage, healing, periodic damage nor a damage or healing totem use no charge
        if (!procSpell || !(GetSchoolMask(procSpell->School) & aura->GetModifier()->m_miscvalue))
            return SPELL_AURA_PROC_FAILED;

        if (!procSpell->IsDirectDamageSpell() &&
                !procSpell->IsHealSpell() &&
                !procSpell->HasAura(SPELL_AURA_PERIODIC_DAMAGE) &&
                !procSpell->HasAura(SPELL_AURA_PERIODIC_LEECH) &&
                !procSpell->HasAura(SPELL_AURA_PERIODIC_HEALTH_FUNNEL) &&
                !(procSpell->SpellVisual == 319 && procSpell->SpellIconID == 1647) && // Healing Stream Totem
                !(procSpell->SpellVisual == 221 && procSpell->SpellIconID == 680) &&  // Searing Totem
                !(procSpell->SpellVisual == 369 && procSpell->SpellIconID == 37) &&   // Magma Totem
                !(procSpell->SpellVisual == 221 && procSpell->SpellIconID == 33))     // Fire Nova Totem
            return SPELL_AURA_PROC_FAILED;

        owner->RemoveAuraHolderFromStack(24659);
        return SPELL_AURA_PROC_OK;
    }
};

// Justice Bearer's Pauldrons
struct spell_item_obsidian_armor : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit*, uint32, int32, Aura* aura, SpellEntry const* procSpell, uint32, uint32, uint32 cooldown) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_DUMMY)
            return {};

        if (!procSpell)
            return SPELL_AURA_PROC_FAILED;

        uint32 triggerSpellId = 0;
        switch (GetFirstSchoolInMask(procSpell->GetSpellSchoolMask()))
        {
            case SPELL_SCHOOL_HOLY: triggerSpellId = 27536; break;
            case SPELL_SCHOOL_FIRE: triggerSpellId = 27533; break;
            case SPELL_SCHOOL_NATURE: triggerSpellId = 27538; break;
            case SPELL_SCHOOL_FROST: triggerSpellId = 27534; break;
            case SPELL_SCHOOL_SHADOW: triggerSpellId = 27535; break;
            case SPELL_SCHOOL_ARCANE: triggerSpellId = 27540; break;
            default: return SPELL_AURA_PROC_FAILED;
        }

        int32 basepoints[MAX_EFFECT_INDEX] = {0, 0, 0};
        return owner->TriggerProccedSpell(owner, basepoints, triggerSpellId, ProcCastItem(owner, aura), aura, cooldown);
    }
};

// Frostfire Regalia
struct spell_item_adaptive_warding : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit*, uint32, int32, Aura* aura, SpellEntry const* procSpell, uint32, uint32, uint32 cooldown) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_DUMMY)
            return {};

        if (!procSpell)
            return SPELL_AURA_PROC_FAILED;

        bool mageArmor = false;
        for (Aura const* regen : owner->GetAurasByType(SPELL_AURA_MOD_MANA_REGEN_INTERRUPT))
            if (regen->GetSpellProto()->IsFitToFamily<SPELLFAMILY_MAGE, CF_MAGE_MAGE_ARMOR>())
                mageArmor = true;
        if (!mageArmor)
            return SPELL_AURA_PROC_FAILED;

        uint32 triggerSpellId = 0;
        switch (GetFirstSchoolInMask(procSpell->GetSpellSchoolMask()))
        {
            case SPELL_SCHOOL_FIRE: triggerSpellId = 28765; break;
            case SPELL_SCHOOL_NATURE: triggerSpellId = 28768; break;
            case SPELL_SCHOOL_FROST: triggerSpellId = 28766; break;
            case SPELL_SCHOOL_SHADOW: triggerSpellId = 28769; break;
            case SPELL_SCHOOL_ARCANE: triggerSpellId = 28770; break;
            default: return SPELL_AURA_PROC_FAILED;
        }

        int32 basepoints[MAX_EFFECT_INDEX] = {0, 0, 0};
        return owner->TriggerProccedSpell(owner, basepoints, triggerSpellId, ProcCastItem(owner, aura), aura, cooldown);
    }
};

struct spell_item_mana_drain_trigger : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit* victim, uint32, int32, Aura* aura, SpellEntry const*, uint32, uint32, uint32) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_PROC_TRIGGER_SPELL)
            return {};

        Item* castItem = ProcCastItem(owner, aura);
        if (owner->IsAlive())
            owner->CastSpell(owner, 29471, true, castItem, aura);
        if (victim && victim->IsAlive())
            owner->CastSpell(victim, 27526, true, castItem, aura);
        return SPELL_AURA_PROC_OK;
    }
};

struct spell_item_deadly_swiftness : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit*, uint32, int32, Aura* aura, SpellEntry const*, uint32, uint32, uint32 cooldown) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_PROC_TRIGGER_SPELL)
            return {};

        int32 basepoints[MAX_EFFECT_INDEX] = {0, 0, 0};
        return owner->TriggerProccedSpell(owner, basepoints, 22588u, ProcCastItem(owner, aura), aura, cooldown);
    }
};

struct spell_item_talisman_of_ascendance : public AuraScript
{
    // the charges are not in the spell data
    void OnBeforeRealApply(Aura* aura, bool apply) override
    {
        if (apply)
            aura->GetHolder()->SetAuraCharges(6);
    }

    optional<SpellAuraProcResult> OnProc(Unit*, Unit*, uint32, int32, Aura* aura, SpellEntry const* procSpell, uint32, uint32, uint32) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_PROC_TRIGGER_SPELL)
            return {};

        if (procSpell && (procSpell->IsAreaOfEffectSpell() || procSpell->Effect[0] == SPELL_EFFECT_SCRIPT_EFFECT))
            return SPELL_AURA_PROC_FAILED;

        return {};
    }
};

struct spell_item_wolfshead_helm : public AuraScript
{
    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit*, uint32, int32, Aura* aura, SpellEntry const*, uint32, uint32, uint32) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_ADD_TARGET_TRIGGER)
            return {};

        SpellEntry const* auraSpell = aura->GetSpellProto();
        float const chance = auraSpell->EffectBasePoints[0] != -1 ? float(auraSpell->EffectBasePoints[0]) : 0.0f;
        if (!roll_chance_f(chance))
            return SPELL_AURA_PROC_FAILED;

        if (uint32 const triggerSpellId = auraSpell->EffectTriggerSpell[0])
            owner->CastSpell(owner, triggerSpellId, true, nullptr, aura);
        return SPELL_AURA_PROC_OK;
    }
};

struct spell_item_frosty_zap : public AuraScript
{
    optional<SpellProcEventTriggerCheck> OnCheckProc(Unit const*, Unit*, SpellAuraHolder* holder, SpellEntry const* procSpell, uint32, uint32 procExtra, WeaponAttackType, bool isVictim) override
    {
        SpellEntry const* auraSpell = holder->GetSpellProto();
        if (procSpell && !(procExtra & PROC_EX_CAST_END) && !isVictim &&
                procSpell->SpellFamilyName == auraSpell->SpellFamilyName &&
                procSpell->SpellFamilyFlags & auraSpell->EffectItemType[0])
            return SPELL_PROC_TRIGGER_OK;

        return {};
    }

    optional<SpellAuraProcResult> OnProc(Unit* owner, Unit*, uint32, int32, Aura* aura, SpellEntry const*, uint32, uint32, uint32) override
    {
        if (aura->GetModifier()->m_auraname != SPELL_AURA_ADD_TARGET_TRIGGER)
            return {};

        SpellEntry const* auraSpell = aura->GetSpellProto();
        float const chance = auraSpell->EffectBasePoints[0] != -1 ? float(auraSpell->EffectBasePoints[0]) : 0.0f;
        if (!roll_chance_f(chance))
            return SPELL_AURA_PROC_FAILED;

        if (uint32 const triggerSpellId = auraSpell->EffectTriggerSpell[0])
            owner->CastSpell(owner, triggerSpellId, true, nullptr, aura);
        return SPELL_AURA_PROC_OK;
    }
};

struct spell_item_wrath_of_cenarius : public AuraScript
{
    optional<SpellProcEventTriggerCheck> OnCheckProc(Unit const*, Unit*, SpellAuraHolder* holder, SpellEntry const* procSpell, uint32, uint32 procExtra, WeaponAttackType, bool) override
    {
        // every damaging paladin spell can set off Spell Blasting
        if (procSpell && !(procExtra & PROC_EX_CAST_END) && procSpell->SpellFamilyName == SPELLFAMILY_PALADIN &&
                (procSpell->IsDirectDamageSpell() || procSpell->HasAura(SPELL_AURA_PERIODIC_DAMAGE) ||
                 procSpell->HasAura(SPELL_AURA_PERIODIC_DAMAGE_PERCENT) || procSpell->HasAura(SPELL_AURA_PERIODIC_LEECH) ||
                 procSpell->HasAura(SPELL_AURA_PERIODIC_HEALTH_FUNNEL)))
            return roll_chance_u(holder->GetSpellProto()->procChance) ? SPELL_PROC_TRIGGER_OK : SPELL_PROC_TRIGGER_ROLL_FAILED;

        return {};
    }
};
}

void RegisterItemCoreProcs()
{
    RegisterAuraScript("spell_item_unstable_power_charm", &GetAuraScript<spell_item_unstable_power_charm>);
    RegisterAuraScript("spell_item_restless_strength_charm", &GetAuraScript<spell_item_restless_strength_charm>);
    RegisterAuraScript("spell_item_zandalarian_unstable_power", &GetAuraScript<spell_item_zandalarian_unstable_power>);
    RegisterAuraScript("spell_item_obsidian_armor", &GetAuraScript<spell_item_obsidian_armor>);
    RegisterAuraScript("spell_item_adaptive_warding", &GetAuraScript<spell_item_adaptive_warding>);
    RegisterAuraScript("spell_item_mana_drain_trigger", &GetAuraScript<spell_item_mana_drain_trigger>);
    RegisterAuraScript("spell_item_deadly_swiftness", &GetAuraScript<spell_item_deadly_swiftness>);
    RegisterAuraScript("spell_item_talisman_of_ascendance", &GetAuraScript<spell_item_talisman_of_ascendance>);
    RegisterAuraScript("spell_item_wolfshead_helm", &GetAuraScript<spell_item_wolfshead_helm>);
    RegisterAuraScript("spell_item_frosty_zap", &GetAuraScript<spell_item_frosty_zap>);
    RegisterAuraScript("spell_item_wrath_of_cenarius", &GetAuraScript<spell_item_wrath_of_cenarius>);
}
}
