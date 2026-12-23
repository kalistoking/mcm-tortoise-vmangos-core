import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Dustwallow-Marsh/dt_cards.py"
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
    """One's own place after a hop or a walk: the `.gps` reads the selection, so One selects himself first. 'dt <tag> ok' when within `near` yd (2D)
    and |dz| < 3 of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'dt %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'dt %s ok ' .. t end return 'dt %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("dt %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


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
    return E("dt unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive%s and out of combat (%s); otherwise a pull, an earlier run's escort or a corpse is there and the card cannot be judged"
                   % (name, ", within 11 yd of One" if near else "", why))


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring One there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'dt %s=fallback' end return 'dt %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def from_point(tag, x, y, why):
    """One's distance to a point (2D) as trtD, read by `.gps` (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'dt %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'dt %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)




# ==== Dustwallow Marsh pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "dt_floor.tsv"), "test-cases/Dustwallow-Marsh/dt_cards.py", check=CHECK_ONLY)

ONE, ORKO = "One", "Orko"
TERV, TERV_E, TERV_G = "Archmage Tervosh", 4967, 30640
TERV_AT = (-3757.5, -4462.3, 65.1)  # the Theramore Tervosh's spawn 30640, the Foothold Citadel
SAMAUL, SAMAUL_G = "Commander Samaul", 30648  # creature_template 4964 names him so; an exact pick wants the whole name
SAMAUL_AT = (-3738.2, -4546.3, 27.1)
JAINA, JAINA_E, JAINA_G = "Lady Jaina Proudmoore", 4968, 7895
JAINA_AT = (-3749.69, -4454.15, 64.99)
DOCKS = (-4018.1, -4525.24)  # Teleport 20682's target (`stp:43`)
STINKY_E, STINKY_G = 4880, 68946  # the client's name for him carries quotes, "Stinky" Ignatz: a read finds Ignatz in the name
# TargetByName matches a name from its start (the client's by-name resolver, `0x493aa0`), so "Ignatz" never selects him: every pick names him whole
STINKY_NAME = '"Stinky" Ignatz'
PICK_NAME = {"Ignatz": STINKY_NAME}
STINKY_AT = (-2646.43, -3436.07, 35.37)
PLANT_E = 20939
TAB, TAB_G = "Tabetha", 2562738
TAB_AT = (-4032.28, -3391.92, 39.0)
EMB, EMB_E, EMB_G = "Emberstrife", 10321, 31041
EMB_AT = (-5103.36, -3949.53, 41.49)
BAL, BAL_E, BAL_G = "Balos Jacken", 5089, 2562734
BAL_AT = (-3919.62, -2834.91, 43.15)
Q_SENTRY = 1265
Q_JAINA, Q_AUTO, Q_PREV = 1267, 558, 1324
Q_STINKY_A, Q_STINKY_H = 1222, 1270
Q_DES_END, Q_DES = 1286, 1287

SPOT_A = (-3445.0, -4150.0)  # the guards' path, 35 yd south-east of the trigger (z 11.2)
SPOT_B = (-3462.0, -4124.0)  # 4.1 yd from the trigger's centre (-3464.71, -4120.93), on the terrace (z 17.1)
SPOT_R = (-3474.5, -4108.5)  # 2.9 yd from the summon point (-3476.86, -4106.74), on the terrace
# AreaTrigger.dbc row 302 (-3463.26 -4123.13 17.10, radius 8) lies over 1667 (-3464.71 -4120.93 17.10, radius 9) and comes first in the file; the client latches
# the first trigger that contains it and sends nothing while it stays inside that one, so a walk up the ramp from the south-east latches 302 and sends 1667
# only when it leaves 302 on the north-west side, still inside 1667. Spot C is there: 7.0 yd from 1667's centre, 9.6 yd from 302's, on the terrace (z 17.1).
AT302 = (-3463.26, -4123.13)
AT1667 = (-3464.71, -4120.93)
SPOT_C = (-3469.0, -4115.4)
FB_A = FLOOR.go(1, SPOT_A[0], SPOT_A[1], 11.2, "spot A: the guards' path 35 yd south-east of the Sentry Point trigger, open ground")
SPOT_L = (-2510.5, -3372.7)  # 150 yd east of Stinky's spawn, on a flat plateau 83 yd from the nearest creature, far from his path
FB_L = FLOOR.go(1, SPOT_L[0], SPOT_L[1], 147.0, "spot L: 150 yd east of Stinky's spawn, open plateau far from his path")
for (a, b, lo, hi) in [(SPOT_A, (-3464.71, -4120.93), 34, 37), (SPOT_B, (-3464.71, -4120.93), 4.0, 4.2), (SPOT_R, (-3476.86, -4106.74), 2.6, 3.2),
                       (SPOT_L, STINKY_AT, 149, 151), (SPOT_C, AT1667, 6.5, 7.5), (SPOT_C, AT302, 9.0, 10.0)]:
    assert lo <= math.hypot(a[0] - b[0], a[1] - b[1]) <= hi, (a, b)

# a rows world: the rows package sets ai_name EventAI on Stinky, Jaina, Tabetha and Emberstrife (Balos and Tervosh had it), so each
# answers CreatureEventAI; AggressorAI or ReactorAI (no ai_name, `CreatureAISelector.cpp:81-99`) is a world without the package
ROWS_AI = ["CreatureEventAI"]
CLS_TERV = ("npc_archmage_tervoshAI", ["CreatureEventAI"])
CLS_JAINA = ("npc_lady_jaina_proudmooreAI", ROWS_AI)
CLS_STINKY = ("npc_stinky_ignatzAI", ROWS_AI)
CLS_TAB = ("npc_tabethaAI", ROWS_AI)
CLS_EMB = ("npc_emberstrifeAI", ROWS_AI)
CLS_BAL = ("npc_balos_jackenAI", ROWS_AI)

TXT = {  # the monster-say / monster-emote record: a plain-find pattern per text (benilla's texts and speakers are unverified)
    "tv": "Go with grace",
    "s0": "get started",
    "s8": "not here",
    "s16a": "Ah!",
    "s16b": "collect it",
    "s18": "get out of here",
    "s24": "make it from",
    "bj": "surrender",
    "em": "killing frenzy",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_DT = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtDies = 0 trtBC = 0 "
    # the record: monster says and emotes (time of the first hearing, count, speaker), the `.gps` parse, the "X dies." lines, the blows of One's on the
    # unit named in trtBN (the time of the last one and their count) and the blows of that unit's on One
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM', "
    "'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES', "
    "'CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS', 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_MISSES' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then "
    "if string.find(tostring(arg1), ' dies.', 1, true) then trtDies = (trtDies or 0) + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then "
    "if trtBN and string.find(tostring(arg1), trtBN, 1, true) then trtBL = GetTime() trtBC = (trtBC or 0) + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS' or event == 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_MISSES' then "
    "if trtBN and string.find(tostring(arg1), trtBN, 1, true) then trtBY = GetTime() end "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtDies = 0 trtBC = 0 trtBL = nil trtBY = nil trtBN = nil return 'watch' end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'dt say' .. k .. '=none' end if not b then return 'dt say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'dt say' .. k .. '=ok dt=' .. string.format('%.1f', d) .. ' spk=' .. tostring(trtSpk[k]) end "
    "return 'dt say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    # a unit as One sees it: the selected unit is the name (or contains it, with sub), alive, (near: within 11 yd), in or out of combat. Alive is read by
    # the health: UnitIsDead also reads stand state 7 as dead
    "function trtunit(n, near, sub) local u = UnitName('target') if not u then return 'dt unit=wrong nil' end "
    "if not ((sub and string.find(u, n, 1, true)) or u == n) then return 'dt unit=wrong ' .. u end "
    "if UnitHealth('target') <= 0 then return 'dt unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'dt unit=far' end "
    "return 'dt unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    "function trtig() local n = UnitName('target') return n ~= nil and string.find(n, 'Ignatz', 1, true) ~= nil end "
    # the dialogs: the open frame's quest titles (the gossip lists give 2 values per quest, benilla), the gossip page's text and options
    "function trtlist() local out = '' if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then "
    "for i = 1, GetNumAvailableQuests() do out = out .. '[' .. tostring(GetAvailableTitle(i)) .. ']' end "
    "for i = 1, GetNumActiveQuests() do out = out .. '{' .. tostring(GetActiveTitle(i)) .. '}' end return 'frame=greeting ' .. out end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do out = out .. '[' .. tostring(a[i]) .. ']' end "
    "local b = { GetGossipActiveQuests() } for i = 1, table.getn(b), 2 do out = out .. '{' .. tostring(b[i]) .. '}' end return 'frame=gossip ' .. out end "
    "if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then return 'frame=detail [' .. tostring(GetTitleText()) .. ']' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then return 'frame=progress [' .. tostring(GetTitleText()) .. ']' end "
    "if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then return 'frame=reward [' .. tostring(GetTitleText()) .. ']' end "
    "return 'frame=none' end "
    "function trtgp() if not (GossipFrame and GossipFrame:IsVisible()) then return 'gp=none' end "
    "local t = tostring(GetGossipText()) local o = { GetGossipOptions() } local s = '' local n = 0 "
    "for i = 1, table.getn(o), 2 do n = n + 1 s = s .. '[' .. tostring(o[i]) .. ']' end "
    "return 'gp=<<' .. t .. '>> opts=' .. n .. ' ' .. s end "
    "function trtread() return 'dt ' .. trtlist() .. ' ' .. trtgp() end "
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
    # the count of an item in the bags (benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # a fight's swing tick: the unit named nm is picked by name, and the swing is started again within 9.9 yd (CheckInteractDistance 3) while no blow of
    # One's has named it for 4 s, at most once in 2.5 s (a swing from beyond reach is refused, a started one can stop on a target change)
    "function trtsw(nm) trtBN = nm if UnitName('target') ~= nm or UnitHealth('target') <= 0 then TargetByName(nm, true) end "
    "if UnitName('target') == nm and UnitHealth('target') > 0 and CheckInteractDistance('target', 3) and GetTime() - (trtBL or 0) >= 4 "
    "and GetTime() - (trtSwT or 0) >= 2.5 then trtSwT = GetTime() AttackTarget() end return false end "
    # Stinky as the escort's player follows him: selected (by Ignatz), alive, followed (a tick; false = go on). With df the tick also defends him: when
    # he is in combat One takes his target, else the nearest enemy that is in combat, follows it and starts the swing once per target, only within
    # 9.9 yd, until it is dead, then follows Stinky again. With aoe a foe of his that has been fought for 3 s gets the named FALLBACK blow
    # (`.aoedamage 20000 30`, the player's valid targets only: Stinky is friendly), at most once in 5 s. With ns the tick never swings (a swing from
    # 9.9 yd is out of melee reach and refused on a foe still running in)
    "function trtks(df, aoe, ns) if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then "
    "FollowUnit('target') if not ns and not trtDs and CheckInteractDistance('target', 3) then trtDs = true AttackTarget() end "
    "if aoe and GetTime() - (trtDf0 or GetTime()) >= 3 and GetTime() - (trtAoe or 0) >= 5 then "
    "trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 SendChatMessage('.aoedamage 20000 30', 'SAY') end return false end "
    "trtDf = nil trtDs = nil end "
    "if not trtig() then TargetByName('\"Stinky\" Ignatz') return false end "
    "if UnitHealth('target') <= 0 then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0) then TargetNearestEnemy() end "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and UnitAffectingCombat('target') then "
    "trtDf = true trtDf0 = GetTime() trtDs = nil trtDN = (trtDN or 0) + 1 FollowUnit('target') return false end TargetByName('\"Stinky\" Ignatz') end "
    "FollowUnit('target') return false end "
    "return 'dt helpers'")

ROWS_NOTE = ("The rows run needs the rows package 20261118310000 and its fix 20261118340000 (Balos Jacken's range event loads only with it), which `depends` names: it writes the module's behaviour as rows, so every step is judged on "
             "both modes, and a quote's `Dn` names the SHEET's D-row (the world without the module and without rows) that the package closes. Hello2 of dt-jaina-talk (JA2) "
             "also needs the rows package 20261118460000: it sends the prepared quest window by a gossip option of type 20 (the core loads that type since "
             "32f6b65ad), so Hello2 is judged on both modes. The divergences the package "
             "leaves are not judged: the ms steps of Tervosh's show and of the escort's points 16 and 18 come up to one map update late on rows (every window "
             "here is whole seconds wide, so that tolerance needs no window change); Jaina's Blizzard on a neutral unit (JA8 is not judged); the Mana Rift's "
             "refresh (TB3-TB7 are not covered); the guards' stop before the salute (TV6 is a shot of the salute, not of the movement); Balos between 20.0 "
             "and 21 % without a hit (the FALLBACK `.damage` is a hit).")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-dustwallow-marsh loaded: the module's AI of Archmage Tervosh, Lady Jaina Proudmoore, "
    "\"Stinky\" Ignatz (an escort), Tabetha, Emberstrife and Balos Jacken, the Sentry Point area trigger and the Unforged Seal) and on a rows world (rows run: i3 / w1, "
    "the module not loaded and the rows package applied: the NPCs run its rows). " + ROWS_NOTE + " The world picks the mode; the card neither cleans nor switches it, and the Setup records the subject's AI class as the "
    "world proof (W2). Quote keys: dm = modules/mod-zone-dustwallow-marsh/src/dustwallow_marsh.cpp at the SHEET's base, fix = the same file at the module fix eb576216e, esc = src/game/AI/ScriptedEscortAI.cpp, "
    "w0510 = sql/database_updates/world/20260510092659_world.sql, cre = sql/base/tw_world_creature.sql, swp = sql/base/tw_world_script_waypoint.sql, "
    "stp = sql/base/tw_world_spell_target_position.sql, pl = src/game/Player.cpp; the rows of SHEET 1 (W, TV, JA, ST, TB, EM, BJ) and the D table are cited in the quotes. "
    "Setup is the shortest legal way to the subject: one hop (`.go creature`), god mode, the premises and the AI read; the dialogs, the accepts, the follow, the fights and the "
    "turn-ins are a player's, GM off. A quest's server state is read by `.quest status` (never `.quest complete` as a premise), the client's quest log beside it; the dialog "
    "frames, the gossip pages, the texts, the speakers and the combat log's lines as benilla shows them are unverified until a first run, and every gossip read records the page "
    "text (the core drops a gossip menu whose npc_text row is missing and the client then shows the fallback page): a page is judged by a substring. A read of a spawn, a despawn "
    "or an object comes after `.gm off` and at least 2 s (a GM is sent what a player is not, and the client drops it at the next visibility pass). Every window hangs on a "
    "mark set inside its own step; a chat forbid has a `.gps` reply inside its window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"
