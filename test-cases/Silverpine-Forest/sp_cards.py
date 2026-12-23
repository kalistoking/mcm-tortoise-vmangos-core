import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Silverpine-Forest/sp_cards.py"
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






# ==== Silverpine Forest pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "sp_floor.tsv"), "test-cases/Silverpine-Forest/sp_cards.py", check=CHECK_ONLY)

ERLAND = "Deathstalker Erland"
ASTOR = "Astor Hadren"
RANE = "Rane Yorick"
QUINN = "Quinn Yorick"
WORG = "Mottled Worg"
E_ENTRY, A_ENTRY = 1978, 6497
E_GUID, A_GUID, RANE_GUID = 19107, 44738, 19109
Q_ERL, QT_ERL = 435, "Escorting Erland"
Q_DS, QT_DS = 1886, "The Deathstalkers"
ERLAND_AT = (1409.68, 1090.26, 53.7694)  # Erland's spawn 19107 (`cre`), still, respawn 413 s
RANE_AT = (1290.69, 1204.7)  # Rane's spawn 19109, by point 14 of the path
# the escort's own fight (ER6, ER7): the worg 28323 (`cre`: 1317.18 1090.6, wander 10), 4.8 yd from point 6 of the path. Erland reaches point 4 at about
# acc+25 and point 5 (24.2 yd from the worg's spawn) at about acc+33, and takes the worg by his own 18 yd range at about acc+36 (round 2, both modes: his
# point 6 leg starts at acc+33.0 on the wire, his `attack start` at acc+35.7 / acc+37.8). The player follows him to acc+RUN_AT (Erland by point 3), runs
# ahead by points 4 and 5 to a stand on the road 11.9 yd east of the worg's spawn and walks in to it at acc+PULL_AT, when Erland is about 31-34 yd from
# it: beyond his own range, within the 40 yd of his assist. The legs and the stand have one floor each, nothing over them (vmapfloor, every yard).
PATH_P4 = (1359.02, 1080.85)  # point 4 of his path (`swp`), floor 52.46
PATH_P5 = (1341.43, 1087.39)  # point 5, floor 52.69
WORG_SPAWN = (1317.18, 1090.6)  # the worg 28323's spawn (`cre`)
FIGHT_STAND = (1329.0, 1089.5)  # on the road from point 5 toward point 6, floor 51.53: 11.9 yd from the worg's spawn, 12.5 yd from point 5
RUN_AT = 20  # s after the accept: the player leaves the follow and runs ahead
PULL_AT = 29  # s after the accept: the melee hold walks the player in to the worg
assert 11.5 <= math.hypot(FIGHT_STAND[0] - WORG_SPAWN[0], FIGHT_STAND[1] - WORG_SPAWN[1]) <= 12.5
assert 24.0 <= math.hypot(PATH_P5[0] - WORG_SPAWN[0], PATH_P5[1] - WORG_SPAWN[1]) <= 24.5
HOME_STAND = (ERLAND_AT[0] - 1.5, ERLAND_AT[1])  # 1.5 yd west of Erland's spawn: within the 5.6 yd of a click on him
# Erland stands inside his house: its west wall (about x 1405.3) stops a straight walk west from the spawn, the door is on the south side. Every walk
# out goes 9 yd due south first (the line of the 130 yd walk to the away spot, walked both ways), then by points 1 and 2 of his own path.
DOOR_OUT = (HOME_STAND[0], 1081.0)  # 9 yd due south of the home stand, out of the door (floor 52.52)
PATH_P1 = (1400.49, 1080.42)  # point 1 of his path (`swp`), floor 52.50
PATH_P2 = (1388.48, 1083.1)  # point 2 of his path, floor 52.52
CLEAR_STAND = (1382.5, 1092.0)  # 2.4 yd from the worg 28322's spawn (1380.2, 1091.3, wander 10), 37.4 yd from the worg 19112's (beyond its pull at any wander);
#                                  north-west of point 2, clear of the crates east of it (x 1387-1396, y 1085-1098)
# the escort's end: upstairs by Quinn (points 23-26 at z 58.51) and down the stairs to Rane by Erland's own points in reverse (`swp`, floors read by vmapfloor)
UPSTAIRS = (1310.51, 1207.36, 58.51)  # point 24, 2.1 yd from point 26, where the follow ends
STAIRS_DOWN = [(1305.01, 1206.1), (1297.8, 1210.04), (1297.38, 1212.87),  # points 23, 22, 21: the upper floor (58.5)
               (1298.55, 1220.43), (1301.32, 1220.9), (1297.5, 1207.18),  # points 20, 19, 18: the stairs' foot and the ground floor (53.7)
               (1290.72, 1207.44)]  # point 17: out of the door (52.7), 3.7 yd from Rane's stand
AWAY = (1409.7, 960.3, 51.5)  # 130 yd due south of Erland's spawn on the flat road, off the path that runs west
FB_AWAY = FLOOR.go(0, AWAY[0], AWAY[1], AWAY[2], "away: 130 yd south of Erland's spawn, off the path that runs west")
FB_HOME = FLOOR.go(0, ERLAND_AT[0], ERLAND_AT[1], 53.7, "home: Erland's spawn")
FB_RANE = FLOOR.go(0, 1293.2, 1204.7, 52.8, "Rane Yorick's stand point, 2.5 yd east of her spawn")
FB_UP = FLOOR.go(0, UPSTAIRS[0], UPSTAIRS[1], UPSTAIRS[2], "upstairs by Quinn Yorick, point 24 of Erland's path")
AWAY_MIN = 105  # yd from Erland's spawn: nearer than this and the walk away did not take Orko beyond the lost check's 100 yd with margin
AWAY_D = round(math.hypot(AWAY[0] - ERLAND_AT[0], AWAY[1] - ERLAND_AT[1]), 1)
assert 129.5 <= AWAY_D <= 130.5, AWAY_D

CLS_ERLAND = ("npc_deathstalker_erlandAI", ["AggressorAI", "CreatureEventAI"])
CLS_ASTOR = ("npc_astor_hadrenAI", ["AggressorAI"])

TXT = {  # the monster-say record: pattern (plain find) per broadcast text
    "481": "keep an eye open for those wolves",
    "482": "Those wolves like to",
    "484": "We made it! Thanks",
    "534": "good to see you again, Erland",
    "535": "Masses of wolves",
    "536": "If I am excused",
    "537": "Hello, Quinn",
    "538": "take better care of yourself",
}
FIGHT = ["is upon us", " attacks!", "I am under attack"]  # 541, 543, 544 (by Erland)


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_SP = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtBy = {} trtQS = {} trtFN = 0 trtFT = nil "
    # the monster-say record (first hearing, count, speaker per text; the first line of any speaker; Erland's fight lines) and the `.gps` parse
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_SYSTEM' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    # the first `.quest status` reply of each quest and state ("Quest ID: 435 - [FAILED] - ...", `Commands.cpp:4276`): trtQS['435FAILED'] is its clock
    "local _, _, qi, qs = string.find(tostring(arg1), 'Quest ID: (%d+) %- %[(%u+)%]') if qi and not trtQS[qi .. qs] then trtQS[qi .. qs] = GetTime() end "
    "else local t = GetTime() local who = tostring(arg2) if not trtBy[who] then trtBy[who] = t end "
    "for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = t trtSpk[k] = who end end end "
    "if who == '" + ERLAND + "' then for _, p in ipairs({ '" + "', '".join(FIGHT) + "' }) do if string.find(tostring(arg1), p, 1, true) then "
    "trtFN = trtFN + 1 if not trtFT then trtFT = t end end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtBy = {} trtQS = {} trtFN = 0 trtFT = nil return 'watch' end "
    "function trtsaid(k) return trtSay[k] ~= nil end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'sp say' .. k .. '=none' end if not b then return 'sp say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'sp say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'sp say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtbyat(n, b, lo, hi) local t = trtBy[n] if not t then return 'sp by ' .. n .. '=none' end if not b then return 'sp by ' .. n .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'sp by ' .. n .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'sp by ' .. n .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtfight() if trtFN > (trtFN0 or 0) then return 'sp fightline=yes n=' .. (trtFN - (trtFN0 or 0)) end return 'sp fightline=none' end "
    # the quest log's state of a quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'sp q=complete' elseif d == -1 then return 'sp q=failed' end return 'sp q=open' end end "
    "return 'sp q=absent' end "
    # a unit as the player sees it: the selected unit is the name, alive, within 11 yd, in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'sp unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'sp unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "local c = UnitAffectingCombat('target') and 'fight' or 'idle' return 'sp unit=ok ' .. d .. ' ' .. c end "
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtturnin() if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
    "if GossipFrame and GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'sp abandon=yes' end end return 'sp abandon=none' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the escort's player: one tick. Erland stays selected and the player follows him; while Erland has a victim within 10 yd of the player, the player
    # takes the victim (AssistUnit) and attacks it (AttackTarget), then picks Erland again on the next tick
    "function trtkt() if UnitName('target') ~= '" + ERLAND + "' then TargetByName('" + ERLAND + "', true) return false end "
    "if UnitIsDead('target') then return false end "
    "local v = UnitExists('targettarget') and UnitCanAttack('player', 'targettarget') and not UnitIsDead('targettarget') "
    "if v and CheckInteractDistance('target', 3) then AssistUnit('target') if UnitCanAttack('player', 'target') then AttackTarget() end return false end "
    "FollowUnit('target') return false end "
    # an open gossip frame: the option count, the options, the text (its first 200 and last 240 characters): benilla's frames, unverified
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'sp ' .. tag .. ' closed' end local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return 'sp ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' ... ' .. string.sub(t, -240) end "
    "return 'sp helpers'")

# the Erland cards' own Lua, loaded after LUA_SP (the Astor card keeps LUA_SP alone): the player's auto-attack state (trtSwing by PLAYER_ENTER/LEAVE_COMBAT;
# AttackTarget() toggles the swing, so trtswing() starts it only when it is off), the quest log's event (trtQF: the time 435 first reads failed, isComplete -1,
# a scan without ExpandQuestHeader), and the follow tick again with the swing started only in reach (9.9 yd) and never toggled off: a victim taken by
# AssistUnit stays selected while it lives in reach (the first runs showed an unhelped Erland, 244 hp, dead to one worg in 21 s), then Erland again
LUA_ER = (
    "function trterw() if not trtE then trtE = CreateFrame('Frame') "
    "for _, e in ipairs({ 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'QUEST_LOG_UPDATE' }) do trtE:RegisterEvent(e) end "
    "trtE:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif not trtQF then for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == '" + QT_ERL + "' and d == -1 then trtQF = GetTime() end end end end) end return 'sp erland watch' end "
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    "function trtkt() if UnitName('target') ~= '" + ERLAND + "' then if UnitExists('target') and UnitCanAttack('player', 'target') and not UnitIsDead('target') "
    "and CheckInteractDistance('target', 3) then trtswing() return false end TargetByName('" + ERLAND + "', true) return false end "
    "if UnitIsDead('target') then return false end "
    "local v = UnitExists('targettarget') and UnitCanAttack('player', 'targettarget') and not UnitIsDead('targettarget') "
    "if v and CheckInteractDistance('target', 3) then AssistUnit('target') "
    "if UnitCanAttack('player', 'target') and CheckInteractDistance('target', 3) then trtswing() end return false end "
    "FollowUnit('target') return false end "
    "return 'sp erland helpers'")

