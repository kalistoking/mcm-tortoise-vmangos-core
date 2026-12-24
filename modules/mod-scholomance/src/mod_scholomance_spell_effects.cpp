// SPDX-License-Identifier: GPL-2.0-or-later
// Scholomance: Ras Frostwhisper, Gandling's portals and the bone summons.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "SpellMgr.h"

namespace mod_scholomance
{
namespace
{
struct spell_ras_frostwhisper_human_form : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget)
        {
            unitTarget->CastSpell(unitTarget, 17186, true);    // Human form
            unitTarget->SetHealth(unitTarget->GetMaxHealth()); // Back to full health
        }
        return false;
    }
};

struct spell_gandling_shadow_portal : public SpellScript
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

        // without a spell_target_position row the script of the caster does the teleport itself
        uint32 const portal = PickRandomValue(17863, 17939, 17943, 17944, 17946, 17948);
        if (sSpellMgr.GetSpellTargetPosition(portal))
            spell->m_caster->CastSpell(unitTarget, portal, true);
        return false;
    }
};

struct spell_scholo_summon_bone_minions : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget)
            return false;

        unitTarget->CastSpell(unitTarget, 27690, true);
        unitTarget->CastSpell(unitTarget, 27691, true);
        unitTarget->CastSpell(unitTarget, 27692, true);
        unitTarget->CastSpell(unitTarget, 27693, true);
        return false;
    }
};

struct spell_scholo_summon_bone_mages : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (!unitTarget)
            return false;

        unitTarget->CastSpell(unitTarget, 27696, true);
        unitTarget->CastSpell(unitTarget, 27697, true);
        unitTarget->CastSpell(unitTarget, 27698, true);
        unitTarget->CastSpell(unitTarget, 27699, true);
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
    Add("spell_ras_frostwhisper_human_form", &NewSpellEffectScript<spell_ras_frostwhisper_human_form>);
    Add("spell_gandling_shadow_portal", &NewSpellEffectScript<spell_gandling_shadow_portal>);
    Add("spell_scholo_summon_bone_minions", &NewSpellEffectScript<spell_scholo_summon_bone_minions>);
    Add("spell_scholo_summon_bone_mages", &NewSpellEffectScript<spell_scholo_summon_bone_mages>);
}
}
