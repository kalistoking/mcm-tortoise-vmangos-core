// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_item
{
namespace
{
// Net-o-Matic: the root on the user after the charge
struct spell_item_net_o_matic : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (!apply)
            return false;

        // root to self part of (root_target->charge->root_self sequence
        if (Unit* caster = aura->GetCaster())
            caster->CastSpell(caster, 13138, true, nullptr, aura);
        aura->GetHolder()->SetAuraDuration(0); // Remove aura (else stays for ever, and casts at login)
        aura->GetHolder()->SetPermanent(false);
        return true;
    }
};

// Goblin Rocket Helmet
struct spell_item_goblin_rocket_helmet : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (!apply)
            return false;

        if (Unit* caster = aura->GetCaster())
            caster->CastSpell(caster, 13360, true);
        return true;
    }
};

// Electromagnetic Gigaflux Reactivator
struct spell_item_gigaflux_reactivator : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (!apply && aura->GetRemoveMode() != AURA_REMOVE_BY_EXPIRE)
            return true;

        if (!apply)
            if (Unit* caster = aura->GetCaster())
                if (Player* player = caster->ToPlayer())
                    player->CastSpell(aura->GetTarget(), 11828, true, player->GetItemByGuid(aura->GetCastItemGuid()), aura);
        return false;
    }
};

// Eye of Yesmur and Dream Vision: the possessed eye leaves with the aura
struct spell_item_possessed_eye : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            return false;

        if (Player* player = ToPlayer(aura->GetCaster()))
            player->UnsummonPossessedMinion();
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

void AddSC_mod_spells_item_dummy_auras()
{
    RegisterDummyAura("spell_item_net_o_matic", &NewDummyAura<spell_item_net_o_matic>);
    RegisterDummyAura("spell_item_goblin_rocket_helmet", &NewDummyAura<spell_item_goblin_rocket_helmet>);
    RegisterDummyAura("spell_item_gigaflux_reactivator", &NewDummyAura<spell_item_gigaflux_reactivator>);
    RegisterDummyAura("spell_item_possessed_eye", &NewDummyAura<spell_item_possessed_eye>);
}
}
