import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Westfall/wf_cards.py"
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

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import lead_reset  # noqa: E402


def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    setup.actions = lead_reset.actions(lua, w) + setup.actions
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





# ==== Westfall pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "wf_floor.tsv"), "test-cases/Westfall/wf_cards.py", check=CHECK_ONLY)

LEAD = "Pali"
DAPHNE = "Daphne Stilwell"
RAIDER = "Defias Raider"
D_E, R_E = 6182, 6180
D_G = 66979
Q_TOME, QT_TOME = 1651, "The Tome of Valor"  # the four quests of the chain carry one title; the log holds one of them at a time
Q_NEXT = 1652
D_AT = (-11482.3, 1557.41, 48.7058)  # Daphne's spawn 66979 (`cre`), respawn 45 s, an 18-point loop (`cm`)
# the first leg of her loop from her spawn point, as the wire prints it: a respawn starts the loop again here (both modes)
LOOP1 = "move %d walk to -11473.4 1557.7"
P4 = (-11461.0, 1526.6)  # point 4 of her path: she stands 5 s here ("pick up rifle")
P7 = (-11468.4, 1535.1)  # point 7: the first wave is sent; the spot Pali stands on for the waves
A_AT = (-11482.0, 1425.0)  # the way away: 132 yd from her spawn, on the hill north of the farm (the ground south of it drops to a lake)
MID_AT = (-11482.0, 1470.0)  # half way, 87 yd from her spawn
HOME_AT = (-11478.0, 1553.0)  # back at the farm, 5.6 yd from her spawn
AWAY_MIN = 115  # yd: a run that left Pali nearer than this to her spawn was not far enough beyond the lost check's 100 yd
FB_AWAY = FLOOR.go(0, A_AT[0], A_AT[1], 84.6, "away: 130 yd from Daphne's spawn, the hill north of the farm")
FB_HOME = FLOOR.go(0, HOME_AT[0], HOME_AT[1], 48.7, "home: the farm, by Daphne's spawn")
for (a, b, lo, hi) in [(A_AT, D_AT, 131, 133), (MID_AT, D_AT, 86, 89), (HOME_AT, D_AT, 5, 6.5)]:
    assert lo <= math.hypot(a[0] - b[0], a[1] - b[1]) <= hi, (a, b, math.hypot(a[0] - b[0], a[1] - b[1]))

CLS_DAPHNE = ("npc_daphne_stilwellAI", ["AggressorAI", "CreatureEventAI"])

TXT = {  # the monster-say record: pattern (plain find) per broadcast text (female texts of `bt`, benilla's client: unverified)
    "2360": "To the house",
    "5269": "We showed that",
    "2369": "more down",
    "2358": "We won",
    "3090": "Meet me down by the orchard",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_WF = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} "
    # the record: monster says (the time of the first hearing, the count, the speaker), the `.gps` parse, the raiders' deaths
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then "
    "if string.find(tostring(arg1), 'Defias Raider dies', 1, true) then trtRD = (trtRD or 0) + 1 trtRL = GetTime() if trtRD >= 12 and not trtRK then trtRK = GetTime() end end "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtRD = 0 trtRK = nil trtRL = nil return 'watch' end "
    "function trtsaid(k) return trtSay[k] ~= nil end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'wf say' .. k .. '=none' end if not b then return 'wf say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'wf say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'wf say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    # a text as a plain yes / no, and the order of the wave lines with their times from the first raider (a record, not judged)
    "function trtyes(k) return 'wf said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') end "
    "function trtseq() local s = 'wf seq' for _, k in ipairs({ '5269', '2369', '2358' }) do s = s .. ' ' .. k .. '=' .. "
    "(trtSay[k] and trtW1 and string.format('%.1f', trtSay[k] - trtW1) or 'none') end return s end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'wf q=complete' elseif d == -1 then return 'wf q=failed' end return 'wf q=open' end end return 'wf q=absent' end "
    # a unit as Pali sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'wf unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'wf unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'wf unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the title of the open quest dialog (an unverified read of benilla's quest frames)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'wf dlg=' .. tostring(t) end "
    # the accept and the turn-in by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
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
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'wf abandon=yes' end end return 'wf abandon=none' end "
    # the follow tick: Daphne selected (a pick is a frame late), followed; true when within `r` yd by the client's own range (2 = 11.1, 3 = 9.9 yd)
    "function trtfd(r) if UnitName('target') ~= 'Daphne Stilwell' then TargetByName('Daphne Stilwell', true) return false end "
    "FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    # the click's reach: the client's service range is 5.56 yd, closer than any CheckInteractDistance range, so Pali follows on for `n` ticks inside 9.9 yd
    # (follow arrives at 3 yd and resumes at 4.5 yd behind a walking unit), then she is in reach
    "function trtnear(n) if trtfd(3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    # the escort's end as Pali sees it: the first tick that reads 1651 complete in the quest log is the clock trtH
    "function trtdone() if not trtH and trtq('" + QT_TOME + "') == 'wf q=complete' then trtH = GetTime() end return trtH ~= nil end "
    # point 4 by `.gps` on her: one read per tick, the last reply judged; two replies in a row within `r` yd of the point stop her there (the stand is 5 s)
    "function trtp4(x, y, r) if UnitName('target') ~= 'Daphne Stilwell' then TargetByName('Daphne Stilwell', true) return false end FollowUnit('target') "
    "if trtGX then local d = math.sqrt((trtGX - x) ^ 2 + (trtGY - y) ^ 2) trtDl = d if d <= r then trtNr = (trtNr or 0) + 1 else trtNr = 0 end "
    "if trtNr >= 2 then trtP4 = GetTime() return true end end trtGX = nil trtGY = nil trtGZ = nil SendChatMessage('.gps', 'SAY') return false end "
    # one tick of the waves' fight: a living raider within 28 yd (the client's range 4) selected, hostile, the swing started at each pick within 9.9 yd and
    # started again while no blow of Pali's (a hit or a miss in the combat log) has named a raider for 4.5 s, at most once in 2.5 s: in w1-20261114-143952
    # the swing sent at the third death was lost with the server's stop of the old one, and Pali stood 100 s by the fourth raider without a swing
    # (in i2-20261114-144251 14 s). The hits on Daphne are summed from the combat log: at 160 (30 % of her 532) the lab's FALLBACK blow
    # (`.aoedamage 20000 40`, the player's valid targets only: Daphne is friendly) ends the fight around her, at most once in 5 s, because the lab
    # character cannot hold five raiders off her (i2-20261114-144251: hits of 36 every 0.2 s killed her while Pali killed one in 5 s);
    # (a death is the combat log's "Defias Raider dies." only: a kill of Pali's also prints "You have slain Defias Raider!", and in
    # i2-20261114-150139 the two lines of each of the seven kills counted 14, so the fight ended before the third wave)
    # true at the twelfth death (the combat log's event), at the escort's end (a raider that vanished alive is never a death), or when 150 s have passed
    # since the first raider. The pick is the nearest enemy, never by name: a pick by name takes the nearest corpse too, and in w1-20261114-140538 and
    # i2-20261114-140810 the tick re-picked the first dead raider every 0.5 s while the others killed Daphne. Life is read by health (a lying unit
    # reads dead), and a new pick restarts the swing (the swing ends with its target's death)
    "function trtfr() if not trtRF then trtRF = CreateFrame('Frame') for _, e in ipairs({'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES', "
    "'CHAT_MSG_COMBAT_CREATURE_VS_CREATURE_HITS'}) do trtRF:RegisterEvent(e) end trtRF:SetScript('OnEvent', function() local m = tostring(arg1) "
    "if event == 'CHAT_MSG_COMBAT_CREATURE_VS_CREATURE_HITS' then if string.find(m, 'Daphne Stilwell for', 1, true) then "
    "local _, _, d = string.find(m, 'for (%d+)') trtDH = (trtDH or 0) + (tonumber(d) or 0) end "
    "elseif string.find(m, 'Defias Raider', 1, true) then trtHR = GetTime() end end) end "
    "if (trtDH or 0) >= 160 and GetTime() - (trtAoe or 0) >= 5 then trtDH = 0 trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('.aoedamage 20000 40', 'SAY') end "
    "if (trtRD or 0) >= 12 then trtK = trtRK or GetTime() return true end "
    "if trtdone() then trtK = GetTime() return true end "
    "if not trtW1 or GetTime() - trtW1 > 150 then trtK = GetTime() return true end "
    "local function ok() return UnitExists('target') and UnitName('target') == 'Defias Raider' and UnitCanAttack('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4) end "
    "if not ok() then trtFs = nil trtHR = nil TargetNearestEnemy() if not ok() then ClearTarget() return false end end "
    "if CheckInteractDistance('target', 3) and (not trtFs or (GetTime() - (trtHR or 0) >= 4.5 and GetTime() - (trtSwT or 0) >= 2.5)) then "
    "trtFs = true trtSwT = GetTime() AttackTarget() end return false end "
    "trtNr = 0 trtNc = 0 return 'wf helpers'")

GM_OFF = [say(".gm off", "Pali is a player again: the accepts, the follow, the fights, the run away and the turn-ins are a player's"), w(1),
          say(".gm visible on", "Pali is visible first: a unit sees Pali as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names Pali: `.quest status` / `.gps` take the server's selection, Pali")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-westfall loaded: Daphne's escort AI and the accept hook of quest 1651, her "
    "waves of Defias Raiders, the end that completes the quest and blinks her home, the 1652 hook) and on a rows world (rows run: i3 / w1, the module not "
    "loaded: Daphne is an AggressorAI that walks her farm loop and does nothing at the accept, 1651 is an event quest nothing completes, until the rows "
    "package of SHEET 8.2 R1 is applied). The world picks the mode; the card neither cleans nor switches it, and the Setup records her AI class as the "
    "world proof (W2). Lead faction: Pali (Alliance): the quests are Paladin and Alliance only (RequiredClasses 2, RequiredRaces 589), Daphne is an "
    "Alliance NPC (faction 231) and Westfall is a Human zone; a Horde lead could take none of the quests. The lead is Pali, the Human Paladin: One is a "
    "Warrior, and to him Daphne has no quest (her status is none), so the client gives her no Speak cursor and a click on her has no service. God mode keeps Pali alive (the lead keeps "
    "`.god on` for the whole card). Quote keys: wf = modules/mod-zone-westfall/src/westfall.cpp, ldr = its loader, esc = src/game/AI/ScriptedEscortAI.cpp, "
    "w0510 = sql/database_updates/world/20260510092659_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, w0516 = the chain's "
    "prerequisite update, rel = sql/database_updates/world/20260507184157_world.sql, cre = sql/base/tw_world_creature.sql, cm = the creature_movement "
    "rows of 66979, swp = sql/base/tw_world_script_waypoint.sql, aie = the creature AI events of the raiders, bt = sql/base/tw_world_broadcast_text.sql:49; the rows "
    "of SHEET 1 (W, DA, WV, Q, H) are cited in the quotes. Setup is the shortest legal way to the subject: one hop, god mode, the premises and the AI "
    "read; the accepts, the follow, the fights, the run away, the walk back and the turn-ins are a player's, GM off. A quest's server state is read by "
    "`.quest status` (never `.quest complete` as a premise: it leaves spell-cast counters at 0), the client's `isComplete` beside it. The speakers' lines "
    "as benilla shows them and the dialogs' texts are unverified until a first run, so the monster-say record matches a plain word of each text. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not and the client drops it at the next "
    "visibility pass, `GameObject.cpp:1278-1284`). Every window hangs on a mark set inside its own step and ends inside it; a chat forbid has a "
    "`.gps` reply inside its window. The checks that read a clock window from a mark an `until` sets start 2 s before it (the mark is a moment seen). "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The three cards use Daphne, so on one world they run one after the other: "
    "wf-tome-lost first (it ends with her home and 1651 failed and abandoned), then wf-tome (it ends with her blinked home by the 1652 accept), then wf-tome-group. "
    "`depends` holds the module, the runner and the rows updates: R1 (20261114170000), the group's lost check and the escort state (20261117040000), the blinks "
    "at once (20261117050000).")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the farm), god mode, the premises and the AI read"
TRASH_WHY = ("nothing hostile stands within 120 yd of the farm (the nearest are the Skeletal Miners 623-626, 122-140 yd north of her spawn, respawn 900 s; the "
             "raiders' hill and their path down are clear of spawns; the hill north to the away spot has none within 60 yd of it), and every hostile the "
             "card meets (the Defias Raiders she summons) is a subject; a level 60 draws no aggro from anything else near the farm")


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
    Pali selects herself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: Pali herself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2)]


def status_read(tag, qid, what):
    """The server's own quest state: Pali selects herself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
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


def pick_daphne(every=0.5, mx=16):
    return [pick(DAPHNE, every=every, mx=mx), w(0.5)]


def near_click(what, click_c):
    """The player's way to a click on Daphne: selected, followed into the client's 9.9 yd and on for 2 s more (five ticks inside 9.9 yd), so she is
    within the 5.56 yd the client's quest-giver cursor needs (follow arrives at 3 yd behind her), then the click."""
    return pick_daphne() + [
        lua("trtNc = 0 return 'wf near armed'", "the follow's tick count starts afresh"),
        until("return trtnear(5)", every=0.5, mx=80,
              c="Pali follows Daphne%s (FollowUnit, a player's) until she has been within 9.9 yd of her for five ticks in a row (2 s of follow: the client's "
                "service range is 5.56 yd, and follow closes to 3 yd), at most 40 s: she walks her loop, one stop at a time is not guaranteed (lab point 2)" % what),
        click(D_G, click_c), w(1)]


def unit_gps(tag, x, y, near, what):
    """`.gps` on the selected unit (it answers with the unit's own place), its distance (2D) to a point as 'wf <tag> ok|off'."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY) then return 'wf %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if d <= %d then return 'wf %s ok d=' .. string.format('%%.1f', d) end return 'wf %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, near, tag, tag), what),
            w(1), mark(tag + "e")]


def from_point(tag, x, y, why):
    """Pali's distance to a point (2D) as trtD, read by `.gps` on herself (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "Pali's own place: the `.gps` reads the selection, Pali"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: Pali's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'wf %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'wf %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring Pali there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'wf %s=fallback' end return 'wf %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


def DAPHNE_ALIVE(after, before, why):
    """The escort's premise: Daphne did not die in the window (a dead Daphne fails 1651 and ends the path)."""
    return F("hp- %d 0/" % D_E, "wire", after=after, before=before, premise=True,
             quote="Daphne is alive: no wire `hp- %d 0/` from the mark to the window's end (%s); otherwise the escort is over and the step cannot be judged" % (D_E, why))


