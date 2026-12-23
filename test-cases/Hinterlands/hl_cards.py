import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Hinterlands/hl_cards.py"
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


def wait_for(log, text, within, after=None, c=None, mark=None):
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    if mark:
        d["mark"] = mark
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






sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "hl_floor.tsv"), "test-cases/Hinterlands/hl_cards.py", check=CHECK_ONLY)


# ==== Hinterlands pieces
LEAD = "One"
ORKO = "Orko"
PALI = "Pali"

RJ, RJ_E, RJ_G = "Rin'ji", 7780, 93194
CAGE_E, CAGE_G = 142036, 46065
CAGE_AT = (262.98, -2758.03)
CAGE_Z = 122.64  # Rin'ji's spawn on the ledge by the cage (`.npc info` Position, i3-20261115-162730)
Q_RJ, QT_RJ, Q_RJ2 = 2742, "Rin'ji is Trapped!", 2782
SECRET_G = 46007
# the Setup's clears off the cage, in the order Rin'ji passes them (the last cleared is the last reached, so the 350 s respawn outlasts the walk):
# the Highvale Marksman 93531 on the path's segment 3-4, 42 yd from the cage (with Scout 93533, Marksman 93528, Scout 93268 and Scout 93380 within
# 30 yd of it), which started a fight with Rin'ji at about acc+14 on both modes and held the escort until he died (i1-20261115-141155,
# w1-20261115-140942); the Scouts 93276 / 93297 by points 6-8 (and 93277, 93271); the Outrunners by points 8-11; the Silvermane Wolf 93397 by
# point 13; the owlbeast by point 17. CLEAR_NEAR is the one the lost card's Rin'ji meets before the fail (w1-20261115-142548).
CLEAR_NEAR = [(93531, 30)]
CLEAR = CLEAR_NEAR + [(93276, 35), (93271, 25), (93270, 25), (93397, 20), (93467, 20)]
P17 = (19.5865, -2908.71)
A_SPOT = (380.0, -2800.0)

LARD, LARD_G = "Lard", 92884
BASKET_E, BASKET_G = 179910, 46196
BASKET_AT = (408.8, -4826.95)
KID, KID_E = "Vilebranch Kidnapper", 14748
Q_LB, QT_LB, LUNCH = 7840, "Lard Lost His Lunch", 19034

CRYSTAL_E, CRYSTAL_G = 3000510, 4009668
CRYSTAL_AT = (670.72, -4092.2)
KH_E, CH_E, DR_E, AN_E, RIFT_E, PORTAL_E, FF_E = 81041, 91002, 91000, 81265, 81048, 91001, 3000511
ANT = "Antnormi"
Q_CR, QT_CR = 80411, "An Infinite Hunt"
TELEPORT = 26638

FB_A = FLOOR.go(0, A_SPOT[0], A_SPOT[1], 124.2, "away spot A: 124 yd east-south-east of the cage, open ground, 39 yd from the nearest Highvale of the route")

TXT = {  # the monster-say record: a plain word of each text as the module has it (heard on both modes in the 2026-11-15 first runs)
    "j3787": "Rin'ji is free",
    "j3790": "Rin'ji can see the road now",
    "j3817": "Rin'ji will tell you secret now",
    "j3818": "You find it, you keep it",
    "early": "you're early! What fortune",
    "k401": "I've found you villain",
    "k402": "No wait! Listen to me",
    "k403": "What is that behind you",
    "k404": "It's her who I've been hunting",
    "k405": "I'll weaken it, but you must finish her",
    "k406": "I'll help you! Let's KILL",
    "k407": "Enough of this! I have no time",
    "k408": "We have much to talk about Kheyna",
    "k66156": "Focus on Antnormi",
    "k66157": "What? You're a dragon too",
}
def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\\'")) for k, v in TXT.items()) + " } "


LUA_TS = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtDie = {} trtDieN = 0 "
    # the record: monster says and yells (the time of the first hearing, the count, the speaker), the `.gps` parse, the "X dies." lines, One's blows
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then local _, _, nm = string.find(tostring(arg1), '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDieN = trtDieN + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then trtHL = GetTime() "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtDie = {} trtDieN = 0 return 'watch' end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'hl say ' .. k .. '=none' end if not b then return 'hl say ' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'hl say ' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'hl say ' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtyes(k) return 'hl said ' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') .. ' n=' .. tostring(trtCnt[k] or 0) end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'hl q=complete' elseif d == -1 then return 'hl q=failed' end return 'hl q=open' end end return 'hl q=absent' end "
    # the done objectives of the quest by its title: 'hl obj done=<n> of <m>' with the objective texts (a record)
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local n = GetNumQuestLeaderBoards() local d = 0 local s = '' for j = 1, n do local tx, ty, dn = GetQuestLogLeaderBoard(j) if dn then d = d + 1 end "
    "s = s .. ' [' .. tostring(tx) .. ']' end return 'hl obj done=' .. d .. ' of ' .. n .. s end end return 'hl obj none' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'hl unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'hl unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'hl unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'hl dlg=' .. tostring(t) end "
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
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'hl use=' .. id end end end return 'hl use=none' end "
    # the gossip as One sees it: the number of options (GetGossipOptions gives two values per option) and the first text; the frame's state
    "function trtgos() local a = { GetGossipOptions() } return 'hl gos n=' .. (table.getn(a) / 2) .. ' [' .. tostring(a[1]) .. ']' end "
    "function trtframe() return 'hl gframe=' .. ((GossipFrame and GossipFrame:IsShown()) and 'shown' or 'closed') end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'hl loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'hl loot=' .. n end "
    # the follow tick: the unit by name selected (a pick is a frame late), followed; true when within `r` yd by the client's own range (2 = 11.1, 3 = 9.9 yd)
    "function trtfd(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end "
    "FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    # the click's reach: the client's service range is 5.56 yd, closer than any CheckInteractDistance range, so One follows on for `n` ticks inside 9.9 yd
    "function trtnear(n, nm) if trtfd(nm, 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    # one `.gps` read per tick of a unit selected by name: the last reply judged, true at the first reply within `r` yd (2D) of the point (the clock trtP)
    "function trtgp(nm, x, y, r) if UnitName('target') ~= nm then TargetByName(nm, true) return false end "
    "if trtGX then local d = math.sqrt((trtGX - x) ^ 2 + (trtGY - y) ^ 2) trtDl = d if d <= r then trtP = GetTime() return true end end "
    "trtGX = nil trtGY = nil trtGZ = nil SendChatMessage('.gps', 'SAY') return false end "
    # the same read, true at the first reply with z above `z`
    "function trtgz(nm, z) if UnitName('target') ~= nm then TargetByName(nm, true) return false end "
    "if trtGX and trtGZ then trtZ = trtGZ if trtGZ > z then trtP = GetTime() return true end end "
    "trtGX = nil trtGY = nil trtGZ = nil SendChatMessage('.gps', 'SAY') return false end "
    # one tick of a fight: a living enemy within 28 yd (the client's range 4) selected (by the full names when `nm` is a list, else the nearest enemy), the
    # swing started only within 9.9 yd and again while no blow of One's has been read for 4 s, at most once in 2.5 s; the lab's FALLBACK blow
    # (`.aoedamage 20000 30`, the player's valid targets only) after `aoe` seconds of the fight, at most once in 5 s, counted in trtAoeN. With `idle` the
    # tick is true when no enemy is left within 28 yd (a defend after a walk's leg), else it is false and the caller ends the fight by the deaths
    "function trtfg(nm, aoe, idle) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return true end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil trtSwK = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end else TargetNearestEnemy() end "
    "if not ok() then ClearTarget() return idle and true or false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('.aoedamage 20000 30', 'SAY') end "
    "if CheckInteractDistance('target', 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    # one tick of the guard on a follower `n` (a foe that jumps him while the lead walks on is not near the lead): the follower selected by name
    # (given up after 6 ticks with none in view: the clauses judge that); farther than 11.1 yd, the lead follows him (FollowUnit, a player's); in
    # combat and near, the lead stays by him and the lab's FALLBACK blow (`.aoedamage 20000 30`, the player's valid targets only: the follower is
    # friendly) comes 3 s into his fight, at most once in 5 s, counted in trtAoeN and the fights in trtGdN; no swing (a foe still running in is
    # beyond reach); true when he is near and out of combat
    "function trtgd(n) if UnitName('target') ~= n then TargetByName(n, true) trtGdP = (trtGdP or 0) + 1 return trtGdP > 6 end trtGdP = 0 "
    "if UnitHealth('target') <= 0 then return true end "
    "if not CheckInteractDistance('target', 2) then FollowUnit('target') return false end "
    "if UnitAffectingCombat('target') then FollowUnit('target') if not trtGd0 then trtGd0 = GetTime() trtGdN = (trtGdN or 0) + 1 end "
    "if GetTime() - trtGd0 >= 3 and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('.aoedamage 20000 30', 'SAY') end return false end trtGd0 = nil return true end "
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 trtGdN = 0 return 'hl helpers'")

AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"

GM_OFF = [say(".gm off", "One is a player again: the accepts, the walk, the uses, the gossips, the fights, the loot and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
SETUP_WHY = "the fixed cost of a run: the hop to the subject, god mode, the premises and the world proof"


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    return A({"click": guid}, c)


def step_marks(names):
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    The lead selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: the lead himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2), mark(mk + "e")]


def status_read(tag, qid, what):
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def status_reads(tag, qid, what, n=3, gap=0.9):
    """`.quest status` n times, `gap` s apart, from the mark on: a state that comes a moment after the mark is read by a later reply."""
    acts = [SELF, w(0.25), mark(tag)]
    for i in range(n):
        acts += [say(".quest status %d" % qid, "FALLBACK, a GM read (%d of %d): %s" % (i + 1, n, what)), w(gap)]
    return acts + [w(0.5), mark(tag + "e"), NO_TARGET, w(0.5)]


def npc_info(tag, what, wait_text="npcFlags: "):
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), wait_for("chat", wait_text, 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_read(tag, what):
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def unit_gps(tag, x, y, near, what, lo=None):
    """`.gps` on the selected unit (it answers with the unit's own place), its distance (2D) to a point as 'hl <tag> ok|off'; with `lo` the distance
    must lie between `lo` and `near`."""
    ok = "d <= %d" % near if lo is None else "d <= %d and d >= %d" % (near, lo)
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY) then return 'hl %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if %s then return 'hl %s ok d=' .. string.format('%%.1f', d) end return 'hl %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, ok, tag, tag), what),
            w(1), mark(tag + "e")]


def from_point(tag, x, y, why, z=None):
    """The lead's distance to a point as trtD, read by `.gps` on himself (GM off: the command asks the account's level): 2D, or 3D when `z` is given
    (the height difference recorded as dz)."""
    if z is None:
        calc = ("if not (trtGX and trtGY) then trtD = nil return 'hl %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'hl %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag))
    else:
        calc = ("if not (trtGX and trtGY and trtGZ) then trtD = nil return 'hl %s noread' end local dz = trtGZ - (%.2f) "
                "trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2 + dz ^ 2) "
                "return 'hl %s d=' .. string.format('%%.1f', trtD) .. ' dz=' .. string.format('%%.1f', dz)" % (tag, z, x, y, tag))
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the lead's own place: the `.gps` reads the selection, him"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the lead's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua(calc, why), w(1), mark(tag + "e")]


def lab_proof():
    """No knob boss stands here, so there is no `.npc aiinfo` to read the build from (with the lead selected the command answers only that a
    creature must be selected): the mark alone sets where `lab = false` is judged, the chat to the step's end, which no knob line may hold."""
    return [mark("ai", "the build proof: no knob boss stands here; `lab = false` is judged on the chat from here to the step's end (no test-knob line)")]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def near_click(name, click_target, click_c, what=""):
    """The player's way to a click on a unit: selected, followed into the client's 9.9 yd and on for 2 s more (five ticks inside 9.9 yd), so he is within
    the 5.56 yd the client's quest-giver cursor needs, then the click."""
    return pick_unit(name) + [
        lua("trtNc = 0 return 'hl near armed'", "the follow's tick count starts afresh"),
        until("return trtnear(5, '%s')" % esc(name), every=0.5, mx=80,
              c="the lead follows %s%s (FollowUnit, a player's) until he has been within 9.9 yd of him for five ticks in a row (2 s of follow: the client's "
                "service range is 5.56 yd), at most 40 s" % (name, what)),
        A({"click": click_target}, click_c), w(1)]


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring the lead there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'hl %s=fallback' end return 'hl %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


def P_FLAG(text, tag, quote):
    return E(text, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote=quote)



