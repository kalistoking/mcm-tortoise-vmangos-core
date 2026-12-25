// SPDX-License-Identifier: GPL-2.0-or-later
// Paladin class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"

namespace mod_spells_paladin
{
namespace
{
class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-paladin_ClassRules") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_HEAL_THREAT:
            {
                if (args->size < sizeof(McmHookHealThreat))
                    return false;
                auto* h = static_cast<McmHookHealThreat*>(const_cast<McmHookArgs*>(args));
                // a paladin's heals cause half the threat
                if (static_cast<Unit*>(h->caster)->GetClass() == CLASS_PALADIN)
                    h->factor = 0.25f;
                return true;
            }
            case MCM_HOOK_OLD_MOUNT_SPELLS:
            {
                if (args->size < sizeof(McmHookOldMountSpells))
                    return false;
                auto* h = static_cast<McmHookOldMountSpells*>(const_cast<McmHookArgs*>(args));
                // the paladin mounts of the old riding skill
                Player* player = static_cast<Player*>(h->player);
                if (player->HasSpell(13819u))
                    h->riding = 1;
                if (player->HasSpell(23214u))
                    h->epic = 1;
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_paladin_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_HEAL_THREAT);
    McmWantHook(MCM_HOOK_OLD_MOUNT_SPELLS);
}
}
