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

// todo: Make sure he's immune to frost damage.

#include "scriptPCH.h"
#include "naxxramas.h"
#include "MovementGenerator.h"

enum SapphironData
{
    EMOTE_BREATH       = 7213,
    EMOTE_ENRAGE       = 2384,

    SPELL_ICEBOLT       = 28522,
    SPELL_STUN_IMMUNE   = 28782,

    // SPELL_SUMM_ICEBLOCK = 28535, // we manually summon an iceblock in SpellHitTarget

    //SPELL_FROST_BREATH = 29318,
    SPELL_FROST_BREATH        = 28524, // triggers the damage and explosion visual, 7sec cast
    SPELL_FROST_BREATH_DUMMY  = 30101, // shows the falling ball thing

    SPELL_FROST_AURA   = 28529,
    SPELL_LIFE_DRAIN   = 28542,
    SPELL_BESERK       = 26662,
    SPELL_CLEAVE        = 19983,
    SPELL_TAIL_SWEEP    = 15847,

    // each blizzard has 30sec duration supposedly
    SPELL_SUMMON_BLIZ1      = 28561, // summons creature 16474
    SPELL_SUMMON_BLIZ2      = 28560, // unimplemented script effect
    SPELL_BLIZZARD_PERIODIC = 28534, // triggers 28547 every 3 second
    SPELL_BLIZZARD          = 28547, // deals dmg every 2 seconds. Stationary, lasts for 15sec

    SPELL_PERIODIC_BUFFET   = 29327, // periodically does 29328
    SPELL_WING_BUFFET       = 29328, // is it the spell he does on takeoff, or another one?

    SPELL_SAPPHIRON_DIES = 29357, // adds camera-shake.

    GO_ICEBLOCK = 181247,

    MOVE_POINT_LIFTOFF = 1,
    MOVE_POINT_FLYPOINT = 2,

    NPC_WING_BUFFET = 17025,
    NPC_BLIZZARD = 16474
};

enum Events
{
    EVENT_MOVE_TO_FLY = 1,
    EVENT_LIFTOFF = 2,
    EVENT_LAND = 3,
    EVENT_LANDED = 4,
    EVENT_ICEBOLT = 5,
    EVENT_BLIZZARD = 6,
    EVENT_LIFEDRAIN = 7,
    EVENT_TAIL_SWEEP = 8,
    EVENT_CLEAVE = 9,
    EVENT_FROST_BREATH_DUMMY = 10,
    EVENT_FROST_BREATH_CAST = 11,
    EVENT_CHECK_EVADE = 12
};

enum Phase
{
    PHASE_GROUND     = 1,
    PHASE_LIFT_OFF   = 2,
    PHASE_AIR_BOLTS  = 3,
    PHASE_AIR_BREATH = 4,
    PHASE_LANDING    = 5
};

static float const aLiftOffPosition[3] = { 3521.300f, -5237.560f, 138.261f };





// 28542 - Life Drain (Naxx, Sapphiron)
struct SapphironLifeDrainScript : SpellScript
{
    void OnSetTargetMap(Spell* spell, SpellEffectIndex /*effIdx*/, uint32& /*targetMode*/, float& /*radius*/, uint32& unMaxTargets, bool& /*selectClosestTargets*/) const final
    {
        unMaxTargets = urand(7, 10);
    }
};

SpellScript* GetScript_SapphironLifeDrain(SpellEntry const*)
{
    return new SapphironLifeDrainScript();
}

struct sapphiron_birthAI : public GameObjectAI
{
    instance_naxxramas* m_pInstance;

    explicit sapphiron_birthAI(GameObject* pGo) : GameObjectAI(pGo)
    {
        m_pInstance = (instance_naxxramas*)me->GetInstanceData();
    }

    bool OnUse(Unit* user) override
    {
        if (!user || !user->IsPlayer() || !user->IsAlive() || ((Player*)user)->IsGameMaster())
            return false;

        if (!m_pInstance)
            return false;

        // Only trigger if encounter hasn't started yet
        if (m_pInstance->GetData(TYPE_SAPPHIRON) != NOT_STARTED)
            return false;

        // Don't trigger if Sapphiron already exists
        if (m_pInstance->GetSingleCreatureFromStorage(NPC_SAPPHIRON))
            return false;

        m_pInstance->SetData(TYPE_SAPPHIRON, SPECIAL);

        // Play bones animation that construct Sapphiron
        // It appears, when you assign a cpp script, need to call this manually
        me->SendObjectDeSpawnAnim();

        return true;
    }
};

GameObjectAI* GetAI_sapphiron_birth(GameObject* pGo)
{
    return new sapphiron_birthAI(pGo);
}

void AddSC_boss_sapphiron()
{
    Script* pNewScript;

    pNewScript = new Script;
    pNewScript->Name = "spell_sapphiron_life_drain";
    pNewScript->GetSpellScript = &GetScript_SapphironLifeDrain;
    pNewScript->RegisterSelf();

    pNewScript = new Script;
    pNewScript->Name = "go_sapphiron_birth";
    pNewScript->GOGetAI = &GetAI_sapphiron_birth;
    pNewScript->RegisterSelf();
}
