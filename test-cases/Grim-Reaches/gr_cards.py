#!/usr/bin/env python
"""The Grim Reaches test cards: the generator of test-cases/Grim-Reaches/Thromrar/<card>/card.toml (2 cards, ids `gr-*`).

Spec: test-cases/Grim-Reaches/SHEET.md (the row ids of section 1 are cited in the quotes, with the module / rows lines; section 5 is the
card plan). One file per planned unit, played on a C++ world (mod-zone-grim-reaches loaded: i2) and on a rows world (the module not loaded,
`sql/database_updates/world/20261020190500_world.sql` applied: i3). `python gr_cards.py` writes the cards; `--check` writes nothing and exits
1 when a file differs. The helpers up to the line `# ==== Grim Reaches pieces` are copied from test-cases/Windhorn-Canyon/wh_cards.py (itself
copied from test-cases/Dire-Maul/dim_cards.py, which writes its cards on import, so it cannot be imported).
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Grim-Reaches"
GENERATED_BY = "core:test-cases/Grim-Reaches/gr_cards.py"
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


CS_STAMP = lua("trtA = trtCS or GetTime() return 'stamp trtA lag=' .. math.floor((GetTime() - trtA) * 10) / 10",
               "the card's clock trtA: One's combat start (trtCS) where it came, else now; the lag is logged (r201 bs-halycon: the walk-in "
               "aggro at `.gm off` came 3 s before the old stamp)")

def gm_on():
    return [say(".gm on"), w(1)]


def player():
    """GM off: One is a player again (GM visible on, so a unit sees One as it sees any player)."""
    return list(GM_OFF)

def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}

def lab_proof(name, tag="", also=None, hmax=None):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (on i3 a world stall ran the chat command before the
    selection reached the server), then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20, also=also, hmax=hmax),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), clear_target(), w(0.5)]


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

def setup_step(text, acts, chk, control=True):
    """Close the Setup: the mark `su` and the console clause."""
    acts = list(acts) + [mark("su")]
    chk = list(chk) + [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=control)


RW = "CreatureEventAI"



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

MODE = lua("return 'rows=' .. (trtRows and 'yes' or 'no')",
           "recorded only: both worlds answer CreatureEventAI here (the module binds no AI), so this is NOT a world proof (SHEET 1.3); no clause differs by mode")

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

def kill_prem(mk, me, entry, what):
    return E("hp- %d 0/" % entry, after=mk, before=me, mn=1, premise=True,
             quote="the gated GM kill of %s landed (FALLBACK); otherwise cannot judge" % what)


class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control


def put(path, text):
    """Write a card (LF line ends); a file that already holds exactly this text is left alone."""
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


def timeline(*pts):
    """Marks at seconds after the last mark set: pts = ("name", seconds) in ascending order; the waits between them are made here."""
    acts, t = [], 0
    for m, s in pts:
        if s > t:
            acts.append(w(s - t))
            t = s
        acts.append(mark(m))
    return acts


# ==== Grim Reaches pieces
SAME_LEVEL = "same-level ok"
TH = "Thromrar Darkflame"
TH_ENTRY = 62725
TH_GUID = 2592070
TH_SPOT = (-5705.26, -4733.07, 198.03)  # w0614:1956; `.go creature` follows the live spot (the old guid 2591622 is a Toad since w0614:1847)
SHIELD = 52712
BOMB_SPELL = 52713
BOMB_ITEM = 41909

# Helpers on top of LUA_SV: the bag count of the bomb, the bomb's use, the quest's kill count, the target's health in percent.
LUA_GR = (
    "function trtbag() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:%d:') then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtbomb() for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:%d:') then UseContainerItem(b, s) return 'gr bomb=used' end end end return 'gr bomb=no item' end "
    "function trtqk(tag) for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) if t == 'Smell of Dragonfire' then "
    "for j = 1, GetNumQuestLeaderBoards(i) do local d, ty = GetQuestLogLeaderBoard(j, i) "
    "if ty == 'monster' then local _, _, a, b = string.find(tostring(d), '(%%d+)/(%%d+)') return tag .. ' kill=' .. tostring(a) .. '/' .. tostring(b) end end "
    "return tag .. ' kill=noobj' end end return tag .. ' kill=absent' end "
    "function trtpct() return UnitHealth('target') * 100 / UnitHealthMax('target') end "
    "return 'gr helpers'" % (BOMB_ITEM, BOMB_ITEM))

WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-zone-grim-reaches loaded: i2) and on a rows world (the module not loaded, "
             "`sql/database_updates/world/20261020190500_world.sql` applied, the world restarted after it: i3). The world picks the mode; the card "
             "neither cleans nor switches it. THERE IS NO IN-GAME WORLD PROOF (SHEET 1.3, DECISIONS 1): Thromrar is the module's only unit and the "
             "module gives him no AI, so `.npc aiinfo` says EventAI / CreatureEventAI / npc_thromrar_darkflame on both worlds (W2, recorded as a "
             "premise, not a proof); the world is the run's world (i2 or i3) plus the lab’s startup-line read (W1, SHEET 6.9). Quote keys: gr = "
             "modules/mod-zone-grim-reaches/src/grim_reaches.cpp, r190 = sql/database_updates/world/20261020190500_world.sql, "
             "w0614 / w0711 / w0505 / w0507 = the world updates named in the SHEET's Sources, spl = sql/base/tw_world_spell_template.sql; the lines are those of the SHEET.")
ROWS_PENDING = ("Both runs expect green (no open D, SHEET 5). A red rows run beside a green C++ run is a rows defect, a red C++ run a module "
                "defect (GR2). A premise that fails is `nelze posoudit`, not red. The Setup is the shortest legal way to the subject: `.gm on`, "
                "`.god on`, `.additem 41909` (FALLBACK: the bomb comes from the quests 41808 / 41809), `.go creature 2592070` (his live spot; no "
                "game_tele names Grim Reaches).")
SETUP_WHY = ("the fixed cost of a Grim Reaches run: one hop to Thromrar's spawn, the bomb, the world read (W2) and his shield / alive premises; "
             "a one-unit subject cannot make it smaller")
TH_TRASH = ("the card plays at one spot (Thromrar's spawn, reached by one hop) and keeps the trash: nothing but Thromrar is read; his three shadow "
            "spells and melee fall on One, who is under god mode, and no window reads an entry but the card's own")


def th_setup(text, quest):
    """The Setup (SHEET 5.1): GM on, the helpers, god mode, the bomb (and the quest), the hop, the same-level premise, Thromrar picked and
    alive (TargetByName also picks a corpse: a dead one is `.respawn`ed and picked again), W2 and the shield read."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_SV, "the card's Lua helpers: the swing record, the monster-say record, the `.gps` parse"),
            lua(LUA_GR, "and the bomb, quest and health reads"),
            lua("return trtwatch()", "the swing record and the chat record are armed"),
            say(".god on", "FALLBACK, setup: god mode (SHEET 4): Thromrar's shadow spells and melee are not read"), w(1),
            lua("if trtbag() < 1 then SendChatMessage('.additem %d', 'SAY') return 'gr bomb added' end return 'gr bomb held'" % BOMB_ITEM,
                "FALLBACK, setup: the bomb is the item of the quests 41808 / 41809 (SHEET Q3), the chain is not played; added only if the bag has none"),
            w(2)]
    chk = []
    if quest:
        acts += [say(".quest remove 41809", "FALLBACK, setup: a rerun still holds 1/1 from the last kill; the quest is removed first (it also resets its status)"), w(1),
                 say(".quest add 41809", "FALLBACK, setup: Smell of Dragonfire (the chain 41806-41808 is not played, SHEET Q3)"), w(2),
                 mark("q0"), lua("return trtqk('gr q0')"), w(1), mark("q0e")]
        chk.append(E("gr q0 kill=0/1", "lua", after="q0", before="q0e", mn=1, premise=True,
                     quote="Q2: the quest Smell of Dragonfire 41809 is in the log with the kill 0/1 (`w0507:564`: ReqCreatureOrGO 62725 x1); otherwise Q2 cannot be judged"))
    a, c = into(TH_GUID, TH_SPOT, TH, "", "FALLBACK, setup: the one hop to Thromrar's spawn %d (no game_tele names Grim Reaches; the old guid 2591622 is a Toad)" % TH_GUID)
    acts += a
    chk += c
    acts += [pick(TH, every=0.5, mx=16), w(0.5)] + barrier("gb0") + [
        lua("if UnitIsDead('target') then SendChatMessage('.respawn', 'SAY') return 'gr respawned' end return 'gr alive'",
            "FALLBACK, setup: TargetByName also picks a corpse (a rerun inside his 300 s respawn): `.respawn` of the selected corpse"),
        w(3), clear_target(), pick(TH, every=0.5, mx=16), w(0.5),
        mark("al"), lua("return 'gr s target=' .. tostring(UnitName('target')) .. ' dead=' .. tostring(UnitIsDead('target'))"), w(1), mark("ale")]
    chk.append(E("gr s target=%s dead=nil" % TH, "lua", after="al", before="ale", mn=1, premise=True,
                 quote="TH1: the one Thromrar Darkflame 62725 is selected and not dead (spawn 2592070 at -5705.26 -4733.07 198.032, `w0614:1956`; TargetByName also picks a corpse, so it is read)"))
    acts += lab_proof(TH) + [MODE, w(0.5)]
    chk += w2_sv([RW], TH)
    chk.append(E("npc_thromrar_darkflame", "chat", after="ai", before="aie", mn=1, premise=True,
                 quote="W2: `.npc aiinfo` prints his ScriptName npc_thromrar_darkflame (`w0614:5480`, `gr:27`; the DB name is printed whether or not a script holds it): "
                       "recorded, equal on both worlds, NOT a world proof (SHEET 1.3)"))
    acts += [pick(TH, every=0.5, mx=16), w(0.5)] + barrier("gb1") + [
        mark("la0"), say(".list auras", "FALLBACK, a GM read: TH2, the aura list of the selected Thromrar"), w(2.5), mark("la0e")]
    chk.append(E(str(SHIELD), "chat", after="la0", before="la0e", mn=1, premise=True,
                 quote="TH2: Thromrar carries Skardyn Darkshield 52712 at spawn (template auras `w0614:5479`, addon auras NULL -> the template's, `Creature.cpp:2801-2835`); "
                       "otherwise the bomb has nothing to take off"))
    return setup_step(text, acts, chk)


