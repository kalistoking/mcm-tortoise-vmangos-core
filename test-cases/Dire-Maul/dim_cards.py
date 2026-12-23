#!/usr/bin/env python
"""The Dire Maul test cards: the generator of test-cases/Dire-Maul/*/<card>/card.toml (18 cards, ids `dim-<card>`).

Spec: test-cases/Dire-Maul/SHEET.md (the row ids of section 1 are cited in the quotes, with `mod:line` and `rows:line`; section 5 is the
card plan). One card per planned unit, the same file on a C++ world (mod-dire-maul loaded: i1, i2, w2) and on a rows world (the module
not loaded, `sql/d6/dire_maul_as_rows.sql` applied: i3, w1). `python test-cases/Dire-Maul/dim_cards.py` writes the cards; `--check`
writes nothing and exits 1 when a file differs. `--map` also keeps test-cases/MAP.tsv (the 17 rows placed, the six retired cards'
rows out; no other row moves); `trt cases list --cases test-cases --index` regenerates INDEX.md.
"""
import re
import math
import os
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Dire-Maul"
DISPLAY = "Dire-Maul"
GENERATED_BY = "core:test-cases/Dire-Maul/dim_cards.py"
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "_common"))
import setup_clear as SC  # noqa: E402

CHECK_ONLY = "--check" in sys.argv
DIRTY = []
DEADLOOK = {}


def dmg_for(entry):
    return 100000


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


def stand_off(yd, why):
    """One, still a GM (no unit sees him), steps back `yd` yards before the pull: the walk-in aggro then comes at range, as a player meets a
    unit he walks up to. trt's step_back is a player's walk (20 yd at most)."""
    return [A({"step_back": yd}, why), w(1.5)]


SLAM = 11605  # Slam rank 4 (level 54): castingTimeIndex 20, a spell with a cast time (spell_template), so its caster casts (IsNonMeleeSpellCasted)


def slam(c):
    """One casts Slam at his selection: a Warrior's own spell with a cast time, so the unit's victim is casting while it lasts."""
    return [FACE, lua("CastSpellByName('Slam') return 'slam rage=' .. UnitMana('player')", c)]


def learn_slam():
    return [SELF_PICK, w(0.5), say(".learn %d" % SLAM, "FALLBACK, setup: One learns Slam (rank 4): a slot Warrior levelled by GM knows no trainer "
                                   "spell, and Slam is a Warrior's own spell with a cast time (the casting-victim clauses)"), w(1)]


def slam_round(name, c, mk=None, back=False):
    """One Slam at the unit: picked and faced again (`back`: the melee hold walks One back into reach first, after a knock-back), the mark
    `mk` right before the cast."""
    acts = (rejoin(name) + reach(mx=16) + [MELEE_OFF]) if back else refocus(name)
    return acts + ([mark(mk)] if mk else []) + slam(c)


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


def pick_two(every=0.5, mx=8, bot="Two"):
    """Two selected. The name stays a plain 'Two' in the Lua: the slot renamer makes it the bot's name (Twoj, ...), as in `trttwo()`.
    Round 1: `pick("Two")` split it ('Tw' .. 'o') past the renamer, searched the literal "Two" and never matched (every heal of Two,
    the Evade's `.die`, VK2's read)."""
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (bot, bot), every=every, mx=mx)


def say_if_two(cmd, c, bot="Two"):
    """A GM command said only while the bot (Two) is the selection (the pick above may have given up)."""
    return lua("if UnitName('target') == '%s' then SendChatMessage('%s', 'SAY') return '%s said' end return '%s not picked'"
               % (bot, cmd, bot.lower(), bot.lower()), c)


def heal_two(bot="Two"):
    return [pick_two(bot=bot), w(0.5), HP_ARM, say_if_two(".modify hp %d" % BIG_HP, "FALLBACK: %s healed to full (said only while %s is selected)" % (bot, bot), bot),
            HP_HOLD, w(0.5)]


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def w2_sv(classes, nm, tag=""):
    """W2: the unit's AI class names the world; the `AIName:` reply (W3) is recorded, not asserted. The windows close on the end mark `aie`."""
    # review: a rows world answers CreatureEventAI (the module unloaded, the script names find nothing and the ai_name 'EventAI' runs,
    # `rows:5-8`, `rows:38-62`); a C++-only list made every card "cannot judge" on i3 and w1.
    classes = list(classes) + ([RW] if RW not in classes else [])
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


def cls(c):
    return [c, RW]


def with_two(tag="sm", bot="Two", role="dps"):
    """Two (a bot) back: logged in, invited, his role, summoned to One (a bot cannot walk in behind One), out of combat, healed; his party
    unit and his distance read back. A bot added again has no god (the party step's `.god on` goes with the logout, dr_cards R8)."""
    acts = [mark(tag), say(".bot add %s" % bot, "FALLBACK, setup: the bot logs in (offline since the way in)"), w(6),
            say(".bot invite %s" % bot, "FALLBACK, setup: the group again"), w(3),
            say(".bot role %s %s" % (bot, role), "FALLBACK, setup: the bot's role (%s)" % role), w(1),
            say(".summon %s" % bot, "FALLBACK, setup: the bot stands at One"), w(4),
            say(".combatstop %s" % bot, "FALLBACK, setup: the bot is out of combat"), w(1)] + heal_two(bot) + [
            until("local u = trtbot('%s') return" % bot + " u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15,
                  c="the wait for Two beside One (the summon, or the bot's own follow)"),
            lua("local u = trtbot('%s') return 'roster %s=' .. tostring(u)" % (bot, bot.lower()) + " .. ' near=' .. ((u and CheckInteractDistance(u, 4)) and 'yes' or 'no')"),
            w(1), mark(tag + "e")]
    chk = [E("roster %s=party" % bot.lower(), "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the bot is in One's party (the whisper and the threat clauses need a group); otherwise cannot judge"),
           E("near=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the bot stands within 30 yd of One (CheckInteractDistance 4) where the card summoned him; otherwise cannot judge")]
    return acts, chk


def rejoin(name):
    """One beside the unit again with the hold on (a player steps back to the fight; nothing the card did put him elsewhere), and the swing:
    r327 (dim-tortheldrin i2: no `attack start by player` after 09:24:23.587, so the boss's GetAttackers() was empty) the hold starts none."""
    return [pick_alive(name, every=0.5, mx=16), FACE, MELEE_ON, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)")]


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
        chk.append(no_trash(trash, "p", "pe", drop, entry=entry))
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
    "if string.find(tostring(arg1), 'CreatureEventAI', 1, true) then trtRows = true end "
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
    "function trtbot(n) for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == n then return 'party' .. i end end return nil end "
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


def cls(c):
    return [c, RW]


def push_step(name, entry, pct, n, checks, text, step, wait=3.5, healit=True, plain=False):
    """A health push to pct % (marks h<n>, h<n>e, h<n>x), One healed before it, melee held while it lands."""
    a = ([mark("lo%d" % n)] + heal() if healit else []) + rejoin(name) + push_window(name, pct, n, plain=plain, wait=wait) + [MELEE_OFF]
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


REACH = "return CheckInteractDistance('target', 2) and true or false"


def reach(mx=80):
    """The melee hold walks One in (8 yd steps) until the selected unit is within 11.1 yd (CheckInteractDistance 2, 3D), then a breath
    for the last step: a swing said before One is in reach is refused `range`."""
    return [until(REACH, every=0.5, mx=mx, face=True,
                  c="the hold walks One in until the unit is within 11.1 yd: the swing comes in reach, never before"), w(1.5)]


# ================================================================ Dire Maul pieces
K = SC.kit(globals())
OUTSIDE = (-3749.41, 1249.25, 160.22)  # Feralas, outside the instance (map 1)
EAST = (47.45, -153.665, -2.71)  # the East entrance (map 429)

LUA_DM = ("function trthas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do "
          "if string.find(o[i], label, 1, true) then n = n + 1 end end return n end "
          "function trtpick(label) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do "
          "if string.find(o[i], label, 1, true) then SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end "
          "return 'no option ' .. label end return 'dm helpers'")

CPP = {11490: "boss_zevrimAI", 11489: "boss_tendris_warpwoodAI", 11492: "boss_alzzin_the_wildshaperAI", 14354: "npc_pusillinAI",
       11496: "boss_immol_tharAI", 11486: "boss_prince_tortheldrinAI", 11487: "boss_magister_kalendrisAI", 14308: "boss_ferraAI",
       11441: "GordokBruteAI", 14325: "boss_kromcrushAI", 11501: "boss_king_gordokAI", 14324: "boss_chorushAI",
       14326: "boss_guardsAI", 11483: "npc_reste_manaAI"}
NAME = {11490: "Zevrim Thornhoof", 11489: "Tendris Warpwood", 11492: "Alzzin the Wildshaper", 14354: "Pusillin", 11496: "Immol'thar",
        11486: "Prince Tortheldrin", 11487: "Magister Kalendris", 14308: "Ferra", 11441: "Gordok Brute", 14325: "Captain Kromcrush",
        11501: "King Gordok", 14324: "Cho'Rush the Observer", 14326: "Guard Mol'dar", 11483: "Mana Remnant", 14353: "Mizzle the Crafty",
        14321: "Guard Fengus", 14323: "Guard Slip'kik", 14322: "Stomper Kreeg"}
SPOT = {56934: (-34.983, -448.0, -37.8785), 56943: (-56.59, -269.12, -57.87), 56959: (13.526, 478.282, -23.2991),
        56942: (260.929, -436.773, -119.962), 84377: (83.39, -198.43, -3.95), 84376: (-40.45, 811.14, -29.36),
        56951: (132.626, 625.913, -48.3836), 56803: (41.4784, 577.871, -3.56218), 333285: (-11.6649, 544.295, 28.6046),
        128489: (829.697, 481.328, 37.4015), 56945: (835.363, 487.861, 37.3182), 56944: (627.59, 481.721, 29.4627),
        136150: (293.43, 22.6771, -3.83323), 56804: (573.797, 523.753, -25.4027)}
MODE = lua("return 'rows=' .. (trtRows and 'yes' or 'no')",
           "the world's mode, read from W2's reply (the rows answer CreatureEventAI): the clauses that differ per mode are judged by it")
ROWS_ONLY = "rows=yes"
CPP_ONLY = "rows=no"


def hop_to(guid, why, tag, name, live=False, d_max=SC.D_MAX):
    """One hop to a spawn and the same-level premise (SC.at_subject): the pull needs no walk-in over stairs or walls. `live`: the unit
    walks (r322-r324: Immol'thar freed, Ferra), so the premise reads its live place (the pick, then `.gps`), not SPOT: `.go creature` lands
    on the unit where it is."""
    if live:
        rd = [lua("ClearTarget() return 'clear'", "a fresh pick"), pick(name, every=0.5, mx=16), w(0.5)]
        return SC.at_subject(K, ".go creature %d" % guid, "FALLBACK, setup: %s (no shut door on the route)" % why, tag, read_target=rd, what=name, d_max=d_max)
    return SC.at_subject(K, ".go creature %d" % guid, "FALLBACK, setup: %s (no shut door on the route)" % why, tag, spot=SPOT[guid], what=name, d_max=d_max)


def stage_and_in(unbind_why):
    """Out to Feralas, a new Dire Maul instance (unbind from outside), in by the East entrance's own spot."""
    acts = [say(".go xyz %g %g %g 1" % OUTSIDE, "FALLBACK, setup: onto the Feralas side outside the instance"), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk="out"),
            say(".instance unbind 429", "FALLBACK, setup: from outside, so the next entry is a new instance (%s)" % unbind_why),
            wait_for("chat", "instances unbound: ", 10), mark("in"),
            say(".go xyz %g %g %g 429" % EAST, "FALLBACK, setup: the East entrance's spot (the card is not about the walk in; no shut door on the route)"),
            w(3), until("return IsInInstance() and true or false", every=1, mx=30), w(5),
            mark("gp0"), say(".gps", "FALLBACK, a GM read: the map the entrance put One on"),
            wait_for("chat", "Map: ", 20, after="gp0"), w(0.5)]
    chk = [E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
             quote="the unbind answered from outside Dire Maul: the entry is a new instance; otherwise the card cannot judge"),
           E("Map: 429 (", "chat", after="gp0", within=22, mn=1, premise=True,
             quote="IN: the way in takes One into map 429; otherwise the card cannot judge")]
    return acts, chk


def dm_setup(text, guid, entry, clear=None, pre=(), pre_chk=(), tag="s", w2_name=None, classes=None, god_off=False, two=False, bot_out=None):
    """Setup: head (GM, helpers, level 60, health), the way in, the server's clear round the subject (`clear` = (r, why), else none), `pre`
    (placed things), the one hop to the subject with the same-level premise, the world proof W2 at `w2_name`. `two`: Two logs out before
    the way in and is brought back beside One at the entrance (with_two, then `+stay`), before the clear round and the hop; the card sends him in with TWO_IN."""
    acts, chk = head(god_off)
    acts += [lua(LUA_DM, "the card's gossip helpers (a pick by label)")]
    bot = ("Two" if two is True else two) if two else None
    if bot:
        acts += bot_off(bot)
    if bot_out:
        acts += bot_off(bot_out)
    a, c = stage_and_in("a new instance")
    acts += a
    chk += c
    if bot:
        a, c = with_two(bot=bot, role=BOT_ROLE.get(bot, "dps"))
        acts += a + [say(".bot strategy +stay %s" % bot, "FALLBACK, setup: %s stays at the entrance, out of the fight, until the card sends him" % bot), w(2)]
        chk += c
    if clear:
        a, c = SC.clear_area(K, SPOT[guid], clear[0], "z", clear[1])
        acts += a
        chk += c
    acts += list(pre)
    chk += list(pre_chk)
    a, c = hop_to(guid, "the subject's spawn %d" % guid, tag, w2_name or NAME[entry])
    acts += a
    chk += c
    nm = w2_name or NAME[entry]
    acts += lab_proof(nm) + [MODE, w(0.5)]
    chk += w2_sv(classes or [CPP[entry]], nm)
    if bot:
        # r322-r324 (dim-king, dim-west-trash): Two summoned beside the subject died (King, 03:08:59) or was in the trash's fight at the pull
        # (Kalendris, 03:15:54). He comes back at the entrance, before the clear round and the hop (above), and stays there until TWO_IN sends him.
        acts += [mark("ta"), lua("local u = trtbot('%s') return 'two alive=' .. ((u and not UnitIsDeadOrGhost(u)) and 'yes' or 'no')" % bot,
                                 "a GM read: Two is alive before the card sends him in"), w(0.5), mark("tae")]
        chk.append(E("two alive=yes", "lua", after="ta", before="tae", mn=1, premise=True,
                     quote="Two is alive after the hop (a dead bot sends no charge and no pull); otherwise cannot judge"))
    return setup_step(text, acts, chk)


def gossip(target, label, mk, then=None, hop=None):
    """A player's gossip pick: GM off (lint gm-target), the click, the frame, the pick by label, the menu closed. `target`: a creature
    guid or a name. The click needs One within 5.5 yd: the caller's hop put him on the spot. `then`: a second label of the same menu
    (r322-r324, Kromcrush: the menu's next page is picked before CloseGossip, which would end it). `hop`: a walker's guid, hopped onto
    again after the GM off, right before the click (r327 dim-guards Menu 2: Fengus walked out of the click's reach during the hop's wait and
    the GM off, the run stopped `out of range`)."""
    lab = label.replace("'", "\\'")
    second = []
    if then:
        t2 = then.replace("'", "\\'")
        second = [lua("return '%s opt2=' .. trthas('%s')" % (mk, t2)), lua("return trtpick('%s')" % t2), w(2)]
    rehop = [say(".go creature %d" % hop, "FALLBACK, setup: onto the walker's live spot again, right before the click"), w(1)] if hop else []
    return (list(GM_OFF) + rehop + [lua("ClearTarget() return 'clear'", "a fresh pick"), mark(mk + "c"), click(target),
                            until("return GossipFrame:IsVisible() and true or false", every=1, mx=6),
                            lua("return '%s opt=' .. trthas('%s')" % (mk, lab)),
                            mark(mk), lua("return trtpick('%s')" % lab), w(2)] + second + [
                            lua("CloseGossip() return 'closed'")])


def slot(n, tag, c="FALLBACK, a GM read: the instance's data slot"):
    """`.debug instancedata N` (the reply `Instance data N = V`): only slots 1-11 on a C++ world (IN2)."""
    assert n <= 11
    return [mark(tag), MODE, say(".debug instancedata %d" % n, c), w(2), mark(tag + "e")]


def slot_rows(n, tag):
    """A rows-only slot read (12 and up abort a C++ world, IN2 / DM2 item 1): said only when W2 saw the rows' AI."""
    return [mark(tag), MODE,
            lua("if trtRows then SendChatMessage('.debug instancedata %d', 'SAY') return 'slot %d sent' end return 'slot %d skipped (a C++ world)'" % (n, n, n),
                "FALLBACK, a GM read: a rows-only slot, never said on a C++ world (it aborts there, IN2)"), w(2), mark(tag + "e")]


def slot_is(n, val, tag, quote, any_=None, only=None, mn=1):
    kw = {}
    if only:
        kw = dict(when=[only], when_log="lua")
    return E("Instance data %d = %d" % (n, val), "chat", after=tag, before=tag + "e", mn=mn, any_=any_, quote=quote, **kw)


def go_state(guid, tag):
    return [mark(tag), say(".gobject info %d" % guid, "FALLBACK, a GM read: the object's state"), w(2)]


def kill_die(name, entry, hold=1):
    return kill_named(name, entry, hold, die=True, once=True)


def trash_keep(why):
    return "the card plays at one spot (the subject's spawn, reached by one hop) and keeps the trash: %s" % why


CARDS = []


def add(cid, group, title, steps, est, header, trash="clear", trash_why=None, companion=None, expect_fail=None, setup_reason=None):
    c = Card(cid, group, title, steps, est, "both", header, trash_why=trash_why, companion=companion, trash=trash, setup_reason=setup_reason)
    c.expect_fail = expect_fail or {}
    CARDS.append(c)


CLEAR_WHY = ("the subject stands alone: the server's clear (`.trace clear`, B321 12.3) despawns the hostile trash within 30 yd of its spawn "
             "(no bosses, nothing tied to the encounter), its reply read as a premise")


# ================================================================ review (2026-11-09): the shared pieces the restored measures need
# The W2 unit of the cards about Immol'thar's hall is the first room's Mana Remnant 84235: Immol'thar (flags 0x02000002 until type 1 DONE,
# `inst:214-218` / 1149660 `rows:618`) and Tortheldrin (0x02000202 until he wakes, `rows:930`) are not selectable, so no pick reaches them
# before the crystals are done and W2's `.npc aiinfo` would have no selection.
W2_REM = 84235


def free_immolthar(tag="fr", then=()):
    """The crystal event DONE by the shortest legal way on each world (review): on C++ `.debug instancedata 1 3` runs SetData(1, DONE)
    (`inst:263-308`: the field, the vortex, Immol'thar enabled, a guardian's yell 9364); on rows that set alone does nothing (Immol'thar's
    flag is set at spawn under cond 349003, the field opens only in generic 4295003), so the rows light the five crystal slots 16-20 (D26,
    rows only: 12 and up abort a C++ world, IN2) and a Mana Remnant's death runs 4295002, whose last line (cond 429045) frees him
    (`rows:917-929`). One hops to the first room's Remnant 84235 and kills it on both worlds (on C++ it only sorts the rooms, CR1).
    `then`: actions 1 s after the free (the summoners' clear, r334: they turn hostile only as he is freed and reach him about 6-10 s later)."""
    acts = gm_on() + [MODE]
    for s in range(16, 21):
        acts += [lua("if trtRows then SendChatMessage('.debug instancedata %d 1', 'SAY') return 'lit %d sent' end return 'lit %d skipped (a C++ world)'"
                     % (s, s, s), "FALLBACK, setup: on rows crystal slot %d lit (the rows' crystal store, D26); never said on a C++ world (IN2)" % s), w(1)]
    acts += [say(".go creature %d" % W2_REM, "FALLBACK, setup: the first room's Mana Remnant %d, whose death runs the crystal check" % W2_REM), w(3),
             mark(tag)] + kill_named(NAME[11483], 11483, 2, die=True, once=True) + [mark(tag + "k"), MODE,
             lua("if not trtRows then SendChatMessage('.debug instancedata 1 3', 'SAY') return 'done sent' end return 'done skipped (rows: the death freed him)'",
                 "FALLBACK, setup: on C++ the crystal event DONE by the slot set (SetData(1, DONE) opens the field and frees Immol'thar)"),
             w(1)] + list(then) + [w(3), mark(tag + "e")]
    chk = [E("hp- 11483 0/", after=tag, before=tag + "k", mn=1, premise=True, quote="the gated GM kill of the Mana Remnant landed; otherwise the rows' check never runs")]
    # r322-r324: no yell 9364 premise (it is read where One stands, ~535 yd from Immol'thar); the card reads canattack=yes after the hop
    return acts, chk


