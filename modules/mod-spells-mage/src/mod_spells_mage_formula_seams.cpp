// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "SpellAuras.h"

namespace mod_spells_mage
{
namespace
{
class SpellsMageFormulaSeams : public WorldScript
{
public:
    SpellsMageFormulaSeams() : WorldScript("mod-spells-mage_SpellsMageFormulaSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id == MCM_HOOK_CLASS_SCRIPT_CRIT && args->size >= sizeof(McmHookClassScriptCrit))
        {
            auto* c = static_cast<McmHookClassScriptCrit*>(const_cast<McmHookArgs*>(args));
            // Shatter: more crit against a frozen target
            switch (c->misc_value)
            {
                case 849: case 910: case 911: case 912: case 913:
                    if (static_cast<Unit*>(c->victim)->IsFrozen())
                        c->crit += c->amount;
                    return true;
            }
            return false;
        }
        if ((id != MCM_HOOK_ABSORB_BONUS) || args->size < sizeof(McmHookAuraFormula))
            return false;
        auto* h = static_cast<McmHookAuraFormula*>(const_cast<McmHookArgs*>(args));
        Aura* aura = static_cast<Aura*>(h->aura);
        SpellEntry const* spell = aura->GetSpellProto();

        // Fire Ward and Frost Ward gain a tenth of the spell power
        if (spell->SpellFamilyName == SPELLFAMILY_MAGE && spell->IsFitToFamilyMask<CF_MAGE_FIRE_WARD, CF_MAGE_FROST_WARD>())
            h->value = static_cast<Unit*>(h->caster)->SpellBaseDamageBonusDone(spell->GetSpellSchoolMask()) * 0.1f;
        return true;
    }
};
}

void AddSC_mod_spells_mage_formula_seams()
{
    new SpellsMageFormulaSeams();
    McmWantHook(MCM_HOOK_ABSORB_BONUS);
    McmWantHook(MCM_HOOK_CLASS_SCRIPT_CRIT);
}
}
