import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Loch-Modan/lm_cards.py"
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




# ==== Loch Modan pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "lm_floor.tsv"), "test-cases/Loch-Modan/lm_cards.py", check=CHECK_ONLY)

LEAD = "One"
MIRAN, SAEAN, HULDAR, JERN, IRONBAND = "Miran", "Saean", "Huldar", "Jern Hornhelm", "Prospector Ironband"
AMBUSHER, RAIDER = "Dark Iron Ambusher", "Dark Iron Raider"
MIRAN_E, SAEAN_E, AMB_E, RAID_E = 1379, 1380, 1981, 2149
MIRAN_G, HULDAR_G, JERN_G, IRON_G = 8975, 8279, 8746, 8199
Q_EXC, QT_EXC = 273, "Resupplying the Excavation"
Q_SHIP, QT_SHIP = 309, "Protecting the Shipment"
CENTRE = (-5763.72, -3439.58)  # trigger 171's centre, radius 50
MIRAN_AT = (-5764.81, -3433.93, 305.89)  # Miran's spawn 8975 (`cre`), 60 s respawn
HULDAR_AT = (-5762.77, -3433.36, 305.765)  # Huldar's spawn 8279, 2.1 yd from Miran's
CAMP = (-5759.5, -3430.5)  # a standing place by the three, 4 yd from Miran's spawn
JERN_AT = (-5359.14, -3020.87, 319.565)  # Jern Hornhelm's spawn 8746 in Thelsamar
IRON_AT = (-5694.65, -3812.45, 321.7)  # Prospector Ironband's spawn 8199, 21 yd from the path's last point
IRON_STAND = (-5694.65, -3809.4)  # 3 yd from him
S_AT = (-5715.0, -3389.3)  # the walk-in spot: 70.0 yd from the centre, on the road to Thelsamar, outside the 55 yd the latch needs
T_AT = (-5735.9, -3410.9)  # the stop inside the sphere: 40.0 yd from the centre
MID_AT = (-5712.2, -3382.8)  # between the camp and the away spot: 73 yd from each
AWAY_AT = (-5659.5, -3331.7)  # 150.0 yd from the centre, north-east along the road, 146.7 yd from Miran's spawn
FB_S = FLOOR.go(0, S_AT[0], S_AT[1], 295.35, "S: the walk-in spot, 70 yd from the trigger's centre")
FB_AWAY = FLOOR.go(0, AWAY_AT[0], AWAY_AT[1], 293.9, "away: 150 yd from the trigger's centre, on the road north-east of the camp")
FB_HOME = FLOOR.go(0, CAMP[0], CAMP[1], 303.4, "home: the camp, by Miran's spawn")
S_Z = 295.35
T_Z = 297.07
AWAY_MIN = 110  # yd: a walk that left One nearer than this to Miran's spawn is finished by the fallback
WALK_YD = 2.5  # yd/s: Miran's walk (speed_walk 1 x the base 2.5 yd/s)
for (a, b, lo, hi) in [(S_AT, CENTRE, 69.5, 70.5), (T_AT, CENTRE, 39.5, 40.5), (AWAY_AT, CENTRE, 149.5, 150.5), (MID_AT, MIRAN_AT, 70, 76),
                       (AWAY_AT, MIRAN_AT, 140, 150)]:
    assert lo <= math.hypot(a[0] - b[0], a[1] - b[1]) <= hi, (a, b)

CLS_MIRAN = ("npc_miranAI", ["AggressorAI", "CreatureEventAI"])
CLS_SAEAN = ("npc_saeanAI", ["AggressorAI", "CreatureEventAI"])
MOVE_WALK = "move %d walk to" % MIRAN_E


def MIRAN_ALIVE(after, before, why):
    """The escort's premise: Miran did not die in the window (nothing keeps him alive but One; a dead Miran fails 309 and ends the walk)."""
    return F("hp- %d 0/" % MIRAN_E, "wire", after=after, before=before, premise=True,
             quote="Miran is alive: no wire `hp- %d 0/` from the mark to the window's end (%s); otherwise the escort is over and the step cannot be judged" % (MIRAN_E, why))

