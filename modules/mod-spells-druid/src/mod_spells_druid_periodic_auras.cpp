// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_druid
{
namespace
{
// Cat Form: its periodic trigger names no spell and does nothing
struct spell_druid_cat_form_tick : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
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

void AddSC_mod_spells_druid_periodic_auras()
{
    RegisterPeriodicAura("spell_druid_cat_form_tick", &NewPeriodicAura<spell_druid_cat_form_tick>);
}
}
