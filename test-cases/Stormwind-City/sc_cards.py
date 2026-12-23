import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Stormwind-City/sc_cards.py"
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










# ==== Stormwind City pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "sc_floor.tsv"), "test-cases/Stormwind-City/sc_cards.py", check=CHECK_ONLY)

ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_BARTLEBY = ("npc_bartlebyAI", ROWS_AI)
CLS_DASHEL = ("npc_dashel_stonefistAI", ROWS_AI)
CLS_KATRANA = ("npc_lady_katrana_prestor", ROWS_AI)  # no AI struct of her own: the class read is recorded, her mode is proven by the gossip
CLS_TYRION = ("npc_tyrionAI", ROWS_AI)
CLS_SPYBOT = ("npc_tyrion_spybotAI", ROWS_AI)
CLS_WOOD = ("npc_master_woodAI", ROWS_AI)

BAR, BAR_GUID = "Bartleby", 2555334
DASH, DASH_GUID = "Dashel Stonefist", 79741
THUG = "Old Town Thug"
KAT, KAT_GUID = "Lady Katrana Prestor", 10497
BOLVAR, BOLVAR_GUID = "Highlord Bolvar Fordragon", 10495
TYR, TYR_GUID = "Tyrion", 43667
SPY = "Tyrion's Spybot"
LESC = "Lord Gregor Lescovar"
MARZ = "Marzon the Silent Blade"
ELLING, ELLING_GUID = "Elling Trias", 79668
WOOD, WOOD_GUID = "Master Wood", 2556006
WOOD_AT = (-8706.6, 316.84, 103.11)
# 8 yd in front of Master Wood (his spawn row faces 5.90966): down his three steps (103.1 -> 101.0 over 4 yd) onto the flat street floor 101.02
# under the open sky (tools/vmapfloor, the column every yard of the line); the charge of MW5 then has a distance to cover
WOOD_OFF = (-8699.15, 313.92)
FB_WOOD_OFF = FLOOR.go(0, WOOD_OFF[0], WOOD_OFF[1], 101.02, "8 yd in front of Master Wood, on the street below his steps")
FB_FAR = FLOOR.go(0, -8583.88, 633.13, 96.34, "Roman's spawn point (creature 79816)")
# Tyrion's spawn (the base `creature` row 43667)
TYR_AT = (-8409.0, 450.79)
GUARD_NAME = "Stormwind Royal Guard"
GUARD_POSTS = ((-8394.09, 449.42), (-8388.84, 453.09))   # the spawns of 10523 and 10524, the two garden guards
# The Spybot's path from Tyrion's spot to the library, its points 3-16 as the wire gives them (i2-20261116-061235: every `move 8856` is a straight
# 2-point leg), and the stand at point 16, 23 yd from point 18 and 26 yd from Lescovar's spawn. Point 18's lines (3762, Lescovar's 3784, 3791) are
# says, heard only within `ListenRange.Say` (40 yd, `mangosd.conf.dist.in:995`); Tyrion's spot is 93 yd from point 18, so One there never hears them
# (no run had them in WoWChatLog.txt). One walks the Spybot's own legs to the library after 3782 and back to Tyrion's spot after 3791, ahead of
# Lescovar (his 322 comes at his point 13, 19 yd from Tyrion's spot, about 50 s after 3791; the meeting is 16 yd from it).
SPY_LEGS = [(-8409.5, 462.7), (-8402.4, 461.6), (-8397.5, 457.3), (-8392.8, 452.4), (-8390.3, 449.2), (-8388.5, 447.3), (-8386.4, 444.9),
            (-8380.5, 437.1), (-8370.4, 424.6), (-8362.8, 415.4), (-8359.9, 410.9), (-8361.8, 402.9), (-8364.3, 395.3), (-8356.7, 385.2)]
# the lost card's far spot: Roman (base `creature` row 79816, a standing citizen) at (-8583.88, 633.13): 253 yd from Tyrion's spot and at least 242 yd
# from every point the Spybot reaches in its first 30 s (points 1-8), so beyond the escort's 200 yd; yet at most 195 yd from them along either axis.
# The server updates a creature only in the cells within the grid activation distance of a player, a square (`Map::UpdateCellsAroundObject`,
# `Cell::CalculateCellArea`), and that distance is `Visibility.Distance.Continents` (250 on the lab worlds): from a spot farther out along an axis the
# Spybot's cell is not updated, it stands frozen and its lost check never runs (the builder's Master Wood place, 298 yd west, and Elling Trias, 445 yd).
FAR, FAR_GUID = "Roman", 79816
Q_BA, Q_BA2, Q_DS, Q_KP, Q_TY = 1640, 1665, 1447, 4185, 434
QT_BA, QT_DS, QT_KP, QT_TY = "Beat Bartleby", "The Missing Diplomat", "The True Masters", "The Attack!"


TXT = {  # the monster-say record: pattern (plain find; a leading = is an exact match) per broadcast text (benilla's text, unverified)
    "322": "time for my meditation", "323": "What news from Westfall", "324": "VanCleef sends word", "325": "I will return then", "326": "meddler Shaw",
    "1402": "You're pushing it", "1403": "go medieval on you", "1404": "beat some manners",
    "1712": "Okay, okay! Enough fighting", "1713": "It's okay, boys", "1715": "Yeah, okay, boss", "1716": "All right, boss", "1961": "Now you're gonna get it good",
    "3690": "Yes, sir!", "3721": "waits for the guards to be out of sight", "3761": "Wait here", "3762": "your guest has arrived",
    "3781": "Good day to you both", "3782": "The Light be with you both", "3783": "He awaits you in the library", "3784": "I will leave you to the library",
    "3791": "use the time wisely", "3934": "How dare you", "3936": "The Defias shall succeed", "4593": "By your command", "4613": "KILL THEM",
}




def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\\'")) for k, v in TXT.items()) + " } "


AOE = ".aoedamage 2000 8"
LUA_EP = (
    _pat() + "trtSay = {} trtCnt = {} trtDie = {} trtDieN = 0 trtEscOff = nil trtCvOff = nil trtSpecOff = nil "
    # the record: monster says, yells and emotes (the time of the first hearing and the count per text), the `.gps` parse, the "X dies." lines of hostile
    # and friendly units, the blows of One's
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    # the replies of `.npc info` and `.npc aiinfo`, by their first field: a read waits on these, never on a `wait_for` that stops the run when no unit is selected
    "if string.find(tostring(arg1), 'npcFlags: ', 1, true) then trtNi = GetTime() local _, _, nf = string.find(tostring(arg1), 'npcFlags: (%d+)') trtNF = tonumber(nf) end if string.find(tostring(arg1), 'AIName: ', 1, true) then trtAi = GetTime() end "
    # the unit flags of `.npc info` ("Unit Flags: %u.", mangos_string 542): DS3's PvP bit (0x1000) is read from them
    "local _, _, uf = string.find(tostring(arg1), 'Unit Flags: (%d+)') if uf then trtUF = tonumber(uf) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(tostring(arg1), '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDieN = trtDieN + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then trtHL = GetTime() "
    "else for k, p in pairs(trtPat) do local m = false if string.sub(p, 1, 1) == '=' then m = (tostring(arg1) == string.sub(p, 2)) "
    "else m = string.find(tostring(arg1), p, 1, true) end if m then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() end end end end end) end "
    "trtSay = {} trtCnt = {} trtDie = {} trtDieN = 0 trtEscOff = nil trtCvOff = nil trtSpecOff = nil return 'sc watch' end "
    "function trtyes(k) return 'sc said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') end "
    # the first hearings of the lines in the order given: ok, or the first that is missing or came before its predecessor
    "function trtorder(l) local p = 0 for _, k in ipairs(l) do local t = trtSay[k] if not t then return 'sc order=missing ' .. k end "
    "if t < p then return 'sc order=off ' .. k end p = t end return 'sc order=ok' end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'sc q=complete' elseif d == -1 then return 'sc q=failed' end return 'sc q=open' end end return 'sc q=absent' end "
    # the objectives of the quest by its title: 'sc obj done=<n> of <m>' and the objective texts (a record, tolerant substrings are judged)
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local n = GetNumQuestLeaderBoards() local d = 0 local s = '' for j = 1, n do local tx, ty, dn = GetQuestLogLeaderBoard(j) if dn then d = d + 1 end "
    "s = s .. ' [' .. tostring(tx) .. ']' end return 'sc obj done=' .. d .. ' of ' .. n .. s end end return 'sc obj none' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'sc unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'sc unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'sc unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'sc dlg=' .. tostring(t) end "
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
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'sc use=' .. id end end end return 'sc use=none' end "
    # an open gossip frame: the options and the page text (its first 200 and last 200 characters), benilla's frames, unverified
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'sc ' .. tag .. ' closed' end "
    "local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return 'sc ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' ... ' .. string.sub(t, -200) end "
    # the follow tick: the unit by name selected, followed; true within `r` yd by the client's own range (2 = 11.1, 3 = 9.9 yd)
    "function trtfd(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    # the click's reach: the client's service range is 5.56 yd, closer than any CheckInteractDistance range, so One follows on for `n` ticks inside 9.9 yd
    "function trtnear(n, nm) if trtfd(nm, 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    # one tick of a fight: a living enemy within 28 yd (by the full names when `nm` is a list) selected, the swing started only within 9.9 yd and again while no
    # blow of One's has been read for 4 s, at most once in 2.5 s; the lab's FALLBACK blow (`.aoedamage 100000 30`, One's valid targets only: the
    # Darrowshire allies are friendly) `aoe` seconds into the fight, at most once in 5 s, counted in trtAoeN
    "function trtfg(nm, aoe) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return true end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end else TargetNearestEnemy() end "
    "if not ok() then ClearTarget() return false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end "
    "if CheckInteractDistance('target', 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    # one tick of the guard on a friendly unit `n` (no swing: a foe still running in is beyond reach): the unit selected by name and followed; while it is in
    # combat and near, the FALLBACK blow (`.aoedamage 100000 30`) `aoe` seconds into its fight (not at all with aoe nil), at most once in `aoe` s, counted
    # in trtAoeN; true when it is dead
    "function trtgd(n, aoe) if UnitName('target') ~= n then TargetByName(n, true) return false end if UnitHealth('target') <= 0 then return true end "
    "if not CheckInteractDistance('target', 2) then FollowUnit('target') return false end "
    "if UnitAffectingCombat('target') then FollowUnit('target') if not trtGd0 then trtGd0 = GetTime() end "
    "if aoe and GetTime() - trtGd0 >= aoe and GetTime() - (trtAoe or 0) >= aoe then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end return false end trtGd0 = nil return false end "
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 return 'sc helpers'")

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
            lua("if not (trtGX and trtGY and trtGZ) then return 'sc %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'sc %s ok ' .. t end return 'sc %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("sc %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>]" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def aiinfo_read(what, tag="ai"):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation. The reply is waited for by an `until`
    (at most 20 s), never a `wait_for`: on a world where the unit never came nothing is selected, and a missed `wait_for` stops the run."""
    return [lua("trtAi = nil return 'sc ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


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
            lua("if not (trtGX and trtGY) then trtD = nil return 'sc %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'sc %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), "the distance to the walk's end"), w(1),
            lua("if not trtD or trtD > %d then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "return 'sc %s=fallback' end return 'sc %s=walked'" % (near, fb, tag, tag), "FALLBACK: %s" % why), w(4)]


def legs(*legs_):
    """A walk by straight legs, each (point, why) (a walk_to is one straight line; the runner stops it at a wall)."""
    return [A({"walk_to": list(pt)}, why) for pt, why in legs_]


def fight_acts(name, key, first_mk, kill_mk, aoe, who):
    """Walk in with the melee hold, swing from reach until a blow of the lead's has been read (mark `first_mk`), then fight on to the kill."""
    n = esc(name)
    return [lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtKd0 = trtDie['%s'] or 0 return 'sc fight armed'" % n,
                "the fight counts start afresh; the deaths of this name are counted from here (trtDie runs over the whole card)"),
            A({"melee": True}, "One holds melee with the selected %s as a player does: turned to it and within reach" % name),
            until("trtfg({'%s'}, %d) return trtHL ~= nil and trtHL >= trtF0" % (n, aoe), every=0.5, mx=120, mk=first_mk, face=True,
                  c="%s: the swing starts only within 9.9 yd and again while no blow has been read for 4 s; the mark is the first blow of One's in the combat log" % who),
            until("trtfg({'%s'}, %d) return (trtDie['%s'] or 0) > trtKd0" % (n, aoe, n), every=0.25, mx=int((aoe + 120) / 0.25), mk=kill_mk, face=True,
                  c="One fights it down (FALLBACK `%s` after %d s, count recorded) until the combat log's \"%s dies.\"" % (AOE, aoe, name)),
            A({"melee": False}, "the melee hold ends"), w(1)] + lread("fr_" + key, "return 'sc fight %s aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDie['%s'] or 0)" % (key, n),
                                                                  "a record, not judged: the FALLBACK blows, the swings and the deaths of the fight")




# The second block of Lua helpers: what the Desolace cards add to the first (a plain-substring quest title, the swing tick with a nearest-enemy fallback,
# the follow-and-defend tick, the quest abandon, the loot).
LUA_DE = (
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti and string.find(ti, t, 1, true) then if d == 1 then return 'sc q=complete' elseif d == -1 then return 'sc q=failed' end return 'sc q=open' end end return 'sc q=absent' end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti and string.find(ti, t, 1, true) then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'sc abandon=sent' end end return 'sc abandon=none' end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'sc loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'sc loot=' .. n end "
    # the same swing tick as trtfg, with the nearest enemy as a second pick: a corpse of the same name is not picked again
    "function trtfg(nm, aoe) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return true end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end end "
    "if not ok() then TargetNearestEnemy() end if not ok() then ClearTarget() return false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end "
    "if CheckInteractDistance('target', 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    # one tick of an escort's follow with a defence: a living foe of the list within 28 yd is fought by trtfg; else the escort `e` is selected and followed
    "function trtfw(e, nm, aoe) for _, n in ipairs(nm) do TargetByName(n, true) if UnitExists('target') and UnitName('target') == n and UnitCanAttack('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4) then trtfg(nm, aoe) return false end end "
    "trtFg0 = nil TargetByName(e, true) if UnitName('target') == e then FollowUnit('target') end return false end "
    # the sum of the dies-lines of the names in the list
    "function trtds(nm) local s = 0 for _, n in ipairs(nm) do s = s + (trtDie[n] or 0) end return s end "
    "return 'sc helpers2'")


