// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_warlock
{
namespace
{
// Firestone Passive: keeps the fire enchant on the weapon
struct spell_warlock_firestone : public AuraScript
{
    void OnPeriodicTrigger(Aura* aura, Unit* /*caster*/, Unit* /*target*/, WorldObject* /*targetObject*/, SpellEntry const*& spellInfo) override
    {
        Player* player = aura->GetTriggerTarget()->ToPlayer();
        Item* item = player ? player->GetWeaponForAttack(BASE_ATTACK) : nullptr;
        if (item && !item->IsRaidTradeable())
        {
            uint32 enchantId = 0;
            switch (aura->GetId())
            {
                case 758:
                    enchantId = 1803;
                    break;
                case 17945:
                    enchantId = 1823;
                    break;
                case 17947:
                    enchantId = 1824;
                    break;
                case 17949:
                    enchantId = 1825;
                    break;
                default:
                    break;
            }

            if (enchantId)
            {
                // remove old enchanting before applying new
                player->ApplyEnchantment(item, TEMP_ENCHANTMENT_SLOT, false);
                item->SetEnchantment(TEMP_ENCHANTMENT_SLOT, enchantId, aura->GetModifier()->periodictime + 1000, 0, player->GetObjectGuid());
                player->ApplyEnchantment(item, TEMP_ENCHANTMENT_SLOT, true);
            }
        }
        spellInfo = nullptr;
    }
};

template <class T>
AuraScript* NewPeriodicAura(SpellEntry const*)
{
    return new T();
}

void RegisterPeriodicAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_spells_warlock_periodic_auras()
{
    RegisterPeriodicAura("spell_warlock_firestone", &NewPeriodicAura<spell_warlock_firestone>);
}
}
