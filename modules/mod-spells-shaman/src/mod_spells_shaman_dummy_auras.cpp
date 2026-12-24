// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"
#include "Totem.h"

namespace mod_spells_shaman
{
namespace
{
// Sentry Totem
struct spell_shaman_sentry_totem : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        Player* player = aura->GetTarget()->ToPlayer();
        if (!player)
            return true;

        Totem* totem = player->GetTotem(TOTEM_SLOT_AIR);
        if (totem && apply)
            player->GetCamera().SetView(totem);
        else
            player->GetCamera().ResetView();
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

void AddSC_mod_spells_shaman_dummy_auras()
{
    RegisterDummyAura("spell_shaman_sentry_totem", &NewDummyAura<spell_shaman_sentry_totem>);
}
}
