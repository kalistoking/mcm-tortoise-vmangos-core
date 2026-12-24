// SPDX-License-Identifier: GPL-2.0-or-later
// Dragons of Nightmare: Aura of Nature.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "CreatureAI.h"

namespace mod_event_dragons_of_nightmare
{
namespace
{
struct spell_ysondre_aura_of_nature : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget)
            return false;

        if (unitTarget->HasAura(25040))         // Mark of Nature
            unitTarget->CastSpell(unitTarget, 25043, true);

        if (unitTarget->HasAura(23182))         // Mark of Frost
            unitTarget->CastSpell(unitTarget, 23186, true);

        unitTarget->RemoveAurasAtMechanicImmunity(1 << (MECHANIC_BANDAGE - 1), 0);
        unitTarget->RemoveSpellsCausingAura(SPELL_AURA_MOD_STEALTH);

        if (!unitTarget->IsStandingUp())
            unitTarget->SetStandState(UNIT_STAND_STATE_STAND);

        return false;
    }
};

struct spell_emerald_dragons_dream_fog : public SpellScript
{
    void OnSetTargetMap(Spell* /*spell*/, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const override
    {
        unMaxTargets = 1;
    }

    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        Unit* target = spell->GetUnitTarget();
        if (spell->m_caster->GetTypeId() == TYPEID_UNIT && target)
            static_cast<Creature*>(spell->m_caster)->AI()->AttackStart(target);

        return false;
    }
};

template <class T>
SpellScript* NewSpellEffectScript(SpellEntry const*)
{
    return new T();
}

void Add(char const* name, SpellScript* (*getter)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetSpellScript = getter;
    script->RegisterSelf();
}
}

void AddSC_spell_effects()
{
    Add("spell_emerald_dragons_dream_fog", &NewSpellEffectScript<spell_emerald_dragons_dream_fog>);
    Add("spell_ysondre_aura_of_nature", &NewSpellEffectScript<spell_ysondre_aura_of_nature>);
}
}
