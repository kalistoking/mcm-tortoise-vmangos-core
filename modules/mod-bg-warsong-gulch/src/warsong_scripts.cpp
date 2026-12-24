// Spell and gameobject scripts of Warsong Gulch.

#include "BattleGroundWS.h"
#include "GameObject.h"
#include "GameObjectAI.h"
#include "Map.h"
#include "Player.h"
#include "ScriptMgr.h"
#include "Spell.h"
#include "SpellAuraDefines.h"

namespace
{
enum
{
    GO_WSG_DROPPED_SILVERWING_FLAG = 179785,
    GO_WSG_DROPPED_WARSONG_FLAG    = 179786,
    GO_WSG_SILVERWING_FLAG         = 179830,
    GO_WSG_WARSONG_FLAG            = 179831,

    AT_WSG_SILVERWING_FLAG         = 3646,
    AT_WSG_WARSONG_FLAG            = 3647
};

// 23383 Alliance Flag Click, 23384 Horde Flag Click: a click on a flag lying on the ground
struct spell_warsong_flag_click : public SpellScript
{
    bool OnEffectExecute(Spell* spell, SpellEffectIndex /*effIdx*/) const override
    {
        GameObject* flag = spell->m_casterGo;
        Player* player = flag ? ToPlayer(spell->GetUnitTarget()) : nullptr;
        if (!player || !player->CanUseBattleGroundObject())
            return false;

        BattleGround* bg = player->GetBattleGround();
        if (!bg)
            return false;

        if (flag->GetEntry() != GO_WSG_DROPPED_SILVERWING_FLAG && flag->GetEntry() != GO_WSG_DROPPED_WARSONG_FLAG)
            return false;

        if (bg->GetTypeID() == BATTLEGROUND_WS)
            bg->EventPlayerClickedOnFlag(player, flag);

        player->RemoveSpellsCausingAura(SPELL_AURA_MOD_STEALTH);
        player->RemoveSpellsCausingAura(SPELL_AURA_MOD_INVISIBILITY);
        flag->Delete();
        return false;
    }
};

// a flag at its base: a carrier of the other flag who comes close captures
struct go_wsg_flagAI : public GameObjectAI
{
    explicit go_wsg_flagAI(GameObject* go) : GameObjectAI(go) {}

    uint32 m_checkForPlayerTimer = 0;

    void UpdateAI(uint32 const diff) override
    {
        if (m_checkForPlayerTimer >= diff)
        {
            m_checkForPlayerTimer -= diff;
            return;
        }
        m_checkForPlayerTimer = 1000;

        Map* map = me->FindMap();
        if (!map)
            return;

        for (auto const& itr : map->GetPlayers())
        {
            Player* player = itr.getSource();
            if (!player || !player->IsWithinDistInMap(me, 3.0f))
                continue;

            BattleGround* bg = player->GetBattleGround();
            if (!bg)
                continue;

            if (me->GetEntry() == GO_WSG_SILVERWING_FLAG)
            {
                if (player->HasAura(BG_WS_SPELL_WARSONG_FLAG))
                    bg->HandleAreaTrigger(player, AT_WSG_SILVERWING_FLAG);
            }
            else if (me->GetEntry() == GO_WSG_WARSONG_FLAG)
            {
                if (player->HasAura(BG_WS_SPELL_SILVERWING_FLAG))
                    bg->HandleAreaTrigger(player, AT_WSG_WARSONG_FLAG);
            }
        }
    }
};

SpellScript* GetScript_spell_warsong_flag_click(SpellEntry const*)
{
    return new spell_warsong_flag_click();
}

GameObjectAI* GetAI_go_wsg_flag(GameObject* go)
{
    return new go_wsg_flagAI(go);
}
}

void AddSC_bg_warsong_gulch_scripts()
{
    Script* script = new Script;
    script->Name = "spell_warsong_flag_click";
    script->GetSpellScript = &GetScript_spell_warsong_flag_click;
    script->RegisterSelf();

    script = new Script;
    script->Name = "go_wsg_flag";
    script->GOGetAI = &GetAI_go_wsg_flag;
    script->RegisterSelf();
}
