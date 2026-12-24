// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"
#include "Geometry.h"
#include "SpellEntry.h"

namespace mod_temple_of_ahnqiraj
{
namespace
{
// Mortal Strike: the trigger hits the current fight target
struct spell_anubisath_mortal_strike : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* caster, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        SpellEntry const* triggered = spellInfo;
        spellInfo = nullptr;

        Unit* victim = aura->GetTarget()->GetVictim();
        if (!triggered || !victim)
            return;

        // avoid triggering for far target
        SpellRangeEntry const* range = sSpellRangeStore.LookupEntry(triggered->rangeIndex);
        if (!victim->IsWithinDist(aura->GetTarget(), Spells::GetSpellMaxRange(range)))
            return;

        if (triggered->HasAttribute(SPELL_ATTR_NOT_IN_COMBAT_ONLY_PEACEFUL) && caster->IsInCombat())
            return;

        SpellEntry const* auraSpell = aura->GetSpellProto();
        Item* item = nullptr;
        if (auraSpell->HasAttribute(SPELL_ATTR_EX2_RETAIN_ITEM_CAST) && !aura->GetCastItemGuid().IsEmpty())
            if (Player* player = ToPlayer(aura->GetCaster()))
                item = player->GetItemByGuid(aura->GetCastItemGuid());

        ObjectGuid const casterGuid = aura->GetSpellProto()->HasAttribute(SPELL_ATTR_WEARER_CASTS_PROC_TRIGGER) ? aura->GetTarget()->GetObjectGuid() : aura->GetCasterGuid();
        caster->CastSpell(victim, triggered, true, item, aura, casterGuid);
    }
};

// C'Thun: the eye turns a step per tick
struct spell_cthun_rotate : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        Unit* target = aura->GetTarget();
        float const angle = target->GetOrientation() + (aura->GetId() == 26009 ? M_PI_F : -M_PI_F) / 40;
        target->SetFacingTo(Geometry::NormalizeOrientation(angle));
        target->CastSpell(target, 26029, true);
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

void AddSC_mod_temple_of_ahnqiraj_periodic_auras()
{
    RegisterPeriodicAura("spell_anubisath_mortal_strike", &NewPeriodicAura<spell_anubisath_mortal_strike>);
    RegisterPeriodicAura("spell_cthun_rotate", &NewPeriodicAura<spell_cthun_rotate>);
}
}
