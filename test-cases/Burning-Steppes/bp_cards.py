import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Burning-Steppes/bp_cards.py"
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
    """One's own place after a hop or a walk: the `.gps` reads the selection, so One selects himself first. 'bp <tag> ok' when within `near` yd (2D)
    and |dz| < 3 of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'bp %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'bp %s ok ' .. t end return 'bp %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("bp %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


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
    return E("bp unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive%s and out of combat (%s); otherwise a pull, an earlier run's escort or a corpse is there and the card cannot be judged"
                   % (name, ", within 11 yd of One" if near else "", why))


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring One there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'bp %s=fallback' end return 'bp %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def from_point(tag, x, y, why):
    """One's distance to a point (2D) as trtDS, read by `.gps` (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtDS = nil return 'bp %s noread' end trtDS = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'bp %s d=' .. string.format('%%.1f', trtDS)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)




# ==== Burning Steppes pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "bp_floor.tsv"), "test-cases/Burning-Steppes/bp_cards.py", check=CHECK_ONLY)

GRARK, GRARK_E, GRARK_G = "Grark Lorkrub", 9520, 10
FRANK, FRANK_E, FRANK_G = "Franklin the Friendly", 14529, 4602
KLIN, KLIN_E, CLEAN_E = "Klinfran the Crazed", 14534, 14503
Q_GRK, QT_GRK = 4122, "Grark Lorkrub"  # the quest that Grark takes in carries his own name
Q_PRE, QT_PRE = 4121, "Precarious Predicament"
Q_KL, ITEM_KL, SHACKLES = 7636, 18708, 11286
FOES = ["Blackrock Ambusher", "Blackrock Raider", "Flamescale Dragonspawn", "Searscale Drake"]
GRARK_AT = (-7699.62, -1444.29, 139.871)  # Grark's spawn 10 (`cre`), point 1 of his path
P12 = (-7850.26, -1516.87)  # points 12 and 13 of the path: the first ambush
PT44 = (-7596.22, -1013.16)  # point 44: the last leg before the finale's point 45
PT36 = (-7746.58, -1125.16, 215.08)  # point 36: the laugh and a 5 s wait, past the passage by point 35
SPOTS = [  # the clear: the stronghold's ring by legs 1-11, the elemental and the broodling by leg 17, the dragonspawn camp by legs 22-23
    ("S1", -7699.6, -1444.3, 139.9, "Grark's spawn: legs 1-7 and Gruklash"),
    ("S2", -7763.1, -1536.2, 131.9, "point 10: legs 8-11"),
    ("S3", -7900.5, -1427.0, 150.3, "point 17: the elemental and the broodling"),
    ("S4", -7990.0, -1319.1, 133.7, "point 22: the five dragonspawn"),
]
FB_SPOT = {s[0]: FLOOR.go(0, s[1], s[2], s[3], "the clear: %s" % s[4]) for s in SPOTS}
A_AT = (-7590.0, -1380.0, 147.0)  # away spot: 127 yd north-east of Grark's spawn, off the stronghold's spawns
P_AT = (-7544.5, -1025.5, 255.0)  # stand spot of the finale: between point 45 and the shades' spot, about 12 yd from each
FB_A = FLOOR.go(0, A_AT[0], A_AT[1], A_AT[2], "away: 127 yd north-east of Grark's spawn")
FB_P = FLOOR.go(0, P_AT[0], P_AT[1], P_AT[2], "the finale's stand spot P")
FB_36 = FLOOR.go(0, PT36[0], PT36[1], PT36[2], "point 36, where Grark waits 5 s after the laugh")
assert 126 <= math.hypot(A_AT[0] - GRARK_AT[0], A_AT[1] - GRARK_AT[1]) <= 128
AWAY_MIN = 105  # yd: a walk that left Orko nearer than this to Grark's spawn is finished by the fallback

CLS_GRARK = ("npc_grark_lorkrubAI", ["CreatureEventAI"])
CLS_FRANK = ("npc_klinfranAI", ["CreatureEventAI"])
ROWS_NOTE = ("the rows update of this zone (SHEET 8.2: R1 for Grark, R2 for Franklin) is 20261115080000, in `depends`; the \"rows today\", D and (R1) / (R2) "
             "notes in the quotes describe a rows world before it")