def silence(after, before):
    return F("%s says:" % TH, "chat", after=after, before=before, any_=["%s yells:" % TH],
             quote="TH11: Thromrar says and yells nothing (no `creature_ai_events` row for 62725, no text in the module) (`gr:14-22`, SHEET 1.4 TH11)")


def quiet(n):
    """TH11: his silence. A chat forbid needs a chat line inside its window, so a `.gps` reply closes the step (the GPS read, then the end mark)."""
    acts = [mark("g%d" % n), say(".gps", GPS), wait_for("chat", "X: ", 20, after="g%d" % n), w(0.5), mark("q%d" % n)]
    return acts, [silence("s%d" % n, "q%d" % n)]


TH_ATT = "attack start by %d on " % TH_ENTRY  # his combat start on the wire: the anchor of his spell-list windows (TH10)


def melee_in():
    """The pull as a player: GM off, a player's pick, the melee hold, One walks into reach, then the swing (AttackTarget). The mark `p` comes
    first (a walk-in aggro can come at once), the mark `a` is One's first swing; then the wire's `attack start by 62725` is waited for.
    r349 (w1-20261109-185625 rows, w2-20261109-185625 C++, both cards): no walk-in pull came at `.gm off` although One stood on his spot
    (inside the 5 yd radius of REVIEW C1): PLAYER_REGEN_DISABLED never fired, the `until trtCS` (the old mark `c`) ran out ~29 s later, and
    his `attack start` came with One's swing (19:00:11.3 / 11.5). The fight's start is therefore read from the wire, wherever it comes:
    TH10's windows are anchored on that line (`anchor_on`), not on a Lua clock."""
    return [mark("p"), say(".gm visible on", "One is visible first: a GM is not attacked, so a walk-in pull can only come at `.gm off`"), w(1),
            say(".gm off", "One stands on his spot inside his 5 yd aggro; his fight starts here or at One's swing (r349: at the swing), the wire tells")] + [
            pick_alive(TH, every=0.5, mx=16), w(0.5), FACE, MELEE_ON] + reach() + [
        FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)"), mark("a"),
        wait_for("wire", TH_ATT, 10, after="p", c="his fight has started (walk-in or the swing): the anchor of TH10 is on the wire")]