# the card's own Lua, loaded after LUA_HL: the player's auto-attack state (PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT), the first blow of One's naming Antnormi, the
# crystal's two notifications as the client shows them (a record), and the escort's follow tick: Rin'ji selected and followed; with `df` the tick also defends him
# as the escort's player does (the foe he fights, or the nearest enemy that is in combat, is taken, followed and, only within 9.9 yd and only when the swing is off,
# swung at, until it is dead; with `ns` never a swing: a foe still running in is beyond reach); with `aoe` a foe fought for 3 s gets the FALLBACK blow
# (`.aoedamage 20000 30`, the player's valid targets only: Rin'ji is friendly), at most once in 5 s, counted in trtAoeN
LUA_X = (
    "trtRN = 'Rin\\'ji' trtBN = nil trtNt = {} trtSwing = false "
    "function trtex() if not trtXF then trtXF = CreateFrame('Frame') "
    "for _, e in ipairs({ 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES', 'UI_ERROR_MESSAGE', 'CHAT_MSG_SYSTEM' }) "
    "do trtXF:RegisterEvent(e) end "
    "trtXF:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'UI_ERROR_MESSAGE' or event == 'CHAT_MSG_SYSTEM' then local m = tostring(arg1) "
    "if string.find(m, 'Requires An Infinite Hunt', 1, true) then trtNt.req = (trtNt.req or 0) + 1 "
    "elseif string.find(m, 'Event in Progress', 1, true) then trtNt.evt = (trtNt.evt or 0) + 1 end "
    "elseif arg1 and string.find(tostring(arg1), 'Antnormi', 1, true) then trtBN = trtBN or GetTime() end end) end "
    "trtBN = nil trtNt = {} trtSwing = false return 'hl extra' end "
    "function trtkm(df, aoe, ns) if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then "
    "FollowUnit('target') if not ns and not trtSwing and CheckInteractDistance('target', 3) then AttackTarget() end "
    "if aoe and GetTime() - (trtDf0 or GetTime()) >= 3 and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('.aoedamage 20000 30', 'SAY') end return false end trtDf = nil end "
    "if UnitName('target') ~= trtRN then TargetByName(trtRN, true) return false end "
    "if UnitHealth('target') <= 0 then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0) then TargetNearestEnemy() end "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and UnitAffectingCombat('target') then "
    "trtDf = true trtDf0 = GetTime() trtDN = (trtDN or 0) + 1 FollowUnit('target') return false end TargetByName(trtRN, true) end "
    "FollowUnit('target') return false end "
    # the walk's tick: the follow and defend above with no swing (a swing on the walk goes out turned to Rin'ji or out of reach); five ticks in a row out
    # of a fight with him beyond 30 yd (CheckInteractDistance 4) mean the follow is blocked: the named FALLBACK hop trtHop (`.go creature` on his live spot,
    # GM on for the hop only), counted in trtHopN; no hop where trtHop is unset (hl-rinji-lost runs away on purpose)
    "function trtkf() trtkm(true, false, true) if trtDf then trtFar = 0 return end if UnitName('target') ~= trtRN then return end "
    "if CheckInteractDistance('target', 4) then trtFar = 0 else trtFar = (trtFar or 0) + 1 if trtFar >= 5 and trtHop then trtFar = 0 trtHopN = (trtHopN or 0) + 1 "
    "SendChatMessage('.gm on', 'SAY') SendChatMessage(trtHop, 'SAY') SendChatMessage('.gm off', 'SAY') SendChatMessage('.gm visible on', 'SAY') end end end "
    # the player's own casts as the client shows them (a record of the basket's Opening: started, finished, failed, interrupted)
    "function trtcs() if not trtCF then trtCF = CreateFrame('Frame') for _, e in ipairs({ 'SPELLCAST_START', 'SPELLCAST_STOP', 'SPELLCAST_FAILED', 'SPELLCAST_INTERRUPTED' }) "
    "do trtCF:RegisterEvent(e) end trtCF:SetScript('OnEvent', function() trtSc[event] = (trtSc[event] or 0) + 1 end) end trtSc = {} return 'hl casts armed' end "
    "function trtcsr(tag) return 'hl ' .. tag .. ' start=' .. tostring(trtSc.SPELLCAST_START or 0) .. ' stop=' .. tostring(trtSc.SPELLCAST_STOP or 0) "
    ".. ' failed=' .. tostring(trtSc.SPELLCAST_FAILED or 0) .. ' interrupted=' .. tostring(trtSc.SPELLCAST_INTERRUPTED or 0) end "
    "trtSc = {} trtFar = 0 trtHopN = 0 "
    "return 'hl extra helpers'")

SETUP_WHY = "the fixed cost of a run: the hops, god mode, the clears, the premises and the world proof"

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-hinterlands loaded) and on a rows world (rows run: i3 / w1, the module not loaded: Rin'ji, the "
    "basket and the crystal run their template and goober defaults, and no quest of the module can be done, until the rows package of SHEET 8.2 R1 is applied; it is applied now, update 20261118080000, on every lab world: the rows play the subject on i3 / w1). The world "
    "picks the mode; the card neither cleans nor switches it. Quote keys: hl = modules/mod-zone-hinterlands/src/hinterlands.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, "
    "go = src/game/Objects/GameObject.cpp, pl = src/game/Objects/Player.cpp; the rows of SHEET 1 (W, RJ, LB, CC, Q) are cited in the quotes. Setup is the shortest legal "
    "way to the subject (the hops, god mode, the clears, the premises); the accepts, the follows, the clicks, the fights, the loot and the turn-ins are a player's, GM "
    "off. A quest's server state is read by `.quest status` (never `.quest complete` as a premise), the client's quest log beside it. The speakers' lines as benilla "
    "shows them were heard in the first runs (2026-11-15) where a step reached them, and the quotes give the measured times; the monster-say record matches a plain word "
    "of each text and the clauses read the record, not a wait. A read of a "
    "spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not and the client drops it at the next visibility pass, `go:1278-1284`). "
    "A window hangs on a mark set inside its own step and ends inside it; where the sheet's window hangs on an earlier mark, the step starts at a fixed offset of that "
    "mark (a clock hold) and its window hangs on its own start. A chat forbid has a `.gps` reply inside its window. Do not run between 02:00 and 03:00: event 152 makes "
    "map-0 console errors. The fights: a swing starts only within 9.9 yd and again while no blow has been read for 4 s; the lab's FALLBACK blow `.aoedamage` is named "
    "where it stands and its count is recorded; deaths are the combat log's \"X dies.\" lines only. No KNOWN FAILS: the rows of R1 (update 20261118080000) play the subject on i3 / w1, so every step is judged on both modes. The module fixes of SHEET 8.2 are fixed in the module (fork/1181dev 816db4164, live on i1 / i2 / w2 from build 8290ced2; a world on the old module goes red there), so the steps that judge a fixed behaviour are green on both modes: item 5 (Kheyna teleports into the rift: hl-crystal's Credit step), item 6 (the group is credited: hl-crystal-group's Credit step, Two's clause), item 3 (tick 0 must advance: the Show step's CC4 window, Kheyna's line in c+1 .. c+15). Not judged, with the reason: item 7 (a second click on the open basket) has no player's way: the use sets GO_FLAG_IN_USE on the open goober (`go:1531`) and the 1.12 client refuses to interact with an object in use (\"-> NoAction\" on both modes, w2-20261115-135123, i3-20261115-140553); item 1 (a starter gone before tick 1) has a player's way (log out, hearth or die within about 5 s of the click), but on "
    "an unfixed shared lab world it crashes the server, so its card waits for the fix; item 2 (a drakonid gone before tick 5) has no player's way (the drakonids are "
    "summoned and immune to a player); item 4 (code running on after a reset) has no player's way either: its failure paths need a summon gone mid-show, and "
    "the drakonids, Chromie and Kheyna are immune to a player from tick 6, so only the crash paths of items 1 and 2 reach them, while tick 0's own reset path "
    "already stops; item 8 (Rin'ji's post texts after a fight past point 17) stays unjudged because the Setup clear leaves no foe that reliably reaches him in "
    "h .. h+7.5 (whether an uncleared owlbeast does is a lab point); items 9-14 are notes. Still open, not judged: D7 (the lost check's shape: C++ 1 s after the start, then every 5 s, over the group's online members; the rows every 5 s from the start, `datalong3` 5) "
    "and D11 (the crystal's two notifications: no script command sends one, core SPEC N18 / N21; they are recorded on C++ only). No old card covers this module "
    "(`bm-antnormi` shares a name only). `depends` holds the module and the runner; the rows update of R1 (20261118080000) is part of it.")


def near_self(tag, x, y, r, what):
    """One's own place after a hop: `.gps` on himself, 'hl <tag> ok|off d=' within `r` yd (2D) of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the lead's own place: the `.gps` reads the selection, him"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the lead's place, %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY) then return 'hl %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if d <= %d then return 'hl %s ok d=' .. string.format('%%.1f', d) end return 'hl %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, r, tag, tag), what),
            w(1), mark(tag + "e"), NO_TARGET, w(0.5)]


def info_read(tag, cmd, what, wait=2):
    return [mark(tag), say(cmd, "FALLBACK, a GM read: %s" % what), w(wait), mark(tag + "e")]


def fh(var, secs, c=None, every=0.5, extra=45):
    """Hold with the escort's follow tick (Rin'ji selected and followed, no swing, the FALLBACK hop when the follow is blocked) until `secs` seconds after
    the stamp `var`."""
    return until("trtkf() return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + extra) / every), c=c or
                 "the lead follows Rin'ji (FollowUnit, a player's) and holds to %s + %g s" % (var, secs))


# the escort's follow outlives the fight tick (the client refuses FollowUnit on a hostile and leaves a running follow alone) and the hold's turn does not end
# it, so the follow turns the lead back to Rin'ji under the hold (Burning Steppes, w1-20261115-071555): a walk of the host's ends it before the hold
FOLLOW_END = A({"walk": 1}, "a host walk ends the client's follow on Rin'ji before the hold (the hold's turn does not, and the follow turns Orko back to him)")
MELEE_ON = A({"melee": True}, "the lead holds melee on the foe he has selected, as a player does: turned to it and within reach")
# the first swing waits a second after the hold's turn: a swing sent in the turn's own frame is refused for the facing (Burning Steppes, i1-20261115-045557)
SWING_WAIT = lua("trtSwT = GetTime() - 1.5 return 'hl swing wait'", "the first swing comes 1 s after the hold has turned the lead to the foe")
MELEE_OFF = A({"melee": False}, "the hold ends and the swing stops before the lead follows Rin'ji again")
HIGHVALE = "{'Highvale Ranger', 'Highvale Outrunner'}"


def clear_at(g, r, why):
    return [say(".go creature %d" % g, "FALLBACK, setup: the hop to the Highvale spawn %d (%s)" % (g, why)), w(5),
            say(".aoedamage 20000 %d" % r, "FALLBACK, setup: the clear of the Highvale within %d yd (the player's valid targets only); the count is recorded" % r), w(3),
            lua("trtCl = (trtCl or 0) + 1 return 'hl clear %d n=' .. trtCl .. ' dies=' .. trtDieN" % g, "a record, not judged: the Setup's clears so far and the \"dies\" lines read")]


def setup_rinji(full):
    """The Setup of the two Rin'ji cards: GM on, the helpers, god mode, the hop to him, `.respawn` when he is not found, the clears (by the whole path when `full`,
    the Marksman of segment 3-4 and the cage always), the premises with GM off."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TS, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and fight ticks"),
            lua(LUA_X, "the card's own Lua: the swing state, the escort's follow tick"),
            lua("trtCl = 0 trtex() return trtwatch()", "the record is armed: the monster-say record, the deaths, the `.gps` parse, the swing state"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % RJ_G, "FALLBACK, setup: the hop to Rin'ji's spawn at the cage (no game_tele names the place)"), w(8),
            lua("TargetByName(trtRN, true) return 'hl pre'", "Rin'ji by name (a frame late)"), w(0.7),
            lua("if UnitName('target') ~= trtRN or UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'hl rinji=respawn' end return 'hl rinji=found'",
                "FALLBACK, named: Rin'ji is not found (he is back only 350 s after an earlier run's end), so `.respawn` at the cage; recorded"), w(3)]
    for g, r in (CLEAR if full else CLEAR_NEAR):
        acts += clear_at(g, r, "the Highvale, the wolf and the owlbeast by the path stand off the cage, beyond the cage's 40 yd clear")
    acts += [say(".go creature %d" % RJ_G, "FALLBACK, setup: back to the cage"), w(8)]
    acts += [say(".aoedamage 20000 40", "FALLBACK, setup: the clear of the Highvale by the cage (93294, 93527, 93521; Rin'ji is friendly and immune to players); the count is recorded"), w(3),
             lua("trtCl = (trtCl or 0) + 1 return 'hl clear cage n=' .. trtCl .. ' dies=' .. trtDieN", "a record, not judged: the clears and the \"dies\" lines read")]
    acts += list(GM_OFF) + [w(2)]
    acts += [mark("sq")]
    acts += pick_unit(RJ)
    acts += lread("v0", "return trtunit(trtRN)", "Rin'ji: alive, within 11 yd of the lead (3D), out of combat")
    acts += npc_info("ni", "his flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected Rin'ji")
    acts += unit_gps("pl", CAGE_AT[0], CAGE_AT[1], 5, "RJ1: Rin'ji's place against the cage's (262.98, -2758.03)")
    acts += info_read("go0", "%s%d" % (".gobject info ", CAGE_G), "the cage's state before the accept")
    acts += status_read("q0", Q_RJ, "the quest premise: 2742 is not taken")
    acts += [NO_TARGET, w(0.5)] + gps_probe("sg") + [mark("su")]
    chk = [E("hl unit=ok near idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Rin'ji is alive, within 11 yd of the lead and out of combat (the Setup cleared the Highvale by the cage); otherwise a pull, an earlier run's escort or a corpse "
                   "is there and the card cannot be judged"),
           P_FLAG("npcFlags: 2.", "ni", "at rest Rin'ji is a quest giver (npc flags 2, SHEET 1.1); otherwise an earlier run's escort is not over (he is back 350 s after his "
                                        "end) and the card cannot be judged"),
           P_FLAG("Faction: 126.", "ni", "at rest Rin'ji has faction 126 (the template); otherwise cannot judge")]
    chk += aiinfo_checks("ai", ("npc_rinjiAI", ["AggressorAI", "CreatureEventAI"]), "Rin'ji", "AggressorAI from his template on a world without the rows (ai_name ''), CreatureEventAI from the rows package")
    chk += [E("hl pl ok", "lua", after="pl", before="ple", mn=1, premise=True, quote="RJ1: Rin'ji sits within 5 yd of the cage's place; otherwise cannot judge"),
            E("GO State: 1", "chat", after="go0", before="go0e", mn=1, premise=True, quote="RJ1: the cage is shut before the accept (`.gobject info 46065`, \"GO State: 1\"); otherwise cannot judge"),
            F("Quest ID: %d - [INCOMPLETE]" % Q_RJ, "chat", after="q0", before="q0e", premise=True, quote="2742 is not taken (the [setup] removes it); otherwise cannot judge"),
            F("Quest ID: %d - [COMPLETE]" % Q_RJ, "chat", after="q0", before="q0e", premise=True, quote="2742 is not complete before the accept; otherwise cannot judge"),
            F("seen 2694 ", "wire", after="sq", before="su", premise=True,
              quote="no Highvale Ranger is seen from the end of the clear to the Setup's end (the clear holds); otherwise cannot judge; a `.gps` reply is inside the window"),
            FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, the hop to Rin'ji, the clears of the Highvale by his path, his flags and faction before the accept, his AI class read (W2), the cage and the quest premises",
                acts, chk, control=True)


