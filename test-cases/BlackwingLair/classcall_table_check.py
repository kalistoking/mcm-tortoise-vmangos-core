"""Nefarian's nine class calls: the C++ table against the rows, statically (no world).

Run: python -I test-cases/BlackwingLair/classcall_table_check.py [--rows-ref REF | --rows-file PATH] [--selftest]

The C++ is this worktree's modules/mod-blackwing-lair/src/boss_nefarian.cpp. The rows file sql/d6/blackwing_lair_as_rows.sql is not in the
worktree: it is read with `git show <ref>:<path>` (default ref fork/1181dev). If the rows cannot be read, the check prints SKIP and exits 0.
Exit 1 with one line per mismatch, 0 with the match line.
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CPP_PATH = os.path.join(REPO, "modules", "mod-blackwing-lair", "src", "boss_nefarian.cpp")
ROWS_PATH = "sql/d6/blackwing_lair_as_rows.sql"
DEFAULT_ROWS_REF = "fork/1181dev"

# warrior, paladin, hunter, rogue, priest, shaman, mage, warlock, druid: the C++ table's order and the rows' steps 0..8
CLASSES = [
    ("warrior", "CLASS_WARRIOR", 1, "SAY_WARRIOR", "SPELL_WARRIOR"),
    ("paladin", "CLASS_PALADIN", 2, "SAY_PALADIN", "SPELL_PALADIN"),
    ("hunter", "CLASS_HUNTER", 4, "SAY_HUNTER", "SPELL_HUNTER"),
    ("rogue", "CLASS_ROGUE", 8, "SAY_ROGUE", "SPELL_ROGUE"),
    ("priest", "CLASS_PRIEST", 16, "SAY_PRIEST", "SPELL_PRIEST"),
    ("shaman", "CLASS_SHAMAN", 32, "SAY_SHAMAN", "SPELL_SHAMAN"),
    ("mage", "CLASS_MAGE", 64, "SAY_MAGE", "SPELL_MAGE"),
    ("warlock", "CLASS_WARLOCK", 128, "SAY_WARLOCK", "SPELL_WARLOCK"),
    ("druid", "CLASS_DRUID", 256, "SAY_DRUID", "SPELL_DRUID"),
]
CLASS_ORDER = [c[0] for c in CLASSES]
MASKS = [c[2] for c in CLASSES]
CALL_SCRIPT = 4690231
CLASS_SCRIPTS = {
    "warrior": 4690232, "paladin": 4690234, "hunter": 4690236, "rogue": 4690238, "priest": 4690240,
    "shaman": 4690242, "mage": 4690244, "warlock": 4690246, "druid": 4690248,
}
EVENT_ID = 1158320
EXPECTED_SCRIPT_IDS = set(CLASS_SCRIPTS.values()) | {CALL_SCRIPT}

SCRIPT_COLUMNS = ["id", "delay", "priority", "command", "datalong", "datalong2", "datalong3", "datalong4",
                  "target_param1", "target_param2", "target_type", "data_flags", "dataint", "dataint2", "dataint3",
                  "dataint4", "x", "y", "z", "o", "condition_id", "comments"]
EVENT_COLUMNS = ["id", "creature_id", "condition_id", "event_type", "event_inverse_phase_mask", "event_chance",
                 "event_flags", "event_param1", "event_param2", "event_param3", "event_param4", "action1_script",
                 "action2_script", "action3_script", "comment"]


# ---------------------------------------------------------------- C++ side
def parse_cpp(text):
    facts = {"errors": [], "order": [], "yells": {}, "spells": {}, "kinds": {}, "rogue_teleport": False,
             "rogue_offset": None, "warlock_summons": 0, "warlock_entry": None, "mage_push": False, "timer": None}
    consts = dict((m.group(1), int(m.group(2)))
                  for m in re.finditer(r"static\s+constexpr\s+uint32\s+(\w+)\s*=\s*(\d+)\s*;", text))
    for name, const, _mask, say, spell in CLASSES:
        facts["yells"][name] = consts.get(say)
        facts["spells"][name] = consts.get(spell)
        if consts.get(say) is None:
            facts["errors"].append("C++: %s is missing" % say)
        if consts.get(spell) is None:
            facts["errors"].append("C++: %s is missing" % spell)

    pairs = re.findall(r"v_PossibleCalls\.push_back\(\s*ClassCallInfo\(\s*(CLASS_\w+)\s*,\s*(SAY_\w+)\s*\)\s*\)", text)
    by_const = dict((c[1], c) for c in CLASSES)
    for cls_const, say_const in pairs:
        cls = by_const.get(cls_const)
        if cls is None:
            facts["errors"].append("C++: v_PossibleCalls has an unknown pair (%s, %s)" % (cls_const, say_const))
            continue
        facts["order"].append(cls[0])
        facts["yells"][cls[0]] = consts.get(say_const)
    if facts["order"] != CLASS_ORDER:
        facts["errors"].append("C++: v_PossibleCalls order is %s, not %s" % (", ".join(facts["order"]) or "empty", ", ".join(CLASS_ORDER)))

    start = text.find("bool HandleClassCall")
    end = text.find("void UpdateAI", start if start >= 0 else 0)
    body = text[start:end] if start >= 0 else ""
    if not body:
        facts["errors"].append("C++: HandleClassCall is missing")
    positions = [(m.start(), m.group(1)) for m in re.finditer(r"case\s+(CLASS_\w+)\s*:", body)]
    for i, (pos, cls_const) in enumerate(positions):
        cls = by_const.get(cls_const)
        if cls is None:
            continue
        block = body[pos:(positions[i + 1][0] if i + 1 < len(positions) else len(body))]
        name = cls[0]
        aura = re.search(r"AddAura\(\s*(SPELL_\w+)\s*\)", block)
        cast = re.search(r"CastSpell\(\s*p_Player\s*,\s*(SPELL_\w+)\s*,\s*true\s*\)", block)
        if aura:
            facts["kinds"][name] = "add_aura"
            facts["spells"][name] = consts.get(aura.group(1))
        elif cast:
            facts["kinds"][name] = "cast_self"
            facts["spells"][name] = consts.get(cast.group(1))
        else:
            facts["kinds"][name] = "none"
        if "TeleportTo" in block:
            facts["rogue_teleport"] = name == "rogue"
            if "5.0f" in block and "0.5f" in block:
                facts["rogue_offset"] = (5.0, 0.5)
        if name == "warlock":
            facts["warlock_summons"] = len(re.findall(r"SummonCreature\(\s*NPC_CORRUPTED_INFERNAL", block))
            facts["warlock_entry"] = consts.get("NPC_CORRUPTED_INFERNAL")
        if name == "mage":
            facts["mage_push"] = "MagePlayerGUID.push_back" in block

    if consts.get("NPC_CORRUPTED_INFERNAL") is None:
        facts["errors"].append("C++: NPC_CORRUPTED_INFERNAL is missing")
    m = re.search(r"ui_ClassCallTimer\s*=\s*urand\(\s*(\d+)\s*,\s*(\d+)\s*\)", text)
    if m:
        facts["timer"] = (int(m.group(1)), int(m.group(2)))
    else:
        facts["errors"].append("C++: ui_ClassCallTimer = urand(...) is missing")
    return facts


# ---------------------------------------------------------------- rows side
def strip_sql_comments(text):
    """Drop `--` and `/* */` comments outside quoted strings (a `--` inside a comment text is not a comment)."""
    out, i, n, quote = [], 0, len(text), None
    while i < n:
        ch = text[i]
        if quote:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                if i + 1 < n and text[i + 1] == quote:
                    out.append(text[i + 1])
                    i += 2
                    continue
                quote = None
        elif ch in "'\"":
            quote = ch
            out.append(ch)
        elif (ch == "-" and i + 1 < n and text[i + 1] == "-") or ch == "#":
            while i < n and text[i] != "\n":
                i += 1
            out.append("\n")
            continue
        elif ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            out.append(" ")
            continue
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def split_sql_statements(text):
    out, cur, quote, i = [], [], None, 0
    while i < len(text):
        ch = text[i]
        if quote:
            cur.append(ch)
            if ch == "\\" and i + 1 < len(text):
                cur.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                if i + 1 < len(text) and text[i + 1] == quote:
                    cur.append(text[i + 1])
                    i += 2
                    continue
                quote = None
        elif ch in "'\"":
            quote = ch
            cur.append(ch)
        elif ch == ";":
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    if "".join(cur).strip():
        out.append("".join(cur))
    return out


def split_fields(text):
    fields, cur, depth, quote, i = [], [], 0, None, 0
    while i < len(text):
        ch = text[i]
        if quote:
            cur.append(ch)
            if ch == "\\" and i + 1 < len(text):
                cur.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                if i + 1 < len(text) and text[i + 1] == quote:
                    cur.append(text[i + 1])
                    i += 2
                    continue
                quote = None
        elif ch in "'\"":
            quote = ch
            cur.append(ch)
        elif ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            fields.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    fields.append("".join(cur).strip())
    return fields


def parse_value(raw):
    v = raw.strip()
    if not v:
        return None
    if v[0] in "'\"":
        q = v[0]
        v = v[1:-1]
        v = v.replace(q + q, q).replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")
        return v
    if v.upper() == "NULL":
        return None
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        return v


def iter_tuples(text):
    """The top-level parenthesised groups of a VALUES list, quote- and nesting-aware."""
    i, n = 0, len(text)
    while i < n:
        while i < n and text[i] in " \t\r\n,":
            i += 1
        if i >= n or text[i] != "(":
            return
        depth, quote, start = 0, None, i
        while i < n:
            ch = text[i]
            if quote:
                if ch == "\\":
                    i += 2
                    continue
                if ch == quote:
                    if i + 1 < n and text[i + 1] == quote:
                        i += 2
                        continue
                    quote = None
            elif ch in "'\"":
                quote = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    yield text[start + 1:i]
                    i += 1
                    break
            i += 1


def all_tuples(text):
    """Every parenthesised group in the text, quote- and nesting-aware (used when the INSERT statements do not match)."""
    i, n = 0, len(text)
    while i < n:
        if text[i] != "(":
            i += 1
            continue
        depth, quote, start = 0, None, i
        while i < n:
            ch = text[i]
            if quote:
                if ch == "\\":
                    i += 2
                    continue
                if ch == quote:
                    if i + 1 < n and text[i + 1] == quote:
                        i += 2
                        continue
                    quote = None
            elif ch in "'\"":
                quote = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    yield text[start + 1:i]
                    i += 1
                    break
            i += 1


def as_int(value):
    if isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def statement_end(text, pos):
    quote, i, n = None, pos, len(text)
    while i < n:
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                if i + 1 < n and text[i + 1] == quote:
                    i += 2
                    continue
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch == ";":
            return i
        i += 1
    return n


def loose_table_rows(text, table, default_columns):
    """Rows of any INSERT/REPLACE into the table, whatever prefix, schema qualifier or spacing precedes it."""
    pattern = re.compile(r"(?:INSERT|REPLACE)\s+(?:(?:IGNORE|LOW_PRIORITY|DELAYED)\s+)*INTO\s+(?:`?\w+`?\.)?`?%s`?"
                         % re.escape(table), re.I)
    rows = []
    for m in pattern.finditer(text):
        seg = text[m.end():statement_end(text, m.end())]
        vm = re.search(r"\bVALUES\b", seg, re.I)
        if not vm:
            continue
        head = seg[:vm.start()].strip()
        hm = re.match(r"^\(([^)]*)\)", head, re.S)
        columns = [c.strip().strip("`\"") for c in split_fields(hm.group(1))] if hm else list(default_columns)
        for tup in iter_tuples(seg[vm.end():]):
            fields = [parse_value(f) for f in split_fields(tup)]
            if len(fields) == len(columns):
                rows.append(dict(zip(columns, fields)))
    return rows


def scan_known_rows(text):
    """Fallback: tuples whose first field is one of the known row ids, by the documented column order."""
    scripts, events = {}, {}
    for inner in all_tuples(text):
        values = [parse_value(f) for f in split_fields(inner)]
        rid = as_int(values[0]) if values else None
        if rid is None:
            continue
        if len(values) == len(SCRIPT_COLUMNS) and rid in EXPECTED_SCRIPT_IDS:
            scripts.setdefault(rid, []).append(dict(zip(SCRIPT_COLUMNS, values)))
        elif len(values) == len(EVENT_COLUMNS) and rid == EVENT_ID:
            events.setdefault(rid, []).append(dict(zip(EVENT_COLUMNS, values)))
    return scripts, events


def parse_inserts(text, table, default_columns):
    """Rows of every INSERT INTO `table` in the file, keyed by row id (a dict per row)."""
    rows = []
    for stmt in split_sql_statements(strip_sql_comments(text)):
        m = re.match(r"\s*(?:INSERT|REPLACE)\s+(?:IGNORE\s+)?INTO\s+`?%s`?\s*(?:\(([^)]*)\))?\s*VALUES\s*(.*)$"
                     % re.escape(table), stmt, re.S | re.I)
        if not m:
            continue
        if m.group(1):
            columns = [c.strip().strip("`") for c in split_fields(m.group(1))]
        else:
            columns = list(default_columns)
        for tup in iter_tuples(m.group(2).strip()):
            fields = [parse_value(f) for f in split_fields(tup)]
            if len(fields) != len(columns):
                raise ValueError("INSERT row with %d fields for %d columns" % (len(fields), len(columns)))
            rows.append(dict(zip(columns, fields)))
    return rows


def numbered(row, *names):
    for n in names:
        if n in row and row[n] is not None:
            return row[n]
    return 0


def scripts_by_id(rows):
    byid = {}
    for r in rows:
        byid.setdefault(int(r.get("id", 0)), []).append(r)
    for rid in byid:
        byid[rid].sort(key=lambda r: (numbered(r, "delay"), numbered(r, "priority")))
    return byid


def yell_text(row):
    """TALK's text id: a text id is large (the yells are 9848..9856), a chat type is small; take the large field."""
    datalong = numbered(row, "datalong")
    dataint = numbered(row, "dataint")
    if isinstance(dataint, (int, float)) and dataint > 1000:
        return dataint
    if isinstance(datalong, (int, float)) and datalong > 1000:
        return datalong
    return dataint or datalong


