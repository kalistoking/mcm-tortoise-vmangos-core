#!/usr/bin/env python
"""The Stratholme test cards (SH1 box 2): the generator of test-cases/Stratholme/*/<card>/card.toml.

Spec: test-cases/Stratholme/SHEET.md (the row ids of section 1 are cited in the quotes; section 5.1 is the card spec; section 7 are
the guesses a first run settles; the lab’s section 6 answers are in the headers). One card per planned unit, the same file on a C++ world
(mod-stratholme loaded: i1, i2, w2) and on a rows world (the module not loaded, `sql/d6/stratholme_as_rows.sql` applied: i3, w1).
`python test-cases/Stratholme/st_cards.py` writes the 18 cards and keeps MAP.tsv and INDEX.md (outside this folder) in step; `--check`
writes nothing and exits 1 when a file differs. All 25 old cards and the full-length st-baron-clock are retired here (`RETIRED`: the
folder, the MAP.tsv row and the INDEX.md row go; trt `Claude outputs/st-flat-retire-20261108.md`).
"""
import heapq
import math
import os
import re
import shutil
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Stratholme"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Stratholme"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Stratholme/st_cards.py"
NEEDS_MAP = 329
NEEDS_MODULE = "mod-stratholme"
# (2026-11-08): the shared Setup helpers (the clear first, then one hop to the subject with the same-level
# premise) live in test-cases/_common/setup_clear.py; the path is the file's own, so the generator runs from any folder.
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "_common"))
import setup_clear as SC  # noqa: E402
import floor as FL  # noqa: E402

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
ATT_ANY = "attack start by %d on "  # a boss may already fight someone else when One pulls: any victim
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"

# ---------------------------------------------------------------- TOML writing

def jstr(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif o < 0x20 or o == 0x7F:
            out.append("\\u%04x" % o)
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def tv(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return ("%g" % v) if v != int(v) else str(int(v))
    if isinstance(v, str):
        return jstr(v)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(tv(x) for x in v) + "]"
    if isinstance(v, dict):
        if not v:
            return "{}"
        return "{ " + ", ".join("%s = %s" % (k, tv(x)) for k, x in v.items()) + " }"
    raise TypeError(repr(v))


CHECK_ORDER = ["expect", "forbid", "any", "without", "eyes", "forbid_err", "log", "anchor_on", "anchor_log", "after",
               "anchor_plus", "within", "before", "min", "max", "premise", "literal", "per_unit", "per_caster", "when", "when_log", "latest", "quote"]


def ordered(d):
    keys = [k for k in CHECK_ORDER if k in d] + [k for k in d if k not in CHECK_ORDER]
    return {k: d[k] for k in keys}


def A(d, c=None):
    return (d, c)


def say(t, c=None):
    return A({"say": t}, c)


def w(n, c=None):
    return A({"wait": n}, c)


def lua(code, c=None):
    return A({"lua": code}, c)


def mark(n, c=None):
    return A({"mark": n}, c)


def wait_for(log, text, within, after=None, c=None):
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    return A({"wait_for": d}, c)


def until(code, every=1, mx=10, mk=None, sayc=None, c=None, face=False):
    d = {"until": code}
    if sayc:
        d["say"] = sayc
    d["every"] = every
    d["max"] = mx
    if mk:
        d["mark"] = mk
    if face:
        d["face"] = True
    return A(d, c)


def click(guid, c=None):
    """A click on a creature by its database guid (a stop of the run if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def click_object(guid, c=None):
    """A right-click on a gameobject by its database guid: `{ click = { object = N } }` (a bare number is a creature's guid,
    trt card.rs ClickTarget). The client's own route: a locked object is opened by the lock's spell, an unlocked one used."""
    return A({"click": {"object": guid}}, c)


def walk_to(x, y, c=None):
    return A({"walk_to": [x, y]}, c)


def esc(name):
    """A unit name inside a Lua '...' literal. Round 1 (SHEET 9.4): trt's slot renamer (`slot.rs` `map_text`) turns every whole-word
    One / Two / Three of a card string into the slot's name, so "Elder 'One Eye'" became "Elder 'Onem Eye'" and no pick matched. A base
    name inside a unit name is split into two literals ('...On' .. 'e...'), which the renamer passes and Lua joins."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=1, mx=8, also=None):
    """Select a unit as a player: re-pick until it is the target. `also`: a second name the pick accepts (the unit's other entry, see NAGA2);
    the search is by `name` only."""
    n = esc(name)
    if also:
        return until("local u = UnitName('target') if u ~= '%s' and u ~= '%s' then TargetByName('%s', true) return false end return true"
                     % (n, esc(also), n), every=every, mx=mx)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def pick_alive(name, every=1, mx=8, also=None):
    """Select a living unit of that name: a corpse of the same name is passed over. TargetByName takes the nearest unit of the
    name, a corpse too (SFK round 1: the second voidwalker pick kept the first one's corpse), so a dead pick goes on by
    the player's tab (TargetNearestEnemy skips corpses) and a living pick of another name tabs on; trtPA (the last tick's time)
    tells a new pick, which starts by the name again. `also`: a second name the pick accepts (the unit's other entry, see NAGA2); the
    search is by `name` only."""
    n = esc(name)
    head, isn = "local n = '%s' " % n, "UnitName('target') == n"
    if also:
        head += "local n2 = '%s' " % esc(also)
        isn = "(UnitName('target') == n or UnitName('target') == n2)"
    return until(head +
                 "if %s and not UnitIsDead('target') then trtPA = nil return true end " % isn +
                 "if trtPA and GetTime() - trtPA < 3 and UnitExists('target') and not UnitIsDead('target') then "
                 "trtPA = GetTime() TargetNearestEnemy() return false end "
                 "trtPA = GetTime() TargetByName(n, true) if UnitIsDead('target') then TargetNearestEnemy() end "
                 "if %s and not UnitIsDead('target') then trtPA = nil return true end return false" % isn,
                 every=every, mx=mx)


def clear_target():
    return lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, without=None, premise=False, literal=False, when=None, when_log=None, per_caster=False, per_unit=False):
    if mn == 0 and mx == 0:
        return F(text, log, after=after, within=within, quote=quote, anchor=anchor, anchor_log=anchor_log, plus=plus, without=without,
                 before=before, premise=premise, literal=literal, any_=any_)
    if mn == 0 and mx is None:
        mx = 999
    d = {"expect": text}
    if any_:
        d["any"] = any_
    if without:
        d["without"] = without
    d["log"] = log
    if anchor:
        d["anchor_on"] = anchor
        d["anchor_log"] = anchor_log
    if after:
        d["after"] = after
    if plus is not None:
        d["anchor_plus"] = plus
    if within is not None:
        d["within"] = within
    if before:
        d["before"] = before
    if mn is not None:
        d["min"] = mn
    if mx is not None:
        d["max"] = mx
    if premise:
        d["premise"] = True
    if literal:
        d["literal"] = True
    if per_caster:
        d["per_caster"] = True
    if per_unit:
        d["per_unit"] = True
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, without=None,
      before=None, premise=False, literal=False, any_=None, latest=None, when=None, when_log=None):
    d = {"forbid": text}
    if latest:
        d["latest"] = latest
    if any_:
        d["any"] = any_
    if without:
        d["without"] = without
    d["log"] = log
    if anchor:
        d["anchor_on"] = anchor
        d["anchor_log"] = anchor_log
    if after:
        d["after"] = after
    if plus is not None:
        d["anchor_plus"] = plus
    if within is not None:
        d["within"] = within
    if before:
        d["before"] = before
    if premise:
        d["premise"] = True
    if literal:
        d["literal"] = True
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    d["quote"] = qt("P" if premise else "F", quote)
    return d


def FERR(after, quote="a console error while the card plays"):
    return {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}


class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control


class Card:
    def __init__(self, cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, role="dps",
                 trash="clear", lab=False, scaled=None, setup_reason=None, exclusive_world=False, knobs=(), reload=False):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.setup_reason = setup_reason  # trt lint setup-size / setup-share: why the Setup may be long
        # DECISIONS A53: a scaled (accelerated) card is a development card, `lab = true`; a release twin is `lab = false` with no [[scaled]]
        self.lab = lab
        self.exclusive_world = exclusive_world
        self.knobs = list(knobs)
        self.reload = reload
        self.scaled = scaled or []  # the [[scaled]] tables (trt card.rs "Scaled constants", A39): dicts in key order
        self.est, self.world = est, world  # world: "both" | "reload" | "held"
        self.header = header or []
        self.timeout = timeout or timeout_of(est)
        self.runs = runs or ("i2 (or i1 / w2)", "i3 (or w1)")  # the C++ run, the rows run (SHEET 5)
        self.role = role
        self.companion = companion or []  # the bots of the party: ["Two"] makes party One + Two, grouped
        self.trash = trash  # SHEET 9.7: "clear" (the Setup kills the wing's trash near the fight) or "keep"
        self.trash_why = trash_why or ("the card plays at one spot (a boss's spawn, reached by a hop) and nothing is cleared (the party is "
                                       "god): a trash unit that joins the fight is a fight with a god, and no window reads an entry "
                                       "but the card's own")


def timeout_of(seconds):
    return int(math.ceil((seconds * 1.3 + 150) / 10.0)) * 10


def duration_of(seconds):
    return "s" if seconds < 120 else "m" if seconds < 600 else "l" if seconds < 1800 else "x"


def wrap_comment(prefix, text, width=118):
    out, line = [], prefix
    for word in text.split():
        if len(line) + 1 + len(word) > width and line.strip() != prefix.strip():
            out.append(line)
            line = prefix + word
        else:
            line = line + (" " if line != prefix else "") + word
    out.append(line)
    return out


GM_OFF = [say(".gm off"), w(1), say(".gm visible on"), w(1)]


# the dated rows updates each card reads past the line (the walk timer 20261117100000: RA2 and the aggros; the possession retried per update: AN4)
ROWS_UPDATES = {cid: ["rows:20261117100000"] for cid in ("st-ramstein", "st-ramstein-walk", "st-anastari", "st-baron-run")}
ROWS_UPDATES["st-ramstein-walk"] = ROWS_UPDATES["st-ramstein-walk"] + ["rows:20261118060200"]  # the walk's uniform pick


def with_teardown(text):
    """A card that sets the lab timer factor clears it at every run end, a timeout abort included."""
    if "timescale set" not in text or "teardown_say" in text:
        return text
    return re.sub(r"^(timeout = [0-9]+)$", lambda m: m.group(1) + chr(10) + 'teardown_say = [".debug timescale clear"]', text, count=1, flags=re.M)


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Stratholme/st_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Stratholme/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", "The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run "
                                 "is a rows defect (SHEET.md 8.2), a red C++ run is a module defect (the SH2 list). A premise that fails is "
                                 "`nelze posoudit`, not red. " + ROWS_PENDING):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    if c.companion:
        L.append("companion = [%s]   # the bots of the party; trt's \"Parta\" step brings them in and groups them"
                 % ", ".join("{ name = %s, role = %s }" % (jstr(n), jstr(c.role)) for n in c.companion))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = %s' % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    if c.setup_reason:
        L.append('setup_reason = %s' % jstr(c.setup_reason))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "st"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Stratholme"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-stratholme/",')
    L.append("]")
    L.append('dungeon = "Stratholme"')
    L.append("depends = [")
    for d in ["core:modules/mod-stratholme/", "rows:Stratholme"] + ROWS_UPDATES.get(c.cid, []) + ["trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = %s" % ("true" if c.lab else "false"))
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(["One"] + list(c.companion)))
    L.append("group = %s" % ("true" if c.companion else "false"))
    L.append("")
    L.append("[needs]")
    L.append("map = %d" % NEEDS_MAP)
    L.append("instanced = true")
    L.append("module = %s" % jstr(NEEDS_MODULE))
    L.append("exclusive_world = %s" % tv(c.exclusive_world))
    L.append("knobs = %s" % tv(c.knobs))
    L.append("needs_two_bot = %s" % ("true" if "Two" in c.companion else "false"))
    L.append("reload = %s" % tv(c.reload))
    L.append("")
    for sc in c.scaled:
        L.append("[[scaled]]")
        for k, v in sc.items():
            if k.startswith("#"):
                for ln in wrap_comment("# ", v):
                    L.append(ln)
            else:
                L.append("%s = %s" % (k, tv(v)))
        L.append("")
    for st in c.steps:
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in st.actions:
            if "shot" in d and "+" not in d["shot"]:  # a shot is read through the mark of the same name (`eyes` names a mark)
                line = "  %s, %s," % (tv({"mark": d["shot"]}), tv(d))
            else:
                line = "  %s," % tv(d)
            if cm:
                line += "   # " + cm
            L.append(line)
        L.append("]")
        if st.checks:
            L.append("checks = [")
            for d in st.checks:
                L.append("  %s," % tv(ordered(d)))
            L.append("]")
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


CRLF = chr(13) + chr(10)


def put(path, text):
    """A card keeps the line ends it is stored with (`git ls-files --eol`: 15 Stratholme cards are LF, st-baron-clock-scaled, st-maleki
    and st-citizens CRLF; writing all of them CRLF made `--check` fail on a clean checkout); a new card is LF like this script and SHEET.md."""
    old = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            old = f.read()
    if old is not None and CRLF in old:
        text = text.replace(chr(10), CRLF)
    if old == text:
        return
    DIRTY.append(path)
    if CHECK_ONLY:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def write_card(c):
    put(os.path.join(HERE, c.group, c.cid, "card.toml"), with_teardown(render(c)))


def update_map(cards):
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = [x for x in raw.split(nl) if x != ""]
    head, rows = lines[0], [x.split("\t") for x in lines[1:]]
    mine = {c.cid for c in cards}
    gone = {cid for _g, cid in RETIRED}
    kept = [r for r in rows if r[0] not in mine and r[0] not in gone]
    # only my rows are placed: each goes after the last row whose (dungeon, group, id) is not greater; no other row moves
    for c in sorted(cards, key=lambda c: (DUNGEON, c.group, c.cid)):
        key = (DUNGEON, c.group, c.cid)
        at = 0
        for i, r in enumerate(kept):
            if (r[1], r[2], r[0]) <= key:
                at = i + 1
        kept.insert(at, [c.cid, DUNGEON, c.group])
    text = nl.join([head] + ["\t".join(r) for r in kept]) + nl
    if text != raw:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)


MELEE_ON = A({"melee": True}, "the player holds melee on him")
MELEE_OFF = A({"melee": False}, "the hold ends")
# a player who stands and watches an event looks at it. The runner's `face` turns One to the selected unit; a wait_for
# cannot face, so the faces sit before and between the long waits.
FACE = A({"face": "target"}, "the player turns to the unit he has selected, so the run shows the event")
# r201 (bs-halycon, bs-wyrmthalak, bs-zigris on C++, i2-20261107-110625): `melee = false` stops only an auto-attack the client already sees,
# and the client sees it on the server's attack start, about 0.1 s after AttackTarget(). A hold that ended in that gap found nothing to
# stop and One swung on ("swing refused: range / facing" after a knock). The settle waits for the client's swing (trtSwing,
# PLAYER_ENTER_COMBAT) or 2 s past the last AttackTarget() (trtSWT, set by trtswing) before the hold ends (SO round 3's fix).
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")
CS_ARM = lua("trtCS = nil trtPM = GetTime() return 'cs armed'", "the combat start is armed: PLAYER_REGEN_DISABLED from now on sets trtCS; trtPM is the step's `p` time")
# r237 (i2 anastari): a walker (53799) fought One between `p` and the boss's aggro and its trtCS (01:53:17.9) was taken for the boss's:
# trtA lagged 56.4 s and every `GetTime() - trtA >= N` wait was already true. trtCS counts only if it came after the step's `p` (trtPM)
# and within CS_LAG_MAX s of the stamp (a walk-in aggro comes inside the pull's own waits; the reach may take 40 s, so a boss aggro at the reach's start that is older than the cap is dropped too, and trtA is then late: `cs=stale` says so); else trtA is now (the
# boss's attack line is what the wait_for returned on). A trtCS older than CS_LAG_MAX is a trash fight, not the boss's pull.
# REVIEW-sh-r237: CS_ARM clears trtCS at `p`, so `trtCS >= trtPM` always holds; the cap is what drops a trash fight's stamp. The log
# says which: cs=used (trtA is One's combat start), cs=stale (a combat start older than the cap, trtA is now), cs=none.
CS_LAG_MAX = 30
CS_STAMP = lua("trtA = (trtCS and trtPM and trtCS >= trtPM and GetTime() - trtCS <= %d) and trtCS or GetTime() "
               "return 'stamp trtA lag=' .. math.floor((GetTime() - trtA) * 10) / 10 .. ' cs=' .. ((trtCS and trtA == trtCS) and 'used' or (trtCS and 'stale' or 'none'))" % CS_LAG_MAX,
               "the card's clock trtA: One's combat start (trtCS) where it came after `p` (and not older than %d s), else now; the lag is logged "
               "(r201 bs-halycon: the walk-in aggro at `.gm off` came 3 s before the old stamp; r237 anastari: a walker's fight 56 s before it was taken for the boss's)" % CS_LAG_MAX)


def use_object(guid, c=None):
    """The GM verb for a use of a gameobject (CMSG_GAMEOBJ_USE straight from the hand): `{ use = { object = N } }`."""
    return A({"use": {"object": guid}}, c)

def guard_reads(st):
    """Every `.gobject info` read of a step (a mark, then the say) gets its reply premise (door_reply) unless the step has it: a read
    from where One stands answers only while the object's grid is loaded (`Chat.cpp:3056-3064` looks it up in One's map), so a read
    with no reply is "cannot judge", never a red or a green (SHEET 9, F4)."""
    have = set(c.get("after") for c in st.checks if c.get("premise") and c.get("expect") == "GO State: ")
    for i in range(1, len(st.actions)):
        d, prev = st.actions[i][0], st.actions[i - 1][0]
        if str(d.get("say", "")).startswith(".gobject info ") and "mark" in prev and prev["mark"] not in have:
            have.add(prev["mark"])
            st.checks.append(door_reply(prev["mark"]))


def _marks_of(st):
    return [d["mark"] for d, _c in st.actions if isinstance(d, dict) and "mark" in d]


def uniq_marks(setup, steps):
    """A mark is set once in a card: a manual mark that another step (or the Setup) also sets, or that is a step's own sN, is renamed
    inside its step (a window never leaves the step that sets its `after` mark, so the references are in the same step)."""
    count = {}
    for st in [setup] + list(steps):
        for m in set(_marks_of(st)):
            count[m] = count.get(m, 0) + 1
    auto = set("s%d" % i for i in range(1, len(steps) + 1))
    for i, st in enumerate(steps, 1):
        ren = {m: "%s_%d" % (m, i) for m in set(_marks_of(st)) if count[m] > 1 or m in auto}
        if not ren:
            continue
        for d, _c in st.actions:
            if isinstance(d, dict):
                if d.get("mark") in ren:
                    d["mark"] = ren[d["mark"]]
                wf = d.get("wait_for")
                if isinstance(wf, dict) and wf.get("after") in ren:
                    wf["after"] = ren[wf["after"]]
        for c in st.checks:
            for k in ("after", "before"):
                if c.get(k) in ren:
                    c[k] = ren[c[k]]


def _set_marks(st):
    """The marks a step sets, with the index of the action that sets them (a `mark`, or an `until` with its own `mark`)."""
    out = {}
    for i, (d, _c) in enumerate(st.actions):
        if isinstance(d, dict) and "mark" in d:
            out.setdefault(d["mark"], i)
    return out


TAKES_TIME = ("wait", "wait_for", "walk_to", "step_back")


def give_length(st):
    """r219 (maleki m4..m4e, citizens s2x..s2y, baron-run q1..q1e): a Lua read between two marks with nothing that takes time between
    them sets both marks in the same millisecond and its own line a millisecond after the end mark; the judge reads that window as
    having no length (`judge.rs:2041` `empty: to <= from`). Such a window gets a 0.5 s wait just before its end mark."""
    for c in st.checks:
        a, b = c.get("after"), c.get("before")
        at = _set_marks(st)
        if not a or not b or a not in at or b not in at or at[b] <= at[a]:
            continue
        if c.get("log") == "lua" and at[b] > 0 and isinstance(st.actions[at[b] - 1][0], dict) and "lua" in st.actions[at[b] - 1][0]:
            # r226 (willey WI8 m1x): a Lua read right before the end mark logs its line a millisecond after the mark, outside the window
            st.actions.insert(at[b], w(0.5, "the read's line lands before the end mark %s" % b))
            continue
        mid = [d for d, _c in st.actions[at[a] + 1:at[b]] if isinstance(d, dict)]
        if any(k in d and (k != "wait" or d[k] >= 0.5) for d in mid for k in TAKES_TIME):
            continue
        st.actions.insert(at[b], w(0.5, "the window %s..%s gets a length: its read lands before the end mark" % (a, b)))


def pick_settle(st):
    """r226 (citizens CZ4, i2): DoEmote ran in the frame of TargetByName and the emote went to the old target (One himself: "You burst into
    dance."). A pick (an `until` that calls TargetByName) followed, past marks only, by an emote, an item use or a `use` gets a 0.5 s wait
    straight after the pick, unless a wait of 0.5 s or more is already there. REVIEW-sh-r242 F1: the worn Blaster's `UseInventoryItem(` is an item use
    too (r242 dropped the Soul step's settle wait when the use left `UseContainerItem`)."""
    acts, i = st.actions, 0
    while i < len(acts):
        d = acts[i][0]
        if isinstance(d, dict) and "until" in d and "TargetByName" in d["until"] and "say" not in d:
            j = i + 1
            while j < len(acts) and isinstance(acts[j][0], dict) and "mark" in acts[j][0]:
                j += 1
            if j < len(acts) and isinstance(acts[j][0], dict):
                nx = acts[j][0]
                acts_on_target = "use" in nx or ("lua" in nx and any(k in nx["lua"] for k in ("DoEmote(", "UseContainerItem(", "UseInventoryItem(", "UseAction(")))
                if acts_on_target and not (j == i + 1 and "wait" in nx and nx["wait"] >= 0.5):
                    acts.insert(i + 1, w(0.5, "the target is settled before the emote / use (the pick is a frame late)"))
        i += 1


def own_marks(cid, out):
    """r219 (barthilas BA2 / BA3 after `p` of the Wake step): the judge clips a window to the end of the step that sets its `after` mark
    (`judge.rs:1891-1905` owner_span, `judge.rs:2020-2034`), so a check whose `after` mark another step sets reads the wrong span. Every
    check's `after` (and `before`) mark is set in the check's own step: a generator error otherwise."""
    bad = []
    for st in out:
        marks = set(_set_marks(st))
        for c in st.checks:
            for k in ("after", "before"):
                m = c.get(k)
                if m and m not in marks:
                    bad.append("%s / %s: %s=%s is not set in this step" % (cid, st.name, k, m))
    if bad:
        raise SystemExit("own_marks:\n  " + "\n  ".join(bad))


def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause. Every door read is
    guarded by its reply premise (guard_reads); every window has a length (give_length)."""
    guard_reads(setup)
    uniq_marks(setup, steps)
    pick_settle(setup)
    give_length(setup)
    out = [setup]
    for i, st in enumerate(steps, 1):
        guard_reads(st)
        pick_settle(st)
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        give_length(st)
        out.append(st)
    return out


CARDS = []


def add(cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, role="dps", trash="clear", setup_reason=None,
        lab=False, scaled=None, exclusive_world=False, knobs=(), reload=False):
    own_marks(cid, steps)
    if scaled and not lab:
        raise SystemExit("%s: a [[scaled]] card is a development card (DECISIONS A53): lab = True" % cid)
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, trash_why, runs, companion, role, trash, lab, scaled, setup_reason,
                      exclusive_world, knobs, reload))


def gm_on():
    return [say(".gm on"), w(1)]


def player():
    """GM off: One is a player again (GM visible on, so a unit sees One as it sees any player)."""
    return list(GM_OFF)


# Opus review 9.3 F1 (Hateforge round 1, SHEET 9.5 on fork 5d091209f): `StopAttack()` is a nil global in benilla (the Lua call fails and
# stops nothing), and `{ melee = true }` holds facing and range but starts no swing; the hold's end (`melee = false`) is the stop.


def att(entry):
    return ATT_ANY % entry


def T(att_line, text, p0, span, quote, since="p", mn=1, **kw):
    """A timed line: the window starts p0 s after the first `attack start` (the wire line `att_line`) and lasts `span` s."""
    return E(text, after=since, anchor=att_line, plus=p0, within=span, mn=mn, quote=quote, **kw)


def timeline(*pts):
    """Marks at seconds after the last mark set: pts = ("name", seconds) in ascending order; the waits between them are made here."""
    acts, t = [], 0
    for m, s in pts:
        if s > t:
            acts.append(w(s - t))
            t = s
        acts.append(mark(m))
    return acts


def stamp(var):
    return lua("%s = GetTime() return 'stamp %s'" % (var, var), "the card's clock: %s is now" % var)


def hold_until(var, secs, every=0.5):
    """Hold the step until `secs` seconds after the stamp `var` (a wait_for cannot place a window; the clock can)."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + 45) / every))


def at(var, secs, mk, every=0.5):
    """The card's clock: hold until `secs` seconds after the stamp `var`, then set the mark (a wait_for cannot place a window)."""
    return [hold_until(var, secs, every), mark(mk)]


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


def pull_loops():
    """The walk-in pull first (a silent grace loop, 0.5 s ticks, up to 10 s), then the GM-hit fallback (1 s ticks, up to 4; the
    `until` checks before it says)."""
    return [until(IN_COMBAT, every=0.5, mx=20),
            until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB)]


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there (its reply lands in chat), so the silence is read."""
    return [mark(mk), say(".gps", GPS), wait_for("chat", "X: ", 20, after=mk), w(0.5)]


def back_off(name, steps=4, c="a player's step back from the unit (a hop puts One on its spot; a pull from inside the model leaves the core's back-out angle undefined)"):
    return [pick(name, every=0.5, mx=16), A({"step_back": steps}, c), w(1)]


def hop(guid, why, mk=None):
    acts = [say(".go creature %d" % guid, FALL_HOP % why)]
    if mk:
        acts.append(mark(mk))
    return acts + [w(5)]


def kill_named(name, entry=None, hold=1, also=None, plain=False, die=False, both=False, once=False, tabs=9, face=True):
    """A GM kill of a living `name` only: the pick tries the name, then tabs at most 8 times, and gives up with no hit when none
    lives; the hit's `until` asks first and says only while the target is a living `name` (never the next mob by tab). `also`: a second
    name the gate accepts (the unit's other entry, see NAGA2). The pick counts in trtKC, its own: trtKN is the trash clear's table of
    names (`trash_kill`), and `trtKN + 1` on it was a Lua error on every tick, so a kill whose unit was not selected already never picked
    it (sm-cathedral round 6, SHEET 9.10: Whitemane lived through the Wipe and the Both).
    `both` (with `also`): the pick tries the second name by name too before it tabs (r2, bs-urok i2-20261107-123828: after death 4 only Urok Ogre
    Magi lived, holding at their circles 16-44 yd away, and a tab from One's spot never reached them, so no `.die` was said; `.die` is a GM
    command and needs no reach). A name pick may be a corpse (TargetByName passes no dead unit over): the tab, alive only and 41 yd, is
    what finds the living ogre, so the card stands One where every ogre is in tab range and no other living enemy is (bs-urok).
    `once` (a `.die` kill): one `.die` per call (the hit's `until` at mx 1). r3 (bs-urok i2-20261107-134258): the client target moved to a living ogre by itself
    right after the first death, so the next tick saw a living target and said `.die` again: 8 deaths in 6 k-steps (k1 and k5 took two). `.die` never
    misses a selected living unit, so one is enough; the next ogre is the next k-step's.
    `face` (the hit's `until`): One turns to the target on every tick; off for a `.die` that needs no facing (the turn on every
    tick of a GM kill was the camera jitter)."""
    n = esc(name)
    live = "UnitName('target') == '%s' and not UnitIsDead('target')" % n
    if also:
        live = "(UnitName('target') == '%s' or UnitName('target') == '%s') and not UnitIsDead('target')" % (n, esc(also))
        name = "%s or %s" % (name, also)
    return [until("if %s then trtKC = nil return true end trtKC = (trtKC or 0) + 1 "
                  "if trtKC > %d then trtKC = nil return true end "
                  "if trtKC == 1 then TargetByName('%s', true)%s else TargetNearestEnemy() end return false"
                  % (live, tabs, n, (" elseif trtKC == 2 then TargetByName('%s', true)" % esc(also)) if (both and also) else ""),
                  every=1, mx=tabs + 2),
            w(0.5),
            until("return not (%s)" % live, every=1, mx=1 if once else 15,
                  sayc=(".die" if die else (".damage %d" % dmg_for(entry)) if plain else (GM_HIT % dmg_for(entry))), face=face,
                  c=("FALLBACK: the kill is a GM `.die`, said only while the target is a living %s" if die else
                     "FALLBACK: the kill is a GM hit (spell form), said only while the target is a living %s") % name),
            w(hold)]


gm_kill = kill_named


def boss_kill(name, entry, mk="d", me="de", hold=5, plain=False, die=False):
    """The gated kill of a boss (after its windows): the mark `d` is right before the first hit (the death line comes on the killing hit),
    the end mark `de` closes the windows `hold` s after the corpse."""
    return [mark(mk)] + kill_named(name, entry, hold, plain=plain, die=die) + [mark(me)]



def lab_proof(name, tag="", also=None):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (on i3 a world stall ran the chat command before the
    selection reached the server), then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20, also=also),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), clear_target(), w(0.5)]



def clear_entries(key):
    """The entries of CLEAR[key] with every spawn's other entries (ALT): what a fight window's no-trash premise reads."""
    return sorted({e for g, e0 in CLEAR[key] for e in [e0] + ALT.get(g, [])})


def _spawns():
    """The map-329 creature spawns of `sql/base`: {guid: (x, y, z, wander, movement_type, entry)}."""
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature.sql")
    num = r"(-?[\d.]+(?:e-?\d+)?)"
    rx = re.compile(r"\((\d+),(\d+),(\d+),(\d+),(\d+),329,%s,%s,%s,%s,\d+,\d+,%s,%s,%s,(\d+),(\d+)," % ((num,) * 7))
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature`" not in line:
                continue
            for m in rx.finditer(line):
                out[int(m.group(1))] = (float(m.group(6)), float(m.group(7)), float(m.group(8)), float(m.group(10)), int(m.group(13)), int(m.group(2)))
                SPAWN_FLAGS[int(m.group(1))] = int(m.group(14))
                alt = [int(m.group(i)) for i in (3, 4, 5) if int(m.group(i))]
                if alt:
                    ALT[int(m.group(1))] = alt
    return out


def _base_rows(table, rx):
    """The rows of `sql/base/tw_world_<table>.sql` matching rx (a tuple of groups each)."""
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_%s.sql" % table)
    with open(path, encoding="utf-8", errors="replace") as f:
        return re.findall(rx, f.read())


def _not_always_there():
    """r219 (sh-r219-20261107): spawns a live instance does not always have, so a clear that counts them reads a death that cannot come.
    (1) `spawn_flags` 2 SPAWN_FLAG_DISABLED (`Object.h:209`; `Creature.cpp:1755` loads it only when forced): the Scarlet groups' undead
    52124-52128 and 52135 ... come by script command 91 LOAD_CREATURE_SPAWN when a whole Scarlet group dies (`creature_ai_events` type 6,
    conditions 54055 / 54148 / 54232), Jarien 1068113 and Sothos 1068114 by their quest; (2) a positive `game_event_creature` row: the spawn
    lives only while its event runs (Balzaphon 2354, event 81; Elder Farwhisper 91695, event 7); (3) a `pool_creature` member of a pool
    that spawns fewer than its members, or of a pool inside another pool (52621: pool 32901, one of four). Returns (gone, pooled): the
    first never enters a clear, the second is hopped (a spawn not there is passed) but not counted in the read-back."""
    gone = {g for g, f in SPAWN_FLAGS.items() if f & 2}
    gone |= {int(g) for g, e in _base_rows("game_event_creature", r"\((\d+),(-?\d+)\)") if int(e) > 0 and int(g) in SPAWN}
    members = _base_rows("pool_creature", r"\((\d+),(\d+),")
    limit = {int(p): int(m) for p, m in _base_rows("pool_template", r"\((\d+),(\d+),'")}
    child = {int(p) for p, _m in _base_rows("pool_pool", r"\((\d+),(\d+),")}
    size = {}
    for _g, p in members:
        size[int(p)] = size.get(int(p), 0) + 1
    pooled = {int(g) for g, p in members if int(g) in SPAWN and (int(p) in child or 0 < limit.get(int(p), 0) < size[int(p)])}
    return gone, pooled - gone


SPAWN_FLAGS = {}
# Review r219 (st-nerubenkan rows, i3-20261107-212832): a spawn with id2..id4 picks one of its entries at load
# (`CreatureData::ChooseCreatureId`); 53801 came as a Rockwing Screecher 10409, not the Gargoyle 10408 the clear named, so the
# name-gated kill and the read-back (`hp- 10408 0/`) both missed it. {guid: [the other entries]}; the kill names, the read-back and
# no_trash take every entry of the spawn.
ALT = {}
SPAWN = _spawns()
NOT_THERE, POOLED = _not_always_there()


# ---------------------------------------------------------------- the floor under every teleport point (FD1, 2026-11-07)
# FD1 (trt `Claude outputs/fd1-card-points-20261107.md`): `.go xyz` takes its z as written (Commands.cpp:8301). A z under the floor is
# recalled by the anti-undermap check (MovementHandler.cpp:1124-1141, about +2.5 yd a try), a z over it is a fall. The ~22 yd "falls" of
# r219's st-attunement / st-balnazzar were the old route hops: straight-line legs at the nearest spawn's z + 1.5, 14-106 yd under the
# terrain. Every literal teleport point of these cards is now the server's floor + 0.25 (benilla's arrival seat, mover.rs ARRIVAL_LIFT),
# read from st_floor.tsv through the shared helper test-cases/_common/floor.py (FD2; its module doc has the rule and the table):
# tools/vmapfloor (TerrainInfo::GetHeightStatic over the extracted maps / vmaps) for every point the generator asks a floor for, each at its
# intended z and at the z it gets. A plain run asks vmapfloor for a point the table lacks and keeps exactly the asked rows; `--floors`
# asks every row again; `--check` never calls the exe, and fails on a point the table does not have or a table that is not exactly the
# asked rows.
# The rule: the floors in the column at x, y that One can stand on (HEADROOM: a floor with another floor less than 2 yd over it is the
# underside of a slab or a step) and that lie within FLOOR_WIN of the intended z must be exactly one; z := round(floor + 0.25, 2), and
# the server's floor from that z + 2 must be the same floor. Anything else stops the generator with the point named: a human picks it.
FLOOR_TSV = os.path.join(HERE, "st_floor.tsv")
FLOOR_WIN = FL.WIN  # yd: the floor a point means lies within this of its intended z
FLOOR_LIFT = FL.LIFT  # yd over the floor
FLOOR = FL.Floors(FLOOR_TSV, "test-cases/Stratholme/st_cards.py", check=CHECK_ONLY)
_standable = FL.standable


def _floor_fail(msg):
    raise FL.FloorError("st_cards.py, floor: " + msg)


def _floor_row(m, x, y, z):
    return FLOOR.row(m, x, y, z)


def floor_of(m, x, y, z, what):
    """The one standable floor within FLOOR_WIN of z at x, y (_common/floor.py)."""
    return FLOOR.floor_of(m, x, y, z, what)


def fz(x, y, z, what, m=329):
    """The z a teleport to x, y (meant at about z) carries: the floor + 0.25, proven by the server's floor from there (_common/floor.py)."""
    return FLOOR.z(m, x, y, z, what)


def gxyz(x, y, z, what, m=329):
    """`.go xyz` to x, y at the floor + 0.25 (fz)."""
    return ".go xyz %g %g %g %d" % (x, y, fz(x, y, z, what, m), m)


def _above(s):
    """vmapfloor's first_above (`down+12.850`): the yards to the nearest surface over z; None when nothing is over it or that surface is
    the floor itself (an up-facing one within FLOOR_WIN: the spawn stands a hair under it)."""
    try:
        kind, v = s.split("+")
        v = float(v)
    except ValueError:
        return None
    return None if kind == "up" and v < FLOOR_WIN else v


def off_spot(x, y, z, d, prefer, what):
    """A stand d yd from (x, y) on the floor of z: the first of the 16 compass bearings (0 = east +x, 90 = north +y), the nearest to
    `prefer` first, whose ray has a standable floor every 2 yd out to d, each within 1.5 yd of the one before (no void, no ledge, no
    gap where a wall stands: the walk between the two is straight). Returns (x, y, its floor)."""
    order = sorted(range(16), key=lambda k: (abs((k * 22.5 - prefer + 180.0) % 360.0 - 180.0), k))
    ts = [float(t) for t in range(2, int(d), 2)] + [float(d)]
    for k in order:
        ca, sa = math.cos(math.radians(k * 22.5)), math.sin(math.radians(k * 22.5))
        prev, ok = z, True
        for t in ts:
            px, py = round(x + t * ca, 2), round(y + t * sa, 2)
            row = _floor_row(329, px, py, prev)
            near = [f for f in _standable(row[1]) if abs(f - prev) <= 1.5]
            if len(near) != 1:
                ok = False
                break
            prev = near[0]
        if ok:
            return (round(x + d * ca, 2), round(y + d * sa, 2), prev)
    _floor_fail("%s: no bearing from %g %g has floor out to %g yd" % (what, x, y, d))


# The long ways (route): benilla's host walk is a straight walk (`walk_to`: the forward key held toward the point, stopped by a wall, refused
# past 150 yd, benilla-app host_walk.rs), so a leg cut on the straight line through the city ends at a wall or over no floor. A way longer
# than CHAIN_EDGE goes by street points: the creature spawns (not the bosses') standing on one floor under open sky, chained by the
# shortest way (Dijkstra) with no link over CHAIN_EDGE, then thinned where the chain runs straight (kept links at most CHAIN_LEN of chain
# and CHAIN_BEND of the straight line), so a leg is short and near a street the spawns stand in; each point's hop is its floor + 0.25.
CHAIN_EDGE = 90.0  # yd: a link of the street chain
CHAIN_LEN = 120.0  # yd: the most chain one kept leg stands for (one walk, under the 150 yd cap)
CHAIN_BEND = 1.15  # a kept leg's chain at most this times its straight line (a corner stays a point)
OPEN_ABOVE = 8.0  # yd: a street point has nothing over it nearer than this (no house, no arch)
# Review sh-floor: a spawn standing high over the spawns around it stands on a balcony, a wall walk or a stair top, not in the street;
# the Crimson Gallant 52129 (3589.11 -3116.47, floor 151.68, 17.6 yd over the median of the five spawns within 30 yd) was the chain's
# leg 6 of st-attunement / st-balnazzar, a hop up onto a terrace whose next straight walk west has no floor under it for 40-80 yd
# (vmapfloor: terrain 84-88 only). Of the 459 street points it is the only one over STREET_RISE (the next is 53247, +3.6).
STREET_RISE = 6.0  # yd: a street point stands at most this over the median z of the spawns within STREET_NEAR yd
STREET_NEAR = 30.0
STREET = None
CHAINS = {}


def _rise(x, y, z, me):
    """z over the median z of the other spawns within STREET_NEAR yd (2D); 0 with fewer than two of them."""
    zs = sorted(v[2] for g, v in SPAWN.items() if g != me and 0 < math.hypot(v[0] - x, v[1] - y) <= STREET_NEAR)
    if len(zs) < 2:
        return 0.0
    n = len(zs)
    return z - (zs[n // 2] if n % 2 else (zs[n // 2 - 1] + zs[n // 2]) / 2.0)


def _street():
    global STREET
    if STREET is None:
        STREET = []
        # the bosses' and the event units' spots are no street point; the trash of NEVER (acolytes, abominations, riflemen, the
        # Mindless Undead, the Black Guards) stands in the streets and squares, so its spots are
        skip = NEVER - {10399, 10416, 10417, 11054, 11030, 10394}
        for g, v in sorted(SPAWN.items()):
            if v[5] in skip:
                continue
            row = _floor_row(329, v[0], v[1], v[2])
            near = [f for f in _standable(row[1]) if abs(f - v[2]) <= FLOOR_WIN]
            above = _above(row[2])
            if len(near) == 1 and (above is None or above >= OPEN_ABOVE) and _rise(v[0], v[1], v[2], g) <= STREET_RISE:
                STREET.append((v[0], v[1], v[2], g))
    return STREET


def street_chain(a, b):
    """The street points between a and b (x, y, z, guid), or None when no chain of links up to CHAIN_EDGE joins them."""
    key = (tuple(a[:3]), tuple(b[:3]))
    if key in CHAINS:
        return CHAINS[key]
    nodes = [(a[0], a[1], a[2], None)] + _street() + [(b[0], b[1], b[2], None)]
    n = len(nodes)
    dist, prev, done, heap = {0: 0.0}, {}, set(), [(0.0, 0)]
    while heap:
        d, i = heapq.heappop(heap)
        if i in done:
            continue
        done.add(i)
        if i == n - 1:
            break
        xi, yi, zi = nodes[i][:3]
        for j in range(1, n):
            if j in done:
                continue
            e = math.hypot(nodes[j][0] - xi, nodes[j][1] - yi)
            if e > CHAIN_EDGE or (i and abs(nodes[j][2] - zi) > 0.6 * e + 3.0):  # no climb test from a (a route's start is where One was)
                continue
            nd = d + e + 2.0
            if nd < dist.get(j, 1e18):
                dist[j], prev[j] = nd, i
                heapq.heappush(heap, (nd, j))
    if n - 1 not in prev:
        CHAINS[key] = None
        return None
    ch, j = [], n - 1
    while j:
        ch.append(nodes[j])
        j = prev[j]
    ch = [nodes[0]] + ch[::-1]
    kept, i = [], 0
    while i < len(ch) - 1:
        best, run = i + 1, 0.0
        for j in range(i + 1, len(ch)):
            run += math.hypot(ch[j][0] - ch[j - 1][0], ch[j][1] - ch[j - 1][1])
            if run <= CHAIN_LEN and run <= CHAIN_BEND * math.hypot(ch[j][0] - ch[i][0], ch[j][1] - ch[i][1]) + 1.0:
                best = j
            else:
                break
        kept.append(ch[best])
        i = best
    CHAINS[key] = kept[:-1]
    return CHAINS[key]


def guid_of(entry, guid):
    """The wire's creature guid: high 0xf130, the entry, the spawn's db guid (`0xf1300028b200d336` = 10418 / 54070)."""
    return "0xf130%06x%06x" % (entry, guid)


def no_trash(key, after, before, drop=(), own=None, entry=None):
    """No listed trash entry starts an attack in a fight window (a premise: a trash unit in the fight makes it unjudgeable); the pulled
    unit `own` = (entry, guid) is left out by its guid (r219: Timmy's guardsman 54070 is a 10418 like the courtyard's, and his own
    `attack start` read as trash). The pulled `entry` among the clear's entries without `own` or `drop` is a generator error."""
    es = sorted(set(clear_entries(key)) - set(drop))
    if entry in es and not own:
        raise SystemExit("no_trash(%s): the pulled entry %d is among the clear's entries: give `own` (entry, guid) or `drop`" % (key, entry))
    wo = ["[" + guid_of(*own)] if own and own[0] in es else None
    return F(att(es[0]), any_=[att(e) for e in es[1:]] or None, after=after, before=before, premise=True, without=wo,
             quote="no trash of the clear's entries (%s) starts an attack in the fight (SHEET 5.1)%s; otherwise cannot judge"
                   % (", ".join(str(e) for e in es), ", the pulled %d's own lines (%s) left out" % (own[1], guid_of(*own)) if wo else ""))


def trash_why(key, n_clear, extra=""):
    """the trash goes to the server's clear before the one hop, no hop or `.die` per spawn."""
    return ("the trash within reach of %s (%d spawns of %s) is despawned by the server's clear before the one hop (`.trace clear`, %d circle%s; "
            "DoClear keeps the bosses, what is tied to them and the encounter machinery, and the circles keep every Crypt Acolyte, Ash'ari "
            "Crystal and abomination out;)%s" % (CLEAR_WHERE[key], len(CLEAR[key]), ", ".join(str(e) for e in clear_entries(key)),
                                                              n_clear, "" if n_clear == 1 else "s", extra))


def dmg_for(entry):
    return 50000


def heard(text, mk="hr"):
    """A line that can come just before its window opens is read again from the monster-say record. The read ends in its own end mark
    `<mk>e`, so its window closes inside the step."""
    return [mark(mk), lua("return 'heard=' .. (trtheard('%s') and 1 or 0)" % text.replace("'", "\\'")), w(1), mark(mk + "e")]


def heard_check(text, mk="hr"):
    return E("heard=1", "lua", after=mk, before=mk + "e", mn=1,
             quote="and the line is in the monster-say record too (%s): a line racing the mark is still heard" % text)


def gps_self(tag):
    """One's own position: select himself (the GM `.gps` reads the selection), `.gps`, wait for the reply (trtGX / trtGY / trtGZ / trtGO)."""
    return [SELF_PICK, w(0.5), mark(tag), say(".gps", GPS), wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def gps_unit(tag):
    """The selected unit's position (the caller selected it): `.gps`, wait for the reply."""
    return [mark(tag), say(".gps", "FALLBACK, a GM read: the selected unit's position, parsed to trtGX / trtGY / trtGO"),
            wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def door_read(guid, mk):
    """`.gobject info <guid>`: the reply holds `GO State: N,` (0 open, 1 shut). The read is from where One stands (the grid is loaded): a
    guess the first run settles (SHEET 7); the first read of a card has its own premise (a reply at all)."""
    return [mark(mk), say(".gobject info %d" % guid, "FALLBACK, a GM read: the object's state"), w(2)]


def door_check(mk, state, text, premise=False, mn=1, within=3):
    return E("GO State: %d" % state, "chat", after=mk, within=within, mn=mn, premise=premise, quote=text)


def door_reply(mk):
    return E("GO State: ", "chat", after=mk, within=3, mn=1, premise=True,
             quote="the `.gobject info` read answers (a state line at all, from where One stands); otherwise the reads cannot be judged")


def go_to(tag, x, y, hop_cmd, tol, why, z=None):
    """The walk to a spot (navmesh), then a `.gps` read of One: if he is not within `tol` yd the marked FALLBACK hop `hop_cmd` puts him
    there (checked in Lua, so the hop is said only then). With `z` the check is 3D."""
    if z is None:
        far = "not trtGX or math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) > %g" % (x, y, tol)
    else:
        far = "not trtGX or not trtGZ or math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2 + (trtGZ - %g) ^ 2) > %g" % (x, y, z, tol)
    return [walk_to(x, y, "walks to %s along the navmesh" % why), w(1)] + gps_self("gt" + tag) + [
        lua("if %s then SendChatMessage('%s', 'SAY') return 'go%s=hop' end "
            "return 'go%s=walked'" % (far, hop_cmd, tag, tag),
            FALL_HOP % ("the walk did not reach %s (%g yd%s): the hop" % (why, tol, "" if z is None else ", 3D"))), w(4)]


REACH = "return CheckInteractDistance('target', 2) and true or false"


def reach(mx=80):
    """The melee hold walks One in (8 yd steps) until the selected unit is within 11.1 yd (CheckInteractDistance 2, 3D), then a breath
    for the last step: a swing said before One is in reach is refused `range`."""
    return [until(REACH, every=0.5, mx=mx, face=True,
                  c="the hold walks One in until the unit is within 11.1 yd: the swing comes in reach, never before"), w(1.5)]


def engage_here(name, waited, mk="p", ma="a", first=None, keep=False):
    """The pull as a player (SHEET 5.1) where One stands: the mark `p` comes before `.gm off` (a walk-in aggro can come at once), the pick
    (GM off: a player's pick, lint gm-target), the hold; the hold walks One into reach, then a face and the swing; a silent grace loop waits
    up to 10 s for the pull, only then does the fallback say a GM hit (spell form, 1 point) while the unit is still out of combat. Then the
    pull is waited for: `attack start by <waited> on <anyone>` (a unit with no melee sends none: `first` is the wire line to wait for
    instead), the mark `a`, the card's clock trtA (One's combat start, CS_ARM / CS_STAMP). The melee hold ends once the client sees the
    swing (SWING_SETTLE): no swing of One's lands in a window being read. `keep` (one_kills): the hold is not ended, One swings on."""
    return [mark(mk), CS_ARM] + list(GM_OFF) + [pick_alive(name), w(0.5), FACE, MELEE_ON] + reach() + [
        FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)")] + pull_loops() + \
        [wait_for("wire", first or att(waited), 10, after=mk), mark(ma), CS_STAMP, SWING_SETTLE] + ([] if keep else [MELEE_OFF])


def back_in(guid, t0, tmax):
    """After a knock (SO's back-in, r201 bs-halycon / bs-wyrmthalak): from trtA+t0 the card waits until the unit is out of 11.1 yd (the
    knock) or trtA+tmax, then the hold walks One back into reach and the hold ends (`.go creature` only if the walk did not reach). A
    chase that cannot reach One for 3 s stops the boss's UpdateAI (his timers freeze): without the back-in a knocked One lost the timer
    windows after it (Halycon's second Crowd Pummel 0x)."""
    return [hold_until("trtA", t0),
            until("return (not CheckInteractDistance('target', 2)) or GetTime() - trtA >= %g" % tmax, every=0.25, mx=int((tmax - t0 + 45) * 4),
                  c="the knock: the unit out of 11.1 yd, or the clock's end"),
            FACE, MELEE_ON, until(REACH, every=0.5, mx=8, face=True, c="the hold walks One back in after the knock"),
            until(REACH, every=1, mx=2, sayc=".go creature %d" % guid, c=FALL_HOP % "back to the boss after the knock (the walk did not reach)"),
            MELEE_OFF]


def with_back_in(guid, t0, tmax):
    """timer_card's `mid`: back_in spliced into the pull before its final hold."""
    def f(st):
        st.actions = st.actions[:-2] + back_in(guid, t0, tmax) + st.actions[-2:]
        return st
    return f


def hp_push(name, target, mk0, mk1, plain=False, every=1, gate="", also=None):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's read of
    the unit's percent (UnitHealth * 100 / UnitHealthMax, both raw for an enemy). It is said once: a guard keeps a second hit off for 8 s
    (a stalled reply would say it twice and kill) unless the health has moved (then 3 s), and the size of the next hit is corrected by
    what the last one did (armour and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the unit
    under target + tol, tol = min(1, target / 4) % (round 1: with + 5 % a push that began under it never hit -- Tham 8 -> 5, Damian 8 -> 4,
    Volkan 8 -> 4, Nazorna 4 -> 1.5 -- and its window was read on a boss that had crossed nothing). `plain` says the plain form `.damage N`
    (flat damage), which passes Immune. `gate`: Lua said first on each tick (a condition that returns true ends the push with no hit).
    `also`: a second name the selected unit may carry (r226 balnazzar: the transform renames Dathrohan to Balnazzar, and the pick for the old
    name never let the push `until` exit)."""
    n = esc(name)
    tol = min(1.0, target / 4.0)
    form = "''" if plain else "' 1 %d'" % GM_HIT_SPELL
    isn = "UnitName('target') ~= '%s'" % n if not also else "UnitName('target') ~= '%s' and UnitName('target') ~= '%s'" % (n, esc(also))
    pick_cmd = "TargetByName('%s', true)" % n
    if name == "Two":
        # r237: the plain 'Two' (the slot renamer makes it the bot's name; esc()'s split literal never matched it, as pick_two's doc says) and
        # the party unit token (a possessed Two is missed by TargetByName)
        isn = "UnitName('target') ~= 'Two'"
        pick_cmd = "local u = trttwo() if u then TargetUnit(u) else TargetByName('Two', true) end"
    code = gate + ("if " + isn + " then " + pick_cmd + " return false end "
            "local m = UnitHealthMax('target') if not m or m < 2 then return false end "
            "local p = UnitHealth('target') * 100 / m "
            "if p < %g then trtPT = nil return true end "
            "if trtPT then local d = GetTime() - trtPT local moved = trtPP and trtPP - p > 0.3 "
            "if d < 3 or (d < 8 and not moved) then return false end "
            "if moved then trtEF = (trtPP - p) / trtPW end end "
            "local h = (p - %g) / (trtEF or 1) trtPT = GetTime() trtPP = p trtPW = h "
            "SendChatMessage('.damage ' .. math.floor(h * m / 100) .. %s, 'SAY') return false"
            % (target + tol, target, form))
    return [lua("trtPT = nil trtPP = nil trtEF = nil return 'push'"), mark(mk0),
            until(code, every=every, mx=30, mk=mk1,
                  c="FALLBACK: the HP step is one sized GM hit (%s form) to %g %%, said once (a guard), read again every second"
                    % ("plain" if plain else "spell", target))]


def new_swing():
    return lua("return trtwatch()", "the swing record and the monster-say record are armed")


def set_level(n):
    acts = [lua("ClearTarget() return 'clear'", "`.levelup` takes a selected creature first (a15's lesson), hence the ClearTarget"),
            lua("local l = UnitLevel('player') if l ~= %d then SendChatMessage('.levelup One ' .. (%d - l), 'SAY') end return 'level0=' .. l" % (n, n),
                "FALLBACK, setup: One's level to %d (SHEET 4)" % n),
            w(3), mark("lv"), lua("return 'level=' .. UnitLevel('player')"), w(1)]
    chk = [E("level=%d" % n, "lua", after="lv", within=3, mn=1, premise=True,
             quote="One is level %d (set by `.levelup`, read back by UnitLevel); otherwise the card cannot judge" % n)]
    return acts, chk


def big_hp(tag="hm"):
    """One's health: `.modify hp 500000` sets the maximum and the health (fine on One, never on a boss); read back as UnitHealthMax."""
    acts = [SELF_PICK, w(0.5), say(".modify hp %d" % BIG_HP, "FALLBACK, setup: One's health buffer, so the hits on him stay readable (`hp- player`) "
                                                         "far above god mode's 1 HP floor (SHEET 4)"), w(1.5),
            mark(tag), lua("return 'hpmax=' .. UnitHealthMax('player')", "One's maximum health, read back")]
    chk = [E("hpmax=%d" % BIG_HP, "lua", after=tag, within=3, mn=1, premise=True,
             quote="One has %d health (`.modify hp`, read by UnitHealthMax); otherwise the ratio reads of the card cannot be judged" % BIG_HP)]
    return acts, chk


HP_ARM = lua("trtHP = nil return 'hp armed'", "the `.modify hp` reply is waited for (trtHP, set by the system chat's `You changed HP`)")
HP_HOLD = until("return trtHP ~= nil", every=0.5, mx=40,
                c="the hold for the `.modify hp` reply: the command has run before the next pick changes the server's selection")


def heal():
    """One healed: self-pick, `.modify hp`, and the hold for its reply before anything selects again. Round 1 (sv-nazorna, i2 08:30:14):
    the command ran 4.5 s after it was said, when the next pick had made Nazorna the server's selection, and set her to 500000
    (`You changed HP of <creature>`)."""
    return [SELF_PICK, w(0.5), HP_ARM,
            say(".modify hp %d" % BIG_HP, "FALLBACK: One healed to full (`.modify hp` sets max too: fine on One, never on a boss)"),
            HP_HOLD, w(0.5)]


def pick_two(every=0.5, mx=8):
    """Two selected. The name stays a plain 'Two' in the Lua: the slot renamer makes it the bot's name (Twoj, ...), as in `trttwo()`.
    Round 1: `pick("Two")` split it ('Tw' .. 'o') past the renamer, searched the literal "Two" and never matched (every heal of Two,
    the Evade's `.die`, VK2's read)."""
    # r237 (i2 anastari Release): while Two is possessed TargetByName('Two') found no match (151 candidates) and he was never pushed or
    # released; the pick goes by the party unit token (trttwo(), a party member by his name) and by name only without a token
    return until("if UnitName('target') ~= 'Two' then local u = trttwo() if u then TargetUnit(u) else TargetByName('Two', true) end return false end return true",
                 every=every, mx=mx)


def say_if_two(cmd, c):
    """A GM command said only while Two is the selection (the pick above may have given up)."""
    return lua("if UnitName('target') == 'Two' then SendChatMessage('%s', 'SAY') return 'two said' end return 'two not picked'" % cmd, c)


def heal_two():
    return [pick_two(), w(0.5), HP_ARM, say_if_two(".modify hp %d" % BIG_HP, "FALLBACK: Two healed to full (said only while Two is selected)"),
            HP_HOLD, w(0.5)]


def heal_three():
    """Three healed like Two (r2, bs-emberseer 12:35:26: Three had 2699 HP, never healed, died in the first add fight and could not count as the
    altar's third user). The name stays a plain 'Three' in the Lua: the slot renamer makes it the bot's name, as for Two."""
    return [until("if UnitName('target') ~= 'Three' then TargetByName('Three', true) return false end return true", every=0.5, mx=8), w(0.5), HP_ARM,
            lua("if UnitName('target') == 'Three' then SendChatMessage('.modify hp %d', 'SAY') return 'three said' end return 'three not picked'" % BIG_HP,
                "FALLBACK: Three healed to full (said only while Three is selected)"),
            HP_HOLD, w(0.5)]


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def w2_sv(classes, nm, tag=""):
    """W2: the unit's AI class names the world; the `AIName:` reply (W3) is recorded, not asserted. The windows close on the end mark `aie`."""
    first, rest = classes[0], classes[1:]
    return [E(first, "chat", any_=rest or None, after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s; neither, and the world cannot be judged" % (nm, " or ".join(classes))),
            E("AIName: ", "chat", after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2 / W3: the `.npc aiinfo` reply came (its AIName is recorded in the chat log, not asserted)")]


def proof(name, entry, classes, tag=""):
    """The world proof at the unit (W2, W3) and the wire's first look at it (a new instance). Returns (actions, checks)."""
    acts = lab_proof(name, tag)
    chk = w2_sv(classes, name, tag)
    chk.append(E("seen %d hp" % entry, after="in", before="su", mn=1, premise=True,
                 quote="a new instance: the wire's first look at %s; otherwise cannot judge" % name))
    return acts, chk


def head(god_off=False):
    """The Setup's first actions: GM on, the Lua helpers, One's level and health. Returns (actions, checks).

    God mode (SHEET 4): the profile's `.god on` stays unless the card judges One's death (`god_off=True`: `.god off` and its premise).
    In this core god is `SetInvincibilityHpThreshold(1)` (Commands.cpp:14380): every hit still lands down to 1 HP (Unit.cpp:910-913)
    and only the kill is skipped (Unit.cpp:882), so the hits, the auras and the lines a card reads are the same; the `.modify hp`
    buffer keeps One far above that floor. r277 (st-postmaster, w2-20261108-175935): with god off, the Postmen's Wailing Dead 7713
    re-reads One's stamina (Player::UpdateMaxHealth, StatSystem.cpp:192), the 500000 of `.modify hp` fell to 2349 and the Postmen
    killed him 3 s later; a dead One starts no Opening at the next box (benilla cast_send.rs:358, TryCast's dead rung). No Stratholme
    card judges One's death (the BRS DA7 / DA9 reason does not apply here)."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_SV, "the card's Lua helpers: the swing record, the monster-say record, the `.gps` parse, Two, the quest log"),
            new_swing()]
    a2, c2 = set_level(60)
    a3, c3 = big_hp()
    a4, c4 = [], []
    if god_off:
        a4 = [SELF_PICK, w(0.5), mark("gd"), say(".god off", "FALLBACK, setup: the card judges One's death, so god mode is off (SHEET 4)"),
              wait_for("chat", "Mode GOD : ", 20, after="gd"), w(0.5)]
        c4 = [E("Mode GOD : [OFF]", "chat", after="gd", within=22, mn=1, premise=True,
                quote="One's god mode is off (`.god off`, its reply); otherwise a kill of One cannot be judged")]
    return acts + a2 + a3 + a4, c2 + c3 + c4


def setup_step(text, acts, chk, control=True):
    """Close the Setup: the mark `su` and the console clause."""
    acts = list(acts) + [mark("su")]
    chk = list(chk) + [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=control)


RW = "CreatureEventAI"


def cls(c):
    return [c, RW]


# Round 1 (sv-arctiras, i1 09:23:07): the party step leaves Two online and grouped, so the bot followed One into the instance, stood at the
# entrance (3.7 38.7) fighting its trash through the whole clear (One a GM, Two the only target), and two creatures off the card's list
# (60604 2568941, 93105 2568944) followed him to Arc'tiras. Two is offline until the clear is done, as dr-zuluhed has him (R8,
# i2-20261102-113032): out of the group and logged out before the way in, logged in, invited and summoned where the card wants him.
TWO_OFF = [lua("UninviteByName('Two') return 'two uninvited'",
               "FALLBACK, setup: Two leaves the group (a grouped online bot follows One into the instance and fights its trash)"), w(2),
           say(".bot remove Two", "FALLBACK, setup: the bot logs out until the clear is done"), w(6)]


def with_two(tag="sm"):
    """Two (a bot) back: logged in, invited, his role, summoned to One (a bot cannot walk in behind One), out of combat, healed; his party
    unit and his distance read back. A bot added again has no god (the party step's `.god on` goes with the logout, dr_cards R8)."""
    acts = [mark(tag), say(".bot add Two", "FALLBACK, setup: the bot logs in (offline since the way in)"), w(6),
            say(".bot invite Two", "FALLBACK, setup: the group again"), w(3),
            say(".bot role Two dps", "FALLBACK, setup: the bot fights as damage"), w(1),
            say(".summon Two", "FALLBACK, setup: the second player stands at One"), w(4),
            say(".combatstop Two", "FALLBACK, setup: Two is out of combat"), w(1)] + heal_two() + [
            until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15,
                  c="the wait for Two beside One (the summon, or the bot's own follow)"),
            lua("local u = trttwo() return 'roster two=' .. tostring(u) .. ' near=' .. ((u and CheckInteractDistance(u, 4)) and 'yes' or 'no')"),
            w(1), mark(tag + "e")]
    chk = [E("roster two=party", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="Two is in One's party (the whisper and the threat clauses need a group); otherwise cannot judge"),
           E("near=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="Two stands within 30 yd of One (CheckInteractDistance 4) where the card summoned him; otherwise cannot judge")]
    return acts, chk


def rejoin(name):
    """One beside the unit again with the hold on (a player steps back to the fight; nothing the card did put him elsewhere)."""
    return [pick_alive(name, every=0.5, mx=16), FACE, MELEE_ON]


def refocus(name):
    """The unit is selected again and faced (a one-shot turn; no melee hold)."""
    return [pick_alive(name, every=0.5, mx=16), FACE]


def chat(text, after, quote, within=None, before=None, mx=1, **kw):
    return E(text, "chat", after=after, within=within, before=before, mn=1, mx=mx, quote=quote, **kw)


def pull_step(name, entry, hold, checks, text, step="Pull", trash=None, drop=(), first=None, heal_at=(), own=None):
    """The pull: engage_here (marks p, a, the clock trtA), held to a+hold s, the end mark `pe`. `trash`: the clear's key, whose entries
    (less `drop`) must not attack in the window (SHEET 5.1). `heal_at`: seconds after a at which One is healed."""
    acts = engage_here(name, entry, first=first)
    for t in heal_at:
        acts += [hold_until("trtA", t)] + heal()
    acts += [hold_until("trtA", hold), mark("pe")]
    chk = [E(first or att(entry), after="p", before="pe", mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % name)]
    if trash:
        chk.append(no_trash(trash, "p", "pe", drop, own, entry))
    return Step(step, text, acts, chk + list(checks))


def out_step(name, entry, text, plain=False, checks=(), pre=(), hold=5, step="Death"):
    acts = list(pre) + rejoin(name) + boss_kill(name, entry, hold=hold, plain=plain) + [MELEE_OFF]
    chk = [E("hp- %d 0/" % entry, after="d", before="de", mn=1, premise=True,
             quote="the gated GM kill landed (FALLBACK); otherwise cannot judge")] + list(checks)
    return Step(step, text, acts, chk)


def push_window(name, pct, n, plain=False, wait=3.5, p="h", also=None, gate=""):
    """A health push to pct % between the marks <p><n> (before) / <p><n>e (under) and the window end <p><n>x, `wait` s after the push."""
    return hp_push(name, pct, "%s%s" % (p, n), "%s%se" % (p, n), plain=plain, also=also, gate=gate) + [w(wait), mark("%s%sx" % (p, n))]


def hdr(measures, extra=""):
    return [measures + extra]

LUA_SV = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', "
    "'CHAT_MSG_SYSTEM', 'PLAYER_REGEN_DISABLED' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_REGEN_DISABLED' then trtCS = GetTime() "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, o = string.find(tostring(arg1), 'Orientation: ([%-%d%.]+)') if o then trtGO = tonumber(o) end "
    "if string.find(tostring(arg1), 'You changed HP', 1, true) then trtHP = GetTime() end "
    "else trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end trtLog = '' return 'watch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtsnap() trtSX = trtGX trtSY = trtGY trtSO = trtGO return 'snap ' .. tostring(trtSX) .. ' ' .. tostring(trtSY) end "
    "function trtmoved(tag, lim) if not (trtSX and trtGX and trtSY and trtGY) then return tag .. ' nogps' end "
    "local d = math.sqrt((trtGX - trtSX) * (trtGX - trtSX) + (trtGY - trtSY) * (trtGY - trtSY)) "
    "return tag .. ' moved=' .. ((d > lim) and 'yes' or 'no') .. ' d=' .. math.floor(d) end "
    "function trtpose(tag, lim, olim) if not (trtSX and trtGX and trtSY and trtGY and trtSO and trtGO) then return tag .. ' nogps' end "
    "local d = math.sqrt((trtGX - trtSX) * (trtGX - trtSX) + (trtGY - trtSY) * (trtGY - trtSY)) local o = math.abs(trtGO - trtSO) "
    "return tag .. ' moved=' .. ((d > lim) and 'yes' or 'no') .. ' turned=' .. ((o > olim) and 'yes' or 'no') "
    "end "
    "function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
    "function trthp0() trtH0 = UnitHealth('player') / UnitHealthMax('player') return 'h0=' .. math.floor(trtH0 * 100) end "
    "function trthr(tag) local r = UnitHealth('player') / UnitHealthMax('player') local q = r / trtH0 "
    "return tag .. ' ratio=' .. math.floor(r * 100) .. ' half=' .. ((q > 0.4 and q < 0.6) and 'yes' or 'no') end "
    "return 'helpers'")



# ================================================================ Stratholme: the world, the way in, the units
WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-stratholme loaded: i1, i2, w2) and on a rows world (the "
             "module not loaded, `sql/d6/stratholme_as_rows.sql` applied beside the 1181dev core: i3, w1). The world picks the mode; the card "
             "neither cleans nor switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's module unit says the module's class "
             "where the module runs and CreatureEventAI where the rows do). W3 (the same reply's AIName:) is recorded in the chat log and not "
             "asserted. W1 (the startup line) is a log read for the lab, not a card clause. Section 6 of the SHEET (the lab, 2026-11-07 18:13, "
             "the port notes): the startup line is `[mod-stratholme] Stratholme's scripts registered from the module` on i1 "
             "and `Could not load dynamic module mod-stratholme` on i3 (6.9). On i1 (the C++ world) Aurius 10917 / 10931 and 2000092-2000096 have an "
             "empty ai_name (the module's classes run); on i3 they are EventAI. Quest 5122 has CompleteScript 0 on i1 and 5122 on i3 (with the "
             "condition 329142 = 43001 AND 329141); on i1 the conditions 329113 / 329126 are absent, which is the C++ world's state, not a defect. "
             "Item 82000 does not exist (6.3): DB14 stays U. Spell ids pinned by 6.7 / 6.8: Trample 5568, Thrash 12787, Haunting Phantoms 16336, "
             "Furious Anger 16791, Draining Blow 16793, Knockout 17307, Domination 17405, Red Lightning 24240, Summon Postmaster Malown 24627, "
             "Holy Light 25292, Holy Shock 25902, the Baron's Ultimatum 27861 / 27863 / 27864 / 27865, Unholy Aura 28340, Knockback 28438, "
             "Shadow Bolt 19729, Breath of Sargeras 28352 (the SHEET's 28342 was a guess: the module's script spell is 28352, `ati:30`), Slap! 6754.")

# The whole module exists as rows on fork/1181dev (SHEET header): no package is pending.
ROWS_PENDING = ("Rows package: none pending (the whole module exists as rows on fork/1181dev, SHEET header): any clause is red on a rows "
                "world only for a rows defect, and the expected reds of the SHEET (section 5) are named in the card.")

# the module's entries (the names are read from creature_template: the summoned ones have no creature row)
MODULE_NAMES = {10383, 10808, 10813, 2000092, 2000093, 2000094, 2000095, 2000096, 2000013, 10931, 10439, 11143, 11142, 10516, 10387, 16387, 16031,
                11054, 11030, 10394, 10577, 10876, 11136, 11122, 10388, 10389, 10441, 10461, 10536, 10390, 10391, 10384, 10385, 10415, 10399, 160018,
                10997, 10418, 10812, 10435, 10917, 10436, 10437, 10438, 10440, 16100, 10416, 10417}
# the world proof's class per entry (SHEET 1.4, W2; a rows world answers CreatureEventAI). Bare names: a substring of the reply, so the
# 'AI' suffix of the struct names (a guess, SHEET 7.1) does not matter; the first C++ run records the exact spelling.
CLASS = {10997: "boss_cannon_master_willey", 10418: "npc_crimson_guardsman", 10812: "boss_dathrohan_balnazzar",
         10435: "boss_magistrate_barthilas", 10917: "npc_Aurius", 10931: "npc_Aurius", 10436: "boss_baroness_anastari",
         10437: "boss_nerubenkan", 10438: "boss_maleki_the_pallid", 10384: "mobs_spectral_ghostly_citizen",
         10385: "mobs_spectral_ghostly_citizen", 10415: "mobs_cristal_zuggurat", 10439: "boss_ramstein_the_gorger",
         11143: "boss_postmaster_malown", 16387: "boss_atiesh", 2000092: "duplicate_dathrohan_balnazzar", 2000093: "npc_horsemen_spirit"}

BIG_HP = 500000
UNBIND = ".instance unbind 329"
FALL_HOP = "FALLBACK, setup: %s (the route passes no closed door); .go creature follows the live spot of a pathing unit"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.levelup` / `.modify` / `.die` / `.revive` take the server's selection)")
K = SC.kit(globals())  # setup_clear's actions are this generator's own (say / w / lua / mark / until / E / A / SELF_PICK / GM_OFF / gm_on)


# ---------------------------------------------------------------- names, spawns, the trash clear (SHEET 5.1; the SM rule)
def _names():
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature_template.sql")
    bs = chr(92)
    rxn = re.compile(r"\((\d+),\d+,\d+,\d+,\d+,\d+,'((?:[^'" + bs + bs + r"]|" + bs + bs + r".|'')*)'")
    want = {v[5] for v in SPAWN.values()} | {e for es in ALT.values() for e in es} | set(MODULE_NAMES)
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature_template`" not in line:
                continue
            for m in rxn.finditer(line):
                if int(m.group(1)) in want:
                    out[int(m.group(1))] = m.group(2).replace(bs + "'", "'").replace("''", "'")
    return out


TRASH_NAME = _names()
# the units no clear ever kills: every boss, event unit and module unit the cards read (a card that reads one kills it itself), and the
# friendly or scripted base units the clear must leave standing
NEVER = {10997, 10808, 10812, 10813, 10435, 10917, 10931, 10436, 10437, 10438, 10439, 10440, 10415, 10399, 10416, 10417, 11122, 11136, 11143,
         16387, 16031, 16100, 11054, 11030, 10394, 2000013, 2000092, 2000093, 2000094, 2000095, 2000096, 10516, 10387, 10577, 10876, 11142}
# the spawns that walk or wander: hopped to after every standing spawn, and twice (SV round 1: a walker walks off its spawn)
WALKERS = {g for g, v in SPAWN.items() if v[3] > 0 or v[4] != 0}


def _group_members():
    """{member: leader} of `sql/base` creature_groups (map 329 spawns only)."""
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature_groups.sql")
    rx = re.compile(r"\((\d+),(\d+),[-\d.e]+,[-\d.e]+,(\d+)\)")
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature_groups`" not in line:
                continue
            for m in rx.finditer(line):
                ld, mb = int(m.group(1)), int(m.group(2))
                if ld in SPAWN and mb in SPAWN and mb != ld:
                    out[mb] = ld
    return out


# r201 (bs-rookery-egg, i2-20261107-110625): the Rage Talon Fire Tongue 10366 spawn 1068268 stands still in `creature` but is a
# formation member of the walker 1068257: it walked off its spawn with him, the arrival read found it gone and the trash premise
# `hp- 10366 0/` came 0x. A member of a walking leader's formation walks too.
WALKERS |= {mb for mb, ld in _group_members().items() if ld in WALKERS}


def clear_list(foci, radius=40.0, drop=(), skip=()):
    """The trash spawns within `radius` yd (3D) of any focus, the farthest first from the last focus (the last hop leaves One near it)."""
    out = []
    for g, (x, y, z, _w, _m, e) in SPAWN.items():
        if e in NEVER or e in drop or g in skip or g in NOT_THERE:
            continue
        d = min(math.dist((x, y, z), f) for f in foci)
        if d <= radius:
            out.append((math.dist((x, y, z), foci[-1]), g, e))
    out.sort(key=lambda t: (-t[0], t[1]))
    return [(g, e) for _d, g, e in out]

# ================================================================ primitives of the fight cards
def _q(rid, what, a, b, anchor="a"):
    return "%s: %s, in %s+%g..%s+%g" % (rid, what, anchor, a, anchor, b)


def _al(entry, al):
    return al or att(entry)


def Wn(rid, entry, spell, a, b, what, since="p", anchor="a", anc=None, al=None, **kw):
    """A cast window a+a..a+b: `start <spell> by <entry>`, anchored on the first `attack start` of `anc` (or the line `al`) after the mark `since`."""
    mn = kw.pop("mn", 1)
    return T(_al(anc or entry, al), "start %d by %d" % (spell, entry), a, b - a, _q(rid, what, a, b, anchor), since=since, mn=mn, **kw)


def Wa(rid, entry, who, spell, a, b, what, since="p", anchor="a", anc=None, al=None, **kw):
    """An aura window: `aura+ <who> <spell>` (who: `player` or an entry)."""
    mn = kw.pop("mn", 1)
    return T(_al(anc or entry, al), "aura+ %s %d" % (who, spell), a, b - a, _q(rid, what, a, b, anchor), since=since, mn=mn, **kw)


def Wc(rid, entry, text, a, b, what, since="p", anchor="a", anc=None, al=None, **kw):
    """A chat window (a say, a yell, an emote, a whisper)."""
    mn = kw.pop("mn", 1)
    return T(_al(anc or entry, al), text, a, b - a, _q(rid, what, a, b, anchor), since=since, mn=mn, log="chat", **kw)


def Rec(rid, text, a, b, since, what, mx=1):
    """A chance line, recorded: it may come once or not at all (min 0)."""
    return E(text, "chat", after=since, within=b, mn=0, mx=mx, quote="%s: %s (recorded: a chance line, not asserted)" % (rid, what))


def Hs(n, text, quote, log="wire", **kw):
    """A window between a push's marks h<n> and h<n>x."""
    mn = kw.pop("mn", 1)
    return E(text, log, after="h%d" % n, before="h%dx" % n, mn=mn, quote=quote, **kw)


def pull_at(tag, name, entry, hold, checks, text, step="Pull", trash=None, drop=(), first=None, heal_at=(), mids=(), own=None, ranged=None):
    """The pull as a player with the marks p<tag> / a<tag> / pe<tag>; `mids`: [(seconds after the combat start, actions)]; held to a+hold.
    `ranged` (seconds): the pull from where One stands with no walk-in (engage_at_range: the unit comes or a GM hit says once), the melee
    hold starts that many seconds after the combat start (r226 timmy TI2: a walk-in aggroed the guardsman at 8 yd or less)."""
    mk, ma, pe = "p" + tag, "a" + tag, "pe" + tag
    if ranged is not None:
        acts = engage_at_range(name, entry, mk=mk, ma=ma) + [hold_until("trtA", ranged), FACE, MELEE_ON] + reach() + [
            FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)"), SWING_SETTLE, MELEE_OFF]
    else:
        acts = engage_here(name, entry, mk=mk, ma=ma, first=first)
    ev = [(t, heal()) for t in heal_at] + [(t, list(m)) for t, m in mids]
    for t, ac in sorted(ev, key=lambda x: x[0]):
        acts += [hold_until("trtA", t)] + ac
    acts += [hold_until("trtA", hold), mark(pe)]
    chk = [E(first or att(entry), after=mk, before=pe, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % name)]
    if trash:
        chk.append(no_trash(trash, mk, pe, drop, own, entry))
    return Step(step, text, acts, chk + list(checks))


def kills(names, tag="", hold=5):
    """The gated `.die` kills of the named units one after the other (names: [(name, entry)]); marks d<tag> .. de<tag>."""
    acts = [mark("d" + tag)]
    for i, (nm, e) in enumerate(names):
        acts += kill_named(nm, e, hold if i == len(names) - 1 else 1, die=True)
    return acts + [mark("de" + tag)]


def out_at(tag, name, entry, text, checks=(), pre=(), hold=5, step="Death", n=1):
    """A gated GM kill (`.die`) of n living units named `name`; the premise: n deaths between d<tag> and de<tag>."""
    acts = list(pre) + kills([(name, entry)] * n, tag, hold)
    chk = [E("hp- %d 0/" % entry, after="d" + tag, before="de" + tag, mn=n, per_unit=(n > 1), premise=True,
             quote="the gated GM kill landed (FALLBACK); otherwise cannot judge")] + list(checks)
    return Step(step, text, acts, chk)


def list_auras(mk, who, pick_name=None):
    """A GM read of the unit's auras (`.list auras` takes the server's selection): marks `mk`..`mk`e."""
    acts = ([pick_alive(pick_name, every=0.5, mx=8), w(0.5)] if pick_name else []) + [
        mark(mk), say(".list auras", "FALLBACK, a GM read: %s's auras as the server holds them" % who), w(2), mark(mk + "e")]
    return acts


def aura_has(spell, mk, rid, who, what):
    return E("id: %d " % spell, "chat", after=mk, before=mk + "e", mn=1, quote="%s: %s (`.list auras` on %s)" % (rid, what, who))


def pct_lua(tag, unit="target", power=False):
    """One Lua read: the unit's health (or mana) percent as `<tag>=<n>`."""
    f = ("UnitMana(%s)" % repr(unit), "UnitManaMax(%s)" % repr(unit)) if power else ("UnitHealth(%s)" % repr(unit), "UnitHealthMax(%s)" % repr(unit))
    return lua("local m = %s if not m or m < 1 then return '%s=none' end return '%s=' .. math.floor(%s * 100 / m)" % (f[1], tag, tag, f[0]),
               "a client read of the percent (%s)" % tag)


def lo_hi(tag, lo, hi, unit="target", power=False):
    """One Lua read: `<tag>=ok` when the percent is within lo..hi, else `<tag>=out<n>`."""
    f = ("UnitMana(%s)" % repr(unit), "UnitManaMax(%s)" % repr(unit)) if power else ("UnitHealth(%s)" % repr(unit), "UnitHealthMax(%s)" % repr(unit))
    return lua("local m = %s if not m or m < 1 then return '%s=none' end local p = %s * 100 / m "
               "if p >= %g and p <= %g then return '%s=ok' end return '%s=out' .. math.floor(p)" % (f[1], tag, f[0], lo, hi, tag, tag),
               "a client read of the percent against %g..%g (%s)" % (lo, hi, tag))

def tw(entry, spell, p0, span, q, mn=1, **kw):
    return T(att(entry), "start %d by %d" % (spell, entry), p0, span, q, mn=mn, **kw)


def out_kill(name, entry, text, checks=(), pre=(), hold=5, step="Death", die=True):
    """The gated kill after the windows (rejoin, `.die` said only on a living target, the end mark `de`); the premise: the unit died."""
    acts = list(pre) + rejoin(name) + boss_kill(name, entry, hold=hold, die=die) + [MELEE_OFF]
    chk = [E("hp- %d 0/" % entry, after="d", before="de", mn=1, premise=True,
             quote="the gated GM kill landed (FALLBACK); otherwise cannot judge")] + list(checks)
    return Step(step, text, acts, chk)


def push_step(name, entry, pct, n, checks, text, step, wait=3.5, healit=True, also=None, pre=(), mid=(), gate="", entry2=None):
    """A health push to pct % (marks h<n>, h<n>e, h<n>x), One healed before it, melee held while it lands. `pre`: actions after the heal and
    before the unit is picked again; `mid`: actions with the unit picked, just before the push. `gate`: as hp_push's. `entry2`: the entry the
    push's hit may carry on the wire (REVIEW-sh-r226 C1: the transform's UpdateEntry comes in the hit's own packet batch, `hp- 10813`)."""
    a = ([mark("lo%d" % n)] + heal() if healit else []) + list(pre) + rejoin(name) + list(mid) + push_window(name, pct, n, wait=wait, also=also, gate=gate) + [MELEE_OFF]
    c = [E("hp- %d " % entry, any_=(["hp- %d " % entry2] if entry2 else None), after="h%d" % n, before="h%dx" % n, mn=1, premise=True,
           quote="the push landed (a hit on %s); otherwise cannot judge" % name)] + list(checks)
    return Step(step, text, a, c)


def summon(entry, mk="n", where="One's feet", cmd=None, gm=True):
    """A GM summon of an entry with no spawn (SHEET 5.1): the mark `mk`, `.npc summon`, the wire's `seen`. `gm`: One is GM on (the unit
    stands); with GM off a hostile summon at One's feet pulls him at once (the cards that want the pull). Returns (actions, checks)."""
    how = "with GM on" if gm else "with GM off: a hostile summon at One's feet pulls him at once (the card's pull)"
    acts = [mark(mk), say(cmd or ".npc summon %d" % entry,
                          "FALLBACK, setup: %s %d has no spawn in sql/base (SHEET 1.1): summoned at %s %s" % (NM(entry), entry, where, how)), w(3)]
    chk = [E("seen %d hp" % entry, after=mk, within=8, mn=1, premise=True,
             quote="the summon brought %s %d (it has no spawn, SHEET 1.1); otherwise cannot judge" % (NM(entry), entry))]
    return acts, chk


def proof_summoned(name, entry, tag=""):
    """W2 at a summoned unit (the summon's `seen` is its own premise). Returns (actions, checks)."""
    return lab_proof(name, tag), w2_sv(cls(CLASS[entry]), name, tag)



# ---------------------------------------------------------------- places (map 329 unless said)
# the entrances are boxes on map 0 (areatrigger_template): 2216 "Right Entrance" 3392.46 -3396.77 143.07 (22.83 x 8.08 x 34.69),
# 2217 "Left Entrance" 3392.56 -3361.78 142.80 (27.94 x 7.08 x 35.19), 2214 "Back Entrance" a sphere r 10 at 3237.46 -4060.6 112.01
# FD1: the staging points' hops land at the floor + 0.25 (fz). LIVE_STAGE was z 150, 5.5 yd over the road (vmapfloor 144.473, map 0):
# One fell 5.5 yd after every snap, which the FD1 fall rule reads as a free fall; it is brought down to the road.
LIVE_STAGE = (3392.0, -3440.0, 144.5)  # map 0, 43 yd south of 2216 (the SHEET 1.3 staging, walked in from here)
LIVE_TRIG = (3392.46, -3396.77)
LIVE_LAND = (3392.92, -3395.03, 143.135)  # areatrigger_teleport 2216 (X2)
# FD1: UND_STAGE was 3237.46 -4035 118, 103 yd under the terrain (221.28) and no floor under it (85 undermap recalls in 12 runs); 10 yd
# further from the trigger, on the tunnel floor of Stratholme_C.wmo (vmapfloor 108.652, its ceiling 119.86 over it)
UND_STAGE = (3237.46, -4045.0, 108.9)  # map 0, 15.6 yd from 2214's centre (outside its 10 yd radius), in the tunnel to it
UND_TRIG = (3237.46, -4060.6)
UND_LAND = (3590.87, -3643.22, 138.491)  # areatrigger_teleport 2214 (X1)
GATE_KEY = 12382  # the Key to the City: the gauntlet gate's lock 879 opens to it (or to Lockpicking 300)
GATE_NEAR = (3724.8, -3601.5, 142.3)  # 3.5 yd from the gate 49592, on Aurius' side (a22b's spot; the use reach is 5.56 yd)
TRAP_A = (3612.29, -3335.39, 124.08)
TRAP_B = (3919.88, -3547.34, 134.27)
UNF_SPOT = (3712.6, -3429.3, 131.0)
GAUNTLET = (3727.29, -3599.08, 142.22)  # the gate 49592
WILLEY_G = 54433
DATH_G = 52149
GUARD_G = 54070
BARTH_G = 54237
ANAS_G = 54238
NERU_G = 54239
MALE_G = 54240
BARON_G = 54241
AURIUS_G = 53297
BOXES = (47277, 47276, 45220)  # the postboxes b1..b3 (SHEET 1.2)
BOX_AT = {47277: (3473.59, -3294.16), 47276: (3564.92, -3353.24), 45220: (3690.03, -3405.43), 47273: (3651.28, -3165.66),
          47274: (3659.79, -3476.73), 47275: (3639.65, -3641.33)}
BOX_Z = {47277: 132.052, 47276: 130.67, 45220: 132.838}  # the postboxes' z (sql/base tw_world_gameobject)
CRATE_G = 399000
CRATE_AT = (3729.11, -3450.53)
CRYSTALS = (53955, 53968, 53963)  # c1 (3847.6 -3748.5), c2 (3838.9 -3500.0), c3 (4057.6 -3666.0)
ABOMS = None  # filled below: the 13 abominations (Bile Spewer 10416 x 4, Venom Belcher 10417 x 9)


def sp(g):
    return SPAWN[g][:3]


def unit_at(guid):
    """(guid, entry, name, x, y, z) of a spawn."""
    x, y, z, _w, _m, e = SPAWN[guid]
    return (guid, e, TRASH_NAME[e], x, y, z)


def NM(entry):
    return TRASH_NAME[entry]


ABOMS = sorted(g for g, v in SPAWN.items() if v[5] in (10416, 10417))
assert len(ABOMS) == 13, ABOMS
# the acolytes kept by each crystal (within 50 yd of it on the map, CR1): {crystal guid: [acolyte guids]}. r219: 2D, not 3D -- the
# crystals stand on their ziggurats' tops (z 183-196) and the acolytes in the square below (z 132-148), so a 3D 50 yd listed one acolyte
# of crystal 1's five (53268-53272) and the four others aggroed at GM off (the crystals card's abort, ramstein CR3).
ACOLYTES = {c: sorted(g for g, v in SPAWN.items() if v[5] == 10399 and math.hypot(v[0] - sp(c)[0], v[1] - sp(c)[1]) <= 50.0
                      and g not in NOT_THERE) for c in CRYSTALS}


def citizen_near(x, y, entries=(10384, 10385)):
    best = None
    for g, v in SPAWN.items():
        if v[5] in entries:
            d = math.hypot(v[0] - x, v[1] - y)
            if best is None or d < best[0]:
                best = (d, g)
    return best[1]


CIT_W2 = 52613  # the Ghostly Citizen at 3471.3 -3363.8, 80 yd from the Live landing and on the way east: the W2 unit of the Live-side event cards


# ---------------------------------------------------------------- the trash clear (SHEET 5.1 table): CLEAR[key] = [(guid, entry)]
CLEAR, CLEAR_WHERE = {}, {}


# r220 (FD1): 136.54 was 0.006 yd under the hall's floor (vmapfloor 136.5456, Stratholme_B.wmo) and the hop fell through in st-attunement
# and st-balnazzar (22 yd falls, r219); the stand is the floor + 0.25
ATT_STAND = (3420.36, -3076.07, 136.80)  # the attunement's stand, 34 yd from Dathrohan in his hall


def mk_clear(key, lst, where):
    """r219: a spawn a live instance does not have (NOT_THERE: disabled, an event's) is never listed, whatever built the list."""
    CLEAR[key] = [(g, e) for g, e in lst if g not in NOT_THERE]
    CLEAR_WHERE[key] = where


def near_spawns(x, y, r, entries=None):
    return [(g, v[5]) for g, v in sorted(SPAWN.items()) if math.hypot(v[0] - x, v[1] - y) <= r and (entries is None or v[5] in entries)
            and v[5] not in NEVER]


# r219: the riflemen's street west of the yard (10421 / 10423 at 3527-3534 -2960..-2970, 50 yd from Willey) joined both pulls 8 s in on
# both modes; it is also where the Range / Chase steps stand (WIL_P15, WIL_P35), so it is cleared to 30 yd.
WIL_P15 = (3561.5, -2946.1, 125.1)  # 15 yd from Willey toward the riflemen's street
WIL_P35 = (3545.3, -2957.9, 125.0)  # 35 yd from him on the same line
_wil = clear_list([sp(WILLEY_G)], 40.0, skip={WILLEY_G})
mk_clear("willey", _wil + [x for x in clear_list([(3537.0, -2964.0, 125.0), WIL_P35], 30.0, skip={WILLEY_G}) if x not in _wil] + [(54205, 10424)],
         "Cannon Master Willey 54433 (3573.6 -2937.3) and the riflemen's street to 30 yd of 3537 -2964")
mk_clear("timmy", clear_list([sp(GUARD_G), (3614.7, -3187.64, 131.41)], 40.0, skip={GUARD_G}), "the guardsman 54070 and Timmy's spot 3614.7 -3187.6")
_hall = clear_list([sp(DATH_G)], 40.0, skip={DATH_G})
_skel = [(g, e) for g, e in near_spawns(3553.0, -3070.0, 12.0) if (g, e) not in _hall]
# Review r219: the five skeletons at 3551-3555 -3070 (52135 group) are DISABLED (command 91 at the Scarlet group 54231's death), so mk_clear
# drops them; the where text names what is left there.
assert [g for g, _e in _skel if g not in NOT_THERE] == [54219], _skel
mk_clear("balnazzar", _skel + _hall, "Dathrohan 52149 (3413.6 -3042.0) and the Crimson Gallant 54219 at the skeletons' spot 3551-3555 -3070")
mk_clear("attunement", clear_list([ATT_STAND], 40.0, skip={DATH_G}),
         "the attunement's stand 3420.4 -3076.1, 34 yd from Dathrohan (the Fallen Spirits' spawn ring is the hall)")
mk_clear("postmaster", clear_list([(BOX_AT[47277] + (130.0,)), (BOX_AT[47276] + (130.0,)), (BOX_AT[45220] + (130.0,))], 40.0, skip={CIT_W2}),
         "the boxes 47277, 47276 and 45220")
mk_clear("unforgiven", clear_list([UNF_SPOT], 40.0, skip={CIT_W2}), "the Unforgiven's spot 3712.6 -3429.3")
mk_clear("trapA", clear_list([TRAP_A], 40.0, skip={CIT_W2}), "trap A 3612.3 -3335.4")
mk_clear("trapB", clear_list([TRAP_B], 40.0), "trap B 3919.9 -3547.3")
# r226 (i2 citizens): the Plague Ghoul 53676 (10405, a waypoint walker, 92 yd from the citizen) attacked at the Dance step's `.gm off`
# r294 (st-r294-reds-20261108.md, both worlds of w1 / w2-20261108-200817): the Eye of Naxxramas 1173098 (10411, a walker from 3480.0 -3306.2,
# 58 yd from the citizen) saw One in the Haunting step and summoned two Rockwing Gargoyles 10408 (Summon Rockwing Gargoyles 16381, w2 hit
# 20:18:59.986, again 20:20:43.186); their melee hit One in the Blaster's window (w2 20:20:40.952 `hp- player`, CZ6 / CZ7 `nelze`). It goes in
# the clear as the walker ghoul.
mk_clear("citizens", clear_list([(3471.3, -3363.83, 137.35)], 40.0, drop=(10384, 10385, 11122)) + [(53676, 10405), (1173098, 10411)],
         "the Ghostly Citizen near 3471.3 -3363.8, the Plague Ghoul 53676 (3544.6 -3418.9, a walker) and the Eye of Naxxramas 1173098 (3480.0 -3306.2, a walker)")
mk_clear("crates", clear_list([(CRATE_AT[0], CRATE_AT[1], 131.0)], 40.0, skip={CIT_W2}), "crate 399000 at 3729.1 -3450.5")
mk_clear("atiesh", clear_list([(BOX_AT[47277][0], BOX_AT[47277][1], 130.0)], 40.0, skip={CIT_W2}), "the street at the postbox 47277 (3473.6 -3294.2)")
mk_clear("barthilas", clear_list([sp(BARTH_G)], 40.0, skip={BARTH_G, AURIUS_G}), "Barthilas 54237 (3663.2 -3619.1)")
# r226 (i2, w1 anastari): the gargoyle 53803 (10408, ALT 10409, a walker at 3824.2 -3617.3, 103 yd from Anastari) joined the fight
mk_clear("anastari", clear_list([sp(ANAS_G)], 40.0, skip={ANAS_G}) + [(53803, 10408), (53799, 10408), (53793, 10408)],
         "Anastari 54238 (3855.3 -3715.8) and the gargoyle 53803 (3824.2 -3617.3, a walker)")
mk_clear("nerubenkan", clear_list([sp(NERU_G)], 40.0, skip={NERU_G}), "Nerub'enkan 54239 (3855.0 -3528.8)")

# r219 (balnazzar, anastari on i2 and w1): Two was summoned to One 4 yd from the boss, the boss took Two before the Pull's mark and the
# wait for his attack start on One timed out. The cards with Two bring him in at a stand 30-45 yd from the boss (a standing spawn's spot
# on the boss's floor, |dz| < 6), and the trash within 25 yd of that stand joins the clear; the pull walks One in from there.
STAND = {}


def mk_stand(key, boss, pts=(), lo=30.0, hi=45.0, r=25.0):
    """The stand: a standing spawn's spot (hop `.go creature`), or one of the card's own points `pts` (hop `.go xyz`), 30-45 yd from
    the boss on its floor; the fewest new clears first, then the nearest to 37 yd."""
    bx, by, bz = sp(boss)
    have = {g for g, _e in CLEAR[key]}

    def extra(at):
        return [(x, e) for x, e in clear_list([at], r, skip={boss}) if x not in have]

    cand = [(sp(g), ".go creature %d" % g, "spawn %d's spot" % g) for g, v in sorted(SPAWN.items())
            if g not in NOT_THERE and g not in WALKERS and v[5] not in NEVER]
    cand += [(tuple(pt), gxyz(pt[0], pt[1], pt[2], "the stand %s" % key), "the point %g %g" % tuple(pt[:2])) for pt in pts]
    cand = [c for c in cand if abs(c[0][2] - bz) < 6 and lo <= math.hypot(c[0][0] - bx, c[0][1] - by) <= hi]
    if not cand:
        raise SystemExit("mk_stand(%s): no stand %g-%g yd from %d on its floor" % (key, lo, hi, boss))
    best = min(cand, key=lambda c: (len(extra(c[0])), abs(math.hypot(c[0][0] - bx, c[0][1] - by) - 37.0), c[1]))
    at, hop_cmd, what = best
    CLEAR[key] = CLEAR[key] + extra(at)
    CLEAR_WHERE[key] += ", and the stand for Two (%s, %.0f yd from the boss)" % (what, math.hypot(at[0] - bx, at[1] - by))
    STAND[key] = (at, hop_cmd, what)


mk_stand("balnazzar", DATH_G, pts=[ATT_STAND])
mk_stand("anastari", ANAS_G, r=35.0)  # r226: 25 -> 35 yd round the stand (the gargoyle and the cadavers joined at the Pull)
mk_clear("maleki", clear_list([sp(MALE_G)], 40.0, skip={MALE_G}), "Maleki 54240 (4035.8 -3647.8)")
mk_clear("square", clear_list([(4040.0, -3400.0, 117.0)], 55.0), "the slaughter square (4040 -3400)")
mk_clear("gate", clear_list([sp(AURIUS_G), sp(BARTH_G), GATE_NEAR], 40.0, skip={BARTH_G, AURIUS_G}),
         "Aurius 53297, Barthilas 54237 and the gauntlet gate's near side 3724.8 -3601.5 (the entrance street)")
# the gate's near side alone (the Undead-side cards' way east): its cadavers and skeletons 10381 / 10382 / 10390 / 10391 stand 8.8-43.6 yd
# west of GATE_NEAR, all outside the gate (no hop passes it); a22b's GM-off click failed on them (their hits broke the Opening 3366)
mk_clear("gatenear", clear_list([GATE_NEAR], 40.0, skip={BARTH_G, AURIUS_G}), "the gauntlet gate's near side 3724.8 -3601.5")


# ---------------------------------------------------------------- the way in
def stage_out(side, tag=""):
    """Onto map 0 at the staging point of the side's trigger, the unbind from outside (a fresh instance), the marks out, in."""
    st = LIVE_STAGE if side == "live" else UND_STAGE
    acts = [say(gxyz(st[0], st[1], st[2], "the %s staging point" % side, m=0), "FALLBACK, setup: onto Eastern Plaguelands at the staging point of the %s entrance, outside its trigger "
                "(SHEET 1.3; the trigger is a box on map 0)" % ("Right (2216)" if side == "live" else "Back (2214)")), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk="out" + tag),
            say(UNBIND, "from outside: the next entry is a new instance"),
            wait_for("chat", "instances unbound: ", 10),
            mark("in" + tag)]
    chk = [E("instances unbound: ", "chat", after="out" + tag, within=12, mn=1, premise=True,
             quote="the unbind answered from outside Stratholme: the entry is a new instance; otherwise the card cannot judge")]
    return acts, chk


def walk_in(side, mk="s", tag=""):
    """The walk into the trigger (the mark `s` before it), then X2 / X1: the map and the place the trigger put One at."""
    trig, land = (LIVE_TRIG, LIVE_LAND) if side == "live" else (UND_TRIG, UND_LAND)
    nm = "2216, the Right Entrance" if side == "live" else "2214, the Back Entrance"
    xr = "X2" if side == "live" else "X1"
    mk, acts = mk + tag, None
    acts = [mark(mk), walk_to(trig[0], trig[1], "a player's walk into the area trigger %s" % nm), w(3),
            lua("if not IsInInstance() then SendChatMessage('%s', 'SAY') return 'in=hop' end return 'in=walked'"
                % gxyz(land[0], land[1], land[2], "the %s landing" % side),
                FALL_HOP % "the walk did not enter the trigger %s (the card is not about the walk): the trigger's own target" % nm),
            until("return IsInInstance() and true or false", every=1, mx=30), w(5),
            mark("gp0" + tag), say(".gps", "FALLBACK, a GM read: the map the entrance put One on"), wait_for("chat", "Map: ", 20, after="gp0" + tag), w(0.5)]
    chk = [E("Map: 329 (", "chat", after="gp0" + tag, within=22, mn=1, premise=True,
             quote="%s: the way in takes One into map 329; otherwise the card cannot judge" % xr),
           E("X: %s" % ("3392.9" if side == "live" else "3590.87"), "chat", after="gp0" + tag, within=22, mn=1,
             quote="%s: and puts him at the trigger's target %g %g %g (`areatrigger_teleport` %s)" % (xr, land[0], land[1], land[2], "2216" if side == "live" else "2214")),
           E("Y: %s" % ("-3395.03" if side == "live" else "-3643.2"), "chat", after="gp0" + tag, within=22, mn=1,
             quote="%s: Y %g (the float32 prints it longer)" % (xr, land[1]))]
    return acts, chk


def enter(side, tag=""):
    a1, c1 = stage_out(side, tag)
    a2, c2 = walk_in(side, "s", tag)
    return a1 + a2, c1 + c2


ROUTE_CAP = 140.0  # yd: a leg with no street chain may still be one walk when it is this short (the walk's cap is 150 yd)


def legs(a, b):
    """The points after a up to b: b alone within CHAIN_EDGE, else the street chain's points (street_chain) and b. Each is
    (x, y, intended z, what)."""
    end = [(b[0], b[1], b[2], "")]
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    if d <= CHAIN_EDGE:
        return end
    ch = street_chain(a, b)
    if ch is None:
        if d <= ROUTE_CAP:
            return end
        _floor_fail("no street chain from %g %g to %g %g (%.0f yd)" % (a[0], a[1], b[0], b[1], d))
    return [(x, y, z, ", spawn %d's spot" % g) for (x, y, z, g) in ch] + end


def route(start, wps, tag="r", tol=14.0, why="the street"):
    """A walk along `wps` by legs (legs(): the street chain past CHAIN_EDGE): walk_to, a `.gps` read, and a marked FALLBACK hop to the
    leg's floor + 0.25 only if the walk did not reach."""
    acts, cur, k = [], start, 0
    for wp in wps:
        for (x, y, z, what) in legs(cur, wp):
            k += 1
            acts += go_to("%s%d" % (tag, k), x, y, gxyz(x, y, z, "%s, leg %d" % (why, k)), tol, "%s, leg %d (%g %g%s)" % (why, k, x, y, what))
        cur = wp
    return acts


def near(mk, r=30):
    """A GM read of every creature within r yd of One: a `.gps` barrier, then the end mark `<mk>e`."""
    return [mark(mk), say(".npc near %d" % r, "FALLBACK, a GM read: every creature within %d yd of One" % r), w(2)] + barrier(mk + "b") + [mark(mk + "e")]


def near_chk(mk, entries, mn, mx, quote):
    """The `.npc near` lines of `entries` (one line each) counted between mk and mk+e; the `.gps` reply is the barrier and the live log."""
    es = ["entry %d," % e for e in entries]
    return [E("X: ", "chat", after=mk, before=mk + "e", mn=1, premise=True,
              quote="a `.gps` reply follows the `.npc near` read (the chat log is alive in the window, so a missing line is read, not assumed)"),
            E(es[0], "chat", any_=es[1:] or None, after=mk, before=mk + "e", mn=mn, mx=mx, quote=quote)]


def gobj(guid, mk, state, text, premise=False):
    """A `.gobject info` read (mark mk, the reply waited for) and its check: (actions, [check])."""
    return door_read(guid, mk), [door_check(mk, state, text, premise=premise)]


def st_head(god_off=False):
    return head(god_off)


# r226 (crystals Setup, FD1): crystal 1 (53955) hovers at z 195.8 over its ziggurat (floor 148.066, vmapfloor): `.go creature` was a drop onto the floor.
# The hop is the point at its foot, the floor + 0.25 (gxyz).
HOP_AT = {53955: (3847.58, -3748.46, 148.3)}


def gm_evade(mk="e", wait=8):
    """The evade of a fight: One a GM again, the unit loses its target (SHEET 5.1)."""
    return [mark(mk), say(".gm on", "FALLBACK: a GM-mode player is no target: the unit evades (the evades of SHEET 5.1 are made by GM on)"), w(wait)]


# ================================================================ the clear first, then one hop to the subject
# The owner, 2026-11-08: a card tests only its own thing; its Setup is the shortest legal way to the subject. The shared helpers are
# test-cases/_common/setup_clear.py (bound to this generator by K): the trash goes first, from outside (the server's `{ clear }` or a
# GM-off `.aoedamage` sweep), then one teleport next to the subject with the same-level premise (`same-level ok dz=<dz> d=<d>`). Batch 2
# (tc/st-setup-2) moved the last cards off the old way (the street walk, Barthilas, the gauntlet gate, a hop and a `.die` per trash spawn,
# the hop-again retry), and its helpers are gone.
BOSS_GS = (WILLEY_G, DATH_G, BARTH_G, ANAS_G, NERU_G, MALE_G, BARON_G, AURIUS_G)


def _paths():
    """The waypoint paths of `sql/base` creature_movement: {guid: [(x, y, z)]} in point order."""
    out = {}
    for g, pt, x, y, z in _base_rows("creature_movement", r"\((\d+),(\d+),(-?[\d.]+),(-?[\d.]+),(-?[\d.]+),"):
        out.setdefault(int(g), []).append((int(pt), (float(x), float(y), float(z))))
    return {g: [p for _n, p in sorted(v)] for g, v in out.items() if g in SPAWN}


PATHS = _paths()


def boss_never(at, r, but=(), keep=6.0):
    """The bosses a sweep round `at` must not reach: the clear keeps a boss by itself, `.aoedamage` does not."""
    return [("%s %d" % (NM(SPAWN[g][5]), g), sp(g), keep) for g in BOSS_GS if g not in but and SC.d3(at, sp(g)) < r + 60.0]


def must_of(key, drop=()):
    """The units of CLEAR[key] as sweep targets (name, (x, y, z), slack): a still or wandering spawn at its spawn with its wander distance
    + 1.5 yd; a waypoint walker (movement type 2) at every 2 yd of its path (creature_movement) with 6 yd."""
    out = []
    for g, _e in CLEAR[key]:
        if g in drop:
            continue
        x, y, z, wd, mt, _e2 = SPAWN[g]
        if mt == 2:
            if g not in PATHS:
                raise SystemExit("must_of(%s): the walker %d has no creature_movement path" % (key, g))
            pts = PATHS[g]
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                n = max(1, int(SC.d3(a, b) / 2.0))
                out += [("%d path %d.%d" % (g, i, j), tuple(a[q] + (b[q] - a[q]) * j / n for q in range(3)), 6.0) for j in range(n + 1)]
        else:
            out.append(("%d" % g, (x, y, z), wd + 1.5))
    return out


def clears_of(key, circles, why, drop=(), never=()):
    """The server's clear over CLEAR[key] (but `drop`) by `circles` [((x, y, z), r)]: each unit is taken whole by one circle, every
    `never` stays out of all of them (setup_clear.split_cover / check_reach). Returns [(actions, checks)] for SC.setup."""
    parts = SC.split_cover("clear %s" % key, circles, must_of(key, drop))
    return [SC.clear_area(K, at, r, "%s%d" % (key[:2], i + 1), why, must=mu, never=never) for i, ((at, r), mu) in enumerate(zip(circles, parts))]


def stand_hop(key):
    """One (GM on) to the card's stand for Two (mk_stand) by its one hop: Two is summoned there, out of the boss's reach."""
    at, hop_cmd, what = STAND[key]
    return [say(hop_cmd, "FALLBACK, setup: One to the stand for Two, %s, %.0f yd from the boss (one hop, no walk)"
                % (what, math.hypot(at[0] - sp(STAND_BOSS[key])[0], at[1] - sp(STAND_BOSS[key])[1]))), w(4)]


STAND_BOSS = {"balnazzar": DATH_G, "anastari": ANAS_G}
TWO_SETUP_WHY = ("the Setup's waits are the way in (a new instance: the unbind from outside and the walk into the trigger, X%s measured, about 20 s) "
                 "and the companion bot's logout and login round the clear (r219: a grouped online bot follows the player in and fights its trash; about 25 s); "
                 "what it does for the subject is %s and one hop. The fight's own time is in `until` holds the lint counts at 0 (the card's est is %d s)")
# cg_cards (Crescent Grove, the bot's own `+stay`): Two stays where he stands until the pull, then runs in by the bot's own path (navmesh)
# and attacks One's target. `+stay` is saved with the bot: the pull says `-stay` first (a run stopped before it leaves it: by hand).
TWO_STAY = [say(".bot strategy +stay Two", "FALLBACK, setup: Two stays at the stand, out of the boss's aggro, until the pull"), w(2)]
TWO_IN = [say(".bot strategy -stay Two", "FALLBACK: Two follows again (`+stay` is saved with the bot)"), w(0.5),
          say(".bot attack Two", "the player's own bot command: Two runs in by his own path and attacks One's target")]


def subject_setup(text, side, guid, clears, companion=None, after=(), after_chk=(), back=True, god_off=False):
    """The Setup in the owner’s order: head, [Two off], the way in by the side's trigger (X1 / X2, a new instance), the clears
    (setup_clear.clear_area / aoe_at, from outside), [`companion` = the stand key: One to the stand, Two back there and `+stay`], then
    one `.go creature` to the boss and the same-level premise (setup_clear.at_subject), W2 there, [the step back]. `after`: reads after."""
    acts, chk = st_head(god_off)
    if companion:
        acts += TWO_OFF
    a, c = enter(side)
    acts += a
    chk += c
    between = []
    if companion:
        wa, wc = with_two()
        between.append((stand_hop(companion) + wa + TWO_STAY, wc))
    u = unit_at(guid)
    subj = SC.at_subject(K, ".go creature %d" % guid, FALL_HOP % ("the one teleport to %s %d, on his own level (the clears are done)" % (u[2], guid)),
                         "u", spot=sp(guid), what=u[2])
    a, c = SC.setup(clears, subj, between)
    acts += a
    chk += c
    pa, pc = proof_unit(u[2], u[1], cls(CLASS[u[1]]))
    acts += pa + (back_off(u[2]) if back else []) + list(after)
    chk += pc + list(after_chk)
    return setup_step(text, acts, chk)


# ---------------------------------------------------------------- batch 2: the clear by circles, the one hop to a spot
# The units no clear circle may reach: the crystals' acolytes 10399 and the crystals 10415 (CR1-CR3, the ports RA1 needs) and the 13
# abominations 10416 / 10417 (RA4's count). DoClear (`ServerTraceTest.cpp`, fork/1181dev) keeps the bosses and what is grouped with,
# linked to or summoned by a boss by itself; it does not keep these (they are no boss's), so the circles keep them out.
PROTECT = (10399, 10415, 10416, 10417)
GROUPS = _group_members()


def group_of(g):
    """The creature_groups formation of a spawn (its leader and every member), or the spawn alone."""
    ld = GROUPS.get(g, g)
    return {ld} | {m for m, l in GROUPS.items() if l == ld}


def protect_never(extra=()):
    return [("%s %d" % (NM(v[5]), g), sp(g), v[3] + 1.0) for g, v in sorted(SPAWN.items()) if v[5] in PROTECT and g not in NOT_THERE] + list(extra)


def cover_clears(key, why, tag=None, drop=(), keep=(), r_max=60):
    """The server's clear over CLEAR[key] (but `drop` and `keep`) by the fewest circles (setup_clear.aoe_cover, r <= r_max, 4 yd off every
    PROTECT unit and every `keep` spawn, its wander + 3). DoClear despawns a free unit's whole free formation, members outside r too, so no
    spawn within a circle may share a formation with a kept or PROTECT unit (a generator error). Returns [(actions, checks)] for SC.setup."""
    tag = tag or key[:2]
    mu = must_of(key, set(drop) | set(keep))
    never = protect_never([("kept %d" % g, sp(g), SPAWN[g][3] + 3.0) for g in keep])
    spots = SC.aoe_cover("clear %s" % key, mu, never, r_max, margin=4.0)
    out = []
    for i, (at, r, names) in enumerate(spots, 1):
        for g, v in SPAWN.items():
            if g in NOT_THERE or SC.d3(at, v[:3]) > r:
                continue
            bad = [m for m in group_of(g) if m in keep or SPAWN[m][5] in PROTECT]
            if bad:
                raise SystemExit("clear %s circle %d: spawn %d within r %d shares a formation with %s" % (key, i, g, r, bad))
        out.append(SC.clear_area(K, at, r, "%s%d" % (tag, i), why, must=[u for u in mu if u[0] in names], never=never))
    return out


def w2_citizen(at):
    """W2 for a card whose subject has no module unit of its own (an event): the AI class of the Ghostly / Spectral Citizen nearest
    `at` (mobs_spectral_ghostly_citizen), read where One stands after the one hop (no hop of its own; the clear keeps the citizens:
    faction 7 is not hostile to players, DoClear despawns only hostile units)."""
    c = citizen_near(at[0], at[1])
    e = SPAWN[c][5]
    return proof_unit(NM(e), e, cls(CLASS[e]))


def spot_setup(text, side, clears, hop_at, hop_why, spot, what, d_max=15.0, w2=None, after=(), after_chk=(), between=(), god_off=False,
               two_off=False):
    """The Setup of a card whose subject is a place (an event's spot, a box, a trap): head, the way in (a new instance), the clears, one
    `.go xyz` to `hop_at` (its floor + 0.25) and the same-level premise against `spot`, [W2], `after`. The hop is checked here: on the
    spot's level (|dz| < 3) within d_max yd. `two_off`: Two leaves the group and logs out before the way in (TWO_OFF; the card brings
    him back in `after`, with_two)."""
    hz = fz(hop_at[0], hop_at[1], hop_at[2], what)
    if abs(hz - spot[2]) >= SC.DZ_MAX or SC.d2(hop_at, spot) > d_max:
        raise SystemExit("spot_setup(%s): the hop %g %g %g is not on %s's level within %g yd" % (what, hop_at[0], hop_at[1], hz, what, d_max))
    acts, chk = st_head(god_off)
    if two_off:
        acts += TWO_OFF
    a, c = enter(side)
    acts += a
    chk += c
    subj = SC.at_subject(K, gxyz(hop_at[0], hop_at[1], hop_at[2], what), "FALLBACK, setup: %s (one teleport, the clears are done)" % hop_why,
                         "u", spot=spot, d_max=d_max, what=what)
    a, c = SC.setup(clears, subj, between)
    acts += a
    chk += c
    if w2:
        acts += w2[0]
        chk += w2[1]
    return setup_step(text, acts + list(after), chk + list(after_chk))


# ================================================================ helpers of the Stratholme cards
def proof_unit(name, entry, classes, tag=""):
    acts = lab_proof(name, tag)
    chk = w2_sv(classes, name, tag)
    chk.append(E("seen %d hp" % entry, after="in", before="su", mn=1, premise=True,
                 quote="a new instance: the wire's first look at %s; otherwise cannot judge" % name))
    return acts, chk


def stage_marks(side, tag=""):
    return enter(side, tag)


def to_point(tag, x, y, z, why, hop=None, tol=12.0):
    """A walk to a point with the marked hop fallback (`.go xyz`, or the given command)."""
    return go_to(tag, x, y, hop or gxyz(x, y, z, why), tol, why)


GATE_WHY = ("a player clicks the Gauntlet Gate 49592 with the Key to the City, GM off: the key's Opening 3366 (5 s) opens it, `inst:280-283` "
            "locks it at create; the gate's near side is cleared first (a22b, i3-20261025-092456: with GM off the gate's cadavers pulled One and "
            "their hits broke the Opening, `cast failed 3366`; a GM click is what lint's gm-target refuses)")


def gate_key():
    """The Key to the City in One's bags (player setup, a22b): self-pick, `.additem 12382`."""
    return [SELF_PICK, w(0.5), say(".additem %d" % GATE_KEY, "FALLBACK, setup: the Key to the City %d: the gauntlet gate (lock 879) is "
                                                          "GO_FLAG_LOCKED at create and opens to the key only; without it the client greys "
                                                          "the gate at any range (a22b, i1-20261025-085640)" % GATE_KEY), w(1)]


def gate_hop():
    """GM on, one hop to the gate's near side, 3.5 yd from 49592 (a22b's spot; the use reach is 5.56 yd: i1-20261025-085640 failed from
    5.9 yd). The near side's trash went to the Setup's clear (`gate`), so the old walk from Aurius is one hop."""
    return gm_on() + [say(gxyz(GATE_NEAR[0], GATE_NEAR[1], GATE_NEAR[2], "GATE_NEAR"),
                          "FALLBACK, setup: One to the gate's near side, 3.5 yd from the gauntlet gate 49592 (one hop, the near side cleared in the Setup)"), w(3)]


def sweep(entry, n, why, tabs=2):
    """r237 (i2 postmaster): n gated `.die` kills of the living units of `entry` in sight (a GM `.die`, said: setup, never a fight); a pick that
    finds none gives up in `tabs` ticks."""
    acts = [lua("return 'sweep %d %s'" % (entry, why))]
    for _ in range(n):
        acts += kill_named(NM(entry), entry, 0.5, die=True, once=True, tabs=tabs)
    return acts


def pose(rid, name, tag, secs, lim, yes, what, between=()):
    """WI8 / MA4: the unit's own `.gps` twice, `secs` s apart, moved over `lim` yd (yes) or not. `between`: actions that run after the
    first snap and before the wait (r226 WI8 m2: the snap is taken before One's walk, not after the unit has already closed)."""
    acts = [pick_alive(name, every=0.5, mx=8), w(0.5)] + gps_unit(tag + "0") + [lua("return trtsnap()")] + list(between) + [w(secs)] + gps_unit(tag + "1") + [
        lua("return trtmoved('%s', %g)" % (tag, lim)), mark(tag + "x")]
    chk = [E("%s moved=%s" % (tag, "yes" if yes else "no"), "lua", after=tag + "1", before=tag + "x", mn=1,
             quote="%s: %s (the unit's `.gps` %g s apart, %g yd)" % (rid, what, secs, lim))]
    return acts, chk


def engage_at_range(name, entry, mk="p", ma="a"):
    """The pull from where One stands, with no melee hold (a ranged boss's range): the mark `mk` before `.gm off`, the pick, a face, the
    walk-in grace loop and the GM-hit fallback (pull_loops), the attack start waited for, the mark `ma` and the clock trtA."""
    return [mark(mk), CS_ARM] + list(GM_OFF) + [pick_alive(name), w(0.5), FACE] + pull_loops() + [
        wait_for("wire", att(entry), 10, after=mk), mark(ma), CS_STAMP]


def range_read(tag):
    """The selected unit's range from One: `rng<tag>=out11|in11 in30|out30` (CheckInteractDistance 2 = 11.1 yd, 4 = 30 yd)."""
    return lua("return 'rng%s=' .. ((not CheckInteractDistance('target', 2)) and 'out11' or 'in11') .. ((CheckInteractDistance('target', 4) and ' in30') or ' out30')" % tag)


def back_to(name, yards, tag):
    """One steps back from the selected unit by `yards` (the host moves 8 yd a step); the range is read back: beyond 11.1 yd, within 30 yd."""
    acts = [pick_alive(name, every=0.5, mx=8)]
    left = yards
    while left > 0:
        acts.append(A({"step_back": min(left, 8)}, "a player's step back from the unit"))
        left -= 8
    acts += [w(1), range_read(tag)]
    return acts


def one_reads(tag):
    """The threat list of the selected unit, read into TRTV (the old ac10 / a22a pattern: `.list threat`, one line per player)."""
    return [lua("if not TRTQ then TRTQ = CreateFrame('Frame') TRTQ:RegisterEvent('CHAT_MSG_SYSTEM') TRTQ:SetScript('OnEvent', function() local m = arg1 or '' "
                "if string.find(m, '^Threat list for') then TRTV = {} return end local _, _, v, n = string.find(m, '^%s*([%d%.e%+%-]+) %- Player (%a+) %(') "
                "if n then v = tonumber(v) if v then TRTV[n] = v end end end) end return 'th armed'"),
            mark(tag), say(".list threat", "FALLBACK, a GM read: the selected unit's threat list (one line a player)"), w(1.5),
            lua("return '%s one=' .. tostring(TRTV and TRTV['One']) .. ' two=' .. tostring(TRTV and TRTV['Two'])" % tag), mark(tag + "e")]


def hp_two(pct, mk0, mk1):
    """Two's health pushed to pct % by one sized GM hit (the party unit's read), the selection on Two."""
    return [pick_two(), w(0.5)] + hp_push("Two", pct, mk0, mk1)


def step_with(st, extra_actions=(), extra_checks=()):
    st.actions += list(extra_actions)
    st.checks += list(extra_checks)
    return st


def use_note(txt):
    return txt


# ================================================================ the Live-side cards
def H(measures, reds, extra=""):
    return [measures + ((" " + extra) if extra else ""), reds, WORLD_TXT, ROWS_PENDING]


def dr(guid, mk, state, rid, what, within=3):
    """A door read and its check: (actions, [check])."""
    return door_read(guid, mk), [door_check(mk, state, "%s: %s (`.gobject info %d`)" % (rid, what, guid), within=within)]


def nc(mk, entries, mn, mx, quote):
    """A `.npc near` read's checks (the premise and the count)."""
    return near_chk(mk, entries, mn, mx, quote)


def tyell(yell, p0, span, text, quote, since="tt0", log="wire"):
    """A window p0 s after a chat line (the yell): anchored on the chat log."""
    return E(text, log, after=since, anchor=yell, anchor_log="chat", plus=p0, within=span, mn=1, quote=quote)


def card_willey():
    n = NM(10997)
    # r226 (i2 WI10, also r219 i3): the Scarlet Cannon 176216 is a goober with lock 1039 (Lock.dbc type 1), which needs the key item 12973
    # Scarlet Cannonball; the click was `Acted(Interact)` with no cast. The key is player setup, said.
    ckey = [SELF_PICK, w(0.5), say(".additem 12973", "FALLBACK, setup: the Scarlet Cannonball 12973, the key of the cannon 176216's lock 1039"), w(1)]
    cl = cover_clears("willey", "Willey's yard and the riflemen's street (CLEAR willey)")
    setup = subject_setup("Setup: a new Stratholme instance, the Right Entrance (2216), the server's clear of Willey's yard and the riflemen's street, "
                          "one hop to Willey on his level (W2 at him), the cannon's key 12973 in the bags", "live", WILLEY_G, cl, after=ckey)
    a0, c0 = dr(24059, "w1", 0, "WI1", "Willey's gate 24059 is open before the fight (`wil:114-131` / 1099701, `rows:332`)")
    s1 = Step("Gate", "Willey's gate 24059 is open before the fight (WI1)", a0, c0)
    a2, c2 = dr(24059, "w2", 1, "WI2", "the gate 24059 is shut 3 s after the aggro (`wil:125-131` / 1099703, `rows:334`)")
    n1, n2 = nc("rf1", [11054], 3, 3, "WI9: three riflemen 11054 at a+7 (`wil:187-242` / 1099714, `rows:342`)"), nc("rf2", [11054], 6, 6, "WI9: six at a+17")
    chk = [Wn("WI5", 10997, 15615, 4, 11, "Pummel 15615 at 5-10 s (`wil:122`, `wil:168-174` / 1099711, `rows:336`)"),
           Wn("WI6", 10997, 10101, 14, 21, "Knock Away 10101 at 15-20 s (`wil:121`, `wil:177-183` / 1099712, `rows:337`)"),
           # round A (i1-20261108-164951): Shoot 20463 is 5-30 yd (SpellRange 54), so it lands only once Knock Away has thrown One out of
           # melee; the no-Shoot window ends before Knock Away's earliest cast (a+15, `wil:121`).
           T(att(10997), "start 20463 by 10997", 0, 14, "WI7: no Shoot 20463 while his victim is in melee: a..a+14, before Knock Away's first throw "
             "(a+15 at the earliest, `wil:121`); Shoot 20463 is 5-30 yd (SpellRange 54) and lands only once One is thrown out of melee "
             "(`wil:247-252` / 1099713, `rows:338`)", mn=0, mx=0)]
    s2 = pull_at("", n, 10997, 26, chk + c2 + n1 + n2,
                 "Willey is pulled as a player and fights One 26 s: the gate shuts, Pummel, Knock Away, the riflemen (WI2, WI5, WI6, WI7, WI9)",
                 trash="willey", heal_at=(10, 20), mids=[(3.5, a2), (7, near("rf1", 60)), (17, near("rf2", 60))])
    # r219: One stepped back from a Willey in melee and he followed (rows) or never shot (C++): a backing player is chased, not shot. The
    # range is now made by the pull itself: an evade, One (GM on) 15 yd off on the line to the riflemen's street, and the pull from there
    # with no melee hold; then One walks on to 35 yd and he closes.
    pa, pc = pose("WI8", n, "m1", 6, 3.0, False, "he stands at 15 yd (8-27 yd in sight, `wil:252-272` / 1099740-1099742, D9)")
    s3 = Step("Range", "One a GM again (Willey evades home), One 15 yd off on the line to the riflemen's street, GM off: he is pulled from range "
                       "and stands and shoots (WI7, WI8)",
              gm_evade("eR", 10) + to_point("r15", WIL_P15[0], WIL_P15[1], WIL_P15[2], "15 yd from Willey (WIL_P15)", tol=3.0)
              + engage_at_range(n, 10997, "b", "ba") + [lua("return 'rng1=' .. ((not CheckInteractDistance('target', 2)) and 'out11' or 'in11')")]
              + pa + [mark("bx")],
              pc + [E("start 20463 by 10997", after="b", before="bx", mn=1, quote="WI7: with One at 15 yd Shoot 20463 (`wil:247-252` / 1099713, `rows:338`)"),
                    E(att(10997), after="b", before="bx", mn=1, premise=True, quote="Willey fights One from range (the pull); otherwise cannot judge"),
                    E("rng1=out11", "lua", after="b", before="bx", mn=0, quote="recorded: One stands beyond 11.1 yd (CheckInteractDistance 2)")])
    # r226 (i2 WI8 m2): the snap was taken after the walk, when Willey had already closed 7.6 yd; it is taken at b2 and the walk follows it
    pa, pc = pose("WI8", n, "m2", 6, 3.0, True, "and at 35 yd he closes (`wil:252-272` / 1099740-1099742, D9)",
                  between=[walk_to(WIL_P35[0], WIL_P35[1], "a player's walk to 35 yd from Willey (WIL_P35), after the snap at b2"), w(1)])
    # st-willey-stop (audit combat-movement-stop-audit-20261109, row 56): the C++ stands him again as soon as the chase brings him back within
    # 27 yd of One (`wil:267-273` SetCombatMovement(false) + DoStartNoMovement: MoveIdle + StopMoving), so at 35 yd he closes only about 8 yd and
    # stands at about 27 yd. The rows' 1099740 ran command 43 0 alone, the running chase spline went on to its end and he arrived in melee
    # (1099741 turned the chase on again): the card read only `moved=yes`. The discriminators are the melee forbid (a swing of his on One between
    # b2 and the end mark is the arrival in melee, i3-20261108-002933: melee at 00:51:47.440) and the distance read (CheckInteractDistance 2,
    # 11.1 yd) after his chase has had 6 s, long enough for a melee arrival (35 yd at about 8 yd/s). `move 10997 stop` is only a guard (dim-chorush
    # CH6's): a stop alone does not prove he stood where the range switch caught him (GO-review C2).
    ns = "return 'wn near=' .. (CheckInteractDistance('target', 2) and 'yes' or 'no')"
    pa += [pick_alive(n, every=0.5, mx=8), w(0.5), lua(ns, "WI8: is he within 11.1 yd of One (CheckInteractDistance 2)"), mark("wnx")]
    pc += [F("melee by 10997 on ", "wire", after="b2", before="wnx",
             quote="WI8: he does not swing at One between the snap and the end mark: he stands at the range switch and does not arrive in melee (`wil:267-273` / 1099740 p2 command 20 IDLE, `rows:513-515`)"),
           E("move 10997 stop", "wire", after="b2", before="wnx", mn=1,
             quote="WI8: guard, not the discriminator: a stop of his is on the wire in the window (`wil:267-273` DoStartNoMovement, StopMoving / 1099740 p2 command 20 IDLE, `rows:513-515`); the melee forbid and near=no tell a stand from a melee arrival"),
           E("wn near=no", "lua", after="m2x", before="wnx", mn=1,
             quote="WI8: with One at 35 yd he stands again within 27 yd and does not close to melee (`wil:267-273` / 1099740, 1099742, 3D 8-27 yd in sight, D9): "
                   "not within 11.1 yd of One")]
    s4 = Step("Chase", "One walks on to 35 yd on the same line: Willey closes only to the range switch and stands again (WI8)", [mark("b2")] + pa, pc)
    a3, c3 = dr(24059, "w3", 0, "WI3", "the gate 24059 is open 8 s after the evade (`wil:153-161` / 1099702, `rows:333`)")
    # r237 (i2 WI3): guid 8001141 died 02:01:03.191 and `.npc near` at 02:01:33 listed its corpse: a read of `.npc near` counts corpses, so "none left" is
    # read from the deaths instead: a rifleman stood in sight before the evade (premise, `.npc near`), every one of them dies by it (`hp- 11054 0/`)
    # r269 (rows WI3, a card fault): the C++ ForcedDespawn sets hp 0 (`hp- 11054 0/`), the rows DESPAWN removes the summons the normal way
    # (`gone 11054 [`, 2 s after the evade): either line, within 8 s of rf0e (trt Claude outputs/st-bm-r269-rows-20261108.md, case 2)
    n3 = nc("rf3", [11054], 0, 99, "WI3: recorded: riflemen's corpses may still be listed 30 s after the evade (`.npc near` lists a dead unit; r219: they went 15 s later, "
                                    "r226: 25 s, r237: still listed at e+30)")
    n3 += near_chk("rf0", [11054], 1, 99, "a rifleman 11054 stands within 60 yd before the evade (the units WI3's despawn takes); otherwise WI3 cannot be judged") + [
        E("hp- 11054 0/", any_=["gone 11054 ["], after="rf0e", within=8, mn=1, per_unit=True,
          quote="WI3: the riflemen are gone at the evade: a rifleman that stood dies by it (at least one `hp- 11054 0/`; the count is not compared with the premise's, `wil:153-160` ForcedDespawn within 200 yd, `rows:343`; r237: read "
                "from the deaths, a corpse stays listed by `.npc near`)")]
    # r226 (i2 WI3): the riflemen's corpses went 25 s after the evade; the read at e+20 listed them. It is read at e+30 (the clock holds it)
    s5 = Step("Evade", "One a GM again: Willey evades; the gate opens and the riflemen go (WI3)",
              near("rf0", 60) + [stamp("trtE")] + gm_evade("e", 8) + a3 + [hold_until("trtE", 30)] + near("rf3", 60), c3 + n3)
    # round 2 (2026-11-08): the gate shuts at every aggro (`wil:127-130` Aggro -> ToggleGate(CLOSED) / 1099703 event 4, `rows:357`, `rows:506`) and only
    # the Reset or the death opens it (`wil:114-116`, `wil:132-135` / 1099701, 1099704): read at the second pull, no reopening up to his death
    a5, c5 = dr(24059, "w5", 1, "WI2", "the gate 24059 shuts again at the second pull, 3 s after the aggro (`wil:127-130` / 1099703, `rows:357`)")
    s6 = pull_at("2", n, 10997, 26, c5 + [
        F("go~ 175969 state 1 -> 0", after="a2", before="pe2", quote="WI2: the gate 175969 does not open while he fights: only the Reset (`wil:114-116`) or the death "
          "(`wil:132-135`) opens it (1099701, 1099704, `rows:355-358`); the window is the second fight, 26 s from the aggro")],
                 "One pulls him again (GM off) and holds 26 s: the gate shuts again and stays shut (WI2)", step="Again", trash="willey", mids=[(3.5, a5)])
    s7 = out_at("2", n, 10997, "Willey dies to a gated GM kill: the gate opens (WI4)")
    ad, cd = dr(24059, "w4", 0, "WI4", "his death opens the gate 24059 (`wil:132-136` / 1099704, `rows:335`)")
    s7.actions += ad
    s7.checks += cd
    # r219: i2 stopped `out of range` (the walk ended inside a 12 yd tolerance, the click needs the cannon in reach); i3 clicked and no
    # `seen 160018`: the cannonball is flags_extra 128 (invisible to players), so the wire never sees it. Its work is read instead: a
    # rifleman dies after the click (premise: one stands within 60 yd before it); its spell 17278 is recorded.
    a10 = (go_to("ca", 3567.81, -2945.28, gxyz(3567.81, -2945.28, 125.0, "the cannon's side"), 2.0, "2 yd from the cannon 20761 (3567.81 -2947.28, `go_scarlet_cannon`)")
           + near("rfc", 60) + [mark("cn"), click_object(20761, "a player clicks the Scarlet cannon 20761 (WI10)"),
                  w(10, "REVIEW-sh-r226 C2: the cannon's Opening takes 5 s (SpellCastTimes 6), the use and the cannonball come after it"), mark("cne")])
    s8 = Step("Cannon", "One uses the cannon: the cannonball kills a rifleman (WI10)", a10,
              near_chk("rfc", [11054], 1, 99, "a rifleman 11054 stands within 60 yd before the click (the cannon's target); otherwise WI10 cannot be judged")
              + [E("spell 17199 by player hit on", any_=["start 17199 by player", "spell 17278 "], after="cn", before="cne", mn=1, premise=True,
                   quote="the cannon's use began (r237: the cannon's spell is 17199, `spell 17199 by player hit on 176216`, not the gate key's 3366; or the cannonball's spell 17278); "
                         "otherwise WI10 cannot be judged"),
                 E("hp- 11054 0/", after="cn", before="cne", mn=1,
                   quote="WI10: the cannonball (160018, invisible: flags_extra 128) kills a rifleman (`wil:286-311`, gameobject_scripts 20761 -> 160018)"),
                 E("spell 17278 ", after="cn", before="cne", mn=0, quote="recorded: the cannonball's spell 17278")])
    hd = H("Measures W2, W3, X2, WI1-WI10.",
           "Expected reds: none on the C++ run; none on the rows run. D9 (WI8) is 2D on the C++ and 3D on the rows: both stand at 15 yd on this flat yard.",
           "Guesses for the lab: the Shoot spell is 20463 (`SPELL_SHOOT`, `wil:88`; r226: the SHEET's 22907 was wrong); the cannonball is the creature 160018; the riflemen are counted by `.npc near 60` "
           "(an `entry 11054,` line each); the cannon is clicked from 3 yd.")
    add("st-willey", "_dungeon", "Stratholme: Cannon Master Willey -- the gate, Pummel, Knock Away, the riflemen, range and chase, evade, the cannon (WI1-WI10)",
        finish(setup, [s1, s2, s3, s4, s5, s6, s7, s8]), 480, "both", hd, trash_why=trash_why("willey", len(cl)))


TIMMY_MATES = (54069, 54117)  # the guardsman 54070's formation (sql/base creature_groups): its leader 54069 and the Crimson Initiate 54117


def timmy_mates(tag=""):
    """The guardsman 54070's formation mates (OPTION_AGGRO_TOGETHER, CreatureGroups.h:30: a pull of 54070 pulls them): one hop to the
    leader 54069 (GM on), then a gated `.die` each, the name pick only (the nearest of the name is the unit One stands at). The server's
    clear cannot take them: DoClear despawns a free formation whole, the subject 54070 with it."""
    mk = "fm" + tag
    acts = [say(".go creature %d" % TIMMY_MATES[0], "FALLBACK, setup: beside the formation's leader %d (GM on)" % TIMMY_MATES[0]), w(3), mark(mk)]
    acts += kill_named(NM(10418), 10418, 0.5, die=True, once=True, tabs=1, face=False)
    acts += kill_named(NM(10420), 10420, 0.5, die=True, once=True, tabs=1, face=False) + [w(1), mark(mk + "e")]
    chk = [E("hp- 10418 0/", after=mk, before=mk + "e", mn=1, mx=1, per_unit=True, premise=True,
             quote="the formation's leader 54069 died and the guardsman 54070 (the subject) did not (one `hp- 10418 0/`); otherwise cannot judge"),
           E("hp- 10420 0/", after=mk, before=mk + "e", mn=1, mx=1, per_unit=True, premise=True,
             quote="the formation's Crimson Initiate 54117 died (OPTION_AGGRO_TOGETHER, CreatureGroups.h:30: it would join the pull); otherwise cannot judge")]
    return acts, chk


def card_timmy():
    g, tm = NM(10418), NM(10808)
    keep = (GUARD_G,) + TIMMY_MATES
    why = "the courtyard round the guardsman 54070 and Timmy's spot (CLEAR timmy; the guardsman's formation 54069 / 54117 kept out of the circles)"
    cl = cover_clears("timmy", why, keep=keep)
    setup = subject_setup("Setup: a new Stratholme instance, the Right Entrance (2216), the server's clear of the courtyard but the guardsman's formation, "
                          "its two mates by a gated `.die` each, one hop to the guardsman 54070 on his level (W2 at him)", "live", GUARD_G, cl + [timmy_mates()])
    s1 = pull_at("", g, 10418, 10, [Wn("TI2", 10418, 15749, 0.5, 3, "Shield Charge 15749 at 1 s (`tim:97-152` / 1041811-1041813, `rows:385-387`)"),
                                    Wn("TI2", 10418, 6713, 5, 7.5, "Disarm 6713 at 6 s"),
                                    Wn("TI2", 10418, 11972, 3, 5.5, "Shield Bash 11972 at 4 s")],
                 "The guardsman 54070 is pulled as a player from about 18 yd and fights One 10 s (TI2)", trash="timmy", heal_at=(5,),
                 own=(10418, GUARD_G), ranged=3)
    # r219: from the 4 yd of the Setup's back-off he never charged (Shield Charge 15749 needs range, no `start 15749` on either run):
    # One steps back 16 yd more under GM on (about 20 yd), so the pull comes at range. r226 (i2): the walk-in aggroed him at 8 yd or less
    # (1.55 s run, Shield Charge needs 8 yd or more): the pull is ranged (no walk-in; a GM hit, said once, if he does not come) and the
    # melee hold starts at a+3.
    s1.actions = [pick(g, every=0.5, mx=16), A({"step_back": 8}, "a player's step back: the pull at range (Shield Charge)"),
                  A({"step_back": 8}, "a player's step back: the pull at range (Shield Charge)"), w(1)] + s1.actions
    s2 = out_at("", g, 10418, "The guardsman dies to a gated GM kill: Timmy and his yell (TI1)",
                checks=[E("seen 10808 hp", after="d", before="de", mn=1, quote="TI1: Timmy 10808 appears at the guardsman's death (`tim:105-122` / 1041814, `rows:388`)"),
                        E("TIMMY!", "chat", after="d", before="de", mn=1, mx=1, quote="TI1: and his yell"),
                        # round 2 (2026-11-08): the spawner deletes itself at its death (`tim:120-121` DeleteLater / 1041814 action 1 despawn 200 ms,
                        # `rows:571`): its corpse leaves the client in the death step (a corpse that stays is only removed minutes later)
                        E("gone 10418 [%s]" % guid_of(10418, GUARD_G), after="d", before="de", mn=1, mx=1,
                          quote="TI1: the guardsman 54070 is gone for good at his death, his corpse removed at once (`tim:120-121` DeleteLater, "
                                "1041814 action 1 despawn, `rows:571`)")])
    s3 = pull_at("2", tm, 10808, 16, [Wn("TI3", 10808, 17470, 6, 8.5, "Ravenous Claw 17470 at 7 s (`tim:46-62` / 1080811, `rows:383`)", since="p2", anchor="a2")],
                 "One pulls Timmy (TI3)", step="Timmy", heal_at=(8,))
    s4 = push_step(tm, 10808, 8, 1, [Hs(1, "aura+ 10808 8269 ", "TI4: under 10 % Enrage 8269 on Timmy (`tim:66-68` CastSpell triggered / 1080812 flags 34, `rows:384`; a triggered cast "
                                                    "sends no `start`, so the aura is read)")],
                   "A GM push takes Timmy to 8 %: Enrage (TI4)", "Enrage", wait=3.5)
    s5 = out_at("t", tm, 10808, "Timmy dies to a gated GM kill", step="DeathTimmy")
    a_in, c_in = enter("live", "2")
    za, zc = SC.setup(cover_clears("timmy", why, tag="t2", keep=keep) + [timmy_mates("2")],
                      SC.at_subject(K, ".go creature %d" % GUARD_G, FALL_HOP % "the one teleport to the guardsman 54070 in the new instance, on his level", "u2",
                                    spot=sp(GUARD_G), what=g))
    s6 = Step("Unbind", "One leaves the map, unbinds from outside and comes in again by 2216 (a fresh instance within the 20 s of the unload); the server's clear, "
                        "the formation's mates, one hop to the guardsman",
              gm_on() + a_in + za + back_off(g), c_in + zc)
    s7 = pull_at("3", g, 10418, 5, [], "The guardsman is pulled in the new instance, GM on makes him evade, he is pulled again", step="Again", trash="timmy",
                 own=(10418, GUARD_G))
    s7.actions += gm_evade("e3", 8) + pull_at("4", g, 10418, 3, [], "x").actions
    s7.checks += [E(att(10418), after="p4", before="pe4", mn=1, premise=True, quote="the guardsman fights One again after the evade; otherwise cannot judge")]
    s8 = out_at("4", g, 10418, "He dies to a gated GM kill: Timmy again (TI5, D19)",
                checks=[E("seen 10808 hp", after="d4", before="de4", mn=1,
                          quote="TI5: Timmy 10808 comes at the death of a guardsman who evaded once (`tim:87-102`: the Reset clears the spawner flag = D19; `rows` 1041840 copies it)")])
    hd = H("Measures W2, W3, X2, TI1-TI5.",
           "Expected reds: TI5 on both runs (D19: the C++ Reset clears the spawner flag, the rows copy it as the SHEET read it; the card asks for Timmy after an evade).",
           "Guesses for the lab: the second instance is cleared by the same circles (marks clt21...) and the formation's mates die again (fm2 / fm2e); the evade of the second pull is GM on (e3); the Unbind step leaves by `.go xyz` onto "
           "Eastern Plaguelands (said) and is back in 15 s.")
    add("st-timmy", "_dungeon", "Stratholme: the courtyard guardsman and Timmy the Cruel -- spells, Timmy's yell, Ravenous Claw, Enrage, the evade (TI1-TI5)",
        finish(setup, [s1, s2, s3, s4, s5, s6, s7, s8]), 540, "both", hd,
        trash_why=trash_why("timmy", len(cl), "; the guardsman's formation mates 54069 / 54117 die by a gated `.die` each (DoClear would take 54070 with them)"))


def card_balnazzar():
    n = NM(10812)
    # his prerequisite is a new instance and nothing else. boss_dathrohan_balnazzar has no instance reference (`bal:` reads no
    # GetData), the instance only stores his guid (`inst:255-257` OnCreatureCreate, `inst:420-421` GetData64), and the rows 1081201-1081231
    # (`rows:390-413`) all have condition 0. The Right Entrance (2216) stays: X2 is the card's own clause, not a way to him. The old Setup's
    # 11 street walks, 21 `.go creature` and 22 `.die` are one server clear round him (r 70: the hall's Crimson units 50-66 yd off; he is
    # kept as a boss, the trigger 53937 is skipped) and one hop. The Crimson Gallant 54219 at the skeletons' spot (3551-3555 -3070, 133 yd)
    # is dropped: nothing of his card stands there (DB13 reads the skeletons' `seen` lines, not a fight).
    cl = clears_of("balnazzar", [((3413.63, -3042.04, 136.53), 70)], "his hall (CLEAR balnazzar)", drop={54219},
                   never=boss_never((3413.63, -3042.04, 136.53), 70, but={DATH_G}))
    setup = subject_setup("Setup: a new instance, the Right Entrance (2216), Two off until the clear is done, the server's clear of his hall, Two back at the "
                          "attunement's stand 35 yd off and told to stay, one hop to Dathrohan on his level (W2)", "live", DATH_G, cl, companion="balnazzar")
    YELL = "You fools think you can defeat me"
    ch = [E("Today you have unmade", "chat", after="p", within=8, mn=1, mx=1, quote="DB1: his aggro yell (`bal:198-201` / 1081201, `rows:390`)"),
          Wn("DB2", 10812, 17286, 7, 9.5, "Crusader's Hammer 17286 at 8 s (`bal:118`, `bal:219-226` / 1081212, `rows:392`)"),
          Wn("DB3", 10812, 17281, 11, 13.5, "Crusader Strike 17281 at 12 s (`bal:228-235` / 1081213, `rows:393`)"),
          Wn("DB4", 10812, 17284, 17, 19.5, "Holy Strike 17284 at 18 s (`bal:237-244` / 1081214, `rows:394`)"),
          Wn("DB5", 10812, 17287, 5, 7.5, "Mind Blast 17287 at 6 s (`bal:120`, `bal:210-217` / 1081211, `rows:391`)")]
    s1 = pull_at("", n, 10812, 22, ch, "Dathrohan is pulled by One, Two runs in from his stand: the yell, Hammer, Strike, Holy Strike, Mind Blast (DB1-DB5)",
                 trash="balnazzar", heal_at=(10, 18), mids=[(1, TWO_IN)])
    # r226 (i2, w1): the transform renames him Balnazzar, and the push's pick for "Grand Crusader Dathrohan" never let its `until` exit
    # (also="Balnazzar"); tt0 was set after the yell (the Change step held 7 s past the push, the yell comes 4 s after the transform), so every
    # window anchored on the yell had no anchor after tt0: the Change step now ends 2 s after the push and the yell is read in the next step,
    # whose first action is tt0. The phase-2 casts are by 10813 (the transformed entry), not 10812.
    # REVIEW-sh-r226 C1: the transform heals him to full (i2 r226 00:14:35.519 `hp+ 10813 31080/31080`), so a push that goes on under the
    # name Balnazzar never sees 36 % and says a second 65 % hit 8 s later (its guard), and tt0 lands after the yell again. The push ends on
    # the tick that sees the rename (the spec's "the until exits on 'Balnazzar'"). The wire names the transform and the hit by 10813 (the
    # UpdateEntry rides in the same batch: `start 17288 by 10813`, i2 00:14:35.488, w1 00:07:12.627; DB6 was 0x by 10812 on both). The
    # step ends 1 s after the rename, so tt0 comes at least 1 s before the yell (3.5-4.4 s after the transform on both runs).
    s2 = push_step(n, 10812, 35, 1, [Hs(1, "start 17288 by 10813", "DB6: under 40 % the transform 17288 once (`bal:248-270` / 1081215, `rows:781-782`); "
                                        "by 10813 (the wire names it by the new entry) or 10812", any_=["start 17288 by 10812"], mx=1)],
                   "A GM push takes Dathrohan to 35 %: the transform (DB6); the yell is read in the next step", "Change", wait=1,
                   gate="if UnitName('target') == 'Balnazzar' then trtPT = nil return true end ", entry2=10813)
    s2.actions.append(mark("dq"))
    s2.checks.append(F("start 17287 by 10813", any_=["start 17399 by 10813", "start 13704 by 10813", "start 12098 by 10813", "start 17405 by 10813"],
                       after="h1", anchor="start 17288 by 1081", plus=0, before="dq",
                       quote="DB6: no Balnazzar spell from the transform to the step's end (`bal:262-273` m_uiTransform_Timer 4000, `return` each "
                             "update; the yell comes 4 s after the transform, past this step's end)"))
    tw_ =lambda rid, sp_, p0, span, what, q: tyell(YELL, p0, span, "start %d by 10813" % sp_, "%s: %s (%s)" % (rid, what, q))
    tc = [E(YELL, "chat", after="tt0", within=10, mn=1, mx=1, quote="DB6: the Nathrezim yell 4 s after the transform (`bal:267`, generic 3290047); tt0 is set before it"),
          # round 2 (2026-11-08), DB6's quiet (a22f's clause): from the transform to the yell the C++ returns before any spell (`bal:262-273`
          # m_uiTransform_Timer 4000, `return` each update). r294 (st-r294-reds-20261108.md, w2-20261108-200817): the earliest spell after the
          # yell is not Shadow Shock but the leftover phase-1 Mind Blast timer (w2 yell 20:10:42.241, `start 17287 by 10813` 20:10:42.495, 0.25 s
          # later; tt0 20:10:41.179), so tt0 + 2.5 s ran past the yell. The quiet is now read in two parts: in the Change step from the
          # transform's own start to the step's end (DB6q), and here tt0 + 0.8 s (tt0 came 1.06 s before the yell on w2, 1.40 s on w1)
          F("start 17287 by 10813", any_=["start 17399 by 10813", "start 13704 by 10813", "start 12098 by 10813", "start 17405 by 10813"],
            after="tt0", within=0.8,
            quote="DB6: no Balnazzar spell in the 4 s between the transform and the yell (`bal:262-273` / the phase-2 timers start from the yell, "
                  "3290047; the rows cast Mind Blast 17287 in both forms, `rows:54`)"),
          tw_("DB7", 17399, 1.5, 3.5, "Shadow Shock 17399 about 3 s after the yell", "`bal:122`, `bal:323-329` / 1081221, D1: the rows start it 4 s late"),
          tw_("DB8", 13704, 10.5, 4, "Psychic Scream 13704 about 12 s after the yell", "`bal:331-339` / 1081222, D1"),
          tw_("DB9", 12098, 7.5, 4, "Sleep 12098 about 9 s after the yell, on Two", "`bal:341-358` / 1081223, D1"),
          tw_("DB10", 17405, 16.5, 4, "Mind Control 17405 about 18 s after the yell, on Two", "`bal:360-375` / 1081224, D1"),
          F("start 17286 by 10813", any_=["start 17281 by 10813", "start 17284 by 10813", "start 17286 by 10812", "start 17281 by 10812", "start 17284 by 10812"],
            after="tt0", anchor=YELL, anchor_log="chat", plus=0, within=25,
            quote="DB11: no Dathrohan spell after the change (`bal:261-273`, masks `rows:392-394`); by 10813, the entry that casts after it (by 10812 alone would pass by construction)")]
    nb = "Balnazzar"  # the transformed unit's name
    acts = [mark("tt0"), stamp("trtT"), pick_alive(n, every=0.5, mx=8, also=nb), MELEE_ON, hold_until("trtT", 8)] + heal() + [hold_until("trtT", 13)] + heal_two() + [
        hold_until("trtT", 21)] + heal() + [hold_until("trtT", 23)] + heal_two() + [pick_alive(n, every=0.5, mx=8, also=nb), hold_until("trtT", 27), MELEE_OFF, mark("tx")]
    s3 = Step("Balnazzar", "Balnazzar casts for 25 s: Shadow Shock, Psychic Scream, Sleep and Mind Control on Two; One heals Two after the Sleep and the Mind Control (DB7-DB11)",
              acts, tc + [E("start 12098 by 10813", after="tt0", before="tx", mn=1, premise=True, quote="the Sleep came (Two's threat is the card's premise); otherwise cannot judge")])
    s4 = Step("Evade", "Two leaves the group (his combat holds the evade), One a GM again: Balnazzar evades and is Dathrohan again at home (DB12)",
              TWO_OFF + gm_evade("e", 10) + [mark("ie"), pick("Grand Crusader Dathrohan", every=0.5, mx=12), say(".npc info", "FALLBACK, a GM read: the unit's entry"), w(2), mark("iee")],
              [E("Entry: 10812.", "chat", after="ie", before="iee", mn=1, quote="DB12: he is entry 10812 after the evade (`bal:Reset` / 1081202, `rows:391`)")])
    # after the evade he walks home (`bal:Reset`); the pull again is one hop to his spawn and the same-level premise, no walk-in.
    a2, c2 = SC.at_subject(K, ".go creature %d" % DATH_G, FALL_HOP % "back to Dathrohan at home after the evade", "u2", spot=sp(DATH_G), what=n)
    s5 = pull_at("2", n, 10812, 8, [], "One pulls him again", step="Again", trash="balnazzar")
    s5.actions = a2 + back_off(n) + s5.actions
    s5.checks = c2 + s5.checks
    s6 = out_at("2", n, 10812, "He dies to a gated GM kill: his line and the skeletons in the street (DB13)", hold=8,
                checks=[E("Damn you mortals", "chat", after="d2", before="de2", mn=1, mx=1, quote="DB13: his death line (`bal:141-169` / 1081231, `rows:401`)"),
                        E("seen 10390 hp", any_=["seen 10391 hp"], after="d2", before="de2", mn=8, per_unit=True,
                          quote="DB13: the skeletons 10390 / 10391 rise in the street at his death (`bal:48-90`: 32 points from x 3444 to 3628, 57-220 yd "
                                "from his spawn / 1081231 a berserker or a guardian at each, `rows:401`); the 12 points within 72 yd are in view, 8 asserted"),
                        # round 2 (2026-11-08), DB14's negative half (a22's clause): One has neither 20001 complete, 20002 incomplete nor item 82000
                        F("seen 2000092", after="d2", before="de2",
                          quote="DB14: no attunement Dathrohan 2000092 at his death without the quests and the Orb (`bal:170-193`: 20002 incomplete, 20001 "
                                "complete and item 82000 / the rows summon none, DB14 is U)")])
    hd = H("Measures W2, W3, X2, DB1-DB13. DB14 is U (item 82000 does not exist, 6.3).",
           "Expected reds: none expected. DB7-DB10 are green on rows once sh-rows (1181dev, trt 00add1e7: phase-2 initials 3000 / 12000 / 9000 / 18000 from the yell) is applied; "
           "red before it is the D1/D2 rows defect.",
           "Guesses for the lab: the windows after the change hang on the Nathrezim yell (chat log); Two is the Sleep and Mind Control target; One heals Two by `.modify hp` after each (said).")
    add("st-balnazzar", "Balnazzar", "Stratholme: Grand Crusader Dathrohan and Balnazzar -- the yell, the form's spells, the change, the four casts, the evade, the skeletons (DB1-DB13)",
        finish(setup, [s1, s2, s3, s4, s5, s6]), 480 + 150, "both", hd, companion=["Two"], setup_reason=TWO_SETUP_WHY % ("2", "one server clear", 630),
        trash_why=("the trash of his hall (%d spawns within 70 yd of him) is despawned by the server's clear before the hop to him (`.trace clear`, "
                   ")" % (len(CLEAR["balnazzar"]) - 1)))


def card_attunement():
    sn = NM(2000092)
    cl = cover_clears("attunement", "the attunement's stand in Dathrohan's hall (CLEAR attunement; Dathrohan kept: a boss)")
    setup = spot_setup("Setup: a new Stratholme instance, the Right Entrance (2216), the server's clear round the attunement's stand, one hop to the stand "
                       "(34 yd from Dathrohan) on its level", "live", cl, ATT_STAND, "the attunement's stand, 34 yd from Dathrohan in his hall", ATT_STAND,
                       "the attunement's stand")
    # r219: 2000092 is faction 189 (neutral to One, trt ring rank 3) on both modes: a summon at One's feet with GM off pulled nothing, the
    # wait ran out and SC1 / SC2 / SC4 read an empty fight. He is summoned with GM on and pulled as a player (engage_here: the swing).
    sa, sc = summon(2000092, "n", cmd=".npc summon 2000092")
    pa, pc = proof_summoned(sn, 2000092)
    # Review r219: the yell is read from p (its line and the attack start come in one tick, the mark a after it), but SC1 stays the
    # aggro's yell (SHEET a..a+3): none after a+4 (a forbid anchored on his attack start, closed by pe, whose heal reply is a chat line).
    ch = [E("The Scarlet Crusade stands tall", "chat", after="p", within=60, mn=1, mx=1,
            quote="SC1: his aggro yell (`sca:84-86` / 14009240, `rows:418`), once in the pull"),
          F("The Scarlet Crusade stands tall", "chat", after="p", anchor=att(2000092), plus=4, before="pe",
            quote="SC1: and it is the aggro's yell (`sca:84-86` Aggro): none later than 4 s after his attack start"),
          F(att(10812), after="p", before="pe", premise=True,
            quote="the hall's Dathrohan 10812 stays out of the fight (r219: he took One at 10 yd); otherwise cannot judge"),
          E("start 17284 by 2000092", after="a", within=13, mn=1, quote="SC2: Holy Strike 17284 at 10 s (`sca:76`, `sca:135-145` / 14009241, `rows:419`)"),
          E("spell 25902 by 2000092", any_=["start 25902 by 2000092"], after="p", anchor=att(2000092), plus=18, within=5, mn=1,
            quote="SC4: Holy Shock 25902 at 20 s on the bottom of his list (`sca:75`, `sca:118-133` CastCustomSpell triggered: no `start`, its spell-go "
                  "is read; not ported to the rows = D2)"),
          E(att(2000092), after="p", before="pe", mn=1, premise=True, quote="the attunement Dathrohan fights One (the pull); otherwise cannot judge"),
          no_trash("attunement", "p", "pe")]
    s1 = Step("Summon", "The attunement Dathrohan summoned at One's feet with GM on (a GM summon, said; he is neutral and pulls no one), W2 at him, then GM off "
                        "and One pulls him as a player: his yell, Holy Strike, Holy Shock (SC1, SC2, SC4)",
              sa + [w(2)] + pa + engage_here(sn, 2000092) + [hold_until("trtA", 24)] + heal() + [mark("pe")], sc + pc + ch)
    s2 = Step("Heal", "A GM push takes him to 80 %: Holy Light and the heal (SC3)",
              [pick_alive(sn, every=0.5, mx=8), MELEE_ON] + hp_push(sn, 80, "h1", "h1e") + [w(36), mark("h1x")] + [MELEE_OFF],
              [E("spell 25292 by 2000092", any_=["start 25292 by 2000092"], after="h1", before="h1x", mn=1,
                 quote="SC3: Holy Light 25292 first at 20-35 s, then every 15-30 s (`sca:74`, `sca:103-116` CastCustomSpell triggered: its spell-go is read; "
                       "not ported to the rows = D2)"),
               E("hp- 2000092 ", after="h1", before="h1x", mn=1, premise=True, quote="the push landed (a hit on him); otherwise cannot judge")])
    s3 = push_step(sn, 2000092, 70, 2, [Hs(2, "The souls of the fallen cry out", "SC5: under 75 % his line (`sca:249-260` MonsterSay 66109 / 14009242 text 66109, `rows:420`; "
                                                                              "`Horsemen! Trample them!` is in a branch the phases never reach)", log="chat", mx=1),
                                        Hs(2, "seen 2000013 hp", "SC5: eight Fallen Spirits 2000013 (6.2)", mn=8, per_unit=True)],
                   "A GM push takes him to 70 %: his line and the eight Fallen Spirits (SC5)", "Spirits", wait=4)
    # r226 (w1 SC9): the eight Fallen Spirits killed One inside the old 40 s wait with no hold; One is healed every 5 s (said, `.modify hp`)
    # so he is alive for the Horseman step (cond 329150 finds no living player otherwise)
    s3.actions += [stamp("trtS")] + hold_heal("trtS", 40, every=5.0) + [mark("h2y")]
    s3.checks += [F("start 17284 by 2000092", any_=["spell 25902 by 2000092", "spell 25292 by 2000092", "start 25902 by 2000092", "start 25292 by 2000092"],
                    after="h2", anchor="The souls of the fallen cry out", anchor_log="chat", plus=0, before="h2y", premise=False,
                    quote="SC6: after 75 % only melee: no Holy Strike, Holy Shock or Holy Light (`sca:249-336`, the 75 % event ends the casts); anchored on his "
                          "yell (r226: the yell came before h2e, so the anchor is searched from h2; MARK_LEAD_MS lets a line 2 s before a mark count, a Holy Strike at 100 % before the push hit passed as after h2e)")]
    s4 = out_at("", sn, 2000092, "He dies to a gated GM kill: the Fallen Spirits go (SC7)", pre=[w(0.1)])
    s4.actions += near("sp", 60)
    s4.checks += nc("sp", [2000013], 0, 0, "SC7: the Fallen Spirits are gone (meant; `sca:88-91`, `sca:168-188`: the C++ truncates the guid list so they stay = D3; rows 14009243)")
    sh, shc = summon(2000093, "n2", cmd=".npc summon 2000093")
    s5 = Step("Horseman", "GM on, a horseman's spirit summoned at One's feet, GM off: One a player within 3 yd of it (SC9)",
              gm_on() + [SELF_PICK, w(0.5), mark("al0"),
                         lua("if UnitIsDeadOrGhost('player') then SendChatMessage('.revive', 'SAY') return 'revive said' end return 'alive'",
                             "FALLBACK, setup: One alive for the knock (the Spirits' step may have left him dead): `.revive`, said only while he is dead"), w(1.5)]
              + heal() + [lua("return 'one alive=' .. ((not UnitIsDeadOrGhost('player')) and 'yes' or 'no')"), mark("al1")]
              + sh + [w(2), mark("s")] + player() + [pick_alive(NM(2000093), every=0.5, mx=8), w(3), mark("sx")],
              shc + [E("one alive=yes", "lua", after="al0", before="al1", mn=1, premise=True,
                       quote="One is alive when the horseman's spirit is summoned (cond 329150 finds no living player otherwise); otherwise SC9 cannot be judged"),
                     E("start 28438 by 2000093", after="s", before="sx", mn=1,
                       quote="SC9: the spirit knocks a non-GM player within 3 yd back 28438, checked every 0.5 s (`sca:355-410` / 14009340-14009641, cond 329150); "
                             "the summon stands at One's feet, so the knock comes as soon as GM is off (the mark is before `.gm off`)")])
    hd = H("Measures W2, W3, X2, SC1-SC7, SC9. SC8 is E (an evade with eight spirits on One), recorded if seen.",
           "Expected reds: SC3 and SC4 are green on rows once sh-rows (1181dev, trt 00add1e7: 14009245 Holy Light 25292, 14009246 Holy Shock 25902 on 2000092) is applied; "
           "red before it is the D1/D2 rows defect; C++ SC7 (D3: the Fallen Spirits stay).",
           "C++ half on one throwaway world only, 230 and 231 told first; a crash is SH2 item 1 (high) (the attunement's SummonAdds, `sca:155`). "
           "Guesses for the lab: the Holy Strike id is 17284; Holy Light and Holy Shock are triggered casts, read by their spell-go (`spell <id> by 2000092`, "
           "sent for a triggered spell with a visual); the 75 % line is MonsterSay 66109 `The souls of the fallen cry out for vengeance.`; SC9 needs no walk: the "
           "spirit is summoned at One's feet.")
    add("st-attunement", "Balnazzar", "Stratholme: the attunement Dathrohan -- the yell, Holy Strike, Holy Shock, Holy Light, the spirits, the death, the horsemen (SC1-SC7, SC9)",
        finish(setup, [s1, s2, s3, s4, s5]), 360, "both", hd, trash_why=trash_why("attunement", len(cl)))
    card_attunement_bottom(sn)


# SH2 item 24: `Creature::SelectAttackingTarget` BOTTOMAGGRO walked the reverse iterator but read (*itr), the top of the list,
# until fork/1181dev bc500789e. st-attunement's SC4 cannot prove the fix: One is the only player on the attunement Dathrohan's list (r294 w2
# 20:10:01 / w1 18:59:37 `spell 25902 by 2000092 hit on player`), so the bottom and the top are one unit. This card puts Two on the list
# below One and reads the Holy Shock's target. The C++ pick is `sca:118-133` (SelectAttackingTarget(ATTACKING_TARGET_BOTTOMAGGRO, 0), no
# spell, no flags); the rows' is 14009246 target 3 TARGET_T_HOSTILE_LAST_AGGRO (ScriptMgr GetTargetByType: the same function with the
# spell's range and SELECT_FLAG_NO_TOTEM). The order: Two (a warrior bot) is sent in by the player's own bot command (TWO_IN, as
# st-balnazzar) and fights on; One, who stops swinging after his pull swing, takes a lead of one GM hit (spell form, his own damage, so his
# threat). st-anastari r294 read Two at 697.6 threat 17 s into a fight and 1388 at 31 s (`.list threat`, w2 runner-trt.log 7400 / 8036): the
# lead is about 18x that. `.combatstop Two` is not used in the fight: HandleCombatStopCommand (Commands.cpp:13175) is CombatStop plus
# GetHostileRefManager().deleteReferences(), which takes him off every list.
BOTTOM_LEAD = 25000
# the spell-go words of a launch (trt wire.rs miss_word): a target is named whatever the outcome
GO_WORDS = ("hit", "Miss", "Resist", "Immune", "Absorb", "Deflect", "Reflect", "Evade")
# `.list threat` (Commands.cpp:1382 HandleListThreatCommand): `Threat list for <guid>:`, then one `<threat %g> - <ObjectGuid::GetString>` line
# per entry, a player's `Player <name> (Guid: <counter>)`; the counter is the wire's `player-<n>` (trt wire.rs `who`). Every entry is
# counted (trtON), a player's value kept by name (trtOV) and Two's counter kept (trtOG). The names stay plain 'One' / 'Two' in the Lua:
# the slot renamer makes them the slots' names, as in one_reads (st-anastari r294 `th1 one=45.6 two=697.6`).
ORDER_ARM = ("if not trtOQ then trtOQ = CreateFrame('Frame') trtOQ:RegisterEvent('CHAT_MSG_SYSTEM') trtOQ:SetScript('OnEvent', function() "
             "local m = arg1 or '' if string.find(m, '^Threat list for') then trtOV = {} trtON = 0 trtOG = nil return end "
             "if not trtOV then return end if not string.find(m, '^%s*[%d%.e%+%-]+ %- ') then return end trtON = trtON + 1 "
             "local _, _, v, n, g = string.find(m, '^%s*([%d%.e%+%-]+) %- Player (%a+) %(Guid: (%d+)%)') "
             "if n then trtOV[n] = tonumber(v) if n == 'Two' then trtOG = g end end end) end trtOV = nil trtON = 0 return 'order armed'")


def order_read(tag, k):
    """A `.list threat` of the selected unit kept as read k: One's and Two's threat (trtO<k>, trtT<k>) and the list's length (trtN<k>)."""
    keep = ("trtO{k} = trtOV and trtOV['One'] trtT{k} = trtOV and trtOV['Two'] trtN{k} = trtOV and trtON "
            "return '{tag} one=' .. tostring(trtO{k}) .. ' two=' .. tostring(trtT{k}) .. ' n=' .. tostring(trtN{k}) .. ' g=' .. tostring(trtOG)")
    return [lua(ORDER_ARM, "the `.list threat` reply is read into trtOV (a value a player), trtON (every entry) and trtOG (Two's guid counter)"),
            mark(tag), say(".list threat", "FALLBACK, a GM read: the selected unit's threat list (one line an entry)"), w(1.5),
            lua(keep.format(k=k, tag=tag), "read %s kept: One's and Two's threat, the list's length, Two's guid counter" % k), mark(tag + "e")]


ORDER_VERDICT = ("local o1, t1, o2, t2 = trtO1, trtT1, trtO2, trtT2 "
                 "if not (o1 and t1 and o2 and t2) then return 'order none o1=' .. tostring(o1) .. ' t1=' .. tostring(t1) .. ' o2=' .. tostring(o2) "
                 ".. ' t2=' .. tostring(t2) .. ' n1=' .. tostring(trtN1) .. ' n2=' .. tostring(trtN2) end "
                 "local ok = o1 > t2 and trtN1 == 2 and trtN2 == 2 "
                 "return 'order bottom=' .. (ok and 'two' or 'not') .. ' o1=' .. o1 .. ' t1=' .. t1 .. ' o2=' .. o2 .. ' t2=' .. t2 "
                 ".. ' n1=' .. trtN1 .. ' n2=' .. trtN2 .. ' g=' .. tostring(trtOG)")


def card_attunement_bottom(sn):
    """st-attunement-bottom (SH2 item 24): st-attunement's Setup and pull with Two on the list below One; SC4's target is the bottom."""
    cl = cover_clears("attunement", "the attunement's stand in Dathrohan's hall (CLEAR attunement; Dathrohan kept: a boss)")
    wa, wc = with_two()
    setup = spot_setup("Setup: a new Stratholme instance (Two offline from before the way in), the Right Entrance (2216), the server's clear round "
                       "the attunement's stand, one hop to the stand (34 yd from Dathrohan) on its level, Two back in the group beside One",
                       "live", cl, ATT_STAND, "the attunement's stand, 34 yd from Dathrohan in his hall", ATT_STAND, "the attunement's stand",
                       after=wa, after_chk=wc, two_off=True)
    sa, sc = summon(2000092, "n", cmd=".npc summon 2000092")
    pa, pc = proof_summoned(sn, 2000092)
    lead = [pick_alive(sn, every=0.5, mx=8), w(0.5), mark("ld"),
            lua("if UnitName('target') == '%s' then SendChatMessage('.damage %d 1 %d', 'SAY') return 'lead said' end return 'lead not picked'"
                % (esc(sn), BOTTOM_LEAD, GM_HIT_SPELL),
                "FALLBACK, setup: One's threat lead, one GM hit of %d (spell form, about 5 %% of his 495000; One's own damage, so his threat), said "
                "only while he is selected" % BOTTOM_LEAD), w(1.5), mark("lde")]
    acts = (sa + [w(2)] + pa + engage_here(sn, 2000092) + [hold_until("trtA", 1)] + TWO_IN + [hold_until("trtA", 2.5)] + lead
            + [hold_until("trtA", 12)] + heal_two()
            + [pick_alive(sn, every=0.5, mx=8), hold_until("trtA", 15)] + order_read("ob1", "1")
            + [pick_alive(sn, every=0.5, mx=8), hold_until("trtA", 25.5)] + order_read("ob2", "2")
            + [lua(ORDER_VERDICT, "the order at the Holy Shock: One's threat at read 1 above Two's at read 2, both on the list, nobody else on it"),
               mark("orde")] + heal() + [mark("pe")])
    hs = "spell 25902 by 2000092 "
    ch = [F(att(10812), after="p", before="pe", premise=True,
            quote="the hall's Dathrohan 10812 stays out of the fight (r219: he took One at 10 yd); otherwise cannot judge"),
          E(att(2000092), after="p", before="pe", mn=1, premise=True, quote="the attunement Dathrohan fights One (the pull); otherwise cannot judge"),
          no_trash("attunement", "p", "pe"),
          E("order bottom=two", "lua", after="ob2e", before="orde", mn=1, premise=True,
            quote="SH2 item 24: Two is on his list below One through the Holy Shock: two `.list threat` reads (a+15 and a+25.5, its cast at "
                  "20 s) each list exactly two entries, One and Two, and One's threat at the first is above Two's at the second (neither "
                  "threat falls in the fight, so One is above Two at any moment between the reads); otherwise the bottom is not Two and the "
                  "card cannot judge"),
          # the bracket is read from the logs, not from the clock: no Holy Shock before the first read has ended, none from the second read's
          # mark (MARK_LEAD_MS opens that window 2 s early: a+23.5, the cast came at a+20.0 C++ / a+20.3 rows in r294)
          F(hs.strip(), after="p", before="ob1e", premise=True,
            quote="SH2 item 24: no Holy Shock before the first threat read has its reply (the reads bracket the cast); otherwise cannot judge"),
          F(hs.strip(), after="ob2", before="pe", premise=True,
            quote="SH2 item 24: no Holy Shock from the second threat read on (the reads bracket the cast); otherwise cannot judge"),
          E("spell 25902 by 2000092", any_=["start 25902 by 2000092"], after="p", anchor=att(2000092), plus=18, within=5, mn=1,
            quote="SC4: Holy Shock 25902 at 20 s on the bottom of his list (`sca:75`, `sca:118-133` CastCustomSpell triggered: no `start`, its spell-go "
                  "is read; not ported to the rows = D2)"),
          E(hs + "hit on player-", any_=[hs + "%s on player-" % x for x in GO_WORDS[1:]], after="p", anchor=att(2000092), plus=18, within=5, mn=1,
            quote="SC4 / SH2 item 24: that Holy Shock's target is Two, the bottom of the list: a player that is not One (`player-<guid>` on the wire; "
                  "the reads list only One and Two, and the read's `g=` is Two's guid) (`sca:118-133` ATTACKING_TARGET_BOTTOMAGGRO / 14009246 "
                  "LAST_AGGRO, both Creature::SelectAttackingTarget, fork/1181dev bc500789e)"),
          F(hs + "hit on player [", any_=[hs + "%s on player [" % x for x in GO_WORDS[1:]], after="p", anchor=att(2000092), plus=18, within=5,
            quote="SC4 / SH2 item 24: and not One, the top (before bc500789e BOTTOMAGGRO read (*itr), the top of the list)")]
    s1 = Step("Bottom", "The attunement Dathrohan summoned at One's feet with GM on, W2 at him, GM off and One pulls him as a player; Two sent in "
                        "by the player's bot command, One's threat lead by one GM hit; the threat list read before and after his Holy Shock at "
                        "20 s, which hits Two, the bottom (SC4, SH2 item 24)",
              acts, sc + pc + ch)
    s2 = out_at("", sn, 2000092, "He dies to a gated GM kill (the card leaves no enemy pulled)", pre=[w(0.1)])
    hd = H("Measures SC4's target (SH2 item 24: the core's BOTTOMAGGRO, fork/1181dev bc500789e), W2, W3, X2. st-attunement keeps every other "
           "clause; this card is its Setup and pull with Two on the list below One.",
           "Expected reds: none. A red bottom clause (Holy Shock on One while the reads put Two below him) is the core's BOTTOMAGGRO still "
           "returning the top: on a C++ world through `sca:118-133`, on a rows world through 14009246 (TARGET_T_HOSTILE_LAST_AGGRO), both "
           "Creature::SelectAttackingTarget.",
           "Both runs need a core with bc500789e (w2 e4527f0a1 or later, w1 b10ca5ef8 or later). Guesses for the lab: Two (a warrior bot) runs in "
           "and fights on; One stops swinging after the pull and leads by one GM hit of %d; the reads print `ob1` / `ob2 one= two= n= g=` "
           "and `order bottom=two ...` in the lua log, and the Holy Shock's `player-<n>` is the reads' `g=`." % BOTTOM_LEAD)
    add("st-attunement-bottom", "Balnazzar",
        "Stratholme: the attunement Dathrohan's Holy Shock on the bottom of his list -- Two below One (SC4, SH2 item 24)",
        finish(setup, [s1, s2]), 240, "both", hd, companion=["Two"], setup_reason=TWO_SETUP_WHY % ("2", "one server clear", 240),
        trash_why=trash_why("attunement", len(cl)))


def card_postmaster():
    # r226 (i2): each postbox is locked by its own key item (Lock.dbc type 1: 176353 lock 1084 -> 13307, 176352 lock 1083 -> 13306, 176346 lock
    # 1079 -> 13302); the click was `Acted(Interact)` with no Opening. The keys are player setup, said; there is no 12382 for a postbox.
    keys = [SELF_PICK, w(0.5)]
    for key_item, what in ((13302, "176346 (box 45220, lock 1079)"), (13306, "176352 (box 47276, lock 1083)"), (13307, "176353 (box 47277, lock 1084)")):
        keys += [say(".additem %d" % key_item, "FALLBACK, setup: the key %d of the postbox %s (Lock.dbc type 1)" % (key_item, what)), w(1)]
    b1 = BOXES[0]
    cl = cover_clears("postmaster", "the three postboxes' streets (CLEAR postmaster)")
    # FD1: the points by the boxes are meant at the box's own z (130 / 131 were 2.3 yd under the street at box 47277); r219 (i2, i3 `out of
    # range` on box 1): One stands 2.5 yd from the box, in the click's reach
    setup = spot_setup("Setup: a new Stratholme instance, the Right Entrance (2216), the server's clear of the three postboxes' streets, one hop to 2.5 yd "
                       "from the first box on its level, W2 at the nearest Ghostly Citizen, the three postbox keys given", "live", cl,
                       (BOX_AT[b1][0], BOX_AT[b1][1] - 2.5, BOX_Z[b1]), "2.5 yd from the box %d" % b1, (BOX_AT[b1][0], BOX_AT[b1][1], BOX_Z[b1]),
                       "the postbox %d" % b1, w2=w2_citizen(BOX_AT[b1]), after=keys)
    # r277 (w2-20261108-175935, the debug rerun) and four runs before it: after every completed Opening the Postmen's Wailing Dead 7713
    # (18:00:55.890) cut One's `.modify hp` maximum to 2349 (the aura re-reads his stamina) and their melee killed him (18:00:59.174,
    # `hp- player 0/2349`); a dead One's next click starts no Opening (benilla cast_send.rs:358, TryCast's dead rung, no packet), so box 2
    # and 3 never opened. No key and no lock was refused. The profile's god now stays on (head(), SHEET 4): the hits still land, he does
    # not die; no clause here judges his death (PM3's kill line is recorded only).
    steps = []
    for i, b in enumerate(BOXES, 1):
        bx, by = BOX_AT[b]
        acts = gm_on()
        if i > 1:
            # the walk between the boxes is not the subject (PM1 is the click): one hop to 2.5 yd from the box, its street cleared
            acts += [say(gxyz(bx, by - 2.5, BOX_Z[b], "2.5 yd from the box %d" % b),
                         "FALLBACK, setup: one hop to 2.5 yd from the postbox %d (its street cleared in the Setup)" % b), w(3)]
        # r237 (i2 postmaster): the box's Opening is 17432 (not the gate key's 3366); box 1's was interrupted (`cast failed 17432 reason 0x23`) by a
        # summoned Broken Cadaver 10383 (attack 01:54:24.850), box 2's by a Patchwork Horror 10414's melee (01:55:51.041). r269
        # (st-r269-cards-20261108.md case 5): the GM `.die` picks missed a Broken Cadaver (box 1, its melee broke the Opening) and box 3 was
        # clicked from 4.0 yd (no Opening). Now: the Horrors by `.die`, then two GM-off sweeps of 20 yd round One (the hop put him 2.5 yd from
        # the box), GM stays off; the click, the 5 s Opening and the Postmen (+3 s) in 10.5 s; no sweep in the cast.
        ca, cc = SC.aoe_at(K, None, "", 20, 50000, "x%d" % i, passes=2, gm_back=False, at=(bx, by - 2.5, BOX_Z[b]),
                           must=[("the box %d" % b, (bx, by, BOX_Z[b]), 0.0)], never=boss_never((bx, by - 2.5, BOX_Z[b]), 20))
        acts += sweep(10414, 2, "box %d" % b) + ca
        acts += [mark("b%d" % i), click_object(b, "a player clicks the postbox %d with its key in the bags (PM1)" % b), w(10.5), mark("b%de" % i)]
        chk = cc + [E("start 17432 by player", after="b%d" % i, within=2, mn=1, premise=True,
                      quote="the click started the key's Opening 17432 (One within 2.5 yd of the box; r269 box 3 from 4.0 yd started none)"),
               # the window is the Opening's 5 s (+0.5), not to b<i>e: the Postmen come at +8 s and may attack One
               F("attack start by", after="b%d" % i, within=5.5, premise=True,
                 quote="nothing attacked One in the 5 s Opening (r269 box 1: a Broken Cadaver 10383's melee broke it, 0x23)"),
               E("spell 17432 by player hit on", after="b%d" % i, before="b%de" % i, mn=1, premise=True,
                 quote="the key's Opening 17432 completed at the postbox %d (`spell 17432 by player hit on`, r237: the box's Opening is 17432, 3366 is the gate key's); "
                       "otherwise PM1 cannot be judged" % b),
               E("seen 11142 hp", after="b%d" % i, before="b%de" % i, mn=3, per_unit=True, quote="PM1: three Undead Postmen 11142 at the user (`str:40-68`, gameobject_scripts -> 3290001, `rows:677-679`)")]
        if i < 3:
            chk.append(F("seen 11143 hp", after="b%d" % i, before="b%de" % i, quote="PM2: no Postmaster Malown at box %d (`str:50-57`)" % i))
        else:
            chk.append(E("seen 11143 hp", after="b%d" % i, before="b%de" % i, mn=1, quote="PM2: the third box brings Postmaster Malown 11143 (`str:50-57`, slot 9 = 3)"))
            # wave 1 (st-wave1-reds-20261108.md 2b): 24627 summons Malown already fighting the summoner, so his aggro line comes as he appears,
            # in this box's window (w1 rows 18:54:13.252, w2 C++ 19:01:50.732, both before the Malown step's `p`)
            chk.append(E("Prepare to be Malowned", "chat", after="b%d" % i, before="b%de" % i, mn=1, mx=1,
                         quote="PM3: his aggro line as he appears (`pm:64-80` Aggro / 1114301, `rows:371`; 24627 summons him onto the user already fighting)"))
        acts += [mark("pk%d" % i)] + kills([(NM(11142), 11142)] * 3, str(i), 1) if i < 3 else []
        steps.append(Step("Box%d" % i, "One clicks the postbox %d: %s" % (b, "three Postmen" if i < 3 else "three Postmen and Postmaster Malown (PM1, PM2)"), acts, chk))
    nm = NM(11143)
    # wave 1 (2b): he arrives fighting, so no `attack start by 11143` comes; the step waits for his first melee on One
    # r294 (st-r294-reds-20261108.md, w1 / w2-20261108-200817): both recorded kill-line windows had no chat line at all, so the judge could
    # not tell silence from a dead log (`nelze`). A `.gps` read inside each window (gps_probe) puts a line there; the kill line stays recorded.
    s4 = pull_at("", nm, 11143, 8, [E("You've been MALOWNED", "chat", after="p", before="pe", mn=0, quote="PM3: his kill line in the fight (recorded: no player dies to him)")],
                 "Malown, summoned onto One at the third box, fights him (his aggro line is judged in Box3, PM3)", step="Malown", heal_at=(4,),
                 first="melee by 11143 on ", mids=[(2, gps_probe("pg"))])
    s5 = out_at("", nm, 11143, "Malown dies to a gated GM kill (his kill line is recorded only: no player dies to him)",
                checks=[E("You've been MALOWNED", "chat", after="d", before="dgx", mn=0,
                          quote="PM3: his kill line comes when he kills a unit (`pm:72-76` KilledUnit / 1114302 event 5, `rows:372`); the card kills no player, "
                                "so it is recorded, not asserted (a gated `.die` of Malown is no kill of his)")])
    s5.actions += gps_probe("dg") + [mark("dgx")]
    hd = H("Measures W2, W3, X2, PM1-PM3 (PM4 recorded: his chance spells need no assertion).", "Expected reds: none.",
           "Guesses for the lab: the Postmen at box 1 and 2 are killed by `.die` (said) so the next box starts clean; W2 is read at the Ghostly Citizen nearest the first box (the module's postbox has no unit of its own).")
    add("st-postmaster", "_events", "Stratholme: Postmaster Malown -- three postboxes, three Postmen each, Malown at the third, his lines (PM1-PM3)",
        finish(setup, steps + [s4, s5]), 360, "both", hd, trash_why=trash_why("postmaster", len(cl)))


def card_unforgiven():
    ux, uy, uz = UNF_SPOT
    # FD1: 25 / 30 yd west of the spot (3687.6 / 3682.6 -3429.3) has no floor (vmapfloor: terrain only, 82 yd down); the spot stands in a
    # north-south street, and its south side has floor all the way out (the north side has a gap at 20-24 yd)
    wx, wy, wz = off_spot(ux, uy, uz, 30.0, 270.0, "30 yd from the Unforgiven's spot")
    # the stand 14.5 yd out on that floor ray, outside the 10 yd trigger (D13) and inside at_subject's 15 yd
    sx, sy = round(ux + (wx - ux) * 14.5 / 30.0, 2), round(uy + (wy - uy) * 14.5 / 30.0, 2)
    cl = cover_clears("unforgiven", "the street round the Unforgiven's spot (CLEAR unforgiven)")
    setup = spot_setup("Setup: a new Stratholme instance, the Right Entrance (2216), the server's clear round the Unforgiven's spot, one hop 14.5 yd from it on "
                       "its level (outside his 10 yd trigger), W2 at the nearest Ghostly Citizen", "live", cl, (sx, sy, wz),
                       "14.5 yd from the Unforgiven's spot, outside his 10 yd trigger", UNF_SPOT, "the Unforgiven's spot", w2=w2_citizen(UNF_SPOT))
    s1 = Step("Spot", "GM off, One walks to within 10 yd of the spot: the Unforgiven and four phantoms (UF1)",
              player() + [mark("s"), walk_to(ux, uy, "a player's walk onto the spot"), w(4), mark("sx")],
              [E("seen 10516 hp", after="s", before="sx", mn=1, mx=1, quote="UF1: the Unforgiven 10516 within 10 yd of 3712.6 -3429.3 (`inst:Update`, `inst:76` / 3291037 -> 3291036, `rows:1144-1150`, D13)"),
               E("seen 10387 hp", after="s", before="sx", mn=4, mx=4, per_unit=True, quote="UF1: and four Vengeful Phantoms 10387")])
    s2 = Step("Out", "One walks out to 30 yd and back in: nothing new comes (UF2)",
              [mark("s2"), walk_to(wx, wy, "a player's walk out to 30 yd"), w(3), walk_to(ux, uy, "and back in"), w(4), mark("s2x")],
              [E("seen 10516 hp", after="s2", before="s2x", mn=0, mx=0, quote="UF2: once an instance: no second Unforgiven (`TYPE_UNFORGIVEN`, slot 10 = 3)"),
               E("seen 10387 hp", after="s2", before="s2x", mn=0, mx=0, quote="UF2: and no new phantom")])
    ks = [mark("dk")] + [] + [gm_on()[0], w(1)]
    for nmx, ent in ((NM(10516), 10516), (NM(10387), 10387)):
        ks += kills([(nmx, ent)] * (1 if ent == 10516 else 4), "u%d" % ent, 1)
    s3 = Step("Kill", "GM kills the Unforgiven and his phantoms (the card leaves no enemy pulled)", ks, [])
    hd = H("Measures W2, W3, X2, UF1, UF2.", "Expected reds: none (D13 is the trigger's range: 10 yd on the C++, 10 on the rows, the card walks to the centre).",
           "Guesses for the lab: the Unforgiven and four phantoms appear within 4 s of the walk-in.")
    add("st-unforgiven", "_events", "Stratholme: the Unforgiven -- the walk-in, once per instance (UF1, UF2)",
        finish(setup, [s1, s2, s3]), 260, "both", hd, trash_why=trash_why("unforgiven", len(cl)),
        setup_reason="the walk-ins of Spot and Out are the subject: UF1 is the 10 yd trigger fired by a player's walk, UF2 the walk out to 30 yd and back (D13)")


def card_traps():
    ax, ay, az = TRAP_A
    # FD1: 8 yd south of a trap (y - 8) is past its room's south wall (vmapfloor: no floor, terrain 65-89 yd down); east and west are the
    # gates (9 yd off), north is the wall at 8-9 yd: the stand is 8 yd north-east, in the room, on its floor
    tax, tay, taz = off_spot(ax, ay, az, 8.0, 45.0, "8 yd from trap A")
    cl = cover_clears("trapA", "trap A's room (CLEAR trapA)", tag="ta")
    setup = spot_setup("Setup: a new Stratholme instance, the Right Entrance (2216), the server's clear round trap A, one hop 8 yd from trap A on its level, "
                       "W2 at the nearest Ghostly Citizen, GM on", "live", cl, (tax, tay, taz), "8 yd north-east of trap A, in its room", TRAP_A, "trap A",
                       w2=w2_citizen(TRAP_A))
    a0, c0 = dr(47282, "t0", 0, "RT4", "GM on, One on the spot: the gate 47282 stays open (`inst:850`, map_player_script flags 7)")
    s1 = Step("GMSpot", "GM on, One stands on trap A: nothing fires (RT4)", gm_on() + [walk_to(ax, ay, "onto trap A"), w(4)] + a0 + door_read(47281, "t0b"),
              c0 + [door_check("t0b", 0, "RT4: and 47281")])
    r1, rc1 = dr(47282, "t1", 1, "RT1", "the gate 47282 is shut 2 s after a player steps on trap A (`inst:840-860` / 3291029, `rows:1041-1100`, D12)", within=3)
    r1b = door_read(47281, "t1b")
    s2 = Step("SpotA", "One steps off trap A, GM off, and steps onto it as a player: both gates shut, thirty critters come (RT1)",
              # r219: GM went off while One still stood on trap A (the GMSpot step's place), so the trap fired before the mark `s`
              [walk_to(tax, tay, "One steps off trap A, still a GM"), w(3)] + player() + [w(1), mark("s"), walk_to(ax, ay, "a player steps onto trap A"), w(2)]
              + r1 + r1b + [w(2), mark("sx")] + near("cr", 12),
              rc1 + [door_check("t1b", 1, "RT1: and 47281 `GO State` 1")] + [E("seen 10441 hp", "wire", any_=["seen 10461 hp", "seen 10536 hp"], after="s", before="sx", mn=30, per_unit=True, quote="RT1: thirty plagued critters 10441 / 10461 / 10536 within 8 yd")])
    s3 = Step("Critters", "GM on again: the thirty critters are left alone, the card waits for the gates", gm_on() + [w(1)], [])
    a2, c2 = dr(47282, "t2", 0, "RT2", "the gates open again 20 s after the trap (`inst:1071-1090`, the chain +20 s)")
    s4 = Step("Open", "20 s after the trap the gates open (RT2)", [w(18), mark("t2w")] + a2 + door_read(47281, "t2b"), c2 + [door_check("t2b", 0, "RT2: and 47281")])
    a6, c6 = dr(47282, "t6", 0, "RT6", "a trap that fired stays quiet: the gate 47282 stays open on a second step (`inst:850-858`, slots 15 / 16)")
    # r219: the step played under the Critters step's GM on, so a quiet trap proved nothing; the second step onto it is a player's
    s5 = Step("Again", "One walks off trap A (GM on), GM off, and a player steps back onto it: nothing fires (RT6)",
              [walk_to(tax, tay, "off, still a GM"), w(3)] + player() + [w(1), mark("s2"), walk_to(ax, ay, "a player steps onto trap A again"), w(4)] + a6, c6)
    out_a, out_c = stage_marks("undead", "u")
    s6 = Step("Out", "One goes out to Eastern Plaguelands and in again by 2214 (the Back Entrance, X1), within 15 s", gm_on() + out_a, out_c)
    bx, by, bz = TRAP_B
    tbx, tby, tbz = off_spot(bx, by, bz, 8.0, 45.0, "8 yd from trap B")
    # trap B needs neither Barthilas nor the gauntlet gate (the trap reads a player on its spot, `inst:840-860`; a hop passes
    # the gate): the server's clear round it, one hop 8 yd from it on its level
    za, zc = SC.setup(cover_clears("trapB", "trap B's room (CLEAR trapB)", tag="tb"),
                      SC.at_subject(K, gxyz(tbx, tby, tbz, "8 yd from trap B"), "FALLBACK, setup: one hop 8 yd from trap B on its floor (one teleport, the clear is done)",
                                    "b", spot=TRAP_B, what="trap B"))
    s7 = Step("SpotB", "GM on, the server's clear round trap B, one hop 8 yd from it on its level, then GM off onto trap B (RT3)",
              gm_on() + za + player() + [mark("sb"), walk_to(bx, by, "onto trap B"), w(3)] + door_read(49006, "t3") + door_read(48786, "t3b") + [mark("sbx")],
              zc + [door_check("t3", 1, "RT3: trap B shuts 49006 (`inst:840-860` / 3291035, cond 329133)"), door_check("t3b", 1, "RT3: and 48786"),
                                          E("seen 10441 hp", "wire", any_=["seen 10461 hp", "seen 10536 hp"], after="sb", before="sbx", mn=30, per_unit=True, quote="RT3: thirty critters at trap B")])
    a3, c3 = dr(49006, "t4", 0, "RT2", "trap B's gates open again 22 s later (`inst:1071-1090`)")
    s8 = Step("OpenB", "22 s after trap B the gates open (RT2)", [w(20)] + a3 + door_read(48786, "t4b"), c3 + [door_check("t4b", 0, "RT2: and 48786")])
    hd = H("Measures W2, W3, X1, X2, RT1-RT4, RT6 (RT5 is E: One has no pet).", "Expected reds: none (D12 is the trap's radius, 5.5 yd on the C++, 6 yd on the rows; the card stands on the spot).",
           "Guesses for the lab: the critters are not killed (the gate reads do not depend on them; the leftovers at trap A are left to despawn); the gate guids 47282 / 47281 (trap A) and 49006 / 48786 (trap B) are from the SHEET; "
           "trap B is reached by one hop after its room's clear (no Barthilas, no gauntlet gate:).")
    add("st-traps", "_events", "Stratholme: the rat traps -- trap A and B, the gates, the cool-down, a GM sets nothing off (RT1-RT4, RT6)",
        finish(setup, [s1, s2, s3, s4, s5, s6, s7, s8]), 420, "both", hd, trash_why=trash_why("trapA", len(cl), "; trap B's room by its own clear in SpotB"),
        setup_reason="the 8 yd walks onto trap A and trap B are the subject: RT1 / RT3 / RT6 are the trap fired by a player's step, RT4 a GM's step")



def use_blaster(c):
    """Egan's Blaster on the target. r219 (CZ6 / CZ7 on both modes): `blaster used` and no cast -- the item's spell waited on a targeting
    cursor nobody completed; SpellTargetUnit('target') completes it (benilla has both), and the read says whether a cursor was up.
    r237 (i2 citizens, 5 runs: no `start 17368`, no `cast failed`): benilla drains `UseContainerItem` a frame later (drain.rs:246), so a
    `SpellIsTargeting()` in the same chunk is always false and `cursor=none` proved nothing. The attempt is now three chunks: the item is used
    (the cast events armed), a second later a cursor is completed on the target, and a second after that, if the client saw no cast event and no
    cursor (SPELLCAST_START / STOP / FAILED), a said FALLBACK `.cast 17368` casts the Blaster's spell on the selected citizen (a GM command, setup).
    The path that fired is written: `blaster=use` (the item route cast) or `blaster=cast` (the fallback did); the debug rerun's `ui_items:` /
    `ui_action:` lines and the wire tell a benilla item-use defect from a refusal (REVIEW-sh-r237 C3).
    r242 (i2 citizens): the Blaster 13289 is InventoryType 26 (ranged); the setup wears it by a played bag right-click (the equip starts a 30 s cooldown
    on 17368) and the use is `UseInventoryItem(18)`, the worn item's use (the bag scan found nothing once it was worn: `no blaster item`). "No item" is
    slot 18 not holding it. If the FALLBACK ever shows `cast failed 17368 reason 0x3c` (SPELL_FAILED_NOT_READY), the equip was less than 30 s earlier; it
    does not mean the script refused the spell."""
    return [lua("if not trtBF then trtBF = CreateFrame('Frame') trtBF:RegisterEvent('SPELLCAST_START') trtBF:RegisterEvent('SPELLCAST_STOP') "
                "trtBF:RegisterEvent('SPELLCAST_FAILED') trtBF:RegisterEvent('SPELLCAST_INTERRUPTED') trtBF:RegisterEvent('SPELLCAST_CHANNEL_START') "
                "trtBF:SetScript('OnEvent', function() trtBC = (trtBC or '') .. event .. ' ' end) end trtBC = nil trtBT = nil trtBX = nil "
                "local l = GetInventoryItemLink('player', 18) if l and string.find(l, 'Egan') then "
                "UseInventoryItem(18) trtBX = true return 'blaster item used (worn, slot 18; the cursor, if any, comes a frame later) tgt=' .. tostring(UnitName('target')) .. ' in30=' .. tostring(CheckInteractDistance('target', 4)) "
                ".. ' combat=' .. tostring(UnitAffectingCombat('player')) end return 'no blaster item'", c),
            w(1.2),
            lua("if SpellIsTargeting() then SpellTargetUnit('target') trtBT = true return 'blaster cursor=target' end return 'blaster cursor=none'",
                "the use's targeting cursor, a frame or more after the use (benilla's drain), completed on the target"),
            w(1.2),
            lua("if not trtBX then return 'blaster none: no item' end if trtBC or trtBT then return 'blaster=use events=' .. tostring(trtBC) .. ' cursor=' .. tostring(trtBT) end "
                "SendChatMessage('.cast 17368', 'SAY') return 'blaster=cast'",
                "FALLBACK, a GM `.cast 17368` on the selected citizen, said only when the item route showed the client no cast event and no cursor (the path is logged: "
                "blaster=use / blaster=cast)")]


def blaster_rec(a, b, what):
    # REVIEW-sh-r237 C3: the said `.cast 17368` proves the script's answer to 17368 from a player (SpellHit), not the played use of the item
    # (SHEET 7 row 2: the Blaster is played). The played use is its own clause: red whenever the fallback cast, so a GM cast never makes the
    # step green. 17368 is an instant channel (castingTimeIndex 1, AttributesEx 0x4): the item route shows the client SPELLCAST_CHANNEL_START
    # (or a cursor); a pre-start refusal shows nothing (benilla fires SPELLCAST_FAILED for a showing cast only), so `blaster=cast` names no
    # culprit by itself: the debug log's `ui_items:` / `ui_action: cast 17368` line and the wire's `cast failed 17368` do.
    return [E("blaster=", "lua", after=a, before=b, mn=1, premise=True, quote="the Blaster attempt wrote its path (`blaster=use` or `blaster=cast`; none: the Blaster is not worn); otherwise %s cannot be judged" % what),
            E("blaster=use", "lua", after=a, before=b, mn=1, quote="%s, played: the Blaster is used as a player, the item route reached a cast (SPELLCAST_CHANNEL_START or another cast event) or a "
                                                                  "targeting cursor, completed on the target (r237). Red with `blaster=cast`: the GM fallback cast, and %s's clauses then prove the "
                                                                  "script's answer to 17368, not the player's use" % (what, what)),
            E("blaster=cast", "lua", after=a, before=b, mn=0, quote="recorded (r237): the item route showed the client no cast event and no cursor, and the said FALLBACK `.cast 17368` cast it. Not a "
                                                                  "verdict on its own: benilla's `UseInventoryItem` (the debug `ui_items: use equipped item, lua slot 18 (wire 255/17)` / `ui_action: cast 17368` lines) or a refusal the server "
                                                                  "sent (`cast failed 17368` on the wire before the say) tells which; `reason 0x3c` = the equip was less than 30 s earlier, not a script refusal (r242)")]


def card_citizens():
    cz = unit_at(CIT_W2)
    ent = cz[1]
    cn, rs, fs = NM(10385), NM(11122), NM(11136)
    # r242 (i2 citizens): the Blaster 13289 is InventoryType 26 (ranged): a bag right-click wears it (the client's equip fork, CMSG_AUTOEQUIP_ITEM), the
    # server refuses a bag use (SpellHandler.cpp:78-84) and the equip starts a 30 s cooldown on 17368 (Player.cpp:21337). So it is worn once here, played,
    # and the Blaster steps use slot 18. The Blaster step comes after Emotes, Pull (>= 19 s window), Dance and Rude (>= 12 s): well over 30 s after
    # this equip on every path, so no wait is added.
    pre = [SELF_PICK, w(0.5), say(".additem 13289", "FALLBACK, setup: Egan's Blaster 13289 (SHEET 1.21)"), w(1),
           mark("bw0"),
           lua("for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
               "if l and string.find(l, 'Egan') then UseContainerItem(b, s) return 'blaster equip' end end end return 'blaster equip: no item'",
               "a player's right-click on the Blaster in the bags: an equippable quest item (InventoryType 26) is worn in the ranged slot (the client's equip fork); "
               "the server starts its 30 s equip cooldown on 17368 (Player.cpp:21337)"),
           w(1.5),
           lua("local l = GetInventoryItemLink('player', 18) return 'blaster worn=' .. ((l and string.find(l, 'Egan')) and 'yes' or 'no')"),
           mark("bw1"),
           say(".quest add 5282", "FALLBACK, setup: quest 5282 (SHEET 1.21)"), w(1)]
    pre_chk = [E("blaster worn=yes", "lua", after="bw0", before="bw1", mn=1, premise=True,
                 quote="the Blaster is worn in the ranged slot 18 after the setup's bag right-click (r242: InventoryType 26, the use is the worn item's); otherwise the Blaster steps cannot be judged")]
    cl = cover_clears("citizens", "the street round the Ghostly Citizen %d (CLEAR citizens; the citizens and souls are faction 7, not hostile to players: "
                                  "the clear keeps them)" % CIT_W2)
    setup = subject_setup("Setup: a new Stratholme instance, the Right Entrance (2216), the server's clear of the street (the citizens and souls stay), one hop "
                          "to a Ghostly Citizen on his level (W2 at him), Egan's Blaster and quest 5282 given", "live", CIT_W2, cl, after=pre, after_chk=pre_chk,
                          back=False)
    s1 = Step("Emotes", "Out of a fight, One waves at a Ghostly Citizen: he answers (CZ3)",
              player() + [pick(cn, every=0.5, mx=8), mark("s"), lua("DoEmote('WAVE') return 'wave'", "a player's /wave at the citizen"), w(3), mark("sx")]
              # round 2 (2026-11-08): the other emote answers of `str:260-289` ReceiveEmote, each its own window: /bow -> bow 2, /kiss -> flex 23,
              # /dance out of a fight -> dance 10 (the evade is only for a citizen in a fight, `str:264-272`)
              + [pick(cn, every=0.5, mx=8), mark("eb"), lua("DoEmote('BOW') return 'bow'", "a player's /bow at the citizen"), w(3), mark("ebx"),
                 pick(cn, every=0.5, mx=8), mark("ek"), lua("DoEmote('KISS') return 'kiss'", "a player's /kiss at the citizen"), w(3), mark("ekx"),
                 pick(cn, every=0.5, mx=8), mark("ed"), lua("DoEmote('DANCE') return 'dance'", "a player's /dance at the citizen out of a fight"), w(3), mark("edx")],
              [E("emote 3 by 10385", any_=["emote 3 by 10384"], after="s", before="sx", mn=1,
                 quote="CZ3: the citizen waves back (EMOTE_ONESHOT_WAVE 3: `str:279-281` HandleEmoteCommand / 1038411, 1038511 command 1 emote 3, `rows:311`, "
                       "`rows:322`): an animation, so the wire's `emote 3 by <entry>`, not a chat line"),
               E("emote 2 by 10385", any_=["emote 2 by 10384"], after="eb", before="ebx", mn=1,
                 quote="CZ3: /bow: the citizen bows back (EMOTE_ONESHOT_BOW 2, `str:282-284` / 1038412, 1038512 emote 2, `rows:473`, `rows:489`)"),
               E("emote 23 by 10385", any_=["emote 23 by 10384"], after="ek", before="ekx", mn=1,
                 quote="CZ3: /kiss: the citizen flexes (EMOTE_ONESHOT_FLEX 23, `str:285-287` / 1038413, 1038513 emote 23, `rows:474`, `rows:490`)"),
               # r294 (w1-20261108-200817 rows, 20:14:15.862 `emotestate 10385 0 -> 10`): the rows' EMOTE command sets the state id as
               # UNIT_NPC_EMOTESTATE (sh-rows header 15: no row sends a state emote once as SMSG_EMOTE), so on the rows the dance is the
               # state change, on the C++ the one-shot `emote 10` (HandleEmoteCommand)
               E("emote 10 by 10385", any_=["emote 10 by 10384", "emotestate 10385 0 -> 10", "emotestate 10384 0 -> 10"], after="ed", before="edx", mn=1,
                 quote="CZ4: /dance out of a fight: the citizen dances (EMOTE_STATE_DANCE 10, `str:264-272` else-branch HandleEmoteCommand / 1038414, "
                       "1038514 emote 10, `rows:475`, `rows:491`, the state set, sh-rows header 15)"),
               F("attack start by 10385", any_=["attack start by 10384"], after="s", before="edx",
                 quote="CZ3, CZ4: no emote out of a fight starts one (the answers are animations, `str:260-289`)")])
    s2 = pull_at("", cn, 10385, 24, [Wn("CZ1", 10385, 16336, 19, 22, "Haunting Phantoms 16336 every 20 s (`str:240-255` / 1038401, 1038501, `rows:308`, `rows:319`)")],
                 "One pulls a citizen: Haunting Phantoms (CZ1)", step="Pull", heal_at=(10, 18))
    # r302 (w2-20261108-213846, st-r302-reds-20261108.md): the Pull's one Haunting Phantoms was resisted (wire 21:40:28.062 `spell 16336 by 10385
    # Resist on player`): a level-57 citizen hits a level-60 One 87 % of the time (Object.cpp:4072-4079 94 - (3 - 2) * 7; 80 % by a level 56;
    # 5 of 17 runs so far), and the Dance's evade (CZ4) ended the fight before the next cast. The fight is held until One's `.list auras` shows
    # 16336 (every 2 s, up to 13 reads: the next cast at a+39..a+42, `str:250-254` cast_Haunting = 20000 whatever the hit / 1038401, 1038501
    # every 20 s); the Haunting windows run from that read (trtHZ), not from trtA.
    # r306 (w2-20261108-223532): both casts in the 26 s were resisted (wire 22:37:14.211 and 22:37:34.294 `spell 16336 by 10385 Resist on
    # player`; with r302 7 first casts of 19 runs resisted, about a third, so one cast in three misses, not 13 %). The wait now covers five casts
    # (a+19..a+22 and every 20 s on: 42 reads of 2 s from cz1w, about a+24, reach a+108 > the fifth cast's land at a+102): five misses in a row
    # are under 1 % at a third each. A curse still `off` after that is the premise's `cannot judge`, never weaker.
    s2.actions += [SELF_PICK, w(0.5),
                   lua("if not TRTHF then TRTHF = CreateFrame('Frame') TRTHF:RegisterEvent('CHAT_MSG_SYSTEM') TRTHF:SetScript('OnEvent', function() "
                       "local m = tostring(arg1 or '') if string.find(m, 'id: 16336 ', 1, true) then TRTHI = true end end) end TRTHI = nil return 'curse armed'"),
                   mark("cz1w"),
                   until("return TRTHI and true or false", every=2, mx=42, sayc=".list auras",
                         c="FALLBACK, a GM read: One's auras every 2 s until Haunting Phantoms 16336 is among them (a resisted curse waits for the next cast, 20 s on)"),
                   stamp("trtHZ"),
                   lua("return 'cz1 curse=' .. (TRTHI and 'on' or 'off')"), mark("cz1x")]
    s2.checks += [E("cz1 curse=", "lua", after="cz1w", before="cz1x", mn=0,
                    quote="recorded (r302): whether Haunting Phantoms 16336 is on One after the Pull (`off`: five casts resisted; the Haunting premise then says so)")]
    s3 = Step("Dance", "In the fight One dances at the citizen: he evades the first time (CZ4)",
              [pick_alive(cn, every=0.5, mx=8), w(0.5), mark("s"),
               lua("if UnitName('target') == '%s' then DoEmote('DANCE') return 'dance' end return 'dance skipped'" % esc(cn),
                   "a player's /dance at the citizen in a fight, said only while he is the target (r226: the emote ran a frame after the pick, at One himself)"),
               w(6), mark("sx"),
               lua("return 'cz4 combat=' .. tostring(UnitAffectingCombat('target') and true or false)"), mark("cz4")],
              [E("You dance with %s" % cn, "chat", after="s", before="sx", mn=1, premise=True,
                 quote="the dance went to the citizen (the chat line `You dance with %s`; with no target it reads `You burst into dance.`); otherwise CZ4 cannot be judged" % cn),
               E("cz4 combat=false", "lua", after="sx", within=3, mn=1, quote="CZ4: six seconds after the dance the citizen is at home (`str:264-270` / 1038440, 1038442; D18)"),
               E(att(10405), after="s", before="cz4", mn=0,
                 quote="recorded (r219): a Plague Ghoul 10405 (a walker) joined the fight on a run where the citizen did not evade; a joiner keeps him in combat")])
    other = None
    for g, v in sorted(SPAWN.items()):
        if v[5] in (10384, 10385) and g != CIT_W2 and math.hypot(v[0] - cz[3], v[1] - cz[4]) > 6:
            other = (g, v)
            break
    # round 2 (2026-11-08), CZ2: Haunting Phantoms 16336 on One fires one phantom after a drawn period: the C++ draws 30-90 s at the apply
    # (`aur:166-184` spell_haunting_phantoms, SetPeriodicTimer urand(30, 90) s; each tick casts 16334 or 16335 by One on himself), the rows pick one
    # of 30, 50, 70, 90 s (aura_event_script 16336, 3291040-3291045). trtHZ is the read that saw the aura, 0.1-5.6 s after it landed: no phantom before trtHZ+24 (the apply + 24.1..29.6), one by trtHZ+94 (the apply + 94.1..99.6).
    hza, hzc = self_auras("hz")
    sH = Step("Haunting", "One stands with Haunting Phantoms 16336 on him (the citizen at home): a phantom 30-90 s after the curse (CZ2)",
              [mark("hs")] + hza + [hold_until("trtHZ", 24), mark("h0"), hold_until("trtHZ", 94), mark("h1")] + gm_on()
              + sweep(10388, 2, "a Spiteful Phantom of 16334") + sweep(10389, 2, "a Wrath Phantom of 16335") + [w(1)],
              hzc + [E("id: 16336 ", "chat", after="hz", before="hze", mn=1, premise=True,
                       quote="One still has Haunting Phantoms 16336 from the Pull (`.list auras`); otherwise CZ2 cannot be judged"),
                     F("spell 16334 by player", any_=["spell 16335 by player"], after="hs", before="h0",
                       quote="CZ2: no phantom before 30 s of the curse (`aur:171` urand(30, 90) s / the rows' shortest period 30 s)"),
                     E("spell 16334 by player", any_=["spell 16335 by player"], after="h0", before="h1", mn=1,
                       quote="CZ2: a phantom 16334 (Spiteful, 10388) or 16335 (Wrath, 10389) 30-90 s after the curse (`aur:174-184` / aura_event_script 16336, 3291040-3291045)")])
    # round 2 (2026-11-08), CZ5's far half: /rude out of melee reach is answered by the rude emote 14, no Slap (`str:273-278`
    # CanReachWithMeleeAutoAttack else HandleEmoteCommand(EMOTE_ONESHOT_RUDE) / 1038441, 1038541 cond 329102, `rows:480`, `rows:496`). It comes
    # before the near /rude: the Slap makes the citizen hostile (r237).
    sR = Step("RudeFar", "One, 16 yd back from a second citizen, is rude at him: the rude emote back, no Slap (CZ5)",
              gm_on() + [say(".go creature %d" % other[0], "FALLBACK, setup: beside a second Ghostly Citizen"), w(4)] + player()
              + [A({"step_back": 8}, "a player's step back out of the citizen's reach"), A({"step_back": 8}, "a player's step back out of the citizen's reach"), w(1),
                 pick(NM(other[1][5]), every=0.5, mx=8), w(0.5), lua("return 'rudefar=' .. (CheckInteractDistance('target', 3) and 'in10' or 'out10')"),
                 mark("rf"), lua("DoEmote('RUDE') return 'rude far'", "a player's /rude from out of reach"), w(3), mark("rfx")],
              [E("rudefar=out10", "lua", after="rf", within=1, mn=0, quote="recorded: One stands beyond 9.9 yd of the citizen (CheckInteractDistance 3)"),
               E("You make a rude gesture at", "chat", after="rf", before="rfx", mn=1, premise=True,
                 quote="the /rude went to a citizen (`You make a rude gesture at <name>.`); otherwise CZ5's far half cannot be judged"),
               E("emote 14 by 10385", any_=["emote 14 by 10384"], after="rf", before="rfx", mn=1, mx=1,
                 quote="CZ5: out of reach the citizen answers with the rude emote 14 (`str:276-277` / 1038441, 1038541, `rows:480`, `rows:496`)"),
               F("start 6754 by 1038", after="rf", before="rfx", quote="CZ5: and does not slap from out of reach (`str:273-275` CanReachWithMeleeAutoAttack)")])
    s4 = Step("Rude", "One is rude at a second citizen within 3 yd: he slaps (CZ5)",
              gm_on() + [say(".go creature %d" % other[0], "FALLBACK, setup: beside a second Ghostly Citizen"), w(4)] + player() + [pick(NM(other[1][5]), every=0.5, mx=8),
                                                                                                                                     mark("s"), lua("DoEmote('RUDE') return 'rude'", "a player's /rude"), w(3), mark("sx"),
                                                                                                                                     w(5, "r226 (CZ6): the Slap 6754 stuns One about 3 s; the next step starts once it is gone")],
              [E("start 6754 by %d" % other[1][5], after="s", before="sx", mn=1, quote="CZ5: the citizen slaps 6754 within 5 yd (`str:273-278` / 1038415, 1038441)")])
    # r237 (i2 CZ6-CZ8): One was in combat when the Blaster was used: the Spectral Citizen 10384 (hostile after Rude, attack 02:04:32.446) and the Plague Ghoul
    # 10405 (02:04:51). Both die by a said `.die` first (setup: GM on for it, then the player again), the combat ends before the Blaster is used.
    # round A (i1-20261108-164951 s5, s6): Haunting Phantoms 16336 from the Pull (CZ1) stayed on One and its Spiteful Phantom 10388 hit him in the
    # same ms as the Blaster's use; 17368 is a channel whose missile is in flight (SPELL_STATE_DELAYED, Spell.cpp:3985), and damage then breaks
    # the channel (Unit.cpp:~1037-1042), so the client saw no SPELLCAST_CHANNEL_START. The curse and its phantoms go first, and a hit on One in
    # the Blaster's window is a premise (nothing to judge), not a red.
    # r298 (st-r298-reds-20261108.md, w2 C++ CZ6/CZ7 nelze): the curse's other phantom, a Wrath Phantom 10389 (16335), rose at 20:59:16 in
    # RudeFar, attacked One at 20:59:21 and was still on him through both Blaster steps (`melee by 10389 on player 189` 21:00:00.737, its
    # Screams 7074 broke the channel at 21:00:03.721); the sweep took only the Spiteful 10388. Both phantoms of 16336 go now.
    noh = lambda mk: F("hp- player ", after=mk, within=3, premise=True,
                       quote="nothing hit One while the Blaster's channel flew (`Unit.cpp:~1037-1042`: damage in SPELL_STATE_DELAYED breaks a channel); "
                             "otherwise CZ%s cannot be judged" % ("6" if mk == "s" else "7"))
    s5 = Step("Blaster", "Egan's Blaster on a citizen out of a fight: dead in 5 s, a Restless Soul rises (CZ6)",
              gm_on() + [SELF_PICK, w(0.5), say(".unaura 16336", "FALLBACK, setup: Haunting Phantoms 16336 (CZ1, the pull) off One, so no Spiteful Phantom spawns on him"), w(0.5)] +
              sweep(10388, 2, "a Spiteful Phantom of Haunting Phantoms 16336") + sweep(10389, 2, "a Wrath Phantom of Haunting Phantoms 16336") +
              sweep(10384, 2, "hostile after Rude", tabs=3) + sweep(10405, 1, "the walker") + [w(3)] + player() +
              [pick_alive(cn, every=0.5, mx=8), w(0.5), FACE, MELEE_ON] + reach() + [MELEE_OFF, mark("s")] +
              use_blaster("a player uses Egan's Blaster 13289 on a Ghostly Citizen (CZ6): in reach, the pick settled (r226: the citizen stood 24.4 yd off)") + [w(7), mark("sx")],
              [E("hp- 10385 0/", after="s", before="sx", mn=1, quote="CZ6: the citizen dies within 6 s (`str:200-235` / 1038402, 1038502)"),
               E("seen 11122 hp", after="s", before="sx", mn=1, mx=4, per_unit=True,
                 quote="CZ6: and one to four Restless Souls 11122 rise (`str:221-235` 100 / 50 / 33 / 25 % each / 1038503, `rows:484-487`)"), noh("s")] + blaster_rec("s", "sx", "CZ6"))
    s6 = Step("Soul", "The Blaster on the Restless Soul: a Freed Soul and the quest's credit (CZ7, CZ8)",
              [pick_alive(rs, every=0.5, mx=8), mark("s2")] + use_blaster("a player uses Egan's Blaster on the Restless Soul (CZ7)") + [w(7), mark("s2x"),
               lua("local n = GetNumQuestLogEntries() for i = 1, n do SelectQuestLogEntry(i) if GetNumQuestLeaderBoards() > 0 then local d = GetQuestLogLeaderBoard(1) if d and string.find(d, 'Soul') then "
                   "return 'cz7 board=' .. d .. ' credit=' .. (string.find(d, ' [1-9]%d*/%d') and 'yes' or 'no') end end end return 'cz7 board=none'",
                  "5282's objective, read from the quest log"), mark("s2y")],
              [E("seen 11136 hp", after="s2", before="s2x", mn=1, quote="CZ7: a Freed Soul 11136 in 6 s (`str:122-183` / 1112201 -> 3290003)"),
               E("cz7 board=", "lua", after="s2x", before="s2y", mn=1, premise=True, quote="5282's objective is on the log; otherwise the credit cannot be read"),
               E("credit=yes", "lua", after="s2x", before="s2y", mn=1,
                 quote="CZ7: the freed soul is credited to One, 5282's count 1 or more (`str:171-172` KilledMonsterCredit / 3290003 command 8, `rows:708`)"),
               E("17370 by 11136", after="s2", before="s2x", mn=1,
                 quote="CZ7: the Freed Soul casts Soul Freed 17370 (`str:152-154` JustSummoned / 3290002, `rows:706`)"),
               E("Thanks to Egan", "chat", after="s2", before="s2x", mn=1, any_=["Rivendare must die", "Who you gonna call?", "Don't cross those beams!"],
                 quote="CZ8: the Freed Soul says one of his four lines (`str:87-103` / 1113601, broadcast 329101-329104, `rows:328`, `rows:461`)"),
               noh("s2")]
              + blaster_rec("s2", "s2x", "CZ7"))
    hd = H("Measures W2, W3, X2, CZ1-CZ8 (CZ2 since round 2: no phantom before a+47, one by a+116).", "Expected reds: none. CZ4 differs by D18 only in the order of the evade.",
           "Guesses for the lab: the wave answer comes on the wire as `emote 3 by 10385` (SMSG_EMOTE); /dance's evade is read as `UnitAffectingCombat` false 6 s later; the second citizen is the nearest other 10384 / 10385 spawn; "
           "the Freed Soul's four lines: only two are asserted (`Thanks to Egan`, `Rivendare must die`; the min is 0).")
    add("st-citizens", "_events", "Stratholme: the Ghostly Citizens and the souls -- Haunting Phantoms, the emotes, Egan's Blaster, a Freed Soul (CZ1-CZ8)",
        finish(setup, [s1, s2, s3, sH, sR, s4, s5, s6]), 480, "both", hd, trash_why=trash_why("citizens", len(cl)))


def card_crates():
    cx, cy = CRATE_AT
    cl = cover_clears("crates", "the crate's street (CLEAR crates)")
    setup = spot_setup("Setup: a new Stratholme instance, the Right Entrance (2216), the server's clear of the crate's street, one hop 4 yd from the crate on its "
                       "level, W2 at the nearest Ghostly Citizen", "live", cl, (cx - 4, cy, 131.0), "4 yd west of the supply crate 399000",
                       (cx, cy, 130.433), "the supply crate 399000", w2=w2_citizen(CRATE_AT),
                       # round A (i1-20261108-164951): pool 32941 rolled the lootable 398000, and the click found no 399000 ("not streamed").
                       # Which member this instance spawned is read here, so the other roll is an honest premise, not an abort. No GM command
                       # re-rolls a pool in this core (no `.pool` command in Chat.cpp; `.gobject despawn` / `respawn`, Commands.cpp:10121 /
                       # :10183, only time or respawn the same member; UpdatePool runs only in JustDespawnedWaitingRespawn, GameObject.cpp:805-818).
                       after=[mark("gn"), say(".gobject near 8", "FALLBACK, a GM read: which pool 32941 member this instance spawned"), w(1.5), mark("gne")],
                       after_chk=[E("Entry 176304 ", "chat", after="gn", before="gne", mn=1, premise=True,
                                    quote="pool 32941 rolled the trapped crate 399000 (176304), not the lootable 398000 (176224), 50 % each (sql/base "
                                          "pool_gameobject; `.gobject near` lists the live map, Commands.cpp:10008ff, LANG 517 `Entry %d`); otherwise SP1 cannot be judged")])
    s1 = Step("Walk", "One walks to the crate 399000 (GM off)", player() + [walk_to(cx - 2, cy, "to the crate")] + [w(3)], [])
    s2 = Step("Crate", "One clicks the supply crate: one to four plagued critters of one kind (SP1)",
              [mark("s"), click_object(CRATE_G, "a player clicks the supply crate 399000 (SP1)"), w(4), mark("sx"),
               w(4, "the crate's despawn: ar18-20261008-165325 saw its `go-` 5.3 s after the click"), mark("sd")],
              [E("seen 10441 hp", "wire", any_=["seen 10461 hp", "seen 10536 hp"], after="s", before="sx", mn=1, mx=4, per_unit=True,
                 quote="SP1: one to four plagued critters 10441 / 10461 / 10536 at the user (`str:634-672`, gameobject_scripts 399000-399062)")]
              # round 2 (2026-11-08): one kind a use (`str:642` urand(0, 2) picks one case / 3290025 one of three scripts at 33/33/34 %,
              # `rows:750`): a seen kind forbids the other two in the same window (`when`: n/a for the two kinds not rolled); and the crate is spent
              + [F("seen %s hp" % o[0], after="s", before="sx", any_=["seen %s hp" % o[1]], when=["seen %s hp" % k],
                   quote="SP1: the critters are of one kind: with a %s seen no %s / %s (`str:642` / 3290025, `rows:750`)" % (k, o[0], o[1]))
                 for k, o in (("10441", ("10461", "10536")), ("10461", ("10441", "10536")), ("10536", ("10441", "10461")))]
              + [E("go- 176304 [0xf11002b0b0061698]", after="s", before="sd", mn=1, mx=1,
                   quote="SP1: the crate 399000 (176304) is spent at its use and despawns (`str:664` SetLootState(GO_JUST_DEACTIVATED) / 3290025 "
                         "action 1, command 81, `rows:751`)")])
    hd = H("Measures W2, W3, X2, SP1.", "Expected reds: none.", "Guesses for the lab: the crate guid 399000 and its place 3729.1 -3450.5 are from the SHEET; the critters' kind is not asserted. "
           "Lab premise (r219, both runs `gameobject 399000 not streamed`): 399000 is the trapped crate of pool 32941 (max 1, against the lootable "
           "398000, 50 % each, sql/base pool_gameobject); a new instance spawns one of the two. The Setup reads the roll (`.gobject near 8`, "
           "`Entry 176304`) as a premise: the other roll is nelze posoudit, a coin flip. A certain pass needs a lab overlay that makes 399000 "
           "certain (its pool chance 100); no GM command re-rolls a pool in this core.")
    add("st-crates", "_events", "Stratholme: a supply crate -- one to four plagued critters (SP1)", finish(setup, [s1, s2]), 180, "both", hd, trash_why=trash_why("crates", len(cl)))


def card_atiesh():
    an = NM(16387)
    st = (BOX_AT[47277][0], BOX_AT[47277][1] - 6, BOX_Z[47277])
    cl = cover_clears("atiesh", "the street at the postbox 47277 (CLEAR atiesh)")
    setup = spot_setup("Setup: a new Stratholme instance, the Right Entrance (2216), the server's clear of the street at the first postbox, one hop there, W2 at "
                       "the nearest Ghostly Citizen", "live", cl, st, "the street 6 yd from the postbox 47277 (Atiesh is summoned at One's feet)", st,
                       "the street at the postbox 47277", w2=w2_citizen(st))
    sa, sc = summon(16387, "a", cmd=".npc summon 16387", gm=False)
    pa, pc = proof_summoned(an, 16387)
    la = list_auras("au", an, an)
    s1 = Step("Summon", "GM off, Atiesh summoned at One's feet: Red Lightning, Shadow Bolt (AT1, AT4)",
              player() + [stamp("trtA")] + sa + [w(2)] + pa + [hold_until("trtA", 4)] + la + [hold_until("trtA", 18), mark("t18")] + heal(),
              sc + pc + [E("start 28352 by 16387", after="a", before="t18", mn=1, quote="AT3: Breath of Sargeras 28352 at 15 s (`ati:100-106` / 1638714, `rows:347`; the SHEET's 28342 is the cast, the script spell is 28352)"),
                         E("spell 24240 by 16387", any_=["start 24240 by 16387"], after="a", within=5, mn=1,
                           quote="AT1: Red Lightning 24240 at spawn (`ati:74-82` CastSpell triggered / 1638711 -> 3291056 in 1 s, flag 2, `rows:344`): a triggered "
                                 "cast sends no `start`, its spell-go is read"),
                         E("start 19729 by 16387", after="a", within=5, mn=1, quote="AT4: Shadow Bolt 19729 at a random attacker (`ati:108-116` / 1638715, `rows:348`)"),
                         aura_has(28340, "au", "AT2", an, "Unholy Aura 28340 is up (`ati:88-95` / 1638712)"),
                         aura_has(12787, "au", "AT2", an, "and Thrash 12787 (1638713)")])
    s2 = Step("Timers", "Atiesh fights One: Breath of Sargeras at 15 s (AT3)", [pick_alive(an, every=0.5, mx=8), hold_until("trtA", 22), mark("tm")],
              [])
    s3 = Step("Disarm", "Disarm 676 lands on Atiesh (a GM cast, class-free): his staff drops (AT5)",
              [pick_alive(an, every=0.5, mx=8), w(0.5), mark("s"),
               # r226 (i2 AT5): the one Disarm 676 missed. It is said again every 2 s (up to 4 casts) until the client sees the Disarm debuff on him
               until("local u = 'target' if UnitName(u) ~= '%s' then return true end for i = 1, 16 do local t = UnitDebuff(u, i) if t and string.find(t, 'Disarm') then return true end end return false" % esc(an),
                     every=2, mx=4, sayc=".cast 676 triggered",
                     c="FALLBACK: One's Disarm 676 on Atiesh by the GM cast (One's class is not fixed: r217's lesson), so the spell hit 676 is what both sides read "
                       "(`ati:68-79` SpellHit / 1638716 SPELL_HIT 676); retried while the Disarm debuff is not on him (a melee Disarm can miss)"), w(2), mark("sx"),
               say(".gobject near 10", "FALLBACK, a GM read: the objects within 10 yd (recorded)"), w(2), mark("gn")],
              [E("go+ ", any_=["spell 28355 by 16387"], after="s", before="sx", mn=1,
                 quote="AT5: his staff drops on the Disarm: 28355 summons the staff object (`ati:68-79` any MOD_DISARM aura, D17 / 1638716 676, 1638740 14251, "
                       "`rows:349-350`, 28355 flag 2)"),
               E("Entry: ", "chat", after="sx", before="gn", mn=0, quote="AT5: the objects within 10 yd (recorded: the staff object's entry is in the chat log)")])
    s4 = out_at("", an, 16387, "Atiesh dies to a gated GM kill")
    hd = H("Measures W2, W3, X2, AT1-AT5.", "Expected reds: none expected (D17 widens the disarm on the C++ only; Disarm 676 is in both).",
           "Guesses for the lab: `.cast 676 triggered` lands (a melee Disarm can be dodged or parried: a miss is a cannot-judge for the lab, not a red of the "
           "scripts); the staff object comes on the wire as `go+` (or 28355's spell-go); Red Lightning's spell-go is sent (a triggered spell with a visual); "
           "the Shadow Bolt id is 19729; Breath of Sargeras' script spell is 28352 (not triggered: a `start`).")
    add("st-atiesh", "_dungeon", "Stratholme: Atiesh -- Red Lightning, Unholy Aura, Thrash, Breath of Sargeras, Shadow Bolt, the staff dropped by Disarm (AT1-AT5)",
        finish(setup, [s1, s2, s3, s4]), 260, "both", hd, trash_why=trash_why("atiesh", len(cl)))



# ================================================================ the Undead-side cards
def hold_heal(var, upto, every=8.0, first=None):
    """Hold to `upto` s after the stamp `var`, One healed every `every` s."""
    acts, t = [], first if first is not None else every
    while t < upto:
        acts += [hold_until(var, t)] + heal()
        t += every
    return acts + [hold_until(var, upto)]


def pre_gate_point(dx, dy, dist):
    """A point `dist` yd from (dx, dy) on the line to the Undead landing."""
    lx, ly = UND_LAND[0], UND_LAND[1]
    d = math.hypot(lx - dx, ly - dy)
    return (dx + (lx - dx) / d * dist, dy + (ly - dy) / d * dist)


def card_barthilas():
    u = unit_at(BARTH_G)
    nm = NM(10435)
    # 14.5 yd from him on the line to the landing (he wakes at 10 yd in sight, `bar:46-61`), inside at_subject's 15 yd
    px, py = pre_gate_point(u[3], u[4], 14.5)
    cl = cover_clears("barthilas", "the entrance street round Barthilas (CLEAR barthilas; Barthilas kept: a boss)")
    setup = spot_setup("Setup: a new Stratholme instance, the Back Entrance (2214), the server's clear of the entrance street, one hop 14.5 yd from the sleeping "
                       "Barthilas on his level (W2 at him), GM on", "undead", cl, (px, py, u[5]),
                       "14.5 yd from the sleeping Barthilas on the line to the landing (he wakes at 10 yd)", sp(BARTH_G), nm,
                       w2=proof_unit(nm, 10435, cls(CLASS[10435])))
    wx, wy = pre_gate_point(u[3], u[4], 9.0)
    # r219: BA3 and the first BA2 sat in a Timers step with `after` = p of the Wake step; the judge clips a window to the end of the step
    # that sets its `after` mark (`judge.rs:1891-1905`), so they read the Wake step's last second. Wake and the first 20 s are one step now,
    # and the cap is read between two marks of the Anger step's own clock.
    s1 = Step("Wake", "GM off, One walks to 9 yd of the sleeping Barthilas: he wakes and attacks (BA1); he fights One 20 s: Mighty Blow, Crowd Pummel, "
                      "Draining Blow (BA3), the first Furious Anger (BA2)",
              [mark("p"), CS_ARM] + player() + [pick_alive(nm), walk_to(wx, wy, "a player's walk to 9 yd of Barthilas"), wait_for("wire", att(10435), 20, after="p"), mark("a"), CS_STAMP]
              + hold_heal("trtA", 20, 8, 6) + [mark("t20")],
              [E(att(10435), after="p", before="a", mn=1, quote="BA1: a player within 10 yd in sight wakes him (`bar:46-61` / 1043501, `rows:351`)"),
               no_trash("barthilas", "p", "a", (), (10435, BARTH_G), 10435),
               Wn("BA3", 10435, 14099, 7, 9.5, "Mighty Blow 14099 at 8 s (`bar:84-105` / 1043514, `rows:359`)"),
               Wn("BA3", 10435, 10887, 11, 13.5, "Crowd Pummel 10887 at 12 s (1043513, `rows:358`)"),
               Wn("BA3", 10435, 16793, 15, 17.5, "Draining Blow 16793 at 16 s (1043512, `rows:357`; D10: the C++ early-return tick)"),
               Wn("BA2", 10435, 16791, 4, 6.5, "Furious Anger 16791 at 5 s (`bar:37`, `bar:70-82` / 1043511, `rows:356`)")])
    s3 = Step("Anger", "He fights One to 112 s: Furious Anger every 4 s, 26 casts at most (BA2)",
              [mark("an0")] + hold_heal("trtA", 108, 8, 28) + [mark("cap")] + hold_heal("trtA", 112, 8, 112) + [mark("t110")],
              # wave 1 (st-wave1-reds-20261108.md 4, w1 rows 20 casts, w2 C++ 22): the rows' 500 ms EventAI tick stretches each 4 s repeat to
              # 4.0-4.5 s (CreatureEventAI's EVENT_UPDATE_TIME, the overshoot dropped), which adds up over a cumulative 90 s window
              [E("start 16791 by 10435", after="an0", before="t110", mn=19, mx=23,
                 quote="BA2: Furious Anger every 4 s (`bar:70-82` 5000, then 4000, the 26-cast cap / 1043511, `rows:377`): C++ 22-23 in this window, rows 19-22 "
                       "(EventAI's 500 ms tick stretches each repeat to 4.0-4.5 s; the first four casts are the Wake step's; D10)"),
               F("start 16791 by 10435", after="cap", before="t110",
                 quote="BA2: and the cap: no Furious Anger after the 26th (a+105): none in a+108..a+112 (the card's clock trtA; `bar:37` the 26-cast "
                       "count / 1043540 stops the repeat at 107 s); an uncapped 27th comes at about a+109")])
    s4 = Step("Evade", "One a GM again: Barthilas evades (BA5)", gm_evade("e", 10), [])
    s5 = pull_at("2", nm, 10435, 8, [Wn("BA5", 10435, 16791, 4, 6.5, "after the evade Furious Anger starts again (phase 0, 1043541)", since="p2", anchor="a2")],
                 "One pulls him again: Furious Anger from the start (BA5)", step="Again", trash="barthilas")
    s6 = out_at("2", nm, 10435, "He dies to a gated GM kill: his dead form (BA4)", pre=[w(0.1)])
    s6.actions += [pick(nm, every=0.5, mx=6), mark("bi"), say(".npc info", "FALLBACK, a GM read: his display id"), w(2), mark("bie")]
    s6.checks += [E("DisplayID: 3637 (", "chat", after="bi", before="bie", mn=1,
                    quote="BA4: his dead form, display 3637 (`bar:63-67` MODEL_HUMAN / 1043503 `rows:359`, its MORPH `rows:513`; `.npc info` prints `DisplayID: <id> (Native: <id>)`, "
                          "mangos_string 539)")]
    hd = H("Measures W2, W3, X1, BA1-BA5.", "Expected reds: none expected; D10 (the early-return tick) shows if Draining Blow or Crowd Pummel is late on the C++.",
           "Guesses for the lab: `.npc info` reads a dead unit's current display (`DisplayID: 3637 (`); the Anger count is the wire's `start 16791` lines (21-23 in "
           "an0..t110) and none in a+108..a+112.")
    add("st-barthilas", "_dungeon", "Stratholme: Magistrate Barthilas -- the wake, the blows, Furious Anger 26 times, the evade, the dead form (BA1-BA5)",
        finish(setup, [s1, s3, s4, s5, s6]), 390, "both", hd, trash_why=trash_why("barthilas", len(cl)),
        setup_reason="the walk to 9 yd in Wake is the subject: BA1 is his wake by a player within 10 yd in sight")


def card_nerubenkan():
    n = NM(10437)
    cl = cover_clears("nerubenkan", "Nerub'enkan's ziggurat (CLEAR nerubenkan; Nerub'enkan kept: a boss)")
    setup = subject_setup("Setup: a new instance, the Back Entrance (2214), the server's clear round his ziggurat, one hop to Nerub'enkan on his level (W2 at him)",
                          "undead", NERU_G, cl)
    s1 = pull_at("", n, 10437, 22, [Wn("NE1", 10437, 4962, 6, 8.5, "Encasing Webs 4962 at 7 s (`ner:54-58`, `ner:124-138` / 1043711, `rows:367`)"),
                                   Wn("NE2", 10437, 6016, 14, 16.5, "Pierce Armor 6016 at 15 s (`ner:140-146` / 1043712, `rows:368`)"),
                                   E("seen 10577 hp", any_=["seen 10876 hp"], after="a", within=20, mn=2, per_unit=True,
                                     quote="NE3: at least two scarabs 10577 / 10876 raised in a..a+20 (`ner:62-94`, `ner:150-157` / 1043713, `rows:369`)")],
                 "Nerub'enkan is pulled as a player and fights One 22 s: Webs, Pierce Armor, scarabs (NE1-NE3)", trash="nerubenkan", heal_at=(8, 15),
                 # round 2 (2026-11-08), NE1's threat (ac10's parity half, the AC10 decision): One's threat on him read at a+4, before the webs.
                 # r294 (st-r294-reds-20261108.md, w1-20261108-200817): One's only swing before a+4 did no damage (`melee by player on 10437 0
                 # state 3`), the read was `0 - Player One` and NE1 read none. A GM hit in the spell form (no swing of One's) first, so One's
                 # threat is never 0 at the read.
                 mids=[(4, [pick_alive(n, every=0.5, mx=8), w(0.5), say(GM_HIT % 100, "FALLBACK, a GM hit of 100 so One's threat is above 0 at the read"),
                            w(0.5)] + one_reads("nt0") +
                        [lua("trtN0 = TRTV and TRTV['One'] return 'ne1 pre one=' .. tostring(trtN0)", "One's threat before the webs, kept for NE1")])])
    # the C++ stores the victim's threat at the webs, drops it to 0 and adds it back once 4962 is gone (`ner:107-117`, `ner:129-135`); the rows
    # keep it (1043711 casts 4962 only, `rows:367`; the zero is C++ only by design, the AC10 decision). Both: back to 0.99x or more.
    ne1 = ("local p, q = trtN0, TRTV and TRTV['One'] if not p or not q or p <= 0 then return 'ne1 read=none p=' .. tostring(p) .. ' q=' .. tostring(q) end "
           "return 'ne1 read=ok back=' .. ((q >= p * 0.99) and 'yes' or 'no') .. ' p=' .. p .. ' q=' .. q")
    sw = Step("Webs", "One waits out his Encasing Webs, then his threat on Nerub'enkan is read again: back to the read before (NE1)",
              tomb_wait("ne1", 4962) + [pick_alive(n, every=0.5, mx=8), w(0.5)] + one_reads("nt1") + [lua(ne1, "NE1: One's threat after the webs against the read before"), mark("nt1x")],
              [E("ne1 read=ok back=yes", "lua", after="nt1", before="nt1x", mn=1, when=["ne1 read=ok"],
                 quote="NE1: One's threat is back after Encasing Webs, 0.99x his read at a+4 or more (`ner:107-117` addThreatDirectly of the stored threat / "
                       "1043711 `rows:367`: the rows keep it); n/a when a read has no One (`ne1 read=none`)"),
               E("ne1 tomb=", "lua", mn=0, quote="recorded: whether the webs were gone before the read (`gone`, `on`, `noread`)")])
    s2 = out_at("", n, 10437, "He dies to a gated GM kill: ziggurat 2 opens (NE4)")
    ad, cd = dr(11414, "z2", 0, "NE4", "ziggurat 2 (11414) is open 3 s after his death (`ner:96-100`, `inst:494-500` / 1043714, `rows:370`)")
    s2.actions += ad
    s2.checks += cd
    hd = H("Measures W2, W3, X1, NE1-NE4.", "Expected reds: none.", "Guesses for the lab: the scarabs are counted as distinct `seen` units, two or more; the raise spell is not asserted.")
    add("st-nerubenkan", "_dungeon", "Stratholme: Nerub'enkan -- Encasing Webs, Pierce Armor, the scarabs, ziggurat 2 (NE1-NE4)",
        finish(setup, [s1, sw, s2]), 310, "both", hd, trash_why=trash_why("nerubenkan", len(cl)))


def tomb_wait(tag, spell=16869):
    """r226 (maleki i2 MA3, MA5): One was in Ice Tomb 16869 from 00:06:18 to 00:06:29, across the push and the drain timer's end (the tomb stops
    the victim, the drain waited on it). Before the push One's own auras are read (`.list auras` on himself, said, a GM read) every 2 s until
    the Ice Tomb line `id: 16869 ` is gone (up to 9 reads); `<tag> tomb=` records whether it is."""
    return [SELF_PICK, w(0.5),
            lua("if not TRTAUF then TRTAUF = CreateFrame('Frame') TRTAUF:RegisterEvent('CHAT_MSG_SYSTEM') TRTAUF:SetScript('OnEvent', function() "
                "local m = tostring(arg1 or '') if string.find(m, 'Target unit has', 1, true) then TRTAR = true end "
                "if string.find(m, 'id: %d ', 1, true) then TRTIT = true end end) end TRTAS = nil TRTIT = nil TRTAR = nil return 'tomb armed'" % spell),
            until("if TRTAS and GetTime() - TRTAS >= 1.5 then if not TRTIT then return true end TRTIT = nil end TRTAS = GetTime() return false",
                  every=2, mx=9, sayc=".list auras",
                  c="FALLBACK, a GM read: One's auras, said again every 2 s while %d (Ice Tomb 16869, Encasing Webs 4962) is among them (the card waits for it to end)" % spell),
            # REVIEW-sh-r226 C4: `gone` only after a `.list auras` reply came (`Target unit has %d auras:`, mangos_string 467); a refused or
            # silent read is `noread`, and the premise stays unmet
            lua("return '%s tomb=' .. ((not TRTAR) and 'noread' or (TRTIT and 'on' or 'gone'))" % tag)]


# r237 (i2 MA5): `step back 8 yd -> blocked after 0.4 yd` (a wall behind One), so he stayed at 2 yd and Maleki rightly did not move. One goes to
# ~30 yd by a walk to an open point and, if the walk does not reach it, a said FALLBACK hop. r269 (st-r269-cards-20261108.md case 4): the old
# point 4058.79 -3667.06 stood beside crystal 3's acolyte 53257, which pulled One; the new point 4025.44 -3620.96 is 29.1 yd (3D) from Maleki
# (4035.81 -3647.78 135.74), on the floor 131.0368 (`--floors`), clear of the kept units.
MA5_P = (4025.44, -3620.96, 131.12)
MA5_D = "math.sqrt((trtGX - trtOX) ^ 2 + (trtGY - trtOY) ^ 2 + (trtGZ - trtOZ) ^ 2)"  # Maleki's last `.gps` (trtG*) to One's spot (trtO*)
MA5_IN = "return (trtGX ~= nil and trtOX ~= nil and %s <= 22) and true or false" % MA5_D
MA5_AT = go_to("m5p", MA5_P[0], MA5_P[1], gxyz(MA5_P[0], MA5_P[1], MA5_P[2], "29 yd from Maleki, north of his ziggurat"), 4.0,
               "29 yd from Maleki (4025.44 -3620.96): a player's walk, the hop only if the walk is blocked (r237: step_back was blocked after 0.4 yd)", z=MA5_P[2])

# sc-st-chase (maleki-jandice-reads-20261109): `mal:166-170` pops the chase with SetCombatMovement(false) + MoveIdle and no StopMoving, so the
# spline that is running carries him to One: he ends in melee (w2-20261109-003845 wire:1248, Frostbolt at 10.094 with no `stop`). The rows
# did the same on a 1 s tick, and a Frostbolt / Ice Tomb hold in the gap could plant him at about 21 yd (w1-20261108-200823); the rows now
# decide on every update (flags 129) on the ground plane (conditions 329165 / 329166). `ma5 close` stops polling at the first read within 22 yd,
# so it cannot tell melee from a hold: his `.gps` is read every 1.5 s until three deltas in a row are within 0.5 yd (four reads, 4.5 s: longer than a chained Frostbolt 2.0 s + Ice Tomb 1.5 s hold, GO-review C1; he stood), then
# the centre distance to One's spot says `melee` (5 yd or less) or `held`.
# r332 (w1-20261109-110446 rows `m5k moved=yes d=7`, w2 C++ `rngm5k=in11`): the m5k step back was blocked by a wall in the C++ world, and in
# the rows world Maleki ran in at 12.7 yd the moment his Frostbolt ended (11:07:13.406), stopped for Ice Tomb and ran on after it. That run is the
# C++ branch as well: `mal:147` chases whatever the range while his mana is under 10 % (rows: 1043841 under 10329159, not 329108), and w2's C++
# Maleki ran 5.2 yd to One at 11:07:23.878, the moment his Drain Life channel ended, inside 20 yd. So his mana is set to M5K_MANA before the
# pose (48.8 %: over 10 % for the window, under 50 % so NeedMoveCloser holds by mana too) and read as a premise after it, and One walks to
# M5K_P: 13.7 yd from One's MA5 spot, 15.1 yd from where Maleki stood in melee in both worlds (4026.1 -3622.6 / 4025.9 -3622.1), where w1's
# unblocked step back took One (13.7 yd off; Maleki's chase path ended at 4020.6 -3611.1 132.2 beside him).
M5K_P = (4019.6, -3608.6, 131.88)  # floor 131.63 (st_floor.tsv) + 0.25
M5K_MANA = (4300, 8812)  # creature_template 10438 mana_max 8812

MA5_STOOD_ARM ="trtPN = nil trtPX = nil trtPY = nil trtPM = 0 trtPS = nil return 'ma5 stand armed'"
MA5_STOOD = ("if not trtGX then return false end if trtPX and math.sqrt((trtGX - trtPX) ^ 2 + (trtGY - trtPY) ^ 2) <= 0.5 then trtPM = trtPM + 1 "
             "else trtPM = 0 end trtPX = trtGX trtPY = trtGY if trtPM >= 3 then trtPS = true return true end return false")
MA5_END = ("if not trtGX or not trtOX then return 'ma5 end noread' end local d = " + MA5_D + " if not trtPS then return 'ma5 end moving d=' .. math.floor(d) end "
           "return 'ma5 end ' .. (d <= 5 and 'melee' or 'held') .. ' d=' .. math.floor(d)")


def card_maleki():
    n = NM(10438)
    cl = cover_clears("maleki", "Maleki's ziggurat (CLEAR maleki; Maleki kept: a boss)")
    setup = subject_setup("Setup: a new instance, the Back Entrance (2214), the server's clear round his ziggurat, one hop to Maleki on his level (W2 at him)",
                          "undead", MALE_G, cl)
    s1 = pull_at("", n, 10438, 22, [Wn("MA1", 10438, 17503, 0.5, 2.5, "Frostbolt 17503 at 1 s (`mal:55-59`, `mal:100-107` / 1043811, `rows:360`)"),
                                   E("start 17503 by 10438", after="a", within=20, mn=4, quote="MA1: at least four Frostbolts in a..a+20"),
                                   Wn("MA2", 10438, 16869, 11, 14.6, "Ice Tomb 16869 at 12 s, or at the end of a Frostbolt 17503 still in its 2 s cast then (the tomb waits: `mal:115-137`, Frostbolt every urand(3500, 4500) from its cast; r314 w2-20261109-003842 +14.0) (`mal:124-137` / 1043812, `rows:361`)")],
                 "Maleki is pulled as a player and fights One 22 s: Frostbolt, Ice Tomb (MA1, MA2)", trash="maleki", heal_at=(8, 14),
                 # round 2 (2026-11-08), MA2's threat (ac10's parity half, the AC10 decision): One's threat on Maleki read at a+9, before the tomb
                 # r294: a GM hit first (spell form, no swing), as NE1's read: a missed swing leaves One's threat at 0 and MA2 reads none
                 mids=[(9, [pick_alive(n, every=0.5, mx=8), w(0.5), say(GM_HIT % 100, "FALLBACK, a GM hit of 100 so One's threat is above 0 at the read"),
                            w(0.5)] + one_reads("mt0") +
                        [lua("trtM0 = TRTV and TRTV['One'] return 'ma2 pre one=' .. tostring(trtM0)", "One's threat before the Ice Tomb, kept for MA2")])])
    pa, pc = pose("MA4", n, "m1", 6, 3.0, False, "he stays put while his victim stands at 30 yd (`mal:141-155` 2D / 1043840-1043841 3D, D8)")
    m4 = [pick_alive(n, every=0.5, mx=8), w(0.5), mark("m4"),
          lua("local m = UnitManaMax('target') if not m or m < 1 then return 'ma4 mana=none' end local p = math.floor(UnitMana('target') * 100 / m) "
              "return 'ma4 mana=' .. ((p >= 55) and 'high' or 'low') .. ' p=' .. p",
              "Maleki's mana before One backs off: under 50 % the C++ keeps 20 yd as under 60 % of health (NeedMoveCloser, `mal:127-147`)"), mark("m4e")]
    s2 = Step("Range", "One backs off to 30 yd: Maleki, above 60 % of health and 50 % of mana, stands (MA4)", m4 + back_to(n, 22, "1") + pa,
              [E("ma4 mana=high", "lua", after="m4", before="m4e", mn=1, premise=True,
                 quote="Maleki's mana is 55 % or more before the back-off (a 5-point margin over the C++ 50 %, `mal:127`): otherwise the C++ holds "
                       "20 yd for his mana, not his drain, and MA4 cannot be judged")] + pc)
    # r237 (i2 MA3): the drain branch opens at HP < 60 % OR mana < 50 % (`mal:122-137`). His mana fell under 50 % from the Frostbolts: Drain Life 17238 came
    # at 02:01:47.894 at full health, before the push, and the next one on Drain_Timer 12-18 s at 02:02:02.739, 4 s after `h1x` (the old window h1..h1x
    # held neither). The window is lo1 (the push step's start, before the heal) to h1 + 19 s (the timer's 18 s max + 1), and says so.
    # r269 (case 4): the push goes to 40 %: Drain Life heals him 489 a tick (5 ticks = 6.2 %), so from 55 % he was back over 60 % at the
    # MA5 read and NeedMoveCloser was false; DrainRange reads his health under 58 % as a premise
    s3 = push_step(n, 10438, 40, 1, [E("start 17238 by 10438", any_=["start 17243 by 10438"], after="lo1", before="m3x", mn=1,
                                       quote="MA3: he drains his victim in lo1..h1+19 s: Drain Life 17238 on a player without mana, Drain Mana 17243 on one with mana (`mal:125-139` / 1043813, "
                                             "1043815, cond 329111 / 329112). Widened (r237): the branch opens at health under 60 % OR mana under 50 % (`mal:122-137`), so a drain "
                                             "before the push (his mana was under 50 % from the Frostbolts) is the mechanic too; the end is h1 + 19 s (Drain_Timer 12-18 s, +1 s). "
                                             "One's class is not fixed, so either form is the drain and One's mana is recorded (`ma3 mana=`)"),
                                     E("ma3 mana=", "lua", after="lo1", before="h1", mn=0, quote="MA3: One's mana before the push (recorded: 0 means Drain Life is the form, "
                                                                                                 "more means Drain Mana)")],
                   "One waits out his own Ice Tomb; a GM push takes Maleki to 40 %: he drains One (MA3)", "Drain", wait=7, pre=tomb_wait("ma3"),
                   mid=[pct_lua("ma3 maleki mana", power=True)])
    s3.actions[1:1] = [lua("return 'ma3 mana=' .. UnitManaMax('player')", "One's mana pool (a Warrior or a Rogue has none: the drain's form)")]
    hi = [i for i, a_ in enumerate(s3.actions) if a_[0].get("mark") == "h1"][0]
    s3.actions.insert(hi + 1, stamp("trtH1"))
    # round 2 (2026-11-08), MA2's threat: after the tomb (tomb_wait's `ma3 tomb=gone`) and before the push, One's threat again: the C++ stores it
    # at the cast, drops it to 0 and adds it back once the aura is gone (`mal:96-105`, `mal:128-132`); the rows do the same on the aura
    # (AC10 aura_event_script 16869, B275). A later tomb drops it again in both modes, so the read is repeated until it is back (r302).
    # Both: back to 0.99x the read before or more.
    ma2 = ("local p, q = trtM0, TRTV and TRTV['One'] if not p or not q or p <= 0 then return 'ma2 read=none p=' .. tostring(p) .. ' q=' .. tostring(q) end "
           "return 'ma2 read=ok back=' .. ((q >= p * 0.99) and 'yes' or 'no') .. ' p=' .. p .. ' q=' .. q")
    s3.actions[hi:hi] = [pick_alive(n, every=0.5, mx=8), w(0.5)] + one_reads("mt1") + [
        until("local p, q = trtM0, TRTV and TRTV['One'] return (p and q and q >= p * 0.99) and true or false", every=2, mx=8, sayc=".list threat",
              c="FALLBACK, a GM read: Maleki's threat list again every 2 s while One's threat is under 0.99x the read before (r302: a later Ice "
                "Tomb drops it in both modes until its aura goes, 1.8 s cast to aura + 5-10 s)"),
        lua(ma2, "MA2: One's threat after the tomb against the read before"), mark("mt1x")]
    s3.actions += [hold_until("trtH1", 19), mark("m3x")]
    s3.checks += [E("ma3 tomb=gone", "lua", after="lo1", before="h1", mn=1, premise=True,
                    quote="One's Ice Tomb 16869 is gone before the push (r226: the tomb ran across the drain timer); otherwise MA3 cannot be judged"),
                  E("ma3 maleki mana=", "lua", after="lo1", before="h1", mn=0, quote="MA3: Maleki's mana percent at the push (recorded)"),
                  E("ma2 read=ok back=yes", "lua", after="mt1", before="mt1x", mn=1, when=["ma2 read=ok"],
                    quote="MA2: One's threat is back after the Ice Tomb, 0.99x his read at a+9 or more (`mal:96-105` addThreatDirectly of the stored threat "
                          "once the aura is gone / AC10 aura_event_script 16869, d6 B275, `rows:580-582`: put aside as the aura lands, given back as it goes); "
                          "both modes drop it again for every later tomb, so the list is read every 2 s up to 16 s (r302); n/a when a read has no One "
                          "(`ma2 read=none`)")]
    # parity clause (green in both worlds, it pins the stand branch itself, `mal:166-170`): in melee One walks to M5K_P, about 15 yd off (inside
    # the 20 yd he holds, NeedMoveCloser), with his mana set to M5K_MANA first (r332, see M5K_P), and he does not follow, 3 s apart, 3 yd
    m5k_set = [pick_alive(n, every=0.5, mx=8), w(0.5),
               say(".modify mana %d %d" % M5K_MANA,
                   "FALLBACK, setup: Maleki's mana set to %d of his %d (48.8 %%): over the 10 %% under which both modes chase at any range "
                   "(`mal:147` / 329108 in 10329158-10329159), under 50 %% (NeedMoveCloser, `mal:127`); two numbers keep his maximum" % M5K_MANA), w(1)]
    m5k_walk = go_to("m5k", M5K_P[0], M5K_P[1], gxyz(M5K_P[0], M5K_P[1], M5K_P[2], "15 yd from Maleki in melee, north-west of One's MA5 spot"), 3.0,
                     "about 15 yd from Maleki in melee (4019.6 -3608.6): a player's walk, the hop only if the walk is blocked (r332 w2: the step back was)",
                     z=M5K_P[2])
    ps_acts, ps_chk = pose("MA5", n, "m5k", 3, 3.0, False, "once he is in melee, One walks to a spot about 15 yd off (inside 20 yd) and Maleki does not follow "
                           "(`mal:166-170` MoveIdle / 1043840 on every update)",
                           between=m5k_walk + [pick_alive(n, every=0.5, mx=8), w(0.5), range_read("m5k")])
    ps_acts = m5k_set + ps_acts + [mark("m5q"), lo_hi("m5kmana", 15, 100, power=True), mark("m5qe")]
    ps_chk.append(E("rngm5k=out11", "lua", after="m5k0", before="m5k1", mn=1, premise=True,
                    quote="One's walk took him beyond 11.1 yd of Maleki (r332: a step back was blocked by a wall); otherwise the stand branch cannot be judged"))
    ps_chk.append(E("m5kmana=ok", "lua", after="m5q", before="m5qe", mn=1, premise=True,
                    quote="Maleki's mana is 15 % or more after the pose's last read (his mana only falls while he casts, so it was over 10 % all through): "
                          "under 10 % both modes chase One at any range (`mal:147` / 329108, r332), and the stand branch cannot be judged"))
    s4 = Step("DrainRange", "One at 30 yd while Maleki is under 60 % of health or 50 % of mana (the push): he closes to 20 yd (MA5)",
              [mark("m5"), pick_alive(n, every=0.5, mx=8), w(0.5)] + gps_unit("m5s") + [lua("return trtsnap()")] + MA5_AT + [w(2)]
              # REVIEW-sh-r237 C2: MA5_AT's `.gps` read selects One himself; Maleki is picked again before his own read (else m5a read One:
              # moved=yes and d=0 `close` by construction)
              + [pick_alive(n, every=0.5, mx=8), w(0.5)] + gps_unit("m5a") + [lo_hi("m5hp", 0, 58)]
              # r297 (st-r298-reds-20261108.md, w1 rows MA5 `ma5 far d=22`): one read 2 s after the walk caught Maleki held by his own casts
              # (TargetedMovementGenerator.cpp:274-280 stops the chase while a no-movement spell is cast, both modes: Drain 17238 at 20:57:43.062,
              # Frostbolt at 48.612); he ran on at 51.145 and stood 11 yd off at 52.479. One's spot is read once, then Maleki's `.gps` every
              # 1.5 s until he is within 22 yd of it, at most 15 s (a 5 s drain channel and a 3 s Frostbolt fit)
              + gps_self("m5o") + [lua("trtOX, trtOY, trtOZ = trtGX, trtGY, trtGZ trtGX = nil return 'o ' .. tostring(trtOX) .. ' ' .. tostring(trtOY)"),
                                   pick_alive(n, every=0.5, mx=8), w(0.5), mark("m5b"),
                                   until(MA5_IN, every=1.5, mx=10, sayc=".gps", c="FALLBACK, a GM read: Maleki's position until he is within 22 yd of One's spot"),
                                   lua("if not trtGX then return 'ma5 noread' end local d = " + MA5_D + " return 'ma5 ' .. (d <= 22 and 'close' or 'far') .. ' d=' .. math.floor(d)"),
                                   # sc-st-chase: he is read again until he stood; the moved read of MA5's premise is taken here, not at m5a (w2-20261109-003845:
                                   # the read came at 08.285 and his run at 08.354, 69 ms later, so the premise read moved=no on the C++)
                                   lua(MA5_STOOD_ARM),
                                   until(MA5_STOOD, every=1.5, mx=10, sayc=".gps", c="FALLBACK, a GM read: Maleki's position every 1.5 s until three deltas in a row are within 0.5 yd (four reads over 4.5 s, longer than a chained Frostbolt + Ice Tomb hold: he stood)"),
                                   lua("return trtmoved('m5m', 1)"),
                                   lua(MA5_END, "MA5: where he stood: in melee at One's spot (5 yd or less) or held at range"),
                                   mark("m5x")] + ps_acts,
              [E("m5hp=ok", "lua", after="m5a", before="m5x", premise=True,
                 quote="Maleki under 58 % at the read (Drain Life heals 489 a tick, 5 ticks = 6.2 %): otherwise NeedMoveCloser is false and he only follows past 40 yd, mal:127-143"),
               E("m5m moved=yes", "lua", after="m5a", before="m5x", mn=1, premise=True,
                 quote="MA5: Maleki moved at all (over 1 yd) between the step's start and the read after the back-off (r226: he never left 4035.8 -3647.8 while "
                       "One was in Ice Tomb); otherwise MA5 cannot be judged"),
               E("ma5 close", "lua", after="m5b", before="m5x", mn=1, quote="MA5: under 60 % of health (or 50 % of mana) the C++ range is 20 yd, set on every update whether or not he "
                       "drains (`mal:127-147` NeedMoveCloser), so he closes; the rows do the same with 1043840 / 1043841 under 10329158 / 10329159 (D8, fixed by sh-rows, trt 00add1e7): 20 yd after both bounding radii (Object.cpp:1421-1437, Maleki 0.306 + One's), the rows' 3D distance "
                       "truncated (Conditions.cpp:482-497), so the centres stand up to about 21.7 yd apart (r294 w1: 21.59 yd, dz 5.8) and up to 22 yd reads as close, on a 1 s rows tick; "
                       "his own casts hold the chase in both modes (TargetedMovementGenerator.cpp:274-280), so his position is read every 1.5 s for up to 15 s (r297)"),
               E("ma5 end melee", "lua", after="m5b", before="m5x", mn=1, quote="MA5: he ends in melee. `mal:166-170` pops the chase with SetCombatMovement(false) + MoveIdle and no StopMoving "
                       "(no DoStartNoMovement), so the running spline ends at One (w2-20261109-003845 wire:1248, a Frostbolt at 10.094 with no `stop`); the rows decide on every update on the ground plane "
                       "(1043840 / 1043841 flags 129, conditions 329165 / 329166, sc-st-chase), so a Frostbolt or Ice Tomb cast hold cannot plant him at about 21 yd (w1-20261108-200823 `ma5 far d=21`). "
                       "Red on old rows only when a cast hold plants him (1 of 3 runs); `ma5 end held` there is the rows divergence, `ma5 end moving` a chase that never ended")] + ps_chk)
    s5 = out_at("", n, 10438, "He dies to a gated GM kill: ziggurat 3 opens (MA6)")
    ad, cd = dr(11416, "z3", 0, "MA6", "ziggurat 3 (11416) is open 3 s after his death (`mal:67-71`, `inst:501-507` / 1043814, `rows:366`)")
    s5.actions += ad
    s5.checks += cd
    hd = H("Measures W2, W3, X1, MA1-MA6 (MA5 also reads where he ends, in melee, and that he stays when One steps back: sc-st-chase).", "Expected reds: none expected on C++ (D8, fixed by sh-rows, trt 00add1e7: both hold 20 yd under 60 % of health or 50 % of mana, `mal:127-147`; MA5 reads the centres' 3D distance, up to 22 yd for 20 after the radii and the truncation, one 1 s rows tick; red on a rows world before sh-rows is the D8 rows defect; `ma5 end melee` is red on old rows only when a cast hold plants him, 1 of 3 runs, not always: sc-st-chase).",
           "Guesses for the lab: the drain is either form, One's mana pool picks it (MA3, recorded); MA4 needs his mana at 55 % or more after 22 s of "
           "Frostbolts (a premise: under 50 % the C++ holds 20 yd, `mal:127`); DrainRange walks One to a fixed spot 15 yd from Maleki in melee with his mana set to 48.8 % (`.modify mana 4300 8812`: under 10 % both modes chase at any range, r332) and reads 3 s later; One's threat reads for MA2 are not asserted (recorded by `.list threat` in the lua log).")
    add("st-maleki", "Maleki", "Stratholme: Maleki the Pallid -- Frostbolt, Ice Tomb, the range, Drain Life, ziggurat 3 (MA1-MA6)",
        finish(setup, [s1, s2, s3, s4, s5]), 350, "both", hd, trash_why=trash_why("maleki", len(cl)))


def one_low(tag="o30"):
    """One held under 30 % (25 %) by one plain GM hit on himself, read back (`<tag> under30=yes`): the possession takes a player above 30 %
    only, so Two is then the one target either side can take (C++ RANDOM 0 includes the top, `ana:170-232`; rows target 4 + cond 329144)."""
    return [SELF_PICK, w(0.5),
            lua("local m = UnitHealthMax('player') local d = math.floor(UnitHealth('player') - m * 0.25) "
                "if d > 0 then SendChatMessage('.damage ' .. d, 'SAY') end return 'one push d=' .. d",
                "FALLBACK, setup: One to 25 % by a plain GM hit on himself (never healed after this), so the possession has Two alone above 30 %"),
            w(1.5), mark(tag),
            lua("local r = UnitHealth('player') / UnitHealthMax('player') return '%s under30=' .. ((r < 0.3) and 'yes' or 'no') .. ' p=' .. math.floor(r * 100)" % tag),
            mark(tag + "e")]


def card_anastari():
    n = NM(10436)
    # her prerequisite is a new instance and nothing else. `ana:` has no instance gate (no GetData before her fight; her
    # JustDied `an:90-93` only sets TYPE_BARONESS DONE), the rows 1043640-1043646 (`rows:420-426`) carry no condition, and the clear keeps
    # her (a `boss_` script). Barthilas, the gauntlet gate and the street are not hers: the old Setup's 104 hops, 115 `.die` and 11 walks
    # are three server clears and one hop. The circles take every unit of CLEAR["anastari"] whole (a wanderer at its spawn + wander + 1.5,
    # the gargoyles 53803 / 53799 / 53793 at every 2 yd of their creature_movement paths + 6) and keep every Crypt Acolyte 10399 out by 3
    # yd: a despawned acolyte drops crystal 1 (`str:350-356`: a guid not found counts as gone), which is not her card.
    acol = [("acolyte %d" % g, sp(g), 0.0) for g, v in sorted(SPAWN.items()) if v[5] == 10399 and g not in NOT_THERE]
    cl = clears_of("anastari", [((3860.0, -3695.0, 143.0), 48), ((3865.0, -3605.0, 141.0), 78), ((3925.0, -3658.0, 137.0), 45)],
                   "her ziggurat, the square below it and the gargoyles' paths (CLEAR anastari)", never=acol)
    setup = subject_setup("Setup: a new instance, the Back Entrance (2214), Two off until the clear is done, the server's clear of her ziggurat and the square below "
                          "(three circles, the acolytes kept), Two back at a stand 30-45 yd off and told to stay, one hop to Anastari on her level (W2)",
                          "undead", ANAS_G, cl, companion="anastari")
    # r294 (st-r294-reds-20261108.md, AN6): Two's own damage to her, counted from One's combat log from before the pull (Two's hits and
    # spell hits on her, CHAT_MSG_COMBAT_PARTY_HITS / CHAT_MSG_SPELL_PARTY_DAMAGE), and the count kept as each `.list threat` reply arrives
    # (trtTDQ), so AN6 knows how much threat Two earned before the first read (d0) and between the two reads (d).
    # r297/r298 (st-r298-reds-20261108.md, AN6 both modes, d0=0 d=0): trt's slot renamer (`slot.rs` `map_text`) turned the whole word 'Two'
    # of `string.sub(m, 1, 3) == 'Two'` into the slot's name ('Twob', 'Twof'), four letters a three-letter cut never equals, so nothing
    # counted. '^Two' becomes '^Twob' the same way and matches the slot's name (and a plain 'Two' unrenamed)
    tdc = lua("if not trtTDF then trtTDF = CreateFrame('Frame') trtTDF:RegisterEvent('CHAT_MSG_COMBAT_PARTY_HITS') "
              "trtTDF:RegisterEvent('CHAT_MSG_SPELL_PARTY_DAMAGE') trtTDF:RegisterEvent('CHAT_MSG_SYSTEM') trtTDF:SetScript('OnEvent', function() "
              "local m = arg1 or '' if event == 'CHAT_MSG_SYSTEM' then if string.find(m, '^Threat list for') then trtTDQ = trtTD end return end "
              "if string.find(m, '^Two') then local _, _, v = string.find(m, 'Anastari for (%d+)') if v then trtTD = (trtTD or 0) + tonumber(v) end end end) end "
              "trtTD = 0 trtTDQ = nil return 'td armed'",
              "Two's damage to Anastari, summed from the combat log (his melee and spell hits on her) from before the pull")
    copy = lua("trtP1 = TRTV and TRTV['One'] trtP2 = TRTV and TRTV['Two'] trtD1 = trtTDQ return 'th pre one=' .. tostring(trtP1) .. ' two=' .. tostring(trtP2) "
               ".. ' d0=' .. tostring(trtD1)",
               "the threat before the possession and Two's damage up to that read, kept for AN6")
    charm = [lua("local u = trttwo() return 'two charmed=' .. tostring(u and UnitIsCharmed(u) and true or false)", "Two's state on One's client"), mark("ch")]
    s1 = pull_at("", n, 10436, 24, [Wn("AN1", 10436, 16565, 0.5, 2.5, "Banshee Wail 16565 at 1 s (`ana:67-73`, `ana:242-246` / 1043640, `rows:411`)"),
                                   E("start 16565 by 10436", after="a", within=14, mn=3, quote="AN1: at least three Wails in a..a+14"),
                                   # r-ana1 (w1-20261108-131837 AN2 red): the rows Curse came at a+12.67 (13:27:39.240), 0.13 s after the Wail
                                   # begun at a+11.00 (13:27:37.572, a 1.5 s cast) hit; the C++ one at a+11.75 (w2 13:27:41.588), right after its
                                   # Wail too. Both first timers are 11 s (`ana:69` / 1043641 11000-11000, `rows:421`): a Wail in flight at 11 s
                                   # holds the Curse to the cast's end (DoCastSpellIfCan / the EventAI retry on its 0.5 s tick). The end is
                                   # 11 + 1.5 (one Wail) + 1 s (the tick and the anchor), the same for the Silence at 13 s.
                                   Wn("AN2", 10436, 16867, 10, 13.5, "Banshee Curse 16867 at 11 s (`ana:69`, `ana:216-222` / 1043641, `rows:421`), "
                                      "up to one Wail cast late (a Wail in flight holds it)"),
                                   Wn("AN3", 10436, 18327, 12, 15.5, "Silence 18327 at 13 s (`ana:70`, `ana:224-230` / 1043642, `rows:422`), "
                                      "up to one Wail cast late (a Wail in flight holds it)"),
                                   E("o30 under30=yes", "lua", after="o30", before="o30e", mn=1, premise=True,
                                     quote="One is under 30 % before the possession (a plain GM hit, read back); otherwise the possession may take One and AN4-AN7 cannot be judged"),
                                   Wn("AN4", 10436, 17244, 18.5, 24, "she possesses a random player above 30 % at 20 s (`ana:170-232` RANDOM 0, the top included / "
                                      "1043643 target 4 + cond 329144, `rows:414`); One is held under 30 %, so it is Two", mx=1),
                                   E("two charmed=true", "lua", after="pe", before="ch", mn=1, quote="AN4: Two is charmed at a+24")],
                 "Anastari is pulled by One, Two in melee beside him: Wail, Curse, Silence; One held under 30 %, Two healed, the threat read; at 20 s she "
                 "possesses Two (AN1-AN4, AN6's first read)",
                 trash="anastari", heal_at=(8,),
                 mids=[(1, TWO_IN), (12, one_low()), (14, heal_two()), (17, [pick_alive(n, every=0.5, mx=8)] + one_reads("th1") + [copy])])
    s1.actions = [tdc] + s1.actions + charm
    # r269 (w1 rows `an6 noread`, st-r269-cards-20261108.md case 1): One's only swing before the first read missed, so p1 was 0 and the
    # old `p1 <= 0` guard read nothing. Only p2 divides; One is "same" under 3x his first read, or under 50 when that read was 0.
    # r294 (st-r294-reds-20261108.md, w1-20261108-200817): Two's bound of 2.5x his first read did not hold: both modes give his threat back
    # exactly (rows 239.2 + 0.8 x 696 = 796, C++ 697.6 + 0.8 x 863 = 1388: the read before plus Battle/Berserker 0.8 of his damage between the
    # reads), but his swings between the reads are as large as his first read or larger. Two is now judged against what he earned: his
    # threat per damage k from the first read (p2 / d0, d0 his damage before it; 0.8 when d0 is 0), and back = q2 within 0.7-1.4x of
    # p2 + k x d. A lost store would leave only the damage after the release, about d_after / (d0 + d) of that (rows 0.45, C++ about 0.35).
    an6 = ("local p1, p2, q1, q2 = trtP1, trtP2, TRTV and TRTV['One'], TRTV and TRTV['Two'] "
           "if not (p1 and p2 and q1 and q2 and trtD1 and trtTDQ) or p2 <= 0 then return 'an6 noread' end "
           "local d0, d = trtD1, trtTDQ - trtD1 "
           "local k = (d0 > 0) and (p2 / d0) or 0.8 if k < 0.5 then k = 0.5 elseif k > 2 then k = 2 end "
           "local r2 = q2 / (p2 + k * d) "
           "local r1 = (p1 > 0) and (q1 / p1) or -1 "
           "local same = (p1 > 0 and r1 < 3) or (p1 <= 0 and q1 < 50) "
           "return 'an6 two=' .. ((r2 >= 0.7 and r2 <= 1.4) and 'back' or 'lost') .. ' one=' .. (same and 'same' or 'grew') "
           ".. ' r1=' .. math.floor(r1 * 100) .. ' r2=' .. math.floor(r2 * 100) .. ' q1=' .. math.floor(q1) .. ' q2=' .. math.floor(q2) "
           ".. ' p2=' .. math.floor(p2) .. ' d0=' .. d0 .. ' d=' .. d .. ' k=' .. math.floor(k * 100)")
    # r-ana1 (w1 / w2-20261108-131837 AN6, Second, Death): the release (`ana:117-149` / 1043644) came 0.7 s after the 20 % hit (w1 hit
    # 13:27:52.396, release 13:27:53.129 `hp+ 2757/2769`), between two ticks of the push's `until`. The next ticks read Two at 99.6 % of a new
    # maximum (his percent put back), and 3 s after the hit the push took that 0.4 % for its own hit's effect (trtEF 0.005) and said a 200x
    # hit: Two died 2757 -> 0 (w1 13:27:55.429, w2 13:27:58.709 `-2760`, both 3.1 s after the hit, no melee or spell of hers on him). The
    # `.list threat` after the release then had no Two (`th2 one=0.8 two=nil`, `an6 noread`) and the Second's possession had no one above
    # 30 % to take (the wait_for abort). rel_gate ends a push under the possession on the first tick that sees Two uncharmed after its hit
    # was said (no second hit); `uncharmed` waits for the release and keeps his percent at that tick (AN7's read, before her hits: her
    # release Silence is a 1.5 s cast); Two is healed after the release (he is back at his own maximum, 2769, under her Wail and melee).
    rel_gate = "local gu = trttwo() if gu and trtPT and not UnitIsCharmed(gu) then trtPT = nil return true end "
    uncharmed = until("local u = trttwo() if u and not UnitIsCharmed(u) then local m = UnitHealthMax(u) "
                      "trtRP = (m and m > 1) and math.floor(UnitHealth(u) * 100 / m) or -1 return true end return false", every=0.5, mx=16,
                      c="the wait for the release: Two uncharmed on One's client, his health percent kept at that tick (trtRP)")
    # r618 (i3-20261115-062316 rows, AN7 `an7=none mp=nil`): the second possession came 13 s after the release (06:27:14, the shortest of
    # 3291051's 13-18 s, C++ urand(13000, 18000)), as the Second step began and before its 80 % push, so no tick saw Two uncharmed. The push
    # to 80 % is made in the Release step, 5 s after the release, and Two's percent is kept on every frame he is not charmed from then
    # on (trtMP), so the possession may come at any time after it.
    mp_watch = lua("if not trtMF then trtMF = CreateFrame('Frame') end trtMP = nil trtMF:SetScript('OnUpdate', function() local u = trttwo() "
                   "if u and not UnitIsCharmed(u) then local m = UnitHealthMax(u) if m and m > 1 then trtMP = math.floor(UnitHealth(u) * 100 / m) end "
                   "elseif u then trtMF:SetScript('OnUpdate', nil) end end) return 'mp armed'",
                   "AN7: Two's health percent kept on every frame he is not charmed, from the 80 % push to the second possession (trtMP)")
    rel = [pick_two(), w(0.5)] + hp_push("Two", 20, "h1", "h1e", every=0.5, gate=rel_gate) + [w(3), mark("h1x")] + \
          [lua("local u = trttwo() return 'two after=' .. tostring(u and UnitIsCharmed(u) and true or false)"), mark("h1y")] + heal_two() + \
          [pick_two(), w(0.5)] + hp_push("Two", 80, "h2", "h2e") + [w(1), mp_watch] + \
          [pick_alive(n, every=0.5, mx=8)] + one_reads("th2") + [lua(an6, "AN6: the threat after the release against the read before, as ratios"), mark("an6")]
    rs = Step("Release", "A GM hit takes Two to 20 %: she lets him go and casts Silence; his threat is back, One's unchanged (AN5, AN6)", rel,
              [E("two after=false", "lua", after="h1x", before="h1y", mn=1, quote="AN5: Two is uncharmed 3 s after he fell under 25 % (`ana:118-160` / 1043644, 3291051, `rows:415`)"),
               # r-ana1: the release Silence starts in the tick she comes back into view, so its `start` reaches the client before her
               # create and is dropped: only its hit is in the wire (w1 `seen` 13:27:53.129, `spell 18327 by 10436 hit` 13:27:54.596; w2
               # 13:27:56.242 / 13:27:57.708, 1.47 s each = the cast time)
               E("start 18327 by 10436", any_=["spell 18327 by 10436"], after="h1", before="h1y", mn=1,
                 quote="AN5: and her Silence on the release (`ana:142-143` / 1043644; its start or its hit: the start comes before she is in view)"),
               # round 2 (2026-11-08): the release sets her Silence timer to 13 s and her next possession to 13-18 s (`ana:142-145`
               # Silence_Timer = 13000, Possess_Timer = urand(13000, 18000) / 1043644 steps 10-12: 3291051 13, 15, 16 or 18 s, the Silence
               # event 1043642 back to 13 s, `rows:658-660`): from the release Silence's hit no Silence and no Possess for 11 s (the step is held
               # open to the window's end by the anchored window)
               # r294 (w2-20261108-200817 C++, 20:15:27.507 `start 18327 by 10436`): the 13 s run from the release Silence's cast start, 1.5 s
               # before its hit (w2 hit 20:15:16.021, next start 11.49 s after it; w1 rows 37.668 -> 49.364, 11.70 s), so the next Silence may start
               # 11.5 s after the hit: the window ends at hit + 11.0
               # st-anastari-20261223-122951: the release Silence that hits nobody logs its start and no hit, so a hit anchor slid to the next
               # Silence and read the possession 3 s after it: the anchor is the release Silence's first line, start or hit
               F("start 18327 by 10436", after="h1", anchor="18327 by 10436", plus=0.5, within=10.5,
                 quote="AN5: no second Silence within 11 s of the release Silence's hit (`ana:142-143` Silence_Timer = 13000 from the release cast's "
                       "start, 1.5 s before its hit / 1043644 step 12, `rows:660`)"),
               F("17244 by 10436", after="h1", anchor="18327 by 10436", plus=0, within=11,
                 quote="AN5: no new possession within 11 s of the release (`ana:145` Possess_Timer = urand(13000, 18000) / 3291051, `rows:658`, `rows:1222`)"),
               E("an6 two=", "lua", after="h1y", before="an6", mn=1, premise=True,
                 quote="both threat reads have One and Two (`.list threat`, before the possession and after the release); otherwise AN6 cannot be judged"),
               E("an6 two=back one=same", "lua", after="h1y", before="an6", mn=1,
                 quote="AN6: Two alone has his own threat back (0.7-1.4x of his read before plus his own damage between the reads at his threat "
                       "per damage before the first read, both from One's combat log) and One's is "
                       "unchanged (under 3x, or under 50 when his first read was 0: a missed swing) (`ana:62`, `ana:170`, `ana:137`: "
                       "the C++ keeps the possessed player's threat alone and gives it back, SH2 item 4, the old five-slot loop = D5 is gone; the rows "
                       "THREAT_STORE the possessed alone, header 9)")])
    # r267 (st-anastari-an7-rows-20261108.md, 4d5edb9e): the GM `.damage` push to 80 % is multiplied by Two's own damage-taken auras
    # (Recklessness 1719, Berserker Stance 2458, bot-chosen, timing-dependent) and her Wail ticks land between the push and the cast: rows
    # possessed him at 73.38 % (released 73.38 %), C++ at 77.29 % (released 77.28 %). Both restore the percent at the possession; the card
    # cannot make that percent 80. AN7 compares the release with Two's own percent kept on the last tick before the charm (trtMP; after
    # the charm One's client shows the possession body, 4769/4769). The 80 % push stays, so he is well above 30 % for her RANDOM pick.
    held = until("local u = trttwo() if not u then return false end if UnitIsCharmed(u) then return true end local m = UnitHealthMax(u) "
                 "if m and m > 1 then trtMP = math.floor(UnitHealth(u) * 100 / m) end return false", every=0.5, mx=60,
                 c="the wait for the second possession: Two's health percent kept on every tick he is not charmed (trtMP), up to 30 s")
    sec = Step("Second", "Two, pushed to about 80 % after the first release, is possessed again, then released at 20 %: his health is back to his percent at the second possession (AN7)",
               [mark("sec0"), held, lua("local u = trttwo() return 'two charmed=' .. tostring(u and UnitIsCharmed(u) and true or false)",
                                        "the second possession, read at the end of the wait"), w(2), mark("p2")] +
               [pick_two(), w(0.5), lua("trtRP = nil return 'rp'")] + hp_push("Two", 20, "h4", "h4e", every=0.5, gate=rel_gate) + [uncharmed, mark("rel2"),
               lua("if not trtRP or trtRP < 0 or not trtMP then return 'an7=none mp=' .. tostring(trtMP) .. ' rp=' .. tostring(trtRP) end "
                   "return 'an7=' .. ((math.abs(trtRP - trtMP) <= 3) and 'ok' or 'out') .. ' mp=' .. trtMP .. ' rp=' .. trtRP",
                   "AN7: Two's health percent at the first tick he is seen uncharmed (rp) against his percent on the last tick before the charm (mp)"), mark("an7")],
               [E("two charmed=true", "lua", after="sec0", before="p2", mn=1, premise=True,
                  quote="the second possession came (Two charmed on One's client at the end of the wait; it may come before this step begins, 13 s "
                        "after the release, so its `start 17244` can fall in the Release step); otherwise cannot judge"),
                E("an7=ok", "lua", after="rel2", before="an7", mn=1,
                  quote="AN7: Two's health at the second release is his percent at the second possession +-3, both printed (mp, rp), read on the last "
                        "tick before the charm and the first tick he is uncharmed (rows: a memo per possession, object data 3 at 1043643 p3, back at "
                        "1043644 p2; `ana:182-183`, `ana:130-131`: the C++ memo is taken at every possession, SH2 item 5, the old one-memo-a-fight = "
                        "D6 is gone)")])
    out = out_at("", n, 10436, "She dies to a gated GM kill: ziggurat 1 opens (AN8)")
    ad, cd = dr(11415, "z1", 0, "AN8", "ziggurat 1 (11415) is open 3 s after her death (`ana:96-102`, `inst:487-493` / 1043645, `rows:416`)")
    out.actions += ad
    out.checks += cd
    hd = H("Measures W2, W3, X1, AN1-AN8 (AN9 and AN10 are E / U).",
           "Expected reds: none expected (D5 and D6 are fixed in the C++ by SH2 items 4 and 5 on 1181dev, `ana:62`, `ana:137`, `ana:170`, `ana:182-183`).",
           "One is held under 30 % from a+15 (a plain GM `.damage` on himself, never healed after), so either side's possession can take Two only: the "
           "C++ RANDOM 0 includes the top. Guesses for the lab: UnitIsCharmed works on a party member; `.list threat` prints `<v> - Player <name> (`; Two is "
           "killed by nothing (his health is pushed by `.damage`, healed by `.modify hp`, said; a push under the possession stops at his release, "
           "r-ana1: a second hit after the release killed him); the 20 % hit may come while she is casting, the release is read 3 s later.")
    add("st-anastari", "Anastari", "Stratholme: Baroness Anastari -- Wail, Curse, Silence, the possession, the release, the second possession, ziggurat 1 (AN1-AN8)",
        finish(setup, [s1, rs, sec, out]), 360 + 150, "both", hd, companion=["Two"], setup_reason=TWO_SETUP_WHY % ("1", "three server clears", 510),
        trash_why=("the trash within reach of %s (%d spawns) is despawned by the server's clear in three circles before the hop to her "
                   "(`.trace clear`; the Crypt Acolytes kept out: crystal 1 is not her card)" % (CLEAR_WHERE["anastari"], len(CLEAR["anastari"]))))



def dead_wait(c="the kill ends when the target is dead"):
    return until("if not UnitExists('target') then return true end return UnitIsDead('target') and true or false", every=0.5, mx=120, c=c)


SWING_SEC = 45  # s of One's own swing before the said hit finishes a unit


def one_kills(name, entry, tag):
    """One pulls and kills the unit as a player (GM off), then GM on again; the mark `k<tag>` right after the death."""
    # r226: no player() before the mark: engage_here's own GM off comes after `p<tag>`; GM off ahead of the mark started the fight before it
    # r237 (i2 crystals, ramstein): engage_here ends with `melee = false`, which stopped the swing 0.3 s after its first hit and One stood in
    # the unit's melee for 60 s (4 of 5 acolytes alive, the 13th abomination alive). The hold stays on (`keep`): One swings to the kill, the
    # swing is said again by trtswing() when the client lost it (a knock), and after SWING_SEC s without a death a said FALLBACK `.damage`
    # (spell form) on the selection finishes the unit while it lives. The hold ends after the death.
    return engage_here(name, entry, mk="p" + tag, ma="a" + tag, keep=True) + [
        until("if not UnitExists('target') then return true end if UnitIsDead('target') then return true end trtswing() return false",
              every=1, mx=SWING_SEC, c="the kill by One's swing (the hold stays on, the swing is said again if the client lost it)"),
        until("if not UnitExists('target') then return true end return UnitIsDead('target') and true or false", every=1, mx=60,
              sayc=GM_HIT % dmg_for(entry),
              c="FALLBACK: the kill is a said GM hit (spell form) on the selected unit, only while it lives after %d s of One's swing (r237: the swing stopped, 20 clauses)" % SWING_SEC),
        MELEE_OFF, mark("k" + tag)] + gm_on()


def acolyte_sweeps(i, c):
    """st-crystals: crystal c's acolytes but the one One kills (`last`: the acolyte farthest from the rest) by GM-off `.aoedamage` sweeps
    (setup_clear.aoe_cover over a 1 yd grid round the acolytes: every swept one whole, `last` never in reach, 4 yd spare; the crystal, the
    other crystals' acolytes and the bosses never in reach). Each crystal's five stand within 9 yd (the central one on the ziggurat's top,
    two pairs 8-9 yd off it), so a spot cannot be outside `last`'s aggro: One is GM off there for the sweep only (about 4 s) and GM on
    again after it, which drops any aggro before the hop to `last` (a lab point). Returns (actions, checks, last guid)."""
    lst = ACOLYTES[c]
    last = max(lst, key=lambda a: (min(SC.d3(sp(a), sp(b)) for b in lst if b != a), a))
    units = [(str(g), sp(g), SPAWN[g][3] + 1.0) for g in lst if g != last]  # wander 0 + 1 (crystal_sweep's slack)
    others = [("acolyte %d" % g, sp(g), SPAWN[g][3] + 1.0) for g, v in sorted(SPAWN.items())
              if v[5] == 10399 and g not in lst and g not in NOT_THERE]
    never = [("the kept acolyte %d" % last, sp(last), SPAWN[last][3] + 1.0), ("crystal %d" % c, sp(c), 1.0)] + others
    # the candidates: each swept acolyte's spot and each pair's midpoint, pushed 0-4 yd straight away from `last` (the platform's floor
    # ends a few yd past the pairs: a grid round them found spots with no floor)
    lp = sp(last)
    cands = []
    for j, u in enumerate(units):
        for v in units[j:]:
            m = ((u[1][0] + v[1][0]) / 2, (u[1][1] + v[1][1]) / 2, (u[1][2] + v[1][2]) / 2)
            dd = SC.d2(m, lp) or 1.0
            cands += [(m[0] + (m[0] - lp[0]) / dd * t, m[1] + (m[1] - lp[1]) / dd * t, m[2]) for t in (0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4)]
    # round A (st-crystals w2-20261108-164618): `.aoedamage` reads its radius as an integer (ExtractInt32, Commands.cpp:2965-2966), so the old
    # tenth-yard r ("4.5") failed the parse and swept the default 10 yd, the kept leader 53268 with it. The search now takes whole yards
    # (`whole`): the spot moves away from the kept acolyte instead of squeezing r.
    # aoe_cover measures from the candidate's own z; the sweep stands on the floor's z (fz), a hair off, and that hair can put the kept
    # acolyte inside r + slack + 3 (check_reach in aoe_at). Such a spot is banned and the cover searched again without it.
    banned = []
    while True:
        spots = SC.aoe_cover("st-crystals crystal %d" % (i + 1), units, never, 40, margin=3.0, cands=[q for q in cands if q not in banned], whole=True)
        plan, bad = [], None
        for j, (at0, _r, names) in enumerate(spots, 1):
            what = "crystal %d's acolyte sweep %d" % (i + 1, j)
            at = (at0[0], at0[1], fz(at0[0], at0[1], at0[2], what))
            mu = [u for u in units if u[0] in names]
            # whole yards from the floor's z (check_reach in aoe_at guards it); the five are one formation that aggroes together (creature_groups
            # 53268, flag 2), so the sweep comes 0.3 s after `.gm off` (`quick`) and each sweep's deaths are exactly its own (`exact`)
            r = int(math.ceil(max(SC.d3(at, u[1]) + u[2] + 1.0 for u in mu)))
            nv = [n[:3] for n in never] + boss_never(at, r)
            if any(SC.d3(at, n[1]) < r + n[2] + 3.0 for n in nv):
                bad = at0
                break
            plan.append((at0, at, r, names, mu, nv, what))
        if bad is None:
            break
        banned.append(bad)
    acts, chk = [], []
    for j, (at0, at, r, names, mu, nv, what) in enumerate(plan, 1):
        a, k = SC.aoe_at(K, gxyz(at0[0], at0[1], at0[2], what), "FALLBACK, setup: %s, between acolytes %s" % (what, ", ".join(names)),
                         r, 50000, "a%d%d" % (i + 1, j), deaths=[(10399, len(mu), "crystal %d's acolytes %s" % (i + 1, ", ".join(names)))],
                         at=at, must=mu, never=nv, quick=True, exact=True)
        acts += a
        chk += k
    return acts, chk, last



def card_crystals():
    # the crystals need neither Barthilas nor the gauntlet gate (CR1 is the crystal's own list of its acolytes, `str:330-363`;
    # a hop passes the gate); the acolytes are the subject, so the Setup clears nothing: one hop to crystal 1's foot, W2 at it
    acts, chk = st_head()
    a, c = enter("undead")
    a2, c2 = SC.setup([], SC.at_subject(K, gxyz(HOP_AT[53955][0], HOP_AT[53955][1], HOP_AT[53955][2], "crystal 1's foot"),
                                        "FALLBACK, setup: crystal 1's foot (it hovers at z 195.8 over its ziggurat; one teleport)", "u",
                                        spot=HOP_AT[53955], what="crystal 1's foot"))
    pa, pc = proof_unit(NM(10415), 10415, cls(CLASS[10415]))
    setup = setup_step("Setup: a new instance, the Back Entrance (2214), one hop to crystal 1's foot on its level (W2 at it), GM on", acts + a + a2 + pa, chk + c + c2 + pc)
    pa, pca = [], []
    for g_ in (6911, 6908):
        a, c = dr(g_, "po%d" % g_, 1, "CR3", "the port %d is shut before the third crystal (spawn state, `inst:185-212`)" % g_)
        pa += a
        pca += c
    steps = [Step("Ports", "Both ports (6911, 6908) are shut before the crystals fall (CR3)", pa, pca)]
    for i, c in enumerate(CRYSTALS):
        # the acolytes but the last by GM-off sweeps from outside the last one's aggro, then one hop to the last, One kills it
        sa, sk, last = acolyte_sweeps(i, c)
        # wave 1 (st-wave1-reds-20261108.md 3a, w2 C++): `.go creature` goes to the live spot, and the last acolyte, aggroed by the sweeps,
        # was running home on a lower ledge (dz 3.1); a 3 s settle, then the hop to his spawn spot
        ha, hk = SC.at_subject(K, gxyz(*sp(last), "crystal %d's last acolyte %d's spot" % (i + 1, last)),
                               FALL_HOP % ("the one teleport to crystal %d's last acolyte %d's spawn spot, on its level" % (i + 1, last)),
                               "c%d" % (i + 1), spot=sp(last), what="crystal %d's last acolyte" % (i + 1))
        a = gm_on() + [mark("cb0_%d" % i)] + sa + [w(3)] + ha + back_off(NM(10399)) + one_kills(NM(10399), 10399, str(i + 1)) + [mark("cb1_%d" % i)]
        k = sk + hk + [E("hp- 10399 0/", after="cb0_%d" % i, before="cb1_%d" % i, mn=len(ACOLYTES[c]), per_unit=True, premise=True,
                         quote="the %d acolytes within 50 yd of the crystal %d died (CR1); otherwise cannot judge" % (len(ACOLYTES[c]), c))]
        # round 2 (2026-11-08): the speaker is read too: the C++ yells from a Thuzadin Acolyte 10399 summoned under the crystal (`str:318-326`),
        # the rows say both lines as 10399 (1041502 steps 1 and 5, datalong2 10399, `rows:499`, `rows:503`); every fall yells "toppled", the third also "destroyed"
        yell = "Thuzadin Acolyte yells: The Ash'ari Crystals have been destroyed" if i == 2 else "Thuzadin Acolyte yells: An Ash'ari Crystal has been toppled"
        # wave 1 (3b, w1 rows): the rows drop the crystal 0.36 s after the last acolyte's death, before trt's kill mark `k`; both clauses hang
        # on that death (the wire's `hp- 10399 0/`, the first after One's pull `a<i>`)
        an = dict(after="a%d" % (i + 1), anchor="hp- 10399 0/", anchor_log="wire")
        chk = k + [E("hp- 10415 0/", within=3, mn=1, quote="CR1: crystal %d falls within 3 s of the last acolyte's death (`str:330-363` / 1041501, cond 329020, `rows:330`)" % (i + 1), **an),
                   E(yell, "chat", within=4, mn=1, mx=1, **an,
                     quote="CR2: the zone yell, by a Thuzadin Acolyte (`str:318-320` / 1041502 step 1, `rows:499`)" if i < 2 else
                     "CR3: the second zone yell, by a Thuzadin Acolyte (`str:323-325`, `inst:185-212`, `inst:657-661` / 1041502 step 5, `rows:503`)")]
        if i == 2:
            chk.append(E("Thuzadin Acolyte yells: An Ash'ari Crystal has been toppled", "chat", within=4, mn=1, mx=1, **an,
                         quote="CR2: the third fall yells \"toppled\" too, before \"destroyed\" (`str:318-320` / 1041502 step 1, `rows:499`)"))
        if i == 2:
            a += [w(4)] + door_read(6911, "po1") + door_read(6908, "po2")
            chk += [door_check("po1", 0, "CR3: the gauntlet port 6911 is open after the third fall"), door_check("po2", 0, "CR3: and the slaughter port 6908")]
        steps.append(Step("Crystal%d" % (i + 1), "The acolytes of crystal %d die (the last by One): the crystal falls, the yell (CR1, CR2)" % (i + 1), a, chk))
    hd = H("Measures W2, W3, X1, CR1-CR3.", "Expected reds: none.",
           "Guesses for the lab: the acolytes within 50 yd die to GM-off `.aoedamage` sweeps (marks aea<crystal><n>) but the last of each crystal, which One "
           "kills in melee after one hop to it; W2 is read at crystal 1 itself (the Setup's unit, 10415: its `.npc aiinfo` class).")
    add("st-crystals", "_events", "Stratholme: the Ash'ari Crystals -- the acolytes, the falls, the yells, the ports (CR1-CR3)",
        finish(setup, steps), 480, "both", hd,
        trash_why="the acolytes are the card's own kills: GM-off `.aoedamage` sweeps but the last of each crystal, which One kills (SHEET 5.1)")


# (st-ramstein): the crystals fall to one GM-off sweep each, the abominations' twelve to sweeps from spots the thirteenth is
# far from, the 34 Mindless Undead to a sweep where they stand.
RAM_13 = 54026  # the thirteenth abomination (a Venom Belcher 10417, wander 8): the only one that keeps 32 yd off every sweep spot (r <= 40)
# r269 (st-r269-cards-20261108.md case 2b): the 34 Mindless Undead run from their point 1 (3941.29 -3394.84) back to their home round the
# square at once (both modes: `move 11030 run to 4010.0 -3419.6` ~4.7 s splines, then MoveRandom within ~11 yd of 4012 -3419): `inst:544-558`
# sets the home to a random point within 10 yd of 4012.0 -3418.92 117.294, MoveRandom 5 yd. The sweep is at the square, after they arrive.
SQUARE_AT = (4012.0, -3418.92, 117.29)  # the slaughter square's middle (`inst:562-564`): the Mindless Undead's home, their sweep's spot
WALK_DOWN = (4037.194, -3473.742, 121.739)  # where one abomination walks every 35-45 s after an aggro (`inst:744` / 3291007-8 `rows:871-874`)


def crystal_sweep(i, c):
    """Crystal c's acolytes by one GM-off `.aoedamage` from the central one's spot: the crystal's UpdateAI (`str:330-363`, every 2 s)
    drops it when every acolyte it listed within 50 yd is dead. The hop's 3 s settle is one tick of it before the sweep (its list is
    taken on its first tick); the crystal's fall is read 4 s after the sweep."""
    acs = ACOLYTES[c]
    cen = min(acs, key=lambda a: max(SC.d3(sp(a), sp(b)) for b in acs))
    at = sp(cen)
    r = int(math.ceil(max(SC.d3(at, sp(a)) + SPAWN[a][3] + 1.0 for a in acs) + 1.0))
    others = [("acolyte %d" % g, sp(g), 0.0) for g, v in SPAWN.items() if v[5] == 10399 and g not in acs and g not in NOT_THERE and SC.d3(at, sp(g)) < r + 30]
    a, k = SC.aoe_at(K, ".go creature %d" % cen, "FALLBACK, setup: beside crystal %d's central acolyte %d, its %d acolytes within %d yd (3D)" % (i, cen, len(acs), r),
                     r, 50000, "cr%d" % i, deaths=[(10399, len(acs), "crystal %d's acolytes, CR1's condition (`str:342-356`)" % i)], settle=3,
                     at=at, must=[(str(g), sp(g), SPAWN[g][3] + 1.0) for g in acs], never=boss_never(at, r) + others)
    a += [w(4), mark("cf%d" % i)]
    k.append(E("hp- 10415 0/", after="aecr%d" % i, before="cf%d" % i, mn=1, premise=True,
               quote="crystal %d (%d) fell after its acolytes (`str:350-356` / 1041501 `rows:330`); otherwise the ports stay shut and RA1 cannot be judged" % (i, c)))
    return a, k


def undead_sweep(tag="mu"):
    """The 34 Mindless Undead of Ramstein's death by two GM-off sweeps at their home round the square (st-ramstein's Death step and the
    baron cards' Chain share it: one place to change); the caller holds until 20 s after the death first, so they are back from point 1.
    Returns aoe_at's (actions, checks): the premise `hp- 11030 0/` x34 between ae<tag> / ae<tag>e."""
    sqz = fz(SQUARE_AT[0], SQUARE_AT[1], SQUARE_AT[2], "the square, the undead's home")
    return SC.aoe_at(K, gxyz(SQUARE_AT[0], SQUARE_AT[1], SQUARE_AT[2], "the square, the undead's home"),
                     "FALLBACK, setup: the undead's home round the square (`inst:544-558`: home within 10 yd of 4012 -3418.92, MoveRandom 5)", 25, 50000, tag,
                     deaths=[(11030, 34, "the Mindless Undead of Ramstein's death, `inst:544-558` / 3291003 `rows:885-918`")], passes=2,
                     at=(SQUARE_AT[0], SQUARE_AT[1], sqz), must=[("their home round the square", SQUARE_AT, 16.0)],
                     never=boss_never(SQUARE_AT, 25))


def abom_sweeps(all13=False, tag="ab"):
    """The twelve abominations but RAM_13 by GM-off sweeps (setup_clear.aoe_cover over a 2 yd grid, r <= 40): every one whole (spawn +
    wander 8 + 1.5), RAM_13 never in a sweep (its wander + 6) nor within 32 yd of a spot (One GM off there is outside its aggro), the
    Baron 54241 and the trigger 54416 never in reach. Then one sweep at WALK_DOWN: every aggro sets the walk-down timer to 20 s
    (`inst:501`; rows 1041604 / 1041704 step 11 -> 1610041) and a walker may be on its way there.
    `all13` (the baron cards' Chain): all thirteen by the sweeps, none kept for One (the chain only needs Ramstein, RA4's thirteenth death);
    `tag`: the sweeps' mark prefix.
    Round A (st-ramstein w2-20261108-164618): a Bile Spewer the sweep kills leaves four Bile Larvae 10697 at its death spot in the same ms,
    and no later sweep reached them; they then filled the Black Guards' tab ring. Each sweep (and the walk-down's) runs twice
    (`passes=2`, 1.5 s apart): the larvae stand inside the same circle by construction. Spots and radii are unchanged."""
    units = [(str(g), sp(g), SPAWN[g][3] + 1.5) for g in ABOMS if all13 or g != RAM_13]
    never = ([] if all13 else [("the thirteenth %d" % RAM_13, sp(RAM_13), SPAWN[RAM_13][3], 32.0)]) + [
        ("the Baron 54241", sp(BARON_G), 10.0, 30.0), ("the trigger 54416", sp(54416), 5.0)]
    cands = [(float(x), float(y), min(units, key=lambda u: SC.d2(u[1], (x, y)))[1][2]) for x in range(3980, 4110, 2) for y in range(-3450, -3370, 2)]
    spots = SC.aoe_cover("%s abominations" % ("the chain" if all13 else "st-ramstein"), units, never, 40, margin=6.0, cands=cands)
    acts, taken = [], 0
    for i, (c, _r, names) in enumerate(spots, 1):
        z = fz(c[0], c[1], c[2], "the abominations' sweep %d" % i)
        at = (c[0], c[1], z)
        mu = [u for u in units if u[0] in names]
        r = int(math.ceil(max(SC.d3(at, u[1]) + u[2] + 1.0 for u in mu)))
        a, _k = SC.aoe_at(K, gxyz(c[0], c[1], c[2], "the abominations' sweep %d" % i), "FALLBACK, setup: the sweep spot %d of %d (abominations %s)" % (i, len(spots), ", ".join(names)),
                          r, 50000, "%s%d" % (tag, i), passes=2, at=at, must=mu, never=[n[:3] for n in never] + boss_never(at, r))
        acts += a
        taken += len(mu)
    wz = fz(WALK_DOWN[0], WALK_DOWN[1], WALK_DOWN[2], "the walk-down point")
    a, _k = SC.aoe_at(K, gxyz(WALK_DOWN[0], WALK_DOWN[1], WALK_DOWN[2], "the walk-down point"), "FALLBACK, setup: the walk-down point 4037.2 -3473.7 (a walker on its way)",
                      30, 50000, tag + "w", passes=2, at=(WALK_DOWN[0], WALK_DOWN[1], wz), never=[n[:3] for n in never] + boss_never(WALK_DOWN, 30))
    assert taken == len(units), taken
    return acts + a, spots


RAM_HOME = (4033.009, -3404.3293, 115.3554)  # Ramstein's MovePoint and home (`inst:1063-1066` SummonRamstein, from 4032.35 -3380.57 at the corridor's top)
GUARD_SWEEP = (4033.1, -3399.2, 115.6)  # the Black Guards' corridor middle: their summon box at its top (4032.84-4034.84 -3380.57..-3378.57, `inst:1016`) and their home at its foot (4033.34 -3419.75, `inst:1018-1019`) both within 24 yd


def chain_sweeps():
    """The baron cards' chain through RA9 (the Baron selectable, the guards' doors open): each crystal's acolytes by one sweep (crystal_sweep:
    the crystal falls), the thirteen abominations by sweeps (abom_sweeps(all13): RA4's thirteenth death summons Ramstein), Ramstein by a
    gated `.die` at his home in the square, the 34 Mindless Undead of his death by the sweep at their point 1 (undead_sweep), and the five
    Black Guards (summoned 60 s after his death, `inst:1000-1029`) by one sweep over their corridor once their yell is heard. No hop per
    unit, no `.die` per trash unit. Returns (actions, checks)."""
    acts, chk = [], []
    for i, c in enumerate(CRYSTALS, 1):
        a, k = crystal_sweep(i, c)
        acts += a
        chk += k
    ka, spots = abom_sweeps(all13=True, tag="cb")
    acts += [lua("return 'abominations'"), mark("ab0")] + gm_on() + ka + [lua("return 'abominations done'"), mark("ab1")]
    chk.append(E("hp- 10416 0/", any_=["hp- 10417 0/"], after="ab0", before="ab1", mn=13, per_unit=True, premise=True,
                 quote="the 13 abominations died to the sweeps (spots %s; RA4: the thirteenth death summons Ramstein, `inst:517-547`); otherwise cannot judge"
                       % "; ".join("%.0f %.0f r%d" % (c[0], c[1], r) for c, r, _n in spots)))
    acts += [say(gxyz(RAM_HOME[0], RAM_HOME[1], RAM_HOME[2], "Ramstein's home in the square"),
                 "FALLBACK, setup: One to Ramstein's home in the square (`inst:1063-1066`: he walks there from the corridor's top, 24 yd)"), w(3),
             lua("return 'ramstein'"), mark("rm0"), w(6)] + kill_named(NM(10439), 10439, 1, die=True, once=True, tabs=6, face=False) + [
             lua("return 'ramstein done'"), mark("rm1"), stamp("trtRM"), hold_until("trtRM", 20)]
    ua, uc = undead_sweep("cu")
    gz = fz(GUARD_SWEEP[0], GUARD_SWEEP[1], GUARD_SWEEP[2], "the Black Guards' corridor middle")
    gtop = [("guards' summon corner %d %d" % (dx, dy), (4032.84 + dx, -3380.567 + dy, 119.74), 1.0) for dx in (0, 2) for dy in (0, 2)]
    ga, gc = SC.aoe_at(K, gxyz(GUARD_SWEEP[0], GUARD_SWEEP[1], GUARD_SWEEP[2], "the Black Guards' corridor middle"),
                       "FALLBACK, setup: the Black Guards' corridor middle (they walk from its top to its foot)", 24, 50000, "cg",
                       deaths=[(10394, 5, "the five Black Guards, `inst:1012-1022` (RA9)")], passes=2,
                       at=(GUARD_SWEEP[0], GUARD_SWEEP[1], gz), must=gtop + [("their home", (4033.34, -3419.75, 116.35), 1.0)],
                       never=boss_never(GUARD_SWEEP, 24))
    acts += ua + [lua("return 'guards'"), mark("gd0"), hold_until("trtRM", 55), wait_for("chat", "Who dares disturb our master", 20, after="gd0"), w(2)] + ga
    chk += [E("hp- 10439 0/", after="rm0", before="rm1", mn=1, premise=True, quote="Ramstein died (the chain, RA8); otherwise cannot judge")] + uc + gc
    return acts, chk



def card_ramstein():
    # RA1 needs the gauntlet port 6911 open before the pull, and it opens when every crystal is dead (`inst:180-205`
    # CheckCristals: both ports ACTIVE); a crystal dies when its acolytes are (`str:330-363`). Nothing else: Barthilas has no instance
    # data the square reads, and the gauntlet gate only shuts the street (a hop passes it). The old Setup's Barthilas, gate and 18
    # acolyte hops with `.die` (trash_kill's hop-again retry) are three sweeps and one hop to the first abomination.
    sq = (4040.0, -3400.0, 115.0)  # FD1: the square's floor is 114.985 here (z 117 was 2.0 yd over it)
    e0 = SPAWN[ABOMS[0]][5]
    a0 = ABOMS[0]
    acts, chk = st_head()
    a, c = enter("undead")
    acts += a
    chk += c
    subj = SC.at_subject(K, ".go creature %d" % a0, FALL_HOP % ("the one teleport to the first abomination %d (the crystals are down)" % a0), "u",
                         read_target=[pick_alive(NM(e0), every=0.5, mx=8)], what="the abomination %d" % a0)
    a, c = SC.setup([crystal_sweep(i + 1, cry) for i, cry in enumerate(CRYSTALS)], subj)
    acts += a
    chk += c
    for g_ in (6911, 6908):
        a, c = dr(g_, "po%d" % g_, 0, "CR3", "the port %d is open after the three crystals (the setup's sweeps)" % g_)
        acts += a
        chk += c
    pa, pc = proof_unit(NM(e0), e0, ["AI"])
    acts += pa + back_off(NM(e0))
    chk += pc
    setup = setup_step("Setup: a new instance, the Back Entrance (2214), the three crystals' acolytes by one GM-off sweep each (the crystals fall), one hop to the "
                       "first abomination on its level, the ports read open, W2 there", acts, chk)
    n0 = NM(e0)
    ad, cd = dr(6911, "ra1", 1, "RA1", "the gauntlet port 6911 is shut 3 s after an abomination's aggro (`inst:508-516` / 1041604, 1041704)")
    s1 = pull_at("", n0, e0, 6, cd, "One pulls the first abomination: the gauntlet port shuts (RA1)", mids=[(4, ad)])
    ae, ce = dr(6911, "ra3", 0, "RA3", "the port 6911 is open again 5 s after the abominations' evade (`inst:574-580` / 1041605, 1041705)")
    s2 = Step("Evade", "One a GM again: the abominations evade, the port opens (RA3)", gm_evade("e", 8) + ae, ce)
    ka, spots = abom_sweeps()
    s3 = Step("Kills", "GM-off sweeps kill twelve abominations (12 of 13, said), the thirteenth lives", [mark("kl0")] + gm_on() + ka + [lua("return 'kills done'"), mark("kl1")],
              [E("hp- 10416 0/", any_=["hp- 10417 0/"], after="kl0", before="kl1", mn=12, mx=12, per_unit=True, premise=True,
                 quote="exactly twelve abominations died to the sweeps (spots %s), the thirteenth %d lives; otherwise cannot judge"
                       % ("; ".join("%.0f %.0f r%d" % (c[0], c[1], r) for c, r, _n in spots), RAM_13))])
    lg = RAM_13
    l_e = SPAWN[lg][5]
    ta, tc = SC.at_subject(K, ".go creature %d" % lg, FALL_HOP % ("the one teleport to the thirteenth abomination %d (its live spot)" % lg), "u13",
                           read_target=[pick_alive(NM(l_e), every=0.5, mx=8)], what="the thirteenth abomination %d" % lg)
    a4, c4 = dr(11808, "r4", 0, "RA4", "ziggurat 4 (11808) is open 2 s after the thirteenth death (`inst:517-547`, `inst:1061-1070` / 3291005 -> 3291001)")
    a5, c5 = dr(11808, "r5", 1, "RA5", "and shut again 7 s after it (3291005 +5)")
    # r1 (st-ramstein w1/w2-20261108-131837, both modes): the yell and the summon come with the thirteenth death itself (wire 13:27:39.043
    # hp- 10417 0/ and seen 10439, chat 13:27:39.045 the yell), and `k13` is set after one_kills' death poll, 1 s late (13:27:40): a window
    # after `k13` missed both. The three windows count from the death line (`anchor_on`), searched from the pull's mark `a13`.
    k13d = "hp- %d 0/" % l_e
    s4 = Step("Thirteenth", "One kills the thirteenth abomination: the Baron's yell, ziggurat 4, Ramstein and his yell (RA4, RA5)",
              ta + back_off(NM(l_e)) + one_kills(NM(l_e), l_e, "13") + [w(2)] + a4 + [w(5)] + a5 + [w(2), mark("k13x")],
              tc + c4 + c5 + [E("So you see fit to toy", "chat", after="a13", anchor=k13d, within=4, mn=1, mx=1, quote="RA4: the Baron's yell at the thirteenth death (`inst:528-534`, 3291005 +0, `rows:866`)"),
                         E("seen 10439 hp", after="a13", anchor=k13d, within=6, mn=1, quote="RA4: Ramstein 10439 appears at the thirteenth death (`inst:534`, `inst:1003-1013` / 3291005 -> 3291001, `rows:868`)"),
                         E("Ramstein hunger", "chat", after="a13", anchor=k13d, plus=4, within=4, mn=1, mx=1, quote="RA5: Ramstein's yell 5 s after the thirteenth death, in d+4..d+8 (`inst:533`, `inst:941-950` / 3291005 +5, `rows:870`)")])
    rn = NM(10439)
    s5 = pull_at("2", rn, 10439, 16, [Wn("RA6", 10439, 5568, 2, 4.5, "Trample 5568 at 3 s (`ram:52-58` / 1043911, `rows:381`)", since="p2", anchor="a2"),
                                     Wn("RA6", 10439, 5568, 9, 11.5, "and again at 10 s", since="p2", anchor="a2"),
                                     Wn("RA7", 10439, 17307, 11, 13.5, "Knockout 17307 at 12 s (`ram:94-102` / 1043912, `rows:382`)", since="p2", anchor="a2")],
                 "Ramstein is pulled as a player: Trample, Knockout (RA6, RA7)", step="Timers", heal_at=(7, 13))
    ar, cr = dr(6911, "ra11", 0, "RA11", "his evade: the port 6911 is open 5 s after (`ram:52-61` / 1043902, `rows:380`)")
    s6 = Step("Evade2", "One a GM again: Ramstein evades, the port opens (RA11)", gm_evade("e2", 8) + ar, cr)
    s7 = pull_at("3", rn, 10439, 5, [], "One pulls him again", step="Again")
    s8 = out_at("3", rn, 10439, "Ramstein dies to a gated GM kill (RA8)", hold=0.1)
    # r1 (st-ramstein w1/w2-20261108-131837, both modes the same): (1) the Guards' window was read after the Death step's d+94 hold, so
    # gy0 came at d+98 while the yell and the guards came at d+60 (chat 13:29:30.053, Ramstein dead 13:28:30.419); the d+95 read moves
    # into the Guards step, after the guards' window. (2) The gate does not shut at d+91 in either mode: DoUseDoorOrButton(.., 91)
    # (`inst:542`) and the rows' open-door command (3291003 datalong2 91, `rows:884`) both end in GameObject::UseDoorOrButton, and
    # GameObject::Update resets a door only when the template has an autoCloseTime (`GameObject.cpp:671`); 175358's data2 is 0, so the
    # gate stays open (chat 13:30:05 GO State 0 at d+95, both modes). (3) The 34 Mindless Undead come at 3929.6 -3384.3 (`inst:546`) and
    # run to 3941.3 -3394.8, ~95 yd from One: a `.npc near 60` never lists them; the wire sees all 34 at the death (13:28:30.419).
    # (4) One stood GM off from the Again pull: the guards aggroed One on their walk (attack start 13:29:34, d+64), and in the GuardKills
    # the corpse of the first guard was the name pick and the tab cycled the living Mindless Undead (ftpl 21): 1 of 4 `.die`, then the
    # fifth's pull never came (abort, line 1121). GM on right after the death; the 34 undead die by name first, as the chain's undead_sweep does.
    # r267 (st-ramstein GuardKills, both modes nelze posoudit: `hp- 11030 0/` 28x rows, 27x C++ of the 34 asked): the old kills were one
    # `.die` a name pick, and the pick took corpses and the tab ran dry. The count is the summon's own: 34, `inst:544-558` (`for i < 34`
    # SummonCreature 11030 at 3929.6 + frand(0, 3), -3384.3 + frand(0, 3), 120, a 30 min timed despawn, MovePoint 1 to 3941.29 -3394.84
    # 119.69 at run) and the rows 3291003 (`rows:885-918`, 34 summons at 3931.1 -3382.8 120) -> 3291010 (`rows:879-881`, the same point
    # 1); map 329 has no spawn of 11030. r269 (C++ 0 of 34, st-r269-cards-20261108.md case 2b): after point 1 both modes run them home
    # round the square (a random point within 10 yd of 4012 -3418.92, MoveRandom 5 yd), ~74 yd from point 1: the sweep is at SQUARE_AT at
    # trtD+20 (they are back), two GM-off passes; the read window ends 2 s after the second, so their death packets are in it.
    ua, uc = undead_sweep("mu")
    s8.actions += [stamp("trtD")] + gm_on() + [hold_until("trtD", 3)] + door_read(49594, "sg1") + [hold_until("trtD", 20)] + ua + [
        say(gxyz(sq[0], sq[1], sq[2], "the slaughter square"), "FALLBACK, setup: back to the square for the guards (one hop)"), w(3)]
    s8.checks += uc
    s8.checks += [door_check("sg1", 0, "RA8: the slaughter gate 49594 is open at d+3 (`inst:542` / 1043903 -> 3291003, `rows:884`)"),
                  E("seen 11030 hp", after="d3", anchor="hp- 10439 0/", within=6, mn=34, mx=34, per_unit=True,
                    quote="RA8: 34 Mindless Undead 11030 at Ramstein's death (D14; `inst:544-558`, `rows:885-918`)")]
    s9 = Step("Guards", "60 s after the death: five Black Guards, their yell, ziggurats 4 and 5 open (RA9); the slaughter gate at d+95 (RA8)",
              [hold_until("trtD", 57), mark("gy0"), hold_until("trtD", 64), mark("gy1")] + door_read(11808, "gz4") + door_read(35848, "gz5") +
              [hold_until("trtD", 94), mark("sg2x")] + door_read(49594, "sg2"),
              [E("Who dares disturb our master", "chat", after="gy0", before="gy1", mn=1, mx=1, quote="RA9: the Black Guards' yell at d+60, read trtD+57..+64 (trtD = d+0.8) (`inst:941-977` / 3291003 +60, `rows:919-927`)"),
               E("seen 10394 hp", after="gy0", before="gy1", mn=5, per_unit=True, quote="RA9: five Black Guards 10394"),
               door_check("gz4", 0, "RA9: ziggurat 4 (11808) is open"), door_check("gz5", 0, "RA9: and ziggurat 5 (35848)"),
               door_check("sg2", 0, "RA8: and still open at d+95: the 91 s restore (`inst:542`, `rows:884`) needs the template's autoCloseTime "
                          "(`GameObject.cpp:671`), and 175358 has none -- both modes leave it open")])
    # the Mindless Undead died in the Death step (one sweep, read there); the guards stand stacked at 4033.34 -3419.75
    # (`inst:960`), so a sweep cannot leave the fifth: four gated `.die`, one each (no facing: the GM command needs none).
    kk = gm_on() + [mark("g4a")]
    for _ in range(4):
        kk += kill_named(NM(10394), 10394, 1, die=True, once=True, face=False)
    # r269 (C++ forbid g4a..g4b nelze: no chat line in its window): One's `.gps` reply is one
    kk += [w(1)] + gps_self("g4r") + [mark("g4b")]
    s10 = Step("GuardKills", "GM kills four Black Guards, One kills the fifth: the Baron's \"ready\" yell (RA10)",
               kk + one_kills(NM(10394), 10394, "5g") + [w(4), mark("k5gx")],
               [E("hp- 10394 0/", after="g4a", before="g4b", mn=4, mx=4, per_unit=True, premise=True,
                  quote="four Black Guards died to the GM kills, the fifth lives for One; otherwise RA10 cannot be judged"),
                F("Time to take matters", "chat", after="g4a", before="g4b", quote="RA10: no yell before the fifth guard (`inst:348-358` / 1039440, `rows:403`)"),
                # r269 (C++ RA10 0x): the yell is the fifth guard's death instant (15:41:44.850 vs `hp- 10394 0/` 15:41:44.849), before k5g (set
                # after one_kills' death poll): anchored on the death line after a5g (the four GM kills are before a5g)
                E("Time to take matters", "chat", after="a5g", anchor="hp- 10394 0/", within=4, mn=1, mx=1, quote="RA10: the Baron's ready yell when the fifth dies")])
    hd = H("Measures W2, W3, X1, RA1, RA3-RA11 (RA2 is E, RA12 / RA13 are U).", "Expected reds: none expected; D14 (RA8) shows if the 34 Mindless Undead count differs.",
           "Guesses for the lab: the thirteenth abomination is the highest guid; Ramstein walks to where the summon put him (the melee hold walks One in); the card kills the abominations by hops "
           "(`.go creature`), which they leave while they walk (WALKERS: hopped twice); the abominations have no module AI class (the instance script drives them, `inst:250`), so W2 at the first abomination only records the `.npc aiinfo` reply (any reply with `AI`); the mode is read at Ramstein's pull from the chat log.")
    add("st-ramstein", "Ramstein", "Stratholme: the abominations and Ramstein the Gorger -- the port, the thirteenth, Trample, Knockout, the slaughter, the guards (RA1, RA3-RA11)",
        finish(setup, [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]), 960, "both", hd, trash_why="the square has no spawn but the 13 abominations (the clear list is empty; they are the card's own kills: twelve by GM-off sweeps, the thirteenth by One; no gate clear since)")


# RA2, the walk-down timer (`inst:496-501`, `:568`, `:741-750`, `:930-935`): every SPECIAL (an abomination's, a Black Guard Sentry's or a
# Mindless Undead's aggro) sets one timer to 20000 ms, FAIL (the evade) zeroes it, and at its end a random abomination of the list walks to
# WALK_DOWN; a pick that is in combat (or dead) does not walk, and the next pick comes 45 s (Bile) or 35-40 s (Venom) on. The rows: event
# 1610041 on Ysida's trigger 54416, set to 20000 ms by step 11 of each aggro (1041604, 1041704, 1039404, 1103002). The card pulls one
# abomination, a second one 10 s later, and reads the first walker 20 s after the second aggro, none before: the second aggro set the count
# afresh. Every walker and the walk-down point stay within 110 yd of One, inside the client's sight (the wire saw units 250 yd off on the
# hop, i2-20261115-120431).
# The square's middle was no place for it: from 54050's spot two more Venom Belchers stood in aggro reach of One (54022 at 13.5 yd, 54020 at
# 25 yd, each with wander 8), and the one of them that did not join the first pull wandered in later and set the count afresh
# (i2-20261115-104134 and i2-20261115-120431: `attack start by 10417 on player [0xf1300028b100d306 ...]` 10.5 s and 6 s after the second
# aggro, 54022). So One stands at WALK_SPOT, on the square's north side: the first pull is the Venom Belcher 54027 (12 yd), the only other
# abomination near it is the Venom Belcher 54041 (30 yd), which the Setup kills first (a gated GM `.die`, GM on: no aggro, no count; a dead
# pick walks none, like a fighter), and every other abomination's wander circle and its walk to WALK_DOWN keep WALK_CLEAR yd off the spot.
WALK_FIRST = 54027  # the first pull, a Venom Belcher 10417 (4083.99 -3379.84, wander 8), 11.9 yd from WALK_SPOT
WALK_KILL = 54041  # a Venom Belcher 10417 (4072.01 -3401.01, wander 8), 30.3 yd from WALK_SPOT: within aggro reach once it wanders, so killed first
WALK_SPOT = (4076.0, -3371.0, 116.3)  # One's spot for the read (the floor + 0.25 by gxyz)
WALK_CLEAR = 25.0  # yd: every other abomination's nearest approach (wander circle, walk-down line) to WALK_SPOT; their aggro reach is 20-22 yd
WALK_TO = "to %.1f %.1f " % (WALK_DOWN[0], WALK_DOWN[1])  # the walker's spline end, as the wire's `move` line prints it
WALK_SECOND = 10416  # the second pull is the nearest Bile Spewer (54018, 27-43 yd as it wanders), another entry than the first's


def _seg_d2(p, a, b):
    """The 2D distance from p to the segment a-b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(a[0] + t * dx - p[0], a[1] + t * dy - p[1])


def walk_spot_clear():
    """WALK_SPOT's proof from the spawns: the first pull is the nearest Venom Belcher and stays within the same-level read's 21 yd as it
    wanders; every abomination but the first pull and the killed one keeps WALK_CLEAR yd off the spot, at home and on its walk down."""
    v = [g for g in ABOMS if SPAWN[g][5] == 10417 and g != WALK_KILL]
    assert min(v, key=lambda g: SC.d2(WALK_SPOT, sp(g))) == WALK_FIRST, "WALK_FIRST is not the nearest Venom Belcher"
    assert SC.d2(WALK_SPOT, sp(WALK_FIRST)) + SPAWN[WALK_FIRST][3] < 21.0, "WALK_FIRST wanders out of the same-level read"
    for g in ABOMS:
        if g in (WALK_FIRST, WALK_KILL):
            continue
        near = min(SC.d2(WALK_SPOT, sp(g)), _seg_d2(WALK_SPOT, sp(g), WALK_DOWN)) - SPAWN[g][3]
        assert near >= WALK_CLEAR, "abomination %d comes within %.1f yd of WALK_SPOT" % (g, near)
    b = min((g for g in ABOMS if SPAWN[g][5] == WALK_SECOND), key=lambda g: SC.d2(WALK_SPOT, sp(g)))
    assert b == 54018, b


def card_ramstein_walk():
    e0 = SPAWN[WALK_FIRST][5]
    assert e0 == 10417 and WALK_TO == "to 4037.2 -3473.7 ", (e0, WALK_TO)
    acts, chk = st_head()
    a, c = enter("undead")
    acts += a
    chk += c
    walk_spot_clear()
    ka = [say(".go creature %d" % WALK_KILL, "FALLBACK, setup: beside the Venom Belcher %d (GM on), the one abomination that could wander into "
                                             "aggro reach of One's spot" % WALK_KILL), w(3), mark("wk")]
    ka += kill_named(NM(e0), e0, 0.5, die=True, once=True, tabs=1, face=False) + [w(1), mark("wke")]
    kc = [E("hp- %d 0/" % e0, after="wk", before="wke", mn=1, mx=1, per_unit=True, premise=True,
            quote="the Venom Belcher %d died by the gated GM `.die` (the name pick at its live spot; the nearest other Venom Belcher, %d, is 24 yd "
                  "from its home); otherwise it may wander into aggro reach of One during the read and the card cannot judge" % (WALK_KILL, WALK_FIRST))]
    subj = SC.at_subject(K, gxyz(WALK_SPOT[0], WALK_SPOT[1], WALK_SPOT[2], "the walk card's spot"),
                         "FALLBACK, setup: the one teleport to One's spot on the square's north side, 11.9 yd from the abomination %d" % WALK_FIRST, "u",
                         read_target=[pick_alive(NM(e0), every=0.5, mx=8)], d_max=21.0, what="the abomination %d" % WALK_FIRST)
    a, c = SC.setup([(ka, kc)], subj)
    acts += a
    chk += c
    pa, pc = proof_unit(NM(e0), e0, ["AI"])
    acts += pa
    chk += pc
    setup = setup_step("Setup: a new instance, the Back Entrance (2214), the Venom Belcher %d killed (a GM `.die`), one hop to One's spot "
                       "11.9 yd from the abomination %d, W2 there" % (WALK_KILL, WALK_FIRST), acts, chk)
    n2 = NM(WALK_SECOND)
    second = [pick_alive(n2, every=0.5, mx=8), w(0.5), mark("h2"),
              say(GM_HIT % 1, "FALLBACK: the second aggro is a GM hit (spell form, 1 point) on the nearest Bile Spewer, 27-43 yd off: it comes to One"),
              wait_for("wire", att(WALK_SECOND), 6, after="h2")]
    walk_q = ("`inst:496-501` SPECIAL sets m_uiSlaugtherAboMob_Timer = 20000 at each aggro, `:930-935` fires at <= diff, `:741-750` MovePoint "
              "4037.194 -3473.742; rows 1041604 / 1041704 step 11 SET_EVENT_TIMER 115 -> 1610041 20000 ms, its step -> 3291006 -> 3291007 step 4")
    checks = [E(att(WALK_SECOND), after="h2", within=6, mn=1, premise=True,
                quote="the second abomination (a Bile Spewer) aggroed One after the GM hit, a new aggro 10 s after the first; otherwise (it was in the fight "
                      "already) the count was not set afresh and RA2 cannot be judged"),
              F(att(10417), any_=[att(10416)], after="h2", anchor=att(WALK_SECOND), plus=1, within=110, premise=True,
                quote="no further abomination aggroes One from 1 s after the second aggro to the end of the read (111 s): a later aggro sets "
                      "the count afresh too (`inst:501`; rows 1041604 / 1041704 step 11), so every window below would hang on it; otherwise RA2 "
                      "cannot be judged (i2-20261115-104134: a third Venom Belcher came 10.5 s after the second aggro and the walk fell at 69.5 s)"),
              F(WALK_TO, after="p", before="h2",
                quote="RA2: no abomination walks down between the first aggro and the second (less than 20 s, %s)" % walk_q),
              F(WALK_TO, after="h2", anchor=att(WALK_SECOND), plus=0, within=19,
                quote="RA2: none in the 19 s after the second aggro either: the first aggro's 20 s (about 10 s after the second) were set afresh by the "
                      "second (`inst:501`, the rows' 115 at every aggro, not only once a walk has stopped)"),
              F(WALK_TO, after="h2", anchor=att(WALK_SECOND), plus=25, within=29.5,
                quote="RA2: none 25-54.5 s after the second aggro: the tick at 20 s sets the next one 35-40 s (a Venom Belcher's pick) or 45 s (a Bile "
                      "Spewer's) on (`inst:748`; rows 3291007 step 5 for a Bile Spewer, step 6 for a Venom Belcher), whether its pick walked or fought One"),
              F(WALK_TO, after="h2", anchor=att(WALK_SECOND), plus=67, within=22.5,
                quote="RA2: none 67-89.5 s after the second aggro: the second tick (55-65 s) sets the third 35-45 s on, at 90-110 s (`inst:748`; "
                      "rows 3291007 step 5 for a Bile Spewer, step 6 for a Venom Belcher)"),
              E(WALK_TO, after="h2", anchor=att(WALK_SECOND), plus=19.5, within=91.5, mn=1,
                quote="RA2: one abomination walks down to 4037.2 -3473.7 20 s after the second aggro, or, when that tick picked one of those "
                      "that fight One (3 or 4 in 13: it walks none, `inst:742` IsInCombat; rows condition 999), at the next tick 55-65 s after it, "
                      "or at the third 90-110 s after it (%s). Each pick leaves the list (`inst:749`; rows object data 0 set on the pick), so two fighter "
                      "picks in a row are 1 in 13 with four fighters (i3-20261115-082407: three Venom Belchers came with the first pull, no walk in 67 s); "
                      "three in a row (1 in 70 with four, 1 in 290 with three) leave none: a red here is read against the walks' times first" % walk_q)]
    s1 = pull_at("", NM(e0), e0, 134, checks,
                 "One pulls an abomination from where he stands, a second one 10 s later: 20 s after the second aggro an abomination walks down (or "
                 "at the next tick 35-45 s on, or the one after it, when a tick picked a fighter), none before (RA2)", step="Walk", mids=[(10, second)],
                 ranged=3)
    s1.actions += gm_evade("e", 3)
    hd = H("Measures W2, W3, X1, RA2 (the walk-down timer; st-ramstein measures RA1, RA3-RA11).", "Expected reds: none.",
           "Guesses for the lab: the Setup kills the Venom Belcher 54041 (a GM `.die`); the first pull is the Venom Belcher 54027 alone (One's spot "
           "keeps every other abomination 25 yd or more off, so none joins it nor comes later), the second the nearest Bile Spewer 54018 (a GM hit, "
           "27-43 yd); two fight One and one is dead, so 3 of 13 picks walk none, and the walker is one of the others, read by its spline end on "
           "the wire; the card ends with GM on, the fighters evade (FAIL zeroes the timer, the rows disarm it).")
    add("st-ramstein-walk", "Ramstein", "Stratholme: the abominations' walk-down -- 20 s after an aggro, set afresh by every aggro (RA2)",
        finish(setup, [s1]), 260, "both", hd,
        trash_why="the square has no spawn but the 13 abominations, and they are the subject: two fight One, one of the others walks; the one "
                  "that could wander into reach of the read's spot (54041) is killed by a gated `.die`, nothing else is cleared",
        setup_reason="a new instance through the Back Entrance, the one abomination that could wander into reach of the read's spot killed, and one hop to that spot; "
                     "the subject's read is one 111 s window after two aggros (the first tick, or the next two after a fighter's pick)")


# r220 review: the floor + 0.25 (vmapfloor 142.3682, Stratholme_B.wmo); it is a hop target (the Away's FALLBACK), so the rule holds
GAUNTLET_IN = (3735.0, -3596.0, 142.62)  # 8 yd east of the gate 49592, inside it (a22b's eyes spot): the clock's wait, far from 16100
# The Black Guards' corridor (their spawn and walk, `inst:1016-1019`): its foot by the square and its top past ziggurat 4 (11808 at y -3388.84),
# below ziggurat 5 (35848 at y -3364.54); both doors open at the guards' spawn (`inst:1024-1025`) and at the Baron's evade (BV2). The points
# are the floor + 0.25 (vmapfloor 116.3531, 119.7511, Stratholme_B.wmo).
BG_FOOT, BG_TOP = (4033.34, -3419.75, 116.61), (4032.84, -3380.57, 120.01)


ULT_NOTE = ("FALLBACK, a GM read: One's own auras. The Ultimatum is a dummy aura the wire does not show on One (a22b: 0 `aura+ player` in "
            "i2-20261025-094313), so `.list auras` on One reads it (a22b's ult read)")


def self_auras(mk):
    """One's own auras by `.list auras` (self-pick first): marks `mk` .. `mk`e. Returns (actions, [premise])."""
    acts = [SELF_PICK, w(0.5), mark(mk), say(".list auras", ULT_NOTE), w(2), mark(mk + "e")]
    chk = [E("Target unit has ", "chat", after=mk, before=mk + "e", mn=1, premise=True,
             quote="the `.list auras` read on One answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged")]
    return acts, chk


def ult_has(mk, spell, quote):
    return E("id: %d " % spell, "chat", after=mk, before=mk + "e", mn=1, quote=quote)


def ult_not(mk, spell, quote):
    return F("id: %d " % spell, "chat", after=mk, before=mk + "e", quote=quote)


def run_start(mk="g"):
    """The click on the gate (GM off, on again after the reads; the key, One at the near side, cleared by the Setup's `gate`) and the run's start: the mark `mk`, the click, the wait for the
    Baron's yell (the run starts when the 5 s Opening ends and the gate is used, not at the click), the card's clock trtG at the yell,
    the gate's state read, One's auras. Returns (actions, checks)."""
    ua, uc = self_auras("u1")
    acts = player() + [mark(mk), click_object(49592, GATE_WHY), wait_for("chat", "Intruders! More pawns", 15, after=mk),
                       stamp("trtG"), w(1)] + door_read(49592, mk + "r") + ua + [mark(mk + "x")] + gm_on()
    chk = [E("Intruders! More pawns", "chat", after=mk, before=mk + "x", mn=1, mx=1,
             quote="BR1: the Baron's yell when the gate is used (`str:22-34`, `inst:450-486` / 3291002, `rows:929-934`)"),
           door_check(mk + "r", 0, "BR1: the gauntlet gate 49592 is open after the key's click (`GO State` 0)"),
           ult_has("u1", 27861, "BR1: the Ultimatum 27861 is on One (`inst:905-916` the map's players / 3291002 START_ON_ZONE)")] + uc
    return acts, chk


def medallion_turn_in():
    """5122 turned in at Aurius by One's gossip (a22b's trtturn): gossip -> progress -> reward, once a second, until 5122 leaves the log."""
    q = ("if QuestFrameRewardPanel:IsVisible() then if GetNumQuestChoices() > 0 then GetQuestReward(1) else GetQuestReward() end "
         "elseif QuestFrameProgressPanel:IsVisible() then CompleteQuest() elseif QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) "
         "elseif GossipFrame:IsVisible() then SelectGossipActiveQuest(1) end "
         "for i = 1, GetNumQuestLogEntries() do if GetQuestLogTitle(i) == 'The Medallion of Faith' then return false end end return true")
    return [click(AURIUS_G, "a player clicks Aurius (npc_flags 3: his gossip lists 5122)"), w(2),
            until(q, every=1, mx=12, c="the gossip, the progress and the reward panels walked as a player, until 5122 has left the log"),
            mark("q1"), lua("for i = 1, GetNumQuestLogEntries() do if GetQuestLogTitle(i) == 'The Medallion of Faith' then return 'q5122=in' end end "
                            "return 'q5122=out'"), mark("q1e")]


def card_baron_run():
    q = [SELF_PICK, w(0.5), say(".quest add 5122", "FALLBACK, setup: the medallion quest 5122 (Q1)"), w(1), say(".quest complete 5122", "FALLBACK, setup: completed"), w(1),
         say(".quest add 8945", "FALLBACK, setup: 8945 (BR7)"), w(1), say(".quest add 20001", "FALLBACK, setup: 20001 (BR8)"), w(1), say(".quest complete 20001", "FALLBACK, setup"), w(1),
         say(".quest add 20002", "FALLBACK, setup: 20002 incomplete (BR8)"), w(1)] + gate_key()
    # the run needs no Barthilas (his death is no instance data the gate or the Baron reads); the gate's near side is cleared
    # by the server's clear, then one hop to Aurius (the gossip, no step back: r219 `out of range`)
    cl = cover_clears("gate", "the gauntlet gate's near side and Aurius' alcove (CLEAR gate; the gate's cadavers broke the key's Opening, a22b)")
    setup = subject_setup("Setup: a new instance, the Back Entrance (2214), the server's clear of the gate's near side (the gate not yet used), one hop to "
                          "Aurius on his level (W2 at him), the quests and the Key to the City given", "undead", AURIUS_G, cl, after=q, back=False)
    # r219 (i2 `out of range` on the Aurius click): the Setup's 4 yd step back left him past the click's reach; a gossip needs no back-off
    au = NM(10917)
    s1 = Step("Medallion", "GM off, One turns quest 5122 in at Aurius by the gossip (AU1)",
              player() + medallion_turn_in() + [pick(au, every=0.5, mx=8), mark("au"), say(".npc info", "FALLBACK, a GM read: his npc flags"), w(2), mark("aue")],
              [E("q5122=out", "lua", after="q1", before="q1e", mn=1, premise=True, quote="5122 left One's quest log (turned in); otherwise AU1 cannot be judged"),
               E("npcFlags: ", "chat", after="au", before="aue", mn=1, premise=True, quote="the `.npc info` reply came"),
               E("npcFlags: 1.", "chat", after="au", before="aue", mn=1,
                 quote="AU1: Aurius is no longer a questgiver: flags 3 -> 1, the gossip kept (`aur:75-81` RemoveFlag QUESTGIVER / `quest_end_scripts` 5122 "
                       "MODIFY_FLAGS 0x2, `rows:1291-1297`; a22b's read)")])
    ga, gc = run_start("g")
    s2 = Step("Gate", "GM on (the key's Opening, a22b), One at the gate's near side clicks it: the run starts, the Baron's yell, 27861 on One (BR1, BR10's first half recorded)",
              gate_hop() +
              [lua("ClearTarget() TargetByName('Baron Rivendare', true) return 'baron0=' .. (UnitExists('target') and 'yes' or 'none')"), mark("b0")] + ga,
              gc + [E("baron0=none", "lua", after="s2", before="b0", mn=0,
                      quote="BR10: the Baron is not selectable before Ramstein is dead (`inst:233-237` / 1044040, cond 329113); recorded only: from the gate "
                            "the Baron is 405 yd off, out of TargetByName's reach either way")])
    s3 = Step("Again", "A second click on the gate at g+10: nothing starts again (BR2)",
              player() + [hold_until("trtG", 10), mark("g2"),
                          use_object(49592, "FALLBACK (r219 w1: a second right-click stopped the run, `no service on gameobject 49592`): the gate's use again "
                                            "(BR2): the run must not start twice"), w(7)]
              + gps_self("g2p") + [  # r226 (w1): no chat line at all came in g2..g2x, so the silence could not be read; One's `.gps` reply is one
              mark("g2x")] + door_read(49592, "g2r") + gm_on(),
              [F("Intruders! More pawns", "chat", after="g2", before="g2x", quote="BR2: no second yell (`str:29-30`, cond 10329001)"),
               E("GO State: ", "chat", after="g2r", within=3, mn=0, quote="BR2: the gate's state after the second click is recorded (a door use toggles it)")])
    ca, cc = chain_sweeps()
    s4 = Step("Chain", "The chain through RA9 by sweeps: the acolytes (the crystals fall), the abominations, Ramstein by a gated `.die`, "
                       "the Mindless Undead, the Black Guards", gm_on() + ca, cc)
    s5 = Step("BaronSel", "The Baron is selectable after RA9 (BR10)",
              [lua("ClearTarget() TargetByName('Baron Rivendare', true) return 'baron1=' .. (UnitExists('target') and 'yes' or 'none')"), mark("bs")],
              [E("baron1=yes", "lua", after="s5", before="bs", mn=1, quote="BR10: and selectable after Ramstein (`inst:233-237` / 1044040)")])
    bn = NM(10440)
    a1, c1 = dr(11808, "bv1", 1, "BV1", "ziggurat 4 (11808) is shut 3 s after the Baron's aggro (`inst:586-620` / 1044001, `rows:1443-1513`)")
    a2, c2 = dr(35848, "bv2", 1, "BV1", "ziggurat 5 (35848)")
    a3, c3 = dr(6911, "bv3", 1, "BV1", "and the gauntlet port 6911")
    n_au = nc("au7", [10917], 0, 0, "AU7: Aurius 10917 is out of view once the Baron fought (`aur:91-101` / 1091742, cond 329140)")
    ys = E("entry 16031,", "chat", after="au7", before="au7e", mn=1, mx=1,
           quote="BR1 / BR2: one Ysida 16031 in her cage, 11 yd from the Baron (summoned once at the run's start, `inst:459-467` / 3291002 `rows:930`; "
                 "read here: the gate is 416 yd off)")
    s6 = pull_at("", bn, 10440, 14, c1 + c2 + c3 + n_au + [ys,
                                                          # r237: mark `a` comes 0.53 s after the aggro and a plain mark gets no MARK_LEAD, so a window from `a` missed the lines
                                                          # that came in the aggro's own ms; the windows hang on the Baron's attack line (anchor), from `p`
                                                          T(att(10440), "seen 10931 hp", 0, 6, "AU2: Aurius 10931 appears at the Baron's aggro, in 0..6 s of his attack line (`inst:586-600` / 1044001, cond 329126; r237: anchored on the "
                                                            "attack line, not on `a`, which is 0.53 s late)", since="p", mn=1),
                                                          T(att(10440), "attack start by 10931 on ", 0, 6, "AU2: and attacks the Baron, in 0..6 s of the Baron's attack line (3291012, flag 512; anchored, r237)", since="p", mn=1),
                                                          T(att(10440), "go~ 175405 state 0 -> 1", 0, 3,
                                                            "BV1: ziggurat 4 (11808, object 175405) shuts at the aggro: the wire's `go~ 175405 state 0 -> 1` in 0..3 s of the Baron's attack line "
                                                            "(`inst:586-620` / 1044001, `rows:1443-1513`; r237: both modes shut it in the aggro's own ms, the GM read at a+4 came after an evade)", since="p", mn=1),
                                                          T(att(10440), "go~ 175796 state 0 -> 1", 0, 3,
                                                            "BV1: ziggurat 5 (35848, object 175796) shuts at the aggro: `go~ 175796 state 0 -> 1` in 0..3 s of the Baron's attack line (r237)", since="p", mn=1),
                                                          E("hp- 10931 1/", "wire", after="a", before="pe", mn=0, quote="AU3: a killing blow on Aurius stops at 1 hp (`aur:41-73` / 1093141; recorded)")],
                 "One hop to the Baron on his level; the Baron is pulled as a player: the doors shut, Aurius comes and fights, Ysida in "
                 "her cage (BV1, AU2, AU3, AU7, BR1's Ysida)", step="Pull", heal_at=(5, 10),
                 mids=[(4, a1 + a2 + a3), (6, near("au7", 60))])
    # r220 review: the same melee-hold walk from the square as the (retired) st-baron-clock's, blocked 55-62 yd out there in both modes; here a
    # pull from outside would shut ziggurat 4 / 5 (BV1) between One and the Baron. One walks the guards' corridor first, as st-baron-clock did.
    # r237 (i2 / w1 st-baron-run, BV1 x5, AU2 x4): the walk-in stopped at 4032.8 -3375.4, 42.4 yd from the Baron, in front of a lip of Stratholme_B.wmo
    # (vmapfloor: 121.5-124.1 at y -3374.5..-3372.5, the room floor 115.06 from y -3372); the pull fell back to a `.damage` from 42 yd and the Baron
    # evaded 4.2 s later, before the doors were read. One walks on into the room (walk_to 4032.84 -3355), and a said FALLBACK hop at the floor + 0.25
    # (vmapfloor: one floor, 115.0582, in the column within 2 yd; 115.31) puts him there if the walk is blocked at the lip. Ziggurat 5 (35848, y -3364.54)
    # is open then (the guards' spawn opened it, `inst:1024-1025`), so the hop passes no shut door; the Baron stands 22 yd off.
    # the corridor walk is not the subject (BV1 is the doors at the aggro): one hop to the Baron (ziggurat 5 is open after the
    # guards' summon, `inst:1024-1025`; a hop passes the Stratholme_B lip), the same-level premise, the step back, then the pull
    ha, hk = SC.at_subject(K, ".go creature %d" % BARON_G, FALL_HOP % "the one teleport to the Baron, on his level (the chain is done)", "ub",
                           spot=sp(BARON_G), what=bn)
    s6.actions = ha + back_off(bn) + s6.actions
    s6.checks = hk + s6.checks
    # round 2 (2026-11-08), AU3 (a22b5's step): a killing blow on Aurius while the Baron is above 25 % leaves him at 1 hp, lying (FakeDeath:
    # UNIT_DYNFLAG_DEAD 32, stand state dead, `aur:41-73` DamageTaken + FakeDeath / 1093141 -> 3291046 dynamic flags 32, `rows:426`, `rows:625`,
    # `rows:1198-1205`), and he does not come back at the Baron (`aur:UpdateAI` attacks only while not lying / 1093143 needs him standing,
    # `rows:454`, `rows:697`)
    au31 = NM(10931)
    sA = Step("Aurius", "A GM killing blow on Aurius while the Baron is above 25 %: he lies at 1 hp and does not fight on (AU3)",
              [lua("ClearTarget() TargetByName('Baron Rivendare', true) return 'sel=' .. tostring(UnitName('target'))"), w(1), mark("fb"),
               lua("return 'baron_above=' .. ((UnitHealth('target') * 100 / UnitHealthMax('target') > 25) and 1 or 0)"), w(1),
               pick(au31, every=0.5, mx=8), w(1), mark("fa0"), say(".npc info", "FALLBACK, a GM read: Aurius standing"), w(1),
               say(".damage 99999", "FALLBACK, a GM killing blow on Aurius (AU3)"), mark("fa"), w(1),
               mark("fa1"), say(".npc info", "FALLBACK, a GM read"), w(1), mark("fa2"), say(".npc info", "FALLBACK, a GM read"), w(1),
               mark("fa3"), say(".npc info", "FALLBACK, a GM read"), w(1), w(2), mark("fax")],
              [E("baron_above=1", "lua", after="fb", within=3, mn=1, premise=True,
                 quote="the Baron is above 25 % at the blow (else Aurius lies for the Baron's health, AU4); otherwise AU3 cannot be judged"),
               E("Dynamic Flags: 0.", "chat", after="fa0", within=2, mn=1, premise=True,
                 quote="Aurius stands and fights before the blow (Dynamic Flags 0); otherwise AU3 cannot be judged"),
               # r294 (w2-20261108-200817 C++, chat 20:17:03.244-05.263 `Dynamic Flags: 36.`): the C++ FakeDeath sets the DEAD bit 32 on top of
               # the tap 4 that One's GM blow left (SharedDefines.h:1326-1332), the rows' 3291046 sets the field to 32: both lie. And the blow's
               # own tick has `attack start by 10931 on player` / `on 10440` (w2 20:17:02.263, the core's answer to the damage) with no melee
               # until the Baron's death: the clause is his swing, not the attack state
               E("Dynamic Flags: 32.", "chat", any_=["Dynamic Flags: 36."], after="fa1", within=2, mn=1,
                 quote="AU3: at the killing blow Aurius lies (Dynamic Flags 32, DEAD; 36 with the tap 4 of One's blow: `aur:41-73` FakeDeath / 1093141 -> 3291046, `rows:426`, `rows:1202`)"),
               E("Dynamic Flags: 32.", "chat", any_=["Dynamic Flags: 36."], after="fa2", within=2, mn=1, quote="AU3: still lying 1 s later"),
               E("Dynamic Flags: 32.", "chat", any_=["Dynamic Flags: 36."], after="fa3", within=2, mn=1, quote="AU3: and 2 s later (rule 1093143 must not stand him up, `rows:454`, `rows:697`)"),
               F("melee by 10931", after="fa", before="fax",
                 quote="AU3: and he does not swing at the Baron again (`aur:UpdateAI` attacks only while not lying / 1093143 needs him standing)"),
               F("Aurius dies", "combat", after="fa", before="fax", quote="AU3: the blow does not kill him (`aur:64-73` DamageTaken clamps it at 1 hp)")])
    s7 = push_step(bn, 10440, 15, 1, [], "A GM push takes the Baron to 15 %: Aurius feigns death (AU4)", "Push", wait=3)
    s7.actions += [pick("Aurius", every=0.5, mx=8), mark("au4"), say(".npc info", "FALLBACK, a GM read: Aurius' stand state"), w(2), mark("au4e")]
    s7.checks += [E("Stand", "chat", after="au4", before="au4e", mn=0, quote="AU4: Aurius feigns death at the Baron's 19 % (`aur:106-113` / 1093142; the stand-state line is recorded, not asserted)")]
    s8 = out_at("", bn, 10440, "The Baron dies to a gated GM kill: the auras off, the cage open, Ysida, the chest (BR7, BR8, AU5)", hold=0.1)
    da, dc = self_auras("u7")
    s8.actions += [stamp("trtD"), hold_until("trtD", 3)] + door_read(82643, "cg") + da + [pick(NM(10931), every=0.5, mx=6), mark("au5"), say(".npc info", "FALLBACK, a GM read: Aurius' flags"), w(2), mark("au5e"),
                                                                                         say(".gobject near 30", "FALLBACK, a GM read: the objects within 30 yd"), w(2), mark("gn"), hold_until("trtD", 11), mark("dy")]
    # round 2 (2026-11-08), BV2: the Baron's death opens ziggurat 4 and 5 and the gauntlet port again (`inst:634-639` UpdateGoState ACTIVE /
    # 1044003 steps 10-12, `rows:1488`, `rows:1494`, `rows:1500`); a22b's door reads, here after the chest read
    s8.actions += door_read(11808, "z4") + door_read(35848, "z5") + door_read(6911, "z6")
    s8.checks += [door_check("z4", 0, "BV2: ziggurat 4 (11808) is open after the Baron's death (`inst:634-637` / 1044003 step 10, `rows:1488`)"),
                  door_check("z5", 0, "BV2: ziggurat 5 (35848) is open again (`inst:638` / 1044003 step 11, `rows:1494`)"),
                  door_check("z6", 0, "BV2: and the gauntlet port 6911 (`inst:639` / 1044003 step 12, `rows:1500`)")]
    s8.checks += [door_check("cg", 0, "BR7: the cage 82643 is open at d+3 (`inst:450-486` / 1044003 -> 3291015, `rows:919-924`)"),
                  F("id: 2786", "chat", after="u7", before="u7e", quote="BR7: the run's auras 27861-27865 are gone from One at d+3 (`.list auras`)")] + dc + [
                  E("You did it", "chat", after="d", before="dy", mn=1, quote="BR7: Ysida's reward line (`inst:Update` / 3291015, 329230)"),
                  E("5000050", "chat", after="au5e", before="gn", mn=1, mx=1, quote="BR8: the chest 5000050 once (`inst:360-398` / 3291016, cond 329149, D15)"),
                  E("npcFlags: ", "chat", after="au5", before="au5e", mn=1, quote="AU5: his npc flags are read (the questgiver flag 2 again, `aur:128-136` / 3291014; the value is in the chat log)")]
    hd = H("Measures W2 (at Aurius at the gauntlet, the Setup's unit), W3, X1, BR1, BR2, BR7, BR8, BR10 (its 'before' half recorded), AU1-AU5 (AU4 recorded), AU7, BV1, BV2 (the death half).",
           "Expected reds: none expected (D15, D16 are the SHEET's differences for BR8 / AU2, AU3). 16100 is an active object on rows worlds only, after sh-rows (1610040 under 43001, trt 00add1e7).",
           "The gate: the Key to the City 12382 (`.additem`, player setup), the gate's near side cleared in the Setup (`gate`), the click GM off from "
           "3.5 yd (a22b: with GM off and the trash standing, its hits broke the key's 5 s Opening). Ysida is read by `.npc near 60` in the Baron's fight (she is 416 yd from the gate). The run's auras "
           "are read by `.list auras` on One (a dummy aura: the wire shows none on One). Guesses for the lab: the quests 20001 / 20002 exist on both worlds "
           "(BR8; deprecated ids, a `.quest add` that fails is in the chat log); the Baron is reached by one hop after the chain (; r220's corridor walk is gone), then the melee hold's walk-in; "
           "the gate's state after the second click is recorded (a use toggles a door).")
    add("st-baron-run", "Baron-Rivendare", "Stratholme: the Baron's run -- the medallion, the gate, the doors, Aurius, the death, the cage and the chest (BR1, BR2, BR7, BR8, BR10, AU1-AU5, AU7, BV1, BV2)",
        finish(setup, [s1, s2, s3, s4, s5, s6, sA, s7, s8]), 1110, "both", hd, trash_why=trash_why("gate", len(cl)))


# DECISIONS A39 / A53 (2026-11-08): the Baron run's clock at a tenth (45 min -> 4.5 min). It was st-baron-clock's development
# twin; since (no full-length runs) it is the only clock card: st-baron-clock is retired (RETIRED), its full-length r273 green stands.
# The C++ side is the core's lab timer scale (a TW_LAB_TESTS build: the Setup sets `.debug timescale set 10`, the Rest step clears it); the
# rows side is the lab overlay sh-rows/lab/st-baron-clock.sql (trt, with its restore), applied on a rows world over the final
# sql/d6/stratholme_as_rows.sql. Both scale every clock constant by 10 (sh-rows/lab/README.md in trt has the table); the 3 s between the
# 5-minute yell and Ysida's line is kept on both sides (the rows' delay is whole seconds).


def ts_w2(w2, ts_acts, ts_chk):
    """The Setup's W2 proof with the lab timer scale set first: the scale is on before the `.npc aiinfo` that proves the lab build."""
    return (ts_acts + w2[0], ts_chk + w2[1])


def card_baron_clock_scaled():
    # lab = true (A45 / A53) is judged on the chat after the mark `ai` (W2's `.npc aiinfo` at Aurius, inside the Setup): Stratholme has no
    # knob boss, so the lab line is the core's "Lab timer scale: 10.00", which `.npc aiinfo` prints while `.debug timescale set 10` holds
    # (judge LAB_LINES "timer scale"). The Setup sets the scale before the pick (the run's clock reads it once, at the gate); the Rest step
    # clears it. The scale is world-wide state: the card runs ALONE on its world.
    ts_acts = [mark("ts"), say(".debug timescale set 10", "FALLBACK, setup: the lab timer scale for the run's clock, read at the gate"),
               wait_for("chat", "Lab timer scale: 10.00", 10, after="ts"), w(0.5), mark("tse")]
    ts_chk = [E("Lab timer scale: 10.00", "chat", after="ts", before="tse", mn=1, premise=True,
                quote="the lab timer scale is 10 (`.debug timescale set 10`); otherwise the card cannot judge")]
    lab_chk = [E("Lab timer scale: 10.00", "chat", after="ai", before="aie", mn=1, premise=True,
                 quote="the lab build (`lab = true`): `.npc aiinfo` prints the active scale")]
    cl = cover_clears("gate", "the gauntlet gate's near side and Aurius' alcove (CLEAR gate; the gate's cadavers broke the key's Opening, a22b)")
    # REVIEW-st-baron-clock-scaled note 3: the Setup's one hop is the gate's near side (GATE_NEAR, the same-level premise against it); W2 is read
    # from there at Aurius (61 yd, in sight: TargetByName('Aurius', true)), so the Gate step has no teleport of its own.
    ua = unit_at(AURIUS_G)
    setup = spot_setup("Setup: a new instance, the Back Entrance (2214), the server's clear of the gate's near side (the gate not yet used), one hop to "
                       "the gate's near side on its level (W2 read there at Aurius), the Key to the City given, the lab timer scale set to 10, GM on", "undead", cl,
                       GATE_NEAR, "One to the gate's near side, 3.5 yd from the gauntlet gate 49592 (the use reach is 5.56 yd: i1-20261025-085640 failed from 5.9 yd)",
                       GATE_NEAR, "the gauntlet gate's near side", d_max=6.0, w2=ts_w2(proof_unit(ua[2], ua[1], cls(CLASS[ua[1]])), ts_acts, ts_chk),
                       after=gate_key(), after_chk=lab_chk)
    ga, gc = run_start("g")
    s1 = Step("Gate", "GM on (the key's Opening, a22b), One at the gate's near side clicks it: the run starts, the yell, 27861 on One; the clock trtG is the yell (BR1)",
              gm_on() + ga, gc)
    Y3, Y4 = "foolishness is amusing", "great pleasure in taking this poor"
    yarm = lua("if not trtYF then trtYF = CreateFrame('Frame') trtYF:RegisterEvent('CHAT_MSG_MONSTER_YELL') trtYF:SetScript('OnEvent', function() "
               "local m = tostring(arg1) if not trtY3 and string.find(m, '%s', 1, true) then trtY3 = GetTime() end "
               "if not trtY4 and string.find(m, '%s', 1, true) then trtY4 = GetTime() end end) end trtY3 = nil trtY4 = nil return 'yells armed'" % (Y3, Y4),
               "the yells' clock: the 10- and 5-minute yells' arrival times are stamped as they come (trtY3, trtY4)")
    r3a, r3c = self_auras("r3a")
    r3b, r3d = self_auras("r3b")
    y3 = [until("return trtY3 ~= nil", every=0.5, mx=40, c="the Baron's 10-minute yell is heard (silent poll up to 20 s: a miss goes on, the clauses read it)"),
          lua("if trtY3 then return 'y3 heard ago=' .. math.floor((GetTime() - trtY3) * 10) / 10 end trtY3 = GetTime() return 'y3 MISSED'",
              "the card's clock trtY3: the 10-minute yell's arrival (now if it never came)")]
    # The precondition of skill section 4: the first scaled event at its scaled time. The [[scaled]] `live` line is the 10-minute yell after
    # the mark sc (g+200) inside this step, which ends about g+215 when the clock is scaled: an unscaled world yells at g+2100, long after,
    # and the run is nelze posoudit ("scaled Baron run clock -- test value 270 not shown live"), whatever else it shows.
    s2 = Step("Scaled", "Precondition, the scaled clock is live: One idles at the gate (GM on, no fight); the Baron's 10-minute yell comes at g+210 "
                        "(the test value 270 s; the final 2700 s yells at g+2100), 27863 with it (BR3)",
              [yarm, SELF_PICK, w(0.5), mark("rv"), say(".server info", "FALLBACK, a GM read: the build's revision, recorded (any lab build of "
                                                                         "fork/1181dev, on both worlds)"), w(2), mark("rve"),
               hold_until("trtG", 195, 5), hold_until("trtG", 200, 0.5), mark("sc")] + r3a +
              [hold_until("trtG", 207, 0.5), mark("t3a"), hold_until("trtG", 216, 0.5), mark("t3b")] + y3 + [hold_until("trtY3", 2, 0.5), mark("y3a")] + r3b,
              r3c + r3d + [
                  E(Y3, "chat", after="sc", before="y3a", mn=1, premise=True,
                    quote="Premise, the scaled value is live (skill scaled-constant-testing 4): the Baron's 10-minute yell comes between g+200 and "
                          "the step's end (g+210 scaled; the final clock yells at g+2100); otherwise the card cannot judge"),
                  # st-baron-clock's "comes once" clause, moved here when that card was retired (2026-11-08)
                  E(Y3, "chat", after="sc", before="y3a", mn=1, mx=1,
                    quote="BR3: the Baron's 10-minute yell comes once (`inst:859` / 3291023 +30, 329206; heard at the gate)"),
                  E("Core revision: ", "chat", after="rv", before="rve", mn=0,
                    quote="recorded: the build's revision (any lab build of fork/1181dev, on both worlds)"),
                  ult_not("r3a", 27863, "BR3: 27863 is not on One yet at g+200..203 (scaled; early on either clock)"),
                  E(Y3, "chat", after="t3a", before="t3b", mn=1, mx=1,
                    quote="BR3 (scaled): the 10-minute yell in g+207..g+216, 2100 / 10 = 210 (`inst:859` remaining <= 60 s of 270 s / "
                          "3291002 +90, 3291022 +90, 3291023 +30, 329206)"),
                  ult_has("r3b", 27863, "BR3: 27863 is on One 2 s after the 10-minute yell, read from the yell (`inst:859` / 3291023 +30, `rows:950`)")])
    r4a, r4c = self_auras("r4a")
    r4b, r4d = self_auras("r4b")
    y4 = [until("return trtY4 ~= nil", every=0.5, mx=40, c="the Baron's 5-minute yell is heard (silent poll up to 20 s: a miss goes on, the clauses read it)"),
          lua("if trtY4 then return 'y4 heard ago=' .. math.floor((GetTime() - trtY4) * 10) / 10 end trtY4 = GetTime() return 'y4 MISSED'",
              "the card's clock trtY4: the 5-minute yell's arrival (now if it never came)")]
    s3 = Step("Wait", "One idles at the gate (GM on, no fight): 27864 with the 5-minute yell (g+240 scaled), Ysida's line 3 s after it, read on the yell (BR4)",
              [hold_until("trtG", 225, 5), hold_until("trtG", 231, 0.5)] + r4a + [hold_until("trtG", 237, 0.5), mark("t4a"), hold_until("trtG", 244, 0.5), mark("t4b")] + y4 +
              [mark("y4a"), hold_until("trtY4", 2, 0.5)] + r4b + [hold_until("trtY4", 8, 0.5), mark("y4b")],
              r4c + r4d + [ult_not("r4a", 27864, "BR4: 27864 is not on One yet at g+231..234 (scaled; early on either clock)"),
                           ult_has("r4b", 27864, "BR4: 27864 is on One 2 s after the 5-minute yell, read from the yell (`inst:872` / 3291023 +60, `rows:952`)"),
                           E(Y4, "chat", after="t4a", before="y4b", mn=1, mx=1,
                             quote="BR4: the Baron's 5-minute yell comes once (a zone yell, 329207: heard at the gate)"),
                           E(Y4, "chat", after="t4a", before="t4b", mn=1, mx=1,
                             quote="BR4 (scaled): the 5-minute yell in g+237..g+244, 2400 / 10 = 240 (`inst:872` remaining <= 30 s / 3291023 +60)"),
                           E("Don't worry about me", "chat", anchor=Y4, anchor_log="chat", plus=1, within=6, mn=1, mx=1,
                             quote="BR4: Ysida's line 1-7 s after the Baron's 5-minute yell (3 s later on both sides, not scaled: `inst:885` 30 s - 3000 ms / "
                                   "3291023 +63, a zone yell, 329208), anchored on the yell not on g")])
    r5a, r5c = self_auras("r5a")
    r5b, r5d = self_auras("r5b")
    # The real-time card reaches the room by the chain, the pull and the evade (BV2, 460 s after g on w1-20261108-013512); the scaled clock
    # fails at g+270, so this card hops past the shut ziggurats to the room floor (a said FALLBACK: a GM placement for the reads, nothing in
    # the room is fought). The doors at the pull are st-baron-run's (BV1), and at the death (BV2's death half); the evade's half of BV2 is
    # judged by no card since st-baron-clock was retired (it needs the chain and a pull before the turn-in, the note's "## st-baron-clock").
    s4 = Step("Room", "GM on, One hops to the Baron's room floor (FALLBACK, past the shut ziggurats: the scaled clock ends before the chain could): "
                      "Ysida alive in her cage; 27865 at y4+24 (g+264 scaled, BR5)",
              [say(gxyz(4045.71, -3357.38, 115.31, "the Baron's room floor"), "FALLBACK, a hop to the Baron's room floor (Aurius's summon spot, `inst:595`) "
                   "past the shut ziggurats 4 / 5: the scaled clock (270 s) ends before the chain opens them (the real-time card's way in, about "
                   "460 s after g); One is GM on, the Baron is not selectable before his guards"), w(2)] +
              gps_self("rmg") + near("ys2", 30) +
              [hold_until("trtY4", 19, 0.5)] + r5a + [hold_until("trtY4", 25.5, 0.5)] + r5b,
              nc("ys2", [16031], 1, 1, "Ysida 16031 lives in her cage before the fail (the BR6 death's other half)") + r5c + r5d +
              [ult_not("r5a", 27865, "BR5: 27865 is not on One yet at y4+19..22 (g+259..262 scaled)"),
               ult_has("r5b", 27865, "BR5 (scaled): 27865 is on One at y4+26 (the 5-minute yell + 24 s + 2 s = g+266; 2640 / 10 = 264: `inst:892` "
                                     "remaining <= 6 s / 3291023 +84, `rows:954`)")])
    ac_ = ([hold_until("trtY4", 28, 0.5), mark("f0"), hold_until("trtY4", 36, 0.5), mark("f1"), hold_until("trtY4", 38, 0.5)] + door_read(82643, "fc") +
           [hold_until("trtY4", 42, 0.5)] + near("ys3", 30))
    s5 = Step("Fail", "4.5 minutes (scaled from 45) with the Baron alive: the fail yell, the cage opens, Ysida's line and her death (BR6)", ac_,
              [E("May this prisoner", "chat", after="f0", before="f1", mn=1, mx=1,
                 quote="BR6 (scaled): the fail yell in y4+28..36 (the 5-minute yell + 30 s = g+270, 2700 / 10; `inst:905` remaining 0 / 3291023 +90, "
                       "`rows:955-959`, cond 10035004)"),
               E("My death means nothing", "chat", after="f0", before="f1", mn=1, mx=1, quote="BR6: Ysida's last line (`inst:918` / 3291023 +90, 329210)"),
               door_check("fc", 0, "BR6: the cage 82643 is open at y4+38 (SH2 item 16: the cage opens on a fail too)"),
               E("hp- 16031 0/", after="f0", before="ys3e", mn=1, mx=1,
                 quote="BR6: Ysida dies by her death touch (`hp- 16031 0/`; her TIMED_OR_DEAD_DESPAWN keeps the corpse, so the death line is read, "
                       "not her absence: `inst:919`, 3291023 +90 type 15)")] +
              near_chk("ys3", [16031], 0, 1, "recorded: Ysida's corpse may still be listed by `.npc near 30` (TIMED_OR_DEAD_DESPAWN, r237)"))
    ra = [mark("rs"), say(".debug timescale clear", "FALLBACK, a GM command: the lab timer scale back to 1"),
          wait_for("chat", "Lab timer scale: 1.00", 10, after="rs"), w(0.5), mark("rse")]
    rc = [E("Lab timer scale: 1.00", "chat", after="rs", before="rse", mn=1,
            quote="the scale cleared: the world is back at the real clock")]
    s6 = Step("Rest", "Rest: the lab timer scale back at 1.00, so the next card on this world runs at the real clock", ra, rc)
    scaled = [{
        "what": "Baron run clock",
        "final": "2700",
        "test": "270",
        "where": ("cpp: mod-stratholme instance_stratholme.cpp :446 :842 :846 :859 :872 :885 :892 through LabScaled (.debug timescale set 10) "
                  "| db: generic_scripts 3291002 p4, 3291022 p0, 3291023 p0-p10 delay /10 (trt sh-rows/lab/st-baron-clock.sql)"),
        "live": {"mark": "sc", "expect": Y3},
        "#": ("Seconds of the run (g+2700 -> g+270, factor 10, both modes). The live line is the first scaled event at its scaled time (the "
              "10-minute yell in the step Scaled, mark sc at g+200). No `guard`: neither file holds 2700 / 270 as a token; the restore is "
              "proved by sh-rows/lab/st-baron-clock-restore.sql's SELECT (trt; the rows world: 3291002 p4 900, 3291022 p0 900, 3291023 300 / 300 / "
              "600 / 600 / 603 / 840 / 900 x5) and by the C++ world's Rest step (`Lab timer scale: 1.00`, or a restart), then "
              "`trt scaled-restore <run> --seen \"Baron run clock=2700\"` writes `restore: final value confirmed`."),
    }]
    hd = H("Measures W2, W3, X1, BR1, BR3-BR6, at a tenth of the real clock (DECISIONS A39 / A53, the owner 2026-11-08). D21 is recorded: the "
           "clock's lines with One far from trigger 16100 (BR3, BR4 at the gate). The pull and the doors are st-baron-run's (BV1; BV2 at the death); "
           "BV2 at the evade is judged by no card since st-baron-clock was retired (2026-11-08). "
           "Needs the lab timer scale: on a release build (no `.debug timescale`) the Setup's premise and the Scaled step's premise fail, and on "
           "a rows world without the overlay the Scaled step's premise (the 10-minute yell by g+215) fails, so the run is nelze posoudit, never a full check. The full-value proof is the retired "
           "st-baron-clock's full-length green r273 (it stands); this card's verdict carries the flag tested-scaled.",
           "Expected reds: none (SH2 item 25's drift is gone on fork/1181dev: the C++ clock counts real time; the rows clock is exact).",
           "scaled = what: Baron run clock, final: 2700 s, test: 270 s, where: cpp (mod-stratholme instance_stratholme.cpp "
           ":446 :842 :846 :859 :872 :885 :892 through LabScaled, `.debug timescale set 10`) | db (sh-rows/lab/st-baron-clock.sql in trt: generic_scripts 3291002 p4 900 -> 90, 3291022 p0 "
           "900 -> 90, 3291023 300 -> 30, 600 -> 60, 603 -> 63, 840 -> 84, 900 -> 90). Development card (`lab = true`, A53): the real 45 min "
           "card st-baron-clock is retired, its r273 green stands. The C++ run needs a lab build (TW_LAB_TESTS ON) of fork/1181dev with the lab timer scale; the rows run needs the overlay applied over "
           "the final rows and `.reload generic_scripts` (the core caches generic_scripts). Every window is the real card's divided by 10 with "
           "the slack kept in seconds: g+210, g+240, g+243, g+264, g+270. The restore after every run, also a red: the C++ world's Rest step "
           "clears the scale (after an aborted run the lab says `.debug timescale clear` or restarts the world), the rows world through sh-rows/lab/st-baron-clock-restore.sql, then `trt scaled-restore` (verdict `restore: final "
           "value confirmed`, the flag `tested-scaled`). Guesses for the lab: the room hop lands on the floor (the real card's point); Ysida's and "
           "the Baron's zone yells reach One at the gate.")[:2]
    add("st-baron-clock-scaled", "Baron-Rivendare",
        "Stratholme: the Baron's clock, tested-scaled 2700 -> 270 s (a tenth, lab) -- 3.5, 4, 4.4 and 4.5 minutes, the failed run (BR1, BR3-BR6)",
        finish(setup, [s1, s2, s3, s4, s5, s6]), 480, "both", hd, trash_why=trash_why("gate", len(cl)),
        runs=("any lab build (TW_LAB_TESTS ON) of fork/1181dev with core batch 11 (i1, i2, w2), ALONE on its world (state: the lab timer scale)",
              "a rows world with sh-rows/lab/st-baron-clock.sql (trt) applied and generic_scripts reloaded (i3, or w1)"),
        lab=True, scaled=scaled, exclusive_world=True, knobs=["timescale"])



# ================================================================ the 18 cards
card_willey()
card_timmy()
card_balnazzar()
card_attunement()
card_postmaster()
card_unforgiven()
card_traps()
card_citizens()
card_crates()
card_atiesh()
card_barthilas()
card_nerubenkan()
card_maleki()
card_anastari()
card_crystals()
card_ramstein()
card_ramstein_walk()
card_baron_run()
card_baron_clock_scaled()

# 2026-11-08: the six whose every mechanic an st-* card judged went first;
# round 2 (the owner via the reviewer, 2026-11-08: what the flat cards test does not matter, the st-* cards must test all the C++ module does and
# that the rows do the same) retires the other 19 (trt `Claude outputs/st-flat-retire-20261108.md`, "Round 2")
RETIRED = [("Balnazzar", "a22s"), ("Balnazzar", "a22sc"), ("Ramstein", "a22r"), ("Ramstein", "a22rc"), ("_events", "a22t"), ("_events", "a22tc"),
           ("Anastari", "a22a"), ("Anastari", "a22ac"), ("Baron-Rivendare", "a22b"), ("Baron-Rivendare", "a22bc"),
           ("Baron-Rivendare", "a22b5"), ("Baron-Rivendare", "a22bc5"), ("Maleki", "ac10"), ("Maleki", "ac10c"),
           ("_dungeon", "a22"), ("_dungeon", "a22p"), ("_dungeon", "a22w"), ("_dungeon", "a22pw"), ("_dungeon", "a22wc"),
           ("_dungeon", "a22pwc"), ("_dungeon", "a22f"), ("_dungeon", "a22fc"), ("_dungeon", "ar18"), ("_events", "a22i"),
           ("_events", "a22ic"),
           # the coordinator, 2026-11-08 (no full-length runs): the 46 min card goes, st-baron-clock-scaled judges its clock clauses
           # (the note's "## st-baron-clock"; the r273 full-length green stands)
           ("Baron-Rivendare", "st-baron-clock")]
assert len(RETIRED) == 26


def retire():
    for g, cid in RETIRED:
        p = os.path.join(HERE, g, cid)
        if os.path.isdir(p):
            DIRTY.append(p)
            if not CHECK_ONLY:
                shutil.rmtree(p)


def update_index(cards):
    """INDEX.md is generated by `trt cases list --index`; the Stratholme rows are kept in step here: the new ids come in id order."""
    path = os.path.join(ROOT, "INDEX.md")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    tail = raw.endswith(nl)
    lines = raw.split(nl)
    if tail:
        lines = lines[:-1]
    mine = {c.cid for c in cards}
    gone = {cid for _g, cid in RETIRED}

    def rid(line):
        return line.split("|")[1].strip() if line.startswith("| ") else None
    lines = [x for x in lines if rid(x) not in mine and rid(x) not in gone]
    for c in sorted(cards, key=lambda c: c.cid):
        row = "| %s | %s/%s/%s | %s | %s |" % (c.cid, DUNGEON, c.group, c.cid, DUNGEON, c.title)
        at_ = len(lines)
        for i, x in enumerate(lines):
            r = rid(x)
            if r and r not in ("id", "---") and not x.startswith("|---") and r > c.cid:
                at_ = i
                break
        lines.insert(at_, row)
    text = nl.join(lines) + (nl if tail else "")
    if text != raw:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)


GO_XYZ = re.compile(r"\.go xyz (\S+) (\S+) (\S+)(?: (\d+))?")


def main():
    for c in CARDS:
        # FD1: every literal teleport of a card is one fz() answered (its floor + 0.25), none written past it
        for m in GO_XYZ.finditer(render(c)):
            if (int(m.group(4) or 329), m.group(1), m.group(2), m.group(3)) not in FLOOR.used:
                _floor_fail("%s: `%s` is not a floor point (write it with gxyz())" % (c.cid, m.group(0)))
        write_card(c)
    retire()
    update_map(CARDS)
    update_index(CARDS)
    DIRTY.extend(FLOOR.finish())  # st_floor.tsv: exactly the rows this run asked
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:")
            for p in DIRTY:
                print("  " + p)
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
    else:
        print("wrote %d cards%s" % (len(CARDS), (", changed " + str(len(DIRTY))) if DIRTY else ""))


main()

