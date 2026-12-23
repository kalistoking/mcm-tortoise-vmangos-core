#!/usr/bin/env python
"""Scarlet Monastery test cards (SM1 box 2): the generator of test-cases/Scarlet-Monastery/*/<card>/card.toml.

Spec: test-cases/Scarlet-Monastery/SHEET.md (section 1 rows are cited in the quotes; section 5.1 is the card spec; 9.1 / 9.2 are this
build's notes). One card per boss or event, the same file on a C++ world (mod-scarlet-monastery loaded) and on a rows world (the module
not loaded, the three rows sets applied). `python test-cases/Scarlet-Monastery/sm_cards.py` writes; `--check` writes nothing and
exits 1 when a file differs.
"""
import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Scarlet-Monastery"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Scarlet-Monastery"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Scarlet-Monastery/sm_cards.py"
NEEDS_MAP = 189
NEEDS_MODULE = "mod-scarlet-monastery"

CHECK_ONLY = "--check" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "sm_floor.tsv"), "test-cases/Scarlet-Monastery/sm_cards.py", check=CHECK_ONLY)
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
                 trash="clear"):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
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


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Scarlet-Monastery/sm_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Scarlet-Monastery/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", "The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run "
                                 "is a rows defect (SHEET.md 8.2), a red C++ run is a module defect (the SM2 list). A premise that fails is "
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
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sm"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Scarlet-Monastery"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-scarlet-monastery/",')
    L.append("]")
    L.append('dungeon = "Scarlet-Monastery"')
    L.append("depends = [")
    for d in ["core:modules/mod-scarlet-monastery/", "rows:Scarlet-Monastery", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(["One"] + list(c.companion)))
    L.append("group = %s" % ("true" if c.companion else "false"))
    L.append("")
    L.append("[needs]")
    L.append("map = %d" % NEEDS_MAP)
    L.append("instanced = true")
    L.append("module = %s" % jstr(NEEDS_MODULE))
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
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


CRLF = chr(13) + chr(10)  # a CRLF working copy (another tree's checkout) stays CRLF; the index and a new file are LF (FD2)


def put(path, text):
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
    put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))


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


def use_object(guid, c=None):
    """The GM verb for a use of a gameobject (CMSG_GAMEOBJ_USE straight from the hand): `{ use = { object = N } }`."""
    return A({"use": {"object": guid}}, c)

def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    return out


CARDS = []


def add(cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, role="dps", trash="clear"):
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, trash_why, runs, companion, role, trash))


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


def kill_named(name, entry=None, hold=1, also=None, plain=False):
    """A GM kill of a living `name` only: the pick tries the name, then tabs at most 8 times, and gives up with no hit when none
    lives; the hit's `until` asks first and says only while the target is a living `name` (never the next mob by tab). `also`: a second
    name the gate accepts (the unit's other entry, see NAGA2). The pick counts in trtKC, its own: trtKN is the trash clear's table of
    names (`trash_kill`), and `trtKN + 1` on it was a Lua error on every tick, so a kill whose unit was not selected already never picked
    it (sm-cathedral round 6, SHEET 9.10: Whitemane lived through the Wipe and the Both)."""
    n = esc(name)
    live = "UnitName('target') == '%s' and not UnitIsDead('target')" % n
    if also:
        live = "(UnitName('target') == '%s' or UnitName('target') == '%s') and not UnitIsDead('target')" % (n, esc(also))
        name = "%s or %s" % (name, also)
    return [until("if %s then trtKC = nil return true end trtKC = (trtKC or 0) + 1 "
                  "if trtKC > 9 then trtKC = nil return true end "
                  "if trtKC == 1 then TargetByName('%s', true) else TargetNearestEnemy() end return false" % (live, n),
                  every=1, mx=11),
            w(0.5),
            until("return not (%s)" % live, every=1, mx=15, sayc=((".damage %d" % dmg_for(entry)) if plain else (GM_HIT % dmg_for(entry))), face=True,
                  c="FALLBACK: the kill is a GM hit (spell form), said only while the target is a living %s" % name),
            w(hold)]


gm_kill = kill_named


def boss_kill(name, entry, mk="d", me="de", hold=5, plain=False):
    """The gated kill of a boss (after its windows): the mark `d` is right before the first hit (the death line comes on the killing hit),
    the end mark `de` closes the windows `hold` s after the corpse."""
    return [mark(mk)] + kill_named(name, entry, hold, plain=plain) + [mark(me)]



def lab_proof(name, tag="", also=None):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (on i3 a world stall ran the chat command before the
    selection reached the server), then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20, also=also),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), clear_target(), w(0.5)]



# ================================================================ Scarlet Monastery: the world, the wings, the card's Lua
WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-scarlet-monastery loaded: i1, i2, w2) and on a rows world (the "
             "module not loaded, the three rows sets of the d6 line applied: i3, w1). The world picks the mode; the card neither cleans nor "
             "switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's own module unit says the module's class where the "
             "module runs and CreatureEventAI where the rows do). W3 (the same reply's AIName:) is recorded in the chat log and not "
             "asserted: it reads ` - ` on a restored world and EventAI where the as_rows file is applied beside the module. W1 (the "
             "startup line) is a log read for the lab, not a card clause.")

# The rows exist on d6 15c05c6ce (SHEET header): nothing is pending, no clause is red on a rows world for a missing package.
ROWS_PENDING = ("Rows package: none pending; the three rows sets (ar, cat, ab) exist on the d6 line 15c05c6ce and are written to the meant C++ "
                "(SHEET 1.16), so a clause is red on a rows world only for a rows defect.")

