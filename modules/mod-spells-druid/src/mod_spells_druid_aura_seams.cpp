// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "SpellAuras.h"

namespace mod_spells_druid
{
namespace
{
class SpellsDruidAuraSeams : public WorldScript
{
public:
    SpellsDruidAuraSeams() : WorldScript("mod-spells-druid_SpellsDruidAuraSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id != MCM_HOOK_SHAPESHIFT_CHANGE && id != MCM_HOOK_SHAPESHIFT_POWER && id != MCM_HOOK_SHAPESHIFT_BOOSTED)
            return false;
        if (args->size < sizeof(McmHookShapeshiftAura))
            return false;
        auto* h = static_cast<McmHookShapeshiftAura*>(const_cast<McmHookArgs*>(args));
        Unit* unit = static_cast<Unit*>(h->unit);
        Aura* aura = static_cast<Aura*>(h->aura);
        ShapeshiftForm const form = ShapeshiftForm(h->form);

        if (id == MCM_HOOK_SHAPESHIFT_CHANGE)
        {
            // Shapeshift Form Effect removes slows and roots
            switch (form)
            {
                case FORM_CAT:
                case FORM_TREE:
                case FORM_TRAVEL:
                case FORM_AQUA:
                case FORM_BEAR:
                case FORM_DIREBEAR:
                case FORM_MOONKIN:
                    unit->CastSpell(unit, 9033, true);
                    break;
                default:
                    break;
            }
            return true;
        }

        if (id == MCM_HOOK_SHAPESHIFT_POWER)
        {
            bool const bear = form == FORM_BEAR || form == FORM_DIREBEAR;
#if SUPPORTED_CLIENT_BUILD == CLIENT_BUILD_1_11_2
            if (!bear)
                return false;
#else
            if (!bear && form != FORM_CAT)
                return false;
#endif
            // Furor
            for (auto const& dummy : unit->GetAurasByType(SPELL_AURA_DUMMY))
            {
                if (dummy->GetSpellProto()->SpellIconID == 238)
                {
                    if (irand(1, 100) <= dummy->GetModifier()->m_amount)
                        unit->CastSpell(unit, form == FORM_CAT ? 17099 : 17057, true, nullptr, aura);
                    break;
                }
            }
            return true;
        }

        Player* player = unit->ToPlayer();
        if (!player)
            return false;

        // Leader of the Pack
        if (player->HasSpell(17007))
        {
            SpellEntry const* spellInfo = sSpellMgr.GetSpellEntry(24932);
            if (spellInfo && spellInfo->Stances & (1 << (form - 1)))
                player->CastSpell(player, 24932, true, nullptr, aura);
        }

        // Heart of the Wild
        uint32 const heartOfTheWild = form == FORM_CAT ? 24900 : (form == FORM_BEAR || form == FORM_DIREBEAR ? 24899 : 0);
        if (!heartOfTheWild)
            return true;

        for (auto const& stat : player->GetAurasByType(SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE))
        {
            if (stat->GetSpellProto()->SpellIconID == 240 && stat->GetModifier()->m_miscvalue == 3)
            {
                int32 const amount = stat->GetModifier()->m_amount;
                player->CastCustomSpell(player, heartOfTheWild, amount, {}, {}, true, nullptr, aura);
                break;
            }
        }
        return true;
    }
};
}

void AddSC_mod_spells_druid_aura_seams()
{
    new SpellsDruidAuraSeams();
    McmWantHook(MCM_HOOK_SHAPESHIFT_CHANGE);
    McmWantHook(MCM_HOOK_SHAPESHIFT_POWER);
    McmWantHook(MCM_HOOK_SHAPESHIFT_BOOSTED);
}
}