def setup_daphne(text):
    """The Setup of both cards: god mode, the hop to Daphne, her premises (DA2's start), the W2 read, GM off, and a wire forbid on raiders."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_WF, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and fight ticks"),
            lua("return trtwatch()", "the monster-say record, the raiders' deaths and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % D_G, "FALLBACK, setup: the one hop to Daphne at the farm (no game_tele names the place); she walks a loop, so the place is read, not assumed"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += pick_daphne()
    acts += [until("if trtfd(2) then return true end return false", every=0.5, mx=40,
                   c="Daphne walks her loop: if she is more than 11 yd from Pali (3D), Pali follows her until she is (lab point 2), at most 20 s; GM is off already, so the follow is a player's"), w(0.5)]
    acts += pick_daphne()
    acts += lread("v0", "return trtunit('%s')" % DAPHNE, "Daphne: alive, within 11 yd of Pali (3D, so on her level), out of combat")
    acts += npc_info("ni", "her flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected Daphne")
    acts += [lua("ClearTarget() return 'clear'", "the pick goes"), w(0.5)]
    acts += gps_probe("sg") + [mark("su")]
    chk = [E("wf unit=ok near idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Daphne is alive, within 11 yd of Pali and out of combat (faction 231 is friendly to the Alliance, `w0510:6887`); otherwise an earlier run's escort, a "
                   "pull or a corpse is there and the card cannot be judged"),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="at rest Daphne is a quest giver (npc flags 2, `w0510:6887`); otherwise an earlier run's escort is not over (she is back 45 s after its end) and the card cannot be judged"),
           E("Faction: 231.", "chat", after="ni", before="nie", mn=1, premise=True, quote="at rest Daphne has faction 231 (`w0510:6887`); otherwise cannot judge")]
    chk += aiinfo_checks("ai", CLS_DAPHNE, "Daphne", "AggressorAI from her template today (ai_name ''), CreatureEventAI from the rows package")
    chk.append(F("seen %d " % R_E, "wire", after="s0", before="su", premise=True,
                 quote="no Defias Raider is seen from the Setup's start to its end: nothing summons them before the accept (WV1); otherwise an earlier run's waves are "
                       "still there and the card cannot be judged; a `.gps` reply is inside the window"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def accept_step():
    """DA1-DA3: the accept by Daphne's own dialog (`.quest add` passes no giver, so no hook), then her flags and faction at acc+1 and 2360. The step is lean
    (it ends about acc + 4.5 s): point 4's 5 s stand can start at acc + 6 s, and the Run step must be reading her place by then; the server's INCOMPLETE is read
    in the Escort step, while the first wave walks down."""
    acts = [lua("trtAcc = nil trtQT = nil return trtwatch()", "the record is armed afresh at the accept (no earlier run's clock is left)")]
    acts += near_click("", "the player's click on Daphne opens her quest dialog (a quest giver with 1651 to give, `rel`)")
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % QT_TOME, every=2, mx=10, mk="acc",
                   c="the player presses Accept on 1651 \"The Tome of Valor\" (the clock trtAcc is the accept: the module's hook runs at it)"), w(0.5),
             hold_until("trtAcc", 1)]
    acts += npc_info("f1", "at the accept + 1 s: her npc flags and faction (GM mode stays off: the command asks the account's level)")
    acts += [hold_until("trtAcc", 3)]
    acts += lread("ap", "return (trtAcc and 'wf accept=pressed' or 'wf accept=none') .. ' ' .. trtsayat('2360', trtAcc, -1, 3) .. ' spk=' .. tostring(trtSpk['2360']) "
                        ".. ' ' .. trtq('%s')" % QT_TOME,
                  "DA1: the accept was pressed (the flow, not the dialog's text), 2360 in the monster-say record within acc - 1 .. acc + 3 s with its speaker (a record), "
                  "and the quest log's 1651")
    acts += [mark("ae")]
    chk = [E("wf accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="Daphne's dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the "
                   "accept was not played and the step cannot be judged"),
           E("wf q=open", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="1651 is in the quest log and neither complete nor failed after the accept (`w0507`, Paladin, Alliance, prerequisite 1650 rewarded by the Setup); otherwise the accept did not happen"),
           E("wf say2360=ok", "lua", after="ap", before="ape", mn=1,
             quote="DA1: at the accept she says 2360, \"To the house! Stay close to me, no matter what! I have my gun and ammo there!\" (`wf:385-390`, broadcast text 2360, `bt:49`; "
                   "benilla, unverified): the monster-say record holds it within acc - 1 .. acc + 3 s; D1: rows say nothing (R1)"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="DA2: at the accept her npc flags go to 0, so there is no second accept while she escorts (`wf:388`, `esc:513`): `.npc info` at the accept + 1 s says "
                   "\"npcFlags: 0.\"; D1: rows keep \"npcFlags: 2.\" (R1)"),
           E("Faction: 231.", "chat", after="f1", before="f1e", mn=1,
             quote="DA3: the accept changes no faction, 231 stays (`wf:377-403` sets none): `.npc info` at the accept + 1 s says \"Faction: 231.\"; equal on both")]
    return Step("Accept", "Pali accepts 1651 through Daphne's dialog: she says 2360, npc flags 0, faction 231 (DA1-DA3)", acts, chk, timeout=120)


def P_FLAGS0(tag="f1"):
    """The premise of every step after the accept: her npc flags are 0 (the escort started)."""
    return E("npcFlags: 0.", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the escort started: Daphne's npc flags are 0 at the accept + 1 s (the Accept step's read; DA2); otherwise (rows today) there is no escort to judge")


# ---------------------------------------------------------------------------------------------------------------------------------------- wf-tome-lost
def card_lost():
    S = step_marks(["Accept", "Away", "Back"])
    setup = setup_daphne("Setup: god mode, one hop to Daphne, her flags and faction before the accept and her AI class read (W2)")
    accept = accept_step()

    # Away: Pali runs 130 yd north, the lost check fails 1651.
    acts = [mark("a0"), walk(MID_AT[0], MID_AT[1], "DECISIONS 7: Pali runs north up the hill, first leg (on foot; a walk is at most 150 yd)"),
            walk(A_AT[0], A_AT[1], "the second leg: 130 yd from her spawn, over the lost check's 100 yd")]
    acts += from_point("ad", D_AT[0], D_AT[1], "the premise that Pali is beyond the lost check's 100 yd from her spawn")
    acts += fallback_go(FB_AWAY, "not trtD or trtD < %d" % AWAY_MIN, "away", "the walk did not bring Pali 115 yd off (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += from_point("ar", D_AT[0], D_AT[1], "the distance again after the fallback, if it went")
    acts += lread("aw", "return trtD and trtD > %d and 'wf ad away' or 'wf ad near'" % AWAY_MIN, "the distance from her spawn against the lost check's 100 yd")
    acts += [mark("l"), lua("trtL = GetTime() return 'wf l clock'", "the clock of the arrival away"),
             until("return trtq('%s') == 'wf q=failed'" % QT_TOME, every=1, mx=90, mk="f",
                   c="the lost check runs every 5 s while she is out of combat (`esc:307-349`): until 1651 reads failed (it mostly has already, on the way), at most 90 s after the "
                     "arrival (should the first wave's raiders reach her before Pali is 100 yd off, the check waits for their fight's end)")]
    acts += lread("qf", "return trtq('%s')" % QT_TOME, "DA20: the quest log's 1651 after the lost check")
    acts += [w(1)] + status_read("fs", Q_TOME, "DA20: the quest as the server holds it after the loss (FAILED)")
    chk = [P_FLAGS0(),
           E("wf ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="Pali stands farther than %d yd (2D) from her spawn after the run (130 yd; her path keeps her at the farm): beyond the lost check's 100 yd (`esc:307-349`); "
                   "otherwise cannot judge" % AWAY_MIN),
           E("wf q=failed", "lua", after="qf", before="qfe", mn=1,
             quote="DA20: Pali is more than 100 yd from her and she is out of combat, so the lost check (every 5 s) fails 1651 (`esc:307-349`, `wf:344-348`, `Player.cpp:15994`): the "
                   "quest log reads it failed (isComplete -1) at most 90 s after Pali's arrival away; D7: rows have no lost check (R1)"),
           E("Quest ID: %d - [FAILED]" % Q_TOME, "chat", after="fs", before="fse", mn=1,
             quote="DA20: and the server holds 1651 as FAILED (`.quest status`, `Commands.cpp:4276`)")]
    s_away = Step("Away", "Pali runs 130 yd north away from the escort: the lost check fails 1651 (DA20)", acts, chk, timeout=200)

    # Back: she is home with the quest giver flag.
    acts = lread("bq", "return trtq('%s')" % QT_TOME, "the premise: 1651 failed in the Away step")
    acts += [walk(MID_AT[0], MID_AT[1], "the player walks back to the farm, first leg"),
             walk(HOME_AT[0], HOME_AT[1], "the second leg: the farm, 5.6 yd from her spawn")]
    acts += from_point("hm", HOME_AT[0], HOME_AT[1], "the place of the reads")
    acts += fallback_go(FB_HOME, "not trtD or trtD > 15", "home", "the walk did not bring Pali to the farm (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += [mark("b"), until("return trtfd(2) or GetTime() - trtL > 200", every=1, mx=120,
                              c="Pali follows Daphne until she is within 11 yd of her (she walks her loop again), at most 120 s"), w(0.5)]
    # On C++ the lost check's reset leaves her dead at home for her spawn time (45 s) although the escort asked for an instant respawn:
    # i2-20261114-140313 read her at 14:07:26 with health 0 and "SpawnTime: Full:45s Remain:9s", 35 s after the fail. A player sees her
    # come back with the quest mark; the card waits for that (re-picked each tick: the respawn recreates her at the client), at most 75 s
    acts += [until("if UnitName('target') ~= 'Daphne Stilwell' or UnitHealth('target') <= 0 then TargetByName('Daphne Stilwell', true) end "
                   "return UnitName('target') == 'Daphne Stilwell' and UnitHealth('target') > 0", every=1, mx=75,
                   c="Pali waits by the farm until Daphne is alive again (her respawn after the reset), at most 75 s"), w(1.0)]
    acts += pick_daphne()
    acts += npc_info("f2", "DA20: her npc flags after the fail (GM mode stays off)")
    acts += [mark("ib"), say(".npc aiinfo", "FALLBACK, a GM read: a record, not judged: her AI lines after the escort ended (State=0x0 expected on C++)"),
             wait_for("chat", "AIName: ", 20, after="ib"), w(0.5), mark("ibe")]
    acts += gps_probe("bg") + [mark("bge")]
    acts += [lua("return trtabandon('%s')" % QT_TOME, "cleanup, not judged: the failed 1651 is abandoned, so a rerun starts clean"), w(2)]
    chk = [E("wf q=failed", "lua", after="bq", before="bqe", mn=1, premise=True,
             quote="the quest failed in the step before; otherwise the escort never ran and the step cannot be judged"),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1,
             quote="DA20: after the fail she is home and a quest giver again (npc flags 2, the respawn restores the template, `esc:316-349`, `esc:180-195`); D7: rows have no lost check (R1)"),
           F("seen %d " % R_E, "wire", after="b", before="bge",
             quote="WV10: no Defias Raider is seen after Pali's walk back: the ones listed at the fail went in 2 s (`wf:105-122`, `esc:316-349`); the wave of point 7 was already sent if she "
                   "reached it first; a `.gps` reply is inside the window; D7")]
    s_back = Step("Back", "Pali walks back to the farm: Daphne is home with npc flags 2, no raider is left (DA20, WV10)", acts, chk, timeout=300)

    steps = finish(setup, [accept, s_away, s_back])
    assert [s.name for s in steps[1:]] == list(S)
    add("wf-tome-lost", "The-Tome-of-Valor",
        "Westfall: Pali runs 132 yd away from Daphne's escort: the lost check fails 1651 and she is home with npc flags 2 (W2, DA1-DA3, DA20)",
        steps, 150, SETUP_WHY, TRASH_WHY, {}, [
            "Measures W2, DA1, DA2, DA3, DA20, WV10 (SHEET 5: Setup, Accept, Away, Back; Daphne 66979, the quest 1651). FALLBACKs: the hop to her, god mode, the reads (`.npc info`, "
            "`.npc aiinfo`, `.gps`, `.quest status`), and a `.go xyz` to the away spot (%s) or home only if a walk is blocked (SHEET decision 7). The accept by her own dialog, the "
            "follow, the run away and the walk back are a player's, on foot in two legs. Pali runs off right after the accept's reads (acc + 4.5 s) while she runs for the hut: "
            "the fail comes at the next 5 s check after Pali passes 100 yd, long before the first wave's raiders (sent at point 7, about acc + 13 s) walk the 96 yd down to her "
            "(about acc + 50 s). The lost check is judged by the quest log (isComplete -1) and the server (`.quest status`); no `wait_for` waits for a line one mode may never "
            "produce. No chat forbid stands in the Away step: Pali is beyond any say's range there, so a silence would prove nothing. WV10 is a forbid on `seen 6180` after the walk "
            "back, a record of any raider left; `.npc aiinfo` after the fail is recorded, not judged (State=0x0 on C++). KNOWN FAILS: none. Since the rows update "
            "20261114170000 (R1) every judged step is expected green on both modes, the C++ worlds and the rows worlds (i3, w1); DA3 is green on both."
            " Module defects 2-9 (SHEET 8.2) are notes: no clause reads them. About 2.5 min. RERUN: she is back at once after the fail, so wf-tome "
            "can follow on the same world; run this card first. Not covered: DA21, DA22 (U rows)."
            % FB_AWAY.replace(".go xyz ", "").rsplit(" ", 1)[0]])


# ---------------------------------------------------------------------------------------------------------------------------------------- wf-tome
def card_tome():
    S = step_marks(["Accept", "Run", "Escort", "Turn-in", "Next"])
    setup = setup_daphne("Setup: god mode, one hop to Daphne, her flags and faction before the accept and her AI class read (W2)")
    accept = accept_step()

    # Run: Pali follows her to point 4, where she stands 5 s.
    acts = [lua("trtP4 = nil trtNr = 0 trtDl = nil trtGX = nil trtGY = nil trtGZ = nil return 'wf run armed'", "no earlier read of her place is left")]
    acts += pick_daphne()
    acts += [until("return trtp4(%.1f, %.1f, 2)" % P4, every=1, mx=30, mk="p4",
                   c="DA4: Pali follows her (FollowUnit) and reads her place by `.gps` every second: two replies in a row within 2 yd of point 4 (the 5 s stand, `swp`); the first move "
                     "comes 2.5 s after the accept, the stand about acc + 6 .. 11 s; at most 30 s from the step's start")]
    acts += lread("p4r", "return trtP4 and 'wf p4=ok d=' .. string.format('%.1f', trtDl or -1) or 'wf p4=none d=' .. string.format('%.1f', trtDl or -1)",
                  "DA4: the two replies within 2 yd of point 4, her last read distance")
    acts += [mark("p4s"), A({"shot": "p4s"}, "DA7: Daphne at point 4 with the rifle out (by eyes); the step ends here, before the first wave is sent at point 7 (the stand's end + 1.7 s)")]
    chk = [E("wf p4=ok", "lua", after="p4r", before="p4re", mn=1,
             quote="DA4: she runs the points of `script_waypoint` 6182 from her place on the loop and stands 5 s at point 4 (`wf:388` `Start(true, ...)`, `esc:30`, `esc:505-510`, "
                   "`swp` 5000 at 4, \"pick up rifle\"): two `.gps` replies a second apart within 2 yd of (%.1f, %.1f); D2: rows keep her loop, which has no stops (R1)" % P4),
           EYES("p4s", "DA7: the rifle display 20728 in the ranged slot at point 4, sheath ranged (`wf:136-142`); read by eyes; D2")]
    s_run = Step("Run", "Pali follows Daphne to point 4: she stands there 5 s (DA4, DA7)", acts, chk, timeout=90)

    # Escort: the waves at points 7, 8 and 9, 3090 at point 11, the end at point 17, the raiders gone. Pali step: the end can come while the last raiders'
    # corpses still lie (they go 30 s after death), so a window that crossed a step's end would be clipped.
    p4ok = E("wf p4=ok", "lua", after="p4r", before="p4re", mn=1, premise=True,
             quote="she stood at point 4 in the Run step (the escort runs); otherwise (rows today) there are no waves and the step cannot be judged")
    acts = [lua("trtW1 = nil trtK = nil trtH = nil trtRD = 0 trtRK = nil trtRL = nil trtFs = nil trtHR = nil trtSwT = nil trtDH = 0 trtAoe = nil trtAoeN = 0 "
                "return 'wf waves armed'",
                "the first raider's clock, the death count, the last death's clock and the end's clock are clear"),
            walk(P7[0], P7[1], "DA11 / WV1: Pali stops following and stands by point 7, where the first wave is sent (on foot, 11 yd)"),
            until("if UnitName('target') == '%s' then trtW1 = trtW1 or GetTime() return true end TargetByName('%s', true) return false" % (RAIDER, RAIDER),
                  every=0.5, mx=80, mk="w1",
                  c="WV1: Pali waits for the first raider, selected by name: the first sighting is the mark w1 (the wave is sent at point 7, about 2 s after the stand at "
                    "point 4 ends), at most 40 s")]
    acts += status_read("qs", Q_TOME, "the quest as the server holds it during the escort (INCOMPLETE); the first wave needs about 30 s to walk down")
    acts += [pick(RAIDER, every=0.5, mx=16), w(0.5),
             A({"melee": True}, "Pali holds melee with the raider she has selected, as a player does: turned to it and within reach (they come down the hill to her)"),
             until("return trtfr()", every=0.5, mx=340, mk="k3",
                   c="Pali selects the nearest living raider within 28 yd and swings (once per pick, within 9.9 yd), until twelve raiders are dead (the combat log's death lines), the escort ends (a raider that vanished "
                     "alive is not counted), or 150 s after the first raider"),
             lua("trtK = trtK or trtRK or GetTime() return 'wf k3 clock'", "the clock of the fight's end: the twelfth death's event, else the tick that ended it"),
             A({"melee": False}, "Pali lets the melee go and stops swinging")]
    acts += pick_daphne()
    acts += [until("trtfd(2) return trtsaid('3090') or trtdone() or not trtW1 or GetTime() - trtK > 120", every=1, mx=140, mk="p11",
                   c="Pali follows Daphne again (FollowUnit); until the record holds 3090, \"Meet me down by the orchard ...\" (point 11, `wf:172-177`), or the escort ended, at "
                     "most 120 s after the fight (a FALLBACK window: she may walk on while raiders still walk down, SHEET 7.1)")]
    acts += lread("b3", "return trtsayat('3090', trtW1, 38, 300) .. ' spk=' .. tostring(trtSpk['3090']) .. ' ' .. trtseq()",
                  "DA11: 3090 in the monster-say record 38 .. 300 s after the first raider, its speaker; a record, not judged: the wave lines' order")
    acts += [until("return not trtSay['3090'] or GetTime() - trtSay['3090'] >= 8 or trtdone()", every=0.5, mx=24,
                   c="DA12: Pali follows to 8 s after 3090, where she has put the rifle away (point 13)"),
             mark("p11s"), A({"shot": "p11s"}, "DA12: Daphne at point 13 with the rifle put away and the emote (by eyes)")]
    acts += [until("trtfd(2) return trtdone() or not trtW1 or GetTime() - (trtSay['3090'] or trtK) > 150", every=1, mx=170, mk="h",
                   c="Pali follows Daphne to point 17 (11 yd from her spawn, `swp`): until the quest log reads 1651 complete (the clock trtH, the first such read), at most "
                     "150 s after 3090 (the walk from point 11 is about 21 s: 37 yd at her walk and the 5 s at point 13)"),
             lua("trtH = trtH or GetTime() return 'wf h clock'", "the end's clock stays the first read of 1651 complete")]
    acts += pick_daphne()
    acts += [lua("trtGX = nil trtGY = nil trtGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark("dg"),
             say(".gps", "FALLBACK, a GM read: DA14, the respawned Daphne's place, the first read after the end"), wait_for("chat", "X: ", 20, after="dg"), w(0.5),
             lua("if not (trtGX and trtGY) then return 'wf dg noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) local t = GetTime() - trtH "
                 "if d <= 9.5 and t <= 4.5 then return 'wf dg ok d=' .. string.format('%%.1f', d) .. ' t=' .. string.format('%%.1f', t) end "
                 "return 'wf dg off d=' .. string.format('%%.1f', d) .. ' t=' .. string.format('%%.1f', t)" % (D_AT[0], D_AT[1]),
                 "DA14: her distance (2D) from her spawn and the seconds since the end's read"),
             w(1), mark("dge")]
    acts += npc_info("n3", "DA15: her npc flags after the respawn (GM mode stays off)")
    acts += lread("hq", "local d = trtSay['3090'] and (trtH - trtSay['3090']) return trtq('%s') .. ' ' .. (d and (string.format('wf h=%%s', (d >= 15 and d <= 150) "
                        "and 'ok' or 'off') .. string.format(' dt=%%.1f', d)) or 'wf h=nosay')" % QT_TOME,
                  "DA13: the quest log's 1651 complete, and the seconds from 3090 to the end's read (15 .. 150 s)")
    acts += status_read("hs", Q_TOME, "DA13: the quest as the server holds it at the end (COMPLETE, not rewarded)")
    acts += lread("wq", "return trtyes('5269') .. ' ' .. trtyes('2369') .. ' ' .. trtyes('2358')", "WV8: the wave lines of the record: 5269, 2369 and 2358 heard or not")
    acts += lread("ws", "return trtseq() .. ' deaths=' .. tostring(trtRD or 0) .. ' aoe=' .. tostring(trtAoeN or 0) .. ' lines=' .. tostring((trtCnt['5269'] or 0) + (trtCnt['2369'] or 0) + (trtCnt['2358'] or 0))",
                  "WV9 / item 1: a record, not judged: the order of the wave lines with their seconds from the first raider, the raiders' deaths read")
    acts += [until("return GetTime() >= math.max(trtH + 5, (trtRL or trtK) + 34)", every=0.5, mx=140,
                   c="WV6: Pali stands to 34 s after the last death and 5 s after the end: a corpse goes 30 s after its death (`TemporarySummon.cpp:50-66`), the raiders "
                     "still alive at the end in 2 s (`wf:105-122`)")]
    acts += gps_probe("wg") + [mark("wh")]
    chk = [p4ok,
           E("Quest ID: %d - [INCOMPLETE]" % Q_TOME, "chat", after="qs", before="qse", mn=1,
             quote="the server holds 1651 as INCOMPLETE while the escort runs (`.quest status`, `Commands.cpp:4276`)"),
           DAPHNE_ALIVE("s3", "p11s", "twelve raiders of level 17-18 did not kill her; the window ends before point 17, where her despawn sets her health to 0"),
           E("seen %d " % R_E, "wire", after="s3", within=13, mn=3, per_unit=True,
             quote="WV1: at point 7 three Defias Raiders appear on the hill (`wf:144-149`, `wf:214-224`): three wire `seen %d ` within 13 s of the step's start (point 7 comes about 1.7 s "
                   "after the stand at point 4 ends, SHEET: p4 + 4 .. p4 + 16); D3: rows summon none (R1)" % R_E),
           F("seen %d " % R_E, "wire", after="w1+3", within=10,
             quote="DA9 / WV2: the waits at points 7, 8 and 9 count only out of combat (`swp` 15 s, `esc:248`): no second wave comes in w1 + 3 .. w1 + 13 s, the first wave's own "
                   "raiders having been seen long before; D3 (R1)"),
           E("seen %d " % R_E, "wire", anchor="seen %d " % R_E, after="w1+5", within=4, mn=4, mx=4, per_unit=True,
             quote="WV2 / DA9: at point 8 four more raiders appear (`wf:150-157`, `wf:226-236`), at least 15 s after the first wave (the wait at point 7): four wire `seen %d ` "
                   "together, from the first sighting after w1 + 5 s (the forbid above keeps w1 + 3 .. 13 free, so that sighting is the second wave's); D3 (R1)" % R_E),
           F("seen %d " % R_E, "wire", anchor="seen %d " % R_E, after="w1+5", plus=4, within=9,
             quote="DA9: and the third wave is not sent within 14 s of the second (the wait at point 8 is 15 s): no sighting from the second wave's first + 4 s to + 13 s; D3 (R1)"),
           E("seen %d " % R_E, "wire", anchor="seen %d " % R_E, after="w1+5", plus=14, within=46, mn=5, per_unit=True,
             quote="WV3: at point 9 five more raiders appear (`wf:158-163`, `wf:238-248`): five wire `seen %d ` in the second wave's first + 14 .. + 60 s; D3 (R1)" % R_E),
           E("attack start by %d on " % R_E, "wire", after="w1", within=60, mn=1,
             quote="WV4: the first wave's raiders attack, by their own aggro or hers (no attack order, `wf:220-222`): a wire `attack start by %d on ` in w1 .. w1 + 60 s, the "
                   "target and the delay from `seen` recorded in the wire log (the gait, item 1: walking raiders take about 30 s to reach her); D3" % R_E),
           E("attack start by %d on " % R_E, "wire", anchor="seen %d " % R_E, after="w1+5", within=60, mn=1,
             quote="WV4: the second wave's raiders attack: a wire `attack start by %d on ` in the second wave's first .. + 60 s; D3" % R_E),
           E("attack start by %d on " % R_E, "wire", anchor="seen %d " % R_E, after="w1+5", plus=14, within=60, mn=1,
             quote="WV4: the third wave's raiders attack: a wire `attack start by %d on ` in the second wave's first + 14 .. + 74 s; D3" % R_E),
           E("Stilwell's Shoot", "combat", any_=["Stilwell casts Shoot"], after="w1", before="k3", mn=1,
             quote="DA18: in the fight she shoots beyond 5 yd at every attack timer (`wf:350-374`, `Unit.cpp:8182-8250`, spell 6660 Shoot): at least one \"Daphne Stilwell's Shoot\" "
                   "line in the combat log from w1 to the fight's end (the form is a lab point, SHEET 7.6; the count is recorded); D6: rows chase and melee (R1)"),
           E("wf say3090=ok", "lua", after="b3", before="b3e", mn=1,
             quote="DA11: at point 11 she says 3090, \"Meet me down by the orchard--I just need to put my gun away.\" (`wf:172-177`, broadcast text 3090, `bt:49`; benilla, unverified): the "
                   "record holds it 38 to 300 s after the first raider (the waits at points 7, 8 and 9 are 40 s out of combat; SHEET: k3 .. k3 + 40 s, but she walks on in a "
                   "fight, so 3090 may come before the last death); D2: rows keep her loop (R1)"),
           EYES("p11s", "DA12: at point 13 the default equipment, sheath unarmed, the \"use standing\" emote (`wf:178-185`); read by eyes; D2"),
           E("wf q=complete", "lua", after="hq", before="hqe", mn=1,
             quote="DA13: at point 17 the escort's player has 1651 complete (`wf:186-191`, `GroupEventHappens`, `Player.cpp:15977`): the quest log reads it complete (isComplete 1); D5: "
                   "nothing on rows completes the event quest (R1)"),
           E("wf h=ok", "lua", after="hq", before="hqe", mn=1,
             quote="DA13: and it comes 15 to 150 s after 3090 (point 11 to point 17: 37 yd at her walk and the 5 s at point 13 are about 21 s; a fight still running pauses the "
                   "wait, SHEET: p11 + 10 .. 45 widened for it); D5"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_TOME, "chat", after="hs", before="hse", mn=1,
             quote="DA13: and the server holds 1651 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D5"),
           E(LOOP1 % D_E, "wire", after="h", within=4, mn=1,
             quote="DA14: then she is back at her spawn and her loop starts again from its first leg (`wf:192-193`, `Respawn()`): wire `%s` in h - 2 .. h + 4 s "
                   "(the end's read is up to a second late). The client sees no destroy and no create of her on either mode (C++ i2-20261114-151734, rows "
                   "w1-20261114-150136): the respawn only moves her; D5" % (LOOP1 % D_E)),
           E("wf dg ok", "lua", after="dg", before="dge", mn=1,
             quote="DA14: and the first read of her place after the end, at most 4.5 s after it, says within 9.5 yd of her spawn (%.1f, %.1f): her loop starts at once at her "
                   "walk (2.4 yd/s), 9.5 yd is about 4.4 s of it, while point 17 is 11 yd off (SHEET 6.2: 5 yd at h + 3.5 s widened for the loop); D5" % (D_AT[0], D_AT[1])),
           E("npcFlags: 2.", "chat", after="n3", before="n3e", mn=1,
             quote="DA15: after the respawn the quest giver flag is back, the template's (`Creature.cpp:2119-2235`, `esc:180-195`): `.npc info` says \"npcFlags: 2.\"; D5"),
           E("wf said5269=yes", "lua", after="wq", before="wqe", mn=1,
             quote="WV8: when the list of living raiders empties by a death she says the first flag's line, 5269, \"We showed that one!\" (`wf:270-292`, `bt:49`, benilla, unverified): the "
                   "monster-say record holds it at the read after the end, at least once from the first raider on; 2369 and 2358 may never come with overlapping waves "
                   "(item 2), so they are recorded, not judged; D4 (R1)"),
           E("gone %d " % R_E, "wire", after="w1", before="wh", mn=12, per_unit=True,
             quote="WV6: each raider goes 30 s after its last fight, alive or dead, corpses included (`wf:220`, `TemporarySummon.cpp:50-66`), and the ones alive at the end in 2 s "
                   "(`wf:105-122`): twelve distinct wire `gone %d ` from the first raider to 34 s after the last death and 5 s after the end; a raider gone alive is recorded "
                   "by the death count; D3 (R1)" % R_E),
           E("seen %d " % R_E, "wire", after="w1", before="wh", mn=12, per_unit=True,
             quote="WV6: twelve distinct raiders were seen in all (3 + 4 + 5), so the count of `gone` above is a count of all of them; D3 (R1)")]
    s_esc = Step("Escort", "At points 7, 8 and 9 three, four and five Defias Raiders come down the hill: Pali kills them, she shoots, 5269 is said; at point 11 she says 3090; "
                 "at point 17 1651 completes, she is back at her spawn with npc flags 2 and starts her loop again; every raider is gone (WV1-WV4, WV6, WV8, DA9, DA11-DA15, DA18)",
                 acts, chk, timeout=720)

    # Turn-in: Daphne ends 1651.
    acts = [lua("trtR = nil return 'wf turn-in'", "no earlier run's reward clock is left")]
    acts += near_click(", who walks her loop again,", "the player's click on Daphne opens her dialog (1651 is complete and she is its ender, `rel:1956`)")
    acts += lread("dt", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % QT_TOME, every=2, mx=12, mk="r",
                   c="the player works the dialog of 1651 to the reward and takes the first choice if there is one"), w(2)]
    acts += lread("d52", "return trtdlg()", "Q3: a record, not judged: the dialog after the reward (the chain's next quest, 1652, is offered: benilla's text is unverified)")
    acts += status_read("ts", Q_TOME, "Q3: the quest as the server holds it after the turn-in (rewarded)")
    chk = [E("wf q=complete", "lua", after="hq", before="hqe", mn=1, premise=True,
             quote="1651 was complete in the quest log at the end (DA13); otherwise (rows today) the turn-in cannot be judged"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_TOME, "chat", after="ts", before="tse", mn=1,
             quote="Q3: Daphne ends 1651 (`rel:1956`): the turn-in is taken and the server holds the quest as rewarded (`.quest status` \"Rewarded: Yes\"; the quest log no longer lists it); "
                   "equal on both once DA13 holds (D5); the 1652 offer is the dialog read above, recorded")]
    s_turn = Step("Turn-in", "Pali turns 1651 in at Daphne: the server holds it as rewarded and her dialog offers 1652 (Q3)", acts, chk, timeout=120)

    # Next: the 1652 accept blinks her home.
    acts = [lua("trtN = nil return 'wf next'", "no earlier clock is left")]
    acts += near_click(", who walks her loop,", "the player's click on Daphne opens her dialog again (1652 is available: the chain's next quest, `rel:8149`)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtN = GetTime() end return r == 'accepted'" % QT_TOME, every=2, mx=12, mk="n",
                   c="the player presses Accept on 1652 (the same title; the quest log holds no 1651 any more)"), w(2)]
    acts += lread("nq", "return trtq('%s')" % QT_TOME, "the quest log's 1652 after the accept")
    acts += status_read("ns", Q_NEXT, "H1: the quest as the server holds it after the accept (COMPLETE at once: 1652 has no objective)")
    acts += [mark("nz"), lua("return trtabandon('%s')" % QT_TOME, "cleanup, not judged: 1652 is abandoned, so a rerun starts clean"), w(2)]
    chk = [E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_TOME, "chat", after="ts", before="tse", mn=1, premise=True,
             quote="1651 was rewarded in the Turn-in step; otherwise 1652 is not offered and the step cannot be judged"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_NEXT, "chat", after="ns", before="nse", mn=1,
             quote="H1: the server holds 1652 as taken and not rewarded after the accept (`.quest status`, `Commands.cpp:4276`): COMPLETE at once, "
                   "because 1652 asks for nothing (w1-20261114-150136); D10"),
           E(LOOP1 % D_E, "wire", after="n", within=4, mn=1,
             quote="H1: the accept of 1652 puts her back at her spawn, wherever she was on her loop, and the loop starts again from its first leg (`wf:394-400`, "
                   "`Respawn()`): wire `%s` in n - 2 .. n + 4 s (in i2-20261114-151734 she stood 21 yd off at the accept, and the first leg came 1.5 s after it; "
                   "no destroy or create reaches the client on either mode); D10" % (LOOP1 % D_E))]
    s_next = Step("Next", "Pali accepts 1652: Daphne is put back at her spawn and starts her loop again (H1)", acts, chk, timeout=120)

    steps = finish(setup, [accept, s_run, s_esc, s_turn, s_next])
    assert [s.name for s in steps[1:]] == list(S)
    add("wf-tome", "The-Tome-of-Valor",
        "Westfall: Pali escorts Daphne Stilwell: she runs to the rifle, three, four and five Defias Raiders come down the hill, 1651 completes at the farm and 1652 follows (W2, DA1-DA4, DA9, DA11, DA13-DA15, DA18, WV1-WV4, WV6, WV8, Q3, H1)",
        steps, 400, SETUP_WHY, TRASH_WHY, {}, [
            "Measures W2, DA1-DA4, DA9, DA11, DA13-DA15, DA18, WV1-WV4, WV6, WV8, Q3, H1 (SHEET 5: Setup, Accept, Run, then Waves, Back and End as one step, Escort, "
            "then Turn-in, Next; Daphne 66979, the raiders 6180, the quests 1651 and 1652). FALLBACKs: the hop to her, god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`, "
            "`.quest status`). The accepts, the follow, the fights, the turn-in and the second accept are a player's, GM off; a click on Daphne comes after 2 s of follow inside "
            "9.9 yd (the client's quest-giver cursor needs 5.56 yd). Accept is lean (it ends about acc + 4.5 s): her 5 s stand at point 4 can start at acc + 6 s. Run reads her "
            "place by `.gps` every second (GM off, the command asks the account's level) and sets the mark p4 at the second of two replies within 2 yd of point 4; the step ends "
            "2 s later, before point 7 sends the first wave. Escort is one step because the end at point 17 can come while the last raiders fight or their corpses lie (a "
            "corpse goes 30 s after its death), and a window is clipped at its step's end. Pali walks to point 7 and stands there; the first raider seen is the mark w1 (the "
            "`until`'s lead makes w1 - 2 s the start of its windows); the server's INCOMPLETE is read while the first wave walks down; the second and third waves are placed on "
            "the wire by the first `seen 6180` after w1 + 5 s (no sighting may come in w1 + 3 .. 13, so it is the second wave's, at least 15 s after the first) and that + 14 s "
            "(the third), because the judge has no mark a wire line sets. Pali fights with `melee` held, picks a raider within the client's 28 yd (CheckInteractDistance 4), starts the swing "
            "again until a blow of hers names a raider, and "
            "ends at the twelfth \"Defias Raider dies.\" line of the combat log (a kill of Pali's prints a second line, not counted), at the escort's end, or 150 s after the first raider; a raider that vanishes alive is not counted. A named "
            "FALLBACK for the lab character's damage: once the combat log has summed 160 of raider hits on Daphne, `.aoedamage 20000 40` kills the raiders about Pali (at most "
            "once in 5 s; the count is recorded in `ws`). Then Pali "
            "follows her again: 3090 is judged 38 .. 300 s after the first raider (the waits at points 7, 8 and 9 are 40 s; she walks on in a fight, so it may come before the "
            "last death), the end by the first quest-log read of 1651 complete (the mark h), 15 .. 150 s after 3090. DA14 is the first read of her place after the end: within "
            "9.5 yd of her spawn at most 4.5 s after h (her loop starts at once; point 17 is 11 yd off), and the wire's first leg of her loop in h - 2 .. h + 4 s: `Respawn()` on a living creature reaches the client as no destroy and no create on either mode, only her new place (H1 at the accept of 1652 the same). WV6 closes the step: twelve distinct `gone 6180` and twelve `seen` "
            "from w1 to 34 s after the last death and 5 s after the end. The wave lines 2369 and 2358 are recorded with their seconds from the first raider (WV9, item 2); only "
            "5269 is judged (WV8). The raiders' walk is a module defect (SHEET D14, item 1: the summon's trailing `true` is `pacifiedTimer`, 1 ms), recorded here and in the wire "
            "log, not judged: no step depends on their gait or on their standing still, and the windows are the sheet's widened for it. KNOWN FAILS: none. "
            "Since the rows update 20261114170000 (R1) every judged step is expected green on both modes, the C++ worlds and the rows worlds (i3, w1); the rows' waits "
            "are whole seconds (README divergence 1). Module defects 2-9 (SHEET 8.2) are notes: no clause reads them. About 6 min. RERUN: after 1652 she is back at once with 1652 abandoned; run wf-tome-lost first "
            "on a world, then this card. Not covered: DA5, DA6, DA10 (recorded in the wire log), DA17, DA19, DA21, DA22, WV5, WV7, WV9, WV10, W1, W3 (U / E rows)."])


# ---------------------------------------------------------------------------------------------------------------------------------------- wf-tome-group
TWO = "Two"
LUA_TWO = ("function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
           "return 'wf two helper'")


def two_status(tag, what):
    """`.quest status 1651 Two`: the command names the player (`Commands.cpp:4233-4240`, ExtractPlayerTarget), so no selection and no range."""
    return [mark(tag), say(".quest status %d %s" % (Q_TOME, TWO), "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def card_group():
    S = step_marks(["Accept", "Away", "Lost", "Back"])
    setup = setup_daphne("Setup: god mode, one hop to Daphne, her flags and faction before the accept and her AI class read (W2); Two by Pali at the farm, "
                         "held there, on 1651")
    acts = [lua(LUA_TWO, "Two's party unit"),
            mark("tw"), say(".summon %s" % TWO, "FALLBACK, setup: Two comes to Pali at the farm (a bot cannot walk in behind a hop)"), w(4),
            until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15, c="the wait for Two beside Pali (the summon)"),
            lua("local u = trttwo() return 'wf two=' .. (u and 'party' or 'none') .. ' near=' .. ((u and CheckInteractDistance(u, 4)) and 'yes' or 'no')",
                "Two is in Pali's group and within 30 yd of her"), w(0.5), mark("twe"),
            lua("local u = trttwo() if u then TargetUnit(u) end return 'wf two picked=' .. tostring(u ~= nil)", "Two is selected for the GM command"), w(1),
            mark("tg"), say(".god on", "FALLBACK, setup: god mode for Two too (`.god` takes the selected player): a raider's hit cannot make him a dead member"),
            wait_for("chat", "Mode GOD : [ON]", 5, after="tg"), w(0.5), mark("tge"), NO_TARGET, w(0.5),
            mark("ts"), say(".bot stay %s" % TWO, "FALLBACK, setup: Two holds at the farm, within 40 yd of every point of her path (`swp` 6182, all within 35 yd of her spawn)"),
            wait_for("chat", "will stay.", 5, after="ts"), w(0.5), mark("tse"),
            say(".quest remove %d %s" % (Q_TOME, TWO), "FALLBACK, setup: no earlier run's 1651 is left on Two"), w(1),
            mark("tq"), say(".quest add %d %s" % (Q_TOME, TWO), "FALLBACK, setup: Two is on 1651 (`.quest add` names him, `Commands.cpp:4110-4156`; no giver, so no hook)"),
            wait_for("chat", "Quest %d added for %s." % (Q_TOME, TWO), 5, after="tq"), w(0.5), mark("tqe")]
    acts += two_status("t1", "Two's 1651 before the accept (INCOMPLETE)")
    setup.actions += acts
    setup.checks += [
        E("near=yes", "lua", after="tw", before="twe", mn=1, premise=True,
          quote="Two is in Pali's group and stands within 30 yd of her after the summon; otherwise there is no group to read and the card cannot be judged"),
        E("Mode GOD : [ON]", "chat", after="tg", before="tge", mn=1, premise=True, quote="Two has god mode; otherwise a raider could make him a dead member and cannot judge"),
        E("will stay.", "chat", after="ts", before="tse", mn=1, premise=True,
          quote="the bot took the stay order (`.bot stay`, TortoiseBots Party.cpp:415); otherwise he follows Pali off and the card cannot be judged"),
        E("Quest ID: %d - [INCOMPLETE]" % Q_TOME, "chat", after="t1", before="t1e", mn=1, premise=True,
          quote="Two holds 1651 as INCOMPLETE before the accept (`.quest status`, `Commands.cpp:4276`); otherwise he is a lost member from the start and cannot judge")]
    accept = accept_step()

    # r618 (i1-20261115-060557 C++, w1-20261115-060553 rows): Daphne fights the first wave's three raiders alone and dies on both modes (i1: the raiders'
    # first `attack start` on her at 06:10:05, acc + 24 s, the fight's end 06:10:16.5, her respawn `hp+ 6182 532/532 (+532)` at 06:11:01; w1: 06:08:10,
    # 06:08:23.7, 06:09:08). The C++ lost check is held while she fights (`esc:308-309` IsInCombat), so a read after the first wave's arrival reads her
    # death, not the group test: on i1 Pali's walk away ended at acc + 26 s and 1651 failed by the death before the read. Pali now leaves by `.go xyz`
    # right after the accept (it stands for her run), the G1 read comes at acc + 18 s, and a premise holds that no raider attacked her before it. G2 needs
    # an escort of its own: the first one ends in the wave, and the second starts with Two off 1651, so the fail comes at the first check after Pali
    # leaves, again before the wave.
    # Away: Pali leaves 130 yd north at once; Two stays at the farm on 1651: the group is not lost, the escort goes on.
    acts = [mark("a0")]
    acts += fallback_go(FB_AWAY, "true", "away",
                        "Pali leaves at once to the hill 130 yd north (the spot by `.go xyz`, then the player again; it stands for her run, which takes 22 s, while the "
                        "first wave's raiders reach Daphne at about acc + 24 s on C++)")
    acts += from_point("ad", D_AT[0], D_AT[1], "the premise that Pali is beyond the lost check's 100 yd from her spawn")
    acts += lread("aw", "return trtD and trtD > %d and 'wf ad away' or 'wf ad near'" % AWAY_MIN, "the distance from her spawn against the lost check's 100 yd")
    acts += [hold_until("trtAcc", 18, mx_extra=10)]
    acts += lread("go", "local u = trttwo() return trtq('%s') .. ' two=' .. (u and (CheckInteractDistance(u, 4) and 'near' or 'away') or 'none')" % QT_TOME,
                  "G1: the quest log's 1651 at acc + 18 s, 12 s after Pali's arrival away, and Two's place against Pali (the stay held: not within 30 yd of her)")
    acts += two_status("g2", "Two's 1651 while Pali is away (INCOMPLETE)")
    acts += status_read("gs", Q_TOME, "G1: Pali's 1651 as the server holds it while she is away (INCOMPLETE)")
    chk = [P_FLAGS0(),
           E("wf ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="Pali stands farther than %d yd (2D) from her spawn after the port (130 yd; her path keeps her at the farm): beyond the lost check's 100 yd; otherwise cannot judge"
                   % AWAY_MIN),
           F("attack start by %d on %d " % (R_E, D_E), "wire", after="a0", before="goe", premise=True,
             quote="no raider attacked Daphne before the G1 read: she was out of combat, so the C++ lost check ran (`esc:308-309`); otherwise the check was held, "
                   "her death in the fight can fail 1651, and G1 cannot be judged (r618 i1: the first attack at acc + 24 s)"),
           E("two=away", "lua", after="go", before="goe", mn=1, premise=True,
             quote="Two is in the group and not within 30 yd of Pali: he held at the farm (the stay); otherwise he followed her off and the card cannot be judged"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_TOME, "chat", after="g2", before="g2e", mn=1, premise=True,
             quote="Two still holds 1651 as INCOMPLETE while Pali is away; otherwise he is a lost member and G1 cannot be judged"),
           E("wf q=open", "lua", after="go", before="goe", mn=1,
             quote="G1: the escort goes on: Pali is beyond 100 yd, but Two, alive, within 100 yd of her and on 1651, is not lost, and the fail needs every online member lost "
                   "(`esc:214-237` at fork/1181dev 8bb8a7b11, `:230-232` count Pali only, 1 of 2; the check every 5 s out of combat, `esc:306-327`): the quest log's 1651 is neither failed nor complete "
                   "at acc + 18 s, 12 s after Pali's arrival away (two checks or more, before the first wave's raiders reach her); rows: the lost check 5400003 reads condition "
                   "5400001, CONDITION_ESCORT 25 with the group flag 4, 100 yd, quest 1651 (`Conditions.cpp:424-450`), every second (README divergence 1)"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_TOME, "chat", after="gs", before="gse", mn=1,
             quote="G1: and the server holds Pali's 1651 as INCOMPLETE (`.quest status`, `Commands.cpp:4276`): not failed by her distance alone")]
    s_away = Step("Away", "Pali leaves 130 yd north at once; Two holds at the farm on 1651: the escort goes on (G1: the group is not lost)", acts, chk, timeout=200)

    # Lost: the first escort ends in the first wave; a second one starts with Two off 1651, Pali leaves, and the first check fails it.
    acts = [mark("r"), until("return trtq('%s') == 'wf q=failed'" % QT_TOME, every=1, mx=100, mk="d",
                             c="the first escort ends in the first wave: Daphne fights its three raiders alone and dies (r618, both modes), which fails 1651 for the group; "
                               "at most 100 s")]
    acts += lread("dq", "return trtq('%s')" % QT_TOME, "the premise: the first escort is over (1651 failed)")
    acts += [walk(MID_AT[0], MID_AT[1], "the player walks back to the farm, first leg"),
             walk(HOME_AT[0], HOME_AT[1], "the second leg: the farm, 5.6 yd from her spawn")]
    acts += from_point("rh", HOME_AT[0], HOME_AT[1], "the place of the second accept")
    acts += fallback_go(FB_HOME, "not trtD or trtD > 15", "home2", "the walk did not bring Pali to the farm (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += [until("if UnitName('target') ~= 'Daphne Stilwell' or UnitHealth('target') <= 0 then TargetByName('Daphne Stilwell', true) end "
                   "return UnitName('target') == 'Daphne Stilwell' and UnitHealth('target') > 0", every=1, mx=90,
                   c="Pali waits by the farm until Daphne is alive again (her respawn 45 s after her death), at most 90 s"), w(1.0),
             lua("ClearTarget() return 'clear'", "the pick goes"), w(0.5),
             lua("return trtabandon('%s')" % QT_TOME, "the player abandons the failed 1651, so the quest can be taken again"), w(2),
             say(".quest remove %d %s" % (Q_TOME, TWO),
                 "FALLBACK, the group's change: Two leaves 1651 (`Commands.cpp:4158-4187`, status NONE); he stays at the farm, alive"), w(1)]
    acts += two_status("rq", "Two's 1651 after the remove (NONE)")
    acts += [lua("trtAc2 = nil return 'wf accept2 armed'", "the second accept's clock")]
    acts += near_click(" for the second accept", "the player's click on Daphne opens her quest dialog again")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAc2 = GetTime() end return r == 'accepted'" % QT_TOME, every=2, mx=10, mk="acc2",
                   c="the player presses Accept on 1651 again (the clock trtAc2)"), w(0.5),
             hold_until("trtAc2", 1)]
    acts += npc_info("f3", "at the second accept + 1 s: her npc flags (the escort started)")
    acts += [hold_until("trtAc2", 6)]
    acts += lread("qn", "return trtq('%s')" % QT_TOME, "G2's contrast: the quest log's 1651 while Pali is near and Two is off the quest (1 of 2 lost)")
    acts += [mark("p0")]
    acts += fallback_go(FB_AWAY, "true", "away2", "Pali leaves at once to the hill 130 yd north again (the spot by `.go xyz`, then the player again)")
    acts += [until("return trtq('%s') == 'wf q=failed'" % QT_TOME, every=1, mx=20, mk="f",
                   c="the next lost check (every 5 s on C++, every second on rows, out of combat only): until 1651 reads failed, at most 20 s after the port, "
                     "before the first wave's raiders reach her (about acc + 24 s on C++)")]
    acts += lread("qf", "return trtq('%s')" % QT_TOME, "G2: the quest log's 1651 after the group is lost")
    acts += from_point("ad2", D_AT[0], D_AT[1], "the premise that Pali was beyond the lost check's 100 yd from her spawn")
    acts += lread("aw2", "return trtD and trtD > %d and 'wf ad away' or 'wf ad near'" % AWAY_MIN, "the distance from her spawn against the lost check's 100 yd")
    acts += [w(1)] + status_read("fs", Q_TOME, "G2: the quest as the server holds it after the loss (FAILED)")
    chk = [E("wf q=failed", "lua", after="dq", before="dqe", mn=1, premise=True,
             quote="the first escort is over (Daphne died in the first wave: 1651 failed); otherwise there is no second escort to start and G2 cannot be judged"),
           E("Quest ID: %d - [NONE]" % Q_TOME, "chat", after="rq", before="rqe", mn=1, premise=True,
             quote="Two no longer holds 1651 after the remove (`.quest status`: NONE); otherwise the group did not change and G2 cannot be judged"),
           E("npcFlags: 0.", "chat", after="f3", before="f3e", mn=1, premise=True,
             quote="the second escort started: Daphne's npc flags are 0 at the second accept + 1 s (DA2); otherwise there is no escort to judge"),
           E("wf ad away", "lua", after="aw2", before="aw2e", mn=1, premise=True,
             quote="Pali stood farther than %d yd (2D) from her spawn after the port: beyond the lost check's 100 yd; otherwise cannot judge" % AWAY_MIN),
           F("attack start by %d on %d " % (R_E, D_E), "wire", after="acc2", before="qfe", premise=True,
             quote="no raider attacked Daphne before the G2 read: the fail is the lost check's, not her death in a fight; otherwise G2 cannot be judged"),
           E("wf q=open", "lua", after="qn", before="qne", mn=1,
             quote="G2: with Pali near, Two off 1651 is one lost member of two, and the escort goes on (`esc:230-232`): the quest log's 1651 is open 6 s after the "
                   "second accept (a check or more); rows: 5400001's group test the same"),
           E("wf q=failed", "lua", after="qf", before="qfe", mn=1,
             quote="G2: the group is lost at check time: Pali beyond 100 yd, Two alive and near but not INCOMPLETE on 1651 (`esc:230-232`, the escort was started with "
                   "the quest, `wf:388`), 2 of 2 online members, so the check fails 1651 for the group (`esc:168-177` GroupEventFailHappens, `Player.cpp:16011-16026`): "
                   "the quest log reads it failed at most 20 s after Pali's port; rows: 5400001's group test reads the members' quest state the same way "
                   "(5400003 -> the failure script 5400021)"),
           E("Quest ID: %d - [FAILED]" % Q_TOME, "chat", after="fs", before="fse", mn=1,
             quote="G2: and the server holds Pali's 1651 as FAILED (`.quest status`, `Commands.cpp:4276`)")]
    s_lost = Step("Lost", "the first escort ends in the first wave; a second starts with Two off 1651, Pali leaves: every online member is lost, the next check "
                          "fails 1651 (G2)", acts, chk, timeout=360)

    # Back: she is home with the quest giver flag; Two follows again.
    acts = lread("bq", "return trtq('%s')" % QT_TOME, "the premise: 1651 failed in the Lost step")
    acts += [walk(MID_AT[0], MID_AT[1], "the player walks back to the farm, first leg"),
             walk(HOME_AT[0], HOME_AT[1], "the second leg: the farm, 5.6 yd from her spawn")]
    acts += from_point("hm", HOME_AT[0], HOME_AT[1], "the place of the reads")
    acts += fallback_go(FB_HOME, "not trtD or trtD > 15", "home", "the walk did not bring Pali to the farm (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += [until("if UnitName('target') ~= 'Daphne Stilwell' or UnitHealth('target') <= 0 then TargetByName('Daphne Stilwell', true) end "
                   "return UnitName('target') == 'Daphne Stilwell' and UnitHealth('target') > 0", every=1, mx=75,
                   c="Pali waits by the farm until Daphne is alive again (on C++ her respawn after the reset can take her 45 s), at most 75 s"), w(1.0)]
    acts += pick_daphne()
    acts += npc_info("f2", "her npc flags after the fail (GM mode stays off)")
    acts += [lua("ClearTarget() return 'clear'", "the pick goes"), w(0.5),
             lua("return trtabandon('%s')" % QT_TOME, "cleanup, not judged: the failed 1651 is abandoned, so a rerun starts clean"), w(2),
             say(".bot follow %s" % TWO, "FALLBACK, cleanup: Two follows Pali again"), w(1)]
    chk = [E("wf q=failed", "lua", after="bq", before="bqe", mn=1, premise=True,
             quote="the quest failed in the step before; otherwise the escort was not lost and the step cannot be judged"),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1,
             quote="DA20: after the group's fail she is home and a quest giver again (npc flags 2, `esc:330-348` ResetEscort; rows 5400021 step 4, RESPAWN_CREATURE 71)")]
    s_back = Step("Back", "Pali walks back to the farm: Daphne is home with npc flags 2 (DA20 after G2)", acts, chk, timeout=300)

    steps = finish(setup, [accept, s_away, s_lost, s_back])
    assert [s.name for s in steps[1:]] == list(S)
    add("wf-tome-group", "The-Tome-of-Valor",
        "Westfall: the escort lost by the group -- Pali away with Two at the farm on 1651, she goes on; Two off the quest, 1651 fails (W2, DA1-DA3, DA20, DA22)",
        steps, 380, SETUP_WHY + "; the companion's staging (summoned, god mode, held at the farm, given 1651)", TRASH_WHY, {}, [
            "Measures W2, DA1, DA2, DA3, DA22 (G1, G2: the group's lost test, `esc:230-232`), DA20 (the flag back). Pali leads (the quest is Paladin only) with the companion "
            "Two (a grouped login: the lab seeds the group rows for Pali and Two before the run). FALLBACKs: the hop, god mode for both, the summon and the stay of Two, "
            "`.quest add` / `.quest remove` of 1651 on Two (by name: no giver, so no hook), the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), and a `.go xyz` "
            "only if a walk is blocked. G1: Pali leaves 130 yd off by `.go xyz` right after the accept (a run would arrive after the first wave reaches her), Two stays at the farm on 1651: "
            "at acc + 18 s, before any raider attacks her, her 1651 is still open (wf-tome-lost fails it there). The first escort then ends in the first wave (Daphne "
            "fights it alone and dies, both modes). G2: a second escort with Two off 1651 (`.quest remove`): open while Pali is near (1 of 2 lost), failed at the "
            "first check after Pali leaves, again before the wave. KNOWN FAILS: none: since the rows update 20261117040000 the lost check reads the group on both "
            "modes. About 6 min. RERUN: run it after wf-tome-lost and wf-tome on "
            "a world (it ends with 1651 failed and abandoned, Two's 1651 removed, Two following Pali). Not covered: DA22's credit at reward distance (U)."],
        party=[LEAD, TWO], group_run=True)


# the dated rows updates of mod-zone-westfall every card reads: the base, the group's lost check and the escort state, the blinks at once
ROWS_UPDATES = ["rows:20261114170000", "rows:20261117040000", "rows:20261117050000"]


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Westfall/wf_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Westfall/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Lead faction: Pali (Alliance, the Human Paladin): the quests are Paladin and Alliance only, Daphne is an Alliance NPC; One, a Warrior, gets no quest from her.")
    L.append("# Plays like a player: the quest dialogs, the follow, the fights, the run away, the walk back and the turn-ins where the flow can be played; GM only for the setup "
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
    if c.group_run:
        L.append("companion = [{ name = \"Two\", role = \"dps\" }]   # the bot of the party; trt's \"Parta\" step brings him in and groups him")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-westfall"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = %s" % ("true" if c.cid == "wf-tome-group" else "false"))
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "wf"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Westfall"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-westfall/",')
    L.append("]")
    L.append('dungeon = "Westfall"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-westfall/", "trt:crates/trt/"] + ROWS_UPDATES:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(c.party))
    L.append("group = %s" % ("true" if c.group_run else "false"))
    L.append("")
    L.append("[setup]")
    L.append("quests_rewarded = [1649, 1650]")
    L.append("quests_absent = [1651, 1652]")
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None, party=None, group_run=False):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.party, self.group_run = party or [LEAD], group_run
        self.trash = "n/a"
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None, party=None, group_run=False):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout, party, group_run))


# ---------------------------------------------------------------------------------------------------------------------------------------- the event cards
# Moonbrook's graveyard (events 150 / 151) and Leprithus: SHEET 10.7 / 10.8. They send no `.event` start, stop or disable: the next pass undoes it on both modes,
# so each card runs in its real hours and reads the client clock (`GetGameTime()`, hour and minute of the server's local time).
GY = (-10975.0, 1612.0, 46.0)  # the graveyard hop (SHEET 10.8)
LP_AT = (-10090.7, 1558.1, 41.0)  # his spot, 5 yd west of him
SP_VULTURE = [(-10988.2, 1600.1), (-10961.7, 1603.69), (-10976.4, 1610.5), (-10990.2, 1623.08), (-10962.3, 1625.83)]  # 1109, guids 52594-52596, 90279, 90280
SP_GHOUL = [(-10987.2, 1598.32), (-10962.0, 1605.37), (-10972.9, 1609.66), (-10986.2, 1623.26), (-10963.9, 1626.13)]  # 846, guids 1246388-1246392
LEPRITHUS, LEP_G = 572, 28458
GHOUL = 846
VULTURE = 1109
EVENT_NIGHT, EVENT_DAY = 150, 151

LUA_SM = (
    "trtT = {} "
    # the server's clock: `.server info` (a player command) prints `Server Time: <day>, dd.mm.yyyy hh:mm:ss`, the server's localtime to the second; the frame keeps its
    # offset to the client's GetTime() (the half second the print cuts off is added), and the last `Driven by:` line of `.event <id>` for W6
    "if not trtCF then trtCF = CreateFrame('Frame') trtCF:RegisterEvent('CHAT_MSG_SYSTEM') end "
    "trtCF:SetScript('OnEvent', function() local t = arg1 or '' local _, _, h, mi, s = string.find(t, 'Server Time: .- (%d+):(%d+):(%d+)') "
    "if h then trtOff = h * 3600 + mi * 60 + s + 0.5 - GetTime() trtSyncT = GetTime() end if string.find(t, 'Driven by: ', 1, true) == 1 then trtDB = t end end) "
    # the server's second of the day (before the first sync the client's hour and minute)
    "function trtnow() if trtOff then return math.mod(GetTime() + trtOff, 86400) end local h, m = GetGameTime() return h * 3600 + m * 60 end "
    "function trtclk(n) n = n or trtnow() return string.format('%02d:%02d:%02d', math.floor(n / 3600), math.floor(math.mod(n, 3600) / 60), math.floor(math.mod(n, 60))) end "
    "function trtsync(k) if trtSyncT and GetTime() - trtSyncT < 5 then return 'wf srv ' .. k .. '=ok ' .. trtclk() end return 'wf srv ' .. k .. '=none' end "
    # the card's clock gate: seconds of the day a..b (a window that wraps midnight when a > b); outside it the card is cannot_judge
    "function trtwin(k, a, b) local n = trtnow() local ok if a <= b then ok = n >= a and n <= b else ok = n >= a or n <= b end "
    "return 'wf ' .. k .. ' clk=' .. (ok and 'ok' or 'out') .. ' ' .. trtclk(n) end "
    "function trtat(a) return trtnow() >= a end "
    # the server's second a as the client's time: the card's own anchor for a pass (recorded)
    "function trtmark(k, a) if trtnow() >= a then if not trtT[k] then trtT[k] = trtOff and (a - trtOff) or GetTime() end return true end return false end "
    "function trtsince(k, s) return trtT[k] ~= nil and GetTime() - trtT[k] >= s end "
    "function trtrec(k) local t = trtT[k] if not t then return 'wf rec ' .. k .. '=none' end "
    "return 'wf rec ' .. k .. '=read at ' .. trtclk(trtOff and math.mod(t + trtOff, 86400) or nil) .. ' t=' .. string.format('%.1f', t) end "
    # W6: the `Driven by:` line names exactly one driver: an owner (a module, or `<core>`) with hardcoded 1, or `window/schedule` with hardcoded 0 and a schedule row
    "function trtw6(k) local d = trtDB trtDB = nil if not d then return 'wf w6 ' .. k .. '=none' end "
    "local _, _, o, hc, sc = string.find(d, '^Driven by: (.-); hardcoded (%d+)(.*)$') "
    "local ok = o ~= nil and ((o ~= 'window/schedule' and hc == '1') or (o == 'window/schedule' and hc == '0' and string.find(sc, '^; schedule %d+/%d+') ~= nil)) "
    "return 'wf w6 ' .. k .. '=' .. (ok and 'one driver' or 'bad') .. ' (' .. d .. ')' end "
    "function trthold(s) if not trtH then trtH = GetTime() end if GetTime() - trtH >= s then trtH = nil return true end return false end "
    # an item count in the bags (benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return false end for i = n, 1, -1 do LootSlot(i) end return true end "
    # the player's auto-attack state: AttackTarget() toggles the swing, so trtswing() starts it only when it is off
    "function trtswing() if not trtSF then trtSF = CreateFrame('Frame') trtSF:RegisterEvent('PLAYER_ENTER_COMBAT') trtSF:RegisterEvent('PLAYER_LEAVE_COMBAT') "
    "trtSF:SetScript('OnEvent', function() trtSwing = (event == 'PLAYER_ENTER_COMBAT') end) end if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    # Leprithus as One finds him after the respawn FALLBACK: alive, dead, or not there
    "function trtlp() TargetByName('Leprithus', true) if UnitName('target') ~= 'Leprithus' then return 'wf lp=none' end "
    "return 'wf lp=' .. (UnitHealth('target') > 0 and 'alive' or 'dead') end "
    # one tick of a named foe's kill: picked by name until alive and selected, the swing started once within 9.9 yd; true when it is dead (or gone)
    "function trtkill(n) if UnitName('target') ~= n or UnitHealth('target') <= 0 then TargetByName(n, true) "
    "if UnitName('target') ~= n then return true end if UnitHealth('target') <= 0 then return true end end "
    "if CheckInteractDistance('target', 3) then trtswing() end return false end "
    # the Ghouls after him: the nearest enemy, swung at; true when none stands within 28 yd
    "function trtghouls() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0) then TargetNearestEnemy() "
    "if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then ClearTarget() return true end end "
    "if CheckInteractDistance('target', 3) then trtswing() end return false end "
    "return 'wf helpers'")

def _dc_lua(src):
    """The helpers for a card that shifts the world's decision clock: the frame reads the `Decision clock:` line (the clock the server decides by, with its offset)
    instead of `Server Time:` (the real clock); trtshift sets the offset so the decision clock reads a given minute of the day, the seconds stay real."""
    old = "local _, _, h, mi, s = string.find(t, 'Server Time: .- (%d+):(%d+):(%d+)') "
    new = "local _, _, h, mi, s, o = string.find(t, 'Decision clock: %d+%-%d+%-%d+ (%d+):(%d+):(%d+) %(offset (%-?%d+) s%)') "
    assert src.count(old) == 1
    src = src.replace(old, new)
    old = "if h then trtOff = h * 3600 + mi * 60 + s + 0.5 - GetTime() trtSyncT = GetTime() end "
    assert src.count(old) == 1
    src = src.replace(old, "if h then trtOff = h * 3600 + mi * 60 + s + 0.5 - GetTime() trtSyncT = GetTime() trtDO = tonumber(o) end ")
    extra = (
        # the offset the last `Decision clock:` line showed
        "function trtoff(k) if not trtDO then return 'wf off ' .. k .. '=none' end return 'wf off ' .. k .. '=' .. trtDO end "
        # set the offset so the decision clock reads hh:mm (the new offset is the shown one plus the minutes to go, whole minutes; nothing is sent on a stale sync)
        "function trtshift(k, h, m) if not (trtDO and trtSyncT and GetTime() - trtSyncT < 5) then return 'wf shift ' .. k .. '=nosync' end "
        "local d = math.mod(h * 60 + m - math.floor(trtnow() / 60), 1440) if d < 0 then d = d + 1440 end "
        "local n = trtDO + d * 60 SendChatMessage('.debug clock offset ' .. n, 'SAY') return 'wf shift ' .. k .. '=sent ' .. n end "
        # the offset read after `.debug clock clear` (the stamp is dropped first, so a line from before cannot answer)
        "function trtoffdrop() trtDO = nil return 'wf off dropped' end "
        "function trtoffnow() if not trtDO then return 'wf clock off=none' end return 'wf clock off=' .. trtDO end ")
    tail = "return 'wf helpers'"
    assert src.count(tail) == 1
    return src.replace(tail, extra + tail)


LUA_SM_DC = _dc_lua(LUA_SM)

HEADER_SM = (
    "ONE CARD, RUN ON EVERY WORLD (C++ and rows: the same clauses, judged the same way wherever the schedulers live). The core, a module or the schedule rows of SHEET 10.5 may drive "
    "events 150 and 151; the card reads the outcome only. W6 (the `Driven by:` line of `.event <id>`) is judged on every world as the one invariant all three share: "
    "exactly one driver, `<owner>; hardcoded 1` (the core's `<core>` or a module's name) or `window/schedule; hardcoded 0; schedule <condition>/<hold>`; "
    "`window/schedule; hardcoded 1` (nothing drives) or a plain window with no schedule row is red. THE CARD SENDS NO `.event start`, `.event stop` OR `.event disable` FOR 150 OR 151: "
    "on both modes the next pass undoes it within a minute (D18), and the two windows cover 23 of the 24 hours, so the card runs in its real hours (its own header names them; 231 queues it "
    "inside). THE CLOCK IS THE SERVER'S, TO THE SECOND: `.server info` (a player command) prints `Server Time: <day>, dd.mm.yyyy hh:mm:ss` (the world's localtime); the card's frame keeps "
    "its offset to the client's GetTime(), syncs in the Setup and again before each pass, and every window below is in server seconds. A card started outside its window is "
    "cannot_judge, never red. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. "
    "The hours are the local clock of the world's host (the C++ reads `localtime`, the rows' LOCAL_TIME reads `localtime`), so a daylight-saving week does not move the pass. "
    "Plays like a player: the lead stands where the spawns are and reads the wire (`seen` at first sight, `gone`); the lead is a player from `.gm off` on (a GM is sent what a player "
    "is not, `GameObject.cpp:1278-1284`) and the GM commands are only the hops (`.go xyz`, no game_tele names the places), god mode, the reads (`.event <id>`) and the "
    "FALLBACKs, each marked where it stands. A spawn is read by its database guid: the wire's guid of a creature spawn is `0xf130` + the entry + the guid (six hex digits each), so "
    "the five of SHEET 9.1 are named one by one (`per_caster` over the five guids), and the count of the entry's units bounds the rest (846: at most 5 at the graveyard, its other two "
    "spawns stand at Leprithus' spot, 891 yd away; 1109 has no bound: spawn 89807 stands 98 yd from the graveyard, 6.11). "
    "Quote keys: HE = src/game/HardcodedEvents.cpp; MB / LP / SC / W6 = the mechanic rows of SHEET 9.2 and 10.3; D = the parity rows of 10.6. "
    "`.event info <id>` of the SHEET is `.event <id>` here (the command's own form: the table's empty subcommand, `Chat.cpp:210`; `.event info 150` is refused). Not with another card at the same spot (the "
    "graveyard, or Leprithus' spot): the three cards run one after the other on a world. No `.aoedamage`: the fights are One's, one foe at a time.")
GATE_NOTE = "the server clock reads the card's window (%s); otherwise the card is started outside its hours and cannot be judged, never red"
VULT_G = [52594, 52595, 52596, 90279, 90280]  # 1109 at the graveyard, event 151 (SHEET 9.1)
GHOUL_G = [1246388, 1246389, 1246390, 1246391, 1246392]  # 846 at the graveyard, event 150
LP_GHOUL_G = [1246384, 1246385]  # 846 at Leprithus' spot, event 150


def hms(h, m, s=0):
    return h * 3600 + m * 60 + s


def cguid(entry, guid):
    """A creature spawn's guid as the wire prints it: `[0xf130` + the entry + the database guid `]`."""
    return "[0xf130%06x%06x]" % (entry, guid)