TXT = {  # the monster-say / monster-emote record: pattern (plain find) per broadcast text
    "510": "only one hand",
    "511": "Send them on",
    "498": "here at last",
    "1936": "Feel the power",
    "512": "Get him",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_LM = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtQT = nil "
    # the record: monster says (the time of the first hearing, the count, the speaker), the `.gps` parse, the quest log's event (the time 309 reads
    # failed), the hostile deaths (the second raider's, Saean's, the ambushers' count)
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM', 'QUEST_LOG_UPDATE', "
    "'CHAT_MSG_COMBAT_HOSTILE_DEATH' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'QUEST_LOG_UPDATE' then if not trtQF and trtQT and trtqx(trtQT) == -1 then trtQF = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then local s = tostring(arg1) "
    "if string.find(s, 'Saean', 1, true) and not trtSK then trtSK = GetTime() end "
    "if string.find(s, 'Dark Iron Raider', 1, true) then trtRD = (trtRD or 0) + 1 if trtRD >= 2 and not trtRK then trtRK = GetTime() end end "
    "if string.find(s, 'Dark Iron Ambusher', 1, true) then trtAD = (trtAD or 0) + 1 end "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtQF = nil trtSK = nil trtRD = 0 trtRK = nil trtAD = 0 return 'watch' end "
    "function trtsaid(k) return trtSay[k] ~= nil end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'lm say' .. k .. '=none' end if not b then return 'lm say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'lm say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'lm say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtn(k) return 'lm n' .. k .. '=' .. tostring(trtCnt[k] or 0) end "
    # a quest by its title: isComplete (nil open, 1 complete, -1 failed), without the header expand (also read inside the quest-log event)
    "function trtqx(t) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) if ti == t then return d end end return nil end "
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'lm q=complete' elseif d == -1 then return 'lm q=failed' end return 'lm q=open' end end return 'lm q=absent' end "
    # a unit as One sees it: the selected unit is the name, alive, (near: within 11 yd), in or out of combat
    "function trtunit(n, near) if UnitName('target') ~= n then return 'lm unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'lm unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'lm unit=far' end "
    "return 'lm unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the title of the open quest dialog (an unverified read of benilla's quest frames)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'lm dlg=' .. tostring(t) end "
    # the accept by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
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
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'lm abandon=yes' end end return 'lm abandon=none' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the player's auto-attack state (trtSwing, set by PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT): AttackTarget() toggles the swing, so trtswing() starts
    # it only when it is off; trtreach() starts it only once the target has stood within 9.9 yd (CheckInteractDistance 3) for a second, the follow or the
    # melee hold walking One the last yards in, so no swing is started out of reach (the first runs: "swing refused: range" at a walk's end)
    "function trtswing() if not trtSF then trtSF = CreateFrame('Frame') trtSF:RegisterEvent('PLAYER_ENTER_COMBAT') trtSF:RegisterEvent('PLAYER_LEAVE_COMBAT') "
    "trtSF:SetScript('OnEvent', function() trtSwing = (event == 'PLAYER_ENTER_COMBAT') end) end if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    "function trtreach() if CheckInteractDistance('target', 3) then trtIR = trtIR or GetTime() if GetTime() - trtIR >= 1 then trtswing() end else trtIR = nil end end "
    # Miran as the escort's player follows him: selected, alive, followed (a tick; false = go on). With df the tick also defends him as the
    # escort's player does: when Miran fights, One takes Miran's target, follows it and swings once in reach, until it is dead, then follows Miran again
    "function trtkm(df) if trtDf then if df and UnitExists('target') and not UnitIsDead('target') and UnitCanAttack('player', 'target') then "
    "trtreach() FollowUnit('target') return false end trtDf = nil end "
    "if UnitName('target') ~= 'Miran' then TargetByName('Miran', true) return false end "
    "if UnitIsDead('target') then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and not UnitIsDead('target') then "
    "trtDf = true trtIR = nil trtDN = (trtDN or 0) + 1 FollowUnit('target') return false end TargetByName('Miran', true) end "
    "FollowUnit('target') return false end "
    # one tick of a fight: a hostile of the card's names as the target (picked by name, else the nearest enemy), the swing started once in reach (trtreach);
    # true when none has been left for 4 ticks (a friendly Saean is no hostile: UnitCanAttack), or for 1 once both raiders are dead; a pick that is none of them (a neutral boar the nearest-enemy key found)
    # is let go, so the melee hold does not walk to it
    "function trtft(names) local function ok() local n = UnitName('target') return UnitExists('target') and n and (n == 'Dark Iron Raider' or "
    "n == 'Dark Iron Ambusher' or n == 'Saean') and UnitCanAttack('player', 'target') and not UnitIsDead('target') end "
    "if not ok() then trtIR = nil for _, n in ipairs(names) do TargetByName(n, true) if ok() then break end end end if not ok() then TargetNearestEnemy() end "
    "if ok() then trtHost = true trtNone = 0 trtNone1 = nil trtreach() return false end "
    "ClearTarget() trtNone = (trtNone or 0) + 1 if trtNone == 1 then trtNone1 = GetTime() end return trtNone >= 4 or ((trtRD or 0) >= 2 and trtNone >= 1) end "
    "trtNone = 0 trtNone1 = nil return 'lm helpers'")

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
    """One's own place after a hop or a walk: the `.gps` reads the selection, so One selects himself first. 'lm <tag> ok' when within `near` yd (2D)
    and |dz| < 3 of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'lm %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'lm %s ok ' .. t end return 'lm %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("lm %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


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
    return E("lm unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive%s and out of combat (%s); otherwise a pull, an earlier run's escort or a corpse is there and the card cannot be judged"
                   % (name, ", within 11 yd of One" if near else "", why))


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring One there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'lm %s=fallback' end return 'lm %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def from_point(tag, x, y, why):
    """One's distance to a point (2D) as trtD, read by `.gps` (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'lm %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'lm %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-loch-modan loaded: Miran's escort AI and the accept hook of quest 309, Saean's AI, "
    "the area trigger 171 hook that credits 273 and springs the ambush) and on a rows world (rows run: i3 / w1, the module not loaded: Miran and Saean are "
    "AggressorAIs with nothing scripted, the trigger does nothing, 309 can never complete, until the rows update 20261111220000 (SHEET 8.2 R1), which is applied on all five worlds, "
    "so a rows world now runs the rows: the area trigger's script and Saean's and the raiders' EventAI, Miran's escort by his quest start script). `depends` holds the rows update 20261111220000; no step carries `expect_fail`. The world "
    "picks the mode; the card neither cleans nor switches it, and the Setup records the units' AI classes as the world proof (W2). Lead faction: One "
    "(Alliance), alone, no bots: the quests are Alliance only (RequiredRaces 589) and the NPCs Ironforge's (faction 57 / 1618), Loch Modan is a Dwarven "
    "zone; a Horde lead could take none of the quests and would be attacked by the NPCs he must talk to. God mode keeps One alive. Quote keys: lm = "
    "modules/mod-zone-loch-modan/src/, ldr = its loader, esc = src/game/AI/ScriptedEscortAI.cpp, w0510 = sql/database_updates/world/20260510092659_world.sql, "
    "w0507 = sql/database_updates/world/20260507165648_world.sql, rel = sql/database_updates/world/20260507184157_world.sql, cre = sql/base/tw_world_creature.sql, "
    "swp = sql/base/tw_world_script_waypoint.sql, aie = the creature AI events of the raiders and ambushers; the rows of SHEET 1 (AT, MI, Q, W) are cited "
    "in the quotes. Setup is the shortest legal way to the subject: one hop (two in lm-excavation: Jern's dialog and the walk-in spot), god mode, the "
    "premises and the AI reads; the accepts, the walk-ins, the follow, the fights, the run away and the turn-ins are a player's, GM off. A trigger is "
    "walked into, never teleported into: each walk-in starts 70 yd from the sphere's centre, GM off, alive (benilla's latch re-arms only after leaving). "
    "A quest's server state is read by `.quest status` (never `.quest complete` as a premise), the client's `isComplete` beside it; the objective texts of "
    "the quest log and the speakers' lines as benilla shows them are unverified until a first run. A read of a spawn or a despawn comes after `.gm off` "
    "and at least 2 s (a GM is sent what a player is not and the client drops it at the next visibility pass). Every window hangs on a mark set inside its "
    "own step; a chat forbid has a `.gps` reply inside its window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The three "
    "cards share the camp, so on one world they run one after the other: lm-excavation first (Miran must not be escorting), then lm-shipment-lost, "
    "then lm-shipment.")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the camp), god mode, the premises and the AI reads"
SETUP_WHY_EXC = ("the fixed cost of a run: one hop to Jern Hornhelm for his dialog, one hop to the walk-in spot (no game_tele names either), god mode, the "
                 "premises and the AI reads")
TRASH_WHY = ("nothing hostile stands in the camp or by One's walks within aggro of a level 60 (the units near the walk-in spot, the trigger's stop and "
             "the camp are friendly or 20 yd and more off a lvl 13-21 unit, whose aggro radius at a 40 level gap is the floor of 5 yd), and every hostile "
             "the card meets (Saean, the ambushers) is a subject")
TRASH_WHY_SHIP = ("nothing hostile stands in the camp, at the away spot or by Ironband within aggro of a level 60 (the 5 yd floor at a 40 level gap). Miran's "
                  "path passes units hostile to him, not to a level 60 passing by: the Horde's Thragomm, Haren Swifthoof and Gradok (guids 9203-9205, "
                  "faction 83) 3-7 yd off the path between points 3 and 4, about 45 s into the walk, and the Cliff Lurkers of guids 9200 and 9193 "
                  "(faction 22) 1 and 5 yd off it between points 6 and 8, about 60-66 s in. In lm-shipment One kills what Miran fights, as the escort's "
                  "player does (the follow tick's defence; no clause on them, and Miran's death makes the steps cannot-judge); in lm-shipment-lost the "
                  "quest fails, about 25 s in, before Miran reaches them. The raiders are subjects")