THREAT_ARM = ("if not trtTQ then trtTQ = CreateFrame('Frame') trtTQ:RegisterEvent('CHAT_MSG_SYSTEM') trtTQ:SetScript('OnEvent', function() "
              "local m = arg1 or '' if string.find(m, '^Threat list for') then trtTV = {} return end if not trtTV then return end "
              "local _, _, v, n = string.find(m, '^%s*([%d%.e%+%-]+) %- Player (%a+) %(') if n then trtTV[n] = tonumber(v) end end) end "
              "trtTV = nil return 'threat armed'")


def threat_read(tag, k):
    """One's threat on the selected unit (`.list threat`, Commands.cpp HandleListThreatCommand: `<threat> - Player <name> (Guid: N)`), kept as trtTh<k>."""
    return [lua(THREAT_ARM, "the `.list threat` reply is read into trtTV (a value a player)"), mark(tag),
            say(".list threat", "FALLBACK, a GM read: the selected unit's threat list (one line a player)"), w(1.5),
            lua("trtTh%d = trtTV and trtTV['One'] return '%s one=' .. tostring(trtTh%d)" % (k, tag, k), "read %d kept: One's threat" % k), mark(tag + "e")]


def threat_drop(tag):
    """The verdict of two reads: One's threat after the wipe is below the one before (One's swings may add some back)."""
    return [lua("local a, b = trtTh1, trtTh2 if not (a and b) then return '%s drop=none a=' .. tostring(a) .. ' b=' .. tostring(b) end "
                "return '%s drop=' .. ((b < a) and 'yes' or 'no') .. ' a=' .. a .. ' b=' .. b" % (tag, tag), "the two reads compared"), mark(tag + "v")]


def gm_evade(mk="e", wait=8):
    """The evade of a fight: One a GM again, the unit loses its target (the st_cards pattern)."""
    return [mark(mk), say(".gm on", "FALLBACK: a GM-mode player is no target: the unit evades"), w(wait)]


# Two (a Warrior bot, SHEET 4) where a clause needs a second player on threat; the st_cards / cg_cards recipe.
BOT_ROLE = {"Mago": "ranged", "Kleri": "heal"}  # trt's companion roles (card.rs); Two fights as damage


def bot_off(bot="Two"):
    return [lua("UninviteByName('%s') return '%s uninvited'" % (bot, bot.lower()),
                "FALLBACK, setup: %s leaves the group (a grouped online bot follows One into the instance and fights its trash)" % bot), w(2),
            say(".bot remove %s" % bot, "FALLBACK, setup: the bot logs out until the way in is done"), w(6)]


def bot_in(bot):
    return [say(".bot strategy -stay %s" % bot, "FALLBACK: %s follows again (`+stay` is saved with the bot)" % bot), w(0.5),
            say(".bot attack %s" % bot, "the player's own bot command: %s goes in by his own path and attacks One's target" % bot)]


TWO_OFF = bot_off("Two")
TWO_IN = [say(".bot strategy -stay Two", "FALLBACK: Two follows again (`+stay` is saved with the bot)"), w(0.5),
          say(".bot attack Two", "the player's own bot command: Two runs in by his own path and attacks One's target")]
TWO_SETUP_WHY = ("the Setup's waits are the way in (a new instance: the unbind from outside and the entrance hop) and the companion bot's logout "
                 "before it and login after it (a grouped online bot follows the player in and fights its trash; about 25 s); what it does for "
                 "the subject is one hop and W2. The card's est is %d s")


# ================================================================ dim-zevrim (W2, ZV1-ZV3, IB1-IB4)
def card_zevrim():
    n = NAME[11490]
    # r327 (w1 08:57:37.753, i2 09:27:49.892: the two Warpwood Treants 85056 / 85057 by Ironbark attack One in Redeemed; the target ring moved
    # the selection and `.npc info` read 11461, w1 07:57:43 UTC). r334 design change (red twice: the Setup's clear r 12 round their spawn
    # answered `0 creatures cleared`, w1 11:59:06, w2 11:05:52 UTC; they walk a waypoint route -31 -320 .. -51 -251 .. -63.9 -243 .. -39.8 -265
    # past Ironbark, and w1 12:00:23.704 `attack start by 11461 on player`, `.npc info` read Guid 85056 / 85057): the clear moves to the
    # Redeemed step, round Ironbark himself at r 70 (the route's far point -31.0 -320.4 -50.9 is 58 yd from him; he is faction 35, never hostile, so the clear
    # keeps him), and One is a GM for the hop and the wait.
    setup = dm_setup("Setup: a new Dire Maul instance, the server's clear round Zevrim, one hop to Zevrim, the world proof (W2 at Zevrim)", 56934, 11490,
                     clear=(30, CLEAR_WHY))
    # IB1: Old Ironbark has no door option while Zevrim lives (ec:94-101). A hop to him, a player's click, the option is not offered.
    # review r324: the frame itself opens on both worlds (GossipHello_npc_ecorcefer returns false while Zevrim lives, so the core's default
    # gossip of 11491 shows: npcflag 1; the r322 rows run read frame=yes): the measure is the door option's absence, not the frame.
    a, c = hop_to(56943, "Old Ironbark's spawn 56943 (180 yd from Zevrim)", "ib", "Old Ironbark")
    nomenu = a + list(GM_OFF) + [lua("ClearTarget() return 'clear'", "a fresh pick"), mark("n0"), click(56943), w(3),
                                  lua("return 'n0 opt=' .. trthas('ready for you to open the door')", "IB1: the door option after a player's click"),
                                  mark("n0e"), lua("CloseGossip() return 'closed'")] + gm_on()
    a2, c2 = hop_to(56934, "back to Zevrim's spawn 56934", "zb", n)
    nomenu += a2
    s1 = Step("NoMenu", "Old Ironbark has no door option while Zevrim lives: a player's click offers no `ready for you to open the door` (IB1), then back to Zevrim",
              nomenu, c + c2 + [E("n0 opt=0", "lua", after="n0", before="n0e", mn=1,
                                   quote="IB1: Old Ironbark (11491) offers no door option while Zevrim lives (`ec:94-101`; gossip 1424100 only on 14241 on rows)")])
    w1 = [Wn("ZV1", 11490, 22478, 4.5, 9.5, "Intense Pain 22478 on himself at 5-9 s (`zv:40`, `zv:49-52` / 1149010 `rows:355`)"),
          # r334 (w2: attack 12:06:30.539, Intense Pain cast 12:06:35.505-36.572, Sacrifice 12:06:43.272 = a+12.73): UpdateAI returns while
          # he casts (`zv:46` IsNonMeleeSpellCasted), so his timers stand still for Intense Pain's 1.07 s cast; to 14.5
          Wn("ZV2", 11490, 22651, 8.5, 14.5, "Sacrifice 22651 at 9-12 s, plus the time his own casts hold the timers (`zv:41`, `zv:46`, `zv:57-63` / 1149011 `rows:356`)")]
    s2 = pull_at("", n, 11490, 22, w1, "Zevrim is pulled as a player and fights One 22 s: Intense Pain and Sacrifice (ZV1, ZV2; the SHEET's Pull and Timers in one step: "
                                       "a window cannot cross a step)", trash=None, heal_at=(8, 16))
    d = out_at("", n, 11490, "Zevrim dies to a gated GM kill: his slot 4 reads DONE (ZV3)", checks=[
        E("hp- 11490 0/", after="d", before="de", mn=1, quote="ZV3: Zevrim's death (`zv:32-35` / 1149012 `rows:357`)")],
        hold=3)
    d.actions += slot(4, "z3")
    d.checks.append(slot_is(4, 3, "z3", "ZV3: `.debug instancedata 4` = 3 (DONE) after his death (`zv:32-35` / 1149012 `rows:357`)"))
    # Ironbark: the yell (polled, he updates near a player), the name, the pick, the door.
    a3, c3 = hop_to(56943, "Ironbark's spawn 56943: the yell comes where a player is near him (`ec:37-47`, polled)", "ir", "Ironbark")
    tc, tcc = SC.clear_area(K, (-56.59, -269.12, -57.87), 70, "tr", "the Warpwood Treants 85056 / 85057 on their route past Old Ironbark (they attack One "
                            "at his spot and the target ring takes the selection; Ironbark, faction 35, is no hostile and stays)",
                            must=(("Warpwood Treant 85056", (-83.54, -228.76, -56.31), 3), ("Warpwood Treant 85057", (-92.92, -226.71, -56.17), 3),
                                  ("the treants' far route point (r334 w1 11:59:26.785)", (-31.0, -320.4, -50.9), 3)))
    # r336 design change (IB2 red a third time, r327 / r334 / r336, both modes: `.npc info` answered "You should select a creature.", w1
    # 12:04:53.767Z, w2 12:04:49.446Z; a click by guid opens the gossip but does not move the server's selection): the entry is read from the
    # wire, not a GM read. The wire names a unit by its live entry field (`wire.rs` `who`), which UpdateEntry changes in place (no new
    # `seen`: Ironbark is in sight from the Setup on), so his first own line after the redemption reads 14241: the walk to the door that the
    # pick starts (`move 14241 walk to 123.7 -278.8 -55.3`, w1 13:04:58.832 / w2 13:04:54.496, 0.05 s after the pick). The clause is the
    # PickDoor step's (a window cannot cross a step); this step keeps the clear and the hop, and no read moves a selection.
    red = [mark("y0")] + gm_on() + tc + a3 + [w(8), mark("y0e")] + list(GM_OFF) + [w(0.5), mark("n1e")]
    # r322-r324: the yell came at the kill (chat 02:42:47.406), before y0 (the hop to Ironbark): its window opens at the kill mark d, in the Death step
    # (z3e is that step's last mark; a window cannot cross a step).
    d.checks.append(E("At last... Freed from his cursed grasp!", "chat", after="d", before="z3e", mn=1, mx=1,
                      quote="IB2: Zevrim dead, he yells broadcast 9104 once, heard at the kill (`ec:37-47` polled / 1149101 `rows:358` 1 s, cond 429004)"))
    tcc.append(F("attack start by 11461 on ", after="y0", before="n1e", premise=True,
                 quote="no Warpwood Treant fights One by Ironbark (r327 / r334: its attack moved the selection onto the treant); otherwise the pick's click (PickDoor) cannot be judged"))
    s3 = Step("Redeemed", "Zevrim dead: the server's clear round Old Ironbark, One (a GM) hops to him and stands by him as a player (IB2 is read from the wire at the pick)",
              red, tcc + c3)
    pick = gossip(56943, "ready for you to open the door", "g") + [
        say(".go xyz 116 -284 -56 429", "FALLBACK, setup: beside the Conservatory Door (the walk is not the subject), where his updates reach the client"),
        w(26), mark("g2"), w(1)]
    pick += slot(5, "z5") + go_state(363231, "gd")
    s4 = Step("PickDoor", "The pick: he is 14241 on the wire (IB2), says `As you wish...` and walks to the door; at the door it opens, he says his last line and dies (IB2-IB4)", pick, [
        E("move 14241 walk to ", after="g", within=4, mn=1,
          quote="IB2: the unit is now 14241 Ironbark the Redeemed on the server: his walk to the door after the pick names him by his live entry on "
                "the wire (UpdateEntry in place, no GM read; r336 w1 13:04:58.832 / w2 13:04:54.496) (`ec:37-47` / `rows:358`)"),
        E("As you wish...", "chat", after="g", within=4, mn=1, quote="IB3: the pick `Thank you, Ironbark...` makes him say 66104 (`ec:79-91`, `inst:344-354` / gossip_scripts 1424100 `rows:1306-1308`)"),
        slot_is(5, 3, "z5", "IB3: `.debug instancedata 5` = 3 (DONE) after the pick (`inst:344-354` / `rows:1306-1308`)"),
        E("My strength wanes, mortal. I have done as promised, the way is clear. I now return to whence I came.", "chat", after="g", within=30, mn=1, mx=1,
          quote="IB4: at the door 176907 he says broadcast 9100 (ends with a period) (`ec:51-67` / 1149102 `rows:359`)"),
        E("go~ 176907 state 1 -> 2", after="g", within=30, mn=1, quote="IB4: the door 176907 opens (state 1 -> 2) (`ec:51-67` / `rows:359`)"),
        E("hp- 14241 0/", after="g", within=30, mn=1, quote="IB4: and he dies at the door (`ec:51-67` / `rows:359`)")])
    # PD1 (review): the Warpwood Pods stand in this wing (325544-325549, 179526 'Root'), not on Tendris's way (West): the card's last step.
    # r340 (C++ w2-20261109-141346 nelze: `gameobject 325546 not streamed within 5 s`): every pod spot is a pool of four variants at 25 % each
    # (pools 2607-2616, one Root guid each, 325544-325553); that instance rolled Normal 179528 at pod 3 and Root at pod 2 (wire:925-926), so
    # the card goes to the nearest live Root pod the server names. It starts at pod 1, the lowest Root guid, because an entry click takes the
    # lowest streamed guid (benilla host_click.rs:55-57). An instance with no Root pod within 300 yd ends nelze posoudit (wait_streamed)
    pod = gm_on() + [say(".go object 325544", "FALLBACK, setup: into the pods' wing, at pod 1 (the lowest Root guid, 325544); the walk is not the subject"), w(4),
                     A({"at": {"gameobject_entry": 179526}, "dist": 2},
                       "FALLBACK, setup: `.trace at`: beside the nearest live Root pod 179526 (pools 2607-2616 roll one of four variants per pod, 25 % each)"),
                     A({"wait_streamed": {"gameobject_entry": 179526}, "within": 10},
                       "the Root pod is in the client's view (a miss is nelze posoudit: no Root pod rolled within 300 yd)")] \
        + list(GM_OFF) + [mark("pd"), A({"click": {"object_entry": 179526}}, "a player's use of the pod"), w(2),
                          lua("CloseLoot() return 'loot closed'", "a loot frame, if the pod opened one, is closed"), w(2), mark("pde")]
    s5 = Step("Pod", "One uses a Warpwood Pod: its linked trap's spell, Entangling Roots 22800, on One (PD1)", pod, [
        E("aura+ player 22800", after="pd", before="pde", mn=1,
          quote="PD1: the pod 179526's linked trap 179527 'Warpwood Pod - Root' casts 22800 on the user (`inst:2396-2418` go_warpwood_pod OnUse / "
                "gameobject_scripts of the Root pod the instance rolled, 325544-325553 `rows:1246-1265`; gameobject_template 179526 data 179527, 179527 spell 22800)")])
    add("dim-zevrim", "_dungeon", "Dire Maul: Zevrim Thornhoof and Old Ironbark -- the timers, the death, the redemption, the door, a pod (ZV1-ZV3, IB1-IB4, PD1)",
        finish(setup, [s1, s2, d, s3, s4, s5]), 270,
        ["Measures W2 (at Zevrim), ZV1-ZV3, IB1-IB4, PD1 (a Warpwood Pod's use, in this wing). IB5 (the inner door 181496) has no spawn and is not read. The SHEET's Pull and Timers are one step; its Pick "
         "and Door are one step too (IB4's windows run from the pick, a window cannot cross a step). The yell window is the Death step's: the yell is "
         "heard at the kill (r322, 02:42:47), though he stands 180 yd from Zevrim (a broadcast yell, polled). The door's 30 s fallback (D30) and its state over a reload "
         "(D29) are no clause of this card."],
        trash_why=CLEAR_WHY + "; Old Ironbark's 8 Protectors are 11459 at the Tendris wing, out of reach of both spots")


# ================================================================ dim-tendris (W2, TW1-TW5, TW7; TW6 E, PD1 in dim-zevrim)
def card_tendris():
    n = NAME[11489]
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to Tendris, the world proof (W2 at Tendris)", 56959, 11489)
    w1 = [Wc("TW1", 11489, "You do not belong here!  Ancients, rise against these intruders!", 0, 3, "his aggro yell -1900168 once (`tw:64-80` / 1148910 `rows:360`)", mx=1),
          Wn("TW2", 11489, 5568, 4.5, 9.5, "Trample 5568 at 5-9 s (`tw:86`, `tw:104` / 1148911 `rows:361`)"),
          Wn("TW3", 11489, 22916, 1.5, 4.5, "Uppercut 22916 at 2-4 s (`tw:87`, `tw:107` / 1148912 `rows:362`)"),
          Wn("TW4", 11489, 22924, 8.5, 12.5, "Grasping Vines 22924 at 9-12 s (`tw:88`, `tw:110` / 1148913 `rows:363`)"),
          E("attack start by 11459 on ", after="p", before="pe", mn=4, per_caster=True,
            quote="TW1: the Ironbark Protectors (6 seen in r322, 5 on w1 in r325; 8 spawn, a trash clear may take some, some stand out of the call's reach) join by the end of the pull, counted by the caster, not by the "
                  "victim (all attack One) (`tw:64-80` / 1148910 `rows:360`)")]
    w1.append(E("start 22994 by 11489", after="p", before="pe", mn=1, any_=["aura+ player 22994"],
                quote="TW6: his victim farther than 7 yd is pulled in front of him and Entangled 22994: the timer is 0 at the pull and is reset only "
                      "when it takes, so One met at 15 yd is pulled in on his first tick (`tw:85`, `tw:117-131` / 1148915 0-0 flags 9 cond 429005 `rows:365`)"))
    s1 = pull_at("", n, 11489, 24, w1, "Tendris is met at 15 yd as a player and fights One 24 s: the pull-in and Entangle, the yell, the eight Protectors, "
                 "Trample, Uppercut, Grasping Vines (TW1-TW4, TW6)", trash=None, heal_at=(8, 16))
    # r325 (TW6 red on both): stand_off walks back from the selection, and the Setup left none; Tendris is picked first
    s1.actions = ([lua("ClearTarget() return 'clear'", "a fresh pick"), pick(n, every=0.5, mx=16), w(0.5)] +
                  stand_off(15, "One, a GM, steps 15 yd back from Tendris: the pull comes at range (TW6 reads a victim farther than 7 yd)") + s1.actions)
    s2 = push_step(n, 11489, 25, 1, [Hs(1, "aura+ 11489 8269", "TW5: under 30 % Enrage 8269 (`tw:113-114` / 1148914 `rows:364`)")],
                   "A GM push takes Tendris to 25 %: Enrage (TW5)", "Enrage", wait=3)
    k = out_at("", n, 11489, "Tendris dies to a gated GM kill: the Ancient Equine Spirit (TW7)", checks=[
        E("seen 14566", after="d", before="de", mn=1, quote="TW7: his death summons the Ancient Equine Spirit 14566 at the killer (`tw:54-62` / 1148916 `rows:366`)")])
    add("dim-tendris", "_dungeon", "Dire Maul: Tendris Warpwood -- the pull-in, the yell, the Protectors, the casts, Enrage, the Spirit (TW1-TW7)",
        finish(setup, [s1, s2, k]), 300,
        ["Measures W2 (at Tendris), TW1-TW7. TW6 is read at the pull: One meets him from 15 yd (a GM step back, then the walk-in), and his pull-in "
         "timer is 0 at the pull and waits for a victim farther than 7 yd; later in the fight a Warrior cannot open 7 yd (he runs at 8 yd/s, speed_run "
         "1.14286, a backing player at 4.5, and he is immune to snares), so only the first pull-in is read. PD1 is "
         "dim-zevrim's (the pods stand in the East wing, not on this way). TW8 is a visual (E, D6). The Protectors are the card's own friends in the "
         "fight: the trash is kept."],
        trash="keep", trash_why=trash_keep("Tendris's eight Ironbark Protectors join the fight by design (TW1) and are read, no other unit is"))


