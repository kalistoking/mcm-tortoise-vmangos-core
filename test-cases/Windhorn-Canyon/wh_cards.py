#!/usr/bin/env python
"""The Windhorn Canyon test cards: the generator of test-cases/Windhorn-Canyon/*/<card>/card.toml (6 cards, ids `wh-*`).

Spec: test-cases/Windhorn-Canyon/SHEET.md (the row ids of section 1 are cited in the quotes, with the module / rows lines; section 5 is the
card plan). One file per planned unit, played on a C++ world (mod-windhorn-canyon loaded: i1, i2, w2) and on a rows world (the module not
loaded, `sql/d6/windhorn_canyon_as_rows.sql` applied: i3, w1). `python wh_cards.py` writes the cards; `--check` writes nothing and exits
1 when a file differs. The helpers up to the line `# ==== Windhorn pieces` are copied from test-cases/Dire-Maul/dim_cards.py (which writes
its cards on import, so it cannot be imported).
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Windhorn-Canyon"
GENERATED_BY = "core:test-cases/Windhorn-Canyon/wh_cards.py"
CHECK_ONLY = "--check" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "wh_floor.tsv"), "test-cases/Windhorn-Canyon/wh_cards.py", check=CHECK_ONLY)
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






def stand_off(yd, why):
    """One, still a GM (no unit sees him), steps back `yd` yards before the pull: the walk-in aggro then comes at range, as a player meets a
    unit he walks up to. trt's step_back is a player's walk (20 yd at most)."""
    return [A({"step_back": yd}, why), w(1.5)]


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



REACH = "return CheckInteractDistance('target', 2) and true or false"


def reach(mx=80):
    """The melee hold walks One in (8 yd steps) until the selected unit is within 11.1 yd (CheckInteractDistance 2, 3D), then a breath
    for the last step: a swing said before One is in reach is refused `range`."""
    return [until(REACH, every=0.5, mx=mx, face=True,
                  c="the hold walks One in until the unit is within 11.1 yd: the swing comes in reach, never before"), w(1.5)]




def timeout_of(seconds):
    return int(math.ceil((seconds * 1.3 + 150) / 10.0)) * 10


def duration_of(seconds):
    return "s" if seconds < 120 else "m" if seconds < 600 else "l" if seconds < 1800 else "x"


def push_window(name, pct, n, plain=False, wait=3.5, p="h"):
    """A health push to pct % between the marks <p><n> (before) / <p><n>e (under) and the window end <p><n>x, `wait` s after the push."""
    return hp_push(name, pct, "%s%s" % (p, n), "%s%se" % (p, n), plain=plain) + [w(wait), mark("%s%sx" % (p, n))]


def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    return out


class Card:
    def __init__(self, cid, group, title, steps, est, header, trash_why, expect_fail=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.header, self.trash_why, self.expect_fail = header, trash_why, expect_fail
        self.timeout = timeout_of(est)


# ==== Windhorn pieces
MODE = lua("return 'rows=' .. (trtRows and 'yes' or 'no')",
           "the world's mode, read from W2's reply (the rows answer CreatureEventAI): recorded; no clause of these cards differs by mode")
# Thousand Needles (map 1), above the Windhorn Canyon exit target -5126.2 -3532.5 4.5 (a49c:66). FD2: that z is 211 yd under the server's
# floor there (the terrain 215.81, no model in the column; game_tele 945 -42.80 is 42.8 yd under its terrain too), so the hop is on the terrain
# top (_common/floor.py): any map-1 point outside does for `.instance unbind 820`, the next hop is `.go creature` into the canyon.
OUTSIDE = (-5126.2, -3532.5, FLOOR.z(1, -5126.2, -3532.5, 215.8, "OUTSIDE"))
SAME_LEVEL = "same-level ok"


def into(guid, spot, nm, tag, why):
    """The one hop to the subject (across maps: a 10 s load) and the same-level premise (|dz| < 3, 2D distance <= 15 yd), the pattern of
    `_common/setup_clear.py` at_subject, with the wait a map change needs."""
    mk = "as" + tag
    acts = [say(".go creature %d" % guid, why), w(10), mark(mk),
            lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"),
            w(0.3), say(".gps", "FALLBACK, a GM read: One's place after the hop"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY and trtGZ) then return 'same-level noread' end "
                "local dz = math.abs(trtGZ - %g) local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) "
                "local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= 15 then return '%s ' .. t end return 'same-level off ' .. t" % (spot[2], spot[0], spot[1], SAME_LEVEL),
                "the same-level read: One on %s's level (|dz| < 3) within 15 yd (2D), so the pull needs no walk-in" % nm),
            mark(mk + "e")]
    chk = [E(SAME_LEVEL, "lua", after=mk, before=mk + "e", mn=1, premise=True,
             quote="One stands on %s's level (|dz| < 3 yd) within 15 yd of it after the one teleport (`.go creature %d`); otherwise the pull "
                   "would be a walk over slopes, not the subject" % (nm, guid))]
    return acts, chk


def wh_setup(text, guid, spot, nm, classes):
    """The Setup (SHEET 4): the helpers, level 60, a health buffer, `.god on`, out to Thousand Needles, `.instance unbind 820`, the one hop to
    the subject with its same-level premise, and the world proof (W2: `.npc aiinfo` at the subject, the class names the world)."""
    acts, chk = head()
    acts += [say(".god on", "FALLBACK, setup: god mode (SHEET 4): every hit still lands down to 1 HP, only the kill is skipped"), w(1),
             say(".go xyz %g %g %g 1" % OUTSIDE, "FALLBACK, setup: out of the canyon to Thousand Needles, the way the old a49 cards went in"), w(7),
             mark("ub"), say(".instance unbind 820", "FALLBACK, setup: a fresh Windhorn Canyon instance (the a49 cards did the same unbind)"),
             w(2), mark("ube")]
    chk += [E("instances unbound", "chat", after="ub", before="ube", mn=1, premise=True,
              quote="`.instance unbind 820` answered: the next hop opens a fresh instance of the canyon; otherwise a used instance (a dead boss) would be judged")]
    a, c = into(guid, spot, nm, "", "FALLBACK, setup: the one hop to %s's spawn %d (the walk in is not the subject); .go creature follows a pathing unit" % (nm, guid))
    acts += a
    chk += c
    acts += lab_proof(nm) + [MODE, w(0.5)]
    chk += w2_sv(classes, nm)
    return setup_step(text, acts, chk)


def gps_at(tag, name, spot, tol, what):
    """A unit's place by the GM `.gps` on the selection: Lua says `<tag> at-spawn d=<d>` when it is within `tol` yd (2D) of `spot`."""
    acts = [pick(name, every=0.5, mx=16), w(0.5),
            lua("trtGX = nil trtGY = nil return 'sel'", "the unit's place: the GM `.gps` reads the selection"),
            mark(tag), say(".gps", "FALLBACK, a GM read: %s's place" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) "
                "return '%s ' .. ((d <= %g) and 'at-spawn' or 'off-spawn') .. ' d=' .. string.format('%%.2f', d)" % (spot[0], spot[1], tag, tol)),
            w(1), mark(tag + "e")]
    chk = [E("%s at-spawn" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s stands on its spawn (within %g yd by `.gps`), so the places the card reads are counted from there" % (what, tol))]
    return acts, chk


def kill_prem(mk, me, entry, what):
    return E("hp- %d 0/" % entry, after=mk, before=me, mn=1, premise=True,
             quote="the gated GM kill of %s landed (FALLBACK); otherwise cannot judge" % what)


WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-windhorn-canyon loaded: i1, i2, w2) and on a rows world (the module not loaded, "
             "`sql/d6/windhorn_canyon_as_rows.sql` applied beside the 1181dev core: i3, w1). The world picks the mode; the card neither cleans nor "
             "switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's first unit says the module's class where the module runs "
             "and CreatureEventAI where the rows do). W1 (the module's startup line) is a log read for the lab, not a card clause. The Setup is the "
             "shortest legal way to the subject: `.god on`, out to Thousand Needles, `.instance unbind 820`, one hop (`.go creature`) to the spawn.")
ROWS_PENDING = ("The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run is a rows "
                "defect (SHEET 8.2, R1-R3), a red C++ run is a module defect (the WH2 list). A premise that fails is `nelze posoudit`, not red. "
                "Expected reds are named in the card: `expect_fail` and the notes.")
SETUP_WHY = ("the fixed cost of a clean Windhorn Canyon run: out to Thousand Needles, `.instance unbind 820`, a new instance, the hop to the subject "
             "and the world proof; a short subject cannot make it smaller")


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Windhorn-Canyon/wh_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Windhorn-Canyon/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i2 (or i1 / w2). Rows run: i3 (or w1).")
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", ROWS_PENDING):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "keep"')
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(SETUP_WHY))
    if c.expect_fail:
        L.append("expect_fail = %s" % tv(c.expect_fail))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "wh"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Windhorn-Canyon"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-windhorn-canyon/",')
    L.append("]")
    L.append('dungeon = "Windhorn-Canyon"')
    L.append("depends = [")
    for d in ["core:modules/mod-windhorn-canyon/", "rows:Windhorn Canyon", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["One"]')
    L.append("group = false")
    L.append("")
    L.append("[needs]")
    L.append("map = 820")
    L.append("instanced = true")
    L.append('module = "mod-windhorn-canyon"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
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


CARDS = []


def add(cid, group, title, steps, est, header, trash_why, expect_fail=None):
    CARDS.append(Card(cid, group, title, steps, est, header, trash_why, expect_fail))


# ================================================================ wh-narlgom, wh-narlgom-evade
NG = "Bonespeaker Narlgom"
NG_SPOT = (-7642.72, -3646.20, 223.37)
NG_GUID, RO_GUID = 2592916, 2592917
AN = "aura- 62785 51187"  # the channel's end on Rotag: the first wire line of his aggro (a caster's `attack start` is not relied on)
NG_CLASS = "boss_bonespeaker_narlgomAI"
NG_TRASH = ("the card plays at one spot (Narlgom's spawn, reached by one hop) and keeps the trash: Champion Rotag lies there, immune to players, and "
            "nothing else of the canyon is near; no window reads an entry but the card's own")


def ng_pull(p="p", a="a", pe="pe", hold=5):
    """The pull as a player (SHEET 5.1) from a step back, anchored on the channel's end, the first wire line of the aggro."""
    return back_off(NG) + engage_here(NG, 62780, mk=p, ma=a, first=AN) + [w(hold), mark(pe)]


def ng_windows(a="a"):
    return [Wn("NG4", 62780, 11445, 0, 3, "Bone Armor 11445 on himself at 0-1 s (`nar:18`, `nar:69-78` / 6278003 `rows:63`, `rows:86`)", al=AN),
            Wn("NG5", 62780, 57747, 0, 4, "Rain of Fire 57747 at his victim at 1-2 s (`nar:19`, `nar:80-89` / 6278004 `rows:64`, `rows:87`)", al=AN)]


def card_narlgom():
    setup = wh_setup("Setup: a new Windhorn Canyon instance, one hop to Narlgom, the world proof (W2 at Narlgom)", NG_GUID, NG_SPOT, NG, [NG_CLASS])
    # Idle: Rotag lies beside him (RO1, eyes), a player beside Rotag is not attacked (RO2), the idle channel (NG1)
    idle = (gm_on() +
            [say(".go creature %d" % RO_GUID, "FALLBACK, setup: beside Champion Rotag (10.5 yd from Narlgom), the way the a49 cards stood"), w(6)] +
            list(GM_OFF) +
            [lua("return 'rn: One stands beside Rotag as a player'", "the moment One is a player beside Rotag (a real event for the window)"), mark("rn"), w(10),
             lua("return 'rn combat=' .. tostring(UnitAffectingCombat('player'))", "RO2: One's own combat flag after 10 s beside Rotag (1.12: 1 or nil)"),
             w(2), A({"shot": "ng_idle"}), w(1)] +
            gm_on() +
            [say(".go creature %d" % NG_GUID, "FALLBACK, setup: back to Narlgom's spawn; the idle channel started before One came, so Narlgom is killed and respawned to read its start"), w(5),
             mark("k")] + kill_named(NG, 62780, 2, die=True, once=True) + [mark("ke"),
             pick(NG, every=0.5, mx=16, ), w(0.5),
             mark("rs"), say(".respawn", "FALLBACK: `.respawn` of the selected corpse, the rules' OOC timer then counts from the respawn"), w(9), mark("rse")])
    s1 = Step("Idle", "Narlgom out of combat channels on Rotag; Rotag lies and does not attack the player beside him (NG1, RO1, RO2)", idle, [
        E("rn combat=nil", "lua", after="rn", within=14, mn=1,
          quote="RO2: Champion Rotag does not attack a player who stands beside him: after 10 s One is not in combat (immune to players, REACT_PASSIVE `nar:152`, `nar:156-157` / NO_AGGRO, no melee `rows:29`, `rows:91-92`)"),
        kill_prem("k", "ke", 62780, "Narlgom (to read the idle channel's start again)"),
        E("start 51187 by 62780", after="rs", before="rse", mn=1,
          quote="NG1: Narlgom out of combat casts Targeted Arcane Channeling 51187 at Rotag within seconds of his respawn (first at 1 s, 5 s after a take, 1 s after a failure) "
                "(`nar:20`, `nar:50-53`, `nar:95-122` / 6278005 `rows:65`, `rows:88-89`); a first-run guess: the channel started before One came, so it is read after a respawn"),
        EYES("ng_idle", "RO1: Rotag lies dead-looking at his spawn and a beam from Narlgom ends on him (no wire field for the stand state) (`nar:150-153`, addon stand 7 `w0608:142` / 6278501 `rows:67`, `rows:93`)")])
    pull = ng_pull()
    s2 = Step("Pull", "Narlgom is pulled as a player: the channel stops, the aggro line, Bone Armor and Rain of Fire (NG2-NG5); Rotag does not fight (RO2)", pull, [
        E(AN, after="p", before="pe", mn=1,
          quote="NG2: at aggro the channel stops: 51187 leaves Rotag (`nar:26-27`, `nar:124-134` / 6278001 `rows:61`, `rows:79-82`)"),
        E("My powers will lead us to victory!", "chat", after="p", before="pe", mn=1, mx=1,
          quote="NG3: Narlgom's aggro line, once (`nar:28`, `h:31` / `rows:83`, text `rows:36`)")] + ng_windows() + [
        F("Champion Rotag hits you", "combat", after="p", before="pe",
          quote="RO2: Champion Rotag never fights One in the pull (`nar:152`, `nar:156-157` / `rows:91-92`)")])
    # r349 (w1-20261109-180803 rows, w2-20261109-180803 C++): the half shot faced Narlgom and the spirit; Rotag, 10.5 yd off, was out of
    # the frame on both worlds, so RO1 could not be read. One now selects Rotag and turns to him (a face sets its own camera distance,
    # so the zoom-out comes after it, right before the shot).
    half = ([mark("hs")] + heal() + [pick_alive(NG, every=0.5, mx=16)] + push_window(NG, 45, 1, wait=22) +
            [pick("Champion Rotag", every=0.5, mx=16), w(0.5), FACE,
             lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(1),
             A({"shot": "ng_half"}, "Rotag lying at his spot in the middle of the frame, the spirit fighting One"), w(1)])
    s3 = Step("Half", "Narlgom under 50 %: Summon Rotag, the line, the spirit appears and fights the player; Rotag lies on (NG6, NG7, SP2, SP1 read)", half, [
        E("start 42004 by 62780", after="h1", before="h1x", mn=1, mx=1,
          quote="NG6: under 50 % Narlgom casts Summon Rotag 42004, once per fight (`nar:59-67` / 6278002 HP 49 `rows:62`, `w1102:51`, `rows:84`)"),
        E("The Windhorn were just a nuisance!", "chat", after="h1", before="h1x", mn=1, mx=1,
          quote="NG6: the half line, once (`h:32` / TALK `rows:85`)"),
        E("seen 61410 hp", after="h1", before="h1x", mn=1, mx=1,
          quote="NG7: the Spirit of Champion Rotag 61410 appears, one (42004: summon wild 61410, `spl:24096`; its cast time is a first-run read, the window runs to the step's end)"),
        E("Spirit of Champion Rotag hits you", "combat", after="h1", before="h1x", mn=1,
          quote="SP2: the spirit fights the player (faction 16, EventAI, no spell list `w0608:96`)"),
        Rec("SP1", "I have returned...", 0, 0, "h1", "the spirit's spawn line (recorded, an info read: a summon's spawn rule may fire before the object is added, SHEET 7 point 1)", before="h1x"),
        F("Champion Rotag hits you", "combat", after="hs", before="h1e",
          quote="RO2: Champion Rotag still never fights One while the spirit does (`nar:152` / `rows:91-92`)"),
        EYES("ng_half", "RO1: Rotag still lies at his spot while his spirit fights (`nar:150-153` / `rows:93-94`)")])
    s4 = Step("Death", "Narlgom dies to a gated GM kill: his death line (NG8)", boss_kill(NG, 62780, die=True, hold=4), [
        kill_prem("d", "de", 62780, "Narlgom"),
        E("I do not fear death... I embrace it...", "chat", after="d", before="de", mn=1, mx=1,
          quote="NG8: Narlgom's death line, once (`nar:31-34` / 6278006 `rows:66`, `rows:90`)")])
    add("wh-narlgom", "Narlgom", "Windhorn Canyon: Bonespeaker Narlgom and Champion Rotag -- the channel, the aggro, the timers, the half, the death (W2, NG1-NG8, RO1, RO2, SP1, SP2)",
        finish(setup, [s1, s2, s3, s4]), 200,
        ["Measures W2 (at Narlgom), NG1-NG8, RO1 (eyes), RO2, SP2; SP1 is a recorded read (min 0). RO3 has no card (no player act puts the immune Rotag in combat). "
         "Both modes are expected green. First-run guesses: (1) NG1: Narlgom is killed and respawned in the Idle step because his channel started before One came; the "
         "`start 51187` line after the respawn is the read (the rows OOC rule counts from the respawn: 1 s, `rows:65`); (2) the pull is anchored on `aura- 62785 51187`, the "
         "wire line the a49 cards used, because a caster may send no `attack start`; (3) NG7: the spirit's cast time (SHEET 7 point 5): its window runs to the step's end; "
         "(4) NG4 / NG5 use windows a+0..a+3 / a+0..a+4 from the channel's end: the first casts are at 0-1 s and 1-2 s after the aggro."],
        NG_TRASH)


def card_narlgom_evade():
    setup = wh_setup("Setup: a new Windhorn Canyon instance, one hop to Narlgom, the world proof (W2 at Narlgom)", NG_GUID, NG_SPOT, NG, [NG_CLASS])
    s1 = Step("Pull", "Narlgom is pulled and pushed under 50 %: the first Rotag summon happens (the flag NG10 re-arms)",
              ng_pull() + [mark("hs")] + heal() + [pick_alive(NG, every=0.5, mx=16)] + push_window(NG, 45, 1, wait=10), [
                  E(AN, after="p", before="h1x", mn=1, premise=True,
                    quote="Narlgom is pulled (the channel stops: `aura- 62785 51187`); otherwise the evade cannot be judged"),
                  E("start 42004 by 62780", after="h1", before="h1x", mn=1, premise=True,
                    quote="the first Summon Rotag 42004 was cast under 50 % (`nar:59-67` / 6278002 `rows:62`); NG10 then reads that it comes again")])
    near = ("local n = '%s' if UnitName('target') ~= n then TargetByName(n, true) return false end "
            "if trtGX and math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) < 5 then return true end trtGX = nil return false" % (NG, NG_SPOT[0], NG_SPOT[1]))
    home = ("local n = '%s' if UnitName('target') ~= n then TargetByName(n, true) return false end "
            "if trtGX and math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) < 1.5 then return true end trtGX = nil return false" % (NG, NG_SPOT[0], NG_SPOT[1]))
    ev = ([A({"step_back": 15}, "a player's walk away from Narlgom, out of reach"), w(1.5), mark("e"), say(".gm on", "FALLBACK: One is a GM, no unit may attack him: Narlgom evades"), w(1),
           lua("trtGX = nil return 'home read'")] +
          [until(near, every=0.4, mx=100, sayc=".gps", mk="near", c="Narlgom is selected and his `.gps` read every 0.4 s until he stands within 5 yd of his spawn (the run home: the channel comes 1 s after he arrives)"),
           until(home, every=0.4, mx=60, sayc=".gps", mk="hom", c="and on until he stands within 1.5 yd of his spawn (home)")] +
          [w(10), mark("homx")])
    s2 = Step("Evade", "One leaves reach as a GM, Narlgom evades; the channel comes back only at home (NG9)", ev, [
        F("start 51187 by 62780", after="e", before="near",
          quote="NG9: no channel on the run home (from the evade to 5 yd from the spawn) (`JustReachedHome` allows it again after 1 s, not allowed from the aggro to home `nar:26`, `nar:36-40`); rows: the OOC rule keeps counting on the way (`CreatureEventAI.cpp:1755-1773`), D5, red expected if it fires"),
        E("start 51187 by 62780", after="near", before="homx", mn=1,
          quote="NG9: the channel at Rotag starts again at home, 1 s after he arrives (the window opens 5 yd from home) (`nar:36-40` / `Reset` re-arms the OOC rule at 1 s `CreatureEventAI.cpp:1110-1140`, 6278005 `rows:65`)")])
    again = (engage_here(NG, 62780, mk="p2", ma="a2", first=AN) + [w(3), mark("hs2")] + heal() + [pick_alive(NG, every=0.5, mx=16)] +
             push_window(NG, 45, 2, wait=16))
    s3 = Step("Again", "Pulled again and pushed under 50 %: the half line and the Rotag summon come again (NG10)", again, [
        E(AN, after="p2", before="h2x", mn=1, premise=True,
          quote="Narlgom is pulled again (the channel stops once more); otherwise the second half cannot be judged"),
        E("The Windhorn were just a nuisance!", "chat", after="h2", before="h2x", mn=1, mx=1,
          quote="NG10: the half line comes again after the evade (`nar:21` Reset clears the flag / a non-repeatable rule re-arms at EnterCombat `CreatureEventAI.cpp:1281-1310`)"),
        E("start 42004 by 62780", after="h2", before="h2x", mn=1, mx=1,
          quote="NG10: Summon Rotag 42004 is cast again (`nar:21`, `nar:59-67` / 6278002 `rows:62`)"),
        E("seen 61410 hp", after="h2", before="h2x", mn=1,
          quote="NG10: a new Spirit of Champion Rotag 61410 appears (the summon again)")])
    add("wh-narlgom-evade", "Narlgom", "Windhorn Canyon: Bonespeaker Narlgom's evade -- the channel only at home, the half summon again (W2, NG9, NG10)",
        finish(setup, [s1, s2, s3]), 220,
        ["Measures W2, NG9, NG10. The SHEET's Evade and Home steps are one step: a window cannot cross a step, and the channel comes 1 s after Narlgom is home. "
         "Home is read by `.gps` on the selected Narlgom every 0.4 s: mark `near` at 5 yd from his spawn, `hom` within 1.5 yd; the forbid runs e..near, the expect near..end (the channel comes 1 s after he arrives, and the poll lags 1-2 s). A Narlgom that never left stands near at once and the forbid window is then empty. "
         "NG9's forbid may be red on rows (D5, R3: the rows' OOC rule counts on the walk home); no expect_fail, since whether it fires is lab point 3 of SHEET 7. "
         "The first Rotag spirit lives on into the second fight: NG10 counts a new `seen 61410`."],
        NG_TRASH)


# ================================================================ wh-shalk
SK = "Chieftain Shalk Blackwind"
SK_SPOT = (-7511.33, -3797.62, 285.04)
BGD = "Blackwind Bloodguard"


def card_shalk():
    setup = wh_setup("Setup: a new Windhorn Canyon instance, one hop to Shalk, the world proof (W2 at Shalk)", 2593030, SK_SPOT, SK, ["boss_chieftain_shalk_blackwindAI"])
    s1 = Step("Pull", "Shalk is pulled as a player: the aggro line, Berserker Charge and the Flame of Shalk (SH1, SH7, SH8)",
              back_off(SK) + engage_here(SK, 62782) + [w(18), mark("pe")], [
                  E("You challenge the chieftain of the Blackwind? So be it.", "chat", after="p", before="pe", mn=1, mx=1,
                    quote="SH1: Shalk's aggro line, once (`wc:24-27`, `h:38` / 6278201 `rows:71`, `rows:98`)"),
                  Wn("SH7", 62782, 19471, 0, 3, "Berserker Charge 19471 at a random hostile at 0-2 s (his spell list `w0608:2908`, `:2914-2918`, run by `wc:79` / EventAI)"),
                  Wn("SH8", 62782, 41121, 10.5, 13.5, "Flame of Shalk 41121 begun at init 11-13 s (his spell list `w0608:2908`; a rows tick may add 0.5 s)"),
                  # r349 (w1-20261109-180803 rows, w2-20261109-180803 C++): the Flame came at a+11.6 / a+11.7 and landed `Resist` on One both times;
                  # Shalk is level 29 (`w0510:1882`), One 60: the spell hit chance is 94 - (31 - 2) * 7 < 1 (`Object.cpp:4071-4079`), so the aura
                  # is never the read; the SpellGo is (hit or resist, the cast is the spell list's).
                  T(att(62782), "spell 41121 by 62782 ", 12.5, 4, _q("SH8", "Flame of Shalk 41121 goes off after its 2 s cast: the SpellGo `spell 41121 by 62782` "
                                                                      "(hit or Resist: One is level 60, Shalk 29, `Object.cpp:4071-4079`; the aura 41121 `spl:23696` is not read)", 12.5, 16.5))])
    half = [mark("hs")] + heal() + [pick_alive(SK, every=0.5, mx=16)] + push_window(SK, 45, 1, wait=22)
    s2 = Step("Half", "Shalk under 50 %: the line, one Blackwind Bloodguard comes, calls out and attacks the player (SH2-SH5)", half, [
        E("The Grimtotem will endure!", "chat", after="h1", before="h1x", mn=1, mx=1,
          quote="SH2: Shalk's half line, once (`wc:36-38` / 6278202 HP 49 `rows:72`, `w1102:52`, `rows:99`)"),
        E("seen 62771 hp", after="h1", before="h1x", mn=1, mx=1,
          quote="SH3: one Blackwind Bloodguard 62771 appears at -7546.97 -3762.46 (`wc:40-43` / TEMP_SUMMON 62771 `rows:100`)"),
        E("Chieftain I come to your aid!", "chat", after="h1", before="h1x", mn=1, mx=1,
          quote="SH4: the Bloodguard calls out, once (`wc:45`, `h:40` / generic 6277105 on the summon `rows:100`, `rows:107`)"),
        E("target 62771 -> player", after="h1", before="h1x", mn=1,
          quote="SH5: the Bloodguard attacks One, Shalk's only attacker (`wc:47-48` / attack target 4, random hostile `rows:100`)"),
        E("Blackwind Bloodguard hits you", "combat", after="h1", before="h1x", mn=1,
          quote="SH5: the Bloodguard's melee reaches One (`wc:47-48` / `rows:100`)")])
    rit = [mark("hs2")] + heal() + [pick_alive(BGD, every=0.5, mx=16)] + push_window(BGD, 40, 2, wait=6)
    s3 = Step("Ritual", "The Bloodguard under 50 %: Bloodguard Ritual (BG1)", rit, [
        E("start 36732 by 62771", after="h2", before="h2x", mn=1,
          quote="BG1: the Bloodguard casts Bloodguard Ritual 36732 under 50 % (base 6277101 `w0608:2754`, `:2789`, the same base on both worlds)")])
    s4 = Step("Death", "Shalk dies to a gated GM kill: his death line (SH6)", boss_kill(SK, 62782, die=True, hold=4), [
        kill_prem("d", "de", 62782, "Shalk"),
        E("My death means little... the Grimtotem shall not be defeated...", "chat", after="d", before="de", mn=1, mx=1,
          quote="SH6: Shalk's death line, once (`wc:29-32` / 6278203 `rows:73`, `rows:101`)")])
    add("wh-shalk", "Shalk", "Windhorn Canyon: Chieftain Shalk Blackwind and the Blackwind Bloodguard -- the lines, the charge, the Flame, the half, the ritual (W2, SH1-SH8, BG1)",
        finish(setup, [s1, s2, s3, s4]), 200,
        ["Measures W2 (at Shalk), SH1-SH8, BG1. SH9 (the Flame comes off in water) is E: there is no deep water near Shalk (a49c:32-33), the maintainer accepted swim depth on both "
         "worlds (D3). SH10 (the half again after an evade) is U, by source equal. Both modes are expected green. The Bloodguard stands 50 yd from Shalk and runs in: its windows run "
         "to the push's end (22 s)."],
        "the card plays at one spot (Shalk's spawn, reached by one hop) and keeps the trash: no unit stands within 30 yd of him (a49c), and no window reads an entry but the card's own")


# ================================================================ wh-storm-guardian
SG = "Storm Guardian"
SG_SPOT = (-7641.33, -3397.38, 241.013)
SG_CORNERS = [(SG_SPOT[0] + 1.5, SG_SPOT[1]), (SG_SPOT[0] - 0.75, SG_SPOT[1] + 1.3), (SG_SPOT[0] - 0.75, SG_SPOT[1] - 1.3)]


def grid(x, y, steps=2):
    """The wire's one-decimal `at x y ` text for every point within 0.1 * steps yd of (x, y)."""
    out = []
    for i in range(-steps, steps + 1):
        for j in range(-steps, steps + 1):
            out.append("/498 at %.1f %.1f " % (round(x, 1) + i * 0.1, round(y, 1) + j * 0.1))
    return out


def sg_respawn(tag):
    """The corpse is selected by name (a corpse passes TargetByName) and `.respawn`ed: the guardian stands on his spawn again."""
    return [pick(SG, every=0.5, mx=16), w(0.5), say(".respawn", "FALLBACK: `.respawn` of the selected corpse, the guardian stands on his spawn again"), w(4)]


def card_storm_guardian():
    setup = wh_setup("Setup: a new Windhorn Canyon instance, one hop to the Storm Guardian, the world proof (W2 at the guardian)", 2593792, SG_SPOT, SG, ["npc_windhorn_storm_guardianAI"])
    s1 = Step("Pull", "The Storm Guardian is pulled as a player: Thrash (SG1)", back_off(SG) + engage_here(SG, 62865) + [w(4), mark("pe")], [
        Wn("SG1", 62865, 3391, 0, 3, "Thrash 3391 at 0-2 s (its spell list `w0608:2911`, run by `ScriptedAI::UpdateAI` / EventAI)")])
    s2 = Step("Death", "The Storm Guardian dies to a plain GM hit: three Storm Residues appear and attack the killer (SG2, SG3)",
              boss_kill(SG, 62865, mk="d", me="de", hold=4, plain=True) + gm_on(), [
        kill_prem("d", "de", 62865, "the Storm Guardian"),
        E("seen 62866 hp", after="d", before="de", mn=3, mx=3,
          quote="SG2: three Storm Residues 62866 (498 hp) appear at its death (`wc:94-120` / three DEATH rules 6286501-03, TEMP_SUMMON 62866 `sg:24-26`, `sg:32-34`)"),
        E("target 62866 -> player", after="d", before="de", mn=3,
          quote="SG3: each Residue attacks the killer, One (`wc:96-98`, the random branch is dead, `Unit.cpp:1418` / the provided target `sg:32-34`)")])
    ga, gc = gps_at("g2", SG, SG_SPOT[:2], 0.3, "the respawned Storm Guardian")
    places = [mark("rs2")] + sg_respawn("2") + ga + [mark("d2")] + kill_named(SG, 62865, 1, plain=True) + [w(4), mark("d2e")]
    c4 = [gc[0], kill_prem("d2", "d2e", 62865, "the Storm Guardian (the second kill)")]
    for i, (cx, cy) in enumerate(SG_CORNERS, 1):
        g = grid(cx, cy)
        c4.append(E(g[0], after="d2", before="d2e", any_=g[1:], mn=1,
                    quote="SG4: Residue %d stands 1.5 yd from the corpse at the corner (%.2f, %.2f) of the triangle (+1.5, 0), (-0.75, +1.3), (-0.75, -1.3) in world axes, "
                          "+-0.2 yd on the wire's one-decimal `seen ... at x y` (`wc:100-115` / polar 1.5 yd from the facing, ac4w dataint 327682, `sg:11-13`, `sg:32-34`; D1, R1)"
                          % (i, cx, cy)))
    s3 = Step("Places", "The guardian is respawned and killed again: where the three Residues stand (SG4)", places, c4)
    des = ([w(20, "the Residues of the Places kill despawn 300 s after it, well before this step's window")] + sg_respawn("3") +
           [stamp("trtD"), mark("d3")] + kill_named(SG, 62865, 1, plain=True) + [hold_until("trtD", 314), mark("d3e")])
    s4 = Step("Despawn", "A third kill, One a GM and never swinging: the Residues of that kill despawn after 300 s out of combat (SG5; the timer runs only out of combat)", des, [
        kill_prem("d3", "d3e", 62865, "the Storm Guardian (the third kill)"),
        E("gone 62866", after="d3", anchor="hp- 62865 0/", plus=298, within=8, mn=3,
          quote="SG5: the three Residues of the third kill despawn 300 s after the death, still alive (TIMED_OR_DEAD_DESPAWN 300000 `wc:115` / despawn type 1, 300000 `sg:32-34`)")])
    add("wh-storm-guardian", "_dungeon", "Windhorn Canyon: the Storm Guardian and its Storm Residues -- Thrash, three Residues on the killer, their places, their despawn (W2, SG1-SG5)",
        finish(setup, [s1, s2, s3, s4]), 420,
        ["Measures W2 (at the guardian), SG1-SG5. Expected red: the Places step on rows (SG4, D1: the rows put the Residues polar 1.5 yd from the facing (ac4w), not on the world-axis triangle) until R1; "
         "`expect_fail` names it on i3 and w1; a green rows Places step means R1 is in. The kill is the plain GM hit `.damage` (not `.die`), so One is the killer (SG3). One goes GM (`.gm on`) right after the Death step's kill and stays so through Places and Despawn: the Residues then cannot fight him, leave combat, and the 300 s despawn timer runs only out of combat (TemporarySummon.cpp:124-146); SG2 / SG3 are read before that with GM off. "
         "The guardian is killed three times (Death, Places, Despawn): a window cannot cross a step, so every step owns a kill; the corpse is selected by name and `.respawn`ed, "
         "and the Places step first reads its `.gps` (premise: within 0.3 yd of the spawn). SG4 reads the wire's `seen 62866 ... at x y` (the create block's place, one decimal), "
         "a first-run guess: the numbers are compared as text variants +-0.2 yd. The Deathtotem 62777 seven yards off joins the fight; the Residues live on, never killed. "
         "SG5's third kill is the only one whose despawn is read (a 20 s wait first lets the Places Residues go): the window catches the d3 three."],
        "the card plays at one spot (the guardian's spawn, reached by one hop) and keeps the trash: a Deathtotem 62777 stands 7 yd away and joins the first fight (One is a GM from the Death step's end), and no window reads an entry but the card's own",
        expect_fail={"i3": ["Places"], "w1": ["Places"]})


# ================================================================ wh-lords
LORDS = [
    # name, entry, guid, spot, aggro, half, death, spell-any, window end, rid
    ("Pathun Duskhide", 62779, 2592763, (-7529.0, -3583.34, 149.393), "This canyon will make for excellent hunting!", "You shall be crushed!", "I travel to the great beyond...",
     [6266, 14030, 11554], 6, "BA1"),
    ("Prophet Stormhoof", 62781, 2592951, (-7626.37, -3681.18, 239.232), "Our destiny has been foretold!", "I have seen the future, and it is your death!", "My sight, has left me!",
     [11672, 11712, 57748], 9, "BA3"),
    ("Ambassador Vortalus", 62783, 2592831, (-7669.3, -3640.94, 197.73), "Behold the howling wind!", "We seek unity...", "Disperse...",
     [22355, 6982], 8, "BA4"),
    ("Walgan Bloodcaller", 62784, 2592840, (-7743.35, -3397.38, 194.797), "Be destroyed by my hands!", "Enough!", "This cannot... be...",
     [16044, 16727], 10, "BA5"),
]
LORD_SRC = {"BA1": "`w0608:2701-2703`, `:2716-2718`, `:2906`", "BA3": "`w0608:2704-2706`, `:2719-2721`, `:2907`",
            "BA4": "`w0608:2707-2709`, `:2722-2724`, `:2759`, `:2794`, `:2909`", "BA5": "`w0608:2710-2712`, `:2725-2727`, `:2760`, `:2795`, `:2910`"}


def lord_step(i, name, entry, guid, spot, aggro, half, death, spells, win, rid, first):
    t = "%d" % i
    acts = [] if first else gm_on() + hop(guid, "to %s's spawn %d (the walk is not the subject)" % (name, guid))
    acts += back_off(name) + engage_here(name, entry, mk="p" + t, ma="a" + t) + [w(win + 1), mark("pe" + t)]
    src = LORD_SRC[rid]
    chk = [E(aggro, "chat", after="p" + t, before="pe" + t, mn=1, mx=1,
             quote="%s: %s's aggro line, once (broadcast text, %s / the same rule on the rows world, the base EventAI)" % (rid, name, src)),
           T(att(entry), "start %d by %d" % (spells[0], entry), 0, win, "%s: one cast of %s's spell list (%s) in a+0..a+%d (the list's initial delays, my inference from the list rows; a window, not a timing claim) (%s)"
             % (rid, name, " / ".join(str(s) for s in spells), win, src), since="p" + t, mn=1,
             any_=["start %d by %d" % (s, entry) for s in spells[1:]])]
    h1 = "h" + t + "1"
    acts += [pick_alive(name, every=0.5, mx=16)] + push_window(name, 45, t + "1", wait=6)
    chk.append(E(half, "chat", after=h1, before=h1 + "x", mn=1, mx=1,
                 quote="%s: %s's half line under 50 %%, once (%s)" % (rid, name, src)))
    if entry == 62783:
        chk.append(E("spell 36578 by 62783", after=h1, before=h1 + "x", mn=1,
                     quote="BA4: Ambassador Vortalus casts Engulfing Vortex 36578 (a triggered cast: SpellGo, no start) under 50 %% (`w0608:2759`, `:2794`)"))
    if entry == 62784:
        h2 = "h" + t + "2"
        acts += push_window(name, 12, t + "2", wait=6)
        chk.append(E("spell 28131 by 62784", after=h2, before=h2 + "x", mn=1,
                     quote="BA5: Walgan Bloodcaller casts Enrage 28131 under 15 %% (`w0608:2760`, `:2795`)"))
    acts += boss_kill(name, entry, mk="d" + t, me="de" + t, die=True, hold=4)
    chk += [kill_prem("d" + t, "de" + t, entry, name),
            E(death, "chat", after="d" + t, before="de" + t, mn=1, mx=1,
              quote="%s: %s's death line, once (%s)" % (rid, name, src))]
    return Step(name, "%s is pulled as a player, pushed under 50 %% (and 15 %% for Walgan) and killed: the three lines, the spell list, the half cast (%s)" % (name, rid), acts, chk)


def card_lords():
    n0 = LORDS[0]
    setup = wh_setup("Setup: a new Windhorn Canyon instance, one hop to Pathun, the world proof (W2 at Pathun)", n0[2], n0[3], n0[0], [RW])
    steps = [lord_step(i, *l, first=(i == 0)) for i, l in enumerate(LORDS)]
    add("wh-lords", "_dungeon", "Windhorn Canyon: the four lords -- Pathun, Stormhoof, Vortalus, Walgan: lines, spell lists, the half and the low cast (W2, BA1, BA3-BA5)",
        finish(setup, steps), 360,
        ["Measures W2 (at Pathun), BA1, BA3, BA4, BA5. BA2 (Pathun's threat reset at 50 %) is E: one player, no threat read in 1.12. The lords run the base EventAI on both worlds "
         "(no module class): W2 expects CreatureEventAI on both, so this card does not tell the modes apart and both are expected green. Each lord is pulled from a step back, the "
         "spell list is read as one cast of any of its spells in a+0..a+6 / +9 / +8 / +10 s (the windows are my inference from the spell-list rows `w0608:2906-2918`, a first-run "
         "guess), pushed under 50 % (Walgan also under 15 %) and killed by a gated GM kill. Walgan's two Bloodguards 2592841 / 2592842 stand near and join. Pathun wanders 5 yd: "
         "`.go creature` follows his live spot."],
        "the card plays at each lord's spawn (reached by a hop) and keeps the trash: the lords are pulled one at a time from a hop, god mode keeps One alive, and no window reads an entry but the lord's own")


# ================================================================ wh-trash
def trash_step(i, name, entry, guid, rid, src, respawn_reads, evade_reads=None, push=None, pet=None):
    """`pet` = (name, entry): the unit's summoned pet, killed (a gated GM `.die`) between the pull and the evade. r349 (wh-trash
    i2-20261109-180831, i3-20261109-180830): the Bonespeaker's Skeletal Servant 8477 lived through the evade, so the evade rule's recast of
    12420 (6277402 -> 6277401) failed SPELL_FAILED_ALREADY_HAVE_SUMMON (a creature's living pet is never replaced, `Unit.cpp:5717-5743`,
    `Spell.cpp:6471-6475`) and wrote no SpellGo; only Demon Armor 11734 came. The resummon after an evade is real only with the servant dead."""
    t = str(i)
    acts = gm_on() + hop(guid, "to %s's spawn %d (the walk is not the subject)" % (name, guid))
    chk = []
    if respawn_reads:
        acts += [mark("k" + t)] + kill_named(name, entry, 2, die=True, once=True) + [mark("k%se" % t),
                                                                                    pick(name, every=0.5, mx=16), w(0.5),
                                                                                    mark("r" + t), say(".respawn", "FALLBACK: `.respawn` of the selected corpse: the unit's spawn rule runs again"), w(8), mark("r%se" % t)]
        chk.append(kill_prem("k" + t, "k%se" % t, entry, name))
        for text, spell_what, *anys in respawn_reads:
            chk.append(E(text, after="r" + t, before="r%se" % t, mn=1, any_=(anys[0] if anys else None),
                         quote="%s: %s at its respawn (%s)" % (rid, spell_what, src)))
    if evade_reads:
        acts += back_off(name) + engage_here(name, entry, mk="p" + t, ma="a" + t) + [w(2)]
        if pet:
            pn, pe = pet
            acts += [mark("v" + t)] + kill_named(pn, pe, 1, die=True, once=True) + [mark("v%se" % t)]
            chk.append(kill_prem("v" + t, "v%se" % t, pe, "%s's %s before the evade (a living pet blocks the resummon)" % (name, pn)))
        acts += [mark("e" + t), say(".gm on", "FALLBACK: One is a GM, no unit may attack him: the unit evades"), w(1), w(14), mark("e%sx" % t)]
        chk.append(E("attack start by %d on " % entry, after="p" + t, before="e" + t, mn=1, premise=True,
                     quote="%s is pulled before the evade; otherwise the evade cannot be judged" % name))
        for text, spell_what, *anys in evade_reads:
            chk.append(E(text, after="e" + t, before="e%sx" % t, mn=1, any_=(anys[0] if anys else None),
                         quote="%s: %s again after an evade (%s)" % (rid, spell_what, src)))
    if push:
        text, pct, what = push
        acts += back_off(name) + engage_here(name, entry, mk="p" + t, ma="a" + t) + [w(3)] + push_window(name, pct, t, wait=8)
        chk.append(E("attack start by %d on " % entry, after="p" + t, before="h" + t, mn=1, premise=True,
                     quote="%s is pulled; otherwise the half cannot be judged" % name))
        chk.append(E(text, after="h" + t, before="h" + t + "x", mn=1,
                     quote="%s: %s under 50 %% (%s)" % (rid, what, src)))
    return Step(name, "%s: %s" % (name, rid), acts, chk)


def card_trash():
    n = "Blackwind Overseer"
    setup = wh_setup("Setup: a new Windhorn Canyon instance, one hop to the Blackwind Overseer, the world proof (W2 at the Overseer)", 2592890, (-7499.3, -3578.02, 214.307), n, [RW])
    s1 = trash_step(1, n, 62766, 2592890, "BA6", "6277.. base `w0608:2752-2753`, `:2788`",
                    [("aura+ 62766 36730", "Blackwind Aura 36730 on himself", ["spell 36730 by 62766"])], [("aura+ 62766 36730", "Blackwind Aura 36730 on himself", ["spell 36730 by 62766"])])
    s2 = trash_step(2, "Deathtotem Bonespeaker", 62774, 2592926, "BA7", "base `w0608:2755-2756`, `:2790-2791`",
                    [("spell 12420 by 62774", "Skeletal Servant 12420 (a triggered cast: SpellGo, no start)"), ("spell 11734 by 62774", "Demon Armor 11734 (a triggered cast: SpellGo, no start)")],
                    [("spell 12420 by 62774", "Skeletal Servant 12420 (a triggered cast: SpellGo, no start; his servant killed first, a living pet is never replaced, `Unit.cpp:5717-5743`)"),
                     ("spell 11734 by 62774", "Demon Armor 11734 (a triggered cast: SpellGo, no start)")], pet=("Skeletal Servant", 8477))
    s3 = trash_step(3, "Deathtotem Avenger", 62777, 2592943, "BA8", "base `w0608:2757`, `:2792`", None, None, ("spell 15716 by 62777", 40, "Enrage 15716 (a triggered cast: SpellGo, no start)"))
    s4 = trash_step(4, "Deathtotem Behemoth", 62985, 2594676, "BA9", "base `w0608:2761`, `:2796`", None, None, ("spell 4514 by 62985", 40, "Consuming Rage 4514 (a triggered cast: SpellGo, no start)"))
    add("wh-trash", "_dungeon", "Windhorn Canyon: the four scripted trash units -- Overseer, Bonespeaker, Avenger, Behemoth (W2, BA6-BA9)",
        finish(setup, [s1, s2, s3, s4]), 240,
        ["Measures W2 (at the Overseer), BA6-BA9. BA10 (the 16 base trash spell lists) has no card (maintainer decision). These four run the base EventAI on both worlds, so W2 expects "
         "CreatureEventAI on both and the card does not tell the modes apart; both are expected green. The Overseer's and the Bonespeaker's spawn rules are read after a GM kill and "
         "`.respawn` of the selected corpse, and again after an evade (a pull, then `.gm on`); the Avenger's and the Behemoth's 50 % casts after a sized push. The spawns are stationary "
         "ones chosen for their isolation (w0608: Overseer 2592890, Bonespeaker 2592926, Avenger 2592943, Behemoth 2594676, which wanders 5 yd: `.go creature` follows him). "
         "First-run guesses: the lines `aura+ 62766 36730` (or `spell 36730 by 62766`), `spell 12420`, `spell 11734` after a respawn / evade; the four spawn / 50 % casts are triggered, so they write `spell X by Y`, not `start` (Spell.cpp:3693-3696). "
         "r349 (i2-20261109-180831, i3-20261109-180830): with the Skeletal Servant 8477 alive the evade's 12420 fails (ALREADY_HAVE_SUMMON, `Spell.cpp:6471-6475`), so the "
         "Bonespeaker's servant dies to a gated GM `.die` between his pull and the evade (marks v2 / v2e)."],
        "the card plays at four chosen spawns (each reached by a hop; a Storm Guardian patrols within about 8 yd of the Overseer and may join) and keeps the trash: the units are pulled one at a time, god mode keeps One alive, and no window reads an entry but the unit's own")


# ================================================================ writing
def write_card(c):
    put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))


def main():
    card_narlgom()
    card_narlgom_evade()
    card_shalk()
    card_storm_guardian()
    card_lords()
    card_trash()
    for c in CARDS:
        write_card(c)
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
