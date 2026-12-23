#!/usr/bin/env python
"""The Swamp of Sorrows test cards: the generator of test-cases/Swamp-of-Sorrows/<subject>/<card>/card.toml (2 cards, ids `sw-*`).

Spec: test-cases/Swamp-of-Sorrows/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan). One file per planned
unit, played on a C++ world (mod-zone-swamp-of-sorrows loaded: i1 / i2 / w2) and on a rows world (the module not loaded: i3 / w1). Both cards play
Orko, the level 60 Orc Warrior (`[env] party = ["Orko"]`, Horde, alone). `python -I sw_cards.py` writes the cards; `--check` writes nothing and exits
1 when a file differs. The helpers up to the line `# ==== Swamp of Sorrows pieces` are those of test-cases/Redridge-Mountains/rr_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Swamp-of-Sorrows/sw_cards.py"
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






# ==== Swamp of Sorrows pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)
import setup_clear as SC  # noqa: E402  (the lost card's sweep from the one hop, its geometry asserted when the card is generated)

FLOOR = FL.Floors(os.path.join(HERE, "sw_floor.tsv"), "test-cases/Swamp-of-Sorrows/sw_cards.py", check=CHECK_ONLY)

LEAD = "Orko"
GALEN = "Galen Goodward"
G_ENTRY = 5391
G_GUID = 40210
SEER_GUID = 41705
BOX_GUID = 29360
CAGE = 37118
QUEST = 1393
QTITLE = "Galen's Escape"
SPAWN = (-9898.53, -3724.63, 22.4164)  # Galen's spawn 40210 (`cre:59`), 0.27 yd from his cage 29361
SEER_AT = (-9932.96, -3715.22, 22.8054)  # the Lost One Seer 41705 (761 / 762, still, respawn 300 s), 35.7 yd from the spawn
ONGEKU_AT = (-9956.73, -3715.53, 21.8028)  # Ongeku 40214 (5622, still, respawn 300 s), 58.9 yd from the spawn, 1.7 yd off the path's 64th yd
COOK_AT = (-9969.5, -3719.2, 22.0471)  # the Lost One Cook 38936 (1106, wanders 5 yd, respawn 27000 s), 71.2 yd from the spawn: no sweep may reach it
SEER_STAND = (-9930.0, -3716.0)  # 3.1 yd east of it, on Galen's side: inside Orko's melee reach of it (5.0 yd, the melee hold's read), so the first swing lands
P20 = (-10072.9, -3408.92)  # the path's point 20 (`swp:44`): 1855, 2076, the credit
BOX = (-10228.8, -3319.46, 22.3632)  # the strongbox 29360 (`gob:56`)
BOX_STAND = (-10226.8, -3321.3)  # 2.7 yd from it
BOX_MID = (-10170.0, -3362.0)  # 108 yd from point 20 and 73 yd from the strongbox: each leg inside the 150 yd of a walk
AWAY_VIA = (-9840.0, -3777.0)  # 79 yd from the spawn
AWAY = (-9780.0, -3830.0)  # 158 yd from the spawn, east-south-east, off the path (the path leads west and north)
AWAY_MIN = 110  # yd: a walk that left Orko nearer than this to the spawn is finished by the fallback
FB_AWAY = FLOOR.go(0, AWAY[0], AWAY[1], 21.0, "away: 158 yd east-south-east of Galen's spawn")
FB_HOME = FLOOR.go(0, round(SPAWN[0], 1), round(SPAWN[1], 1), SPAWN[2], "home: Galen's spawn")
FB_BOX = FLOOR.go(0, BOX_STAND[0], BOX_STAND[1], 22.4, "beside the strongbox")

CPP_CLASS = "npc_galen_goodwardAI"
ROWS_CLASSES = ["AggressorAI", "CreatureEventAI"]
ATTACK = "attack start by %d on " % G_ENTRY
DEAD = "hp- %d 0/" % G_ENTRY  # his death on the wire (Orko follows him, well inside the lost check's 100 yd)
MOVE_WALK = "move %d walk to" % G_ENTRY
MOVE_RUN = "move %d run to" % G_ENTRY
WALK_YD = 2.5  # yd/s: his walk (speed_walk 1 x the base 2.5 yd/s)
PATH_YD = 406.0  # yd: the spawn's 3.7 yd to point 0, then the path to point 20 (`swp:44`)
CREDIT_MAX = 420  # s: from the accept to 1855: 7 s to leave point 0 + 161 s of walk (168 s), the Seer's fight and the reads, the fights of about 20 Lost Ones within aggro of the path
WALKED = 20  # yd (2D): Orko farther than this from the spawn has left it with the escort
EARLY = 60  # s: the first loop of Path ends here for the walked read
DEAD_WHY = ("Galen stays alive: his death fails 1393 (`ScriptedEscortAI.cpp:168-178`) and ends the escort before the step's subject, so a death reads "
            "cannot judge (Orko clears his fights, FALLBACK; his death on the way, GA19, is not carded: he is immune to players)")
AOE_HELP = ".aoedamage 50000 40"  # the help tick's clear of the Lost Ones round Orko while Galen fights (40 yd: the Seers cast from range)
AOE_BOX = ".aoedamage 50000 20"  # the strongbox's clear: 20 yd round Orko beside it holds the Swamp Jaguar 767 (15.3 yd) and the Sawtooth Crocolisk 1082 (17.0 yd)
AOE_SEER = ".aoedamage 50000 10"  # the end of the Seer's fight: 10 yd round Orko holds the Seer (3 yd) and nothing else (Ongeku is 28.7 yd off)
SWEEP_LOST = 61  # yd: the lost card's sweep round Galen's spawn: the Seer 41705 (35.7) and Ongeku 40214 (58.9) die, the Cook 38936 (71.2, 7.5 h respawn) is left
GONE_HOLD = 4  # s: Away's `gone` window ends this long after the fail's read (the read's 1 s + 3 s): the client's 2 s fade and 2 s of margin
RESPAWN_FROM = (285, 262)  # s after the fail's clock: GA17's window opens here when the clock is the quest-log event's (exact) / the read's (up to 25 s late)
RESPAWN_WIN = 45  # s: GA17's window length

TXT = {  # the monster-say / monster-emote record: pattern (plain find) per row
    "7124": "Please, you must help me",
    "1854": "Let us leave this place",
    "1855": "I will remember you always",
    "2076": "secret to opening",
    "1856": "disappears into the swamp",
}
SEER1 = esc("Lost One Seer")
SEER2 = esc("Lost One Riftseeker")


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_SW = (
    _pat() + "trtSay = {} "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_WHISPER', 'CHAT_MSG_SYSTEM', 'QUEST_LOG_UPDATE' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'QUEST_LOG_UPDATE' then if not trtQF and trtqx() == -1 then trtQF = GetTime() end "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) and not trtSay[k] then trtSay[k] = GetTime() end end end end) end "
    "trtSay = {} trtQF = nil return 'watch' end "
    # the monster-say record: has the text been told, and when, against a base time (lo..hi seconds after it)
    "function trtsaid(k) return trtSay[k] ~= nil end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'sw say' .. k .. '=none' end if not b then return 'sw say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'sw say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'sw say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    # the quest log's state of 1393: open, complete (isComplete 1), failed (isComplete -1), absent
    "function trtq() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t, l, g, h, c, d = GetQuestLogTitle(i) "
    "if t == \"@Q@\" then if d == 1 then return 'sw q1393=complete' elseif d == -1 then return 'sw q1393=failed' end return 'sw q1393=open' end end "
    "return 'sw q1393=absent' end "
    # the same without the header expand, for the quest-log event (an expand inside its own event would ask for the next one): isComplete, or nil
    "function trtqx() for i = 1, GetNumQuestLogEntries() do local t, l, g, h, c, d = GetQuestLogTitle(i) if t == \"@Q@\" then return d end end return nil end " +
    # Galen as Orko sees him: alive, within 11 yd, in or out of combat
    "function trtgal() if UnitName('target') ~= '@G@' then return 'sw gal=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'sw gal=dead' end local n = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "local c = UnitAffectingCombat('target') and 'fight' or 'idle' return 'sw gal=ok ' .. n .. ' ' .. c end " +
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtturnin() if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
    "if GossipFrame and GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
    "function trtabandon() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) "
    "if t == \"@Q@\" then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'sw abandon=yes' end end return 'sw abandon=none' end " +
    # the escort's player: one tick of the follow and the fights. Galen stays selected and Orko follows him. Whenever Galen fights (a hostile victim,
    # or in combat), Orko clears the Lost Ones round him with the GM's `.aoedamage` round Orko, at most every 2 s (FALLBACK): the lab's Orko swings
    # for too little to keep him alive through about 20 Lost Ones within aggro of the path, and his death fails 1393. The command hits only what
    # Orko may attack, never Galen (faction 495) and never the Horde's Stonard Explorers. Between text 1855 and the emote 1856 the tick also counts
    # the seconds he fought (trtBF): the wait at point 20 counts only out of combat (`esc:248`), so GA15's window grows by them.
    "function trtkt() local now = GetTime() if UnitName('target') ~= '@G@' then TargetByName('@G@', true) return false end "
    "if UnitIsDead('target') then return false end local c = UnitAffectingCombat('target') "
    "if trtSay['1855'] and not trtSay['1856'] then if trtBT and (c or trtBC) then trtBF = trtBF + (now - trtBT) end trtBT = now trtBC = c end "
    "local f = UnitExists('targettarget') and UnitCanAttack('player', 'targettarget') and not UnitIsDead('targettarget') "
    "if (f or c) and now - (trtAoe or 0) >= 2 then trtAoe = now trtNA = trtNA + 1 SendChatMessage('" + AOE_HELP + "', 'SAY') end "
    "FollowUnit('target') return false end "
    # the escort ended early: 1393 failed in the quest log (his death or Orko beyond 100 yd), so a loop that waits for his next text stops
    "function trtlost() return string.find(trtq(), 'failed', 1, true) ~= nil end "
    # the Seer (or the Riftseeker of its spawn) as a target: attackable, alive, within 11 yd
    "function trtseer() local n = UnitName('target') "
    "if (n == '@S1@' or n == '@S2@') and UnitCanAttack('player', 'target') and not UnitIsDead('target') then "
    "return 'sw seer=ok ' .. (CheckInteractDistance('target', 2) and 'near' or 'far') end "
    "TargetByName('@S1@', true) if UnitName('target') ~= '@S1@' then TargetByName('@S2@', true) end return 'sw seer=picking' end "
    "trtBF = 0 trtBT = nil trtBC = false trtNA = 0 "
    "return 'sw helpers'").replace("@Q@", QTITLE).replace("@G@", GALEN).replace("@S1@", SEER1).replace("@S2@", SEER2)

GM_OFF = [say(".gm off", "Orko is a player again: the accept, the follow, the fights and the turn-in are a player's"), w(1),
          say(".gm visible on", "Orko is visible first: a unit sees Orko as it sees any player"), w(1)]


def gm_on():
    return [say(".gm on"), w(1)]


SELF_PICK = lua("TargetUnit('player') return 'self'", "the sweep's target is Orko himself (the client's auto-attack would take a hostile selection)")
K = SC.kit(globals())


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def click_obj(guid, c=None):
    """A click on a game object by its database guid."""
    return A({"click": {"object": guid}}, c)


def hold_until(var, secs, every=0.5, mx_extra=45):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every))


def here(tag, x, y, z, near, why):
    """Orko's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "Orko's own place: the GM `.gps` reads the selection, Orko"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: Orko's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'sw %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'sw %s ok ' .. t end return 'sw %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("sw %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def from_spawn(tag, why):
    """Orko's distance from Galen's spawn, read as a player's `.gps` (GM off: the command asks the account's level, not GM mode):
    trtD (2D yd), and 'sw <tag> walked' / 'sw <tag> home' against WALKED. An unanswered `.gps` is 'noread' (cannot judge)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "Orko's own place: the `.gps` reads the selection, Orko"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: Orko's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'sw %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "trtWalked = trtD > %d return 'sw %s ' .. (trtWalked and 'walked' or 'home') .. ' d=' .. string.format('%%.1f', trtD)"
                % (tag, SPAWN[0], SPAWN[1], WALKED, tag), why),
            w(1), mark(tag + "e")]


# How many of an item the bags hold: benilla's 1.12 API has no GetItemCount (a nil global), so a bag scan of every slot's link, the stack counted.
BAG_COUNT = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
             "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
             "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end ")


def lread(tag, code, what):
    return [mark(tag), lua(code, what), w(1), mark(tag + "e")]


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring Orko there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') return 'sw %s=fallback' end "
                "return 'sw %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-swamp-of-sorrows loaded: Galen's escort AI and the accept hook) and on a rows "
    "world (rows run: i3 / w1, the module not loaded: the rows update 20261110190000 carries the escort). The world picks the mode; the "
    "card neither cleans nor switches it, and the Setup records Galen's AI class as the world proof (W2). Lead faction: Orko, the level 60 Orc Warrior, "
    "Horde, alone, no bots, because the place is Horde's: quest 1393 is neutral (RequiredRaces 0, Galen faction 35, the texts in the universal language), "
    "but the quest's text and Galen's line 1855 send the player to a camp north of Stonard, the Horde town, the path runs past the Stonard Explorers "
    "(faction 125, hostile to the Alliance) near points 17-20, and Galen's player assist (GA9) would turn him on any Explorer that attacks an Alliance "
    "lead; Orko is the default Horde lead. God mode keeps Orko alive. Quote keys: sw = modules/mod-zone-swamp-of-sorrows/src/swamp_of_sorrows.cpp, "
    "ldr = src/mod_zone_swamp_of_sorrows_loader.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, swp = sql/base/tw_world_script_waypoint.sql:44, w0510 = "
    "sql/database_updates/world/20260510092659_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, w0508 = "
    "sql/database_updates/world/20260508192404_world.sql, cre = sql/base/tw_world_creature.sql:59, gob = sql/base/tw_world_gameobject.sql:56, bt = "
    "sql/base/tw_world_broadcast_text.sql:49; the lines are those of the SHEET. The quest is absent before the run (the harness's quests_absent). "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")
KNOWN = (
    "No known fails. GA1 (step Idle) was declared on the C++ worlds (i1, i2, w2) until the module said 7124: the guard "
    "`HasEscortState(STATE_ESCORT_NONE)` was `state & 0`, always false (`ScriptedEscortAI.h:32`, `:90`), a MODULE DEFECT (SHEET 8.2 item 1, decision 2), "
    "fixed in the module on fork/1181dev (ddd51c7c8, `!HasEscortState(STATE_ESCORT_ESCORTING)`); the declaration is lifted with it. The rows worlds (i3, w1) carry the escort as rows from the dated update 20261110190000 "
    "(in depends), which say 7124 as the C++ intends (D1), so nothing is declared there: a red on a rows world is a rows defect to name, "
    "and only its first rows run may add one to the list.")
TRASH_WHY_ESCORT = ("Galen (faction 35) is never in combat at rest, so the accept is never refused (`esc:470-474`) and nothing is swept: the one Lost One "
                    "within 40 yd of him, the Seer 41705 (35.7 yd), is the subject of the assist check (GA9) and stays; the Lost Ones on the path are the "
                    "escort's, and the help tick clears them round Orko while Galen fights them (FALLBACK)")
TRASH_WHY_LOST = ("one `.aoedamage 50000 %d` from Galen's spawn kills the Seer 41705 (35.7 yd) and Ongeku 40214 (58.9 yd, 1.7 yd off the path's 64th yd), "
                  "both back 300 s later: the lost check runs only while Galen is out of combat (`esc:307-309`), and either of them would fight him on his "
                  "first 60 yd, before the fail; the Lost One Cook 38936 (71.2 yd, a 27000 s respawn) is left out of reach, and Galen is still 30 yd or more "
                  "short of it and of the Hunter 38854 when the fail comes" % SWEEP_LOST)
SETUP_WHY = "the fixed cost of an escort run: one hop to the subject (no game_tele names the Fallow Sanctuary), god mode, the premises and the AI read"
SETUP_WHY_LOST = ("the fixed cost of an escort run: one hop to the subject (no game_tele names the Fallow Sanctuary), god mode, the sweep, the premises "
                  "and the AI read")


def setup_step(text, sweep=False):
    """SHEET 5.1 Setup: god mode, the hop to Galen (with `sweep`: the sweep of SWEEP_LOST yd from it), the same-level premise, Galen alive /
    near / idle, his npc flags and faction, W2."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_SW, "the card's Lua helpers: the monster-say record, the quest log, the follow and fight tick"),
            lua("return trtwatch()", "the monster-say record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    hop = ".go creature %d" % G_GUID
    hop_why = "FALLBACK, setup: the one hop to Galen Goodward in his cage at the Fallow Sanctuary (no game_tele names the place)"
    if sweep:
        acts += SC.aoe_at(K, hop, hop_why + "; `.go creature` stands Orko on his spot", SWEEP_LOST, 50000, "c", settle=8, quick=True, at=SPAWN,
                          must=[("the Seer 41705", SEER_AT, 0.0), ("Ongeku 40214", ONGEKU_AT, 0.0)],
                          never=[("the Lost One Cook 38936", COOK_AT, 5.0)])[0]
        acts += [w(2, "the sweep's deaths settle")]
    else:
        acts += [say(hop, hop_why), w(8)]
    acts += here("sp", SPAWN[0], SPAWN[1], SPAWN[2], 15, "the place read after the hop: Orko on Galen's level, within reach")
    acts += [pick(GALEN, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtgal()", "Galen: alive, within 11 yd of Orko, out of combat")
    acts += barrier("gb")
    acts += [mark("ni"), say(".npc info", "FALLBACK, a GM read: his flags and faction before the accept"), wait_for("chat", "npcFlags: ", 20, after="ni"), w(0.5), mark("nie"),
             mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the selected Galen, the world proof"),
             wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie"),
             clear_target(), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put Orko on Galen's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre:59`); otherwise cannot judge"),
           E("sw gal=ok near idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Galen is alive, within 11 yd of Orko and out of combat (faction 35 is hostile to nobody, `fac`): otherwise the accept could be refused "
                   "(`esc:470-474`) or he still walks an earlier run's escort, and the card cannot be judged"),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="before the accept Galen is a quest giver (npc flags 2, `w0510:6334`); otherwise an earlier run's escort is not over and the card cannot be judged"),
           E("Faction: 35.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="before the accept Galen has faction 35, friendly to all (`w0510:6334`); otherwise cannot judge"),
           E(CPP_CLASS, "chat", any_=ROWS_CLASSES, after="ai", before="aie", mn=1, premise=True,
             quote="W2: Galen answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `sw:155-158`, `CreatureAISelector.cpp:44-46`) or %s (the rows world: "
                   "CreatureEventAI from the rows update, AggressorAI on a world that lacks it); neither, and the world cannot be judged"
                   % (CPP_CLASS, " / ".join(ROWS_CLASSES))),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=True)


def idle_step():
    """GA1: Galen not escorting says 7124 every 6 s (`sw:120-129`): the monster-say record over 13 s."""
    acts = [lua("return trtwatch()", "the monster-say record is armed afresh for the 13 s"), w(13, "Orko idles at Galen's side: the periodic line comes every 6 s")]
    acts += lread("i7", "return trtsaid('7124') and 'sw say7124=ok' or 'sw say7124=none'", "GA1: text 7124 in the monster-say record")
    chk = [E("sw say7124=ok", "lua", after="i7", before="i7e", mn=1,
             quote="GA1: while not escorting Galen says text 7124, \"Help! Please, you must help me!\", every 6 s (`sw:64-67` the timer, `sw:120-129`; broadcast text 7124, "
                   "`bt:49`): the monster-say record holds it within 13 s. The module said it never until its fix (SHEET 8.2 item 1: the guard was "
                   "`HasEscortState(STATE_ESCORT_NONE)`, always false; now `!HasEscortState(STATE_ESCORT_ESCORTING)`); the rows say it too (D1)")]
    return Step("Idle", "Galen waits in his cage: he calls for help every 6 s, text 7124 (GA1)", acts, chk)


def accept_acts():
    """The accept through Galen's quest dialog; trtAcc is its clock (the module's hook runs at it)."""
    return [lua("return trtwatch()", "the monster-say record is armed again at the accept"), pick(GALEN, every=0.5, mx=16), w(0.5),
            click(G_GUID, "the player's click on Galen opens his quest dialog (a quest giver with one quest, through the bars of his cage)"), w(1),
            until("local r = trtaccept() if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'", every=2, mx=10, mk="acc",
                  c="the player presses Accept on 1393 \"Galen's Escape\" (the clock trtAcc is the accept: the module's hook runs at it)"), w(0.5)]


def state_reads(f, q, when):
    """GA2 / GA3 by `.npc info` on the selected Galen, GA4 and the open quest by one Lua read. GM mode stays off: the command asks the
    account's level, not GM mode, so the read costs Orko no `.gm` round."""
    acts = [mark(f), say(".npc info", "FALLBACK, a GM read %s: his faction and npc flags (GM mode stays off)" % when), wait_for("chat", "npcFlags: ", 20, after=f),
            w(0.5), mark(f + "e")]
    acts += lread(q, "return trtq() .. ' ' .. trtsayat('1854', trtAcc, -1, 3)", "GA4: text 1854 in the monster-say record within 3 s of the accept, and 1393 open in the quest log")
    chk = [E("sw say1854=ok", "lua", after=q, before=q + "e", mn=1,
             quote="GA4: at the accept of 1393 Galen says text 1854, \"Let us leave this place.\" (`sw:149`, no target; broadcast text 1854, `bt:49`): the monster-say record "
                   "holds it within 3 s of the accept (the record keeps the time it was heard, so the read may come later); D2: rows have no hook and no `StartScript`"),
           E("Faction: 495.", "chat", after=f, before=f + "e", mn=1,
             quote="GA3: he takes the escortee faction 495 until his respawn (`sw:148`, `Creature.cpp:2215`): `.npc info` %s says \"Faction: 495.\"; D2" % when),
           E("npcFlags: 0.", "chat", after=f, before=f + "e", mn=1,
             quote="GA2: his npc flags go to 0, so there is no second accept while he walks (`sw:146`, `esc:513`): `.npc info` %s says \"npcFlags: 0.\"; D2" % when),
           E("sw q1393=open", "lua", after=q, before=q + "e", mn=1, premise=True,
             quote="1393 is in the quest log and neither complete nor failed after the accept; otherwise the accept did not happen or the escort already ended, and "
                   "the step cannot be judged")]
    return acts, chk


def ga5(**win):
    return E(MOVE_WALK, "wire", after="acc", mn=1,
             quote="GA5: after the accept he walks (not runs) the path of `script_waypoint` 5391 (`sw:146`, `Start(false, ...)`, `esc:26-46` the first point after "
                   "2.5 s, `esc:519`, `swp:44`): wire `%s`; D3: rows have no path; this is the premise of every later step" % MOVE_WALK, **win)


def cage_checks():
    return [E("go~ %d state 1 -> 0" % CAGE, "wire", after="acc", within=6, mn=1,
              quote="GA6: leaving his spot he opens his cage (`sw:79-92`, `UseDoorOrButton`; the cage 29361 is a door, `w0508:2775`, state 1 closed): wire `go~ %d state 1 -> 0` "
                    "in the first 6 s of the accept (the first point comes at 2.5 s); D3: the cage never moves on rows" % CAGE),
            E("go~ %d state 0 -> 1" % CAGE, "wire", anchor="go~ %d state 1 -> 0" % CAGE, plus=0, within=3.5, mn=1,
              quote="GA7: at point 0 he shuts the cage again (`sw:103-106`, `ResetDoorOrButton`; the door's own autoclose would do it at 3 s, `w0508:2775` `data2` 196608): "
                    "wire `go~ %d state 0 -> 1` within 3.5 s of the opening; the delay is the lab's to record; D3" % CAGE)]


def accept_lost_step():
    """GA2-GA5 for the lost card: the accept, then the reads at acc+1 with GM mode off, so Orko leaves about 4 s after the accept."""
    acts = accept_acts() + [hold_until("trtAcc", 1)]
    reads, chk = state_reads("f1", "qa", "at the accept + 1 s")
    acts += reads + [mark("ae")]
    chk = chk + [ga5(before="ae")]
    return Step("Accept", "Orko accepts 1393 through Galen's dialog: text 1854, faction 495, npc flags 0, his first move (GA2-GA5)", acts, chk)


def accept_escort_step():
    """GA5-GA7 and GA9: the accept, the cage, and Orko's attack on the Seer 41705 while Galen is still beyond its reach."""
    acts = accept_acts()
    acts += [hold_until("trtAcc", 2.8),
             A({"walk_to": list(SEER_STAND)}, "GA9: right after the cage opens (2.5 s) Orko runs to the Lost One Seer 41705, 30 yd west of Galen's spawn (a player's run; "
               "the Seer is grey to him, but at melee reach it pulls him first on the lab's worlds: either start is the fight Galen answers)"),
             mark("sr"),
             until("return trtseer() == 'sw seer=ok near'", every=0.5, mx=16, c="Orko selects the Seer (or the Riftseeker of its spawn) by name, at most 8 s"),
             lua("return trtseer()", "the premise read: the Seer is selected, attackable, alive and within 11 yd"), mark("sre"),
             FACE, A({"melee": True}, "Orko holds melee with the Seer (turned to it, within reach) before he swings"),
             w(1, "the hold faces the Seer and walks Orko in if the run stopped short: the first swing comes in reach, never before"),
             mark("a"), lua("AttackTarget() return 'sw attack'", "GA9: Orko attacks the Seer, as a player does (Attack)"),
             w(4.5, "GA9's window: Galen's relocation notices the fight within about a second"), mark("ae")]
    chk = [ga5(within=6), *cage_checks(),
           E("sw seer=ok near", "lua", after="sr", before="sre", mn=1, premise=True,
             quote="the Seer 41705 (761 / 762, faction 51, `cre`) is selected, attackable, alive and within 11 yd of Orko; otherwise cannot judge"),
           F(ATTACK, "wire", after="acc", before="sr", premise=True,
             quote="Galen starts no fight of his own before Orko reaches the Seer (he leaves point 0 at about 7 s and comes within about 20 yd of the Seer at the "
                   "path's 20th yd, about 13 s): the assist below is his answer to the Seer's fight with Orko, not his own aggro; otherwise cannot judge"),
           E("attack start by 761 on player", "wire", any_=["attack start by 762 on player", "attack start by player on 761", "attack start by player on 762"],
             after="sr", before="ae", mn=1, premise=True,
             quote="the Seer and Orko fight: the Seer pulls Orko at melee reach or Orko attacks it, whichever comes first (on the lab's worlds the Seer pulls first, "
                   "about 1 s after Orko's arrival, r430); otherwise there is no fight for Galen to answer and GA9 cannot be judged"),
           E(ATTACK + "761", "wire", any_=[ATTACK + "762"], after="sr", before="ae", mn=1,
             quote="GA9: while he escorts, Galen attacks a non-friendly unit that fights a player within 40 yd and in sight (`esc:95-134`, `esc:140`, CAN_ASSIST `w0510:6334` "
                   "flags_extra 0x100000, `Creature.h:1115`): the Seer stands about 28 yd from him, beyond his own aggro range, and it fights Orko (its pull or Orko's attack): wire `%s761` "
                   "(or 762, the Riftseeker of the same spawn) from Orko's arrival at the Seer to 4.5 s after Orko's attack; D5: rows assist the escort's player only (an event on the map event's target)" % ATTACK)]
    return Step("Accept", "Orko accepts 1393 through Galen's dialog, the cage opens and shuts, and Orko attacks the Lost One Seer 30 yd off: Galen joins him "
                "(GA5-GA7, GA9)", acts, chk)


def cleanup_step():
    """Not judged: the open, failed or complete-but-untaken 1393 is abandoned, so a rerun starts clean."""
    acts = list(GM_OFF) + [lua("return trtabandon()", "the player abandons 1393 if it is still in the log (open, failed, or complete and not turned in)"), w(2)]
    acts += lread("q9", "return trtq()", "1393 is gone from the log")
    chk = [E("sw q1393=absent", "lua", after="q9", before="q9e", mn=1, premise=True,
             quote="cleanup: 1393 is turned in or abandoned and gone from the log, so a rerun starts clean (not a verdict)")]
    return Step("Cleanup", "Cleanup (not judged): Orko abandons 1393 if it is still in the log", acts, chk)


def step_marks(names):
    """The mark `finish` puts at the start of each step (the Setup is s0 and not in `names`)."""
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


def card_lost():
    S = step_marks(["Idle", "Accept", "Away", "Back", "Cleanup"])
    setup = setup_step("Setup: god mode, one hop to Galen Goodward in his cage and the sweep of the Lost Ones within %d yd (none is left near his first legs), Galen "
                       "alive and out of combat, his npc flags, faction and AI class read (W2)" % SWEEP_LOST, sweep=True)
    idle = idle_step()
    accept = accept_lost_step()

    acts = [A({"walk_to": list(AWAY_VIA)}, "the way away (SHEET decision 3): Orko runs east-south-east, off the path, in two legs of a walk (one leg is at most 150 yd)"),
            A({"walk_to": list(AWAY)}, "the second leg, 158 yd from the spawn: over the 100 yd of the lost check")]
    acts += from_spawn("ad", "the premise that Orko is beyond the lost check's 100 yd")
    acts += fallback_go(FB_AWAY, "not trtD or trtD < %d" % AWAY_MIN, "away",
                        "the walk did not bring Orko 110 yd off (a blocked leg): the spot by `.go xyz`, then the player again (SHEET decision 3)")
    acts += [mark("l"),
             until("local r = trtq() return string.find(r, 'failed', 1, true) ~= nil or string.find(r, 'complete', 1, true) ~= nil", every=1, mx=15, mk="f",
                   c="the lost check runs every 5 s out of combat (`esc:307-327`): until 1393 reads failed (it mostly has already, on the way), at most 15 s"),
             lua("trtF = trtQF or GetTime() return 'sw f clock=' .. (trtQF and 'event' or 'read')",
                 "the clock of the fail: the quest log's own event if the client gave one (exact), else this read (up to 25 s late); Galen's respawn is 300 s after it")]
    acts += lread("qf", "return trtq()", "GA18: the quest log's 1393 after the lost check")
    # The server fails 1393 and sends Galen home to disappear in one tick (`esc:316-318`, `ResetEscort` `esc:332-345`), but the wire tap writes
    # `gone` only when the client's 2 s fade of the destroyed unit ends: the window runs from the step's start to GONE_HOLD s after the fail's read.
    acts += [w(GONE_HOLD - 1, "the client's fade of the destroyed Galen ends before the window's end"), mark("qg")]
    chk = [E(MOVE_WALK, "wire", after=S["Away"], before="l", mn=1, premise=True,
             quote="Galen is walking when Orko goes: a wire move of 5391 between the step's start and the arrival away; otherwise the step cannot be judged"),
           E("sw ad walked", "lua", after="ad", before="ade", mn=1, premise=True,
             quote="Orko stands more than %d yd (2D) from Galen's spawn: far enough from the escort's first legs for the lost check; otherwise cannot judge" % WALKED),
           F(ATTACK, "wire", after=S["Away"], before="qfe", premise=True,
             quote="Galen has no fight from the step's start to the fail's read: the lost check runs only while he is out of combat (`esc:307-309`), so a fight would hold "
                   "the fail past its window; with one, the step cannot be judged (the %d yd sweep leaves no Lost One within reach of his first 60 yd)" % SWEEP_LOST),
           E("sw q1393=failed", "lua", after="l", before="qfe", mn=1,
             quote="GA18: Orko is more than 100 yd from Galen, so the lost check (the player beyond 100 yd, out of combat, every 5 s) fails 1393 (`esc:214-243`, `esc:307-327`, "
                   "`esc:168-178`, `Player.cpp:15994-16008`): the quest log reads it failed (isComplete -1) when Orko stands away, at most 15 s after his arrival "
                   "(the fail mostly comes on the way, 10 to 20 s after the accept); D7: rows fail it from their own lost check"),
           E("gone %d" % G_ENTRY, "wire", after=S["Away"], before="qg", mn=1,
             quote="GA18: and the failed escort goes home and disappears at once (`esc:316-318`, `ResetEscort` `esc:332-345`, `DisappearAndDie`): wire `gone %d` from the step's "
                   "start to %d s after the fail's read (the tap writes `gone` when the client's 2 s fade ends; Orko is 80 to 160 yd off and still sees the spawn); D7"
                   % (G_ENTRY, GONE_HOLD)),
           F("sw q1393=complete", "lua", after="l", before="qfe", quote="GA18: a lost escort does not complete the quest")]
    s_away = Step("Away", "Orko runs 150 yd away from Galen: the escort is lost, 1393 fails and Galen disappears (GA18)", acts, chk)

    acts = lread("ab", "return trtq()", "premise of the step: the quest failed in Away")
    acts += [A({"walk_to": list(AWAY_VIA)}, "the player walks back to the spawn in two legs (Galen went home when the quest failed and is back 300 s after)"),
             A({"walk_to": [round(SPAWN[0], 1), round(SPAWN[1], 1)]}, "the second leg: the spawn")]
    acts += from_spawn("hm", "the place of the wait")
    acts += fallback_go(FB_HOME, "not trtD or trtD > 15", "home", "the walk did not bring Orko to the spawn (a blocked leg): the spawn by `.go xyz`, then the player again")
    acts += [until("return GetTime() - trtF >= (trtQF and %d or %d)" % RESPAWN_FROM, every=1, mx=330, mk="rw",
                   c="GA17's window opens %d s after the fail's clock (%d s when the clock is the read's, which comes up to 25 s late)" % RESPAWN_FROM),
             until("return GetTime() - trtF >= (trtQF and %d or %d)" % (RESPAWN_FROM[0] + RESPAWN_WIN + 1, RESPAWN_FROM[1] + RESPAWN_WIN + 1), every=0.5,
                   mx=(RESPAWN_WIN + 10) * 2, c="Orko waits at the spawn to the window's end")]
    acts += [pick(GALEN, every=1, mx=15), w(0.5)]
    acts += [mark("f2"), say(".npc info", "FALLBACK, a GM read: his faction and npc flags after the respawn (GM mode stays off)"), wait_for("chat", "npcFlags: ", 20, after="f2"),
             w(0.5), mark("f2e")]
    chk = [E("sw q1393=failed", "lua", after="ab", before="abe", mn=1, premise=True,
             quote="the quest failed in the step before; otherwise Galen never left and the step cannot be judged"),
           E("seen %d" % G_ENTRY, "wire", after="rw", within=RESPAWN_WIN, mn=1,
             quote="GA17: 300 s after he is gone he is back at his spawn (`cre:59` respawn 300, `esc:180-195`): wire `seen %d` %d to %d s after the fail when the client gave "
                   "the quest log's event, else from %d s after the fail's read (which lags the fail by up to 25 s), Orko waiting at the spawn; D7"
                   % (G_ENTRY, RESPAWN_FROM[0], RESPAWN_FROM[0] + RESPAWN_WIN, RESPAWN_FROM[1])),
           E("Faction: 35.", "chat", after="f2", before="f2e", mn=1,
             quote="GA17: back with his template's faction 35, not the escortee's 495 (`esc:180-195`, `Creature.cpp:2215`)"),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1, quote="GA17: and a quest giver again (npc flags 2, `esc:252-283`)"),
           F("go~ %d" % CAGE, "wire", after=S["Back"], before="f2e",
             quote="GA17: the cage stays shut from the fail to the respawn: no state change of `go~ %d` (the module opens it only at a start, `sw:79-92`)" % CAGE)]
    s_back = Step("Back", "Orko waits at the spawn: Galen is back 300 s after he was lost, faction 35 and a quest giver (GA17)", acts, chk,
                  timeout=RESPAWN_FROM[0] + RESPAWN_WIN + 150)

    steps = finish(setup, [idle, accept, s_away, s_back, cleanup_step()])
    assert [s.name for s in steps[1:]] == list(S)
    expect_fail = {}
    add("sw-galen-lost", "Galens-Escape",
        "Swamp of Sorrows: Orko leaves Galen Goodward 150 yd behind: the escort is lost, 1393 fails and Galen comes back (W2, GA1-GA5, GA18, GA17)",
        steps, 460, SETUP_WHY_LOST, TRASH_WHY_LOST, expect_fail,
        ["Measures W2, GA1-GA5, GA18, GA17 (SHEET 5: Setup, Accept, Away, Back; an Idle step reads GA1 and a Cleanup step is added and not judged). Galen 40210. "
         "FALLBACKs: the hop, god mode, the sweep (%d yd from Galen's spawn: the lost check skips a fighting Galen, and the Seer 41705 and Ongeku 40214 stand by "
         "his first 60 yd), the reads (`.npc info`, `.npc aiinfo`, `.gps`), and a `.go xyz` to the away spot or home only if a walk is blocked. The accept, the "
         "run away and the walk back are a player's (SHEET decision 3: Orko runs away on foot; the spot is the candidate -9780 -3830, 158 yd from the spawn, reached "
         "in two legs since a walk is at most 150 yd). The Accept's reads come at the accept + 1 s with GM mode off (the sheet: acc+1), so Orko leaves about 4 s "
         "after the accept: he is 100 yd from Galen about 15 s after it and the fail comes at the next 5 s check, Galen 25 to 40 yd along his path. " % SWEEP_LOST + KNOWN +
         " Every step is expected green on both modes. GA17's window counts from the fail's clock: the client's quest-log event when it gives one, else the "
         "read after the walk away, which lags the fail by up to 25 s; the window opens earlier then (%d s, not %d s) so the respawn at 300 s stays inside. RERUN: "
         "Galen returns 300 s after he is lost, and the Seer and Ongeku 300 s after the sweep; run this card first on a world, then sw-galen-escort (which needs the "
         "Seer back)." % RESPAWN_FROM[::-1]], trash="clear")


def card_escort():
    S = step_marks(["Idle", "Accept", "Help", "Path", "Credit", "Leave", "Strongbox", "Cleanup"])
    setup = setup_step("Setup: god mode, one hop to Galen Goodward in his cage, Galen alive and out of combat, his npc flags, faction and AI class read (W2)")
    idle = idle_step()
    accept = accept_escort_step()
    KT = "Orko helps Galen between the actions (the tick: follow, and the FALLBACK sweep while he fights; between 1855 and 1856 it counts his fight seconds)"

    # Help: the Seer's fight is ended by one GM sweep, then the accept's state is read on Galen (GA2-GA4): faction 495 and npc flags 0 hold until his respawn.
    acts = [say(AOE_SEER, "FALLBACK: the Seer's fight ends (the lab's Orko swings too weakly; GA9 is already judged): 10 yd round Orko"), w(1.5),
            until("return UnitIsDead('target') or not UnitExists('target')", every=0.5, mx=20, c="the Seer is dead, at most 10 s"),
            w(0.5), pick(GALEN, every=0.5, mx=16), w(0.5)]
    reads, rchk = state_reads("f1", "qa", "after the Seer's fight (about 15 s after the accept)")
    acts += reads
    chk = [E("hp- 761 0/", "wire", any_=["hp- 762 0/"], after=S["Help"], within=6, mn=1, premise=True,
             quote="the Seer dies by the sweep, so Galen is out of the fight and walks on; otherwise the Path's start cannot be judged"),
           *rchk,
           F(DEAD, "wire", after=S["Help"], before="qae", premise=True, quote=DEAD_WHY)]
    s_help = Step("Help", "The Seer's fight ends; Galen's state after the accept: faction 495, npc flags 0, text 1854 (GA2-GA4)", acts, chk, timeout=120)

    # Path: Orko follows Galen and clears his fights until he says 1855 at point 20.
    acts = [until("trtkt() return UnitName('target') == '%s' and not UnitIsDead('target') and not UnitAffectingCombat('target') and CheckInteractDistance('target', 2)"
                  % esc(GALEN), every=0.5, mx=60, mk="pc",
                  c="Orko catches up with Galen (FollowUnit) and Galen is out of combat: the next fight is the first of the path (GA8's anchor), at most 30 s"),
            lua("trtFC = nil return 'sw fc armed'", "the first fight of the path is not seen yet"),
            until("trtkt() if UnitName('target') == '%s' and UnitAffectingCombat('target') then trtFC = true end "
                  "return trtFC or trtsaid('1855') or trtlost() or GetTime() - trtAcc > %d" % (esc(GALEN), CREDIT_MAX), every=0.5, mx=(CREDIT_MAX + 30) * 2, mk="fc",
                  c="Orko follows Galen until his first fight of the path (GA8's mark: the tick sees the fight at most 0.5 s after it starts, and the window starts "
                    "2 s before an until's mark)"),
            lua("return 'sw fc=' .. (trtFC and 'fight' or 'none')", "the premise of GA8: the mark is a fight's, not the bound's"),
            until("trtkt() return trtsaid('1855') or trtlost() or GetTime() - trtAcc > %d" % EARLY, every=0.5, mx=(EARLY + 30) * 2,
                  c="Orko follows Galen and, whenever he fights, FALLBACK: clears the Lost Ones round him with `%s`, the first %d s from the accept" % (AOE_HELP, EARLY))]
    acts += from_spawn("pw", "the premise that Orko has left the spawn with the escort")
    acts += [until("trtkt() if trtsaid('1855') or trtlost() then return true end if trtWalked == false then return true end "
                   "return GetTime() - trtAcc > %d" % CREDIT_MAX, every=0.5, mx=(CREDIT_MAX + 30) * 2, mk="h",
                   c="Orko follows on and clears Galen's fights through the Lost Ones' camps until he says text 1855 at point 20, at most %d s from the accept (the clock, "
                     "not the ticks), or until 1393 failed or the escort never left the spawn" % CREDIT_MAX),
             lua("trtH = trtSay['1855'] or GetTime() return 'sw h clock'", "the clock of the end: Galen's text 1855 (or the bound)"), mark("pe")]
    chk = [E("sw pw walked", "lua", after="pw", before="pwe", mn=1, premise=True,
             quote="Orko stands more than %d yd (2D) from Galen's spawn %d s in: the escort left it; otherwise the step cannot be judged" % (WALKED, EARLY)),
           E("sw fc=fight", "lua", after="fc", within=3, mn=1, premise=True,
             quote="the tick saw Galen in a fight on the path before 1855 and the bound; otherwise GA8 cannot be judged"),
           E("Look out! The", "chat", any_=["Help! I'm under attack!"], after="fc", within=3, mn=1,
             quote="GA8: while escorting, a fight's start makes Galen say text 1628, \"Look out! The $n attacks!\", or 1629, \"Help! I'm under attack!\" (`sw:69-73`, `Aggro`, "
                   "`esc:75-89`; broadcast texts, `bt:49`): one of the two from 2 s before to 3 s after the tick saw his first fight of the path, Orko at his side "
                   "(a say carries 25 yd; at the Seer's assist he is about 28 yd off, so the line is read here); D4: rows have no fight line"),
           F("sw q1393=failed", "lua", after=S["Path"], before="pe",
             quote="GA10: the Lost Ones fight him on the path; he fights, walks back and walks on, Orko stays within 100 yd, and the quest does not fail on the way "
                   "(`esc:214-243`, `esc:307-327`, `esc:371-390`); GA11 at point 20 proves he walked on past the camps"),
           F(DEAD, "wire", after=S["Path"], before="pe", premise=True, quote=DEAD_WHY)]
    s_path = Step("Path", "Orko follows Galen through the Lost Ones' camps and clears his fights; Galen calls out at the first (GA8, GA10)", acts, chk,
                  timeout=CREDIT_MAX + 90)

    # Credit: point 20.
    def kt():
        return lua("trtkt() return 'sw kt'", KT)

    acts = lread("e3", "return trtq()", "GA13: the quest log's 1393 right after 1855")
    acts += [kt()] + lread("e2", "return trtsayat('2076', trtSay['1855'], -0.5, 2.5)", "GA12: the emote 2076 in the monster-emote record, 0 to 2 s after 1855")
    acts += [kt(), pick(GALEN, every=0.5, mx=16), kt(), w(0.5), FACE,
             lua("CameraZoomOut(10) FlipCameraYaw(40) return 'zoom yaw'", "a face sets its own camera distance; out again right before the shot, and the camera turned 40 "
                 "degrees round Orko, so his body does not hide Galen"), w(0.5),
             A({"shot": "cs"}, "GA11: Galen faces Orko at point 20 (by eyes; the facing is not judged, `sw:107-111`)"),
             lua("FlipCameraYaw(-40) return 'yaw back'", "the camera back behind Orko"), kt(),
             say(AOE_HELP, "FALLBACK: one sweep at point 20 clears the Lost Ones round it (the Mudlurker 38896 11 yd off, the Muckdweller 2563837 by the leg to point 21), "
                 "so the 15 s wait and the run to point 21 meet no fight"), w(1.5), kt()]
    acts += lread("e1", "return trtsayat('1855', trtAcc, 0, %d)" % CREDIT_MAX, "GA11: text 1855 in the monster-say record, within the card's window of the accept")
    acts += [until("trtkt() return GetTime() - trtH >= 10", every=0.5, mx=40, c="Orko stays at Galen's side to 10 s after 1855")]
    chk = [E("sw q1393=complete", "lua", after="e3", before="e3e", mn=1,
             quote="GA13: at point 20 the escort's player (and his group at reward distance) gets 1393 complete (`sw:113`, `GroupEventHappens`, `Player.cpp:15977-15992`): the quest log "
                   "reads it complete (isComplete 1) at the step's first read, 1 to 3 s after 1855; D6: nothing on rows completes an event quest"),
           E("sw say2076=ok", "lua", after="e2", before="e2e", mn=1,
             quote="GA12: at point 20 the emote 2076, \"Galen Goodward whispers to $n the secret to opening his strongbox.\" (`sw:112`, `bt:49`): the monster-emote record holds it "
                   "0 to 2 s after 1855; D6"),
           E("sw say1855=ok", "lua", after="e1", before="e1e", mn=1,
             quote="GA11: at point 20 (the path's %.0f yd from the spawn, `swp:44`) Galen faces Orko and says text 1855, \"Thank you, $n. I will remember you always. You can find my "
                   "strongbox in my camp, north of Stonard.\" (`sw:107-111`, `bt:49`): the monster-say record holds it within %d s of the accept (%.0f s of walk at %.1f yd/s plus 7 s "
                   "to leave point 0, plus the Seer's fight and the camps' fights); D6: rows have no point 20" % (PATH_YD, CREDIT_MAX, PATH_YD / WALK_YD, WALK_YD)),
           EYES("cs", "GA11: Galen stands at point 20, turned to Orko, the lost camp behind them; read by eyes"),
           F("sw q1393=failed", "lua", after=S["Credit"], before="e1e", quote="GA13: 1393 has not failed at point 20"),
           F(DEAD, "wire", after=S["Credit"], before="e1e", premise=True, quote=DEAD_WHY)]
    s_credit = Step("Credit", "At point 20 Galen thanks Orko, whispers the strongbox's secret and 1393 is complete (GA11-GA13)", acts, chk)

    # Leave: the 15 s wait (out of combat only), the emote 1856 with the run to point 21, the disappearance; the windows hang on the emote's mark d.
    acts = [until("trtkt() return trtsaid('1856') or trtlost() or GetTime() - trtH > 75", every=0.5, mx=170, mk="d",
                  c="Orko stays at Galen's side (the tick counts his fight seconds) until the emote 1856, at most 75 s after 1855")]
    acts += lread("e4", "return trtsayat('1856', trtSay['1855'], 13, 19 + trtBF + (trtBF > 0 and 5 or 0)) .. ' fight=' .. string.format('%.1f', trtBF)",
                  "GA15: the emote 1856 13 to 19 s after 1855, plus the seconds he fought at point 20 and 5 s for his walk back to it after a fight")
    acts += [until("return GetTime() - (trtSay['1856'] or trtH) >= 15", every=0.5, mx=40, c="Orko waits to 15 s after the emote: the run of 35 yd, the destroy, the client's fade"),
             mark("lv")]
    chk = [E("sw say1856=ok", "lua", after="e4", before="e4e", mn=1,
             quote="GA15: leaving point 20 for 21 after the 15 s wait he emotes 1856, \"Galen Goodward disappears into the swamp.\" (`sw:93-95`, `WaypointStart(21)`, `swp:44` wait "
                   "15000): the monster-emote record holds it 13 to 19 s after 1855, longer by the seconds he fought there and 5 s for his walk back after a fight (the wait "
                   "counts only out of combat, `esc:248`); `fight=` in the line is that count; D6"),
           E(MOVE_RUN, "wire", after="d", within=5, mn=1,
             quote="GA14: at point 20 he switches to run (`sw:115`, `SetRun(true)`, `esc:449-466`) and after the wait runs to point 21: wire `%s` with the emote 1856 (the "
                   "same `WaypointStart`), within 5 s of the record's mark of it (the sheet: 13 to 19 s after 1855, which a fight at point 20 moves); D6" % MOVE_RUN),
           E("gone %d" % G_ENTRY, "wire", after="d", within=14, mn=1,
             quote="GA16: at point 21 the path ends and he disappears (`esc:252-283`, `DisappearAndDie`; point 21 is 35 yd on, about 4 s at his run, and the tap writes `gone` "
                   "when the client's 2 s fade ends): wire `gone %d` within 14 s of the emote's mark (the sheet: 16 to 28 s after 1855); D6" % G_ENTRY),
           F(ATTACK, "wire", after="d", within=14, premise=True,
             quote="no fight on his run to point 21 (the sweep at point 20 cleared it): a fight there would hold the path's end and repeat 1856 (GA22), so with one the "
                   "step cannot be judged"),
           F(DEAD, "wire", after=S["Leave"], before="lv", premise=True, quote=DEAD_WHY)]
    s_leave = Step("Leave", "Galen runs on and disappears into the swamp (GA14-GA16)", acts, chk, timeout=150)

    # Strongbox: the quest's ender, 149 yd on from point 21.
    acts = lread("sb0", "return trtq()", "the premise of the step: 1393 is complete in the quest log")
    acts += [A({"walk_to": list(BOX_MID)}, "Orko walks to the strongbox in the swamp's open ground, in two legs (point 21 is 76 yd from the first, the strongbox 73 yd on; "
               "a leg is at most 150 yd)"),
             A({"walk_to": list(BOX_STAND)}, "the second leg: beside the strongbox 29360")]
    acts += from_spawn("bx", "the place of the strongbox read")
    acts += [lua("trtDB = nil if trtGX and trtGY then trtDB = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) end return 'sw bxd=' .. tostring(trtDB)" % (BOX[0], BOX[1]),
                 "Orko's distance to the strongbox")]
    acts += fallback_go(FB_BOX, "not trtDB or trtDB > 4", "box",
                        "the walk did not bring Orko within 4 yd of the strongbox (a blocked or short leg; a click out of reach stops the run): the spot by `.go xyz`, "
                        "then the player again")
    acts += [say(AOE_BOX, "FALLBACK: the beasts by the strongbox (a Swamp Jaguar 767 at 15.3 yd, a Sawtooth Crocolisk 1082 at 17.0 yd, both wander) are cleared "
                 "round Orko: a beast's hit interrupts the strongbox's 5 s Opening 6478, and the box never opens"), w(1.5),
             until("return not UnitAffectingCombat('player')", every=0.5, mx=20, c="Orko is out of combat before the click, at most 10 s")]
    acts += lread("sbc", "return 'sw sbc=' .. (UnitAffectingCombat('player') and 'fight' or 'idle')", "the premise: Orko out of combat at the click")
    acts += [click_obj(BOX_GUID, "the player's click on Galen's Strongbox: a quest giver object, usable while he holds 1393 complete (`GameObject.cpp:1323`)"), w(1),
             until("return trtturnin() == 'reward'", every=2, mx=12, c="the player completes 1393 and takes the Visionary Buckler (not a choice)"), w(2)]
    acts += lread("sb1", BAG_COUNT + "return 'sw item6828=' .. trtcount(6828)", "Q2: the bag after the turn-in (a bag scan: benilla's 1.12 API has no GetItemCount)")
    acts += lread("sb2", "return trtq()", "Q2: 1393 is gone from the log")
    chk = [E("sw q1393=complete", "lua", after="sb0", before="sb0e", mn=1, premise=True,
             quote="1393 is complete in the quest log before the strongbox (GA13); otherwise the step cannot be judged"),
           E("sw sbc=idle", "lua", after="sbc", before="sbce", mn=1, premise=True,
             quote="Orko is out of combat at the click: a hit interrupts the strongbox's Opening (cast failed 6478) and the box never opens; otherwise the step cannot be judged"),
           E("sw item6828=1", "lua", after="sb1", before="sb1e", mn=1,
             quote="Q2: the strongbox 32569 ends 1393 and gives the Visionary Buckler 6828 (`w0507b:12318`, `gameobject_involvedrelation`, `w0507:2230`): the bag holds 1"),
           E("sw q1393=absent", "lua", after="sb2", before="sb2e", mn=1,
             quote="Q2: 1393 is turned in and gone from the log")]
    s_box = Step("Strongbox", "Orko walks on to Galen's strongbox, opens it and turns 1393 in with its reward (Q2)", acts, chk, timeout=240)

    steps = finish(setup, [idle, accept, s_help, s_path, s_credit, s_leave, s_box, cleanup_step()])
    assert [s.name for s in steps[1:]] == list(S)
    expect_fail = {}
    add("sw-galen-escort", "Galens-Escape",
        "Swamp of Sorrows: Orko escorts Galen Goodward out of the Fallow Sanctuary, finds his strongbox and turns in Galen's Escape (W2, GA1-GA16, Q2)",
        steps, 480, SETUP_WHY, TRASH_WHY_ESCORT, expect_fail,
        ["Measures W2, GA1-GA16, Q2 (SHEET 5: Setup, Accept, Help, Path, Credit, Leave, Strongbox; an Idle step reads GA1 and a Cleanup step is added and not judged). "
         "Galen 40210, the Seer 41705, the strongbox 29360. FALLBACKs: the hop, god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`), the end of the Seer's fight "
         "(`%s`), the help tick's `%s` round Orko whenever Galen fights (the lab's Orko is too weak to keep him alive through about 20 Lost Ones), one such sweep at "
         "point 20, one `%s` beside the strongbox before its click (the wandering beasts there interrupt its Opening), and a `.go xyz` beside the strongbox only if a "
         "walk is blocked. The accept, the run to the Seer and the attack on it, the follow, the walk to the "
         "strongbox and the turn-in are a player's. Orko runs to the Seer right after the cage opens, so his attack comes about 11 s after the accept, while Galen is "
         "still about 28 yd from it (his own aggro reaches it at the path's 20th yd, about 13 s): the sheet's GA2 / GA3 read at acc+1 moves to Help (faction 495 and "
         "npc flags 0 hold until his respawn), and GA8 moves to Path (at the assist he is past the 25 yd a say carries). " % (AOE_SEER, AOE_HELP, AOE_BOX) + KNOWN +
         " Every step is expected green on both modes. Galen's death is a premise of Help, Path, Credit and Leave (cannot judge, not red), and the loops end "
         "at once on a failed 1393. The windows come from the path (`swp:44`): %.0f yd to point 20 at %.1f yd/s is %.0f s without a fight and 7 s to leave point 0; the "
         "bound from the accept to 1855 is %d s (the first C++ run measures it), and Leave's windows hang on the emote 1856's mark, so a fight at point 20 moves them "
         "with it. RERUN: Galen is gone 300 s after point 21 and the Seer 300 s after its death; a stopped run leaves Galen walking his path to its end (with Orko "
         "offline the lost check never fails, `esc:214-243`) and gone 300 s, which the next Setup's premises (npc flags 2, faction 35, alive, idle) read as cannot "
         "judge. Run sw-galen-lost first on a world, then this card." % (PATH_YD, WALK_YD, PATH_YD / WALK_YD, CREDIT_MAX)])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Swamp-of-Sorrows/sw_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Swamp-of-Sorrows/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: walk / follow / use / click where the flow can be played; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc aiinfo`, `.npc info`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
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
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-swamp-of-sorrows"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sw"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Swamp of Sorrows"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-swamp-of-sorrows/",')
    L.append("]")
    L.append('dungeon = "Swamp of Sorrows"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-swamp-of-sorrows/", "rows:20261110190000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % LEAD)
    L.append("group = false")
    L.append("")
    L.append("[setup]")
    L.append("quests_absent = [%d]" % QUEST)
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


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, trash):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = trash
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, trash="keep"):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, trash))


def main():
    card_lost()
    card_escort()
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