# ================================================================ dim-alzzin (W2, AL1-AL9)
def card_alzzin():
    n = NAME[11492]
    setup = dm_setup("Setup: a new Dire Maul instance, the server's clear round Alzzin, one hop to him, the world proof (W2 at Alzzin)", 56942, 11492,
                     clear=(30, CLEAR_WHY))
    ch = [E("start 21157 by 11492", after="s1", within=50, mn=1,
            quote="AL1: out of combat he stops at a spot and casts Dark Channeling 21157 within 50 s (`inst:1984-2041` / 1149280-1149283 `rows:507-510`)")]
    s1 = Step("Channel", "Alzzin out of combat: the first Dark Channeling (AL1)", [mark("c0"), w(50), mark("c0e")], ch)
    w1 = [Wa("AL3", 11492, "11492", 22660, 11.5, 15.5, "a form change at 12-15 s: the wolf 22660 ...", mn=0, mx=1),
          Rec("AL3", "aura+ 11492 22688", 11.5, 15.5, "a", "... or the tree 22688 (50 % each way, `inst:1943-1970` / 1149260-1149265 `rows:490-492`)"),
          E("auras 11492: 22128", after="p", before="pe", mn=1, quote="AL2: Thorns 22128 on himself in the pull (cast in Reset, so it is on him at his spawn and only a read of his auras sees it) (`inst:1925`, `inst:1965`, `inst:2008-2022` / 1149266 / 1149267 `rows:493-494`)"),
          Wn("AL4", 11492, 22662, 1.5, 7.5, "Wither 22662 at 2-5 s in the first (satyr) stretch, before any form change at 12-15 s (`inst:1918`, "
             "`inst:2082-2090` / 1149268 phase 0 `rows:495`); to 7.5 s: a cast of Thorns at 1-3 s holds it a tick"),
          T(att(11492), "start 22689 by 11492", 15.5, 34.5, "AL5 / AL6: the first form change (12-15 s) is to the wolf or the tree, 50 % each way, and a "
            "stretch lasts 12-15 s: in it the wolf's Mangle 22689 (3-7 s) or Vicious Bite 19319 (5-10 s), or the tree's Disarm 22691 (5-10 s) or Knock "
            "Away 10101 (6-11 s) (`inst:1943-1970` ChangeForm, `inst:2102-2143` / 1149270-1149273 phases 1, 2 `rows:497-500`); a+15.5..a+50",
            any_=["start 19319 by 11492", "start 22691 by 11492", "start 10101 by 11492"])]
    s2 = pull_at("", n, 11492, 50, w1, "Alzzin is pulled as a player and fights One 50 s: Thorns and the form changes (AL2, AL3)", trash=None, heal_at=(10, 20, 30, 40))
    s3 = push_step(n, 11492, 40, 1, [Hs(1, "seen 11460", "AL7: under 45 % the minions 11460 come (15 of them, 20 s) (`inst:2046-2055`, `inst:1928-1941` / 1149278 `rows:505`)", mn=15, per_unit=True),
                                     Hs(1, "go~ 177220 state", "AL7: the crumble wall 177220 opens (`inst:412-416` / slot 11 = 4)")],
                   "A GM push takes Alzzin to 40 %: the minions and the crumble wall (AL7)", "Minions", wait=4)
    s3.actions += slot(11, "z11")
    # r325 (i2 06:05:42.647 `Instance data 11 = 4`): SPECIAL is 4 in the core's EncounterState (DONE 3, SPECIAL 4), so both worlds read 4
    s3.checks += [slot_is(11, 4, "z11", "AL7: slot 11 = 4 (SPECIAL; EncounterState SPECIAL = 4) on both worlds (`inst:412-416` / `rows:505`)")]
    lead = list(GM_OFF) + [mark("l0"),
            walk_to(285.73, -475.32, "One runs out of the lair along its floor to the spawn spot 1176390, 49 yd from his place (`inst:1850` ALZZIN_COORDS[0] "
                    "274.8 -427.3 -120.0); he follows at melee range"),
            w(7), mark("l0e")]
    s4 = Step("Lead", "One leads Alzzin out of his lair: more than 40 yd from his place he evades (AL8)", lead, [
        E("attack stop by 11492", after="l0", before="l0e", mn=1,
          quote="AL8: farther than 40 yd (3D) from his place he evades, checked every 3 s (`inst:2057-2067`, `inst:2060` / 1149275 cond 429093 (54: 275 -427 -120, 40 yd, 3D) `rows:502`, `rows:120`, `rows:772`)")])
    back = gm_on() + [say(".go creature 56942", "FALLBACK, setup: back to his spawn, where the vine and the shards are in sight; the kill is a GM `.die`"), w(4)] + list(GM_OFF)
    k = out_at("", n, 11492, "Alzzin dies to a gated GM kill: the corrupt vine and the felvine shards (AL9)", pre=back, checks=[
        E("go~ 179502 state", after="d", before="de", mn=1, quote="AL9: the corrupt vine 179502 opens (`inst:175-176`, `inst:417-425` / 1149279 `rows:506`)"),
        E("go+ 179559", after="d", before="de", mn=1, per_unit=True, quote="AL9: the felvine shards 179559 respawn (GOs: the wire logs `go+`, never `seen`; a GM sees them unspawned, so the kill runs GM off: `.gm off` drops them (`go-`) and their respawn is a new `go+`; r322 w1-20261109-023545 showed them at the `.gm on`, not after the kill) (`inst:417-425` / `rows:506`)")])
    add("dim-alzzin", "_dungeon", "Dire Maul: Alzzin the Wildshaper -- the channel, Thorns, the forms and their casts, the minions, the lead, the vine (AL1-AL9)",
        finish(setup, [s1, s2, s3, s4, k]), 450,
        ["Measures W2 (at Alzzin), AL1-AL9. AL4 is the satyr's Wither before the first form change; AL5 and AL6 are one window: the first change goes to "
         "the wolf or the tree by chance, so one of the four form casts comes, which one is chance. Enervate 22661 needs a mana target and One is a "
         "Warrior: not read. AL8 is a run along his lair's floor to the spawn spot 1176390 (49 yd from his place, the same floor as his spawn). AL10 "
         "is a reload (U)."],
        trash_why=CLEAR_WHY)



# ================================================================ dim-pusillin (W2, PU1-PU4)
PU_PICKS = [("Are you crazy", "If you want the key, you'll have to catch me!", 9349),
            ("Why you little", "Chase me if you dare! I run without a care!", 9353),
            ("Mark my words", "Why would you ever want to harm me!? Come. Friends we can be!", 9357),
            ("DIE!", "DIE?! You make Pusillin cry!", 9360),
            ("Prepare to meet your maker", "Say hello to my little friends!", 9363)]


PU_NEXT = ["-145.0 -296.9", "112.7 -353.9", "51.0 -632.7", "19.1 -704.7"]  # the end of each run, as the wire prints it (x y, one decimal)


def card_pusillin():
    n = NAME[14354]
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to Pusillin, the world proof (W2 at Pusillin)", 84377, 14354)
    steps = []
    for i, (label, line, bid) in enumerate(PU_PICKS[:4], 1):
        acts = [lua("TargetUnit('player') return 'self'", "One is the selection while the GM hop runs")]
        if i > 1:
            # r322-r324: after a pick he runs 54 points in 16.4 s; the hop 9 s in landed on his old spot (out of range). The hop comes after the run (~17 s from the pick).
            acts += [w(11, "his run to the next spot ends (about 17 s from the pick)")] + gm_on() + [say(".go creature 84377", "FALLBACK, setup: the hop to his live spot (he ran on after the last pick)"), w(4)]
        acts += gossip(84377, label, "g%d" % i) + [
            w(4), lua("return 'p%d near=' .. (CheckInteractDistance('target', 4) and 'yes' or 'no')" % i, "PU1: has he run on (28 yd, CheckInteractDistance 4)"),
            mark("g%dm" % i), w(0.5), mark("g%dx" % i)]
        steps.append(Step("Pick %d" % i, "Pick %d (`%s`): Pusillin says his line and runs to the next spot (PU1)" % (i, label), acts, [
            E(line, "chat", after="g%d" % i, within=8, mn=1, mx=1,
              quote="PU1: pick %d, his line broadcast %d (`pu:84-135` / gossip 1435400-1435404 `rows:1309-1334`)" % (i, bid)),
            # r325 design change (red twice: r322-r324 and r325, `p2 near=no` 0x on w1 and i2): he walks his 32-60 point path for 6-16 s, so a range
            # read 4 s on still finds him within 28 yd; the wire names the next spot as he sets off (the same four on both worlds in r325)
            E("move 14354 walk to %s " % PU_NEXT[i - 1], "wire", after="g%d" % i, before="g%dx" % i, mn=1,
              quote="PU1: after pick %d he sets off to the next spot %s (`pu:84-135`; w1 and i2 r325 the same)" % (i, PU_NEXT[i - 1]))]))
    acts = [w(11, "his run to the last spot ends (about 17 s from pick 4)")] + gm_on() + [say(".go creature 84377", "FALLBACK, setup: the hop to his live spot"), w(4)] + gossip(84377, PU_PICKS[4][0], "g5") + [
        lua("return 'enemy=' .. (UnitIsEnemy('player', 'target') and 'yes' or 'no')", "PU2: B108's target frame: the plate follows the faction without a re-target"),
        w(3), mark("g5m"), w(15), mark("g5x")]
    s5 = Step("Pick 5", "Pick 5 (`Prepare to meet your maker.`): Pusillin turns hostile, grows, calls five imps and casts (PU1-PU4)", acts, [
        E(PU_PICKS[4][1], "chat", after="g5", within=8, mn=1, mx=1, quote="PU1: pick 5, his line broadcast 9363 (`pu:133-141`)"),
        E("start 22735 by 14354", after="g5", within=6, mn=1, quote="PU2: Spirit of Runn Tum 22735 on himself (`pu:133-141` / 1435404 scripts)"),
        E("enemy=yes", "lua", after="g5", before="g5m", mn=1, quote="PU2: faction 14, he is an enemy at once (`pu:133-141`; B108's target frame)"),
        E("seen 13276", after="g5", within=8, mn=5, per_unit=True, quote="PU3: five Wildspawn Imps 13276 are summoned (`pu:142-175` / 1435401 `rows:374`)"),
        E("start 15228 by 14354", after="g5", before="g5x", mn=1, any_=["start 14145 by 14354", "start 22424 by 14354"],
          quote="PU4: one of Fireball 15228 / Fire Blast 14145 / Blast Wave 22424 by chance, a cast every 4-9 s in his fight (`pu:59-77` urand(1, 3) / "
                "1435402-1435404 `rows:375`, `rows:573-581`); on the wire by his entry (the combat log's name bound it; an imp's Fire Blast was a false pass, ar05 round 1)")])
    steps.append(s5)
    d = out_at("", n, 14354, "Pusillin dies to a gated GM kill", checks=[E("hp- 14354 0/", after="d", before="de", mn=1, quote="Pusillin's death (the card's end)")])
    steps.append(d)
    add("dim-pusillin", "Pusillin", "Dire Maul: Pusillin -- the five picks, the change, the imps and the casts (PU1-PU4)", finish(setup, steps), 300,
        ["Measures W2 (at Pusillin), PU1-PU4. PU1's npc_text read (D7, fixed on 1181dev by fix/dm2 4a47520ac, green on C++ after the lab’s build) is not a chat "
         "line: the menu texts are not read, the picks and his lines are. The retired b108's target-frame check is PU2's `enemy=yes` (B108)."],
        trash="n/a", trash_why="Pusillin's chase has no trash in it: the card stays at his spawn and its five spots, and the Wildspawn Imps 13276 are the fight's own units")


# ================================================================ dim-crystals (IN4, CR1-CR3, CR7; CR6 U)
ROOMS = [(177259, 261760, [84235, 84239, 339622, 84240]), (177257, 261762, [84219, 84220, 84221, 84222]),
         (177258, 262113, [386947, 339617, 339619, 340122]), (179504, 262115, [84210, 84211, 84212, 84213]),
         (179505, 262117, [386957, 386959, 386961, 386963])]
REM = {84235: (16.79, 277.15, -8.47)}


def card_crystals():
    SPOT[84235] = REM[84235]
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to the first Mana Remnant of the first room, the world proof (W2 at the Mana Remnant)", 84235, 11483,
                     w2_name="Mana Remnant", classes=[CPP[11483]])
    n = NAME[11483]
    pull = pull_at("", n, 11483, 18, [Wn("CR7", 11483, 15659, 1.5, 6.5, "Chain Lightning 15659 at 2-6 s (`inst:621-660` / 1148361 / 1148362 `rows:408-409`)")],
                   "A Mana Remnant is pulled as a player and fights One 18 s: Chain Lightning (CR7)", trash=None, heal_at=(8,))
    steps = [pull]
    for i, (entry, crystal, rem) in enumerate(ROOMS, 1):
        acts = []
        for j, g in enumerate(rem):
            last = j == len(rem) - 1
            # r336 design change (the r325 / r327 kill-selection family, a third time: i3 Room 1 three deaths of four, Room 5 / Field in cascade):
            # room 1's first kill took "the current target", the pulled Remnant, and the list took that to be 84235; but the pull from 84235's spot
            # had picked 84240 (i3 `attack start by 11483` 0xf130002cdb014910 = 84240, 13:05:27; killed 13:05:48.131), so the hop to 84240 found
            # its corpse, the tab found no living one (13:06:06-:20) and 84235 lived. Now every kill of every room, room 1's first too, is an
            # explicit `.go creature <guid>` hop and the kill of the living Remnant at that spot (the nearest by name, the hop's own unit); no kill
            # takes the current target. One turns GM before room 1's first hop and waits for the pulled Remnant, whichever it is, to evade home.
            if i == 1 and j == 0:
                acts += gm_on() + [w(6, "the pulled Mana Remnant (any of the four) evades back to its own spot before the first hop")]
            else:
                acts += gm_on()
            acts += [say(".go creature %d" % g, "FALLBACK, setup: the room's Mana Remnant %d (no shut door on the route)" % g), w(3),
                     lua("ClearTarget() return 'clear'", "r325 (rows room 1): a living Remnant still selected passed the kill's gate, so 339622 / 84235 / 84240 "
                         "died and 84239 lived; the pick starts fresh at the Remnant the hop stands on")]
            if j == 0:
                acts += [mark("d%d" % i)]
            acts += kill_named(n, 11483, 1, die=(not last), once=(not last)) if not last else kill_named(n, 11483, 2)
        if i == len(ROOMS):
            acts += [w(3, "the last crystal's check and the guardian's yell")]
        acts += [mark("de%d" % i)]
        chk = [E("hp- 11483 0/", after="d%d" % i, before="de%d" % i, mn=len(rem), per_unit=True, premise=True,
                 quote="the room's four Mana Remnants died to the gated kills (the last by a GM hit, the nearest cheap play); otherwise cannot judge"),
               E("go~ %d state" % entry, after="d%d" % i, before="de%d" % i, mn=1,
                 quote="CR2: room %d emptied, its crystal (GO entry %d, guid %d; the wire logs a GO by its entry) is used (`inst:460-480` / 1148360 / 1148060 `rows:403-404`)" % (i, entry, crystal))]
        if i == len(ROOMS):
            chk.append(E("The demon is loose! Quickly we must restrain him!", "chat", after="d%d" % i, before="de%d" % i, mn=1, mx=1,
                         quote="CR3: the fifth crystal frees Immol'thar and a guardian zone-yells broadcast 9364 (type 6, heard map-wide) once "
                               "(`inst:263-308` SAY_FREE_IMMOLTHAR / generic 4295003 `rows:916` by the Highborne Summoner 56952)"))
        if i == 1:
            acts += slot(1, "z1")
            # r334 (w1 Room 1 nelze: the clause's `when` rows=no never came on rows, and a step whose every `when` clause is n/a cannot pass):
            # the rows set slot 1 = 1 too, at the first crystal-mob death (CRYSTAL_STEPS' first line, dire_maul.py:610, cond event_not_started;
            # w1 read `Instance data 1 = 1`), so CR1 is judged on both worlds
            chk.append(slot_is(1, 1, "z1", "CR1: the first death sorts the rooms, slot 1 = 1 (IN_PROGRESS) (`inst:457-458`, `inst:569-595` / the rows' crystal event on "
                                           "(1 = 1) at the first death, dire_maul.py:610; the rooms' own store is slots 16-20, D26)"))
        steps.append(Step("Room %d" % i, "Room %d: its four Mana Remnants die, the last by a GM hit; the crystal turns (CR1, CR2, IN4: the world stays up)" % i, acts, chk))
    # CR3: the force field and the vortex, read where One stands next to them
    f = gm_on() + [say(".go creature 84376", "FALLBACK, setup: to Immol'thar's spawn 84376, where the force field's grid is loaded (a read from afar answers nothing)"), w(5)]
    f += go_state(264399, "f1") + go_state(397151, "f2")
    steps.append(Step("Field", "All five rooms done: the force field 179503 and the vortex 179506 are open (CR3)", f, [
        E("GO State: 0", "chat", after="f1", within=3, mn=1, quote="CR3: the force field 179503 is open (state 0) once all five crystals are used (`inst:263-308` / generic 4295002 `rows:928-929`)"),
        E("GO State: 0", "chat", after="f2", within=3, mn=1, quote="CR3: the vortex 179506 is open (state 0) (`inst:263-308` / `rows:928-929`)")]))
    add("dim-crystals", "Immolthar", "Dire Maul: the five crystals -- the Mana Remnants, the rooms, the force field (IN4, CR1-CR3, CR7)", finish(setup, steps), 480,
        ["Measures W2 (at the first Mana Remnant), IN4 (the world stays up after a Mana Remnant's death), CR1-CR3, CR7. CR6 (Arcane Aberration) has no spawn "
         "and no summon trigger in the module or the rows: U. CR3's guardian yell (9364) is a zone yell, read in room 5's window; Immol'thar's selectable flag "
         "is dim-immolthar's IM1. Every kill is a hop to the Remnant's own guid and a gated `.die`, the last of "
         "each room a GM hit; CR4 is spawn geometry (U)."],
        trash="keep", trash_why=trash_keep("the five rooms hold only their own Mana Remnants, and Immol'thar's guardians stand 100+ yd off; the kills are the card's subject"))


# ================================================================ dim-immolthar (W2, IM1-IM3, IM5, IM7)
# r327 (both worlds: Immol'thar fights his summoners from 08:57:09, his Bite at a+5.4 and Trample at a+1.2 ran before One's pull): the nine
# Highborne Summoners 11466 of his hall lie 41.5-47 yd from his spawn (sql/base creature, z -33.06), outside r325's r 40: the clear takes r 51
IM_SUMMONERS = tuple(("Highborne Summoner %d" % g, (x, y, -33.06), 3) for g, x, y in (
    (1173325, -46.0, 856.3), (1173326, 2.53, 796.84), (1173327, -15.89, 851.2), (1173328, -16.32, 774.76), (1173329, -47.10, 770.14),
    (1173330, -72.97, 784.28), (1173331, -83.32, 812.62), (56952, -73.36, 842.46), (341531, 3.26, 828.26)))


def summoners_clear(tag):
    """The server's clear of the nine summoners, said 1 s after the free (free_immolthar's `then`). r334 design change (red three times, r325,
    r327, r334: i3 12:12:37 / i2 12:06:01 `0 creatures cleared (kept boss 0 grp 0 link 0 own 0 skip 1)`, then i2 12:06:25.771 `attack start by
    11496 on 11466` and a kill every 1.5-4 s to 12:06:45.141, his first attack on One at 12:06:45.207): before the free a summoner is faction
    1355 (faction_template: no hostile mask, so `.trace clear` takes none) and NOT_SELECTABLE; the free makes them faction 100 (hostile to
    players) and sends them at him (`inst:263-308` SetFactionTemplateId(100), AttackStart / FREE_GUARDIAN dire_maul.py:599-602). The clear now comes
    after the free, before they reach him; its reply must count some (a `| 0 creatures cleared` is nelze), and no summoner fight may be seen
    after it."""
    a, c = SC.clear_area(K, SPOT[84376], 51, tag, "Immol'thar's Highborne Summoners 11466, hostile since the free (freed, he fights them: the pull would not be One's)",
                         must=IM_SUMMONERS)
    c.append(F("| 0 creatures cleared", "chat", after="cl" + tag, before="cl" + tag + "e", premise=True,
               quote="the clear took the summoners (faction 100 since the free); a clear that took none leaves him their fight (r325-r334)"))
    return a, c


def no_summoner_fight(tag, end):
    return F("attack start by 11496 on 11466", after="cl" + tag, before=end, premise=True,
             any_=["attack start by 11466 on 11496", "target 11496 -> 11466"],
             quote="after the clear Immol'thar fights no Highborne Summoner (his timers would run before One's pull: r327 / r334); otherwise the pull cannot be judged")


