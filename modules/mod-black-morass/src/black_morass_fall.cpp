// SPDX-License-Identifier: GPL-2.0-or-later
// Black Morass lies above an endless drop: a player below -250 is taken out of it (half health, then the
// graveyard) instead of falling to the core's general limit of -500. The lowest floor is about -232.6.
#include "scriptPCH.h"
#include "Mcm/McmHookCall.h"

namespace mod_black_morass
{

constexpr uint32 MAP_BLACK_MORASS = 269;
constexpr float FALL_LIMIT_Z = -250.0f;

class black_morass_fall : public PlayerScript
{
public:
    black_morass_fall() : PlayerScript("black_morass_fall") {}

    void OnUpdate(Player* player, uint32 /*diff*/) override
    {
        if (player->GetMapId() != MAP_BLACK_MORASS || player->GetPositionZ() >= FALL_LIMIT_Z)
            return;

        if (!player->IsInWorld() || player->IsBeingTeleported())
            return;

        // the same question the core asks at its own limit: may this fall hurt
        bool noDamage = false;
        // fired without McmHookWanted: the core does not export its table to a module
        McmHookPlayerEnvDamage hook;
        McmHookInit(hook, MCM_HOOK_PLAYER_ENV_DAMAGE);
        hook.player = player;
        hook.stage = 2;
        hook.type = uint32(DAMAGE_FALL_TO_VOID);
        McmFireHook(hook);
        noDamage = hook.veto != 0;

        if (player->IsAlive() && !noDamage)
        {
            player->EnvironmentalDamage(DAMAGE_FALL_TO_VOID, player->GetHealth() / 2);
            if (!player->IsAlive())
            {
                player->KillPlayer();
                player->BuildPlayerRepop();
            }
        }

        player->RepopAtGraveyard();
    }
};

void AddSC_black_morass_fall()
{
    new black_morass_fall();
}

}
