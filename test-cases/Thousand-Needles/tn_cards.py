import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Thousand-Needles/tn_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []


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
    """A unit name inside a Lua '...' literal. The runner's slot renamer turns every whole-word One / Two / Three of a card string
    into the slot's name, so "Elder 'One Eye'" would become "Elder 'Onem Eye'" and no pick would match. A base
    name inside a unit name is split into two literals ('...On' .. 'e...'), which the renamer passes and Lua joins."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=1, mx=8):
    """Select a unit as a player: re-pick by name until it is the target (a corpse of that name is picked too)."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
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

def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    return out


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


class Step:
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control
        self.timeout = timeout


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


FACE = A({"face": "target"}, "a player who watches an event turns to the unit he has selected")


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]




GM_OFF = [say(".gm off", "One is a player again: the accept, the walks, the fights and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
# the first swing waits a second after the hold's turn: a swing in the turn's own frame is refused for the facing (w1-20261115-051813, 05:24:37.578 and 05:26:40.163)
SWING_WAIT = lua("trtSwT = GetTime() - 1.5 return 'tn swing wait'", "the first swing comes 1 s after the hold has turned the lead to the foe")
# The client's follow on the escort outlives the fight tick (it refuses FollowUnit on a hostile and leaves a running follow alone), and the hold's turn does
# not end it: the follow turned the lead back to her under the hold, so the same turn came again a second later and the first swing went out facing her
# (i1-20261115-095609 Wyverns: the hold turned 122 deg at 10:03:37.446 and again at 38.481, the wyvern standing still, the swing refused at 10:03:38.506;
# w1-20261115-095814 Ambush 3: 169 deg at 10:05:50.366 and 51.417, refused at 50.884). A walk of the host's ends it, as in Burning Steppes' Grark card
FOLLOW_END = A({"walk": 1}, "a host walk ends the client's follow on the escort before the hold (the hold's turn does not, and the follow turns the lead back to her)")
# The defence under the hold turns to the foe on each tick (face): the hold turns once a second, and a bandit that walks round the lead at 2-4 yd
# leaves its arc in that second (i1-20261115-094128 Ambush 1: the bandit walked 4.9 yd from 09:47:28.470, the hold's turns 39 deg at 29.681 and 68 deg
# at 30.745, the swing refused at 30.722; Ambush 2: a 3.7 yd walk from 09:49:06.729 at 1.6-1.9 yd, turns -51 and -88 deg, refused at 08.100). The
# tick's swing then comes at most 0.25 s after the last turn
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def step_marks(names):
    """The mark `finish` puts at the start of each step (the Setup is s0 and not in `names`)."""
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    One selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2)]


def here(tag, x, y, z, near, why):
    """One's own place after a hop or a walk: the `.gps` reads the selection, so One selects himself first. 'sg <tag> ok' when within `near` yd (2D)
    and |dz| < 3 of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'tn %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'tn %s ok ' .. t end return 'tn %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("tn %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def npc_info(tag, what, wait_text="npcFlags: "):
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), wait_for("chat", wait_text, 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_read(tag, what):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI, `CreatureAISelector.cpp:44-46`) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def unit_premise(tag, name, why, near=False):
    return E("tn unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive%s and out of combat (%s); otherwise a pull, an earlier run's escort or a corpse is there and the card cannot be judged"
                   % (name, ", within 11 yd of One" if near else "", why))


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring One there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'tn %s=fallback' end return 'tn %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def from_point(tag, x, y, why):
    """One's distance to a point (2D) as trtD, read by `.gps` (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'tn %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'tn %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)




# ==== Thousand Needles pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "tn_floor.tsv"), "test-cases/Thousand-Needles/tn_cards.py", check=CHECK_ONLY)

LEAD = "Orko"  # set per card before it is rendered
LAK, LAK_E, LAK_G = "Lakota Windsong", 10646, 21594
PAO, PAO_E, PAO_G = "Pao'ka Swiftmountain", 10427, 21692
THALIA, THALIA_G = "Thalia Amberhide", 21593
MOTEGA, MOTEGA_G = "Motega Firemane", 21693
PLUCKY, PLUCKY_G = "\"Plucky\" Johnson", 21701
WIZLO, WIZLO_G = "Wizlo Bearingshiner", 21694
DORN, DORN_G = "Dorn Plainstalker", 21690
TIRTH, TIRTH_G = "Magus Tirth", 2555470
PANTHER, PANTHER_E = "Enraged Panther", 10992
CAGE_G = 16775
FOOD_G1, FOOD_G2 = 17208, 17207
GRENKA, GRENKA_E = "Grenka Bloodscreech", 4490
HARPY, HARPY_E = "Screeching Harpy", 4100
BANDIT, BANDIT_E = "Grimtotem Bandit", 10758
ARNAK, REAVER = "Arnak Grimtotem", "Grimtotem Reaver"
SERPENT = "Venomous Cloud Serpent"
Q_FREE, QT_FREE = 4904, "Free at Last"
Q_HOME, QT_HOME = 4770, "Homeward Bound"
Q_GIZMO, QT_GIZMO = 5151, "Hypercapacitor Gizmo"
Q_TEST, QT_TEST = 1150, "Test of Endurance"
Q_SCOOP, QT_SCOOP = 1950, "Get the Scoop"
LAK_AT = (-4742.5, -2103.0, 83.7)  # Lakota's spawn 21594 (`cre`)
PAO_AT = (-5156.7, -1220.5, 48.8)  # Pao'ka's spawn 21692
PLUCKY_AT = (-6185.2, -3936.3, -58.6)  # Plucky's spawn 21701
LAK_STAND = (-4744.2, -2102.0)  # 1.95 yd west of Lakota's spawn: in reach of a click on her (5.5 yd) after the camp's clear
HOP_STAND = FLOOR.go(1, LAK_STAND[0], LAK_STAND[1], LAK_AT[2], "the spot 1.95 yd west of Lakota's spawn")
P8 = (-4907.26, -2074.93)  # Lakota's points 8, 14, 21, 45 (`swp`)
P14 = (-4879.57, -1976.99)
P21 = (-4779.45, -1882.76)
P44 = (-5062.09, -1794.4)
P45 = (-5052.66, -1797.04)
Q15 = (-4992.46, -920.98)  # Pao'ka's points 15 and 26 (the end is point 27, a little further)
Q26 = (-4920.68, -1100.03)
CAGE_AT = (-4689.4, -1434.1, -50.5)
CAGE_HOP = FLOOR.go(1, -4697.0, -1434.0, -50.5, "the spot 8 yd west of the cage, open ground on the floor of the cage's hollow")
CAGE_STAND = (-4692.4, -1434.1)  # 3.0 yd west of the cage 16775: in reach of a click
_d = math.sqrt((CAGE_STAND[0] - CAGE_AT[0]) ** 2 + (CAGE_STAND[1] - CAGE_AT[1]) ** 2)
assert 2.9 <= _d <= 3.1, _d

_ANY_AI = ["AggressorAI", "ReactorAI", "CreatureEventAI", "PassiveAI", "NullCreatureAI"]
CLS_LAK = ("npc_lakota_windsongAI", _ANY_AI)
CLS_PAO = ("npc_paoka_swiftmountainAI", _ANY_AI)
CLS_PLU = ("npc_plucky_johnsonAI", _ANY_AI)
CLS_GRE = ("npc_grenka_bloodscreechAI", _ANY_AI)
CLS_PAN = ("CreatureEventAI", ["CreatureEventAI"])  # EventAI on both modes (PC1)

TXT = {  # the monster-say record: a fragment (plain find) per script text, -1000362 .. -1000369 (`stx`)
    "362": "ready to reach",
    "363": "Wyvern on the attack",
    "364": "find my way back to Whitereach",
    "365": "strange power over the Grimtotem",
    "366": "the Grimtotem are upon us",
    "367": "Here they come",
    "368": "More Grimtotems",
    "369": "Finally, free at last",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_TN = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtDie = {} trtQT = nil trtEN = '' trtNF = nil trtFA = nil "
    # the record: the monster says (the time of the first hearing), the `.gps` parse, `.npc info`'s npcFlags and faction, the deaths per name ("X dies."
    # only: a kill of the player's prints a second line, "You have slain X!"), and the blows of the player's (a hit or a miss in the combat log
    # names the target: trtHL is the last one that named trtHN)
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES', 'CHAT_MSG_SPELL_SELF_DAMAGE' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() local s = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(s, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, nf = string.find(s, 'npcFlags: (%d+)') if nf then trtNF = tonumber(nf) end "
    "local _, _, fa = string.find(s, 'Faction: (%d+)') if fa then trtFA = tonumber(fa) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then "
    "local _, _, nm = string.find(s, '^(.-) dies%.') if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' or event == 'CHAT_MSG_SPELL_SELF_DAMAGE' then "
    "if trtHN and string.find(s, trtHN, 1, true) then trtHL = GetTime() end "
    "else for k, p in pairs(trtPat) do if string.find(s, p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtDie = {} trtDmgN = 0 trtAoeN = 0 return 'watch' end "
    # a text's first hearing against a clock b: 'tn say<k>=ok dt=' when it lies in b+lo .. b+hi
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'tn say' .. k .. '=none' end if not b then return 'tn say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'tn say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'tn say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtdie(nm) return 'tn die ' .. nm .. '=' .. tostring(trtDie[nm] or 0) end "
    # a quest by its title: isComplete (nil open, 1 complete, -1 failed)
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'tn q=complete' elseif d == -1 then return 'tn q=failed' end return 'tn q=open' end end return 'tn q=absent' end "
    # a unit as the lead sees it: the selected unit is the name, alive (read by the health: UnitIsDead reads stand state 7 as dead), (near: within 11 yd), in or out of combat
    "function trtunit(n, near) if UnitName('target') ~= n then return 'tn unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'tn unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'tn unit=far' end "
    "return 'tn unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'tn dlg=' .. tostring(t) end "
    # the gossip window as a record: the option count, the first option's text, the quest lists (the gossip lists give 2 values per quest, benilla)
    "function trtgos() if not (GossipFrame and GossipFrame:IsVisible()) then return 'tn gossip=none' end local o = { GetGossipOptions() } "
    "local a = { GetGossipAvailableQuests() } local b = { GetGossipActiveQuests() } "
    "return 'tn gossip=open opts=' .. tostring(table.getn(o) / 2) .. ' first=[' .. tostring(o[1]) .. '] avail=' .. tostring(table.getn(a) / 2) .. ' active=' .. tostring(table.getn(b) / 2) .. ' text=[' .. tostring(GetGossipText()) .. ']' end "
    "function trtgopts() if not (GossipFrame and GossipFrame:IsVisible()) then return 'tn gopts=nowindow' end local o = { GetGossipOptions() } return 'tn gopts=' .. tostring(table.getn(o) / 2) end "
    "function trtaccept(t) if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumAvailableQuests() do "
    "if string.find(tostring(GetAvailableTitle(i)), t, 1, true) then SelectAvailableQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipAvailableQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    "function trtturnin(t) if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumActiveQuests() do "
    "if string.find(tostring(GetActiveTitle(i)), t, 1, true) then SelectActiveQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipActiveQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipActiveQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'tn abandon=yes' end end return 'tn abandon=none' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtitem(id) return 'tn item' .. id .. '=' .. trtcount(id) end "
    "function trtbuffs() local o = '' for i = 1, 16 do local b = UnitBuff('target', i) if not b then break end o = o .. '[' .. tostring(b) .. ']' end return 'tn buffs=' .. o end "
    # the escort's player: the escort (trtEN) selected, alive, followed (a tick; false = go on). With df the tick also defends it: when the escort is in combat,
    # the lead takes its target, else the nearest enemy, follows it (the client refuses FollowUnit on a hostile, so the lead stays where he stood) and swings
    # only within 9.9 yd (a swing from beyond reach is refused) and again while no blow of his (a combat-log hit or miss) has named the foe for 4 s, at most
    # once in 2.5 s, until it is dead, then follows the escort again. With aoe a foe fought for 20 s (aoe s when it is a number) gets the named FALLBACK blow (`.aoedamage 20000 30`, the
    # player's valid targets only: the friendly escort is untouched), at most once in 5 s, counted in trtAoeN. With ns the tick never swings: a foe still
    # running in is out of melee reach and a swing from 9.9 yd is refused. The first swing at a new foe waits 1.5 s (trtSwT set 1 s back): the turn to it
    # comes from the until's face on a later tick, and a swing with no turn after the pick was refused for the facing (w1-20261115-051813, 05:20:12.157).
    # With nf the tick never calls FollowUnit: under a melee hold a follow on the escort turns the lead back to her between the hold's turns, so the
    # hold's turn does not stick and the swing goes out facing her (w1-20261115-095814 Ambush 3: a tick followed her between two foes at 10:06:01.5,
    # the hold turned 105 deg four times in a row from 10:06:02.2, the swing refused at 10:06:05.199)
    "function trtkm(df, aoe, ns, nf) if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then "
    "if not nf then FollowUnit('target') end if not ns and CheckInteractDistance('target', 3) then trtHN = UnitName('target') "
    "if GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then trtSwT = GetTime() AttackTarget() end end "
    "if aoe and GetTime() - (trtDf0 or GetTime()) >= (aoe == true and 20 or aoe) and GetTime() - (trtAoe or 0) >= 5 then "
    "trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 SendChatMessage('.aoedamage 20000 30', 'SAY') end return false end trtDf = nil end "
    "if UnitName('target') ~= trtEN then TargetByName(trtEN, true) return false end "
    "if UnitHealth('target') <= 0 then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0) then TargetNearestEnemy() end "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and UnitAffectingCombat('target') then "
    "trtDf = true trtDf0 = GetTime() trtSwT = GetTime() - 1 trtDN = (trtDN or 0) + 1 if not nf then FollowUnit('target') end return false end TargetByName(trtEN, true) end "
    "if not nf then FollowUnit('target') end return false end "
    # a point by `.gps` on the escort: one read per tick (sent only while the escort is the client's target, so the server's selection is her).
    # The reply of the last tick is read first, before the defence: the point's own summons engage her a second or two after her arrival, and a
    # reply left unread while a fight is on would mark the point only after the fight. The first reply within r yd: true, with the clock trtPT
    # (she walks 2.5 yd/s, so the reply was sent at most 1.2 s before her arrival and is read a tick later: trtPT lies in her arrival - 0.2 .. + 1 s).
    # The lead runs 7 yd/s after her 2.5: five ticks in a row out of a fight with her beyond 30 yd (CheckInteractDistance 4) mean the follow is blocked
    # (i1-20261115-074715: the lead stood at X -4883.7 Y -1841 z 55.5 from 07:59:31 while she walked down the slope, the follow 4.5 to 70 yd, and the lost
    # check took her at 08:01:04.9): the named FALLBACK hop trtHop (`.go creature` on her, GM on for the hop only), counted in trtHopN
    "function trtesc(x, y, r, aoe, ns) if trtGX then local d = math.sqrt((trtGX - x) ^ 2 + (trtGY - y) ^ 2) trtDl = d trtGX = nil trtGY = nil trtGZ = nil "
    "if d <= r then trtNr = (trtNr or 0) + 1 trtPT = GetTime() return true end trtNr = 0 end "
    "trtkm(true, aoe, ns) if trtDf then trtFar = 0 return false end if UnitName('target') ~= trtEN then return false end "
    "if CheckInteractDistance('target', 4) then trtFar = 0 else trtFar = (trtFar or 0) + 1 if trtFar >= 5 and trtHop then trtFar = 0 trtHopN = (trtHopN or 0) + 1 "
    "SendChatMessage('.gm on', 'SAY') SendChatMessage(trtHop, 'SAY') SendChatMessage('.gm off', 'SAY') SendChatMessage('.gm visible on', 'SAY') return false end end "
    "SendChatMessage('.gps', 'SAY') return false end "
    # a point on the escort's walk, one tick (true: reached, the clock in trtArr, how in trtArrBy). The walk never swings (ns): the follow on the escort
    # outlives a fight tick (the client refuses FollowUnit on a hostile), so a swing on the walk goes out turned to her or out of reach (i1-20261115-074715:
    # facing in Ambush 1, range in Ambush 2 and 3); the FALLBACK blow comes after 10 s of a fight. A read within 3 yd is her arrival when her text k is
    # heard with it or no fight comes on in the 2.5 s after it; a fight in those 2.5 s with no text means she was short of the point and the read is dropped
    # (counted in trtRe; i1-20261115-080405: the read 2.46 yd short of point 15 at 08:12:42.369, a wyvern on her at 08:12:42.504, the text 17 s later).
    # No `.gps` goes out while a foe is the target, so an arrival inside a fight has no read: there her text k, heard while the lead defends her, is the
    # arrival (w1-20261115-074427: a read dropped for a fight 2.97 yd short of point 8, her arrival and the summons inside that fight at 07:49:26.9, no read
    # until the cap); the summons' own wire window is the independent check of that path
    "function trtpt(x, y, k) if trtPC then if k and trtSay[k] then trtArr = trtPC trtArrBy = 'read' trtPC = nil return true end "
    "trtkm(true, 10, true) if trtDf then trtPF = true end if GetTime() - trtPC >= 2.5 then if trtPF then trtPC = nil trtPF = nil trtRe = (trtRe or 0) + 1 return false end "
    "trtArr = trtPC trtArrBy = 'read' trtPC = nil return true end return false end "
    "if trtesc(x, y, 3, 10, true) then trtPC = trtPT trtPF = nil if k and trtSay[k] then trtArr = trtPC trtArrBy = 'read' trtPC = nil return true end return false end "
    "if k and trtDf and trtSay[k] then trtArr = trtSay[k] trtArrBy = 'text' return true end return false end "
    # one tick of a fight with the unit n: picked by its full name (re-picked after its death too: the client clears the target on death, and a name pick
    # takes the corpse), the swing started within 9.9 yd and again while no blow has named it for 4 s; the FALLBACK `.damage <dmg>` after `secs` s of the
    # fight (counted in trtDmgN), at most once in 5 s; true when the unit is dead
    "function trtfxd(n, secs, dmg) if not trtF0 or trtFn ~= n then trtF0 = GetTime() trtFn = n end "
    "if UnitName('target') ~= n or not UnitExists('target') then TargetByName(n, true) return false end "
    "if UnitHealth('target') <= 0 then return true end if not UnitCanAttack('player', 'target') then return false end trtHN = n "
    "if CheckInteractDistance('target', 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then trtSwT = GetTime() AttackTarget() end "
    "if secs and GetTime() - trtF0 >= secs and GetTime() - (trtDmT or 0) >= 5 then trtDmT = GetTime() trtDmgN = (trtDmgN or 0) + 1 "
    "SendChatMessage('.damage ' .. dmg, 'SAY') end return false end "
    # one tick of a defence against whatever attacks the lead: the nearest enemy, the swing as above (never when ns); true while there is a foe
    "function trtdf(ns) if not (UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target')) then TargetNearestEnemy() return false end "
    "trtHN = UnitName('target') if not ns and CheckInteractDistance('target', 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() AttackTarget() end return true end "
    "trtF0 = nil trtDf = nil trtSwT = nil trtHL = nil return 'tn helpers'")