def card_immolthar():
    n = NAME[11496]
    SPOT[W2_REM] = REM[W2_REM]
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to the first room's Mana Remnant, the world proof (W2 at the Mana Remnant: "
                     "Immol'thar is not selectable yet)", W2_REM, 11483, w2_name="Mana Remnant", classes=[CPP[11483]])
    a0, c0 = hop_to(84376, "Immol'thar's spawn 84376", "im", "Immol'thar")
    ns = gm_on() + a0 + [lua("ClearTarget() return 'clear'", "a fresh pick"), pick(n, every=0.5, mx=16), w(1),
          lua("return 'canattack=' .. (UnitCanAttack('player', 'target') and 'yes' or 'no')", "IM1: before the crystals are done he is not selectable"),
          mark("c1"), w(0.5), mark("c1e")]
    s1 = Step("NotSelectable", "Before the crystals are done a player cannot attack Immol'thar (IM1)", ns, c0 + [
        E("canattack=no", "lua", after="c1", before="c1e", mn=0, mx=1,
          quote="IM1: UnitCanAttack is false before type 1 DONE (`inst:214-218` / 1149660 cond 349003 `rows:405`); read on the pick, a client-side flag that may need a refresh: recorded")])
    a1, c1 = hop_to(84376, "Immol'thar's spawn 84376 again", "im2", "Immol'thar", live=True, d_max=45)
    # r325 (i3 06:41:52 `attack start by 11496 on 11466`): freed, Immol'thar fights his own Highborne Summoners 11466 in the hall, so the pull's
    # anchor and the IM2 / IM5 windows ran on that fight. The server's clear round his spawn takes them 1 s after the free (r334, summoners_clear;
    # he is one spawn: kept as a boss); d 33.8 / 27.5 (r325): the freed boss walks between the two `.gps` reads.
    hc, hcc = summoners_clear("ih")
    fa, fc = free_immolthar(then=hc)
    fr = Step("Free", "The crystal event is made DONE (C++: the slot set; rows: the five crystal slots lit and a Mana Remnant's death): Immol'thar is free, "
              "his Highborne Summoners cleared as they turn on him",
              fa + slot(1, "z1") + gm_on() + a1 + [w(2), mark("ihx")],
              fc + hcc + c1 + [no_summoner_fight("ih", "ihx"),
                               slot_is(1, 3, "z1", "premise: slot 1 reads DONE (`inst:263-308` / `rows:929`); otherwise Immol'thar is not fightable")])
    # review r324: the freedom is the slot premise and the live hop's own pick (hop_to live: a pick of a unit with UNIT_FLAG_NOT_SELECTABLE
    # fails, so the same-level premise holds only on a selectable Immol'thar). A GM-off UnitCanAttack read here stood One beside him as a
    # player: he aggroed before the pull's mark and the pull's `attack start` wait had nothing left to see (the yell 9364 is out of One's range).
    fr.checks[-1]["premise"] = True
    IMA = "attack start by 11496 on player"  # r325: the windows run from his attack on One, never on a summoner (i3 06:41:52)
    w1 = [Wn("IM2", 11496, 16128, 1.5, 4.5, "Infected Bite 16128 at 2-4 s (`im:59-60`, `im:100-104` / 1149610 / 1149611 `rows:367-368`)", al=IMA),
          Wn("IM2", 11496, 5568, 4.5, 9.5, "Trample 5568 at 5-9 s", al=IMA),
          E("seen 14396", after="a", before="pe", mn=1, per_unit=True,
            quote="IM3: an Eye of Immol'thar 14396 at 7-12 s on his victim (`im:106-118` / 1149612 `rows:369`)"),
          E("i4 drop=yes", "lua", after="i4", before="i4v", mn=1,
            quote="IM4: at 10-14 s his random target (One, alone on the list) is ported in front of him and its threat wiped: One's threat at a+15.5 is "
                  "below the one at a+9 (`im:120-132` modifyThreatPercent -100 / 1149613 -> 1149650 command 39 `rows:370`)")]
    s2 = pull_at("", n, 11496, 58, w1, "Immol'thar is pulled as a player and fights One 58 s: Infected Bite, Trample, the eye, the port and threat wipe, "
                 "Enrage at 50 s (IM2-IM5)", trash=None, heal_at=(20, 30, 40, 50),
                 mids=[(9, [pick_alive(n, every=0.5, mx=8)] + threat_read("i4", 1)), (15.5, [pick_alive(n, every=0.5, mx=8)] + threat_read("i4b", 2) + threat_drop("i4"))])
    s2.checks.append(Wa("IM5", 11496, "11496", 8269, 49, 52, "Enrage 8269 at 50 s (`im:134-138` / 1149614 `rows:371`)", al=IMA))
    en = esc("Eye of Immol'thar")
    eye = [mark("ev0"), lua("ClearTarget() TargetByName('%s', true) return 'eye=' .. ((UnitName('target') == '%s' "
                            "and not UnitIsDead('target')) and 'yes' or 'no')" % (en, en), "a living eye in sight before the evade (a window cannot reach back into Pull)"), w(0.5)]
    # r336 design change (IM6 red every round, both modes: i3 evade 13:11:51.322, all three eyes `gone 14396` 13:11:58.301; i2 13:16:00.417 ->
    # 13:16:07.440): RemoveGuardians (`im:67-72`, `rows:372` 1149615 command 56) clears only the unit's m_guardianPets (Unit.cpp:5622-5633,
    # `GetMap()->GetPet`), and the eyes are TempSummons, not guardian pets: `im:108-113` SummonCreature(14396, .., TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT,
    # 5000) / 1149612 command 10 14396 5000 ms `rows:369` (dire_maul.py:270-271, :283-284). So on both modes the call does nothing to them,
    # and they go by their own 5 s out-of-combat despawn once the evade drops One (a GM) from their fight: `gone 14396` in e+3..e+12 (+7.0 s on
    # both in r336). The 3 s lower edge is a forbid in e..e+3: a removal at once (a changed RemoveGuardians) is a red too.
    evade = [mark("e"), say(".gm on", "FALLBACK: a GM-mode player is no target: the unit evades"), w(13), mark("ee")]
    ev = Step("Evade", "One turns GM: Immol'thar evades; his eyes go by their own 5 s out-of-combat despawn, 3-12 s after the evade (IM6)", eye + evade, [
        E("eye=yes", "lua", after="ev0", before="e", mn=1, premise=True, quote="a living eye is there before the evade; otherwise its despawn cannot be judged"),
        F("gone 14396", after="e", within=3,
          quote="IM6: no eye is gone in the first 3 s after the evade: RemoveGuardians (`im:67-72` / 1149615 command 56 `rows:372`) removes no TempSummon, "
                "on both modes (Unit.cpp:5622-5633 clears only m_guardianPets)"),
        E("gone 14396", after="e", within=12, mn=1,
          quote="IM6: the eyes despawn 5 s out of combat, e+3..e+12 (`im:108-113` TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT 5000 / 1149612 command 10 14396 "
                "5000 ms `rows:369`); the evade's RemoveGuardians (`im:67-72` / 1149615 command 56 `rows:372`) clears only guardian pets "
                "(Unit.cpp:5622-5633), never these TempSummons: the same on both modes")])
    k = out_at("", n, 11496, "Immol'thar dies to a gated GM kill: slot 2 DONE, Tortheldrin's yell (IM7)", checks=[
        E("hp- 11496 0/", after="d", before="de", mn=1, quote="IM7: his death (`im:50-54`)"),
        E("Who dares disrupt the sanctity of Eldre", "chat", after="d", before="de", mn=1, mx=1,
          quote="IM7: Tortheldrin yells 9407 (a yell, ListenRange.Yell 300 yd; he stands 253 yd from Immol'thar) (`inst:178-181`, `inst:311-327` / 1149661 `rows:620`)")])
    k.actions += slot(2, "z2")
    k.checks.append(slot_is(2, 3, "z2", "IM7: slot 2 = 3 (DONE) after his death (`im:50-54`, `inst:311-327` / 1149616 / 1149661 `rows:373`, `rows:406`)"))
    add("dim-immolthar", "Immolthar", "Dire Maul: Immol'thar -- not selectable, the casts, the eye, the port, the evade, the death (IM1-IM7)",
        finish(setup, [s1, fr, s2, ev, k]), 420,
        ["Measures W2 (at the first room's Mana Remnant: Immol'thar is not selectable before the crystals), IM1-IM7. The crystals' DONE is the shortest "
         "legal way on each world (free_immolthar): C++ `.debug instancedata 1 3`, rows the five crystal slots lit and one Remnant's death (a slot set alone "
         "frees nothing on rows). IM4: One is alone on his threat list, so the random target is One; the threat read is `.list threat` before and after. "
         "IM6: the eyes go by their own 5 s out-of-combat despawn (TempSummons; the evade's RemoveGuardians clears only guardian pets, dead code for "
         "them on both modes, r336), read e+3..e+12; his own 5 s no-target reset stays U (D5). IM7's yell 9407 is a yell from Tortheldrin, 253 yd off, inside the 300 yd yell range."],
        trash="keep", trash_why=trash_keep("his eyes are his own guardians (IM3, IM6) and fight with him; his Highborne Summoners 11466 are cleared in Free (r325)"))


# ================================================================ dim-tortheldrin (W2, TO1-TO3)
def card_tortheldrin():
    n = NAME[11486]
    SPOT[W2_REM] = REM[W2_REM]
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to the first room's Mana Remnant, the world proof (W2 at the "
                     "Mana Remnant: the Prince is not selectable before Immol'thar dies)", W2_REM, 11483, w2_name="Mana Remnant", classes=[CPP[11483]])
    # r327 (w1 Wake NELZE, the same-level read d 23.3 dz 3.1: freed, he walked into his summoners' fight): the summoners cleared, as in
    # dim-immolthar; r334: 1 s after the free (summoners_clear: before it they are not hostile and the clear takes none)
    hc, hcc = summoners_clear("ih")
    fa, fc = free_immolthar(then=hc)
    fc = fc + hcc
    a1, c1 = hop_to(84376, "Immol'thar's spawn 84376", "im", "Immol'thar", live=True, d_max=45)  # r325 i2: d 25.3, the freed boss walks
    ka = kill_named("Immol'thar", 11496, 3, die=True, once=True)
    cl, cc = SC.clear_area(K, SPOT[56951], 30, "z", CLEAR_WHY)
    a2, c2 = hop_to(56951, "the Prince's spawn 56951", "to", n)
    wake = Step("Wake", "Immol'thar is freed and dies to a gated GM kill (the shortest legal way on both worlds: the Prince wakes at his death, "
                "`inst:311-327` / 1149661 -> 4295004 `rows:620`, `rows:930-931`); the clear round the Prince and one hop to him (TO1)",
                fa + gm_on() + a1 + [mark("dk")] + ka + [mark("dke")] + cl + a2 + [w(3), lua("ClearTarget() return 'clear'", "a fresh pick"),
                                                                       pick(n, every=0.5, mx=10), w(0.5), mark("in2"),
                                                                       say(".list auras", "FALLBACK, a GM read: the Prince's auras as the server holds them (TO1)"),
                                                                       w(2), mark("in2e")],
                fc + c1 + [E("hp- 11496 0/", after="dk", before="dke", mn=1, premise=True, quote="Immol'thar died to the gated GM kill; otherwise the Prince sleeps")] + cc + c2 + [
                    E("id: 8876 ", "chat", after="in2", before="in2e", mn=1,
                      quote="TO1: Thrash 8876 on himself at reset / as he wakes (`inst:1745-1746` / 1148661 / 1148662 `rows:472-473`); read by `.list auras` "
                            "since r325: a passive aura put on before One is near never reaches the wire (rows red, no `aura+ 11486 8876`)")])
    w1 = [Wn("TO2", 11486, 22995, 0, 3.5, "Summon 22995 on his victim at 0-3 s (`inst:1742`, `inst:1755-1761` / 1148663 `rows:474`)"),
          Wn("TO3", 11486, 15589, 13.5, 22.5, "Whirlwind 15589 at 14-22 s with a melee within 7 yd (`inst:1764-1784` / 1148664 cond 429091 `rows:475`)"),
          Wn("TO4", 11486, 22920, 14.5, 20.5, "Arcane Blast 22920 at 15-20 s (`inst:1787-1796` / 1148665 `rows:476`)"),
          E("t4 drop=yes", "lua", after="t4", before="t4v", mn=1,
            quote="TO4: after Arcane Blast every threat is reset: One's threat, read every 1.5 s from a+13, falls between two reads (it only grows "
                  "while One swings) (`inst:1787-1796` DoResetThreat on CAST_OK / 1148665 command 29 -100 `rows:728`)")]
    # r334 (i2 TO4 red: Arcane Blast at 12:07:20.392 = a+19.4, One's threat 37.6 at a+13 and 38.4 at a+22.7): the reset came (without it the
    # threat at a+22.7 is about 200: One's 363 damage at the a+13 rate), but One's swings after it (48 at 12:07:21.945) outgrew the a+13 read,
    # which was low (the Summon at a+0.4 stopped One's swing to a+9.8). Two fixed reads compare unequal stretches of swings; the poll compares
    # each read with the one 1.5 s before, so the drop shows whatever One's swings did before the blast.
    tp = [lua(THREAT_ARM, "the `.list threat` reply is read into trtTV (a value a player)"),
          lua("trtTP = nil trtTD = nil return 'poll armed'", "the poll's last read and its drop, cleared"), mark("t4"),
          until("local v = trtTV and trtTV['One'] if v then if trtTP and v < trtTP then trtTD = trtTP .. ' -> ' .. v return true end trtTP = v end return false",
                every=1.5, mx=8, sayc=".list threat",
                c="FALLBACK, a GM read: One's threat on the Prince every 1.5 s until a read is below the one before (the reset)"),
          lua("return 't4 drop=' .. (trtTD and ('yes ' .. trtTD) or ('no last=' .. tostring(trtTP)))", "TO4: the poll's verdict"), mark("t4v")]
    s1 = pull_at("", n, 11486, 26, w1, "Prince Tortheldrin is pulled as a player and fights One 26 s: Summon, Whirlwind, Arcane Blast and the threat reset "
                 "(TO2-TO4)", trash=None, heal_at=(8, 23),
                 # r325 (C++ TO3 red): the heal's self-pick ended the melee hold at a+8 and a+17, so no attacker stood within 7 yd for the
                 # Whirlwind's rule (`inst:1764-1784`); the mids take the Prince back with the hold (rejoin), the second heal comes after the
                 # poll (the hold set at a+9 stays on: the poll only selects, faces and reads; it ends before the pull's end)
                 mids=[(9, rejoin(n)), (13, refocus(n) + tp), (25.5, [MELEE_OFF])])
    # r325 design change (TO5 red on r322-r324 and r325): Mago never cast at the Prince on either world, so the Counterspell on a casting mana
    # user is not judgeable by this card: TO5 is an E row (SHEET), no clause; Mago leaves the card.
    k = out_at("", n, 11486, "The Prince dies to a gated GM kill", checks=[E("hp- 11486 0/", after="d", before="de", mn=1, quote="the Prince's death (the card's end)")])
    add("dim-tortheldrin", "_dungeon", "Dire Maul: Prince Tortheldrin -- Thrash, Summon, Whirlwind, Arcane Blast (TO1-TO4)",
        finish(setup, [wake, s1, k]), 330,
        ["Measures W2 (at the first room's Mana Remnant: the Prince is not selectable before he wakes), TO1-TO4. The way to him is the chain itself: "
         "Immol'thar freed (free_immolthar) and killed by a gated `.die`; `.debug instancedata 2 3` is not used, it wakes nobody on rows (cond 3704 is read "
         "only at his spawn). TO4: One is alone on his list; the reset is read as a fall in One's threat, polled every 1.5 s from a+13 (`.list threat`). TO5 (Counterspell on a "
         "casting mana user) is an E row since r325: the bot Mage never cast at the Prince on either world. TO6 a reload (U)."],
        trash_why=CLEAR_WHY)


# ================================================================ dim-west-trash (W2, KA1, RM1)
def card_west_trash():
    n = NAME[11487]
    SPOT[352913] = (64.1088, 850.66, -24.5796)
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to Magister Kalendris, the world proof (W2 at Kalendris)", 56803, 11487,
                     clear=(30, CLEAR_WHY))
    w1 = [Wn("KA1", 11487, 17287, 0, 3, "Mind Blast 17287 at once (timer 0) (`inst:2306-2385` / 1148760-1148768 `rows:481-489`); green on C++ after fix/dm2 4a47520ac (D18)"),
          Wn("KA1", 11487, 17146, 4.5, 12.5, "Shadow Word: Pain 17146 at 5-10 s (a cast in progress may delay it)"),
          Wn("KA1", 11487, 22919, 9.5, 23, "Mind Flay 22919 at 10-20 s (a cast in progress may delay it)")]
    # r325 design change (red twice: r322-r324 and r325, w1 06:33:39.641 / i2 06:43:32.142 `could not execute attack`): Two is beyond the bot's
    # ReactDistance 150 and never joins, so Dominate Mind on a player not his victim cannot be judged: KA2 is an E row (SHEET), no clause.
    s1 = pull_at("", n, 11487, 26, w1, "Kalendris is pulled as a player and fights One 26 s: his shadow spells (KA1)",
                 trash=None, heal_at=(8, 16, 24))
    s1b = push_step(n, 11487, 45, 1, [Hs(1, "aura+ 11487 22917", "KA1: under 50 % Shadowform 22917 (`inst:2306-2385` SPELL_SHADOWFORM / 1148768 `rows:489`)")],
                    "A GM push takes Kalendris to 45 %: Shadowform (KA1)", "Shadowform", wait=3)
    k = out_at("", n, 11487, "Kalendris dies to a gated GM kill", checks=[E("hp- 11487 0/", after="d", before="de", mn=1, quote="Kalendris's death (this part's end)")])
    # r325: d 185 / 219 from its spawn: the Monstrosity wanders; the live read (the pick, then `.gps`) takes its place where it is
    a, c = hop_to(352913, "a Residual Monstrosity 352913 where it walks", "rm", "Residual Monstrosity", live=True, d_max=30)
    m = a + list(GM_OFF) + [mark("m0")] + kill_named("Residual Monstrosity", 11484, 3, die=True, once=True) + [mark("m0e")]
    mon = Step("Monstrosity", "A Residual Monstrosity dies to a gated GM kill: it summons Manabursts (RM1)", gm_on() + m, c + [
        E("hp- 11484 0/", after="m0", before="m0e", mn=1, premise=True, quote="the gated GM kill landed on the Monstrosity; otherwise cannot judge"),
        E("seen 14397", after="m0", before="m0e", mn=4, per_unit=True,
          quote="RM1: its death summons 4 Mana Bursts 14397 (Summon Manabursts 22939, triggered from the corpse: effect 41, 3 + 1d1; "
                "`inst:757-841` / 1148462 `rows:632`); a triggered 22939 sends no SMSG_SPELL_START (SpellVisual 0, `Spell.cpp:7937-7941`), "
                "so the summons are the read (r334 i1 and i3: `spell_fail 22939 19`, the dead caster; C++ fork af1269a23, rows dim-rows-4)")])
    add("dim-west-trash", "_dungeon", "Dire Maul: Magister Kalendris and a Residual Monstrosity (KA1, RM1)", finish(setup, [s1, s1b, k, mon]), 280,
        ["Measures W2 (at Kalendris), KA1, RM1. The casts are read on the wire by id and caster (`start <id> by 11487`; the ids are the module's "
         "`inst:2272-2284`, the same in 1148760-1148768). Dominate Mind on a second player is KA2, an E row: the bot Two never joined (r322-r325)."],
        trash_why=CLEAR_WHY)


# ================================================================ dim-ritual (IN2 rows, IN4, DR1, DR4, DR5, JE1)
PEDESTAL = (-38.94, 812.86, -29.53)