def spawns(entry, guids, after, before, quote, prefix="", premise=False):
    """Every one of the spawns `guids` has a line (`prefix` + its guid) in the window: one unit per guid (`per_caster`, the line's lone guid)."""
    texts = [prefix + cguid(entry, g) for g in guids]
    return E(texts[0], "wire", after=after, before=before, mn=len(texts), per_caster=True, any_=texts[1:] or None, premise=premise, quote=quote)


def gy_vultures_absent(after, before, quote, premise=False):
    """No line of the graveyard's five Fleshrippers (by guid) in the window: Westfall's other 1109 spawns stand 98 yd and more
    from the graveyard (spawn 89807 and the road's, 6.11) and stream with a hop or roam into sight, so `seen 1109` alone is no proof."""
    texts = [cguid(VULTURE, g) for g in VULT_G]
    return F(texts[0], "wire", after=after, before=before, any_=texts[1:], premise=premise, quote=quote)


def hold(secs, mk=None, c=None):
    """Hold `secs` seconds from the first tick (the stamp is cleared at the end, so the next hold starts afresh)."""
    return until("return trthold(%g)" % secs, every=1, mx=int(secs) + 30, mk=mk, c=c)


def sync(tag, why, dc=False, off0=False):
    """The server's clock to the second: `.server info` and the frame's offset (a premise of the windows after it).
    dc: the decision clock (`Decision clock:`) instead of `Server Time:`; off0: also the premise that its offset is 0 (no card left one)."""
    what = "`Decision clock:`" if dc else "`Server Time:`"
    a = [mark(tag), say(".server info", "the server's clock to the second (%s, a player command): %s" % (what, why)), w(1.5), lua("return trtsync('%s')" % tag, "the sync's answer")]
    if off0:
        a.append(lua("return trtoff('%s')" % tag, "the offset the decision clock shows"))
    a += [w(1), mark(tag + "e")]
    c = [E("wf srv %s=ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
           quote="the server's %s reached the card's clock (%s); otherwise no window of the card can be placed" % (what, why))]
    if off0:
        c.append(E("wf off %s=0" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
                   quote="the decision clock's offset is 0 (`(offset 0 s)`): a card before this one left no offset; otherwise the run is cannot_judge (`.debug clock clear` by hand, then run again)"))
    return a, c


