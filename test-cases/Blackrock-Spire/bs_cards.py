#!/usr/bin/env python
"""Blackrock Spire test cards (BS1 box 2): the generator of test-cases/Blackrock-Spire/*/<card>/card.toml.

Spec: test-cases/Blackrock-Spire/SHEET.md (the row ids of section 1 are cited in the quotes; section 5.1 is the card spec; section 7 are
the guesses a first run settles). One card per planned unit, the same file on a C++ world (mod-blackrock-spire loaded: i1, i2, w2) and on a
rows world (the module not loaded, `sql/d6/blackrock_spire_as_rows.sql` applied: i3, w1). `python test-cases/Blackrock-Spire/bs_cards.py`
writes and retires the 25 old card folders; `--check` writes nothing and exits 1 when a file differs; `--map` also keeps MAP.tsv and INDEX.md
(outside this folder) in step.
"""
import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Blackrock-Spire"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Blackrock-Spire"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Blackrock-Spire/bs_cards.py"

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


def wait_for(log, text, within, after=None, c=None, mark=None):
    """`mark` (Q16): the named mark takes the stamp of the line the wait matched, not the frame that saw it (never before the wait began)."""
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    if mark:
        d["mark"] = mark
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
    L.append("# GENERATED by test-cases/Blackrock-Spire/bs_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Blackrock-Spire/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", "The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run "
                                 "is a rows defect (SHEET.md 8.2), a red C++ run is a module defect (the BS2 list). A premise that fails is "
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
    L.append('family = "bs"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Blackrock-Spire"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-blackrock-spire/",')
    L.append("]")
    L.append('dungeon = "Blackrock-Spire"')
    L.append("depends = [")
    for d in ["core:modules/mod-blackrock-spire/", "rows:Blackrock-Spire", "trt:crates/trt/"]:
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
    needs = {"map": 229, "instanced": True, "module": "mod-blackrock-spire", "exclusive_world": c.cid == "bs-urok",
             "knobs": ["rows_edit"] if c.cid == "bs-urok" else [], "reload": False, "needs_two_bot": "Two" in c.companion}
    L.append("[needs]")
    for k, v in needs.items():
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


CRLF = chr(13) + chr(10)  # the generators, the SHEETs and the cards are CRLF in this tree


def put(path, text):
    """A card keeps the line ends it is stored with (`git ls-files --eol`); a new card is LF."""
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
# r201 (bs-halycon, bs-wyrmthalak, bs-zigris on C++, i2-20261107-110625): `melee = false` stops only an auto-attack the client already sees,
# and the client sees it on the server's attack start, about 0.1 s after AttackTarget(). A hold that ended in that gap found nothing to
# stop and One swung on ("swing refused: range / facing" after a knock). The settle waits for the client's swing (trtSwing,
# PLAYER_ENTER_COMBAT) or 2 s past the last AttackTarget() (trtSWT, set by trtswing) before the hold ends (SO round 3's fix).
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")
CS_ARM = lua("trtCS = nil return 'cs armed'", "the combat start is armed: PLAYER_REGEN_DISABLED from now on sets trtCS")
CS_STAMP = lua("trtA = trtCS or GetTime() return 'stamp trtA lag=' .. math.floor((GetTime() - trtA) * 10) / 10",
               "the card's clock trtA: One's combat start (trtCS) where it came, else now; the lag is logged (r201 bs-halycon: the walk-in "
               "aggro at `.gm off` came 3 s before the old stamp)")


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
    window's end mark puts one there (its reply lands in chat), so the silence is read. One selects himself first: `.gps` reads the
    selection, and a unit gone in the same tick (a C++ evade removes its unit at once) leaves none, so the server only answers that a
    target is needed. A plain wait, not a wait_for: a missing reply leaves the forbids cannot judge instead of stopping the run."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", GPS), w(2)]


def back_off(name, steps=4, c="a player's step back from the unit (a hop puts One on its spot; a pull from inside the model leaves the core's back-out angle undefined)"):
    return [pick(name, every=0.5, mx=16), A({"step_back": steps}, c), w(1)]


def hop(guid, why, mk=None):
    acts = [say(".go creature %d" % guid, FALL_HOP % why)]
    if mk:
        acts.append(mark(mk))
    return acts + [w(5)]


def kill_named(name, entry=None, hold=1, also=None, plain=False, die=False, both=False, once=False):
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
    misses a selected living unit, so one is enough; the next ogre is the next k-step's."""
    n = esc(name)
    live = "UnitName('target') == '%s' and not UnitIsDead('target')" % n
    if also:
        live = "(UnitName('target') == '%s' or UnitName('target') == '%s') and not UnitIsDead('target')" % (n, esc(also))
        name = "%s or %s" % (name, also)
    return [until("if %s then trtKC = nil return true end trtKC = (trtKC or 0) + 1 "
                  "if trtKC > 9 then trtKC = nil return true end "
                  "if trtKC == 1 then TargetByName('%s', true)%s else TargetNearestEnemy() end return false"
                  % (live, n, (" elseif trtKC == 2 then TargetByName('%s', true)" % esc(also)) if (both and also) else ""),
                  every=1, mx=11),
            w(0.5),
            until("return not (%s)" % live, every=1, mx=1 if once else 15,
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
# A still spawn's hop is now read back: One's `.gps` against the spawn's place (`sql/base` creature, map 229); more than 3 yd off, the hop is
# said again and waited for. A walker is not read (it walks off its spawn); it is hopped twice instead (WALKERS).
def _spawns():
    """The map-229 creature spawns of `sql/base`: {guid: (x, y, z, wander, movement_type, entry)}."""
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature.sql")
    num = r"(-?[\d.]+(?:e-?\d+)?)"
    rx = re.compile(r"\((\d+),(\d+),\d+,\d+,\d+,229,%s,%s,%s,%s,\d+,\d+,%s,%s,%s,(\d+)," % ((num,) * 7))
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature`" not in line:
                continue
            for m in rx.finditer(line):
                out[int(m.group(1))] = (float(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(7)), int(m.group(10)), int(m.group(2)))
    return out


SPAWN = _spawns()
ARRIVE_TOL = 3.0  # yd: `.go creature` puts One on a still spawn's own spot


def arrival(guid):
    """After a still spawn's hop: One's `.gps` (the reply waited for by a Lua flag, never a stop) against the spawn's place; more than
    ARRIVE_TOL yd off (or no reply), the hop is said again and 2.5 s waited for it."""
    x, y, _z, wander, mtype, _e = SPAWN[guid]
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


# BN1 (SHEET 1.2, `inst:372-385`): Bannok Grimaxe 9596 replaces one of three Firebrand Grunt 9259 spawns, 5 % per candidate. r201
# (bs-voone): 43764 was Bannok, the name-gated pick never matched him and `.die` was never said (the Grunt read-back 1x of 2).
BANNOK, BANNOK_GUIDS = "Bannok Grimaxe", (44020, 43764, 44327)


# r223 (bs-urok i3-20261107-225551): the 6th Spirestone Warlord 43509 shares pool 22907 (max 1) with the rare Spirestone Lord Magus 43521
# (9217, 15 %). That instance rolled the Magus (`seen 9217 ... [..aa01]` 23:05:48.016, 43509 never in the wire): the hop landed on 43509's
# spot, the name pick found no Warlord within 11.1 yd, no `.die` was said, and the Warlord read-back came 5x of 6. As for Bannok (BN1), the
# clear is pool-aware: a cleared spawn's pool (`sql/base` pool_creature + pool_template, max_limit 1) gives its kill the other members'
# names (each stands within the 11.1 yd gate of the spawn's spot, asserted below) and its read-back their `hp- <entry> 0/`; a pool that can
# roll nothing (a lone member below 100 %: 40461 in pool 5004, 95 %) takes the spawn out of the read-back's minimum. The bosses' NEVER still
# keeps 9217 / 10376 out of every clear by entry: a pooled alternative comes in only through its slot.
# r223 review C1: the pools are read as the core loads them (core 156b0b97). Creatures load first (`PoolManager.cpp:750`) and bind a pool
# to their map; a member on another map is dropped at load (`PoolManager.cpp:627-641`): the game objects at `:816`, a child pool under its
# mother at `:887` (the lowest child id binds the mother first). Pool 5004 lists three map-0 game objects (131, 59206, 407822) beside
# 40461, and its mother 5665 (max 5) nine map-0 thorium pools: all are dropped, so 40461 rolls alone at 95 %. A same-map game object in a
# cleared spawn's pool would take the max-1 slot first (`SpawnPool` spawns game objects before creatures, `:968-973`; the spawned count is
# shared, `:82-93`): asserted absent.
def _pools():
    """Returns (POOLED, POOL_EMPTY, POOL_ID): POOLED = {guid: [(other guid, entry)]} for the map-229 spawns in a pool of max_limit 1 with other
    members; POOL_EMPTY = {guid: why} for those whose slot can stay empty (a lone member below 100 % with no equal-chance member, or a child
    of a mother pool that rolls fewer map-229 children than it has); POOL_ID = {guid: pool} for both. Members and child pools on another
    map are dropped as the core drops them at load."""
    base = os.path.join(os.path.dirname(ROOT), "sql", "base")
    q = r"'(?:[^'\\]|\\.|'')*'"
    members, gmembers, limit, mother, by_entry = {}, {}, {}, {}, set()
    for name, rx, fn in (
            ("pool_creature", r"\((\d+),(\d+),([\d.e-]+)," + q + r",\d+\)", lambda m: members.setdefault(int(m.group(2)), []).append((int(m.group(1)), float(m.group(3))))),
            ("pool_gameobject", r"\((\d+),(\d+),([\d.e-]+)," + q + r",\d+\)", lambda m: gmembers.setdefault(int(m.group(2)), []).append((int(m.group(1)), float(m.group(3))))),
            ("pool_template", r"\((\d+),(\d+)," + q + r",\d+,-?\d+\)", lambda m: limit.__setitem__(int(m.group(1)), int(m.group(2)))),
            ("pool_pool", r"\((\d+),(\d+),[\d.e-]+," + q + r",\d+\)", lambda m: mother.__setitem__(int(m.group(1)), int(m.group(2)))),
            ("pool_creature_template", r"\((\d+),(\d+),[\d.e-]+," + q + r",\d+\)", lambda m: by_entry.add(int(m.group(1))))):
        with open(os.path.join(base, "tw_world_%s.sql" % name), encoding="utf-8", errors="replace") as f:
            for line in f:
                if "INSERT INTO `%s`" % name in line:
                    for m in re.finditer(rx, line):
                        fn(m)
    want = {g for ms in gmembers.values() for g, _c in ms}
    gmap = {}
    with open(os.path.join(base, "tw_world_gameobject.sql"), encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `gameobject`" in line:
                for m in re.finditer(r"\((\d+),\d+,(\d+),-?[\d.]", line):
                    if int(m.group(1)) in want:
                        gmap[int(m.group(1))] = int(m.group(2))

    def on229(pool):
        """The map the core binds the pool to: True for 229, False for another map, None for no members (creatures load first)."""
        if pool in members:
            return any(g in SPAWN for g, _c in members[pool])
        if pool in gmembers:
            return gmap.get(gmembers[pool][0][0]) == 229
        return None

    pooled, empty, pid = {}, {}, {}
    for pool, ms in members.items():
        mine = [(g, c) for g, c in ms if g in SPAWN]
        if not mine:
            continue
        lim = limit.get(pool, 0)
        if lim != 1:
            # max 0 (no limit) or a limit no lower than the members: every member spawns unless the pool is a child (below)
            assert lim == 0 or len(ms) <= lim, "pool %d (max %d, %d members): the clear reads max-1 pools only" % (pool, lim, len(ms))
        gos = gmembers.get(pool, [])
        assert not [g for g, _c in gos if gmap.get(g) == 229], \
            "pool %d: a map-229 game object shares the cleared spawn's pool (it spawns first and takes the slot): not read" % pool
        why, dropped = [], []
        if gos:
            dropped.append("its %d game objects on another map" % len(gos))
        if lim == 1 and all(c > 0 for _g, c in ms) and sum(c for _g, c in ms) < 100:
            why.append("alone in pool %d at %g %%, so no unit there %g %% of the time" % (pool, sum(c for _g, c in ms), 100 - sum(c for _g, c in ms)))
        if pool in mother:
            mo = mother[pool]
            assert mo not in mother, "pool %d: a mother pool two deep is not read" % pool
            kids = sorted(k for k, v in mother.items() if v == mo)
            first = next((k for k in kids if on229(k) is not None), None)
            assert first is None or on229(first), \
                "pool %d: its mother %d binds to another map first (child %d), so the core drops it at load and it never spawns" % (pool, mo, first)
            live = [k for k in kids if on229(k) is not False]
            if len(live) < len(kids):
                dropped.append("%d sibling pools on another map under the mother pool %d" % (len(kids) - len(live), mo))
            if limit.get(mo, 0) and limit[mo] < len(live):
                why.append("pool %d is one of %d children of the mother pool %d (max %d), so it may not spawn at all" % (pool, len(live), mo, limit[mo]))
        if why and dropped:
            why[-1] += " (%s are dropped at load, `PoolManager.cpp:627-641`)" % " and ".join(dropped)
        for g, _c in mine:
            others = [(g2, SPAWN[g2][5]) for g2, _c2 in ms if g2 != g] if lim == 1 else []
            if others:
                assert pool not in mother, "pool %d: a child pool with two members is not read" % pool
                pooled[g] = others
                pid[g] = pool
            if why:
                empty[g] = "; ".join(why)
                pid[g] = pool
    assert not ({v[5] for v in SPAWN.values()} & by_entry), "a map-229 entry is pooled by entry (pool_creature_template): not read"
    return pooled, empty, pid


POOLED, POOL_EMPTY, POOL_ID = _pools()
GATE_YD = 11.1  # CheckInteractDistance 2: the trash pick's gate around One on the spawn's spot


def trash_kill(guid, entries):
    """One spawn: a GM hop to its live spot (a still spawn's arrival read back by `.gps`, the hop said again when it did not land), a pick
    by its name gated on a living unit within 11.1 yd (TargetByName takes the nearest of the name, a corpse too, so a dead or far pick goes
    on by name and then by the player's tab), then `.die` said only while that living unit is selected (the until checks before it says;
    the selection is a tick old). A spawn already dead or not there is passed. A pooled spawn's pick takes its pool's other members' names
    too (POOLED, r223): the one the pool rolled stands within the gate."""
    names = sorted({TRASH_NAME[e] for e in entries} | ({BANNOK} if guid in BANNOK_GUIDS else set())
                   | {TRASH_NAME[e2] for _g2, e2 in POOLED.get(guid, ())})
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
    bannok = any(g in BANNOK_GUIDS for g, _e in CLEAR[key])
    for es, n in trash_groups(key):
        nm = ", ".join("%s %d" % (TRASH_NAME[e], e) for e in es)
        alt = ["hp- 9596 0/"] if bannok and 9259 in es else []
        if alt:
            nm += " (or Bannok Grimaxe 9596 in a Grunt's place, BN1)"
        slots = [g for g, e in CLEAR[key] if e in es]
        for g in slots:
            for g2, e2 in POOLED.get(g, ()):
                alt.append("hp- %d 0/" % e2)
                nm += " (or %s %d in %d's place: %d shares pool %d, max 1, with %d)" % (TRASH_NAME[e2], e2, g, g, pool_of(g), g2)
        empty = [g for g in slots if g in POOL_EMPTY]
        for g in empty:
            nm += " (%d not counted: %s)" % (g, POOL_EMPTY[g])
        n -= len(empty)
        if n < 1:
            continue
        chk.append(E("hp- %d 0/" % es[0], any_=sorted(set(alt)) or None, after="s0", before="tce", mn=n, per_unit=True, premise=True,
                     quote="the trash clear (SHEET 5.1): %d distinct %s (%s) died in the Setup, the listed spawns within reach of %s; "
                           "otherwise the fight is not the boss's alone and cannot be judged" % (n, "units" if n > 1 else "unit", nm, CLEAR_WHERE[key])))
    return acts, chk


def pool_of(guid):
    return POOL_ID[guid]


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
    instead), the mark `a`, the card's clock trtA (One's combat start, CS_ARM / CS_STAMP). The melee hold ends once the client sees the
    swing (SWING_SETTLE): no swing of One's lands in a window being read."""
    return [mark(mk), CS_ARM] + list(GM_OFF) + [pick_alive(name), w(0.5), FACE, MELEE_ON] + reach() + [
        FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)")] + pull_loops() + \
        [wait_for("wire", first or att(waited), 10, after=mk), mark(ma), CS_STAMP, SWING_SETTLE, MELEE_OFF]


# r252 review C2 (REVIEW-bs-halycon.md section 3): the back-in's `.go creature` hop is a said move, and no reply named One's place after it, so
# forbid_err kept every console error from the hop to the card's end. The `.gps` barrier (bm-r243 kills()'s shape: mark, `.gps` of the
# selection, the `X: ` reply) names the place on One's map again; said whether or not the hop was.
def hop_named():
    return barrier("bih", "FALLBACK, a GM read: the `.gps` reply names One's place on map 229 after the back-in's hop (forbid_err)")


def back_in(guid, t0, tmax):
    """After a knock (SO's back-in, r201 bs-halycon / bs-wyrmthalak): from trtA+t0 the card waits until the unit is out of 11.1 yd (the
    knock) or trtA+tmax, then the hold walks One back into reach and the hold ends (`.go creature` only if the walk did not reach). A
    chase that cannot reach One for 3 s stops the boss's UpdateAI (his timers freeze): without the back-in a knocked One lost the timer
    windows after it (Halycon's second Crowd Pummel 0x)."""
    return [hold_until("trtA", t0),
            until("return (not CheckInteractDistance('target', 2)) or GetTime() - trtA >= %g" % tmax, every=0.25, mx=int((tmax - t0 + 45) * 4),
                  c="the knock: the unit out of 11.1 yd, or the clock's end"),
            FACE, MELEE_ON, until(REACH, every=0.5, mx=8, face=True, c="the hold walks One back in after the knock"),
            until(REACH, every=1, mx=2, sayc=".go creature %d" % guid, c=FALL_HOP % "back to the boss after the knock (the walk did not reach)")] +         hop_named() + [MELEE_OFF]


HIT_SEEN = "local h = UnitHealth('player') if h < trtHL then trtHT = GetTime() end trtHL = h "


def back_in_hit(guid, t0, tmax, gap):
    """back_in that also keys on the fight, not only on the distance (r252 bs-halycon HA1, w2-20261108-095313 and i2-20261107-110625):
    Mighty Blow knocked One up the ramp to -207.5 -338.7 72.8, 2.3 yd from Halycon and unreachable for her; 3 s later the core stopped
    her UpdateAI (Creature.cpp IsEvadeBecauseTargetNotReachable), so no melee, cast or move until the kill, and the distance back-in never
    fired (CheckInteractDistance 2 was true). Her hits are read off One's health (One is never healed in the pull): `gap` s with no drop
    after trtA+t0 is the unreachable knock. Then the marked hop onto her live spot (`.go creature`, a FALLBACK: card Lua cannot walk One,
    and a walk_to is unconditional) puts One where she stands: the core zeroes her unreachable timer on the first tick she can reach One,
    so her AI runs again whenever the hop lands before the 24 s evade (her timers slip only by the frozen time). Out of 11.1 yd it is
    back_in as before. After the hop gate a `.gps` barrier (hop_named) names One's place again for forbid_err."""
    return [hold_until("trtA", t0),
            lua("trtHL = UnitHealth('player') trtHT = GetTime() trtKB = nil trtHOP = nil return 'hits armed'",
                "her hits from here on: One's health drops (trtHT the last one)"),
            until(HIT_SEEN + "if not CheckInteractDistance('target', 2) then trtKB = 'far' return true end "
                  "if GetTime() - trtHT > %g then trtKB = 'nohit' return true end "
                  "if GetTime() - trtA >= %g then trtKB = 'time' return true end return false" % (gap, tmax),
                  every=0.25, mx=int((tmax - t0 + 45) * 4),
                  c="the knock: the unit out of 11.1 yd (far), or %g s with no hit of hers on One within it (nohit: the unreachable knock), "
                    "or the clock's end" % gap),
            lua("return 'back-in ' .. tostring(trtKB) .. ' gap=' .. math.floor((GetTime() - trtHT) * 10) / 10",
                "which case the back-in met, and the time since her last hit"),
            FACE, MELEE_ON, until(REACH, every=0.5, mx=8, face=True, c="the hold walks One back in after the knock"),
            until(HIT_SEEN + "if trtKB == 'nohit' then if trtHOP then return true end trtHOP = true return false end "
                  "return CheckInteractDistance('target', 2) and true or false", every=1, mx=2, sayc=".go creature %d" % guid,
                  c=FALL_HOP % "back to the boss after the knock: the walk did not reach, or she has not hit One for %g s within 11.1 yd "
                               "(the unreachable knock; said once)" % gap)] + hop_named() + [MELEE_OFF]


def with_back_in(guid, t0, tmax, gap=None):
    """timer_card's `mid`: back_in (back_in_hit with `gap`) spliced into the pull before its final hold."""
    def f(st):
        bi = back_in(guid, t0, tmax) if gap is None else back_in_hit(guid, t0, tmax, gap)
        st.actions = st.actions[:-2] + bi + st.actions[-2:]
        return st
    return f


def hp_push(name, target, mk0, mk1, plain=False, every=1, gate="", pin=False):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's read of
    the unit's percent (UnitHealth * 100 / UnitHealthMax, both raw for an enemy). It is said once: a guard keeps a second hit off for 8 s
    (a stalled reply would say it twice and kill) unless the health has moved (then 3 s), and the size of the next hit is corrected by
    what the last one did (armour and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the unit
    under target + tol, tol = min(1, target / 4) % (round 1: with + 5 % a push that began under it never hit -- Tham 8 -> 5, Damian 8 -> 4,
    Volkan 8 -> 4, Nazorna 4 -> 1.5 -- and its window was read on a boss that had crossed nothing). `plain` says the plain form `.damage N`
    (flat damage), which passes Immune. `gate`: Lua said first on each tick (a condition that returns true ends the push with no hit).
    `pin` (r254 bs-emberseer Flee, w2-20261108-110425): the push stays on the unit selected when it starts. Without it a selection that is not
    the named unit is re-picked by name, so where several units share the name (the seven Incarcerators) each death moved the push -- and the
    melee hold, which follows the selection -- to the nearest next one, sized by the last unit's efficiency: four Incarcerators died to
    one-line GM hits in 24 s. Pinned, a selection that is not the named living unit, or a health read more than 5 points above the last
    hit's (another unit), ends the push with no hit; trtPX says how it ended (under, lost, other) for the card's read."""
    n = esc(name)
    tol = min(1.0, target / 4.0)
    form = "''" if plain else "' 1 %d'" % GM_HIT_SPELL
    if pin:
        head = ("if UnitName('target') ~= '%s' or UnitIsDead('target') then trtPX = 'lost' trtPT = nil return true end " % n)
        jump, under = "if trtPP and p > trtPP + 5 then trtPX = 'other' trtPT = nil return true end ", "trtPX = 'under' "
    else:
        head = "if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end " % (n, n)
        jump, under = "", ""
    code = gate + (head +
            "local m = UnitHealthMax('target') if not m or m < 2 then return false end "
            "local p = UnitHealth('target') * 100 / m " + jump +
            "if p < %g then " + under + "trtPT = nil return true end "
            "if trtPT then local d = GetTime() - trtPT local moved = trtPP and trtPP - p > 0.3 "
            "if d < 3 or (d < 8 and not moved) then return false end "
            "if moved then trtEF = (trtPP - p) / trtPW end end "
            "local h = (p - %g) / (trtEF or 1) trtPT = GetTime() trtPP = p trtPW = h "
            "SendChatMessage('.damage ' .. math.floor(h * m / 100) .. %s, 'SAY') return false"
            ) % (target + tol, target, form)
    arm = "trtPT = nil trtPP = nil trtEF = nil trtPX = nil return 'push'" if pin else "trtPT = nil trtPP = nil trtEF = nil return 'push'"
    # Q16 L1: a window that ends before mk0 and judges an earlier lua line (bs-emberseer Flee: the read) must not end on the mark right after
    # this arm chunk -- a lua line is stamped after its eval, the mark in the tick's frame time. The pinned push waits half a second first.
    return [lua(arm)] + ([w(0.5)] if pin else []) + [mark(mk0),
            until(code, every=every, mx=30, mk=mk1,
                  c="FALLBACK: the HP step is one sized GM hit (%s form) to %g %%, said once (a guard), read again every second%s"
                    % ("plain" if plain else "spell", target, "; pinned to the selected unit (no re-pick)" if pin else ""))]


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


def push_window(name, pct, n, plain=False, wait=3.5, p="h", pin=False):
    """A health push to pct % between the marks <p><n> (before) / <p><n>e (under) and the window end <p><n>x, `wait` s after the push
    (`pin`: hp_push's, the push stays on the selected unit)."""
    return hp_push(name, pct, "%s%s" % (p, n), "%s%se" % (p, n), plain=plain, pin=pin) + [w(wait), mark("%s%sx" % (p, n))]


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


#@@LUA@@
# the combat start (trtCS, PLAYER_REGEN_DISABLED) and the last AttackTarget() (trtSWT): SO's round 1 / round 3 (r201: a walk-in aggro at
# `.gm off` came up to 3 s before the old stamp, and a hold that ended before the client saw its swing let One swing on: "swing refused")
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



# ================================================================ Blackrock Spire: the world, the way in, the units
WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-blackrock-spire loaded: i1, i2, w2) and on a rows world (the "
             "module not loaded, `rows` = sql/d6/blackrock_spire_as_rows.sql applied beside the b284 core: i3, w1). The world picks the mode; the "
             "card neither cleans nor switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's module unit says the module's class "
             "where the module runs and CreatureEventAI where the rows do). W3 (the same reply's AIName:) is recorded in the chat log and not "
             "asserted. W1 (the startup line) is a log read for the lab, not a card clause.")

# The whole module exists as rows on fork/1181dev (SHEET header): no package is pending.
ROWS_PENDING = ("Rows package: none pending (the whole module exists as rows on fork/1181dev, SHEET header): any clause is red on a rows "
                "world only for a rows defect, and the expected reds of the SHEET (section 5) are named in the card.")

UNBIND = ".instance unbind 229"
FALL_HOP = "FALLBACK, setup: %s (no shut door on the route); .go creature follows the live spot of a pathing unit"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.levelup` / `.modify` / `.die` / `.revive` take the server's selection)")
OUT_OF_MAP = (-7524.7, -1228.4, 287.2)  # Burning Steppes, before the Spire (map 0)
ENTRANCE = (78.35, -226.84, 49.77)  # the target of areatrigger_teleport 1468 (X1)
BIG_HP = 500000
RW = "CreatureEventAI"
PIKE, SEAL, EGGSCOPE = 12533, 12344, 12144


def cls(c):
    return [c, RW]


# ---------------------------------------------------------------- names, spawns, the trash clear (SHEET 5.1; the SM rule)
def _names():
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature_template.sql")
    bs = chr(92)
    rxn = re.compile(r"\((\d+),\d+,\d+,\d+,\d+,\d+,'((?:[^'" + bs + bs + r"]|" + bs + bs + r".|'')*)'")
    want = {v[5] for v in SPAWN.values()}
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
for _e, _n in ((10442, "Chromatic Whelp"), (10447, "Chromatic Dragonspawn"), (10742, "Blackhand Dragon Handler")):
    TRASH_NAME.setdefault(_e, _n)
# the units no clear ever kills: the bosses, the base bosses, the vendors, the triggers (a card that reads one kills it itself)
NEVER = {9196, 9568, 9736, 9236, 9237, 10430, 10220, 9816, 10316, 10363, 10429, 10162, 9718, 10376, 10509, 10899, 16080, 16044, 16042,
         16048, 10257, 10740, 10596, 10299, 10799, 15560, 9217, 9218, 9219, 10363}
# the spawns that walk or wander: hopped to after every standing spawn, and twice (SV round 1: a walker walks off its spawn)
WALKERS = {g for g, v in SPAWN.items() if v[3] > 0 or v[4] != 0}


def _group_members():
    """{member: leader} of `sql/base` creature_groups (map 229 spawns only)."""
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
KILL_SEC = 7


def clear_list(foci, radius=40.0, drop=()):
    """The trash spawns within `radius` yd (3D) of any focus, the farthest first from the last focus (the last hop leaves One near it)."""
    out = []
    for g, (x, y, z, _w, _m, e) in SPAWN.items():
        if e in NEVER or e in drop:
            continue
        d = min(math.dist((x, y, z), f) for f in foci)
        if d <= radius:
            out.append((math.dist((x, y, z), foci[-1]), g, e))
    out.sort(key=lambda t: (-t[0], t[1]))
    return [(g, e) for _d, g, e in out]


P2046 = (102.43, -319.17, 65.46)
P_EMB = (144.4, -258.0, 96.4)
P_STAD = (153.76, -419.83, 110.47)
P_FF = (76.94, -330.6, 91.5)  # Father Flame
P_NEST = (55.23, -265.75, 93.88)  # the first Hatcher's spot
P_DRAK = (34.8, -285.3, 111.1)
P_PILE = (-13.8, -394.2, 48.6)
P_URC = (-25.0, -369.9, 49.66)  # Urok's circle 2 (`uro:58-63`): every circle within 25 yd, where One stands for the kills
P_HAL = (-193.9, -338.1, 64.5)
P_GIZ = (-167.58, -382.41, 64.4)
P_OMO = (-22.7, -299.8, 31.7)
P_WYR = (-22.6, -486.2, 90.8)
P_ZIG = (-199.1, -458.9, 87.4)
# r254 (bs-zigris w1-20261108-110425): the kite's leg 2 runs on down the patrol's ramp to its foot (ZIG_N), where the pack 45734 / 45741 /
# 45742 / 45748 stands (3.4-10.5 yd from the foot, z 76.1): those four are cleared too (12 yd around the pack; no other spawn within 45 yd of the foot).
P_ZIG_N = (-167.5, -416.7, 76.1)
P_VOS = (-121.2, -482.2, 24.7)
P_VOO = (-17.0, -459.1, -18.6)

CLEAR = {
    "rooms": clear_list([P2046], drop=(9818, 9819)),
    "door": clear_list([P2046]),
    "emb": clear_list([P_EMB], drop=(9816,)),
    "stad": clear_list([P_STAD]),
    "rook": clear_list([P_FF, P_NEST]),
    "egg": clear_list([P_DRAK, P_FF, P_NEST]),
    "urok": clear_list([P_URC, P_PILE]),
    "halycon": clear_list([P_GIZ, P_HAL]),
    "omokk": clear_list([P_OMO]),
    "wyrmthalak": clear_list([P_WYR], drop=(9216, 9268)),
    "zigris": clear_list([P_ZIG_N], radius=12.0) + clear_list([P_ZIG]),  # the ramp foot's pack first; the hall's list (and its last hop) as before
    "voshgajin": clear_list([P_VOS]),
    "voone": clear_list([P_VOO]),
}
CLEAR_WHERE = {
    "rooms": "the trigger 2046 (102.43 -319.17 65.46), the rooms' Summoners and Veterans left alone",
    "door": "the trigger 2046 (102.43 -319.17 65.46)",
    "emb": "Emberseer's hall (144.4 -258.0 96.4), the Incarcerators left alone",
    "stad": "the trigger 2026 (153.76 -419.83 110.47), the balcony and its kin",
    "rook": "Father Flame (76.94 -330.6 91.5) and the nest (55.23 -265.75 93.88), Drakkisath left alone",
    "egg": "Drakkisath's hall (34.8 -285.3 111.1), Father Flame and the nest, Drakkisath left alone",
    "urok": "the Tribute Pile (-13.8 -394.2 48.6) and the circle 2 (-25.0 -369.9 49.66), where One stands for the kills",
    "halycon": "Halycon's spot (-193.9 -338.1 64.5) and Gizrul's (-167.58 -382.41 64.4)",
    "omokk": "Omokk's spot (-22.7 -299.8 31.7)",
    "wyrmthalak": "Wyrmthalak's spot (-22.6 -486.2 90.8), his two add entries left alone",
    "zigris": "Zigris' path (-199.1 -458.9 87.4) and the pack at the foot of the kite's ramp (-167.5 -416.7 76.1)",
    "voshgajin": "Vosh'gajin's spot (-121.2 -482.2 24.7)",
    "voone": "Voone's spot (-17.0 -459.1 -18.6)",
}
# the rooms: the sorted Summoners / Veterans (within 10 yd of a rune, SHEET 1.2), by the rune's entry; ordered from the trigger 2046 outward
ROOM_ORDER = [175200, 175199, 175197, 175198, 175194, 175196, 175195]
ROOM_RUNE = {175194: 200001, 175195: 200002, 175196: 200003, 175197: 200004, 175198: 200005, 175199: 200006, 175200: 200007}
ROOM_MOBS = {175200: [40251, 40253], 175199: [40259, 40260], 175197: [40262, 40263], 175198: [40254, 40255, 45834],
             175194: [40277, 40455], 175196: [40267, 40268, 45833], 175195: [40270, 45832]}
UBRS_DOOR, EMB_IN, EMB_OUT, ALTAR, FATHER, GYTH_COMBAT, GYTH_EXIT = 82597, 260283, 261637, 232790, 399066, 258803, 258805
BRAZ = [(397168, 397169), (397171, 397170), (397172, 397174)]
INCARC = [g for g, v in sorted(SPAWN.items()) if v[5] == 10316]
EMBERSEER = 40453
for _k, _v in CLEAR.items():
    for _g, _e in _v:
        assert _e in TRASH_NAME, (_k, _g, _e)
        # r223: a pooled spawn's other member must stand (or wander, no waypoints) within the pick's gate of its spot, and never be one of
        # the clear's own spawns (two members of a max-1 pool in one clear would count one slot twice)
        for _g2, _e2 in POOLED.get(_g, ()):
            assert _g2 not in {g for g, _e3 in _v}, (_k, _g, _g2)
            assert SPAWN[_g2][4] in (0, 1), ("pooled member on waypoints", _k, _g, _g2)
            assert math.dist(SPAWN[_g][:3], SPAWN[_g2][:3]) + SPAWN[_g2][3] <= GATE_YD, ("pooled member out of the gate", _k, _g, _g2)
assert len(INCARC) == 7 and all(g in SPAWN for m in ROOM_MOBS.values() for g in m)
for _g in [g for m in ROOM_MOBS.values() for g in m] + INCARC + [EMBERSEER]:
    TRASH_NAME.setdefault(SPAWN[_g][5], "?")


# ---------------------------------------------------------------- general steps of the house
def enter_map():
    """Out of the Spire (Burning Steppes), unbound from outside (a new instance), then the trigger 1468's own target (SHEET 1.3, X1). Marks
    out, in, en, gp0. Returns (actions, checks)."""
    ox, oy, oz = OUT_OF_MAP
    ex, ey, ez = ENTRANCE
    acts = [say(".go xyz %g %g %g 0" % (ox, oy, oz), "FALLBACK, setup: out of the Spire onto Burning Steppes"), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk="out"),
            say(UNBIND, "from outside: the next entry is a new instance"),
            wait_for("chat", "instances unbound: ", 10),
            mark("in"), mark("en"),
            say(".go xyz %g %g %g 229" % (ex, ey, ez), "FALLBACK, setup: the walk into the area trigger 1468 (level 45+); the trigger's own target"),
            until("return IsInInstance() and true or false", every=1, mx=30), w(5),
            mark("gp0"), say(".gps", "FALLBACK, a GM read: the map the entrance put One on"), wait_for("chat", "Map: ", 20, after="gp0")]
    chk = [E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
             quote="the unbind answered from outside the Spire: the entry is a new instance; otherwise the card cannot judge"),
           E("Map: 229 (", "chat", after="gp0", within=22, mn=1, premise=True,
             quote="X1: the way in takes One into map 229; otherwise the card cannot judge"),
           E("X: 78.3", "chat", after="gp0", within=22, mn=1,
             quote="X1: and puts him at the trigger's target 78.35 -226.84 49.77 (`areatrigger_teleport` 1468)")]
    return acts, chk


