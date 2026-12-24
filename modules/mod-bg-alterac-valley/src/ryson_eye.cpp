// Ryson's All Seeing Eye, from TortoiseWoW.
#include "scriptPCH.h"

namespace
{
class go_av_ryson_eyeAI : public GameObjectAI
{
public:
    go_av_ryson_eyeAI(GameObject* gobj) : GameObjectAI(gobj)
    {
    }

    bool OnUse(Unit* user) override
    {
        GameObjectAI::OnUse(user);

        if (me->GetGUIDLow() == 407741)
            DoOrSimulateScriptTextForMap(9034, 14021, me->GetMap(), nullptr, user);

        me->DestroyForNearbyPlayers();
        me->m_Events.AddLambdaEventAtOffset([this]()
        {
            me->DeleteLater();
        }, 1000);

        return false;
    }
};

GameObjectAI* GetAI_go_av_ryson_eye(GameObject* gobj)
{
    return new go_av_ryson_eyeAI(gobj);
}
}

void AddSC_bg_alterac_ryson_eye()
{
    Script* script = new Script;
    script->Name = "go_av_ryson_eye";
    script->GOGetAI = &GetAI_go_av_ryson_eye;
    script->RegisterSelf();
}
