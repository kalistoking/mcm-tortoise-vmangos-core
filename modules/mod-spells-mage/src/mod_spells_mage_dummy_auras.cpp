// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"
#include "Spells/SpellModifier.h"

namespace mod_spells_mage
{
namespace
{
// Frost Warding
struct spell_mage_frost_warding : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        Player* player = aura->GetTarget()->ToPlayer();
        if (!player)
            return true;

        // Ownership goes to the aura's spell modifier, so ~Aura frees it if AURA_REMOVE_BY_DELETE skips the unapply.
        if (apply)
            aura->SetSpellModifier(new SpellModifier(SPELLMOD_RESIST_MISS_CHANCE, SPELLMOD_FLAT, aura->GetModifier()->m_amount, aura->GetId(), uint64(0x0000000000000100)));

        if (SpellModifier* mod = aura->GetSpellModifier())
        {
            player->AddSpellMod(mod, apply);
            if (!apply)
                aura->SetSpellModifier(nullptr); // Deleted in Player::AddSpellMod.
        }
        return true;
    }
};

// Improved Fire Ward
struct spell_mage_improved_fire_ward : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        Player* player = aura->GetTarget()->ToPlayer();
        if (!player)
            return true;

        // Ownership goes to the aura's spell modifier, so ~Aura frees it if AURA_REMOVE_BY_DELETE skips the unapply.
        if (apply)
            aura->SetSpellModifier(new SpellModifier(SPELLMOD_RESIST_MISS_CHANCE, SPELLMOD_FLAT, aura->GetModifier()->m_amount, aura->GetId(), uint64(0x0000000000000008)));

        if (SpellModifier* mod = aura->GetSpellModifier())
        {
            player->AddSpellMod(mod, apply);
            if (!apply)
                aura->SetSpellModifier(nullptr); // Deleted in Player::AddSpellMod.
        }
        return true;
    }
};

template <class T>
AuraScript* NewDummyAura(SpellEntry const*)
{
    return new T();
}

void RegisterDummyAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_spells_mage_dummy_auras()
{
    RegisterDummyAura("spell_mage_frost_warding", &NewDummyAura<spell_mage_frost_warding>);
    RegisterDummyAura("spell_mage_improved_fire_ward", &NewDummyAura<spell_mage_improved_fire_ward>);
}
}