def proof_at(guid, name, entry, classes, tag="", also=None):
    """W2 / W3 at a standing unit: a marked hop to its spawn, the fresh pick, `.npc aiinfo` waited for; the wire's first look at it."""
    acts = hop(guid, "%s's spawn (%d), where W2 is read" % (name, guid))
    acts += lab_proof(name, tag, also)
    chk = w2_sv(classes, name, tag)
    chk.append(E("seen %d hp" % entry, after="in", before="su", mn=1, premise=True,
                 quote="a new instance: the wire's first look at %s; otherwise cannot judge" % name))
    return acts, chk


def go_spot(tag, x, y, z, tol, why):
    """The walk to a spot, then the marked hop `.go xyz` when it did not arrive (the SV rule)."""
    return go_to(tag, x, y, ".go xyz %g %g %g 229" % (x, y, z), tol, why, z=z)


def read_state(guid, mk):
    return door_read(guid, mk)


# r201 (13 cards, i2-20261107-110625): `GetItemCount` is a nil global in benilla's 1.12 API, so the read failed and "seal=1" never came.
# The bag scan of dm_cards (round 1 so-kirtonos): every bag slot's link, the stack counted.
BAG_COUNT = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
             "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':') then "
             "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end ")


def seal_count(mk):
    return [mark(mk), lua(BAG_COUNT + "return 'seal=' .. trtcount(%d)" % SEAL, "the Seal in One's bags, read back (a bag scan)"), w(1), mark(mk + "e")]


def seal_item():
    """The Seal of Ascension (12344), a GM setup said (the quest chain Q1 is not played); read back by a bag scan (BAG_COUNT)."""
    acts = [SELF_PICK, w(0.5), say(".additem %d" % SEAL, "FALLBACK, setup: the Seal of Ascension (the door's key at 2046); Q1, its own quest chain, is not played"), w(2)] + \
        seal_count("sl")
    chk = [E("seal=1", "lua", after="sl", before="sle", mn=1, premise=True,
             quote="One holds the Seal of Ascension 12344 (the door's key); otherwise the door cannot be judged")]
    return acts, chk


# the corridor west of the trigger 2046 (the door 164725 stands 24 yd east of its centre): One crosses it walking east
STAGE = (88.0, -319.2, 67.0)
P_THROUGH = (135.0, -319.1)


def cross_acts(mk, c=None):
    """A player's crossing of 2046: GM off, the mark, a walk to the centre and on toward the door."""
    return list(GM_OFF) + [mark(mk), walk_to(P2046[0], P2046[1], c or "a player walks across the area trigger 2046"), w(1.5),
                           walk_to(116.0, -319.1, "on toward the Dragonspine Door"), w(1)]


def back_out_acts():
    return [walk_to(STAGE[0], STAGE[1], "back out of the trigger, west along the corridor"), w(1.5)]


def ubrs_open(pre_clear=False):
    """Opens the UBRS door as a player (UD1): the Seal, GM off, a walk across 2046; the braziers and the door run 11 s; the door's state
    read. Returns (actions, checks). Marks us (the crossing), ud (the read)."""
    a, c = seal_item()
    acts = a + go_spot("ua", STAGE[0], STAGE[1], STAGE[2], 6.0, "the corridor west of the trigger 2046") + cross_acts("us") + [
        w(14)] + door_read(UBRS_DOOR, "ud")
    chk = c + [door_reply("ud"),
               door_check("ud", 0, "UD1 (premise): the UBRS door 164725 is open 14 s after a non-GM crossing of 2046 with the Seal (`inst:925-933`, "
                                   "`inst:711-744` / `rows:527-536`); otherwise the way on cannot be judged", premise=True)]
    return acts + [walk_to(P_THROUGH[0], P_THROUGH[1], "through the open door"), w(2)] + gm_on(), chk


def mob_kills(guids, why, again=False):
    """`again`: a second pass over the same spawns (r2: the name pick takes the nearest unit of the name, so a pick at one spawn can `.die` its
    neighbour and leave the spawn's own mob alive; the second hop finds the living one, a dead one is passed)."""
    acts = []
    for g in guids + (guids if again else []):
        acts += trash_kill(g, [SPAWN[g][5]])
    return acts


def rooms_open():
    """Emberseer In by the rooms (RM3, GM setup, said): every sorted Summoner / Veteran killed by its hop; the door's state read."""
    acts = [mark("rm0")]
    for r in ROOM_ORDER:
        acts += mob_kills(ROOM_MOBS[r], "room")
    acts += [w(3)] + door_read(EMB_IN, "ei") + [mark("rme")]
    chk = [door_reply("ei"),
           door_check("ei", 0, "RM3 (premise): all seven rooms are cleared and Emberseer In 175244 is open (`inst:393-397` / `rows:476-526`); "
                               "otherwise Emberseer's hall cannot be reached", premise=True)]
    return acts, chk


def head_bs():
    return head()


def bs_setup(text, key, unit=None, classes=None, door=False, rooms=False, pre=(), pre_chk=(), mid=(), mid_chk=(), post=(), post_chk=(),
             proof=None, two_off=False, clear=True):
    """Setup: head, [bots off], the way in, [the proof at a Summoner], the UBRS door (`door`), the rooms (`rooms`), the trash clear `key`, the
    walk to the unit (guid, entry, name, x, y, z), the proof at the unit, a step back, `post`."""
    acts, chk = head_bs()
    if two_off:
        acts += TWO_OFF + BOTS3_OFF
    a2, c2 = enter_map()
    acts += a2
    chk += c2
    acts += list(pre)
    chk += list(pre_chk)
    if proof:
        a3, c3 = proof_at(*proof)
        acts += a3
        chk += c3
    if door:
        a4, c4 = ubrs_open()
        acts += a4
        chk += c4
    if rooms:
        a5, c5 = rooms_open()
        acts += a5
        chk += c5
    if clear and key:
        a6, c6 = trash_clear(key)
        acts += a6
        chk += c6
    acts += list(mid)
    chk += list(mid_chk)
    if unit:
        guid, entry, name, x, y, z = unit
        acts += go_to("b", x, y, ".go creature %d" % guid, BOSS_TOL, "%s's spawn (%d)" % (name, guid), z=z)
        if classes:
            a7, c7 = proof_unit(name, entry, classes)
            acts += a7
            chk += c7
        acts += back_off(name)
    acts += list(post)
    chk += list(post_chk)
    return setup_step(text, acts, chk)


def proof_unit(name, entry, classes, tag=""):
    acts = lab_proof(name, tag)
    chk = w2_sv(classes, name, tag)
    chk.append(E("seen %d hp" % entry, after="in", before="su", mn=1, premise=True,
                 quote="a new instance: the wire's first look at %s; otherwise cannot judge" % name))
    return acts, chk


BOSS_TOL = 5.0
BOTS3_OFF = [lua("UninviteByName('Three') return 'three uninvited'", "FALLBACK, setup: Three leaves the group (a grouped online bot follows One in and fights the trash)"), w(2),
             say(".bot remove Three", "FALLBACK, setup: the bot logs out until the clear is done"), w(6)]
BOSS_BASE = []


def hold_att(entry, secs, mk="pe"):
    return [hold_until("trtA", secs), mark(mk)]


def tw(entry, spell, p0, span, q, mn=1, **kw):
    return T(att(entry), "start %d by %d" % (spell, entry), p0, span, q, mn=mn, **kw)


def clear_est_all(keys):
    return sum(clear_est(k) for k in keys)


# the kind of card all the LBRS bosses share: Setup, Pull (the SHEET windows), [extra steps], Death
def unit_of(t):
    return t


def timer_card(cid, group, title, unit, cls_name, key, wins, hold, hd, est_s, extra_steps=(), mid=None, no_drop=(), steps_text=None,
               out_hold=5, out_checks=(), pre_pull=None, post=()):
    """A plain timer boss: Setup (way in, clear, proof, `post`: where One stands for the pull), Pull (the SHEET windows), [extra steps], Death.
    unit = (guid, entry, name, x, y, z)."""
    setup = bs_setup("Setup: a new Blackrock Spire instance, the trash clear (SHEET 5.1), a walk to %s, the world proof (W2 at %s)" % (unit[2], unit[2]),
                     key, unit, cls(cls_name), post=post)
    name, entry = unit[2], unit[1]
    pull = pull_step(name, entry, hold, wins, steps_text or "%s is pulled as a player and fights One %d s: the SHEET windows" % (name, hold),
                     trash=key, drop=no_drop)
    if mid:
        pull = mid(pull)
    steps = [pull] + list(extra_steps) + [out_step(name, entry, "%s dies to a gated GM kill" % name, hold=out_hold, checks=out_checks)]
    add(cid, group, title, finish(setup, steps), est_s + clear_est(key), "both", [hd], trash_why=trash_why(key))


# ================================================================ the cards
HALYCON = (40245, 10220, "Halycon", -193.914, -338.148, 64.488)
# One's pull spot at Halycon: the room side, 4 yd east of her spawn on the floor (the trash 45836 spot -189.5 -338.4 64.42 is the same
# floor); the ramp rises west of her (r252 track: -198.3 z 66.1, -205.4 z 71.3, -207.5 z 72.8)
HAL_STAND = (-189.9, -338.1, 64.42)


def hal_stand():
    """The walk to HAL_STAND, a `.gps` read of One (trtGX cleared first: a missing reply reads as not there) and the marked `.go xyz` hop
    when he is not within 3 yd (3D)."""
    x, y, z = HAL_STAND
    why = "the room side of Halycon (4 yd east of her spawn, on the floor: her knocks then go east onto the open floor, not up the ramp)"
    return [walk_to(x, y, "walks to %s along the navmesh" % why), w(1),
            lua("trtGX = nil trtGZ = nil TargetUnit('player') return 'self'",
                "the GM `.gps` reads the selection: One himself; the old reply is cleared first"), w(0.5),
            mark("gths"), say(".gps", GPS), wait_for("chat", "X: ", 20, after="gths"), w(0.5),
            lua("if not trtGX or not trtGZ or math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2 + (trtGZ - %g) ^ 2) > 3 then "
                "SendChatMessage('.go xyz %g %g %g 229', 'SAY') return 'gohs=hop' end return 'gohs=walked'" % (x, y, z, x, y, z),
                "FALLBACK, setup: the walk did not reach %s (3 yd, 3D): the hop `.go xyz` to the spot" % why), w(4)]
OMOKK = (43518, 9196, "Highlord Omokk", -22.652, -299.75, 31.702)
WYRM = (45757, 9568, "Overlord Wyrmthalak", -22.633, -486.186, 90.753)
ZIGRIS = (45749, 9736, "Quartermaster Zigris", -199.061, -458.927, 87.39)
VOSH = (43522, 9236, "Shadow Hunter Vosh'gajin", -121.19, -482.18, 24.71)
VOONE = (45840, 9237, "War Master Voone", -16.976, -459.149, -18.644)
BEAST = (42613, 10430, "The Beast", 124.974, -570.138, 107.011)


