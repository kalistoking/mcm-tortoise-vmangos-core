// SPDX-License-Identifier: GPL-2.0-or-later
// Eastern Plaguelands: A Game of Towers.
// Moved from the core's Spell::EffectDummy / Spell::EffectScriptEffect. A script returns false where the core
// case returned (the core's handler does not run), true where the handler goes on.
#include "scriptPCH.h"
#include "Player.h"

namespace mod_zone_eastern_plaguelands
{
namespace
{
struct spell_epl_tower_capture_test : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        std::list<Player*> players;
        spell->m_casterUnit->GetAlivePlayerListInRange(spell->m_casterUnit, players, VISIBILITY_DISTANCE_NORMAL);
        for (const auto& pTarget : players)
        {
            if (!pTarget->IsFriendlyTo(spell->m_casterUnit))
                continue;

            if (!pTarget->IsOutdoorPvPActive())
                continue;

            pTarget->CastSpell(pTarget, 31929, true);
        }
        return false;
    }
};

struct spell_epl_tower_capture : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_SCRIPT_EFFECT)
            return true;

        Unit* unitTarget = spell->GetUnitTarget();

        if (Player* pTarget = ToPlayer(unitTarget))
            pTarget->CastSpell(pTarget, 32061, true);
        return false;
    }
};

struct spell_epl_tower_kill_credit : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const override
    {
        if (spell->m_spellInfo->Effect[effIdx] != SPELL_EFFECT_DUMMY)
            return true;

        if (!spell->GetUnitTarget() && !spell->GetGOTarget() && !spell->GetItemTarget() && !spell->GetCorpseTarget())
            return false;

        Unit* unitTarget = spell->GetUnitTarget();

        if (Player* pPlayer = ToPlayer(spell->m_casterUnit))
            if (Creature* pCreature = ToCreature(unitTarget))
                pPlayer->KilledMonsterCredit(pCreature->GetEntry(), 0);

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
    Add("spell_epl_tower_capture_test", &NewSpellEffectScript<spell_epl_tower_capture_test>);
    Add("spell_epl_tower_capture", &NewSpellEffectScript<spell_epl_tower_capture>);
    Add("spell_epl_tower_kill_credit", &NewSpellEffectScript<spell_epl_tower_kill_credit>);
}
}