def card_ritual():
    """Review: the old card read the objects at r1+135 and the waves at r1+140..260, but with no node ever mended the ritual fails by r1+112..147
    on both worlds (three breaks: the first 15-30 s into the waves, `dr:84` / 4295067-4295069, then 35-45 s each, `dr:661-664` / 36, 40 or
    44 s `rows:1015-1070`; fewer than two nodes up fails it, `dr:622-634` / 4295026). The card now reads in that order: the start, the ring
    at its spawn, the objects, the first break, a player's mend round, then nobody mends and the ritual fails (DR6)."""
    SPOT[W2_REM] = REM[W2_REM]
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to the first room's Mana Remnant, the world proof (W2 at the Mana Remnant: Immol'thar "
                     "beside the pedestal is not selectable)", W2_REM, 11483, w2_name="Mana Remnant", classes=[CPP[11483]])
    s0 = gm_on() + [mark("r0"), say(".go xyz -36 812.9 -29.53 429", "FALLBACK, setup: 3 yd off the pedestal 99895 (the start is a cast at the pedestal, the walk is not the subject)"), w(3)] + list(GM_OFF) + [
        say(".cast 23136 triggered", "FALLBACK, setup: the ritual's start spell at the pedestal (event 8420), as the quest item casts it"), w(0.5), stamp("trtR"), w(2.5), mark("r1"), w(4)]
    s0 += [say(".cast 23136 triggered", "FALLBACK, a second start while the ritual runs: refused (DR1)"), w(4), mark("r2")]
    s0 += slot_rows(21, "z21")
    start = Step("Start", "The ritual is started at the pedestal: J'eevee yells once, a second start is refused, the world stays up (DR1, JE1, IN4, IN2)", s0, [
        E("Ah freedom!", "chat", after="r0", before="r2", mn=1, mx=1, quote="DR1 / JE1: J'eevee's first yell once, the second start does not repeat it (`dr:120-145`, `dr:748-756`, `je:60-123` / event_scripts 8420 `rows:1345-1351`, 1450060 `rows:517`)"),
        E("Instance data 21 = 1", "chat", after="z21", before="z21e", mn=1, when=[ROWS_ONLY], when_log="lua",
          quote="IN2 / DR1: on rows slot 21 reads 1 while the ritual runs (`rows:1345-1351`); never read on a C++ world (it aborts there, `inst:527`)"),
        # r345 (dim-ritual i2-20261109-063106/..-065938, nelze 2: the judge's "no `when` came true" in Start and Fail, their only guarded clause was rows=yes slot 21,
        # which a C++ world cannot read, `inst:527`; the dim-tribute twin pattern of d96ce3c37): the C++ twin reads what slot 21 stands for, the ritual running, as the
        # first yell once and none from the refused second start (`dr:120-145`, `dr:748-756`), guarded `rows=no`; its window runs to z21e, where the mode read stands
        E("Ah freedom!", "chat", after="r0", before="z21e", mn=1, mx=1, when=[CPP_ONLY], when_log="lua",
          quote="IN2 / DR1 on C++ (the twin of the rows' slot 21 = 1; the C++ state is the pedestal's own eventPhase, no slot): J'eevee's first yell once, the second start refused "
                "(`dr:134-154` EventStart: `dr:136-137` refuses a start unless eventPhase is 0, eventPhase = 1 `dr:143`, ShoutFreedom `dr:148`; event 8420 `dr:750-757`); "
                "the window runs to z21e so the mode read at z21 lies inside it")])
    ring = [lua("trtGX = nil return 'gps cleared'", "a fresh `.gps` read below"), mark("g0"),
            until("ClearTarget() TargetByName('Xorothian Imp', true) return UnitName('target') == 'Xorothian Imp'", every=0.5, mx=110,
                  c="the first imp in sight: the ring comes 27 s after the start (`dr:265-318` phase 2 / 4295030 delay 27 `rows:1158`)"),
            say(".gps", "FALLBACK, a GM read: the imp's place as it appears (DR5)"), until("return trtGX ~= nil", every=0.25, mx=40), w(0.3),
            lua("if not trtGX then return 'ring noread' end local d = math.sqrt((trtGX + 38.94) ^ 2 + (trtGY - 812.86) ^ 2) "
                "return 'ring=' .. ((d >= 50 and d <= 70) and 'ok' or 'off') .. ' d=' .. math.floor(d)", "DR5: the imp's distance from the pedestal"),
            mark("g0e")]
    waves = Step("Ring", "The first wave comes: imps 14482 in a ring 63 yd from the pedestal, read as the first one appears (DR4, DR5)", ring, [
        E("seen 14482", after="g0", before="g0e", mn=5, per_unit=True, quote="DR4: the first wave's imps 14482, 18 in the ring (`dr:425-458` / generic 4295030 `rows:1158-1175`)"),
        E("ring=ok", "lua", after="g0", before="g0e", mn=1,
          quote="DR5: the first ring is 63 yd from the pedestal (`dr:438-441`, DM2 item 9; a true ring `rows:29`); green on C++ after fix/dm2 4a47520ac (D20); "
                "the read allows 50-70 yd: the imp runs to the pedestal from its spawn and the read lags its sight by up to 1.5 s")])
    g = [hold_until("trtR", 29)]
    for gid in (99787, 99786, 99785):
        g += go_state(gid, "o%d" % gid)
    g += [mark("oe")]
    obj = Step("Objects", "J'eevee has set the bell 99787, the wheel 99786 and the candle 99785, all three up (JE1)", g, [
        E("Object is spawned.", "chat", after="o%d" % gid, within=4, mn=1,
          quote="JE1: the ritual object guid %d is spawned (`dr:265-318` at 9 / 14 / 20 s, `je:60-123` / 4295029 `rows:1119-1121`)" % gid) for gid in (99787, 99786, 99785)])
    brk = Step("Break", "A node breaks on its own 15-30 s into the waves (DR3)", [mark("b0"), hold_until("trtR", 62), mark("m1")], [
        E("go~ 179674 state 0 -> 1", after="b0", before="m1", mn=1, any_=["go~ 179672 state 0 -> 1", "go~ 179673 state 0 -> 1"],
          quote="DR3: the first node breaks 15-30 s after the waves begin (`dr:84` nodeTimer urand(15000, 30000), `dr:661-668` READY / 4295067-4295069 "
                "16, 22 or 29 s `rows:1080-1082`, `rows:976`, `rows:989`, `rows:1002`; the SHEET's 35-45 s is the later breaks' pace)")])
    # review r324 (DR2 out): the mend round aborted at its first use, `nothing to do: no service on gameobject 99787` (r322 01:37:50 UTC): a node that
    # is up has no use, and which node breaks is chance (`dr:84`, `dr:661-668` / 4295067-4295069). A card cannot branch on the broken one and a
    # click on an up node stops the run, so DR2 is E (chance) in the SHEET; the step keeps DR4's second wave.
    mend = [mark("md0"), hold_until("trtR", 105, every=0.5), mark("md1")]
    md = Step("Wave2", "Nobody mends yet: the second wave brings a Dread Guard (DR4)", mend, [
        E("seen 14483", after="md0", before="md1", mn=1,
          quote="DR4: the second wave, 60 s after the ring (about 87 s after the start), brings a Dread Guard 14483 (`dr:461-468` / generic 4295030 `rows:1176-1215`); held to 105 s")])
    fail = gm_on() + [say(".go xyz -36 812.9 -29.53 429", "FALLBACK: back beside the pedestal as a GM (the waves leave him be); nobody mends from here"), w(2),
                      hold_until("trtR", 205), mark("f0")]
    for gid in (99787, 99786, 99785):
        fail += go_state(gid, "x%d" % gid)
    fail += slot_rows(21, "z21b")
    fl = Step("Fail", "Nobody mends: the nodes break until fewer than two are up, the ritual fails and its objects go (DR6)", fail, [
        F("Object is spawned.", "chat", after="x%d" % gid, within=4,
          quote="DR6: after the fail the node guid %d is gone (`dr:213-260` EventEndedFail / 4295026 `rows:1106-1108`)" % gid) for gid in (99787, 99786, 99785)] + [
        E("Instance data 21 = 0", "chat", after="z21b", before="z21be", mn=1, when=[ROWS_ONLY], when_log="lua",
          quote="DR6: on rows the fail sets slot 21 = 0 (`rows:1095`); never read on a C++ world"),
        # r345 (dim-ritual i2-20261109-063106/..-065938, nelze 2): the C++ twin of slot 21 = 0, the ritual ended: the node 99787 is gone (`dr:213-260` EventEndedFail),
        # guarded `rows=no`; the window runs x99787..z21be, over all three node reads and the mode read
        F("Object is spawned.", "chat", after="x99787", before="z21be", when=[CPP_ONLY], when_log="lua",
          quote="DR6 on C++ (the twin of the rows' slot 21 = 0): the ritual is back at nothing, none of the three nodes 99787/99786/99785 is spawned "
                "(`dr:213-263` EventEndedFail: eventPhase = 0 `dr:215`, nodes despawned `dr:238-245`, reset `dr:262`; fail on fewer than two nodes `dr:633-636`); "
                "the window runs to z21be so the mode read at z21b lies inside it")])
    add("dim-ritual", "_events", "Dire Maul: the Dreadsteed ritual -- the start, J'eevee, the ring, the objects, a break, the second wave, the fail (IN2, IN4, DR1, DR3-DR6, JE1)",
        finish(setup, [start, waves, obj, brk, md, fl]), 480,
        ["Measures W2 (at the first room's Mana Remnant: Immol'thar beside the pedestal is not selectable), IN2 (rows only), IN4 (C++: the world stays up after "
         "the start), DR1, DR3-DR6, JE1 (the first yell and the three objects). The ritual's own clock runs the card: the ring at 27 s, the first break 15-30 s later, "
         "the second wave, then the breaks go on unmended until the fail (by about 147 s after the start on either world). DR2 (a player's mend) is E: which "
         "node breaks is chance, a use of an up node stops the run (no service) and a card cannot branch on the broken one (r322). DR10 (whose aura) is E: the receiver differs by design (D19) and alone "
         "One is both. b296j stays the J'eevee-without-the-module card (D1-D4)."],
        trash="keep", trash_why=trash_keep("the ritual's own waves are the subject; the pedestal stands in Immol'thar's hall, whose guardians are kept"))


def summon(entry, mk, name):
    return [mark(mk), say(".npc summon %d" % entry, "FALLBACK, setup: %s %d has no spawn in the base (SHEET 1.1) and is summoned at One's feet with GM on" % (name, entry)), w(3)]


# ================================================================ dim-ritual-second (DR8, DR9; DR7 not carried)
def card_ritual_second():
    SPOT[W2_REM] = REM[W2_REM]
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to the first room's Mana Remnant, the world proof (W2 at the Mana Remnant: Immol'thar "
                     "is not selectable)", W2_REM, 11483, w2_name="Mana Remnant", classes=[CPP[11483]])
    s1a = [say(".go xyz -36 812.9 -29.53 429", "FALLBACK, setup: beside the pedestal 99895, where the second part plays (the hall's guardians stand 100+ yd off)"), w(3)] +         summon(14506, "n1", "Lord Hel'nurath")
    hn = "Lord Hel'nurath"
    # review: 1 s windows left no room for a cast that waits on another (a refused cast keeps its timer, `dr:876-903`); SW:P at 28 s was missing.
    w1 = [Wn("DR9", 14506, 23224, 15.5, 19, "Veil of Shadow 23224 at 16 s (`dr:865-903` / 1450661 `rows:512`)"),
          Wn("DR9", 14506, 18670, 19.5, 23, "Knock Away 18670 at 20 s (1450663 `rows:514`)"),
          Wn("DR9", 14506, 20989, 20.5, 25, "Sleep 20989 at 21 s on a random player (1450662 `rows:513`)"),
          Wn("DR9", 14506, 17146, 27.5, 32, "Shadow Word: Pain 17146 at 28 s (`dr:848`, `dr:878-882` / 1450660 `rows:511`)")]
    p1 = pull_at("", hn, 14506, 33, w1, "Lord Hel'nurath is pulled as a player and fights One 33 s: Veil of Shadow, Knock Away, Sleep, Shadow Word: Pain (DR9)",
                 trash=None, heal_at=(8, 16, 24))
    p1.actions = gm_on() + s1a + p1.actions
    p1.checks.insert(0, E("seen 14506", after="n1", within=8, mn=1, premise=True, quote="the summon brought Lord Hel'nurath 14506; otherwise cannot judge"))
    k1 = out_at("", hn, 14506, "Lord Hel'nurath dies to a gated GM kill", checks=[E("hp- 14506 0/", after="d", before="de", mn=1, quote="Hel'nurath's death")], hold=2)
    s2a = summon(14502, "n2", "Xorothian Dreadsteed")
    w2 = [Wn("DR8", 14502, 16636, 7.5, 10, "Berserker Charge 16636 at 8 s (`dr:916-966` / 1450260 `rows:515`)", since="n2", al=att(14502), anc=14502),
          # r322-r324: the steed attacks on spawn, at the `.gm off` before p2 (02:41:05.809), so the anchor is read since the summon n2 (the same step)
          # r345 (dim-ritual-second, the reviewer 2026-11-09): recorded, not asserted: 0x `start 22713` in 4 runs on both modes (r325 i3 / i2, r327 i1 ...), not mana
          # (22713 manaCost 0 in `sql/base` spell_template), cause unread (`dr:931-953`, 10 s timer); backlog. min 0, max 1: neither mode casts it, parity holds
          Wn("DR8", 14502, 22713, 9.5, 12.5, "Flame Buffet 22713 at 10 s (`dr:916-966` / 1450261 `rows:516`); recorded, not asserted: 0x in 4 runs on both modes "
             "(r325 i3/i2, r327 i1 ...), not mana (cost 0), cause unread; backlog (the reviewer 2026-11-09)", since="n2", mn=0, mx=1)]
    dsn = "Xorothian Dreadsteed"
    p2 = pull_at("2", dsn, 14502, 14, w2, "The Xorothian Dreadsteed is pulled as a player and fights One 14 s: Berserker Charge, Flame Buffet (DR8)", trash=None, heal_at=(6,))
    p2.actions = gm_on() + s2a + p2.actions
    p2.checks.insert(0, E("seen 14502", after="n2", within=8, mn=1, premise=True, quote="the summon brought the Xorothian Dreadsteed 14502; otherwise cannot judge"))
    k2 = out_at("2", dsn, 14502, "The Dreadsteed dies to a gated GM kill", checks=[E("hp- 14502 0/", after="d2", before="de2", mn=1, quote="the Dreadsteed's death")], hold=2)
    add("dim-ritual-second", "_events", "Dire Maul: the Dreadsteed ritual, second part -- Lord Hel'nurath and the Xorothian Dreadsteed (DR8, DR9)",
        finish(setup, [p1, k1, p2, k2]), 300,
        ["Measures W2 (at the first room's Mana Remnant), DR8, DR9. DR7 is E: event 8428 comes from spell 23152 (Summon Xorothian Dreadsteed) and the C++ "
         "acts on it only in pedestal phase 3 (`dr:156-158`), which only the whole nine-glyph run with every node mended reaches (DR11's class). The two "
         "units are summoned (`.npc summon`, said), the shortest legal way to their own casts. Their spells are `dr:847-853`."],
        trash="keep", trash_why=trash_keep("the card summons its two units at One's feet in Immol'thar's hall; the hall's guardians are 100+ yd away and not in the windows"))


# ================================================================ dim-guards (W2, GD1-GD5)
GUARDS = [(198729, "Mol'dar", "What have you got for me!", 22818, "Moxie"), (84379, "Fengus", "big dog of Gordok", 22817, "Ferocity"),
          (84378, "Slip'kik", "real brainiac", 22820, "Savvy")]


def card_guards():
    acts, chk = head()
    acts += [lua(LUA_DM, "the card's gossip helpers (a pick by label)")]
    a, c = stage_and_in("a new instance")
    acts += a
    chk += c
    a2, c2 = SC.at_subject(K, ".go creature 198729", "FALLBACK, setup: Guard Mol'dar's live spot (a random walker; no shut door on the route)", "gm",
                           read_target=[lua("ClearTarget() return 'clear'", "a fresh pick"), pick("Guard Mol'dar", every=0.5, mx=20)], what="Guard Mol'dar")
    acts += a2
    chk += c2
    acts += lab_proof("Guard Mol'dar") + [MODE, w(0.5)] + learn_slam()
    chk += w2_sv([CPP[14326]], "Guard Mol'dar")
    setup = setup_step("Setup: a new Dire Maul instance, a hop to Guard Mol'dar's live spot with the same-level read, the world proof (W2 at Mol'dar)", acts, chk)
    steps = []
    # r325 design change (GD1 red twice: r322-r324 and r325, the click `Acted("Attack")` at w1 05:31:50 / 05:32:08 / 05:32:26 UTC, `m1 opt=0`): the
    # guards are hostile to a player until the King is dead; King of the Gordok 22799 (aura 139 FORCE_REACTION, faction 829 friendly, Spell.dbc) is
    # what the tribute gives, so it is put on One for the menus (the shortest legal way to a guard who talks) and taken off before the pull.
    for i, (gid, nm, label, aura, an) in enumerate(GUARDS, 1):
        kg = [SELF_PICK, w(0.5), say(".aura 22799", "FALLBACK, setup: King of the Gordok on One (faction 829 friendly), as after the tribute"), w(1)] if i == 1 else []
        acts = gm_on() + kg + [say(".go creature %d" % gid, "FALLBACK, setup: Guard %s's live spot (a walker)" % nm), w(2)] + gossip(gid, label, "m%d" % i, hop=gid) + [w(3), mark("m%dx" % i)]
        steps.append(Step("Menu %d" % i, "Guard %s's menu: the pick gives %s %d (GD1)" % (nm, an, aura), acts, [
            E("aura+ player %d" % aura, after="m%d" % i, before="m%dx" % i, mn=1,
              quote="GD1: Guard %s's pick gives %s %d (`inst:1395-1442` / gossip 1432600 / 1432100 / 1432300)" % (nm, an, aura))]))
    # r336 (the last round; GD2 red a third time on the same cause, w1 12:04:43.89Z "walks in 8.0 yd", aggro 13:04:44.998, melee 13:04:45.901; w2
    # aggro 13:04:43.937, 7.2 yd at 12:04:44.86Z; no 15749 in either wire): GD2 is DROPPED from this card. The reason: the pull's melee hold
    # walks One in from the 20 yd step-back, so he is under 8 yd at the 0.5 s first Shield Charge try (`inst:1278` 500 ms, `inst:1325-1335`
    # CAST_OK at the farthest player in 8-25 yd), and the gate stays shut while One is held in melee. Rows = C++ by source (1432x60 `rows:415`,
    # `:423`, `:431`: timer 500 ms "until it takes", T_HOSTILE_FARTHEST, SEL_PLAYER, SEL_IN_LOS, 8-25 yd; dire_maul.py:750-752), so GD2
    # stays M by that source read, with no clause here (SHEET GD2).
    w1 = [E("start 11972 by 14326", after="sb", before="pe", mn=1,
            quote="GD3: Shield Bash 11972 at a victim that casts, ready 8-15 s into the fight (`inst:1281`, `inst:1338-1347` / 1432x66 / 1432x67 phase 1 at "
                  "8-15 s, 1432x61 event 13 `rows:416`, `rows:421-422`); One casts Slam (1.5 s) from a+15.5"),
          Wn("GD4", 14326, 14516, 9.5, 20.5, "Strike 14516 at 10-20 s (`inst:1279-1280`, `inst:1297-1301` / 1432x62 `rows:416`)"),
          Wn("GD4", 14326, 10101, 19.5, 30.5, "Knock Away 10101 at 20-30 s (`inst:1350-1365` / 1432x63 / 1432x64)")]
    # r325 (GD2 red): stand_off walks back from the selection, and none was made after the hop; Mol'dar is picked first.
    # r334 (GD2 red on both, w1 12:02:29.147 / i2 12:07:21.841 `attack start by 14326`, then `move 14326 run ... 4 pts 1505 ms` / 1441 ms and
    # his melee 1.1 s later; no `start 15749` in the whole fight): the charge is first tried 0.5 s into the fight and then every tick until it
    # takes (`inst:1278` 500 ms, `inst:1325-1335` CAST_OK / 1432x60 500 ms "until it takes", dire_maul.py:750-752), at the farthest player within 8-25 yd.
    # From 15 yd (the random walker's own steps closer since the step back) he was about 11 yd off at the aggro, under 8 yd at 0.5 s with One's
    # walk-in and his run, and in melee for good after it: no tick ever had One in 8-25 yd. One now steps 20 yd back (trt's step_back at most)
    # and the 0.5 s comes at 12-16 yd (his wander since the step back is a walk, under 5 yd).
    pull = gm_on() + [SELF_PICK, w(0.5), say(".unaura 22799", "FALLBACK, setup: King of the Gordok off, so Mol'dar is an enemy again"), w(1),
                      say(".go creature 198729", "FALLBACK, setup: Guard Mol'dar's live spot"), w(4),
                      lua("ClearTarget() return 'clear'", "a fresh pick"), pick("Guard Mol'dar", every=0.5, mx=16), w(0.5)] + \
        stand_off(20, "One, a GM, steps 20 yd back from Mol'dar: the pull comes at range (Shield Charge needs 8-25 yd, first tried 0.5 s into the fight)")
    mo = "Guard Mol'dar"
    sb = [(15.5, slam_round(mo, "GD3: One casts Slam (a cast while he is the victim)", mk="sb")),
          (18, slam_round(mo, "GD3: Slam again")), (26, slam_round(mo, "GD3: Slam after Knock Away", back=True)),
          (29, slam_round(mo, "GD3: Slam again", back=True))]
    p = pull_at("", mo, 14326, 32, w1, "Guard Mol'dar is met at 20 yd as a player and fights One 32 s: Strike, Knock Away; One casts Slam "
                "from a+15.5: Shield Bash (GD3, GD4; GD2 dropped, r336)", trash=None, heal_at=(8, 13, 22), mids=sb)
    p.actions = pull + p.actions
    e = push_step("Guard Mol'dar", 14326, 45, 1, [Hs(1, "aura+ 14326 8269", "GD5: under 50 % Enrage 8269 (`inst:1368-1374` / 1432x65 `rows:420`)"),
                                                 Hs(1, "lets out a deep roar", "GD5: and the emote -1900040 (`inst:1368-1374`)", log="chat")],
                  "A GM push takes Guard Mol'dar to 45 %: Enrage and the roar (GD5)", "Enrage", wait=3)
    steps += [p, e]
    add("dim-guards", "_dungeon", "Dire Maul: the Gordok guards -- the menus, Shield Bash, Strike, Knock Away, Enrage (GD1, GD3-GD5)", finish(setup, steps), 320,
        ["Measures W2 (at Mol'dar), GD1, GD3, GD4, GD5. The guards patrol (Mol'dar random, Fengus and Slip'kik by path): each hop is to the "
         "guid's live spot (`.go creature`). GD2 (Shield Charge) has no clause since r336: the pull's melee hold walks One in under 8 yd before the "
         "first try at 0.5 s (the spell's range is 8-25 yd), red three times on that cause (r325, r334, r336); rows = C++ by source (500 ms until it "
         "takes, the farthest player in 8-25 yd, SHEET GD2). GD3: One learns Slam in the Setup and casts it in "
         "the fight, a Warrior's own cast. GD2's victim choice (the farthest player, D13) is E: it needs a second player held 8-25 yd from the guard and "
         "farther than One, and trt cannot place a bot (a ranged bot keeps its own spot, up to its 30 yd spell range), so a missing charge on rows could "
         "not be told from a bot out of range. GD6 and GD7 are dim-tribute."],
        trash="keep", trash_why=trash_keep("a guard calls the others within 50 yd by design (GD5) and the card reads only the guard it pulls"))