def bomb_throw(mk):
    return [FACE, mark(mk), lua("return trtbomb()", "the bomb is used from the bag with Thromrar selected, as a player (the way z6 did it)")]


TH4_CITE = ("C++ `gr:14-22` (entry 62725, spell 52713, effect 0 -> RemoveAurasDueToSpell 52712, `gr:20`) / rows `r190:53` (effect 2 SCRIPT_EFFECT), "
            "`r190:129` (spell_scripts 52713 REMOVE_AURA 52712, swapped source), conditions `r190:81`, `:69`, `:67`; D1: the rows act one map update later, the window gives 5 s")


def bomb_checks(mk, mk5):
    """The throw's reads: the hit premise (TH7), the aura leaving (TH4)."""
    return [E("spell %d by player hit on %d " % (BOMB_SPELL, TH_ENTRY), after=mk, before=mk5, mn=1, premise=True,
              quote="TH7: the Dragonfire Bomb 52713 hit Thromrar (one hit roll for both effects, `Spell.cpp:1066`); a miss, resist or evade is a chance, so the step is `nelze posoudit`"),
            E("aura- %d %d" % (TH_ENTRY, SHIELD), after=mk, before=mk5, mn=1,
              quote="TH4: Skardyn Darkshield 52712 leaves Thromrar within 5 s of the throw: " + TH4_CITE)]


