#!/usr/bin/env python3
"""Static check: the Molten Core C++ and its SQL rows draw the same timers, picks and rolls.

No server, no lab.  Reads only:
  modules/mod-molten-core/src/boss_*.cpp
  sql/d6/molten_core_as_rows.sql   (or --rows-file)
  test-cases/MoltenCore/SHEET.md   (the M rows decide which pairs are in scope)

For every timed spell in a SHEET M row it compares the C++ initial/repeat
timers, the target pick (random attacker, its select flags) and chance, with
the creature_ai_events row and the creature_ai_scripts / generic_scripts
steps that event starts.  A missing spell id on either side fails.  A pair
that the SHEET explains (D10, B65) is printed as a known delta but does not
fail.  --selftest mutates one row value and one C++ timer and requires the
check to fail both times.
"""

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from dataclasses import dataclass


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DEFAULT_CPP = os.path.join(ROOT, "modules", "mod-molten-core", "src")
DEFAULT_SHEET = os.path.join(ROOT, "test-cases", "MoltenCore", "SHEET.md")
DEFAULT_ROWS = os.path.join(ROOT, "sql", "d6", "molten_core_as_rows.sql")

BOSSES = [
    ("Lucifron", ["boss_lucifron.cpp"], [12118]),
    ("Gehennas", ["boss_gehennas.cpp"], [12259]),
    ("Magmadar", ["boss_magmadar.cpp"], [11982]),
    ("Garr", ["boss_garr.cpp"], [12057, 12099]),
    ("Baron Geddon", ["boss_baron_geddon.cpp"], [12056]),
    ("Shazzrah", ["boss_shazzrah.cpp"], [12264]),
    ("Sulfuron Harbinger", ["boss_sulfuron_harbinger.cpp"], [12098]),
    ("Golemagg", ["boss_golemagg.cpp"], [11988, 11672]),
    ("Majordomo", ["boss_majordomo_executus.cpp"], [12018]),
    ("Ragnaros", ["boss_ragnaros.cpp"], [11502]),
]

FLAG_FALLBACK = {
    "SELECT_FLAG_IN_LOS": 0x001,
    "SELECT_FLAG_PLAYER": 0x002,
    "SELECT_FLAG_POWER_MANA": 0x004,
    "SELECT_FLAG_POWER_RAGE": 0x008,
    "SELECT_FLAG_POWER_ENERGY": 0x010,
    "SELECT_FLAG_IN_MELEE_RANGE": 0x040,
    "SELECT_FLAG_NOT_IN_MELEE_RANGE": 0x080,
    "SELECT_FLAG_NO_TOTEM": 0x100,
    "SELECT_FLAG_PLAYER_NOT_GM": 0x200,
    "SELECT_FLAG_PET": 0x400,
    "SELECT_FLAG_NOT_PLAYER": 0x800,
    "SELECT_FLAG_POWER_NOT_MANA": 0x1000,
    "SELECT_FLAG_NO_PET": 0x2000,
}

MS = 1  # values are compared in milliseconds


# --------------------------------------------------------------------------
# small source helpers
# --------------------------------------------------------------------------

def strip_comments(text):
    """Blank out comments, strings and char literals, keeping newlines."""
    out = list(text)
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find("\n", i)
            if j < 0:
                j = n
            for k in range(i, j):
                out[k] = " "
            i = j
        elif c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            if j < 0:
                j = n - 2
            for k in range(i, j + 2):
                if out[k] != "\n":
                    out[k] = " "
            i = j + 2
        elif c in ("'", '"'):
            q = c
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == q:
                    j += 1
                    break
                if text[j] == "\n":
                    break
                j += 1
            for k in range(i, min(j, n)):
                out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


def find_matching(text, idx, open_ch, close_ch):
    depth = 0
    for i in range(idx, len(text)):
        if text[i] == open_ch:
            depth += 1
        elif text[i] == close_ch:
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("unbalanced %s" % open_ch)


def read_parens(text, open_idx):
    end = find_matching(text, open_idx, "(", ")")
    return text[open_idx + 1:end], end


def split_top_level(text, sep=","):
    parts = []
    depth = 0
    cur = []
    for c in text:
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == sep and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(c)
    parts.append("".join(cur).strip())
    return parts


def find_top_level_char(text, ch):
    depth = 0
    for i, c in enumerate(text):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == ch and depth == 0:
            return i
    return None


def strip_outer(text):
    text = text.strip()
    while text.startswith("(") and text.endswith(")"):
        try:
            if find_matching(text, 0, "(", ")") != len(text) - 1:
                break
        except ValueError:
            break
        text = text[1:-1].strip()
    return text


def line_of(text, pos):
    return text.count("\n", 0, max(0, pos)) + 1


# --------------------------------------------------------------------------
# timer expressions
# --------------------------------------------------------------------------

