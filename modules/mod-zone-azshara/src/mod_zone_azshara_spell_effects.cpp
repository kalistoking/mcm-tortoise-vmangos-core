// SPDX-License-Identifier: GPL-2.0-or-later
// Azshara: Azuregos.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_zone_azshara
{
namespace
{
struct spell_azuregos_arcane_vacuum : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && spell->m_casterUnit)
        {
            // Spell used by Azuregos to teleport all the players to him
            // This also resets the target threat
            if (spell->m_casterUnit->GetThreatManager().getThreat(unitTarget))
                spell->m_casterUnit->GetThreatManager().modifyThreatPercent(unitTarget, -100);

            // cast summon player
            spell->m_casterUnit->CastSpell(unitTarget, 21150, true);
        }

        return false;
    }
};

struct spell_azuregos_aura_of_frost : public SpellScript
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
    Add("spell_azuregos_arcane_vacuum", &NewSpellEffectScript<spell_azuregos_arcane_vacuum>);
    Add("spell_azuregos_aura_of_frost", &NewSpellEffectScript<spell_azuregos_aura_of_frost>);
}
}