LUA_TURN = ("function trtturn() if QuestFrameRewardPanel:IsVisible() then if GetNumQuestChoices() > 0 then GetQuestReward(1) else GetQuestReward(0) end return 'reward' end "
            "if QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
            "if QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
            "if GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end return 'turn helper'")


# ================================================================ dim-trap (W2, TR1, TR5, TR6)
def card_trap():
    # review: W2 moves from Knot to Guard Slip'kik. Knot has no ai_name on rows (`rows:58`), so his rows AI is a core default that names no
    # world; Slip'kik is `boss_guards` on C++ and EventAI on rows (`rows:54`), and he is TR2's subject.
    acts, chk = head()
    acts += [lua(LUA_DM, "the card's gossip helpers (a pick by label)"), lua(LUA_TURN, "the quest turn-in helper")]
    a, c = stage_and_in("a new instance")
    acts += a
    chk += c
    # review r324: in r322 the trap's use failed (`cast failed 6478 reason 0x23`, 02:37:12) under aggro from the Gordok Warlocks 134910/134911
    # and their Doomguard Minions 14385. The server's clear round the trap and Knot takes them; Slip'kik 14323 is one spawn on the map, so the
    # clear keeps him as a boss (ServerTraceTest.cpp, `.trace clear`), and Knot is not hostile.
    cl, cc = SC.clear_area(K, (566.5, 536.6, -25.4), 30, "tp", "the warlocks by the broken trap and Knot (no aggro during the menus and the trap's use)",
                           must=(("Gordok Warlock 134911", (577.4, 549.1, -25.3), 3), ("Gordok Warlock 134910", (584.8, 544.6, -25.3), 3),
                                 ("the broken trap 396405", (559.22, 549.43, -25.40), 0), ("Knot 56804", (573.8, 523.8, -25.4), 0)))
    acts += cl
    chk += cc
    a2, c2 = SC.at_subject(K, ".go creature 84378", "FALLBACK, setup: Guard Slip'kik's live spot (a walker on a 23-point path; no shut door on the route)", "gm",
                           read_target=[lua("ClearTarget() return 'clear'", "a fresh pick"), pick("Guard Slip'kik", every=0.5, mx=20)], what="Guard Slip'kik",
                           d_max=40)  # r325: d 17.6 / 18.0 (w1, i2): he walks his path between the subject's read and One's (no walk-in follows: W2 is a read)
    acts += a2 + lab_proof("Guard Slip'kik") + [MODE, w(0.5)]
    chk += c2 + w2_sv([CPP[14326]], "Guard Slip'kik")
    setup = setup_step("Setup: a new Dire Maul instance, a hop to Guard Slip'kik's live spot with the same-level read, the world proof (W2 at Slip'kik)", acts, chk)
    n0 = gm_on() + [say(".go creature 56804", "FALLBACK, setup: Knot Thimblejack's spawn 56804 (no shut door on the route)"), w(4)] +         gossip(56804, "Why should I bother fixing the trap", "t0")
    a1 = n0 + [lua("ClearTarget() return 'clear'", "a fresh pick"), mark("k0"), click(56804), until("return GossipFrame:IsVisible() and true or false", every=1, mx=6),
               lua("return 'k0 teach=' .. trthas('Please teach me')", "TR6: Knot's menu before the skill and the quest 5518: the item is not shown"),
               lua("CloseGossip() ClearTarget() return 'closed'"), mark("k0e")]
    s1 = Step("Menu", "Knot's menu without Leatherworking / Tailoring 275 and the quest 5518: `Please teach me` is not shown (TR6)", a1, [
        E("k0 teach=0", "lua", after="k0", before="k0e", mn=1, quote="TR6: the teach option is not shown without the skill and the quest (`inst:1053-1086` / conditions 429084-429090 `rows:113-119`)")])
    # r322-r324: `.setskill 165` is refused without the skill learned (`.learn 2108` first); `.quest complete 5518` does not reward. The C++
    # (`inst:1099-1101`: 5518 rewarded and complete, Leatherworking 275, 22815 not known) and the rows conditions 429084 (5518 rewarded),
    # 429085 (skill 165 >= 275), 429086 (22815 not known) want the quest turned in. The core has no `.quest reward` (Chat.cpp:524-529: add,
    # complete, status, remove, test), so One turns 5518 in at Knot as a player (GM off) and `.quest status` reads the reward back. The item
    # 18258 is in no condition (review r324).
    setq = gm_on() + [lua("TargetUnit('player') return 'self'", "One is the selection: a `.quest` command acts on the selected player (the client's ClearTarget leaves Knot selected on the server: `Player not found!`)"), say(".learn 2108", "FALLBACK, setup: Leatherworking learned (the skill must exist before `.setskill`)"), w(1),
                      say(".setskill 165 275 300", "FALLBACK, setup: Leatherworking 275 of 300 (TR6's condition)"), w(1),
                      say(".quest add 5518", "FALLBACK, setup: the quest 5518 (TR6's condition)"), w(1), say(".quest complete 5518", "FALLBACK, setup: and completed"), w(1),
                      ] + list(GM_OFF) + [
        lua("ClearTarget() return 'clear'", "a fresh pick"), mark("qr"), click(56804, "a player's click on Knot: the quest 5518 is turned in"),
        until("return GossipFrame:IsVisible() or QuestFrame:IsVisible()", every=1, mx=6),
        until("return trtturn() == 'reward'", every=2, mx=16, c="r325: three fixed turns ran out on none, none, progress (w1 05:36:14-18, i2 06:05:41-45); the turn-in goes on until the reward is taken"), w(3),
        lua("CloseGossip() HideUIPanel(QuestFrame) TargetUnit('player') return 'self'", "One is the selection for the GM read"), w(0.5),
        say(".quest status 5518", "FALLBACK, a GM read: the quest 5518 is rewarded"), w(2), mark("qre")]
    a2 = setq + [lua("ClearTarget() return 'clear'", "a fresh pick"), mark("k1"), click(56804),
                                until("return GossipFrame:IsVisible() or QuestFrame:IsVisible()", every=1, mx=6),
                                lua("return 'k1 teach=' .. trthas('Please teach me')", "TR6: with the skill and the quest turned in: the option is shown"),
                                lua("CloseGossip() HideUIPanel(QuestFrame) ClearTarget() return 'closed'"), mark("k1e")]
    s2 = Step("MenuShown", "With Leatherworking 275 and the quest 5518 turned in: `Please teach me` is shown (TR6)", a2, [
        E("Rewarded: Yes", "chat", after="qr", before="qre", mn=1, premise=True,
          quote="TR6 premise: the quest 5518 is turned in at Knot (`.quest status`: `Rewarded: Yes`); otherwise the menu cannot be judged"),
        E("k1 teach=1", "lua", after="k1", before="k1e", mn=1, quote="TR6: the teach option is shown (`inst:1053-1086` / conditions 429084-429090 `rows:113-119`)")])
    t = gm_on() + [lua("TargetUnit('player') return 'self'", "One is the selection: a `.quest` command acts on the selected player (the client's ClearTarget leaves Knot selected on the server: `Player not found!`)"), say(".quest add 1193", "FALLBACK, setup: the quest 1193 `A Broken Trap`"), w(1), say(".quest complete 1193", "FALLBACK, setup: and completed"), w(1),
                   say(".go object 396405", "FALLBACK, setup: onto the broken trap 396405 (no shut door on the route)"), w(4)] + list(GM_OFF) + [
        lua("ClearTarget() return 'clear'"), mark("q1"), click_object(396405), w(2), until("return trtturn() == 'reward'", every=2, mx=16, c="r325: three fixed turns ran out on none, none, progress (w1 05:36:14-18, i2 06:05:41-45); the turn-in goes on until the reward is taken"), w(3),
        mark("q1x")] + slot(7, "z7")
    # TR2: Slip'kik walks his 23-point loop (484 yd at speed_walk 2, about 97 s; point 1 is the broken trap's spot, `creature_movement` 84378),
    # so the mended trap meets him within one loop. One stands aside as a GM (no aggro pulls him off the path) and watches. One step with the
    # turn-in: the lock's window counts from the use (a window never leaves its step).
    t += gm_on() + [mark("tr"), w(130), mark("tre")]
    s3 = Step("Trap", "The broken trap is used and the quest 1193 turned in: the fixed trap 179512 stands in its place (TR1); Slip'kik's own patrol "
                      "takes him over it: Ice Lock, the trap spent (TR2)", t, [
        E("go+ 179512", after="q1", before="q1x", mn=1, quote="TR1: the fixed trap 179512 in its place (a GO: the wire logs `go+`) (`inst:857-872` / quest_end_scripts 1193 `rows:1359-1360`)"),
        slot_is(7, 3, "z7", "TR1: slot 7 = 3 (DONE) after the trap is mended (`inst:857-872` / `rows:1359`)"),
        E("aura+ 14323 22856", after="q1", before="tre", mn=1,
          quote="TR2: Slip'kik within 2 yd of the fixed trap gets Ice Lock 22856 (`inst:1453-1478` go_fixed_trap / 1432371 / 1432372 `rows:463-464`, `rows:698-709`)"),
        E("go- 179512", after="q1", before="tre", mn=1, quote="TR2: the fixed trap is gone: One stands still as a GM from `tr` on, so only its removal takes it out of sight (`inst:1475` Delete / 1432371 / 1432372 step 5, command 41 since r325-rows-fix, its as_rows `rows:713`, `rows:719`)"),
        # r325 defect 4 (w1-20261109-085114, 08:53:33-08:55:44): command 81 only deactivated the unowned summon, a GM still saw it, the 250 ms
        # rules found it again and Slip'kik took Ice Lock 238 times. The C++ casts once and deletes the trap.
        E("spell 22856 by 14323 hit", after="q1", before="tre", mn=1, mx=1,
          quote="TR2: the trap springs once: one Ice Lock 22856 (`inst:1473` CastSpell, then `inst:1475` Delete / 1432371 / 1432372, the r325-rows-fix as_rows `rows:708-719`)"),
        E("go+ 179512", after="q1", before="tre", mn=1, mx=1,
          quote="TR2: the spent trap does not come back into sight (a GM sees an unspawned GO: one left in the map would show again)")])
    kn = gm_on() + [say(".go creature 56804", "FALLBACK, setup: back to Knot's spawn"), w(4), lua("TargetUnit('player') return 'self'", "One is the selection: a `.quest` command acts on the selected player (the client's ClearTarget leaves Knot selected on the server: `Player not found!`)"),
                    say(".quest add 5525", "FALLBACK, setup: the quest 5525 `Free Knot!`"), w(1), say(".quest complete 5525", "FALLBACK, setup: and completed"), w(2)] + list(GM_OFF) + [
        lua("ClearTarget() return 'clear'"), mark("f0"), click(56804), until("return GossipFrame:IsVisible() or QuestFrame:IsVisible()", every=1, mx=6),
        until("return trtturn() == 'reward'", every=2, mx=16, c="r325: three fixed turns ran out on none, none, progress (w1 05:36:14-18, i2 06:05:41-45); the turn-in goes on until the reward is taken"), w(3),
        lua("CloseGossip() HideUIPanel(QuestFrame) ClearTarget() return 'closed'"), mark("f1"), say(".gobject info 396421", "FALLBACK, a GM read: Knot's chain 396421"), w(3), mark("f1e")]
    s4 = Step("Free", "Free Knot! is turned in: his chain 179511 is gone (TR5)", kn, [
        E("GO State: ", "chat", after="f1", within=3, mn=1, premise=True, any_=[") not found"],
          quote="the `.gobject info` read answers: a state line, or the C++'s `not found` for a chain deleted (i2 06:08:20.75; One stands at Knot, the chain's grid is loaded); otherwise cannot judge"),
        E("Not spawned", "chat", after="f1", before="f1e", mn=1, any_=["not spawned", ") not found"],
          quote="TR5: the chain 396421 is gone after the quest 5525 (`inst:1089-1107`, `inst:998-1045` / quest_end_scripts 5525 `rows:1361-1393`)")])
    add("dim-trap", "_events", "Dire Maul: the broken trap and Knot Thimblejack -- his menu, the mended trap, Slip'kik locked, Free Knot! (TR1, TR2, TR5, TR6)",
        finish(setup, [s1, s2, s3, s4]), 450,
        ["Measures W2 (at Guard Slip'kik: Knot has no ai_name on rows, so his AI names no world), TR1, TR2, TR5 (the chain), TR6. TR2 is Slip'kik's own patrol "
         "over the mended trap (point 1 of his path is the trap's spot), watched for one loop. TR5's walk of 13 points and his despawn by 60 s are not read "
         "(the chain is). TR3 is E, TR4 is a reload (U)."],
        trash="keep", trash_why=trash_keep("Knot and the broken trap stand in the Gordok courtyard; no fight is played"))


# ================================================================ dim-kromcrush (W2, KR1, KR3, KR4)
def card_kromcrush():
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to Captain Kromcrush, the world proof (W2 at Kromcrush)", 56944, 14325, w2_name="Captain Kromcrush")
    # D24 (DM2b + dim-rows-2): the walk is the Gordok Ogre Suit's. A plain player is hostile to him by data (faction 1374 / 829) and is not
    # played; the only no-suit opener is a King of the Gordok holder (22799 forces 829 friendly), who must see his text with no option.
    nosuit = gm_on() + [say(".unaura 22736", "FALLBACK, setup: no suit"), w(1),
                        say(".aura 22799", "FALLBACK, setup: King of the Gordok (Gordok 38 and Kromcrush 829 friendly): the only no-suit opener a player can be")] +         list(GM_OFF) + [lua("ClearTarget() return 'clear'", "a fresh pick"), mark("n1c"), click(56944),
                        until("return GossipFrame:IsVisible() and true or false", every=1, mx=6),
                        lua("return 'n1 frame=' .. (GossipFrame:IsVisible() and 'yes' or 'no')", "KR1: the gossip frame opened for the no-suit King holder"),
                        lua("return 'n1 opt=' .. trthas('taking some prisoners')", "KR1: the walk's option without the suit"),
                        lua("CloseGossip() return 'closed'"), w(10)] + gm_on() + slot(8, "z0") + [say(".unaura 22799", "FALLBACK, setup: the King's aura off"), w(1)]
    s0 = Step("No suit", "A player without the Gordok Ogre Suit (a King of the Gordok holder) opens Kromcrush's gossip: text, no `taking some prisoners` option, and he does not go (KR1)", nosuit, [
        E("n1 frame=yes", "lua", after="n1c", before="z0e", mn=1, premise=True, quote="the gossip frame opened for the King holder; otherwise the missing option proves nothing"),
        E("n1 opt=0", "lua", after="n1c", before="z0e", mn=1,
          quote="KR1 / D28: no `taking some prisoners` option without the suit aura 22736 effect 0 (module: `inst` GossipHello HasAura guard / gossip 1432500 option 0 under 429061 `rows`)"),
        slot_is(8, 0, "z0", "KR1: slot 8 stays 0 (he did not go) without the suit"),
        F("Hey, who Fengus callin' a gnoll lover", "chat", after="n1c", before="z0e", quote="KR1: no first line without the suit (the window holds the slot read's chat line)")])
    kp = gm_on() + [mark("kus"), say(".additem 18258", "FALLBACK, setup: the Gordok Ogre Suit item (level 55, one charge)"), w(1),
                    lua("for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) if l and string.find(l, 'Gordok Ogre Suit', 1, true) then UseContainerItem(b, s) return 'suit used' end end end return 'no suit'",
                        "KR1: One uses the real item (aura 22736: faction 829 friendly, the walk's option offered)"), w(2), mark("kue")]
    kp += gossip(56944, "taking some prisoners", "k1", then="how I found them") + [w(3), mark("k1x")] + slot(8, "z8")
    s1 = Step("Picks", "With the Gordok Ogre Suit used, two picks before the tribute: Kromcrush speaks, grows angry and sets off; slot 8 is DONE (KR1)", kp, [
        E("suit used", "lua", after="kus", before="kue", mn=1, premise=True, quote="One used the Gordok Ogre Suit item; otherwise the picks cannot be judged"),
        E("k1 opt=1", "lua", after="k1c", before="k1x", mn=1, quote="KR1: with the suit the option is there (`inst` GossipHello / gossip 1432500 option 0 under 429061 `rows`)"),
        E("Hey, who Fengus callin' a gnoll lover", "chat", after="k1", before="k1x", mn=1, quote="KR1: his first line -1900046 (`inst:1530-1567`, `inst:1675-1703` / gossip 1432500 / 1432511 `rows:1524-1554`)"),
        slot_is(8, 3, "z8", "KR1: slot 8 = 3 (DONE) after the two picks (`inst:1530-1567` / generic 4295007 `rows:1524-1554`)")])
    walk = gm_on() + [say(".go xyz 383.887 258.610 11.440 429", "FALLBACK, setup: Kromcrush's last leg's end (the 700 yd walk is not the subject; the card waits for his arrival line there)"), w(3),
                      mark("e0"), wait_for("chat", "where you at", 150, after="e0"), mark("e1"), w(1)]
    s2 = Step("Walk", "Kromcrush's walk ends at 383.887 258.610 11.440 with his second line (KR1)", walk, [
        E("OK Fengus, where you at", "chat", after="e0", within=152, mn=1, quote="KR1: his second line -1900047 at the end of the five legs (`inst:1530-1567`, `inst:1675-1703` / 1432562 `rows:453`)")])
    w1 = [Wn("KR3", 14325, 22859, 6.5, 15.5, "Mortal Cleave 22859 at 7-13 s (`inst:1524-1525`, `inst:1619-1642` / 1432563-1432566 `rows:454-457`); to 15.5 s: "
             "the shout at 10 s fears One, and a Cleave due while One runs waits until he is in reach again"),
          Wn("KR3", 14325, 19134, 9.5, 12.5, "Intimidating Shout 19134 at 10 s, flat on both worlds (`inst:1627-1634` / 1432565 10000-10000 `rows:456`)")]
    p = pull_at("", "Captain Kromcrush", 14325, 20, w1, "Kromcrush is pulled as a player at his walk's end and fights One 20 s: Mortal Cleave (KR3)", trash=None, heal_at=(8, 14))
    p.actions = gm_on() + [say(".unaura 22736", "FALLBACK, setup: the suit off, so he is an enemy"), w(1)] + p.actions
    # r325 (w1 06:43:54.504, i2 07:12:59.874: the roar, no `seen 11450` in h1..h1x) and r327 / r329 (Reavers NELZE on both worlds): at the walk's
    # end he stands about 250 yd from both gates, so CallReavers takes the far gate 633.4 482.3 (`inst:1636-1650`, beyond 75 yd of 495 482 /
    # 4295008 conditions 429058 / 429059 `rows:957-961`). r329 (w1 roar 10:17:12, the two summons seen at 504-507 486 at 10:17:29.4, gone at
    # 10:17:34, never again to the wire's end 10:18:18; i2 10:19:05 / 10:19:22.25 / 10:19:26.9, wire end 10:20:11): they leave One's sight on
    # the way and never arrive, so a longer window reads nothing more. The call is read here (the roar); the Reavers' coming and fight are read
    # at his spawn, 6 yd from the gate they come out of, in the card dim-kromcrush-reavers.
    r = push_step("Captain Kromcrush", 14325, 45, 1, [Hs(1, "emote 15 by 14325", "KR4: under 50 % he roars for his Reavers (`inst:1596-1611`, `inst:1645-1650` / 1432567 `rows:458`)", mn=1)],
                  "A GM push takes Kromcrush to 45 %: he roars for his Reavers (KR4; their fight is read at his spawn by dim-kromcrush-reavers)", "Reavers", wait=4)
    r.actions += heal() + rejoin("Captain Kromcrush") + [w(2), mark("rv"), MELEE_OFF]
    q = push_step("Captain Kromcrush", 14325, 20, 2, [Hs(2, "aura+ 14325 22857", "KR3: under 25 % Retaliation 22857 (`inst:1619-1642` / 1432566 `rows:457`)")],
                  "A GM push takes Kromcrush to 20 %: Retaliation (KR3)", "Retaliation", wait=3)
    # r325 (w1 d=277 at 546.3 483.2, i2 d=301 at 576.4 490.7, 10 s after the evade): the C++ EnterEvadeMode (`inst:1619-1626`) runs the core's
    # evade home first and only then, on MovementInform 4, MovePoint 5, so one read at 10 s caught him on the way. The read now polls his place
    # (`.gps` on him, every 5 s, up to 240 s) until he stands at the fifth leg's end; a reply counts only if he was the selection when it was said
    # (out of sight the pick fails and `.gps` would read One, who stands at that end).
    # r334 (w1 Evade nelze after 885 s: `mx=120` at every 5 s was a 600 s poll, not the quote's 120 s, and the card's time ran out before kge;
    # rows: he read 602.9 489.9 at 12:03:10, out of sight from 12:03:21, then came down from 395.7 482.7 and stood at 384.0 320.0 from
    # 12:04:55, 61 yd short of the leg's end): the poll is 48 reads (240 s), so a missing return is a red with its distance, not a nelze. 240, not
    # 120: the C++ return took 171 s (r334 w2-20261109-115815, kg 12:03:19, `kr2=end d=0` at 12:06:10).
    # B362 (r336 rows w1-20261109-130244 `kr2=end d=2` at 12:07:56 was One's own place: the `.gps` reply 384.50 260.72 o 2.538 is One's
    # track.log 13:07:16, while the wire saw Kromcrush still running at 496.5 487.0 at 13:08:00; the server had dropped the selection when
    # the client stopped streaming him, the client's target name stayed, and a bare `.gps` with no server selection reads the player
    # (Chat.cpp:2383-2384): see Claude outputs/b362-kromcrush-early-inform.md): One's own `.gps` is read first (One targets himself), and a
    # reply at One's place and facing never counts. A `.gps` creature link is not used: ChatStrictLinkChecking.Severity 2 (mangosd.conf.dist)
    # drops a client message with a link the server does not validate.
    KRN = "Captain Kromcrush"
    ev = gm_evade("e", 3) + [lua("TargetUnit('player') trtGX = nil trtOX = nil return 'self pick'", "One picks himself for his own place"), w(1),
                             say(".gps", "FALLBACK, a GM read: One's own place and facing, so a self-read in the poll below never counts (B362)"), w(2),
                             lua("trtOX, trtOY, trtOO = trtGX, trtGY, trtGO return 'self=' .. tostring(trtOX and math.floor(trtOX)) .. ' ' .. tostring(trtOY and math.floor(trtOY))",
                                 "One's own `.gps` place, kept"),
                             lua("ClearTarget() trtGX = nil trtKG = nil return 'gps cleared'", "a fresh `.gps` read below"), mark("kg"),
                             until("if trtGX and trtKG and not (trtOX and math.abs(trtGX - trtOX) < 0.5 and math.abs(trtGY - trtOY) < 0.5 and math.abs((trtGO or 9) - (trtOO or 0)) < 0.01) "
                                   "then local d = math.sqrt((trtGX - 383.887) ^ 2 + (trtGY - 258.61) ^ 2) trtKD = d if d <= 10 then return true end end "
                                   "trtGX = nil if UnitName('target') ~= '%s' then TargetByName('%s', true) end trtKG = (UnitName('target') == '%s') return false"
                                   % (KRN, KRN, KRN), every=5, mx=48, sayc=".gps",
                                   c="FALLBACK, a GM read: his place polled (`.gps` on him) until he is back at the fifth leg's end"), w(0.5),
                             lua("if not trtKD then return 'kr2 noread' end return 'kr2=' .. ((trtKD <= 10) and 'end' or 'away') .. ' d=' .. math.floor(trtKD)",
                                 "KR2: his distance from the fifth leg's end, the last read"), mark("kge")]
    e = Step("Evade", "One drops the fight (a GM): Kromcrush evades to his fifth leg's end, not to his spawn 260 yd off (KR2)", ev, [
        E("kr2=end", "lua", after="kg", before="kge", mn=1,
          quote="KR2: after an evade with slot 8 DONE he ends at the fifth leg's end 383.887 258.610, not at his spawn (`inst:1619-1626` EnterEvadeMode, MovementInform 4 "
                "-> MovePoint 5 / 1432568 cond 469110 (slot 8 = 3) -> its MOVE_TO walk, point 5 `rows:461`, `rows:702`; at point 5 1432562 `rows:455`, `rows:692-694`); "
                "polled up to 240 s, a read at One's own place never counts (B362)")])
    add("dim-kromcrush", "_dungeon", "Dire Maul: Captain Kromcrush -- the picks, the walk, Mortal Cleave, the shout, the Reavers, Retaliation, the evade (KR1-KR4)",
        finish(setup, [s0, s1, s2, p, r, q, e]), 560,
        ["Measures W2 (at Kromcrush), KR1-KR4. KR2 is read after the fight's evade: his place, polled up to 240 s, comes to the fifth leg's end. The walk itself is not played: one hop to its end and the arrival line waited for (the whole run is about 90 s; the line's wait is 150 s). "
         "Whether he is attackable at the walk's end is a first-run question: the pull's premise says."],
        trash="keep", trash_why=trash_keep("Kromcrush's Reavers 11450 are his own call (KR4); the Fengus fight at the walk's end is not played"))


