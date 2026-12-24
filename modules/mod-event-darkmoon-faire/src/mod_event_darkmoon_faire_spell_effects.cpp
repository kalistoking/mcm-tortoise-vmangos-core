// SPDX-License-Identifier: GPL-2.0-or-later
// Darkmoon Faire: taking over a steam tonk.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "Player.h"

namespace mod_event_darkmoon_faire
{
namespace
{
struct spell_darkmoon_tonk_control : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        if (Creature* pTonk = spell->m_caster->FindNearestCreature(15328, 5, true))
        {
            pTonk->SetWalk(false);

            // the tonk's charm action bar: fixed weapons and one random gadget
            static uint32 const gadgets[] = { 25026, 25027, 27759, 25024 };
            uint32 const tonkSpells[] = { 24933, 25003, 27746, gadgets[urand(0, 3)] };
            for (uint32 slot = 0; slot < 4; ++slot)
            {
                CreatureCharmSpellEntry entry;
                entry.spellId = tonkSpells[slot];
                pTonk->m_spells[slot] = entry;
            }

            // started from the console object: the rooted player next to the tonk takes it over
            if (spell->GetOriginalCasterGuid().IsGameObject())
            {
                if (Player* player = pTonk->FindNearestPlayer(5.0f))
                    if (player->HasAuraType(SPELL_AURA_MOD_ROOT) && !player->HasAura(24937))
                        player->CastSpell(pTonk, 24937, true);
            }
            else
                spell->m_caster->CastSpell(pTonk, 24937, true);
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
    Add("spell_darkmoon_tonk_control", &NewSpellEffectScript<spell_darkmoon_tonk_control>);
}
}
