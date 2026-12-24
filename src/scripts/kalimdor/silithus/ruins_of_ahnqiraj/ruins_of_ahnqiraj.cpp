/* Copyright (C) 2006 - 2010 ScriptDev2 <https://scriptdev2.svn.sourceforge.net/>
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
SDName: Ruins of Ahn'Qiraj
SD%Complete: 80
SDComment: fix flesh hunter's spell_consume in core and remove hacks, find right explode spell for anubisath guardian
SDCategory: Ruins of Ahn'Qiraj
EndScriptData */

/* ContentData
mob_anubisath_guardian
mob_flesh_hunter
EndContentData */

#include "scriptPCH.h"
#include "CreatureGroups.h"
#include "ruins_of_ahnqiraj.h"

// Anubisath guardian
enum
{
    SPELL_METEOR        =   24340,
    SPELL_PLAGUE        =   22997,
    SPELL_SHADOW_STORM  =   26546,
    SPELL_THUNDER_CLAP  =   26554,
    SPELL_REFLECT_ARFR  =   13022,
    SPELL_REFLECT_FSSH  =   19595,
    SPELL_ENRAGE        =   8269, //8559,
    SPELL_EXPLODE       =   25699,
    SPELL_INIT_EXPLODE  =   25698,

    EMOTE_FRENZY        =   10677,

    NPC_ANU_WARRIOR     =   15537,
    NPC_ANU_SWARM       =   15538,

    OBJ_SMALL_OBSIDIAN_CHUNK = 181068
};





// Flesh hunter

enum
{
    SPELL_TRASH         =   3391,
    SPELL_CONSUME       =   25371, //26186, //25371,
    SPELL_CONSUME_HEAL  =   25378,
    SPELL_POISON_BOLT   =   25424,
    SPELL_CONSUME_DMG   =   25373,
    SPELL_SPLIT         =   25383,
};


enum
{
    SPELL_VENOM_SPIT    =   25497,
    SPELL_RETALIATION   =   22857,
};


enum
{
    SPELL_CLOUD_OF_DISEASE    =   17742,
};


enum
{
    SPELL_SUNDERING_CLEAVE    =   25174,
};



enum
{
    SPELL_TRAMPLE    =   5568,
    SPELL_UPPERCUT2  =   10966,
    SPELL_VENGEANCE  =   25164,
};


/*******************/
enum
{
    SPELL_CHARGE_STINGER          =   25190,
};


enum
{
    SAY_TUUBID_KILL       =   -1900117,
    SPELL_ATTACK_ORDER    =   25471,
    SPELL_CLEAVE_T        =   26350,
    SPELL_SUNDER_ARMOR    =   24317,
    LINK_GROUP_TUUBID     =   115,
};


enum
{
    SPELL_ENRAGE_QW       =   8599,
    SPELL_THUNDERCLAP     =   15588,
    SPELL_UPPERCUT        =   10966,
    NPC_TUUBID            =   15392,
};


enum
{
    SPELL_CLEAVE       =   20684,
};


/*******************/













// 25676 - Drain Mana (Obsidian Destroyer)
// 25754 - Drain Mana (Moam)
struct AQ20DrainManaScript : SpellScript
{
    void OnSetTargetMap(Spell* spell, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const final
    {
        unMaxTargets = 6;
    }

    bool OnCheckTarget(Spell const* /*spell*/, Unit* target, SpellEffectIndex /*eff*/) const final
    {
        // Avoid targeting players with no mana
        if (target->GetPowerType() != POWER_MANA || target->GetPowerPercent(POWER_MANA) < 1.0f)
            return false;
        return true;
    }
};

SpellScript* GetScript_AQ20DrainMana(SpellEntry const*)
{
    return new AQ20DrainManaScript();
}

// 25599 - Thundercrash
struct RajaxxThundercrashScript : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex effIdx) const final
    {
        if (effIdx == EFFECT_INDEX_0 && spell->GetUnitTarget())
        {
            // percent from health with min
            int32 damage = spell->GetUnitTarget()->GetHealth() / 2;
            if (damage < 200)
                damage = 200;

#if SUPPORTED_CLIENT_BUILD >= CLIENT_BUILD_1_11_2
            spell->damage = damage;
#else
            spell->m_caster->CastCustomSpell(spell->GetUnitTarget(), 25598, damage, {}, {}, true);
#endif
        }
        return true;
    }
};

SpellScript* GetScript_RajaxxThundercrash(SpellEntry const*)
{
    return new RajaxxThundercrashScript();
}

void AddSC_ruins_of_ahnqiraj()
{
    Script* newscript;
    newscript = new Script;
    newscript->Name = "spell_aq20_drain_mana";
    newscript->GetSpellScript = &GetScript_AQ20DrainMana;
    newscript->RegisterSelf();

    newscript = new Script;
    newscript->Name = "spell_rajaxx_thundercrash";
    newscript->GetSpellScript = &GetScript_RajaxxThundercrash;
    newscript->RegisterSelf();
}
