import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Eastern-Plaguelands/ep_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []


# Card -> code it exercises outside the zone's own module.
SHARED_PATHS_BY_CARD = {"ep-smokey": ["modules/mod-miscellaneous/src/gameobject_scripts.cpp"]}

ROWS_UPDATES_BY_CARD = {"ep-caravan": ["rows:20261118460000"], "ep-smokey": ["rows:20261118630000"]}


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
        st.checks = list(st.checks) + ([FERR(mk)] if st.ferr else [])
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
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None, ferr=True):
        self.name = name
        self.ferr = ferr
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







# ==== Eastern Plaguelands pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "ep_floor.tsv"), "test-cases/Eastern-Plaguelands/ep_cards.py", check=CHECK_ONLY)

TRIGGER = (1446.8, -3694.27, 76.6)  # Defender spawn Davil Lightfire / Captain Redpath / Joseph Redpath (the battle's DarrowshireEvent spot 7)
M_STAND = (1445.27, -3632.6, 80.2)  # 37.8 yd from Joseph's first stop and from Pamela's spawn: their says reach it only with ListenRange.Say >= 38 (conf.dist 40, code default 25)
PAM_STAND = (1448.0, -3612.0, 84.05)  # 12.6 yd from Pamela's stand (1450.7, -3600.0)
SMOKEY_AT = (2801.1, -3759.4, 126.2)  # 2 yd from the mark 45697, inside its radius 4
FB_TRIG = FLOOR.go(0, TRIGGER[0], TRIGGER[1], TRIGGER[2], "the battle's trigger spot: One stands where Davil, Captain Redpath and Joseph are summoned, the summons walk away from it")
FB_M = FLOOR.go(0, M_STAND[0], M_STAND[1], M_STAND[2], "where Joseph's walk and Pamela's lines are heard: within 40 yd of Joseph's first stop and of Pamela")
FB_PAM = FLOOR.go(0, PAM_STAND[0], PAM_STAND[1], PAM_STAND[2], "a stand 12 yd from Pamela Redpath, for the follow in")
FB_JOSEPH = FLOOR.go(0, 1445.0, -3692.5, 76.6, "1.9 yd from Joseph's summon spot")
FB_SMOKEY = FLOOR.go(0, SMOKEY_AT[0], SMOKEY_AT[1], SMOKEY_AT[2], "2 yd from the Mark of Detonation 45697, inside its radius of 4")

CHROMIE, CHROMIE_GUID = "Chromie", 45453
SMOKEY, SMOKEY_GUID = "Smokey LaRue", 68930
DIDIER_GUID = 1383
ERIS_GUID = 1173086
Q_DS, QT_DS = 5721, "The Battle of Darrowshire"
Q_SM, QT_SM = 6041, "When Smokey Sings, I Get Violent"
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_DIDIER = ("npc_guard_didierAI", ROWS_AI)
CLS_ERIS = ("npc_eris_havenfireAI", ROWS_AI)