def list_auras_gone(mk):
    acts = [mark(mk), say(".list auras", "FALLBACK, a GM read: TH4, the aura list of the selected Thromrar after the bomb"), w(2.5), mark(mk + "e")]
    chk = [F(str(SHIELD), "chat", after=mk, before=mk + "e",
             quote="TH4: no Skardyn Darkshield 52712 in his aura list after the bomb (`gr:20` / `r190:129`)"),
           E("uras", "chat", after=mk, before=mk + "e", mn=1,
             quote="TH4: the aura list answered (the forbid above has a reply line to read)")]
    return acts, chk


def kill_th(why, die=False):
    """The gated GM kill. `die`: one GM `.die` instead of the `.damage 3000` blows. r349 (gr-thromrar-reset w1-20261109-185625 rows,
    w2-20261109-185625 C++): in the Respawn step One is a GM (`.gm on`) while Thromrar still fights him (the Again bomb pulled him), so
    Thromrar evades; each `.damage 3000` from the GM made him evade again and heal to full (wire 18:58:27-18:58:42: `hp- 62725 14802`,
    then `hp+ 62725 17802/17802 (+3000)`, the shield off and on with every reset), so 15 blows never killed him. `.die` deals his whole
    health in one hit."""
    if die:
        return until("local n = '%s' if UnitName('target') ~= n then TargetByName(n, true) return false end return UnitIsDead('target') and true or false" % TH,
                     every=1, mx=5, sayc=".die", face=True,
                     c="FALLBACK: the kill is a GM `.die` (one hit of his whole health: a GM's blows only reset an evading unit), said only while the target is Thromrar and alive; " + why)
    return until("local n = '%s' if UnitName('target') ~= n then TargetByName(n, true) return false end return UnitIsDead('target') and true or false" % TH,
                 every=1, mx=15, sayc=".damage 3000", face=True,
                 c="FALLBACK: the kill is a GM `.damage 3000` (a known clock: 17802 hp, 6-7 blows), said only while the target is Thromrar and alive; " + why)


KILL_PREM = ("the gated GM kill of Thromrar landed (FALLBACK); otherwise cannot judge")