def shift(tag, h, m, why):
    """Set the decision clock to hh:mm (the seconds stay real): `.debug clock offset <s>` from the lead's chat; 5 s for the event pass it wakes."""
    a = [mark(tag), lua("return trtshift('%s', %d, %d)" % (tag, h, m), "FALLBACK, a GM act: the decision clock set to %02d:%02d (%s)" % (h, m, why)), w(5), mark(tag + "e")]
    c = [E("wf shift %s=sent" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote="the shift was sent on a fresh sync (a stale sync sends nothing)"),
         E("Decision clock offset set to ", "chat", after=tag, before=tag + "e", mn=1, mx=1,
           quote="the server took the offset: `Decision clock offset set to <N> s.` once; the decision clock now reads %02d:%02d (%s)" % (h, m, why))]
    return a, c


def ev_read(tag, ev):
    return [mark(tag), say(".event %d" % ev, "FALLBACK, a GM read: the event as the server holds it"), w(1.5), lua("return trtw6('%d')" % ev, "W6: the driver of the line"), w(1), mark(tag + "e")]


def ev_checks(tag, ev, active, why):
    c = [E("Event %d: " % ev, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="SC7: `.event %d` answers (the premise: the event is known)" % ev)]
    if active:
        c.append(E(" [active]", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote=why))
    else:
        c.append(F(" [active]", "chat", after=tag, before=tag + "e", premise=True, quote=why))
    c.append(E("Driven by: ", "chat", after=tag, before=tag + "e", mn=1, mx=1, quote="W6: `.event %d` prints its `Driven by:` line once (GameEventMgr's owner and schedule)" % ev))
    c.append(E("wf w6 %d=one driver" % ev, "lua", after=tag, before=tag + "e", mn=1,
               quote="W6: event %d has exactly one driver: an owner with hardcoded 1 (`<core>` while the core drives it, the module's name on a C++ world after the move) or "
                     "`window/schedule; hardcoded 0; schedule <condition>/<hold>` (a rows world); `window/schedule; hardcoded 1` or no schedule row is red (the line itself is in the chat)" % ev))
    return c