def lua_chunks():
    return [lua(LUA_EP, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the fight tick"),
            lua(LUA_DE, "the card's second block of Lua helpers: the plain-substring quest title, the follow-and-defend tick, the loot"),
            lua("return trtwatch()", "the monster-say record, the death record and the `.gps` parse are armed")]


def npcinfo(tag, c="FALLBACK, a GM read: the selected unit's npc flags and faction"):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for` (a rows world may have no such unit)."""
    return [lua("trtNi = nil trtUF = nil return 'sc ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def gps_read(tag, name, why):
    """The `.gps` of the selected unit: its place in trtGX / trtGY (the player selects it first, the reply is waited for)."""
    return [pick(name, every=0.5, mx=16), w(0.5), lua("trtGX = nil trtGY = nil trtGZ = nil return 'sc gps armed'"), mark(tag), say(".gps", why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5)]


def gps_dist(tag, x, y, lo=None, hi=None, what="the distance"):
    cond = " and ".join(c for c in (("trtD > %g" % lo) if lo is not None else None, ("trtD <= %g" % hi) if hi is not None else None) if c) or "true"
    return [lua("if not (trtGX and trtGY) then return 'sc %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if %s then return 'sc %s ok d=' .. string.format('%%.1f', trtD) end return 'sc %s off d=' .. string.format('%%.1f', trtD)" % (tag, x, y, cond, tag, tag), what),
            w(1), mark(tag + "e")]


def moved_read(tag, name, x, y, lo=2, hi=None, what=None):
    return gps_read(tag, name, "FALLBACK, a GM read: the place of %s" % name) + gps_dist(tag, x, y, lo, hi, what or "the distance of %s from the given point" % name)


def moved_premise(tag, name, x, y, lo=2, quote=None):
    """The premise of a step that follows an escort: it left its spawn (a world with no escort script leaves it standing, and the step cannot be judged)."""
    return moved_read(tag, name, x, y, lo), E("sc %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
                                               quote=quote or "%s has left its spawn by more than %d yd (the escort runs); otherwise no escort started and the step cannot be judged" % (name, lo))


def dialog_open(tag, name, guid):
    """The click on a quest giver: its gossip page recorded (a substring is read, never the whole text)."""
    return pick_unit(name) + [click(guid, "the click on %s opens its dialog" % name), w(1)] + lread("g_" + tag, "return trtgossip('%s')" % tag, "a record, not judged: the gossip page's options and text", wait=0.5)


def accept_act(qt, mk, what):
    return until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % qt, every=1, mx=10, mk=mk,
                 c="the lead presses Accept on %s" % what)


def turnin_acts(qt, what, mk="tin"):
    return [until("local r = trtturnin('%s') return r == 'reward'" % qt, every=1, mx=15, mk=mk, c="the lead completes and takes the reward of %s" % what), w(2)]


def hop(guid, why, kind="creature"):
    return [say(".gm on", "FALLBACK: the hop"), w(1), say(".go %s %d" % (kind, guid), why), w(8)]


def shot(mk, text):
    return [lua("CameraZoomOut(10) return 'zoom'", "out again right before the shot"), w(0.5), mark(mk), A({"shot": mk}, text)]


def clear_acts(tag, what, radius_note):
    """A named `.aoedamage` with its count of deaths recorded (the FALLBACK is a GM clear of the trash)."""
    return [lua("trtDieN0 = trtDieN return 'sc clear armed'"), say(AOE, "FALLBACK, the trash: %s (the lead's valid attack targets only: %s)" % (what, radius_note)), w(2)] + barrier(tag) + \
        [lua("return 'sc %s dies=' .. tostring(trtDieN - trtDieN0)" % tag, "a record, not judged: the clear's count of dies-lines"), w(1)]


def status_check(tag, qid, state, who):
    return E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is %s on the server (`.quest status`, `Commands.cpp:4276`); otherwise cannot judge" % (who, state.lower()))


def follow_until(esc_name, expr, every=0.5, mx=240, mk=None, c=None):
    """The lead follows an escort until `expr` (a Lua expression) is true."""
    return until("trtfd('%s', 2) return (%s) or trtEscOff == true" % (esc(esc_name), expr), every=every, mx=mx, mk=mk,
                 c=(c or "the lead follows %s (FollowUnit) until the mark's condition" % esc_name) + "; an escort that never started (trtEscOff) ends it at once")


def moving_read(tag, name, why):
    """Two `.gps` reads 8 s apart: the unit moved on (more than 3 yd)."""
    return gps_read(tag + "a", name, why) + [lua("trtX1 = trtGX trtY1 = trtGY return 'sc %sa read'" % tag), w(8)] + gps_read(tag, name, why) + [
        lua("if not (trtGX and trtX1) then return 'sc %s noread' end local d = math.sqrt((trtGX - trtX1) ^ 2 + (trtGY - trtY1) ^ 2) "
            "if d > 3 then return 'sc %s moving d=' .. string.format('%%.1f', d) end return 'sc %s still d=' .. string.format('%%.1f', d)" % (tag, tag, tag), "the unit's two places, 8 s apart"),
        w(1), mark(tag + "e")]


def start_acts():
    return [mark("s0"), say(".gm on"), w(1)] + lua_chunks() + [say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]

# The third block of Lua helpers: what the Stormwind cards add (a click on a gossip option by its text, the closing of a dialog, the offered quests, the swing
# tick with a command of its own as the fallback, the clearing of the say record).
LUA_SC = (
    # the gossip option whose text holds `t` (a plain substring) is chosen
    "function trtopt(t) if not (GossipFrame and GossipFrame:IsVisible()) then return 'sc opt=closed' end local o = { GetGossipOptions() } local i = 1 "
    "while i <= table.getn(o) do if string.find(tostring(o[i]), t, 1, true) then SelectGossipOption((i + 1) / 2) return 'sc opt=sent' end i = i + 2 end return 'sc opt=none' end "
    # every dialog closed (the gossip window and the quest window)
    "function trtclose() local r = 'sc close=none' if GossipFrame and GossipFrame:IsVisible() then CloseGossip() r = 'sc close=gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then CloseQuest() r = 'sc close=quest' end return r end "
    # whether a quest whose title holds `t` is OFFERED (an available quest of the open window, or the offer's own panel), not merely in the log
    "function trtavail(t) if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then "
    "return 'sc avail=' .. (string.find(tostring(GetTitleText()), t, 1, true) and 'yes' or 'no') end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumAvailableQuests() do "
    "if string.find(tostring(GetAvailableTitle(i)), t, 1, true) then return 'sc avail=yes' end end return 'sc avail=no' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then return 'sc avail=yes' end end return 'sc avail=no' end return 'sc avail=closed' end "
    # the first hearings of some lines forgotten (a second round of a card hears the lines afresh)
    "function trtclr(l) for _, k in ipairs(l) do trtSay[k] = nil trtCnt[k] = nil end return 'sc cleared' end "
    # the swing tick of Desolace with the lab's own command as the fallback blow: `trtCmd` (a single-target `.damage`), else the area blow
    # a named foe is taken when the client lets One attack it (UnitCanAttack), as a player attacks a yellow unit; only the nearest-enemy fallback
    # asks for a hostile one: Dashel fights on the neutral 189 (`sc:441`) and is no UnitIsEnemy of One's (w2-20261116-033258: swings=0)
    "function trtfg(nm, aoe) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return UnitIsEnemy('player', 'target') end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end end "
    "if not ok() then TargetNearestEnemy() end if not ok() then ClearTarget() return false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage(trtCmd or '" + AOE + "', 'SAY') end "
    "if CheckInteractDistance('target', 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    "trtScOff = nil trtDsOff = nil trtCmd = nil return 'sc helpers3'")


def lua_chunks():
    return [lua(LUA_EP, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the fight tick"),
            lua(LUA_DE, "the card's second block of Lua helpers: the plain-substring quest title, the abandon, the follow tick"),
            lua(LUA_SC, "the card's third block of Lua helpers: the gossip option, the closed dialogs, the offered quests, the fight tick with its own fallback command"),
            lua("return trtwatch()", "the monster-say record, the death record and the `.gps` parse are armed")]


def esc_until(expr, every=0.5, mx=40, mk=None, c=None, face=False, off="trtScOff"):
    """An `until` that ends at once on a world where the subject's script never started (the flag `off`): its later waits do not run to their maximum."""
    return until("return (%s) or %s == true" % (expr, off), every=every, mx=mx, mk=mk, c=(c or "the wait") + "; a script that never started (%s) ends it at once" % off, face=face)


def clock_after(key, secs):
    return "trtSay['%s'] ~= nil and GetTime() - trtSay['%s'] >= %g" % (key, key, secs)


def sc_setup(text, hop_guid, hop_note, subject, cls, who, rows_note, pre_checks=None, probe=False):
    """The Setup of every card: the hop to the subject (no game_tele names the place), god mode, the premises, the AI class (W2), GM off and 2 s."""
    acts = start_acts()
    acts += [say(".go creature %d" % hop_guid, hop_note), w(8)]
    acts += pick_unit(subject) + lread("v0", "return trtunit('%s')" % esc(subject), "%s: alive, within 11 yd of the lead" % subject)
    chk = [E("sc unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="%s is alive and selected after the hop (within 11 yd of the lead is recorded); otherwise an earlier run left it dead or the hop missed, and the card cannot be judged" % subject)]
    return acts, chk


def finish_setup(acts, chk, name, text, probe_forbid=None):
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2)]
    if probe_forbid:
        acts += gps_probe("gp")
    acts += [mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step(name, text, acts, chk, control=True)


def started_read(tag="st"):
    return lread(tag, "return 'sc started=' .. ((trtSay['4593'] ~= nil) and 'yes' or 'no')", "whether the Spybot's escort started (its line 4593 was heard at the accept)", wait=0.5)


def started_premise(tag="st"):
    return E("sc started=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="TY3: the Spybot's escort started (its line 4593 \"By your command!\" was heard at the accept); otherwise no escort runs on this world and the step cannot be judged")


def set_escort_flag():
    return [until("return trtSay['4593'] ~= nil", every=0.25, mx=12,
                  c="the Spybot's 4593 has been heard, at most 3 s (TY3's window acc .. acc+3): the line comes a moment after the accept, so the flag is set only after that window"),
            lua("trtScOff = (trtSay['4593'] == nil) return 'sc esc=' .. (trtScOff and 'off' or 'on')",
                "no \"By your command!\" at the accept: the escort never started (a world with neither the module nor the rows), so the later waits of the card end at once (their premises stay cannot-judge)"), w(0.5)]


def blows(name):
    return [name + " hits you", [name + " crits you", name + " misses you"]]


def close_dialog():
    return [lua("return trtclose()", "the dialog is closed"), w(0.5)]


def turnin_step(name, text, qid, qtitle, giver, guid, tag, nxt, nxt_text, row, hop_note=None, timeout=150):
    """The turn-in at the ender: the quest complete before it, rewarded and out of the log after it, the next quest of the chain offered."""
    acts = status_read("qp", qid, "%d before the turn-in: complete and not yet rewarded" % qid)
    if hop_note:
        acts += hop(guid, hop_note) + list(GM_OFF) + [w(2)]
    acts += dialog_open(tag, giver, guid)
    acts += turnin_acts(qtitle, "%d \"%s\"" % (qid, qtitle))
    acts += lread("tq", "return trtq('%s')" % qtitle.replace("!", ""), "%d after the turn-in: out of the log" % qid, wait=0.5)
    acts += status_read("qr", qid, "%d after the turn-in: the server's own state")
    acts += close_dialog() + pick_unit(giver) + [click(guid, "the click on %s opens its dialog again: the next quest of the chain is offered" % giver), w(1.5)]
    acts += lread("av", "return trtavail('%s')" % nxt, "the next quest of the chain in the offered list", wait=0.5)
    acts += close_dialog()
    chk = [status_check("qp", qid, "COMPLETE", str(qid)),
           E("sc q=absent", "lua", after="tq", before="tqe", mn=1, quote="%s: the turn-in at %s took %d out of the log" % (row[0], giver, qid)),
           E("Rewarded: Yes", "chat", after="qr", before="qre", mn=1, quote="%s: `.quest status %d` reads \"Rewarded: Yes\" after the turn-in" % (row[0], qid)),
           E("sc avail=yes", "lua", after="av", before="ave", mn=1, quote="%s: %s is offered next (%s)" % (row[1], nxt_text, row[2]))]
    return Step(name, text, acts, chk, timeout=timeout)


# ==== sc-bartleby
def bartleby_setup():
    acts, chk = sc_setup("", BAR_GUID, "FALLBACK, setup: the hop to Bartleby (no game_tele names the place; the subject is the NPC, not the walk to it)", BAR, CLS_BARTLEBY, BAR, "")
    acts += npcinfo("ni0", "FALLBACK, a GM read: Bartleby's faction before the accept")
    chk.append(E("Faction: 12.", "chat", after="ni0", before="ni0e", mn=1, premise=True,
                 quote="BA1: Bartleby stands on faction 12 before the accept; otherwise an earlier run left him in the fight and the card cannot be judged"))
    acts += aiinfo_read("Bartleby (the world proof)")
    chk += aiinfo_checks(CLS_BARTLEBY, "Bartleby", "CreatureEventAI, the ai_name of the rows package 20261118300000")
    return finish_setup(acts, chk, "Setup", "Setup: One stands by Bartleby with 1639 done, his AI class read (W2)")


def bartleby_accept():
    acts = dialog_open("ba", BAR, BAR_GUID)
    acts += [accept_act(QT_BA, "acc", "1640 \"%s\"" % QT_BA)]
    # the server applies the accept a moment after the client presses it: w2-20261116-033005 read `Faction: 12.` at 03:31:03.221 and Bartleby's
    # first blow (his AttackStart, the same call as the faction, `sc:93-96`) came at 03:31:03.232; the read waits for the fight the accept starts
    acts += [until("return UnitAffectingCombat('player') == 1 or UnitAffectingCombat('player') == true", every=0.25, mx=8,
                   c="One is in the fight the accept starts (Bartleby's AttackStart comes with his faction), at most 2 s")]
    acts += npcinfo("ni", "FALLBACK, a GM read (BA1): Bartleby's faction at the accept")
    acts += [hold_until("trtAcc", 7, mx_extra=6, c="acc+7")]
    acts += [lua("trtBaOff = not UnitAffectingCombat('player') return 'sc ba=' .. (trtBaOff and 'off' or 'on')",
                 "One out of combat at acc+7: the accept started no fight (a world with neither the module nor the rows), so the Fight step's waits end at once"), w(0.5)]
    b = blows("Bartleby")
    chk = [E("Faction: 168.", "chat", after="acc", within=3, mn=1,
             quote="BA1: the accept makes Bartleby hostile: `.npc info` reads \"Faction: 168.\" in acc .. acc+3 (`sc:88-99`); rows: the same (the rows package 20261118300000, D1)"),
           E(b[0], "combat", any_=b[1], after="acc", within=6, mn=1,
             quote="BA1: and he attacks One: a blow of his in the combat log in acc .. acc+6 (the speaker string and the verb are unverified until a first run)")]
    return Step("Accept", "Accept: One takes 1640 from Bartleby: he turns hostile (faction 168) and attacks (BA1)", acts, chk, timeout=120)


def bartleby_fight():
    acts = fight2(BAR, "ba", "f", "fk", None, "One", stop="string.find(trtq('%s'), 'complete', 1, true) ~= nil" % QT_BA, mx2=40, off="trtBaOff")
    acts += gps_probe("gp")
    acts += lread("fd", "return 'sc bdies=' .. tostring(trtDie['Bartleby'] or 0)", "the \"Bartleby dies.\" lines of the card so far", wait=0.5)
    acts += status_read("q1", Q_BA, "1640 after the fight: the server's own state")
    chk = [E("sc bdies=0", "lua", after="fd", before="fde", mn=1,
             quote="BA3: he never dies: no \"Bartleby dies.\" line in the combat log over the fight (a lethal blow or one under 15 percent does no damage, `sc:71-85`); "
                   "counted by the record of the \"X dies.\" lines, a `.gps` reply inside the window; rows: the same (D2)"),
           E("Quest ID: 1640 - [COMPLETE]", "chat", after="q1", before="q1e", mn=1,
             quote="BA4: that last blow from a player gives the quest's event: `.quest status 1640` reads \"[COMPLETE]\" (`sc:76-80`, `Player.cpp:15969`); rows: the same (D1)")]
    return Step("Fight", "Fight: One fights Bartleby until the quest completes: he does not die (BA3, BA4)", acts, chk, timeout=240)


def bartleby_end():
    acts = status_read("qe", Q_BA, "1640 before the end read: the server's own state")
    acts += pick_unit(BAR) + lread("ed", "return 'sc dead=' .. ((UnitIsDead('target') and 'yes') or 'no')", "Bartleby alive after the fight", wait=0.5)
    acts += npcinfo("nf", "FALLBACK, a GM read (BA5): Bartleby's faction after the evade")
    acts += [click(BAR_GUID, "the click on Bartleby opens his dialog: he is a quest giver again"), w(1.5)] + lread("dl", "return trtdlg()", "the dialog's quest title", wait=0.5)
    acts += close_dialog()
    chk = [status_check("qe", Q_BA, "COMPLETE", "1640"),
           E("sc dead=no", "lua", after="ed", before="ede", mn=1, quote="BA3: Bartleby stands alive after the fight (`UnitIsDead` is nil)"),
           E("Faction: 12.", "chat", after="nf", before="nfe", mn=1, quote="BA5: after the evade his faction is 12 again (`sc:82-84`, `Reset`); rows: the same (D1)"),
           E("sc dlg=Beat Bartleby", "lua", after="dl", before="dle", mn=1, quote="BA5: his quest dialog opens again (the complete quest's panel): the quest giver flag is back")]
    return Step("End", "End: after the evade Bartleby is alive, on faction 12, and his dialog opens (BA3, BA5)", acts, chk, timeout=120)


def card_bartleby():
    steps = finish(bartleby_setup(), [bartleby_accept(), bartleby_fight(), bartleby_end(),
                                      turnin_step("Turn-in", "Turn-in: One hands in 1640 at Bartleby: 1665 is offered next (BA8)", Q_BA, QT_BA, BAR, BAR_GUID, "bt", "Mug", "1665 \"Bartleby's Mug\"",
                                                  ("BA8", "BA8", "`w0507:2356`, `rel:1885`"))])
    add("sc-bartleby", "Beat-Bartleby", "Stormwind City: One takes 1640 from Bartleby, fights him (he never dies), and hands it in (BA1, BA3, BA4, BA5, BA8)",
        steps, 90, SETUP_WHY, {}, [
            "Lead faction: One (Alliance): 1640 is Alliance only, Bartleby a Stormwind citizen; the 1638 chain is a Warrior class chain (`RequiredClasses` 1 on 1638, 1639, 1640 and 1665) and One is the Human Warrior. Measures W2, BA1, BA3, BA4, BA5, BA8 (SHEET 5: Setup; Accept; Fight; End; Turn-in). "
            "The Fight step swings at him from reach until the quest log's 1640 is complete (the lethal blow does no damage and the event credits), and counts \"Bartleby dies.\" over it; "
            "when the accept started no fight (One out of combat at acc+7) its waits end at once. "
            "ROWS: the rows package 20261118300000 writes Bartleby's script (D1, D2), so every step is judged on both modes. "
            "Item 5 (a pet's last blow leaves 1640 stuck) is not played: One has no pet; BA6 is named here only. "
            "The kill, the evade and the quest event are the module's; the quest chain is 1638, 1639 before and 1665 after (BA9, BA8)."], [1638, 1639], [Q_BA, Q_BA2])


# ==== sc-dashel
def dashel_setup():
    acts, chk = sc_setup("", DASH_GUID, "FALLBACK, setup: the hop to Dashel Stonefist (no game_tele names the place; the subject is the NPC, not the walk to it)", DASH, CLS_DASHEL, DASH, "")
    acts += npcinfo("ni0", "FALLBACK, a GM read: Dashel's faction before the accept")
    chk.append(E("Faction: 122.", "chat", after="ni0", before="ni0e", mn=1, premise=True,
                 quote="DS2: Dashel stands on faction 122 before the accept; otherwise an earlier run left him in the fight and the card cannot be judged"))
    acts += aiinfo_read("Dashel Stonefist (the world proof)")
    chk += aiinfo_checks(CLS_DASHEL, "Dashel Stonefist", "CreatureEventAI, the ai_name of the rows package 20261118300000")
    chk.append(F("seen 4969", "wire", after="s0", before="su", premise=True,
                 quote="DS4: no Old Town Thug is seen over the Setup (the hop starts no fight); otherwise an earlier run's thugs are still there and the card cannot be judged; a `.gps` reply is inside the window"))
    return finish_setup(acts, chk, "Setup", "Setup: One stands by Dashel Stonefist with 1246 done, his AI class read (W2)", probe_forbid=True)


def dashel_flag(tag):
    return lread(tag, "return 'sc fight=' .. (trtDsOff and 'no' or 'yes')", "whether the first accept started the fight (the line 1961 was heard)", wait=0.5)


def dashel_flag_premise(tag):
    return E("sc fight=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="DS1: the first accept started Dashel's fight (his line 1961 was heard); otherwise no script runs on this world and the step cannot be judged")


def dashel_accept(n):
    a, ni = "a%d" % n, "ni%d" % n
    acts = []
    if n == 2:
        acts += dashel_flag("pf2")
        acts += [lua("return trtclr({ '1961', '1712', '1713', '1715', '1716' })", "the second round hears the lines afresh")]
        # the first round's fight leaves One where the fight ended, not at Dashel's home (i2-20261116-070024: the click aborted `out of range:
        # .go creature 79741 first`); the hop to his spawn row brings One back to him
        acts += hop(DASH_GUID, "FALLBACK: the hop back to Dashel's spawn after the first round's fight (the walk is not the subject)") + list(GM_OFF) + [w(2)]
    acts += dialog_open("d%d" % n, DASH, DASH_GUID)
    acts += [accept_act(QT_DS, a, "1447 \"%s\"" % QT_DS)]
    # the server applies the accept a moment after the client presses it (w2-20261116-033258: `Faction: 122.` at 03:34:04.618, Dashel's first blow
    # at 03:34:04.630); the faction is set in the same call that starts the fight (`sc:430-470`), so the read waits for One's fight
    acts += [until("return UnitAffectingCombat('player') == 1 or UnitAffectingCombat('player') == true", every=0.25, mx=8,
                   c="One is in the fight the accept starts (Dashel's faction comes with it), at most 2 s")]
    acts += npcinfo(ni, "FALLBACK, a GM read (DS2): Dashel's faction and flags at the accept")
    if n == 1:
        acts += lread("pv", "if not trtUF then return 'sc pvp=noread' end return 'sc pvp=' .. math.mod(math.floor(trtUF / 4096), 2)",
                      "DS3: the PvP bit (0x1000) of the unit flags in that `.npc info` reply", wait=0.5)
    acts += [hold_until("trtAcc", 7, mx_extra=6, c="%s+7" % a)]
    if n == 1:
        acts += [lua("trtDsOff = (trtSay['1961'] == nil) return 'sc ds=' .. (trtDsOff and 'off' or 'on')",
                     "no \"Now you're gonna get it good\" at the accept: the fight never started (a world with neither the module nor the rows), so the later waits end at once"), w(0.5)]
    chk = []
    if n == 2:
        chk.append(dashel_flag_premise("pf2"))
    chk += [E("Now you're gonna get it good", "chat", after=a, within=3, mn=1,
              quote="DS1: the accept: Dashel says 1961 to the player in %s .. %s+3 (`sc:436`; benilla's text, unverified: a tolerant substring)" % (a, a)),
            E("seen 4969 ", "wire", after=a, within=3, mn=2,
              quote="DS4: two Old Town Thugs (4969) are summoned at once: two wire `seen 4969` in %s .. %s+3 (`sc:443-470`)" % (a, a))]
    if n == 1:
        chk += [E("Faction: 189.", "chat", after=ni, before=ni + "e", mn=1, quote="DS2: his faction is 189 for the fight (`sc:437-441`); rows: the same (D3)"),
                E("npcFlags: 1.", "chat", after=ni, before=ni + "e", mn=1, quote="DS2: and the quest giver flag is off: `npcFlags: 1.`, the gossip flag stays (`fix:463` takes UNIT_NPC_FLAG_QUESTGIVER only; i2-20261116-070024 read `npcFlags: 1.` at the accept)"),
                E("sc pvp=0", "lua", after="pv", before="pve", mn=1,
                  quote="DS3: and his PvP flag is off (`sc:437`): the bit 0x1000 of \"Unit Flags: \" in the `.npc info` reply (mangos_string 542, `Commands.cpp:3440`) is 0; "
                        "his template carries it (`unit_flags` 4608 = 0x1200, the base `creature_template` 4961); rows: the same (D4)")]
    d = blows("Dashel Stonefist")
    chk += [E(d[0], "combat", any_=d[1], after=a, within=6, mn=1, quote="DS6: Dashel attacks One: a blow of his in the combat log in %s .. %s+6 (the speaker string is unverified until a first run)" % (a, a)),
            E("attack start by 4969 on player", "wire", after=a, within=3, mn=2, per_caster=True,
              quote="DS4: and both thugs attack One: a wire `attack start by 4969 on player` from each of the two in %s .. %s+3 (`fix:470`, `fix:477`, AttackStart at the summon); their blows are not judged: from their summon spots they have no path to One (the header)" % (a, a))]
    if n == 1:
        return Step("Accept A", "Accept A: One takes 1447 from Dashel: his PvP flag goes, he and two thugs attack (DS1-DS4, DS6)", acts, chk, timeout=120)
    return Step("Accept B", "Accept B: One takes 1447 again after the abandon: the fight is played again (DS1, DS4, DS15)", acts, chk, timeout=120)


def dashel_thugs():
    acts = [mark("t1")] + fight2(THUG, "th", "tf", "tk", 5, "One", cmd=".damage 2000", kills=2, mx2=60, off="trtDsOff", hold=False, live=True,
                                   turn=(-8681.2, 434.0))   # 1.5 yd north of his spot at the door: the thugs stand 11-12 yd north (fix:447, fix:474)
    chk = [dashel_flag_premise("pf1"),
           E("Old Town Thug dies.", "combat", after="t1", before="tk", mn=2,
             quote="DS11: One kills both Old Town Thugs: two \"Old Town Thug dies.\" lines in t1 .. tk (FALLBACK `.damage 2000` with a thug selected, 5 s into the fight and again 5 s later, count recorded; One holds his place at Dashel's door, the header; never an area blow here: it could hit Dashel first)")]
    return Step("Thugs A", "Thugs A: One kills the two Old Town Thugs (DS11)", dashel_flag("pf1") + acts, chk, timeout=240)


def dashel_a():
    # Thugs A left One 1.5 yd north of the door, facing the thugs, with Dashel behind him: One turns to Dashel before his first swing
    acts = pick_unit(DASH) + [A({"face": "target"}, "One turns to Dashel before the fight's first swing")]
    acts += [mark("d1")] + fight2(DASH, "da", "df", "o1", 25, "One", cmd=".damage 800", stop="trtSay['1712'] ~= nil", mx2=70, off="trtDsOff")
    acts += gps_probe("gpa") + [mark("o1x")]
    acts += lread("fd", "return 'sc ddies=' .. tostring(trtDie['Dashel Stonefist'] or 0)", "the \"Dashel Stonefist dies.\" lines of the card so far", wait=0.5)
    acts += [esc_until(clock_after("1712", 9), every=0.5, mx=40, c="1712+9", off="trtDsOff")]
    acts += status_read("q1", Q_DS, "1447 at 1712+9: the server's own state")
    acts += pick_unit(DASH) + npcinfo("nf", "FALLBACK, a GM read (DS10): Dashel's faction after the reset")
    d = "It's okay, boys"
    chk = [dashel_flag_premise("pf3"),
           E("Okay, okay! Enough fighting", "chat", after="d1", before="o1", mn=1,
             quote="DS7: at the lethal blow or under 20 percent he says 1712 and stands down (`sc:218-263`; benilla's text, unverified); rows: the same (D3)"),
           E("sc ddies=0", "lua", after="fd", before="fde", mn=1, quote="DS7: he does not die: no \"Dashel Stonefist dies.\" line over the fight; counted by the record of the \"X dies.\" lines"),
           F(d, "chat", after="o1", before="q1",
             quote="DS11: with both thugs dead there is no scene: no 1713 \"It's okay, boys\" from 1712 to 1712+9 (1713 would come 3 s after he is home; the probe's `.gps` reply is inside the window)"),
           E("Quest ID: 1447 - [COMPLETE]", "chat", after="q1", before="q1e", mn=1,
             quote="DS10: at home the stand-down credits the quest at once: `.quest status 1447` reads \"[COMPLETE]\" at 1712+9 (`sc:381-391`, `Player.cpp:15994`)"),
           E("Faction: 122.", "chat", after="nf", before="nfe", mn=1, quote="DS10: and his `Reset` gives faction 122 back (`sc:183-216`)")]
    return Step("Dashel A", "Dashel A: One fights Dashel until he stands down: 1447 completes, no scene, faction 122 again (DS7, DS10, DS11)", dashel_flag("pf3") + acts, chk, timeout=240)


def dashel_abandon():
    acts = status_read("qa", Q_DS, "1447 before the abandon: complete")
    acts += [lua("return trtabandon('%s')" % QT_DS, "One abandons 1447 by the quest log (DS15)"), mark("ab"), w(2)]
    acts += lread("ql", "return trtq('%s')" % QT_DS, "1447 in the quest log after the abandon", wait=0.5)
    acts += status_read("q2", Q_DS, "1447 after the abandon: the server's own state")
    chk = [status_check("qa", Q_DS, "COMPLETE", "1447"),
           E("sc q=absent", "lua", after="ql", before="qle", mn=1, quote="DS15: the abandon takes 1447 out of the quest log"),
           F("Quest ID: 1447 - [COMPLETE]", "chat", after="q2", before="q2e",
             quote="DS15: and the server no longer holds it complete: `.quest status 1447` is not \"[COMPLETE]\" after the abandon")]
    return Step("Abandon", "Abandon: One abandons the completed 1447 (DS15)", acts, chk, timeout=90)


def dashel_b():
    """Round B: the fight with the thugs alive, then the scene in the same step. The scene's first line 1713 comes 3 s after Dashel is home,
    which can be 1712+3, before the start mark of a step that follows the fight's own end (1712+1.2 and the record), so the scene's
    windows open at the fight's end mark o2, inside this step."""
    acts = dashel_flag("pf5")
    acts += [mark("d2")] + fight2(DASH, "db", "df2", "o2", 5, "One", cmd=".damage 2000", stop=clock_after("1712", 1.2), mx2=70, off="trtDsOff")
    acts += [esc_until("trtSay['1715'] ~= nil", every=0.5, mx=50, mk="sc3", c="the third scene line 1715 has been heard (the mark sc3), at most 25 s", off="trtDsOff")]
    acts += lread("od", "return trtorder({ '1713', '1716', '1715' })", "the first hearings of the three lines in the order the module gives", wait=0.5)
    acts += [esc_until(clock_after("1715", 12), every=0.5, mx=50, mk="sc4", c="1715+12: the thugs are gone", off="trtDsOff")]
    acts += status_read("q3", Q_DS, "1447 after the scene: the server's own state")
    chk = [dashel_flag_premise("pf5"),
           E("Okay, okay! Enough fighting", "chat", after="d2", before="o2", mn=1,
             quote="DS7: with the thugs alive he says 1712 and stands down in d2 .. d2+25 (FALLBACK `.damage 2000` with Dashel selected 5 s into the fight, count recorded: a lethal blow, `fix:228`, before the thugs' unreachable evade 24 s after the accept, the header)"),
           E("attack stop by 4969 on player", "wire", anchor="Okay, okay! Enough fighting", anchor_log="chat", within=3, mn=1,
             quote="DS7: each living thug stops fighting at the same time: a wire `attack stop by 4969 on player` within 3 s of 1712 (`sc:218-263`)"),
           E("It's okay, boys", "chat", after="o2", before="sc3", mn=1, quote="DS8: at home Dashel says 1713 (benilla's text, unverified), 3 s after he is home"),
           E("All right, boss", "chat", after="o2", before="sc3", mn=1, quote="DS8: then thug 1 says 1716, 3 s later"),
           E("Yeah, okay, boss", "chat", after="o2", before="sc3", mn=1, quote="DS8: then thug 2 says 1715, 1.5 s later"),
           E("sc order=ok", "lua", after="od", before="ode", mn=1, quote="DS8: the three lines come in the order 1713, 1716, 1715"),
           E("move 4969 ", "wire", anchor="Yeah, okay, boss", anchor_log="chat", within=12, mn=1, quote="DS9: the thugs walk to their points: a wire move of 4969 within 12 s of 1715 (`sc:311-330`)"),
           E("gone 4969 ", "wire", anchor="Yeah, okay, boss", anchor_log="chat", within=12, mn=2, quote="DS9: and are unsummoned 3 s later: two wire `gone 4969` within 12 s of 1715 (`sc:365-378`)"),
           E("Quest ID: 1447 - [COMPLETE]", "chat", after="q3", before="q3e", mn=1, quote="DS10: the scene ends with 1447 credited to the group: `.quest status 1447` reads \"[COMPLETE]\" (`sc:331-340`)")]
    return Step("Dashel B", "Dashel B: One fights Dashel with the thugs alive: he stands down, the thugs stop, the scene plays, the thugs leave and 1447 completes (DS7-DS10)",
                acts, chk, timeout=300)


def card_dashel():
    steps = finish(dashel_setup(), [dashel_accept(1), dashel_thugs(), dashel_a(), dashel_abandon(), dashel_accept(2), dashel_b(),
                                    turnin_step("Turn-in", "Turn-in: One hands in 1447 at Dashel: the next Missing Diplomat quest is offered (DS16)", Q_DS, QT_DS, DASH, DASH_GUID, "dt", "Missing Diplomat",
                                                "the next quest 1247 \"The Missing Diplomat\" (the same title as 1447; 1447 is out of the log, so an offered quest of that title is 1247)",
                                                ("DS16", "DS16", "`rel:7794`, `rel:1628`"), hop_note="FALLBACK, the hop back to Dashel's spawn after the second round's fight (a GM)")])
    add("sc-dashel", "The-Missing-Diplomat", "Stormwind City: One plays the Missing Diplomat fight twice and hands in 1447 at Dashel Stonefist (DS1-DS11, DS15, DS16)",
        steps, 240, SETUP_WHY, {}, [
            "Lead faction: One (Alliance): 1447 is Alliance only, Dashel an Ironforge citizen in Old Town. Measures W2, DS1-DS4, DS6-DS11, DS15, DS16 (SHEET 5: Setup; Accept A; Thugs A; Dashel A; Abandon; Accept B; Dashel B with the scene; Turn-in). "
            "Round A kills the two thugs first (the stand-down then credits at once, DS11), round B leaves them alive (the scene, DS8 / DS9); the abandon between them replays the fight (DS15). "
            "FALLBACKs, named and counted in the record: `.damage 2000` with a thug selected 5 s into the thugs' fight (never an area blow: it could hit Dashel first and take the other branch), `.damage 800` with Dashel selected 25 s into his fight in round A and `.damage 2000` 5 s into it in round B. "
            "THE THUGS' PATH: from their summon spots (`fix:447`, `fix:474`) the thugs find no path to Dashel's door: no wire move of 4969 and an attack stop 24 s after the accept, the core's unreachable evade (`Creature.cpp:1084-1098`), in w2-20261116-033258 and i2-20261116-070024 (both modes summon at the same spots). A player who walks down to a thug leaves Dashel with no path to him: Dashel's own evade 24 s later fails 1447 (`fix:189-205`; i2-20261116-070024: his attack stop and \"The Missing Diplomat failed.\" at acc+36 s). So One holds his place at the door in Thugs A (no melee hold; Dashel fights him there) and the FALLBACK blows come 5 s into Thugs A and Dashel B, before the thugs' evade; DS4 reads their attack starts, not their blows. "
            "Every wait of the card ends at once when the first accept started no fight (a flag), so a rows world does not run them to their maxima. "
            "ROWS: the rows package 20261118300000 writes Dashel's and the thugs' scripts (D3, D4), so every step is judged on both modes. "
            "DS3 (his PvP flag) is read in Accept A from the \"Unit Flags: \" line `.npc info` prints (mangos_string 542; his template carries the bit, 0x1200); DS5 (thug 1's summon failing, module item 6) cannot be provoked by a player; "
            "DS13 (an evade during the fight) needs One out of reach and god mode keeps him alive; item 6 is named here only. 1447 and 1247 carry the same title; the turn-in's next-quest read is an OFFERED quest of that title with 1447 already out of the log."],
        [1246, 1245, 1244, 1243, 1242, 1241, 1274], [Q_DS, 1247])

# ==== the fight tick with its own parts: the swing from reach, the first blow, the kill (or a stop expression), a command of its own as the fallback blow
def fight2(names, key, first_mk, kill_mk, aoe, who, cmd=None, stop=None, kills=1, mx2=60, off=None, hold=True, live=False, turn=None):
    """`hold`: One holds melee with the selected foe (walks to it); False keeps One where he stands (the fallback blow does the work).
    `live`: a living foe of the names is picked by TargetNearestEnemy before the tick, never by TargetByName: that one takes the
    nearest of the name dead or alive, so the corpse of the first of two same-named foes stays the pick and the second is never hit
    (i1-20261116-164555 and w1-20261116-170509: one thug killed 5 s into the fight, no second blow before the thugs' evade); a new
    pick restarts the fallback's 5 s, so the blow never lands on the previous selection.
    `turn`: a point One walks to after the first blow, and the second tick turns nowhere: TargetNearestEnemy picks only among the
    foes on screen, and the camera turned to the first foe (then to Dashel at 0 yd) left the second one off it (w2-20261116-175632:
    after the first death every pick was Dashel); the walk turns One to face both foes' spots; the second blow comes 1 s after its
    pick (still 5 s after the first at least), before the foes' evade."""
    nl = names if isinstance(names, list) else [names]
    lst = "{ " + ", ".join("'%s'" % esc(n) for n in nl) + " }"
    a = "nil" if aoe is None else str(aoe)
    tail = (" or %s == true" % off) if off else ""
    done = stop or ("trtds(%s) - trtKd0 >= %d" % (lst, kills))
    pick = ""
    if live:
        alive = "UnitExists('target') and not UnitIsDead('target') and (%s)" % " or ".join("UnitName('target') == '%s'" % esc(n) for n in nl)
        pick = "if not (%s) then trtFg0 = nil for i = 1, 6 do TargetNearestEnemy() if %s then break end end end " % (alive, alive)
    return [lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtKd0 = trtds(%s) trtCmd = %s return 'sc fight armed'" %
                (lst, ("'%s'" % cmd) if cmd else "nil"),
                "the fight counts start afresh; the deaths of these names are counted from here (trtDie runs over the whole card)")] + (
           [A({"melee": True}, "One holds melee with the selected foe as a player does: turned to it and within reach")] if hold else []) + [
            until("%strtfg(%s, %s) return (trtHL ~= nil and trtHL >= trtF0)%s" % (pick, lst, a, tail), every=0.5, mx=mx2, mk=first_mk, face=True,
                  c="%s: the swing starts only within 9.9 yd and again while no blow has been read for 4 s; the mark is the first blow of One's in the combat log" % who)] + (
           [A({"walk_to": list(turn)}, "One steps toward the foes' spots and faces them, so the second is on screen for the pick")] if turn else []) + [
            until("%strtfg(%s, %s) return (%s)%s" % (pick, lst, "1" if turn else a, done, tail), every=0.5, mx=mx2 * 2, mk=kill_mk, face=not turn,
                  c="One fights on until the end of the fight (FALLBACK %s after %s s, count recorded)" % (("`%s`" % cmd) if cmd else "`%s`" % AOE, a))] + ([A({"melee": False}, "the melee hold ends")] if hold else []) + [w(1)] + lread("fr_" + key, "TargetByName('%s', true) local r = 'sc fight %s aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) "
                                                                     "if UnitName('target') == '%s' then r = r .. ' ca=' .. tostring(UnitCanAttack('player', 'target')) .. ' en=' .. tostring(UnitIsEnemy('player', 'target')) "
                                                                     ".. ' enr=' .. tostring(UnitIsEnemy('target', 'player')) .. ' re=' .. tostring(UnitReaction('player', 'target')) end return r" % (esc(nl[0]), key, esc(nl[0])),
                                                                     "a record, not judged: the FALLBACK blows and the swings of the fight, and the client's relation verbs toward the first foe "
                                                                     "(the fight tick takes a target only when UnitCanAttack and UnitIsEnemy hold)")


