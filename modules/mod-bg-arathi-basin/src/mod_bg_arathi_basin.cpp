// mod-bg-arathi-basin: registers Arathi Basin (battleground type 3, map 529) with the core's registry.

#include "scriptPCH.h"
#include "Config/Config.h"
#include "BattleGroundMgr.h"
#include "ScriptObjects.h"
#include "BattleGroundAB.h"

// Call to Arms holiday of this battleground, as the client numbers it.
static HolidayIds const HOLIDAY_CALL_TO_ARMS_AB = HolidayIds(285);

namespace
{
class ArathiBasinScript : public BattlegroundScript
{
public:
    ArathiBasinScript() : BattlegroundScript("mod_bg_arathi_basin") {}

    bool IsDatabaseBound() const override { return false; }

    BattleGround* CreateBattleground(uint32 typeId) override
    {
        if (typeId != BATTLEGROUND_AB)
            return nullptr;

        BattleGround* bgTemplate = sBattleGroundMgr.GetBattleGroundTemplate(BATTLEGROUND_AB);
        return bgTemplate ? new BattleGroundAB(*static_cast<BattleGroundAB const*>(bgTemplate)) : new BattleGroundAB;
    }
};
}

void Addmod_bg_arathi_basinScripts()
{
    if (!sConfig.GetBoolDefault("mod-bg-arathi-basin.Enable", true))
        return;

    BattleGroundMgr::RegisterBattleGroundType(BATTLEGROUND_AB, MAP_ARATHI_BASIN, BATTLEGROUND_QUEUE_AB, HOLIDAY_CALL_TO_ARMS_AB);
    new ArathiBasinScript();
}