# the escort card's own Lua, loaded at its Help step after LUA_ER (the lost card never loads it): the follow tick wrapped with Erland's fight clock (trtEF:
# the first tick that sees him in combat, cleared when a tick sees him out of it) and a guarded GM FALLBACK: when he has fought 12 s, the player's help has
# not come (alone he died to one worg in 21-25 s in round 2, 244 hp), so `.aoedamage 5000 20` around the player (valid attack targets only, never Erland:
# AnyAoETargetUnitInObjectRangeCheck), at most every 3 s, counted in trtAoeN. A second load keeps the first unwrapped tick (trtkt0).
LUA_ESC = (
    "if trtkt ~= trtktw then trtkt0 = trtkt end trtEF = nil trtAoeT = nil trtAoeN = 0 "
    "function trtktw() local t = GetTime() if UnitName('target') == '" + ERLAND + "' and not UnitIsDead('target') then "
    "if UnitAffectingCombat('target') then if not trtEF then trtEF = t end else trtEF = nil end end "
    "if trtEF and t - trtEF >= 12 and (not trtAoeT or t - trtAoeT >= 3) then trtAoeT = t trtAoeN = trtAoeN + 1 "
    "SendChatMessage('.aoedamage 5000 20', 'SAY') end return trtkt0() end trtkt = trtktw "
    "function trtaoe() return 'sp aoe=' .. trtAoeN end "
    "return 'sp escort helpers'")

GM_OFF = [say(".gm off", "the player is a player again: the dialogs, the follow, the fights and the turn-in are a player's"), w(1),
          say(".gm visible on", "the player is visible first: a unit sees him as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names the player himself: `.quest status` / `.quest add` / `.gps` take the server's selection, else himself")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there; the player selects himself first (`.gps` reads the selection). A plain wait, not a wait_for."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: the player himself (`.gps` reads the selection)"),
            say(".gps", GPS), w(2)]


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def step_marks(names):
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


def here(tag, x, y, z, near, why):
    """The player's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the GM `.gps` reads the selection"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the player's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'sp %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'sp %s ok ' .. t end return 'sp %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("sp %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: the player selects himself, `.quest status <id>` answers "Quest ID: N - [<state>]" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def aiinfo_read(what):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie")]


def aiinfo_checks(cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after="ai", before="aie", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `CreatureAISelector.cpp:44-46`) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def say_read(tag, specs, what):
    """A read of the monster-say record against a base stamp: specs = [(text key, base var, lo, hi)]."""
    code = "return " + " .. ' ' .. ".join("trtsayat('%s', %s, %g, %g)" % s for s in specs)
    return lread(tag, code, what)


def walk_fallback(tag, x, y, fb, near, why, zmin=None):
    """The player's place by `.gps` after a walk (GM off: the command asks the account's level), and the point by `.go xyz` if the walk did not bring
    him within `near` yd of (x, y) (and, with `zmin`, not as high as zmin: an upper floor)."""
    far = "not trtD or trtD > %d" % near if zmin is None else "not trtD or trtD > %d or trtGZ < %g" % (near, zmin)
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the `.gps` reads the selection"), w(0.5),
            mark(tag), say(".gps", "FALLBACK, a GM read: the player's place at the end of the walk"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'sp %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'sp %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), "the distance to the walk's end"), w(1),
            lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "return 'sp %s=fallback' end return 'sp %s=walked'" % (far, fb, tag, tag), "FALLBACK: %s" % why), w(4)]


CLS_NOTE = "AggressorAI from his template today (`ai_name` ''), CreatureEventAI once the rows package is applied"

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-silverpine-forest loaded: Erland's escort AI and the accept hook of quest 435, "
    "Astor's gossip and faction hooks) and on a rows world (rows run: i3 / w1, the module not loaded: Erland is an AggressorAI that stands, Astor an "
    "AggressorAI with the default greeting) until the rows update 20261111200000 (SHEET 8.2 R1), which is applied on all five worlds, so a rows world now runs the rows: Erland escorts by quest_start_scripts 435 and his EventAI, Astor talks by menu 6497040. The world picks the mode; the card neither cleans "
    "nor switches it, and the Setup records the subject's AI class as the world proof (W2). `depends` holds the rows update 20261111200000; no step carries `expect_fail`. Quote keys: sp = modules/mod-zone-silverpine-forest/src/silverpine_forest.cpp, ldr = src/mod_zone_silverpine_forest_loader.cpp, "
    "esc = src/game/AI/ScriptedEscortAI.cpp, swp = sql/base/tw_world_script_waypoint.sql:44, mov = sql/base/tw_world_creature_movement.sql:46, "
    "w0510 = sql/database_updates/world/20260510092659_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, w0511l = "
    "sql/database_updates/world/20260511053220_world.sql, cre = sql/base/tw_world_creature.sql, bt = sql/base/tw_world_broadcast_text.sql:49, "
    "npct = sql/base/tw_world_npc_text.sql:54, fac = sql/base/tw_world_faction_template.sql:51; the lines are those of the SHEET. A card's quest is absent "
    "before the run (the harness's quests_absent). Setup is the shortest legal way to the subject: one hop, god mode, the premises and the AI read; the "
    "accept, the follow, the fights, the walks, the dialogs, Vanish, the kill, the loot and the turn-in are a player's, GM off. A quest's server state is read by `.quest status` "
    "(never `.quest complete` as a premise), the client's `isComplete` beside it; the client's gossip and quest texts are benilla's and unverified until a first "
    "run records them. A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not, `GameObject.cpp:1278-1284`). "
    "Every window hangs on a mark set by the act and ends inside its step; every Erland line is read in a clock window of the monster-say record (an `until`, "
    "never a `wait_for` on a line a rows world may not say). Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")
SETUP_WHY = "the fixed cost of the run: one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"
TRASH_WHY_ERLAND = ("Erland (faction 98) is not in combat at rest; the worg 28322 (29.5 yd from his spawn, wander 10, 11.6 yd from point 2) is the one creature that "
                    "can reach his 18 yd range in the first 20 s of the path and take him before the player's fight (ER7 would then only add threat, `esc:122-131`), "
                    "so the player kills it by melee in the Setup, as a player clears the way before an escort; no GM sweep, and the worgs further on are the escort's subject (ER6-ER8)")
TRASH_WHY_ASTOR = "Astor patrols a road with nothing hostile to a Horde player near (faction 68 is the Undercity's); nothing is swept"
MOVE_PREM_Q = ("ER4's premise: Erland's first move is on the wire from 2 to 6 s after the accept (`esc:519`, `swp:44`); otherwise (rows today: he stands) there is no "
               "escort and the step cannot be judged")


def move_prem():
    return E("move 1978 ", "wire", after="acc+2", within=4, mn=1, premise=True, quote=MOVE_PREM_Q)


def from_spawn(tag, why):
    """The player's distance from Erland's spawn, read as a `.gps` (GM off: the command asks the account's level): 'sp <tag> far' / 'near'."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the `.gps` reads the selection"), w(0.5),
            mark(tag), say(".gps", "FALLBACK, a GM read: the player's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then return 'sp %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'sp %s ' .. (d > %d and 'far' or 'near') .. ' d=' .. string.format('%%.1f', d)" % (tag, ERLAND_AT[0], ERLAND_AT[1], tag, AWAY_MIN), why),
            w(1), mark(tag + "e")]


