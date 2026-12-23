#!/usr/bin/env python
"""The Blackrock Depths test cards: the generator of test-cases/Blackrock-Depths/*/<card>/card.toml.

Spec: test-cases/Blackrock-Depths/SHEET.md (the row ids of section 1 -- RL1, TS6, EM3 ... -- are cited in the quotes; section 5 is the
card plan, section 7 the notes for the first runs). One card per planned unit (28), the same file on a C++ world (mod-blackrock-depths
loaded) and on a rows world (the module not loaded, `sql/d6/blackrock_depths_as_rows.sql` applied). The C++ is fork/1181dev 06a4cfca5 (the module and the rows unchanged at 97d425a1b)
(the BRD2 fixes in); the clause changes of its REVIEW-brd2.md ("Cards: measures whose clause changes") are applied.
`python test-cases/Blackrock-Depths/brd_cards.py` writes the cards and keeps MAP.tsv and INDEX.md (outside this folder) in step; `--check`
writes nothing and exits 1 when a file differs. The removed old cards (RETIRED: 3 subsets, 34 rewritten) leave by `git rm`, not by this script.
"""
import copy
import math
import os
import re
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Blackrock-Depths"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Blackrock Depths"  # INDEX.md's dungeon column
GENERATED_BY = "core:test-cases/Blackrock-Depths/brd_cards.py"
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "_common"))
import setup_clear as SC  # noqa: E402

DEADLOOK = {}  # no dead-looking unit in this dungeon
CHECK_ONLY = "--check" in sys.argv
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "brd_floor.tsv"), "test-cases/Blackrock-Depths/brd_cards.py", check=CHECK_ONLY)


DIRTY = []  # files that would change (for --check)


# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585


GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL


ATT_ANY = "attack start by %d on "  # a boss may already fight someone else when One pulls: any victim


GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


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


def pick(name, every=1, mx=8, also=None, hmax=None):
    """Select a unit as a player: re-pick until it is the target. `also`: a second name the pick accepts (the unit's other entry, see NAGA2);
    the search is by `name` only. `hmax`: a dead-looking entry (DEADLOOK, r223): the pick is gated on its max health too (a unit of the
    same name, a corpse too, is not it)."""
    n = esc(name)
    if hmax:
        assert not also
        return until("if UnitName('target') ~= '%s' or UnitHealthMax('target') ~= %d then TargetByName('%s', true) return false end return true"
                     % (n, hmax, n), every=every, mx=mx)
    if also:
        return until("local u = UnitName('target') if u ~= '%s' and u ~= '%s' then TargetByName('%s', true) return false end return true"
                     % (n, esc(also), n), every=every, mx=mx)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def pick_alive(name, every=1, mx=8, also=None, hmax=None):
    """Select a living unit of that name: a corpse of the same name is passed over. TargetByName takes the nearest unit of the
    name, a corpse too (SFK round 1: the second voidwalker pick kept the first one's corpse), so a dead pick goes on by
    the player's tab (TargetNearestEnemy skips corpses) and a living pick of another name tabs on; trtPA (the last tick's time)
    tells a new pick, which starts by the name again. `also`: a second name the pick accepts (the unit's other entry, see NAGA2); the
    search is by `name` only. `hmax`: a dead-looking entry (DEADLOOK, r223: UnitIsDead is true while he lives, and TAB skips him): the gate
    is his name and max health, the selection he has is kept, else the pick is by his name (the nearest of it; a corpse fails the gate)."""
    n = esc(name)
    if hmax:
        assert not also
        isn = "UnitName('target') == n and UnitHealthMax('target') == %d" % hmax
        return until("local n = '%s' if %s then trtPA = nil return true end TargetByName(n, true) "
                     "if %s then trtPA = nil return true end return false" % (n, isn, isn), every=every, mx=mx)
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
                 trash="clear", setup_reason=None):
        self.setup_reason = setup_reason  # trt lint setup-size: why the Setup may be long (r308: the linked units' per-spawn kill)
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "reload" | "held"
        self.header = header or []
        self.timeout = timeout or timeout_of(est)
        self.runs = runs or ("i2 (or i1 / w2)", "i3 (or w1)")  # the C++ run, the rows run (SHEET 5)
        self.role = role
        self.companion = companion or []  # the bots of the party: ["Two"] makes party One + Two, grouped
        self.lead = "One"  # the run's own character ("Pali", the Human Paladin, leads the -pali variants)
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


def gm_on():
    return [say(".gm on"), w(1)]


def player():
    """GM off: One is a player again (GM visible on, so a unit sees One as it sees any player)."""
    return list(GM_OFF)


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


def back_off(name, steps=4, c="a player's step back from the unit (a hop puts One on its spot; a pull from inside the model leaves the core's back-out angle undefined)",
             hmax=None):
    return [pick(name, every=0.5, mx=16, hmax=hmax), A({"step_back": steps}, c), w(1)]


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
    misses a selected living unit, so one is enough; the next ogre is the next k-step's.
    A dead-looking entry (DEADLOOK) never comes here: its UnitIsDead gate cannot pass (r223); it dies by deadlook_kill."""
    assert entry not in DEADLOOK, "dead-looking %s: deadlook_kill, not a UnitIsDead-gated kill" % entry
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


def boss_kill(name, entry, mk="d", me="de", hold=5, plain=False, die=False):
    """The gated kill of a boss (after its windows): the mark `d` is right before the first hit (the death line comes on the killing hit),
    the end mark `de` closes the windows `hold` s after the corpse."""
    return [mark(mk)] + kill_named(name, entry, hold, plain=plain, die=die) + [mark(me)]


def lab_proof(name, tag="", also=None, hmax=None):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (on i3 a world stall ran the chat command before the
    selection reached the server), then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20, also=also, hmax=hmax),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), clear_target(), w(0.5)]


KILL_SEC = 7  # one hop, the arrival read, the pick, the `.die` and its read: about 7 s a spawn (the card's est)


def dmg_for(entry):
    return 50000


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
    return [mark(mk), CS_ARM] + list(GM_OFF) + [pick_alive(name, hmax=DEADLOOK.get(waited)), w(0.5), FACE, MELEE_ON] + reach() + [
        FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)")] + pull_loops() + \
        [wait_for("wire", first or att(waited), 10, after=mk), mark(ma), CS_STAMP, SWING_SETTLE, MELEE_OFF]


def hp_push(name, target, mk0, mk1, plain=False, every=1, gate="", healed=False):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's read of
    the unit's percent (UnitHealth * 100 / UnitHealthMax, both raw for an enemy). It is said once: a guard keeps a second hit off for 8 s
    (a stalled reply would say it twice and kill) unless the health has moved (then 3 s), and the size of the next hit is corrected by
    what the last one did (armour and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the unit
    under target + tol, tol = min(1, target / 4) % (round 1: with + 5 % a push that began under it never hit -- Tham 8 -> 5, Damian 8 -> 4,
    Volkan 8 -> 4, Nazorna 4 -> 1.5 -- and its window was read on a boss that had crossed nothing). `plain` says the plain form `.damage N`
    (flat damage), which passes Immune. `gate`: Lua said first on each tick (a condition that returns true ends the push with no hit).
    `healed`: the unit has a healer. A heal that lands between the hit and the next tick leaves the unit above where the hit found it, and the
    corrector then read the next melee hit as a weak GM hit and sized a kill (brd-theldren i2-20261115-062046: 98.4 % -> 60 % at 06:24:36.561,
    healed to 100 % by 06:24:37.301, then `hp- 16059 0/11750 (-11243)` at 06:24:40.621). With `healed`, a unit above the last hit's start
    voids the measure (the next hit is a fresh one), and no hit is sized past what takes a fully hit unit to half the target."""
    n = esc(name)
    tol = min(1.0, target / 4.0)
    form = "''" if plain else "' 1 %d'" % GM_HIT_SPELL
    void = "if trtPT and trtPP and p > trtPP + 0.3 then trtPT = nil trtEF = nil end " if healed else ""
    cap = "if h > p - %g then h = p - %g end " % (target / 2.0, target / 2.0) if healed else ""
    code = gate + ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
            "local m = UnitHealthMax('target') if not m or m < 2 then return false end "
            "local p = UnitHealth('target') * 100 / m "
            "if p < %g then trtPT = nil return true end %s"
            "if trtPT then local d = GetTime() - trtPT local moved = trtPP and trtPP - p > 0.3 "
            "if d < 3 or (d < 8 and not moved) then return false end "
            "if moved then trtEF = (trtPP - p) / trtPW end end "
            "local h = (p - %g) / (trtEF or 1) %strtPT = GetTime() trtPP = p trtPW = h "
            "SendChatMessage('.damage ' .. math.floor(h * m / 100) .. %s, 'SAY') return false"
            % (n, n, target + tol, void, target, cap, form))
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
    acts = [SELF_PICK, w(0.5), say(".modify hp %d" % BIG_HP, "FALLBACK, setup: One's health buffer, so the hits on him stay readable "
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
    return until("if UnitName('target') ~= 'Two' then TargetByName('Two', true) return false end return true", every=every, mx=mx)


def say_if_two(cmd, c):
    """A GM command said only while Two is the selection (the pick above may have given up)."""
    return lua("if UnitName('target') == 'Two' then SendChatMessage('%s', 'SAY') return 'two said' end return 'two not picked'" % cmd, c)


def two_select(c="Two selected as a party member: the core's `.partybot pause` / `.partybot unpause` / `.partybot setrole` act on the selected player (PlayerBotMgr.cpp)"):
    """Select Two from the group roster (a party/raid token: no visible world object is needed, unlike TargetByName)."""
    return lua("local f = 0 for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n == 'Two' then TargetUnit('raid' .. i) f = 1 end end "
               "for i = 1, GetNumPartyMembers() do local n = UnitName('party' .. i) if n == 'Two' then TargetUnit('party' .. i) f = 1 end end "
               "return 'sel Two ' .. f", c)


def two_in_party():
    """Until Two is in One's group: a loaded party bot joins its loader's group itself (PartyBotAI::AddToPlayerGroup)."""
    return until("for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return true end end return false", every=1, mx=15,
                 c="the wait for Two in One's group (a loaded party bot joins One's group itself, PartyBotAI::AddToPlayerGroup)")


def heal_two():
    return [pick_two(), w(0.5), HP_ARM, say_if_two(".modify hp %d" % BIG_HP, "FALLBACK: Two healed to full (said only while Two is selected)"),
            HP_HOLD, w(0.5)]


# r325 design change (Two took the boss before One's pull on every Two card: gerstahn w1 07:35:44.947 / i2 07:46:11.066, theldren i3 06:48:36.8 /
# i2 07:14:49.8, plugger i2 07:28:42, the Emperor's solo step i2 07:36:06): `.bot add` makes the bot follow One once in the world ("it will follow
# Onek after entering the world", i2 06:35:41), whatever the scene's `party` says, and a bot is no GM: a boss beside One aggroes him. The dr-zuluhed
# recipe (R8): Two is paused before the Setup's scene (the core's `.partybot pause 3600000`: m_updateTimer reset, movement stopped, idle; she
# stays loaded in One's group) and resumes only after One's pull (`two_join`, a pull's mid). A second `.partybot load Two` after
# `.partybot remove` in one run logs her in at her DB position outside the instance (measured), so cards keep her loaded and pause/unpause her. The
# boss's spells that need a second player retry until one is there (Banish, Curse of Tongues, the Hand, Charge reset their timers only on
# CAST_OK), so their first windows run from the due time to the hold.
TWO_OFF = [two_select("FALLBACK, setup: Two selected (the core's `.partybot pause` acts on the selected player, PlayerBotMgr.cpp)"), w(0.5),
           mark("twoff0"),
           say(".partybot pause 3600000", "FALLBACK, setup: the core's party-bot command: the selected party bot (Two) is paused (m_updateTimer reset 3600000 ms, movement stopped, idle) until `.partybot unpause`; she stays loaded in One's group"), w(6), mark("twoff"),
           say(".tele name Two Stormwind", "FALLBACK, setup: a GM teleport of the paused bot out of the instance (the bot's teleport acks are answered by the packet path, not by her paused AI update), so she stands outside the aggro radius and threat of the bosses while One pulls alone"), w(3),
           lua("return 'two paused party=' .. GetNumPartyMembers()", "Two stays in One's group, paused"), w(0.5), mark("twoffe")]
TWO_OFF_CHK = [E("paused for 3600 seconds.", "chat", after="twoff0", before="twoff", mn=1, premise=True,
                 quote="Two is paused by the core's `.partybot pause 3600000` (HandlePartyBotPauseHelper; its reply names the duration); she stays in One's group and loaded, not logged out"),
               E("two paused party=1", "lua", after="twoff", before="twoffe", mn=1, premise=True,
                 quote="Two stays in One's group before the scene (paused by `.partybot pause`, not removed: a second `.partybot load` after `.partybot remove` in one run logs her in outside the instance); otherwise cannot judge")]


def two_off(step):
    """Two is paused before the step's first action (a Setup); its premise joins the step's checks."""
    step.actions = list(TWO_OFF) + list(step.actions)
    step.checks = list(TWO_OFF_CHK) + list(step.checks)
    return step


def two_join(tag="tj", boss=None, target=None):
    """Two joins the pull (a loaded party bot paused by two_off; the core's `.partybot unpause` resumes her AI), is selected and given role dps
    (`.partybot setrole dps`, as trt's Party step does), is summoned beside One and attacks the selected target (`.partybot attackstart`): a pull's
    mid, after One has the boss. A card that never had Two loaded says `.partybot load Two` once (guarded: only while she is not in One's group).
    `boss` (the sturdy join): Two revived and healed, sent at the boss again, and the premise that the boss is on Two. `target`: the unit One has
    selected to pull (default `boss`); `.partybot attackstart` makes the group's party bots attack the selected unit.
    Returns (actions, checks)."""
    tgt = target or boss
    acts = [mark(tag),
            lua("local f = 0 for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then f = 1 end end "
                "if f == 0 then SendChatMessage('.partybot load Two', 'SAY') end return 'two join load=' .. f",
                "FALLBACK, setup: the guarded first load -- `.partybot load Two` is said only while Two is not in One's group (a card that never had her); a Two already loaded and paused by two_off stays in the group, so nothing is said"),
            two_in_party(), two_select(), w(0.5),
            say(".partybot unpause", "FALLBACK, setup: the selected Two is unpaused (the core's `.partybot unpause` resets her update timer to 0, so her AI resumes; she stays in One's group while paused, PlayerBotMgr.cpp HandlePartyBotPauseHelper)"), w(0.5),
            say(".partybot setrole dps", "FALLBACK, setup: Two's role, as trt's Party step sets it (`.partybot setrole dps` on the selected Two)"), w(0.5),
            say(".summon Two", "FALLBACK, setup: the second player stands at One (a bot cannot walk in behind One)"), w(3),
            until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15,
                  c="the wait for Two beside One (the summon, or the bot's own follow)"),
            lua("local u = trttwo() local seen = u and CheckInteractDistance(u, 4) local held = u and not seen and not UnitIsVisible(u) and UnitInParty(u) and UnitHealth(u) > 0 and not UnitIsDeadOrGhost(u) return 'roster two=' .. tostring(u) .. ' vis=' .. tostring(u and UnitIsVisible(u)) .. ' hp=' .. tostring(u and UnitHealth(u)) .. ' dead=' .. tostring(u and UnitIsDeadOrGhost(u)) .. ' near=' .. ((seen or held) and 'yes' or 'no') .. (held and ' via=party-frame (the client has no object for a bot the server placed beside One)' or '')")]
    if tgt:
        acts += [pick(tgt, every=0.5, mx=16), w(0.5)]
    acts += [say(".partybot attackstart", "the core's party-bot command: every party bot in the group attacks the selected unit (the boss), so Two is on its threat (`.bot attack Two` does not exist on this core)"), w(1)]
    if boss:
        # r327/r328 (brd-plugger w1 09:43:07: Two at hp 231/2769, dead to the patrons; brd-theldren i3 09:00:10.051: Two the warrior holds the
        # boss at once): the sturdy join revives and heals Two, sends him at the boss again and reads that the boss is on Two (its target's target)
        acts += [say(".revive Two", "FALLBACK, setup: Two alive (a bot that died in an earlier fight logs in dead)"), w(1)] + heal_two() +             refocus(boss) + [say(".partybot attackstart", "Two attacks the boss again (after the heal's selection)"), w(2),
                             until("local u = trttwo() return u ~= nil and UnitIsUnit('targettarget', u) == 1", every=0.5, mx=20,
                                   c="the wait for the boss on Two (Two the warrior takes the top of the threat)"),
                             lua("local u = trttwo() return 'boss on two=' .. ((u and UnitIsUnit('targettarget', u)) and 'yes' or 'no')",
                                 "the boss's target is Two"), w(0.5)]
    acts += [mark(tag + "e")]
    chk = [E("unpaused.", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="Two is unpaused by the core's `.partybot unpause` (its reply) after the pause (two_off); otherwise the join cannot be judged"),
           E("roster two=party", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="Two is in One's party after the join; otherwise cannot judge"),
           E("near=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="Two stands within 30 yd of One (CheckInteractDistance 4) after the summon, or is alive in the party frame while the client has no object for him (the fight itself is judged on the wire); otherwise cannot judge")]
    if boss:
        chk.append(E("boss on two=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
                     quote="%s is on Two (the top of the threat) after the join, so One is the player off the top; otherwise cannot judge" % boss))
    return acts, chk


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


def head(god_off=False):
    """The Setup's first actions: GM on, the Lua helpers, One's level and health. Returns (actions, checks).

    God mode (SHEET 4): the profile's `.god on` stays unless the card judges One's death (`god_off=True`: `.god off` and its
    premise). In this core god is `SetInvincibilityHpThreshold(1)` (Commands.cpp:14380): every hit still lands down to 1 HP
    (Unit.cpp:910-913) and only the kill is skipped (Unit.cpp:882), so the hits, the auras and the lines a card reads are the same; the
    `.modify hp` buffer keeps One far above that floor, so the ratio reads (trthr) and IN4's halving (EnvironmentalDamage health / 2,
    MovementHandler.cpp:1156) are unchanged. No Black Morass card judges One's death (MO9, his kill line, has no card; the BRS DA7 /
    DA9 reason the old `.god off` named does not apply here)."""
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


def rejoin(name):
    """One beside the unit again with the hold on (a player steps back to the fight; nothing the card did put him elsewhere)."""
    return [pick_alive(name, every=0.5, mx=16), FACE, MELEE_ON]


def refocus(name):
    """The unit is selected again and faced (a one-shot turn; no melee hold)."""
    return [pick_alive(name, every=0.5, mx=16), FACE]


def chat(text, after, quote, within=None, before=None, mx=1, **kw):
    return E(text, "chat", after=after, within=within, before=before, mn=1, mx=mx, quote=quote, **kw)


def push_window(name, pct, n, plain=False, wait=3.5, p="h", healed=False):
    """A health push to pct % between the marks <p><n> (before) / <p><n>e (under) and the window end <p><n>x, `wait` s after the push."""
    return hp_push(name, pct, "%s%s" % (p, n), "%s%se" % (p, n), plain=plain, healed=healed) + [w(wait), mark("%s%sx" % (p, n))]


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


FALL_HOP = "FALLBACK, setup: %s (no shut door on the route); .go creature follows the live spot of a pathing unit"


IN_COMBAT = "return UnitAffectingCombat('target') and true or false"


PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"


SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.levelup` / `.modify` / `.die` / `.revive` take the server's selection)")


BIG_HP = 500000


RW = "CreatureEventAI"


KILL_SEC = 7


def push_step(name, entry, pct, n, checks, text, step, wait=3.5, healit=True, plain=False, healed=False):
    """A health push to pct % (marks h<n>, h<n>e, h<n>x), One healed before it, melee held while it lands."""
    a = ([mark("lo%d" % n)] + heal() if healit else []) + rejoin(name) + push_window(name, pct, n, plain=plain, wait=wait, healed=healed) + [MELEE_OFF]
    c = [E("hp- %d " % entry, after="h%d" % n, before="h%dx" % n, mn=1, premise=True,
           quote="the push landed (a hit on %s); otherwise cannot judge" % name)] + list(checks)
    return Step(step, text, a, c)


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


def Rec(rid, text, a, b, since, what, mx=1, before=None):
    """A chance line, recorded: it may come once or not at all (min 0). `before`: the window runs to that mark instead of `within` b s
    (r243: a min-0 chat clause is judged only on a chat log that has a line in the window, judge.rs:2495-2511; the death windows end at de<tag>,
    after the kill's `.gps` barrier reply)."""
    return E(text, "chat", after=since, within=(None if before else b), before=before, mn=0, mx=mx, quote="%s: %s (recorded: a chance line, not asserted)" % (rid, what))


def Hs(n, text, quote, log="wire", **kw):
    """A window between a push's marks h<n> and h<n>x."""
    mn = kw.pop("mn", 1)
    return E(text, log, after="h%d" % n, before="h%dx" % n, mn=mn, quote=quote, **kw)


def pull_at(tag, name, entry, hold, checks, text, step="Pull", trash=None, drop=(), first=None, heal_at=(), mids=(), own=None):
    """The pull as a player with the marks p<tag> / a<tag> / pe<tag>; `mids`: [(seconds after the combat start, actions)]; held to a+hold."""
    mk, ma, pe = "p" + tag, "a" + tag, "pe" + tag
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
    # r243 (bm-dragonspawn-pali i3-20261108-041411): a min-0 chat clause in the death window (DS2, RG2, RW2, RL2) is judged only on a chat
    # log that has a line there (judge.rs:2495-2511); the barrier's `.gps` reply is that line.
    return acts + barrier("kb" + tag, "FALLBACK, a GM read: the chat speaks inside the death window (a chance line's absence needs a live log)") + [mark("de" + tag)]


def out_at(tag, name, entry, text, checks=(), pre=(), hold=5, step="Death", n=1):
    """A gated GM kill (`.die`) of n living units named `name`; the premise: n deaths between d<tag> and de<tag>. A dead-looking entry
    (DEADLOOK) dies by deadlook_kill: its own pick premise is added."""
    if entry in DEADLOOK:
        assert n == 1
        ka, kc = deadlook_kill(name, entry, tag, hold)
        acts, checks = list(pre) + ka, kc + list(checks)
    else:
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

# ================================================================ the Blackrock Depths layer
WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-blackrock-depths loaded: i1, i2, w2) and on a rows world (the module "
             "not loaded, `rows` = sql/d6/blackrock_depths_as_rows.sql applied: i3, w1). The world picks the mode; the card neither cleans nor "
             "switches it. W2 (`.npc aiinfo` at the card's first unit: the module's class on C++, CreatureEventAI on rows) is a premise; W3 (the "
             "AIName: of the same reply) is recorded in the chat log, not asserted. W1 (the startup line) is a log read for the lab.")
ROWS_NOTE = ("The card is written to the C++ behaviour (fork/1181dev 06a4cfca5, the BRD2 fixes in). Both runs expect it; a red rows run beside a green "
             "C++ run is a rows defect (SHEET 8.2), a red C++ run a module defect (the BRD2 list). A premise that fails is `nelze posoudit`, not red. "
             "Known rows differences sit in steps of their own, named in `expect_fail` for the rows worlds (i3, w1).")
ROWS_WORLDS = ("i3", "w1")
BAR = 0  # the cards play at map 230
RETIRED = [("_dungeon", "ar02"),
           ("_dungeon", "ar02b101"),
           ("_events", "a12j1"),
           ("Doomgrip", "b289d"),
           ("Doomgrip", "b289dc"),
           ("Emperor-Thaurissan", "b289s"),
           ("Emperor-Thaurissan", "b289sc"),
           ("Flamelash", "b289f"),
           ("Flamelash", "b289fc"),
           ("Hurley-Blackbreath", "ar02k8"),
           ("Hurley-Blackbreath", "ar02k8b101"),
           ("Magmus", "b289i"),
           ("Magmus", "b289ic"),
           ("Magmus", "b289q"),
           ("Magmus", "b289qc"),
           ("Ring-of-Law", "b289r"),
           ("Ring-of-Law", "b289rc"),
           ("Ring-of-Law", "b289rt"),
           ("Ring-of-Law", "b289rtc"),
           ("Ring-of-Law", "b289rw"),
           ("Ring-of-Law", "b289rwc"),
           ("Rocknot", "a12g"),
           ("_dungeon", "a12"),
           ("_dungeon", "b289x"),
           ("_dungeon", "b289xc"),
           ("_events", "a12j"),
           ("_events", "a12j5"),
           ("_events", "a12j6"),
           ("_events", "a12jp"),
           ("_events", "b289l"),
           ("_events", "b289lc"),
           ("_events", "b289o"),
           ("_events", "b289oc"),
           ("_events", "b289p"),
           ("_events", "b289pc"),
           ("_events", "b289t"),
           ("_events", "b289tc")]  # removed by `git rm` (SHEET 2): ar02, ar02b101, a12j1 as subsets; the 34 rewritten ones after the review carried them clause by clause (REVIEW-cards.md)


class Card:
    def __init__(self, cid, group, title, steps, est, covers, header=None, party=("One",), setup_reason=None, expect_fail=None,
                 trash_why=None, trash="clear", cond=None, setup=None, lab=False, fresh=True):
        self.lab = lab  # [preconditions] lab = true only on a card whose `ai` mark is followed by a LAB_LINES reply (a knob boss's own timer scale line, or the core's Lab timer scale line)
        self.fresh = fresh  # [preconditions] fresh = true; a card that prints the state and goes on instead says it as its own premise clause
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.covers, self.header, self.party = covers, header or [], list(party)
        self.setup_reason, self.expect_fail = setup_reason, expect_fail or {}
        self.trash, self.trash_why, self.cond = trash, trash_why, cond
        self.setup = setup or {}
        self.timeout = timeout_of(est)


def render(c):
    L = ["# GENERATED by test-cases/Blackrock-Depths/brd_cards.py -- edit the script and run it again, never this file.",
         "# Spec: test-cases/Blackrock-Depths/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card plan, section 7 the notes)."]
    for t in [WORLD_TXT, ROWS_NOTE] + c.header:
        L += wrap_comment("# ", t)
    if len(c.party) > 1:
        L.append("companion = [%s]   # the bots of the party; trt's \"Parta\" step brings them in and groups them"
                 % ", ".join("{ name = %s, role = \"dps\" }" % jstr(n) for n in c.party[1:]))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append("trash_why = %s" % jstr(c.trash_why))
    if c.setup_reason:
        L.append("setup_reason = %s" % jstr(c.setup_reason))
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L += ["", "[card]", "id = %s" % jstr(c.cid), "title = %s" % jstr(c.title), 'family = "brd"', "generated_by = %s" % jstr(GENERATED_BY),
          'suites = ["Blackrock-Depths"]', "duration = %s" % jstr(duration_of(c.est)), "covers = ["]
    for v in c.covers:
        L.append("  %s," % jstr(v))
    L += ["]", 'dungeon = "Blackrock-Depths"', "depends = ["]
    extra = ["rows:20261117120000", "rows:20261117130000"] if c.cid == "brd-theldren" else []
    for d in ["core:modules/mod-blackrock-depths/", "rows:Blackrock-Depths"] + extra + ["trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L += ["]", "", "[preconditions]", "lab = %s" % tv(c.lab)]
    if c.fresh:
        L.append("fresh = true")
    L += ["", "[env]", "party = %s" % tv(c.party), "group = %s" % ("true" if len(c.party) > 1 else "false"), ""]
    needs = {"map": 230, "instanced": True, "module": "mod-blackrock-depths", "exclusive_world": False, "knobs": [],
             "reload": False, "needs_two_bot": "Two" in c.party}
    L.append("[needs]")
    for k, v in needs.items():
        L.append("%s = %s" % (k, tv(v)))
    L.append("")
    if c.setup:
        L.append("[setup]")
        for k, v in c.setup.items():
            L.append("%s = %s" % (k, tv(v)))
        L.append("")
    for st in c.steps:
        L += ["[[step]]", "name = %s" % jstr(st.name), "card_text = %s" % jstr(st.text)]
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in st.actions:
            if "shot" in d and "+" not in d["shot"]:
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
    out = "\n".join(L).rstrip("\n") + "\n"
    if c.party[0] != "One":  # a Horde lead plays under his own name: the actions and the quotes name him, not One
        out = re.sub(r"\bOne\b", c.party[0], out)
    return out


def write_card(c):
    put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))


CARDS = []
SP_COVERS = ["modules/mod-blackrock-depths/", "sql:world.creature_template:9000-9999", "sql:world.creature_ai_scripts:90000-99999"]


def add(c):
    CARDS.append(c)


# the sentence the lint's setup-size wants for a Setup that is one server scene, one clear and one proof
SETUP_WHY = ("the Setup is the server's own scene (`.trace scene`: one new instance, one teleport to the subject, the trash within r yd "
             "despawned, nothing killed by hand) and the world proof; the card plays only the subject")


# rows with a `.trace state` identity read: the first state lists the subject
def scene(guid, r=60, dist=8, party=False, clear="trash", c=None):
    d = {"creature": guid, "fresh": True, "clear": clear}
    if clear == "trash":
        d["r"] = r
    d["dist"] = dist
    d["party"] = party
    return A({"scene": d}, c or "the server sets the scene (`.trace scene`): a new instance at the subject, the trash around it despawned, the party brought")


def state_read(entry):
    return A({"state": [entry]}, "the server's own state (`.trace state`): the instance is new (preconditions fresh) and the unit's AI class is read")


def level_read(name, tag="0", also=None):
    """The same-level premise after the scene: the subject's place (a pick, `.gps`), One's place (`.gps`), and the read in Lua (SC.SAME_LEVEL)."""
    mk = "sl" + tag
    acts = [pick(name, every=0.5, mx=20, also=also), mark(mk),
            lua("trtGX = nil trtGY = nil trtGZ = nil return 'subject read'", "the subject's own place: the GM `.gps` reads the selection"), w(0.3),
            say(".gps", "FALLBACK, a GM read: %s's place" % name),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("trtUX = trtGX trtUY = trtGY trtUZ = trtGZ return 'subject at ' .. tostring(trtUX) .. ' ' .. tostring(trtUY) .. ' ' .. tostring(trtUZ)"),
            lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"), w(0.3),
            say(".gps", "FALLBACK, a GM read: One's place after the scene"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtUX and trtUY and trtUZ and trtGX and trtGY and trtGZ) then return 'same-level noread' end "
                "local dz = math.abs(trtGZ - trtUZ) local d = math.sqrt((trtGX - trtUX) ^ 2 + (trtGY - trtUY) ^ 2) "
                "local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < %g and d <= %g then return '%s ' .. t end return 'same-level off ' .. t" % (SC.DZ_MAX, SC.D_MAX, SC.SAME_LEVEL),
                "the same-level read: One on %s's level (|dz| < %g) within %g yd (2D) after the scene, so the pull needs no walk over stairs" % (name, SC.DZ_MAX, SC.D_MAX)),
            w(0.5), mark(mk + "e"), clear_target(), w(0.5)]
    chk = [E(SC.SAME_LEVEL, "lua", after=mk, before=mk + "e", mn=1, premise=True,
             quote="One stands on %s's level (|dz| < %g yd) within %g yd of him after the scene; otherwise the pull would be a walk over stairs or walls, "
                   "not the subject" % (name, SC.DZ_MAX, SC.D_MAX))]
    return acts, chk


def fight_setup(guid, entry, name, classes, r=60, dist=8, party=False, extra=(), extra_chk=(), clear="trash", text=None, hop_creature=None):
    """The standard Setup of a fight card: GM, the helpers, level 60 and the health buffer, then ONE server scene at the subject
    (new instance, trash within r yd despawned, the party along), the wait for the stream, the state read and the world proof (W2)."""
    acts, chk = head()
    a2 = [scene(guid, r, dist, party, clear), A({"wait_streamed": True, "within": 60}, "the client has the scene: the arrival hold, the loading cover down"),
          state_read(entry), w(1)]
    pa, pc = lab_proof(name, ""), w2_sv(classes, name)
    if hop_creature:
        # r324: see _scene_acts. Review r324: the hop comes after the world proof, right before the level read: Roccor and Fineous walk
        # (about 2.5 yd/s), and the proof's 7 s between a hop and the read let them walk off (a short settle: a walker moves on)
        pa += [say(".go creature %d" % hop_creature, FALL_HOP % name), w(2)]
    la, lc = level_read(name)
    acts += a2 + pa + la + list(extra)
    chk += pc + lc + list(extra_chk)
    return setup_step(text or ("Setup: one server scene at %s (a new instance, the trash around him cleared), the world proof (W2 at him)" % name),
                      acts, chk)


# ---- clause helpers: every one cites its row (the `rid`) and the source line the SHEET names
def sp(rid, entry, spell, a, b, what, **kw):
    """A cast window a+a..a+b of an instant or cast-time spell: the wire's `spell <id> by <entry>` (a hit or a cast go)."""
    mn = kw.pop("mn", 1)
    since = kw.pop("since", "p")
    return T(att(entry), "spell %d by %d" % (spell, entry), a, b - a, _q(rid, what, a, b), since=since, mn=mn, **kw)


def st(rid, entry, spell, a, b, what, **kw):
    """A cast-start window (a cast-time spell: the `start <id> by <entry>` line)."""
    return Wn(rid, entry, spell, a, b, what, **kw)


def hp_chk(n, entry, text, quote, **kw):
    return Hs(n, text, quote, **kw)


def est_fight(pull, pushes=0, extra=0):
    return 60 + pull + 28 * pushes + extra


# script_texts of base (sql/base script_texts.sql, d675b7cd9), the escapes taken off
TXT = {-1230001: 'Come to aid the Throne!', -1230002: 'Hail to the king, baby!', -1230003: 'You have challenged the Seven, and now you will die!', -1230010: "Thank you, $N! I'm free!!!", -1230011: 'You locked up the wrong Marshal. Prepare to be destroyed!', -1230012: "I bet you're sorry now, aren't you !?!!", -1230013: 'You better hold me back $N or they are going to feel some prison house beatings.', -1230014: "Let's get a move on. My gear should be in the storage area up this way...", -1230015: 'Check that cell, $N. If someone is alive in there, we need to get them out.', -1230016: 'Get him out of there!', -1230017: "Good work! We're almost there, $N. This way.", -1230018: "This is it, $N. My stuff should be in that room. Cover me, I'm going in!", -1230019: 'Ah, there it is!', -1230020: "Can you feel the power, $N??? It's time to ROCK!", -1230021: 'Now we just have to free Tobias and we can get out of here. This way!', -1230022: 'Open it.', -1230023: "I never did like those two. Let's get moving.", -1230024: 'Open it and be careful this time!', -1230025: 'That intolerant dirtbag finally got what was coming to him. Good riddance!', -1230026: "Alright, let's go.", -1230027: "Open it. We need to hurry up. I can smell those Dark Irons coming a mile away and I can tell you one thing, they're COMING!", -1230028: 'Administering fists of fury on Crest Killer!', -1230029: 'He has to be in the last cell. Unless... they killed him.', -1230030: 'Get him out of there!', -1230031: "Excellent work, $N. Let's find the exit. I think I know the way. Follow me!", -1230032: 'We made it!', -1230033: "Meet me at Maxwell's encampment. We'll go over the next stages of the plan there and figure out a way to decode my tablets without the decryption ring.", -1230034: 'Thank you! I will run for safety immediately!', -1230035: "Perhaps Ograbisi will use your head as a tiny little hat when I'm through with you.", -1230036: "Where I come from, you get shanked for opening another inmate's cell door!", -1230037: 'Administering fists of fury on Shill Dinger!', -1230038: 'Ograbisi needs new hat.', -1230039: 'Finally!! I can leave this dump.', -1230040: 'No!', -1230041: 'Violence! Property damage! None shall pass!!', -1230042: "You'll pay for that!", -1230043: "You can't hide from us. Prepare to burn!", -1230044: "Oh! Now I'm pissed!", -1230045: "I'm out of here!", -1230046: 'HALT! There were...reports...of a...disturbance.', -1230047: 'We...are...investigating.', -1230048: 'Your efforts are utterly pointless, fools! You will never be able to defeat me!', -1230049: 'They were just getting in the way anyways.', -1230050: 'Is that the best you can do? Do you really expect that you could defeat someone as awe inspiring as me?', -1230051: "Ha! You can't even begin to imagine the futility of your efforts.", -1230052: 'Emperor Thaurissan does not wish to be disturbed! Turn back now or face your doom, weak mortals!', -1230054: 'What are you doing over there?', -1230055: 'Hey! Get away from that!', -1230056: 'No stealing the goods!', -1230057: "That's it! You're going down!", -1230058: "That's it! No more beer until this mess is sorted out!", -1230059: 'Hey, my pockets were picked!', -1230060: 'Ah, hits the spot!', -1230061: 'I want more ale! Give me more ale!', -1230062: "That one's empty!!", -1230063: 'Ah, empty again!', -1230064: 'ALE!', -1230065: "Try the boar! It's my new recipe!", -1230066: "Enjoy! You won't find better ale anywhere!", -1230067: "Drink up! There's more where that came from!", -1230068: "Have you tried the Dark Iron Ale? It's the best!", -1230069: 'Get away from those kegs!', -1230070: "You'll pay for that!", -1230071: 'Hey, Rocknot!', -1230072: "Let's go, honey.", -1230073: '%s kisses her lover.', -1230074: '%s kisses Mistress Nagmara', -1000010: 'You have been sentenced to death for crimes against the Dark Iron nation!', -1000011: 'The Sons of Thaurissan shall watch you perish in the Ring of the Law!', -1000012: 'Unleash the fury and let it be done!', -1000013: 'Haha! I bet you thought you were done!', -1000014: 'But your real punishment lies ahead.', -1000015: 'Good riddance!'}


# ================================================================ builders of the cards (the lib of this script)
LEAVE_FIGHT = [SELF_PICK, w(0.3), say(".combatstop", "FALLBACK, setup: One leaves the last fight (GM on, so nothing re-aggroes him)"), w(1),
               until("return not UnitAffectingCombat('player')", every=0.5, mx=20, c="the wait for One out of combat")]


def _scene_acts(tag, guid, entry, name, cls, r, dist, party, clear, summon, hop_to, hop_creature=None, leave_fight=False):
    # r324 (w1-20261109-025840): `.trace scene` is refused with `gm_off: .gm on first` when the step before left One a player (five cards)
    # r327 (brd-emperor i3 trt.log 08:08:25.799, i1 the same): `.trace scene` is refused `in_combat` after a pull with no kill: `leave_fight`
    a = gm_on() + (list(LEAVE_FIGHT) if leave_fight else []) + [scene(guid, r, dist, party, clear), A({"wait_streamed": True, "within": 60}, "the client has the scene: the arrival hold, the loading cover down"),
         state_read(entry), w(1)]
    if hop_to:
        a += [say(".go xyz %s 230" % hop_to, "FALLBACK, setup: the shortest legal way to the subject's floor (a hop, no shut door on the route)"), w(5)]
    if hop_creature:
        # r324: the scene's ground can be a step below the subject (the Emperor's dais: One z -92.72, he -87.59, w1-20261109-025840): onto his spot
        a += [say(".go creature %d" % hop_creature, FALL_HOP % name), w(2)]
    if summon:
        a += [say(".npc summon %d" % summon, "FALLBACK, setup: the unit is summoned for the fight (a server temp summon, never `.npc add`, SHEET 7.1)"), w(2)]
    la, lc = level_read(name, tag)
    a += lab_proof(name, tag) + la
    return a, w2_sv([cls, RW] if isinstance(cls, str) else cls, name, tag) + lc


def setup2(guid, entry, name, cls, r=60, dist=8, party=False, clear="trash", summon=None, hop_to=None, text=None, tag=""):
    """The Setup with a hop or a summon: head, then the scene and the proofs."""
    acts, chk = head()
    a, c = _scene_acts(tag, guid, entry, name, cls, r, dist, party, clear, summon, hop_to)
    return setup_step(text or ("Setup: one server scene at %s, the world proof (W2) and the level read" % name), acts + a, chk + c)


def scene_step(tag, guid, entry, name, cls, r=60, dist=8, party=False, clear="trash", text=None, summon=None, hop_to=None, hop_creature=None,
               leave_fight=False):
    """A later boss of a card: one server scene at the subject (or at a neighbour, then a hop and a summon), the world proof (W2) and the same-level read."""
    a, chk = _scene_acts(tag, guid, entry, name, cls, r, dist, party, clear, summon, hop_to, hop_creature, leave_fight)
    return Step("Scene: " + name, text or ("one server scene at %s (a new instance, the trash around cleared), the world proof (W2) and the level read" % name),
                a, chk, control=True)


def idat(n, val, mk, quote, premise=False, within=3):
    """`.debug instancedata N` and its reply `Instance data N = V` (the read, then the check)."""
    return [mark(mk), say(".debug instancedata %d" % n, "FALLBACK, a GM read: the instance's data %d" % n), w(1.5)], \
        E("Instance data %d = %d" % (n, val), "chat", after=mk, within=within, mn=1, premise=premise, quote=quote)


def boss_steps(tag, name, entry, hold, wins, pushes=(), pull_text=None, heal_at=(), kill_chk=(), kill_text=None, pre_kill=(), first=None, step=None, mids=()):
    """Pull as a player, pushes [(n, pct, checks, text, stepname)], a gated kill. Marks p<tag> a<tag> pe<tag> d<tag> de<tag>."""
    step = step or ("Pull: " + name if tag else "Pull")
    out = [pull_at(tag, name, entry, hold, wins, pull_text or ("%s is pulled as a player and fights One %d s" % (name, hold)), step=step, heal_at=heal_at, first=first,
                   mids=mids)]
    for (n, pct, chk, text, sname) in pushes:
        out.append(push_step(name, entry, pct, n, chk, text, sname))
    out.append(out_at(tag, name, entry, kill_text or ("%s dies to a gated GM kill" % name), checks=kill_chk, pre=pre_kill, step="Death: " + name if tag else "Death"))
    return out


def any_w(rid, entry, spell, hold, what, since="p", **kw):
    return sp(rid, entry, spell, 0, hold, what, since=since, **kw)


def door(guid, state, mk, quote, premise=False, end=False):
    """`.gobject info <guid>` read and its state check (0 open, 1 shut). `end`: the window runs to the mark `<mk>e` set right after this read's
    own wait, not 3 s on (r345: a later read's reply, 2 s on, must not count for this one)."""
    if end:
        return door_read(guid, mk) + [mark(mk + "e")], E("GO State: %d" % state, "chat", after=mk, before=mk + "e", mn=1, premise=premise, quote=quote)
    return door_read(guid, mk), door_check(mk, state, quote, premise=premise)


def reads(*items):
    """[(actions, check)] -> (actions, [checks])"""
    acts, chk = [], []
    for a, c in items:
        acts += a
        chk.append(c)
    return acts, chk


def read_step(name, text, items, pre=(), post=()):
    acts, chk = reads(*items)
    return Step(name, text, list(pre) + acts + list(post), chk)


# ================================================================ the cards
# ---------------------------------------------------------------- brd-gerstahn
def card_gerstahn():
    n, e = "High Interrogator Gerstahn", 9018
    # r324 (w1-20261109-025840): Mana Burn needs a mana target (`DoCastSpellIfCan` on the random pick, `boss_high_interrogator_gerstahn.cpp:74-81`; rows 901802
    # the same): no cast on One, a Warrior alone. Two (a caster) comes with the scene: the pick is One or Two, so the cast is a recorded chance (14, 24, 34 s)
    setup = two_off(fight_setup(47250, e, n, ["boss_high_interrogator_gerstahnAI", RW], text="Setup: Two is paused, one server scene at Gerstahn (the trash around him cleared), the world proof (W2 at him)"))
    src = "`ge` / `rows:415-418`"
    w1 = [sp("GE1", e, 14032, 3.5, 4.5, "Shadow Word: Pain 14032 at 4 s (%s)" % src),
          sp("GE4", e, 12040, 7.5, 8.5, "Shadow Shield 12040 at 8 s (%s)" % src),
          st("GE2", e, 14033, 13.5, 34.5, "Mana Burn 14033 (a 3 s cast) begun at 14 s, then every 10 s (%s; a random pick of One or Two, and One has no mana: a cast only when Two is picked, recorded, not asserted)" % src, mn=0, mx=3),
          sp("GE3", e, 13704, 31.5, 32.5, "Psychic Scream 13704 at 32 s (%s)" % src)]
    # review r324: the pick itself is chance (both worlds: SelectAttackingTarget RANDOM / rows target type 4, every 10 s whether the cast lands or not), so the
    # deterministic part of GE2 is judged by forbids: no Mana Burn begun off the 14 / 24 / 34 s grid, and never one begun at One (a Warrior, no mana).
    a_ = att(e)
    for lo, span in ((0, 13.0), (15.5, 7.5), (25.5, 7.5)):
        w1.append(F("start 14033 by 9018", after="p", anchor=a_, plus=lo, within=span,
                    quote="GE2: no Mana Burn begun in a+%g..a+%g, between its timer's ticks at 14, 24 and 34 s (`ge:53`, `ge:76-83` / 901802 14000, 10000 `rows:423`)" % (lo, lo + span)))
    w1.append(F("start 14033 by 9018 at player [", after="p", anchor=a_, plus=0, within=36,
                quote="GE2: never a Mana Burn begun at One, who has no mana (a Warrior: the cast fails its check before it starts; r324 w1-20261109-025840 had none)"))
    tj_a, tj_c = two_join(target=n)
    pull = pull_at("", n, e, 36, w1, "Gerstahn is pulled as a player and fights One 36 s, Two joins after the pull: Shadow Word: Pain, Shadow Shield, Mana Burn, Psychic Scream (GE1-GE4)",
                   heal_at=(20, 30), mids=[(0.5, tj_a)])
    pull.checks = list(pull.checks) + tj_c
    k = out_at("", n, e, "Gerstahn dies to a gated GM kill")
    hd = ("Measures W2 (at Gerstahn), X1, GE1-GE4. The C++ (`ge`) and the rows (`rows:415-418`) cast the same four spells at the same times; the card reads "
          "each once in its first window. Mana Burn and Shadow Word: Pain pick a random target (One or Two); Mana Burn needs mana, so it lands only on Two: its cast is recorded, "
          "while its 10 s grid (no start between the ticks) and its absence on One are judged (forbids; GE2 is partly E in the SHEET).")
    add(Card("brd-gerstahn", "Gerstahn", "Blackrock Depths: High Interrogator Gerstahn -- Shadow Word: Pain, Shadow Shield, Mana Burn, Psychic Scream (GE1-GE4)",
             finish(setup, [pull, k]), 140, SP_COVERS, [hd], party=("One", "Two"), setup_reason=SETUP_WHY, trash_why="the trash within 60 yd of Gerstahn is despawned by the server's scene (`.trace scene`, nothing killed by hand): no unit but the subject can join the fight"))


card_gerstahn()




# ---------------------------------------------------------------- brd-angerforge
def card_angerforge():
    n, e = "General Angerforge", 9033
    setup = fight_setup(45954, e, n, ["boss_general_angerforgeAI", RW], text="Setup: one server scene at General Angerforge (a new instance, the trash around him cleared), the world proof (W2 at him)")
    w1 = [sp("AG1", e, 15572, 4.5, 10.5, "Sunder Armor 15572 on his victim at 5-10 s (`ag`, `rows:419`, `rows:440`)")]
    pull = pull_at("", n, e, 14, w1, "Angerforge is pulled as a player and fights One 14 s: Sunder Armor (AG1)")
    push = push_step(n, e, 28, 1, [
        E("seen 8901 hp", after="h1", before="h1x", mn=8, per_unit=True, quote="AG2: the alarm under 30 %: eight Anvilrage Reservists 8901 appear in h1..h1+3 (`ag:99-109`, `rows:440`, 2300001)"),
        E("seen 8894 hp", after="h1", before="h1x", mn=2, per_unit=True, quote="AG2: ... and two Anvilrage Medics 8894 (`ag:99-109`)"),
        F("attack start by 8901 on", after="h1", before="h1x", quote="AG3: the adds follow the general and never attack inside h1..h1+3 (`ag:78-81` MoveFollow, BRD2 item 18; `rows:19` follows the nearest general within 100 yd)"),
    ], "Angerforge falls under 30 %: the alarm and ten adds (AG2), they follow and do not attack (AG3)", "Health push to 28 %")
    k = out_at("", n, e, "Angerforge dies to a gated GM kill")
    hd = ("Measures W2 (at Angerforge), X1, AG1-AG3. AG3 is read as no `attack start` by the Reservists in the first 3.5 s after the alarm (the C++ never "
          "attacks, BRD2 item 18; the rows follow the nearest general, `rows:19`). The alarm emote 5286 is a client emote line: not asserted.")
    add(Card("brd-angerforge", "Angerforge", "Blackrock Depths: General Angerforge -- Sunder Armor, the alarm and ten adds, the adds follow (AG1-AG3)",
             finish(setup, [pull, push, k]), 150, SP_COVERS, [hd], setup_reason=SETUP_WHY,
             trash_why="the trash within 60 yd of Angerforge is despawned by the server's scene: no unit but the subject and his own adds can join the fight"))


card_angerforge()


# ---------------------------------------------------------------- brd-base-fire
BASE_SRC = "base `creature_spells` / `creature_ai_scripts` (`sql/base` `tw_world_creature_template.sql`, d675b7cd9; the module and the rows do not touch him)"
BASE_TRASH = "each scene despawns the trash within 60 yd of the subject (`.trace scene`, nothing killed by hand): no unit but the subject can join the fight"


# r325 (W2 nelze on both worlds at Loregrain, Incendius, Eviscerator, Ok'thor: `.npc aiinfo` answered AggressorAI): a base unit with no EventAI
# rows runs the core's AggressorAI, whose spell list is the same base `creature_spells`; the module has no class for these units, so either base
# AI is the base world's answer.
BASE_AI = ["CreatureEventAI", "AggressorAI"]


def card_base_fire():
    steps = []
    n, e = "Lord Roccor", 9025
    steps.append(fight_setup(47899, e, n, [RW, "generic_spell_ai"], hop_creature=47899, text="Setup: one server scene at Lord Roccor (a new instance, the trash around him cleared), the world proof (W2: the base AI on both worlds)"))
    steps += boss_steps("", n, e, 22, [
        sp("BA2", e, 13729, 4.5, 14.5, "Roccor's list spell 13729, first cast 5-8 s then every 13-18 s (%s)" % BASE_SRC),
        sp("BA2", e, 13728, 5.5, 14.5, "Roccor's list spell 13728, first cast 7-11 s then every 9-14 s; from 5.5 s: r325 i3 cast it at a+6.26, the list's timer runs "
                                       "from the aggro, a little before the wire's `attack start` (%s)" % BASE_SRC)])
    n, e, t = "Pyromancer Loregrain", 9024, "l"
    steps.append(scene_step(t, 47898, e, n, BASE_AI))
    steps += boss_steps(t, n, e, 24, [
        sp("BA3", e, 15041, 1.5, 11.5, "Loregrain's list spell 15041, first cast 2-7 s (%s)" % BASE_SRC, since="p" + t),
        sp("BA3", e, 15095, 3.5, 12.5, "Loregrain's list spell 15095, first cast 4-6 s (%s)" % BASE_SRC, since="p" + t),
        sp("BA3", e, 15616, 5.5, 16.5, "Loregrain's list spell 15616, first cast 6-11 s (%s)" % BASE_SRC, since="p" + t),
        sp("BA3", e, 15038, 6.5, 18.5, "Loregrain's list spell 15038, first cast 7-10 s (%s)" % BASE_SRC, since="p" + t)])
    n, e, t = "Bael'Gar", 9016, "b"
    steps.append(scene_step(t, 45885, e, n, RW))
    steps += boss_steps(t, n, e, 20, [
        sp("BA4", e, 13880, 7.5, 20.5, "Bael'Gar's list spell 13880, first cast 8-12 s then every 10-14 s (%s)" % BASE_SRC, since="p" + t)],
        pushes=[(11, 80, [E("start 13895 by 9016", after="h11", before="h11x", mn=1,
                            quote="BA4: crossing 82 %% he starts 13895 (the HP event at 82/62/42/22 %%, %s; the start: its 4 s cast lands after the step, r327 w1 09:01:19.391 / 09:01:23.407)" % BASE_SRC)],
                 "Bael'Gar falls under 82 % (BA4)", "Health push to 80 %")])
    n, e, t = "Lord Incendius", 9017, "n"
    steps.append(scene_step(t, 47733, e, n, BASE_AI))
    # r334 (13899 none on rows w1): his 14099 is a knockback (castTarget 4, 9-17 s then 18-24 s) and threw One off the ledge at 12:01:57.861
    # (the track: 892.5 -272.9 z -71.6 to 865.9 -264.4 z -113.1); Incendius stayed above, out of reach, said 26977 `no targets` at 12:02:11.98
    # and never cast 13899 (castTarget 4: a target in his range). A thrown player walks back: here the shortest legal way, a hop to his live
    # spot whenever One is out of reach after a knockback's due time, then the pick and the swing again. 13899 (12-16 s then 11-14 s) is read
    # over two tries and the fight held to 32 s
    back = [until("return UnitName('target') == 'Lord Incendius' and CheckInteractDistance('target', 3) ~= nil", every=1, mx=3, sayc=".go creature 47733",
                  c="FALLBACK, a knockback's recovery: One out of Incendius' reach (thrown off the ledge) hops back to his live spot (`.go creature` follows it)")] + \
        refocus(n) + [lua("return trtswing()", "the swing again (a no-op while One still swings)")]
    steps += boss_steps(t, n, e, 32, [
        sp("BA5", e, 26977, 0, 10.5, "Incendius' list spell 26977, first cast 1-5 s; from 0: r325 i2 cast it on the tick of his attack start (07:00:36.772) (%s)" % BASE_SRC, since="p" + t),
        sp("BA5", e, 13900, 5.5, 18.5, "Incendius' list spell 13900, first cast 6-11 s (%s)" % BASE_SRC, since="p" + t),
        sp("BA5", e, 14099, 8.5, 31.5, "Incendius' list spell 14099, first cast 9-17 s then every 18-24 s (%s)" % BASE_SRC, since="p" + t),
        sp("BA5", e, 13899, 11.5, 31.5, "Incendius' list spell 13899, first cast 12-16 s then every 11-14 s, at a player in his reach (castTarget 4; %s)" % BASE_SRC, since="p" + t)],
        mids=[(12.5, list(back)), (18, list(back)), (24, list(back))])
    # r327 (Pyron NELZE on both worlds, i2 trt.log 08:22:55 NO MATCH): the by-name pick is exact and his name is "Overmaster Pyron"
    n, e, t = "Overmaster Pyron", 9026, "y"
    steps.append(scene_step(t, 47898, e, n, RW, summon=9026, text="one server scene beside Loregrain's room, Pyron summoned by the server (no spawn row on map 230), the world proof (W2) and the level read"))
    steps += boss_steps(t, n, e, 16, [
        sp("BA6", e, 13341, 0, 10.5, "Pyron's list spell 13341, first cast at once then every 6-12 s (%s)" % BASE_SRC, since="p" + t)])
    hd = ("Measures BA2-BA6 (the base bosses of the fire side: Roccor, Loregrain, Bael'Gar, Incendius, Pyron) on both worlds: a spell is read once in a window "
          "widened by the spell list's repeat range (a chance slot may skip a round). Pyron has no spawn row on map 230: the server summons him (`.npc summon`, "
          "never `.npc add`). W2 accepts the base AI on either world (the module has no class for these units).")
    add(Card("brd-base-fire", "_dungeon", "Blackrock Depths: the base bosses of the fire side -- Roccor, Loregrain, Bael'Gar, Incendius, Pyron (BA2-BA6)",
             finish(steps[0], steps[1:]), 560, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash_why=BASE_TRASH))


card_base_fire()


# ---------------------------------------------------------------- brd-base-rest
def card_base_rest():
    steps = []
    n, e = "Fineous Darkvire", 9056
    steps.append(fight_setup(47631, e, n, [RW, "generic_spell_ai"], hop_creature=47631, text="Setup: one server scene at Fineous Darkvire (a new instance, the trash around him cleared), the world proof (W2: the base AI on both worlds)"))
    # r325 (BA7 red on both worlds): 11978 is Kick, an interrupt that needs a casting victim, and One is a Warrior who casts nothing in the
    # pull: BA13 is an E row (SHEET), no clause; the pull is held for the pushes' clauses
    # r336 design change (BA7 red a third time, 063106 / 025904 / 130309, on both modes): the Setup's hop to his live spot met him wherever
    # his patrol was; at ~908 -383 z -49 (the ledge end of his path) his chase path drops to z -110 (`move 9056 walk to 912.3 -384.0 -110.6`,
    # i2 13:14:56.189), so he evaded three times, and after the re-aggro his 15493 (a 2.5 s cast) was cut by his 8258 re-buff (i3 start
    # 13:06:33.761, 8258 at 13:06:34.282; i2 13:15:22.829 / 13:15:23.396). Every passing run met him at 958-968 -385..-399 z -60, the open
    # floor of his path (waypoints 969.3 -388.6 -60.4 and 957.7 -400.1 -60.1, walked both ways). The meeting point is now fixed there: One, a
    # GM, stands at 963.5 -394.4 -60.2 and waits (up to 150 s, one out-and-back of his patrol is about 2 x 62 s) until Fineous walks within
    # 11.1 yd, and only then pulls. A premise forbids his evade (`attack stop by 9056`) from the pull to the first push's end: a fight that
    # evades is no BA7 reading. BA7 reads his cast's start (`start 15493`), not its finish: the HP event is the mechanic.
    FD_MEET = "963.5 -394.4 -60.2"
    meet = gm_on() + [say(".go xyz %s 230" % FD_MEET, "FALLBACK, setup: the fixed open meeting point on Fineous' patrol (between his waypoints 969.3 -388.6 and "
                                                      "957.7 -400.1, z -60; r336: met at his ledge end ~908 -383 he evaded, his chase path dropping to z -110)"), w(2),
                      until("if UnitName('target') ~= 'Fineous Darkvire' then TargetByName('Fineous Darkvire', true) return false end "
                            "return CheckInteractDistance('target', 2) and true or false", every=0.5, mx=300,
                            c="the wait at the meeting point for Fineous' patrol to pass within 11.1 yd (both directions of his path cross it)"),
                      lua("ClearTarget() return 'clear'", "the GM's pick goes; the pull's pick is a player's")]
    NOEV = "attack stop by 9056 on player"
    noev = "Fineous does not evade (r336: an evade at his ledge end cut his 15493 by the 8258 re-buff); otherwise BA7 cannot be judged"
    steps += boss_steps("", n, e, 20, [F(NOEV, after="p", before="pe", premise=True, quote=noev)],
        pull_text="Fineous is met at the fixed open point of his patrol, pulled as a player there, and fights One 20 s (no evade)",
        pushes=[(1, 55, [F(NOEV, after="lo1", before="h1x", premise=True, quote=noev),
                         E("start 15493 by 9056", after="h1", before="h1x", mn=1, quote="BA7: under 60 %% he casts 15493, its start read (a 2.5 s cast) (%s)" % BASE_SRC)],
                 "Fineous falls under 60 % (BA7)", "Health push to 55 %"),
                (2, 18, [E("spell 15346 by 9056", after="h2", before="h2x", mn=1, quote="BA7: under 20 %% he casts 15346 (%s)" % BASE_SRC)], "Fineous falls under 20 % (BA7)", "Health push to 18 %")])
    steps[1].actions = meet + steps[1].actions
    n, e, t = "Warder Stilgiss", 9041, "s"
    steps.append(scene_step(t, 47897, e, n, RW, text="one server scene at Warder Stilgiss (Verek beside him), the world proof (W2) and the level read"))
    steps += boss_steps(t, n, e, 20, [
        sp("BA8", e, 15044, 2.5, 12.5, "Stilgiss' list spell 15044, first cast 3-4 s (%s)" % BASE_SRC, since="p" + t),
        sp("BA8", e, 12674, 6.5, 14.5, "Stilgiss' list spell 12674, first cast 7-9 s (%s)" % BASE_SRC, since="p" + t),
        sp("BA8", e, 12675, 0.5, 18.5, "Stilgiss' list spell 12675, a repeating cast (%s)" % BASE_SRC, since="p" + t),
        # r327 (w1 08:53:12.714 Verek's attack start in Stilgiss' fight, 08:53:13.263 15042 on One; i2 09:15:55.688 / 09:15:56.190): Verek joins
        # Stilgiss' fight and curses at once; the curse (10 min) stays on One, and the event casts only while the aura is absent (cast flag 32),
        # so his own pull later never casts it: the clause is read here
        sp("BA8", 9042, 15042, 0, 6, "Verek's EventAI spell 15042 at once when he joins Stilgiss' fight (a range event 0-20 yd, only while One has no Curse of Blood; %s)" % BASE_SRC, since="p" + t)])
    n, e, t = "Verek", 9042, "v"
    steps.append(scene_step(t, 47896, e, n, RW))
    steps += boss_steps(t, n, e, 24, [],
        pushes=[(21, 28, [E("spell 8599 by 9042", after="h21", before="h21x", mn=1, quote="BA8: under 30 %% he casts 8599 (%s)" % BASE_SRC)], "Verek falls under 30 % (BA8)", "Health push to 28 %")])
    # r334 (Scene NELZE on both modes, i3 trt.log 11:17:37 `by-name: "Grebmar" -> NO MATCH`, the wire `seen 9319` 12:17:35.673): the by-name
    # pick is exact and his name is "Houndmaster Grebmar" (creature_template 9319; Pyron's r327 cause; the card's other names checked against it)
    n, e, t = "Houndmaster Grebmar", 9319, "g"
    # r336 (Scene NELZE on both modes: i3 trt.log 12:08:56 / i2 12:17:51 `AIName:  -  (15GenericSpellMob) ScriptName: generic_spell_ai`): his
    # AI is the base generic_spell_ai (his template spells, BA9's own source), on both worlds; W2 accepts it as Fineous' Setup does
    steps.append(scene_step(t, 46284, e, n, [RW, "generic_spell_ai"]))
    steps += boss_steps(t, n, e, 24, [
        sp("BA9", e, 21049, 0, 22.5, "Grebmar's template spell 21049: first at once, then every 10-20 s (generic_spell_ai, `GenericSpellAI.cpp` LoadSpellCacheData: no category recovery, DEFAULT_MIN/MAX_CD 10-20 s; %s)" % BASE_SRC, since="p" + t),
        sp("BA9", e, 13730, 0, 22.5, "Grebmar's template spell 13730: first at once, then every 10-20 s (generic_spell_ai, `GenericSpellAI.cpp` LoadSpellCacheData: no category recovery, DEFAULT_MIN/MAX_CD 10-20 s; %s)" % BASE_SRC, since="p" + t),
        sp("BA9", e, 15615, 0, 22.5, "Grebmar's template spell 15615: first at once, then every 10-20 s (generic_spell_ai, `GenericSpellAI.cpp` LoadSpellCacheData: no category recovery, DEFAULT_MIN/MAX_CD 10-20 s; %s)" % BASE_SRC, since="p" + t)])
    hd = ("Measures BA7-BA9 (Fineous Darkvire, Warder Stilgiss and Verek, Grebmar) on both worlds: each spell once in a window widened by its repeat range. "
          "Stilgiss and Verek stand together: each has his own scene and fight. Grebmar's template spells (generic_spell_ai) have no "
          "category recovery and no special attribute: the first cast at once, the repeat every 10-20 s (`GenericSpellAI.cpp`, `GenericSpellAI.h:7-8`), each read in 0-22.5 s.")
    add(Card("brd-base-rest", "_dungeon", "Blackrock Depths: the base bosses -- Fineous Darkvire, Stilgiss, Verek, Grebmar (BA7-BA9)",
             finish(steps[0], steps[1:]), 520, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash_why=BASE_TRASH))


card_base_rest()


# ---------------------------------------------------------------- brd-ring-bosses
RING_FLOOR = "596.4 -198.5 -54.1"
RING_SPEC = 47696   # an Arena Spectator (map 230, 633.6 -150.1): the nearest spawn to the Ring floor for the scene


def card_ring_bosses():
    steps = []
    src = "`rows:412-414`, `rows:437-438`"
    # r334 (GO2 rows w1: Mortal Strike start 11:59:17.946, its hit 17.978 = a+22.5, 15 ms past a 1 s window; the C++ w2 a+21.9): a fixed timer
    # lands on the server's update tick after its due time, and the wire's `attack start` may come a tick before the AI's clock: every fixed
    # timer window runs from 0.5 s before its due time to 2 s after it
    jobs = [
        ("Gorosh the Dervish", 9027, "gorosh", "boss_gorosh_the_dervishAI", 26, [
            sp("GO1", 9027, 15589, 11.5, 14, "Whirlwind 15589 at 12 s (`go`, %s)" % src),
            sp("GO2", 9027, 15708, 21.5, 24, "Mortal Strike 15708 at 22 s (`go`, %s)" % src)],
         [(1, 48, [E("spell 21049 by 9027", after="h1", before="h1x", mn=1, quote="GO3: under 51 %% Bloodlust 21049 (`go`, %s)" % src)],
           "Gorosh falls under 51 %: Bloodlust (GO3)", "Health push to 48 %")]),
        ("Grizzle", 9028, "grizzle", "boss_grizzleAI", 24, [
            sp("GZ1", 9028, 6524, 11.5, 14, "Ground Tremor 6524 at 12 s (`gz`, `rows:414`, `rows:438`)"),
            sp("GZ1", 9028, 6524, 0, 24, "Ground Tremor 6524 again by 21 s, every 8 s (`gz`)", mn=2)],
         [(2, 48, [E("spell 8269 by 9028", after="h2", before="h2x", mn=1, quote="GZ2: under 51 % Frenzy 8269 (`gz`, `rows:414`, `rows:438`; the emote 7797 is a client emote line, not asserted)")],
           "Grizzle falls under 51 %: Frenzy (GZ2)", "Health push to 48 %")]),
        # r325 (AN5 at a+28.3 on w1, AN2 never, both worlds): Shadow Bolt 15472 is cast at 7, 14, 21 s with a 3 s cast (wire: w1 06:43:16.153,
        # 06:43:23.387, 06:43:30.653), and `DoCastSpellIfCan` fails while he casts, yet the timer is reset either way (`an:72-106`): the Web due
        # at 16 meets the bolt of 14-17 s and comes at 28 (16 + 12), the Tongues due at 24 meets the bolt of 21-24 s and comes at 42 (24 + 18).
        # The windows take both the due time and the retry; the fight is held to 46 s with two heals.
        # r334 design change (AN5 red the second time, rows w1: the bolts started at a+7.0, 14.2, 21.3, 28.5, 35.7, 42.9 and the Web came at a+40.7,
        # 12:01:37.724; the C++ w2 at a+28.0 and a+40.0): the bolt's 7 s timer drifts against the Web's 16 + 12n and the Tongues' 24 + 18n, so
        # each meets a bolt in flight on any of its due times, on both modes alike. A due time missed waits a whole repeat: the Web is read
        # over three due times (16, 28, 40 s), the Tongues over three (24, 42, 60 s); the fight is held to 62 s with three heals
        ("Anub'shiah", 9031, "anub", "boss_anubshiahAI", 62, [
            sp("AN4", 9031, 13787, 2.5, 5, "Demon Armor 13787 on himself at 3 s (`an:33`, `rows:407-411`)"),
            st("AN1", 9031, 15472, 6.5, 9, "Shadow Bolt 15472 at 7 s (`an`, `rows:407-411`)"),
            sp("AN3", 9031, 12493, 11.5, 14, "Curse of Weakness 12493 at 12 s (`an`)"),
            sp("AN5", 9031, 15471, 15.5, 45.5, "Enveloping Web 15471 at 16 s, or at 28 / 40 s when a Shadow Bolt still casts at its due time (the timer resets on a failed cast too, `an:72-106`)"),
            sp("AN2", 9031, 15470, 23.5, 61.5, "Curse of Tongues 15470 at 24 s, or at 42 / 60 s when a Shadow Bolt still casts at its due time (`an:72-106`)")], []),
        # r334 (robustness, the round before the last: Ok'thor's 13747 missed its one chance on C++ w2): a chance slot read in one try is red
        # by chance alone. Eviscerator's slots (base 90290: 14331 p90 4-8 then 5-10, 15245 p80 6-9 then 12-16, 7121 p90 15-20 then 15-25)
        # are read to a 46 s hold, two tries or more each
        ("Eviscerator", 9029, "evisc", BASE_AI, 46, [
            sp("BA1", 9029, 14331, 3.5, 45.5, "Eviscerator's list spell 14331, first cast 4-8 s, a 90 %% chance slot repeating every 5-10 s (%s)" % BASE_SRC),
            # r336 (rows w1: no `spell 15245 by` in the 46 s hold; the C++ w2 cast it 3 times; the base data, creature_spells 90290, is the same
            # on both worlds): 15245 is an 80 %% chance slot (6-9 s then 12-16 s), so a fight without it is a chance outcome, not a world's
            # defect; it is recorded (min 0), as Ok'thor's 13747 since r334, and the list is proven by 14331 and 7121 (asserted)
            sp("BA1", 9029, 15245, 5.5, 45.5, "Eviscerator's list spell 15245, first cast 6-9 s, an 80 %% chance slot repeating every 12-16 s: recorded, not asserted (r336: none in one w1 hold, "
               "three on C++ w2, the same base data) (%s)" % BASE_SRC, mn=0, mx=4),
            sp("BA1", 9029, 7121, 14.5, 45.5, "Eviscerator's list spell 7121, first cast 15-20 s, a 90 %% chance slot repeating every 15-25 s (%s)" % BASE_SRC)], []),
        # r327 (w1 15254 a+7.79, 15453 start a+9.09, 13747 a+24.65; i2 only 15254 at 6.33 / 12.59 in ~30 s): 15453 and 13747 are chance slots
        # (p70) and are read to the hold; 13323 and Hedrum's 3609 pick a random non-top target (castTarget 5) and never fire on One alone: forbids
        # r334 design change (red the second time on a chance slot: 13747 none on C++ w2): 13747 (p70, 15-25 s then 15-25 s) gets one or two
        # tries in 40 s, so it misses one fight in five by chance alone: it is recorded (min 0), and the list is read by one clause that any of
        # its three own-target slots satisfies in a+4.5..a+39.5; 15254 (p60, every 5-9 s) is read to the hold too (five tries, not two)
        ("Ok'thor the Breaker", 9030, "okthor", BASE_AI, 40, [
            sp("BA1", 9030, 15453, 5.5, 39.5, "Ok'thor's list spell 15453, first cast 6-9 s, a 70 %% chance slot repeating every 6-12 s (%s)" % BASE_SRC),
            sp("BA1", 9030, 15254, 4.5, 39.5, "Ok'thor's list spell 15254, first cast 5-9 s, a 60 %% chance slot repeating every 5-9 s (%s)" % BASE_SRC),
            F("spell 13323 by 9030", after="p", anchor=att(9030), plus=0, within=40,
              quote="BA1: no Ok'thor list spell 13323 on One alone: its target is a random player not on top (castTarget 5), none here (%s)" % BASE_SRC),
            E("spell 15453 by 9030", after="p", anchor=att(9030), plus=4.5, within=35, mn=1, any_=["spell 15254 by 9030", "spell 13747 by 9030"],
              quote="BA1: Ok'thor's spell list runs: one of his own-target slots 15453 / 15254 / 13747 in a+4.5..a+39.5 (%s)" % BASE_SRC),
            sp("BA1", 9030, 13747, 14.5, 39.5, "Ok'thor's list spell 13747, first cast 15-25 s, a 70 %% chance slot with one or two tries in the fight: recorded, not asserted (%s)" % BASE_SRC, mn=0, mx=3)], []),
        ("Hedrum the Creeper", 9032, "hedrum", RW, 40, [
            sp("BA1", 9032, 15474, 0, 25, "Hedrum's list spell 15474 (an aggro cast, then every 17-22 s; %s)" % BASE_SRC),
            sp("BA1", 9032, 15475, 6.5, 39.5, "Hedrum's list spell 15475, first cast 7-12 s, an 80 %% chance slot (%s)" % BASE_SRC),
            F("spell 3609 by 9032", after="p", anchor=att(9032), plus=0, within=40,
              quote="BA1: no Hedrum list spell 3609 on One alone: its target is a random player not on top (castTarget 5), none here (%s)" % BASE_SRC)], []),
    ]
    for i, (n, e, t, cls, hold, wins, pushes) in enumerate(jobs):
        t = "" if i == 0 else t
        since = "p" + t
        wins = [dict(x) for x in wins]
        for x in wins:
            if t:
                x["after"] = since
        cl = [cls, RW] if isinstance(cls, str) else cls
        if i == 0:
            steps.append(setup2(RING_SPEC, e, n, cl, clear="none", summon=e, hop_to=RING_FLOOR, tag="",
                                text="Setup: one server scene at an Arena Spectator (the crowd stays), a hop to the Ring floor, the first boss summoned by the server (SHEET 7.1), the world proof (W2) and the level read"))
        else:
            steps.append(scene_step(t, RING_SPEC, e, n, cl, clear="none", summon=e, hop_to=RING_FLOOR))
        steps += boss_steps(t, n, e, hold, wins, pushes=pushes, heal_at=tuple(range(16, hold, 16)) if hold > 30 else ())
    hd = ("Measures W2 (at the first boss), X1, GO1-GO3, GZ1, GZ2, AN1-AN5, BA1. Each of the six ring bosses is summoned for his own fight on the Ring floor "
          "(`.npc summon`, never `.npc add`: SHEET 7.1); the boss the Ring would roll is not asked here (RL6 is read by brd-ring). Eviscerator, Ok'thor and Hedrum "
          "are base units: their lists run on both worlds. A spell list slot with a chance is read in a window widened by its repeat range.")
    add(Card("brd-ring-bosses", "Ring-of-Law", "Blackrock Depths: the six ring bosses -- Gorosh, Grizzle, Anub'shiah, Eviscerator, Ok'thor, Hedrum (GO1-GO3, GZ1, GZ2, AN1-AN5, BA1)",
             finish(steps[0], steps[1:]), 900, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash="keep",
             trash_why="the crowd of the Ring stays (it is the Ring's own, neutral until Ring DONE); the arena floor has no trash and each boss is summoned alone"))


card_ring_bosses()


# ---------------------------------------------------------------- brd-magmus
def card_magmus():
    n, e = "Magmus", 9938
    setup = fight_setup(47477, e, n, ["boss_magmusAI", RW])
    i1, c1 = idat(5, 1, "i1", "MA1: Magmus' pull sets the Iron Hall IN_PROGRESS: `.debug instancedata 5` = 1 (`mg`, `inst:829-848`, `rows:420`, `rows:439-443`)")
    w1 = [st("MA2", e, 13900, 4.5, 5.5, "Fiery Burst 13900 cast start at 5 s (`mg`, `rows:420`, `rows:439-443`)")]
    pull = pull_at("", n, e, 12, w1, "Magmus is pulled as a player and fights One 12 s: Fiery Burst (MA2), the Iron Hall runs (MA1)")
    rest = read_step("Rest", "Before the pull: the Iron Hall NOT_STARTED, the golem doors and the throne door shut (premise; b289i)", [
        idat(5, 0, "i0", "premise: before the pull the Iron Hall is NOT_STARTED: `.debug instancedata 5` = 0", premise=True),
        door(15540, 1, "r1", "premise: the north golem door 170573 is shut at rest (the Lyceum is not done, `inst:424-431`; spawn states `rows:2347-2364`)", premise=True),
        door(15651, 1, "r2", "premise: the south golem door 170574 is shut at rest", premise=True),
        door(35820, 1, "r3", "premise: the throne door 170575 is shut at rest (`inst:432-435`)", premise=True)])
    ps1, pk1 = door(15540, 1, "pd1", "MA1: while the Iron Hall runs the north golem door 170573 is shut (`inst:809-812` DoResetDoor, `rows:828-829`; b289i)")
    ps2, pk2 = door(15651, 1, "pd2", "MA1: ... and the south golem door 170574")
    pull.actions += i1 + ps1 + ps2
    pull.checks[1:1] = [c1, pk1, pk2]
    push = push_step(n, e, 48, 1, [E("spell 24375 by 9938", after="h1", before="h1x", mn=1, quote="MA3: under 51 % War Stomp 24375 (`mg`, `rows:420`, `rows:439-443`)")],
                     "Magmus falls under 51 %: War Stomp (MA3)", "Health push to 48 %")
    i2, c2 = idat(5, 2, "i2", "MA4: a reset while engaged fails the Iron Hall: `.debug instancedata 5` = 2 (`mg:57-58`, BRD2 item 7; `rows:439-443`)")
    eo1, ek1 = door(15540, 0, "eo1", "MA4: FAIL opens the north golem door 170573 (`inst:813-816`, `rows:832-833`; b289i)")
    eo2, ek2 = door(15651, 0, "eo2", "MA4: ... and the south golem door 170574")
    ev = Step("Evade", "GM on: Magmus evades; the Iron Hall is FAIL and the golem doors open (MA4)", gm_on() + [w(14)] + i2 + eo1 + eo2, [c2, ek1, ek2])
    # r345 (brd-magmus i2-20261109-063106/..-071620, MA5 red 0x "GO State: 0"): the d1-d3 windows end at their own read's mark (end=True)
    d1, k1 = door(15540, 0, "d1", "MA5: his death opens the north golem door 170573 (`inst:829-848`, `rows:439-443`, spawn states `rows:2347-2364`)", end=True)
    d2, k2 = door(15651, 0, "d2", "MA5: ... the south golem door 170574", end=True)
    d3, k3 = door(35820, 0, "d3", "MA5: ... the throne door 170575", end=True)
    i3, c3 = idat(5, 3, "i3", "MA5: ... and the Iron Hall is DONE: `.debug instancedata 5` = 3")
    kill = out_at("", n, e, "Magmus dies to a gated GM kill in the second fight: the Iron Hall is DONE, the doors open (MA5)", checks=[k1, k2, k3, c3], pre=[])
    kill.actions += i3 + d1 + d2 + d3
    # r345 (brd-magmus i2-20261109-063106/..-071620 wire 07:18:22.3-.416): the `.die` came from rest after the Evade, so IN_PROGRESS's DoResetDoor
    # and DONE's DoOpenDoor ran in one tick and the open was skipped (ScriptedInstance.cpp:52-64: DoOpenDoor acts only on GO_READY). He is pulled
    # again as a player (the aggro's door reset runs first), fought 4 s, and only then killed by the gated `.die`, so DONE comes after IN_PROGRESS.
    repull = pull_at("k", n, e, 4, [], "Magmus is pulled again after the evade and fights One 4 s: the aggro's door reset runs before his death (r345)", step="Pull again")
    hd = ("Measures W2 (at Magmus), X1, MA1-MA5. The order is Pull (MA1, MA2), the push (MA3), the evade with GM on (MA4: FAIL, `mg:57-58`), then a second pull and the gated kill "
          "(MA5): the SHEET gives each row on its own, the order is the card's. Doors 170573 / 170574 / 170575 rest shut until the Iron Hall is DONE (spawn states "
          "`rows:2347-2364`, `inst:379-435`).")
    add(Card("brd-magmus", "Magmus", "Blackrock Depths: Magmus -- the Iron Hall, Fiery Burst, War Stomp, the reset, the doors (MA1-MA5)",
             finish(setup, [rest, pull, push, ev, repull, kill]), 230, SP_COVERS, [hd], setup_reason=SETUP_WHY,
             trash_why="the trash within 60 yd of Magmus is despawned by the server's scene: no unit but the subject can join the fight"))


card_magmus()


# ---------------------------------------------------------------- brd-emperor
def moira_info(tag, text):
    """Select Moira (either entry, the client keeps her name) and read `.npc info`."""
    return [pick("Princess Moira Bronzebeard", every=0.5, mx=16, also="High Priestess of Thaurissan"), w(0.5), mark(tag),
            say(".npc info", "FALLBACK, a GM read: Moira's entry and faction"), w(2)]


ROWS_ONLY_RR = "rows=yes"
RR_MODE = lua("return 'rows=' .. (trtRows and 'yes' or 'no')", "the world's mode, read from W2's reply (the rows answer CreatureEventAI): the clauses that differ per mode are judged by it")


def card_emperor():
    n, e = "Emperor Dagran Thaurissan", 9019
    cls = ["boss_emperor_dagran_thaurissanAI", RW]
    srcs = "`et`, `rows:444-448`, `rows:449-453`"
    setup = fight_setup(47613, e, n, cls, r=8, hop_creature=47613, text="Setup: Two is paused, one server scene at the Emperor (a new instance, only his throne cleared; the senators and the guards stay: they join), the world proof (W2 at him)")
    # part A: One alone, the Hand and the crowd (a window never leaves its step: one fight for these clauses)
    # r336 design change (brd-emperor red on both modes, the owner’s idea, the reviewer 2026-11-09): the senators and guards stay only for this
    # first pull, where EM1 reads them joining; every later scene clears the throne room (r=120), so no crowd reaches a later fight or kills Two
    pa = pull_at("", n, e, 10, [F("spell 17492 by 9019", after="p", anchor=att(e), plus=0, within=10,
                                  quote="EM3: no Hand of Thaurissan 17492 while One alone is on his threat, 10 s from the pull (`et:96-101`; the rows' 901913 picks a non-top player and skips quietly when there is none, D26 closed by brd-rows)"),
                                E(TXT[-1230001], "chat", after="p", before="pe", mn=1, quote="EM1: the pull yell \"%s\" (-1230001, `et`, `rows:421`, `rows:444-448`)" % TXT[-1230001]),
                                E("attack start by 8904 on", after="p", before="pe", mn=1, any_=["attack start by 8899 on", "attack start by 8915 on"],
                                  quote="EM1: CallForHelp: a Senator, a Dragoon or an Ambassador joins the fight (`et`, `rows:421`)")],
                 "The Emperor is pulled by One alone and fights 10 s with the throne room's crowd: the yell, the guards joining, no Hand of Thaurissan on either mode (EM1, EM3 solo)",
                 step="Pull, solo (Hand)")
    # part B: One alone, the rest
    t = "b"
    sb = scene_step(t, 47613, e, n, cls, r=120, hop_creature=47613, leave_fight=True,
                    text="a new server scene at the Emperor (One alone; he leaves the solo pull's fight first; the throne room's trash cleared, Moira and the bosses kept), the world proof and the level read")
    # r336 (EM4 red on rows w1: the Avatar at a+18.48 / 18.53 against a window ending at 18.5, C++ a+17.97): a server tick late, the r334
    # rule for a timer read, -0.5 to +2 s around the due time
    w1 = [sp("EM4", e, 15636, 17.5, 20, "Avatar of Flame 15636 every 18 s, -0.5 to +2 s for the server tick (%s)" % srcs, since="p" + t),
          # r334 (MO1 red on both modes: the Heal 15586 is a 3.5 s cast; its start came at a+12.13 on rows w1 12:09:59.062 and a+11.93 on C++ w2
          # 12:10:01.362, its hit 3.5 s later, outside a hit window at 12 s): the start is read
          # r473 (brd-emperor w2 trace: both heal tries at +12.0 and +22.0 s came `cast_try 8929 -> 9019 15586 try no_los`, Moira chasing One has no line of
          # sight to the Emperor on his throne: the core's LOS check refuses the heal, no `start` line; the module code equals the reference): the heal is
          # read from the trace's cast try: `try ok` = the heal went through (it lands), `try no_los` = the only accepted refusal (the core LOS check, not a module gap);
          # the card language has no cross-log OR, so both results are one trace check (the start line itself needs her sight to him)
          E("15586 try ok", "trace", after="p" + t, anchor=att(8929), anchor_log="wire", plus=11.5, within=2, mn=1, any_=["15586 try no_los"],
            quote="MO1: Moira's Heal 15586 on the hurt Emperor is tried at 12 s, in a+11.5..a+13.5: the trace's `cast_try 8929 -> 9019 15586 try ok` (it lands), or `try no_los` where the core's line-of-sight check refuses it while she chases One (the module code is identical to the reference; `et:136-238`, `rows:449-453`)"),
          sp("MO2", 8929, 15654, 0, 24, "Moira's Shadow Word: Pain 15654 within 24 s (`et:136-238`, `rows:449-453`)", since="p" + t),
          sp("MO2", 8929, 10934, 0, 24, "Moira's Smite 10934 within 24 s (`et:136-238`)", since="p" + t),
          sp("MO2", 8929, 15587, 0, 24, "Moira's Mind Blast 15587 within 24 s (`et:136-238`)", since="p" + t)]
    pb = pull_at(t, n, e, 24, w1, "The Emperor is pulled by One alone and fights 24 s with the throne room cleared: Avatar of Flame, Moira's spells (EM4, MO1, MO2)",
                 mids=[(6, hp_push(n, 90, "hq", "hqe"))])
    kill = out_at(t, n, e, "The Emperor dies to a gated GM kill: Moira turns friendly and opens the portal (EM5, MO3)", hold=30,
                  checks=[E("spell 13912 by 8929", after="d" + t, before="de" + t, mn=1, quote="MO3: home with the Emperor dead Moira casts Open Portal 13912 (`et:136-238`, `rows:449-453`)")],
                  step="Death: Emperor")
    kill.actions += moira_info("f1", "Moira")
    kill.checks.append(E("Faction Template: 35.", "chat", after="f1", within=3, mn=1, quote="EM5: Moira is faction 35 after his death (`et:71-84`, `rows:444-448`)"))
    swap = Step("Swap", "Magmus dies: the Iron Hall is DONE and Moira becomes 10076 with every player's quest 4362 rewarded (EM6)",
                hop(47477, "the swap needs Magmus' death in this instance", "mg0") + kills([("Magmus", 9938)], "m", 3) + hop(47217, "Moira", "mg1") +
                moira_info("q1", "Moira") + [say(".gm on")],
                [E("Entry: 10076.", "chat", after="q1", within=3, mn=1,
                   quote="EM6: the princess is the High Priestess of Thaurissan after the Iron Hall is DONE with the quest 4362 rewarded by every player in the map (`inst:702-725`, `inst:817-822`, `rows:454-458`)")])
    # the swap's other half (b289q Krok 1): a player without the quest in the map, no swap
    # r334 design change (Scene: Magmus NELZE on C++ w2, trt.log 11:11:11.030 "trace scene g47477 | fail in_combat", the cause of r327's red
    # again): the swap's kills leave One in combat, and `.trace scene` refuses a player in combat: every scene after a fight leaves it first
    sq = scene_step("nq", 47477, 9938, "Magmus", ["boss_magmusAI", RW], clear="none", leave_fight=True,
                    text="a new server scene at Magmus (a new instance, One alone; he leaves the swap's fight first): the swap without the quest")
    q5, qc5 = idat(5, 3, "nq5", "EM6 premise: Magmus' kill leaves the Iron Hall DONE: `.debug instancedata 5` = 3", premise=True)
    nq = Step("No swap", "One does not have 4362 rewarded: Magmus dies, the Iron Hall is DONE, the princess stays Moira 8929 (EM6)",
              [lua("ClearTarget() TargetUnit('player') return 'self'"), w(0.5), say(".quest remove 4362", "FALLBACK, setup: One's quest 4362 is no longer rewarded (`.quest remove` clears m_rewarded)"), w(1)] + kills([("Magmus", 9938)], "nq", 3) + q5 + hop(47217, "Moira", "nq1") + moira_info("q0", "Moira") + [say(".gm on")],
              [E("hp- 9938 0/", after="dnq", before="denq", mn=1, premise=True, quote="Magmus' gated kill landed (premise)"), qc5,
               E("Entry: 8929.", "chat", after="q0", within=3, mn=1, quote="EM6: a player in the map without 4362 rewarded: the princess stays Princess Moira 8929 (`inst:702-725`, `rows:454-458`; b289q)"),
               F("Entry: 10076.", "chat", after="q0", within=3, quote="EM6: ... and does not become the High Priestess 10076")])
    # the second part: Two on his threat
    t = "t2"
    # r325: Two joins after One's pull (two_join); the Hand's timer is reset only on CAST_OK (`et:94-104`), so with no second player it waits and
    # the Hand comes once Two is on the threat: the window runs from 4.5 s to the hold
    # r334 design change (EM3 red on rows w1: Two the warrior took the top, `target 9019 -> player-54` 12:12:02.623, and the Hand hit One,
    # `spell 17492 ... hit on player [` 12:12:03: right for the rows' 901913, a random player not on top; the card had taken Two for the
    # player off the top). The C++ selects that player and throws it away: it casts at its victim (`et:96-101`, BRD2 item 8, SHEET module-wrong 8),
    # so the two modes name different players by design of the rows fix. The sturdy join reads the Emperor on Two (the top) and One steps
    # off; from the join's end the rows' Hand lands on One and never on Two; the C++ Hand on its victim is recorded (the module's defect)
    # r336: the room is cleared (r=120), and Two alive at the window's end is a premise, so a dead Two is "cannot judge", not a red
    # r339 (C++ w2-20261109-135749 red: the Hand hit One at 14:02:17.495 and 14:02:28.466, Two on top since 14:02:03): 1181dev carries BRD2
    # item 8 (`et:96-99` on fork 8a5e634aa: DoCastSpellIfCan(pHandTarget), the second player picked), so the C++ Hand goes where the rows'
    # 901913 does: one pair for both modes, the mode read kept as a record
    sc = scene_step(t, 47613, e, n, cls, r=120, hop_creature=47613, leave_fight=True,
                    text="a new server scene at the Emperor (One alone, out of the last fight first; the throne room's trash cleared; Two joins after the pull), the world's mode read")
    sc.actions = [lua("trtRows = nil trtM = trtM or CreateFrame('Frame') trtM:RegisterEvent('CHAT_MSG_SYSTEM') "
                      "trtM:SetScript('OnEvent', function() if string.find(tostring(arg1), 'CreatureEventAI', 1, true) then trtRows = true end end) return 'mode hook'",
                      "the mode hook: the scene's `.npc aiinfo` reply with CreatureEventAI is a rows world")] + list(sc.actions) + \
        [RR_MODE, lua("trtM:UnregisterEvent('CHAT_MSG_SYSTEM') return 'mode hook off'", "the hook ends: no later reply changes the mode")]
    tjm = "tj" + t
    w2 = [sp("EM3", e, 17492, 4.5, 41.5, "with Two on his threat the Hand of Thaurissan 17492 comes from 5-7.5 s, once a second player is there, then every 10-15 s (`et:94-104`, 901913 `rows:285-290`)", since="p" + t),
          E("spell 17492 by 9019 hit on player [", after=tjm + "e", within=18, mn=1,
            quote="EM3: with the Emperor on Two (the top, the join's premise) the Hand lands on One, the player not on top (C++ `et:96-99` SelectAttackingTarget(RANDOM, 1) then DoCastSpellIfCan(pHandTarget), BRD2 item 8; rows 901913 T_RANDOM_NOT_TOP, `rows:285-290`; the wire's `player [` is One, trt wire.rs `who`)"),
          F("spell 17492 by 9019 hit on player-", after=tjm + "e", within=18,
            quote="EM3: ... and never on Two, the top of the threat")]
    # r336 (second Pull NELZE on both modes: the scene's `rows=` line, w1 lua 13:31:15.071, came before the Hand's window, and `when` reads
    # only the clause's own window, trt card.rs `when`): the mode is read again right after the join's end, inside the window
    tj_a, tj_c = two_join(tjm, boss=n)
    # The Emperor's Hand 17492 came back `no_los` against One after tjt2e when the Emperor had walked to 1384.7 -835.3 behind the
    # throne chasing Two: One is placed before the join's end mark on the dais point 1384.6 -831.5 -87.62, where a measured run
    # showed the Emperor casting at One (Avatar of Flame 15636 then Flames 15643 hit on player). The placement is a GM setup step,
    # not an asserted behaviour; One is not moved again after tjt2e.
    em_place = [
        say(".go xyz 1384.6 -831.5 -87.62 230", "FALLBACK, setup: One placed at the dais point 1384.6 -831.5 -87.62, where a measured run showed the Emperor casting at One (Avatar of Flame 15636 then Flames 15643 hit on player); a GM setup step, not an asserted behaviour"),
        w(2),
        lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'em place read'", "One selected for his own place: the GM `.gps` reads the selection"), w(0.3),
        mark("emp"), say(".gps", GPS), wait_for("chat", "X: ", 20, after="emp"), w(0.3),
        lua("if not (trtGX and trtGY and trtGZ) then return 'em place noread' end "
            "local d = math.sqrt((trtGX - 1384.6) ^ 2 + (trtGY + 831.5) ^ 2 + (trtGZ + 87.62) ^ 2) "
            "return 'em place ' .. ((d <= 2) and 'ok' or 'off') .. ' d=' .. string.format('%.1f', d)",
            "the placement read: One within 2 yd of 1384.6 -831.5 -87.62 after the GM hop"),
        w(0.5), mark("empe")]
    tj_a = tj_a[:-1] + em_place + tj_a[-1:]
    em_chk = E("em place ok", "lua", after="emp", before="empe", mn=1, premise=True,
               quote="One stands within 2 yd of 1384.6 -831.5 -87.62, the dais point where the Emperor's spells reached One in a measured run (the placement is a GM setup step, not an asserted behaviour); otherwise the Hand's sight cannot be judged")
    p2 = pull_at(t, n, e, 42, w2, "The Emperor is pulled by One, Two joins and holds him, One steps off: the Hand lands on One, the player not on top, on both modes (EM3)",
                 mids=[(0.5, tj_a + [RR_MODE] +
                          [pick(n, every=0.5, mx=16), mark("lsd"), say(".debug los check", "FALLBACK, a GM read: the collision lines for the selected Emperor, logged for the record only, not asserted (the reference world's .los is a boolean and has no such command; the Hand's spell lines judge the sight)"), w(1.5), mark("lsde")])], heal_at=(16, 32))
    p2.actions = list(p2.actions) + [mark("tw" + t), lua("local u = trttwo() return 'two alive=' .. ((u and not UnitIsDeadOrGhost(u)) and 'yes' or 'no')",
                                                        "Two is alive at the Hand's window end (r336: the crowd had killed him)")]
    p2.checks = list(p2.checks) + tj_c + [em_chk, E("two alive=yes", "lua", after="tw" + t, within=3, mn=1, premise=True,
                                            quote="Two lives through the Hand's window, so a player stays off the top; otherwise cannot judge")]
    k2 = out_at(t, n, e, "The second Emperor dies to a gated GM kill", step="Death: Emperor, second pull")
    hd = ("Measures W2 (at the Emperor), X1, EM1, EM3-EM6, MO1-MO3. EM3 is read twice: One alone (no Hand on either mode, `et:96-101`; since brd-rows the rows' 901913 picks a non-top "
          "player and skips quietly solo, D26 closed) and with Two on the threat (the Hand lands on the player who is not on top, One, on both modes: "
          "the C++ since BRD2 item 8). EM1 is read in the solo pull, the only fight with the throne room's crowd; the later scenes clear it (r=120). EM6 needs every player in the map to have 4362 (Alliance) or 4003 (Horde) rewarded: [setup] gives One 4362 and clears 4003 (the Horde quest is not One's, but his earlier runs had it rewarded, which alone would swap the princess); the step `No swap` removes 4362 "
          "(a new instance) and reads the princess unchanged (SHEET 7.3's second half, b289q). On the wire One is `hit on player [` and Two `hit on player-<guid> [` (trt wire.rs `who`, `go_lines`): the Hand is read on Two and absent on One.")
    add(Card("brd-emperor", "Emperor-Thaurissan", "Blackrock Depths: the Emperor, Moira and the swap -- the yell, the Hand, Avatar of Flame, the portal, the princess (EM1, EM3-EM6, MO1-MO3)",
             finish(two_off(setup), [pa, sb, pb, kill, swap, sq, nq, sc, p2, k2]), 640, SP_COVERS, [hd], party=("One", "Two"), setup_reason=SETUP_WHY,
             setup={"quests_rewarded": [4362], "quests_absent": [4003]},
             trash_why="the setup clears only the throne's own few yards: the senators and guards stay for the solo pull, where EM1 reads them joining; the later scenes (sb, t2) clear the throne room (r=120), so the crowd never reaches the Moira or the Hand fights (r336)"))


card_emperor()


# ---------------------------------------------------------------- brd-senators
def card_senators():
    n, e = "Shadowforge Senator", 8904
    ys = [TXT[k] for k in (-1230048, -1230049, -1230050, -1230051)]
    setup = fight_setup(47603, e, n, [RW, "generic_spell_ai"], r=8, text="Setup: one server scene at a Shadowforge Senator (a new instance), the world proof (W2: the senator is base; the hook is the instance's)")
    ks = []
    for i, (st_, tag) in enumerate((("First senator", "1"), ("Second senator", "2"), ("Third senator", "3"))):
        # r324 (w1-20261109-025840): the two killed senators stood at the scene (1355 -818); the living ones stand 24 yd off at 1345-1352 -800 (wire `seen 8904`),
        # out of the pick's reach: a hop to them before the third kill (setup: the shortest legal way to the subject)
        # review r324: their floor is z -85.07 (base spawns 90617-90619: 1345.59 -799.74, 1351.93 -802.79, 1350.21 -799.46), not the scene's -91.9
        pre = [w(0.5)] if i != 2 else [say(".go xyz 1350.0 -800.0 -85.07 230", "FALLBACK, setup: beside the living senators (the two near the scene are dead)"), w(46)]
        k = out_at(tag, n, e, "A senator dies to a gated GM kill (%s)" % st_.lower(), pre=pre, step="Kill: " + st_.lower())
        ks.append(k)
    ks[0].checks.append(E(ys[0], "chat", any_=ys[1:], after="d1", before="de1", mn=1, quote="SE1: a senator's death: one Emperor yell of -1230048..51 (`inst:486-509`, `rows:1134`, hook `rows:2023`)"))
    ks[1].checks.append(F(ys[0], "chat", any_=ys[1:], after="d2", before="de2", quote="SE1: a second death within 45 s of the first: no yell (`inst:486-509`, at most once in 45 s)"))
    ks[2].checks.append(E(ys[0], "chat", any_=ys[1:], after="d3", before="de3", mn=1, quote="SE1: a death past 45 s from the first yell: one yell again (`inst:486-509`)"))
    hd = ("Measures W2, X1, SE1 (the four yells -1230048..51, which one is a chance, SE2). The first kill starts the 45 s; the second follows at once; the third comes "
          "46 s after the second. The kills are gated GM kills (`.die`).")
    add(Card("brd-senators", "Emperor-Thaurissan", "Blackrock Depths: the senators -- one Emperor yell, at most once in 45 s (SE1)",
             finish(setup, ks), 130, SP_COVERS, [hd], setup_reason=SETUP_WHY,
             trash_why="only a few yards around the senator are cleared; the other senators stay to be killed, nothing fights One"))


card_senators()


# ---------------------------------------------------------------- brd-vault
COFFERS = [(17904, 802.021, -353.522), (15329, 797.782, -349.003), (15330, 797.862, -343.729), (15331, 802.325, -339.54),
           (15306, 806.764, -335.402), (35864, 811.128, -331.38), (35801, 825.268, -355.339), (15536, 829.574, -351.323),
           (15365, 820.844, -359.464), (15364, 816.412, -363.597), (15363, 810.909, -363.11), (39924, 806.742, -358.63)]
KEEPERS = ["seen %d hp" % k for k in (9437, 9438, 9439, 9441, 9442, 9443)]


def NAMEPLATE(mk):
    """a12's read of the Dark Keeper nameplate: a hop to the nameplate's spot and `.gobject near 10` (the GO's name is in the reply)."""
    # FD2: z -46.68 (the nameplate's own) was 2.52 yd over the floor -49.20 there; the hop is on the floor (_common/floor.py)
    return [say(FLOOR.go(230, 831.54, -339.53, -49.2, "the nameplate's spot"), "FALLBACK, setup: beside the nameplate's spot (`rows:975-994`)"),
            w(5), mark(mk),
            say(".gobject near 10", "FALLBACK, a GM read: the GOs within 10 yd by name"), w(3)]


def card_vault():
    n, e = "Watchman Doomgrip", 9476
    setup = setup2(47897, 9041, "Warder Stilgiss", [RW, "generic_spell_ai"], clear="none",
                   text="Setup: one server scene at the vault (Stilgiss' spot; the constructs and the doors stay), the world proof (W2: base unit), the level read, "
                        "the vault's warders killed and the trash at its mouth cleared")
    # review r324: at the portrait's `.gm off` (r324 w1-20261109-025840, 02:59:07.589) Stilgiss 9041, Verek 9042 and four of the trash at the vault's
    # mouth (8913 90644/90645, 8896 90641/90643) attacked One and the portrait's cast 6477 failed (0x23). A player kills the warders before the
    # portrait: two gated GM kills (the server's clear keeps them, single-spawn elites). The trash goes by the server's clear round the mouth,
    # which never reaches the dormant constructs 46608-46612 (Stoned 10255, not selectable until Doomgrip's aggro wakes them: DG1's subject).
    ca, cc = SC.clear_area(SC.kit(globals()), (836.0, -325.0, -50.2), 14, "vm", "the trash at the vault's mouth (no aggro at the portrait's `.gm off`)",
                           must=(("8896 90641", (844.938, -332.622, -50.1994), 1), ("8896 90642", (834.484, -314.541, -50.1949), 1),
                                 ("8896 90643", (828.176, -326.792, -50.1981), 1), ("8913 90644", (826.355, -321.649, -50.1874), 1),
                                 ("8913 90645", (840.275, -333.673, -50.1994), 1)),
                           never=(("construct 46608", (813.64, -341.803, -50.4947), 0), ("construct 46610", (819.453, -348.958, -50.4947), 0),
                                  ("construct 46611", (813.551, -353.742, -50.4947), 0), ("construct 46612", (807.998, -345.878, -50.4947), 0)))
    setup.actions[-1:-1] = ca + kills([("Warder Stilgiss", 9041), ("Verek", 9042)], "wv", 2)  # before the Setup's closing mark `su`
    setup.checks += cc + [E("hp- %d 0/" % x, after="dwv", before="dewv", mn=1, premise=True,
                            quote="the vault's warder %d is dead before the portrait (a gated GM kill, FALLBACK); otherwise the portrait's use is a fight" % x)
                          for x in (9041, 9042)]
    steps = [setup]
    # VA1 / VA2: the portrait
    steps.append(Step("Portrait", "The Dark Keeper portrait is clicked, then used again: one keeper in all, the Vault DONE (VA1, VA2)",
                      GM_OFF + [mark("v1"), click_object(43130, "a player's click on the portrait 43130 (the Setup is in the vault)"), w(7)] + idat(1, 3, "v1d", "x")[0] +
                      [mark("v1e"), say(".gm on")] + NAMEPLATE("np1") + [say(".go object 43130", "FALLBACK, setup: back to the portrait"), w(5),
                       mark("v2"), use_object(43130, "the portrait used a second time"), w(7), mark("v2e")] + NAMEPLATE("np2"),
                      [E(KEEPERS[0], after="v1", before="v1e", mn=1, any_=KEEPERS[1:] + ["go+ %d " % g for g in range(164820, 164826)],
                         quote="VA1: one of six Dark Keepers 9437-9443 is summoned with his nameplate 164820-164825 (`obj:119-180`, gameobject_scripts 43130, `rows:975-994`); "
                               "Zimrel and Ofgut stand 340-360 yd off, out of sight (r325 w1: nameplate 164823 at 06:39:47.944, no keeper seen), so the nameplate is his twin"),
                       idat(1, 3, "v1d", "VA1: the Vault is DONE: `.debug instancedata 1` = 3 (`obj:119-180`)")[1],
                       E(KEEPERS[0], after="v1", before="v2e", mn=0, mx=1, per_unit=True, any_=KEEPERS[1:],
                         quote="VA2: never a second keeper (`obj:119-180`; the second use does nothing, `rows:17-18`, DECISIONS 4); one in sight at most, the nameplate count below is the read"),
                       E("Dark Keeper Nameplate", "chat", after="np1", within=3, mn=1, mx=1, quote="VA1: the keeper's nameplate GO (164820-164825) stands in the vault after the first use (`obj:119-180`, `rows:975-994`; a12)"),
                       E("Dark Keeper Nameplate", "chat", after="np2", within=3, mn=1, mx=1, quote="VA2: still one nameplate after the second use (a12)")]))
    # CO1 / CO2: the coffers
    # review 2026-11-09: b289d's premises carried (data 7 and 8 = 0, the secret door shut), and its `no Doomgrip before the twelfth door`
    p7, k7 = idat(7, 0, "cp7", "CO1 premise: the relic coffers are not started: `.debug instancedata 7` = 0 (b289d)", premise=True)
    p8, k8 = idat(8, 0, "cp8", "DG4 premise: the Doomgrip encounter is not started: `.debug instancedata 8` = 0 (b289d)", premise=True)
    pd, kd = door(43094, 1, "cpd", "DG4 premise: the secret door 174553 (db guid 43094) is shut before Doomgrip dies (b289d)", premise=True)
    acts = p7 + p8 + pd + [mark("c0")]
    chk = [k7, k8, kd]
    for i, (g, x, y) in enumerate(COFFERS, 1):
        acts += [say(".go xyz %.2f %.2f -49.0 230" % (x, y), "FALLBACK, setup: the shortest legal way to door %d (a hop beside it)" % g), w(2), mark("c%d" % i), use_object(g, "a player's use of relic coffer door %d" % g), w(2)]
        if i in (1, 6, 11):
            a_, c_ = idat(7, 0, "ci%d" % i, "CO1: after door %d the coffers' data stays 0: the C++ counts the doors apart (`m_uiRelicCofferDoorCount`, `inst:834-841`; IN_PROGRESS and SPECIAL never reach slot 7), "
                                           "the rows count in their own slot 46 (`rows:972`); only the twelfth writes 3 (b289d read 0 after eleven)" % i)
            acts += a_
            chk.append(c_)
    a12, c12 = idat(7, 3, "ci12", "CO1: the twelfth door: the coffers are DONE: `.debug instancedata 7` = 3 (`inst:838-839`, `rows:973`)")
    acts += [mark("c12e"), w(3)] + a12 + [say(".go xyz 797.78 -349.00 -49.0 230", "FALLBACK, setup: beside door 15329"), w(2), mark("c13"), use_object(15329, "a 13th use of a door"), w(3), mark("c13e")]
    chk += [c12, F("seen 9476 hp", after="c0", before="c12", quote="CO2: no Doomgrip before the twelfth door (`obj:325-351`, `rows:973-974`; b289d)")]
    steps.append(Step("Coffers", "Twelve relic coffer doors are used (the count, then Doomgrip with his yell), then a 13th (CO1, CO2)", acts,
                      chk + [E("moutain hearth", "chat", after="c12", before="c12e", mn=1, quote="CO2: the twelfth door: the hard-coded yell \"Don't let them take the moutain hearth!\" (`obj:343`, BRD2 item 26; rows 230102 keeps the spelling)"),
                             E("seen 9476 hp", after="c12", before="c12e", mn=1, quote="CO2: ... and Doomgrip 9476 stands at 819.45 -348.96 (`obj:343`, `rows:970-974`)"),
                             E("seen 9476 hp", after="c0", before="c13e", mn=1, mx=1, per_unit=True, quote="CO2: only one Doomgrip in all, the 13th door gives none (`obj:325-351`, BRD2 item 24: a door after DONE does nothing)")]))
    la, lc = level_read(n, "dg")
    # r325 (w1 06:41:32 `same-level off dz=0.7 d=23.0`, Doomgrip at 820.7 -347.5, One at the 13th door 15329): a hop beside him first
    steps.append(Step("Doomgrip", "Doomgrip is on One: the world proof at him (W2)",
                      [say(".go xyz 812.50 -348.50 -49.0 230", "FALLBACK, setup: beside Doomgrip's stand 819.45 -348.96 (the 13th door is 23 yd off)"), w(2)] + lab_proof(n, "dg") + la, w2_sv(["npc_watchman_doomgripAI", RW], n, "dg") + lc, control=True))
    w1 = [E("attack start by 8905 on", after="pdg", before="pedg", mn=1, quote="DG1: the Warbringer Constructs 8905 within 20 yd attack (`obj:361-436`, `rows:468-471`)"),
          sp("DG3", e, 11971, 0.5, 1.5, "Sunder Armor 11971 at 1 s (`obj:361-436`, `rows:468-471`)", since="pdg")]
    steps.append(pull_at("dg", n, e, 14, w1, "Doomgrip is pulled as a player: the constructs join, Sunder Armor (DG1, DG3)"))
    steps.append(push_step(n, e, 48, 3, [E("spell 15504 by 9476", after="h3", before="h3x", mn=1, quote="DG2: under 51 % his potion 15504 (`obj:415`, `rows:468-471`)"),
                                         E("hp+ 9476 ", after="h3", before="h3x", mn=1,
                                           quote="DG2: the potion heals Doomgrip himself on both modes: 15504 is self-only, so the heal lands on him whatever the packet's target "
                                                 "(REVIEW-brd2 item 17; rows 947612 casts on self, target_type 6, so the packet target equals the C++)")],
                           "Doomgrip falls under 51 %: the potion heals him (DG2)", "Health push to 48 %"))
    dd, dc = door(43094, 0, "dg4", "DG4: his death opens the secret door 174553 (`inst:865-869`, `rows:468-471`)")
    i8, c8 = idat(8, 3, "dg8", "DG4: the Doomgrip encounter is DONE: `.debug instancedata 8` = 3")
    k = out_at("dg", n, e, "Doomgrip dies to a gated GM kill (DG4)", checks=[dc, c8])
    k.actions += i8 + dd
    steps.append(k)
    hd = ("Measures W2 (at Stilgiss, at Doomgrip), X1, VA1, VA2, CO1, CO2, DG1-DG4. The portrait (43130) and the twelve doors (the db guids of the gameobject_scripts rows "
          "`rows:1335-1346`: open check 6.4) are used by the player, each from a hop beside it; the door positions are the base spawns. Slot 7 stays 0 until the "
          "twelfth door on both modes (the counts are the C++'s member and the rows' slot 46, not asserted). DG2 reads the heal on Doomgrip (`hp+ 9476`): 15504 is "
          "self-only, so the rows' packet target (947612, target_type 6 = self since brd-rows) is the same as the C++; no expect_fail.")
    add(Card("brd-vault", "Doomgrip", "Blackrock Depths: the Vault -- the portrait, the relic coffers, Doomgrip (VA1, VA2, CO1, CO2, DG1-DG4)",
             finish(steps[0], steps[1:]), 600, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash="keep",
             trash_why="the vault's constructs stay (DG1 reads them joining); the trash at the vault's mouth is cleared and the warders Stilgiss and Verek are killed in the Setup (review r324)"))


card_vault()

GOSSIP_LUA = ("function trthas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do if string.find(o[i], label, 1, true) then n = n + 1 end end return n end "
              "function trtpick(label) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do if string.find(o[i], label, 1, true) then SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end return 'no option ' .. label end return 'helpers'")

# ---------------------------------------------------------------- brd-hurley
KEGS = (43097, 43098, 43099)


def card_hurley():
    n, e = "Hurley Blackbreath", 9537
    setup = setup2(46619, 9543, "Ribbly Screwspigot", [RW], clear="none",
                   text="Setup: one server scene at Ribbly Screwspigot (a new instance; the bar's own stay; base unit), the world proof (W2) and the level read")
    i0, c0 = idat(6, 0, "k0", "HU1: before the kegs the Thunderbrew data is 0: `.debug instancedata 6` = 0 (premise)", premise=True)
    acts = [say(".gm off", "FALLBACK, a GM read is over: the player clicks the kegs"), w(1), say(".gm visible on"), w(1)]
    acts += [say(".gm on"), w(1)] + i0 + [say(".go object 43097", "FALLBACK, setup: the shortest legal way to the first keg"), w(4)]
    acts += [say(".gm off"), w(1), say(".gm visible on"), w(1), w(330, "past the client's 5-minute idle mark (B101): a click after it must still work")]
    for i, k in enumerate(KEGS):
        if i:
            acts += [say(".gm on"), w(1), say(".go object %d" % k, "FALLBACK, setup: the next keg"), w(3), say(".gm off"), w(1), say(".gm visible on"), w(1)]
        acts += ([mark("idl")] if i == 0 else []) + ([mark("kg3")] if i == 2 else []) + [click_object(k, "a player's click on the Thunderbrew keg %d (HU5: after 330 s with no input)" % k), w(6)]
    acts += [mark("kge")]
    i3, c3 = idat(6, 3, "k4", "HU1: the third keg: the Thunderbrew data is DONE: `.debug instancedata 6` = 3 (`obj:197-235`, `inst:849-856`)")
    acts += i3
    chk = [c0,
           F(TXT[-1230069], "chat", after="k0", before="kg3", quote="HU1: no Hurley yell after the first or second keg (`obj:197-235`)"),
           E(TXT[-1230069], "chat", after="kg3", within=10, mn=1, quote="HU1: the third keg: Hurley's yell \"%s\" (-1230069, `obj:197-235`, `rows:959-967`)" % TXT[-1230069]),
           E("seen 9537 hp", after="kg3", before="kge", mn=1, quote="HU1: Hurley 9537 is summoned (`obj:197-235`, kegs `rows:1328-1372`)"),
           E("seen 9541 hp", after="kg3", before="kge", mn=4, mx=4, per_unit=True, quote="HU1: ... with four Blackbreath cronies 9541 (`obj:197-235`)"),
           F("You are now AFK", "chat", after="idl", before="kge", quote="HU5: the idle player is not set AFK by the driver (B101, a click after 5.5 min must work)"),
           F("You must be standing", "chat", after="idl", before="kge", quote="HU5: a click after 5.5 min is not refused SPELL_FAILED_NOT_STANDING (B101)"),
           c3]
    keg = Step("Kegs", "Three Thunderbrew kegs are clicked by the player after 330 s with no input: the count, Hurley and four cronies (HU1, HU5)", acts, chk)
    w1 = [Wc("HU2", e, TXT[-1230070], 0, 1, "his pull yell \"%s\" (-1230070, `obj:244-314`, `rows:486-491`)" % TXT[-1230070], since="ph"),
          st("HU3", e, 9573, 4.5, 5.5, "Flame Breath 9573 cast start at 5 s (`obj:244-314`, `rows:486-491`)", since="ph")]
    pull = pull_at("h", n, e, 8, w1, "Hurley is pulled by One: his yell (HU2) and Flame Breath (HU3); no Drunken Rage at full health (HU4)")
    pull.checks.append(F("spell 14872 by 9537", after="ph", before="peh", quote="HU4: no Drunken Rage 14872 above 30 % health, during the pull (`obj:244-314`; ar02k8)"))
    push = push_step(n, e, 28, 1, [E("spell 14872 by 9537", after="h1", before="h1x", mn=1, mx=1,
                                     quote="HU4: under 30 % Drunken Rage 14872 once (`obj:244-314`, `rows:486-491`)")],
                     "Hurley falls under 30 %: Drunken Rage once (HU4)", "Health push to 28 %")
    kill = out_at("h", n, e, "Hurley dies to a gated GM kill", step="Death: Hurley")
    hd = ("Measures W2 (at Ribbly), X1, HU1-HU5. The kegs are clicked by One with GM off (a locked object is opened by the lock's spell; B81 / B101: a click after "
          "5.5 min with no input must still work) after a 330 s idle wait: that is HU5's idle click. Hurley then walks a three-point path and attacks (`obj:244-314`). "
          "The walk's home leg (MoveTargetedHome) is read by the idle click not stopping the server (the run goes on).")
    add(Card("brd-hurley", "Hurley-Blackbreath", "Blackrock Depths: Hurley Blackbreath and the kegs -- the count, the yell, Flame Breath, Drunken Rage, the idle click (HU1-HU5)",
             finish(setup, [keg, pull, push, kill]), 720, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash="keep",
             trash_why="the bar's patrons stay (neutral until Plugger); nothing fights One until Hurley's cronies, who are Hurley's own"))


card_hurley()


# ---------------------------------------------------------------- brd-argelmach
def card_argelmach():
    n, e = "Golem Lord Argelmach", 8983
    setup = setup2(45931, e, n, ["npc_golem_lord_argelmachAI", RW], clear="none",
                   text="Setup: one server scene at Golem Lord Argelmach (a new instance; his protectors stay), the world proof (W2) and the level read")
    src = "`obj:442-520`, `rows:472-476`"
    w1 = [E("attack start by 8906 on", after="p", before="pe", mn=3, per_caster=True, any_=["attack start by 8907 on"],
            quote="AR1: the protectors within 80 yd (Ragereaver Golems 8906, Wrath Hammer Constructs 8907) attack One: three or more (%s)" % src),
          sp("AR2", e, 15507, 0, 5, "Lightning Shield 15507 at once, after his run to 846.8 16.28 (%s)" % src),
          sp("AR2", e, 15605, 1.5, 6, "Shock 15605 first at 2 s, widened by the run (%s)" % src),
          sp("AR2", e, 15305, 4.5, 9, "Chain Lightning 15305 first at 5 s, widened by the run (%s)" % src)]
    pull = pull_at("", n, e, 12, w1, "Argelmach is pulled by One: he runs to 846.8 16.28, the protectors attack, his spells (AR1, AR2)")
    i1, c1 = idat(10, 1, "ar1", "AR1: Argelmach IN_PROGRESS: `.debug instancedata 10` = 1 (`obj:442-520`, `inst:889-900`)")
    pull.actions += i1
    pull.checks.insert(1, c1)
    i3, c3 = idat(10, 3, "ar3", "AR3: his death sets Argelmach DONE: `.debug instancedata 10` = 3 (`obj:442-520`, `rows:472-476`)")
    kill = out_at("", n, e, "Argelmach dies to a gated GM kill: DONE (AR3)", checks=[c3])
    kill.actions += i3
    hd = ("Measures W2, X1, AR1-AR3. His protectors are Ragereaver Golems 8906 and Wrath Hammer Constructs 8907 within 80 yd (b289x). The first casts are read in "
          "widened windows because Aggro sends him to 846.8 16.28 first (`obj:442-520`). The protectors' count (three) is the SHEET row's floor: six spawns stand within 80 yd of his spot (1172611-1172616, 6-73 yd; 47256 is out at 81.6), static, called on both modes (`inst:868-876`, rows 898311 `rows:839-840`); three keeps the floor two near golems plus one called from afar.")
    add(Card("brd-argelmach", "Argelmach", "Blackrock Depths: Golem Lord Argelmach -- the run, the protectors, his spells, DONE (AR1-AR3)",
             finish(setup, [pull, kill]), 170, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash="keep",
             trash_why="his protectors stay by design (AR1 reads them attacking); nothing else is near"))


card_argelmach()


# ---------------------------------------------------------------- brd-ribbly
def card_ribbly():
    n, e = "Ribbly Screwspigot", 9543
    cr = "Ribbly's Crony"
    setup = setup2(46619, e, n, [RW], clear="none", dist=3, text="Setup: one server scene at Ribbly Screwspigot (a new instance; his cronies stay), the world proof (W2: base unit) and the level read")
    a0, c0 = idat(9, 0, "r0", "RI1: before the family line Ribbly is not DONE: `.debug instancedata 9` = 0 (premise)", premise=True)
    steps = [setup]
    pre = [pick(cr, every=0.5, mx=16), w(0.5), mark("rx0"), say(".npc info", "FALLBACK, a GM read: the crony's faction"), w(2)] + a0
    steps.append(Step("Rest", "Ribbly and his cronies at rest: the cronies faction 35, data 9 = 0 (premise)", pre,
                      [E("Faction Template: 35.", "chat", after="rx0", within=3, mn=1, premise=True, quote="RI1: a crony is faction 35 at rest (b289x, `rows:2158-2170`); premise"), c0]))
    # the family line (the quest 4136 opens it: gossip option 1970/0 under condition 4136)
    acts = [SELF_PICK, w(0.5), say(".quest add 4136", "FALLBACK, setup: the option \"Your family says hello\" needs the quest 4136 (gossip_menu_option 1970/0, condition 4136)"), w(1)] + GM_OFF
    acts += [lua(GOSSIP_LUA, "the gossip helpers: count and pick an option by its label (GetGossipOptions)"), mark("g0"), click(46619, "a player's click on Ribbly"), until("return GossipFrame:IsVisible()", every=1, mx=8),
             lua("return 'family=' .. trthas('Your family says hello')"), w(1), lua("return trtpick('Your family says hello')"), w(3)]
    acts += [pick(cr, every=0.5, mx=16), w(0.5), mark("rx1"), say(".npc info", "FALLBACK, a GM read: the crony's faction"), w(2)]
    a1, c1 = idat(9, 3, "r1", "RI1: the family line: Ribbly DONE: `.debug instancedata 9` = 3 (`inst:870-888`, `rows:2158-2170`)")
    acts += a1
    steps.append(Step("Family line", "The player takes Ribbly's \"Your family says hello\" line: the cronies turn faction 14, Ribbly is DONE (RI1)", acts,
                      [E("family=1", "lua", after="g0", within=15, mn=1, premise=True, quote="RI1: Ribbly offers the line with the quest 4136 held (b289x); premise"),
                       E("Faction Template: 14.", "chat", after="rx1", within=3, mn=1, quote="RI1: a crony is faction 14 after the line (`inst:870-888`, BRD2 item 16)"), c1]))
    # his own fight, a second scene (the data is 3 already: BA11 reads the spell once and the death)
    steps.append(scene_step("r", 46619, e, n, [RW], clear="none", dist=3))
    bs = boss_steps("r", n, e, 22, [sp("BA11", e, 9080, 4.5, 14.5, "Ribbly's list spell 9080, first cast 5-14 s then every 5-14 s (base `creature_spells` 95430; %s)" % BASE_SRC, since="pr")])
    # r345 (brd-ribbly r325 i3-20261109-063104/..-064337 and i2 ..-071045: abort `no attack start by 9543 within 10 s`, Faction Template 35 at rest): the family
    # line made him hostile (faction 14, an attack at 06:44:32.693) but the Pull's scene is fresh = true, so he was back at 35. Two legal ways: pull in the
    # pick's instance, or repeat the pick in the Pull scene. The first would leave his attack start BEFORE the pull's mark `pr` (the wait for
    # `attack start by 9543` after `pr` would never see it), so the shorter correct one is the repeat: the pick is said right after `.gm off`, inside the
    # pull's own mark window, and its attack start is the one the pull waits for.
    pull = bs[0]
    at = 2 + len(GM_OFF)  # after the mark `pr`, CS_ARM and `.gm off` / `.gm visible on` of engage_here
    pull.actions[at:at] = [lua(GOSSIP_LUA, "the gossip helpers"), mark("g2"), click(46619, "a player's click on Ribbly (the pick again, r345)"),
                           until("return GossipFrame:IsVisible()", every=1, mx=8), lua("return 'family2=' .. trthas('Your family says hello')"), w(1),
                           lua("return trtpick('Your family says hello')"), w(3)]
    pull.checks.append(E("family2=1", "lua", after="g2", within=20, mn=1, premise=True,
                         quote="RI1: Ribbly offers the line again in the Pull's fresh instance (r345); premise"))
    steps += bs
    return steps, n, e


def _ribbly_finish(steps, n, e):
    return steps


card_ribbly_steps = card_ribbly()
_s, _n, _e = card_ribbly_steps
_d9, _c9 = idat(9, 3, "r9", "BA11: his death: `.debug instancedata 9` = 3 (RI1, `inst:870-888`)")
_s[-1].actions += _d9
_s[-1].checks.append(_c9)
add(Card("brd-ribbly", "_dungeon", "Blackrock Depths: Ribbly Screwspigot -- the family line, the cronies, his own fight (RI1, BA11)",
         finish(_s[0], _s[1:]), 330, SP_COVERS,
         ["Measures W2, X1, RI1, BA11. The family line needs the quest 4136 (gossip option 1970/0, condition 4136): `.quest add 4136` is the SETUP of that step. The cronies "
          "10043 (db guids 46616-46618) turn faction 14. His own fight is read in a second scene: the data is already 3 after the line."],
         setup_reason=SETUP_WHY, trash="keep", trash_why="his three cronies stay (RI1 reads them); the second scene keeps them too (they are friendly until he is DONE)"))


# ---------------------------------------------------------------- brd-flamelash
RUNES = (15547, 15550, 15552, 15577, 15629, 15642, 17124)


def _rune_reads(prefix, state, what):
    acts, chk = [], []
    for i, g in enumerate(RUNES):
        a, c = door(g, state, "%s%d" % (prefix, i), "%s: the rune %d %s (`inst:953-983`, `rows:2198-2266`)" % (what, g, "used (open)" if state == 0 else "at rest (shut)"))
        acts += a
        chk.append(c)
    return acts, chk


def card_flamelash():
    n, e = "Ambassador Flamelash", 9156
    setup = setup2(47778, e, n, [RW], clear="none", text="Setup: one server scene at Ambassador Flamelash (a new instance; his room stays), the world proof (W2: base unit) and the level read")
    f0, fc0 = idat(43, 0, "f0", "FL1: before the pull Flamelash is not started: `.debug instancedata 43` = 0 (premise)", premise=True)
    ra, rc = _rune_reads("rr", 1, "FL1 premise")
    steps = [setup, Step("Rest", "Flamelash at rest: the seven runes are shut and the data 43 is 0 (premise)", f0 + ra, [fc0] + [dict_premise(c) for c in rc])]
    w1 = [E("seen 9178 hp", after="pf", before="pef", mn=1, quote="FL2: a Burning Spirit 9178 is spawned inside 30 s of the pull (`inst:1205-1233`, `rows:575-581`)")]
    pull = pull_at("f", n, e, 36, w1, "Flamelash is pulled: the runes are used and the Burning Spirits come (FL1, FL2)")
    f1, fc1 = idat(43, 1, "f1", "FL1: Flamelash IN_PROGRESS: `.debug instancedata 43` = 1 (`inst:953-983`, `rows:2198-2266`)")
    ua, uc = _rune_reads("ru", 0, "FL1")
    pull.actions += f1 + ua
    pull.checks += [fc1] + uc
    steps.append(pull)
    ev = gm_on() + [w(20), mark("fe0")]
    f2, fc2 = idat(43, 0, "f2", "FL4: after the evade the data 43 is 0 (`inst:953-983`)")
    ea, ec = _rune_reads("re", 1, "FL4")
    steps.append(Step("Evade", "GM on: Flamelash evades: data 43 = 0, the runes reset, the spirits gone (FL4)",
                      ev + f2 + ea + [lua("ClearTarget() TargetByName('Burning Spirit', true) if UnitExists('target') then return 'see Burning Spirit dead=' .. tostring(UnitIsDead('target') and 1 or 0) end return 'see Burning Spirit none'", "the spirits seen at the moment of the read (trtsee inlined: no helper defines it in this card)")],
                      [fc2] + ec + [E("see Burning Spirit", "lua", after="fe0", mn=1, premise=True, quote="premise: the spirit read answered (a reply at all)"), F("see Burning Spirit dead=0", "lua", after="fe0", quote="FL4: no live Burning Spirit after an evade (`inst:953-983`, the spirits are despawned; those in combat stay on DONE)")]))
    steps.append(scene_step("g", 47778, e, n, [RW], clear="none"))
    pull2 = pull_at("g", n, e, 6, [], "Flamelash is pulled again, then killed")
    steps.append(pull2)
    f3, fc3 = idat(43, 3, "f3", "FL4: his death: `.debug instancedata 43` = 3 (`inst:953-983`)")
    ka, kc = _rune_reads("rk", 1, "FL4")
    kill = out_at("g", n, e, "Flamelash dies to a gated GM kill: DONE, the runes reset (FL4)", checks=[fc3] + kc)
    kill.actions += f3 + ka
    steps.append(kill)
    hd = ("Measures W2, X1, FL1, FL2, FL4. The runes are read by `.gobject info` (0 used, 1 at rest). FL3 (the spirits reaching him) is an eyes measure in the SHEET and is "
          "not asserted. A spirit's 15-30 s spawn is read as one `seen 9178` inside the first 36 s of the pull.")
    add(Card("brd-flamelash", "Flamelash", "Blackrock Depths: Ambassador Flamelash -- the runes, the spirits, the evade and the death reset (FL1, FL2, FL4)",
             finish(steps[0], steps[1:]), 420, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash="keep",
             trash_why="his room's own stay; the runes' spirits are Flamelash's own"))


def dict_premise(c):
    c["premise"] = True
    return c


card_flamelash()


# ---------------------------------------------------------------- brd-bridge
def card_bridge():
    n = "Anvilrage Guardsman"
    setup = setup2(90638, 8910, "Blazing Fireguard", [RW, "generic_spell_ai"], clear="trash",
                   text="Setup: one server scene at a Blazing Fireguard by the bridge (a new instance, the trash around cleared), the world proof (W2: base unit) and the level read")
    a0, c0 = idat(33, 0, "b0d", "BR1: the bridge is not crossed: `.debug instancedata 33` = 0 (premise)", premise=True)
    acts = a0 + [say(".go xyz 676 -280 -43.2 230", "FALLBACK, setup: the shortest legal way to the bridge's west end (a hop)"), w(5)] + GM_OFF
    acts += [mark("b1"), walk_to(691.0, -280.0, "a player's walk across the trigger 1786 at 690.5 -280.05 (the trigger does not fire for a GM), and a stop just past it: "
                  "the guard runs to the contact point 683.0 -280.0 and One must stay within its reach (r324, w1-20261109-025840: One walked on to 695.9, 13 yd off, no aggro)"), w(8), mark("b1e")]
    a1, c1 = idat(33, 3, "b2", "BR1: the bridge is DONE: `.debug instancedata 33` = 3 (`obj:526-564`, areatrigger 1786 `rows:1593-1598`)")
    acts += a1 + [walk_to(676.0, -280.0, "back across the trigger"), w(6), walk_to(696.0, -280.0, "and over it again"), w(8), mark("b3e")]
    steps = [setup, Step("Crossing", "The player crosses the bridge trigger: two guards 8891 and their yell, the bridge DONE, no more on a second crossing (BR1)", acts,
                         [c0,
                          E(TXT[-1230043], "chat", after="b1", before="b1e", mn=1, quote="BR1: the guard's yell \"%s\" (-1230043, `obj:526-564`, `rows:995-998`)" % TXT[-1230043]),
                          E("seen 8891 hp", after="b1", before="b1e", mn=2, per_unit=True, quote="BR1: two Anvilrage Guardsmen 8891 are summoned at 642.37 -274.52 and 740.11 -283.34 (`obj:526-564`)"),
                          E("attack start by 8891 on", after="b1", before="b1e", mn=1, quote="BR1: the first guard attacks One (`obj:526-564`; the second follows the first on C++ and charges on the rows, D30: not read)"),
                          E("seen 8891 hp", after="b1", before="b3e", mn=2, mx=2, per_unit=True, quote="BR1: a second crossing summons no more guards (the trigger returns once DONE, `obj:526-564`)"),
                          c1])]
    hd = ("Measures W2, X1, BR1. The trigger does not fire for a GM (`IsGameMaster()` returns false in the trigger, `obj:526-564`): the crossing is a player's. "
          "D30 (the second guard follows on C++, charges on the rows) is not read: only the first guard's attack.")
    add(Card("brd-bridge", "_events", "Blackrock Depths: the Shadowforge bridge -- two guards, the yell, once (BR1)", finish(steps[0], steps[1:]), 150, SP_COVERS, [hd],
             setup_reason=SETUP_WHY, trash_why="the trash within 60 yd of the Fireguard is despawned by the scene: only the trigger's two guards fight One"))


card_bridge()


# ---------------------------------------------------------------- brd-kharan
KH_SRC = "`obj:33-113`, menus 902100-902108 `rows:1419-1592`"
KH_PATH_4342 = ["All is not lost, Kharan!", "So what happened?", "Continue...", "So you suspect", "Continue with your story", "Indeed.", "The door is open, Kharan"]
KH_PATH_4001 = ["I need to know where the princess are, Kharan!", "Gor'shak is my friend", "Not enough, you need to tell me more.", "So what happened?",
                "Continue...", "So you suspect", "Continue with your story", "Indeed.", "The door is open, Kharan"]
KH_DONE_LUA = ("local n = GetNumQuestLogEntries() for i = 1, n do local t, l, tg, hd, co, c = GetQuestLogTitle(i) if not hd then return 'kq=' .. tostring(c) end end return 'kq=none'")


def _kharan_chain(tag, quest, path, last_label):
    # r324 (w1-20261109-025840): `.quest add` answered "Player not found!" with Kharan selected: the player is selected first; the mark sits before the helpers' lua
    acts = [SELF_PICK, w(0.5), say(".quest add %d" % quest, "FALLBACK, setup: the player holds quest %d (the option's condition, `obj:33-113`)" % quest), w(1)] + GM_OFF
    acts += [mark("k" + tag), lua(GOSSIP_LUA, "the gossip helpers"), click(47626, "a player's click on Kharan Mighthammer"),
             until("return GossipFrame:IsVisible()", every=1, mx=8)]
    chk = [E("helpers", "lua", after="k" + tag, within=15, mn=1, premise=True, quote="the gossip helpers are defined (premise)")]
    for i, lab in enumerate(path):
        acts += [lua("return 'o%s%d=' .. trthas(%s)" % (tag, i, jstr(lab)), "the menu %d offers the option \"%s\"" % (i + 1, lab)), w(0.5)]
        chk.append(E("o%s%d=1" % (tag, i), "lua", after="k" + tag, within=60, mn=1,
                     quote="KH1: the menu %d (text %d, %s) offers \"%s\"" % (i + 1, (2473 if i == 0 else 2474 + i - (1 if quest == 4342 else 0)), KH_SRC, lab)))
        acts += [lua("return trtpick(%s)" % jstr(lab)), w(2.5), lua("return 'gt%s%d=' .. tostring(GetGossipText())" % (tag, i), "recorded: the menu's text, not asserted")]
    acts += [w(2), lua(KH_DONE_LUA, "the quest log's credit: the quest the player holds is complete"), w(1)]
    chk.append(E("kq=1", "lua", after="k" + tag, within=75, mn=1,
                 quote="KH2: the last pick credits the quest the player holds (%d), whatever his team (`obj:106-109`, BRD2 item 15)" % quest))
    return acts, chk


def card_kharan():
    n, e = "Kharan Mighthammer", 9021
    setup = setup2(47626, e, n, ["npc_kharan_mighthammer", RW], clear="none", text="Setup: one server scene at Kharan Mighthammer (a new instance), the world proof (W2) and the level read")
    a0 = GM_OFF + [lua(GOSSIP_LUA, "the gossip helpers"), mark("k0"), click(47626, "a player's click on Kharan Mighthammer, neither quest held"),
                   until("return GossipFrame:IsVisible()", every=1, mx=8),
                   lua("return 'k0 lost=' .. trthas('All is not lost') .. ' princess=' .. trthas('I need to know where the princess')", "neither quest option is offered"), w(1),
                   lua("CloseGossip() return 'closed'"), w(1)]
    c0 = [E("k0 lost=0 princess=0", "lua", after="k0", within=15, mn=1,
            quote="KH1: without quest 4342 or 4001 Kharan offers neither option (`obj:52-62`, the conditioned options of menu 902100 `rows:1485-1495`; a12)")]
    a1, c1 = _kharan_chain("a", 4342, KH_PATH_4342, None)
    steps = [setup, Step("Without the quest", "Neither quest held: Kharan offers neither option (KH1)", a0, c0),
             Step("Quest 4342", "With quest 4342 held the menus 1-7 are offered in turn and the last pick credits the quest (KH1, KH2)", a1, c1)]
    hd = ("Measures W2, X1, KH1, KH2. W2 reads Kharan's ScriptName (he has no C++ AI class, `obj:583-588`). The menu text ids 2473-2482 are the C++'s `SEND_GOSSIP_MENU` ids (`obj:33-113`); the client shows the option labels, not the ids: each menu is "
          "read by the option the next menu offers, and the text is recorded in the lua log. KH2 reads that the quest held is credited: the quest log's first quest is complete. "
          "Quest 4342 is Alliance (One); quest 4001 is Horde only and is held by Orko in brd-kharan-horde, so a team-based credit would fail one of them. [setup] clears 4001 too: One's earlier runs held it, and the step `Without the quest` needs neither held.")
    add(Card("brd-kharan", "_events", "Blackrock Depths: Kharan Mighthammer -- the menus and the credit by the quest held, Alliance (KH1, KH2)", finish(steps[0], steps[1:]), 150, SP_COVERS, [hd],
             setup_reason=SETUP_WHY, setup={"quests_absent": [4342, 4001]}, trash="keep", trash_why="no unit fights One: the card only talks to Kharan"))
    # the Horde half: quest 4001 (Commander Gor'shak to Thrall, Horde only) is held by Orko, who plays alone
    hsetup = setup2(47626, e, n, ["npc_kharan_mighthammer", RW], clear="none", text="Setup: one server scene at Kharan Mighthammer (a new instance), the world proof (W2) and the level read")
    a2, c2 = _kharan_chain("b", 4001, KH_PATH_4001, None)
    hsteps = [hsetup, Step("Quest 4001", "With quest 4001 held the other path is offered and the last pick credits it (KH1, KH2)", a2, c2)]
    hhd = ("Measures W2, X1, KH1, KH2 for the Horde path of Kharan Mighthammer. The card plays Orko, the level 60 Orc Warrior (`[env] party = [\"Orko\"]`, Horde, alone: a Horde lead takes no bots): quest 4001 "
           "(Commander Gor'shak to Thrall) is Horde only. The menu text ids 2473-2482 are the C++'s `SEND_GOSSIP_MENU` ids (`obj:33-113`); each menu is read by the option the next menu offers. "
           "KH2 reads that the quest held (4001) is credited: the quest log's first quest is complete.")
    add(Card("brd-kharan-horde", "_events", "Blackrock Depths: Kharan Mighthammer -- the Horde path and the credit by the quest held, Orko (KH1, KH2)", finish(hsteps[0], hsteps[1:]), 130, SP_COVERS, [hhd],
             party=("Orko",), setup_reason=SETUP_WHY, setup={"quests_absent": [4001]}, trash="keep", trash_why="no unit fights Orko: the card only talks to Kharan"))


card_kharan()


# ---------------------------------------------------------------- brd-lyceum
def card_lyceum():
    n, e = "Magmus", 9938
    setup = setup2(47477, e, n, ["boss_magmusAI", RW], clear="none", text="Setup: one server scene at Magmus (a new instance), the world proof (W2) and the level read")
    y = TXT[-1230052]
    p0, pc0 = idat(4, 0, "l0", "LY1: before the braziers the Lyceum is NOT_STARTED: `.debug instancedata 4` = 0 (premise)", premise=True)
    da, dc = door(15540, 1, "ld0", "LY2 premise: the north golem door is shut before the Lyceum is done", premise=True)
    db_, dc2 = door(15651, 1, "ld1", "LY2 premise: the south golem door is shut", premise=True)
    steps = [setup, Step("Rest", "The Lyceum at rest: data 4 = 0, the golem doors shut (premise)", p0 + da + db_, [pc0, dc, dc2])]
    a1, c1 = idat(4, 1, "l1", "LY1: the first brazier use: the Lyceum is IN_PROGRESS: `.debug instancedata 4` = 1 (`obj:17-27`, `inst:810-828`, brazier scripts `rows:1328-1372`)")
    a3, c3 = idat(4, 3, "l3", "LY1: a second use of the same brazier: the Lyceum is DONE: `.debug instancedata 4` = 3 (BRD2 item 13)")
    d1, k1 = door(15540, 0, "ld2", "LY2: DONE opens the north golem door 15540 (`inst:810-828`, `rows:1364-1372`)")
    d2, k2 = door(15651, 0, "ld3", "LY2: ... and the south golem door 15651")
    a4, c4 = idat(4, 3, "l4", "LY1/LY2: a brazier used after DONE changes nothing: data 4 stays 3 (BRD2 item 13)")
    s1, sk1 = door(15540, 1, "lu1", "LY1: after one use the north golem door 15540 is still shut (IN_PROGRESS opens nothing; b289l)")
    s2, sk2 = door(15651, 1, "lu2", "LY1: ... and the south golem door 15651")
    acts = [say(".go object 15229", "FALLBACK, setup: the shortest legal way to the brazier 15229"), w(5), mark("u1"), use_object(15229, "a player's use of the Shadowforge brazier 15229"), w(2)] + a1 + s1 + s2
    acts += [mark("u2"), use_object(15229, "the same brazier used again"), w(3), mark("u2e")] + a3 + d1 + d2
    acts += [mark("u3"), use_object(15229, "a brazier used after DONE"), w(3)]
    # r324 (w1-20261109-025840): the chat had no line in u3..u3e, so the forbid below could not be judged: the barrier's `.gps` reply is that line
    acts += barrier("kbu3", "FALLBACK, a GM read: the chat speaks inside the forbid's window (an absence needs a live log)") + [mark("u3e")] + a4
    chk = [c1, sk1, sk2, c3, k1, k2, c4,
           F(y, "chat", after="u1", before="u2", quote="LY1: the first use (IN_PROGRESS) yells nothing (`inst:810-828`; b289l)"),
           E(y, "chat", after="u2", before="u2e", mn=1, mx=1, quote="LY2: Magmus yells \"%s\" (-1230052) once when the Lyceum is DONE (`inst:810-828`, `rows:1328-1372`)" % y),
           F(y, "chat", after="u3", before="u3e", quote="LY2: a brazier used after DONE yells nothing more (BRD2 item 13)")]
    steps.append(Step("Braziers", "The player uses a brazier twice and a third time: IN_PROGRESS, DONE with the yell once and the golem doors open, then nothing (LY1, LY2)", acts, chk))
    hd = ("Measures W2, X1, LY1, LY2. The Lyceum is data 4; DONE opens the two golem doors 15540 / 15651 (`rows:1364-1372`, `inst:810-828`) and Magmus yells once (BRD2 item 13). "
          "The brazier is used by `use` (a GameObject use; the brazier is not locked). LY3 (the Reservists' respawn delay) is four days: not observable.")
    add(Card("brd-lyceum", "_events", "Blackrock Depths: the Lyceum braziers -- IN_PROGRESS, DONE, the yell once, the doors (LY1, LY2)", finish(steps[0], steps[1:]), 170, SP_COVERS, [hd],
             setup_reason=SETUP_WHY, trash="keep", trash_why="no unit fights One: Magmus stays asleep, the card only uses the braziers"))


card_lyceum()


# ---------------------------------------------------------------- brd-load
def card_load():
    n, e = "Magmus", 9938
    setup = setup2(47477, e, n, ["boss_magmusAI", RW], clear="none", text="Setup: one server scene at Magmus (a new instance), the world proof (W2) and the level read")
    i50, c50 = idat(50, 0, "x50", "IN4: an unknown data type reads 0 and the world stays up: `.debug instancedata 50` = 0 (`inst:1016-1073`, IN4)")
    steps = [setup, Step("Unknown data", "An unknown instance data type reads 0 (IN4)", i50, [c50])]
    acts = [say(".go object 15229", "FALLBACK, setup: the shortest legal way to the brazier"), w(5), use_object(15229, "brazier use 1"), w(2), use_object(15229, "brazier use 2"), w(3)]
    # r324: the brazier is 158.8 yd from Magmus, out of the client's sight (`.die` needs the selection): onto his spot first
    # r345 (brd-load i2-20261109-063106/..-070516 wire 07:06:34.951): Magmus died to `.die` from rest, so IN_PROGRESS's DoResetDoor and DONE's DoOpenDoor ran
    # in one tick and the open was skipped (ScriptedInstance.cpp:52-64). He is pulled as a player and fought 4 s first, then killed by the gated `.die`.
    acts += hop(47477, "Magmus") + engage_here("Magmus", 9938, mk="plm", ma="alm") + [hold_until("trtA", 4)] + kills([("Magmus", 9938)], "lm", 3) + gm_on() + hop(47703, "Plugger Spazzring", "pg0") + kills([("Plugger Spazzring", 9499)], "lp", 3)
    steps.append(Step("DONE slots", "The Lyceum, the Iron Hall and Plugger are brought to DONE by play (the brazier twice, Magmus pulled and killed in his fight, Plugger's gated kill)", acts,
                      [E(att(9938), after="plm", before="dlm", mn=1, premise=True, quote="Magmus fights One before his gated kill (r345); otherwise cannot judge"),
                       E("hp- 9938 0/", after="dlm", before="delm", mn=1, premise=True, quote="the gated kill landed (premise)"),
                       E("hp- 9499 0/", after="dlp", before="delp", mn=1, premise=True, quote="Plugger's gated kill landed (premise)")]))
    p, pc = idat(5, 3, "z5", "premise: the Iron Hall is DONE before the absence: `.debug instancedata 5` = 3", premise=True)
    gdoors = []
    chk0, acts0 = [pc], list(p)
    for g, nm in ((15540, "north golem door"), (15651, "south golem door"), (35820, "throne door")):
        # r345 review: the premise read ends at its own read too (the 07:06:54 false green was a later reply counted here)
        a, c = door(g, 0, "zd%d" % g, "IN5 premise: the %s %d is open before the absence" % (nm, g), premise=True, end=True)
        acts0 += a
        chk0.append(c)
    steps.append(Step("Before", "The doors are open before the absence (premise)", acts0, chk0))
    away = [say(".go xyz 1380 -659 -92 230", "FALLBACK, setup: One goes far from the doors for 4 minutes (the grid unloads; the instance stays)"), w(5), w(240), say(".go creature 47477", "FALLBACK, setup: back to Magmus' side"), w(10)]
    acts1, chk1 = list(away), []
    for g, nm in ((15540, "north golem door"), (15651, "south golem door"), (35820, "throne door")):
        # r345 (brd-load r325 i2 ..-070516): a false 15651 green, its own reply (07:06:54 "GO State: 1") missed and the throne's read 2 s on counted; the window ends at its own mark
        a, c = door(g, 0, "ld%d" % g, "IN5: after 4 minutes away the %s %d loads open (`inst:379-435`, `rows:2347-2364`)" % (nm, g), end=True)
        acts1 += a
        chk1.append(c)
    acts1 += [say(".go creature 46621", "FALLBACK, setup: beside a Grim Patron"), w(8), pick("Grim Patron", every=0.5, mx=16), w(0.5), mark("pt0"), say(".npc info", "FALLBACK, a GM read: the patron's faction"), w(2)]
    chk1.append(E("Faction Template: 54.", "chat", after="pt0", within=3, mn=1, quote="IN6: after 4 minutes away with Plugger DONE a Grim Patron loads hostile, faction 54 (`inst:299-304`, `inst:332-336`, hook `rows:2001`, patrons 2300059; PT3)"))
    bd, bk = door(15298, 0, "lbd", "IN5: in the bar after 4 minutes away the bar door 15298 loads open: Plugger is DONE (`inst:404-409`, `rows:2364` Nagmara or Plugger done; b289o)")
    acts1 += bd
    chk1.append(bk)
    steps.append(Step("After 4 minutes", "After four minutes away the doors load open and a patron loads hostile from the instance data (IN5, IN6)", acts1, chk1))
    hd = ("Measures W2, X1, IN4, IN5. IN6 reads the patrons hostile with Plugger DONE; its crowd half (neutral if Ring DONE) needs the whole Ring "
          "and is read by brd-ring after Ring DONE (RL8). The bar door 15298 is read in the bar after the absence (Plugger DONE). IN5's other doors (tomb exit, arena gate 3) need their own "
          "encounters: the tomb exit's DONE state is read by brd-tomb (TS11) and the arena gate by brd-ring, without the absence. The absence is a FALLBACK: the grid timer, not the instance, unloads.")
    add(Card("brd-load", "_events", "Blackrock Depths: load-time states -- an unknown type reads 0, the doors after 4 minutes away (IN4, IN5)", finish(steps[0], steps[1:]), 420, SP_COVERS, [hd],
             setup_reason=SETUP_WHY, trash="keep", trash_why="only Magmus fights One (pulled, then a gated GM kill); the trash around him stays"))


card_load()


# ---------------------------------------------------------------- brd-rows-reads (lab)
# The two reads GO-review C6 of the brd-rows package asks for (D1 / IN2, D42 / RL12), on a lab world: the reload is Instance.UnloadDelay (World.cpp:1210, read at Map.cpp:2722; 20000 ms on the lab worlds),
# the trace file name (named by the map's create time) is the witness that the map unloaded; `.npc delete` is a GM command.
# Cites: fork/1181dev 8df04cdb1 (`inst`, `bd`, `obj` the module's C++, `rows` brd_rows.sql).
# IN2 (D1). The Thunderbrew count is a module member on C++ (`inst:826-832` m_uiThunderbrewCount, saved on every Thunderbrew write `inst:966-977`, read back at `inst:1240-1246`)
# and slot 42 on rows (flags 4 -> 0 by brd-rows, `rows:2466`, so a Load keeps it; the keg script 2300010 counts it, `rows:1009-1011`). Slot 42 is not the same thing on the two modes (C++ DATA_ARENA_CHALLENGER = 42,
# `blackrock_depths.h`), so the card reads the count only through its effect: the third keg after the reload makes Thunderbrew DONE (slot 6 = 3) and
# Hurley. The kegs are the db guids 43097, 43098, 43099 (brd-hurley's KEGS; the keg GO scripts 43097-43099 start 2300010, `rows:1374-1376`; the C++ script is
# `obj:202-238`). Hurley 9537 is summoned once (the DONE gate: `obj:209` / the keg rows' condition 10230041 -> 230042, slot 6 == 0; Hurley's step 230040, slot 6 == 3).
# RL12 (D42). The Ring's boss `.npc delete`d alive: the rows now end the ring by SUMMONED_JUST_DESPAWN rules 1009641-1009647 (`rows:607-613`; each sets 55 = 0,
# START_SCRIPT 2300130, 51 = 2); the C++ ends it by its 2.5 s poll (`bd:296-310`, `!boss ||` on fork/1181dev). The death rules' third step sets 51 = 2 so a
# corpse's despawn later does not end it again (brd-rows GO-review D2).
RR_KEG_OUT = ".go xyz -7178.4 -922.2 166.1 0"  # map 0, outside the Blackrock Mountain entrance (b289r's own hop out)
RR_RING_BOSSES = ["Gorosh the Dervish", "Grizzle", "Anub'shiah", "Eviscerator", "Ok'thor the Breaker", "Hedrum the Creeper"]


def card_rows_reads():
    n, e = "Magmus", 9938
    acts, chk = head()
    acts += [lua("trtM = CreateFrame('Frame') trtM:RegisterEvent('CHAT_MSG_SYSTEM') "
                 "trtM:SetScript('OnEvent', function() if string.find(tostring(arg1), 'CreatureEventAI', 1, true) then trtRows = true end local _, _, f = string.find(tostring(arg1), '^trace mark .- file (%S+)') if f then trtTF = f end end) return 'mode hook'",
                 "the mode hook: a `.npc aiinfo` reply with CreatureEventAI is a rows world")]
    a, c = _scene_acts("", 47477, e, n, ["boss_magmusAI", RW], 60, 8, False, "none", None, None)
    acts += a + [RR_MODE,
                 mark("m8"), say(".debug instancedata 8 3", "FALLBACK, setup: Doomgrip DONE as a GM state: a saved value that comes back only if the re-entry is to this instance's save"), w(2)]
    chk += c + [E("Instance data 8 set to 3", "chat", after="m8", within=4, mn=1, premise=True, quote="the GM state took (Doomgrip DONE, saved); otherwise cannot judge")]
    setup = setup_step("Setup: one server scene at Magmus (a new instance), the world proof (W2), the saved marker (slot 8 = 3)", acts, chk)

    # IN2: two kegs, the unload, one more keg
    i0, c0 = idat(6, 0, "k0", "IN2 premise: before the kegs Thunderbrew is NOT_STARTED: `.debug instancedata 6` = 0", premise=True)
    i2, c2 = idat(6, 0, "k2", "IN2 premise: two kegs leave Thunderbrew short of DONE: `.debug instancedata 6` = 0", premise=True)
    i8, c8 = idat(8, 3, "k8", "IN2 premise: the re-entry is to the same instance's save: Doomgrip's slot 8 reads 3 after the reload", premise=True)
    i3, c3 = idat(6, 3, "k3", "IN2: the third keg after the reload makes Thunderbrew DONE (slot 6 = 3): the count of 2 came back from the save (`inst:826-832`, `inst:966-977`, `inst:1240-1246` / slot 42 flags 0 `rows:2466`, the count `rows:1009-1011`, kegs `rows:1374-1376`, slot 6 `rows:2452`)")
    gm_p = [say(".gm off"), w(1), say(".gm visible on"), w(1)]
    acts = gm_on() + i0 + [say(".go object 43097", "FALLBACK, setup: the shortest legal way to the first keg"), w(4)] + gm_p
    acts += [mark("kg1"), click_object(43097, "a player's click on the Thunderbrew keg 43097"), w(6)]
    acts += gm_on() + [say(".go object 43098", "FALLBACK, setup: the next keg"), w(3)] + gm_p
    acts += [click_object(43098, "a player's click on the Thunderbrew keg 43098"), w(6), mark("kg2e")] + i2
    acts += gm_on() + [mark("tm1"), say(".trace mark rr-before", "FALLBACK, a GM read: the trace file of this map"),
                       wait_for("chat", "trace mark rr-before", 10, after="tm1"),
                       lua("trtTF0 = trtTF return 'tf0=' .. tostring(trtTF)", "the trace file of the map before the unload"),
                       say(RR_KEG_OUT, "FALLBACK, setup: out of the instance"), w(6), until("return not IsInInstance()", every=1, mx=30, mk="out"),
                       w(30, "outside, the instance empty: Instance.UnloadDelay (20000 ms on the lab worlds) runs out and the map unloads"),
                       mark("in"), say(".go object 43099", "FALLBACK, setup: back into the bound instance, beside the third keg: a new map loads the save"), w(12),
                       until("return IsInInstance()", every=1, mx=30, mk="back"), w(3),
                       lua("return 'back=' .. (IsInInstance() and 'yes' or 'no')", "where One is: the premise reads it"), w(1),
                       mark("tm2"), say(".trace mark rr-after", "FALLBACK, a GM read: the trace file of the map One is in now"),
                       wait_for("chat", "trace mark rr-after", 10, after="tm2"),
                       lua("if trtTF0 and trtTF and trtTF ~= trtTF0 then return 'reload=yes' end return 'reload=no ' .. tostring(trtTF0) .. ' ' .. tostring(trtTF)", "the trace file name changed: the re-entry built a new map")] + i8 + gm_p
    acts += [mark("kg3"), click_object(43099, "a player's click on the third Thunderbrew keg 43099, after the reload"), w(8), mark("kge")] + i3
    kc = [c0, c2,
          E("reload=yes", "lua", after="tm2", within=15, mn=1, premise=True, quote="the re-entry built a new map: the instance's trace file, named by the map's create time (ServerTrace.cpp:96-105), changed; otherwise the map did not unload (Instance.UnloadDelay too long on this world) and the card cannot judge"),
          E("back=yes", "lua", after="in", before="k8", mn=1, premise=True, quote="One is inside the instance again after the unload; otherwise cannot judge"), c8,
          F("seen 9537 hp", after="kg1", before="kg3", quote="IN2: no Hurley after the first two kegs (`obj:202-238`; slot 6 stays short of DONE)"),
          E(TXT[-1230069], "chat", after="kg3", within=10, mn=1, mx=1, quote="IN2: the third keg after the reload: Hurley's yell \"%s\" (-1230069, `obj:202-238`, `rows:1001`) once" % TXT[-1230069]),
          E("seen 9537 hp", after="kg3", before="kge", mn=1, mx=1, per_unit=True, quote="IN2: Hurley 9537 appears exactly once after the third keg (`obj:202-238`, `rows:1004-1011`, kegs `rows:1374-1376`; D1: the count survives the reload)"),
          E("seen 9541 hp", after="kg3", before="kge", mn=4, mx=4, per_unit=True, quote="IN2: ... with his four cronies 9541 (`obj:202-238`, `rows:1005-1008`)"),
          c3]
    kegs = Step("IN2 kegs", "Two Thunderbrew kegs are used, the instance unloads and One comes back, one more keg: Thunderbrew is DONE and Hurley appears exactly once (IN2, D1)", acts, kc)

    # RL12: the ring started by a player, the waves killed, the boss deleted alive
    rs = gm_on() + [say(".go xyz 596.4 -198.5 -54.1 230", "FALLBACK, setup: the Ring floor (the walk is not the subject)"), w(5)] + gm_p + [w(2), lua("ClearTarget() return 'clear'")]
    z0, cz0 = idat(0, 0, "r0", "RL12 premise: the Ring is NOT_STARTED before the trigger: `.debug instancedata 0` = 0", premise=True)
    rs += z0 + [mark("a1"), say(".go xyz 596.4 -188.5 -54.1 230", "FALLBACK, the trigger: into the arena (b289r's own steps)"), w(3),
                say(".go xyz 596.4 -198.5 -54.1 230", "FALLBACK, out and in again, as b289r"), w(2), say(".go xyz 596.4 -188.5 -54.1 230", "FALLBACK, in"), w(2)]
    z1, cz1 = idat(0, 1, "r1", "RL12 premise: the trigger set the Ring IN_PROGRESS: `.debug instancedata 0` = 1", premise=True)
    rs += z1 + [w(38), mark("w0"), until("return trtheard('Good riddance!')", every=5, mx=16, sayc=".aoedamage 60000 15",
                                         c="FALLBACK: the waves are killed by an area GM hit, said only until Grimstone's -1000015 after the eighth (b289r's step)"),
                w(30, "Grimstone's -1000015, then the boss: about 28 s on (b289r's gate read comes 28 s after it)"), mark("w0e")]
    rc = [cz0, E("You have been sentenced to death for crimes against the Dark Iron nation!", "chat", after="a1", within=15, mn=1, premise=True,
                 quote="RL12 premise: the Ring started (Grimstone's -1000010); otherwise cannot judge"), cz1,
          E("Good riddance!", "chat", after="a1", before="w0e", mn=1, premise=True, quote="RL12 premise: the eight of the waves are down, Grimstone says -1000015 (`bd`); otherwise cannot judge"),
          E("seen 9027 hp", "wire", any_=["seen %d hp" % x for x in range(9028, 9033)], after="a1", before="w0e", mn=1, premise=True, quote="RL12 premise: a ring boss 9027-9032 came into the arena; otherwise cannot judge")]
    start = Step("Ring start", "A player starts the Ring and the waves are killed: Grimstone's \"Good riddance!\", the boss is next (the premise of RL12)", rs, rc, control=True)

    nm = "{%s}" % ", ".join("'%s'" % esc(x) for x in RR_RING_BOSSES)
    helper = lua("trtBN = %s function trtboss() local t = UnitName('target') for i = 1, 6 do if t == trtBN[i] and not UnitIsDead('target') then return true end end return false end return 'boss helper'" % nm,
                 "the six ring bosses by name, and the test: the selection is one of them and alive")
    d = [helper, mark("bs"), until("if trtboss() then return true end trtBC = (trtBC or 0) + 1 TargetByName(trtBN[math.mod(trtBC, 6) + 1], true) return false", every=1, mx=45,
                                   c="the ring boss comes within 45 s; the pick tries the six names in turn, a living one only"), w(0.5),
         lua("return 'boss=' .. (trtboss() and tostring(UnitName('target')) or 'none')", "which boss the roll gave (RL4 is chance), recorded"), w(1), mark("del"),
         until("return not trtboss()", every=1, mx=1, sayc=".npc delete", c="FALLBACK: a GM `.npc delete` of the living ring boss (UnSummon of a temporary summon), said only while the selection is one"),
         mark("dele"), say(".gm on", "r325 (i3-20261109-063104): Grimstone is VISIBILITY_OFF from the boss's summon on (`bd:412` phase 12, rows 2300129 step 1 `unseen`) and walks unseen, so a player's wire never shows the walk; a GM sees every unit (Unit.cpp:7079), the read aid only after the delete"),
         w(1), w(30, "the end: 5 s after the despawn (`rows:607-613` -> 2300130; the C++ poll 2.5 s, then 5 s), then Grimstone's walk to node 5")]
    z3, cz3 = idat(0, 3, "r3", "RL12: the Ring is DONE after the boss left alive (`bd:296-310` / `rows:607-613`): `.debug instancedata 0` = 3")
    z51 = [lua("if trtRows then SendChatMessage('.debug instancedata 51', 'SAY') return 'slot 51 sent' end return 'slot 51 skipped (a C++ world)'",
               "the rows' own slot: 51 reads 2 after an end (the C++ has no slot 51)"), w(2)]
    d += [mark("ez")] + z3 + [mark("z51")] + [RR_MODE] + z51 + [mark("z51e")]
    gates = []
    for g, st, why in ((15332, 1, "the boss's gate 15332 is shut again"), (15295, 0, "gate 15295 is open"), (15309, 0, "gate 15309 is open")):
        gates.append(door(g, st, "g%d" % g, "RL12: %s after the one end (`bd:296-310`, `rows:1352-1355`; RL7)" % why))
    ga, gc = reads(*gates)
    d += ga + [mark("dend")]
    dc = [F("boss=none", "lua", after="bs", before="del", premise=True, quote="RL12 premise: a living ring boss was selected for the delete; otherwise cannot judge"),
          F("hp- 9027 0/", "wire", any_=["hp- %d 0/" % x for x in range(9028, 9033)], after="del", before="dend", premise=True, quote="RL12 premise: the boss was removed alive, never killed; otherwise this is the death rule's end, not the despawn's, and cannot judge"),
          cz3,
          E("Instance data 51 = 2", "chat", after="z51", before="z51e", mn=1, when=[ROWS_ONLY_RR], when_log="lua",
            quote="RL12: on rows the end taken is recorded once: slot 51 = 2 (`rows:607-613`, the despawn script's third step; D42 closed by brd-rows)")] + gc + [
          # r327 (rows i3 08:57:32.053 a 6-point leg, 08:57:40.518 a 3-point leg 70 ms after the first ended; C++ i1 09:12:24.161 one leg; the i1
          # NELZE was the when-rule: the step's only guarded clause was rows-only, n/a on C++): the walk is read per mode, both guarded
          # r334 design change (the leg count red on C++ i1, the second red on it: after the delete two moves, 12:26:10.674 to 625.7 -202.9 and
          # 12:26:11.349 to 627.4 -201.1, 3 points each): the core splits one walk into legs as its path and the client's sight allow, on either
          # mode, so the count of `move` lines says nothing of how often the Ring ended. The walk is read as present (min 1, no max); "ends
          # once" rests on the slot 0 read (cz3), the gate sequence (gc) and the rows' slot 51 = 2
          E("move 10096 ", "wire", without=[" stop at "], after="dele", before="dend", mn=1, when=[ROWS_ONLY_RR], when_log="lua",
            quote="RL12 (rows): Grimstone walks after the boss left: 2300130 sends him on his path to node 5 (`rows:1355`, path `rows:2113-2143`; the legs are not counted)"),
          E("move 10096 ", "wire", without=[" stop at "], after="dele", before="dend", mn=1, when=["rows=no"], when_log="lua",
            quote="RL12 (C++): Grimstone walks after the boss left, to node 5 (the WP5 walk `bd:247-283`; the legs are not counted)")]
    ring = Step("RL12 ring end", "The Ring's living boss is deleted: the Ring ends once -- DONE, one gate sequence, Grimstone walks to his end node, slot 51 reads 2 on rows (RL12, D42)", d, dc)

    hd = ("Measures W2, IN2, RL12 on any lab world. The reload is Instance.UnloadDelay (20000 ms on the lab worlds): One waits 30 s outside; the trace file name is the reload witness. "
          "The two reads GO-review C6 of brd-rows asks for (`.npc delete` is a GM command). Run on i3 (rows, after brd-rows is applied) with i1 as the C++ twin. IN2: kegs 43097 and 43098 are used, the map "
          "unloads (One out to map 0 and back by `.go object 43099`), keg 43099 is the third: the count of two must have come back (C++ from the instance data tail, rows "
          "slot 42 flags 0), so Thunderbrew is DONE and Hurley 9537 comes once. Doomgrip's slot 8 = 3, set before the reload, is the premise that the re-entry found this "
          "instance's save. RL12: a player starts the Ring (b289r's trigger), the waves are killed by `.aoedamage` until Grimstone's -1000015, the living boss is selected by "
          "name and `.npc delete`d; the Ring must end once (slot 0 = 3, gates 15332 shut and 15295 / 15309 open, one move of Grimstone, rows slot 51 = 2). Before brd-rows the rows "
          "ended no ring on a despawn (D42); the C++ polls the boss (`bd:296-310` on fork/1181dev), so both modes are expected green.")
    add(Card("brd-rows-reads", "_events", "Blackrock Depths: the brd-rows reads, a lab card -- the kegs over a reload (IN2, D1), the Ring's boss deleted alive (RL12, D42)",
             finish(setup, [kegs, start, ring]), 420, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash="keep", lab=False,
             trash_why="no unit fights One before the Ring's own waves and boss; Magmus stands by the Lyceum, far from the bar and the arena"))


card_rows_reads()


# ---------------------------------------------------------------- the old cards' steps, inlined (review 2026-11-09)
# a12j (Krok 1-6 and its [setup]), a12g (Krok 1-4), b289r (Krok 1-4) and b289rw (Krok 1-3), copied whole from their card.toml
# (trt 7768ac902) so the old folders can go: the brd-* cards that carry them read these literals, never the old files.
LEGACY = {'a12j': {'step': [{'card_text': "Party One + Two in a fresh instance, key 11140. I accept Jail Break! from Windsor: he is friendly (faction 11), after ~10 s „Let's get a move on...“; at the Dughal cell he says "
                                 "„Check that cell, One.“, Dughal has an option; I open the cell: „Get him out of there!“; option: Dughal „Thank you, One! I'm free!!!“ and Windsor „Good work!“; at the storage „Cover "
                                 "me, I'm going in!“, the storage door opens by itself, the crate disappears, „Ah, there it is!“; after the handover Reginald „Now we just have to free Tobias...“",
                    'actions': [{'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.god on'},
                                {'wait': 1},
                                {'say': '.go xyz -7178.4 -922.2 166.1 0'},
                                {'wait': 6},
                                {'say': '.instance unbind 230'},
                                {'wait': 2},
                                {'lua': 'function trthas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do if string.find(o[i], label, 1, true) then n = n + 1 end '
                                        'end return n end function trtpick(label) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do if string.find(o[i], label, 1, true) then '
                                        "SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end return 'no option ' .. label end function trtaccept() if QuestFrameDetailPanel:IsVisible() "
                                        "then AcceptQuest() return 'accepted' end if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end if GossipFrame:IsVisible() "
                                        "then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end function trtqlog() for i = 1, GetNumQuestLogEntries() do local t, l, tag, h, c, done "
                                        "= GetQuestLogTitle(i) if t == 'Jail Break!' then return 'qlog done=' .. tostring(done) end end return 'qlog absent' end function trtwatch() if not trtW then "
                                        "trtW = CreateFrame('Frame') local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_WHISPER' } for i = 1, "
                                        "table.getn(ev) do trtW:RegisterEvent(ev[i]) end trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end) end trtLog = '' "
                                        "return 'watch' end function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end function trtstay(line, name, hop, sweep) if trtheard(line) "
                                        "then return true end if UnitName('target') ~= name then ClearTarget() TargetByName(name, true) if UnitName('target') ~= name and hop ~= '.go target' then "
                                        "SendChatMessage(hop, 'SAY') end return false end if not CheckInteractDistance('target', 4) then SendChatMessage(hop, 'SAY') return false end if sweep then "
                                        "SendChatMessage('.aoedamage 50000 50', 'SAY') end FollowUnit('target') return false end return 'helpers'"},
                                {'say': '.go xyz 322.96 -207.13 -77.87 230'},
                                {'wait': 8},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) return 'm1 windsor=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'mark': 'm1'},
                                {'say': '.npc aiinfo'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.gm off'},
                                {'wait': 1},
                                {'say': '.god on'},
                                {'wait': 1},
                                {'say': '.go xyz 305.8 -184.2 -76.2 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 281.1 -172.2 -75.1 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 296.2 -94.3 -74.1 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 314.3 -74.3 -76.1 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 383.4 -69.4 -63.2 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 573.4 -124.4 -65.1 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 593.9 -130.3 -69.2 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 649.8 -188.5 -75.1 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 654.8 -226.3 -83.1 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 601.2 -267.2 -83.0 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 561.2 -266.9 -75.6 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 520.9 -216.7 -59.3 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 506.0 -148.7 -62.2 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 476.5 -94.0 -62.5 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 484.2 -56.2 -62.4 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 499.6 -57.5 -62.8 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go creature 90855'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.go xyz 322.96 -207.13 -77.87 230'},
                                {'wait': 6},
                                {'say': '.additem 11140'},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.quest remove 4322'},
                                {'wait': 1},
                                {'mark': 's1'},
                                {'say': '.gobject info 15380'},
                                {'wait': 2},
                                {'mark': 's2'},
                                {'say': '.gobject info 43119'},
                                {'wait': 2},
                                {'mark': 's3'},
                                {'say': '.debug instancedata 38'},
                                {'wait': 2},
                                {'say': '.gm off'},
                                {'wait': 3},
                                {'say': '.gm visible on'},
                                {'wait': 1},
                                {'mark': 'wd10'},
                                {'say': '.gobject info 35810'},
                                {'wait': 2},
                                {'walk_to': [319.47, -216.32]},
                                {'use': {'object': 35810}},
                                {'wait': 4},
                                {'mark': 'wd11'},
                                {'say': '.gobject info 35810'},
                                {'wait': 2},
                                {'walk_to': [316.9, -222.0]},
                                {'lua': 'return trtwatch()'},
                                {'wait': 1},
                                {'mark': 'a1'},
                                {'click': 47622},
                                {'wait': 1},
                                {'until': "return trtaccept() == 'accepted'", 'every': 2, 'max': 10, 'mark': 'acc'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) return 'sel ' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'mark': 'f1'},
                                {'say': '.npc info'},
                                {'wait': 3},
                                {'until': "return trtstay('Check that cell', 'Marshal Windsor', '.go creature 47622')", 'every': 4, 'max': 40, 'mark': 'w7'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'walk_to': [294.6, -93.1]},
                                {'walk_to': [284.6, -85.8]},
                                {'mark': 'dd'},
                                {'use': {'object': 15605}},
                                {'wait': 4},
                                {'mark': 'gs1'},
                                {'say': '.gobject info 15605'},
                                {'wait': 2},
                                {'walk_to': [275.3, -81.0]},
                                {'lua': "ClearTarget() TargetByName('Dughal Stormwing', true) return 'sel'"},
                                {'wait': 1},
                                {'until': "return CheckInteractDistance('target', 3)", 'say': '.go creature 47628', 'every': 2, 'max': 2},
                                {'mark': 'd1'},
                                {'click': 47628},
                                {'until': 'return GossipFrame:IsVisible()', 'every': 1, 'max': 8},
                                {'lua': "return 'd1 free=' .. trthas('You\\'re free, Dughal!')"},
                                {'wait': 1},
                                {'mark': 'dp'},
                                {'lua': "return trtpick('You\\'re free, Dughal!')"},
                                {'wait': 8},
                                {'walk_to': [284.6, -85.8]},
                                {'walk_to': [294.6, -93.1]},
                                {'until': "return trtstay('never said', 'Marshal Windsor', '.go creature 47622')", 'every': 4, 'max': 5},
                                {'lua': "ClearTarget() TargetByName('Dughal Stormwing', true) return 'asked'"},
                                {'wait': 1},
                                {'mark': 'd3'},
                                {'lua': "return 'dughal=' .. (UnitName('target') == 'Dughal Stormwing' and 'Dughal Stormwing' or 'nil')"},
                                {'wait': 1},
                                {'say': '.debug instancedata 39'},
                                {'wait': 2},
                                {'lua': "ClearTarget() return 'clear'"},
                                {'wait': 1},
                                {'until': "ClearTarget() TargetByName('Marshal Windsor', true) return UnitName('target') == 'Marshal Windsor' and CheckInteractDistance('target', 4) and true or false",
                                 'say': '.go creature 47622',
                                 'every': 3,
                                 'max': 4},
                                {'mark': 'wn'},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) if UnitName('target') ~= 'Marshal Windsor' then return 'wn none' end return 'wn ' .. "
                                        "(CheckInteractDistance('target', 4) and 'near' or 'far')"},
                                {'wait': 1},
                                {'until': "return trtstay('My stuff should be in that room', 'Marshal Windsor', '.go creature 47622')", 'every': 4, 'max': 40, 'mark': 'w12'},
                                {'until': "return trtstay('Ah, there it is!', 'Marshal Windsor', '.go creature 47622')", 'every': 3, 'max': 40, 'mark': 'w16'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'mark': 'e1'},
                                {'say': '.gobject info 15380'},
                                {'wait': 2},
                                {'mark': 'e2'},
                                {'say': '.gobject info 43119'},
                                {'wait': 2},
                                {'mark': 'e3'},
                                {'say': '.debug instancedata 40'},
                                {'wait': 2},
                                {'until': "return trtheard('Now we just have to free Tobias')", 'every': 1, 'max': 15},
                                {'wait': 1},
                                {'walk_to': [400.98, -72.01]},
                                {'lua': "ClearTarget() TargetByName('Marshal Reginald Windsor', true) return 'sel'"},
                                {'wait': 1},
                                {'face': 'target'},
                                {'lua': "CameraZoomOut(10) return 'zoom'"},
                                {'wait': 1},
                                {'shot': 'w16+3'},
                                {'mark': 'k1z'}],
                    'checks': [{'expect': 'wn near', 'log': 'lua', 'after': 'wn', 'within': 3, 'min': 1, 'quote': 'Expected: after talking to Dughal One is near Windsor (within 28 yd), not in the cell block'},
                               {'expect': 'AIName:', 'log': 'chat', 'after': 'm1', 'within': 3, 'min': 1, 'quote': 'reading: .npc aiinfo answered on Windsor (which world, see the AI class)'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'gs1', 'within': 2, 'min': 1, 'quote': 'Expected: door 15605 is open after One uses it (state 0)'},
                               {'expect': 'GO State: 1', 'log': 'chat', 'after': 'wd10', 'within': 2, 'min': 1, 'quote': 'precondition: the Windsor cell (35810) is shut (state 1)'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'wd11', 'within': 2, 'min': 1, 'quote': 'Expected: One unlocked the Windsor cell with the key (state 0)'},
                               {'expect': 'GO State: 1',
                                'log': 'chat',
                                'after': 's1',
                                'within': 2,
                                'min': 1,
                                'quote': 'precondition: the supply door (15380) is shut before the walk (state 1) -- untested wording'},
                               {'expect': 'Object is spawned.', 'log': 'chat', 'after': 's2', 'within': 2, 'min': 1, 'quote': 'precondition: crate 43119 stands in the storage -- untested wording'},
                               {'expect': 'Instance data 38 = 0', 'log': 'chat', 'after': 's3', 'within': 2, 'min': 1, 'quote': 'precondition: the escape has not started (instance 38 = 0)'},
                               {'expect': 'Faction Template: 11.', 'log': 'chat', 'after': 'f1', 'within': 3, 'min': 1, 'quote': 'Expected: after accepting, Windsor is friendly (faction 11)'},
                               {'expect': 'My gear should be in the storage area',
                                'log': 'chat',
                                'after': 'acc',
                                'within': 25,
                                'before': 'k1z',
                                'min': 1,
                                'quote': "Expected: about 9.5 s after accepting Windsor „Let's get a move on. My gear should be in the storage area up this way...“"},
                               {'expect': 'Check that cell, One.',
                                'log': 'chat',
                                'after': 'acc',
                                'within': 90,
                                'before': 'k1z',
                                'min': 1,
                                'quote': 'Expected: at the Dughal cell Windsor „Check that cell, One. If someone is alive in there, we need to get them out.“'},
                               {'expect': 'd1 free=1',
                                'log': 'lua',
                                'after': 'd1',
                                'within': 12,
                                'min': 1,
                                'quote': "Expected: in the open cell Dughal has the option „You're free, Dughal! Get out of here!“"},
                               {'forbid': "Good work! We're almost there", 'log': 'chat', 'after': 'w7', 'before': 'dp', 'quote': 'Must not: Windsor goes on while Dughal is not out'},
                               {'expect': 'Get him out of there!', 'log': 'chat', 'after': 'dd', 'within': 6, 'min': 1, 'quote': 'Expected: Dughal cell opened: Windsor „Get him out of there!“'},
                               {'expect': "Thank you, One! I'm free!!!", 'log': 'chat', 'after': 'dp', 'within': 6, 'min': 1, 'quote': "Expected: Dughal „Thank you, One! I'm free!!!“ (with the name)"},
                               {'expect': "Good work! We're almost there, One.",
                                'log': 'chat',
                                'after': 'dp',
                                'within': 10,
                                'min': 1,
                                'quote': "Expected: within 1 s of the option Windsor „Good work! We're almost there, One. This way.“ and goes on"},
                               {'expect': 'dughal=nil', 'log': 'lua', 'after': 'd3', 'within': 3, 'min': 1, 'quote': 'Expected: Dughal gone after 20 s (ran to (354.6 -65.0) and disappeared)'},
                               {'expect': 'Instance data 39 = 3', 'log': 'chat', 'after': 'd3', 'within': 4, 'min': 1, 'quote': 'Expected: Dughal done (instance 39 = 3)'},
                               {'expect': 'My stuff should be in that room',
                                'log': 'chat',
                                'after': 'w7',
                                'within': 200,
                                'before': 'k1z',
                                'min': 1,
                                'quote': "Expected: at the storage Windsor „This is it, One. My stuff should be in that room. Cover me, I'm going in!“"},
                               {'expect': 'Ah, there it is!', 'log': 'chat', 'after': 'w12', 'within': 90, 'before': 'k1z', 'min': 1, 'quote': 'Expected: in the storage Windsor „Ah, there it is!“'},
                               {'expect': 'Now we just have to free Tobias',
                                'log': 'chat',
                                'after': 'w12',
                                'within': 150,
                                'before': 'k1z',
                                'min': 1,
                                'quote': 'Expected: after the handover Reginald „Now we just have to free Tobias and we can get out of here. This way!“'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'e1', 'within': 2, 'min': 1, 'quote': 'Expected: the storage door opened by itself (state 0) -- untested wording'},
                               {'forbid': 'Object is spawned.', 'log': 'chat', 'after': 'e2', 'before': 'e3', 'quote': 'Must not: crate 43119 still stands after “Ah, there it is!” -- untested wording'},
                               {'expect': 'Instance data 40 = 3', 'log': 'chat', 'after': 'e3', 'within': 2, 'min': 1, 'quote': 'Expected: storage done (instance 40 = 3)'},
                               {'forbid': 'nullptr', 'log': 'console', 'after': 'a1', 'quote': 'Must not: “nullptr source” in the server console'},
                               {'forbid_err': True, 'log': 'console', 'after': 'a1', 'quote': 'Must not: an error in the console'},
                               {'eyes': 'w16+3', 'quote': 'Expected: Reginald (Windsor already gone) in the storage doorway, door open, crate gone; camera pulled back (CameraZoomOut), not behind One'}]},
                   {'card_text': "Handover: Windsor disappears, Reginald stands in the room and says „Can you feel the power, One??? It's time to ROCK!“; at the Jaz cell he says „Open it.“ and waits; after opening "
                                 'the cell: Ograbisi „Ograbisi needs new hat.“, both attack, Reginald gets aura 15167 and says „No!“; after they die the aura fades and he goes on („I never did like those '
                                 'two.“)',
                    'actions': [{'until': "return trtheard('Can you feel the power')", 'every': 2, 'max': 30, 'mark': 'h1'},
                                {'wait': 3},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) return 'h1 windsor=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetByName('Marshal Reginald Windsor', true) return 'h1 reginald=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'mark': 'h2'},
                                {'say': '.npc info'},
                                {'wait': 3},
                                {'face': 'target'},
                                {'shot': 'h1+6'},
                                {'until': "return trtstay('Open it.', 'Marshal Reginald Windsor', '.go target', true)", 'every': 4, 'max': 100, 'mark': 'j7'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'walk_to': [593.2, -132.2]},
                                {'walk_to': [589.7, -141.6]},
                                {'mark': 'jo'},
                                {'use': {'object': 15304}},
                                {'wait': 10},
                                {'mark': 'gs2'},
                                {'say': '.gobject info 15304'},
                                {'wait': 2},
                                {'shot': 'jo+10'},
                                {'lua': "ClearTarget() TargetByName('Jaz', true) return 'sel ' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'mark': 'jk'},
                                {'say': '.damage 30000'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetByName('Ograbisi', true) return 'sel ' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'say': '.damage 30000'},
                                {'wait': 2},
                                {'until': "return trtstay('I never did like those two.', 'Marshal Reginald Windsor', '.go target')", 'every': 3, 'max': 20, 'mark': 'jw'},
                                {'wait': 3},
                                {'until': "return trtstay('never said', 'Marshal Reginald Windsor', '.go target')", 'every': 3, 'max': 15}],
                    'checks': [{'expect': 'GO State: 0', 'log': 'chat', 'after': 'gs2', 'within': 2, 'min': 1, 'quote': 'Expected: door 15304 is open after One uses it (state 0)'},
                               {'expect': 'h1 windsor=nil', 'log': 'lua', 'after': 'h1', 'within': 8, 'min': 1, 'quote': 'Expected: Windsor disappeared after the handover'},
                               {'expect': 'h1 reginald=Marshal Reginald Windsor',
                                'log': 'lua',
                                'after': 'h1',
                                'within': 8,
                                'min': 1,
                                'quote': 'Expected: Marshal Reginald Windsor stands in his place'},
                               {'expect': 'Faction Template: 11.', 'log': 'chat', 'after': 'h2', 'within': 3, 'min': 1, 'quote': 'Expected: Reginald is friendly (faction 11)'},
                               {'expect': 'Open it.', 'log': 'chat', 'after': 'h1', 'within': 300, 'min': 1, 'quote': 'Expected: at the Jaz cell „Open it.“'},
                               {'forbid': 'I never did like those two.', 'log': 'chat', 'after': 'j7', 'before': 'jk', 'quote': 'Must not: Reginald goes on while Jaz and Ograbisi are alive'},
                               {'expect': 'Ograbisi needs new hat.', 'log': 'chat', 'after': 'jo', 'within': 6, 'min': 1, 'quote': 'Expected: Jaz cell opened: Ograbisi „Ograbisi needs new hat.“'},
                               {'expect': 'spell 15167 by 9682', 'log': 'wire', 'after': 'jo', 'within': 10, 'min': 1, 'quote': 'Expected: Reginald cast 15167 on himself -- untested wording'},
                               {'expect': 'No!', 'log': 'chat', 'after': 'jo', 'within': 10, 'min': 1, 'quote': 'Expected: in combat „No!“ (one of the guards) -- untested wording'},
                               {'expect': 'I never did like those two.',
                                'log': 'chat',
                                'after': 'jk',
                                'within': 30,
                                'min': 1,
                                'quote': "Expected: after both die Reginald „I never did like those two. Let's get moving.“"},
                               {'expect': 'aura- 9682 15167',
                                'log': 'wire',
                                'after': 'jo',
                                'within': 55,
                                'min': 1,
                                'quote': 'Expected: aura 15167 fades 30 s after the cast (expires, not by evade) -- untested wording'},
                               {'forbid': 'nullptr', 'log': 'console', 'after': 'h1', 'quote': 'Must not: “nullptr source” in the server console'},
                               {'forbid_err': True, 'log': 'console', 'after': 'h1', 'quote': 'Must not: an error in the console'},
                               {'eyes': 'h1+6', 'quote': 'Expected: Reginald stands in the storage, no Windsor'},
                               {'eyes': 'jo+10', 'quote': 'Expected: Jaz and Ograbisi fight Reginald'}]},
                   {'card_text': 'Shill cell: „Open it and be careful this time!“, after opening Shill „Perhaps Ograbisi will use your head as a tiny little hat...“ and Reginald „Administering fists of '
                                 "fury on Shill Dinger!“; after his death „That intolerant dirtbag...“ and „Alright, let's go.“. Crest Killer cell: „Open it. We need to hurry up...“, after opening Crest "
                                 '„Where I come from, you get shanked...“ a Reginald „Administering fists of fury on Crest Killer!“, pak „He has to be in the last cell...“; u cely Tobiase „Get him '
                                 'out of there!“',
                    'actions': [{'until': "return trtstay('Open it and be careful this time!', 'Marshal Reginald Windsor', '.go target')", 'every': 4, 'max': 35, 'mark': 's11'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'walk_to': [635.1, -153.3]},
                                {'walk_to': [630.4, -160.3]},
                                {'mark': 'so'},
                                {'use': {'object': 15607}},
                                {'wait': 5},
                                {'mark': 'gs3'},
                                {'say': '.gobject info 15607'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetByName('Shill Dinger', true) return 'sel ' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'aim': 'target'},
                                {'wait': 1},
                                {'shot': 'so+8'},
                                {'mark': 'sk'},
                                {'say': '.damage 30000'},
                                {'wait': 2},
                                {'until': "return trtstay('That intolerant dirtbag', 'Marshal Reginald Windsor', '.go target')", 'every': 3, 'max': 15, 'mark': 'sw'},
                                {'until': "return trtstay('Alright, let', 'Marshal Reginald Windsor', '.go target')", 'every': 3, 'max': 15},
                                {'until': "return trtstay('I can smell those Dark Irons', 'Marshal Reginald Windsor', '.go target')", 'every': 4, 'max': 40, 'mark': 'c20'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'walk_to': [549.2, -252.4]},
                                {'walk_to': [556.9, -243.2]},
                                {'mark': 'co'},
                                {'use': {'object': 15628}},
                                {'wait': 5},
                                {'mark': 'gs4'},
                                {'say': '.gobject info 15628'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetByName('Crest Killer', true) return 'sel ' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'aim': 'target'},
                                {'wait': 1},
                                {'shot': 'co+8'},
                                {'mark': 'ck'},
                                {'say': '.damage 30000'},
                                {'wait': 2},
                                {'until': "return trtstay('He has to be in the last cell', 'Marshal Reginald Windsor', '.go target')", 'every': 3, 'max': 15, 'mark': 'cw'},
                                {'lua': "trtLog = '' return 'clr'"},
                                {'until': "return trtstay('Get him out of there!', 'Marshal Reginald Windsor', '.go target')", 'every': 4, 'max': 30, 'mark': 't22'},
                                {'wait': 2}],
                    'checks': [{'forbid': 'That intolerant dirtbag', 'log': 'chat', 'after': 's11', 'before': 'sk', 'quote': 'Must not: Reginald goes on from the Shill cell while Shill lives'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'gs3', 'within': 2, 'min': 1, 'quote': 'Expected: door 15607 is open after One uses it (state 0)'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'gs4', 'within': 2, 'min': 1, 'quote': 'Expected: door 15628 is open after One uses it (state 0)'},
                               {'expect': 'Perhaps Ograbisi will use your head as a tiny little hat',
                                'log': 'chat',
                                'after': 'so',
                                'within': 6,
                                'min': 1,
                                'quote': "Expected: Shill cell opened: Shill „Perhaps Ograbisi will use your head as a tiny little hat when I'm through with you.“"},
                               {'expect': 'Administering fists of fury on Shill Dinger!',
                                'log': 'chat',
                                'after': 'so',
                                'within': 6,
                                'min': 1,
                                'quote': 'Expected: Reginald „Administering fists of fury on Shill Dinger!“'},
                               {'expect': 'That intolerant dirtbag finally got what was coming to him.',
                                'log': 'chat',
                                'after': 'sk',
                                'within': 30,
                                'min': 1,
                                'quote': 'Expected: after Shill dies Reginald „That intolerant dirtbag finally got what was coming to him. Good riddance!“'},
                               {'expect': "Alright, let's go.", 'log': 'chat', 'after': 'sk', 'within': 40, 'min': 1, 'quote': "Expected: at the next point Reginald „Alright, let's go.“"},
                               {'expect': 'I can smell those Dark Irons',
                                'log': 'chat',
                                'after': 'sw',
                                'within': 120,
                                'min': 1,
                                'quote': 'Expected: at the Crest Killer cell „Open it. We need to hurry up. I can smell those Dark Irons coming a mile away...“'},
                               {'forbid': 'He has to be in the last cell', 'log': 'chat', 'after': 'c20', 'before': 'ck', 'quote': 'Must not: Reginald goes on from the Crest Killer cell while Crest lives'},
                               {'expect': "Where I come from, you get shanked for opening another inmate's cell door!",
                                'log': 'chat',
                                'after': 'co',
                                'within': 4,
                                'min': 1,
                                'quote': "Expected: Crest Killer cell opened: Crest „Where I come from, you get shanked for opening another inmate's cell door!“ (once)"},
                               {'expect': 'Administering fists of fury on Crest Killer!',
                                'log': 'chat',
                                'after': 'co',
                                'within': 6,
                                'min': 1,
                                'quote': 'Expected: Reginald „Administering fists of fury on Crest Killer!“'},
                               {'expect': 'He has to be in the last cell. Unless... they killed him.',
                                'log': 'chat',
                                'after': 'ck',
                                'within': 40,
                                'min': 1,
                                'quote': 'Expected: after Crest dies Reginald „He has to be in the last cell. Unless... they killed him.“'},
                               {'expect': 'Get him out of there!', 'log': 'chat', 'after': 'cw', 'within': 100, 'min': 1, 'quote': 'Expected: at the Tobias cell Reginald „Get him out of there!“'},
                               {'forbid': 'nullptr', 'log': 'console', 'after': 's11', 'quote': 'Must not: “nullptr source” in the server console'},
                               {'forbid_err': True, 'log': 'console', 'after': 's11', 'quote': 'Must not: an error in the console'},
                               {'eyes': 'so+8', 'quote': 'Expected: Shill fights Reginald'},
                               {'eyes': 'co+8', 'quote': 'Expected: Crest Killer fights Reginald'}]},
                   {'card_text': "Tobias's cell: Tobias has the option „Get out of here, Tobias, you're free!“; after it „Thank you! I will run for safety immediately!“ or „Finally!! I can leave this dump.“ "
                                 "and Tobias runs off; Reginald „Excellent work, One.“, at the exit „We made it!“ and „Meet me at Maxwell's encampment...“; quest 4322 is complete, instance 38 = 3, Reginald "
                                 'disappears',
                    'actions': [{'mark': 't23'},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'walk_to': [554.3, -270.9]},
                                {'walk_to': [550.3, -277.7]},
                                {'mark': 'tq0'},
                                {'say': '.gobject info 15645'},
                                {'wait': 2},
                                {'use': {'object': 15645}},
                                {'wait': 4},
                                {'mark': 'gs5'},
                                {'say': '.gobject info 15645'},
                                {'wait': 2},
                                {'walk_to': [548.0, -288.5]},
                                {'lua': "ClearTarget() TargetByName('Tobias Seecher', true) return 'sel'"},
                                {'wait': 1},
                                {'until': "return CheckInteractDistance('target', 3)", 'say': '.go creature 47623', 'every': 2, 'max': 2},
                                {'mark': 't1'},
                                {'click': 47623},
                                {'until': 'return GossipFrame:IsVisible()', 'every': 1, 'max': 8},
                                {'lua': "return 't1 free=' .. trthas('Get out of here, Tobias')"},
                                {'wait': 1},
                                {'shot': 't1+2'},
                                {'mark': 'tp'},
                                {'lua': "return trtpick('Get out of here, Tobias')"},
                                # Windsor reaches his waiting point 24 at the cell and says his exit line after Tobias starts (wp0): anchor on the line, no fixed sleep
                                {'until': "return trtheard('Excellent work, One.')", 'every': 1, 'max': 12},
                                {'lua': "CloseGossip() ClearTarget() TargetUnit('player') return 'closed'"},
                                {'wait': 1},
                                {'mark': 't0'},
                                {'say': '.debug instancedata 41'},
                                {'wait': 2},
                                # both escorts walk the same 82-point ring corridor, Tobias running and Windsor walking, so the gap grows to ~150 yd:
                                # One stays on the Ring of Law floor between them (within ~81 yd, 3D, of both, 22 yd from the arena trigger 1526) until Tobias reaches his last point, then follows Windsor
                                {'say': FLOOR.go(230, 575, -195, -53.4, "the Ring of Law floor 22 yd from the arena trigger, within 100 yd of both escorts' ring route")},
                                {'wait': 3},
                                {'lua': "trtTB41 = false trtTBD = nil if not trtTBF then trtTBF = CreateFrame('Frame') trtTBF:RegisterEvent('CHAT_MSG_SYSTEM') "
                                        "trtTBF:SetScript('OnEvent', function() if string.find(tostring(arg1), 'Instance data 41 = 3', 1, true) then trtTB41 = true end end) end "
                                        "function trtTBWait() if trtTB41 then return true end local now = GetTime() if not trtTBD or now - trtTBD >= 4 then "
                                        "SendChatMessage('.debug instancedata 41', 'SAY') trtTBD = now end return false end return 'tobias wait'"},
                                {'until': 'return trtTBWait()', 'every': 2, 'max': 60},
                                {'mark': 'tq4'},
                                {'say': '.debug instancedata 41'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'mark': 't2'},
                                {'until': "return trtstay('We made it!', 'Marshal Reginald Windsor', '.go target')", 'every': 1, 'max': 280, 'mark': 'x1'},
                                {'until': "return trtheard('Meet me at Maxwell')", 'every': 2, 'max': 10},
                                {'wait': 3},
                                {'lua': "ClearTarget() TargetUnit('player') return trtqlog()"},
                                {'wait': 1},
                                {'mark': 'x2'},
                                {'say': '.debug instancedata 38'},
                                {'wait': 2},
                                {'shot': 'x1+5'},
                                {'wait': 20},
                                {'lua': "ClearTarget() TargetByName('Marshal Reginald Windsor', true) return 'x3 reginald=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'mark': 'x4'},
                                {'say': '.debug instancedata 41'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetByName('Tobias Seecher', true) return 'tq3 tobias=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'say': '.gps'},
                                {'wait': 1}],
                    'checks': [{'expect': 'GO State: 1', 'log': 'chat', 'after': 'tq0', 'within': 2, 'min': 1, 'quote': 'precondition: the Tobias cell (15645) is shut (state 1)'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'gs5', 'within': 2, 'min': 1, 'quote': 'Expected: door 15645 is open after One uses it (state 0)'},
                               {'expect': 't1 free=1', 'log': 'lua', 'after': 't1', 'within': 12, 'min': 1, 'quote': "Expected: Tobias has the option „Get out of here, Tobias, you're free!“"},
                               {'forbid': 'Excellent work, One.', 'log': 'chat', 'after': 't23', 'before': 'tp', 'quote': 'Must not: Reginald goes on while Tobias is not out'},
                               {'expect': 'Thank you! I will run for safety immediately!',
                                'any': ['Finally!! I can leave this dump.'],
                                'log': 'chat',
                                'after': 'tp',
                                'within': 6,
                                'min': 1,
                                'quote': 'Expected: Tobias „Thank you! I will run for safety immediately!“ or „Finally!! I can leave this dump.“'},
                               {'expect': 'Excellent work, One.',
                                'log': 'chat',
                                'after': 'tp',
                                'within': 12,
                                'min': 1,
                                'quote': "Expected: Reginald „Excellent work, One. Let's find the exit. I think I know the way. Follow me!“"},
                               {'expect': 'Instance data 41 = 1',
                                'any': ['Instance data 41 = 3'],
                                'log': 'chat',
                                'after': 't0',
                                'within': 4,
                                'min': 1,
                                'quote': 'Expected: Tobias running (instance 41 = 1)'},
                               {'expect': 'We made it!', 'log': 'chat', 'after': 'tp', 'within': 360, 'min': 1, 'quote': 'Expected: at the exit Reginald „We made it!“'},
                               {'expect': "Meet me at Maxwell's encampment.",
                                'log': 'chat',
                                'after': 'x1',
                                'within': 20,
                                'min': 1,
                                'quote': "Expected: „Meet me at Maxwell's encampment. We'll go over the next stages of the plan there...“"},
                               {'expect': 'qlog done=1',
                                'log': 'lua',
                                'after': 'x1',
                                'within': 30,
                                'min': 1,
                                'quote': 'Expected: One has the Jail Break! quest complete (isComplete 1) -- untested wording; Two is read from character_queststatus after the run'},
                               {'expect': 'Instance data 38 = 3', 'log': 'chat', 'after': 'x2', 'within': 2, 'min': 1, 'quote': 'Expected: escape done (instance 38 = 3)'},
                               {'expect': 'x3 reginald=nil', 'log': 'lua', 'after': 'x1', 'before': 'x4', 'min': 1, 'quote': 'Expected: Reginald gone after one step'},
                               {'expect': 'Instance data 41 = 3',
                                'log': 'chat',
                                'after': 'tq4',
                                'within': 2,
                                'min': 1,
                                'quote': 'Expected: One followed Tobias to his point 4, Tobias got there (instance 41 = 3)'},
                               {'expect': 'Instance data 41 = 3', 'log': 'chat', 'after': 'x4', 'within': 2, 'min': 1, 'quote': 'Expected: Tobias got there and disappeared (instance 41 = 3)'},
                               {'forbid': 'nullptr', 'log': 'console', 'after': 't23', 'quote': 'Must not: “nullptr source” in the server console'},
                               {'forbid_err': True, 'log': 'console', 'after': 't23', 'quote': 'Must not: an error in the console'},
                               {'eyes': 't1+2', 'quote': 'Expected: Tobias in the cell with gossip'},
                               {'eyes': 'x1+5', 'quote': 'Expected: Reginald at the exit'}]},
                   {'card_text': 'Fail (c) and (a), fresh instance: Two leaves (offline), One stays near: the quest does not fail, Windsor goes on; then One goes beyond 100 yd: the quest fails, Windsor '
                                 'disappears, instance 38 = 2',
                    'actions': [{'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.go xyz -7178.4 -922.2 166.1 0'},
                                {'wait': 6},
                                {'lua': "local f = 0 for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n == 'Two' then TargetUnit('raid' .. i) f = 1 end end for i = 1, GetNumPartyMembers() do local n = UnitName('party' .. i) if n == 'Two' then TargetUnit('party' .. i) f = 1 end end return 'sel Two ' .. f"},
                                {'wait': 0.5},
                                {'say': '.partybot remove'},
                                {'wait': 6},
                                {'say': '.instance unbind 230'},
                                {'wait': 2},
                                {'say': '.go xyz 322.96 -207.13 -77.87 230'},
                                {'wait': 8},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) return 'm5 windsor=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'mark': 'm5'},
                                {'say': '.npc aiinfo'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.gm off'},
                                {'wait': 1},
                                {'say': '.god on'},
                                {'wait': 1},
                                {'say': '.go xyz 305.8 -184.2 -76.2 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 283.6 -116.1 -70.2 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go creature 90855'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.go xyz 322.96 -207.13 -77.87 230'},
                                {'wait': 6},
                                # Two left at the reset and is not reloaded (a second .partybot load in a run logs her in outside the instance)
                                {'say': '.additem 11140 -1'},
                                {'wait': 1},
                                {'say': '.additem 11140'},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.quest remove 4322'},
                                {'wait': 1},
                                {'say': '.gm off'},
                                {'wait': 3},
                                {'say': '.gm visible on'},
                                {'wait': 1},
                                {'mark': 'wd50'},
                                {'say': '.gobject info 35810'},
                                {'wait': 2},
                                {'walk_to': [319.47, -216.32]},
                                {'use': {'object': 35810}},
                                {'wait': 4},
                                {'mark': 'wd51'},
                                {'say': '.gobject info 35810'},
                                {'wait': 2},
                                {'walk_to': [316.9, -222.0]},
                                {'mark': 'b1'},
                                {'click': 47622},
                                {'wait': 1},
                                {'until': "return trtaccept() == 'accepted'", 'every': 2, 'max': 10, 'mark': 'b2'},
                                {'wait': 2},
                                {'lua': 'return trtqlog()'},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) return 'sel'"},
                                {'wait': 1},
                                {'until': "return trtstay('never said', 'Marshal Windsor', '.go creature 47622')", 'every': 3.5, 'max': 4},
                                {'lua': "local f = 0 for i = 1, GetNumPartyMembers() do local n = UnitName('party' .. i) if n == 'Two' then TargetUnit('party' .. i) f = 1 end end return 'sel Two ' .. f"},
                                {'wait': 0.5},
                                {'say': '.partybot remove'},
                                {'wait': 4},
                                {'mark': 'c1'},
                                {'until': "return trtstay('never said', 'Marshal Windsor', '.go creature 47622')", 'every': 4, 'max': 6},
                                {'wait': 1},
                                {'mark': 'c2'},
                                {'lua': 'return trtqlog()'},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) return 'c2 windsor=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'lua': "return 'c3 combat=' .. tostring(UnitAffectingCombat('target'))"},
                                {'wait': 1},
                                {'say': '.gps'},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.go xyz 593 -132 -69 230'},
                                {'wait': 3},
                                {'mark': 'a2'},
                                {'wait': 20},
                                {'mark': 'a3'},
                                {'lua': 'return trtqlog()'},
                                {'wait': 2},
                                {'say': '.go xyz 322.96 -207.13 -77.87 230'},
                                {'wait': 5},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) return 'a3 windsor=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'mark': 'a4'},
                                {'say': '.debug instancedata 38'},
                                {'wait': 3}],
                    'checks': [{'expect': 'AIName:', 'log': 'chat', 'after': 'm5', 'within': 3, 'min': 1, 'quote': 'reading: .npc aiinfo answered on Windsor (which world, see the AI class)'},
                               {'expect': 'GO State: 1', 'log': 'chat', 'after': 'wd50', 'within': 2, 'min': 1, 'quote': 'precondition: the Windsor cell (35810) is shut (state 1)'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'wd51', 'within': 2, 'min': 1, 'quote': 'Expected: One unlocked the Windsor cell with the key (state 0)'},
                               {'expect': 'My gear should be in the storage area', 'log': 'chat', 'after': 'b2', 'within': 25, 'min': 1, 'quote': 'precondition: Windsor has set off (going for his gear)'},
                               {'expect': 'qlog done=nil',
                                'any': ['qlog done=0'],
                                'log': 'lua',
                                'after': 'c2',
                                'within': 4,
                                'min': 1,
                                'quote': 'Expected (c): with One near the quest did not fail -- untested wording'},
                               {'expect': 'c2 windsor=Marshal Windsor', 'log': 'lua', 'after': 'c2', 'within': 4, 'min': 1, 'quote': 'Expected (c): Windsor lives and goes on'},
                               {'expect': 'qlog done=-1', 'log': 'lua', 'after': 'a3', 'within': 4, 'min': 1, 'quote': 'Expected (a): quest failed (isComplete -1) -- untested wording'},
                               {'expect': 'a3 windsor=nil', 'log': 'lua', 'after': 'a3', 'within': 12, 'min': 1, 'quote': 'Expected (a): Windsor disappeared'},
                               {'expect': 'Instance data 38 = 2', 'log': 'chat', 'after': 'a4', 'within': 3, 'min': 1, 'quote': 'Expected (a): escape failed (instance 38 = 2)'},
                               {'forbid': 'nullptr', 'log': 'console', 'after': 'b1', 'quote': 'Must not: “nullptr source” in the server console'},
                               {'forbid_err': True, 'log': 'console', 'after': 'b1', 'quote': 'Must not: an error in the console'}]},
                   {'card_text': 'Fail (b), fresh instance: after the handover I kill Reginald (`.damage`): the quest fails at once, instance 38 = 2',
                    'actions': [{'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.go xyz -7178.4 -922.2 166.1 0'},
                                {'wait': 6},
                                {'lua': "local f = 0 for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n == 'Two' then TargetUnit('raid' .. i) f = 1 end end for i = 1, GetNumPartyMembers() do local n = UnitName('party' .. i) if n == 'Two' then TargetUnit('party' .. i) f = 1 end end return 'sel Two ' .. f"},
                                {'wait': 0.5},
                                {'say': '.partybot remove'},
                                {'wait': 4},
                                {'say': '.instance unbind 230'},
                                {'wait': 2},
                                {'say': '.go xyz 322.96 -207.13 -77.87 230'},
                                {'wait': 8},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) return 'm6 windsor=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'mark': 'm6'},
                                {'say': '.npc aiinfo'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.gm off'},
                                {'wait': 1},
                                {'say': '.god on'},
                                {'wait': 1},
                                {'say': '.go xyz 305.8 -184.2 -76.2 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 281.1 -172.2 -75.1 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 296.2 -94.3 -74.1 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 314.3 -74.3 -76.1 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go xyz 383.4 -69.4 -63.2 230'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.go creature 90855'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 2},
                                {'say': '.aoedamage 50000 50'},
                                {'wait': 1},
                                {'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.go xyz 322.96 -207.13 -77.87 230'},
                                {'wait': 6},
                                # Two left at the reset and is not reloaded (a second .partybot load in a run logs her in outside the instance)
                                {'say': '.additem 11140 -1'},
                                {'wait': 1},
                                {'say': '.additem 11140'},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.quest remove 4322'},
                                {'wait': 1},
                                {'say': '.gm off'},
                                {'wait': 3},
                                {'say': '.gm visible on'},
                                {'wait': 1},
                                {'mark': 'wd60'},
                                {'say': '.gobject info 35810'},
                                {'wait': 2},
                                {'walk_to': [319.47, -216.32]},
                                {'use': {'object': 35810}},
                                {'wait': 4},
                                {'mark': 'wd61'},
                                {'say': '.gobject info 35810'},
                                {'wait': 2},
                                {'walk_to': [316.9, -222.0]},
                                {'lua': 'return trtwatch()'},
                                {'wait': 1},
                                {'click': 47622},
                                {'wait': 1},
                                {'until': "return trtaccept() == 'accepted'", 'every': 2, 'max': 10},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetByName('Marshal Windsor', true) return 'sel'"},
                                {'wait': 1},
                                {'until': "return trtstay('Check that cell', 'Marshal Windsor', '.go creature 47622')", 'every': 4, 'max': 40},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'walk_to': [294.6, -93.1]},
                                {'walk_to': [284.6, -85.8]},
                                {'use': {'object': 15605}},
                                {'wait': 4},
                                {'mark': 'gs6'},
                                {'say': '.gobject info 15605'},
                                {'wait': 2},
                                {'walk_to': [275.3, -81.0]},
                                {'lua': "ClearTarget() TargetByName('Dughal Stormwing', true) return 'sel'"},
                                {'wait': 1},
                                {'until': "return CheckInteractDistance('target', 3)", 'say': '.go creature 47628', 'every': 2, 'max': 2},
                                {'click': 47628},
                                {'until': 'return GossipFrame:IsVisible()', 'every': 1, 'max': 8},
                                {'lua': "return trtpick('You\\'re free, Dughal!')"},
                                {'wait': 6},
                                {'until': "return trtstay('Ah, there it is!', 'Marshal Windsor', '.go creature 47622')", 'every': 3, 'max': 80},
                                {'until': "return trtheard('Can you feel the power')", 'every': 2, 'max': 20},
                                {'wait': 4},
                                {'mark': 'k0'},
                                {'lua': "ClearTarget() TargetByName('Marshal Reginald Windsor', true) return 'k0 reginald=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'mark': 'k1'},
                                {'say': '.damage 30000'},
                                {'wait': 4},
                                {'mark': 'k2'},
                                {'lua': "ClearTarget() TargetUnit('player') return trtqlog()"},
                                {'wait': 2},
                                {'mark': 'k3'},
                                {'say': '.debug instancedata 38'},
                                {'wait': 3}],
                    'checks': [{'expect': 'AIName:', 'log': 'chat', 'after': 'm6', 'within': 3, 'min': 1, 'quote': 'reading: .npc aiinfo answered on Windsor (which world, see the AI class)'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'gs6', 'within': 2, 'min': 1, 'quote': 'Expected: door 15605 is open after One uses it (state 0)'},
                               {'expect': 'GO State: 1', 'log': 'chat', 'after': 'wd60', 'within': 2, 'min': 1, 'quote': 'precondition: the Windsor cell (35810) is shut (state 1)'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'wd61', 'within': 2, 'min': 1, 'quote': 'Expected: One unlocked the Windsor cell with the key (state 0)'},
                               {'expect': 'k0 reginald=Marshal Reginald Windsor', 'log': 'lua', 'after': 'k0', 'within': 4, 'min': 1, 'quote': 'precondition: Reginald is standing after the handover'},
                               {'expect': 'qlog done=-1',
                                'log': 'lua',
                                'after': 'k2',
                                'within': 4,
                                'min': 1,
                                'quote': 'Expected (b): after Reginald dies the quest failed at once (isComplete -1) -- untested wording'},
                               {'expect': 'Instance data 38 = 2', 'log': 'chat', 'after': 'k3', 'within': 3, 'min': 1, 'quote': 'Expected (b): escape failed (instance 38 = 2)'},
                               {'forbid': 'nullptr', 'log': 'console', 'after': 'k1', 'quote': 'Must not: “nullptr source” in the server console'},
                               {'forbid_err': True, 'log': 'console', 'after': 'k1', 'quote': 'Must not: an error in the console'}]}],
          'setup': {'quests_rewarded': [4264, 4282], 'quests_absent': [4322]}},
 'a12g': {'step': [{'card_text': "Rocknot, three hand-ins of „Rocknot's Ale“: „Ah, hits the spot!“ three times, after the third „I want more ale!“, he walks round the kegs, Drunken Rage, the keg, the bar door and the trap on the keg "
                                 'spring, „ALE!“; Phalanx „Violence! Property damage! None shall pass!!“, walks to the door and is hostile; the patrol does not come',
                    'actions': [{'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.god on'},
                                {'wait': 1},
                                {'say': '.go xyz -7178.4 -922.2 166.1 0'},
                                {'wait': 6},
                                {'say': '.instance unbind 230'},
                                {'wait': 2},
                                {'lua': 'function trthas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do if string.find(o[i], label, 1, true) then n = n + 1 end '
                                        'end return n end function trtpick(label) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do if string.find(o[i], label, 1, true) then '
                                        "SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end return 'no option ' .. label end function trtturn() if QuestFrameRewardPanel:IsVisible() "
                                        "then if GetNumQuestChoices() > 0 then GetQuestReward(1) else GetQuestReward(0) end return 'reward' end if QuestFrameProgressPanel:IsVisible() then "
                                        "CompleteQuest() return 'progress' end if QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end if GossipFrame:IsVisible() then "
                                        "SelectGossipActiveQuest(1) return 'gossip' end return 'none' end return 'helpers'"},
                                {'say': '.go creature 46614'},
                                {'wait': 8},
                                {'mark': 's1'},
                                {'say': '.gobject info 39925'},
                                {'wait': 2},
                                {'mark': 's2'},
                                {'say': '.gobject info 15298'},
                                {'wait': 2},
                                {'mark': 's3'},
                                {'say': '.gobject info 43116'},
                                {'wait': 2},
                                {'mark': 's4'},
                                {'say': '.debug instancedata 2'},
                                {'wait': 2},
                                {'mark': 's5'},
                                {'say': '.debug instancedata 31'},
                                {'wait': 2},
                                {'say': '.gm off'},
                                {'wait': 3},
                                {'say': '.gm visible on'},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.quest remove 4295'},
                                {'wait': 1},
                                {'say': '.quest add 4295'},
                                {'wait': 1},
                                {'say': '.quest complete 4295'},
                                {'wait': 1},
                                {'mark': 'r1'},
                                {'click': 46614},
                                {'wait': 1},
                                {'until': "return trtturn() == 'reward'", 'every': 2, 'max': 8},
                                {'wait': 3},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.quest remove 4295'},
                                {'wait': 1},
                                {'say': '.quest add 4295'},
                                {'wait': 1},
                                {'say': '.quest complete 4295'},
                                {'wait': 1},
                                {'mark': 'r2'},
                                {'click': 46614},
                                {'wait': 1},
                                {'until': "return trtturn() == 'reward'", 'every': 2, 'max': 8},
                                {'wait': 3},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.quest remove 4295'},
                                {'wait': 1},
                                {'say': '.quest add 4295'},
                                {'wait': 1},
                                {'say': '.quest complete 4295'},
                                {'wait': 1},
                                {'mark': 'r3'},
                                {'click': 46614},
                                {'wait': 1},
                                {'until': "return trtturn() == 'reward'", 'every': 2, 'max': 8, 'mark': 'r3t'},
                                {'lua': "TargetByName('Private Rocknot', true) FollowUnit('target') return 'follow ' .. tostring(UnitName('target'))"},
                                {'wait': 25},
                                {'face': 'target'},
                                {'shot': 'r3+30'},
                                {'wait': 30},
                                {'mark': 'ph'},
                                {'until': "if UnitName('target') ~= 'Phalanx' then TargetByName('Phalanx', true) end return false", 'say': '.gps', 'every': 1, 'max': 22},
                                {'lua': "TargetByName('Phalanx', true) return 'k1 target=' .. tostring(UnitName('target'))"},
                                {'wait': 1},
                                {'step_back': 5},
                                {'wait': 1},
                                {'lua': "CameraZoomOut(10) return 'zoom'"},
                                {'wait': 1},
                                {'shot': 'r3+90'},
                                {'mark': 'pf'},
                                {'say': '.npc info'},
                                {'wait': 3},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'mark': 'b1'},
                                {'say': '.gobject info 39925'},
                                {'wait': 2},
                                {'mark': 'b2'},
                                {'say': '.gobject info 15298'},
                                {'wait': 2},
                                {'mark': 'b3'},
                                {'say': '.gobject info 43116'},
                                {'wait': 2},
                                {'mark': 'b4'},
                                {'say': '.debug instancedata 2'},
                                {'wait': 2},
                                {'mark': 'b5'},
                                {'say': '.debug instancedata 31'},
                                {'wait': 3}],
                    'checks': [{'expect': 'GO State: 1',
                                'log': 'chat',
                                'after': 's1',
                                'within': 2,
                                'min': 1,
                                'quote': 'precondition: the Dark Iron Keg Shotgun keg (39925) is shut before the event (state 1)'},
                               {'expect': 'GO State: 1', 'log': 'chat', 'after': 's2', 'within': 2, 'min': 1, 'quote': 'precondition: the bar door (15298) is shut before the event (state 1)'},
                               {'expect': 'GO State: 1', 'log': 'chat', 'after': 's3', 'within': 2, 'min': 1, 'quote': 'precondition: the Keg Trap (43116) is shut before the event (state 1)'},
                               {'expect': 'Instance data 2 = 0', 'log': 'chat', 'after': 's4', 'within': 2, 'min': 1, 'quote': 'precondition: Rocknot has not started (instance 2 = 0)'},
                               {'expect': 'Instance data 31 = 0', 'log': 'chat', 'after': 's5', 'within': 2, 'min': 1, 'quote': 'precondition: patrol not called (instance 31 = 0)'},
                               {'expect': 'Ah, hits the spot!', 'log': 'chat', 'after': 'r1', 'before': 'r3+8', 'min': 3, 'quote': 'Expected: after each hand-in „Ah, hits the spot!“ (three times)'},
                               {'forbid': 'I want more ale!', 'log': 'chat', 'after': 'r1', 'before': 'r3', 'quote': 'Must not: „I want more ale!“ already after the first or second ale'},
                               {'expect': 'I want more ale! Give me more ale!',
                                'log': 'chat',
                                'after': 'r3',
                                'within': 14,
                                'min': 1,
                                'quote': 'Expected: after the third „I want more ale! Give me more ale!“'},
                               {'expect': "That one's empty!!", 'log': 'chat', 'after': 'r3', 'within': 80, 'min': 2, 'quote': "Expected: at the kegs twice „That's one empty!!“"},
                               {'expect': 'Ah, empty again!', 'log': 'chat', 'after': 'r3', 'within': 80, 'min': 2, 'quote': 'Expected: twice „Ah, empty again!“'},
                               {'expect': 'spell 14872 by 9503 hit on 9503', 'log': 'wire', 'after': 'r3', 'within': 80, 'min': 1, 'quote': 'Expected: Rocknot casts Drunken Rage (14872)'},
                               {'expect': 'ALE!', 'log': 'chat', 'after': 'r3', 'within': 80, 'min': 1, 'quote': 'Expected: „ALE!“'},
                               {'expect': 'Violence! Property damage! None shall pass!!',
                                'log': 'chat',
                                'after': 'r3',
                                'within': 80,
                                'min': 1,
                                'quote': 'Expected: Phalanx „Violence! Property damage! None shall pass!!“'},
                               {'expect': "Patron says: You'll pay for that!",
                                'log': 'chat',
                                'after': 'r3',
                                'within': 80,
                                'min': 1,
                                'quote': "Expected: the bar patrons at the keg shout „You'll pay for that!“ (instance 2 done)"},
                               {'expect': 'X: 868.', 'log': 'chat', 'after': 'ph', 'within': 24, 'min': 1, 'quote': 'Expected: Phalanx reached the bar door (.gps on it: X 868.1, home was 847.8)'},
                               {'expect': 'Y: -223.',
                                'log': 'chat',
                                'after': 'ph',
                                'within': 24,
                                'min': 1,
                                'quote': 'Expected: Phalanx reached the bar door (.gps on it: Y -223.9, home was -230.1)'},
                               {'expect': 'Faction Template: 14.', 'log': 'chat', 'after': 'pf', 'within': 3, 'min': 1, 'quote': 'Expected: Phalanx hostile (faction 14, was 35)'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'b1', 'within': 2, 'min': 1, 'quote': 'Expected: the keg (Dark Iron Keg Shotgun) opens (state 0)'},
                               {'expect': 'GO State: 2', 'log': 'chat', 'after': 'b2', 'within': 2, 'min': 1, 'quote': 'Expected: the bar door smashed (state 2)'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 'b3', 'within': 2, 'min': 1, 'quote': 'Expected: the Keg Trap sprung (state 0)'},
                               {'expect': 'Instance data 2 = 3', 'log': 'chat', 'after': 'b4', 'within': 2, 'min': 1, 'quote': 'Expected: the Rocknot event done (instance 2 = 3)'},
                               {'expect': 'Instance data 31 = 0', 'log': 'chat', 'after': 'b5', 'within': 2, 'min': 1, 'quote': 'Must not: patrol after the keg (instance 31 stays 0, Plugger lives)'},
                               {'forbid': 'HALT! There were...reports...of a...disturbance.',
                                'log': 'chat',
                                'after': 'r3',
                                'quote': 'Must not: patrol called by the Rocknot keg (it comes only after Plugger dies)'},
                               {'forbid_err': True, 'log': 'console', 'after': 'r1', 'quote': 'Must not: an error in the console'},
                               {'eyes': 'r3+30', 'quote': 'Expected: Rocknot walks round the kegs, is not standing at the bar'},
                               {'eyes': 'r3+90', 'quote': 'Expected: Phalanx stands in the bar door, the patrons stand and argue'}]},
                   {'card_text': "Nagmara without quest 4201 turned in: no option; after the turn-in she goes to Rocknot, „Hey, Rocknot!“, „Let's go, honey.“, potion, Rocknot leads her under the stairs (the bar "
                                 'door opens), there they kiss every 12 s',
                    'actions': [{'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.go xyz -7178.4 -922.2 166.1 0'},
                                {'wait': 6},
                                {'say': '.instance unbind 230'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'say': '.quest remove 4201'},
                                {'wait': 1},
                                {'say': '.go creature 46613'},
                                {'wait': 10},
                                {'mark': 't1'},
                                {'say': '.gobject info 15298'},
                                {'wait': 2},
                                {'say': '.gm off'},
                                {'wait': 3},
                                {'say': '.gm visible on'},
                                {'wait': 1},
                                {'lua': "TargetByName('Mistress Nagmara', true) return 'sel'"},
                                {'wait': 1},
                                {'lua': "FollowUnit('target') return 'follow ' .. tostring(UnitName('target'))"},
                                {'until': "if CheckInteractDistance('target', 3) then return true end return false", 'every': 1, 'max': 20},
                                {'wait': 3},
                                {'mark': 'n1'},
                                {'click': 46613},
                                {'until': 'return GossipFrame:IsVisible()', 'every': 1, 'max': 8},
                                {'lua': "local o = { GetGossipOptions() } return 'n1 private=' .. trthas('and Rocknot go find somewhere private') .. ' options=' .. (table.getn(o) / 2)"},
                                {'wait': 1},
                                {'face': 'target'},
                                {'shot': 'n1+1'},
                                {'lua': "CloseGossip() ClearTarget() TargetUnit('player') return 'closed'"},
                                {'wait': 1},
                                {'say': '.quest add 4201'},
                                {'wait': 1},
                                {'say': '.quest complete 4201'},
                                {'wait': 1},
                                {'lua': "TargetByName('Mistress Nagmara', true) return 'sel'"},
                                {'wait': 1},
                                {'lua': "FollowUnit('target') return 'follow'"},
                                {'until': "if CheckInteractDistance('target', 3) then return true end return false", 'every': 1, 'max': 20},
                                {'wait': 3},
                                {'mark': 'n2'},
                                {'click': 46613},
                                {'wait': 1},
                                {'until': "return trtturn() == 'reward'", 'every': 2, 'max': 8, 'mark': 'n3'},
                                {'wait': 20},
                                {'face': 'target'},
                                {'shot': 'n3+20'},
                                {'wait_for': {'log': 'chat', 'text': 'kisses her lover.', 'within': 130}},
                                {'mark': 'k1'},
                                {'lua': "ClearTarget() TargetByName('Mistress Nagmara', true) return 'sel'"},
                                {'wait': 1},
                                {'mark': 'gn'},
                                {'until': "if UnitName('target') ~= 'Mistress Nagmara' then TargetByName('Mistress Nagmara', true) end return false", 'say': '.gps', 'every': 1, 'max': 3},
                                {'walk_to': [870.4, -225.7]},
                                {'walk_to': [872.2, -227.4]},
                                {'walk_to': [872.9, -228.2]},
                                {'walk_to': [875.9, -230.9]},
                                {'walk_to': [876.9, -230.2]},
                                {'walk_to': [877.9, -229.4]},
                                {'walk_to': [882.4, -225.9]},
                                {'walk_to': [885.9, -223.4]},
                                {'walk_to': [887.7, -220.1]},
                                {'walk_to': [886.1, -218.3]},
                                {'face': 'target'},
                                {'lua': "CameraZoomIn(50) return 'eyes'"},
                                {'wait': 1},
                                {'shot': 'k1+5'},
                                {'lua': "ClearTarget() TargetByName('Private Rocknot', true) return 'sel'"},
                                {'wait': 1},
                                {'mark': 'gr'},
                                {'until': "if UnitName('target') ~= 'Private Rocknot' then TargetByName('Private Rocknot', true) end return false", 'say': '.gps', 'every': 1, 'max': 3},
                                {'wait': 12},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'mark': 't2'},
                                {'say': '.gobject info 15298'},
                                {'wait': 2},
                                {'mark': 't3'},
                                {'say': '.debug instancedata 32'},
                                {'wait': 3}],
                    'checks': [{'expect': 'n1 private=0 options=0',
                                'log': 'lua',
                                'after': 'n1',
                                'within': 15,
                                'min': 1,
                                'quote': "Expected: without 4201 turned in no option „Why don't you and Rocknot go find somewhere private...“"},
                               {'expect': 'GO State: 1', 'log': 'chat', 'after': 't1', 'within': 2, 'min': 1, 'quote': 'precondition: the bar door (15298) is shut before the walk (state 1)'},
                               {'expect': 'Hey, Rocknot!', 'log': 'chat', 'after': 'n3', 'within': 45, 'min': 1, 'quote': 'Expected: after 4201 is turned in Nagmara reaches Rocknot: „Hey, Rocknot!“'},
                               {'expect': "Let's go, honey.", 'log': 'chat', 'after': 'n3', 'within': 50, 'min': 1, 'quote': "Expected: 5 s later „Let's go, honey.“"},
                               {'expect': 'spell 14928 by 9500',
                                'any': ['start 14928 by 9500'],
                                'log': 'wire',
                                'after': 'n3',
                                'within': 55,
                                'min': 1,
                                'quote': "Expected: Nagmara casts Nagmara's Love Potion (14928)"},
                               {'expect': 'X: 878.1', 'log': 'chat', 'after': 'gn', 'within': 6, 'min': 1, 'quote': 'Expected: Nagmara stands under the stairs (.gps: X 878.18)'},
                               {'expect': 'Y: -222.', 'log': 'chat', 'after': 'gn', 'within': 6, 'min': 1, 'quote': 'Expected: Nagmara stands under the stairs (.gps: Y -222.07)'},
                               {'expect': 'X: 880.8', 'log': 'chat', 'after': 'gr', 'within': 6, 'min': 1, 'quote': 'Expected: Rocknot stands by her, at his last point 33 (.gps: X 880.8)'},
                               {'expect': 'Y: -221.3', 'log': 'chat', 'after': 'gr', 'within': 6, 'min': 1, 'quote': 'Expected: Rocknot stands by her, at his last point 33 (.gps: Y -221.4)'},
                               {'expect': 'kisses her lover.', 'log': 'chat', 'after': 'k1+6', 'within': 14, 'min': 1, 'quote': 'Expected: Nagmara kisses again after 12 s'},
                               {'forbid': 'kisses her lover.', 'log': 'chat', 'after': 'k1+2', 'before': 'k1+10', 'quote': 'Must not: kissing more often than every 12 s'},
                               {'expect': 'kisses Mistress Nagmara',
                                'log': 'chat',
                                'after': 'k1',
                                'within': 16,
                                'min': 1,
                                'quote': 'Expected: Rocknot kisses Nagmara („Private Rocknot kisses Mistress Nagmara“)'},
                               {'expect': 'spell 15064 by 9500', 'log': 'wire', 'after': 'k1+6', 'within': 14, 'min': 1, 'quote': 'Expected: Nagmara casts 15064 every 12 s'},
                               {'expect': 'spell 15064 by 9503', 'log': 'wire', 'after': 'k1+6', 'within': 14, 'min': 1, 'quote': 'Expected: Rocknot casts 15064 every 12 s'},
                               {'expect': 'GO State: 0', 'log': 'chat', 'after': 't2', 'within': 2, 'min': 1, 'quote': 'Expected: the bar door open (state 0) at Rocknot’s point 16'},
                               {'expect': 'Instance data 32 = 3', 'log': 'chat', 'after': 't3', 'within': 2, 'min': 1, 'quote': 'Expected: Nagmara done (instance 32 = 3)'},
                               {'forbid_err': True, 'log': 'console', 'after': 'n1', 'quote': 'Must not: an error in the console'},
                               {'eyes': 'n3+20', 'quote': 'Expected: Nagmara stands by Rocknot or runs to him'},
                               {'eyes': 'k1+5', 'quote': 'Expected: Nagmara and Rocknot under the stairs, kissing'}]},
                   {'card_text': "Nagmara with 4201 turned in (fresh instance): option „Why don't you and Rocknot go find somewhere private...“, then „Hey, Rocknot!“, „Let's go, honey.“, potion; "
                                 'Rocknot leads her (instance 32 running)',
                    'actions': [{'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.go xyz -7178.4 -922.2 166.1 0'},
                                {'wait': 6},
                                {'say': '.instance unbind 230'},
                                {'wait': 2},
                                {'say': '.go creature 46613'},
                                {'wait': 10},
                                {'say': '.gm off'},
                                {'wait': 3},
                                {'say': '.gm visible on'},
                                {'wait': 1},
                                {'lua': "TargetByName('Mistress Nagmara', true) return 'sel'"},
                                {'wait': 1},
                                {'lua': "FollowUnit('target') return 'follow'"},
                                {'until': "if CheckInteractDistance('target', 3) then return true end return false", 'every': 1, 'max': 20},
                                {'wait': 3},
                                {'mark': 'o1'},
                                {'click': 46613},
                                {'until': 'return GossipFrame:IsVisible()', 'every': 1, 'max': 8},
                                {'lua': "return 'o1 private=' .. trthas('and Rocknot go find somewhere private')"},
                                {'wait': 1},
                                {'face': 'target'},
                                {'shot': 'o1+1'},
                                {'mark': 'o2'},
                                {'lua': "return trtpick('and Rocknot go find somewhere private')"},
                                {'wait': 32},
                                {'lua': "CloseGossip() ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'mark': 'o3'},
                                {'say': '.debug instancedata 32'},
                                {'wait': 3}],
                    'checks': [{'expect': 'o1 private=1',
                                'log': 'lua',
                                'after': 'o1',
                                'within': 15,
                                'min': 1,
                                'quote': "Expected: with 4201 turned in the option „Why don't you and Rocknot go find somewhere private...“"},
                               {'expect': 'Hey, Rocknot!', 'log': 'chat', 'after': 'o2', 'within': 45, 'min': 1, 'quote': 'Expected: after the option „Hey, Rocknot!“'},
                               {'expect': "Let's go, honey.", 'log': 'chat', 'after': 'o2', 'within': 50, 'min': 1, 'quote': "Expected: 5 s later „Let's go, honey.“"},
                               {'expect': 'spell 14928 by 9500',
                                'any': ['start 14928 by 9500'],
                                'log': 'wire',
                                'after': 'o2',
                                'within': 40,
                                'min': 1,
                                'quote': "Expected: Nagmara casts Nagmara's Love Potion (14928)"},
                               {'expect': 'Instance data 32 = 1',
                                'any': ['Instance data 32 = 3'],
                                'log': 'chat',
                                'after': 'o3',
                                'within': 2,
                                'min': 1,
                                'quote': 'Expected: potion given, Rocknot leads her (instance 32 = 1)'},
                               {'forbid_err': True, 'log': 'console', 'after': 'o1', 'quote': 'Must not: an error in the console'}]},
                   {'card_text': "Plugger Spazzring: two mug thefts only anger him (two shouts), after the third „That's it!“, faction 54 and he goes for the thief; after his death the patrons are hostile, "
                                 'Rocknot leaves, Phalanx wakes and the patrol comes about 10 s later',
                    'actions': [{'say': '.gm on'},
                                {'wait': 1},
                                {'say': '.god on'},
                                {'wait': 1},
                                {'say': '.go xyz -7178.4 -922.2 166.1 0'},
                                {'wait': 6},
                                {'say': '.instance unbind 230'},
                                {'wait': 2},
                                {'say': '.go creature 47703'},
                                {'wait': 10},
                                {'lua': "ClearTarget() TargetByName('Plugger Spazzring', true) return 'sel'"},
                                {'wait': 1},
                                {'mark': 'q0'},
                                {'say': '.npc info'},
                                {'wait': 3},
                                {'lua': "ClearTarget() TargetByName('Grim Patron', true) return 'sel'"},
                                {'wait': 1},
                                {'mark': 'q1'},
                                {'say': '.npc info'},
                                {'wait': 3},
                                {'say': '.go object 43111'},
                                {'wait': 4},
                                {'say': '.gm off'},
                                {'wait': 3},
                                {'say': '.gm visible on'},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'mark': 'm1'},
                                {'use': {'object': 43111}},
                                {'wait': 3},
                                {'lua': "CloseLoot() return 'closed'"},
                                {'wait': 1},
                                {'mark': 'm2'},
                                {'use': {'object': 43112}},
                                {'wait': 3},
                                {'lua': "CloseLoot() return 'closed'"},
                                {'wait': 1},
                                {'mark': 'w1'},
                                {'say': '.debug instancedata 34'},
                                {'wait': 2},
                                {'lua': "ClearTarget() TargetByName('Plugger Spazzring', true) return 'sel'"},
                                {'wait': 1},
                                {'mark': 'q2'},
                                {'say': '.npc info'},
                                {'wait': 3},
                                {'lua': "ClearTarget() TargetUnit('player') return 'self'"},
                                {'wait': 1},
                                {'mark': 'm3'},
                                {'use': {'object': 43113}},
                                {'wait': 3},
                                {'lua': "CloseLoot() return 'closed'"},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetByName('Plugger Spazzring', true) return 'sel'"},
                                {'wait': 1},
                                {'mark': 'q3'},
                                {'say': '.npc info'},
                                {'wait': 3},
                                {'mark': 'w2'},
                                {'say': '.debug instancedata 34'},
                                {'wait': 2},
                                {'face': 'target'},
                                {'shot': 'm3+10'},
                                {'mark': 'kl'},
                                {'until': "if UnitName('target') ~= 'Plugger Spazzring' then TargetByName('Plugger Spazzring', true) end return UnitIsDead('target')",
                                 'say': '.damage 30000',
                                 'every': 1,
                                 'max': 10,
                                 'mark': 'pk',
                                 'face': True},
                                {'say': '.gm on'},
                                {'wait': 1},
                                {'lua': "ClearTarget() TargetByName('Grim Patron', true) return 'sel'"},
                                {'wait': 1},
                                {'mark': 'q4'},
                                {'say': '.npc info'},
                                {'wait': 3},
                                {'mark': 'w3'},
                                {'say': '.debug instancedata 34'},
                                {'wait': 2},
                                {'say': '.go creature 46615'},
                                {'wait': 3},
                                {'lua': "ClearTarget() TargetByName('Phalanx', true) return 'sel'"},
                                {'wait': 1},
                                {'mark': 'q5'},
                                {'say': '.npc info'},
                                {'wait': 3},
                                {'face': 'target'},
                                {'shot': 'kl+17'},
                                {'wait': 12},
                                {'mark': 'w4'},
                                {'say': '.debug instancedata 31'},
                                {'wait': 3}],
                    'checks': [{'expect': 'Faction Template: 674.', 'log': 'chat', 'after': 'q0', 'within': 3, 'min': 1, 'quote': 'precondition: Plugger has faction 674 before the thefts'},
                               {'expect': 'Faction Template: 674.',
                                'log': 'chat',
                                'after': 'q1',
                                'within': 3,
                                'min': 1,
                                'quote': 'precondition: a bar patron (Grim Patron) has faction 674 before Plugger dies'},
                               {'expect': 'What are you doing over there?',
                                'any': ['Hey! Get away from that!', 'No stealing the goods!'],
                                'log': 'chat',
                                'after': 'm1',
                                'before': 'm3',
                                'min': 2,
                                'quote': 'Expected: two mug thefts = two warnings (shout: „What are you doing over there?“ / „Hey! Get away from that!“ / „No stealing the goods!“)'},
                               {'forbid': "That's it!", 'log': 'chat', 'after': 'm1', 'before': 'm3', 'quote': "Must not: „That's it!“ already after the first or second theft"},
                               {'expect': 'Instance data 34 = 4', 'log': 'chat', 'after': 'w1', 'within': 2, 'min': 1, 'quote': 'Expected: after two thefts instance 34 = 4 (special)'},
                               {'expect': 'Faction Template: 674.',
                                'log': 'chat',
                                'after': 'q2',
                                'within': 3,
                                'min': 1,
                                'quote': 'Must not: Plugger hostile already after two thefts (faction stays 674)'},
                               {'expect': "That's it!",
                                'log': 'chat',
                                'after': 'm3',
                                'within': 6,
                                'min': 1,
                                'quote': "Expected: after the third theft „That's it! You're going down!“ or „That's it! No more beer until this mess is sorted out!“"},
                               {'expect': 'Faction Template: 54.', 'log': 'chat', 'after': 'q3', 'within': 3, 'min': 1, 'quote': 'Expected: after the third theft Plugger hostile (faction 54)'},
                               {'expect': 'target 9499 -> player', 'log': 'wire', 'after': 'm3', 'within': 12, 'min': 1, 'quote': 'Expected: Plugger goes for the thief (target of Plugger -> One)'},
                               {'expect': 'Instance data 34 = 1', 'log': 'chat', 'after': 'w2', 'within': 2, 'min': 1, 'quote': 'Expected: after the third theft instance 34 = 1 (in progress)'},
                               {'expect': 'Violence! Property damage! None shall pass!!',
                                'log': 'chat',
                                'after': 'kl',
                                'within': 8,
                                'min': 1,
                                'quote': 'Expected: after Plugger dies Phalanx „Violence! Property damage! None shall pass!!“'},
                               {'expect': "I'm out of here!", 'log': 'chat', 'after': 'kl', 'within': 8, 'min': 1, 'quote': "Expected: after Plugger dies Rocknot „I'm out of here!“ and leaves"},
                               {'expect': 'Faction Template: 54.',
                                'log': 'chat',
                                'after': 'q4',
                                'within': 3,
                                'min': 1,
                                'quote': 'Expected: after Plugger dies the patrons are hostile (faction 54, was 674)'},
                               {'expect': 'Instance data 34 = 3', 'log': 'chat', 'after': 'w3', 'within': 2, 'min': 1, 'quote': 'Expected: Plugger done (instance 34 = 3)'},
                               {'expect': 'Faction Template: 14.', 'log': 'chat', 'after': 'q5', 'within': 3, 'min': 1, 'quote': 'Expected: Phalanx awake and hostile (faction 14)'},
                               {'forbid': 'HALT! There were...reports...of a...disturbance.',
                                'log': 'chat',
                                'after': 'kl',
                                'before': 'kl+9',
                                'quote': 'Must not: patrol sooner than about 10 s after Plugger dies'},
                               {'expect': 'HALT! There were...reports...of a...disturbance.',
                                'log': 'chat',
                                'after': 'kl',
                                'within': 30,
                                'min': 1,
                                'quote': 'Expected: about 10 s after Plugger dies the patrol comes („HALT! There were...reports...of a...disturbance.“)'},
                               {'expect': 'We...are...investigating.', 'log': 'chat', 'after': 'kl', 'within': 34, 'min': 1, 'quote': 'Expected: the patrol finishes „We...are...investigating.“'},
                               {'expect': 'Instance data 31 = 3', 'log': 'chat', 'after': 'w4', 'within': 2, 'min': 1, 'quote': 'Expected: patrol done (instance 31 = 3)'},
                               {'forbid_err': True, 'log': 'console', 'after': 'q0', 'quote': 'Must not: an error in the console'},
                               {'eyes': 'm3+10', 'quote': 'Expected: Plugger attacks One, standing at the bar'},
                               {'eyes': 'kl+17', 'quote': 'Expected: by Phalanx in the bar door the patrol (Fireguard Destroyer and two Anvilrage Officers)'}]}]},
 'b289r': {'step': [{'card_text': 'at rest: slot 0 = 0, gates at rest, the arena spectator has faction 54',
                     'actions': [{'say': '.gm on'},
                                 {'wait': 1},
                                 {'say': '.god on'},
                                 {'wait': 1},
                                 {'lua': "TargetUnit('player') local l = UnitLevel('player') if l < 60 then SendChatMessage('.levelup '..(60 - l), 'SAY') end return 'level '..l"},
                                 {'wait': 3},
                                 {'say': '.go xyz -7178.4 -922.2 166.1 0'},
                                 {'wait': 6},
                                 {'say': '.instance unbind 230'},
                                 {'wait': 2},
                                 {'lua': "function trtwatch() if not trtW then trtW = CreateFrame('Frame') local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE' } "
                                         "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end) end "
                                         "trtLog = '' return 'watch' end function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end function trttarget(n) ClearTarget() "
                                         "TargetByName(n, true) return tostring(UnitName('target')) end function trthas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), "
                                         '2 do if string.find(o[i], label, 1, true) then n = n + 1 end end return n end function trtpick(label) local o = { GetGossipOptions() } for i = 1, '
                                         "table.getn(o), 2 do if string.find(o[i], label, 1, true) then SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end return 'no option ' .. label "
                                         'end function trtturn() if QuestFrameRewardPanel:IsVisible() then if GetNumQuestChoices() > 0 then GetQuestReward(1) else GetQuestReward(0) end return '
                                         "'reward' end if QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end if QuestFrameGreetingPanel:IsVisible() then "
                                         "SelectActiveQuest(1) return 'greeting' end if GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end function "
                                         "trtkill() TargetNearestEnemy() if UnitExists('target') and UnitIsEnemy('player', 'target') and not UnitIsDead('target') then SendChatMessage('.damage "
                                         "500000', 'SAY') return 'k ' .. tostring(UnitName('target')) end return 'none' end function trtsee(n) ClearTarget() TargetByName(n, true) if "
                                         "UnitExists('target') then return 'see ' .. n .. ' dead=' .. tostring(UnitIsDead('target') and 1 or 0) end return 'see ' .. n .. ' none' end return "
                                         "'helpers'"},
                                 {'wait': 1},
                                 {'lua': 'return trtwatch()'},
                                 {'wait': 1},
                                 {'say': '.go creature 47477'},
                                 {'wait': 8},
                                 {'lua': 'return trttarget("Magmus")'},
                                 {'wait': 1},
                                 {'wait': 1},
                                 {'mark': 'ai'},
                                 {'say': '.npc aiinfo'},
                                 {'wait': 2},
                                 {'say': '.go creature 47696'},
                                 {'wait': 8},
                                 {'lua': 'return trttarget("Arena Spectator")'},
                                 {'wait': 1},
                                 {'wait': 1},
                                 {'mark': 'f0'},
                                 {'say': '.npc info'},
                                 {'wait': 3},
                                 {'mark': 'r0'},
                                 {'say': '.debug instancedata 0'},
                                 {'wait': 2},
                                 {'mark': 'r1'},
                                 {'say': '.gobject info 18280'},
                                 {'wait': 2},
                                 {'mark': 'r2'},
                                 {'say': '.gobject info 15332'},
                                 {'wait': 2},
                                 {'mark': 'r3'},
                                 {'say': '.gobject info 15309'},
                                 {'wait': 2},
                                 {'mark': 'r4'},
                                 {'say': '.gobject info 15295'},
                                 {'wait': 2},
                                 {'say': '.go xyz 596.4 -198.5 -54.1 230'},
                                 {'wait': 5},
                                 {'lua': "TargetByName('Ograbisi', true) return 'ograbisi'"},
                                 {'wait': 1},
                                 {'mark': 'rest'},
                                 {'aim': 'target'},
                                 {'shot': 'rest'},
                                 {'wait': 1}],
                     'checks': [{'expect': 'Instance data 0 = 0', 'log': 'chat', 'after': 'r0', 'within': 3, 'min': 1, 'quote': 'Precondition: Ring not started'},
                                {'expect': 'GO State: 1', 'log': 'chat', 'after': 'r1', 'within': 3, 'min': 1, 'quote': 'Precondition: gate 18280 shut'},
                                {'expect': 'GO State: 1', 'log': 'chat', 'after': 'r2', 'within': 3, 'min': 1, 'quote': 'Precondition: gate 15332 shut'},
                                {'expect': 'GO State: 0', 'log': 'chat', 'after': 'r3', 'within': 3, 'min': 1, 'quote': 'Precondition: gate 15309 open'},
                                {'expect': 'GO State: 1', 'log': 'chat', 'after': 'r4', 'within': 3, 'min': 1, 'quote': 'Precondition: gate 15295 shut'},
                                {'expect': 'Faction Template: 54.', 'log': 'chat', 'after': 'f0', 'within': 3, 'min': 1, 'quote': 'Precondition: Arena Spectator has faction 54 before Ring ends'},
                                {'eyes': 'rest', 'quote': 'Precondition: arena empty'},
                                {'forbid_err': True, 'log': 'console', 'after': 'r0', 'quote': 'Must not: an error in the console'}]},
                    {'card_text': 'entry: Grimstone, „You have been sentenced to death…“, slot 0 = 1, gate 15309 shut',
                     'actions': [{'say': '.gm on'},
                                 {'wait': 1},
                                 {'say': '.go xyz 596.4 -198.5 -54.1 230'},
                                 {'wait': 5},
                                 {'say': '.gm off'},
                                 {'wait': 3},
                                 {'say': '.gm visible on'},
                                 {'wait': 1},
                                 {'lua': "ClearTarget() return 'cleared'"},
                                 {'wait': 1},
                                 {'mark': 'a1'},
                                 {'say': '.go xyz 596.4 -188.5 -54.1 230'},
                                 {'wait': 3},
                                 {'say': '.go xyz 596.4 -198.5 -54.1 230'},
                                 {'wait': 2},
                                 {'say': '.go xyz 596.4 -188.5 -54.1 230'},
                                 {'wait': 2},
                                 {'mark': 'a2'},
                                 {'say': '.debug instancedata 0'},
                                 {'wait': 2},
                                 {'wait': 6},
                                 {'mark': 'r5'},
                                 {'say': '.gobject info 15309'},
                                 {'wait': 2},
                                 {'lua': 'return trttarget("High Justice Grimstone")'},
                                 {'wait': 1},
                                 {'wait': 1},
                                 {'mark': 'ag'},
                                 {'say': '.npc aiinfo'},
                                 {'wait': 2},
                                 {'mark': 'grim'},
                                 {'aim': 'target'},
                                 {'shot': 'grim'},
                                 {'wait': 1}],
                     'checks': [{'expect': 'You have been sentenced to death for crimes against the Dark Iron nation!',
                                 'log': 'chat',
                                 'after': 'a1',
                                 'within': 15,
                                 'min': 1,
                                 'quote': 'Expected: „You have been sentenced to death…“'},
                                {'expect': 'Instance data 0 = 1', 'log': 'chat', 'after': 'a2', 'within': 3, 'min': 1, 'quote': 'Expected: Ring running (0 = 1)'},
                                {'expect': 'The Sons of Thaurissan shall watch you perish in the Ring of the Law!',
                                 'log': 'chat',
                                 'after': 'a1',
                                 'within': 20,
                                 'min': 1,
                                 'quote': 'Expected: „The Sons of Thaurissan shall watch you perish…“'},
                                {'expect': 'GO State: 1', 'log': 'chat', 'after': 'r5', 'within': 3, 'min': 1, 'quote': 'Expected: gate 15309 shuts'},
                                {'expect': 'AIName: EventAI', 'log': 'chat', 'after': 'ag', 'within': 3, 'min': 1, 'quote': 'Expected: Grimstone runs on rows (EventAI)'},
                                {'forbid': 'npc_grimstoneAI', 'log': 'chat', 'after': 'ag', 'within': 3, 'quote': 'Must not: the class npc_grimstoneAI on a rows world'},
                                {'eyes': 'grim', 'quote': 'Expected: Grimstone stands at the gate'},
                                {'forbid_err': True, 'log': 'console', 'after': 'a1', 'quote': 'Must not: an error in the console'}]},
                    {'card_text': 'two waves of four: gate 18280 opens and shuts after the eighth creature; „Haha!…“, „But your real punishment lies ahead.“',
                     'actions': [{'mark': 'w0'},
                                 {'wait': 38},
                                 {'mark': 'g1'},
                                 {'say': '.gobject info 18280'},
                                 {'wait': 2},
                                 {'until': "return trtheard('Good riddance!')", 'say': '.aoedamage 60000 15', 'every': 5, 'max': 16},
                                 {'wait': 20},
                                 {'mark': 'g2'},
                                 {'say': '.gobject info 18280'},
                                 {'wait': 2},
                                 {'wait': 8},
                                 {'mark': 'g3'},
                                 {'say': '.gobject info 15332'},
                                 {'wait': 2},
                                 {'mark': 'waves'},
                                 {'shot': 'waves'},
                                 {'wait': 1}],
                     'checks': [{'expect': 'Unleash the fury and let it be done!',
                                 'log': 'chat',
                                 'after': 'w0',
                                 'before': 'g1',
                                 'min': 1,
                                 'quote': 'Expected: „Unleash the fury and let it be done!“'},
                                {'expect': 'GO State: 0', 'log': 'chat', 'after': 'g1', 'within': 3, 'min': 1, 'quote': 'Expected: gate 18280 open'},
                                {'expect': 'Haha! I bet you thought you were done!',
                                 'log': 'chat',
                                 'after': 'w0',
                                 'before': 'g2',
                                 'min': 1,
                                 'quote': 'Expected: „Haha! I bet you thought you were done!“'},
                                {'expect': 'But your real punishment lies ahead.',
                                 'log': 'chat',
                                 'after': 'w0',
                                 'before': 'g2',
                                 'min': 1,
                                 'quote': 'Expected: „But your real punishment lies ahead.“'},
                                {'expect': 'GO State: 1', 'log': 'chat', 'after': 'g2', 'within': 3, 'min': 1, 'quote': 'Expected: after eight creatures gate 18280 shuts'},
                                {'expect': 'Good riddance!', 'log': 'chat', 'after': 'w0', 'before': 'g2', 'min': 1, 'quote': 'Expected: Grimstone „Good riddance!“ after the eighth creature, before the boss'},
                                {'expect': 'seen 9027 hp',
                                 'any': ['seen 9028 hp', 'seen 9029 hp', 'seen 9030 hp', 'seen 9031 hp', 'seen 9032 hp'],
                                 'log': 'wire',
                                 'after': 'w0',
                                 'before': 'g3',
                                 'min': 1,
                                 'quote': 'Expected: the Ring boss comes into the arena'},
                                {'expect': 'GO State: 0', 'log': 'chat', 'after': 'g3', 'within': 3, 'min': 1, 'quote': 'Expected: gate 15332 opens for the boss'},
                                {'eyes': 'waves', 'quote': 'Expected: the creatures lie in the arena'},
                                {'forbid_err': True, 'log': 'console', 'quote': 'Must not: an error in the console'}]},
                    {'card_text': 'boss: „Good riddance!“; not done while the boss lives; the boss comes, falls, slot 0 = 3, gate 15332 shut, 15295 and 15309 open, spectators neutral',
                     'actions': [{'until': 'return false', 'say': '.aoedamage 60000 15', 'every': 5, 'max': 5},
                                 {'mark': 'bs'},
                                 {'say': '.aoedamage 60000 15'},
                                 {'wait': 2},
                                 {'until': 'return false', 'say': '.aoedamage 60000 15', 'every': 5, 'max': 6},
                                 {'wait': 12},
                                 {'mark': 'r6'},
                                 {'say': '.debug instancedata 0'},
                                 {'wait': 2},
                                 {'mark': 'r7'},
                                 {'say': '.gobject info 15332'},
                                 {'wait': 2},
                                 {'mark': 'r8'},
                                 {'say': '.gobject info 15295'},
                                 {'wait': 2},
                                 {'mark': 'r9'},
                                 {'say': '.gobject info 15309'},
                                 {'wait': 2},
                                 {'say': '.go creature 47696'},
                                 {'wait': 8},
                                 {'lua': 'return trttarget("Arena Spectator")'},
                                 {'wait': 1},
                                 {'wait': 1},
                                 {'mark': 'f1'},
                                 {'say': '.npc info'},
                                 {'wait': 3},
                                 {'mark': 'done'},
                                 {'face': 'target'},
                                 {'shot': 'done'},
                                 {'wait': 1}],
                     'checks': [{'expect': 'Instance data 0 = 3', 'log': 'chat', 'after': 'r6', 'within': 3, 'min': 1, 'quote': 'Expected: Ring done (0 = 3)'},
                                {'expect': 'GO State: 1', 'log': 'chat', 'after': 'r7', 'within': 3, 'min': 1, 'quote': 'Expected: gate 15332 shuts'},
                                {'expect': 'GO State: 0', 'log': 'chat', 'after': 'r8', 'within': 3, 'min': 1, 'quote': 'Expected: gate 15295 open'},
                                {'expect': 'GO State: 0', 'log': 'chat', 'after': 'r9', 'within': 3, 'min': 1, 'quote': 'Expected: gate 15309 open'},
                                {'expect': 'Faction Template: 15.', 'log': 'chat', 'after': 'f1', 'within': 3, 'min': 1, 'quote': 'Expected: the spectators are neutral after Ring (15, was 54)'},
                                {'eyes': 'done', 'quote': 'Expected: arena open, spectators calm'},
                                {'forbid_err': True, 'log': 'console', 'quote': 'Must not: an error in the console'}]}]},
 'b289rw': {'step': [{'card_text': 'start: Ring running, first wave',
                      'actions': [{'say': '.gm on'},
                                  {'wait': 1},
                                  {'say': '.god on'},
                                  {'wait': 1},
                                  {'lua': "TargetUnit('player') local l = UnitLevel('player') if l < 60 then SendChatMessage('.levelup '..(60 - l), 'SAY') end return 'level '..l"},
                                  {'wait': 3},
                                  {'say': '.go xyz -7178.4 -922.2 166.1 0'},
                                  {'wait': 6},
                                  {'say': '.instance unbind 230'},
                                  {'wait': 2},
                                  {'lua': "function trtwatch() if not trtW then trtW = CreateFrame('Frame') local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE' } "
                                          "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end) end "
                                          "trtLog = '' return 'watch' end function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end function trttarget(n) ClearTarget() "
                                          "TargetByName(n, true) return tostring(UnitName('target')) end function trthas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), "
                                          '2 do if string.find(o[i], label, 1, true) then n = n + 1 end end return n end function trtpick(label) local o = { GetGossipOptions() } for i = 1, '
                                          "table.getn(o), 2 do if string.find(o[i], label, 1, true) then SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end return 'no option ' .. label "
                                          'end function trtturn() if QuestFrameRewardPanel:IsVisible() then if GetNumQuestChoices() > 0 then GetQuestReward(1) else GetQuestReward(0) end return '
                                          "'reward' end if QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end if QuestFrameGreetingPanel:IsVisible() then "
                                          "SelectActiveQuest(1) return 'greeting' end if GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end function "
                                          "trtkill() TargetNearestEnemy() if UnitExists('target') and UnitIsEnemy('player', 'target') and not UnitIsDead('target') then SendChatMessage('.damage "
                                          "500000', 'SAY') return 'k ' .. tostring(UnitName('target')) end return 'none' end function trtsee(n) ClearTarget() TargetByName(n, true) if "
                                          "UnitExists('target') then return 'see ' .. n .. ' dead=' .. tostring(UnitIsDead('target') and 1 or 0) end return 'see ' .. n .. ' none' end return "
                                          "'helpers'"},
                                  {'wait': 1},
                                  {'lua': 'return trtwatch()'},
                                  {'wait': 1},
                                  {'say': '.go creature 47477'},
                                  {'wait': 8},
                                  {'lua': 'return trttarget("Magmus")'},
                                  {'wait': 1},
                                  {'wait': 1},
                                  {'mark': 'ai'},
                                  {'say': '.npc aiinfo'},
                                  {'wait': 2},
                                  {'say': '.gm on'},
                                  {'wait': 1},
                                  {'say': '.go xyz 596.4 -198.5 -54.1 230'},
                                  {'wait': 5},
                                  {'say': '.gm off'},
                                  {'wait': 3},
                                  {'say': '.gm visible on'},
                                  {'wait': 1},
                                  {'lua': "ClearTarget() return 'cleared'"},
                                  {'wait': 1},
                                  {'mark': 'a1'},
                                  {'say': '.go xyz 596.4 -188.5 -54.1 230'},
                                  {'wait': 3},
                                  {'say': '.go xyz 596.4 -198.5 -54.1 230'},
                                  {'wait': 2},
                                  {'say': '.go xyz 596.4 -188.5 -54.1 230'},
                                  {'wait': 2},
                                  {'wait': 30},
                                  {'mark': 'w0'},
                                  {'say': '.debug instancedata 0'},
                                  {'wait': 2},
                                  {'mark': 'w1'},
                                  {'say': '.gobject info 18280'},
                                  {'wait': 2},
                                  {'until': "local w = { 'Dredge Worm', 'Deep Stinger', 'Dark Screecher', 'Burrowing Thundersnout', 'Cave Creeper', 'Borer Beetle' } local n = "
                                            "tostring(UnitName('target')) for i = 1, table.getn(w) do if n == w[i] and not UnitIsDead('target') and CheckInteractDistance('target', 4) ~= nil then "
                                            'return true end end for i = 1, table.getn(w) do TargetByName(w[i], true) end return false',
                                   'every': 1,
                                   'max': 20},
                                  {'mark': 'wave'},
                                  {'aim': 'target'},
                                  {'shot': 'wave'},
                                  {'wait': 1}],
                      'checks': [{'expect': 'Instance data 0 = 1', 'log': 'chat', 'after': 'w0', 'within': 3, 'min': 1, 'quote': 'Precondition: Ring running (0 = 1)'},
                                 {'expect': 'GO State: 0', 'log': 'chat', 'after': 'w1', 'within': 3, 'min': 1, 'quote': 'Precondition: gate 18280 open mid-wave'},
                                 {'eyes': 'wave', 'quote': 'Precondition: creatures in the arena'},
                                 {'forbid_err': True, 'log': 'console', 'after': 'a1', 'quote': 'Must not: an error in the console'}]},
                     {'card_text': 'wipe before the boss: One leaves, slot 0 = 0, the gates reset, Grimstone disappears',
                      'actions': [{'say': '.gm on'},
                                  {'wait': 1},
                                  {'say': '.go creature 47703'},
                                  {'wait': 8},
                                  {'say': '.gm off'},
                                  {'wait': 3},
                                  {'say': '.gm visible on'},
                                  {'wait': 1},
                                  {'mark': 'w2'},
                                  {'wait': 20},
                                  {'mark': 'w3'},
                                  {'say': '.debug instancedata 0'},
                                  {'wait': 2},
                                  {'mark': 'w4'},
                                  {'say': '.gobject info 18280'},
                                  {'wait': 2},
                                  {'mark': 'w5'},
                                  {'say': '.gobject info 15332'},
                                  {'wait': 2},
                                  {'mark': 'w6'},
                                  {'say': '.gobject info 15309'},
                                  {'wait': 2},
                                  {'mark': 'wg'},
                                  {'lua': "return trtsee('High Justice Grimstone')"},
                                  {'wait': 1},
                                  {'mark': 'wiped'},
                                  {'shot': 'wiped'},
                                  {'wait': 1}],
                      'checks': [{'expect': 'Instance data 0 = 0', 'log': 'chat', 'after': 'w3', 'within': 3, 'min': 1, 'quote': 'Expected: a wipe before the boss returns Ring to the start (0 = 0)'},
                                 {'expect': 'GO State: 1', 'log': 'chat', 'after': 'w4', 'within': 3, 'min': 1, 'quote': 'Expected: gate 18280 shuts'},
                                 {'expect': 'GO State: 1', 'log': 'chat', 'after': 'w5', 'within': 3, 'min': 1, 'quote': 'Expected: gate 15332 shut'},
                                 {'expect': 'GO State: 0', 'log': 'chat', 'after': 'w6', 'within': 3, 'min': 1, 'quote': 'Expected: gate 15309 open'},
                                 {'expect': 'see High Justice Grimstone none', 'log': 'lua', 'after': 'wg', 'within': 2, 'min': 1, 'quote': 'Expected: Grimstone disappears'},
                                 {'eyes': 'wiped', 'quote': 'Expected: One at the bar, Ring empty'},
                                 {'forbid_err': True, 'log': 'console', 'after': 'w2', 'quote': 'Must not: an error in the console'}]},
                     {'card_text': 'again into the boss phase and out: the boss stays; on return gate 15309 is shut and the boss attacks One',
                      'actions': [{'say': '.gm on'},
                                  {'wait': 1},
                                  {'say': '.go xyz 596.4 -198.5 -54.1 230'},
                                  {'wait': 5},
                                  {'say': '.gm off'},
                                  {'wait': 3},
                                  {'say': '.gm visible on'},
                                  {'wait': 1},
                                  {'lua': "ClearTarget() return 'cleared'"},
                                  {'wait': 1},
                                  {'mark': 'b1'},
                                  {'say': '.go xyz 596.4 -188.5 -54.1 230'},
                                  {'wait': 3},
                                  {'say': '.go xyz 596.4 -198.5 -54.1 230'},
                                  {'wait': 2},
                                  {'say': '.go xyz 596.4 -188.5 -54.1 230'},
                                  {'wait': 2},
                                  {'wait': 38},
                                  {'lua': 'return trtwatch()'},
                                  {'wait': 1},
                                  {'until': "return trtheard('Good riddance!')", 'say': '.aoedamage 60000 15', 'every': 5, 'max': 24},
                                  {'wait': 15},
                                  {'mark': 'w7'},
                                  {'say': '.gobject info 15332'},
                                  {'wait': 2},
                                  {'say': '.gm on'},
                                  {'wait': 1},
                                  {'say': '.go creature 47703'},
                                  {'wait': 8},
                                  {'say': '.gm off'},
                                  {'wait': 3},
                                  {'say': '.gm visible on'},
                                  {'wait': 1},
                                  {'mark': 'b2'},
                                  {'wait': 14},
                                  {'mark': 'w8'},
                                  {'say': '.debug instancedata 0'},
                                  {'wait': 2},
                                  {'mark': 'w9'},
                                  {'say': '.debug instancedata 52'},
                                  {'wait': 2},
                                  {'mark': 'b3'},
                                  {'say': '.go xyz 596.4 -198.5 -54.1 230'},
                                  {'wait': 3},
                                  {'say': '.go xyz 596.4 -188.5 -54.1 230'},
                                  {'wait': 3},
                                  {'mark': 'b4'},
                                  {'wait': 8},
                                  {'mark': 'wa'},
                                  {'say': '.gobject info 15309'},
                                  {'wait': 2},
                                  {'mark': 'back'},
                                  {'shot': 'back'},
                                  {'wait': 1}],
                      'checks': [{'expect': 'GO State: 0', 'log': 'chat', 'after': 'w7', 'within': 3, 'min': 1, 'quote': 'Precondition: gate 15332 open, the boss is out'},
                                 {'expect': 'Instance data 0 = 1', 'log': 'chat', 'after': 'w8', 'within': 3, 'min': 1, 'quote': 'Expected: a wipe in the boss phase does not reset Ring (0 stays 1)'},
                                 {'expect': 'Instance data 52 = 1', 'log': 'chat', 'after': 'w9', 'within': 3, 'min': 1, 'quote': 'Expected: the wipe recorded (slot 52 = 1)'},
                                 {'expect': 'GO State: 1', 'log': 'chat', 'after': 'wa', 'within': 3, 'min': 1, 'quote': 'Expected: the player returning shuts gate 15309'},
                                 {'expect': 'Gorosh the Dervish',
                                  'any': ['Grizzle', 'Eviscerator', "Ok'thor the Breaker", "Anub'shiah", 'Hedrum the Creeper'],
                                  'log': 'combat',
                                  'after': 'b3',
                                  'within': 12,
                                  'min': 1,
                                  'quote': 'Expected: the Ring boss hits One after the return (Q6)'},
                                 {'eyes': 'back', 'quote': 'Expected: the boss in the arena attacks'},
                                 {'forbid_err': True, 'log': 'console', 'after': 'b1', 'quote': 'Must not: an error in the console'}]}]}}


# ---------------------------------------------------------------- brd-jail, brd-jail-fail
# The escort machinery (the follow, the sweeps, the hops, the cells' doors) was found by the old card a12j over several runs; the new cards take its steps
# whole (inlined in `LEGACY` above) and add the row ids, the premise flags, the preconditions and the trash line. What the
# old card cannot say is new here: JB1's "not offered again after a fail" (the step `Offered again`).
OLD_JAIL = "a12j"
JB_MAP = {  # (old step index, old check index): the rows the old check reads, with the source
    (0, 3): "JB1 premise: the cell 35810 shut", (0, 4): "JB1: the cell 35810 opens to One's key (`bd:1912-1939`, `rows:1359-1362`)", (4, 1): "JB1 premise: the cell 35810 shut", (4, 2): "JB1: the cell 35810 opens to One's key (`bd:1912-1939`, `rows:1359-1362`)", (5, 2): "JB1 premise: the cell 35810 shut", (5, 3): "JB1: the cell 35810 opens to One's key (`bd:1912-1939`, `rows:1359-1362`)",
    (5, 1): "JB2: the door 15605 (`bd:1912-1939`, `rows:1359-1362`)", (0, 5): "JB2 premise: the supply door 15380 shut", (0, 6): "JB3 premise: the crate 43119 stands", (0, 7): "JB1 premise: data 38 = 0", (3, 0): "JB5 premise: the cell 15645 shut",
    (0, 0): "JB2 (`bd:1663-1826`)", (0, 1): "W2 (`ldr:31-42`)", (0, 2): "JB2: the door 15605 (`bd:1912-1939`, `rows:1359-1362`)",
    (0, 8): "JB1: Windsor gives 4322 and turns friendly (`bd:1803-1821`, quest_start `rows:1397`)", (0, 9): "JB2: WP1 (`bd:1663-1826`, `rows:539-548`)",
    (0, 10): "JB2/JB4: at Dughal's cell (`bd:1663-1826`, `bd:1364-1442`)", (0, 11): "JB4: Dughal's gossip (`bd:1364-1442`, `rows:549-551`)",
    (0, 12): "JB4 (`bd:1829-1906`)", (0, 13): "JB2 (`bd:1663-1826`)", (0, 14): "JB4 (`bd:1364-1442`, `rows:549-551`)", (0, 15): "JB2/JB4 (`bd:1663-1826`)",
    (0, 16): "JB4: Dughal leaves (`bd:1364-1442`)", (0, 17): "JB4: Dughal DONE, `.debug instancedata 39` (`bd:1364-1442`, `rows:549-551`)",
    (0, 18): "JB2: WP12 the supply room (`bd:1663-1826`)", (0, 19): "JB2: WP16-18 the crate (`bd:1663-1826`)", (0, 20): "JB3: Reginald after the handover (`bd:1663-1826`)",
    (0, 21): "JB2: WP13 / 14 the door (`bd:1663-1826`)", (0, 22): "JB3: the crate gone (`bd:1663-1826`)",
    (0, 23): "JB3: the supply room DONE, `.debug instancedata 40` (`bd:1663-1826`, `rows:37-38`)",
    (1, 0): "JB5: the cell door 15304 (`bd:1912-1939`)", (1, 1): "JB3: Windsor gone (`bd:1663-1826`, `rows:37-38`)", (1, 2): "JB3: Reginald 9682 (`bd:1663-1826`)",
    (1, 3): "JB3: Reginald faction 11 (`bd:1663-1826`)", (1, 4): "JB6: Jaz's stop (`bd:1585-1655`)", (1, 5): "JB6 (`bd:1585-1655`)",
    (1, 6): "JB6: Ograbisi \"needs new hat\" (`bd:1585-1655`, -1230038)", (1, 7): "JB7: Frenzy 15167 (`bd:1553-1569`)", (1, 8): "JB7: a line by the attacker (`bd:1553-1569`)",
    (1, 9): "JB6 (`bd:1585-1655`)", (1, 10): "JB7: the aura ends after 30 s (`bd:1553-1569`)",
    (2, 0): "JB6 (`bd:1585-1655`)", (2, 1): "JB5: the door 15607 (`bd:1912-1939`)", (2, 2): "JB5: the door 15628 (`bd:1912-1939`)", (2, 3): "JB6: Shill (-1230035; `bd:1585-1655`)",
    (2, 4): "JB6 (`bd:1585-1655`)", (2, 5): "JB6 (`bd:1585-1655`)", (2, 6): "JB6 (`bd:1585-1655`)", (2, 7): "JB6: Crest's stop (`bd:1585-1655`)",
    (2, 8): "JB6 (`bd:1585-1655`)", (2, 9): "JB5: Crest says -1230036 (`bd:1912-1939`)", (2, 10): "JB6 (`bd:1585-1655`)", (2, 11): "JB6 (`bd:1585-1655`)", (2, 12): "JB6: Tobias' stop (`bd:1585-1655`)",
    (3, 1): "JB5: the door 15645 (`bd:1912-1939`)", (3, 2): "JB4: Tobias' gossip (`bd:1829-1906`, `rows:569-570`)", (3, 3): "JB4 (`bd:1829-1906`)", (3, 4): "JB4 (`bd:1829-1906`)",
    (3, 5): "JB6 (`bd:1585-1655`)", (3, 6): "JB4: Tobias leaves, `.debug instancedata 41` (`bd:1829-1906`)", (3, 7): "JB8: WP32 (`bd:1445-1660`)", (3, 8): "JB8 (`bd:1445-1660`)",
    (3, 9): "JB8: the quest credit (`bd:1445-1660`, rows credit to members within 74 yd `rows:43-44`)", (3, 10): "JB8: the jail break DONE, `.debug instancedata 38` (`bd:1445-1660`)",
    (3, 11): "JB8 (`bd:1445-1660`)", (3, 12): "JB4 (`bd:1829-1906`)", (3, 13): "JB4: Tobias DONE (`bd:1829-1906`)",
    (4, 0): "W2 (`ldr:31-42`)", (4, 4): "JB9 (c): the group member lost nearby is no fail (`bd:1577-1583`, map events `rows:34-37`)", (4, 5): "JB9 (c) (`bd:1663-1826`)",
    (4, 6): "JB9 (a): the group lost: the quest fails (`bd:1577-1583`, map event 230038 `rows:34-37`)", (4, 7): "JB9 (a): Windsor gone (`bd:1663-1826`)",
    (4, 8): "JB9 (a): `.debug instancedata 38` = 2 (`bd:1577-1583`)",
    (5, 0): "W2 (`ldr:31-42`)", (5, 5): "JB9 (b): Reginald dead: the quest fails at once (`bd:1577-1583`, map event 230039 `rows:34-37`)", (5, 6): "JB9 (b): `.debug instancedata 38` = 2 (`bd:1577-1583`)",
}
JB_STEP = {0: "Jail 1: accept, Windsor's cell, Dughal, the supply room", 1: "Jail 2: the handover, Jaz and Ograbisi", 2: "Jail 3: Shill and Crest Killer",
           3: "Jail 4: Tobias, the exit, the credit", 4: "Fail (a) and (c): the group lost, a member lost nearby", 5: "Fail (b): Reginald killed"}
PREM_RE = re.compile(r"^(P|p)recondition|^reading|^precondition", re.I)


def _legacy_steps(idx, rename=None):
    rename = rename or {}
    d = LEGACY[OLD_JAIL]
    out = []
    for i in idx:
        s = d["step"][i]
        chk = []
        for j, c in enumerate(s.get("checks", [])):
            c = dict(c)
            if c.get("after") in rename:
                c["after"] = rename[c["after"]]
            q = c.get("quote", "")
            rid = JB_MAP.get((i, j))
            low = q.lower()
            if "premise" not in c and (low.startswith("precondition") or low.startswith("reading")):
                c["premise"] = True
            if rid:
                c["quote"] = "%s -- %s" % (rid, q)
            chk.append(c)
        txt = "%s. Original text of the step (a12j, in Czech): %s" % (JB_STEP[i], s["card_text"])
        acts = [({k: (rename.get(v, v) if k == "mark" else v) for k, v in a.items()}, None) for a in s["actions"]]
        for k_, (a_, _c) in enumerate(acts):
            if a_.get("mark") == "ai":
                acts[k_:k_] = [state_read(9023), w(1)]
                break
        out.append(Step(JB_STEP[i], txt, acts, chk))
    return out, d


def card_jail():
    steps, d = _legacy_steps([0, 1, 2, 3], {"m1": "ai"})
    # the instance reset: the party step grouped Two with One, and a group carries its own instance bind; Two is
    # removed first (the group disbands and its bind goes; she is not reloaded in this run: a second `.partybot load`
    # after `.partybot remove` logs her in at her DB position outside the instance), then One selected says
    # `.instance unbind all` after `.god on`, and the jail break is One's alone. The state read at the subject says
    # whether the instance is fresh: its clause is a premise, so a reused instance prints the state and the card goes on.
    a0 = steps[0].actions
    u = next(i for i, (a, _c) in enumerate(a0) if a.get("say") == ".instance unbind 230")
    a0[u:u + 2] = [two_select("FALLBACK, setup: Two selected (the core's `.partybot remove` acts on the selected player)"), w(0.5),
                   say(".partybot remove", "FALLBACK, setup: Two leaves the group (the group's instance bind goes with it) and logs out; the jail break is One's alone"), w(6),
                   lua("ClearTarget() TargetUnit('player') return 'self'", "the GM command's target is One himself (`.instance unbind` acts on the selected player)"), w(0.5),
                   say(".god on", "FALLBACK, setup: One in god mode, selected"), w(1),
                   say(".instance unbind all", "FALLBACK, setup: One selected, his saved instances unbound (the core's unbind acts on the selected player), so the hop enters a new instance"), w(2)]
    s = next(i for i, (a, _c) in enumerate(a0) if "state" in a)
    a0[s:s] = [mark("inst")]
    a0[s + 2:s + 2] = [mark("inste")]
    steps[0].checks.append(E('"fresh":true', "chat", after="inst", before="inste", mn=1, premise=True,
                             quote="precondition: the instance One enters is fresh (the `.trace state` reply); if it is not, the state is printed and the card goes on"))
    hd = ("Measures W2, X1, JB1-JB8. The four steps are the old card a12j's Krok 1-4 whole (the escort's follow, the sweeps of the path and the cells are its work); "
          "each clause carries its row id and source. JB10 (Windsor's aggro lines) is read by brd-jail-fail: here the escort is swept clear of enemies, so "
          "nothing attacks Windsor. Two is removed before the instance reset (the group disbands and its bind goes) and is not reloaded: the jail break is One's alone, "
          "so every credit clause reads One's quest log. [setup] writes 4264 / 4282 rewarded and "
          "4322 absent for One. The instance reset (Two out, `.instance unbind all` on the selected One) runs before the hop into the dungeon; the fresh state is a premise, not a hard precondition.")
    add(Card("brd-jail", "_events", "Blackrock Depths: the jail break (quest 4322) -- Windsor, Dughal, Reginald, the cells, Tobias, the credit (JB1-JB8)", steps, 2000, SP_COVERS, [hd],
             party=("One", "Two"), setup_reason=SETUP_WHY, setup=d["setup"], trash="clear", fresh=False,
             trash_why="the escort's path is swept by the card itself (`.aoedamage` at the spots along it, a22's idiom): an escort NPC has no defender in the party, so each fresh instance is cleared before the accept"))


JB_HELPERS = LEGACY[OLD_JAIL]["step"][0]["actions"][8]["lua"]  # a12j Krok 1 defined trthas .. trtstay once for all six steps


def card_jail_fail():
    steps, d = _legacy_steps([4, 5], {"m5": "ai"})
    # the JB1 cell door is opened from close beside Windsor: the walk from the accept spot stops short, so each fail
    # step hops to Windsor's live spot first (the `.go creature 47622` retry of the other JB steps), waits for position,
    # and only then reads the cell door
    for st, mk in ((steps[0], "wd50"), (steps[1], "wd60")):
        k = next(i for i, (a, _c) in enumerate(st.actions) if a.get("mark") == mk)
        st.actions[k:k] = [until("ClearTarget() TargetByName('Marshal Windsor', true) return UnitName('target') == 'Marshal Windsor' and CheckInteractDistance('target', 4) and true or false",
                                 every=3, mx=4, sayc=".go creature 47622",
                                 c="FALLBACK: One hops to Windsor's live spot (`.go creature 47622`), repeated until he is beside the cell"),
                           mark("wn" + mk[2:]),
                           lua("ClearTarget() TargetByName('Marshal Windsor', true) if UnitName('target') ~= 'Marshal Windsor' then return 'wn none' end return 'wn ' .. (CheckInteractDistance('target', 4) and 'near' or 'far')",
                               "recorded: One's distance to Windsor before the cell read"),
                           w(1)]
    # a12j ran its six steps in one card: Krok 5 and 6 used the helpers Krok 1 defined (trtaccept, trtstay, trtqlog, trtwatch, trtheard,
    # trtpick). Alone here they would be nil: each fail step defines them first (review 2026-11-09).
    for st in steps:
        st.actions[0:0] = [lua(JB_HELPERS, "the escort helpers of a12j's Krok 1 (trthas, trtpick, trtaccept, trtqlog, trtwatch, trtheard, trtstay)"), w(1)]
    # JB10 (review 2026-11-09): Windsor's aggro line, in the fail (a) run while the escort walks, before One leaves (the fail does not need Windsor whole)
    st = steps[0]
    k = next(i for i, (a, _c) in enumerate(st.actions) if a.get("say") == ".go xyz 593 -132 -69 230")
    heard = "trtheard('You locked up the wrong Marshal') or trtheard('sorry now') or trtheard('You better hold me back')"
    st.actions[k:k] = [lua("return trtwatch()", "the monster chat watch, emptied"), w(1), say(".gm on", "FALLBACK, setup: One unseen, so the guardsman goes for Windsor"), w(1), mark("j10"),
                       say(".npc summon 8891", "FALLBACK, setup: an Anvilrage Guardsman (faction 54) beside the escort: something attacks Windsor"),
                       until("return %s" % heard, every=1, mx=12)] + kills([("Anvilrage Guardsman", 8891)], "j10", 2) +                       [say(".gm off"), w(1), say(".gm visible on"), w(1), lua("ClearTarget() TargetUnit('player') return 'self'"), w(1)]
    st.checks.append(E(TXT[-1230011], "chat", after="j10", within=20, mn=1, any_=[TXT[-1230012], "You better hold me back"],
                       quote="JB10: Windsor in combat on the escort says one of his three aggro lines (-1230011..13, `bd:1758-1770`; rows 902341 -> script 902341 `rows:546`, `rows:768`, while map event 230038 runs)"))
    st.checks.append(E("hp- 8891 0/", after="dj10", before="dej10", mn=1, premise=True, quote="the guardsman's gated kill landed (premise: the escort goes on)"))
    # JB1 after a fail (review 2026-11-09): neither mode gates the offer -- the C++ gates the escort's start in QuestAccept (`bd:1804-1821`: only while
    # data 38 is NOT_STARTED), the rows end quest_start 4322 at once (`rows:1397`, D34). One's log still holds the failed 4322, so a bare click is
    # offered nothing on both modes whatever the rule: the quest is removed first, accepted again, and the read is that no escort starts.
    acts = [say(".gm on"), w(1), say(".go creature 47622", "FALLBACK, setup: to Windsor's spawn spot"), w(6),
            say(".respawn", "FALLBACK, setup: the spawn of Windsor 47622 is despawned by the fail; `.respawn` brings him back for the offer read"), w(4),
            lua("ClearTarget() TargetUnit('player') return 'self'"), w(0.5), say(".quest remove 4322", "FALLBACK, setup: the failed 4322 leaves One's log so it can be offered at all"), w(1)] + GM_OFF
    acts += [lua("return trtwatch()", "the monster chat watch, emptied"), w(1), mark("jo"), click(47622, "a player's click on Windsor"), w(3),
             lua("return 'offer=' .. (((QuestFrame:IsVisible() and 1) or 0) + (GetNumGossipAvailableQuests() or 0))", "recorded: the offer (not asserted: neither mode gates it)"),
             until("return trtaccept() == 'accepted'", every=2, mx=5), mark("ja"), w(1), lua("return trtqlog()", "the quest is in One's log again"), w(24)]
    a38, c38 = idat(38, 2, "j38", "JB1: the accept after a fail starts nothing: the jail break stays FAIL, `.debug instancedata 38` = 2 (`bd:1804-1821`, `rows:1397`)")
    acts += a38 + [mark("jae")]
    c0 = [E("qlog done=nil", "lua", after="ja", within=5, mn=1, premise=True, quote="premise: 4322 is accepted again (in One's log, not complete); otherwise cannot judge"),
          F(TXT[-1230014], "chat", after="ja", before="jae", quote="JB1: after a fail an accepted 4322 starts no escort: Windsor does not say \"%s\" (-1230014) (`bd:1804-1821` only from NOT_STARTED; `rows:1397`; D34)" % TXT[-1230014]),
          c38]
    again = Step("Offered again", "After the group's fail Windsor is respawned; One drops the failed quest, takes 4322 again: no escort starts, the jail break stays FAIL (JB1)", acts, c0)
    steps.insert(1, again)
    hd = ("Measures W2, X1, JB1, JB9, JB10. JB10: in the first fail run, while Windsor walks, an Anvilrage Guardsman is summoned beside the escort (One in GM, unseen) "
          "and Windsor says one of his three aggro lines; the guardsman dies to a gated kill. Each fail step defines the escort helpers itself (a12j defined them once in its Krok 1). The fails are the old card a12j's Krok 5 and 6 (a fresh instance each; the first lost the group, the second killed Reginald); Two is removed before each reset (the group's instance bind goes) and is not reloaded (a second load in the run logs her in outside the instance), so the fail steps run with One alone (One near: no fail; One 100 yd off: fail). `Offered "
          "again`: neither mode gates the offer (the C++ gates the escort's start in QuestAccept, `bd:1804-1821`; the rows end quest_start 4322, `rows:1397`), and One's log "
          "still holds the failed quest, so a bare click would be offered nothing on both modes: One drops 4322, takes it from a respawned Windsor, and the read is that no "
          "escort starts and data 38 stays 2 (JB1, D34). The offer itself is recorded, not asserted.")
    add(Card("brd-jail-fail", "_events", "Blackrock Depths: the jail break fails -- the group lost, Reginald killed, no restart, Windsor's aggro line (JB1, JB9, JB10)", steps, 1500, SP_COVERS, [hd],
             party=("One", "Two"), setup_reason=SETUP_WHY, setup=d["setup"], trash="clear",
             trash_why="the escort's first segments are swept by the card itself (`.aoedamage` at the spots along the path), a22's idiom"))


card_jail()
card_jail_fail()


# ---------------------------------------------------------------- brd-tomb
DWARVES = [("Anger'rel", 9035), ("Seeth'rel", 9038), ("Dope'rel", 9040), ("Gloom'rel", 9037), ("Vile'rel", 9036), ("Hate'rel", 9034), ("Doom'rel", 9039)]
DW_SPELL = {9035: 15580, 9038: 15044, 9040: 15582, 9037: 15284, 9036: 15587, 9034: 15232}  # r325: Dope'rel 15582, Hate'rel 15232 (the wire's counts)   # one list spell per dwarf (base EventAI / spell lists 90340-90400)
T7 = "`t7:165-186`, `t7:212-224`, 2300002 `rows:902-929`"
CHEST = 399065


def _faction_reads(prefix, faction, what, tspecs, quote_row):
    acts, chk = [], []
    for i, (nm, e) in enumerate(tspecs):
        mk = "%s%d" % (prefix, i)
        acts += [pick_alive(nm, every=0.5, mx=16), w(0.5), mark(mk), say(".npc info", "FALLBACK, a GM read: the dwarf's faction"), w(2)]
        chk.append(E("Faction Template: %d." % faction, "chat", after=mk, within=3, mn=1, quote="%s: %s %s (%s)" % (quote_row[0], nm, what, quote_row[1])))
    return acts, chk


def card_tomb():
    n, e = "Doom'rel", 9039
    cls = ["boss_doomrelAI", RW]
    setup = setup2(91020, e, n, cls, clear="none", dist=3, text="Setup: one server scene at Doom'rel (a new instance; the seven stay in the tomb), the world proof (W2) and the level read")
    i0, c0 = idat(3, 0, "t0", "TS3 premise: the Tomb is not started: `.debug instancedata 3` = 0", premise=True)
    d1, k1 = door(15551, 0, "td0", "TS3 premise: the tomb's enter door 15551 rests open", premise=True)
    d2, k2 = door(15334, 1, "td1", "TS11 premise: the tomb's exit door 15334 rests shut", premise=True)
    ch0 = door_read(CHEST, "tc0")
    steps = [setup, Step("Rest", "The Tomb at rest: data 3 = 0, the enter door open, the exit shut, no chest (premise)", i0 + d1 + d2 + ch0,
                         [c0, k1, k2, E("Not spawned", "chat", after="tc0", within=3, mn=1, premise=True, quote="TS11 premise: the Seven's chest %d is not spawned before the Tomb is done" % CHEST)])]
    # the challenge and the seven calls (TS3, TS4), the spells of the seven (TS9, TS10)
    acts = GM_OFF + [lua(GOSSIP_LUA, "the gossip helpers"), mark("ch"), click(91020, "a player's click on Doom'rel"), until("return GossipFrame:IsVisible()", every=1, mx=8),
                     lua("return trtpick('I challenge you')"), w(2), stamp("trtT")]
    i1, c1 = idat(3, 1, "t1", "TS3: the Tomb is IN_PROGRESS: `.debug instancedata 3` = 1 (`t7:315-341`, `inst:792-809`)")
    dd, dk = door(15551, 1, "td2", "TS3: the challenge shuts the enter door 15551 (`inst:792-809`, `rows:902-929`)")
    acts += i1 + dd
    chk = [E("I challenge you", "lua", after="ch", within=12, mn=1, premise=True, quote="TS3 premise: Doom'rel offers the challenge (`t7:315-341`)"),
           E(TXT[-1230003], "chat", after="ch", within=15, mn=1, quote="TS3: Doom'rel's yell \"%s\" (-1230003, `t7:315-341`)" % TXT[-1230003]), c1, dk]
    for i, (nm, de) in enumerate(DWARVES):
        mk = "c%d" % i
        acts += [hold_until("trtT", 30 * i + 10), pick_alive(nm, every=0.5, mx=16), w(0.5), mark(mk), say(".npc info", "FALLBACK, a GM read: the dwarf's faction"), w(2)]
        chk.append(E("Faction Template: 54.", "chat", after=mk, within=3, mn=1,
                     quote="TS4: %s is hostile (faction 54) %d s after the first call (every 30 s: Anger, Seeth, Dope, Gloom, Vile, Hate, Doom; %s)" % (nm, 30 * i + 10, T7)))
        if i == 0:
            acts += [hold_until("trtT", 14), pick_alive("Seeth'rel", every=0.5, mx=16), w(0.5), mark("cs0"), say(".npc info", "FALLBACK, a GM read: Seeth'rel's faction before his call"), w(2)]
            chk.append(E("Faction Template: 35.", "chat", after="cs0", within=3, mn=1,
                         quote="TS4: Seeth'rel is still friendly-neutral (faction 35, r325 w1 05:31:37.9 and i2: the dwarves wait at 35 until called) 14 s after the challenge: his call comes at 30 s, not with Anger'rel's (`t7:215-228` 30 000 ms, script 2300002 call 2 at 30 s `rows:906`; a12)"))
        if de in DW_SPELL:
            chk.append(E("spell %d by %d" % (DW_SPELL[de], de), after="ch", before="che", mn=1,
                         quote="TS10: %s casts his list spell %d during the fight (base EventAI, one cast read; `rows:459-467` is Doom'rel's)" % (nm, DW_SPELL[de])))
    acts += [hold_until("trtT", 215), mark("che")]
    chk += [sp("TS9", e, 15245, 9.5, 14.5, "Shadow Bolt Volley 15245 at 10 s then 12 s (`t7:116-313`, `rows:459-467`)", since="ch"),
            sp("TS9", e, 12493, 4.5, 8.5, "Curse of Weakness 12493 at 5 s (`t7:116-313`)", since="ch"),
            sp("TS9", e, 12742, 17.5, 26.5, "Immolate 12742 at 18 s then 25 s (`t7:116-313`)", since="ch"),
            sp("TS9", e, 13787, 15.5, 20.5, "Demon Armor 13787 at 16 s (`t7:116-313`)", since="ch")]
    steps.append(Step("Challenge and calls", "The player challenges Doom'rel: the yell, IN_PROGRESS, the door shut, the seven hostile in turn, their spells (TS3, TS4, TS9, TS10)", acts, chk))
    steps.append(push_step(n, e, 48, 1, [E("spell 15092 by 9039", after="h1", before="h1x", mn=1, quote="TS9: under 51 % Doom'rel summons the voidwalkers 15092 (`t7:116-313`, `rows:459-467`)")],
                           "Doom'rel falls under 51 %: the voidwalkers (TS9)", "Health push to 48 %"))
    i3, c3 = idat(3, 3, "t3", "TS11: Doom'rel's death: the Tomb is DONE: `.debug instancedata 3` = 3 (`inst:792-809`)")
    e1, ke1 = door(15334, 0, "te0", "TS11: DONE opens the exit door 15334 (`inst:792-809`)")
    e2, ke2 = door(15551, 0, "te1", "TS11: ... and the enter door 15551")
    ce = door_read(CHEST, "tc1")
    kill = out_at("t", n, e, "Doom'rel dies to a gated GM kill: DONE, the doors open, the chest (TS11)",
                  checks=[c3, ke1, ke2, E("Object is spawned.", "chat", after="tc1", within=3, mn=1, quote="TS11: the Seven's chest %d appears (for an hour, `rows:825`, Q2)" % CHEST)])
    kill.actions += i3 + e1 + e2 + ce
    steps.append(kill)
    # the second run: a dwarf's evade fails the Tomb (TS6, TS8)
    steps.append(scene_step("b", 91020, e, n, cls, clear="none", dist=3, text="a new server scene at Doom'rel (a new instance): the fail run"))
    acts = GM_OFF + [lua(GOSSIP_LUA, "the gossip helpers"), mark("chb"), click(91020, "a player's click on Doom'rel"), until("return GossipFrame:IsVisible()", every=1, mx=8),
                     lua("return trtpick('I challenge you')"), w(2), stamp("trtT")]
    f1, fc1 = idat(3, 1, "fb1", "TS8 premise: the second Tomb is IN_PROGRESS: `.debug instancedata 3` = 1", premise=True)
    acts += f1 + [hold_until("trtT", 40)] + gm_on() + [w(5), mark("fev")]
    acts += [hold_until("trtT", 110)]
    f2, fc2 = idat(3, 0, "fb2", "TS6/TS8: a dwarf's evade fails the Tomb (slot 3: 1, FAIL 2, then 0 after the call-off): `.debug instancedata 3` = 0 (`t7:198-204`, `inst:792-809`, REVIEW BRD2 item 4)")
    f3, fc3 = idat(4, 0, "fb3", "TS8: the dwarf's reached-home script no longer sets the Lyceum: `.debug instancedata 4` stays 0 (core note 1, `rows:2332`)")
    fd, fk = door(15551, 0, "fd0", "TS6: after the fail the enter door 15551 is open (`inst:792-809`)")
    ra, rc = _faction_reads("fn", 734, "is neutral again (faction 734) after the fail: all seven, also the one still alive", DWARVES, ("TS6", "`t7:198-204`"))
    # review 2026-11-09 (REVIEW-brd2 item 4, TS6): the call-off sets IMMUNE_TO_PLAYER (0x100) back with the neutral faction on both modes (C++ `t7:198-205`,
    # rows 2300003 `rows:930-950`); the same `.npc info` reply prints `Unit Flags: %u.` (mangos_string 542), and the seven's template flags are 33088 (0x8140).
    rc += [E("Unit Flags: 33088.", "chat", after="fn%d" % i, within=3, mn=1,
             quote="TS6: %s is IMMUNE_TO_PLAYER again after the fail: `Unit Flags: 33088.` (the template's 0x8140, 0x100 set by the call-off; `t7:198-205`, `rows:930-950`)" % nm)
           for i, (nm, _e) in enumerate(DWARVES)]
    acts += f2 + f3 + fd + ra
    steps.append(Step("Fail run", "A dwarf evades (GM on): the Tomb fails and is NOT_STARTED, the Lyceum is untouched, the seven are neutral again (TS6, TS8)", acts,
                      [fc1, E("I challenge you", "lua", after="chb", within=12, mn=1, premise=True, quote="TS3 premise: Doom'rel offers the challenge"), fc2, fc3, fk] + rc))
    hd = ("Measures W2, X1, TS3, TS4, TS6, TS8-TS11, BA12 (the other six dwarves' own spells, one cast each). First run: the challenge (the gossip pick), the seven calls read as "
          "each dwarf's faction 54 at 30*i+10 s, the spells, the 50 % voidwalkers, the gated kill and the DONE state. Second run (a new scene): the GM-on evade makes the dwarves go home: "
          "the Tomb fails, then NOT_STARTED, `.debug instancedata 4` is unchanged (TS8, REVIEW: a dwarf's home sets slot 3, not the Lyceum) and all seven are neutral (TS6). "
          "TS6's IMMUNE_TO_PLAYER half is read from the same `.npc info` reply (`Unit Flags: 33088.`, the template value with 0x100). The FAIL (2) between 1 and 0 is not asserted: "
          "Doom'rel turns it to NOT_STARTED on his next update (C++ `t7:248-257`, one map tick) or his 1 s poll (rows `rows:459-460`), so no `.debug instancedata` read can see it. "
          "TS5 and TS7 are not playable (a wipe after the last call; a restart within 30 s).")
    add(Card("brd-tomb", "Tomb-of-Seven", "Blackrock Depths: the Tomb of Seven -- the challenge, the calls, Doom'rel, DONE, the fail (TS3, TS4, TS6, TS8-TS11, BA12)",
             finish(steps[0], steps[1:]), 640, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash="keep",
             trash_why="the seven are the tomb's own fight and stay; no other unit is near them"))


card_tomb()


# ---------------------------------------------------------------- brd-tomb-gloomrel, brd-tomb-teach
def _skill_up():
    # `.learn` and `.setskill` act on the selected player, or on One with no selection (GetSelectedPlayer, Chat.cpp:2363); `.setskill` refuses a skill
    # the player lacks (Commands.cpp:498-545, LANG_SET_SKILL_ERROR): Mining 2575 is learnt first (review 2026-11-09)
    return [lua("ClearTarget() return 'self'"), w(0.5), say(".learn 2575", "FALLBACK, setup: One knows Mining (2575, skill 186)"), w(1),
            say(".setskill 186 230 300", "FALLBACK, setup: Gloom'rel's lines need Mining 230 (`t7:46-99`, SKILLPOINT_MIN)"), w(1)]


def card_gloomrel():
    n, e = "Gloom'rel", 9037
    setup = setup2(91022, e, n, ["boss_gloomrel", RW, "boss_gloomrelAI"], clear="none", dist=3, text="Setup: one server scene at Gloom'rel (a new instance), the world proof (W2) and the level read")
    # review r324: the chalice is not read. The base spawn 252540 (`sql/base` gameobject, spawntimesecs 25) stands before the tribute, and both
    # worlds respawn it only if it is not spawned (C++ DoRespawnGameObject returns on isSpawned, ScriptedInstance.cpp:44-45; rows 903704
    # command 9 the same), so the tribute changes nothing a read can see, and a spawned-by-default GO is not removed after 300 s. TS2's
    # chalice is partly E in the SHEET (a base-data question for the owner, the same on both worlds); the card reads the menu.
    acts = _skill_up() + GM_OFF + [lua(GOSSIP_LUA, "the gossip helpers"), mark("g0"), click(91022, "a player's click on Gloom'rel"), until("return GossipFrame:IsVisible()", every=1, mx=8),
                                          lua("return 'teach=' .. trthas('Teach me the art of smelting dark iron') .. ' tribute=' .. trthas('I want to pay tribute')"), w(1),
                                          lua("return trtpick('I want to pay tribute')"), w(2), mark("gp"), lua("return 'ph=' .. trthas('[PH] Continue...')"), w(1),
                                          lua("return trtpick('Continue...')"), w(3), mark("g1")]
    acts += [say(".gm on"), w(1)]
    chk = [E("tribute=1", "lua", after="g0", within=15, mn=1, quote="TS2: with 4083 not rewarded and Mining 230 Gloom'rel offers \"I want to pay tribute\" (`t7:46-99`, `rows:1373-1392`)"),
           E("teach=0", "lua", after="g0", within=15, mn=1, quote="TS1: with 4083 not rewarded the teaching line is not offered (`t7:46-99`)"),
           E("ph=1", "lua", after="gp", within=5, mn=1, quote="TS2: the tribute's second page offers \"[PH] Continue...\" (`t7:82-84`, gossip 903703 `rows:1471`; a12)")]
    steps = [setup, Step("Tribute", "The player pays tribute: the tribute line and its second page (TS2; the chalice is not read, see the header)", acts, chk)]
    hd = ("Measures W2, X1, TS2's menu and the absence of TS1's line. TS2's chalice is not read: the base spawn 252540 stands (spawntimesecs 25), so the "
          "tribute's respawn of it is a no-op on both worlds (review r324). Mining 230 is a GM setup (`.learn 2575`, then `.setskill 186 230 300` with no selection: Commands.cpp:498-545); [setup] writes 4083 absent. TS1 itself (the "
          "teaching) is read by brd-tomb-teach, whose One has 4083 rewarded.")
    add(Card("brd-tomb-gloomrel", "Tomb-of-Seven", "Blackrock Depths: Gloom'rel -- the tribute (TS2's menu)", finish(steps[0], steps[1:]), 100, SP_COVERS, [hd],
             setup_reason=SETUP_WHY, setup={"quests_absent": [4083]}, trash="keep", trash_why="no unit fights One: the card only talks to Gloom'rel"))


def card_teach():
    n, e = "Gloom'rel", 9037
    setup = setup2(91022, e, n, ["boss_gloomrel", RW, "boss_gloomrelAI"], clear="none", dist=3, text="Setup: one server scene at Gloom'rel (a new instance), the world proof (W2) and the level read")
    acts = [lua("local f = 0 for i = 1, 500 do local s = GetSpellName(i, 'spell') if not s then break end if s == 'Smelt Dark Iron' then f = 1 end end return 'smelt=' .. f", "recorded: the spell before"), w(1)]
    # r345 (brd-tomb-teach w1-20261109-063037/..-063824 TS1 teach=0, i2 ..-072115 teach=1 0x): quest 4083's RewSpellCast 14894 teaches 14891 at login (wire
    # `spell 14894 by player hit on player` 06:38:28.668 / 07:21:49.315), and the line needs `!HasSpell(14891)` (`boss_tomb_of_seven.cpp:52`): One already
    # knew Smelt Dark Iron and the line was hidden. Both spells are unlearnt (GM, no selection = One) before the click.
    acts += _skill_up() + [say(".unlearn 14891", "FALLBACK, setup: One knows Smelt Dark Iron from 4083's reward; the line needs !HasSpell(14891)"), w(1),
                           say(".unlearn 14894", "FALLBACK, setup: the teaching spell 14894 of the same reward"), w(1)] + GM_OFF + [lua(GOSSIP_LUA, "the gossip helpers"), mark("g0"), click(91022, "a player's click on Gloom'rel"), until("return GossipFrame:IsVisible()", every=1, mx=8),
                                     lua("return 'teach=' .. trthas('Teach me the art of smelting dark iron')"), w(1), lua("return trtpick('Teach me the art of smelting dark iron')"), w(2),
                                     lua("return trtpick('Continue...')"), w(4), mark("g1"),
                                     lua("local f = 0 for i = 1, 500 do local s = GetSpellName(i, 'spell') if not s then break end if s == 'Smelt Dark Iron' then f = 1 end end return 'smelted=' .. f", "the spellbook after the lesson")]
    chk = [E("teach=1", "lua", after="g0", within=15, mn=1, quote="TS1: with 4083 rewarded and Mining 230 the teaching line is offered (`t7:46-99`, `rows:1373-1392`, menus `rows:1419-1592`)"),
           # r345 (..-063824): the spellbook read `smelted` is blind (GetSpellName walks the spellbook, which holds no tradeskill recipes), so the lesson is read on
           # the wire: the server's cast of 14894 on One between the click and the mark g1 (the login cast sits outside the window)
           # r345 review: Gloom'rel casts the lesson (`t7:74-78`, `rows:1423`); the only `by player` 14894 is the login self-cast (Player.cpp:21459), outside the window
           E("spell 14894 by 9037 hit on player", "wire", after="g0", before="g1", mn=1, quote="TS1: the lesson teaches Smelt Dark Iron (Gloom'rel 9037 casts 14894 on One, 14891 learnt; `t7:74-78`, `rows:1423`)")]
    steps = [setup, Step("Teach", "The player takes the lesson: Smelt Dark Iron is learnt (TS1)", acts, chk)]
    hd = ("Measures W2, X1, TS1. [setup] writes 4083 rewarded for One; Mining 230 is a GM setup (`.learn 2575`, then `.setskill 186 230 300` with no selection: Commands.cpp:498-545). The spell is read by its name "
          "\"Smelt Dark Iron\" in the spellbook (14891 and 14894 both carry it, `sql/base` locales_spell).")
    add(Card("brd-tomb-teach", "Tomb-of-Seven", "Blackrock Depths: Gloom'rel -- the lesson that teaches Smelt Dark Iron (TS1)", finish(steps[0], steps[1:]), 130, SP_COVERS, [hd],
             setup_reason=SETUP_WHY, setup={"quests_rewarded": [4083]}, trash="keep", trash_why="no unit fights One: the card only talks to Gloom'rel"))


card_gloomrel()
card_teach()


# ---------------------------------------------------------------- legacy import (a12g's Krok 1-4: the bar's flows)
OLD_BAR = "a12g"


def _legacy_card(path, idx, rid, names, rename=None):
    """Steps of an old card, whole, with each check's row id prefixed (`rid[(step, check)]`) and premise flags set from the Czech premise wording."""
    rename = rename or {}
    d = LEGACY[path]
    out = []
    for i in idx:
        s = d["step"][i]
        chk = []
        need_end = False
        for j, c in enumerate(s.get("checks", [])):
            c = dict(c)
            if c.get("after") in rename:
                c["after"] = rename[c["after"]]
            q = c.get("quote", "")
            low = q.lower()
            if "premise" not in c and ("expect" in c or "forbid" in c) and (low.startswith("precondition") or low.startswith("reading")):
                c["premise"] = True
            if "forbid" in c and "within" not in c and "before" not in c and c.get("log") != "console":
                c["before"] = "ze%d" % i
                need_end = True
            r = rid.get((i, j))
            if r:
                c["quote"] = "%s -- %s" % (r, q)
            chk.append(c)
        acts = [({k: (rename.get(v, v) if k == "mark" else v) for k, v in a.items()}, None) for a in s["actions"]]
        shots = set(a_.get("shot") for a_, _c in acts if "shot" in a_)
        acts = [(a_, c_) for a_, c_ in acts if not (a_.get("mark") in shots and a_.get("mark") is not None)]
        if need_end:
            acts.append(mark("ze%d" % i))
        out.append(Step(names[i], "%s. Original text of the step (a12g, in Czech): %s" % (names[i], s.get("card_text", "")), acts, chk))
    return out, d


# ---------------------------------------------------------------- brd-guzzler
GZ_RID = {}
for _j, _r in ((0, "RK5 premise: the keg 39925"), (1, "RK5 premise: the bar door 15298"), (2, "RK5 premise: the trap 43116"), (3, "RK6 premise: Rocknot has not started"),
               (4, "RK6 premise: the patrol is not called"), (5, "RK1"), (6, "RK2"), (7, "RK2"), (8, "RK3"), (9, "RK3"), (10, "RK4"), (11, "RK5"), (12, "RK6/PX1"),
               (13, "RK6"), (14, "PX1"), (15, "PX1"), (16, "PX1"), (17, "RK5"), (18, "RK5"), (19, "RK5"), (20, "RK6"), (21, "RK6"), (22, "RK6")):
    GZ_RID[(0, _j)] = _r
for _j, _r in enumerate(["NG1", "NG2 premise", "NG2", "NG2", "NG2", "NG3", "NG3", "NG3", "NG3", "NG3", "NG3", "NG3", "NG3", "NG3", "RK7 (the bar door half: WP16)", "NG3"]):
    GZ_RID[(1, _j)] = _r
for _j, _r in enumerate(["NG1", "NG2", "NG2", "NG2", "NG1"]):
    GZ_RID[(2, _j)] = _r
GZ_NAMES = {0: "Rocknot: the three ales, the keg, the bar door", 1: "Nagmara: after quest 4201, her walk, the kiss", 2: "Nagmara: the gossip option"}


def card_guzzler():
    n, e = "Private Rocknot", 9503
    setup = setup2(46614, e, n, ["npc_rocknotAI", RW], clear="none", text="Setup: one server scene at Private Rocknot (a new instance), the world proof (W2) and the level read")
    steps, d = _legacy_card(OLD_BAR, [0, 1, 2], GZ_RID, GZ_NAMES, {"s%d" % i: "gz%d" % i for i in range(1, 6)})
    hd = ("Measures W2, X1, RK1-RK6, NG1-NG3, PX1 (the yell). The three steps are the old card a12g's Krok 1-3 whole (Rocknot's three ales, the keg, the bar door, Nagmara's "
          "quest, walk and kiss); each clause carries its row id. Not asserted: RK1's emote (no emote line in chat or wire.log); the ale count (C++ keeps it in m_uiBarAleCount `inst:750-752`, no "
          "`.debug instancedata` slot; only rows has slot 44); RK2's walk and RK3's WP0 jump (a path, no line; the says on it are read); RK7 (WP16, WP33) stays an eyes item; its door half is read in step 2. The patrol after Plugger is read by brd-phalanx (PA1).")
    add(Card("brd-guzzler", "Rocknot", "Blackrock Depths: the Grim Guzzler -- Rocknot's ales, the keg and bar door, Nagmara's walk and kiss (RK1-RK6, NG1-NG3, PX1)",
             finish(setup, steps), 700, SP_COVERS, [hd], setup_reason=SETUP_WHY, trash="keep",
             trash_why="the bar's patrons and Rocknot's path stay by design (the events are the subject); the card kills no one"))


card_guzzler()


# ---------------------------------------------------------------- brd-plugger
OOC = [TXT[k] for k in (-1230065, -1230066, -1230067, -1230068)]
PG_RID = {(3, 0): "PT3 premise (Plugger faction 674, `rows:496-503`)", (3, 1): "PT3 premise: a patron", (3, 2): "MU1", (3, 3): "MU1", (3, 4): "MU1", (3, 5): "MU1",
          (3, 6): "MU2", (3, 7): "MU2", (3, 8): "MU2", (3, 9): "MU2", (3, 10): "PL7/PX1", (3, 11): "PL7", (3, 12): "PL7", (3, 13): "PL7", (3, 14): "PL7/PX1",
          (3, 15): "PX1/PA1", (3, 16): "PA1", (3, 17): "PA1", (3, 18): "PA1"}


def card_plugger():
    n, e = "Plugger Spazzring", 9499
    cls = ["boss_plugger_spazzringAI", RW]
    setup = two_off(setup2(47703, e, n, cls, clear="none", text="Setup: Two is paused, one server scene at Plugger Spazzring (a new instance; Two comes after the pull), the world proof (W2) and the level read"))
    src = "`bd:1083-1279`, `rows:496-503`"
    # 1. at rest: the says, Demon Armor
    rest = Step("Rest", "Plugger at rest, 310 s: an out-of-combat say twice in 70 s, Demon Armor every 5 minutes (PL1)",
                [lua("return 'party=' .. GetNumPartyMembers()", "the group, recorded: Two comes after the pull (two_join), not here"), mark("o0"), w(70), mark("o1"), w(240)],
                [E(OOC[0], "chat", after="o0", before="o1", mn=2, any_=OOC[1:], quote="PL1: Plugger says one of the four out-of-combat lines (-1230065..68) twice in 70 s, the first after 10 s, then every 30-35 s (%s)" % src),
                 # r324 (w1-20261109-025840): the first Demon Armor is cast at his spawn (03:18:02.023, the scene), before o0: read in the Setup, the 5-minute one in o0..+310
                 # G16: if the client comes into range after the spawn cast, the first look's `seen` line carries the aura and no spell packet is sent; accept either.
                 E("spell 13787 by 9499", "wire", after="s0", before="su", mn=1, any_=["auras: 13787 [0xf13000251b00ba57]"],
                   quote="PL1: Demon Armor 13787 on himself, first at 1 s after his reset, at his spawn in the scene; the spawn cast may precede the client's first look, so the aura on his seen line (guid 0xf13000251b00ba57, entry 0x251b = 9499) proves it without a spell packet (%s)" % src),
                 E("spell 13787 by 9499", "wire", after="o0", within=310, mn=1, quote="PL1: ... then every 5 minutes (%s)" % src)])
    # 2. the fight, with Two on his threat
    # r327/r328 (w1 09:42:46.558 `target 9499 -> player-54`: Two the warrior takes the top; Banish 09:42:47.4 on One, r327 08:57:43.794 / 08:57:51.6
    # the same): Two holds the boss (the sturdy join's premise), so One is the non-top player: Banish lands on One. Two is a warrior too, so no
    # mana user stands in the fight and Curse of Tongues (SELECT_FLAG_POWER_MANA) has no target: a forbid. The cast-time spells read their start
    # (Shadow Bolt and Immolate land after their cast; r328 had the second casts beyond the old windows); the hold is 55 s for the second Banish.
    wins = [st("PL4", e, 12739, 0, 1.5, "Shadow Bolt 12739 starts at 1 s (%s)" % src), st("PL4", e, 12739, 0, 12, "a second Shadow Bolt 3.6-6.3 s later (the start; a cast in flight delays it, %s)" % src, mn=2),
            st("PL3", e, 12742, 4.5, 11.5, "Immolate 12742 starts first at 5-8 s (a cast in flight delays it, %s)" % src), st("PL3", e, 12742, 0, 40, "a second Immolate 25 s later (%s)" % src, mn=2),
            sp("PL2", e, 8994, 8.5, 30, "Banish 8994 first at 9-15 s on a random non-top target: One, once Two holds the boss (the timer is reset only on CAST_OK, `bd:1199-1208`; %s)" % src),
            sp("PL2", e, 8994, 0, 54, "a second Banish 26-28 s later (%s)" % src, mn=2)]
    wins += [E("spell 8994 by 9499 hit on player [", after="p", anchor=att(e), plus=0, within=54, mn=1,
               quote="PL2: a Banish lands on One, the non-top target while Two holds the boss (the wire's `player [`, trt wire.rs `who`; %s)" % src),
             F("spell 8994 by 9499 hit on player-", after="p", anchor=att(e), plus=0, within=54, quote="PL2: ... and never on Two, the top of the threat (%s)" % src),
             F("spell 13338 by 9499", after="p", anchor=att(e), plus=0, within=54,
               quote="PL5: no Curse of Tongues 13338: it picks a mana user (SELECT_FLAG_POWER_MANA, `bd:1226-1234`) and One and Two are warriors (%s)" % src)]
    tj_a, tj_c = two_join(boss=n)
    pull = pull_at("", n, e, 55, wins, "Plugger is pulled by One, Two joins after the pull and holds him: his spells, the second casts, Banish on One, no curse (PL2-PL5)",
                   heal_at=(30, 45), mids=[(0.5, tj_a), (25, heal_two() + refocus(n)), (40, heal_two() + refocus(n))])
    pull.checks = list(pull.checks) + tj_c
    kill = out_at("", n, e, "Plugger dies to a gated GM kill: IN_PROGRESS then DONE, the patrons hostile, Phalanx woken (PL7)",
                  checks=[E("Violence! Property damage! None shall pass!!", "chat", after="d", within=8, mn=1, quote="PL7/PX1: Phalanx yells -1230041 (woken by Plugger's death; `bd:570-585`)")])
    ia, ic = idat(34, 3, "pk3", "PL7: Plugger's death leaves the bar event DONE: `.debug instancedata 34` = 3 (`bd:1149-1163`, `inst:567-598`)")
    pa, pc = [pick("Grim Patron", every=0.5, mx=16), w(0.5), mark("pk4"), say(".npc info", "FALLBACK, a GM read: a patron's faction"), w(2)], \
        E("Faction Template: 54.", "chat", after="pk4", within=3, mn=1, quote="PL7: the patrons turn hostile, faction 54 (`bd:1149-1163`, `rows:572-574`; three patrons: one is read)")
    kill.actions += ia + pa
    kill.checks += [ic, pc]
    # 3. the pickpocket (PL6) is not played (review 2026-11-09): Pick Pocket 921 needs a rogue in Stealth (One is a warrior: `.cast 921` fails its
    # stance check) and `.cast 921 triggered` does not reach SpellHit (a12g's header, a17)
    # 4. the thefts: a12g's Krok 4 whole
    leg, d = _legacy_card(OLD_BAR, [3], PG_RID, {3: "Thefts: the ale mugs, the third makes Plugger attack"})
    # r327 (PT3 premise NELZE: `.instance unbind 230` answered "instances unbound: 0", the same instance, the patrons already faction 54 after the
    # kill): a new server scene at Plugger first (One leaves the kill's fight), and the old step's own hop and unbind (its first ten actions) go
    assert leg[0].actions[8][0] == {"say": ".go creature 47703"}, leg[0].actions[:10]
    leg[0].actions = leg[0].actions[10:]
    # r334 design change (Thefts red on C++ w2, Patron killed NELZE on both): Two stayed online after the fight and followed One into the new
    # instances; the bot opens the bar's ale mugs 165738 itself (Opening 6477: w2 12:06:15.730, so "That's it!" came after One's second use;
    # w2 12:07:25.926 and w1 12:07:24.923 in the patron scene, so `.debug instancedata 34` read 4, SPECIAL, `bd:1285-1307`, `inst:920-930`).
    # Two leaves and logs out before the thefts: the last two scenes are One's alone
    th = scene_step("th", 47703, e, n, cls, clear="none", leave_fight=True,
                    text="Two logs out, a new server scene at Plugger (a new instance: the thefts need the bar untouched; One leaves the kill's fight first)")
    th.actions = [two_select("FALLBACK, setup: Two selected (the core's `.partybot remove` acts on the selected player)"), w(0.5),
                  say(".partybot remove", "FALLBACK, setup: the bot leaves the group and logs out: the thefts and the patrons are One's alone"), w(6), mark("twoff2"),
                  lua("return 'two off party=' .. GetNumPartyMembers()", "Two is out of the group"), w(0.5), mark("twoff2e")] + list(th.actions)
    th.checks = [E("two off party=0", "lua", after="twoff2", before="twoff2e", mn=1, premise=True,
                   quote="Two is out of One's group and offline before the thefts (r334: the bot opened a mug 165738 itself, w2 12:06:15.730)")] + list(th.checks)
    leg = [th] + leg
    # 5. a patron killed (b289p Krok 1-2): the bar turns hostile without Plugger
    scn2 = scene_step("pk", 47703, e, n, cls, clear="none", leave_fight=True, text="a new server scene at Plugger (a new instance): a patron killed")
    def _pf(nm, mk):
        return [pick(nm, every=0.5, mx=16), w(0.5), mark(mk), say(".npc info", "FALLBACK, a GM read: %s's faction" % nm), w(2)]
    z34, zc34 = idat(34, 0, "pz34", "premise: Plugger has not started: `.debug instancedata 34` = 0", premise=True)
    pacts = [say(".go creature 46621", "FALLBACK, setup: the shortest legal way to the bar's Grim Patron"), w(8)] + _pf("Grim Patron", "pz0") + z34
    pacts += kills([("Grim Patron", 9545)], "gp", 3) + _pf("Guzzling Patron", "pz1") + _pf("Hammered Patron", "pz2")
    pchk = [E("Faction Template: 674.", "chat", after="pz0", within=3, mn=1, premise=True, quote="premise: a Grim Patron rests at faction 674 (b289p)"), zc34,
            E("hp- 9545 0/", after="dgp", before="degp", mn=1, premise=True, quote="the gated kill of a Grim Patron landed (premise)"),
            E("Faction Template: 54.", "chat", after="pz1", within=3, mn=1, quote="PT3: a Grim Patron's death turns a Guzzling Patron hostile, faction 54 (base EventAI 954501 `37,100,2` -> `inst:567-582`; rows 2300058 `rows:2176-2186`; b289p)"),
            E("Faction Template: 54.", "chat", after="pz2", within=3, mn=1, quote="PT3: ... and a Hammered Patron, faction 54")]
    pk = Step("Patron killed", "A Grim Patron dies to a gated GM kill: the other patrons turn hostile, Plugger untouched (PT3)", pacts, pchk)
    hd = ("Measures W2, X1, PL1-PL5, PL7, MU1, MU2, PT3, PX1. Two (a bot, a warrior) joins after the pull and holds Plugger, so One is the non-top player for PL2; no mana user stands in the fight, so PL5 reads no Curse of Tongues. The last scene kills a Grim Patron with Plugger alive: the "
          "patrons turn hostile (PT3; the rows' slot 47 that b289p read is rows-only and not asserted). The last step is the old card a12g's Krok 4 whole (two warnings, the third theft, "
          "Plugger's aggro and death, the patrons, Phalanx and the patrol); its clauses carry their row ids. PL1's Demon Armor is read over 310 s. "
          "On the wire One is `hit on player [` and Two `hit on player-<guid> [` (trt wire.rs `who`): PL2 reads the Banish on One and none on Two. PL6 is not asserted: Pick Pocket 921 needs a rogue in Stealth and One is a warrior; `.cast 921 triggered` does not reach SpellHit (a12g, a17).")
    add(Card("brd-plugger", "Rocknot", "Blackrock Depths: Plugger Spazzring -- the says, his spells, the thefts, his death, a patron killed (PL1-PL5, PL7, MU1, MU2, PT3, PX1)",
             finish(setup, [rest, pull, kill] + leg + [scn2, pk]), 1130, SP_COVERS, [hd], party=("One", "Two"), setup_reason=SETUP_WHY, trash="keep",
             trash_why="the bar's patrons stay by design (PL7 and PT3 read them); nothing else is near Plugger"))


card_plugger()


# ---------------------------------------------------------------- brd-phalanx
def card_phalanx():
    n, e = "Phalanx", 9502
    cls = ["mob_phalanxAI", RW]
    setup = setup2(46615, e, n, cls, clear="none", text="Setup: one server scene at Phalanx (a new instance), the world proof (W2) and the level read")
    r0 = [pick(n, every=0.5, mx=16), w(0.5), mark("fx0"), say(".npc info", "FALLBACK, a GM read: Phalanx's faction"), w(2)]
    a0, c0 = idat(31, 0, "pt0", "PA1 premise: the bar patrol is not called: `.debug instancedata 31` = 0", premise=True)
    steps = [setup, Step("Rest", "Phalanx asleep: faction 35, the patrol not called (premise)", r0 + a0,
                         [E("Faction Template: 35.", "chat", after="fx0", within=3, mn=1, premise=True, quote="PX1 premise: Phalanx is faction 35 before Plugger dies (a12g)"), c0])]
    # Plugger dies: Phalanx wakes, the patrol comes
    # review r324 (i3-20261109-025904: `.go creature 47703` snapped One to z -43.06 under the floor -42.96, and he fell 470 yd out of the
    # yells' and Phalanx's reach): a hop onto Plugger's spawn 0.5 yd above its floor instead; One drops onto the floor, never through it
    acts = [say(".go xyz 888.47 -177.93 -42.46 230", "FALLBACK, setup: onto Plugger Spazzring's spawn 47703, 0.5 yd above the floor -42.96 (no shut door on the route; the kill is the subject's cause, not the walk)"), mark("pg0"), w(5)] +         kills([("Plugger Spazzring", 9499)], "lp", 3)
    acts += [w(14)]
    acts += [mark("pat"), lua("TargetByName('Anvilrage Officer', true) return 'officer=' .. tostring(UnitName('target'))", "the patrol's officers are in the bar"), w(20)]
    a31, c31 = idat(31, 3, "pt3", "PA1: the patrol is DONE after its two yells: `.debug instancedata 31` = 3 (`inst:602-669`, `inst:901-905`)")
    acts += a31 + hop(46615, "Phalanx", "ph0") + [pick(n, every=0.5, mx=16), w(0.5), mark("fx1"), say(".npc info", "FALLBACK, a GM read: Phalanx's faction"), w(2)]
    chk = [E("hp- 9499 0/", after="dlp", before="delp", mn=1, premise=True, quote="Plugger's gated kill landed (premise)"),
           E(TXT[-1230041], "chat", after="dlp", within=10, mn=1, quote="PX1: Phalanx yells \"%s\" (-1230041) on Plugger's death (`bd:570-585`, `rows:492-495`)" % TXT[-1230041]),
           E(TXT[-1230046], "chat", after="dlp", within=30, mn=1, quote="PA1: the patrol's first yell -1230046, 5 s after the patrol comes 10 s after Plugger's death (`inst:602-669`, `rows:1108-1116`)"),
           # r325 (PA1 forbid red on w1: the yell came 14.7 s after the death 06:31:24.296, inside dlp..pat because the kill and its barrier
           # take ~3 s before the w(14)): the window is the 10 s from dlp, which opens before the death, so a legal yell can never fall in it;
           # the kill's barrier `.gps` (dlp + ~6 s) is its chat line
           F(TXT[-1230046], "chat", after="dlp", within=10, quote="PA1: not before 10 s after Plugger's death (`inst:602-669`); the 10 s from the kill's start, which precede the death"),
           E(TXT[-1230047], "chat", after="dlp", within=34, mn=1, quote="PA1: the second yell -1230047, 3 s after the first (`inst:602-669`)"),
           E("officer=Anvilrage Officer", "lua", after="pat", within=5, mn=1, quote="PA1: an Anvilrage Officer stands in the bar (the patrol's 3 spawns: one read, `inst:602-669`)"),
           c31, E("Faction Template: 14.", "chat", after="fx1", within=3, mn=1, quote="PX1: Phalanx is hostile, faction 14 (`bd:570-585`)")]
    steps.append(Step("Plugger dies", "Plugger is killed: Phalanx yells and wakes, the patrol comes, its two yells, DONE (PX1, PA1)", acts, chk))
    # the fight
    wins = [sp("PX2", e, 15588, 11.5, 12.5, "Thunderclap 15588 at 12 s (`bd:532-649`, `rows:492-495`)"), sp("PX2", e, 15588, 0, 23, "a second Thunderclap 10 s later", mn=2),
            sp("PX4", e, 14099, 14.5, 16.5, "Mighty Blow 14099 at 15 s (`bd:532-649`); to 16.5: r325 hit at a+15.55, a cast due on a swing waits for it"), sp("PX4", e, 14099, 0, 26, "a second Mighty Blow 10 s later", mn=2)]
    pushes = [(1, 48, [E("start 15285 by 9502", after="h1", before="h1x", mn=1, quote="PX3: under 51 % Phalanx casts Fireball Volley 15285 (`bd:532-649`, `rows:492-495`)")],
               "Phalanx falls under 51 %: Fireball Volley (PX3)", "Health push to 48 %")]
    steps += boss_steps("", n, e, 28, wins, pushes=pushes, heal_at=(12, 24))
    hd = ("Measures W2, X1, PX1-PX4, PA1. Phalanx wakes only when Plugger dies, so the card kills Plugger by a gated GM kill first (the old a12g Krok 4 does the same by `.damage`); the patrol "
          "(Fireguard Destroyer and two Anvilrage Officers) comes 10 s later: one officer is read in the bar, the other two spawns are not counted (unverified). The Phalanx pull then "
          "reads his three spells.")
    add(Card("brd-phalanx", "Rocknot", "Blackrock Depths: Phalanx -- woken by Plugger's death, the patrol, his spells (PX1-PX4, PA1)", finish(steps[0], steps[1:]), 380, SP_COVERS, [hd],
             setup_reason=SETUP_WHY, trash="keep", trash_why="the patrol and the patrons stay by design (PA1 reads them); nothing else is near Phalanx"))


card_phalanx()


# ---------------------------------------------------------------- brd-ring, brd-ring-wipe (b289r / b289rw whole, row ids added)
OLD_R = "b289r"
OLD_RW = "b289rw"


def _legacy2(path, idx, rid, names, rename=None, ai_state=None, extra=None):
    steps, d = _legacy_card(path, idx, rid, names, rename)
    for k, st in zip(idx, steps):
        if extra and k in extra:
            st.checks += extra[k]
        if ai_state:
            for n_, (a_, _c) in enumerate(st.actions):
                if a_.get("mark") == "ai":
                    st.actions[n_:n_] = [state_read(ai_state), w(1)]
                    ai_state = None
                    break
    return steps, d


RR_RID = {(0, 0): "RL1 premise (Ring NOT_STARTED)", (0, 1): "RL3 premise (gate 18280 shut)", (0, 2): "RL6 premise (gate 15332 shut)", (0, 3): "RL2 premise (gate 15309 open)",
          (0, 4): "RL7 premise (gate 15295 shut)", (0, 5): "RL8 premise: the crowd is hostile before Ring DONE", (1, 0): "RL2: Grimstone's first line (-1000010)",
          (1, 1): "RL1: the arena trigger, data 0 = 1", (1, 2): "RL2: Grimstone's second line (-1000011)", (1, 3): "RL2: gate 15309 shuts",
          (2, 0): "RL3: -1000012 at phase 3", (2, 1): "RL3: gate 18280 opens",
          (2, 2): "RL5: -1000013", (2, 3): "RL5: -1000014", (2, 4): "RL3: gate 18280 shuts after the eight", (2, 5): "RL5: Grimstone's -1000015 after the eighth",
          (2, 6): "RL6: one boss of 9027-9032", (2, 7): "RL6: gate 15332 opens for the boss", (3, 0): "RL7: the boss dead, Ring DONE (data 0 = 3)", (3, 1): "RL7: gate 15332 shuts",
          (3, 2): "RL7: gate 15295 opens", (3, 3): "RL7: gate 15309 opens", (3, 4): "RL8: the crowd turns neutral, faction 15 (`inst:765-778`)"}
RR_NAMES = {0: "Ring at rest: the gates, the crowd (premises)", 1: "The trigger: IN_PROGRESS, Grimstone, gate 4", 2: "The eight waves, gate 1, the boss's gate",
            3: "The boss falls: DONE, the gates, the crowd"}


def card_ring():
    steps, d = _legacy2(OLD_R, [0, 1, 2, 3], RR_RID, RR_NAMES, ai_state=9938, extra={2: [
        E("seen 8925 hp", "wire", after="w0", before="g2", mn=8, per_unit=True, any_=["seen %d hp" % x for x in range(8926, 8934)],
          quote="RL3: eight monsters of the rolled kind 8925-8933 are seen in the waves (`bd:85`, `bd:141-159`, `rows:1269-1326`); the kind is not asserted (RL4 is chance)")]})
    # review 2026-11-09: b289r was a rows card; its W2 pair (`AIName: EventAI` expected, `npc_grimstoneAI` forbidden) is red on the C++ world, so the
    # both-mode W2 premise replaces it (the class names the world: npc_grimstoneAI `bd:80` on C++, CreatureEventAI on rows).
    g = steps[1]
    g.checks = [c for c in g.checks if c.get("expect") != "AIName: EventAI" and c.get("forbid") != "npc_grimstoneAI"]
    g.checks.insert(4, E("npc_grimstoneAI", "chat", any_=[RW], after="ag", within=3, mn=1, premise=True,
                         quote="W2: High Justice Grimstone answers `.npc aiinfo` with npc_grimstoneAI (C++, `bd:80`) or CreatureEventAI (rows); neither, and the world cannot be judged"))
    hd = ("Measures W2, X1, RL1-RL3, RL5-RL8. The four steps are the old card b289r's Krok 1-4 whole (the trigger, Grimstone, the eight waves by `.aoedamage`, the boss, "
          "the end), each clause with its row id; the old card's own Setup (Magmus `.npc aiinfo`) is the world proof. RL3's count (eight seen, any of the nine kinds) is added. RL7's "
          "yells -1000011/12/15 are Grimstone's WP0/1/4 says (`bd:247-270`), on the walk the old card reads them on (the RR_RID slots 1.2, 2.0, 2.5); RL7 here asserts the gates and Ring DONE. "
          "RL8's crowd half is read here after Ring DONE (the spectator faction 15); brd-load reads the patron half.")
    add(Card("brd-ring", "Ring-of-Law", "Blackrock Depths: the Ring of Law -- the trigger, Grimstone, the waves, the boss's gates, DONE, the crowd (RL1-RL3, RL5-RL8)", steps, 600,
             SP_COVERS, [hd], setup_reason=SETUP_WHY, trash="keep", trash_why="the crowd and the arena's own waves are the subject: the waves are killed by `.aoedamage` as the event asks"))


card_ring()

RW_RID = {(0, 0): "RL10 premise (Ring IN_PROGRESS)", (0, 1): "RL10 premise (gate 18280 open mid-wave)", (1, 0): "RL10: no boss yet, Ring NOT_STARTED", (1, 1): "RL10: gate 18280 shuts",
          (1, 2): "RL10: gate 15332 shut", (1, 3): "RL10: gate 15309 (gate 4) open", (1, 4): "RL10: Grimstone is gone", (2, 0): "RL11 premise (the boss is out, gate 15332 open)",
          (2, 1): "RL11: a wipe in the boss phase leaves Ring IN_PROGRESS", (2, 3): "RL11: the player's return shuts gate 15309",
          (2, 4): "RL11: the boss is set on the returning player (ATTACK_START, Q6)"}
RW_NAMES = {0: "The first wave (premise)", 1: "Wipe before the boss: Ring starts over", 2: "Wipe in the boss phase, the return"}


def card_ring_wipe():
    steps, d = _legacy2(OLD_RW, [0, 1, 2], RW_RID, RW_NAMES, ai_state=9938)
    # review 2026-11-09: slot 52 ("the ring: found wiped") is the rows' own (`rows:2397`, flags 4); the C++ has no slot 52 (`blackrock_depths.h` ends at 43)
    # and answers 0, so b289rw's `Instance data 52 = 1` is red on the C++ world and is not carried; the read stays as a record.
    steps[2].checks = [c for c in steps[2].checks if c.get("expect") != "Instance data 52 = 1"]
    hd = ("Measures W2, X1, RL10, RL11. The three steps are the old card b289rw's Krok 1-3 whole: a wipe before the boss (One leaves for Plugger 80 yd and more; gates 1 and 2 shut, "
          "gate 4 open, Grimstone gone, Ring NOT_STARTED), then a wipe in the boss phase (Ring stays IN_PROGRESS, slot 52 = 1) and the return, where the boss is set on One. "
          "D4 (RL11 on rows: ATTACK_START) is accepted, so no expect_fail is declared. The old card's `Instance data 52 = 1` is not carried: slot 52 is the rows' own (the C++ has no slot 52).")
    add(Card("brd-ring-wipe", "Ring-of-Law", "Blackrock Depths: the Ring wipes -- before the boss, in the boss phase, the return (RL10, RL11)", steps, 420, SP_COVERS, [hd],
             setup_reason=SETUP_WHY, trash="keep", trash_why="the arena's waves are the subject; the card only walks away from them"))


card_ring_wipe()


# ---------------------------------------------------------------- brd-theldren
def _old_act(path, si, ai):
    return LEGACY[path]["step"][si]["actions"][ai]


WAVE_PICK = _old_act(OLD_RW, 0, 46)
GRP = ("`ac:57-110`", "`rows:422-424`")
TH_CLS = {16059: "npc_theldrenAI", 16055: "npc_va_jashniAI", 16053: "npc_korvAI", 16049: "npc_leftyAI", 16051: "npc_snokh_blackspineAI", 16058: "npc_volidaAI", 16052: "npc_malgen_longspearAI"}


def _member(first, tag, name, entry, hold, wins, party=False, pre=None):
    cl = [TH_CLS[entry], RW]
    if first:
        st = setup2(RING_SPEC, entry, name, cl, clear="none", summon=entry, hop_to=RING_FLOOR, party=party, tag="",
                    text="Setup: one server scene at an Arena Spectator (the crowd stays), a hop to the Ring floor, %s summoned by the server (SHEET 7.1), the world proof (W2) and the level read" % name)
    else:
        st = scene_step(tag, RING_SPEC, entry, name, cl, clear="none", summon=entry, hop_to=RING_FLOOR, party=party)
    return st


def card_theldren():
    steps = []
    # Theldren with the healer: TH3, TH4
    t = ""
    steps.append(_member(True, t, "Theldren", 16059, 32, [], party=False))
    steps[0].actions += [say(".npc summon 16055", "FALLBACK, setup: Va'jashni, the healer of the group, is summoned beside Theldren (TH4 needs a hurt ally)"), w(2)]
    # r334 design change (TH4 red the third time, both modes: Va'jashni never heals Theldren; C++ i2 she heals only herself, 12:01:58.682 and
    # 12:02:25.237 `start 17138 by 16055 at 16055`, rows i3 casts nothing). The cause is the card's setup, not the AI: the summons keep their
    # template factions, Theldren 14 and Va'jashni 48, which are not friends, and both heal searches take a friendly unit only
    # (FindLowestHpFriendlyUnit `IsFriendlyTo`, Unit.cpp:10167-10187; the rows' T_FRIENDLY_INJURED). The server gives its own Theldren group
    # one faction, 16, at the summon (`inst:695-724` DoSummonCreatureAndAttack); the Setup gives the two summons the same (`.modify faction`:
    # the selected creature, in memory only, Commands.cpp:7256-7316; never `.npc factionid`, which writes creature_template)
    fa = [mark("fac"), pick("Theldren", every=0.5, mx=16), w(1), say(".modify faction 16", "FALLBACK, setup: Theldren gets the group's faction 16, as the server's summon sets it (`inst:695-724`)"), w(1.5),
          pick("Va'jashni", every=0.5, mx=16), w(1), say(".modify faction 16", "FALLBACK, setup: Va'jashni the same: the healer and Theldren are friends, as in the server's group"), w(1.5),
          clear_target(), w(0.5), mark("face")]
    steps[0].actions += fa
    steps[0].checks = list(steps[0].checks) + [
        E("s Faction to 16,", "chat", after="fac", before="face", mn=2, premise=True,
          quote="TH4 premise: Theldren and Va'jashni both answer `.modify faction 16` (the server's group faction, `inst:695-724`); otherwise the heal has no friend to find")]
    # r324 (w1-20261109-025840): the scene's party brought Two among the hostile trash at the spectator; r325 design change (red twice on Two: Theldren
    # took Two before One's pull, i3 06:48:36.8 / i2 07:14:49.8, and the Setup's premise window sm..su was empty): Two is paused before the Setup
    # and joins after One's pull (two_join); Charge waits for a player 8 yd or more off (reset only on CAST_OK, `ac:80-88`)
    two_off(steps[0])
    ths = "`ac:57-110`, `rows:422-424`"
    # r327 (i3 09:00:10.051, i1 the same): Two the warrior takes Theldren at once and One stays in melee, so no player stands 8 yd or more off
    # and Charge never comes: the sturdy join reads Theldren on Two, then One steps 12 yd back (the melee hold off) and is Charge's target
    wins = [sp("TH3", 16059, 22911, 9.5, 45, "Charge 22911 at 10 s on a player 8 yd or more away: One, once Two holds Theldren and One steps off (the timer waits for a target, `ac:80-88`; to 45: Two's Disarm 676 lasts 10 s and a disarmed Theldren's Charge is refused, `Spell::CheckItems`, until it ends; %s)" % ths),
            E("spell 22911 by 16059 hit on player [", after="p", anchor=att(16059), plus=9.5, within=35.5, mn=1,
              quote="TH3: the Charge lands on One, the player 8 yd or more off (trt wire.rs `who`; %s)" % ths),
            sp("TH3", 16059, 17547, 9.5, 10.5, "Mortal Strike 17547 at 10 s (%s)" % ths),
            sp("TH3", 16059, 19134, 29.5, 30.5, "Intimidating Shout 19134 at 30 s (%s)" % ths)]
    tj_a, tj_c = two_join(boss="Theldren")
    # r476 (the lab notes `brd-theldren-20261219-001921-vm10_01`): the blind `step_back = 12` walked One out to 32.5 yd (34.3 yd
    # from Theldren), so Charge's tries came `out_of_range` until Theldren ran to One. The step-off is now a bounded walk to a
    # stand 14 yd from Theldren's place (about 2 yd west of RING_FLOOR 596.4 -198.5 on the open Ring floor): a player's walk
    # back toward Theldren if the blind step had overshot beyond 20 yd, and away from him if One was still inside 9 yd; the
    # guard reads Theldren's place before the walk and One's after it, requires their distance (2D) 9..20 yd as a premise.
    # Placed right after 'boss on two=yes' (the tail of two_join is the boss-on-two lua, w(0.5), mark tje). Theldren's place
    # is read before One leaves melee (Charge cannot fire yet) and One's after: a Charge that lands during the read does not
    # move the measured stand off the boss's pre-step spot.
    th_off = [
        pick("Theldren", every=0.5, mx=16), w(0.5), mark("so"),
        lua("trtGX = nil trtGY = nil trtGZ = nil return 'th3 so read'", "the guard's place read: Theldren's before the step, then One's after it"), w(0.3),
        say(".gps", "FALLBACK, a GM read: Theldren's place before the step-off (the selection is Theldren)"),
        wait_for("chat", "X: ", 20, after="so"), w(0.3),
        lua("trtTX = trtGX trtTY = trtGY trtTZ = trtGZ trtGX = nil trtGY = nil trtGZ = nil return 'th3 so kept'",
            "Theldren's place kept"), w(0.3),
        walk_to(608.4, -198.5, "a player's walk to the stand 14 yd east of Theldren's place (608.4 -198.5): the bounded step-off (Charge's target 8 yd or more away; within 20 yd), 12 yd from One's RING_FLOOR spot; it walks back toward Theldren until in range if One is beyond the stand (r476: step_back 12 ended 34.3 yd away)"),
        w(0.5),
        lua("TargetUnit('player') return 'th3 so self'", "One selected for his own place after the step-off"), w(0.3),
        mark("so1"), say(".gps", "FALLBACK, a GM read: One's place after the step-off"),
        wait_for("chat", "X: ", 20, after="so1"), w(0.3),
        lua("if not (trtTX and trtTY and trtGX and trtGY) then return 'th3 off noread' end "
            "local d = math.sqrt((trtGX - trtTX) ^ 2 + (trtGY - trtTY) ^ 2) trtD3 = d "
            "return 'th3 off ' .. ((d >= 9 and d <= 20) and 'ok' or 'off') .. ' d=' .. string.format('%.1f', d)",
            "the guard: the distance One-Theldren (2D) after the bounded step-off, 9..20 yd (Charge's target 8 yd or more off, and close enough for its reach)"),
        w(0.5), mark("soe")]
    tj_a = tj_a[:-2] + th_off + tj_a[-2:]
    pull = pull_at("", "Theldren", 16059, 46, wins, "Theldren is pulled by One, Two joins after the pull and holds him, One steps off, 36 s: Charge, Mortal Strike, Intimidating Shout (TH3)",
                   heal_at=(20,), mids=[(0.5, tj_a)])
    pull.checks = list(pull.checks) + tj_c + [
        E("th3 off ok", "lua", after="so", before="soe", mn=1, premise=True,
          quote="One stands 9..20 yd from Theldren's step-off spot after the bounded step-off (Charge's target 8 yd or more off, and within its reach); otherwise cannot judge (r476: the blind step_back 12 ended 34.3 yd away)")]
    # TH4: the Flash Heal is due from 10 s and waits for a hurt friend, then every 8-14 s; a heal on herself (Two's hits) may come first
    # r340 (rows w1-20261109-141346 red: `start 17138 by 16055 at 16059` at 14:15:40.327, h1+1.3 s, and 14:15:51.911, both cut by Two's
    # Shield Bash 1672 at 14:15:40.561 and 14:15:52.094; the landed heal came at h1+27.7 s): the rows' pick is what TH4 asks, so the first
    # clause reads the cast's start on Theldren; the landed heal stays in the second clause's 30 s (a warrior bot may still bash every cast)
    # r618 (C++ i2-20261115-062046 red): the heal started 1.4 s before the push (`start 17138 by 16055 at 16059` 06:24:35.155, h1 06:24:36.49)
    # and landed after it (06:24:36.671, Theldren back to 100 % by 06:24:37.301); the push's corrector then sized a kill (`hp- 16059 0/11750
    # (-11243)` 06:24:40.621), so the next heal, due 8-14 s after the last start, had no Theldren and went to Va'jashni herself
    # (06:24:47.360). The push is the healed form: Theldren lives to the next heal, which starts inside the 18 s
    # r475 (brd-theldren 214208 wire): Flash Heal starts at 21:43:34.378, 48.015, 44:01.374, 09.661 on Theldren (and 44:18.266 on
    # Va'jashni), 37 s before h1 21:44:11.537; none on Theldren starts inside h1..h1+18. The healer's timer is 10 s from the spawn and
    # 8-14 s after each successful start (`ac:115-165`), so the first observed start sets the mark `hw0` (its line's own stamp) and
    # both TH4 windows are anchored to that mark, not to h1
    push = push_step("Theldren", 16059, 60, 1, [E("start 17138 by 16055 at 16059", "wire", after="hw0", within=18, mn=1,
                                                  quote="TH4: Va'jashni starts Flash Heal 17138 on Theldren inside hw0..hw0+18 (the first observed start sets hw0; the timer is 10 s from the spawn, then 8-14 s after each successful cast start, `ac:115-165`, `rows:477-482`; the start, as Two's Shield Bash may cut the cast)"),
                                                E("spell 17138 by 16055 hit on 16059", "wire", after="hw0", within=30, mn=1,
                                                  quote="TH4: ... and Flash Heal 17138 lands on Theldren inside hw0..hw0+30 (the target a friend in the group's faction, `ac:137-142` FindLowestHpFriendlyUnit, `rows:477-482` T_FRIENDLY_INJURED)")],
                     "Theldren is hurt to 60 %: Va'jashni's Flash Heal (TH4)", "Health push to 60 %", healed=True)
    push.actions.insert(1, wait_for("wire", "start 17138 by 16055 at 16059", 30, after="p", mark="hw0",
                                    c="TH4: the first observed Flash Heal 17138 on Theldren sets hw0 (the line's own stamp; the healer's 10 s timer then runs 8-14 s from each successful cast start, `ac:115-165`)"))
    steps += [pull, push]
    # r347 (rows w1-20261109-171217 NELZE at Death): Two's melee killed Theldren at 17:14:31.151 (`hp- 16059 0/11750`) in the push step,
    # 5 s before the d mark, so the gated `.die` had no living Theldren and the wire premise (d..de) saw no death. A window cannot reach
    # back into the push step (lint window-step), so the premise is One's own look at the end of the step: Theldren is a corpse, killed by
    # the group or by the gated GM kill; the wire death stays a recorded line (min 0)
    death = out_at("", "Theldren", 16059, "Theldren dies: to the group's hits after the push, or to a gated GM kill", checks=[])
    death.actions = death.actions[:-1] + [
        lua("TargetByName('Theldren', true) return 'dead pick'"), w(0.5),
        lua("if UnitName('target') == 'Theldren' and UnitIsDead('target') then return 'theldren dead' end return 'theldren not dead'"),
        w(0.5)] + death.actions[-1:]
    death.checks = [E("theldren dead", "lua", after="d", before="de", mn=1, premise=True,
                      quote="Theldren is dead at the step's end: the group's hits after the push to 60 % or the gated GM kill (FALLBACK); otherwise cannot judge"),
                    E("hp- 16059 0/", "wire", after="d", before="de", mn=0, mx=1, quote="the gated GM kill's death line, when Theldren still lived at the step's start (recorded)")] + death.checks[1:]
    steps.append(death)
    # r327 (Two stayed in the group from Theldren to Malgen: Volida's Cone of Cold on Two i3, on i1 a ghost at Malgen 09:05:40 `hp 1/2769`):
    # Two is paused right after Theldren's death (idle in One's group, not removed: a second load is not needed); the members' fights are One's
    # alone, Malgen's join (two_join) unpauses her; Malgen's scene brings the party along (`party=party`) so Two is in his instance
    steps[-1].actions += [two_select("Two idled again (paused)"), w(0.5), say(".partybot pause 3600000", "FALLBACK: the selected Two is paused (idle, no movement/AI updates) for the members' fights, which are One's alone; she stays in One's group and Malgen's join unpauses her"), w(6)]
    # the variant members, each summoned for his own fight (SHEET 7.1)
    # r336 (TH5 red on rows w1: attack 13:05:50.458, start 21401 13:06:00.918, a+10.46, hit a+10.51, 11 ms past 10.5; C++ w2 a+9.97): a fixed
    # timer fires on the server tick after it is due, so every fixed-timer window runs from 0.5 s before to 2 s after the due time (the
    # r334 rule, brd-emperor's EM4 too); the 24 s hold covers 22
    jobs = [("Korv", 16053, "korv", 24, [sp("TH5", 16053, 21401, 9.5, 12, "Frost Shock 21401 at 10 s (`ac:179-230`, `rows:425-427`; to 12: the tick after it is due)"),
                                          sp("TH5", 16053, 15786, 19.5, 22, "Earthbind Totem 15786 at 20 s (`ac:179-230`; to 22: the tick after it is due)"),
                                          sp("TH5", 16053, 11314, 19.5, 22, "Fire Nova Totem 11314 at 20 s (`ac:179-230`; to 22: a cast due while another is in flight waits for it)")], False),
            ("Lefty", 16049, "lefty", 6, [sp("TH6", 16049, 27673, 1.5, 2.5, "Five Fat Finger 27673 at 2 s (`ac:238-265`, `rows:428`)")], False),
            # r618 (C++ i2-20261115-062046 red at TH7): Scorch every 3-5 s with a 1.5 s cast (`ac:274-338`) started at a+14.6 (06:27:31.326) and
            # Pyroblast, due at 15, waited for it: `start 17273 by 16051` at 06:27:32.856, a+16.15, the tick the Scorch landed (rows i3 the
            # same: a+15.3 after a Scorch at a+13.8); the window runs to 17.5
            ("Snokh Blackspine", 16051, "snokh", 46, [st("TH7", 16051, 13878, 3.5, 4.5, "Scorch 13878 starts at 4 s (`ac:274-338`, `rows:429-432`; the start: its hit lands after the cast)"),
                                                      st("TH7", 16051, 17273, 14.5, 17.5, "Pyroblast 17273 starts at 15 s (`ac:274-338`; to 17.5: a Scorch started just before 15 s holds it for its 1.5 s cast)"),
                                                      st("TH7", 16051, 18399, 19.5, 27, "Flamestrike 18399 starts at 20 s (`ac:274-338`; to 27: a cast due while Pyroblast is in flight waits)"),
                                                      st("TH7", 16051, 13323, 29.5, 44, "Polymorph 13323 starts at 30 s (`ac:274-338`; to 44: the casts before it push it)")], False),
            # r334 (TH8 red on rows i3: the Blizzard came at a+4.1 and a+18.7, 12:20:53.831, and Volida channels it 8 s; the Cone of Cold due
            # at 20 waits for the channel on both modes, `DoCastSpellIfCan` fails while she casts and its timer waits for CAST_OK, `ac:375-381`,
            # the rows' CHECK_RESULT the same; i3's group fight: Blizzard 12:27:00.016, Cone 12:27:08.384): the Cone is read to the end of
            # the latest channel, 28.5 s, and the fight is held to 30 s
            ("Volida", 16058, "volida", 30, [sp("TH8", 16058, 27618, 3.5, 5, "Blizzard 27618 at 4 s (`ac:344-385`, `rows:433-434`)"),
                                             sp("TH8", 16058, 12557, 19.5, 29.5, "Cone of Cold 12557 at 20 s, or after a Blizzard of 14-20 s, whose 8 s channel it waits out (`ac:344-385`)")], False),
            # r334 (C++ i2: the join read Malgen on Two at a+20, 12:06:53.5, One stepped off, Multi-Shot came at a+23.7 against a window to 24 and Aimed
            # Shot at a+26.3): both shots wait for a player 8 yd off (`ac:482-498` GetPlayerAtMinimumRange, the timers wait for CAST_OK), so
            # their first casts follow the join, not the clock: both are read to 39.5 and the fight is held to 40 s. Rows i3 feigned every
            # 10.6 s (a+10.4, 21.0, 31.7, 42.8) and its Aimed Shot start a+29.7 was cut by the third feign: the rows defect dim-brd-rows-3 fixes
            # (2300006 SET_EVENT_TIMER, the next feign 50-59 s), not applied on i3 for r334
            ("Malgen Longspear", 16052, "malgen", 48, [E("seen 16095 hp", "wire", after="pmalgen", before="pemalgen", mn=1, quote="TH9: Gnashjaw 16095 comes with Malgen's aggro (`ac:392-470`, `rows:20`, `rows:483-485`)"),
                                                        sp("TH9", 16052, 20902, 7.5, 47, "Aimed Shot 20902 at 8 s on a player out of melee: One, once Two holds Malgen and One steps off (`ac:392-470`, `rows:435-436`; to 47: the step off ends near 40 s and Aimed Shot has a minimum range, the first cast comes after One passes it)", since="pmalgen"),
                                                        sp("TH9", 16052, 20735, 14.5, 47, "Multi-Shot 20735 at 15 s on a player out of melee: after the join and One's step off (`ac:392-470`)", since="pmalgen"),
                                                        sp("TH9", 16052, 5384, 0, 39.5, "Feign Death 5384 once in the fight (the first cast at 10 s, then every 50-60 s, `rows:483-485`)", since="pmalgen", mx=1),
                                                        sp("TH9", 16052, 13809, 0, 39.5, "Frost Trap 13809 1 s after the feign (`rows:483-485`)", since="pmalgen")], True)]
    for (nm, e, t, hold, wins, party) in jobs:
        for x in wins:
            if "pmalgen" != x.get("after") and x.get("after", "p") != "p":
                pass
        steps.append(scene_step(t, RING_SPEC, e, nm, [TH_CLS[e], RW], clear="none", summon=e, hop_to=RING_FLOOR, party=party))
        wins2 = [dict(x) for x in wins]
        for x in wins2:
            if x.get("after") == "p":
                x["after"] = "p" + t
            if x.get("after") == "pmalgen":
                x["after"] = "p" + t
            if x.get("before") == "pemalgen":
                x["before"] = "pe" + t
        # r327: the sturdy join (Two holds Malgen) and One 12 yd off, so Aimed Shot (a player out of melee) has its target
        tj = two_join("tj" + t, boss=nm) if party else ([], [])
        off = back_off(nm, 12, "One steps 12 yd back from %s, as a player does: the target out of melee" % nm) if party else []
        pl = pull_at(t, nm, e, hold, wins2, "%s is pulled by One%s: his spells" % (nm, ", Two joins after the pull and holds him, One steps off" if party else ""), step="Pull: " + nm,
                     mids=[(0.5, tj[0] + off)] if party else (), heal_at=(20,) if hold > 30 else ())
        pl.checks = list(pl.checks) + tj[1]
        steps.append(pl)
        if party:  # Two leaves again: the steps after are One's alone
            steps[-1].actions += [two_select("Two leaves the group again"), w(0.5), say(".partybot remove", "FALLBACK: the bot leaves the group and logs out"), w(6)]
        steps.append(out_at(t, nm, e, "%s dies to a gated GM kill" % nm, step="Death: " + nm))
    # the banner flow: a new scene, the banner, a second use, a wipe, the group, its death
    # r327 (Scene NELZE on both worlds, "no AIName within 20 s"): the banner flow's scene summons nobody, so Theldren is not there to answer
    # W2's `.npc aiinfo`; the world was proven by the steps before. A plain scene and a map read instead
    bn = gm_on() + list(LEAVE_FIGHT) + [scene(RING_SPEC, 60, 8, False, "none"),
                                       A({"wait_streamed": True, "within": 60}, "the client has the scene: the arrival hold, the loading cover down"),
                                       state_read(16059), w(1), mark("bnm"), say(".gps", "FALLBACK, a GM read: the map of the new scene"), wait_for("chat", "X: ", 20, after="bnm"), w(0.5)]
    steps.append(Step("Scene: banner", "a new server scene at an Arena Spectator (a new instance, no summon): the Banner of Provocation flow", bn,
                      [E("Map: 230 (", "chat", after="bnm", within=22, mn=1, premise=True, quote="the new scene is in Blackrock Depths (map 230); otherwise cannot judge")],
                      control=True))
    a0, c0 = idat(30, 0, "b0", "TH1 premise: Theldren is not started: `.debug instancedata 30` = 0", premise=True)
    a1, c1 = idat(30, 1, "b1", "TH1: the Banner of Provocation sets Theldren's mode: `.debug instancedata 30` = 1 (`inst:671-693`, `inst:727-732`, hook event 2 `rows:2119`)")
    a2, c2 = idat(30, 1, "b2", "TH2: the banner used a second time changes nothing: data 30 stays 1 (`inst:680`, BRD2 item 11)")
    acts = [say(".gm on"), say(".go xyz 589.4 -179.5 -53.9 230", "FALLBACK, setup: the shortest legal way to the Ring's entry, where the old card cast the banner"), w(6)] + GM_OFF + a0 + door_read(399068, "b0s")
    acts += [lua("ClearTarget() return 'cleared'"), mark("c1"), say(".cast 27517", "FALLBACK, the Banner of Provocation (spell 27517) cast by One"), w(4)] + a1
    acts += [mark("c2"), say(".cast 27517", "FALLBACK, the banner used a second time"), w(4)] + a2
    steps.append(Step("Banner", "The banner is cast: Theldren's mode is on; a second cast changes nothing (TH1, TH2)", acts,
                      [c0, E("Not spawned", "chat", after="b0s", within=3, mn=1, premise=True, quote="TH10 premise: the spoils 181074 (guid 399068) are not spawned before the group dies (b289rt)"), c1, c2]))
    # the wipe before the boss: the mode persists
    wipe = [say(".gm on"), say(".go xyz 596.4 -198.5 -54.1 230", "FALLBACK, setup: to the Ring floor"), w(5)] + GM_OFF + [lua("ClearTarget() return 'cleared'"), mark("tr1"),
            say(".go xyz 596.4 -188.5 -54.1 230", "FALLBACK: the trigger, in"), w(3), say(".go xyz 596.4 -198.5 -54.1 230", "FALLBACK: the trigger, out"), w(2),
            say(".go xyz 596.4 -188.5 -54.1 230", "FALLBACK: the trigger, in"), w(2), w(30), mark("tw0")]
    j0, jc0 = idat(0, 1, "wp1", "TH2 premise: the Ring runs (IN_PROGRESS) before the wipe: `.debug instancedata 0` = 1", premise=True)
    wipe += j0 + [A(WAVE_PICK, "the old card b289rw's pick of a living wave monster (One is in combat when he leaves)"), say(".gm on"), say(".go creature 47703", "FALLBACK, setup: One leaves the Ring for the bar, 80 yd and more: the wipe"), w(8)] + GM_OFF + [w(20)]
    j1, jc1 = idat(0, 0, "wp2", "TH2: the wipe before the boss starts the Ring over: `.debug instancedata 0` = 0 (`bd:443-481`)")
    j2, jc2 = idat(30, 1, "wp3", "TH2: the wipe does not reset Theldren's mode: `.debug instancedata 30` = 1 (never reset, BRD2 item 11)")
    wipe += j1 + j2
    steps.append(Step("Wipe", "A wipe before the boss: the Ring starts over, the mode stays (TH2)", wipe, [jc0, jc1, jc2]))
    # the next Ring: the group comes again
    acts = [say(".gm on"), say(".go xyz 596.4 -198.5 -54.1 230", "FALLBACK, setup: to the Ring floor"), w(5)] + GM_OFF + [lua("ClearTarget() return 'cleared'"), mark("g1"),
            say(".go xyz 596.4 -188.5 -54.1 230", "FALLBACK: the trigger, in"), w(3), say(".go xyz 596.4 -198.5 -54.1 230", "FALLBACK: the trigger, out"), w(2),
            say(".go xyz 596.4 -188.5 -54.1 230", "FALLBACK: the trigger, in"), w(2), w(38),
            A({"until": "return false", "say": ".aoedamage 60000 15", "every": 5, "max": 13}, "FALLBACK, the waves are killed where they stand, as the Ring asks"), w(40),
            lua("ClearTarget() TargetByName('Theldren', true) return tostring(UnitName('target'))", "the group's Theldren"), w(1), mark("g2"), w(6)]
    steps.append(Step("Group", "The next Ring brings Theldren's group after the eighth kill (TH1, TH2)", acts,
                      [E("seen 16059 hp", "wire", after="g1", within=200, mn=1, quote="TH1/TH2: Theldren comes to the Ring after the eighth kill, again after the wipe (`inst:671-693`, `rows:1218-1268`)")]))
    # the group dies: DONE, spoils
    k0, kc0 = idat(30, 3, "k1", "TH10: Theldren's death: Theldren DONE: `.debug instancedata 30` = 3 (`inst:906-913`)")
    k1, kc1 = idat(0, 3, "k2", "TH10: and the Ring DONE: `.debug instancedata 0` = 3")
    kk = [A({"until": "return false", "say": ".aoedamage 60000 15", "every": 5, "max": 8}, "FALLBACK, the group is killed where it stands"), w(12)] + k0 + k1 + door_read(399068, "k3")
    steps.append(Step("Death", "The group dies: Theldren DONE, the Ring DONE, the spoils (TH10)", kk,
                      [kc0, kc1, E("Object is spawned.", "chat", after="k3", within=3, mn=1, quote="TH10: the spoils 181074 respawn for a minute (`rows:861`; the old card read guid 399068)")]))
    hd = ("Measures W2, X1, TH1-TH10. Theldren and Va'jashni are summoned together on the Ring floor for TH3 / TH4; Korv, Lefty, Snokh, Volida and Malgen are each summoned for their own fight "
          "(`.npc summon`, SHEET 7.1: the group's random composition cannot be asked of the real group). Two (a bot) is paused before the Setup and unpaused at the joins after One's pull (she stays loaded in One's group: a second load in the run logs her in outside the instance; r325: an online bot follows One and takes the boss first); he is the player 8 yd or more away "
          "for Charge (TH3) and Aimed Shot (TH9): his distance is not controlled (unverified). TH9's Feign Death and Frost Trap are read in wide windows (the C++ timing is `ac:392-470`). The banner flow is the old card b289rt's, with "
          "the second use and the pre-boss wipe added (TH2, per the BRD2 item 11 rule that the mode is never reset). The no-ring-boss half of TH1 is not asserted (unverified).")
    add(Card("brd-theldren", "Ring-of-Law", "Blackrock Depths: Theldren and his group -- the banner, the wipe, the group, each member's spells, the spoils (TH1-TH10)",
             finish(steps[0], steps[1:]), 1540, SP_COVERS, [hd], party=("One", "Two"), setup_reason=SETUP_WHY, trash="keep",
             trash_why="the crowd of the Ring stays (neutral until Ring DONE); each member is summoned alone and the banner flow's waves are killed by `.aoedamage`"))


card_theldren()
# ================================================================ main
def update_index(cards):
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
