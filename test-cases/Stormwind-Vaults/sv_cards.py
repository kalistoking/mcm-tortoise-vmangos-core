#!/usr/bin/env python
"""Stormwind Vaults test cards (SV1 box 2): the generator of test-cases/Stormwind-Vaults/*/<card>/card.toml.

Spec: test-cases/Stormwind-Vaults/SHEET.md (section 1 rows are cited in the quotes; section 5.1 is the card spec; section 7 are the guesses
a first run settles). One card per boss or event, the same file on a C++ world (mod-stormwind-vaults loaded: i1, i2, w2) and on a rows
world (the module not loaded, `rows` applied: i3, w1). `python test-cases/Stormwind-Vaults/sv_cards.py` writes; `--check` writes nothing
and exits 1 when a file differs.
"""

import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Stormwind-Vaults"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Stormwind-Vaults"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Stormwind-Vaults/sv_cards.py"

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
      any_=None, before=None, without=None, premise=False, literal=False, when=None, when_log=None, per_caster=False, per_unit=False,
      latest=None):
    d = {"expect": text}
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
    L.append("# GENERATED by test-cases/Stormwind-Vaults/sv_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Stormwind-Vaults/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", "The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run "
                                 "is a rows defect (SHEET.md 8.2), a red C++ run is a module defect (the SV2 list). A premise that fails is "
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
    L.append('family = "sv"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Stormwind-Vaults"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-stormwind-vaults/",')
    L.append("]")
    L.append('dungeon = "Stormwind-Vaults"')
    L.append("depends = [")
    for d in ["core:modules/mod-stormwind-vaults/", "rows:Stormwind-Vaults", "trt:crates/trt/"]:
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
    L.append("map = 35")
    L.append("instanced = true")
    L.append('module = "mod-stormwind-vaults"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = %s" % ("true" if "Two" in c.companion else "false"))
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
    old = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            old = f.read()
    nl = CRLF if (old is not None and CRLF in old) else "\n"
    text = text.replace(CRLF, "\n").replace("\n", nl)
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


def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause. Every door read is
    guarded by its reply premise (guard_reads)."""
    guard_reads(setup)
    out = [setup]
    for i, st in enumerate(steps, 1):
        guard_reads(st)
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


def kill_named(name, entry=None, hold=1, also=None, plain=False, die=False):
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
            until("return not (%s)" % live, every=1, mx=15,
                  sayc=(".die" if die else (".damage %d" % dmg_for(entry)) if plain else (GM_HIT % dmg_for(entry))), face=True,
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



# ================================================================ Stormwind Vaults: the world, the way in, the card's Lua
WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-stormwind-vaults loaded: i1, i2, w2) and on a rows world (the "
             "module not loaded, `rows` = sql/d6/stormwind_vaults_as_rows.sql applied beside the b284 core: i3, w1). The world picks the mode; the "
             "card neither cleans nor switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's own unit says the module's class "
             "where the module runs and CreatureEventAI where the rows do). W3 (the same reply's AIName:) is recorded in the chat log and not "
             "asserted. W1 (the startup line) is a log read for the lab, not a card clause.")

# The rows exist on fork/1181dev (SHEET header); the SV2 fixes (21ec9f264) are on C++ only until the package sv-rows (SHEET 9).
ROWS_PENDING = ("Rows package: sv-rows pending (the rows delta of the SV2 fixes, fork/1181dev 21ec9f264; SHEET 9): until it is applied "
                "VD3 and TG7 are red on a rows world by design; any other clause is red on a rows world only for a rows defect.")

# The bosses' spaced queue (b284 G7, equal on both worlds by construction): one pop per gap, and a poll whose condition fails still
# takes the pop and comes back 400 ms later, so a timer due behind a poll waits for the next free pop.
SQ = "the spaced queue: a failed poll takes a pop too, SHEET 9, F1"

UNBIND = ".instance unbind 35"
FALL_HOP = "FALLBACK, setup: %s (the route passes no closed door); .go creature follows the live spot of a pathing unit"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.quest add` / `.levelup` / `.modify` / `.die` / `.revive` take the server's selection)")
OUT_OF_VAULT = (-8679.1, 639.3, 95.8)  # Stormwind, in front of the Vault entrance (SHEET 1.3)
ENTRANCE = (-0.91, 40.57, -24.23)  # the area triggers 107 / 5002 / 5003 put a player here (X1)
BIG_HP = 500000

# ---------------------------------------------------------------- the units (SHEET 1.1)
ARC, BRIDE, AZOSH, THAM, DAMIAN, VOLKAN, NAZORNA = "Arc'tiras", "Black Bride", "Aszosh Grimflame", "Tham'Grarr", "Damian", "Volkan Cruelblade", "Nazorna"
RAT, LACKEY = "Hungry Vault Rat", "Risen Lackey"
GUID = {"arc": 2568954, "bride": 2568627, "volkan": 2568628, "tham": 2568817, "aszosh": 2568630, "damian": 2569245}
TWO_ARC = (-70.1, 150.4)  # 30 yd east of Arc'tiras, inside the Vault Door (-63.14): Two waits here, out of his aggro, until the pull
# Round 2 (i1-20261107-055746 sv-arctiras, trt.log 05:03:54 and 05:06:26): both straight walks east from Arc'tiras were "blocked at X -83.1
# Y 150.6", one yard short of the Crystallized Human statue 2002049 (wire `go+ 2002049 ... at -82.1 150.1`, a passive doodad with a hull)
# on his east axis: One stopped 17 yd from him, Two was summoned there inside his aggro and pulled him in the Setup (attack start 06:04:06,
# 3 s after the summon), so the pull's whisper (AR4) came in the Setup, and the Death shot was taken 37 yd from the passage in the fog.
# A walk east from him now goes round the statue's north side (5 yd off it, 6 yd off the doodad 2002375 at -89.0 160.9).
ARC_EAST_LEGS = [(-90.0, 155.0), (-76.0, 155.0)]
SPOT = {"arc": (-100.1, 150.5, -40.4), "bride": (73.0, 116.2, -40.1), "volkan": (-12.6, 52.2, -39.1), "tham": (-131.3, 71.3, -31.6),
        "aszosh": (-1.4, 191.1, -27.6), "damian": (-12.7, 150.2, -40.4)}
DOOR, PORT1, PORT2, TRAP = 5001499, 5000697, 5000698, 5000746  # the Vault Door, the two portcullises, the rat trap (gameobject guids)
TRAP_XY = (-1.697, 116.335)
OFF_GUID, OFF_XY = 2568931, (6.85, 120.25)  # a Shadow Creeper's spawn 9.4 yd from the trap, on its floor: the "8 yd off" spot (SHEET 5.1)

TRASH_NAME = {60596: "Runic Construct", 60597: "Maddened Vault Guard", 60598: "Black Blood of the Demented", 60599: "Soulless Husk",
              60601: "Grellkin Sorcerer", 60602: "Grellkin Scorcher", 60603: "Manacrazed Grell", 60604: "Wicked Skitterer", 93105: "Shadow Creeper"}

# ================================================================ the trash clear (SV1, SHEET 5.1; the SM rule, 9.7 there)
# The base spawns (map 35) of the nine trash entries within 60 yd in 3D of the card's fight and walk spots, a spawn's wander radius and
# every creature_movement point included (a spawn on 2568930 / 2568897 / 2568957 / 2569040 / 2568789 walks a path); never a boss. The
# order is the farthest first from the card's focus, so the last hop leaves One near it (the Vault Door for sv-arctiras, the trap for
# sv-rat-trap). The counts are the SHEET's (5.1, after round 1 took the corpses out below).

CLEAR = {
    "arctiras": [
        (2569040, 60603), (2568897, 60596), (2568793, 60599), (2568820, 60602), (2568905, 60603), (2568947, 60596),
        (2568767, 60599), (2568770, 60598), (2569056, 60602), (2568712, 60602), (2568785, 60599), (2568823, 60596),
        (2569058, 60603), (2568824, 60603), (2568822, 60596), (2568825, 60603), (2569059, 60603), (2568779, 60598),
        (2568783, 60599), (2568784, 60599), (2568780, 60598), (2568782, 60597), (2568781, 60599), (2568789, 60598)],
    "bride": [
        (2568789, 60598), (2568803, 60599), (2568802, 60599), (2568935, 60604), (2568886, 93105), (2568801, 60598),
        (2568941, 60604), (2568889, 93105), (2568936, 60604), (2568887, 60604), (2568940, 93105), (2568923, 93105),
        (2568944, 93105), (2568800, 60599), (2568890, 60604), (2568885, 60604), (2568888, 93105), (2568922, 60604),
        (2568945, 60604), (2568927, 60604), (2568928, 60604), (2568925, 93105), (2568926, 60604), (2568930, 60604)],
    "aszosh": [
        (2568781, 60599), (2568789, 60598), (2568794, 60599), (2568793, 60599), (2568801, 60598), (2568784, 60599),
        (2568782, 60597), (2568802, 60599), (2568795, 60598), (2568779, 60598), (2568780, 60598), (2568803, 60599),
        (2568783, 60599), (2568769, 60598), (2568768, 60599), (2568785, 60599), (2568771, 60598), (2568770, 60598),
        (2568767, 60599), (2568778, 60599), (2568775, 60597), (2568776, 60597), (2568777, 60597)],
    "tham": [
        (2569040, 60603), (2569053, 60596), (2569052, 60602), (2569051, 60603), (2569058, 60603), (2569045, 60602),
        (2569044, 60602), (2569038, 60601), (2569056, 60602), (2569055, 60602), (2569046, 60601), (2569049, 60602),
        (2569043, 60601), (2569054, 60603), (2569039, 60602), (2569037, 60601), (2569042, 60601), (2569047, 60603),
        (2569048, 60603), (2569041, 60602), (2569036, 60602)],
    "damian": [
        (2568930, 60604), (2568957, 60596), (2568897, 60596), (2568891, 60597), (2568860, 93105), (2568862, 60599),
        (2568879, 60597), (2568801, 60598), (2568800, 60599), (2568893, 60597), (2568892, 60597), (2568947, 60596),
        (2568880, 60597), (2568922, 60604), (2568905, 60603), (2568777, 60597), (2568923, 93105), (2568803, 60599),
        (2568932, 93105), (2568882, 60597), (2568802, 60599), (2568881, 60597), (2568769, 60598), (2568931, 93105),
        (2568712, 60602), (2568776, 60597), (2568781, 60599), (2568789, 60598), (2568782, 60597), (2568775, 60597),
        (2568772, 60597), (2568790, 60598), (2568768, 60599), (2568780, 60598), (2568778, 60599), (2568771, 60598),
        (2568791, 60599), (2568794, 60599), (2568784, 60599), (2568793, 60599), (2568795, 60598), (2568783, 60599),
        (2568779, 60598), (2568767, 60599), (2568770, 60598), (2568785, 60599)],
    "volkan": [
        (2568930, 60604), (2568819, 60601), (2568941, 60604), (2568821, 60601), (2568905, 60603), (2568818, 60602),
        (2568947, 60596), (2568830, 60602), (2568879, 60597), (2568813, 60602), (2568904, 60603), (2568880, 60597),
        (2568829, 60602), (2568862, 60599), (2568892, 60597), (2568893, 60597), (2568953, 60601), (2568891, 60597),
        (2568860, 93105), (2568937, 60604), (2568934, 93105), (2568828, 60602), (2568861, 60599), (2568831, 60602),
        (2568816, 60603), (2568832, 60602), (2568815, 60596), (2568933, 93105), (2568952, 60603), (2568946, 60596),
        (2568951, 60596), (2568903, 60603), (2568878, 60597), (2568856, 60597), (2568877, 60597), (2568897, 60596),
        (2568814, 60601), (2568811, 60596), (2568812, 60603), (2568908, 60601), (2568895, 60597), (2568896, 60597),
        (2568950, 60601), (2568949, 60601), (2568884, 60597), (2568906, 60601), (2568909, 60601), (2568957, 60596),
        (2568948, 60601), (2568807, 60597), (2568883, 60597), (2568809, 60597)],
    "trap": [
        (2568930, 60604), (2568807, 60597), (2568809, 60597), (2568821, 60601), (2568801, 60598), (2568782, 60597),
        (2568775, 60597), (2568926, 60604), (2568933, 93105), (2568789, 60598), (2568925, 93105), (2568823, 60596),
        (2568816, 60603), (2568824, 60603), (2568883, 60597), (2568812, 60603), (2568811, 60596), (2568815, 60596),
        (2568780, 60598), (2568800, 60599), (2568781, 60599), (2568803, 60599), (2568957, 60596), (2568934, 93105),
        (2568928, 60604), (2568778, 60599), (2568927, 60604), (2568767, 60599), (2568769, 60598), (2568944, 93105),
        (2568770, 60598), (2568783, 60599), (2568785, 60599), (2568771, 60598), (2568884, 60597), (2568904, 60603),
        (2568856, 60597), (2568946, 60596), (2568768, 60599), (2568903, 60603), (2568802, 60599), (2568941, 60604),
        (2568784, 60599), (2568945, 60604), (2568922, 60604), (2568896, 60597), (2568779, 60598), (2568895, 60597),
        (2568878, 60597), (2568877, 60597), (2568897, 60596), (2568947, 60596), (2568923, 93105), (2568940, 93105),
        (2568905, 60603), (2568860, 93105), (2568795, 60598), (2568893, 60597), (2568861, 60599), (2568793, 60599),
        (2568891, 60597), (2568794, 60599), (2568879, 60597), (2568880, 60597), (2568892, 60597), (2568862, 60599),
        (2568791, 60599), (2568712, 60602), (2568772, 60597), (2568790, 60598), (2568882, 60597), (2568881, 60597),
        (2568932, 93105), (2568931, 93105)],
}
GUARDS_NEAR_VOLKAN = [2568809, 2568883, 2568807, 2568884, 2568896, 2568895, 2568877, 2568856, 2568878, 2568891, 2568893, 2568892, 2568880, 2568879]

# Lab round 1 (i1 / i2-20261103-091939, C++ 21ec9f26): 16 of the listed spawns are corpses, decoration: the wire's first look at each is
# `seen <entry> hp 0/<max>` (60597: 2568772 775 776 777 782 807 809 891; 60596: 2568811 815 822 823 946 947 951 2569053), so `.die` never
# lands and a read-back that counted them was "cannot judge" on every card (sv-aszosh's four guards all were). They leave the lists.
CORPSES = {2568772, 2568775, 2568776, 2568777, 2568782, 2568807, 2568809, 2568891,
           2568811, 2568815, 2568822, 2568823, 2568946, 2568947, 2568951, 2569053}
# The spawns that walk a path. Round 1: after the hop's wait a walker had walked on and the pick took a living neighbour of the same name
# (2568789 -> 2568780, 2568930 -> 2568926 / 2568928); the walker lived and joined the fight (Damian p+1, Volkan p+14). A walker is hopped
# to after every other spawn of the list (its neighbours are dead by then, so a pick by its name finds it or nothing), with a shorter wait
# after the hop, and twice (the gate makes the second a no-op when it died).
WALKERS = {2569040, 2568897, 2568957, 2568789, 2568781, 2568783, 2568803, 2568930, 2568945}
CLEAR = {k: [(g, e) for g, e in v if g not in CORPSES] for k, v in CLEAR.items()}
GUARDS_NEAR_VOLKAN = [g for g in GUARDS_NEAR_VOLKAN if g not in CORPSES]


CLEAR_WHERE = {
    "arctiras": "Arc'tiras' spawn and the Vault Door (-63.14 149.8 -39.13)",
    "bride": "Black Bride's spawn",
    "aszosh": "Aszosh Grimflame's spawn",
    "tham": "Tham'Grarr's spawn (his room is Nazorna's summon spot too)",
    "damian": "Damian's spawn",
    "volkan": "Volkan Cruelblade's spawn",
    "trap": "the rat trap (-1.70 116.34 -40.05)",
}
KILL_SEC = 7  # one hop, the arrival read, the pick, the `.die` and its read: about 7 s a spawn (the card's est)
TRASH_OK = ("local u = UnitName('target') local ok = false if u and not UnitIsDead('target') and CheckInteractDistance('target', 2) then "
            "for i = 1, table.getn(trtKN) do if u == trtKN[i] then ok = true end end end ")


def hops(key):
    """The clear's points: [([guid], [entry])], one hop to each spawn; the walkers (WALKERS) after every other spawn, twice, but before
    the list's last spawn when that one stands (the hop that leaves One at the card's focus, e.g. the trap's 8 yd off spot)."""
    pts = CLEAR[key]
    last = [pts[-1]] if pts[-1][0] not in WALKERS else []
    still = [p for p in pts[:len(pts) - len(last)] if p[0] not in WALKERS]
    walk = [p for p in pts if p[0] in WALKERS]
    return [([g], [e]) for g, e in still + walk + walk + last]


# Lab round 3 (i1-20261107-070738 sv-rat-trap): the lab stalled 7.5 s (the wire silent 07:10:19.2-07:10:26.7, trt.log silent
# 06:10:19.1-06:10:23.4Z) as the hop to the Shadow Creeper 2568933 was said; the hop never began within its wait (trt.log "the teleport said
# 3.6 s ago never began"), One stood on at the Wicked Skitterer 2568926's spot, and the name-gated pick took the Shadow Creeper 2568925 10.4
# yd off (inside the 11.1 yd gate): `.die` killed it, its own hop later found it dead, 2568933 lived (8 of 9 creepers, the premise n/a).
# A still spawn's hop is now read back: One's `.gps` against the spawn's place (`sql/base` creature, map 35); more than 3 yd off, the hop is
# said again and waited for. A walker is not read (it walks off its spawn); it is hopped twice instead (WALKERS).
def _spawns():
    """The map-35 creature spawns of `sql/base`: {guid: (x, y, z, wander, movement_type)}."""
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature.sql")
    num = r"(-?[\d.]+(?:e-?\d+)?)"
    rx = re.compile(r"\((\d+),(\d+),\d+,\d+,\d+,35,%s,%s,%s,%s,\d+,\d+,%s,%s,%s,(\d+)," % ((num,) * 7))
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature`" not in line:
                continue
            for m in rx.finditer(line):
                out[int(m.group(1))] = (float(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(7)), int(m.group(10)))
    return out


SPAWN = _spawns()
ARRIVE_TOL = 3.0  # yd: `.go creature` puts One on a still spawn's own spot


def arrival(guid):
    """After a still spawn's hop: One's `.gps` (the reply waited for by a Lua flag, never a stop) against the spawn's place; more than
    ARRIVE_TOL yd off (or no reply), the hop is said again and 2.5 s waited for it."""
    x, y, _z, wander, mtype = SPAWN[guid]
    assert wander == 0 and mtype == 0, "trash spawn %d is not still (wander %g, movement %d): make it a walker" % (guid, wander, mtype)
    hop_cmd = ".go creature %d" % guid
    return [lua("trtGX = nil TargetUnit('player') return 'arrive %d'" % guid,
                "the arrival read: the GM `.gps` reads the selection, One himself"), w(0.5),
            say(".gps", "FALLBACK, a GM read: One's position after the hop"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s (none goes on)"),
            lua("if not trtGX or math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) > %g then SendChatMessage('%s', 'SAY') trtRH = GetTime() "
                "return 'hop %d again' end trtRH = nil return 'at %d'" % (x, y, ARRIVE_TOL, hop_cmd, guid, guid),
                "FALLBACK, setup: the hop did not land on the spawn (a lab stall, round 3): the hop again"),
            until("return not trtRH or GetTime() - trtRH > 2.5", every=0.5, mx=8, c="the second hop's arrival, only if it was said")]


def trash_kill(guid, entries):
    """One spawn: a GM hop to its live spot (a still spawn's arrival read back by `.gps`, the hop said again when it did not land), a pick
    by its name gated on a living unit within 11.1 yd (TargetByName takes the nearest of the name, a corpse too, so a dead or far pick goes
    on by name and then by the player's tab), then `.die` said only while that living unit is selected (the until checks before it says;
    the selection is a tick old). A spawn already dead or not there is passed."""
    names = sorted({TRASH_NAME[e] for e in entries})
    nl = "{ %s }" % ", ".join("'%s'" % esc(n) for n in names)
    walker = guid in WALKERS
    return [lua("trtKN = %s trtKA = 0 return 'trash %d'" % (nl, guid)),
            say(".go creature %d" % guid, "FALLBACK, setup: the trash clear (SHEET 5.1), a hop to the spawn's live spot"),
            w(1.0 if walker else 1.5)] + ([] if walker else arrival(guid)) + [
            until(TRASH_OK + "if ok then return true end trtKA = trtKA + 1 if trtKA <= table.getn(trtKN) then TargetByName(trtKN[trtKA], true) "
                  "else TargetNearestEnemy() end return false", every=0.5, mx=len(names) + 6),
            w(0.5),
            until(TRASH_OK + "return not ok", every=1, mx=3, sayc=".die",
                  c="FALLBACK, setup: the trash clear kills the selected %s by `.die`, said only while it lives within 11.1 yd" % " or ".join(names))]


def trash_groups(key):
    """The read-back groups: [([entry], count)], one per entry, in entry order."""
    count = {}
    for _g, e in CLEAR[key]:
        count[e] = count.get(e, 0) + 1
    return [([e], count[e]) for e in sorted(count)]


def trash_clear(key):
    """The trash clear as Setup actions and its read-back (premises): every listed spawn hopped to and killed, the marks tc0 / tce; for
    each entry the number of distinct units whose `hp- <entry> 0/` the wire wrote since the Setup's start. Returns (actions, checks)."""
    acts = [mark("tc0")]
    for gs, es in hops(key):
        for g in gs:
            acts += trash_kill(g, es)
    acts += [w(1), mark("tce")]
    chk = []
    for es, n in trash_groups(key):
        nm = ", ".join("%s %d" % (TRASH_NAME[e], e) for e in es)
        chk.append(E("hp- %d 0/" % es[0], after="s0", before="tce", mn=n, per_unit=True, premise=True,
                     quote="the trash clear (SHEET 5.1): %d distinct %s (%s) died in the Setup, the listed spawns within reach of %s; "
                           "otherwise the fight is not the boss's alone and cannot be judged" % (n, "units" if n > 1 else "unit", nm, CLEAR_WHERE[key])))
    return acts, chk


def clear_est(key):
    return KILL_SEC * sum(len(gs) for gs, _es in hops(key))


def no_trash(key, after, before, drop=()):
    """No listed trash entry starts an attack in a fight window (a premise: a trash unit in the fight makes it unjudgeable)."""
    es = sorted({e for _gs, ps in hops(key) for e in ps} - set(drop))
    return F(att(es[0]), any_=[att(e) for e in es[1:]] or None, after=after, before=before, premise=True,
             quote="no trash of the clear's entries (%s) starts an attack in the fight (SHEET 5.1); otherwise cannot judge"
                   % ", ".join(str(e) for e in es))


def trash_why(key, extra=""):
    es = sorted({e for _gs, ps in hops(key) for e in ps})
    return ("the trash within reach of %s (%d spawns of %s) dies to GM `.die` in Setup, one `.go creature` hop per spawn (a walker "
            "last and twice) and a name-gated pick, read back per unit by `hp- <entry> 0/` (SHEET 5.1)%s" % (CLEAR_WHERE[key], len(CLEAR[key]), ", ".join(str(e) for e in es), extra))


def dmg_for(entry):
    return 50000


def CAST(att_line, spell, entry, p0, span, quote, mn=1, **kw):
    """A cast of Arc'tiras: all three of his spells are CF_TRIGGERED and send no SPELL_START, only the launch (`spell N by E`, one line a
    target). So the clause reads either; no `mx` (a launch has a line a target)."""
    kw.pop("mx", None)
    return T(att_line, "start %d by %d" % (spell, entry), p0, span, quote, mn=mn, any_=["spell %d by %d " % (spell, entry)], **kw)


# the card's Lua: the swing state (trtSwing by PLAYER_ENTER / LEAVE_COMBAT, trtswing() starts it by AttackTarget()), the monster-say
# record (trtLog, trtheard), the `.gps` reply parsed from the system chat (trtGX / trtGY / trtGZ / trtGO), the position snapshot and its
# reads (trtsnap, trtmoved, trtpose), Two's party unit, the quest log read, One's health ratio before and after a hit
LUA_SV = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', "
    "'CHAT_MSG_SYSTEM' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, o = string.find(tostring(arg1), 'Orientation: ([%-%d%.]+)') if o then trtGO = tonumber(o) end "
    "if string.find(tostring(arg1), 'You changed HP', 1, true) then trtHP = GetTime() end "
    "else trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end trtLog = '' return 'watch' end "
    "function trtswing() if not trtSwing then if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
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
    "function trtq() for i = 1, GetNumQuestLogEntries() do local ti, lv, tg, hd, cl, dn = GetQuestLogTitle(i) "
    "if ti and string.find(ti, 'Ending Arc', 1, true) then local s = '' for j = 1, GetNumQuestLeaderBoards(i) do "
    "local t = GetQuestLogLeaderBoard(j, i) s = s .. tostring(t) .. ' ; ' end return 'q ' .. s .. ' done=' .. tostring(dn) end end return 'q absent' end "
    "function trthp0() trtH0 = UnitHealth('player') / UnitHealthMax('player') return 'h0=' .. math.floor(trtH0 * 100) end "
    "function trthr(tag) local r = UnitHealth('player') / UnitHealthMax('player') local q = r / trtH0 "
    "return tag .. ' ratio=' .. math.floor(r * 100) .. ' half=' .. ((q > 0.4 and q < 0.6) and 'yes' or 'no') end "
    "return 'helpers'")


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


def engage_here(name, waited, mk="p", ma="a", first=None):
    """The pull as a player (SHEET 5.1) where One stands: the mark `p` comes before `.gm off` (a walk-in aggro can come at once), the pick
    (GM off: a player's pick, lint gm-target), the hold; the hold walks One into reach, then a face and the swing; a silent grace loop waits
    up to 10 s for the pull, only then does the fallback say a GM hit (spell form, 1 point) while the unit is still out of combat. Then the
    pull is waited for: `attack start by <waited> on <anyone>` (a unit with no melee sends none: `first` is the wire line to wait for
    instead), the mark `a`, the card's clock trtA. The melee hold ends at once: no swing of One's lands in a window being read."""
    return [mark(mk)] + list(GM_OFF) + [pick_alive(name), w(0.5), FACE, MELEE_ON] + reach() + [
        FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)")] + pull_loops() + \
        [wait_for("wire", first or att(waited), 10, after=mk), mark(ma), stamp("trtA"), MELEE_OFF]


def hp_push(name, target, mk0, mk1, plain=False, every=1, gate=""):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's read of
    the unit's percent (UnitHealth * 100 / UnitHealthMax, both raw for an enemy). It is said once: a guard keeps a second hit off for 8 s
    (a stalled reply would say it twice and kill) unless the health has moved (then 3 s), and the size of the next hit is corrected by
    what the last one did (armour and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the unit
    under target + tol, tol = min(1, target / 4) % (round 1: with + 5 % a push that began under it never hit -- Tham 8 -> 5, Damian 8 -> 4,
    Volkan 8 -> 4, Nazorna 4 -> 1.5 -- and its window was read on a boss that had crossed nothing). `plain` says the plain form `.damage N`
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
                "FALLBACK, setup: One's level to %d (SHEET 4)" % n),
            w(3), mark("lv"), lua("return 'level=' .. UnitLevel('player')"), w(1)]
    chk = [E("level=%d" % n, "lua", after="lv", within=3, mn=1, premise=True,
             quote="One is level %d (set by `.levelup`, read back by UnitLevel); otherwise the card cannot judge" % n)]
    return acts, chk


def big_hp(tag="hm"):
    """One's health: `.modify hp 500000` sets the maximum and the health (fine on One, never on a boss); read back as UnitHealthMax."""
    acts = [SELF_PICK, w(0.5), say(".modify hp %d" % BIG_HP, "FALLBACK, setup: One keeps alive by heals, not by god mode (SHEET 4)"), w(1.5),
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
    return until("if UnitName('target') ~= 'Two' then TargetByName('Two', true) return false end return true", every=every, mx=mx)


def say_if_two(cmd, c):
    """A GM command said only while Two is the selection (the pick above may have given up)."""
    return lua("if UnitName('target') == 'Two' then SendChatMessage('%s', 'SAY') return 'two said' end return 'two not picked'" % cmd, c)


def heal_two():
    return [pick_two(), w(0.5), HP_ARM, say_if_two(".modify hp %d" % BIG_HP, "FALLBACK: Two healed to full (said only while Two is selected)"),
            HP_HOLD, w(0.5)]


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def enter_map():
    """Out of the vault (Stormwind), unbound from outside (a new instance), then the trigger's own target (SHEET 1.3). Marks out, in, en,
    gp0. Returns (actions, checks)."""
    ox, oy, oz = OUT_OF_VAULT
    ex, ey, ez = ENTRANCE
    acts = [say(".go xyz %g %g %g 0" % (ox, oy, oz), "FALLBACK, setup: out of the vault onto Stormwind"), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk="out"),
            say(UNBIND, "from outside: the next entry is a new instance"),
            wait_for("chat", "instances unbound: ", 10),
            mark("in"), mark("en"),
            say(".go xyz %g %g %g 35" % (ex, ey, ez), "FALLBACK, setup: the walk into the area trigger (107 / 5002 / 5003); the trigger's own target, on a floor"),
            until("return IsInInstance() and true or false", every=1, mx=30), w(5),
            mark("gp0"), say(".gps", "FALLBACK, a GM read: the map the entrance put One on"), wait_for("chat", "Map: ", 20, after="gp0")]
    chk = [E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
             quote="the unbind answered from outside the vault: the entry is a new instance; otherwise the card cannot judge"),
           E("Map: 35 (", "chat", after="gp0", within=22, mn=1, premise=True,
             quote="X1: the way in takes One into map 35; otherwise the card cannot judge"),
           E("X: -0.9", "chat", after="gp0", within=22, mn=1,
             quote="X1: and puts him at the trigger's target -0.91 40.57 -24.23 (`areatrigger_teleport` 107 / 5002 / 5003)")]
    return acts, chk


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


def head():
    """The Setup's first actions: GM on, the Lua helpers, One's level and health. Returns (actions, checks)."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_SV, "the card's Lua helpers: the swing record, the monster-say record, the `.gps` parse, Two, the quest log"),
            new_swing()]
    a2, c2 = set_level(60)
    a3, c3 = big_hp()
    a4 = [SELF_PICK, w(0.5), mark("gd"), say(".god off", "FALLBACK, setup: One keeps alive by heals, not by god mode (SHEET 4); round 1: the "
                                              "profile's god left him at 1 HP after the Evade's `.die` (`hp- player 1/500000`, Unit.cpp "
                                              "InvincibilityHpThreshold), and DA7 / DA9 need him dead"),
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


BOSS_TOL = 5.0  # round 1 (sv-damian): 12 yd in 3D took One on the balcony 11.6 yd above Damian; he ran a 26 s path to the pull


def boss_setup(text, key, name, entry, classes, clear=True, pre=(), pre_chk=(), mid=(), mid_chk=(), two=False, two_off=False, two_spot=None, post=(),
               post_chk=(), two_legs=(), two_hop=None):
    """Setup of a boss card: head, the way in, `pre`, the trash clear, the walk to the boss's spawn (the marked hop is the fallback), the
    world proof, a step back, `post`. The reach check is 3D. `two`: Two is offline from before the way in (TWO_OFF) and comes back at
    `two_spot` (x, y, why) (`two_off`: offline only, the card brings him back itself): One walks there from the boss (by `two_legs` first; with
    `two_hop`, the z of a marked `.go xyz` fallback if the walk ends more than 3 yd off the spot), Two is summoned to him and told to stay, and
    One walks back to the boss."""
    x, y, z = SPOT[key]
    guid = GUID[key]
    acts, chk = head()
    if two or two_off:
        acts += TWO_OFF
    a2, c2 = enter_map()
    acts += a2
    chk += c2
    acts += list(pre)
    chk += list(pre_chk)
    if clear:
        a5, c5 = trash_clear(CLEAR_KEY[key])
        acts += a5
        chk += c5
    acts += list(mid)
    chk += list(mid_chk)
    acts += go_to("b", x, y, ".go creature %d" % guid, BOSS_TOL, "%s's spawn (%d)" % (name, guid), z=z)
    if two:
        tx, ty, why = two_spot
        acts += [walk_to(lx, ly, "a leg toward the door, round what stands on the straight line") for lx, ly in two_legs]
        if two_hop is None:
            acts += [walk_to(tx, ty, "back toward the door to %s" % why), w(1)]
        else:
            acts += go_to("ts", tx, ty, ".go xyz %g %g %g 35" % (tx, ty, two_hop), 3.0, why)
        acts += gps_self("gts") + [
            lua("return 'twospot d=' .. math.floor(math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2)) .. ' far=' .. "
                "((math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) >= 25) and 'yes' or 'no')" % (x, y, x, y),
                "One's distance from the boss where Two comes"), w(0.5)]
        chk.append(E("far=yes", "lua", after="gts", within=25, mn=1, premise=True,
                     quote="One stands at least 25 yd from %s where Two is summoned (the boss's aggro radius is about 20 yd); otherwise cannot judge" % name))
        a6, c6 = with_two()
        acts += a6 + [say(".bot strategy +stay Two", "FALLBACK, setup: Two stays where he stands, out of the boss's aggro, until the pull"), w(2)]
        chk += c6
        acts += go_to("b2", x, y, ".go creature %d" % guid, BOSS_TOL, "%s's spawn again (%d)" % (name, guid), z=z)
    a3, c3 = proof(name, entry, classes)
    acts += a3
    chk += c3
    acts += back_off(name)
    acts += list(post)
    chk += list(post_chk)
    return setup_step(text, acts, chk)


CLEAR_KEY = {"arc": "arctiras", "bride": "bride", "aszosh": "aszosh", "tham": "tham", "damian": "damian", "volkan": "volkan"}


def rejoin(name):
    """One beside the unit again with the hold on (a player steps back to the fight; nothing the card did put him elsewhere)."""
    return [pick_alive(name, every=0.5, mx=16), FACE, MELEE_ON]


def refocus(name):
    """The unit is selected again and faced (a one-shot turn; no melee hold)."""
    return [pick_alive(name, every=0.5, mx=16), FACE]


def chat(text, after, quote, within=None, before=None, mx=1, **kw):
    return E(text, "chat", after=after, within=within, before=before, mn=1, mx=mx, quote=quote, **kw)


def pull_step(name, entry, hold, checks, text, step="Pull", trash=None, drop=(), first=None, heal_at=()):
    """The pull: engage_here (marks p, a, the clock trtA), held to a+hold s, the end mark `pe`. `trash`: the clear's key, whose entries
    (less `drop`) must not attack in the window (SHEET 5.1). `heal_at`: seconds after a at which One is healed."""
    acts = engage_here(name, entry, first=first)
    for t in heal_at:
        acts += [hold_until("trtA", t)] + heal()
    acts += [hold_until("trtA", hold), mark("pe")]
    chk = [E(first or att(entry), after="p", before="pe", mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % name)]
    if trash:
        chk.append(no_trash(trash, "p", "pe", drop))
    return Step(step, text, acts, chk + list(checks))


def out_step(name, entry, text, plain=False, checks=(), pre=(), hold=5, step="Death"):
    acts = list(pre) + rejoin(name) + boss_kill(name, entry, hold=hold, plain=plain) + [MELEE_OFF]
    chk = [E("hp- %d 0/" % entry, after="d", before="de", mn=1, premise=True,
             quote="the gated GM kill landed (FALLBACK); otherwise cannot judge")] + list(checks)
    return Step(step, text, acts, chk)


def push_window(name, pct, n, plain=False, wait=3.5, p="h"):
    """A health push to pct % between the marks <p><n> (before) / <p><n>e (under) and the window end <p><n>x, `wait` s after the push."""
    return hp_push(name, pct, "%s%s" % (p, n), "%s%se" % (p, n), plain=plain) + [w(wait), mark("%s%sx" % (p, n))]


def hdr(measures, extra=""):
    return [measures + extra]



# ================================================================ the cards
def die_at(guid, name, entry, why):
    """A boss killed in the Setup by a GM hop and a gated `.die` (the Setup's GM is on, so nothing fights back)."""
    return [say(".go creature %d" % guid, FALL_HOP % why), w(4)] + kill_named(name, entry, 1, die=True)


def zoom_shot(name, why):
    return [lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"),
            A({"shot": name}, why)]


# ---------------------------------------------------------------- Arc'tiras
ARC_HP = "hp- 93107 "  # the first hit on him: the pull's anchor for the reads that need only "he fights" (AR6, the premise)
# His aggro, the start of his in-combat timers (C++: GenericSpellMob counts only while he has a victim, from the Reset's 16 s; rows:
# TIMER_IN_COMBAT 9310705): his target set to a player. Lab round 3 (i1-20261107-070738): `target 93107 -> player` 07:14:51.100, his
# Cause Insanity 07:15:07.120 (aggro + 16.0 s), the first `hp- 93107` 07:14:54.162 (3.1 s after the aggro: One walks in), so a window
# on the first hit (a+15..a+18) began after the cast. On C++ the aggro sends an `attack start` too (`Unit::Attack` with melee); on rows
# (9310703 turns melee off, `Unit.cpp:5127-5141`) it sends none, the target change it sends on both.
ARC_AGGRO = "target 93107 -> player"
ARC_SPAWN = (-100.1, 150.5)  # SHEET 1: 93107, guid 2568954, -100.1 150.5 -40.4

# AR1 / AR2 read the SERVER's position and orientation of Arc'tiras, never the client's model (SV2 item 14, the condition of its core GO):
# `.gps` with him selected answers `X: .. Y: .. Z: .. Orientation: ..` (LANG_MAP_POSITION 101, one system line of its reply), printed by
# `HandleGPSCommand` from the selected unit's own `GetPositionX/Y()` and `GetOrientation()` (`Commands.cpp:6883-6970` on fork/1181dev
# 967e43514). The card's chat watcher parses that system line into trtGX / trtGY / trtGO; each read clears them first, so only its own
# reply can stand, and the Lua line prints the server's numbers beside the verdict (the chat log keeps the reply itself). The orientation
# difference is taken round the circle (6.283 - d past pi). The first read also says whether it is his (within 3 yd of his spawn): a `.gps`
# the server answered for another selection would be One's.
ARC_SRV_ARM = "trtGX = nil trtGY = nil trtGO = nil return 'gps armed'"
ARC_SRV1 = ("if not (trtGX and trtGY and trtGO) then return 'srv1 nogps' end trtS1X = trtGX trtS1Y = trtGY trtS1O = trtGO "
            "local s = math.sqrt((trtGX - (" + repr(ARC_SPAWN[0]) + ")) ^ 2 + (trtGY - " + repr(ARC_SPAWN[1]) + ") ^ 2) "
            "return 'srv1 o=' .. string.format('%.4f', trtGO) .. ' x=' .. string.format('%.2f', trtGX) .. ' y=' .. string.format('%.2f', trtGY) "
            ".. ' who=' .. ((s < 3) and 'arc' or 'off')")
ARC_SRV2 = ("if not (trtS1X and trtS1Y and trtS1O) then return 'srv2 nofirst' end "
            "if not (trtGX and trtGY and trtGO) then return 'srv2 nogps' end "
            "local d = math.sqrt((trtGX - trtS1X) ^ 2 + (trtGY - trtS1Y) ^ 2) "
            "local o = math.abs(trtGO - trtS1O) if o > 3.14159 then o = 6.28319 - o end "
            "return 'srv2 o=' .. string.format('%.4f', trtGO) .. ' first=' .. string.format('%.4f', trtS1O) .. ' do=' .. string.format('%.4f', o) "
            ".. ' turned=' .. ((o > 0.1) and 'yes' or 'no') .. ' d=' .. string.format('%.2f', d) .. ' moved=' .. ((d > 1) and 'yes' or 'no')")


def arc_srv_read(tag, code, why):
    """A server read of the selected Arc'tiras (the caller picked him): the `.gps` values cleared, `.gps`, its reply, the Lua verdict line
    between the marks <tag> and <tag>x."""
    return [lua(ARC_SRV_ARM, "AR1 / AR2: the last `.gps` values cleared, so only this read's reply can stand")] + gps_unit(tag) + [
        lua(code, why), w(0.5), mark(tag + "x")]


# Player control on Arc'tiras (SV2 item 14, the condition of its core GO): a taunt, root, snare, stun or fear from the party would turn him
# or hold him and his casts for the player, and the run would not show his own behaviour. One only swings (AttackTarget) and hits by GM
# `.damage` in Smite's form; Two is a Human Warrior (`scripts/lab_seed_chars.py` SPECS, talents empty) at role dps. The warrior's spells of
# that kind, by their spell_template aura (11 MOD_TAUNT, 33 MOD_DECREASE_SPEED, 26 MOD_ROOT, 12 MOD_STUN, 7 MOD_FEAR), the talent procs
# included: Taunt 355, Mocking Blow 694 / 7400 / 7402 / 20559 / 20560, Challenging Shout 1161, Hamstring 1715 / 7372 / 7373, Piercing Howl
# 12323, Improved Hamstring 23694, Charge Stun 7922, Intercept Stun 20253 / 20614 / 20615, Concussion Blow 12809, Mace Stun 5530, Revenge
# Stun 12798, Intimidating Shout 5246 and the stun it triggers on its target, 20511 (Opus review 2026-11-07: 5246 carries MOD_FEAR and
# triggers 20511 MOD_STUN). The Turtle warrior spells of the same auras in spell_template (family 4) too: Concussion Blow 45581 / 51600 /
# 51601 / 51602, Counterattack 51626-51630 (root), Improved Pummel's 58033 (snare). Rounds 1-3 and both rows rounds (2026-11-07) show none
# on him: Two's Thunder Clap 11581 (an attack speed aura, 138), Overpower, Whirlwind, Cleave and Sunder Armor only. Read as the aura on him
# (`aura+ 93107 <id> x`), whoever cast it. A root aura turns its target to its victim (`SpellAuras.cpp:3716-3718`) and a taunt to the
# taunter (`Unit.cpp:8095`, `:8160`), CANT_ROTATE or not.
ARC_CONTROL = [355, 694, 7400, 7402, 20559, 20560, 1161, 1715, 7372, 7373, 12323, 23694, 7922, 20253, 20614, 20615, 12809, 5530, 12798, 5246,
               20511, 45581, 51600, 51601, 51602, 51626, 51627, 51628, 51629, 51630, 58033]


def arc_no_control(after, before, span):
    texts = ["aura+ 93107 %d x" % sp for sp in ARC_CONTROL]
    return F(texts[0], any_=texts[1:], after=after, before=before, premise=True,
             quote="AR1 / AR2 (premise): no player taunt, root, snare, stun or fear lands on Arc'tiras in %s (`aura+ 93107 <id>` of Taunt 355, "
                   "Mocking Blow, Challenging Shout, Hamstring, Piercing Howl, Improved Hamstring, Charge / Intercept / Concussion / Mace / "
                   "Revenge stuns, Intimidating Shout and its stun 20511, Counterattack, Improved Pummel: Two is a Human Warrior, One only swings and hits by GM `.damage`); one would turn or "
                   "hold him and his casts for the player, so the step cannot be judged" % span)


def card_arctiras():
    kills = []
    for guid, nm, ent, why in ((GUID["damian"], DAMIAN, 80854, "to Damian"), (GUID["aszosh"], AZOSH, 80853, "to Aszosh"),
                               (GUID["bride"], BRIDE, 80850, "to Black Bride"), (GUID["tham"], THAM, 80852, "to Tham'Grarr")):
        kills += die_at(guid, nm, ent, "the hop " + why + ", whose death opens the Vault Door")
    kills += door_read(DOOR, "dr0")
    pre_chk = [door_reply("dr0"),
               door_check("dr0", 0, "AR5 (premise): the Vault Door is open before the pull (the four bosses' deaths opened it, `inst:106-127` / `rows:238`); "
                                    "otherwise the shut at his pull cannot be judged", premise=True)]
    post = [SELF_PICK, w(0.5), say(".quest add 40427", "FALLBACK, setup: Q1, the quest \"Ending Arc'Tiras\" (Alliance, 40427) into One's log"), w(2),
            lua("return trtq()", "Q1: the quest log read, before the kill"), w(1)]
    post_chk = [E("go+ 2004982", after="in", before="su", mn=1, premise=True,
                  quote="AR15 (premise): the obstruction 2004982 was streamed to the client in the Setup (`go+`); otherwise its `go-` cannot be judged"),
                E("done=", "lua", after="s0", before="su", mn=1, premise=True,
                  quote="Q1 (premise): the quest \"Ending Arc'Tiras\" is in One's log (`.quest add 40427`); otherwise the completion cannot be judged")]
    setup = boss_setup("Setup: a new instance, the four other bosses dead (the Vault Door open), the trash clear (SHEET 5.1), through the door to Arc'tiras, "
                       "Two beside One, the world proof (W2 at Arc'tiras), the quest", "arc", ARC, 93107,
                       ["boss_ArctirasAI", "boss_arctirasAI", RW], clear=True, pre=kills, pre_chk=pre_chk, two=True,
                       two_spot=(TWO_ARC[0], TWO_ARC[1], "30 yd east of Arc'tiras, inside the Vault Door (-63.14)"), post=post, post_chk=post_chk,
                       two_legs=ARC_EAST_LEGS, two_hop=-39.0)
    # Round 1 (i1 09:25:55): Two summoned beside One at Arc'tiras was attacked by him in the Setup (One a GM, Two the only player he saw)
    setup.checks.append(F("attack start by 93107 on ", after="s0", before="su", premise=True,
                          quote="Arc'tiras is not pulled in the Setup (Two waits 30 yd off); otherwise the pull's windows cannot be judged"))
    # the clear key of this card
    A_ = ARC_HP

    # ---- Pull: a..a+19
    # Round 2: the Setup's pull (Two summoned inside his aggro) left the Setup "cannot judge" but the Pull's AR4 red (the whisper had come in
    # the Setup); a premise of the step's own now reads that he is out of combat when One comes to pull him.
    a = [pick(ARC, every=0.5, mx=8), mark("pf"), lua("return 'fresh=' .. (UnitAffectingCombat('target') and 'no' or 'yes')",
                                                    "Arc'tiras out of combat before the pull (nobody pulled him in the Setup)"), w(0.5)] +         engage_here(ARC, 93107, first=ARC_HP) + [
        hold_until("trtA", 1), say(".bot strategy -stay Two", "FALLBACK: Two may move again (he waited 30 yd off)"), w(0.5),
        say(".bot attack Two", "the player's own bot command: Two runs in and attacks One's target (AR7 needs Two on his threat list)"), w(0.5),
        hold_until("trtA", 2)] + door_read(DOOR, "dc") + [
        hold_until("trtA", 4), pick(ARC, every=0.5, mx=8)] + arc_srv_read(
            "g1", ARC_SRV1, "AR1 / AR2: the server's first position and orientation of him, from the `.gps` reply") + [
        hold_until("trtA", 19), mark("pe"), say(".combatstop Two", "FALLBACK: Two lets go (a bot's damage could kill a 45851 HP boss before the pushes are done)"),
        w(1), mark("pz")]
    c = [E("fresh=yes", "lua", after="pf", before="p", mn=1, premise=True,
           quote="Arc'tiras is out of combat when One comes to pull him (the Setup pulled nothing); otherwise the pull's whisper and windows "
                 "cannot be judged"),
         E(ARC_HP, after="p", before="pe", mn=1, premise=True, quote="Arc'tiras fights One (the pull); otherwise cannot judge"),
         no_trash("arctiras", "p", "pe"),
         F("melee by 93107", after="p", before="pe",
           quote="AR3: no melee (`arc:40` `bCanFightInMelee=false` / `rows` 9310703): none of his swings in a..a+19"),
         chat("This prison will be your frozen tomb", "p",
              "AR4: at the pull a whisper to every member of the group, once (`arc:140-155` / `rows:221`, D3): One and Two are grouped", before="pe"),
         door_check("dc", 1, "AR5: at his pull the Vault Door shuts (`inst:85-89` / `rows:222`): `GO State: 1` at a+2 (it was 0 before, in the Setup)"),
         CAST(A_, 17503, 93107, 0, 12, "AR6: Frostbolt 17503 every 3.5 s, triggered (`arc:42-45` / `rows:135`): at least three launches in a..a+12 "
              "(a triggered cast sends no SPELL_START: the launch `spell 17503 by 93107` is read)", mn=3),
         CAST(ARC_AGGRO, 12888, 93107, 15, 3, "AR7: Cause Insanity 12888 every 16 s, triggered (`arc:47-48` / `rows:136`): once 15-18 s after "
              "his aggro (the timer runs from it: his target set to a player, `target 93107 -> player`; round 3: aggro + 16.0 s, 3.1 s before "
              "the first hit on him; Two is on his threat list from a+1; the aura is recorded, not asserted)"),
         F("start 30094 by 93107", any_=["spell 30094 by 93107 "], after="p", before="pe",
           quote="AR11: no Frost Nova before 35 % (`arc:106-110` / `rows:139`): none in a..a+19"),
         arc_no_control("p", "pz", "the pull, a..a+20 (Two's `.combatstop` included)")]
    st_pu = Step("Pull", "Arc'tiras is pulled as a player (the walk-in swing): the whisper, the Vault Door shuts, Frostbolt every 3.5 s, Cause Insanity at 16 s, "
                         "he neither moves nor turns nor melees", a, c)

    # ---- Chime: 60 %
    a = [mark("c0")] + heal() + heal_two() + [pick(ARC, every=0.5, mx=8)] + push_window(ARC, 55, 1, wait=4.5)
    c = [chat("chilling chime", "h1", "AR8: at 60 % the emote \"Arc'tiras vocalizes a chilling chime.\" once (`arc:72-82` / `rows:137`, D10: a push to 55 %)",
              before="h1x"),
         E("seen 60612 hp", after="h1", before="h1x", mn=2, mx=2, per_unit=True,
           quote="AR9: with it two Frigid Guardians 60612 (`arc:84-93` / `rows:226-227`, D4): exactly two distinct units seen in h1..h1+4.5"),
         E(att(60612), any_=["melee by 60612 on ", "start 12548 by 60612 ", "spell 12548 by 60612 "], after="h1", before="h1x", mn=1,
           quote="AR9: and they are in combat at once: a swing or a Frost Shock 12548 of theirs, or an `attack start by 60612` (a unit summoned "
                 "straight into combat sends its `attack start` before it is streamed: rounds 1-3 showed one only at a change of target)"),
         E("hp- 93107 ", after="h1", before="h1x", mn=1, premise=True, quote="the push landed (a hit on Arc'tiras); otherwise cannot judge"),
         F("start 30094 by 93107", any_=["spell 30094 by 93107 "], after="c0", before="h1x",
           quote="AR11: and still no Frost Nova at 55 % (before 35 %)"),
         arc_no_control("c0", "h1x", "the chime's push")]
    st_ch = Step("Chime", "At 60 % Arc'tiras vocalizes a chilling chime and two Frigid Guardians come, fighting at once", a, c)

    # ---- Destabilize: 35 %
    a = [mark("d0")] + heal() + heal_two() + [pick(ARC, every=0.5, mx=8)] + push_window(ARC, 30, 2, wait=0.5) + [
        stamp("trtD")] + at("trtD", 7, "h2m") + at("trtD", 14, "h2z") + [pick(ARC, every=0.5, mx=8)] + arc_srv_read(
            "g2", ARC_SRV2, "AR1 / AR2: the server's second position and orientation of him, against the first") + [w(0.5)]
    c = [chat("is destabilizing", "h2", "AR10: at 35 % the emote \"Arc'tiras is destabilizing!\" once (`arc:94-104` / `rows:138`, D10: a push to 30 %)",
              before="h2z"),
         E("hp- 93107 ", after="h2", before="h2e", mn=1, premise=True, quote="the push landed (a hit on Arc'tiras); otherwise cannot judge"),
         E("start 30094 by 93107", any_=["spell 30094 by 93107 "], after="h2e", before="h2m", mn=1,
           quote="AR11: from then on Frost Nova 30094 every 6.5 s, triggered (`arc:106-110` / `rows:139`): a cast in the first 7 s after the push"),
         E("start 30094 by 93107", any_=["spell 30094 by 93107 "], after="h2m", before="h2z", mn=1,
           quote="AR11: and one in the next 7 s (a launch has a line a target, so the casts are not counted)"),
         E("srv2 o=", "lua", after="g2", before="g2x", mn=1, premise=True,
           quote="AR1 / AR2 (premise): both server reads answered (`.gps` with Arc'tiras selected at a+4 and at h2+14, its `X: .. Orientation: ..` "
                 "line); otherwise AR1 / AR2 cannot be judged"),
         E("who=arc", "lua", latest="srv1 ", after="g2", before="g2x", premise=True,
           quote="AR1 / AR2 (premise): the first read was Arc'tiras' own (within 3 yd of his spawn -100.1 150.5, SHEET 1), not a reply for "
                 "another selection; otherwise AR1 / AR2 cannot be judged"),
         arc_no_control("d0", "g2x", "the destabilize push and its 14 s"),
         E("moved=no", "lua", after="g2", before="g2x", mn=1,
           quote="AR1: rooted: at h2+14 the server has him within 1 yd of where it had him at a+4 (the `.gps` X / Y; `arc:52-58` ROOT / 9310701; "
                 "D15)"),
         E("turned=no", "lua", after="g2", before="g2x", mn=1,
           quote="AR2: and never turns: the server's orientation of him at h2+14 is within 0.1 of the one at a+4 (the `.gps` `Orientation:`, "
                 "his `GetOrientation()` on the server, not the client's model; `arc:52-58` CANT_ROTATE / flag 536870912); green on both "
                 "worlds since SV2 item 14 (fork/1181dev 967e43514: `Spell::cast` no longer turns a caster with UNIT_STAT_CANT_ROTATE to "
                 "its spell target)")]
    st_de = Step("Destabilize", "At 35 % Arc'tiras destabilizes and from then on casts Frost Nova; he has not moved or turned", a, c)

    # ---- Evade: One and Two die
    # Round 1: One's `.die` left him at 1 HP (god, now off in the Setup) and the pick of Two never matched (pick_two now); the deaths are
    # read back as premises. Two is not revived: a bot revived beside the boss pulls him before the second pull, and no later clause needs
    # him, so he logs out. One comes back as a GM (no aggro at the revive), and the second pull is a player's again.
    # Round 4 (i1-20261107-173147, AR13 cannot judge, lua 17:39:43.608 "dead one=1 two=0"): Two had died in the Pull already (wire
    # 17:39:06.794 `hp- player-18 0/2769`: One under Cause Insanity 12888 and a 1220 Frostbolt; whether he survives the Pull is the
    # rolls'), the Chime's heal_two `.modify hp` gave the corpse 500000 health (wire 17:39:10.561; `HandleModifyHPCommand` sets health
    # on a dead unit, so the client's UnitIsDead reads him alive), and the Evade's `.die` skips a dead unit (`HandleDieCommand`:
    # `if (target->IsAlive())`). The evade itself came at One's death (wire 17:39:40.100 `go~ 4000509 state 1 -> 0`). Now Two is
    # revived first (a no-op beyond full health if he lives, `ResurrectPlayer`), then killed, and only then One: Two dies first, while
    # Arc'tiras still fights One (a Two revived after the evade would stand in the aggro of a boss out of combat and pull him). The
    # deaths are waited for (a capped poll) before the read.
    a = [mark("e0"),
         say(".revive Two", "FALLBACK: Two up first if he is a corpse already (a Pull can kill him; `.die` skips a dead unit); by name, "
                            "the slot renamer makes it the bot's")] + barrier("eb0") + [pick_two(), w(0.5),
        say_if_two(".god off", "FALLBACK: Two's god off, if the party step's is still on (said only while Two is selected)"), w(1),
        say_if_two(".die", "FALLBACK: Two leaves the fight (said only while Two is selected)")] + barrier("eb1") + [
        SELF_PICK, w(0.5), mark("e"), say(".die", "FALLBACK: One leaves the fight (the evade needs every victim dead or gone)")] + \
        barrier("eb2") + [
        until("local u = trttwo() if UnitIsDead('player') and u and UnitIsDead(u) then return true end return false", every=0.5, mx=8,
              c="the hold waits for both deaths on the client (at most 4 s)"),
        mark("ed"), lua("local u = trttwo() return 'dead one=' .. (UnitIsDead('player') and 1 or 0) .. ' two=' .. ((u and UnitIsDead(u)) and 1 or 0)",
                        "the deaths, read back"), w(4)] + door_read(DOOR, "de3") + [
        say(".gm on", "FALLBACK: One comes back as a GM, so the revive beside Arc'tiras pulls nothing"), w(1),
        SELF_PICK, w(0.5), say(".revive", "FALLBACK: One back up (self-pick first: lint revive-target)"), w(2)] + heal() + [
        say(".bot remove Two", "FALLBACK: Two logs out (no clause after the evade needs him; revived he would pull Arc'tiras early)"), w(3)]
    c = [E("dead one=1 two=1", "lua", after="ed", within=4, mn=1, premise=True,
           quote="One and Two are dead (the evade's cause); otherwise AR13 cannot be judged"),
         door_check("de3", 0, "AR13: at an evade the Vault Door opens if the boss flags are set (`inst:94-104` / `rows:232`): `GO State: 0` about 4 s "
                              "after both deaths (the flags were set in the Setup)")]
    st_ev = Step("Evade", "One and Two die and the fight is over: Arc'tiras evades and the Vault Door opens; One is revived, Two logs out", a, c)

    # ---- Again: second pull
    a = engage_here(ARC, 93107, mk="p2", ma="a2", first=ARC_HP) + [hold_until("trtA", 2)] + door_read(DOOR, "dc2") + [
        hold_until("trtA", 15), mark("p2e")]
    c = [E(ARC_HP, after="p2", before="p2e", mn=1, premise=True, quote="Arc'tiras fights One again (the second pull); otherwise cannot judge"),
         door_check("dc2", 1, "AR5 (again): the second pull shuts the Vault Door again (`inst:85-89` / `rows:222`): `GO State: 1` at a2+2"),
         F("start 30094 by 93107", any_=["spell 30094 by 93107 "], after="p2", before="p2e",
           quote="AR12: after an evade no Frost Nova before 35 % again (`rows` 9310709 sets phase 0; on C++ the reset takes the AddSpell off "
                 "since e2406b3f2, SV2 item 4, D8): none in p2..p2+15")]
    st_ag = Step("Again", "Arc'tiras is pulled again at full health: the door shuts again, no Frost Nova before 35 %", a, c)

    # ---- Death
    st_dt = out_step(ARC, 93107, "Arc'tiras is killed (a gated GM hit): the shatter emote, the obstructions go, the armory appears, the door opens, the quest completes",
                     checks=[
                         chat("You hear something shatter behind you!", "d",
                              "AR14: at his death the emote \"You hear something shatter behind you!\" once (`arc:121` / `rows:141`)", before="de"),
                         # A GM-mode client keeps a despawned object (`GameObject::IsVisibleForInState`, the non-GM block from
                         # `GameObject.cpp:1279`), so AR15 needs One with GM off at the death (module / rows GO review M8, trt b11eff67).
                         # A GM-mode One is no target (his threat goes offline and Arc'tiras drops him), and One is the only player
                         # left (Two logged out at the evade): his target still One before the kill says GM is off (engage_here's
                         # `.gm off` in Again; nothing after it turns GM on).
                         E("target 93107 -> player [", latest="target 93107 -> ", before="d", premise=True,
                           quote="AR15 / AR16 (premise): One's GM mode is off before the kill: Arc'tiras' latest target is One (a GM-mode "
                                 "client keeps a despawned object, `GameObject.cpp:1279`, and a GM-mode One would be no target); otherwise "
                                 "the death's `go-` cannot be judged"),
                         E("go- 2004982", after="d", anchor="hp- 93107 0/", plus=0, within=6, mn=1, when=["go+ 2010867", "go- 2010591"],
                           quote="AR15: the obstruction 2004982 (guid 5001265) despawns at his death (`arc:123-133` / `rows:234`): the wire's `go-` "
                                 "within 6 s of the killing hit (`hp- 93107 0/`), while One stands beside him: since SV2 item 16 the despawn "
                                 "sends a visibility update, so a client that does not move loses it at once (before it, rounds 2 / 3 on C++: "
                                 "d+12.8 / d+14.8 s, only on the walk east; rows rounds: death + 2.0 s); guarded: it applies only when the wire "
                                 "shows another of the death's object changes in the window (the armory's `go+` or the decoration's `go-`), "
                                 "so a wire that streams none gives n/a, not a red; the shot below is the owner’s look"),
                         E("go- 2010591", after="d", anchor="hp- 93107 0/", plus=0, within=6, mn=1, when=["go+ 2010867", "go- 2004982"],
                           quote="AR15: and the obstruction decoration 2010591 (guid 5001289) (`arc:123-133` / `rows:235`, the same despawn), "
                                 "in the same 6 s, guarded the same way"),
                         E("go+ 2010867", after="d", anchor="hp- 93107 0/", plus=0, within=6, mn=1, when=["go- 2004982", "go- 2010591"],
                           quote="AR16: the Vault Armory Equipment 2010867 appears at -46.262 179.477 -40.0506 (`arc:136` / `rows:236`), about "
                                 "60 yd from One (inside the visibility range), within 6 s of the killing hit: the wire's `go+` (every round "
                                 "so far: at the hit itself), guarded: it applies only when the wire shows an obstruction's `go-` in the window")])
    st_dt.actions += [w(1)] + door_read(DOOR, "dr3") + [
        lua("return trtq()", "Q1: the quest log read, after the kill"), w(1),
        ] + [walk_to(lx, ly, "a leg east, round the statue 2002049 (round 2: the straight walk stopped at it, 37 yd from the passage)")
             for lx, ly in ARC_EAST_LEGS] + [
        walk_to(-78.0, 154.0, "the last yards east, turned to the obstructions' place (-46.1 155.5 / -46.4 144.1), 32 yd on, so the shot shows it; "
                "rows round (i3-20261107-074023): the walk on to -52 150 dropped One through the passage's floor at -72.1 154.3 and the core's "
                "anti-undermap (MovementHandler.cpp:1143-1170) put him at the Elwynn graveyard before the shot"),
        w(3)] + zoom_shot("obstructions_gone", "AR15: the passage east of the door shows no obstruction (the owner’s look)")
    st_dt.checks += [
        door_check("dr3", 0, "AR17: his death opens the Vault Door (`inst:106-127` case 93107 / `rows:237-238`): `GO State: 0` at d+7 (it was shut since the second pull)"),
        E("done=1", "lua", after="dr3", within=6, mn=1, quote="Q1: the quest \"Ending Arc'Tiras\" completes with the kill (`isComplete` 1 in the quest log, base quest 40427)"),
        EYES("obstructions_gone", "AR15: the shot shows the passage east of the Vault Door with no obstruction in it (`arc:123-133`; the wire's `go-` is the clause, "
                                  "this is the owner’s look)")]

    hd = ("Measures W2, W3, X1, Q1, AR1-AR17. Recorded only: AR18 (the obstructions stay gone for 7 days on C++ since 8e6812843, SV2 item 11; "
          "the rows delta is in sv-rows): proving an absence past the old 300 / 900 s respawn is a 15 min wait, not built. Not asserted: the aura "
          "of Cause Insanity on Two (AR7's second half). The Setup kills Damian, Aszosh, Black Bride and Tham'Grarr by a GM hop and `.die` so the "
          "Vault Door is open (the fourth death opens it on C++ since 3f3f4185d; on a rows world before sv-rows the first does, VD3: either way "
          "it is open by the pull), clears the %d trash spawns in reach of the door and of Arc'tiras, and quests "
          "One for 40427. The pull is anchored on the first `hp- 93107` line (on rows he sends no `attack start`, melee off), AR7 on his aggro "
          "(`target 93107 -> player`, where his timers start; round 3: 3.1 s before the first hit). All three of his "
          "spells are triggered and send no SPELL_START: the clauses read the launch (`spell N by 93107`) as the alternative, with no `max`. "
          "Every door read (GO State) is from where One stands (a guess, SHEET 7) and carries its reply premise: no reply is n/a. AR15 / AR16 "
          "read the wire's `go-` / `go+` within 6 s of the killing hit, before One walks (since SV2 item 16 the despawn sends a visibility "
          "update; before it the C++ `go-` came only on the walk), each guarded by `when` on the others, with a shot after the walk as the "
          "owner’s look. AR1 / AR2 read the server, not the client: `.gps` with him selected at a+4 and at h2+14, the reply's `X: .. "
          "Orientation: ..` line compared in the Lua (SV2 item 14's GO); a premise forbid in Pull, Chime and Destabilize keeps a player's taunt, "
          "root, snare, stun or fear off him (`aura+ 93107 <id>`, Two is a Human Warrior). AR9's \"in combat at once\" reads their swings or Frost Shock (a unit summoned "
          "into combat streams no `attack start`). The SHEET's "
          "Timers / Spells steps are folded into Pull (a window cannot cross a step). Two is offline from before the way in to the end of the "
          "clear (round 1: online, he fought the entrance's trash through the clear and drew two creatures to the fight); he is logged in, "
          "invited and summoned 30 yd east of Arc'tiras (One walks there round the statue 2002049 on his east axis: round 2's straight "
          "walk stopped at it 17 yd from him, inside his aggro; a marked `.go xyz` if the walk ends more than 3 yd off), waits there "
          "(`+stay`), and runs in at a+1 by One's `.bot attack`; healed with "
          "`.modify hp 500000`; dead at the evade, he logs out. One's god is off from the Setup (round 1: `.die` left him at 1 HP). "
          "Expected reds: none on either world (AR2 since SV2 item 14, fork/1181dev 967e43514: `Spell::cast` no longer turns a caster with "
          "UNIT_STAT_CANT_ROTATE to its target; AR15 / AR16 at the death since SV2 item 16; AR12 is green on C++ since e2406b3f2)."
          % len(CLEAR["arctiras"]))
    add("sv-arctiras", "Arctiras", "Stormwind Vaults: Arc'tiras -- the rooted frost caster, the chime, the nova, the evade, the death (AR1-AR17, Q1)",
        finish(setup, [st_pu, st_ch, st_de, st_ev, st_ag, st_dt]), 420 + clear_est("arctiras"), "both", [hd], trash_why=trash_why("arctiras"),
        companion=["Two"])



def mana_read(name, row):
    """AS1 / TG6: the unit's mana, read in the Setup (Reset sets 50000 on C++, `rows:22-23` on rows): `UnitManaMax('target')`."""
    acts = [pick(name, every=0.5, mx=8), mark("m0"), lua("return 'mana=' .. UnitManaMax('target')", "%s: the unit's maximum mana" % row), w(1)]
    chk = [E("mana=50000", "lua", after="m0", within=4, mn=1,
             quote="%s: mana 50000 (Reset on C++, the template row on rows; the base template has 0)" % row)]
    return acts, chk


# ---------------------------------------------------------------- Black Bride
def card_black_bride():
    setup = boss_setup("Setup: a new instance, the trash clear (SHEET 5.1), a walk to Black Bride, the world proof (W2 at Black Bride)",
                       "bride", BRIDE, 80850, cls("boss_black_brideAI"))
    A_ = att(80850)
    L = "chat"
    st_pu = pull_step(BRIDE, 80850, 41, [
        chat("Come and meet your end.", "p", "BB1: the pull yell once (`bb:17-26` / `rows:142`)", before="pe"),
        F("start 7074 by 80850", after="p", anchor=A_, plus=0, within=5,
          quote="BB2: no Screams of the Past 7074 before 6 s (`bb:23` / `rows:145`): none in a..a+5"),
        T(A_, "start 7074 by 80850", 5.5, 3, "BB2: Screams of the Past 7074 at 6 s: once in a+5.5..a+8.5", mx=1),
        T(A_, "I would've done anything for your love.", 5.5, 3.5, "BB2: and its line with it", log=L),
        T(A_, "start 7074 by 80850", 25.5, 4, "BB2: and every 20 s: once in a+25.5..a+29.5", mx=1),
        T(A_, "I would've done anything for your love.", 25.5, 4.5, "BB2: and its line with the second", log=L),
        T(A_, "start 17228 by 80850", 9.5, 3, "BB3: Shadow Bolt Volley 17228 at 10 s (`bb:24`, `bb:168-172` / `rows:146`): once in a+9.5..a+12.5", mx=1),
        T(A_, "Infidels!", 9.5, 3.5, "BB3: and its line with it", log=L),
        T(A_, "start 17228 by 80850", 24.5, 3, "BB3: and every 15 s: once in a+24.5..a+27.5", mx=1),
        T(A_, "Infidels!", 24.5, 3.5, "BB3: and its line with the second", log=L),
        T(A_, "start 28873 by 80850", 15.5, 5, "BB4: Lich Slap 28873 at 16-18 s (`bb:22`, `bb:132-136` / `rows:144`): in a+15.5..a+20.5"),
        T(A_, "Your touch defiles me, I am only his!", 15.5, 5.5, "BB4: and its line with it", log=L)],
        "Black Bride is pulled as a player: the yell, Screams of the Past at 6 s and every 20 s, Shadow Bolt Volley at 10 s and every 15 s, "
        "Lich Slap at 16-18 s", trash="bride", heal_at=(15, 30))
    st_ou = out_step(BRIDE, 80850, "Black Bride is killed (a gated GM hit): her death say",
                     checks=[chat("D-Damien", "d", "BB6: the death say \"D-Damien, my.. my love.\" once (`bb:28-30` / `rows:143`)", before="de")])
    hd = ("Measures W2, W3, X1, BB1-BB4, BB6; BB5 (at least 2 s between two of her spells) is recorded, not asserted: the windows above already "
          "allow the push. The SHEET's Timers step is folded into Pull (a window cannot cross a step). One has 500000 health and is healed at "
          "a+15 and a+30. Expected reds: none on either world.")
    add("sv-black-bride", "Black-Bride", "Stormwind Vaults: Black Bride -- the yell, Screams of the Past, Shadow Bolt Volley, Lich Slap, the death say (BB1-BB4, BB6)",
        finish(setup, [st_pu, st_ou]), 240 + clear_est("bride"), "both", [hd], trash_why=trash_why("bride"))


# ---------------------------------------------------------------- Aszosh Grimflame
def card_aszosh():
    am, cm = mana_read(AZOSH, "AS1")
    setup = boss_setup("Setup: a new instance, the trash clear (SHEET 5.1), a walk to Aszosh Grimflame, his mana, the world proof (W2 at Aszosh)",
                       "aszosh", AZOSH, 80853, ["boss_aszosh_grimbladeAI", "boss_aszosh_grimflameAI", RW], post=am, post_chk=cm)
    A_ = att(80853)
    st_pu = pull_step(AZOSH, 80853, 22, [
        chat("I was amongst the first", "p", "AS2: the pull yell once (`asz:31-46` / `rows:147`)", before="pe"),
        T(A_, "start 17618 by 80853", 0, 2, "AS3: Risen Lackey 17618 on himself at once (`asz:312-347` / `rows:154`): in a..a+2"),
        T(A_, "seen 10482 hp", 0, 4, "AS3: and the lackey 10482 is there: seen in a..a+4"),
        T(A_, "start 18656 by 80853 at player", 14.5, 3, "AS5: Corruption 18656 at 15 s on One (`asz:280-307` / `rows:149`): once in a+14.5..a+17.5", mx=1)],
        "Aszosh is pulled as a player: the yell, the Risen Lackey at once, Corruption at 15 s", trash="aszosh", heal_at=(10,))
    # Lackey: the lackey dies, the next is called
    a = [mark("l")] + kill_named(LACKEY, 10482, 3, die=True) + [mark("le")]
    c = [E("start 17618 by 80853", after="l", before="le", mn=1,
           quote="AS3: whenever no living lackey is within 500 yd he calls one (`asz:312-347`, polled every 0.4 s / 35001): a new Risen Lackey 17618 within "
                 "the kill and the 3 s after it"),
         E("hp- 10482 0/", after="l", before="le", mn=1, premise=True, quote="the gated GM kill of the lackey landed (FALLBACK); otherwise cannot judge")]
    st_la = Step("Lackey", "The Risen Lackey is killed: Aszosh calls another at once", a, c)
    # Drain: 75 / 35 / 15 %
    a, c = [], []
    for n, pct, yell, row in ((1, 75, "Your strength becomes my own!", "80 %"), (2, 35, "I will take everything you have!", "40 %"),
                              (3, 15, "You will serve me soon!", "20 %")):
        a += heal() + [pick(AZOSH, every=0.5, mx=8)] + push_window(AZOSH, pct, n, wait=6.5)
        c += [E("start 11700 by 80853", after="h%d" % n, before="h%dx" % n, mn=1, mx=1,
                quote="AS6: Drain Life 11700 at %s (`asz:186-243` / `rows:150-152`, D10: a push to %d %%): once in the 6.5 s after the push "
                      "(Mind Blast's 1.5 s cast can come first)" % (row, pct)),
              chat(yell, "h%d" % n, "AS6: and its yell once", before="h%dx" % n, mx=1)]
    c += [E("start 10947 by 80853", after="h1", before="h1x", mn=1,
            quote="AS7: Mind Blast 10947 when more than 5 % of his health is lost since the last (`asz:248-275` / `rows:153`): the first push is 25 %; "
                  "it waits out a Drain Life channel (5 s, `NOT_CASTING`), hence the 6.5 s window"),
          E("hp- 80853 ", after="h1", before="h1e", mn=1, premise=True, quote="the push landed (a hit on Aszosh); otherwise cannot judge")]
    st_dr = Step("Drain", "Aszosh at 75, 35 and 15 %: Drain Life with its yell each time, Mind Blast after the first push", a, c)
    st_ou = out_step(AZOSH, 80853, "Aszosh is killed (a gated GM hit): his death say",
                     checks=[chat("Your will is not your", "d", "AS9: the death say \"Your will is not your... *cough* ...own...\" once (`asz:48-51` / `rows:148`)", before="de")])
    hd = ("Measures W2, W3, X1, AS1-AS3, AS5-AS7, AS9. Not asserted: AS4 / AS8 (lines at 1 in 2: chance), AS10 (an evade costs a second pull). "
          "The Lackey step kills the one Risen Lackey 10482 by `.die` (a FALLBACK) and reads the new 17618; the SHEET's Pull / Lackey / Drain "
          "order is kept. Each push has a 6.5 s window (Drain Life is a 5 s channel and Mind Blast waits for it: its start is read, not its "
          "ticks). Expected reds: none on either world.")
    add("sv-aszosh", "Aszosh", "Stormwind Vaults: Aszosh Grimflame -- the Risen Lackey, Corruption, Drain Life at 80/40/20 %, Mind Blast, the death say (AS1-AS3, AS5-AS7, AS9)",
        finish(setup, [st_pu, st_la, st_dr, st_ou]), 270 + clear_est("aszosh"), "both", [hd], trash_why=trash_why("aszosh"))


# ---------------------------------------------------------------- Tham'Grarr
def card_thamgrarr():
    am, cm = mana_read(THAM, "TG6")
    setup = boss_setup("Setup: a new instance, the trash clear (SHEET 5.1), a walk to Tham'Grarr, his mana, the world proof (W2 at Tham'Grarr)",
                       "tham", THAM, 80852, cls("boss_thamgrarrAI"), post=am, post_chk=cm)
    A_ = att(80852)
    TH1 = "Finally, something to amuse me."
    st_pu = pull_step(THAM, 80852, 38, [
        chat(TH1, "p", "TG1: at the pull Tham says it once (`tg:20-34`, `tg:163` / `rows:164`, D13)", before="pe"),
        E("Kill them, kill them all!", "chat", after="p", anchor=TH1, anchor_log="chat", plus=1.2, within=2.8, mn=1, mx=1,
          quote="TG1: and Grarr yells it once, at least 1.25 s after Tham's line (`tg:89-94` / `rows:156-157`)"),
        # Round 1 (i1 sv-thamgrarr, 09:30): under the lab's load (client stalls of 2-4 s, trt.log silent 08:30:30-33 and 42-43) Rain of Fire
        # started at a+11.4, Fireball at a+23.3, Knock Away at a+32.4: the 4 s pops slip. The windows are wider and the lines hang on their
        # own cast (`tg:218-223` / `tg:260-265`: the cast, then Tham's line and Grarr's through the 1.25 s text queue).
        T(A_, "start 19717 by 80852", 10.5, 6, "TG2: Rain of Fire 19717, due at 6 s (`tg:218-223` / `rows:165`), is cast at a+12 on both worlds: "
                                               "one pop per 4 s (`tg:173-185` / `rows:278`) and the Ice Block poll, due first, takes the 4 s and 8 s pops "
                                               "(%s): once in a+10.5..a+16.5 (the lab's load slips a pop)" % SQ, mx=1),
        E("Death comes from above.", "chat", after="p", anchor="start 19717 by 80852", plus=0, within=4, mn=1,
          quote="TG2: and Tham's line with it (the 1.25 s text queue)"),
        E("Grarr sees puny people dance! Dance more for Grarr!", "chat", after="p", anchor="start 19717 by 80852", plus=0, within=5, mn=1,
          quote="TG2: and Grarr's line 1.25 s after"),
        T(A_, "start 25306 by 80852", 18.5, 11.5, "TG3: Fireball 25306, due at 10 s (`tg:237-246` / `rows:166`), is cast at a+20 (the 16 s pop is the "
                                                "poll's again, %s): in a+18.5..a+30 (round 1 under load: a+23.3)" % SQ),
        T(A_, "start 18670 by 80852", 22.5, 13.5, "TG4: Knock Away 18670, due at 12-14 s (`tg:260-265` / `rows:167`), is cast at a+24 (%s): "
                                                  "in a+22.5..a+36 (round 1 under load: a+32.4)" % SQ),
        E("You're making me angry!", "chat", after="p", anchor="start 18670 by 80852", plus=0, within=4, mn=1,
          quote="TG4: and Tham's line with it"),
        E("Back, stay back!", "chat", after="p", anchor="start 18670 by 80852", plus=0, within=5, mn=1,
          quote="TG4: and Grarr's line 1.25 s after")],
        "Tham'Grarr is pulled as a player: his and Grarr's lines; one spell every 4 s, the Ice Block poll taking every other pop: Rain of Fire "
        "at 12 s, Fireball at 20 s, Knock Away at 24 s",
        trash="tham", heal_at=(10, 18, 28))
    a = [mark("i0")] + heal() + [pick(THAM, every=0.5, mx=8)] + hp_push(THAM, 8, "h1", "h1e") + [
        until("return trtheard('I will not fail!')", every=0.5, mx=40,
              c="the hold waits for Tham's Ice Block yell: the 4 s spaced queue pops the Ice Block poll up to ~12 s after the push (%s)" % SQ),
        w(3), mark("h1x"), pick(THAM, every=0.5, mx=8)] + push_window(THAM, 5, 2, plain=True, wait=5.5)
    c = [E("start 11958 by 80852", after="h1", before="h1x", mn=1, mx=1,
           quote="TG5: Ice Block 11958 at 10 %, once (`tg:272-300` / `rows:168`, D10: a push to 8 %): once between the push and 3 s after "
                 "Tham's yell (up to 20 s)"),
         chat("I will not fail!", "h1", "TG5: Tham's yell with it, once (`tg:107-112` / `rows:289`)", before="h1x"),
         chat("Grarr starting to feel cold", "h1", "TG5: and Grarr's say with it, once", before="h1x"),
         E("hp- 80852 ", after="h1", before="h1e", mn=1, premise=True, quote="the push landed (a hit on Tham'Grarr); otherwise cannot judge"),
         F("start 11958 by 80852", after="h2", before="h2x",
           quote="TG5: once only: a second push to 5 % (the plain form, which passes Immune) casts no second Ice Block in h2..h2+5.5")]
    st_ic = Step("Ice", "At 10 % Tham'Grarr casts Ice Block with both lines; pushed further down it is not cast again", a, c)
    st_ou = out_step(THAM, 80852, "Tham'Grarr is killed (a plain GM hit: he is in his Ice Block): Tham's and Grarr's death lines", plain=True,
                     checks=[chat("Defeated by mongrels", "d", "TG7: at his death Tham says \"Defeated by mongrels...\" once (`tg:38-42` since 643617311, SV2 "
                                  "item 6; JustDied runs before the instance hook, Unit.cpp:1429 / broadcast_text 8085268 by 93109 in sv-rows)", before="de"),
                             chat("Tham, Grarr not feel so good", "d", "TG7: and Grarr says \"Tham, Grarr not feel so good...\" once (`tg:38-42` / "
                                  "broadcast_text 8085269 by 93110 in sv-rows)", before="de")])
    hd = ("Measures W2, W3, X1, TG1-TG7. Tham'Grarr pops one spell every 4 s and the Ice Block poll (due every 0.4 s) takes every other pop "
          "on both worlds (`tg:173-185`, `rows:278`; SHEET 9, F1): Rain of Fire comes at 12 s, Fireball at 20 s, Knock Away at 24 s (the "
          "windows allow the lab's load: round 1 had them at 11.4, 23.3 and 32.4 s; the lines hang on their own cast), and the Ice "
          "Block up to ~12 s after its push (the hold waits for Tham's yell). The SHEET's Spells step is folded into Pull (a window cannot cross a "
          "step). The Ice Block is cast at 9 % on rows and 10 % on C++ alike: the push to 8 % crosses both; it re-arms at every pull on C++ since "
          "88c349866. The kill is the plain form `.damage N` (spell-form damage is Immune against an Ice Block). Expected reds: TG7 on a rows "
          "world until sv-rows (the death lines 8085268 / 8085269 are in that package); none on C++.")
    add("sv-thamgrarr", "Thamgrarr", "Stormwind Vaults: Tham'Grarr -- the two voices, Rain of Fire, Fireball, Knock Away, Ice Block, the death lines (TG1-TG7)",
        finish(setup, [st_pu, st_ic, st_ou]), 250 + clear_est("tham"), "both", [hd], trash_why=trash_why("tham"))



# ---------------------------------------------------------------- Damian the Ripper
def backstab_mods(after, before, row, crit, when=None):
    """The Backstab's damage cut or raised by what SV2 item 15 keeps (module / rows GO review M1, trt b11eff67): the armor is gone on both
    modes, the damage-taken modifiers, the crit, absorb, resist and shield block still apply (`Object.cpp:4587-4596`,
    `Spells/Spell.cpp:1509`). Read on the client's combat log, the line the hit writes ("Damian's Backstab hits you for N." with
    " (N absorbed)" / " (N blocked)", "crits you for", "You absorb ...", "... was blocked."): premises, so an absorb or a block (and for
    the half Backstab a crit, which now kills) makes the step "cannot judge", not a red. One wears no shield (`lab_seed_chars.py` GEAR)
    and has no absorb; Damian fights One alone, so any absorb or block line in the window is One's. The first premise is the
    Backstab's own combat line: the log is alive in the window, so the forbid's silence is a reading. `when` (the Backstab's landed
    launch, read on the wire) guards both: a missed Backstab writes no "Damian's Backstab" line (the client folds it into "Damian misses
    you.", i2-20261107-173147 combat 17:38:51.294) and deals nothing to cut, so they are n/a, not a cannot judge."""
    texts = (["Backstab crits you"] if crit else []) + ["absorb", "blocked"]
    g = {"when": [when], "when_log": "wire"} if when else {}
    return [E("Damian's Backstab ", "combat", after=after, before=before, mn=1, premise=True,
              quote="%s (premise): the client's combat log has the Backstab's line in the window (the log the next premise reads is "
                    "alive)%s; otherwise cannot judge" % (row, ", when it landed" if when else ""), **g),
            F(texts[0], "combat", any_=texts[1:], after=after, before=before, premise=True, **g,
              quote="%s (premise): no absorb and no shield block on One%s in the window (combat log `absorb` / `blocked`%s): SV2 item "
                    "15 took the armor off, these still cut the Backstab (module / rows GO review M1); otherwise cannot judge"
                    % (row, ", and the Backstab no crit" if crit else "", " / `Backstab crits you`" if crit else ""))]


# Round 4 (i2-20261107-173147 sv-damian, Vanish10 cannot judge): the third Backstab was a melee Miss (wire 17:38:51.293 `spell 46320 by
# 80854 Miss on player`, combat 17:38:51.294 "Damian misses you.", lua 17:38:55.722 "v3 ratio=98 half=no"). The C++ `CastCustomSpell`
# (`dam:78-90`) and rows 8085432 cast a physical 46320 that the core rolls like a swing, so any one Backstab can miss, dodge or parry;
# DA6 reads the launch with any outcome and judges the half on each one that lands (DA7 likewise for the kill).
BS_HIT = "spell 46320 by 80854 hit on player"
BS_MISS = ["spell 46320 by 80854 %s on player" % m for m in ("Miss", "Dodge", "Parry", "Block")]


def vanish_step(n, pct, yell, row):
    """One vanish (DA4-DA6): One healed to full, his place and health ratio stored, Damian pushed under the threshold; the vanish, the
    yell, the `gone`, the reappearance (Damian within 4 yd of One), the Backstab (half of One's health)."""
    v = "v%d" % n
    a = [mark("vs%d" % n)] + heal() + gps_self("gs%d" % n) + [lua("return trtsnap()", "DA5: One's place, stored")] + refocus(DAMIAN) + \
        hp_push(DAMIAN, pct, v, v + "e") + [
         until("return trtheard('%s')" % yell.replace("'", "\\'"), every=0.5, mx=40,
               c="the hold waits for the vanish yell: the 2 s spaced queue (three polls) pops the vanish up to ~10 s after the push (%s)" % SQ),
         lua("return trthp0()", "DA6: One's health ratio, stored (nothing hits him while Damian is vanished)"), stamp("trtV"),
         hold_until("trtV", 4.5), pick(DAMIAN, every=0.5, mx=10)] + gps_unit("gu%d" % n) + [
         lua("return trtmoved('%s', 4)" % v, "DA5: Damian's place against One's"), w(1.5), lua("return trthr('%s')" % v, "DA6: One's health ratio after"),
         w(0.5), mark("%sz" % v)] + refocus(DAMIAN)
    c = [E("hp- 80854 ", after=v, before="%se" % v, mn=1, premise=True, quote="the push landed (a hit on Damian); otherwise cannot judge"),
         E("start 24222 by 80854", after=v, before="%sz" % v, mn=1, mx=1,
           quote="DA4: Vanish 24222 at %s (`dam:353-407` / `rows:184-186`, D10: a push to %d %%): once" % (row, pct)),
         chat(yell, v, "DA4: and its yell once", before="%sz" % v),
         E("gone 80854", after=v, before="%sz" % v, mn=1, when=["seen 80854"],
           quote="DA5: he is invisible 0.8 s after the vanish (`dam:43-91` / `rows:188-193`): the wire's `gone 80854`, a guess (SHEET 7), guarded: it "
                 "applies only when the wire shows him streamed in again (`seen 80854`) in the window, so a wire that sends no gone / seen pair for "
                 "an invisibility gives n/a, not a red"),
         E("moved=no", "lua", after="gu%d" % n, within=4, mn=1,
           quote="DA5: he is back 3 s after it within 4 yd of One (2.5 yd behind him, a point the core checks for collision, `Object.cpp:1834-1842`; "
                 "the `.gps` of both, the behind-ness is not read; D6)"),
         E(BS_HIT, any_=BS_MISS, after=v, before="%sz" % v, mn=1,
           quote="DA6: Backstab 46320 at One after the vanish (`dam:78-90` / `rows:391`, 35019: One above 40 %): its launch on One, `hit` "
                 "or a melee roll's miss word (`Miss` / `Dodge` / `Parry` / `Block`; the cast is the script's, the roll is the core's)"),
         E("half=yes", "lua", after=v, before="%sz" % v, mn=1, when=[BS_HIT], when_log="wire",
           quote="DA6: for half his health: One's health ratio after is 0.4-0.6 of the one before (armor-blind since SV2 item 15 on "
                 "both modes), judged on every Backstab that lands (guarded by its `hit` in the step: a missed one deals nothing, n/a, "
                 "and the other vanishes judge it)")] + backstab_mods(v, "%sz" % v, "DA6", True, when=BS_HIT)
    return Step({1: "Vanish70", 2: "Vanish40", 3: "Vanish10"}[n],
                "Damian at %s: he vanishes with his yell, is back behind One and backstabs for half his health" % row, a, c)


def card_damian():
    setup = boss_setup("Setup: a new instance, the trash clear (SHEET 5.1), a walk to Damian, the world proof (W2 at Damian)",
                       "damian", DAMIAN, 80854, cls("boss_damian_the_ripperAI"))
    A_ = att(80854)
    # Pull + Strikes (the SHEET's two steps are one: a window cannot cross a step)
    a = engage_here(DAMIAN, 80854) + [FACE, MELEE_ON, hold_until("trtA", 8), MELEE_OFF] + heal() + rejoin(DAMIAN) + [hold_until("trtA", 28), mark("pe"), MELEE_OFF]
    c = [E(att(80854), after="p", before="pe", mn=1, premise=True, quote="Damian fights One (the pull); otherwise cannot judge"),
         no_trash("damian", "p", "pe"),
         chat("What's this, victims fighting their way to me", "p", "DA1: the pull yell once (`dam:17-33` / `rows:183`)", before="pe"),
         T(A_, "start 11294 by 80854", 15.5, 3, "DA2: Sinister Strike 11294 at his victim, due at 10 s (`dam:192`, `dam:300-315` / `rows:196`, D1), is "
                                                 "cast at a+16 on both worlds: one pop per 2 s (`dam:198`, `dam:224` / `rows:319`) and the three polls "
                                                 "(vanish, Dark Mending, Madness), due first, take the pops before it (%s): once in a+15.5..a+18.5" % SQ, mx=1),
         T(A_, "My blade craves your blood!", 15.5, 3.5, "DA2: and its yell with it", log="chat"),
         T(A_, "start 11286 by 80854", 23.5, 3.5, "DA3: Gouge 11286 at a player who faces him, due at 15 s (`dam:191`, `dam:272-293` / `rows:195`, D1, D2), "
                                                  "is cast at a+24 (%s): in a+23.5..a+27; One faces him in melee (the hold keeps him facing). The C++ "
                                                  "cast is triggered (`DoCast(randomPlayer, SpellGouge, true)`): no SPELL_START, so its launch "
                                                  "`spell 11286 by 80854` is read too (round 1 had the launch only)" % SQ,
           any_=["spell 11286 by 80854 "]),
         T(A_, "You should stay quiet for a while!", 23.5, 4, "DA3: and its yell with it", log="chat")]
    st_pu = Step("Pull", "Damian is pulled as a player and fought in melee: the yell, Sinister Strike at 16 s, Gouge at 24 s (one move per 2 s, "
                         "three polls ahead of them)", a, c)

    st_v1 = vanish_step(1, 65, "The shadow's veil embraces me!", "70 %")
    st_v2 = vanish_step(2, 35, "Now you see me, now you don't!", "40 %")
    st_v3 = vanish_step(3, 8, "Think fast, where am I now?", "10 %")

    a = [mark("m0")] + heal() + refocus(DAMIAN) + push_window(DAMIAN, 4, 4, wait=11.0)
    c = [E("hp- 80854 ", after="h4", before="h4e", mn=1, premise=True, quote="the push landed (a hit on Damian); otherwise cannot judge"),
         E("start 16588 by 80854", after="h4", before="h4x", mn=1, mx=1,
           quote="DA8: Dark Mending 16588 at 5 %%, once (`dam:233-265` / `rows:194`, D10: a push to 4 %%): in the 11 s after the push (%s)" % SQ),
         chat("In pain I find salvation", "h4", "DA8: and its yell once", before="h4x")]
    st_me = Step("Mending", "At 5 % Damian casts Dark Mending, once, with his yell", a, c)

    a = [mark("m1")] + heal() + refocus(DAMIAN) + push_window(DAMIAN, 0.5, 5, wait=11.0) + [
        lua("return 'dead=' .. (UnitIsDead('player') and 1 or 0)", "DA9: One is dead (Ripper's Madness kills his victim)"), w(1), mark("h5z"), SELF_PICK, w(0.5),
        say(".revive", "FALLBACK: One back up (self-pick first: lint revive-target; Damian evades)"), w(2)] + heal() + [w(8)]
    c = [E("hp- 80854 ", after="h5", before="h5e", mn=1, premise=True, quote="the push landed (a hit on Damian); otherwise cannot judge"),
         chat("The Shadow demands justice!", "h5", "DA9: Ripper's Madness at 1 %: his yell once (`dam:322-346` / `rows:197`, D10: a push to 0.5 %)", before="h5z"),
         E("dead=1", "lua", after="h5", before="h5z", mn=1, quote="DA9: and his victim, One, dead (`DoKillUnit`)")]
    st_ma = Step("Madness", "At 1 % Damian yells and kills his victim; One is revived and Damian evades", a, c)

    # Again: One at 35 %, Damian pushed to 65 %: the Backstab kills
    a = engage_here(DAMIAN, 80854, mk="p2", ma="a2") + heal() + [SELF_PICK, w(0.5), mark("lo"),
        lua("local m = UnitHealthMax('player') local h = UnitHealth('player') SendChatMessage('.damage ' .. math.floor(h - 0.35 * m), 'SAY') "
            "return 'drop'", "FALLBACK: One brought to 35 % by a self `.damage` (a Lua `.damage` hits the old selection, so he selects himself first)"),
        w(1.5), mark("loe"),
        lua("return 'low=' .. ((UnitHealth('player') / UnitHealthMax('player') < 0.4) and 'yes' or 'no')", "DA7: One's health is under 40 %")] + rejoin(DAMIAN) + \
        hp_push(DAMIAN, 65, "v4", "v4e") + [
        until("return trtheard('Another one bites the dust.')", every=0.5, mx=40,
              c="the hold waits for the killing Backstab's yell (the vanish pops up to ~10 s after the push, the Backstab 3 s later; %s)" % SQ),
        w(1), mark("v4x"), mark("rd"), lua("return 'dead=' .. (UnitIsDead('player') and 1 or 0)", "DA7: One is dead"), w(1), mark("rde"),
        MELEE_OFF, SELF_PICK, w(0.5), say(".revive", "FALLBACK: One back up (self-pick first)"), w(2)] + heal() + [w(8)]
    c = [E(att(80854), after="p2", before="lo", mn=1, premise=True, quote="Damian fights One again (the second pull); otherwise cannot judge"),
         E("low=yes", "lua", after="loe", within=4, mn=1, premise=True, quote="DA7 (premise): One is under 40 % when Damian vanishes"),
         E("hp- 80854 ", after="v4", before="v4e", mn=1, premise=True, quote="the push landed (a hit on Damian); otherwise cannot judge"),
         chat("Another one bites the dust.", "v4", "DA7: at 40 % or under the Backstab is for his whole health, with his yell (`dam:78-90` / `rows:390-393`)", before="v4x"),
         E(BS_HIT, any_=BS_MISS, after="v4", before="v4x", mn=1,
           quote="DA7: and the Backstab 46320 at One (`dam:90-91` CastCustomSpell, base points = One's health): its launch, `hit` or a "
                 "melee roll's miss word; the kill below is judged when it lands (a missed one: n/a, the step cannot judge)"),
         # Round 2 (i1-20261107-055746 sv-damian, wire 06:05:59.388 / .428): the Backstab took 165832 of One's 174077 (95.3 %), he lived on
         # 8245: 46320 is a physical spell and armor mitigated the base points, on C++ and on rows alike (8085431 casts the same spell for
         # 100 % of the health). SV2 item 15 makes the killing Backstab unmitigated in the module and in the rows. The kill is read on the
         # wire: One's health line at 0 within 2 s of the Backstab's hit (round 2: the hit's `hp- player` 40 ms after it; Damian's swings
         # take some 600 of One's 175000, so nothing else can empty it in 2 s), and the client's own death read after.
         E("hp- player 0/", after="v4", anchor=BS_HIT, plus=0, within=2, mn=1,
           quote="DA7: and the Backstab kills One: the wire's `hp- player 0/` within 2 s of `spell 46320 by 80854 hit on player` (base points "
                 "= One's whole health, unmitigated since SV2 item 15; before it armor cut the hit and round 2's One lived on 8245 of 174077)"),
         E("dead=1", "lua", after="v4", before="rde", mn=1, when=[BS_HIT], when_log="wire",
           quote="DA7: and One is dead after it (the client's `UnitIsDead`)")] + backstab_mods("v4", "v4x", "DA7", False, when=BS_HIT)
    st_ag = Step("Again", "Damian is pulled again; One at 35 %, Damian pushed under 70 %: the Backstab kills One", a, c)

    st_ou = out_step(DAMIAN, 80854, "Damian is pulled a third time and killed (a gated GM hit): his death say",
                     pre=engage_here(DAMIAN, 80854, mk="p3", ma="a3"),
                     checks=[chat("Rip, RIP, I will rip you apart!", "d", "DA10: the death say once (`dam:35-38` / `rows:198`)", before="de")])
    hd = ("Measures W2, W3, X1, DA1-DA10. Not built: DA11 (an evade in the middle of a vanish: One dead inside 2.2 s and a fourth pull, SV2 item 3). "
          "The SHEET's Pull and Strikes steps are one. Damian makes one move per 2 s and his three polls (vanish, Dark Mending, Madness) "
          "take the pops before his strikes on both worlds (`dam:224`, `rows:319`; SHEET 9, F1): Sinister Strike at 16 s, Gouge at 24 s, a "
          "vanish up to ~10 s after its push (each vanish step waits for its yell). The behind-ness of DA5 is not read (only that he is back "
          "within 4 yd of One), and the invisible phase is the wire's `gone 80854` (a guess, SHEET 7, guarded by `when`). One has 500000 "
          "health, is healed above 40 %% before each vanish, and the Backstab is read as the ratio of One's health stored at the yell and after "
          "(0.4-0.6); DA7's kill is read on the wire (One's `hp- player 0/` within 2 s of the Backstab's hit) and by the client. Expected reds: "
          "none on either world (DA7 since SV2 item 15: the killing Backstab is unmitigated in the module and in the rows; before it armor "
          "cut it and round 2's One lived on 8245 of 174077)."
          .replace("%%", "%"))
    add("sv-damian", "Damian", "Stormwind Vaults: Damian the Ripper -- the strikes, three Vanishes with the Backstab, Dark Mending, Ripper's Madness (DA1-DA10)",
        finish(setup, [st_pu, st_v1, st_v2, st_v3, st_me, st_ma, st_ag, st_ou]), 540 + clear_est("damian"), "both", [hd], trash_why=trash_why("damian"))


# ---------------------------------------------------------------- Volkan Cruelblade
def card_volkan():
    ex, ey, ez = ENTRANCE
    a_two, c_two = with_two()
    mid = [say(".go xyz %g %g %g 35" % (ex, ey, ez), "FALLBACK, setup: back to the way in, where Two comes in (a bot cannot walk in behind One)"), w(4)] + \
        a_two + [say(".bot strategy +stay Two", "FALLBACK, setup: Two stays at the entrance, about 22 yd from Volkan, so no second player draws the fight"), w(2),
                 say(".bot strategy +passive Two", "FALLBACK, setup: Two casts nothing in the fight: his Battle Shout reached One 16 yd off at a+1.3 "
                     "and its threat took Volkan off One before One's first swing (w1-20261107-075402)"), w(1)]
    setup = boss_setup("Setup: a new instance (Two offline), the trash clear (SHEET 5.1), Two brought in at the entrance, a walk to Volkan, the world proof (W2 at Volkan)",
                       "volkan", VOLKAN, 80851, cls("boss_volkan_cruelbladeAI"), two_off=True, mid=mid, mid_chk=c_two)
    A_ = att(80851)
    # Round 1 (i2 sv-volkan): One's `.bot attack Two` at a+1 sent Two on a 27 s path round the room (55 yd off at a+14), so no player but
    # the victim stood within 40 yd and the blink never came. Two stays at the entrance (22 yd from Volkan, `+stay`) and is never told to
    # fight: the blink takes any living player within 40 yd but the victim (`vk:140-175`, GetRandomPlayerInRange(40, true, {victim})).
    a = engage_here(VOLKAN, 80851) + [
        hold_until("trtA", 6), pick_two()] + gps_unit("gt") + [lua("return trtsnap()", "VK2: Two's place, stored"),
        hold_until("trtA", 17), pick(VOLKAN, every=0.5, mx=10)] + gps_unit("gv") + [
        lua("return trtmoved('blink', 4)", "VK2: Volkan's place against Two's"), hold_until("trtA", 48), mark("pe")]
    c = [E(att(80851), after="p", before="pe", mn=1, premise=True, quote="Volkan fights One (the pull); otherwise cannot judge"),
         no_trash("volkan", "p", "pe"),
         F("target 80851 -> player-", anchor=A_, after="p", plus=0.5, within=13, premise=True,
           quote="Premise: Volkan keeps One until the blink (a turn to Two before a+13.5 leaves no player but the victim within 40 yd, "
                 "the blink aborts and comes 6 s late: w1-20261107-075402, Two's Battle Shout); otherwise VK2 cannot be judged"),
         chat("I will be a prisoner no longer!", "p", "VK1: the pull yell once (`vk:16-28` / `rows:200`)", before="pe"),
         T(A_, "start 7141 by 80851", 13.5, 3, "VK2: Blink, due at 10 s, the visual 7141 (`vk:140-175` / `rows:201`), comes at a+14 on both worlds: one "
                                                "pop per 2 s (`vk:125` / `rows:200`) and the Bloodlust and Bladestorm polls, due first, take the pops "
                                                "before it (%s): once in a+13.5..a+16.5" % SQ, mx=1),
         T(A_, "Behind you!", 13.5, 3.5, "VK2: and his yell with it", log="chat"),
         T(A_, "target 80851 -> player-", 13.5, 4, "VK2: his target changes to the blink's victim, Two (threat reset, +300): a target line in a+13.5..a+17.5 "
                                                    "(Two's guid is not known to the card)"),
         E("moved=no", "lua", after="gv", within=4, mn=1,
           quote="VK2: he stands within 4 yd of Two (2.5 yd behind him; the `.gps` of both, the behind-ness is not read; D6)"),
         T(A_, "start 23931 by 80851", 14.5, 32, "VK4: Thunder Clap 23931, due at 15-40 s (`vk:227-230` / `rows:205`), waits up to 4 s more behind the "
                                                  "polls (%s): once in a+14.5..a+46.5" % SQ, mx=1)]
    st_pu = Step("Pull", "Volkan is pulled as a player while Two waits at the entrance: the yell, Blink behind Two with his yell, Thunder Clap", a, c)

    a, c = [], []
    for n, pct, yell, row in ((1, 65, "Feel the heat of the Burning Blade!", "70 %"), (2, 35, "I will see you fall! Trk'hsk!", "40 %"),
                              (3, 8, "Lok'tar Ogar!", "10 %")):
        a += heal() + heal_two() + refocus(VOLKAN) + hp_push(VOLKAN, pct, "h%d" % n, "h%de" % n) + [
            until("return trtheard('%s')" % yell.replace("'", "\\'"), every=0.5, mx=40,
                  c="the hold waits for the Bloodlust yell: the 2 s spaced queue pops the poll up to ~7 s after the push (%s)" % SQ),
            w(1), mark("h%dx" % n)] + ([w(13)] if n < 3 else [])
        c += [E("hp- 80851 ", after="h%d" % n, before="h%de" % n, mn=1, premise=True, quote="the push landed (a hit on Volkan); otherwise cannot judge"),
              E("start 23951 by 80851", after="h%d" % n, before="h%dx" % n, mn=1, mx=1,
                quote="VK3: Bloodlust 23951 at %s (`vk:182-222` / `rows:202-204`, D10: a push to %d %%; 16 s apart at least): once between the push "
                      "and 1 s after its yell" % (row, pct)),
              chat(yell, "h%d" % n, "VK3: and its yell once", before="h%dx" % n)]
    st_bl = Step("Bloodlust", "Volkan at 70, 40 and 10 %: Bloodlust with its yell each time, 16 s apart", a, c)

    a = heal() + heal_two() + refocus(VOLKAN) + hp_push(VOLKAN, 4, "h4", "h4e") + [
        until("return trtheard('Feel the wrath of the Cruelblade!')", every=0.5, mx=40,
              c="the hold waits for the Bladestorm yell: the poll pops up to ~7 s after the push (%s)" % SQ),
        w(6), mark("h4x"), w(6), mark("h4r")]
    # Round 2 (i2-20261107-055746 sv-volkan): one `start 9632` at 06:07:03.298, its aura until the kill at 06:07:11.154 (7.9 s), the
    # periodic 9633 every 3 s: 9632 is a 9 s channel (attrEx 0x40, durationIndex 105 = 9000 ms in SpellDuration.dbc), so the recast comes
    # 9.0-9.4 s after the first start, past the old window's yell+6. The first start is read to yell+6, the recast to yell+12.
    c = [E("hp- 80851 ", after="h4", before="h4e", mn=1, premise=True, quote="the push landed (a hit on Volkan); otherwise cannot judge"),
         chat("Feel the wrath of the Cruelblade!", "h4", "VK5: Bladestorm at 5 %: his yell once (`vk:237-255` / `rows:206`, D10: a push to 4 %)", before="h4x"),
         E("start 9632 by 80851", after="h4", before="h4x", mn=1,
           quote="VK5: and Bladestorm 9632 with it (`vk:245`): a start between the push and 6 s after the yell"),
         F("hp- 80851 0/", after="h4", before="h4r", premise=True,
           quote="Volkan lives through the 9 s channel and its recast (nothing killed him before the read); otherwise the recast cannot be judged"),
         E("start 9632 by 80851", after="h4", before="h4r", mn=2,
           quote="VK5: and recast every 0.4 s once it ends (the gap goes to 0, `vk:246`; 9632 is a 9 s channel, durationIndex 105, and "
                 "IsNonMeleeSpellCasted waits it out): a second start between the push and 12 s after the yell")]
    st_bs = Step("Bladestorm", "At 5 % Volkan yells and casts Bladestorm over and over", a, c)

    st_ou = out_step(VOLKAN, 80851, "Volkan is killed (a gated GM hit): his death say",
                     checks=[chat("whimper", "d", "VK6: the death say \"Lok'tar... *whimper* ...O-Ogar...\" once (`vk:30-32` / `rows:208`)", before="de")])
    st_ou.actions += [say(".bot strategy -stay Two", "FALLBACK: Two follows again (+stay is saved with the bot)"), w(1)]
    hd = ("Measures W2, W3, X1, VK1-VK6. Not built: VK7 (alone he never blinks: a 30 s wait for an absence, SV2 item 7). Two is brought in "
          "at the entrance (about 22 yd from Volkan) and told to stay (`.bot strategy +stay Two`), never to attack (round 1: sent to attack he ran "
          "55 yd off and no blink came); he is offline from before the way in to the end of the clear (round 1: online, he fought the "
          "entrance's trash). The SHEET's "
          "Blink step is folded into Pull (a window cannot cross a step). The blink's victim is read as the distance between Volkan and "
          "Two (the behind-ness is not read) and as a target change; Two's guid is not read. Volkan makes one move per 2 s and the Bloodlust "
          "and Bladestorm polls take the pops before Blink on both worlds (`vk:125`, `rows:200`; SHEET 9, F1): Blink comes at 14 s; each "
          "Bloodlust / Bladestorm step waits for its yell. One and Two are healed to 500000 before each push. Expected reds: none on either world.")
    add("sv-volkan", "Volkan", "Stormwind Vaults: Volkan Cruelblade -- Blink behind Two, Thunder Clap, Bloodlust at 70/40/10 %, Bladestorm (VK1-VK6)",
        finish(setup, [st_pu, st_bl, st_bs, st_ou]), 500 + clear_est("volkan"), "both", [hd], trash_why=trash_why("volkan"), companion=["Two"])


# ---------------------------------------------------------------- Nazorna
def card_nazorna():
    sx, sy, sz = SPOT["tham"]
    acts, chk = head()
    a2, c2 = enter_map()
    a5, c5 = trash_clear("tham")
    acts += a2 + a5
    chk += c2 + c5
    acts += go_to("b", sx, sy, ".go creature %d" % GUID["tham"], BOSS_TOL, "Tham'Grarr's spawn (%d), Nazorna's summon spot" % GUID["tham"], z=sz)
    acts += kill_named(THAM, 80852, 1, die=True) + [SELF_PICK, w(0.5), mark("ns"),
        say(".npc summon 80830", "FALLBACK, setup: NZ1, Nazorna has no spawn on map 35 and exists only as a script and a template: she is summoned at Tham'Grarr's spot"),
        w(5)]
    chk += [F("seen 80830 hp", after="in", before="ns",
              quote="NZ1: she has no spawn on map 35: no `seen 80830` before the summon (base `creature`: none)"),
            E("seen 80830 hp", after="ns", before="su", mn=1, premise=True, quote="the summon worked (a `seen 80830` after it); otherwise cannot judge")]
    a3, c3 = proof(NAZORNA, 80830, cls("boss_nazornaAI"))
    acts += a3 + back_off(NAZORNA)
    chk += c3
    setup = setup_step("Setup: a new instance, the trash clear (SHEET 5.1), Tham'Grarr dead (his room is her summon spot), NZ1, Nazorna summoned, the world proof (W2 at Nazorna)",
                       acts, chk)

    NZ_HP = "hp- 80830 "
    a = engage_here(NAZORNA, 80830, first=NZ_HP) + [hold_until("trtA", 4), mark("pe")]
    c = [E(NZ_HP, after="p", before="pe", mn=1, premise=True, quote="Nazorna fights One (the pull); otherwise cannot judge"),
         no_trash("tham", "p", "pe"),
         chat("Bow before the might of the Legion!", "p", "NZ2: the pull yell once (`naz:17-29` / `rows:170`)", before="pe")]
    st_pu = Step("Pull", "Nazorna is summoned and pulled as a player: her yell", a, c)

    ladder = [(1, 80, "inf"), (2, 67, "inf+vol"), (3, 52, "inf"), (4, 47, "vol"), (5, 38, "inf"), (6, 33, "inf"), (7, 18, "inf+vol"), (8, 4, "inf")]
    a, c = [], []
    for n, pct, what in ladder:
        # Round 1 (i2 sv-nazorna): the pushes lagged (h1 to its hit 14 s) and the 70 % Inferno came 17.4 s after the h2 push, behind the
        # Volley, past the fixed 13.5 s window. A step now resets the monster-say record before its push and holds until every line it
        # expects is heard (up to 25 s), then 1.5 s; the window h<n>..h<n>x ends there, before the next push.
        lines = (["My will burns yours!"] if "inf" in what else []) + (["Perish!"] if "vol" in what else [])
        cond = " and ".join("trtheard('%s')" % t for t in lines)
        a += heal() + refocus(NAZORNA) + [lua("trtLog = '' return 'log reset'", "the monster-say record starts empty for this step")] + \
            hp_push(NAZORNA, pct, "h%d" % n, "h%de" % n) + [
            until("return %s" % cond, every=0.5, mx=50,
                  c="the hold waits for the step's line(s) (%s): the spaced queue pops the polls in turn (%s)" % (" / ".join(lines), SQ)),
            w(1.5), mark("h%dx" % n)]
        c.append(E(NZ_HP, after="h%d" % n, before="h%de" % n, mn=1, premise=True, quote="the push landed (a hit on Nazorna); otherwise cannot judge"))
        if "inf" in what:
            c += [E("start 19695 by 80830", after="h%d" % n, before="h%dx" % n, mn=1, mx=1,
                    quote="NZ3: Inferno 19695 at its threshold (85 / 70 / 55 / 40 / 35 / 20 / 5 %%, `naz:209-287` / `rows:175-181`, D10: a push to %d %%): once" % pct),
                  chat("My will burns yours!", "h%d" % n, "NZ3: and its line once", before="h%dx" % n)]
        if "vol" in what:
            c += [E("start 15245 by 80830", after="h%d" % n, before="h%dx" % n, mn=1, mx=1,
                    quote="NZ4: Shadow Bolt Volley 15245 at 70 / 50 / 20 %% (`naz:152-202` / `rows:172-174`, D10: a push to %d %%): once" % pct),
                  chat("Perish!", "h%d" % n, "NZ4: and its line once", before="h%dx" % n)]
    st_la = Step("Ladder", "Nazorna pushed down in eight steps: Inferno at seven thresholds, Shadow Bolt Volley at three, each with its line", a, c)

    a = heal() + refocus(NAZORNA) + [lua("trtLog = '' return 'log reset'", "the monster-say record starts empty for this step")] + \
        hp_push(NAZORNA, 1.5, "h9", "h9e") + [
        until("return trtheard('The flames will eat you all alive!')", every=0.5, mx=50,
              c="the hold waits for the Armageddon yell (%s)" % SQ), w(1.5), mark("h9x")]
    c = [E(NZ_HP, after="h9", before="h9e", mn=1, premise=True, quote="the push landed (a hit on Nazorna); otherwise cannot judge"),
         E("start 20478 by 80830", after="h9", before="h9x", mn=1, mx=1,
           quote="NZ5: Armageddon 20478 at 3 %%, once (`naz:294-308` / `rows:182`, D10: a push to 1.5 %%)".replace("%%", "%")),
         chat("The flames will eat you all alive!", "h9", "NZ5: and her yell once", before="h9x")]
    st_ar = Step("Armageddon", "At 3 % Nazorna casts Armageddon with her yell", a, c)

    st_ou = out_step(NAZORNA, 80830, "Nazorna is killed (a gated GM hit): her death say",
                     checks=[chat("Archimonde, forgive", "d", "NZ6: the death say \"Lord Archimonde, forgive m-me.\" once (`naz:31-33` / `rows:171`)", before="de")])
    hd = ("Measures W2, W3, X1, NZ1-NZ6; NZ8 (Inferno deals no damage, the FIXME) is recorded, not asserted. Not built: NZ9 (the Banish and Portal "
          "events are empty / not ported, SV2 item 8). Nazorna has no spawn: the Setup kills Tham'Grarr (his room is her summon spot) and "
          "`.npc summon 80830` puts her there (a FALLBACK, said). She makes one move per 2 s and her three polls (Volley, Inferno, Armageddon) "
          "take the pops in turn on both worlds (`naz:135` / the rows' spaced queue; SHEET 9, F1); each step holds until its line(s) are "
          "heard (up to 25 s; round 1 under lab load had the 70 %% Inferno 17.4 s after its push) and its window ends 1.5 s after. The pushes are 80, 67, 52, 47, 38, 33, 18 "
          "and 4 %% (h1-h8): Inferno "
          "at h1, h2, h3, h5, h6, h7, h8; Shadow Bolt Volley at h2, h4, h7; Armageddon at 1.5 %% (h9). Expected reds: none on either world."
          .replace("%%", "%"))
    add("sv-nazorna", "Nazorna", "Stormwind Vaults: Nazorna -- the summon, Inferno, Shadow Bolt Volley, Armageddon, the death say (NZ1-NZ6)",
        finish(setup, [st_pu, st_la, st_ar, st_ou]), 310 + clear_est("tham"), "both", [hd], trash_why=trash_why("tham", "; Tham'Grarr is killed by `.die` too"))



# ---------------------------------------------------------------- the events: the rat trap, the Vault Door, the guards
def event_setup(text, at, with_clear=None, extra=(), extra_chk=()):
    """Setup of an event card: head, the way in, a GM read hop to the boss `at` (guid, name, entry, classes) for W2 / W3, the trash clear
    `with_clear` (None: nothing is cleared, GM stays on), `extra`."""
    guid, name, entry, classes = at
    acts, chk = head()
    a2, c2 = enter_map()
    acts += a2
    chk += c2
    acts += [say(".go creature %d" % guid, FALL_HOP % ("a read hop to %s (W2 / W3: the event cannot show the world itself)" % name)), w(5)]
    a3, c3 = proof(name, entry, classes)
    acts += a3
    chk += c3
    if with_clear:
        a5, c5 = trash_clear(with_clear)
        acts += a5
        chk += c5
    acts += list(extra)
    chk += list(extra_chk)
    return setup_step(text, acts, chk)


DAMIAN_AT = (GUID["damian"], DAMIAN, 80854, cls("boss_damian_the_ripperAI"))
VOLKAN_AT = (GUID["volkan"], VOLKAN, 80851, cls("boss_volkan_cruelbladeAI"))
WRONG_MAP = "Object spawned on wrong map!"


def rt1(i):
    """RT1 over a step: the trap yells off map 35; each step has a chat line of its own (a GM read) inside the window."""
    a, b = ("s0", "su") if i == 0 else ("s%d" % i, "z%d" % i)
    return F(WRONG_MAP, "chat", after=a, before=b, quote="RT1: the trap never yells \"%s\" (`inst:147-151`): the card stays on map 35 and makes no in-map `.go xyz`" % WRONG_MAP)


# Round 2 (i1-20261107-055746 sv-rat-trap): the loop said no `.die` at all (lua "rats" 06:06:41, the portcullis reads at 06:06:48): its free
# tick picked by TargetNearestEnemy, and the rat is a Critter (creature_template 93106 type 8), which TAB never picks (1.12, benilla's
# CreatureType no-TAB bit); the one pick it made was Damian (trt.log 05:06:41 `target: guid ... 0xf130013bd627341d`). A free tick now picks
# by name; a dead rat leaves no corpse to pick (TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN, `inst:258`).
def rat_loop():
    """The rats die to a GM `.die`, one by one: the selected rat that lives gets it; a free tick picks the nearest rat by name (TAB never picks
    a Critter); four free ticks in a row end the loop (the trap's rats are 15 and attack One)."""
    return until("local rat = UnitExists('target') and UnitName('target') == '%s' and not UnitIsDead('target') "
                 "if rat then trtRF = 0 SendChatMessage('.die', 'SAY') return false end "
                 "trtRF = (trtRF or 0) + 1 TargetByName('%s', true) return trtRF >= 4" % (RAT, RAT), every=1, mx=60,
                 c="FALLBACK: the rats die to a GM `.die`, said only while the selected unit is a living Hungry Vault Rat; a free tick picks a "
                   "rat by name; four free ticks end it")


# Round 1 (i2 sv-rat-trap): the straight walk from the 8 yd off spot (6.85 120.25) to the trap was "blocked at X 6.1 Y 119.1" after
# 1.3 yd in both the GM and the Sprung step (the corridor's wall north of the portcullis 5000698 at x 4.11, y 116.11), so One never came
# within 5 yd: RT2 was green on nothing and RT3 / RT5-RT7 red. The walk now has two legs: south onto the corridor's axis east of the
# portcullis, then west along it onto the trap. Where the walk ended is read (`.gps`): farther than 5 yd from the trap (and not pulled to
# its centre) is "cannot judge", never a red.
TRAP_LEG = (6.85, 116.2)


def onto_trap(why):
    lx, ly = TRAP_LEG
    tx, ty = TRAP_XY
    return [walk_to(lx, ly, "the first leg: onto the corridor's axis east of the portcullis 5000698"), w(1),
            walk_to(tx, ty, why)]


def trap_dist(tag):
    """One's distance from the trap's centre, by `.gps` (trtGX / trtGY): `trapd=in` within 5 yd."""
    tx, ty = TRAP_XY
    return gps_self(tag) + [lua("local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) return 'trapd=' .. ((d < 5) and 'in' or 'out') .. "
                                "' d=' .. math.floor(d * 10) / 10 .. ' trapx=' .. (math.abs(trtGX - %g) < 0.3 and 'ok' or 'off')" % (tx, ty, tx),
                                "One's place against the trap's centre"), w(0.5)]


def trap_premise(tag, what):
    return E("trapd=in", "lua", after=tag, within=25, mn=1, premise=True,
             quote="%s: One stands within 5 yd of the trap after the walk (`.gps`); otherwise the walk did not bring him and cannot judge" % what)


def card_rat_trap():
    tx, ty = TRAP_XY
    pr = door_read(PORT1, "pr1") + door_read(PORT2, "pr2")
    pc = [door_check("pr1", 0, "RT5 (premise): the portcullis 5000697 is open before the trap is sprung (base state 0); otherwise cannot judge", premise=True),
          door_check("pr2", 0, "RT5 (premise): the portcullis 5000698 is open before the trap is sprung (base state 0); otherwise cannot judge", premise=True)]
    setup = event_setup("Setup: a new instance, a read hop to Damian (W2 at Damian), the trash clear (74, the last hop nearest the trap), the portcullises open",
                        DAMIAN_AT, with_clear="trap", extra=pr, extra_chk=pc)
    setup.checks.append(rt1(0))

    # GM: still GM on, One walks onto the trap and stands
    a = [mark("g")] + onto_trap("RT2: onto the rat trap (-1.70 116.34), GM on") + [w(8), mark("ge")] + trap_dist("gtd") + \
        door_read(PORT1, "gp1") + door_read(PORT2, "gp2") + [mark("z1")]
    c = [trap_premise("gtd", "RT2 (premise)"),
         F("seen 93106", after="g", before="ge", quote="RT2: a GM on the trap springs nothing (`FindNearestPlayer` skips a GM, `src/game/Maps/GridNotifiers.h:1355-1365` / condition 56, D11): "
                                                       "no rat in g..g+8"),
         F("GO State: 1", "chat", after="g", before="z1",
           quote="RT2: and neither portcullis shuts (the reads at the end of the step hold only open states)"),
         door_check("gp1", 0, "RT2: the portcullis 5000697 is open after 8 s on the trap", mn=1),
         rt1(1)]
    st_gm = Step("GM", "One, a GM, walks onto the rat trap and stands there: nothing happens", a, c)

    # Sprung: GM off, onto the trap
    ox, oy = OFF_XY
    a = go_to("o", ox, oy, ".go creature %d" % OFF_GUID, 4.0, "8 yd off the trap (the Shadow Creeper %d's spot)" % OFF_GUID) + list(GM_OFF) + [
        mark("t")] + onto_trap("RT3: onto the rat trap, as a player") + [w(1)] + trap_dist("gt3") + [w(1.5)] + \
        door_read(PORT1, "sp1") + door_read(PORT2, "sp2") + [w(3), mark("te"), mark("z2")]
    c = [trap_premise("gt3", "RT3 (premise)"),
         E("teleport: snapped to [-1.69", "trt", after="t", within=12, mn=1,
           quote="RT3: a player within 5 yd is pulled onto the trap's centre (`inst:155-160` / 9310610 `rows:406`): trt.log's `teleport: snapped to [-1.69`"),
         E("trapx=ok", "lua", after="gt3", within=25, mn=1, quote="RT3: and `.gps` says One's x is within 0.3 of -1.69"),
         door_check("sp1", 1, "RT5: the portcullis 5000697 shuts at t+2.. (`inst:161-168` / `rows:407`)"),
         door_check("sp2", 1, "RT5: and the portcullis 5000698 (`rows:408`)"),
         E("seen 93106", after="t", before="te", mn=15, mx=15, per_unit=True,
           quote="RT6: after 1 s 15 Hungry Vault Rats 93106 (`inst:174-187` / `rows:412-428`): exactly fifteen distinct units seen in t..t+10"),
         E(att(93106), after="t", before="te", mn=1, quote="RT6: and they attack One"),
         rt1(2)]
    st_sp = Step("Sprung", "One, a player now, walks onto the trap: he is pulled to its centre, both portcullises shut, fifteen rats appear and attack him", a, c)

    # Release: the rats die
    a = [mark("k0")] + heal() + [lua("ClearTarget() trtRF = 0 return 'rats'", "the loop starts from a cleared selection (One himself is never a rat)"), rat_loop(), mark("k"), w(3)] + \
        door_read(PORT1, "rr1") + door_read(PORT2, "rr2") + [mark("z3")]
    c = [E("hp- 93106 0/", after="k0", before="k", mn=15, per_unit=True, premise=True,
           quote="RT7 (premise): fifteen distinct rats died to the `.die` loop (FALLBACK); otherwise the release cannot be judged"),
         door_check("rr1", 0, "RT7: once no rat is within 5 yd the portcullises open (`inst:188-202` / 9310630 `rows:429-430`): 5000697 `GO State: 0`"),
         door_check("rr2", 0, "RT7: and 5000698"),
         rt1(3)]
    st_re = Step("Release", "The rats die; the portcullises open", a, c)

    # Again: off and back
    a = go_to("o2", ox, oy, ".go creature %d" % OFF_GUID, 4.0, "8 yd off the trap again") + [
        mark("t2")] + onto_trap("RT8: onto the rat trap a second time") + [w(6)] + trap_dist("gt8") + \
        door_read(PORT1, "ag1") + door_read(PORT2, "ag2") + [mark("t2e"), mark("z4")]
    c = [F("teleport: snapped to [-1.69", "trt", after="t2", before="t2e",
           quote="RT8: the trap re-arms only after 60 min (`inst:197` / `rows:431-432`): no pull to its centre the second time"),
         F("GO State: 1", "chat", after="t2", before="t2e", quote="RT8: and no portcullis shuts (the reads at t2+6 hold only open states)"),
         door_check("ag1", 0, "RT8 (premise): the read of 5000697 answers open; otherwise cannot judge", premise=True),
         trap_premise("gt8", "RT8 (premise)"),
         F("seen 93106", after="t2", before="t2e", quote="RT8: and no new rat is seen in t2..t2+8"),
         rt1(4)]
    st_ag = Step("Again", "One walks off the trap and back onto it: nothing happens the second time", a, c)

    hd = ("Measures W2, W3, X1, RT1-RT3, RT5-RT8. Not built: RT4 (the music: no reader logs it), RT9 (one release per hour per instance; RT7 takes it). "
          "RT1 is a forbid over every step (each holds a GM read, a chat line of its own). The trash clear's last hop (the Shadow Creeper 2568931) "
          "is the 8 yd off spot of the card (9.4 yd from the trap): the SHEET's `walk 8 yd off` is a walk to it, with the marked hop `.go creature "
          "2568931` as the fallback; no `.go xyz` inside the map (b88's falls). The walk onto the trap has two legs, via 6.85 116.2 on the "
          "corridor's axis (round 1: the straight walk was blocked after 1.3 yd), and where it ended is read: farther than 5 yd is cannot "
          "judge. The portcullis reads are `.gobject info` from where One stands "
          "(a guess, SHEET 7); each read carries its reply premise, so a read with no reply is n/a, never a red or a green. The SHEET's Rats "
          "step is folded into Sprung (a window cannot cross a step). Expected reds: none on either world.")
    add("sv-rat-trap", "_events", "Stormwind Vaults: the rat trap -- a GM springs nothing, a player is pulled to the centre, the portcullises, fifteen rats, the release (RT1-RT3, RT5-RT8)",
        finish(setup, [st_gm, st_sp, st_re, st_ag]), 520 + clear_est("trap"), "both", [hd], trash_why=trash_why("trap"))


def card_vault_door():
    pre = door_read(DOOR, "v0")
    pre_chk = [door_reply("v0"),
               door_check("v0", 1, "VD1: a fresh instance has the Vault Door shut (base `gameobject` 5001499 state 1; `inst:60-68`): `GO State: 1` at the Setup's end")]
    setup = event_setup("Setup: a new instance, a read hop to Damian (W2 at Damian), the Vault Door read (GM on throughout, nothing is cleared)",
                        DAMIAN_AT, extra=pre, extra_chk=pre_chk)

    a = die_at(GUID["volkan"], VOLKAN, 80851, "the hop to Volkan") + [mark("d1"), w(2)] + door_read(DOOR, "k1")
    c = [E("hp- 80851 0/", after="s1", before="k1", mn=1, premise=True, quote="Volkan died (the gated `.die`, FALLBACK); otherwise cannot judge"),
         door_check("k1", 1, "VD2: Volkan's death does not count for the door (`inst:106-127` has no case 80851 / 8085109 has no door line): `GO State: 1` at d1+3")]
    st_vo = Step("Volkan", "Volkan dies: the Vault Door stays shut", a, c)

    a = [mark("d2n"), SELF_PICK, w(0.5), say(".npc summon 80830", "FALLBACK, setup: NZ7, Nazorna has no spawn: she is summoned at Volkan's spot"), w(5)] + \
        kill_named(NAZORNA, 80830, 1, die=True) + [mark("d2"), w(2)] + door_read(DOOR, "k2")
    c = [E("hp- 80830 0/", after="s2", before="k2", mn=1, premise=True, quote="Nazorna died (the gated `.die`, FALLBACK); otherwise cannot judge"),
         door_check("k2", 1, "NZ7: her death does not open the Vault Door (`inst:106-127` has no case 80830 / 8083002 has no door line): `GO State: 1` at d2+3")]
    st_na = Step("Nazorna", "Nazorna is summoned and dies: the Vault Door stays shut", a, c)

    a = die_at(GUID["damian"], DAMIAN, 80854, "the hop to Damian") + [mark("d3"), w(2)] + door_read(DOOR, "k3")
    c = [E("hp- 80854 0/", after="s3", before="k3", mn=1, premise=True, quote="Damian died (the gated `.die`, FALLBACK); otherwise cannot judge"),
         door_check("k3", 1, "VD3: the door opens when Black Bride, Tham'Grarr, Aszosh and Damian are all dead, not at the first of them (`inst:169-198` "
                             "per-entry flags since 3f3f4185d, SV2 item 1): after Damian's death alone `GO State: 1` at d3+3 -- red on a rows world "
                             "until sv-rows (`rows:238` still opens it at the first death)")]
    st_fi = Step("First", "Damian, the first of the four, dies: the Vault Door should stay shut", a, c)

    a = die_at(GUID["bride"], BRIDE, 80850, "the hop to Black Bride") + die_at(GUID["aszosh"], AZOSH, 80853, "the hop to Aszosh") + \
        [mark("d5"), w(2)] + door_read(DOOR, "k5") + \
        die_at(GUID["tham"], THAM, 80852, "the hop to Tham'Grarr") + [mark("d6"), w(2)] + door_read(DOOR, "k6")
    c = [E("hp- 80850 0/", after="s4", before="k5", mn=1, premise=True, quote="Black Bride died (the gated `.die`, FALLBACK); otherwise cannot judge"),
         E("hp- 80853 0/", after="s4", before="k5", mn=1, premise=True, quote="Aszosh died (the gated `.die`, FALLBACK); otherwise cannot judge"),
         door_check("k5", 1, "VD3: three of the four dead (Damian, Black Bride, Aszosh), the door is still shut (`inst:169-198`, 3f3f4185d): `GO State: 1` "
                             "at d5+3 -- red on a rows world until sv-rows"),
         E("hp- 80852 0/", after="k5", before="k6", mn=1, premise=True, quote="Tham'Grarr died (the gated `.die`, FALLBACK); otherwise cannot judge"),
         door_check("k6", 0, "VD4: all four dead, the door is open (`inst:106-127` / the death rows): `GO State: 0` at d6+3")]
    st_al = Step("All", "Black Bride and Aszosh die: three of four, the Vault Door still shut; Tham'Grarr dies: all four dead and the Vault Door open", a, c)

    hd = ("Measures W2, W3, X1, VD1-VD4 and NZ7. Not built: VD5 (the dead zone pull was deleted, 91fab7c39, SV2 item 2: nothing left to read), "
          "VD6 (the door and the flags after an instance reload: Save / Load since c14b4e89e, SV2 item 10; no reload under the lab lease). GM on "
          "throughout: nothing fights, every kill is a gated GM `.die` after a `.go creature` hop. Each door read is `.gobject info 5001499` from "
          "where One stands (a guess, SHEET 7) and carries its reply premise, so a read with no reply is n/a. VD3 is read twice: shut after the "
          "first of the four (Damian) and after the third (Aszosh). Expected reds: VD3 (both reads) on a rows world until sv-rows (`rows:238` "
          "opens the door at the first death); none on C++ (3f3f4185d).")
    add("sv-vault-door", "_events", "Stormwind Vaults: the Vault Door -- shut at the start, Volkan and Nazorna do not open it, it opens only when all four are dead (VD1-VD4, NZ7)",
        finish(setup, [st_vo, st_na, st_fi, st_al]), 110, "both", [hd], trash="keep",
        trash_why="GM on throughout: nothing is pulled, nothing fights, and the card never reaches a spawn but the bosses' (SHEET 5.1: 0 trash hops); "
                  "a clear would add 100+ hops for a door read")


GUARD_NAME = TRASH_NAME[60597]
GD_MAX = 14


def card_guards():
    setup = event_setup("Setup: a new instance, a read hop to Volkan (W2 at Volkan), nothing cleared (the card pulls the guards one by one)", VOLKAN_AT)
    a = [lua("trtKN = { '%s' } trtKA = 0 return 'guards'" % GUARD_NAME)]
    n = 0
    for g in GUARDS_NEAR_VOLKAN:
        n += 1
        a += [say(".gm on"), w(0.5), say(".go creature %d" % g, "FALLBACK, setup: a hop to the guard's live spot (GM on, so nothing else wakes)"), w(3),
              until(TRASH_OK + "if ok then return true end trtKA = trtKA + 1 if trtKA <= table.getn(trtKN) then TargetByName(trtKN[trtKA], true) "
                    "else TargetNearestEnemy() end return false", every=0.5, mx=6),
              w(0.5)] + list(GM_OFF) + [
              mark("g%d" % n),
              until(TRASH_OK + "return not ok", every=1, mx=1, sayc=".damage 1",
                    c="FALLBACK: the guard's pull is a GM hit of 1 point, said only while the selected unit is a living guard within 11.1 yd (a guard already dead or in combat is passed)"),
              w(3),
              until(TRASH_OK + "return not ok", every=1, mx=3, sayc=".die",
                    c="FALLBACK: the guard dies to `.die` (the next hop wants GM on and nobody fighting)"),
              w(0.5)]
        a += [lua("trtKA = 0 return 'next'")]
    a += [say(".gm on"), w(1), mark("gn")]
    # Round 1 (i1 sv-guards): the premise counted `per_unit`, which groups an `A -> B` line by the guid it ends with -- One's -- so 21
    # attack starts from 13 guards read as one; `per_caster` groups by the attacker.
    c = [E(att(60597), after="s1", before="gn", mn=10, per_caster=True, premise=True,
           quote="GD2 (premise): at least ten guards were pulled (an `attack start by 60597` from ten distinct units); otherwise the chance of a line cannot be judged"),
         E("Do you hear them", "chat", any_=["What even are you", "There is no leaving"], after="s1", before="gn", mn=1, mx=GD_MAX,
           quote="GD2: the line at a guard's pull is one of the three (`inst:33-37`, `inst:76-83` / `rows:118-120`, `rows:371`): at least one over the pulls, and no more "
                 "lines than pulls (at most %d: a pull wakes its neighbours too, round 1 had 21 attack starts from 13 guards)" % GD_MAX)]
    st_pu = Step("Pulls", "The guards of the Vault are pulled one by one as a player: some of them say a line as they are pulled", a, c)

    hd = ("Measures W2, W3, X1, GD2; GD1 (the chance of a line, 30 in 101, D7) is recorded, not asserted: the lines over the pulls are in the chat log. "
          "The card pulls %d of the Maddened Vault Guards 60597 near Volkan (spawns %s). Each pull: GM on, a hop to the guard, GM off, a GM `.damage 1` "
          "while the selected unit is the living guard within 11.1 yd, 3 s, `.die`, GM on; a guard already dead or in combat is passed. "
          "FALSE RED: with a chance of 30 %% per pull the probability of no line in ten pulls is 0.7^10 = 2.8 %%, in fourteen 0.7^14 = 0.7 %%: a red "
          "GD2 with no line is rerun before it is read as a defect. Nothing is cleared (the card has 0 trash hops in the SHEET): the other guards stay. "
          "Expected reds: none on either world, but for that chance." % (len(GUARDS_NEAR_VOLKAN), ", ".join(str(g) for g in GUARDS_NEAR_VOLKAN)))
    add("sv-guards", "_events", "Stormwind Vaults: the Maddened Vault Guards -- the line at a pull, one of three (GD1 recorded, GD2)",
        finish(setup, [st_pu]), 300, "both", [hd], trash="keep",
        trash_why="the card pulls the Vault Guards itself, one by one, and kills each by `.die` after the pull; the rest of the trash is not near the "
                  "hops (SHEET 5.1: 0 trash hops), and the guards near Volkan are the card's subject: a clear would kill them before the pull")


RETIRED = [("Arctiras", "a16"), ("Arctiras", "a16i3"), ("_dungeon", "b88"), ("_events", "ar17")]  # a16 / ar17 are rewritten as sv-arctiras / sv-rat-trap; a16i3 and b88 retire

for _f in (card_arctiras, card_black_bride, card_aszosh, card_thamgrarr, card_damian, card_volkan, card_nazorna, card_rat_trap, card_vault_door, card_guards):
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
    """INDEX.md is generated by `trt cases list --index`; the Stormwind Vaults rows are kept in step here: the four retired ids go, the new ones come in id order."""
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