def setup_erland(what):
    """Setup of both Erland cards: god mode, the hop to Erland, his premises (ER1, ER2), the W2 read, GM off."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_SP, "the card's Lua helpers: the monster-say record, the quest log, the dialog, the follow tick"),
            lua("return trtwatch()", "the monster-say record and the `.gps` parse are armed"),
            lua(LUA_ER, "the Erland cards' Lua: the swing state, the quest log's fail event, the follow tick that swings only in reach"),
            lua("return trterw()", "the swing state and the fail event are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % E_GUID, "FALLBACK, setup: the one hop to Erland on his spawn (no game_tele names the place; `.go creature` stands the player at him)"), w(8)]
    acts += here("pl", ERLAND_AT[0], ERLAND_AT[1], ERLAND_AT[2], 15, "the place read after the hop: the player on Erland's level, within reach")
    acts += [pick(ERLAND, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s')" % ERLAND, "Erland: alive, within 11 yd of the player, out of combat")
    acts += [mark("ni"), say(".npc info", "FALLBACK, a GM read: his flags and faction before the accept"), wait_for("chat", "npcFlags: ", 20, after="ni"), w(0.5), mark("nie")]
    acts += aiinfo_read("the selected Erland")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [here_check("pl", "same-level: the hop put the player on Erland's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge"),
           E("sp unit=ok near idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Erland is alive, within 11 yd of the player and out of combat (faction 98 is friendly to the Horde, `fac`); otherwise a worg, an earlier run's escort or "
                   "a respawn wait is there and the card cannot be judged"),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="ER1's premise: at rest Erland is a quest giver (npc flags 2, `w0510`); otherwise an earlier run's escort is not over (his respawn is 413 s) and the card cannot be judged"),
           E("Faction: 98.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="ER2's premise: at rest Erland has faction 98, the Undercity's (`w0510`, `fac`); otherwise cannot judge")]
    chk += aiinfo_checks(CLS_ERLAND, "Erland", "AggressorAI today, CreatureEventAI once R1 is applied")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", what, acts, chk, control=True)


def clear_step():
    """The Setup's second half, a control step of its own: the clear of the worg 28322 by a player's melee (its walk-in comes after the Setup's
    same-level read of the hop)."""
    chk = [E("sp unit=ok near idle", "lua", after="v1", before="v1e", mn=1, premise=True,
             quote="after the clear the player is back by Erland: he is alive, within 11 yd and out of combat (a fight of his own with the worg is over); otherwise cannot judge")]
    return Step("Clear", "Clear: Orko walks out of Erland's house, kills the worg 28322 by melee and walks back to Erland (the way of the escort cleared, no GM sweep)",
                clear_worg(), chk, control=True)


REACH = "if UnitIsDead('target') then return true end return CheckInteractDistance('target', 2) and true or false"


def legs(*legs_):
    """A walk by straight legs, each (point, why) (a walk_to is one straight line; the runner stops it at a wall)."""
    return [A({"walk_to": list(pt)}, why) for pt, why in legs_]


def clear_worg():
    """The worg 28322 cleared by the player before the accept: out of Erland's house by the south door and along points 1 and 2 of his path to the
    worg's ground, a pick of the nearest worg only within 30 yd (CheckInteractDistance 4: from there 28322 is within 13 yd at any wander and 19112
    beyond 32 yd, so a dead 28322 never sends the player to 19112), the hold walks the player into reach and only then the swing starts (once: the
    swing state, never a toggle), its kill by melee, the walk back the same way. With no worg near nothing is selected and the hold stands idle."""
    w_ = esc(WORG)
    acts = [lua("trtWG = nil return 'sp clear'", "the clear starts with no worg chosen")]
    acts += legs((DOOR_OUT, "the player walks out of Erland's house by its south door, 9 yd due south (the west wall stands between the spawn and the worgs)"),
                 (PATH_P1, "then 8 yd west to point 1 of Erland's path"),
                 (PATH_P2, "12 yd west to its point 2"),
                 (CLEAR_STAND, "and 11 yd north-west to the ground of the worg 28322, 2.4 yd from its spawn"))
    acts += [w(0.5),
             until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
                   "if not UnitIsDead('target') and CheckInteractDistance('target', 4) then trtWG = 1 end return true" % (w_, w_), every=0.5, mx=8,
                   c="the player picks the nearest Mottled Worg and takes it only within 30 yd (the worg 28322; a dead one leaves trtWG unset)"),
             lua("if trtWG then return 'sp w28322=near' end ClearTarget() return 'sp w28322=none'",
                 "no worg near (dead from an earlier run): nothing is selected, so the hold stands idle and no swing is said"), w(0.5),
             A({"melee": True}, "the player holds melee on the worg (walking in; a level 11 pulls a level 60 within 5 yd)"),
             until("if not trtWG then return true end " + REACH, every=0.5, mx=40, face=True, c="the hold walks the player in until the worg is within 11.1 yd: the first swing comes in reach, never before, at most 20 s"),
             w(1.5, "a breath for the hold's last step in"),
             until("if not trtWG then return true end if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
                   "if UnitIsDead('target') then return true end if CheckInteractDistance('target', 3) then trtswing() end return false" % (w_, w_), every=0.5, mx=60,
                   c="the player kills the worg 28322 by melee, the swing started once within 9.9 yd, at most 30 s (with no worg near, at once)"),
             A({"melee": False}, "the hold ends"), w(1)]
    acts += legs((CLEAR_STAND, "the player walks back the same way: the worg's ground first (the fight may have moved him)"),
                 (PATH_P2, "point 2 of the path"), (PATH_P1, "point 1"), (DOOR_OUT, "the door"),
                 (HOME_STAND, "and in, 9 yd due north to 1.5 yd west of Erland's spawn"))
    acts += walk_fallback("hm", HOME_STAND[0], HOME_STAND[1], FB_HOME, 3, "the walk did not bring the player back to Erland: his spawn by `.go xyz`")
    e_ = esc(ERLAND)
    acts += [until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return not UnitAffectingCombat('target')" % (e_, e_),
                   every=0.5, mx=40, c="Erland is out of combat (he may have taken the worg on himself; he goes home after it), at most 20 s"), w(0.5)]
    acts += lread("v1", "return trtunit('%s')" % ERLAND, "Erland after the clear: alive, within 11 yd of the player, out of combat")
    return acts


def accept_erland(walk):
    """ER1-ER5: the accept by Erland's own dialog (`.quest add` passes no giver, so no hook), his faction and flags at acc+1, his lines and first move by
    the clock. With `walk` the player steps out of the house by its south door at about acc+3 (the escort card's Help step follows Erland from there)."""
    acts = [lua("trtAcc = nil trtQF = nil return trtwatch()", "the monster-say record is armed afresh at the accept (and no earlier run's accept or fail clock is left)")] + pick_unit(ERLAND)
    acts += [click(E_GUID, "the player's click on Erland opens his quest dialog (a quest giver with one quest)"), w(1)]
    acts += [until("local r = trtaccept() if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'", every=1, mx=10, mk="acc",
                   c="the player presses Accept on 435 \"Escorting Erland\" (the clock trtAcc is the accept: the module's hook runs at it)"), w(0.5),
             hold_until("trtAcc", 1)]
    acts += [mark("f1"), say(".npc info", "FALLBACK, a GM read at the accept + 1 s: his faction and npc flags (GM mode stays off: the command asks the account's level)"),
             wait_for("chat", "npcFlags: ", 20, after="f1"), w(0.5), mark("f1e")]
    acts += lread("ap", "return trtAcc and 'sp accept=pressed' or 'sp accept=none'", "ER1: the accept was pressed on Erland's dialog (the flow, not the dialog's text)", wait=0.5)
    acts += lread("qa", "return trtq('%s')" % QT_ERL, "the quest log's 435 after the accept: open", wait=0.5)
    if walk:
        acts += legs((DOOR_OUT, "the player steps out of the house by its south door (9 yd due south; the west wall stands between the spawn and the road west), "
                                "so that the Help step's follow (a straight line to Erland) starts outside it, 8 yd from point 1 of his path"))
    acts += [hold_until("trtAcc", 11)]
    acts += say_read("rd", [("481", "trtAcc", -1, 3), ("482", "trtAcc", 4, 10)],
                     "ER3 / ER5: the monster-say record's 481 within 3 s of the accept and 482 from 4 to 10 s after it")
    chk = [E("sp accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="ER1: Erland's dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title text is benilla's and not read); otherwise "
                   "the accept was not played and the step cannot be judged"),
           E("sp q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="435 is in the quest log after the accept, neither complete nor failed (`w0507`, event quest, party accept); otherwise cannot judge"),
           E("Faction: 232.", "chat", after="f1", before="f1e", mn=1,
             quote="ER2: at the accept Erland takes faction 232, the escortee's, until his respawn (`sp:217`, `Creature.cpp:2215`): `.npc info` at the accept + 1 s says "
                   "\"Faction: 232.\"; D1: rows have no accept hook (R1)"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="ER1: and his npc flags go to 0, so there is no second accept while he walks (`sp:220`, `esc:513`): `.npc info` says \"npcFlags: 0.\"; D1 (R1)"),
           E("sp say481=ok", "lua", after="rd", before="rde", mn=1,
             quote="ER3: at the accept Erland says 481, \"Let's get to the others, and keep an eye open for those wolves outside...\" (`sp:216`, `bt`): the monster-say record holds it "
                   "within 3 s of the accept; D1: rows say nothing (R1)"),
           E("move 1978 ", "wire", after="acc+2", within=4, mn=1,
             quote="ER4: he walks the 27 points of `script_waypoint` 1978, the first 2.5 s after the accept (`sp:220` `Start(false, ...)`, `esc:26-46`, `esc:284-298`, `swp:44`): "
                   "his first move is on the wire from 2 to 6 s after it; D2: on rows he stands (R1)"),
           E("sp say482=ok", "lua", after="rd", before="rde", mn=1,
             quote="ER5: at point 0 (about 5.7 s after the accept) he says 482, \"Be careful, ... Those wolves like to hide among the trees.\" (`sp:156-158`, `bt`): the record holds it "
                   "from 4 to 10 s after the accept; D2 (R1)")]
    return acts, chk


def card_lost():
    S = step_marks(["Clear", "Accept", "Away", "Back"])
    setup = setup_erland("Setup: god mode, one hop to Erland, his flags and faction before the accept and his AI class read (W2, ER1, ER2)")
    acts, chk = accept_erland(False)
    s_accept = Step("Accept", "Orko accepts 435 through Erland's dialog: faction 232, npc flags 0, 481, his first move, 482 (ER1-ER5)", acts, chk, timeout=60)

    # Away: the walk 130 yd south, off the path; Erland (walking west) is out of the 100 yd by about acc+26, the check every 5 s fails the quest and he
    # disappears at once (`esc:332-349`), out of the player's sight (no `gone 1978` comes then: in the first runs the first one came 302 s after the fail). The
    # player polls the server's state, walks home and waits there for the respawn: ER17's window is counted from the fail's clock (the quest log's own event,
    # else the first FAILED reply less 6 s), so it sits in this step.
    acts = [mark("l0"), A({"walk_to": [AWAY[0], AWAY[1]]}, "ER18: the player runs 130 yd due south of Erland's spawn (about 19 s), off the path that runs west")]
    acts += walk_fallback("aw", AWAY[0], AWAY[1], FB_AWAY, 12, "the walk did not bring the player to the spot: the point by `.go xyz`, then the player again")
    acts += [mark("l"), lua("trtL = GetTime() return 'sp l clock'", "the clock of the arrival: Erland is out of the 100 yd by about 10 s before it")]
    acts += from_spawn("ad", "the premise that the player is beyond the lost check's 100 yd")
    acts += [SELF, w(0.5), mark("as"),
             until("if trtQS['%dFAILED'] then return true end SendChatMessage('.quest status %d', 'SAY') return false" % (Q_ERL, Q_ERL), every=2, mx=30, mk="fl",
                   c="FALLBACK, a GM read: ER18, `.quest status %d` every 2 s until the server holds the quest as FAILED, at most 60 s (a fight of Erland's pauses the check)" % Q_ERL),
             w(2), mark("ase"), NO_TARGET, w(0.5)]
    acts += lread("aq", "return trtq('%s')" % QT_ERL, "ER18: 435 in the quest log after the server's FAILED: failed (isComplete -1)")
    acts += gps_probe("pg") + [mark("f")]
    acts += [A({"walk_to": [HOME_STAND[0], HOME_STAND[1]]}, "the player runs 130 yd back to Erland's spawn (about 19 s) and waits there for his respawn")]
    acts += walk_fallback("bk", HOME_STAND[0], HOME_STAND[1], FB_HOME, 15, "the walk did not bring the player home: the point by `.go xyz`, then the player again")
    acts += [lua("trtF = trtQF or ((trtQS['%dFAILED'] or trtL) - 6) return 'sp f clock=' .. (trtQF and 'event' or 'read')" % Q_ERL,
                 "the clock of the fail: the quest log's own event (isComplete -1) if the client gave one, else the first FAILED reply less 6 s (the poll comes "
                 "up to about 10 s after the fail); Erland's respawn is 413 s after the fail"),
             until("return GetTime() - trtF >= 398", every=1, mx=520, mk="rw", c="ER17's window opens 398 s after the fail's clock"),
             until("return GetTime() - trtF >= 430", every=0.5, mx=(430 - 398 + 15) * 2, c="the player waits at the spawn to the window's end (the fail + 428 s) and past it")]
    chk = [move_prem(),
           E("sp ad far", "lua", after="ad", before="ade", mn=1, premise=True,
             quote="the player stands more than %d yd (2D) from Erland's spawn after the walk (%.1f yd), and Erland, who walks west, is farther still: beyond the lost check's 100 yd "
                   "(`esc:307-327`); otherwise cannot judge" % (AWAY_MIN, AWAY_D)),
           E("Quest ID: %d - [FAILED]" % Q_ERL, "chat", after="as", before="ase", mn=1,
             quote="ER18: his player is beyond 100 yd and he is out of combat, so the check (every 5 s) fails the quest and he goes home and disappears (`esc:214-243`, `esc:307-327`, "
                   "`esc:332-349`, `Player.cpp:15994-16008`): the server holds 435 as FAILED within 60 s of the arrival (`.quest status` polled every 2 s; \"[FAILED]\" is "
                   "QuestStatusToString's, `QuestDef.h:103-118`, `Commands.cpp:4276`); D6: rows never fail it (R1)"),
           E("sp q=failed", "lua", after="aq", before="aqe", mn=1,
             quote="ER18: and the quest log's isComplete is -1 for 435 (benilla's flag, read beside the server's); D6"),
           F("We made it! Thanks", "chat", after=S["Away"], before="f",
             quote="ER9's far side: the quest is failed, not credited: no 484 in the monster-say chat from the step's start to the end of the window, a `.gps` reply inside it (the probe)"),
           E("seen 1978", "wire", after="rw", within=30, mn=1,
             quote="ER17: 413 s after he disappears Erland is back at his spawn (`cre` respawn 413, spawn_flags 0: no random spread, `esc:180-195`): wire `seen 1978` from 398 to 428 s "
                   "after the fail's clock (the quest log's fail event, or the first FAILED reply less 6 s: that reply came 6 and 9 s after the disappearance in the first runs), "
                   "the player at the spawn with GM off long before; D6, the rows never leave")]
    s_away = Step("Away", "Orko runs 130 yd away from the path: 435 fails, Erland disappears; Orko walks home and Erland is back 413 s later (ER18, ER17's clock)", acts, chk, timeout=640)

    # Back: Erland as he respawned: faction 98 and a quest giver again.
    acts = pick_unit(ERLAND, every=1, mx=15)
    acts += lread("v2", "return trtunit('%s')" % ERLAND, "Erland after the respawn: alive, within 11 yd, out of combat")
    acts += [mark("f2"), say(".npc info", "FALLBACK, a GM read: his faction and npc flags after the respawn (GM mode stays off)"), wait_for("chat", "npcFlags: ", 20, after="f2"),
             w(0.5), mark("f2e")]
    acts += [lua("return trtabandon('%s')" % QT_ERL, "cleanup, not judged: the failed 435 is abandoned, so a rerun starts clean"), w(2)]
    chk = [move_prem(),
           E("Quest ID: %d - [FAILED]" % Q_ERL, "chat", after="as", before="ase", mn=1, premise=True,
             quote="ER17's premise: the quest failed in the Away step, so he disappeared at once (otherwise he never left, as on rows today, and his return cannot be judged)"),
           E("sp unit=ok", "lua", after="v2", before="v2e", mn=1, premise=True,
             quote="Erland is back and selected (the respawn of the Away step); otherwise his state cannot be read"),
           E("Faction: 98.", "chat", after="f2", before="f2e", mn=1,
             quote="ER17: back with his template's faction 98, not the escort's 232 (`esc:180-195`, `Creature.cpp:2215`, `TEMPFACTION_RESTORE_RESPAWN`)"),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1, quote="ER17: and a quest giver again (npc flags 2, the template's)")]
    s_back = Step("Back", "Erland is back at his spawn with faction 98 and his quest flag (ER17)", acts, chk, timeout=90)

    steps = finish(setup, [clear_step(), s_accept, s_away, s_back])
    assert [s.name for s in steps[1:]] == list(S)
    add("sp-erland-lost", "Escorting-Erland",
        "Silverpine Forest: Orko accepts Escorting Erland and runs 130 yd away: the escort is lost, 435 fails, Erland goes home and is back after 413 s (W2, ER1-ER5, ER17, ER18)",
        steps, 590, SETUP_WHY, TRASH_WHY_ERLAND, {}, [
            ("Measures W2, ER1-ER5, ER17, ER18 (SHEET 5: Setup (played as two control steps, Setup and Clear), Accept, Away, Back; Erland 19107, the quest 435). Lead faction: Orko, the level 60 Orc Warrior, Horde, alone, no bots, "
             "because 435 is Horde only (RequiredRaces 434) and the Deathstalkers are the Undercity's: Erland, Rane and Quinn are hostile to an Alliance lead, so Orko is the default Horde lead. "
             "God mode keeps Orko alive. FALLBACKs: the hop, god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), and a `.go xyz` to the away spot or home only if a walk "
             "is blocked. The accept by Erland's own dialog (`.quest add` passes no giver, so the hook would never run), the clear of the worg 28322 by melee before the accept, the walk away "
             "and back and the wait are a player's. Erland stands inside his house, whose west wall stops a straight walk west: the clear goes out 9 yd due south through the "
             "door and by points 1 and 2 of his path, and the melee hold walks the player into reach (11.1 yd) before the one swing start (AttackTarget() toggles the swing). The clear keeps Erland out of a fight of his own on the first 20 s of the path: a fight pauses the lost check, and the one worg that can "
             "reach his range there is 28322. The away spot is the flat road %.1f yd due south of Erland's spawn (%.1f %.1f, floor from the table), not the sheet's candidate 1530 1100, whose "
             "ground is a mountain 95 yd above the spawn (z 149.3); Erland walks west, so he is out of the 100 yd by about 26 s after the accept, about 10 s before the arrival. The Accept "
             "step holds to 11 s after the accept so that ER4's and ER5's windows end inside it. ER18 is the server's state, polled by `.quest status` every 2 s from the arrival until it "
             "says FAILED (at most 60 s: a fight of Erland's would pause the check), and the quest log beside it; the forbid of 484 runs to the `.gps` probe mark f. ER17's window is "
             "counted from the fail's clock: the quest log's own event, the moment 435 first reads failed (isComplete -1), or if the client gave none, the first FAILED reply "
             "less 6 s; from 398 to 428 s after it. The failure disappears him at once (`esc:332-349`, `DisappearAndDie`), but out of the player's sight: in the first runs the first `gone 1978` on "
             "the wire came 302 s after the fail, so it is no anchor. The walk home and the wait for the respawn are in the Away step and Back reads his state after it. KNOWN FAILS: none declared. The rows update 20261111200000 (SHEET 8.2 R1) is applied on all five worlds, so every step is expected green on both modes. RERUN: Erland is back 413 s after the loss; run sp-erland-lost and sp-erland-escort on one world one "
             "after the other (this one first), never at once (one Erland). About 10 min in all.") % (AWAY_D, AWAY[0], AWAY[1])])