# ==== sc-katrana
def katrana_setup():
    acts, chk = sc_setup("", KAT_GUID, "FALLBACK, setup: the hop to Lady Prestor in the throne room (no game_tele names the place; Bolvar stands 2.6 yd from her)", KAT, CLS_KATRANA, KAT, "")
    acts += aiinfo_read("Lady Katrana Prestor (the world proof, recorded)")
    chk += aiinfo_checks(CLS_KATRANA, "Lady Katrana Prestor", "no AI class of her own: the record; her mode is proven by the gossip")
    return finish_setup(acts, chk, "Setup", "Setup: One stands by Lady Prestor and Bolvar with 4184 done, her AI class read (W2)")


def katrana_before():
    acts = dialog_open("kb", KAT, KAT_GUID) + close_dialog()
    chk = [E("sc kb options=", "lua", after="g_kb", before="g_kbe", mn=1, premise=True,
             quote="KP1: her gossip opens before the accept (the record carries a line); otherwise the click missed and the step cannot be judged"),
           F("Pardon the intrusion", "lua", after="g_kb", before="g_kbe",
             quote="KP2: with 4185 not yet in the log the option \"Pardon the intrusion\" is not in her list (`sc:490-493`); a record line is inside the window")]
    return Step("Before", "Before: Lady Prestor's gossip opens without the option, with 4185 not taken (KP1, KP2)", acts, chk, timeout=90)