def corpse_reach(tag, name, why):
    """A click on a corpse needs the lead within reach of it (the runner stops on an out-of-range click). Two `.gps` reads, the lead's place and then the
    corpse's (`.gps` reads the selection); when the corpse lies more than 3.5 yd off, a FALLBACK `.go xyz` onto it (built in Lua from the read), then
    the player again. Benilla's Lua cannot walk the lead to a place it only learns at run time."""
    n = esc(name)
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the lead's own place: the `.gps` reads the selection, the lead"), w(0.5),
            mark(tag), say(".gps", "FALLBACK, a GM read: the lead's place"), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("trtPX = trtGX trtPY = trtGY trtGX = nil trtGY = nil trtGZ = nil ClearTarget() TargetByName('%s', true) return 'tn pre'" % n,
                "the corpse by its full name (a name pick takes a corpse too; a frame late)"), w(0.5),
            say(".gps", "FALLBACK, a GM read: the corpse's place"), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtPX and trtGX) or UnitName('target') ~= '%s' then return 'tn %s reach=noread' end "
                "local d = math.sqrt((trtGX - trtPX) ^ 2 + (trtGY - trtPY) ^ 2) if d > 3.5 then SendChatMessage('.gm on', 'SAY') "
                "SendChatMessage('.go xyz ' .. string.format('%%.2f %%.2f %%.2f', trtGX, trtGY, trtGZ + 0.5), 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'tn %s reach=fallback d=' .. string.format('%%.1f', d) end "
                "return 'tn %s reach=ok d=' .. string.format('%%.1f', d)" % (n, tag, tag, tag),
                "FALLBACK: %s more than 3.5 yd off, the lead is put on it by `.go xyz`, then the player again (recorded)" % why), w(4), mark(tag + "e")]


AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"


