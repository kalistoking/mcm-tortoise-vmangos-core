// SPDX-License-Identifier: GPL-2.0-or-later
// April Fools' Day of Tortoise WoW, on while the saved variable 42000 (`variables`) is not 0: purring turns the player into
// a cat, vendors may offer Thunderfury, some NPCs dance, critters are nearly immortal, every helmet looks the same and every
// mount is one of two.
#include "scriptPCH.h"
#include "ScriptObjects.h"
#include "Config/Config.h"
#include "Mcm/McmExtensions.h"
#include "Mcm/McmHooks.h"

namespace
{
    uint32 const VAR_APRIL_FOOLS = 42000;
    uint32 const ITEM_THUNDERFURY = 19019;
    uint32 const ITEM_SHOWN_HELMET = 51050;
    uint32 const CRITTER_HEALTH = 100000000;

    bool IsAprilFools()
    {
        return sObjectMgr.GetSavedVariable(VAR_APRIL_FOOLS, 0) != 0;
    }

    template<class T>
    T* Args(McmHookArgs const* args)
    {
        return args->size >= sizeof(T) ? static_cast<T*>(const_cast<McmHookArgs*>(args)) : nullptr;
    }

    class AprilFoolsWorld : public WorldScript
    {
    public:
        AprilFoolsWorld() : WorldScript("mod-event-april-fools_world") {}

        bool OnMcmHook(uint32 id, McmHookArgs const* args) override
        {
            if (!args)
                return false;

            switch (id)
            {
                case MCM_HOOK_VENDOR_FIRST_ITEM:
                    if (auto* hook = Args<McmHookVendorFirstItem>(args))
                        if (IsAprilFools() && urand(0, 10) == 0)
                        {
                            hook->item = ITEM_THUNDERFURY;
                            hook->price = 100;
                            hook->durability = 1;
                            hook->buy_count = 1;
                        }
                    break;
                case MCM_HOOK_VENDOR_BUY:
                    if (auto* hook = Args<McmHookVendorBuy>(args))
                        if (hook->item == ITEM_THUNDERFURY && IsAprilFools())
                        {
                            static_cast<Player*>(hook->player)->GetSession()->SendNotification("The merchant thinks you're a lousy adventurer for trying to steal.");
                            static_cast<Creature*>(hook->creature)->HandleEmote(EMOTE_ONESHOT_NO);
                            hook->refused = 1;
                        }
                    break;
                case MCM_HOOK_PLAYER_GOSSIP_HELLO:
                    if (auto* hook = Args<McmHookPlayerGossipHello>(args))
                        if (IsAprilFools() && urand(0, 8) == 1)
                            static_cast<Creature*>(hook->creature)->HandleEmote(EMOTE_STATE_DANCE);
                    break;
                case MCM_HOOK_MOUNT_DISPLAY:
                    if (auto* hook = Args<McmHookMountDisplay>(args))
                        if (IsAprilFools())
                            hook->display = urand(0, 1) ? 18523 : 18524;
                    break;
                case MCM_HOOK_CREATURE_HEALTH:
                    if (auto* hook = Args<McmHookCreatureHealth>(args))
                        if (static_cast<Creature*>(hook->creature)->GetCreatureInfo()->type == CREATURE_TYPE_CRITTER && IsAprilFools())
                            hook->health = hook->base_health = CRITTER_HEALTH;
                    break;
                case MCM_HOOK_SHOWN_ITEM_ENTRY:
                    if (auto* hook = Args<McmHookShownItemEntry>(args))
                        if (static_cast<Item const*>(hook->item)->GetProto()->InventoryType == INVTYPE_HEAD && IsAprilFools())
                            hook->entry = ITEM_SHOWN_HELMET;
                    break;
                default:
                    break;
            }
            return false;
        }
    };

    class AprilFoolsPlayer : public PlayerScript
    {
    public:
        AprilFoolsPlayer() : PlayerScript("mod-event-april-fools_player", { PLAYERHOOK_ON_TEXT_EMOTE }) {}

        void OnTextEmote(Player* player, uint32 textEmote, uint32 /*emoteNum*/, ObjectGuid /*guid*/) override
        {
            if (textEmote != TEXTEMOTE_PURR || !IsAprilFools())
                return;
            uint32 const cats[] = { 5585, 9989, 18628 };
            player->SetDisplayId(cats[urand(0, 2)]);
        }
    };
}

void Addmod_event_april_foolsScripts()
{
    if (!sConfig.GetBoolDefault("mod-event-april-fools.Enable", true))
    {
        sLog.outString("[mod-event-april-fools] disabled by mod-event-april-fools.Enable -- the variable 42000 does nothing");
        return;
    }
    for (uint32 hook : { MCM_HOOK_VENDOR_FIRST_ITEM, MCM_HOOK_VENDOR_BUY, MCM_HOOK_MOUNT_DISPLAY, MCM_HOOK_CREATURE_HEALTH, MCM_HOOK_SHOWN_ITEM_ENTRY })
        McmWantHook(hook);
    new AprilFoolsWorld();
    new AprilFoolsPlayer();
    sLog.outString("[mod-event-april-fools] April Fools' Day registered");
}