def katrana_accept():
    acts = dialog_open("kbo", BOLVAR, BOLVAR_GUID)
    acts += [accept_act(QT_KP, "acc", "4185 \"%s\"" % QT_KP)] + close_dialog()
    acts += dialog_open("ka", KAT, KAT_GUID)
    chk = [E("glares at you", "lua", after="g_ka", before="g_kae", mn=1,
             quote="KP1: her hello page is 2693: the text \"glares at you\" (benilla's text, unverified: a tolerant substring); rows: the same (D5)"),
           E("Pardon the intrusion", "lua", after="g_ka", before="g_kae", mn=1,
             quote="KP2: with 4185 incomplete in the log the option \"Pardon the intrusion\" is in her list (`sc:490-493`); rows: the same (D5)")]
    return Step("Accept", "Accept: One takes 4185 from Bolvar: Lady Prestor's gossip shows the option (KP1, KP2, KP8)", acts, chk, timeout=120)


def katrana_pages():
    acts = [mark("p"), lua("return trtopt('Pardon the intrusion')", "One chooses the option"), w(1.5)] + lread("p1", "return trtgossip('p1')", "the page after the first choice", wait=0.5)
    acts += [lua("return trtopt('My apologies')", "One chooses the next option"), w(1.5)] + lread("p2", "return trtgossip('p2')", "the page after the second choice", wait=0.5)
    acts += [lua("return trtopt('Begging your pardon')", "One chooses the next option"), w(1.5)] + lread("p3", "return trtgossip('p3')", "the page after the third choice", wait=0.5)
    acts += [lua("return trtopt('Thank you for your time')", "One chooses the last option"), w(2.5)]
    acts += lread("p4", "return 'sc closed=' .. ((GossipFrame and GossipFrame:IsVisible()) and 'no' or 'yes')", "the gossip window after the last choice", wait=0.5)
    acts += status_read("q", Q_KP, "4185 after the last choice: the server's own state")
    chk = [E("standing right next to you", "lua", after="p1", before="p1e", mn=1, quote="KP3: the first choice leads to page 2694 (\"standing right next to you\", benilla's text, unverified)"),
           E("My apologies, Lady Prestor.", "lua", after="p1", before="p1e", mn=1, quote="KP3: with the option \"My apologies, Lady Prestor.\""),
           E("lower our global defenses", "lua", after="p2", before="p2e", mn=1, quote="KP4: then page 2695 (\"lower our global defenses\")"),
           E("Begging your pardon", "lua", after="p2", before="p2e", mn=1, quote="KP4: with the option \"Begging your pardon ...\""),
           E("A new career", "lua", after="p3", before="p3e", mn=1, quote="KP5: then page 2696 (\"A new career\")"),
           E("Thank you for your time", "lua", after="p3", before="p3e", mn=1, quote="KP5: with the option \"Thank you for your time ...\""),
           E("sc closed=yes", "lua", after="p4", before="p4e", mn=1, quote="KP6: the last option closes the gossip window"),
           E("Quest ID: 4185 - [COMPLETE]", "chat", after="q", before="qe", mn=1, quote="KP6: and gives 4185's event: `.quest status 4185` reads \"[COMPLETE]\" within 3 s (`sc:518-522`)")]
    return Step("Pages", "Pages: One walks the four gossip pages; the window closes and 4185 completes (KP3-KP6)", acts, chk, timeout=120)


