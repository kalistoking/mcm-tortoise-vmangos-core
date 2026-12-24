// mod-bg-alterac-valley: registers Alterac Valley (battleground type 1, map 30) with the core's registry.

#include "scriptPCH.h"
#include "Config/Config.h"
#include "BattleGroundMgr.h"
#include "ScriptObjects.h"
#include "BattleGroundAV.h"

// Call to Arms holiday of this battleground, as the client numbers it.
static HolidayIds const HOLIDAY_CALL_TO_ARMS_AV = HolidayIds(283);

void AddSC_bg_alterac();
void AddSC_bg_alterac_ryson_eye();

namespace
{
class AlteracValleyScript : public BattlegroundScript
{
public:
    AlteracValleyScript() : BattlegroundScript("mod_bg_alterac_valley") {}

    bool IsDatabaseBound() const override { return false; }

    BattleGround* CreateBattleground(uint32 typeId) override
    {
        if (typeId != BATTLEGROUND_AV)
            return nullptr;

        BattleGround* bgTemplate = sBattleGroundMgr.GetBattleGroundTemplate(BATTLEGROUND_AV);
        return bgTemplate ? new BattleGroundAV(*static_cast<BattleGroundAV const*>(bgTemplate)) : new BattleGroundAV;
    }
};
}

void Addmod_bg_alterac_valleyScripts()
{
    if (!sConfig.GetBoolDefault("mod-bg-alterac-valley.Enable", true))
        return;

    BattleGroundMgr::RegisterBattleGroundType(BATTLEGROUND_AV, MAP_ALTERAC_VALLEY, BATTLEGROUND_QUEUE_AV, HOLIDAY_CALL_TO_ARMS_AV);
    new AlteracValleyScript();

    // no rows form of a battleground exists: registered whatever the module's C++ switch says
    AddSC_bg_alterac();
    AddSC_bg_alterac_ryson_eye();
}
