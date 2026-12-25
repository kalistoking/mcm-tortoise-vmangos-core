// SPDX-License-Identifier: GPL-2.0-or-later
// Mage class mechanics the core asks the module for.
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"
#include "Player.h"
#include "Spell.h"

namespace mod_spells_mage
{
namespace
{
class ClassRules : public WorldScript
{
public:
    ClassRules() : WorldScript("mod-spells-mage_ClassRules") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (!args)
            return false;
        switch (id)
        {
            case MCM_HOOK_TRANS_DOOR_CHECK:
            {
                if (args->size < sizeof(McmHookTransDoorCheck))
                    return false;
                auto* h = static_cast<McmHookTransDoorCheck*>(const_cast<McmHookArgs*>(args));
                // mages cannot open portals in battlegrounds
                Unit* caster = static_cast<Unit*>(h->caster);
                SpellEntry const* spell = static_cast<SpellEntry const*>(h->spell_info);
                if (caster->IsPlayer() && caster->GetClass() == CLASS_MAGE && !(spell->Traits & SPELL_TRAIT_BATTLEGROUND_PORTAL) &&
                    static_cast<Player*>(caster)->InBattleGround())
                {
                    h->refuse = 1;
                    h->result = SPELL_FAILED_NOT_HERE;
                }
                return true;
            }
            case MCM_HOOK_WAND_USER:
            {
                if (args->size < sizeof(McmHookWandUser))
                    return false;
                auto* h = static_cast<McmHookWandUser*>(const_cast<McmHookArgs*>(args));
                // Mages fight with wands
                if (static_cast<Unit*>(h->unit)->GetClass() == CLASS_MAGE)
                    h->answer = 1;
                return true;
            }
        }
        return false;
    }
};
}

void AddSC_mod_spells_mage_class_rules()
{
    new ClassRules();
    McmWantHook(MCM_HOOK_TRANS_DOOR_CHECK);
    McmWantHook(MCM_HOOK_WAND_USER);
}
}
