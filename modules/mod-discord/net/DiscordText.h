/*
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#ifndef MCM_DISCORD_TEXT_H
#define MCM_DISCORD_TEXT_H

#include "DiscordTypes.h"

#include <string>
#include <vector>

namespace mcmdiscord
{
    constexpr std::size_t MaxMessageLength = 2000;

    // Comma or space separated snowflake ids. Entries that are not a positive number are reported and left out.
    std::set<Id> ParseIdList(std::string const& list, std::vector<std::string>* bad = nullptr);
    // 0 for an empty, "0" or malformed value; the latter is reported.
    Id ParseId(std::string const& value, std::vector<std::string>* bad = nullptr);

    // Removes the client's colour and link markup and replaces bytes that are not UTF-8.
    std::string CleanText(std::string const& text);

    // Cuts at line ends where possible and never inside a UTF-8 character. At most maxParts parts.
    std::vector<std::string> SplitMessage(std::string const& text, std::size_t maxParts, std::size_t maxLength = MaxMessageLength);
}

#endif