def card_katrana():
    steps = finish(katrana_setup(), [katrana_before(), katrana_accept(), katrana_pages(),
                                     turnin_step("Turn-in", "Turn-in: One hands in 4185 at Bolvar: 4186 is offered next (KP8)", Q_KP, QT_KP, BOLVAR, BOLVAR_GUID, "kt", "True Masters",
                                                 "the next quest 4186 \"The True Masters\" (the same title as 4185; 4185 is out of the log, so an offered quest of that title is 4186)",
                                                 ("KP8", "KP8", "`rel:6725`, `rel:559`, `w0507:3088`"))])
    add("sc-katrana", "The-True-Masters", "Stormwind City: One takes 4185 from Bolvar, walks Lady Prestor's four pages and hands it in (KP1-KP6, KP8)",
        steps, 120, SETUP_WHY, {}, [
            "Lead faction: One (Alliance): 4185 is Alliance only, both NPCs are the throne room's. Measures W2, KP1-KP6, KP8 (SHEET 5: Setup; Before; Accept; Pages; Turn-in). "
            "Before is green on both worlds (the option is absent before the accept). She has no AI struct of her own: the `.npc aiinfo` class is recorded and her mode is proven by the gossip. "
            "ROWS: the rows package 20261118300000 writes her gossip menus 5501160-5501163 (D5), so every step is judged on both modes. "
            "KP7 (a stale window after the select) is not judged: the defect is a stale window only. 4185 and 4186 carry the same title; the turn-in's next-quest read is an OFFERED quest of that title with 4185 already out of the log."],
        [4182, 4183, 4184], [Q_KP, 4186])


# ==== the Attack cards: Tyrion, the Spybot, Lord Lescovar and Marzon, on one world
EVENT_WAIT = 330  # the rest of a frozen Spybot path (at most 90 s) and its 240 s respawn
SPY_WAIT = 250    # the Spybot's 240 s respawn when the event ended at Lescovar's end instead