def card_halycon():
    e = HALYCON[1]
    wins = [tw(e, 10887, 7, 3, "HA1: Crowd Pummel 10887 at 8 s (`hal:45-48`, `hal:60-61` / `rows:206`, 1022001), in a+7..a+10"),
            tw(e, 10887, 21, 3, "HA1: Crowd Pummel again 14 s later, in a+21..a+24"),
            tw(e, 14099, 13, 3, "HA2: Mighty Blow 14099 at 14 s (`hal:45-48`, `hal:68-69` / `rows:207`, 1022002), in a+13..a+16")]
    chk = [chat("growl", "d", "HA3: her death: the emote of the growl, once (`hal:80`, hard-coded \"gutteral\" on C++, BS2 item 17 / `rows:233`, `rows:326` "
                "5548 \"guttural\": the clause reads the word they share), in d..d+16", before="de"),
           E("seen 10268 hp", after="d", before="de", mn=1,
             quote="HA4: and Gizrul the Slavener 10268 comes at her death (`hal:81-84` / `rows:327`, `rows:450-451`; seen near -167.58 -382.41 64.40)"),
           E(att(10268), after="d", before="de", mn=1,
             quote="HA4: and he is in the zone's fight: `attack start by 10268` in d..d+16 (`rows:450-451`)")]
    hd = ("Measures W2 (at Halycon; W3 recorded), X1, HA1-HA4. HA5 (Gizrul once per AI) is an E row: she dies once. Timers: the SHEET's "
          "Timers step is folded into Pull (a window cannot cross a step); Death holds 16 s after the corpse for HA4. Mighty Blow knocks One "
          "back at a+14: One walks back in (back_in, a+14.5..a+19; r201 lost the second Crowd Pummel to the unreachable chase). r252 HA1 "
          "(w2-20261108-095313, and i2-20261107-110625 before BS2): One pulled from the ramp side (the step back off her spot put him west, "
          "on the ramp's foot) and Mighty Blow knocked him up the ramp to -207.5 -338.7 72.8, 2.3 yd from her and unreachable: her UpdateAI "
          "stopped after 3 s and no second Crowd Pummel came. Now One stands on the room side (HAL_STAND, 4 yd east of her spawn on the "
          "floor, z 64.4) so the knocks go east onto the open floor, and the back-in also keys on her hits (back_in_hit: 2.5 s with no hit "
          "of hers on One inside 11.1 yd is the unreachable knock; then the marked hop onto her live spot).")
    stand = hal_stand()
    timer_card("bs-halycon", "_dungeon", "Blackrock Spire: Halycon -- Crowd Pummel, Mighty Blow, her death and Gizrul (HA1-HA4)", HALYCON,
               "boss_halyconAI", "halycon", wins, 26, hd, 210, out_hold=16, out_checks=chk, mid=with_back_in(HALYCON[0], 14.5, 19, gap=2.5),
               post=stand)


def card_omokk():
    e = OMOKK[1]
    wins = [tw(e, 24375, 14, 3, "OM1: War Stomp 24375 at 15 s (`omo:56-63`, `omo:82-88` / `rows:208`, 919601), in a+14..a+17"),
            tw(e, 18368, 9, 3, "OM2: Strike 18368 at 10 s (`omo:89-95` / `rows:209`, 919602), in a+9..a+12"),
            tw(e, 18368, 19, 3, "OM2: Strike again 10 s later, in a+19..a+22"),
            tw(e, 18106, 13, 3, "OM3: Rend 18106 at 14 s (`omo:96-102` / `rows:210`, 919603), in a+13..a+16"),
            tw(e, 24317, 1, 3, "OM4: Sunder Armor 24317 at 2 s (`omo:103-109` / `rows:211`, 919604), in a+1..a+4"),
            tw(e, 20686, 17, 3, "OM5: Knock Away 20686 at 18 s (`omo:110-116` / `rows:212`, 919605), in a+17..a+20"),
            tw(e, 22356, 23, 3, "OM6: Slow 22356 at 24 s (`omo:117-128` / `rows:213`, 919606), in a+23..a+26")]
    hd = "Measures W2 (at Omokk; W3 recorded), X1, OM1-OM6. OM7 (the height leash) is an E row: a fight on another floor."
    timer_card("bs-omokk", "_dungeon", "Blackrock Spire: Highlord Omokk -- War Stomp, Strike, Rend, Sunder Armor, Knock Away, Slow (OM1-OM6)", OMOKK,
               "boss_highlordomokkAI", "omokk", wins, 28, hd, 200)


def card_wyrmthalak():
    n, e = WYRM[2], WYRM[1]
    wins = [tw(e, 11130, 19, 3, "WY1: Blast Wave 11130 at 20 s (`wyr:61-66`, `wyr:107-113` / `rows:214`, 956801), in a+19..a+22"),
            tw(e, 23511, 1, 3, "WY2: Shout 23511 at 2 s (`wyr:114-120` / `rows:215`, 956802), in a+1..a+4"),
            tw(e, 23511, 11, 3, "WY2: Shout again 10 s later, in a+11..a+14"),
            tw(e, 20691, 5, 3, "WY3: Cleave 20691 at 6 s (`wyr:121-127` / `rows:216`, 956803), in a+5..a+8"),
            tw(e, 20686, 25, 3, "WY4: Knock Away 20686 at 26 s (`wyr:128-135` / `rows:217`, 956804): its first try at 12 s meets Shout's cast "
                                "(`wyr:114-120`, 2 s then 10 s), DoCastSpellIfCan fails and the 14 s timer starts again (r201 26.0 s), in a+25..a+28")]
    a = [mark("lo1")] + heal() + rejoin(n) + push_window(n, 49, 1, wait=4.5) + [MELEE_OFF]
    c = [E("hp- 9568 ", after="h1", before="h1x", mn=1, premise=True, quote="the push landed (a hit on Wyrmthalak); otherwise cannot judge"),
         E("seen 9216 hp", after="h1", before="h1x", mn=1,
           quote="WY5: below half Spirestone Warlord 9216 is summoned into the fight (`wyr:71-81`, `wyr:140-147` / `rows:234`, 956811, D3: one hit to 49 %)"),
         E("seen 9268 hp", after="h1", before="h1x", mn=1,
           quote="WY5: and Smolderthorn Berserker 9268 (a new unit: the clear killed the base spawns of both entries)")]
    half = Step("Half", "A GM push takes Wyrmthalak to 49 %: the Warlord and the Berserker come", a, c)
    a = [mark("lo2")] + heal() + rejoin(n) + push_window(n, 30, 2, wait=4.5) + [MELEE_OFF]
    c = [E("hp- 9568 ", after="h2", before="h2x", mn=1, premise=True, quote="the push landed (a hit on Wyrmthalak); otherwise cannot judge"),
         F("seen 9216 hp", any_=["seen 9268 hp"], after="h2", before="h2x",
           quote="WY5: and once only: at 30 % no new add (`wyr:140-147` a flag / `rows:234` a one-time event)")]
    thirty = Step("Thirty", "A second push to 30 %: no new add", a, c)
    hd = ("Measures W2 (at Wyrmthalak; W3 recorded), X1, WY1-WY5. WY6 needs a pet and WY7 a fight on another floor (E rows). The SHEET's Timers "
          "step is folded into Pull, held 30 s for WY4 at 26 s; One walks back in after the knock (back_in) so the adds' pushes find a boss whose AI runs.")
    timer_card("bs-wyrmthalak", "_dungeon", "Blackrock Spire: Overlord Wyrmthalak -- Blast Wave, Shout, Cleave, Knock Away, the adds (WY1-WY5)", WYRM,
               "boss_overlordwyrmthalakAI", "wyrmthalak", wins, 30, hd, 240, extra_steps=[half, thirty], mid=with_back_in(WYRM[0], 26.5, 30))


ZIG_A, ZIG_B = (-165.0, -460.0), (-205.0, -478.0)
# r212 (bs-zigris w1-20261107-143153 14:45:26, C++ 134258): leg 2 east along the pull bearing to (-141.4, -451.8) was blocked at x -159.4 both times (after 7.7 and
# 10.8 yd; the wall at x about -159.4 runs north-south: the walk slid north to y -448.9). Leg 2 now runs north along it, to (-160, -440), 20 yd from ZIG_A.
# Opus review (r212 round 2): (-160, -440) hugged that wall (0.6 yd). The only proven floor north of ZIG_A is the patrol path of 45490 / 45491
# (`creature_movement`: (-169.7, -456.0, 87.4) -> (-165.6, -444.7, 87.4) -> (-165.2, -422.4, 76.2), the ramp down north). Leg 2 ends on that line at
# y -441 (z about 85.5); not further north: the uncleared pack 45741 / 45742 / 45748 / 45734 stands at (-163.5..-171.6, -412..-420, 76.1), 21-24 yd away.
ZIG_C = (-165.5, -441.0)
# r254 (bs-zigris rows w1-20261108-110425, `Claude outputs/bs-r254-20261108.md` section 1): ZI1 came 1x. One was 5-30 yd from Zigris for ~2.5 s
# (leg 1) and ~1.5 s (leg 2), never two Shoot periods (3.5 s) in one span: the 1.5 s stand at ZIG_A let Zigris reach melee (`melee by 9736` 11:24:02.199),
# leg 2 to ZIG_C was 15 yd, and the 4 s stand after it was melee inside the window. Leg 2 now follows leg 1 at once and runs on down the same
# patrol line to the ramp's foot, the patrol's waypoint (-165.2, -422.4, 76.2) (the pack there is cleared, P_ZIG_N): 33 yd at x3 speed opens about
# 25-30 yd on a 7 yd/s chaser. One then stands at range while Zigris comes back down the ramp (each Shoot stops him), and kse is set on the
# first tick he is within 11.1 yd.
# r254 review C1 (REVIEW-bs-r254.md): Shoot 16496 needs line of sight (`Spell.cpp:5719-5725`) and the ramp's top lip (y about -444.5, z 87.4) cuts it,
# so the window at range is two spans, not one: S1 on the upper floor (leg 1 beyond 5 yd, then leg 2 until One drops past the lip), about 2 s;
# a gap of about 1-2 s while One is below the lip and Zigris more than about 4-5 yd behind it; S2 from Zigris at the lip down to 11.1 yd, about
# 3-4 s with Shoot's stops. `zig:65-71` re-arms 1750 ms whether the cast takes or not, so each span holds at least one try: "at least 2" holds,
# with about 0.3-0.5 s of margin on S1. ZIG_N stands 4 yd past the ramp's foot (y -419 for -423) on the patrol's flat (between its waypoints
# (-165.2, -422.4, 76.2) and (-165.0, -406.3, 76.1), inside the cleared pack's 12 yd): S2 is about 0.6 s longer at 7 yd/s, and the lip is
# about 28 yd from One (3D), inside Shoot's 30.
ZIG_N = (-165.1, -419.0)


def card_zigris():
    n, e = ZIGRIS[2], ZIGRIS[1]
    setup = bs_setup("Setup: a new Blackrock Spire instance, the trash clear (SHEET 5.1), a walk to Zigris' path, the world proof (W2 at Zigris)",
                     "zigris", ZIGRIS, cls("boss_quatermasterzigrisAI"))
    # r201: Shoot 16496 goes off only at range (5-30 yd) and Zigris chases into melee: the steps back left him in melee, 0x Shoot, and the
    # swing refused 8x. One kites as a player with a speed buff would: run speed x3 (`.modify speed`, said) and a run between two points
    # 44 yd apart in his cleared hall (ZIG_A, ZIG_B, 34 and 20 yd from his spawn), five legs, then the speed back and the hold to a+22.
    # r223 (bs-zigris i2-20261107-222203): Zigris's first swing as One turned to leave hit him from behind and dazed him (`spell 1604 by
    # 9736` 22:52:08.345, 0.6 s into the kite). The daze recomputed One's speed and dropped `.modify speed 3` (trt.log 21:52:08.339 UTC:
    # Run 21 -> 3.5 yd/s); Zigris stayed in melee the whole kite (dazed again at 12.36 and 16.35) and Shoot came 0x. A creature's hit from
    # behind dazes 20 + (skill - defense) x 0.2 % of the time, at most 40 % (`Unit.cpp:1901-1917` at core 156b0b97), and never while the victim has the
    # god mode's invincibility threshold (`Unit.cpp:1919-1921`; `.god on` sets it, `Commands.cpp:14387`). So the kite runs under
    # `.god on`, said as player setup: a rear daze slowing One is the core's melee rule, not Zigris's mechanic. God mode otherwise only
    # floors One's health at 1 HP (`Unit.cpp:890`, `:918-920`): ZI1, ZI2 and ZI4 count Zigris's casts (`start <spell> by 9736`) and no
    # clause reads One's health (One has 500000, big_hp, so the floor is never reached), so the god mode changes nothing they judge. It
    # goes off again at kse, before the hold and the kill. A premise forbids the daze in gk..kse: had the god mode not taken, the kite is
    # cannot judge, not a red Shoot count.
    a = engage_here(n, e) + [SELF_PICK, w(0.5), mark("gk"),
                             say(".god on", "FALLBACK, setup (player setup, the kite only): no daze in the kite. The core's daze chance is 0 "
                                            "under god mode (`Unit.cpp:1919-1921`); a rear daze slowing One is the core's melee rule, not "
                                            "Zigris's mechanic (r223 i2: a daze at the kite's first swing dropped `.modify speed 3`, Zigris "
                                            "stayed in melee, Shoot 0x)"),
                             wait_for("chat", "Mode GOD : ", 10, after="gk"), w(0.5),
                             say(".modify speed 3", "FALLBACK, setup: One runs three times as fast (a kite; Zigris shoots only at range)"), w(1),
                             pick(n, every=0.25, mx=8), mark("ks")]
    # r2 (bs-zigris 12:53:24-37, i2-20261107-123828): the pull spot is (-192.7, -469.6). Leg 1 to ZIG_A was open (29 yd, blocked only at its very end,
    # -166.7 -456.6), but Zigris ran after him and stood at (-176, -461) between A and B: legs 2-5 back toward B were blocked by his body after
    # 11 yd, One stayed in melee and shot once. The kite is one way now: leg 1 to ZIG_A, then on east along the same bearing, 25 yd past it,
    # never back through him; a short wait at range after each leg. Whether (-141 -452) is open is the walk's `reached` / `blocked at` line.
    # Opus review (r212 round 2): the builder's range read had One himself as the target (the SELF_PICK of `.modify speed` above), so it read 'no'
    # every run and ZI1 could never be judged. The premise now reads where leg 2 ended: One's `.gps` after it, within 5 yd of ZIG_C (leg 1 ends
    # 1.5-3.8 yd short of ZIG_A in all three runs, a stall at its end); a leg blocked on the way is "cannot judge", not a red Shoot count.
    # r254: Zigris is One's selection through the kite (picked before ks), so the reads at the legs' ends and the stand see his distance:
    # CheckInteractDistance 2 is 11.1 yd, 4 is 28 yd (the client's own reads, 3D). No mark sits next to a read (r254 house rule: a read and a
    # mark in one tick race), so the legs follow each other with only a read's tick between them.
    zn = esc(n)
    kr = ("(UnitName('target') ~= '%s' and 'notarget' or (CheckInteractDistance('target', 2) and 'near' or "
          "(CheckInteractDistance('target', 4) and 'range' or 'far')))" % zn)
    a += [walk_to(*ZIG_A, c="ZI1: the kite, leg 1: Zigris follows and shoots at range"),
          lua("return 'kite leg1 zig ' .. %s" % kr, "where Zigris is at leg 1's end (a record: near is within 11.1 yd, range 11.1-28 yd)"),
          walk_to(*ZIG_N, c="ZI1: the kite, leg 2 at once: north down the patrol's line to 4 yd past the ramp's foot, Zigris follows and shoots at range"),
          lua("trtKE = 'cap' trtKF = nil return 'kite leg2 zig ' .. %s" % kr,
              "where Zigris is at leg 2's end: more than 11.1 yd off (range or far) is the kite's range opened"),
          until("if UnitName('target') ~= '%s' then TargetByName('%s', true) trtKF = nil return false end "
                "if CheckInteractDistance('target', 2) then trtKE = trtKF and 'near' or 'near0' return true end "
                "trtKF = true return false" % (zn, zn), every=0.25, mx=40,
                c="ZI1: One stands at range while Zigris comes back down the ramp (his Shoots stop him); the stand ends on the first tick he is "
                  "within 11.1 yd, at most 10 s"),
          mark("kse"), w(0.3),
          lua("return 'kite end ' .. tostring(trtKE) .. ' zig ' .. %s" % kr,
              "how the stand ended: near = within 11.1 yd on a tick after one that saw him farther (0.25 s apart: 9-11 yd at kse, inside 5-30)")] + \
        gps_self("kg") + [
        lua("if not trtGX then return 'kite leg2 nogps' end local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) "
            "return 'kite leg2 ' .. ((d <= 5) and 'reached' or 'short') .. ' d=' .. math.floor(d)" % ZIG_N,
            "where leg 2 ended: One's distance from its point (One stood there since)"), w(0.3), mark("kre")]
    a += [SELF_PICK, w(0.5), say(".modify speed 1", "FALLBACK: One's run speed back"), w(1),
          mark("gko"), say(".god off", "FALLBACK, setup: the kite's god mode off again (the Setup's rule: One keeps alive by heals)"),
          wait_for("chat", "Mode GOD : ", 10, after="gko"), w(0.5), pick_alive(n, every=0.5, mx=16), FACE,
          hold_until("trtA", 22), mark("pe")]
    c = [E(att(e), after="p", before="pe", mn=1, premise=True, quote="Zigris fights One (the pull); otherwise cannot judge"),
         no_trash("zigris", "p", "pe"),
         F("aura+ player 1604", after="gk", before="kse", premise=True,
           quote="One was not dazed in the kite (`.god on`: the core's daze chance is 0, `Unit.cpp:1919-1921`; r223 i2: a daze resets "
                 "`.modify speed` and Zigris stays in melee); otherwise ZI1 cannot be judged"),
         # r223 review C2: `aura+` is logged only when the daze is first applied; a refresh logs only the hit (i2 222203 wire 2743, 2756).
         # Every daze hit from the pull to kse is forbidden, so a daze from before gk that is refreshed in the kite is caught too.
         F("spell 1604 by %d hit on player" % e, after="p", before="kse", premise=True,
           quote="no daze hit on One from the pull to the kite's end (a refresh logs no `aura+`, only the hit; a daze resets `.modify speed`); "
                 "otherwise ZI1 cannot be judged"),
         E("kite leg2 reached", "lua", after="kg", before="kre", mn=1, premise=True,
           quote="One's leg 2 reached its point 4 yd past the ramp's foot (within 5 yd, by `.gps`): the kite ran its length; a blocked leg leaves the "
                 "Shoot count unjudgeable"),
         E("kite leg2 zig range", any_=["kite leg2 zig far"], log="lua", after="ks", before="kse", mn=1, premise=True,
           quote="at leg 2's end Zigris was more than 11.1 yd from One (CheckInteractDistance 2 false): the kite opened the range; otherwise "
                 "ZI1 cannot be judged"),
         E("kite end near ", log="lua", after="kse", before="kre", mn=1, premise=True,
           quote="the stand ended on the first tick Zigris came within 11.1 yd, the tick before it saw him farther (0.25 s apart, he runs "
                 "about 7 yd/s): at kse he was about 9-11 yd off, inside Shoot's 5-30 yd, so the window ks..kse ends at range (r254: the "
                 "old window ended after 4 s in melee); a stand that met its 10 s cap or began in reach cannot be judged"),
         E("start 16496 by %d" % e, after="ks", before="kse", mn=2,
           quote="ZI1: Shoot 16496 every 1.75 s while One is at range (`zig:51`, `zig:64-72` DoCastSpellIfCan at the victim / `rows:218`, 973601): "
                 "at least two in the kite ks..kse, which is two spans at range and in sight: S1 on the upper floor (leg 1 and leg 2 to the ramp's lip, "
                 "about 2 s) and S2 from Zigris at the lip down to 11.1 yd (about 3-4 s); between them the lip cuts his line of sight for about 1-2 s "
                 "(r254 review C1). Each span holds at least one try, so two hold with about 0.3-0.5 s of margin"),
         tw(e, 16497, 15, 3, "ZI2: Stun Bomb 16497 at 16 s (`zig:52`, `zig:80-81` / `rows:219`, 973602), in a+15..a+18"),
         F("start 15504 by %d" % e, any_=["start 15609 by %d" % e], after="p", before="pe",
           quote="ZI4: the unused Healing Potion 15504 and Hooked Net 15609 are never cast (`zig:34-35`): none in the fight")]
    pull = Step("Pull", "Zigris is pulled at a fixed point of his path and One kites him: Shoot at range, Stun Bomb; the unused spells are never cast", a, c)
    steps = [pull, out_step(n, e, "Zigris dies to a gated GM kill")]
    hd = ("Measures W2 (at Zigris; W3 recorded), X1, ZI1, ZI2, ZI4. ZI3 (the height leash) is an E row. He walks (spawn 45749, movement 2): the Setup "
          "hop lands on his live spot and the pull is where he is. The SHEET's Range and Timers steps are folded into Pull. ZI1 is read in a kite "
          "(`.modify speed 3`, two one-way legs: east of the pull spot, then at once north down the patrol's line to 4 yd past the ramp's foot (r212, r254; "
          "the pack there is in the clear), then a stand at range until Zigris is within 11.1 yd, where kse falls). The ramp's lip cuts Zigris's line of sight in the middle, so ZI1's "
          "window is two spans at range (about 2 s on the upper floor, about 3-4 s from the lip down), at least one Shoot each, and its "
          "\"at least 2\" has about 0.3-0.5 s of margin (r254 review C1); a leg 2 that does not reach its "
          "point, a Zigris within 11.1 yd at leg 2's end, or a stand that does not end on his approach is cannot judge: the kite is unproven in "
          "this lab (SHEET 7). The kite runs under `.god on` (player setup, said, off again after the kite's reads; "
          "r223): a rear daze resets `.modify speed` and keeps Zigris in melee, and the core's daze chance is 0 under god mode; a daze in "
          "the kite (`aura+ player 1604`) is cannot judge. The god mode changes no clause: ZI1, ZI2 and ZI4 count Zigris's casts.")
    add("bs-zigris", "_dungeon", "Blackrock Spire: Quartermaster Zigris -- Shoot at range, Stun Bomb, the unused spells (ZI1, ZI2, ZI4)",
        finish(setup, steps), 200 + clear_est("zigris"), "both", [hd], trash_why=trash_why("zigris"))


def card_voshgajin():
    e = VOSH[1]
    wins = [tw(e, 24673, 1, 3, "VG1: Curse of Blood 24673 at 2 s (`vos:51`, `vos:72-73` / `rows:220`, 923601), in a+1..a+4"),
            tw(e, 16708, 7, 3, "VG2: Hex 16708 at 8 s, at a random target (`vos:52`, `vos:83` / `rows:221`, 923602), in a+7..a+10"),
            tw(e, 20691, 13, 3, "VG3: Cleave 20691 at 14 s (`vos:53`, `vos:93-94` / `rows:222`, 923603), in a+13..a+16"),
            tw(e, 20691, 20, 3, "VG3: Cleave again 7 s later, in a+20..a+23")]
    hd = "Measures W2 (at Vosh'gajin; W3 recorded), X1, VG1-VG3. VG4 (the height leash) is an E row."
    timer_card("bs-voshgajin", "_dungeon", "Blackrock Spire: Shadow Hunter Vosh'gajin -- Curse of Blood, Hex, Cleave (VG1-VG3)", VOSH,
               "boss_shadowvoshAI", "voshgajin", wins, 26, hd, 180)


