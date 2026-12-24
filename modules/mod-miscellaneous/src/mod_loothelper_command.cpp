// SPDX-License-Identifier: GPL-2.0-or-later
// The .loothelper command: a developer summons the creature that shows another creature's loot.
#include "Chat.h"
#include "LootHelperAI.h"
#include "Player.h"
#include "ScriptObjects.h"
#include "WorldSession.h"

#include <cstdlib>

namespace
{
    constexpr uint32 NPC_LOOT_HELPER = 1001000;

    bool HandleLootHelper(ChatHandler* handler, char* args)
    {
        Player* player = handler->GetSession() ? handler->GetSession()->GetPlayer() : nullptr;
        if (!player)
            return false;

        uint32 entry = 0;
        if (Creature* target = player->GetSelectedCreature())
            entry = target->GetEntry();
        else
        {
            char* end = nullptr;
            unsigned long const value = args && *args ? std::strtoul(args, &end, 10) : 0;
            if (!end || end == args || (*end && *end != ' '))
            {
                handler->PSendSysMessage("Error: no creature selected and no entry provided");
                return false;
            }
            entry = uint32(value);
        }

        Creature* lootHelper = player->SummonCreature(NPC_LOOT_HELPER, player->GetPositionX(), player->GetPositionY(),
            player->GetPositionZ(), player->GetOrientation(), TEMPSUMMON_CORPSE_TIMED_DESPAWN, 1000 * 60 * 5);
        npc_loothelperAI* loothelperAi = lootHelper ? dynamic_cast<npc_loothelperAI*>(lootHelper->AI()) : nullptr;
        if (!loothelperAi)
        {
            handler->PSendSysMessage("System Error: failed to create loot helper");
            return true;
        }

        loothelperAi->SetCreatureEntry(entry);
        return true;
    }

    class ModLootHelperCommand : public CommandScript
    {
    public:
        ModLootHelperCommand() : CommandScript("mod-miscellaneous_loothelper_command") {}
        std::vector<ChatCommand> GetCommands() const override
        {
            ChatCommand command("loothelper", SEC_DEVELOPER, false, nullptr, "", nullptr);
            command.ModuleHandler = &HandleLootHelper;
            return { command };
        }
    };
}

namespace mod_miscellaneous
{
    void AddSC_loothelper_command()
    {
        new ModLootHelperCommand();
    }
}