def attack_setup(why, arm=False):
    acts, chk = sc_setup("", TYR_GUID, "FALLBACK, setup: the hop to Tyrion (no game_tele names the place; the subject is the NPC, not the walk to it)", TYR, CLS_TYRION, TYR, "")
    # An event an earlier run left running holds while no player is near: the escorts' cells are not updated, so the Spybot stands frozen on its path
    # (w2-20261116-035232: `EscortAI ... State=0x1`, `CurrentWaypoint: 17/19` five minutes after the earlier card). It ends by itself once a player
    # stands by: the Spybot walks to its path's end and vanishes (`ScriptedEscortAI.cpp:256-286`), its respawn's Reset gives Tyrion the quest giver
    # flag back (`sc:932-951`, the 4 min respawn); Lescovar's point 21 or his and Marzon's deaths give it back too (`sc:655-714`, `sc:753-765`).
    if arm:
        # without them a character fresh in weapon skill and with no weapon hits Lescovar for 0 and falls (the lab notes / the lab notes)
        acts += [say(".maxskill", "FALLBACK, setup: weapon skills at their cap"), say(".additem 12709 -5", "FALLBACK, setup: a former run's spare weapon goes"),
                 say(".additem 12709", "FALLBACK, setup: a weapon for the Kill step"), w(2),
                 lua("return trtuse(12709)"), w(1)]
    acts += [lua("trtNF = nil return 'sc nf armed'"), mark("ev0"),
             until("return trtNF == 3", every=5, mx=EVENT_WAIT // 5, sayc=".npc info", mk="ev",
                   c="FALLBACK, a GM read every 5 s: One stands by Tyrion until he is a quest giver again (`npcFlags: 3.`), at most %d s: "
                     "an event left running by an earlier card ends by itself while a player is near" % EVENT_WAIT),
             until("TargetByName('%s', true) return UnitExists('target') and UnitName('target') == '%s' and not UnitIsDead('target')" % (esc(SPY), esc(SPY)),
                   every=2, mx=SPY_WAIT // 2, c="the Spybot stands at its spawn, at most %d s (its 4 min respawn after an event that ended by its vanish)" % SPY_WAIT),
             w(0.5)] + pick_unit(TYR)
    acts += npcinfo("ni0", "FALLBACK, a GM read: Tyrion's flags before the accept")
    chk.append(E("npcFlags: 3.", "chat", after="ni0", before="ni0e", mn=1, premise=True,
                 quote="TY6: Tyrion stands with the quest giver flags (`npcFlags: 3.`) before the accept, after One stood by him while an event left running ended; otherwise the card cannot be judged"))
    acts += aiinfo_read("Tyrion (the world proof)")
    chk += aiinfo_checks(CLS_TYRION, "Tyrion", "CreatureEventAI, the ai_name of the rows package 20261118300000")
    acts += pick_unit(SPY) + lread("v1", "return trtunit('%s')" % esc(SPY), "the Spybot: alive after the hop", wait=0.5)
    chk.append(E("sc unit=ok", "lua", after="v1", before="v1e", mn=1, premise=True,
                 quote="TY1: Tyrion's Spybot is alive after the hop (it respawns 240 s after an earlier run's end); otherwise the card cannot be judged"))
    acts += aiinfo_read("Tyrion's Spybot (the world proof)", tag="ai2")
    chk += aiinfo_checks(CLS_SPYBOT, "Tyrion's Spybot", "CreatureEventAI, the ai_name of the rows package 20261118300000", tag="ai2")
    return finish_setup(acts, chk, "Setup", why)


def attack_accept(full, hold=11):
    acts = dialog_open("ta", TYR, TYR_GUID)
    acts += [accept_act(QT_TY, "acc", "434 \"%s\"" % QT_TY)]
    acts += set_escort_flag()
    acts += pick_unit(TYR) + npcinfo("ni", "FALLBACK, a GM read (TY4): Tyrion's flags at the accept")
    acts += pick_unit(SPY) + npcinfo("ns", "FALLBACK, a GM read (SB1): the Spybot's look at the accept")
    acts += [hold_until("trtAcc", hold, mx_extra=6, c="acc+%d" % hold)]
    chk = [E("tree branch", "lua", after="g_ta", before="g_tae", mn=1,
             quote="TY1: ready: Tyrion's hello page is 2393 (\"tree branch\", benilla's text, unverified) with 434 in the list; rows: the same (menu 1761, D6)"),
           E("By your command", "chat", after="acc", within=3, mn=1,
             quote="TY3: the accept: the Spybot says 4593 and starts its escort in acc .. acc+3 (`sc:1189-1199`); rows: the same (D7)")]
    if full:
        chk += [E("npcFlags: 1.", "chat", after="ni", before="nie", mn=1, quote="TY4: Tyrion stops being a quest giver: `npcFlags: 1.` after the accept (`sc:1200-1202`); rows: the same (D7)"),
                E("DisplayID: 6703", "chat", after="ns", before="nse", mn=1, quote="SB1: at point 1 the Spybot takes the priestess's look: `.npc info` reads \"DisplayID: 6703\" (`sc:1033-1045`)"),
                E("Wait here", "chat", after="acc", within=hold, mn=1, quote="SB2: at point 2 Tyrion says 3761 to the player (\"Wait here\", benilla's text, unverified) in acc .. acc+%d (`sc:1046-1051`)" % hold),
                E("gone 7779 ", "wire", after="acc", within=hold, mn=1, quote="SB2: and the priestess vanishes: wire `gone 7779` in acc .. acc+%d" % hold)]
    return Step("Accept", "Accept: One takes 434 from Tyrion: the Spybot says it will do it and sets out (TY1, TY3%s)" % (", TY4, SB1, SB2" if full else ""), acts, chk, timeout=150)


def library_walk():
    """One walks the Spybot's own legs to the library (it leaves point 6 after 3782 and reaches point 18 about 45 s later; One runs the 114 yd in
    about 17 s), so its point 18 lines are within say range."""
    return legs(*[(pt, "One walks the Spybot's leg to point %d of its path (a player follows it to the library to listen)" % (i + 3)) for i, pt in enumerate(SPY_LEGS)])


def tyrion_walk():
    """One walks the same legs back to Tyrion's spot after 3791, ahead of Lescovar (he sets out 5 s after 3791 at the Spybot's walking pace)."""
    back = list(reversed(SPY_LEGS[:-1])) + [TYR_AT]
    return legs(*[(pt, "One walks back toward Tyrion's spot, to hear Lescovar's lines at his point 13 and the meeting") for pt in back])


def spybot_step():
    acts = started_read("sa")
    acts += [esc_until("trtSay['3782'] ~= nil", every=1, mx=70, mk="b1", c="the line 3782 has been heard (the mark b1), at most 70 s")]
    acts += lread("o1", "return trtorder({ '3781', '3783', '3782' })", "the first hearings of the three lines in the order the module gives", wait=0.5)
    acts += library_walk()
    acts += [esc_until("trtSay['3791'] ~= nil", every=1, mx=110, mk="b2", c="the line 3791 has been heard (the mark b2), at most 110 s")]
    acts += lread("o2", "return trtorder({ '3762', '3784', '3791' })", "the first hearings of the three lines in the order the module gives", wait=0.5)
    acts += tyrion_walk()
    acts += [esc_until(clock_after("3791", 21), every=0.5, mx=60, c="3791+21: the step holds the windows of SB5 and SB6 (10 s and 20 s after 3791)")]
    chk = [started_premise("sa"),
           E("Good day to you both", "chat", after="s2", before="b1", mn=1, quote="SB3: at point 6 the Spybot (in the priestess's look) says 3781 (benilla's text, unverified; SAY_TYRIONA_1 on the Spybot, `sc:1053-1054`)"),
           E("He awaits you in the library", "chat", after="s2", before="b1", mn=1, quote="SB3: then the guard says 3783, 5 s later (the first guard, 10523, `fix:1139`; the chat names no guid, so the speaker is not judged)"),
           E("The Light be with you both", "chat", after="s2", before="b1", mn=1, quote="SB3: then the Spybot says 3782, 5 s later (SAY_TYRIONA_2, `sc:1106`)"),
           E("sc order=ok", "lua", after="o1", before="o1e", mn=1, quote="SB3: the three lines come in the order 3781, 3783, 3782"),
           E("your guest has arrived", "chat", after="b1", before="b2", mn=1, quote="SB4: at point 18 the Spybot says 3762 (SAY_TYRIONA_3, `sc:1072`)"),
           E("I will leave you to the library", "chat", after="b1", before="b2", mn=1, quote="SB4: then Lescovar says 3784, 5 s later"),
           E("use the time wisely", "chat", after="b1", before="o2", mn=1, quote="SB4: then the Spybot says 3791, 5 s later (SAY_TYRIONA_4, `sc:1121`)"),
           E("sc order=ok", "lua", after="o2", before="o2e", mn=1, quote="SB4: the three lines come in the order 3762, 3784, 3791"),
           E("move 1754 ", "wire", anchor="use the time wisely", anchor_log="chat", within=10, mn=1, quote="SB5: then Lescovar's escort starts: a wire move of 1754 within 10 s of 3791"),
           E("gone 8856 ", "wire", anchor="use the time wisely", anchor_log="chat", within=20, mn=1, quote="SB6: the Spybot reaches the path's end and vanishes: wire `gone 8856` within 20 s of 3791")]
    return Step("Spybot", "Spybot: the Spybot walks to the library, One after it: the Spybot and Lescovar speak, Lescovar sets out, One walks back (SB3-SB6)", acts, chk, timeout=400)


def lescovar_step():
    acts = started_read("sb")
    acts += [esc_until("trtSay['322'] ~= nil", every=1, mx=130, mk="m1", c="the line 322 has been heard (the mark m1), at most 130 s")]
    acts += [esc_until(clock_after("322", 7), every=0.5, mx=40, c="322+7")]
    chk = [started_premise("sb"),
           E("time for my meditation", "chat", after="s3", before="m1", mn=1, quote="GL1: at point 13 Lescovar says 322 (benilla's text, unverified): the guards turn to him"),
           E("Yes, sir!", "chat", anchor="time for my meditation", anchor_log="chat", within=6, mn=2, quote="GL2: each guard says 3690 within 6 s of 322"),
           E("move 1756 ", "wire", anchor="time for my meditation", anchor_log="chat", within=10, mn=2, quote="GL2: and walks to the garden: two wire moves of 1756 within 10 s of 322 (`sc:776-793`)"),
           # the walk starts 3.5 s after 322 and lasts about 21 s: by the step's end (322+7) each guard's last wire line is its walk (w2-20261116-035232: the facing at 322, the walk 3.47 s later, nothing more)
           E("walk to -8364.1 406.8 ", "wire", after="m1", latest="dc00291b]",
             quote="GL2: the guards' order is fixed (module item 17: the lower guid is the first guard, `fix:1040-1042`): the first, 10523, walks to (-8364.07, 406.775) (`fix:805`): the last wire line of guid 0x291b by the step's end (322+7) is that walk"),
           E("walk to -8353.9 415.3 ", "wire", after="m1", latest="dc00291c]",
             quote="GL2: and the second, 10524, walks to (-8353.91, 415.318) (`fix:811`): the last wire line of guid 0x291c by the step's end is that walk")]
    return Step("Lescovar", "Lescovar: Lescovar speaks to the guards and they walk off (GL1, GL2)", acts, chk, timeout=240)


def meeting_step(to_yell):
    acts = started_read("sm")
    acts += [esc_until("trtSay['3721'] ~= nil", every=1, mx=80, mk="e0", c="the emote 3721 has been heard (the mark e0), at most 80 s")]
    acts += [esc_until("trtSay['325'] ~= nil", every=1, mx=50, mk="e5", c="the line 325 has been heard (the mark e5), at most 50 s")]
    acts += lread("od", "return trtorder({ '3721', '323', '324', '326', '325' })", "the first hearings of the six lines in the order the module gives", wait=0.5)
    chk = [started_premise("sm"),
           E("seen 1755 ", "wire", after="sm", before="e0", mn=1, quote="GL3: at point 17 Marzon is summoned and walks to Lescovar: wire `seen 1755` before the emote 3721 "
                                                                       "(the summon is 1.5 s after point 17 and the emote 10 s later, `sc:820-835`: i2-20261116-132610 `seen 1755` 13:31:45.5, the emote 13:31:55.5)"),
           E("What news from Westfall", "chat", after="e0", before="e5", mn=1, quote="GL4: Lescovar says 323 (benilla's text, unverified)"),
           E("VanCleef sends word", "chat", after="e0", before="e5", mn=1, quote="GL4: Marzon says 324"),
           E("meddler Shaw", "chat", after="e0", before="e5", mn=1, quote="GL4: Lescovar says 326"),
           E("I will return then", "chat", after="e0", before="e5", mn=1, quote="GL4: Marzon says 325"),
           E("sc order=ok", "lua", after="od", before="ode", mn=1, quote="GL4: the lines come in the order 3721, 323, 324, 326, 325")]
    return Step("Meeting", "Meeting: Lescovar meets Marzon in the library: the six lines in order (GL3, GL4)", acts, chk, timeout=240)


def attack_yell(tag_end):
    """The yell 4613 and Lescovar's faction 14 (GL5), read in the step that follows the meeting."""
    acts = [esc_until("trtSay['4613'] ~= nil", every=0.5, mx=60, mk="y0", c="the yell 4613 has been heard (the mark y0), at most 30 s"), w(2)]
    acts += pick_unit(LESC) + npcinfo("nl14", "FALLBACK, a GM read (GL5): Lescovar's faction after the yell")
    chk = [E("KILL THEM", "chat", after="y0", before="nl14", mn=1, quote="GL5: Tyrion yells 4613 \"KILL THEM!\" (benilla's text, unverified)"),
           E("Faction: 14.", "chat", after="nl14", before="nl14e", mn=1, quote="GL5: Lescovar is faction 14 after the yell (`sc:846-855`)")]
    return acts, chk


def guard_post_read(tag, why):
    """The garden guards' respawn read by its effect: the nearest Royal Guard stands on one of the two guards' spawn points again. The wire misses
    a ForcedDespawn and a Respawn in one update (no `gone` / `seen` line reaches the client), so the place is read, not the despawn. From the
    library's garden the nearest Royal Guard is 10523 at its post (15 yd from Tyrion's spot) when the respawn came; without it both stand at the
    garden posts by 10525 and 10526, more than 60 yd away."""
    return [NO_TARGET, w(0.5)] + gps_read(tag, GUARD_NAME, "FALLBACK, a GM read: the place of the nearest Royal Guard") + [
        lua("if not (trtGX and trtGY) then return 'sc %s noread' end local d = math.min(math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2), "
            "math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2)) if d <= 3 then return 'sc %s post d=' .. string.format('%%.1f', d) end "
            "return 'sc %s away d=' .. string.format('%%.1f', d)" % ((tag,) + GUARD_POSTS[0] + GUARD_POSTS[1] + (tag, tag)), why), w(1), mark(tag + "e")]


def kill_step():
    a, chk = attack_yell("")
    acts = started_read("sk") + a
    acts += [mark("k0")] + fight2([MARZ, LESC], "kl", "k1", "k2", 90, "One", stop="(trtDie['%s'] or 0) > 0 and (trtDie['%s'] or 0) > 0" % (esc(LESC), esc(MARZ)),
                                   mx2=240, off="trtScOff")
    acts += [w(6), mark("k3")]
    acts += legs((TYR_AT, "One walks back to Tyrion's spot after the fight, the place the guards' read is made from"))
    acts += guard_post_read("gk", "the nearest Royal Guard on a guard's spawn point (the respawn) or not")
    chk = [started_premise("sk")] + chk
    chk += [E("The Defias shall succeed", "chat", after="k1", within=3, mn=1, quote="GL6: at the aggro Marzon yells 3936 (benilla's text, unverified) within 3 s of One's first blow"),
            E("How dare you", "chat", after="k1", within=3, mn=1, quote="GL6: and Lescovar yells 3934 within 3 s"),
            E("Lord Gregor Lescovar dies.", "combat", after="k1", before="k2", mn=1, quote="GL7: One kills Lescovar: the combat log's \"Lord Gregor Lescovar dies.\" (the kill is 434's objective)"),
            E("Marzon the Silent Blade dies.", "combat", after="k1", before="k2", mn=1, quote="GL8: and Marzon"),
            E("sc gk post", "lua", after="gk", before="gke", mn=1, quote="GL8: with both dead the guards are respawned at their posts: the nearest Royal Guard stands within 3 yd of a guard's spawn point "
                                                                         "after the fight (the respawn comes at whichever death is the second: Lescovar's `JustDied` with Marzon dead, or Marzon's with Lescovar dead, `sc:655-690`; "
                                                                         "a ForcedDespawn and a Respawn in one update reach the wire as no line, so the place is read)"),
            E("seen 7779 ", "wire", after="k1", before="k3", mn=1, quote="GL8: and the priestess is back: wire `seen 7779` in the same window (`sc:639-653`)")]
    return Step("Kill", "Kill: One kills Lescovar and Marzon after the yell: 434 completes, the guards and the priestess return (GL5-GL8)", acts, chk, timeout=420)


def after_step():
    acts = started_read("sf") + [w(12)] + pick_unit(TYR) + npcinfo("nt", "FALLBACK, a GM read (TY6): Tyrion's flags after the event")
    acts += status_read("q", Q_TY, "434 after the kill: the server's own state")
    chk = [started_premise("sf"), E("Quest ID: 434 - [COMPLETE]", "chat", after="q", before="qe", mn=1, quote="GL7: 434 is complete after the kill (`Player.cpp:14729`)"),
           E("npcFlags: 3.", "chat", after="nt", before="nte", mn=1, quote="TY6: Tyrion is a quest giver again (`npcFlags: 3.`) after the event (`sc:639-653`)")]
    return Step("After", "After: the event is over: 434 is complete and Tyrion is a quest giver again (GL7, TY6)", acts, chk, timeout=150)


def card_attack():
    steps = finish(attack_setup("Setup: One stands by Tyrion and his Spybot, both AI classes read (W2)", arm=True),
                   [attack_accept(True), spybot_step(), lescovar_step(), meeting_step(False), kill_step(), after_step(),
                    turnin_step("Turn-in", "Turn-in: One hands in 434 at Elling Trias: 394 is offered next (GL9)", Q_TY, QT_TY, ELLING, ELLING_GUID, "tt", "Head of the Beast",
                                "the next quest 394 \"The Head of the Beast\"", ("GL9", "GL9", "`rel:227`, `w0507:1410`"), hop_note="FALLBACK, the hop to Elling Trias (a GM)")])
    add("sc-the-attack", "The-Attack", "Stormwind City: One watches the whole of the Attack: the Spybot, Lescovar, Marzon, the kill and the turn-in (TY1-TY6, SB1-SB6, GL1-GL9)",
        steps, 400, SETUP_WHY, {}, [ATTACK_HEAD + " Measures W2, TY1, TY3, TY4, TY6, SB1-SB6, GL1-GL9 (SHEET 5: Setup; Accept; Spybot; Lescovar; Meeting; Kill; After; Turn-in). "
            "One walks the Spybot's own legs to the library after its 3782 and back to Tyrion's spot after its 3791: the point 18 lines are says (40 yd) and Tyrion's spot is 93 yd from point 18. The Kill step fights Marzon and Lescovar after the yell; a FALLBACK `" + AOE + "` after 90 s, count recorded. The events of the Spybot step are windows cut at the step boundaries: SB1 and SB2 in the Accept step (a window never leaves its step); "
            "SB1's 5 s stop (no wire move of the Spybot for 4 s after its first) is not read: it needs a forbid anchored on the first move and the anchor would find itself; the display read stands for it. "
            "GL8's respawn is read by its effect after the fight: the nearest Royal Guard, from Tyrion's spot, stands within 3 yd of a garden guard's spawn point (the respawn comes at the second death, whichever of the two it is; "
            "a ForcedDespawn and a Respawn in one update reach the wire as no `gone` / `seen` line). "
            "ROWS: the rows package 20261118300000 writes Tyrion's, the Spybot's, Lescovar's and Marzon's scripts (D6-D8, D11), so every step is judged on both modes. The garden guards' order is fixed on both modes (module item 17, `fix:1040-1042`: the lower guid is the first guard): GL2 judges that 10523 walks to (-8364.07, 406.775) and 10524 to (-8353.91, 415.318). That 10523 says 3783 is not judged by speaker: the chat line carries the guards' shared name and no guid, and the wire has no say; SB3 judges the line."], [373, 389, 391, 392, 393, 350, 2745, 2746], [Q_TY, 394])


ATTACK_HEAD = ("Lead faction: One (Alliance): 434 is Alliance only, Tyrion, the Spybot and Lescovar belong to the keep. "
               "RUN ORDER ON ONE WORLD: the four Attack cards share Tyrion, the Spybot (240 s respawn) and Lord Lescovar: run sc-the-attack-lost first, "
               "then sc-the-attack-death (each of the two ends with the Spybot's respawn), then sc-the-attack-idle "
               "(it ends with Lescovar gone for 120 s: wait for his `seen` before the next card), then sc-the-attack. Do not run them in parallel on one world. ")


def card_attack_idle():
    st = attack_setup("Setup: One stands by Tyrion and his Spybot, both AI classes read (W2)")
    acc = attack_accept(False)
    wait = spybot_wait()
    meet = meeting_step(True)
    y_acts, y_chk = attack_yell("")
    idle_acts = started_read("si") + y_acts
    idle_acts += [esc_until(clock_after("4613", 14), every=0.5, mx=60, c="4613+14: point 20 is reached", off="trtScOff")]
    idle_acts += pick_unit(LESC) + npcinfo("nl12", "FALLBACK, a GM read (GL10): Lescovar's faction at point 20")
    idle_acts += gps_probe("gp")
    idle_acts += [esc_until(clock_after("4613", 40), every=1, mx=60, c="4613+40: the path's end", off="trtScOff")]
    idle_acts += guard_post_read("gi", "the nearest Royal Guard on a guard's spawn point (the respawn at point 21) or not")
    chk = [started_premise("si")] + y_chk + [
        F("How dare you", "chat", after="s4", before="gp", quote="GL10: nobody is attacked: Lescovar yells no 3934 over the step (a `.gps` reply is inside the window)"),
        E("Faction: 12.", "chat", after="nl12", before="nl12e", mn=1, quote="GL10: at point 20 Lescovar is faction 12 again (`sc:856-866`)"),
        E("gone 1755 ", "wire", anchor="KILL THEM", anchor_log="chat", within=30, mn=1, quote="GL10: Marzon walks off and is despawned: wire `gone 1755` within 30 s of the yell"),
        E("sc gi post", "lua", after="gi", before="gie", mn=1, quote="GL10: the involved guards are respawned at their posts at point 21 (`sc:776-777`): the nearest Royal Guard stands within 3 yd "
                                                                     "of a guard's spawn point by the path's end (a ForcedDespawn and a Respawn in one update reach the wire as no line, so the place is read)"),
        E("gone 1754 ", "wire", anchor="KILL THEM", anchor_log="chat", within=45, mn=1, quote="GL12: at the path's end (22) Lescovar vanishes: wire `gone 1754` within 45 s of the yell")]
    idle = Step("Idle", "Idle: One stands by: nobody is attacked, Marzon leaves, Lescovar walks on and vanishes (GL5, GL10, GL12)", idle_acts, chk, timeout=300)
    e_acts = started_read("se") + pick_unit(TYR) + npcinfo("nt", "FALLBACK, a GM read (TY6): Tyrion's flags after the event")
    e_acts += status_read("q", Q_TY, "434 after the idle end: the server's own state")
    e_acts += [lua("return trtabandon('%s')" % QT_TY, "One abandons 434 so the next card starts clean"), w(1)]
    e_chk = [started_premise("se"), E("npcFlags: 3.", "chat", after="nt", before="nte", mn=1, quote="TY6: Tyrion is a quest giver again after the idle end (`sc:639-653`)"),
             E("Quest ID: 434 - [FAILED]", "chat", after="q", before="qe", mn=1,
               quote="GL11: with the event over and no kill 434 can never complete: it is [FAILED] (module fix 1 of SHEET 8.2, `fix:766-769`: fail the quest at point 20 when he was not killed; faction 12 stays); the fix is merged: expected green on both modes")]
    end = Step("End", "End: Tyrion is a quest giver again and 434 is failed, then abandoned (TY6, GL11)", e_acts, e_chk, timeout=150)
    steps = finish(st, [acc, wait, meet, idle, end])
    add("sc-the-attack-idle", "The-Attack", "Stormwind City: One takes 434 and stands by: Lescovar's idle branch (TY3, TY6, GL3-GL5, GL10-GL12)",
        steps, 340, SETUP_WHY, {}, [ATTACK_HEAD + "This is the third card of the four. Measures W2, TY3, TY6, GL3-GL5, GL10-GL12 (SHEET 5: Setup; Accept; Wait; Meeting; Idle; End). "
            "One walks the Spybot's own legs to the library after its 3782 and back to Tyrion's spot after its 3791: the point 18 lines are says (40 yd) and Tyrion's spot is 93 yd from point 18. Otherwise One does nothing after the accept; god mode keeps him alive if the aggro comes. "
            "MODULE FIX 1 (merged with b369c3991, so End is expected green on the C++ worlds; the rows copy it): after point 20 without Lescovar's death 434 is failed (`.quest status 434` reads \"[FAILED]\"; faction 12 stays so GL10's read holds); "
            "the SHEET's other form (keep him on 14) is not read. "
            "ROWS: the rows package 20261118300000 writes Tyrion's, the Spybot's, Lescovar's and Marzon's scripts (D6-D8, D11), so every step is judged on both modes. "
            "Items 2, 3 and 4 are judged by sc-the-attack-death (the escort player's death), 2 also by sc-the-attack-lost; "
            "item 5 needs a pet (One is a Warrior); item 7 (the escort player's log-out) needs a second player near the library: the server updates a creature only near a player, "
            "so with the lead logged out of an empty city Lescovar stands frozen and resumes with him at the login, the defect unseen; item 8 needs two players. Named here only."],
        [373, 389, 391, 392, 393, 350, 2745, 2746], [Q_TY, 394])


def spybot_wait():
    acts = started_read("sw")
    acts += [esc_until("trtSay['3782'] ~= nil", every=1, mx=70, c="the line 3782 has been heard (the Spybot leaves point 6), at most 70 s")]
    acts += library_walk()
    acts += [esc_until("trtSay['3791'] ~= nil", every=1, mx=170, mk="w1", c="the line 3791 has been heard (the mark w1), at most 170 s")]
    acts += tyrion_walk()
    return Step("Wait", "Wait: One follows the Spybot to the library until its walk ends, then walks back to Tyrion (SB4)", acts, [started_premise("sw"),
                E("use the time wisely", "chat", after="s2", before="w1", mn=1, quote="SB4: the Spybot says 3791 at the end of its walk (SAY_TYRIONA_4, `sc:1121`; benilla's text, unverified)")], timeout=300)


def card_attack_lost():
    st = attack_setup("Setup: One stands by Tyrion and his Spybot, both AI classes read (W2)")
    acc = attack_accept(False, hold=8)
    a = started_read("sx")
    # the hop goes to Roman's spawn point, not to Roman: `.go creature` follows the live unit and he wanders (w1-20261116-134609: One landed at
    # (-8713, 738), 360 yd from Tyrion's spot, outside the update square)
    a += [say(".gm on", "FALLBACK: the hop"), w(1),
          say(FB_FAR, "FALLBACK, the way out of the escort's reach: a hop to Roman's spawn point, 253 yd from Tyrion (a run through the city is more than "
                                                  "the runner's 150 yd walk and its line crosses roofs and canals; the walk is not the subject, being beyond 200 yd is)"), w(8)] + list(GM_OFF) + [w(2)]
    a += [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection"), w(0.5),
          mark("aw"), say(".gps", "FALLBACK, a GM read: One's place after the hop"), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s")]
    a += [lua("if not (trtGX and trtGY) then return 'sc aw noread' end local dx = math.abs(trtGX - (%.2f)) local dy = math.abs(trtGY - (%.2f)) "
              "local d = math.sqrt(dx * dx + dy * dy) local c = math.max(dx, dy) "
              "if d > 225 and c < 210 then return 'sc aw ok d=' .. string.format('%%.1f', d) .. ' c=' .. string.format('%%.1f', c) end "
              "return 'sc aw off d=' .. string.format('%%.1f', d) .. ' c=' .. string.format('%%.1f', c)" % TYR_AT,
              "One's distance from Tyrion's spot: over 225 yd (beyond the escort's 200 yd with the Spybot's first yards to spare), and under 210 yd along either axis "
              "(inside the 250 yd activation square, so the Spybot's cell is still updated)"), w(1), mark("awe")]
    a += [NO_TARGET, w(30)]
    away = Step("Away", "Away: One goes far beyond the escort's 200 yd and waits there: the Spybot's check finds him lost (SB7)", a,
                [started_premise("sx"),
                 E("sc aw ok", "lua", after="aw", before="awe", mn=1, premise=True,
                   quote="SB7: One stands more than 225 yd from Tyrion's spot after the hop (the Spybot is still within 20 yd of it: points 2-6 of its path) and less than 210 yd from it along either axis "
                         "(the Spybot's cell stays inside the server's update square of 250 yd); otherwise the lost check is not provoked and the step cannot be judged")],
                timeout=300)
    b = [mark("b0")] + hop(TYR_GUID, "FALLBACK: the hop back to Tyrion (a GM)") + list(GM_OFF) + [w(2), mark("bv")]
    # a GM sees a vanished unit (the lost check's DisappearAndDie hides it, `ScriptedEscortAI.cpp:336-353`): w2-20261116-032943 had the Spybot
    # `seen` at its spawn while One was still a GM after the hop and `gone` at the `.gm off`; the absence is read as a player, after it
    b += lread("sv", "TargetByName('%s', true) local h = UnitExists('target') and UnitName('target') == '%s' ClearTarget() return 'sc spy=' .. (h and 'here' or 'away')"
               % (esc(SPY), esc(SPY)), "whether One, a player again, sees the Spybot", wait=0.5)
    b += pick_unit(TYR) + [click(TYR_GUID, "the click on Tyrion: his dialog is the not-ready page"), w(1.5)]
    b += lread("gb", "return trtgossip('gb')", "the gossip page of Tyrion after the lost Spybot", wait=0.5)
    b += lread("av", "return trtavail('Attack')", "434 in his list", wait=0.5) + close_dialog()
    b += status_read("q", Q_TY, "434 after the lost check: the server's own state")
    b += gps_probe("gp")
    bchk = [started_premise("sx"),
            E("patient with me", "lua", after="gb", before="gbe", mn=1, quote="TY2: not ready: Tyrion's page is 2394 (\"patient with me\", benilla's text, unverified) after the lost Spybot"),
            E("sc avail=no", "lua", after="av", before="ave", mn=1, quote="TY2: and no quest is in his list"),
            E("sc spy=away", "lua", after="sv", before="sve", mn=1, quote="SB7: the Spybot is absent on One's return: One, a player again, finds no Spybot to select (it was reset home and vanished, `ScriptedEscortAI.cpp:308-325`)"),
            F("seen 8856 ", "wire", after="bv", before="gp", quote="SB7: and it does not come back while One stands there: no wire `seen 8856` from One's return as a player (a GM sees the vanished unit) before its 240 s respawn"),
            E("Quest ID: 434 - [FAILED]", "chat", after="q", before="qe", mn=1,
              quote="SB7: the lost check fails 434 (MODULE FIX 2 of SHEET 8.2: the escorts carry 434, so 434 is [FAILED] not [INCOMPLETE]); the fix is merged: expected green on both modes")]
    back = Step("Back", "Back: One returns to Tyrion: the Spybot is gone, his page asks for patience, 434 is failed (TY2, SB7)", b, bchk, timeout=150)
    r = [until("TargetByName('%s', true) return UnitExists('target') and UnitName('target') == '%s'" % (esc(SPY), esc(SPY)), every=1, mx=300, mk="bk",
               c="the Spybot is selected at its spawn (the mark bk), at most 300 s")]
    r += [w(1)] + pick_unit(TYR) + npcinfo("nf", "FALLBACK, a GM read (SB8): Tyrion's flags after the respawn")
    r += [lua("return trtabandon('%s')" % QT_TY, "One abandons the failed 434 so the next card starts clean"), w(1)]
    rchk = [started_premise("sx"),
            E("seen 8856 ", "wire", after="s4", before="bk", mn=1, quote="SB8: the Spybot respawns 240 s after the vanish: wire `seen 8856`"),
            E("npcFlags: 3.", "chat", after="nf", before="nfe", mn=1, quote="SB8: and Tyrion is a quest giver again (`npcFlags: 3.`)")]
    resp = Step("Respawn", "Respawn: the Spybot comes back and Tyrion is a quest giver again (SB8, TY6)", r, rchk, timeout=420)
    steps = finish(st, [acc, away, back, resp])
    add("sc-the-attack-lost", "The-Attack", "Stormwind City: One takes 434 and runs far away: the Spybot is lost, then it returns (TY2, TY3, TY6, SB7, SB8)",
        steps, 420, SETUP_WHY, {}, [ATTACK_HEAD + "This is the first card of the four. Measures W2, TY2, TY3, TY6, SB7, SB8 (SHEET 5: Setup; Accept; Away; Back; Respawn). "
            "The Away leg is a named FALLBACK `.go xyz` to Roman's spawn point (a citizen who wanders: `.go creature` would follow him), 253 yd north-west of Tyrion, with a `.gps` premise that One stands more than 225 yd from Tyrion's spot and less than 210 yd from it along either axis; "
            "then 30 s there (the lost check runs every 5 s). A farther spot fails: the server updates a creature only within a square of `Visibility.Distance.Continents` (250 yd on the lab worlds) "
            "around a player, so beyond it the Spybot stands frozen and is never lost. "
            "MODULE FIX 2 (merged with b369c3991, so Back is expected green on the C++ worlds; the rows copy it): the escorts carry 434, so the lost check fails it and `.quest status 434` reads \"[FAILED]\" on One's return; the SHEET's \"[INCOMPLETE]\" is not judged. "
            "ROWS: the rows package 20261118300000 writes Tyrion's, the Spybot's, Lescovar's and Marzon's scripts (D6-D8, D11), so every step is judged on both modes. "
            "SB9 (a group) is not played: the card is one player."],
        [373, 389, 391, 392, 393, 350, 2745, 2746], [Q_TY, 394])


def spybot_back_step(start_mk, why):
    """The Spybot respawns (240 s after its vanish at its path's end) and Tyrion is a quest giver again (the Spybot's Reset gives the flag back,
    `sc:932-951`); then One abandons 434 so the next card starts clean. The premise is the Spybot's absence at the step's start (it vanished at its
    path's end): a world with no escort keeps it standing, and a relog has emptied the Lua record the other premises read."""
    r = lread("sp", "TargetByName('%s', true) local h = UnitExists('target') and UnitName('target') == '%s' ClearTarget() return 'sc spy=' .. (h and 'here' or 'away')"
              % (esc(SPY), esc(SPY)), "whether the Spybot is away (vanished at its path's end)", wait=0.5)
    r += [until("TargetByName('%s', true) return UnitExists('target') and UnitName('target') == '%s'" % (esc(SPY), esc(SPY)), every=1, mx=300, mk="bk",
                c="the Spybot is selected at its spawn (the mark bk), at most 300 s")]
    r += [w(1)] + pick_unit(TYR) + npcinfo("nf", "FALLBACK, a GM read (SB8): Tyrion's flags after the respawn")
    r += [lua("return trtabandon('%s')" % QT_TY, "One abandons 434 (%s) so the next card starts clean" % why), w(1)]
    rchk = [E("sc spy=away", "lua", after="sp", before="spe", mn=1, premise=True,
              quote="SB6: the Spybot is away at the step's start (it vanished at its path's end); otherwise no escort ran on this world and the step cannot be judged"),
            E("seen 8856 ", "wire", after=start_mk, before="bk", mn=1, quote="SB8: the Spybot respawns 240 s after its vanish: wire `seen 8856`"),
            E("npcFlags: 3.", "chat", after="nf", before="nfe", mn=1, quote="TY6: and Tyrion is a quest giver again (`npcFlags: 3.`, the Spybot's Reset `sc:932-951`)")]
    return r, rchk


def card_attack_death():
    st = attack_setup("Setup: One stands by Tyrion and his Spybot, both AI classes read (W2)")
    acc = attack_accept(False)
    wait = spybot_wait()
    meet = meeting_step(True)
    y_acts, y_chk = attack_yell("")
    nl = "{ '%s', '%s' }" % (esc(MARZ), esc(LESC))
    d = started_read("sd") + y_acts
    d += [mark("k0"), lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtCmd = nil return 'sc fight armed'", "the fight counts start afresh"),
          A({"melee": True}, "One holds melee with the selected foe as a player does: turned to it and within reach"),
          until("trtfg(%s, nil) return (trtHL ~= nil and trtHL >= trtF0) or trtScOff == true" % nl, every=0.5, mx=60, mk="k1", face=True,
                c="One strikes Marzon or Lescovar after the yell: the swing starts only within 9.9 yd; the mark is One's first blow in the combat log; "
                  "a script that never started (trtScOff) ends it at once"),
          until("trtfg(%s, nil) return false" % nl, every=0.5, mx=8, face=True, c="One fights on for 4 s: both of them join (Lescovar's Aggro sets phase 13, `sc:692-701`)"),
          A({"melee": False}, "the melee hold ends"), w(0.5)]
    d += lread("lc", "TargetByName('%s', true) return 'sc lc=' .. ((UnitName('target') == '%s' and UnitAffectingCombat('target')) and 'yes' or 'no')" % (esc(LESC), esc(LESC)),
               "whether Lescovar is in the fight (phase 13 runs only after his Aggro)", wait=0.5)
    d += [SELF, w(0.5), mark("gd"),
          lua("if trtScOff then return 'sc god kept' end SendChatMessage('.god off', 'SAY') return 'sc god off sent'",
              "FALLBACK, a GM line on One himself: god mode off, or `.die` leaves One at 1 HP; not on a world where the escort never started (nothing to judge there)"), w(1),
          mark("dd"),
          lua("if trtScOff then return 'sc die skipped' end SendChatMessage('.die', 'SAY') return 'sc die sent'",
              "FALLBACK: One dies in the fight (a GM `.die`: the subject is the escort player's death, not the way to it); not on a world where the escort never started"), w(1)]
    d += lread("dz", "return 'sc dead=' .. (UnitIsDeadOrGhost('player') and 'yes' or 'no')", "One is dead", wait=0.5)
    # the client sends no SAY while its player is dead (i2-20261116-125724, w1-20261116-135700: no reply to `.quest status` or `.revive` after the death, and the
    # End step's `.npc info` unanswered); a whisper to himself still carries a GM command, so the revive goes first and the reads follow it
    d += [w(14), SELF, w(0.5),
          lua("SendChatMessage('.revive', 'WHISPER', nil, UnitName('player')) return 'sc revive sent'",
              "FALLBACK: One alive again where he fell (the corpse run is not the subject); whispered to himself, the dead client sends no SAY"), w(2)]
    d += status_read("q", Q_TY, "434 after the escort player's death: the server's own state")
    d += [say(".god on", "FALLBACK: god mode on again"), w(1)]
    dchk = [started_premise("sd")] + y_chk + [
        E("sc lc=yes", "lua", after="lc", before="lce", mn=1, premise=True,
          quote="item 3: Lescovar is in the fight before One dies (his Aggro set phase 13); otherwise the dead-player branch of phase 13 is not reached and the step cannot be judged"),
        E("Mode GOD : [OFF]", "chat", after="gd", before="dd", mn=1, premise=True, quote="item 3: One's god mode is off (the server's answer to `.god off`); otherwise `.die` cannot kill him and the step cannot be judged"),
        E("sc dead=yes", "lua", after="dz", before="dze", mn=1, premise=True, quote="item 3: One is dead after `.die`; otherwise cannot judge"),
        E("gone 1754 ", "wire", after="dd", before="q", mn=1,
          quote="the lost check finds the escort player dead once Lescovar is out of the fight: he is reset home and vanishes (`ScriptedEscortAI.cpp:308-325`, ResetEscort): "
                "wire `gone 1754` within 17 s of the death (to the status read after the revive)"),
        E("gone 1756 ", "wire", after="dd", before="q", mn=0, mx=6,
          quote="MODULE FIX 3 of SHEET 8.2 (merged): with the escort player dead, phase 13 respawns the two Royal Guards once, not on every map update (`sc:873-886`): "
                "at most six wire `gone 1756` in the 17 s after the death (two for phase 13's one respawn, two for Marzon's despawn at his 60 s summon timer, `sc:798`, two to spare; "
                "before the fix a pair every update until the lost check, tens); the fix is merged: expected green on both modes"),
        E("Quest ID: 434 - [FAILED]", "chat", after="q", before="qe", mn=1,
          quote="MODULE FIXES 2 and 4 of SHEET 8.2 (merged): the lost check calls Lescovar's JustDied, which calls the escort base (fix 4), and the escort carries 434 (fix 2), "
                "so 434 is [FAILED]; both are merged: expected green on both modes")]
    death = Step("Death", "Death: One strikes after the yell and dies in the fight: the guards come back once, Lescovar is reset, 434 is failed (items 2, 3, 4)", d, dchk, timeout=240)
    r, rchk = spybot_back_step("s5", "the failed quest")
    end = Step("End", "End: the Spybot comes back and Tyrion is a quest giver again (SB8, TY6)", r, rchk, timeout=420)
    steps = finish(st, [acc, wait, meet, death, end])
    add("sc-the-attack-death", "The-Attack", "Stormwind City: One takes 434 and dies in the fight: the guards, Lescovar's reset and the failed quest (TY3, TY6, GL5, SB8, items 2-4)",
        steps, 460, SETUP_WHY, {},
        [ATTACK_HEAD + "This is the second card of the four. Measures W2, TY3, TY6, GL3-GL5, SB4, SB8 and the module fixes 2, 3 and 4 (SHEET 5: Setup; Accept; Wait; Meeting; Death; End). "
         "One walks the Spybot's own legs to the library after its 3782 and back to Tyrion's spot after its 3791: the point 18 lines are says (40 yd) and Tyrion's spot is 93 yd from point 18. One strikes after the yell, fights for 4 s, then dies by a FALLBACK `.die` (god mode off first); a `.revive` whispered to himself 14 s later (the dead client sends no SAY), then the reads. "
         "MODULE FIX 3 (merged with b369c3991; the rows copy it): with the escort player dead, phase 13 respawns the two Royal Guards once: "
         "at most six wire `gone 1756` in the 15 s after the death (Marzon's despawn respawns them once more), where the update loop before the fix gave tens. "
         "MODULE FIXES 2 and 4 (merged with b369c3991, so Death is expected green on the C++ worlds; the rows copy them): the lost check's JustDied reaches the escort base and the escort carries 434, "
         "so `.quest status 434` reads \"[FAILED]\". "
         "A lab check: whether a ForcedDespawn and a Respawn in one update reach the benilla client as a `gone` line; if today's C++ reads none, item 3's clause is blind and needs another read. "
         "ROWS: the rows package 20261118300000 writes Tyrion's, the Spybot's, Lescovar's and Marzon's scripts (D6-D8, D11), so every step is judged on both modes."],
        [373, 389, 391, 392, 393, 350, 2745, 2746], [Q_TY, 394],
        god_off="the lead's death in the Lescovar fight is the subject of the Death step (module items 2, 3 and 4: the escort player dead); god mode goes on again after the revive")


# ==== sc-master-wood
def wood_dist(tag):
    a = gps_read(tag + "w", WOOD, "FALLBACK, a GM read: Master Wood's place")
    a += [lua("trtWX = trtGX trtWY = trtGY trtGX = nil trtGY = nil TargetUnit('player') return 'sc wood read'"), w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's own place"),
          until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
          lua("if not (trtGX and trtWX) then return 'sc %s noread' end local d = math.sqrt((trtGX - trtWX) ^ 2 + (trtGY - trtWY) ^ 2) "
              "if d < 3 then return 'sc %s near d=' .. string.format('%%.1f', d) end if d > 6 then return 'sc %s far d=' .. string.format('%%.1f', d) end "
              "return 'sc %s mid d=' .. string.format('%%.1f', d)" % (tag, tag, tag, tag), "the distance between One and Master Wood: near under 3 yd, far over 6 yd"),
          w(1), mark(tag + "e")]
    return a


def card_wood():
    acts, chk = sc_setup("", WOOD_GUID, "FALLBACK, setup: the hop to Master Wood (no game_tele names the place; the subject is the NPC, not the walk to it)", WOOD, CLS_WOOD, WOOD, "")
    acts += aiinfo_read("Master Wood (the world proof)")
    chk += aiinfo_checks(CLS_WOOD, "Master Wood", "CreatureEventAI, the ai_name of the rows package 20261118300000")
    acts += [clear_target(), w(0.5)]
    acts += legs((WOOD_OFF, "One steps 8 yd out in front of Master Wood, down his three steps onto the street (open sky, a line of sight to him): "
                            "the charge of the fifth /rude then has a distance to cover"))
    acts += walk_fallback("wo", WOOD_OFF[0], WOOD_OFF[1], FB_WOOD_OFF, 2, "the walk did not bring One within 2 yd of the stand point: the stand by `.go xyz`")
    acts += wood_dist("d0")
    chk.append(E("sc d0 far", "lua", after="d0", before="d0e", mn=1, premise=True,
                 quote="MW5: One stands more than 6 yd from Master Wood before the rudes, so the charge has a distance to cover; otherwise the charge cannot be told from standing and the card cannot be judged"))
    setup = finish_setup(acts, chk, "Setup", "Setup: One stands 8 yd in front of Master Wood, his AI class read (W2)")
    rude = []
    rchk = []
    for i, (kw, row, txt) in enumerate([(None, None, None), ("go medieval on you", "MW1", "1403"), ("beat some manners", "MW2", "1404"), ("You're pushing it", "MW3", "1402")][1:], 1):
        rude += [mark("r%d" % i), lua("TargetByName('%s', true) DoEmote('RUDE') return 'sc rude %d'" % (esc(WOOD), i), "One is rude to Master Wood (the emote /rude, number %d)" % i), w(4)]
        rchk.append(E(kw, "chat", after="r%d" % i, within=2, mn=1, quote="%s: /rude %d: he says %s \"%s\" within 2 s (benilla's text, unverified)" % (row, i, txt, kw)))
    rude += [mark("r4"), lua("TargetByName('%s', true) DoEmote('RUDE') return 'sc rude 4'" % esc(WOOD), "One is rude to Master Wood (the emote /rude, number 4)"), w(1.5)]
    rude += gps_probe("gp")
    rude += [mark("r5"), lua("TargetByName('%s', true) DoEmote('RUDE') return 'sc rude 5'" % esc(WOOD), "One is rude to Master Wood (the emote /rude, number 5): he charges"), w(3)]
    rude += wood_dist("d5")
    rchk += [F("go medieval on you", "chat", any_=["beat some manners", "You're pushing it"], after="r4", before="r5",
               quote="MW4: /rude 4: he says nothing (a `.gps` reply is inside the window)"),
             F("move 8383 ", "wire", after="r5", within=2,
               quote="MW5: /rude 5: he charges the player, and the core finds no path from his spot to One's: no wire move of 8383 within 2 s of r5 "
                     "(`MotionMaster.cpp:878-884` MoveCharge; `PointMovementGenerator.cpp:231-236` returns on PATHFIND_NOPATH without a spline; both C++ runs of the round show no move)"),
             E("attack start by 8383 on player", "wire", after="r5", within=2, mn=1,
               quote="MW5: the charge ends in his attack at once: a wire `attack start by 8383 on player` within 2 s of r5 (`fix:1315` MoveCharge with the attack on, `PointMovementGenerator.cpp:248-262`; rows: the same, MOVEMENT 20 type 17, D10)"),
             E("sc d5 far", "lua", after="d5", before="d5e", mn=1, quote="MW5: and he stays at his spot: more than 6 yd from One 3 s later (the charge had no path)")]
    rude_step = Step("Rude", "Rude: One is rude to Master Wood five times: three answers, a silence, a charge that finds no path (MW1-MW5)", rude, rchk, timeout=150)
    em = lread("wa", "return 'sc wood=' .. ((trtSay['1403'] ~= nil) and 'answers' or 'silent')", "whether Master Wood answered the first /rude (his script runs)", wait=0.5)
    em += [lua("TargetByName('%s', true) return 'sc wood sel'" % esc(WOOD)), w(0.5)]
    echk = [E("sc wood=answers", "lua", after="wa", before="wae", mn=1, premise=True,
              quote="MW1: Master Wood answered the first /rude (his script runs on this world); otherwise his emote answers are not his script's and the step cannot be judged")]
    for i, (emo, row) in enumerate([("WAVE", "wave"), ("BOW", "bow"), ("SALUTE", "salute"), ("FLEX", "flex")], 1):
        em += [mark("e%d" % i), lua("DoEmote('%s') return 'sc emote %s'" % (emo, emo.lower()), "One does /%s at Master Wood" % row), w(2)] + shot("e%ds" % i, "MW7: Master Wood's answer to /%s (by eyes)" % row) + [w(2)]
        echk.append(EYES("e%ds" % i, "MW7: Master Wood answers /%s with his animation (read by eyes; the wire's emote reads depend on open check 7.3)" % row))
    emote = Step("Emotes", "Emotes: One waves, bows, salutes and flexes: the shots show Master Wood's answers (MW7)", em, echk, timeout=120)
    steps = finish(setup, [rude_step, emote])
    add("sc-master-wood", "Master-Wood", "Stormwind City: One is rude to Master Wood and greets him with the emotes (MW1-MW5, MW7)",
        steps, 90, SETUP_WHY, {}, [
            "Lead faction: One (Alliance): he answers only the Alliance. Measures W2, MW1-MW5, MW7 (by shot) (SHEET 5: Setup; Rude; Emotes). "
            "One stands 8 yd in front of him (a walk down his steps, the `.go xyz` as the named FALLBACK; a `.gps` premise that the distance is over 6 yd), "
            "so a charge with a path would be a move of Master Wood that ends near One. "
            "The fourth /rude is silent: its forbid is green on both worlds (a `.gps` reply sits inside the window). "
            "ROWS: the rows package 20261118300000 writes his script (D9) and his charge as the C++ one (D10, MoveCharge), so every step is judged on both modes. MW5 AS THE C++ DOES IT: both C++ runs of the round (w2-20261116-034014, i2-20261116-071210) show the charge's attack start 0.08 s after the fifth /rude and no wire move of 8383 (d5 read 7.9 and 8.0 yd, no blow of his). The core finds no path for the charge: `PointMovementGenerator.cpp:231-236` returns on PATHFIND_NOPATH without a spline, and its finalize (`PointMovementGenerator.cpp:248-262`) starts the attack at once; the `.gps` reads show the terrain above the city's floor at both spots (GroundZ 124.07 over FloorZ 101.02 at One's, 115.09 over 103.11 at his). This is the core's path finding over the map's data, not the module (`fix:1315` asks for the charge right) and not the card, and the rows charge by the same MoveCharge. So Rude judges what the C++ does: the attack start, no move, and Master Wood still more than 6 yd away 3 s later. If the map's path data change and the charge finds its path, the move forbid and the far read go red on both modes: that is the cue to judge the move again (a wire move of 8383 and One within 3 yd). "
            "MW6 (does the charge swing at the player) is named here only. "
            "Item 8 (MW9: the rude count is his, shared by every player and kept until his reset) needs a second player and is named here only; "
            "a run aborted between the first and the fifth /rude leaves the count raised until he resets: the answers of the next run then shift (a lab note)."],
        [], [])

# ==== the cards' common parts
SETUP_WHY = "the fixed cost of the run: the hop to the subject (no game_tele names the place), god mode, the premises and the world proof"
TRASH = {c: ("n/a", "no trash is cleared: the subjects stand in Stormwind City's streets and rooms and every fight of the card is its subject; a guard or a citizen near the place does not join the fights (the city's guards are friendly to One)")
         for c in ("sc-bartleby", "sc-dashel", "sc-katrana", "sc-master-wood")}
for _c in ("sc-the-attack", "sc-the-attack-idle", "sc-the-attack-lost", "sc-the-attack-death"):
    TRASH[_c] = ("n/a", "the Attack's own units (Tyrion, the Spybot, Lescovar, Marzon, the Royal Guards) are its subject; the guards are sent away by the script itself and nothing else stands in the library; nothing is cleared")
HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-stormwind-city loaded) and on a rows world (rows run: i3 / w1, the module not loaded and the rows update 20261118300000 applied). "
    "The world picks the mode; the card neither cleans nor switches it, and the Setup records the subject's AI class as the world proof (W2). "
    "`depends` holds the module, the harness crate and the rows update 20261118300000. "
    "Quote keys: BA / DS / KP / TY / SB / GL / MW / W = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2. A module defect a player can see gets a module fix and the rows copy it; the cards judge the FIXED behaviour, "
    "so a step that meets such a defect was red on the C++ worlds until the fix landed; the module fix (b369c3991, merged into fork/1181dev) is in, so the steps that judged its items are expected green now, and no card carries an `expect_fail`. `fix:N` is the line N of `src/stormwind_city.cpp` at that fix; `sc:N` is the SHEET's base. The rows package 20261118300000 writes every scripted unit of the module (D1-D11), so every step is judged on both modes. Timing: the rows run each C++ wait one world tick late (D12, a core matter); every timed window keeps at least one world tick of slack over the C++ value. The four divergences the rows review leaves are not judged, each for its reason: a charmed player's credit for Bartleby (One is never charmed); Tyrion's quest list while the Spybot is dead (sc-the-attack-lost reads his list only with 434 failed in One's log, which neither mode offers); ASSIST_UNIT's 40 yd (Marzon joins Lescovar's fight from farther only; the Kill step fights both at reach); a guard pulled beyond 40 yd before the Spybot's first check (no card pulls a guard). "
    "A defect no player can meet and a crash-class defect (a raw pointer kept across a timer) are named in the prose and no step judges them. "
    "A card's quest is absent before the run (the harness's quests_absent). Setup is the shortest legal way to the subject: hops, god mode, the premises and the AI read; the accepts, the fights, the clicks and the turn-ins are a player's, GM off. "
    "A quest's server state is read by `.quest status`; the client's gossip, quest and monster texts are benilla's and unverified until a first run records them, so every text is a tolerant substring. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s. Every window hangs on a mark set inside its own step; no step waits on a line one mode may never produce (the waits are `until`s with a maximum). "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. ")

CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, expect_fail, header, rewarded, absent):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.expect_fail, self.header = setup_why, expect_fail, header
        self.rewarded, self.absent = rewarded, absent
        self.trash, self.trash_why = TRASH[cid]
        self.party = "One"
        self.timeout = timeout_of(est) + (EVENT_WAIT + SPY_WAIT if cid.startswith("sc-the-attack") else 0)
        self.god_off = None