def card_voone():
    n, e = VOONE[2], VOONE[1]
    wins = [tw(e, 15618, 7, 3, "VN1: Snap Kick 15618 at 8 s (`voo:53-60`, `voo:97-103` / `rows:228`, 923701), in a+7..a+10"),
            tw(e, 15284, 13, 3, "VN2: Cleave 15284 at 14 s (`voo:104-110` / `rows:229`, 923702), in a+13..a+16"),
            tw(e, 10966, 19, 3, "VN3: Uppercut 10966 at 20 s (`voo:111-117` / `rows:230`, 923703), in a+19..a+22"),
            tw(e, 15708, 11, 3, "VN4: Mortal Strike 15708 at 12 s (`voo:118-123` / `rows:231`, 923704), in a+11..a+14"),
            tw(e, 15615, 31, 3, "VN5: Pummel 15615 at 32 s (`voo:124-130` / `rows:232`, 923705), in a+31..a+34"),
            tw(e, 16075, 9, 22, "VN6: Throw Axe 16075 at 10-30 s (`voo:139-140` / `rows:241`, 923711 under 229000): the first in a+9..a+31")]
    setup = bs_setup("Setup: a new Blackrock Spire instance, the trash clear (SHEET 5.1), a walk to Voone, the world proof (W2 at Voone), his axes looked at",
                     "voone", VOONE, cls("boss_warmastervooneAI"),
                     post=[lua("TargetByName('%s', true) return 'voone picked'" % esc(n)), *zoom_shot("vn_before", "VN7 / VN9: Voone before the pull, both axes in his hands")])
    # r201: the wire writes an NPC's virtual items (`items <entry> <main> <off> <ranged>`, UNIT_VIRTUAL_ITEM_SLOT_DISPLAY): 22319 22319 0 at
    # the spawn, 22319 0 0 at the first throw, 0 0 0 at the second, 22319 22319 0 after the evade. VN7-VN9 are read there; the shots stay.
    axes = [E("items 9237 22319 0 0", after="p", before="pe", mn=1,
              quote="VN7: the first throw takes the off-hand axe: his virtual items main 22319, off hand 0 (`voo:64-73` / `rows:242`, 923712)"),
            E("items 9237 0 0 0", after="p", before="pe", mn=1,
              quote="VN8: the second throw takes both: main 0, off hand 0 (`voo:74-86` / `rows:243`, 923713)")]
    pull = pull_step(n, e, 50, wins + axes, "Voone is pulled as a player and fights One 50 s: the SHEET windows, the axes thrown", trash="voone", heal_at=(12, 24, 36))
    a = [pick(n, every=0.5, mx=8), mark("ax"), say(".list auras", "FALLBACK, a GM read: the aura 16076 on Voone"), w(3)] + zoom_shot("vn_axes", "VN7 / VN8: his hands after the axes")
    c = [E("16076", "chat", after="ax", within=6, mn=1,
           quote="VN8: after the second axe both axes are gone and 16076 is on him (`voo:74-86` / `rows:243`, 923713): `.list auras` lists 16076")]
    axes = Step("Axes", "After the throws Voone's hands are empty and 16076 is on him", a, c)
    a = [mark("e0"), mark("e")] + gm_on() + [w(25), pick(n, every=0.5, mx=16)] + zoom_shot("vn_evade", "VN9: Voone at home after the evade") + [w(1)]
    c = [E("items 9237 22319 22319 0", after="e0", within=27, mn=1,
           quote="VN9: after an evade both axes are back: main and off hand 22319 by e+25 (rows: 923714 `rows:15`, `rows:244`, restored); on C++ the "
                 "fixed module (BS2 item 14: an evade after a throw restores his template's equipment); red only on a C++ world without BS2 (1181dev "
                 "830e5344d, D6: `voo:53-62` restores no virtual item)")]
    evade = Step("Evade", "One is a GM and Voone evades: his axes come back (VN9; BS2 item 14 fixed)", a, c)
    steps = [pull, axes, evade, out_step(n, e, "Voone dies to a gated GM kill", pre=list(GM_OFF))]
    hd = ("Measures W2 (at Voone; W3 recorded), X1, VN1-VN9. No expected red on the BS2 module: VN9 expects BS2 item 14's fix (his axes back after an "
          "evade, as the rows' `rows:15`, `rows:244`); it is red only on a C++ world without BS2 (1181dev 830e5344d, D6). VN7-VN9 are read on the wire's `items 9237` line (his virtual items; r201), the shots are kept; VN8 is `.list auras` too. "
          "A Grunt of the clear may be Bannok Grimaxe (BN1): the clear's pick and read-back take him.")
    add("bs-voone", "_dungeon", "Blackrock Spire: Warmaster Voone -- six spells, the axes, the evade (VN1-VN9)",
        finish(setup, steps), 300 + clear_est("voone"), "both", [hd], trash_why=trash_why("voone"))


BEAST_TRG = (75.2622, -547.679, 110.928)  # areatrigger_template 2066, radius 30
BEAST_STAGE = (52.0, -517.0)
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"


def card_beast():
    n, e = BEAST[2], BEAST[1]
    setup = bs_setup("Setup: a new Blackrock Spire instance, the UBRS door opened by the Seal (UD1), a walk to the Beast's hall, the world proof (W2 at the Beast)",
                     None, BEAST, cls("boss_thebeastAI"), door=True, clear=False)
    a = [pick(n, every=0.5, mx=16), mark("au"), say(".list auras", "FALLBACK, a GM read: the aura 15506 on the Beast (BE2)"), w(3)]
    c = [E("15506", "chat", after="au", within=6, mn=1, quote="BE2: his aura 15506 from the spawn (`bst:77-78` / `rows:235`, 1043011): `.list auras` lists it")]
    aura = Step("Aura", "The Beast carries his aura 15506 before the fight", a, c)
    # r201: the Setup's hop left One on the Beast's spawn, `.gm off` there pulled him at once (no trigger), and BE1 read nothing after
    # trg. Now: a GM walks into 2066 (BS2 item 18: no pull), then out to a stage 38 yd from its centre (90 yd from the Beast), and the
    # player walks in from there.
    a = [mark("gw"), walk_to(BEAST_TRG[0], BEAST_TRG[1], "a GM walks into the Beast's hall trigger 2066 (its centre)"), w(8), mark("gwe")]
    gmw = Step("GMWalk", "A GM walks into the Beast's hall: the Beast stays (BS2 item 18)", a,
               [F(att(e), after="gw", before="gwe",
                  quote="BE1: a GM in 2066 draws nothing (`inst:992-996`, BS2 item 18: `at_ubrs_the_beast` returns for a GM): no `attack start by 10430` in "
                        "gw..gw+9; on a rows world red while the rows keep 2066's old form (SHEET 9 item 18)")])
    a = [walk_to(BEAST_STAGE[0], BEAST_STAGE[1], "out of 2066: a stage 38 yd from its centre"), w(1)] + gps_self("bs") + [
        lua("if not trtGX then return 'stage nogps' end local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) "
            "return 'stage out=' .. ((d > 31) and 'yes' or 'no') .. ' d=' .. math.floor(d)" % (BEAST_TRG[0], BEAST_TRG[1]),
            "One's distance from 2066's centre (radius 30)"), w(0.5), mark("bse")]
    stage = Step("Stage", "One walks out of the trigger to a stage in the hall", a,
                 [E("stage out=yes", "lua", after="bs", before="bse", mn=1, premise=True,
                    quote="One stands outside 2066 (more than 31 yd from its centre), so the player's walk-in enters it; otherwise BE1 cannot be judged")])
    a = [CS_ARM] + list(GM_OFF) + [mark("trg"), walk_to(BEAST_TRG[0], BEAST_TRG[1], "BE1: a player walks into the Beast's hall trigger 2066"),
                                   wait_for("wire", att(e), 15, after="trg"), CS_STAMP] +         rejoin(n) + [w(1)]
    # r3 (i2-20261107-134258, a = 14:00:17.003): the trigger walk went on through the Charge and ended "blocked at X 74.5 Y -549.0" (14:00:21.2); the Beast stood
    # where the Charge put him, (74.4, -542.3), 7 yd off. The core's unreachable rule (Creature.cpp:1072-1104, Creature.h:1028) stopped his UpdateAI after 3 s
    # and evaded after 24 s (`attack stop` + `run to 125.0 -570.1` 14:00:47.669), so Flamebreak (due by a+12) and Roar (a+13) fell inside the freeze. A melee hold
    # keeps One in his reach (r2 stood at nearly the same spot and was hit all along); the premise below reads an evade as "cannot judge".
    c = [F("attack stop by %d" % e, after="trg", before="pe", premise=True, quote="the Beast does not evade before the end of the step (the core's unreachable rule froze his AI in r3); otherwise cannot judge"),
         E(att(e), after="trg", within=16, mn=1, quote="BE1: an alive player in 2066 draws the Beast at him if he is alive and out of a fight (`inst:992-1004` / "
                                                       "`rows:823-827`, `rows:537-539`): `attack start by 10430` in trg..trg+16"),
         E(att(e), after="trg", within=16, mn=1, premise=True, quote="the Beast fights One (the pull); otherwise cannot judge")]
    # r3 review: the windows were the repeat timers read as first casts. `bst:56-61` Reset: Flamebreak urand(8000, 12000), Roar 13000, Charge 0,
    # Fire Blast urand(8000, 11000); the repeats 14-20 / 16-18 / 15-20 / 14-20 s (the rows the same, `rows:223-227`). r2 (a = 12:50:35.362): Charge
    # a+2.0, Fire Blast a+8.4 and a+25.9, Flamebreak a+10.4 and a+28.1, Roar a+12.9: none in the old a+13..a+21 / a+15..a+19. The first casts are
    # read from a, the repeats from the first cast (anchor). The Charge's repeat goes to `SelectAttackingTarget(RANDOM, 1)` (`bst:126-127`, rows
    # "at an attacker but the first"): with One alone there is none, so it is not read (as BE6).
    SB, SF, SR = "start 16785 by %d" % e, "start 14144 by %d" % e, "start 14100 by %d" % e
    w_ = [tw(e, 16636, 0, 3, "BE5: Berserker Charge 16636 at the pull (`bst:126-127` / `rows:236`, 1043012), in a..a+3", since="trg"),
          tw(e, 16785, 7, 6, "BE3: Flamebreak 16785 first at 8-12 s (`bst:56`, `bst:93-94` / `rows:223`, 1043001), in a+7..a+13 (r2: a+10.4)", since="trg"),
          E(SB, after="trg", anchor=SB, plus=13, within=8, mn=1, quote="BE3: and again 14-20 s after the first, in its +13..+21 (r2: +17.7)"),
          tw(e, 14100, 12, 3, "BE4: Terrifying Roar 14100 first at 13 s (`bst:57`, `bst:114-115` / `rows:224`, 1043002), in a+12..a+15 (r2: a+12.9)", since="trg"),
          E(SR, after="trg", anchor=SR, plus=15, within=4, mn=1, quote="BE4: and again 16-18 s after the first, in its +15..+19"),
          tw(e, 14144, 7, 5, "BE7: Fire Blast 14144 first at 8-11 s (`bst:60`, `bst:148-149` / `rows:227`, 1043005), in a+7..a+12 (r2: a+8.4)", since="trg"),
          E(SF, after="trg", anchor=SF, plus=13, within=8, mn=1, quote="BE7: and again 14-20 s after the first, in its +13..+21 (r2: +17.5)")]
    # r2 (bs-beast i2-20261107-123828): the clauses below are anchored on `trg`, so the judge gave them to the step that holds that mark
    # (judge.rs owner_span) -- Trigger, which ended at a+14.8 and cut BE3 / BE4 / BE5 (second) / BE7 off. Trigger and Timers are one step now.
    # BE6 (Fireball 16788) is not measured: `boss_the_beast.cpp:131-136` casts it at `SelectAttackingTarget(RANDOM, 1)`, which skips the top-threat
    # player, and One is alone on the threat list (no 16788 in the run, by design); it needs a second player in the fight (SHEET BE6).
    # The step holds to a+34: the latest repeat ends at a+12+21 (Flamebreak), a+13+19 (Roar), a+11+21 (Fire Blast).
    a = a + [hold_until("trtA", 34), MELEE_OFF, mark("pe")]
    trig = Step("Trigger", "One walks into the Beast's hall as a player: the Beast comes at him and fights 25 s: Flamebreak, Roar, Charge, Fire Blast in their windows", a, c + w_)
    death = out_step(n, e, "The Beast dies to a gated GM kill", hold=3)
    # r201: the click came 13.3 yd from the corpse ("Pickup", out of loot range). A corpse with loot opens its loot at a right click; it is
    # skinnable once emptied. One stands on it (a hop), loots it (auto-loot, the bind rows confirmed), then the second click skins; if
    # no Finkle came, the skin by its spell name (FALLBACK).
    # Opus review (BS1 r2): benilla's auto-loot sweep takes the plain rows but raises LOOT_BIND_CONFIRM for the first bind-on-pickup row
    # only (`ui_loot/mod.rs` the one-shot latch), and its LootSlot() confirms only that pending row (the 1.12 confirm arm, no plain loot).
    # The Beast drops two BoP rares (reference 30276 in groups 0 and 1), so one pass leaves a row and the corpse is never skinnable. Three
    # passes (each re-open sweeps again and confirms the next BoP row); a pass on an already emptied corpse is the player's skin itself,
    # so BE8 is read from the first loot click on (`seen 10776` can only follow a skinning).
    # r3 review (r2 12:51:23.749, 12:51:29.297): both skin clicks were `cast failed 10768 reason 0x26`, SPELL_FAILED_ITEM_GONE, which is the
    # core's totem check (Spell.cpp ~7514-7531): Skinning's Totem is the Skinning Knife 7005 (`spell_template` 10768), and One had none.
    a = [SELF_PICK, w(0.5), say(".learn 10768", "FALLBACK, setup: Skinning (Artisan), BE8's premise"), w(1),
         say(".additem 7005", "FALLBACK, setup: a Skinning Knife (7005), the tool Skinning needs in the bags (r2: reason 0x26 without it)"), w(1),
         say(".setskill 393 300 300", "FALLBACK, setup: skinning 300 (SHEET 4)"), w(1),
         say(".go creature %d" % BEAST[0], FALL_HOP % "onto the Beast's corpse (loot and skin reach)"), w(3),
         lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), mark("lt")]
    # r212 (bs-beast i2-20261107-143216 loot1 rows=2, loot2 rows=1; i3 the same): two passes empty the corpse (2 + 1 bind-on-pickup rows), so the old third
    # click already skinned it, Finkle came 3 s later and the corpse despawned 2 s after him, and the `k` click then found no corpse (`creature 42613 not
    # streamed`, exit 3).
    # Opus review (r212 round 2): the bind-on-pickup rows are not fixed. `creature_loot_template` 10430: reference 30276 in groups 0 and 1 (always two BoP
    # rares) and Fashion Coin 51217 (BoP, 5 %, group 9); the Book 24101 and Ace of Beasts 19227 are BoE (the sweep takes them). So two passes empty the
    # corpse 95 % of the time and three 5 %; any fixed click count after that is a skin or a stop. Three clicks, auto-loot on for all: the third is the
    # skin on an emptied corpse (two BoP rows) or the third row's pass (three); no click follows it (a click on a skinned corpse, or after its despawn
    # 5 s later, stops the run). The skin by the spell's name then runs only while no Finkle is near, which covers the three-row corpse.
    for k in range(1, 4):
        a += [click(BEAST[0], "One right-clicks the Beast's corpse, %d of 3: a loot pass (one bind-on-pickup row each) or, on an emptied corpse, the skin" % k), w(3),
              lua("local n = GetNumLootItems() for i = 1, n do LootSlot(i) end CloseLoot() return 'loot%d rows=' .. n" % k,
                  "the pending bind-on-pickup row confirmed (benilla's LootSlot), the window closed"), w(2)]
    a += [lua(AUTO_LOOT % ("0", "off")), w(0.5), mark("k"),
          until("TargetByName('Finkle Einhorn', true) if UnitName('target') == 'Finkle Einhorn' then return true end "
                "TargetByName('The Beast', true) CastSpellByName('Skinning') return false", every=4, mx=3,
                c="FALLBACK: the skin by the spell's name, only while no Finkle is near"), w(4), mark("ke")]
    c = [E("seen 10776 hp", any_=["spell 16710 by "], after="lt", before="ke", mn=1,
           quote="BE8: skinning his corpse sends Finkle Einhorn 10776 by 16710 (`bst:38`, `bst:63-70` any skinning / `rows:237-240` the four ranks, "
                 "`rows:332`, D5): `seen 10776` (or the summon 16710) in lt..ke (the corpse is skinnable once its last BoP row is taken)")]
    skin = Step("Skin", "One skins the Beast: Finkle Einhorn comes", a, c)
    steps = [aura, gmw, stage, trig, death, skin]
    hd = ("Measures W2 (at the Beast; W3 recorded), X1, BE1-BE5, BE7, BE8, the GM walk-in (BS2 item 18). BE6 (Fireball at a random non-top-threat player) and BE5's repeat Charge (the same target rule) are not measured: One is alone on the threat list. BE9 (the height leash) is an E row. Nothing is cleared "
          "(SHEET 5.1: 0 hops). The Skin step teaches skinning by GM (`.learn`, `.setskill`, the knife `.additem 7005`), a setup said in SHEET 4; the corpse is looted first. The "
          "stage (52 -517) is a walk only (no hop: an unknown floor), read back by `.gps`.")
    add("bs-beast", "_dungeon", "Blackrock Spire: The Beast -- the hall trigger, six spells, Finkle (BE1-BE8)", finish(setup, steps), 240, "both", [hd], trash="keep",
        trash_why="the card plays at the Beast's hall (SHEET 5.1: 0 trash hops) and nothing is cleared; the Beast is pulled by the hall trigger 2066")


# ---------------------------------------------------------------- shared pieces of the event cards
SUM = (40251, "Blackhand Summoner", 9818, cls("npc_blackhand_summonerAI"))
VET = (40253, "Blackhand Veteran", 9819, cls("npc_blackhand_veteranAI"))
SUMN, VETN = SUM[1], VET[1]
INC_N, EMB_N = "Blackhand Incarcerator", "Pyroguard Emberseer"
GYTH_N, REND_N = "Gyth", "Warchief Rend Blackhand"


def pull_pre(pre, *a, **k):
    st = pull_step(*a, **k)
    st.actions = list(pre) + st.actions
    return st


def three_in(tag="sn"):
    """Three (a bot) back, as with_two does Two: logged in, invited, summoned, out of combat. Returns (actions, checks)."""
    acts = [mark(tag), say(".bot add Three", "FALLBACK, setup: the bot logs in (offline since the way in)"), w(6),
            say(".bot invite Three", "FALLBACK, setup: the group again"), w(3),
            say(".bot role Three dps", "FALLBACK, setup: the bot fights as damage"), w(1),
            say(".summon Three", "FALLBACK, setup: the third player stands at One"), w(4),
            say(".combatstop Three", "FALLBACK, setup: Three is out of combat"), w(1)] + heal_three() + [mark(tag + "e")]
    return acts, []


def bots_out():
    return TWO_OFF + BOTS3_OFF


def bots_in(k="0"):
    a, c = with_two("sm" + k)
    a2, c2 = three_in("sn" + k)
    return a + a2, c + c2


def state_read(guid, mk, state, quote, premise=False):
    return door_read(guid, mk), door_check(mk, state, quote, premise=premise)


# r201 (bs-stadium, bs-stadium-fail: "swing refused: range" in the Setup): `.aoedamage` sends SendAttackStateUpdate from One for every unit
# it hits (Commands.cpp:2979), and the client starts its auto-attack at its selection. A self-pick first leaves it nothing to swing at.
def aoe(r=40, c="FALLBACK: a GM `.aoedamage` takes the wave / the cage ring at once", dmg=9000):
    return [SELF_PICK, w(0.5), say(".aoedamage %d %d" % (dmg, r), c)]


def aoe_until(names, r, mk, every=2, mx=20, c=None, tab=False, dmg=9000, floor=None):
    """A wave killed by a GM `.aoedamage 9000 r`, said every `every` s while a living unit of `names` is found by name (at most `mx`
    times); `mk` is set once none lives. One 9000 does not kill a Dragonspawn (15260) or a Rookery Guardian (10363), so the hit
    repeats; `r` is kept short where hostile bystanders stand (the stadium's spectators are 27 yd and more from One). A miss never
    stops the run: the mark stays unset and the clauses on it cannot be judged.
    `tab`: the living test goes by the player's tab. r3 (i2-20261107-134258, bs-stadium k3d 13:58:59.947 / k7d 14:02:54.328): TargetByName takes
    the nearest unit of the name, a corpse too, so a corpse of an earlier wave ended the loop with units still alive (10 alive after wave 7, no
    LOSE1, no Gyth); TargetNearestEnemy skips the dead, 30 tabs cover the wave and the spectators. `dmg`: the hit (20000 kills a Dragonspawn
    of 19984 health in one). The tab ends on One himself either way, so no enemy stays the server's selection.
    `floor` (with `tab`, seconds after the stamp trtK said right before): the hit is said at least that long, whatever the tab sees. BS1 r4 review:
    benilla's tab takes only the on-screen units when any is on screen (`target/scan.rs` select_pool) and 41 yd at most, so a wave walking in at One's
    side (the stadium's comes from the north, 56 yd off, and stops 21-27 yd off until w+12; r3 wave 2: `attack start by 1044x` w+12.1, within 20 yd
    by w+13.4) can be unseen and the loop would end before any hit. The floor covers the walk-in; the tab then confirms."""
    if tab:
        cond = " or ".join("n == '%s'" % esc(n) for n in names)
        expr = ("for i = 1, 30 do TargetNearestEnemy() local n = UnitName('target') if (%s) and not UnitIsDead('target') then "
                "TargetUnit('player') return false end end TargetUnit('player') return true") % cond
        if floor:
            expr = "if GetTime() - trtK < %g then TargetUnit('player') return false end " % floor + expr
        return until(expr, every=every, mx=mx, mk=mk, sayc=".aoedamage %d %d" % (dmg, r),
                     c=c or "FALLBACK: a GM `.aoedamage %d %d` repeated while a unit of the wave lives, found by tab, never a corpse (the party's kill)" % (dmg, r))
    expr = ("for _, n in ipairs({%s}) do TargetByName(n, true) if UnitName('target') == n and not UnitIsDead('target') then "
            "TargetUnit('player') return false end end return true") % ", ".join("'%s'" % esc(n) for n in names)
    return until(expr, every=every, mx=mx, mk=mk, sayc=".aoedamage 9000 %d" % r,
                 c=c or "FALLBACK: a GM `.aoedamage 9000 %d` repeated while a unit of the wave lives (the party's kill)" % r)