TXT = {  # the monster-say / monster-emote record: pattern (plain find) per script text (-1000873 .. -1000888, `st`; benilla, unverified)
    "873": "prod me as if",
    "874": "get away with this incursion",
    "875": "RUN THEM THROUGH",
    "876": "next time you encounter",
    "877": "They come for you",
    "878": "Blackrock armies",
    "879": "On darkest wing",
    "880": "worst is yet to come",
    "881": "laughs",
    "882": "final stand",
    "883": "Kneel, Grark",
    "884": "found guilty",
    "885": "massive axe",
    "886": "raises his hand",
    "887": "End him",
    "888": "report back to Kargath",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


def _foes():
    return "trtFoes = { " + ", ".join("'%s'" % f for f in FOES) + " } "


LUA_BP = (
    _pat() + _foes() + "trtSay = {} trtCnt = {} trtDead = 0 trtDT = {} trtAoeN = 0 "
    # the record: monster says and emotes (the time of the first hearing, the count), the `.gps` / `.npc info` parse, the swing state, the deaths of
    # the ambush's creatures (one shared counter, the time each count was reached; the "X dies." lines only, a kill of the player's prints a second line)
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true return end "
    "if event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false return end local s = tostring(arg1) "
    "if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(s, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, nf = string.find(s, 'npcFlags: (%d+)') if nf then trtNF = tonumber(nf) end "
    "local _, _, ft = string.find(s, 'Faction Template: (%d+)') if ft then trtFT = tonumber(ft) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then "
    "for _, n in ipairs(trtFoes) do if string.find(s, n .. ' dies', 1, true) then trtDead = trtDead + 1 trtDT[trtDead] = GetTime() end end "
    "else for k, p in pairs(trtPat) do if string.find(s, p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() end end end end end) end return 'watch' end "
    # a fresh record for a run (the globals live until a relog)
    "function trtreset() trtSay = {} trtCnt = {} trtDead = 0 trtDT = {} trtDB = 0 trtKE = {} trtAoeN = 0 trtAoe = nil trtB0 = nil trtHL = nil trtSwT = nil trtNF = nil trtAcc = nil "
    "trtOpt = nil trtS = nil trtPull = nil trtK = nil trtGX = nil trtGY = nil trtGZ = nil trtFT = nil "
    "trtL = GetTime() trtF = GetTime() trtH = GetTime() trtWV = GetTime() return 'bp reset' end "
    # a wave's own deaths: trtDB is the shared counter at the wave's text, so a wild death before it is not the wave's; trtKE[n] is the time the wave's
    # last needed death was read (or the time the fight ended without it)
    "function trtwave(n, need) trtKE = trtKE or {} trtKE[n] = trtDT[(trtDB or 0) + need] or GetTime() return 'bp k' .. n .. ' clock' end "
    "function trtKT(n) return (trtKE and trtKE[n]) or trtAcc or GetTime() end "
    "function trtwd(n, need) local c = trtDead - (trtDB or 0) return 'bp k' .. n .. ' dies=' .. (c >= need and 'ok' or 'no') .. ' n=' .. c end "
    # a text's first hearing against a base time: 'bp sayK=ok dt=..' inside [lo, hi] seconds of the base, off outside it, none when never heard
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'bp say' .. k .. '=none' end if not b then return 'bp say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'bp say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'bp say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtn(k) return 'bp n' .. k .. '=' .. tostring(trtCnt[k] or 0) end "
    # a quest by its title: isComplete (nil open, 1 complete, -1 failed)
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'bp q=complete' elseif d == -1 then return 'bp q=failed' end return 'bp q=open' end end return 'bp q=absent' end "
    # a unit as Orko sees it: the selected unit is the name, alive (the health: UnitIsDead also reads stand state 7), (near: within 11 yd), in or out of combat
    "function trtunit(n, near) if UnitName('target') ~= n then return 'bp unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'bp unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'bp unit=far' end "
    "return 'bp unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog: the accept and the turn-in by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtqdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end return 'bp dlg=' .. tostring(t) end "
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
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the swing: AttackTarget() toggles it, so a plain start is made only when it is off
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    # a hostile of the ambushes as the target: alive, attackable, one of the names
    "function trtisfoe(n) for _, f in ipairs(trtFoes) do if n == f then return true end end return false end "
    "function trtfoe() return UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and trtisfoe(UnitName('target')) end "
    "function trtfight0() trtB0 = nil trtHL = nil trtSwT = nil trtDB = trtDead return 'bp fight0' end "
    # one tick of a fight: a foe as the target (the nearest enemy, a pick that is none of the names is let go); the swing is started only within 9.9 yd and
    # started again until a blow of Orko's (a hit or a miss in the combat log) has named a foe within 4 s, at most once in 2.5 s; with ns it never swings
    # (a swing from 9.9 yd is refused on a foe still running in); with aoe, once 20 s of his own blows have passed with the foe alive (or 60 s after the
    # wave's text when no blow ever landed), the named FALLBACK blow (`.aoedamage 20000 30`, the player's valid targets only: Grark and Nuzrak are friendly
    # to Orko), at most once in 5 s, counted in trtAoeN
    "function trtfb(ns, aoe) if not trtHF then trtHF = CreateFrame('Frame') trtHF:RegisterEvent('CHAT_MSG_COMBAT_SELF_HITS') "
    "trtHF:RegisterEvent('CHAT_MSG_COMBAT_SELF_MISSES') trtHF:SetScript('OnEvent', function() if arg1 then for _, f in ipairs(trtFoes) do "
    "if string.find(arg1, f, 1, true) then trtHL = GetTime() trtB0 = trtB0 or trtHL end end end end) end "
    "if not trtfoe() then TargetNearestEnemy() end if not trtfoe() then ClearTarget() return false end "
    "if not ns and CheckInteractDistance('target', 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then trtSwT = GetTime() AttackTarget() end "
    "if aoe then local b = trtB0 or (trtWV and trtWV + 40) if b and GetTime() - b >= 20 and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() "
    "trtAoeN = trtAoeN + 1 SendChatMessage('.aoedamage 20000 30', 'SAY') end end return false end "
    # Grark as his escort's player follows him: a foe in the fight gets the fight tick, else Grark is selected and followed; with ns (every follow between
    # the fights) no fight tick at all: Grark is followed on and a foe met on the way is left to the next wave's fight (no swing at a runner, no FALLBACK
    # blow at a camp the wave has not called). The client refuses FollowUnit on a hostile, so no foe is ever followed
    "function trtkg(aoe, ns) if UnitAffectingCombat('player') and not ns then if not trtfoe() then TargetNearestEnemy() end "
    "if trtfoe() then trtfb(ns, aoe) return false end ClearTarget() end "
    "if UnitName('target') ~= 'Grark Lorkrub' or UnitHealth('target') <= 0 then TargetByName('Grark Lorkrub', true) return false end "
    "FollowUnit('target') return false end "
    # the dialog as the client has it (Franklin's gossip window), benilla's gossip lists give two values per quest
    "function trtdlg() if GossipFrame and GossipFrame:IsVisible() then return 'gossip' end if QuestFrame and QuestFrame:IsVisible() then return 'quest' end return 'none' end "
    "function trtopen() return trtdlg() ~= 'none' end "
    "function trtnopt() local t = { GetGossipOptions() } return math.floor(table.getn(t) / 2) end "
    "function trttl(y) if not y or y == '' then return '-' end if GossipFrame and GossipFrame:IsVisible() and "
    "string.find(tostring((GetGossipOptions())), y, 1, true) then return 'ok' end return 'no' end "
    "function trtread(y) local d = trtdlg() local o = 0 if d == 'gossip' then o = trtnopt() end "
    "return 'bp dlg=' .. d .. ' opts=' .. o .. ' tl=' .. trttl(y) .. ' o1=' .. tostring((GetGossipOptions())) end "
    "function trtclose() local r = 'none' if GossipFrame and GossipFrame:IsVisible() then CloseGossip() r = 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then CloseQuest() r = 'quest' end return 'bp closed ' .. r end "
    "function trtnm() return 'bp nm=' .. tostring(UnitName('target')) end "
    # two kept `.gps` readings and their distance (the same-level premise, the stand-still)
    "function trtkeep(k) trtK = trtK or {} trtK[k] = { trtGX, trtGY, trtGZ } trtGX = nil trtGY = nil trtGZ = nil return 'bp kept ' .. k end "
    "function trtcmp(a, b, md, mz, tag, sl) local p = trtK and trtK[a] local q = trtK and trtK[b] "
    "if not (p and q and p[1] and q[1]) then return 'bp ' .. tag .. ' noread' end "
    "local d = math.sqrt((p[1] - q[1]) ^ 2 + (p[2] - q[2]) ^ 2) local dz = math.abs(p[3] - q[3]) "
    "local t = ' d=' .. string.format('%.1f', d) .. ' dz=' .. string.format('%.1f', dz) "
    "if d <= md and dz < mz + (sl or 0) * d then return 'bp ' .. tag .. ' ok' .. t end return 'bp ' .. tag .. ' off' .. t end "
    "return 'bp helpers'")

SETUP_WHY = "the fixed cost of a run: the clear of the path, one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"
TRASH_WHY_GRARK = ("the stronghold's ring of elites (faction 40, 0 to 35 yd from legs 1-11, respawn 300-500 s) and the dragonspawn camp by legs 22-23 would hold Orko in "
                   "fights while Grark walks on, and the lost check fails the escort at 100 yd; one `.aoedamage 20000 55` at each of the path's spots clears them in Setup "
                   "(the player's valid targets only: Grark is friendly to Orko and untouched), and Franklin's loop is 65 yd or more from every spot")
TRASH_WHY_LOST = ("the stronghold's ring of elites by legs 1-11 (faction 40, 0 to 35 yd, respawn 300-500 s) would hold Orko in a fight at the hop and on the walk away; one "
                  "`.aoedamage 20000 55` at the spawn and at point 10 clears it in Setup (the player's valid targets only: Grark is friendly to Orko and untouched)")
TRASH_WHY_KLIN = ("Franklin walks his own 145-point loop, so the hop is to his live spot, and a `.aoedamage` near him is forbidden: he is neutral, a valid target, and "
                  "any damage to him calls The Cleaner. Monsters stand by the loop (a worg 3.6 yd from point 12, broodlings by points 27 and 96, a dragonspawn by point 79, "
                  "a drake and the level-60 Hematos by points 91-92): they may pull One while GM is off, but they are not hostile to Franklin (1194) or Klinfran (90) and "
                  "change nothing of the event; the Setup's unit premise (Franklin out of combat) and a record of One's combat at the select keep it visible")


def _world_header(run, who):
    return (
        "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-burning-steppes loaded: %s) and on a rows world (rows run: i3 / w1, the module not "
        "loaded: %s). %s. The world picks the mode; the card neither cleans nor switches it, and the Setup records the unit's AI class as the world proof (W2). "
        "Quote keys: bs = modules/mod-zone-burning-steppes/src/burning_steppes.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, st = sql/base/tw_world_script_texts.sql, "
        "swp = sql/base/tw_world_script_waypoint.sql, cre = sql/base/tw_world_creature.sql, misc = modules/mod-miscellaneous; the rows of SHEET 1 (W, GL, KL, Q) "
        "are cited in the quotes. Setup is the shortest legal way to the subject: god mode, the clear of the path, one hop, the premises and the AI read; the accepts, "
        "the follow, the fights, the walks, the gossip clicks and the turn-ins are a player's, GM off. A quest's server state is read by `.quest status` (never "
        "`.quest complete` as a premise). The dialog frames, Grark's lines, the gossip option and The Cleaner's say as benilla shows them are unverified until a first run; "
        "a text that differs is recorded and the quote corrected. A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is "
        "not, and the client drops it at the next visibility pass). Every window hangs on a mark set inside its own step; a chat forbid has a `.gps` reply inside its "
        "window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors." % (run, who, ROWS_NOTE[0].upper() + ROWS_NOTE[1:]))


HEADER_GRARK = _world_header(
    "Grark's escort AI, the accept hook of 4121 and the ambush waves", "Grark runs the zone's EventAI rows and 4121's start script, so the escort, the waves, the "
    "lost check and the finale run as rows")
HEADER_KLIN = _world_header(
    "Franklin's AI: the option under 7636, the select, the transform to Klinfran and The Cleaner", "Franklin runs the zone's EventAI rows: the option under 7636, the "
    "select, the transform and The Cleaner's summon; The Cleaner's own AI is mod-miscellaneous's, on a rows world The Cleaner's rows, 20261115150000")


MELEE_ON = A({"melee": True}, "the lead holds melee on the foe he has selected, as a player does: turned to it and within reach")
# the follow on Grark outlives the fight tick (the client refuses FollowUnit on a hostile and leaves a running follow alone) and the hold's turn does not
# end it: the follow turned Orko back to Grark under the hold (w1-20261115-071555, Drakes: the face turned -153 deg twice, 06:24:05.672 and 06:24:06.706,
# the swing refused for the facing at 07:24:06.673 and the follow ended only by the first landed blow); a walk of the host's ends it
FOLLOW_END = A({"walk": 1}, "a host walk ends the client's follow on Grark before the hold (the hold's turn does not, and the follow turns Orko back to Grark)")
# the first swing waits a second after the hold's turn: a swing sent in the turn's own frame is refused for the facing (i1-20261115-045557, Drakes 05:05:50.870)
SWING_WAIT = lua("trtSwT = GetTime() - 1.5 return 'bp swing wait'", "the first swing comes 1 s after the hold has turned Orko to the foe")
MELEE_OFF = A({"melee": False}, "the hold ends and the swing stops before he follows Grark again")
MELEE_OFF_K = A({"melee": False}, "the hold ends and the swing stops: the fight is over or was never his")


def status_check(tag, qid, state, text, premise=False, rewarded=None):
    out = [E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=premise, quote=text)]
    if rewarded:
        out.append(E("Rewarded: %s" % rewarded, "chat", after=tag, before=tag + "e", mn=1, premise=True,
                     quote="quest %d is%s rewarded for the seat; otherwise the seat is spent and the card cannot be judged" % (qid, " not" if rewarded == "No" else "")))
    return out