def card_escort():
    S = step_marks(["Clear", "Accept", "Help", "Path", "Credit", "Rane", "Quinn", "Leave", "Turn in"])
    setup = setup_erland("Setup: god mode, one hop to Erland, his flags and faction before the accept and his AI class read (W2, ER1, ER2)")
    acts, chk = accept_erland(True)
    s_accept = Step("Accept", "Orko accepts 435 through Erland's dialog and steps out of the house: faction 232, npc flags 0, 481, his first move, 482 (ER1-ER5)", acts, chk, timeout=60)

    # Help: Orko follows Erland out along the road (the follow tick), then runs ahead by points 4 and 5 to the worg 28323, which stands 4.8 yd from point 6,
    # walks in to it while Erland is still about 31-34 yd off (beyond his own 18 yd range, within the 40 yd of his assist) and lets it pull him; he holds his
    # blows until Erland's fight line (at most 12 s), so Erland, whose player is the worg's victim, joins (CAN_ASSIST) and says it; then Orko kills it, his
    # swing started once and only in reach (the swing state: AttackTarget() toggles it). Round 2 ran to a worg 12 yd short of 19112: an object on that walk
    # stopped the player, the worg never pulled him and Erland walked on alone, met 28323 by his own range and died to it.
    w_ = esc(WORG)
    acts = [mark("a0"), lua(LUA_ESC, "the escort's follow tick with Erland's fight clock and its guarded FALLBACK (a GM `.aoedamage` only when he has fought 12 s unhelped)"),
            until("trtkt() return GetTime() - trtAcc >= %d" % RUN_AT, every=0.5, mx=(RUN_AT + 10) * 2,
                  c="the player follows Erland out along the road (FollowUnit), assisting him if anything attacks him, to %d s after the accept (Erland by point 3)" % RUN_AT),
            lua("trtFNh = trtFN trtP = nil trtWG = nil return 'sp run'", "the fight-line count and the pull clock start here; no worg chosen yet"), mark("wi")]
    acts += legs((PATH_P4, "the player runs ahead of Erland along his path: point 4"),
                 (PATH_P5, "point 5, 18.8 yd on"),
                 (FIGHT_STAND, "and 12.5 yd on toward point 6, a stand on the road 11.9 yd east of the worg 28323's spawn (beyond its 5 yd pull of a level 60 unless it wanders in)"))
    acts += [hold_until("trtAcc", PULL_AT),
             until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
                   "if not UnitIsDead('target') and CheckInteractDistance('target', 4) then trtWG = 1 end return true" % (w_, w_), every=0.5, mx=8,
                   c="the player picks the nearest Mottled Worg and takes it only alive and within 28 yd (the worg 28323, at most 22 yd off at any wander)"),
             lua("if trtWG then return 'sp w28323=near' end ClearTarget() return 'sp w28323=none'",
                 "no worg near (dead from an earlier run): nothing is selected, so the hold stands idle and no swing is said"), w(0.5)]
    acts += lread("wp", "return trtunit('%s')" % WORG, "the worg 28323: selected, alive, near or far (it wanders 10 yd)", wait=0.5)
    acts += [A({"melee": True}, "the player holds melee on the worg: he walks in to it and does not strike (the hold never attacks by itself)"),
             until("if not trtWG or UnitAffectingCombat('player') then trtP = GetTime() return true end return false", every=0.25, mx=32, mk="a",
                   c="the worg pulls the player within 5 yd (a grey level 11 against a level 60, `Creature.cpp` GetAttackDistance), at most 8 s")]
    acts += lread("pu", "local v = 'none' if UnitExists('targettarget') then if UnitIsUnit('targettarget', 'player') then v = 'player' else v = tostring(UnitName('targettarget')) end end "
                        "if not trtP then trtP = GetTime() end "
                        "if not trtWG then return 'sp pull=none wv=' .. v end if UnitAffectingCombat('player') then return 'sp pull=worg wv=' .. v end "
                        "if CheckInteractDistance('target', 3) then trtswing() return 'sp pull=attack wv=' .. v end return 'sp pull=far wv=' .. v",
                  "the worg's victim before any swing of the player's (the player, or Erland if his own range took it first); if the worg did not pull him, "
                  "the player attacks it in reach (recorded; out of reach no swing is said)", wait=0.5)
    acts += [until("return trtFN > (trtFNh or 0) or GetTime() - trtP >= 12", every=0.25, mx=56,
                   c="the player holds his blows while Erland comes: until Erland's fight line (541 / 543 / 544) is heard, at most 12 s after the pull"),
             w(1, "a breath after the line: Erland's `attack start` is before it"), mark("ah"),
             until("if not trtWG then return true end " + REACH, every=0.5, mx=40, face=True,
                   c="the hold has the player in reach of the worg (11.1 yd) before his first swing, at most 20 s (at once after a pull)"),
             w(1.5, "a breath for the hold's last step in"),
             until("if not trtWG then return true end if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end if UnitIsDead('target') then return true end "
                   "if CheckInteractDistance('target', 3) then trtswing() end return false" % (w_, w_),
                   every=0.5, mx=80, mk="wd", c="the player and Erland kill the worg by melee, the swing started once within 9.9 yd (the mark wd is its death, at most 0.5 s late), at most 40 s"),
             A({"melee": False}, "the hold ends"), w(0.5)]
    acts += lread("wk", "return (UnitIsDead('target') and 'sp worg=dead' or 'sp worg=alive')", "the worg is dead", wait=0.5)
    chk = [move_prem(),
           E("sp unit=ok", "lua", after="wp", before="wpe", mn=1, premise=True,
             quote="a Mottled Worg is selected, alive, near or far (the nearest one to the stand is the worg 28323, at most 22 yd off at any wander; 28322 is cleared and "
                   "19112 is 62 yd off); otherwise cannot judge"),
           E("wv=player", "lua", after="pu", before="pue", mn=1, premise=True,
             quote="ER7's premise: the worg's victim is the player before his first swing (Erland's own range did not take it first); otherwise the assist cannot be told "
                   "from a fight of his own and ER7 cannot be judged"),
           E("attack start by 1978 on 1766", "wire", after="wi", before="ah", mn=1,
             quote="ER7: while escorting, Erland attacks a non-friendly unit whose victim is his player, within 40 yd and in sight (CAN_ASSIST: `esc:95-134`, `esc:136-166`, "
                   "`Creature.h:1115`, `w0510`): wire `attack start by 1978 on 1766` (a Mottled Worg) from the player's run ahead to 1 s after Erland's fight line (at most "
                   "13 s after the pull), the player holding his blows; at the walk-in Erland is about 31-34 yd from the worg, beyond his own 18 yd range; D3: rows have "
                   "no assist (R1)"),
           E(FIGHT[0], "chat", any_=FIGHT[1:], anchor="attack start by 1978 on 1766", anchor_log="wire", after="wi", within=3, mn=1,
             quote="ER6: a fight's start makes him say 541, 543 or 544 (at random, `sp:195-209`, `esc:75-89`; \"Beware! A $n is upon us!\" / \"A $n attacks!\" / \"Beware! I am under attack!\"): "
                   "one of them in the chat log within 3 s of his `attack start`; D3 (R1)"),
           E("sp worg=dead", "lua", after="wk", before="wke", mn=1,
             quote="the player kills the worg (a grey level 11 against level 60): the way on is clear; Erland walks on after the fight")]
    s_help = Step("Help", "Orko follows Erland, runs ahead to the worg 28323 and lets it pull him, holding his blows: Erland joins the fight and says a fight line (ER6, ER7)",
                  acts, chk, timeout=150)

    # Path: Orko follows; each fight of Erland's within reach, he assists (the guarded FALLBACK only after 12 s of a fight). A quest-log read every 20 s: 435 is not failed.
    acts = [lua("trtFN0 = trtFN return 'sp path clock'", "the fight-line count of the step starts here")]
    secs = list(range(60, 201, 20))
    prev = 40
    for i, t in enumerate(secs, 1):
        acts += [until("trtkt() return trtsaid('484') or GetTime() - trtAcc > %d" % t, every=0.5, mx=int((t - prev + 40) * 2),
                       c="ER8: the player follows Erland (FollowUnit) and assists him in a fight, until 484 is said or %d s after the accept (the step ends at Credit's clock at 200 s)" % t)]
        acts += lread("g%d" % i, "return trtq('%s')" % QT_ERL, "ER8: 435 in the quest log: not failed (the player stays within 100 yd)", wait=0.5)
        prev = t
    acts += lread("pf", "return trtfight()", "ER6: Erland's fight lines (541 / 543 / 544) in the step", wait=0.5)
    acts += lread("pa", "return trtaoe()", "not judged: how many times the GM FALLBACK `.aoedamage` ran (0 when the player's help came in every fight)", wait=0.5)
    chk = [move_prem(),
           F("sp q=failed", "lua", after=S["Path"],
             quote="ER8: 435 does not fail on the way (the player stays within 100 yd and Erland survives the worgs and slaves): no read of 435 as failed in the quest log for the whole step"),
           E("sp fightline=yes", "lua", after="pf", before="pfe", mn=1,
             quote="ER6: at least one fight on the path (the worgs 28325 / 28324 / 19118 stand 17.2 / 12.2 / 15.7 yd from points 10 / 11 / 12, within his 18 yd range; 28323 is the Help step's and 28322 is cleared in the Setup) and the line 541 / 543 / 544 said at it (`sp:195-209`); the "
                   "per-fight count within 3 s of each `attack start` is the Help step's; D3 (R1)")]
    s_path = Step("Path", "Orko follows Erland west along the road, assisting him in his fights (ER6, ER8)", acts, chk, timeout=330)

    # Credit: 484 at point 13, 435 complete.
    acts = [lua("trtH = trtSay['484'] or GetTime() return 'sp h clock'", "the clock of the credit: the hearing of 484 (or now, if it never came)"), mark("h"),
            until("trtkt() return GetTime() - trtH >= 3.2", every=0.5, mx=30, c="the player follows Erland to 3.2 s after 484")]
    acts += status_read("hq", Q_ERL, "ER9: the quest as the server holds it at 484 + 3 (COMPLETE)")
    acts += lread("hq2", "return trtq('%s')" % QT_ERL, "ER9: 435 in the quest log: complete (isComplete 1)", wait=0.5)
    acts += say_read("cr", [("484", "trtAcc", 60, 200)], "ER9: the monster-say record's 484 from 60 to 200 s after the accept")
    chk = [move_prem(),
           E("sp say484=ok", "lua", after="cr", before="cre", mn=1,
             quote="ER9: at point 13 (2 s wait) Erland says 484, \"We made it! Thanks, $n. I couldn't have gotten here without you.\" (`sp:159-162`, `bt`): the record holds it from 60 to 200 s "
                   "after the accept (180 yd of path at about 2.5 yd/s from about 2.5 s after it, with the fights); D4: rows never say it (R1)"),
           E("Quest ID: %d - [COMPLETE]" % Q_ERL, "chat", after="hq", before="hqe", mn=1,
             quote="ER9: and he credits 435 to the player at reward distance (`sp:161`, `GroupEventHappens`, `Player.cpp:15977-15992`): the server holds it as COMPLETE 3 s after 484 "
                   "(`.quest status`); D4: on rows nothing completes an event quest (R1)"),
           E("sp q=complete", "lua", after="hq2", before="hq2e", mn=1,
             quote="ER9: and the quest log's isComplete is 1 beside the server's read; D4")]
    s_credit = Step("Credit", "Erland thanks Orko at point 13 and 435 is complete (ER9)", acts, chk, timeout=90)

    prem484 = E("sp say484=ok", "lua", after="cr", before="cre", mn=1, premise=True,
                quote="ER9's premise: Erland said 484 (the Credit step's read); otherwise the scene did not start and the step cannot be judged")

    # Rane: 534 by Rane, 535 and 536 by Erland.
    acts = [until("trtkt() return trtsaid('534') or GetTime() - trtH > 30", every=0.5, mx=100, mk="r",
                  c="ER10: the player follows Erland to Rane (points 14-16) until Rane's 534 is heard, at most 30 s after 484"),
            lua("trtR = trtSay['534'] or GetTime() return 'sp r clock'", "the clock of Rane's line"),
            until("trtkt() return GetTime() - trtR >= 15", every=0.5, mx=60, c="the player follows to 15 s after Rane's line")]
    acts += say_read("rs", [("534", "trtH", 10, 30), ("535", "trtR", 3, 9), ("536", "trtR", 8, 14)], "ER10-ER12: the record's 534 from 10 to 30 s after 484, 535 from 3 to 9 s and 536 from 8 to 14 s after 534")
    acts += lread("rk", "return 'sp spk534=' .. tostring(trtSpk['534'])", "ER10: the speaker of 534", wait=0.5)
    chk = [move_prem(), prem484,
           E("sp say534=ok", "lua", after="rs", before="rse", mn=1,
             quote="ER10: at point 14 Rane says 534 to Erland, \"It's good to see you again, Erland.  What is your report?\" (a female text, `sp:128-145`, `sp:163-166`, `bt`): the record holds it "
                   "from 10 to 30 s after 484; D5: rows have no scene (R1)"),
           E("spk534=Rane", "lua", any_=["Yorick"], after="rk", before="rke", mn=1,
             quote="ER10: and its speaker is Rane Yorick (the record's sender name, benilla's CHAT_MSG arg2: any of her name's words, the exact string is a lab point); D5"),
           E("sp say535=ok", "lua", after="rs", before="rse", mn=1,
             quote="ER11: at point 15 Erland says 535, \"Masses of wolves are to the east, ...\" (`sp:167-169`): the record holds it from 3 to 9 s after 534; D5"),
           E("sp say536=ok", "lua", after="rs", before="rse", mn=1,
             quote="ER12: at point 16 he says 536, \"If I am excused, then I'd like to check on Quinn...\" (`sp:170-172`): from 8 to 14 s after 534; D5")]
    s_rane = Step("Rane", "Rane greets Erland and he reports and excuses himself (ER10-ER12)", acts, chk, timeout=130)

    # Quinn: 537, Quinn's reply, 538.
    acts = [until("trtkt() return trtsaid('537') or GetTime() - trtR > 50", every=0.5, mx=130, mk="q",
                  c="ER13: the player follows Erland up the stairs until 537 is heard, at most 50 s after Rane's line"),
            lua("trtQ = trtSay['537'] or GetTime() return 'sp q clock'", "the clock of 537"),
            until("trtkt() return trtsaid('538') or GetTime() - trtQ > 14", every=0.5, mx=50, mk="b",
                  c="ER14 / ER15: the player follows to Erland's 538 (the mark b), at most 14 s after 537"),
            lua("trtB = trtSay['538'] or GetTime() return 'sp b clock'", "the clock of 538")]
    acts += say_read("qs", [("537", "trtR", 25, 50), ("538", "trtQ", 8, 14)], "ER13 / ER15: the record's 537 from 25 to 50 s after 534 and 538 from 8 to 14 s after 537")
    acts += lread("qb", "return trtbyat('%s', trtQ, 3, 9)" % QUINN, "ER14: Quinn Yorick's first line from 3 to 9 s after 537 (the speaker judged, the text recorded)", wait=0.5)
    chk = [move_prem(), prem484,
           E("sp say537=ok", "lua", after="qs", before="qse", mn=1,
             quote="ER13: at point 24, upstairs by Quinn, Erland says 537, \"Hello, Quinn. How are you faring?\" (`sp:173-175`, `swp:44`): the record holds it from 25 to 50 s after 534; D5"),
           E("sp by %s=ok" % QUINN, "lua", after="qb", before="qbe", mn=1,
             quote="ER14: at point 25 Quinn says 539 to him, in Gutterspeak (`sp:176-179`, `bt` language 33): a monster-say by Quinn Yorick from 3 to 9 s after 537 (the speaker judged; "
                   "the text, garbled or not for an Orc, is a lab point); D5"),
           E("sp say538=ok", "lua", after="qs", before="qse", mn=1,
             quote="ER15: at point 26 he says 538, \"Try to take better care of yourself, Quinn. You were lucky this time.\" (`sp:180-182`): from 8 to 14 s after 537; D5")]
    s_quinn = Step("Quinn", "Orko follows Erland up the stairs: he greets Quinn, Quinn answers, Erland says goodbye (ER13-ER15)", acts, chk, timeout=200)

    # Leave: Orko stands still (no follow); the path ends 30 s after point 26's wait starts.
    acts = [hold_until("trtB", 41)]
    chk = [move_prem(), prem484,
           E("gone 1978", "wire", after=S["Leave"] + "+23", within=15, mn=1,
             quote="ER16: after point 26's 30 s wait the path ends: his quest giver flag comes back and he disappears (`esc:252-283`, `Creature.cpp:3435-3447`): wire `gone 1978` from 26 to 40 s "
                   "after 538 (counted from the Leave step's own mark: the Quinn step ends about 2.5 s after 538, so from 23 s to 38 s after the step's start), GM off since the Setup; D5: on rows he never leaves (R1)")]
    s_leave = Step("Leave", "Orko stands beside Quinn: Erland disappears 30 s after his last line (ER16)", acts, chk, timeout=90)

    # Turn in: Rane ends 435. The player walks down from Quinn by Erland's own points in reverse (a straight line to Rane runs into the upper floor's walls).
    # Rane is a quest giver only (npc flags 2): with no quest of hers that the player can take or turn in (435 failed or never complete) the client has no
    # service on her and a click does nothing, so a guarded GM FALLBACK completes 435 first then; the step's premises keep it cannot-judge.
    acts = walk_fallback("rf", UPSTAIRS[0], UPSTAIRS[1], FB_UP, 12,
                         "the player is not upstairs by Quinn (the follow did not bring him, or a rows world where Erland never walked): point 24 by `.go xyz`", zmin=56)
    acts += legs(*zip(STAIRS_DOWN + [(RANE_AT[0] + 2.5, RANE_AT[1])],
                      ["Q2: the player walks down from Quinn by Erland's points in reverse: point 23 on the upper floor", "point 22", "point 21, the stairs' head",
                       "down the stairs to point 20", "point 19 on the ground floor", "point 18", "out of the door to point 17",
                       "and to Rane Yorick's stand point, 2.5 yd east of her"]))
    acts += walk_fallback("rg", RANE_AT[0] + 2.5, RANE_AT[1], FB_RANE, 10, "the walk did not bring the player to Rane: her stand point by `.go xyz`")
    acts += lread("tc", "local r = trtq('%s') if r == 'sp q=complete' then return 'sp turnin=ready' end TargetUnit('player') "
                        "SendChatMessage('.quest complete %d', 'SAY') return 'sp turnin=forced ' .. r" % (QT_ERL, Q_ERL),
                  "FALLBACK, a GM act only when 435 is not complete in the quest log (recorded): `.quest complete` on the player, so Rane has a service to click "
                  "and the run goes on; such a turn-in is not judged (the premises)", wait=2)
    acts += pick_unit(RANE)
    acts += [click(RANE_GUID, "the player's click on Rane opens her quest dialog (435 is complete and she is its ender, `w0507b`)"), w(1),
             lua("trtN0 = trtcount(3455) return 'sp items0=' .. trtN0", "Q2: the reward item 3455 is not in the bags yet"), w(0.5),
             until("local r = trtturnin() if r == 'reward' then trtR2 = GetTime() end return r == 'reward'", every=2, mx=14, mk="t",
                   c="the player works the quest dialog of 435 to the reward and takes it (the quest has one reward item)"), w(2.5)]
    acts += lread("tq", "return trtq('%s') .. ' item3455=' .. trtcount(3455)" % QT_ERL, "Q2: 435 is gone from the quest log and the bags hold 3455 (a bag scan)", wait=0.5)
    acts += status_read("ts", Q_ERL, "Q2: the quest as the server holds it after the turn-in (rewarded)")
    chk = [move_prem(),
           E("Quest ID: %d - [COMPLETE]" % Q_ERL, "chat", after="hq", before="hqe", mn=1, premise=True,
             quote="ER9's premise: the server held 435 as COMPLETE before the turn-in (the Credit step's `.quest status`); otherwise (rows today) the turn-in cannot be judged"),
           E("sp turnin=ready", "lua", after="tc", before="tce", mn=1, premise=True,
             quote="Q2's premise: 435 reads complete in the quest log when the player reaches Rane (the escort's credit, not the GM FALLBACK); otherwise the turn-in cannot be judged"),
           E("sp q=absent", "lua", after="tq", before="tqe", mn=1,
             quote="Q2: the turn-in at Rane takes 435 out of the quest log (`w0507b:597`; the core's reward, Undercity +100, 880 XP): equal on both once ER9 holds"),
           E("item3455=1", "lua", after="tq", before="tqe", mn=1,
             quote="Q2: and the reward item 3455 is in the bags, one (a bag scan: benilla's 1.12 API has no GetItemCount)"),
           E("Rewarded: Yes", "chat", after="ts", before="tse", mn=1,
             quote="Q2: and the server holds 435 as rewarded (`.quest status` \"Rewarded: Yes\", `Commands.cpp:4276`)")]
    s_turn = Step("Turn in", "Orko walks down from Quinn and turns 435 in at Rane Yorick (Q2)", acts, chk, timeout=150)

    steps = finish(setup, [clear_step(), s_accept, s_help, s_path, s_credit, s_rane, s_quinn, s_leave, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("sp-erland-escort", "Escorting-Erland",
        "Silverpine Forest: Orko escorts Erland west and up to Quinn: the fights, 484 and the credit, Rane's and Quinn's scene, Erland gone, the turn-in at Rane (W2, ER1-ER16, Q2)",
        steps, 520, SETUP_WHY, TRASH_WHY_ERLAND, {}, [
            "Measures W2, ER1-ER16, Q2 (SHEET 5: Setup (played as two control steps, Setup and Clear), Accept, Help, Path, Credit, Rane, Quinn, Leave, Turn in; Erland 19107, the worgs 28322 and 28323, Rane 19109, Quinn 17744, the quest 435). "
            "Lead faction: Orko, the level 60 Orc Warrior, Horde, alone, no bots, because 435 is Horde only (RequiredRaces 434) and the Deathstalkers are the Undercity's; Erland, Rane "
            "and Quinn are hostile to an Alliance lead, so Orko is the default Horde lead. God mode keeps Orko alive. FALLBACKs: the hop, god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`, "
            "`.quest status`), a `.go xyz` to Erland, to point 24 upstairs by Quinn or to Rane's stand point only if a walk is blocked or the player is not upstairs by Quinn, and a "
            "`.quest complete` before the turn-in only if 435 is not complete in the quest log by then (Rane is a quest giver only: with nothing of hers to take or turn in, the "
            "client has no service on her and a click stops the run), a turn-in its premise leaves cannot-judge. Erland stands inside his house, whose west wall stops a straight "
            "walk west: every walk out goes 9 yd due south through the door, then by points 1 and 2 of his path, and the walk down from Quinn takes his points 23 to 17 in reverse. "
            "In every fight the melee hold walks the player into reach (11.1 yd) before the first swing, and the swing is started once (the client's swing state: AttackTarget() "
            "toggles it), never out of reach. The accept by Erland's own dialog, the clear of "
            "the worg 28322 before the accept, the follow, the run ahead to the worg 28323, its pull and kill, the assists, the waits and the turn-in are a player's. The clear is the way "
            "ER7 can be told from a fight of Erland's own: 28322 (wander 10, 11.6 yd from point 2) would reach his 18 yd range by points 1 to 3, and with a victim of his own he only adds "
            "threat to the player's (`esc:122-131`). At the accept the player steps out of the house by its south door (the Accept step holds to 11 s after the accept so that "
            "ER4's and ER5's windows end inside it); in Help he follows Erland to " + str(RUN_AT) + " s after the accept (by point 3), runs ahead by points 4 and 5 to a stand on "
            "the road 11.9 yd east of the worg 28323 (4.8 yd from point 6; in round 2 Erland took it by his own 18 yd range at about 36 s after the accept), and at " + str(PULL_AT) + " s, "
            "with Erland still about 31-34 yd from it, walks in and lets it pull him; he holds his blows until Erland's fight line (at most 12 s) so that Erland's assist (his "
            "player the worg's victim, within 40 yd) lands before a level 60's swing kills a 260 hp worg; the worg's victim is read before any swing (ER7's premise). Round 2 ran "
            "to a point 12 yd short of the worg 19112 instead: an object on that walk stopped the player 7 yd short, the worg never pulled him, and Erland walked on alone, met "
            "28323 by his own range and died to it on both modes; his death failed 435 (`esc:168-178`; rows: the map event's dead-or-lost condition). "
            "Every line is read in a clock window: the "
            "record (`trtwatch`) holds the first hearing of each text, the windows are counted from the accept (trtAcc), from 484 (h), 534 (r), 537 (q) and 538 (b), and the `until`s that wait "
            "for a line have a clock end, so on a rows world the card runs to its end (about 6 min of waiting) and every later step reads as cannot judge by its premise. ER6 is read per fight in "
            "Help (a line within 3 s of Erland's `attack start`) and as at least one line in Path (the per-fight count there would need one anchor per fight). The Path step ends at 484 or at "
            "200 s after the accept; ER9's window is from 60 to 200 s. ER14 is judged on the speaker (Quinn Yorick), not on the text. The follow tick assists Erland's victim within 10 yd of the player "
            "(AssistUnit, the swing started in reach), keeps the victim while it lives in reach and then picks Erland again; from the Help step on, a guarded FALLBACK sends `.aoedamage 5000 20` (valid attack targets only, never "
            "Erland) when Erland has fought 12 s unhelped, at most every 3 s, counted and read at the end of Path (not judged); nothing else clears anything. The premise of every later step guards a stalled path, not a won fight. KNOWN FAILS: none declared. The rows update 20261111200000 (SHEET 8.2 R1) is applied on all five worlds, so every step is expected green on both modes. "
            "RERUN: Erland is gone for 413 s after the scene (and after a lost escort); run this card after sp-erland-lost, never at once. About 9 min in all."])


# ================================================================ sp-astor (AS1-AS7)
def meet(why):
    """The player at Astor's live spot, close enough to click him: a hop by `.go creature` (GM on for it only, Astor out of combat), GM off, then the
    melee hold walks in (his patrol takes him on while the hop loads)."""
    acts = [say(".gm on", "FALLBACK: the hop to Astor's live spot (%s); never in a fight: a GM makes him evade" % why), w(1),
            say(".go creature %d" % A_GUID, "FALLBACK: `.go creature` follows his live spot on the road patrol (`mov`)"), w(4)]
    a_ = esc(ASTOR)
    acts += list(GM_OFF) + pick_unit(ASTOR, every=0.5, mx=16)
    acts += [A({"melee": True}, "the player holds melee on Astor, which here only walks him in (a hello within reach pauses the patrol, `NPCHandler.cpp:386-405`)"),
             until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return CheckInteractDistance('target', 3) and true or false" % (a_, a_),
                   every=0.25, mx=160, c="the player runs after Astor (about 8 s of the hop's waits put him up to 20 yd ahead) until he is within 10 yd (CheckInteractDistance 3), at most 40 s"),
             w(2.5), click(A_GUID, "the player's click on Astor opens his gossip (the hold has walked him in from 10 yd to melee reach, inside the click's 5.6 yd)"), w(1),
             A({"melee": False}, "the hold ends")]
    return acts


def setup_astor():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_SP, "the card's Lua helpers: the gossip read, the quest log, the bag count"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".additem 5140 1", "FALLBACK, setup: one Flash Powder, Vanish's reagent (a rogue buys it at a vendor; without it the cast fails)"), w(1),
            lua("TargetUnit('player') return 'self'", "the GM command names the player himself"), w(0.5),
            say(".cooldown", "FALLBACK, setup: the player's cooldowns cleared, so a rerun inside Vanish's 5 min cooldown plays Vanish too"), w(1), NO_TARGET, w(0.5),
            say(".go creature %d" % A_GUID, "FALLBACK, setup: the one hop to Astor on his road patrol (`.go creature` follows his live spot; no game_tele names the place)"), w(8)]
    acts += [pick(ASTOR, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s')" % ASTOR, "Astor: alive and out of combat, near or far (his patrol may have taken him on during the hop's wait)")
    acts += [mark("ni"), say(".npc info", "FALLBACK, a GM read: his faction before the dialogs"), wait_for("chat", "Faction: ", 20, after="ni"), w(0.5), mark("nie")]
    acts += aiinfo_read("the selected Astor")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("sp unit=ok near idle", "lua", any_=["sp unit=ok far idle"], after="v0", before="v0e", mn=1, premise=True,
             quote="Astor Hadren is alive and out of combat after the hop, within 11 yd of the player or farther (`.go creature` follows his live spot and he walks on); GM mode is on, "
                   "so nothing pulls him; otherwise an earlier run's fight or a corpse is there and the card cannot be judged"),
           E("Faction: 68.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="AS5's premise: at rest Astor has faction 68, the Undercity's (`w0510`, `fac`); otherwise an earlier run's turn is not over and the card cannot be judged")]
    chk += aiinfo_checks(CLS_ASTOR, "Astor", "AggressorAI on both worlds: R1 gives him no script")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Setup: god mode, one hop to Astor Hadren on his patrol, his faction and AI class read (W2, AS5's premise)", acts, chk, control=True)


def card_astor():
    S = step_marks(["Quest", "Talk", "Turn", "Vanish", "Kill"])
    setup = setup_astor()

    # Quest: his hello without 1886 (AS1), then 1886 by GM.
    acts = meet("the hello without 1886")
    acts += lread("g0", "return trtgossip('g0')", "AS1: Astor's hello without 1886: the option count and the text (benilla's frame, unverified)", wait=1)
    acts += [lua("CloseGossip() return 'sp closed'", "the player closes the dialog"), w(0.5), SELF, w(0.5),
             say(".quest add %d" % Q_DS, "FALLBACK, setup: 1886 by GM (the giver Mennet Carkad is in the Undercity after 1885; no hook hangs on its accept)"), w(1.5)]
    acts += status_read("qv", Q_DS, "AS2's premise: the quest as the server holds it (INCOMPLETE)")
    acts += lread("qa", "return trtq('%s')" % QT_DS, "the quest log's 1886 after the add: open", wait=0.5)
    chk = [E("sp g0 options=0", "lua", after="g0", before="g0e", mn=1,
             quote="AS1: Astor's hello without 1886 shows no option (`sp:63-71`: the option only while 1886 is incomplete; rows: the default greeting, no option, `Player.cpp:14406-14414`): the open "
                   "gossip frame holds no option (a closed frame reads \"closed\", not \"options=0\")"),
           E("What do you want", "lua", any_=["running late"], after="g0", before="g0e", mn=1,
             quote="AS1: and the text is npc text 623, \"What do you want, $c? I'm running late, and my employer doesn't look kindly on tardiness.\" (`sp:68`, `npct`, broadcast 2588): "
                   "the frame's text begins with it (benilla's frame, unverified until a first run records it); D8: rows show the default greeting (R1)"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_DS, "chat", after="qv", before="qve", mn=1, premise=True,
             quote="the server holds 1886 as INCOMPLETE after the GM's add (`.quest status`, `Commands.cpp:4276`; the string is a lab point): the premise of the dialogs; otherwise cannot judge"),
           E("sp q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="1886 is in the quest log, neither complete nor failed; otherwise cannot judge")]
    s_quest = Step("Quest", "Rogo opens Astor's hello without 1886 (no option), then takes 1886 by GM (AS1)", acts, chk, timeout=100)

    # Talk: the hello with 1886 (AS2), the first option (AS3).
    acts = meet("the hello with 1886")
    acts += lread("g1", "return trtgossip('g1')", "AS2: Astor's hello with 1886 incomplete: the option count and the option (unverified text)", wait=1)
    acts += [lua("SelectGossipOption(1) return 'sp opt1'", "the player picks the first option"), w(1.5)]
    acts += lread("g2", "return trtgossip('g2')", "AS3: after the first option: the option count and the text (unverified)", wait=1)
    chk = [E("sp g1 options=1", "lua", after="g1", before="g1e", mn=1,
             quote="AS2: with 1886 incomplete the hello shows one option (`sp:65-68`, \"You're Astor Hadren, right?\"); D8: rows show none (R1)"),
           E("Astor Hadren, right", "lua", after="g1", before="g1e", mn=1,
             quote="AS2: and it reads \"You're Astor Hadren, right?\" (broadcast 2589; benilla's frame, unverified until a first run records it); D8"),
           E("sp g2 options=1", "lua", after="g2", before="g2e", mn=1,
             quote="AS3: the first option answers with npc text 624 and the second option, \"You've got something I need, Astor. And I'll be taking it now.\" (`sp:77-80`, `npct`): one "
                   "option is shown; D8 (R1)"),
           E("Yes, I am", "lua", any_=["What's it to you"], after="g2", before="g2e", mn=1,
             quote="AS3: and the text is 624, \"Yes, I am. What's it to you?\" (broadcast 2590; unverified until a first run records it); D8")]
    s_talk = Step("Talk", "Rogo asks Astor's two questions: the option appears and answers (AS2, AS3)", acts, chk, timeout=80)

    prem_opt = E("sp g2 options=1", "lua", after="g2", before="g2e", mn=1, premise=True,
                 quote="AS3's premise: the second option was shown (the Talk step's read); otherwise (rows today) the turn cannot be played and the step cannot be judged")

    # Turn: the second option; Astor takes faction 21 and attacks.
    acts = [lua("trtT = GetTime() return 'sp t clock'", "the clock of the turn"), mark("t"),
            lua("SelectGossipOption(1) return 'sp opt2'", "the player picks the second option"), w(1.5)]
    acts += lread("gf", "return 'sp gf=' .. ((GossipFrame and GossipFrame:IsVisible()) and 'open' or 'hidden') .. ' can=' .. (UnitCanAttack('player', 'target') and 1 or 0)",
                  "AS4: the dialog is closed and Astor is attackable by the player (the selection is still Astor; no `.gm on` in a fight: it would make him evade)", wait=0.5)
    chk = [prem_opt,
           E("sp gf=hidden", "lua", after="gf", before="gfe", mn=1,
             quote="AS4: the second option closes the dialog (`sp:81-85`, `CLOSE_GOSSIP_MENU`); D9: rows have no option (R1)"),
           E("can=1", "lua", after="gf", before="gfe", mn=1,
             quote="AS4: and Astor takes faction 21, hostile to every player (`sp:83`, `fac`): the player can attack him; D9"),
           E("attack start by 6497 on ", "wire", after="t", within=3, mn=1,
             quote="AS4: and he attacks the player (`sp:84`, `AttackStart(pPlayer)`): wire `attack start by 6497 on ` within 3 s of the pick; god mode keeps Rogo alive, who does not strike; D9")]
    s_turn = Step("Turn", "Rogo picks the second option: Astor turns hostile and attacks (AS4)", acts, chk, timeout=60)

    # Vanish: Rogo drops out of the fight; Astor evades and is friendly again.
    acts = [hold_until("trtT", 4), mark("v"), lua("CastSpellByName('Vanish') return 'sp vanish cast'", "AS5: the player casts Vanish at 4 s after the turn (the rogue's own way to make Astor lose his target)"),
            w(6)] + pick_unit(ASTOR, every=0.5, mx=12)
    acts += lread("vn", "if UnitAffectingCombat('target') then SendChatMessage('.gm on', 'SAY') return 'sp vanish=fallback' end return 'sp vanish=ok'",
                  "AS5: if Vanish did not drop Astor from the fight (recorded), the GM FALLBACK: `.gm on` (a GM cannot be attacked, so he evades)", wait=2)
    acts += [mark("f3"), say(".npc info", "FALLBACK, a GM read at 10 s after Vanish: his faction after the evade"), wait_for("chat", "Faction: ", 20, after="f3"), w(0.5), mark("f3e")]
    acts += list(GM_OFF) + [w(1)] + gps_probe("pg") + [mark("vz")]
    chk = [prem_opt,
           E("attack stop by 6497", "wire", after="v", within=8, mn=1,
             quote="AS5: an evade (the player out of reach) resets him to faction 68 (`sp:47-50`, `ScriptedAI.cpp:88-106`): the evade stops his swing, wire `attack stop by 6497` "
                   "(the runner's SMSG_ATTACKSTOP line, `attack stop by <attacker> on <victim>`) within 8 s of Vanish; D9: rows have no turn (R1)"),
           E("Faction: 68.", "chat", after="f3", before="f3e", mn=1,
             quote="AS5: and `.npc info` at 10 s after Vanish says \"Faction: 68.\": the evade put his faction back; D9"),
           F("attack start by 6497", "wire", after="v+2", before="vz",
             quote="AS5: and he does not attack again: no new `attack start by 6497` from 2 s after Vanish to the end of the window, a `.gps` reply inside it (the probe); D9")]
    s_vanish = Step("Vanish", "Rogo vanishes: Astor evades and his faction is 68 again (AS5)", acts, chk, timeout=90)

    # Kill: the whole chain again, then the kill, the loot, the quest.
    acts = pick_unit(ASTOR, every=0.5, mx=12)
    acts += [until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return not UnitAffectingCombat('target')" % (ASTOR, ASTOR),
                   every=1, mx=40, c="the player waits for Astor to be at rest again (the evade is over)")]
    acts += meet("the kill")
    acts += lread("g3", "return trtgossip('g3')", "AS2 again: the hello with 1886 still incomplete (the option count)", wait=0.5)
    acts += [lua("SelectGossipOption(1) return 'sp opt1'", "the player picks the first option"), w(1.5)]
    acts += lread("g4", "return trtgossip('g4')", "AS3 again: after the first option (the option count)", wait=0.5)
    acts += [mark("t2"), lua("SelectGossipOption(1) return 'sp opt2'", "the player picks the second option"), w(1.5)]
    acts += [A({"melee": True}, "the player holds melee on Astor (turned to him, walking in)"),
             until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end if UnitIsDead('target') then return true end AttackTarget() return false" % (ASTOR, ASTOR),
                   every=0.5, mx=60, mk="k", c="the player kills Astor by melee (the mark k is his death, at most 0.5 s late)"),
             A({"melee": False}, "the hold ends"), w(3)]
    acts += [mark("f4"), say(".npc info", "FALLBACK, a GM read on the corpse at 3 s after the kill: his faction"), wait_for("chat", "Faction: ", 20, after="f4"), w(0.5), mark("f4e")]
    acts += [lua(AUTO_LOOT % ("1", "on"), "the player's auto-loot"), w(0.5), click(A_GUID, "the player's click on the corpse loots it"), w(3)]
    acts += lread("bg", "return 'sp item7231=' .. trtcount(7231) .. ' end'", "AS6: the bag scan's count of 7231 (a count of 1 is never read as 10)", wait=1)
    acts += [lua(AUTO_LOOT % ("0", "off"), "auto-loot off again")]
    acts += status_read("ks", Q_DS, "AS6: the quest as the server holds it after the loot (COMPLETE)")
    acts += lread("kq", "return trtq('%s')" % QT_DS, "AS6: 1886 in the quest log: complete (isComplete 1)", wait=0.5)
    acts += [lua("return trtabandon('%s')" % QT_DS, "cleanup, not judged: 1886 is abandoned, so a rerun starts clean"), w(2)]
    chk = [prem_opt,
           E("sp unit=ok near idle", "lua", any_=["sp unit=ok far idle"], after="v0", before="v0e", mn=1, premise=True,
             quote="the Setup's premise (Astor at rest), standing for the step: the kill needs a fresh Astor, out of combat"),
           E("sp g3 options=1", "lua", after="g3", before="g3e", mn=1,
             quote="AS2 again: with 1886 still incomplete the hello shows the option again (`sp:65-68`); D8 (R1)"),
           E("sp g4 options=1", "lua", after="g4", before="g4e", mn=1, premise=True,
             quote="AS3 again: the first option shows the second one; otherwise the turn cannot be played"),
           E("attack start by 6497 on ", "wire", after="t2", within=3, mn=1,
             quote="AS4 again: the second option turns him and he attacks the player (`sp:81-85`); D9 (R1)"),
           E("hp- 6497 0/", "wire", after="t2", before="f4", mn=1, premise=True,
             quote="AS6's premise: Astor died to the player's blows (his death line on the wire); otherwise there is no corpse to loot"),
           E("Faction: 68.", "chat", after="f4", before="f4e", mn=1,
             quote="AS7: his death puts faction 68 back, on the corpse (`sp:52-55`, `JustDied`): `.npc info` at 3 s after the kill says \"Faction: 68.\"; D9: rows restore it at combat stop (R1)"),
           E("item7231=1 ", "lua", after="bg", before="bge", mn=1,
             quote="AS6: his death drops 7231, Astor's Letter of Introduction, for the player who needs it (`w0511l`, a quest drop at -100): the bags hold one; D9: on rows no holder of 1886 can attack him (R1)"),
           E("Quest ID: %d - [COMPLETE]" % Q_DS, "chat", after="ks", before="kse", mn=1,
             quote="AS6: and the letter completes 1886 (`w0507`, needs 7231 x1): the server holds it as COMPLETE (`.quest status`); D9"),
           E("sp q=complete", "lua", after="kq", before="kqe", mn=1, quote="AS6: and the quest log's isComplete is 1 beside the server's read; D9")]
    s_kill = Step("Kill", "Rogo takes the chain again, kills Astor and loots the letter: 1886 is complete, his faction on the corpse is 68 (AS2-AS4 again, AS6, AS7)", acts, chk, timeout=200)

    steps = finish(setup, [s_quest, s_talk, s_turn, s_vanish, s_kill])
    assert [s.name for s in steps[1:]] == list(S)
    add("sp-astor", "The-Deathstalkers",
        "Silverpine Forest: Rogo talks to Astor Hadren with 1886: the options, the turn, Vanish and the evade, the kill, the letter (W2, AS1-AS7)",
        steps, 200, SETUP_WHY, TRASH_WHY_ASTOR, {}, [
            "Measures W2, AS1-AS7 (SHEET 5: Setup, Quest, Talk, Turn, Vanish, Kill; Astor 44738, the quest 1886, the item 7231). Lead faction: Rogo, the level 60 Orc Rogue, Horde, alone, "
            "no bots, because 1886 is a Horde rogue quest (RequiredRaces 434, RequiredClasses 8; Orko is a warrior and cannot hold it) and his Vanish is the played way to make Astor evade "
            "(AS5). God mode keeps Rogo alive. FALLBACKs: the hops (Astor patrols a road 39 points long, so `.go creature 44738` follows his live spot and the player hops again before each "
            "dialog, with GM off and a melee hold that runs him in to 10 yd and then to melee reach before the click: a click out of the 5.6 yd stops the run), god mode, one Flash Powder "
            "(`.additem 5140 1`, Vanish's reagent) and `.cooldown` (Vanish's 5 min), `.quest add 1886` (the giver is in the Undercity after 1885, no hook hangs on its accept), the reads (`.npc info`, "
            "`.npc aiinfo`, `.quest status`, `.gps`), and `.gm on` only if Vanish does not drop him (recorded). The dialogs, the picks of the options, Vanish, the kill and the loot are a player's. "
            "AS1's read is in the Quest step, not in the Setup as the sheet has it: a control step cannot carry an `expect_fail`, and the default greeting of a rows world differs in its text. The judged "
            "reads are the option counts; the option and gossip texts are tolerant substrings (benilla's frames, unverified until a first run records them). Astor's evade is read as the "
            "wire's `attack stop by 6497` within 8 s of Vanish. KNOWN FAILS: none declared. The rows update 20261111200000 (SHEET 8.2 R1) is applied on all five worlds, so every step is expected green on both modes. RERUN: Astor respawns 300 s after his death; the Setup's premise (alive, out of combat, faction 68) reads a world that still waits as cannot judge. About 3 min."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Silverpine-Forest/sp_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Silverpine-Forest/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the quest dialogs, the follow, the fights, the walks, the gossip, Vanish, the kill and the loot; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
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
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-silverpine-forest"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sp"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Silverpine Forest"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-silverpine-forest/",')
    L.append("]")
    L.append('dungeon = "Silverpine Forest"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-silverpine-forest/", "rows:20261111200000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % c.lead)
    L.append("group = false")
    L.append("")
    L.append("[setup]")
    L.append("quests_absent = [%d]" % c.quest)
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, quest, lead, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash, self.quest, self.lead = "n/a", quest, lead
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
    quest = Q_DS if cid == "sp-astor" else Q_ERL
    lead = "Rogo" if cid == "sp-astor" else "Orko"
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, quest, lead, timeout))


def main():
    card_lost()
    card_escort()
    card_astor()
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
