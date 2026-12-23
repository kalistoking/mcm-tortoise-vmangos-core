#!/usr/bin/env python
"""Onyxia's Lair test cards: the generator of test-cases/Onyxias-Lair/{Onyxia,Axelus,_dungeon}/ol-*/card.toml.

Spec: test-cases/Onyxias-Lair/SHEET.md (the row ids of section 1 are cited in the quotes; sections 5 and 5.1 are the card plan).
One card per mechanic group, the same file on a C++ world (mod-onyxias-lair loaded: i1, i2, w2) and on a rows world (the module not
loaded, the rows package applied: i3, w1). `python test-cases/Onyxias-Lair/ol_cards.py` writes the 21 cards; `--check` writes nothing and
exits 1 when a file differs; `--map` also keeps MAP.tsv (outside this folder) in step. The six older cards of the folder stay until the
new ones are green.
"""
import math
import os
import re
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Onyxias-Lair"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Onyxia's Lair"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Onyxias-Lair/ol_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []

sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "ol_floor.tsv"), "test-cases/Onyxias-Lair/ol_cards.py", check=CHECK_ONLY)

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


CHECK_ORDER = ["expect", "forbid", "any", "without", "eyes", "forbid_err", "log", "anchor_on", "anchor_log", "after", "anchor_plus",
               "within", "before", "min", "max", "premise", "literal", "per_unit", "per_caster", "when", "when_log", "latest", "quote"]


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


def wait_for(log, text, within, after=None, c=None, mk=None):
    """`mk`: the named mark takes the stamp of the line the wait matched, not the frame that saw it."""
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    if mk:
        d["mark"] = mk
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


def walk_to(x, y, c=None):
    return A({"walk_to": [x, y]}, c)


def esc(name):
    """A unit name inside a Lua '...' literal (the slot renamer turns whole-word One / Two / Three into the slot's name)."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=0.5, mx=16):
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n), every=every, mx=mx)


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, premise=False, when=None, when_log=None, per_unit=False):
    d = {"expect": text}
    if any_:
        d["any"] = any_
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
    if per_unit:
        d["per_unit"] = True
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, before=None, any_=None, premise=False):
    d = {"forbid": text}
    if any_:
        d["any"] = any_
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
    d["quote"] = qt("P" if premise else "F", quote)
    return d


def FERR(after, quote="a console error while the card plays"):
    return {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}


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


def timeout_of(seconds):
    return int(math.ceil((seconds * 1.3 + 150) / 10.0)) * 10


def duration_of(seconds):
    return "s" if seconds < 120 else "m" if seconds < 600 else "l" if seconds < 1800 else "x"


class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name, self.text, self.actions = name, text, actions
        self.checks = checks or []
        self.control = control


SETUP_REASON = ("the Setup is the new-lair entry every card needs (the unbind, the hop into a fresh lair, the W2 read of the AI class, the walk to the "
                "spot); what the card plays is short beside it")


class Card:
    def __init__(self, cid, group, title, steps, est, header, expect_fail=None, covers="", companion=None, god_off=None, trash_why="",
                 setup_reason=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.header = header
        self.expect_fail = expect_fail or {}
        self.companion = companion or []
        self.god_off = god_off
        self.trash_why = trash_why
        self.setup_reason = setup_reason or SETUP_REASON
        self.timeout = timeout_of(est)
        self.covers = covers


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


def add(*a, **k):
    CARDS.append(Card(*a, **k))


# ---------------------------------------------------------------- the lair: places, entries, Lua

OUTSIDE = FLOOR.go(1, -4708, -3727, 54, "Dustwallow Marsh before the portal: leaves any instance")
UNBIND = ".instance unbind 249"
ONY = "Onyxia"
ONY_E = 10184
ANCHOR = (-20.0, -213.0)  # the room's middle, 21 yd west of her home (0.7, -212): the fight's anchor
# Her look is IsWithinDistInMap(58), which adds both bounding radii (hers 15 on the ground): a player is seen at about 73.4 yd
# centre to centre. The wake's start stands 80.8 yd (3D) from her spawn (0.70, -211.97, -86.08), 28 yd from the west pack.
WAKE_START = (-80.0, -215.0)
# Her ground pull-back is GetDistance2d > 90 with both radii added (about 105.4 yd centre to centre): no walk gets there (she runs
# 9 yd/s against One's 7), so a player's teleport does. The point is the west tunnel's floor, 140 yd and more from her fight.
FAR_WEST = (-160.0, -215.0, -66.0)

GM_HIT_SPELL = 585
GM_HIT = ".damage %d 1 " + str(GM_HIT_SPELL)  # a GM hit in the spell form opens no swing of One's

# Her yells (script_texts -1249000 .. -1249004), the Axelus and Cindarion texts (broadcast rows)
Y_WAKE, Y_KILL, Y_P2, Y_P3, Y_BREATH = "How fortuitous", "Learn your place", "This meaningless exertion bores me", "It seems you'll need another lesson", "takes in a deep breath"

LUA_OL = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'CHAT_MSG_SYSTEM', 'PLAYER_REGEN_DISABLED' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_REGEN_DISABLED' then trtCS = GetTime() "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, o = string.find(tostring(arg1), 'Orientation: ([%-%d%.]+)') if o then trtGO = tonumber(o) end "
    "end end) end return 'watch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtonyxia() if UnitName('target') ~= 'Onyxia' or UnitIsDead('target') then ClearTarget() TargetByName('Onyxia', true) end "
    "return UnitName('target') == 'Onyxia' end "
    "function trtpct() if not trtonyxia() then return 100 end return UnitHealth('target') * 100 / UnitHealthMax('target') end "
    "function trtdead() TargetByName('Onyxia', true) if UnitName('target') == 'Onyxia' and UnitIsDead('target') then return true end return false end "
    "function trtpick(n) ClearTarget() TargetByName(n, true) if UnitIsDead('target') then TargetNearestEnemy() end "
    "return UnitName('target') == n and not UnitIsDead('target') end "
    "function trtpct2(n) if UnitName('target') ~= n or UnitIsDead('target') then ClearTarget() TargetByName(n, true) end "
    "if UnitName('target') ~= n then return 100 end return UnitHealth('target') * 100 / UnitHealthMax('target') end "
    "return 'helpers'")

GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"
MELEE_ON = A({"melee": True}, "the player holds melee on her")
MELEE_OFF = A({"melee": False}, "the hold ends")
FACE = A({"face": "target"}, "the player turns to the unit he has selected")
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")
SELF = lua("TargetUnit('player') return 'self'", "FALLBACK, a GM line's target: One himself")
CLEAR = lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")
GM_OFF = [say(".gm off", "One is a player again: a unit sees, pulls and touches him as any player"), w(1), say(".gm visible on"), w(1)]


def stamp(var):
    return lua("%s = GetTime() return 'stamp %s'" % (var, var), "the card's clock: %s is now" % var)


def hold_until(var, secs, every=0.5, extra=45):
    """Hold the step until `secs` seconds after the stamp `var` (a wait_for cannot place a window; the clock can)."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + extra) / every))


def at(var, secs, mk, every=0.5):
    """The card's clock: hold until `secs` seconds after the stamp `var`, then a plain mark."""
    return [hold_until(var, secs, every), mark(mk)]


def start_acts(text):
    return [mark("s0"), say(".gm on", "FALLBACK, setup: GM for the hops and the reads"), w(1),
            say(".god on", "One cannot die: the fights are read, not survived"), w(1),
            say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible)"), w(0.5),
            lua(LUA_OL, "the card's Lua helpers"), lua("return trtwatch()", "the swing, the combat start and the `.gps` parse are armed"), w(0.5)]


def to_outside():
    return [say(OUTSIDE, "FALLBACK, setup: out of any lair, Dustwallow Marsh before the portal"), w(6),
            until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside: a say sent while the client still loads is lost"), w(2),
            mark("ub"), say(UNBIND, "FALLBACK, setup: the next entry is a new lair (the portal and the walk through the raid are not what the card tests)"),
            wait_for("chat", "instances unbound: ", 10, after="ub", c="read from the say: the reply can land before the wait's first tick")]


def hop_to(guid, why, wait=8):
    return [say(".go creature %d" % guid, "FALLBACK, setup: %s; .go creature follows the live spot of a pathing unit" % why), w(wait)]


