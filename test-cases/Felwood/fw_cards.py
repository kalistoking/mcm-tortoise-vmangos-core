import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Felwood/fw_cards.py"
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






# ==== Tanaris pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)


# ==== Felwood pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "fw_floor.tsv"), "test-cases/Felwood/fw_cards.py", check=CHECK_ONLY)

TXT = {  # the monster-say record: a plain part of each text (benilla's client: unverified); the keys are the script_texts ids without the leading -1000000 / -1001000
    "566": "wide berth", "567": "BOW DOWN TO THE ALMIGHTY", "568": "rolls on the floor laughing", "569": "an idiot", "570": "Death by chicken",
    "1148": "find my equipment", "1149": "all these candles", "1150": "Over there", "1151": "will not stop me from escaping", "1152": "golden lasso",
    "1153": "DEMON DOGS", "1154": "Fresh air at last", "1155": "BETRAYER", "1156": "Trey? TREY", "1157": "kept me in the cell", "1158": "This is all my fault",
    "1159": "help me to get through this cursed forest", "1160": "end its misery", "1161": "corruption of the fel has not left",
    "1162": "taint of corruption upon this", "1163": "fight against my own kind", "1164": "Ashenvale lies down this path", "1165": "something strange",
    "1166": "form has now changed", "1167": "my spirit will finally be at peace",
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
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'ts say' .. k .. '=none' end if not b then return 'ts say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'ts say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'ts say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtyes(k) return 'ts said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') .. ' n=' .. tostring(trtCnt[k] or 0) end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'ts q=complete' elseif d == -1 then return 'ts q=failed' end return 'ts q=open' end end return 'ts q=absent' end "
    # the done objectives of the quest by its title: 'ts obj done=<n> of <m>' with the objective texts (a record)
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local n = GetNumQuestLeaderBoards() local d = 0 local s = '' for j = 1, n do local tx, ty, dn = GetQuestLogLeaderBoard(j) if dn then d = d + 1 end "
    "s = s .. ' [' .. tostring(tx) .. ']' end return 'ts obj done=' .. d .. ' of ' .. n .. s end end return 'ts obj none' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'ts unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'ts unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'ts unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'ts dlg=' .. tostring(t) end "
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
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'ts use=' .. id end end end return 'ts use=none' end "
    # the gossip as One sees it: the number of options (GetGossipOptions gives two values per option) and the first text; the frame's state
    "function trtgos() local a = { GetGossipOptions() } return 'ts gos n=' .. (table.getn(a) / 2) .. ' [' .. tostring(a[1]) .. ']' end "
    "function trtframe() return 'ts gframe=' .. ((GossipFrame and GossipFrame:IsShown()) and 'shown' or 'closed') end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'ts loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'ts loot=' .. n end "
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
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 trtGdN = 0 return 'ts helpers'")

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
    """`.gps` on the selected unit (it answers with the unit's own place), its distance (2D) to a point as 'ts <tag> ok|off'; with `lo` the distance
    must lie between `lo` and `near`."""
    ok = "d <= %d" % near if lo is None else "d <= %d and d >= %d" % (near, lo)
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY) then return 'ts %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if %s then return 'ts %s ok d=' .. string.format('%%.1f', d) end return 'ts %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, ok, tag, tag), what),
            w(1), mark(tag + "e")]


def from_point(tag, x, y, why):
    """The lead's distance to a point (2D) as trtD, read by `.gps` on himself (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the lead's own place: the `.gps` reads the selection, him"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the lead's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'ts %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'ts %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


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
        lua("trtNc = 0 return 'ts near armed'", "the follow's tick count starts afresh"),
        until("return trtnear(5, '%s')" % esc(name), every=0.5, mx=80,
              c="the lead follows %s%s (FollowUnit, a player's) until he has been within 9.9 yd of him for five ticks in a row (2 s of follow: the client's "
                "service range is 5.56 yd), at most 40 s" % (name, what)),
        A({"click": click_target}, click_c), w(1)]


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring the lead there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'ts %s=fallback' end return 'ts %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


def P_FLAG(text, tag, quote):
    return E(text, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote=quote)


def setup_open(lead, text_hop, hop, what, clear=True):
    """The first part of every Setup: GM on, the helpers, god mode, the hop, the clear of the hostiles by the subject, the world's AoE count read."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TS, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and fight ticks"),
            lua("return trtwatch()", "the monster-say record, the deaths and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(hop, "FALLBACK, setup: the one hop to %s" % what), w(8)]
    if clear:
        acts += [say(".aoedamage 20000 30", "FALLBACK, setup: the clear of the hostiles within 30 yd of the subject's ground (the player's valid targets only: the "
                                            "subject is friendly); the count is recorded"), w(1),
                 lua("trtAoeN = 1 return 'ts setup aoe=' .. trtAoeN", "a record, not judged: the Setup's `.aoedamage` count"), w(1)]
    return acts


def clear_gm_off(radius, why):
    """The Setup's clear sent with GM off (after GM_OFF): GM mode changes the reactions the blow reads, so the player's valid targets are taken as a
    player's. The count is recorded."""
    return [say(".aoedamage 20000 %d" % radius, "FALLBACK, setup: the clear of the hostiles within %d yd of the subject's ground, GM off (the player's valid targets "
                                                "only: the subject is friendly); %s; the count is recorded" % (radius, why)), w(1),
            lua("trtAoeN = 1 return 'ts setup aoe=' .. trtAoeN", "a record, not judged: the Setup's `.aoedamage` count"), w(1)]




# The Felwood additions to the helpers: the gossip as the client shows it (the page's text, the options and the quest list apart), the option by its text,
# the escort's tick (the escort by either of its names, a foe of hers the lead's), the order of two lines.
LUA_EXTRA = (
    "function trtgt() return 'fw text=' .. tostring(GetGossipText and GetGossipText() or 'none') end "
    "function trtgo() if not (GossipFrame and GossipFrame:IsShown()) then return 'fw opts n=0 frame=closed' end local a = { GetGossipOptions() } local s = '' "
    "for i = 1, table.getn(a), 2 do s = s .. '[' .. tostring(a[i]) .. ']' end return 'fw opts n=' .. (table.getn(a) / 2) .. ' ' .. s end "
    "function trtgq() if not (GossipFrame and GossipFrame:IsShown()) then return 'fw avq n=0 frame=closed' end local a = { GetGossipAvailableQuests() } local s = '' "
    "for i = 1, table.getn(a), 2 do s = s .. '[' .. tostring(a[i]) .. ']' end return 'fw avq n=' .. (table.getn(a) / 2) .. ' ' .. s end "
    "function trtgsel(t) local a = { GetGossipOptions() } for i = 1, table.getn(a), 2 do if string.find(tostring(a[i]), t, 1, true) then "
    "SelectGossipOption((i + 1) / 2) return 'fw sel=' .. t end end return 'fw sel=none' end "
    # the first hearing of line a came before that of line b
    "function trtbefore(a, b) if not (trtSay[a] and trtSay[b]) then return 'fw order ' .. a .. '<' .. b .. '=unknown' end "
    "if trtSay[a] <= trtSay[b] then return 'fw order ' .. a .. '<' .. b .. '=ok' end return 'fw order ' .. a .. '<' .. b .. '=off' end "
    # one tick of an escort's lead (the escort's names in trtEn, the escort by either of them: the client matches a unit by its guid's entry, so a creature changed
    # by UpdateEntry is picked by the old name too): the escort followed; when she is in combat the lead takes her target (AssistUnit), follows it where the client
    # allows and starts the swing once per target, only within 9.9 yd (never with ns: a foe still running in is beyond reach); the lab's FALLBACK blow
    # (`.aoedamage 20000 30`, the player's valid targets only: the escort is friendly) `aoe` seconds into a foe's fight, or at the clock trtAoeAt, at most once in
    # 5 s, counted in trtAoeN; the fights in trtDN. Always false: the caller's condition ends the wait
    "function trtke(df, aoe, ns) local function mine() local n = UnitName('target') if not n then return false end for _, m in ipairs(trtEn) do if n == m then return true end end return false end "
    "if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then FollowUnit('target') "
    "if not ns and not trtDs and CheckInteractDistance('target', 3) then trtDs = true AttackTarget() end "
    "if ((aoe and GetTime() - (trtDf0 or GetTime()) >= aoe) or (trtAoeAt and GetTime() >= trtAoeAt)) and GetTime() - (trtAoe or 0) >= 5 then "
    "trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 SendChatMessage('.aoedamage 20000 30', 'SAY') end return false end trtDf = nil trtDs = nil end "
    "if not mine() then for _, m in ipairs(trtEn) do TargetByName(m, true) if mine() then break end end return false end "
    "if UnitHealth('target') <= 0 then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0) then TargetNearestEnemy() end "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and UnitAffectingCombat('target') then "
    "trtDf = true trtDf0 = GetTime() trtDs = nil trtDN = (trtDN or 0) + 1 FollowUnit('target') return false end "
    "for _, m in ipairs(trtEn) do TargetByName(m, true) if mine() then break end end end "
    "FollowUnit('target') return false end "
    "trtEn = {} trtDN = 0 ")
LUA_TS = LUA_TS.replace("return 'ts helpers'", LUA_EXTRA + "return 'fw helpers'")

# The escort's tick for a lead that keeps by her (Arko'narin's escort, defined in its Walk step over the shared one): the client refuses to follow a foe
# (ERR_INVALID_FOLLOW_TARGET, a followee must be friendly), so a lead whose foe of hers is beyond the swing's 9.9 yd selects her again, follows her and
# takes her target back (AssistUnit); beyond reach `go_after` s in a row (never with ns: a foe still running in), the FALLBACK hop `.go creature <guid>`
# to her live spot, at most once in 10 s, counted in trtKgN. Her corpse ends the escort: trtMv false ends every wait (the steps' premise reads it too).
# trtalive() reads the selected unit after a pick: 'fw she=alive', 'fw she=dead' (trtMv false) or 'fw she=unseen'.
def keep_lua(guid, go_after=6):
    return (
        "function trtke(df, aoe, ns) local function mine() local n = UnitName('target') if not n then return false end for _, m in ipairs(trtEn) do if n == m then return true end end return false end "
        "if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then "
        "if CheckInteractDistance('target', 3) then trtFar = nil else trtFar = trtFar or GetTime() "
        "for _, m in ipairs(trtEn) do TargetByName(m, true) if mine() then break end end "
        "if mine() and not UnitIsDead('target') then "
        "if not ns and GetTime() - trtFar >= %d and GetTime() - (trtKg or 0) >= 10 then trtKg = GetTime() trtKgN = (trtKgN or 0) + 1 SendChatMessage('.go creature %d', 'SAY') end "
        "FollowUnit('target') AssistUnit('target') end end "
        "if not ns and not trtDs and UnitCanAttack('player', 'target') and CheckInteractDistance('target', 3) then trtDs = true AttackTarget() end "
        "if ((aoe and GetTime() - (trtDf0 or GetTime()) >= aoe) or (trtAoeAt and GetTime() >= trtAoeAt)) and GetTime() - (trtAoe or 0) >= 5 then "
        "trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 SendChatMessage('.aoedamage 20000 30', 'SAY') end return false end trtDf = nil trtDs = nil trtFar = nil end "
        "if not mine() then for _, m in ipairs(trtEn) do TargetByName(m, true) if mine() then break end end return false end "
        "if UnitIsDead('target') then trtMv = false return false end "
        "if UnitHealth('target') <= 0 then return false end "
        "if df and UnitAffectingCombat('target') then FollowUnit('target') AssistUnit('target') "
        "if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0) then TargetNearestEnemy() end "
        "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and UnitAffectingCombat('target') then "
        "trtDf = true trtDf0 = GetTime() trtDs = nil trtFar = nil trtDN = (trtDN or 0) + 1 return false end "
        "for _, m in ipairs(trtEn) do TargetByName(m, true) if mine() then break end end end "
        "FollowUnit('target') return false end "
        "function trtalive() local n = UnitName('target') local hit = false if n then for _, m in ipairs(trtEn) do if n == m then hit = true end end end "
        "if not hit then return 'fw she=unseen' end if UnitIsDead('target') then trtMv = false return 'fw she=dead' end return 'fw she=alive' end "
        "trtFar = nil trtKg = nil trtKgN = 0 " % (go_after, guid))

# ---------------------------------------------------------------------------------------------------------------------------------------- the subjects
LEAD = "One"
ORKO = "Orko"
SILV_G, SILV = 39091, "Arathandris Silversky"
MAYB_G, MAYB = 39092, "Maybess Riverbreeze"
NIBY_G, NIBY_E, NIBY = 39106, 14469, "Niby the Almighty"
IMPSY = "Impsy"
COOZE_G, COOZE_E, COOZE = 39300, 7086, "Cursed Ooze"
TOOZE_G, TOOZE_E, TOOZE = 39426, 7092, "Tainted Ooze"
ARKO_G, ARKO_E, ARKO, ARKO2 = 40428, 11016, "Captured Arko'narin", "Arko'narin"
ARKO2_E = 11018
LEGION_E, LEGION = 9862, "Jaedenar Legionnaire"
TREY_E, TREY = 11141, "Spirit of Trey Lightforge"
AREI_E, AREI = 9598, "Arei"
STOMPER_E, WANDERER_E = 7139, 7138
FOCUS_G = 99880
PLANT_G, PLANT_E, CLEAN_E = 48943, 164886, 164882
Q_BEACON_A, Q_BEACON_H, Q_NIBY, Q_PLANT, Q_ARKO, Q_AREI = 4101, 4102, 7603, 4113, 5203, 4261
QT_BEACON, QT_NIBY, QT_ARKO, QT_AREI, QT_PLANT = "Cleansing Felwood", "Kroshius' Infernal Core", "Rescue From Jaedenar", "Ancient Spirit", "Corrupted Songflower"
ARKO_AT = (5007.17, -440.19)
AWAY = FLOOR.go(1, 4880.0, -390.0, 352.0, "outside the cave under Jaedenar, 136 yd from Arko'narin's cage (beyond the escort's 100 yd)")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-felwood loaded) and on a rows world (rows run: i3 / w1, the module not loaded: the rows "
    "package for Felwood, update 20261118130000, plays the druids, the plants, the oozes, the escorts and Niby). The world picks the "
    "mode; the card neither cleans nor switches it. Quote keys: fw = modules/mod-zone-felwood/src/felwood.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, swp = "
    "script_waypoint 11016 / 9598, cai = src/game/AI/CreatureAI.cpp, pl = src/game/Objects/Player.cpp, go = src/game/Objects/GameObject.cpp, qr / w0507 / w0510 / "
    "u1020 = the quest relations and the dated world updates; the rows of SHEET 1 (RS, NB, OZ, AK, AR, CP, Q, W, D) are cited in the quotes. Setup is the shortest "
    "legal way to the subject (the hop, god mode, the premises, the clears, the items); the clicks, the dialogs, the walks, the follows, the fights, the uses and the "
    "turn-ins are a player's, GM off. A quest's server state is read by `.quest status` (never `.quest complete` as a premise). The speakers' lines and the gossip "
    "pages as benilla shows them are unverified until a first run, so the monster-say record and the page reads match a plain part of each text, and every gossip read "
    "records the page's whole text. A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not and the client drops it at "
    "the next visibility pass, `go:1278-1284`). Every window hangs on a mark set inside its own step; a chat forbid has a chat line inside its window. Do not run "
    "between 02:00 and 03:00: event 152 makes map-0 console errors. The fights: a swing starts only within 9.9 yd (the lead walks in to melee reach first) and again "
    "while no blow has been read for 4 s; the lab's FALLBACK blow `.aoedamage` is named where it stands and its count is recorded; deaths are the combat log's "
    "\"X dies.\" lines only. No KNOWN FAILS: the rows (update 20261118130000) play the subject on i3 / w1, so every step is judged on both modes; a rows step whose "
    "premise fails is cannot-judge, not red. The module fixes are in the module (fork/1181dev d8b11a3de, live on i1 / i2 / w2 from build d227e529; a world on the old module goes red there): a summon of Arei that "
    "leaves alive counts once, as a death (SHEET AR15, DECISIONS item 1; no player way meets it, so no card step judges it and it stays recorded), and Arei says "
    "-1001164 whether or not Wither Strike is cast (AR11, item 2): the fw-arei step \"Ashenvale\" judges it on both modes, never expect-failed. "
    "Open and recorded only: AK6, AK10, AK17-AK22, AR6, AR7, AR15, AR16, CP4, CP5, CP7, CP8, the area trigger 3587 (AT1, AT2: no Hunter seat) and the module "
    "defects 4-11 of the SHEET. 4261 carries the event flag on both modes (the world update 20261118150000; the boot already set it from the rows' explored step): it is "
    "incomplete at the accept and completes at the escort's end (AR4). No old card covers this module. "
    "`depends` holds the module, the runner and the rows updates 20261118130000, 20261118150000 and 20261118180000.")
