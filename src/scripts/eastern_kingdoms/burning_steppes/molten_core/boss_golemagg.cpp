/* Copyright (C) 2006 - 2009 ScriptDev2 <https://scriptdev2.svn.sourceforge.net/>
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program; if not, write to the Free Software
 * Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA
 */

#include "scriptPCH.h"
#include "molten_core.h"
#include "Utilities/EventMap.h"

enum Golemagg : uint32
{
    // Auras (set in db - creature_template)
    // SPELL_MAGMASPLASH         = 13879,
    // SPELL_GOLEMAGG_TRUST_AURA = 20556,
    // SPELL_DOUBLE_ATTACK       = 18943,

    // Spells
    SPELL_PYROBLAST      = 20228,
    SPELL_EARTHQUAKE     = 19798,
    SPELL_GOLEMAGG_TRUST = 20553,
    SPELL_ATTRACK_RAGER  = 20544,

    // Events
    EVENT_PYROBLAST      = 1,
    EVENT_EARTHQUAKE     = 2,
    EVENT_GOLEMAGG_TRUST = 3
};



enum CoreRager : uint32
{
    // Spells
    // SPELL_TRASH    = 3391, // Custom?
    SPELL_MANGLE      = 19820,
    SPELL_FULL_HEAL   = 17683,

    // Texts
    EMOTE_LOWHP       = 7865,

    // Events
    EVENT_MANGLE      = 1,
    EVENT_TRASH       = 2,
    EVENT_CHECK_LEASH = 3
};



// 20556 - Golemagg's Trust
struct GolemaggsTrustScript : public AuraScript
{
    void OnBeforeApply(Aura* aura, bool apply) final
    {
        if (apply && aura->GetEffIndex() == EFFECT_INDEX_0)
            aura->SetPeriodicTimer(1 * IN_MILLISECONDS);
    }

    void OnPeriodicDummy(Aura* aura) final
    {
        if (aura->GetCaster()->IsDead() || !aura->GetCaster()->IsInCombat())
            return;

        // Golemagg's Core Ragers will deal increased damage
        // and have 50% increased attack speed if tanked too close to Golemagg.
        std::list<Creature*> addList;
        aura->GetCaster()->GetCreatureListWithEntryInGrid(addList, NPC_CORE_RAGER, 30.0f);
        if (!addList.empty())
        {
            for (const auto& itr : addList)
            {
                // Golemagg's Trust Buff
                aura->GetCaster()->CastSpell(itr, SPELL_GOLEMAGG_TRUST, true, nullptr, aura);
            }
        }
    }
};

AuraScript* GetScript_GolemaggsTrust(SpellEntry const*)
{
    return new GolemaggsTrustScript();
}

void AddSC_boss_golemagg()
{
    Script* newscript;

    newscript = new Script;
    newscript->Name = "spell_golemaggs_trust";
    newscript->GetAuraScript = &GetScript_GolemaggsTrust;
    newscript->RegisterSelf();
}