def pick_mask(row, expected):
    for col in ("datalong", "datalong2", "datalong3", "datalong4",
                "dataint", "dataint2", "dataint3", "dataint4", "target_param1", "target_param2", "x", "y", "z", "o"):
        v = row.get(col)
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v == expected:
            return v
    return numbered(row, "datalong")


def parse_rows(text):
    facts = {"errors": [], "order": [], "yells": {}, "spells": {}, "kinds": {}, "masks": [],
             "rogue_teleport": False, "rogue_offset": None, "warlock_summons": 0, "warlock_entry": None, "timer": None}
    clean = strip_sql_comments(text)
    parsed_scripts = parse_inserts(clean, "creature_ai_scripts", SCRIPT_COLUMNS)
    parsed_events = parse_inserts(clean, "creature_ai_events", EVENT_COLUMNS)
    scripts = scripts_by_id(parsed_scripts)
    events = scripts_by_id(parsed_events)

    # the statement shape varies (schema-qualified names, a prefix, one statement per chunk): read the table's INSERTs
    # tolerantly, then fall back to the tuples themselves by the known row ids and the documented column order.
    for rid, rows in scripts_by_id(loose_table_rows(clean, "creature_ai_scripts", SCRIPT_COLUMNS)).items():
        if rid not in scripts:
            scripts[rid] = sorted(rows, key=lambda r: (numbered(r, "delay"), numbered(r, "priority")))
    for rid, rows in scripts_by_id(loose_table_rows(clean, "creature_ai_events", EVENT_COLUMNS)).items():
        if rid not in events:
            events[rid] = sorted(rows, key=lambda r: (numbered(r, "delay"), numbered(r, "priority")))
    fallback_scripts, fallback_events = scan_known_rows(clean)
    for rid, rows in fallback_scripts.items():
        if rid not in scripts:
            scripts[rid] = sorted(rows, key=lambda r: (numbered(r, "delay"), numbered(r, "priority")))
    for rid, rows in fallback_events.items():
        if rid not in events:
            events[rid] = sorted(rows, key=lambda r: (numbered(r, "delay"), numbered(r, "priority")))

    steps = scripts.get(CALL_SCRIPT, [])
    if len(steps) < 18:
        facts["errors"].append("rows: script %d has %d steps, expected 18 (9 yell + 9 masks); parsed %d script rows in %d ids"
                               % (CALL_SCRIPT, len(steps), len(parsed_scripts), len(scripts)))
    for i, cls in enumerate(CLASS_ORDER):
        if i < len(steps):
            facts["yells"][cls] = yell_text(steps[i])
            if numbered(steps[i], "command") != 0:
                facts["errors"].append("rows: script %d step %d (%s yell) is command %s, not TALK 0"
                                       % (CALL_SCRIPT, i, cls, numbered(steps[i], "command")))
        else:
            facts["yells"][cls] = None
        if 9 + i < len(steps):
            facts["masks"].append(pick_mask(steps[9 + i], MASKS[i]))
        else:
            facts["masks"].append(None)

    for cls in CLASS_ORDER:
        rows = scripts.get(CLASS_SCRIPTS[cls], [])
        if not rows:
            facts["errors"].append("rows: class script %d (%s) is missing" % (CLASS_SCRIPTS[cls], cls))
        effect = next((r for r in rows if numbered(r, "command") in (74, 15)), None)
        if effect is None:
            facts["kinds"][cls] = "none"
            facts["spells"][cls] = None
        else:
            command = numbered(effect, "command")
            facts["kinds"][cls] = "add_aura" if command == 74 else "cast_self"
            facts["spells"][cls] = numbered(effect, "datalong")
        if cls == "rogue":
            teleport = next((r for r in rows if numbered(r, "command") == 6), None)
            facts["rogue_teleport"] = teleport is not None
            if teleport is not None:
                x, y, z = (numbered(teleport, c) for c in ("x", "y", "z"))
                horiz = 5.0 if (abs(x) == 5.0 or abs(y) == 5.0) else (x if x else y)
                facts["rogue_offset"] = (horiz, z)
        if cls == "warlock":
            summons = [r for r in rows if numbered(r, "command") == 10]
            entry = numbered(summons[0], "datalong") if summons else None
            facts["warlock_summons"] = len([r for r in summons if numbered(r, "datalong") == entry])
            facts["warlock_entry"] = entry

    ev = events.get(EVENT_ID)
    if not ev:
        facts["errors"].append("rows: event %d is missing from creature_ai_events" % EVENT_ID)
    else:
        # the event is one-shot in the d6 line (SHEET: the 25-35 s re-arm is script 4690231 step 18): the window can be the
        # initial pair (param1/2) or the repeat pair (param3/4); take the larger nonzero pair (an opening 0/1 ms is not it).
        pairs = [(numbered(ev[0], "event_param1"), numbered(ev[0], "event_param2")),
                 (numbered(ev[0], "event_param3"), numbered(ev[0], "event_param4"))]
        nonzero = [p for p in pairs if p[0] and p[1]]
        facts["timer"] = max(nonzero, key=lambda p: p[0] + p[1]) if nonzero else pairs[0]
    return facts