class TimeParser:
    def __init__(self, source):
        self.s = re.sub(r"\s+", "", source)
        self.i = 0

    def parse(self):
        lo, hi = self.expr()
        if self.i != len(self.s):
            raise ValueError("trailing text")
        return lo, hi

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def expect(self, ch):
        if self.peek() != ch:
            raise ValueError("expected %s" % ch)
        self.i += 1

    def expr(self):
        lo, hi = self.term()
        while True:
            op = self.peek()
            if op not in ("+", "-"):
                break
            self.i += 1
            lo2, hi2 = self.term()
            if op == "+":
                lo, hi = lo + lo2, hi + hi2
            else:
                lo, hi = lo - hi2, hi - lo2
        return lo, hi

    def term(self):
        lo, hi = self.unary()
        while True:
            op = self.peek()
            if op not in ("*", "/", "%"):
                break
            self.i += 1
            lo2, hi2 = self.unary()
            if op == "*":
                lo, hi = lo * lo2, hi * hi2
            elif op == "/":
                if lo2 == 0 or hi2 == 0:
                    raise ValueError("division by zero")
                lo, hi = lo / hi2, hi / lo2
            else:
                hi = hi2 - 1
                lo = 0
                if hi < 0:
                    hi = 0
        return lo, hi

    def unary(self):
        if self.peek() == "-":
            self.i += 1
            lo, hi = self.unary()
            return -hi, -lo
        if self.peek() == "+":
            self.i += 1
            return self.unary()
        return self.primary()

    def primary(self):
        c = self.peek()
        if c == "(":
            self.i += 1
            lo, hi = self.expr()
            self.expect(")")
            return lo, hi
        m = re.match(r"\d+(?:\.\d+)?", self.s[self.i:])
        if m:
            self.i += len(m.group(0))
            v = float(m.group(0))
            return v, v
        m = re.match(r"[A-Za-z_]\w*", self.s[self.i:])
        if m:
            name = m.group(0)
            self.i += len(name)
            if self.peek() == "(":
                self.i += 1
                if name in ("urand", "irand"):
                    lo1, _ = self.expr()
                    self.expect(",")
                    _, hi2 = self.expr()
                    self.expect(")")
                    return lo1, hi2
                if name in ("Seconds", "Second"):
                    lo1, hi1 = self.expr()
                    self.expect(")")
                    return lo1 * 1000, hi1 * 1000
                if name in ("Milliseconds", "Millisecond"):
                    lo1, hi1 = self.expr()
                    self.expect(")")
                    return lo1, hi1
                if name == "rand":
                    self.expect(")")
                    return 0.0, 2147483647.0
                raise ValueError("unknown function %s" % name)
            constants = {
                "IN_MILLISECONDS": 1000.0,
                "SECOND": 1.0,
                "MINUTE": 60.0,
                "HOUR": 3600.0,
                "DAY": 86400.0,
                "WEEK": 604800.0,
            }
            if name in constants:
                v = constants[name]
                return v, v
            raise ValueError("unknown name %s" % name)
        raise ValueError("bad expression")


def parse_time_expr(source):
    if source is None:
        return None
    try:
        lo, hi = TimeParser(source).parse()
        return (int(round(lo)), int(round(hi)))
    except Exception:
        return None


def ranges_close(left, right):
    if left is None or right is None:
        return False
    return abs(left[0] - right[0]) <= MS and abs(left[1] - right[1]) <= MS


# --------------------------------------------------------------------------
# C++ side
# --------------------------------------------------------------------------

@dataclass
class CppEntry:
    boss: str
    spell: int
    file: str
    line: int
    initial: tuple
    repeat: tuple
    targets: list
    target_text: str
    chance: float = None
    choice: float = None
    repeat_on_success_only: bool = False
    timer_var: str = ""


def load_select_flags():
    flags = dict(FLAG_FALLBACK)
    path = os.path.join(ROOT, "src", "game", "Objects", "Creature.h")
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return flags
    for m in re.finditer(r"\b(SELECT_FLAG_\w+)\s*=\s*(0x[0-9A-Fa-f]+)", text):
        flags[m.group(1)] = int(m.group(2), 16)
    return flags


def parse_enum_map(code):
    values = {}
    for m in re.finditer(r"#define\s+(\w+)\s+(-?\d+)\b", code):
        values[m.group(1)] = int(m.group(2))
    for m in re.finditer(r"\b(\w+)\s*=\s*(-?\d+)\s*[,}]", code):
        values.setdefault(m.group(1), int(m.group(2)))
    return values


def parse_flags(expr, flags_map):
    expr = expr.strip()
    if not expr:
        return 0x100
    total = 0
    for part in expr.split("|"):
        part = part.strip()
        if part in flags_map:
            total |= flags_map[part]
        elif re.fullmatch(r"0x[0-9A-Fa-f]+|\d+", part):
            total |= int(part, 0)
        else:
            return 0x100
    return total or 0x100


def parse_select_args(args, flags_map):
    if len(args) < 2:
        return []
    if "ATTACKING_TARGET_RANDOM" not in args[0]:
        return []
    pos = 0
    if re.fullmatch(r"\d+", args[1].strip()):
        pos = int(args[1].strip())
    flags = 0x100
    if len(args) >= 4:
        flags = parse_flags(args[3], flags_map)
    return [("random" if pos == 0 else "random_not_top", flags)]


def parse_select_targets(expr, flags_map):
    found = []
    for m in re.finditer(r"\bSelectAttackingTarget\s*\(", expr):
        try:
            args_text, _ = read_parens(expr, m.end() - 1)
        except ValueError:
            continue
        for desc in parse_select_args(split_top_level(args_text), flags_map):
            if desc not in found:
                found.append(desc)
    return found


