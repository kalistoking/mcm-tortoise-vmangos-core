// SPDX-License-Identifier: GPL-2.0-or-later
// Tortoise special, turtle and gameobject spell scripts as one module for the MCM core.
#include "mod_spells_special.h"
#include "Config/Config.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"
#include "Chat.h"

namespace
{
class PlainsrunningSeams : public WorldScript
{
public:
    PlainsrunningSeams() : WorldScript("mod-spells-special_PlainsrunningSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_UNIT_DAMAGE_TAKEN:
            {
                if (args->size < sizeof(McmHookUnitDamageTaken))
                    return false;
                auto* h = static_cast<McmHookUnitDamageTaken*>(const_cast<McmHookArgs*>(args));
                // Tauren Plainsrunning (12566-12568) drops on damage taken, the highest stage first
                Unit* victim = static_cast<Unit*>(h->victim);
                if (victim->GetRace() == RACE_TAUREN)
                {
                    for (uint32 spellId : { 12568u, 12567u, 12566u })
                    {
                        if (victim->HasAura(spellId))
                        {
                            victim->RemoveAurasDueToSpell(spellId);
                            break;
                        }
                    }
                }
                return true;
            }
            case MCM_HOOK_UNIT_MOUNT:
            {
                if (args->size < sizeof(McmHookUnitMount))
                    return false;
                auto* h = static_cast<McmHookUnitMount*>(const_cast<McmHookArgs*>(args));
                Unit* unit = static_cast<Unit*>(h->unit);
                if (unit->GetRace() == RACE_TAUREN)
                    unit->RemoveAurasDueToSpell(12566);
                return true;
            }
            case MCM_HOOK_PLAYER_CAST_REQUEST:
            {
                if (args->size < sizeof(McmHookPlayerCastRequest))
                    return false;
                auto* h = static_cast<McmHookPlayerCastRequest*>(const_cast<McmHookArgs*>(args));
                // Plainsrunning ends when a tauren casts anything that is not castable while mounted
                Player* player = static_cast<Player*>(h->player);
                if (player->GetRace() == RACE_TAUREN && !static_cast<SpellEntry const*>(h->spell_info)->HasAttribute(SPELL_ATTR_ALLOW_WHILE_MOUNTED))
                    player->RemoveAurasDueToSpell(12566);
                return true;
            }
            case MCM_HOOK_SPELL_APPLY_AURA_EFFECT:
            {
                if (args->size < sizeof(McmHookSpellApplyAuraEffect))
                    return false;
                auto* h = static_cast<McmHookSpellApplyAuraEffect*>(const_cast<McmHookArgs*>(args));
                // Plainsrunning (tauren): 12566 triggers 12567, which triggers 12568, each a faster
                // stage that holds only while the tauren keeps moving and depends on the riding skill.
                uint32 const spellId = static_cast<SpellEntry const*>(h->spell_info)->Id;
                if (spellId < 12566 || spellId > 12568)
                    return true;

                SpellEffectIndex const effIdx = SpellEffectIndex(h->effect);
                Player* player = static_cast<Unit*>(h->target)->ToPlayer();
                if (!player)
                {
                    h->cancel = 1;
                    return true;
                }

                bool const expert = player->GetSkillValue(SKILL_RIDING) == 150;
                if (spellId == 12566)
                {
                    if (player->GetRace() != RACE_TAUREN)
                    {
                        player->RemoveSpell(12566, false, false);
                        h->cancel = 1;
                    }
                    else if (player->InBattleGround())
                    {
                        player->RemoveAurasDueToSpell(12566);
                        ChatHandler(player).SendSysMessage("|cffff8040Plainsrunning is disabled on Battlegrounds.|r");
                        h->cancel = 1;
                    }
                    else if (!player->HasSkill(SKILL_RIDING))
                    {
                        if (effIdx == EFFECT_INDEX_0)
                            ChatHandler(player).SendSysMessage("|cffff8040You are afraid of high speeds, better learn to ride first.|r");
                        h->cancel = 1;
                    }
                    else if (effIdx == EFFECT_INDEX_1)
                        *h->base_points = expert ? 40 : 20;
                }
                else if (!player->IsMoving())
                {
                    player->RemoveAura(spellId, effIdx);
                    h->cancel = 1;
                }
                else if (spellId == 12567 && effIdx == EFFECT_INDEX_1)
                    *h->base_points = expert ? 60 : 40;
                else if (spellId == 12568 && effIdx == EFFECT_INDEX_0)
                    *h->base_points = expert ? 100 : 60;
                return true;
            }
        }
        return false;
    }
};
}

namespace mod_spells_special
{
    void AddSC_spell_effects();
    void AddSC_general_groups();
}

void Addmod_spells_specialScripts()
{
    using namespace mod_spells_special;
    if (!sConfig.GetBoolDefault("mod-spells-special.Enable", true))
    {
        sLog.outString("[mod-spells-special] disabled by mod-spells-special.Enable -- no script registered");
        return;
    }
    mod_spells_special::AddSC_spell_effects();
    mod_spells_special::AddSC_general_groups();
    RegisterSpecialScripts();
    RegisterTurtleScripts();
    McmWantHook(MCM_HOOK_UNIT_DAMAGE_TAKEN);
    McmWantHook(MCM_HOOK_UNIT_MOUNT);
    McmWantHook(MCM_HOOK_PLAYER_CAST_REQUEST);
    McmWantHook(MCM_HOOK_SPELL_APPLY_AURA_EFFECT);
    new PlainsrunningSeams();
    sLog.outString("[mod-spells-special] Tortoise special and turtle scripts registered from the module");
}