def accept_rinji(full):
    """RJ1-RJ4 (and RJ2 when `full`): the dialog, the accept, the cage, his faction and flags, the quest's state; the follow tick holds the lead by him."""
    hop = ("trtHop = '.go creature %d' " % RJ_G) if full else "trtHop = nil "
    acts = [lua("trtAcc = nil trtDf = nil trtFar = 0 trtHopN = 0 %sreturn trtwatch()" % hop,
                "the record is armed afresh at the accept%s" % (" (and the FALLBACK hop's line for a blocked follow)" if full else " (no FALLBACK hop: the lead runs away on purpose)"))]
    acts += near_click(RJ, RJ_G, "the player's click on Rin'ji opens his quest dialog (2742 to give, SHEET 1.1)")
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % esc(QT_RJ), every=2, mx=10, mk="acc",
                   c="the player presses Accept on 2742 \"Rin'ji is Trapped!\" (the module's accept hook runs at it)"), w(0.5), fh("trtAcc", 1)]
    acts += npc_info("f1", "RJ3 / RJ4: at the accept + 1 s his npc flags and faction (GM mode stays off: the command asks the account's level)")
    acts += [fh("trtAcc", 2.2)]
    acts += info_read("go2", ".gobject info %d" % CAGE_G, "RJ1: the cage's state at about acc+2")
    acts += status_read("q1", Q_RJ, "RJ: the quest as the server holds it after the accept (INCOMPLETE: an event quest waits for its event)")
    if full:
        acts += [fh("trtAcc", 9.5, c="the lead follows Rin'ji to acc+9.5: the cage's auto-close comes at about acc+4")]
    acts += [mark("ae")]
    chk = [E("go~ %d state 1 -> 0" % CAGE_E, "wire", after="acc", within=3, mn=1,
             quote="RJ1: at the accept the cage opens (`hl:221-223`, `go:1513`): wire `go~ 142036 state 1 -> 0` in acc..acc+2"),
           E("GO State: 0", "chat", after="go2", before="go2e", mn=1,
             quote="RJ1: `.gobject info 46065` at about acc+2 says \"GO State: 0\" (the cage is open)"),
           E("Faction: 33.", "chat", after="f1", before="f1e", mn=1,
             quote="RJ3: at the accept he takes faction 33 (`hl:224-225`): `.npc info` at acc+1 says \"Faction: 33.\""),
           E("Unit Flags: 37120.", "chat", after="f1", before="f1e", mn=1,
             quote="RJ3: and he loses IMMUNE_TO_NPC: the same `.npc info` says \"Unit Flags: 37120.\" (4352 of the template's 4864 less 0x200, plus the "
                   "core's USE_SWIM_ANIMATION 0x8000, Creature.cpp:718-720; 37632 at rest; measured on both modes, i1-20261115-141155, w1-20261115-140942)"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="RJ4: his npc flags go to 0 (`esc:513`): \"npcFlags: 0.\""),
           E("Quest ID: %d - [INCOMPLETE]" % Q_RJ, "chat", after="q1", before="q1e", mn=1,
             quote="the accept leaves 2742 INCOMPLETE on the server (the event comes at point 17); equal on both once the accept works")]
    if full:
        chk.append(E("go~ %d state 0 -> 1" % CAGE_E, "wire", after="acc+3", within=5, mn=1,
                     quote="RJ2: the cage shuts again after its 4 s auto-close (`go:659-690`, `w0508:4125`): wire `go~ 142036 state 0 -> 1` in acc+3 .. acc+8"))
    return Step("Accept", "Orko accepts 2742 through Rin'ji's dialog: the cage opens, he takes faction 33 and npc flags 0 (RJ1, RJ3, RJ4%s)" % (", RJ2" if full else ""),
                acts, chk, timeout=180)


def P_FLAGS0():
    return P_FLAG("npcFlags: 0.", "f1", "the escort started: Rin'ji's npc flags are 0 at the accept + 1 s (the Accept step's read, RJ4); otherwise there is no escort to judge")


def amb_fight(n, cap_rows):
    """The first moves of an ambush: hold melee by Rin'ji until a foe fights him (a1: the foe selected, never a swing from beyond reach), then the fight."""
    t = "trtA%d" % n
    # the deaths that end the fight are the ambushers' by name: Rin'ji's own "dies" line must not end it (i2-20261115-155917: he died at a1+26, 16:04:33.211 in
    # the combat log, and the count of every "dies" line ended the fight as if it were won)
    hv = "((trtDie['Highvale Ranger'] or 0) + (trtDie['Highvale Outrunner'] or 0))"
    return [lua("trtDN = 0 trtDieN = 0 trtDie = {} trtAoeN = 0 trtSwN = 0 trtDf = nil %s = nil return 'hl amb%d armed'" % (t, n), "the fight counts of ambush %d start afresh" % n),
            until("trtkf() if (trtDN or 0) >= 1 then %s = GetTime() return true end return false" % t, every=0.5, mx=cap_rows, mk="a%d" % n,
                  c="the lead follows Rin'ji with no swing (the FALLBACK hop if the follow is blocked) and, when a foe fights him, takes it; a%d = that moment" % n),
            FOLLOW_END, MELEE_ON, SWING_WAIT,
            # the FALLBACK blow after 10 s: three ambushers take Rin'ji's 2556 hp in 26-35 s (i2-20261115-155917 dead at a1+26, i3-20261115-160904 1118 left
            # at a1+25), so a blow after 30 s comes too late for him on either mode
            until("if not %s then return true end local r = trtfg(%s, 10, true) return (r and %s >= 3) or GetTime() - %s >= 70" % (t, HIGHVALE, hv, t), every=0.5, mx=160,
                  c="the fight: a Highvale Ranger or Outrunner (by the full names) within 28 yd is fought (a swing only within 9.9 yd, restarted while no blow has been read "
                    "for 4 s), the FALLBACK `.aoedamage` after 10 s of it (count recorded); done at three \"dies\" lines of the Highvale by name with none left within "
                    "28 yd, or 70 s"),
            MELEE_OFF,
            lua("return 'hl amb%d aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(%s) .. ' rinji=' .. tostring(trtDie[trtRN] or 0) "
                ".. ' hop=' .. tostring(trtHopN or 0)" % (n, hv),
                "a record, not judged: the FALLBACK blows, the swings, the ambushers' deaths, Rin'ji's own \"dies\" lines and the FALLBACK hops so far"), w(1)]


def ambush_step(n, name):
    first = n == 1
    acts = amb_fight(n, 100 if first else 260)
    # every window of the step ends at fe, the fight's end: a window that reached past the last action held the step open with the lead standing
    # while Rin'ji walked on (i3-20261115-160904: the first step held to a1+72, so the second summon, seen 16:14:48.177, came 0.8 s before the second
    # step began; the second held to its start + 95 s, 61 s with the lead still, and Rin'ji, 106 yd off, lost his player at 16:16:08)
    acts += [mark("fe%d" % n)]
    sm = "s%d" % (2 + n)
    st = sm + ("+1" if first else "")
    fe = "fe%d" % n
    chk = [P_FLAGS0(),
           E("seen 2694 ", "wire", after=st, before=fe, mn=1,
             quote="RJ%d: %s one Highvale Ranger is seen (the ambush's summon, `hl:%s`, a new guid): wire `seen 2694 ` from this step's start to the fight's end (%s)"
                   % (7 if first else 8, "point 7:" if first else "point 13:", "157-160, 125-146" if first else "161-164",
                      "acc+30 .. acc+70 by the sheet, this step starts at acc+28; measured acc+42 on the rows, i3-20261115-160904" if first else
                      "a1+40 .. a1+120 by the sheet, this step starts when the first ambush is fought out; measured a1+71 on the rows, i3-20261115-160904")),
           E("seen 2691 ", "wire", after=st, before=fe, mn=2, per_unit=True,
             quote="RJ%d: and two Highvale Outrunners are seen (`seen 2691 ` of two units in the same window)" % (7 if first else 8)),
           E("Highvale Ranger dies.", "combat", after="a%d" % n, before=fe, mn=1,
             quote="RJ%d: the lead fights what attacks Rin'ji: the Ranger dies (a%d .. a%d+45 by the sheet; the window ends at the fight's end, at most a%d+70; the combat log's "
                   "\"X dies.\" lines only, the FALLBACK's kills included)" % (7 if first else 8, n, n, n)),
           E("Highvale Outrunner dies.", "combat", after="a%d" % n, before=fe, mn=2,
             quote="RJ%d: and the two Outrunners die (the combat log's \"X dies.\" lines only)" % (7 if first else 8))]
    return Step(name, "The %s ambush at point %d: one Ranger and two Outrunners are summoned and fought (RJ%d)" % ("first" if first else "second", 7 if first else 13, 7 if first else 8),
                acts, chk, timeout=300 if first else 420)


