// Player rules of Tortoise that need no row: each hangs on a player or packet hook.
#include "scriptPCH.h"
#include "Player.h"
#include "ScriptObjects.h"
#include "WorldSession.h"

namespace mod_miscellaneous
{
namespace
{
// Equipping an off-hand item from a bag puts a two-handed weapon away first.
class MiscellaneousOffhandOverTwoHander : public ServerScript
{
public:
    MiscellaneousOffhandOverTwoHander() : ServerScript("mod_miscellaneous_offhand_over_two_hander", { SERVERHOOK_CAN_PACKET_RECEIVE }) {}

    bool CanPacketReceive(WorldSession* session, WorldPacket const& packet) override
    {
        if (packet.GetOpcode() != CMSG_AUTOEQUIP_ITEM || packet.size() < 2)
            return true;

        Player* player = session->GetPlayer();
        if (!player || !player->IsInWorld())
            return true;

        Item* item = player->GetItemByPos(packet[0], packet[1]);
        if (!item)
            return true;

        uint32 const type = item->GetProto()->InventoryType;
        if (type != INVTYPE_SHIELD && type != INVTYPE_WEAPONOFFHAND && type != INVTYPE_HOLDABLE)
            return true;

        Item* mainHand = player->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_MAINHAND);
        if (mainHand && mainHand->GetProto()->InventoryType == INVTYPE_2HWEAPON)
            player->AutoUnequipItemFromSlot(EQUIPMENT_SLOT_MAINHAND);
        return true;
    }
};

}

void AddSC_miscellaneous_player_rules()
{
    new MiscellaneousOffhandOverTwoHander();
}
}
