#!/usr/bin/env python
"""Scholomance test cards (SO1 box 2): the generator of test-cases/Scholomance/*/<card>/card.toml.

Spec: test-cases/Scholomance/SHEET.md (section 1 rows are cited in the quotes; section 5.1 is the card spec; section 7 are the first-run
notes). One card per boss or event, the same file on a C++ world (mod-scholomance loaded) and on a rows world (the module not loaded,
`sql/d6/scholomance_as_rows.sql` applied). `python test-cases/Scholomance/so_cards.py` writes; `--check` writes nothing and exits 1 when
a file differs.
"""
import collections
import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Scholomance"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Scholomance"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Scholomance/so_cards.py"
NEEDS_MAP = 289
NEEDS_MODULE = "mod-scholomance"

CHECK_ONLY = "--check" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "so_floor.tsv"), "test-cases/Scholomance/so_cards.py", check=CHECK_ONLY)
DIRTY = []  # files that would change (for --check)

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
        self.trash_why = trash_why or ("the card plays at one spot (a boss's spawn, reached by a hop) and nothing is cleared: no trash "
                                       "stands within reach of the fight, and no window reads an entry but the card's own")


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
    L.append("# GENERATED by test-cases/Scholomance/so_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Scholomance/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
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
    L.append('family = "so"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Scholomance"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-scholomance/",')
    L.append("]")
    L.append('dungeon = "Scholomance"')
    L.append("depends = [")
    for d in ["core:modules/mod-scholomance/", "rows:Scholomance", "trt:crates/trt/"]:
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


CRLF = chr(13) + chr(10)  # the generators, the SHEETs and the cards are CRLF in this tree


def put(path, text):
    text = text.replace(chr(10), CRLF)
    old = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            old = f.read()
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
# Round 3 (so-vectus, so-corpses on C++): `melee = false` stops only an auto-attack the client already sees, and the client sees it on the
# server's attack start, about 0.1 s after AttackTarget(). A hold that ended in that gap found "nothing to stop" and One swung on: his
# melee killed Vectus before the gated kill (i1-20261107-093328, 41:09.559) and hit the risen corpse (cpm 65/61). The settle waits for
# the client's swing (trtSwing, PLAYER_ENTER_COMBAT) or 2 s past the last AttackTarget() (trtSWT, set by trtswing) before the hold ends.
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")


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


def keep_until(var, secs, name, every=0.5):
    """hold_until with the keep-alive (trtkeep, LUA_SM): a tick that finds One's maximum health reset runs the `.modify hp` instead."""
    return until("if trtkeep('%s') then return false end return GetTime() - %s >= %g" % (esc(name), var, secs), every=every,
                 mx=int((secs + 45) / every), c="FALLBACK: the hold keeps One alive (`.modify hp` when his maximum health was reset)")


def keep_now(name=None):
    """The keep-alive run to its end where One stands (no hold)."""
    arg = "'%s'" % esc(name) if name else ""
    return until("return not trtkeep(%s)" % arg, every=0.5, mx=16, c="FALLBACK: One's maximum health back to 500000 if a curse reset it")


def alive(after, before, who="One"):
    return F("hp- player 0/", after=after, before=before, premise=True,
             quote="%s lives through the step (round 1 so-gandling: Curse 18702 reset his maximum health to 2199 and he died at a+9, so no later "
                   "spell came); otherwise cannot judge" % who)


GA1_AT = ["at %.1f %.1f auras" % (x / 10.0, y / 10.0) for x in range(1804, 1811) for y in range(-97, -90)]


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



# ================================================================ Scholomance: the world, the way in, the card's Lua
FALL_HOP = "FALLBACK, setup: %s (the route passes no closed door); .go creature follows the live spot of a pathing unit"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.additem` / `.levelup` / `.die` take the server's selection)")

HP = {}  # no table: a push reads UnitHealthMax (both reads are raw for an enemy, Azshara R5 / R6)


def dmg_for(entry):
    return 50000


# the card's Lua: the swing state (trtSwing by PLAYER_ENTER / LEAVE_COMBAT, trtswing() starts it by AttackTarget()), the monster-say record
# (trtLog, trtheard), the `.gps` reply parsed from the system chat (trtGX / trtGY / trtGZ), the position snapshot and its two reads
# (trtsnap, trtmoved, trtnear), the buff count (trtbuffs); the combat start (trtCS, PLAYER_REGEN_DISABLED: the pull's true clock, round 1
# stamped trtA up to 3 s after a walk-in aggro, so5 jandice); the bag count (trtcount: benilla has no GetItemCount, round 1 so-kirtonos);
# the keep-alive (trtkeep, round 1 so-gandling: Curse 18702's stat update put One's maximum back to 2199 and he died at a+9; a tick that
# sees UnitHealthMax under 100000 selects One, says `.modify hp`, waits for its reply, and picks the unit back, one stage a tick)
LUA_SM = (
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
    "local _, _, st = string.find(tostring(arg1), 'GO State: (%d)') if st then trtGO = tonumber(st) end "
    "if string.find(tostring(arg1), 'You changed HP', 1, true) then trtHP = GetTime() end "
    "else trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end trtLog = '' return 'watch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtsnap() trtSX = trtGX trtSY = trtGY return 'snap ' .. tostring(trtSX) .. ' ' .. tostring(trtSY) end "
    "function trtmoved(tag, lim) if not (trtSX and trtGX and trtSY and trtGY) then return tag .. ' nogps' end "
    "local d = math.sqrt((trtGX - trtSX) * (trtGX - trtSX) + (trtGY - trtSY) * (trtGY - trtSY)) "
    "return tag .. ' moved=' .. ((d > lim) and 'yes' or 'no') .. ' d=' .. math.floor(d) end "
    "function trtnear(tag, x, y, lim) if not trtGX then return tag .. ' nogps' end "
    "local d = math.sqrt((trtGX - x) * (trtGX - x) + (trtGY - y) * (trtGY - y)) "
    "return tag .. ' near=' .. ((d <= lim) and 'yes' or 'no') .. ' d=' .. math.floor(d) end "
    "function trtbuffs() local n = 0 for i = 1, 16 do if UnitBuff('player', i) then n = n + 1 end end return 'buffs=' .. n end "
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end "
    "return n end "
    "function trtkeep(n) if trtKS == 2 then if trtHP or GetTime() - trtKT > 6 then trtKS = 3 if n then TargetByName(n, true) end end "
    "return true end if trtKS == 3 then trtKS = nil return true end "
    "if trtKS == 1 then trtHP = nil trtKT = GetTime() SendChatMessage('.modify hp 500000', 'SAY') trtKS = 2 return true end "
    "local m = UnitHealthMax('player') if m and m < 100000 then TargetUnit('player') trtKS = 1 return true end return false end "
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


def engage_here(name, waited, mk="p", ma="a", since=None, read_pick=False):
    """The pull as a player (SHEET 5.1) where One stands: the mark `p` comes before `.gm off` (a walk-in aggro can come at once), the pick
    (GM off: a player's pick, lint gm-target), the hold; the hold walks One into reach (a patrolling unit too, SHEET 9.4), then a face and
    the swing; a silent grace loop waits up to 10 s for the pull, only then does the fallback say a GM hit (spell form, 1 point) while the
    unit is still out of combat. Then the pull is waited for: `attack start by <waited> on <anyone>`, the mark `a`, the card's clock trtA.
    The melee hold ends once the client sees the swing (SWING_SETTLE, round 3: an end in the 0.1 s before the server's attack start
    stopped nothing) and `melee = false` stops the auto-attack: no swing of One's lands in a window being read.
    trtA is One's combat start (CS_ARM / CS_STAMP); `since`: an earlier mark the attack line may follow (an aggro that came with a
    neighbour's pull, round 1 so-corpses). `read_pick`: after the pick, a lua line `pick alive <name>` or `pick none` and the mark
    <mk>k (the caller's premise, before=<mk>k: a pick that found no living unit is said as such, not as the pull's 10 s wait; so-corpses
    rows round 5, where the clear had despawned the unit and the pick timed out on a corpse of the same name). The window ends at <mk>k,
    not at a mark after the pull: the wait_for aborts the run when no pull comes, and a later mark unreached leaves the premise unjudged
    (judge.rs mark_time: "mark pe was not reached", the verdict of w1-20261107-120842)."""
    rp = [lua("return (UnitName('target') == '%s' and not UnitIsDead('target')) and 'pick alive %s' or 'pick none'" % (esc(name), esc(name)),
              "the pick is read: a living %s selected after `.gm off`, as a player's client sees it" % name), w(0.3), mark(mk + "k")] if read_pick else []
    # r246 (w2-20261108-085400 so-corpses): the lua line `pick alive` landed 1 ms after the mark <mk>k (lua.log 09:07:29.446, timeline.json
    # 09:07:29.445), so the premise before=<mk>k went unjudged; the 0.3 s between the read and the mark lets the line land first, and the
    # 0.5 s before the face shrinks to 0.2 when the read is there, so the pull's timing is unchanged.
    return [mark(mk), CS_ARM] + list(GM_OFF) + [pick_alive(name)] + rp + [w(0.2 if read_pick else 0.5), FACE, MELEE_ON] + reach() + [
        FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)")] + pull_loops() + \
        [wait_for("wire", att(waited), 10, after=since or mk), mark(ma), CS_STAMP, SWING_SETTLE, MELEE_OFF]


CS_ARM = lua("trtCS = nil return 'cs armed'", "the combat start is armed: PLAYER_REGEN_DISABLED from now on sets trtCS")
CS_STAMP = lua("trtA = trtCS or GetTime() return 'stamp trtA lag=' .. math.floor((GetTime() - trtA) * 10) / 10",
               "the card's clock trtA: One's combat start (trtCS) where it came, else now; the lag is logged (round 1: a walk-in aggro at "
               "`.gm off` came 3 s before the old stamp, so-jandice)")


def hp_push(name, target, mk0, mk1, plain=False, every=1, gate=""):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's read of
    the unit's percent (UnitHealth * 100 / UnitHealthMax, both raw for an enemy). It is said once: a guard keeps a second hit off for 8 s
    (a stalled reply would say it twice and kill) unless the health has moved (then 3 s), and the size of the next hit is corrected by
    what the last one did (armour and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the unit
    under target + tol, tol = min(1, target / 4) % (Opus review F3, the SV round-1 lesson: with + 5 % the pushes to 1 % and 2 % stopped
    at up to 6 % and 7 %, so GA10's "at or below 3 %" and CO4 / CO5's last health never came). `plain` says the plain form `.damage N`
    (flat damage), which passes Immune. `gate`: Lua said first on each tick (a condition that returns true ends the push with no hit)."""
    n = esc(name)
    tol = min(1.0, target / 4.0)
    form = "''" if plain else "' 1 %d'" % GM_HIT_SPELL
    code = gate + ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
            "local m = UnitHealthMax('target') if not m or m < 2 then return false end "
            "local p = UnitHealth('target') * 100 / m "
            "if p < %g then trtPT = nil return true end "
            "if trtPT then local d = GetTime() - trtPT local moved = trtPP and trtPP - p > 0.3 "
            "if d < 3 or (d < 8 and not moved) then return false end "
            "if moved then trtEF = (trtPP - p) / trtPW end end "
            "local h = (p - %g) / (trtEF or 1) trtPT = GetTime() trtPP = p trtPW = h "
            "SendChatMessage('.damage ' .. math.floor(h * m / 100) .. %s, 'SAY') return false"
            % (n, n, target + tol, target, form))
    return [lua("trtPT = nil trtPP = nil trtEF = nil return 'push'"), mark(mk0),
            until(code, every=every, mx=30, mk=mk1,
                  c="FALLBACK: the HP step is one sized GM hit (%s form) to %g %%, said once (a guard), read again every second"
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


BIG_HP = 500000


def big_hp(tag="hm"):
    """One's health: `.modify hp 500000` sets the maximum and the health (fine on One, never on a boss); read back as UnitHealthMax."""
    acts = [SELF_PICK, w(0.5), HP_ARM, say(".modify hp %d" % BIG_HP, "FALLBACK, setup: One keeps alive by heals, not by god mode (SHEET 4)"),
            HP_HOLD, w(0.5), mark(tag), lua("return 'hpmax=' .. UnitHealthMax('player')", "One's maximum health, read back")]
    chk = [E("hpmax=%d" % BIG_HP, "lua", after=tag, within=3, mn=1, premise=True,
             quote="One has %d health (`.modify hp`, read by UnitHealthMax); otherwise the card cannot judge" % BIG_HP)]
    return acts, chk


HP_ARM = lua("trtHP = nil return 'hp armed'", "the `.modify hp` reply is waited for (trtHP, set by the system chat's `You changed HP`)")
HP_HOLD = until("return trtHP ~= nil", every=0.5, mx=40,
                c="the hold for the `.modify hp` reply: the command has run before the next pick changes the server's selection")


def heal():
    """One healed: self-pick, `.modify hp`, and the hold for its reply before anything selects again (SV round 1, sv-nazorna: a
    `.modify hp` that ran 4.5 s late set the boss the next pick had selected)."""
    return [SELF_PICK, w(0.5), HP_ARM,
            say(".modify hp %d" % BIG_HP, "FALLBACK: One healed to full (`.modify hp` sets max too: fine on One, never on a boss)"),
            HP_HOLD, w(0.5)]


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def head(level=60):
    """The Setup's first actions: GM on, the Lua helpers, One's level and health, god off. Returns (actions, checks).
    Opus review F2 (SHEET 4, the SV round-1 lesson): One keeps alive by `.modify hp` heals, not by god mode; a profile's god left
    sv-arctiras's One at 1 HP after a `.die` and blocked every hit on him, so the Setup turns god off and proves it."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_SM, "the card's Lua helpers: the swing record, the monster-say record, the `.gps` parse, the `.modify hp` reply"),
            new_swing()]
    a2, c2 = set_level(level)
    a3, c3 = big_hp()
    a4 = [SELF_PICK, w(0.5), mark("gd"), say(".god off", "FALLBACK, setup: One keeps alive by heals, not by god mode (SHEET 4)"),
          wait_for("chat", "Mode GOD : ", 20, after="gd"), w(0.5)]
    c4 = [E("Mode GOD : [OFF]", "chat", after="gd", within=22, mn=1, premise=True,
            quote="One's god mode is off (`.god off`, its reply); otherwise the fights are not a player's and cannot be judged")]
    return acts + a2 + a3 + a4, c2 + c3 + c4


def setup_step(text, acts, chk, control=True):
    """Close the Setup: the mark `su` and the console clause."""
    acts = list(acts) + [mark("su")]
    chk = list(chk) + [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=control)

# ================================================================ the cards
RW = "CreatureEventAI"


def cls(c):
    return [c, RW]


def rejoin(name):
    """One beside the unit again with the hold on (a player steps back to the fight; nothing the card did put him elsewhere)."""
    return [pick_alive(name, every=0.5, mx=16), FACE, MELEE_ON]


def pull_step(name, entry, hold, checks, text, step="Pull", trash=None, drop=(), keep=False):
    """The pull: engage_here (marks p, a, the clock trtA), held to a+hold s, the end mark `pe`. `trash`: the clear's key, whose entries
    (less `drop`, the card's own summons) must not attack in the window (SHEET 9.7). `keep`: the hold is the keep-alive (keep_until)."""
    acts = engage_here(name, entry) + [(keep_until("trtA", hold, name) if keep else hold_until("trtA", hold)), mark("pe")]
    chk = [E(att(entry), after="p", before="pe", mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % name)]
    if trash:
        chk.append(no_trash(trash, "p", "pe", drop))
    return Step(step, text, acts, chk + list(checks))


def out_step(name, entry, text, plain=False, checks=(), post=(), pre=(), walk_in=False):
    acts = heal() + list(pre) + rejoin(name) + (reach() if walk_in else []) + boss_kill(name, entry, hold=5, plain=plain) + [MELEE_OFF] + list(post)
    chk = [E("hp- %d 0/" % entry, after="d", before="de", mn=1, premise=True,
             quote="the gated GM kill landed (FALLBACK); otherwise cannot judge")] + list(checks)
    return Step("Out", text, acts, chk)


def chat(text, after, quote, within=None, before=None, mx=1):
    return E(text, "chat", after=after, within=within, before=before, mn=1, mx=mx, quote=quote)


# ================================================================ Scholomance: the world text, the way in
WORLD_TXT = ("ONE CARD, RUN TWICE (SO1): on a C++ world (mod-scholomance loaded: i1, i2, w2) and on a rows world (the module not "
             "loaded, sql/d6/scholomance_as_rows.sql applied: i3, w1). The world picks the mode; the card neither cleans nor switches it. "
             "The Setup records the world: W2 (`.npc aiinfo` at the card's own module unit says the module's class where the module runs "
             "and CreatureEventAI where the rows do). W3 (the same reply's AIName:) is recorded in the chat log and not asserted. W1 (the "
             "startup line) is a log read for the lab, not a card clause.")
ROWS_PENDING = ("Rows package: none pending; the rows exist (SHEET header) and are written to the meant C++ behaviour (SHEET 1), so a "
                "clause is red on a rows world only for a rows defect.")
UNBIND = ".instance unbind 289"
OUT_SPOT = (1273.91, -2553.09, 91.84)  # SHEET 1.3: the exit landing of area trigger 2568 (areatrigger_teleport), 9 yd from 2567's centre;
# round 1's a23 guess (1282 -2600 95) left the walk-in blocked at 1282.2 -2584.9 on all 14 cards (X1)
TRIGGER = (1282.05, -2548.73)  # areatrigger 2567
LANDING = (190.819, 126.329, 137.227)
IN_INST = "return IsInInstance() and true or false"
HALL = (180.73, -9.44, 75.51)


def shot(n, c=None):
    return A({"shot": n}, c)


def enter_so():
    """Out of the map, unbound from outside (a new instance), then a walk into the entrance trigger as a player (SHEET 1.3); the landing
    hop is the FALLBACK. Then a `.gps` read of One. Marks out, in, en, xm, gp0."""
    acts = [say(".go xyz %g %g %g 0" % OUT_SPOT, "FALLBACK, setup: out of the instance onto the Western Plaguelands at the exit landing "
                "(area trigger 2568), 9 yd in front of the entrance trigger (SHEET 1.3, round 1)"), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk="out"),
            say(UNBIND, "from outside: the next entry is a new instance"),
            wait_for("chat", "instances unbound: ", 10),
            mark("in"), mark("en"),
            walk_to(TRIGGER[0], TRIGGER[1], "the entrance trigger (area trigger 2567)"),
            until(IN_INST, every=1, mx=12),
            mark("xm"), lua("return 'x1=' .. (IsInInstance() and 'walked' or 'hop')", "X1: whether the walk into the trigger took One in"),
            until(IN_INST, every=1, mx=2, sayc=".go xyz %g %g %g 289" % LANDING,
                  c="FALLBACK, setup: the walk-in has not teleported him (the landing, no door is passed)"),
            until(IN_INST, every=1, mx=15), w(4)] + gps_self("gp0") + [
        lua("return trtnear('land', %g, %g, 3)" % LANDING[:2], "X1: the landing within 3 yd")]
    chk = [E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
             quote="the unbind answered from outside the instance: the entry is a new instance; otherwise the card cannot judge"),
           E("x1=walked", "lua", after="xm", within=3, mn=1, quote="X1: the walk into trigger 2567 took One into the instance (no fallback hop)"),
           E("Map: 289 (", "chat", after="gp0", within=24, mn=1, premise=True,
             quote="X1: the entrance takes One into map 289; otherwise the card cannot judge"),
           E("land near=yes", "lua", after="gp0", within=24, mn=1, quote="X1: One stands within 3 yd of the landing 190.8 126.3 after the entry")]
    return acts, chk


# ================================================================ the trash clear (SHEET 5.1, the SM rule)
TRASH_NAME = {10469: "Scholomance Adept", 10470: "Scholomance Neophyte", 10471: "Scholomance Acolyte", 10472: "Scholomance Occultist",
              10476: "Scholomance Necrolyte", 10477: "Scholomance Necromancer", 10478: "Splintered Skeleton", 10480: "Unstable Corpse",
              10481: "Reanimated Corpse", 10482: "Risen Lackey", 10485: "Risen Aberration", 10486: "Risen Warrior", 10487: "Risen Protector",
              10488: "Risen Construct", 10489: "Risen Guard", 10491: "Risen Bonewarder", 10495: "Diseased Ghoul", 10498: "Spectral Tutor",
              10678: "Plagued Hatchling", 11258: "Frail Skeleton", 11551: "Necrofiend", 11582: "Scholomance Dark Summoner",
              11261: "Doctor Theolen Krastinov", 10505: "Instructor Malicia", 10502: "Lady Illucia Barov", 10504: "Lord Alexei Barov",
              10901: "Lorekeeper Polkelt", 10507: "The Ravenian", 10500: "Spectral Teacher"}
# A Reanimated Corpse fakes its death at a lethal hit (scholo_trash.cpp DamageTaken: health 0, lying, 10 s, then up whole and out of
# combat; rows 1048101 the same). Opus review F1 thought `.die` faked too; round 1 (C++, i1-20261107-063853) showed it does not: `.die`
# deals its damage past the AI's DamageTaken, so `hp- 10481 0/` came in the first pass and no corpse rose (so-illucia 06:41:35).
# The clear still kills them first and again after a rise could have come (`trash_clear`); the read-back spans the whole clear.
FAKERS = {10481}

CLEAR = {
    'theolen': [
        (48865, 10486), (48866, 10486), (48922, 10495), (48924, 10495), (48921, 10495), (48926, 10495), (48923, 10495), (48862, 10489),
        (48864, 10489),
    ],
    'alexei': [
        (48865, 10486), (48866, 10486), (48924, 10495), (48921, 10495), (48922, 10495), (48926, 10495), (48923, 10495), (48864, 10489),
        (48862, 10489),
    ],
    'malicia': [
        (48853, 10478), (48855, 10478), (48868, 10472), (48898, 10469), (48897, 10472), (48896, 10477), (48871, 10472), (48870, 10469),
        (48869, 10472),
    ],
    'ravenian': [
        (48856, 10478), (48851, 10478), (48852, 10478), (48899, 10472), (48868, 10472), (48898, 10469), (48853, 10478), (48855, 10478),
        (48897, 10472), (48896, 10477), (48871, 10472), (48869, 10472), (48870, 10469),
    ],
    'illucia': [
        (48859, 10491), (48458, 10480), (48940, 10481), (91308, 10480), (48436, 10481), (48941, 10480), (91311, 10480), (48860, 10491),
        (91305, 10480), (91307, 10480), (91310, 10480), (91304, 10481), (48861, 10491), (48944, 10480), (48945, 10480), (91309, 10480),
        (48361, 10480), (91306, 10481), (48942, 10480), (48858, 10491), (48375, 10480), (48947, 10480), (48938, 10480), (48374, 10480),
        (48389, 10480), (48457, 10480), (48363, 10481), (48943, 10481), (48428, 10480), (48939, 10480),
    ],
    'polkelt': [
        (91311, 10480), (48861, 10491), (91305, 10480), (91307, 10480), (91310, 10480), (91304, 10481), (48944, 10480), (48945, 10480),
        (48858, 10491), (91309, 10480), (48361, 10480), (91306, 10481), (48942, 10480), (48375, 10480), (48947, 10480), (48938, 10480),
        (48389, 10480), (48457, 10480), (48428, 10480), (48943, 10481), (48374, 10480), (48363, 10481), (48939, 10480),
    ],
    'jandice': [
        (49011, 10470), (48970, 10476), (48978, 10481), (48979, 10481), (91336, 10476), (91407, 11258), (48792, 10476), (48983, 10495),
        (48791, 11582), (91338, 11582), (91422, 11258), (48974, 10476), (48811, 10485), (48810, 10485), (48823, 10481), (91339, 10489),
        (48982, 10485), (48794, 11551), (48968, 10476), (91340, 11582), (48808, 10481), (48984, 10481), (91427, 11258), (48809, 10495),
        (48822, 10481), (48827, 10495), (48824, 10485), (48826, 10485), (48788, 11582), (91405, 11258), (48972, 10476), (48825, 10485),
    ],
    'kirtonos': [
        (48791, 11582), (48811, 10485), (49001, 10485), (48992, 10485), (48991, 10485), (48971, 11582), (48790, 10476), (48826, 10485),
        (48988, 10481), (91406, 11258), (48993, 10495), (48989, 10481), (48973, 10476), (48827, 10495), (48825, 10485), (91338, 11582),
        (48822, 10481), (48974, 10476), (48789, 10489), (48990, 10485), (48972, 10476), (48792, 10476), (91422, 11258), (91405, 11258),
        (48788, 11582), (48823, 10481), (48824, 10485),
    ],
    'rooms': [
        (48939, 10480), (48363, 10481), (48374, 10480), (48943, 10481), (48428, 10480), (48869, 10472), (48870, 10469), (48457, 10480),
        (48862, 10489), (48389, 10480), (48864, 10489), (48375, 10480), (48938, 10480), (48947, 10480), (91306, 10481), (48942, 10480),
        (48871, 10472), (48926, 10495), (48361, 10480), (48896, 10477), (48858, 10491), (91309, 10480), (48897, 10472), (48923, 10495),
        (48840, 10470), (48944, 10480), (48945, 10480), (91380, 10471), (91307, 10480), (91304, 10481), (48861, 10491), (48921, 10495),
        (91310, 10480), (48898, 10469), (91305, 10480), (48855, 10478), (91311, 10480), (48868, 10472), (48860, 10491), (48922, 10495),
        (48899, 10472), (48941, 10480), (48940, 10481), (48924, 10495), (48853, 10478), (91308, 10480), (48436, 10481), (48851, 10478),
        (48385, 10480), (48852, 10478), (48458, 10480), (48856, 10478), (48865, 10486), (48866, 10486), (48859, 10491),
    ],
    'blackwood': [
        (48778, 10498), (48958, 10469), (91331, 10477), (48962, 10482), (48783, 10498), (48964, 10469), (48960, 10498), (48785, 10469),
        (91325, 10477), (48780, 10487), (48781, 10487), (48786, 10477), (91332, 10487), (48787, 10469), (48784, 10469), (48965, 10469),
        (48981, 10485), (48767, 10485), (48975, 10489), (48970, 10476), (48816, 10495), (48769, 10495), (91328, 10469), (91323, 10477),
        (48986, 10485), (91330, 10477), (48766, 10485), (48987, 10495), (91413, 10485), (48770, 10485), (91414, 10481), (48813, 10485),
        (91329, 10469), (48959, 10498), (91372, 10469), (48773, 10485), (48994, 10481), (48837, 10495), (48985, 10481), (91416, 10485),
        (48969, 10476), (48793, 11582), (48771, 10481), (91415, 10495), (48839, 10485), (91421, 11258), (48818, 10495), (48834, 10485),
        (91337, 10476), (48821, 10485), (48817, 10481), (48819, 10485), (48835, 10485), (48833, 10481), (48820, 10485), (48774, 10469),
        (48836, 10495), (91333, 10469), (48961, 10477), (91322, 10469), (48966, 10498), (91335, 10477), (48775, 10469), (48777, 10477),
        (91334, 10477), (48776, 10477), (91327, 11551),
    ],
    'vectus': [
        (48961, 10477), (48784, 10469), (48777, 10477), (48785, 10469), (48786, 10477), (48780, 10487), (48965, 10469), (91375, 10489),
        (48782, 10477), (91393, 10470), (48769, 10495), (91352, 10489), (91420, 11551), (48766, 10485), (48767, 10485), (48469, 11551),
        (48764, 10485), (48768, 10495), (48477, 10495), (91376, 10489), (48548, 10481), (48765, 10495), (48585, 10495), (91410, 10485),
        (48470, 10485), (91409, 10485), (48476, 10481), (48479, 10485), (91411, 10495), (48575, 10485), (91412, 10495), (48570, 10485),
        (91419, 10495), (48563, 10495), (48478, 10481), (91418, 10485), (91417, 10485),
    ],
    'corpses': [
        (48799, 10488), (91294, 10678), (91324, 10498), (48934, 10678), (48784, 10469), (48781, 10487), (48965, 10469), (48782, 10477),
        (48780, 10487), (48786, 10477), (48785, 10469), (48861, 10491), (91307, 10480), (91304, 10481), (48944, 10480), (48945, 10480),
        (48858, 10491), (91309, 10480), (48361, 10480), (48942, 10480), (91306, 10481), (48947, 10480), (48375, 10480), (48938, 10480),
        (48457, 10480), (48389, 10480), (48374, 10480), (48943, 10481), (48428, 10480), (48946, 10901),
    ],
}

# Opus review F4 (fork/1181dev sql/base: creature.movement_type 2 and creature_movement): the patrols whose path comes within 30 yd of a
# card's fight and were not in its list: 48975 Risen Guard (14 yd of Jandice), 48812 Diseased Ghoul and 48789 Risen Guard (17 and 20 yd
# of Blackwood's round), 91327 Necrofiend and 91332 Risen Protector (20 and 28 yd of the Spectral Tutor). No listed spawn lies dead in
# the data (health_percent 100 all; 91422 Frail Skeleton has stand state 7 but is alive and dies to `.die`).
CLEAR["jandice"].append((48975, 10489))
CLEAR["blackwood"] += [(48812, 10495), (48789, 10489)]
CLEAR["corpses"] += [(91327, 11551), (91332, 10487)]
# r220 (i1-20261107-212834 so-ras): Chill Nova 18099 (effect 98, knockback) at a+12 throws One about 40 yd east into the pack at 16.6-21.9
# 156-157 (48901 Necromancer, 48904 Acolyte, 48907 Spectral Teacher; a further Acolyte 48900 at 38.1 161.1), which joined at a+14 (also in
# the green i2-082144 at a+14 and rows i3-105436 at a+70): Ras's card was NO_CLEAR, wrongly. Spawns from fork/1181dev sql/base, none walks.
CLEAR["ras"] = [(48900, 10471), (48901, 10477), (48904, 10471), (48907, 10500)]
# The second pass's `.trace clear` despawns every hostile non-boss within its radius of One, who stands on the faker's live spot; a card's
# own units are no bosses, so a faker within 12 yd of one took it too (so-corpses rows w1-20261107-120842: the clear at Reanimated Corpse
# 48943 despawned the Unstable Corpse 48939, 9.1 yd away, and the Unstable step found no corpse to pull). KEEP: the spawns a card fights
# that are not bosses; the radius at a faker is 12 yd, or 2 yd short of the nearest kept spawn. FAKER_XYZ: the fakers' spawns in the
# lists with a KEEP (fork/1181dev sql/base/tw_world_creature.sql; Reanimated Corpses stand where they spawn).
KEEP = {"corpses": [48939, 48363]}
FAKER_XYZ = {48943: (263.733, -4.28961, 84.9242), 91304: (241.345, 4.23123, 84.9242), 91306: (251.031, 7.45606, 85.1254),
             48939: (270.093, 2.26855, 85.3117), 48363: (267.646, 8.46495, 85.3117)}
CLEAR_R = 12.0
CLEAR_MARGIN = 2.0


def clear_r(key, guid):
    """The second pass's `.trace clear` radius at faker `guid`: 12 yd, or less so that no spawn in KEEP[key] lies inside it."""
    r = CLEAR_R
    for k in KEEP.get(key, []):
        r = min(r, math.dist(FAKER_XYZ[guid], FAKER_XYZ[k]) - CLEAR_MARGIN)
    assert r >= 3.0, (key, guid, r)   # One stands on the corpse's spot: 3 yd still takes it
    return r
# The listed spawns that walk a path (movement 2). SV round 1: after the hop's wait a walker had walked on, the pick took a living
# neighbour of the same name and the walker joined the fight. A walker is hopped to after every other spawn of the list (its neighbours
# are dead by then), with a shorter wait after the hop, and twice (the gate makes the second a no-op when it died).
WALKERS = {48469, 48781, 48784, 48789, 48794, 48812, 48975, 91327, 91332, 91339, 91420}

CLEAR_WHERE = {
    "theolen": "Theolen's room", "alexei": "Alexei's room", "malicia": "Malicia's room", "ravenian": "the Ravenian's room",
    "illucia": "Illucia's room", "polkelt": "Polkelt's room", "jandice": "Jandice's room",
    "kirtonos": "the brazier's room and the gate 18892", "rooms": "the six Gandling rooms' teleport points and the hall",
    "blackwood": "Blackwood's pull spot (221.36 133.58) and his spawn (200.29 151.78)",
    "vectus": "the Viewing Room door, Vectus and the landing", "ras": "the pack east of Ras's study (16.6-38.1 156-161)", "corpses": "the Spectral Tutor's spot and the two corpse spawns (Polkelt too: he stands 4.9 yd from the Unstable Corpse and joined its pull in round 1)",
}
KILL_SEC = 6
TRASH_OK = ("local u = UnitName('target') local ok = false if u and not UnitIsDead('target') and CheckInteractDistance('target', 2) then "
            "for i = 1, table.getn(trtKN) do if u == trtKN[i] then ok = true end end end ")
# A faker's kill picks within duel range (CheckInteractDistance 3, 9.9 yd) on the cards in NEAR_PICK. Rows: `.die` leaves a Reanimated
# Corpse standing at its 1 hp floor, so at the next faker's hop the 11.1 yd pick may take the one before: so-gandling-rooms rows
# w1-20261107-121349 picked 91306 from 91304's spot (10.2 yd), and `.die` started a swing out of range (Setup: "swing refused: range").
# The cards green on rows (illucia, polkelt, corpses' round 5 fix in flight) keep their files; the pairs within 9.9 yd (jandice 48808/48984
# 2.8 yd, kirtonos 48988/48989 5.9 yd, blackwood 48771/91414 7.5 yd) are not helped by it, and those cards are green on rows.
TRASH_NEAR = TRASH_OK.replace("CheckInteractDistance('target', 2)", "CheckInteractDistance('target', 3)")
NEAR_PICK = {"rooms"}


def trash_kill(guid, entries, proof=None, second=False, r=CLEAR_R, near=False):
    """One spawn: a GM hop to its live spot, a pick by its name gated on a living unit within 11.1 yd, then `.die` said only while that
    living unit is selected. A spawn already dead or not there is passed. `proof`: (classes) a W2 read at this unit between pick and `.die`.
    `second`: a faker's second pass (`trash_clear`), which on rows despawns a corpse `.die` left standing and reads it as a player sees it."""
    names = sorted({TRASH_NAME[e] for e in entries})
    near = near and bool(FAKERS & set(entries))
    ok_, yd = (TRASH_NEAR, "9.9") if near else (TRASH_OK, "11.1")
    nl = "{ %s }" % ", ".join("'%s'" % esc(n) for n in names)
    pk = until(ok_ + "if ok then return true end trtKA = trtKA + 1 if trtKA <= table.getn(trtKN) then TargetByName(trtKN[trtKA], true) "
               "else TargetNearestEnemy() end return false", every=0.5, mx=len(names) + 6)
    acts = [lua("trtKN = %s trtKA = 0%s return 'trash %d'" % (nl, " trtGF = nil" if second else "", guid)),
            say(".go creature %d" % guid, "FALLBACK, setup: the trash clear (SHEET 5.1), a hop to the spawn's live spot"),
            w(1.0 if guid in WALKERS else 2.5), pk, w(0.5)]
    if proof:
        acts += lab_proof(names[0]) + [lua("trtKA = 0 return 'again'"), pk, w(0.5)]
    acts.append(until(ok_ + "return not ok", every=1, mx=3, sayc=".die",
                      c="FALLBACK, setup: the trash clear kills the selected %s by `.die`, said only while it lives within %s yd" % (" or ".join(names), yd)))
    if second and FAKERS & set(entries):
        # Rows (so-r2, 2026-11-07): 1048101's 1 hp floor (`52 1 0`) holds against `.die` (Unit::DealDamage kills only at threshold 0),
        # and under `.gm on` the corpse evades at once (1048104: whole again, the floor again). C++: `.die` killed it, so nothing below
        # is said (every gate reads a living corpse selected within 11.1 yd).
        # Only in the second pass (w1 r200 so-illucia w1-20261107-113233): said in the first, the clear's r=12 despawned the Unstable
        # Corpses around the corpse before their own `.die` (trace `died 10480` x2 at the first clear, x5 at the second), and a despawn is
        # no death: `hp- 10480 0/` 1 of 20. In the second pass every listed spawn has had its `.die`; the clear takes the corpse and
        # whatever unlisted lives within 12 yd (`Gate` passes the dead), so the GM-off read below has nothing near to pull.
        rs = ("%.1f" % r).rstrip("0").rstrip(".")
        acts.append(until(ok_ + "return not ok", every=2, mx=2, sayc=".trace clear r=%s" % rs,
                          c="FALLBACK, setup: a Reanimated Corpse still standing after `.die` (rows: its 1 hp floor) is despawned by "
                            "`.trace clear` within %s yd of One (credit=none: a despawn, no death%s), said only while it reads alive within %s yd"
                            % (rs, "; short of the card's own units, KEEP" if r < CLEAR_R else "", yd)))
        # A GM client keeps a despawned unit drawn (`Creature::IsVisibleInGridForPlayer` returns true for a GM): w1-20261107-113233 read
        # `faker up` for all 6 corpses the trace had despawned (`died 10481` at 13150 ms and on), and their `gone 10481` came only 2 s
        # after the Pull's `.gm off` (10:37:46.4Z -> 11:37:48.4); run A the same (`gone 10481` x4 2.1 s after `.gm off`). So `.gm off`
        # (said only while the corpse still reads alive; trtGF remembers it), a hold for the destroy, the read (in the caller) as a
        # player sees it, and `.gm on` back (only if it was said).
        acts.append(until(ok_ + "if ok then trtGF = 1 end return not ok", every=1, mx=1, sayc=".gm off",
                          c="FALLBACK, setup: the despawned corpse leaves a GM's client only when GM is off (said only while it still reads "
                            "alive; after `.trace clear` everything hostile within %s yd is gone or dead%s)"
                            % (rs, ", the card's own units kept" if r < CLEAR_R else "")))
        acts.append(until(ok_ + "return not ok", every=0.5, mx=10))
    return acts


def gm_back():
    """After a faker's second-pass read: `.gm on` again only when `trash_kill(second=True)` said `.gm off` (rows)."""
    return [until("return trtGF == nil", every=1, mx=1, sayc=".gm on",
                  c="FALLBACK, setup: GM on again after the player's-view read (only if `.gm off` was said)")]


def groups_of(key):
    cnt = collections.OrderedDict()
    for _g, e in CLEAR[key]:
        cnt[e] = cnt.get(e, 0) + 1
    return sorted(cnt.items())


def clear_order(key):
    """(fakers, the rest): the fakers first (their rise takes 10 s), then the standing spawns, then the walkers twice (SV round 1)."""
    pts = CLEAR[key]
    fake = [p for p in pts if p[1] in FAKERS]
    still = [p for p in pts if p[1] not in FAKERS and p[0] not in WALKERS]
    walk = [p for p in pts if p[1] not in FAKERS and p[0] in WALKERS]
    return fake, still + walk + walk


def trash_clear(key, pre="tc", proof_at=None, classes=None):
    """The clear as Setup actions and its read-back (premises): marks <pre>0 / <pre>e; per entry the distinct units whose `hp- <entry> 0/`
    came in the clear's window (about 80 %: an explosion or an absent spawn). `proof_at`: a guid whose kill step carries the W2 read.
    The fakers (FAKERS) are killed first, and again from <pre>f, 12 s after the last of them lay down (a faked one has risen by then).
    Their read-back spans <pre>0..<pre>e like the rest, distinct units: round 1 showed `.die` is a real death on C++ (the second pass
    found every corpse dead and its window held no `hp- 10481 0/`, so the second-pass-only read failed on 8 cards). Rows: a corpse the
    floor keeps up through `.die` is despawned by `.trace clear` in the second pass only (in the first it swept the neighbours before their
    `.die`), and its `faker` line is read with GM off (`trash_kill(second=True)`, `gm_back`)."""
    fake, rest = clear_order(key)
    acts = [mark(pre + "0")]
    near = key in NEAR_PICK
    for g, e in fake:
        acts += trash_kill(g, [e], proof=classes if g == proof_at else None, near=near)
    if fake:
        acts.append(stamp("trtFK"))
    for g, e in rest:
        acts += trash_kill(g, [e], proof=classes if g == proof_at else None)
    if fake:
        acts += at("trtFK", 12, pre + "f")
        for g, e in fake:
            acts += trash_kill(g, [e], second=True, r=clear_r(key, g), near=near)
            acts.append(lua((TRASH_NEAR if near else TRASH_OK) + "return (ok and 'faker up ' or 'faker down ') .. '%d'" % g))
            acts += gm_back()
    acts += [w(1), mark(pre + "e")]
    chk = []
    if proof_at:
        chk += w2_sm(classes, "a Reanimated Corpse")
    for e, n in groups_of(key):
        if e in FAKERS:
            chk.append(E("faker down ", "lua", after=pre + "0", before=pre + "e", mn=max(1, int(n * 0.8)), premise=True,
                         quote="the trash clear, both passes (SHEET 9 F1, 9.2): at least %d of %d %s (%d) are down at the second pass, no living "
                               "one within %s yd of its live spot as a player's client sees it (C++: `.die` is a real death; rows: the 1 hp floor "
                               "1048101 holds against `.die`, so the second pass's `.trace clear` despawns it, and the read comes after `.gm off`, "
                               "a GM client keeping a despawned unit drawn; that needs ServerTrace.Enable = 1 on a rows world, a chat `trace is off` "
                               "says it was not); otherwise a corpse may join the fight and it cannot be judged"
                               % (max(1, int(n * 0.8)), n, TRASH_NAME[e], e, "9.9" if near else "11.1")))
            continue
        chk.append(E("hp- %d 0/" % e, after=pre + "0", before=pre + "e", mn=max(1, int(n * 0.8)), per_unit=True, premise=True,
                     quote="the trash clear (SHEET 5.1): at least %d of %d %s (%d) died in the clear, the listed spawns within reach of %s; "
                           "otherwise the fight is not the boss's alone and cannot be judged" % (max(1, int(n * 0.8)), n, TRASH_NAME[e], e, CLEAR_WHERE[key])))
    return acts, chk


def clear_est(key):
    fake, rest = clear_order(key)
    return KILL_SEC * (2 * len(fake) + len(rest))


def no_trash(key, after, before, drop=()):
    es = sorted({e for _g, e in CLEAR[key]} - set(drop))
    return F(att(es[0]), any_=[att(e) for e in es[1:]] or None, after=after, before=before, premise=True,
             quote="no trash of the clear's entries (%s) starts an attack in the fight (SHEET 5.1); otherwise cannot judge"
                   % ", ".join(str(e) for e in es))


def trash_why(key, extra=""):
    es = sorted({e for _g, e in CLEAR[key]})
    return ("the trash within reach of %s (%d spawns of %s) dies to GM `.die` in Setup, one `.go creature` hop per spawn and a name-gated "
            "pick, read back per unit by `hp- <entry> 0/` (SHEET 5.1)%s" % (CLEAR_WHERE[key], len(CLEAR[key]), ", ".join(str(e) for e in es), extra))


NO_CLEAR = ("the card plays at one spot (the boss's spawn, reached by a hop) and nothing is cleared: no trash stands within reach of the "
            "fight (the hall, whose six room bosses are killed, not cleared), and no window reads an entry but the card's own")


# Opus review F7 (the SV round-1 lesson, sv-damian: 12 yd in 3D took One on a balcony 11.6 yd above the boss): a walk counts as reached
# within 5 yd in 3D, else the marked hop to the live spot. The spawns' z are the database's.
BOSS_TOL = 5.0


def so_setup(text, key, unit, classes, level=60, direct=False, tol=BOSS_TOL, seen=(), post=(), proof_at=None, vclear=None):
    """Setup: GM, helpers, level, health, god off; the way in; the clear `key` (None: no clear); the boss's spawn (a walk and a marked hop, or a
    marked hop at once); the world proof (W2); a step back. unit = (guid, entry, name, x, y, z)."""
    guid, entry, name, x, y, z = unit
    acts, chk = head(level)
    a2, c2 = enter_so()
    acts += a2
    chk += c2
    if key:
        a5, c5 = trash_clear(key, proof_at=proof_at, classes=classes)
        acts += a5
        chk += c5
    if direct:
        acts += hop(guid, "%s's spawn (%d), reached by a hop" % (name, guid), "hp0")
    else:
        acts += go_to("b", x, y, ".go creature %d" % guid, tol, "%s's spawn (%d)" % (name, guid), z=z)
    a3, c3 = proof(name, entry, classes, seen)
    acts += a3
    chk += c3
    acts += back_off(name)
    acts += list(post)
    return setup_step(text, acts, chk)


def tw(entry, spell, p0, span, q, mn=1, **kw):
    return T(att(entry), "start %d by %d" % (spell, entry), p0, span, q, mn=mn, **kw)


def timer_card(cid, group, title, unit, cls_name, key, wins, hold, hd, est_s, extra_steps=(), pre_steps=(), mid=None, no_drop=(), steps_text=None):
    """A plain timer boss: Setup (way in, clear, proof), Pull (the SHEET windows), [extra steps], Out."""
    setup = so_setup("Setup: a new Scholomance instance, the trash clear (SHEET 5.1), a walk to %s, the world proof (W2 at %s)" % (unit[2], unit[2]),
                     key, unit, cls(cls_name))
    name, entry = unit[2], unit[1]
    pull = pull_step(name, entry, hold, wins, steps_text or "%s is pulled as a player and fights One %d s: the SHEET windows" % (name, hold),
                     trash=key, drop=no_drop)
    if mid:
        pull = mid(pull)
    steps = list(pre_steps) + [pull] + list(extra_steps) + [out_step(name, entry, "%s dies to a gated GM kill" % name)]
    add(cid, group, title, finish(setup, steps), est_s + clear_est(key), "both", [hd], trash_why=trash_why(key))


# ================================================================ the five plain timer bosses, Malicia, Ras
THEOLEN = ("Doctor Theolen Krastinov", 11261, 48925, 182.246, -95.437, 85.312)
MALICIA = ("Instructor Malicia", 10505, 48867, 86.663, -1.960, 85.312)
ILLUCIA = ("Lady Illucia Barov", 10502, 48857, 265.956, 0.903, 75.333)
ALEXEI = ("Lord Alexei Barov", 10504, 48863, 178.724, -91.023, 70.857)
POLKELT = ("Lorekeeper Polkelt", 10901, 48946, 274.877, 1.334, 85.312)
RAVENIAN = ("The Ravenian", 10507, 48854, 103.305, -1.678, 75.218)
RAS = ("Ras Frostwhisper", 10508, 48850, -25.108, 141.284, 83.908)


def U(t):
    """(name, entry, guid, x, y, z) -> the so_setup unit (guid, entry, name, x, y, z)."""
    return (t[2], t[1], t[0], t[3], t[4], t[5])


def card_theolen():
    n, e = THEOLEN[0], THEOLEN[1]
    wins = [tw(e, 16509, 7, 3, "TH1: Rend 16509 at 8 s (`the:53`, `the:73` / rows 1126101), in a+7..a+10"),
            tw(e, 16509, 17, 3, "TH1: Rend again 10 s later, in a+17..a+20"),
            tw(e, 18103, 8, 3, "TH2: Backhand 18103 at 9 s (`the:54`, `the:79-83` / rows 1126111), in a+8..a+11 (the threat cut is recorded: One is alone)")]
    a = [mark("lo0")] + rejoin(n) + hp_push(n, 24, "h0", "h") + [w(4), mark("he"), MELEE_OFF]
    c = [E("start 8269 by %d" % e, after="h0", before="he", mn=1, mx=1,
           quote="TH3: Frenzy 8269 once below 26 % (`the:55`, `the:89-96` / rows 1126112, D7: a GM push to 24 %)"),
         E("goes into a killing frenzy", "chat", after="h0", before="he", mn=1, mx=1, quote="TH3: the frenzy emote once")]
    frenzy = Step("Frenzy", "A GM push takes Theolen to 24 %: Frenzy and its emote once", a, c)
    hd = ("Measures W2 (at Theolen; W3 is recorded by the same reply), X1, TH1-TH3. TH4 (his death, slot 1) is read through GA1 in so-gandling. "
          "The SHEET's Timers step is folded into Pull: a window cannot cross a step.")
    timer_card("so-theolen", "Theolen", "Scholomance: Doctor Theolen Krastinov -- Rend, Backhand, Frenzy (TH1-TH3)", U(THEOLEN),
               "boss_theolenkrastinovAI", "theolen", wins, 22, hd, 200, extra_steps=[frenzy])


def card_illucia():
    n, e = ILLUCIA[0], ILLUCIA[1]
    wins = [tw(e, 18671, 17, 3, "IL1: Curse of Agony 18671 at 18 s (`ill:50`, `ill:68-71` / rows 1050201), in a+17..a+20"),
            tw(e, 20603, 8, 3, "IL2: Shadow Shock 20603 at 9 s (`ill:51` / rows 1050202), in a+8..a+11"),
            tw(e, 20603, 20, 3, "IL2: Shadow Shock again 12 s later, in a+20..a+23"),
            tw(e, 15487, 4, 3, "IL3: Silence 15487 at 5 s (`ill:52` / rows 1050203), in a+4..a+7"),
            tw(e, 15487, 18, 3, "IL3: Silence again 14 s later, in a+18..a+21"),
            tw(e, 6215, 29, 3, "IL4: Fear 6215 at 30 s (`ill:53` / rows 1050204), in a+29..a+32")]
    hd = "Measures W2 (at Illucia; W3 recorded), X1, IL1-IL4. IL5 (her death, slot 3) is read through GA1 in so-gandling."
    timer_card("so-illucia", "Illucia", "Scholomance: Lady Illucia Barov -- Curse of Agony, Shadow Shock, Silence, Fear (IL1-IL4)", U(ILLUCIA),
               "boss_illuciabarovAI", "illucia", wins, 34, hd, 250)


def card_alexei():
    n, e = ALEXEI[0], ALEXEI[1]
    wins = [tw(e, 15570, 6, 3, "AL1: Immolate 15570 at 7 s (`ale:46`, `ale:64-70` / rows 1050401), in a+6..a+9"),
            tw(e, 15570, 18, 3, "AL1: Immolate again 12 s later, in a+18..a+21"),
            tw(e, 17820, 14, 3, "AL2: Veil of Shadow 17820 at 15 s (`ale:47`, `ale:75-78` / rows 1050402), in a+14..a+17")]
    hd = "Measures W2 (at Alexei; W3 recorded), X1, AL1, AL2. AL3 (his death, slot 4) is read through GA1 in so-gandling."
    timer_card("so-alexei", "Alexei", "Scholomance: Lord Alexei Barov -- Immolate, Veil of Shadow (AL1, AL2)", U(ALEXEI),
               "boss_lordalexeibarovAI", "alexei", wins, 23, hd, 120)


AURA_Q = "spell 12038 is passive, hidden and not logged (attributes 464), so no `start` line ever comes (round 1, so-polkelt and so-corpses); the aura's proc 18270 on One is the read"
# Round 3 (so-corpses, C++ i1-20261107-093328): the proc 18270 is ppm 3 (spell_proc_event 12038), about one hit in ten, and the Unstable
# Corpse's window held three hits: 0x on a world whose aura was there. The corpses read the aura itself: `.list auras` lists passive and
# hidden auras too (Commands.cpp:1016-1063, one line "id: N eff: ..." per effect).
AURA_LIST_Q = "read by `.list auras` on the corpse (the server's list holds passive and hidden auras, Commands.cpp:1016-1063); round 3: the ppm-3 proc 18270 came 0x in a three-hit window"


def aura_list(mk, me, who):
    """A GM read of the selected unit's auras (`.list auras` takes the server's selection: the unit the pull picked), marks `mk`..`me`."""
    return [mark(mk), say(".list auras", "FALLBACK, a GM read: the %s's auras in the fight (the disease aura 12038)" % who), w(2), mark(me)]


def card_polkelt():
    n, e = POLKELT[0], POLKELT[1]
    wins = [E("spell 18270 by %d hit" % e, after="p", before="pe", mn=1,
              quote="PO1: the disease aura 12038 on himself at the pull (`pol:55-58` / rows 1090111), read by its proc 18270 on One from the pull mark: "
                    + AURA_Q),
            tw(e, 24928, 37, 3, "PO2: Volatile Infection 24928 at 38 s (`pol:50` / rows 1090101), in a+37..a+40"),
            tw(e, 8245, 44, 3, "PO3: Corrosive Acid 8245 at 45 s (`pol:51` / rows 1090102), in a+44..a+47"),
            tw(e, 18151, 34, 3, "PO4: Noxious Catalyst 18151 at 35 s (`pol:52` / rows 1090103), in a+34..a+37")]
    hd = "Measures W2 (at Polkelt; W3 recorded), X1, PO1-PO4. PO5 (his death, slot 5) is read through GA1 in so-gandling."
    timer_card("so-polkelt", "Polkelt", "Scholomance: Lorekeeper Polkelt -- the disease aura, Volatile Infection, Acid, Catalyst (PO1-PO4)", U(POLKELT),
               "boss_lorekeeperpolkeltAI", "polkelt", wins, 50, hd, 190)


def card_ravenian():
    n, e = RAVENIAN[0], RAVENIAN[1]
    wins = [tw(e, 15550, 23, 3, "RA1: Trample 15550 at 24 s (`rav:51` / rows 1050701), in a+23..a+26"),
            tw(e, 20691, 14, 3, "RA2: Cleave 20691 at 15 s (`rav:52` / rows 1050702), in a+14..a+17"),
            tw(e, 20691, 21, 3, "RA2: Cleave again 7 s later, in a+21..a+24"),
            tw(e, 25174, 39, 3, "RA3: Sundering Cleave 25174 at 40 s (`rav:53` / rows 1050703), in a+39..a+42"),
            tw(e, 10101, 31, 3, "RA4: Knock Away 10101 at 32 s (`rav:54` / rows 1050704), in a+31..a+34")]
    hd = "Measures W2 (at the Ravenian; W3 recorded), X1, RA1-RA4. RA5 (his death, slot 6) is read through GA1 in so-gandling."
    def back_in(st):
        """After the Knock Away (a+32) One walks back into reach as a player; the hop is the fallback. Round 2 (i2 083657): the knock threw
        One onto a ledge 10 yd up, the Ravenian could not reach him, the core's unreachable rule (Creature.cpp:1040-1120: no UpdateAI after
        3 s) froze his timers and the Sundering Cleave missed a+39..a+42."""
        st.actions = st.actions[:-2] + [
            hold_until("trtA", 30.5),
            until("return (not CheckInteractDistance('target', 2)) or GetTime() - trtA >= 35", every=0.25, mx=40,
                  c="the Knock Away is waited for: One thrown out of 11.1 yd, else a+35"),
            FACE, MELEE_ON,
            until(REACH, every=0.5, mx=4, face=True, c="One walks back to the Ravenian as a player (the hold walks him in), at most 2 s"),
            until(REACH, every=1, mx=2, sayc=".go creature %d" % RAVENIAN[2],
                  c=FALL_HOP % "the walk did not bring One back within 11.1 yd of the Ravenian after the Knock Away: the hop"),
            MELEE_OFF, hold_until("trtA", 44), mark("pe")]
        return st
    timer_card("so-ravenian", "Ravenian", "Scholomance: The Ravenian -- Trample, Cleave, Sundering Cleave, Knock Away (RA1-RA4)", U(RAVENIAN),
               "boss_theravenianAI", "ravenian", wins, 44, hd, 150, mid=back_in)


def card_malicia():
    n, e = MALICIA[0], MALICIA[1]
    setup = so_setup("Setup: a new Scholomance instance, the trash clear (SHEET 5.1), a walk to Malicia, the world proof (W2 at Malicia)",
                     "malicia", U(MALICIA), cls("boss_instructormaliciaAI"))
    acts = engage_here(n, e) + [hold_until("trtA", 18)] + hp_push(n, 60, "mh0", "mh") + [hold_until("trtA", 77), mark("pe")]
    wins = [E(att(e), after="p", before="pe", mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % n),
            no_trash("malicia", "p", "pe"),
            tw(e, 17831, 3, 3, "MA1: Call of the Grave 17831 at 4 s (`mal:54` / rows 1050501), in a+3..a+6"),
            tw(e, 11672, 7, 3, "MA2: Corruption 11672 at 8 s (`mal:55` / rows 1050502), in a+7..a+10"),
            tw(e, 11672, 31, 3, "MA2: Corruption again 24 s later, in a+31..a+34"),
            tw(e, 10929, 14, 3, "MA3: Renew 10929 on herself at 15 s (`mal:57` / rows 1050503), in a+14..a+17"),
            tw(e, 9889, 24, 3, "MA5: Healing Touch 9889 at 25 s (`mal:58` / rows 1050504), in a+24..a+27"),
            tw(e, 9889, 54, 3, "MA5: Healing Touch again 30 s later, in a+54..a+57"),
            tw(e, 10917, 20, 16, "MA4: three Flash Heals 10917, 5 s apart after a started cast (`mal:56`, `mal:102-118` / rows 1050511-1050513), in a+20..a+36", mn=3, mx=3),
            tw(e, 10917, 61, 15, "MA4: three Flash Heals again 30 s after the third, in a+61..a+76", mn=3)]
    st = Step("Pull", "Malicia is pulled as a player and fights One 77 s; her health is pushed to 60 % at a+18 so the heals have work (a guess: "
              "a Flash Heal on a full-health self may be refused)", acts, wins)
    hd = ("Measures W2 (at Malicia; W3 recorded), X1, MA1-MA5. MA6 (her death, slot 2) is read through GA1 in so-gandling. The SHEET's Timers and Heals "
          "steps are folded into Pull: a window cannot cross a step. MA4's Flash Heal windows lean on the 60 % push (SHEET question for the lab).")
    add("so-malicia", "Malicia", "Scholomance: Instructor Malicia -- Call of the Grave, Corruption, Renew, Flash Heals, Healing Touch (MA1-MA5)",
        finish(setup, [st, out_step(n, e, "Malicia dies to a gated GM kill")]), 330 + clear_est("malicia"), "both", [hd], trash_why=trash_why("malicia"))


def card_ras():
    n, e = RAS[0], RAS[1]
    setup = so_setup("Setup: a new Scholomance instance, the pack east of Ras cleared (Chill Nova throws One into it), a hop to Ras, the world proof "
                     "(W2 at Ras)", "ras", U(RAS),
                     cls("boss_rasfrostAI"), direct=True)
    be = [mark("rb"), pick(n, every=0.5, mx=16), say(".list auras", "FALLBACK, a GM read: Ras's auras before the pull"), w(3), mark("rbe")]
    st_be = Step("Before", "Before the pull Ras carries Ice Armor", be,
                 [E("id: 18100", "chat", after="rb", before="rbe", mn=1, quote="RF1: Ice Armor 18100 on himself out of combat (`ras:60` / rows 1050811)")])
    wins = [tw(e, 18100, 1, 3, "RF2: Ice Armor 18100 at 2 s in combat (`ras:53` / rows 1050801), in a+1..a+4"),
            tw(e, 21369, 7, 3, "RF3: Frostbolt 21369 at 8 s (`ras:54` / rows 1050802), in a+7..a+10"),
            tw(e, 21369, 15, 3, "RF3: Frostbolt again 8 s later, in a+15..a+18"),
            tw(e, 18763, 17, 3, "RF4: Freeze 18763 at 18 s (`ras:56` / rows 1050803), in a+17..a+20"),
            tw(e, 26070, 44, 4, "RF5: Fear 26070 at 45 s, retried until a cast starts (`ras:58` / rows 1050804), in a+44..a+48"),
            tw(e, 18099, 11, 3, "RF6: Chill Nova 18099 at 12 s (`ras:55` / rows 1050805), in a+11..a+14"),
            tw(e, 8398, 23, 3, "RF7: Frost Volley 8398 at 24 s (`ras:57` / rows 1050806), in a+23..a+26")]
    # r220: no clear trash in the Pull (Chill Nova's knockback lands One by the cleared pack); the hold keeps One's maximum health (at 21:43:01
    # it fell from 500000 to 2699 68 ms after a Cripple 11443 hit, and One died at a+39: Ras evaded before RF5 / RF8)
    st_pu = pull_step(n, e, 49, wins, "Ras is pulled as a player and fights One 49 s: the SHEET windows (Timers folded into Pull)", trash="ras", keep=True)
    ev = [stamp("trtE"), mark("e"), say(".gm on", "FALLBACK, the evade: One is not a target any more, Ras goes home (marked)"), w(1),
          pick(n, every=0.5, mx=16)] + at("trtE", 15, "q") + [say(".list auras", "FALLBACK, a GM read: Ras's auras at home"), w(3), mark("qe")]
    st_ev = Step("Evade", "GM on: Ras evades and is home with Ice Armor again", ev, [
        E("spell 18100 by 10508 hit on 10508", after="e", before="qe", mn=1, mx=1,
          quote="RF8: Ice Armor cast again after the evade, once (`ras:60` via `ScriptedAI.cpp:88-106` / rows 1050812, D14); read by the cast's hit: "
                "the aura held through the evade, so no `aura+` comes (round 1: the hit at e+0.1)"),
        E("id: 18100", "chat", after="q", before="qe", mn=1, quote="RF8: the auras at home hold 18100")])
    st_ou = out_step(n, e, "GM off, One walks back to Ras (the hold, into reach) and he dies to a gated GM kill", pre=GM_OFF, walk_in=True)
    hd = ("Measures W2 (at Ras; W3 recorded), X1, RF1-RF8. The Timers step is folded into Pull. The evade is `.gm on` alone (the unit loses its target); "
          "the death comes after a walk back. Ras has a patrol (movement 2): the hop goes to his live spot.")
    add("so-ras", "Ras", "Scholomance: Ras Frostwhisper -- Ice Armor, Frostbolt, Freeze, Fear, Chill Nova, Frost Volley, the evade (RF1-RF8)",
        finish(setup, [st_be, st_pu, st_ev, st_ou]), 320 + clear_est("ras"), "both", [hd], trash_why=trash_why("ras"))


# ================================================================ Gandling (two cards), Kirtonos
GANDLING = "Darkmaster Gandling"
GANDLING_E = 1853
# the six room bosses in the order of the kills (k1..k6); Alexei is the sixth, killed in the Call step
SIX = [THEOLEN, POLKELT, ILLUCIA, MALICIA, RAVENIAN, ALEXEI]
# trtgd (the Guards' kill loop) counts the guards' deaths in the combat log (trtGD: "Risen Guard dies.", one per death whoever kills, the
# Hateforge trtTD way, hq_cards.py) and says the GM hit only while a living Risen Guard is selected, at once after a counted death, else
# every 2 s; the count is read before the hit, so the loop for k ends before the guard k + 1 is hit. Round 3 counted a dead guard still
# selected (the client drops it); round 4 (C++ i2-20261107-104438) counted a guard selected alive on one tick and not on the next, but
# a dead target is replaced by its attacker at once (Hateforge round 1): the three 30000 died at gs+0.6, +1.6, +2.6 (10:53:26.7-28.7),
# each new guard was the selection before the next tick, only one death was counted (g1 at gs+3), the loops for 2 and 3 ran their
# 8 s each (g2 gs+11, g3 gs+20), ga2 read the open gate of a dead wave (RG5 red) and gk came at t1+33, after the second portal
# (17950 at t1+26.9, its 30004 wave at t1+28.8: the premise red, GA7's window empty). A k above the room's guard count (trtGN) passes.
ROOMS = [  # (x, y, z, gate guid, guard entry, guards, name)
    (250.0696, 0.3921, 84.8408, 43196, 30000, 3, "Polkelt's"), (181.4220, -91.9481, 84.8410, 43203, 30001, 4, "Theolen's"),
    (95.1547, -1.8173, 85.2289, 43184, 30002, 3, "Malicia's"), (250.0696, 0.3921, 72.6722, 35798, 30003, 3, "Illucia's"),
    (181.4220, -91.9481, 70.7734, 43188, 30004, 4, "Alexei's"), (106.1541, -1.8994, 75.3663, 43187, 30005, 3, "the Ravenian's")]
# the six room gates' entries (fork/1181dev sql/base gameobject: 43196 177376, 43203 177377, 43184 177375, 35798 177371, 43188 177373,
# 43187 177372), as the wire's `go~ <entry> state` lines name them
ROOM_GATE_ENTRIES = [177376, 177377, 177375, 177371, 177373, 177372]
LUA_SO = (
    "trtRP = { " + ", ".join("{ %g, %g, %g }" % (r[0], r[1], r[2]) for r in ROOMS) + " } "
    "trtGA = { " + ", ".join(str(r[3]) for r in ROOMS) + " } trtGN = { " + ", ".join(str(r[5]) for r in ROOMS) + " } "
    "function trtroom() if not (trtGX and trtGY and trtGZ) then trtRoom = nil return 'room in=no none' end local b, bd = nil, 1000000 "
    "for i = 1, 6 do local p = trtRP[i] local d = math.sqrt((trtGX - p[1]) ^ 2 + (trtGY - p[2]) ^ 2 + (trtGZ - p[3]) ^ 2) "
    "if d < bd then bd = d b = i end end "
    "if bd <= 15 then trtRoom = b - 1 return 'room in=yes roomis=' .. (b - 1) .. ' d=' .. math.floor(bd) end "
    "trtRoom = nil return 'room in=no d=' .. math.floor(bd) end "
    "function trtgate(tag, n) if trtRoom and (not n or trtGN[trtRoom + 1] == n) then "
    "SendChatMessage('.gobject info ' .. trtGA[trtRoom + 1], 'SAY') return tag .. ' sent=1 dead=' .. (trtGD or 0) .. ' roomis=' .. trtRoom end return tag .. ' sent=0' end "
    "if not trtGW then trtGW = CreateFrame('Frame') trtGW:RegisterEvent('CHAT_MSG_COMBAT_HOSTILE_DEATH') "
    "trtGW:SetScript('OnEvent', function() if string.find(tostring(arg1), 'Risen Guard dies', 1, true) then trtGD = (trtGD or 0) + 1 end end) end "
    "function trtgd(k) if trtkeep('Risen Guard') then return false end trtGD = trtGD or 0 "
    "if trtRoom and trtGN[trtRoom + 1] < k then return true end "
    "if trtGD >= k then return true end "
    "local alive = UnitExists('target') and UnitName('target') == 'Risen Guard' and not UnitIsDead('target') "
    "if alive then trtswing() "
    "if not trtGH or trtGD > (trtGHD or 0) or GetTime() - trtGH > 2 then trtGH = GetTime() trtGHD = trtGD SendChatMessage('.damage 50000 1 585', 'SAY') end "
    "return false end "
    "TargetByName('Risen Guard', true) if UnitExists('target') and UnitIsDead('target') then TargetNearestEnemy() end return false end "
    "return 'so helpers'")


def boss_die(t, mk):
    """A GM kill of a room boss (the Setup's .die): hop, name-gated pick, the mark right before the `.die`."""
    acts = trash_kill(t[2], [t[1]])
    acts.insert(len(acts) - 1, mark(mk))
    return acts


def gand_setup(text, clear=None):
    """W2 at Theolen (a hop), then the five room bosses before the last killed by `.die` (marks k1..k5). The trash clear first when `clear`."""
    acts, chk = head(60)
    a2, c2 = enter_so()
    acts += a2
    chk += c2
    if clear:
        a5, c5 = trash_clear(clear)
        acts += a5
        chk += c5
    th = SIX[0]
    acts += hop(th[2], "Theolen's spawn (%d), reached by a hop (the way in the hall is open)" % th[2], "hp0")
    a3, c3 = proof(th[0], th[1], cls("boss_theolenkrastinovAI"))
    acts += a3
    chk += c3
    acts.append(lua(LUA_SO, "the card's Lua: the room classes, the gate read, the guard tick"))
    for i, t in enumerate(SIX[:5], 1):
        acts += boss_die(t, "k%d" % i)
        chk.append(E("hp- %d 0/" % t[1], after="k%d" % i, before="su", mn=1, premise=True,
                     quote="k%d: the `.die` killed %s (the death handler feeds the instance); otherwise cannot judge" % (i, t[0])))
    return setup_step(text, acts, chk)


def call_step():
    """The sixth kill with One at Alexei's room, then the walk to the hall: GA1, GA2."""
    al = SIX[5]
    acts = boss_die(al, "k6") + [w(2)]
    acts += go_to("h", HALL[0], HALL[1], ".go xyz %g %g %g 289" % HALL, BOSS_TOL, "the hall (180.73 -9.44)", z=HALL[2])
    acts += [pick(GANDLING, every=0.5, mx=20)] + gps_unit("gg") + [lua("return trtnear('gand', %g, %g, 2)" % HALL[:2]), w(1), mark("gge"), clear_target()]
    chk = [F("seen 1853 hp", after="s1", before="k6", quote="GA1: Gandling is not in the map before the sixth death (`inst:136-138`)"),
           E("hp- %d 0/" % al[1], after="k6", before="gg", mn=1, premise=True, quote="k6: the `.die` killed Alexei; otherwise cannot judge"),
           E("seen 1853 hp", after="k6", before="gg", mn=1,
             quote="GA1: the sixth room boss's death summons Gandling in the hall (`inst:136-138`, `inst:344` / rows `10289332`)"),
           E("Y: ", "chat", after="gg", before="gge", mn=1, premise=True, quote="the `.gps` at Gandling answered; otherwise cannot judge"),
           E(GA1_AT[0], any_=GA1_AT[1:], after="k6", before="gg", mn=1,
             quote="GA1: he appears within 0.3 yd of the hall spot 180.73 -9.44 (the SHEET's summon point): the wire's first sight of him "
                   "(round 1: `.gps` read him after his first walk, 181.73 -6.58, while the wire saw him spawn at 180.7 -9.4)"),
           chat("School is in session!", "k6", "GA2: his spawn yell once (`gan:64` / broadcast 7145; a guess for the lab: the C++ says it from the constructor)", within=20)]
    return Step("Call", "The sixth room boss dies and Gandling stands in the hall", acts, chk)


def card_gandling():
    setup = gand_setup("Setup: a new Scholomance instance, a hop to Theolen (W2), then five of the six room bosses die by GM `.die` (marks k1..k5)")
    n, e = GANDLING, GANDLING_E
    acts = engage_here(n, e) + [keep_until("trtA", 6.5, n)] + hp_push(n, 2, "lh0", "h1", gate=KEEP_GATE % esc(n)) + [keep_until("trtA", 54, n), mark("pe")]
    wins = [E(att(e), after="p", before="pe", mn=1, premise=True, quote="Gandling fights One (the pull); otherwise cannot judge"),
            alive("p", "pe"),
            tw(e, 18702, 1, 3, "GA4: Curse 18702 at 2 s (`gan:83`, `gan:128` / rows 185303), in a+1..a+4"),
            tw(e, 15790, 3.5, 3, "GA5: Arcane Missiles 15790 at 4.5 s (`gan:81`, `gan:112` / rows 185301), in a+3.5..a+6.5"),
            tw(e, 22417, 11, 3, "GA6: Shadow Shield 22417 on himself at 12 s (`gan:82`, `gan:120` / rows 185302), in a+11..a+14"),
            F("start 17950 by 1853", after="h1", within=40,
              quote="GA10: no Shadow Portal 17950 at or below 3 % (`gan:134` / rows 289000 >= 4 %), h1 = the push to 2 % at about a+7, before the first portal at a+16")]
    st_pu = Step("Pull", "Gandling is pulled as a player; a GM push takes him to 2 % at about a+7 (before his first portal): the opening spells fire, no portal comes", acts, wins)
    st_ou = out_step(n, e, "Gandling dies to a gated GM kill", checks=[chat("dismissed", "d", "GA12: his death yell \"Class...dismissed.\" once (`gan:94` / rows 185322)", within=5)])
    hd = ("Measures W2 (at Theolen; W3 recorded), X1, GA1, GA2, GA4-GA6, GA10, GA12 and, through the six deaths in the Setup and the Call step, TH4, MA6, IL5, "
          "AL3, PO5, RA5 (each boss's death step feeds the instance: Gandling appears only if all six reached it). GM only for the setup (the six `.die`), the "
          "push and the gated kill. The SHEET's Timers and Low steps are folded into Pull (a window cannot cross a step). The hall has no trash within 40 yd "
          "and the six bosses are killed, not cleared. Expected red: possibly C++ GA2 (a guess for the lab).")
    add("so-gandling", "Gandling", "Scholomance: Darkmaster Gandling -- the six deaths, the summon, his opening spells, no portal at 2 % (GA1, GA2, GA4-GA6, GA10, GA12)",
        finish(setup, [call_step(), st_pu, st_ou]), 420, "both", [hd], trash="n/a", trash_why=NO_CLEAR)


KEEP_GATE = "if trtkeep('%s') then return false end "


def gates_read(prefix):
    """All six gates read: marks <prefix>0..5, the end mark <prefix>e."""
    acts = []
    for i, r in enumerate(ROOMS):
        acts += door_read(r[3], "%s%d" % (prefix, i))
    return acts + [mark(prefix + "e")]


def card_gandling_rooms():
    setup = gand_setup("Setup: a new Scholomance instance, the trash clear (SHEET 5.1), a hop to Theolen (W2), five of the six room bosses die by GM `.die`",
                       clear="rooms")
    n, e = GANDLING, GANDLING_E
    # --- Pull: the six gates open, the pull, the portal (t1), the room, the gate, the guards
    acts = gates_read("pg") + engage_here(n, e) + [keep_until("trtA", 14, n),
        wait_for("wire", "seen 3000", 30, after="a", c="the portal is waited for from the pull by its room's guards (any of 30000-30005), "
                 "so a cast that failed still lets the rest be judged: rows 2890010 step 0 (TryToCast, no CF_INTERRUPT_PREVIOUS) refuses "
                 "17950 inside the Arcane Missiles channel 15790 and the teleport and wave come all the same (w1-20261107-121349); "
                 "the C++ CastSpell (`gan:148`) breaks the channel and casts (i1-20261107-082144, 0.2 s into it). GA7 reads the cast"), mark("t1"),
        lua("trtT1 = GetTime() return 'stamp t1'"), w(3.5)] + gps_self("rm") + [lua("return trtroom()", "the room by the nearest teleport point (3D)"),
        mark("rg"), lua("return trtgate('rg1')", "the gate of that room is read (a GM read)"), w(2), mark("pe")]
    wins = [E("GO State: 0", "chat", after="pg0", before="pge", mn=6, quote="RG1: the six gates are open before the portal (0 before t1)"),
            E(att(e), after="p", before="pe", mn=1, premise=True, quote="Gandling fights One (the pull); otherwise cannot judge"),
            alive("p", "pe"),
            tw(e, 17950, 15, 3, "GA7: Shadow Portal 17950 at 16 s (`gan:84`, `gan:134-148` / rows 185324), in a+15..a+18; the C++ casts it "
                                "inside Arcane Missiles 15790 too (the channel breaks), so a missing cast with the wave come is a rows defect (2890010 step 0)"),
            E("in=yes", "lua", after="rm", within=6, mn=1, quote="GA8: One stands within 15 yd of one of the six teleport points 4 s after the cast (`gan:150-161` urand(0,5) / rows 2890010)"),
            E("GO State: 1", "chat", after="rg", within=3, when=["rg1 sent=1"], when_log="lua", mn=1,
              quote="RG1: that room's gate is shut at t1+4 (`gan:163`, `inst:222-230` / rows 2890002-2890007)"),
            E("attack start by 30000 on ", any_=[ATT_ANY % x for x in range(30001, 30006)], after="a", before="pe", mn=1,
              quote="RG2: a Risen Guard of that room attacks One within 6 s of the port (`gan:164-298`)")]
    for i, r in enumerate(ROOMS):
        wins.append(E("seen %d hp" % r[4], after="a", before="pe", mn=r[5], per_unit=True, when=["roomis=%d" % i], when_log="lua",
                      quote="RG2: %d Risen Guards (%d) of %s room at t1+4 (`gan:164-298`; rows 2890002-2890007)" % (r[5], r[4], r[6])))
    st_pu = Step("Pull", "Gandling is pulled as a player; his first Shadow Portal takes One to one of the six rooms: the room, its gate shut, its guards", acts, wins)

    # --- Guards: the wave dies to GM hits said at once and the gate is read, all before the second portal (GA7: 20-35 s after the
    # teleport it moves One to a new room with a new wave; round 2, both worlds: the swing kills took 60-150 s, One was ported 4-8 times,
    # the kill count mixed rooms and ga2 read the t1 room's gate after its third wave). Then the hold to t1+40 reads GA7 in this step.
    ga = [lua("trtGD = 0 trtGH = nil trtGHD = nil return 'guards'", "the combat log's Risen Guard death count starts here"), mark("gs"),
          lua("return 'room2 roomis=' .. tostring(trtRoom)", "the room again for this step's windows"), MELEE_ON]
    for k in (1, 2, 3, 4):
        ga.append(until("return trtgd(%d)" % k, every=0.5, mx=16 if k < 4 else 6, mk="g%d" % k,
                        c="FALLBACK: each guard dies to a GM hit (spell form) said from Lua once it is selected: the next portal (20-35 s "
                          "after the teleport) would move One before swings kill the wave (round 2)" if k == 1 else None))
        if k == 2:
            ga += [mark("ga2"), lua("return trtgate('ga2', 3)", "a 3-guard room: the gate is read after the second death"), w(1)]
        if k == 3:
            ga += [mark("ga3"), lua("return trtgate('ga3', 4)", "a 4-guard room: the gate is read after the third death"), w(1.5),
                   w(0.5), mark("gb3"), lua("return trtgate('gb3', 3)", "a 3-guard room: the gate is read 2 s after the last death"), w(1)]
        if k == 4:
            ga += [mark("gk"), w(2), mark("gb4"), lua("return trtgate('gb4', 4)", "a 4-guard room: the gate is read 2 s after the last death"), w(1)]
    ga += [MELEE_OFF, mark("ge"), keep_until("trtT1", 40, "Risen Guard"), mark("g7")]
    gw0 = [alive("gs", "ge"),
           F("seen 3000", after="gs", before="gk", premise=True,
             quote="no next portal's wave came before the room's last guard was counted (the second portal is 20-35 s after the teleport, GA7); "
                   "otherwise the deaths counted mix two rooms and RG5 cannot be judged. The gate reads after it read the first room's gate by its "
                   "guid (trtRoom is not read again until Evade), so a wave after gk spoils none of them"),
           E("spell 17950 by 1853 hit", any_=["seen 3000"], after="gk", before="g7", mn=1,
             quote="GA7: the second portal t1+22..t1+37 (`gan:134-148`; the next cast 20-35 s after the teleport), read from gk (the room's last "
                   "guard counted, about t1+19; the premise above forbids the new wave from gs to gk) to g7 (the hold to t1+40 on the clock "
                   "trtT1) by its hit on One or by its new wave (a far cast sends no `start` line). Round 3: the window g21..g7 had no length "
                   "(both holds were past when the kill loops ended at t1+43); a window cannot start on t1 (set in Pull, lint window-step)")]
    gw = [E("GO State: 1", "chat", after="ga2", within=3, when=["ga2 sent=1"], when_log="lua", mn=1,
            quote="RG5: the gate stays shut after the second of three guards (`inst:231-239` / rows 289306-289317)"),
          E("GO State: 1", "chat", after="ga3", within=3, when=["ga3 sent=1"], when_log="lua", mn=1,
            quote="RG5: the gate stays shut after the third of four guards"),
          E("GO State: 0", "chat", after="gb3", within=3, when=["gb3 sent=1"], when_log="lua", mn=1,
            quote="RG5 / T6: the gate is open 2 s after the third of three guards (`inst:231-239`, the guards' death row 3000001 and kin)"),
          E("GO State: 0", "chat", after="gb4", within=3, when=["gb4 sent=1"], when_log="lua", mn=1,
            quote="RG5 / T6: the gate is open 2 s after the fourth of four guards")]
    for tag, k in (("ga2", 2), ("ga3", 3), ("gb3", 3), ("gb4", 4)):
        gw.append(E("%s sent=1 dead=%d " % (tag, k), "lua", after=tag, within=2, mn=1, when=["%s sent=1" % tag], when_log="lua", premise=True,
                    quote="the gate read %s came with %d deaths counted (`dead=%d`; round 4: one counted of three); otherwise RG5 "
                          "cannot be judged" % (tag, k, k)))
    for i, r in enumerate(ROOMS):
        gw.append(E("hp- %d 0/" % r[4], after="gs", before="ge", mn=r[5], per_unit=True, when=["roomis=%d" % i], when_log="lua", premise=True,
                    quote="RG4: all %d Risen Guards (%d) of %s room died (GM hits said at once, FALLBACK); otherwise cannot judge" % (r[5], r[4], r[6])))
    st_gu = Step("Guards", "One kills the room's guards: the gate stays shut until the last one", ga, gw0 + gw)

    # --- Evade: the second portal, the new room, GM on, the guards despawn, all six gates open
    ev = [mark("ev0")]
    ev += gps_self("rm2") + [lua("return trtroom()"), mark("rg2"), lua("return trtgate('rg2')"), w(0.5), stamp("trtE"), mark("e"),
                             say(".gm on", "FALLBACK, the evade: One is not a target any more (marked)"), w(1),
                             lua("return 'room3 roomis=' .. tostring(trtRoom)", "the room again for the despawn windows")]
    ev += at("trtE", 15, "eg") + gates_read("ek")
    ew = [E("GO State: 1", "chat", after="rg2", within=3, when=["rg2 sent=1"], when_log="lua", mn=1,
            quote="RG1: the second room's gate is shut (RG6 is recorded when it is the first room's: 1 in 6)"),
          E("GO State: 0", "chat", after="ek0", before="eke", mn=6,
            quote="GA11: after the evade Gandling is home and all six gates are open (`gan:97-100`, `inst:172-195` / rows 185323), read at e+15")]
    for i, r in enumerate(ROOMS):
        ew.append(E("gone %d" % r[4], after="e", within=24, mn=r[5], per_unit=True, when=["roomis=%d" % i], when_log="lua",
                    quote="RG3: the %d guards of %s room despawn out of combat (%d s; `gan:164`)" % (r[5], r[6], 10 if i == 5 else 15)))
    st_ev = Step("Evade", "One is in the second portal's room (read in Guards); GM on: Gandling evades, the guards despawn, all six gates open", ev, ew)

    # --- Again: back to the hall, a second pull, the third portal
    ag = heal() + hop_hall("the gates are open after the FAIL; no door is passed") + engage_here(n, e, "p2", "a2") + [keep_until("trtA", 14, n),
        wait_for("wire", "seen 3000", 30, after="a2", c="the third portal by its room's wave (on rows its cast may fail inside Arcane Missiles, see Pull)"),
        mark("t3"), w(3), mark("pe2")]
    aw = [E(att(e), after="p2", before="pe2", mn=1, premise=True, quote="Gandling fights One again after the evade (the pull); otherwise cannot judge"),
          alive("p2", "pe2"),
          tw(e, 17950, 15, 3, since="p2", q="GA7: the Shadow Portal 17950 again at 16 s after the second pull, in a+15..a+18 (the cast itself, see Pull)")]
    st_ag = Step("Again", "GM off: One is back in the hall, Gandling is pulled again and ports One a third time", ag, aw)

    # --- Death: with a room gate shut, the gated kill; all six gates open
    # Round 3 (C++ i2-20261107-093330): the 12 s GM read of the six gates before the kill outlived One: Curse 18702 put his maximum
    # back to 2199, he died at 09:44:08.166 and Gandling evaded (`gan:97`) before the kill. Only the room's own gate is read now (the
    # third portal's room by the nearest point, about 3 s), the keep-alive runs again, and the kill follows.
    dt = [keep_now(), w(0.5)] + gps_self("dr") + [lua("return trtroom()", "the third portal's room by the nearest teleport point (3D)"), mark("dg"),
          lua("return trtgate('dg')", "that room's gate is read (a GM read)"), w(1.5), keep_now(), pick_alive(n, every=0.5, mx=16)] + \
        boss_kill(n, e, hold=4) + [w(2)] + gates_read("da")
    dw = [E("GO State: 1", "chat", after="dg", within=3, mn=1, premise=True,
            quote="the third portal's room gate is shut before the kill (one GM read; `dg sent=0`, no room within 15 yd, leaves it unread); "
                  "otherwise GA13 cannot be judged"),
          # r220 (i1-20261107-212834): the third room was 64-68 yd from Gandling and no health update for 1853 reached One after the
          # portal, though the kill landed (Shadow Shield, `attack stop by 1853`, `go~ 177375 state 1 -> 0`, GA13 green). His death opens
          # every room gate (`inst:172-195`); the room's own guards are not fought here, so a gate opening in d..de is his death's.
          E("hp- %d 0/" % e, any_=["go~ %d state 1 -> 0" % g for g in ROOM_GATE_ENTRIES], after="d", before="de", mn=1, premise=True,
            quote="the gated GM kill landed (FALLBACK): his death line, or (r220 i1: the third room 64-68 yd from him, no health update reached "
                  "One) a room gate opening (177371-177377), which only his death does here (`inst:172-195`); otherwise cannot judge"),
          # r220 review: his evade opens the same six gates (SetData FAIL from JustReachedHome, `gan:100-104`, `inst:178-199`), and round 3
          # (i2-20261107-093330) had One die and Gandling evade in this step; a gate opening is his death's only while One lives.
          F("hp- player 0/", after="dg", before="de", premise=True,
            quote="One lives from the gate read to the kill's end: his death makes Gandling evade, and the evade's FAIL opens the six gates as "
                  "the death does (`gan:100-104`, `inst:178-199`), so the gate half of the kill's premise would not tell them apart; otherwise "
                  "cannot judge"),
          E("GO State: 0", "chat", after="da0", before="dae", mn=6,
            quote="GA13: after his death all six gates are open (`gan:92`, `inst:172-195` / rows 185322), read right after the kill")]
    st_de = Step("Death", "One, still in the room, has Gandling killed by a gated GM hit: all six gates open", dt, dw)
    hd = ("Measures W2 (at Theolen; W3 recorded), X1, GA7, GA8, GA11, GA13, RG1-RG5, T6, RG6 (recorded: the second room may equal the first). The Call step is "
          "so-gandling's (the five `.die` in the Setup, the sixth in Call, GA1/GA2 read there too). The SHEET's Guards/Portal2 steps are folded (the room is "
          "classified in Lua by the nearest teleport point in 3D; a clause that depends on the room is guarded by that room's tag). The gate reads are GM reads "
          "of `.gobject info`. Guesses for the lab: Gandling may evade once One is ported (his threat on One is cut by 100 %, section 4: then so-gandling-rooms "
          "takes a grouped Two); the six gates start open. The guards 30000-30005 are all named Risen Guard (creature_template, Opus review). The Guards kill by GM hits at once (the next portal moves One 20-35 s after the teleport; round 2) and One stays in the room for the second portal "
          "(GA7 read in Guards); the Evade starts in that room. Expected reds: none.")
    add("so-gandling-rooms", "Gandling", "Scholomance: Darkmaster Gandling -- the portal, the six rooms, the guards and their gates, the evade (GA7, GA8, GA11, GA13, RG1-RG5)",
        finish(setup, [call_step(), st_pu, st_gu, st_ev, st_ag, st_de]), 900 + clear_est("rooms"), "both", [hd], trash_why=trash_why("rooms"))


def hop_hall(why):
    return [say(".go xyz %g %g %g 289" % HALL, "FALLBACK: back to the hall by a hop: " + why), w(3)]


# ---------------------------------------------------------------- Kirtonos
KIRT = "Kirtonos the Herald"
BRAZIER, KGATE = 43208, 18892
# Opus review F5: the brazier (175564, a button) carries lock 1179, whose key is item 13523 Blood of Innocents (Lock.dbc 1179: type 1,
# index 13523; item_template 13523 spell 3366 Opening, one charge, unique). The C++ summon is GOOpen (go_brazier_herald), which only the
# open-lock spell calls (SpellEffects.cpp EffectOpenLock -> OnGameObjectOpen); a bare CMSG_GAMEOBJ_USE runs the rows' gameobject_scripts
# but never GOOpen, so the old `use` verb would have been red on a C++ world for the card's own reason. A player puts the Blood on the
# brazier: the card adds one before each use and right-clicks the brazier (the client opens a key lock by the key's spell).
# Round 1 (so-kirtonos i1-20261107-063853): GetItemCount is a nil global in benilla (lua [err]), so the bag is scanned (trtcount) and
# the count is recorded only; the use is proven by the wire's `spell 3366 by player hit on 175564` (06:44:33.8, the brazier went
# `go~ 175564 state 1 -> 0`).
BLOOD = 13523
BLOOD_N = "return 'blood=' .. trtcount(%d)" % BLOOD


def blood_use(mk, c):
    """One Blood of Innocents into the bag (FALLBACK, a GM add), its count read (1), the right-click on the brazier, the count after (0)."""
    return [SELF_PICK, w(0.5), say(".additem %d" % BLOOD, "FALLBACK, setup: the Blood of Innocents (13523), the key of the brazier's lock 1179"), w(1.5),
            mark(mk + "k"), lua(BLOOD_N, "the key is in the bag"), w(0.5), mark(mk), click_object(BRAZIER, c)]


def blood_spent(mk, within=10):
    return E("spell 3366 by player hit on 175564", after=mk, within=within, mn=1, premise=True,
             quote="One's Opening (3366, the Blood of Innocents' spell) hit the brazier: the lock was opened by its key, the use ran (round 1: "
                   "cast 5 s, hit at u+5); otherwise cannot judge")


def blood_read(mk):
    return [mark(mk + "s"), lua(BLOOD_N, "the key after the use")]


def kirt_landed(after):
    """The hold for Kirtonos's landing: base 1050601 (on his spawn) adds unit flags 33554434 (NOT_SELECTABLE | NON_ATTACKABLE) for his
    intro flight; 1050618 at waypoint 18 removes them with his roar (emote 15), about 34 s after the summon (round 2: the Out step's pick
    and kill ran inside the flight on both worlds and the kill was never said)."""
    return [wait_for("wire", "emote 15 by 10506", 45, after=after, c="the hold for his landing (base 1050601 / 1050618)"), w(1)]


def card_kirtonos():
    acts, chk = head(60)
    a2, c2 = enter_so()
    acts += a2
    chk += c2
    corpse = [g for g, e in CLEAR["kirtonos"] if e == 10481][0]
    a5, c5 = trash_clear("kirtonos", proof_at=corpse, classes=cls("npc_reanimated_corpseAI"))
    acts += a5
    chk += c5
    acts += go_to("b", 325.12, 93.64, ".go xyz 325.12 93.64 101.64 289", BOSS_TOL, "the brazier (43208)", z=101.64)
    setup = setup_step("Setup: a new Scholomance instance, the trash clear with the world proof at a Reanimated Corpse (W2; Kirtonos is base EventAI on both worlds), "
                       "a walk to the brazier", acts, chk)
    u = list(GM_OFF) + door_read(KGATE, "g0") + blood_use("u", "One puts the Blood of Innocents on the brazier (a right-click with the key in the bag)") + [
        wait_for("wire", "seen 10506 hp", 15, after="u", c="the hold for Kirtonos (the Opening spell may take a cast)"), w(1)] + blood_read("u")
    u += door_read(KGATE, "g1") + [w(6), mark("ue")]
    uw = [F("seen 10506 hp", after="s1", before="u", quote="KI1: Kirtonos is not in the map before the use"),
          E("GO State: 0", "chat", after="g0", within=3, mn=1, quote="KI2: his gate 18892 is open before the use"),
          blood_spent("u"),
          E("seen 10506 hp", after="u", within=15, mn=1, quote="KI1: the brazier's use summons Kirtonos (`hbd:10-27` / rows 635-639)"),
          E("GO State: 1", "chat", after="g1", within=3, mn=1, quote="KI2: his gate shuts (`inst:196-203` / rows 639)"),
          E("shrill cry", "chat", after="u", before="ue", mn=1, quote="KI5: his intro emote \"Kirtonos the Herald lets out a shrill cry.\" (base 1050601)")]
    st_u = Step("Use", "One uses the brazier: Kirtonos appears, his gate shuts, he cries", u, uw)
    # Round 1: the second right-click was `click on <brazier> -> NoAction` and stopped the run (exit 3): the used brazier stays in state 0
    # while he lives, so a player has no second use (the C++ `hbd:14-18` guard is behind it). KI4 is read as a player sees it.
    s2 = door_read(BRAZIER, "u2") + [w(8), mark("u2e")]
    st_s = Step("Second", "While Kirtonos lives the brazier stays used (no second use for a player): nothing changes",
                s2, [E("GO State: 0", "chat", after="u2", within=3, mn=1,
                       quote="KI4: the brazier stays used (state 0) while he lives: a player cannot use it again (round 1: the click -> NoAction)"),
                     F("seen 10506 hp", after="u2", before="u2e", quote="KI4: no second Kirtonos appears while he lives (`hbd:14-18` / rows 635)"),
                     F("go~ 175564 state 0 -> 1", after="u2", before="u2e", quote="KI4: the brazier is not reset while he lives")])
    ev = kirt_landed("u") + [pick_alive(KIRT, every=0.5, mx=16), FACE, MELEE_ON] + reach() + [lua("return trtswing()")] + pull_loops() + [SWING_SETTLE, MELEE_OFF, w(3), stamp("trtE"), mark("e"),
          say(".gm on", "FALLBACK, the evade: One is not a target any more (marked)")] + at("trtE", 14, "ev") + door_read(KGATE, "g2") + door_read(BRAZIER, "b2") + [mark("eve")]
    evw = [E("gone 10506", after="e", before="ev", mn=1, quote="KI7: Kirtonos is gone from the map within 14 s of the evade (`inst:204-210` / rows 739-749)"),
           E("GO State: 0", "chat", after="g2", within=3, mn=1, quote="KI7: his gate is open after the evade"),
           E("GO State: 1", "chat", after="b2", within=3, mn=1, quote="KI7: the brazier is reset (state 1; the SHEET's value)")]
    st_e = Step("Evade", "Kirtonos fights One; GM on: he evades and is gone, the gate opens, the brazier resets", ev, evw)
    # round 3 (C++ i1-20261107-093328): the Evade's melee hold walked One after Kirtonos to X 317.1 Y 93.4, 8 yd off the brazier's spot,
    # and the Reuse click stopped the run `out of range`; the walk back to the first use's spot comes before the use
    re = go_to("b3", 325.12, 93.64, ".go xyz 325.12 93.64 101.64 289", BOSS_TOL, "the brazier (43208) again", z=101.64) + list(GM_OFF) + \
        blood_use("u3", "the reset brazier is used (a new Blood)") + [
        wait_for("wire", "seen 10506 hp", 15, after="u3", c="the hold for Kirtonos"), w(1)] + blood_read("u3") + [mark("u3e")]
    st_r = Step("Reuse", "GM off: the reset brazier summons Kirtonos again", re,
                [blood_spent("u3"), E("seen 10506 hp", after="u3", before="u3e", mn=1, quote="KI7: a new use summons him again")])
    st_d = out_step(KIRT, 10506, "Kirtonos lands, fights One and dies to a gated GM kill: his gate opens", pre=kirt_landed("u3"),
                    post=[w(3)] + door_read(KGATE, "g3"),
                    checks=[E("GO State: 0", "chat", after="g3", within=3, mn=1, quote="KI6: his death opens the gate (`inst:156-166` / rows 1050620)")])
    hd = ("Measures W2 (at a Reanimated Corpse of the clear: Kirtonos is base EventAI on both worlds, so his own class says nothing; W3 recorded), X1, KI1, KI2, "
          "KI4-KI7. KI3 (the sound) and KI8 (a reload) are not expressible. The use is a player's: the Blood of Innocents (13523, the key of lock 1179) "
          "is added (FALLBACK) and the brazier right-clicked; the spent key proves each use (Opus review F5: a bare use never calls the C++ GOOpen). "
          "SO2 item 5 (his death sets slot 7 DONE on C++) changes no clause: the card ends at his death and KI6 reads the gate only. "
          "The Evade pulls him by a swing (a GM hit only if the walk-in has not).")
    add("so-kirtonos", "Kirtonos", "Scholomance: Kirtonos the Herald -- the brazier, his gate, the second use, the evade, the reuse (KI1, KI2, KI4-KI7)",
        finish(setup, [st_u, st_s, st_e, st_r, st_d]), 480 + clear_est("kirtonos"), "both", [hd], trash_why=trash_why("kirtonos", "; W2 at the first Reanimated Corpse"))

# ================================================================ Jandice, Blackwood, Vectus, the corpses
JANDICE = ("Jandice Barov", 10503, 48807, 268.22, 73.63, 95.92)
JR = ("TargetByName('Jandice Barov', true) return UnitName('target') == 'Jandice Barov' and not UnitIsDead('target') "
      "and UnitCanAttack('player', 'target') and true or false")
JTAG = ("TargetByName('Jandice Barov', true) local ok = UnitName('target') == 'Jandice Barov' and not UnitIsDead('target') "
        "and UnitCanAttack('player', 'target') return '%s=' .. (ok and 1 or 0)")


def gm_hit_once(name, dmg, flag, why):
    """One GM hit (spell form) at a selected living `name`, said once (the flag is set on the tick that sees him selected)."""
    n = esc(name)
    return [lua("trtF%s = nil return 'flag %s'" % (flag, flag)),
            until("if trtF%s then return true end if UnitName('target') == '%s' and not UnitIsDead('target') then trtF%s = true return false end "
                  "TargetByName('%s', true) return false" % (flag, n, flag, n), every=1, mx=6, sayc=GM_HIT % dmg, c=why)]


def card_jandice():
    n, e = JANDICE[0], JANDICE[1]
    setup = so_setup("Setup: a new Scholomance instance, the trash clear (SHEET 5.1), a walk to Jandice, the world proof (W2 at Jandice)",
                     "jandice", U(JANDICE), cls("boss_jandicebarovAI"))
    st_pu = pull_step(n, e, 13, [tw(e, 16098, 9, 3, "JA1: Curse of Blood 16098 at 10 s (`jan` UpdateAI / rows 1050311), in a+9..a+12")],
                      "Jandice is pulled as a player and fights One 13 s: Curse of Blood", trash="jandice")
    # --- Hide: the hide, the illusions, the return, the two hits
    # JA11 (sc-st-chase, maleki-jandice-reads-20261109): `jan:126-143` returns before anything touches movement, so the C++ Jandice keeps chasing her victim
    # unseen and reappears next to him; the rows froze her where she hid (1050312 priority 5, command 43 0). One's own spot is read before the hide, a
    # player's walk to 257 76 (about 11 yd west of his spot) takes him away during the 3 s, and at her return her `.gps` is read at once
    # (r1 is the first pick that succeeds, ja2back follows it in the same frame) against One's own: the C++ distance is melee (6 yd or less), the rows'
    # about 6-16 yd less what she runs back. The wire cannot show it: a VISIBILITY_OFF unit gets no updates sent to the client.
    hi = [] + gps_self("ja0") + [lua("trtAX = trtGX trtAY = trtGY return 'ja0 ' .. tostring(trtAX) .. ' ' .. tostring(trtAY)", "JA11: One's spot before the hide")]
    hi += [lua("ClearTarget() return 'clear'", "client-only: the hide is read from the pick that fails"),
          wait_for("wire", "seen 11439 hp", 14, after="a", c="the first illusion of the hide (about a+15)"), mark("j1"), stamp("trtJ1"),
          pick("Illusion of Jandice Barov", every=0.5, mx=4), walk_to(257.0, 76.0, "JA11: One walks about 11 yd west while she is hidden, to a floor spot the entry path crosses (C5 r332: step_back from the illusion stopped at 4 yd in both modes, C3 at 6: a wall; a fixed point is the design change)"),
          lua("TargetByName('Jandice Barov', true) return 'ja6 name=' .. tostring(UnitName('target')) .. ' attack=' .. tostring(UnitCanAttack('player', 'target'))",
              "JA6: how she hides, recorded"),
          until(JR, every=0.5, mx=24, mk="r1"), lua("return 'ja2back'", "JA2: the first tick that picks her again (her return)")]
    # JA11: her `.gps` at once (the pick selected her), then One's own; 2D distance, and One must have moved 6 yd or more since `ja0` (else nelze posoudit): beyond her melee reach (5 yd), so a frozen rows Jandice must run at her return (C3 w1-20261109-102737: moved=6, her re-chase `move 10503 run to` at the return)
    hi += gps_unit("ja10") + [lua("trtJPX = trtGX trtJPY = trtGY return 'ja10 her ' .. tostring(trtJPX) .. ' ' .. tostring(trtJPY)", "JA11: where she is at her return")]
    hi += gps_self("ja11") + [lua("if not (trtAX and trtJPX and trtGX) then return 'ja11 noread' end local m = math.sqrt((trtGX - trtAX) ^ 2 + (trtGY - trtAY) ^ 2) "
                                 "local d = math.sqrt((trtGX - trtJPX) ^ 2 + (trtGY - trtJPY) ^ 2) return 'ja11 stepped=' .. (m >= 6 and 'yes' or 'no') .. ' moved=' .. math.floor(m) .. "
                                 "' near=' .. (d <= 6 and 'yes' or 'no') .. ' d=' .. math.floor(d)", "JA11: One's step (6 yd or more) and her distance to him at her return (6 yd or less is melee)")]
    hi += [w(1),
          lua(JTAG % "ja4", "JA4: she is back, selectable and hostile")]
    hi += gm_hit_once(n, 100, "1", "FALLBACK: JA5's first hit, a GM hit (spell form) of 100 at her, said once while she is selected") + [mark("h1"), w(3.5)]
    hi += gm_hit_once(n, 600, "2", "FALLBACK: JA5's second hit, 600 (over 500), said once") + [mark("h2"), w(3.5), hold_until("trtJ1", 13), mark("he")]
    hw = [E("seen 11439 hp", after="s2", before="he", mn=10, per_unit=True, quote="JA3: ten illusions (11439) summoned around her (`jan:148` / rows 368-377)"),
          E("ja2back", "lua", after="s2", anchor="seen 11439 hp", plus=2.5, within=2.5, mn=1,
            quote="JA2: she is back 3 s after the hide (`jan:117-152` / rows 2890013): the pick succeeds again 2.5..5 s after the wire's first "
                  "illusion (the hide's own tick; Opus review F9: anchored on the event, not on the mark the hold sets late under lag)"),
          E("ja4=1", "lua", after="r1", within=6, mn=1, quote="JA4: she is selectable and hostile again at r1+1 (`jan:117-126`, faction 14), read after JA11's two `.gps` reads (about 2.5 s)"),
          E("ja11 stepped=yes", "lua", after="r1", within=6, mn=1, premise=True,
            quote="JA11: One moved 6 yd or more (beyond her melee reach) away from his spot before the hide while she was hidden (the step back from an illusion; a wall stops it, r237); otherwise JA11 cannot be judged"),
          F("move 10503 run to", log="wire", anchor="seen 10503 hp", anchor_log="wire", plus=0, after="j1", within=2.5, when=["ja11 stepped=yes"], when_log="lua",
            quote="JA11: no re-chase after her return: on C++ and with the fix she is already at One, who stands still since his step ended (about j1+2.5 s), so the client sees no `move 10503 run to`; "
                  "the old rows' `43 1` at the return (2890013 p3) runs her from the frozen spot (GO-review C2). 231 records the return's `seen 10503 hp ... at x y` against One's `ja11` spot"),
          E("near=yes", "lua", after="r1", within=6, mn=1, when=["ja11 stepped=yes"], when_log="lua",
            quote="JA11: while hidden she keeps chasing her victim and is next to him at her return: her `.gps` at r1 is within 6 yd of One's (`jan:126-143` returns at once, no SetCombatMovement / MoveIdle / StopMoving in the hide `jan:158-181`, so the chase "
                  "generator runs on, its only exit is a changed victim, TargetedMovementGenerator.h:101). Red on a rows world before sc-st-chase: 1050312 priority 5 (command 43 0) froze her at her spot, about 12 yd from him"),
          E("start 15584 by 11439", after="j1", within=12, mn=1, quote="JA9: an illusion's Cleave 15584 in j1..j1+12 (`jan` illusion struct / rows 1143911)"),
          F("gone 11439", after="h1", within=3, quote="JA5: the illusions stay at the first 100 damage (`jan:101-113`; D9: a rows world drops them at the first hit)"),
          E("gone 11439", after="h1", before="he", mn=10, per_unit=True, premise=False,
            quote="JA5: the illusions go once she has taken more than 500 damage after her return (the second hit, 600)")]
    st_hi = Step("Hide", "At 15 s she hides and ten illusions appear; she is back 3 s later; two GM hits (100, then 600) take the illusions", hi, hw)
    # --- Evade-hidden: JA7. Opus review F6: the out-of-range port could never make her evade while hidden (her leash_range is 0, so the
    # core's leash never runs; a dungeon has no threat-area evade; the 24 s unreachable evade is far past the 3 s hide; and UpdateAI
    # returns before SelectHostileTarget while she is hidden): the card read her natural return 3 s later and passed on any world.
    # The evade is now `.npc evade` (OnLeaveCombat -> EnterEvadeMode -> Reset) said at once on her second hide, with her kept selected
    # since the hits (guess for the lab: the server's selection holds while she is unselectable). Premises: the command found her, and its
    # barrier answered within 2.8 s of the hide's first illusion (inside the 3 s hide), so a green JA7 is the reset's, not the return's.
    ev = [wait_for("wire", "seen 11439 hp", 45, after="he", c="her second hide (25 s after her return)"), mark("j2"),
          say(".gm on", "FALLBACK, JA7: GM on at her hide: SetGameMaster resends every visible unit's flags without NOT_SELECTABLE and keeps a "
                        "VISIBILITY_OFF unit in sight (Player.cpp:3489-3500, Unit.cpp:7087-7089), so One can pick her while she hides (round 2: the "
                        "client dropped her at the hide and `.npc evade` found no creature); One's fight stops (Player.cpp:3466-3467) but her "
                        "UpdateAI returns before SelectHostileTarget while hidden (`jan:128-141`), so nothing evades her before the command"),
          lua("ClearTarget() return 'clear'", "the client's old target goes, so the pick below sends a new selection (C5 r333 w1-20261109-115018: the client still "
                                              "had her from the hits, the pick sent nothing, and the server's selection was gone since her hide: `You should select a creature.`)"),
          pick(n, every=0.25, mx=8), w(0.3, "the client's pick reaches the server a frame late (C5 r332 w1: `.npc evade` said on the pick's tick answered `You should select a creature.`)"), mark("e"),
          say(".npc evade", "FALLBACK, JA7: her evade while hidden (`.npc evade` on the GM pick; OnLeaveCombat -> EnterEvadeMode -> Reset while Invisible)")] + \
         barrier("eb") + [mark("ebe")] + list(GM_OFF) + [clear_target(), w(3), mark("jr"), until(JR, every=1, mx=12), w(1),
                                                       lua(JTAG % "jv", "JA7: she is selectable and hostile after the reset")] + \
         [mark("npi"), say(".npc info", "FALLBACK, a GM read: her faction after the reset"), w(2)] + gps_probe("npg") + [mark("npe")]
    ew = [F("You should select a creature.", "chat", after="e", before="ebe", premise=True,
            quote="the `.npc evade` found her (the GM pick at her hide); otherwise JA7 cannot be judged"),
          E("X: ", "chat", after="s3", anchor="seen 11439 hp", plus=0, within=2.8, mn=1, premise=True,
            quote="the evade ran inside her 3 s hide: its barrier answered within 2.8 s of the hide's first illusion; otherwise the return, not the reset, would be read"),
          E("jv=1", "lua", after="jr", within=16, mn=1,
            quote="JA7: after an evade while hidden she is selectable and hostile again, 5 s past her own 3 s return (`jan:59-67`: the SO2 item 3 fix restores the hidden state in Reset / rows 1050314; D10)"),
          F("Faction Template: 35.", "chat", after="npi", before="npe", quote="JA7: her faction is not 35 (the hidden state) after the reset")]
    st_ev = Step("Evade", "On her second hide she is made to evade at once (`.npc evade`, FALLBACK); 5 s past her own return she is visible, selectable and hostile (JA7)", ev, ew)
    # --- Death: the next hide, the return, the kill
    dt = heal() + [pick_alive(n, every=0.5, mx=16), FACE, MELEE_ON] + reach() + [FACE, lua("return trtswing()", "the swing: the evade ended her fight, One pulls her again")] + \
         pull_loops() + [SWING_SETTLE, MELEE_OFF, wait_for("wire", "seen 11439 hp", 45, after="s4", c="her next hide (15 s after the new pull)"), mark("j3"),
          lua("ClearTarget() return 'clear'", "the held selection goes; a target change lands a frame late, so the pick waits 0.5 s (round 2: "
                                             "JR read the held Jandice in the same frame, r2 = j3 on both worlds, and the kill tabbed illusions)"),
          w(0.5), until(JR, every=0.5, mx=24, mk="r2"), w(1)] + boss_kill(n, e, hold=4)
    dw = [E("seen 11439 hp", after="s4", before="d", mn=10, per_unit=True, premise=True, quote="the ten illusions of this hide stood before the kill; otherwise cannot judge"),
          E("hp- %d 0/" % e, after="d", before="de", mn=1, premise=True, quote="the gated GM kill landed (FALLBACK); otherwise cannot judge"),
          E("gone 11439", after="d", within=4, mn=10, per_unit=True, quote="JA8: her death removes the ten illusions (`jan:93-99` / rows 1050315)"),
          E("go+ 180794", after="d", within=4, mn=1, quote="JA8: Drop Journal 26096 at her death (`jan:93-99` / rows 1050315), read by the journal "
                                                           "object 180794 it places: 26096 is triggered and not logged (attributes 8388864), no `start` "
                                                           "line comes (round 1: `go+ 180794` at d+0.9)")]
    st_de = Step("Death", "At the next hide and return she dies to a gated GM kill: the illusions go, Drop Journal", dt, dw)
    hd = ("Measures W2 (at Jandice; W3 recorded), X1, JA1-JA9 (JA6 recorded), JA11 (she keeps chasing while hidden). JA10 is not expressible (One fights in melee). The SHEET's Pull / Hide / Return / Hits "
          "steps are folded: Pull is JA1, Hide holds the hide, the return and both hits (a window cannot cross a step). JA7's evade is `.gm on` at the second hide "
          "(a GM is sent her without NOT_SELECTABLE and keeps her in sight), a pick and `.npc evade` (FALLBACK); two premises prove it ran inside the hide; "
          "JA7 is read by TargetByName as a player and her faction (round 2: a non-GM client drops her selection at the hide). JA7 is expected green on both worlds (SO2 item 3 in 1181dev; "
          "rows 1050314); expected red on a rows world: JA5 (D9, the illusions go at the first hit).")
    add("so-jandice", "Jandice", "Scholomance: Jandice Barov -- Curse of Blood, the hide, ten illusions, the return, the hits, an out-of-range evade while hidden, her death (JA1-JA9)",
        finish(setup, [st_pu, st_hi, st_ev, st_de]), 360 + clear_est("jandice"), "both", [hd], trash_why=trash_why("jandice"))


# ---------------------------------------------------------------- Blackwood
BLACKWOOD = ("Lord Blackwood", 14695)
BW_SPAWN = (200.29, 151.78, 109.80)
BW_PULL = (221.36, 133.58, 109.64)
LUA_BW = ("trtP = { { 221.357, 133.582 }, { 221.076, 160.427 }, { 181.771, 159.967 }, { 181.937, 133.052 } } trtSQ = '' trtSN = 0 "
          "function trtsqv() trtSN = trtSN + 1 if trtGX then for i = 1, 4 do local dx = trtGX - trtP[i][1] local dy = trtGY - trtP[i][2] "
          "if dx * dx + dy * dy < 36 and not string.find(trtSQ, 'p' .. i, 1, true) then trtSQ = trtSQ .. 'p' .. i end end end end "
          "function trtsqr() return 'order=' .. trtSQ .. ' nvis=' .. math.floor(string.len(trtSQ) / 2) .. ' ord=' .. "
          "((string.find('p1p2p3p4p1p2p3', trtSQ, 1, true)) and 'ok' or 'bad') end return 'bwlua'")


def bw_poll(mk, every_n):
    return until("if UnitName('target') ~= 'Lord Blackwood' then TargetByName('Lord Blackwood', true) end trtsqv() return trtSN >= %d" % every_n,
                 every=2, mx=every_n + 3, sayc=".gps", mk=mk,
                 c="FALLBACK, a GM read: `.gps` at him every 2 s, read into the square record (BW1 / BW4)")


def card_blackwood():
    n, e = BLACKWOOD
    acts, chk = head(60)
    a2, c2 = enter_so()
    acts += a2
    chk += c2
    a5, c5 = trash_clear("blackwood")
    acts += a5
    chk += c5
    acts += go_to("sp", BW_SPAWN[0], BW_SPAWN[1], ".go xyz %g %g %g 289" % BW_SPAWN, BOSS_TOL, "his spawn spot (2353, the never-active event 81)", z=BW_SPAWN[2])
    acts += [SELF_PICK, w(0.5), say(".npc summon %d" % e, "FALLBACK, setup: spawn 2353 belongs to game event 81 which is never active: he is summoned at his spawn spot"), w(4)]
    a3, c3 = proof(n, e, cls("boss_lordblackwoodAI"))
    acts += a3
    chk += c3
    acts += [lua(LUA_BW, "the square record for his round")]
    setup = setup_step("Setup: a new Scholomance instance, the trash clear (SHEET 5.1), a hop to his spawn spot and a summon (FALLBACK), the world proof (W2 at Blackwood)", acts, chk)
    # --- Round: GM on, 60 s of .gps
    ro = list(gm_on()) + [pick(n, every=0.5, mx=16), lua("trtSQ = '' trtSN = 0 return 'round0'"), bw_poll("rr0", 31), lua("return trtsqr()"), w(0.5), mark("rr")]
    rw = [E("ord=ok", "lua", after="rr0", before="rr", mn=1, quote="BW1: the points are visited in the order of the round (`hbd:42-46`, `hbd:60-79` / rows 1469513, `rows:642-664`)"),
          E("nvis=3", "lua", any_=["nvis=4"], after="rr0", before="rr", mn=1, quote="BW1: at least three of the four round points (6 yd squares) are visited in 60 s")]
    st_ro = Step("Round", "GM on: Blackwood walks his round of four points; .gps every 2 s for 60 s", ro, rw)
    # --- Fight: out of melee first (Multi-Shot), then in melee (Shield Bash, no Multi-Shot)
    fi = [pick(n, every=0.5, mx=16)] + gps_unit("rg") + [
        lua("SendChatMessage('.go xyz ' .. trtGX .. ' ' .. trtGY .. ' ' .. trtGZ .. ' 289', 'SAY') return 'hopped'",
            "FALLBACK: One is ported to his live spot (the round carries him; no door is passed), then steps back 15 yd, still GM on"), w(3),
        pick(n, every=0.5, mx=16), A({"step_back": 15}, "BW2: One stands about 15 yd from him (GM on: round 1's `.gm off` at his spot drew him at once, "
                                                       "4.5 s before the pull mark)"), w(1),
        mark("rp"), CS_ARM] + list(GM_OFF) + [pick_alive(n, every=0.5, mx=16), FACE,
        until(IN_COMBAT, every=0.5, mx=8, c="a walk-in aggro at 15 yd is the pull if it comes"),
        until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c="FALLBACK: a ranged pull by a GM hit (spell form, 1 point): One has no range attack to pull from 15 yd"),
        wait_for("wire", att(e), 10, after="rp"), mark("ra"), CS_STAMP, hold_until("trtA", 5.5), mark("rm")]
    fi += rejoin(n) + reach() + [FACE, lua("return trtswing()", "the swing, in melee reach"), hold_until("trtA", 13), MELEE_OFF, mark("fe")]
    fw = [E(att(e), after="rp", before="fe", mn=1, premise=True, quote="Blackwood fights One (the ranged pull); otherwise cannot judge"),
          E("start 20735 by %d" % e, after="rp", within=8, mn=1, quote="BW2: Multi-Shot 20735 at a victim out of melee reach (`hbd:86-95` / rows 1469511; D15), from the pull; cast within a+4 once the attack line is in"),
          tw(e, 11972, 7, 3, "BW3: Shield Bash 11972 at 8 s (`hbd:63`, `hbd:96-102` / rows 1469512), in a+7..a+10", since="rp"),
          F("start 20735 by %d" % e, after="ra+9", within=3, quote="BW2: no Multi-Shot while One is in melee (a+9..a+12; the walk-in takes the first seconds)")]
    st_fi = Step("Fight", "One pulls from 15 yd: Multi-Shot; One walks in: Shield Bash and no Multi-Shot", fi, fw)
    # --- Evade: GM on, he resumes the round
    ev = [stamp("trtE"), mark("e"), say(".gm on", "FALLBACK, the evade: One is not a target any more (marked)")] + at("trtE", 15, "ev1") + [
        pick(n, every=0.5, mx=16), lua("trtSQ = '' trtSN = 0 return 'evpoll'"), bw_poll("ev2", 16),
        lua("return 'evn=' .. math.floor(string.len(trtSQ) / 2) .. ' ' .. trtsqr()"), w(0.5), mark("eve")]
    evw = [F("evn=0", "lua", after="ev1", before="eve", quote="BW4: after the evade he resumes his round: he stands on a round point's square in 30 s (`hbd:60-79` / waypoints; D16)"),
           E("evn=", "lua", after="ev1", before="eve", mn=1, premise=True, quote="the square record was read; otherwise cannot judge")]
    st_ev = Step("Evade", "GM on: Blackwood evades and resumes his round from e+15 (30 s of .gps)", ev, evw)
    st_de = out_step(n, e, "GM off: Blackwood dies to a gated GM kill", pre=GM_OFF)
    hd = ("Measures W2 (at Blackwood; W3 recorded), X1, BW1-BW4. His spawn 2353 belongs to game event 81, which is never active: the card summons him at his "
          "spawn spot (FALLBACK). The SHEET's Range and Melee steps are one step (a window cannot cross a step); the no-Multi-Shot window starts at a+9 because the walk-in "
          "takes the first seconds. The pull from 15 yd is a GM hit (FALLBACK). The round points are the four of `hbd:42-46`; squares are 6 yd. Trash count: this card's "
          "clear reads 67 spawns at his pull spot and spawn (the SHEET says 51).")
    add("so-blackwood", "Blackwood", "Scholomance: Lord Blackwood -- his round, Multi-Shot out of melee, Shield Bash, the evade (BW1-BW4)",
        finish(setup, [st_ro, st_fi, st_ev, st_de]), 600 + clear_est("blackwood"), "both", [hd], trash_why=trash_why("blackwood", "; he is summoned (event 81 never runs)"))


# ---------------------------------------------------------------- Vectus
VECTUS = ("Vectus", 10432, 48805, 143.48, 99.1, 104.66)
VK_DOOR = 43192
STUDENT = "Scholomance Student"
GAMBIT_SPOT = (128.5, 92.0)
# Round 1 (so-vectus i2-20261107-063853): the straight walk from the door's outer side (178.5 77.8) to the spot was `blocked at X 173.9
# Y 78.5` after 4.7 yd (the door's frame, north of its middle 77.94), so 17045 failed `reason 0x5e` (no spell focus in reach) and the
# whole room's clauses went with it. The Again step's walk from 173.4 77.2 went through (47.2 yd to 127.3 87.3, the Gambit then
# placed 177304 at 127.0 87.4). The walk now goes through the doorway along y 77.2 first; the hop is the FALLBACK (z a guess: Vectus
# stands at 104.66 and the door at 104.8, so 105.5 lets One drop onto the floor).
DOOR_LEGS = ((176.5, 77.2), (168.0, 77.2))
# FD2: the guess 105.5 was 3.77 yd over the floor 101.73 there (Ruinedkeep_Crypt_Instance.wmo); the hop is on the floor (_common/floor.py)
GAMBIT_HOP = FLOOR.go(289, GAMBIT_SPOT[0], GAMBIT_SPOT[1], 101.7, "GAMBIT_HOP")
LUA_USE = ("for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
           "if l and string.find(l, 'item:12368', 1, true) then UseContainerItem(b, s) return 'gambit used' end end end return 'gambit noitem'")
LUA_Q1 = ("for i = 1, GetNumQuestLogEntries() do local t, _, _, h, _, c = GetQuestLogTitle(i) "
          "if not h and t == \"Dawn's Gambit\" then return 'q1=' .. tostring(c) end end return 'q1=none'")


def to_gambit_spot(tag, why):
    return [walk_to(x, y, "the doorway's middle (y 77.2), west: round 1's straight walk stuck on the frame") for x, y in DOOR_LEGS] + \
        go_to(tag, GAMBIT_SPOT[0], GAMBIT_SPOT[1], GAMBIT_HOP, 4, why)


def gambit_cast(after, quote):
    return E("start 17045 by player", after=after, within=3, mn=1, premise=True, quote=quote)


def gambit_hit(after, quote):
    return E("spell 17045 by player hit", after=after, within=6, mn=1, premise=True, quote=quote)


GAMBIT_Q = ("the Gambit's spell 17045 hit (round 1: `cast failed 17045 reason 0x5e`, no focus in reach, and nothing of the room's "
            "event came); otherwise cannot judge")


def gambit(pre, step_mark):
    """The Gambit used at the focus: the item by a bag scan, the clock trtX; marks <pre>x ... Returns the actions."""
    return [mark(pre + "x"), stamp("trtX"), lua(LUA_USE, "One uses the item 12368 from his bag"), w(1)]


def card_vectus():
    n, e = VECTUS[0], VECTUS[1]
    acts, chk = head(60)
    a2, c2 = enter_so()
    acts += a2
    chk += c2
    a5, c5 = trash_clear("vectus")
    acts += a5
    chk += c5
    acts += [SELF_PICK, w(0.5), say(".additem 12368", "setup: the Dawn's Gambit item (SHEET 1.2)"), w(1),
             say(".additem 13873", "FALLBACK, setup: the Viewing Room Key (13873; Lock.dbc 1199 is type 1 with index 13873, item_template names it)"), w(1),
             say(".quest add 4771", "setup: the quest Dawn's Gambit, taken for Q1"), w(1)]
    acts += go_to("dr", 178.5, 77.94, ".go xyz 178.5 77.94 104.8 289", 4, "the outer side of the Viewing Room door (43192 stands at 174.38 77.94; Vectus and the "
                  "Gambit spot are west of it, so x 178.5 is the outside; 4 yd keeps One east of the door's plane)", z=104.8)
    a3, c3 = proof(n, e, cls("boss_vectusAI"))
    acts += a3
    chk += c3
    setup = setup_step("Setup: a new Scholomance instance, the trash clear (SHEET 5.1), the Gambit item, a key (a guess) and the quest, a walk to the Viewing Room door, the world proof (W2 at Vectus)",
                       acts, chk)
    # --- Door
    do = list(GM_OFF) + door_read(VK_DOOR, "d0") + [click_object(VK_DOOR, "the door is clicked (a locked object opens by its key)"),
                                                    lua("trtGO = nil return 'go reset'"),
                                                    until("return trtGO == 0", every=2, mx=6, sayc=".gobject info %d" % VK_DOOR,
                                                          c="FALLBACK, a GM read: the door's state every 2 s until open (the key's Opening may take a cast)")]
    do += door_read(VK_DOOR, "d1") + [
        lua("return 'keyok=' .. (trtGO == 0 and 1 or 0)", "whether the door opened"),
        until("return trtGO == 0", every=1, mx=2, sayc=".go creature 48949",
              c="FALLBACK: the door stayed shut: One is ported to the student 48949 inside the room, as a23v did; VD1 is then red (keyok=0)"), w(4)]
    dw = [E("GO State: 1", "chat", after="d0", within=3, mn=1, premise=True, quote="VD1: the door is shut before One's use; otherwise cannot judge"),
          E("GO State: 0", "chat", after="d1", within=3, mn=1,
            quote="VD1: the door is open after One's use with the key (lock 1199, key 13873; Opus review F8: the key is the data's, so a shut door is red, not n/a)")]
    st_do = Step("Door", "One clicks the Viewing Room door: it opens with its key (VD1)", do, dw)
    # --- Gambit
    ga = to_gambit_spot("gs", "the Gambit's standing spot (within 10 yd of the focus 176111)") + [w(1)] + gambit("", "x") + \
         at("trtX", 1.8, "xn1") + [until("return GetTime() - trtX >= 3.3", every=0.5, mx=5, sayc=".gobject near",
                                         c="FALLBACK, a GM read: the objects near One every 0.5 s while 177304 stands (placed when the 1.5 s cast "
                                           "ends, x+1.55, deleted 2 s later; round 2 on both worlds)"), w(1), mark("xn1e")] + \
         at("trtX", 5.5, "xn2") + [say(".gobject near", "FALLBACK, a GM read: the objects near One"), w(1.5), mark("xn2e")] + \
         at("trtX", 16, "xh") + [pick("Vectus", every=0.5, mx=8), lua("return 'vmax=' .. UnitHealthMax('target')", "VE3: Vectus's max health"), w(0.5)] + \
         at("trtX", 20, "xn3") + [say(".npc near 30", "FALLBACK, a GM read: the creatures within 30 yd (VE4)"), w(2)] + at("trtX", 24, "xe")
    gw = [gambit_cast("x", "One's Gambit 17045 starts at the spot (round 1: `cast failed 17045 reason 0x5e`, the walk stuck at the "
                       "door); otherwise cannot judge"),
          E("177304", "chat", after="xn1", before="xn1e", mn=1,
            quote="VE2: the Gambit object 177304 stands at x+1.8..x+2.8 (placed when the 1.5 s cast ends; `vec:106-122` / rows 1043212)"),
          E("go+ 177304", after="x", within=4, mn=1, quote="VE2: the object is placed (wire, round 2: x+1.55 on both worlds)"),
          F("177304", "chat", after="xn2", before="xn2e", quote="VE2: the object is gone at x+5.5 (deleted 2 s after it was placed)"),
          E("spell 18115", after="x+13", within=5, mn=16, per_unit=True, quote="VE3: Transform 18115 on every student at x+14 (`vec:106-164` / rows 2890103), in x+13..x+18"),
          E("What is this?! How dare you!", "chat", after="x+10", within=10, mn=1, mx=1, quote="VE3: Vectus yells \"What is this?! How dare you!\" once (`MonsterYell(6883)`)"),
          E("vmax=888", "lua", after="xh", within=3, mn=1, quote="VE3: his max health is set to 888 (`vec:156` / rows 2890103)"),
          E("48949", "chat", after="xn3", within=4, mn=1, quote="VE4: the student 48949 stands within 30 yd at x+20 (respawned for the Gambit; `vec:240-282` / rows 1047501)")]
    st_ga = Step("Gambit", "One uses Dawn's Gambit at the focus: the object, the transformed students, Vectus's yell and health, the student 48949", ga, gw)
    # --- Evade
    ev = [stamp("trtE"), mark("e"), say(".gm on", "FALLBACK, the evade: One is not a target any more (marked)")] + at("trtE", 15, "ev1") + [
        pick(STUDENT, every=0.5, mx=16), say(".list auras", "FALLBACK, a GM read: a student's auras at home (VE5; any student: all 16 carry 18115)"), w(3), mark("eve")]
    st_ev = Step("Evade", "GM on: the hostile students go home; a student still carries Transform 18115 (VE5)", ev,
                 [gambit_hit("x", GAMBIT_Q),
                  E("id: 18115", "chat", after="ev1", before="eve", mn=1, quote="VE5: a transformed student keeps 18115 after an evade (`vec:240-282` / rows 1047504, 1047505)")])
    # --- Respawn
    rs = [pick(STUDENT, every=0.5, mx=16)] + kill_named(STUDENT, 10475, hold=1) + [stamp("trtK"), mark("k1")] + at("trtK", 20, "rv1") + [
        pick_alive(STUDENT, every=0.5, mx=16),
        say(".list auras", "FALLBACK, a GM read: a living student's auras 20 s after the kill (VE5; round 3: `pick` kept the killed student, whose corpse "
            "a GM still sees, and read `0 auras`)"), w(3), mark("rve")]
    # Round 3 (C++ i1-20261107-093328): a killed transformed student is despawned (`vec:280`) and its spawntime is 18000 s, so no kill comes
    # back within a card; the respawn of VE5 is 48949's scripted one at the transform's hit (`vec:231-235` ForcedDespawn + Respawn,
    # `vec:284-288` JustRespawned adds 18115 again): its aura line came at x+16.5 (09:39:57.063), in the same tick's packets as the other
    # students' (no `gone` / `seen` of 48949: the despawn and the respawn fall in that tick). The line cannot tell the cast's aura from the
    # re-add; it is 48949's state after the tick (Opus review of fff4d8111; the rows' respawn and re-add are 1047501 / 1047504).
    st_rs = Step("Respawn", "GM still on (One stands by the hostile Vectus): a student dies to a gated GM kill; 20 s later a living student still carries 18115; "
                 "the student 48949, respawned by the transform's hit, carried it again", rs,
                 [gambit_hit("x", GAMBIT_Q),
                  E("id: 18115", "chat", after="rv1", before="rve", mn=1, quote="VE5: a transformed student keeps 18115 after a student's kill (`vec:255-282` / rows 1047503)"),
                  E("aura+ 10475 18115 x1 [0xf1300028eb00bf35]", after="x+13", within=5, mn=1,
                    quote="VE5: the student 48949 carries 18115 after its respawn at the transform's hit (`vec:231-235`, `vec:284-288` / rows 1047501, 1047504), "
                          "in x+13..x+18: the despawn and the respawn fall in the transform's tick, so the line is 48949's state after it")])
    # --- Pull
    st_pu = pull_step(n, e, 17, [
        E(att(10475), after="p", before="pe", mn=3, per_caster=True, quote="VE6: every student attacks One at Vectus's pull (`vec` Aggro / rows 1043214), at least three of them"),
        tw(e, 18399, 1, 3, "VE9: Flamestrike 18399 at 2 s (`vec:73`, `vec:183-189` / rows 1043215), in a+1..a+4"),
        tw(e, 16046, 13, 3, "VE10: Blast Wave 16046 at 14 s (`vec:74`, `vec:192-198` / rows 1043216), in a+13..a+16")],
        "Vectus is pulled as a player and fights One 17 s: the students, Flamestrike, Blast Wave", trash="vectus")
    # --- Death
    dt = rejoin(n) + hp_push(n, 5, "vh0", "vh") + boss_kill(n, e, hold=3) + [MELEE_OFF, w(2), lua(LUA_Q1, "Q1: the quest-log entry of Dawn's Gambit"), w(1), mark("qe")]
    dw = [E("hp- %d 0/" % e, after="vh0", before="de", mn=1, premise=True,
            quote="Vectus died after the push (the gated GM kill, FALLBACK; round 3: One's held swing killed him at 888 max health 1 s before `d`); "
                  "otherwise cannot judge"),
          gambit_hit("x", "the Gambit's spell 17045 hit: its effect 16 is the quest's event half (4771 SpecialFlags 2, 'Place Dawn's Gambit'; "
                     "round 1's q1=nil came with the failed cast); otherwise Q1 cannot be judged"),
          E("q1=1", "lua", after="de", before="qe", mn=1, quote="Q1: Vectus's death completes Dawn's Gambit (4771: the Gambit's event and his kill, "
                                                                "ReqCreatureOrGOId 10432)")]
    st_de = Step("Death", "Vectus is pushed to 5 % and dies to a gated GM kill: the quest is complete", dt, dw)
    # --- Again
    ag = [SELF_PICK, w(0.5), say(".additem 12368", "setup: a second Gambit item"), w(1)] + go_to("g2", GAMBIT_SPOT[0], GAMBIT_SPOT[1], GAMBIT_HOP, 4,
          "the Gambit's standing spot again") + [w(1)] + \
         gambit("g2", "x2") + [w(22), mark("x2e")]
    st_ag = Step("Again", "A second Gambit: it runs once per instance, nothing is transformed again (VE11)", ag,
                 [F("spell 18115", after="g2x", before="x2e", quote="VE11: the Gambit runs once per instance: no Transform 18115 after the second use (`vec:106-122`, `m_uiGambitEvent_Timer` / rows 10289338 slot 21)"),
                  E("gambit used", "lua", after="g2x", within=3, mn=1, premise=True, quote="the second use was made from the bag; otherwise cannot judge")])
    hd = ("Measures W2 (at Vectus; W3 recorded), X1, VE2-VE6, VE9-VE11, VD1, Q1. VE1, VE7, VE8, VD2 and VD3 are not expressible. The key of the Viewing Room door is "
          "13873 Viewing Room Key (Lock.dbc 1199, `.additem`, FALLBACK); when the door stays shut VD1 is red and the card ports One to student 48949 to go on. The "
          "outer side of the door (178.5 77.9) is east of it (the door at 174.4, Vectus and the Gambit spot west). VE5 is read on any student (all carry 18115). The SHEET's Reads, Evade and Respawn: the reads are folded into Gambit / Evade / Respawn. "
          "Trash count: this card's clear reads 37 spawns, all outside the room (the SHEET says 42).")
    add("so-vectus", "Vectus", "Scholomance: Vectus, Marduk and the students -- the door, Dawn's Gambit, the transformed students, the evade, Flamestrike, Blast Wave, the quest (VE2-VE6, VE9-VE11, VD1, Q1)",
        finish(setup, [st_do, st_ga, st_ev, st_rs, st_pu, st_de, st_ag]), 480 + clear_est("vectus"), "both", [hd], trash_why=trash_why("vectus"))


# ---------------------------------------------------------------- the corpses
UNSTABLE = ("Unstable Corpse", 10480, 48939, 270.09, 2.27, 85.31)
REANIM = ("Reanimated Corpse", 10481, 48363, 267.65, 8.46, 85.31)
TUTOR = ("Spectral Tutor", 10498, 48960, 170.96, 132.66, 109.67)


def co_samples(prefix, t0):
    """Lua samples of the selected corpse's health every 2 s from the stamp `t0`: marks <prefix>s.. ; returns the actions."""
    acts = []
    for s in (2, 4, 6, 8):
        acts += at(t0, s, "%sc%d" % (prefix, s)) + [lua("return 'cp=' .. UnitHealth('target') .. '/' .. UnitHealthMax('target')")]
    acts += at(t0, 11.5, prefix + "cm") + [lua("return 'cpm=' .. (UnitHealth('target') == UnitHealthMax('target') and 1 or 0)", "CO4: the health is back to full"), w(0.5)]
    return acts


def card_corpses():
    n1, e1 = UNSTABLE[0], UNSTABLE[1]
    n2, e2 = REANIM[0], REANIM[1]
    n3, e3 = TUTOR[0], TUTOR[1]
    setup = so_setup("Setup: a new Scholomance instance, the trash clear (SHEET 5.1), a walk to the Unstable Corpse, the world proof (W2 at the Unstable Corpse)",
                     "corpses", U(UNSTABLE), cls("npc_unstable_corpseAI"))
    # --- Unstable
    un = engage_here(n1, e1, read_pick=True) + [hold_until("trtA", 1)] + aura_list("ul", "ule", "Unstable Corpse") + [hold_until("trtA", 4), mark("pe")] + \
        boss_kill(n1, e1, hold=4)
    rk = ("%.1f" % clear_r("corpses", 48943)).rstrip("0").rstrip(".")
    uw = [E("pick alive %s" % n1, "lua", after="p", before="pk", mn=1, premise=True,
            quote="a living Unstable Corpse (48939's) is selected after `.gm off` (the second pass's clear at Reanimated Corpse 48943 reaches "
                  "%s yd, 2 yd short of it, KEEP); otherwise there is none to pull and the card cannot judge" % rk),
          E(att(e1), after="p", before="pe", mn=1, premise=True, quote="the Unstable Corpse fights One (the pull); otherwise cannot judge"),
          E("id: 12038", "chat", after="ul", before="ule", mn=1, quote="CO1: the disease aura 12038 on himself at the pull (`tra:9`, `tra` Aggro / rows 1048001): " + AURA_LIST_Q),
          E("hp- %d 0/" % e1, after="d", before="de", mn=1, premise=True, quote="the gated GM kill landed (FALLBACK); otherwise cannot judge"),
          E("spell 17689 by %d hit" % e1, after="d", within=3, mn=1, quote="CO2: Explosion 17689 at its death (`tra:10`, `tra` JustDied / rows 1048002); "
                                                                         "an instant spell with no `start` line (round 1: `spell 17689 by 10480 hit on player` at d+0.9)")]
    st_un = Step("Unstable", "The Unstable Corpse is pulled: the disease aura; it dies to a gated GM kill: the Explosion", un, uw)

    def reanim(pre, mk, ma, quote_hit, since=None):
        acts = engage_here(n2, e2, mk, ma, since=since) + [
            lua("return 'fights=' .. ((UnitName('target') == '%s' and UnitAffectingCombat('target')) and 1 or 0)" % n2,
                "the Reanimated Corpse is selected and in combat"), hold_until("trtA", 1)] + aura_list(pre + "l", pre + "le", "Reanimated Corpse") + [
                hold_until("trtA", 2)] + hp_push(n2, 1, pre + "h0", pre + "h1") + [FACE, MELEE_ON,
                lua("local h = UnitHealth('target') if h ~= nil and h > 1 then return trtswing() end return 'floor h=' .. tostring(h)",
                    "the swing: the corpse is brought to its last health by One's swings; none when the push already left it at its floor "
                    "(round 3, C++: the push took it to 0, a swing said at the lying corpse reached the server after the hold ended and "
                    "hit the risen corpse, cpm 65/61)"),
                until("local h = UnitHealth('target') return h ~= nil and h <= 1", every=0.5, mx=16, mk=pre + "fl",
                      c="the swings stop at its last health (0 on C++, the 1 hp floor on rows): round 2, One's held swing hit the risen corpse "
                        "at once (1522 at rise+0.5 on C++), so h1+11.5 never read full"),
                SWING_SETTLE, MELEE_OFF, stamp("trtH")]
        acts += co_samples(pre, "trtH") + [mark(pre + "he")]
        return acts

    def reanim_checks(pre, mk, quote_tag):
        return [E("fights=1", "lua", after=mk, before=pre + "he", mn=1, premise=True,
                  quote="the Reanimated Corpse fights One (selected and in combat after the pull; round 1: it joined the Unstable Corpse's pull, 6.7 yd "
                        "away, so its attack line can come in the step before); otherwise cannot judge"),
                E("cp=", "lua", any_=["cp=0/", "cp=1/"], after=pre + "h1", before=pre + "he", mn=1,
                  quote="%s: at its last health it lies dead, its health 0 or 1 (`tra` m_bHasRessed / rows 1048101, 1048103)" % quote_tag),
                E("hp+ %d " % e2, after=pre + "h1", before=pre + "cm", mn=1,
                  quote="%s: it rises (its health comes back, `tra` Resurrect / rows 2890011) before the last read; a real death never rises. "
                        "C++ lies at 0 with an `hp- 10481 0/` line (SetHealth(0), round 2), so the old forbid of that line was no death proof" % quote_tag),
                E("cpm=1", "lua", after=pre + "cm", before=pre + "he", mn=1, quote="%s: its health is back to full at h1+11, risen whole" % quote_tag)]

    re1 = reanim("r", "rp", "ra", "CO4", since="p")
    rw = reanim_checks("r", "rp", "CO4") + [E("id: 12038", "chat", after="rl", before="rle", mn=1,
                                              quote="CO3: the disease aura 12038 on himself in the fight (`tra` Aggro / rows 1048102): " + AURA_LIST_Q)]
    st_re = Step("Reanimated", "The Reanimated Corpse is pulled (disease aura) and pushed to 1 %: it lies dead, then rises whole", re1, rw)
    ev = [stamp("trtE"), mark("e"), say(".gm on", "FALLBACK, the evade: One is not a target any more (marked)"), w(15), pick(n2, every=0.5, mx=16), w(1), mark("eve")]
    st_ev = Step("Evade", "GM on: the Reanimated Corpse evades and is home", ev, [])
    ag = heal() + reanim("s", "sp", "sa", "CO5")
    aw = reanim_checks("s", "sp", "CO5")
    st_ag = Step("Again", "GM off: it is pulled again and pushed to 1 % once more: it lies dead again (CO5; D12: a rows world has no second floor)", ag, aw)
    # --- Tutor
    # round 3 (C++): the hop came GM off (One was a player since Again) and the Tutor aggroed at the landing, 3 s before the mark tp
    # round 4 (C++ i2-20261107-104438): the Tutor's cycle is EventAI on both worlds: 1049803 (combat timer 11.8-12.7 s) casts Image
    # Projection 17651 (a `start` line; auras 18 invisibility, 12 stun, 39 immunity, 6 s) and 17653 (triggered: summons 5 projections,
    # base points 4 + 1), phase 1; 1049804 5.5 s later casts 17652 with cast flags 7 (triggered: no `start` line) while the Tutor is
    # invisible, so the wire never shows 17652 at all. The run: `start 17651` a+12.4 (10:51:55.8), 5 `seen 11263`, `gone 10498` +2 s,
    # the 5 projections' `attack stop` at +5.4 and the Tutor `seen` again at +6.05 with 8059/8059 from 4030 (5 x 1000 clamped). So the
    # cast waited for is 17651, the push goes to 10 % (5 x 1000 cannot clamp), and the heal is read after the Tutor is seen again.
    # Opus review of adcdfaad9: the C++ takes a projection out by a bare RemoveFromWorld (`tra:170`), not Map::Remove, so no destroy is
    # sent (Map::Remove's UpdateObjectVisibility is skipped) and One's client keeps the five drawn until his own view is refreshed (a 10 yd
    # move or SetGameMaster's UpdateVisibilityForOwner, `Player.cpp:3485`); round 4's wire has no `gone 11263` in the 0.7 s it had left.
    # So the server side is read first (no projection swings from his return on: they swung every 2 s), then `.gm on` refreshes One's
    # view and `gone 11263` is read to tzg (rows 1126311 despawns: its `gone` comes at the heal, before the refresh).
    tu = heal() + gm_on() + [say(".go creature %d" % TUTOR[2], "FALLBACK, setup: a hop to the Spectral Tutor's spot (GM on: no aggro before the pull's "
                                                              "mark; the route passes no closed door)"), w(4)] + engage_here(n3, e3, "tp", "ta") + [
        hold_until("trtA", 1)] + hp_push(n3, 10, "t0", "t1") + [
        lua("return 'tbefore=' .. UnitHealth('target')", "the Tutor's health before his Image Projection (recorded; the heal is not read, SHEET CO6 U)"),
        wait_for("wire", "start 17651 by %d" % e3, 20, after="ta", c="the Image Projection 17651 (1049803, 11.8-12.7 s after his combat start)"),
        mark("tz"),
        wait_for("wire", "seen %d hp" % e3, 10, after="tz", c="the Tutor is seen again when the 6 s invisibility ends (the heal 17652 came 0.5 s before)"),
        mark("tr"), w(0.5), pick(n3, every=0.5, mx=8),
        lua("return 'tafter=' .. UnitHealth('target') .. '/' .. UnitHealthMax('target')", "the Tutor's health at his return (recorded, not asserted: SHEET CO6 U)"),
        w(2, "a living projection swings every 2 s: from his return to tze none may"), mark("tze"),
        say(".gm on", "FALLBACK, a GM read after the measure: SetGameMaster refreshes One's view (UpdateVisibilityForOwner), so a projection "
                      "the C++ took out of the world without a destroy leaves the client"), w(2), mark("tzg")]
    tw_ = [E("start 17651 by %d" % e3, after="tp", before="tz", mn=1, premise=True,
             quote="the Tutor casts Image Projection 17651 (base 1049803; it summons the projections and 1049804 casts 17652 5.5 s later, triggered and "
                   "while he is invisible, so 17652 sends no wire line); otherwise cannot judge"),
           E("seen %d hp" % e3, after="tz", before="tze", mn=1, premise=True,
             quote="the Tutor is seen again after his 6 s invisibility (17651), so his health can be read; otherwise cannot judge"),
           E("seen 11263 hp", after="tp", before="tr", mn=5, per_unit=True,
             quote="CO6: five Spectral Projections (11263) are summoned by the Tutor's 17653 (base points 4 + 1)"),
           F("melee by 11263", after="tr", before="tze",
             quote="CO6: no projection swings at One from the Tutor's return on (they swung every 2 s before the heal): the server took them "
                   "out (`tra:160-173` RemoveFromWorld / rows 1126311 despawn)"),
           E("gone 11263", after="tz", before="tzg", mn=5, per_unit=True,
             quote="CO6: the five projections are gone from One's client after the heal (`tra:160-173` RemoveFromWorld, which sends no destroy: read "
                   "after `.gm on` refreshed his view / rows 1126311 despawn, at the heal)")]
    # Round 5 (C++ i1-20261107-112318): pushed to 758/7580, the Tutor was seen again after Image Projection at 7580/7580 (lua
    # `tup=no d=6822`, a full restore; round 4 the same, 8059/8059), so the 1000 per projection cannot be read by health: the `tup`
    # clause is dropped, CO6's heal amount and CO7 are U in the SHEET (SO2 item 13 asks whether the full restore is right).
    st_tu = Step("Tutor", "The Spectral Tutor is pulled and pushed to 10 %: his five projections are seen and gone, and he returns "
                          "(the heal amount is not read: he comes back whole, SHEET CO6 U)", tu, tw_)
    hd = ("Measures W2 (at the Unstable Corpse; W3 recorded), X1, CO1-CO6 (CO6 without its heal amount; CO6's heal and CO7 are U: the Tutor "
          "returns from Image Projection whole, round 5). The SHEET's Evade and Again are Evade and Again here; the Tutor is last. The Reanimated Corpse "
          "fakes its death (CO4): the clear does not read its death back. CO4 samples UnitHealth every 2 s after the push (0 or 1 while it lies) and at h1+11.5. CO5 is expected red on a rows "
          "world (D12: the floor is set only at spawn). Trash count: this card's clear reads 30 spawns (the SHEET says 17 + 11), Polkelt among them "
          "(round 1: he and the Reanimated Corpse joined the Unstable Corpse's pull; the corpse still may, so its wait reads from the Unstable's `p`).")
    add("so-corpses", "_dungeon", "Scholomance: the corpses -- Unstable Corpse, Reanimated Corpse, the Spectral Tutor and its projection (CO1-CO7)",
        finish(setup, [st_un, st_re, st_ev, st_ag, st_tu]), 300 + clear_est("corpses"), "both", [hd], trash_why=trash_why("corpses"))

CARD_FUNCS = [card_theolen, card_illucia, card_alexei, card_polkelt, card_ravenian, card_malicia, card_ras, card_gandling, card_gandling_rooms, card_kirtonos, card_jandice, card_blackwood, card_vectus, card_corpses]


# ================================================================ retire, MAP, INDEX, main
# the six old folders: a23v / a23vc (Vectus), a23 / a23-d6 / a23-i3 / ar16 (_dungeon); the flat Claude outputs/karty/test files are on trt main
RETIRED = [("Vectus", "a23v"), ("Vectus", "a23vc"), ("_dungeon", "a23"), ("_dungeon", "a23-d6"), ("_dungeon", "a23-i3"), ("_dungeon", "ar16")]

for _f in CARD_FUNCS:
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
    """INDEX.md is generated by `trt cases list --index`; the Scholomance rows are kept in step here: the six retired ids go, the new ones come in id order."""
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