def q(s):
    """A Lua double-quoted literal (the texts hold apostrophes)."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def hold_clock(expr, secs, every=0.25, mx_extra=60, mk=None, c=None):
    """Hold the step until `secs` seconds after the clock expression (a Lua number), at most secs + mx_extra s; a still escort (rows) ends it at once."""
    return until("return trtNF ~= 0 or GetTime() - (%s) >= %g" % (expr, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def read_nf(tag):
    """The premise of every step after Start: the escort began (npc flags 0 at the accept, kept by the `.npc info` parse); rows today: 2."""
    return lread(tag, "return 'bp nf=' .. tostring(trtNF)", "the premise of the step: Grark's npc flags as `.npc info` read them at the accept + 1 s")


def nf_check(tag):
    return E("bp nf=0", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the escort began: the `.npc info` read at the accept + 1 s said npc flags 0 (GL1); otherwise Grark lies at his spawn (D1, rows: R1) and the step cannot be judged")


def say_read(tag, key, base, lo, hi, what):
    return lread(tag, "return trtsayat('%s', %s, %g, %g)" % (key, base, lo, hi), what)


def say_check(tag, key, text):
    return E("bp say%s=ok" % key, "lua", after=tag, before=tag + "e", mn=1, quote=text)


def pick_grark():
    return [pick(GRARK, every=0.5, mx=16), w(0.5)]


def grark_from(tag, x, y, why):
    """Grark's distance to a point (2D) as trtD, read by `.gps` of the selected Grark (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetByName('Grark Lorkrub', true) return 'bp pre'", "Grark by name: the `.gps` reads the selection (a frame late)"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: Grark's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtGD = nil return 'bp %s noread' end trtGD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'bp %s d=' .. string.format('%%.1f', trtGD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


# ---------------------------------------------------------------------------------------------------------------------------------------- Grark steps
def setup_grark(spots, text):
    """The Setup of the Grark cards: god mode, the clear, the hop to Grark, his premises, 4122 by GM, the W2 read, GM off."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_BP, "the card's Lua helpers: the monster-say record, the death counts, the quest dialog, the follow and the fight ticks"),
            lua("trtreset() return trtwatch()", "the record is armed and cleared (the globals live until a relog)"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    for s in SPOTS:
        if s[0] in spots:
            acts += [say(FB_SPOT[s[0]], "FALLBACK, setup: the clear, a hop to %s (no game_tele names the place)" % s[4]), w(4),
                     say(".aoedamage 20000 55", "FALLBACK, the trash: what stands within 55 yd dies (the wire deaths are recorded); Grark is friendly and untouched"), w(3)]
    acts += [say(".go creature %d" % GRARK_G, "FALLBACK, setup: the one hop to Grark where he is (at rest, his spawn)"), w(8)]
    acts += [lua("TargetByName('%s', true) return 'bp pre'" % GRARK, "Grark by name (a frame late)"), w(0.5),
             lua("if UnitName('target') ~= '%s' or UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') SendChatMessage('%s', 'SAY') "
                 "return 'bp respawn=fallback' end return 'bp respawn=none'" % (GRARK, FB_SPOT["S1"]),
                 "FALLBACK, setup: Grark is not there (an earlier run's corpse lies where he died, a cell nobody updates): `.respawn` removes the corpse and "
                 "puts him back at his spawn (`Creature::RemoveCorpse` relocates to the respawn point), so One hops there after him; recorded"), w(4)]
    acts += here("sp", GRARK_AT[0], GRARK_AT[1], GRARK_AT[2], 15, "the place read after the hop: Orko on Grark's level, within reach")
    acts += [pick(GRARK, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % GRARK, "Grark: alive, within 11 yd of Orko, out of combat")
    acts += npc_info("ni", "his flags and faction before the accept")
    acts += [lua("if trtFT and trtFT ~= 29 then SendChatMessage('.die', 'SAY') return 'bp faction=die' end return 'bp faction=ok'",
                 "FALLBACK, setup: the faction is not 29 (an earlier capture run left 85): `.die` and `.respawn` with him selected bring him back as the template has him; recorded"), w(2),
             lua("if trtFT and trtFT ~= 29 then SendChatMessage('.respawn', 'SAY') return 'bp faction=respawn' end return 'bp faction=none'", "FALLBACK, setup: the corpse comes back; recorded"), w(3),
             pick(GRARK, every=0.5, mx=16), w(0.5)]
    acts += npc_info("n2", "his flags and faction again after the fallback, if it ran")
    acts += aiinfo_read("ai", "the selected Grark")
    acts += [SELF, w(0.5), say(".quest add %d" % Q_GRK, "FALLBACK, setup: 4122 by GM (its giver Lexlort stands in Kargath, Badlands)"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("q1", Q_GRK, "Q1: 4122 has no objectives and is complete at once")
    acts += lread("it", "return 'bp item%d=' .. trtcount(%d)" % (SHACKLES, SHACKLES), "Q1: the bag scan: the Thorium Shackles 11286")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [here_check("sp", "same-level: the hop put Orko on Grark's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, or the hop to his spawn after the `.respawn` fallback, `cre`); otherwise cannot judge"),
           unit_premise("v0", GRARK, "faction 29 is Orgrimmar's, friendly to a Horde player", near=True),
           E("npcFlags: 2.", "chat", after="n2", before="n2e", mn=1, premise=True,
             quote="GL1: at rest Grark is a quest giver (npc flags 2); otherwise an earlier run's escort is not over (he is back at his 900 s respawn) and the card cannot be judged"),
           E("Faction Template: 29.", "chat", after="n2", before="n2e", mn=1, premise=True,
             quote="GL28: at rest Grark has faction 29 (an earlier capture left 85 until its respawn); otherwise cannot judge")]
    chk += aiinfo_checks("ai", CLS_GRARK, "Grark", "the stock EventAI row, `ai_name` 'EventAI' on 9520")
    chk += status_check("q1", Q_GRK, "COMPLETE", "Q1: the server holds 4122 as COMPLETE at once, it has no objectives (`.quest status`, `Commands.cpp:4276`); otherwise cannot judge",
                        premise=True, rewarded="No")
    chk.append(E("bp item%d=1" % SHACKLES, "lua", after="it", before="ite", mn=1, premise=True,
                 quote="Q1: 4122 gives the Thorium Shackles at its accept (`Player.cpp:15028`): the bag scan counts one; otherwise cannot judge"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def hand_in():
    """Q3: Orko turns 4122 in at Grark's dialog and accepts 4121 from it (mark acc)."""
    acts = [lua("trtreset() return trtwatch()", "the record is armed afresh at the hand-in (no earlier run's clock is left)")]
    acts += pick_grark()
    acts += [click(GRARK_G, "the player's click on Grark opens his quest dialog (4122 to take in, 4121 to offer)"), w(1)]
    acts += lread("dm", "return trtqdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtturnin('%s') return r == 'reward'" % QT_GRK, every=2, mx=12, mk="r",
                   c="the player works the dialog of 4122 to the reward (Grark takes the quest in; the Shackles stay)"), w(2)]
    acts += status_read("t1", Q_GRK, "Q3: 4122 as the server holds it after the turn-in (rewarded)")
    acts += lread("t2", "return 'bp item%d=' .. trtcount(%d)" % (SHACKLES, SHACKLES), "Q3: the bag scan: the Shackles stay")
    acts += pick_grark()
    acts += [click(GRARK_G, "the player's click on Grark again: his dialog now offers 4121"), w(1.5),
             until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % QT_PRE, every=2, mx=10, mk="acc",
                   c="the player presses Accept on 4121 \"Precarious Predicament\" (the clock trtAcc is the accept: the escort's hook runs at it)"), w(0.5)]
    acts += lread("ap", "return trtAcc and 'bp accept=pressed' or 'bp accept=none'", "the accept was pressed on Grark's dialog (the flow, not the dialog's text)")
    acts += lread("qa", "return trtq('%s')" % QT_PRE, "the quest log's 4121 after the accept")
    chk = [E("Rewarded: Yes", "chat", after="t1", before="t1e", mn=1, premise=True,
             quote="Q3: Grark takes 4122 in: the server holds it as rewarded (`rel:2606`, `Player.cpp:15194`); otherwise the turn-in was not played and the step cannot be judged"),
           E("bp item%d=1" % SHACKLES, "lua", after="t2", before="t2e", mn=1,
             quote="Q3: and the Shackles stay in the bags (4122's reward is nothing, 4121 needs them): the bag scan counts one"),
           E("bp accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="Grark's dialog offered 4121 and its Accept was pressed (the flow's own read); otherwise the accept was not played and the step cannot be judged"),
           E("bp q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="4121 is in the quest log and neither complete nor failed after the accept (Horde only, after 4122); otherwise the accept did not happen")]
    return Step("Hand-in", "Orko turns 4122 in at Grark and accepts 4121 from his dialog (Q3)", acts, chk, timeout=120)


def start_step(texts_chk, follow):
    """GL1, GL2 at the accept + 1 and + 9 s; with `follow`, GL3 at 25..70 s (Orko follows Grark from acc + 10)."""
    acts = pick_grark() + [hold_until("trtAcc", 1, every=0.25)]
    acts += [lua("trtNF = nil return 'bp nf clear'", "the flags are read afresh at the accept + 1 s")]
    acts += npc_info("f1", "GL1: at the accept + 1 s Grark's npc flags and faction (GM mode stays off: the command asks the account's level)")
    acts += aiinfo_read("ai2", "the selected Grark (recorded: the EscortAI line)")
    acts += status_read("qs", Q_PRE, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += pick_grark()
    acts += [until("return GetTime() - trtAcc >= 9", every=0.25, mx=80, mk="a9", c="the window of -1000873 closes at the accept + 9 s")]
    acts += say_read("s873", "873", "trtAcc", 1, 9, "GL2: the first line, -1000873, in the accept + 1..9 s")
    chk = [E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="GL1: the accept starts the escort: his npc flags go to 0 (`bs:385-396`, `esc:513`); `.npc info` at the accept + 1 s says \"npcFlags: 0.\"; rows today: flags 2 (D1, R1); "
                   "this is the premise of every later step"),
           E("Faction Template: 29.", "chat", after="f1", before="f1e", mn=1, premise=True,
             quote="Grark keeps faction 29 while he escorts (friendly to a Horde player); otherwise cannot judge"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_PRE, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="the server holds 4121 as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`); otherwise the accept did not happen"),
           E("AIName: ", "chat", after="ai2", before="ai2e", mn=1, premise=True, quote="the `.npc aiinfo` reply came (its class is recorded in the chat log)"),
           say_check("s873", "873", "GL2: point 1 says -1000873 \"I know the way, insect...\" (`bs:147-149`, `st`; benilla, unverified text) 1 to 9 s after the accept (the first move comes 2.5 s "
                                    "after it, `esc:30`); rows today: nothing (D2, R1)")]
    if follow:
        acts += [until("trtkg(false, true) return trtNF ~= 0 or GetTime() - trtAcc >= 70", every=1, mx=100, mk="p70",
                       c="Orko follows Grark (FollowUnit, a player's) to 70 s after the accept; a still Grark (rows) ends it at once")]
        acts += say_read("s874", "874", "trtAcc", 25, 70, "GL3: point 7's line, -1000874, in the accept + 25..70 s")
        chk.append(say_check("s874", "874", "GL3: at point 7 Grark says -1000874 \"Surely you do not think that you will get away with this incursion...\" (`bs:151-153`, `st`; benilla, "
                                            "unverified text) 25 to 70 s after the accept (about 41 s by the path); rows today: nothing (D2)"))
    return Step("Start", "Orko accepts 4121: Grark's npc flags go to 0, he walks and speaks (GL1, GL2" + (", GL3)" if follow else ")"), acts, chk, timeout=150 if follow else 90)


def probe_step(mk):
    """The gps probe that gives a chat forbid its chat line, closed by the mark `mk` + 'e'."""
    return gps_probe(mk) + [mark(mk + "e")]


def dies_forbid(after, before, why):
    return F("Grark Lorkrub dies.", "combat", after=after, before=before,
             quote="GL16: Grark does not die in the fight (the walk would fail 4121, `esc:168-178`): no combat-log line \"Grark Lorkrub dies.\" from the step's start to its end (%s); "
                   "a `.gps` reply is inside the window" % why)


def cleanup_grark():
    return [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest remove %d" % Q_PRE, "FALLBACK, cleanup, not judged: 4121 goes, so a rerun starts clean"), w(1.5),
            say(".quest remove %d" % Q_GRK, "FALLBACK, cleanup, not judged: 4122 goes"), w(1.5),
            say(".additem %d -1" % SHACKLES, "FALLBACK, cleanup, not judged: the Thorium Shackles go"), w(1.5), NO_TARGET, w(0.5)]


def ambush(name, S, n, base, lo, hi, key_s, key_e, seen, need, total, what, quote_s, quote_e, g12=False):
    """An ambush: the start text in its window (mark w<n>), the summons seen and attacking, the fight to the wave's `need` deaths (mark k<n>; the C++
    speaks at `total` summon deaths in all), the end text, the probe."""
    w_, wa, wb, k_ = "w%d" % n, "w%da" % n, "w%db" % n, "k%d" % n
    acts = read_nf("nf%d" % (n + 2))
    acts += [until("if trtSay['%s'] ~= nil then return true end trtkg(false, true) return trtNF ~= 0 or GetTime() - (%s) >= %d" % (key_s, base, hi), every=0.5,
                   mx=int(hi * 2 + 160), mk=w_,
                   c="Orko follows Grark (no fight tick on the way: a swing at a summon still running in is refused) until -1000%s is heard, at most %d s from the base"
                     % (key_s, hi)),
             lua("trtWV = trtSay['%s'] or GetTime() trtfight0() return 'bp %s clock'" % (key_s, w_),
                 "the clock of the ambush: the time the text was heard; the wave's death count starts here")]
    acts += say_read("sw%d" % n, key_s, base, lo, hi, what)
    acts += [until("trtfb(true) return GetTime() - trtWV >= 4", every=0.25, mx=60, mk=wa,
                   c="Orko keeps the foe in sight with no swing to 4 s after the text: the window of the summons' first moves (a swing from 9.9 yd is refused on a runner)"),
             FOLLOW_END, MELEE_ON, SWING_WAIT,
             until("trtfb(false) return GetTime() - trtWV >= 20", every=0.5, mx=80, mk=wb,
                   c="Orko swings at the nearest foe within reach, restarted until a blow names it, to 20 s after the text: the window of the attack starts"),
             until("trtfb(false, true) return trtDead - trtDB >= %d or trtNF ~= 0 or GetTime() - trtWV >= 240" % need, every=0.5, mx=520, mk=k_,
                   c="Orko fights on until %d deaths of the wave's creatures are read since its text (the 'dies' lines), at most 240 s after the text; after 20 s of his "
                     "own blows (60 s after the text if none landed) the named FALLBACK `.aoedamage 20000 30` ends a fight he cannot win alone (the lab character's "
                     "damage), at most once in 5 s" % need),
             MELEE_OFF, lua("return trtwave(%d, %d)" % (n, need), "the clock k of the wave's end: the time its last needed death was read"), w(0.5)]
    acts += lread("ao%d" % n, "return 'bp aoe=' .. trtAoeN", "a record, not judged: how many FALLBACK blows ended a fight")
    acts += lread("kd%d" % n, "return trtwd(%d, %d)" % (n, need), "GL5 / GL7: the wave's deaths read")
    acts += [until("return GetTime() - trtKT(%d) >= 4" % n, every=0.25, mx=60, c="to 4 s after the wave's last death: the window of the closing text")]
    acts += say_read("se%d" % n, key_e, "trtKT(%d)" % n, -1, 3, "the closing text, -1000%s, in k..k+3 s (a second of slack before: the say and the death line come in one tick)" % key_e)
    chk = [nf_check("nf%d" % (n + 2)), say_check("sw%d" % n, key_s, quote_s)]
    for (e, c_, what_) in seen:
        chk.append(E("seen %d " % e, "wire", after=S, before=wa, mn=c_, per_unit=True,
                     quote="%s: %d wire `seen %d ` from the step's start to 4 s after the text (the summons stand where the C++ puts them)" % (what_, c_, e)))
    for (e, c_, what_) in seen:
        chk.append(E("attack start by %d on player" % e, "wire", any_=["melee by %d on player" % e], after=w_, before=wb, mn=1,
                     quote="%s: and a creature of %d attacks the player in the 20 s after the text (`bs:312-316`): a wire `attack start by %d on player`, or its "
                           "`melee by %d on player` (a summon created already attacking sends its attack start before the client has it, so only its blows show)"
                           % (what_, e, e, e)))
    chk += [E("bp k%d dies=ok" % n, "lua", after="kd%d" % n, before="kd%de" % n, mn=1,
              quote="the summons' count reaches %d (one counter of summon deaths, `bs:320-340`): %d \"dies\" lines of the wave's creature names since its text (the "
                    "kill's \"You have slain\" line is not counted; a wild death of the same names inside the fight would count too and is the residual risk)"
                    % (total, need)),
            say_check("se%d" % n, key_e, quote_e)]
    return acts, chk, w_, wa, wb, k_


def card_grark():
    S = step_marks(["Hand-in", "Start", "Ambush 1", "Ambush 2", "Drakes", "Climb", "Finale", "End"])
    setup = setup_grark([s[0] for s in SPOTS], "Setup: god mode, the path cleared at four spots, one hop to Grark, his flags and faction, his AI class (W2) and 4122 taken")
    h_in = hand_in()
    start = start_step(None, True)

    # Ambush 1: point 12
    acts, chk, w_, wa, wb, k_ = ambush(
        "Ambush 1", S["Ambush 1"], 1, "trtAcc", 80, 150, "875", "876", [(9522, 2, "GL4"), (9605, 2, "GL4")], 4, 4, "GL4: -1000875 in the accept + 80..150 s",
        "GL4: at point 12 Grark says -1000875 \"RUN THEM THROUGH BROTHERS!\" (`bs:154-162`, `st`; benilla, unverified text) 80 to 150 s after the accept (about 107 s by the path); rows: nothing (D3)",
        "GL5: with four deaths Grark says -1000876 \"I doubt you will be so lucky...\" (`bs:320-330`, `st`; benilla, unverified text) in k..k+3 s and the walk resumes; rows: nothing (D3)")
    acts += [until("return GetTime() - trtKT(1) >= 15", every=0.25, mx=100, c="to 15 s after the wave's fourth death: the window of the walk's resumption")]
    acts += grark_from("g12", P12[0], P12[1], "his distance from point 12 (-7850.26 -1516.87) after the fight")
    acts += lread("gm", "return (trtGD and trtGD > 5) and 'bp g12=moved' or 'bp g12=still'", "GL5: Grark more than 5 yd from point 12 in k+4..k+15 s")
    acts += probe_step("pg")
    chk += [E("bp g12=moved", "lua", after="gm", before="gme", mn=1,
              quote="GL5: the walk resumes: Grark stands more than 5 yd from point 12 at k+15 s (he waits 3 s at point 13, `swp`; the `.gps` of the selected Grark); rows: no walk (D3)"),
            dies_forbid(S["Ambush 1"], "pge", "the first ambush")]
    s_a1 = Step("Ambush 1", "At point 12 two Ambushers and two Raiders attack: Orko kills them, Grark says his lines and walks on (GL4, GL5)", acts, chk, timeout=480)

    # Ambush 2: point 24
    acts, chk, w_, wa, wb, k_ = ambush(
        "Ambush 2", S["Ambush 2"], 2, "trtKT(1)", 110, 200, "877", "878", [(9522, 2, "GL6"), (7042, 2, "GL6")], 4, 8, "GL6: -1000877 in k1+110..200 s",
        "GL6: at point 24 Grark says -1000877 \"They come for you, fool!\" (`bs:163-171`, `st`; benilla, unverified text) 110 to 200 s after the first wave's fourth death (about 135 s); rows: nothing (D3)",
        "GL7: with eight summon deaths in all (the second wave's four) Grark says -1000878 \"What do you think you accomplish from this, fool?...\" (`bs:331-335`, `st`; benilla, unverified text) in k..k+3 s; rows: nothing (D3)")
    acts += probe_step("pg2")
    chk.append(dies_forbid(S["Ambush 2"], "pg2e", "the second ambush"))
    s_a2 = Step("Ambush 2", "At point 24 two Ambushers and two Dragonspawn attack: Orko kills them, eight deaths in all (GL6, GL7)", acts, chk, timeout=540)

    # Drakes: points 28 and 30
    acts = read_nf("nf5")
    acts += [until("trtkg(false, true) return trtNF ~= 0 or GetTime() - trtKT(2) >= 80", every=0.5, mx=200, mk="d80",
                   c="Orko follows Grark to 80 s after the eighth death, no fight tick (the drakes stand near point 30 and wait for the text; a FALLBACK blow would kill them); "
                     "the three Searscale Drakes are summoned at point 28, 35 to 80 s in"),
             until("if trtSay['879'] ~= nil then return true end trtkg(false, true) return trtNF ~= 0 or GetTime() - trtKT(2) >= 130", every=0.5, mx=200, mk="w3",
                   c="Orko follows on until -1000879 is heard, at most 130 s after the eighth death"),
             lua("trtWV = trtSay['879'] or GetTime() trtfight0() return 'bp w3 clock'", "the clock of the third ambush: the time the text was heard; the wave's death count starts here")]
    acts += say_read("sw3", "879", "trtKT(2)", 50, 130, "GL9: -1000879 in k2+50..130 s")
    acts += [until("trtfb(true) return GetTime() - trtWV >= 5", every=0.25, mx=60, mk="w3a", c="no swing to 5 s after the text: the window of the drakes' attack starts"),
             FOLLOW_END, MELEE_ON, SWING_WAIT,
             until("trtfb(false, true) return trtDead - trtDB >= 3 or trtNF ~= 0 or GetTime() - trtWV >= 240", every=0.5, mx=520, mk="k3",
                   c="Orko fights on until the three drakes' deaths are read since the text, at most 240 s after it; the FALLBACK blow as in the ambushes"),
             MELEE_OFF, lua("return trtwave(3, 3)", "the clock k3 of the wave's end: the time the third drake's death was read"), w(0.5)]
    acts += lread("ao3", "return 'bp aoe=' .. trtAoeN", "a record, not judged: how many FALLBACK blows ended a fight")
    acts += lread("kd3", "return trtwd(3, 3)", "GL10: the wave's deaths read")
    acts += [until("return GetTime() - trtKT(3) >= 4", every=0.25, mx=60, c="to 4 s after the eleventh death: the window of the closing text")]
    acts += say_read("se3", "880", "trtKT(3)", -1, 3, "GL10: -1000880 in k3..k3+3 s")
    acts += lread("or", "return 'bp order 879=' .. tostring(trtSay['879']) .. ' 880=' .. tostring(trtSay['880'])", "a record, not judged (SHEET item 2): the times of -1000879 and -1000880")
    acts += probe_step("pg3")
    chk = [nf_check("nf5"),
           E("seen 7046 ", "wire", after=S["Drakes"], before="d80", mn=3, per_unit=True,
             quote="GL8: at point 28 three Searscale Drakes stand 1 to 7 yd from point 30 (`bs:172-176`, `bs:295-309`): three wire `seen 7046 ` from the step's start to 80 s after the eighth death "
                   "(35 to 80 s in); rows: nothing (D3)"),
           say_check("sw3", "879", "GL9: at point 30 Grark says -1000879 \"On darkest wing they fly...\" (`bs:177-195`, `st`; benilla, unverified text) 50 to 130 s after the eighth death; "
                                   "the drakes may pull Orko before it (the order is recorded, item 2); rows: nothing (D3)"),
           E("attack start by 7046 on player", "wire", after=S["Drakes"], before="w3a", mn=3,
             quote="GL9: the three drakes attack the player (`bs:177-195`): three wire `attack start by 7046 on player` from the step's start to 5 s after -1000879"),
           E("bp k3 dies=ok", "lua", after="kd3", before="kd3e", mn=1,
             quote="GL10: the summons' count reaches 11 in all (one counter, `bs:336-340`): three \"dies\" lines of the drakes since -1000879"),
           say_check("se3", "880", "GL10: with eleven deaths Grark says -1000880 \"The worst is yet to come!\" (`bs:336-340`, `st`; benilla, unverified text) in k3..k3+3 s; rows: nothing (D3)"),
           dies_forbid(S["Drakes"], "pg3e", "the drakes")]
    s_dr = Step("Drakes", "At point 28 three Searscale Drakes stand by point 30 and attack at 30: Orko kills them, eleven deaths in all (GL8, GL9, GL10)", acts, chk, timeout=540)

    # Climb: the laugh at point 36
    acts = read_nf("nf6")
    acts += [until("if trtSay['881'] ~= nil then return true end trtkg(false, true) return trtNF ~= 0 or GetTime() - trtKT(3) >= 90", every=1, mx=130, mk="l",
                   c="Orko follows Grark to point 36 as on the path, until the laugh is heard, at most 90 s after the eleventh death"),
             lua("trtL = trtSay['881'] or GetTime() return 'bp l clock'", "the clock of the climb: the time the laugh was heard")]
    acts += say_read("sl", "881", "trtKT(3)", 40, 90, "GL11: the emote -1000881 in k3+40..90 s")
    chk = [nf_check("nf6"),
           say_check("sl", "881", "GL11: at point 36 Grark laughs, \"%s laughs.\" -1000881 (`bs:196-198`, `st`; the monster-emote record, benilla, unverified text) 40 to 90 s after the eleventh death; rows: nothing (D2)")]
    s_cl = Step("Climb", "Grark climbs to point 36 and laughs (GL11)", acts, chk, timeout=200)

    # Finale: Orko stands at P; the shades and the dialogue
    acts = read_nf("nf7")
    acts += from_point("p36", PT36[0], PT36[1], "Orko's distance from point 36, where Grark waits after the laugh")
    acts += fallback_go(FB_36, "not trtDS or trtDS > 12", "p36",
                        "the client's follow stalled at the passage by point 35 (w1-20261115-044606: Orko at -7778.4 -1139.3 while Grark climbed on; i1-20261115-045557 the same, "
                        "and the escort failed 41 s after the laugh at more than 100 yd): Orko by `.go xyz` at point 36 while Grark waits there, then the player again")
    acts += [until("trtkg(false, true) return trtNF ~= 0 or GetTime() - trtL >= 75", every=0.5, mx=200, mk="pre",
                   c="Orko follows Grark to 75 s after the laugh (Grark is then about at point 43: Orko stays within the lost check's 100 yd of him)"),
             walk(PT44[0], PT44[1], "Orko walks ahead along Grark's own path to point 44 (on foot, a leg under 150 yd)"),
             walk(P_AT[0], P_AT[1], "and to the stand spot P, between point 45 and the shades' spot, about 12 yd from each: their says reach him")]
    acts += from_point("pp", P_AT[0], P_AT[1], "Orko's distance from the stand spot P")
    acts += fallback_go(FB_P, "not trtDS or trtDS > 15", "stand", "the walk did not bring Orko to P (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += [until("trtfb(false) return trtNF ~= 0 or trtSay['882'] ~= nil or GetTime() - trtL >= 150", every=0.5, mx=300, mk="f",
                   c="Orko waits at P (a foe within reach is swung at, no FALLBACK blow: the shades come here) until -1000882 is heard, at most 150 s after the laugh"),
             lua("trtF = trtSay['882'] or GetTime() return 'bp f clock'", "the clock of the finale: the time -1000882 was heard")]
    acts += say_read("sf", "882", "trtL", 80, 140, "GL12: -1000882 in l+80..140 s")
    acts += [until("return GetTime() - trtF >= 3", every=0.25, mx=40, mk="f3", c="to 3 s after the text: the window the shades appear in"),
             until("return GetTime() - trtF >= 5", every=0.25, mx=40, c="to 5 s after the text: the shot of Grark's kneel"),
             FACE, lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(0.5),
             mark("fk"), A({"shot": "fk"}, "GL13: Grark kneels at f+3 (by eyes), the shot at about f+5"),
             until("return GetTime() - trtF >= 21", every=0.25, mx=80, c="to 21 s after the text: every line of the dialogue has come")]
    acts += lread("sd", "return trtsayat('883', trtF, 2, 5) .. ' ' .. trtsayat('884', trtF, 7, 10) .. ' ' .. trtsayat('885', trtF, 11, 14) .. ' ' .. "
                        "trtsayat('886', trtF, 14, 17) .. ' ' .. trtsayat('887', trtF, 17, 20)", "GL13: the five lines of the dialogue against the text's time")
    chk = [nf_check("nf7"),
           say_check("sf", "882", "GL12: at point 45 Grark says -1000882 \"Time to make your final stand, Insect.\" (`bs:199-205`, `st`; benilla, unverified text) 80 to 140 s after the laugh "
                                  "(about 99 s by the path); rows: nothing (D4)"),
           E("seen 9538 ", "wire", after=S["Finale"], before="f3", mn=1,
             quote="GL12: High Executioner Nuzrak appears (`bs:285-294`): a wire `seen 9538 ` from the step's start to 3 s after the text; rows: nothing (D4)"),
           E("seen 9539 ", "wire", after=S["Finale"], before="f3", mn=1,
             quote="GL12: and the Shadow of Lexlort appears: a wire `seen 9539 ` in the same window (the shades appear about 25.6 yd from point 45; Orko stands at P to hear them)"),
           say_check("sd", "883", "GL13: Lexlort says -1000883 \"Kneel, Grark\" 2 to 5 s after the text (`bs:210-283`; benilla, unverified text); rows: nothing (D4)"),
           say_check("sd", "884", "GL13: -1000884, \"Grark Lorkrub, you have been charged and found guilty of treason...\", 7 to 10 s after it (unverified text)"),
           say_check("sd", "885", "GL13: the emote -1000885, \"%s raises his massive axe over Grark.\", 11 to 14 s after it (unverified text)"),
           say_check("sd", "886", "GL13: the emote -1000886, \"%s raises his hand and then lowers it.\", 14 to 17 s after it (unverified text)"),
           say_check("sd", "887", "GL13: Lexlort says -1000887 \"End him...\" 17 to 20 s after it (unverified text)"),
           EYES("fk", "GL13: Grark kneels at about f+3 (stand state KNEEL); read by eyes (the stand state is recorded, the text of the shot)")]
    s_fi = Step("Finale", "At point 45 Grark makes his last stand: Nuzrak and Lexlort appear, the dialogue runs, Grark kneels (GL12, GL13)", acts, chk, timeout=320)

    # End: the credit
    acts = read_nf("nf8")
    acts += [until("return trtNF ~= 0 or GetTime() - trtF >= 21", every=0.25, mx=100, c="to 21 s after the finale's text"),
             until("return trtNF ~= 0 or trtSay['888'] ~= nil or GetTime() - trtF >= 27", every=0.25, mx=60, mk="h",
                   c="until -1000888 is heard, at most 27 s after the finale's text"),
             lua("trtH = trtSay['888'] or GetTime() return 'bp h clock'", "the clock of the end: the time -1000888 was heard")]
    acts += say_read("sh", "888", "trtF", 21, 27, "GL15: -1000888 in f+21..27 s")
    acts += [mark("fd"), A({"shot": "fd"}, "GL14, recorded not judged: Grark's fake death (health 1, not selectable, stand state dead) at about f+23")]
    acts += [until("return GetTime() - trtH >= 2", every=0.25, mx=40, mk="h2", c="to 2 s after the text: the quest log's and the server's read")]
    acts += lread("e3", "return trtq('%s')" % QT_PRE, "GL15: the quest log's 4121 at h+2 s")
    acts += status_read("es", Q_PRE, "GL15: the quest as the server holds it at h+2 (COMPLETE, not rewarded)")
    acts += [until("return GetTime() - trtH >= 4", every=0.25, mx=40, mk="h4", c="to 4 s after the text: Grark's death by his own hand is over")]
    acts += status_read("e4", Q_PRE, "GL16: the quest again at h+4: still COMPLETE, the fail did not run")
    acts += [until("return trtNF ~= 0 or GetTime() - trtF >= 38", every=0.25, mx=100, mk="g0", c="to 38 s after the finale's text: the shades' despawn window opens"),
             until("return trtNF ~= 0 or GetTime() - trtF >= 44", every=0.25, mx=40, mk="g1", c="to 44 s: it closes")]
    acts += probe_step("pg4")
    acts += cleanup_grark()
    chk = [nf_check("nf8"),
           say_check("sh", "888", "GL15: at the end the Shadow of Lexlort says -1000888 \"You, soldier, report back to Kargath at once!\" (`bs:275-279`, `st`; benilla, unverified text) 21 to 27 s after the "
                                  "finale's text, and the group gets 4121 complete (`Player.cpp:15977`); rows: nothing (D4)"),
           E("bp q=complete", "lua", after="e3", before="e3e", mn=1,
             quote="GL15: the quest log reads 4121 complete (isComplete 1) at h+2 s; rows: nothing completes it (D4)")]
    chk += status_check("es", Q_PRE, "COMPLETE", "GL15: the server holds 4121 as COMPLETE at h+2 (`.quest status`, `Commands.cpp:4276`); D4", rewarded="No")
    chk += status_check("e4", Q_PRE, "COMPLETE", "GL16: and still as COMPLETE at h+4: Grark's death by his own hand did not fail it (`esc:168-178`, `Player.cpp:15994`); D4")
    chk += [E("Grark Lorkrub dies.", "combat", after=S["End"], before="h4", mn=1,
              quote="GL16: then Grark dies by his own hand (`bs:280`): the combat log says \"Grark Lorkrub dies.\" from the step's start to h+4 (benilla, unverified for a friendly unit; the "
                    "SHEET's window h-1..h+3 hangs on a mark of this step); rows: nothing (D4)"),
            E("gone 9538", "wire", after="g0", before="g1", mn=1,
              quote="GL17: Nuzrak leaves 40 s after he appeared (`bs:203-204`, a summon's timer): a wire `gone 9538` in f+38..44 s; rows: nothing (D4)"),
            E("gone 9539", "wire", after="g0", before="g1", mn=1,
              quote="GL17: and the Shadow of Lexlort: a wire `gone 9539` in the same window; rows: nothing (D4)"),
            F("[FAILED]", "chat", after=S["End"], before="pg4e",
              quote="GL16: 4121 never reads [FAILED] in the step: no `.quest status` reply or other chat line says it; a `.gps` reply is inside the window")]
    s_end = Step("End", "Grark falls and the credit comes: 4121 is complete, it stays complete after his death, Nuzrak and Lexlort leave (GL15, GL16, GL17)", acts, chk, timeout=260)

    steps = finish(setup, [h_in, start, s_a1, s_a2, s_dr, s_cl, s_fi, s_end])
    assert [s.name for s in steps[1:]] == list(S)
    add("bp-grark", "Grark-Lorkrub",
        "Burning Steppes: Orko escorts Grark Lorkrub from his spawn to the finale at point 45: three ambushes, the dialogue and the credit of 4121 (W2, GL1-GL13, GL15-GL17, Q3)",
        steps, 780, SETUP_WHY, TRASH_WHY_GRARK, {}, {"quests_absent": [Q_PRE, Q_GRK]}, "Orko", HEADER_GRARK, [
            "Measures W2, GL1-GL13, GL15, GL16, GL17, Q1, Q3 (SHEET 5: Setup, Hand-in, Start, Ambush 1, Ambush 2, Drakes, Climb, Finale, End; Grark 9520, guid 10; the quests 4122 and 4121). "
            "Lead faction: Orko (Horde): 4122 and 4121 are Horde only and Grark is an Orgrimmar-faction NPC (faction 29), alone, no bots (the runner takes no second Horde character), God mode keeps Orko alive. "
            "RUN ORDER, per world: bp-grark-lost first, bp-grark at least 900 s after it, the capture card zone-quest-dummy-spells at least 900 s after bp-grark: Grark is gone for 900 s after each "
            "(vanished after the lost card, dead and not selectable after this one) and `.respawn` cannot pick a unit that is gone, so a Setup that finds no Grark is a spacing miss, not a red. "
            "KNOWN FAILS: none. Since the rows update 20261115080000 (R1: 4121's start script, Grark's escort as a map event and his EventAI rows) Start and every later step are "
            "expected green on a rows world too. Every text is read as the monster-say / monster-emote record (benilla, unverified) against the clock of the accept, the deaths or the text before it, with the SHEET's "
            "windows (acc+1..9, 25..70, 80..150, k1+110..200, k2+50..130 for the drakes' text, k3+40..90, l+80..140, f+2..20, f+21..27, f+38..44). Deviations from the SHEET text: a window "
            "that starts before its mark (\"w1-2..w1+4\", \"f-1..f+3\") starts at the step's start, a window cannot begin before a mark and the step starts shortly before the event; the "
            "drakes' text is judged against the eighth death (k2+50..130) and the drakes' appearance in k2+35..80 from the step's start, because the card has no mark of their appearance "
            "(it never waits for a line one mode may never produce); the closing texts allow a second of slack before the death mark (the say and the death line come in one tick); "
            "GL14's fake death is a shot only; -1000888 is the Shadow of Lexlort's line (`bs:275-279`), not Grark's. The deaths are the combat log's \"X dies.\" lines of the four "
            "creature names (never \"You have slain\"), counted per wave from the wave's own text (4, 4, 3; the C++ speaks at 4, 8 and 11 summon deaths in all), so a wild death "
            "before a wave is not the wave's; a wild death of the same names inside a fight still counts (residual, recorded as `n=`); the fallback blows' kills count as the "
            "player's would. The ambushes are fought as the escort's player does, the swing started only within 9.9 yd after no swing in the first 4 s, restarted until a blow of "
            "Orko's names a foe, and a named FALLBACK `.aoedamage 20000 30` (the lab character's damage, never within 60 yd of Franklin: his loop is 65 yd or more from every spot) "
            "after 20 s of his own blows, or 60 s after the wave's text if no blow landed, recorded as `bp aoe=<n>`; the attack-start windows close at 20 s, before any fallback. "
            "Between the fights Orko only follows: no fight tick, no swing and no fallback blow on the way (a swing at a summon still running in is refused, and a blow at the "
            "drakes before -1000879 would kill them unasked). Orko follows Grark (friendly), never a summon; he stays within the lost check's 100 yd of Grark all the way and walks ahead to P only when Grark is near point 43. "
            "Module defects (SHEET 8.2) are recorded, not expect-failed. About 13 min. Not covered: GL18-GL22, GL24-GL27."])


def card_grark_lost():
    S = step_marks(["Hand-in", "Start", "Away"])
    setup = setup_grark(["S1", "S2"], "Setup: god mode, the stronghold cleared at two spots, one hop to Grark, his flags and faction, his AI class (W2) and 4122 taken")
    h_in = hand_in()
    start = start_step(None, False)

    acts = read_nf("nf3")
    acts += [until("return trtNF ~= 0 or GetTime() - trtAcc >= 10", every=0.25, mx=80, c="Orko waits to 10 s after the accept, as a player does: the escort has begun")]
    acts += [walk(A_AT[0], A_AT[1], "GL23: Orko runs north-east, out of the stronghold, to the away spot A, 127 yd from Grark's spawn (on foot, one leg under 150 yd, over open ground)")]
    acts += from_point("ad", GRARK_AT[0], GRARK_AT[1], "the premise that Orko is beyond the lost check's 100 yd from Grark's spawn")
    acts += fallback_go(FB_A, "not trtDS or trtDS < %d" % AWAY_MIN, "away", "the walk did not bring Orko %d yd off (a blocked leg): the spot by `.go xyz`, then the player again" % AWAY_MIN)
    acts += from_point("ar", GRARK_AT[0], GRARK_AT[1], "the distance again after the fallback, if it went")
    acts += lread("aw", "return trtDS and trtDS > %d and 'bp ad away' or 'bp ad near'" % AWAY_MIN, "the distance from Grark's spawn against the lost check's 100 yd")
    acts += [mark("l"), lua("trtL = GetTime() return 'bp l clock'", "the clock of the arrival away"),
             until("return trtq('%s') == 'bp q=failed'" % QT_PRE, every=1, mx=20, mk="x",
                   c="the lost check runs every 5 s out of combat (`esc:307-327`): until 4121 reads failed (it mostly has already, on the way), at most 20 s")]
    acts += [w(1)]
    acts += lread("qf", "return trtq('%s')" % QT_PRE, "GL23: the quest log's 4121 after the lost check")
    acts += status_read("fs", Q_PRE, "GL23: the quest as the server holds it after the loss (FAILED)")
    acts += lread("n874", "return trtn('874')", "a record, not judged: how often -1000874 was heard in the step (Orko is beyond a say's range of Grark here)")
    acts += cleanup_grark()
    chk = [nf_check("nf3"),
           E("bp ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="Orko stands farther than %d yd (2D) from Grark's spawn after the run (127 yd; Grark's path leaves the spawn to the south-west, Orko went north-east): beyond the lost check's "
                   "100 yd (`esc:307-327`); otherwise cannot judge" % AWAY_MIN),
           E("bp q=failed", "lua", after="qf", before="qfe", mn=1,
             quote="GL23: Orko is more than 100 yd from his escort and Grark is out of combat, so the lost check (every 5 s) fails 4121 (`esc:307-327`, `esc:168-178`, `Player.cpp:15994`): the "
                   "quest log reads it failed (isComplete -1) at most 20 s after Orko's arrival away; rows: no lost check (D5, R1)"),
           E("Quest ID: %d - [FAILED]" % Q_PRE, "chat", after="fs", before="fse", mn=1,
             quote="GL23: and the server holds 4121 as FAILED (`.quest status`, `Commands.cpp:4276`)")]
    s_away = Step("Away", "Orko runs 127 yd away from the escort: the lost check fails 4121 and Grark vanishes (GL23)", acts, chk, timeout=200)

    steps = finish(setup, [h_in, start, s_away])
    assert [s.name for s in steps[1:]] == list(S)
    add("bp-grark-lost", "Grark-Lorkrub",
        "Burning Steppes: Orko runs away from Grark's escort: the lost check fails 4121 (W2, GL1, GL2, GL23, Q3)",
        steps, 150, SETUP_WHY, TRASH_WHY_LOST, {}, {"quests_absent": [Q_PRE, Q_GRK]}, "Orko", HEADER_GRARK, [
            "Measures W2, GL1, GL2, GL23, Q1, Q3 (SHEET 5: Setup, Hand-in, Start, Away; Grark 9520, guid 10; the quests 4122 and 4121). Lead faction: Orko (Horde): 4122 and 4121 are Horde only and "
            "Grark is an Orgrimmar-faction NPC (faction 29), alone, no bots (the runner takes no second Horde character), God mode keeps Orko alive. RUN ORDER, per world: this card first, bp-grark at least "
            "900 s after it, the capture card zone-quest-dummy-spells at least 900 s after bp-grark: Grark vanishes at the fail and is back only at his 900 s respawn (`bs:390`, `esc:345-348`), and "
            "`.respawn` cannot pick a unit that is gone, so a Setup that finds no Grark is a spacing miss, not a red. KNOWN FAILS: none. Since the rows update 20261115080000 (R1) "
            "Start and Away are expected green on a rows world too; the rows' lost check runs on the C++ timer (held 1 s, then every 5 s, reading the group, the starter marked as escorting), inside "
            "Away's 20 s window. Not yet carded: a group card with one member beyond 100 yd and one near, to read the group test (4121 is a Horde quest, and trt has only one Horde character). Orko leaves at the accept + 10 s by one walk of 127 yd to A (-7590 -1380), the only spot checked against the "
            "stronghold's spawns by reading (SHEET 6.11): a hostile within 30 yd of A would pull him, and the fallback `.go xyz` is the same spot. SHEET deviation: `gone 9520` (his real despawn) is not "
            "judged: Orko is 127 yd away, so the client's `gone` also comes from leaving range and says nothing about the despawn; the fail is read from the quest log and `.quest status`. "
            "SHEET deviation: GL3's absence of -1000874 is not judged (only recorded as `bp n874=`): Orko stands beyond 100 yd of Grark, far outside a say's range, so a count of "
            "0 and a chat forbid could never fail. About 2 min. "
            "Not covered: GL24, GL25."])


