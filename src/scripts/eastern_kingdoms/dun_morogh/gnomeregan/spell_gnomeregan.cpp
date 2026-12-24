/*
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

// The map's own scripts (instance, Emi Shortfuse, Kernobee, Thermaplugg, the face buttons) are in mod-gnomeregan.
// With that module off, database rows stand in for them, so the core must register none of those names.

#include "scriptPCH.h"

// 12709 - Collecting Fallout (Heavy Leaden Collection Phial)
struct GnomereganCollectingFalloutScript : public SpellScript
{
    uint32 chosenEffect = 0;

    void OnInit(Spell* /*spell*/) final
    {
        chosenEffect = urand(EFFECT_INDEX_0, EFFECT_INDEX_1);
    }

    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        // only execute one of the trigger spell effects
        return effIdx == chosenEffect;
    }
};

SpellScript* GetScript_GnomereganCollectingFallout(SpellEntry const*)
{
    return new GnomereganCollectingFalloutScript();
}

void AddSC_spell_gnomeregan()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_gnomeregan_collecting_fallout";
    pNewScript->GetSpellScript = &GetScript_GnomereganCollectingFallout;
    pNewScript->RegisterSelf();
}