# ================================================================ dim-kromcrush-reavers (W2, KR4 at his spawn)
# r327 / r329 (dim-kromcrush Reavers NELZE on both worlds): fought at his walk's end the call summons the Reavers about 250 yd off and they never
# reach One (see card_kromcrush). Here he is fought at his spawn 627.59 481.72 with no tribute and no suit (a plain player is hostile to him by
# data): 132 yd from 495 482, so the call takes the gate 633.4 482.3, 6 yd from him, on both worlds (`inst:1636-1650` / `rows:957-961`).
KR_STATIC_REAVERS = (("Gordok Reaver 2202071", (563.17, 488.312, 29.4627), 3), ("Gordok Reaver 2202072", (558.31, 472.244, 29.4642), 3))


def card_kromcrush_reavers():
    K_N = "Captain Kromcrush"
    setup = dm_setup("Setup: a new Dire Maul instance, the server's clear round Kromcrush's spawn (the static Reavers 65-70 yd off too), one hop to him, "
                     "the world proof (W2 at Kromcrush)", 56944, 14325, w2_name=K_N,
                     clear=(75, "the hostile trash round Kromcrush's spawn, the two static Gordok Reavers 11450 of the hall with it (their swings would count as his call's)"))
    SC.check_reach("kromcrush-reavers clear", SPOT[56944], 75, KR_STATIC_REAVERS)
    p = pull_at("", K_N, 14325, 8, [], "Kromcrush is pulled as a player at his spawn (no suit, no tribute: a plain player is his enemy) and fights One 8 s", trash=None, heal_at=(4,))
    r = push_step(K_N, 14325, 45, 1, [Hs(1, "emote 15 by 14325", "KR4: under 50 % he roars for his Reavers (`inst:1596-1611`, `inst:1645-1650` / 1432567 `rows:458`)", mn=1)],
                  "A GM push takes Kromcrush to 45 % at his spawn: he roars, two Reavers come out of the gate 6 yd off and fight (KR4)", "Reavers", wait=4)
    # r334 (w1 11:59:39.360 / w2 12:07:16.597: both summons `seen` at 633.4 482.3 with `target 11450 -> player`, their melee on One from
    # 11:59:41.417 / 12:07:18.629, 15 swings each): a summon comes into One's sight already fighting, so no `attack start by 11450` ever
    # reaches the wire; the 30 s wait ran out, and Kromcrush's shout 19134 feared One in it (`swing refused: facing`). The fight is read by
    # the Reavers' own swings at One, per unit.
    r.actions += heal() + rejoin(K_N) + [wait_for("wire", "melee by 11450 on player", 20, after="h1", c="the Reavers' first swing at One (the gate is 6 yd off)"),
                                         w(4, "the second Reaver's swing"), mark("rv"), MELEE_OFF]
    r.checks += [E("seen 11450 hp", after="h1", before="rv", mn=2, per_unit=True,
                   quote="KR4: two Gordok Reavers 11450 are summoned by the gate he is near (`inst:1636-1650` CallReavers 633.4 482.3 / 4295008 `rows:957-961`)"),
                 # r336 (both modes red: w1 from 13:04:05.599 `melee by 11450` from ...1675 and ...1676, both on player): `per_unit` keys a line on
                 # its target (judge.rs unit_of, the last guid), and both Reavers swing at One, so it counted one unit; the swings are counted per
                 # caster (judge.rs caster_of, the first guid): two Reavers.
                 E("melee by 11450 on player", after="h1", before="rv", mn=2, per_caster=True,
                   quote="KR4: ... and both fight a random target, One alone on his list (JustSummoned AttackStart, `inst:1590-1594` / 4295008 `rows:957-961`); "
                         "read by their swings, per caster: a summon is seen already fighting, its `attack start` never reaches the wire (r334)")]
    add("dim-kromcrush-reavers", "_dungeon", "Dire Maul: Captain Kromcrush's Reavers at his spawn -- the call under 50 %, two Reavers from the near gate (KR4)",
        finish(setup, [p, r]), 200,
        ["Measures W2 (at Kromcrush), KR4. dim-kromcrush reads the call (the roar) at his walk's end, where the Reavers come from a gate about 250 yd "
         "off and never reach One (r327 / r329); here he is fought at his spawn, no tribute and no suit, so the gate 633.4 482.3 is 6 yd off. The "
         "server's clear (r 75) takes the hall's two static Reavers 65-70 yd off, so every `seen 11450` and `melee by 11450` is his call's."],
        trash="clear", trash_why="the clear round his spawn takes the hall's static Reavers (KR4 counts Reavers); his own summons come after it")


# ================================================================ dim-brute (W2, BR1, BR2, FE1)
def card_brute():
    setup = dm_setup("Setup: a new Dire Maul instance, One learns Slam, one hop to a Gordok Brute, the world proof (W2 at the Brute)", 136150, 11441,
                     w2_name="Gordok Brute", pre=learn_slam())
    w1 = [Wn("BR1", 11441, 18072, 0, 2, "Uppercut 18072 at once (timer 0), then every 6-10 s (`inst:1140`, `inst:1214-1220` / 1144165 0-0 `rows:468`)"),
          Wn("BR1", 11441, 22572, 5.5, 10.5, "Bruising Blow 22572 above 30 % at 6 s (`inst:1141`, `inst:1173-1180` / 1144163 6000-6000 `rows:466`); to 10.5 s: "
             "an Uppercut knocks One out of reach and a blow due then waits"),
          Rec("BR1", "Me smash! You die!", 0, 3, "p", "the aggro line, 60 % (`inst:1146-1158` / 1144160-1144162 `rows:465`, `rows:710-712`)", before="pr"),
          E("start 15615 by 11441", after="pm", before="pe", mn=1,
            quote="BR1: Pummel 15615 at a victim that casts, above 30 % (`inst:1142`, `inst:1182-1189` 5 s / 1144164 event 13 `rows:467`); One casts Slam from a+5.5")]
    br = "Gordok Brute"
    # r325 (C++ BR1 nelze): no chat line fell in the aggro line's 3 s, and a min-0 chat clause needs one (judge.rs:2495-2511); the window now
    # ends at a `.gps` barrier at a+2.5, whose reply is that line
    pm = [(2.5, barrier("pr", "FALLBACK, a GM read: the chat speaks inside the aggro line's window (a chance line's absence needs a live log)")),
          (5.5, slam_round(br, "BR1: One casts Slam (a cast while he is the victim)", mk="pm")), (8, slam_round(br, "BR1: Slam again", back=True)),
          (11, slam_round(br, "BR1: Slam again", back=True)), (14, slam_round(br, "BR1: Slam again", back=True))]
    s1 = pull_at("", br, 11441, 17, w1, "A Gordok Brute is pulled as a player and fights One 17 s; One casts Slam from a+5.5: Pummel (BR1)", trash=None,
                 heal_at=(4,), mids=pm)
    s2 = push_step("Gordok Brute", 11441, 25, 1, [Hs(1, "aura+ 11441 15716", "BR2: under 30 % Enrage 15716 (`inst:1192-1211` / 1144167 `rows:470`)"),
                                                 E("start 6253 by 11441", after="h1", within=8, mn=1, quote="BR2: and Backhand 6253 (`inst:1192-1211` / 1144167 `rows:470`)")],
                   "A GM push takes the Brute to 25 %: Enrage and Backhand (BR2)", "Enrage", wait=6)
    k = out_at("", "Gordok Brute", 11441, "The Brute dies to a gated GM kill", checks=[E("hp- 11441 0/", after="d", before="de", mn=1, quote="the Brute's death")], hold=2)
    SPOT[333285] = (-11.6649, 544.295, 28.6046)
    a, c = hop_to(333285, "Ferra's spawn 333285", "fe", "Ferra", live=True)
    f = gm_on() + a + stand_off(15, "One, a GM, steps 15 yd back from Ferra: the pull comes at range (her Charge needs 8-25 yd)")
    pf = pull_at("f", "Ferra", 14308, 12, [Wn("FE1", 14308, 22911, 0, 1.5, "Charge 22911 at the pull (`inst:2221`, `inst:2254-2262` / 1430860 `rows:478`): its range is 8-25 yd (SpellRange 95) "
                                                  "and the timer is reset only when it takes, so One meets her from 15 yd; the sight aggro at 80 yd is D15 (accepted)", since="pf", anchor="af"),
                                              Wn("FE1", 14308, 17156, 4.5, 11.5, "Maul 17156 at 5-10 s (`inst:2222`, `inst:2247-2253` / 1430861 5000-10000 `rows:479`)", since="pf", anchor="af")],
                 "Ferra is pulled as a player and fights One 10 s: Charge (FE1)", step="Ferra", trash=None)
    pf.actions = f + pf.actions
    pf.checks = c + pf.checks
    add("dim-brute", "_dungeon", "Dire Maul: a Gordok Brute and Ferra -- the casts, the club away, Charge (BR1, BR2, FE1)", finish(setup, [s1, s2, k, pf]), 260,
        ["Measures W2 (at the Brute), BR1, BR2, FE1. BR1: Uppercut and Bruising Blow in windows; the 60 % aggro line is recorded (one of three lines, the "
         "first read); Pummel is read on One's Slam (learned in the Setup), a Warrior's own cast. Ferra is met from 15 yd (her Charge's range is 8-25 yd). "
         "BR3 (the club back after an evade) is eyes only (E)."],
        trash="keep", trash_why=trash_keep("the Brute stands in the Gordok yard with others of its kind; only the pulled unit is read"))


# ================================================================ dim-king (W2, KG1-KG4, MZ1)
def card_king():
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to King Gordok, the world proof (W2 at the King)", 128489, 11501,
                     w2_name="King Gordok")
    w1 = [Wc("KG1", 11501, "You no challenge me, scrubs!", 0, 3, "his aggro yell -1900045 (`gk:50-53` / 1150110 `rows:376`)", mx=1),
          Wn("KG2", 11501, 15572, 3.5, 8.5, "Sunder 15572 at 4-8 s (`gk:41-106` / 1150111-1150114 `rows:377-380`)"),
          Wn("KG2", 11501, 16727, 6.5, 8.5, "War Stomp 16727 at 7-8 s (`gk:41`, `gk:91-97` / 1150113 7000-8000 `rows:379`)"),
          Wn("KG2", 11501, 15708, 14.5, 25.5, "Mortal Strike 15708 at 15-25 s (`gk:42`, `gk:82-88` / 1150112 15000-25000 `rows:378`)"),
          F("start 22886 by 11501", after="p", before="pe",
            quote="KG2: Berserker Charge takes a player who is not the top of his threat list: One alone on it gives none (`gk:100-106` RANDOM, 1 / 1150114 EFLAG_CHECK_RESULT `rows:380`, `rows:586`)"),
          E("attack start by 14324 on ", after="p", before="pe", mn=1, quote="KG3: Cho'Rush joins the King's fight within 2.5 s ticks (`gk:112-121` / 1150115 `rows:381`, `:587`)")]
    p = pull_at("", "King Gordok", 11501, 26, w1, "King Gordok is pulled as a player and fights One 26 s: the yell, Sunder, War Stomp, Mortal Strike, Cho'Rush joins, no Charge (KG1-KG3)",
                trash=None, heal_at=(8, 16, 24))
    st = Step("Stacks", "The fight goes on: with five Sunder stacks Sunder waits 15-25 s on both modes (KG2, D11 closed by dim-rows)",
              heal() + [hold_until("trtA", 52), mark("q0")] + heal() + [hold_until("trtA", 66), mark("q1")],
              [E("start 15572 by 11501", after="q0", before="q1", mn=0, mx=1,
                 quote="KG2: with five stacks Sunder comes every 15-25 s on C++ (`gk:69-70`), so at most once in 14 s; the rows wait the same 15-25 s at five stacks since dim-rows (1150111 p1, D11 closed)")])
    # r325 design change (red twice: r322-r324 and r325, w1 06:30:42.095 / i2 06:40:01.543 `could not execute attack`): Two, sent in from the
    # entrance, is beyond the bot's ReactDistance 150 and never gets on the King's threat list, so the Charge on the second target cannot be
    # judged: KG5 is an E row (SHEET), no clause; Two leaves the card.
    k = out_at("", "King Gordok", 11501, "The King dies to a gated GM kill: Mizzle comes, Cho'Rush speaks (KG4, MZ1)", checks=[
        E("seen 14353", after="d", within=5, mn=1, quote="KG4: Mizzle the Crafty 14353 is summoned at 693.44 480.81 28.18 (`inst:194-206` / 1150160 `rows:460`)"),
        E("The king is dead - OH NOES!", "chat", after="d", within=9, mn=1, quote="KG4: Cho'Rush, friendly, says broadcast 9472 about 5 s later (`inst:194-206` / `rows:460`)"),
        E("Da king is dead!", "chat", after="d", within=40, mn=0, mx=1, quote="MZ1: Mizzle's first line -1900012 (`inst:884-908` / 1435360 `rows:461`); heard only near him: recorded")], hold=8)
    add("dim-king", "Gordok", "Dire Maul: King Gordok -- the yell, Sunder, War Stomp, Mortal Strike, Cho'Rush, Mizzle (KG1-KG4, MZ1)",
        finish(setup, [p, st, k]), 360,
        ["Measures W2 (at the King), KG1-KG4, MZ1 (the first line, recorded). KG2: Sunder, War Stomp and Mortal Strike are windows in Pull; the five-stack "
         "window is its own step (Stacks) because the five-stack wait is long (15-25 s on both modes, D11 closed by dim-rows). Berserker Charge on the second "
         "on his threat list is KG5, an E row: the bot Two never reached the King's list (r322-r325); One alone gives none (the Pull's forbid)."],
        trash="keep", trash_why=trash_keep("Cho'Rush stands beside the King and joins by design (KG3)"))