def is_self_expr(expr):
    return strip_outer(expr) in ("m_creature", "me", "this")


def extract_targets(expr, body, flags_map, depth=0):
    if depth > 4:
        return []
    expr = expr.strip()
    if not expr:
        return []
    found = []
    if "SelectAttackingTarget" in expr:
        found.extend(parse_select_targets(expr, flags_map))
    elif "GetVictim" in expr:
        found.append(("default",))
    elif is_self_expr(expr):
        found.append(("default",))
    elif re.fullmatch(r"[A-Za-z_]\w*", expr):
        name = expr
        if "DoFindFriendlyMissingBuff" in body:
            found.append(("friend",))
        for m in re.finditer(r"\b" + re.escape(name) + r"\s*=\s*([^;]+);", body):
            rhs = m.group(1).strip()
            if rhs == expr:
                continue
            found.extend(extract_targets(rhs, body, flags_map, depth + 1))
    if not found and "DoFindFriendlyMissingBuff" in body:
        found.append(("friend",))
    out = []
    for desc in found:
        if desc not in out:
            out.append(desc)
    return out


def resolve_spell_expr(expr, body, enum_map, depth=0):
    if depth > 5:
        return []
    expr = strip_outer(expr)
    if not expr:
        return []
    if re.fullmatch(r"\d+", expr):
        return [int(expr)]
    q = find_top_level_char(expr, "?")
    if q is not None:
        colon = find_top_level_char(expr[q + 1:], ":")
        if colon is not None:
            colon += q + 1
            left = resolve_spell_expr(expr[q + 1:colon], body, enum_map, depth + 1)
            right = resolve_spell_expr(expr[colon + 1:], body, enum_map, depth + 1)
            out = []
            for v in left + right:
                if v not in out:
                    out.append(v)
            return out
    m = re.fullmatch(r"(?:[A-Za-z_]\w*::)*([A-Za-z_]\w*)", expr)
    if m:
        name = m.group(1)
        if name in enum_map:
            return [enum_map[name]]
        out = []
        for am in re.finditer(r"\b" + re.escape(name) + r"\s*=\s*([^;]+);", body):
            rhs = am.group(1).strip()
            if rhs == expr:
                continue
            for v in resolve_spell_expr(rhs, body, enum_map, depth + 1):
                if v not in out:
                    out.append(v)
        return out
    return []


def extract_casts(text, enum_map, flags_map):
    casts = []
    for m in re.finditer(r"\b(DoCastSpellIfCan|CastSpell)\s*\(", text):
        try:
            args_text, _ = read_parens(text, m.end() - 1)
        except ValueError:
            continue
        args = split_top_level(args_text)
        if len(args) < 2:
            continue
        target = args[0].strip()
        spell_expr = args[1].strip()
        spells = resolve_spell_expr(spell_expr, text, enum_map)
        if not spells:
            continue
        descs = extract_targets(target, text, flags_map)
        if is_self_expr(target) and not any(d[0].startswith("random") for d in descs):
            for rm in re.finditer(r"\bSelectAttackingTarget\s*\(", text):
                try:
                    rargs_text, _ = read_parens(text, rm.end() - 1)
                except ValueError:
                    continue
                for desc in parse_select_args(split_top_level(rargs_text), flags_map):
                    if desc not in descs:
                        descs.append(desc)
        for spell in spells:
            casts.append((spell, list(descs), m.start(), target, spell_expr))
    return casts


def method_body(parent, name):
    m = re.search(r"\bvoid\s+" + name + r"\s*\([^)]*\)\s*(?:override\s*)?", parent)
    if not m:
        return "", 0
    brace = parent.find("{", m.end())
    if brace < 0:
        return "", 0
    try:
        end = find_matching(parent, brace, "{", "}")
    except ValueError:
        return "", 0
    return parent[brace + 1:end], brace + 1


def find_structs(code):
    structs = []
    for m in re.finditer(r"\bstruct\s+(\w+)\s*:\s*(?:public\s+)?(?:ScriptedAI|CreatureAI)\b", code):
        brace = code.find("{", m.end())
        if brace < 0:
            continue
        try:
            end = find_matching(code, brace, "{", "}")
        except ValueError:
            continue
        structs.append((m.group(1), code[brace + 1:end], brace + 1))
    return structs


def timer_blocks(update):
    for m in re.finditer(r"\bif\s*\(", update):
        open_idx = m.end() - 1
        try:
            close_idx = find_matching(update, open_idx, "(", ")")
        except ValueError:
            continue
        cond = update[open_idx + 1:close_idx]
        tm = re.search(
            r"\b([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*(?:<=|<)\s*(?:diff|uiDiff|p_Diff|m_Diff)\b",
            cond,
        )
        if not tm:
            continue
        var = tm.group(1)
        if "imer" not in var:
            continue
        j = close_idx + 1
        while j < len(update) and update[j].isspace():
            j += 1
        if j >= len(update) or update[j] != "{":
            continue
        try:
            end = find_matching(update, j, "{", "}")
        except ValueError:
            continue
        yield var, update[j + 1:end], m.start(), j + 1