def sm_setup(k, lo, hi, window, god, eves, lead_text, shift_to=None):
    """Common Setup: GM on, the helpers, god mode as the card says, the server clock, the events 150 / 151 read (SC7, W6), the clock gate (the lead stays GM until the hop's step)."""
    acts = [mark("s0"), mark("ai", "the lab proof is the mark alone: the card has no knob boss, so no `.npc aiinfo` (`lab = false`)"), say(".gm on"), w(1), lua(LUA_SM_DC if shift_to else LUA_SM, "the card's Lua helpers: the server clock and anchors, W6's driver, the bag count, the kill ticks"),
            say(".god on", "FALLBACK, setup: god mode on (%s)" % ("the lead is only a watcher" if god else "the lead may log in inside a hostile place: he leaves it under god mode, and the card turns it off after the hop and the heal")), w(1)]
    chk = []
    sa, sc = sync("sv", "the Setup's sync", dc=bool(shift_to), off0=bool(shift_to))
    acts += sa
    chk += sc
    if shift_to:
        # the decision clock to the card's hour: shifted, settled, read again; the clock gate below runs on it
        sa, sc = shift("sh", shift_to[0], shift_to[1], "the card's own hour, whatever the real one")
        acts += sa
        chk += sc
        sa, sc = sync("sv2", "the sync after the shift", dc=True)
        acts += sa
        chk += sc
    for (tag, ev, active, why) in eves:
        acts += ev_read(tag, ev)
        chk += ev_checks(tag, ev, active, why)
    acts += [mark("ck"), lua("return trtwin('%s', %d, %d)" % (k, lo, hi), "the clock gate: %s" % window), w(1), mark("cke")]
    chk.append(E("wf %s clk=ok" % k, "lua", after="ck", before="cke", mn=1, premise=True, quote=GATE_NOTE % window))
    return acts, chk, lead_text


