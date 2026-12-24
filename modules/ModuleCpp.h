// SPDX-License-Identifier: GPL-2.0-or-later
// A module's runtime C++ switch, <module>.Cpp in its config, on by default. Off, the module's loader registers its
// helpers, its spell scripts and the scripts without a rows form only; the database rows run the rest of the content.
#pragma once

#include "Config/Config.h"
#include <string>

inline bool ModuleCppEnabled(char const* module)
{
    return sConfig.GetBoolDefault((std::string(module) + ".Cpp").c_str(), true);
}