def find_assignment(body, var):
    pat = re.compile(
        r"\b" + re.escape(var) + r"\s*(?:\[[^\]]*\])?\s*(=|\+=|-=|\*=|/=|%=)\s*([^;]+);"
    )
    for m in pat.finditer(body):
        if m.group(1) == "=":
            return m.group(2).strip()
    return None


def find_initial(reset, var):
    m = re.search(r"\b" + re.escape(var) + r"\s*(?:\[[^\]]*\])?\s*=\s*([^;]+);", reset)
    if m:
        return m.group(1).strip()
    m = re.search(
        r"for\s*\([^)]*\b" + re.escape(var) + r"\b[^)]*\)\s*\w+\s*=\s*([^;]+);",
        reset,
    )
    if m:
        return m.group(1).strip()
    return None


def detect_chance(body):
    patterns = [
        (r"!\s*(?:\(\s*bool\s*\)\s*)?\(\s*rand\s*\(\s*\)\s*%\s*(\d+)\s*\)", False),
        (r"rand\s*\(\s*\)\s*%\s*(\d+)\s*==\s*0", False),
        (r"urand\s*\(\s*0\s*,\s*(\d+)\s*\)\s*==\s*0", True),
        (r"!\s*urand\s*\(\s*0\s*,\s*(\d+)\s*\)", True),
        (r"urand\s*\(\s*0\s*,\s*99\s*\)\s*<\s*(\d+)", False),
    ]
    for pattern, plus_one in patterns:
        m = re.search(pattern, body)
        if m:
            n = int(m.group(1))
            if plus_one:
                n += 1
            if n <= 0:
                continue
            return 100.0 / n
    return None


def detect_choice(body, spell_expr):
    name = strip_outer(spell_expr)
    if not re.fullmatch(r"[A-Za-z_]\w*", name):
        return None
    m = re.search(
        r"\b" + re.escape(name) + r"\s*=\s*rand\s*\(\s*\)\s*%\s*(\d+)\s*\?",
        body,
    )
    if m:
        n = int(m.group(1))
        if n > 0:
            return 100.0 / n
    return None


def collect_entries(casts, initial, repeat, chance, choice, repeat_on_success_only,
                    boss, fname, code, base, var):
    merged = {}
    order = []
    for spell, descs, off, target, spell_expr in casts:
        if spell not in merged:
            merged[spell] = {"descs": [], "off": off, "targets": [], "expr": spell_expr}
            order.append(spell)
        for desc in descs:
            if desc not in merged[spell]["descs"]:
                merged[spell]["descs"].append(desc)
        if target not in merged[spell]["targets"]:
            merged[spell]["targets"].append(target)
    entries = []
    for spell in order:
        info = merged[spell]
        entries.append(CppEntry(
            boss=boss,
            spell=spell,
            file=fname,
            line=line_of(code, base + info["off"]),
            initial=initial,
            repeat=repeat,
            targets=info["descs"],
            target_text=", ".join(info["targets"]) if info["targets"] else "-",
            chance=chance,
            choice=choice,
            repeat_on_success_only=repeat_on_success_only,
            timer_var=var,
        ))
    return entries


def parse_raw_timers(boss, fname, code, enum_map, flags_map, update, update_start, reset):
    entries = []
    for var, block, _cond_off, block_off in timer_blocks(update):
        casts = extract_casts(block, enum_map, flags_map)
        if not casts:
            continue
        repeat_expr = find_assignment(block, var)
        if not repeat_expr:
            continue
        repeat = parse_time_expr(repeat_expr)
        initial_expr = find_initial(reset, var)
        initial = parse_time_expr(initial_expr) if initial_expr else None
        if initial is None or repeat is None:
            continue
        chance = detect_chance(block)
        choice = None
        if casts:
            choice = detect_choice(block, casts[0][4])
        entries.extend(collect_entries(
            casts, initial, repeat, chance, choice, False,
            boss, fname, code, update_start + block_off, var,
        ))
    return entries


def parse_eventmap(boss, fname, code, enum_map, flags_map, reset, update, update_start):
    scheduled = {}
    for m in re.finditer(r"ScheduleEvent\s*\(\s*(?:eEvents::)?(\w+)\s*,\s*([^;]+)\)\s*;", reset):
        value = parse_time_expr(m.group(2))
        if value is not None:
            scheduled[m.group(1)] = value

    entries = []
    cases = [(m.start(), m.group(1), m.end()) for m in
             re.finditer(r"\bcase\s+(?:eEvents::)?(\w+)\s*:", update)]
    for pos, (start, name, end) in enumerate(cases):
        next_start = cases[pos + 1][0] if pos + 1 < len(cases) else len(update)
        case_text = update[end:next_start]
        default = re.search(r"\bdefault\s*:", case_text)
        if default:
            case_text = case_text[:default.start()]
        casts = extract_casts(case_text, enum_map, flags_map)
        if not casts:
            continue
        repeat_expr = None
        for rm in re.finditer(r"Repeat\s*\(([^;]+)\)\s*;", case_text):
            if "CAST_OK" in case_text[:rm.start()]:
                repeat_expr = rm.group(1).strip()
                break
        if not repeat_expr:
            continue
        repeat = parse_time_expr(repeat_expr)
        initial = scheduled.get(name)
        if initial is None or repeat is None:
            continue
        success_only = not re.search(r"\belse\b[\s\S]{0,300}?Repeat\s*\(", case_text)
        entries.extend(collect_entries(
            casts, initial, repeat, None, None, success_only,
            boss, fname, code, update_start + end, name,
        ))
    return entries