# ---------------------------------------------------------------- bs-rooms
def card_rooms():
    sa, sc = seal_item()
    setup = bs_setup("Setup: a new Blackrock Spire instance, the Seal, the trash clear around the trigger 2046 (SHEET 5.1), the world proof (W2 at a Summoner)",
                     "rooms", None, None, pre=sa, pre_chk=sc, proof=SUM,
                     mid=go_spot("ua", STAGE[0], STAGE[1], STAGE[2], 6.0, "the corridor west of the trigger 2046"))
    r1, r2 = ROOM_ORDER[0], ROOM_ORDER[1]
    ga, gc = state_read(ROOM_RUNE[r2], "rb", 0,
                        "RM5: a room killed after a GM crossing sorted nothing: the rune %d of room %d stays at state 0 (`inst:920` / flags 3, `rows:817-821`)"
                        % (ROOM_RUNE[r2], r2))
    a = gm_on() + [mark("gx"), walk_to(P2046[0], P2046[1], "a GM walks across the area trigger 2046 (RM5's premise)"), w(1.5)] + \
        list(GM_OFF) + back_out_acts() + mob_kills([40259], "room") + [w(3)] + ga
    gmx = Step("GMCross", "A GM crosses 2046 (nothing is sorted), then the Summoner 40259 of one room dies: its rune stays shut", a, [gc])
    ra0 = door_read(ROOM_RUNE[r1], "ra")
    a = go_spot("ub", STAGE[0], STAGE[1], STAGE[2], 6.0, "the corridor west of the trigger 2046") + cross_acts("cs") + [w(3)] + ra0
    cross = Step("Cross", "One walks across 2046 as a player: the rooms are sorted", a,
                 [door_check("ra", 0, "RM2 (premise): the first room's rune %d is at state 0 before its kills (`inst:797-819` / `rows:267-268`)" % ROOM_RUNE[r1], premise=True)])
    # r2 (bs-rooms 12:30:35.930 a, i2-20261107-122554): `UpdateAI` returns while the Summoner casts (ubrs_trash.cpp ~62), so his timers stop during the
    # 5 s summon and the 3 s Fireball. The wire: summon start a+0, hit 12:30:40.962 (a+5.0); Fireball start 12:30:47.879 (hit +6.9); Frost Nova
    # start 12:30:53.851 (Fireball hit 12:30:50.873 + 3.0); the second Fireball 12:30:56.844 (first start + 9.0); the second summon 12:31:01.880
    # (a+25.9). The windows are anchored on the previous cast, not on a+N; BH3's second is a+24..a+30 and the step holds to a+31.
    # r3 review: the summon is 15792 or 15794 (50/50), each a self-cast ("spell 1579x by 9818 hit on 9818"), so the anchor is the hit on
    # himself, whichever summon; Frost Nova is anchored on the Fireball's start (a resisted Fireball writes no "hit"): his timer runs 7 s
    # before it and 3 s after its 3 s cast, so the Nova comes at its start + 6 (r2: +5.97); the second Fireball at the first's start + 9 (r2:
    # +8.97), the window 8..11 for a lab tick.
    SUMHIT, FBST = "by 9818 hit on 9818", "start 12466 by 9818"
    w_ = [E(FBST, after="p", anchor=SUMHIT, plus=6, within=3, mn=1,
            quote="BH1: Fireball 12466 (`tra:39-43`, `tra:94-95` / `rows:246`, 981802) after the summon's cast (the timers stop while he casts): 6-9 s after its hit"),
          E(FBST, after="p", anchor=FBST, plus=8, within=3, mn=1,
            quote="BH1: and every 6 s of his timer, again 8-11 s after the first Fireball's start (the 3 s cast stops the timer too; r2: +8.97)"),
          E("start 15532 by 9818", after="p", anchor=FBST, plus=5, within=3, mn=1,
            quote="BH2: Frost Nova 15532 (`tra:104-105` / `rows:247`, 981803) after the first Fireball, 5-8 s after its start (r2: +5.97)"),
          tw(9818, 15794, 0, 4, "BH3: a summon at once (a Veteran 15794 or a Dreadweaver 15792; `tra:73-84` / `rows:245`, 981801, D8), in a..a+4",
             any_=["start 15792 by 9818"]),
          tw(9818, 15794, 24, 6, "BH3: and again 15 s after the first cast ends (r2: a+25.9), in a+24..a+30", any_=["start 15792 by 9818"]),
          # BH5 is not measured here (r2): Shield Charge 15749 has range index 95 (8-25 yd) and its timer starts at 0, then urand(8000, 14000) on
          # CAST_OK, so it never fires with the Veteran 0x9d3d in melee from 12:30:36.26 (the only 15749 came from a summoned 10681 before a).
          # One holds melee on the Summoner, so BH5 needs a One at 8-25 yd: not measurable by this card (SHEET rows 188-192).
          tw(9819, 14516, 4, 3, "BH7: Strike 14516 at 5 s of a Veteran's fight (`tra:133-137`, `tra:196-197` / `rows:251`, 981924), in its a+4..a+7")]
    # r201: the hop came with GM off (Cross ends a player): the room aggroed at the landing, 5 s before the mark p. The hop is a GM's now.
    room1 = pull_pre(gm_on() + hop(40251, "the first room's Summoner (40251)"), SUMN, 9818, 31, w_,
                     "The first room's Summoner is pulled by One's swing: Fireball, Frost Nova, the summons and the Veteran's Strike",
                     step="Room1", trash="rooms", drop=(9818, 9819), heal_at=(10, 20, 30))
    # r3 (i2-20261107-134258): h1..h1x (13:54:43.990-13:54:49.028) held no chat line, so the forbid on the chat could not be judged. The C++ did what BH9 says:
    # the push hp- 9819 1173/9771 (12 %) 13:54:45.156, then `start 14516` 45.639 and `melee by 9819 on player` 49.005, 51.014, 55.025, 57.028: no flee move, no
    # "attempts to run away". A GM `.gps` inside the window gives the chat its liveness line, and the Veteran's melee is the positive read.
    a = refocus(VETN) + heal() + rejoin(VETN) + hp_push(VETN, 12, "h1", "h1e") + [
        w(1), say(".gps", "FALLBACK, a GM read: the chat's liveness line in the flee window (the forbid on the chat needs a chat line inside it)"),
        w(5), mark("h1x")] + [MELEE_OFF]
    c = [E("hp- 9819 ", after="h1", before="h1x", mn=1, premise=True, quote="the push landed (a hit on a Veteran); otherwise cannot judge"),
         E("X: ", "chat", after="h1", before="h1x", mn=1, premise=True, quote="the chat has a line inside the flee window (the GM `.gps` reply); otherwise the forbid cannot be judged"),
         E("melee by 9819 on player", after="h1", before="h1x", mn=1, quote="BH9: the Veteran at 12 % stays in melee (no flee: `rows:10-12`, the script name wins over the base EventAI): `melee by 9819 on player` in h1..h1x"),
         F("attempts to run away in fear", "chat", after="h1", before="h1x",
           quote="BH9: the Veteran's base EventAI (981901-981904, flee at 15 %) never runs: no flee emote (Creature::DoFlee's \"attempts to run away in "
                 "fear!\") in h1..h1x")]
    flee = Step("Flee", "A Veteran is pushed to 12 %: he does not flee", a, c)
    a = mob_kills(ROOM_MOBS[r1] * 2, "room") + [w(3)] + door_read(ROOM_RUNE[r1], "rk")
    kills1 = Step("Kills1", "The first room is cleared: its rune toggles", a,
                  [door_check("rk", 1, "RM2: the first room's last sorted mob dead, its rune %d toggled to 1 (`inst:797-819`, `tra:56-60`, `tra:151-155` / `rows:267-268`, `rows:476-526`); "
                                       "BH4 / BH8 are read through it" % ROOM_RUNE[r1])])
    # r2 (i2-20261107-122554): One was GM off from Room1's `.gm off`, so each hop pulled its room; at 40254's hop the name pick `.die`d its neighbour
    # 45834 (12:32:12.022) and 40254 lived on, keeping rune 175198 lit (RM2), and RM3 followed. GM on for the kills, and a second pass over the spawns.
    a, c = gm_on(), []
    for r in ROOM_ORDER[1:6]:
        a += mob_kills(ROOM_MOBS[r], "room", again=True) + [w(3)]
        if r != r2:
            a += door_read(ROOM_RUNE[r], "rr%d" % r)
            c.append(door_check("rr%d" % r, 1, "RM2: the room %d cleared, its rune %d at state 1 3 s later (`inst:797-819` / `rows:476-526`)" % (r, ROOM_RUNE[r])))
    rooms26 = Step("Rooms2-6", "The next five rooms die to GM kills, a rune read per room", a, c)
    a = door_read(EMB_IN, "r6")
    six = Step("Six", "Six rooms of seven are cleared: Emberseer In stays shut", a,
               [door_check("r6", 1, "RM4: six of seven rooms cleared keep Emberseer In 175244 shut, state 1 (`inst:393-397` / `rows:476-526`)")])
    a = gm_on() + mob_kills(ROOM_MOBS[ROOM_ORDER[6]], "room", again=True) + [w(3)] + door_read(EMB_IN, "r7")
    room7 = Step("Room7", "The seventh room dies: Emberseer In opens", a,
                 [door_check("r7", 0, "RM3: the seventh room cleared, ROOM DONE: Emberseer In 175244 open, state 0, 3 s after the last kill (`inst:393-397` / `rows:476-526`)")])
    hd = ("Measures W2 (at a Summoner; W3 recorded), X1, RM1-RM5, BH1-BH4, BH7-BH9. The Setup carries the Seal, so the crossing opens the UBRS door as a side "
          "effect (UD1; the rooms stand behind it). RM5 is read as a GM crossing and the kill of room 175199's Summoner 40259, whose rune stays at 0. "
          "BH7 is read in the Summoner's fight (a summoned Veteran), BH6 is an E row. BH5 is not measured (r2: Shield Charge needs 8-25 yd and a melee One "
          "is never there). The Summoner's timers stop while he casts, so the windows follow his casts.")
    add("bs-rooms", "_events", "Blackrock Spire: the seven rooms -- sorting, runes, the Summoner and the Veteran (RM1-RM5, BH1-BH9)",
        finish(setup, [gmx, cross, room1, flee, kills1, rooms26, six, room7]), 600 + clear_est("rooms"), "both", [hd], trash_why=trash_why("rooms"))


# ---------------------------------------------------------------- bs-ubrs-door
def card_ubrs_door():
    setup = bs_setup("Setup: a new Blackrock Spire instance, the trash clear around the trigger 2046 (SHEET 5.1), the world proof (W2 at a Summoner)",
                     "door", None, None, proof=SUM,
                     mid=go_spot("ua", STAGE[0], STAGE[1], STAGE[2], 6.0, "the corridor west of the trigger 2046"))
    a = seal_count("n") + cross_acts("n0") + [w(13)] + door_read(UBRS_DOOR, "d0")
    noseal = Step("NoSeal", "One crosses 2046 without the Seal: the door stays shut", a,
                  [E("seal=0", "lua", after="n", before="ne", mn=1, premise=True, quote="One holds no Seal of Ascension (a bag scan) before the crossing; otherwise UD3 cannot be judged"),
                   door_check("d0", 1, "UD3: no Seal 12344, nothing opens: the door 164725 at state 1 14 s after the crossing (`inst:925` / 229404 false, `rows:83`)")])
    sa, sc = seal_item()
    a = back_out_acts() + sa + gm_on() + [mark("g1"), walk_to(P2046[0], P2046[1], "a GM with the Seal walks across 2046"), w(1.5),
                                          walk_to(116.0, -319.1, "on toward the door"), w(13)] + door_read(UBRS_DOOR, "d1")
    gmseal = Step("GMSeal", "A GM with the Seal crosses 2046: the door stays shut", a,
                  sc + [door_check("d1", 1, "UD4: a GM with the Seal opens nothing: the door 164725 at state 1 14 s after the crossing (`inst:920` / flags 0x2, `rows:817-821`)")])
    # r201: GMSeal ended with `.gm off`, so its back-out crossed 2046 as a player with the Seal and lit the braziers 3 s before trtU; the
    # timed reads then missed them. GMSeal stays a GM now, and UD2 is read on the wire's state changes (`go~ <entry> state 1 -> 0`,
    # r201: the pairs 175528/9, 175530/1, 175532/3 3.0 s apart, the door 164725 9.1 s after the first pair).
    first = "go~ 175528 state 1 -> 0"
    a = back_out_acts() + [stamp("trtU")] + cross_acts("us") + [hold_until("trtU", 18)] + door_read(UBRS_DOOR, "do")
    c = [E(first, after="us", within=8, mn=1, quote="UD2: braziers 1-2 lit (175528, 175529) about 2 s after a crossing with the Seal (`inst:453-457`, `inst:711-744` / `rows:527-536`)"),
         T(first, "go~ 175529 state 1 -> 0", 0, 1, "UD2: and its pair 175529 with it", since="us"),
         T(first, "go~ 175530 state 1 -> 0", 2, 2, "UD2: braziers 3-4 (175530) 3 s later, in b+2..b+4", since="us"),
         T(first, "go~ 175532 state 1 -> 0", 5, 2, "UD2: braziers 5-6 (175532) 6 s after the first, in b+5..b+7", since="us"),
         T(first, "go~ 164725 state 1 -> 0", 8, 2, "UD2: the door 164725 opens 9 s after the first pair (11 s after the crossing), in b+8..b+10", since="us"),
         F("go~ 164725 state 1 -> 0", after="us", anchor=first, plus=0, within=7.5, quote="UD2: and not before b+7.5 (the door waits for the braziers)"),
         door_check("do", 0, "UD1 / UD2: and open at trtU+18 (`inst:925-933`: an alive non-GM player with the Seal; `rows:817-821`, 2290017 under 229404)")]
    seal = Step("Seal", "One with the Seal crosses 2046: braziers at 2, 5, 8 s, the door at 11 s", a, c)
    a = [walk_to(P_THROUGH[0], P_THROUGH[1], "through the open door"), w(2)] + gps_self("th")
    through = Step("Through", "One walks through the open door", a, [E("X: 13", "chat", after="th", within=4, mn=1, quote="X2: One stands east of the door (x 130-139) after the walk")])
    a = back_out_acts() + door_read(BRAZ[0][0], "a0") + cross_acts("ag") + [w(12)] + door_read(BRAZ[0][0], "a1") + door_read(UBRS_DOOR, "a2")
    again = Step("Again", "One crosses 2046 again: nothing changes", a,
                 [door_check("a0", 0, "UD5 (premise): the braziers are lit before the second crossing", premise=True),
                  door_check("a1", 0, "UD5: a second crossing after DONE changes no brazier (still state 0 12 s later; `inst:928` / 229404)"),
                  door_check("a2", 0, "UD5: and the door stays open")])
    hd = ("Measures W2 (at a Summoner; W3 recorded), X1, UD1-UD5, X2. UD2 is read on the wire's GO state changes, anchored on the first pair "
          "(`go~ 175528 state 1 -> 0`, b): the next pairs at b+3 and b+6, the door at b+9 (r201's spacing; SHEET UD2's 2, 5, 8, 11 s after the "
          "crossing). The GM crossing (GMSeal) and its back-out stay GM: no player crossing with the Seal before the stamp. The initial state of a brazier is "
          "read as 1 (lit = 0).")
    add("bs-ubrs-door", "_events", "Blackrock Spire: the UBRS door -- Seal, GM, braziers, the door (UD1-UD5, X2)",
        finish(setup, [noseal, gmseal, seal, through, again]), 240 + clear_est("door"), "both", [hd], trash_why=trash_why("door"))


# ---------------------------------------------------------------- bs-emberseer
def emb_setup_post():
    a, c = bots_in()
    return a + [say(".go object %d" % ALTAR, "FALLBACK, setup: the altar (the clicks are played)"), w(4),
                say(".summon Two", "FALLBACK, setup: Two to the altar"), w(3), say(".summon Three", "FALLBACK, setup: Three to the altar"), w(4)], c


