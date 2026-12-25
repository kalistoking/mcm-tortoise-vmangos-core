// Player auras of Tortoise that do something when they start or end.
#include "scriptPCH.h"
#include "Player.h"
#include "ScriptObjects.h"

namespace mod_miscellaneous
{
namespace
{
class MiscellaneousPlayerAuras : public UnitScript
{
public:
    MiscellaneousPlayerAuras() : UnitScript("mod_miscellaneous_player_auras", { UNITHOOK_ON_AURA_APPLY, UNITHOOK_ON_AURA_REMOVE }) {}

    void OnAuraApply(Unit* unit, Aura* aura) override
    {
        // the riding turtle swims faster the higher its rider's level
        if (aura->GetId() != 30174 || aura->GetModifier()->m_auraname != SPELL_AURA_MOD_INCREASE_SWIM_SPEED)
            return;

        if (Player* player = unit->ToPlayer())
        {
            aura->GetModifier()->m_amount = player->GetLevel() / 4;
            player->UpdateSpeed(MOVE_SWIM, false);
        }
    }

    void OnAuraRemove(Unit* unit, Aura* aura) override
    {
        switch (aura->GetId())
        {
            case 130:   // Slow Fall
            case 1706:  // Levitate
                // a fall is measured from where the slow fall ended
                if (Player* player = unit->ToPlayer())
                    player->SetFallInformation(0);
                break;
            case 44030: // Draconic Eruption Rune: its silence ends in the eruption
                if (unit->IsInWorld() && unit->IsAlive())
                    unit->CastSpell(unit, 44029, true);
                break;
        }
    }
};
}

void AddSC_miscellaneous_player_auras()
{
    new MiscellaneousPlayerAuras();
}
}
