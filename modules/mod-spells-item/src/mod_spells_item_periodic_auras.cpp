// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_item
{
namespace
{
// Goblin and Gnomish Rocket Boots: the chance to explode
struct spell_item_rocket_boots : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        // 1% per tick over 20 ticks: about one use in five ends with the explosion
        if (urand(0, 20 * 5 - 1) != 0)
            spellInfo = nullptr;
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

void AddSC_mod_spells_item_periodic_auras()
{
    RegisterPeriodicAura("spell_item_rocket_boots", &NewPeriodicAura<spell_item_rocket_boots>);
}
}
