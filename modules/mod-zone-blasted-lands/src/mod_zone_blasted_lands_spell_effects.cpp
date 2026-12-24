// SPDX-License-Identifier: GPL-2.0-or-later
// Blasted Lands: the teleport to Razelikh.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "Player.h"
#include "Group.h"

namespace mod_zone_blasted_lands
{
namespace
{
struct spell_teleport_to_razelikh : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (Player* pPlayerTarget = ToPlayer(unitTarget))
        {
            if (Group* pGroup = pPlayerTarget->GetGroup())
            {
                for (GroupReference* itr = pGroup->GetFirstMember(); itr != nullptr; itr = itr->next())
                {
                    Player* pGroupMember = itr->getSource();
                    if (pGroupMember && pGroupMember->IsWithinDistInMap(spell->m_caster, 20.0f))
                        pGroupMember->CastSpell(pGroupMember, 13142, true); // Teleport to Razelikh
                }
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
    Add("spell_teleport_to_razelikh", &NewSpellEffectScript<spell_teleport_to_razelikh>);
}
}