def setup_miran(text):
    """The Setup of the shipment cards: god mode, the hop to Miran, his premises, the W2 read, GM off."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_LM, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and the fight ticks"),
            lua("return trtwatch()", "the monster-say record, the deaths and the `.gps` parse are armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % MIRAN_G, "FALLBACK, setup: the one hop to Miran at the excavation camp (no game_tele names the place); the hop lands inside "
                "trigger 171's sphere with 273 rewarded, where the trigger, if it fires, does nothing (AT3)"), w(8)]
    acts += here("sp", MIRAN_AT[0], MIRAN_AT[1], MIRAN_AT[2], 15, "the place read after the hop: One on Miran's level, within reach")
    acts += [pick(MIRAN, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('Miran', true)", "Miran: alive, within 11 yd of One, out of combat")
    acts += npc_info("ni", "his flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected Miran")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on Miran's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge"),
           unit_premise("v0", MIRAN, "faction 1618 is Ironforge's, friendly to the Alliance, `w0510:3263`", near=True),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="at rest Miran is a quest giver (npc flags 2, `w0510:3263`); otherwise an earlier run's escort is not over (he is back 60 s after its end) and the card cannot be judged"),
           E("Faction: 1618.", "chat", after="ni", before="nie", mn=1, premise=True, quote="at rest Miran has faction 1618, Ironforge's (`w0510:3263`); otherwise cannot judge")]
    chk += aiinfo_checks("ai", CLS_MIRAN, "Miran", "CreatureEventAI from the rows")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def accept_step(extra_marks=True):
    """MI1-MI3: the accept by Miran's own dialog (`.quest add` passes no giver, so no hook), then his flags and faction at acc+1, his first move."""
    acts = [lua("trtAcc = nil trtQT = '%s' return trtwatch()" % QT_SHIP, "the record is armed afresh at the accept (no earlier run's clock is left); the quest log's event watches 309"),
            pick(MIRAN, every=0.5, mx=16), w(0.5),
            click(MIRAN_G, "the player's click on Miran opens his quest dialog (a quest giver with one quest)"), w(1)]
    acts += lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % QT_SHIP, every=2, mx=10, mk="acc",
                   c="the player presses Accept on 309 \"Protecting the Shipment\" (the clock trtAcc is the accept: the module's hook runs at it)"), w(0.5),
             hold_until("trtAcc", 1)]
    acts += npc_info("f1", "at the accept + 1 s: his npc flags and faction (GM mode stays off: the command asks the account's level)")
    acts += lread("ap", "return trtAcc and 'lm accept=pressed' or 'lm accept=none'", "MI1: the accept was pressed on Miran's dialog (the flow, not the dialog's text)")
    acts += lread("qa", "return trtq('%s')" % QT_SHIP, "the quest log's 309 after the accept")
    acts += status_read("qs", Q_SHIP, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += [mark("ae")]
    chk = [E("lm accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="Miran's dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the "
                   "accept was not played and the step cannot be judged"),
           E("lm q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="309 is in the quest log and neither complete nor failed after the accept (`w0507:1292`, Alliance, no chain after it); otherwise the accept did not happen"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_SHIP, "chat", after="qs", before="qse", mn=1,
             quote="the server holds 309 as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`)"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="MI1: at the accept of 309 his npc flags go to 0, so there is no second accept while he walks (`lm:115-121`, `ScriptedEscortAI.cpp:513`): `.npc info` at the "
                   "accept + 1 s says \"npcFlags: 0.\"; D3: rows have no accept hook (R1)"),
           E("Faction: 1618.", "chat", after="f1", before="f1e", mn=1,
             quote="MI2: the accept changes no faction, 1618 stays (`lm:115-123` sets none, unlike Galen's escort): `.npc info` at the accept + 1 s says \"Faction: 1618.\"; equal on both"),
           E(MOVE_WALK, "wire", after="acc", within=6, mn=1,
             quote="MI3: after the accept he walks (not runs) the 24 points of `script_waypoint` 1379 (`lm:120`, `Start(false, ...)`, `esc:519`, `swp`): his first wire `%s` in the "
                   "first 6 s of the accept (the first point comes after about 2.5 s); D4: rows have no path, he stands (R1); this is the premise of every later step" % MOVE_WALK)]
    return Step("Accept", "One accepts 309 through Miran's dialog: npc flags 0, faction 1618, his first move (MI1-MI3)", acts, chk, timeout=90)


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


# ---------------------------------------------------------------------------------------------------------------------------------------- lm-excavation
def card_excavation():
    S = step_marks(["GM pass", "Trigger", "Fight", "Turn-in", "Respawn"])
    # Setup: Jern's dialog accepts 273, then the walk-in spot S with Saean and Miran read.
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_LM, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and the fight ticks"),
            lua("trtQT = nil return trtwatch()", "the monster-say record, the deaths and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % JERN_G, "FALLBACK, setup: the one hop to Jern Hornhelm in Thelsamar (no game_tele names the place); he gives 273 by his dialog"), w(8)]
    acts += here("jh", JERN_AT[0], JERN_AT[1], JERN_AT[2], 15, "the place read after the hop: One on Jern's level, within reach")
    acts += list(GM_OFF)
    acts += [pick(JERN, every=0.5, mx=16), w(0.5), click(JERN_G, "the player's click on Jern Hornhelm opens his dialog (273's giver)"), w(1)]
    acts += lread("dj", "return trtdlg()", "a record, not judged: the dialog's first quest title (an unverified read of benilla's quest frames)")
    acts += [until("return trtaccept('%s') == 'accepted'" % QT_EXC, every=2, mx=12, mk="acc",
                   c="the player presses Accept on 273 \"Resupplying the Excavation\" (its prerequisite 302 is given by the harness; Jern's accept has no hook, `rel`)"), w(1)]
    acts += lread("qa", "return trtq('%s')" % QT_EXC, "273 is in the quest log, incomplete (a record and the premise)")
    acts += [say(".gm on", "FALLBACK, setup: the hop to the walk-in spot is a GM's"), w(1),
             say(FB_S, "FALLBACK, setup: One goes to the walk-in spot S, 70 yd from the trigger's centre on the road to Thelsamar (outside the 55 yd the latch needs)"), w(8)]
    acts += here("sp", S_AT[0], S_AT[1], S_Z, 15, "the place read after the hop: One on the walk-in spot's level, within reach")
    acts += [pick(SAEAN, every=0.5, mx=16), w(0.5)]
    acts += lread("v1", "return trtunit('Saean', false)", "Saean: alive and out of combat")
    acts += npc_info("ns", "Saean's faction before the walk-in")
    acts += aiinfo_read("ai", "the selected Saean")
    acts += [pick(MIRAN, every=0.5, mx=16), w(0.5)]
    acts += lread("v2", "return trtunit('Miran', false)", "Miran: alive and out of combat")
    acts += aiinfo_read("am", "the selected Miran")
    acts += [clear_target(), w(0.5), mark("su")]
    chk = [here_check("jh", "same-level: the hop put One on Jern's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge"),
           E("lm q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="273 is in the quest log after Jern's dialog and neither complete nor failed (`w0507:1257`, event quest, prerequisite 302); otherwise the accept did not happen"),
           here_check("sp", "same-level: the hop put One on the walk-in spot's level (|dz| < 3 yd) within 15 yd (2D) of S, 70 yd from the sphere's centre; otherwise cannot judge"),
           unit_premise("v1", SAEAN, "faction 57, Ironforge's, `w0510:3264`"),
           unit_premise("v2", MIRAN, "faction 1618, `w0510:3263`; not escorting (AT9)"),
           E("Faction: 57.", "chat", after="ns", before="nse", mn=1, premise=True,
             quote="before the walk-in Saean has faction 57, Ironforge's (`w0510:3264`); otherwise an earlier ambush is not over (his respawn is 300 s) and the card cannot be judged")]
    chk += aiinfo_checks("ai", CLS_SAEAN, "Saean", "CreatureEventAI from the rows")
    chk += aiinfo_checks("am", CLS_MIRAN, "Miran", "CreatureEventAI from the rows")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, Jern Hornhelm's dialog gives 273, one hop to the walk-in spot S, Saean's and Miran's premises and AI classes (W2)", acts, chk, control=True)

    # GM pass: GM on, the walk into the sphere does nothing (AT2).
    acts = [mark("g"), walk(T_AT[0], T_AT[1], "AT2: One walks from S into the sphere, GM on (on foot): the trigger does nothing for a GM"), w(3)]
    acts += here("gp", T_AT[0], T_AT[1], T_Z, 8, "the place read after the walk: One inside the sphere (40 yd from its centre)")
    acts += lread("gq", "return trtq('%s')" % QT_EXC, "AT2: the quest log's 273 at g + 3 or later (still incomplete)")
    acts += status_read("gs", Q_EXC, "AT2: the quest as the server holds it (INCOMPLETE)")
    acts += [pick(SAEAN, every=0.5, mx=12), w(0.5)]
    acts += npc_info("gf", "AT2: Saean's faction (still 57)", "Faction: ")
    acts += [clear_target(), mark("ge"),
             walk(S_AT[0], S_AT[1], "One walks back to S, outside the 55 yd the latch needs, so it re-arms"), w(1)] + list(GM_OFF)
    chk = [here_check("gp", "same-level: One stands inside the sphere (within 8 yd of the stop, 40 yd from the centre, |dz| < 3); otherwise cannot judge"),
           E("lm q=open", "lua", after="gq", before="gqe", mn=1,
             quote="AT2: under `.gm on` the trigger does nothing (`lm:205`): 273 is still incomplete in the quest log after the walk into the sphere; R1's flag 0x2 (`ScriptMgr.cpp:3872`) the same"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_EXC, "chat", after="gs", before="gse", mn=1,
             quote="AT2: and the server holds 273 as INCOMPLETE after the GM's walk-in (`.quest status`, `Commands.cpp:4276`)"),
           E("Faction: 57.", "chat", after="gf", before="gfe", mn=1, quote="AT2: Saean keeps faction 57 after the GM's walk-in (no ambush: `lm:263-266` is not run)"),
           F("seen %d " % AMB_E, "wire", after="g", before="ge",
             quote="AT2: no Dark Iron Ambusher appears for a GM (`lm:273-274` is not run) from the walk's start to the reads' end")]
    s_gm = Step("GM pass", "One walks into the sphere with GM on: the trigger does nothing (AT2)", acts, chk, timeout=120)

    # Trigger: the walk-in as a player.
    acts = [lua("return trtwatch()", "the record is armed afresh for the walk-in")]
    acts += lread("t0", "return trtq('%s')" % QT_EXC, "the premise: 273 is open before the walk-in")
    acts += [mark("w"), walk(T_AT[0], T_AT[1], "AT1: One walks from S into the sphere (on foot, GM off, alive): the trigger fires once on entry (the sphere's edge is 20 yd on)"),
             mark("t"), lua("trtT = GetTime() return 'lm t clock'", "the clock of the arrival at the stop, 40 yd from the centre")]
    acts += [w(1.5), pick(SAEAN, every=0.5, mx=12)]
    acts += npc_info("f4", "AT4: Saean's faction at t + 2 or soon after", "Faction: ")
    acts += [until("return GetTime() - trtT >= 4", every=0.5, mx=24, mk="t4", c="One waits to 4 s after the arrival if the reads were quicker")]
    acts += lread("tq", "return trtq('%s')" % QT_EXC, "AT1: the quest log's 273 after the walk-in (complete, isComplete 1)")
    acts += status_read("ts", Q_EXC, "AT1: the quest as the server holds it after the walk-in (COMPLETE, not rewarded)")
    acts += [until("return GetTime() - trtT >= 8", every=0.5, mx=40, mk="t8", c="One waits to 8 s after the arrival: the ambushers' first attacks")]
    chk = [E("lm q=open", "lua", after="t0", before="t0e", mn=1, premise=True,
             quote="273 is open before the walk-in (the Setup took it); otherwise there is nothing for the trigger to credit and the step cannot be judged"),
           E("lm q=complete", "lua", after="tq", before="tqe", mn=1,
             quote="AT1: a living non-GM player with 273 incomplete who walks into the sphere has 273 complete at once, for him alone (`lm:204-213`, `Player.cpp:15117-15135`, "
                   "`MiscHandler.cpp:799-800`): the quest log reads it complete (isComplete 1) at t + 4 or later; D1: on rows nothing completes it, ever (R1)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_EXC, "chat", after="ts", before="tse", mn=1,
             quote="AT1: and the server holds 273 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D1"),
           E("Faction: 54.", "chat", after="f4", before="f4e", mn=1,
             quote="AT4: then Saean takes faction 54 until his respawn (`lm:263-266`, `lm:276`, `Creature.cpp:3406`): `.npc info` on him at about t + 2 says \"Faction: 54.\"; "
                   "D2: rows leave him at 57 (R1)"),
           E("attack start by %d on " % SAEAN_E, "wire", after="w", before="t4", mn=1,
             quote="AT4: and attacks Miran (`lm:263-266`, the hostile Saean against Ironforge's Miran): wire `attack start by %d on ` from the walk's start to t + 4; D2" % SAEAN_E),
           E("seen %d " % AMB_E, "wire", after="w", before="t4", mn=2, per_unit=True,
             quote="AT5: two Dark Iron Ambushers appear at the two spots by Saean (`lm:273-274`, `lm:149-153`, `TemporarySummon.cpp:124-145`): two wire `seen %d ` from the walk's "
                   "start to t + 4 (the trigger fires at the sphere's edge, a few seconds before the stop); D2: rows summon none (R1)" % AMB_E),
           E("target %d -> " % AMB_E, "wire", any_=["attack start by %d on " % AMB_E, "melee by %d on " % AMB_E], after="w", before="t8", mn=2, per_caster=True,
             quote="AT6: the ambushers fight by their own aggro (`lm:273-274` sends them at no one, `w0510:3679` detection 18; Miran, Huldar and One stand 4-8 yd off): each "
                   "ambusher has a victim from the walk's start to t + 8, counted per ambusher: its wire `target %d -> `, `attack start by %d on ` or `melee by %d on ` (they "
                   "come into sight already fighting, so the create packet carries the victim and no attack start is sent: the first runs on both worlds); the targets "
                   "are recorded in the wire log (lab point 4); D2" % (AMB_E, AMB_E, AMB_E))]
    s_trig = Step("Trigger", "One walks into the sphere as a player: 273 completes, Saean turns hostile and attacks Miran, two Dark Iron Ambushers appear (AT1, AT4-AT6)",
                  acts, chk, timeout=120)

    # Fight: the ambushers and Saean die.
    acts = [lua("AssistUnit('Miran') trtNone = 0 trtNone1 = nil trtHost = nil trtIR = nil return 'lm assist'", "a player's assist of the fight round him: Miran's target, else the names below"),
            walk(-5758.0, -3433.0, "One runs into the camp, where Miran, Huldar and Saean stand (on foot)"),
            lua("AssistUnit('Miran') return 'lm assist'", "the assist again at the camp"),
            A({"melee": True}, "One holds melee with whatever he has selected, as a player does: turned to it and within reach (the ambushers move between Miran, "
              "Huldar and One, 4-8 yd apart)"),
            until("return trtft({'%s', '%s'})" % (AMBUSHER, SAEAN), every=0.5, mx=160, mk="fe",
                  c="One selects a hostile, the hold walks him in and he starts his swing once in reach (9.9 yd for a second), until no Dark Iron Ambusher and no "
                    "hostile Saean is left (4 ticks), at most 80 s"),
            lua("trtK = trtSK or trtNone1 or GetTime() return 'lm k clock'", "the clock of Saean's death: the chat line's event if the client gave one, else the first tick that found none")]
    chk = [E("seen %d " % AMB_E, "wire", after="w", before="t4", mn=1, premise=True,
             quote="the ambush came: an ambusher was seen in the Trigger step; otherwise there is no fight (as on a world without the ambush) and the step cannot be judged"),
           E("hp- %d 0/" % SAEAN_E, "wire", after=S["Fight"], before="fe", mn=1,
             quote="AT11: Saean dies in the fight (Miran, Huldar or One kill him, 218 hp) by t + 60 (`lm:183-191`): wire `hp- %d 0/` from this step's start to its end; the clock k of "
                   "the Respawn step is his death" % SAEAN_E),
           E("hp- %d 0/" % AMB_E, "wire", any_=["gone %d" % AMB_E], after=S["Fight"], before="fe", mn=2,
             quote="AT5: both ambushers are dead or gone by t + 60 (they go 25 s after leaving combat alive, `lm:149-153`, or with their corpses): two wire `hp- %d 0/` or `gone %d`; "
                   "a flight at 15 %% (AT7, `aie`) is recorded in the wire log, not judged" % (AMB_E, AMB_E))]
    s_fight = Step("Fight", "One kills the ambushers and Saean, who attack Miran and Huldar (AT5, AT11)", acts, chk, timeout=160)

    # Turn-in: Huldar ends 273.
    # The ambushers fight by their own aggro on both worlds (AT6): Huldar, 361 hp, attacks the first one himself and may hold both before One comes in
    # (rows w1 round 2: both on him from w+6.5, dead at w+19, as One's first swing came). His death is the fight's chance, not the quest ender's
    # behaviour, so a dead Huldar is brought back before the turn-in: `.respawn` on the selected corpse alone (`Commands.cpp:4972-4989`), never the
    # area form, which would bring Saean back and spoil AT11's clock.
    acts = [walk(-5761.0, -3431.5, "One walks to Huldar, 2 yd off Miran's spawn (on foot)"), pick(HULDAR, every=0.5, mx=16), w(0.5),
            lua("if UnitName('target') == 'Huldar' and UnitIsDead('target') then SendChatMessage('.respawn', 'SAY') return 'lm huldar=respawn' end "
                "return 'lm huldar=' .. (UnitName('target') == 'Huldar' and 'alive' or 'unpicked')",
                "FALLBACK: Huldar died in the fight (the ambushers' own aggro): his corpse alone respawns, said only while the dead Huldar is selected; a record "
                "in the Lua log, not judged"),
            w(5), pick(HULDAR, every=0.5, mx=16), w(0.5)]
    acts += lread("hu", "return trtunit('Huldar', true)", "Huldar: alive, within 11 yd of One, out of combat")
    acts += [lua("trtR = nil return 'lm turn-in'", "no earlier run's reward clock is left"),
             click(HULDAR_G, "the player's click on Huldar opens his dialog (273's ender, `rel:620`)"), w(1)]
    acts += lread("dh", "return trtdlg()", "a record, not judged: the dialog's first quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % QT_EXC, every=2, mx=12, mk="r",
                   c="the player works the dialog of 273 to the reward and takes it (Q3)"), w(2)]
    acts += status_read("rs", Q_EXC, "Q3: the quest as the server holds it after the turn-in (rewarded)")
    acts += lread("rd", "return trtdlg()", "a record, not judged: the dialog after the turn-in (Huldar offers 454, benilla's text unverified)")
    acts += lread("rq", "return trtq('%s')" % QT_EXC, "Q3: 273 is gone from the quest log")
    chk = [unit_premise("hu", HULDAR, "faction 57, `w0510:3736`; out of combat after the fight, or respawned by the FALLBACK above if the ambushers killed him", near=True),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_EXC, "chat", after="rs", before="rse", mn=1,
             quote="Q3: Huldar ends 273 once it is complete (the C++ sets the status, the turn-in reads it, `rel:620`, `Player.cpp:14805-14822`) and offers 454: `.quest status 273` "
                   "says COMPLETE, Rewarded: Yes after the reward; D1: on rows 273 never completes, so it cannot be turned in (R1)"),
           E("lm q=absent", "lua", after="rq", before="rqe", mn=1, quote="Q3: 273 is turned in and gone from the quest log; D1")]
    s_turn = Step("Turn-in", "One turns 273 in at Huldar, who offers 454 (Q3)", acts, chk, timeout=90)

    # Respawn: Saean is back at faction 57 after 300 s.
    acts = [until("return not trtHost or GetTime() - trtK >= 285", every=1, mx=330, mk="rw", c="AT11's window opens 285 s after Saean's death (he respawns 300 s after it, `cre`); with no hostile met in the Fight step (no ambush) there is no death to wait for"),
            until("return not trtHost or GetTime() - trtK >= 347", every=0.5, mx=(347 - 285 + 15) * 2, c="One waits at the camp to the window's end (k + 346 s)"),
            pick(SAEAN, every=1, mx=15), w(0.5)]
    acts += npc_info("f5", "AT11: Saean's faction after his respawn (GM mode stays off)", "Faction: ")
    chk = [E("hp- %d 0/" % SAEAN_E, "wire", after=S["Fight"], before="fe", mn=1, premise=True,
             quote="AT11's premise: Saean died in the Fight step (otherwise there was no ambush, as on a world without the ambush, and his return cannot be judged)"),
           E("hp+ %d 218/218" % SAEAN_E, "wire", any_=["seen %d " % SAEAN_E], after="rw", within=62, mn=1,
             quote="AT11: 300 s after his death Saean is back at his spawn (`cre` respawn 300, `lm:183-191`): from k + 285 to k + 347 s, One waiting at the camp with GM off "
                   "long before (k is the chat line's event, or the fight loop's first empty tick, up to 3 s late), the wire has his respawn: `hp+ %d 218/218`, the "
                   "client's corpse of the same guid coming back whole (the first runs: 299.7 and 300.0 s after his death), or `seen %d ` if the client had dropped "
                   "the corpse; D2" % (SAEAN_E, SAEAN_E)),
           E("Faction: 57.", "chat", after="f5", before="f5e", mn=1,
             quote="AT11: and he is back with his template's faction 57, not the ambush's 54 (`Creature.cpp:2215`, `TEMPFACTION_RESTORE_RESPAWN`); D2")]
    s_resp = Step("Respawn", "One waits at the camp: Saean is back after 300 s with faction 57 (AT11)", acts, chk, timeout=520)

    steps = finish(setup, [s_gm, s_trig, s_fight, s_turn, s_resp])
    assert [s.name for s in steps[1:]] == list(S)
    add("lm-excavation", "Resupplying-the-Excavation",
        "Loch Modan: One walks into the excavation camp with 273: the quest completes, Saean turns on Miran, two ambushers come, Huldar ends 273 and Saean returns (W2, AT1, AT2, AT4-AT6, AT11, Q3)",
        steps, 540, SETUP_WHY_EXC, TRASH_WHY, {}, {"quests_rewarded": [302], "quests_absent": [273, 454, 309]}, [
            "Measures W2, AT1, AT2, AT4, AT5, AT6, AT11, Q3 (SHEET 5: Setup, GM pass, Trigger, Fight, Turn-in, Respawn; Jern 8746, Huldar 8279, Miran 8975, Saean 100000, the trigger 171). "
            "FALLBACKs: the hops (to Jern, to the walk-in spot S %s), god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). The accept of 273 by Jern's dialog, the "
            "walk-ins, the fight and the turn-in are a player's; the GM pass is One's walk in with GM on (DECISIONS 4). The trigger is walked into, S being 70 yd from the "
            "centre and the stop T 40 yd from it. The Trigger's windows run from the walk's start: the trigger fires at the sphere's edge, 20 yd before the stop, so the "
            "ambush starts a few seconds before the mark t; the reads of Saean's faction come at about t + 2, as the sheet has them (he may die before the quest log's read). The "
            "Fight loop selects the hostile by name or the nearest enemy and starts the swing once in reach (9.9 yd for a second; the swing state is tracked, since AttackTarget "
            "toggles it); Saean's death time k is the chat line's event (the Respawn clock), else the first tick "
            "that found no hostile. KNOWN FAILS: none declared. The rows update 20261111220000 (SHEET 8.2 R1) is applied on every world, so every step is expected green on both modes. Module defects (SHEET 8.2) are recorded, not expect-failed. About 9 min, 5 of them "
            "Saean's respawn. RERUN: Saean is back 300 s after his death, the ambushers go within 25 s; run this card first on a world (Miran must not be escorting, AT9), "
            "then lm-shipment-lost, then lm-shipment. Not covered: the U rows of SHEET 3 (AT3, AT8-AT10, AT12). Do not run lm-shipment at the same time."
            % FB_S.replace(".go xyz ", "").rsplit(" ", 1)[0]])


# ---------------------------------------------------------------------------------------------------------------------------------------- lm-shipment-lost
def card_lost():
    S = step_marks(["Accept", "Away", "Back"])
    setup = setup_miran("Setup: god mode, one hop to Miran, his flags and faction before the accept and his AI class read (W2)")
    accept = accept_step()

    # Away: One runs 150 yd off, the lost check fails 309.
    acts = [hold_until("trtAcc", 4)]
    acts += [mark("a0"), walk(MID_AT[0], MID_AT[1], "MI14 (SHEET decision 7): One runs north-east along the road, first leg (a leg is at most 150 yd; on foot)"),
             walk(AWAY_AT[0], AWAY_AT[1], "the second leg, 150 yd from the camp: over the lost check's 100 yd")]
    acts += from_point("ad", MIRAN_AT[0], MIRAN_AT[1], "the premise that One is beyond the lost check's 100 yd from Miran's spawn")
    acts += fallback_go(FB_AWAY, "not trtD or trtD < %d" % AWAY_MIN, "away", "the walk did not bring One 110 yd off (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += from_point("ar", MIRAN_AT[0], MIRAN_AT[1], "the distance again after the fallback, if it went")
    acts += lread("aw", "return trtD and trtD > %d and 'lm ad away' or 'lm ad near'" % AWAY_MIN, "the distance from Miran's spawn against the lost check's 100 yd")
    acts += [mark("l"), lua("trtL = GetTime() return 'lm l clock'", "the clock of the arrival away"),
             until("return trtq('%s') == 'lm q=failed'" % QT_SHIP, every=1, mx=15, mk="f",
                   c="the lost check runs every 5 s out of combat (`esc:307-327`): until 309 reads failed (it mostly has already, on the way), at most 15 s"),
             lua("trtF = trtQF or GetTime() return 'lm f clock=' .. (trtQF and 'event' or 'read')",
                 "the clock of the fail: the quest log's own event if the client gave one (exact), else this read; Miran's respawn is 60 s after it")]
    acts += lread("qf", "return trtq('%s')" % QT_SHIP, "MI14: the quest log's 309 after the lost check")
    acts += status_read("fs", Q_SHIP, "MI14: the quest as the server holds it after the loss (FAILED)")
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E(MOVE_WALK, "wire", after=S["Away"], before="l", mn=1, premise=True,
             quote="Miran is walking when One goes: a wire move of 1379 between the step's start and the arrival away; otherwise the step cannot be judged (D4: rows have no escort)"),
           E("lm ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="One stands farther than %d yd (2D) from Miran's spawn after the run (150 yd, the escort has walked on): beyond the lost check's 100 yd (`esc:307-327`); "
                   "otherwise cannot judge" % AWAY_MIN),
           E("lm q=failed", "lua", after="l", before="qfe", mn=1,
             quote="MI14: One is more than 100 yd from his escort and out of combat, so the lost check (every 5 s) fails 309 (`esc:307-327`, `esc:168-178`, `Player.cpp:15994`): the "
                   "quest log reads it failed (isComplete -1) at most 15 s after One's arrival away (the fail mostly comes on the way); D7: rows have no lost check (R1)"),
           E("Quest ID: %d - [FAILED]" % Q_SHIP, "chat", after="fs", before="fse", mn=1,
             quote="MI14: and the server holds 309 as FAILED (`.quest status`, `Commands.cpp:4276`)"),
           F(TXT["498"], "chat", after=S["Away"], before="pge",
             quote="MI14: no end line comes: the escort never reaches point 23, Miran does not say 498 (\"Ah, here at last!\") while One is away; a `.gps` reply is inside the window")]
    s_away = Step("Away", "One runs 150 yd away from the escort: the lost check fails 309 (MI14)", acts, chk, timeout=120)

    # Back: Miran is back after 60 s with the quest giver flag.
    acts = lread("bq", "return trtq('%s')" % QT_SHIP, "the premise: 309 failed in the Away step")
    acts += [walk(MID_AT[0], MID_AT[1], "the player walks back to the camp, first leg (Miran went home when the quest failed and is back 60 s after)"),
             walk(CAMP[0], CAMP[1], "the second leg: the camp, 4 yd from Miran's spawn")]
    acts += from_point("hm", CAMP[0], CAMP[1], "the place of the wait")
    acts += fallback_go(FB_HOME, "not trtD or trtD > 15", "home", "the walk did not bring One to the camp (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += [until("return GetTime() - trtF >= 35", every=1, mx=130, mk="rw",
                   c="MI14's window opens 35 s after the fail's clock: he respawns 60 s after his despawn, and the clock (the quest log's event) comes 7-12 s after "
                     "the despawn (the first runs: back at f + 48 and f + 53)"),
             until("return GetTime() - trtF >= 91", every=0.5, mx=(91 - 35 + 15) * 2, c="One waits at the camp to the window's end (f + 90 s)"),
             pick(MIRAN, every=1, mx=15), w(0.5)]
    acts += npc_info("f2", "MI14: his npc flags after the respawn (GM mode stays off)")
    acts += [lua("return trtabandon('%s')" % QT_SHIP, "cleanup, not judged: the failed 309 is abandoned, so a rerun starts clean"), w(2)]
    chk = [E("lm q=failed", "lua", after="bq", before="bqe", mn=1, premise=True,
             quote="the quest failed in the step before; otherwise Miran never left and the step cannot be judged"),
           E("seen %d " % MIRAN_E, "wire", after=S["Back"], within=95, mn=1,
             quote="MI14: after the fail Miran goes home and is gone (`esc:316-318`, `esc:332-345`, `DisappearAndDie`) and is back at his spawn 60 s later (`cre` respawn 60, "
                   "`esc:180-195`): wire `seen %d ` from this step's start for 95 s. He is already gone when the step starts (the despawn comes 7-12 s before the fail's "
                   "clock, which the Away step reads), so the line is his respawn; the runs, rows / C++: back 57.6 / 57.8 s after his despawn, about 45 s into this step. "
                   "The window belongs to this step, so the step holds until it closes, and it opens before the walk back, which ended at g+60 on rows in round 2; One "
                   "waits at the camp with GM off; D7" % MIRAN_E),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1,
             quote="MI14: and he is a quest giver again (npc flags 2, `esc:252-283`, the respawn restores the template)")]
    s_back = Step("Back", "One waits at the camp: Miran is back 60 s after the loss with his quest giver flag (MI14)", acts, chk, timeout=240)

    steps = finish(setup, [accept, s_away, s_back])
    assert [s.name for s in steps[1:]] == list(S)
    add("lm-shipment-lost", "Protecting-the-Shipment",
        "Loch Modan: One runs 150 yd away from Miran's escort: the lost check fails 309 and Miran comes back after 60 s (W2, MI1-MI3, MI14)",
        steps, 300, SETUP_WHY, TRASH_WHY_SHIP, {}, {"quests_rewarded": [302, 273, 454], "quests_absent": [309]}, [
            "Measures W2, MI1, MI2, MI3, MI14 (SHEET 5: Setup, Accept, Away, Back; Miran 8975, the quest 309). FALLBACKs: the hop to Miran, god mode, the reads (`.npc info`, "
            "`.npc aiinfo`, `.gps`, `.quest status`), and a `.go xyz` to the away spot (%s) or home only if a walk is blocked (SHEET decision 7). The accept, the run away and the "
            "walk back are a player's, on foot in two legs (a walk is at most 150 yd). One runs off at the accept + 4 s, north-east along the road while Miran walks south: "
            "the fail comes at the next 5 s check, about 25 s into his walk, before he reaches the Horde's three by point 3 (45 s in). The window of Back counts from the fail's clock: the quest log's event when the client gave one, else the read; that event comes 7-12 s after "
            "Miran's despawn on both modes, so his return (60 s after the despawn) lands at about f + 50, and the window is f + 35..91. "
            "KNOWN FAILS: none declared. The rows update 20261111220000 (SHEET 8.2 R1) is applied on every world, so every step is expected green on both modes. Module defects (SHEET 8.2) are recorded, not "
            "expect-failed. About 5 min. RERUN: Miran is back 60 s after the loss; run lm-excavation first on a world, then this card, then lm-shipment. Not covered: MI15-MI17."
            % FB_AWAY.replace(".go xyz ", "").rsplit(" ", 1)[0]])