# ---------------------------------------------------------------- comparison
def compare(cpp, rows):
    out = list(cpp["errors"]) + list(rows["errors"])
    if cpp["order"] != CLASS_ORDER:
        out.append("order: C++ v_PossibleCalls is %s, not %s" % (", ".join(cpp["order"]), ", ".join(CLASS_ORDER)))
    for cls in CLASS_ORDER:
        if rows["yells"].get(cls) != cpp["yells"].get(cls):
            out.append("%s yell: C++ %s vs rows %s" % (cls, cpp["yells"].get(cls), rows["yells"].get(cls)))
        if rows["spells"].get(cls) != cpp["spells"].get(cls):
            out.append("%s spell: C++ %s vs rows %s" % (cls, cpp["spells"].get(cls), rows["spells"].get(cls)))
        if rows["kinds"].get(cls) != cpp["kinds"].get(cls):
            out.append("%s effect: C++ %s vs rows %s" % (cls, cpp["kinds"].get(cls), rows["kinds"].get(cls)))
    if rows["masks"] != MASKS:
        out.append("class masks: rows %s vs %s" % (rows["masks"], MASKS))
    if not cpp["rogue_teleport"]:
        out.append("rogue teleport: C++ HandleClassCall has no TeleportTo")
    if cpp["rogue_offset"] != (5.0, 0.5):
        out.append("rogue teleport: C++ offsets %s, not 5.0/0.5" % (cpp["rogue_offset"],))
    if not rows["rogue_teleport"]:
        out.append("rogue teleport: rows have no command 6 (teleport)")
    elif rows["rogue_offset"] != cpp["rogue_offset"]:
        out.append("rogue teleport: C++ offsets %s vs rows %s" % (cpp["rogue_offset"], rows["rogue_offset"]))
    if cpp["warlock_summons"] != 2:
        out.append("warlock summons: C++ has %d, not 2" % cpp["warlock_summons"])
    if rows["warlock_summons"] != cpp["warlock_summons"]:
        out.append("warlock summons: C++ %d vs rows %d" % (cpp["warlock_summons"], rows["warlock_summons"]))
    if rows["warlock_entry"] != cpp["warlock_entry"]:
        out.append("warlock summon entry: C++ %s vs rows %s" % (cpp["warlock_entry"], rows["warlock_entry"]))
    if not cpp["mage_push"]:
        out.append("mage: C++ HandleClassCall has no MagePlayerGUID.push_back")
    if rows["timer"] != cpp["timer"]:
        out.append("class-call timer: C++ %s vs rows event %d %s" % (cpp["timer"], EVENT_ID, rows["timer"]))
    return out


