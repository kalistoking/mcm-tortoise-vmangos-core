// SPDX-License-Identifier: GPL-2.0-or-later
#include "scriptPCH.h"
#include "Mcm/McmHooks.h"
#include "ScriptObjects.h"

namespace mod_naxxramas
{
namespace
{
class NaxxramasAuraSeams : public WorldScript
{
public:
    NaxxramasAuraSeams() : WorldScript("mod-naxxramas_NaxxramasAuraSeams") {}

    bool OnMcmHook(uint32 id, McmHookArgs const* args) override
    {
        if (id != MCM_HOOK_POSSESS_ENDED || args->size < sizeof(McmHookPossessEnded))
            return false;
        auto* h = static_cast<McmHookPossessEnded const*>(args);
        Unit* unit = static_cast<Unit*>(h->unit);

        // a Death Knight Understudy freed from mind control is exhausted
        if (unit->GetEntry() == 16803)
            unit->CastSpell(unit, 29051, true);
        return true;
    }
};
}

void AddSC_mod_naxxramas_aura_seams()
{
    new NaxxramasAuraSeams();
    McmWantHook(MCM_HOOK_POSSESS_ENDED);
}
}