def card_rinji():
    setup = setup_rinji(True)
    accept = accept_rinji(True)
    # Walk: the follow, the clock hold to acc+28 (the next step starts there), the record of 3787
    acts = [lua("trtDf = nil trtDN = 0 return 'hl walk armed'", "no earlier fight state is left")]
    acts += [fh("trtAcc", 16, c="the lead follows Rin'ji (FollowUnit, a player's: he walks at 2.5 yd/s, the first move 2.5 s after the accept) to acc+16")]
    acts += lread("j", "return trtsayat('j3787', trtAcc, 2, 15) .. ' spk=' .. tostring(trtSpk['j3787'])",
                  "RJ5: the monster-say record: 3787 within acc+2 .. acc+15, with its speaker")
    acts += [fh("trtAcc", 28, c="the lead follows him on to acc+28: the first ambush comes at point 7, about acc+41, and the next step starts here")]
    chk = [P_FLAGS0(),
           E("hl say j3787=ok", "lua", after="j", before="je", mn=1,
             quote="RJ5: at point 1 Rin'ji says 3787 to the player (`hl:153-155`) within acc+2 .. acc+15; heard as \"Rin'ji says: Rin'ji is free!\" at "
                   "acc+3.9 on the C++ (i1-20261115-141155) and acc+4.0 on the rows (w1-20261115-140942)")]
    s_walk = Step("Walk", "Orko follows Rin'ji: he walks the path and says 3787 at its first point (RJ5)", acts, chk, timeout=240)

    s_a1 = ambush_step(1, "Ambush 1")
    s_a2 = ambush_step(2, "Ambush 2")

    # Post
    acts = [lua("trtDf = nil trtH = nil trtMs = 0 return 'hl post armed'", "no earlier fight state is left"),
            until("trtkf() if trtSay['j3790'] then trtH = trtSay['j3790'] return true end return false", every=0.5, mx=260, mk="h",
                  c="the lead follows Rin'ji to point 17 (a defend without a swing if a foe jumps him, the FALLBACK hop if the follow is blocked); h = the first hearing "
                    "of 3790: his text is the arrival, heard in a fight or out of one (no `.gps` read waits on a point here)"),
            lua("if not trtH then return 'hl h=none' end return trtsayat('j3790', trtA2, 25, 100) .. ' spk=' .. tostring(trtSpk['j3790']) .. ' hop=' .. tostring(trtHopN or 0)",
                "RJ13: 3790 within a2+25 .. a2+100 (the clock of the second ambush's first fight); the FALLBACK hops recorded"), w(0.5),
            lua("if UnitName('target') ~= trtRN then TargetByName(trtRN, true) return 'hl repick' end return 'hl rinji selected'",
                "Rin'ji selected again for the `.gps` read (a foe the defend took would be read instead)"), w(0.5)]
    acts += unit_gps("pt", P17[0], P17[1], 3, "RJ6: Rin'ji's place at point 17 (19.59, -2908.71) at about h+1.5 (he waits 7.5 s there)")
    acts += lread("qq", "return trtq('%s')" % esc(QT_RJ), "RJ13: the quest log's 2742 (isComplete 1 once the event is made)")
    acts += status_read("hq", Q_RJ, "RJ13: the quest as the server holds it after point 17 ([COMPLETE] - Rewarded: No)")
    acts += [until("trtkf() return GetTime() - trtH >= 9", every=0.5, mx=50, c="the lead follows Rin'ji again (he runs after point 17) to h+9"),
             lua("return trtsayat('j3817', trtH, 1.5, 4.5) .. ' ' .. trtsayat('j3818', trtH, 4.5, 7.5) .. ' spk=' .. tostring(trtSpk['j3817']) .. '/' .. tostring(trtSpk['j3818'])",
                 "RJ15: the monster-say record: 3817 within h+1.5 .. h+4.5 and 3818 within h+4.5 .. h+7.5, with their speakers"), w(1), mark("pe")]
    chk = [P_FLAGS0(),
           E("hl say j3790=ok", "lua", after="s5", before="pe", mn=1,
             quote="RJ13: at point 17 he says 3790 (`hl:165-170`, benilla, unverified) within a2+25 .. a2+100"),
           E("hl pt ok", "lua", after="pt", before="pte", mn=1,
             quote="RJ6: after the path's 17 points he stands within 3 yd of point 17 (`swp`) at about h+1.5"),
           E("hl q=complete", "lua", after="qq", before="qqe", mn=1,
             quote="RJ13: the quest log's 2742 is complete (isComplete 1) at about h+4 (h .. h+6 here)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_RJ, "chat", after="hq", before="hqe", mn=1,
             quote="RJ13: `.quest status 2742` says \"[COMPLETE] - Rewarded: No\" (the escort's player has the event, `pl:15994`)"),
           E("hl say j3817=ok", "lua", after="qq", before="pe", mn=1,
             quote="RJ15: 3817 \"Rin'ji will tell you secret now\" in h+1.5 .. h+4.5 while out of combat (`hl:175-200`, benilla, unverified)"),
           E("hl say j3818=ok", "lua", after="qq", before="pe", mn=1,
             quote="RJ15: and 3818 in h+4.5 .. h+7.5"),
           F(" on %d" % RJ_E, "wire", after="h", before="pe",
             quote="RJ16: nobody attacks Rin'ji from h to h+9 (a fight there would drop the post texts, item 8: not judged, the Setup clear leaves none): no wire `attack start by <entry> on 7780`")]
    s_post = Step("Post", "Point 17: Rin'ji says 3790, 2742 is complete, he stands at the point and says 3817 and 3818 (RJ13, RJ6, RJ15)", acts, chk, timeout=300)

    # End
    acts = [lua("trtMs = 0  return 'hl end armed'", "the miss count starts afresh"),
            until("if UnitName('target') ~= trtRN then trtMs = (trtMs or 0) + 1 TargetByName(trtRN, true) else trtMs = 0 FollowUnit('target') end return trtMs >= 4 and trtH ~= nil and GetTime() - trtH >= 14",
                  every=0.5, mx=140, mk="x",
                  c="the lead follows Rin'ji (he runs at 8 yd/s after point 17) until he is gone from the client for 2 s; x = that moment (at least h+14)")]
    acts += [w(1)] + [mark("xr")]
    acts += gps_probe("xg")
    acts += [w(8), mark("xe")]
    chk = [P_FLAGS0(),
           E("gone %d " % RJ_E, "wire", after="s6+4", within=56, mn=1,
             quote="RJ18: at point 23 the escort ends: `DisappearAndDie`, no instant respawn (`esc:256-287`): wire `gone 7780 ` in h+15 .. h+60 (this step starts at h+10)"),
           F("seen %d " % RJ_E, "wire", after="x", before="xe",
             quote="RJ18: and he does not come back for 10 s after it (the respawn is 350 s): no wire `seen 7780 ` from x to x+10; a `.gps` reply is inside the window")]
    s_end = Step("End", "Rin'ji runs the path's end and vanishes at point 23; he is not back for 10 s (RJ18)", acts, chk, timeout=300)

    # Turn-in
    acts = [say(".gm on", "FALLBACK, the hop to Rin'ji's Secret: 2 km from point 17 by road"), w(1),
            say(".go object %d" % SECRET_G, "FALLBACK: the hop to Rin'ji's Secret (the quest ender, 2 km from point 17 by road)"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += [mark("c"), A({"click": {"object": SECRET_G}}, "the player's click on Rin'ji's Secret opens the dialog of 2742 (its ender)"), w(1.5)]
    acts += lread("dt", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % esc(QT_RJ), every=2, mx=12, mk="r",
                   c="the player works the dialog of 2742 to the reward and takes the first choice if there is one"), w(2)]
    acts += status_read("ts", Q_RJ, "Q2: the quest as the server holds it after the turn-in (rewarded)")
    acts += lread("d2", "return trtdlg()", "a record, not judged: the dialog after the turn-in (2782 offered?)")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_RJ, "chat", after="hq", before="hqe", mn=1, premise=True,
             quote="2742 was complete at point 17 (RJ13); otherwise the turn-in cannot be judged"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_RJ, "chat", after="ts", before="tse", mn=1,
             quote="Q2: Rin'ji's Secret ends 2742: the turn-in is taken and the server holds the quest as rewarded; equal on both once RJ13 holds")]
    s_turn = Step("Turn-in", "Orko turns 2742 in at Rin'ji's Secret: the server holds it as rewarded (Q2; 2782's offer recorded)", acts, chk, timeout=180)

    steps = finish(setup, [accept, s_walk, s_a1, s_a2, s_post, s_end, s_turn])
    names = [s.name for s in steps[1:]]
    assert names == ["Accept", "Walk", "Ambush 1", "Ambush 2", "Post", "End", "Turn-in"], names
    add("hl-rinji", "Rinji-is-Trapped",
        "The Hinterlands: Rin'ji is Trapped -- the accept, the walk, two ambushes, point 17, the end, the turn-in (W2, RJ1-RJ8, RJ13, RJ15, RJ18, Q2)",
        steps, 540, SETUP_WHY + "; the clears of the Highvale by the path", "clear",
        "the Setup's `.aoedamage` clears, in the order Rin'ji passes them, the Highvale Marksman of segment 3-4 (93531, 42 yd from the cage, with 93533, 93528, 93268, 93380), "
        "the Scouts by points 6-8 (93276, 93297, 93277), the Outrunners by points 8-11 (93271, 93270), the Silvermane Wolf by point 13 (93397), the Vicious Owlbeast by "
        "point 17 (93467) and last the Highvale by the cage (93294, 93527, 93521), counted; they respawn after 350 s, which outlasts the walk. The Marksman 93531 "
        "started a fight with Rin'ji at about acc+14 on both modes when only the cage, points 8-11 and 17 were cleared, and killed him (i1-20261115-141155)",
        {}, [
            "Lead faction: Orko alone (Horde): 2742 is Horde only and Rin'ji speaks Orcish (a Darkspear troll); `party = [\"Orko\"]`, `group = false`. Measures W2, RJ1-RJ8, RJ13, RJ15, RJ18, Q2 (SHEET 5: "
            "Setup, Accept, Walk, Ambush 1, Ambush 2, Post, End, Turn-in; Rin'ji 7780, the cage 142036, the Secret 142127, the quest 2742). `[setup]`: `quests_absent = [2742, 2782]`. "
            "FALLBACKs: the hops (to him, to each of the six clears, back, to the Secret, and to him when the follow is blocked), god mode, the clears (`.aoedamage`, counted), `.respawn` if he is not found, the reads (`.npc info`, "
            "`.npc aiinfo`, `.gps`, `.gobject info`, `.quest status`), the defend's `.aoedamage` after 10 s of a fight (count recorded). The accept, the follow, the fights, the click and the "
            "turn-in are a player's, GM off. Orko follows Rin'ji (FollowUnit: the client refuses it on a hostile) with no swing on the walk; five ticks with him beyond 30 yd out of a fight "
            "are a blocked follow and get the named FALLBACK hop to his live spot (`.go creature`, counted). When a foe fights him, a host walk ends the follow, the melee hold takes the "
            "ambusher by its full name and a swing starts only within 9.9 yd, a second after the hold's turn; the hold ends before the follow goes on. Point 17's arrival is his "
            "text 3790, heard in a fight or out of one. The sheet's windows that hang on acc and a1 hang here on the step's own start: the Walk step ends at acc+28 and the first ambush's windows start there; the second "
            "ambush's start where the first is fought out; RJ5, RJ13 and RJ15 read the monster-say record against its clocks. A forbid on a wire `attack start ... on 7780` covers h .. h+9 "
            "(item 8 is not judged). RJ9-RJ12 (the ambushers' aggro, the despawn, the aggro lines) are recorded in the wire, not judged. No KNOWN FAILS: the rows of R1 (update 20261118080000) play the subject on i3 / w1, so every step is judged on both modes. About 9 min. "
            "RERUN: Rin'ji is back 350 s after his end; the Setup brings him back by `.respawn` if he is not found. Not covered: RJ14, RJ16, RJ17, RJ21-RJ28 (E / U rows).",
        ], party=[ORKO])