def card_emberseer():
    pa, pc = emb_setup_post()
    inc = SPAWN[INCARC[0]]
    pr_a = hop(INCARC[0], "an Incarcerator's spawn (%d), where W2 is read" % INCARC[0])
    ba, bc = proof_unit(INC_N, 10316, cls("npc_geolier_main_noireAI"))
    setup = bs_setup("Setup: a new Blackrock Spire instance, the UBRS door, the rooms (Emberseer In), the trash clear in his hall, the world proof (W2 at an Incarcerator), "
                     "the party at the altar", "emb", None, None, door=True, rooms=True, two_off=True, mid=pr_a + ba, mid_chk=bc, post=pa, post_chk=pc)
    # Caged he carries UNIT_FLAG_NOT_SELECTABLE (`emb:221` / 33555200 `rows:351`); only a GM selects him (Object.cpp strips the flag
    # for a GM), so the aura read is a GM's; then One, a player, tries his own pick and a swing at him at his spawn.
    a = [say(".go creature %d" % EMBERSEER, "FALLBACK, setup: Emberseer's spawn (the hall's door is open)"), w(4), mark("c0")] + \
        gm_on() + [pick_alive(EMB_N), say(".list auras", "FALLBACK, a GM read: the cage aura on Emberseer (only a GM selects him caged)"), w(3)] + \
        list(GM_OFF) + [lua("ClearTarget() TargetByName('%s', true) return 'emb pick=' .. tostring(UnitName('target'))" % esc(EMB_N),
                            "One's own pick of the caged Emberseer, as a player"), w(1),
                        lua("return trtswing()", "the swing: AttackTarget() at whatever the pick holds"), w(6), mark("ce")]
    cage = Step("Cage", "Emberseer stands caged: a player can neither select nor pull him", a,
                [E("15281", "chat", after="c0", before="ce", mn=1, quote="EM1: the cage aura 15281 is on Emberseer from the reset (`emb:88-106`, `emb:385-393` / `rows:262`, 1031603, 2290079 `rows:793`)"),
                 F("emb pick=%s" % EMB_N, "lua", after="c0", before="ce", quote="EM2: caged he is not selectable by a player (`emb:221` / flags 33555200 `rows:351`): One's own pick finds nothing"),
                 F(att(9816), after="c0", before="ce", quote="EM2: caged he cannot be attacked or pulled: no `attack start by 9816` in c0..c0+8 (`emb:216-232` / `rows:252-253`)")])
    altar = [say(".go object %d" % ALTAR, "FALLBACK, setup: back to the altar"), w(3), say(".summon Two", "FALLBACK"), w(3), say(".summon Three", "FALLBACK"), w(3)] + \
        list(GM_OFF) + [SELF_PICK, say(".combatstop Two", "FALLBACK"), w(1), say(".combatstop Three", "FALLBACK"), w(1), stamp("trtS"), mark("alt"),
                        click_object(ALTAR, "One uses the altar (a cast of 16533)"), say(".bot command Two u go", "FALLBACK: a bot uses the altar by a whisper through `.bot command`"), w(1),
                        say(".bot command Three u go", "FALLBACK: the third user"), w(8)]
    a = altar + [mark("alte")] + heal() + [hold_until("trtS", 14)] + heal() + [hold_until("trtS", 30)] + heal() + [hold_until("trtS", 44), mark("ade")]
    altar_s = Step("Altar", "Three users use the altar: the Incarcerators attack, fight 44 s, Encage and Strike", a,
                   [E("target 10316 -> player", after="alt", within=25, mn=1,
                      quote="EM3: three users, 16533, and the Incarcerators stop channelling and attack a random user (`emb:141-164`, event 4884 / 2290004 `rows:801-809`)"),
                    F("seen 9816 hp", after="alt", before="alte", quote="EM17: event 4884's base row (a second Emberseer at his place) never ran: no second `seen 9816` after the altar "
                                                                         "(`rows:18-19`, D11)"),
                    E("start 16045 by 10316", after="alt", before="ade", mn=1, quote="EM5: Encage 16045 within 5-40 s of the altar (`emb:353-358`, `emb:399-411` / `rows:263`, 1031611), in s..s+44"),
                 E("start 15580 by 10316", after="alt", before="ade", mn=1, quote="EM6: Strike 15580 within 2-12.1 s (`emb:413-419` / `rows:264`, 1031612)")])
    # r212 (bs-emberseer i3-20261107-143219, EM7): the pushed add's victim was out of reach, the core's unreachable rule froze its UpdateAI until it switched
    # victim, and it fled 2 s after h1x. The push takes an Incarcerator that fights One (his target is the player), under the melee hold.
    # Opus review (r212 round 2): at s3 every Incarcerator fought a bot in i2-20261107-143216 (all seven `target 10316 -> player-31` at 14:42:32.4) and
    # in i3 (player-21 / player-22), so a pick that only waits for an add on One gives up. The pick prefers one on One for 4 s, else takes any living
    # one; then One's GM hit (spell form) to 45 % makes One its top threat (`.damage` -> DealDamage adds the threat), the melee hold keeps One in its
    # reach (no unreachable freeze), and the read right before the push says whose target it is: an add still on a bot is "cannot judge", never red.
    # (The builder's premise window pk..h1 was the push's own first tick, about 0 s: it could never hold.)
    on_one = until("if UnitName('target') == '%s' and not UnitIsDead('target') and UnitIsUnit('targettarget', 'player') then return true end TargetNearestEnemy() return false" % esc(INC_N),
                   every=0.5, mx=8, c="the pushed add is preferably one that fights One already (his target is the player)")
    # r254 (bs-emberseer C++ w2-20261108-110425, `Claude outputs/bs-r254-20261108.md` 2b): One was in the adds' Encage 16045 at the read (`aura+ player
    # 16045` 11:31:23.294, from the random-attacker cast `emb:432-442` / 1031611 `rows:272`): an encaged player is dropped as every add's victim, so the
    # pushed add fought Two at pk. One now waits out the cage before the pick (its debuff icon: Ability_ThunderBolt, SpellIcon 25 of 16045 in the
    # client's Spell.dbc), and a FALLBACK `.unaura 16045` frees him if it still holds after 30 s (player setup: the cage on One is not what Flee
    # measures). And the 24 s push killed four Incarcerators: each death let hp_push re-pick the nearest one by name, the melee hold followed
    # the selection, and the next sized hit used the last add's efficiency. Both pushes are pinned now (hp_push `pin`): the hold and the hits stay
    # on the add that on_one / pick_alive chose; a lost add ends the push with no hit, and the read says so.
    # r263 (w2-20261108-124215, 12:51:00.317-.367): the cage came back after the 45 % push. 0xd5a, the pinned add, cast 16045 on One and at once all
    # seven adds left him (`attack start by 10316 on player-64/-65`: the core drops a victim under a damage-breakable stun while another target is
    # free), so the read at pk (12:51:02.916) said `victim=other cage=1`. Encage is the adds' own rhythm (`emb:399-411`, every add 20-40 s at a random
    # attacker), not a fault of the pick. r263 follow-up (the reviewer): the premise is "the add fights a user in reach", not "fights One": a bot counts
    # (while One is caged the adds fight Two / Three), since the unreachable rule cannot freeze an add's AI while it fights a user. The read waits
    # (0.25 s ticks, up to 10 s) for the pinned add alive with a living player as its target, and pk is set there; the read names who.
    enc = ("local c = false for i = 1, 16 do local t = UnitDebuff('player', i) if t and string.find(string.lower(t), 'thunderbolt') then c = true end end ")
    incn = esc(INC_N)
    fu = ("UnitName('target') == '%s' and not UnitIsDead('target') and UnitExists('targettarget') and UnitIsPlayer('targettarget') "
          "and not UnitIsDead('targettarget')" % incn)
    a = [until(enc + "return not c", every=0.5, mx=60,
               c="One waits out the adds' Encage 16045 on him, up to 30 s (an encaged player is no add's victim, r254)"),
         lua(enc + "if c then TargetUnit('player') SendChatMessage('.unaura 16045', 'SAY') return 'cage unaura' end return 'cage free'",
             "FALLBACK, player setup: One still encaged after 30 s, his Encage goes by `.unaura 16045` (said only then)"), w(1)] + \
        heal() + [on_one, pick_alive(INC_N, every=0.5, mx=16), FACE, MELEE_ON] + hp_push(INC_N, 45, "t1", "t1e", pin=True) + [w(3),
        until("if %s then return true end return false" % fu, every=0.25, mx=40, mk="pk",
              c="One waits, up to 10 s, until the pinned add fights a user (One, or a bot while One is caged: r263); pk falls on that tick, a "
                "wait that runs out leaves it unset: cannot judge"),
        lua(enc + "return 'inc victim=' .. ((%s) and 'user' or 'none') .. ' who=' .. tostring(UnitName('targettarget')) "
                   ".. ' cage=' .. (c and 1 or 0) .. ' push=' .. tostring(trtPX)" % fu,
            "the read before the push: the selected Incarcerator fights a user (in reach, so its AI runs) and whom; One's cage and how the "
            "pinned push ended, recorded"), w(0.5)] + push_window(INC_N, 12, 1, wait=3.5, pin=True) + [
        lua("return 'push2 ' .. tostring(trtPX)", "how the pinned push to 12 % ended: under is the same add under 13 %"), w(0.3), mark("h1r"),
        MELEE_OFF]
    # EMc (r215 w1-20261107-161142): pk, the read and h1 shared one millisecond -- a lua line is stamped after its eval, a mark with the tick's
    # frame time (REVIEW-so-r246) -- so the premise window pk..h1 held nothing; the 0.5 s puts h1 in a later tick, after the read's line.
    flee = Step("Flee", "One Incarcerator is pushed to 12 %: he flees", a,
                [E("hp- 10316 ", after="h1", before="h1x", mn=1, premise=True, quote="the push landed (a hit on an Incarcerator); otherwise cannot judge"),
                 E("inc victim=user", "lua", after="pk", before="h1", mn=1, premise=True,
                   quote="the pushed Incarcerator fights a user in reach right before the push (One, or a bot while One is caged), so the core's "
                         "unreachable rule cannot freeze its AI; otherwise cannot judge. EM7 (the flee below 15 %) does not depend on whose victim it is"),
                 E("push2 under", "lua", after="h1x", before="h1r", mn=1, premise=True,
                   quote="the pinned push to 12 % ended on the same add under 13 % (not lost to a death or another unit, r254); otherwise cannot judge"),
                 E("attempts to run away in fear", "chat", after="h1", before="h1x", mn=1,
                   quote="EM7: below 15 % the Incarcerator flees (`emb:421-425` / 1031613, <= 14 %, `rows:265`, D14): Creature::DoFlee's emote \"attempts to run "
                         "away in fear!\" in h1..h1x (r201: 11:16:30.480)")])
    bots = bots_in
    # r201: the cage came back 0.8 s after `.gm on` (11:16:37.826), before the mark e0 that followed the GM's wait: the mark is first now.
    # r212 (bs-emberseer i2-20261107-143216, 14:42:40.709): the Two bot attacked the fleeing Incarcerator again 0.09 s after `.combatstop`, so there was no
    # wipe (no FAIL, no recage). A real wipe: both bots `.die` (gated on the pick; Altar2 revives them), then the stop; `e1` opens the premise window.
    # Opus review (r212 round 2): a `.gps` barrier after Two's `.die`: a stalled chat command would otherwise run after the next pick (Three twice, Two alive).
    a = [stamp("trtE"), mark("e0")] + gm_on() + [pick_two(), w(0.5), say_if_two(".die", "FALLBACK: Two dies (a real wipe: a bot does not re-engage after a `.combatstop`; Altar2 revives him)")] + \
        barrier("e0b") + [until("if UnitName('target') ~= 'Three' then TargetByName('Three', true) return false end return true", every=0.5, mx=8), w(0.5),
                                                  lua("if UnitName('target') == 'Three' then SendChatMessage('.die', 'SAY') return 'three died' end return 'three not picked'", "FALLBACK: Three dies (a real wipe)"), w(1),
                                                  say(".combatstop Two", "FALLBACK: the bots leave the fight"), w(1), say(".combatstop Three", "FALLBACK"), mark("e1"), w(27), mark("e0x")]
    wipe_a = Step("WipeAdds", "A wipe while the Incarcerators fight (GM on): they must come home and the cage return (EM15; BS2 item 3 fixed)", a,
                  [F("attack start by player-", after="e1", before="e0x", premise=True, quote="no bot attacks an Incarcerator again after the wipe (r212: Two re-engaged 0.09 s after `.combatstop`); otherwise cannot judge"),
                   E("start 15281 by 10316", after="e0", before="e0x", mn=1,
                     quote="EM15: after a wipe in the add phase an Incarcerator channels 15281 again by e0+30 (rows `1031604`, B123, `rows:34`, `rows:293`); on C++ the "
                           "fixed module (BS2 item 3: the wipe sets FAIL and cages again); red only on a C++ world without BS2 (1181dev 830e5344d: "
                           "`emb:385-393` stuck in SPECIAL, no evade, the altar dead -- D10)")])
    # r2 (bs-emberseer 12:35:26 / 12:36:40, i2-20261107-122554): Three died in the first add fight and was revived only 1 s before its `u go`; the
    # altar fires on the third unique user and a dead or moved user is removed from the set (Spell.cpp:3780-3790), so the third use never counted.
    # Both bots are revived, summoned to the altar, out of combat and healed, and the click waits for a read that no party member is dead and
    # both stand near (CheckInteractDistance 3, about 10 yd: the altar is at One's spot).
    # EMc (r215): the Flee hold followed the fleeing add and the click came from 19 yd; One is put back at the altar first, before the summons
    # bring the bots to him.
    a = [mark("rv"), say(".go object %d" % ALTAR, "FALLBACK: One back at the altar (the Flee hold followed the fleeing add, 19 yd off in r215)"), w(2),
         say(".revive Two", "FALLBACK: Two alive (a dead user does not count for the altar)"), w(1), say(".revive Three", "FALLBACK: Three alive"), w(2),
         say(".summon Two", "FALLBACK: Two to the altar"), w(3), say(".summon Three", "FALLBACK: Three to the altar"), w(3),
         say(".combatstop Two", "FALLBACK"), w(1), say(".combatstop Three", "FALLBACK"), w(1)] + heal_two() + heal_three() + [
        lua("local d, f = 0, 0 for i = 1, 2 do local u = 'party' .. i if UnitIsDeadOrGhost(u) then d = d + 1 end if not CheckInteractDistance(u, 3) then f = f + 1 end end "
            "return 'party dead=' .. d .. ' far=' .. f", "the party read before the click: no member dead, both near"), w(0.5), mark("rve")] +         list(GM_OFF) + [stamp("trtS"), mark("alt2"), click_object(ALTAR, "One uses the altar again"), say(".bot command Two u go", "FALLBACK"), w(1),
                        say(".bot command Three u go", "FALLBACK"), w(10), mark("alt2e")]
    altar2 = Step("Altar2", "The altar again: the Incarcerators attack again (EM15's follow-up)", a,
                  [E("party dead=0 far=0", "lua", after="rv", before="rve", mn=1, premise=True,
                     quote="both bots are alive and near the altar before the click (the third use needs a living user); otherwise cannot judge"),
                   E("target 10316 -> player", after="alt2", within=20, mn=1,
                     quote="EM3 again (EM15): the altar is usable after the wipe (BS2 item 3 fixed); red only on a C++ world without BS2 (1181dev "
                           "830e5344d, D10: the altar stays dead)"),
                   # r254 review C3: with Liberation's lb0..la this covers the add phase from the adds' attack to the aoe.
                   F("start 15281 by 10316", after="alt2", anchor="attack start by 10316 on ", plus=0.5, before="alt2e", premise=True,
                     quote="no Incarcerator re-channels the cage 15281 after the adds' attack (the add phase did not reset: FAIL, `emb:255-268`) up to "
                           "the Liberation; otherwise its EM8 cannot be judged")])
    # r3 (i2-20261107-134258, 13:54:37.161 the 16047 line): the three Timers clauses take `since="l"`, so the judge gave their windows to the step that holds `l`
    # (Liberation, which ended at l+11.4); EM12's l+13..l+16 (Pyroblast `start 20228 by 9816` 13:54:51.231 = +14.07 s, as `emb:304-311` says) fell outside it.
    # Liberation and Timers are one step now; the hold to trtL+22 ends the actions. `l0` (13:54:37.390) is after the 16047 line, so it is no anchor.
    # r254 (w2-20261108-110425, bs-r254 2a): `.gm on` takes One off every threat list; an add that has only One on it evades, the first one home sets
    # FAIL (`emb:385-391`) and the aoe then meets seven immune adds. `.go creature` and `.aoedamage` need the account's GM level, not GM mode
    # (`Chat.cpp:972`, `Commands.cpp:2954-2983`), so the kill comes with GM off and `.gm on` (for the timers and WipeBoss) after the 16047 line.
    a = [mark("lb0"), say(".go creature %d" % EMBERSEER, "FALLBACK: to Emberseer's spawn"), w(4), mark("l"), *aoe(35, "FALLBACK: `.aoedamage` kills the ring of Incarcerators in one go (a18p2's way)"),
         mark("la"), wait_for("wire", "spell 16047 by 9816", 12, after="l"), stamp("trtL"), mark("l0"), say(".gm on", "FALLBACK, player setup: GM after the liberation, for the timers' hold and WipeBoss"),
         w(3), mark("l1")]
    lib_c = [F("start 15281 by 10316", after="lb0", before="la", premise=True,
               quote="no Incarcerator re-channels the cage 15281 (the add phase did not reset: FAIL, `emb:255-268`) up to the aoe; otherwise cannot judge"),
             E("spell 16047 by 9816", after="l", within=12, mn=1, quote="EM8: the last Incarcerator dead, 16047 (`emb:166-200`, `emb:318-332` / 1031614 under 229101, 2290006 "
                                                                         "`rows:460-472`; a triggered cast: no start line, the wire's `spell 16047 by 9816 hit on`)"),
                E("Thank you for freeing me", "chat", after="l", within=12, mn=1, mx=1, quote="EM8: and his say (once)"),
                E(att(9816), after="l", within=12, mn=1, quote="EM8: and he attacks the players within 50 yd (`attack start by 9816`)")]
    w_ = [T("spell 16047 by 9816", "start 23462 by 9816", 5, 3, "EM10: Fire Nova 23462 at 6 s (`emb:203-214`, `emb:286-292` / `rows:257`, 981611), in l+5..l+8", since="l"),
          T("spell 16047 by 9816", "start 23341 by 9816", 2, 3, "EM11: Flame Buffet 23341 at 3 s (`emb:295-301` / `rows:258`, 981612), in l+2..l+5", since="l"),
          T("spell 16047 by 9816", "start 20228 by 9816", 13, 3, "EM12: Pyroblast 20228 at 14 s at a random player (`emb:304-311` / `rows:259`, 981613), in l+13..l+16", since="l")]
    a += [hold_until("trtL", 22), mark("tm")]
    lib = Step("Liberation", "The last Incarcerator dies: Emberseer is freed; he fights 22 s: Fire Nova, Flame Buffet, Pyroblast", a, lib_c + w_)
    a = [mark("e"), say(".bot remove Two", "FALLBACK: the bots log out, nothing is left to fight"), w(2), say(".bot remove Three", "FALLBACK"), w(4), mark("e20"), w(20), mark("e25"),
         pick_alive(EMB_N), say(".list auras", "FALLBACK, a GM read: the cage aura on Emberseer"), w(3), mark("e30")]
    wipeb = Step("WipeBoss", "A wipe after the liberation (GM on, the bots out): FAIL, the Incarcerators back, the cage again", a,
                 # r3 (i2-20261107-134258): the seven Incarcerators were dead at e (the Liberation aoe); `RespawnAddWarlocks` (`emb:76-86`) calls `Respawn()` on them in place, on the
                  # same guids, and One saw their corpses, so there is no new `seen`: the wire has `hp+ 10316 8142/8142 (+8142)` x7 at e+3.7 (13:55:03.132).
                  [E("hp+ 10316 ", any_=["seen 10316 hp"], after="e", before="e25", mn=7, per_unit=True, quote="EM14: a wipe after the liberation: FAIL, seven Incarcerators back (respawned in place: `hp+ 10316` on the dead guids) by e+25 (`emb:76-86`, `emb:246-254` / 981605 `rows:254`)"),
                  E("15281", "chat", after="e25", before="e30", mn=1, quote="EM14: and the cage aura again at e+25 (2290079 `rows:793`)")])
    ba, bc = bots_in("1")
    a = ba + [say(".go object %d" % ALTAR, "FALLBACK: back to the altar"), w(3), say(".summon Two", "FALLBACK"), w(3), say(".summon Three", "FALLBACK"), w(3)] + list(GM_OFF) + [
        mark("alt3"), click_object(ALTAR, "One uses the altar again"), say(".bot command Two u go", "FALLBACK"), w(1), say(".bot command Three u go", "FALLBACK"), w(8),
        say(".go creature %d" % EMBERSEER, "FALLBACK"), w(4), mark("l3"), *aoe(35), mark("l3a"), wait_for("wire", "spell 16047 by 9816", 12, after="l3"),
        say(".gm on", "FALLBACK, player setup: GM after the liberation, for the gated kill"), w(1), mark("l3e")]
    # r254 (w2 2a): the `.gm on` 2.8 s after the adds' attack left two adds threat-less; they went home, FAIL, and the aoe met immune adds. GM now comes after
    # the 16047 line (as in Liberation), and a premise reads that no add re-channelled 15281 from the adds' attack to the aoe.
    again = Step("Again", "The altar, the adds and the liberation once more", a,
                 bc + [E("target 10316 -> player", after="alt3", within=25, mn=1, quote="EM3 / EM14: after the FAIL the altar is usable again"),
                       F("start 15281 by 10316", after="alt3", anchor="attack start by 10316 on ", plus=0.5, before="l3a", premise=True,
                         quote="no Incarcerator re-channels the cage 15281 from the adds' attack to the aoe (the add phase did not reset: FAIL, `emb:255-268`); otherwise cannot judge"),
                       E("spell 16047 by 9816", after="l3", within=12, mn=1, quote="EM8: and the liberation comes again")])
    a = list(door_read(EMB_OUT, "o0")) + boss_kill(EMB_N, 9816, hold=4, die=True) + [w(1)] + door_read(EMB_OUT, "o1")
    death = Step("Death", "Emberseer dies to a gated GM kill: Done, Emberseer Out opens", a,
                 [door_check("o0", 1, "EM13 (premise): Emberseer Out 175153 shut before his death (`inst:398-414`)", premise=True),
                  E("hp- 9816 0/", after="d", before="de", mn=1, premise=True, quote="the gated GM kill landed (FALLBACK); otherwise cannot judge"),
                  door_check("o1", 0, "EM13: his death sets DONE and Emberseer Out 175153 opens, state 0 at d+3 (`emb:240-244`, `inst:398-414` / 981604 `rows:256`)")])
    hd = ("Measures W2 (at an Incarcerator; W3 recorded), X1, EM1-EM3, EM5-EM8, EM10-EM15, EM17. The party is One, Two and Three (the altar needs three users; "
          "`.bot command <bot> u go`, the proven way of a18p2). No expected red on the BS2 module: EM15 and its follow-up (Altar2) expect BS2 item 3's fix (a "
          "wipe in the add phase sets FAIL and cages him again, as the rows' B123); they are red only on a C++ world without BS2 (1181dev 830e5344d, D10). "
          "Caged he is not selectable but by a GM: the Cage's aura read is a GM's. The liberation is a FALLBACK `.aoedamage 9000 35` (it hits the ring only "
          "in the add phase: before the altar the Incarcerators are immune to a player, 768). Every window is anchored at its own mark; the bot choreography is unverified in this lab (SHEET 7). "
          "r254: the liberations kill with GM off (`.gm on` after the 16047 line; a premise reads no 15281 re-channel before the aoe), and Flee waits One out "
          "of the Encage (a marked FALLBACK `.unaura 16045` if it holds) and pins the push to one Incarcerator.")
    add("bs-emberseer", "Emberseer", "Blackrock Spire: Pyroguard Emberseer -- cage, altar, adds, liberation, timers, wipes (EM1-EM17)",
        finish(setup, [cage, altar_s, flee, wipe_a, altar2, lib, wipeb, again, death]), 900 + clear_est("emb"), "both", [hd],
        trash_why=trash_why("emb"), companion=["Two", "Three"])
    c = CARDS[-1]
    c.timeout = 1500


# ---------------------------------------------------------------- the stadium
def stad_setup(text):
    # r2 (bs-stadium 12:30:33.875, bs-stadium-fail 12:43:16.007, i2-20261107-122554 / -123828): the `.aoedamage 9000 35` that stood here left the
    # Veteran 9819 0x9e0a alive at 1072/10072; Unit::DealDamage started One's melee on that survivor, out of reach, and the judge failed the
    # Setup on `swing refused: range`. It is gone: the GM kill below takes Emberseer and the hops cleared the hall (bs-r2-cpp-20261107.md,
    # "General rule": an aoe in a fight step must kill everything in its radius, or not be there).
    emb = [say(".go creature %d" % EMBERSEER, "FALLBACK, setup: Emberseer's spawn (Emberseer In is open)"), w(4), mark("ek0")] + \
          kill_named(EMB_N, 9816, 1, die=True) + [w(3)] + door_read(EMB_OUT, "eo")
    ec = [door_check("eo", 0, "(premise) Emberseer dead by the Setup's GM kill, Emberseer Out 175153 open (`emb:240-244`); otherwise the stadium cannot be reached", premise=True)]
    return bs_setup(text, "stad", None, None, door=True, rooms=True, proof=VET, pre=[], pre_chk=[], mid=emb + go_spot("sd", STAD_STAGE[0], STAD_STAGE[1], STAD_STAGE[2], 8.0, "the floor north of the trigger 2026"),
                    mid_chk=ec)


LINE1, LINE2, LINE3 = "meddlesome insects", "Let not even a drop of their blood remain", "With pleasure"
# r201 (bs-stadium, bs-stadium-fail): the stage 30 yd south of 2026 (153.76 -449.83 110.47) is over the arena: the hop fell, the walk
# north was cut ("the player is gone") and the undermap rule (MovementHandler.cpp:1140-1170) put One on map 0. The stage is the floor
# north of the trigger where the Rage Talon stand (41780 / 41781 / 41783 at z 122.06, cleared): 27 yd from the centre, outside its 20 yd.
STAD_STAGE = (153.8, -396.0, 122.6)


def stad_in(tag, c):
    """The player's way into 2026 from the stage: the walk to its centre; if One is not inside (15 yd, 3D) the FALLBACK hop onto the
    centre as a player (a18i3's proven way: a player's teleport into 2026 fires it too)."""
    return go_to(tag, P_STAD[0], P_STAD[1], ".go xyz %g %g %g 229" % P_STAD, 15.0, c, z=P_STAD[2])
WAVE_NAMES = ("Chromatic Whelp", "Chromatic Dragonspawn", "Blackhand Dragon Handler")


def wave_reads(n, spec_n, p, pe):
    """ST5 and ST7 of wave `n`: the window opens at the mark `p` set before the wave and ends at `pe`. r3: the door 175185 opens with EVERY wave
    (1 -> 0 at the wave) and shuts 10.3-10.8 s later (0 -> 1; wire 13:56:42.391 / 13:56:53.132, 13:57:42.818 / 13:57:53.103, ... 14:02:45.595 / 14:02:56.099):
    `DoSendNextStadiumWave` uses the door with no restore time (`inst:658`), the GO's autoclose shuts it."""
    wh, dr, hn = spec_n
    c = [E("seen 10442 hp", after=p, before=pe, mn=wh, per_unit=True, quote="ST5: wave %d: %d whelps 10442 (`inst:129-138`, `inst:628-692` / `rows:564-735`)" % (n, wh)),
         E("seen 10447 hp", after=p, before=pe, mn=dr, per_unit=True, quote="ST5: and %d dragonspawn 10447" % dr)]
    if hn:
        c.append(E("seen 10742 hp", after=p, before=pe, mn=hn, per_unit=True, quote="ST5: and %d handler 10742" % hn))
    c.append(E("go~ 175185 state 1 -> 0", after=p, before=pe, mn=1, quote="ST7: the combat door 175185 opens with wave %d (`inst:658` / `rows:564-735`): state 1 -> 0 at the wave" % n))
    c.append(E("go~ 175185 state 0 -> 1", after=p, anchor="go~ 175185 state 1 -> 0", plus=9, within=3, mn=1, quote="ST7: and shuts 10-11 s later (the GO's autoclose), in the opening +9..+12"))
    return c


def card_stadium():
    setup = stad_setup("Setup: a new Blackrock Spire instance, the UBRS door, the rooms, Emberseer dead (Emberseer Out open), the trash clear, the world proof (W2 at a Veteran)")
    # The dialogue (`inst:140-153`): the trigger starts at INTRO_1 5635 (said at once), INTRO_2 5640 7 s later, the handler step 5 s
    # after it (the 12 spectators summoned, the wave timer 1 s); Rend's "With pleasure..." (5722) is no intro line: it comes after
    # the seventh wave, 3 s after LOSE1 5709.
    a = list(GM_OFF) + door_read(GYTH_COMBAT, "dd0") + [mark("s")] + stad_in("i", "the area trigger 2026") + [
                                                       wait_for("chat", LINE1, 30, after="s"), wait_for("chat", LINE2, 20, after="s"), mark("n2"),
                                                       mark("p1"), wait_for("wire", "seen 9819 hp", 12, after="n2"), mark("ns")]
    # r3 (i2-20261107-134258): wave 1 came 13:56:42.324, 1 s after the spectators (`inst:567`), inside In (held to 13:56:57.99 by ST1's within=30), 15.7 s
    # before the old w1; and every later `wN` was set by the wait_for on the wave's own `seen` line, 0.03-0.17 s after it, so `after="wN"` never held a
    # `seen` line (a `seen` is sent once per unit). The windows open at a mark set before the wave (`pN`); wave 1's reads are in In.
    # BS1 r4 review: p1 is set with n2 (LINE2), not after the spectators' wait: wave 1 came 0.99 s after the spectators' `seen` (41.337 / 42.324) and the
    # wait's mark lands up to 0.17 s late, so `ns` left 0.8 s; no wave unit can come before LINE2 + 5 s (the handler step), so n2 holds every world's order.
    a += [wait_for("wire", "seen 10442 hp", 20, after="p1", mark="w1"), stamp("trtW"), w(5), mark("p1e"), w(9)]
    c = [E(LINE1, "chat", after="s", within=30, mn=1, mx=1, quote="ST1: an alive non-GM player in 2026: Nefarius's first line 5635 at once (`inst:934-950`, `inst:418-449` / 2026 -> 2290061 under 229416, `rows:829-833`), once"),
         # r2 (i2-20261107-122554 12:31:03.909 LINE1, 12:31:10.976 LINE2): LINE2 came 7.07 s after LINE1, before the old mark n1 (set after the walk
         # and the .gps), so `wait_for(LINE2, after n1)` never saw it and the run aborted. The wait and ST2 count from s; ST2 is anchored on LINE1.
         E(LINE2, "chat", after="s", anchor=LINE1, anchor_log="chat", plus=6, within=4, mn=1, mx=1, quote="ST2: Nefarius's second line 5640, 7 s after the first (`inst:140-153`, `inst:562-616` / `rows:564-735`), once in LINE1+6..LINE1+10"),
         F(LINE3, "chat", after="s", before="ns", quote="ST2: Rend's \"With pleasure...\" 5722 is no intro line (`inst:147`: it follows LOSE1 after the seventh wave)"),
         # r2: the spectators came 5.06 s after LINE2 (12:31:16.037); the window is anchored on the line, not on a mark.
         E("seen 9819 hp", after="s", anchor=LINE2, anchor_log="chat", plus=3, within=8, mn=10, per_unit=True, quote="ST3: 12 spectators summoned 5 s after the second line: the Veterans (`inst:79-126`, `inst:566-588` / `rows:564-735`, K4), at least ten new, in LINE2+3..LINE2+11"),
         E("seen 10317 hp", after="s", anchor=LINE2, anchor_log="chat", plus=3, within=8, mn=2, per_unit=True, quote="ST3: and two Elites 10317")]
    c += wave_reads(1, (3, 1, 0), "p1", "p1e")
    c.append(F("attack start by 9819 on ", after="w1", before="p1e", quote="ST4: the spectators are not in the fight: no Veteran attacks One during wave 1 (`rows:23-24`, D13)"))
    in_s = Step("In", "One walks into the stadium trigger: the dialogue, the spectators", a, c)
    spec = {1: (3, 1, 0), 2: (3, 1, 0), 3: (2, 1, 1), 4: (2, 1, 1), 5: (3, 1, 1), 6: (2, 2, 1), 7: (2, 2, 1)}
    waves = []
    prev = None
    for n in range(1, 8):
        wh, dr, hn = spec[n]
        if n == 1:
            a, c = [], []  # the wave came in In (above): its wait, its stamp and its reads are there
        else:
            a = [mark("p%d" % n), wait_for("wire", "seen 10442 hp", 80, after="z%d" % (n - 1), mark="w%d" % n),
                 lua("return 'gap%d=' .. math.floor(GetTime() - trtW)" % n, "the gap since the wave before, in seconds"),
                 stamp("trtW"), w(5), mark("p%de" % n)]
            c = wave_reads(n, spec[n], "p%d" % n, "p%de" % n)
        if n > 1:
            gaps = ["gap%d=%d" % (n, g) for g in range(58, 64)]
            c.append(E(gaps[0], "lua", any_=gaps[1:], after="w%d" % n, within=4, mn=1, quote="ST5: the wave comes 58-63 s after the one before (`inst:628-692`, wN+58..wN+63)"))
        a += heal() + [mark("we%d" % n)]
        if n > 1:  # wave 1's ST4 window is in In (a window stays in the step that sets its `after` mark)
            c.append(F("attack start by 9819 on ", after="w%d" % n, before="we%d" % n, quote="ST4: the spectators are not in the fight: no Veteran attacks One during wave %d (`rows:23-24`, D13)" % n))
        a += [stamp("trtK"), mark("k%dw" % n), aoe_until(WAVE_NAMES, 20, "k%dd" % n, tab=True, dmg=20000, floor=12), w(2)]
        if n < 7:
            a += [w(4)]  # the door's shut (ST7) comes 10.3-10.8 s after the wave
        if n == 7:
            a += [w(12)]
            c += [E("THIS CANNOT BE", "chat", after="k7w", before="gy", mn=1, mx=1, quote="ST10: the seventh wave dead: Nefarius's LOSE1 5709 (`inst:661-662`, `inst:589-598` / 1044211 `rows:270`)"),
                  E(LINE3, "chat", after="k7w", before="gy", mn=1, mx=1, quote="ST10: Rend's \"With pleasure...\" 5722, 3 s after it (`inst:146-147`)"),
                  E("The Warchief shall make quick work", "chat", after="k7w", before="gy", mn=1, mx=1, quote="ST10: Nefarius's warchief line 5720, 2 s later (`inst:148`, `rows:274`, `rows:278`)"),
                  E("gone 10429", after="k7d", within=16, mn=1, quote="ST10: Rend leaves the balcony (despawn 5 s after 5720; `inst:605-613` / `rows:564-735`)")]
            a += [wait_for("wire", "seen 10339 hp", 60, after="k7w"), mark("gy")]
            c.append(E("seen 10339 hp", after="k7d", within=42, mn=1, quote="ST11: Gyth through the gate 30 s after 5720 (`inst:613`, `inst:664-683` / `rows:564-735`)"))
        a += [mark("z%d" % n)]
        waves.append(Step("Wave%d" % n, "Wave %d comes and dies" % n, a, c))
    a = refocus(GYTH_N) + heal() + rejoin(GYTH_N) + push_window(GYTH_N, 49, 1, wait=4.0) + [MELEE_OFF]
    fifty = Step("Fifty", "Gyth is pushed to 49 %: Nefarius casts on him and speaks", a,
                 [E("hp- 10339 ", after="h1", before="h1x", mn=1, premise=True, quote="the push landed (a hit on Gyth); otherwise cannot judge"),
                  E("spell 16337 by 10162", any_=["aura+ 10339 16337"], after="h1", before="h1x", mn=1, quote="ST12: Gyth at 50 %: Nefarius 16337 on him (1033901 rewritten: guid 41877, `rows:286`, `rows:414-415`, D18); r212: a triggered cast has no start line, the wire has `spell 16337 by 10162 hit on 10339` and `aura+ 10339 16337`"),
                  E("Taste in my power", "chat", after="h1", before="h1x", mn=1, quote="ST12: and his text 5726")])
    a = refocus(GYTH_N) + heal() + rejoin(GYTH_N) + push_window(GYTH_N, 19, 2, wait=6.0) + [MELEE_OFF]
    twenty = Step("Twenty", "Gyth is pushed to 19 %: Rend leaps down", a,
                  [E("hp- 10339 ", after="h2", before="h2x", mn=1, premise=True, quote="the push landed (a hit on Gyth); otherwise cannot judge"),
                   E(att(10429), after="h2", before="h2x", mn=1, quote="ST13: Gyth below 20 %: Rend leaps down and fights (1033902, `rows:414-415`): his attack in h2..h2+6")])
    a = rejoin(GYTH_N) + boss_kill(GYTH_N, 10339, hold=2) + [MELEE_OFF] + rejoin(REND_N) + boss_kill(REND_N, 10429, mk="d2", me="d2e", hold=2) + [stamp("trtV"), mark("v"), w(3)] + \
        door_read(GYTH_EXIT, "xo") + [w(7), mark("v10"), w(6)]
    vic = Step("Victory", "Gyth and Rend are killed: Victory, the exit door opens, the spectators go", a,
               [E("hp- 10339 0/", after="d", before="de", mn=1, premise=True, quote="the gated GM kill of Gyth landed (FALLBACK); otherwise cannot judge"),
                door_check("xo", 0, "ST14: Gyth and Rend dead: VICTORY, DONE, the exit door 175186 open, state 0 (`inst:522-527`, `inst:604-606` / 1033911, 1042911 `rows:282-283`)"),
                # r212: both lines came 2-3 s before `v` (set after the kill's hold and a stamp). Opus review (r212 round 2): the window opens at `d2`, the
                # mark right before Rend's kill, not on the wire's `hp- 10429 0/`: the yell is sent before the tick's update packet, and its chat-log time
                # was only 4-5 ms after that wire line (i2 14:51:38.657 / .661, i3 14:52:07.767 / .772), so an anchor on it rests on the client's lag.
                E("gone 9819", after="d2", within=18, mn=1, quote="ST14: the spectators are gone by d+10 (i2 r212: Rend dead d2+1.9, `gone 9819` d2+3.9)"),
                E("short lived", "chat", after="d2", within=18, mn=1, quote="ST15: the last step: Nefarius's line (`inst:607-614` / `rows:564-735`)"),
                E("gone 10162", after="v", within=16, mn=1, quote="ST15: and his despawn 5 s later")])
    hd = ("Measures W2 (at a Veteran; W3 recorded), X1, ST1-ST5, ST7, ST10-ST15 (ST6 and NE1 are recorded by the wire). Each wave is killed by a FALLBACK "
          "`.aoedamage 20000 20` repeated every 2 s, at least 12 s (the walk-in), then while a living whelp, dragonspawn or handler is found by tab, never a corpse (a Dragonspawn has 19984 health; the "
          "spectators stand 27 yd and more from One, out of the radius), after its reads. The intro is 5635 at once and 5640 7 s later (`inst:140-153`); "
          "Rend's \"With pleasure\" 5722 belongs to the seventh wave's end (the SHEET's ST2 lists it as an intro line: it is not). The wave gap is read from "
          "the card's clock (`gapN=`). Emberseer is killed in the Setup by a GM (said).")
    add("bs-stadium", "Rend-Blackhand", "Blackrock Spire: the stadium -- the dialogue, seven waves, Gyth and Rend (ST1-ST7, ST10-ST15)",
        finish(setup, [in_s] + waves + [fifty, twenty, vic]), 720 + clear_est("stad"), "both", [hd], trash_why=trash_why("stad"))
    CARDS[-1].timeout = 1500