def card_bomb():
    setup = th_setup("Setup: the bomb, the quest, one hop to Thromrar, the shield and alive premises, W2 (recorded)", quest=True)
    # Shielded: TH3 (the shield holds), TH10 (the spell list), TH11
    q1a, q1c = quiet(1)
    acts = melee_in() + timeline(("m8", 8)) + [
        lua("local p = trtpct() return 'gr1 shield=' .. (p >= 99.5 and 'held' or 'off') .. ' pct=' .. string.format('%.2f', p)",
            "TH3: his health after 8 s of One's melee at -99 %"), w(1), SWING_SETTLE, MELEE_OFF] + q1a
    s1 = Step("Shielded", "One pulls Thromrar as a player; 8 s of melee do almost nothing to him (the shield) and his spell list runs (TH3, TH10, TH11)", acts, [
        E("You hit %s" % TH, "combat", after="a", before="m8", mn=1, premise=True,
          quote="TH3: One's melee hit Thromrar in the 8 s (premise: the shield is judged by a fight that happened)"),
        E("gr1 shield=held", "lua", after="a", within=11, mn=1,
          quote="TH3: after 8 s of One's melee his health is still >= 99.5 % (at -99 % 8 s cost < 0.1 point, whatever the weapon): the shield takes 99 % off every hit, all schools (`spl:27169`: aura 87, misc 127, -99)"),
        E(TH_ATT, after="p", before="m8", mn=1, premise=True,
          quote="TH10: his combat start `attack start by 62725` came after `p` (walk-in or One's swing), the anchor `c` of the spell-list windows; otherwise they cannot be judged"),
        E("start 6217 by %d" % TH_ENTRY, after="p", anchor=TH_ATT, within=2.5, mn=1,
          quote="TH10: Curse of Agony 6217 at his victim at 0-1 s (spell list 62725, `w0711:477`, `:1632`, run by `CreatureEventAI.cpp:1703`), window c+0..2.5 (c = his `attack start`)"),
        E("start 2767 by %d" % TH_ENTRY, after="p", anchor=TH_ATT, within=3.5, mn=1,
          quote="TH10: Shadow Word: Pain 2767 at 1-2 s (`w0711:477`), window c+0..3.5"),
        E("start 20741 by %d" % TH_ENTRY, after="p", anchor=TH_ATT, within=7.5, mn=1,
          quote="TH10: Shadow Bolt Volley 20741 at 5-6 s (`w0711:477`), window c+0..7.5"),
        F("start 20741 by %d" % TH_ENTRY, "wire", after="p", anchor=TH_ATT, within=4.5,
          quote="TH10: no Shadow Bolt Volley 20741 before 4.5 s after his combat start (first cast at 5-6 s, `w0711:477`; a cast at c+4.75 or later is not caught)")] + q1c)
    # Bomb: TH4, Q1
    la, lc = list_auras_gone("la1")
    acts = [pick_alive(TH, every=0.5, mx=16)] + bomb_throw("b") + timeline(("b5", 5)) + [
        lua("return 'gr q1 bag=' .. trtbag()", "Q1: the bomb is not used up"), w(1)] + la
    s2 = Step("Bomb", "One uses the Dragonfire Bomb on Thromrar: the shield comes off (TH4) and the bomb is still in the bag (Q1)", acts, [
        E("gr bomb=used", "lua", after="b", within=3, mn=1, premise=True,
          quote="TH4: the bomb was used from the bag on the selected Thromrar (UseContainerItem over the bags for item 41909); otherwise cannot judge")] +
        bomb_checks("b", "b5") + [silence("s2", "la1e"),
        E("gr q1 bag=1", "lua", after="b", within=8, mn=1,
          quote="Q1: the bomb is still in the bag after the throw (charges 0 = not used up, no cooldown) (`w0505:17211`, `Spell.cpp:5256-5260`)")] + lc)
    # Open: the shield is really off
    q3a, q3c = quiet(3)
    acts = [pick_alive(TH, every=0.5, mx=16), w(0.5), lua("trtO = trtpct() return 'gr2 o=' .. string.format('%.2f', trtO)", "the health at the open read"), FACE, MELEE_ON] + reach() + [
            FACE, lua("return trtswing()", "the swing: AttackTarget() in reach"), mark("o"), w(8),
            lua("local p = trtpct() return 'gr2 open=' .. ((trtO - p >= 0.5) and 'yes' or 'no') .. ' drop=' .. string.format('%.2f', trtO - p)",
                "TH4: 8 s more of melee after the bomb take at least 0.5 points of his health"), w(1), SWING_SETTLE, MELEE_OFF] + q3a
    s3 = Step("Open", "8 s more of melee, the shield is off: his health drops (TH4, the shield is really gone)", acts, [
        E("gr2 open=yes", "lua", after="o", within=11, mn=1,
          quote="TH4: after the bomb 8 s of One's melee take >= 0.5 points off his health (the same 8 s took < 0.5 before it, TH3): the shield is really off "
                "(`spl:27169`; first-run numbers, independent of One's weapon: record both drops, SHEET 7 point 3)")] + q3c)
    # Death: Q2, TH11
    q4a, q4c = quiet(4)
    acts = [pick_alive(TH, every=0.5, mx=16), w(0.5), mark("d"), kill_th("never before the bomb reads (SHEET 7 point 5)"), w(1), mark("de"),
            w(3), mark("d3"), lua("return trtqk('gr qd')", "Q2: the quest log after the kill"), w(1), mark("d3e"),
            # r349 (w1-20261109-185625, w2-20261109-185625): One stood on his spawn, so the corpse lay under One's model and only the target
            # frame ("Dead") and the name plate told of it. A player's step back, then the face and the zoom-out (a face sets its own camera distance).
            A({"step_back": 6}, "a player's step back from the corpse: One stood on it"), w(1.5), FACE,
            lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(1),
            A({"shot": "corpse"}, "his corpse on the floor at his spawn, in front of One"), w(1)] + q4a
    s4 = Step("Death", "Thromrar dies to a gated GM kill: the quest counts his death 1/1 (Q2); he said nothing (TH11)", acts, [
        E("hp- %d 0/" % TH_ENTRY, after="d", before="de", mn=1, premise=True, quote=KILL_PREM),
        E("gr qd kill=1/1", "lua", after="d3", before="d3e", mn=1,
          quote="Q2: the quest Smell of Dragonfire shows the kill 1/1 after his death (ReqCreatureOrGO 62725 x1, `w0507:564`)"),
        EYES("corpse", "his corpse lies at the spawn; read by eyes")] + q4c)
    add("gr-thromrar-bomb", "Thromrar", "Grim Reaches: Thromrar Darkflame and the Dragonfire Bomb -- the shield holds, the bomb takes it off, the quest counts his death (W2, TH1-TH4, TH10, TH11, Q1, Q2)",
        finish(setup, [s1, s2, s3, s4]), 150,
        ["Measures W2 (recorded), TH1-TH4, TH10, TH11, Q1, Q2. The SHEET's five steps are Setup; Shielded; Bomb; Open; Death. TH11's forbid hangs on each step's own mark "
         "(a window never leaves its step) and runs to a `.gps` reply at the step's end, in the Shielded, Open and Death steps. TH7 (a missed bomb) is a premise only. "
         "First-run guesses (SHEET 7): the throw point-blank (a `Target too close` or `Out of range` says walk to 15 yd and throw again), the hit comes cast time + distance / 25 yd/s "
         "after the use (the windows give 5 s), the 97 % and 3-point numbers, and whether `.go creature 2592070` lands One on his floor and in his line of sight "
         "(the same-level premise reads it). The death read is the wire's `hp- 62725 0/` (a premise); the SHEET's `death 62725` has no wire line of its own."],
        TH_TRASH)


