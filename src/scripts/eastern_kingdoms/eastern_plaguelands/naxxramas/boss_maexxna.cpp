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

/* ScriptData
SDName: Boss_Maexxna
SD%Complete:
SDComment:
SDCategory: Naxxramas
EndScriptData */

#include "scriptPCH.h"
#include "naxxramas.h"
#include <random>
#include <algorithm>
#include <array>

enum MaexxnaData
{
    EMOTE_BOSS_GENERIC_ENRAGE   = 2384,

    SPELL_WEBWRAP               = 28622,

    SPELL_WEBSPRAY              = 29484,
    SPELL_POISONSHOCK           = 28741,
    SPELL_NECROTICPOISON        = 28776,    // 90% reduced healing. Dispelllable
    SPELL_ENRAGE                = 28747,    // 30% enrage

    SPELL_SUMMON_SPIDERLING     = 29434,

    SPELL_DOUBLE_ATTACK = 19818,            // seems it adds an aura, must be removed manually?

    //SPELL_WEBWRAP = 28622,
    SPELL_WEBWRAP_2 = 28673,                // does an attack animation, purpose unknown

    NPC_WEB_WRAP = 16486,
    NPC_SPIDERLING = 17055,

    // SPELL_SUMMON_SPIDERLING_1 = 29434,                   // works.
    // SPELL_SUMMON_SPIDERLING_2 = 30076,                   // works

    SPELL_SUMMON_WEB_WRAP     = 28627,
    /*
    SPELL_WEB_WRAP_UNKNOWN   = 28617,
    SPELL_WEB_WRAP_1         = 28618,
    SPELL_WEB_WRAP_2         = 28619,
    SPELL_WEB_WRAP_3         = 28620,
    SPELL_WEB_WRAP_4         = 28621,
    SPELL_WEB_WRAP_TRIGGERED = 28622, //triggered by SPELL_WEB_WRAP_1-4
    SPELL_CLEAR_WEB_WRAP     = 28628,
    SPELL_CLEAR_WEB_WRAP     = 28629,
    */

    MAX_SPIDERLINGS         = 10, // 8 in cmangos, should be 10
    MAX_WEB_WRAP_POSITIONS  = 3
};






// 29484 - Web Spray (Naxx, Maexxna)
struct MaexxnaWebSprayScript : SpellScript
{
    bool OnCheckTarget(Spell const* /*spell*/, Unit* target, SpellEffectIndex /*eff*/) const final
    {
        // Maexxna Web Spray should not hit players under Web Wrap or Petrification
        if (target->HasAura(17624) || target->HasAura(28622))
            return false;
        return true;
    }
};

SpellScript* GetScript_MaexxnaWebSpray(SpellEntry const*)
{
    return new MaexxnaWebSprayScript();
}

// 28434 - Spider Web (Naxx, Maexxna)
struct MaexxnaSpiderWebScript : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetUnitTarget())
        {
            // see boss_maexxnaAI::DoCastWebWrap() for some info on this rather weird implementation
            float dx = spell->GetUnitTarget()->GetPositionX() - spell->m_caster->GetPositionX();
            float dy = spell->GetUnitTarget()->GetPositionY() - spell->m_caster->GetPositionY();
            float dist = sqrt((dx * dx) + (dy * dy));
            float yDist = spell->m_caster->GetPositionZ() - spell->GetUnitTarget()->GetPositionZ();
            float horizontalSpeed = dist / 1.5f;
            float verticalSpeed = 12.0f + (yDist*0.5f);
            float angle = spell->GetUnitTarget()->GetAngle(spell->m_caster->GetPositionX(), spell->m_caster->GetPositionY());

            // set immune anticheat and calculate speed
            if (Player* plr = spell->GetUnitTarget()->ToPlayer())
                plr->SetLaunched(true);

            spell->GetUnitTarget()->KnockBack(angle, horizontalSpeed, verticalSpeed);
            return false;
        }
        return true;
    }
};

SpellScript* GetScript_MaexxnaSpiderWeb(SpellEntry const*)
{
    return new MaexxnaSpiderWebScript();
}

void AddSC_boss_maexxna()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_maexxna_web_spray";
    pNewScript->GetSpellScript = &GetScript_MaexxnaWebSpray;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "spell_maexxna_spider_web";
    pNewScript->GetSpellScript = &GetScript_MaexxnaSpiderWeb;
    pNewScript->RegisterSelf();
}
