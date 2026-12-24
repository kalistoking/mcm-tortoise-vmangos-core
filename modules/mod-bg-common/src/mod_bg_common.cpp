// SPDX-License-Identifier: GPL-2.0-or-later
// What every battleground uses: spirit guides, faction banners and the flag click spell of the neutral banners.
#include "scriptPCH.h"
#include "Config/Config.h"

void AddSC_battleground();

void Addmod_bg_commonScripts()
{
    if (!sConfig.GetBoolDefault("mod-bg-common.Enable", true))
    {
        sLog.outString("[mod-bg-common] disabled by mod-bg-common.Enable");
        return;
    }
    AddSC_battleground();
}