def card_stadium_fail():
    setup = stad_setup("Setup: a new Blackrock Spire instance, the UBRS door, the rooms, Emberseer dead (Emberseer Out open), the trash clear, the world proof (W2 at a Veteran)")
    a = list(GM_OFF) + [mark("s")] + stad_in("i", "the area trigger 2026") + [w(4)]
    in_s = Step("In", "One walks into the stadium trigger", a,
                [E(LINE1, "chat", after="s", within=30, mn=1, mx=1, quote="ST1 (premise): the first line of the dialogue, once; otherwise the stadium cannot be judged", premise=True)])
    # Q16 (L2 + anchor): w1 is the stamp of the first wave's own line; the second wave is awaited from the old late mark `w1a` (a wait_for takes no
    # offset, and the first wave's other units come in the same second), and judged from w1+10 (the waves are 58-63 s apart), the old end w1+66.
    a = [wait_for("wire", "seen 10442 hp", 75, after="s", mark="w1"), mark("w1a"), wait_for("wire", "seen 10442 hp", 70, after="w1a"), mark("w2"), w(20), mark("e")]
    wave2 = Step("Wave2", "The second wave stands 20 s", a,
                 [E("seen 10442 hp", after="w1+10", within=56, mn=1, premise=True, quote="ST5 (premise): the second wave came, 58-63 s after the first (in w1+10..w1+66, w1 the first wave's own line); otherwise the FAIL cannot be judged")])
    a = gm_on() + [say(".combatstop Two", "FALLBACK"), w(1), stamp("trtE"), mark("e0"), w(12), mark("e10")]
    # r2 (i2-20261107-123828): the FAIL was proven at 12:45:21.021 (e0+0.1 s) and the spectators went, but Nefarius's despawn showed only at
    # `.gm off` (12:45:35.008): a GM sees despawned creatures (Creature::IsVisibleInGridForPlayer). ST16's `gone 10162` is read in Quiet, after
    # `.gm off`, and the step holds 20 s past it.
    evade = Step("Evade", "One goes GM on in the fight: the stadium fails", a,
                 [E("gone 10442", after="e0", before="e10", mn=1, quote="ST16: and the whelps gone (the summons despawned)")])
    # Opus review (BS1 r2): benilla latches an area trigger until One leaves its volume (`area_trigger.rs`, the reference's 0x5e2110), so
    # Again re-fires 2026 only if Quiet really took One out of its 20 yd. A walk up the stairs that stalls (In's own hop fallback is the
    # case where the stairs did not walk) gets the marked hop back to the stage (27 yd from the centre).
    a = [mark("qo")] + list(GM_OFF) + [mark("q")] + go_spot("q", STAD_STAGE[0], STAD_STAGE[1], STAD_STAGE[2], 6.0,
                                             "the stage north of 2026 (out of the trigger, so the next walk-in re-fires it)") + [w(20), mark("q1")]
    quiet = Step("Quiet", "One stands outside the trigger: no stadium line is spoken", a,
                 [E("gone 10162", after="qo", within=8, mn=1, quote="ST16: a summoned wave mob evading: FAIL, Nefarius despawned (`inst:531-547`, `inst:433-447` / 1044214, 1044714 `rows:273`, `rows:277`); "
                                                                   "a GM sees the despawned, so it is read after `.gm off`, in qo..qo+8"),
                  F(LINE1, "chat", after="q", before="q1", quote="ST18: a FAIL silences the dialogue: no stadium line after the FAIL (BS2 item 7 fixed: "
                                                                    "`JustDidDialogueStep` and the speaker do nothing while FAIL; `inst:433-447`, `inst:575-578`)"),
                  F(LINE2, "chat", after="q", before="q1", quote="ST18: nor the second line")])
    a = [mark("t2")] + stad_in("j", "the area trigger 2026 again") + [w(5)]
    again = Step("Again", "One walks in again: the stadium starts anew", a,
                 [E(LINE1, "chat", after="t2", within=30, mn=1, mx=1, quote="ST17: after a FAIL the trigger starts it again: the first line in t2..t2+20, once (`inst:934-950` / 229416)"),
                  E("seen 10442 hp", after="t2", within=80, mn=1, quote="ST17: and the first wave at its time")])
    hd = ("Measures W2 (at a Veteran; W3 recorded), X1, ST16-ST18. ST18 expects BS2 item 7's fix on C++ (the FAIL silences a queued step); "
          "the stadium state is stored before the dialogue starts, so the second walk-in restarts it (ST17). The card needs the second wave standing (premise).")
    add("bs-stadium-fail", "Rend-Blackhand", "Blackrock Spire: the stadium fails -- a GM evade at the second wave, the quiet, the second start (ST16-ST18)",
        finish(setup, [in_s, wave2, evade, quiet, again]), 360 + clear_est("stad"), "both", [hd], trash_why=trash_why("stad"))


# The Gyth phase's FAIL with the summoned Rend (Gyth's 16328 at 20 %) evading first. Cite keys: `inst` as the SHEET's (830e5344d; the
# FAIL branch and OnCreatureEvade read the same at 0005e6066, there `inst:435-449` and `inst:538-552`); `rows:N` = fork/1181dev
# 0005e6066's sql/d6/blackrock_spire_as_rows.sql, whose 1042912 p1 carries the dated update 20261108110000 (DESPAWN datalong 2000).
# Why `.npc evade` and not `.gm on`: a GM is sent despawned units (bs-stadium-fail's Quiet reads Nefarius only after `.gm off`), and
# `.gm on` drops One from every threat list, so Gyth and his Rend evade in an order the card cannot set. `.npc evade`
# (`Commands.cpp:10698-10712`) calls OnLeaveCombat on the selection alone (`Creature.cpp:3499-3515`, the same call a creature with no
# target left makes, `Unit.cpp:8244-8246`), which runs his EventAI's EnterEvadeMode (the EVADE rows, `CreatureEventAI.cpp:1156-1171`)
# and the zone script's OnCreatureEvade (the C++), so on both worlds he is the first and only evader, One stays a player and every
# despawn reaches the client when it happens. Paths in `src/game` at fork/1181dev 0005e6066.
def card_stadium_gyth_fail():
    setup = stad_setup("Setup: a new Blackrock Spire instance, the UBRS door, the rooms, Emberseer dead (Emberseer Out open), the trash clear, the world proof (W2 at a Veteran)")
    a = list(GM_OFF) + [mark("s")] + stad_in("i", "the area trigger 2026") + [
        wait_for("chat", LINE1, 30, after="s"), wait_for("chat", LINE2, 20, after="s"), mark("p1")]
    in_s = Step("In", "One walks into the stadium trigger: the dialogue starts", a,
                [E(LINE1, "chat", after="s", within=30, mn=1, mx=1, premise=True,
                   quote="ST1 (premise): an alive non-GM player in 2026, the first line once (`inst:934-950`); otherwise the stadium cannot be judged")])
    # The waves are the way to Gyth, played as bs-stadium plays them (the wait on the wave's own `seen` line, 5 s, a heal, the clock,
    # the tab-gated `.aoedamage 20000 20` held at least 12 s); bs-stadium judges them, this card only needs them dead.
    waves = []
    for n in range(1, 8):
        a = [] if n == 1 else [mark("p%d" % n)]
        a += [wait_for("wire", "seen 10442 hp", 20 if n == 1 else 80, after="p1" if n == 1 else "z%d" % (n - 1), mark="w%d" % n), w(5)] + heal() + [
            stamp("trtK"), mark("k%dw" % n), aoe_until(WAVE_NAMES, 20, "k%dd" % n, tab=True, dmg=20000, floor=12), w(2)]
        c = []
        if n < 7:
            a += [w(4)]
        else:
            a += [w(12), wait_for("wire", "seen 10339 hp", 60, after="k7w"), mark("gy")]
            c = [E("THIS CANNOT BE", "chat", after="k7w", before="gy", mn=1, premise=True,
                   quote="ST10 (premise): the seventh wave dead, Nefarius's LOSE1 5709 (`inst:661-662`); otherwise Gyth does not come"),
                 E("gone 10429", after="k7d", within=16, mn=1, premise=True,
                   quote="ST10 (premise): the balcony Rend (guid 41809) leaves 5 s after 5720 (`inst:589-593` / `rows:564-735`), so the only 10429 "
                         "after this is the one Gyth brings (on rows 2290047 p8, `rows:690`, then finds no buddy: an expected skip, not a defect)")]
        a += [mark("z%d" % n)]
        waves.append(Step("Wave%d" % n, "Wave %d comes and dies" % n, a, c))
    # One push from full to 19 %: Gyth's 50 % row (1033901, HP 50-1, `rows:295`) and his 20 % leap of Rend (base 1033902) both take any
    # health under their top, as bs-stadium's Twenty push from 49 % does.
    a = refocus(GYTH_N) + heal() + rejoin(GYTH_N) + push_window(GYTH_N, 19, 2, wait=6.0) + [MELEE_OFF]
    twenty = Step("Twenty", "Gyth is pushed to 19 %: Rend leaps down and fights", a,
                  [E("hp- 10339 ", after="h2", before="h2x", mn=1, premise=True, quote="the push landed (a hit on Gyth); otherwise cannot judge"),
                   E(att(10429), after="h2", before="h2x", mn=1, premise=True,
                     quote="ST13 (premise): Gyth below 20 %: his Rend (a summon, `inst:522-527` counts him) leaps down and attacks; otherwise there is no evader to judge")])
    gate = ("if UnitName('target') == '%s' and not UnitIsDead('target') then SendChatMessage('.npc evade', 'SAY') return 'evade said at rend' end "
            "return 'evade not said: ' .. (UnitName('target') or 'none')") % esc(REND_N)
    a = heal() + [mark("tm"), say(".trace mark gythfail", "FALLBACK, a GM read: the server's trace of the instance is fetched at the run's end "
                                                          "(where the world traces), its script steps recorded in verdict.md"), w(1)] + \
        refocus(REND_N) + [w(0.3, "the client's pick reaches the server a frame late (so-jandice: `.npc evade` said on the pick's tick found no creature)"),
                           mark("e"), lua(gate, "FALLBACK: Gyth's Rend made to evade (`.npc evade`, OnLeaveCombat on the selection), said only while he is the living selection")] +         gps_probe("eg") + [w(11), mark("q")]  # the `.gps` reply is the chat line both chat forbids need inside e..e+3 and e..q
    evade = Step("Evade", "Gyth's Rend evades first: the stadium fails, Nefarius, Gyth and Rend go", a,
                 [E("evade said at rend", "lua", after="e", within=2, mn=1, premise=True,
                    quote="the evade was said with Gyth's Rend the living selection; otherwise the evader is not the one the card judges"),
                  F("select a creature", "chat", after="e", within=3, premise=True,
                    quote="the server found the selection (no `You should select a creature.` reply); otherwise nothing evaded"),
                  # 4 s and 5 s, not 2 s and 3 s: the C++ despawns at once and the rows at delay 1 (Gyth's Rend at 2 s), while the defect
                  # these reads catch never despawns at all, so the width is slack for a slow tick and the say's trip, not a lateness missed.
                  E("gone 9819", after="e", within=4, mn=1,
                    quote="ST16: a summoned Rend evading in the Gyth phase sets FAIL: the spectators despawned at once (`inst:531-547`, `inst:442` / "
                          "1042912 `rows:294`, `rows:431` -> 2290047 p5 at delay 0, `rows:687`), in e..e+4"),
                  E("gone 10162", after="e", within=4, mn=1,
                    quote="ST16b: and Nefarius (guid 41877) gone within 4 s (`inst:436-437` at once / 2290047 p7 at delay 1, `rows:689`: it finds "
                          "its source because 1042912 p1 keeps Gyth's Rend 2 s, DESPAWN datalong 2000, `rows:432`; without it he stays)"),
                  E("gone 10339", after="e", within=4, mn=1,
                    quote="ST16b: and Gyth gone within 4 s (`inst:440-441` at once / 2290047 p12 at delay 1, `rows:694`; without the 2 s he stays)"),
                  E("gone 10429", after="e", within=5, mn=1,
                    quote="ST16b: and Gyth's Rend gone within 5 s (`inst:543-544` at once / 1042912 p1, DESPAWN after 2000 ms, `rows:432`)"),
                  F(LINE1, "chat", after="e", before="q",
                    quote="ST16: the FAIL starts nothing again: no first line of a new dialogue while One stands in 2026 (`inst:934-950` needs a new entry)")])
    hd = ("Measures ST16 in the Gyth phase and ST16b: the FAIL when the Rend Gyth brings evades first (W2 at a Veteran and X1 in the Setup; the waves, "
          "LOSE1, Gyth and the leap are premises here, bs-stadium judges them). The evader is made by a gated FALLBACK `.npc evade` on Gyth's Rend, said "
          "with GM off, so the despawns reach One as they happen (a GM is sent despawned units). Both modes despawn the spectators, Nefarius, Gyth and "
          "Gyth's Rend: the C++ at once (OnCreatureEvade -> SetData FAIL, then the evader), the rows by 2290047 started by 1042912 (delay 0: the "
          "spectators; delay 1: Nefarius, Gyth) and Gyth's Rend's own despawn 2 s later. Without the 2 s (the rows before the dated update "
          "20261108110000) the delay-1 steps lose their source and Nefarius and Gyth stay: red on ST16b. The balcony Rend 41809 has left at 5720 "
          "(a premise), so 2290047 p8 skips him on rows. The `.trace mark` makes the run fetch the server's trace where the world traces: verdict.md "
          "then lists generic 2290047's steps (on rows p7 and p9-p12 ran, p8 skip_no_buddy; skip_missing on p7-p12 is the old defect) and "
          "eai 1042912; it is a record, no clause reads it. Lead faction: One, Alliance, alone, no bots, as every Blackrock Spire card: the content "
          "belongs to no side (the stadium's Nefarius, Rend and Gyth are hostile to both factions and 2026 fires for any alive non-GM player, "
          "`inst:918-921`); a Horde lead would play the same steps.")
    add("bs-stadium-gyth-fail", "Rend-Blackhand", "Blackrock Spire: the stadium fails in the Gyth phase -- Gyth's Rend evades first (ST16 in the Gyth phase, ST16b)",
        finish(setup, [in_s] + waves + [twenty, evade]), 690 + clear_est("stad"), "both", [hd], trash_why=trash_why("stad"))
    CARDS[-1].timeout = 1500


# ---------------------------------------------------------------- the rookery
def rook_setup(text, key="rook"):
    ma = hop(SUM[0], "a Summoner's spawn, where W2 is read")
    pa, pc = proof_unit(SUMN, 9818, SUM[3])
    return bs_setup(text, key, None, None, door=True, mid=ma + pa + go_spot("ff", P_FF[0] + 2.0, P_FF[1] - 3.0, P_FF[2], 6.0, "Father Flame"), mid_chk=pc)


ROOK_NAMES = ("Rookery Hatcher", "Rookery Guardian")
ROOK_HIT = "spell 6477 by player hit on 175245"  # Father Flame's use: the 5 s cast 6477 goes off on the object 175245


def card_rookery():
    setup = rook_setup("Setup: a new Blackrock Spire instance, the UBRS door, the trash clear at Father Flame and the nest, the world proof (W2 at a Summoner)")
    # r201: the use is a 5 s cast (6477, `spell 6477 by player hit on 175245` 4.9 s after the click) and the Hatchers come 5 s after it
    # goes off (u+10.0): the windows are anchored on the cast's hit, and the read waits for the Hatchers.
    a = list(GM_OFF) + [stamp("trtR"), mark("u"), click_object(FATHER, "One uses Father Flame (a 5 s cast, 6477)"), wait_for("wire", "seen 10683 hp", 25, after="u"),
                        w(0.5), lua("TargetByName('Rookery Hatcher', true) return 'hatcher'"), w(0.5)] + gps_unit("rg") + [w(3), mark("ue")]
    use = Step("Use", "One uses Father Flame: the first Hatchers", a,
               [E(ROOK_HIT, after="u", within=8, mn=1, premise=True, quote="Father Flame's use went off: the cast 6477 hit 175245; otherwise cannot judge"),
                T(ROOK_HIT, "seen 10683 hp", 3, 4, "RK1: Father Flame's use with Drakkisath alive: SOLAKAR IN_PROGRESS, the first Hatchers 5 s later (`inst:955-968`, "
                                                   "`inst:458-469` / 399066 under 229238 `rows:86`, `rows:795-799`, D15), in h+3..h+7 after the cast's hit h", since="u", mn=2, per_unit=True),
                E("Intruders are destroying our eggs", "chat", after="u", anchor=ROOK_HIT, plus=3, within=4, mn=1, mx=1,
                  quote="RK2: the yell once (`inst:750-790` / `rows:540-563`), in h+3..h+7"),
                E("X: 55.", "chat", any_=["X: 60.", "X: 5", "X: 6"], after="rg", within=5, mn=1,
                  quote="RK2: a Hatcher stands within 3 yd of 55.23 -265.75 93.88 or 60.01 -263.91 94.02 (a `.gps` read of the selected Hatcher; the first run settles whether it has moved)")])
    # The waves come on the instance's clock (`inst:750-790`: 30-40 s each, kills or not), a pair of Hatchers or Guardians or one
    # of each; a wait for a Hatcher would stop the run at a Guardians-only wave. So the step waits no wave: it hits the nest
    # every ~10 s while a wave unit lives (the FALLBACK kill) and counts the new units against the clock.
    a = heal() + [stamp("trtW"), mark("w1"), aoe_until(ROOK_NAMES, 40, "w1d", every=2, mx=5)]
    for k in range(14):
        a += [w(8)] + (heal() if k % 4 == 3 else []) + [aoe_until(ROOK_NAMES, 40, None, every=2, mx=3)]
    a += [wait_for("wire", "seen 10264 hp", 90, after="w1"), mark("sol"), w(2)]
    c = [E("seen 10683 hp", any_=["seen 10258 hp"], after="w1", within=45, mn=2, per_unit=True,
           quote="RK3: wave 2, a pair of Hatchers 10683 or Guardians 10258, 30-40 s after the first (`inst:750-790` / 2290082-2290087 `rows:540-563`, K7), by w1+45"),
         E("seen 10683 hp", any_=["seen 10258 hp"], after="w1", before="sol", mn=8, per_unit=True,
           quote="RK3: waves 2-5: four pairs, eight new units before Solakar"),
         E("seen 10264 hp", after="w1", within=200, mn=1, mx=1, quote="RK4: then Solakar Flamewreath, SOLAKAR DONE (`inst:750-790` / `rows:540-563`, base 1026402), "
                                                                       "five 30-40 s periods after the first pair")]
    waves = Step("Waves", "The first pair and waves 2-5 come every 30-40 s and die; then Solakar Flamewreath comes", a, c)
    # r201: the click aborted out of range (the waves' fight had moved One): a hop to Father Flame first; the window covers the 5 s cast.
    a = [say(".go object %d" % FATHER, "FALLBACK, setup: back to Father Flame (the click's reach)"), w(3),
         mark("t2"), click_object(FATHER, "One uses Father Flame again (a 5 s cast)"), w(13), mark("t2e")]
    second = Step("Second", "A second use while the event is on does nothing", a,
                  [F("seen 10683 hp", any_=["seen 10258 hp"], after="t2", before="t2e", quote="RK5: a second use while on or done does nothing: no Hatcher in t2..t2+13, the cast and 5 s more (`inst:958` / 229238)")])
    a = gm_on() + [stamp("trtE"), mark("e"), w(45), mark("e45")] + list(GM_OFF) + [say(".go object %d" % FATHER, "FALLBACK, setup: back to Father Flame"), w(3),
                                                                             mark("t3"), click_object(FATHER, "One uses Father Flame once more"), w(13), mark("t3e")]
    wipe = Step("Wipe", "A GM wipe with Solakar alive: the event is never reset", a,
                [F("seen 10683 hp", any_=["seen 10258 hp"], after="e", before="t3e", quote="RK7: a wipe never resets the rookery (FAIL is never set): no new summon in e..e+45, and the use at t3 does nothing (`inst:458-469`; open for the lab)")])
    hd = ("Measures W2 (at a Summoner; W3 recorded), X1, RK1-RK5, RK7. The waves are killed by FALLBACK `.aoedamage 9000 40`, said every 2 s while a "
          "Hatcher or Guardian is found by name (a Guardian has 10363 health), every ~10 s through the event; a wave that stays at the nest (72 yd from Father "
          "Flame) is out of reach and lives (SHEET 5.1: held by One and killed, gated). "
          "RK1's `seen 10683` 0 before the use is not read: the nest is first seen at the use. RK7 stays open for the lab.")
    add("bs-rookery", "Solakar", "Blackrock Spire: the rookery -- Father Flame, the Hatcher waves, Solakar, the second use, the wipe (RK1-RK5, RK7)",
        finish(setup, [use, waves, second, wipe]), 420 + clear_est("rook"), "both", [hd], trash_why=trash_why("rook"))