def add(cid, group, title, steps, est, setup_why, expect_fail, header, rewarded, absent, god_off=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, expect_fail, header, rewarded, absent))
    CARDS[-1].god_off = god_off


ROWS_UPDATES = ["rows:20261118300000"]
ROWS_UPDATES_BY_CARD = {"sc-the-attack": ["rows:20261118440000"], "sc-the-attack-death": ["rows:20261118440000"], "sc-the-attack-idle": ["rows:20261118440000"], "sc-the-attack-lost": ["rows:20261118440000"], "sc-dashel": ["rows:20261118440000"]}  # a later rows update read only by these cards


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Stormwind-City/sc_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Stormwind-City/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-zone-stormwind-city loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the quest dialogs, the gossip, the fights and the turn-in; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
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
    if c.god_off:
        L.append('god_off_reason = %s' % jstr(c.god_off))
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-stormwind-city"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sc"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Stormwind City"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-stormwind-city/",')
    L.append("]")
    L.append('dungeon = "Stormwind City"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-stormwind-city/", "trt:crates/trt/"] + ROWS_UPDATES + ROWS_UPDATES_BY_CARD.get(c.cid, []):
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % c.party)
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


def main():
    card_bartleby()
    card_dashel()
    card_katrana()
    card_attack_lost()
    card_attack_death()
    card_attack_idle()
    card_attack()
    card_wood()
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