def hop_cmd(spot, what):
    return FLOOR.go(0, spot[0], spot[1], spot[2], what)


ARRIVED = A({"wait_streamed": True, "within": 60}, "the arrival: no teleport in flight, the loading cover down (a miss is cannot_judge)")


def to_graveyard(tag, why):
    """The hop to the graveyard as a player's arrival: the hop, GM off, 2 s, visible; the marks `<tag>0` / `<tag>1` hold the arrival's `seen` lines."""
    return [mark(tag + "0"), say(hop_cmd(GY, "the graveyard: its centre, the five spawn spots within 22 yd"), "FALLBACK, setup: the hop to the graveyard (%s)" % why), ARRIVED, w(10),
            say(".gm off", "the lead is a player from here on: a GM sees what a player does not"), w(2),
            say(".gm visible on", "the lead is visible: a unit sees, pulls and touches her as any player"), w(1), mark(tag + "1")]


def seen_count(entry, tag, n, quote, premise=False, mx=None):
    return E("seen %d " % entry, "wire", after=tag + "0", before=tag + "1", mn=n, mx=mx, per_unit=True, premise=premise, quote=quote)


def pass_step(name, text, tag, at_s, at, claims, why, dc=False):
    """One pass window: a sync, then from the server's hh:59:55 to 130 s after the boundary (SHEET 10.8; the boundary as the client's time is recorded)."""
    sa, sc = sync("y" + tag, "the sync before the %s pass" % at, dc=dc)
    a = sa + [until("return trtat(%d)" % (at_s - 5), every=1, mx=200, mk=tag + "s", c="the server's %s minus 5 s: the window opens (SHEET 10.8)" % at),
              until("return trtmark('%s', %d)" % (tag, at_s), every=1, mx=30, c="the server's %s:00 as the client's time: the pass's anchor (SC2)" % at),
              until("return trtsince('%s', 130)" % tag, every=1, mx=200, mk=tag + "e", c="until 130 s after %s:00: the passes of both events are done (C++ at most 60 s, rows at hh:mm:01)" % at)]
    a += [mark("r" + tag), lua("return trtrec('%s')" % tag, "recorded: the server's %s:00 on the client's clock (SC2)" % at), w(1), mark("r" + tag + "e")]
    chk = sc + [E("wf rec %s=read" % tag, "lua", after="r" + tag, before="r" + tag + "e", mn=1, premise=True, quote="the clock ran through %s:00; otherwise the pass cannot be placed" % at)]
    chk += claims
    chk.append(E("wf rec %s=read" % tag, "lua", after="r" + tag, before="r" + tag + "e", mn=1,
                 quote="SC2 (recorded): the seconds of each change after %s:00 are the wire lines' times against the line's `t=` (the server's %s:00 on the client's clock); %s" % (at, at, why)))
    return Step(name, text, a, chk, timeout=700)


