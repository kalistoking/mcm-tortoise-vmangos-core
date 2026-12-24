// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_warlock
{
namespace
{
// Eye of Kilrogg: the possessed eye leaves with the aura
struct spell_warlock_eye_of_kilrogg : public AuraScript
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

void AddSC_mod_spells_warlock_dummy_auras()
{
    RegisterDummyAura("spell_warlock_eye_of_kilrogg", &NewDummyAura<spell_warlock_eye_of_kilrogg>);
}
}
