// SPDX-License-Identifier: GPL-2.0-or-later
// What every battleground uses: spirit guides, faction banners and the flag click spell of the neutral banners.
#include "scriptPCH.h"
#include "Player.h"
#include "ScriptObjects.h"
#include <map>
#include <mutex>
#include "Config/Config.h"

void AddSC_battleground();

namespace
{
    // Whoever leaves a battleground gets full health and mana, loses the mount and gets back the Soul Shards spent there.
    class ModBgCommonLeaving : public PlayerScript
    {
    public:
        ModBgCommonLeaving() : PlayerScript("mod_bg_common_leaving", { PLAYERHOOK_ON_BEFORE_TELEPORT }) {}

        void OnBeforeTeleport(Player* player, uint32 mapId, float /*x*/, float /*y*/, float /*z*/, float /*orientation*/) override
        {
            MapEntry const* target = sMapStorage.LookupEntry<MapEntry>(mapId);
            if (!target || !player->IsInWorld() || mapId == player->GetMapId())
                return;

            std::lock_guard<std::mutex> guard(m_lock);
            if (target->IsBattleGround())
            {
                if (!player->GetMap()->IsBattleGround())
                    m_shards[player->GetObjectGuid()] = player->GetItemCount(ITEM_SOUL_SHARD_ID);
                return;
            }

            if (!player->GetMap()->IsBattleGround())
                return;

            if (player->IsAlive())
            {
                player->SetHealth(player->GetMaxHealth());
                if (player->GetPowerType() == POWER_MANA)
                    player->SetPower(POWER_MANA, player->GetMaxPower(POWER_MANA));
                player->RemoveSpellsCausingAura(SPELL_AURA_MOUNTED);
            }

            auto const itr = m_shards.find(player->GetObjectGuid());
            if (itr == m_shards.end())
                return;

            uint32 const count = player->GetItemCount(ITEM_SOUL_SHARD_ID);
            if (count < itr->second)
                player->AddItem(ITEM_SOUL_SHARD_ID, itr->second - count);
            m_shards.erase(itr);
        }

    private:
        static uint32 const ITEM_SOUL_SHARD_ID = 6265;
        std::mutex m_lock;
        std::map<ObjectGuid, uint32> m_shards;
    };
}

void Addmod_bg_commonScripts()
{
    if (!sConfig.GetBoolDefault("mod-bg-common.Enable", true))
    {
        sLog.outString("[mod-bg-common] disabled by mod-bg-common.Enable");
        return;
    }
    AddSC_battleground();
    new ModBgCommonLeaving();
}
