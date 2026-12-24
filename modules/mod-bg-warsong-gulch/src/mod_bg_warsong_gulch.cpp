// mod-bg-warsong-gulch: registers Warsong Gulch (battleground type 2, map 489) with the core's registry.

#include "scriptPCH.h"
#include "Config/Config.h"
#include "BattleGroundMgr.h"
#include "ScriptObjects.h"
#include "BattleGroundWS.h"

// Call to Arms holiday of this battleground, as the client numbers it.
static HolidayIds const HOLIDAY_CALL_TO_ARMS_WS = HolidayIds(284);

void AddSC_bg_warsong_gulch_scripts();

namespace
{
class WarsongGulchScript : public BattlegroundScript
{
public:
    WarsongGulchScript() : BattlegroundScript("mod_bg_warsong_gulch") {}

    bool IsDatabaseBound() const override { return false; }

    BattleGround* CreateBattleground(uint32 typeId) override
    {
        if (typeId != BATTLEGROUND_WS)
            return nullptr;

        BattleGround* bgTemplate = sBattleGroundMgr.GetBattleGroundTemplate(BATTLEGROUND_WS);
        return bgTemplate ? new BattleGroundWS(*static_cast<BattleGroundWS const*>(bgTemplate)) : new BattleGroundWS;
    }
};
}

void Addmod_bg_warsong_gulchScripts()
{
    if (!sConfig.GetBoolDefault("mod-bg-warsong-gulch.Enable", true))
        return;

    BattleGroundMgr::RegisterBattleGroundType(BATTLEGROUND_WS, MAP_WARSONG_GULCH, BATTLEGROUND_QUEUE_WS, HOLIDAY_CALL_TO_ARMS_WS);
    new WarsongGulchScript();

    // no rows form of a battleground exists: registered whatever the module's C++ switch says
    AddSC_bg_warsong_gulch_scripts();
}
