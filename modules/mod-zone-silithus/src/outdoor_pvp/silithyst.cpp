// SPDX-License-Identifier: GPL-2.0-or-later
// The silithyst a player carries for the outdoor PvP: the mound that gives it and the carrier's aura.
#include "scriptPCH.h"
#include "ZoneScriptMgr.h"

namespace mod_zone_silithus
{
namespace
{
// go_silithyste
bool GOHello_go_silithyste(Player* pPlayer, GameObject* pGo)
{
    if (!pPlayer || !pGo)
        return true;

    if (pPlayer->HasAura(29519, EFFECT_INDEX_0))
    {
        return true;
    }

    pPlayer->CastSpell(pPlayer, 29519, true);

    sLog.Out(LOG_BG, LOG_LVL_BASIC, "%s [%u:%u:'%s'] reprend une Silithyst d'un monticule",
             pPlayer->GetName(),
             pPlayer->GetGUIDLow(), pPlayer->GetSession()->GetAccountId(), pPlayer->GetSession()->GetRemoteAddress().c_str());

    if (pGo->GetEntry() == 181597)
    {
        pGo->SetLootState(GO_JUST_DEACTIVATED);
        pGo->AddObjectToRemoveList();
    }
    else
    {
        pGo->SetLootState(GO_JUST_DEACTIVATED);
    }

    return true;
}

// Tortoise spell_special.cpp:389
struct spell_silithyst : public AuraScript
{
    void OnAfterApply(Aura* aura, bool apply) override
    {
        Unit* target = aura->GetTarget();
        if (target->GetTypeId() != TYPEID_PLAYER)
            return;

        Player* player = target->ToPlayer();
        if (player->GetZoneId() != 1377)
            return;

        uint32 const buffSpell = player->GetTeam() == ALLIANCE ? 29894 : 29895;
        if (apply)
        {
            player->CastSpell(player, buffSpell, true);
            return;
        }

        player->RemoveAurasDueToSpell(buffSpell);
        AuraRemoveMode const removeMode = aura->GetRemoveMode();
        if (removeMode == AURA_REMOVE_BY_CANCEL || removeMode == AURA_REMOVE_BY_DEATH || removeMode == AURA_REMOVE_BY_DISPEL)
            if (ZoneScript* zoneScript = player->GetZoneScript())
                zoneScript->HandleDropFlag(player, aura->GetId());
    }
};

AuraScript* GetAuraScript_silithyst(SpellEntry const*)
{
    return new spell_silithyst();
}
} // namespace

void AddSC_silithyst()
{
    Script* script = new Script;
    script->Name = "go_silithyste";
    script->pGOHello = &GOHello_go_silithyste;
    script->RegisterSelf();

    script = new Script;
    script->Name = "spell_silithyst";
    script->GetAuraScript = &GetAuraScript_silithyst;
    script->RegisterSelf();
}
} // namespace mod_zone_silithus
