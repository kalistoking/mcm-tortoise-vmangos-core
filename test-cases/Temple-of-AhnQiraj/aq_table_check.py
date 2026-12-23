#!/usr/bin/env python3
"""Static check: the Temple of Ahn'Qiraj C++ and its SQL rows draw the same timers, picks and rolls.

No server, no lab. Reads only:
  modules/mod-temple-of-ahnqiraj/src/boss_*.cpp (and the huhuran/ouro helpers)
  sql/d6/temple_of_ahnqiraj_as_rows.sql  (or --rows-file)
  test-cases/Temple-of-AhnQiraj/SHEET.md (the M rows decide which spells matter)

Every pair is anchored by spell id. For each one the C++ initial/repeat timers,
the target rule (self, victim, random attacker, random but not the top) and the
rows chance are compared with the creature_ai_events row and the
creature_ai_scripts / generic_scripts steps that event starts. Row events that
are re-armed by a SET_EVENT_TIMER (115) or a MAP_TIMER (113) step are read from
the arm site, not from the parked p1..p4 values. A timer event missing
EFLAG_REPEATABLE fails when the C++ repeats, unless the repeat comes from that
external re-arm. A SHEET class E row prints KNOWN and does not fail.

--selftest mutates one row value and one C++ timer and requires the check to
fail both times.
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
from dataclasses import dataclass, field


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DEFAULT_CPP = os.path.join(ROOT, "modules", "mod-temple-of-ahnqiraj", "src")
DEFAULT_SHEET = os.path.join(ROOT, "test-cases", "Temple-of-AhnQiraj", "SHEET.md")
DEFAULT_ROWS = os.path.join(ROOT, "sql", "d6", "temple_of_ahnqiraj_as_rows.sql")

# (display name, C++ files, every creature whose timed rows belong to the boss)
BOSSES = [
    ("The Prophet Skeram", ["boss_skeram.cpp"], [15263, 15463]),
    ("Battleguard Sartura", ["boss_sartura.cpp"], [15516, 15984]),
    ("Fankriss the Unyielding", ["boss_fankriss.cpp"], [15510, 15630]),
    ("Princess Huhuran", ["temple_of_ahnqiraj_huhuran.cpp"], [15509]),
    ("Bug Trio", ["boss_bug_trio.cpp"], [15511, 15543, 15544, 15621]),
    ("Twin Emperors", ["boss_twinemperors.cpp"], [15275, 15276, 15316, 15317]),
    ("Viscidus", ["boss_viscidus.cpp"], [15299, 15667]),
    ("Ouro", ["boss_ouro.cpp"], [15517, 15712, 15718]),
    ("C'Thun", ["boss_cthun.cpp"], [15727, 15589, 15725, 15726, 15728, 15334, 15802]),
]
BOSS_NAMES = [b[0] for b in BOSSES]

# M-row spells that are timed on the rows side but have no C++ timer to compare:
# a health gate checked every update, an aura refreshed every update, or a cast
# retried every update while enraged.
SKIP_TIMED = {
    26068: "health gate, no C++ timer",
    18943: "aura refresh every update, no C++ timer",
    26616: "cast every update while enraged, no C++ timer",
    2313: "cast with True Fulfillment 785 in one step, no timer of its own",
    26525: "cast with True Fulfillment 785 in one step, no timer of its own",
}

MS = 1  # timers are compared in milliseconds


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
    def __init__(self, source, symbols=None):
        self.s = re.sub(r"\s+", "", source)
        self.i = 0
        self.symbols = symbols or {}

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
            if name in self.symbols:
                val = self.symbols[name]
                if isinstance(val, str):
                    return TimeParser(val, self.symbols).parse()
                v = float(val)
                return v, v
            if name in constants:
                v = constants[name]
                return v, v
            raise ValueError("unknown name %s" % name)
        raise ValueError("bad expression")


def parse_time_expr(source, symbols=None):
    if source is None:
        return None
    try:
        lo, hi = TimeParser(source, symbols).parse()
        return (int(round(lo)), int(round(hi)))
    except Exception:
        return None


def ranges_close(left, right):
    if left is None or right is None:
        return False
    return abs(left[0] - right[0]) <= MS and abs(left[1] - right[1]) <= MS


def add_ranges(left, right):
    if left is None or right is None:
        return None
    return (left[0] + right[0], left[1] + right[1])


# --------------------------------------------------------------------------
# C++ side
# --------------------------------------------------------------------------

@dataclass
class CppEntry:
    boss: str
    spell: int
    row: str
    file: str
    line: int
    initial: tuple
    repeat: tuple
    target: str
    known: bool = False
    note: str = ""


@dataclass
class Spec:
    boss: str
    row: str
    spell: int
    file: str
    struct: str = None
    method: str = "UpdateAI"
    kind: str = "var"
    var: str = None
    endvar: str = None
    index: int = 0
    init_re: str = None
    rep_re: str = None
    init_lit: str = None
    func: str = None
    init_symbols: dict = field(default_factory=dict)
    rep_symbols: dict = field(default_factory=dict)
    target: str = None
    events: tuple = ()
    rows_target: str = None
    one_shot: bool = False
    known: bool = False
    note: str = ""


class ProbeError(Exception):
    pass


def parse_enum_map(code):
    values = {}
    for m in re.finditer(r"#define\s+(\w+)\s+(-?\d+)\b", code):
        values[m.group(1)] = int(m.group(2))
    for m in re.finditer(r"\b(\w+)\s*=\s*(-?\d+)\s*[,}]", code):
        values.setdefault(m.group(1), int(m.group(2)))
    return values


def parse_symbols(code, enums):
    symbols = dict(enums)
    for m in re.finditer(r"#define\s+(\w+)\s+([^\n]+)", code):
        symbols[m.group(1)] = m.group(2).strip()
    for m in re.finditer(
            r"(?:static\s+)?(?:constexpr|const)\s+"
            r"(?:uint32_t|uint32|int32_t|int32|uint16_t|uint16|uint8|float|double)\s+"
            r"(\w+)\s*=\s*([^;]+);", code):
        symbols[m.group(1)] = m.group(2).strip()
    return symbols


def parse_functions(code):
    functions = {}
    for m in re.finditer(
            r"(?:static\s+)?(?:constexpr\s+)?"
            r"(?:uint32_t|uint32|int32_t|int32|uint16|uint8|int|bool|float|double)\s+"
            r"(\w+)\s*\([^)]*\)\s*(?:override\s*)?\{([^{}]*)\}", code):
        r = re.search(r"\breturn\s+([^;]+);", m.group(2))
        if r:
            functions[m.group(1)] = r.group(1).strip()
    return functions


def struct_body(code, name):
    m = re.search(r"\bstruct\s+" + re.escape(name) + r"\b[^;{]*\{", code)
    if not m:
        raise ProbeError("struct %s not found" % name)
    brace = code.find("{", m.end() - 1)
    end = find_matching(code, brace, "{", "}")
    return code[brace + 1:end], brace + 1


def method_body(parent, name):
    m = re.search(
        r"\b(?:void|bool|int|uint32_t|uint32)\s+" + re.escape(name)
        + r"\s*\([^)]*\)\s*(?:override\s*)?", parent)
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


def timer_blocks(text):
    for m in re.finditer(r"\bif\s*\(", text):
        open_idx = m.end() - 1
        try:
            close_idx = find_matching(text, open_idx, "(", ")")
        except ValueError:
            continue
        cond = text[open_idx + 1:close_idx]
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
        while j < len(text) and text[j].isspace():
            j += 1
        if j >= len(text) or text[j] != "{":
            continue
        try:
            end = find_matching(text, j, "{", "}")
        except ValueError:
            continue
        yield var, text[j + 1:end], m.start(), j + 1


def find_initial(parent, method, var):
    body, off = method_body(parent, method)
    if not body:
        raise ProbeError("method %s not found" % method)
    m = re.search(r"\b" + re.escape(var) + r"\s*=\s*([^;]+);", body)
    if not m:
        raise ProbeError("initial %s not found" % var)
    return m.group(1).strip(), off + m.start()


def find_loop_repeat(parent, method, var):
    body, off = method_body(parent, method)
    if not body:
        raise ProbeError("method %s not found" % method)
    for bvar, block, _cond, boff in timer_blocks(body):
        if bvar != var:
            continue
        m = re.search(r"\b" + re.escape(var) + r"\s*=\s*([^;]+);", block)
        if m:
            return m.group(1).strip(), off + boff + m.start()
    raise ProbeError("repeat %s not found in %s" % (var, method))


def find_assignment_in_block(parent, method, timer_var, target_var):
    body, off = method_body(parent, method)
    if not body:
        raise ProbeError("method %s not found" % method)
    for bvar, block, _cond, boff in timer_blocks(body):
        if bvar != timer_var:
            continue
        m = re.search(r"\b" + re.escape(target_var) + r"\s*=\s*([^;]+);", block)
        if m:
            return m.group(1).strip(), off + boff + m.start()
    raise ProbeError("assignment %s not found in the %s block" % (target_var, timer_var))


def find_func_return(parent, name):
    m = re.search(r"\b" + re.escape(name) + r"\s*\([^)]*\)\s*(?:override\s*)?\{", parent)
    if not m:
        raise ProbeError("function %s not found" % name)
    brace = parent.find("{", m.end() - 1)
    end = find_matching(parent, brace, "{", "}")
    inner = parent[brace + 1:end]
    r = re.search(r"\breturn\s+([^;]+);", inner)
    if not r:
        raise ProbeError("return of %s not found" % name)
    return r.group(1).strip(), m.start()


def parse_constructor(parent, var):
    m = re.search(r"\b" + re.escape(var) + r"\s*\(", parent)
    if not m:
        raise ProbeError("constructor %s not found" % var)
    start = m.end() - 1
    try:
        args, _end = read_parens(parent, start)
    except ValueError:
        raise ProbeError("unbalanced constructor %s" % var)
    return split_top_level(args), m.start()


def resolve_spell(expr, enums):
    expr = strip_outer(expr.strip())
    expr = expr.split("::")[-1]
    if re.fullmatch(r"\d+", expr):
        return int(expr)
    return enums.get(expr)


def eval_expr(expr, symbols, functions):
    if expr is None:
        return None
    expr = strip_outer(expr.strip())
    if not expr:
        return None
    if expr in functions:
        expr = functions[expr]
    # Replace empty-argument calls (helper functions) by their return expression.
    def repl(m):
        name = m.group(1)
        key = name.split("::")[-1]
        if key in functions:
            return "(" + functions[key] + ")"
        return m.group(0)
    expr = re.sub(r"\b([A-Za-z_]\w*(?:::[A-Za-z_]\w*)?)\s*\(\s*\)", repl, expr)
    return parse_time_expr(expr, symbols)


def classify_select(text):
    idx = text.find("SelectAttackingTarget")
    if idx < 0:
        return None
    try:
        args, _end = read_parens(text, idx + len("SelectAttackingTarget"))
    except ValueError:
        return None
    parts = split_top_level(args)
    kind = "top" if parts and "TOPAGGRO" in parts[0] else "random"
    pos = 0
    if len(parts) > 1 and re.fullmatch(r"\d+", parts[1].strip()):
        pos = int(parts[1].strip())
    if kind == "random" and pos > 0:
        return "random_not_top"
    return kind


def classify_target(expr, block):
    t = strip_outer(expr.strip())
    if t:
        if t in ("m_creature", "me", "this"):
            return "self"
        if "GetVictim" in t:
            return "victim"
        if "SelectAttackingTarget" in t:
            return classify_select(t)
        if "GetPlayerInP2PRange" in t:
            try:
                args, _end = read_parens(t, t.find("("))
            except ValueError:
                return "random"
            parts = split_top_level(args)
            last = parts[-1].strip() if parts else ""
            return "random_not_top" if last == "true" else "random"
        if "GetOtherBoss" in t:
            return "friend"
        if "FindLowestHpFriendlyUnit" in t or "DoFindFriendlyMissingBuff" in t:
            return "friend"
        if re.fullmatch(r"[A-Za-z_]\w*", t):
            m = re.search(r"\b" + re.escape(t) + r"\s*=\s*([^;]+);", block)
            if m:
                return classify_target(m.group(1), block)
    if "GetPlayerInP2PRange" in block:
        try:
            idx = block.find("GetPlayerInP2PRange")
            args, _end = read_parens(block, idx + len("GetPlayerInP2PRange"))
            parts = split_top_level(args)
            last = parts[-1].strip() if parts else ""
            return "random_not_top" if last == "true" else "random"
        except ValueError:
            return "random"
    if "SelectAttackingTarget" in block:
        return classify_select(block)
    if "FindLowestHpFriendlyUnit" in block or "DoFindFriendlyMissingBuff" in block:
        return "friend"
    if "GetOtherBoss" in block:
        return "friend"
    return None


def find_loop_cast_target(parent, method, var, spell, enums):
    body, _off = method_body(parent, method)
    if not body:
        raise ProbeError("method %s not found" % method)
    for bvar, block, _cond, _boff in timer_blocks(body):
        if bvar != var:
            continue
        for m in re.finditer(r"\b(DoCastSpellIfCan|CastSpell)\s*\(", block):
            try:
                args, _end = read_parens(block, m.end() - 1)
            except ValueError:
                continue
            parts = split_top_level(args)
            if len(parts) < 2:
                continue
            if resolve_spell(parts[1], enums) == spell:
                cat = classify_target(parts[0], block)
                if cat:
                    return cat
        cat = classify_target("", block)
        if cat:
            return cat
    raise ProbeError("cast of %d not found in the %s block" % (spell, var))


def probe_spec(spec, code):
    enums = parse_enum_map(code)
    symbols = parse_symbols(code, enums)
    functions = parse_functions(code)

    if spec.struct:
        parent, parent_off = struct_body(code, spec.struct)
    else:
        parent, parent_off = code, 0

    if spec.kind == "var":
        init_expr, init_rel = find_initial(parent, "Reset", spec.var)
        initial = eval_expr(init_expr, symbols, functions)
        if initial is None:
            raise ProbeError("cannot parse initial %s" % init_expr)
        line_rel = init_rel
        if spec.one_shot:
            repeat = None
        else:
            rep_expr, rep_rel = find_loop_repeat(parent, spec.method, spec.var)
            repeat = eval_expr(rep_expr, symbols, functions)
            if repeat is None:
                raise ProbeError("cannot parse repeat %s" % rep_expr)
            line_rel = rep_rel
        target = spec.target or find_loop_cast_target(parent, spec.method, spec.var, spec.spell, enums)

    elif spec.kind == "cycle":
        init_expr, init_rel = find_initial(parent, "Reset", spec.var)
        initial = eval_expr(init_expr, symbols, functions)
        if initial is None:
            raise ProbeError("cannot parse initial %s" % init_expr)
        dur_expr, dur_rel = find_assignment_in_block(parent, spec.method, spec.var, spec.endvar)
        post_expr, _post_rel = find_assignment_in_block(parent, spec.method, spec.endvar, spec.var)
        duration = eval_expr(dur_expr, symbols, functions)
        post = eval_expr(post_expr, symbols, functions)
        repeat = add_ranges(duration, post)
        if duration is None or post is None or repeat is None:
            raise ProbeError("cannot parse the %s cycle" % spec.var)
        line_rel = dur_rel
        target = spec.target or find_loop_cast_target(parent, spec.method, spec.var, spec.spell, enums)

    elif spec.kind == "web":
        reset, _reset_off = method_body(parent, "Reset")
        m = re.search(r"ReinitializeWebTimers\((\d+)\)", reset)
        if not m:
            raise ProbeError("web initial add not found")
        add = int(m.group(1))
        pat = (r"entangleTimers\[%d\]\s*=\s*std::make_pair\(\s*"
               r"(urand\([^)]*\))" % spec.index)
        wm = re.search(pat, parent)
        if not wm:
            raise ProbeError("web window %d not found" % spec.index)
        expr = wm.group(1)
        initial = eval_expr(expr, dict(symbols, add=add), functions)
        repeat = eval_expr(expr, dict(symbols, add=0), functions)
        if initial is None or repeat is None:
            raise ProbeError("cannot parse web window %d" % spec.index)
        line_rel = wm.start()
        target = spec.target or "random"

    elif spec.kind == "spelltimer":
        args, ctor_rel = parse_constructor(parent, spec.var)
        if len(args) < 6:
            raise ProbeError("constructor %s has too few arguments" % spec.var)
        if resolve_spell(args[1], enums) != spec.spell:
            raise ProbeError("constructor %s is not spell %d" % (spec.var, spec.spell))
        init_expr = args[2]
        reset_expr = args[3]
        initial = eval_expr(init_expr, symbols, functions)
        repeat = eval_expr(reset_expr, symbols, functions)
        if initial is None or repeat is None:
            raise ProbeError("cannot parse %s timers" % spec.var)
        func_name = args[5].strip()
        target = {"selectSelfFunc": "self", "selectTargetFunc": "victim"}.get(func_name)
        line_rel = ctor_rel

    elif spec.kind == "func":
        expr, func_rel = find_func_return(parent, spec.func)
        initial = eval_expr(expr, symbols, functions)
        repeat = initial
        if initial is None:
            raise ProbeError("cannot parse %s" % spec.func)
        line_rel = func_rel
        target = spec.target

    elif spec.kind == "custom":
        if spec.init_re:
            m = re.search(spec.init_re, parent, re.S)
            if not m:
                raise ProbeError("initial pattern not found")
            initial = eval_expr(m.group(1), dict(symbols, **spec.init_symbols), functions)
            line_rel = m.start()
        else:
            initial = eval_expr(spec.init_lit or "0", dict(symbols, **spec.init_symbols), functions)
            line_rel = 0
        if initial is None:
            raise ProbeError("cannot parse initial expression")
        if spec.one_shot:
            repeat = None
        elif spec.rep_re:
            m = re.search(spec.rep_re, parent, re.S)
            if not m:
                raise ProbeError("repeat pattern not found")
            repeat = eval_expr(m.group(1), dict(symbols, **spec.rep_symbols), functions)
            if repeat is None:
                raise ProbeError("cannot parse repeat expression")
            if not spec.init_re:
                line_rel = m.start()
        else:
            repeat = None
        target = spec.target

    else:
        raise ProbeError("unknown probe kind %s" % spec.kind)

    return CppEntry(
        boss=spec.boss,
        spell=spec.spell,
        row=spec.row,
        file=spec.file,
        line=line_of(code, parent_off + line_rel),
        initial=initial,
        repeat=repeat,
        target=target,
        known=spec.known,
        note=spec.note,
    )


# --------------------------------------------------------------------------
# the pairs
# --------------------------------------------------------------------------

SPECS = [
    # The Prophet Skeram (the images share the AI struct; the rows are the true Prophet's)
    Spec("The Prophet Skeram", "SK-M1", 26192, "boss_skeram.cpp",
         struct="boss_skeramAI", method="UpdateAI", kind="var",
         var="ArcaneExplosion_Timer", events=(1526334,), rows_target="victim", known=True,
         note="E row: C++ retries a too-small crowd after 1000 ms, rows on every AI update"),
    Spec("The Prophet Skeram", "SK-M2", 26194, "boss_skeram.cpp",
         struct="boss_skeramAI", method="UpdateAI", kind="var",
         var="EarthShock_Timer", events=(1526335,), rows_target="victim"),
    Spec("The Prophet Skeram", "SK-M3", 785, "boss_skeram.cpp",
         struct="boss_skeramAI", method="UpdateAI", kind="var",
         var="FullFillment_Timer", events=(1526336,), target="nearest",
         note="the nearest hostile player within 40 yd; no category compare"),
    Spec("The Prophet Skeram", "SK-M4", 4801, "boss_skeram.cpp",
         struct="boss_skeramAI", method="UpdateAI", kind="var",
         var="Blink_Timer", events=(1526337,), rows_target="self", target="self"),

    # Battleguard Sartura and her Royal Guard
    Spec("Battleguard Sartura", "SA-M1", 26083, "boss_sartura.cpp",
         struct="boss_sarturaAI", method="UpdateAI", kind="cycle",
         var="m_uiWhirlWindTimer", endvar="m_uiWhirlWindEndTimer",
         events=(1551611,), rows_target="self"),
    Spec("Battleguard Sartura", "SA-M3", 25174, "boss_sartura.cpp",
         struct="boss_sarturaAI", method="UpdateAI", kind="var",
         var="m_uiCleaveTimer", events=(1551612,), rows_target="victim"),
    Spec("Battleguard Sartura", "SA-M6", 26038, "boss_sartura.cpp",
         struct="mob_sartura_royal_guardAI", method="UpdateAI", kind="cycle",
         var="m_uiWhirlWindTimer", endvar="m_uiWhirlWindEndTimer",
         events=(1598411,), rows_target="self"),
    Spec("Battleguard Sartura", "SA-M6", 19813, "boss_sartura.cpp",
         struct="mob_sartura_royal_guardAI", method="UpdateAI", kind="var",
         var="m_uiKnockbackTimer", events=(1598412,), rows_target="victim"),

    # Fankriss the Unyielding and his spawns
    Spec("Fankriss the Unyielding", "FK-M1", 25646, "boss_fankriss.cpp",
         struct="boss_fankrissAI", method="UpdateAI", kind="var",
         var="m_uiMortalWoundTimer", events=(1551011,), rows_target="victim"),
    Spec("Fankriss the Unyielding", "FK-M2", 720, "boss_fankriss.cpp",
         struct="boss_fankrissAI", method="Reset", kind="web", index=0,
         target="random", events=(1551012,), rows_target="random"),
    Spec("Fankriss the Unyielding", "FK-M2", 731, "boss_fankriss.cpp",
         struct="boss_fankrissAI", method="Reset", kind="web", index=1,
         target="random", events=(1551013,), rows_target="random"),
    Spec("Fankriss the Unyielding", "FK-M2", 1121, "boss_fankriss.cpp",
         struct="boss_fankrissAI", method="Reset", kind="web", index=2,
         target="random", events=(1551014,), rows_target="random"),
    Spec("Fankriss the Unyielding", "FK-M5", 26662, "boss_fankriss.cpp",
         kind="custom", init_re=r"w\.enrageTimer\s*=\s*([^;]+);",
         init_symbols={"i": 0}, one_shot=True, target="self",
         events=(1563011,), rows_target="self"),
    Spec("Fankriss the Unyielding", "FK-M5", 26662, "boss_fankriss.cpp",
         kind="custom", init_re=r"w\.enrageTimer\s*=\s*([^;]+);",
         init_symbols={"i": 1}, one_shot=True, target="self",
         events=(1563012,), rows_target="self"),
    Spec("Fankriss the Unyielding", "FK-M5", 26662, "boss_fankriss.cpp",
         kind="custom", init_re=r"w\.enrageTimer\s*=\s*([^;]+);",
         init_symbols={"i": 2}, one_shot=True, target="self",
         events=(1563013,), rows_target="self"),

    # Princess Huhuran
    Spec("Princess Huhuran", "HU-M1", 26051, "temple_of_ahnqiraj_huhuran.cpp",
         struct="boss_huhuranAI", method="UpdateAI", kind="var",
         var="m_uiFrenzyTimer", events=(1550911,), rows_target="self"),
    Spec("Princess Huhuran", "HU-M2", 26180, "temple_of_ahnqiraj_huhuran.cpp",
         struct="boss_huhuranAI", method="UpdateAI", kind="var",
         var="m_uiWyvernTimer", events=(1550912,), rows_target="victim"),
    Spec("Princess Huhuran", "HU-M3", 26050, "temple_of_ahnqiraj_huhuran.cpp",
         struct="boss_huhuranAI", method="UpdateAI", kind="var",
         var="m_uiSpitTimer", events=(1550913,), rows_target="victim"),
    Spec("Princess Huhuran", "HU-M4", 26053, "temple_of_ahnqiraj_huhuran.cpp",
         struct="boss_huhuranAI", method="UpdateAI", kind="var",
         var="m_uiNoxiousPoisonTimer", events=(1550914,), rows_target="random"),

    # Bug Trio
    Spec("Bug Trio", "BT-M1", 19983, "boss_bug_trio.cpp",
         struct="boss_kriAI", method="UpdateBugAI", kind="var",
         var="m_uiCleaveTimer", events=(1551111,), rows_target="victim"),
    Spec("Bug Trio", "BT-M1", 25812, "boss_bug_trio.cpp",
         struct="boss_kriAI", method="UpdateBugAI", kind="var",
         var="m_uiToxicVolleyTimer", events=(1551112,), rows_target="self"),
    Spec("Bug Trio", "BT-M1", 3391, "boss_bug_trio.cpp",
         struct="boss_kriAI", method="UpdateBugAI", kind="var",
         var="m_uiThrashTimer", events=(1551113,), rows_target="self"),
    Spec("Bug Trio", "BT-M3", 19408, "boss_bug_trio.cpp",
         struct="boss_yaujAI", method="UpdateBugAI", kind="var",
         var="m_uiFearTimer", events=(1554311,), rows_target="self"),
    Spec("Bug Trio", "BT-M4", 25807, "boss_bug_trio.cpp",
         struct="boss_yaujAI", method="UpdateBugAI", kind="var",
         var="m_uiHealTimer", events=(1554312, 1554313), rows_target="self"),
    Spec("Bug Trio", "BT-M5", 24213, "boss_bug_trio.cpp",
         struct="boss_yaujAI", method="UpdateBugAI", kind="var",
         var="m_uiRavageTimer", events=(1554314,), rows_target="victim"),
    Spec("Bug Trio", "BT-M8", 26561, "boss_bug_trio.cpp",
         struct="boss_vemAI", method="UpdateBugAI", kind="var",
         var="m_uiChargeTimer", events=(1554411,), rows_target="random"),
    Spec("Bug Trio", "BT-M9", 18813, "boss_bug_trio.cpp",
         struct="boss_vemAI", method="UpdateBugAI", kind="var",
         var="m_uiKnockBackTimer", events=(1554412,), rows_target="victim"),
    Spec("Bug Trio", "BT-E1", 19128, "boss_bug_trio.cpp",
         struct="boss_vemAI", method="UpdateBugAI", kind="var",
         var="m_uiKnockdownTimer", target="random",
         events=(1554413,), rows_target="victim", known=True,
         note="the C++ picks a melee target but casts on the victim"),

    # Twin Emperors
    Spec("Twin Emperors", "TE-M3", 7393, "boss_twinemperors.cpp",
         struct="boss_veklorAI", method="TryHealBrother", kind="var",
         var="healTimer", events=(1527647,), rows_target="friend"),
    Spec("Twin Emperors", "TE-M4", 26607, "boss_twinemperors.cpp",
         struct="boss_veklorAI", method="UpdateBlizzard", kind="var",
         var="blizzardTimer", events=(1527648,), rows_target="random_not_top"),
    Spec("Twin Emperors", "TE-M4", 568, "boss_twinemperors.cpp",
         struct="boss_veklorAI", method="updateArcaneBurst", kind="var",
         var="arcaneBurstTimer", events=(1527649,), rows_target=None),
    Spec("Twin Emperors", "TE-M4", 26006, "boss_twinemperors.cpp",
         struct="boss_veklorAI", method="UpdateEmperor", kind="custom",
         init_lit="0",
         rep_re=r"shadowBoltTimer\s*=\s*(urand\(SHADOWBOLT_MELEE_MIN_CD,\s*SHADOWBOLT_MELEE_MAX_CD\));",
         target="victim", events=(1527650,), rows_target="victim"),
    Spec("Twin Emperors", "TE-M4", 26006, "boss_twinemperors.cpp",
         struct="boss_veklorAI", method="UpdateEmperor", kind="custom",
         init_lit="0",
         rep_re=r"shadowBoltTimer\s*=\s*(urand\(SHADOWBOLT_RANGED_MIN_CD,\s*SHADOWBOLT_RANGED_MAX_CD\));",
         target="victim", events=(1527651,), rows_target="victim"),
    Spec("Twin Emperors", "TE-M5", 802, "boss_twinemperors.cpp",
         struct="boss_veknilashAI", kind="func", func="GetBugSpellCooldown",
         target="random", events=(1527546,), rows_target=None),
    Spec("Twin Emperors", "TE-M5", 804, "boss_twinemperors.cpp",
         struct="boss_veklorAI", kind="func", func="GetBugSpellCooldown",
         target="random", events=(1527646,), rows_target=None),

    # Viscidus
    Spec("Viscidus", "VI-M1", 25993, "boss_viscidus.cpp",
         struct="boss_viscidusAI", method="UpdateAI", kind="var",
         var="m_uiPoisonShockTimer", events=(1529912,), rows_target="self"),
    Spec("Viscidus", "VI-M1", 25991, "boss_viscidus.cpp",
         struct="boss_viscidusAI", method="UpdateAI", kind="var",
         var="m_uiPoisonBoltVolleyTimer", events=(1529913,), rows_target="self"),

    # Ouro
    Spec("Ouro", "OU-M1", 26103, "boss_ouro.cpp",
         struct="boss_ouroAI", method="UpdateAI", kind="var",
         var="m_uiSweepTimer", events=(1551711,), rows_target="self"),
    Spec("Ouro", "OU-M2", 26102, "boss_ouro.cpp",
         struct="boss_ouroAI", method="UpdateAI", kind="var",
         var="m_uiSandBlastTimer", events=(1551712,), rows_target=None),
    Spec("Ouro", "OU-M4", 26262, "boss_ouro.cpp",
         struct="boss_ouroAI", kind="custom",
         init_re=r"m_bSubmerged\s*=\s*true;\s*m_uiSubmergeTimer\s*=\s*([^;]+);",
         one_shot=True, target="self", events=(1551730,), rows_target="self"),
    Spec("Ouro", "OU-M6", 26617, "boss_ouro.cpp",
         struct="boss_ouroAI", method="UpdateAI", kind="var",
         var="m_uiSummonMoundTimer", events=(1551725,), rows_target="self"),

    # C'Thun
    Spec("C'Thun", "CT-M1", 26134, "boss_cthun.cpp",
         struct="eye_of_cthunAI", kind="custom", init_lit="0",
         rep_re=r"eyeBeamCooldown\s*=\s*(P1_GREEN_BEAM_COOLDOWN)\s*;",
         target=None, events=(1558905,), rows_target=None),
    Spec("C'Thun", "CT-M2", 26137, "boss_cthun.cpp",
         struct="eye_of_cthunAI", kind="var", var="greenBeamPhaseTimer",
         one_shot=True, target="self", events=(1558907,), rows_target="self"),
    Spec("C'Thun", "CT-M4", 26143, "boss_cthun.cpp",
         struct="eye_tentacleAI", kind="custom", init_lit="0",
         rep_re=r"nextMFAttempt\s*=\s*(MIND_FLAY_COOLDOWN_ON_RESIST)\s*;",
         target=None, events=(1572610,), rows_target=None),
    Spec("C'Thun", "CT-M5", 26141, "boss_cthun.cpp",
         struct="clawTentacle", kind="spelltimer", var="hamstringTimer",
         events=(1572512,), rows_target="victim"),
    Spec("C'Thun", "CT-M8", 6524, "boss_cthun.cpp",
         struct="giant_claw_tentacleAI", kind="spelltimer", var="groundTremorTimer",
         events=(1572816,), rows_target="victim"),
    Spec("C'Thun", "CT-M8", 3391, "boss_cthun.cpp",
         struct="giant_claw_tentacleAI", kind="spelltimer", var="trashTimer",
         events=(1572817,), rows_target="victim"),
]


# --------------------------------------------------------------------------
# rows side
# --------------------------------------------------------------------------

@dataclass
class EventInfo:
    id: int
    creature_id: int
    line: int
    event_type: int
    flags: int
    chance: float
    initial: list
    repeat: tuple
    repeat_external: bool
    casts: list
    spell_ids: set

    def target_for(self, spell):
        for cast_spell, cat, _tt, _tp1, _cond in self.casts:
            if cast_spell == spell:
                return cat
        return None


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


def row_int(row, index, default=0):
    try:
        return int(row[index])
    except (IndexError, TypeError, ValueError):
        return default


TARGET_CATEGORY = {
    0: "self",
    1: "victim",
    4: "random",
    5: "random_not_top",
    6: "self",
    9: "friend",
    15: "friend",
    17: "friend",
    21: "friend",
    24: "friend",
    35: "farthest",
    36: None,
    31: None,
}


def target_category(target_type, provided=None, last_pick=None):
    if target_type == 0:
        if provided is not None:
            return target_category(provided[0], None, None)
        return "self"
    if target_type == 31:
        if last_pick is not None:
            return target_category(last_pick[0], None, None)
        return None
    return TARGET_CATEGORY.get(target_type)


def collect_casts(event, scripts):
    casts = []
    spell_ids = set()
    visited = set()

    def walk(script_id, provided=None):
        if script_id in visited:
            return
        visited.add(script_id)
        last_pick = None
        for _line, row in scripts.get(script_id, []):
            command = row_int(row, 3)
            target_type = row_int(row, 10)
            target_param1 = row_int(row, 8)
            if command == 39:
                child = row_int(row, 4)
                if child:
                    walk(child, (target_type, target_param1))
            elif command == 107:
                last_pick = (target_type, target_param1)
            elif command in (15, 74):
                spell = row_int(row, 4)
                if not spell:
                    continue
                cat = target_category(target_type, provided, last_pick)
                casts.append((spell, cat, target_type, target_param1, row_int(row, 20)))
                spell_ids.add(spell)

    script_ids = [int(event["a1"]), int(event["a2"]), int(event["a3"])]
    script_ids = [sid for sid in script_ids if sid]
    if not script_ids:
        script_ids = [int(event["id"])]
    for sid in script_ids:
        walk(sid)
    return casts, spell_ids


def load_rows(path):
    tables = parse_sql_file(path)
    raw_events = []
    for number, values in tables.get("creature_ai_events", []):
        if len(values) < 15:
            continue
        raw_events.append({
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
        scripts[sid].sort(key=lambda item: (row_int(item[1], 1), row_int(item[1], 2), item[0]))

    armings = defaultdict(list)
    rotations = defaultdict(list)
    for sid, rows in scripts.items():
        for _line, row in rows:
            command = row_int(row, 3)
            if command == 115:
                if row_int(row, 14) != 0:
                    continue
                event_id = row_int(row, 4)
                ms = row_int(row, 5)
                rmax = row_int(row, 7)
                if not event_id:
                    continue
                if rmax:
                    armings[event_id].append((min(ms, rmax), max(ms, rmax), sid))
                else:
                    armings[event_id].append((ms, ms, sid))
            elif command == 113:
                child = row_int(row, 4)
                if child:
                    rotations[child].append((row_int(row, 5), row_int(row, 6)))

    events_by_id = {}
    for event in raw_events:
        event_id = int(event["id"])
        event_type = int(event["event_type"])
        p1, p2 = int(event["p1"]), int(event["p2"])
        p3, p4 = int(event["p3"]), int(event["p4"])
        arms = armings.get(event_id, [])
        initial = []
        if event_type == 38:
            initial = [(a[0], a[1]) for a in arms] or [(0, 0)]
        elif event_type == 0:
            if arms and p1 + p2 >= 3600000:
                initial = [(a[0], a[1]) for a in arms]
            else:
                initial = [(p1, p2)]
        else:
            initial = [(p1, p2)]

        repeat = (p3, p4)
        repeat_external = False
        if event_type == 0 and p3 == 0 and p4 == 0 and arms:
            for _lo, _hi, sid in arms:
                sched = rotations.get(sid)
                if sched:
                    repeat = sched[0]
                    repeat_external = True
                    break

        casts, spell_ids = collect_casts(event, scripts)
        timed = event_type in (0, 38) and (
            any((p1, p2, p3, p4)) or bool(arms)
        )
        events_by_id[event_id] = EventInfo(
            id=event_id,
            creature_id=int(event["creature_id"]),
            line=int(event["line"]),
            event_type=event_type,
            flags=int(event["flags"]),
            chance=float(event["chance"]),
            initial=initial,
            repeat=repeat,
            repeat_external=repeat_external,
            casts=casts,
            spell_ids=spell_ids,
        )
    return raw_events, scripts, events_by_id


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
    return str(value[0]) if value[0] == value[1] else "%d..%d" % (value[0], value[1])


def fmt_target(value):
    return value if value else "none"


def cpp_text(entry):
    return "%s:%d initial %s repeat %s target %s" % (
        entry.file, entry.line, fmt_range(entry.initial),
        fmt_range(entry.repeat), fmt_target(entry.target),
    )


def rows_text(info, spell):
    initials = "|".join(fmt_range(value) for value in info.initial)
    repeat = fmt_range(info.repeat)
    if info.repeat_external:
        repeat += " (rotation)"
    return "L%d event %d initial %s repeat %s chance %g flags 0x%X target %s" % (
        info.line, info.id, initials, repeat, info.chance, info.flags,
        fmt_target(info.target_for(spell)),
    )


def choose_event(spec, entry, events_by_id):
    candidates = []
    for index, event_id in enumerate(spec.events):
        info = events_by_id.get(event_id)
        if info is not None and spec.spell in info.spell_ids:
            candidates.append((index, info))
    if not candidates:
        return None

    def score(item):
        index, info = item
        target_ok = spec.rows_target is None or info.target_for(spec.spell) == spec.rows_target
        timers_ok = any(ranges_close(entry.initial, value) for value in info.initial)
        if not spec.one_shot and entry.repeat is not None:
            timers_ok = timers_ok and ranges_close(entry.repeat, info.repeat)
        return (0 if target_ok else 1, 0 if timers_ok else 1, index)

    return sorted(candidates, key=score)[0][1]


def compare(spec, entry, info):
    problems = []
    if not any(ranges_close(entry.initial, value) for value in info.initial):
        problems.append("initial")
    if not spec.one_shot and entry.repeat is not None:
        if not ranges_close(entry.repeat, info.repeat):
            problems.append("repeat")
    cpp_target = entry.target
    rows_target = info.target_for(spec.spell)
    if cpp_target in ("self", "victim", "random", "random_not_top"):
        if rows_target in ("self", "victim", "random", "random_not_top"):
            if cpp_target != rows_target:
                problems.append("target")
    if abs(info.chance - 100.0) > 0.5:
        problems.append("chance")
    require_repeatable = (
        not spec.one_shot and entry.repeat is not None and not info.repeat_external
    )
    if require_repeatable and not (info.flags & 1):
        problems.append("repeatable")

    if spec.known:
        print("KNOWN %s %s: C++ %s / rows %s%s" % (
            spec.row, spec.spell, cpp_text(entry), rows_text(info, spec.spell),
            (" [" + ",".join(problems) + "]") if problems else " (timers equal)",
        ))
        if spec.note:
            print("  %s" % spec.note)
        return "known"

    if problems:
        print("DIFF %s %s %d: C++ %s / rows %s [%s]" % (
            spec.boss, spec.row, spec.spell, cpp_text(entry),
            rows_text(info, spec.spell), ",".join(problems),
        ))
        return "diff"
    return "match"


# --------------------------------------------------------------------------
# paths and self test
# --------------------------------------------------------------------------

def find_rows_file():
    if os.path.exists(DEFAULT_ROWS):
        return DEFAULT_ROWS
    env = os.environ.get("AQ_ROWS_FILE")
    if env and os.path.exists(env):
        return env
    parent = os.path.dirname(ROOT)
    siblings = sorted(glob.glob(os.path.join(parent, "*", "sql", "d6", "temple_of_ahnqiraj_as_rows.sql")))
    preferred = [path for path in siblings if "1181dev" in path]
    if preferred:
        return preferred[0]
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
            if "Princess Huhuran - Frenzy while she has none" not in line:
                continue
            new_line = line.replace("137, 10000, 20000, 10000, 20000,",
                                    "137, 11000, 20000, 10000, 20000,", 1)
            if new_line != line:
                mutated = "\n".join(lines[:index] + [new_line] + lines[index + 1:]) + "\n"
                break
        if mutated is None:
            print("SELFTEST FAIL: could not find the Huhuran Frenzy row to mutate")
            return 1
        rows_mut = os.path.join(tmp, "rows_mutated.sql")
        with open(rows_mut, "w", encoding="utf-8") as fh:
            fh.write(mutated)
        cmd = list(base)
        cmd[cmd.index("--rows-file") + 1] = rows_mut
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 or "DIFF Princess Huhuran HU-M1 26051" not in proc.stdout:
            print("SELFTEST FAIL: mutated rows value was not reported")
            print(proc.stdout)
            print(proc.stderr)
            return 1
        print("SELFTEST rows mutation (event 1550911 initial 10000 -> 11000): exit 1")

        cpp_mut = os.path.join(tmp, "src")
        shutil.copytree(cpp_root, cpp_mut)
        huhuran = os.path.join(cpp_mut, "temple_of_ahnqiraj_huhuran.cpp")
        source = open(huhuran, encoding="utf-8", errors="replace").read()
        changed, count = re.subn(r"m_uiSpitTimer\s*=\s*8000\s*;",
                                 "m_uiSpitTimer = 9000;", source, count=1)
        if count != 1:
            print("SELFTEST FAIL: could not find the Huhuran Acid Spit timer to mutate")
            return 1
        with open(huhuran, "w", encoding="utf-8") as fh:
            fh.write(changed)
        cmd = list(base)
        cmd[cmd.index("--cpp-root") + 1] = cpp_mut
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 or "DIFF Princess Huhuran HU-M3 26050" not in proc.stdout:
            print("SELFTEST FAIL: mutated C++ timer was not reported")
            print(proc.stdout)
            print(proc.stderr)
            return 1
        print("SELFTEST cpp mutation (m_uiSpitTimer 8000 -> 9000): exit 1")

    print("SELFTEST PASS")
    return 0


def report_known_cthun(cpp_root, events_by_id):
    path = os.path.join(cpp_root, "boss_cthun.cpp")
    if not os.path.exists(path):
        print("KNOWN CT-M7: C++ source missing")
        return
    text = open(path, encoding="utf-8", errors="replace").read()
    code = strip_comments(text)
    enums = parse_enum_map(code)
    symbols = parse_symbols(code, enums)
    functions = parse_functions(code)
    m = re.search(r"P2_FIRST_GIANT_CLAW_SPAWN\s*=\s*([^;]+);", code)
    cpp_value = eval_expr(m.group(1), symbols, functions) if m else None
    line = line_of(code, m.start()) if m else 0
    info = events_by_id.get(1572717)
    if info is None:
        print("KNOWN CT-M7: the rows event 1572717 is missing")
        return
    rows_value = info.initial[0] if info.initial else None
    if cpp_value is not None and rows_value is not None and ranges_close(cpp_value, rows_value):
        print("KNOWN CT-M7: C++ boss_cthun.cpp:%d first giant claw %s / rows %s (equal; E row)" % (
            line, fmt_range(cpp_value), rows_text(info, 0)))
    else:
        print("KNOWN CT-M7: C++ boss_cthun.cpp:%d first giant claw %s / rows %s (E: rows starts earlier)" % (
            line, fmt_range(cpp_value), rows_text(info, 0)))


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description="Temple of Ahn'Qiraj C++ vs SQL row table check")
    parser.add_argument("--rows-file", help="temple_of_ahnqiraj_as_rows.sql")
    parser.add_argument("--cpp-root", help="modules/mod-temple-of-ahnqiraj/src")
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

    print("rows  %s" % rows_file)
    print("cpp   %s" % cpp_root)
    print("sheet %s" % sheet_file)

    raw_events, _scripts, events_by_id = load_rows(rows_file)
    sections = parse_sheet(sheet_file)

    stats = {boss: {"pairs": 0, "match": 0, "diff": 0, "missing": 0, "known": 0}
             for boss in BOSS_NAMES}
    failed = False

    code_cache = {}

    def source_for(fname):
        if fname not in code_cache:
            path = os.path.join(cpp_root, fname)
            if not os.path.exists(path):
                raise ProbeError("missing source %s" % path)
            text = open(path, encoding="utf-8", errors="replace").read()
            code_cache[fname] = strip_comments(text)
        return code_cache[fname]

    spec_spells = set()
    for spec in SPECS:
        stats[spec.boss]["pairs"] += 1
        spec_spells.add((spec.boss, spec.spell))
        try:
            code = source_for(spec.file)
            entry = probe_spec(spec, code)
        except Exception as exc:
            print("MISSING %d %s cpp (%s)" % (spec.spell, spec.boss, exc))
            stats[spec.boss]["missing"] += 1
            failed = True
            continue

        info = choose_event(spec, entry, events_by_id)
        if info is None:
            print("MISSING %d %s rows" % (spec.spell, spec.boss))
            stats[spec.boss]["missing"] += 1
            failed = True
            continue

        outcome = compare(spec, entry, info)
        stats[spec.boss][outcome] += 1
        if outcome == "diff":
            failed = True
        if args.verbose:
            print("PAIR %s %s %d" % (spec.boss, spec.row, spec.spell))
            print("  cpp  %s" % cpp_text(entry))
            print("  rows %s" % rows_text(info, spec.spell))

    # Every timed spell in an M row must have a pair, unless it is a known
    # non-timer (a health gate or a per-update refresh).
    timed_spells = set()
    for event in raw_events:
        info = events_by_id.get(int(event["id"]))
        if info is None or info.event_type not in (0, 38):
            continue
        if not info.initial and not info.repeat:
            continue
        for boss, _files, creatures in BOSSES:
            if info.creature_id in creatures:
                for spell in info.spell_ids:
                    timed_spells.add((boss, spell))

    printed_skips = set()
    for boss in BOSS_NAMES:
        for row_id, text, cls in sheet_rows_for_boss(sections, boss):
            if cls != "M":
                continue
            for m in re.finditer(r"\b\d{3,6}\b", text):
                spell = int(m.group(0))
                if (boss, spell) not in timed_spells:
                    continue
                if (boss, spell) in spec_spells:
                    continue
                if spell in SKIP_TIMED:
                    if (boss, spell) not in printed_skips:
                        printed_skips.add((boss, spell))
                        print("SKIP %d %s %s" % (spell, boss, SKIP_TIMED[spell]))
                    continue
                print("MISSING %d %s cpp" % (spell, boss))
                stats[boss]["missing"] += 1
                failed = True

    report_known_cthun(cpp_root, events_by_id)
    stats["C'Thun"]["known"] += 1

    for boss in BOSS_NAMES:
        s = stats[boss]
        print("%-24s %2d pairs  match %2d  diff %2d  missing %2d  known %2d" % (
            boss, s["pairs"], s["match"], s["diff"], s["missing"], s["known"]))

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