TXT = {  # the monster-say record: pattern (plain find; a leading = is an exact match) per broadcast text (benilla's text, unverified)
    "7358": "to arms! The Scourge", "7343": "Do not lose hope", "7344": "snuffing it out", "7346": "nightmare ends",
    "7368": "Horgus is slain", "7227": "wounds are too severe", "7355": "Rally", "7471": "Your life ends",
    "7357": "Darrowshire is defeated", "7407": "Darrowshire is saved", "7366": "Darrowshire is lost",
    "7397": "Are you there, honey", "7399": "=Daddy!", "7400": "re back", "7401": "go play", "7398": "Hahah",
    "7402": "I missed you so much", "7403": "I missed you too", "12118": "Poor little donkey",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\\'")) for k, v in TXT.items()) + " } "


AOE = ".aoedamage 100000 30"
LUA_EP = (
    _pat() + "trtSay = {} trtCnt = {} trtDie = {} trtDieN = 0 "
    # the record: monster says, yells and emotes (the time of the first hearing and the count per text), the `.gps` parse, the "X dies." lines of hostile
    # and friendly units, the blows of One's
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(tostring(arg1), '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDieN = trtDieN + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then trtHL = GetTime() "
    "else for k, p in pairs(trtPat) do local m = false if string.sub(p, 1, 1) == '=' then m = (tostring(arg1) == string.sub(p, 2)) "
    "else m = string.find(tostring(arg1), p, 1, true) end if m then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() end end end end end) end "
    "trtSay = {} trtCnt = {} trtDie = {} trtDieN = 0 return 'ep watch' end "
    "function trtyes(k) return 'ep said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') end "
    # the first hearings of the lines in the order given: ok, or the first that is missing or came before its predecessor
    "function trtorder(l) local p = 0 for _, k in ipairs(l) do local t = trtSay[k] if not t then return 'ep order=missing ' .. k end "
    "if t < p then return 'ep order=off ' .. k end p = t end return 'ep order=ok' end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'ep q=complete' elseif d == -1 then return 'ep q=failed' end return 'ep q=open' end end return 'ep q=absent' end "
    # the objectives of the quest by its title: 'ep obj done=<n> of <m>' and the objective texts (a record, tolerant substrings are judged)
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local n = GetNumQuestLeaderBoards() local d = 0 local s = '' for j = 1, n do local tx, ty, dn = GetQuestLogLeaderBoard(j) if dn then d = d + 1 end "
    "s = s .. ' [' .. tostring(tx) .. ']' end return 'ep obj done=' .. d .. ' of ' .. n .. s end end return 'ep obj none' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'ep unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'ep unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'ep unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'ep dlg=' .. tostring(t) end "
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
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount), and the use of one by its id
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'ep use=' .. id end end end return 'ep use=none' end "
    # an open gossip frame: the options and the page text (its first 200 and last 200 characters), benilla's frames, unverified
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'ep ' .. tag .. ' closed' end "
    "local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return 'ep ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' ... ' .. string.sub(t, -200) end "
    # the follow tick: the unit by name selected, followed; true within `r` yd by the client's own range (2 = 11.1, 3 = 9.9 yd)
    "function trtfd(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    # the click's reach: the client's service range is 5.56 yd, closer than any CheckInteractDistance range, so One follows on for `n` ticks inside 9.9 yd
    "function trtnear(n, nm) if trtfd(nm, 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    # one tick of a fight: a living enemy within 28 yd (by the full names when `nm` is a list) selected, the swing started only within 9.9 yd, not before the
    # target has been in reach for 0.4 s (the until's face turns One to a new or a near target first: a swing in the tick of the pick was refused for facing,
    # w2-20261116-005326 00:58:14.444, the next blow 130 ms later), and again while no blow of One's has been read for 4 s, at most once in 2.5 s; the lab's FALLBACK blow (`.aoedamage 100000 30`, One's valid targets only: the
    # Darrowshire allies are friendly) `aoe` seconds into the fight, at most once in 5 s, counted in trtAoeN
    "function trtfg(nm, aoe) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return true end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil trtFgR = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end else TargetNearestEnemy() end "
    "if not ok() then ClearTarget() return false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end "
    "if CheckInteractDistance('target', 3) then trtFgR = trtFgR or GetTime() else trtFgR = nil end "
    "if trtFgR and GetTime() - trtFgR >= 0.4 and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    # one tick of the guard on a friendly unit `n` (no swing: a foe still running in is beyond reach): the unit selected by name and followed; while it is in
    # combat and near, the FALLBACK blow (`.aoedamage 100000 30`) `aoe` seconds into its fight (not at all with aoe nil), at most once in `aoe` s, counted
    # in trtAoeN; true when it is dead
    "function trtgd(n, aoe) if UnitName('target') ~= n then TargetByName(n, true) return false end if UnitHealth('target') <= 0 then return true end "
    "if not CheckInteractDistance('target', 2) then FollowUnit('target') return false end "
    "if UnitAffectingCombat('target') then FollowUnit('target') if not trtGd0 then trtGd0 = GetTime() end "
    "if aoe and GetTime() - trtGd0 >= aoe and GetTime() - (trtAoe or 0) >= aoe then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end return false end trtGd0 = nil return false end "
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 return 'ep helpers'")

GM_OFF = [say(".gm off", "One is a player again: the accepts, the clicks, the fights, the walk, the dialogs and the turn-in are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there; the player selects himself first (`.gps` reads the selection). A plain wait, not a wait_for."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", GPS), w(2)]


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var` (a clock global; never reached while it is nil, then the maximum ends the hold)."""
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def say_hold(key, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold until `secs` seconds after the first hearing of the line `key` in the monster-say record."""
    return until("return trtSay['%s'] ~= nil and GetTime() - trtSay['%s'] >= %g" % (key, key, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid, or by its exact name (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def here(tag, x, y, z, near, why):
    """The player's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the GM `.gps` reads the selection"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the player's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'ep %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'ep %s ok ' .. t end return 'ep %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("ep %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>]" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def aiinfo_read(what, tag="ai"):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, row_note, judged=False, tag="ai"):
    """The class read: a premise (the module class, or any of the rows' tolerant classes), or with `judged` the module class alone (DC1)."""
    if judged:
        out = [E(cls[0], "chat", any_=["CreatureEventAI"], after=tag, before=tag + "e", mn=1,
                 quote="DC1: %s answers `.npc aiinfo` with %s, the module's AI (`CreatureAISelector.cpp:44-46`), on the C++ worlds, or CreatureEventAI on the rows worlds (%s); "
                       "the react state is not in the reply, so the class is the proof" % (who, cls[0], row_note))]
    else:
        out = [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
                 quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI) or %s (the rows world: %s); neither, "
                       "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note))]
    out.append(E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"))
    return out


def walk_fallback(tag, x, y, fb, near, why):
    """The player's place by `.gps` after a walk (GM off: the command asks the account's level), and the point by `.go xyz` if the walk did not bring
    him within `near` yd of (x, y)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the `.gps` reads the selection"), w(0.5),
            mark(tag), say(".gps", "FALLBACK, a GM read: the player's place at the end of the walk"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'ep %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'ep %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), "the distance to the walk's end"), w(1),
            lua("if not trtD or trtD > %d then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "return 'ep %s=fallback' end return 'ep %s=walked'" % (near, fb, tag, tag), "FALLBACK: %s" % why), w(4)]


def legs(*legs_):
    """A walk by straight legs, each (point, why) (a walk_to is one straight line; the runner stops it at a wall)."""
    return [A({"walk_to": list(pt)}, why) for pt, why in legs_]


def fight_acts(name, key, first_mk, kill_mk, aoe, who):
    """Walk in with the melee hold, swing from reach until a blow of the lead's has been read (mark `first_mk`), then fight on to the kill."""
    n = esc(name)
    return [lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtFgR = nil return 'ep fight armed'", "the fight counts start afresh"),
            A({"melee": True}, "One holds melee with the selected %s as a player does: turned to it and within reach" % name),
            until("trtfg({'%s'}, %d) return trtHL ~= nil and trtHL >= trtF0" % (n, aoe), every=0.5, mx=120, mk=first_mk, face=True,
                  c="%s: the swing starts only within 9.9 yd and again while no blow has been read for 4 s; the mark is the first blow of One's in the combat log" % who),
            until("trtfg({'%s'}, %d) return (trtDie['%s'] or 0) >= 1" % (n, aoe, n), every=0.25, mx=int((aoe + 120) / 0.25), mk=kill_mk, face=True,
                  c="One fights it down (FALLBACK `%s` after %d s, count recorded) until the combat log's \"%s dies.\"" % (AOE, aoe, name)),
            A({"melee": False}, "the melee hold ends"), w(1)] + lread("fr_" + key, "return 'ep fight %s aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDie['%s'] or 0)" % (key, n),
                                                                  "a record, not judged: the FALLBACK blows, the swings and the deaths of the fight")


def setup_dar(what):
    """Setup of both Darrowshire cards: god mode, Chromie's accept of 5721 (the bundle), the hop to the trigger spot, the premises, GM off."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_EP, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the fight tick"),
            lua("return trtwatch()", "the monster-say record, the death record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % CHROMIE_GUID, "FALLBACK, setup: the hop to Chromie (no game_tele names the place)"), w(8)]
    acts += list(GM_OFF)
    acts += pick_unit(CHROMIE)
    acts += [click(CHROMIE_GUID, "One's click on Chromie opens her dialog"), w(1),
             until("local r = trtaccept('%s') return r == 'accepted'" % QT_DS, every=1, mx=10, mk="acc",
                   c="One presses Accept on 5721 \"%s\" (the bundle 15209 comes with it)" % QT_DS), w(1)]
    acts += status_read("q0", Q_DS, "5721 after the accept: the server's own state")
    acts += lread("bd", "return 'ep bundle=' .. (trtcount(15209) >= 1 and 'yes' or 'no')", "the Relic Bundle 15209 is in the bags", wait=0.5)
    acts += [say(".gm on", "FALLBACK, setup: the hop to the trigger spot"), w(1), say(FB_TRIG, "FALLBACK, setup: the shortest legal way to the subject, the spot where the summons start"), w(8)]
    acts += here("pl", TRIGGER[0], TRIGGER[1], TRIGGER[2], 8, "the place read after the hop: One on the trigger's level, within 8 yd")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su"), mark("ai")]
    chk = [E("Quest ID: 5721 - [INCOMPLETE]", "chat", after="q0", before="q0e", mn=1, premise=True,
             quote="5721 is on the quest log after the accept, not complete (`Commands.cpp:4276`); otherwise Chromie did not give it and the card cannot be judged"),
           E("ep bundle=yes", "lua", after="bd", before="bde", mn=1, premise=True,
             quote="the accept put the Relic Bundle 15209 in the bags (an earlier run's leftover bundle counts the same); otherwise the card cannot be judged"),
           here_check("pl", "same-level: the hop put One on the trigger's level (|dz| < 3 yd) within 8 yd (2D) of (1446.8, -3694.27); otherwise cannot judge"),
           F("seen 10948", "wire", after="pl", before="su", premise=True,
             quote="DS2: no Darrowshire Defender is seen at the trigger's spot before the use: no battle runs (the one-battle rule); otherwise an earlier battle is still on and the card cannot be judged"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", what, acts, chk, control=True)


def use_step():
    acts = [mark("U"), lua("trtU = GetTime() return trtuse(15209)", "One uses the Relic Bundle from the bags (UseContainerItem): the battle's start; trtU is the clock"), w(4)]
    chk = [E("ep use=15209", "lua", after="U", within=5, mn=1, premise=True, quote="the Relic Bundle was used from the bags; otherwise the use did not happen and the step cannot be judged"),
           E("go+ 177526 ", "wire", after="U", within=3, mn=1,
             quote="DS1: the use puts the Relic Bundle object 177526 into One's view within 3 s (a game object's create is the wire's `go+`; spell 18987 casts 1 s; both modes: the item's own spell)")]
    return Step("Use", "Use: One uses the Relic Bundle", acts, chk)


def early_step(full=True):
    acts = [hold_until("trtU", 4, mk="U4", c="the clock: U+4")]
    if full:
        acts += [hold_until("trtU", 14, mk="U14", c="U+14"), hold_until("trtU", 16, mk="U16", c="U+16")]
    acts += [hold_until("trtU", 23, mk="U23", c="U+23: the windows are over")]
    chk = [E("to arms! The Scourge", "chat", after="U4", within=6, mn=1,
             quote="DS3: a Darrowshire Defender yells 7358 \"Darrowshire, to arms! The Scourge approach!\" (the trigger's step 0, 6 s after the start: Reset PhaseTimer 6000) in U+4 .. U+10; D (R1)")]
    if full:
        chk += [E("seen 10951", "wire", any_=["seen 10952"], after="U14", within=6, mn=3, mx=6,
                  quote="DS4: three to six Marauding Corpses / Skeletons (10951 / 10952) appear in U+14 .. U+20 (MobTimer 15000 / 17000); D (R1)"),
                E("seen 10948", "wire", after="U16", within=6, mn=3,
                  quote="DS4: three Darrowshire Defenders (10948) appear in U+16 .. U+22; D (R1)")]
    return Step("Early", "Early: the Defender's yell" + (", the first wave and the defenders" if full else "") + " (One holds the square: a god-mode player, no swing at foes still running in)", acts, chk)


# ---------------------------------------------------------------------------------------------------------------------------------------- the Darrowshire cards
# the guard on Davil Lightfire from D: the waves wear him down while One holds the square without a swing (16117 health at D, 969 at D+60, then Horgus ends
# him: run i2-20261115-212858), so One follows him and clears his foes as a defending player does; the hold ends the given seconds after his yell 7343
DAVIL_GUARD = "trtgd('Davil Lightfire', 10) return trtSay['7343'] ~= nil and GetTime() - trtSay['7343'] >= %d"
# the same guard in the lost battle, ended early when Davil is dead (the hold's condition is %s)
LOST_GUARD = "if trtgd('Davil Lightfire', 10) then return true end return %s"


def davil_step(judge_after=True):
    """Davil's arrival: the yell 7343 in U+120 .. U+192 (the mark D is the poll that read it); the Servants 4 s after it."""
    acts = [hold_until("trtU", 120, mk="U120", c="the clock: U+120"),
            until("return trtSay['7343'] ~= nil", every=0.5, mx=170, mk="D", c="Davil's yell 7343 has been read (the mark D), at most 85 s"),
            w(0.5), mark("De")]
    chk = [E("Do not lose hope", "chat", after="U120", before="De", mn=1,
             quote="DS6: Davil Lightfire yells 7343 \"Do not lose hope, Darrowshire! We will not fall!\" in U+120 .. U+192 (the trigger's step 1 after urand(120000, 180000) of PhaseTimer); "
                   "the window ends at the read of the line (the mark De), or at U+205 when the line never comes, so the step does not hold on to U+195 past D; D (R1)")]
    if judge_after:
        acts += [until(DAVIL_GUARD % 22, every=0.5, mx=int((22 + 45) / 0.5), mk="D22",
                       c="D+22: the Servants' window is over; One guards Davil Lightfire (a follow, no swing); FB0: the FALLBACK blow `%s` every 10 s of his fight, count recorded" % AOE)]
        chk += [E("seen 10953", "wire", after="D", within=25, mn=1,
                  quote="DS7: the Servants of Horgus (10953) appear in D+4 .. D+25 (MobTimer[2] 4000 after Davil's step); D (R1)")]
    return Step("Davil", "Davil: Davil Lightfire arrives and yells" + (", the Servants of Horgus come" if judge_after else ""), acts, chk)


def horgus_step():
    acts = [until(DAVIL_GUARD % 56, every=0.5, mx=int((56 + 45) / 0.5), mk="D56",
                  c="D+56: Horgus is due at about D+60; One guards Davil Lightfire on (FB0, as in the Davil step)")]
    acts += lread("fr_dav", "return 'ep guard davil aoe=' .. tostring(trtAoeN or 0)", "a record, not judged: the FALLBACK blows of Davil's guard", wait=0.5)
    acts += [until("return trtSay['7344'] ~= nil", every=0.5, mx=60, mk="H", c="Horgus's yell 7344 has been read (the mark H), at most 30 s")]
    acts += fight_acts("Horgus the Ravager", "horgus", "hf", "K", 12, "Horgus the Ravager (FB1: the FALLBACK blow after 12 s of the fight: Horgus strikes Davil for about 550 a second)")
    acts += [w(3, "the Defender's yell 7368 lands")]
    chk = [E("seen 10946", "wire", after="D56", within=14, mn=1,
             quote="DS9: Horgus the Ravager (10946) is summoned in D+58 .. D+66 (the trigger's step 2, PhaseTimer 60000); D (R1)"),
           E("snuffing it out", "chat", after="D56", within=14, mn=1,
             quote="DS9: Horgus yells 7344 \"The Light burns bright in you, Davil. I will enjoy snuffing it out!\" in D+58 .. D+66; D (R1)"),
           E("nightmare ends", "chat", after="D56", anchor="snuffing it out", anchor_log="chat", plus=2, within=3, mn=1,
             quote="DS9: Davil answers 7346 \"Horgus, your nightmare ends! Now!\" 3 s after Horgus's yell (H+2 .. H+5); D (R1)"),
           E("Horgus the Ravager dies.", "combat", after="H", before="fr_horgus", mn=1,
             quote="DS10: One kills Horgus (or the FALLBACK blow, in the record): the combat log's \"Horgus the Ravager dies.\"; D (R1)"),
           E("Horgus is slain", "chat", after="H", anchor="Horgus the Ravager dies.", anchor_log="combat", within=3, mn=1,
             quote="DS10: a Defender yells 7368 \"Horgus is slain! Take heart, defenders of Darrowshire!\" at once (K .. K+2); D (R1)"),
           E("seen 10949", "wire", after="H", anchor="Horgus the Ravager dies.", anchor_log="combat", within=4, mn=3,
             quote="item 1 FIXED: the Silver Hand Disciples (10949) come with Horgus's death (K .. K+4, at least three): his death sets the step 3 (SummonedCreatureJustDied), "
                   "the Disciple timer, retried every second while the step is 2 or less, sends the first three in the next second, then three every 45 s "
                   "(w2-20261116-005326: K 00:58:26, three at 00:58:27; s5 comes 5 s after K, past the wave); the module's Disciple timer must not be zeroed while the step is 2; "
                   + FIX + ", the rows copy it"),
           F("gone 10944", "wire", after="s4", before="K",
             quote="item 2 FIXED: Davil Lightfire is not despawned while Horgus lives (the summon's 120 s time-out with no fight does not end him: his despawn comes with the step 3, K+10, DS12); "
                   + FIX + ", the rows copy it")]
    return Step("Horgus", "Horgus: Horgus the Ravager is summoned, One kills him, the Disciples come", acts, chk)


def redpath_step():
    acts = [until("return trtSay['7355'] ~= nil", every=0.5, mx=70, mk="R", c="Captain Redpath's yell 7355 has been read (the mark R), at most 35 s"),
            until("trtgd('Captain Redpath', 10) return trtSay['7355'] ~= nil and GetTime() - trtSay['7355'] >= 25", every=0.5, mx=100, mk="R25",
                  c="One stays by Captain Redpath (a follow, no swing: a foe still running in is beyond reach); FB2: the FALLBACK blow `%s` every 10 s of his fight, count recorded" % AOE)]
    acts += lread("fr_red", "return 'ep guard aoe=' .. tostring(trtAoeN or 0)", "a record, not judged: the FALLBACK blows of the guard")
    chk = [E("wounds are too severe", "chat", after="s5", within=12, mn=1,
             quote="DS12: Davil says 7227 \"Ah! My wounds are too severe. Defenders, fight on without me!\" 8 s after Horgus's death (the step 3, PhaseTimer 8000: K+7 .. K+10); D (R1)"),
           E("gone 10944", "wire", after="s5", anchor="wounds are too severe", anchor_log="chat", plus=1, within=4, mn=1,
             quote="DS12: Davil Lightfire despawns 2 s after his 7227 (K+9 .. K+12); D (R1)"),
           E("Rally", "chat", after="s5", anchor="wounds are too severe", anchor_log="chat", plus=8, within=6, mn=1,
             quote="DS12: Captain Redpath yells 7355 \"Defenders of Darrowshire! Rally! We must prevail!\" 10 s after (K+17 .. K+21); D (R1)"),
           E("seen 10937", "wire", after="s5", anchor="wounds are too severe", anchor_log="chat", plus=8, within=8, mn=1,
             quote="DS12: Captain Redpath (10937) is summoned with the yell (K+17 .. K+21); D (R1)"),
           E("seen 10954", "wire", after="R", within=24, mn=1,
             quote="DS13: the Bloodletters (10954) come from R+3 (MobTimer[4] 4000 after the step 3, then every 35 s); D (R1)")]
    return Step("Redpath", "Redpath: Davil falls back, Captain Redpath rallies the defenders, the Bloodletters come", acts, chk)


def marduk_step():
    acts = [until("trtgd('Captain Redpath', (not trtSay['7471']) and 10 or nil) return (trtSay['7355'] ~= nil and GetTime() - trtSay['7355'] >= 298) or trtSay['7471'] ~= nil",
                  every=0.5, mx=700, mk="R298", c="One stays by Captain Redpath until R+298 (FB2 every 10 s of his fight, only until Marduk's yell: Marduk is a valid target of it)"),
            until("return trtSay['7471'] ~= nil", every=0.5, mx=120, mk="M", c="Marduk's yell 7471 has been read (the mark M), at most 60 s"),
            say_hold("7471", 27, mk="M27", c="M+27: the Militia's window is over")]
    chk = [E("Your life ends", "chat", after="R298", within=56, mn=1,
             quote="DS15: Marduk the Black yells 7471 \"Redpath! Your life ends, here and now!\" in R+298 .. R+352 (the step 4 after 300-350 s of PhaseTimer); D (R1)"),
           E("seen 10939", "wire", after="R298", within=56, mn=1,
             quote="DS15: Marduk the Black (10939) is summoned within 10 yd of Redpath in R+298 .. R+352; D (R1)"),
           E("Captain Redpath dies.", "combat", after="R298", anchor="Your life ends", anchor_log="chat", plus=3, within=5, mn=1,
             quote="DS15: Marduk kills Captain Redpath 5 s after his yell (M+4 .. M+7): the combat log's \"Captain Redpath dies.\"; D (R1)"),
           E("seen 10938", "wire", after="R298", anchor="Your life ends", anchor_log="chat", plus=3, within=5, mn=1,
             quote="DS15: Redpath the Corrupted (10938) rises (M+4 .. M+7); D (R1)"),
           E("Darrowshire is defeated", "chat", after="R298", anchor="Your life ends", anchor_log="chat", plus=3, within=5, mn=1,
             quote="DS15: and yells 7357 \"Darrowshire is defeated! Soon, all of Lordaeron will fall!\" (M+4 .. M+7); D (R1)"),
           E("gone 10939", "wire", after="R298", anchor="Your life ends", anchor_log="chat", plus=10, within=5, mn=1,
             quote="DS15: Marduk is despawned 12 s after his summon (M+11 .. M+14); D (R1)"),
           F("gone 10937 ", "wire", after="s6", before="M",
             quote="item 2 FIXED: Captain Redpath (10937) is not despawned before Marduk comes: the summon's 120 s time-out out of combat in the 300-350 s wait does not end him and stall the battle "
                   "(his end is Marduk's blow, M+5); " + FIX + ", the rows copy it"),
           E("seen 10950", "wire", after="R298", anchor="Your life ends", anchor_log="chat", plus=4, within=21, mn=3,
             quote="item 1 FIXED: the Redpath Militia (10950) come from the step 5 (M+4 .. M+25, at least three): the module's Militia timer must not be zeroed while the step is 4; "
                   + FIX + ", the rows copy it")]
    # one step with the Corrupted's fight: a window never leaves its step, and on C++ the Silver Hand Disciples kill him about 16 s after he
    # rises (i1-20261116-032048), inside the Militia's window, while on the rows One kills him after it
    ca, cc = corrupted_step()
    return Step("Marduk", "Marduk: Marduk the Black kills Captain Redpath, Redpath the Corrupted rises, the Militia come; Redpath the Corrupted dies, the battle is won",
                acts + ca, chk + cc)


def corrupted_step():
    acts = fight_acts("Redpath the Corrupted", "corr", "cf", "C", 70, "Redpath the Corrupted (FB3: the FALLBACK blow after 70 s of the fight)")
    acts += [w(9, "the Defender's yell 7407, Joseph and Davil Crokford, the despawn of the rest 5 s after")]
    chk = [E("Redpath the Corrupted dies.", "combat", after="M", before="fr_corr", mn=1,
             quote="DS16: Redpath the Corrupted dies (One's kill, the Silver Hand Disciples' or the FALLBACK blow, in the record): the combat log's \"Redpath the Corrupted dies.\" from Marduk's yell (M) to the fight's end; the window opens at M, not at the step: on C++ the Disciples kill him about 16 s after he rises, before the Marduk step ends (i1-20261116-032048); D (R1)"),
           E("Darrowshire is saved", "chat", after="M", anchor="Redpath the Corrupted dies.", anchor_log="combat", within=3, mn=1,
             quote="DS16: a Defender yells 7407 \"The Scourge are defeated! Darrowshire is saved!\" at once (C .. C+2); D (R1)"),
           E("seen 10936", "wire", after="M", anchor="Redpath the Corrupted dies.", anchor_log="combat", within=3, mn=1,
             quote="DS16: Joseph Redpath (10936) is summoned at the trigger's spot at once (C .. C+2); D (R1)"),
           E("seen 10945", "wire", after="M", anchor="Redpath the Corrupted dies.", anchor_log="combat", within=3, mn=1,
             quote="DS16: and Davil Crokford (10945); D (R1)"),
           E("gone 10948", "wire", after="M", anchor="Redpath the Corrupted dies.", anchor_log="combat", plus=4, within=4, mn=1,
             quote="DS16: the Defenders (10948) are despawned 5 s after (C+4 .. C+7): Joseph and Crokford stay; D (R1)")]
    return acts, chk


def joseph_step():
    acts = [lua("trtJ = nil return 'ep joseph armed'", "the clock of the click is not set yet")]
    acts += legs(([1445.5, -3692.5], "One walks to Joseph Redpath at the trigger's spot (a straight leg on open ground)"))
    acts += walk_fallback("jw", 1445.5, -3692.5, FB_JOSEPH, 8, "the walk did not bring One to Joseph: his spot by `.go xyz`")
    acts += pick_unit("Joseph Redpath", mx=60)
    acts += status_read("jq", Q_DS, "5721 before the click: still open")
    acts += [mark("J"), lua("trtJ = GetTime() return 'ep j'", "the clock of the click"), click("Joseph Redpath", "One's click on Joseph Redpath opens his gossip: he sees 5721 open and begins the walk (30 s)"), w(1)]
    acts += lread("jg", "return trtgossip('jg')", "Joseph's page: the options and the text, recorded", wait=0.5)
    acts += status_read("jc", Q_DS, "5721 after the click: complete (the area-explored credit)")
    acts += legs((list(M_STAND[:2]), "One walks 62 yd north to the stand where Joseph's walk and Pamela's lines are heard (an open slope)"))
    acts += walk_fallback("jm", M_STAND[0], M_STAND[1], FB_M, 8, "the walk did not bring One to the stand: the stand by `.go xyz`")
    chk = [E("Quest ID: 5721 - [INCOMPLETE]", "chat", after="jq", before="jqe", mn=1, premise=True,
             quote="5721 is open before the click (the server's own read); otherwise the battle's win did not leave it open and the step cannot be judged"),
           E("Quest ID: 5721 - [COMPLETE]", "chat", after="jc", before="jce", mn=1,
             quote="DS19: Joseph's gossip hello completes 5721 (AreaExploredOrEventHappens) and begins his walk: `.quest status 5721` says [COMPLETE] at J+1 .. J+3; D (R1)"),
           E("ep jg options=", "lua", after="jg", before="jge", mn=1,
             quote="DS19: the click opens Joseph's gossip frame (the page is recorded; its text is \"Greetings $N\" either way, so item 8 is not judged by a card: the rows' post-check proves the page row)")]
    return Step("Joseph", "Joseph: One walks to Joseph Redpath and clicks him: the quest completes and he begins his walk (the pick waits up to 30 s: "
                "Joseph is summoned at the trigger's spot only at Redpath the Corrupted's death)", acts, chk)


def page_step():
    """Item 8 by the world log: the fixed page 5500701 holds the core's own fallback text, so the client cannot tell it from a missing page."""
    acts = [mark("pg"), say(".reload gossip_menu", "FALLBACK, a GM read: the world reloads `gossip_menu` and logs every menu whose page (`npc_text`) is missing (`ObjectMgr.cpp:8564`); "
                                                   "the reply lands in chat"), w(3), mark("pge")]
    chk = [E("DB table `gossip_menu` reloaded", "chat", after="pg", before="pge", mn=1, premise=True,
             quote="the reload answered (`Commands.cpp:18468`); otherwise the world log was not asked and the step cannot be judged"),
           F("gossip_menu entry 5500701 are using non-existing text_id", "console", after="pg", before="pge",
             quote="item 8 FIXED: Joseph's page exists: at the reload the world log names no missing page for menu 5500701 (the menu the rows give Joseph, the page the module sends). "
                   "A client cannot tell: page 5500701 holds the core's own fallback text \"Greetings $N\", so the world log is the read; " + FIX + ", " + ROWS),
           F("gossip_menu entry 7167 are using non-existing text_id", "console", after="pg", before="pge",
             quote="R2: Didier's road-end menu 7167 points at an existing page (5500702) after the rows; before them the world logged \"entry 7167 are using non-existing text_id 8437\" "
                   "at its start (i2, 2026-11-15); " + ROWS)]
    return Step("Page", "Page: the world reloads its gossip menus: Joseph's page 5500701 and Didier's 7167 exist (a world-log read; the step carries no console-error clause: "
                "the reload logs every other menu's missing page, the base data's, by design)", acts, chk, ferr=False)


def walk_step():
    acts = [hold_until("trtJ", 29, mk="J29", c="the clock: J+29"),
            until("return trtSay['7403'] ~= nil", every=0.5, mx=240, mk="E", c="Joseph's last line 7403 has been read (the mark E), at most 120 s"),
            lua("trtE = trtSay['7403'] return 'ep e'", "the clock of the last line")]
    acts += lread("od", "return trtorder({ '7397', '7399', '7400', '7401', '7398', '7402', '7403' })", "the first hearings of the seven lines in the order the module gives")
    acts += [hold_until("trtE", 24, mk="E24", c="E+24: Pamela's despawn window is over")]
    chk = [E("move 10936 ", "wire", after="J29", within=5, mn=1,
             quote="DS20: Joseph's first move is on the wire in J+29 .. J+34 (the gossip's 30 s, then P0); D (R1)"),
           E("ep order=ok", "lua", after="od", before="ode", mn=1,
             quote="DS20: the seven lines come in order: 7397 (Joseph), 7399 \"Daddy!\" (Pamela), 7400, 7401, 7398 (Joseph's laugh), 7402, 7403 (Joseph); D (R1)"),
           E("I missed you too", "chat", after="J29", within=91.1, mn=1,
             quote="DS20: Joseph's last line 7403 \"I missed you too, honey. And I'm finally home...\" comes about J+105: the gossip's 30 s, his walk to the points 0, 1, 2 "
                   "(18 and 16 yd at 1.5 yd/s, 36 yd at 1.2 yd/s: 53 s), the run to Pamela (about 34 yd at 4 yd/s: 8 s), then 2 + 5 + 3 + 4 s of lines (:1609-1723; "
                   "w2-20261116-005326: J 01:06:11, the line 01:07:56, J+105); the window J+29 .. J+120 (one world tick more: a ms delay runs one tick late on the rows); D (R1)"),
           E("gone 10936", "wire", after="E", within=9, mn=1,
             quote="DS20: Joseph Redpath despawns 6 s after his last line (E+6, within E+9); D (R1)"),
           F("gone 10926", "wire", after="E", before="E24",
             quote="item 7 FIXED: Pamela Redpath (10926) stays after the scene: she is not despawned 4 s after the last line (the turn-in follows at her); "
                   + FIX + ", the rows copy it")]
    return Step("Walk", "Walk: Joseph walks to Pamela and the scene plays out (a ms delay runs one tick late on the rows: the window of the last line ends one tick later)", acts, chk)


def turnin_step():
    acts = legs((list(PAM_STAND[:2]), "One walks 20 yd north to Pamela Redpath (open slope)"))
    acts += walk_fallback("pw", PAM_STAND[0], PAM_STAND[1], FB_PAM, 8, "the walk did not bring One near Pamela: the stand by `.go xyz`")
    acts += [until("return trtnear(3, 'Pamela Redpath')", every=0.5, mx=60, c="One follows Pamela Redpath until he stands inside 9.9 yd for three ticks (a click needs 5.6 yd)"), w(0.5),
             click("Pamela Redpath", "One's click on Pamela opens her dialog: the quest is ready to turn in"), w(1),
             until("local r = trtturnin('%s') return r == 'reward'" % QT_DS, every=1, mx=15, mk="tin", c="One completes and takes the reward of 5721 (the dialog's own buttons)"), w(2)]
    acts += lread("nx", "return trtdlg()", "the next quest's dialog: its title", wait=1)
    acts += [lua("DeclineQuest() return 'ep decline'", "One declines the next quest (the card does not take it)"), w(1)]
    acts += lread("tq", "return trtq('%s')" % QT_DS, "5721 after the turn-in: out of the log", wait=0.5)
    chk = [E("ep q=absent", "lua", after="tq", before="tqe", mn=1,
             quote="DS21: the turn-in at Pamela Redpath took 5721 out of the log (green with or without item 7's fix: a despawned Pamela is back 25 s later and the follow waits up to 30 s; item 7 is the Walk step's forbid)"),
           E("Hidden Treasures", "lua", after="nx", before="nxe", mn=1,
             quote="DS21: the next quest 5942 \"Hidden Treasures\" (the `w0507` title) is offered at the turn-in (the dialog title is benilla's, a tolerant substring)")]
    return Step("Turn-in", "Turn-in: One hands in 5721 at Pamela Redpath; the next quest is offered", acts, chk)


def card_darrowshire():
    setup = setup_dar("Setup: One takes 5721 from Chromie and stands on the trigger's spot (the Relic Bundle in the bags, no battle running)")
    steps = finish(setup, [use_step(), early_step(), davil_step(), horgus_step(), redpath_step(), marduk_step(), joseph_step(), walk_step(),
                           turnin_step()])
    add("ep-darrowshire", "The-Battle-of-Darrowshire",
        "Eastern Plaguelands: One uses the Relic Bundle and wins the Battle of Darrowshire: the waves, Davil, Horgus, Redpath, Marduk, Joseph, Pamela (DS1-DS21)",
        steps, 840, SETUP_WHY, TRASH_WHY, {}, [
            "Measures W2 (the trigger cannot be selected: the first yell DS3 stands in), DS1, DS3, DS4, DS6, DS7, DS9, DS10, DS12, DS13, DS15, DS16, DS19, DS20, DS21 (SHEET 5: Setup; Use; Early; Davil; Horgus; Redpath; Marduk (with the Corrupted's fight); Joseph; Walk; Turn-in; "
            "the card adds Page after the Setup, item 8 by the world log). "
            "Lead faction: One (Alliance): no race gate, neutral NPCs; neutral content uses One. RUN ORDER ON ONE WORLD: ep-darrowshire-lost first (it ends with everything despawned and 5721 removed), "
            "then ep-darrowshire; never both at once (one battle per world, DS2). "
            "FALLBACKs: the hops (Chromie, the trigger's spot, and the walks' `.go xyz` when a walk does not arrive), god mode, the reads (`.gps`, `.quest status`), and the named `.aoedamage 100000 30` "
            "(One's valid attack targets only: the Darrowshire allies are friendly) FB0 every 10 s of Davil Lightfire's fight while One guards him from D to D+56, FB1 12 s into the fight with Horgus, FB2 every 10 s of Captain Redpath's fight (not after Marduk's yell: Marduk is a valid "
            "target), FB3 70 s into the fight with Redpath the Corrupted, each with its count recorded. "
            "FB2 was every 30 s and keyed on the start of his current fight: the Bloodletters and Skeletons took Captain Redpath from 13429 health to 0 in 20 s at R+48 .. R+68, before the next blow was due "
            "(\"Captain Redpath dies.\" 22:57:54.6, the battle lost, run i2-20261115-224939 on the build before the module fix: no Disciples, item 1). The accept, the use, the fights, the walks, the click on Joseph and the turn-in are One's own, GM off. "
            "No swing is started in the waits (a foe still running in is beyond reach); One holds the square as a god-mode player until Davil comes, then follows and guards him. "
            "SHEET points not followed: from D One guards Davil (FB0) and FB1 comes 12 s into the fight, not 60 s: with the square held and no blow, the waves wore Davil from 16117 health at D "
            "to 969 at D+60 and Horgus ended him at D+62, before Davil's answer 7346 (run i2-20261115-212858); the Davil step's DS6 window ends at the read of the yell (mark De), "
            "so the step no longer holds on to U+195 past D. "
            "Windows hang on the Lua record of the lines (marks U4, U120, D, De, D22, D56, H, K, R, R298, M, C, J, J29, E) and on anchors in the chat log; a line the module never says leaves its window cannot-judge, never green. "
            "The SHEET's Joseph and Pamela lines are heard from One's stand 37.8 yd from Joseph's first stop and from Pamela's spawn: their says reach it only when the world's ListenRange.Say is 38 or more "
            "(conf.dist 40, the code default 25), an open lab check; One walks to it after the click, a SHEET step the card adds. "
            "THE ROWS AND THE MODULE FIX: " + ROWS.capitalize() + " (the battle as rows: no `expect_fail`) and " + FIX + ". The steps judging the FIXED behaviour: item 1 (the Disciples and the Militia: Redpath and Marduk steps), "
            "item 2 (a summon stays until its step ends it: the forbids `gone 10944` in Horgus and `gone 10937` in Marduk), item 7 (Pamela stays: the Walk step's forbid; the turn-in passes either way). "
            "Not judged: item 8 (Joseph's page 5500701 holds the core's own fallback text \"Greetings $N\", so no player can tell it from a missing page; the rows' post-check proves the page row, and a `.reload gossip_menu` read needs a world the run owns), items 3 and 6 (no player way meets them), item 9 (Didier, see ep-caravan), and the crash-class defects (raw pointers kept across a timer), "
            "which are fixed by guids in the module and which no step can judge. The open D (D9, D14) are open, never accepted. "
            "The rows update 20261118210000 is in `depends`. About 14 min."])


def card_darrowshire_lost():
    setup = setup_dar("Setup: One takes 5721 from Chromie and stands on the trigger's spot (the Relic Bundle in the bags, no battle running)")
    lost = Step("Lost", "Lost: One guards Davil Lightfire (a follow, no swing) until the first Defender wave from D+3; just after it Davil falls (a GM shortcut standing for the defence lost): "
                "the battle ends", [
        until(LOST_GUARD % "trtSay['7343'] ~= nil and GetTime() - trtSay['7343'] >= 3", every=0.5, mx=int((3 + 45) / 0.5), mk="L3",
              c="D+3: One guards Davil Lightfire; FB0: the FALLBACK blow `%s` every 10 s of his fight, count recorded (the waves alone end him at D+23, "
                "before the first wave after D+3: run i2-20261115-223608)" % AOE),
        lua("if not (trtSay['7358'] and trtSay['7343']) then trtLw = nil return 'ep lost wave=none' end local t0 = trtSay['7358'] + 11 local k = math.ceil((trtSay['7343'] + 3 - t0) / 45) if k < 0 then k = 0 end trtLw = t0 + 45 * k "
            "return 'ep lost wave=' .. string.format('%.1f', trtLw - trtSay['7343'])",
            "the first Defender wave at or after D+3: the waves come 11 s after the yell 7358 and every 45 s (MobTimer[1] 17000, then 45000, three Defenders each); "
            "the 7366 yell needs a living Defender within 100 yd at Davil's death, and the waves' Defenders fall within seconds while One holds the square"),
        pick("Davil Lightfire", every=0.5, mx=20), w(0.5),
        until(LOST_GUARD % "trtLw ~= nil and GetTime() - trtLw >= -2", every=0.5, mx=int(60 / 0.5), mk="Lw0", c="2 s before the wave; One guards Davil on (FB0)"),
        until(LOST_GUARD % "trtLw ~= nil and GetTime() - trtLw >= 1.6", every=0.5, mx=int(12 / 0.5),
              c="1.6 s after the wave (1.5 s and one world tick: the rows' timers): its Defenders stand; One guards Davil on (FB0)"), mark("Lp"),
        lua("local a = ' aoe=' .. tostring(trtAoeN or 0) if UnitName('target') == 'Davil Lightfire' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') "
            "return 'ep lost die=sent' .. a end return 'ep lost die=none ' .. ((UnitName('target') == 'Davil Lightfire') and 'dead' or 'unselected') .. a",
            "FB-L, a GM shortcut standing for the defence lost: `.die` on the selected living Davil (only if he is the selection: with none, `.die` would strike One); "
            "the record names why not (dead, unselected) and FB0's count"),
        until("return (trtDie['Davil Lightfire'] or 0) >= 1", every=0.25, mx=40, mk="X", c="the combat log's \"Davil Lightfire dies.\" has been read (the mark X)"),
        lua("trtX = GetTime() return 'ep x'", "the clock of the death"), w(9, "the despawn of the summons, 5 s after")], [
        E("ep lost die=sent", "lua", after="Lp", within=3, mn=1, premise=True,
          quote="FB-L: Davil Lightfire was the selection, alive, and the `.die` was sent; otherwise (the waves ended him before FB0 could hold them) the step cannot be judged"),
        E("seen 10948", "wire", after="Lw0", before="Lp", mn=1, premise=True,
          quote="a Defender wave (10948) came just before the `.die`: the 7366 yell's speaker, the nearest living Defender within 100 yd (`FindNearestCreature`, ep:1226-1230); "
                "otherwise the step cannot be judged"),
        E("Davil Lightfire dies.", "combat", after="Lp", within=6, mn=1,
          quote="DS11: the combat log says \"Davil Lightfire dies.\"; D (R1)"),
        E("Darrowshire is lost", "chat", after="Lp", anchor="Davil Lightfire dies.", anchor_log="combat", within=3, mn=1,
          quote="DS11: a Defender yells 7366 \"Davil Lightfire is defeated! Darrowshire is lost!\" at once (X .. X+2, PhaseStep below 3); D (R1)"),
        E("gone 10948", "wire", after="Lp", anchor="Davil Lightfire dies.", anchor_log="combat", within=8, mn=1,
          quote="DS11: DespawnAll takes the Defenders (10948) away in X .. X+7; D (R1)"),
        E("gone 10951", "wire", any_=["gone 10952"], after="Lp", anchor="Davil Lightfire dies.", anchor_log="combat", within=8, mn=1,
          quote="DS11: and the Marauding Corpses / Skeletons (10951 / 10952) in X .. X+7; D (R1)")])
    quiet = Step("Quiet", "Quiet: the battle does not go on after the loss: no Horgus, the quest stays open", [
        hold_until("trtX", 64, mk="X64", c="the clock: X+64"),
        lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"), say(".gps", GPS), w(2), mark("Xe")] +
        status_read("sq", Q_DS, "5721 after the loss: still open (no quest fail)") + [
        say(".quest remove 5721", "FALLBACK, not judged: the quest goes so the next card's `[setup]` holds"), w(1)], [
        F("seen 10946", "wire", after="s5", before="Xe",
          quote="DS11: Horgus (10946) is not summoned after the loss: the battle is over (the step 2 never comes; D+60 would have been his time, X is D+5 .. D+50); D (R1)"),
        E("Quest ID: 5721 - [INCOMPLETE]", "chat", after="sq", before="sqe", mn=1,
          quote="DS11: the loss does not fail 5721: the server's read says [INCOMPLETE]; D (R1)")])
    steps = finish(setup, [use_step(), early_step(full=False), davil_step(judge_after=False), lost, quiet])
    add("ep-darrowshire-lost", "The-Battle-of-Darrowshire",
        "Eastern Plaguelands: the battle is lost: Davil Lightfire falls and Darrowshire ends (DS1, DS3, DS6, DS11)",
        steps, 290, SETUP_WHY, TRASH_WHY, {}, [
            "Measures DS1, DS3, DS6, DS11 (SHEET 5: Setup; Use; Early; Davil; Lost; Quiet). Lead faction: One (Alliance): no race gate, neutral NPCs; neutral content uses One. "
            "RUN ORDER ON ONE WORLD: this card first (it ends with everything despawned and 5721 removed), then ep-darrowshire; never both at once (one battle per world, DS2). "
            "FALLBACKs: the hops, god mode, the reads, FB0: the named `.aoedamage 100000 30` (One's valid attack targets only: the Darrowshire allies are friendly) every 10 s of Davil Lightfire's fight "
            "while One guards him from D+0.5 to the `.die`, its count recorded (without it the waves ended Davil at D+23, 2.9 s before the first wave after D+3, and no `.die` was sent: "
            "run i2-20261115-223608, \"Davil Lightfire dies.\" 22:41:46.2, `ep lost die=none` 22:41:50.9), "
            "and FB-L: `.die` on the selected living Davil Lightfire 1.6 s after the first Defender wave from D+3 (at the latest D+50, before Horgus at D+60), "
            "a GM shortcut standing for the defence lost (a player has no short way to lose the battle); the wave gives the 7366 yell its speaker, "
            "the Defenders of the earlier waves having fallen (run i2-20261115-203452: none alive at the death, no yell), "
            "sent only if Davil is the selection; the last step's `.quest remove 5721` is not judged. The accept, the use and the waits are One's own, GM off. "
            "The Quiet step's forbid is a wire window over the time Horgus would have come (D+60, before X+64): the `.gps` read before its end mark puts a chat line in it. "
            "THE ROWS AND THE MODULE FIX: " + ROWS.capitalize() + " (the battle as rows: no `expect_fail`) and " + FIX + ". "
            "No module defect is judged here; the open D are open, never accepted. The rows update 20261118210000 is in `depends`. About 5 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- Smokey, the caravan, Eris's sight
def card_smokey():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_EP, "the card's Lua helpers: the record, the quest log, the dialogs"),
            lua("return trtwatch()", "the record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % SMOKEY_GUID, "FALLBACK, setup: the hop to Smokey LaRue (no game_tele names the place)"), w(8)]
    acts += list(GM_OFF)
    acts += pick_unit(SMOKEY)
    acts += [click(SMOKEY_GUID, "One's click on Smokey LaRue opens his dialog"), w(1),
             until("local r = trtaccept('%s') return r == 'accepted'" % QT_SM, every=1, mx=10, mk="acc",
                   c="One presses Accept on 6041 \"%s\" (the compound 15736 comes with it)" % QT_SM), w(1)]
    acts += status_read("q0", Q_SM, "6041 after the accept: the server's own state")
    acts += lread("bd", "return 'ep compound=' .. (trtcount(15736) >= 1 and 'yes' or 'no')", "the Smokey's Special Compound 15736 is in the bags", wait=0.5)
    acts += [say(".gm on", "FALLBACK, setup: the hop to the mark"), w(1), mark("hp"),
             say(FB_SMOKEY, "FALLBACK, setup: the shortest legal way to the subject, 2 yd from the Mark of Detonation 45697"), w(8),
             say(".aoedamage 20000 20", "FALLBACK, the trash: the Ziggurat Protector (6.5 yd) and the Necromancer (13.5 yd) die (One's valid targets only: the structure is immune to players and not selectable, the mark's trigger 12256 is friendly)"),
             w(2)]
    acts += here("pl", SMOKEY_AT[0], SMOKEY_AT[1], SMOKEY_AT[2], 6, "the place read after the hop: One on the mark's level, within 6 yd")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su"), mark("ai")]
    chk = [E("Quest ID: 6041 - [INCOMPLETE]", "chat", after="q0", before="q0e", mn=1, premise=True,
             quote="6041 is on the quest log after the accept, not complete (`Commands.cpp:4276`); otherwise Smokey did not give it and the card cannot be judged"),
           E("ep compound=yes", "lua", after="bd", before="bde", mn=1, premise=True,
             quote="the accept put the compound 15736 in the bags; otherwise the card cannot be judged"),
           here_check("pl", "same-level: the hop put One on the mark's level (|dz| < 3 yd) within 6 yd (2D) of (2801.1, -3759.4); otherwise cannot judge"),
           E("go+ 177668 ", "wire", after="hp", before="su", mn=1, premise=True,
             quote="the Mark of Detonation 177668 is in view after the hop (a game object's create is the wire's `go+`); otherwise the card cannot be judged"),
           F("go- 177668 ", "wire", after="hp", before="su", premise=True,
             quote="the mark does not leave One's view at the `.gm off`: a GM is sent an unspawned object (`GameObject::IsVisibleForInState`), and a mark used by an earlier run waits for its respawn; "
                   "the other marks 177668 stand 340 yd and more away; otherwise cannot judge"),
           E("seen 12247 ", "wire", after="hp", before="su", mn=1, premise=True,
             quote="a Scourge Structure 12247 is in view after the hop; otherwise cannot judge"),
           F("gone 12247 ", "wire", after="hp", before="su", premise=True,
             quote="the structure does not leave One's view at the `.gm off`: a GM is sent a dead creature waiting for its respawn (`Creature::IsVisibleInGridForPlayer`); "
                   "the other structures stand 340 yd and more away; otherwise it is dead and the card cannot be judged"),
           F("Scourge Structure dies.", "combat", after="hp", before="su", premise=True,
             quote="the trash's clear did not kill the structure (it is immune to players and not selectable); otherwise cannot judge"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: One takes 6041 from Smokey LaRue and stands 2 yd from the Mark of Detonation (the compound in the bags)", acts, chk, control=True)
    plant = Step("Plant", "Plant: One uses the compound at the mark: the structure dies, the trap object appears, the mark goes", [
        mark("P"), lua("trtP = GetTime() return trtuse(15736)", "One uses Smokey's Special Compound from the bags (UseContainerItem) with the mark in range"), w(8, "the cast, the structure's death and the objects")] +
        lread("ob", "return trtobj('%s')" % QT_SM, "6041's objectives: the structure count", wait=0.5) +
        status_read("pq", Q_SM, "6041 after the use: still open (one of eight)"), [
        E("ep use=15736", "lua", after="P", within=3, mn=1, premise=True, quote="the compound was used from the bags; otherwise the use did not happen and the step cannot be judged"),
        E("Scourge Structure dies.", "combat", after="P+2", within=5, mn=1,
          quote="MD1: the Mark of Detonation's use kills the nearest Scourge Structure within 8 yd (KilledMonsterCredit and death) when spell 19250's 3 s cast ends: the combat log's "
                "\"Scourge Structure dies.\" in P+2 .. P+7; D (R1) and DECISIONS 2"),
        E("1/8", "lua", after="ob", before="obe", mn=1,
          quote="MD1: the objective counts the structure, one of eight (the objective text is benilla's, a tolerant substring); D (R1)"),
        E("Quest ID: 6041 - [INCOMPLETE]", "chat", after="pq", before="pqe", mn=1,
          quote="MD1: 6041 stays open after one structure; D (R1)"),
        E("go+ 177672 ", "wire", after="P+2", within=5, mn=1,
          quote="MD2: the trap object 177672 appears in view in P+2 .. P+7 (spell 19250's summon effect at the cast's end; both modes: the item's own spell)"),
        E("go- 177668 ", "wire", after="P+2", within=5, mn=1,
          quote="MD4: the Mark of Detonation 177668 is despawned in P+2 .. P+7 (a game object's destroy is the wire's `go-`); D (R1) and DECISIONS 2")])
    steps = finish(setup, [plant])
    add("ep-smokey", "When-Smokey-Sings",
        "Eastern Plaguelands: One plants Smokey's compound at the Mark of Detonation: the Scourge structure dies (MD1, MD2, MD4)",
        steps, 120, SETUP_WHY, TRASH_WHY, {}, [
            "Measures MD1, MD2, MD4 (SHEET 5: Setup; Plant; Away). Lead faction: One (Alliance): no race gate, neutral NPCs; neutral content uses One. "
            "Shares nothing with the other cards. FALLBACKs: the hops (Smokey, the mark), god mode, the trash's clear (a named `.aoedamage 20000 20` after the hop), the reads (`.gps`, `.quest status`). "
            "The accept, the use and the quest log read are One's own, GM off. "
            "The premises read the mark and a structure on the wire after the hop (`go+ 177668`, `seen 12247`; no `.npc near`) and that neither leaves One's view at the `.gm off` (a GM is sent unspawned objects and dead creatures). "
            "The compound's spell 19250 casts 3 s (cast time index 14, no interrupt flags; the clear leaves no foe to push it back), so the windows run P+2 .. P+7. "
            "The SHEET's Away step (walking 15 yd out of the building, not judged, in god mode) is not played: nothing is judged there and no wall geometry is known. "
            "THE ROWS AND THE MODULE FIX: " + ROWS.capitalize() + " and " + FIX + " (item 15: the mark leaves every screen at once, so the `go- 177668` read comes without One moving). "
            "Plant is judged on both modes: the rows update 20261118630000 plays the mark's use as the C++ (`eastern_plaguelands.cpp:1761-1779`) through `spell_scripts` 19250, which the core starts for a dummy effect on a game object with no script handler (`SpellEffects.cpp:1276-1297`): the player test, the credit 12247, the structure's death and the mark's despawn (`SetLootState(GO_JUST_DEACTIVATED)`). MD2 is green on both. "
            "The rows updates 20261118210000 and 20261118630000 are in `depends`. About 2 min."])


def card_caravan():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_EP, "the card's Lua helpers: the record, the dialogs, the unit read"),
            lua("return trtwatch()", "the record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            mark("hp"), say(".go creature %d" % DIDIER_GUID, "FALLBACK, setup: the one hop to Guard Didier's live spot (`.go creature` stands One at him)"), w(8),
            say(".respawn", "FALLBACK, setup: the GM respawn of the grid's creatures, sent with no selection (the first selection of the run comes after it): a Didier the world "
                            "despawned (Field Marshal Chambers at his road's end, script 1625415, respawn 4 h) or an earlier run killed comes back at his spawn, the road's first point; "
                            "a living Didier only blinks out of view and back (`Creature::Respawn`)"), w(3), mark("rs")]
    acts += [pick("Guard Didier", every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('Guard Didier')", "Guard Didier: alive, within 11 yd of One")
    acts += [mark("ni"), say(".npc info", "FALLBACK, a GM read: his flags and faction at rest"), wait_for("chat", "npcFlags: ", 20, after="ni"), w(0.5), mark("nie")]
    acts += aiinfo_read("the selected Guard Didier")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("ep unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Guard Didier is alive and selected after the hop to his live spot (near or far and his fight are recorded: he walks his road on and may meet a Scourge unit); otherwise cannot judge"),
           E("seen 16232", "wire", after="hp", before="su", mn=5, premise=True,
             quote="five Caravan Mules (16232) are in view after the hop; otherwise the caravan is not whole and the card cannot be judged"),
           E("npcFlags: ", "chat", after="ni", before="nie", mn=1, premise=True, quote="the `.npc info` reply came (his npc flags are recorded in the chat log)"),
           F("gone 16226 ", "wire", after="rs", before="su", premise=True,
             quote="Guard Didier does not leave One's view at the `.gm off`: a GM is sent a despawned creature (`Creature::IsVisibleInGridForPlayer`); otherwise an earlier run left him despawned and the card cannot be judged"),
           F("gone 16232 ", "wire", after="rs", before="su", premise=True,
             quote="no Caravan Mule leaves One's view at the `.gm off` (the same: a despawned mule is seen by a GM only); otherwise cannot judge")]
    chk += aiinfo_checks(CLS_DIDIER, "Guard Didier", "CreatureEventAI: the rows of update 20261118210000")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: One stands by Guard Didier and the caravan (the world proof W2)", acts, chk, control=True)

    mule = Step("Mule", "Mule: a Caravan Mule falls in the fight (a GM shortcut): the guard's group sees one of its own die; One is a GM, the group drops him and goes home: "
                "the guard mourns the mule", [
        pick("Caravan Mule", every=0.5, mx=16), w(0.5), mark("mp"),
        lua("if UnitName('target') == 'Caravan Mule' then SendChatMessage('.die', 'SAY') return 'ep mule die=sent' end return 'ep mule die=none'",
            "FB-M, a GM shortcut standing for a mule lost in the fight: `.die` on the selected mule (only if a mule is the selection)"),
        w(3), mark("mpe"),
        mark("Hp"), say(".gm on", "FALLBACK, the group's drop: a GM in GM mode is not a valid victim, the group evades home"),
        until("return trtSay['12118'] ~= nil", every=0.5, mx=240, mk="E", c="Didier's line 12118 has been read (the mark E), at most 120 s"),
        lua("trtE = trtSay['12118'] return 'ep e'", "the clock of the line"), w(1), mark("Hx")], [
        E("ep mule die=sent", "lua", after="mp", before="mpe", mn=1, premise=True, quote="a Caravan Mule was the selection and the `.die` was sent; otherwise the step cannot be judged"),
        E("Caravan Mule dies.", "combat", after="mp", before="mpe", mn=1,
          quote="DC3: the mule dies: the combat log's \"Caravan Mule dies.\" (Didier's group learns of it: GroupMemberJustDied); D (R1)"),
        E("Poor little donkey", "chat", after="mp", before="Hx", mn=1,
          quote="DC3: at his home point Didier says 12118 \"Poor little donkey. It was only a wee lad.\" (JustReachedHome with a dead mule); the window runs from the mule's `.die` (the line needs a dead mule: "
                "GroupMemberJustDied) to the read of the line: the group may drop One and walk home on its own before the GM switch (run i2-20261115-204302: the line at 20:45:37.7, "
                "1.3 s before it); D (R1)")])
    fight = Step("Fight", "Fight: One strikes Guard Didier: his group and the mules fight One (a god-mode player)", [
        lua("trtNc = 0 return 'ep n0'", "the follow count starts afresh"),
        until("return trtnear(3, 'Guard Didier')", every=0.5, mx=60, c="One walks after Guard Didier (he walks his road on) until he stands inside 9.9 yd for three ticks: the blow is struck at his side"),
        pick("Guard Didier", every=0.5, mx=16), w(0.5), mark("fp"),
        lua("if UnitName('target') == 'Guard Didier' then SendChatMessage('.damage 1', 'SAY') return 'ep damage=sent' end return 'ep damage=none'",
            "FALLBACK, a GM shortcut standing for a blow at the guard: `.damage 1` on the selected Didier (GM off: the command asks the account's level); it starts the fight"),
        w(4), mark("fpe")], [
        E("ep damage=sent", "lua", after="fp", before="fpe", mn=1, premise=True, quote="Guard Didier was the selection and the `.damage 1` was sent; otherwise the step cannot be judged"),
        E("attack start by 16226 ", "wire", after="fp", within=4, mn=1,
          quote="DC4: Guard Didier attacks One within 4 s of the blow (his group is in combat: DamageTaken); D (R1), DC4 open (both modes may pass)"),
        E("attack start by 16232 ", "wire", after="fp", within=4, mn=1,
          quote="DC4: a Caravan Mule attacks One within 4 s (DamageTaken enables combat for the whole group); D (R1), DC4 open (both modes may pass)")])
    home = Step("Home", "Home: One, a player again, clicks the mourning guard: the mourning page", [
        say(".gm off", "One is a player again: a GM's client keeps a despawned creature (`Creature::IsVisibleInGridForPlayer`), so the Gone step's despawn is read with GM off; "
                       "the group does not strike him (its threat went with the evade, factions 1624 and 290 are not hostile to a player)"), w(2),
        lua("trtNc = 0 return 'ep n0'", "the follow count starts afresh"),
        until("return trtnear(3, 'Guard Didier')", every=0.5, mx=60, c="One follows Guard Didier until he stands inside 9.9 yd for three ticks (a click needs 5.6 yd)"),
        lua("if UnitName('target') == 'Guard Didier' and CheckInteractDistance('target', 3) then return 'ep home=walked' end "
            "SendChatMessage('.gm on', 'SAY') SendChatMessage('.go creature %d', 'SAY') SendChatMessage('.gm off', 'SAY') return 'ep home=fallback'" % DIDIER_GUID,
            "FALLBACK: the follow did not bring One within 9.9 yd (he walked on: run i3-20261115-223900, `no service on \"Guard Didier\"`): the hop to his live spot by `.go creature`, "
            "GM off again"), w(4),
        until("if UnitName('target') ~= 'Guard Didier' then TargetByName('Guard Didier') return false end return not UnitAffectingCombat('target')", every=0.5, mx=60,
              c="One waits, at most 30 s, until Guard Didier is out of combat: Scourge of the road (8528, 8532, 8607) may come up and fight him after his line, and the core "
                "opens no gossip with a creature in combat (`Player::CanInteractWithNPC`: run i2-20261116-030747, his fight with 8528 till 4 s before the click, no page)"),
        mark("hc"), lua("if UnitName('target') == 'Guard Didier' and not UnitAffectingCombat('target') then return 'ep calm=yes' end return 'ep calm=no'",
            "the guard's combat state before the click, recorded"),
        lua("trtNc = 0 return 'ep n1'", "the follow count starts afresh"),
        until("return trtnear(3, 'Guard Didier')", every=0.5, mx=20, c="One follows Guard Didier inside 9.9 yd for three ticks again (he may have chased a Scourge off and walked back)"),
        w(2, "the follow arrives (3 yd) and the server has One's place before the click: a click while One still ran was not served (run w2-20261115-223605: `Acted(\"Speak\")`, no page)"),
        click("Guard Didier", "One's click on Guard Didier opens his gossip: the page of the menu the guard offers now"), w(1)] +
        lread("hg", "return trtgossip('hg')", "Didier's page: the options and the text, recorded", wait=0.5) +
        [lua("CloseGossip() return 'ep close'", "One closes the gossip frame"), w(0.5)], [
        E("ep calm=yes", "lua", before="hg", after="hc", mn=1, premise=True,
          quote="Guard Didier was out of combat before the click (the core opens no gossip in combat); otherwise the click cannot be judged"),
        E("them mules", "lua", after="hg", before="hge", mn=1,
          quote="DC3: and his gossip is menu 7168: npc_text 8438, broadcast 12116 \"Terrible thing, what happened to them mules...\" (the npc flags are 3 already from the road's end, script 1622653, "
                "so `.npc info` cannot show the module's gossip flag); D (R1)")])
    gone = Step("Gone", "Gone: 90 s after the line the group and Didier despawn (One is a player: a GM is sent a despawned creature)", [
        hold_until("trtE", 86, mk="E86", c="the clock: E+86"), w(13, "the window E+86 .. E+100")], [
        E("gone 16226", "wire", after="E86", within=14, mn=1,
          quote="DC3: Guard Didier despawns 90 s after his line (E+88 .. E+95, the window is wide: the poll); D (R1)"),
        E("gone 16232", "wire", after="E86", within=14, mn=4,
          quote="DC3: the four living mules despawn with him; D (R1)")])
    respawn = Step("Respawn", "Respawn: the caravan is respawned at Didier's spawn at Light's Hope; One hops to him: Guard Didier is the module's guard again", [
        say(".respawn", "FALLBACK, the GM respawn of the grid's creatures: the despawned Didier and his mules come back at their spawn rows (guid 1383 at (2305.3, -5286.1), "
                        "the road's first point at Light's Hope, about 250 yd from the mourning spot)"), w(3),
        say(".gm on", "FALLBACK, the hop to the respawned Didier"), w(1),
        say(".go creature %d" % DIDIER_GUID, "FALLBACK: `.go creature` stands One at his live spot (with no hop the pick found no Didier for 20 s and `.npc aiinfo` answered "
                                             "\"You should select a creature.\": run w2-20261115-223605)"), w(8),
        say(".gm off", "One is a player again: the Death step's despawn is read with GM off (a GM is sent a despawned creature)"), w(2),
        pick("Guard Didier", every=0.5, mx=40), w(0.5)] + aiinfo_read("the respawned Guard Didier", "ai2"),
        aiinfo_checks(CLS_DIDIER, "the respawned Guard Didier", "the rows of update 20261118210000", judged=True, tag="ai2"))
    death = Step("Death", "Death: Guard Didier dies: the caravan's members despawn with him", [
        pick("Guard Didier", every=0.5, mx=16), w(0.5), mark("G"),
        lua("if UnitName('target') == 'Guard Didier' then SendChatMessage('.die', 'SAY') return 'ep didier die=sent' end return 'ep didier die=none'",
            "FALLBACK, a GM shortcut standing for the guard's death: `.die` on the selected Didier (only if he is the selection)"), w(4), mark("Ge")], [
        E("ep didier die=sent", "lua", after="G", before="Ge", mn=1, premise=True, quote="Guard Didier was the selection and the `.die` was sent; otherwise the step cannot be judged"),
        E("Guard Didier dies.", "combat", after="G", within=5, mn=1,
          quote="DC6: the combat log says \"Guard Didier dies.\"; D (R1)"),
        E("gone 16232", "wire", after="G", within=5, mn=5,
          quote="DC6: his death despawns every living member of the group, the five mules, 1 ms later (G .. G+3, the window is wide: the poll); D (R1)")])
    cleanup = Step("Cleanup", "Cleanup: the caravan is respawned for the next run (not judged)", [say(".gm on", "FALLBACK, cleanup"), w(1), say(".respawn", "FALLBACK, cleanup: the GM respawn"), w(3)],
                   [], control=True)
    steps = finish(setup, [fight, mule, home, gone, respawn, death, cleanup])
    add("ep-caravan", "The-Caravan",
        "Eastern Plaguelands: Guard Didier's caravan: the fight, the lost mule, the way home, the despawn, the respawn, the guard's death (W2, DC1, DC3, DC4, DC6)",
        steps, 400, SETUP_WHY, TRASH_WHY, {}, [
            "Measures W2, DC1, DC3, DC4, DC6 (SHEET 5: Setup; Mule; Fight; Home; Gone; Respawn; Death; Cleanup; the card plays Fight before Mule). Lead faction: One (Alliance): no race gate, neutral NPCs; neutral content uses One. "
            "Kills Didier and the mules and ends with a `.respawn`; nothing else on the world uses them. FALLBACKs: the hop to Didier's live spot, god mode, the reads (`.npc info`, `.npc aiinfo`), "
            "FB-M `.die` on a mule, `.damage 1` on Didier (the blow that starts the fight), `.die` on Didier, `.gm on` (the group drops One and goes home) and the `.respawn`s (the Setup's, sent before any selection, "
            "brings back a Didier the world despawned or an earlier run killed; a living Didier only blinks out of view and back); each other shortcut is sent only if the selection is the unit meant. "
            "SHEET points not followed: the Mule step's mark E is the read of Didier's line 12118 itself (the SHEET marks E when his moves stop, E..E+10), so DC3's line window is the span from the mule's `.die` to the line "
            "(the group may drop One and walk home on its own before the GM switch: run i2-20261115-204302), "
            "and the Gone step counts from that clock (E+86 .. E+100); and the Fight step comes before the Mule step: the `.die` on a mule (GM.CreditOnDie) puts the mule in combat with One "
            "and its group's aggro-together joins Didier, which would start the fight before DC4's window. One is a player (`.gm off`, as the SHEET has it) from the Home step on: a GM's client keeps a "
            "despawned creature (`Creature::IsVisibleInGridForPlayer`), so a GM never reads the despawn. DC3's gossip is read from a player's click on Didier (the page of menu 7168), "
            "not from `.npc info`: the road's end (script 1622653) already set his npc flags to 3. The Setup's premise: after the respawn neither he nor a "
            "mule leaves One's view at the `.gm off`. Didier is met where he is: a lab world starts fresh for every run and he walks his 53 points from its start (runs i2-20261115-204302 "
            "and i2-20261115-212400), and at the road's end Field Marshal Chambers despawns him for 4 h (script 1625415), so no world keeps him standing home; One, a player, walks to him "
            "before the blow (the blow from the hop's spot, 42 yd off, drew no mule: run i2-20261115-212400). "
            "His home is no fixed place: the `.respawn` puts him at his spawn row (guid 1383, (2305.3, -5286.1), the road's first point at Light's Hope; the wire read him at (2304.7, -5276.0) "
            "after it, run w2-20261115-223605), and the home of DC3 is where his last fight began on the road (the evade point: (2394.1, -5047.3) in that run); so the Respawn step hops to him "
            "with `.go creature 1383` before the pick, and the Home step hops to him only if the follow did not bring One within 9.9 yd, waits (at most 30 s) until Didier is out of combat (the core opens no gossip in combat: Scourge of the road may fight him after his line), then waits 2 s before the click (the follow arrives). "
            "THE ROWS AND THE MODULE FIX: " + ROWS.capitalize() + " (the caravan as rows: no `expect_fail`; DC1 reads CreatureEventAI there) and " + FIX + ". DC4 is open (both modes may pass). "
            "Item 9 (Didier passive from his creation, not only from a respawn) is in the module fix; the Setup's `.respawn` stays for a Didier the world despawned or an earlier run killed. "
            "The `.npc aiinfo` reply prints no react state, so DC1 reads the class. The open D are open, never accepted. The rows update 20261118210000 is in `depends`. About 6.5 min."])


def card_eris_sight():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_EP, "the card's Lua helpers: the record, the unit read"),
            lua("return trtwatch()", "the record is armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % ERIS_GUID, "FALLBACK, setup: the hop to Eris Havenfire (no game_tele names the place)"), w(8),
            pick("Eris Havenfire", every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('Eris Havenfire')", "Eris Havenfire: alive, within 11 yd of One (a GM sees her)")
    acts += [mark("ni"), say(".npc info", "FALLBACK, a GM read: her flags"), wait_for("chat", "npcFlags: ", 20, after="ni"), w(0.5), mark("nie")]
    acts += aiinfo_read("the selected Eris Havenfire")
    acts += [clear_target(), w(0.5)]
    chk = [E("ep unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True, quote="Eris Havenfire is alive within 11 yd of One (a GM sees her); otherwise cannot judge"),
           E("npcFlags: 3.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="ER1's premise: Eris's npc flags are 3 (gossip and quest giver) at rest; otherwise cannot judge")]
    chk += aiinfo_checks(CLS_ERIS, "Eris Havenfire", "CreatureEventAI: the rows of update 20261118210000")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: One stands by Eris Havenfire as a GM (the world proof W2)", acts, chk, control=True)
    sight = Step("Sight", "Sight: One is a player: Eris Havenfire is not in his view", [
        mark("S"), say(".gm off", "One is a player again: Eris is a GM-only sight"), w(4),
        lua("ClearTarget() TargetByName('Eris Havenfire', true) return 'ep pick'", "One tries to pick Eris Havenfire by name, as a player does"), w(1)] +
        lread("er", "return 'ep eris=' .. ((UnitExists('target') and UnitName('target') == 'Eris Havenfire') and 'seen' or 'none')", "the pick's result: the selection is her or not", wait=0.5) +
        [say(".gm on", "FALLBACK, cleanup: the GM is on again"), w(1)], [
        E("gone 14494", "wire", after="S", within=4, mn=1,
          quote="ER1: with GM off Eris Havenfire (14494) leaves One's view in S .. S+4 (her aura 23196, invisible to players, set in the AI's constructor; the visibility pass takes about 2 s); D (R1)"),
        E("ep eris=none", "lua", after="er", before="ere", mn=1,
          quote="ER1: at S+5 a pick of Eris by name leaves no target: she stays out of a player's client; D (R1)")])
    steps = finish(setup, [sight])
    add("ep-eris-sight", "Eris-Havenfire",
        "Eastern Plaguelands: Eris Havenfire is not in a player's view (W2, ER1)",
        steps, 60, SETUP_WHY, TRASH_WHY, {}, [
            "Measures W2, ER1 (SHEET 5: Setup; Sight). Lead faction: One (Alliance): no race gate, neutral NPCs; neutral content uses One. "
            "Eris's own event card ep-eris (the waves, the peasants, 7622) is PARKED: it needs a Priest (SHEET DECISIONS 1) and is not written. "
            "Shares nothing with the other cards. FALLBACKs: the hop to Eris, god mode, the reads (`.npc info`, `.npc aiinfo`), `.gm on` after the step. "
            "THE ROWS AND THE MODULE FIX: " + ROWS.capitalize() + " (the spawn casts 23196: no `expect_fail`) and " + FIX + ". "
            "Item 3 (Eris's event has no guard against a second accept) is a module fix that only ep-eris could judge: named here, judged by no step. "
            "Item 6 (the peasants' X/Y/Z) shows nothing a player can see: the peasant's Reset overwrites the three values before any use, and the peasants live only in the Priest event. The open D are open, never accepted. "
            "The rows update 20261118210000 is in `depends`. About 1 min."])


SETUP_WHY = "the fixed cost of the run: the hop to the subject (no game_tele names the place), god mode, the premises and the world proof"
TRASH_WHY = None  # per card: TRASH below
TRASH_DAR = ("n/a", "the spawn table (`creature`, map 0) holds one static hostile near the judged spots: Ghost of the Past 10940 (guid 92845, faction 16, detection 18 yd) at (1410.6, -3680.5), "
             "36 yd from One's walk from the trigger's spot to the stand and 21 yd from Joseph's first legs (Joseph is faction 35, no foe of it); nothing else hostile stands within 45 yd of the trigger's "
             "spot, the stand or Pamela; the battle's foes are its own summons and One fights them; at Chromie (Andorhal) a Soulless Ghoul wanders 4.6 yd off and 7 yd below her and may strike the "
             "god-mode One at the accept, which is a premise and no cast")
TRASH = {
    "ep-darrowshire": TRASH_DAR,
    "ep-darrowshire-lost": TRASH_DAR,
    "ep-smokey": ("clear", "the Ziggurat Protector 12262 (guid 91941, elite, faction 21) stands 6.5 yd from the mark and a Necromancer 8553 (guid 91940) 13.5 yd: both would strike One and push the "
                  "compound's 3 s cast back, so a named `.aoedamage 20000 20` after the hop kills them in Setup (respawn 345 s, the card takes 2 min); the structure is immune to players and not "
                  "selectable and the mark's trigger 12256 is friendly, so neither is hit; nothing else hostile stands within 45 yd"),
    "ep-caravan": ("n/a", "nothing hostile stands within 45 yd of his spawn at Light's Hope (2305.3, -5286.1), where the Respawn step's hop finds him (the Argent and Light's Hope units are not "
                   "hostile to a player; Georgia 12636, faction 68, is the Horde flight master); on his road a Scourge unit may meet the caravan where the Setup's hop finds it (run "
                   "w2-20261115-223605: Didier fought a Scourge 8597 at (2395.6, -5039.0)), which god mode absorbs; the fight is the caravan's own"),
    "ep-eris-sight": ("n/a", "the nearest hostiles stand 42.7 yd (a Monstrous Plaguebat, wander 5 yd) and 43.7 yd (a Stitched Horror) from Eris, beyond a level 56-57's aggro of One; One is a GM until "
                      "the Sight step and stands there for 6 s"),
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Eastern-Plaguelands/ep_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Eastern-Plaguelands/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-zone-eastern-plaguelands loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the quest dialogs, the use of items, the fights, the walks, the clicks and the turn-in; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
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
    L.append('family = "ep"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Eastern-Plaguelands"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-eastern-plaguelands/",')
    for path in SHARED_PATHS_BY_CARD.get(c.cid, []):
        L.append("  %s," % jstr(path))
    L.append("]")
    L.append('dungeon = "Eastern Plaguelands"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-eastern-plaguelands/", "trt:crates/trt/", "rows:20261118210000"] + ["core:" + p for p in SHARED_PATHS_BY_CARD.get(c.cid, [])] + ROWS_UPDATES_BY_CARD.get(c.cid, []):
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-eastern-plaguelands"')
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
    if c.rewarded or c.absent:
        L.append("[setup]")
        L.append("quests_rewarded = %s" % tv(c.rewarded))
        L.append("quests_absent = %s" % tv(c.absent))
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


FIX = "the module fix (fork/1181dev ab8711063, build a1950994 on i1 / i2 / w2) is live"
ROWS = "the rows (update 20261118210000) are applied"
HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-eastern-plaguelands loaded: the Darrowshire trigger, Joseph Redpath, Guard Didier's caravan, "
    "Eris Havenfire) and on a rows world (rows run: i3 / w1, the module not loaded, its scripts as rows: update 20261118210000, SHEET 8.2 R1). The world picks the mode; the card neither cleans nor switches it, "
    "and the Setup records the subject's AI class as the world proof (W2) where the subject can be selected. `depends` holds the module, the harness crate and the rows update 20261118210000. "
    "Quote keys: DS / MD / DC / ER / W / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2. A module defect a player can see gets a module fix and the rows copy it: " + FIX.capitalize() + " and " + ROWS + ", "
    "so the steps that judge such a fixed behaviour are judged on both modes with no `expect_fail` (ep-smokey's Plant on the rows worlds excepted: it waits on a core request). "
    "A card's quest is absent before the run (the harness's quests_absent). Setup is the shortest legal way to the subject: hops, god mode, the premises and the AI read; the accepts, the use of "
    "items, the fights, the walks, the clicks and the turn-ins are a player's, GM off. A quest's server state is read by `.quest status` (never `.quest complete` as a premise); the client's gossip and quest texts "
    "are benilla's and unverified until a first run records them, so every text is a tolerant substring and every gossip read records the page. A read of a spawn or a despawn comes after `.gm off` "
    "and at least 2 s (a GM is sent what a player is not). Every window hangs on a mark set inside its own step or on an anchor in a log; no step waits on a line one mode may never produce "
    "(the waits are `until`s with a maximum). Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. "
    "Darrowshire is one battle per world: ep-darrowshire-lost first, then ep-darrowshire, never both at once.")


CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, rewarded, absent, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.rewarded, self.absent = rewarded, absent
        self.trash, self.trash_why = TRASH[cid]
        self.timeout = timeout or timeout_of(est)


QUESTS = {
    "ep-darrowshire": ([5941], [5721, 5942]),
    "ep-darrowshire-lost": ([5941], [5721, 5942]),
    "ep-smokey": ([6026], [6041]),
    "ep-caravan": ([], []),
    "ep-eris-sight": ([], []),
}


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
    rewarded, absent = QUESTS[cid]
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, rewarded, absent, timeout))


def main():
    card_darrowshire_lost()
    card_darrowshire()
    card_smokey()
    card_caravan()
    card_eris_sight()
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
