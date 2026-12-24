// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_event_dragons_of_nightmare
{
namespace
{
// Shadow Bolt Whirl: one cone spell per tick
struct spell_lethon_shadow_bolt_whirl_tick : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        uint32 const spellForTick[8] = { 24820, 24821, 24822, 24823, 24835, 24836, 24837, 24838 };
        spellInfo = sSpellMgr.GetSpellEntry(spellForTick[aura->GetAuraTicks() % 8]);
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

void AddSC_mod_event_dragons_of_nightmare_periodic_auras()
{
    RegisterPeriodicAura("spell_lethon_shadow_bolt_whirl_tick", &NewPeriodicAura<spell_lethon_shadow_bolt_whirl_tick>);
}
}