def card_reset():
    setup = th_setup("Setup: the bomb, one hop to Thromrar, the shield and alive premises, W2 (recorded)", quest=False)
    la1, lc1 = list_auras_gone("la1")
    acts = melee_in() + [w(2), SWING_SETTLE, MELEE_OFF] + bomb_throw("b") + timeline(("b5", 5)) + [w(1)] + la1
    s1 = Step("Bomb", "One pulls Thromrar and uses the bomb: the shield comes off (TH4)", acts, [
        E("gr bomb=used", "lua", after="b", within=3, mn=1, premise=True,
          quote="TH4: the bomb was used from the bag on the selected Thromrar (UseContainerItem over the bags for item 41909); otherwise cannot judge")] +
        bomb_checks("b", "b5") + lc1)
    # Evade: TH8
    ev = [pick_alive(TH, every=0.5, mx=16),
          A({"step_back": 12}, "a player's walk 12 yd back from him: he follows and has a way home when he evades"), w(1.5),
          mark("e"), say(".gm on", "FALLBACK: One is a GM, no unit may attack him: Thromrar evades and walks home"), w(1)] + \
         timeline(("e20", 20)) + [pick(TH, every=0.5, mx=16), w(0.5)] + barrier("gb2") + [
         mark("la2"), say(".list auras", "FALLBACK, a GM read: TH8, the aura list of the selected Thromrar at e+20"), w(2.5), mark("la2e")]
    s2 = Step("Evade", "One steps away and goes GM: Thromrar evades and walks home, the shield comes back (TH8)", ev, [
        E("aura+ %d %d" % (TH_ENTRY, SHIELD), after="e", before="e20", mn=1,
          quote="TH8: Skardyn Darkshield 52712 is on him again within 20 s of the evade (`HomeMovementGenerator.cpp:90-91` -> `LoadCreatureAddon(true)` -> `Creature.cpp:2782-2799`; "
                "`CreatureAI.cpp:463` RemoveAurasAtReset); equal on both worlds"),
        E(str(SHIELD), "chat", after="la2", before="la2e", mn=1,
          quote="TH8: his aura list at e+20 names 52712 (`Creature.cpp:2782-2799`)")])
    # Home
    home = ("local n = '%s' if UnitName('target') ~= n then TargetByName(n, true) return false end "
            "if trtGX and math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) < 2 then return true end trtGX = nil return false" % (TH, TH_SPOT[0], TH_SPOT[1]))
    acts = [lua("trtGX = nil return 'home read'"),
            until(home, every=0.5, mx=60, sayc=".gps", mk="hom", c="Thromrar is selected and his `.gps` read every 0.5 s until he stands within 2 yd of his spawn (at most 30 s)"),
            mark("h0"),
            lua("if not trtGX then return 'gr h home=noread' end local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) "
                "return 'gr h home=' .. ((d < 2) and 'yes' or 'no') .. ' d=' .. string.format('%%.1f', d)" % (TH_SPOT[0], TH_SPOT[1])), w(1), mark("h0e")]
    s3 = Step("Home", "Thromrar is back within 2 yd of his spawn (the next throw needs him there)", acts, [
        E("gr h home=yes", "lua", after="h0", before="h0e", mn=1, premise=True,
          quote="TH8: Thromrar stands within 2 yd of his spawn (-5705.26 -4733.07, `w0614:1956`) after the evade; otherwise the second throw is not the card's subject (SHEET 5.1)")])
    # Again: Q1
    la3, lc3 = list_auras_gone("la3")
    acts = list(GM_OFF) + [pick_alive(TH, every=0.5, mx=16), w(0.5)] + bomb_throw("b2") + timeline(("b2x", 5)) + [
        lua("return 'gr q1 bag=' .. trtbag()", "Q1: the bomb is still in the bag"), w(1)] + la3
    s4 = Step("Again", "One uses the same bomb again (no new `.additem`): the shield comes off again (TH4, Q1)", acts, [
        E("gr bomb=used", "lua", after="b2", within=3, mn=1, premise=True,
          quote="Q1: the same bomb was used a second time from the bag (charges 0 = not used up, no cooldown) (`w0505:17211`, `Spell.cpp:5256-5260`); otherwise cannot judge"),
        E("spell %d by player hit on %d " % (BOMB_SPELL, TH_ENTRY), after="b2", before="b2x", mn=1, premise=True,
          quote="TH7: the second Dragonfire Bomb 52713 hit Thromrar; a miss, resist or evade is a chance, so the step is `nelze posoudit`"),
        E("aura- %d %d" % (TH_ENTRY, SHIELD), after="b2", before="b2x", mn=1,
          quote="TH4: Skardyn Darkshield 52712 leaves Thromrar again within 5 s of the second throw: " + TH4_CITE),
        E("gr q1 bag=1", "lua", after="b2", within=8, mn=1,
          quote="Q1: the bomb is still in the bag after the second throw (`w0505:17211`)")] + lc3)
    # Respawn: TH9
    acts = list(gm_on()) + [pick_alive(TH, every=0.5, mx=16), w(0.5), mark("d"), kill_th("only after the bomb reads", die=True), w(1), mark("de"),
                            pick(TH, every=0.5, mx=16), w(0.5)] + barrier("gb3") + [
        mark("r"), say(".respawn", "FALLBACK: `.respawn` of the selected corpse: SetDeathState ALIVE runs LoadCreatureAddon(true)"), w(3), mark("r3"),
        pick(TH, every=0.5, mx=16), w(0.5), say(".list auras", "FALLBACK, a GM read: TH9, the aura list of the respawned Thromrar"), w(2.5), mark("r5")]
    s5 = Step("Respawn", "Thromrar is killed (GM) and respawned: the shield is on him again (TH9)", acts, [
        E("hp- %d 0/" % TH_ENTRY, after="d", before="de", mn=1, premise=True, quote=KILL_PREM),
        E("hp+ %d 17802/17802" % TH_ENTRY, after="r", before="r5", mn=1,
          quote="TH9: Thromrar stands again after the `.respawn`: the wire writes one `hp+ 62725 17802/17802`, never a new `seen` (`wire.rs:1065-1108`; `Creature.cpp:2225`: SetDeathState ALIVE)"),
        E("aura+ %d %d" % (TH_ENTRY, SHIELD), after="r", before="r5", mn=1,
          quote="TH9: the fresh create block carries Skardyn Darkshield 52712 (`LoadCreatureAddon(true)`, `Creature.cpp:2225`, `:2782-2799`; `wire.rs:261-277`)"),
        E(str(SHIELD), "chat", after="r3", before="r5", mn=1,
          quote="TH9: the respawned Thromrar carries Skardyn Darkshield 52712 within 5 s (`SetDeathState` ALIVE -> `LoadCreatureAddon(true)`, `Creature.cpp:2225`, `:2782-2799`); equal on both worlds")])
    add("gr-thromrar-reset", "Thromrar", "Grim Reaches: Thromrar Darkflame's shield comes back -- after an evade and after a respawn; the bomb is used twice (W2, TH1, TH2, TH4, TH8, TH9, Q1)",
        finish(setup, [s1, s2, s3, s4, s5]), 200,
        ["Measures W2 (recorded), TH1, TH2, TH4, TH8, TH9, Q1. The SHEET's Evade step reads `aura+` e..e+20 and `.list auras` at e+20 in one step; Home waits for `.gps` within 2 yd "
         "of the spawn (lab point 4: if `aura+` comes at e+0 because a stationary unit that evades in place does not run the home movement, say so in 9.x). The kill in Respawn "
         "comes only after the bomb reads. The Respawn step's `.list auras` window is r+3..r+5."],
        TH_TRASH)


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Grim-Reaches/gr_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Grim-Reaches/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i2. Rows run: i3.")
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
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "gr"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Grim-Reaches"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-grim-reaches/",')
    L.append("]")
    L.append('dungeon = "Grim Reaches"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-grim-reaches/", "rows:20261020190500", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-grim-reaches"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["One"]')
    L.append("group = false")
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


def write_card(c):
    put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))


def main():
    card_bomb()
    card_reset()
    for c in CARDS:
        write_card(c)
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:")
            for p in DIRTY:
                print("  " + p)
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
    else:
        print("wrote %d cards%s" % (len(CARDS), (", changed " + str(len(DIRTY))) if DIRTY else ""))


if __name__ == "__main__":
    main()