def parse_cpp_file(path, boss, flags_map):
    text = open(path, encoding="utf-8", errors="replace").read()
    code = strip_comments(text)
    enum_map = parse_enum_map(code)
    entries = []
    structs = find_structs(code)
    if not structs:
        structs = [("file", code, 0)]
    for _name, body, body_start in structs:
        reset, reset_start = method_body(body, "Reset")
        update, update_start = method_body(body, "UpdateAI")
        if not update:
            continue
        entries.extend(parse_raw_timers(
            boss, os.path.basename(path), code, enum_map, flags_map,
            update, body_start + update_start, reset,
        ))
        if "ScheduleEvent" in reset:
            entries.extend(parse_eventmap(
                boss, os.path.basename(path), code, enum_map, flags_map,
                reset, update, body_start + update_start,
            ))
    return entries, set(enum_map.values())


def parse_cpp_all(cpp_root, flags_map):
    by_spell = defaultdict(list)
    enum_values = {}
    for boss, files, _creatures in BOSSES:
        values = set()
        for fname in files:
            path = os.path.join(cpp_root, fname)
            if not os.path.exists(path):
                print("ERROR missing C++ source %s" % path)
                return None, None
            entries, names = parse_cpp_file(path, boss, flags_map)
            for entry in entries:
                by_spell[(boss, entry.spell)].append(entry)
            values |= names
        enum_values[boss] = values
    return by_spell, enum_values


# --------------------------------------------------------------------------
# rows side
# --------------------------------------------------------------------------

@dataclass
class EventInfo:
    id: int
    creature_id: int
    line: int
    timers: tuple
    chance: float
    descs: list
    cast_seq: list
    spell_ids: set
    choice: tuple = None
    timed: bool = False


@dataclass
class Pair:
    boss: str
    spell: int
    row_id: str
    text: str
    entry: CppEntry


def parse_sql_tuple(source):
    s = source.strip()
    if not s.startswith("("):
        return None
    s = s.rstrip()
    if s.endswith(",") or s.endswith(";"):
        s = s[:-1]
    if not s.endswith(")"):
        return None
    s = s[1:-1]
    values = []
    cur = []
    in_quote = False
    i = 0
    while i < len(s):
        c = s[i]
        if in_quote:
            if c == "'":
                if i + 1 < len(s) and s[i + 1] == "'":
                    cur.append("'")
                    i += 2
                    continue
                in_quote = False
                i += 1
                continue
            cur.append(c)
            i += 1
        else:
            if c == "'":
                in_quote = True
                i += 1
            elif c == ",":
                values.append("".join(cur).strip())
                cur = []
                i += 1
            else:
                cur.append(c)
                i += 1
    values.append("".join(cur).strip())
    out = []
    for v in values:
        if re.fullmatch(r"-?\d+", v):
            out.append(int(v))
        elif re.fullmatch(r"-?\d+\.\d+", v):
            out.append(float(v))
        else:
            out.append(v)
    return out


def parse_sql_file(path):
    tables = defaultdict(list)
    current = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for number, line in enumerate(fh, 1):
            m = re.match(r"\s*INSERT\s+(?:IGNORE\s+)?INTO\s+`?(\w+)`?", line, re.I)
            if m:
                current = m.group(1)
                continue
            s = line.strip()
            if (current and re.match(r"\(\s*-?\d+", s)
                    and (s.endswith("),") or s.endswith(");"))):
                values = parse_sql_tuple(s)
                if values is not None:
                    tables[current].append((number, values))
    return tables


def norm_flags(value):
    try:
        value = int(value)
    except Exception:
        value = 0
    return value if value else 0x100


def desc_from_mode(mode, flags):
    if mode in (0, 1, 6):
        return ("default",)
    if mode == 17:
        return ("friend",)
    if mode == 4:
        return ("random", flags if flags is not None else 0x100)
    if mode == 5:
        return ("random_not_top", flags if flags is not None else 0x100)
    if mode == 35:
        return ("farthest", flags if flags is not None else 0x100)
    return None