# ================================================================ dim-chorush (W2, CH1-CH6, CH8)
def card_chorush():
    setup = dm_setup("Setup: a new Dire Maul instance, one hop to Cho'Rush, the world proof (W2 at Cho'Rush)", 56945, 14324, w2_name="Cho'Rush the Observer")
    s1 = Step("Set", "Cho'Rush's set is drawn once per instance: slot 9 reads 1, 2 or 3 (CH1)", slot(9, "z9"), [
        E("Instance data 9 = 1", "chat", after="z9", before="z9e", mn=1, any_=["Instance data 9 = 2", "Instance data 9 = 3"],
          quote="CH1: the set drawn at his spawn, urand(1,3) (`inst:558-566` / 1432402 `rows:383`); rows save it (D27), a C++ world saves it only at 3")])
    steps = [s1]
    sets = [(1, "Fireball", 17290, "the mage"), (2, "Lightning Bolt", 15234, "the shaman"), (3, "Mind Blast", 17194, "the priest")]
    for n_, sp, sid, who in sets:
        a = gm_on() + [say(".debug instancedata 9 %d" % n_, "FALLBACK, setup: the set forced (CH2): C++ reads it at the Reset, the rows at the spawn"), w(1),
                       say(".go creature 56945", "FALLBACK, setup: Cho'Rush's spawn"), w(3)] + [lua("ClearTarget() return 'clear'")] + \
            kill_named("Cho'Rush the Observer", 14324, 2, die=True, once=True) + [say(".respawn", "FALLBACK, setup: a fresh Cho'Rush reads the forced set (CH2)"), w(8)]
        p = pull_at("c%d" % n_, "Cho'Rush the Observer", 14324, 14,
                    [E("start %d by 14324" % sid, after="pc%d" % n_, before="pec%d" % n_, mn=1,
                       quote="CH%d: %s casts %s %d, due 1-2 s into the fight, then every 7-10 s in melee (`gk:256-506` / 1432410-1432426 `rows:387-402`, "
                             "`rows:599-615`), set %d; on the wire by his entry" % (3 if n_ == 1 else 4 if n_ == 2 else 5, who, sp, sid, n_))],
                    "Cho'Rush, forced to set %d (%s), is pulled as a player and fights One 14 s: %s (CH%d)" % (n_, who, sp, 3 + n_ - 1), step="Set %d" % n_, trash=None, heal_at=(6,))
        p.actions = a + p.actions
        if n_ == 1:
            p.checks.append(E("attack start by 11501 on ", after="pc1", before="pec1", mn=1, quote="CH8: the King joins Cho'Rush's fight within 2.5 s (`gk:240-249` / 1432401 `rows:382`, `:588`)"))
        steps.append(p)
        if n_ == 1:
            near = "return '%s near=' .. (CheckInteractDistance('target', 2) and 'yes' or 'no')"
            rg = refocus("Cho'Rush the Observer") + [
                mark("rg0"), A({"step_back": 20}, "One runs 20 yd away from Cho'Rush, as a player does (his set's spells are not the subject)"), w(5),
                lua(near % "ch6a", "CH6: is he within 11.1 yd (CheckInteractDistance 2)"), mark("rg1"),
                A({"step_back": 20}, "One runs 20 yd farther, past his 30 yd"), w(8),
                lua(near % "ch6b", "CH6: has he closed in (within 11.1 yd)"), mark("rg2")]
            steps.append(Step("Range", "One runs out of melee: Cho'Rush stands and casts from range; past 30 yd he runs back within 30 yd and stands again (CH6)", rg, [
                E("ch6a near=no", "lua", after="rg0", before="rg1", mn=1,
                  quote="CH6: with his victim 5-30 yd off, in sight and his mana at 5 % or more he stands (`gk:325-345` SetCombatMovement(false) / 1432403 cond 429017 "
                        "`rows:384`, `rows:73-76`, `rows:154-155`): One 20 yd away is not caught up"),
                # r325 (i2 06:57:54.613 `move 14324 run to 798.6` -> 06:57:56.750 `stop at 827.8`, about 29 yd from One): the C++ range mode
                # (`gk:325-345`) chases past 30 yd only until he is back within 30 yd, then the range branch stands him again; the rows
                # (1432404 cond 429018) run on to melee (r322 near=yes): a rows defect (A16: the C++ is the measure)
                E("move 14324 run to", "wire", after="rg1", before="rg2", mn=1,
                  quote="CH6: past 30 yd he runs after One (`gk:325-335` SetCombatMovement(true), DoStartMovement / 1432404 cond 429018 `rows:385`)"),
                E("ch6b near=no", "lua", after="rg1", before="rg2", mn=1,
                  quote="CH6: and stands again once within 30 yd, out of melee (`gk:337-345`: 5-30 yd, in sight, mana 5 % or more -> SetCombatMovement(false))")]))
    add("dim-chorush", "Gordok", "Dire Maul: Cho'Rush the Observer -- the drawn set, the three forced sets, his range (CH1-CH6, CH8)", finish(setup, steps), 570,
        ["Measures W2 (at Cho'Rush), CH1-CH6, CH8. CH6 is two steps back as a player (20 yd, then 20 more) after set 1's pull, read by CheckInteractDistance; "
         "the King's own chase of One is no part of it. CH7 (the weapon) is E (D10). Each forced set kills Cho'Rush by a gated `.die` and respawns him (`.respawn`), the first run settles that the respawn leaves the slot."],
        trash="keep", trash_why=trash_keep("Cho'Rush stands beside the King, who joins his fight by design (CH8)"))


# ================================================================ dim-tribute (GD6, GD7, KR5, MZ2-MZ6)
def card_tribute():
    acts, chk = head()
    acts += [lua(LUA_DM, "the card's gossip helpers (a pick by label)"), lua(LUA_TURN, "the quest helper")]
    a, c = stage_and_in("a new instance")
    acts += a
    chk += c
    acts += [say(".go creature 198729", "FALLBACK, setup: Guard Mol'dar's live spot (a random walker; no shut door on the route)"), w(4)]
    acts += lab_proof("Guard Mol'dar") + [MODE, w(0.5)]
    chk += w2_sv([CPP[14326]], "Guard Mol'dar")
    setup = setup_step("Setup: a new Dire Maul instance, a hop to Guard Mol'dar's live spot, the world proof (W2 at Mol'dar)", acts, chk)
    g = [mark("d1")] + kill_named("Guard Mol'dar", 14326, 2, die=True, once=True) + [mark("d1e")] + slot(6, "z6") + slot(10, "z10") + slot_rows(15, "z15")
    s1 = Step("Guards", "Mol'dar dies to a gated GM kill before the tribute: the guard count, slot 6 and slot 10 (GD6)", g, [
        E("hp- 14326 0/", after="d1", before="d1e", mn=1, premise=True, quote="the gated GM kill landed on Guard Mol'dar; otherwise cannot judge"),
        slot_is(6, 4, "z6", "GD6: slot 6 reads 4 after a guard's death, on both: the C++ stores 4 (SPECIAL, `inst:182-193`, `inst:356-363`) and the rows write 4 since dim-rows (1432x68 `rows:440-450`, D31 closed)"),
        slot_is(10, 3, "z10", "GD6: Mol'dar's death sets type 10 DONE (`inst:182-193`, `inst:356-363` / 1432670 `rows:452`)"),
        E("Instance data 15 = 1", "chat", after="z15", before="z15e", mn=1, when=[ROWS_ONLY], when_log="lua",
          quote="GD6: on rows the guard count (slot 15) rose by 1 (`rows:452`); never read on a C++ world"),
        # r336 (w2 Guards / Kreeg NELZE, r334 too: the steps' only `when` clauses were rows-only, so on C++ every guarded clause was n/a and
        # judge.rs when_clause made the step nelze): each rows clause has its C++ twin, `when` rows=no, reading the C++ state it stands for.
        E("Instance data 6 = 4", "chat", after="z6", before="z6e", mn=1, when=[CPP_ONLY], when_log="lua",
          quote="GD6 on C++ (the twin of the rows' slot 15 count): the C++ count is the script's own m_uiGuardAliveCount, no slot; the guard's death "
                "reaches it through type 6 SPECIAL (`inst:182-193` SetData(TYPE_GORDOK_TRIBUTE, SPECIAL), `inst:356-363` --m_uiGuardAliveCount), stored as 4")])
    kr = gm_on() + [say(".go creature 84380", "FALLBACK, setup: Stomper Kreeg's spawn 84380"), w(4), lua("ClearTarget() return 'clear'"), mark("d2")] + \
        kill_named("Stomper Kreeg", 14322, 2, die=True, once=True) + [mark("d2e")] + slot_rows(15, "z15b") + slot(6, "z6k")
    s2 = Step("Kreeg", "Stomper Kreeg dies to a gated GM kill: on rows he counts as a guard (MZ6, D25); on C++ slot 6 after him is recorded (D25 open)", kr, [
        E("hp- 14322 0/", after="d2", before="d2e", mn=1, premise=True, quote="the gated GM kill landed on Stomper Kreeg; otherwise cannot judge"),
        E("Instance data 15 = 2", "chat", after="z15b", before="z15be", mn=1, when=[ROWS_ONLY], when_log="lua",
          quote="MZ6: Kreeg's death counts as a guard's on rows (1432260 `rows:450`, `rows:35-37`); open for the lab on C++ (D25)"),
        E("Instance data 6 = ", "chat", after="z6k", before="z6ke", mn=0, mx=1, when=[CPP_ONLY], when_log="lua",
          quote="MZ6 on C++ (the twin, recorded: D25 stays open): Kreeg is no C++ guard (`inst:182-193` lists Mol'dar, Fengus, Slip'kik, Kromcrush, "
                "Cho'Rush); the base world rule 1432206 sets type 6 SPECIAL at his death; slot 6 after him is recorded, not asserted")])
    kk = gm_on() + [say(".go creature 128489", "FALLBACK, setup: King Gordok's spawn 128489"), w(4), lua("ClearTarget() return 'clear'"), mark("d3")] + \
        kill_named("King Gordok", 11501, 2, die=True, once=True) + [mark("d3e")]
    s3 = Step("King", "King Gordok dies to a gated GM kill: Mizzle comes (the tribute's start)", kk, [
        E("hp- 11501 0/", after="d3", before="d3e", mn=1, premise=True, quote="the gated GM kill landed on King Gordok; otherwise cannot judge"),
        E("seen 14353", after="d3", before="d3e", mn=1, premise=True, quote="Mizzle came (KG4); otherwise the tribute cannot be played")])
    # r327 (w1 Picks12 NELZE: the click answered OutOfRange 07:59:55 UTC, Mizzle not home after the fixed 20 s): the wait is for Mizzle himself
    # within 10 yd (CheckInteractDistance 3), at most 60 s, then 3 s for his last steps onto the spot
    mz = list(GM_OFF) + [say(".go xyz 816.3 481.8 37.3 429", "FALLBACK, setup: Mizzle's home 816.30 481.80 37.30 (his walk is dim-king's)"), w(3),
                         until("if UnitName('target') ~= 'Mizzle the Crafty' then TargetByName('Mizzle the Crafty', true) return false end "
                               "return CheckInteractDistance('target', 3) == 1", every=1, mx=60, c="the wait for Mizzle at his home (his walk from the King)"),
                         w(3)]
    # r325 (w1 `m2 opt=0` 06:42:33, i2 the same): pick 1 opens the second label on the same menu (`inst:972-1000`), and the CloseGossip after
    # it ended that menu; a fresh click shows the first again. Each pair is now one menu: the label, then the next (gossip `then`).
    mz += gossip("Mizzle the Crafty", "What are you talking about", "m1", then="good to be King") + [w(3), mark("m2x")]
    s4 = Step("Picks12", "Mizzle's picks 1 and 2: the player is King of the Gordok 22799 (MZ2)", mz, [
        E("aura+ player 22799", after="m1", before="m2x", mn=1, quote="MZ2: picks 1-2 give King of the Gordok 22799 (`inst:921-962` / gossip 1435300 ...)")])
    tr = gossip("Mizzle the Crafty", "Henchmen? Tribute?", "m3", then="show me the tribute") + [w(4), mark("m4x")] + slot(6, "z6b")
    s5 = Step("Tribute", "Mizzle's picks 3 and 4: the tribute chest by the living guards; slot 6 is DONE (MZ3)", tr, [
        # r327 (i2 Tribute red: the chest came as `go+ 300401 state 1` at 09:31:13.223, the pick at 09:31:11.17): a GO is `go+`, never `seen`
        E("go+ 179564 state", after="m3", before="m4x", mn=1, any_=["go+ %d state" % x for x in range(300400, 300406)],
          quote="MZ3: the tribute chest 179564 (all six alive) or 300400-300405 by the living count (`inst:364-396`, `inst:950-957` / generic 4295011 `rows:954`)"),
        slot_is(6, 3, "z6b", "MZ3: slot 6 = 3 (DONE) after the tribute (`inst:364-396` / `rows:954`)")])
    again = [lua("ClearTarget() return 'clear'"), mark("m5"), click("Mizzle the Crafty"),
             until("return GossipFrame:IsVisible() and true or false", every=1, mx=6),
             lua("return 'm5 tribute=' .. trthas('show me the tribute')"), lua("CloseGossip() return 'closed'"), mark("m5e")]
    s6 = Step("Second", "A second pick shows no tribute (MZ4)", again, [
        E("m5 tribute=0", "lua", after="m5", before="m5e", mn=1, quote="MZ4: the tribute once: `show me the tribute` is not offered again (`inst:366-367` / 229237 `rows:161`)")])
    af = gm_on() + [say(".go creature 84379", "FALLBACK, setup: Guard Fengus's live spot (a walker)"), w(4), lua("ClearTarget() return 'clear'"), mark("d4")] + \
        kill_named("Guard Fengus", 14321, 2, die=True, once=True) + [mark("d4e")]
    s7 = Step("AfterGuard", "A guard dies after the tribute: his line (GD7)", af, [
        E("hp- 14321 0/", after="d4", before="d4e", mn=1, premise=True, quote="the gated GM kill landed on Guard Fengus; otherwise cannot judge"),
        E("Why... Boss.. betray.. us...?", "chat", after="d4", before="d4e", mn=1, quote="GD7: a guard dead after the tribute says 66103 (`inst:1287-1295`, `inst:1569-1577` / 1432x69 `rows:441`)")])
    # r325 (w1 abort `out of range: .go creature 84379 first`, step Loot): Fengus walked on after the hop, so his corpse lies out of the click's reach
    # r327 (i2 abort `no service on creature 84379` at the corpse click): a corpse without loot answers a player's click with nothing, which
    # stops the run; the server's own word is read instead: the corpse's dynamic flags, UNIT_DYNFLAG_LOOTABLE (1) clear
    lt = gm_on() + [say(".go creature 84379", "FALLBACK, setup: onto Guard Fengus's corpse (he walked on after the hop)"), w(3),
                    until("if UnitName('target') ~= 'Guard Fengus' then TargetByName('Guard Fengus') return false end return UnitIsDead('target') == 1",
                          every=0.5, mx=10, c="Guard Fengus's corpse selected"), w(0.5), mark("l0"),
                    say(".npc info", "FALLBACK, a GM read: the corpse's dynamic flags (bit 1: lootable)"), w(2), mark("l0e")]
    s8 = Step("Loot", "The guard's corpse offers no loot after the tribute (GD7; the rows leave none, D12 closed by dim-rows)", lt, [
        E("Dynamic Flags: 0.", "chat", after="l0", before="l0e", mn=1, any_=["Dynamic Flags: %d." % x for x in range(2, 64, 2)],
          quote="GD7: no loot after the tribute: the corpse's dynamic flags have UNIT_DYNFLAG_LOOTABLE (1) clear (`inst:1293`, `inst:1575`); the rows leave no loot either since dim-rows (D12 closed)")])
    # r334 (w2 Quest red: `closed` at 11:05:50 UTC, then `no option task worthy`): gossip() closed his menu before the second pick. The two
    # picks are one menu now (`then`); the second closes the menu and makes him a quest giver (`inst:1691-1694` CLOSE_GOSSIP_MENU + QUESTGIVER /
    # K1 + 11 CLOSE + flags_on `rows`), so a player's fresh click is what shows the quest: a quest frame, or the gossip's available quest.
    kc = list(GM_OFF) + [say(".go creature 56944", "FALLBACK, setup: Captain Kromcrush's spawn"), w(4)] + \
        gossip(56944, "what have you got for me", "k1", then="task worthy of the new king") + [w(2)] + \
        [lua("ClearTarget() return 'clear'", "a fresh pick"), mark("k2c"), click(56944, "the new king clicks Kromcrush again"),
         until("return (GossipFrame:IsVisible() or QuestFrame:IsVisible()) and true or false", every=1, mx=6), w(1),
         lua("local q = GetGossipAvailableQuests() return 'quest=' .. ((QuestFrame:IsVisible() or (GossipFrame:IsVisible() and q)) and 'yes' or 'no')",
             "KR5: his quest is offered (the quest frame, or an available quest in his gossip)"),
         mark("k1x"), lua("HideUIPanel(QuestFrame) CloseGossip() return 'closed'")]
    s9 = Step("Quest", "After the tribute Kromcrush's two picks make him a quest giver: a fresh click offers his quest to the new king (KR5)", kc, [
        E("k1 opt2=1", "lua", after="k1c", before="k1x", mn=1, premise=True,
          quote="the second label `task worthy of the new king` is on his menu after the first pick; otherwise KR5 cannot be judged"),
        E("quest=yes", "lua", after="k2c", before="k1x", mn=1, quote="KR5: after the tribute the picks make him a quest giver and a click shows his quest (`inst:1691-1694` / 14325120 `rows:1336`)")])
    lv = gm_on() + [say(".go xyz %g %g %g 1" % OUTSIDE, "FALLBACK, setup: out of the instance (MZ5)"), w(6), until("return not IsInInstance()", every=1, mx=30),
                    lua("TargetUnit('player') return 'self'"), w(0.5), mark("v0"), say(".list auras", "FALLBACK, a GM read: One's auras"), w(3), mark("v0e")]
    s10 = Step("Leave", "Out of the instance One no longer has King of the Gordok (MZ5; D25: open for the lab)", lv, [
        F("id: 22799", "chat", after="v0", before="v0e", quote="MZ5: leaving the instance removes 22799 (`inst:88`; no rows rule found, D25: open for the lab)"),
        E("Aura", "chat", after="v0", before="v0e", mn=1, premise=True, any_=["id: ", "aura", "No auras"], quote="the `.list auras` reply came; otherwise the silence is not read")])
    add("dim-tribute", "_events", "Dire Maul: the Tribute -- the guards, Kreeg, the King, Mizzle's picks, the chest, after the tribute, leaving (GD6, GD7, KR5, MZ2-MZ6)",
        finish(setup, [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]), 480,
        ["Measures W2 (at Guard Mol'dar), GD6 (slot 6 = 4 on both modes, D31 closed by dim-rows; slot 15 on rows only), GD7, KR5, MZ2-MZ6. The guard kills are gated GM `.die` "
         "hits after a hop to each live spot, the King the same: the shortest legal way to the tribute. MZ5 / MZ6 are open for the lab (D25), not expect_fail. "
         "GD7's loot step is green on both modes: the rows leave no loot after the tribute (D12, closed by dim-rows)."],
        trash="keep", trash_why=trash_keep("the Tribute run is the subject: the guards and the King die by GM kills, the rest of the Gordok yard stays"))


card_zevrim()
card_tendris()
card_alzzin()
card_pusillin()
card_crystals()
card_immolthar()
card_tortheldrin()
card_west_trash()
card_ritual()
card_ritual_second()
card_guards()
card_trap()
card_kromcrush()
card_kromcrush_reavers()
card_brute()
card_king()
card_chorush()
card_tribute()


# ================================================================ writing
WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-dire-maul loaded: i1, i2, w2) and on a rows world (the module not loaded, "
             "`sql/d6/dire_maul_as_rows.sql` applied beside the 1181dev core: i3, w1). The world picks the mode; the card neither cleans nor "
             "switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's first unit says the module's class where the module "
             "runs and CreatureEventAI where the rows do); the mode is then a Lua line `rows=yes|no` and every clause that differs per mode is "
             "judged by it (`when`). W1 (the startup line) is a log read for the lab, not a card clause. A C++ run reads `.debug instancedata` "
             "slots 1-11 only: 12 and up abort a C++ world (IN2, DM2 item 1), so those reads are said and judged on rows only.")
SETUP_WHY = ("the fixed cost of a clean Dire Maul run: out to Kalimdor, `.instance unbind 429`, a new instance, the hop to the subject and the world proof; "
             "a short subject (one cast, one gossip pick) cannot make it smaller")
ROWS_PENDING = ("The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run is a "
                "rows defect (SHEET 8.2 / A16), a red C++ run is a module defect (the DM2 list). A premise that fails is `nelze posoudit`, "
                "not red. Expected reds (SHEET 5) are named in the card: `expect_fail` and the clause quotes.")


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Dire-Maul/dim_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Dire-Maul/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i2 (or i1 / w2). Rows run: i3 (or w1).")
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", ROWS_PENDING):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    if c.companion:
        L.append("companion = [%s]   # the bots of the party; trt's \"Parta\" step brings them in and groups them"
                 % ", ".join("{ name = %s, role = %s }" % (jstr(n), jstr(BOT_ROLE.get(n, c.role))) for n in c.companion))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = %s' % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_reason or SETUP_WHY))
    if c.expect_fail:
        L.append("expect_fail = %s" % tv(c.expect_fail))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "dim"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Dire-Maul"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-dire-maul/",')
    L.append("]")
    L.append('dungeon = "Dire-Maul"')
    L.append("depends = [")
    for d in ["core:modules/mod-dire-maul/", "rows:Dire-Maul", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv([c.lead] + list(c.companion)))
    L.append("group = %s" % ("true" if c.companion else "false"))
    L.append("")
    needs = {"map": 429, "instanced": True, "module": "mod-dire-maul", "exclusive_world": False, "knobs": [],
             "reload": False, "needs_two_bot": "Two" in c.companion}
    L.append("[needs]")
    for k, v in needs.items():
        L.append("%s = %s" % (k, tv(v)))
    L.append("")
    for st in c.steps:
        luaends = set(d.get("before") for d in st.checks if d.get("log") == "lua" and d.get("before"))
        acts2 = []
        for (d, cm) in st.actions:
            if "mark" in d and d["mark"] in luaends and acts2 and "lua" in acts2[-1][0]:
                acts2.append(({"wait": 1}, "margin: the chunk's line lands before the mark"))
            acts2.append((d, cm))
        st.actions = acts2
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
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
    return "\n".join(L).rstrip("\n") + "\n"


def write_card(c):
    put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))


DUNGEON = "Dire-Maul"
RETIRED = ("b108", "a26", "a26c", "a26i3", "a26r", "ar05")  # SHEET 2: removed in ea3ab73cd, their checks carried by the dim-* cards


def update_map(cards):
    """MAP.tsv: only this dungeon's new rows are placed (each after the last row whose (dungeon, group, id) is not greater) and the
    retired ids are dropped; no other row moves (bs_cards.py's update_map)."""
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = [x for x in raw.split(nl) if x != ""]
    head, rows = lines[0], [x.split("\t") for x in lines[1:]]
    mine = {c.cid for c in cards}
    kept = [r for r in rows if r[0] not in mine and r[0] not in RETIRED]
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


def main():
    for c in CARDS:
        write_card(c)
    if "--map" in sys.argv:
        update_map(CARDS)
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
