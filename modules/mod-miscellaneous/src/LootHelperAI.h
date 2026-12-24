#pragma once
#include "ScriptedAI.h"
#include "Creature.h"

// The GM loot helper (.loothelper): a summon that drops the chosen creature's loot again.
// Shared by the command and the gossip script of this module.
class npc_loothelperAI : public ScriptedAI
{
private:
    uint32 lootEntry = 0;
    bool visibleToPlayers = false;
public:
    explicit npc_loothelperAI(Creature* pCreature) : ScriptedAI(pCreature) { npc_loothelperAI::Reset(); }

    uint32 GetCreatureEntry() const { return lootEntry; }
    bool IsVisibleToPlayers() const { return visibleToPlayers; }
    void SetCreatureEntry(uint32 entry) { lootEntry = entry; }
    void SetPlayerVisibility(bool visible)
    {
        visibleToPlayers = visible;
        m_creature->SetVisibility(visible ? VISIBILITY_ON : VISIBILITY_OFF);
    }

    void Reset() override { SetPlayerVisibility(false); }
};
