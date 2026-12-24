// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Player.h"

namespace mod_spells_item
{
namespace
{
// Orb of Deception: the display of the other faction by race and gender
struct spell_item_orb_of_deception : public AuraScript
{
    bool OnTransformDisplay(Aura* aura, uint32& displayId, float& scale) override
    {
        Unit* target = aura->GetTarget();
                uint8 gender = sObjectMgr.GetCreatureDisplayInfoAddon(target->GetDisplayId())->gender;
                switch (target->GetRace())
                {
                    case RACE_TROLL:
                        displayId = gender == GENDER_MALE ?
                                    10135 :
                                    10134 ;
                        break;
                    case RACE_TAUREN:
                        displayId = gender == GENDER_MALE ?
                                    10136 :
                                    10147 ;
                        scale = DEFAULT_GNOME_SCALE / Unit::GetScaleForDisplayId(target->GetNativeDisplayId());
                        break;
                    case RACE_HIGH_ELF:
                        displayId = gender == GENDER_MALE ? 7242 : 18552;
                        break;
                    case RACE_GOBLIN:
                        displayId = gender == GENDER_MALE ? 18226 : 18225;
                        break;
                    case RACE_HUMAN:
                        displayId = gender == GENDER_MALE ?
                                    10137 :
                                    10138 ;
                        break;
                    case RACE_ORC:
                        displayId = gender == GENDER_MALE ?
                                    10139 :
                                    10140 ;
                        break;
                    case RACE_DWARF:
                        displayId = gender == GENDER_MALE ?
                                    10141 :
                                    10142 ;
                        break;
                    case RACE_NIGHTELF:
                        displayId = gender == GENDER_MALE ?
                                    10143 :
                                    10144 ;
                        break;
                    case RACE_UNDEAD:
                        displayId = gender == GENDER_MALE ?
                                    10146 :
                                    10145 ;
                        break;
                    case RACE_GNOME:
                        if (gender == GENDER_MALE)
                        {
                            displayId = 10148;
                            scale = DEFAULT_TAUREN_MALE_SCALE / Unit::GetScaleForDisplayId(target->GetNativeDisplayId());
                        }
                        else
                        {
                            displayId = 10149;
                            scale = DEFAULT_TAUREN_FEMALE_SCALE / Unit::GetScaleForDisplayId(target->GetNativeDisplayId());
                        }
                        break;
                    default:
                        break;
                }
        return true;
    }
};

// Lifegiving Gem: the gift of health also heals
struct spell_item_gift_of_life : public AuraScript
{
    void OnAfterRealApply(Aura* aura, bool apply) override
    {
        if (!apply)
            return;

        Unit* target = aura->GetTarget();
        // dithered to a whole number, as the core rounds
        int32 const healAmount = int32(std::floor(target->GetMaxHealth() * 0.15f + frand(0, 1)));
        target->CastCustomSpell(target, 23783, healAmount, {}, {}, true, nullptr, aura);
    }
};

template <class T>
AuraScript* NewFormAura(SpellEntry const*)
{
    return new T();
}

void RegisterFormAura(char const* name, AuraScript* (*factory)(SpellEntry const*))
{
    Script* script = new Script;
    script->Name = name;
    script->GetAuraScript = factory;
    script->RegisterSelf();
}
}

void AddSC_mod_spells_item_form_auras()
{
    RegisterFormAura("spell_item_orb_of_deception", &NewFormAura<spell_item_orb_of_deception>);
    RegisterFormAura("spell_item_gift_of_life", &NewFormAura<spell_item_gift_of_life>);
}
}