# ---------------------------------------------------------------------------------------------------------------------------------------- bp-klinfran
def pick_frank():
    # Franklin walks his loop at a walk's pace, so the hop's spot is 20-35 yd behind him by the first read: the pick follows him (a player walks after him;
    # the client's follow takes a creature that is friendly both ways) until he is within 9.9 yd, and the follow goes on closing in to the click's 5 yd.
    return [until("if UnitName('target') ~= 'Franklin the Friendly' then TargetByName('Franklin the Friendly', true) return false end "
                  "if CheckInteractDistance('target', 3) then return true end FollowUnit('target') return false", every=0.5, mx=40,
                  c="a pick as a player's: Franklin by name, and One walks after him into 9.9 yd"), w(2)]


def gps_keep(tag, key, what):
    """A `.gps` of the selection, parsed and kept under `key`."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'bp reset'", "the `.gps` parse is cleared"), w(0.3), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("return trtkeep(%d)" % key, "the reading is kept")]


def cmp_read(tag, a, b, md, mz, why, sl=0):
    """Two kept readings: within md yd (2D) and under mz yd of height plus sl yd per yard apart."""
    return [mark(tag), lua("return trtcmp(%d, %d, %g, %g, '%s', %g)" % (a, b, md, mz, tag, sl), why), w(1), mark(tag + "e")]


def click_read(tag, what, y=""):
    """The player's click on Franklin, at most 2 s for a window, then the read of the dialog (option count, the first option's title against `y`).
    The click waits for the tick the follow stops: the follow stops at 3 yd flat and runs again at 4.5, the click's reach is 5.56 yd centre to centre,
    and on his downhill loop a 4.5 yd follow is beyond it (w1-20261115-074312: "arrived at 2.9 yd" at 06:44:14.825, the click 0.8 s later OutOfRange)."""
    return [lua("trtMX = nil trtMY = nil trtMv = nil return 'bp still armed'", "the stop watch starts clean"),
            until("SetMapToCurrentZone() local x, y = GetPlayerMapPosition('player') local m = trtMX ~= nil and math.abs(x - trtMX) + math.abs(y - trtMY) > 0.00001 "
                  "trtMX = x trtMY = y if trtMv and not m then return true end trtMv = m return false", every=0.25, mx=40,
                  c="One walks after him; the click comes on the first tick One stands again (the follow arrived at 3 yd), at most 10 s"),
            mark(tag), click(FRANK_G, "the player's click on %s" % what),
            until("return trtopen()", every=0.5, mx=4, c="a window opens within 2 s of the click, if the creature has anything to say"),
            lua("return trtread(%s)" % q(y), "the dialog as the client has it: kind, option count, the first option's title (unverified read of benilla's gossip lists)"),
            w(1), mark(tag + "e")]


def dlg_check(tag, kind, opts, text, tl=None, opts_text=None):
    out = []
    if kind:
        out.append(E("dlg=%s " % kind, "lua", after=tag, before=tag + "e", mn=1, quote=text))
    out.append(E("opts=%d " % opts, "lua", after=tag, before=tag + "e", mn=1, quote=opts_text or text))
    if tl:
        out.append(E("tl=ok", "lua", after=tag, before=tag + "e", mn=1, quote=tl))
    return out


def card_klinfran():
    S = step_marks(["Without", "Hello", "Unmask", "Cleaner", "Clean"])
    # Setup
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_BP, "the card's Lua helpers: the dialog read, the `.gps` parse, the name read"),
            lua("trtreset() trtOpt = nil trtS = nil trtX = nil trtswing_on = nil return trtwatch()", "the record is armed and cleared (the globals live until a relog)"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % FRANK_G, "FALLBACK, setup: the one hop to Franklin's live spot (he walks a loop, no place to name)"), w(4)]
    acts += list(GM_OFF) + pick_frank()
    acts += gps_keep("ga", 1, "Franklin's place (the selection)")
    acts += lread("v0", "return trtunit('%s', true)" % FRANK, "Franklin: alive, within 11 yd of One, out of combat")
    acts += aiinfo_read("ai", "the selected Franklin")
    acts += lread("nm0", "return trtnm()", "Franklin's name as the client has it (premise)")
    acts += [SELF, w(0.5)]
    acts += gps_keep("gb", 2, "the player's own place")
    # the two readings are 4 s apart and his loop runs down a slope that One walks after him: i1-20261115-074254 read d=5.2 dz=4.4 with One on his own path
    # (Franklin at -8291.2 -1018.1 z 163.0 at 07:45:30.250, One through -8290.4 -1018.3 z 161.5 at 07:45:32.123), so a yard of height per yard apart is allowed
    acts += cmp_read("sp", 1, 2, 15, 3, "the same-level premise: One within 15 yd (2D) and 3 yd of height, plus one yard per yard apart (a walkable slope), of the live Franklin", sl=1)
    acts += [NO_TARGET, w(0.5)]
    acts += status_read("q1", Q_KL, "the premise: 7636 is not in the log and not rewarded")
    acts += [mark("su")]
    chk = aiinfo_checks("ai", CLS_FRANK, "Franklin", "the stock EventAI row, `ai_name` 'EventAI' on 14529")
    chk += [unit_premise("v0", FRANK, "Franklin walks his loop and nothing hostile is near him", near=True),
            E("bp nm=%s" % FRANK, "lua", after="nm0", before="nm0e", mn=1, premise=True,
              quote="premise: the selected unit's name is \"Franklin the Friendly\" (the transform has not happened); otherwise an earlier run left him changed and the card cannot be judged"),
            E("bp sp ok", "lua", after="sp", before="spe", mn=1, premise=True,
              quote="same-level: the hop put One within 15 yd (2D) and 3 yd of height, plus a yard per yard apart (the readings are 4 s apart on his walking loop, a slope), of the live Franklin (`.go creature`, `cre`: a walking loop); otherwise cannot judge")]
    chk += status_check("q1", Q_KL, "NONE", "the premise: 7636 is not in the quest log, the server holds it as NONE (`Commands.cpp:4276`); otherwise an earlier run's quest is there "
                                           "and the card cannot be judged", premise=True, rewarded="No")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to Franklin's live spot, his AI class (W2), his name and 7636 not taken", acts, chk, control=True)

    # Without: KL3
    acts = list(GM_OFF) + [w(2)] + pick_frank()
    acts += click_read("k", "Franklin (GM off), 7636 not taken")
    acts += [lua("return trtclose()", "the window is closed as a player closes it"), w(1)]
    chk = dlg_check("k", None, 0, "KL3: without 7636 Franklin offers no option (`bs:621-623`): the option count of his window is 0 (a window with only his menu text, or none) "
                                    "2 s after the click (benilla, unverified read); rows: the same, he has no option row (R2)")
    s_wo = Step("Without", "Without 7636 Franklin offers no gossip option (KL3)", acts, chk, timeout=90)

    # Hello: KL1
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest add %d" % Q_KL, "FALLBACK, setup: 7636 by GM (a Hunter quest from Silithus, no race mask)"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("h1", Q_KL, "the premise: 7636 is in the log and incomplete")
    acts += list(GM_OFF) + [w(2)] + pick_frank()
    acts += click_read("k2", "Franklin (GM off), 7636 incomplete", "real face")
    acts += [lua("trtOpt = (trtdlg() == 'gossip') and trtnopt() or 0 return 'bp opt kept ' .. trtOpt", "the option count is kept for the select's premise")]
    chk = status_check("h1", Q_KL, "INCOMPLETE", "the premise: 7636 is in the log and incomplete (`.quest status`, `Commands.cpp:4276`); otherwise `.quest add` did not run and the step cannot be judged",
                       premise=True)
    chk += dlg_check("k2", "gossip", 1, "KL1: with 7636 taken and incomplete Franklin's window opens (`bs:621-623`; benilla, unverified read); rows: no option row (R2)",
                     tl="KL1: and the one option reads \"Show me your real face, demon.\" (`bs:621-623`, benilla, unverified text); rows: none (R2)",
                     opts_text="KL1: the option count is 1 with 7636 incomplete (`bs:621-623`); rows: 0, no option row (R2)")
    s_he = Step("Hello", "With 7636 taken Franklin offers the option \"Show me your real face, demon.\" (KL1)", acts, chk, timeout=120)

    # Unmask: KL5, KL7
    acts = lread("hp", "return trtread('real face')", "the premise of the step: the window and its one option are still there")
    acts += lread("cb", "return UnitAffectingCombat('player') and 'bp lead=fight' or 'bp lead=idle'", "a record, not judged: One in a fight at the select (a monster of the loop)")
    acts += gps_keep("g3", 3, "Franklin's place at the select")
    acts += [lua("trtS = GetTime() SelectGossipOption(1) return 'bp select'", "the player picks the option; the clock s of the unmask"), mark("s"),
             until("return GetTime() - trtS >= 1.5", every=0.25, mx=30, c="to 1.5 s after the select: the client's dialog read")]
    acts += lread("dc", "return 'bp dlg=' .. trtdlg() .. ' after the select'", "KL5: the dialog as the client has it 1.5 s after the select")
    acts += [until("return GetTime() - trtS >= 2", every=0.25, mx=30, c="to 2 s after the select: his `.npc info` read")]
    acts += npc_info("kf", "Franklin's flags after the select (KL5)")
    acts += [until("return GetTime() - trtS >= 6", every=0.25, mx=40, c="to 6 s after the select: the second place reading")]
    acts += gps_keep("g4", 4, "Franklin's place at s + 6 s")
    acts += cmp_read("sf", 3, 4, 2, 9, "his distance between the two readings: under 2 yd, a stopped unit (the height is not judged)")
    acts += [mark("ue")]
    chk = [E("dlg=gossip", "lua", after="hp", before="hpe", mn=1, premise=True,
             quote="the window of Hello is open with its option (the flow's own read); otherwise the select cannot be played and the step cannot be judged"),
           E("opts=1 ", "lua", after="hp", before="hpe", mn=1, premise=True, quote="and its option count is 1 (KL1); otherwise there is nothing to select (rows: R2) and the step cannot be judged"),
           E("npcFlags: 0.", "chat", after="kf", before="kfe", mn=1,
             quote="KL5: after the select his npc flags are 0: the gossip flag is off (`bs:498-505`, `bs:629-634`); rows: no flag change (R2)"),
           E("bp dlg=none ", "lua", after="dc", before="dce", mn=1,
             quote="KL5: the menu closes at the select (`bs:629-634`, CLOSE_GOSSIP_MENU): no gossip or quest window 1.5 s after it (benilla, unverified read); no second click: "
                   "with npc flags 0 a neutral attackable unit is attacked by a right-click, which would pull him before the transform"),
           E("bp sf ok", "lua", after="sf", before="sfe", mn=1,
             quote="KL5: he stops: his place at s + 6 is within 2 yd of the place at the select (`bs:498-505`, MOVEMENT idle); rows: his loop walks on (R2)"),
           F("You dare interfere", "chat", after="s", before="ue",
             quote="KL5: The Cleaner has not spoken yet in s..s+8 (it is summoned only by the fight): no chat line carries his say; the `.npc info` and `.gps` replies are inside the window")]
    s_un = Step("Unmask", "Franklin is asked for his real face: the menu closes, he stops, he stands still (KL5)", acts, chk, timeout=140)

    # Cleaner: KL7, KL9
    acts = lread("op", "return 'bp opt=' .. tostring(trtOpt) .. ' s=' .. (trtS and 'set' or 'none')", "the premise of the step: Hello found the one option and Unmask selected it")
    acts += [until("return GetTime() - (trtS or 0) >= 8.5", every=0.25, mx=60, mk="t",
                   c="to 8.5 s after the select: the clock t of the transform, Franklin kept selected (no window on the client's name flip)"),
            until("local n = UnitName('target') return n ~= nil and string.find(n, 'Klinfran', 1, true) ~= nil", every=0.5, mx=12, mk="tn",
                  c="until the name flips to Klinfran, at most 6 s (the transform comes at s + 10 s)")]
    # the reads come before the step back: the step back wakes his sight check, he attacks, The Cleaner comes and he despawns within 1.7 s
    # (i1-20261115-074254: the step back at 06:46:18.009, his attack and The Cleaner's summon at 07:46:18.689, and the `.npc info` sent after it
    # was answered "You should select a creature." at 06:46:19.067)
    acts += lread("nm1", "return trtnm()", "KL7: the selected unit's name after the transform")
    acts += npc_info("ne", "KL7: the selected unit's entry after the transform", wait_text="Entry: ")
    acts += [A({"step_back": 2}, "a player's step back from him: his sight check runs on a move near him, and the transform itself moves nobody "
                                  "(w1-20261115-051437, i1-20261115-052618: One stood still and Klinfran attacked no one)"),
             lua("trtSB = GetTime() return 'bp stepped back'", "the clock of the step back"),
             until("return GetTime() - (trtSB or 0) >= 4", every=0.25, mx=40, mk="tp", c="to 4 s after the step back: if no wire attack has come, the player starts the fight himself"),
             MELEE_ON,
             until("if not trtX and (not UnitExists('target') or not string.find(tostring(UnitName('target')), 'Klinfran', 1, true)) then trtX = GetTime() return true end "
                   "if UnitExists('target') and not trtswing_on and not UnitAffectingCombat('target') then AttackTarget() trtswing_on = true trtPull = GetTime() end return false",
                   every=0.5, mx=60, mk="x",
                   c="FALLBACK, the pull: only if Klinfran has not attacked (he is out of combat; a wild monster's fight with One says nothing of him), One swings at him (AttackTarget is a toggle, once) until he is gone from "
                     "the target, at most 30 s: the mark x"),
             MELEE_OFF_K,
             until("return GetTime() - (trtX or GetTime()) >= 3", every=0.25, mx=40, mk="xa", c="to x + 3 s: the window of The Cleaner's first blow"), w(1)]
    acts += lread("pl", "return trtPull and 'bp pull=fallback' or 'bp pull=wire'", "a record, not judged: the FALLBACK pull ran (fallback) or Klinfran attacked first (wire)")
    chk = [E("bp opt=1 s=set", "lua", after="op", before="ope", mn=1, premise=True,
             quote="Hello found the one option and Unmask selected it (the flow's own reads); otherwise (rows: no option, R2) nothing was selected and the step cannot be judged"),
           E("bp nm=Klinfran the Crazed", "lua", after="nm1", before="nm1e", mn=1,
             quote="KL7: at 10 s the transform: the selected unit reads \"Klinfran the Crazed\" (`bs:489-496`, `bs:577-583`; the client's name flip); rows: he stays Franklin (R2)"),
           E("Entry: 14534.", "chat", after="ne", before="nee", mn=1,
             quote="KL7: and the server holds him as entry 14534 (`.npc info`, `bs:489-496`); rows: 14529 (R2)"),
           E("attack start by 14534 on player", "wire", after="t", before="tp", mn=1,
             quote="KL9: Klinfran, faction 90, attacks the player from t to 4 s after the player's step back by him; otherwise the pull below is the FALLBACK, recorded as `bp pull=fallback` (`bs:508-516`); rows: none (R2)"),
           E("gone 14534", "wire", after="t", before="xa", mn=1,
             quote="KL9: a non-hunter in his fight: Klinfran is gone (`bs:523-550`: The Cleaner is summoned at his spot and he despawns); rows: none (R2)"),
           E("seen 14503", "wire", after="t", before="xa", mn=1,
             quote="KL9: and The Cleaner stands at his spot (`bs:523-550`, mod-miscellaneous); rows: Franklin's Cleaner script summons him (R2, 20261115080000)"),
           E("attack start by 14503 on player", "wire", after="t", before="xa", mn=1, any_=["melee by 14503 on player"],
             quote="KL9: The Cleaner attacks the player within 3 s of the despawn (`bs:523-550`; misc `misc:1287-1353`): his attack start, or his first swing at the player, "
                   "as he is summoned already in the fight and his attack start can reach the client before his create (i1-20261115-093632, w1-20261115-095522: `seen 14503` "
                   "and `target 14503 -> player` in one packet, no attack start, his swings 2 s apart); rows: his AI is The Cleaner's rows, 20261115150000")]
    s_cl = Step("Cleaner", "Franklin changes into Klinfran the Crazed, who calls The Cleaner: the non-hunter's end (KL7, KL9)", acts, chk, timeout=200)

    # Clean: KL17
    # Klinfran's corpse lies at Franklin's spawn spot (`seen 14534 hp 0` there); Franklin's loop can take One out of its sight, and then neither the pick nor the grid
    # `.respawn` reaches it (w1-20261115-095522: both picks NO MATCH ~300 yd away, `.respawn` did nothing, the read after the hop found the corpse, 14m20s to its
    # respawn). So One hops to the spot first: the pick takes the corpse (or Klinfran alive), the `.respawn` respawns the selected corpse or the grid around One
    acts = [say(".gm on"), w(1), mark("e"), until("return GetTime() - (trtX or GetTime()) >= 8", every=0.5, mx=60, c="to x + 8 s: The Cleaner has evaded and left"),
            say(".go creature %d" % FRANK_G, "FALLBACK: the hop to Franklin's spot, where Klinfran's corpse lies after the despawn (or Klinfran stands, alive): in sight for the pick and the `.respawn`"), w(3),
            NO_TARGET, w(0.5), lua("TargetByName('Klinfran the Crazed', true) return 'bp pre'", "Klinfran by name, if he is still there (a frame late)"), w(0.5),
            lua("if UnitName('target') ~= 'Klinfran the Crazed' then TargetByName('Franklin the Friendly', true) end return 'bp pre2'",
                "else by Franklin's name: the client's by-name pick may know the changed unit by its old name (w1-20261115-051437: the Klinfran pick missed, "
                "the Franklin pick took the living Klinfran)"), w(0.5),
            lua("if UnitName('target') == 'Klinfran the Crazed' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'bp klin=die' end return 'bp klin=gone'",
                "FALLBACK, cleanup: Klinfran is still alive (no despawn): `.die` on him, so the `.respawn` below brings back the template's Franklin; recorded"), w(2),
            say(".respawn", "FALLBACK: `.respawn` on the server's selection (Klinfran's corpse) respawns him, or with no unit selected the grid in sight of One (`Commands.cpp:4979-5001`): Franklin comes back"),
            w(3)]
    acts += [say(".go creature %d" % FRANK_G, "FALLBACK: the hop to Franklin (his live spot after the respawn)"), w(8)]
    acts += [until("if UnitName('target') ~= 'Franklin the Friendly' then TargetByName('Franklin the Friendly', true) return false end return true", every=0.5, mx=24,
                   c="a pick as a player's: Franklin by name"), w(0.5)]
    acts += lread("nm2", "return trtnm()", "KL17: the selected unit's name after the respawn")
    acts += npc_info("ne2", "KL17: the selected unit's entry after the respawn", wait_text="Entry: ")
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_KL, "FALLBACK, cleanup, not judged: 7636 goes, so a rerun starts clean"), w(1.5),
             say(".additem %d -1" % ITEM_KL, "FALLBACK, cleanup, not judged: 7636's source item goes"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("c1", Q_KL, "the cleanup's read: 7636 is gone")
    chk = [E("bp nm=%s" % FRANK, "lua", after="nm2", before="nm2e", mn=1,
             quote="KL17: a respawn brings Franklin back: the selected unit reads \"Franklin the Friendly\" (`Creature.cpp` respawn, `bs:458-477`); rows: the same"),
           E("Entry: 14529.", "chat", after="ne2", before="ne2e", mn=1,
             quote="KL17: and the server holds him as entry 14529 (`.npc info`)")]
    chk += status_check("c1", Q_KL, "NONE", "cleanup: 7636 is gone for the next run (not a verdict)", premise=True, rewarded="No")
    s_cn = Step("Clean", "Franklin respawns as Franklin the Friendly (KL17)", acts, chk, timeout=160)

    steps = finish(setup, [s_wo, s_he, s_un, s_cl, s_cn])
    assert [s.name for s in steps[1:]] == list(S)
    add("bp-klinfran", "Klinfran", "Burning Steppes: the non-hunter's path of Franklin the Friendly: the option under 7636, the unmasking, Klinfran the Crazed and The Cleaner (W2, KL1, KL3, KL5, KL7, KL9, KL17)",
        steps, 130, SETUP_WHY, TRASH_WHY_KLIN, {}, {"quests_absent": [Q_KL]}, "One",
        HEADER_KLIN, [
            "Measures W2, KL1, KL3, KL5, KL7, KL9, KL17 (SHEET 5: Setup, Without, Hello, Unmask, Cleaner, Clean; Franklin 14529, guid 4602; the quest 7636, its item 18708). "
            "Lead faction: One (Alliance): the content is of no side: Franklin is neutral (faction 1194) and 7636 has no race mask. The non-hunter's path: no hunter seat is played (KL2, KL11-KL16 not covered). "
            "KNOWN FAILS: none. KL9's last clause, The Cleaner 14503 attacking "
            "the player, needs his AI, which is mod-miscellaneous's; on a world without the modules it is The Cleaner's rows, 20261115150000, in `depends`. Since the rows update 20261115080000 (R2: the option, the "
            "select, the transform and The Cleaner's summon) Hello and Unmask, and Cleaner's other clauses (KL7, KL9's Klinfran attack, his despawn and The Cleaner seen), are "
            "expected green on both modes; Without (KL3) and Clean (KL17) are green on both. SHEET deviations: Setup's combat read of the stretch is the unit premise (alive, within 11 yd, out of combat) and not a "
            "follow; the menu's close is read as the client's dialog state 1.5 s after the select, with no second click (with npc flags 0 a right-click on a neutral attackable "
            "unit attacks him, which would call The Cleaner before the transform); the transform window is read as the name flip within 6 s of t, and \"attack start\" is the "
            "wire's own line; the pull from t + 4 s is a named FALLBACK that runs only if Klinfran has not attacked, recorded as `bp pull=fallback` or `bp pull=wire`; The "
            "Cleaner's say and the evade (KL18) are not judged; The Cleaner's attack is his attack start or his first swing at the player (he is summoned in the fight, and his "
            "attack start can come before his create). Clean hops to Franklin's spot first, where Klinfran's corpse lies, so the pick and the `.respawn` reach it however far "
            "Franklin's loop took One: the `.respawn` respawns the picked corpse, or the grid in sight of One, and a Klinfran still alive gets a recorded FALLBACK `.die` first; "
            "only a run that shows \"select a creature\" needs the 900 s respawn, then the card is spaced 900 s per world. About 2 min."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Burning-Steppes/bp_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Burning-Steppes/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Lead faction: %s" % c.lead_line)
    L.append("# Plays like a player: the quest dialogs, the follow, the fights, the walks, the gossip click and the turn-ins; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", c.world_header):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    if c.trash != "clear":
        L.append('trash_why = %s' % jstr(c.trash_why))
    else:
        L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "bp"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Burning-Steppes"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-burning-steppes/",')
    L.append("]")
    L.append('dungeon = "Burning Steppes"')
    L.append("depends = [")
    deps = ["core:modules/mod-zone-burning-steppes/", "rows:20261115080000", "trt:crates/trt/"]
    if c.cid in ("bp-grark", "bp-grark-lost"):
        deps.insert(-1, "rows:20261117210000")
    if c.cid == "bp-klinfran":
        deps.insert(1, "core:modules/mod-miscellaneous/")
        deps.insert(-1, "rows:20261115150000")
    for d in deps:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-burning-steppes"')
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
    L.append("[setup]")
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, lead, world_header, header):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = "clear" if cid.startswith("bp-grark") else "keep"
        self.setup, self.lead = setup, lead
        self.lead_line = ("Orko (Horde): 4122 and 4121 are Horde only and Grark is an Orgrimmar-faction NPC" if lead == "Orko"
                          else "One (Alliance): the content is of no side: Franklin is neutral (faction 1194) and 7636 has no race mask")
        self.setup_why, self.trash_why, self.expect_fail = setup_why, trash_why, expect_fail
        self.world_header, self.header = world_header, header
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, lead, world_header, header):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, lead, world_header, header))


def main():
    card_grark()
    card_grark_lost()
    card_klinfran()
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