def build_event_info(event, scripts):
    event_id = int(event["id"])
    creature_id = int(event["creature_id"])
    event_type = int(event["event_type"])
    timers = (event["p1"], event["p2"], event["p3"], event["p4"])
    timed = event_type == 0 and any(int(x) for x in timers)

    casts = []
    descs = []
    spell_ids = set()
    choice = None
    visited = set()

    def walk(script_id):
        nonlocal choice
        if script_id in visited:
            return
        visited.add(script_id)
        rows = scripts.get(script_id, [])
        last_pick = None
        for _line, row in rows:
            command = int(row[3])
            target_type = int(row[10])
            target_param1 = row[8]
            if command == 107:
                if target_type in (4, 5):
                    last_pick = (target_type, norm_flags(target_param1))
            elif command == 15:
                spell = int(row[4])
                mode = target_type
                flags = None
                if target_type == 31 and last_pick is not None:
                    mode, flags = last_pick
                elif target_type in (4, 5):
                    flags = norm_flags(target_param1)
                desc = desc_from_mode(mode, flags)
                casts.append((spell, desc))
                spell_ids.add(spell)
                if desc is not None and desc not in descs:
                    descs.append(desc)
            elif command == 39:
                ids = [int(row[i]) for i in (4, 5, 6, 7) if int(row[i])]
                chances = [row[i] for i in (12, 13, 14, 15)]
                if len(ids) > 1:
                    choice = (tuple(ids), tuple(chances[:len(ids)]))
                if target_type in (4, 5):
                    desc = desc_from_mode(target_type, norm_flags(target_param1))
                    if desc is not None and desc not in descs:
                        descs.append(desc)
                for script in ids:
                    walk(script)

    script_ids = [int(event["a1"]), int(event["a2"]), int(event["a3"])]
    script_ids = [x for x in script_ids if x]
    if not script_ids:
        script_ids = [event_id]
    for script_id in script_ids:
        walk(script_id)

    return EventInfo(
        id=event_id,
        creature_id=creature_id,
        line=event["line"],
        timers=timers,
        chance=event["chance"],
        descs=descs,
        cast_seq=casts,
        spell_ids=spell_ids,
        choice=choice,
        timed=timed,
    )


def load_rows(path):
    tables = parse_sql_file(path)
    events = []
    for number, values in tables.get("creature_ai_events", []):
        if len(values) < 15:
            continue
        events.append({
            "line": number,
            "id": values[0],
            "creature_id": values[1],
            "condition": values[2],
            "event_type": values[3],
            "inverse_phase": values[4],
            "chance": values[5],
            "flags": values[6],
            "p1": values[7],
            "p2": values[8],
            "p3": values[9],
            "p4": values[10],
            "a1": values[11],
            "a2": values[12],
            "a3": values[13],
            "comment": values[14],
        })

    scripts = defaultdict(list)
    for table in ("creature_ai_scripts", "generic_scripts"):
        for number, values in tables.get(table, []):
            if len(values) < 22:
                continue
            scripts[int(values[0])].append((number, values))
    for sid in scripts:
        scripts[sid].sort(key=lambda item: (int(item[1][1]), int(item[1][2]), item[0]))
    return events, scripts


# --------------------------------------------------------------------------
# sheet
# --------------------------------------------------------------------------

def parse_sheet(path):
    sections = {}
    current = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("## "):
                current = line[3:].strip()
                sections[current] = []
                continue
            if current is None or not line.startswith("|"):
                continue
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cols) < 3:
                continue
            if cols[0] in ("row", "---") or cols[2] in ("class", "---"):
                continue
            sections[current].append((cols[0], cols[1], cols[2]))
    return sections


def sheet_rows_for_boss(sections, boss, cls="M"):
    for title, rows in sections.items():
        if title.startswith(boss):
            if cls is None:
                return list(rows)
            return [row for row in rows if row[2] == cls]
    return []


# --------------------------------------------------------------------------
# compare
# --------------------------------------------------------------------------

def fmt_range(value):
    if value is None:
        return "?"
    return str(value[0]) if value[0] == value[1] else "%d..%d" % value


def fmt_targets(descs):
    if not descs:
        return "none"
    parts = []
    for desc in descs:
        kind = desc[0]
        if kind == "default":
            parts.append("self/victim")
        elif kind == "friend":
            parts.append("friend missing buff")
        elif kind in ("random", "random_not_top"):
            label = "random attacker" if kind == "random" else "random not top"
            parts.append("%s flags 0x%X" % (label, desc[1]))
        elif kind == "farthest":
            parts.append("farthest flags 0x%X" % desc[1])
        else:
            parts.append(str(desc))
    return ", ".join(parts)


def filter_descs(descs, text):
    t = text.lower()
    if "friend" in t:
        return list(descs)
    if "victim" in t:
        return [d for d in descs if d[0] == "default"]
    if "non-mana" in t:
        return [d for d in descs if d[0] == "random" and (d[1] & 0x1000)]
    if "mana player" in t:
        return [d for d in descs if d[0] == "random" and (d[1] & 0x4)]
    if "gm included" in t:
        return [d for d in descs if d[0] in ("random", "random_not_top") and (d[1] & 0x2)]
    if "random" in t:
        return [d for d in descs if d[0] in ("random", "random_not_top")]
    if "himself" in t or "self" in t:
        return [d for d in descs if d[0] == "default"]
    return list(descs)


def dedupe(items):
    out = []
    for item in items:
        if item not in out:
            out.append(item)
    return out


def cpp_text(entry):
    return "%s:%d initial %s repeat %s target %s" % (
        entry.file, entry.line, fmt_range(entry.initial),
        fmt_range(entry.repeat), fmt_targets(entry.targets),
    )


def rows_text(info):
    return "L%d event %d initial %s repeat %s chance %s target %s" % (
        info.line, info.id, fmt_range((info.timers[0], info.timers[1])),
        fmt_range((info.timers[2], info.timers[3])),
        ("%g" % info.chance), fmt_targets(info.descs),
    )


def choose_event(entry, text, candidates):
    wanted = set(filter_descs(entry.targets, text))
    if not wanted:
        wanted = set(entry.targets)
    matching = []
    for info in candidates:
        got = set(filter_descs(info.descs, text))
        if got and got == wanted:
            matching.append(info)
    if matching:
        return matching[0], True
    return candidates[0], False


