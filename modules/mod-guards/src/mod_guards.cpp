// SPDX-License-Identifier: GPL-2.0-or-later
// The guard posts: where a civilian's call for help brings a guard of the town.
#include "scriptPCH.h"
#include "Config/Config.h"
#include "ScriptObjects.h"
#include "GuardMgr.h"
#include <memory>

namespace mod_guards
{
class GuardPostsWorld : public WorldScript
{
    public:
        explicit GuardPostsWorld(GuardMgr& posts) : WorldScript("mod_guards_world"), m_posts(posts) {}
        void OnUpdate(uint32 diff) override { m_posts.Update(diff); }
    private:
        GuardMgr& m_posts;
};

class GuardPostsCreature : public AllCreatureScript
{
    public:
        explicit GuardPostsCreature(GuardMgr& posts) : AllCreatureScript("mod_guards_creature"), m_posts(posts) {}
        bool OnCallGuards(Creature* civilian, Unit* enemy, bool& called) override
        {
            called = m_posts.SummonGuard(civilian, enemy);
            return true;
        }
    private:
        GuardMgr& m_posts;
};
}

void Addmod_guardsScripts()
{
    if (!sConfig.GetBoolDefault("mod-guards.Enable", true))
    {
        sLog.outString("[mod-guards] disabled by mod-guards.Enable");
        return;
    }
    static std::unique_ptr<GuardMgr> posts;
    posts = std::make_unique<GuardMgr>();
    new mod_guards::GuardPostsWorld(*posts);
    new mod_guards::GuardPostsCreature(*posts);
}
