// SPDX-License-Identifier: GPL-2.0-or-later
// Mirage Raceway's scripts, registered from the module: the core has no copy of them.
// The legacy Script + RegisterSelf registers each under the script_name
// the world database gives it.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ModuleCpp.h"
#include "ScriptObjects.h"
#include "Mcm/McmHooks.h"
#include "Player.h"
#include "Spell.h"
#include "SpellEntry.h"
#include "WorldSession.h"

namespace mod_event_mirage_raceway
{
    void AddSC_mirage_raceway();
    void AddSC_mirage_raceway_without_rows();
}

namespace
{
// The pet bar of a Car Controller: the player is the caster of the spell, the controller only carries the cooldown.
void CarControllerCast(Player* player, Creature* car, SpellEntry const* spellInfo, Unit* target)
{
    if (player->IsRooted())
    {
        Spell::SendCastResult(player, spellInfo, SPELL_FAILED_ROOTED);
        return;
    }

    Spell* spell = new Spell(player, spellInfo, true);
    spell->m_targets.setUnitTarget(spellInfo->Id == 1953 ? player : target);    // Blink moves the player

    SpellCastResult result = spell->CheckPetCast(target);
    if (result == SPELL_CAST_OK && !car->IsSpellReady(spellInfo))
        result = SPELL_FAILED_NOT_READY;

    if (result != SPELL_CAST_OK)
    {
        Spell::SendCastResult(player, spellInfo, result);
        delete spell;
        return;
    }

    spell->prepare();
    car->AddCooldown(spellInfo, nullptr, false, 20 * IN_MILLISECONDS);
    player->SendSpellCooldown(spellInfo->Id, std::chrono::seconds(20), car->GetObjectGuid());
}

class RaceCarSeams : public WorldScript
{
public:
    RaceCarSeams() : WorldScript("mod-event-mirage-raceway_RaceCarSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_PET_BAR_CAST:
            {
                if (args->size < sizeof(McmHookPetBarCast))
                    return false;
                auto* h = static_cast<McmHookPetBarCast*>(const_cast<McmHookArgs*>(args));
                Creature* car = static_cast<Unit*>(h->pet)->ToCreature();
                // the gnome and goblin Car Controllers
                if (!car || (car->GetEntry() != 50529 && car->GetEntry() != 50531))
                    return false;
                CarControllerCast(static_cast<Player*>(h->player), car, static_cast<SpellEntry const*>(h->spell),
                                  static_cast<Unit*>(h->target));
                h->handled = 1;
                return true;
            }
            case MCM_HOOK_TARGETS_ANY_PLAYER:
            {
                if (args->size < sizeof(McmHookTargetsAnyPlayer))
                    return false;
                auto* h = static_cast<McmHookTargetsAnyPlayer*>(const_cast<McmHookArgs*>(args));
                // the gnome and goblin race cars: their harmful spells target players, friend or foe
                uint32 const mount = static_cast<Unit*>(h->unit)->GetMountID();
                if (mount == 2490 || mount == 18320)
                    h->any_player = 1;
                return true;
            }
            case MCM_HOOK_DISMOUNT_COMMAND:
            {
                if (args->size < sizeof(McmHookDismountCommand))
                    return false;
                auto* h = static_cast<McmHookDismountCommand*>(const_cast<McmHookArgs*>(args));
                Player* player = static_cast<Player*>(h->player);
                uint32 const mount = player->GetUInt32Value(UNIT_FIELD_MOUNTDISPLAYID);
                if (mount == 2490 || mount == 10318)    // the race cars
                {
                    player->GetSession()->SendNotification("You can't dismount while racing!");
                    h->refuse = 1;
                }
                return true;
            }
        }
        return false;
    }
};
}

void Addmod_event_mirage_racewayScripts()
{
    // conf/mod-event-mirage-raceway.conf: off, nothing is registered -- the world database's names find no script.
    if (!sConfig.GetBoolDefault("mod-event-mirage-raceway.Enable", true))
    {
        sLog.outString("[mod-event-mirage-raceway] disabled by mod-event-mirage-raceway.Enable -- no script registered");
        return;
    }
    if (ModuleCppEnabled("mod-event-mirage-raceway"))
    {
        mod_event_mirage_raceway::AddSC_mirage_raceway();
    }
    // the rows cannot say this, so it does not follow the C++ switch
    mod_event_mirage_raceway::AddSC_mirage_raceway_without_rows();
    McmWantHook(MCM_HOOK_PET_BAR_CAST);
    McmWantHook(MCM_HOOK_TARGETS_ANY_PLAYER);
    McmWantHook(MCM_HOOK_DISMOUNT_COMMAND);
    new RaceCarSeams();
    sLog.outString("[mod-event-mirage-raceway] Mirage Raceway's scripts registered from the module");
}