FIXES = ("Module defects of SHEET 8.2 that a player meets in play are fixed in the module (eb576216e, merged into the line), and the rows package copies each fix: item 1 (the Sentry Point "
         "trigger seeks Tervosh around the player, so a second player entering from the far side summons a second one), item 2 (Balos' reset timer subtracts before it compares and "
         "can wrap, so he stays friendly), item 3 (Balos never picks a new target and never evades), "
         "item 4 (the autograph option is hidden on the prepared-quest branch), item 5 (Stinky turns escort-coloured before a start that is refused), item 6 (the Mana Surges event "
         "is once per server). A step that judges a fixed behaviour is expected green on both modes. SHEET 8.2 names no crash-class defect here (no timer keeps a raw pointer); its trivial and doc items 7-11 stay notes. ")


def pick_sub(sub, every=0.5, mx=16):
    """Select a unit whose name contains `sub` (a plain find): the client prints Stinky with quotes, \"Stinky\" Ignatz. The pick names him whole
    (TargetByName matches from the name's start)."""
    return until("if not (UnitName('target') and string.find(UnitName('target'), '%s', 1, true)) then TargetByName('%s') return false end return true"
                 % (sub, PICK_NAME.get(sub, sub)),
                 every=every, mx=mx)


CLOSE_DLG = lua("CloseQuest() CloseGossip() return 'dt closed'", "the player closes the dialog")