def target_order_differs(entry, info, text):
    wanted = set(filter_descs(entry.targets, text)) or set(entry.targets)
    cpp_order = [d for d in entry.targets if d in wanted]
    rows_order = []
    for spell, desc in info.cast_seq:
        if spell == entry.spell and desc in wanted and desc not in rows_order:
            rows_order.append(desc)
    return cpp_order != rows_order


def compare_pair(pair, candidates, known):
    entry = pair.entry
    if not candidates:
        print("MISSING %d %s rows" % (pair.spell, pair.boss))
        return "missing"

    info, target_ok = choose_event(entry, pair.text, candidates)
    problems = []

    if not target_ok:
        problems.append("target")
    if not ranges_close(entry.initial, (info.timers[0], info.timers[1])):
        problems.append("initial")
    if not ranges_close(entry.repeat, (info.timers[2], info.timers[3])):
        problems.append("repeat")

    if entry.chance is not None:
        if abs(info.chance - entry.chance) > 0.5:
            problems.append("chance")
    else:
        if abs(info.chance - 100.0) > 0.5:
            problems.append("chance")

    if entry.choice is not None:
        if not info.choice or any(abs(float(c) - entry.choice) > 0.5 for c in info.choice[1]):
            problems.append("choice")

    if problems:
        print("DIFF %s %d (%s) %s" % (pair.boss, pair.spell, pair.row_id, ",".join(problems)))
        print("  cpp  %s" % cpp_text(entry))
        print("  rows %s" % rows_text(info))
        return "diff"

    if entry.repeat_on_success_only and pair.spell == 19460:
        print("KNOWN DELTA D10 %s %d repeat only on CAST_OK (cpp) vs every event (rows)" % (
            pair.boss, pair.spell))
        known.append((pair.boss, pair.spell))
        return "known"
    if pair.spell == 19779 and target_order_differs(entry, info, pair.text):
        print("KNOWN DELTA B65 %s %d target order cpp=%s rows=%s" % (
            pair.boss, pair.spell, fmt_targets(entry.targets), fmt_targets(info.descs)))
        known.append((pair.boss, pair.spell))
        return "known"
    return "match"


# --------------------------------------------------------------------------
# paths and self test
# --------------------------------------------------------------------------

def find_rows_file():
    if os.path.exists(DEFAULT_ROWS):
        return DEFAULT_ROWS
    env = os.environ.get("MC_ROWS_FILE")
    if env and os.path.exists(env):
        return env
    parent = os.path.dirname(ROOT)
    siblings = sorted(glob.glob(os.path.join(parent, "*", "sql", "d6", "molten_core_as_rows.sql")))
    if siblings:
        return siblings[0]
    return DEFAULT_ROWS