def card_rookery_away():
    setup = rook_setup("Setup: a new Blackrock Spire instance, the UBRS door, the trash clear at Father Flame and the nest, the world proof (W2 at a Summoner)")
    # r201: the use is a 5 s cast and the Hatchers come 5 s after it (u+10): w(9) logged out before SOLAKAR was IN_PROGRESS for sure. The
    # step waits for the first Hatchers now, so the premise proves the event runs before the relog.
    a = list(GM_OFF) + [stamp("trtR"), mark("u"), click_object(FATHER, "One uses Father Flame (a 5 s cast, 6477)"), wait_for("wire", "seen 10683 hp", 25, after="u"),
                        w(2), mark("ue")]
    use = Step("Use", "One uses Father Flame: the first Hatchers", a,
               [E("seen 10683 hp", after="u", before="ue", mn=2, per_unit=True, premise=True, quote="RK1 (premise): the first Hatchers came; otherwise the waves cannot be judged")])
    # r2 (bs-rookery-away i2-20261107-123828): the 60 s relog emptied the map; i2 and i3 run `Instance.UnloadDelay = 20000` (20 s; i1, w1, w2 run
    # 1800000; the lab’s read of i2's live conf, 2026-11-07), the map unloaded after 20 s and `instance_blackrock_spire::Load()` reset TYPE_SOLAKAR from
    # IN_PROGRESS to NOT_STARTED: no waves, no Solakar. The relog is 15 s, under the unload. The window now runs to `back`, set 36 s after the
    # login, so the second wave (30-40 s after the first) is inside it.
    # r3 review: r2's login took 4.6 s from the login sent to the world (11:44:54.570 -> 11:44:59.115), so a 15 s relog is back at ~19.6 s,
    # inside a 20 s unload by a hair; 10 s is back at ~15 s. `back` stays 36 s after the login: first wave + ~53 s, the second due by + 40.
    a = [mark("lo"), A({"relog": 10}, "One hangs up for 10 s, well under the 20 s Instance.UnloadDelay of i2 / i3 (the socket closed as a dropped connection is), and logs in again"), mark("li"), w(2), say(".god on", "FALLBACK: after the relog"), w(1),
         say(".go object %d" % FATHER, "FALLBACK: back to the nest"), w(33), mark("back"), w(1)]
    away = Step("Logout", "One logs out for 10 s and logs in", a,
                [E("seen 10683 hp", any_=["seen 10258 hp"], after="lo", before="back", mn=4, per_unit=True,
                   quote="RK8: the user logs out: the waves go on (`inst:750-790`, the instance's clock, a pair every 30-40 s, TEMPSUMMON_DEAD_DESPAWN): "
                         "after the login at least four distinct nest units are seen, the first pair (alive, seen again after the relog) and at least "
                         "the second wave's pair (due 30-40 s after the first, inside lo..back: 10 s away and 36 s after the login)")])
    a = [stamp("trtX"), mark("x2"), SELF_PICK, say(".die", "FALLBACK: One dies (RK9)"), w(3), mark("rel"), lua("RepopMe() return 'released'", "One releases"), w(6),
         say(".revive", "FALLBACK: the corpse run is replaced by a revive"), w(2), say(".go object %d" % FATHER, "FALLBACK: and a hop back to the nest"), w(5),
         wait_for("wire", "seen 10264 hp", 150, after="x2"), mark("sol"), w(2)]
    release = Step("Release", "One dies, releases and returns: the waves go on and Solakar comes", a,
                   [E("released", "lua", after="rel", within=8, mn=1, premise=True, quote="RK9 (premise): One released his spirit; otherwise cannot judge"),
                    E("seen 10683 hp", any_=["seen 10258 hp"], after="x2", before="sol", mn=2, quote="RK9: the user dies and releases: the waves go on, the nest's units are seen again (the same reads as RK8)"),
                    E("seen 10264 hp", after="x2", within=152, mn=1, quote="RK9: and Solakar comes at his time (RK4)")])
    hd = ("Measures W2 (at a Summoner; W3 recorded), X1, RK8, RK9. The relog is `{ relog = 10 }` (b220a's action, shortened: i2 / i3 unload an empty map after 20 s, and the login takes ~5 s and the module's Load() resets SOLAKAR); the release of RK9 is the b220b form "
          "(`RepopMe`, a revive and a hop as FALLBACKs).")
    add("bs-rookery-away", "Solakar", "Blackrock Spire: the rookery while the user is away -- logout and release (RK8, RK9)",
        finish(setup, [use, away, release]), 420 + clear_est("rook"), "both", [hd], trash_why=trash_why("rook"))
    CARDS[-1].timeout = 900


def card_rookery_egg():
    egg = 9821
    # r201: the stage 6.1 yd off (79.8+1, -320.1+6) was out of the click's reach: 4 yd now (the egg's trap 16474 is 3 yd, `gameobject_template` 175124 data2)
    ex, ey, ez = 79.82, -320.08, 91.44
    # r3 review: the r2 whelp came from the egg 9828 (`go- 175124 [..2664]`), 3.11 yd from the old stage (ex+1, ey+3.9): inside its trap's reach
    # (3 yd plus the bounding radii). The stage is 4 yd from 9821 on the side away from the other eggs now, 7.0 yd from the nearest (399084,
    # `sql/base` gameobject 175124 on map 229); the walk over the egg comes back to it (the old walk-off to ex+6, ey+6 crossed 9828 at 0.2 yd).
    sx, sy = 78.45, -323.84
    ma = hop(SUM[0], "a Summoner's spawn, where W2 is read")
    pa, pc = proof_unit(SUMN, 9818, SUM[3])
    drak = die_at(40153, "General Drakkisath", 10363, "Drakkisath's hall")
    setup = bs_setup("Setup: a new Blackrock Spire instance, the UBRS door, the trash clear around the egg and Father Flame, the world proof (W2 at a Summoner)",
                     "egg", None, None, door=True, mid=ma + pa + go_spot("eg", sx, sy, ez, 0.8, "4 yd from the egg (its trap 3 yd, the click's reach 5), 7 yd from any other egg"), mid_chk=pc,
                     post=[SELF_PICK, w(0.5), say(".additem 12144", "FALLBACK, setup: the Eggscilloscope"), w(2)])
    # r2 (bs-rookery-egg 12:44:46.908-12:44:49.068, i2-20261107-123828): at `.gm off` a whelp (10161) of a nearby egg (`go- 175124`) attacked One,
    # his 15748 cast was interrupted (`cast failed 15748 reason 0x23`), egg 9821 stayed READY and hatched. Any living Rookery Whelp is `.die`d
    # (a GM command, said only while one is selected) after the `.gm off` and again right before the click. The use is not retried: a click
    # on an egg that the first use already froze is the egg's own use (unproven), so a retry is left to a second lab round.
    whelp = [lua("ClearTarget() TargetByName('Rookery Whelp', true) return 'whelp pick=' .. tostring(UnitName('target'))", "a whelp of a neighbouring egg, if one is near"), w(0.5),
             until("return not (UnitName('target') == 'Rookery Whelp' and not UnitIsDead('target'))", every=1, mx=6, sayc=".die", face=True,
                   c="FALLBACK: a living whelp that woke is killed by a GM `.die`, said only while one is selected (it would interrupt the 15748 cast)"), w(0.5)]
    a = door_read(egg, "e0") + list(GM_OFF) + whelp + [mark("eu"), lua("for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:12144', 1, true) "
                                                                "then UseContainerItem(b, s) return 'egg item ' .. b .. ' ' .. s end end end return 'egg item none'", "One uses the Eggscilloscope"), w(1)] + whelp + [
                                                click_object(egg, "and aims it at the nearest egg"), w(3)] + door_read(egg, "e1") + [w(2), mark("eue")]
    eggs = Step("Egg", "One uses the Eggscilloscope at an egg: it freezes (the console line of EG3 is read on a rows world)", a,
                [door_check("e0", 1, "EG1 (premise): the egg %d is READY, state 1, before the use" % egg, premise=True),
                 # r3 (i2-20261107-134258): the module freezes the egg with `UseDoorOrButton(0, true)` (`egg:21-22`), the ALTERNATIVE state (`GO_STATE_ACTIVE_ALTERNATIVE` = 2,
                 # GameObject.cpp:1514-1537): the wire `go~ 175124 state 1 -> 2` 13:49:27.044, the e1 read 13:49:29.525 `GO State: 2, Loot State: 2`.
                 # BS1 r4 review: the rows say the same. `rows:854-855` give 15748 / 16028 Effect 86 ACTIVATE_OBJECT with EffectMiscValue 12, which is
                 # GameObjectActions::Destroy (SharedDefines.h:345-359), and Spell::EffectActivateObject's Destroy is `UseDoorOrButton(0, true)` (SpellEffects.cpp
                 # 4451-4510): state 2 on both modes. A rows world that reads 0 is a rows defect (parity), so no state 0 is accepted.
                 E("GO State: 2", "chat", after="e1", within=3, mn=1, quote="EG1: 15748 / 16028 at an egg in READY state freezes it: `GO State` 1 -> 2 (the alternative state of `UseDoorOrButton(0, true)`; `egg:10-26`, `egg:21-22` / `spell_template` ACTIVATE_OBJECT 12 Destroy `rows:854-855`, B244: the same call, state 2 on both modes)")])
    a = [mark("wk"), walk_to(ex, ey, "One walks over the frozen egg"), w(6), walk_to(sx, sy, "and off it, back to the stage (away from the other eggs)"), w(2), mark("wke")]
    walk = Step("Walk", "One walks over the frozen egg: no whelp hatches", a,
                [F("seen 10442 hp", any_=["seen 10161 hp"], after="wk", before="wke", quote="EG2: a frozen egg does not hatch (its trap 16474 idle): no whelp near it in s+3..s+10 (`egg:10-26`)")])
    a = drak + list(GM_OFF) + go_spot("ff2", P_FF[0] + 2.0, P_FF[1] - 3.0, P_FF[2], 6.0, "Father Flame") + [mark("u"), click_object(FATHER, "One uses Father Flame"), w(10), mark("ue")]
    nodrak = Step("NoDrakkisath", "Drakkisath dead (GM): Father Flame does nothing", a,
                  [F("seen 10683 hp", after="u", before="ue", quote="RK6: Drakkisath dead: the use does nothing: no Hatcher in u..u+10 (`inst:960` / 229238 false)")])
    hd = ("Measures W2 (at a Summoner; W3 recorded), X1, EG1-EG3, RK6. EXPECTED RED on a rows world: EG3 (D17) -- the rows log one 'unhandled locktype' line per "
          "cast; it is the step Egg's console clause (FERR). The egg is spawn 9821 (79.8 -320.1 91.4), 11 yd from Father Flame.")
    add("bs-rookery-egg", "Solakar", "Blackrock Spire: the Eggscilloscope and Drakkisath's death (EG1-EG3, RK6; EG3 red on rows)",
        finish(setup, [eggs, walk, nodrak]), 180 + clear_est("egg"), "both", [hd], trash_why=trash_why("egg"))
    st = CARDS[-1].steps[1]
    for ck in st.checks:
        if ck.get("forbid_err"):
            ck["quote"] = qt("F", "EG3: a cast on a rows world logs one 'unhandled locktype' line: no console error in s..s+5 (`rows:35-38`); an expected red on a rows world, "
                                  "D17, a rows defect (the C++ world is quiet)")


# ---------------------------------------------------------------- bs-urok
# r201: "cast failed 16447 reason 0x5e" (SPELL_FAILED_REQUIRES_SPELL_FOCUS): the spot -13.8 -392.0 is 4.2 yd from the pile (-13.8 -396.2), and
# the pile 175621 is a spell focus of radius 3 (type 8, data1). One stands 1.7 yd from it now.
UROK_SPOT = (-13.8, -394.5, 48.8)


def card_urok():
    ma = hop(VET[0], "a Veteran's spawn on the way, where W2 is read")
    pa, pc = proof_unit(VETN, 9819, VET[3])
    setup = bs_setup("Setup: a new Blackrock Spire instance, the trash clear at the Tribute Pile, the world proof (W2 at a Veteran), the Roughshod Pike",
                     "urok", None, None, mid=ma + pa + go_spot("up", UROK_SPOT[0], UROK_SPOT[1], UROK_SPOT[2], 1.0, "the Tribute Pile (within its 3 yd focus)"), mid_chk=pc,
                     post=[SELF_PICK, w(0.5), say(".additem 12533", "FALLBACK, setup: the Roughshod Pike, the spell's reagent"), w(2)])
    a = list(GM_OFF) + [stamp("trtU"), mark("chal"), say(".cast 16447 triggered", "FALLBACK: 16447 (a 2 s cast), cast on the pile")] + heal() + [hold_until("trtU", 16), mark("og")]
    pile = Step("Pile", "The challenge is cast at the Tribute Pile: the banner, the circles, the ogres", a,
                [E("go+ 175584", after="chal", within=6, mn=1, quote="UR1: 16447 at the pile: the pile gone, the banner 175584 up (event 4777; `uro:338-360` / `rows:801-809`, `rows:736-792`)"),
                 E("go+ 175571", after="chal", within=6, mn=6, per_unit=True, quote="UR2: six circles 175571 (`uro:31-106` / `rows:736-792`)"),
                  E("seen 10602 hp", after="chal", before="og", mn=1, quote="UR2: a Magus 10602 at circle 0 3 s later (`uro:31-106`)"),
                  E("seen 10601 hp", after="chal", before="og", mn=2, per_unit=True, quote="UR2: and Enforcers 10601 at circles 2 and 3"),
                  E(att(10601), any_=[att(10602)], after="chal", before="og", mn=1, quote="UR3: the ogres attack the players of the map (`uro:82-106` / CF 0x2000, `rows:28-29`)"),
                  T(att(10601), "start 14516 by 10601", 0, 4, "UR7: Enforcer: Strike 14516 at 1 s (`uro:292-314` / base 1060101), in its a..a+4", since="chal"),
                  E("start 6742 by 10602", any_=["start 13747 by 10602", "start 15979 by 10602"], after="chal", before="og", mn=1,
                    quote="UR8: the Ogre Magus casts his list 106020, Bloodlust 6742, Slow 13747 or Arcane Bolt 15979 (`uro:319-332`); an expected red on a rows world, "
                          "D16, a rows defect (`spell_list_id` 0, `rows:52`: no casts; also red on a C++ world where `rows` rides along)")])
    a = [mark("c1"), A({"click": {"object_entry": 175584}}, "One uses the banner: Kill Urok Minion"), w(5), mark("c2"),
         A({"click": {"object_entry": 175584}}, "One uses the banner again at u1+5"), w(5), mark("c2e")]
    banner = Step("Banner", "The banner is used: an ogre is killed, the second use is locked", a,
                  [E("start 16452", after="c1", before="c2", mn=1, quote="UR4: the banner's use: Kill Urok Minion 16452 (`uro:148-162` / 175584 -> 2290095 under 229605 `rows:841-845`, `spell_script_target` `rows:835-839`)"),
                   F("start 16452", after="c2", before="c2e", quote="UR4: and the banner is locked 30 s: no cast at the second use")])
    a = [hold_until("trtU", 52)] + heal() + [mark("c3"), A({"click": {"object_entry": 175584}}, "One uses the banner after the 30 s lock"), w(5), mark("c3e")]
    lock = Step("Lock", "After 30 s the banner works again", a, [E("start 16452", after="c3", before="c3e", mn=1, quote="UR4: and at u1+31 a cast again")])
    # r3 review (bs-urok i2-20261107-123828, k5-k7): no `.die` was said because the pick never selected a living ogre. TargetByName takes the
    # nearest of the name, a corpse too (the Enforcer 0x166b's 2.5 yd off, the Magus 0x1667's at circle 0), and the tab from the pile
    # alternated between the two trash spawns on screen (9197 1027769, 9216 1027765, 49-51 yd from the pile: outside its clear) while the
    # living Magi held at circles 1 and 5 (16 and 44 yd; the tab reaches 41 yd). Now the clear covers 40 yd around the circle 2 too (those two
    # and the three below), and One walks to the circle 2 before the kills: every circle within 25 yd, no living non-ogre within the tab's 41 yd.
    a, c = go_spot("uk", P_URC[0], P_URC[1], P_URC[2], 2.0, "the circle 2 (every circle within 25 yd, the kills' tab reaches them all)"), []
    for k in range(1, 8):
        a += heal() + [mark("k%d" % k)] + kill_named("Urok Enforcer", 10601, 1, die=True, also="Urok Ogre Magus", both=True, once=True) + [w(4), mark("k%de" % k)]
        c.append(E("seen 10601 hp", any_=["seen 10602 hp"], after="k%d" % k, before="k%de" % k, mn=1, quote="UR5: death %d: a new random ogre at the next circle (`uro:172-195` / 1060111, 1060211 `rows:287-290`, `rows:429-437`)" % k))
    kills = Step("Kills", "Seven ogres die to gated GM kills: a new one each time", a, c)
    a = heal() + [mark("k8")] + kill_named("Urok Enforcer", 10601, 1, die=True, also="Urok Ogre Magus", both=True, once=True) + [w(6), mark("k8e")]
    urok = Step("Urok", "The eighth ogre dies: Urok Doomhowl comes", a,
                [E("seen 10584 hp", after="k8", before="k8e", mn=1, quote="UR6: the eighth death: Urok Doomhowl, the circles gone (`uro:189-195` / 2290078 `rows:437`)"),
                 E("go- 175571", after="k8", before="k8e", mn=1, quote="UR6: and the circles gone")])
    # r2 (bs-urok 12:54:00.050): the 9000 aoe left the Magi alive, One's melee started on one out of reach (`swing refused: range`). r212: the aoe is
    # 40000, above the highest HP in the radius (the Enforcer's 15252, the Magus' 12199, Urok's 39536: `hp- 10584 19536/39536 (-20000)` in i2 13:57:22 and
    # 14:38:31, i3 the same max), so nothing survives it; the gated Urok `.die` after it then finds only his corpse and says nothing. Said at the circle 2 (the Kills' spot): every circle
    # within 25 yd; 30 yd keeps the nearest uncleared spawn (the Bloodaxe Warmonger 45804, 41.9 yd, the floor above) out.
    a = [*aoe(30, "FALLBACK: the rest of the pack dies (r212: 40000 is above Urok's 39536 too; at 20000 he survived at 19536, the aoe started One's swing and it was refused: facing)", dmg=40000), w(2)] + kill_named("Urok Doomhowl", 10584, 1, die=True) + [w(2)] +         go_spot("ub", UROK_SPOT[0], UROK_SPOT[1], UROK_SPOT[2], 1.0, "the Tribute Pile again, for the second pile (the aoe was said at the circle 2: every circle within its 30 yd)") + gm_on() + [
        say(".gobject add 175621", "FALLBACK, setup: a second Tribute Pile at One's feet (the first was spent)"), w(2), mark("ch2"), say(".cast 16447 triggered", "FALLBACK: a second challenge"), w(4),
        stamp("trtO"), mark("o"), w(30), mark("o30"), w(35), mark("o60")]
    alone = Step("Banner-alone", "A second challenge, One GM on: the ogres break the banner", a,
                 [E("go+ 175584", after="ch2", within=8, mn=1, premise=True, quote="UR9 (premise): the second banner stands; otherwise the break cannot be judged"),
                  E("start 16557", any_=["start 16558"], after="o", before="o30", mn=1, quote="UR9: an ogre out of a fight walks to the banner and casts Destroy Spear 16557 / 16558 (`uro:250-282` / 1060112-1060114, 1060212-1060214, 2290091-2290092 `rows:438-441`), in o..o+30"),
                  E("go- 175584", after="o", before="o60", mn=1, quote="UR10: the banner destroyed, the challenge over by o+60 (`uro:164-171` / `rows:736-792`)")])
    hd = ("Measures W2 (at a Veteran; W3 recorded), X1, UR1-UR10. EXPECTED RED on a rows world: UR8 (D16, a rows defect) -- the Magus casts nothing; also red on a C++ "
          "world where `rows` rides along. The spell 16447 is a FALLBACK `.cast ... triggered` (the SHEET's played cast needs the item's own route); the second pile "
          "is a `.gobject add 175621` (the second-pile route of SHEET 5.1); the ogres are killed by gated `.die` in turn.")
    add("bs-urok", "Urok", "Blackrock Spire: Urok Doomhowl's challenge -- the pile, ogres, banner, kills, Urok, the broken banner (UR1-UR10; UR8 red on rows)",
        finish(setup, [pile, banner, lock, kills, urok, alone]), 600 + clear_est("urok"), "both", [hd], trash_why=trash_why("urok"))
    CARDS[-1].timeout = 1200


# ---------------------------------------------------------------- the 25 old cards, retired
RETIRED = [("_dungeon", x) for x in ("a18p", "a18", "a18i3", "ar03")] + [("_events", x) for x in ("a18p1", "a18pc1")] + \
          [("Emberseer", x) for x in ("a18p2", "a18pc2", "a18k3", "b123p")] + [("Rend-Blackhand", x) for x in ("a18p3", "a18pc3", "a18p4", "a18pc4")] + \
          [("Solakar", x) for x in ("a18p5", "a18pc5", "a18k7", "a18k11", "b220a", "b220ac", "b220b", "b220bc")] + [("Urok", x) for x in ("a18p6", "a18pc6", "a18k8")]
assert len(RETIRED) == 25


def retire():
    import shutil
    for g, cid in RETIRED:
        p = os.path.join(HERE, g, cid)
        if os.path.isdir(p):
            DIRTY.append(p)
            if not CHECK_ONLY:
                shutil.rmtree(p)


def build():
    for f in (card_rooms, card_ubrs_door, card_emberseer, card_stadium, card_stadium_fail, card_stadium_gyth_fail, card_rookery, card_rookery_away, card_rookery_egg, card_urok,
              card_halycon, card_omokk, card_wyrmthalak, card_zigris, card_voshgajin, card_voone, card_beast):
        f()


def main():
    build()
    for c in CARDS:
        write_card(c)
    retire()
    if "--map" in sys.argv:
        update_map(CARDS)
    if CHECK_ONLY:
        for p in DIRTY:
            print("differs:", p)
        sys.exit(1 if DIRTY else 0)
    print("%d cards, %d old folders retired" % (len(CARDS), len(RETIRED)))


if __name__ == "__main__":
    main()