def setup_acts(first_hop, what):
    return [mark("s0"), say(".gm on"), w(1),
            lua(LUA_DT, "the card's Lua helpers: the monster-say record, the dialogs, the follow and the swing ticks"),
            lua("return trtwatch()", "the monster-say record, the combat log's lines and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(first_hop, "FALLBACK, setup: the one hop to %s (no game_tele names the place)" % what), w(8)]


def respawn_fallback(name, why):
    """The subject is selected by name; a dead one (a corpse an earlier card left) is brought back once by `.respawn` (recorded)."""
    return [lua("TargetByName('%s', true) return 'dt pre'" % esc(name), "the subject by name (a frame late)"), w(0.5),
            lua("if UnitName('target') ~= '%s' or UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'dt respawn=fallback' end return 'dt respawn=none'"
                % esc(name), "FALLBACK, setup: %s; recorded" % why), w(3)]


def unit_check(tag, name, why, near=False):
    return unit_premise(tag, name, why, near=near)


def clear_acts(radius, why):
    """The Setup's clear: one `.aoedamage` from the subject's spot, the count of "X dies." lines read after it."""
    return [lua("trtDies = 0 return 'dt dies armed'", "the death count restarts"),
            say(".gm off", "GM off for the clear: a GM is neutral to every unit (`Object.cpp:3515-3516`), so his `.aoedamage` would hit the friendly subject too"), w(1),
            say(".aoedamage 20000 %d" % radius, "FALLBACK, the trash: %s (named; a player's valid targets only, the friendly subject is untouched)" % why), w(3),
            say(".gm on", "GM on again for the rest of the Setup"), w(1)] + \
           lread("cl", "return 'dt cleared dies=' .. (trtDies or 0)", "a record, not judged: how many \"X dies.\" lines the clear made")


def setup_subject(text, guid, at, name, cls, who, row_note, sub=False, flags=None, faction=None, respawn=False, clear=None, record_info=True, lead=ONE):
    """The Setup of a one-subject card: god mode, the hop, the place read, the pick of the subject, its premises, the W2 read, GM off + 2 s."""
    acts = setup_acts(".go creature %d" % guid, who)
    acts += here("sp", at[0], at[1], at[2], 15, "the place read after the hop: the lead on the subject's level, within reach")
    if respawn:
        acts += respawn_fallback(name, "the subject is not there or dead (an earlier card's kill, back only after its respawn time): `.respawn` brings it back")
    if clear:
        acts += clear_acts(clear[0], clear[1])
    acts += [pick_sub(name) if sub else pick(name, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', false, %s)" % (esc(name), "true" if sub else "nil"), "the subject: alive and out of combat")
    if record_info:
        acts += npc_info("ni", "the subject's flags and faction before the card acts")
    acts += aiinfo_read("ai", "the selected %s" % who)
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [here_check("sp", "same-level: the hop put the lead on the subject's level (|dz| < 3 yd) within 15 yd (2D) of its spawn (`.go creature`, `cre`); otherwise cannot judge"),
           unit_premise("v0", name, "the subject stands at its spawn", near=False)]
    if record_info:
        if flags is not None:
            chk.append(E("npcFlags: %d." % flags, "chat", after="ni", before="nie", mn=1, premise=True,
                         quote="at rest the subject has npc flags %d (`w0510`); otherwise the card cannot be judged" % flags))
        if faction is not None:
            chk.append(E("Faction: %d." % faction, "chat", after="ni", before="nie", mn=1, premise=True,
                         quote="at rest the subject has faction %d (`w0510`); otherwise the card cannot be judged" % faction))
        chk.append(E("Faction: ", "chat", after="ni", before="nie", mn=1, premise=True,
                     quote="the subject's `.npc info` reply is in the chat log (its flags and faction, recorded)"))
    chk += aiinfo_checks("ai", cls, who, row_note)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def status_ok(tag, qid, state, quote, rewarded=None):
    t = "Quest ID: %d - [%s]" % (qid, state)
    if rewarded is not None:
        t += " - Rewarded: %s" % rewarded
    return E(t, "chat", after=tag, before=tag + "e", mn=1, quote=quote)


def accept_acts(guid, name_pick, title, qlabel, sub=False, tag_prefix=""):
    """The player's accept: the pick, the click on the giver by its database guid, the dialog's record, Accept pressed (the clock trtAcc)."""
    return [lua("trtAcc = nil return trtwatch()", "the record is armed afresh at the accept (no earlier run's clock is left)"),
            name_pick, w(0.5), click(guid, "the player's click on the giver opens his dialog"), w(1.5)] + \
           lread("dm", "return trtread()", "a record, not judged: the dialog's frame, quest titles, page text and options (benilla's quest frames are unverified)") + \
           [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % title, every=2, mx=10, mk="acc",
                  c="the player presses Accept on %s (the clock trtAcc is the accept)" % qlabel), w(0.5)] + \
           lread("ap", "return trtAcc and 'dt accept=pressed' or 'dt accept=none'", "the accept was pressed on the dialog (the flow, not the dialog's text)")


# ---------------------------------------------------------------------------------------------------------------------------------------- dt-sentry
def card_sentry():
    S = step_marks(["Accept", "GM", "In", "Reward", "Wait"])
    # Setup: the Theramore Tervosh (W2), then Samaul.
    acts = setup_acts(".go creature %d" % TERV_G, "the Theramore Archmage Tervosh (the Citadel's one: the same AI and reward hook as the summoned one)")
    acts += here("sp", TERV_AT[0], TERV_AT[1], TERV_AT[2], 15, "the place read after the hop: the lead on Tervosh's level, within reach")
    acts += [pick(TERV, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', false)" % TERV, "Tervosh: alive and out of combat")
    acts += aiinfo_read("ai", "the selected Archmage Tervosh")
    acts += [clear_target(), w(0.5), say(".go creature %d" % SAMAUL_G, "FALLBACK, setup: the second hop, to Samaul in Theramore (no game_tele names the place)"), w(8)]
    acts += here("sq", SAMAUL_AT[0], SAMAUL_AT[1], SAMAUL_AT[2], 15, "the place read after the second hop: the lead on Samaul's level, within reach")
    acts += [pick(SAMAUL, every=0.5, mx=16), w(0.5)]
    acts += lread("v1", "return trtunit('%s', false)" % SAMAUL, "Samaul: alive and out of combat")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [here_check("sp", "same-level: the hop put the lead on Tervosh's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 30640 (`cre`); otherwise cannot judge"),
           here_check("sq", "same-level: the second hop put the lead on Samaul's level within 15 yd (2D) of his spawn 30648 (`cre`); otherwise cannot judge"),
           unit_premise("v0", TERV, "level 38, faction 1077, `w0510`"),
           unit_premise("v1", SAMAUL, "the giver of 1265, `cre`")]
    chk += aiinfo_checks("ai", CLS_TERV, "Archmage Tervosh", "CreatureEventAI from his rows (EventAI 496702: flee at 15 %)")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to the Theramore Tervosh (his AI class read, W2), one to Samaul, GM off", acts, chk, control=True)

    # Accept: 1265 from Samaul.
    acts = accept_acts(SAMAUL_G, pick(SAMAUL, every=0.5, mx=16), "The Missing Diplomat", "1265 \"The Missing Diplomat\"")
    acts += status_read("qs", Q_SENTRY, "the quest as the server holds it after the accept (INCOMPLETE: an event quest has no objective count, open check 6.8)")
    acts += [CLOSE_DLG, w(1)]
    chk = [E("dt accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="Samaul's dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the accept was not played"),
           status_ok("qs", Q_SENTRY, "INCOMPLETE", "the server holds 1265 as INCOMPLETE after the accept (`.quest status`, `cmd:4276`; open check 6.8)")]
    s_acc = Step("Accept", "One accepts 1265 from Samaul: the server holds it INCOMPLETE", acts, chk, timeout=90)

    # GM: a GM in the trigger does nothing (TV2).
    acts = [say(".gm on", "FALLBACK, TV2: a GM walks through the trigger"), w(1),
            say(FB_A, "FALLBACK, named: the hop to spot A, 35 yd south-east of the trigger on the guards' path (no player way brings a GM there)"), w(8),
            mark("g0"), walk(SPOT_B[0], SPOT_B[1], "TV2: the GM walks up the ramp to spot B, 4.1 yd from the trigger's centre and 22.8 yd from Tervosh's summon point"),
            walk(SPOT_C[0], SPOT_C[1], "and on to spot C: he leaves trigger 302 inside 1667, where the client sends 1667"), mark("g")]
    acts += from_point("gb", AT1667[0], AT1667[1], "the premise that the GM stands in the trigger's radius")
    acts += lread("gbc", "if not (trtD and trtGX and trtGY) then return 'dt gb out' end local e = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                  "return trtD <= 9 and e > 8 and 'dt gb in' or 'dt gb out'" % AT302, "the premise: the GM stood inside 1667 and outside 302")
    acts += [w(8)]
    acts += status_read("gq", Q_SENTRY, "TV2: the quest as the server holds it after the GM's walk (still INCOMPLETE)")
    acts += [walk(SPOT_A[0], SPOT_A[1], "the GM walks back to spot A"), say(".gm off", "One is a player again: the walk in, the turn-in and the waits are a player's"), w(1),
             say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(2)]
    chk = [E("dt gb in", "lua", after="gbc", before="gbce", mn=1, premise=True,
             quote="the GM stood within the trigger's 9 yd and outside trigger 302's 8 yd (the `.gps` read; spot C is 7.0 yd from 1667's centre and 9.6 yd from 302's), where the client "
                   "sends 1667 (it latches the first containing row of AreaTrigger.dbc, and 302 comes first); otherwise the GM never sent it and the step cannot be judged"),
           status_ok("gq", Q_SENTRY, "INCOMPLETE", "TV2: a GM in the trigger does not complete 1265: the C++ returns false for a GM (`dm:213-216`), the trigger's rows skip a GM too: `.quest status` still says INCOMPLETE"),
           F("seen %d" % TERV_E, "wire", after="g0", before="gqe",
             quote="TV2: and no Tervosh is summoned for a GM: no wire `seen %d` from the walk's start to the end of the status read (a `.quest status` reply is inside the window)" % TERV_E)]
    s_gm = Step("GM", "A GM walks through the Sentry Point trigger: 1265 stays INCOMPLETE and no Tervosh appears (TV2)", acts, chk, timeout=120)

    # In: a player walks in (TV1, TV3, TV5, TV6).
    acts = [mark("x0"), walk(SPOT_B[0], SPOT_B[1], "TV1: the player walks up the ramp to spot B, 4.1 yd from the trigger's centre (inside trigger 302, which the client latches first)"),
            walk(SPOT_C[0], SPOT_C[1], "and on to spot C: he leaves 302 inside 1667 and the client sends 1667, about 1 yd before spot C"),
            mark("x"), lua("trtX = GetTime() return 'dt x clock'", "the clock of the arrival at spot C: the trigger fired just before it"), w(0.5)]
    acts += status_read("xq", Q_SENTRY, "TV1: the quest as the server holds it after the walk in (COMPLETE)")
    acts += [lua("ClearTarget() TargetByName('%s', true) return 'dt pre'" % TERV, "the summoned Tervosh by name (a frame late; within 25 yd of the player)"), w(0.5), FACE,
             until("return GetTime() - trtX >= 4", every=0.25, mx=40, mk="x4", c="One stands in the trigger to 4 s after the arrival: the window of the summon, the arrival cast and the salute closes"),
             lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(0.5), mark("ts"),
             A({"shot": "ts"}, "TV6: the Sentry Point Guards within 10 yd stop, face Tervosh and salute (by eyes), at about x + 5")]
    acts += [say(".npc aiinfo", "FALLBACK, a GM read: recorded, not judged: the AI class of the summoned Tervosh (the selection, if the pick found him)"), w(2)]
    chk = [status_ok("xq", Q_SENTRY, "COMPLETE", "TV1: a living, non-GM player with 1265 INCOMPLETE in the trigger completes it (`dm:211-221`, `misc:808`, `CompleteQuest`): `.quest status` says COMPLETE; D1: "
                                               "closed by the rows package, the same on rows"),
           E("seen %d" % TERV_E, "wire", after="x0", before="x4", mn=1,
             quote="TV3: Tervosh is summoned at the fixed point (-3476.86 -4106.74, `dm:223-238`): a wire `seen %d` from the walk's start to 4 s after the arrival, GM off for 2 s or more before it "
                   "(lesson a); D2: closed by the rows package, the same on rows" % TERV_E),
           E("spell 7141 by %d" % TERV_E, "wire", any_=["start 7141 by %d" % TERV_E, "aura+ %d 7141" % TERV_E], after="x0", before="x4", mn=1,
             quote="TV5: about 2 s after the summon he casts 7141 on himself (`dm:112-121`): a wire cast of 7141 by %d in the same window; D2" % TERV_E),
           EYES("ts", "TV6: each living Sentry Point Guard 5085 out of combat within 10 yd stops, faces Tervosh and salutes (`dm:122-150`): read by eyes at x + 5 (an emote is not in the wire log); D2")]
    s_in = Step("In", "One walks into the Sentry Point trigger: 1265 completes, Tervosh is summoned, casts 7141 and the guards salute (TV1, TV3, TV5, TV6)", acts, chk, timeout=120)

    # Reward: the turn-in to the summoned Tervosh (TV12, TV13).
    acts = [walk(SPOT_R[0], SPOT_R[1], "the player steps beside Tervosh's summon point, 2.9 yd from it (a click reaches 5.6 yd)"), w(0.5),
            lua("TargetByName('%s', true) return 'dt pre'" % TERV, "the summoned Tervosh by name (a frame late)"), w(0.5),
            lua("if not (UnitName('target') == '%s' and UnitHealth('target') > 0 and CheckInteractDistance('target', 2)) then SendChatMessage('.gm on', 'SAY') "
                "SendChatMessage('.go creature %d', 'SAY') SendChatMessage('.gm off', 'SAY') SendChatMessage('.gm visible on', 'SAY') return 'dt tervhop=fallback' end return 'dt tervhop=none'"
                % (TERV, TERV_G),
                "FALLBACK, named (TV16): no summoned Tervosh within reach (none was summoned), so a GM goes to the Theramore Tervosh, who has the same AI and hook; recorded"), w(10),
            click(TERV, "TV12: the player clicks Archmage Tervosh (the summoned one by name; the Citadel's after the FALLBACK hop): his dialog opens"), w(1.5)]
    acts += lread("dm2", "return trtread()", "a record, not judged: the dialog's frame, quest titles, page text and options")
    acts += [until("local r = trtturnin('The Missing Diplomat') if r == 'reward' then trtR = GetTime() end return r == 'reward'", every=2, mx=12, mk="r",
                   c="the player works the dialog of 1265 to the reward (before x + 50, while the summoned Tervosh waits)"), w(1)]
    acts += lread("tv1", "return trtsayat('tv', trtR, -1, 6)", "TV12: the say of Tervosh in r .. r + 5 (the text and speaker are benilla's, unverified)")
    acts += [w(5)]
    acts += status_read("rs", Q_SENTRY, "TV12: the quest as the server holds it after the turn-in (rewarded)")
    acts += [CLOSE_DLG, w(1)]
    chk = [E("dt saytv=ok", "lua", after="tv1", before="tv1e", mn=1,
             quote="TV12: 1265 turned in to a Tervosh with this AI: he says \"Go with grace, and may the Lady's magic protect you.\" (-1999914, `dm:185-204`, `pl:15325-15338`): the record holds it "
                   "within r .. r + 6 s (benilla's text unverified); D3: closed by the rows package, the same on rows"),
           E("aura+ player 7120", "wire", after="r", within=6, mn=1,
             quote="TV13: and a triggered cast of 7120, Proudmoore's Defense, lands on the player (`dm:199`): wire `aura+ player 7120` in r .. r + 6; D3"),
           status_ok("rs", Q_SENTRY, "COMPLETE", "the turn-in rewarded 1265 (the core's reward, `rel`): `.quest status` says Rewarded: Yes", rewarded="Yes")]
    s_rew = Step("Reward", "One turns 1265 in to Tervosh: his say and Proudmoore's Defense 7120 on One (TV12, TV13)", acts, chk, timeout=150)

    # Wait: the end of the show (TV7, TV8).
    acts = [until("return GetTime() - trtX >= 58", every=0.5, mx=240, mk="w58", c="One waits at Tervosh's side to 58 s after the arrival (the show lasts 60 s after the summon)"),
            until("return GetTime() - trtX >= 72", every=0.5, mx=60, mk="w72", c="and to 72 s: the cast of 7077 and the unsummon 2 s later are inside this window")]
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E("spell 7077 by %d" % TERV_E, "wire", any_=["start 7077 by %d" % TERV_E, "aura+ %d 7077" % TERV_E], after="w58", before="w72", mn=1,
             quote="TV7: after 60 s of waiting he casts 7077 (`dm:151-163`): a wire cast of 7077 by %d in x + 58 .. x + 72 (x is the arrival, about 1.5 s after the summon); D2" % TERV_E),
           E("gone %d" % TERV_E, "wire", after="w58", before="w72", mn=1,
             quote="TV8: and 2 s later he is unsummoned (`dm:164-176`): wire `gone %d` in the same window; D2" % TERV_E),
           F("dt clock off", "lua", after="w58", before="pge", premise=True, quote="the window ran on the card's clock (a `.gps` reply is inside it)")]
    s_wait = Step("Wait", "One waits for the end of the show: Tervosh casts 7077 and is unsummoned (TV7, TV8)", acts, chk, timeout=200)

    steps = finish(setup, [s_acc, s_gm, s_in, s_rew, s_wait])
    assert [s.name for s in steps[1:]] == list(S)
    add("dt-sentry", "Sentry-Point",
        "Dustwallow Marsh: One accepts 1265, a GM in the Sentry Point trigger does nothing, One walking in completes it and Tervosh's show runs, the turn-in (W2, TV1-TV3, TV5, TV7, TV8, TV12, TV13)",
        steps, 330, SETUP_WHY, "the guards at Sentry Point are friendly (faction 150) and nothing hostile stands within 45 yd of the spots", ONE,
        "One (Alliance): 1265 is Alliance only (RequiredRaces 589); Samaul and Tervosh are Theramore NPCs",
        {},
        {"quests_rewarded": [1264], "quests_absent": [Q_SENTRY]},
        ["ORDER ON ONE WORLD: leave 80 s between two runs of this card (the summoned Tervosh waits 60 s and is unsummoned 2 s later; a run inside that time finds him and takes the "
         "'found' branch, no new summon), and no other card shares Tervosh's summon. Measures W2, TV1, TV2, TV3, TV5, TV7, TV8, TV12, TV13 and a shot for TV6 (SHEET 5: Setup, Accept, GM, In, "
         "Reward, Wait; Samaul 4964, Tervosh 4967, the trigger 1667, the quest 1265). FALLBACKs: the hops, god mode, the reads (`.npc aiinfo`, `.gps`, `.quest status`), the GM's hop to spot A "
         "(TV2), and in Reward, only where no summoned Tervosh is within reach, a hop to the Theramore Tervosh (TV16: the same AI and hook), so the click acts and the run ends instead of "
         "stopping. The dialogs, the walks, the turn-in and the waits are a player's. Deviations from the SHEET text: the windows hang on the marks x0 (the walk's start) and x4 (4 s after the "
         "arrival), since the trigger fires just before the arrival at spot C; the cast of 7077 and the unsummon are judged in x + 58 .. x + 72 (the SHEET's x + 60 .. x + 70 and x + 62 .. x + 72 "
         "widened by that lag); the turn-in is read through the Lua record of the say (benilla's text unverified). SPOT B: -3462.0 -4124.0 is on the terrace (z 17.1, a ramp from z 11.7 at the "
         "guards' path); SPOT C (-3469.0 -4115.4, beyond spot B on the same terrace) is inside 1667 and outside trigger 302 (radius 8, nearly over 1667 and first in AreaTrigger.dbc): the "
         "client latches the first trigger that contains it, so both walks go through B to C, and 1667 is sent where they leave 302; SPOT R, 2.9 yd from the summon point, replaces the SHEET's 5.9 yd one (a click reaches 5.6 yd). ROWS: every step is judged on both modes (the rows package 20261118310000). Tervosh's show runs up to one map update late on rows (its windows are whole seconds wide, so no window changes), and TV6's shot judges the salute, not whether a walking guard stops first (on rows it keeps walking). KNOWN FAILS: none; D4 (Tervosh's own fight) has no card step. Item 1 of SHEET 8.2 (the trigger seeks Tervosh around the player, so a second player from the far side summons a second one, TV11) is fixed (`fix:237-249`) and no step of this card meets it: the lone lead's 1265 is complete after the first entry and a second entry returns at once. " + FIXES + "About 5 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- dt-jaina-talk
def gp_page(tag, text, label):
    """The page of the gossip frame by a substring of its text, tolerant: the line records the whole page."""
    return E(text, "lua", after=tag, before=tag + "e", mn=1, quote=label)


def card_jaina_talk():
    S = step_marks(["Hello2", "Hello2b", "Hello3", "Hello3b", "Sign", "Hello1"])
    acts = setup_acts(".go creature %d" % JAINA_G, "Lady Jaina Proudmoore at the top of the Foothold Citadel")
    acts += here("sp", JAINA_AT[0], JAINA_AT[1], JAINA_AT[2], 15, "the place read after the hop: the lead on Jaina's level, within reach")
    acts += [pick(JAINA, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', false)" % JAINA, "Jaina: alive and out of combat")
    acts += npc_info("ni", "Jaina's flags and faction")
    acts += aiinfo_read("ai", "the selected Jaina")
    acts += [clear_target(), w(0.5), SELF, w(0.5),
             lua("local n = trtcount(18642) if n > 0 then SendChatMessage('.additem 18642 -' .. n, 'SAY') return 'dt item=removed ' .. n end return 'dt item=none'",
                 "FALLBACK, named: the Autograph 18642 left by an earlier run is removed (a negative `.additem` count), so the card starts with none; recorded"), w(2)]
    acts += lread("it", "return 'dt item18642=' .. trtcount(18642)", "the premise: no item 18642 in the bags")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [here_check("sp", "same-level: the hop put the lead on Jaina's level within 15 yd (2D) of her spawn 7895 (`cre`); otherwise cannot judge"),
           unit_premise("v0", JAINA, "level 63, faction 1096, friendly to the Alliance, `w0510`"),
           E("npcFlags: 3.", "chat", after="ni", before="nie", mn=1, premise=True, quote="at rest Jaina has npc flags 3 (gossip and quest giver, `w0510`); otherwise cannot judge"),
           E("dt item18642=0", "lua", after="it", before="ite", mn=1, premise=True, quote="no item 18642 is in the bags before the card plays (lab question 7.3); otherwise the autograph step cannot be judged")]
    chk += aiinfo_checks("ai", CLS_JAINA, "Lady Jaina Proudmoore", "CreatureEventAI, the ai_name the rows package 20261118310000 gives her")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to Jaina, her flags and AI class read (W2), item 18642 absent, GM off", acts, chk, control=True)

    def open_jaina(tag, why):
        return [CLOSE_DLG, w(1), pick(JAINA, every=0.5, mx=16), w(0.5), mark(tag), click(JAINA_G, "the player's click on Jaina opens her dialog (%s)" % why), w(1.5)] + \
               lread(tag + "r", "return trtread()", "the dialog as the client shows it: the frame, the quest titles, the page text and the options (recorded)")

    # Hello2: the prepared quest window (JA2).
    acts = [mark("h2")] + open_jaina("h2o", "1324 is rewarded, 1267 is not: the prepared-quest branch") [1:]
    chk = [E("dt frame=reward [", "lua", any_=["dt frame=progress ["], after="h2or", before="h2ore", mn=1,
             quote="JA2: with 1324 rewarded and 1267 not taken Jaina sends the prepared quest window (`dm:392-393`, `fix:426`, `SendPreparedQuest`): 1267 is auto-complete (Method 0), so "
                   "`PrepareQuestMenu` lists it as completable (`pl:14497`) and the single item opens the turn-in, not the quest details: the reward frame (no request-items text "
                   "is shown for a quest with no items that can be rewarded, `GossipDef.cpp:783`) or the progress frame, never a gossip frame (the frame's title is benilla's, "
                   "recorded in the line); the same on rows: a gossip option of type 20 under the same conditions (1324 complete or rewarded, 1267 not complete, 558 not incomplete) sends the prepared quest (D5, rows package 20261118460000)")]
    s_h2 = Step("Hello2", "One opens Jaina's dialog with 1324 rewarded and 1267 not taken: the quest window of 1267 (JA2)", acts + [CLOSE_DLG, w(1)], chk, timeout=60)

    # Hello2b: with 558 INCOMPLETE the prepared branch shows page 3157 with the quest and the option (item 4, fixed).
    acts = [SELF, w(0.5), say(".quest add 558", "FALLBACK, named: 558 \"Jaina's Autograph\" needs Children's Week (its giver is the orphan of the event), so a GM adds it; recorded"), w(1.5)]
    acts += status_read("q58", Q_AUTO, "the premise: 558 is INCOMPLETE after the FALLBACK")
    acts += open_jaina("h2b", "558 INCOMPLETE, 1324 rewarded, 1267 not taken: the prepared-quest branch with the autograph option")
    acts += [until("local r = trtturnin('The Missing Diplomat') if r == 'none' then r = trtaccept('The Missing Diplomat') end "
                   "if r == 'reward' or r == 'accepted' then trtAcc = GetTime() end return r == 'reward' or r == 'accepted'", every=2, mx=12, mk="acc",
                   c="the player takes 1267, an auto-complete quest: from the gossip list (as an active quest it goes to the reward, as an available one to the details and Accept), "
                     "or from the quest window an unfixed module sends (the reward); either way it ends COMPLETE"), w(1)]
    acts += status_read("q67", Q_JAINA, "the quest as the server holds it after the dialog (COMPLETE: rewarded after the reward frame, not rewarded after an accept; recorded)")
    acts += [CLOSE_DLG, w(1), SELF, w(0.5), say(".quest remove 558", "FALLBACK, named: 558 is taken away again, so Hello3 reads the page without the option (JA4's negative); recorded"), w(1.5)]
    chk = [E("Quest ID: 558 - [INCOMPLETE]", "chat", after="q58", before="q58e", mn=1, premise=True,
             quote="558 is INCOMPLETE after the FALLBACK `.quest add`; otherwise the option cannot be judged"),
           gp_page("h2br", "I welcome you to Theramore", "JA4 with item 4 FIXED (SHEET 8.2): on the prepared-quest branch with 558 INCOMPLETE Jaina sends page 3157 with the quest menu, so the "
                    "gossip page's text starts \"I welcome you to Theramore\" (`nt:54`, 5505; the page text is benilla's, recorded); the fixed branch: `fix:420-424`; D5, D6: closed by the rows package, the same on rows"),
           gp_page("h2br", "frame=gossip ", "and the dialog is the gossip frame (the unfixed module's quest window is not)"),
           gp_page("h2br", "The Missing Diplomat", "and its quest menu lists 1267 (`PrepareQuestMenu` lists the auto-complete quest as completable, so benilla may put it in the "
                   "active or the available list: the title is judged in either, recorded)"),
           gp_page("h2br", "rather silly", "and the option \"I know this is rather silly but i have a young ward who is a bit shy and would like your autograph.\" is shown (`dm:386-387`, `fix:414-415` on this branch, item 4 fixed); D6: closed by the rows package, the same on rows"),
           E("Quest ID: %d - [COMPLETE]" % Q_JAINA, "chat", after="q67", before="q67e", mn=1,
             quote="the dialog leaves 1267 COMPLETE (an auto-complete quest: the reward frame rewards it, an accept completes it at once, `CanCompleteQuest`; whether it is rewarded "
                   "depends on the list benilla puts it in, recorded); Hello3 needs only COMPLETE (`dm:390`)")]
    s_h2b = Step("Hello2b", "With 558 INCOMPLETE the prepared-quest branch shows page 3157, the quest and the autograph option; One takes 1267 (JA4, item 4 fixed)", acts, chk, timeout=120)

    # Hello3: page 3158, no option (JA3, JA4 negative).
    acts = open_jaina("h3", "1267 complete, 558 not in the log")
    chk = [gp_page("h3r", "Hendel is in our custody", "JA3: with 1267 complete Jaina's gossip page starts \"Hendel is in our custody now\" (`dm:390-391`, `nt:54`, 5506; the page text is benilla's, "
                   "recorded); D5: closed by the rows package, the same on rows"),
           E("opts=0 ", "lua", after="h3r", before="h3re", mn=1,
             quote="JA4: with 558 not in the log there is no gossip option (`dm:386-387` adds it only for 558 INCOMPLETE); rows have none either")]
    s_h3 = Step("Hello3", "One opens Jaina's dialog with 1267 complete: page 3158, no option (JA3, JA4)", acts + [CLOSE_DLG, w(1)], chk, timeout=60)

    # Hello3b: the option (JA4).
    acts = [SELF, w(0.5), say(".quest add 558", "FALLBACK, named: 558 is added again; recorded"), w(1.5)]
    acts += status_read("q58b", Q_AUTO, "the premise: 558 is INCOMPLETE again")
    acts += open_jaina("h4", "1267 complete, 558 INCOMPLETE")
    chk = [E("Quest ID: 558 - [INCOMPLETE]", "chat", after="q58b", before="q58be", mn=1, premise=True, quote="558 is INCOMPLETE after the FALLBACK `.quest add`; otherwise cannot judge"),
           gp_page("h4r", "rather silly", "JA4: with 558 INCOMPLETE the gossip page offers the option \"I know this is rather silly ...\" (`dm:386-387`; the option's text is benilla's, recorded); D6: closed by the rows package, the same on rows"),
           E("opts=1 ", "lua", after="h4r", before="h4re", mn=1, quote="and it is the only option: one gossip option")]
    s_h3b = Step("Hello3b", "With 558 INCOMPLETE Jaina's page offers the autograph option (JA4)", acts, chk, timeout=90)

    # Sign: the option (JA5).
    acts = [mark("sgn"), lua("SelectGossipOption(1) return 'dt option selected'", "JA5: the player selects the option (the only one)"), w(1.5)]
    acts += lread("pg2", "return trtread()", "the page after the option, as the client shows it (recorded)")
    acts += [w(5)]
    acts += lread("bc", "return 'dt item18642=' .. trtcount(18642)", "JA5: the bag scan after the cast of 23122 (it has a cast time, index 4): the Autograph 18642")
    acts += status_read("q58c", Q_AUTO, "JA5: the quest as the server holds it after the option (COMPLETE)")
    acts += [CLOSE_DLG, w(1)]
    chk = [gp_page("pg2", "very sweet", "JA5: the option's page is 7012, \"Why... that is very sweet of you...\" (`dm:400-408`, `nt:54`, 9665; benilla's text, recorded); D6: closed by the rows package, the same on rows"),
           E("dt item18642=1", "lua", after="bc", before="bce", mn=1,
             quote="JA5: and Jaina's Autograph 23122 puts item 18642 in the bags in s .. s + 7 (the cast time and the bag scan); D6"),
           E("Quest ID: %d - [COMPLETE]" % Q_AUTO, "chat", after="q58c", before="q58ce", mn=1,
             quote="JA5: and 558 is COMPLETE on the server (the item is its objective); D6")]
    s_sign = Step("Sign", "One selects the autograph option: page 7012, item 18642, 558 complete (JA5)", acts, chk, timeout=90)

    # Hello1: 1324 not complete (JA1).
    acts = [SELF, w(0.5), say(".quest remove %d" % Q_JAINA, "FALLBACK, named: 1267 is taken away (`cmd:4158`: the status goes, the rewarded mark is cleared); recorded"), w(1.5),
            say(".quest remove %d" % Q_PREV, "FALLBACK, named: 1324 is taken away too, so Jaina has no quest progress to show; recorded"), w(1.5)]
    acts += status_read("q24", Q_PREV, "the premise: 1324 is gone (no status)")
    acts += open_jaina("h1", "no 1324, no 1267, 558 complete")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [gp_page("h1r", "I welcome you to Theramore", "JA1: with 1324 not complete Jaina's page is 3157, \"I welcome you to Theramore\" (`dm:381-398`, `nt:54`, 5505; the page text is benilla's, "
                   "recorded); D5: closed by the rows package, the same on rows"),
           E("opts=0 ", "lua", after="h1r", before="h1re", mn=1, quote="JA4: with 558 complete there is no option on this page either")]
    s_h1 = Step("Hello1", "One opens Jaina's dialog with no 1324: page 3157, no option (JA1)", acts, chk, timeout=90)

    steps = finish(setup, [s_h2, s_h2b, s_h3, s_h3b, s_sign, s_h1])
    assert [s.name for s in steps[1:]] == list(S)
    exp = []  # rows send the prepared quest window by a gossip option of type 20
    add("dt-jaina-talk", "Jaina",
        "Dustwallow Marsh: Lady Jaina Proudmoore's three pages, the prepared quest window and the autograph option (W2, JA1-JA5)",
        steps, 240, SETUP_WHY, "n/a: nothing hostile stands within the aggro of the Citadel's top (the guards are friendly to One)", ONE,
        "One (Alliance): 1267 and 558 are Alliance; Jaina is friendly to the Alliance (faction 1096)",
        {"i3": exp, "w1": exp} if exp else {},
        {"quests_rewarded": [Q_PREV], "quests_absent": [Q_JAINA, Q_AUTO]},
        ["ORDER ON ONE WORLD: no despawn timer; the card leaves item 18642 in the bags (the next run's Setup removes it) and 1267 / 558 / 1324 as the Hello1 step left them (removed / complete); "
         "it may run any time, also right after dt-jaina-fight, never beside it on one world (her fight with Orko keeps her in combat and her dialog does not open). Measures W2, JA1, JA2, JA3, JA4, JA5 (SHEET 5: Setup, Hello2, Hello3, Hello3b, Sign, Hello1; Jaina 7895, the quests 1267 and 558). "
         "FALLBACKs: the hop, god mode, the reads, the removal of an old item 18642, and the GM's `.quest add 558` / `.quest remove 558` / `.quest remove 1267` / `.quest remove 1324` "
         "(558 needs Children's Week). Every gossip read records the page text (the core shows the fallback page \"Greetings\" when a menu's npc_text row is missing) and is judged by a substring. "
         "Deviation from the SHEET text: a step Hello2b is added between Hello2 and Hello3. Hello2 only opens the dialog and judges the prepared-quest window (JA2) with 558 absent and closes it (1267 is auto-complete, so that window is the turn-in's reward or progress frame, "
         "not the details the SHEET names); Hello2b "
         "adds 558, opens the dialog again and judges the FIXED behaviour of item 4 (SHEET 8.2: on the prepared-quest branch, 1324 rewarded and 1267 not taken, with 558 INCOMPLETE Jaina sends "
         "page 3157 with the quest menu and the autograph option instead of the bare quest window), then takes 1267 (played: a turn-in from the reward frame, or an accept "
         "that completes it at once; the SHEET's \"Rewarded: No\" holds only for the accept) and removes 558 again, so Hello3 keeps the SHEET's "
         "negative read of JA4 (no 558, no option). ROWS: every step is judged on both modes; Hello2 (JA2, D5) needs the rows package 20261118460000 (a gossip option of type 20 sends the prepared quest) and a core with type 20 (32f6b65ad); before them the rows show page 3157, a gossip frame. KNOWN FAILS: none on C++; Hello2b judges item 4 as fixed (`fix:414-426`, merged), so it is expected green on both modes. " + FIXES + "About 4 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- dt-jaina-fight
def card_jaina_fight():
    S = step_marks(["Fight", "End"])
    setup = setup_subject("Setup: god mode, one hop to Jaina, her flags and AI class read (W2), GM off", JAINA_G, JAINA_AT, JAINA, CLS_JAINA, "Lady Jaina Proudmoore",
                          "CreatureEventAI, the ai_name the rows package 20261118310000 gives her", flags=3, lead=ORKO)
    acts = [pick(JAINA, every=0.5, mx=16), w(0.5), mark("f0"),
            lua("trtF0 = GetTime() trtBL = nil trtBC = 0 trtSwT = nil trtBN = '%s' return 'dt f0 clock'" % JAINA, "the fight's clock and the swing state restart"),
            A({"melee": True}, "Orko holds melee with Jaina: he turns to her and walks into reach (a swing from beyond reach is refused)"),
            until("trtsw('%s') return (trtBC or 0) >= 1 or GetTime() - trtF0 >= 40" % JAINA, every=0.5, mx=100, mk="f",
                  c="the swing starts only within 9.9 yd and is started again until a combat-log blow of Orko's names Jaina, at most 40 s"),
            lua("trtF = GetTime() return 'dt f clock'", "the clock of the first blow"),
            until("trtsw('%s') return GetTime() - trtF >= 5" % JAINA, every=0.5, mx=40, mk="f5", c="Orko fights to 5 s after the first blow, then lets go (the first Teleport comes 15 s after the combat starts)"),
            A({"melee": False}, "Orko lets the melee go and stops swinging: a Teleport would otherwise be followed by a walk back to her"),
            until("return GetTime() - trtF >= 21", every=0.5, mx=60, mk="f21", c="Orko stands, in combat (god mode), to 21 s after the first blow: the window of Fireball and Fire Blast closes"),
            *lread("sw", "return 'dt blows=' .. (trtBC or 0)", "a record, not judged: how many of Orko's blows the combat log named on Jaina"),
            until("return GetTime() - trtF >= 75", every=0.5, mx=160, mk="f75", c="Orko stands to 75 s after the first blow: the window of Teleport 20682 closes")]
    acts += from_point("dk", DOCKS[0], DOCKS[1], "the docks point of Teleport 20682 (`stp:43`)")
    acts += lread("dkc", "return trtD and trtD <= 15 and 'dt docks=ok d=' .. string.format('%.1f', trtD) or 'dt docks=off'", "JA9: Orko's distance from the docks point against 15 yd")
    chk = [E("spell 20678 by %d" % JAINA_E, "wire", any_=["spell 20679 by %d" % JAINA_E, "start 20678 by %d" % JAINA_E, "start 20679 by %d" % JAINA_E], after=S["Fight"], before="f21", mn=1,
             quote="JA7: every 3-10 s Jaina casts Fireball 20678 or Fire Blast 20679 on her victim (`dm:341-369`): a wire cast of either by %d from the step's start to 21 s after the first blow "
                   "(the first special comes 3-10 s after the combat starts); D7: closed by the rows package, the same on rows" % JAINA_E),
           E("spell 20682 by %d" % JAINA_E, "wire", any_=["start 20682 by %d" % JAINA_E], after=S["Fight"], before="f75", mn=1,
             quote="JA9: after 15 s, then every 10-30 s, Teleport 20682 on her victim (`dm:320-336`): a wire cast of 20682 by %d from the step's start to f + 75 (the SHEET's f + 14 is widened "
                   "to the step's start: f lags the combat start, which may be Jaina's aggro at GM off); D7" % JAINA_E),
           E("dt docks=ok", "lua", after="dkc", before="dkce", mn=1,
             quote="JA9: and the lead stands within 15 yd (2D) of the docks point (-4018.1 -4525.24, `stp:43`) at f + 76 (the `.gps` read); D7: closed by the rows package, the same on rows")]
    s_f = Step("Fight", "Orko fights Lady Jaina: Fireball or Fire Blast, then Teleport to the docks (JA7, JA9)", acts, chk, timeout=300)
    acts = [say(".gm on", "FALLBACK, cleanup: the lead is left among the docks' hostile guards, so a GM ends the card"), w(1), mark("fe")]
    s_e = Step("End", "Orko becomes a GM again: the card ends", acts, [], timeout=30)
    steps = finish(setup, [s_f, s_e])
    assert [s.name for s in steps[1:]] == list(S)
    add("dt-jaina-fight", "Jaina",
        "Dustwallow Marsh: Orko fights Lady Jaina Proudmoore: Fireball or Fire Blast, then Teleport to the docks (W2, JA7, JA9)",
        steps, 200, SETUP_WHY, "keep: the Theramore guards on the Citadel join the fight (faction hostile to the Horde); god mode holds", ORKO,
        "Orko (Horde): only a Horde player can fight Jaina (faction 1096 is hostile to the Horde); the Theramore guards are the fight's crowd",
        {}, {"quests_rewarded": [], "quests_absent": []},
        ["ORDER ON ONE WORLD: none (Jaina respawns after 86400 s but cannot be killed by the lead, god mode and 466400 hp); the card leaves Orko at the Theramore docks among hostile "
         "guards with GM on, so the next card's Setup hops away; dt-jaina-talk can run right after it, never beside it. Measures W2, JA7, JA9 (SHEET 5: Setup, Fight, End; Jaina 4968). JA8 (Blizzard 20680) and JA11 "
         "(Water Elementals 20681, wire `seen 10955`) are recorded in the wire log, not judged (chance). FALLBACKs: the hop, god mode, the reads. The fight is Orko's: face, walk into reach, "
         "start the swing only within 9.9 yd, restart it until a combat-log blow names her; Jaina (466400 hp) is not meant to die, so there is no `.aoedamage` FALLBACK here: the fight needs no "
         "end, the window ends it. The melee hold is let go 5 s after the first blow, before the first Teleport (15 s after her combat starts), so no hold walks Orko back to her. Deviations from "
         "the SHEET text: JA9's window starts at the step's start (the SHEET's f + 14), since f can lag her aggro at GM off. ROWS: Fight is judged on both modes (the rows package 20261118310000); JA8 (Blizzard) stays unjudged, and on rows it never takes a neutral unit. KNOWN FAILS: none. Open D: none in this card. " + FIXES + "About 3 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- the Stinky cards
STINKY_WHO = '"Stinky" Ignatz'
STINKY_ROW = "CreatureEventAI, the ai_name the rows package 20261118310000 gives him"


def stinky_setup(lead, clear):
    return setup_subject("Setup: god mode, one hop to Stinky Ignatz, the path's start cleared, his AI class read (W2), GM off" if clear else
                         "Setup: god mode, one hop to Stinky Ignatz, his AI class read (W2), GM off",
                         STINKY_G, STINKY_AT, "Ignatz", CLS_STINKY, STINKY_WHO, STINKY_ROW, sub=True,
                         clear=(40, "the Raptor 33779 and the Screecher 73694 near points 0 and 1 die, so the first leg is free of foes") if clear else None, lead=lead)


def stinky_accept(qid, qlabel, judge_says, flags):
    """ST1 (and ST2, ST3): the accept by his own dialog, his faction and flags at the accept + 1 s, the first say, his first move."""
    acts = accept_acts(STINKY_G, pick_sub("Ignatz"), "Stinky", qlabel, sub=True)
    acts += [hold_until("trtAcc", 1)]
    acts += npc_info("f1", "at the accept + 1 s: his npc flags and faction (GM mode stays off: the command asks the account's level)")
    acts += [hold_until("trtAcc", 9)]
    acts += lread("sy", "return trtsayat('s0', trtAcc, -1, 8)", "a say of the escort in a - 1 .. a + 8: \"Ok, let's get started.\" (the text and the speaker are benilla's, recorded)")
    acts += status_read("qs", qid, "the quest as the server holds it after the accept (INCOMPLETE: an event quest has no objective count, open check 6.8)")
    acts += [pick_sub("Ignatz"), lua("FollowUnit('target') return 'dt follow'", "the player follows him (a friendly escort: the client refuses a follow on a hostile)")]
    chk = [E("dt accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="his dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the accept was not played"),
           status_ok("qs", qid, "INCOMPLETE", "the server holds %d as INCOMPLETE after the accept (`.quest status`, `cmd:4276`)" % qid),
           E("Faction: 113.", "chat", after="f1", before="f1e", mn=1,
             quote="ST1: at the accept he takes the escort faction 113 and stands up (`dm:561-571`, `esc:472-534`): `.npc info` at the accept + 1 s says \"Faction: 113.\"; D8: closed by the rows package, the same on rows")]
    if flags:
        chk += [E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
                  quote="ST2: and his npc flags go to 0, so there is no second accept while he walks (`esc:513`, `Start`): \"npcFlags: 0.\"; D8"),
                E("dt says0=ok", "lua", after="sy", before="sye", mn=1,
                  quote="ST3: and he says \"Ok, let's get started.\" (-1780190, `st`, `dm:441-576`) in a - 1 .. a + 8 (benilla's text unverified); D8"),
                E("move %d walk to" % STINKY_E, "wire", after="acc", within=10, mn=1,
                  quote="ST3: and he walks (the 25 points of `swp` 4880, `Start(walk)`): his first wire move in the 10 s from the accept; D8: closed by the rows package, the same on rows")]
    return Step("Accept", "One accepts %s from Stinky: faction 113%s" % (qlabel, ", npc flags 0, the first say and his first move (ST1-ST3)" if flags else " (ST1)"),
                acts, chk, timeout=120)


def stinky_follow(tag_to, t_to, mk, why, aoe=True):
    return until("trtks(true, %s) return GetTime() - trtAcc >= %d or not trtMoved" % ("true" if aoe else "false", t_to), every=1, mx=int(t_to * 1.6) + 40, mk=mk, c=why)


def stinky_walk(S, judge):
    acts = [lua("trtDf = nil trtDN = 0 trtAoe = nil trtAoeN = 0 trtMoved = true return 'dt defence armed'", "the follow tick's defence starts clean: no earlier target, no count"),
            until("trtks(true, true) return GetTime() - trtAcc >= 50", every=1, mx=90, mk="p50",
                  c="One follows Stinky (FollowUnit, a player's) to 50 s after the accept, and kills what Stinky fights on the way, as the escort's player does")]
    acts += from_point("pm", STINKY_AT[0], STINKY_AT[1], "the escort has left his spawn: One, following, stands away from it")
    acts += [lua("trtMoved = trtD ~= nil and trtD > 20 return 'dt moved=' .. tostring(trtMoved)", "the escort moved if One, who follows him, is more than 20 yd from the spawn")]
    acts += lread("mv", "return 'dt moved=' .. tostring(trtMoved)", "the premise of the step and of every later one: Stinky walks the path")
    acts += [until("trtks(true, true) return GetTime() - trtAcc >= 112 or not trtMoved", every=1, mx=110, mk="p112",
                   c="One follows and defends Stinky to 112 s after the accept; a still Stinky ends it at once")]
    acts += lread("sb", "return trtsayat('s8', trtAcc, 50, 110)", "ST4: the say \"Nope, not here.\" in a + 50 .. a + 110 (benilla's text and speaker, recorded)")
    acts += lread("pd", "return 'dt defended=' .. (trtDN or 0) .. ' aoe=' .. (trtAoeN or 0)",
                  "a record, not judged (ST15, ST16): how many of Stinky's foes One took on, and how many FALLBACK blows ended a fight")
    chk = [E("dt moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walks: One, who follows Stinky, stands more than 20 yd from his spawn 50 s after the accept; otherwise he stands (D8) and the step cannot be judged")]
    if judge:
        chk.append(E("dt says8=ok", "lua", after="sb", before="sbe", mn=1,
                     quote="ST4: at point 4 (3 s wait) he says \"Nope, not here.\" (-1780191, `st`, `dm:441-576`) in a + 50 .. a + 110 (the clock of the accept, benilla's text unverified); D8"))
    return Step("Walk", "One follows Stinky along the path and kills what attacks him: \"Nope, not here.\" (ST4)" if judge else
                "One follows Stinky along the path and kills what attacks him (recorded)", acts, chk, timeout=240)


def stinky_plant(S, judge):
    acts = [until("trtks(true, true) return (trtSay['s18'] ~= nil and GetTime() - trtSay['s18'] >= 8) or (trtSay['s16b'] ~= nil and GetTime() - trtSay['s16b'] >= 32) "
                  "or GetTime() - trtAcc >= 203 or not trtMoved", every=1, mx=110, mk="pl",
                  c="One follows and defends Stinky until 8 s after his say at point 18 (the plant's `go-` comes 3.4-5.4 s after that say on the wire), or 32 s after the second say of point 16 (the walk to "
                    "point 18 and the pick take about 15 s), at most to 203 s after the accept: the step ends before point 24 (about 40 s of walking later), so End sees his `gone`")]
    acts += lread("s16", "return trtsayat('s16a', trtAcc, 100, 170) .. ' ' .. trtsayat('s16b', trtAcc, 100, 170)",
                  "ST6: the says \"Ah! There's one!\" and \"Come, One! Let's go over there and collect it!\" in a + 100 .. a + 170 (benilla's texts, recorded)")
    acts += lread("so", "local a = trtSay['s16a'] local b = trtSay['s16b'] if a and b and a <= b then return 'dt order16=ok' end return 'dt order16=off'",
                  "ST6: the two says came in that order")
    acts += lread("s18", "return trtsayat('s18', trtAcc, 110, 195) .. ' ' .. ((trtSay['s18'] and trtSay['s16b'] and trtSay['s18'] >= trtSay['s16b']) and 'dt order18=ok' or 'dt order18=off')",
                  "ST8: the say \"Ok, now let's get out of here!\" in a + 110 .. a + 195 and after the second say of ST6 (benilla's text, recorded)")
    chk = [E("dt moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walked in the Walk step (otherwise there is no plant to pick and the step cannot be judged; D8)")]
    if judge:
        chk += [E("dt says16a=ok", "lua", after="s16", before="s16e", mn=1,
                  quote="ST6: at point 16 (3 s wait) he says \"Ah! There's one!\" (-1780192, `st`) in a + 100 .. a + 170 (the clock of the accept, benilla's text unverified); D8"),
                E("dt says16b=ok", "lua", after="s16", before="s16e", mn=1,
                  quote="ST6: and \"Come, $N! Let's go over there and collect it!\" (-1780193) in the same window; D8"),
                E("dt order16=ok", "lua", after="so", before="soe", mn=1, quote="ST6: in that order (the first say's time is not after the second's); D8")]
    chk.append(E("go- %d" % PLANT_E, "wire", after=S["Plant"], before="pl", mn=1,
                 quote="ST7: at point 18 he kneels and 1 s later the Bogbean Plant within 10 yd is despawned (`dm:536-545`): a wire `go- %d` (a gameobject's removal) from the step's start (about a + 113) to the "
                       "step's end (8 s after his say at point 18, at most a + 203; the SHEET's a + 110 .. a + 190); D8" % PLANT_E))
    if judge:
        chk += [E("dt says18=ok", "lua", after="s18", before="s18e", mn=1,
                  quote="ST8: and he says \"Ok, now let's get out of here!\" (-1780194) in a + 110 .. a + 195 (the clock of the accept, benilla's text unverified); D8"),
                E("dt order18=ok", "lua", after="s18", before="s18e", mn=1,
                  quote="ST8: and after the second say of ST6, (the order is read by the say clock; the plant's `go-` by the wire window above); D8")]
    return Step("Plant", "Stinky picks the Bogbean Plant at point 18: the plant is gone, then \"Ok, now let's get out of here!\" (ST6-ST8)" if judge else
                "Stinky picks the Bogbean Plant at point 18: the plant is gone (ST7)", acts, chk, timeout=300)


def stinky_end(S, qid, judge_says):
    acts = [until("trtks(true, true) return GetTime() - trtAcc >= 305 or not trtMoved", every=1, mx=250, mk="p305",
                  c="One follows and defends Stinky to point 24 and 305 s after the accept (the path is 436 yd, about 175 s of walking and 11 s of waits, with room for fights)")]
    acts += lread("s24", "return trtsayat('s24', trtAcc, 150, 300)", "ST9: the say \"I can make it from here. Thanks One! ...\" in a + 150 .. a + 300 (benilla's text, recorded)")
    acts += status_read("es", qid, "ST9: the quest as the server holds it at a + 305 (COMPLETE: the group's event happened)")
    acts += lread("pd2", "return 'dt defended=' .. (trtDN or 0) .. ' aoe=' .. (trtAoeN or 0)",
                  "a record, not judged (ST15, ST16): how many of Stinky's foes One took on, and how many FALLBACK blows ended a fight on the whole path")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E("dt moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walked in the Walk step (otherwise there is no end to reach and the step cannot be judged; D8)")]
    if judge_says:
        chk.append(E("dt says24=ok", "lua", after="s24", before="s24e", mn=1,
                     quote="ST9: at point 24 he says \"I can make it from here. Thanks $N! And talk to my employer about a reward!\" (-1780195, `st`, `dm:500-508`) in a + 150 .. a + 300 "
                           "(benilla's text unverified); D8"))
    chk += [status_ok("es", qid, "COMPLETE", "%s: at point 24 the group's event %d happens (`dm:500-509`, `GroupEventHappens`): `.quest status` says COMPLETE at a + 305; D8: closed by the rows package, the same on rows"
                      % ("ST9" if qid == Q_STINKY_A else "ST10", qid)),
            E("gone %d" % STINKY_E, "wire", after=S["End"], before="p305", mn=1,
              quote="ST11: and he is gone: his path ends and he despawns (`dm:500-510`): a wire `gone %d` from the step's start to a + 305; D8" % STINKY_E)]
    return Step("End", "One follows Stinky to point 24: %s%d completes and he is gone (%s)" % ("the last say, " if judge_says else "", qid, "ST9, ST11" if judge_says else "ST10, ST11"),
                acts, chk, timeout=420)


def card_stinky():
    S = step_marks(["Accept", "Walk", "Plant", "End"])
    setup = stinky_setup(ONE, True)
    steps = finish(setup, [stinky_accept(Q_STINKY_A, '1222 "Stinky\'s Escape"', True, True), stinky_walk(S, True), stinky_plant(S, True), stinky_end(S, Q_STINKY_A, True)])
    assert [s.name for s in steps[1:]] == list(S)
    add("dt-stinky", "Stinky",
        "Dustwallow Marsh: One escorts \"Stinky\" Ignatz to the end: faction 113, the says, the Bogbean Plant, 1222 completes and he is gone (W2, ST1-ST4, ST6-ST9, ST11)",
        steps, 330, SETUP_WHY, "clear: the Raptor 33779 and the Screecher 73694 near the first points are killed by the Setup's `.aoedamage` (named, count recorded)", ONE,
        "One (Alliance): 1222 is Alliance only (RequiredRaces 589); the escort is played alone",
        {}, {"quests_rewarded": [], "quests_absent": [Q_STINKY_A, Q_STINKY_H]},
        ["Measures W2, ST1-ST4, ST6-ST9, ST11 (SHEET 5: Setup, Accept, Walk, Plant, End; Stinky 4880, the quest 1222); ST15 and ST16 (the fights and the FALLBACK count) are recorded, not "
         "judged. FALLBACKs: the hop, god mode, the Setup's clear (`.aoedamage`), the reads (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`) and, in the defence, a `.aoedamage 20000 30` on "
         "a foe that has fought Stinky for 3 s (at most once in 5 s, count recorded; Stinky on the escort faction is friendly to One and untouched). The accept, the follow and the defence "
         "(a swing only within 9.9 yd, started again until a blow lands) are a player's. The client prints his name with quotes and TargetByName matches from a name's start, so every pick names him whole (\"Stinky\" Ignatz) and every read finds Ignatz in it. Deviations from the SHEET "
         "text: the says are judged by the clock of the accept (a Lua record of the monster say, benilla's texts unverified) and not by wire windows; Walk ends at a + 112 and Plant starts "
         "there; Plant ends 8 s after the say of point 18 (or 32 s after the second say of point 16, at most a + 203), so End starts before point 24 (about a + 187 without fights, after the 3-6 s "
         "the plant's `go-` takes), and his `gone` falls inside End; the plant's `go-` is judged from Plant's start to its end (the SHEET's a + 110 .. a + 190), and the says of ST6 and ST8 are read at its end; the order of ST8 after ST7 is "
         "judged as a say after the second say of ST6 (the clock record has no `gone`), and the `gone` by the wire window. ROWS: every step is judged on both modes (the rows package 20261118310000). The end comes in point 24's update on both modes; the lines of points 16 and 18 come up to one map update late on rows, and every window here is whole seconds wide, so no window changes. KNOWN FAILS: none; open D: none in this card. Item 5 of SHEET 8.2 (Stinky turns escort-coloured before a start that is refused) is fixed (`fix:568-576`): no step of this card meets it (the lone lead's accept starts him). "
         + FIXES + "RERUN: he is gone after the end and back 180 s later; start a Stinky card at least 200 s after the last one ended. About 6 min."])


def card_stinky_horde():
    S = step_marks(["Accept", "Walk", "Plant", "End"])
    setup = stinky_setup(ORKO, True)
    steps = finish(setup, [stinky_accept(Q_STINKY_H, '1270 "Stinky\'s Escape"', False, False), stinky_walk(S, False), stinky_plant(S, False), stinky_end(S, Q_STINKY_H, False)])
    assert [s.name for s in steps[1:]] == list(S)
    add("dt-stinky-horde", "Stinky",
        "Dustwallow Marsh: Orko escorts \"Stinky\" Ignatz with the Horde quest 1270: faction 113, 1270 completes at the end and he is gone (W2, ST1, ST10, ST11)",
        steps, 330, SETUP_WHY, "clear: the Raptor 33779 and the Screecher 73694 near the first points are killed by the Setup's `.aoedamage` (named, count recorded)", ORKO,
        "Orko (Horde): 1270 is Horde only (RequiredRaces 434); played alone",
        {}, {"quests_rewarded": [], "quests_absent": [Q_STINKY_A, Q_STINKY_H]},
        ["As dt-stinky with the Horde branch (SHEET 5: Setup, Accept, Walk, Plant, End); measures W2, ST1, ST10, ST11. The says of the path are recorded here and judged in dt-stinky; the "
         "first step reads faction 113 (ST1); the last judges `.quest status 1270` \"[COMPLETE]\" at a + 305 (ST10) and the wire `gone 4880` (ST11). FALLBACKs as dt-stinky. ROWS: every step is judged on both modes (the rows package 20261118310000); the end comes in point 24's update on both, the lines of points 16 and 18 up to one map update late on rows (whole-second windows, no change). KNOWN FAILS: none. " + FIXES + "RERUN: he is gone after the end and back 180 s later; start a Stinky card at "
         "least 200 s after the last one ended. About 6 min."])


def card_stinky_lost():
    S = step_marks(["Accept", "Away", "Back"])
    # the path's start is cleared as in dt-stinky: a Bloodfen Screecher (4352) attacked him at a + 5 on w1-20261116-130402, so his last move before
    # the arrival away was a chase, not the walk the Away premise reads
    setup = stinky_setup(ONE, True)
    acts = accept_acts(STINKY_G, pick_sub("Ignatz"), "Stinky", '1222 "Stinky\'s Escape"', sub=True)
    acts += [hold_until("trtAcc", 1)]
    acts += npc_info("f1", "at the accept + 1 s: his npc flags and faction")
    chk = [E("dt accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="his dialog opened on the click and its Accept was pressed (the flow's own read); otherwise the accept was not played and the step cannot be judged"),
           E("Faction: 113.", "chat", after="f1", before="f1e", mn=1,
             quote="ST1: at the accept he takes the escort faction 113 (`dm:561-571`): `.npc info` at the accept + 1 s says \"Faction: 113.\"; D8: closed by the rows package, the same on rows")]
    s_acc = Step("Accept", "One accepts 1222 from Stinky: faction 113 (ST1)", acts, chk, timeout=90)

    acts = [until("return GetTime() - trtAcc >= 10", every=0.5, mx=40, mk="a10", c="One stands by Stinky to 10 s after the accept, as a player does before he leaves"),
            say(".gm on", "FALLBACK, DECISIONS 7: a GM hop, no player way brings One 150 yd off over the slope in time"), w(1),
            say(FB_L, "FALLBACK, named: the hop to spot L, 150 yd east of his spawn on a flat plateau, far from his path and from any creature (more than 100 yd: the lost check's limit)"), mark("aw"), w(8)]
    acts += list(GM_OFF) + [SELF, w(0.5), mark("l"), lua("trtL = GetTime() return 'dt l clock'", "the clock of the arrival away")]
    for i in range(5):
        acts += [say(".quest status %d" % Q_STINKY_A, "FALLBACK, a GM read, polled every 3 s: the quest as the server holds it (FAILED once the lost check ran, every 5 s)"), w(3)]
    acts += [mark("le"), NO_TARGET, w(0.5)]
    chk = [E("move %d walk to" % STINKY_E, "wire", after="a10", before="aw", latest="move %d " % STINKY_E, premise=True,
             quote="Stinky is walking when One goes: his last wire move at or before the hop away is a walk (the path's first leg starts about a + 2 and "
                   "runs about 17 s, so no new move line need come after a + 10; the window ends at the hop, as the lost check, every 5 s, may stop him "
                   "before the arrival is read); otherwise the step cannot be judged (D8)"),
           E("Quest ID: %d - [FAILED]" % Q_STINKY_A, "chat", after="l", before="le", mn=1,
             quote="ST13: One is more than 100 yd from his escort and out of combat, so the lost check (every 5 s) fails 1222 (`esc:216-247`, `esc:312-331`, `GroupEventFailHappens`): "
                   "`.quest status` says FAILED in l .. l + 15 (polled every 3 s); D9: closed by the rows package, the same on rows")]
    s_away = Step("Away", "One goes 150 yd away from the escort: the lost check fails 1222 (ST13)", acts, chk, timeout=120)

    acts = status_read("bq", Q_STINKY_A, "the premise: 1222 as the server holds it at the step's start (FAILED)")
    acts += [until("return GetTime() - trtL >= 20", every=0.5, mx=60, mk="l20", c="One stands at spot L to 20 s after the arrival: the loss is over"),
            say(".gm on", "FALLBACK, DECISIONS 7: a GM hop back to his spawn"), w(1),
            say(".go creature %d" % STINKY_G, "FALLBACK, named: the hop to his spawn (the lost check sent him home and made him gone until his 180 s respawn)"), w(8)]
    acts += list(GM_OFF) + [w(2), mark("b0"), lua("ClearTarget() TargetByName('%s') return 'dt pre'" % STINKY_NAME, "a pick of him by his whole name (a frame late): none expected"), w(0.5)]
    acts += lread("gu", "return trtunit('Ignatz', false, true)", "ST13: the selected unit after the pick (nobody expected: wrong nil)")
    acts += gps_probe("pg") + [w(5), mark("b8")]
    chk = [E("Quest ID: %d - [FAILED]" % Q_STINKY_A, "chat", after="bq", before="bqe", mn=1, premise=True,
             quote="1222 failed in the step before; otherwise Stinky never left and the step cannot be judged (D9)"),
           F("seen %d" % STINKY_E, "wire", after="b0", before="b8",
             quote="ST13: after the fail he is back at his spawn and gone (`esc:316-318`, `ResetEscort`, `DisappearAndDie`; back only after 180 s): no wire `seen %d` from the hop home, GM off "
                   "for 2 s or more (lesson a), to 8 s later; D9: closed by the rows package, the same on rows" % STINKY_E),
           E("dt unit=wrong nil", "lua", after="gu", before="gue", mn=1,
             quote="ST13: and a pick of him by name finds nobody at the spawn (the forbid above needs a positive read: it alone is silent when the log is); D9")]
    s_back = Step("Back", "One goes back to his spawn: Stinky is gone (ST13)", acts, chk, timeout=180)

    steps = finish(setup, [s_acc, s_away, s_back])
    assert [s.name for s in steps[1:]] == list(S)
    add("dt-stinky-lost", "Stinky",
        "Dustwallow Marsh: One goes 150 yd away from Stinky's escort: the lost check fails 1222 and he is gone (W2, ST1, ST13)",
        steps, 120, SETUP_WHY, "clear: the Raptor 33779 and the Screecher 73694 near the first points are killed by the Setup's `.aoedamage` (named, count recorded): a foe on the first leg makes him fight, not walk", ONE,
        "One (Alliance): 1222 is Alliance only",
        {}, {"quests_rewarded": [], "quests_absent": [Q_STINKY_A, Q_STINKY_H]},
        ["Measures W2, ST1, ST13 (SHEET 5: Setup, Accept, Away, Back; Stinky 4880, the quest 1222). FALLBACKs: the hop, god mode, the hops to spot L and home (GM, DECISIONS 7), the reads. "
         "The accept and the standing by him are a player's. Spot L is 150 yd east of his spawn on a flat plateau 83 yd from the nearest creature, far from his path: the SHEET's literal "
         "spot is a 36 degree slope. Deviations from the SHEET text: Back's window starts after the hop home, GM off and 2 s (a GM sees what a player does not, lesson a), not at l + 24. "
         "Away's premise reads Stinky's last wire move before the hop away (`latest`): the escort's first leg starts about a + 2 and lasts about 17 s, so no new move line need come after a + 10 (i1-20261116-011528: the walk at a + 2, none in a + 10 .. l); the window ends at the hop, not at the arrival read 10 s later, because the lost check may already have stopped him by then (rows w1-20261116-154929: a stop 4.8 s after the hop). ROWS: every step is judged on both modes (the rows package 20261118310000 writes the lost check). KNOWN FAILS: none. "
         + FIXES + "RERUN: he is gone after the loss and back 180 s later; start a Stinky card at least 200 s after the last one. About 3 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- dt-tabetha
def card_tabetha():
    S = step_marks(["Read"])
    setup = setup_subject("Setup: god mode, one hop to Tabetha, her flags and AI class read (W2), GM off", TAB_G, TAB_AT, TAB, CLS_TAB, "Tabetha",
                          "CreatureEventAI, the ai_name the rows package 20261118310000 gives her", lead=ONE)
    acts = [lua("trtT = GetTime() return 'dt t clock'", "the clock of the wait: a full 60 s tick falls inside 62 s from any start"),
            until("return GetTime() - trtT >= 62", every=0.5, mx=190, mk="t62", c="One stands by Tabetha for 62 s, GM off (one full 60 s tick of her AI falls inside)"),
            pick(TAB, every=0.5, mx=16), w(0.5)]
    acts += npc_info("t1", "TB1: Tabetha's npc flags after the tick")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E("npcFlags: 3.", "chat", after="t1", before="t1e", mn=1,
             quote="TB1: every 60 s her npc flags are set to gossip and quest giver (`dm:667-680`): `.npc info` at t + 62 says \"npcFlags: 3.\"; D10: closed by the rows package, the same on rows"),
           E("npcFlags: ", "chat", after="t1", before="t1e", mn=1, premise=True, quote="her `.npc info` reply is in the chat log (the flags are recorded)")]
    s_r = Step("Read", "One stands by Tabetha for 62 s: her npc flags are 3 (TB1)", acts, chk, timeout=200)
    steps = finish(setup, [s_r])
    assert [s.name for s in steps[1:]] == list(S)
    add("dt-tabetha", "Tabetha",
        "Dustwallow Marsh: Tabetha's npc flags go to 3 within 60 s (W2, TB1)",
        steps, 90, SETUP_WHY, "n/a: nothing hostile stands at Tabetha's hut", ONE,
        "One (Alliance): neutral content: Tabetha is friendly to all (faction 35) and 1957 has no race gate",
        {}, {"quests_rewarded": [], "quests_absent": []},
        ["Measures W2, TB1 (SHEET 5: Setup, Read; Tabetha 6546). FALLBACKs: the hop, god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`). The wait is a player's. "
         "ROWS: Read is judged on both modes (the rows package 20261118310000). KNOWN FAILS: none. TB3-TB7 (the Mana Surges event) are not covered: no spawn of 6550 exists (item 6 of SHEET 8.2, the event once per server, is fixed in the module). " + FIXES + "About 2 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- dt-emberstrife
def card_emberstrife():
    S = step_marks(["Fight", "Low", "End"])
    setup = setup_subject("Setup: god mode, one hop to Emberstrife, his AI class read (W2), GM off", EMB_G, EMB_AT, EMB, CLS_EMB, "Emberstrife",
                          "CreatureEventAI, the ai_name the rows package 20261118310000 gives him", lead=ORKO)
    acts = [pick(EMB, every=0.5, mx=16), w(0.5), mark("f0"),
            lua("trtF0 = GetTime() trtBL = nil trtBC = 0 trtSwT = nil trtBN = '%s' return 'dt f0 clock'" % EMB, "the fight's clock and the swing state restart"),
            A({"melee": True}, "Orko holds melee with Emberstrife: he turns to him and walks into reach"),
            until("trtsw('%s') return (trtBC or 0) >= 1 or GetTime() - trtF0 >= 40" % EMB, every=0.5, mx=100, mk="f",
                  c="the swing starts only within 9.9 yd and is started again until a combat-log blow of Orko's names Emberstrife, at most 40 s"),
            lua("trtF = GetTime() return 'dt f clock'", "the clock of the first blow"),
            until("trtsw('%s') return GetTime() - trtF >= 21" % EMB, every=0.5, mx=60, mk="f21", c="Orko fights to 21 s after the first blow: the windows of Cleave and Flame Breath close")]
    acts += lread("fb", "return (trtBC or 0) >= 1 and 'dt fight=blow' or 'dt fight=none'", "the premise: a blow of Orko's named him")
    chk = [E("dt fight=blow", "lua", after="fb", before="fbe", mn=1, premise=True, quote="Orko's blows named Emberstrife; otherwise the fight did not start and the step cannot be judged"),
           E("spell 19983 by %d" % EMB_E, "wire", any_=["start 19983 by %d" % EMB_E], after="f", within=15, mn=1,
             quote="EM1: every 6-8 s he casts Cleave 19983 on his victim (`dm:803-810`): a wire cast of 19983 by %d in f .. f + 15; D12: closed by the rows package, the same on rows" % EMB_E),
           E("spell 9573 by %d" % EMB_E, "wire", any_=["start 9573 by %d" % EMB_E], after="f", within=20, mn=1,
             quote="EM2: every 8-12 s he casts Flame Breath 9573 on his victim (`dm:812-819`): a wire cast of 9573 by %d in f .. f + 20; D12" % EMB_E)]
    s_f = Step("Fight", "Orko fights Emberstrife: Cleave and Flame Breath (EM1, EM2)", acts, chk, timeout=240)

    acts = [until("trtsw('%s') return GetTime() - trtF >= 25" % EMB, every=0.5, mx=70, mk="f25", c="Orko fights on to 25 s after the first blow")]
    acts += lread("hb", "return 'dt hp before=' .. UnitHealth('target') .. '/' .. UnitHealthMax('target')", "the health before the FALLBACK blow (recorded)")
    acts += [lua("local m = UnitHealthMax('target') local h = UnitHealth('target') local d = h - math.floor(m * 0.55) "
                 "if UnitName('target') == '%s' and d > 0 then SendChatMessage('.damage ' .. d, 'SAY') return 'dt dmg=' .. d end return 'dt dmg=none'" % EMB,
                 "FALLBACK, named: `.damage` takes him to 55 % of his health (below the frenzy's 60 %; Orko's own hits alone take minutes); the selection is Emberstrife; recorded"),
             mark("h"), lua("trtH = GetTime() return 'dt h clock'", "the clock of the FALLBACK blow"),
             until("trtsw('%s') return GetTime() - trtH >= 6" % EMB, every=0.5, mx=30, mk="h6", c="Orko fights on to 6 s after the blow: the frenzy comes at his next update")]
    acts += lread("em", "return trtsayat('em', trtH, -1, 5)", "EM3: the emote \"%s goes into a killing frenzy!\" in h .. h + 5 (benilla's text and speaker, recorded)")
    acts += lread("ha", "return 'dt hp after=' .. UnitHealth('target') .. '/' .. UnitHealthMax('target')", "the health after the FALLBACK blow: proves the hit (recorded)")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E("dt hp after=", "lua", after="ha", before="hae", mn=1, premise=True, quote="the health after the blow is recorded (it proves the hit)"),
           E("aura+ %d 8269" % EMB_E, "wire", any_=["start 8269 by %d" % EMB_E, "spell 8269 by %d" % EMB_E], after="h", within=5, mn=1,
             quote="EM3: below 60 %% of his health he casts Frenzy 8269 on himself (`dm:821-830`): a wire cast or aura of 8269 on %d in h .. h + 5; D12: closed by the rows package, the same on rows" % EMB_E),
           E("dt sayem=ok", "lua", after="em", before="eme", mn=1,
             quote="EM3: and the emote 7797 \"%s goes into a killing frenzy!\" (`dm:821-830`) in h .. h + 5 (benilla's text unverified); D12")]
    s_l = Step("Low", "Emberstrife below 60 %: Frenzy 8269 and the emote (EM3)", acts, chk, timeout=200)

    acts = [say(".gm on", "FALLBACK, cleanup: a GM ends the card"), w(1),
            lua("TargetByName('%s', true) return 'dt pre'" % EMB, "Emberstrife is selected again (the `.gps` read before selected One, and `.die` acts on the selection)"), w(0.5),
            lua("if UnitName('target') == '%s' then SendChatMessage('.die', 'SAY') return 'dt die=sent' end return 'dt die=none'" % EMB,
                "FALLBACK, cleanup, named: only the selected Emberstrife dies, so the next run finds him back at full health; recorded"), w(2), mark("fe")]
    s_e = Step("End", "Orko becomes a GM and Emberstrife dies: the card ends", acts, [], timeout=40)
    steps = finish(setup, [s_f, s_l, s_e])
    assert [s.name for s in steps[1:]] == list(S)
    add("dt-emberstrife", "Emberstrife",
        "Dustwallow Marsh: Orko fights Emberstrife: Cleave, Flame Breath and the frenzy below 60 % (W2, EM1-EM3)",
        steps, 150, SETUP_WHY, "n/a: Emberstrife lies alone in the Wyrmbog's cave", ORKO,
        "Orko (Horde): Emberstrife's quests are Horde only; he is hostile to both, so no quest is needed",
        {}, {"quests_rewarded": [], "quests_absent": []},
        ["Measures W2, EM1, EM2, EM3 (SHEET 5: Setup, Fight, Low, End; Emberstrife 10321). FALLBACKs: the hop (`.go creature 31041`: the SHEET's open check 6.10 spot is not yet read), god mode, the reads, the "
         "`.damage` to 55 % (named, the health before and after recorded) and the cleanup `.die`. The fight is Orko's: face, walk into reach, start the swing only within 9.9 yd, restart it until a "
         "combat-log blow names him. Deviations from the SHEET text: the hop lands on his spawn and not on a spot 10 yd off; the blow takes him to 55 % of his health (the SHEET's 14500 is "
         "42 % of 34584, and his health is read). ROWS: Fight and Low are judged on both modes (the rows package 20261118310000); the FALLBACK `.damage` to 55 % holds on both: `.damage` calls `DamageTaken` (`Commands.cpp:3030`), so the rows' health events see it. KNOWN FAILS: none; EM4 (the frenzy again 120.5 s later, counted only below 60 %) is not played. " + FIXES + "RERUN: he is a corpse after the card (`.die`) and back after his respawn time; start the card after it. About 3 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- dt-balos
def card_balos():
    S = step_marks(["Fight", "Low", "Talk", "Back"])
    setup = setup_subject("Setup: god mode, one hop to Balos Jacken, his AI class read (W2), GM off", BAL_G, BAL_AT, BAL, CLS_BAL, "Balos Jacken",
                          "CreatureEventAI: his ai_name EventAI, whose events the rows package 20261118310000 writes", lead=ONE)
    acts = [pick(BAL, every=0.5, mx=16), w(0.5)]
    acts += npc_info("bj1", "BJ1: Balos's faction at the fight's start")
    acts += lread("hm", "return 'dt hmax=' .. UnitHealthMax('target') .. ' hp=' .. UnitHealth('target')", "his health and its maximum (recorded)")
    acts += [mark("f0"), lua("trtF0 = GetTime() trtBL = nil trtBY = nil trtBC = 0 trtSwT = nil trtBN = '%s' return 'dt f0 clock'" % BAL, "the fight's clock and the swing state restart"),
             A({"melee": True}, "One holds melee with Balos: he turns to him and walks into reach"),
             until("trtsw('%s') return (trtBC or 0) >= 1 or GetTime() - trtF0 >= 40 or (UnitName('target') == '%s' and not UnitCanAttack('player', 'target'))" % (BAL, BAL),
                   every=0.5, mx=100, mk="f",
                   c="the swing starts only within 9.9 yd and is started again until a combat-log blow of One's names Balos, at most 40 s (at once when he cannot be attacked)"),
             lua("trtF = GetTime() return 'dt f clock'", "the clock of the first blow")]
    acts += lread("fb", "if (trtBC or 0) >= 1 then return 'dt fight=blow' end if UnitName('target') == '%s' and not UnitCanAttack('player', 'target') then "
                       "return 'dt fight=friendly' end return 'dt fight=none'" % BAL,
                  "the premise: a blow of One's named him, or he is selected and cannot be attacked (a friendly Balos: BJ1 is then red)")
    chk = [E("Faction: 54.", "chat", after="bj1", before="bj1e", mn=1,
             quote="BJ1: at spawn, reset and respawn Balos is faction 54, hostile to players (`dm:892-906`): `.npc info` says \"Faction: 54.\"; D14: closed by the rows package, the same on rows"),
           E("dt fight=blow", "lua", any_=["dt fight=friendly"], after="fb", before="fbe", mn=1, premise=True,
             quote="One's blows named Balos (he is hostile and melee only, BJ2), or the selected Balos cannot be attacked (D14: friendly; BJ1 judges the "
                   "faction); otherwise the fight did not start and the step cannot be judged")]
    s_f = Step("Fight", "One fights Balos Jacken: faction 54 (BJ1)", acts, chk, timeout=200)

    acts = [A({"melee": True}, "One holds melee with Balos again in this step"),
            until("trtsw('%s') return GetTime() - trtF >= 5" % BAL, every=0.5, mx=30, mk="f5", c="One fights on to 5 s after the first blow")]
    acts += lread("hb", "return 'dt hp before=' .. UnitHealth('target') .. '/' .. UnitHealthMax('target')", "the health before the FALLBACK blow (recorded)")
    acts += [lua("local m = UnitHealthMax('target') local h = UnitHealth('target') local d = h - math.floor(m * 0.15) "
                 "if (trtBC or 0) >= 1 and UnitName('target') == '%s' and d > 0 then SendChatMessage('.damage ' .. d, 'SAY') return 'dt dmg=' .. d end return 'dt dmg=none'" % BAL,
                 "FALLBACK, named: `.damage` takes him to 15 % of his health (below the surrender's 20 %: one hit); the selection is Balos, and only after a blow of One's named him "
                 "(a friendly Balos is never hit); recorded"),
             mark("d"), lua("trtDd = GetTime() return 'dt d clock'", "the clock of the FALLBACK blow"),
             A({"melee": False}, "One lets the melee go: the combat stops on both sides at the surrender"),
             until("return GetTime() - trtDd >= 3.2", every=0.25, mx=40, mk="d3", c="One waits to 3.2 s after the blow")]
    acts += lread("bj", "return trtsayat('bj', trtDd, -1, 3.5)", "BJ3: his say \"Alright! Alright! We surrender...\" in d .. d + 3 (benilla's text and speaker, recorded)")
    acts += npc_info("bj4", "BJ4: Balos's faction after the surrender")
    acts += [until("return GetTime() - trtDd >= 4", every=0.25, mx=20, mk="d4", c="One waits to 4 s after the blow"),
             until("return GetTime() - trtDd >= 15", every=0.5, mx=60, mk="d15", c="and to 15 s: no blow by or on him in d + 4 .. d + 15")]
    acts += lread("bl", "local t = trtDd + 3.5 if (trtBL and trtBL > t) or (trtBY and trtBY > t) then return 'dt blows=some' end return 'dt blows=none'",
                  "BJ4: the combat log's blows of One's on him and of his on One after d + 3.5")
    acts += [until("return GetTime() - trtDd >= 20", every=0.5, mx=40, mk="d20", c="One waits to 20 s after the blow"),
             lua("trtGX = nil trtGY = nil trtGZ = nil ClearTarget() TargetByName('%s', true) return 'dt pick'" % BAL, "the pick of Balos: `.gps` reads the selection"), w(0.5),
             mark("bp"), say(".gps", "FALLBACK, a GM read: Balos's place"), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
             lua("if not (trtGX and trtGY) then return 'dt balpos=noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                 "if d <= 3 then return 'dt balpos=ok d=' .. string.format('%%.1f', d) end return 'dt balpos=off d=' .. string.format('%%.1f', d)" % (BAL_AT[0], BAL_AT[1]),
                 "BJ5: Balos's distance from his spawn against 3 yd"), w(1), mark("bpe")]
    chk = [E("dt fight=blow", "lua", any_=["dt fight=friendly"], after="fb", before="fbe", mn=1, premise=True,
             quote="the fight started in the step before, or Balos could not be attacked there (D14: the clauses below are red then); otherwise this step cannot be judged"),
           E("dt saybj=ok", "lua", after="bj", before="bje", mn=1,
             quote="BJ3: at 20 % of his health or less he says \"Alright! Alright! We surrender... Just put your weapons down, I'll cooperate!\" (1756, `dm:917-919`) in d .. d + 3 (benilla's text "
                   "unverified); D14: closed by the rows package, the same on rows"),
           E("Faction: 35.", "chat", after="bj4", before="bj4e", mn=1,
             quote="BJ4: and he takes faction 35 and the combat stops on both sides (`dm:920-924`; the fix also empties his threat list, `fix:956-957`, which only a second attacker would see): `.npc info` at d + 3 says \"Faction: 35.\"; D14"),
           E("dt blows=none", "lua", after="bl", before="ble", mn=1,
             quote="BJ4: and no combat-log blow of One's on him or of his on One after d + 3.5 (read at d + 15); D14"),
           F("attack start by %d" % BAL_E, "wire", after="d4", before="d15",
             quote="BJ4: and no wire `attack start` by %d in d + 4 .. d + 15; D14" % BAL_E),
           E("dt balpos=ok", "lua", after="bp", before="bpe", mn=1,
             quote="BJ5: and he walks back to his spawn and stands within 3 yd of it at d + 20 (`dm:925-928`; the `.gps` of the selected Balos); D14")]
    s_l = Step("Low", "Balos below 20 %: he surrenders, takes faction 35, stops fighting and stands at his spawn (BJ3, BJ4, BJ5)", acts, chk, timeout=240)

    acts = [until("return GetTime() - trtDd >= 22", every=0.5, mx=30, mk="d22", c="One stands by Balos to 22 s after the blow: the friendly window")]
    acts += accept_acts(BAL_G, pick(BAL, every=0.5, mx=16), "The Deserters", '1287 "The Deserters"')
    acts += status_read("ts", Q_DES, "BJ7: the quest as the server holds it after the accept (COMPLETE, not rewarded: 1287 has no objective)")
    acts += [CLOSE_DLG, w(1)]
    chk = [E("dt accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="Balos's dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the accept was not played"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_DES, "chat", after="ts", before="tse", mn=1,
             quote="BJ7: in the friendly window (d + 20 .. d + 80) 1287 is taken from him (`dm:892-925`); it has no objective, so the server holds it COMPLETE, not rewarded (`.quest status`); "
                   "D14: closed by the rows package, the same on rows")]
    s_t = Step("Talk", "One accepts 1287 from Balos in his friendly window (BJ7)", acts, chk, timeout=120)

    # the reset is read by his reaction, not the wire: a DisappearAndDie and a Respawn in one update reach the client as no `gone` / `seen` line
    # (i1-20261116-130513, w1-20261116-124845: no `gone 5089` while `.npc info` at d + 105 read "Faction: 54.")
    acts = [until("return GetTime() - trtDd >= 85", every=0.5, mx=200, mk="b85", c="One waits by Balos to 85 s after the blow: the reset comes 90 s after the surrender"),
            lua("trtBH = nil ClearTarget() TargetByName('%s', true) trtB85 = (UnitName('target') == '%s' and not UnitCanAttack('player', 'target')) and 'friendly' or 'other' "
                "return 'dt b85=' .. trtB85" % (BAL, BAL), "BJ6: whether the selected Balos is still friendly at d + 85 (cannot be attacked)"), w(0.5),
            until("TargetByName('%s', true) if UnitName('target') == '%s' and UnitCanAttack('player', 'target') then trtBH = GetTime() return true end "
                  "return GetTime() - trtDd >= 100" % (BAL, BAL), every=0.5, mx=60,
                  c="One reads Balos every 0.5 s until he can be attacked again (the reset), at most to d + 100"),
            until("return GetTime() - trtDd >= 100", every=0.5, mx=40, mk="b100", c="and to 100 s: the window of the reset closes")]
    acts += lread("bh", "if trtB85 ~= 'friendly' then return 'dt back=early' end if not trtBH then return 'dt back=none' end local t = trtBH - trtDd "
                        "if t <= 100.5 then return 'dt back=ok t=' .. string.format('%.1f', t) end return 'dt back=late t=' .. string.format('%.1f', t)",
                  "BJ6: friendly at d + 85 and hostile again by d + 100 (the first read that he can be attacked, seconds after the blow)")
    acts += [until("return GetTime() - trtDd >= 105", every=0.5, mx=20, mk="b105", c="and to 105 s: the respawn is over"),
            pick(BAL, every=0.5, mx=16), w(0.5)]
    acts += npc_info("bj6", "BJ6: Balos's faction after the reset")
    acts += gps_probe("pg") + [mark("pge"), say(".gm on", "cleanup, named: he is back hostile beside One (SHEET 7.6); a GM is not attacked"), w(1)]
    chk = [E("dt back=ok", "lua", after="bh", before="bhe", mn=1,
             quote="BJ6: 90 s after the surrender he disappears and respawns (`dm:909-915`, `dm:903-906`, `DisappearAndDie`): still friendly at d + 85 and attackable again (faction 54) within d + 85 .. d + 100, "
                   "read by his reaction every 0.5 s (the despawn and the respawn in one update give the wire no `gone` line); D14: closed by the rows package, the same on rows"),
           E("Faction: 54.", "chat", after="bj6", before="bj6e", mn=1,
             quote="BJ6: and at d + 105 he is faction 54 again (`dm:903-906`): `.npc info` says \"Faction: 54.\"; D14")]
    s_b = Step("Back", "Balos is gone after 90 s and is back hostile (BJ6)", acts, chk, timeout=300)

    steps = finish(setup, [s_f, s_l, s_t, s_b])
    assert [s.name for s in steps[1:]] == list(S)
    add("dt-balos", "Balos",
        "Dustwallow Marsh: One fights Balos Jacken: faction 54, the surrender at 20 %, the walk home, 1287 in the friendly window and the 90 s reset (W2, BJ1, BJ3-BJ7)",
        steps, 330, SETUP_WHY, "keep: the Theramore Deserters around him (faction 1077) are friendly to One; god mode holds", ONE,
        "One (Alliance): 1286 / 1287 are Alliance; the deserters around him are friendly to the Alliance and would attack a Horde lead",
        {}, {"quests_rewarded": [Q_DES_END], "quests_absent": [Q_DES]},
        ["Measures W2, BJ1, BJ3, BJ4, BJ5, BJ6, BJ7 (SHEET 5: Setup, Fight, Low, Talk, Back; Balos 5089, the quests 1286 and 1287). BJ2 (melee only while hostile) is not judged. FALLBACKs: the hop, "
         "god mode, the reads, and the `.damage` that takes him to 15 % of his health (named, one hit; the health before is recorded, the selection is Balos). The fight, the click and the accept are a "
         "player's. Deviations from the SHEET text: BJ1 is judged in the Fight step (the Setup's step cannot carry a judged check); his place after the surrender is read once at d + 20 by the `.gps` of the "
         "selected Balos (the SHEET's d .. d + 20 window). ROWS: every step is judged on both modes (the rows package 20261118310000: faction 54, the surrender, the 90 s reset). The FALLBACK `.damage` to 15 % holds on both: `.damage` calls `DamageTaken` (`Commands.cpp:3030`), so the rows' hit events see it, and a hit to exactly 20 % makes him surrender on rows too. BJ6 is read by his reaction, not the wire: friendly at d + 85 and attackable again by d + 100 (the despawn and the respawn come in one update, which reaches the client as no `gone 5089`: i1-20261116-130513, w1-20261116-124845). KNOWN FAILS: none; Back judges the FIXED reset timer of item 2 of SHEET 8.2 (it compares before it subtracts, `fix:938-944`; the unfixed one could wrap and leave him friendly until a restart), merged, so Back is expected green on both modes. Item 3 (Balos never picks a new target and never evades when his victim leaves or dies) is fixed (`fix:948`) and no step of this card meets it: the lone lead stays in reach "
         "under god mode, and no player way in one card makes him lose his victim. The card ends with `.gm on`: he is back hostile beside One. "
         + FIXES + "RERUN: he is back hostile after 90 s of the surrender; start the card at least 120 s after the last one. About 6 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- render
ORDER_LINE = ("ORDER ON ONE WORLD (all nine cards): dt-sentry (leave 80 s before its rerun), dt-jaina-talk, dt-jaina-fight, dt-tabetha, dt-balos, dt-emberstrife, dt-stinky, "
              "dt-stinky-lost, dt-stinky-horde; leave 200 s between two Stinky cards (he is gone and back 180 s after the end or the loss), 120 s after dt-balos before its rerun, and "
              "let dt-emberstrife's respawn pass before its rerun. dt-jaina-talk and dt-jaina-fight never at the same time on one world: Orko's fight puts Jaina in "
              "combat and her dialog does not open.")


ROWS_UPDATES = ["rows:20261118310000", "rows:20261118340000"]
ROWS_UPDATES_BY_CARD = {"dt-jaina-talk": ["rows:20261118430000"]}  # a later rows update read only by these cards


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Dustwallow-Marsh/dt_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Dustwallow-Marsh/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Lead faction: %s" % c.lead_faction)
    L.append("# Plays like a player: the quest dialogs, the follow, the fights, the clicks and the turn-ins where the flow can be played; GM only for the setup "
             "(`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "dt"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Dustwallow Marsh"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-dustwallow-marsh/",')
    L.append("]")
    L.append('dungeon = "Dustwallow Marsh"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-dustwallow-marsh/", "trt:crates/trt/"] + ROWS_UPDATES + ROWS_UPDATES_BY_CARD.get(c.cid, []):
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-dustwallow-marsh"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % c.lead)
    L.append("group = false")
    L.append("")
    if c.setup["quests_rewarded"] or c.setup["quests_absent"]:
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
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        if st.timeout:
            L.append("timeout = %d" % st.timeout)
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


CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, lead, lead_faction, expect_fail, setup, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = "clear" if trash_why.startswith("clear") else "keep" if trash_why.startswith("keep") else "n/a"
        self.lead, self.lead_faction, self.setup = lead, lead_faction, setup
        self.setup_why, self.trash_why, self.expect_fail = setup_why, trash_why, expect_fail
        self.header = list(header) + [ORDER_LINE]
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, lead, lead_faction, expect_fail, setup, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, lead, lead_faction, expect_fail, setup, header, timeout))


def main():
    card_sentry()
    card_jaina_talk()
    card_jaina_fight()
    card_stinky()
    card_stinky_lost()
    card_tabetha()
    card_balos()
    card_stinky_horde()
    card_emberstrife()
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