def setup_acts(first_hop, what):
    return [mark("s0"), say(".gm on"), w(1),
            lua(LUA_TN, "the card's Lua helpers: the monster-say and death record, the quest log, the dialogs, the follow, the defence and the fight ticks"),
            lua("trtQT = nil return trtwatch()", "the monster-say record, the deaths, the blows and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(first_hop, "FALLBACK, setup: the one hop to %s (no game_tele names the place)" % what), w(8)]


def sayread(tag, k, clock, lo, hi, what):
    return lread(tag, "return trtsayat('%s', %s, %g, %g)" % (k, clock, lo, hi), what)


def say_ok(tag, k, quote):
    return E("tn say%s=ok" % k, "lua", after=tag, before=tag + "e", mn=1, quote=quote)


def go_premise(tag):
    return lread(tag, "return 'tn go=' .. tostring(trtGo)", "the premise: she walks (the Accept step read npc flags 0)")


def go_check(tag, why):
    return E("tn go=true", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the escort walks (the Accept step read \"npcFlags: 0.\": %s); otherwise she stands (as on a rows world before R1) and the step cannot be judged" % why)


def reached_check(tag, what):
    return E("tn reached=true", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s; otherwise no point was reached and the step cannot be judged" % what)


def travel(cmd, why, wait=8):
    return [say(".gm on", "FALLBACK, travel: a GM's hop (the legs between the posts are not walked)"), w(1), say(cmd, "FALLBACK, travel: %s" % why), w(wait)] + list(GM_OFF)


def turnin_acts(giver, giver_g, qid, qt, pre_tag):
    acts = [pick(giver, every=0.5, mx=16), w(0.5)]
    acts += lread(pre_tag, "return trtunit('%s', true)" % esc(giver), "%s: alive, within 11 yd of the lead, out of combat" % giver)
    acts += [click(giver_g, "the player's click on %s opens the dialog (the ender of %d)" % (giver, qid)), w(1)]
    acts += lread("dt", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("return trtturnin('%s') == 'reward'" % qt, every=2, mx=12, mk="t", c="the player works the dialog of %d to the reward and takes it" % qid), w(2)]
    acts += status_read("rs", qid, "the quest as the server holds it after the turn-in (rewarded)")
    return acts


def turnin_checks(giver, qid, row, pre_tag, extra_why=""):
    return [unit_premise(pre_tag, giver, "a friendly Thunder Bluff NPC on faction 104", near=True),
            E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % qid, "chat", after="rs", before="rse", mn=1,
              quote="%s: %s ends %d once it is complete (`rel`): `.quest status %d` says \"Rewarded: Yes\" after the reward%s" % (row, giver, qid, qid, extra_why))]


def quest_complete_check(tag, qt, qid, why):
    return E("tn q=complete", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%d \"%s\" is complete in the quest log (%s); otherwise there is nothing to turn in and the step cannot be judged" % (qid, qt, why))


def accept_escort(qid, qt, giver_g, escort, say_row, say_k, say_shown, faction, fac_row, flags_row, why_fac):
    """The accept by the escort's own dialog (a player's click), then her flags and faction at acc+1, her first words, the follow at acc+2."""
    acts = [lua("trtAcc = nil trtGo = nil trtEN = '%s' trtQT = '%s' trtHop = '.go creature %d' return trtwatch()" % (esc(escort), qt, giver_g),
                "the record is armed afresh at the accept; the escort's name is the follow tick's, her guid the FALLBACK hop's"),
            pick(escort, every=0.5, mx=16), w(0.5),
            click(giver_g, "the player's click on %s opens her quest dialog (a quest giver with one quest, npc flags 2)" % escort), w(1)]
    acts += lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % qt, every=2, mx=10, mk="acc",
                   c="the player presses Accept on %d \"%s\" (the clock trtAcc is the accept: the module's hook runs at it)" % (qid, qt)), w(0.5),
             hold_until("trtAcc", 1)]
    acts += npc_info("f1", "at the accept + 1 s: her npc flags, faction and unit flags (GM mode stays off: the command asks the account's level)")
    acts += [lua("trtGo = (trtNF == 0) return 'tn go=' .. tostring(trtGo)", "the premise of every later step: she walks (npc flags 0 after the accept; a rows world before R1 left 2)"), w(1.0),
             lua("FollowUnit('target') return 'follow'", "at acc + 2 the player follows her (FollowUnit; she is friendly), within the lost check's 100 yd"), w(1)]
    acts += aiinfo_read("ak", "the escort after the accept: the EscortAI state")
    acts += lread("ap", "return trtAcc and 'tn accept=pressed' or 'tn accept=none'", "the accept was pressed on her dialog (the flow, not the dialog's text)")
    acts += lread("qa", "return trtq('%s')" % qt, "the quest log's %d after the accept" % qid)
    acts += status_read("qs", qid, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += [lua("TargetByName('%s', true) return 'tn pre'" % esc(escort), "the escort again (the status read cleared the client target), a frame late"), w(0.5),
             lua("FollowUnit('target') return 'follow'", "the follow goes on"), w(0.5), hold_until("trtAcc", 4)]
    acts += sayread("sa", say_k, "trtAcc", -1, 3, "%s as the monster-say record has it, against the accept" % say_shown) + [mark("ae")]
    chk = [E("tn accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="her dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the accept was not played and the step cannot be judged"),
           E("tn q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="%d is in the quest log and neither complete nor failed after the accept (`w0507`, Horde); otherwise the accept did not happen" % qid),
           E("Quest ID: %d - [INCOMPLETE]" % qid, "chat", after="qs", before="qse", mn=1,
             quote="the server holds %d as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`; an event quest, `Player.cpp:14712-`)" % qid),
           say_ok("sa", say_k, "%s: at the accept she says -1000%s %s (benilla, unverified) to the player, in the accept - 1 .. + 3 s of the monster-say record; rows have no start hook and say nothing (R1)"
                  % (say_row, say_k, say_shown)),
           E("Faction: %d." % faction, "chat", after="f1", before="f1e", mn=1, quote=why_fac),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="%s: and her npc flags go to 0, so there is no second accept while she walks (`sea:513`, `Start`): \"npcFlags: 0.\"; rows leave \"npcFlags: 2.\" (R1); the premise of every later step" % flags_row),
           E("Unit Flags:", "chat", after="f1", before="f1e", mn=1, premise=True,
             quote="her unit flags are in the `.npc info` reply, recorded in the chat log"),
           E("AIName: ", "chat", after="ak", before="ake", mn=1, premise=True,
             quote="the `.npc aiinfo` reply came (the EscortAI state is recorded in the chat log)")]
    return acts, chk


# The end of a defence hold: no foe of the lead's (trtDf) and the escort herself selected and out of combat. The lead's own fight ending is not her
# fight ending: a summon on her that she does not target is not the lead's pick (AssistUnit takes her target), so with only "not trtDf" the hold ended
# on the tick his foe died while a second foe still beat her (i2-20261115-111659 Ambush 1: Harb Foulmountain died at 11:23:32.889 with Lakota at
# 146 hp under the ambush bandit 0xf130002a067a166c, the hold ended, the walk on to point 14 never swings, and she died at 11:23:44.989). The tick that
# clears trtDf picks her again, so her combat state is read on a later tick
CALM = "not trtDf and UnitName('target') == trtEN and UnitHealth('target') > 0 and not UnitAffectingCombat('target')"


def hold_clock(var, secs, every=0.5, mx_extra=60):
    """Hold the step until `secs` seconds after the clock `var`; at once when the clock was never set (a rows world where nothing ran)."""
    return until("return not %s or GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every))


def refollow(escort):
    return [lua("TargetByName('%s', true) return 'tn pre'" % esc(escort), "the escort again (the probe selected the lead), a frame late"), w(0.5),
            lua("FollowUnit('target') return 'follow'", "the follow goes on"), w(0.5)]


HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-thousand-needles loaded: the escort AIs of Lakota Windsong and Pao'ka Swiftmountain, Plucky Johnson's "
    "emote AI, Grenka's event AI, the panther cage's hook and the foodstuffs' event) and on a rows world (rows run: i3 / w1, the module not loaded: the rows update "
    "20261115010000, SHEET 8.2 R1, and 20261116010000 (the escorts on the core's new script options), in `depends` and applied on every lab world, give the five quests their start scripts, EventAI, gossip, summons, the cage's use "
    "script and the foodstuffs' event script, so no step carries `expect_fail` and every judged step is expected green on both modes; the \"rows: ... (R1)\" notes in "
    "the quotes describe a rows world before that update). The world picks the "
    "mode; the card neither cleans nor switches it, and the AI class read is the world proof (W2). Quote keys: ts = modules/mod-zone-thousand-needles/src/thousand_needles.cpp, "
    "sea = src/game/AI/ScriptedEscortAI.cpp, ldr = its loader, w0510 = sql/database_updates/world/20260510092659_world.sql, w0507 = "
    "sql/database_updates/world/20260507165648_world.sql, rel = sql/database_updates/world/20260507184157_world.sql, cre = sql/base/tw_world_creature.sql, "
    "swp = sql/base/tw_world_script_waypoint.sql, stx = the script texts -1000362 .. -1000369, cae = the base EventAI rows, fac = the faction templates; the rows of SHEET 1 "
    "(LK, PK, ES, PJ, PC, GR, Q) are cited in the quotes. Setup is the shortest legal way to the subject: one hop, god mode, the premises and the AI read; the accepts, the "
    "follows, the fights, the emotes, the gossip, the clicks, the loot and the turn-ins are a player's, GM off. A quest's server state is read by `.quest status` (never "
    "`.quest complete` as a premise), the client's `isComplete` beside it; the dialog frames, the texts, the speakers, the buffs and the gossip windows as benilla shows "
    "them are unverified until a first run. A read of a spawn, a despawn or an object comes after `.gm off` and at least 2 s (a GM is sent what a player is not, and the "
    "client drops it at the next visibility pass). Every window hangs on a mark set inside its own step or on an earlier one; a chat forbid has a `.gps` reply inside its "
    "window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"
KNOWN_FAILS = (
    "KNOWN FAILS: none. The rows update 20261115010000 (SHEET 8.2 R1) is in `depends`, so on a rows world %s, red there before it, is expected green as on C++, and the steps "
    "after it read their own premise (the escort walks, the quest is complete, the hostile was freed) as on C++. The rows' open items (tn-rows README: the player not marked as "
    "escorting, the assist, the forced pull) are named, never accepted, and not expect-failed: a first rows run shows whether one of them moves a window; the update 20261116010000 "
    "(in `depends`) closes the escorts' waits, the lost check and the way back after a fight on the road. Module defects (SHEET 8.2) are recorded, not expect-failed. FALLBACKs named where they stand: "
    "the hops and god mode, the reads (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`), and the lab character's damage: `.aoedamage 20000 30` for a foe of the escort "
    "fought for 20 s (the SHEET's `.aoedamage 60 10` is not a radius and damage a lab character can use; the player's valid targets only, a friendly escort is untouched) "
    "and `.damage <n>` on a subject that does not die in time; each use is counted in the run's Lua record. C++ worlds: every judged step is expected green.")


# ---------------------------------------------------------------------------------------------------------------------------------------- tn-free-at-last
def card_free():
    S = step_marks(["Accept", "Ambush 1", "Ambush 2", "Ambush 3", "Free", "Turn-in"])
    acts = setup_acts(".go creature %d" % LAK_G, "Lakota Windsong at Arnak's camp")
    acts += here("sp", LAK_AT[0], LAK_AT[1], LAK_AT[2], 15, "the place read after the hop: the lead on Lakota's level, within reach")
    acts += [pick(LAK, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % esc(LAK), "Lakota: alive, within 11 yd of the lead, out of combat")
    acts += npc_info("ni", "her flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected Lakota")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su"), w(2)]
    acts += [lua("trtF0 = nil trtDmgN = 0 return 'tn clear armed'", "the clear's clock and FALLBACK count start clean"),
             A({"melee": True}, "the lead fights Arnak and the Reaver as a player does: turned to the foe and within reach"),
             until("return trtfxd('%s', 30, 5000)" % ARNAK, every=0.5, mx=160, mk="ca",
                   c="the lead attacks Arnak Grimtotem (picked by his full name; the swing only within 9.9 yd, again until a blow names him); FALLBACK `.damage 5000` after 30 s of the fight, named and counted"),
             until("trtF0 = trtF0 return trtfxd('%s', 30, 5000)" % REAVER, every=0.5, mx=160, mk="cr",
                   c="then the Grimtotem Reaver the same way"),
             lua("TargetByName('%s', true) return 'tn pre'" % BANDIT, "the camp's Grimtotem Bandit by its full name (a frame late), if one stands near"), w(0.5),
             lua("if UnitName('target') == '%s' and UnitHealth('target') > 0 and CheckInteractDistance('target', 4) then trtBn = true return 'tn bandit=near' end trtBn = nil return 'tn bandit=none'" % BANDIT,
                 "the camp's patrolling Grimtotem Bandit 21109 (faction 16, 11 yd from her spawn, `cre`) within 30 yd: the lead kills it too, else it attacks her at her first step (recorded)"), w(1),
             until("if not trtBn then return true end return trtfxd('%s', 30, 5000)" % BANDIT, every=0.5, mx=160, mk="cb",
                   c="then the bandit the same way, if it came"),
             A({"melee": False}, "the lead lets the melee go")]
    acts += lread("k1", "return trtdie('%s')" % ARNAK, "the combat log's \"Arnak Grimtotem dies.\" count")
    acts += lread("k2", "return trtdie('%s')" % REAVER, "the combat log's \"Grimtotem Reaver dies.\" count")
    acts += lread("k3", "return 'tn clear dmg=' .. tostring(trtDmgN or 0) .. ' bandit=' .. tostring(trtDie['%s'] or 0)" % BANDIT,
                  "a record, not judged: how many FALLBACK `.damage` blows the clear needed, and the camp bandit's deaths")
    acts += [walk(LAK_STAND[0], LAK_STAND[1], "the lead walks back to Lakota's side (the fights left him up to 14 yd off; the accept's click needs 5.5 yd)"), w(1)]
    acts += from_point("wb", LAK_STAND[0], LAK_STAND[1], "the lead's distance from the spot by Lakota after the walk back")
    acts += fallback_go(HOP_STAND, "not trtD or trtD > 2.5", "wb",
                        "the walk back was blocked in the camp (i1-20261115-053210: blocked at X -4741.5 Y -2097.0 after 2.3 of 7.8 yd; w1-20261115-005812 at X -4741.9 Y -2099.0): "
                        "the spot by `.go xyz`, then the player again")
    acts += here("sb", LAK_STAND[0], LAK_STAND[1], LAK_AT[2], 3, "the place read after the walk back: the lead within reach of a click on Lakota")
    chk = [here_check("sp", "same-level: the hop put the lead on Lakota's level (|dz| < 3 yd) within 15 yd (2D) of her spawn (`.go creature`, `cre`); otherwise cannot judge"),
           unit_premise("v0", LAK, "faction 104 is Thunder Bluff's, friendly to the Horde, `w0510`", near=True),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="LK1: at rest Lakota is a quest giver (npc flags 2, `w0510`); otherwise an earlier run's escort is not over (she is back 300 s after its end) and the card cannot be judged"),
           E("Faction: 104.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="LK1: at rest Lakota has faction 104 (`w0510`); otherwise cannot judge"),
           E("tn die %s=1" % ARNAK, "lua", after="k1", before="k1e", mn=1, premise=True,
             quote="the camp's Arnak Grimtotem 21587 (faction 16, 14 yd from her spawn) is dead before the accept: one \"Arnak Grimtotem dies.\" line; otherwise he would attack her at her first step (`sea:351-359`) and the card cannot be judged"),
           E("tn die %s=1" % REAVER, "lua", after="k2", before="k2e", mn=1, premise=True,
             quote="the camp's Grimtotem Reaver 21122 (faction 16, 11 yd from her spawn) is dead before the accept: one \"Grimtotem Reaver dies.\" line; otherwise cannot judge"),
           here_check("sb", "the lead stands within 3 yd (2D) of the spot 1.95 yd west of Lakota after the walk back, in reach of the accept's click (the click stops the run out of reach); otherwise cannot judge")]
    chk += aiinfo_checks("ai", CLS_LAK, "Lakota", "CreatureEventAI from the rows update 20261115010000 (before it a default AI from her template, ai_name '')")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to Lakota, the camp cleared (Arnak Grimtotem, the Grimtotem Reaver and a near bandit) and a walk back to her side, her flags and faction before the accept and her AI class read (W2, LK1)",
                 acts, chk, control=True)

    acc_acts, acc_chk = accept_escort(Q_FREE, QT_FREE, LAK_G, LAK, "LK2", "365", "\"Be on guard... Arnak has some strange power over the Grimtotem...\"", 33, "LK3", "LK4",
                                      "LK3: at the accept she takes faction 33 until her respawn, IMMUNE_TO_NPC off (`ts:125-127`): `.npc info` at the accept + 1 s says \"Faction: 33.\"; rows keep 104 (R1)")
    accept = Step("Accept", "Orko accepts 4904 through Lakota's dialog: she speaks, faction 33, npc flags 0, and walks (LK2, LK3, LK4)", acc_acts, acc_chk, timeout=120)

    def ambush(k, name, pt, prev, say_k, shown, lastrow, reach_mx):
        v = "trtA%d" % k
        acts = [lakota_arm(), *go_premise("g%d" % k)]
        guard = "not trtGo" + (" or not trtA%d" % (k - 1) if k > 1 else "")
        # The arrival by trtpt: a read within 3 yd with her text or no fight in the 2.5 s after it (w1-20261115-051813: a bandit took her 1.3 yd short of
        # point 8, 0.3 s before the read), or her text heard while the lead defends her. A missing text cannot pass: with no fight the read stands and the
        # text's check judges it
        acts += [until("if %s then %s = nil trtPC = nil return true end if trtpt(%.2f, %.2f, '%s') then %s = trtArr return true end return false" % (guard, v, pt[0], pt[1], say_k, v),
                       every=1, mx=reach_mx, mk="a%d" % k, face=True,
                       c="the lead follows Lakota and reads her place by `.gps` every second (the escort is the client's target, so the server's selection is hers): the first read within 3 yd of point %d marks it "
                         "unless a foe takes her in the 2.5 s after it with no text heard (then she was short of the point: the reads go on after the fight); her text heard while he defends her marks it too "
                         "(no read goes out while a foe is his target; the summons' wire window below checks that path). On the walk he never swings (the follow on her outlives the fight tick and turns him to her), "
                         "the FALLBACK blow after 10 s of a fight; five ticks with her beyond 30 yd out of a fight are a blocked follow and get the FALLBACK hop to her; "
                         "the lead turned to his target on each tick" % {1: 8, 2: 14, 3: 21}[k])]
        acts += lread("r%d" % k, "return 'tn reached=' .. tostring(%s ~= nil) .. ' by=' .. tostring(trtArrBy)" % v,
                      "the premise: point %d was reached (by the read, or by her text in a fight)" % {1: 8, 2: 14, 3: 21}[k])
        acts += [until("if not %s then return true end trtkm(true, false, true) return GetTime() - %s >= 4" % (v, v), every=0.5, mx=20, mk="a%d4" % k,
                       c="the lead holds, with no swing, for 4 s after the arrival: the bandits run in (a swing from 9.9 yd is out of melee reach)"),
                FOLLOW_END, A({"melee": True}, "the lead defends her as a player does: turned to the foe and within reach"), SWING_WAIT,
                until("if not %s then return true end trtkm(true, true, false, true) return GetTime() - %s >= 25 and %s" % (v, v, CALM), every=0.5, mx=120, mk="a%dd" % k, face=True,
                      c="the lead takes what attacks her (the swing only within 9.9 yd, again until a blow names the foe; the named FALLBACK `.aoedamage 20000 30` after 20 s of one fight), to 25 s after the arrival, "
                        "with no foe of his and she herself out of combat (a foe on her that she does not target outlives the lead's own fight); "
                        "no follow on her under the hold, and the lead turned to his target on each tick"),
                A({"melee": False}, "the lead lets the melee go and follows her again")]
        acts += sayread("y%d" % k, say_k, v, -4, 3, "%s as the monster-say record has it, against the arrival read" % shown)
        acts += lread("b%d" % k, "return 'tn bandits dies=' .. tostring(trtDie['%s'] or 0) .. ' fights=' .. tostring(trtDN or 0) .. ' aoe=' .. tostring(trtAoeN or 0) .. ' redo=' .. tostring(trtRe or 0) .. ' hop=' .. tostring(trtHopN or 0)" % BANDIT,
                      "a record, not judged (LK9): the \"Grimtotem Bandit dies.\" count, the fights taken, the FALLBACK blows so far, the reads dropped for a fight short of the point and the FALLBACK hops")
        acts += gps_probe("gp%d" % k) + refollow(LAK)
        chk = [go_check("g%d" % k, "she walks"), reached_check("r%d" % k, "the first `.gps` read on her within 3 yd of point %d, %s" % ({1: 8, 2: 14, 3: 21}[k], "by the follow, or her text heard while the lead defends her (no read goes out in a fight; the summons' wire window below is the independent check of that path)"))]
        chk += [say_ok("y%d" % k, say_k, "%s: at the point she says -1000%s %s (benilla, unverified), in the arrival read - 4 .. + 3 s (the read comes up to a second after her arrival); rows: she never walks (R1)" % (lastrow, say_k, shown)),
                E("seen %d " % BANDIT_E, "wire", after="a%d" % k, before="a%d4" % k, mn=2, per_unit=True,
                  quote="%s: two Grimtotem Bandits are summoned at the point's two spots at her arrival (`ts:81-92`, `ts:106-112`): two wire `seen %d ` from the arrival read (an until's mark: the window "
                        "opens 2 s before it, and the read lies in her arrival - 0.2 .. + 1 s) to 4 s after it. The path's own bandits (`cre`: 16 within 25 yd of the path, three of them 9-15 yd from point 8, "
                        "two 6-10 yd from point 14) come into view long before her arrival, so they are not counted; rows summon none (R1)" % (lastrow, BANDIT_E)),
                F("%s dies." % LAK, "combat", after=S[name], before="gp%d" % k,
                  quote="ES4: Lakota does not die (a death fails the quest for the group and ends the walk, `sea:168-178`): no combat-log line \"Lakota Windsong dies.\" from the step's start to the probe; a death is a run fault, not a mechanic read")]
        return acts, chk

    def lakota_arm():
        return lua("trtDf = nil trtDs = nil trtDN = 0 trtAoe = nil trtAoeN = 0 trtNr = 0 trtPT = nil trtPC = nil trtPF = nil trtRe = 0 trtDl = nil trtGX = nil trtGY = nil trtGZ = nil trtArr = nil trtArrBy = nil trtFar = 0 trtHopN = 0 trtP44 = nil return 'tn defence armed'",
                   "the follow tick's defence starts clean: no earlier target, no count, no `.gps` reply of the probe (the lead's own place), no point 44 read")

    steps = []
    # the caps: point 8 took 159 of 170 ticks with swings on the walk (i1-20261115-074715, 07:51:08 .. 07:53:47); with no swing a fight on the walk lasts to the
    # FALLBACK blow, so each leg gets 70 ticks more
    a1, c1 = ambush(1, "Ambush 1", P8, None, "366", "\"Look out, the Grimtotem are upon us!\"", "LK6", 240)
    steps.append(Step("Ambush 1", "Orko follows Lakota to point 8: she warns, two bandits come, he defends her (LK5, LK6)", a1, c1, timeout=410))
    a2, c2 = ambush(2, "Ambush 2", P14, 1, "367", "\"Here they come.\"", "LK7", 240)
    steps.append(Step("Ambush 2", "Orko follows Lakota to point 14: she says it, two more bandits, he defends her (LK5, LK7)", a2, c2, timeout=410))
    a3, c3 = ambush(3, "Ambush 3", P21, 2, "368", "\"More Grimtotems are coming this way!\"", "LK8", 270)
    steps.append(Step("Ambush 3", "Orko follows Lakota to point 21: the third pair of bandits, he defends her (LK5, LK8)", a3, c3, timeout=440))

    # Free: point 45, 4904 complete, her despawn.
    # Point 45 lies 0.8 yd off her leg from point 42 to 43 (`swp`: 42 -5048.73 -1809.8, 43 -5053.19 -1791.68), so a read on that leg was taken for her
    # arrival some 11 s early (i1-20261115-094128: the read at X -5051.3 Y -1799.3 at 09:54:51, `.quest status` INCOMPLETE at 09:54:56.8; w1-20261115-095814:
    # the read at X -5051.3 Y -1799.5 at 10:09:54, the wire's walks to 43, 44 and 45 at 10:09:49.670, 58.242 and 10:10:02.029, the last 3954 ms long). Her
    # walk goes 43, 44, 45: a read within 3 yd of point 44 first (9.8 yd from point 45), then the read at point 45
    acts = [lakota_arm(), *go_premise("g4")]
    acts += [until("if not trtGo or not trtA3 then trtFR = nil trtPC = nil return true end if not trtP44 then if trtesc(%.2f, %.2f, 3, 10, true) then trtP44 = trtPT end return false end "
                   "if trtpt(%.2f, %.2f, nil) then trtFR = trtArr return true end return false" % (P44[0], P44[1], P45[0], P45[1]),
                   every=1, mx=420, mk="fr", face=True,
                   c="the lead follows Lakota down the cliff road to point 45, reading her by `.gps`: first a read within 3 yd of point 44 (she passes it, so the first such read latches it), then the first read within 3 yd of point 45 marks it "
                     "(unless a fight takes her in the 2.5 s after it; point 45 lies on her leg from 42 to 43, so a read there before point 44 is not her arrival); "
                     "the walk as before: no swing, the FALLBACK blow after 10 s of a fight, the FALLBACK hop on a blocked follow, the lead turned to his target on each tick")]
    acts += lread("r4", "return 'tn reached=' .. tostring(trtFR ~= nil) .. ' hop=' .. tostring(trtHopN or 0)", "the premise: point 45 was reached; the FALLBACK hops recorded")
    acts += [hold_clock("trtFR", 1)]
    acts += status_read("fs", Q_FREE, "the quest as the server holds it at point 45 (COMPLETE, not rewarded)")
    acts += [hold_clock("trtFR", 3)]
    acts += lread("fq", "return trtq('%s')" % QT_FREE, "the quest log's 4904 at point 45 + 3 s")
    acts += [hold_clock("trtFR", 9)]
    acts += lread("fx", "return trtsayat('369', trtFR, -1, 8)", "a record, not judged (LK11): -1000369 \"Finally, free at last\" is expected absent")
    acts += [hold_clock("trtFR", 14)]
    acts += gps_probe("gp4")
    chk = [go_check("g4", "she walks"), reached_check("r4", "the first `.gps` read on her within 3 yd of point 45 after one within 3 yd of point 44"),
           E("tn q=complete", "lua", after="fq", before="fqe", mn=1,
             quote="LK10: at point 45 the player has 4904 complete (`ts:93-96`, `Player.cpp:15977-15992`): the quest log reads it complete in the arrival - 1 .. + 3 s; rows: 4904 can never be completed (R1)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_FREE, "chat", after="fs", before="fse", mn=1,
             quote="LK10: and the server holds it as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`)"),
           E("gone %d " % LAK_E, "wire", after="fr+2", within=14, mn=1,
             quote="ES1: at the path's end she goes: the quest giver flag back, `DisappearAndDie` (a real despawn, `sea:245-283`): a wire `gone %d ` in the arrival + 2 .. + 16 s (she waits 5 s at point 45); rows: she stays (R1)" % LAK_E),
           F("%s dies." % LAK, "combat", after=S["Free"], before="gp4",
             quote="ES4: Lakota does not die on the way down: no combat-log line \"Lakota Windsong dies.\" from the step's start to the probe")]
    steps.append(Step("Free", "Orko follows Lakota to the floor at point 45: 4904 is complete and she goes (LK5, LK10, ES1; LK11 recorded)", acts, chk, timeout=580))

    # Turn-in: Thalia at Freewind Post.
    acts = lread("qp", "return trtq('%s')" % QT_FREE, "the premise: 4904 is complete in the quest log")
    acts += travel(".go creature %d" % THALIA_G, "the hop to Thalia Amberhide at Freewind Post, the ender of 4904 (DECISIONS 9)")
    acts += turnin_acts(THALIA, THALIA_G, Q_FREE, QT_FREE, "vt")
    chk = [quest_complete_check("qp", QT_FREE, Q_FREE, "Free step")] + turnin_checks(THALIA, Q_FREE, "Q1", "vt", "; rows: 4904 never completes, so it cannot be turned in (R1)")
    steps.append(Step("Turn-in", "Orko turns 4904 in at Thalia Amberhide: rewarded (Q1)", acts, chk, timeout=140))

    steps = finish(setup, [accept] + steps)
    assert [s.name for s in steps[1:]] == list(S)
    add("tn-free-at-last", "Free-at-Last",
        "Thousand Needles: Orko escorts Lakota Windsong out of Arnak's camp: three ambushes, 4904 complete at point 45, turned in at Thalia (W2, LK1-LK8, LK10, ES1, Q1)",
        steps, 800, SETUP_WHY,
        "Arnak Grimtotem 21587, the Grimtotem Reaver 21122 and the patrolling Grimtotem Bandit 21109 (faction 16) stand 11-14 yd from her spawn and attack her as soon as she escorts (`sea:351-359`): "
        "the Setup kills them as a player would and walks back to her; the path's own Grimtotem Bandits (16 within 25 yd of the path, `cre`), Harb Foulmountain's patrol and the ambushes are met on the way",
        {}, {"quests_rewarded": [], "quests_absent": [Q_FREE]}, [
            "Measures W2, LK1-LK8, LK10, ES1 and Q1 (SHEET 5: Setup, Accept, Ambush 1-3, Free, Turn-in; Lakota 21594, Thalia 21593, quest 4904) and records LK9, LK11 and ES7 "
            "(the bandits' deaths and fights, -1000369 expected absent). " + KNOWN_FAILS % "Accept (LK2-LK4: the line, \"Faction: 33.\", \"npcFlags: 0.\")" + " "
            "Deviations from the SHEET text: the text windows are the arrival read - 4 .. + 3 s (the read lies in her arrival - 0.2 .. + 1 s), "
            "the bandits' `seen` window runs from the step's start to 4 s after the read for the same reason, the escort's death is one forbid per step (a window ends inside its step), and the arrival read "
            "is the lead's `.gps` on her whenever she is the client's target (not while a foe is). Texts, buffs and speakers are benilla's and unverified. "
            "RERUN: she is back 300 s after her path end (`cre`); start a rerun on the same world at least 320 s after the last. About 12 min. Not covered: LK9 (recorded), LK11 (recorded), LK12, ES2-ES7, W1, W3."])
    return steps


# ---------------------------------------------------------------------------------------------------------------------------------------- tn-homeward-bound
def card_home():
    S = step_marks(["Accept", "Wyverns", "Home", "Turn-in"])
    acts = setup_acts(".go creature %d" % PAO_G, "Pao'ka Swiftmountain on the Highperch")
    acts += here("sp", PAO_AT[0], PAO_AT[1], PAO_AT[2], 15, "the place read after the hop: the lead on Pao'ka's level, within reach")
    acts += [pick(PAO, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % esc(PAO), "Pao'ka: alive, within 11 yd of the lead, out of combat")
    acts += npc_info("ni", "her flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected Pao'ka")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su"), w(2)]
    chk = [here_check("sp", "same-level: the hop put the lead on Pao'ka's level (|dz| < 3 yd) within 15 yd (2D) of her spawn (`.go creature`, `cre`); otherwise cannot judge"),
           unit_premise("v0", PAO, "faction 104 is Thunder Bluff's, friendly to the Horde, `w0510`", near=True),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="PK1: at rest Pao'ka is a quest giver (npc flags 2, `w0510`); otherwise an earlier run's escort is not over (she is back 300 s after its end) and the card cannot be judged"),
           E("Faction: 104.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="PK1: at rest Pao'ka has faction 104 (`w0510`); otherwise cannot judge")]
    chk += aiinfo_checks("ai", CLS_PAO, "Pao'ka", "CreatureEventAI from the rows update 20261115010000 (before it a default AI from her template, ai_name '')")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to Pao'ka, her flags and faction before the accept and her AI class read (W2, PK1)", acts, chk, control=True)

    acc_acts, acc_chk = accept_escort(Q_HOME, QT_HOME, PAO_G, PAO, "PK2", "362", "\"Let's go Orko. I am ready to reach Whitereach Post.\"", 232, "PK3", "PK4",
                                      "PK3: at the accept she takes faction 232 (hostile to monsters) until her respawn, IMMUNE_TO_NPC off (`ts:209-211`): `.npc info` at the accept + 1 s says \"Faction: 232.\"; rows keep 104 (R1)")
    accept = Step("Accept", "Orko accepts 4770 through Pao'ka's dialog: she speaks, faction 232, npc flags 0, and walks (PK2, PK3, PK4)", acc_acts, acc_chk, timeout=120)

    def arm():
        return lua("trtDf = nil trtDs = nil trtDN = 0 trtAoe = nil trtAoeN = 0 trtNr = 0 trtPT = nil trtPC = nil trtPF = nil trtRe = 0 trtDl = nil trtGX = nil trtGY = nil trtGZ = nil trtArr = nil trtArrBy = nil trtFar = 0 trtHopN = 0 return 'tn defence armed'",
                   "the follow tick's defence starts clean: no earlier target, no count, no `.gps` reply of the probe (the lead's own place)")

    acts = [arm(), *go_premise("g1")]
    acts += [until("if not trtGo then trtW15 = nil trtPC = nil return true end if trtpt(%.2f, %.2f, '363') then trtW15 = trtArr return true end return false" % Q15,
                   every=1, mx=480, mk="w", face=True,
                   c="the lead follows Pao'ka over the Highperch and reads her place by `.gps` every second: the first read within 3 yd of point 15 marks it unless a foe takes her in the 2.5 s after it "
                     "with no text heard (i1-20261115-080405: a read 2.46 yd short, a wyvern on her 0.1 s later); her text heard while he defends her marks it too. The defence ticks while a foe fights her "
                     "(she attacks the wyverns, the Consort and the cougar herself, PK10; no swing on the walk, the FALLBACK blow after 10 s; the FALLBACK hop on a blocked follow); the lead turned to his target on each tick. "
                     "At most 480 ticks: her walk with its fights took 346 s from the accept (w1-20261115-031038), and 330 ticks ended both runs w1-20261115-053254 and "
                     "i1-20261115-053636 in a fight 30 yd short of the point")]
    acts += lread("r1", "return 'tn reached=' .. tostring(trtW15 ~= nil) .. ' by=' .. tostring(trtArrBy)", "the premise: point 15 was reached (by the read, or by her text in a fight)")
    acts += lread("tw", "return 'tn acc_to_w=' .. (trtW15 and trtAcc and string.format('%.0f', trtW15 - trtAcc) or 'none') .. ' fights=' .. tostring(trtDN or 0) .. ' aoe=' .. tostring(trtAoeN or 0) "
                        ".. ' redo=' .. tostring(trtRe or 0) .. ' hop=' .. tostring(trtHopN or 0)",
                  "a record, not judged (PK10): the time from the accept to point 15, her fights taken, the FALLBACK blows, the reads dropped for a fight and the FALLBACK hops")
    acts += [until("if not trtW15 then return true end trtkm(true, false, true) return GetTime() - trtW15 >= 4", every=0.5, mx=20, mk="w4",
                   c="the lead holds, with no swing, for 4 s after the arrival: the three wyverns of the summon run in"),
             FOLLOW_END, A({"melee": True}, "the lead defends her as a player does: turned to the foe and within reach"), SWING_WAIT,
             until("if not trtW15 then return true end trtkm(true, true, false, true) return GetTime() - trtW15 >= 25 and %s" % CALM, every=0.5, mx=120, mk="wd", face=True,
                   c="the lead takes what attacks her, to 25 s after the arrival, with no foe of his and she herself out of combat (a foe on her that she does not target "
                     "outlives the lead's own fight); no follow on her under the hold, and the lead turned to his target on each tick"),
             A({"melee": False}, "the lead lets the melee go and follows her again")]
    acts += sayread("y1", "363", "trtW15", -4, 3, "-1000363 as the monster-say record has it, against the arrival read")
    acts += gps_probe("gp1") + refollow(PAO)
    chk = [go_check("g1", "she walks"), reached_check("r1", "the first `.gps` read on her within 3 yd of point 15"),
           say_ok("y1", "363", "PK6: at point 15 she says -1000363 \"... Ahh, Wyvern on the attack!\" (benilla, unverified), in the arrival read - 4 .. + 3 s; rows: she never walks (R1)"),
           F("%s dies." % PAO, "combat", after=S["Wyverns"], before="gp1",
             quote="ES4: Pao'ka does not die (a death fails the quest for the group, `sea:168-178`): no combat-log line \"Pao'ka Swiftmountain dies.\" from the step's start to the probe; a run fault, not a mechanic read")]
    wyv = Step("Wyverns", "Orko follows Pao'ka to point 15: she calls the wyverns, he defends her (PK5, PK6; PK7, PK10 recorded)", acts, chk, timeout=640)

    acts = [arm(), *go_premise("g2")]
    acts += [until("if not trtGo or not trtW15 then trtC26 = nil trtPC = nil return true end if trtpt(%.2f, %.2f, '364') then trtC26 = trtArr return true end return false" % Q26,
                   every=1, mx=300, mk="c26", face=True,
                   c="the lead follows Pao'ka to point 26, reading her by `.gps` (the first read within 3 yd marks it, with the same drop for a fight and her text in a fight as at point 15); "
                     "the walk as before, the lead turned to his target on each tick")]
    acts += lread("r2", "return 'tn reached=' .. tostring(trtC26 ~= nil) .. ' by=' .. tostring(trtArrBy) .. ' hop=' .. tostring(trtHopN or 0)",
                  "the premise: point 26 was reached (by the read, or by her text in a fight); the FALLBACK hops recorded")
    acts += [FOLLOW_END, A({"melee": True}, "the lead keeps defending her at her end as a player does: the Needles Cougar 21269 stands 2 yd from points 26 and 27, the Elder Cloud Serpent 21212 24 yd off (`cre`)"),
             until("if not trtC26 then return true end trtkm(true, true, false, true) return GetTime() - trtC26 >= 4", every=0.5, mx=30, face=True,
                   c="the defence ticks 4 s after the arrival (a fight there stops the clock of her 10 s stand, `sea:247`); no follow on her under the hold, the lead turned to his target on each tick")]
    acts += sayread("y2", "364", "trtC26", -4, 4, "-1000364 as the monster-say record has it, against the arrival read")
    acts += [until("if not trtC26 then return true end trtkm(true, true, false, true) if trtq('%s') == 'tn q=complete' then trtH = GetTime() return true end return GetTime() - trtC26 >= 45" % QT_HOME,
                   every=1, mx=50, mk="h", face=True, c="the lead defends her while she stands her 10 s at point 26 and reads the quest log every second for 4770 complete (the credit comes at point 27, the same spot)"),
             A({"melee": False}, "the lead lets the melee go"), w(1)]
    acts += status_read("hs", Q_HOME, "the quest as the server holds it at her end (COMPLETE, not rewarded)")
    acts += lread("hq", "return trtq('%s')" % QT_HOME, "the quest log's 4770 at her end")
    acts += [hold_clock("trtC26", 48)]
    acts += gps_probe("gp2")
    chk = [go_check("g2", "she walks"), E("tn reached=true", "lua", after="r2", before="r2e", mn=1, premise=True,
                                         quote="the first `.gps` read on her within 3 yd of point 26; otherwise no point was reached and the step cannot be judged"),
           say_ok("y2", "364", "PK8: at point 26 she says -1000364 \"Thanks a bunch... I can find my way back to Whitereach Post from here...\" (benilla, unverified), in the arrival read - 4 .. + 4 s; rows: she never walks (R1)"),
           E("tn q=complete", "lua", after="hq", before="hqe", mn=1,
             quote="PK9: at point 27, after the 10 s stand (longer by a fight there), the player has 4770 complete (`ts:177-180`): the quest log reads it complete by 45 s after the arrival read at point 26; rows: 4770 can never be completed (R1)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_HOME, "chat", after="hs", before="hse", mn=1,
             quote="PK9: and the server holds it as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`)"),
           E("gone %d " % PAO_E, "wire", after="c26+6", within=42, mn=1,
             quote="ES1: at the path's end she goes (`sea:245-283`, `DisappearAndDie`: a destroy for the players near, a real `gone`): a wire `gone %d ` in the arrival at point 26 + 6 .. + 48 s (her 10 s stand, longer by a fight); rows: she stays (R1)" % PAO_E),
           F("%s dies." % PAO, "combat", after=S["Home"], before="gp2",
             quote="ES4: Pao'ka does not die on the way home: no combat-log line \"Pao'ka Swiftmountain dies.\" from the step's start to the probe")]
    home = Step("Home", "Orko follows Pao'ka to point 26 and her end: she says it, 4770 is complete and she goes (PK5, PK8, PK9, ES1)", acts, chk, timeout=410)

    acts = lread("qp", "return trtq('%s')" % QT_HOME, "the premise: 4770 is complete in the quest log")
    acts += travel(".go creature %d" % MOTEGA_G, "the hop to Motega Firemane at Whitereach Post, the ender of 4770, 281 yd south of her end (DECISIONS 9)")
    acts += turnin_acts(MOTEGA, MOTEGA_G, Q_HOME, QT_HOME, "vt")
    chk = [quest_complete_check("qp", QT_HOME, Q_HOME, "Home step")] + turnin_checks(MOTEGA, Q_HOME, "Q2", "vt", "; rows: 4770 never completes, so it cannot be turned in (R1)")
    turn = Step("Turn-in", "Orko turns 4770 in at Motega Firemane: rewarded (Q2)", acts, chk, timeout=140)

    steps = finish(setup, [accept, wyv, home, turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("tn-homeward-bound", "Homeward-Bound",
        "Thousand Needles: Orko escorts Pao'ka Swiftmountain over the Highperch: the wyverns at point 15, 4770 complete at her end, turned in at Motega (W2, PK1-PK6, PK8, PK9, ES1, Q2)",
        steps, 600, SETUP_WHY,
        "the Highperch Wyvern 21133 (27 yd from her spawn), the path's wyverns, the Consort, the cougar and the serpent (SHEET 1.2) are met on the way: at faction 232 she attacks them herself (PK10) and "
        "the lead kills what fights her; none is cleared in advance",
        {}, {"quests_rewarded": [], "quests_absent": [Q_HOME]}, [
            "Measures W2, PK1-PK6, PK8, PK9, ES1 and Q2 (SHEET 5: Setup, Accept, Wyverns, Home, Turn-in; Pao'ka 21692, Motega 21693, quest 4770) and records PK7 and PK10 (the wyvern attack "
            "lines from the arrival, her fights and the time from the accept to point 15). " + KNOWN_FAILS % "Accept (PK2-PK4: the line, \"Faction: 232.\", \"npcFlags: 0.\")" + " "
            "Deviations from the SHEET text: the lead's travel to Motega is the hop only (the SHEET's 281 yd walk needs Motega's spot, which it does not give); the text windows are the arrival read - 4 .. + 3 s "
            "(the read lies in her arrival - 0.2 .. + 1 s); the quest credit is read by a tick of the quest log from 4 s after point 26 to + 45 s (the first read that sees it complete; the cougar 2 yd from her end may fight her there and stop her stand's clock) instead of a fixed window; "
            "the escort's death is one forbid per step. Texts are benilla's and unverified. RERUN: she is back 300 s after her path end; start a rerun at least 320 s after the last. About 9 min. "
            "Not covered: PK7, PK10 (recorded), ES2-ES7, W1, W3."])
    return steps


# ---------------------------------------------------------------------------------------------------------------------------------------- tn-panther-cage
def card_cage():
    S = step_marks(["Accept", "Open", "Fight", "Loot", "Turn-in"])
    acts = setup_acts(".go creature %d" % WIZLO_G, "Wizlo Bearingshiner at Whitereach Post")
    acts += [pick(WIZLO, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % esc(WIZLO), "Wizlo: alive, within 11 yd of the lead, out of combat")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su"), w(2)]
    chk = [unit_premise("v0", WIZLO, "faction 104 is Thunder Bluff's, friendly to the Horde", near=True),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to Wizlo Bearingshiner, her premises (the cage and the panther come with the accept)", acts, chk, control=True)

    acts = [lua("trtAcc = nil trtSerp = nil return 'tn arm'", "the clock of the accept starts clean"), pick(WIZLO, every=0.5, mx=16), w(0.5),
            click(WIZLO_G, "the player's click on Wizlo opens her quest dialog")]
    acts += lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % QT_GIZMO, every=2, mx=10, mk="acc",
                   c="the player presses Accept on 5151 \"Hypercapacitor Gizmo\" (the quest hands over the cage's key 12942)"), w(1.5)]
    acts += status_read("qs", Q_GIZMO, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += lread("ik", "return trtitem(12942)", "the bag scan for the key 12942 after the accept")
    acts += travel(CAGE_HOP, "the hop to the spot 8 yd west of the cage, 240 yd east of Wizlo (DECISIONS 9)")
    acts += [lua("TargetByName('%s', true) return 'tn pre'" % esc(SERPENT), "the Venomous Cloud Serpent by its full name (a frame late), if it stands near"), w(0.5),
             lua("if UnitName('target') == '%s' and UnitHealth('target') > 0 and CheckInteractDistance('target', 4) then trtSerp = true return 'tn serpent=near' end trtSerp = nil return 'tn serpent=none'" % esc(SERPENT),
                 "the serpent (faction 14, wander 15, 27 yd from the cage) within 30 yd: the lead kills it first (recorded)"), w(1),
             lua("trtF0 = nil trtDmgN = 0 return 'tn arm'"),
             until("if not trtSerp then return true end return trtfxd('%s', 30, 4000)" % esc(SERPENT), every=0.5, mx=100, mk="sk",
                   c="the lead fights the serpent if it came (the swing only within 9.9 yd; FALLBACK `.damage 4000` after 30 s, named)")]
    acts += [pick(PANTHER, every=0.5, mx=16), w(0.5)]
    acts += lread("pv", "return trtunit('%s', true)" % esc(PANTHER), "the panther: alive, within 11 yd of the lead, out of combat")
    acts += lread("pc", "return 'tn can=' .. tostring(UnitCanAttack('player', 'target') and true or false)", "PC1: the panther is not attackable (immune to players)")
    acts += aiinfo_read("ai", "the selected panther")
    acts += [clear_target(), w(0.5), mark("ae")]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_GIZMO, "chat", after="qs", before="qse", mn=1,
             quote="Q4: the server holds 5151 as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`)"),
           E("tn item12942=1", "lua", after="ik", before="ike", mn=1, premise=True,
             quote="Q4: the quest hands over the cage's key 12942 (`w0507`): the bag scan counts one; otherwise the cage cannot be opened and the step cannot be judged"),
           unit_premise("pv", PANTHER, "faction 14, immune to players (unit 320), NO_AGGRO, `w0510`", near=True),
           E("tn can=false", "lua", after="pc", before="pce", mn=1, premise=True,
             quote="PC1: in its cage the Enraged Panther cannot be attacked (`UnitCanAttack('player', 'target')` false): immune to players, SPAWNING; otherwise cannot judge"),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="the `.npc aiinfo` reply came (EventAI on both modes, recorded in the chat log)")]
    chk += aiinfo_checks("ai", CLS_PAN, "the panther", "CreatureEventAI on both modes (its base rows 1099201 / 1099202)")
    accept = Step("Accept", "Orko accepts 5151 through Wizlo: the key 12942 is in the bags; at the cage the panther is alive and cannot be attacked (Q4, PC1)", acts, chk, timeout=200)

    acts = [lua("TargetByName('%s', true) return 'tn pre'" % esc(PANTHER), "the panther again (the accept step cleared the target), a frame late"), w(0.5),
            walk(CAGE_STAND[0], CAGE_STAND[1], "the lead walks the last 5 yd to 3.0 yd west of the cage 16775, in reach of a click (on foot)"), w(1),
            mark("uc"), A({"click": {"object": CAGE_G}}, "PC2: the player's click on the Panther Cage: the key's use spell 17176 (open lock, a 5.0 s cast, 5 yd, Spell.dbc), then the door's use (the hook finds the panther within 5 yd)"),
            w(5.5), mark("u"), w(2),
            lua("TargetByName('%s', true) return 'tn pre'" % esc(PANTHER), "the panther by its full name, a frame late"), w(0.5)]
    acts += lread("pb", "return 'tn can=' .. tostring(UnitCanAttack('player', 'target') and true or false)", "PC3: the panther is attackable after the use")
    acts += lread("dr", "return trtunit('%s', false)" % esc(PANTHER), "a record, not judged (PC2): the panther after the use; the cage's door is the client's")
    chk = [E("attack start by %d on " % PANTHER_E, "wire", after="uc", before="pbe", mn=1,
             quote="PC3: at the use by a 5151 holder the nearest living panther within 5 yd loses IMMUNE_TO_PLAYER and SPAWNING and attacks the opener (`ts:346-356`, `GameObject.cpp:1581`): a wire "
                   "`attack start by %d on ` from the click to 3 s after the cast's end (the click + 5 s); rows: the panther stays immune (R1, D10)" % PANTHER_E),
           E("tn can=true", "lua", after="pb", before="pbe", mn=1,
             quote="PC3: and it can be attacked (`UnitCanAttack('player', 'target')` true) 2 s after the cast")]
    opn = Step("Open", "Orko walks to the cage and uses it with the key: the panther is freed and attacks him (PC3; PC2 recorded)", acts, chk, timeout=120)

    acts = [pick(PANTHER, every=0.5, mx=16), w(0.5)]
    acts += lread("fp", "return 'tn can=' .. tostring(UnitCanAttack('player', 'target') and true or false)", "the premise: the panther is attackable (the Open step freed it)")
    acts += [lua("trtF0 = nil trtDmgN = 0 return 'tn arm'"), A({"melee": True}, "the lead fights the panther as a player does: turned to it and within reach"),
             until("if not UnitCanAttack('player', 'target') then return true end return trtfxd('%s', 60, 4000)" % PANTHER, every=0.5, mx=170, mk="k",
                   c="the lead attacks the Enraged Panther (picked by its full name; the swing only within 9.9 yd, again until a blow names it); FALLBACK `.damage 4000` after 60 s of the fight, named and counted"),
             A({"melee": False}, "the lead lets the melee go")]
    acts += lread("kd", "return trtdie('%s') .. ' dmg=' .. tostring(trtDmgN or 0)" % PANTHER, "the combat log's \"Enraged Panther dies.\" count and the FALLBACK blows")
    chk = [E("tn can=true", "lua", after="fp", before="fpe", mn=1, premise=True,
             quote="PC3 as the premise: the panther was freed and can be attacked; otherwise there is no fight and the step cannot be judged"),
           E("tn die %s=1" % PANTHER, "lua", after="kd", before="kde", mn=1,
             quote="PC5: the panther dies once: one \"Enraged Panther dies.\" line in the combat log (a kill of the player's prints a second line, \"You have slain ...\", not counted)")]
    fight = Step("Fight", "Orko kills the Enraged Panther (PC5)", acts, chk, timeout=240)

    acts = lread("lp", "return trtdie('%s')" % PANTHER, "the premise: the panther is dead")
    acts += [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), w(0.5), pick(PANTHER, every=0.5, mx=16), w(0.5)]
    acts += corpse_reach("cr", PANTHER, "the panther's corpse")
    acts += [A({"click": PANTHER}, "the player right-clicks the panther's corpse (by its name; the client cleared the target on its death)"), w(1.5),
             lua("local n = GetNumLootItems() for i = 1, n do LootSlot(i) end CloseLoot() return 'tn loot rows=' .. n", "the pending rows confirmed (benilla's LootSlot), the window closed"), w(2),
             lua(AUTO_LOOT % ("0", "off")), w(3)]
    acts += lread("it", "return trtitem(12946)", "PC5: the bag scan for the Gizmo 12946")
    acts += lread("lq", "return trtq('%s')" % QT_GIZMO, "the quest log's 5151 after the loot")
    acts += status_read("ls", Q_GIZMO, "the quest as the server holds it after the loot (COMPLETE, not rewarded)")
    chk = [E("tn die %s=1" % PANTHER, "lua", after="lp", before="lpe", mn=1, premise=True,
             quote="PC5 as the premise: the panther died (one \"Enraged Panther dies.\" line); otherwise there is no corpse and the step cannot be judged"),
           E("tn item12946=1", "lua", after="it", before="ite", mn=1,
             quote="PC5: the corpse drops the Hypercapacitor Gizmo 12946 (100 %, `u0511a:20644`): the bag scan counts one after the loot"),
           E("tn q=complete", "lua", after="lq", before="lqe", mn=1, quote="PC5: with the key and the Gizmo, 5151 is complete in the quest log"),
           E("Quest ID: %d - [COMPLETE]" % Q_GIZMO, "chat", after="ls", before="lse", mn=1, quote="PC5: and the server holds it as COMPLETE (`.quest status`, `Commands.cpp:4276`)")]
    loot = Step("Loot", "Orko loots the panther: the Gizmo 12946 is in the bags and 5151 is complete (PC5)", acts, chk, timeout=120)

    acts = lread("qp", "return trtq('%s')" % QT_GIZMO, "the premise: 5151 is complete in the quest log")
    acts += travel(".go creature %d" % WIZLO_G, "the hop back to Wizlo Bearingshiner, the ender of 5151 (DECISIONS 9)")
    acts += turnin_acts(WIZLO, WIZLO_G, Q_GIZMO, QT_GIZMO, "vt")
    acts += lread("ky", "return trtitem(12942)", "a record, not judged: the key 12942 after the turn-in (taken)")
    chk = [quest_complete_check("qp", QT_GIZMO, Q_GIZMO, "Loot step")] + turnin_checks(WIZLO, Q_GIZMO, "Q4", "vt", "; rows: 5151 never completes (R1, D10)")
    turn = Step("Turn-in", "Orko turns 5151 in at Wizlo Bearingshiner: rewarded (Q4)", acts, chk, timeout=140)

    steps = finish(setup, [accept, opn, fight, loot, turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("tn-panther-cage", "Hypercapacitor-Gizmo",
        "Thousand Needles: Orko opens the Panther Cage with the key: the Enraged Panther attacks, dies and drops the Gizmo; 5151 turned in at Wizlo (PC3, PC5, Q4)",
        steps, 240, SETUP_WHY,
        "the Venomous Cloud Serpent 21195 (faction 14, wander 15) spawns 27 yd from the cage: when it stands within 30 yd of the spot the lead kills it first (recorded); the Galak Maulers 21027 and 21009 "
        "(L27, wander 5, `cre`) stand 12 and 18 yd from the 3 yd stand, beyond a level-27 creature's 5 yd reach for a level-60 lead, and are left",
        {}, {"quests_rewarded": [], "quests_absent": [Q_GIZMO]}, [
            "Measures PC3, PC5 and Q4 (SHEET 5: Setup, Accept, Open, Fight, Loot, Turn-in; Wizlo 21694, the cage 16775, the panther 21705, quest 5151) and records PC1 (the premise), PC2 (the cast and the "
            "door) and the panther's AI class (EventAI on both modes). " + KNOWN_FAILS % "Open (PC3: the panther attacks, attackable)" + " "
            "Deviations from the SHEET text: the `.npc aiinfo` read is a clause with its class premise in the Accept step (the SHEET records it); the cast's end is a fixed 5.5 s after the click (the key's use spell 17176 casts 5.0 s, Spell.dbc; "
            "the SHEET left it a lab question); the cage's click is by its database guid 16775. The spot 8 yd west of the cage and the 3 yd stand are unseen in the lab (SHEET 7.5). "
            "RERUN: the panther is back 600 s after its death; a rerun inside that meets PC6 (the door opens, nothing else). About 4 min. Not covered: PC2, PC4, PC6, PC7 (recorded or equal)."])
    return steps


# ---------------------------------------------------------------------------------------------------------------------------------------- tn-test-of-endurance
def card_test():
    S = step_marks(["Accept", "Wave 1", "Wave 2", "Grenka", "Loot", "Turn-in"])
    acts = setup_acts(".go creature %d" % DORN_G, "Dorn Plainstalker")
    acts += [pick(DORN, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % esc(DORN), "Dorn: alive, within 11 yd of the lead, out of combat")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su"), w(2)]
    chk = [unit_premise("v0", DORN, "faction 104 is Thunder Bluff's, friendly to the Horde", near=True), FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to Dorn Plainstalker, his premises", acts, chk, control=True)

    acts = [lua("trtAcc = nil return 'tn arm'", "the clock of the accept starts clean"), pick(DORN, every=0.5, mx=16), w(0.5),
            click(DORN_G, "the player's click on Dorn opens his quest dialog")]
    acts += lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % QT_TEST, every=2, mx=10, mk="acc",
                   c="the player presses Accept on 1150 \"Test of Endurance\""), w(1.5)]
    acts += status_read("qs", Q_TEST, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += travel(".go object %d" % FOOD_G1, "the hop onto the Harpy Foodstuffs 17208 in the harpy roost, about 1250 yd from Dorn (DECISIONS 9)")
    acts += [w(2), mark("ae")]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_TEST, "chat", after="qs", before="qse", mn=1,
             quote="Q5: the server holds 1150 as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`)"),
           F("seen %d " % GRENKA_E, "wire", after=S["Accept"], before="ae",
             quote="GR2: no Grenka stands before the use (she is summoned only): no wire `seen %d ` from the step's start to the end of the hop and 2 s after it" % GRENKA_E)]
    accept = Step("Accept", "Orko accepts 1150 through Dorn, then stands by the Harpy Foodstuffs (Q5)", acts, chk, timeout=150)

    acts = [lua("trtDf = nil trtSwT = nil trtHL = nil trtH1 = nil trtG = nil return 'tn arm'", "the fights start clean"),
            A({"click": {"object": FOOD_G1}}, "GR2: the player's click on the Harpy Foodstuffs 17208 (a GOOBER for 1150 holders, lock 43): the Opening cast 6478 (5.0 s, 5 yd, Spell.dbc), "
                                              "then the use and event 747 at the cast's end"), mark("u"), w(6.5),
            A({"click": {"object": FOOD_G2}}, "GR3: a second use (17207, 3.4 yd from 17208) after the first cast has ended, while she lives: its own 5 s cast, then nothing more"), mark("u2"), w(1),
            lua("trtF0 = nil trtDmgN = 0 return 'tn arm'"),
            until("TargetByName('%s', true) if UnitName('target') == '%s' and UnitHealth('target') > 0 and UnitAffectingCombat('target') and CheckInteractDistance('target', 2) then trtH1 = GetTime() return true end return false" % (HARPY, HARPY),
                  every=0.5, mx=40, mk="h1",
                  c="the lead picks the first Screeching Harpy by its full name as it comes at him: in combat and within 11 yd (the roost's own harpy 21039 idles 11 yd off, wander 3, and is not taken)"),
            A({"melee": True}, "the lead defends himself as a player does: turned to the foe and within reach"),
            until("if not trtH1 then return true end trtdf(false) return GetTime() - trtH1 >= 9", every=0.5, mx=50, mk="h1d",
                  c="the lead takes the nearest enemy and swings only within 9.9 yd, again until a blow names it, to 9 s after the first harpy (the second wave comes about 15 s after it)"),
            A({"melee": False}, "the lead lets the melee go")]
    acts += lread("hw", "return trtdie('%s')" % HARPY, "a record, not judged (GR7): the \"Screeching Harpy dies.\" count so far")
    chk = [E("seen %d " % HARPY_E, "wire", after="u+3", within=10, mn=1, per_unit=True,
             quote="GR4: 5 s after the use one Screeching Harpy appears at (-5587.69, -1571.45), 17.5 yd from the foodstuffs (`ts:440-444`); the use comes at the end of the 5 s Opening cast, so the harpy "
                   "comes about 10 s after the click: a wire `seen %d ` in the click + 3 .. + 13 s (an instant use would put it at + 5 s, inside too); the roost's own harpies were seen at the hop; "
                   "rows: no event script, no harpy (R1)" % HARPY_E),
           E("seen %d " % HARPY_E, "wire", after="u+3", within=15, mn=1, mx=1, per_unit=True,
             quote="GR3: and exactly one in the click + 3 .. + 18 s: a second Grenka from the second use (its cast ends at about the click + 11.5 s) would send a second harpy 5 s later, inside this window; "
                   "the second wave comes at about the click + 25 s, outside it"),
           E("attack start by %d on " % HARPY_E, "wire", after="u+3", within=14, mn=1,
             quote="GR4: the harpy attacks the user at its summon (`ts:420-427`): a wire `attack start by %d on ` in the click + 3 .. + 17 s" % HARPY_E),
           F("seen %d " % GRENKA_E, "wire", after="u", before="h1d",
             quote="GR2: Grenka is summoned invisible (`ts:482-507`, `ts:391-400`): no wire `seen %d ` from the click to the end of the first harpy's fight; she shows only 30 s after the first harpy" % GRENKA_E)]
    wave1 = Step("Wave 1", "Orko uses the Harpy Foodstuffs, then a second one: the first harpy comes and attacks him, one only (GR2, GR3, GR4; GR7 recorded)", acts, chk, timeout=150)

    acts = lread("w2p", "return 'tn h1=' .. tostring(trtH1 ~= nil)", "the premise: the first harpy came")
    acts += [A({"melee": True}, "the lead defends himself as a player does"),
             until("if not trtH1 then return true end trtdf(false) return GetTime() - trtH1 >= 22", every=0.5, mx=70, mk="h2d",
                   c="the lead takes the nearest enemy and swings only within 9.9 yd, to 22 s after the first harpy"),
             A({"melee": False}, "the lead lets the melee go")]
    acts += gps_probe("gp2")
    chk = [E("tn h1=true", "lua", after="w2p", before="w2pe", mn=1, premise=True,
             quote="GR4 as the premise: the first harpy came; otherwise the event did not run and the step cannot be judged"),
           E("seen %d " % HARPY_E, "wire", after=S["Wave 2"], within=14, mn=2, per_unit=True,
             quote="GR5: 15 s later two more harpies attack (`ts:445-450`): two wire `seen %d ` from this step's start (about the first harpy + 10 s; the pick of the first lags its summon by up to 2 s) for 14 s" % HARPY_E),
           F("seen %d " % GRENKA_E, "wire", after=S["Wave 2"], before="gp2",
             quote="GR2: Grenka stays invisible until 30 s after the first harpy's summon (`ts:391-400`): no wire `seen %d ` from this step's start to the probe at about the first harpy's pick + 22 s" % GRENKA_E)]
    wave2 = Step("Wave 2", "Two more harpies come; Grenka stays unseen (GR5, GR2)", acts, chk, timeout=120)

    acts = [lua("trtG = nil trtF0 = nil trtDmgN = 0 return 'tn arm'", "the fight's clock and FALLBACK count start clean"), A({"melee": True}, "the lead defends himself, then fights Grenka, as a player does"),
            until("if not trtH1 then return true end trtdf(false) TargetByName('%s', true) if UnitName('target') == '%s' and UnitHealth('target') > 0 then trtG = GetTime() return true end return false" % (GRENKA, GRENKA),
                  every=0.5, mx=90, mk="g",
                  c="the lead takes the nearest enemy while the harpies fight and picks Grenka Bloodscreech by her full name when she shows (28 s after the first harpy)"), w(1)]
    acts += aiinfo_read("ai", "the selected Grenka (W2)")
    acts += [until("if not trtG then return true end return trtfxd('%s', 60, 1500)" % GRENKA, every=0.5, mx=200, mk="k",
                   c="the lead attacks Grenka (the swing only within 9.9 yd, again until a blow names her); FALLBACK `.damage 1500` after 60 s of the fight, named and counted"),
             A({"melee": False}, "the lead lets the melee go")]
    acts += lread("kd", "return trtdie('%s') .. ' dmg=' .. tostring(trtDmgN or 0)" % GRENKA, "the combat log's \"Grenka Bloodscreech dies.\" count and the FALLBACK blows")
    chk = [E("seen %d " % GRENKA_E, "wire", after=S["Grenka"], within=20, mn=1,
             quote="GR6: 15 s after the second wave a fourth harpy comes and Grenka loses her flags and shows (`ts:451-463`): a wire `seen %d ` within 20 s of this step's start (about the first harpy + 24 s); rows: no event, no Grenka (R1)" % GRENKA_E),
           E("target %d -> player" % GRENKA_E, "wire", any_=["melee by %d on player" % GRENKA_E], after=S["Grenka"], within=26, mn=1,
             quote="GR6: and attacks the user: a wire `target %d -> player` (the line her engage writes; the wire log has no `attack start by` for a creature) or `melee by %d on player` within 26 s of this step's start (the SHEET's window from her pick to + 3 s widened by the pick's lag)" % (GRENKA_E, GRENKA_E)),
           E(CLS_GRE[0], "chat", any_=CLS_GRE[1], after="ai", before="aie", mn=1,
             quote="W2: Grenka answers `.npc aiinfo` with %s (the C++ world: the module's GetAI) or a default / EventAI class (the rows world); the class is the mode read, recorded in the chat log" % CLS_GRE[0]),
           E("tn die %s=1" % GRENKA, "lua", after="kd", before="kde", mn=1,
             quote="GR8: Grenka fights in melee and dies once: one \"Grenka Bloodscreech dies.\" line in the combat log")]
    grenka = Step("Grenka", "Grenka shows and attacks; Orko kills her (GR6, GR8; W2)", acts, chk, timeout=330)

    acts = lread("lp", "return trtdie('%s')" % GRENKA, "the premise: Grenka is dead")
    acts += [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), w(0.5), pick(GRENKA, every=0.5, mx=16), w(0.5)]
    acts += corpse_reach("cr", GRENKA, "Grenka's corpse")
    acts += [A({"click": GRENKA}, "the player right-clicks Grenka's corpse (by her name; the client cleared the target on her death)"), w(1.5),
             lua("local n = GetNumLootItems() for i = 1, n do LootSlot(i) end CloseLoot() return 'tn loot rows=' .. n", "the pending rows confirmed (benilla's LootSlot), the window closed"), w(2),
             lua(AUTO_LOOT % ("0", "off")), w(3)]
    acts += lread("it", "return trtitem(5843)", "GR8: the bag scan for Grenka's Claw 5843")
    acts += lread("lq", "return trtq('%s')" % QT_TEST, "the quest log's 1150 after the loot")
    chk = [E("tn die %s=1" % GRENKA, "lua", after="lp", before="lpe", mn=1, premise=True,
             quote="GR8 as the premise: Grenka died; otherwise there is no corpse and the step cannot be judged"),
           E("tn item5843=1", "lua", after="it", before="ite", mn=1, quote="GR8: she drops Grenka's Claw 5843 (100 %, `u0511a:155474`): the bag scan counts one"),
           E("tn q=complete", "lua", after="lq", before="lqe", mn=1, quote="GR8: and 1150 is complete in the quest log")]
    loot = Step("Loot", "Orko loots Grenka: the Claw is in the bags and 1150 is complete (GR8)", acts, chk, timeout=120)

    acts = lread("qp", "return trtq('%s')" % QT_TEST, "the premise: 1150 is complete in the quest log")
    acts += travel(".go creature %d" % DORN_G, "the hop back to Dorn Plainstalker, the ender of 1150 (DECISIONS 9)")
    acts += turnin_acts(DORN, DORN_G, Q_TEST, QT_TEST, "vt")
    acts += [click(DORN_G, "the player's click on Dorn again: his dialog after the turn-in (1151 offered)"), w(1)]
    acts += lread("dn", "return trtdlg()", "a record, not judged: Dorn's dialog after the turn-in (it offers 1151; benilla's text unverified)")
    chk = [quest_complete_check("qp", QT_TEST, Q_TEST, "Loot step")] + turnin_checks(DORN, Q_TEST, "Q5", "vt", "; rows: 1150 never completes (R1, D11)")
    turn = Step("Turn-in", "Orko turns 1150 in at Dorn Plainstalker: rewarded; his dialog then is recorded (Q5)", acts, chk, timeout=160)

    steps = finish(setup, [accept, wave1, wave2, grenka, loot, turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("tn-test-of-endurance", "Test-of-Endurance",
        "Thousand Needles: Orko uses the Harpy Foodstuffs: three waves of harpies, Grenka Bloodscreech dies and drops the Claw; 1150 turned in at Dorn (W2, GR2-GR6, GR8, Q5)",
        steps, 300, SETUP_WHY,
        "the roost's own Screeching Harpies 4100 (`cre`: 21039 11 yd from the foodstuffs, wander 3; 13 more 40-110 yd off) are level 28 and do not reach for a level-60 lead beyond 5 yd; "
        "they are left, seen at the hop (so the per-unit `seen 4100` counts take only the summons) and never picked as the first harpy (the pick wants a harpy in combat within 11 yd)",
        {}, {"quests_rewarded": [1149], "quests_absent": [Q_TEST, 1151]}, [
            "Measures W2, GR2-GR6, GR8 and Q5 (SHEET 5: Setup, Accept, Use, Wave 1 (with the use), Wave 2, Grenka, Loot, Turn-in; Dorn 21690, the Harpy Foodstuffs 17208 and 17207, quest 1150) and records GR7. "
            + KNOWN_FAILS % "Wave 1 (GR3, GR4: the harpies) and Grenka (GR6: Grenka shows)" + " "
            "Deviations from the SHEET text: the lead's travel to the roost is `.go object 17208` (onto the foodstuffs) instead of the SHEET's estimated xyz 8 yd east, so the clicks are in reach; "
            "Wave 1's windows run from the click + 3 s and are wide enough for the 5 s Opening cast (Spell.dbc 6478) before the use and for an instant use alike; the Wave 2 and Grenka windows hang on "
            "their own step's start (the first harpy's pick + 10 s and + 24 s); Wave 2's forbid on Grenka runs from its start to the probe at its end; "
            "GR7's loot of a harpy corpse is not played (a click cannot be conditional on a corpse that may not yet be there; the harpy deaths are counted instead). The second use (17207, 3.4 yd from 17208: in "
            "the 5 yd reach of the lead standing on 17208) is clicked 6.5 s after the first, once the first cast has ended (a click while casting would be refused or cut the first cast). "
            "RERUN: Grenka is gone 60 s after her fight and 1150 is absent again by the Setup; a rerun at least 90 s after the last. About 4 min. "
            "Not covered: GR1, GR7, GR9-GR11."])
    return steps


# ---------------------------------------------------------------------------------------------------------------------------------------- tn-get-the-scoop
def card_scoop():
    S = step_marks(["Beckon 0", "Chicken", "Reset", "Quest", "Beckon", "Phrase", "Turn-in"])
    acts = setup_acts(".go creature %d" % PLUCKY_G, "\"Plucky\" Johnson in the Shimmering Flats")
    acts += here("sp", PLUCKY_AT[0], PLUCKY_AT[1], PLUCKY_AT[2], 15, "the place read after the hop: the lead on Plucky's level, within reach")
    acts += [pick(PLUCKY, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % PLUCKY, "Plucky: alive, within 11 yd of the lead, out of combat")
    acts += npc_info("ni", "his flags and faction at rest")
    acts += aiinfo_read("ai", "the selected Plucky")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su"), w(2), pick(PLUCKY, every=0.5, mx=16), w(0.5)]
    chk = [here_check("sp", "same-level: the hop put the lead on Plucky's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge"),
           unit_premise("v0", PLUCKY, "faction 189, immune to players, a chicken", near=True),
           E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="PJ1: at rest Plucky has no npc flags (`w0510`); otherwise an earlier run left him in human form (120 s) and the card cannot be judged"),
           E("Faction: 189.", "chat", after="ni", before="nie", mn=1, premise=True, quote="PJ1: at rest Plucky has faction 189 (`w0510`); otherwise cannot judge")]
    chk += aiinfo_checks("ai", CLS_PLU, "Plucky", "CreatureEventAI from the rows update 20261115010000 (before it a default AI from his template, ai_name '')")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to Plucky, his flags and faction at rest and his AI class read (W2, PJ1)", acts, chk, control=True)

    acts = [lua("trtEN = '%s' return 'tn arm'" % esc(PLUCKY)), mark("b0"), lua("DoEmote('BECKON') return 'tn emote beckon'", "PJ2: the player /beckons at Plucky with no 1950 in the log"), w(2)]
    acts += npc_info("n0", "his npc flags 2 s after the beckon")
    chk = [E("npcFlags: 0.", "chat", after="n0", before="n0e", mn=1,
             quote="PJ2: a /beckon from a player without 1950 incomplete does nothing (`ts:259-267`): \"npcFlags: 0.\" 2 s after it; green on both modes")]
    b0 = Step("Beckon 0", "One beckons at Plucky with no 1950: nothing happens (PJ2)", acts, chk, timeout=60)

    acts = [lua("trtC = GetTime() return 'tn clock'"), mark("c"), lua("DoEmote('CHICKEN') return 'tn emote chicken'", "PJ3: the player /chickens at Plucky"), w(2)]
    acts += npc_info("n1", "his npc flags and faction 2 s after the chicken emote")
    acts += [lua("trtGoC = (trtNF == 1) return 'tn gc=' .. tostring(trtGoC)", "the premise of the Reset step: the gossip flag is on")]
    acts += lread("bf", "return trtbuffs()", "a record, not judged (PJ3): his buffs (the human form 9192)")
    acts += [click(PLUCKY_G, "PJ4: the player clicks Plucky: his gossip window opens"), w(1.5)]
    acts += lread("gs", "return trtgopts()", "PJ4: the gossip window's option count")
    acts += lread("gt", "return trtgos()", "a record, not judged (PJ4): the gossip window, its first option and its text (720 -> 2706, benilla, unverified)")
    acts += [lua("CloseGossip() return 'tn gossip closed'"), w(1)]
    chk = [E("npcFlags: 1.", "chat", after="n1", before="n1e", mn=1,
             quote="PJ3: a /chicken while the gossip flag is off turns Plucky human (`ts:269-279`, `st:7585`): \"npcFlags: 1.\" 2 s after it; rows: nothing (R1)"),
           E("Faction: 35.", "chat", after="n1", before="n1e", mn=1, quote="PJ3: and faction 35 (friendly to all); rows: \"Faction: 189.\" stays (R1)"),
           E("tn gopts=0", "lua", after="gs", before="gse", mn=1,
             quote="PJ4: his gossip without 1950 has no option (`ts:312-319`, text 720): the window opens with 0 options; rows have no gossip (R1)")]
    chicken = Step("Chicken", "One /chickens at Plucky: he turns human, faction 35, gossip with no option (PJ3, PJ4)", acts, chk, timeout=100)

    acts = [until("return not trtGoC or GetTime() - trtC >= 60", every=0.5, mx=160, c="the clock runs to 60 s after the emote (the human form's duration is a record)"),
            pick(PLUCKY, every=0.5, mx=16), w(0.5)]
    acts += lread("bf2", "return trtbuffs()", "a record, not judged (PJ11): his buffs 60 s after the emote")
    acts += [until("return not trtGoC or GetTime() - trtC >= 116", every=0.5, mx=160, c="the clock runs to 116 s after the emote (the module's 120 s timer)"), mark("rw")]
    acts += [until("if not trtGoC then return true end local ok = (trtNF == 0 and trtFA == 189) trtNF = nil trtFA = nil if ok then trtRs = true end return ok", every=2, mx=9, mk="r",
                   sayc=".npc info", c="PJ5: `.npc info` every 2 s from 116 s after the emote (FALLBACK, a GM read): the first reply with npc flags 0 and faction 189 marks the reset"),
             mark("rwe"), w(2), pick(PLUCKY, every=0.5, mx=16), w(0.5)]
    acts += lread("bf3", "return trtbuffs()", "a record, not judged (PJ5): his buffs after the reset (9220)")
    chk = [E("tn gc=true", "lua", after="cg", before="cge", mn=1, premise=True,
             quote="PJ3 as the premise: the chicken emote turned him human (npc flags 1); otherwise there is no reset to read and the step cannot be judged"),
           E("npcFlags: 0.", "chat", after="rw", before="rwe", mn=1,
             quote="PJ5: 120 s after the emote, with no victim, he evades and resets (`ts:283-294`, `ts:244-255`): \"npcFlags: 0.\" in 116 .. 134 s after the emote; rows: nothing turned him, so this is not reached (R1)"),
           E("Faction: 189.", "chat", after="rw", before="rwe", mn=1, quote="PJ5: and faction 189 again")]
    # the premise read lives in the Reset step itself
    acts[0:0] = lread("cg", "return 'tn gc=' .. tostring(trtGoC)", "the premise's read: the chicken emote turned him human")
    reset = Step("Reset", "Plucky resets 120 s after the chicken: a chicken again (PJ5; PJ11 recorded)", acts, chk, timeout=260)

    acts = [SELF, w(0.5), say(".quest add %d" % Q_SCOOP, "FALLBACK, setup: the lead is not a Mage, and the core gives 1950 to any class (`Player.cpp:14701-14710`)"), w(2)]
    acts += status_read("q1", Q_SCOOP, "the quest as the server holds it after `.quest add` (INCOMPLETE)")
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_SCOOP, "chat", after="q1", before="q1e", mn=1, premise=True,
             quote="Q3 as the premise: 1950 is in the log and incomplete after the FALLBACK `.quest add` (an event quest); otherwise the beckon and the phrase cannot be judged")]
    quest = Step("Quest", "One takes 1950 by `.quest add` (the Mage's quest, DECISIONS 2)", acts, chk, timeout=60)

    acts = lread("bp", "return trtq('%s')" % QT_SCOOP, "the premise: 1950 is open in the quest log")
    acts += [pick(PLUCKY, every=0.5, mx=16), w(0.5), lua("trtBK = GetTime() return 'tn clock'"), mark("bk"),
             lua("DoEmote('BECKON') return 'tn emote beckon'", "PJ6: the player /beckons at Plucky with 1950 incomplete"), w(2)]
    acts += npc_info("n2", "his npc flags and faction 2 s after the beckon")
    chk = [E("tn q=open", "lua", after="bp", before="bpe", mn=1, premise=True, quote="Q3 as the premise: 1950 is open in the quest log; otherwise cannot judge"),
           E("npcFlags: 1.", "chat", after="n2", before="n2e", mn=1,
             quote="PJ6: a /beckon from a 1950 holder turns Plucky human (`ts:259-266`): \"npcFlags: 1.\" 2 s after it; rows: nothing (R1)"),
           E("Faction: 35.", "chat", after="n2", before="n2e", mn=1, quote="PJ6: and faction 35; rows: \"Faction: 189.\" stays (R1)")]
    beckon = Step("Beckon", "One beckons at Plucky with 1950 in the log: he turns human (PJ6)", acts, chk, timeout=80)

    acts = [click(PLUCKY_G, "PJ7: the player clicks Plucky: his gossip window opens"), w(1.5)]
    acts += lread("gp", "return trtgopts()", "PJ7: the gossip window's option count")
    acts += lread("gq", "return trtgos()", "a record, not judged (PJ7): the gossip window, its first option (\"Please tell me the Phrase..\") and its text (benilla, unverified)")
    acts += [mark("ph"), lua("SelectGossipOption(1) return 'tn phrase selected'", "PJ8: the player picks the option"), w(1.5)]
    acts += lread("pq", "return trtq('%s')" % QT_SCOOP, "the quest log's 1950 after the option")
    acts += status_read("ps", Q_SCOOP, "the quest as the server holds it after the option (COMPLETE, not rewarded)")
    acts += lread("gn", "return trtgos()", "a record, not judged (PJ8): the gossip window after the option (738 -> 2721, benilla, unverified)")
    acts += [lua("CloseGossip() return 'tn gossip closed'"), w(1)]
    chk = [E("tn gopts=1", "lua", after="gp", before="gpe", mn=1,
             quote="PJ7: his gossip for a 1950 holder has one option, \"Please tell me the Phrase..\" (`ts:314-317`): the window opens with 1 option; rows have no gossip (R1)"),
           E("tn q=complete", "lua", after="pq", before="pqe", mn=1,
             quote="PJ8: the option completes 1950 for the chooser (`ts:321-330`, `Player.cpp:15952-15974`): the quest log reads it complete in the option .. + 3 s; rows: 1950 can never be completed (R1)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_SCOOP, "chat", after="ps", before="pse", mn=1,
             quote="PJ8: and the server holds it as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`)")]
    phrase = Step("Phrase", "One picks the gossip option: 1950 is complete (PJ7, PJ8)", acts, chk, timeout=100)

    acts = [walk(-6190.0, -3910.0, "the lead walks 60 yd north to Magus Tirth, first leg (on foot)"), walk(-6197.0, -3882.0, "the second leg, to Tirth's side"),
            pick(TIRTH, every=0.5, mx=16), w(0.5), click(TIRTH_G, "the player clicks Magus Tirth: his dialog opens"), w(1.5)]
    acts += lread("td", "return trtdlg()", "a record, not judged (Q3): Tirth's dialog title (an unverified read of benilla's quest frames)")
    acts += lread("tr", "return 'tn turnin=' .. trtturnin('%s')" % QT_SCOOP, "a record, not judged (Q3): the turn-in's flow; a non-Mage may be refused by the dialog")
    acts += [w(2)]
    acts += status_read("ts", Q_SCOOP, "a record, not judged (Q3): the quest as the server holds it after the turn-in try")
    acts += [until("return not trtBK or GetTime() - trtBK >= 125", every=1, mx=190, c="the clock runs to 125 s after the beckon (the module's 120 s timer)"),
             pick(PLUCKY, every=0.5, mx=16), w(0.5)]
    acts += npc_info("n3", "a record, not judged: Plucky's flags 125 s after the beckon (a chicken again for the next run)")
    turn = Step("Turn-in", "One tries the turn-in at Magus Tirth (recorded, Q3); Plucky is a chicken again 125 s after the beckon", acts, [], timeout=280)

    steps = finish(setup, [b0, chicken, reset, quest, beckon, phrase, turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("tn-get-the-scoop", "Get-the-Scoop",
        "Thousand Needles: One makes \"Plucky\" Johnson a human with the chicken emote, waits out his reset, then beckons and picks the phrase: 1950 complete (W2, PJ1-PJ8)",
        steps, 420, SETUP_WHY, "nothing hostile stands within 40 yd of Plucky or Magus Tirth (SHEET 1.2); the card plays on neutral ground",
        {}, {"quests_rewarded": [], "quests_absent": [Q_SCOOP]}, [
            "Measures W2, PJ1-PJ8 (SHEET 5: Setup, Beckon 0, Chicken, Reset, Quest, Beckon, Phrase, Turn-in; Plucky 21701, Magus Tirth 2555470, quest 1950) and records PJ11 and Q3. "
            + KNOWN_FAILS % "Chicken (PJ3, PJ4: the human form, the gossip), Beckon (PJ6) and Phrase (PJ7, PJ8: the option, 1950 complete)" + " "
            "Deviations from the SHEET text: the Reset step's premise is read in the step itself from the Chicken step's `.npc info`; the emotes are `DoEmote` with Plucky selected, which reaches `ReceiveEmote` "
            "only if the client sends the target (SHEET 7.9); the turn-in at Tirth is a record only (One is not a Mage, DECISIONS 2). One is the lead: 1950 has no race gate and Plucky and Tirth are neutral. "
            "RERUN: Plucky is a chicken again 120 s after the last emote (the Turn-in step waits for it). About 7 min. Not covered: PJ9-PJ10, Q3's judgement."])
    return steps


TRASH = {"tn-free-at-last": "clear", "tn-homeward-bound": "keep", "tn-panther-cage": "clear", "tn-test-of-endurance": "keep", "tn-get-the-scoop": "n/a"}


def render(c):
    lead = c.lead

    def S_(s):
        return re.sub(r"\bOne\b", lead, s) if lead != "One" and isinstance(s, str) else s

    L = []
    L.append("# GENERATED by test-cases/Thousand-Needles/tn_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Thousand-Needles/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    if lead == "Orko":
        L.append("# Lead faction: Orko (Horde): the quest givers and enders of Thousand Needles' Horde quests are Thunder Bluff's (faction 104); Orko plays alone, no bots.")
    else:
        L.append("# Lead faction: One (Alliance): quest 1950 has no race gate, and Plucky Johnson and Magus Tirth are neutral; One plays alone, no bots.")
    L.append("# Plays like a player: the quest dialogs, the follows, the fights, the emotes, the gossip, the clicks, the loot and the turn-ins; GM only for the setup "
             "(`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", S_(HEADER_WORLD)):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", S_(h)):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(S_(c.trash_why)))
    L.append('setup_reason = %s' % jstr(S_(c.setup_why)))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-thousand-needles"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "tn"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Thousand-Needles"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-thousand-needles/",')
    L.append("]")
    L.append('dungeon = "Thousand Needles"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-thousand-needles/", "rows:20261115010000", "rows:20261116010000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % lead)
    L.append("group = false")
    L.append("")
    L.append("[setup]")
    L.append("quests_rewarded = %s" % tv(c.setup["quests_rewarded"]))
    L.append("quests_absent = %s" % tv(c.setup["quests_absent"]))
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
        L.append("card_text = %s" % jstr(S_(st.text)))
        if st.control:
            L.append("control = true")
        if st.timeout:
            L.append("timeout = %d" % st.timeout)
        L.append("actions = [")
        for (d, cm) in st.actions:
            line = "  %s," % tv(d)
            if cm:
                line += "   # " + S_(cm)
            L.append(line)
        L.append("]")
        if st.checks:
            L.append("checks = [")
            for d in st.checks:
                d = dict(d)
                for k in ("quote",):
                    if k in d:
                        d[k] = S_(d[k])
                L.append("  %s," % tv(ordered(d)))
            L.append("]")
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = TRASH[cid]
        self.lead = "One" if cid == "tn-get-the-scoop" else "Orko"
        self.setup = setup
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, timeout))


def main():
    card_free()
    card_home()
    card_cage()
    card_test()
    card_scoop()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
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