UNBIND = ".instance unbind all"
# the four wings of map 189 (sql/base areatrigger_teleport / areatrigger_template): the exit landing on Tirisfal (map 0), the entrance
# trigger (x, y, r), the landing inside the wing
WINGS = {
    "armory": dict(out=(2885.96, -835.80, 160.3), trig=(2877.98, -839.27), r=6, land=(1608.1, -318.92, 18.67), tid=612),
    "library": dict(out=(2869.32, -820.82, 160.3), trig=(2859.73, -824.91), r=8, land=(253.67, -206.62, 18.68), tid=614),
    "graveyard": dict(out=(2915.34, -801.58, 160.3), trig=(2924.38, -798.43), r=8, land=(1687.27, 1050.09, 18.68), tid=45),
    "cathedral": dict(out=(2915.13, -823.64, 160.3), trig=(2925.18, -820.55), r=8, land=(853.18, 1319.18, 18.67), tid=610),
}
FALL_HOP = "FALLBACK, setup: %s (the route passes no closed door); .go creature follows the live spot of a pathing unit"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.additem` / `.levelup` / `.die` take the server's selection)")
# ================================================================ the trash clear (SM1, SHEET 9.7)
# the owner’s look at sm-cathedral on i2: One fought Whitemane in the middle of the nave's trash, and the same trash was CA10's
# cause: a unit still fighting One kept Whitemane in combat, so her out-of-combat resurrection (397703, condition 999) never came
# (i2-20261102-215405 aborted at `wait_for start 9232 by 3977`). Every card now kills the trash of its wing near its fight in the
# Setup. The lists are the base spawns (sql/base creature, map 189) of the SHEET's trash entries (1.1) within 60 yd in 3D of the
# card's fight and walk spots (82 yd of Mograine in the Cathedral, CA5's reach `inst:199-217`), a spawn's wander radius and its
# creature_movement path included; never a boss, Vorrel (3981), a Suffering Victim (6547, civilian) or a rat (4075). The Graveyard's
# rare points are pools of one (pool_creature 18901-18907): one hop per point, the names of all its members. The order is the
# farthest first, so the last hop leaves One near the fight.
TRASH_NAME = {4283: "Scarlet Sentry", 4287: "Scarlet Gallant", 4288: "Scarlet Beastmaster", 4289: "Scarlet Evoker", 4290: "Scarlet Guardsman",
              4291: "Scarlet Diviner", 4292: "Scarlet Protector", 4293: "Scarlet Scryer", 4295: "Scarlet Myrmidon", 4298: "Scarlet Defender",
              4299: "Scarlet Chaplain", 4300: "Scarlet Wizard", 4301: "Scarlet Centurion", 4302: "Scarlet Champion", 4303: "Scarlet Abbot",
              4304: "Scarlet Tracking Hound", 4306: "Scarlet Torturer", 4308: "Unfettered Spirit", 4540: "Scarlet Monk", 6426: "Anguished Dead",
              6427: "Haunting Phantasm", 6488: "Fallen Champion", 6489: "Ironspine", 6490: "Azshir the Sleepless", 61971: "Scarlet Jailer"}
# The Graveyard's pools of one, every member as in sql/base pool_creature (guid, entry, x, y). Round 5 (SHEET 9.9): the old table missed
# 39859 (6427, pool 18903, 8 yd off the other three) and pool 18906, so 39859 was its own hop and its own count, the 18903 hop picked
# without the name "Haunting Phantasm" (no kill), and sm-scorn expected 22 undead for 21 points. A point whose members stand apart
# (more than 2 yd) gets a hop to each spot, the listed member's first; the count stays one a point.
TRASH_POOLS = {
    18901: [(39883, 6490, 1752.91, 1348.23), (39884, 6489, 1752.91, 1348.23), (39893, 6427, 1753.61, 1348.11), (39894, 6488, 1752.91, 1348.23)],
    18902: [(39885, 6490, 1837.76, 1315.02), (39886, 6489, 1837.76, 1315.02), (39887, 6488, 1837.76, 1315.02), (39888, 6427, 1837.73, 1314.73)],
    18903: [(12164, 6489, 1749.61, 1247.4), (39859, 6427, 1757.61, 1248.3), (39918, 6488, 1749.61, 1247.4), (39919, 6490, 1749.61, 1247.4)],
    18904: [(39882, 6426, 1749.6, 1309.9), (39920, 6488, 1749.6, 1309.9), (39921, 6489, 1749.6, 1309.9), (39922, 6490, 1749.6, 1309.9)],
    18905: [(39895, 6427, 1848.8, 1344.06), (39923, 6488, 1848.8, 1344.06), (39924, 6489, 1848.8, 1344.06), (39925, 6490, 1848.8, 1344.06)],
    18906: [(39907, 6426, 1742.34, 1406.49), (39926, 6488, 1742.34, 1406.49), (39927, 6489, 1742.34, 1406.49), (39928, 6490, 1742.34, 1406.49)],
    18907: [(39858, 6488, 1797.38, 1398.09), (39864, 6489, 1797.72, 1398.45), (39929, 6490, 1797.23, 1398.2), (39944, 6426, 1797.6, 1398.87)]}
# Spawns of two entries (sql/base creature id / id2: the core rolls one at each spawn). Round 5 (SHEET 9.9): the Graveyard's Scryer
# spawns are 4293 or 4306; on i2 four of sm-vishas' eight came as Scarlet Torturers, the name gate (Scarlet Scryer only) refused them,
# and 27446, a Torturer 6 yd from Vishas, attacked One at the pull. A spawn's pick takes every entry's name, and its count reads either.
TRASH_IDS = {27440: (4293, 4306), 27446: (4293, 4306), 27447: (4293, 4306), 27448: (4293, 4306), 39854: (4293, 4306), 39855: (4293, 4306),
             39857: (4293, 4306)}
POOL_ENTRIES = (6426, 6427, 6488, 6489, 6490)  # the pools' members: one read for them and the plain 6426 / 6427 spawns
CLEAR = {
    # Round 5 (SHEET 9.9): HE1's summon spot 1926.03 -370.61 18 is a fight spot too. The four summoned myrmidons stand there until the
    # Room step; their `attack start` at 22:53:49.641 called the Defender 89094 (base 1931.72 -363.25, 9.3 yd off; 68.7 yd of the
    # walk-out, off the old list) to assist 1.5 s later. Nine spawns within 60 yd of the spot joined the list.
    "herod": [(89074, 4298), (89071, 4289), (89078, 4295), (89075, 4292), (89077, 4298), (89076, 4298), (89079, 4298), (89082, 4298),
        (89081, 4298), (89080, 4295), (89092, 4295), (89091, 4295), (89090, 4295), (89088, 4295), (89093, 4292), (89087, 4295),
        (89095, 4298), (89089, 4298), (89085, 4295), (89094, 4298), (89084, 4298), (89083, 4290), (89086, 4295), (89096, 4289)],
    "doan": [(40118, 4540), (40110, 4540), (40105, 4291), (40121, 4540), (40104, 4540), (40123, 4299), (40109, 4540), (40122, 4291),
        (40119, 4540), (40120, 4540)],
    "loksey": [(40079, 4304), (40078, 4288), (40047, 4287), (40082, 4287), (40081, 4287), (40091, 4304), (40089, 4304), (40090, 4304)],
    "thalnos": [(39910, 4308), (39915, 4308), (39911, 4308), (39912, 4308), (39916, 4308), (39914, 4308), (39903, 4308), (39904, 4308),
        (39937, 4308), (39935, 4308), (39905, 4308), (39942, 4308), (39929, 6490), (39943, 4308), (39858, 6488), (39864, 6489),
        (39944, 6426), (39936, 4308), (39931, 4308), (39913, 4308), (39930, 4308), (39932, 4308), (39906, 6426), (39933, 6426),
        (39941, 4308), (39939, 4308), (39940, 4308), (39917, 6427), (39938, 6426), (39908, 6427)],
    "vishas": [(2583153, 4283), (2583152, 4283), (27438, 4283), (39855, 4293), (2583122, 61971), (2583121, 61971), (39857, 4293),
        (2583123, 4306), (2583151, 61971), (2583149, 4293), (27447, 4293), (2583150, 4306), (39848, 4306), (39851, 4306), (27437, 4306),
        (27448, 4293), (27442, 4306), (27439, 4283), (39854, 4293), (2583107, 4283), (2583106, 4283), (2583105, 4283), (39853, 4306),
        (27446, 4293), (27440, 4293)],
    "scorn": [(39907, 6426), (39937, 4308), (12164, 6489), (39918, 6488), (39919, 6490), (39942, 4308), (39943, 4308), (39935, 4308),
        (39938, 6426), (39936, 4308), (39941, 4308), (39940, 4308), (39857, 4293), (39913, 4308), (39859, 6427), (39939, 4308),
        (39916, 4308), (39895, 6427), (39923, 6488), (39924, 6489), (39925, 6490), (39915, 4308), (27440, 4293), (39865, 6426),
        (39855, 4293), (39889, 6427), (39914, 4308), (39882, 6426), (39920, 6488), (39921, 6489), (39922, 6490), (39883, 6490),
        (39884, 6489), (39894, 6488), (39893, 6427), (39878, 4308), (39877, 4308), (39908, 6427), (39906, 6426), (39901, 6426),
        (39879, 4308), (39870, 6426), (39912, 4308), (39910, 4308), (39931, 4308), (39885, 6490), (39886, 6489), (39887, 6488),
        (39888, 6427), (39904, 4308), (39903, 4308), (39932, 4308), (39911, 4308), (39930, 4308), (39861, 4308), (39905, 4308),
        (39860, 4308), (39933, 6426), (39872, 4308), (39900, 6426), (39862, 4308), (39866, 4308), (39917, 6427), (39897, 4308),
        (39898, 4308), (39876, 4308), (39871, 4308), (39868, 4308), (39896, 4308), (39875, 4308), (39867, 4308), (39881, 4308),
        (39944, 6426), (39874, 4308), (39864, 6489), (39929, 6490), (39858, 6488), (39899, 6426), (39891, 6426), (39873, 6427),
        (39880, 6426)],
    "fairbanks": [(40020, 4303), (40010, 4302), (40018, 4303), (40019, 4300), (40025, 4302), (40021, 4540), (40028, 4301), (40022, 4300),
        (40008, 4299), (40031, 4302), (40035, 4301), (40032, 4300), (40037, 4302), (40044, 4540)],
    # the Cathedral: 82 yd of Mograine's spawn (CA5) and 60 yd of the walk-off spot (1118 1395); the Scarlet Chaplain 40030 (1137.7 1455.6,
    # 59.5 yd from Mograine, the Chaplain nearest the pull spot) is the CA5 witness: it lives to the pull and dies in the Pull step
    "cathedral": [(40001, 4299), (40009, 4301), (40012, 4299), (40000, 4301), (40036, 4301), (40035, 4301), (40006, 4540), (40014, 4301),
        (40005, 4540), (40007, 4303), (40004, 4302), (40003, 4301), (40043, 4540), (40044, 4540), (40032, 4300), (39997, 4301),
        (40042, 4299), (40037, 4302), (39993, 4301), (40033, 4300), (39996, 4301), (40016, 4302), (39994, 4301), (40010, 4302),
        (40013, 4303), (40011, 4303), (40026, 4301), (40019, 4300), (40028, 4301), (40040, 4540), (40041, 4540), (40038, 4302),
        (40022, 4300), (40023, 4302), (40027, 4540), (40018, 4303), (40017, 4302), (40008, 4299), (40031, 4302), (40034, 4300),
        (40015, 4300), (40024, 4540), (40021, 4540), (40020, 4303), (40025, 4302)],
}
CLEAR_WHERE = {
    "herod": "Herod's room, the Armory hall outside his door (1925 -431.65, the Room step's walk-out) and his myrmidons' summon spot (1926 -370.6)",
    "doan": "Arcanist Doan's spawn and his 4-point patrol",
    "loksey": "Houndmaster Loksey's spawn",
    "thalnos": "Bloodmage Thalnos' spawn",
    "vishas": "Interrogator Vishas' spawn",
    "scorn": "Scorn's 10-point round (`sc:40-52`)",
    "fairbanks": "High Inquisitor Fairbanks' spawn",
    "cathedral": "Mograine's spawn (82 yd, CA5's reach) and the walk-off spot 1118 1395 (60 yd)",
}
WITNESS = 40030  # the Cathedral's CA5 Chaplain
KILL_SEC = 6  # one hop, the pick, the `.die` and its read: about 6 s a spawn (the card's est)
TRASH_OK = ("local u = UnitName('target') local ok = false if u and not UnitIsDead('target') and CheckInteractDistance('target', 2) then "
            "for i = 1, table.getn(trtKN) do if u == trtKN[i] then ok = true end end end ")


def ids_of(guid, entry):
    """The entries a spawn can come as (TRASH_IDS: two ids; otherwise its one entry)."""
    return list(TRASH_IDS.get(guid, (entry,)))


def hops(key):
    """The clear's points: [(guids, [entries])]. A plain spawn is one point with one hop (its guid) and its entries (both of a two-id
    spawn). A pool is one point: a hop to each spot of its members (the listed member's first, a member within 2 yd of a spot already
    hopped shares it) and every member's entry, listed or not (SHEET 9.9)."""
    pool_of = {g: p for p, ms in TRASH_POOLS.items() for g, _e, _x, _y in ms}
    out, seen = [], set()
    for guid, entry in CLEAR[key]:
        p = pool_of.get(guid)
        if p is None:
            out.append(([guid], ids_of(guid, entry)))
            continue
        if p in seen:
            continue
        seen.add(p)
        ms = sorted(TRASH_POOLS[p], key=lambda m: m[0] != guid)
        spots = []
        for g, _e, x, y in ms:
            if all((x - sx) ** 2 + (y - sy) ** 2 > 4 for _g, sx, sy in spots):
                spots.append((g, x, y))
        out.append(([g for g, _x, _y in spots], sorted({e for _g, e, _x, _y in ms})))
    return out


def trash_kill(guid, entries):
    """One spawn: a GM hop to its live spot, a pick by its name(s) gated on a living unit within 11.1 yd (TargetByName takes the
    nearest of the name, a corpse too, so a dead or far pick goes on by name and then by the player's tab), then `.die` said only
    while that living unit is selected (the until checks before it says; the selection is a tick old). A spawn already dead or not
    there is passed with no kill."""
    names = sorted({TRASH_NAME[e] for e in entries})
    nl = "{ %s }" % ", ".join("'%s'" % esc(n) for n in names)
    return [lua("trtKN = %s trtKA = 0 return 'trash %d'" % (nl, guid)),
            say(".go creature %d" % guid, "FALLBACK, setup: the trash clear (SHEET 9.7), a hop to the spawn's live spot"), w(2.5),
            until(TRASH_OK + "if ok then return true end trtKA = trtKA + 1 if trtKA <= table.getn(trtKN) then TargetByName(trtKN[trtKA], true) "
                  "else TargetNearestEnemy() end return false", every=0.5, mx=len(names) + 6),
            w(0.5),
            until(TRASH_OK + "return not ok", every=1, mx=3, sayc=".die",
                  c="FALLBACK, setup: the trash clear kills the selected %s by `.die`, said only while it lives within 11.1 yd" % " or ".join(names))]


def trash_groups(key):
    """The read-back groups: [(entries, count)], a point one unit. Entries a point can come as are one group (a two-id spawn joins its
    entries, SHEET 9.9); in a card with a pool the Graveyard's undead (POOL_ENTRIES, the plain 6426 / 6427 spawns too) are one group.
    Single entries first by entry, then the joined groups by their first entry, the undead last."""
    pts = hops(key)
    pooled = any(len(es) > 1 and set(es) <= set(POOL_ENTRIES) for _gs, es in pts)
    parent = {}

    def root(e):
        while parent.setdefault(e, e) != e:
            e = parent[e]
        return e
    for _gs, es in pts:
        if pooled and es[0] in POOL_ENTRIES:
            es = [POOL_ENTRIES[0]]
        for e in es[1:]:
            parent[root(e)] = root(es[0])
    count, members = {}, {}
    for _gs, es in pts:
        r = root(POOL_ENTRIES[0] if pooled and es[0] in POOL_ENTRIES else es[0])
        count[r] = count.get(r, 0) + 1
        members.setdefault(r, set()).update(es)
    groups = []
    for r in count:
        es = list(POOL_ENTRIES) if pooled and r == root(POOL_ENTRIES[0]) else sorted(members[r])
        groups.append((es, count[r]))
    groups.sort(key=lambda g: (g[0] == list(POOL_ENTRIES), len(g[0]) > 1, g[0][0]))
    return groups


def trash_clear(key):
    """The trash clear as Setup actions and its read-back (premises): every listed spawn hopped to and killed, the marks tc0 / tce;
    for each entry the number of distinct units whose `hp- <entry> 0/` the wire wrote since the Setup's start (the door guard loop's
    kills count too: One stood within 60 yd of them). Returns (actions, checks)."""
    acts = [mark("tc0")]
    for gs, es in hops(key):
        for g in gs:
            acts += trash_kill(g, es)
    acts += [w(1), mark("tce")]
    chk = []
    for es, n in trash_groups(key):
        nm = ", ".join("%s %d" % (TRASH_NAME[e], e) for e in es)
        chk.append(E("hp- %d 0/" % es[0], any_=["hp- %d 0/" % e for e in es[1:]] or None, after="s0", before="tce", mn=n, per_unit=True,
                     premise=True,
                     quote="the trash clear (SHEET 9.7): %d distinct %s (%s) died in the Setup, the listed spawns within reach of %s; "
                           "otherwise the fight is not the boss's alone and cannot be judged" % (n, "units" if n > 1 else "unit", nm, CLEAR_WHERE[key])))
    return acts, chk


def clear_est(key):
    return KILL_SEC * sum(len(gs) for gs, _es in hops(key))


def no_trash(key, after, before, drop=()):
    """No listed trash entry starts an attack in a fight window (a premise: a trash unit in the fight makes it unjudgeable)."""
    es = sorted({e for _gs, ps in hops(key) for e in ps} - set(drop))
    return F(att(es[0]), any_=[att(e) for e in es[1:]] or None, after=after, before=before, premise=True,
             quote="no trash of the clear's entries (%s) starts an attack in the fight (SHEET 9.7); otherwise cannot judge"
                   % ", ".join(str(e) for e in es))


def trash_why(key, extra=""):
    es = sorted({e for _gs, ps in hops(key) for e in ps})
    return ("the trash within reach of %s (%d spawns of %s) dies to GM `.die` in Setup, one `.go creature` hop per spawn and a name-gated "
            "pick, read back per unit by `hp- <entry> 0/` (SHEET 9.7)%s" % (CLEAR_WHERE[key], len(CLEAR[key]), ", ".join(str(e) for e in es), extra))

HEROD, MYRMIDON, TRAINEE = "Herod", "Scarlet Myrmidon", "Scarlet Trainee"
DOAN, LOKSEY, THALNOS, VISHAS, SCORN, FAIRBANKS = ("Arcanist Doan", "Houndmaster Loksey", "Bloodmage Thalnos", "Interrogator Vishas",
                                                  "Scorn", "High Inquisitor Fairbanks")
MOGRAINE, WHITEMANE, HIGHLORD = "Scarlet Commander Mograine", "High Inquisitor Whitemane", "Highlord Mograine"
VORREL = "Vorrel Sengutz"
HP = {}  # no table: a push reads UnitHealthMax (both reads are raw for an enemy, Azshara R5 / R6)


def dmg_for(entry):
    return 50000


# the card's Lua: the swing state (trtSwing by PLAYER_ENTER / LEAVE_COMBAT, trtswing() starts it by AttackTarget()), the monster-say record
# (trtLog, trtheard), the `.gps` reply parsed from the system chat (trtGX / trtGY / trtGZ), the position snapshot and its two reads
# (trtsnap, trtmoved, trtnear), the buff count (trtbuffs)
LUA_SM = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', "
    "'CHAT_MSG_SYSTEM' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "else trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end trtLog = '' return 'watch' end "
    "function trtswing() if not trtSwing then if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtsnap() trtSX = trtGX trtSY = trtGY return 'snap ' .. tostring(trtSX) .. ' ' .. tostring(trtSY) end "
    "function trtmoved(tag, lim) if not (trtSX and trtGX and trtSY and trtGY) then return tag .. ' nogps' end "
    "local d = math.sqrt((trtGX - trtSX) * (trtGX - trtSX) + (trtGY - trtSY) * (trtGY - trtSY)) "
    "return tag .. ' moved=' .. ((d > lim) and 'yes' or 'no') .. ' d=' .. math.floor(d) end "
    "function trtnear(tag, x, y, lim) if not trtGX then return tag .. ' nogps' end "
    "local d = math.sqrt((trtGX - x) * (trtGX - x) + (trtGY - y) * (trtGY - y)) "
    "return tag .. ' near=' .. ((d <= lim) and 'yes' or 'no') .. ' d=' .. math.floor(d) end "
    "function trtbuffs() local n = 0 for i = 1, 16 do if UnitBuff('player', i) then n = n + 1 end end return 'buffs=' .. n end "
    "return 'helpers'")


def hdr(measures, extra=""):
    return [measures + extra]


def heard(text, mk="hr"):
    """A line that can come just before its window opens is read again from the monster-say record. The read ends in its own end mark
    `<mk>e`, so its window closes inside the step (a `within` past the step's end is clipped and a clipped expect that finds nothing
    is `nelze posoudit`, never red)."""
    return [mark(mk), lua("return 'heard=' .. (trtheard('%s') and 1 or 0)" % text.replace("'", "\\'")), w(1), mark(mk + "e")]


def heard_check(text, mk="hr"):
    return E("heard=1", "lua", after=mk, before=mk + "e", mn=1,
             quote="and the line is in the monster-say record too (%s): a line racing the mark is still heard" % text)


def gps_self(tag):
    """One's own position: select himself (the GM `.gps` reads the selection), `.gps`, wait for the reply (trtGX / trtGY / trtGZ)."""
    return [SELF_PICK, w(0.5), mark(tag), say(".gps", GPS), wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def gps_unit(tag):
    """The selected unit's position (the caller selected it): `.gps`, wait for the reply."""
    return [mark(tag), say(".gps", "FALLBACK, a GM read: the selected unit's position, parsed to trtGX / trtGY"),
            wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def door_read(guid, mk):
    """`.gobject info <guid>`: the reply holds `GO State: N,` (0 open, 1 shut)."""
    return [mark(mk), say(".gobject info %d" % guid, "FALLBACK, a GM read: the door's state"), w(2)]


def door_check(mk, state, text, premise=False):
    return E("GO State: %d" % state, "chat", after=mk, within=3, mn=1, premise=premise, quote=text)


def inst_read(mk):
    return [mark(mk), say(".debug instancedata 1", "FALLBACK, a GM read: the instance's data slot 1 (W4)"), w(1.5)]


def inst_check(mk, value, text, premise=False):
    return E("Instance data 1 = %d" % value, "chat", after=mk, within=3, mn=1, premise=premise, quote=text)


# The Chapel Door's courtyard side (1055 1399): FD2, z 30.8 was 3.50 yd over the courtyard floor 27.30 (Monestary_Cathedral.wmo; the floor rises to 28.44 at 1060), One dropped on arrival
CHAPEL_YARD = FLOOR.go(189, 1055, 1399, 27.3, "the Chapel Door's courtyard side")


def go_to(tag, x, y, hop_cmd, tol, why, z=None):
    """The walk to a spot (navmesh), then a `.gps` read of One: if he is not within `tol` yd the marked FALLBACK hop `hop_cmd` puts him
    there (checked in Lua, so the hop is said only then). With `z` the check is 3D (SHEET 9.9: in sm-thalnos the clear's last hop, the
    Phantasm 39908 at z 8.45, left One on the floor above Thalnos (z -7.92); the walk stopped 4.1 yd from him in 2D, 16.9 yd in 3D, and
    the 2D check called it reached)."""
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
    for the last step. Round 1 (SHEET 9.4): a swing said before One is in reach is refused `range` (sm-doan, sm-scorn: a patrolling unit)."""
    return [until(REACH, every=0.5, mx=mx, face=True,
                  c="the hold walks One in until the unit is within 11.1 yd: the swing comes in reach, never before (SHEET 9.4)"), w(1.5)]


def engage_here(name, waited, mk="p", ma="a"):
    """The pull as a player (SHEET 5.1) where One stands: the mark `p` comes before `.gm off` (a walk-in aggro can come at once), the pick
    (GM off: a player's pick, lint gm-target), the hold; the hold walks One into reach (a patrolling unit too, SHEET 9.4), then a face and
    the swing; a silent grace loop waits up to 10 s for the pull, only then does the fallback say a GM hit (spell form, 1 point) while the
    unit is still out of combat. Then the pull is waited for: `attack start by <waited> on <anyone>`, the mark `a`, the card's clock trtA.
    The melee hold ends at once (`melee = false` stops the auto-attack): no swing of One's lands in a window being read."""
    return [mark(mk)] + list(GM_OFF) + [pick_alive(name), w(0.5), FACE, MELEE_ON] + reach() + [
        FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)")] + pull_loops() + \
        [wait_for("wire", att(waited), 10, after=mk), mark(ma), stamp("trtA"), MELEE_OFF]


def hp_push(name, target, mk0, mk1, plain=False, every=1, gate=""):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's read of
    the unit's percent (UnitHealth * 100 / UnitHealthMax, both raw for an enemy). It is said once: a guard keeps a second hit off for 8 s
    (a stalled reply would say it twice and kill) unless the health has moved (then 3 s), and the size of the next hit is corrected by
    what the last one did (armour and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the unit
    under target + 5 %. `plain` says the plain form `.damage N` (flat damage), which passes Immune. `gate`: Lua said first on each tick
    (a condition that returns true ends the push with no hit)."""
    n = esc(name)
    form = "''" if plain else "' 1 %d'" % GM_HIT_SPELL
    code = gate + ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
            "local m = UnitHealthMax('target') if not m or m < 2 then return false end "
            "local p = UnitHealth('target') * 100 / m "
            "if p < %d then trtPT = nil return true end "
            "if trtPT then local d = GetTime() - trtPT local moved = trtPP and trtPP - p > 0.3 "
            "if d < 3 or (d < 8 and not moved) then return false end "
            "if moved then trtEF = (trtPP - p) / trtPW end end "
            "local h = (p - %d) / (trtEF or 1) trtPT = GetTime() trtPP = p trtPW = h "
            "SendChatMessage('.damage ' .. math.floor(h * m / 100) .. %s, 'SAY') return false"
            % (n, n, target + 5, target, form))
    return [lua("trtPT = nil trtPP = nil trtEF = nil return 'push'"), mark(mk0),
            until(code, every=every, mx=30, mk=mk1,
                  c="FALLBACK: the HP step is one sized GM hit (%s form) to %d %%, said once (a guard), read again every second"
                    % ("plain" if plain else "spell", target))]


def new_swing():
    return lua("return trtwatch()", "the swing record and the monster-say record are armed")


def set_level(n):
    acts = [lua("ClearTarget() return 'clear'", "`.levelup` takes a selected creature first (a15's lesson), hence the ClearTarget"),
            lua("local l = UnitLevel('player') if l ~= %d then SendChatMessage('.levelup One ' .. (%d - l), 'SAY') end return 'level0=' .. l" % (n, n),
                "FALLBACK, setup: One's level to %d (the bosses are 32-42; a15's reason)" % n),
            w(3), mark("lv"), lua("return 'level=' .. UnitLevel('player')"), w(1)]
    chk = [E("level=%d" % n, "lua", after="lv", within=3, mn=1, premise=True,
             quote="One is level %d (set by `.levelup`, read back by UnitLevel); otherwise the card cannot judge" % n)]
    return acts, chk


def enter_wing(wing):
    """Out of the instance, unbound from outside (a new instance), then a walk into the wing's entrance trigger as a player (SHEET 1.3);
    the landing hop is the FALLBACK. Then a `.gps` read of the map. Marks out, in, en, gp0."""
    d = WINGS[wing]
    ox, oy, oz = d["out"]
    lx, ly, lz = d["land"]
    acts = [say(".go xyz %g %g %g 0" % (ox, oy, oz), "FALLBACK, setup: out of the instance onto Tirisfal at the %s exit landing" % wing), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk="out"),
            say(UNBIND, "from outside: the next entry is a new instance"),
            wait_for("chat", "instances unbound: ", 10),
            mark("in"), mark("en"),
            walk_to(d["trig"][0], d["trig"][1], "the %s entrance trigger (area trigger %d, r%d)" % (wing, d["tid"], d["r"])),
            until("return IsInInstance() and true or false", every=1, mx=10),
            until("return IsInInstance() and true or false", every=1, mx=2, sayc=".go xyz %g %g %g 189" % (lx, ly, lz),
                  c="FALLBACK, setup: the walk-in has not teleported him (the %s landing, no door is passed)" % wing),
            until("return IsInInstance() and true or false", every=1, mx=15), w(4),
            mark("gp0"), say(".gps", "FALLBACK, a GM read: the map the entrance put One on"), wait_for("chat", "Map: ", 20, after="gp0")]
    chk = [E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
             quote="the unbind answered from outside the instance: the entry is a new instance; otherwise the card cannot judge"),
           E("Map: 189 (", "chat", after="gp0", within=22, mn=1, premise=True,
             quote="X1: the %s entrance takes One into map 189; otherwise the card cannot judge" % wing)]
    return acts, chk


def w2_sm(classes, nm, tag=""):
    """W2: the unit's AI class names the world; the `AIName:` reply (W3) is recorded, not asserted (it reads ` - ` on a restored world and
    EventAI where the as_rows file is applied beside the module). The windows close on the end mark `aie`."""
    first, rest = classes[0], classes[1:]
    return [E(first, "chat", any_=rest or None, after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s; neither, and the world cannot be judged" % (nm, " or ".join(classes))),
            E("AIName: ", "chat", after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2 / W3: the `.npc aiinfo` reply came (its AIName is recorded in the chat log, not asserted)")]


def proof(name, entry, classes, seen=(), tag=""):
    """The world proof at the unit (W2, W3) and the wire's first look at it (a new instance). Returns (actions, checks)."""
    acts = lab_proof(name, tag)
    chk = w2_sm(classes, name, tag)
    chk.append(E("seen %d hp" % entry, after="in", before="su", mn=1, premise=True,
                 quote="a new instance: the wire's first look at %s; otherwise cannot judge" % name))
    for e2, n2 in seen:
        chk.append(E("seen %d hp" % e2, after="in", before="su", mn=1, premise=True,
                     quote="a new instance: the wire's first look at %s beside him; otherwise cannot judge" % n2))
    return acts, chk


def head(level=40):
    """The Setup's first actions: GM and god on, the Lua helpers, One's level. Returns (actions, checks)."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1),
            lua(LUA_SM, "the card's Lua helpers: the swing record, the monster-say record, the `.gps` parse"),
            new_swing()]
    a2, c2 = set_level(level)
    return acts + a2, c2


def setup_step(text, acts, chk, control=True):
    """Close the Setup: the mark `su` and the console clause."""
    acts = list(acts) + [mark("su")]
    chk = list(chk) + [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=control)


def boss_setup(text, wing, unit, classes, level=40, hop_in=None, seen=(), tol=35, post=(), clear=None):
    """A boss of the Library or the Graveyard (and Herod): the wing, the trash clear `clear` (SHEET 9.7), a GM-on walk to the boss's
    spawn, the world proof, a step back. unit = (guid, entry, name, x, y, z): the reach check is 3D (SHEET 9.9)."""
    guid, entry, name, x, y, z = unit
    acts, chk = head(level)
    a2, c2 = enter_wing(wing)
    acts += a2
    chk += c2
    if hop_in:
        acts += [say(hop_in[0], hop_in[1]), w(6)]
    if clear:
        a5, c5 = trash_clear(clear)
        acts += a5
        chk += c5
    acts += go_to("b", x, y, ".go creature %d" % guid, tol, "%s's spawn (%d)" % (name, guid), z=z)
    a3, c3 = proof(name, entry, classes, seen)
    acts += a3
    chk += c3
    acts += back_off(name)
    acts += list(post)
    return setup_step(text, acts, chk)


# The Cathedral wing from its landing (853.18 1319.18) to the Chapel Door's side, in legs under the 150 yd walk cap. Round 1 (SHEET 9.4):
# the straight walk to 951 1360 blocked at 877.3 1328.8 (878.1 1339.4) in all three Cathedral runs, the entrance hall's east wall, and
# the next point was 186 yd off, over the cap, so One was hopped. The legs follow standing spawns (the lab’s answer 6b): the hall's
# myrmidons at x 873-877 (39945, 39948), the opening into the lower courtyard between 39954 (889.98 1378.01) and 39965 (889.99 1420.70),
# its south-east corner (39961, 956.59 1360.52), the terrace at z 29 (39977 at 986.18 1343.20, 39984 at 1041.59 1344.18). The legs are
# read off the spawns, not walked yet (the lab's first run shows them): each leg logs `reached` / `blocked at`, the go_to after them keeps
# its marked hop.
CATH_LEGS = [(876.0, 1330.0, "the entrance hall's east end (myrmidon 39945 at 876.70 1322.55)"),
             (875.0, 1399.0, "north along the hall (myrmidons at x 876.7 / 873.3)"),
             (905.0, 1399.0, "east into the lower courtyard, between 39954 (889.98 1378.01) and 39965 (889.99 1420.70)"),
             (956.0, 1362.0, "the lower courtyard's south-east corner (39961 at 956.59 1360.52)"),
             (986.0, 1343.5, "up to the terrace (39977 at 986.18 1343.20, z 29.2)"),
             (1041.0, 1345.0, "east along the terrace (39984 at 1041.59 1344.18)")]
DOOR_X, DOOR_Y, DOOR_Z = 1069.95, 1399.14, 30.80  # the Chapel Door 11875 (the lab’s answer 6b)


def cathedral_walk(why):
    acts = []
    for x, y, c in CATH_LEGS:
        acts += [walk_to(x, y, "the Cathedral route: " + c), w(1)]
    return acts + go_to("cd", 1050.0, 1399.0, CHAPEL_YARD, 12.0, why)


# The door's guards (round 2, SHEET 9.5): the selected unit is busy when it lives and its target is One; a busy unit gets one GM hit
# (the selection is a tick old, so the hit goes where the pick went); a free tick picks the nearest enemy, and four free ticks in a row
# end the loop. Only a unit that attacks One is hit: the Chaplains inside the shut chapel (CA5's) are left alone.
# Round 3 (SHEET 9.6): the loop began with One himself selected (SELF_PICK, then gps_self), and UnitIsUnit('targettarget', 'player')
# is true for a self-selection, so all 40 ticks were busy and sent `.damage 5000` at god-mode One: no `hp- 4301`, no target change in
# trt.log's target ring, the loop's full 41 s. One himself is never busy now, the loop starts from a cleared selection, and the hit is
# 50000 (a Centurion has 4979-5207 HP, so 5000 could leave one standing).
DOOR_GUARDS = until("local busy = UnitExists('target') and not UnitIsUnit('target', 'player') and not UnitIsDead('target') "
                    "and UnitIsUnit('targettarget', 'player') "
                    "if busy then trtGC = 0 SendChatMessage('.damage 50000', 'SAY') return false end "
                    "trtGC = (trtGC or 0) + 1 TargetNearestEnemy() return trtGC >= 4",
                    every=1, mx=40, c="FALLBACK: a player deals with the door's guards first; each guard that attacks One dies to a GM hit (plain `.damage`)")


def chapel_door(tag="c"):

    """The Cathedral's way in as a player (SHEET 1.3): the walk from the wing landing to the Chapel Door, the Scarlet Key (item 7146, Q2)
    from the GM (FALLBACK), a right-click on the door (the key's lock is a 5 s cast), the door's `GO State` read. Returns (actions, checks).
    Round 1 (SHEET 9.4): from 1064.05 1399.10 (5.9 yd) the click stopped the run out of range; a GO is used within about 5.5 yd
    (Feralas), so One stands 4 yd before the door and the check is 3D (4.5 yd).
    Round 2 (SHEET 9.5): GM off at the door drew its four guards (Scarlet Centurions 4301, `attack start by 4301 on player` x4 at
    20:22:28.341 on i1) and their hits broke the lock's 5 s cast (`cast failed 3366 reason 0x23`, SPELL_FAILED_INTERRUPTED, in both
    runs), so the door never opened. A player deals with the guards before he turns the key: GM off, the guards come, each one that
    attacks One dies to a GM hit (FALLBACK, the kill only), and the key goes in once none has attacked for four ticks. The wire says it:
    the key's cast `start 3366 by player` and the door's `go~ 104591 state 1 -> 0` (entry 104591, the lab’s answer 6b READ 3), which no read
    can come too early for.
    Round 3 (SHEET 9.6): the guard loop never hit a guard (One was the selection, so every tick was busy at One) and the cast broke
    again (0x23 with a `melee by 4301 on player` the same instant). The loop now starts cleared and skips One, the hit kills, and the
    key waits until One is out of combat. One click only: a second use of an open door would shut it."""
    acts = cathedral_walk("the Chapel Door's courtyard side (1055 1399)")
    acts += [SELF_PICK, say(".additem 7146", "FALLBACK, setup: the Scarlet Key (item 7146), Q2: the lock is the key's"), w(2),
             walk_to(1066.0, 1399.1, "to 4 yd before the Chapel Door (11875 at 1069.95 1399.14 30.80)"), w(1)]
    acts += gps_self("gk")
    acts += [lua("if not trtGX or not trtGZ or math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2 + (trtGZ - %g) ^ 2) > 4.5 then "
                 "SendChatMessage('.go xyz 1066 1399.1 30.8 189', 'SAY') return 'door=hop' end return 'door=walked'" % (DOOR_X, DOOR_Y, DOOR_Z),
                 FALL_HOP % "the walk did not reach 4.5 yd (3D) of the Chapel Door: 4 yd before it, never past it"), w(3),
             ] + list(GM_OFF) + [w(2), lua("ClearTarget() trtGC = 0 return 'guards'", "One is not the guards' pick (round 3's cause)"), DOOR_GUARDS, w(1),
             until("return not UnitAffectingCombat('player')", every=1, mx=15,
                   c="the key goes in out of combat: a hit during the 5 s cast breaks it (0x23); a guard the loop missed would show here"),
             mark("o" + tag), click_object(11875, "the key's route: the lock (a 5 s cast) opens the door; a GM `use` is the verb if the right-click is refused"),
             w(7)] + gm_on()
    chk = [E("start 3366 by player", after="o" + tag, within=3, mn=1,
             quote="Q2: the right-click with the Scarlet Key (item 7146) in the bag starts the lock's cast, Opening 3366 (SHEET 1.2, 6.5)"),
           E("go~ 104591 state 1 -> 0", after="o" + tag, within=9, mn=1,
             quote="Q2: and the Chapel Door (11875, entry 104591) opens when the 5 s cast ends: the wire's state change in o..o+9")]
    return acts, chk

# The way up to Herod's lever as a player: the trainees' ramp backwards (`he:263-359` group 1, from the room's floor to the landing at
# 1946.43 -435.96 16.37), then a stand 3.4 yd from the lever (32260 at 1939.48 -428.0 17.08, the lab’s answer 6b). Round 1 (SHEET 9.4): the
# straight walk to 1944.5 -428.4 ended on the room's floor below the landing (1949.6 -428.4 z 6.5, ~10 yd from the lever in 3D), the 2D
# check took it, the hand's use was out of range and the door never moved. Hence the ramp and a 3D check (4.5 yd) with the marked hop.
LEVER_X, LEVER_Y, LEVER_Z = 1939.48, -428.0, 17.08
RAMP = [(1964.35, -418.63), (1971.45, -419.63), (1978.06, -428.55), (1982.69, -441.51), (1965.59, -451.15), (1952.83, -447.51),
        (1946.43, -435.96)]


def lever_walk(tag):
    acts = []
    for x, y in RAMP:
        acts += [walk_to(x, y, "up the trainees' ramp (`he:263-359` group 1, backwards)"), w(0.5)]
    acts += [walk_to(1942.5, -429.5, "on the landing, 3.4 yd from the lever (32260 at 1939.48 -428.0 17.08)"), w(1)]
    acts += gps_self("gt" + tag)
    acts += [lua("if not trtGX or not trtGZ or math.sqrt((trtGX - %g) ^ 2 + (trtGY - (%g)) ^ 2 + (trtGZ - %g) ^ 2) > 4.5 then "
                 "SendChatMessage('.go xyz 1942.5 -429.5 17.1 189', 'SAY') return 'go%s=hop' end return 'go%s=walked'"
                 % (LEVER_X, LEVER_Y, LEVER_Z, tag, tag),
                 FALL_HOP % "the ramp walk did not reach 4.5 yd (3D) of the lever"), w(4)]
    return acts


# ================================================================ the cards
RW = "CreatureEventAI"


def cls(c):
    return [c, RW]


def rejoin(name):
    """One beside the unit again with the hold on (a player steps back to the fight; nothing the card did put him elsewhere)."""
    return [pick_alive(name, every=0.5, mx=16), FACE, MELEE_ON]


def pull_step(name, entry, hold, checks, text, step="Pull", trash=None, drop=()):
    """The pull: engage_here (marks p, a, the clock trtA), held to a+hold s, the end mark `pe`. `trash`: the clear's key, whose entries
    (less `drop`, the card's own summons) must not attack in the window (SHEET 9.7)."""
    acts = engage_here(name, entry) + [hold_until("trtA", hold), mark("pe")]
    chk = [E(att(entry), after="p", before="pe", mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % name)]
    if trash:
        chk.append(no_trash(trash, "p", "pe", drop))
    return Step(step, text, acts, chk + list(checks))


def out_step(name, entry, text, plain=False, checks=(), post=(), pre=(), walk_in=False):
    acts = list(pre) + rejoin(name) + (reach() if walk_in else []) + boss_kill(name, entry, hold=5, plain=plain) + [MELEE_OFF] + list(post)
    chk = [E("hp- %d 0/" % entry, after="d", before="de", mn=1, premise=True,
             quote="the gated GM kill landed (FALLBACK); otherwise cannot judge")] + list(checks)
    return Step("Out", text, acts, chk)


def chat(text, after, quote, within=None, before=None, mx=1):
    return E(text, "chat", after=after, within=within, before=before, mn=1, mx=mx, quote=quote)


# ---------------------------------------------------------------- Herod
HE_CLASSES = cls("boss_herodAI")
HE_DOOR, HE_LEVER = 32250, 32260


def herod_setup(text, door=False):
    acts, chk = head(40)
    a2, c2 = enter_wing("armory")
    acts += a2
    chk += c2
    acts += [say(".go xyz 1928.03 -368.61 18 189", "FALLBACK, setup: the hall before Herod's room (SHEET 5.1: the Armory's way to it is not walked)"),
             w(6)]
    a5, c5 = trash_clear("herod")
    acts += a5
    chk += c5
    acts += [say(".go creature 89097", "FALLBACK, setup: into Herod's room; his door (32250) is shut, a hop is the only way in without killing him"),
             w(6)]
    a3, c3 = proof(HEROD, 3975, HE_CLASSES)
    acts += a3
    chk += c3
    if door:
        acts += door_read(HE_DOOR, "dg0")
        chk.append(door_check("dg0", 1, "HE14: before the pull Herod's Door (32250) is shut: GO State 1; otherwise cannot judge", premise=True))
    acts += back_off(HEROD)
    return setup_step(text, acts, chk)


def card_herod():
    setup = herod_setup("Setup: a new Armory instance, the hall's trash clear (SHEET 9.7), in Herod's room beside him (his door is shut), the world proof (W2 at Herod)")

    # ---- Pull (HE1-HE3)
    st_pu = pull_step(HEROD, 3975, 4, [
        E("seen 4295 hp", after="p", before="pe", mn=4, mx=4, per_unit=True,
          quote="HE1: at the pull four Scarlet Myrmidons are summoned around 1926.03 -370.61 18 (`he:73-78`, `he:125-136` / `ar:109`, `ar:169-173`): "
                "four new myrmidons come into sight p..p+4 (the hall's standing ones were seen in the Setup)"),
        chat("Ah, I have been waiting for a real challenge!", "p", "HE2: the pull yell once (`he:76` -1189000 / `ar:174`)", before="pe"),
        T(att(3975), "start 8260 by 3975", 0, 2.5, "HE3: Rushing Charge 8260 at the pull, in a..a+2.5 (`he:77` / `ar:175`)")],
        "Herod is pulled as a player: four myrmidons, the yell and the first Rushing Charge", trash="herod", drop=(4295,))

    # ---- Whirl, Charge, Cleave (HE4-HE7)
    a = [mark("wh0")] + rejoin(HEROD) + [
        wait_for("wire", "start 8989 by 3975", 40, after="wh0"), mark("w"), stamp("trtW"), MELEE_OFF, w(1)]
    a += gps_unit("g1") + [lua("return trtsnap()", "Herod's position inside the whirl, before One steps off")]
    a += [A({"step_back": 20}, "One steps 20 yd off inside the root: beyond melee range + 10 yd, so the Charge fires when the root ends (`he:217-228`)")]
    a += gps_unit("g2") + [lua("return trtmoved('herod', 1)", "the two positions inside the 11 s root: the distance between them"),
                          lua("return trtbuffs()", "recorded: the buffs One carries")]
    a += at("trtW", 19, "we")
    c = [E("start 8989 by 3975", after="wh0", before="we", mn=1, premise=True, quote="Herod whirls in this step; otherwise cannot judge"),
         E("start 8989 by 3975", after="wh0", before="we", mn=1,
           quote="HE6: Whirlwind 8989 at 10-20 s (`he:67`, `he:240-252` / `ar:112`, `ar:178`)"),
         chat("Blades of Light!", "wh0", "HE6: and the yell once (`he:67` -1189001 / `ar:180`)", before="we"),
         E("herod moved=", "lua", after="g1", before="we", mn=1, premise=True, quote="both `.gps` reads at Herod came; otherwise cannot judge"),
         E("herod moved=no", "lua", after="g1", before="we", mn=1,
           quote="HE7: rooted for the 11 s of the whirl: Herod stands still while One steps 20 yd off (`he:191-203` unit state ROOT / `ar:179`, "
                 "D5): two `.gps` reads of him differ by less than 1 yd"),
         F("start 15496 by 3975", after="wh0", anchor="start 8989 by 3975", plus=0, within=10.5,
           quote="HE7: no Cleave inside the whirl's 11 s: the update returns (`he:191-203` / `ar:181-182`)"),
         E("start 8260 by 3975", after="w", before="we", mn=1,
           quote="HE4: Rushing Charge at a victim beyond melee range + 10 yd (`he:65`, `he:217-228` / `ar:115`, D11): One 20 yd off, the root ends "
                 "(w+11), Herod charges")]
    st_wh = Step("Whirl", "Herod whirls: rooted, no Cleave; One steps 20 yd off and he charges when the root ends", a, c)

    # ---- Cleave (HE5), on the open floor
    # Round 6 (SHEET 9.10): the whirl came at a+10.5 (23:30:35.308), before the Cleave's 12 s, and froze its timer; the charge then
    # brought Herod to One where the 20 yd step-back had left him, at the foot of the lever's ramp (blocked after 11.8 yd; Herod's run
    # ended at 1965.1 -446.0 z 7.2, 1.4 yd from One, his floor is z 6.26, the ramp above is z 12). There neither swung for 23 s
    # (`melee by 3975` 23:30:46.957, then none to 23:31:09.988, One's hold blocked at 1.4 yd), so the Cleave, which needs his victim in
    # reach (`he:231-237`, DoCastSpellIfCan, the timer kept until CAST_OK), waited to the Room step's walk. Round 5 (i2) had the same
    # 23 s gap after its charge and was green only because its Cleave came at a+12, before its whirl (a+14.7). So HE5 is read in its own
    # step: One walks back to Herod's spawn on the flat floor, Herod follows, and the overdue or next Cleave comes there.
    a = [mark("cl0"), walk_to(1965.09, -431.61, "back to Herod's spawn on the flat floor: off the ramp's foot the charge left One at"),
         w(1)] + rejoin(HEROD) + [wait_for("wire", "start 15496 by 3975", 25, after="cl0"), w(1), mark("cle"), MELEE_OFF]
    c = [E("melee by 3975 on ", after="cl0", before="cle", mn=1, premise=True,
           quote="Herod swings at One again on the floor (the Cleave needs his victim in reach); otherwise cannot judge"),
         E("start 15496 by 3975", after="cl0", before="cle", mn=1,
           quote="HE5: Cleave 15496 at 12 s, every 12 s (`he:66`, `he:231-237` / `ar:116`, `ar:190`): the timer is kept until a cast lands, "
                 "and the whirl's root freezes it, so after the whirl it is due within 12 s of One being in reach again: at least one cast "
                 "within 25 s of the walk back (SHEET 9.10)")]
    st_cl = Step("Cleave", "One walks back to Herod's spawn on the flat floor and holds melee: Cleave", a, c)

    # ---- Frenzy (HE8)
    a = [mark("fr0")] + rejoin(HEROD) + hp_push(HEROD, 45, "h0", "h") + [w(14), mark("he"), MELEE_OFF]
    c = [E("start 8269 by 3975", after="h0", before="he", mn=1, mx=1,
           quote="HE8: Frenzy 8269 once at half health (`he:206-214` / `ar:114`, `ar:186-188`, D1: a GM push to 45 %)"),
         chat("becomes enraged", "h0", "HE8: and its emote once (`he:206-214` EMOTE_ENRAGE -1189004, `he:15` / `ar:186`)", before="he"),
         chat("Light, give me strength!", "h0", "HE8: and its yell once (`he:206-214` SAY_ENRAGE -1189002 / `ar:187`)", before="he")]
    st_fr = Step("Frenzy", "A GM push takes Herod to 45 %: Frenzy once, the emote and the yell", a, c)

    # ---- Room (HE10)
    a = [mark("rm0")] + lever_walk("lv")
    a += [mark("l1"), use_object(HE_LEVER, "FALLBACK, a GM use: the lever has GO_FLAG_IN_USE, a click is not the verb"), w(2)]
    a += door_read(HE_DOOR, "dg1")
    a += [mark("r"), walk_to(1925.0, -431.65, "out through the open door, 40 yd from the room's center (1965.09 -431.61)"), w(14), mark("re")]
    c = [door_check("dg1", 0, "LV1: the lever opens Herod's Door (32250): GO State 0; otherwise One cannot leave the room", premise=True),
         E(att(4295), after="r", before="re", mn=4, per_caster=True,
           quote="HE10: out of his room (more than 32 yd from the center, checked every 500 ms) his four summoned myrmidons join his victim "
                 "(`he:181-189`, `he:108-123` / `ar:110`, `ar:176-177` map event 397501 + `ar:179` attack, D4): an `attack start` by four distinct "
                 "myrmidons (4295, per caster: the first guid; round 1's per unit keyed on the victim, One, and counted 1) r..r+14. The hall's "
                 "standing myrmidons died in the Setup's trash clear (SHEET 9.7), so the four are the summoned ones; round 1 (SHEET 9.4) had the "
                 "four summoned ones in one packet and struck SM2 item 3"),
         no_trash("herod", "r", "re", (4295,))]
    st_rm = Step("Room", "One opens the door with the lever and leads Herod 40 yd from the room's center: the myrmidons join", a, c)

    # ---- Reset (HE11)
    a = [say(".god off", "FALLBACK, the wipe: One is under .god and nothing could kill him, the evade is his own death"), w(1), SELF_PICK, w(0.5),
         mark("e"), say(".die", "FALLBACK, the wipe: One dies (marked)"), w(1.5),
         lua("return 'dead=' .. (UnitIsDead('player') and 'yes' or 'no')", "One is dead"), w(8), mark("ee"),
         SELF_PICK, say(".revive", "FALLBACK, after the wipe: One is up again"), w(2), say(".god on"), w(1)]
    c = [E("dead=yes", "lua", after="e", before="ee", mn=1, premise=True, quote="One died (the evade needs it); otherwise cannot judge"),
         E("gone 4295", after="e", before="ee", mn=4, per_unit=True,
           quote="HE11: at the evade the summoned myrmidons despawn (`he:138-158` / `ar:118`, `ar:192-195`): four myrmidons gone e..e+9")]
    st_re = Step("Reset", "One dies (a wipe): Herod evades and his four myrmidons despawn", a, c)

    hd = ("Measures W2 (at Herod; W3 is recorded by the same reply), HE1-HE8, HE10, HE11, LV1 (the door read). Herod's Door is shut at the start "
          "and the Setup hops One into the room (nothing else gets in); the lever opens it for the Room step (One walks up the trainees' "
          "ramp to it, SHEET 9.4). Expected reds: none on either world (round 1 struck SM2 item 3: the four summoned myrmidons attacked, "
          "HE10 is per caster now). The Cleave is read in its own step after the whirl, back on the flat floor: the charge leaves One at the "
          "ramp's foot, where neither swings (9.10); the Frenzy window is 14 s because the whirl freezes the timers (9.2).")
    add("sm-herod", "Herod", "Scarlet Monastery: Herod -- myrmidons, Charge, Cleave, Whirlwind, Frenzy, room, reset (HE1-HE8, HE10, HE11)",
        finish(setup, [st_pu, st_wh, st_cl, st_fr, st_rm, st_re]), 255 + clear_est("herod"), "both", [hd],
        trash_why=trash_why("herod", "; his four summoned myrmidons (4295, HE1, HE10) are the card's own"))


def card_herod_death():
    setup = herod_setup("Setup: a new Armory instance, the hall's trash clear (SHEET 9.7), in Herod's room, the world proof, Herod's Door read shut", door=True)
    st_pu = pull_step(HEROD, 3975, 4, [
        E("seen 4295 hp", after="p", before="pe", mn=4, mx=4, per_unit=True,
          quote="HE1: four summoned Scarlet Myrmidons come into sight at the pull (`he:73-78` / `ar:109`, `ar:169-173`)")],
        "Herod is pulled as a player: four myrmidons", trash="herod", drop=(4295,))

    a = rejoin(HEROD) + [mark("d")] + kill_named(HEROD, 3975, hold=3) + door_read(HE_DOOR, "dg1") + [w(5), mark("de"), MELEE_OFF]
    c = [E("hp- 3975 0/", after="d", before="de", mn=1, premise=True, quote="the gated GM kill landed (FALLBACK); otherwise cannot judge"),
         E("gone 4295", after="d", before="de", mn=4, per_unit=True,
           quote="HE12: at his death the summoned myrmidons despawn (`he:160-163` / `ar:119`, `ar:196`, `ar:234`): four gone d..d+13"),
         E("seen 6575 hp", after="d", before="de", mn=20, mx=20, per_unit=True,
           quote="HE13: at his death 20 Scarlet Trainees appear at 1939.18 -431.58 (`he:164-168` / `ar:197-216`)"),
         chat("The master has fallen! Avenge him my brethren!", "d", "HE15: the first trainee's line once (`he:85-93` -1189022 / `ar:235`)", before="de"),
         door_check("dg1", 0, "HE14: at his death Herod's Door (32250) is opened (`he:169-172` / `ar:217`): GO State 0")]
    st_de = Step("Death", "Herod dies to a gated GM kill: the myrmidons go, 20 trainees come, the door opens", a, c)

    a = [mark("tr0"), w(24), mark("tre")]
    c = [E(att(6575), after="tr0", before="tre", mn=5, per_caster=True,
           quote="HE16: the trainees run down their flank into the room (`he:94-100`, `he:263-359` / `ar:120-121`, `ar:218-241`, D6): at least five "
                 "distinct trainees (6575, per caster: the first guid; round 1's per unit keyed on the victim, One) start an attack on One, who "
                 "stands at Herod's spot, in 24 s")]
    st_tr = Step("Trainees", "The trainees reach One at Herod's spot", a, c)

    a = [mark("lv0")] + lever_walk("lv")
    a += [mark("l1"), use_object(HE_LEVER, "FALLBACK, a GM use: the lever has GO_FLAG_IN_USE"), w(2)] + door_read(HE_DOOR, "dg2")
    a += [mark("l2"), use_object(HE_LEVER, "and again"), w(2)] + door_read(HE_DOOR, "dg3") + [w(1)]
    c = [door_check("dg2", 1, "LV1: the lever toggles Herod's Door within 40 yd (`he:370-389` / `ar:249-250`, X1): the open door is shut, GO State 1"),
         door_check("dg3", 0, "LV1: and again: open, GO State 0")]
    st_lv = Step("Lever", "One uses the lever twice: the door shuts, then opens", a, c)

    hd = ("Measures W2 (at Herod; W3 is recorded by the same reply), HE1, HE12-HE16, LV1, X1. One fights nothing after the kill: the trainees "
          "come to him and he stands (god). Expected reds: none on either world. The kill is read GM-off (a GM sees the dead). The lever "
          "is a GM `use` (it has GO_FLAG_IN_USE).")
    add("sm-herod-death", "Herod", "Scarlet Monastery: Herod's death -- myrmidons go, 20 trainees, door, lever (HE1, HE12-HE16, LV1)",
        finish(setup, [st_pu, st_de, st_tr, st_lv]), 190 + clear_est("herod"), "both", [hd],
        trash_why=trash_why("herod", "; his four summoned myrmidons (4295) and the 20 trainees (6575) are the card's own"))


# ---------------------------------------------------------------- Doan, Loksey, Thalnos, Vishas
def card_doan():
    setup = boss_setup("Setup: a new Library instance, the trash clear (SHEET 9.7), a walk to Arcanist Doan, the world proof (W2 at Doan)", "library",
                       (40124, 6487, DOAN, 148.32, -428.69, 18.49), cls("boss_arcanist_doanAI"), tol=12, clear="doan")
    st_pu = pull_step(DOAN, 6487, 18, [
        chat("You will not defile these mysteries!", "p", "DO1: the pull line once (`doan:64-67` -1189019 / `ar:95`, `ar:148`)", before="pe"),
        T(att(6487), "start 9433 by 6487", 2, 3, "DO2: Arcane Explosion 9433 at 3 s (`doan:59`, `doan:114-119` / `ar:99`, `ar:155`), in a+2..a+5"),
        T(att(6487), "start 9433 by 6487", 10, 3, "DO2: and every 8 s: the next in a+10..a+13"),
        T(att(6487), "start 8988 by 6487", 14, 3, "DO3: Silence 8988 at 15 s (`doan:58`, `doan:106-111` / `ar:98`, `ar:154`), in a+14..a+17")],
        "Doan is pulled as a player: the yell, Arcane Explosion at 3 s and every 8 s, Silence at 15 s", trash="doan")

    a = [mark("bu0")] + rejoin(DOAN) + hp_push(DOAN, 45, "h0", "h") + [
        wait_for("wire", "aura- 6487 9438", 25, after="h0"), mark("ax"), w(10), mark("be"), MELEE_OFF]
    c = [E("aura- 6487 9438", after="h0", before="be", mn=1, premise=True, quote="the bubble ran out in this step; otherwise cannot judge"),
         chat("Burn in righteous fire!", "h0", "DO5: at half health, once: the yell (`doan:84-95` -1189020 / `ar:96`, `ar:149-152`, D1: a push to 45 %)", within=8),
         E("aura+ 6487 9438", after="h0", within=8, mn=1, mx=1,
           quote="DO5: and Arcane Bubble 9438 on himself once (`doan:84-95` / `ar:149-152`)"),
         E("start 9435 by 6487", after="h0", within=13, mn=1,
           quote="DO6: Detonation 9435 on the update after the bubble (`doan:74-78` / `ar:101`, `ar:158`; a15's window)"),
         F("start 8988 by 6487", after="h0", anchor="aura+ 6487 9438", plus=0, within=7,
           quote="DO7: his timers are held while 9438 is on him (`doan:80-81` / `ar:97-99`, `ar:152`): no Silence"),
         F("start 9433 by 6487", after="h0", anchor="aura+ 6487 9438", plus=0, within=7,
           quote="DO7: and no Arcane Explosion in the bubble"),
         E("start 9433 by 6487", after="h0", anchor="aura- 6487 9438", plus=0, within=9.5, mn=1,
           quote="DO9: the timers go on after the bubble (`doan:80-81` / `ar:100`, `ar:156-157`): Arcane Explosion within 9.5 s of the bubble's end")]
    st_bu = Step("Bubble", "A GM push takes Doan to 45 %: the yell, the bubble, Detonation, no timers in the bubble, Arcane Explosion after it", a, c)

    st_ou = out_step(DOAN, 6487, "Doan dies to a gated GM kill (the plain form: the bubble is gone, the form passes anything)", plain=True)
    hd = ("Measures W2 (at Doan; W3 is recorded by the same reply), DO1-DO3, DO5-DO7, DO9. Not read: DO4 (needs a second attacker), DO8 (the "
          "melee-only read needs the wire's `in` tag). The 'After' step of the plan is folded into Bubble: the bubble's end is the anchor of "
          "DO9 and a window cannot cross a step. Expected reds: none on either world. Doan patrols (the lab’s answer 4.1: movement_type 2 on every world): "
          "the walk to his spawn is GM-on, a marked hop to his live spot follows if he is not within 12 yd, and the pull's GM hit is the "
          "fallback if the walk-in does not pull him.")
    add("sm-doan", "Doan", "Scarlet Monastery: Arcanist Doan -- Explosion, Silence, the half-health bubble, Detonation (DO1-DO3, DO5-DO7, DO9)",
        finish(setup, [st_pu, st_bu, st_ou]), 200 + clear_est("doan"), "both", [hd], trash_why=trash_why("doan"))


def card_loksey():
    setup = boss_setup("Setup: a new Library instance, the trash clear (SHEET 9.7), a walk to Houndmaster Loksey, the world proof (W2 at Loksey)", "library",
                       (40088, 3974, LOKSEY, 119.94, -260.87, 18.63), cls("boss_houndmaster_lokseyAI"), tol=12, clear="loksey")
    st_pu = pull_step(LOKSEY, 3974, 44, [
        chat("Release the hounds!", "p", "LK1: the pull line once (`lok:51-53` -1189021 / `ar:80`, `ar:132`)", before="pe"),
        T(att(3974), "start 17164 by 3974", 0, 2.5, "LK2: Summon Scarlet Hound 17164 at the pull (`lok:54` / `ar:133`), in a..a+2.5: its cast "
          "start, or the hound itself in the same window (`any`: the sm-rows package casts 17164 triggered, which sends no SPELL_START, "
          "SHEET 9.10). Expected red on a C++ world until SM2 item 10 is fixed (SHEET 9.5): 17164 carries SPELL_ATTR_CANT_USED_IN_COMBAT "
          "(attributes 0x10010000) and Aggro casts it once Loksey is in combat, so CheckCast refuses it (`Spell.cpp:5617-5621`, "
          "SPELL_FAILED_AFFECTING_COMBAT, no console line): neither line comes", any_=["seen 10979 hp"]),
        T(att(3974), "seen 10979 hp", 0, 4, "LK2: and a new Scarlet Hound (10979: spell 17164 is effect 56 SUMMON_WILD, misc 10979, the lab’s answer 6) "
          "comes into sight in a..a+4 (the evidence on either world: the module's cast and the rows' triggered cast summon the same hound)"),
        T(att(3974), "melee by 10979 on player", 0, 6,
          "LK2: and the hound attacks One in a..a+6 (a summon of a creature in combat joins its fight; the hound is a pet that "
          "attacks in the tick it is created, before the client has it, so the wire may have no attack start: its swing or its "
          "target is the evidence -- i3-20261103-015543)",
          any_=[att(10979), "target 10979 -> player"]),
        T(att(3974), "start 6742 by 3974", 19, 3.5, "LK3: Bloodlust 6742 at 20 s (`lok:48`, `lok:57-66` / `ar:81`, `ar:134`), in a+19..a+22.5 "
          "(anchored on the wire's pull: round 1's clock marks came ~2 s late, SHEET 9.4)"),
        T(att(3974), "start 6742 by 3974", 39, 3.5, "LK3: and every 20 s: again in a+39..a+42.5")],
        "Loksey is pulled as a player and fights One 44 s: the yell, the hound, Bloodlust at 20 s and 20 s later", trash="loksey")
    st_ou = out_step(LOKSEY, 3974, "Loksey dies to a gated GM kill")
    hd = ("Measures W2 (at Loksey; W3 is recorded by the same reply), LK1-LK3. Expected reds: Pull's LK2 (its three clauses) on a C++ "
          "world, SM2 item 10 (SHEET 9.5): Summon Scarlet Hound 17164 is a non-combat spell (attributes 0x10010000, "
          "SPELL_ATTR_CANT_USED_IN_COMBAT) cast from Aggro, when Loksey is already in combat, so `Spell.cpp:5617-5621` refuses it silently. "
          "On a rows world with the sm-rows package (trt fb3b82b0) the aggro cast is triggered, which passes the check and sends no "
          "SPELL_START: LK2 reads the hound (seen, attacking) and passes on either evidence (SHEET 9.10). The hound's entry (10979) "
          "is the summon spell's own (17164: effect 56, misc 10979; the lab’s answer 6). Bloodlust's windows are in the Pull step, anchored on "
          "the wire's pull (a window cannot cross a step).")
    add("sm-loksey", "Loksey", "Scarlet Monastery: Houndmaster Loksey -- the hounds, Bloodlust twice (LK1-LK3)",
        finish(setup, [st_pu, st_ou]), 130 + clear_est("loksey"), "both", [hd],
        trash_why=trash_why("loksey", "; his three Tracking Hounds beside him (40089-40091) are trash no clause reads, the summoned hound (10979, LK2) is the card's own"))


def card_thalnos():
    setup = boss_setup("Setup: a new Graveyard instance, the trash clear (SHEET 9.7), a walk to Bloodmage Thalnos, the world proof (W2 at Thalnos)", "graveyard",
                       (39934, 4543, THALNOS, 1820.34, 1416.71, -7.92), cls("boss_bloodmage_thalnosAI"), tol=12, clear="thalnos")
    st_pu = pull_step(THALNOS, 4543, 44, [
        chat("We hunger for vengeance.", "p", "TH1: the pull line once (`th:64-67` -1189016 / `ar:88`, `ar:141`)", before="pe"),
        T(att(4543), "start 1106 by 4543", 1, 3, "TH2: Shadow Bolt 1106 at 2 s (`th:59`, `th:110-115` / `ar:94`, `ar:147`), in a+1..a+4"),
        T(att(4543), "start 1106 by 4543", 6, 24, "TH2: Shadow Bolt every 2 s: at least five casts in a+6..a+30 (`th:110-115` / `ar:147`; round 1: "
          "one every 4 s, a 3 s cast and the timer reset on the refusal)", mn=5),
        T(att(4543), "start 8814 by 4543", 7, 33, "TH3: Flame Spike 8814 at 8 s, then every 30 s (`th:60`, `th:94-99` / `ar:92`, `ar:145`): one "
          "cast in a+7..a+40 (two chances). Expected red on both worlds: round 1 (SHEET 9.4) proved SM2 item 5, both chances fell inside a "
          "Shadow Bolt cast and were lost; the rows copy the refusal"),
        T(att(4543), "start 8053 by 4543", 9, 21, "TH4: Flame Shock 8053 at 10 s, then every 10-15 s (`th:58`, `th:86-91` / `ar:91`, `ar:144`): one "
          "cast in a+9..a+30 (anchored on the wire's pull: round 1's clock mark came 0.7 s after the cast at a+9.99)")],
        "Thalnos is pulled as a player and fights One 44 s: the yell, Shadow Bolt, Flame Shock, Flame Spike (Fire Nova at 40 s is "
        "played through, not asserted)", trash="thalnos")
    a = [mark("lo0")] + rejoin(THALNOS) + hp_push(THALNOS, 30, "h0", "h") + [w(5), mark("he"), MELEE_OFF]
    c = [chat("No rest, for the angry dead.", "h0", "TH6: at 35 %, once: the line (`th:80-84` -1189017 / `ar:90`, `ar:143`, D1: a GM push to 30 %)", before="he")]
    st_lo = Step("Low", "A GM push takes Thalnos to 30 %: the line once", a, c)
    st_ou = out_step(THALNOS, 4543, "Thalnos dies to a gated GM kill")
    hd = ("Measures W2 (at Thalnos; W3 is recorded by the same reply), TH1-TH4, TH6. TH5 (Fire Nova at 40 s) is played through and not "
          "asserted: round 1 had it at a+40.0, in a gap between two Bolt casts, which SM2 item 5 makes luck, not a rule. The timers' "
          "windows are in the Pull step, anchored on the wire's pull (round 1's clock marks came late, SHEET 9.4). Expected reds: Pull's TH3 "
          "on both worlds (Flame Spike lost to the Bolt, SM2 item 5, proven on C++ in round 1; the rows copy the refusal).")
    add("sm-thalnos", "Thalnos", "Scarlet Monastery: Bloodmage Thalnos -- Shadow Bolt, Flame Shock, Flame Spike, the 35 % line (TH1-TH4, TH6)",
        finish(setup, [st_pu, st_lo, st_ou]), 200 + clear_est("thalnos"), "both", [hd],
        trash_why=trash_why("thalnos", "; the rare point 18907 is one hop (one of 6426 / 6488 / 6489 / 6490 stands there)"))


def card_vishas():
    setup = boss_setup("Setup: a new Graveyard instance, the trash clear (SHEET 9.7), a walk to Interrogator Vishas, the world proof (W2 at Vishas)", "graveyard",
                       (27443, 3983, VISHAS, 1786.55, 1124.44, 7.57), cls("boss_interrogator_vishasAI"), tol=12,
                       seen=[(3981, "Vorrel Sengutz (3981, guid 39850)")], clear="vishas")
    st_pu = pull_step(VISHAS, 3983, 26, [
        chat("Tell me... tell me everything!", "p", "VI1: the pull line once (`vis:63-66` -1189011 / `ar:82`, `ar:135`)", before="pe"),
        T(att(3983), "start 2767 by 3983", 4, 3.5, "VI2: Shadow Word: Pain 2767 at 5 s (`vis:60`, `vis:101-106` / `ar:86`, `ar:139`), in a+4..a+7.5"),
        T(att(3983), "start 2767 by 3983", 8, 16, "VI2: and again 5-15 s later: a second cast in a+8..a+24"),
        E("start 2767 by 3983", after="p", before="pe", mn=2, quote="VI2: at least two casts in the first 26 s")],
        "Vishas is pulled as a player: the yell and Shadow Word: Pain at 5 s, then every 5-15 s", trash="vishas")
    a = [mark("s60")] + rejoin(VISHAS) + hp_push(VISHAS, 55, "h0", "h") + [w(5), mark("he"), MELEE_OFF]
    c = [chat("Naughty secrets!", "h0", "VI3: at 60 %, once: the line (`vis:89-93` -1189012 / `ar:84`, `ar:137`, D1: a GM push to 55 %)", before="he")]
    st_60 = Step("Sixty", "A GM push takes Vishas to 55 %: the line once", a, c)
    a = [mark("s30")] + rejoin(VISHAS) + hp_push(VISHAS, 25, "k0", "k") + [w(5), mark("ke"), MELEE_OFF]
    c = [chat("I'll rip the secrets from your flesh!", "k0", "VI4: at 30 %, once: the line (`vis:95-99` -1189013 / `ar:85`, `ar:138`, D1: a push to 25 %)", before="ke")]
    st_30 = Step("Thirty", "A GM push takes Vishas to 25 %: the line once", a, c)
    # Round 2 (SHEET 9.5): Vorrel was 160.3 yd from One at the kill (trt.log's by-name read), on his leftover path (the lab’s answer 6b READ 4:
    # ten points from 1797.67 1214.44 to 1797.71 1383.37, i1 i2 w2; none on i3 w1, where he stands beside Vishas).
    # Round 3 (SHEET 9.6): the walk to him failed: he was spawned (wire `seen 3981 hp 172/172 at 1786.2 1119.5`, guid 39850), but the
    # 8 yd legs never closed on a unit walking a 10-point path (162, 224, 108 yd) and the 90 s loop ran out: 'vorrel near=no'. The C++
    # (`vis:73-81`) needs no distance: at Vishas' death it says the line through the instance's DATA_VORREL, the last entry-3981
    # creature added to the map (`inst:135`, a summon too); One must only be inside the say's range. So: if Vorrel is within 30 yd he is
    # used; otherwise a GM `.npc summon 3981` at One's spot (FALLBACK, setup: the instance takes the summon as its Vorrel) stands in.
    # On a rows world he stands 5 yd from Vishas' spawn and no summon is made.
    vorrel = [mark("vr0"), lua("ClearTarget() return 'clear'"), pick(VORREL, every=0.5, mx=8),
              lua("if UnitName('target') == 'Vorrel Sengutz' and CheckInteractDistance('target', 4) then return 'vorrel=here' end "
                  "SendChatMessage('.npc summon 3981', 'SAY') return 'vorrel=summoned'",
                  "FALLBACK, setup: Vorrel out of 30 yd (his C++ path) is summoned at One's spot; the instance's OnCreatureCreate makes him "
                  "DATA_VORREL (`inst:135`)"), w(3),
              lua("ClearTarget() return 'clear'"), pick(VORREL, every=0.5, mx=8), mark("vr"),
              lua("if UnitName('target') ~= 'Vorrel Sengutz' then return 'vorrel near=none' end "
                  "return 'vorrel near=' .. (CheckInteractDistance('target', 4) and 'yes' or 'no')",
                  "Vorrel within 30 yd of One (CheckInteractDistance 4; TargetByName takes the nearest of the name): his say reaches One"),
              w(0.5)]
    st_de = out_step(VISHAS, 3983, "Vishas dies to a gated GM kill: Vorrel speaks", pre=vorrel,
                     checks=[E("vorrel near=yes", "lua", after="vr", within=3, mn=1, premise=True,
                               quote="Vorrel Sengutz stands within 30 yd of One before the kill (his line is a say, type 0, the lab’s answer 7.1); "
                                     "otherwise cannot judge. On a C++ world he walks a 10-point creature_movement path (the lab’s answer 4.1: "
                                     "movement_type 2, a leftover the rows package deletes, `as_rows:73`, `as_rows:408`), so a GM summon "
                                     "stands in (FALLBACK, setup)"),
                             chat("Vorrel Sengutz says:", "d", "VI6: at his death Vorrel Sengutz says it once (`vis:73-81`, `inst:125-145` / "
                                  "`ar:87`, `ar:140`, D18): 'The monster got what he deserved.' The match is the speaker: the line is "
                                  "Orcish (script_texts -1189015 language 1) and One reads only Common, so the client garbles it "
                                  "('Vorrel Sengutz says: [Orcish] ...') unless GM is on", before="de")])
    hd = ("Measures W2 (at Vishas; W3 is recorded by the same reply), VI1-VI4, VI6. Expected reds: none on either world. VI6 rests on a "
          "premise that Vorrel stands within 30 yd at the kill: on a C++ world he walks a leftover 10-point path (the lab’s answer 4.1 and 6b "
          "READ 4), 90 to 260 yd from Vishas. Rounds 1-3 on C++ (SHEET 9.4-9.6): 'vorrel near=no' at the kill (160.3 yd; round 3's walk "
          "to him never closed). Round 4: Vorrel out of 30 yd is replaced by a GM `.npc summon 3981` at One's spot (FALLBACK, setup); the "
          "C++ only needs a living entry-3981 Vorrel in the instance (DATA_VORREL) and One in say range. On a rows world he stands beside "
          "Vishas' spawn (1786.22 1119.48) and no summon is made. VI6 matches the speaker (the line is Orcish). Not read: VI5 (the kill "
          "line needs One's death).")
    add("sm-vishas", "Vishas", "Scarlet Monastery: Interrogator Vishas -- Shadow Word: Pain, the 60 % and 30 % lines, Vorrel's line (VI1-VI4, VI6)",
        finish(setup, [st_pu, st_60, st_30, st_de]), 260 + clear_est("vishas"), "both", [hd],
        trash_why=trash_why("vishas", "; Vorrel Sengutz (3981, VI6) and the Suffering Victims (6547, civilians) are left"))



# ---------------------------------------------------------------- Scorn
def card_scorn():
    acts, chk = head(40)
    a2, c2 = enter_wing("graveyard")
    acts += a2
    chk += c2
    a5, c5 = trash_clear("scorn")
    acts += a5
    chk += c5
    acts += go_to("b", 1797.17, 1308.18, ".go xyz 1797.17 1308.18 18.67 189", 12, "Scorn's spawn point (1797.17 1308.18)", z=18.67)
    acts += [mark("sm0"), say(".npc summon 14693", "FALLBACK, setup: Scorn's spawn is held by game event 81 and never active (SC7); the summon stands where One stands, his own point"),
             w(4)]
    a3, c3 = proof(SCORN, 14693, cls("boss_scornAI"))
    acts += a3
    chk += c3
    chk.append(E("seen 14693 hp", after="sm0", before="su", mn=1,
                 quote="SC7 / T5: Scorn's spawn is held by game event 81, never active: after the GM summon he is in sight (`seen 14693`)"))
    acts += back_off(SCORN)
    setup = setup_step("Setup: a new Graveyard instance, the trash clear (SHEET 9.7), a walk to Scorn's point, the summon (SC7), the world proof (W2 at Scorn)", acts, chk)

    clear = lua("trtGX = nil return 'gps cleared'")
    a = [mark("rd0"), pick(SCORN, every=0.5, mx=16), clear] + gps_unit("r1") + [lua("return trtsnap()", "Scorn's first position"), w(8), clear]
    a += gps_unit("r2") + [lua("return trtmoved('scorn', 8)", "the second position, 10 s later: the distance"), lua("return trtsnap()"), w(8), clear]
    a += gps_unit("r3") + [lua("return trtmoved('scorn', 8)", "the third position, 10 s later: the distance"), w(1), mark("rd1")]
    c = [E("X: ", "chat", after="r1", before="rd1", mn=3, premise=True, quote="all three `.gps` replies came; otherwise cannot judge"),
         E("scorn moved=yes", "lua", after="r1", before="rd1", mn=1,
           quote="SC1: his round: ten points, the next one on each arrival (`sc:40-52`, `sc:76-88` / `ar:126`, `ar:226-227`; ar15's): of the two "
                 "pairs of `.gps` reads 10 s apart at least one differs by more than 8 yd (one pair, not both: the round turns back at its "
                 "fifth point, `sc:44-46`, and a pair spanning the turn can lie closer)")]
    st_rd = Step("Round", "Scorn walks his round: of three positions 10 s apart, a pair differs by more than 8 yd", a, c)

    st_fi = pull_step(SCORN, 14693, 53, [
        T(att(14693), "start 22643 by 14693", 29, 3, "SC3: Frostbolt Volley 22643 at 30 s (`sc:71`, `sc:102-107` / `ar:123`, `ar:223`), in a+29..a+32"),
        T(att(14693), "start 28873 by 14693", 44, 3, "SC2: Lich Slap 28873 at 45 s (`sc:70`, `sc:94-99` / `ar:122`, `ar:222`), in a+44..a+47")],
        "Scorn is pulled as a player and fights One 53 s: Frostbolt Volley, Lich Slap (Mind Flay and Frost Nova are in the wire log, not asserted: SC4, SC5)", step="Fight", trash="scorn")

    a = [say(".god off", "FALLBACK, the wipe: the evade is One's own death"), w(1), SELF_PICK, w(0.5), mark("e"), stamp("trtE"),
         say(".die", "FALLBACK, the wipe: One dies (marked)"), w(1.5), lua("return 'dead=' .. (UnitIsDead('player') and 'yes' or 'no')"), w(7),
         SELF_PICK, say(".revive", "FALLBACK, after the wipe: One is up again"), w(2), say(".god on"), w(1), say(".gm on", "out of his sight again: the read is of his round"), w(1),
         pick(SCORN, every=0.5, mx=20), clear]
    a += at("trtE", 20, "q1") + gps_unit("q1g") + [lua("return trtsnap()")] + at("trtE", 30, "q2") + [clear] + gps_unit("q2g") + [
        lua("return trtmoved('scorn3', 8)", "the two positions 10 s apart, 20 and 30 s after the evade"), w(1), mark("sre")]
    c = [E("dead=yes", "lua", after="e", before="sre", mn=1, premise=True, quote="One died (the evade needs it); otherwise cannot judge"),
         E("scorn3 moved=yes", "lua", after="q1", before="sre", mn=1,
           quote="SC6: after an evade he goes back to his round (`sc:68-75` / `ar:226-227`, D9: home first on the rows): two `.gps` reads e+20 and e+30 differ by more than 8 yd")]
    st_re = Step("Reset", "One dies (a wipe): Scorn evades and goes back to his round", a, c)
    st_ou = out_step(SCORN, 14693, "GM off, One walks back to Scorn on his round (the hold, into reach) and he dies to a gated GM kill "
                     "(the plain form)", plain=True, walk_in=True, pre=GM_OFF)

    hd = ("Measures W2 (at Scorn; W3 is recorded by the same reply), SC1-SC3, SC6, SC7, T5. SC4 / SC5 (Mind Flay, Frost Nova in the Volley's "
          "second) are played through and not asserted (D10; round 1 on C++, SHEET 9.4: no Mind Flay 17313 in 53 s, Frost Nova 29849 lost at "
          "a+30 beside the Volley and cast at a+45 beside Lich Slap: SM2 item 4 holds). The pull and the kill come in reach: the hold walks "
          "One in before the swing and before the kill (round 1: a swing at 96 yd refused `range`, a kill at 110 yd lost to a tab onto the trash). Expected reds: none on either world. Scorn "
          "has no spawn (game event 81): the Setup summons him at his own point with `.npc summon 14693` (Commands.cpp:10567-10580: a "
          "TEMPSUMMON_DEAD_DESPAWN summon, it stays until killed). C++: the AI's Reset sends him to his hardcoded round (`sc:40-52`). Rows: a "
          "summon runs its SPAWNED rules as it enters the map (CreatureEventAI.cpp:116-128), so 1469305 starts the template path (the lab’s answer 10).")
    add("sm-scorn", "Scorn", "Scarlet Monastery: Scorn -- the round, Lich Slap, Frostbolt Volley, the reset (SC1-SC3, SC6, SC7)",
        finish(setup, [st_rd, st_fi, st_re, st_ou]), 240 + clear_est("scorn"), "both", [hd],
        trash_why=trash_why("scorn", "; six rare points (pools 18901-18905, 18907) are one hop each"))


# ---------------------------------------------------------------- Fairbanks
def card_fairbanks():
    acts, chk = head(40)
    a2, c2 = enter_wing("cathedral")
    acts += a2
    chk += c2
    a3, c3 = chapel_door("f")
    acts += a3
    chk += c3
    acts += go_to("t", 1165.5, 1348.5, ".go object 11894", 7, "the Torch (11894 at 1169.03 1345.63; 5 yd) by Fairbanks' room")
    # Round 2 (SHEET 9.5): the Torch's use is itself a 5 s cast (6477): the door moved at tc+5.07 (`go~ 97700 state 1 -> 0`) and the
    # `.gobject info` at tc+3 read it shut. The wire's state change is the clause, the wait covers the cast.
    acts += list(GM_OFF) + [mark("tc"), click_object(11894, "the Torch opens the Secret Door (11876): a player's click"), w(7)] + gm_on()
    chk.append(E("go~ 97700 state 1 -> 0", after="tc", within=9, mn=1,
                 quote="X2: the Torch (11894) opens the Secret Door (11876, entry 97700) when its 5 s use (6477) ends: the wire's state change in tc..tc+9"))
    # SHEET 9.7: the trash clear once both doors are open (no hop passes a shut door), then the walk to his room
    a5, c5 = trash_clear("fairbanks")
    acts += a5
    chk += c5
    acts += go_to("f", 1158.86, 1354.27, ".go creature 40039", 12, "Fairbanks' room (guid 40039)")
    a4, c4 = proof(FAIRBANKS, 4542, cls("boss_high_inquisitor_fairbanksAI"))
    acts += a4
    chk += c4
    acts += back_off(FAIRBANKS)
    acts += [SELF_PICK, w(0.5), mark("bf"), say(".cast 1243 triggered", "FALLBACK, setup: a magic buff on One (Power Word: Fortitude 1243; its dispel type Magic is not read yet, SHEET 9.3): the Dispel needs one to take"), w(3),
             lua("for i = 1, 16 do local t = UnitBuff('player', i) if t and string.find(t, 'WordFortitude') then return 'magicbuff=yes' end end return 'magicbuff=no'",
                 "Power Word: Fortitude's own icon (Spell_Holy_WordFortitude) among One's buffs, not any buff"), w(1)]
    # Round 2 (SHEET 9.5): the buff landed (`aura+ player 1243 x1` at bf+0.02) but the Lua read's line came 1 ms after the step's end
    # mark and the judge (a window cannot cross a step) missed it. The premise is the wire's aura line; the Lua read stays, with a breath.
    chk.append(E("aura+ player 1243", after="bf", within=3, mn=1, premise=True,
                 quote="FB6: One carries Power Word: Fortitude (1243) for the Dispel to take; otherwise cannot judge"))
    setup = setup_step("Setup: a new Cathedral instance, the Scarlet Key and the Chapel Door, the Torch and the Secret Door, the trash clear (SHEET 9.7), Fairbanks' room, the world proof (W2), a magic buff on One",
                       acts, chk)

    st_pu = pull_step(FAIRBANKS, 4542, 38, [
        T(att(4542), "start 8282 by 4542", 9, 3, "FB1: Curse of Blood 8282 at 10 s (`fb:58`, `fb:130-136` / `ar:107`, `ar:164`), in a+9..a+12"),
        T(att(4542), "start 15090 by 4542", 19, 4, "FB6: Dispel Magic 15090 on a random attacker at 20 s (`fb:63`, `fb:120-128` / `ar:106`, `ar:163`, "
          "D2): in a+19..a+23. Expected red on a C++ world until SM2 item 1 is fixed: the test reads `Dispel_Timer`, which nothing lowers, so "
          "it never casts"),
        T(att(4542), "start 8399 by 4542", 29, 3, "FB2: Sleep 8399 on the top of his threat at 30 s (`fb:62`, `fb:103-111` / `ar:104`, `ar:161`), "
          "in a+29..a+32"),
        T(att(4542), "start 8282 by 4542", 34, 3.5, "FB1: Curse of Blood again 25 s later (`fb:58`, `fb:130-136`), in a+34..a+37.5")],
        "Fairbanks is pulled as a player (he does not aggro on sight) and fights One 38 s: Curse of Blood at 10 s, Dispel Magic at 20 s, "
        "Sleep at 30 s, the Curse again at 35 s", trash="fairbanks")
    a = [mark("lo0")] + rejoin(FAIRBANKS) + hp_push(FAIRBANKS, 20, "h0", "h") + [w(5)] +         hp_push(FAIRBANKS, 20, "h2s", "h2") + [w(20), mark("he"), MELEE_OFF]
    c = [E("start 12039 by 4542", after="h0", within=9, mn=1,
           quote="FB4: Heal 12039 under a quarter (`fb:85-91` / `ar:102`, `ar:159`, D3): in h..h+9. Expected red on a C++ world until SM2 item 2 is "
                 "fixed: the timer counts down only in the `else`; once it runs out above 25 % the uint32 wraps and no Heal comes again"),
         E("start 11647 by 4542", after="h0", before="he", mn=1, mx=1,
           quote="FB5: Power Word: Shield 11647 once under a quarter (`fb:113-118` / `ar:105`, `ar:162`, D1), over h0..he: at the "
                 "first push where no Heal casts (the C++ with SM2 item 2), else at the second push after the Heal (`fb:86-90` come "
                 "first, the shield is refused while it casts -- i3-20261103-015543: 12039 at the push, 30.5 % after it, no 11647)")]
    st_lo = Step("Low", "A GM push takes Fairbanks to 20 %, the Heal, a second push to 20 %: Power Word: Shield once", a, c)
    st_ou = out_step(FAIRBANKS, 4542, "Fairbanks dies to a gated GM kill (the plain form: his shield passes)", plain=True)
    hd = ("Measures W2 (at Fairbanks; W3 is recorded by the same reply), FB1, FB2, FB4-FB6, X2, Q2. The way in is a player's: the Scarlet Key "
          "(a GM `.additem`, Q2) in the Chapel Door's lock (a 5 s cast), the Torch click, the walk to his room; every walk is GM-on so that "
          "Mograine and the Scarlets do not aggro One (level 40 against level 42), but the Chapel Door's key is a player's: GM off, the "
          "door's four guards are dealt with first (round 2, SHEET 9.5: their hits broke the lock's cast). Not read: FB3 (needs a second attacker), FB7 (sm-ashbringer). "
          "Expected reds: C++ world: Pull's FB6 (D2, SM2 item 1) and Low's Heal (FB4, D3, SM2 item 2). Rows world: none (the rows carry the meant "
          "behaviour). The magic buff is Power Word: Fortitude 1243 (the premise reads its icon); its dispel type is Magic (the lab’s answer 6b: "
          "dispel 1). The timers' windows are in the Pull step, anchored on the wire's pull (the card's clock marks come ~2 s late, SHEET 9.4).")
    add("sm-fairbanks", "Fairbanks", "Scarlet Monastery: High Inquisitor Fairbanks -- Curse, Dispel, Sleep, Shield, Heal (FB1, FB2, FB4-FB6, X2, Q2)",
        finish(setup, [st_pu, st_lo, st_ou]), 260 + clear_est("fairbanks"), "both", [hd],
        trash_why=trash_why("fairbanks", "; the clear comes after the Torch has opened the Secret Door"))


# ---------------------------------------------------------------- the Cathedral
MOG_NAME = MOGRAINE
# CA5's witness (SHEET 9.7): the Scarlet Chaplain 40030 is left by the trash clear; once Mograine fights, it joins him and is killed at
# once, gated on a living Chaplain within 30 yd (TargetByName takes the nearest of the name, a corpse too: the clear's four dead
# Chaplains can lie nearer, so the pick alternates the name and the player's tab). Round 4's Lua read of the nearest Chaplain's
# combat state (pk0 idle / pk1 combat) is gone for the same reason: the nearest Chaplain can be a corpse now.
WITNESS_OK = ("local ok = UnitName('target') == 'Scarlet Chaplain' and not UnitIsDead('target') and CheckInteractDistance('target', 4) ")


def witness_kill():
    return [lua("ClearTarget() trtWT = 0 return 'witness'", "CA5's witness Chaplain (40030) is picked once it has come within 30 yd"),
            until(WITNESS_OK + "if ok then return true end trtWT = trtWT + 1 "
                  "if math.mod(trtWT, 2) == 1 then TargetByName('Scarlet Chaplain', true) else TargetNearestEnemy() end return false",
                  every=0.5, mx=40),
            mark("pk1"), w(0.5),
            until(WITNESS_OK + "return not ok", every=1, mx=3, sayc=".die",
                  c="FALLBACK: CA5 is read, the witness Chaplain dies (`.die`, said only while a living Chaplain within 30 yd is selected): no trash in the fall"),
            w(1), mark("pk2")]
FALL_CODE = ("if UnitName('target') ~= 'Scarlet Commander Mograine' then TargetByName('Scarlet Commander Mograine', true) return false end "
             "local m = UnitHealthMax('target') if not m or m < 2 then return false end return UnitHealth('target') * 100 / m <= 2")


def fall_hit(mk0, mk):
    return [lua("trtPT = nil return 'fall'"), mark(mk0),
            until(FALL_CODE, every=1, mx=20, sayc=".damage 60000", mk=mk,
                  c="FALLBACK: one plain GM hit takes Mograine to 1 HP (Set Invincibility at 1 HP: the fake death, 397605), said while he is above 2 %")]


def cathedral_setup(text):
    acts, chk = head(40)
    a2, c2 = enter_wing("cathedral")
    acts += a2
    chk += c2
    a3, c3 = chapel_door("c")
    acts += a3
    chk += c3
    a5, c5 = trash_clear("cathedral")
    acts += a5
    chk += c5
    acts += [say(".go creature 40039", "FALLBACK, setup: the W2 read hop to Fairbanks (SHEET 5.1); .gm stays on for the stretch"), w(6)]
    a4, c4 = proof(FAIRBANKS, 4542, cls("boss_high_inquisitor_fairbanksAI"))
    acts += a4
    chk += c4
    acts += [say(".go xyz 1064 1399.1 30.8 189", "FALLBACK, setup: back at the Chapel Door (6 yd before it); the door is open"), w(5)]
    acts += inst_read("w4") + door_read(11877, "dg0")
    chk += [inst_check("w4", 0, "W4: before the pull the instance's data slot 1 is 0; otherwise cannot judge", premise=True),
            door_check("dg0", 1, "CA2: before the pull the High Inquisitor's Door (11877) is shut: GO State 1; otherwise cannot judge", premise=True)]
    acts += PULL_SPOT("m") + [w(0.5), mark("pk0")]
    chk += [E("hp- 4299 0/", after="s0", before="pk0", mn=4, mx=4, per_unit=True, premise=True,
              quote="CA5's witness: exactly four Scarlet Chaplains died in the Setup (40001, 40008, 40012, 40042, SHEET 9.7), so the fifth, "
                    "40030 (1137.7 1455.6, 59.5 yd from Mograine), lives to the pull; otherwise cannot judge"),
            F(att(4299), after="s0", before="pk0", premise=True,
              quote="CA5: before the pull no Scarlet Chaplain fights (the witness stands out of combat); otherwise cannot judge")]
    return setup_step(text, acts, chk)


# Round 3 (SHEET 9.6): pulled from 19 yd west (1135 1390), Mograine fell at 1137.74 1386.78, 19.9 yd from his spawn (1153.87 1398.39).
# His victim stays One after the fake death (SetMeleeAttack(false) sends only an attack stop), and the core's periodic call for help
# (Creature.cpp, each second while a creature with a victim stands more than 10 yd from its respawn point, call_for_help_range 5) drew
# Whitemane into combat as she stopped 2.8 yd from him (`move 3977 stop at 1140.4 1387.6`, `attack start by 3977 on player` 21:21:34.687
# with One 39.6 yd off): no point-100 resurrection out of combat (397703, condition 999), no 9232. Pulled from 8 yd west of his spawn
# he fights and falls within 10 yd of it, and the call never fires; the fall spot's distance from the spawn is read as a premise.
def PULL_SPOT(tag):
    return go_to(tag, 1146.0, 1396.0, FLOOR.go(189, 1146, 1396, 31, "the nave west of Mograine"), 4,
                 "the nave 8 yd west of Mograine's spawn (1153.87 1398.39)")  # FD2: z 31 was 0.97 yd under the floor 31.97


MOG_SPAWN = "local d = math.sqrt((trtSX - 1153.87) ^ 2 + (trtSY - 1398.39) ^ 2) "
WALK_OFF_C = ("a player steps away from the fallen Commander, west along the nave: about 30 yd from his spot, out of Whitemane's aggro "
              "radius (about 22 yd) at point 100 and inside her say's 40 yd (SHEET 9.5, 9.6)")
WALK_AGAIN_C = ("the step away again: a stun (Mograine's Hammer of Justice 5589, 6 s) roots One and the walk before it went 0.0 yd "
                "(round 5, SHEET 9.8); a player presses forward again once he can move. From the point it is `walked 0.0 yd, reached`")
WALK_TRIES = 6  # a blocked walk returns in about 0.9 s (round 5): six tries with their 0.5 s waits outlast the 6 s stun


def walk_off(reads=()):
    """The step away after a fall (SHEET 9.5, 9.6, 9.8): the walk to 1118 1395 and five more tries, so a stun that rooted One for the
    first one (round 5: `walk 26.2 yd -> walked 0.0 yd, blocked at X 1144.1 Y 1395.5`, Hammer of Justice 5589 22:46:52.3-22:46:57.3)
    does not keep him beside the body. `reads`: action lists said between the tries (a GM read needs no walk and no wait of its own:
    its reply lands in chat while the next try walks)."""
    acts = [walk_to(1118.0, 1395.0, WALK_OFF_C)]
    reads = list(reads)
    for i in range(1, WALK_TRIES):
        if i - 1 < len(reads):
            acts += reads[i - 1]
        acts += [w(0.5), walk_to(1118.0, 1395.0, WALK_AGAIN_C if i == 1 else None)]
    return acts + [w(0.5)]


# The two lines of the resurrection (base 397606 on 9232's hit: Whitemane's 6532, then Mograine's 6533 at 3 s), read from the
# monster-say record (trtLog): One stands about 29 yd off, inside the say's 40 yd. Either one heard is the resurrection.
REZ_HEARD = "(trtheard('Arise, my champion!') or trtheard('At your side, milady!'))"
REZ_P100, REZ_CA14 = "rez=p100", "rez=ca14"
REZ_GATE = "if trtRZ ~= 'ca14' then return true end "  # the fallback's actions play only on the CA14 path


def rez_line(c=None):
    """The path line in lua.log (`rez=p100` / `rez=ca14`): a `when` reads it inside the clause's own window, so it is said again at the
    start of each guarded window."""
    return lua("return 'rez=' .. tostring(trtRZ)", c or "the resurrection path, for the `when` of the clauses that follow")


def rez_poll(var, secs, mk, c):
    """Wait for the resurrection without stopping the run (a `wait_for` that misses stops it: round 5 aborted on it): `trtRZ` is p100
    once either line is heard, ca14 when `secs` s after the stamp `var` pass without one; `trtRT` is the moment."""
    return until("if %s then trtRZ = 'p100' trtRT = GetTime() return true end "
                 "if GetTime() - %s >= %g then trtRZ = 'ca14' trtRT = GetTime() return true end return false" % (REZ_HEARD, var, secs),
                 every=0.5, mx=int((secs + 40) / 0.5), mk=mk, c=c)


def rez_hold(secs, mk, path="p100"):
    """Hold until `secs` s after the resurrection was heard (trtRT), on the path `path` only; on the other path the mark comes at once."""
    return [until("if trtRZ ~= '%s' then return true end return GetTime() - trtRT >= %g" % (path, secs), every=0.5, mx=int((secs + 40) / 0.5)),
            mark(mk)]


def when_rez(path):
    return dict(when=[path], when_log="lua")


def revived_checks(after, before, i3m, fight_after, path, tag):
    """CA11 and CA12 read in the window of the path that revived him, each guarded by that path's line (`when`)."""
    g = when_rez(path)
    return [E("Arise, my champion!", "chat", after=after, before=before, mn=1, mx=1, **g,
              quote="CA11 (%s): revived: Whitemane says 6532 once as 9232 lands (base 397606 script 0; broadcast 6532 female_text, "
                    "the lab’s answer 7.2)" % tag),
            E("At your side, milady!", "chat", after=after, before=before, mn=1, mx=1, **g,
              quote="CA11 (%s): revived: Mograine stands and says 6533 once (base 397606)" % tag),
            E("start 9257 by 3976", after=after, before=before, mn=1, **g, quote="CA11 (%s): and casts Lay on Hands 9257 (base 397606)" % tag),
            E("Instance data 1 = 3", "chat", after=i3m, within=3, mn=1, **g,
              quote="CA11 (%s): at 4 s data 3 (REVIVED) (base 397606, `gen` 9232), read 5.5 s after the line was heard" % tag),
            E(att(3976), after=fight_after, before=before, mn=1, **g,
              quote="CA12 (%s): data 3: Mograine starts to fight again (`inst:233-242` / `cat:83`, `cat:89`)" % tag)]


def gated(action, gate):
    """An `until` that passes at once when the gate's condition holds (the gate returns true first)."""
    d, c = action
    d = dict(d)
    d["until"] = gate + d["until"]
    return (d, c)


def card_cathedral():
    setup = cathedral_setup("Setup: a new Cathedral instance, the Chapel Door by the key, the trash clear but CA5's witness (SHEET 9.7), the W2 read hop to Fairbanks, W4, the door read, the nave")

    # ---- Pull (CA1, CA2, CA5)
    a = engage_here(MOGRAINE, 3976) + [w(1.5)] + inst_read("i1m") + door_read(11877, "dg2") + witness_kill() + [hold_until("trtA", 6), mark("pe")]
    c = [E(att(3976), after="p", before="pe", mn=1, premise=True, quote="Mograine fights One (the pull); otherwise cannot judge"),
         chat("Infidels! They must be purified!", "p", "CA1: Mograine's pull line once (base 397601, broadcast 2847)", before="pe"),
         inst_check("i1m", 1, "CA1: the pull sets the instance's data slot 1 to 1 (IN_PROGRESS) (`inst:181-198`)"),
         door_check("dg2", 1, "CA2: data 1: the High Inquisitor's Door (11877) stays shut (`inst:181-198` / `cat:47`)"),
         E(att(4299), any_=["melee by 4299 on player", "4299 hit on player"], after="p", before="pk1", mn=1,
           quote="CA5: with Mograine fighting, the Scarlet Chaplain within 82 yd (the clear's witness, 40030) joins (`inst:199-217` / "
                 "`cat:109-143`, D16; a38's): its attack on One before it is killed"),
         E("hp- 4299 0/", after="pk1", before="pk2", mn=1, premise=True,
           quote="the witness Chaplain died once CA5 was read (FALLBACK, `.die`): no trash is left for the fall (SHEET 9.7); otherwise cannot judge")]
    st_pu = Step("Pull", "Mograine is pulled as a player: his line, data 1, the door shut, the witness Chaplain joins and is killed", a, c)

    # ---- Fall (CA6-CA10; CA11, CA12 on the point-100 path)
    # Round 2 (SHEET 9.5): One stood beside the fallen Mograine; Whitemane, running to him, took One 21 yd short of point 100, and her
    # resurrection there (base 397703) asks her out of combat (condition 999: type 43, IS_IN_COMBAT, negated), so 9232 never came.
    # Round 5 (SHEET 9.8): the step away was in the card but went 0.0 yd: Mograine's Hammer of Justice 5589 had rooted One 1.5 s before
    # the fall (aura+ 22:46:52.342, aura- 22:46:57.314); Whitemane took One at 1162.0 1397.0, 17.9 yd from him (22:46:59.064). Now the
    # Commander's `.gps` comes first (he lies still), the walk is tried six times with the two GM reads between the tries, and the
    # resurrection is waited for without a stop. Round 6 (SHEET 9.10): the Lua read of her combat state at f+10 came at f+12.5, 92 ms
    # after the revived pair's attack (23:16:34.085 / .177), and turned a clean point-100 resurrection into n/a. The path is now read
    # from the wire: no `attack start by 3977` in f0..f0+10 (a premise) is her arrival out of combat; then CA9 (her run order, no stop)
    # and CA10 (9232 started and landed on Mograine) are judged from the wire. One who took One on her run fails the premise: the step
    # cannot be judged, never red, and the Fallback step plays CA14's path. The Lua read at f+10 stays, recorded only.
    a = rejoin(MOGRAINE) + [lua("trtLog = '' trtRZ = nil trtRT = nil return 'say record cleared'",
                                "the monster-say record starts empty at the fall: the resurrection's lines are this fall's")]
    a += fall_hit("f0", "f") + [stamp("trtF"), MELEE_OFF, lua("trtGX = nil trtSX = nil return 'gps cleared'"), pick(MOGRAINE, every=0.5, mx=8)]
    a += gps_unit("gm") + [lua("return trtsnap()", "Mograine's own spot where he fell (Whitemane's point 100 is his current position)"),
                           lua("if not trtSX then return 'mograine nogps' end " + MOG_SPAWN +
                               "return 'mograine nearspawn=' .. ((d <= 10) and 'yes' or 'no') .. ' d=' .. math.floor(d)",
                               "the fall spot against his spawn: past 10 yd his call for help pulls Whitemane into combat (SHEET 9.6)")]
    a += walk_off([[mark("i2m"), say(".debug instancedata 1", "FALLBACK, a GM read: the instance's data slot 1 (W4)")],
                   [mark("dg3"), say(".gobject info 11877", "FALLBACK, a GM read: the door's state")]])
    a += at("trtF", 10, "x10") + [pick(WHITEMANE, every=0.5, mx=8), lua("trtGX = nil return 'gps cleared'")] + gps_unit("g9") + [
        lua("if not (trtSX and trtGX) then return 'whitemane nogps' end local d = math.sqrt((trtGX - trtSX) ^ 2 + (trtGY - trtSY) ^ 2) "
            "return 'whitemane atmog=' .. ((d <= 8) and 'yes' or 'no') .. ' d=' .. math.floor(d) .. ' combat=' .. "
            "(UnitAffectingCombat('target') and 'yes' or 'no')",
            "recorded only (no clause reads it, SHEET 9.10): Whitemane's position against Mograine's, and her combat state")]
    a += at("trtF", 11, "fe")
    a += [rez_poll("trtF", 30, "r", "the resurrection at point 100 (397703) is waited for 30 s from the fall without a stop: either of "
                                    "its two lines heard is the point-100 path, none is CA14's (the Fallback step)"),
          rez_line()]
    a += rez_hold(5.5, "i3m") + [rez_line(), say(".debug instancedata 1", "FALLBACK, a GM read: the instance's data slot 1 (W4)"), w(1.5)]
    a += rez_hold(9, "rve")
    c = [F("gone 3976", after="f0", before="fe", quote="CA6: Mograine's fall at 1 HP: he lies dead but is not gone (base 397605)"),
         inst_check("i2m", 2, "CA6: the fall sets data 2 (DIED_ONCE) (`inst:220-232`)"),
         door_check("dg3", 0, "CA7: data 2: the High Inquisitor's Door (11877) is opened (`inst:220-232` / `cat:65`)"),
         chat("Mograine has fallen?", "f0", "CA8: data 2: Whitemane yells 2973 once (`inst:220-232` / `cat:71`)", before="fe"),
         E("X: ", "chat", after="gm", within=20, mn=1, premise=True, quote="the `.gps` read of the fallen Mograine came; otherwise cannot judge"),
         E("mograine nearspawn=yes", "lua", after="gm", within=25, mn=1, premise=True,
           quote="Mograine fell within 10 yd of his spawn: farther, the core's call for help (call_for_help_range 5, each second while he "
                 "keeps One as his victim) draws Whitemane into combat at point 100 and her out-of-combat resurrection cannot come (round 3, "
                 "SHEET 9.6); otherwise cannot judge"),
         F(att(3977), after="f0", within=10, premise=True,
           quote="Whitemane reaches point 100 out of combat: no attack start of hers in f0..f0+10 (her run from her spawn takes about 7 s, "
                 "6973 ms in round 6; once he is revived the pair's combat starts with data 3, about 4 s after 9232 lands, past f+11). One "
                 "who took One on her run is in combat at the point and 397703 (condition 999) cannot fire: that is CA14's path, the "
                 "Fallback step (SHEET 9.8, 9.10); otherwise cannot judge"),
         E("move 3977 run to ", after="f0", within=3, mn=1,
           quote="CA9: data 2 sends Whitemane running to Mograine's current position (MovePoint 100, `inst:220-232` / `cat:77` command 3 "
                 "to him): her run order on the wire within 3 s of the fall (its end point is his spot: 1146.8 1396.8 against the `.gps` "
                 "1146.77 1396.79 in round 6)"),
         F("move 3977 stop", after="f0", within=10,
           quote="CA9: and she runs it to the end: no stop on the way (round 5's aggro on the run was a `move 3977 stop` 15 yd short, "
                 "SHEET 9.8); 397703 fires only on point 100's arrival, so CA10's cast is its proof"),
         E("start 9232 by 3977", after="f0", within=25, mn=1,
           quote="CA10: at the point, out of combat: Scarlet Resurrection 9232 (base 397703, condition 999), within 25 s of the fall "
                 "(read from the wire, SHEET 9.10)"),
         E("spell 9232 by 3977 hit on 3976", after="f0", within=25, mn=1,
           quote="CA10: and it lands on Mograine (397606 on his side: the revival)")]
    c += revived_checks("f0", "rve", "i3m", "x10", REZ_P100, "point 100")
    c += [E(att(3977), after="x10", before="rve", mn=1, **when_rez(REZ_P100),
            quote="CA12 (point 100): and Whitemane fights too (out of combat until the revival: her attack starts after it)"),
          no_trash("cathedral", "f0", "rve")]
    st_fa = Step("Fall", "A GM hit takes Mograine to 1 HP: data 2, the door opens, One steps away, Whitemane runs to him and resurrects him at the point", a, c)

    # ---- Fallback (CA14's path, then CA11, CA12): played only when no resurrection line came at point 100
    # FALLBACK path (SHEET 9.8): with Whitemane in combat at point 100, base 397703 cannot fire; the other resurrection is CA14's: at
    # half health she casts Deep Sleep (397702), goes to Mograine (guid 40029, point 101) and casts 9232 there with no condition
    # (397704). One sized GM push (spell form) to 45 %, then the same reads as the point-100 path. On the point-100 path every action
    # here passes at once and only the `rez=p100` clause is asked.
    a = [mark("k0"), rez_line(), gated(pick_alive(WHITEMANE, every=0.5, mx=16), REZ_GATE), w(1)]
    hp = hp_push(WHITEMANE, 45, "kh0", "kh", gate=REZ_GATE)
    a += [hp[1], lua("trtPT = nil trtPP = nil trtEF = nil trtLog = '' trtKS = GetTime() return 'rez=' .. tostring(trtRZ)",
                     "the push's guard reset, the say record emptied, the clock trtKS; the path line for the `when` of the clauses")] + hp[2:]
    a += [until(REZ_GATE + "if %s then trtRT = GetTime() return true end if GetTime() - trtKS >= 25 then trtRT = GetTime() return true end "
                "return false" % REZ_HEARD, every=0.5, mx=130, mk="kr",
                c="CA14's resurrection at point 101 is waited for 25 s from the push without a stop: either of its two lines heard"), rez_line()]
    a += rez_hold(5.5, "k3m", "ca14") + [rez_line(), say(".debug instancedata 1", "FALLBACK, a GM read: the instance's data slot 1 (W4)"), w(1.5)]
    a += rez_hold(9, "ke", "ca14")
    g = when_rez(REZ_CA14)
    c = [E("start 9256 by 3977", after="kh0", within=20, mn=1, **g,
           quote="CA14 (FALLBACK path): Whitemane at half health: Deep Sleep 9256 (base 397702) (a38's; D1: a GM push to 45 %; her Power Word: Shield 22187 can take the first hit), in kh0..kh0+20"),
         E("start 9232 by 3977", after="kh0", before="ke", mn=1, **g,
           quote="CA14 (FALLBACK path): and she goes to Mograine (guid 40029) and resurrects him at point 101 (base 397704 / `cat:145`)")]
    c += revived_checks("kh0", "ke", "k3m", "kh0", REZ_CA14, "CA14's path")
    c += [E(att(3977), any_=["by 3977 at player", "melee by 3977 on "], after="kr", before="ke", mn=1, **g,
            quote="CA12 (CA14's path): and Whitemane fights on after the revival (she was in combat already: her attack start, a spell at "
                  "One or a swing)"),
          F("start 9256 by 3977", after="k0", before="ke", **when_rez(REZ_P100),
            quote="on the point-100 path the fallback is not played: no GM push and no Deep Sleep in this step"),
          no_trash("cathedral", "k0", "ke")]
    st_fb = Step("Fallback", "FALLBACK, only when no resurrection came at point 100: a GM push takes Whitemane to 45 %: Deep Sleep, her "
                             "resurrection at point 101, Mograine revived", a, c)

    # ---- Whitemane (CA14 is not reachable after a resurrection; CA13)
    # Round 6 (SHEET 9.10): pushed to 49 % (23:17:08.107) and then 28 % (23:17:28.160) after the point-100 resurrection, she cast no
    # Deep Sleep in 48 s. By design: 397703 (the resurrection, at point 100 or 101) sets her phase to 1, and 397702's inverse phase mask 2
    # bars phase 1 (CreatureEventAI.cpp:136); only an evade's 397701 sets phase 0 again. So the push here asks the opposite of CA14 on
    # both paths: no 9256 and no second 9232. The 28 % was Mograine's push landing on her: his pick and the push's first `.damage` were
    # one tick apart, and the server still had her selected (a frame-late selection); a second apart now.
    hp = hp_push(WHITEMANE, 45, "h0", "h")
    a = [mark("wm0"), pick_alive(WHITEMANE, every=0.5, mx=16), w(1)] + hp[:2] + [rez_line()] + hp[2:] + [w(19), mark("he")]
    a += [pick_alive(MOGRAINE, every=0.5, mx=16), w(1)] + hp_push(MOGRAINE, 45, "m0", "m") + [w(4), mark("me")]
    phase1 = ("397703 (the resurrection, at point 100 or 101) set her phase to 1 and 397702's inverse phase mask 2 bars phase 1 "
              "(`CreatureEventAI.cpp:136`); only an evade (397701, phase 0 out of combat) opens it again (SHEET 9.10)")
    c = [F("start 9256 by 3977", after="h0", before="he", **when_rez(REZ_P100),
           quote="CA14 is not reachable after the point-100 resurrection: the push to 45 % brings no Deep Sleep 9256: " + phase1),
         F("start 9232 by 3977", after="h0", before="he", **when_rez(REZ_P100),
           quote="and no second resurrection (397704 at point 101 needs 397702's run): " + phase1),
         F("start 9256 by 3977", after="h0", before="he", **when_rez(REZ_CA14),
           quote="on CA14's path her half-health event came in the Fallback step and does not come again (397702, event_flags 0: not "
                 "repeatable before an evade; and " + phase1 + ")"),
         E("start 1020 by 3976", after="m0", before="me", mn=1,
           quote="CA13: Mograine's Divine Shield 1020 at half health (base 397607; D1: a GM push to 45 %), in m..m+4")]
    st_wm = Step("Whitemane", "A GM push takes Whitemane to 45 %: no Deep Sleep after a resurrection (phase 1, CA14 not reachable); then Mograine to 45 %: Divine Shield", a, c)

    # ---- Wipe (CA4)
    a = [mark("wk0")] + kill_named(WHITEMANE, 3977, hold=2, plain=True)
    a += [say(".god off", "FALLBACK, the wipe: the evade is One's own death"), w(1), SELF_PICK, w(0.5), mark("e"),
          say(".die", "FALLBACK, the wipe: One dies (marked)"), w(22), mark("ee")]
    a += door_read(11877, "dg4") + inst_read("i0m") + [SELF_PICK, say(".revive", "FALLBACK, after the wipe: One is up again"), w(2), say(".god on"), w(1),
                                                          say(".gm on", "out of their sight until the next pull"), w(1)]
    a += [mark("wb"), pick(WHITEMANE, every=0.5, mx=8), w(0.5),
          lua("if UnitName('target') ~= '%s' then return 'whitemane nopick' end return 'whitemane back=' .. "
              "(UnitIsDead('target') and 'no' or 'yes') .. ' hp=' .. tostring(UnitHealth('target')) .. '/' .. tostring(UnitHealthMax('target'))"
              % esc(WHITEMANE),
              "the respawn read by the client (SHEET 9.10): an in-place Respawn() keeps her guid, so the wire writes no new `seen`, and at "
              "her spawn she is past the 60 yd of the `hp` lines"),
          w(1), mark("wbe")]
    c = [E("hp- 3977 0/", after="wk0", before="e", mn=1, premise=True,
           quote="Whitemane died to the gated kill before the wipe (the partner CA4 respawns); otherwise cannot judge"),
         E("whitemane back=yes", "lua", after="wb", before="wbe", mn=1,
           quote="CA4: a wipe respawns the dead partner (base 397602 / 397705, `inst:181-198` / `cat:53-107`; a38's): Whitemane is alive "
                 "again after it (the client's read; the wire's `seen` comes only for a new guid, SHEET 9.10)"),
         door_check("dg4", 1, "CA4: and the wipe shuts the High Inquisitor's Door (11877): GO State 1"),
         inst_check("i0m", 0, "CA4: and the data slot goes back to 0 (NOT_STARTED)")]
    st_wp = Step("Wipe", "Whitemane dies to a gated GM kill, then One dies: the reset respawns her, shuts the door, data 0", a, c)

    # ---- Both (CA18)
    a = PULL_SPOT("m2") + engage_here(MOGRAINE, 3976, "p2", "a2") + [w(1), lua("trtLog = '' return 'say record cleared'")]
    a += fall_hit("f2", "f2k") + [stamp("trtF2")] + walk_off()
    a += [rez_poll("trtF2", 30, None, "the resurrection is waited for 30 s without a stop (no clause reads it here: CA18 is recorded)"), w(8)]
    a += kill_named(WHITEMANE, 3977, hold=2, plain=True) + kill_named(MOGRAINE, 3976, hold=2, plain=True) + [w(2)] + inst_read("i4m") + [w(1), mark("be")]
    c = [E(att(3976), after="p2", before="be", mn=1, premise=True, quote="Mograine fights One again (the second pull); otherwise cannot judge"),
         E("hp- 3977 0/", after="f2", before="i4m", mn=1, premise=True,
           quote="Whitemane died to the gated kill before the CA18 read (round 6, SHEET 9.10: she lived, the read said 3); otherwise cannot judge"),
         E("hp- 3976 0/", after="f2", before="i4m", mn=1, premise=True,
           quote="Mograine died to the gated kill before the CA18 read; otherwise cannot judge"),
         E("Instance data 1 = ", "chat", after="i4m", within=4, mn=1, premise=True,
           quote="CA18: the read after both died answered (the value is recorded in the chat log, not asserted: 4 on a C++ world, 3 on a rows world, D17)"),
         no_trash("cathedral", "p2", "be")]
    st_bo = Step("Both", "Pulled again: Mograine falls, Whitemane resurrects him, both are killed; the instance's data is recorded", a, c)

    hd = ("Measures W2 (at Fairbanks, by the read hop; Mograine and Whitemane run base EventAI everywhere, T3), W4, CA1, CA2, CA4-CA14, CA18 "
          "(recorded), X1, Q2. The walk to the nave is GM-on and GM goes off at the pull, 8 yd west of Mograine's spawn (round 3, SHEET 9.6: "
          "fallen 19.9 yd from it he called Whitemane into combat by the core's call for help; a premise reads the fall spot). After each "
          "fall One walks about 30 yd west (round 2, SHEET 9.5: beside the Commander, One drew Whitemane into combat on her run, and her "
          "resurrection at point 100 asks her out of combat, base 397703 condition 999), tried six times (round 5, SHEET 9.8: Mograine's "
          "Hammer of Justice rooted One and the one walk went 0.0 yd). One play covers both C++ paths: the resurrection is waited for "
          "without a stop; the wire says which path she took (SHEET 9.10): no attack start of hers in f0..f0+10 is her arrival out of combat "
          "and CA9 / CA10 are read from the wire; one who took One on her run makes the Fall step cannot-judge, never red; with no "
          "resurrection line heard the Fallback step plays CA14's path (a GM push to 45 %: Deep Sleep, 9232 at point 101) and reads CA11 "
          "and CA12 there. After either resurrection her phase is 1 and 397702 cannot fire: the Whitemane step's push asks no Deep Sleep. "
          "The Wipe reads her respawn by the client (no new `seen` for her kept guid). Whitemane's resurrection line (6532, 'Arise, my "
          "champion!', the female_text; the male_text is empty, the lab’s answer 7.2) and Mograine's 6533 are both asserted. CA3, CA15-CA17 are not built (base data or the kill "
          "lines, which need One's death). Expected reds: none on either world; CA18 is recorded only (D17: 4 on the C++ module, 3 on the rows).")
    add("sm-cathedral", "Mograine-Whitemane", "Scarlet Monastery: Mograine and Whitemane -- the pull, the fall, the resurrection, the wipe (CA1, CA2, CA4-CA14, CA18)",
        finish(setup, [st_pu, st_fa, st_fb, st_wm, st_wp, st_bo]), 390 + clear_est("cathedral"), "both", [hd],
        trash_why=trash_why("cathedral", "; the Scarlet Chaplain 40030 is CA5's witness: it lives to the pull, joins Mograine and dies to a "
                                         "gated `.die` in the Pull, before the fall (CA10 needs Whitemane out of combat)"))


# ---------------------------------------------------------------- the Ashbringer
# Round 2 (SHEET 9.5): the kneel leaves no line a log has (the wire logger writes no stand state, `wire.rs:213-306`, and the pulse 28441
# no spell line), so AB7 stays the owner’s look, and its shot is framed: the nearest Scarlet within 11.1 yd (CheckInteractDistance 2,
# inside the pulse's 15 yd, radius index 18), a face, a second for the turn, the zoom right before the shot (AB2's pattern, met in round 2).
# Round 2's pick was a Scarlet Myrmidon 99.3 yd off (trt.log by-name at the shot: the nearest of that name, none in the nave), so the shot
# could not show a kneel; the nave's own names (4299-4303, 4540, base creature_template) come first and every pick is gated on 11.1 yd.
NEAR_SCARLET = until("local ns = { 'Scarlet Chaplain', 'Scarlet Wizard', 'Scarlet Champion', 'Scarlet Abbot', 'Scarlet Monk', 'Scarlet Centurion', "
                     "'Scarlet Myrmidon', 'Scarlet Defender' } "
                     "for i = 1, table.getn(ns) do TargetByName(ns[i], true) if UnitName('target') == ns[i] and CheckInteractDistance('target', 2) "
                     "then return true end end return false",
                     every=0.5, mx=16, c="a Scarlet within 11.1 yd of One is selected (inside the pulse's 15 yd: one that kneels)")
PICK_SCARLET = until("local ns = { 'Scarlet Myrmidon', 'Scarlet Defender', 'Scarlet Chaplain', 'Scarlet Centurion', 'Scarlet Champion', 'Scarlet Monk' } "
                     "for i = 1, table.getn(ns) do TargetByName(ns[i], true) if UnitName('target') == ns[i] then return true end end return false",
                     every=1, mx=8, c="a Scarlet near the door is selected (the first of six names that is in sight)")
EQUIP = ("for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) if l and string.find(l, 'Corrupted Ashbringer') then "
         "PickupContainerItem(b, s) EquipCursorItem(16) return 'equip asked ' .. b .. ' ' .. s end end end return 'equip: not in bags'")
MAINHAND = "local l = GetInventoryItemLink('player', 16) if l and string.find(l, 'Corrupted Ashbringer') then return 'mainhand=ashbringer' end return 'mainhand=' .. tostring(l)"
KNEEL = "You hold my father's blade"


def ab_chat(text, plus, within, quote):
    return E(text, "chat", after="rd0", anchor=KNEEL, anchor_log="chat", plus=plus, within=within, mn=1, mx=1, quote=quote)


def card_ashbringer():
    acts, chk = head(60)
    a2, c2 = enter_wing("cathedral")
    acts += a2
    chk += c2
    acts += [SELF_PICK, say(".learn 202", "FALLBACK, setup: Two-Handed Swords (the Ashbringer is a two-hander)"), w(1),
             say(".additem 22691", "FALLBACK, setup: the Corrupted Ashbringer (Q1)"), w(2)]
    acts += cathedral_walk("the Chapel Door's courtyard side (1055 1399); the door stays shut")
    acts += [say(".go creature 40039", "FALLBACK, setup: the W2 read hop to Fairbanks (SHEET 5.1); .gm stays on for the stretch"), w(6)]
    a4, c4 = proof(FAIRBANKS, 4542, cls("boss_high_inquisitor_fairbanksAI"))
    acts += a4
    chk += c4
    acts += [say(CHAPEL_YARD, "FALLBACK, setup: back outside the Chapel Door"), w(5)]
    acts += inst_read("w4") + door_read(11875, "dgb")
    chk += [inst_check("w4", 0, "W4: before the event the instance's data slot 1 is 0; otherwise cannot judge", premise=True),
            door_check("dgb", 1, "AB4: before the event the Chapel Door (11875) is shut: GO State 1; otherwise cannot judge", premise=True)]
    setup = setup_step("Setup: One at level 60 with the sword in his bag, a new Cathedral instance, outside the shut Chapel Door, the W2 read hop, W4", acts, chk)

    # ---- Equip (AB1, AB2, AB4-AB6)
    a = [mark("eq0")] + GM_OFF + [lua("ClearTarget() return 'clear'"), PICK_SCARLET, w(0.5), mark("f0"), say(".npc info", "FALLBACK, a GM read: the Scarlet's faction"), w(2),
                                  mark("q"), stamp("trtQ"), lua(EQUIP, "a player's equip: the sword from the bag into the main hand"), w(3), mark("wi"), lua(MAINHAND), w(1)]
    a += at("trtQ", 8, "q8") + door_read(11875, "dgq") + [lua("ClearTarget() return 'clear'"), PICK_SCARLET, w(0.5), mark("f1"), say(".npc info"), w(2)]
    a += [FACE, w(1), lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot "
                          "(round 1's shot had the picked Scarlet out of frame: the turn gets a second before the zoom, SHEET 9.4)"),
          A({"shot": "scarlet_friendly"}, "the Scarlet stands friendly (faction 35) in the courtyard")]
    a += at("trtQ", 36, "qe")
    c = [E("Faction: ", "chat", after="f0", within=3, mn=1, premise=True, quote="the `.npc info` reply came; otherwise cannot judge"),
         F("Faction: 35.", "chat", after="f0", within=3, premise=True, quote="a Scarlet is not friendly before the sword is in One's hand; otherwise cannot judge"),
         E("mainhand=ashbringer", "lua", after="wi", within=3, mn=1, premise=True, quote="Q1: the Corrupted Ashbringer is in the main hand; otherwise cannot judge"),
         chat("Bow down! Kneel before the Ashbringer!", "q", "AB1 / AB5: within one poll of the equip Mograine yells to the whole instance (`inst:420-430`, `inst:470-477` / `ab:174`, `ab:139`, D14)", within=8, mx=None),
         E("Bow down! Kneel before the Ashbringer!", "chat", after="q", before="qe", mn=1, mx=1,
           quote="AB6: once per instance: no second stand-down over q..q+36 (`inst:420` / `ab:125`)"),
         door_check("dgq", 0, "AB4: the Chapel Door (11875) opens for good (`inst:460-470` / `ab:138`): GO State 0 at q+8"),
         E("Faction: 35.", "chat", after="f1", within=3, mn=1,
           quote="AB2: the Scarlets turn faction 35 (`inst:430-460` / `ab:124-136`; a39's): the `.npc info` of a Scarlet at q+8"),
         EYES("scarlet_friendly", "AB2: the shot shows a Scarlet standing friendly, not attacking, in the courtyard (the owner’s look)")]
    st_eq = Step("Equip", "One wields the Ashbringer: Mograine yells, the Scarlets turn friendly, the Chapel Door opens", a, c)

    # ---- Redemption (AB7, AB10-AB15, AB17-AB20)
    a = [mark("rd0"), lua("ClearTarget() return 'clear'"), walk_to(1141.0, 1396.0, "through the open Chapel Door to 13 yd from the Commander (guid 40029 at 1153.87 1398.39)"), w(2),
         NEAR_SCARLET, w(0.5), FACE, w(1), lua("CameraZoomOut(10) return 'zoom'", "the zoom right before the shot, after the face (SHEET 9.5)"),
         A({"shot": "kneeling_scarlet"}, "AB7: a Scarlet kneels, rooted, facing the bearer"),

         pick(MOGRAINE, every=0.5, mx=16),
         wait_for("chat", KNEEL, 100, after="rd0"), stamp("trtK"), mark("k")]
    a += at("trtK", 12, "hf0") + [lua("ClearTarget() TargetByName('Highlord Mograine', true) return 'hl sel=' .. tostring(UnitName('target'))"), w(1),
                                 mark("hf"), say(".npc info", "FALLBACK, a GM read: the Highlord's faction"), w(2)]
    a += at("trtK", 57, "k57") + [pick(HIGHLORD, every=0.5, mx=8), FACE] + at("trtK", 61.5, "k61") + [
        lua("CameraZoomOut(10) return 'zoom'"), A({"shot": "roar"}, "AB16: the Highlord's battle roar is an emote with no chat line: the shot shows it")]
    a += at("trtK", 78, "k78") + [mark("cd"), lua("ClearTarget() TargetByName('Scarlet Commander Mograine', true) if UnitName('target') ~= 'Scarlet Commander Mograine' then return 'cd mg=none' end "
                                                   "if UnitIsDead('target') then return 'cd mg=dead' end return 'cd mg=alive'"), w(1)]
    a += at("trtK", 96, "rde")
    c = [ab_chat(KNEEL, 0, 100, "AB11: +3 s after the pulse: \"You hold my father's blade...\" once (`inst:340-350` -1999920 / `ab:150`)"),
         E("seen 16062 hp", after="rd0", anchor=KNEEL, anchor_log="chat", plus=7, within=10, mn=1,
           quote="AB12: +13 s: Highlord Mograine (16062) appears at 1065.13 1399.35 (`inst:350-370` / `ab:151`, `ab:158-161`, D15)"),
         E("hl sel=Highlord Mograine", "lua", after="hf0", within=4, mn=1, premise=True, quote="the Highlord is in sight mid-scene; otherwise cannot judge"),
         E("Faction: 35.", "chat", after="hf", within=3, mn=1, quote="AB12: the Highlord is faction 35 (`inst:350-370` / `ab:158-161`; a39's)"),
         ab_chat("Renault...", 37, 8, "AB13: +43 s: the Highlord points, \"Renault...\" (`inst:370-380` -1999923 / `ab:152`, `ab:162-163`)"),
         ab_chat("Father... But... How?", 43, 8, "AB14: +49 s: the Commander \"Father... But... How?\" (`inst:380-390` -1999921 / `ab:153-154`)"),
         ab_chat("I AM ASHBRINGER.", 47, 8, "AB15: +53 s: the Highlord \"... I AM ASHBRINGER.\" (`inst:390-395` -1999924 / `ab:164`)"),
         ab_chat("Forgive me, father!", 62, 8, "AB17: +68 s: the Commander begs \"Forgive me, father!\" (`inst:400-405` -1999922 / `ab:155-157`)"),
         E("start 28697 by 16062", after="rd0", anchor=KNEEL, anchor_log="chat", plus=65, within=8, mn=1,
           quote="AB18: +71 s: Forgiveness 28697 on the Commander (`inst:405-410` / `ab:166`)"),
         E("cd mg=dead", "lua", after="cd", within=3, mn=1, quote="AB18: and the Commander dies of it (a39's)"),
         EYES("kneeling_scarlet", "AB7: the shot shows a Scarlet kneeling, rooted, facing the bearer (`inst:276-310` / `ab:58-66`; the owner’s look)"),
         E("emote 53 by 16062", after="rd0", anchor=KNEEL, anchor_log="chat", plus=57, within=9, mn=1,
           quote="AB16: the Highlord's battle roar, EMOTE_ONESHOT_BATTLEROAR 53, about 11 s after 'I AM ASHBRINGER.' (`inst:381-389` / `ab:165` "
                 "397621 at 51 s): the wire's `emote 53 by 16062` in +57..+66 (round 1, SHEET 9.4: at +62, 19:37:58.387; the shot `roar` "
                 "stays as the picture)"),
         ab_chat("You are forgiven...", 69, 8, "AB19: +75 s: the Highlord \"You are forgiven...\" (`inst:410-415` -1999925 / `ab:167`)"),
         E("gone 16062", after="rd0", anchor=KNEEL, anchor_log="chat", plus=74, within=9, mn=1,
           quote="AB20: +80 s: the Highlord is gone (`inst:415-419` UnSummon / `ab:168`); the read is GM-off")]
    st_rd = Step("Redemption", "One walks through the open door to the Commander: the whole redemption, the Highlord comes and goes", a, c)

    # ---- Inquisitor (FB7)
    a = [mark("iq0")] + go_to("t", 1165.5, 1348.5, ".go object 11894", 7, "the Torch (11894; 5 yd) by Fairbanks' room")
    a += [click_object(11894, "the Torch opens the Secret Door (11876): a player's click"), w(3)]
    a += go_to("f", 1160.0, 1357.0, ".go creature 40039", 10, "into Fairbanks' room, in his sight (his spawn 1158.86 1354.27)")
    a += [w(10), mark("iqe")]
    c = [E("aura+ 4542 28443", after="iq0", before="iqe", mn=1,
           quote="FB7: hit by the Ashbringer's pulse in his line of sight he transforms, Transform 28443 (`fb:67-78` / `ar:108`, `ar:165-168`): "
                 "`aura+ 4542 28443` while One walks into his room with the sword in hand (the gossip-flag read is not built)")]
    st_iq = Step("Inquisitor", "One walks into High Inquisitor Fairbanks' room with the sword: he lays his weapon down and transforms", a, c)

    hd = ("Measures W2 (at Fairbanks, by the read hop), W4, AB1, AB2, AB4-AB6, AB10-AB20, FB7, Q1. One is level 60 (the sword's requirement; "
          "the Scarlets are grey to him and do not aggro). The windows of the redemption are anchored on the chat line AB11 (\"You hold my "
          "father's blade\", +3 s after the first pulse near the Commander) with the SHEET's offsets less 3 s. Not built: AB3 (no read shows the "
          "charmer), AB7 (the kneel is an eyes clause, the shot only), AB8 (two kneel lines within 2 s: the DSL has no pair-within-window clause), AB9, "
          "the FB7 gossip-flag read. The 'Walk' step of the plan is folded into Redemption: the walk and the chain's anchor share a step. "
          "Expected reds: none on either world.")
    add("sm-ashbringer", "_events", "Scarlet Monastery: the Corrupted Ashbringer event -- the stand-down, the redemption, Fairbanks' transform (AB1, AB2, AB4-AB6, AB10-AB20, FB7)",
        finish(setup, [st_eq, st_rd, st_iq]), 330, "both", [hd], trash="keep",
        trash_why="the Scarlets of the courtyard and the nave are the event's own NPCs: AB2 reads a Scarlet's faction at the Chapel Door and "
                  "AB7's shot is a Scarlet kneeling beside One; One is level 60, so they are grey to him (no aggro) and friendly after the "
                  "equip: nothing fights, and a clear would kill the event's cast (SHEET 9.7)")


RETIRED = [("_dungeon", "a15"), ("_dungeon", "a15-i3"), ("Scorn", "ar15"), ("Mograine-Whitemane", "a38"), ("Mograine-Whitemane", "a38c"),
           ("_events", "a39"), ("_events", "a39c")]

for _f in (card_herod, card_herod_death, card_doan, card_loksey, card_thalnos, card_vishas, card_scorn, card_fairbanks, card_cathedral, card_ashbringer):
    _f()

def retire():
    for g, cid in RETIRED:
        p = os.path.join(HERE, g, cid)
        if os.path.isdir(p):
            DIRTY.append(p)
            if not CHECK_ONLY:
                shutil.rmtree(p)
                parent = os.path.dirname(p)
                if os.path.isdir(parent) and not os.listdir(parent):
                    os.rmdir(parent)


def update_index(cards):
    """INDEX.md is generated by `trt cases list --index`; the Scarlet Monastery rows are kept in step here: the seven retired ids go, the new ones come in id order."""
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


def main():
    for c in CARDS:
        write_card(c)
    retire()
    update_map(CARDS)
    update_index(CARDS)
    DIRTY.extend(FLOOR.finish())  # FD2: the floor table, exactly the rows this run asked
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