SETUP_WHY = "the fixed cost of a run: the hop to the subject, god mode, the premises and the world proof"
ROWS_AI = "CreatureEventAI from the rows package (update 20261118130000); NullCreatureAI or AggressorAI from the template (ai_name '') on a world without it"
# Niby has no EventAI on a rows world (his show is 7603's end script) and faction 35 is neutral to all, so the core picks ReactorAI
# (`ReactorAI::Permissible`, `CreatureAISelector.cpp:80-98`; w1-20261115-183417 "AIName:  -  (class ReactorAI) ScriptName: npc_niby_the_almighty")
CLS_NIBY = ("npc_niby_the_almightyAI", ["ReactorAI", "NullCreatureAI", "AggressorAI", "CreatureEventAI"])
CLS_COOZE = ("npc_cursed_oozeAI", ["CreatureEventAI", "AggressorAI"])
CLS_TOOZE = ("npc_tainted_oozeAI", ["CreatureEventAI", "AggressorAI"])
CLS_ARKO = ("npc_captured_arkonarinAI", ["NullCreatureAI", "AggressorAI", "CreatureEventAI"])
CLS_AREI = ("npc_areiAI", ["NullCreatureAI", "AggressorAI", "CreatureEventAI"])


def unit_ok(tag, name, why, near=True):
    return E("ts unit=ok" + (" near" if near else ""), "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s: alive%s; otherwise an earlier run's fight, a corpse or a despawn is there and the card cannot be judged" % (why, ", within 11 yd of the lead (3D)" if near else ""))


def gossip_read(tag, what):
    """The gossip as the lead sees it: the page's whole text (a record, matched tolerantly), the options, the quest list. Marks: tag .. tag+o (text), tag+o .. tag+p
    (options), tag+p .. tag+e (quests)."""
    return [mark(tag), lua("return trtgt()", "%s: the page's text" % what), w(0.5), mark(tag + "o"), lua("return trtgo()", "%s: the options (two values each)" % what), w(0.5),
            mark(tag + "p"), lua("return trtgq()", "%s: the quests on offer (two values each)" % what), w(0.5), mark(tag + "e")]


def say_read(tag, parts, what):
    """One lua read of the say record: every part is (key, lo, hi, base) -> 'ts say<key>=ok|off|none' judged against the clock `base` (Lua text)."""
    code = " .. ' ' .. ".join("trtsayat('%s', %s, %g, %g)" % (k, b, lo, hi) for (k, lo, hi, b) in parts)
    return lread(tag, "return " + code, what)