def read_rows(args):
    if args.rows_file:
        try:
            with open(args.rows_file, encoding="utf-8", errors="replace", newline="") as f:
                text = f.read()
            return text if text.strip() else None
        except OSError:
            return None
    try:
        r = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (args.rows_ref, ROWS_PATH)],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        return None
    if r.returncode != 0 or not r.stdout.strip():
        return None
    return r.stdout.decode("utf-8", "replace")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Nefarian class-call table: C++ vs rows")
    ap.add_argument("--rows-ref", default=DEFAULT_ROWS_REF, help="git ref holding %s (default %s)" % (ROWS_PATH, DEFAULT_ROWS_REF))
    ap.add_argument("--rows-file", help="read the rows from this file instead of git")
    ap.add_argument("--selftest", action="store_true", help="mutate one spell id in memory and require a mismatch")
    args = ap.parse_args(argv)

    try:
        cpp_text = open(CPP_PATH, encoding="utf-8", errors="replace", newline="").read()
    except OSError as exc:
        print("classcall table: C++ not readable (%s)" % exc)
        return 2
    cpp = parse_cpp(cpp_text)

    rows_text = read_rows(args)
    if args.selftest:
        if rows_text is not None:
            try:
                rows = parse_rows(rows_text)
            except ValueError as exc:
                print("rows: cannot parse (%s)" % exc)
                return 1
        else:
            rows = {k: (v.copy() if isinstance(v, dict) else list(v) if isinstance(v, list) else v) for k, v in cpp.items()}
            rows["errors"] = []
        cpp["spells"]["mage"] = (cpp["spells"]["mage"] or 0) + 1
        lines = compare(cpp, rows)
        hit = [ln for ln in lines if ln.startswith("mage spell:")]
        if hit:
            print("selftest: ok (%s)" % hit[0])
            return 0
        print("selftest: FAILED (the mutated mage spell id was not reported)")
        for ln in lines:
            print(ln)
        return 1

    if rows_text is None:
        print("classcall table: SKIP (rows not readable)")
        return 0
    try:
        rows = parse_rows(rows_text)
    except ValueError as exc:
        print("rows: cannot parse (%s)" % exc)
        return 1
    lines = compare(cpp, rows)
    if lines:
        for ln in lines:
            print(ln)
        return 1
    print("classcall table: 9 classes match (C++ == rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