def card_rinji_lost():
    setup = setup_rinji(False)
    accept = accept_rinji(False)
    acts = [lua("trtD = nil trtAoeN = 0 trtDf = nil return 'hl away armed'", "no earlier read is left"),
            walk(A_SPOT[0], A_SPOT[1], "RJ19: Orko runs 124 yd east-south-east of the cage to open ground, away from Rin'ji (he walks west); on foot, a straight line through the world's collision")]
    acts += from_point("ar", A_SPOT[0], A_SPOT[1], "the lead's distance from spot A after the walk (a record)")
    acts += fallback_go(FB_A, "(not trtD) or trtD > 12", "away",
                        "the walk did not bring the lead to spot A (a wall or a pull on the way), so `.go xyz` does; recorded; then the player again")
    acts += [mark("l"), lua("trtL = GetTime() trtQF = nil return 'hl l clock'", "the clock of the arrival"),
             until("if trtq('%s') == 'hl q=failed' then trtQF = GetTime() return true end return false" % esc(QT_RJ), every=0.5, mx=44, mk="f",
                   c="the quest log's 2742 failed (isComplete -1), at most 22 s from the arrival: the lost check runs every 5 s out of combat, on the C++ "
                     "and on the rows alike, so the fail comes at most 5 s after the gap passes 100 yd, which is before the arrival"),
             w(0.5)]
    acts += lread("qf", "if not trtQF then return 'hl qf=none' end local d = trtQF - trtL if d >= 0 and d <= 20 then return 'hl qf=ok dt=' .. string.format('%.1f', d) end "
                        "return 'hl qf=off dt=' .. string.format('%.1f', d)", "RJ19: the failure within l .. l+20 of the arrival")
    acts += status_read("fs", Q_RJ, "RJ19: the quest as the server holds it after the fail ([FAILED])")
    acts += [mark("z2")]
    chk = [P_FLAGS0(),
           E("hl qf=ok", "lua", after="qf", before="qfe", mn=1,
             quote="RJ19: Orko is beyond 100 yd and Rin'ji is out of combat: the lost check fails 2742 at most 5 s after the gap passes 100 yd, and the window "
                   "gives it those 5 s: the C++ checks 1 s after the start, then every 5 s (`esc:311-331`); the rows every 5 s from the start (`datalong3` 5), so the two "
                   "are equal here. The gap passes 100 yd during the walk, so the quest log reads it failed (isComplete -1) in l .. l+20"),
           E("Quest ID: %d - [FAILED]" % Q_RJ, "chat", after="fs", before="fse", mn=1,
             quote="RJ19: `.quest status 2742` says \"[FAILED]\" after the fail (`pl:16011`)")]
    s_away = Step("Away", "Orko runs 124 yd from Rin'ji: 2742 fails (RJ19)", acts, chk, timeout=240)

    acts = [lua("trtD = nil return 'hl back armed'", "no earlier read is left"),
            walk(CAGE_AT[0], CAGE_AT[1], "RJ19: Orko runs back to the cage (124 yd, on foot)")]
    # the distance is 3D: the straight walk ends 1.7 yd from the cage on the map but 12.1 yd under it, in the water below his ledge (`.gps` X 262.39
    # Y -2759.64 Z 110.52 against his 122.64, i3-20261115-162730 and i2-20261115-161831 alike), where the player's view of him reads 12.2 yd
    acts += from_point("br", CAGE_AT[0], CAGE_AT[1], "the lead's distance from the cage after the walk, 3D (a record)", z=CAGE_Z)
    acts += fallback_go(".go creature %d" % RJ_G, "(not trtD) or trtD > 8", "back",
                        "the walk did not bring the lead onto the cage's ledge (beyond 8 yd of it, 3D), so `.go creature` does; recorded; then the player again "
                        "(`.gm off` and 4 s before the forbid)")
    acts += [until("return true", every=0.5, mx=2, c="the clock of the arrival: the forbid below hangs on a moment a step action sets"), mark("bk"), w(8)] + gps_probe("bg")
    # `.respawn` takes only an explicitly selected creature (with One selected it answers "You should select a creature.", i1-20261115-142934); the
    # despawned Rin'ji lies at his spawn and a GM sees him, so he is selected under GM, the command brings him back, and the proof is the player's view after
    # `.gm off` (a GM is sent what a player is not, so a wire `seen` under GM proves nothing: `.gm on` itself sent him at 14:33:27 there)
    acts += [say(".gm on", "FALLBACK, the `.respawn` is a GM's; a GM sees the despawned Rin'ji at his spawn"), w(1.5)]
    acts += pick_unit(RJ, mx=16)
    acts += [mark("rs"), say(".respawn", "FALLBACK, RJ20: his respawn at the cage (it would come after 350 s), on the selected Rin'ji"), w(2)]
    acts += list(GM_OFF) + [NO_TARGET, w(2.5)]
    acts += pick_unit(RJ, mx=16)
    acts += lread("rv", "return trtunit(trtRN)", "RJ20: Rin'ji as the player sees him after the respawn, GM off: selected by name, alive, within 11 yd")
    acts += npc_info("f3", "RJ20: after the respawn his faction, npc flags and unit flags")
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_RJ, "FALLBACK, cleanup, not judged: 2742 is removed, so a rerun starts clean"), w(2), NO_TARGET, w(0.5), mark("z3")]
    chk = [P_FLAGS0(),
           F("seen %d " % RJ_E, "wire", after="bk", before="bge",
             quote="RJ19: he vanished at the fail and is not back (the respawn is 350 s): no wire `seen 7780 ` from the arrival at the cage (2 s after `.gm off`) for the 10 s of the "
                   "window; a `.gps` reply is inside it"),
           E("hl unit=ok near", "lua", after="rv", before="rve", mn=1,
             quote="RJ20: `.respawn` brings him back: with GM off the player selects Rin'ji by name, alive, within 11 yd of the cage (a despawned unit is not "
                   "sent to a player)"),
           E("Faction: 126.", "chat", after="f3", before="f3e", mn=1,
             quote="RJ20: his respawn restores faction 126 (`hl:99-105`, TEMPFACTION_RESTORE_RESPAWN): \"Faction: 126.\""),
           E("npcFlags: 2.", "chat", after="f3", before="f3e", mn=1, quote="RJ20: and npc flags 2 (the quest giver is back): \"npcFlags: 2.\""),
           E("Unit Flags: 37632.", "chat", after="f3", before="f3e", mn=1,
             quote="RJ20: and the unit flags at rest, \"Unit Flags: 37632.\" (the template's 4864 plus the core's USE_SWIM_ANIMATION 0x8000, Creature.cpp:718-720: "
                   "IMMUNE_TO_NPC is back; the form read at rest on both modes, i1-20261115-141155, w1-20261115-140942)")]
    s_back = Step("Back", "Orko is back at the cage: Rin'ji is gone, and `.respawn` restores faction 126, npc flags 2 and the unit flags at rest (RJ19, RJ20)", acts, chk, timeout=240)

    steps = finish(setup, [accept, s_away, s_back])
    assert [s.name for s in steps[1:]] == ["Accept", "Away", "Back"]
    add("hl-rinji-lost", "Rinji-is-Trapped",
        "The Hinterlands: Rin'ji is Trapped -- the lead beyond 100 yd: 2742 fails, he vanishes, `.respawn` restores him (W2, RJ1, RJ3, RJ4, RJ19, RJ20)",
        steps, 160, SETUP_WHY + "; the clears of the Highvale by the cage and of segment 3-4", "clear",
        "the Setup's `.aoedamage` clears the Highvale Marksman of segment 3-4 (93531, with 93533, 93528, 93268, 93380), then the Highvale by the cage (93294, 93527, 93521), "
        "counted: the Marksman fought Rin'ji at about acc+14 on the rows (w1-20261115-142548), so the lost check, which runs out of combat only, never ran; spot A keeps 39 yd "
        "from the nearest Highvale of the route",
        {}, [
            "Lead faction: Orko alone (Horde): 2742 is Horde only; `party = [\"Orko\"]`, `group = false`. Measures W2, RJ1, RJ3, RJ4, RJ19, RJ20 (SHEET 5: Setup, Accept, Away, Back; Rin'ji 7780, the quest 2742). "
            "`[setup]`: `quests_absent = [2742, 2782]`. The Setup is hl-rinji's with the clears of segment 3-4 and the cage only. FALLBACKs: the hops, god mode, the clear (`.aoedamage`, counted), `.respawn` if he is "
            "not found (and at the end: RJ20), the reads, `.quest remove` at the end, and the `.go xyz` to spot A or the cage if the walk did not bring the lead there (recorded; the floor of spot A is "
            "in hl_floor.tsv). Away: Orko walks 124 yd to spot A (380.0, -2800.0) at once after the accept while Rin'ji walks west, so the gap passes 100 yd; the quest log's 2742 failed within "
            "20 s of the arrival is read from a clock, then `.quest status`. The walk out is blocked 5 yd from the cage, at (267.8, -2759.4), on both modes (i1-20261115-142934, "
            "w1-20261115-142548), so the `.go xyz` to spot A runs there; the walk back covers the 124 yd but ends in the water 12 yd under his ledge on both modes (i3-20261115-162730, i2-20261115-161831), so the distance back is read in 3D and the `.go creature` hop runs beyond 8 yd. Back: the lead walks back; for 10 s after `.gm off` a forbid on `seen 7780` with a "
            "`.gps` reply inside it; then GM on, Rin'ji selected (a GM sees the despawned unit at his spawn), `.respawn` on him (the command takes only an explicitly selected creature), "
            "GM off, and the player's view of him alive and the flags. The loss is allowed 5 s after the gap passes 100 yd: the C++ and the rows (`datalong3` 5 from the start) both check every 5 s. D7 (the check's group shape) is open and not judged. No KNOWN FAILS: the rows of R1 (update 20261118080000) play the subject on i3 / w1, so every step is judged on both modes. "
            "About 2 min. RERUN: he is back 350 s after the fail unless `.respawn`ed; the Setup brings him back. Not covered: RJ2 (hl-rinji), RJ21, RJ22 (U rows).",
        ], party=[ORKO])


