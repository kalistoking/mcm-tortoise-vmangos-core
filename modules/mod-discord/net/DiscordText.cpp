/*
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#include "DiscordText.h"

#include <cctype>

namespace mcmdiscord
{
    namespace
    {
        // length of the UTF-8 character starting at text[i], 0 if it is not one
        std::size_t CharLength(std::string const& text, std::size_t i)
        {
            unsigned char const c = text[i];
            std::size_t const length = c < 0x80 ? 1 : c >= 0xC2 && c <= 0xDF ? 2 : c >= 0xE0 && c <= 0xEF ? 3 : c >= 0xF0 && c <= 0xF4 ? 4 : 0;
            if (!length || i + length > text.size())
                return 0;

            for (std::size_t k = 1; k < length; ++k)
                if ((static_cast<unsigned char>(text[i + k]) & 0xC0) != 0x80)
                    return 0;

            if (length > 2)
            {
                unsigned char const next = text[i + 1];
                if ((c == 0xE0 && next < 0xA0) || (c == 0xED && next > 0x9F) || (c == 0xF0 && next < 0x90) || (c == 0xF4 && next > 0x8F))
                    return 0;
            }
            return length;
        }
    }

    Id ParseId(std::string const& value, std::vector<std::string>* bad)
    {
        std::size_t begin = 0, end = value.size();
        while (begin < end && std::isspace(static_cast<unsigned char>(value[begin])))
            ++begin;
        while (end > begin && std::isspace(static_cast<unsigned char>(value[end - 1])))
            --end;

        Id id = 0;
        for (std::size_t i = begin; i < end; ++i)
        {
            unsigned const digit = static_cast<unsigned char>(value[i]) - '0';
            if (digit > 9 || id > (UINT64_MAX - digit) / 10)
            {
                if (bad)
                    bad->push_back(value.substr(begin, end - begin));
                return 0;
            }
            id = id * 10 + digit;
        }
        return id;
    }

    std::set<Id> ParseIdList(std::string const& list, std::vector<std::string>* bad)
    {
        std::set<Id> ids;
        std::string entry;
        for (std::size_t i = 0; i <= list.size(); ++i)
        {
            if (i < list.size() && list[i] != ',' && list[i] != ';' && !std::isspace(static_cast<unsigned char>(list[i])))
            {
                entry += list[i];
                continue;
            }

            if (Id const id = ParseId(entry, bad))
                ids.insert(id);
            entry.clear();
        }
        return ids;
    }

    std::string CleanText(std::string const& text)
    {
        std::string out;
        out.reserve(text.size());
        for (std::size_t i = 0; i < text.size();)
        {
            if (text[i] == '|' && i + 1 < text.size())
            {
                char const code = text[i + 1];
                if (code == 'c' && i + 10 <= text.size())   // |cAARRGGBB
                {
                    i += 10;
                    continue;
                }
                if (code == 'r' || code == 'h')
                {
                    i += 2;
                    continue;
                }
                if (code == 'H')                            // |Hdata|h
                {
                    std::size_t const end = text.find("|h", i + 2);
                    if (end != std::string::npos)
                    {
                        i = end + 2;
                        continue;
                    }
                }
            }

            if (std::size_t const length = CharLength(text, i))
            {
                if (text[i] != '\r' && text[i] != '\0')
                    out.append(text, i, length);
                i += length;
            }
            else
            {
                out += '?';
                ++i;
            }
        }
        return out;
    }

    std::vector<std::string> SplitMessage(std::string const& text, std::size_t maxParts, std::size_t maxLength)
    {
        std::vector<std::string> parts;
        std::size_t begin = 0;
        while (begin < text.size() && parts.size() < maxParts)
        {
            std::size_t end = text.size();
            std::size_t next = end;
            if (end - begin > maxLength)
            {
                end = begin + maxLength;
                std::size_t const line = text.rfind('\n', end);
                if (line != std::string::npos && line > begin)
                {
                    end = line;
                    next = line + 1;
                }
                else
                {
                    while (end > begin + 1 && (static_cast<unsigned char>(text[end]) & 0xC0) == 0x80)
                        --end;
                    next = end;
                }
            }

            // Discord refuses a message of white space only
            std::string part = text.substr(begin, end - begin);
            if (part.find_first_not_of(" \t\n") != std::string::npos)
                parts.push_back(std::move(part));
            begin = next;
        }

        if (begin < text.size() && !parts.empty())
        {
            std::string const note = "\n[output cut]";
            std::string& last = parts.back();
            if (last.size() + note.size() > maxLength)
            {
                std::size_t end = maxLength - note.size();
                while (end > 0 && (static_cast<unsigned char>(last[end]) & 0xC0) == 0x80)
                    --end;
                last.resize(end);
            }
            last += note;
        }
        return parts;
    }
}
