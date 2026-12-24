// SPDX-License-Identifier: GPL-2.0-or-later
// Feralas: the muisek vessels, the screecher spirit and the Gordunni trap.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"

namespace mod_zone_feralas
{
namespace
{
struct spell_feralas_capture_spirit : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget->IsDead() && unitTarget->GetTypeId() == TYPEID_UNIT)
            ((Creature*)unitTarget)->ForcedDespawn(1000);
        return false;
    }
};

struct spell_feralas_gordunni_trap : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (unitTarget && unitTarget->GetTypeId() == TYPEID_PLAYER)
        {
            if (GameObject* pObject = unitTarget->FindNearestGameObject(144050, INTERACTION_DISTANCE))
            {
                if (pObject->HasStaticDBSpawnData())
                    unitTarget->CastSpell(unitTarget, urand(0, 1) ? 19394 : 11756, true);
                else
                    pObject->AddObjectToRemoveList();
            }
        }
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
    Add("spell_feralas_capture_spirit", &NewSpellEffectScript<spell_feralas_capture_spirit>);
    Add("spell_feralas_gordunni_trap", &NewSpellEffectScript<spell_feralas_gordunni_trap>);
}
}