# ---------------------------------------------------------------------------------------------------------------------------------------- lm-shipment
def card_shipment():
    S = step_marks(["Accept", "Path", "Ambush", "End", "Turn-in"])
    setup = setup_miran("Setup: god mode, one hop to Miran, his flags and faction before the accept and his AI class read (W2)")
    accept = accept_step()

    # Path: One follows Miran. The defence ticks turn One to his target on each tick (face): a swing refused on facing leaves the server's attack on and
    # the tracked swing state on, so nothing starts it again, and One never turned to the Cliff Lurker that killed Miran (C++ i2 round 2: `swing
    # refused: facing` 10:39:29.3, no hit of One's in the next 36 s, Miran dead at 10:40:20). Following Miran, the turn is to Miran, as the follow is.
    acts = [lua("trtDf = nil trtDN = 0 return 'lm defence armed'", "the follow tick's defence starts clean: no earlier target, no count"),
            until("trtkm(true) return GetTime() - trtAcc >= 40", every=1, mx=60, mk="p40", face=True,
                  c="One follows Miran (FollowUnit, a player's) to 40 s after the accept, and kills what Miran fights on the way, as the escort's player does")]
    acts += from_point("pm", MIRAN_AT[0], MIRAN_AT[1], "the escort has left the camp: One, following, stands away from Miran's spawn")
    acts += [lua("trtMoved = trtD ~= nil and trtD > 30 return 'lm moved=' .. tostring(trtMoved)", "the escort moved if One, who follows him, is more than 30 yd from the spawn")]
    acts += lread("mv", "return 'lm moved=' .. tostring(trtMoved)", "the premise of the step and of every later one: Miran walks the path")
    acts += [until("trtkm(true) return (GetTime() - trtAcc >= 90 and not UnitAffectingCombat('player')) or not trtMoved", every=1, mx=110, face=True,
                   c="One follows and defends Miran to 90 s after the accept (long before the ambush) and out of combat, so no swing of his runs into the "
                     "Ambush step (the Horde's three by point 3 and the lurkers by points 6-8 come about 45 and 60 s into the walk); a still Miran ends it at once")]
    acts += lread("pd", "return 'lm defended=' .. (trtDN or 0)", "a record, not judged: how many of Miran's foes One took on along the way")
    acts += lread("pq", "return 'lm qfail=' .. (trtQF and 'yes' or 'no') .. ' ' .. trtq('%s')" % QT_SHIP, "309 has not failed on the way (the quest log's event and its state)")
    chk = [E("lm moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walks: One, who follows Miran, stands more than 30 yd from his spawn 40 s after the accept; otherwise he stands (D4, rows) and the step cannot be judged"),
           F("lm qfail=yes", "lua", after=S["Path"], before="pqe",
             quote="the quest does not fail on the way: One follows Miran within the lost check's 100 yd (`esc:214-243`, `esc:307-327`); no quest-log event reads 309 as failed"),
           F("lm q=failed", "lua", after=S["Path"], before="pqe", quote="and the quest log does not read 309 as failed at the step's end"),
           MIRAN_ALIVE(S["Path"], "pqe", "the path's hostiles (the Horde's three by point 3, the Cliff Lurkers by points 6-8) did not kill him")]
    s_path = Step("Path", "One follows Miran along the road and kills what attacks him: 309 does not fail (MI3's walk goes on)", acts, chk, timeout=240)

    # Ambush: point 19.
    acts = [until("trtkm() return trtSay['510'] ~= nil or GetTime() - trtAcc > 215", every=1, mx=140, mk="amb",
                  c="One follows Miran to point 19, where he says 510: until the monster-say record holds it, at most 215 s after the accept (the walk is 336 yd, about 135 s)"),
            lua("trtAmb = GetTime() return 'lm amb clock'", "the clock of the ambush: the first tick that holds 510")]
    acts += lread("a5", "return trtsayat('510', trtAcc, 100, 200)", "MI5: 510 within acc + 100..200 s")
    acts += [until("trtkm() return GetTime() - trtAmb >= 4", every=0.5, mx=40, mk="amb4", c="One goes on following to 4 s after the ambush, the window of the raiders' first moves")]
    acts += lread("a6", "return trtsayat('1936', trtSay['510'], -1, 4) .. ' spk=' .. tostring(trtSpk['1936'])", "MI7: 1936 in the record within 4 s of 510, and its speaker")
    acts += lread("a8", "return trtn('512')", "a record, not judged (MI8): how many 512 lines were heard (Dwarvish reaches a Human garbled)")
    acts += [lua("AssistUnit('Miran') trtNone = 0 trtNone1 = nil trtIR = nil return 'lm assist'", "a player's assist of Miran's fight with the raiders"),
             A({"melee": True}, "One holds melee with the raider he has selected, as a player does: turned to it and within reach (the raiders run 14 yd to Miran)"),
             until("return trtft({'%s'})" % RAIDER, every=0.5, mx=160, mk="k",
                   c="One selects a raider, the hold walks him in and he starts his swing once in reach, until both raiders are dead (the second death's event, "
                    "else 4 empty ticks), at most 80 s"),
             lua("trtK = trtRK or trtNone1 or GetTime() return 'lm k clock'", "the clock of the second raider's death: the chat line's event, else the first empty tick"),
             A({"melee": False}, "One lets the melee go and stops swinging before he follows Miran again")]
    acts += [until("trtkm() return GetTime() - trtK >= 9", every=0.5, mx=34, mk="k4", c="One follows Miran again; the 511 window ends at k + 8")]
    acts += lread("k5", "return trtsayat('511', trtK, -3, 8)", "MI10: 511 within k - 3 .. k + 8 s")
    acts += [until("trtkm() return GetTime() - trtK >= 10", every=0.5, mx=24, mk="k8", c="One goes on following to 10 s after the second death")]
    chk = [E("lm moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walked in the Path step (otherwise there is no point 19 to reach and the step cannot be judged; D4, rows)"),
           MIRAN_ALIVE(S["Ambush"], "k8", "the raiders and anything on the way to point 19 did not kill him"),
           E("lm say510=ok", "lua", after="a5", before="a5e", mn=1,
             quote="MI5: at point 19 Miran says 510, \"Help! I've only one hand ...\" (`lm:81`, broadcast text 510, `bt:49`; benilla's text unverified): the monster-say record holds it "
                   "100 to 200 s after the accept (336 yd at 2.5 yd/s is about 135 s; FALLBACK window, lab point 2); D4: rows have no path"),
           E("seen %d " % RAID_E, "wire", after=S["Ambush"], before="amb4", mn=2, per_unit=True,
             quote="MI6: at point 19 two Dark Iron Raiders appear at the two spots about 14 yd ahead (`lm:82-83`, `lm:55-59`, `TemporarySummon.cpp:39-48`): two wire `seen %d ` from the "
                   "step's start to 4 s after 510; D4: rows summon none (R1)" % RAID_E),
           E("lm say1936=ok", "lua", after="a6", before="a6e", mn=1,
             quote="MI7: the first raider says 1936, \"Feel the power ...\" (`lm:105-107`): the record holds it within 4 s of 510; D4"),
           E("Raider", "lua", any_=["Dark Iron"], after="a6", before="a6e", mn=1,
             quote="MI7: and the speaker is a Dark Iron Raider (`lm:105-107`; the record's sender name, benilla's CHAT_MSG arg2, unverified until a first run); D4"),
           E("target %d -> %d" % (RAID_E, MIRAN_E), "wire", any_=["attack start by %d on %d" % (RAID_E, MIRAN_E), "melee by %d on %d" % (RAID_E, MIRAN_E)],
             after=S["Ambush"], before="amb4", mn=2, per_caster=True,
             quote="MI9: the raiders attack Miran (`lm:110`): each raider has Miran as its victim from the step's start to 4 s after 510, counted per raider: its wire "
                   "`target %d -> %d`, `attack start by %d on %d` or `melee by %d on %d` (they come into sight already on him, so the create packet carries the "
                   "victim and no attack start is sent: the first runs on both worlds); D4" % (RAID_E, MIRAN_E, RAID_E, MIRAN_E, RAID_E, MIRAN_E)),
           E("lm say511=ok", "lua", after="k5", before="k5e", mn=1,
             quote="MI10: when both raiders are dead Miran says 511, \"Send them on! ...\" (`lm:93-101`; R1: an EventAI death event on the raider): the record holds it within -3..+8 s of "
                   "the second death (k is the death event, or the first empty tick, up to 3 s late; the first runs: 4.1 and 5.2 s after the death); D4"),
           E(MOVE_WALK, "wire", after="k", before="k8", mn=1,
             quote="MI13: after the fight he walks back to where it began and on along the path (`esc:557-591`, `esc:371-433`): his wire move again from k to k + 10 s (End's 498 proves he "
                   "walked on); D4")]
    s_amb = Step("Ambush", "At point 19 Miran calls for help, two Dark Iron Raiders attack him and One kills them: Miran says 511 and walks on (MI5-MI7, MI9, MI10, MI13)",
                 acts, chk, timeout=420)

    # End: point 23.
    acts = [until("trtkm(true) return trtSay['498'] ~= nil or GetTime() - trtK > 75", every=1, mx=90, mk="h", face=True,
                  c="One follows Miran to point 23, where he says 498, and defends him as on the path: until the record holds it, at most 75 s after the second "
                    "raider's death"),
            lua("trtH = GetTime() return 'lm h clock'", "the clock of the end: the first tick that holds 498")]
    acts += lread("e5", "return trtsayat('498', trtK, 10, 70)", "MI11: 498 within k + 10..70 s")
    acts += [pick(MIRAN, every=0.5, mx=12), FACE,
             lua("CameraZoomOut(10) FlipCameraYaw(40) return 'zoom yaw'", "a face sets its own camera distance; out again right before the shot, the camera turned 40 degrees "
                 "round One so that his body does not hide Miran"), w(0.5),
             mark("mr"), A({"shot": "mr"}, "MI11: Miran at point 23 after his line (by eyes)"), lua("FlipCameraYaw(-40) return 'yaw back'", "the camera back behind One"),
             until("return GetTime() - trtH >= 2", every=0.5, mx=12, c="One waits to 2 s after 498: the quest log's and the server's read")]
    acts += lread("e3", "return trtq('%s')" % QT_SHIP, "MI11: the quest log's 309 at h + 2 or later (complete)")
    acts += status_read("es", Q_SHIP, "MI11: the quest as the server holds it at the end (COMPLETE, not rewarded)")
    acts += [until("return GetTime() - trtH >= 28", every=0.5, mx=70, mk="h28", c="One waits to 28 s after 498: Miran waits 30 s at point 23"),
             until("return GetTime() - trtH >= 43", every=0.5, mx=40, c="One waits to the end of the window (h + 42 s)")]
    chk = [E("lm moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort walked in the Path step (otherwise there is no end to reach and the step cannot be judged; D4, rows)"),
           MIRAN_ALIVE(S["End"], "h28", "to h + 28, before the path's end, where his despawn at point 24 may write one"),
           E("lm say498=ok", "lua", after="e5", before="e5e", mn=1,
             quote="MI11: at point 23 Miran says 498, \"Ah, here at last! ...\" (`lm:86-88`, broadcast text 498; benilla's text unverified): the monster-say record holds it 10 to 70 s "
                   "after the second raider's death (67.5 yd of walk is about 27 s); D6: rows have no path"),
           E("lm q=complete", "lua", after="e3", before="e3e", mn=1,
             quote="MI11: and the escort's player has 309 complete (`lm:86-88`, `GroupEventHappens`, `Player.cpp:15977`): the quest log reads it complete (isComplete 1) at h + 2 or later; "
                   "D6: nothing on rows completes the event quest"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_SHIP, "chat", after="es", before="ese", mn=1,
             quote="MI11: and the server holds 309 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D6"),
           EYES("mr", "MI11: Miran stands at point 23 at the excavation, by his end line; read by eyes"),
           E("gone %d" % MIRAN_E, "wire", after="h28", within=14, mn=1,
             quote="MI12: he waits 30 s at point 23, walks on to point 24 and the path ends (`swp` 30000 at 23, `esc:252-283`, `DisappearAndDie`): wire `gone %d` from h + 28 to h + 42 s "
                   "(the tap writes `gone` when the client's 2 s fade ends); D6" % MIRAN_E)]
    s_end = Step("End", "At point 23 Miran says 498, 309 completes for One and Miran is gone after 30 s (MI11, MI12)", acts, chk, timeout=260)

    # Turn-in: Ironband.
    acts = lread("tq0", "return trtq('%s')" % QT_SHIP, "the premise of the step: 309 is complete in the quest log")
    acts += [walk(IRON_STAND[0], IRON_STAND[1], "One walks to Prospector Ironband, 21 yd on from the path's last point (on foot)"), pick(IRONBAND, every=0.5, mx=16), w(0.5)]
    acts += lread("iu", "return trtunit('Prospector Ironband', true)", "Ironband: alive, within 11 yd of One, out of combat")
    acts += [lua("trtR = nil return 'lm turn-in'", "no earlier run's reward clock is left"),
             click(IRON_G, "the player's click on Ironband opens his dialog (309's ender, `rel:436`)"), w(1)]
    acts += lread("di", "return trtdlg()", "a record, not judged: the dialog's first quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % QT_SHIP, every=2, mx=12, mk="r",
                   c="the player works the dialog of 309 to the reward and takes the first choice (3217; the quest offers 3217 or 6188)"), w(2)]
    acts += lread("ti", "return 'lm item3217=' .. trtcount(3217)", "Q4: the bag after the turn-in (a bag scan: benilla's 1.12 API has no GetItemCount)")
    acts += status_read("ts", Q_SHIP, "Q4: the quest as the server holds it after the turn-in (rewarded)")
    acts += lread("tq", "return trtq('%s')" % QT_SHIP, "Q4: 309 is gone from the quest log")
    chk = [E("lm q=complete", "lua", after="tq0", before="tq0e", mn=1, premise=True,
             quote="309 is complete in the quest log before the turn-in (MI11); otherwise the step cannot be judged (D6, rows)"),
           unit_premise("iu", IRONBAND, "faction 57, `rel:436`", near=True),
           E("lm item3217=1", "lua", after="ti", before="tie", mn=1,
             quote="Q4: Ironband ends 309 with a choice of 3217 or 6188 (`rel:436`, `w0507:1292`): the first choice is taken, the bag holds one 3217"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_SHIP, "chat", after="ts", before="tse", mn=1, quote="Q4: and the server holds 309 as rewarded (`.quest status`)"),
           E("lm q=absent", "lua", after="tq", before="tqe", mn=1, quote="Q4: 309 is turned in and gone from the quest log")]
    s_turn = Step("Turn-in", "One turns 309 in at Prospector Ironband and takes the first choice (Q4)", acts, chk, timeout=120)

    steps = finish(setup, [accept, s_path, s_amb, s_end, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("lm-shipment", "Protecting-the-Shipment",
        "Loch Modan: One escorts Miran to the excavation: two raiders ambush the shipment at point 19, 309 completes at point 23 and Ironband rewards it (W2, MI1-MI3, MI5-MI7, MI9-MI13, Q4)",
        steps, 450, SETUP_WHY, TRASH_WHY_SHIP, {}, {"quests_rewarded": [302, 273, 454], "quests_absent": [309]}, [
            "Measures W2, MI1-MI3, MI5-MI7, MI9-MI13, Q4 (SHEET 5: Setup, Accept, Path, Ambush, End, Turn-in; Miran 8975, Ironband 8199, the quest 309). FALLBACKs: the hop, "
            "god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). The accept, the follow, the fight and the turn-in are a player's. Path follows Miran for 90 s "
            "(the ambush is 135 s in) and ends at once on a Miran that stands (a `.gps` read at 40 s); Ambush follows him to point 19 and ends its follow at the second raider's "
            "death; End's windows hang on the end line's mark h. On the path and on the last leg One kills what Miran fights (the Horde's Thragomm, Haren "
            "Swifthoof and Gradok 3-7 yd off the road by point 3, the Cliff Lurkers by points 6-8), as the escort's player does; the fights hold Miran's walk "
            "back by a few seconds each and a death of his makes Path, Ambush and End cannot-judge (premise). The card's own fight, the raiders', holds "
            "melee (`melee`), so a lost swing there is the card's. The windows come from the path (`swp`): 336 yd to point 19 and 67.5 yd more to point 23 at 2.5 yd/s, the "
            "fight and the 30 s wait; FALLBACK windows, narrowed from the first C++ run (lab point 2). KNOWN FAILS: none declared. "
            "The rows update 20261111220000 (SHEET 8.2 R1) is applied on every world, so every step is expected green on both modes. Module defects (SHEET 8.2) are recorded, not expect-failed. MI8's raider lines and the flights (MI19) are "
            "recorded, not judged. About 7.5 min. RERUN: Miran is gone 60 s after the path's end; run lm-excavation first on a world, then lm-shipment-lost, then this card. Not "
            "covered: MI4, MI15-MI18."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Loch-Modan/lm_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Loch-Modan/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Lead faction: One (Alliance): the quests are Alliance only, the NPCs Ironforge's.")
    L.append("# Plays like a player: the quest dialogs, the walk-ins, the follow, the fights, the run away and the turn-ins where the flow can be played; GM only for the setup "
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
    L.append('family = "lm"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Loch Modan"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-loch-modan/",')
    L.append("]")
    L.append('dungeon = "Loch Modan"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-loch-modan/", "rows:20261111220000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-loch-modan"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % LEAD)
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash, self.setup = "n/a", setup
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, timeout))


def main():
    card_excavation()
    card_lost()
    card_shipment()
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