def moved_read(tag, name, x, y, mind, what):
    """Whether the escort has moved: `.gps` on her, her distance (2D) from her spawn; trtMv is true when it is at least `mind` yd (a world with neither the module nor the rows: she stands)."""
    return pick_unit(name, mx=8) + [
        lua("trtGX = nil trtGY = nil trtGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark(tag),
        say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
        lua("if not (trtGX and trtGY) then trtMv = false return 'fw %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) trtMv = d >= %d "
            "if trtMv then return 'fw %s moved d=' .. string.format('%%.1f', d) end return 'fw %s still d=' .. string.format('%%.1f', d)" % (tag, x, y, mind, tag, tag), what),
        w(1), mark(tag + "e")]


def moved_ok(tag, who):
    return E("fw %s moved" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s has moved from her spawn by the read of the Walk step; otherwise (a world with neither the module nor the rows: no escort, she stands) there is nothing to follow and the step cannot be judged" % who)


def esc_arm(names, extra=""):
    return lua("trtEn = { %s } trtDf = nil trtDs = nil trtAoeAt = nil trtAoeN = 0 trtSwN = 0 trtDieN = 0 trtDN = 0 trtDie = {} %sreturn 'fw escort armed'"
               % (", ".join("'%s'" % esc(n) for n in names), extra), "the escort's names and the fight counts start afresh")


def tick(args, cond, mx, mk=None, every=0.5, c=""):
    return until("trtke(%s) %s" % (args, cond), every=every, mx=mx, mk=mk, c=c)


def heard(key, mx, mk=None, args="true, 3, false", c=""):
    """Follow and defend until the line `key` has been heard; a world where the escort never moved ends the wait at once (trtMv false)."""
    return until("trtke(%s) if trtMv == false then return true end return trtSay['%s'] ~= nil" % (args, key), every=1, mx=mx, mk=mk,
                 c=c or "the lead follows the escort and defends her (a swing only within 9.9 yd, the FALLBACK `.aoedamage` 3 s into a foe's fight, count recorded) until "
                        "line %s is heard (a world where she stands ends it at once), at most %d s" % (key, mx))


def say_checks(tag, rows):
    return [E("ts say%s=ok" % k, "lua", after=tag, before=tag + "e", mn=1, quote=q) for (k, q) in rows]


def done_step(name, text, acts, chk, timeout=240):
    return Step(name, text, acts, chk, timeout=timeout)


def fw_setup(text, hop, what, items=(), clear=True, aiinfo=None, premise_unit=None, flags=None, extra=()):
    """The Setup of every card: GM on, helpers, god mode, the hop, the clear, the items, GM off, the subject's premises, the world proof."""
    acts = setup_open(LEAD, "", hop, what, clear=clear)
    if items:
        acts += [SELF, w(0.5)]
        for (cmd, why) in items:
            acts += [say(cmd, why), w(1)]
        acts += [NO_TARGET, w(0.5)]
    acts += list(extra)
    return acts


def setup_end(acts, chk, text):
    acts += [mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def hold_to(var, secs, every=0.5, mx_extra=45, c=None):
    """Hold the step until `secs` seconds after the stamp `var`; a stamp that was never set (the event never came) ends the hold at once."""
    return until("return not %s or GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), c=c)


def accept_press(title, mk="acc", c=""):
    return [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % esc(title), every=2, mx=10, mk=mk,
                  c=c or "the player presses Accept on \"%s\"" % title), w(0.5), hold_to("trtAcc", 1)]


def turnin_press(title, mk="r", c=""):
    return [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % esc(title), every=2, mx=12, mk=mk,
                  c=c or "the player works the dialog of \"%s\" to the reward and takes the first choice if there is one" % title)]


# ---------------------------------------------------------------------------------------------------------------------------------------- the druids
def beacon_card(horde):
    lead = ORKO if horde else LEAD
    g, name = (MAYB_G, MAYB) if horde else (SILV_G, SILV)
    og, oname = (SILV_G, SILV) if horde else (MAYB_G, MAYB)
    qid = Q_BEACON_H if horde else Q_BEACON_A
    rs = {"page": "RS4" if horde else "RS1", "after": "RS6" if horde else "RS3", "other": "RS2" if horde else "RS5"}
    page = ("These once beautiful woods", ["once beautiful woods", "terrible curse"])
    other = ("Darnassae", ["night elf druid looks at you", "looks at you expectantly"]) if horde else ("Taurahe", ["tauren druid looks at you", "looks at you expectantly"])
    after = ("There are plants in Felwood", ["plants in Felwood", "may be saved"])
    opt = "Cenarion Beacon"
    team = "Horde" if horde else "Alliance"
    # Setup
    acts = setup_open(lead, "", ".go creature %d" % g, "%s at her spawn (no game_tele names the place)" % name, clear=False)
    acts += [SELF, w(0.5), say(".additem 11503 15", "FALLBACK, setup: the 15 Blood Amber the quest asks (the farming is not the subject)"), w(1), NO_TARGET, w(0.5)]
    acts += list(GM_OFF) + [w(2)]
    acts += pick_unit(name)
    acts += [until("if trtfd('%s', 2) then return true end return false" % esc(name), every=0.5, mx=40,
                   c="the druid wanders (Maybess 8 yd): if she is more than 11 yd from the lead (3D), the lead follows her until she is (GM is off already, so the follow is a player's), at most 20 s"),
             w(0.5)]
    acts += pick_unit(name)
    acts += lread("v0", "return trtunit('%s')" % esc(name), "the druid: alive, within 11 yd of the lead (3D), out of combat")
    acts += npc_info("ni", "her npc flags before the accept")
    acts += lab_proof()
    acts += [NO_TARGET]
    chk = [E("ts unit=ok near idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="%s is alive, within 11 yd of the lead and out of combat; otherwise a pull or a corpse is there and the card cannot be judged" % name),
           P_FLAG("npcFlags: 3.", "ni", "at rest the druid has npc flags 3 (gossip and quest giver, `w0510`); otherwise cannot judge"),
           FERR("s0", "a console error while the Setup plays")]
    acts += [mark("su")]
    setup = Step("Setup", "Setup: god mode, one hop to %s, the %s's 15 Blood Amber, her npc flags (no AI class to read: the world is the run's own)" % (name, "Horde" if horde else "Alliance"),
                 acts, chk, control=True)

    # Page
    acts = [lua("trtAcc = nil return trtwatch()", "the record is armed afresh")]
    acts += near_click(name, g, "the player's click on the druid opens her gossip (the quest list on top of the page, `fw:54-56`)")
    acts += gossip_read("pg", "%s / RS8" % rs["page"])
    chk = [E(page[0], "lua", any_=page[1], after="pg", before="pgo", mn=1,
             quote="%s: before the reward the %s druid's page is 2844 / 2842, broadcast 5208 \"These once beautiful woods suffer under a terrible curse! ...\" (`fw:66-67`, `fw:76-77`; "
                   "benilla's text, unverified, a part is matched); D1: equal on both modes, the rows give the menu (update 20261118130000)" % (rs["page"], team)),
           F(opt, "lua", after="pgo", before="pgp",
             quote="RS8: before the reward the beacon option is not offered (`fw:59`, `fw:69`); the options read is inside the window"),
           E(QT_BEACON, "lua", after="pgp", before="pge", mn=1, premise=True,
             quote="Q1: %d is on offer to the %s lead in the gossip's quest list (RS9, the core's own list); otherwise the quest is not offered and the card cannot be judged" % (qid, team))]
    s_page = Step("Page", "%s opens %s's gossip before the reward: the page, no beacon option, %d on offer (%s, RS8, Q1)" % (lead, name, qid, rs["page"]), acts, chk, timeout=150)

    # Accept
    acts = [lua("trtAcc = nil return 'fw accept armed'", "no earlier clock is left")]
    acts += accept_press(QT_BEACON, c="the player presses Accept on %d \"%s\" (the gossip list's quest, then the detail panel)" % (qid, QT_BEACON))
    acts += lread("ap", "return trtAcc and 'fw accept=pressed' or 'fw accept=none'", "the accept was pressed (the flow, not the dialog's text)")
    acts += status_read("qs", qid, "the quest as the server holds it one second after the accept (COMPLETE: the 15 Blood Amber are in the bags)")
    chk = [E("fw accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="the accept was pressed on the druid's quest dialog; otherwise the step cannot be judged"),
           E("Quest ID: %d - [COMPLETE]" % qid, "chat", after="qs", before="qse", mn=1,
             quote="CP1-like base rows: %d accepted with the 15 Blood Amber 11503 in the bags reads COMPLETE on the server (`.quest status`, `cmd:4276`); equal on both modes" % qid)]
    s_acc = Step("Accept", "%s accepts %d (%s) with the amber in the bags: COMPLETE (Q1)" % (lead, qid, QT_BEACON), acts, chk, timeout=120)

    # Turn-in
    acts = [lua("trtR = nil return 'fw turn-in armed'", "no earlier clock is left")]
    acts += near_click(name, g, "the player's click on the druid opens her dialog (the quest is complete and she is its ender, `qr:13`)")
    acts += lread("dt", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += turnin_press(QT_BEACON)
    acts += [w(2)]
    acts += status_read("ts", qid, "the quest as the server holds it after the turn-in (rewarded)")
    chk = [E("Quest ID: %d - [COMPLETE]" % qid, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="the quest was complete at the accept (the Accept step's read); otherwise the turn-in cannot be judged"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % qid, "chat", after="ts", before="tse", mn=1,
             quote="the druid ends %d (`qr:13`): the turn-in is taken and the server holds the quest as rewarded; equal on both modes" % qid)]
    s_turn = Step("Turn-in", "%s turns %d in: the server holds it as rewarded" % (lead, qid), acts, chk, timeout=150)

    # After
    acts = near_click(name, g, "the player's click on the druid opens her gossip again, the quest done")
    acts += gossip_read("ag", "%s: the page and the options after the reward" % rs["after"])
    chk = [E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % qid, "chat", after="ts", before="tse", mn=1, premise=True,
             quote="the quest was rewarded in the Turn-in step; otherwise cannot judge"),
           E(after[0], "lua", any_=after[1], after="ag", before="ago", mn=1,
             quote="%s: after the reward the page is 2848 / 2849, broadcast 5241 \"There are plants in Felwood that may be saved ...\" (`fw:59-63`, `fw:69-73`; benilla's text, "
                   "unverified, a part is matched); D1: equal on both modes (update 20261118130000)" % rs["after"]),
           E(opt, "lua", after="ago", before="agp", mn=1,
             quote="%s: and the option \"Please make me a Cenarion Beacon\" is offered (`fw:59-63`; two values per option, the text is matched in part); D1, D2: equal on both modes, "
                   "the rows offer it (update 20261118130000)" % rs["after"])]
    s_after = Step("After", "%s reopens the gossip after the reward: the plants page and the beacon option (%s)" % (lead, rs["after"]), acts, chk, timeout=150)

    # Beacon
    acts = [mark("sb"), lua("trtB = GetTime() return trtgsel('%s')" % opt, "the player selects \"Please make me a Cenarion Beacon\""), w(1)]
    acts += lread("bf", "return trtframe()", "RS7: the gossip frame one second after the select")
    acts += [hold_to("trtB", 6.2), mark("bc"), lua("return 'fw item=' .. trtcount(11511)", "RS7: the beacon's count in the bags at about s+6"), w(1), mark("bce")]
    chk = [E(opt, "lua", after="ago", before="agp", mn=1, premise=True,
             quote="the option was offered in the After step (RS3 / RS6); otherwise (a world with neither the module nor the rows) there is no option to select and the step cannot be judged"),
           E("ts gframe=closed", "lua", after="bf", before="bfe", mn=1,
             quote="RS7: the gossip closes at the select (`fw:86-94`): the frame is closed at s+1; D2, equal on both modes (update 20261118130000)"),
           E("Cenarion Beacon]", "chat", after="sb", within=6, mn=1,
             quote="RS7: the druid casts 15120 on the player and \"You receive item: [Cenarion Beacon]\" comes within s+6 (create item 11511, cast time index 4; benilla's text, a part is matched); D2"),
           E("fw item=1", "lua", after="bc", before="bce", mn=1,
             quote="RS7: and the bags hold one Cenarion Beacon 11511 at about s+6 (a bag scan); D2")]
    s_beacon = Step("Beacon", "%s selects the beacon option: the gossip closes, the Cenarion Beacon comes (RS7)" % lead, acts, chk, timeout=120)

    # Other page
    acts = [say(".gm on", "FALLBACK, a GM verb: the hop to the other team's druid"), w(1),
            say(".go creature %d" % og, "FALLBACK: the one hop to %s at her spawn" % oname), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += near_click(oname, og, "the player's click on %s opens her gossip" % oname)
    acts += gossip_read("og", "%s / RS8: the other team's druid's page" % rs["other"])
    chk = [E(other[0], "lua", any_=other[1], after="og", before="ogo", mn=1,
             quote="%s: the other team's druid shows her team page, 2845 / 2843, broadcast 5209 / 5206 (\"%s ... looks at you expectantly\", `fw:64-65`, `fw:74-75`; benilla's text, "
                   "unverified, a part is matched); D1: equal on both modes (update 20261118130000)" % (rs["other"], other[0])),
           F(opt, "lua", after="ogo", before="ogp",
             quote="RS8: the other team's druid never offers the beacon (her quest is not his, `fw:59`, `fw:69`); the options read is inside the window")]
    s_other = Step("Horde page" if horde else "Other page", "%s hops to %s and opens her gossip: her own team's page, no beacon option (%s, RS8)" % (lead, oname, rs["other"]),
                   acts, chk, timeout=150)

    steps = finish(setup, [s_page, s_acc, s_turn, s_after, s_beacon, s_other])
    first = "fw-beacon-horde" if horde else "fw-beacon"
    add(first, "Cenarion-Beacon",
        "Felwood: Cenarion Beacon -- %s's gossip before and after %d, the beacon option and the beacon, the other team's page (%s, RS7, RS8)" % (name, qid, ", ".join(rs.values())),
        steps, 130, SETUP_WHY + "; the 15 Blood Amber by GM (the farming is not the subject)", "n/a",
        "no hostile stands within 40 yd of the druids' spots (the Emerald Sanctuary and Talonbranch Glade are friendly ground)",
        {}, [
            ("Lead faction: Orko (Horde): 4102 is Horde only, Maybess is the Horde druid; Orko plays alone (the card needs one Horde seat)." if horde else
             "Lead faction: One (Alliance): 4101 is Alliance only (races 589), Silversky is the Alliance druid; One also reads Maybess's Alliance page."),
            "Measures W2 (no AI to read: the druids have none, the world is the run's own), %s, RS7, RS8, Q1 (SHEET 5: Setup, Page, Accept, Turn-in, After, Beacon, %s; the druids 9528 / 9529, "
            "the quest %d, the Blood Amber 11503). `[setup]`: `quests_absent = [%d]`. FALLBACKs: the hop, god mode, `.additem` of the 15 amber, the reads (`.npc info`, "
            "`.quest status`). The clicks, the gossips, the quest dialogs, the option and the follow are a player's. The pages are read by `GetGossipText()` (a part of each text; the whole "
            "page is recorded in every read), the options by `GetGossipOptions()` and the quest list by `GetGossipAvailableQuests()` (two values each). No KNOWN FAILS: the rows (update 20261118130000) play the subject on i3 / w1, so every step is judged on both modes "
            "(D1: the druids' pages; D2: the beacon option). "
            "ORDER: fw-beacon and fw-beacon-horde may run in parallel on one world (different characters). About 2 min. RERUN: the quest is rewarded per character; the card "
            "removes it in its `[setup]`. Not covered: RS9 (E)." % (", ".join(rs.values()), "Horde page" if horde else "Other page", qid, qid),
        ], party=[lead])


# ---------------------------------------------------------------------------------------------------------------------------------------- Niby
def card_niby():
    # Setup
    acts = setup_open(LEAD, "", ".go creature %d" % NIBY_G, "Niby the Almighty at his spawn (no game_tele names the place)", clear=False)
    acts += [SELF, w(0.5), say(".quest add %d" % Q_NIBY, "FALLBACK, setup: 7603 is in the log (a Warlock quest, no Warlock seat: `CanRewardQuest` reads no class, Q4)"), w(1),
             say(".additem 18625 1", "FALLBACK, setup: Kroshius' Infernal Core, the quest's item"), w(1), NO_TARGET, w(0.5)]
    acts += list(GM_OFF) + [w(2)]
    acts += status_read("qs", Q_NIBY, "Q4: 7603 is complete on the server with the core in the bags")
    acts += pick_unit(NIBY)
    acts += lread("v0", "return trtunit('%s')" % esc(NIBY), "Niby: alive, within 11 yd of the lead, out of combat")
    acts += npc_info("ni", "his npc flags before the reward")
    acts += aiinfo_read("ai", "the selected Niby")
    acts += pick_unit(IMPSY)
    acts += lread("v1", "return trtunit('%s')" % IMPSY, "Impsy: alive, within 11 yd of the lead (she stands 6 yd from Niby)")
    acts += [NO_TARGET]
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_NIBY, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="Q4: 7603 is complete (added by the Setup, the core is in the bags); otherwise (lab question: the quest is refused on a Paladin) the reward cannot be judged"),
           E("ts unit=ok near idle", "lua", after="v0", before="v0e", mn=1, premise=True, quote="Niby is alive, within 11 yd and out of combat; otherwise the card cannot be judged"),
           E("ts unit=ok near", "lua", after="v1", before="v1e", mn=1, premise=True,
             quote="Impsy is alive within 11 yd of the lead (NB5 needs her within 20 yd of Niby); otherwise NB5 / NB6 cannot be judged"),
           P_FLAG("npcFlags: 3.", "ni", "at rest Niby is a gossip and quest giver (npc flags 3, `w0510:10172`); otherwise an earlier run's show is not over and the card cannot be judged")]
    chk += aiinfo_checks("ai", CLS_NIBY, "Niby", "ReactorAI from the template (ai_name '', faction 35: neutral to all; the rows give his show by 7603's end script, not an AI)")
    acts += [mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to Niby, 7603 and the core by GM, Impsy by him, his npc flags and AI class read (W2, Q4)", acts, chk, control=True)

    # Reward
    acts = [lua("trtR = nil return trtwatch()", "the record is armed afresh at the reward")]
    acts += near_click(NIBY, NIBY_G, "the player's click on Niby opens his dialog (7603 is complete and he is its ender, `qr:13`)")
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += turnin_press(QT_NIBY, c="the player works Niby's dialog of 7603 to the reward (the module's reward hook starts the show at it); a refused reward leaves the clock unset and the "
                                    "steps cannot be judged")
    acts += [hold_to("trtR", 1)]
    acts += lread("rw", "return trtR and 'fw rew=reward' or 'fw rew=none'", "the reward was taken at Niby's dialog (the flow's own read)")
    acts += pick_unit(NIBY)
    acts += npc_info("f1", "NB1: at the reward + 1 s his npc flags (GM mode stays off: the command asks the account's level)")
    acts += [hold_to("trtR", 3.5, c="the step is held to r+3.5, the end of the walk's window (NB2)")]
    chk = [E("fw rew=reward", "lua", after="rw", before="rwe", mn=1, premise=True,
             quote="the reward of 7603 was taken at Niby's dialog; otherwise (the quest was refused: lab question) the show cannot be judged"),
           E("npcFlags: 1.", "chat", after="f1", before="f1e", mn=1,
             quote="NB1: the reward starts the show and removes his quest giver flag 2 from his flags 3 (`fw:200-208`, `fw:144-149` RemoveFlag UNIT_NPC_FLAG_QUESTGIVER), the "
                   "gossip flag 1 stays: `.npc info` at r+1 says \"npcFlags: 1.\" (w2-20261115-182729 and w1-20261115-183417 both read 1); D3: equal on both modes (update 20261118130000)"),
           E("move %d " % NIBY_E, "wire", after="r", within=3, mn=1,
             quote="NB2: about 0.6 s after the reward he walks to (5407.19, -753.00, 350.82) (`fw:149-153`): a wire move of 14469 in r .. r+3; D3, equal on both modes")]
    s_rew = Step("Reward", "%s turns 7603 in at Niby: the show starts and his quest giver flag goes (NB1)" % LEAD, acts, chk, timeout=150)

    # Show
    acts = [hold_to("trtR", 7.5, c="One stands by Niby (GM off, god on: El Pollo Grande is hostile and is not fought, no swing); the summon's window opens at r+7.5"), mark("pg"),
            hold_to("trtR", 20.5, c="One stands by Niby to r+20.5: the show's lines come at about r+7, +10, +12, +15")]
    acts += lread("sh", "return trtsayat('566', trtR, 5, 10) .. ' ' .. trtsayat('567', trtR, 8, 13) .. ' ' .. trtsayat('568', trtR, 10, 16) .. ' ' .. trtsayat('569', trtR, 10, 16) .. "
                        "' ' .. trtsayat('570', trtR, 12, 19) .. ' spk=' .. tostring(trtSpk['566']) .. '/' .. tostring(trtSpk['567']) .. '/' .. tostring(trtSpk['568']) .. '/' .. "
                        "tostring(trtSpk['569']) .. '/' .. tostring(trtSpk['570'])",
                  "NB3-NB6: the monster-say record: each line within its window from the reward, with its speaker (a record of the speakers)")
    prem = E("fw rew=reward", "lua", after="rw", before="rwe", mn=1, premise=True, quote="the reward was taken (the Reward step); otherwise (rows, a refused quest) there is no show")
    chk = [prem,
           E("ts say566=ok", "lua", after="sh", before="she", mn=1,
             quote="NB3: at r+6.8 he says -1000566 \"Stand back! Stand clear! The infernal will need to be given a wide berth!\" (`fw:154-158`; a part of the text is matched) in "
                   "r+5 .. r+10; D3"),
           E("ts say567=ok", "lua", after="sh", before="she", mn=1,
             quote="NB4: at r+9.8 he says -1000567 \"BOW DOWN TO THE ALMIGHTY\" (`fw:159-163`) in r+8 .. r+13; D3"),
           E("seen 659 ", "wire", after="pg", within=7, mn=1,
             quote="NB4: and casts 23056: El Pollo Grande 659 appears at about r+9.8 (60 s, hostile): wire `seen 659` in pg .. pg+7 (pg at r+7.5); D3"),
           E("ts say568=ok", "lua", after="sh", before="she", mn=1,
             quote="NB5: at r+11.8, Impsy within 20 yd: her emote -1000568 \"rolls on the floor laughing\" in r+10 .. r+16 (`fw:164-170`); D3"),
           E("ts say569=ok", "lua", after="sh", before="she", mn=1, quote="NB5: and her say -1000569 \"an idiot\" in r+10 .. r+16; D3"),
           E("ts say570=ok", "lua", after="sh", before="she", mn=1, quote="NB6: at r+14.3 Niby says -1000570 \"Death by chicken\" (`fw:178-181`) in r+12 .. r+19; D3")]
    s_show = Step("Show", "Niby's show: he walks, speaks, summons El Pollo Grande, Impsy laughs and speaks, he speaks again (NB2-NB6)", acts, chk, timeout=120)

    # Home
    acts = [hold_to("trtR", 52.5, c="One stands by Niby; the walk home's window opens at r+52.5"), mark("hm"),
            hold_to("trtR", 56, c="One stands to r+56; Niby walks home at about r+54")]
    acts += pick_unit(NIBY)
    acts += npc_info("h1", "NB7: his npc flags at about r+57, and his walk home")
    acts += [hold_to("trtR", 61), mark("hz")]
    chk = [prem,
           E("npcFlags: 3.", "chat", after="h1", before="h1e", mn=1,
             quote="NB7: at r+54.3 he walks home and the quest giver flag is back (`fw:182-186`): \"npcFlags: 3.\" in r+56 .. r+62; D3: equal on both modes (R1, update 20261118130000, gives the show)"),
           E("to 5413.9 -737.7 ", "wire", after="hm", within=9, mn=1,
             quote="NB7: and a wire move toward his spawn (5413.9, -737.7, guid 39106) in hm .. hm+9 (hm at r+52.5; a return of a living unit is a place, never `gone` / `seen`); D3")]
    s_home = Step("Home", "Niby walks home and his quest giver flag is back (NB7)", acts, chk, timeout=150)

    # Cleanup
    acts = [SELF, w(0.5), say(".unlearn 1122", "FALLBACK, cleanup: the reward taught Inferno 1122 (Q8): the Paladin forgets it again"), w(1),
            say(".quest remove %d" % Q_NIBY, "FALLBACK, cleanup: 7603 leaves the log if the reward was refused"), w(1), NO_TARGET, w(0.5)]
    s_clean = Step("Cleanup", "Cleanup: Inferno is unlearned and 7603 removed (a record, nothing judged)", acts, [], control=True)

    steps = finish(setup, [s_rew, s_show, s_home, s_clean])
    add("fw-niby", "Niby-the-Almighty",
        "Felwood: Niby the Almighty -- 7603 turned in, the 54 s show, the walk home (W2, NB1-NB7)",
        steps, 130, SETUP_WHY + "; 7603 and the core by GM (no Warlock seat)", "n/a",
        "no hostile stands within 40 yd of Niby's hill spot; El Pollo Grande is the show's own summon and is not fought (god mode)",
        {}, [
            "Lead faction: One (Alliance): 7603 has no team gate (a Warlock quest and no Warlock seat: `.quest add`, `CanRewardQuest` reads no class, Q4), Niby is faction 35. "
            "The lead is a Paladin: Setup gives 7603 and the core 18625 by GM; the reward teaches Inferno 1122 and Cleanup `.unlearn 1122`s it. Measures W2, NB1-NB7 (SHEET 5: Setup, "
            "Reward, Show, Home, Cleanup; Niby 14469, Impsy 14470, the quest 7603). `[setup]`: `quests_absent = [7603]`. LAB QUESTION 7.1 OPEN: whether `.quest add 7603` "
            "takes on a Paladin and Niby offers the turn-in; the card is written so that a refused reward reads cannot-judge, not red: the Reward, Show and Home checks carry the premise "
            "that the reward was taken (a lua read of the dialog flow). FALLBACKs: the hop, god mode, `.quest add`, `.additem`, the reads, `.unlearn`, `.quest remove`. The click, the "
            "dialog and the reward are a player's. The speakers' lines are matched by a plain part of each text (benilla, unverified) in clock windows from the reward. No KNOWN FAILS: the rows (update 20261118130000) play the subject on i3 / w1, so every step is judged on both modes "
            "(D3: the rows give the show). NB8, NB9 are U / E. About 2 min. RERUN: a rewarded 7603 is "
            "added again by the Setup after the `[setup]` removal. Not covered: NB8, NB9.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- the oozes
def fight_acts(name, key, mark_first, kill_mark, aoe, who):
    """Walk in with the melee hold, swing from reach until a blow of the lead's has been read (mark `mark_first`), then fight on to the kill."""
    return [lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtDie = {} trtDieN = 0 return 'fw fight armed'", "the fight counts start afresh"),
            A({"melee": True}, "the lead holds melee with the selected %s as a player does: turned to it and within reach" % name),
            w(1, "the hold's turn reaches the server before the first swing (i3-20261115-183931: the swing 25 ms after a 140 deg turn was refused for facing)"),
            until("trtfg({'%s'}, %d, false) return trtHL ~= nil and trtHL >= trtF0" % (esc(name), aoe), every=0.5, mx=60, mk=mark_first,
                  c="%s: the swing starts only within 9.9 yd and again while no blow has been read for 4 s; the mark is the first blow of the lead's in the combat log" % who),
            until("trtfg({'%s'}, %d, false) return (trtDie['%s'] or 0) >= 1" % (esc(name), aoe, esc(name)), every=0.5, mx=240, mk=kill_mark,
                  c="the lead fights it down (FALLBACK `.aoedamage` after %d s, count recorded) until the combat log's \"%s dies.\"" % (aoe, name)),
            A({"melee": False}, "the lead lets the melee go"), w(1)] +         lread("fr_" + key, "return 'fw fight aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDie['%s'] or 0)" % esc(name),
              "a record, not judged: the FALLBACK blows, the swings and the deaths of the fight")


def jar_acts(name, item, jar, mk):
    return pick_unit(name, mx=8) + [mark(mk), lua("return trtuse(%d)" % item, "the lead uses the %s on the selected %s (UseContainerItem on the target; benilla's 1.12 client)" % (jar, name)),
                                    w(10, "the jar's cast is 7 s (cast time index 32); the step holds past it, so the next step's hop does not interrupt it"), mark(mk + "e")]


def card_oozes():
    acts = setup_open(LEAD, "", ".go creature %d" % COOZE_G, "a Cursed Ooze at its spawn (no game_tele names the place)", clear=False)
    acts += [SELF, w(0.5), say(".additem 11914 1", "FALLBACK, setup: the Empty Cursed Ooze Jar (the farming is not the subject)"), w(1),
             say(".additem 11948 1", "FALLBACK, setup: the Empty Tainted Ooze Jar"), w(1), NO_TARGET, w(0.5)]
    # GM mode stays on to the fight: a hostile ooze within 11 yd of a player aggroes at once and casts 3 s later, so the reads run before the lead is a player
    acts += pick_unit(COOZE)
    acts += lread("v0", "return trtunit('%s')" % COOZE, "the Cursed Ooze: alive, within 11 yd of the lead, out of combat (GM mode is still on)")
    acts += aiinfo_read("ai", "the selected Cursed Ooze")
    acts += lread("jb", "return 'fw jars=' .. trtcount(11914) .. '/' .. trtcount(11948)", "the jars are in the bags")
    chk = [E("ts unit=ok near", "lua", after="v0", before="v0e", mn=1, premise=True, quote="a Cursed Ooze is alive within 11 yd of the lead; otherwise cannot judge"),
           E("fw jars=1/1", "lua", after="jb", before="jbe", mn=1, premise=True, quote="both empty jars are in the bags (the Setup's `.additem`); otherwise the jar steps cannot be judged")]
    chk += aiinfo_checks("ai", CLS_COOZE, "the Cursed Ooze", "CreatureEventAI from its template since the update of 2026-10 (the oozes' EventAI)")
    acts += [NO_TARGET, mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, the two empty jars, one hop to a Cursed Ooze, its AI class read (W2); GM stays on to the fight", acts, chk, control=True)

    # Fight 1
    acts = [mark("g1")] + list(GM_OFF) + pick_unit(COOZE)
    acts += fight_acts(COOZE, "1", "f1", "k1", 20, "OZ3")
    acts += [mark("f1z")]
    pre = E("ts unit=ok near", "lua", after="v0", before="v0e", mn=1, premise=True, quote="the Cursed Ooze was alive within 11 yd in the Setup; otherwise cannot judge")
    chk = [pre,
           E("spell 13483 by %d hit on %d " % (COOZE_E, COOZE_E), "wire", after="g1", within=20, mn=1,
             quote="OZ3: a Cursed Ooze in combat casts 13483 Wither Touch on itself 3 s after its aggro (`fw:231-248`; the timer runs only while it has a victim): it aggroes the "
                   "lead at the `.gm off` (g1), so wire `spell 13483 by 7086 hit on 7086` in g1 .. g1+20 (the client prints no gain line for this aura: round 1 read the wire line "
                   "3 s after the aggro on both modes, w2-20261115-182956 and i3-20261115-183931, and no \"gains Wither Touch\" in either combat log); D4: equal on both modes "
                   "(update 20261118130000)"),
           E("Cursed Ooze dies.", "combat", after="f1", within=60, mn=1, quote="the lead kills the ooze (the kill: the combat log's death line, f1 .. f1+60; the FALLBACK blow, if any, is counted in the record)")]
    s_f1 = Step("Fight 1", "The lead fights a Cursed Ooze: it casts Wither Touch on itself and dies (OZ3)", acts, chk, timeout=240)

    # Jar 1
    acts = jar_acts(COOZE, 11914, "Empty Cursed Ooze Jar", "j1")
    chk = [E("Cursed Ooze dies.", "combat", after="f1", within=60, mn=1, premise=True, quote="the ooze died in the Fight 1 step; otherwise the jar has no corpse to hit (lab question 7.2: the jar on a corpse)"),
           E("gone %d " % COOZE_E, "wire", after="j1", within=10, mn=1,
             quote="OZ1: the jar's spell 15698 (allowed on a dead target) makes the Cursed Ooze despawn at the end of its 7 s cast (`fw:226-230`; rows: `u1020` event 9026017, DESPAWN 18, D5): wire `gone 7086` in j1 .. j1+10; "
                   "equal on both modes (lab question 7.2: the spell hit of a corpse, whether the jar's use needs 4512 in the log)")]
    s_j1 = Step("Jar 1", "The lead uses the Empty Cursed Ooze Jar on the corpse: the ooze despawns (OZ1)", acts, chk, timeout=120)

    # Fight 2
    acts = [say(".gm on", "FALLBACK, a GM verb: the hop to a Tainted Ooze"), w(1), say(".go creature %d" % TOOZE_G, "FALLBACK: the one hop to a Tainted Ooze at its spawn"), w(8)]
    acts += pick_unit(TOOZE)
    acts += lread("v2", "return trtunit('%s')" % TOOZE, "the Tainted Ooze: alive, within 11 yd of the lead (GM mode is still on: no aggro before the fight)")
    acts += aiinfo_read("ai2", "the selected Tainted Ooze")
    acts += [mark("g2")] + list(GM_OFF) + pick_unit(TOOZE)
    acts += fight_acts(TOOZE, "2", "f2", "k2", 20, "OZ4")
    acts += [mark("f2z")]
    chk = [E("ts unit=ok near", "lua", after="v2", before="v2e", mn=1, premise=True, quote="a Tainted Ooze is alive within 11 yd of the lead after the hop; otherwise cannot judge"),
           E("Dark Sludge", "combat", any_=["afflicted by Dark Sludge", "begins to cast Dark Sludge"], after="g2", within=20, mn=1,
             quote="OZ4: a Tainted Ooze casts 3335 Dark Sludge (an area aura, cast time index 6) 3 s after its aggro (`fw:268-285`): it aggroes the lead at the `.gm off` (g2), so "
                   "\"Tainted Ooze begins to cast Dark Sludge\" or \"afflicted by Dark Sludge\" in g2 .. g2+20; D4: equal on both modes (update 20261118130000)"),
           E("Tainted Ooze dies.", "combat", after="f2", within=60, mn=1, quote="the lead kills the ooze (f2 .. f2+60)")]
    chk += aiinfo_checks("ai2", CLS_TOOZE, "the Tainted Ooze", "CreatureEventAI from its template since the update of 2026-10")
    s_f2 = Step("Fight 2", "The lead hops to a Tainted Ooze and fights it: Dark Sludge and the kill (OZ4)", acts, chk, timeout=300)

    # Jar 2
    acts = jar_acts(TOOZE, 11948, "Empty Tainted Ooze Jar", "j2")
    chk = [E("Tainted Ooze dies.", "combat", after="f2", within=60, mn=1, premise=True, quote="the ooze died in the Fight 2 step; otherwise the jar has no corpse to hit"),
           E("gone %d " % TOOZE_E, "wire", after="j2", within=10, mn=1,
             quote="OZ2: the jar's spell 15699 makes the Tainted Ooze despawn at the end of its 7 s cast (`fw:263-267`; rows: `u1020` event 9026018, D5): wire `gone 7092` in "
                   "j2 .. j2+10; equal on both modes")]
    s_j2 = Step("Jar 2", "The lead uses the Empty Tainted Ooze Jar on the corpse: the ooze despawns (OZ2)", acts, chk, timeout=120)

    steps = finish(setup, [s_f1, s_j1, s_f2, s_j2])
    add("fw-oozes", "Oozes",
        "Felwood: the oozes -- Wither Touch and Dark Sludge in the fights, the jars make the corpses despawn (W2, OZ1-OZ4)",
        steps, 200, SETUP_WHY + "; the two empty jars by GM", "n/a",
        "the oozes are the subjects and nothing else stands near their spawns; no clear is made, a `.aoedamage` would kill the subject",
        {}, [
            "Lead faction: One (Alliance): the oozes are neutral hostiles; the jar quest 4512 is Alliance, but the jars are added, not earned. Measures W2, OZ1-OZ4 (SHEET 5: Setup, Fight 1, "
            "Jar 1, Fight 2, Jar 2; Cursed Ooze 7086, Tainted Ooze 7092, the jars 11914 / 11948). FALLBACKs: the hops, god mode, `.additem`, the reads, and the fights' `.aoedamage` "
            "after 20 s (count recorded; the casts come 3 s in, and the lead's swings alone take about 2 min); the fights, the jars and the loot are a player's. The lead walks into melee reach by the runner's melee hold and swings only within 9.9 yd. "
            "LAB QUESTION 7.2 OPEN: the jar on a corpse (spell 15698 allows a dead target), whether the EventAI SPELLHIT fires on a corpse, whether the jar's use needs 4512 in "
            "the log (no `.quest add 4512` here). GM mode stays on through the Setup and the second hop's reads, so an ooze aggroes only at the fight's `.gm off` (marks g1, g2); its cast comes 3 s after the aggro, so the casts' windows run g .. g+20 (a rows tick is 1.25-1.35 s). The jar has no quest gate: item 11914 / 11948 casts 15698 / 15699, no `conditions` row and no quest check in the module's SpellHit (`fw:226-230`, `fw:263-267`). No KNOWN FAILS: the rows (update 20261118130000) play the subject on i3 / w1, so every step is judged on both modes "
            "(D4: the rows give the self casts; D5: the jars are equal). OZ5, OZ6 are E. About 3 min. RERUN: the oozes respawn; the jars "
            "are added again by the Setup. Not covered: OZ5, OZ6.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- the plant
def card_plant():
    acts = setup_open(LEAD, "", ".go object %d" % PLANT_G, "the Corrupted Songflower at its spawn (no game_tele names the place)", clear=False)
    acts += [SELF, w(0.5), say(".additem 11516 2", "FALLBACK, setup: the 2 Cenarion Plant Salve the quest asks (the farming is not the subject)"), w(1), NO_TARGET, w(0.5)]
    acts += list(GM_OFF) + [w(2)]
    acts += lab_proof()
    acts += lread("sj", "return 'fw salve=' .. trtcount(11516)", "the salves are in the bags")
    chk = [E("go+ %d " % PLANT_E, "wire", after="s0", before="su", mn=1, premise=True,
             quote="CP1: the Corrupted Songflower 164886 is in view from the hop (a game object: wire `go+`); otherwise an earlier run's cleanse is still on (its respawn is 7200 s) "
                   "and the card cannot be judged"),
           F("go- %d " % PLANT_E, "wire", after="sj", before="sje", premise=True,
             quote="the plant stands from the hop to the end of the Setup (no `go-`); otherwise cannot judge"),
           E("fw salve=2", "lua", after="sj", before="sje", mn=1, premise=True, quote="the two salves are in the bags (the Setup's `.additem`); otherwise cannot judge")]
    acts += [mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to the Corrupted Songflower, the two salves", acts, chk, control=True)

    # Cleanse. 4113 is an auto-complete quest (`quest_template` Method 0): the plant's click opens it at its turn-in, never at an accept, and it
    # never enters the quest log (`Player::PrepareQuestMenu` lists it as DIALOG_STATUS_REWARD_REP, `SendPreparedQuest` sends the request-items
    # page at once; i1-20261115-183606: "ts dlg=Corrupted Songflower", no detail page, `.quest status 4113` "[NONE]", the turn-in then taken)
    acts = [lua("trtR = nil return trtwatch()", "the record is armed afresh at the turn-in"),
            click_obj(PLANT_G, "the player's click on the plant opens its quest at the turn-in (4113 is auto-complete: no accept, no quest log entry)"), w(1.5)]
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += lread("dp", "return 'fw panel=' .. ((QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible()) and 'progress' or "
                        "(QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible()) and 'reward' or (QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible()) and 'detail' "
                        "or 'none')", "CP1: the page the plant's click opened (a record: progress or reward, the auto-complete quest's turn-in)")
    acts += turnin_press(QT_PLANT, c="the player works the plant's dialog of 4113 \"%s\" to the reward (the module's reward hook cleanses the plant at it)" % QT_PLANT)
    acts += [hold_to("trtR", 4)]
    acts += lread("cr", "return trtR and 'fw cleanse=reward' or 'fw cleanse=none'", "the reward was taken (the flow's own read)")
    chk = [E("fw cleanse=reward", "lua", after="cr", before="cre", mn=1, premise=True,
             quote="CP1: the plant offers 4113 at its turn-in (an auto-complete quest, Method 0) and the reward was taken with the 2 salves 11516 in the bags (the flow's own read); "
                   "otherwise the cleanse cannot be judged"),
           E("go- %d " % PLANT_E, "wire", after="r", within=3, mn=1,
             quote="CP2: the reward makes the corrupted plant despawn and leave the client at once (`fw:775-787`, DestroyForNearbyPlayers): wire `go- 164886` in r .. r+3; D8: "
                   "equal on both modes (updates 20261118130000 and 20261118180000: the despawn with the spawn's respawn time)"),
           E("go+ %d " % CLEAN_E, "wire", after="r", within=3, mn=1,
             quote="CP3: the cleansed twin 164882 appears at the same spot (`fw:775-781`): wire `go+ 164882` in r .. r+3; D8")]
    s_cl = Step("Cleanse", "The lead turns the plant's auto-complete quest in with the salves: the corrupted plant goes and the cleansed Songflower appears (CP1-CP3)", acts, chk, timeout=120)

    # Use
    acts = [mark("u"), click_obj_entry(CLEAN_E, "the player's click on the Cleansed Songflower (its buff event 4059, base rows): the 5 s opening cast first"),
            w(10), mark("ue")]
    chk = [E("go+ %d " % CLEAN_E, "wire", after="r", within=3, mn=1, premise=True,
             quote="the cleansed twin appeared at the reward (the Cleanse step, wire `go+`); otherwise (a world with neither the module nor the rows) there is no cleansed plant to use"),
           E("Songflower Serenade", "combat", after="u", within=10, mn=1,
             quote="CP6: using the cleansed plant runs its event (base rows, 4059) at the end of the opening cast (22810 / 6478, cast time index 6: 5 s; lock 43): the combat "
                   "log's \"You gain Songflower Serenade.\" in u .. u+10 (i1-20261115-183606: the cast at u+0.1, the buff at u+5.5; an aura gain is a combat log line, not a chat "
                   "line; a part is matched); equal on both modes once CP3 holds")]
    s_use = Step("Use", "The lead uses the Cleansed Songflower: the Songflower Serenade buff at the end of the opening cast (CP6)", acts, chk, timeout=90)

    steps = finish(setup, [s_cl, s_use])
    add("fw-plant", "Corrupted-Plants",
        "Felwood: the Corrupted Songflower -- the plant's quest, the cleanse, the cleansed plant's buff (CP2, CP3, CP6)",
        steps, 70, SETUP_WHY + "; the two salves by GM", "n/a",
        "no hostile stands within 40 yd of the plant at its spot (open ground in Felwood's south)",
        {}, [
            "Lead faction: One (Alliance): the plant quests have no team gate (races 0). Measures CP1 (premise), CP2, CP3, CP6 (SHEET 5: Setup, Cleanse, Use; the Corrupted Songflower "
            "164886 at guid 48943, the cleansed twin 164882, the quest 4113). 4113 is repeatable and auto-complete (Method 0): the plant's click opens it at its turn-in page, "
            "there is no accept and it never enters the quest log, so there is no quest premise, no `.quest status` read and no `[setup]` quest. FALLBACKs: the hop, god mode, "
            "`.additem` of the 2 salves, the reads; the clicks, the dialogs and the use are a player's. The plant is clicked by its spawn guid, the cleansed twin by its entry. The plant's "
            "quest is pressed by its title \"Corrupted Songflower\" (`quest_template` 4113; a record of the dialog's title is kept). The plant is a game object: its "
            "wire lines are `go+` / `go-`, never `seen` / `gone`. Lab point 7.7 (round 1, i1-20261115-183606 and w1-20261115-183645): the click on the "
            "plant opens the turn-in page and the turn-in is taken; the cleansed plant's click (lock 43) casts the 5 s opening first, the buff comes at its end. No KNOWN FAILS: the rows (update 20261118130000) play the subject on i3 / w1, so every step is judged on both modes "
            "(D8: the rows cleanse the plant). CP4, CP5 are U (the cleansed plant's end stays U; the rows give it a fixed 25 min life), CP7, CP8 are E. About 1 min. RERUN: "
            "the corrupted plant is back after its 7200 s respawn (the Setup's premise `go+ 164886` reads cannot-judge before that); the cleansed twin leaves after 25 min. Not covered: CP4, CP5, CP7, CP8.",
        ])


def click_obj(guid, c=None):
    return A({"click": {"object": guid}}, c)


def click_obj_entry(entry, c=None):
    return A({"click": {"object_entry": entry}}, c)


# ---------------------------------------------------------------------------------------------------------------------------------------- Arko'narin
def arko_setup(text):
    acts = setup_open(LEAD, "", ".go creature %d" % ARKO_G, "Captured Arko'narin in her cage in Shadow Hold (no game_tele names the place)", clear=False)
    acts += list(GM_OFF) + [w(2)]
    acts += [until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitHealth('target') > 0" % (esc(ARKO), esc(ARKO)), every=2, mx=170,
                   c="the premise: she is there. If the lost card ran before on this world she is despawned for 300 s and is awaited here (up to 340 s); otherwise this is one tick"),
             w(0.5)]
    acts += clear_gm_off(45, "after the wait for her, so a foe that respawns during it is taken too (i2-20261115-194238: a Legionnaire 9862 and a 7120 were "
                             "corpses at the hop, back alive at 19:45:46, and attacked her from 19:46:33; the 7120's patrol reaches 39 yd from the cage); 45 yd, not 40: "
                             "a 40 yd clear killed a Hunter 7126 38.7 yd off and its family's assist (10 yd) brought the next one, 41.6 yd off, onto the lead 1.5 s "
                             "later (w1-20261115-215920, i2-20261115-215922); at 45 yd the nearest unit left stands 15.1 yd from any one taken")
    acts += [lua("trtCalm = nil trtGc = nil return 'fw guard armed'", "the guard's clock starts afresh"),
             until("if UnitAffectingCombat('player') then trtCalm = nil if GetTime() - (trtGc or 0) >= 4 then trtGc = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
                   "SendChatMessage('.aoedamage 20000 45', 'SAY') end return false end trtCalm = trtCalm or GetTime() return GetTime() - trtCalm >= 3",
                   every=0.5, mx=60,
                   c="FALLBACK, setup: the guard after the clear: the lead out of combat for 3 s in a row; while a foe the clear woke is on him, the same clear "
                     "again (GM off, at most once in 4 s, the count recorded); at most 30 s"),
             w(1)]
    acts += lread("lc", "return (UnitAffectingCombat('player') and 'fw lead=fight' or 'fw lead=calm') .. ' aoe=' .. tostring(trtAoeN or 0)",
                  "the lead out of combat after the clear and its guard, and the Setup's `.aoedamage` count (recorded)")
    acts += pick_unit(ARKO)
    acts += lread("v0", "return trtunit('%s')" % esc(ARKO), "Captured Arko'narin: alive, within 11 yd of the lead, out of combat")
    acts += npc_info("ni", "her flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected Captured Arko'narin")
    acts += [NO_TARGET, mark("su")]
    chk = [E("fw lead=calm", "lua", after="lc", before="lce", mn=1, premise=True,
             quote="the lead is out of combat after the clear and its guard: no foe the clear woke is on him (a foe left on him becomes hers at the accept, and the "
                   "escort's lost check runs only while she is out of combat); otherwise the card cannot be judged"),
           E("ts unit=ok near idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Captured Arko'narin is alive within 11 yd of the lead and out of combat (the Setup cleared the hostiles within 45 yd of the cage after her wait, GM off); otherwise an earlier run's escort "
                   "is not over (she is back 300 s after its end) or a pull is there, and the card cannot be judged"),
           P_FLAG("npcFlags: 3.", "ni", "at rest she is a gossip and quest giver (npc flags 3, `w0510:8828`); otherwise cannot judge")]
    chk += aiinfo_checks("ai", CLS_ARKO, "Captured Arko'narin", ROWS_AI)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def arko_accept():
    acts = [lua("trtAcc = nil return trtwatch()", "the record is armed afresh at the accept")]
    acts += near_click(ARKO, ARKO_G, "the player's click on Captured Arko'narin opens her quest dialog (she gives 5203, `qr:6160`)")
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += accept_press(QT_ARKO, c="the player presses Accept on 5203 \"Rescue From Jaedenar\" (the module's accept hook starts the escort at it)")
    acts += npc_info("f1", "AK2: at the accept + 1 s her npc flags (GM mode stays off: the command asks the account's level)")
    acts += [until("return trtSay['1148'] ~= nil", every=0.5, mx=24, c="the lead stands by her until line 1148 is heard (point 0, a 4 s wait), at most 12 s"), w(0.5)]
    acts += lread("ap", "return trtAcc and 'fw accept=pressed' or 'fw accept=none'", "the accept was pressed (the flow, not the dialog's text)")
    acts += say_read("sy", [("1148", 1, 10, "trtAcc")], "AK3: the monster-say record: line 1148 within acc+1 .. acc+10")
    acts += status_read("qs", Q_ARKO, "the quest as the server holds it after the accept (INCOMPLETE)")
    chk = [E("fw accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
            quote="the accept was pressed on her quest dialog (the flow's own read); otherwise the step cannot be judged"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_ARKO, "chat", after="qs", before="qse", mn=1,
             quote="the server holds 5203 as INCOMPLETE after the accept (`.quest status`, `cmd:4276`; an event quest: only the escort's credit completes it, Q2)"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="AK2: her npc flags go to 0 at the start (`esc:517`): `.npc info` at acc+1 says \"npcFlags: 0.\"; D6: equal on both modes (update 20261118130000)"),
           E("move %d " % ARKO_E, "wire", after="acc+1", within=5, mn=1,
             quote="AK1: the accept starts the escort walking (`fw:474-491`, `esc:472-534`): her first wire move in acc+1 .. acc+6; D6: equal on both modes (update 20261118130000)"),
           E("ts say1148=ok", "lua", after="sy", before="sye", mn=1,
             quote="AK3: point 0 (a 4 s wait): she says -1001148 \"I am ready, $N. Let's find my equipment and get out of here.\" to the player (`fw:376-380`, `swp`; benilla's text, a part is matched) in acc+1 .. acc+10; D6")]
    return Step("Accept", "One accepts 5203 through Arko'narin's dialog: her flags go to 0, she walks, she says her first line (AK1-AK3)", acts, chk, timeout=150)


def P_ARKO_FLAGS():
    return E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1, premise=True,
             quote="the escort started: her npc flags are 0 at the accept + 1 s (the Accept step's read, AK2); otherwise (a world with neither the module nor the rows) there is no escort to follow")


def alive_read(tag):
    """At a step's start: the escort picked by either name and read (a frame after the pick): alive, dead or not in sight."""
    return [lua("for _, m in ipairs(trtEn) do TargetByName(m, true) end return 'fw esc pick'", "the escort is picked by either name (a pick is read a frame later)"), w(0.8)] +         lread(tag, "return trtalive()", "the premise: she is alive at the step's start")


def P_ALIVE(tag):
    return E("fw she=alive", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="she is alive and in the lead's sight at the step's start; after her death (w2-20261115-231944: a Legionnaire 7118 killed her in the Walk) "
                   "the escort is over, every wait of the step ends at once and the step cannot be judged")


def card_arkonarin():
    setup = arko_setup("Setup: god mode, one hop to the cage, her wait, the clear within 45 yd (GM off) and its guard, her flags and AI class read (W2)")
    accept = arko_accept()
    names = [ARKO, ARKO2]
    # Walk
    acts = [esc_arm(names, "trtMv = nil " + keep_lua(ARKO_G)),
            until("trtke(true, 3, false) return GetTime() - (trtAcc or 0) >= 40", every=0.5, mx=100,
                  c="the lead follows the escort and defends her (a swing only within 9.9 yd; a foe of hers beyond it: he follows her again and takes her target back, "
                    "FALLBACK `.go creature` to her after 6 s; FALLBACK `.aoedamage` 3 s into a foe's fight; counts recorded) to acc+40")]
    acts += moved_read("mv", ARKO, ARKO_AT[0], ARKO_AT[1], 8, "AK1: at about acc+40 her distance from her spawn, at least 8 yd (11016 walks at 2.5 yd/s, speed_walk 1; "
                                                                "her path through the cave doubles back and the fights on the way hold her: i2-20261115-195414 read 23.2 yd "
                                                                "with her walking and fighting since acc+1, i3-20261115-201145 30.8 yd; a world with no escort reads 0.0)")
    acts += [heard("1149", 220, mk="p14")]
    acts += say_read("t14", [("1149", 40, 150, "trtAcc")], "AK4: line 1149 within the walk's time (acc+40 .. acc+150, the fights holding her path)")
    acts += [heard("1150", 320, mk="p34")]
    acts += say_read("t34", [("1150", 110, 320, "trtAcc")], "AK5: line 1150 within the walk's time (acc+110 .. acc+320)")
    chk = [P_ARKO_FLAGS(), moved_ok("mv", "Arko'narin"),
           E("ts say1149=ok", "lua", after="t14", before="t14e", mn=1,
             quote="AK4: at point 14 (a 6 s wait) she says -1001149 \"all these candles\" (`fw:382-384`; a part of the text is matched) at about acc+59 (132 yd at 2.5 yd/s, the first move 2.5 s in, 4 s at point 0; clock window acc+40 .. acc+150); D6"),
           E("ts say1150=ok", "lua", after="t34", before="t34e", mn=1,
             quote="AK5: at point 34 (a 5 s wait) she says -1001150 \"Over there\" and runs from here (`fw:385-388`) at about acc+137 (clock window acc+110 .. acc+320, the fights holding her path); D6")]
    s_walk = Step("Walk", "One follows her through the cave and defends her: she says her lines at points 14 and 34 (AK4, AK5)", acts, chk, timeout=720)

    # Chest
    acts = alive_read("al3")
    acts += [until("trtke(true, 3, false) if trtMv == false or not trtSay['1150'] then return true end return GetTime() - trtSay['1150'] >= 15", every=0.5, mx=70,
                  c="the lead follows and defends to p34+15 (she runs from point 34)"),
            FACE, lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(0.5),
            mark("ch"), A({"shot": "ch"}, "AK6: the chest at point 38, a shot at p34+15 (recorded)")]
    acts += [heard("1152", 90, mk="p40"), w(1),
             lua("for _, m in ipairs(trtEn) do TargetByName(m, true) end return 'fw esc pick'", "the escort is picked by the old name too: the client matches a unit by its guid's entry"), w(0.8)]
    acts += lread("nm", "return 'fw esc=' .. tostring(UnitName('target'))", "AK8: the escort's name as the client shows it at p40+1")
    acts += say_read("t40", [("1152", 5, 90, "(trtSay['1150'] or 0)")], "AK8: line 1152 within p34+5 .. p34+90")
    acts += [until("trtke(true, nil, true) if trtMv == false then return true end return trtSay['1153'] ~= nil or GetTime() - (trtSay['1152'] or GetTime()) >= 10",
                   every=0.5, mx=24, mk="p41",
                   c="the lead defends her without a swing until line 1153 is heard (point 41, 4 s after point 40: the Legionnaires of the ambush appear with it), at most to p40+10"),
             w(1), mark("p41e")]
    chk = [P_ARKO_FLAGS(), moved_ok("mv", "Arko'narin"), P_ALIVE("al3"),
           E("Strength of Arko'narin", "combat", after="s3", before="p41e", mn=1,
             quote="AK7: point 39: she casts 18163 Strength of Arko'narin on herself (`fw:394-396`) about 16 s after -1001150 (5 s at point 34, 59.5 yd run, 4 s at point 38): "
                   "\"... begins to cast Strength of Arko'narin\" or \"... gains Strength of Arko'narin\" in s3 .. p41+1 (s3 about p34+1.5, p41 about p34+24; a window to a mark, "
                   "so the step does not hold past the ambush); D6"),
           E("ts say1152=ok", "lua", after="t40", before="t40e", mn=1,
             quote="AK8: point 40: she says -1001152 \"All I need now is a golden lasso.\" (SAY_FOUND_EQUIPMENT, `fw:397-405`; a part is matched) at about p34+20, in p34+5 .. "
                   "p34+90; D6 (-1001151 is her 25 % aggro line, `fw:353-356`: recorded only)"),
           E("fw esc=Arko'narin", "lua", after="nm", before="nme", mn=1,
             quote="AK8: at p40 she faces the player and becomes Arko'narin 11018 (`UpdateEntry`, `fw:397-405`): the re-selected unit's name is \"Arko'narin\" at p40+1; D6"),
           E("seen %d " % LEGION_E, "wire", after="p40", before="p41e", mn=3, per_unit=True,
             quote="AK9: 4 s later, at point 41 (the same spot), three Jaedenar Legionnaires 9862 appear 50 yd off and run at her (`fw:406-411`, `fw:361-366`): three `seen 9862` "
                   "in p40 .. p41+1 (they come in the server tick of -1001153, heard at p41); D6"),
           EYES("ch", "AK6: point 38: she uses the chest 176225 and kneels (`fw:389-393`); a shot at p34+15, recorded, no call reads it")]
    s_chest = Step("Chest", "She runs to the chest: Strength of Arko'narin, she becomes Arko'narin and says her line (AK6-AK8)", acts, chk, timeout=300)

    # Ambush
    acts = [mark("a"), lua("trtDie = {} trtDieN = 0 trtAoeAt = (trtSay['1153'] or GetTime()) + 5 return 'fw aoe at p41+5'",
                           "the death counts start afresh; the FALLBACK `.aoedamage` is armed for p41+5 (the count is recorded): she runs at the three and lives about 25 s "
                           "against them (i3-20261115-201145: in melee from 20:17:41.6, dead at 20:18:05.7), and the lead's swing cannot reach a foe the client will not "
                           "follow; a FALLBACK at a+60 came after her death and missed the third, gone home out of its 30 yd")]
    acts += alive_read("al4")
    acts += say_read("t41", [("1153", 0, 9, "(trtSay['1152'] or 0)")], "AK9: line 1153 within p40 .. p40+9")
    acts += [until("trtke(true, nil, false) if trtMv == false then return true end return (trtDie['%s'] or 0) >= 3" % esc(LEGION), every=0.5, mx=190, mk="a3",
                   c="the lead assists her and fights each Legionnaire at reach (the swing only within 9.9 yd); FALLBACK `.aoedamage` at p41+5 if any lives (count recorded); until three \"Jaedenar Legionnaire dies.\"")]
    acts += lread("lr", "return 'fw legion deaths=' .. tostring(trtDie['%s'] or 0) .. ' aoe=' .. tostring(trtAoeN or 0) .. ' go=' .. tostring(trtKgN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' ' .. trtyes('1151')" % esc(LEGION),
                  "a record, not judged: the deaths, the FALLBACK blows and hops and the swings of the ambush (AK18: Mortal Strike and Cleave are only in the combat log), and her 25 % aggro "
                  "line -1001151")
    chk = [P_ARKO_FLAGS(), moved_ok("mv", "Arko'narin"), P_ALIVE("al4"),
           E("ts say1153=ok", "lua", after="t41", before="t41e", mn=1,
             quote="AK9: point 41 (4 s after point 40): she says -1001153 \"DIE DEMON DOGS!\" (SAY_ESCAPE_DEMONS, `fw:406-411`; a part is matched) in p40 .. p40+9; D6"),
           E("%s dies." % LEGION, "combat", after="a", before="lre", mn=3,
             quote="AK9: the three Legionnaires die (the lead's blows and, if one lives to p41+5, the FALLBACK `.aoedamage`, its count in the record): three \"Jaedenar Legionnaire dies.\" in a .. the record "
                   "(a is the step's start, about p41+1, before the FALLBACK; the wait for them is at most 95 s) "
                   "(no `max`: a Legionnaire of the DB, guid 40617, stands 18 yd from the chest and the FALLBACK's 30 yd may take it too); D6")]
    s_amb = Step("Ambush", "Three Jaedenar Legionnaires ambush her at point 41: the line and the fight (AK9)", acts, chk, timeout=330)

    # Out
    acts = [lua("trtAoeAt = nil return 'fw out armed'")] + alive_read("al5")
    acts += [heard("1154", 330, mk="p104", c="the lead follows and defends her to the way out: line 1154 at point 104 (5 s wait), at most 330 s")]
    acts += lread("o4", "return trtyes('1154')", "AK11: line 1154 heard")
    chk = [P_ARKO_FLAGS(), moved_ok("mv", "Arko'narin"), P_ALIVE("al5"),
           E("ts said1154=yes", "lua", after="o4", before="o4e", mn=1,
             quote="AK11: point 104 (a 5 s wait): she says -1001154 \"Fresh air at last\" outside (`fw:415-417`; a part is matched), heard by the lead; D6")]
    s_out = Step("Out", "She comes out of the cave and says her line (AK11)", acts, chk, timeout=420)

    # Trey
    acts = [lua("trtAoeAt = nil trtDie = {} trtDieN = 0 trtGoT = nil return 'fw trey armed'", "the death counts start afresh; the FALLBACK is armed at -1001157 (below)")]
    acts += [lua("for _, m in ipairs(trtEn) do TargetByName(m, true) end return 'fw esc pick'", "the escort is picked by name (she waits at point 104)"), w(0.5),
            lua("if trtMv == false then return 'fw tg=none' end trtNear = (UnitExists('target') and UnitHealth('target') > 0 and CheckInteractDistance('target', 2)) and true or false "
                "if not trtNear then SendChatMessage('.gm on', 'SAY') SendChatMessage('.go xyz 4870 -395 350.6 1', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') trtGoT = GetTime() return 'fw tg=fallback' end return 'fw tg=walked'",
                "FALLBACK (none after her death): the follow did not bring the lead within 11 yd of her at point 104 (the follow walks straight and the way up the slope to it holds him "
                "at a wall: i2-20261115-220957 stood 50 yd off from 22:19:52, i3-20261115-222446 22 yd off and 12 yd below from 22:34:29, and the blow could not "
                "reach Trey): `.go xyz` 4 yd west of her spot, toward Trey's (recorded)"),
            until("return trtGoT == nil or GetTime() - trtGoT >= 3", every=0.5, mx=12, c="after the hop (if any) 3 s to land")]
    acts += alive_read("al6")
    acts += [until("trtAoeAt = trtSay['1157'] and trtSay['1157'] + 5 or (trtSay['1156'] and trtSay['1156'] + 9) or nil trtke(true, nil, false) if trtMv == false then return true end "
                  "return (trtDie['%s'] or 0) >= 1" % esc(TREY), every=0.5, mx=190, mk="tk",
                  c="the lead follows and defends her; the Spirit of Trey Lightforge dies by her hand, the lead's or the FALLBACK blow at 1157+5 (1156+9 if -1001157 is not heard; -1001157 is her "
                    "aggro line at Trey; she died to him at 1157+16.7 in i2-20261115-220957, with the lead out of the blow's reach; count recorded)")]
    acts += lread("tr", "return trtbefore('1156', '1157') .. ' ' .. trtsayat('1155', trtSay['1154'], 3, 10) .. ' ' .. trtsayat('1156', trtSay['1154'], 5, 16) .. ' ' .. "
                        "trtsayat('1157', trtSay['1154'], 5, 16) .. ' aoe=' .. tostring(trtAoeN or 0) .. ' go=' .. tostring(trtKgN or 0)",
                  "AK12 / AK13: the monster-say record: the lines of the Trey scene within p104+3 .. p104+16 and their order")
    chk = [P_ARKO_FLAGS(), moved_ok("mv", "Arko'narin"), P_ALIVE("al6"),
           E("seen %d " % TREY_E, "wire", after="s6", within=12, mn=1,
             quote="AK12: point 105: the Spirit of Trey Lightforge 11141 appears at (4844.839, -395.763, 350.603) (`fw:418-420`, `fw:367-369`): wire `seen 11141` in p104+3 .. p104+10; D6"),
           E("ts say1155=ok", "lua", after="tr", before="tre", mn=1, quote="AK12: and yells -1001155 \"BETRAYER!\" in p104+3 .. p104+10; D6"),
           E("ts say1156=ok", "lua", after="tr", before="tre", mn=1,
             quote="AK13: point 106: she says -1001156 \"What was that?! Trey? TREY?\" (`fw:421-427`) in p104+5 .. p104+16; D6"),
           E("ts say1157=ok", "lua", after="tr", before="tre", mn=1,
             quote="AK13: point 107: she attacks Trey and her aggro says -1001157 \"You kept me in the cell for too long, monster!\" (`fw:353-356`) in p104+5 .. p104+16; D6"),
           E("fw order 1156<1157=ok", "lua", after="tr", before="tre", mn=1, quote="AK13: -1001156 comes before -1001157; D6"),
           E("%s dies." % TREY, "combat", after="s6", before="tre", mn=1, mx=1,
             quote="AK13: the Spirit of Trey Lightforge dies in s6 .. the record after the wait for his death (at most 95 s; her blows, the lead's or the FALLBACK "
                   "`.aoedamage` at 1157+5, its count in the record; a window to a mark, so the step does not hold past her last points); D6")]
    s_trey = Step("Trey", "At the way out she meets the Spirit of Trey Lightforge: the yell, her lines, his death (AK12, AK13)", acts, chk, timeout=330)

    # End
    acts = [lua("trtAoeAt = nil return 'fw end armed'")] + alive_read("al7")
    acts += [heard("1158", 90, mk="e", c="the lead follows and defends her until line 1158 (point 108, a 5 s wait), at most 90 s"),
            hold_to("trtSay['1158']", 1)]
    acts += status_reads("eq", Q_ARKO, "AK15: the quest as the server holds it at point 109 (COMPLETE)", n=9, gap=1.0)
    acts += [until("trtke(true, 3, false) if trtMv == false then return true end return not trtSay['1158'] or GetTime() - trtSay['1158'] >= 31.5", every=0.5, mx=153,
                   c="the lead follows and defends her to 1158+31.5 (her last points: a foe on her holds her path and her end; w1-20261115-232727: a patrolling "
                     "7112 took her 0.7 yd short of point 111 at e+9 and she fought it past e+30), the FALLBACK `.aoedamage` 3 s into its fight (count recorded)")]
    acts += lread("e8", "return trtyes('1158') .. ' aoe=' .. tostring(trtAoeN or 0) .. ' go=' .. tostring(trtKgN or 0)",
                  "AK14: line 1158 heard; the FALLBACK blows and hops of the escort (recorded)")
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_ARKO, "FALLBACK, cleanup: 5203 leaves the log"), w(1), NO_TARGET, w(0.5)]
    chk = [P_ARKO_FLAGS(), moved_ok("mv", "Arko'narin"), P_ALIVE("al7"),
           E("ts said1158=yes", "lua", after="e8", before="e8e", mn=1,
             quote="AK14: point 108 (a 5 s wait): she faces the player and says -1001158 \"This is all my fault\" (`fw:428-432`; a part is matched); D6"),
           E("Quest ID: %d - [COMPLETE]" % Q_ARKO, "chat", after="eq", before="eqe", mn=1,
             quote="AK15: point 109: 5203 is complete for the player at reward distance (`fw:433-436`, `pl:15994`): `.quest status` \"[COMPLETE]\" in e+1 .. e+10; D6: equal on both modes "
                   "(the rows run the credit, update 20261118130000)"),
           E("gone %d " % ARKO2_E, "wire", after="e+3", within=27, mn=1,
             quote="AK16: after point 111 the path ends: she disappears (`esc:256-287`): wire `gone 11018` in e+3 .. e+30; D6")]
    s_end = Step("End", "She says her last line, 5203 completes and she disappears (AK14-AK16)", acts, chk, timeout=240)

    steps = finish(setup, [accept, s_walk, s_chest, s_amb, s_out, s_trey, s_end])
    add("fw-arkonarin", "Rescue-From-Jaedenar",
        "Felwood: Rescue From Jaedenar -- Arko'narin's escort from the cage, the chest, the ambush, the way out, Trey, the credit (W2, AK1-AK5, AK7-AK9, AK11-AK16)",
        steps, 1000, SETUP_WHY + "; the clear within 45 yd of the cage", "clear",
        "the Setup's `.aoedamage` (GM off, after the wait for her) clears the hostiles within 45 yd of the cage, again while a woken foe is on the lead; along the way the lead defends her, a foe of hers is the lead's (the FALLBACK blow 3 s into its fight, "
        "count recorded); the ambush's, Trey's and the cave's fights are the card's own",
        {}, [
            "Lead faction: One (Alliance): 5203 has no team gate (both teams), its ender Jessir Moonbow stands at Talonbranch Glade (Alliance). Measures W2, AK1-AK5, AK7-AK9, AK11-AK16 "
            "(SHEET 5: Setup, Accept, Walk, Chest, Ambush, Out, Trey, End; Captured Arko'narin 11016 at guid 40428, the quest 5203, the escort 11016 in `script_waypoint`). `[setup]`: "
            "`quests_rewarded = [5202]` (5203's PrevQuestId: without it she offers nothing), `quests_absent = [5203]`. The lead follows her (FollowUnit, a player's), assists her target and fights it at reach (the swing only within 9.9 yd, never with a foe still "
            "running in); the client will not follow a foe, so a lead whose foe of hers is beyond reach follows her again and takes her target back, and after 6 s "
            "beyond reach hops to her live spot by `.go creature 40428` (FALLBACK, at most once in 10 s, recorded; w2-20261115-231944: the lead stood about 30 yd off "
            "while a Legionnaire 7118 killed her); her death ends the waits and every later step is cannot-judge by the premise \"she is alive\". The FALLBACK `.aoedamage` (3 s into a foe's fight on the way, at p41+5 in the ambush, at 1157+5 at Trey; every count recorded) lets her live to her end. At Trey a lead the follow left more than 11 yd from her at point 104 hops to her spot by `.go xyz` (FALLBACK, recorded). The "
            "escort's lines are judged by the monster-say record in clock windows from the accept and from the earlier lines, each wide for the fights that hold her path; the marks are "
            "set when a line is heard. The walk reads her distance from her spawn at acc+40: a world where she has not moved (neither the module nor the rows) ends every wait at once and the later steps are "
            "cannot-judge by that premise. After her change at point 40 she is picked by the old name too (the client matches a unit by its guid's entry); AK8 reads the name the client "
            "shows. AK6 (the chest) is a shot at p34+15, recorded. LAB QUESTIONS OPEN: 7.3 (the hostiles of Shadow Hold along points 0-41 and outside, the follow in the cave, the "
            "FALLBACK counts, the times p14 / p34 / p104), 7.4 (the cage and the chest, shots), 7.5 (the respawned unit, read once by hand). No KNOWN FAILS: the rows (update 20261118130000) play the subject on i3 / w1, so every step is judged on both modes "
            "(D6: the rows start the escort). AK6, AK10, AK17-AK22 are U / E. ORDER: fw-arkonarin-lost runs BEFORE "
            "fw-arkonarin on one world (it leaves her despawned for 300 s; this card's Setup waits up to 340 s for her). About 11 min. RERUN: after the escort she is back 300 s later. "
            "Not covered: AK6 (shot), AK10, AK17-AK22.",
        ])


def card_arkonarin_lost():
    setup = arko_setup("Setup: god mode, one hop to the cage, her wait, the clear within 45 yd (GM off) and its guard, her flags and AI class read (W2)")
    accept = arko_accept()
    # Away
    acts = [hold_to("trtAcc", 6, c="the lead stands by her to acc+6 (line 1148 is heard by then)"), say(".gm on", "FALLBACK, GM-set (DECISIONS 7): the way away, a hop out of the cave"), w(1),
            say(AWAY, "FALLBACK, GM-set: `.go xyz` outside the cave, 136 yd from her cage (the escort's lost check is 100 yd)"), w(6)]
    acts += list(GM_OFF) + [w(2)]
    acts += from_point("aw", ARKO_AT[0], ARKO_AT[1], "the lead's distance from her spawn (the escort started 6 s ago: she is in the cave)")
    acts += [lua("return (trtD and trtD > 100) and ('fw away=ok d=' .. string.format('%.0f', trtD)) or 'fw away=off'", "the lead is beyond 100 yd of her cage"), w(1), mark("aw2")]
    chk = [P_ARKO_FLAGS(),
           E("fw away=ok", "lua", after="aw", before="aw2", mn=1, premise=True,
             quote="the lead stands beyond 100 yd of her cage (the hop out of the cave, GM-set, recorded); otherwise the lost check cannot be judged")]
    s_away = Step("Away", "The lead leaves the cave by `.go xyz` (GM-set), beyond 100 yd of her (AK19 premise)", acts, chk, timeout=150)

    # Lost
    acts = status_reads("ls", Q_ARKO, "AK19: the quest as the server holds it after the lost check (FAILED for the group's incomplete members)", n=11, gap=1.0)
    acts += [say(".gm on", "FALLBACK, a GM verb: the hop back to her cage"), w(1), say(".go creature %d" % ARKO_G, "FALLBACK: the one hop to her spawn"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += [lua("ClearTarget() TargetByName('%s', true) return 'fw cap pick'" % esc(ARKO), "the player tries to pick Captured Arko'narin by name"), w(1), mark("nc"),
             lua("if UnitName('target') == '%s' then return 'fw cap=present' end return 'fw cap=none'" % esc(ARKO), "AK19: whether a unit of that name is picked"), w(1), mark("nce")]
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_ARKO, "FALLBACK, cleanup: 5203 leaves the log"), w(1), NO_TARGET, w(0.5)]
    chk = [P_ARKO_FLAGS(),
           E("fw away=ok", "lua", after="aw", before="aw2", mn=1, premise=True, quote="the lead was beyond 100 yd of her cage (the Away step); otherwise cannot judge"),
           E("Quest ID: %d - [FAILED]" % Q_ARKO, "chat", after="ls", within=12, mn=1,
             quote="AK19: her player is beyond 100 yd while she is out of combat: the lost check (every 5 s, `esc:311-331`) fails 5203 for the group's INCOMPLETE members (`pl:16011`): "
                   "`.quest status 5203` says \"[FAILED]\" in l .. l+12; D6"),
           E("fw cap=none", "lua", after="nc", before="nce", mn=1,
             quote="AK19: she is put home and disappears (`esc:168-180`, `esc:336-353`, a respawn in 300 s): at the cage no \"Captured Arko'narin\" can be picked in l+15 .. l+25; D6")]
    s_lost = Step("Lost", "The lost check fails 5203 and she disappears (AK19)", acts, chk, timeout=240)

    steps = finish(setup, [accept, s_away, s_lost])
    add("fw-arkonarin-lost", "Rescue-From-Jaedenar",
        "Felwood: Rescue From Jaedenar, the lost check -- the lead beyond 100 yd, 5203 fails, she disappears (W2, AK1-AK3, AK19)",
        steps, 150, SETUP_WHY + "; the clear within 45 yd of the cage", "clear",
        "the Setup's `.aoedamage` (GM off, after the wait for her) clears the hostiles within 45 yd of the cage, again while a woken foe is on the lead; the lead leaves by a GM hop outside the cave (the demons by Jaedenar's exit are not fought: god mode)",
        {}, [
            "Lead faction: One (Alliance): 5203 has no team gate (both teams). Measures W2, AK1-AK3, AK19 (SHEET 5: Setup, Accept, Away, Lost). `[setup]`: `quests_rewarded = [5202]` (5203's PrevQuestId: without it she offers nothing), `quests_absent = [5203]`. The "
            "Setup and the Accept are fw-arkonarin's. Away: at acc+6 the lead leaves the cave by `.go xyz` to (4880, -390, 352), 136 yd from her cage, recorded as GM-set (DECISIONS 7), "
            "and his distance is read (premise > 100 yd). Lost: `.quest status 5203` eleven times a second apart: \"[FAILED]\" in l .. l+12 (AK19); then the hop back to her spawn and "
            "the premise that no \"Captured Arko'narin\" can be picked (she is despawned for 300 s). The 5203 quest is removed at the end. LAB QUESTION 7.8 OPEN: the spot beyond 100 yd "
            "and the lost check's 5 s period; she is out of sight there, so the read is `.quest status`, not the wire. No KNOWN FAILS: the rows (update 20261118130000) play the subject on i3 / w1, so every step is judged on both modes "
            "(D6: the rows start the escort). ORDER: this card runs BEFORE fw-arkonarin on one "
            "world (she is despawned for 300 s after it). About 2 min. Not covered: AK20 (the group rule, the core's shared rule measured by Westfall's wf-tome-group).",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Arei
def card_arei():
    acts = setup_open(LEAD, "", ".go object %d" % FOCUS_G, "the Arei Spell Focus (no game_tele names the place)", clear=False)
    acts += [SELF, w(0.5), say(".additem 11445 1", "FALLBACK, setup: the Flute of the Ancients (the farming is not the subject)"), w(1), NO_TARGET, w(0.5)]
    acts += list(GM_OFF) + [w(2)]
    acts += clear_gm_off(30, "the focus's ground before the flute")
    acts += lab_proof()
    acts += lread("fb", "return 'fw flute=' .. trtcount(11445)", "the flute is in the bags")
    chk = [E("fw flute=1", "lua", after="fb", before="fbe", mn=1, premise=True, quote="the flute is in the bags (the Setup's `.additem`); otherwise the card cannot be judged"),
           F("seen %d " % AREI_E, "wire", after="s0", before="su", premise=True,
             quote="Arei is not summoned yet at the focus (no earlier run's summon, 50 min); otherwise the flute's summon cannot be judged")]
    acts += [mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to the Arei Spell Focus, the Flute of the Ancients, the clear within 30 yd (GM off)", acts, chk, control=True)

    # Flute
    acts = [lua("trtAcc = nil return trtwatch()", "the record is armed afresh")]
    acts += lread("fl", "return trtuse(11445)", "AR1: the lead uses the Flute of the Ancients at the focus (UseContainerItem; the spell 15033 sends event 3839)")
    acts += pick_unit(AREI, every=0.5, mx=24)
    acts += aiinfo_read("fa", "the selected Arei")
    chk = [E("ts use=11445", "lua", after="fl", before="fle", mn=1, premise=True, quote="the flute was used (the bag scan found it); otherwise the summon cannot be judged"),
           E("seen %d " % AREI_E, "wire", after="fl+1", within=7, mn=1,
             quote="AR1: the Flute at the Arei Spell Focus casts 15033 and sends event 3839: Arei 9598 appears at (5998.7, -1208, 377.75) in fl+1 .. fl+8 (base rows, equal on both modes)")]
    chk += aiinfo_checks("fa", CLS_AREI, "Arei", ROWS_AI)
    s_fl = Step("Flute", "The lead uses the Flute of the Ancients at the focus: Arei appears (AR1, W2)", acts, chk, timeout=120)

    # Accept
    acts = near_click(AREI, AREI, "the player's click on Arei opens her quest dialog (4261, her ender Kayneth Stillwind is in Ashenvale)")
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += accept_press(QT_AREI, c="the player presses Accept on 4261 \"Ancient Spirit\" (the module's accept hook starts the escort at it)")
    acts += npc_info("f1", "AR2 / AR3: at the accept + 1 s her npc flags and faction (GM mode stays off: the command asks the account's level)")
    acts += status_read("qs", Q_AREI, "AR4: the quest as the server holds it at about acc+3 (INCOMPLETE: the event flag waits on the escort's end)")
    acts += [hold_to("trtAcc", 4.5)]
    acts += lread("ap", "return trtAcc and 'fw accept=pressed' or 'fw accept=none'", "the accept was pressed (the flow, not the dialog's text)")
    acts += say_read("sy", [("1159", -1, 4.5, "trtAcc")], "AR2: line 1159 within acc .. acc+4")
    chk = [E("fw accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True, quote="the accept was pressed on Arei's quest dialog; otherwise the step cannot be judged"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_AREI, "chat", after="qs", before="qse", mn=1,
             quote="AR4: 4261 carries the event flag on both modes (QUEST_SPECIAL_FLAG_EXPLORATION_OR_EVENT, the world update 20261118150000), so it is not complete "
                   "at the accept: `.quest status` says \"[INCOMPLETE]\"; equal on both modes"),
           E("Faction: 113.", "chat", after="f1", before="f1e", mn=1,
             quote="AR2: the accept starts a walking escort with faction 113 (passive, back at respawn, `fw:674-686`): `.npc info` at acc+1 says \"Faction: 113.\"; D7: equal on both modes (update 20261118130000)"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="AR3: her npc flags go to 0 (`esc:517`): \"npcFlags: 0.\"; D7"),
           E("ts say1159=ok", "lua", after="sy", before="sye", mn=1,
             quote="AR2: she says -1001159 \"Please, help me to get through this cursed forest\" to the player (`fw:674-686`; a part is matched) in acc .. acc+4; D7")]
    s_acc = Step("Accept", "The lead accepts 4261 through Arei's dialog: she walks, faction 113, npc flags 0, her first line, the quest not yet complete (AR2-AR4)", acts, chk, timeout=150)

    # Walk
    P_AFLAGS = E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1, premise=True,
                 quote="the escort started: her npc flags are 0 at the accept + 1 s (the Accept step's read, AR3); otherwise (a world with neither the module nor the rows) she stands and there is nothing to follow")
    acts = [esc_arm([AREI], "trtMv = nil "),
            until("trtke(true, 3, false) return GetTime() - (trtAcc or 0) >= 40", every=0.5, mx=100,
                  c="the lead follows her and defends her (a swing only within 9.9 yd, FALLBACK `.aoedamage` 3 s into a foe's fight, count recorded; AR6 / AR7: the Irontrees and Toxic Horrors "
                    "of the way are the lead's) to acc+40")]
    acts += moved_read("mv", AREI, 5998.7, -1208.0, 25, "AR5: at about acc+40 her distance from the summon point")
    acts += [heard("1163", 560, mk="p36", c="the lead follows and defends her through Irontree Woods until line 1163 is heard (point 36, the stop), at most 560 s (951 yd at 3.08 yd/s "
                                             "is about 310 s, the rest for the fights; a world where she stands ends it at once)"),
             lua("trtDie = {} trtDieN = 0 return 'fw stop deaths armed'", "the death counts start at the stop (the Irontrees killed on the way are not the stop's)")]
    acts += pick_unit(AREI, mx=8)
    acts += unit_gps("ew", 6574.57, -1204.59, 40, "AR5: Arei at the stop, against point 36 of `script_waypoint` 9598 (6574.57, -1204.59)")
    chk = [P_AFLAGS, moved_ok("mv", "Arei"),
           E("move %d " % AREI_E, "wire", after="s3", within=35, mn=3,
             quote="AR5: she walks points 0-35 (`swp` 9598, `esc:249-334`): at least three wire moves of 9598 in s3 .. s3+35 (s3 about acc+5; the step holds to acc+40); D7: "
                   "equal on both modes (update 20261118130000)"),
           E("ts ew ok", "lua", after="ew", before="ewe", mn=1,
             quote="AR5: she reaches the stop: within 40 yd (2D) of point 36 (6574.57, -1204.59), east of her summon point; D7"),
           E("seen %d " % STOMPER_E, "wire", anchor="to 6574.6 -1204.6 ", after="s3", within=14, mn=1, mx=1, per_unit=True,
             quote="AR8: point 36: an Irontree Stomper 7139 appears 9 yd from her and attacks her (`fw:629-640`, `fw:605-617`, 60 s despawn out of combat): one wire `seen 7139` "
                   "within 14 s of her move to point 36 (the wire line \"to 6574.6 -1204.6\", 18.6 yd before it, about 6 s at 3.08 yd/s; the summons come in the same server tick "
                   "as -1001163, so a window from its mark, set when the line is heard, would open after them); no Irontree of the DB stands within 130 yd of point 36; D7"),
           E("seen %d " % WANDERER_E, "wire", anchor="to 6574.6 -1204.6 ", after="s3", within=14, mn=2, mx=2, per_unit=True,
             quote="AR8: and two Irontree Wanderers 7138: two wire `seen 7138` within 14 s of her move to point 36; D7")]
    s_walk = Step("Walk", "The lead follows her east through Irontree Woods and defends her: she walks to point 36 (AR5; AR6 / AR7 recorded)", acts, chk, timeout=720)

    # Stop
    acts = [lua("trtAoeAt = nil return 'fw stop armed'", "no FALLBACK blow is armed yet (the death counts started at p36, in the Walk step)"),
            lua("if trtMv == false then return 'fw stop walk=skip' end return 'fw stop walk'", "a record: the walk to her follows"),
            walk(6570.5, -1204.6, "the lead walks up to her at point 36 (6574.57, -1204.59), to 4 yd west of it, as a player does: the tick follows her but never a foe "
                                  "(the client refuses to follow a hostile, ERR_INVALID_FOLLOW_TARGET), so from where her stop left him no swing reaches the three "
                                  "(i1-20261115-193809: he stood 15 yd off at 6559.5, -1210.2 and swung 0 times while she lived)"),
            until("trtke(true, nil, true) if trtMv == false or not trtSay['1163'] then return true end return GetTime() - trtSay['1163'] >= 6", every=0.5, mx=40,
                  c="the lead defends her without a swing while the Stomper and the Wanderers run in (a swing from 9.9 yd is refused on a runner)"),
            lua("trtAoeAt = (trtSay['1163'] or GetTime()) + 20 return 'fw aoe at p36+20'",
                "the FALLBACK `.aoedamage` is armed for p36+20 (the count is recorded): she lives about 55 s against the three (i1-20261115-193809: dead at "
                "19:48:13, p36+59; i3-20261115-194843: dead at 19:58:43, p36+56), so a FALLBACK at p36+90 came after her death and no dialogue followed")]
    acts += lread("tz", "return trtyes('1163') .. ' ' .. trtsayat('1162', (trtSay['1163'] or 0), -1, 5)", "AR8 / AR9: line 1163 heard; line 1162 within p36-1 .. p36+5")
    acts += [until("trtke(true, nil, false) if trtMv == false or not trtSay['1163'] then return true end if (trtDie['Irontree Stomper'] or 0) >= 1 and (trtDie['Irontree Wanderer'] or 0) >= 2 then "
                   "trtK3 = GetTime() return true end return false", every=0.5, mx=260, mk="k3",
                   c="the lead assists her and fights all three (the Stomper and the two Wanderers) at reach, none left to despawn; FALLBACK `.aoedamage` at p36+20 (count recorded); until the three "
                     "\"dies.\" lines")]
    acts += lread("kr", "return 'fw stop deaths=' .. tostring(trtDieN or 0) .. ' aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the deaths, the FALLBACK blows and the swings")
    chk = [P_AFLAGS, moved_ok("mv", "Arei"),
           E("ts said1163=yes", "lua", after="tz", before="tze", mn=1,
             quote="AR8: point 36: the escort pauses and she says -1001163 \"That I must fight against my own kind deeply saddens me\" (`fw:629-640`; a part is matched); D7"),
           E("ts say1162=ok", "lua", after="tz", before="tze", mn=1,
             quote="AR9: she says -1001162 \"I sense the taint of corruption upon this ...\" to the Stomper (`fw:609-611`; a part is matched) in p36-1 .. p36+5; D7"),
           E("Irontree Stomper dies.", "combat", after="s4", before="kre", mn=1, mx=1,
             quote="AR10: the three dead start the dialogue (`fw:632-641`): the Stomper dies once in s4 .. the record after the third death (the stop's fight, from the step's "
                   "start; the lead's blows, the FALLBACK `.aoedamage` at p36+20, its count in the record; a window to a mark, so the step does not hold past the dialogue); D7"),
           E("Irontree Wanderer dies.", "combat", after="s4", before="kre", mn=2, mx=2, quote="AR10: and the two Wanderers die in s4 .. the record; D7"),
           F("Arei dies.", "combat", after="s4", before="kre",
             quote="AR10: she outlives the stop's fight (the lead and the FALLBACK kill the three first): no \"Arei dies.\" in s4 .. the record; a dead Arei has no dialogue "
                   "(i1-20261115-193809 and i3-20261115-194843: she died at p36+59 and p36+56)")]
    s_stop = Step("Stop", "At point 36 she stops: her line, the Stomper and the Wanderers appear and attack her, the lead kills all three (AR8-AR10)", acts, chk, timeout=420)

    # Ashenvale: the fixed behaviour, in the module (d8b11a3de) and in the rows
    acts = [until("if trtMv == false or not trtK3 then return true end return trtSay['1165'] ~= nil or GetTime() - trtK3 >= 20", every=0.5, mx=60,
                  c="the lead stands by her until line 1165 is heard (the next line of the dialogue), at most 20 s after the third death")]
    acts += lread("as", "return trtyes('1164') .. ' ' .. trtbefore('1164', '1165')", "AR11: line 1164 heard, and before line 1165")
    chk = [P_AFLAGS, moved_ok("mv", "Arei"),
           E("ts said1164=yes", "lua", after="as", before="ase", mn=1,
             quote="AR11 (the FIXED behaviour: the module says the line whether or not her victim is left, DECISIONS item 2): step 1 of the dialogue says -1001164 \"Ashenvale lies down this "
                   "path\" (a part is matched) after the three deaths (`fw:571-578`); the fix is in the module (fork/1181dev d8b11a3de, live on i1 / i2 / w2 from build d227e529; a world on the old module goes red there)"),
           E("fw order 1164<1165=ok", "lua", after="as", before="ase", mn=1,
             quote="AR11: and it comes before -1001165; the module fix (d8b11a3de) says it on the C++ worlds")]
    s_ash = Step("Ashenvale", "The dialogue's first step says Arei's \"Ashenvale\" line (AR11, the fixed behaviour)", acts, chk, timeout=120)

    # End
    acts = [until("if trtMv == false or not trtK3 then return true end return trtSay['1167'] ~= nil", every=0.5, mx=90, mk="t",
                  c="the lead stands by her until line 1167 is heard (the dialogue's last line), at most 45 s"),
            hold_to("trtSay['1167']", 13, c="the lead stands by her to 1167+13: she disappears when point 36's 19 s wait has run out (AR14)")]
    acts += lread("en", "return trtsayat('1165', (trtK3 or 0), -2, 8) .. ' ' .. trtsayat('1166', (trtK3 or 0), 6, 16) .. ' ' .. trtsayat('1167', (trtK3 or 0), 10, 24)",
                  "AR12 / AR13: the dialogue's lines against the clock of the third death (k3)")
    acts += status_read("qd", Q_AREI, "AR4: the quest after her last line (COMPLETE: her credit to the group, `fw:606`)")
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_AREI, "FALLBACK, cleanup: 4261 leaves the log"), w(1), NO_TARGET, w(0.5)]
    chk = [P_AFLAGS, moved_ok("mv", "Arei"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_AREI, "chat", after="qd", before="qde", mn=1,
             quote="AR4: at -1001167 she gives 4261 to the group (`fw:606`; the rows' explored step to the group): `.quest status` after her last line says "
                   "\"[COMPLETE] - Rewarded: No\"; equal on both modes"),
           E("ts say1165=ok", "lua", after="en", before="ene", mn=1,
             quote="AR12: step 2: she says -1001165 \"I feel... something strange...\" (`fw:579-590`; a part is matched) at about k3+4 (the dialogue timer is 4 s from her "
                   "Reset; step 1 says -1001164 and sets no timer, so step 2 follows at the next update) in k3-2 .. k3+8; D7"),
           E("ts say1166=ok", "lua", after="en", before="ene", mn=1,
             quote="AR12: step 3, 7 s later: she says -1001166 \"my form has now changed\" in k3+6 .. k3+16 (about k3+11: step 2 sets 7 s); D7"),
           E("spell 14888 by %d hit on %d " % (AREI_E, AREI_E), "wire", after="s6", within=20, mn=1,
             quote="AR12: and casts 14888 Arei Transform on herself (the display of 9599; attributes 0x180, hidden from the combat log, so no \"gains\" line): wire "
                   "`spell 14888 by 9598 hit on 9598` in s6 .. s6+20 (s6 is -1001165 heard, the cast 7 s later; both modes, i1-20261115-220535, i3-20261115-220434); D7"),
           E("ts say1167=ok", "lua", after="en", before="ene", mn=1,
             quote="AR13: step 4, 5 s later: she says -1001167 \"my spirit will finally be at peace\" (`fw:591-598`) in k3+10 .. k3+24 (about k3+16: step 3 sets 5 s; her 19 s "
                   "wait runs out at about k3+19); D7"),
           E("gone %d " % AREI_E, "wire", after="t", within=12, mn=1,
             quote="AR14: point 36 is her last: when its 19 s wait has run out of combat (counted from her evade after the third death, `esc:247-283`; the pause does not stop it) "
                   "she disappears and, a summon, never comes back: at about k3+19, -1001167 at about k3+16 (t), so wire `gone 9598` in t .. t+12; D7")]
    s_end = Step("End", "The dialogue ends: the transformation, her last line, 4261 complete, she disappears (AR4, AR12-AR14)", acts, chk, timeout=240)

    steps = finish(setup, [s_fl, s_acc, s_walk, s_stop, s_ash, s_end])
    add("fw-arei", "Ancient-Spirit",
        "Felwood: Ancient Spirit -- the flute, Arei's escort east through Irontree Woods, the stop, the dialogue, the transformation (W2, AR1-AR5, AR8-AR14)",
        steps, 900, SETUP_WHY + "; the clear within 30 yd of the focus; the flute by GM", "clear",
        "the Setup's `.aoedamage` clears the hostiles within 30 yd of the focus; along the way the lead defends her, a foe of hers is the lead's (the FALLBACK blow 3 s into its fight, count "
        "recorded); the stop's three foes are the card's own",
        {}, [
            "Lead faction: One (Alliance): 4261 is Alliance only (races 589), her ender Kayneth Stillwind is in Forest Song (Ashenvale, Alliance). Measures W2, AR1-AR5, AR8-AR10, AR11 "
            "(judged, see below), AR12-AR14 (SHEET 5: Setup, Flute, Accept, Walk, Stop, End; Arei 9598, the Arei Spell Focus 99880, the Flute 11445, the quest 4261). `[setup]`: "
            "`quests_rewarded = [939, 4441, 4442]` (4261's PrevQuestId 4442 and its chain: without it she offers nothing and the click has no service), `quests_absent = [4261]`. FALLBACKs: the hop, god mode, the clear, `.additem`, the reads, the stop's `.aoedamage` at p36+20 (count recorded), `.quest remove`. The flute, the "
            "click, the accept, the follow and the fights are a player's; Arei has no DB spawn, so she is clicked by her exact name. She is followed and defended (FollowUnit, AssistUnit); "
            "the lead swings only within 9.9 yd and, while the Stomper and the Wanderers run in, without a swing. The lines are matched by a plain part of each text (benilla, unverified). "
            "Her distance from her summon point is read at acc+40: a world where she has not moved (neither the module nor the rows) ends every wait at once and the later steps are cannot-judge by that "
            "premise. MODULE FIXES, IN THE MODULE (fork/1181dev d8b11a3de, live on i1 / i2 / w2 from build d227e529; a world on the old module goes red there): (1) a summon of hers that leaves alive (60 s out of combat) left her paused at point "
            "36 for the rest of her 50 min (SHEET AR15, item 1): the module counts the despawn once, as the summon's death, and the rows copy it; no player way meets it here (the card "
            "keeps all three fighting), so no step judges it and it stays recorded. (2) Her line -1001164 was never said (AR11, item 2): the module says it whether or not Wither Strike "
            "is cast and the rows say it too; the step \"Ashenvale\" judges the FIXED behaviour on both modes; it carries no expect_fail. 4261 carries the event flag on both modes "
            "(the world update 20261118150000): incomplete at the accept, complete at her last line (AR4, read in Accept and End). LAB QUESTION 7.6 OPEN: the Toxic Horrors and Irontrees on points 0-35 (a pull from about 23 yd, lesson f), the stop's three foes all "
            "fought. No KNOWN FAILS: the rows (update 20261118130000) play the subject on i3 / w1, so every step is judged on both modes (D7: the rows start the escort; "
            "Flute runs on base rows). AR6, AR7, AR15, AR16 are U. About 10 min. RERUN: she is summoned for 50 min and gone after the dialogue. "
            "Not covered: AR6, AR7 (recorded), AR15, AR16.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- the files
ROWS_UPDATES = ["rows:20261118130000", "rows:20261118150000", "rows:20261118180000", "rows:20261118230000"]
ROWS_UPDATES_BY_CARD = {"fw-plant": ["rows:20261118490000"]}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Felwood/fw_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Felwood/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the clicks, the gossips, the quest dialogs, the follows, the fights, the uses and the turn-ins where the flow can be played; GM only for the setup "
             "(`.gm`, `.god`, `.go` to the place, the items) and the reads")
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
    L.append('family = "fw"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Felwood"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-felwood/",')
    L.append("]")
    L.append('dungeon = "Felwood"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-felwood/", "trt:crates/trt/"] + ROWS_UPDATES + ROWS_UPDATES_BY_CARD.get(c.cid, []):
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-felwood"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(c.party))
    L.append("group = false")
    L.append("")
    if c.setup_q[0] or c.setup_q[1]:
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.party = party or [LEAD]
        self.trash, self.setup_why, self.trash_why, self.expect_fail, self.header = trash, setup_why, trash_why, expect_fail, header
        self.timeout = timeout_of(est)
        self.setup_q = SETUP_Q.get(cid, ([], []))


# The quests the lead has turned in before the card (`quests_rewarded`): a giver offers its quest only when the quest's PrevQuestId is
# rewarded (`Player::SatisfyQuestPreviousQuest`, a positive id: rewarded). 5203's is 5202 "A Strange Red Key" (the key 13140 starts it);
# 4261's is 4442 "Purified!", whose chain is 939 "Flute of Xavaric" -> 4441 "Felbound Ancients" -> 4442 (each a positive PrevQuestId, no
# ExclusiveGroup, no NextQuestId into 4261 or 5203, `quest_template` and the update 20260516210743). The whole chain is written, as a
# player who reached the giver has it. 7603 is added by GM in its card, so its chain (7601, 7602) is not needed.
Q_PREV_ARKO = [5202]
Q_PREV_AREI = [939, 4441, 4442]
SETUP_Q = {
    "fw-beacon": ([], [Q_BEACON_A]),
    "fw-beacon-horde": ([], [Q_BEACON_H]),
    "fw-niby": ([], [Q_NIBY]),
    "fw-arkonarin": (Q_PREV_ARKO, [Q_ARKO]),
    "fw-arkonarin-lost": (Q_PREV_ARKO, [Q_ARKO]),
    "fw-arei": (Q_PREV_AREI, [Q_AREI]),
}


def add(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party))


def main():
    beacon_card(False)
    beacon_card(True)
    card_niby()
    card_oozes()
    card_plant()
    card_arkonarin_lost()
    card_arkonarin()
    card_arei()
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