def card_dawn():
    s0 = sm_setup("dawn", hms(9, 50), hms(9, 57, 59), "09:50:00-09:57:59", True,
                  [("v150", EVENT_NIGHT, True, "SC7: event 150 is active before 10:00 (the night window, `HE:200`: hours 22-23 and 0-9); otherwise the card is started in the wrong hours"),
                   ("v151", EVENT_DAY, False, "SC7: event 151 is not active before 10:00 (`HE:242`: the day window starts at 10)")],
                  "Setup: god mode, the decision clock set to 09:55, events 150 and 151 read (SC7, W6), the clock at 09:50-09:57", shift_to=(9, 55))
    # Night: the hop, LP1, then the wait to 09:58:30
    a = to_graveyard("n", "the vultures' spots, the Ghouls stand on them by night")
    a += [until("return trtat(%d)" % hms(9, 58, 30), every=5, mx=120, c="the wait for the decision clock's 09:58:30, about 2 min (at most 10 min)")]
    chk = [seen_count(GHOUL, "n", 5, "LP1: before 10:00 five Ghouls stand in the graveyard (`geC150`, `HE:192-204`): five `seen 846 ` units from the hop to 13 s after the arrival, and no more", premise=True, mx=5),
           spawns(GHOUL, GHOUL_G, "n0", "n1", "LP1: the five are the graveyard's spawns of 150, guids 1246388-1246392 (SHEET 9.1)", premise=True),
           gy_vultures_absent("n0", "n1", "MB2's premise: none of the graveyard's five Fleshrippers (guids 52594-52596, 90279, 90280) stands there before 10:00 (151 is off, `HE:242`); "
                              "Westfall's other 1109 spawns, 98 yd and more away, are not the graveyard's", premise=True)]
    s_night = Step("Night", "Pali hops to the graveyard before 10:00: five Rotten Ghouls stand at the vultures' spots (LP1)", a, chk, timeout=900)
    claims = [E("gone %d " % GHOUL, "wire", after="b10s", before="b10e", mn=5, per_unit=True,
                quote="LP10: at the first pass after 10:00:00 the five Ghouls of the graveyard leave (`HE:168-179`; rows: 150's schedule ends at 09:59): five `gone 846 ` units in 09:59:55-10:02:10"),
              spawns(GHOUL, GHOUL_G, "b10s", "b10e", "LP10: the five that leave are the spawns 1246388-1246392: a `gone 846 ` of each guid", prefix="gone %d " % GHOUL),
              E("seen %d " % VULTURE, "wire", after="b10s", before="b10e", mn=5, per_unit=True,
                quote="MB6: in the same window the five Fleshrippers come (`HE:210-221`; rows: 151's schedule starts at 10:00): five `seen 1109 ` units"),
              spawns(VULTURE, VULT_G, "b10s", "b10e", "MB6: the five that come are the spawns 52594-52596, 90279, 90280 (SHEET 9.1): a line of each guid in the window, the first is its `seen`")]
    s_pass = pass_step("Pass", "At 10:00 the Ghouls leave and the five Fleshrippers come (LP10, MB6, SC2 recorded)", "b10", hms(10, 0), "10:00", claims,
                       "C++ at most 60 s after the hour (module item 14), rows at 10:00:01 (D17)", dc=True)
    # Day: LP4 at his spot, then MB1 and MB2 at the graveyard
    a = [mark("l0"), say(hop_cmd(LP_AT, "his spot, 5 yd west of Leprithus"), "FALLBACK: the hop to his spot (891 yd from the graveyard; the flight is not played)"), ARRIVED, w(10),
         hold(15, mk="l1", c="LP4: 15 s at his spot, the window of the two forbids")]
    a += [mark("m0"), say(hop_cmd(GY, "the graveyard: its centre, the five spawn spots within 22 yd"), "FALLBACK: the hop back to the graveyard; the creatures streamed anew are the first sight MB1 reads"), ARRIVED, w(10), mark("m1"),
          hold(20, mk="m2", c="MB2: 20 s at the graveyard")]
    chk = [F("seen %d " % LEPRITHUS, "wire", after="l0", before="l1", quote="LP4: by day nothing at his spot (150 is off): no `seen 572 ` from the hop to 25 s after the arrival"),
           F("seen %d " % GHOUL, "wire", after="l0", before="l1", quote="LP4: no Ghoul at his spot by day: no `seen 846 ` in the same window"),
           E("seen %d " % VULTURE, "wire", after="m0", before="m1", mn=5, per_unit=True,
             quote="MB1: by day the hop back shows the five Fleshrippers (`HE:242`, 151 active): five `seen 1109 ` units"),
           spawns(VULTURE, VULT_G, "m0", "m1", "MB1: the five are the spawns 52594-52596, 90279, 90280: a line of each guid at the hop back, the first is its `seen`"),
           F("seen %d " % GHOUL, "wire", after="m0", before="m2", quote="MB2: by day no Ghoul in the graveyard (150 is off): no `seen 846 ` from the hop back to 20 s after the arrival")]
    s_day = Step("Day", "At his spot nothing stands by day (LP4); back at the graveyard five Fleshrippers and no Ghoul (MB1, MB2)", a, chk, timeout=400)
    steps = finish(Step("Setup", s0[2], s0[0], s0[1] + [FERR("s0", "a console error while the Setup plays")], control=True, timeout=300), [s_night, s_pass, s_day, clock_restored()])
    add_sm("wf-moonbrook-dawn", "Moonbrook-Graveyard", "Pali",
           "Westfall: at 10:00 the Ghouls leave Moonbrook's graveyard and the Fleshrippers come, nothing stands at Leprithus' spot by day (W6, SC7, LP1, LP10, MB6, MB1, MB2, LP4, SC2)",
           steps, 900, [
               "Lead faction: Pali (Alliance): Westfall is a Human zone and its quests are Alliance; the Fleshrippers and the Ghouls are hostile to both, so Pali watches (god mode) and One is not needed.",
               "THE CLOCK IS THE DECISION CLOCK, NOT THE REAL ONE (this card only; it overrides the sentences above about the card's real hours and the server's `Server Time:`). The lab worlds decide by "
               "`LabClock::Local()` = the real localtime plus an offset a GM sets with `.debug clock offset <seconds>` (whole minutes); the card sets it itself, so it runs at any real hour, and reads "
               "the clock from the `Decision clock:` line of `.server info` (the offset is shown in it). Worlds: w2 for C++, w1 for rows by default; any C++ / rows lab world, Linux or Windows. Release: "
               "`trt-0.2.1-0df1e971e-b383b27b03` or later.",
               "WINDOW: any real hour, not 02:00-03:00 real (event 152's map-0 console errors); the card shifts the decision clock to 09:55 in its Setup and clears it in its last step; about 12 min "
               "(at most 20 min). Run it with `--timeout` at least the card's `timeout`. STATE IT HOLDS: the world's decision clock offset for the length of the card (no event is started, stopped or "
               "disabled; god mode and the lead at the graveyard stay). It is ALONE ON ITS WORLD for the decision clock: no Darkmoon, Westfall or fireworks / goblets card on that world meanwhile. "
               "NOT WITH wf-moonbrook-dusk or wf-leprithus at the graveyard / Leprithus' spot at the same time. If a run is aborted before its last step the offset stays: `.debug clock clear` by hand "
               "before the next card on that world (a card started with an offset left is cannot_judge at its premise).",
               "THE STEPS: Setup (the decision clock's offset is 0 as the premise, then set to 09:55; SC7: 150 active and 151 not, W6 judged; the clock gate); Night (the hop, LP1: five Ghouls, the graveyard's five guids, "
               "none of its five Fleshrippers by guid, the wait to 09:58:30); "
               "Pass (a sync; LP10, MB6: the five `gone 846` and the five `seen 1109` by guid in 09:59:55-10:02:10, SC2 recorded); Day (the hop to his spot: LP4, no Leprithus and no Ghoul there "
               "by day; the hop back: MB1, the five Fleshrippers by guid, MB2, no Ghoul for 20 s); Clock restored (`.debug clock clear`, the offset reads 0). "
               "NOT AS THE SHEET HAS IT: MB1 and MB2 are read after the hop to his spot (LP4) and back, not at 10:03 in place: the wire's `seen` is the first sight and the five came at the pass, "
               "so a read at 10:03 in place would see no line; the hop away and back is the streaming that makes the state a first sight.",
           ])


def dusk_steps():
    s0 = sm_setup("dusk", hms(20, 50), hms(20, 57, 59), "20:50:00-20:57:59", True,
                  [("v151", EVENT_DAY, True, "SC7: event 151 is active before 21:00 (the day window `HE:242`: hours 10-20); otherwise the card is started in the wrong hours"),
                   ("v150", EVENT_NIGHT, False, "SC7: event 150 is not active before 22:00 (`HE:200`: the night window starts at 22)")],
                  "Setup: god mode, the decision clock set to 20:55, events 151 and 150 read (SC7, W6), the clock at 20:50-20:57", shift_to=(20, 55))
    a = to_graveyard("n", "the five Fleshrippers stand on the spots by day")
    a += [until("return trtat(%d)" % hms(20, 58, 30), every=5, mx=120, c="the wait for the decision clock's 20:58:30, about 2 min (at most 10 min)")]
    chk = [seen_count(VULTURE, "n", 5, "MB1 (the premise): before 21:00 five Fleshrippers stand in the graveyard (`HE:242`): five `seen 1109 ` units", premise=True),
           spawns(VULTURE, VULT_G, "n0", "n1", "MB1 (the premise): the five are the spawns 52594-52596, 90279, 90280 (SHEET 9.1)", premise=True)]
    s_day = Step("Day", "Pali hops to the graveyard before 21:00: five Fleshrippers at the spots (MB1)", a, chk, timeout=900)
    s_pass = pass_step("Pass", "At 21:00 the five Fleshrippers leave (MB5, SC2 recorded)", "b21", hms(21, 0), "21:00",
                       [E("gone %d " % VULTURE, "wire", after="b21s", before="b21e", mn=5, per_unit=True,
                          quote="MB5: at the first pass after 21:00:00 the five Fleshrippers leave (`HE:210-221`; rows: 151's schedule ends at 20:59): five `gone 1109 ` units in 20:59:55-21:02:10"),
                        spawns(VULTURE, VULT_G, "b21s", "b21e", "MB5: the five that leave are the spawns 52594-52596, 90279, 90280: a `gone 1109 ` of each guid", prefix="gone %d " % VULTURE)],
                       "C++ at most 60 s after the hour, rows at 21:00:01 (D17)", dc=True)
    # the empty hour: the decision clock jumps to 21:57 (a sync first, the offset after it), so the pass at the jump and the minutes up to 21:58 are the span judged
    jump_note = " (the decision clock jumps 21:03 → 21:57; the hour is judged by the pass at the jump and the minutes after it)"
    ja, jc = sync("yj", "the sync before the jump", dc=True)
    ka, kc = shift("sj", 21, 57, "three minutes before the empty hour ends; the next pass crosses 22:00 on the natural minute")
    la, lc = sync("yj2", "the sync after the jump", dc=True)
    a = [mark("j")] + ja + ka + la + [until("return trtat(%d)" % hms(21, 58), every=1, mx=150, mk="e1", c="until the decision clock's 21:58:00: the end of the empty hour (D20), at most about a minute after the jump")]
    chk = jc + kc + lc + [
        gy_vultures_absent("j", "e1", "SC1: 21:02:10-21:58:00 the graveyard is empty (no window covers the hour, `HE:200`, `HE:242`; rows: 5400050 ends 20:59, 5400053 starts 22:00): no line of its five Fleshrippers (by guid)" + jump_note),
        F("seen %d " % GHOUL, "wire", after="j", before="e1", quote="SC1: and no `seen 846 `, the same hour" + jump_note)]
    s_empty = Step("Empty hour", "21:02-21:58 nothing stands in the graveyard (SC1, D20); the decision clock jumps 21:03 → 21:57", a, chk, timeout=400)
    s_night = pass_step("Night", "At 22:00 the five Ghouls come (LP11, SC2 recorded)", "b22", hms(22, 0), "22:00",
                        [E("seen %d " % GHOUL, "wire", after="b22s", before="b22e", mn=5, mx=5, per_unit=True,
                           quote="LP11: at the first pass after 22:00:00 the five Ghouls of the graveyard come (`HE:168-179`; rows: 150's schedule starts at 22:00): five `seen 846 ` units in 21:59:55-22:02:10, and no more"),
                         spawns(GHOUL, GHOUL_G, "b22s", "b22e", "LP11: the five are the spawns 1246388-1246392: a line of each guid in the window, the first is its `seen`")],
                        "C++ at most 60 s after the hour, rows at 22:00:01 (D17)", dc=True)
    a = [until("return trtsince('b22', 180)", every=1, mx=200, mk="x1", c="until 180 s after 22:00 (22:03:00)")]
    chk = [gy_vultures_absent(None, "x1", "LP2: by night no Fleshrippers in the graveyard (151 is off): no line of its five (by guid) from 22:02:10 to 22:03:00")]
    s_after = Step("After", "By night no vulture in the graveyard (LP2)", a, chk, timeout=300)
    s_clear = clock_restored()
    steps = finish(Step("Setup", s0[2], s0[0], s0[1] + [FERR("s0", "a console error while the Setup plays")], control=True, timeout=300), [s_day, s_pass, s_empty, s_night, s_after, s_clear])
    return steps


def clock_restored():
    """The last step of a decision-clock card: the offset is cleared and read back as 0."""
    a = [mark("c0"), lua("return trtoffdrop()", "the stamp of the last `Decision clock:` line is dropped, so only the lines after the clear answer"), say(".debug clock clear", "FALLBACK, a GM act: the decision clock's offset cleared"), w(1.5),
         say(".server info", "the decision clock and the real one, read after the clear"), w(1.5), lua("return trtoffnow()", "the offset the last `Decision clock:` line showed"), w(1), mark("c1")]
    chk = [E("Decision clock offset cleared.", "chat", after="c0", before="c1", mn=1, quote="the server took the clear: `Decision clock offset cleared.`"),
           E("(offset 0 s)", "chat", after="c0", before="c1", mn=2, literal=True, quote="the clear's `Decision clock:` line and `.server info`'s both show `(offset 0 s)`"),
           E("wf clock off=0", "lua", after="c0", before="c1", mn=1, quote="the last `Decision clock:` line shows offset 0 (`wf clock off=<n>` with any other n, or none, is red): the world's clock is the real one again")]
    return Step("Clock restored", "The decision clock's offset is cleared (the world decides by its real clock again)", a, chk, timeout=120)


def card_dusk():
    steps = dusk_steps()
    add_sm("wf-moonbrook-dusk", "Moonbrook-Graveyard", "Pali",
           "Westfall: at 21:00 the Fleshrippers leave Moonbrook's graveyard, the hour is empty, at 22:00 the Ghouls come (W6, SC7, MB1, MB5, SC1, LP11, LP2, SC2)",
           steps, 1200, [
               "Lead faction: Pali (Alliance): Westfall is a Human zone and its quests are Alliance; the Fleshrippers and the Ghouls are hostile to both, so Pali watches (god mode) and One is not needed.",
               "THE CLOCK IS THE DECISION CLOCK, NOT THE REAL ONE (this card only; it overrides the sentences above about the card's real hours and the server's `Server Time:`). The lab worlds decide by "
               "`LabClock::Local()` = the real localtime plus an offset a GM sets with `.debug clock offset <seconds>` (whole minutes); the card sets it itself, so it runs at any real hour, and reads "
               "the clock from the `Decision clock:` line of `.server info` (the offset is shown in it). Worlds: w2 for C++, w1 for rows (Windows first); any world stays true in prose. Release: "
               "`trt-0.2.1-0df1e971e-b383b27b03` or later.",
               "WINDOW: any real hour, not 02:00-03:00 real (event 152's map-0 console errors); the card shifts the decision clock to 20:55 in its Setup, jumps it from 21:03 to 21:57 after the Pass step and "
               "clears it in its last step; about 16 min (at most 25 min). Run it with `--timeout` at least the card's `timeout`. STATE IT HOLDS: the world's decision clock offset for the length of the card (no event "
               "is started, stopped or disabled; god mode and the lead at the graveyard stay). It is ALONE ON ITS WORLD for the decision clock: no Darkmoon, Westfall or fireworks / goblets card on that world "
               "meanwhile. NOT WITH wf-moonbrook-dawn or wf-leprithus at the graveyard / Leprithus' spot at the same time. If a run is aborted before its last step the offset stays: `.debug clock clear` by hand "
               "before the next card on that world (a card started with an offset left is cannot_judge at its premise).",
               "THE STEPS: Setup (the decision clock's offset is 0 as the premise, then set to 20:55; SC7: 151 active and 150 not, W6 judged; the clock gate); Day (the hop, MB1 as the premise by guid, the wait to 20:58:30); Pass (a sync; MB5: "
               "the five `gone 1109` by guid in 20:59:55-21:02:10, SC2 recorded); Empty hour (the decision clock jumps to 21:57; SC1: no `seen 1109` and no `seen 846` from the jump to 21:58:00); Night (a sync; LP11: the five `seen 846` by guid "
               "in 21:59:55-22:02:10, SC2 recorded); After (LP2: no `seen 1109` to 22:03:00); Clock restored (`.debug clock clear`, the offset reads 0).",
           ])


