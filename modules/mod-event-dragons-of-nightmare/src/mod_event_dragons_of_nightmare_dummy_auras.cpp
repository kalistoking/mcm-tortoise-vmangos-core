// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_event_dragons_of_nightmare
{
namespace
{
// Emeriss Aura
struct spell_emeriss_aura : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            return false;

        Unit* target = aura->GetTarget();
        if (aura->GetRemoveMode() == AURA_REMOVE_BY_DEATH)
            target->CastSpell(target, 24904, true, nullptr, aura);
        return true;
    }
};

// Mark of Nature
struct spell_mark_of_nature : public AuraScript
{
    bool OnDummyApply(Aura* aura, bool apply) override
    {
        if (apply)
            return false;

        Unit* target = aura->GetTarget();
        if (aura->GetRemoveMode() == AURA_REMOVE_BY_DEATH)
            target->CastSpell(target, 25040, true, nullptr, aura);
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

void AddSC_mod_event_dragons_of_nightmare_dummy_auras()
{
    RegisterDummyAura("spell_emeriss_aura", &NewDummyAura<spell_emeriss_aura>);
    RegisterDummyAura("spell_mark_of_nature", &NewDummyAura<spell_mark_of_nature>);
}
}