def run_selftest(args):
    rows = args.rows_file or find_rows_file()
    cpp_root = args.cpp_root or DEFAULT_CPP
    sheet = args.sheet or DEFAULT_SHEET
    for path, label in ((rows, "rows"), (cpp_root, "cpp"), (sheet, "sheet")):
        if not os.path.exists(path):
            print("SELFTEST FAIL: %s path not found: %s" % (label, path))
            return 2

    self_path = os.path.abspath(__file__)
    base = [sys.executable, "-I", self_path,
            "--rows-file", rows, "--cpp-root", cpp_root, "--sheet", sheet]

    proc = subprocess.run(base, capture_output=True, text=True)
    if proc.returncode != 0:
        print("SELFTEST FAIL: baseline check did not pass")
        print(proc.stdout)
        print(proc.stderr)
        return 1
    print("SELFTEST baseline: exit 0")

    with tempfile.TemporaryDirectory() as tmp:
        text = open(rows, encoding="utf-8", errors="replace").read()
        lines = text.splitlines()
        mutated = None
        for index, line in enumerate(lines):
            if "Magmadar - Frenzy, with its emote" not in line:
                continue
            new_line = re.sub(
                r"(,\s*15000\s*,\s*15000\s*,\s*15000\s*,\s*)20000(\s*,)",
                r"\g<1>21000\g<2>",
                line,
                count=1,
            )
            if new_line != line:
                mutated = "\n".join(lines[:index] + [new_line] + lines[index + 1:]) + "\n"
                break
        if mutated is None:
            print("SELFTEST FAIL: could not find the Magmadar Frenzy row to mutate")
            return 1
        rows_mut = os.path.join(tmp, "rows_mutated.sql")
        with open(rows_mut, "w", encoding="utf-8") as fh:
            fh.write(mutated)
        cmd = list(base)
        cmd[cmd.index("--rows-file") + 1] = rows_mut
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 or "DIFF Magmadar 19451" not in proc.stdout:
            print("SELFTEST FAIL: mutated rows value was not reported")
            print(proc.stdout)
            print(proc.stderr)
            return 1
        print("SELFTEST rows mutation (event 1198201 repeat max 20000 -> 21000): exit 1")

        cpp_mut = os.path.join(tmp, "src")
        shutil.copytree(cpp_root, cpp_mut)
        madg = os.path.join(cpp_mut, "boss_magmadar.cpp")
        source = open(madg, encoding="utf-8", errors="replace").read()
        changed, count = re.subn(r"m_uiFrenzyTimer\s*=\s*15000\s*;",
                                 "m_uiFrenzyTimer = 16000;", source, count=1)
        if count != 1:
            print("SELFTEST FAIL: could not find the Magmadar Frenzy initial timer to mutate")
            return 1
        with open(madg, "w", encoding="utf-8") as fh:
            fh.write(changed)
        cmd = list(base)
        cmd[cmd.index("--cpp-root") + 1] = cpp_mut
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 or "DIFF Magmadar 19451" not in proc.stdout:
            print("SELFTEST FAIL: mutated C++ timer was not reported")
            print(proc.stdout)
            print(proc.stderr)
            return 1
        print("SELFTEST cpp mutation (m_uiFrenzyTimer initial 15000 -> 16000): exit 1")

    print("SELFTEST PASS")
    return 0


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description="Molten Core C++ vs SQL row table check")
    parser.add_argument("--rows-file", help="molten_core_as_rows.sql")
    parser.add_argument("--cpp-root", help="modules/mod-molten-core/src")
    parser.add_argument("--sheet", help="SHEET.md")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--verbose", action="store_true", help="print every pair")
    args = parser.parse_args(argv)

    if args.selftest:
        return run_selftest(args)

    rows_file = args.rows_file or find_rows_file()
    cpp_root = args.cpp_root or DEFAULT_CPP
    sheet_file = args.sheet or DEFAULT_SHEET
    for path, label in ((rows_file, "rows"), (cpp_root, "cpp"), (sheet_file, "sheet")):
        if not os.path.exists(path):
            print("ERROR %s path not found: %s" % (label, path))
            return 2

    flags_map = load_select_flags()
    cpp_by_spell, enum_values = parse_cpp_all(cpp_root, flags_map)
    if cpp_by_spell is None:
        return 2

    raw_events, scripts = load_rows(rows_file)
    sections = parse_sheet(sheet_file)

    infos_by_boss = {}
    for boss, _files, creatures in BOSSES:
        infos = []
        for event in raw_events:
            if int(event["creature_id"]) not in creatures:
                continue
            info = build_event_info(event, scripts)
            if info.timed:
                infos.append(info)
        infos_by_boss[boss] = infos

    by_spell = defaultdict(list)
    for boss, _files, _creatures in BOSSES:
        for info in infos_by_boss[boss]:
            for spell in info.spell_ids:
                by_spell[(boss, spell)].append(info)

    pairs = []
    seen = set()
    for boss, _files, _creatures in BOSSES:
        for row_id, text, _cls in sheet_rows_for_boss(sections, boss):
            for m in re.finditer(r"\b\d{4,6}\b", text):
                spell = int(m.group(0))
                key = (boss, spell, row_id)
                if key in seen:
                    continue
                entries = cpp_by_spell.get((boss, spell), [])
                if not entries:
                    continue
                seen.add(key)
                pairs.append(Pair(boss, spell, row_id, text, entries[0]))

    print("rows  %s" % rows_file)
    print("cpp   %s" % cpp_root)
    print("sheet %s" % sheet_file)

    stats = {boss: {"pairs": 0, "match": 0, "diff": 0, "missing": 0, "known": 0}
             for boss, _files, _creatures in BOSSES}
    known = []
    failed = False

    for pair in pairs:
        stats[pair.boss]["pairs"] += 1
        outcome = compare_pair(pair, by_spell.get((pair.boss, pair.spell), []), known)
        stats[pair.boss][outcome] += 1
        if outcome in ("diff", "missing"):
            failed = True

    missing_cpp = set()
    for boss, _files, _creatures in BOSSES:
        outside_m = set()
        for _row_id, text, cls in sheet_rows_for_boss(sections, boss, cls=None):
            if cls == "M":
                continue
            for m in re.finditer(r"\b\d{4,6}\b", text):
                outside_m.add(int(m.group(0)))
        for _row_id, text, _cls in sheet_rows_for_boss(sections, boss):
            for m in re.finditer(r"\b\d{4,6}\b", text):
                spell = int(m.group(0))
                if spell not in enum_values.get(boss, set()):
                    continue
                if (boss, spell) in cpp_by_spell:
                    continue
                if spell in outside_m:
                    continue
                evs = [info for info in infos_by_boss[boss] if spell in info.spell_ids]
                if not evs:
                    continue
                helper = any(
                    any(other != spell and (boss, other) in cpp_by_spell for other in info.spell_ids)
                    for info in evs
                )
                if not helper:
                    missing_cpp.add((boss, spell))

    for boss, spell in sorted(missing_cpp):
        print("MISSING %d %s cpp" % (spell, boss))
        stats[boss]["missing"] += 1
        failed = True

    for boss, _files, _creatures in BOSSES:
        s = stats[boss]
        print("%-20s %2d pairs  match %2d  diff %2d  missing %2d  known %2d" % (
            boss, s["pairs"], s["match"], s["diff"], s["missing"], s["known"]))

    if args.verbose:
        for pair in pairs:
            print("PAIR %s %d %s" % (pair.boss, pair.spell, pair.row_id))
            print("  cpp  %s" % cpp_text(pair.entry))

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