def card_leprithus():
    s0 = sm_setup("lep", hms(22, 5), hms(9, 45, 59), "22:05:00-09:45:59", False,
                  [("v150", EVENT_NIGHT, True, "SC7: event 150 is active by night (22:00-09:59, `HE:200`): Leprithus and the Ghouls stand; otherwise the card is started in the wrong hours"),
                   ("v151", EVENT_DAY, False, "SC7: event 151 is not active by night (`HE:242`)")],
                  "Setup: god mode on (off after the hop and the heal), the decision clock set to 22:05, events 150 and 151 read (SC7, W6), the clock at 22:05-09:45 and not 01:55-03:00",
                  shift_to=(22, 5))
    acts, chk0, text0 = s0
    acts += [mark("cg"), lua("local n = trtnow() return 'wf lep not0203=' .. ((n >= %d and n < %d) and 'no' or 'yes')" % (hms(1, 55), hms(3, 0)),
                             "the clock again: not 01:55-03:00 (the card's 4 min must not reach event 152's map-0 console errors at 02:00-03:00)"), w(1), mark("cge")]
    chk0 = chk0 + [E("wf lep not0203=yes", "lua", after="cg", before="cge", mn=1, premise=True,
                     quote="the server clock is not in 01:55-03:00 (event 152 makes map-0 console errors at 02:00-03:00); otherwise the card cannot be judged"),
                   FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", text0, acts, chk0, control=True, timeout=300)

    # Hop: LP3 at the arrival, the respawn FALLBACK (LP8, recorded), then One's health
    a = [say(hop_cmd(GY, "the graveyard"), "FALLBACK, setup: away first: a run that follows another one logs in at his spot, and nothing there would be streamed anew"), ARRIVED, w(2),
         mark("h0"), say(hop_cmd(LP_AT, "his spot, 5 yd west of Leprithus; the Ghouls stand east of him"), "FALLBACK, setup: the one hop to Leprithus' spot"), ARRIVED, w(10),
         say(".gm off", "One is a player from here on: a GM sees what a player does not"), w(2),
         say(".gm visible on", "One is visible: Leprithus and the Ghouls see him as any player"), w(1), mark("h1"),
         say(".respawn", "LP8, the FALLBACK, sent while nothing is selected: every dead creature in sight comes back (Leprithus has a 12 h respawn, so a kill earlier this night "
                         "leaves his corpse; the Ghouls' too); a living one is left as it is"), w(3),
         lua("return trtlp()", "Leprithus as One finds him after the FALLBACK (the fight's premise)"), w(1), mark("h2"),
         lua("TargetUnit('player') return 'self'", "the GM command names One: `.modify hp` takes the server's selection"), w(0.5),
         say(".modify hp 500000", "FALLBACK, setup: One's health 500000 (it sets the maximum too): the poison must land and the kill is One's"), w(1),
         mark("gf"), say(".god off", "FALLBACK, setup: god mode off after the hop and the heal (the poison must land)"), w(1), mark("gfe"),
         say(hop_cmd(GY, "the graveyard"), "FALLBACK, setup: away again: the server looks for a new foe only after a move of some yards"), ARRIVED, w(2),
         say(".go creature 28458", "FALLBACK: the lead arrives once more, a player this time, on Leprithus himself: a hostile does not start on a lead who stopped being a GM where he stands, "
                                  "and he sees a lead 41 levels above him only within 5 yd"), ARRIVED, w(3)]
    chk = [E("Mode GOD : [OFF]", "chat", after="gf", before="gfe", mn=1, premise=True, quote="the lead's god mode is off (the poison must land)"),
           spawns(LEPRITHUS, [LEP_G], "h0", "h2", "LP3: by night Leprithus' spawn 28458 (`geC150`) is at his spot at the arrival: a line of its guid from the hop to the end of the respawn FALLBACK "
                                                  "(alive, the corpse of an earlier kill, or brought back by the FALLBACK after a looted corpse is gone: each way 150 has spawned him)"),
           spawns(GHOUL, LP_GHOUL_G, "h0", "h2", "LP3: and the two Ghouls of his spot, spawns 1246384 and 1246385 (`geC150`): a line of each guid in the same window"),
           E("seen %d hp 0/" % LEPRITHUS, "wire", after="h0", before="h1", mn=0, mx=1000, quote="LP8 (recorded): his corpse at the arrival (a kill earlier this night), the case the `.respawn` FALLBACK is for"),
           E("wf lp=alive", "lua", after="h1", before="h2", mn=1, premise=True, quote="Leprithus is alive after the FALLBACK (the fight's premise); otherwise Hold, Kill and Loot cannot be judged")]
    s_hop = Step("Hop", "One hops to Leprithus' spot by night: Leprithus and two Ghouls are there (LP3)", a, chk, timeout=300)

    # Hold: LP5, LP6
    a = [until("if UnitName('target') ~= 'Leprithus' then TargetByName('Leprithus', true) return false end return true", every=1, mx=15, c="One selects Leprithus (he is hostile and comes)"), w(0.5),
         A({"melee": True}, "One holds melee with him as a player does (no swing of his own: Leprithus comes and starts the fight)"),
         hold(25, mk="x1", c="LP5: 25 s of his fight (his Wither Touch every 12-20 s, his poison on a hit)")]
    chk = [E("spell 4974 by %d" % LEPRITHUS, "wire", after="s2", before="x1", mn=1, quote="LP5: Wither Touch 4974 on his victim, at least once in the 25 s of his fight (spell list 5720, every 12-20 s)"),
           E("aura+ player 744", "wire", after="s2", before="x1", mn=0, mx=1000, quote="LP6 (recorded): the melee poison 744 on One, from Leprithus' Poison Proc 3616 (EventAI 57201)")]
    s_hold = Step("Hold", "Leprithus attacks One, who does not swing: Wither Touch lands (LP5, LP6 recorded)", a, chk, timeout=200)

    # Kill: AttackTarget, the kill, the Ghouls
    a = [lua("trtL0 = trtcount(1314) + trtcount(1387) return 'wf bag0=' .. trtL0", "the bag count of Ghoul Fingers 1314 plus Ghoulfang 1387 before the kill"), w(1),
         say(".god on", "FALLBACK: god mode for the kill (Wither Touch lowers Stamina, which takes the set health back to the lead's own)"), w(1),
         A({"melee": True}, "One holds melee with him and swings (AttackTarget once he is within 9.9 yd)"),
         until("if trtkill('Leprithus') then return true end if CheckInteractDistance('target', 3) then SendChatMessage('.damage 99999', 'SAY') end return false", every=2, mx=60, mk="k1",
               c="FALLBACK, a GM act: One faces Leprithus and `.damage 99999` kills him in reach (the lead wears no weapon and has no weapon skill, so its swings do not end the fight); the kill is One's"),
         until("if trtghouls() then return true end if CheckInteractDistance('target', 3) then SendChatMessage('.damage 99999', 'SAY') end return false", every=2, mx=90, mk="g1", c="the Ghouls after him: One fights each that comes, the nearest first, until none stands within 28 yd"), w(1)]
    chk = [E("hp- %d 0/" % LEPRITHUS, "wire", after="s3", before="k1", mn=1, premise=True, quote="Leprithus died by One's hand (the wire's `hp- 572 0/`); otherwise there is no corpse to loot and LP7 cannot be judged")]
    s_kill = Step("Kill", "One kills Leprithus and the Ghouls (LP7's premise)", a, chk, timeout=500)

    # Loot: LP7
    a = [lua("CloseLoot() SetCVar('autoLootDefault', '1') return 'autoloot on'", "the player's shift-click loot (each row is taken as the window opens)"),
         say(".go creature %d" % LEP_G, "FALLBACK, loot: the one hop to his corpse (the Ghoul fight after him can end beyond the click's reach; `.go creature` follows the live spot)"), w(2),
         click(LEP_G, "LP7: One opens Leprithus' corpse (a click on his spawn)"), w(1.5),
         until("trtloot() return trtcount(1314) + trtcount(1387) > trtL0", every=1, mx=15, mk="lt", c="One takes what the corpse holds: Ghoul Fingers 75 % or Ghoulfang 25 %, always one (`clt572` group 5), at most 15 s"),
         lua("return 'wf bagd=' .. (trtcount(1314) + trtcount(1387) - trtL0)", "the bag count after the loot minus the one before"), w(1), mark("lte")]
    chk = [E("wf bagd=1", "lua", after="lt", before="lte", mn=1, quote="LP7: the loot is exactly one of Ghoul Fingers 1314 / Ghoulfang 1387: the bag count of the two is up by 1 (`clt572` group 5, one always)")]
    s_loot = Step("Loot", "One loots Leprithus: exactly one Ghoul Fingers or Ghoulfang (LP7)", a, chk, timeout=200)

    steps = finish(setup, [s_hop, s_hold, s_kill, s_loot, clock_restored()])
    add_sm("wf-leprithus", "Leprithus", "One",
           "Westfall: by night Leprithus and two Ghouls stand at his spot, Wither Touch lands, and his loot is one Ghoul Fingers or Ghoulfang (W6, SC7, LP3, LP5, LP6, LP7)",
           steps, 360, [
               "Lead faction: One (Alliance content: Westfall is a Human zone; Leprithus and the Rotten Ghouls are hostile to both factions): One fights as a Warrior, Pali is not needed.",
               "THE CLOCK IS THE DECISION CLOCK, NOT THE REAL ONE (this card only; it overrides the sentences above about the card's real hours and the server's `Server Time:`). The lab worlds decide by "
               "`LabClock::Local()` = the real localtime plus an offset a GM sets with `.debug clock offset <seconds>` (whole minutes); the card sets it itself, so it runs at any real hour, and reads "
               "the clock from the `Decision clock:` line of `.server info` (the offset is shown in it). Worlds: w2 for C++, w1 for rows (Windows first); any world stays true in prose. Release: "
               "`trt-0.2.1-0df1e971e-b383b27b03` or later.",
               "WINDOW: any real hour, not 02:00-03:00 real (event 152's map-0 console errors); the card shifts the decision clock to 22:05 in its Setup (event 150 starts on the pass the shift wakes, "
               "so Leprithus and the Ghouls spawn before the hop) and clears it in its last step (150 then ends by the real clock and they leave); about 6 min (at most 10 min). Run it with `--timeout` "
               "at least the card's `timeout`. It is ALONE ON ITS WORLD for the decision clock: no Darkmoon, Westfall or fireworks / goblets card on that world meanwhile. If a run is aborted before its "
               "last step the offset stays: `.debug clock clear` by hand before the next card on that world (a card started with an offset left is cannot_judge at its premise). "
               "No overlay. STATE IT HOLDS: the world's decision clock offset for the length of the card; Leprithus has a 12 h respawn, "
               "so a kill earlier the same night leaves his corpse: the Hop step sends `.respawn` with nothing selected (every dead creature in sight comes back, a FALLBACK; his corpse at the arrival "
               "is recorded as LP8) and the card kills him again (the corpse stays until his 12 h respawn or the next run's `.respawn`); no `.event`; god mode ON until the hop and the heal, then OFF, and One's health 500000 for the fight. "
               "NOT WITH wf-moonbrook-dawn / wf-moonbrook-dusk at Leprithus' spot at the same time.",
               "THE STEPS: Setup (the decision clock's offset is 0 as the premise, then set to 22:05; SC7: 150 active and 151 not, W6 judged; the clock gate and not 01:55-03:00); Hop (LP3: the guids of Leprithus 28458 and the Ghouls 1246384 / 1246385 at the arrival, "
               "LP8 recorded, the `.respawn` FALLBACK, Leprithus alive as the premise, then `.modify hp` and `.god off`); Hold (LP5: `spell 4974 by 572` at least once in 25 s of melee hold "
               "with no swing of One's, LP6 `aura+ player 744` recorded); Kill (AttackTarget and the kill, the Ghouls after him); Loot (LP7: the bag count of 1314 plus 1387 up by exactly 1); "
               "Clock restored (`.debug clock clear`, the offset reads 0). "
               "NOT AS THE SHEET HAS IT: (1) LP3's `within 3 s of the hop` is the arrival: the window from the hop command to 13 s after the client has the scene (a teleport's load takes "
               "about 8 s, so a 3 s window from the command would end before the arrival); (2) `.modify hp 500000` follows the `.respawn` (with One selected first, `.respawn` would name "
               "One and refuse: `select a creature`).",
           ])


SMALL = []


class SmallCard:
    def __init__(self, cid, group, lead, title, steps, est, header):
        self.cid, self.group, self.lead, self.title, self.steps, self.est, self.header = cid, group, lead, title, steps, est, header
        self.timeout = timeout_of(est)


def add_sm(cid, group, lead, title, steps, est, header):
    SMALL.append(SmallCard(cid, group, lead, title, steps, est, header))


def render_small(c):
    L = []
    L.append("# GENERATED by test-cases/Westfall/wf_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Westfall/SHEET.md (section 10: 10.3 the mechanic rows, 10.7 the card plan, 10.8 the card spec; the rows of 9.2 are cited in the quotes).")
    L.append("# C++ run: i1 / i2 / w2 (the module loaded). Rows run: i3 / w1. The same clauses on every world; the real hours of the card's window (its header).")
    L.append("# Plays like a player: %s stands at the spawns and reads the wire; GM only for the hops, god mode and the reads (`.event <id>`). Every other GM line is a FALLBACK, marked where it stands." % c.lead)
    for ln in wrap_comment("# ", HEADER_SM):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append("trash_why = %s" % jstr("the graveyard's own spawns are the subject (the Fleshrippers and the Ghouls are watched or fought where a step says so); nothing else hostile stands near the "
                                    "graveyard or Leprithus' spot, and a level 60 draws no aggro from anything else there"))
    if "leprithus" in c.cid:
        L.append("god_off_reason = %s" % jstr("the subject is Leprithus' poison: Wither Touch and the melee poison must land on the lead, who has 500000 health for it"))
    L.append("setup_reason = %s" % jstr("the fixed cost of a run: the hop to the spawns (no game_tele names the places), god mode as the card says, the events read and the clock gate"))
    L.append("")
    L.append("[needs]")
    L.append('module = "mod-zone-westfall"')
    L.append("exclusive_world = true")
    L.append('knobs = ["clock"]')
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "wf"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Westfall"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-westfall/",')
    L.append('  "src/game/HardcodedEvents.cpp",')
    L.append("]")
    L.append('dungeon = "Westfall"')
    L.append("depends = [")
    for d in ["core:src/game/GameEventMgr.cpp", "core:modules/mod-zone-westfall/", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = [%s]" % jstr(c.lead))
    L.append("group = false")
    L.append("")
    for st in c.steps:
        luaends = set(d.get("before") for d in st.checks if d.get("log") == "lua" and d.get("before"))
        acts2 = []
        for (d, cm) in st.actions:
            if "mark" in d and d["mark"] in luaends and acts2 and "lua" in acts2[-1][0]:
                acts2.append(({"wait": 1}, "margin: the chunk's line lands before the mark"))
            acts2.append((d, cm))
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        if st.timeout:
            L.append("timeout = %d" % st.timeout)
        L.append("actions = [")
        for (d, cm) in acts2:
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


def main():
    card_lost()
    card_tome()
    card_group()
    card_dawn()
    card_dusk()
    card_leprithus()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
    for c in SMALL:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render_small(c))
    DIRTY.extend(FLOOR.finish())
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:")
            for p in DIRTY:
                print("  " + p)
            sys.exit(1)
        print("up to date: %d cards" % (len(CARDS) + len(SMALL)))
    else:
        print("wrote %d cards%s" % (len(CARDS) + len(SMALL), (", changed " + str(len(DIRTY))) if DIRTY else ""))


if __name__ == "__main__":
    main()
