// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_naxxramas
{
namespace
{
// Kel'Thuzad: Frost Blast damage per tick
struct spell_kelthuzad_frost_blast_tick : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        Unit* target = aura->GetTriggerTarget();
        ObjectGuid const casterGuid = aura->GetSpellProto()->HasAttribute(SPELL_ATTR_WEARER_CASTS_PROC_TRIGGER) ? aura->GetTarget()->GetObjectGuid() : aura->GetCasterGuid();
        int32 damage = target->GetMaxHealth() * 21 / 100;
        target->CastCustomSpell(target, 29879, damage, {}, {}, true, nullptr, aura, casterGuid);
        spellInfo = nullptr;
    }
};

// Kel'Thuzad: Detonate Mana burns half
struct spell_kelthuzad_detonate_mana : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        Unit* target = aura->GetTriggerTarget();
        int32 burnt = int32(target->GetPower(POWER_MANA)) / 2;
        target->ModifyPower(POWER_MANA, -burnt);
        target->CastCustomSpell(target, 27820, burnt, {}, {}, true, nullptr, aura, target->GetObjectGuid());
        spellInfo = nullptr;
    }
};

// Stalagg and Feugen chain: a boss pulled too far is shocked
struct spell_thaddius_tesla_chain : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        // the chain is cast by the Tesla coil on its boss
        Unit* tesla = aura->GetCaster();
        Unit* target = aura->GetTarget();
        if (tesla && tesla->GetTypeId() == TYPEID_UNIT && !tesla->IsWithinDistInMap(target, 60.0f))
        {
            tesla->InterruptNonMeleeSpells(true);
            static_cast<Creature*>(tesla)->SetInCombatWithZone();
            // Stalagg Tesla Passive or Feugen Tesla Passive
            tesla->CastSpell(tesla, aura->GetId() == 28096 ? 28097 : 28109, true, nullptr, nullptr, target->GetObjectGuid());
        }
        spellInfo = nullptr;
    }
};

// Sapphiron: Icebolt encases its target once
struct spell_sapphiron_icebolt_block : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        Unit* target = aura->GetTarget();
        spellInfo = nullptr;
        if (target->IsAlive() && !target->HasAura(31800))
        {
            target->CastSpell(target, 31800, true); // Icebolt which causes immunity to frost damage
            spellInfo = sSpellMgr.GetSpellEntry(28535); // summon ice block
        }
    }
};

template <class T>
AuraScript* NewPeriodicAura(SpellEntry const*)
{
    return new T();
}

void RegisterPeriodicAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_naxxramas_periodic_auras()
{
    RegisterPeriodicAura("spell_kelthuzad_frost_blast_tick", &NewPeriodicAura<spell_kelthuzad_frost_blast_tick>);
    RegisterPeriodicAura("spell_kelthuzad_detonate_mana", &NewPeriodicAura<spell_kelthuzad_detonate_mana>);
    RegisterPeriodicAura("spell_thaddius_tesla_chain", &NewPeriodicAura<spell_thaddius_tesla_chain>);
    RegisterPeriodicAura("spell_sapphiron_icebolt_block", &NewPeriodicAura<spell_sapphiron_icebolt_block>);
}
}
