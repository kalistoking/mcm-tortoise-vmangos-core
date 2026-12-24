// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "SpellAuras.h"

namespace mod_spells_warrior
{
namespace
{
class SpellsWarriorAuraSeams : public WorldScript
{
public:
    SpellsWarriorAuraSeams() : WorldScript("mod-spells-warrior_SpellsWarriorAuraSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id == MCM_HOOK_SHAPESHIFT_SPELLS && args->size >= sizeof(McmHookShapeshiftSpells))
        {
            // the passive spells of the stances
            auto* s = static_cast<McmHookShapeshiftSpells*>(const_cast<McmHookArgs*>(args));
            switch (ShapeshiftForm(s->form))
            {
                case FORM_BATTLESTANCE:    s->spell1 = 21156; return true;
                case FORM_DEFENSIVESTANCE: s->spell1 = 7376; return true;
                case FORM_BERSERKERSTANCE: s->spell1 = 7381; return true;
                default: return false;
            }
        }
        if (id != MCM_HOOK_SHAPESHIFT_POWER)
            return false;
        if (args->size < sizeof(McmHookShapeshiftAura))
            return false;
        auto* h = static_cast<McmHookShapeshiftAura*>(const_cast<McmHookArgs*>(args));
        Unit* unit = static_cast<Unit*>(h->unit);
        ShapeshiftForm const form = ShapeshiftForm(h->form);
        if (!unit->IsPlayer() || (form != FORM_BATTLESTANCE && form != FORM_DEFENSIVESTANCE && form != FORM_BERSERKERSTANCE))
            return false;

        // Tactical Mastery
        for (auto const& classScript : unit->GetAurasByType(SPELL_AURA_OVERRIDE_CLASS_SCRIPTS))
        {
            switch (classScript->GetModifier()->m_miscvalue)
            {
                case 831: h->keptRage = 50; break;
                case 832: h->keptRage = 100; break;
                case 833: h->keptRage = 150; break;
                case 834: h->keptRage = 200; break;
                case 835: h->keptRage = 250; break;
            }
            if (h->keptRage)
                break;
        }
        return true;
    }
};
}

void AddSC_mod_spells_warrior_aura_seams()
{
    new SpellsWarriorAuraSeams();
    McmWantHook(MCM_HOOK_SHAPESHIFT_POWER);
    McmWantHook(MCM_HOOK_SHAPESHIFT_SPELLS);
}
}