def ai_read(name, tag="", also=None):
    """W2: a fresh pick of the unit (as a GM), a `.gps` round trip as the barrier, then `.npc aiinfo` waited for."""
    return [CLEAR, pick(name, every=0.5, mx=20),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s" % name),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), CLEAR, w(0.5)]


def ai_checks(who, tag=""):
    return [E("AIName: ", "chat", after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2: the `.npc aiinfo` reply of %s came (its class is the mode read, in the chat log: the module's class on a C++ world, "
                    "CreatureEventAI on a rows world)" % who)]


def setup_step(text, acts, chk):
    acts = list(acts) + [mark("su")]
    chk = list(chk) + [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=True)


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end puts one there."""
    return [mark(mk), SELF, say(".gps", GPS), w(2)]


# ---- Onyxia's entries

def setup_onyxia(text, anchor=True, name=ONY, entry_guid=47572, extra=None):
    """Unbind, into a fresh lair at her (the fallback), the AI read on her, the walk to the anchor as a GM."""
    acts = start_acts(text) + to_outside() + hop_to(entry_guid, "into a fresh lair at her spawn") + ai_read(name)
    if extra:
        acts += extra
    if anchor:
        acts += [walk_to(*ANCHOR, c="the anchor, the room's middle 21 yd west of her home, unseen (GM): her fights hold it"), w(1)]
    return setup_step(text, acts, ai_checks(name))


def wake_acts(att_mk="a"):
    """GM off at the anchor: her 58 yd look takes One within a second; her attack start sets the mark, One picks her and holds melee."""
    return [mark("pw"), lua("trtCS = nil return 'cs armed'", "the combat start is armed"), say(".gm off", "One is a player"), w(1),
            say(".gm visible on"), w(0.5),
            wait_for("wire", "attack start by 10184 on ", 30, after="pw", mk=att_mk, c="her look takes the player; the mark is her attack start"),
            lua("trtA = GetTime() return 'stamp trtA'", "the card's clock trtA: her attack start"),
            pick(ONY, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]


def leg(n=10):
    """One leg of the hold: n s of melee, the swing settled, a walk back to the anchor (as a player takes his spot again), melee on."""
    return [until("return false", every=1, mx=n, c="the hold: %d s of melee" % n), SWING_SETTLE, MELEE_OFF,
            walk_to(*ANCHOR), walk_to(*ANCHOR), MELEE_ON]


def hold_to(var, secs):
    """Legs of melee up to `secs` s after the stamp `var`: a leg only while the next one fits."""
    return [hold_until(var, secs)]


def push_to(pct, mk=None, dmg=30000, coarse=None):
    """Her health to below `pct` by GM hits (the spell form), a hit a second; `coarse`: a bigger hit first, down to pct + 6."""
    acts = []
    if coarse:
        acts.append(until("return trtpct() < %d" % (pct + 6), every=1, mx=40, sayc=GM_HIT % coarse, face=True,
                          c="FALLBACK: a GM hit of %d, a second, down to %d %% (the setup of the fight)" % (coarse, pct + 6)))
    acts.append(until("return trtpct() < %d" % pct, every=1, mx=80, mk=mk, sayc=GM_HIT % dmg, face=True,
                      c="FALLBACK: a GM hit of %d, a second, until her health is below %d %% (her gate is the C++ / rows HP gate)" % (dmg, pct)))
    return acts


def att(entry):
    return "attack start by %d on " % entry


def guard(after, before, heal=True, hover=False, p2yell=False):
    """The forbids of a P1 / ground fight: no heal or evade of hers, no hover aura, no phase-2 yell, until the window's end."""
    out = []
    if heal:
        out.append(F("hp+ 10184 ", after=after, before=before, quote="she does not heal or evade (a rise of her health is the core's evade or the unreachable-target stop)"))
    if hover:
        out.append(F("aura+ 10184 17131", after=after, before=before, quote="no Hover (17131) on her yet: she has not left the ground"))
    if p2yell:
        out.append(F(Y_P2, "chat", after=after, before=before, quote="no phase-2 yell yet (-1249002)"))
    return out


def timed(att_line, text, p0, span, quote, since, mn=1, **kw):
    """A timed line: the window starts p0 s after the first `attack start` (the wire line `att_line`) and lasts `span` s."""
    return E(text, after=since, anchor=att_line, plus=p0, within=span, mn=mn, quote=quote, **kw)


def lead_note():
    return ("Lead faction: One (Alliance): the lair is entered from Dustwallow Marsh by both factions and Onyxia (faction 103), Axelus and the "
            "trash are hostile to both: neutral content, so One leads (SHEET 4.1).")


# ==== the cards
TRASH_WHY = ("the card plays in the lair's room at her spawn (a hop lands there, past the way in); the Setup does only its subject and nothing "
             "is cleared: the party is god, and no window reads an entry but the card's own")


def kill_pick(name, tag):
    """A GM `.die` of the living `name` the hop landed on, one at a time, read back by the wire's death line."""
    n = esc(name)
    return [mark(tag), until("return trtpick('%s')" % n, every=0.5, mx=16), w(0.5),
            # the client drops the selection when the GM `.die` lands, and a `.die` with nothing selected kills One (ol-warders-20261223-094732:
            # `hp- player 0/2609` at the second line): no target ends the loop too, the `hp-` premise still wants the unit's death
            until("return not UnitName('target') or UnitIsDead('target') and true or false", every=1, mx=6, sayc=".die", face=True,
                  c="FALLBACK, setup: a GM `.die`, said until the picked %s is dead" % name),
            w(1.5), mark(tag + "e"), CLEAR]


def kill_checks(tag, entry, who):
    return [E("hp- %d 0/" % entry, "wire", after=tag, before=tag + "e", mn=1, premise=True,
              quote="%s is dead before her wake (the GM `.die` landed); otherwise cannot judge" % who)]


def stop_melee(on=False):
    return ([MELEE_ON] if on else []) + [SWING_SETTLE, MELEE_OFF]


def to_p2_acts(coarse=150000):
    """From the pull: the mark p2s, then her health below 64 % by GM hits, the mark p2."""
    return [mark("p2s")] + push_to(64, mk="p2", dmg=30000, coarse=coarse)


# The take-off and landing waits read from the push's start (p2s / p3s), not from the until's mark: p2 / p3 is the
# moment the client saw her health under the gate, a hit or so after the server crossed it, and her emote can come
# before it (w1-20261125-031854 ol-cindarion: already at the departure point, her emote 254 at .186, p2 at .241).
def takeoff_acts():
    return [wait_for("wire", "emote 254 by 10184", 25, after="p2s", mk="t"), lua("trtT = GetTime() return 'stamp trtT'", "the card's clock trtT: her take-off")]


def to_p3_acts(coarse=150000):
    return [mark("p3s")] + push_to(39, mk="p3", dmg=30000, coarse=coarse)


def landing_acts():
    return [wait_for("wire", "emote 293 by 10184", 25, after="p3s", mk="l"), lua("trtL = GetTime() return 'stamp trtL'", "the card's clock trtL: her landing")]


def pull_step(name="Pull", text="One is a player at the anchor: she wakes and attacks, One holds melee", to=None, extra=None):
    """`extra`: checks of the pull's window pw..pz (the mark pz ends the step)."""
    a = wake_acts() + ([w(0.5), mark("pz")] if extra else [])
    c = [E(att(ONY_E), "wire", after="pw", within=30, mn=1, premise=True, quote="she wakes and attacks One (the pull); otherwise cannot judge")]
    return Step(name, text, a, c + (extra or []))


def p2_step(extra_checks=None, extra_acts=None):
    a = to_p2_acts() + (extra_acts or [])
    c = [E("hp- 10184 ", "wire", after="s2", before="p2", mx=0, quote="she is alive"),
         ] if False else []
    c += [E(Y_P2, "chat", after="p2", within=6, mn=1, premise=True, quote="the push under 65 % reaches her gate (her yell -1249002); otherwise cannot judge")]
    c += (extra_checks or [])
    return Step("To phase 2", "Her health goes below 65 %: she yells, takes off", a + takeoff_acts(), c)


# ------------------------------------------------------------------------------------------------------------ ol-wake
def card_wake():
    acts = start_acts("") + to_outside() + hop_to(47572, "into a fresh lair at her spawn") + ai_read(ONY) + [
        walk_to(*WAKE_START, c="81 yd from her spawn, outside her look (58 yd plus both bounding radii, about 73.4 yd), unseen (GM)"), w(1)]
    setup = setup_step("Setup: a new lair, the world proof (W2 at Onyxia), One 81 yd west of her", acts, ai_checks(ONY))
    a = [say(".gm off", "One is a player (outside her look: 81 yd)"), w(1), say(".gm visible on"), w(2),
         mark("w"), walk_to(-45.0, -215.0, "One walks in: he enters her look about 7 yd in, a second of the walk (her look is every second)"),
         wait_for("chat", Y_WAKE, 10, after="w"), w(3), mark("sd"), say(".debug instancedata 0", "FALLBACK, a GM read: the instance slot 0"), w(2), mark("sde")]
    c = [F(att(ONY_E), "wire", after="s1", before="w", quote="she does not look at One before he walks in (the 81 yd standing is outside her look)"),
         E(att(ONY_E), "wire", after="w", within=4.5, mn=1, quote="OW1 (`bo:269-297` / `ro:51`, 1018401): the first player within 58 yd (plus both radii) is attacked at her next look: her attack start on One in w..w+4.5 (about 1 s of walk, the 1 s look, the 1.5 s edge)"),
         E(Y_WAKE, "chat", after="w", within=4.5, mn=1, mx=1, quote="OW3 (`bo:339-351` / `ro:52`, 1018402): she yells -1249000 \"How fortuitous\" once, in w..w+4.5"),
         E("Instance data 0 = 1", "chat", after="sd", before="sde", mn=1, quote="OW3 (D23): slot 0 of the instance is 1 (she is in combat)")]
    st = Step("Wake", "One walks in to her 58 yd look: she wakes, attacks him, yells, and the instance slot is 1", a, c)
    hd = ["Measures W2 (at Onyxia), OW1, OW3. OW2 (the stealth, D7) needs a stealth class and OW4 / OW5 have their own cards. The walk-in point is the "
          "room's west end, 81 yd from her spawn after the GM's walk: her look is 58 yd plus both bounding radii (about 73.4 yd centre to centre), "
          "so One enters it about 7 yd into the walk."]
    add("ol-wake", "Onyxia", "Onyxia's Lair: Onyxia's wake -- the 58 yd look, her attack, the yell, slot 0 (W2, OW1, OW3)",
        finish(setup, [st]), 90, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-warders
def card_warders():
    acts = start_acts("") + to_outside() + hop_to(2593522, "into a fresh lair at the Warder 2593522 (114 yd west of her)") + kill_pick("Onyxian Warder", "k1")
    acts += hop_to(52049, "to the Warder 52049", wait=4) + kill_pick("Onyxian Warder", "k2")
    acts += hop_to(47572, "to her spawn", wait=6) + ai_read(ONY) + [walk_to(*ANCHOR), w(1)]
    chk = ai_checks(ONY) + kill_checks("k1", 12129, "the Warder 2593522") + kill_checks("k2", 12129, "the Warder 52049")
    setup = setup_step("Setup: a new lair, the Warders 2593522 and 52049 killed one by one, the world proof (W2 at Onyxia), One at the anchor", acts, chk)
    a = wake_acts() + [w(6)] + stop_melee()
    c = [E(att(ONY_E), "wire", after="pw", within=30, mn=1, premise=True, quote="she wakes and attacks One (the aggro); otherwise cannot judge")]
    st_wake = Step("Wake", "One is a player at the anchor: she wakes and attacks", a, c)

    def read(tag, guid):
        return [say(".gm on", "FALLBACK, a GM read"), w(1), say(".go creature %d" % guid, "FALLBACK, a GM read: the hop to the Warder's spawn"), w(4), CLEAR,
                lua("TargetByName('Onyxian Warder', true) return 'wpick'", "the Warder by name, no nearest-enemy fallback"), w(1),
                mark(tag), lua("if UnitName('target') ~= 'Onyxian Warder' then return 'w%d=none' end "
                               "if UnitIsDead('target') then return 'w%d=dead' end "
                               "if not CheckInteractDistance('target', 2) then return 'w%d=far' end return 'w%d=alive'" % (guid, guid, guid, guid),
                               "the Warder at its spawn: alive, dead, or only a farther namesake (11 yd: the hop stands on its spawn)"),
                w(1.5), mark(tag + "e"), CLEAR]

    st52 = Step("Warder 52049", "The Warder 52049 killed before her wake is alive again at its spawn", read("r1", 52049),
                [E("w52049=alive", "lua", after="r1", before="r1e", mn=1,
                   quote="OW5 (`bo:353-357` / `ro:103-107`): the killed Warder 52049 is alive again after her aggro (both modes respawn it)")])
    st22 = Step("Warder 2593522", "The Warder 2593522 killed before her wake is alive again at its spawn", read("r2", 2593522),
                [E("w2593522=alive", "lua", after="r2", before="r2e", mn=1,
                   quote="OW5 (`bo:353-357` / 2490204, D6): the killed Warder 2593522 (114 yd from her) is alive again (every dead Warder within 200 yd)")])
    hd = ["Measures W2, OW5. The Warder 52049 stands near her and 2593522 114 yd from her: both are in the 200 yd search of the C++ and of the rows (D6), "
          "each read in its own step. The Warders are killed by GM `.die` in the Setup (one at a time, read back by `hp- 12129 0/`), the aggro is the "
          "player's walk-in at the anchor, the reads are a hop to the spawn and a Lua alive-or-dead read."]
    add("ol-warders", "Onyxia", "Onyxia's Lair: her aggro respawns the dead Warders (W2, OW5)", finish(setup, [st_wake, st52, st22]), 150, hd,
        trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-p1
# F2's repeat is a count, not a gap: the C++ Cleave timer retries only when the cast can go (`bo:401-407`, DoCastSpellIfCan), and
# on w2-20261125-091355 a Wing Buffet (09:14:48.4) threw One, she chased him (50.0-52.3) and breathed (52.2-54.3), so the Cleave
# after 45.7 came at 54.4, an 8.7 s gap; the green runs before had gaps of 2.3-5.9 s.
def card_p1():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    a = wake_acts() + leg(10) + leg(10) + [hold_until("trtA", 27), mark("pe")]
    c = [E(att(ONY_E), "wire", after="pw", within=30, mn=1, premise=True, quote="she wakes and attacks One (the pull); otherwise cannot judge")]
    c += [timed(att(ONY_E), "start 19983 by 10184", 1, 5.5, "F2 (`bo:187`, `bo:467-473` / `ro:61`, 1018411): Cleave 19983 at 2-5 s: a+1..a+6.5", "a"),
          timed(att(ONY_E), "start 19983 by 10184", 1, 26, "F2: Cleave again every 2-5 s: three and more in a+1..a+27 (a throw, her chase and a "
                "breath can hold one up to 9 s: the cast waits while she cannot cast it, `bo:401-407`)", "a", mn=3),
          timed(att(ONY_E), "start 15847 by 10184", 4, 2.5, "F3 (`bo:190`, `bo:506-512` / `ro:62`, 1018412): Tail Sweep 15847 at 5 s: a+4..a+6.5", "a"),
          timed(att(ONY_E), "start 18435 by 10184", 9, 12.5, "F1 (`bo:186`, `bo:456-465` / `ro:60`, 1018410): Flame Breath 18435 at 10-20 s: a+9..a+21.5", "a"),
          timed(att(ONY_E), "start 18500 by 10184", 9, 12.5, "F4 (`bo:188`, `bo:475-487` / `ro:63`, 1018413): Wing Buffet 18500 at 10-20 s: a+9..a+21.5", "a"),
          timed(att(ONY_E), "start 19633 by 10184", 14, 12.5, "F5 (`bo:189`, `bo:489-504` / `ro:64`, 1018414): Knock Away 19633 at 15-25 s: a+14..a+26.5", "a")]
    c += guard("pw", "pe", hover=True, p2yell=True)
    st1 = Step("Pull", "One is a player at the anchor and holds melee: she wakes and fights him 27 s (Cleave, Tail Sweep, Flame Breath, Wing Buffet, Knock Away)", a, c)
    a = [MELEE_ON] + leg(8) + [say(".gps", GPS), hold_until("trtA", 48), mark("te")]   # the chat line the phase-2 yell's forbid needs
    c = [E("start 21919 by 10184", "wire", after="s2", within=17, mn=1,
           quote="F6 (`bo:191`, `bo:514-520` / 2490128, D1): Thrash 21919 on herself at 10-15 s (the first one in a+27..a+44, any 17 s holds one)")]
    c += guard("s2", "te", hover=True, p2yell=True)
    st2 = Step("Thrash", "The fight goes on: Thrash", a, c)
    # Under `.god` the core keeps One at 1 hit point, so the first blow after `.god off` kills him, whoever strikes it. Her
    # yell answers her own kill only (`bo:418-421` KilledUnit / rows 1018403, event 5): on w2-20261125-032229 Cindarion's
    # Fireball Volley struck it and she did not yell. The god goes off right after one of his volleys (every 15-18 s,
    # `bo:1016-1033`), so her next blow, within a few seconds, is the one. That blow can land before `.modify hp 1` (i1-20261125-041046:
    # 0.28 s after the god's end), so the death is the wire's `hp- player 0/` line, waited for from gd, not a later poll of the client.
    # A throw (Wing Buffet, Knock Away) can leave One in the air at the god's end, and the landing's fall damage then kills him
    # with no blow of hers (i1-20261125-053611: Wing Buffet 05:39:46.5, `hp- player 0/1 (-1)` at 48.8, no yell), so One
    # takes Slow Fall (130) before the god goes off: no fall damage, the kill is a blow.
    # The wire's `spell 33437 by 50143` line is the volley's cast, and its fireball is still in the air for about 2 s: on
    # w1-20261125-055421 the cast came at 05:56:08.3 and the fireball killed One at 10.3, after the god's end (the combat
    # log's "Cindarion's Fireball Volley hits you"). So the god goes off 4 s after the cast line, once the fireball has landed.
    # Her throws push One west, and she follows: on w2-20261125-060933 a Knock Away (06:11:18.0) landed him at x -97.4, 11 yd
    # from the trash at the room's mouth (Inciters 2593520 / 2593521, Flamespawn 2593517, Warder 2593522, all near x -110),
    # and an Inciter's blow killed him with no yell. The Warder cannot be cleared (OW5 brings it back at her wake), so One walks
    # back to the anchor after the volley, while its fireball flies, and the god goes off from there.
    a = stop_melee(True) + [mark("vw"), wait_for("wire", "spell 33437 by 50143", 25, after="vw", c="a volley of Cindarion's: the next is 15 s away"),
                            lua("trtV = GetTime() return 'stamp trtV'", "the volley's cast: its fireball lands about 2 s later (w1-20261125-055421)"),
                            walk_to(*ANCHOR), walk_to(*ANCHOR),
                            until("return GetTime() - trtV >= 4", every=0.2, mx=60, c="4 s after the volley's cast: its fireball has landed"),
                            SELF, mark("sf"), say(".aura 130", "FALLBACK: Slow Fall on One, so a throw's landing cannot kill him (the kill must be her blow)"),
                            wait_for("wire", "aura+ player 130 x", 5, after="sf"),
                            SELF, say(".god off", "FALLBACK: One's death is this step's subject (OW6): god off, then one hit point"), mark("gd"),
         wait_for("chat", "Mode GOD : [OFF]", 10, after="gd"), w(0.5), SELF, say(".modify hp 1", "FALLBACK: One's one hit point, so her next blow kills him"), w(1.5),
         MELEE_ON, wait_for("wire", "hp- player 0/", 90, after="gd", mk="k", c="One's death: the mark is the line of the killing blow"), MELEE_OFF, w(4), mark("ke")]
    c = [E("Mode GOD : [OFF]", "chat", after="gd", within=10, mn=1, premise=True, quote="One's god mode is off (`.god off`, its reply); otherwise a kill of One cannot be judged"),
         E(Y_KILL, "chat", anchor="hp- player 0/", after="gd", within=5, mn=1, mx=1,
           quote="OW6 (`bo:425-428` / `ro:53`, 1018403): she yells -1249001 \"Learn your place mortal!\" when she kills a player, within 5 s of the killing blow "
                 "(one server update sends both: the chat line can be stamped before the wire's)")]
    c += [E("aura+ player 130 x", "wire", after="sf", before="gd", mn=1, premise=True,
            quote="One has Slow Fall before the god's end: a throw's landing cannot be the killing blow; otherwise cannot judge"),
          E("hp- player 0/", "wire", after="sf", within=28, mn=1, premise=True,
            quote="One dies within 28 s of his Slow Fall (it lasts 30 s, and it drops on the death tick itself): a landing cannot be the killing blow; otherwise cannot judge"),
          F("spell 33437 by 50143", after="gd", before="k", premise=True,
            quote="no Fireball Volley of Cindarion's between the god's end and One's death: the killing blow is hers; otherwise cannot judge"),
          F("Cindarion's Fireball Volley hits you", "combat", after="gd", before="ke", premise=True,
            quote="no blow of Cindarion's lands on One from the god's end to the step's end (a fireball cast before the god's end lands later): the killing blow is hers; otherwise cannot judge"),
          F("Onyxian ", "combat", after="gd", before="ke", premise=True,
            quote="no blow of her trash (Onyxian Inciter, Flamespawn, Warder) lands on One from the god's end to the step's end: the killing blow is hers; otherwise cannot judge"),
          F("hp+ 10184 ", after="s3", before="k", quote="she does not evade or heal before One's death"),
          F("aura+ 10184 17131", after="s3", before="k", quote="no Hover (17131) before One's death (she stays in phase 1)")]
    st3 = Step("Death", "One dies to her: the yell on a killed player (OW6)", a, c)
    # The god goes on before the revive: she evades home after the kill, resets, and wakes again on One's return, so a revived
    # One without the god died a second time at once (w2-20261125-060459: revived 06:07:06.0, her wake yell and "Learn your place"
    # at 06:07:06.9, the god only at 08.1).
    a = [SELF, say(".god on", "FALLBACK, before the revive: her next blow cannot kill One again"), w(1), SELF, say(".revive", "FALLBACK, after the death: One is up again"), w(2),
         SELF, say(".modify hp 500000", "FALLBACK: One's health back"), w(1), mark("rv"),
         lua("return 'alive=' .. (UnitIsDead('player') and 'no' or 'yes')", "One is alive"), w(1.5), mark("rve")]
    c = [E("alive=yes", "lua", after="rv", before="rve", mn=1, premise=True, quote="One is up again after the card (the Restore); otherwise the next run starts dead")]
    st4 = Step("Restore", "Restore: One revived, god on", a, c, control=True)
    hd = ["Measures W2, F1-F6, OW6. One dies in the last step only (`god_off_reason`): every earlier step forbids her heal or evade, the Hover aura (17131) and "
          "her phase-2 yell, until One's death. F6 (Thrash) is read in a step of its own, after the first 27 s."]
    add("ol-p1", "Onyxia", "Onyxia's Lair: Onyxia's phase 1 -- Flame Breath, Cleave, Tail Sweep, Wing Buffet, Knock Away, Thrash, her yell on a kill (F1-F6, OW6)",
        finish(setup, [st1, st2, st3, st4]), 120, hd, trash_why=TRASH_WHY,
        god_off="the player dies to her in the Death step: OW6, the yell on a killed player (the `.god off` and one hit point; the Restore revives him)")



def p2_premises():
    return [E(Y_P2, "chat", after="p2", within=6, mn=1, premise=True, quote="the push under 65 % reaches her gate (her yell -1249002); otherwise cannot judge"),
            E("emote 254 by 10184", "wire", after="p2", within=20, mn=1, premise=True, quote="she takes off (emote 254); otherwise cannot judge")]


def p2_step(name="To phase 2", text="Her health goes below 65 %: she yells and takes off", checks=None, hold=0, tail=None, holds=None, pre=None):
    """The push under 65 % (p2) and her take-off (t), optionally held `hold` s after it (the mark te), or `holds` = [(secs, mark)].
    `pre` = actions before the melee hold (a lab aid of the card)."""
    a = list(pre or []) + [MELEE_ON] + to_p2_acts() + takeoff_acts()
    if hold:
        a += [hold_until("trtT", hold), mark("te")]
    for secs, mk in (holds or []):
        a += [hold_until("trtT", secs), mark(mk)]
    a += (tail if tail is not None else stop_melee())
    return Step(name, text, a, checks if checks is not None else p2_premises())


def p3_step(name="To phase 3", text="Her health goes below 40 %: she yells and lands", checks=None, hold=0, pre=None):
    """The push under 40 % (p3) and her landing (l), then the melee hold on her, optionally held `hold` s after it (the mark le).
    The default premises end at the mark lz right after the landing: a `within` past the last action would hold the step open
    and the next step's clock trtL would already be late at its start."""
    a = list(pre or []) + to_p3_acts() + landing_acts() + [mark("lz"), MELEE_ON]
    if hold:
        a += [hold_until("trtL", hold), mark("le")]
    return Step(name, text, a, checks if checks is not None else [
        E(Y_P3, "chat", after="p3", before="lz", mn=1, premise=True, quote="the push under 40 % reaches her gate (her yell -1249003); otherwise cannot judge"),
        E("emote 293 by 10184", "wire", after="p3", before="lz", mn=1, premise=True, quote="she lands (emote 293); otherwise cannot judge")])


# ------------------------------------------------------------------------------------------------------------ ol-takeoff
def card_takeoff():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    c = [E(Y_P2, "chat", after="p2", within=5, mn=1, mx=1, quote="T1 (`bo:844-849`, `bo:678-694` / `ro:65`, 1018415): under 65 % she yells -1249002 once (p2..p2+3)"),
         E("emote 254 by 10184", "wire", after="p2", within=20, mn=1, mx=1, quote="T2 (`bo:792-800` / `ro:66`, 1018416): at the departure point her emote 254, once"),
         E("attack stop by 10184", "wire", after="p2", within=20, mn=1,
           quote="T2 (D28): her melee goes off at the take-off (one ATTACKSTOP in p2..p2+20; the sheet's t-1..t+1 has no negative offset)"),
         E("aura+ 10184 17131", "wire", after="t", within=8, mn=1, quote="T3 (`bo:705-717` / `ro:188-197`, 1018501): Hover 17131 on her within a few seconds of the emote (t+1..t+6)"),
         F("aura+ 10184 17131", after="s2", before="p2", quote="T3: no Hover before the push (she is on the ground)"),
         F(att(ONY_E), after="t", before="te", quote="T4 (`bo:228-251`, `bo:798` / melee off): no ATTACKSTART by her while she is airborne (t..t+8)"),
         F("melee by 10184 ", after="t", before="te", quote="T4: no melee hit from her while she is airborne (t..t+8)"),
         F("hp+ 10184 ", after="s2", before="te", quote="she does not heal or evade (a rise of her health is the core's evade)")]
    st = p2_step(checks=c, hold=8)
    hd = ["Measures T1-T4. The take-off is the push under 65 % by GM hits (a hit a second, the spell form: no swing of One's), her emote 254 is the mark t. "
          "T1's \"none before p2\" is read in the pull step, whose chat log has her wake yell; the push itself cannot carry it (the yell comes with the "
          "hit that crosses 65 %, up to a second before the mark p2 that reads it)."]
    pull = pull_step(extra=[F(Y_P2, "chat", after="pw", before="pz", quote="T1: no phase-2 yell (-1249002) while her health is over 65 % (the pull; its chat log has her wake yell)")])
    add("ol-takeoff", "Onyxia", "Onyxia's Lair: Onyxia's take-off at 65 % -- the yell, emote 254, Hover, no melee in the air (T1-T4)",
        finish(setup, [pull, st]), 90, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-flight
def card_flight():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    c = p2_premises() + [E("move 10184 fly", "wire", after="t", before="fe", mn=3, quote="V1 (`bo:527-539`, `bo:605-638` / `ro:75-82`, 1018425-1018432): a move every 15-25 s: at least three move lines in t..t+60"),
         E(Y_BREATH, "chat", after="t", before="fe", mn=1, premise=True, quote="V2: the breath came in the 60 s (her first move roll is forced to a breath, `.lab roll force 10184 0 99 85 1`); otherwise cannot judge"),
         E("start 22191 by 10184", "wire", any_=["start 22197 by 10184", "spell 22191 by 10184", "spell 22197 by 10184"], anchor=Y_BREATH, anchor_log="chat", after="t", within=8, mn=1,
           quote="V2 (`bo:543-554`, `bo:617-627` / `ro:228-339`, D13): after the breath emote the Heated Ground spell 22191 or 22197 is cast, its start or its hit line (Heated Ground is cast triggered: the go line is the sure one), within 8 s: the 5 s of `bo:543-554`, the 1.5 s edge, the emote's chat line against the wire's clock"),
         E("start 18392 by 10184", "wire", after="t", before="fe", mn=3, quote="V3 (`bo:557-573` / `ro:83`, 1018433): Fireball 18392 at least three times in t..t+60"),
         F("emote 293 by 10184", after="t", before="fe", quote="she does not land while she flies (no emote 293)"),
         F("hp+ 10184 ", after="s2", before="fe", quote="she does not heal or evade")]
    roll = [say(".lab roll force 10184 0 99 85 1", "FALLBACK, a lab aid, C++ world (w2): the move roll is urand(0, 99), a breath is 70 or more; her first move roll is a Deep Breath, the later moves roll as they do (without it the 60 s hold has two or three moves at 30 % each, about 40 % without any breath)"),
            say(".lab roll force 10184 1 100 85 1", "FALLBACK, a lab aid, rows world (w1): the same roll is urand(1, 100) (start-script chances 35/35/30), a breath is 71 or more; the row for the other world stays unused"),
            w(0.5)]
    st = p2_step(name="Flight", text="She takes off and flies for a minute: her moves, the Deep Breath and the Fireball", checks=c, holds=[(62, "fe")], pre=roll)
    hd = ["Measures V1-V3. Two steps of the way in (the pull, the push under 65 %) are the premises; the flight itself is one step of 62 s from the take-off. "
          "V3's \"none while she moves\" is not read (the move line has no end on the wire)."]
    add("ol-flight", "Onyxia", "Onyxia's Lair: Onyxia's flight -- the moves, the Deep Breath, the Fireball (V1-V3)",
        finish(setup, [pull_step(), st]), 240, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-whelps
def card_whelps():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    c = p2_premises() + [E("seen 11262", "wire", after="t", before="h1e", mn=16, mx=16, per_unit=True,
           quote="H1 (`bo:200-201`, `bo:575-588` / `ro:198-213`, 1018503): the first wave: 16 whelps seen in t..t+20 (a pair a second, the first about t+9)"),
         E("seen 11262", "wire", after="h2s", before="h2e", mn=6, mx=8, per_unit=True,
           quote="H2 (`bo:589-602` / `ro:84`, 1018434): the second wave: 6 or 8 whelps seen in t+44..t+62"),
         E(att(11262), "wire", anchor="seen 11262", after="t", within=3, mn=1,
           quote="H3 (`bo:396-408`, `wh:24-27` / `ra:14-24`, 1126201): a whelp attacks within 3 s of its first sight (the sheet says 2 s; the upper edge's 1.5 s)"),
         F("emote 293 by 10184", after="t", before="h2e", quote="she does not land while the whelps come")]
    st = p2_step(name="Whelps", text="She takes off and the whelps come: sixteen first, then a second wave", checks=c,
                 holds=[(22, "h1e"), (44, "h2s"), (62, "h2e")])
    hd = ["Measures H1-H3. H1's two spots (y about -254 and -177) are not read: the wire gives each whelp's first sight at its place, but a check "
          "on a place needs the line's unit, which a substring of the line cannot tie."]
    add("ol-whelps", "Onyxia", "Onyxia's Lair: Onyxia's whelps in the flight -- 16, then a second wave (H1-H3)",
        finish(setup, [pull_step(), st]), 150, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-landing
def card_landing():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    a = to_p3_acts() + landing_acts() + [MELEE_ON, hold_until("trtL", 1), mark("l1"), hold_until("trtL", 10), mark("le")]
    c = [E(Y_P3, "chat", after="p3", within=25, mn=1, mx=1, quote="L1 (`bo:836-841` / `ro:85`, 1018435): under 40 % she yells -1249003 once (p3..p3+25)"),
         E("emote 293 by 10184", "wire", after="p3", within=25, mn=1, mx=1, quote="L3 (`bo:802-809` / `ro:86`, `ro:340-344`, 1018436): she lands: emote 293, once"),
         F("emote 293 by 10184", after="s3", before="p3", quote="L3: no landing before the push (the yell's emote came before it: a47's B268)"),
         E("start 18431 by 10184", "wire", any_=["spell 18431 by 10184"], after="l", within=4, mn=1,
           quote="L3: Bellowing Roar 18431 at the landing (`bo:804`, cast triggered: no start line, its go line 1.6 s after the emote; l..l+4)"),
         E("aura- 10184 17131", "wire", after="p3", within=14, mn=1, quote="L2 (`bo:723-738` / `ro:158-166`): Hover 17131 is gone by the landing (p3..p3+12)"),
         E(att(ONY_E), "wire", after="l", within=8, mn=1, quote="L4 (`bo:740-762` / `ro:345-348`): she attacks One (ATTACKSTART) within 6 s of the landing"),
         F(att(ONY_E), after="p3", before="l", quote="L4: no ATTACKSTART by her between the push and the landing"),
         E("move 10184 run", "wire", any_=["move 10184 walk"], after="l", before="le", mn=1, quote="L4: after the landing her move lines walk or run"),
         F("move 10184 fly", after="l1", before="le", quote="L4 (a47's B270 clause): no move with the fly flag from l+1 on"),
         F("hp+ 10184 ", after="s3", before="le", quote="she does not heal or evade")]
    st = Step("To phase 3", "Her health goes below 40 %: she yells and lands", a, c)
    hd = ["Measures L1-L4. L3 \"none before p3\" is read on the wire (emote 293); L1's yell \"none before\" is read in the pull step, whose chat log has "
          "her wake yell (the push under 40 % cannot carry it: the yell comes with the crossing hit, before the mark p3 that reads it)."]
    pull = pull_step(extra=[F(Y_P3, "chat", after="pw", before="pz", quote="L1: no phase-3 yell (-1249003) in phase 1 (the pull; its chat log has her wake yell)")])
    add("ol-landing", "Onyxia", "Onyxia's Lair: Onyxia's landing at 40% -- the yell, emote 293, Bellowing Roar, the walk in (L1-L4)",
        finish(setup, [pull, p2_step(), st]), 150, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-p3
P3_SPOT = (0.7, -212.0)  # her home, east of her landing spot (-8.9 -212.8): her throws go east, away from her leash line x -95


def p3_back():
    """One takes his spot east of her again (as a tank does after a throw), melee on: P3's throws add up over its 113 s."""
    return [SWING_SETTLE, MELEE_OFF, walk_to(*P3_SPOT), walk_to(*P3_SPOT), MELEE_ON]


def p3_hold(var, start, end, leg=10):
    """The melee hold from `start` to `end` s after `var`, One back at his spot every `leg` s (a slip only makes the window longer)."""
    acts = []
    t = start + leg
    while t < end - 3:
        acts += [hold_until(var, t)] + p3_back()
        t += leg
    return acts + [hold_until(var, end)]


def card_p3():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    st0 = p3_step(pre=[walk_to(*P3_SPOT, c="east of her landing spot (-8.9 -212.8), at her home: her Wing Buffet and Knock Away throw One east, "
                                           "away from her leash line x -95 (`bo:303-304`)")])
    a = [MELEE_ON, hold_until("trtL", 3), mark("m3"), hold_until("trtL", 9), say(".gps", GPS), hold_until("trtL", 11), mark("m11")]
    c = [E("start 19983 by 10184", "wire", after="m3", before="m11", mn=1, quote="P5 (D1; `bo:765-770`, `docs/ar11`'s resume clause): her P1 kit runs on: Cleave in l+3..l+10"),
         F(Y_P2, "chat", after="m3", before="m11", quote="no phase-2 yell after the landing (-1249002)")]
    st1 = Step("Landed", "She is down: her old kit runs on (Cleave) and she does not yell the phase-2 text", a, c)
    a = [MELEE_ON, hold_until("trtL", 12), mark("r0")] + p3_hold("trtL", 12, 66) + [mark("r1")]
    c = [E("start 18431 by 10184", "wire", after="r0", before="r1", mn=2,
           quote="P1 (`bo:642-653` / `ro:87`, 1018437): Bellowing Roar again, at least twice in l+12..l+66 (the timer of 15-30 s set at the landing runs from l+3, "
                 "when the transition ends: the second one by l+63, the 1.5 s edge)"),
         E("start 18431 by 10184", "wire", anchor="start 18431 by 10184", after="r0", plus=14, within=17.5, mn=1,
           quote="P1: the first Roar's gap: another Roar 14..31.5 s after the first one of the step"),
         E("spell 17731 by ", "wire", anchor="spell 18431 by 10184", after="r0", within=1, mn=1,
           quote="P2 (`spell_script_target:42`): the eruption: the first Roar of the step activates the fissures, whose 17731 lands with the Roar's go line "
                 "(a trap's cast has no start line: `spell 17731 by <fissure>`)")]
    st2 = Step("Roar", "Bellowing Roar every 15-30 s and the eruption", a, c)
    a = ([MELEE_ON] + p3_back() + [hold_until("trtL", 68), lua("trtH = GetTime() return 'stamp trtH'", "the window's clock trtH: a late step start cannot shorten it"),
          mark("t0")] + p3_hold("trtH", 0, 22) + [mark("t1")])
    c = [E("start 21919 by 10184", "wire", after="t0", before="t1", mn=2, quote="P5 (`bo:516-517`, `bo:770` / 2490129, D1): Thrash 21919 every 5-7 s in P3, at least twice in 22 s")]
    st3 = Step("Thrash", "Phase 3: Thrash", a, c)
    a = [MELEE_ON]
    for i in range(3):  # each window is 7 s on its own clock trtW after One is back at his spot: a walk can only lengthen it
        a += p3_back() + [lua("trtW = GetTime() return 'stamp trtW'", "the window's clock trtW"), mark("w%d" % i), hold_until("trtW", 7)]
    a += [mark("w3")]
    c = [E("seen 11262", "wire", after="w0", before="w1", mn=1, quote="P3 (`bo:655-665` / 1018438, D3): a single whelp every 1-6 s: one seen in each 7 s window (1)"),
         E("seen 11262", "wire", after="w1", before="w2", mn=1, quote="P3: one seen in each 7 s window (2)"),
         E("seen 11262", "wire", after="w2", before="w3", mn=1, quote="P3: one seen in each 7 s window (3)")]
    st4 = Step("Pace", "Phase 3: a single whelp every 1-6 s", a, c)
    hd = ["Measures P1-P3, P5. The time in P3 is cut into four steps (a window cannot cross a step's end): the Cleave, the Roar and the eruption, Thrash "
          "(D1), the whelp pace (D3). Every step holds melee on her: a melee hold ends with its step, and an idle One thrown by Wing Buffet or Knock "
          "Away past her leash line makes her evade. One waits for the landing east of her landing spot, so the throws go away from that line "
          "(both first runs: One west of her, thrown to x -112 / -119, her evade at l+39 / l+61). The throws still add up over P3's 113 s (i3: thrown to x -107 by l+90, her evade at l+95), so every "
          "P3 step walks One back to his spot east of her every 10 s and before each whelp window. The sheet's nine consecutive 7 s windows over "
          "l+10..l+70 are three from l+92 on, each 7 s on its own clock after One is back: the pace is the same, the time is later because the "
          "Roar's two gaps take l+12..l+66 first."]
    add("ol-p3", "Onyxia", "Onyxia's Lair: Onyxia's phase 3 -- Bellowing Roar, the eruption, Thrash, the whelp pace (P1-P3, P5)",
        finish(setup, [pull_step(), p2_step(), st0, st1, st2, st3, st4]), 330, hd,
        trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-hatchers
def card_hatchers():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    c = [E("emote 293 by 10184", "wire", after="p3", within=25, mn=1, premise=True, quote="she lands (emote 293); otherwise cannot judge"),
         E("seen 50144", "wire", after="l", before="le", mn=2, per_unit=True, quote="L5 (`bo:752-753` / 1018502, D4): two Hatchers 50144 at her landing, summoned at l+3 (seen in l..l+12)"),
         E("start 19717 by 50144", "wire", after="l", before="le", mn=1, quote="Y3 (`u11:172`, D4): a Hatcher casts Rain of Fire 19717 by l+12: summoned at l+3, its first cast 3-5 s later (`u11:267`), a run of up to 2 s into range, the 1.5 s edge")]
    st = p3_step(name="Hatchers", text="She lands: two Hatchers come and one casts Rain of Fire", checks=c, hold=12)
    hd = ["Measures L5, Y3. The landing step reads the Hatchers only; the landing itself is read by ol-landing."]
    add("ol-hatchers", "Onyxia", "Onyxia's Lair: the Hatchers at her landing -- two Hatchers, Rain of Fire (L5, Y3)",
        finish(setup, [pull_step(), p2_step(), st]), 150, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-cindarion
# His airborne AttackStart is Attack(target, false) (`bo:932-947`): no SMSG_ATTACKSTART, so his joining is read by his target line.
CIN_ON = "target 50143 -> player"


# Whether the pick took him, not what is selected: with nothing selected, her next swing at One selects her (the client's
# 1.12 auto-select), so a read 1 s after a refused pick says Onyxia whenever a swing falls in that second.
CIND_READ = "return 'cind=' .. (UnitName('target') == 'Cindarion' and 'Cindarion' or 'none')"


def card_cindarion():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    CIN = "Cindarion"
    a = wake_acts() + [w(1), CLEAR, lua("TargetByName('Cindarion', true) return 'c1pick'", "C1: One (a player) tries to pick the unselectable Cindarion"), w(1),
                       lua(CIND_READ, "whether One has Cindarion selected"), CLEAR, pick(ONY, every=0.5, mx=16), w(0.5), FACE] + \
        leg(10) + [hold_until("trtA", 22), mark("ce")]
    c = [E("cind=none", "lua", after="s1", before="ce", mn=1, quote="C1 (`bo:897-913`, D5): at rest he is not selectable: a player's pick does not select him"),
         E(CIN_ON, "wire", after="a", within=8, mn=1,
           quote="OW4 / C2 (`bo:344-346`, `bo:932-956`, D5): he joins her fight: his target turns to One (airborne he attacks with melee off, so no ATTACKSTART)"),
         E("The arrogance to attack the Broodmother", "chat", anchor=att(ONY_E), after="pw", within=8, mn=1,
           quote="C2: his aggro yell 5014301, from her attack start (one server update sends both: the chat line can be stamped before the wire's)"),
         E("start 33437 by 50143", "wire", anchor=CIN_ON, after="a", plus=14, within=5.5, mn=1,
           quote="C3 (`bo:1016-1033`, D5): the airborne Fireball Volley 33437 14..19.5 s after his target turns to One (15-18 s)")]
    st1 = Step("Wake", "She wakes and Cindarion with her: he is not selectable, yells, and casts Fireball Volley", a, c)
    a = [MELEE_ON] + to_p2_acts() + takeoff_acts() + [stamp("trtG"), MELEE_OFF,
         wait_for("chat", "You cannot contend with my fury", 25, after="p2", mk="g"), lua("trtG = GetTime() return 'stamp trtG'", "the card's clock trtG: his landing yell"),
         CLEAR, lua("TargetByName('Cindarion', true) return 'c5pick'", "C5: One picks the landed Cindarion"), w(1),
         lua(CIND_READ, "whether One has Cindarion selected"), w(1.5), mark("cs"), CLEAR,
         pick(CIN, every=0.5, mx=16), w(0.5), FACE, A({"melee": True}, "the player holds melee on the landed Cindarion"),
         hold_until("trtG", 24), mark("ge")]
    # His descent is one fly move to the landing spot on the floor (`bo:964`, rows 2490114 step 4: -8.86 -212.752 -88.542);
    # his airborne circling flies at z -51.1, so only the descent has this line. It is read from the push's start (p2s): the
    # descent starts on the server's crossing, which the until's mark p2 sees a moment later.
    c = [E("move 50143 fly to -8.9 -212.8 -88.5 ", "wire", after="p2s", before="g", mn=1,
           quote="C4 (`bo:681`, `bo:958-969`, D5): after her phase-2 yell he flies down to his landing spot (-8.9 -212.8 -88.5)"),
         E("You cannot contend with my fury", "chat", after="p2", within=25, mn=1, quote="C5 (`bo:971-991`, D5): landed, he yells 5014303"),
         E("cind=Cindarion", "lua", after="g", before="cs", mn=1, quote="C5: landed he is selectable: the pick finds him"),
         E("start 33438 by 50143", "wire", after="g", before="ge", mn=1, quote="C6 (`bo:1039-1063`, D5): Claw Rend 33438 on the ground (g..g+22)"),
         E("start 33439 by 50143", "wire", after="g", before="ge", mn=1, quote="C6: Flame Breath 33439 on the ground (g..g+22)"),
         E("start 21919 by 50143", "wire", after="g", before="ge", mn=1, quote="C6: Thrash 21919 on the ground (every 12-14 s, in g..g+22)")]
    st2 = Step("Landed", "Phase 2: he comes down, yells, is selectable and fights (Claw Rend, Flame Breath, Thrash)", a, c)
    hit = ".damage 30000 1 585"
    a = [until("return trtpct2('Cindarion') < 50", every=1, mx=40, mk="e1", sayc=hit, face=True, c="FALLBACK: a GM hit a second until his health is below 50 %"), w(4), mark("e1e")]
    c = [E("start 33446 by 50143", "wire", any_=["spell 33446 by 50143"], after="e1", before="e1e", mn=1,
           quote="C7 (`bo:993-1009`, D5): Enrage 33446 at 50 % (cast triggered: its start or its go line)")]
    st3 = Step("Enrage 50", "His health goes below 50 %: Enrage", a, c)
    a = [until("return trtpct2('Cindarion') < 20", every=1, mx=40, mk="e2", sayc=hit, face=True, c="FALLBACK: a GM hit a second until his health is below 20 %"), w(4), mark("e2e")]
    c = [E("start 33446 by 50143", "wire", any_=["spell 33446 by 50143"], after="e2", before="e2e", mn=1,
           quote="C7: Enrage 33446 again at 20 % (cast triggered: its start or its go line)")]
    st4 = Step("Enrage 20", "His health goes below 20 %: Enrage again", a, c)
    # The client drops a selection that dies and then selects the next unit that swings at One (a whelp,
    # w2-20261125-031855): `UnitIsDead('target')` never sees him dead. Off him, the until picks him by name once (his
    # corpse, if it can be picked); still off him on the next look, he is gone and the until ends.
    dead = ("if UnitName('target') == 'Cindarion' then trtCK = nil return UnitIsDead('target') and true or false end "
            "if trtCK then return true end trtCK = true ClearTarget() TargetByName('Cindarion', true) return false")
    a = [until(dead, every=1, mx=40, mk="cd", sayc=".damage 200000 1 585", face=True, c="FALLBACK: a GM hit until he is dead"), w(4), mark("cde")]
    c = [E("She will be the end of you all", "chat", after="s5", before="cde", mn=1, quote="C8 (`bo:1011-1014`, D5): his death yell 5014304 (the step's hits to its end)")]
    st5 = Step("Death", "He dies: his death yell", a, c)
    hd = ["Measures OW4, C1-C8. C9 (he sees players only on the ground) is not read. One is his only target, so a target change during his descent "
          "(the C++ picks none then; the rows pick on until a core soft hold lands) cannot show."]
    add("ol-cindarion", "Onyxia", "Onyxia's Lair: Cindarion -- the unselectable aggro, the descent, his fight, Enrage, his death (OW4, C1-C8)",
        finish(setup, [st1, st2, st3, st4, st5]), 240, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-pullback
def card_pullback():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    far = FLOOR.go(249, FAR_WEST[0], FAR_WEST[1], FAR_WEST[2], "the west tunnel, 140 yd and more from her fight at the anchor")

    def away(tag, why):
        """One, a player all along (no `.gm on`: it would end her fight), is put far west by a teleport; `.gps` on himself a second until
        he is back east of x -20 (her pull-back's spot is -12.87 -216.63)."""
        return [mark(tag), say(far, "FALLBACK: %s" % why), w(1), SELF,
                until("return trtGX ~= nil and trtGX > -20", every=1, mx=16, mk=tag + "b", sayc=".gps",
                      c="FALLBACK, a GM read a second: One's own place, until her pull-back has put him in the room again"),
                w(1), mark(tag + "e"), CLEAR, w(0.5)]

    def home(tag):
        """One's own `.gps` before the teleport: he stands at her home (x > -5), not at her pull-back's spot (x -12.87), so a later
        read of -12.87 can only be her pull-back."""
        return [SELF, lua("trtGX = nil return 'gps cleared'", "the `.gps` parse starts empty"), mark(tag), say(".gps", GPS),
                until("return trtGX ~= nil", every=0.5, mx=10), lua("return 'home=' .. ((trtGX and trtGX > -5) and 'yes' or 'no')", "One's x from the read"),
                w(0.5), mark(tag + "e")]

    def home_check(tag):
        return E("home=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
                 quote="One stands at her home (the `.gps` x east of -5), away from the pull-back's spot -12.87, before the teleport; otherwise cannot judge")

    # The teleport's own read (x -160) is no premise: on C++ her check comes at once and the first `.gps`, a second after the
    # teleport, already shows -12.87 (w2-20261125-084133: the ground read at 08:43:01.4, 1.3 s after the teleport), while on
    # i3-20261125-083440 it showed -159.996689 twice first. One stands at her home before the teleport instead (`home`), so -12.87
    # after it can only be her pull-back; a `.go xyz` that did not move him would leave no -12.87 at all.
    why_g = ("One is put 140 yd from her as a player; a walk cannot get beyond her 90 yd (plus both radii, about 105 yd): she runs 9 yd/s "
             "against his 7 and stays on him")
    # Her throws push One west and she follows, so by this step she can stand far from the anchor: on i3-20261125-080954 she
    # was at x -54.8 at the teleport, about 105 yd from x -160, at the edge of the pull-back's reach (90 yd plus both radii), and she
    # ran after him instead. So One walks back to her home first, and she must be within 30 yd of him (east of x -29, so
    # x -160 is 130 yd and more from her) before he goes.
    near = "(UnitName('target') == 'Onyxia' and CheckInteractDistance('target', 4)) and true or false"
    a = stop_melee(True) + [walk_to(*P3_SPOT), walk_to(*P3_SPOT), pick(ONY),
                            until("return " + near, every=0.5, mx=30, c="she has followed him home: within 30 yd of him"),
                            mark("nr"), lua("return 'near=' .. ((%s) and 'yes' or 'no')" % near, "she is within 30 yd of One at her home"), w(0.5), mark("nre")]
    a += home("hg") + [lua("trtGX = nil return 'gps cleared'", "the `.gps` parse starts empty")] + away("gp", why_g)
    c = [E("near=yes", "lua", after="nr", before="nre", mn=1, premise=True,
           quote="she is within 30 yd of One at her home before the teleport, so x -160 is 130 yd and more from her; otherwise cannot judge"),
         home_check("hg"),
         E("X: -12.8", "chat", after="gp", before="gpe", mn=1,
           quote="B3 (`bo:330-336` / `ro:59`, 1018409; D8): on the ground a victim beyond 90 yd (plus both radii) is put at -12.87 -216.63 at her next check "
                 "(every 3 s; the read polls 16 s)"),
         F("hp+ 10184 ", after="gp", before="gpe", quote="she does not evade or heal while One is away (the teleport keeps her fight)")]
    st1 = Step("Ground pull-back", "On the ground One is suddenly 140 yd from her: she puts him back beside her", a, c)
    a = [pick(ONY, every=0.5, mx=16), w(0.5), FACE, MELEE_ON] + to_p2_acts() + takeoff_acts() + [hold_until("trtT", 6), mark("te")]
    c = p2_premises()
    st2 = Step("To phase 2", "Her health goes below 65 %: she takes off", a + stop_melee(), c)
    why_a = "One is put west of x -105 as a player while she flies (a walk past the west pack would end in its knocks)"
    a = [walk_to(*P3_SPOT), walk_to(*P3_SPOT)] + home("ha") + [lua("trtGX = nil return 'gps cleared'", "the `.gps` parse starts empty")] + away("ap", why_a)
    c = [home_check("ha"),
         E("X: -12.8", "chat", after="ap", before="ape", mn=1,
           quote="B2 (`bo:313-329` / `ro:58`, 1018408): in the air, while she is not moving, a victim at x < -105 is put at -12.87 -216.63 (every 3 s; "
                 "a flight leg can hold it a few seconds; the read polls 16 s)")]
    st3 = Step("Air pull-back", "In the air One is suddenly west of x -105: she puts him back", a, c)
    hd = ["Measures B2, B3. One stays a player through both steps: a `.gm on` would end her fight (SetGameMaster stops combat) and a walk cannot "
          "leave her on the ground. So the move out is a teleport (FALLBACK, `.go xyz` to the west tunnel's floor), the subject is her pull-back, "
          "read by One's own `.gps` until it shows him back at -12.87 -216.63."]
    add("ol-pullback", "Onyxia", "Onyxia's Lair: Onyxia's pull-back -- beyond 90 yd on the ground and west of x -105 in the air (B2, B3)",
        finish(setup, [pull_step(), st1, st2, st3]), 180, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-leash
def card_leash():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    legs = []
    for _ in range(8):
        legs += [walk_to(-125.0, -216.0), w(1)]
    a = stop_melee(True) + [mark("run")] + legs + [until("return false", every=1, mx=25, c="her leash looks every 3.5 s at where she stands"), mark("sz"),
                           say(".debug instancedata 0", "FALLBACK, a GM read: slot 0 after the evade"), w(3), say(".gm on", "FALLBACK: GM for the reads only, after the evade"), w(2),
                           walk_to(-75.0, -215.0), pick(ONY, every=1, mx=15), w(1), mark("sel"), lua("return 'onyxia=' .. tostring(trtonyxia())"), w(1),
                           mark("gps"), say(".gps", GPS), w(2), CLEAR]
    c = [E("target 10184 -> none", "wire", after="run", within=40, mn=1, quote="B1 (`bo:299-311` / `ro:57`, 1018407): with her x < -95 she evades: she lets go of her target"),
         E("Instance data 0 = 0", "chat", after="sz", within=6, mn=1, quote="B5 / B4 (`bo:177-226`): after the evade slot 0 is 0 again"),
         E("onyxia=true", "lua", after="sel", within=3, mn=1, premise=True, quote="One has her selected (otherwise .gps reads his own place); otherwise cannot judge"),
         E("Orientation: 3.0", "chat", any_=["Orientation: 3.1", "Orientation: 3.2", "Orientation: 3.3", "Orientation: 3.4"], after="gps", within=4, mn=1,
           quote="B5 (`b:creature:59` / `ro:56`, 1018406): at home she stands facing the entrance, orientation about 3.2 (a server read, not what the client draws)")]
    st = Step("Leash", "One walks west with her on him: at x -95 she evades and goes home asleep", a, c)
    hd = ["Measures B1, B5. The sheet's \"within 5 s of One's walk past -95\" needs One's position at the moment, which the wire does not carry: the "
          "evade is read within 40 s of the walk's start (a47's clause); the walk is eight legs to one point (a knock ends a walk at once)."]
    add("ol-leash", "Onyxia", "Onyxia's Lair: Onyxia's leash -- evade at x -95, home, slot 0, facing (B1, B5)",
        finish(setup, [pull_step(), st]), 90, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-wipe
def card_wipe():
    acts = start_acts("") + to_outside() + hop_to(473281, "into a fresh lair at Cindarion's spawn") + kill_pick("Cindarion", "kc") + \
        hop_to(47572, "to her spawn", wait=6) + ai_read(ONY) + [walk_to(*ANCHOR), w(1)]
    setup = setup_step("Setup: a new lair, Cindarion killed, the world proof (W2 at Onyxia), One at the anchor", acts,
                       ai_checks(ONY) + kill_checks("kc", 50143, "Cindarion"))
    c = [E("emote 293 by 10184", "wire", after="p3", within=25, mn=1, premise=True, quote="she lands (emote 293); otherwise cannot judge"),
         E("seen 50144", "wire", after="l", before="le", mn=1, premise=True, quote="the Hatchers are up when One leaves; otherwise cannot judge")]
    st1 = p3_step(name="To phase 3", text="She lands with whelps and Hatchers up", checks=c, hold=6)
    a = stop_melee(True) + [say(".gm on", "FALLBACK: One leaves the lair (the wipe)"), w(1), say(OUTSIDE, "FALLBACK: out of the lair, Dustwallow Marsh before the portal"), w(16),
         mark("e")]
    a += hop_to(47572, "back into the same lair at her spawn (no unbind: it is the same instance)", wait=6) + [mark("re"), say(".debug instancedata 0", "FALLBACK, a GM read: slot 0 after the wipe"),
                                                                                                           w(3), mark("ree")]
    c = [F("seen 11262", after="e", before="ree", quote="B4 (`bo:368-378` / `ro:55`, 1018405): her whelps are gone after the evade (no whelp seen back in the lair: the re-entry's first sights fall in e..ree)"),
         F("seen 50144", after="e", before="ree", quote="B4 (`bo:179`, `bo:213`; D4): the Hatchers are gone after the reset (none among the re-entry's first sights)"),
         E("Instance data 0 = 0", "chat", after="re", before="ree", mn=1, quote="B4: the reset writes slot 0 = 0")]
    st2 = Step("Wipe", "The player leaves: she evades, the whelps and Hatchers are gone, slot 0 is 0", a, c)
    a = [mark("cs"), w(1)]
    c = [E("seen 50143", "wire", after="e", before="ree", mn=1,
           quote="C10 (`bo:368-394`, D5): the dead Cindarion respawned: he is among the re-entry's first sights (e..ree, the Wipe step's marks)"),
         F("seen 50143 hp 0/", after="e", before="ree", quote="C10: the sight is not his corpse (health 0)")]
    st3 = Step("Cindarion back", "After the wipe the killed Cindarion is up again", a, c)
    hd = ["Measures B4, C10. Cindarion is killed in the Setup (one at a time, a GM `.die`), the wipe is the player's leaving; the whelps and Hatchers are "
          "up in the landed phase. The re-entry is a hop to her spawn in the same lair (no unbind). C10 has a step of its own and reads the Wipe step's marks."]
    add("ol-wipe", "Onyxia", "Onyxia's Lair: the wipe -- her evade, the whelps and Hatchers gone, slot 0, Cindarion back (B4, C10)",
        finish(setup, [pull_step(), p2_step(holds=[(25, "we")], checks=p2_premises() + [E("seen 11262", "wire", after="t", before="we", mn=1, premise=True, quote="the whelps are up when One leaves; otherwise cannot judge")]), st1, st2, st3]), 180, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-death
def card_death():
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), One at the anchor")
    a = [until("return trtdead()", every=1, mx=20, mk="d", sayc=".damage 2000000 1 585", face=True, c="FALLBACK: one GM hit over her whole health (the raid's damage)"), w(5), mark("de")]
    c = [E("target 50143 -> none", "wire", after="d", within=5, mn=1, quote="C11 (`bo:360-366`, `bo:380-394`; D5, module item 6): her death sends a living Cindarion to his evade: he lets go of his target within 3 s")]
    st1 = Step("Her death", "She dies with Cindarion alive: he evades", a, c)
    a = [mark("sd"), say(".debug instancedata 0", "FALLBACK, a GM read: slot 0 after her death"), w(3), mark("sde")]
    c = [E("Instance data 0 = 3", "chat", after="sd", before="sde", mn=1, quote="B6 (`bo:360-366` / `ro:54`, 1018404): her death writes slot 0 = 3")]
    st2 = Step("Slot", "After her death slot 0 is 3", a, c)
    hd = ["Measures B6, C11. She is pulled at the anchor (her aggro pulls Cindarion), then one GM hit over her whole health kills her. C11 and the slot "
          "read are a step each."]
    add("ol-death", "Onyxia", "Onyxia's Lair: her death -- slot 0 = 3, Cindarion's evade (B6, C11)",
        finish(setup, [pull_step(), st1, st2]), 90, hd, trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-blade
BLADE_UNFIRED, BLADE_HEATED, BLADE_TREATED = 18489, 18488, 18492   # Unfired / Heated / Treated Ancient Blade (quest 7509)
GO_SWORD, GO_CHEST = 179561, 179562   # the spell focus 1223 (radius 10) placed by 22905; the chest 22904 summons at it
LUA_BLADE = (
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return true end "
    "end end return false end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return false end for i = n, 1, -1 do LootSlot(i) end return true end "
    "function trtdrop(id) if trtcount(id) > 0 then SendChatMessage('.additem ' .. id .. ' -1', 'SAY') end return 'drop ' .. id end "
    "return 'blade helpers'")
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"


def bag_read(mk, ids):
    code = "return " + " .. ' ' .. ".join("'blade item%d=' .. trtcount(%d)" % (i, i) for i in ids)
    return [mark(mk), lua(code, "the bags as One sees them"), w(0.5), mark(mk + "e")]


def drop_blades(why):
    return [SELF] + [lua("return trtdrop(%d)" % i, why) for i in (BLADE_TREATED, BLADE_HEATED, BLADE_UNFIRED)] + [w(2)]


def card_blade():
    extra = [lua(LUA_BLADE, "the card's bag Lua"), w(0.5)] + drop_blades("FALLBACK, setup: a blade an earlier run left in the bags goes (each is unique, max 1)") + [
        SELF, say(".additem %d" % BLADE_UNFIRED, "FALLBACK, setup: the Unfired Ancient Blade the quest 7509 hands out (the quest chain is not what the card tests)"), w(2)]
    setup = setup_onyxia("Setup: a new lair at her spawn, the world proof (W2 at Onyxia), the Unfired Ancient Blade in One's bags, One at the anchor", extra=extra)
    setup.actions = setup.actions[:-1] + bag_read("bg", [BLADE_UNFIRED, BLADE_HEATED, BLADE_TREATED]) + setup.actions[-1:]
    setup.checks = [E("blade item%d=1 blade item%d=0 blade item%d=0" % (BLADE_UNFIRED, BLADE_HEATED, BLADE_TREATED), "lua", after="bg", before="bge", mn=1, premise=True,
                      quote="One holds the Unfired Ancient Blade and neither later blade; otherwise cannot judge")] + list(setup.checks)
    # The placing is the player's use of the item; One is still a GM (unseen), so her look does not take him before it lies there.
    a = [mark("pb"), lua("return tostring(trtuse(%d))" % BLADE_UNFIRED, "One uses the Unfired Ancient Blade at the anchor (22905, a 1 s cast)"),
         wait_for("wire", "go+ %d " % GO_SWORD, 8, after="pb", c="the blade lies on the ground"), w(1), mark("pbe")]
    c = [E("spell 22905 by player", after="pb", before="pbe", mn=1, premise=True, quote="One's use of the item casts 22905; otherwise cannot judge"),
         E("go+ %d " % GO_SWORD, after="pb", before="pbe", mn=1, mx=1,
           quote="F7 (`item_template` 18489 spell 22905, effect 76 -> 179561): the Ancient Unfired Sword 179561 lies beside One (3 yd to his front left, target 32)")]
    st1 = Step("Place", "One places the Unfired Ancient Blade at the anchor, her fight's spot", a, c)
    # Her breath's effect 2 is a trigger on herself (`spell 18435 by 10184 hit on 10184`, w2-20261125-061711), and 22904 needs the
    # focus within 10 yd of her; IsWithinDistInMap adds both bounding radii (hers is 15), so the blade counts while she fights
    # One at the anchor. Her breaths come 16-18 s apart (w2-20261125-061711: 06:18:16.0, 06:18:34.7): 70 s holds three and more.
    # Her throws drag the fight west, so every leg ends with One's walk back to the anchor, and she follows.
    # 22904 itself never reaches the wire (a triggered cast at a gameobject's spot sends no spell line): on w2-20261125-091103 and
    # w1-20261125-091103 the chest's `go+ 179562` and the sword's `go- 179561` came in the same packet as the first breath's
    # `spell 18435 by 10184 hit on 10184` and no 22904 line at all, so the chest and the sword's end are the read.
    a = wake_acts() + leg(6) * 8 + [hold_until("trtA", 70), mark("be")]
    c = [E(att(ONY_E), "wire", after="pw", within=30, mn=1, premise=True, quote="she wakes and attacks One (the pull); otherwise cannot judge"),
         E("start 18435 by 10184", after="pw", before="be", mn=1, premise=True, quote="she breathes at least once in the 70 s; otherwise cannot judge"),
         E("go+ %d " % GO_CHEST, after="pw", before="be", mn=1, mx=1,
           quote="F7 (18435 effect 2 -> 22904 on herself, focus 1223 within 10 yd; 22904 effect 1, 76 -> 179562 at the focus): her Flame Breath with "
                 "the blade beside her summons the chest Ancient Heated Blade, once (the focus goes with it)"),
         E("go- %d " % GO_SWORD, after="pw", before="be", mn=1, quote="F7 (22904 effect 2, 130 despawn -> 179561): the unfired sword is gone")]
    c += guard("pw", "be", hover=True, p2yell=True)
    st2 = Step("Breath", "One is a player and holds melee on the blade: her Flame Breath heats it into the chest", a, c)
    a = stop_melee(True) + [mark("kd"), until("return trtdead()", every=1, mx=20, sayc=".damage 2000000 1 585", face=True,
                                              c="FALLBACK: one GM hit over her whole health (the raid's damage; her kill is not what the card tests)"),
                            w(3), mark("kde")]
    c = [E("hp- 10184 0/", after="kd", before="kde", mn=1, premise=True, quote="she is dead (the GM hit landed); otherwise cannot judge")]
    st3 = Step("Her death", "She dies: the blade's last step needs her corpse", a, c, control=True)
    a = [walk_to(*ANCHOR), walk_to(*ANCHOR), lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot (benilla's LootSlot alone takes only a bind-on-pickup row)"), w(0.3),
         mark("ch"), A({"click": {"object_entry": GO_CHEST}}, "One opens the chest at the blade's spot (a click on the object, within reach)"), w(1.5),
         until("trtloot() return trtcount(%d) > 0" % BLADE_HEATED, every=1, mx=14, c="One takes the Heated Ancient Blade (loot 16592, 100 %)"),
         lua(AUTO_LOOT % ("0", "off"), "the window closed and the switch off again"), w(1)] + bag_read("hb", [BLADE_HEATED])
    c = [E("blade item%d=1" % BLADE_HEATED, "lua", after="hb", before="hbe", mn=1,
           quote="F7 (`gameobject_template` 179562 loot 16592 -> 18488): the chest holds the Heated Ancient Blade, now in One's bags")]
    st4 = Step("Chest", "One loots the chest: the Heated Ancient Blade", a, c)
    # benilla's FollowUnit refuses a creature (the start gate's player check, `ERR_INVALID_FOLLOW_TARGET`), so One walks to her
    # corpse as a player does: he turns to it and walks, each leg half the last (24, 12, 6, 3 yd). From up to 48 yd that ends
    # within 3 yd of its centre; her corpse lies where she fought, about 15 yd from One (her reach), and One stands at the anchor.
    a = [lua("ClearTarget() TargetByName('Onyxia', true) return 'pick ' .. tostring(UnitName('target'))", "her corpse is One's target, by name"), w(0.5)]
    for yd in (24, 12, 6, 3):
        a += [FACE, A({"walk": yd}, "One walks %g yd toward her corpse" % yd)]
    a += [w(0.5),
          lua("TargetByName('Onyxia', true) return 'corpse=' .. ((UnitName('target') == 'Onyxia' and UnitIsDead('target') and CheckInteractDistance('target', 2)) and 'yes' or 'no')",
              "her corpse is One's target, within 11 yd"), w(0.5),
          mark("pl"), lua("return tostring(trtuse(%d))" % BLADE_HEATED, "One plunges the Heated Ancient Blade into her corpse (22906, a 3 s cast)"),
          until("return trtcount(%d) > 0" % BLADE_TREATED, every=1, mx=12, c="the cast ends: the Treated Ancient Blade is in the bags"), w(1)] + bag_read("tb", [BLADE_HEATED, BLADE_TREATED])
    c = [E("corpse=yes", "lua", after="s5", before="pl", mn=1, premise=True, quote="One stands within 11 yd of her corpse with it selected; otherwise cannot judge"),
         E("spell 22906 by player", after="pl", before="tb", mn=1, quote="F7 (18488 spell 22906, `spell_script_target` 22906 type 2 -> 10184): the plunge into her corpse is cast"),
         E("blade item%d=0 blade item%d=1" % (BLADE_HEATED, BLADE_TREATED), "lua", after="tb", before="tbe", mn=1,
           quote="F7 (22906 effect 24 -> 18492): the Heated Ancient Blade is spent and the Treated Ancient Blade is in One's bags (quest 7509's item)")]
    st5 = Step("Plunge", "One plunges the blade into her corpse: the Treated Ancient Blade", a, c)
    a = [lua("ClearTarget() return 'clear'", "her corpse is no longer One's target"), walk_to(*ANCHOR)] + drop_blades("FALLBACK, after the card: the blades go, so the next run starts clean") + [
        mark("rv"), lua("return 'alive=' .. (UnitIsDead('player') and 'no' or 'yes')", "One is alive"), w(1.5), mark("rve")]
    c = [E("alive=yes", "lua", after="rv", before="rve", mn=1, premise=True, quote="One is up after the card (the Restore); otherwise the next run starts dead")]
    st6 = Step("Restore", "Restore: the blades out of the bags", a, c, control=True)
    hd = ["Measures F7: the Quel'Serrar blade (quest 7509) in the lair. No script of either mode does it, the spell data does (18489 -> 22905 places the focus "
          "179561; her Flame Breath 18435 triggers 22904 on herself, which needs the focus within 10 yd and summons the chest 179562; 18488 -> 22906 "
          "on her corpse makes 18492), so both modes must show the same lines. Her breath comes from the C++ timer or the rows event 1018410."]
    add("ol-blade", "Onyxia", "Onyxia's Lair: the Quel'Serrar blade -- placed, heated by her Flame Breath, looted, plunged into her corpse (F7)",
        finish(setup, [st1, st2, st3, st4, st5, st6]), 170, hd, trash_why=TRASH_WHY)


BUILDERS = [card_wake, card_warders, card_p1, card_takeoff, card_flight, card_whelps, card_landing, card_p3, card_hatchers, card_cindarion,
            card_pullback, card_leash, card_wipe, card_death, card_blade]

AX = "Broodcommander Axelus"
AX_E = 49018
AX_GUID = 2593506
AX_SPOT = (-181.6, -94.3)  # 8 yd east of his spawn (-189.647, -94.281)
AX_REASON = "his spawn is a side room of the raid: the hop lands there, the pull is the player's"


REGROUP = ".groupgo Two"
NEAR_LUA = ("local n = 0 for i = 1, GetNumRaidMembers() do local u = 'raid' .. i "
            "if not UnitIsUnit(u, 'player') and CheckInteractDistance(u, 2) then n = n + 1 end end return 'party near ' .. n")


def ax_setup(text, group=0, still=()):
    """`group`: the companions the card brings. A raid map takes a non-GM only in a raid group (MapManager::CanPlayerEnter), so the party
    becomes a raid before `.groupgo` puts the companions at One's spot; a Lua count of the raid members within 11 yd is the premise.
    One's spot is 8 yd from him: the companions are players, so his sight takes the first of them to land there while One is still GM;
    the fight starts in the Setup, and the mark gr (before the raid) is where the card reads his attack start from.
    `still`: the companions made passive and staying before the hop, so they neither fight nor walk off the spot `.groupgo` puts them on."""
    acts = start_acts("")
    for n in still:
        acts += [say(".bot strategy +passive %s" % n, "FALLBACK, setup: %s takes no action in the fight (no swing, no cast, no walk in)" % n),
                 say(".bot strategy +stay %s" % n, "FALLBACK, setup: %s stays on the spot `.groupgo` puts it on" % n), w(1)]
    acts += to_outside() + hop_to(AX_GUID, "into a fresh lair at Axelus's spawn", wait=8) + ai_read(AX) + [
        walk_to(*AX_SPOT, c="8 yd from his spawn, unseen (GM)"), w(1)]
    chk = ai_checks(AX)
    if group:
        acts += [mark("gr"), lua("ConvertToRaid() return 'raid asked'", "the party becomes a raid: a raid map takes a non-GM only in a raid group"), w(2),
                 say(REGROUP, "FALLBACK, setup: the group stands where One stands (a party's walk through the raid is not what the card tests)"), w(5),
                 mark("gg"), lua(NEAR_LUA, "how many companions stand within 11 yd of One"), w(1), mark("gge")]
        chk = chk + [E("party near %d" % group, "lua", after="gg", before="gge", mn=1, premise=True,
                       quote="the %d companions stand beside One in the lair (the raid, `.groupgo`); otherwise cannot judge" % group)]
    return setup_step(text, acts, chk)


def ax_pull_acts(after="pw", melee=True):
    """GM off: his sight takes One (or, with companions, already took one of them from the mark gr); his attack start is the mark x;
    One picks him and holds melee (`melee`)."""
    a = [mark("pw"), say(".gm off", "One is a player"), w(1), say(".gm visible on"), w(0.5),
         wait_for("wire", "attack start by 49018 on ", 30, after=after, mk="x", c="his sight takes a player; the mark is his attack start"),
         lua("trtX = GetTime() return 'stamp trtX'", "the card's clock trtX: his attack start")]
    return a + ([pick(AX, every=0.5, mx=16), w(0.5), FACE, MELEE_ON] if melee else [])


def ax_party_pull():
    """The pull may come in the Setup (a window cannot leave the step of its `after` mark): the Fight's wait reads from gr and stamps x at
    the line; the premise reads that line at x."""
    return E(att(AX_E), "wire", after="x", within=1, mn=1, premise=True,
             quote="he wakes and attacks a player of the party (the first companion to land beside One, from the raid on); otherwise cannot judge")


def ax_leg(n=10):
    return [until("return false", every=1, mx=n, c="the hold: %d s of melee" % n), SWING_SETTLE, MELEE_OFF, walk_to(*AX_SPOT), walk_to(*AX_SPOT), MELEE_ON]


def ax_timed(text, p0, span, quote, mn=1, **kw):
    return E(text, anchor=att(AX_E), after="x", plus=p0, within=span, mn=mn, quote=quote, **kw)


def card_axelus():
    setup = ax_setup("Setup: a new lair at Axelus's spawn, the world proof (W2 at Axelus), One 8 yd from him")
    a = ax_pull_acts() + ax_leg(10) + ax_leg(10) + ax_leg(10) + ax_leg(10) + ax_leg(10) + [hold_until("trtX", 64), mark("xe")]
    c = [E(att(AX_E), "wire", after="pw", within=30, mn=1, premise=True, quote="he wakes and attacks One; otherwise cannot judge"),
         E("She must not be disturbed", "chat", anchor=att(AX_E), after="pw", within=5, mn=1,
           quote="X1 (`ba:326-329`, D17): his aggro yell 4901801 (x..x+3), from his attack start (one server update sends both: the chat line can be stamped before the wire's)"),
         ax_timed("start 47404 by 49018", 11, 4.5, "X2 (`ba:321`, `ba:478-487`, D17): Commanding Shout 47404 at 12-14 s (x+11..x+15.5)"),
         ax_timed("start 47403 by 49018", 20, 4.5, "X3 (`ba:320`, `ba:489-499`, D17): Throw Glaive 47403 at 21-23 s (x+20..x+24.5)"),
         E("Yours will be a slow death", "chat", anchor=att(AX_E), after="x", plus=20, within=4.5, mn=1, quote="X3: the glaive's yell 4901804 (x+20..x+24.5)"),
         ax_timed("seen 40068", 14, 3, "X4 (`ba:63-141`, `ba:322` / D17): the first Warder 40068 at 15 s (x+14..x+17)"),
         ax_timed("seen 40068", 59, 3, "X4: the second Warder after 45 s more (x+59..x+62)"),
         E("start 19983 by 40068", "wire", anchor="seen 40068", after="x", within=13, mn=1, quote="X5 (`u11:172`): the Warder's Cleave 19983 within 13 s of its first sight")]
    st = Step("Fight", "Axelus's fight: yell, Commanding Shout, Throw Glaive, the Warders", a, c)
    hd = ["Measures X1-X5. The Setup's W2 read says which mode ran. The Warder's spot is not read (only its sight and its Cleave): the rows put it "
          "on a disc about the camp until a core polygon spawn lands, the C++ anywhere in the camp's polygon."]
    add("ol-axelus", "Axelus", "Onyxia's Lair: Broodcommander Axelus -- the yell, Commanding Shout, Throw Glaive, the Warders (X1-X5)",
        finish(setup, [st]), 120, hd, trash_why=TRASH_WHY)


def card_axelus_banner():
    setup = ax_setup("Setup: a new lair at Axelus's spawn, the world proof (W2 at Axelus), One 8 yd from him")
    hit = ".damage 789000 1 585"
    a = ax_pull_acts() + [w(3), mark("p4"), say(hit, "FALLBACK: one GM hit of 789000 (his health 822001) would leave him at 4 %: under his 5 %, "
                                                         "so the Banner takes it (`ba:377-396`: the hit becomes 0, his health full)"),
                          w(8), mark("be")]
    c = [E(att(AX_E), "wire", after="pw", within=30, mn=1, premise=True, quote="he wakes and attacks One; otherwise cannot judge"),
         E("start 47408 by 49018", "wire", any_=["spell 47408 by 49018"], after="p4", before="be", mn=1,
           quote="X7 (`ba:342-352`, `ba:377-396`, D17, D18): the hit that would leave 4 % brings the Banner of Command 47408 (cast triggered: its start or its go line)"),
         E("hp+ 49018 986401/986401", "wire", after="p4", before="be", mn=1,
           quote="X7: the Banner heals him to his full health: the aura 47408 is cast first (`ba:391`) and raises his maximum 822001 to 986401, "
                 "then SetHealth(GetMaxHealth()) (`ba:393`)"),
         E("I will not fall, warders to me", "chat", after="p4", before="be", mn=1, quote="X7: his yell 4901805"),
         E("seen 40068", "wire", after="p4", before="be", mn=1, quote="X7: the Banner brings a Warder 40068")]
    st1 = Step("Banner", "His health goes to 4 %: the Banner of Command", a, c)
    a = [until("return trtpct2('Broodcommander Axelus') < 1", every=2, mx=8, mk="d", sayc=".damage 900000 1 585", face=True, c="FALLBACK: a GM hit over his whole health"),
         until("return false", every=1, mx=3, c="3 s after his death"), mark("d3"), until("return false", every=1, mx=5, c="5 s more"), mark("d8")]
    c = [E("Broodmother, they", "chat", after="d", within=6, mn=1, quote="X6 (`ba:331-340`, `ba:366-375`, D17): his death yell 4901806"),
         F("seen 40068", after="d3", before="d8", quote="X6: after his death no Warder of his is seen (d+3..d+8)")]
    st2 = Step("Kill", "He dies: the death yell, no more Warders", a, c)
    hd = ["Measures X6, X7. The Banner's hit is one plain GM hit after the mark p4: the Banner answers that very hit and heals him to full, so a "
          "read of his health after it would never see 4 %. The Banner is read by its cast, the heal and the yell."]
    add("ol-axelus-banner", "Axelus", "Onyxia's Lair: Axelus's Banner of Command at 4 % and his death (X6, X7)",
        finish(setup, [st1, st2]), 120, hd, trash_why=TRASH_WHY)


def card_axelus_chains():
    setup = ax_setup("Setup: a new lair at Axelus's spawn, the party beside One, the world proof (W2 at Axelus)", group=2)
    a = ax_pull_acts(after="gr") + ax_leg(10) + ax_leg(10) + ax_leg(10) + [hold_until("trtX", 40), mark("xe")]
    c = [ax_party_pull(),
         E("start 41537 by 49018", "wire", after="x", before="xe", mn=1, quote="X8 (`ba:174-221`, `ba:466-476`, D17): Searing Chains 41537 every 15 s (x..x+40)"),
         E("47406 x", "wire", after="x", before="xe", mn=2, per_unit=True, quote="X8: the chain aura 47406 on two players besides the victim (the companions Two and Three)"),
         E("There will be nothing but ash", "chat", after="x", before="xe", mn=1, quote="X8: the chains' yell 4901803")]
    st = Step("Fight", "Axelus's fight with a party: Searing Chains on two of them", a, c)
    hd = ["Measures X8. X9 (the chain's end with him between the pair: Seared Scales 47407) is not read: `.groupgo` puts the party on one spot and a "
          "per-character GM teleport places one bot, but the bots' own fight moves them at once, and the pair is his random pick: no card holds two "
          "chosen players on his two sides through a chain's ticks."]
    add("ol-axelus-chains", "Axelus", "Onyxia's Lair: Axelus's Searing Chains on the party (X8)", finish(setup, [st]), 150, hd,
        companion=["Two", "Three"], trash_why=TRASH_WHY)


def card_axelus_stomp():
    setup = ax_setup("Setup: a new lair at Axelus's spawn, four characters stacked beside One, the world proof (W2 at Axelus)", group=3,
                     still=("Two", "Three", "Mago"))
    a = ax_pull_acts(after="gr", melee=False)
    for secs in (5.2, 11.2, 17.2, 23.2):
        a += [hold_until("trtX", secs), say(REGROUP, "FALLBACK: the party stacks at One's spot again (a hit or a push can move a bot; One "
                                                     "stands still, he comes to his victim beside One)")]
    a += [hold_until("trtX", 30), mark("xe")]
    c = [ax_party_pull(),
         E("start 36883 by 49018", "wire", after="x", before="xe", mn=1, quote="X10 (`ba:398-439`, `ba:454-464`, D17, D18): four characters within 1 yd in his reach: Quaking Stomp 36883 within the check's 6 s (x..x+30)"),
         E("Break under my heel", "chat", after="x", before="xe", mn=1, quote="X10: the stomp's yell 4901802")]
    st = Step("Fight", "Axelus's fight with four characters stacked: Quaking Stomp", a, c)
    hd = ["Measures X10. The stack is `.groupgo` (each companion on One's close point, within 1 yd of One and of each other); the companions are "
          "passive and staying, so their own fight does not spread them, and One holds no melee (he comes to his victim on the stack). His sight "
          "takes the first companion to land while One is still GM, so the fight is read from the raid's mark gr; One is a player for every cluster "
          "check after the Setup. \"none while spread\" is not read (no card holds the bots apart either)."]
    add("ol-axelus-stomp", "Axelus", "Onyxia's Lair: Axelus's Quaking Stomp on four stacked characters (X10)", finish(setup, [st]), 120, hd,
        companion=["Two", "Three", "Mago"], trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-eggs
def card_eggs():
    acts = start_acts("") + to_outside() + [say(".go object 317900", "FALLBACK, setup: into a fresh lair beside an egg in a side cave (the walk through the raid is not what the card tests)"), w(8)]
    setup = setup_step("Setup: a new lair, One beside an egg of the side cave", acts, [])
    a = [mark("pw"), say(".gm off", "One is a player beside the egg"), w(1), say(".gm visible on"), mark("eg"), w(14), mark("ge")]
    c = [E("seen 11262", "wire", after="eg", before="ge", mn=1, quote="G1 (`b:gameobject_template:72-73`, `in:55-63` / 2490229, D16): a player near an egg: a whelp 11262 is seen within 13 s"),
         E("melee by 11262 on player", "wire", any_=[att(11262)], after="eg", before="ge", mn=1,
           quote="G2 (`wh:24-27` / `ra:14-24`): the egg's whelp pulls the zone and attacks One: its swing at One (a whelp hatched in sight is "
                 "already in combat when the client first sees it: no attack start line, only its target and its swings)")]
    st1 = Step("Hatch", "One stands beside an egg: a whelp hatches and attacks", a, c)
    a = [say(".gm on", "FALLBACK, a GM read"), w(1)] + ai_read("Onyxian Whelp")
    st2 = Step("World proof", "W2 at the egg's whelp", a, ai_checks("the egg's whelp"))
    hd = ["Measures G1, G2, and W2 at the whelp (the mode is read at the whelp, after the hatch). The rows summon the whelp at the egg where the C++ "
          "casts 17646 there, until a core cast from a gameobject lands; the card reads the whelp, not the spell. The egg is the "
          "guid 317900 (112 yd from her; the egg 317774 is 59 yd from her and her look would take One)."]
    add("ol-eggs", "_dungeon", "Onyxia's Lair: an egg of the side cave hatches a whelp (G1, G2)", finish(setup, [st1, st2]), 60, hd,
        trash_why=TRASH_WHY)


# ------------------------------------------------------------------------------------------------------------ ol-trash
def card_trash():
    acts = start_acts("") + to_outside() + hop_to(52050, "into a fresh lair at the Warder 52050") + ai_read("Onyxian Warder") + [w(1)]
    setup = setup_step("Setup: a new lair at the Warder 52050, the world proof (W2 at the Warder)", acts, ai_checks("the Warder"))
    a = [mark("pw"), say(".gm off", "One is a player beside the Warder"), w(1), say(".gm visible on"), w(0.5),
         wait_for("wire", "attack start by 12129 on ", 30, after="pw", mk="a", c="his sight takes the player; the mark is the Warder's attack start"),
         lua("trtA = GetTime() return 'stamp trtA'", "the card's clock trtA"), hold_until("trtA", 30), mark("ce")]
    c = [E(att(12129), "wire", after="pw", within=30, mn=1, premise=True, quote="the Warder attacks One; otherwise cannot judge"),
         E("start 20203 by 12129", "wire", after="a", before="ce", mn=2, quote="Y1 (`b:creature_spells:127`): Fire Nova 20203 every 12 s: at least twice in 30 s")]
    st = Step("Pull", "The Warder 52050 is pulled: Fire Nova twice in 30 s", a, c)
    hd = ["Measures Y1 (the Onyxian Warder's spells are the same data in both modes)."]
    add("ol-trash", "_dungeon", "Onyxia's Lair: the Onyxian Warder's Fire Nova (Y1)", finish(setup, [st]), 60, hd, trash_why=TRASH_WHY)


BUILDERS += [card_axelus, card_axelus_banner, card_axelus_chains, card_axelus_stomp, card_eggs, card_trash]

# @@CARDS@@

# ==== writing
WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-onyxias-lair loaded: boss_onyxia, broodcommander_axelus, boss_cindarion) and "
             "on a rows world (rows run: i3 / w1, the module not loaded: the rows package of SHEET 8.2, update 20261124230000, beside the core pieces it "
             "names: the gameobject-created instance hook, levitate, the between and cluster conditions). The world picks the mode; the card neither "
             "cleans nor switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's unit says the module's class where the module runs and "
             "CreatureEventAI where the rows do). No KNOWN FAILS: the package builds every rows item, so every step is judged on both modes and no step "
             "carries an `expect_fail`. Six core gaps stay open until a second core round: the Warder's polygon spawn, the egg whelp's cast from a "
             "gameobject, the soft hold (melee and target kept to the lift-off, Cindarion's descent), the breath hop's speed packets, one Axelus action per "
             "update, the P1 cast spacing; no clause of these cards tells either side of them apart, so none is expected red. Quote keys: W / OW / F / T / V / "
             "H / L / P / C / B / G / X / Y = the row ids of SHEET section 1, D = the parity differences (1.18). Marks: w = the start of One's walk into her look, "
             "a = her attack start, p2 / t = the push under 65 % and her emote 254, p3 / l = the push under 40 % and her emote 293, e = her evade, d = her "
             "death, x = Axelus's attack start, g = Cindarion's landing yell. Windows are the C++ timer plus 1.5 s on the upper edge and minus 1 s on the "
             "lower; a spell read is `start <id> by <entry>`. No eyes clauses: the flight is read by the wire (move lines, aura 17131), the landing by "
             "emote 293 and ATTACKSTART. Plays like a player: the walk-in, the melee hold, the clicks; GM only for the setup (the unbind, the hops, `.god`), the "
             "reads (`.npc aiinfo`, `.gps`, `.debug instancedata 0`) and the damage that stands in for the raid (`.damage` in the spell form, one hit a second, never "
             "an area one). Every fight is held at the anchor (-20, -213), the room's middle: a knock or a fear carries One about 20 yd and the walk back brings her "
             "with him, so no run of knocks pins him at a wall (her unreachable-target regeneration would read as a heal). The portal and the walk through the "
             "raid are FALLBACKS (`.go` into a fresh lair), said in each Setup. Side by side: every card enters a lair of its own (the unbind, then a "
             "hop), so the cards run in parallel on one world and none needs it alone. Do not run between 02:00 and 03:00 (event 152 makes map-0 console "
             "errors).")


NEEDS_KNOBS = (
    ("clock", r"\.(?:lab|debug) clock\b"),
    ("trace_toggle", r"\.trace (?:on|off|dir)\b"),
    ("timescale", r"\.debug timescale\b"),
    ("roll", r"\.lab roll\b"),
    ("pick", r"\.lab pick\b"),
    ("castfail", r"\.lab castfail\b"),
)


def needs_lines(c, map_id, instanced, module, exclusive=False):
    """The card's `[needs]` table: what the parallel runner reads to schedule it beside other cards."""
    says = []
    for st in c.steps:
        for d, _ in st.actions:
            if isinstance(d, dict):
                for k in ("say", "lua"):
                    v = d.get(k)
                    if isinstance(v, str):
                        says.append(v)
    text = "\n".join(says)
    knobs = [word for word, pat in NEEDS_KNOBS if re.search(pat, text)]
    if re.search(r"(?i)(?:\bUPDATE\s+\S+\s+SET\b|\bINSERT\s+INTO\b|\bDELETE\s+FROM\b)", text):
        knobs.append("rows_edit")
    reload = bool(re.search(r"\.reload\b", text))
    if knobs or reload or re.search(r"\.event (?:start|stop|enable|disable)\b", text):
        exclusive = True
    companion = list(getattr(c, "companion", []) or [])
    two = "Two" in companion or bool(re.search(r"\bTwo\b", text))
    out = ["[needs]"]
    if map_id is not None:
        out.append("map = %d" % map_id)
    out.append("instanced = %s" % ("true" if instanced else "false"))
    out.append("module = %s" % jstr(module))
    out.append("exclusive_world = %s" % ("true" if exclusive else "false"))
    out.append("knobs = [%s]" % ", ".join(jstr(k) for k in knobs))
    out.append("needs_two_bot = %s" % ("true" if two else "false"))
    out.append("reload = %s" % ("true" if reload else "false"))
    out.append("")
    return out


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Onyxias-Lair/ol_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Onyxias-Lair/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i2 (or i1 / w2). Rows run: i3 (or w1).")
    for h in [lead_note(), WORLD_TXT] + list(c.header):
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    if c.companion:
        L.append("companion = [%s]   # the bots of the party; trt's \"Parta\" step brings them in and groups them"
                 % ", ".join("{ name = %s, role = \"dps\" }" % jstr(n) for n in c.companion))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "keep"')
    L.append("trash_why = %s" % jstr(c.trash_why))
    if c.setup_reason:
        L.append("setup_reason = %s" % jstr(c.setup_reason))
    if c.god_off:
        L.append("god_off_reason = %s" % jstr(c.god_off))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "ol"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Onyxias-Lair"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-onyxias-lair/",')
    L.append("]")
    L.append("dungeon = %s" % jstr(DISPLAY))
    L.append("depends = [")
    for d in ["core:modules/mod-onyxias-lair/", "rows:20261124230000", "trt:crates/trt/"]:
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
    L += needs_lines(c, 249, True, "mod-onyxias-lair")
    for st in c.steps:
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in st.actions:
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


def put(path, text):
    """LF, written as bytes; a file already equal is left alone."""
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


def update_map(cards):
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = [x for x in raw.split(nl) if x != ""]
    head, rows = lines[0], [x.split("\t") for x in lines[1:]]
    mine = {c.cid for c in cards}
    kept = [r for r in rows if r[0] not in mine]
    for c in sorted(cards, key=lambda c: (DUNGEON, c.group, c.cid)):
        key = (DUNGEON, c.group, c.cid)
        at_ = 0
        for i, r in enumerate(kept):
            if (r[1], r[2], r[0]) <= key:
                at_ = i + 1
        kept.insert(at_, [c.cid, DUNGEON, c.group])
    text = nl.join([head] + ["\t".join(r) for r in kept]) + nl
    if text != raw:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)


def main():
    for b in BUILDERS:
        b()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
    if "--map" in sys.argv:
        update_map(CARDS)
    DIRTY.extend(FLOOR.finish())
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