def basket_setup():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TS, "the card's Lua helpers"), lua(LUA_X, "the card's own Lua: the swing state"),
            lua("trtex() trtcs() return trtwatch()", "the record is armed (the player's casts too)"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            lua(AUTO_LOOT % ("1", "on"), "the player's auto loot"), w(0.5),
            say(".go object %d" % BASKET_G, "FALLBACK, setup: the hop to the basket (no game_tele names the place)"), w(8)]
    acts += near_self("bn", BASKET_AT[0], BASKET_AT[1], 6, "the basket is within 6 yd of the lead after the hop")
    acts += info_read("go0", ".gobject info %d" % BASKET_G, "the basket's state before the click")
    acts += status_read("q0", Q_LB, "the quest premise: 7840 is not taken")
    acts += list(GM_OFF) + [w(2), mark("sq")] + gps_probe("sg") + [mark("su")]
    chk = [E("hl bn ok", "lua", after="bn", before="bne", mn=1, premise=True, quote="the basket stands within 6 yd of the lead after the hop; otherwise cannot judge"),
           E("GO State: 1", "chat", after="go0", before="go0e", mn=1, premise=True, quote="LB1: the basket is shut before the click (\"GO State: 1\"); otherwise cannot judge"),
           F("Quest ID: %d - [INCOMPLETE]" % Q_LB, "chat", after="q0", before="q0e", premise=True, quote="7840 is not taken; otherwise cannot judge"),
           F("seen %d " % KID_E, "wire", after="sq", before="su", premise=True, quote="no Vilebranch Kidnapper stands there before the first click; otherwise cannot judge; a `.gps` reply is inside the window"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, the hop to the basket, its state and the quest premise", acts + lab_proof(), chk, control=True)


def card_basket():
    setup = basket_setup()

    # Gate
    acts = [lua("trtNt = {} return 'hl gate armed'", "the record of notifications is armed"), mark("g"),
            A({"click": {"object": BASKET_G}}, "LB1: the player's click on the basket without 7840 in the log (the hook returns true before the goober's own code)"), w(2)]
    acts += info_read("go1", ".gobject info %d" % BASKET_G, "LB1: the basket's state at about g+2")
    acts += [w(4)] + gps_probe("gg")
    chk = [E("GO State: 1", "chat", after="go1", before="go1e", mn=1,
             quote="LB1: a click without 7840 INCOMPLETE opens nothing (`hl:247-263`): `.gobject info 46196` at g+2 says \"GO State: 1\""),
           F("seen %d " % KID_E, "wire", after="g", before="gg",
             quote="LB1: and no kidnapper comes: no wire `seen 14748 ` from g for 6 s (the window ends on a `.gps` reply)")]
    s_gate = Step("Gate", "Orko clicks the basket without the quest: nothing opens, no kidnapper comes (LB1)", acts, chk, timeout=120)

    # Take (Lard)
    acts = [say(".gm on", "FALLBACK, the hop to Lard (1 km by road)"), w(1), say(".go creature %d" % LARD_G, "FALLBACK, setup of the step: the hop to Lard"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += near_click(LARD, LARD_G, "the player's click on Lard opens his dialog (7840 to give)")
    acts += [until("local r = trtaccept('%s') return r == 'accepted'" % esc(QT_LB), every=2, mx=10, mk="ac",
                   c="the player presses Accept on 7840 \"Lard Lost His Lunch\""), w(1.5)]
    acts += status_read("q1", Q_LB, "the quest as the server holds it after the accept (INCOMPLETE)")
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_LB, "chat", after="q1", before="q1e", mn=1, quote="Q3: 7840 is accepted from Lard (Horde only) and is INCOMPLETE: it waits for the lunch 19034")]
    s_take = Step("Take", "Orko takes 7840 from Lard", acts, chk, timeout=150)

    # Open: the click starts the Opening cast (about 4.8 s: 6478 on w2-20261115-135123, 22810 on i3-20261115-140553, whichever the character's spell book
    # holds), and the use comes at its end: the kneel, the three kidnappers and the open in the same tick, at c+4.8 on both modes
    acts = [say(".gm on", "FALLBACK, the hop back to the basket (1 km by road)"), w(1), say(".go object %d" % BASKET_G, "FALLBACK: the hop back to the basket"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += info_read("go3", ".gobject info %d" % BASKET_G, "the basket's state before the click (the premise of Open)")
    acts += [lua("trtNt = {} trtDieN = 0 trtAoeN = 0 trtSwN = 0 trtDie = {} trtSc = {} return 'hl open armed'", "the fight counts and the cast record start afresh"), mark("c"),
             A({"click": {"object": BASKET_G}}, "LB2: the player's click on the basket with 7840 INCOMPLETE (the Opening cast, then the use)"),
             lua("trtC = GetTime() return 'hl c clock'", "the click's clock"),
             until("return GetTime() - trtC >= 5.2", every=0.1, mx=80, c="Orko stands still through the Opening cast (about 4.8 s) to c+5.2"),
             mark("cs"), A({"shot": "cs"}, "LB3: Orko kneels at the use, c+4.8 (by eyes; no client call reads another unit's emote; the wire records `emote 16 by player`)"),
             until("return GetTime() - trtC >= 7.5", every=0.25, mx=40, c="the open's window runs to c+7")]
    acts += lread("o1", "return trtcsr('cast1')", "a record, not judged: the click's Opening as the client shows it (started, finished, failed, interrupted)")
    acts += [mark("ce")]
    chk = [E("GO State: 1", "chat", after="go3", before="go3e", mn=1, premise=True,
             quote="the basket is shut before the click (a rows world's goober shut again after the Gate: its 300 s auto-close); otherwise cannot judge"),
           E("go~ %d state 1 -> 0" % BASKET_E, "wire", after="c", within=7, mn=1,
             quote="LB2: a click with 7840 INCOMPLETE opens the basket at the end of the Opening cast (`hl:252`, `go:1513`): wire `go~ 179910 state 1 -> 0` in c .. c+7; "
                   "measured at c+4.86 on the C++ (w2-20261115-135123) and c+4.80 on the rows (i3-20261115-140553)"),
           E("seen %d " % KID_E, "wire", after="c", within=7, mn=3, per_unit=True,
             quote="LB4: three Vilebranch Kidnappers are summoned (`hl:255-262`) in the same tick as the open: `seen 14748 ` of three units in c .. c+7 (c+4.8 on both modes)"),
           EYES("cs", "LB3: Orko kneels at the use, c+4.8 (read by eyes; the wire's `emote 16 by player` at c+4.8 on both modes is recorded)")]
    s_open = Step("Open", "Orko clicks the basket with the quest: the Opening cast, then it opens and three kidnappers come (LB2, LB4)", acts, chk, timeout=150)

    prem = E("seen %d " % KID_E, "wire", after="c", within=7, mn=3, per_unit=True, premise=True,
             quote="the kidnappers came at the use (LB4); otherwise there is no fight to judge")

    # item 7 (a second click on the open basket) has no player's way: the use sets GO_FLAG_IN_USE on the open goober (`go:1531`, SwitchDoorOrButton) and the
    # 1.12 client refuses to interact with an object in use, so the second click never reaches the server (w2-20261115-135123 and i3-20261115-140553:
    # "click on 0xf11002bec600b474 -> NoAction" at c+9); it is not judged

    # Fight
    acts = [lua("trtSwT = GetTime() - 1.5 return 'hl fight armed'", "the first swing comes 1 s after the hold has turned Orko to a kidnapper"),
            A({"melee": True}, "the lead holds melee with the target he picks: a swing from beyond reach is refused"),
            until("local r = trtfg({'%s'}, 30, true) return (r and (trtDie['%s'] or 0) >= 3) or GetTime() - trtC >= 52" % (KID, KID), every=0.5, mx=120, mk="k",
                  c="the fight: a Vilebranch Kidnapper within 28 yd is fought (a swing only within 9.9 yd, restarted while no blow has been read for 4 s), the FALLBACK `.aoedamage` after 30 s of it "
                    "(count recorded); done at three \"dies\" lines with no kidnapper left alive within 28 yd, or c+52")]
    acts += [lua("return 'hl fight aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDie['%s'] or 0)" % KID,
                 "a record, not judged: the FALLBACK blows, the swings and the kidnappers' deaths"),
             A({"melee": False}, "the hold ends before the loot")]
    # one corpse click: the lunch is a quest drop at 100 % of each kidnapper while 7840 wants it, so the first corpse gives it; a second click by the name would
    # take the nearest corpse again, the emptied one, and "nothing to do" stops the run (Duskwood F15, Dire Maul r327); the summons' corpses despawn 15 s after
    # their death (TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT), so the click comes at once
    acts += [A({"click": KID}, "the player right-clicks the nearest kidnapper's corpse (auto loot on): the lunch is a quest drop of each"), w(2.5),
             lua("return trtloot()", "the pending loot confirmed (benilla's LootSlot)"), w(1.5), lua("CloseLoot() return 'closed'"), w(0.5)]
    acts += lread("l1", "return 'hl items19034=' .. trtcount(%d)" % LUNCH, "LB6: the bag count of the lunch")
    acts += status_read("q2", Q_LB, "LB6: the quest as the server holds it after the loot ([COMPLETE] - Rewarded: No)")
    acts += [lua(AUTO_LOOT % ("0", "off")), w(0.5), mark("ke")]
    chk = [prem,
           E("Vilebranch Kidnapper dies.", "combat", after="s4", before="ke", mn=3,
             quote="LB6: the three kidnappers die (c+5 .. c+45 by the sheet; the combat log's \"X dies.\" lines only; the FALLBACK blow is recorded)"),
           E("hl items19034=1", "lua", after="l1", before="l1e", mn=1, quote="LB6: a kidnapper drops the lunch 19034 (a quest drop, `w0511:61358`): one in the bags"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_LB, "chat", after="q2", before="q2e", mn=1, quote="LB6: and 7840 is complete on the server")]
    s_fight = Step("Fight", "Orko kills the three kidnappers, loots the lunch: 7840 is complete (LB6)", acts, chk, timeout=240)

    # Close
    acts = [until("return GetTime() - trtC >= 56", every=0.5, mx=160, c="Orko stands by the basket to c+56"), mark("cl")]
    acts += [until("return GetTime() - trtC >= 67", every=0.5, mx=60, c="LB7's window runs to c+66; LB8's `go-` / `go+` are in the wire (recorded)"), mark("cle")]
    chk = [prem,
           E("go~ %d state 0 -> 1" % BASKET_E, "wire", any_=["go- %d" % BASKET_E], after="cl+1", within=9, mn=1,
             quote="LB7: the basket shuts 60 s after the click (`hl:266-296`, `go:1503`): wire `go~ 179910 state 0 -> 1` or `go- 179910` in c+57 .. c+66; the rows shut it at 60 s too")]
    s_close = Step("Close", "The basket shuts 60 s after the click (LB7)", acts, chk, timeout=200)

    # Turn-in
    acts = [say(".gm on", "FALLBACK, the hop to Lard"), w(1), say(".go creature %d" % LARD_G, "FALLBACK: the hop to Lard"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += near_click(LARD, LARD_G, "the player's click on Lard opens his dialog (7840 complete: he is its ender)")
    acts += [until("local r = trtturnin('%s') return r == 'reward'" % esc(QT_LB), every=2, mx=12, mk="r", c="the player works the dialog of 7840 to the reward"), w(2)]
    acts += status_read("ts", Q_LB, "LB11: the quest as the server holds it after the turn-in (rewarded)")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_LB, "chat", after="q2", before="q2e", mn=1, premise=True, quote="7840 was complete after the loot (LB6); otherwise the turn-in cannot be judged"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_LB, "chat", after="ts", before="tse", mn=1, quote="LB11: Lard ends 7840: the turn-in is taken and the server holds it as rewarded")]
    s_turn = Step("Turn-in", "Orko turns 7840 in at Lard (LB11)", acts, chk, timeout=150)

    steps = finish(setup, [s_gate, s_take, s_open, s_fight, s_close, s_turn])
    assert [s.name for s in steps[1:]] == ["Gate", "Take", "Open", "Fight", "Close", "Turn-in"]
    add("hl-basket", "Lards-Picnic-Basket",
        "The Hinterlands: Lard's Picnic Basket -- the gate, the take, the open, the fight, the close, the turn-in (LB1, LB2, LB4, LB6, LB7, LB11)",
        steps, 200, SETUP_WHY, "n/a", "none: nothing hostile within 36 yd of the basket; every hostile the card meets is a subject",
        {}, [
            "Lead faction: Orko alone (Horde): 7840 is Horde only and Lard is a Revantusk troll; `party = [\"Orko\"]`, `group = false`. The run's world is named by the Gate step (LB1: \"GO State: 1\" on both modes; "
            "W3 has no read). Measures LB1, LB2, LB4, LB6, LB7, LB11 (SHEET 5: Setup, Gate, Take, Open, Fight, Close, Turn-in; the basket 179910, Lard 14731, the kidnappers 14748, the lunch 19034, "
            "the quest 7840). `[setup]`: `quests_absent = [7840]`. FALLBACKs: the hops (basket, Lard, 1 km by road), god mode, the reads, the defend's `.aoedamage` after 30 s (count recorded). The clicks, the accept, "
            "the fight, the loot and the turn-in are a player's, GM off. The click starts the Opening cast; the use comes at its end, c+4.8 on both modes (w2-20261115-135123, "
            "i3-20261115-140553): the kneel, the three kidnappers and the open in one tick, so LB2 and LB4 read c .. c+7. LB3 (the kneel) is a shot at c+5.2 for eyes. LB5 and LB8 are recorded in the wire. The corpse click is one, by name "
            "(\"Vilebranch Kidnapper\", the nearest corpse, at once: the summons' corpses despawn 15 s after death; the lunch is a quest drop of each, and a second click would take the emptied corpse and stop the run). "
            "The fight ends with no kidnapper left alive within 28 yd. The click's Opening cast is recorded from the client's cast events. "
            "No KNOWN FAILS: the rows of R1 (update 20261118080000) play the subject on i3 / w1, so every step is judged on both modes. Item 7 (a second click on the open basket, fixed in the "
            "module) is not judged: it has no player's way, since the use sets GO_FLAG_IN_USE on the open goober (`go:1531`) and the 1.12 client refuses to interact with an object in use "
            "(the second click at c+9 read \"-> NoAction\" on both modes, w2-20261115-135123, i3-20261115-140553). "
            "About 3 min. RERUN: the basket is shut again 60 s after the click and respawns after 10 s; 7840 is removed by the [setup] at each run. Not covered: LB9 (no player's way: the open basket "
            "is in use, as item 7 above), LB10, LB12.",
        ], party=[ORKO])


TWO = "Two"
LUA_TWO = ("function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
           "return 'hl two helper'")


def two_status(tag, what):
    return [mark(tag), say(".quest status %d %s" % (Q_CR, TWO), "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def crystal_setup(group):
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TS, "the card's Lua helpers"), lua(LUA_X, "the card's own Lua: the swing state"),
            lua("trtex() return trtwatch()", "the record is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go object %d" % CRYSTAL_G, "FALLBACK, setup: the hop to the crystal (no game_tele names the place)"), w(8)]
    chk = []
    if group:
        acts += [lua(LUA_TWO, "Two's party unit"),
                 mark("tw"), say(".summon %s" % TWO, "FALLBACK, setup: Two comes to the lead at the crystal (a bot cannot walk in behind a hop)"), w(4),
                 until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15, c="the wait for Two beside the lead (the summon)"),
                 lua("local u = trttwo() return 'hl two=' .. (u and 'party' or 'none') .. ' near=' .. ((u and CheckInteractDistance(u, 4)) and 'yes' or 'no')",
                     "Two is in the lead's group and within 30 yd of him"), w(0.5), mark("twe"),
                 lua("local u = trttwo() if u then TargetUnit(u) end return 'hl two picked=' .. tostring(u ~= nil)", "Two is selected for the GM commands"), w(1),
                 mark("tg"), say(".god on", "FALLBACK, setup: god mode for Two too (`.god` takes the selected player)"), wait_for("chat", "Mode GOD : [ON]", 5, after="tg"), w(0.5), mark("tge"),
                 say(".bot stay %s" % TWO, "FALLBACK, setup: Two holds at the crystal"), w(1.5), NO_TARGET, w(0.5),
                 say(".quest remove %d %s" % (Q_CR, TWO), "FALLBACK, setup: no earlier run's 80411 is left on Two"), w(1),
                 say(".quest add %d %s" % (Q_CR, TWO), "FALLBACK, setup: Two is on 80411 (`.quest add` names him; no giver, so no hook)"), w(1.5)]
        acts += two_status("t1", "Two's 80411 before the show (INCOMPLETE)")
        chk += [E("near=yes", "lua", after="tw", before="twe", mn=1, premise=True, quote="Two is in the lead's group and stands within 30 yd of him; otherwise there is no group to read and the card cannot be judged"),
                E("Mode GOD : [ON]", "chat", after="tg", before="tge", mn=1, premise=True, quote="Two has god mode; otherwise a hit could make him a dead member and cannot judge"),
                E("Quest ID: %d - [INCOMPLETE]" % Q_CR, "chat", after="t1", before="t1e", mn=1, premise=True,
                  quote="Two holds 80411 as INCOMPLETE before the show (`.quest status`); otherwise there is no credit to read and the card cannot be judged")]
    acts += near_self("cn", CRYSTAL_AT[0], CRYSTAL_AT[1], 6, "the crystal is within 6 yd of the lead after the hop")
    acts += info_read("go0", ".gobject info %d" % CRYSTAL_G, "the crystal's state before the click")
    acts += status_read("q0", Q_CR, "the quest premise: 80411 is not taken")
    acts += list(GM_OFF) + [w(2), mark("sq")] + gps_probe("sg") + [mark("su")]
    chk += [E("hl cn ok", "lua", after="cn", before="cne", mn=1, premise=True, quote="the crystal stands within 6 yd of the lead after the hop; otherwise cannot judge"),
            E("GO State: 1", "chat", after="go0", before="go0e", mn=1, premise=True, quote="CC1: the crystal is shut before the click (\"GO State: 1\"); otherwise cannot judge"),
            F("Quest ID: %d - [INCOMPLETE]" % Q_CR, "chat", after="q0", before="q0e", premise=True, quote="80411 is not taken by the lead; otherwise cannot judge"),
            F("seen %d " % KH_E, "wire", after="sq", before="su", premise=True, quote="no Kheyna stands there before the first click; otherwise cannot judge; a `.gps` reply is inside the window"),
            FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, the hop to the crystal%s, its state and the quest premise" % (", Two staged on 80411" if group else ""), acts + lab_proof(), chk, control=True)


def say_ok(key, who, lo, hi, tx, base="trtK"):
    return "trtsayat('%s', %s, %g, %g)" % (key, base, lo, hi)


def card_crystal(group):
    setup = crystal_setup(group)
    steps = []
    sp = "hl-crystal-group" if group else "hl-crystal"

    if not group:
        acts = [lua("trtNt = {} return 'hl gate armed'", "the record of notifications is armed"), mark("g"),
                A({"click": {"object": CRYSTAL_G}}, "CC1: the player's click on the crystal without 80411 in the log"), w(2)]
        acts += info_read("go1", ".gobject info %d" % CRYSTAL_G, "CC1: the crystal's state at about g+2")
        acts += [w(2)] + lread("nt", "return 'hl notify req=' .. tostring(trtNt.req or 0) .. ' evt=' .. tostring(trtNt.evt or 0)",
                               "CC1 / D11: a record, not judged: \"Requires An Infinite Hunt\" as the client shows it (C++ only; rows send none)")
        acts += gps_probe("gg")
        chk = [E("GO State: 1", "chat", after="go1", before="go1e", mn=1,
                 quote="CC1 / CC21: a click without 80411 INCOMPLETE opens nothing (`hl:806-808`): \"GO State: 1\" at g+2"),
               F("seen %d " % KH_E, "wire", after="g", before="gg",
                 quote="CC1: and no Kheyna comes: no wire `seen 81041 ` from g for 6 s (the window ends on a `.gps` reply); D11 stays open (the notification)")]
        steps.append(Step("Gate", "One clicks the crystal without the quest: nothing starts (CC1; the notification recorded)", acts, chk, timeout=120))

    acts = [SELF, w(0.5), say(".quest add %d" % Q_CR, "FALLBACK, setup of the step: 80411 is in the log (the giver Chromie stands in Andorhal; DECISIONS 3)"), w(1.5)]
    acts += status_read("q1", Q_CR, "the quest as the server holds it after the add (INCOMPLETE)")
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_CR, "chat", after="q1", before="q1e", mn=1, quote="Q4: 80411 is taken and INCOMPLETE: it waits for the credit of 60373")]
    steps.append(Step("Take", "One takes 80411 (`.quest add`: the giver stands in Andorhal)", acts, chk, timeout=100))

    # Show
    acts = [lua("trtNt = {} trtK = nil trtT = nil trtDieN = 0 return trtwatch()", "the record is armed afresh at the click"), mark("c"),
            A({"click": {"object": CRYSTAL_G}}, "CC2: the player's click on the crystal with 80411 INCOMPLETE (the player summons Kheyna, `hl:790-796`)"),
            lua("trtC = GetTime() return 'hl c clock'", "the click's clock"), w(1),
            until("if trtSay['early'] then trtK = trtSay['early'] return true end return false", every=0.5, mx=40, mk="k1",
                  c="CC4: Kheyna's literal line with One's name is heard (tick 1, c+1.6 .. c+1.7 measured on both modes); k1 = that moment; never a wait_for on a line of the show"),
            until("if not trtK then return true end return GetTime() - trtK >= 2", every=0.25, mx=40, c="One stands to k1+2")]
    acts += info_read("go4", ".gobject info %d" % CRYSTAL_G, "CC21: the crystal's state at about k1+2")
    acts += [until("if not trtK then return true end return GetTime() - trtK >= 15", every=0.25, mx=100, c="One stands to k1+15"), mark("s"),
             A({"click": {"object": CRYSTAL_G}}, "CC19: a second click while the show runs, at about k1+15"), w(5.5), mark("se")]
    if group:
        acts += [until("if not trtK then return true end return GetTime() - trtK >= 44", every=0.5, mx=100, c="One stands to k1+44")]
    acts += [until("if not trtK then return true end if trtSay['k406'] then trtT = trtSay['k406'] return true end return false", every=0.5, mx=100, mk="t11",
                   c="tick 11: -1780406 is heard; t11 = that moment (the Fight step's clock)"), w(0.5)]
    tx = [("k401", 4, 7), ("k402", 11.5, 14.5), ("k404", 30.5, 33.5), ("k405", 38, 41)]
    code = "if not trtK then return 'hl say none' end return " + " .. ' ' .. ".join("trtsayat('%s', trtK, %g, %g)" % t for t in tx) + \
           " .. ' ' .. trtsayat('k403', trtK, 25, 28) .. ' ' .. trtsayat('k406', trtK, 43, 46) .. ' ' .. trtsayat('k66157', trtK, 43, 46) .. ' ' .. trtsayat('early', trtC, 1, 15)"
    if group:
        code = "if not trtK then return 'hl say none' end return trtsayat('early', trtC, 1, 15)"
    acts += lread("tx", code, "CC4-CC14: the monster-say record: each line within its window from k1 (a record of the first hearing, with the clocks)")
    acts += lread("nt2", "return 'hl notify req=' .. tostring(trtNt.req or 0) .. ' evt=' .. tostring(trtNt.evt or 0)", "CC19 / D11: a record, not judged: \"Event in Progress\" as the client shows it (C++ only)")
    acts += [mark("z1")]
    chk = [E("seen %d " % KH_E, "wire", after="c", within=3, mn=1, quote="CC2: the click summons Kheyna at (658.04, -4105.24): wire `seen 81041 ` in c .. c+2"),
           E("hl say early=ok", "lua", after="tx", before="txe", mn=1,
             quote="CC4: tick 1, Kheyna says the literal line with the player's name (`hl:382-394`) within c+1 .. c+15 (item 3: tick 0 must advance); heard as "
                   "\"Kheyna Spinpistol says: <name>, you're early! What fortune! I believe I've finally tracked-\" at c+1.6 on the C++ (w2-20261115-134801, i2-20261115-140203) "
                   "and c+1.7 on the rows (i3-20261115-140030): tick 0 comes at about c+0.1 and her run is a fixed 1.5 s (`hl:376-379`)")]
    if not group:
        chk += [E("seen %d " % RIFT_E, "wire", after="c", before="s", mn=1, quote="CC4: tick 1 summons a Time Rift 81048 for 5 s: wire `seen 81048 ` in c .. k1+15 (the sheet's k1-1 .. k1+2)"),
                E("GO State: 1", "chat", after="go4", before="go4e", mn=1, quote="CC21: the crystal keeps its look (state 1) through the show (`hl:737-743`)"),
                E("seen %d " % CH_E, "wire", after="k1+3.5", within=4, mn=1, quote="CC5: tick 2, Chromie 91002 comes through the rift (26638): wire `seen 91002 ` in k1+4 .. k1+7 (widened by the mark's poll)"),
                E("hl say k401=ok", "lua", after="tx", before="txe", mn=1, quote="CC5: and she says -1780401 \"I've found you villain!\" in k1+4 .. k1+7 (k1+5.0 on both modes, w2-20261115-134801, i3-20261115-140030)"),
                E("seen %d " % DR_E, "wire", after="k1+8.5", within=4, mn=2, quote="CC6: tick 3, two Bronze Drakonids 91000: two wire `seen 91000 ` in k1+9 .. k1+12"),
                E("go+ %d" % FF_E, "wire", after="k1+8.5", within=4, mn=1, quote="CC6: and the force field 3000511 on Kheyna: wire `go+ 3000511` in the same window"),
                E("hl say k402=ok", "lua", after="tx", before="txe", mn=1, quote="CC7: tick 4, Kheyna says -1780402 in k1+11.5 .. k1+14.5 (k1+12.6 C++, k1+12.5 rows)"),
                E("seen %d " % AN_E, "wire", after="k1+18.5", within=4, mn=1, quote="CC8: tick 5, Antnormi 81265: wire `seen 81265 ` in k1+19 .. k1+22"),
                E("seen %d " % PORTAL_E, "wire", after="k1+18.5", within=4, mn=1, quote="CC8: and her portal 91001 in the same window"),
                E("go- %d" % FF_E, "wire", after="k1+23.5", within=4, mn=1, quote="CC9: tick 6, the force field goes: wire `go- 3000511` in k1+24 .. k1+27"),
                E("hl say k403=ok", "lua", after="tx", before="txe", mn=1, quote="CC10: tick 7, Chromie yells -1780403 in k1+25 .. k1+28 (k1+26.2 C++, k1+26.0 rows)"),
                E("hl say k404=ok", "lua", after="tx", before="txe", mn=1, quote="CC12: tick 9, Kheyna says -1780404 in k1+30.5 .. k1+33.5 (k1+32.2 C++, k1+32.0 rows)"),
                E("hl say k405=ok", "lua", after="tx", before="txe", mn=1, quote="CC13: tick 10, Chromie says -1780405 in k1+38 .. k1+41 (k1+39.8 C++, k1+39.5 rows)"),
                E("hl say k406=ok", "lua", after="tx", before="txe", mn=1, quote="CC14: tick 11, Kheyna says -1780406 in k1+43 .. k1+46 (k1+44.8 C++, k1+44.5 rows)"),
                E("hl say k66157=ok", "lua", after="tx", before="txe", mn=1, quote="CC14: and Chromie says 66157 in the same window (with -1780406: k1+44.8 C++, k1+44.5 rows)"),
                F("seen %d " % KH_E, "wire", after="s", before="se",
                  quote="CC19: a second click while the show runs starts nothing: no second wire `seen 81041 ` in k1+15 .. k1+20 (the count stays 1; the notification is recorded, D11 open)")]
    steps.append(Step("Show", "One clicks the crystal with the quest: Kheyna and the show run to tick 11 (%s)" % ("CC2, CC4" if group else "CC2, CC4-CC10, CC12-CC14, CC19, CC21"), acts, chk, timeout=240))

    # Fight
    prem = E("seen %d " % KH_E, "wire", after="c", within=3, mn=1, premise=True, quote="Kheyna came at the click (CC2); otherwise there is no show to judge")
    acts = [lua("trtBN = nil trtF = nil trtY = nil trtFb = nil trtAoeN = 0 trtDie = {} trtSwT = GetTime() + 5 return 'hl fight armed'", "the fight state starts afresh (no swing before the hold has walked in)")]
    acts += pick_unit(ANT, mx=16)
    # the hold walks One in from about 8 yd (0.5 s to start, 0.8 s of walk): a swing sent before it is refused for the range (w2-20261115-134801,
    # "swing refused: range" 1 s after the step's start), so the first swing waits 2.5 s from the hold's start
    acts += [A({"melee": True}, "One holds melee with Antnormi (turned to her, within reach); no follow"),
             lua("trtSwT = GetTime() return 'hl swing wait'", "the first swing comes 2.5 s after the hold has started, when it has walked One into reach"),
             until("if not trtT then return true end trtfg({'%s'}, nil, true) if trtSay['k66156'] then trtF = trtSay['k66156'] return true end return false" % ANT, every=0.5, mx=48, mk="f",
                   c="One fights Antnormi (a swing only within 9.9 yd, restarted while no blow has been read for 4 s); f = Kheyna's 66156 heard")]
    acts += lread("fa", "if not trtT then return 'hl say none' end return trtsayat('k66156', trtT, 0.5, 2.5)", "CC15: the monster-say record: 66156 within t11+0.5 .. t11+2.5")
    acts += [until("if not trtF then return true end trtfg({'%s'}, nil, true) if GetTime() - trtF >= 40 and not trtFb and not trtSay['k407'] then trtFb = true trtAoeN = (trtAoeN or 0) + 1 "
                   "SendChatMessage('.aoedamage 30000 15', 'SAY') end if trtSay['k407'] then trtY = trtSay['k407'] return true end return false" % ANT, every=0.5, mx=190, mk="y",
                   c="One fights on until her yell -1780407 at 90 % health; FALLBACK, named: `.aoedamage 30000 15` once at f+40 if she has not yelled (count recorded); y = the yell heard"),
             A({"melee": False}, "One lets go of Antnormi at y (she is never killed)")]
    acts += lread("fb", "if not (trtF and trtY) then return 'hl yell=none' end local d = trtY - trtF if d >= 0 and d <= 90 then return 'hl yell=ok dt=' .. string.format('%.1f', d) .. "
                        "' aoe=' .. tostring(trtAoeN or 0) end return 'hl yell=off dt=' .. string.format('%.1f', d)", "CC16: her yell within f .. f+90, the FALLBACK count")
    acts += lread("fc", "if not trtF then return 'hl blow=none' end if trtBN and trtBN - trtF >= -3 and trtBN - trtF <= 20 then return 'hl blow=ok dt=' .. string.format('%.1f', trtBN - trtF) end "
                        "return 'hl blow=none'", "CC15: One's first blow naming Antnormi within f .. f+20")
    # the reads come first and the hold last, so the step ends at e+3 (e = Chromie's -1780408 heard): tick 14 comes at y+2.2 on the C++ and y+1.1 on the rows;
    # her `gone 81265` at e+0.9 / e+1.0 and the new rift's `seen 81048` at e+0.0 fall inside this step (w2-20261115-134801, i3-20261115-140030), and the next
    # step starts at about e+3, before tick 15's teleports at e+5.4
    acts += [until("if not trtY then return true end local e = trtSay['k408'] if e and GetTime() - e >= 3 then return true end return GetTime() - trtY >= 15",
                   every=0.25, mx=80, c="One stands to Chromie's -1780408 + 3 s (at most y+15): her despawn and the new rift fall in this step"),
             mark("fe")]
    chk = [prem,
           E("hl say k66156=ok", "lua", after="fa", before="fae", mn=1, quote="CC15: tick 12, Kheyna says 66156 \"Focus on Antnormi!\" within t11+0.5 .. t11+2.5 (t11+1.0 on both modes)"),
           E("hl blow=ok", "lua", after="fc", before="fce", mn=1, quote="CC15: a blow of One's names Antnormi within f .. f+20 (AttackTarget restarted until one lands)"),
           E("hl yell=ok", "lua", after="fb", before="fbe", mn=1,
             quote="CC16: at 90 % her yell -1780407 comes within f .. f+90 (the FALLBACK blow `.aoedamage 30000 15` at f+40 once, counted)"),
           F("Antnormi dies.", "combat", after="f", before="fe", quote="CC16: she is never killed: no \"Antnormi dies.\" line from f to the step's end (she is despawned at 90 %; item 13 by design)"),
           E("gone %d " % AN_E, "wire", after="f", before="fe", mn=1,
             quote="CC16: Antnormi is despawned at 90 %, never killed: wire `gone 81265 ` from f to the step's end (y .. e+3; measured at e+0.9 on the C++, e+1.0 on the rows)")]
    if not group:
        chk.append(E("seen %d " % RIFT_E, "wire", after="f", before="fe", mn=1,
                     quote="CC17: a new rift 81048 for 60 s: wire `seen 81048 ` from f to the step's end (the sheet's e-1 .. e+2; measured at e+0.0 on both modes)"))
    steps.append(Step("Fight", "One fights Antnormi: Kheyna says 66156, she yells at 90 %% and leaves%s (CC15, CC16%s)" % ("" if group else ", the new rift opens", "" if group else ", CC17"), acts, chk, timeout=300))

    # Credit (and, alone, the walk out: tick 15 comes at about e+5, so its clauses hang on this step's own mark e)
    acts = [lua("trtE = nil return 'hl credit armed'", "no earlier clock is left"),
            until("if not trtY then return true end if trtSay['k408'] then trtE = trtSay['k408'] return true end return false", every=0.5, mx=30, mk="e",
                  c="CC17: tick 14, Chromie says -1780408; e = that moment (heard in the Fight step, so the mark falls at about e+3)")]
    acts += lread("cq", "return trtq('%s')" % esc(QT_CR), "CC17: the quest log's 80411 (complete once the credit is made)")
    acts += [SELF, w(0.25), mark("cs"), say(".quest status %d" % Q_CR, "FALLBACK, a GM read: CC17, the quest as the server holds it at about e+4.5"), w(2), mark("cse"), NO_TARGET]
    if group:
        # A gap, so a late reply to One's read cannot fall into Two's window.
        acts += [w(1.5)]
        acts += two_status("cw", "item 6: Two's 80411 at about e+8 (the credit goes to the group at reward distance)")
    acts += lread("c8", "if not (trtY and trtE) then return 'hl say none' end return trtsayat('k408', trtY, 0.5, 5)", "CC17: the monster-say record: -1780408 within y+0.5 .. y+5")
    if group:
        acts += [mark("ce")]
    else:
        acts += [until("if not trtE then return true end return GetTime() - trtE >= 25", every=0.5, mx=80, c="One stands to e+25: the walk out, the teleports and the despawns"), mark("ce")]
    chk = [prem,
           E("hl say k408=ok", "lua", after="c8", before="c8e", mn=1,
             quote="CC17: tick 14, Chromie says -1780408 in y+0.5 .. y+5: heard at y+2.2 on the C++ (w2-20261115-134801) and y+1.1 on the rows (i3-20261115-140030)"),
           E("hl q=complete", "lua", after="cq", before="cqe", mn=1, quote="CC17: the quest log's 80411 is complete (isComplete 1) by about e+3: the starter's credit of 60373 (`hl:669-675`)"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_CR, "chat", after="cs", before="cse", mn=1, quote="CC17: `.quest status 80411` says \"[COMPLETE] - Rewarded: No\" at about e+4.5")]
    if group:
        chk.append(E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_CR, "chat", after="cw", before="cwe", mn=1,
                     quote="item 6 (fixed in the module): the group is credited at reward distance: `.quest status 80411 Two` says \"[COMPLETE] - Rewarded: No\" at about e+8; a world on the old module goes red here"))
    else:
        chk += [E("gone %d " % CH_E, "wire", after="e", within=20, mn=1,
                  quote="CC18: tick 15, Chromie walks into the rift, teleports and vanishes (`hl:685-720`): wire `gone 91002 ` in e+3 .. e+23 (the mark falls at about e+3); "
                        "measured at e+7.95 on the C++ (w2-20261115-134801) and e+8.0 on the rows (i3-20261115-140030)"),
                E("gone %d " % KH_E, "wire", after="e", within=20, mn=1,
                  quote="CC18: and Kheyna vanishes: wire `gone 81041 ` in the same window (e+7.9 on both modes)"),
                E("spell %d by %d" % (TELEPORT, KH_E), "wire", after="e", within=20, mn=1,
                  quote="item 5 (fixed in the module): Kheyna teleports into the rift (the cast 26638 by 81041) before she vanishes, not despawned by the reset; measured at e+5.35 on the C++ "
                        "and e+5.45 on the rows, 2.5 s before her `gone`; a world on the old module goes red here"),
                E("spell %d by %d" % (TELEPORT, CH_E), "wire", after="e", within=20, mn=1,
                  quote="CC18: Chromie teleports into the rift (the cast 26638 by 91002): e+5.5 on the C++, e+5.55 on the rows (tick 15's race: both teleport, Kheyna first)")]
    steps.append(Step("Credit", "Chromie says -1780408 and 80411 is complete%s (CC17%s)" % (" for One and for Two" if group else "; Chromie and Kheyna walk into the rift, teleport and vanish",
                                                                                        ", item 6" if group else ", CC18, item 5"), acts, chk, timeout=200))

    if not group:
        # Again: the melee hold left One by Antnormi's spot, 13.6 yd from the crystal (w2-20261115-134801: the click read "-> OutOfRange"), so he walks back first
        acts = [walk(CRYSTAL_AT[0] + 2.0, CRYSTAL_AT[1], "One walks back to the crystal (2 yd from it): the fight left him 13.6 yd away, out of a click's range"),
                until("if not trtE then return true end return GetTime() - trtE >= 29", every=0.5, mx=60, c="One stands to e+29"), mark("r"),
                A({"click": {"object": CRYSTAL_G}}, "CC20: a click with 80411 complete, after the show (only the notification, `hl:788`)"), w(3)]
        acts += lread("nt3", "return 'hl notify req=' .. tostring(trtNt.req or 0) .. ' evt=' .. tostring(trtNt.evt or 0)", "CC20 / D11: a record, not judged: the notification as the client shows it (C++ only)")
        acts += gps_probe("rg")
        acts += [SELF, w(0.5), say(".quest remove %d" % Q_CR, "FALLBACK, cleanup, not judged: 80411 is removed, so a rerun starts clean"), w(2), NO_TARGET, w(0.5)]
        chk = [prem, F("seen %d " % KH_E, "wire", after="r", before="rge", quote="CC20: after the show a click with 80411 complete starts nothing (`hl:757-777`, `hl:788`): no wire `seen 81041 ` from r for 6 s; a `.gps` reply is inside the window")]
        steps.append(Step("Again", "One clicks the crystal after the show: nothing starts (CC20)", acts, chk, timeout=150))

    allsteps = finish(setup, steps)
    names = [s.name for s in allsteps[1:]]
    assert names == (["Take", "Show", "Fight", "Credit"] if group else ["Gate", "Take", "Show", "Fight", "Credit", "Again"]), names
    if group:
        add("hl-crystal-group", "An-Infinite-Hunt",
            "The Hinterlands: An Infinite Hunt -- One with Two grouped: the show, the fight and the credit for both (CC2, CC4, CC15-CC17, item 6)",
            allsteps, 170, SETUP_WHY + "; the companion staged on 80411", "n/a", "none: nothing hostile within 60 yd of the crystal; every hostile the card meets is a subject",
            {}, [
                "Lead faction: One (Alliance) with Two grouped (a bot, `.summon`, god mode, `.bot stay`, `.quest add 80411 Two`): 80411 is open to both and the helpers take faction 11 during the show; `party = [\"One\", \"Two\"]`, "
                "`group = true`, `companion = [{ name = \"Two\", role = \"dps\" }]` (lint: one own character, the rest are bots). Judges that the credit of 60373 goes to the group at reward distance: Two's 80411 reads "
                "\"[COMPLETE]\" beside One's (SHEET 8.2 item 6, `hl:669-675`). The module fix of item 6 is fixed in the module (fork/1181dev 816db4164, live on i1 / i2 / w2 from build 8290ced2; a world on the old module goes red there), so the last step's Two clause is judged on both modes; "
                "no `expect_fail` anywhere. The rest is hl-crystal's Show (to tick 11, CC2 and CC4 only), Fight and Credit. `[setup]`: `quests_rewarded = [80409, 80410]`, "
                "`quests_absent = [80411]`. No KNOWN FAILS: the rows of R1 (update 20261118080000) play the subject on i3 / w1, so every step is judged on both modes. About 3 min. RERUN: the crystal takes a new start "
                "after each show; both quests are removed by the [setup] / the Setup.",
            ], party=[LEAD, TWO], group_run=True)
    else:
        add("hl-crystal", "An-Infinite-Hunt",
            "The Hinterlands: An Infinite Hunt -- the gate, the take, the show, the fight with Antnormi, the credit, the walk out, the new start (CC1, CC2, CC4-CC10, CC12-CC21)",
            allsteps, 230, SETUP_WHY, "n/a", "none: nothing hostile within 60 yd of the crystal; every hostile the card meets is a subject",
            {}, [
                "Lead faction: One alone (Alliance): 80411 is open to both and from tick 6 the helpers wear faction 11, hostile to a Horde player; `party = [\"One\"]`, `group = false`. The run's world is named by the Gate step "
                "(CC1: \"GO State: 1\" on both modes; W3 has no read). Measures CC1, CC2, CC4-CC10, CC12-CC21 and, as a module fix, item 5 (SHEET 5: Setup, Gate, Take, Show, Fight, Credit, Again; the crystal "
                "3000510, Kheyna 81041, Chromie 91002, the drakonids 91000, Antnormi 81265, the quest 80411). `[setup]`: `quests_rewarded = [80409, 80410]`, `quests_absent = [80411]`; `.quest add 80411` in the Take step. "
                "FALLBACKs: the hop, god mode, `.quest add`, the reads, `.aoedamage 30000 15` once at f+40 if Antnormi has not yelled (count recorded), `.quest remove` at the end. The clicks and the fight are a player's, "
                "GM off. Every text is read from the monster-say record against its clock (k1 = Kheyna's literal line heard); no wait_for stands on a line of the show. The sheet's windows that hang on y "
                "and e (e = Chromie's -1780408 heard, y+2.2 on the C++ and y+1.1 on the rows): the Fight step reads first and holds last, to e+3, so CC16's `gone 81265` (e+0.9 / e+1.0), "
                "the die forbid and CC17's new rift (e+0.0) fall inside the Fight's window; the Credit step's mark e falls at about e+3, before tick 15's teleports (e+5.35 .. e+5.55 on "
                "both modes), so the walk out (CC18, item 5) is judged in the Credit step from its own mark, held to e+25 (w2-20261115-134801, i3-20261115-140030). The fight's melee "
                "hold leaves One about 13.6 yd from the crystal, so the Again step walks him back before its click. "
                "CC3 (tick 0), CC11 (27567) and CC26 (the race) are recorded in the wire. The notifications (CC1, CC19, CC20) are recorded by the client's UI error / system lines on C++ only (D11, open). No KNOWN FAILS: the rows of R1 (update 20261118080000) play the subject on i3 / w1, so every step is judged on both modes. The Credit step's "
                "Kheyna teleport clause (item 5) is fixed in the module (fork/1181dev 816db4164, live on i1 / i2 / w2 from build 8290ced2; a world on the old module goes red there); items 1 and 2 (crash paths) are not judged. About 4 min. RERUN: the crystal takes a new "
                "start after each show; 80411 is removed at the end. Not covered: CC22-CC25 (U / E rows).",
            ], party=[LEAD])


# ---------------------------------------------------------------------------------------------------------------------------------------- output
ROWS_UPDATES = ["rows:20261118080000"]
def render(c):
    L = []
    L.append("# GENERATED by test-cases/Hinterlands/hl_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Hinterlands/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the quest dialogs, the walks, the uses, the gossips, the fights, the loot and the turn-ins where the flow can be played; GM only for the setup "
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
        L.append('companion = [{ name = "Two", role = "dps" }]   # the bot of the party')
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "hl"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Hinterlands"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-hinterlands/",')
    L.append("]")
    L.append('dungeon = "Hinterlands"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-hinterlands/", "trt:crates/trt/"] + ROWS_UPDATES:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-hinterlands"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = %s" % ("true" if c.group_run else "false"))
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(c.party))
    L.append("group = %s" % ("true" if c.group_run else "false"))
    L.append("")
    L.append("[setup]")
    L.append("quests_rewarded = %s" % tv(c.setup_q[0]))
    L.append("quests_absent = %s" % tv(c.setup_q[1]))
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party=None, group_run=False):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.party = party or [LEAD]
        self.group_run = group_run
        self.trash, self.setup_why, self.trash_why, self.expect_fail, self.header = trash, setup_why, trash_why, expect_fail, header
        self.timeout = timeout_of(est)
        self.setup_q = SETUP_Q.get(cid, ([], []))


SETUP_Q = {
    "hl-rinji": ([], [Q_RJ]),
    "hl-rinji-lost": ([], [Q_RJ]),
    "hl-basket": ([], [Q_LB]),
    "hl-crystal": ([80409, 80410], [Q_CR]),
    "hl-crystal-group": ([80409, 80410], [Q_CR]),
}


def add(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party=None, group_run=False):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party, group_run))


def main():
    card_rinji()
    card_rinji_lost()
    card_basket()
    card_crystal(False)
    card_crystal(True)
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
