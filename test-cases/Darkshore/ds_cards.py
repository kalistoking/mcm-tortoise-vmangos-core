import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Darkshore/ds_cards.py"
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






# ==== Darkshore pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "ds_floor.tsv"), "test-cases/Darkshore/ds_cards.py", check=CHECK_ONLY)

TXT = {  # the monster-say record: a plain part of each text (benilla's client: unverified); the keys are the broadcast text ids
    "6540": "Liladris has been waiting", "6811": "looks very sleepy", "6542": "suddenly falls asleep", "6541": "begins to drift off",
    "6813": "perfect place for a nap", "6543": "Yaaaaawwwwwnnnn", "6544": "so tired", "6545": "stop here for a moment",
    "6612": "wakes up", "6867": "Be on the alert", "6868": "Too quiet", "6643": "I can see Liladris from here",
    "925": "let's go find where I left that mysterious fossil", "926": "Now where did I put that mysterious fossil", "927": "nothing up here",
    "928": "Green Hills of Stranglethorn", "929": "left it in the tent", "930": "Hollee's tent", "931": "hadn't noticed this earlier",
    "932": "inspects the ancient, mossy stone", "933": "supposed to be looking", "935": "didn't leave the fossil back here",
    "936": "I gave the mysterious fossil to Hollee", "937": "goes back to work, oblivious", "941": "wants the mysterious fossil too",
    "3012": "prepared to follow", "2704": "Swabie, what have ye done",
    "1237": "now or never I suppose", "1250": "Here they come", "1243": "We made it, my friend", "1244": "happy to see you too, Grim",
    "1236": "I'll make my way to the road now", "1241": "roars in excitement as he rushes Volcor",
    "5937": "Be cleansed!", "1302": "Raene sent me to find you", "1303": "I shall remain here for as long as I can",
    "1304": "send a worthy few to help Ashenvale", "1305": "I'm afraid I cannot help you at the moment",
    "1245": "What was that noise", "1384": "Grimclaw and his master Volcor could use your help",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\\'")) for k, v in TXT.items()) + " } "



LUA_TS = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtBy = {} trtDie = {} trtDieN = 0 "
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
    "else local sp = tostring(arg2) trtBy[sp] = trtBy[sp] or {} table.insert(trtBy[sp], GetTime()) "
    "for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtBy = {} trtDie = {} trtDieN = 0 return 'watch' end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'ds say' .. k .. '=none' end if not b then return 'ds say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'ds say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'ds say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtyes(k) return 'ds said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') .. ' n=' .. tostring(trtCnt[k] or 0) end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'ds q=complete' elseif d == -1 then return 'ds q=failed' end return 'ds q=open' end end return 'ds q=absent' end "
    # the done objectives of the quest by its title: 'ds obj done=<n> of <m>' with the objective texts (a record)
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local n = GetNumQuestLeaderBoards() local d = 0 local s = '' for j = 1, n do local tx, ty, dn = GetQuestLogLeaderBoard(j) if dn then d = d + 1 end "
    "s = s .. ' [' .. tostring(tx) .. ']' end return 'ds obj done=' .. d .. ' of ' .. n .. s end end return 'ds obj none' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'ds unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'ds unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'ds unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'ds dlg=' .. tostring(t) end "
    "function trtaccept(t) if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumAvailableQuests() do "
    "if string.find(tostring(GetAvailableTitle(i)), t, 1, true) then SelectAvailableQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipAvailableQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    # the turn-in presses only on the panel of its own quest: a reward panel left open by an earlier turn-in (a quest with a next quest in its chain keeps the
    # client's frame open after the reward) is closed, never pressed (its press asks the server for the old quest and takes no reward)
    "function trtturnin(t) local function mine() return string.find(tostring(GetTitleText()), t, 1, true) end "
    "if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then if not mine() then CloseQuest() return 'stale' end GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then if not mine() then CloseQuest() return 'stale' end CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumActiveQuests() do "
    "if string.find(tostring(GetActiveTitle(i)), t, 1, true) then SelectActiveQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipActiveQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipActiveQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount), and the use of one by its id
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'ds use=' .. id end end end return 'ds use=none' end "
    # the gossip as One sees it: the number of options (GetGossipOptions gives two values per option) and the first text; the frame's state
    "function trtgos() local a = { GetGossipOptions() } return 'ds gos n=' .. (table.getn(a) / 2) .. ' [' .. tostring(a[1]) .. ']' end "
    "function trtframe() return 'ds gframe=' .. ((GossipFrame and GossipFrame:IsShown()) and 'shown' or 'closed') end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'ds loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'ds loot=' .. n end "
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
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 trtGdN = 0 return 'ds helpers'")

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


def unit_gps(tag, x, y, near, what, lo=None, sel=None):
    """`.gps` on the selected unit (it answers with the unit's own place), its distance (2D) to a point as 'ds <tag> ok|off'; with `lo` the distance
    must lie between `lo` and `near`. With `sel` (a name) the read is 'ds <tag> notarget' unless that unit is the selection (a failed pick would read the lead)."""
    ok = "d <= %d" % near if lo is None else "d <= %d and d >= %d" % (near, lo)
    guard = "if UnitName('target') ~= '%s' then return 'ds %s notarget' end " % (esc(sel), tag) if sel else ""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua(guard + "if not (trtGX and trtGY) then return 'ds %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if %s then return 'ds %s ok d=' .. string.format('%%.1f', d) end return 'ds %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, ok, tag, tag), what),
            w(1), mark(tag + "e")]


def from_point(tag, x, y, why):
    """The lead's distance to a point (2D) as trtD, read by `.gps` on himself (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the lead's own place: the `.gps` reads the selection, him"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the lead's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'ds %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'ds %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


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
        lua("if QuestFrame and QuestFrame:IsVisible() then CloseQuest() end if GossipFrame and GossipFrame:IsVisible() then CloseGossip() end trtNc = 0 return 'ds near armed'",
            "a dialog still open from an earlier click is closed first (a player's Escape), and the follow's tick count starts afresh"),
        until("return trtnear(5, '%s')" % esc(name), every=0.5, mx=80,
              c="the lead follows %s%s (FollowUnit, a player's) until he has been within 9.9 yd of him for five ticks in a row (2 s of follow: the client's "
                "service range is 5.56 yd), at most 40 s" % (name, what)),
        A({"click": click_target}, click_c), w(1)]


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring the lead there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'ds %s=fallback' end return 'ds %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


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
        acts += setup_clear("the clear of the hostiles within 30 yd of the subject's ground; the count is recorded")
        acts += [lua("trtAoeN = 1 return 'ds setup aoe=' .. trtAoeN", "a record, not judged: the Setup's `.aoedamage` count"), w(1)]
    return acts


def setup_clear(why):
    """The Setup's clear, `.aoedamage 20000 30`, sent with GM off: under GM the player's faction is 35 and every reaction is neutral, so the core's
    `IsValidAttackTarget` passes every unit whose faction has no reputation (Volcor and the escorts 40, the Threshwackonator and the captured bear 31)
    and the clear would kill the subject; with GM off it takes the player's valid targets only (the friendly subjects are spared). GM comes back after it."""
    return [say(".gm off", "FALLBACK, setup: GM off for the clear (under GM the AoE also takes the friendly units of a faction without reputation)"), w(1),
            say(".aoedamage 20000 30", "FALLBACK, setup: %s (GM off: the player's valid targets only, the friendly subject is spared)" % why), w(1),
            say(".gm on", "FALLBACK, setup: GM again for the rest of the Setup"), w(1)]




# The Darkshore additions to the helpers: the gossip as the client shows it (the page's text, the options and the quest list apart), the option by its text,

LUA_EXTRA = (
    "function trtgt() return 'ds text=' .. tostring(GetGossipText and GetGossipText() or 'none') end "
    "function trtgo() if not (GossipFrame and GossipFrame:IsShown()) then return 'ds opts n=0 frame=closed' end local a = { GetGossipOptions() } local s = '' "
    "for i = 1, table.getn(a), 2 do s = s .. '[' .. tostring(a[i]) .. ']' end return 'ds opts n=' .. (table.getn(a) / 2) .. ' ' .. s end "
    "function trtgq() if not (GossipFrame and GossipFrame:IsShown()) then return 'ds avq n=0 frame=closed' end local a = { GetGossipAvailableQuests() } local s = '' "
    "for i = 1, table.getn(a), 2 do s = s .. '[' .. tostring(a[i]) .. ']' end return 'ds avq n=' .. (table.getn(a) / 2) .. ' ' .. s end "
    "function trtgsel(t) local a = { GetGossipOptions() } for i = 1, table.getn(a), 2 do if string.find(tostring(a[i]), t, 1, true) then "
    "SelectGossipOption((i + 1) / 2) return 'ds sel=' .. t end end return 'ds sel=none' end "
    # the first hearing of line a came before that of line b
    "function trtbefore(a, b) if not (trtSay[a] and trtSay[b]) then return 'ds order ' .. a .. '<' .. b .. '=unknown' end "
    "if trtSay[a] <= trtSay[b] then return 'ds order ' .. a .. '<' .. b .. '=ok' end return 'ds order ' .. a .. '<' .. b .. '=off' end "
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
    # the per-speaker record (a line in Darnassian is judged by its speaker and its order, not by its words): the time of the i-th line of the speaker
    # `n` against the clock `b`, 'ds by<tag>=ok|off|none'
    "function trtbyat(tag, n, i, b, lo, hi) local l = trtBy[n] local t = l and l[i] if not t then return 'ds by' .. tag .. '=none n=' .. tostring(l and table.getn(l) or 0) end "
    "if not b then return 'ds by' .. tag .. '=nobase' end local d = t - b if d >= lo and d <= hi then return 'ds by' .. tag .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'ds by' .. tag .. '=off dt=' .. string.format('%.1f', d) end "
    # the sleeps heard (the three emotes of Kerlonian's falling asleep)
    "function trtslept() return (trtCnt['6811'] or 0) + (trtCnt['6542'] or 0) + (trtCnt['6541'] or 0) end "
    "trtEn = {} trtDN = 0 ")
LUA_TS = LUA_TS.replace("return 'ds helpers'", LUA_EXTRA + "return 'ds helpers'")

def unit_ok(tag, name, why, near=True):
    return E("ds unit=ok" + (" near" if near else ""), "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s: alive%s; otherwise an earlier run's fight, a corpse or a despawn is there and the card cannot be judged" % (why, ", within 11 yd of the lead (3D)" if near else ""))


def gossip_read(tag, what):
    """The gossip as the lead sees it: the page's whole text (a record, matched tolerantly), the options, the quest list. Marks: tag .. tag+o (text), tag+o .. tag+p
    (options), tag+p .. tag+e (quests)."""
    return [mark(tag), lua("return trtgt()", "%s: the page's text" % what), w(0.5), mark(tag + "o"), lua("return trtgo()", "%s: the options (two values each)" % what), w(0.5),
            mark(tag + "p"), lua("return trtgq()", "%s: the quests on offer (two values each)" % what), w(0.5), mark(tag + "e")]


def say_read(tag, parts, what):
    """One lua read of the say record: every part is (key, lo, hi, base) -> 'ds say<key>=ok|off|none' judged against the clock `base` (Lua text)."""
    code = " .. ' ' .. ".join("trtsayat('%s', %s, %g, %g)" % (k, b, lo, hi) for (k, lo, hi, b) in parts)
    return lread(tag, "return " + code, what)


def moved_read(tag, name, x, y, mind, what):
    """Whether the escort has moved: `.gps` on her, her distance (2D) from her spawn; trtMv is true when it is at least `mind` yd (a world where the escort did not start: she stands)."""
    return pick_unit(name, mx=8) + [
        lua("trtGX = nil trtGY = nil trtGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark(tag),
        say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
        lua("if not (trtGX and trtGY) then trtMv = false return 'ds %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) trtMv = d >= %d "
            "if trtMv then return 'ds %s moved d=' .. string.format('%%.1f', d) end return 'ds %s still d=' .. string.format('%%.1f', d)" % (tag, x, y, mind, tag, tag), what),
        w(1), mark(tag + "e")]


def moved_ok(tag, who):
    return E("ds %s moved" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s has moved from her spawn by the read of the Walk step; otherwise (the escort did not start, she stands) there is nothing to follow and the step cannot be judged" % who)


def esc_arm(names, extra=""):
    return lua("trtEn = { %s } trtDf = nil trtDs = nil trtAoeAt = nil trtAoeN = 0 trtSwN = 0 trtDieN = 0 trtDN = 0 trtDie = {} %sreturn 'ds escort armed'"
               % (", ".join("'%s'" % esc(n) for n in names), extra), "the escort's names and the fight counts start afresh")


# The escort tick with a way to the fight (an `esc_arm` extra, so only the cards that pass it change): the client refuses to follow a hostile unit
# (ERR_INVALID_FOLLOW_TARGET), so while the assisted foe is beyond 9.9 yd the lead follows the friendly unit that foe attacks (the escort) and so reaches
# the fight. i1-20261115-221703 (Volcor): the lead assisted onto an Ursa 38 yd away and stood still at (4640.5, 95.9) from 22:21:42 to 22:23:19, out of
# the 30 yd FALLBACK's reach, while the Ursa killed Volcor ("hp- 3692 0/494" at 22:22:17). The wrap is set once (a second arm keeps the first original).
ESC_REACH = ("if trtke ~= dsKeF then dsKe0 = trtke end "
             "function dsKeF(df, aoe, ns) local r = dsKe0(df, aoe, ns) "
             "if trtDf and df and UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and not CheckInteractDistance('target', 3) "
             "and UnitExists('targettarget') and not UnitIsUnit('targettarget', 'player') and not UnitCanAttack('player', 'targettarget') then FollowUnit('targettarget') end "
             "return r end trtke = dsKeF ")


def tick(args, cond, mx, mk=None, every=0.5, c=""):
    return until("trtke(%s) %s" % (args, cond), every=every, mx=mx, mk=mk, c=c)


def heard(key, mx, mk=None, args="true, 3, false", c=""):
    """Follow and defend until the line `key` has been heard; a world where the escort never moved ends the wait at once (trtMv false)."""
    return until("trtke(%s) if trtMv == false then return true end return trtSay['%s'] ~= nil" % (args, key), every=1, mx=mx, mk=mk,
                 c=c or "the lead follows the escort and defends her (a swing only within 9.9 yd, the FALLBACK `.aoedamage` 3 s into a foe's fight, count recorded) until "
                        "line %s is heard (a world where she never moved ends it at once), at most %d s" % (key, mx))


def say_checks(tag, rows):
    return [E("ds say%s=ok" % k, "lua", after=tag, before=tag + "e", mn=1, quote=q) for (k, q) in rows]


def done_step(name, text, acts, chk, timeout=240):
    return Step(name, text, acts, chk, timeout=timeout)


def ds_setup(text, hop, what, items=(), clear=True, aiinfo=None, premise_unit=None, flags=None, extra=()):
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


def rm_item(item, what):
    """The Setup's removal of a leftover item: `.additem <id> -<n>` with n the count in the bag (the core removes nothing when the player holds fewer than
    the count asked, `HandleAddItemCommand`), sent only when there is one; the player is selected; the count is recorded."""
    return lua("TargetUnit('player') local n = trtcount(%d) if n > 0 then SendChatMessage('.additem %d -' .. n, 'SAY') end return 'ds rm%d=' .. n" % (item, item, item),
               "FALLBACK, setup: %s (item %d) leaves the bag: `.additem %d -<the count held>`, sent only when the bag holds one; a record" % (what, item, item))


def accept_press(title, mk="acc", c=""):
    return [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % esc(title), every=2, mx=10, mk=mk,
                  c=c or "the player presses Accept on \"%s\"" % title), w(0.5), hold_to("trtAcc", 1)]


def turnin_press(title, mk="r", c=""):
    return [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % esc(title), every=2, mx=12, mk=mk,
                  c=c or "the player works the dialog of \"%s\" to the reward and takes the first choice if there is one" % title)]


# ---------------------------------------------------------------------------------------------------------------------------------------- the subjects
LEAD = "One"
KERL_G, KERL_E, KERL = 39059, 11218, "Kerlonian Evershade"
LILA_G, LILA_E, LILA = 34183, 11219, "Liladris Moonriver"
CHEST_G, HORN = 48510, 13536
REM_G, REM_E, REM = 37085, 2917, "Prospector Remtravel"
REM_AT = (4678.63, 601.61)
THR_G, THR_E, THR = 36626, 6669, "The Threshwackonator 4100"
GEL_G, GEL = 36625, "Gelkak Gyromast"
THY_G, THY_E, THY = 36533, 3584, "Therylune"
THY_AT = (4519.74, 410.48)
VOL_G, VOL_E, VOL = 37096, 3692, "Volcor"
GRIM_G, GRIM_E, GRIM = 37101, 3695, "Grimclaw"
TER_G, TER_E, TER = 37097, 3693, "Terenthis"
SEL_E = 3694
THA_G, THA_E, THA = 37294, 3701, "Tharnariun Treetender"
BEAR_G, BEAR_E, BEAR, CBEAR_E, CBEAR = 37275, 2164, "Rabid Thistle Bear", 11836, "Captured Rabid Thistle Bear"
TRAP_ITEM = 7586
BE1_G, BE2_G = 48551, 48521
POSTER_G = 48627
Q_SLEEP, Q_REM, Q_THRESH, Q_THY, Q_FORCE, Q_STEALTH, Q_LOST, Q_BIG, Q_BIG2, Q_PLAGUE, Q_BE1, Q_BE2, Q_WASHED, Q_MURK = 5321, 731, 2078, 945, 994, 995, 993, 985, 984, 2118, 4722, 4732, 4681, 4740
QT_SLEEP, QT_REM, QT_THRESH, QT_THY = "The Sleeper Has Awakened", "The Absent Minded Prospector", "Gyromast's Revenge", "Therylune's Escape"
QT_FORCE, QT_STEALTH, QT_BIG, QT_PLAGUE, QT_BE, QT_MURK = "Escape Through Force", "Escape Through Stealth", "How Big a Threat?", "Plagued Lands", "Beached Sea Turtle", "WANTED: Murkdeep!"
BONFIRE = (4988.28, 547.69)
MURK_IN = (4990.0, 547.0)

# the floor under every literal teleport point
GO_BONFIRE = FLOOR.go(1, 4988.28, 547.69, 5.11, "the bonfire of the murloc camp (the middle of the eight statics)")
GO_EAST = FLOOR.go(1, 5015.0, 547.0, 5.02, "east of the camp, 26 yd from the trigger (the player's way in)")
GO_THR_GELKAK = FLOOR.go(1, 7734.7, -772.8, 0.34, "the shore by Gelkak (the FALLBACK of the walk to him)")

# Kerlonian's way (A* over the server's floor, 25 yd off every hostile camp; every leg is at most 55 yd so he never falls 100 yd behind)
KERL_SEG1 = [(4996.4, 33.6), (4961.4, 68.6), (4956.4, 73.6), (4911.4, 103.6), (4876.4, 138.6), (4831.4, 168.6), (4796.4, 203.6), (4761.4, 228.6),
             (4721.4, 263.6), (4671.4, 273.6), (4621.4, 278.6), (4571.4, 278.6), (4521.4, 283.6), (4516.4, 283.6)]
# the four legs after (4198.8, 138.3) go round the ridge's west face: the straight line (4143.8, 138.3) -> (4093.8, 123.3) runs off a drop (the terrain from
# 24.7 to 15.5 in 5 yd at x 4114-4106) beside a tree at body height (x 4098-4106, y 121-127); the lead fell into it and every later walk went 0.0 yd,
# "blocked at X 4108.6 Y 133.7" on C++ and rows alike (w2-20261115-221703, w1-20261115-222157, w1-20261115-224240). The new legs keep the vmap slope
# under 0.95 and nothing at body height within 1 yd of the line. Past the drop the straight leg (4110.0, 118.0) -> (4065.0, 122.5) ran into a cluster of
# spawned gameobjects the server's vmap does not hold (the client collides with them; `go+` 2004099 at 4069.9 120.8, 2001885 at 4069.7 126.6, 2005506 at
# 4066.0 121.7 and twelve more over x 4055-4070, y 113-128): "blocked at X 4070.4 Y 121.4" (w2-20261115-235813) and "X 4070.1 Y 126.1"
# (i3-20261116-001610), every later walk 0.0 yd. The legs now turn west-north at (4080.0, 121.0) (walked clear on both runs) and pass the cluster at
# 7 yd or more over the same floor (slope under 0.95, nothing at body height)
KERL_SEG2 = [(4518.8, 283.3), (4468.8, 263.3), (4423.8, 243.3), (4373.8, 233.3), (4328.8, 213.3), (4288.8, 183.3), (4248.8, 148.3), (4198.8, 138.3),
             (4152.5, 110.0), (4130.0, 110.0), (4110.0, 118.0), (4080.0, 121.0), (4072.0, 140.0), (4040.0, 150.0), (3998.8, 153.3), (3963.8, 173.3), (3908.8, 173.3), (3863.8, 148.3), (3808.8, 148.3),
             (3758.8, 158.3), (3718.8, 193.3), (3668.8, 203.3), (3613.8, 203.3), (3563.8, 218.3)]
# The end legs: the straight leg (3465.2, 187.9) -> (3415.2, 187.9) runs into the trunk of a large tree (the server's vmap holds a surface at body height over
# x 3440-3455, y 160-210): "blocked at X 3454.9 Y 186.5" on both modes (i1-20261116-111052, i3-20261116-110744), Liladris never reached, the Turn-in's hop
# refused. The new legs turn south at (3465.2, 187.9) and pass the trunk on its south-east side (A* on a 2 yd grid over the server's floor, nothing at body
# height within a cell of the line, slopes under 0.9, every leg at most 50 yd), and end 8 yd from Liladris
KERL_SEG3 = [(3565.2, 217.9), (3520.2, 187.9), (3465.2, 187.9), (3464.0, 178.0), (3438.0, 142.0), (3436.0, 140.0), (3430.0, 136.0), (3380.0, 136.0),
             (3330.0, 136.0), (3312.0, 132.0)]
# The Sleep step's walk away from the sleeper: from the chest north past the end of the rock ridge east of it, then east. Wherever he falls asleep between
# his spawn and the first leg's end (4961.4, 68.6), the end point is 35-70 yd from him: far enough to tell a follower (3 yd) from a sleeper, and never
# 100 yd (the follower's leash: beyond it the escort fails and he vanishes, i3-20261116-110744: "gone 11218" 33 s after a 108 yd walk). Both legs are
# clear on the server's floor (nothing at body height within a cell, slopes under 0.9)
CHEST_AT = (5000.0, 34.2)
SLEEP_AWAY = [(5000.0, 56.0), (5030.0, 56.0)]
TRIG1, TRIG2, LILA_AT = (4516.38, 283.70), (3563.84, 218.26), (3305.22, 127.89)
THR_LEGS = [(7534.7, -712.8), (7639.7, -732.8), (7734.7, -772.8), (7737.5, -772.8)]
# The walk away from Therylune: five legs over the client's collision. Measured twice alike (i1-20261115-193223, i3-20261115-192914): legs 1, 3 and 4 stop
# after a few yards, legs 2 and 5 carry the lead south and then north-west, and the walk ends at (4462.7, 391.5); north of there the ground is walled off.
THY_AWAY = [(4525.0, 400.5), (4530.0, 345.5), (4470.0, 325.5), (4460.0, 340.5), (4445.0, 385.5)]
# her path from point 6 (the east turn) to point 17 (the credit), `script_waypoint` 3584: the lost check must fail 945 on this stretch
THY_PATH_6_17 = [(4592.41, 369.13), (4598.55, 364.80), (4602.76, 357.65), (4597.88, 352.63), (4590.23, 350.90), (4581.50, 348.25), (4572.05, 348.06),
                 (4564.75, 344.04), (4556.63, 341.00), (4554.38, 334.97), (4557.63, 329.78), (4563.32, 316.83)]
THY_BACK = [(4561.65, 295.46), (4592.41, 369.13), (4519.75, 373.24), (4520.4, 420.2)]
# The walk with the captured bear to Tharnariun: A* on a 2 yd grid over the server's floor (tools/vmapfloor), every cell clear of a surface at body height
# (0.4-4 yd over the ground) with a cell's margin, slopes under 0.7, then straightened where the line stays clear; every leg at most 50 yd. The road legs
# before it ran into objects at the client's collision (6033.6, 430.8) and (6045.9, 420.5) on all four runs (i3-20261115-210831, w2-20261115-204319,
# i1-20261115-192617, w1-20261115-192536): the lead never reached Tharnariun.
BEAR_LEGS = [(6036.9, 437.5), (6036.0, 442.0), (6038.0, 444.0), (6046.0, 446.0), (6096.0, 446.0), (6146.0, 446.0), (6196.0, 446.0), (6218.0, 442.0),
             (6222.0, 438.0), (6264.0, 412.0), (6266.0, 410.0), (6314.0, 406.0), (6362.0, 404.0), (6374.0, 400.0), (6376.0, 398.0), (6380.0, 402.0),
             (6420.0, 404.0), (6424.0, 408.0), (6428.0, 408.0), (6438.0, 398.0)]

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-darkshore loaded) and on a rows world (rows run: i3 / w1, the module not loaded: the scripted "
    "NPCs run the Darkshore rows package, updates 20261118280000 and 20261118280500). The world picks the mode; "
    "the card neither cleans nor switches it. Quote keys: ds = modules/mod-zone-darkshore/src/darkshore.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, fol = "
    "src/game/AI/ScriptedFollowerAI.cpp, pl = src/game/Objects/Player.cpp, cmd = src/game/Commands/Commands.cpp; the rows of SHEET 1 (W, KE, RT, TH, TY, VO, TE, BR, BE, MU, D) are "
    "cited in the quotes. Setup is the shortest legal way to the subject (the hop, god mode, the premises, the clears, the items); the clicks, the dialogs, the walks, the "
    "follows, the fights, the uses and the turn-ins are a player's, GM off. A quest's server state is read by `.quest status` (never `.quest complete` as a premise of a measured "
    "step). The speakers' lines, the gossip pages and the `.npc info` lines as benilla and the server show them are unverified until a first run, so the monster-say record and "
    "the page reads match a plain part of each text, every gossip read records the page's whole text, and a line in Darnassian is judged by its speaker and its order. A read "
    "of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not). Every window hangs on a mark set inside its own step; a chat forbid "
    "has a chat line inside its window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The fights: a swing starts only within 9.9 yd (the lead walks "
    "in to melee reach first) and again while no blow has been read for 4 s; the lab's FALLBACK blow `.aoedamage` is named where it stands and its count is recorded; deaths "
    "are the combat log's \"X dies.\" lines only. No step is expect-failed: the rows package writes every scripted NPC the cards judge, so a rows world is judged as the "
    "C++ is (rows: the same); a step whose premise fails is cannot-judge, not red. The module fix is merged and built on the C++ worlds, so the clauses that judge its FIXED "
    "behaviour are expected green there: the beached hook gives no stray old item (SHEET module defect 3, `ds:1250-1255`, ds-beached step Copy-item) and the sleep visual 25148 "
    "is cast triggered after the sleep stand state (item 15, `ds:226-227`, ds-sleeper step Sleep). Judged as the fixed behaviour, and green before the fix too because the "
    "card's way never reaches the defect: Kerlonian's end line said once (defect 4, `ds:167`, ds-sleeper step End: the plain way passes Liladris before the area 413 trigger). "
    "Recorded, not judged (no one-run clause tells the fixed module from the old one): Murkdeep's first Sunder Armor and Net (defect 5, fixed to 0-5 s and 0-20 s, "
    "`ds:1312-1313`, ds-murkdeep step Wave3, the wire log's casts). Not a defect on this core: Remtravel's faction 10 (defect 6): the path end and the lost check's `ResetEscort` "
    "both respawn him at once (`esc:336-353`, instant respawn) and `JustRespawned` restores 55 (`esc:182-197`); ds-remtravel step Home judges 55 on both. Fixed in the module and "
    "judged nowhere (crash-class pointer defects no one-run clause reaches): the raw pointers of Tharnariun's show (defect 1, now guids, `ds:1096-1160`) "
    "and of Terenthis's one-second lambda (defect 2, now a guid, `ds:1227-1233`). `depends` holds the module, the runner and the two rows updates.")
ROWS_AI = "CreatureEventAI (the rows package's `ai_name`)"
CLS_KERL = ("npc_kerlonianAI", ["NullCreatureAI", "AggressorAI", "CreatureEventAI"])
CLS_REM = ("npc_prospector_remtravelAI", ["NullCreatureAI", "AggressorAI", "CreatureEventAI"])
CLS_THR = ("npc_threshwackonatorAI", ["NullCreatureAI", "AggressorAI", "CreatureEventAI"])
CLS_THY = ("npc_theryluneAI", ["NullCreatureAI", "AggressorAI", "CreatureEventAI"])
CLS_VOL = ("npc_volcorAI", ["NullCreatureAI", "AggressorAI", "CreatureEventAI"])
CLS_BEAR = ("npc_rabid_thistle_bearAI", ["AggressorAI", "CreatureEventAI"])
CLS_MURK = ("npc_murkdeepAI", ["NullCreatureAI", "AggressorAI", "CreatureEventAI"])
ROWS_UPDATES = ["rows:20261118280000", "rows:20261118280500"]
SETUP_Q = {
    "ds-sleeper": ([], [Q_SLEEP]),
    "ds-remtravel": ([729], [Q_REM]),
    "ds-thresh": ([2098], [Q_THRESH]),
    "ds-therylune": ([], [Q_THY]),
    "ds-therylune-lost": ([], [Q_THY]),
    "ds-volcor-force": ([Q_LOST], [Q_FORCE, Q_STEALTH]),
    "ds-volcor-stealth": ([Q_LOST], [Q_FORCE, Q_STEALTH]),
    "ds-terenthis": ([Q_LOST, Q_BIG2], [Q_FORCE, Q_STEALTH, Q_BIG, 990]),
    "ds-bear": ([], [Q_PLAGUE]),
    "ds-beached": ([Q_WASHED], [Q_BE1, Q_BE2]),
    "ds-murkdeep": ([], [Q_MURK]),
}


def click_obj(guid, c=None):
    return A({"click": {"object": guid}}, c)


def flag_p(text, tag, quote):
    return E(text, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote=quote)


def subj_setup(text, name, guid, what, cls, flags, flags_q, items=(), clear=True, faction=None, pre=(), kind="creature"):
    """The Setup of a card whose subject is a creature: the hop, god mode, the clear, the items, GM off, the premises (alive and near, the flags, the faction) and W2."""
    acts = setup_open(LEAD, "", (".go creature %d" if kind == "creature" else ".go object %d") % guid, what, clear=clear)
    acts += list(pre)
    if items:
        acts += [SELF, w(0.5)]
        for (cmd, why) in items:
            acts += [say(cmd, why), w(1)]
        acts += [NO_TARGET, w(0.5)]
    acts += list(GM_OFF) + [w(2)]
    acts += pick_unit(name)
    acts += lread("v0", "return trtunit('%s')" % esc(name), "%s: alive, within 11 yd of the lead, out of combat" % name)
    acts += npc_info("ni", "%s's flags and faction before the accept" % name)
    acts += aiinfo_read("ai", "the selected %s" % name)
    acts += [NO_TARGET, mark("su")]
    chk = [unit_ok("v0", name, "%s is there" % name), flag_p(flags, "ni", flags_q)]
    if faction:
        chk.append(flag_p(faction[0], "ni", faction[1]))
    chk += aiinfo_checks("ai", cls, name, ROWS_AI)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def prem(text, tag, quote):
    """A premise on an earlier step's `.npc info` read: the accept's script ran (otherwise the step cannot be judged)."""
    return E(text, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote=quote)


def mod_prem(first_text, why):
    """The premise every step after an Accept carries: the Accept's `.npc info` read (mark f1) shows the module's change."""
    return prem(first_text, "f1", "the accept started the escort's script (the Accept step's `.npc info` read says \"%s\", %s; the module's on C++, the rows package's on rows); otherwise there is nothing to measure "
                                  "and the step cannot be judged" % (first_text, why))


def legs(pts, between=None):
    acts = []
    for i, (x, y) in enumerate(pts):
        acts.append(walk(x, y, "leg %d of %d, at most 55 yd, straight on open ground" % (i + 1, len(pts))))
        if between:
            acts += between(i)
    return acts


def hop_to(cmd, why, wait_s=6):
    return [say(".gm on", "FALLBACK, GM-set: %s" % why), w(1), say(cmd, "FALLBACK, GM-set: %s" % why), w(wait_s)] + list(GM_OFF) + [w(2)]


def deaths_ge(name, n):
    return "(trtDie['%s'] or 0) >= %d" % (esc(name), n)


# the Darkshore ticks: the wake of a sleeping Kerlonian by the horn, the captured bear within the client's 28 yd
LUA_DS2 = (
    # awake when every sleep heard has its wake (6612) heard; else stand through a horn cast (4.5 s, a move breaks it) and 2.5 s more, then follow him
    # until within 9.9 yd for five ticks (the client's follow stops at 3 yd: inside the spell's 5 yd), and use the horn standing
    "function trtwake() if (trtCnt['6612'] or 0) >= trtslept() then return true end "
    "if trtHornT and GetTime() - trtHornT < 7 then return false end "
    "if UnitName('target') ~= 'Kerlonian Evershade' then TargetByName('Kerlonian Evershade', true) trtWk = 0 return false end "
    "FollowUnit('target') if not CheckInteractDistance('target', 3) then trtWk = 0 return false end "
    "trtWk = (trtWk or 0) + 1 if trtWk < 5 then return false end "
    "trtWk = 0 trtHornT = GetTime() trtHn = (trtHn or 0) + 1 trtuse(13536) return false end "
    "function trtbear() TargetByName('Captured Rabid Thistle Bear', true) if not UnitExists('target') then TargetByName('Rabid Thistle Bear', true) end "
    "return UnitExists('target') and CheckInteractDistance('target', 4) and true or false end "
    "function trtbearnear() TargetByName('Captured Rabid Thistle Bear', true) if not UnitExists('target') then TargetByName('Rabid Thistle Bear', true) end "
    "if UnitExists('target') then FollowUnit('target') end return UnitExists('target') and CheckInteractDistance('target', 3) and true or false end "
    "trtHn = 0 trtWk = 0 ")
LUA_TS = LUA_TS.replace("return 'ds helpers'", LUA_DS2 + "return 'ds helpers'")


def subj_setup(text, name, guid, what, cls, flags, flags_q, items=(), clear=True, faction=None, pre_hop=None, gm_off=True, post_acts=(), post_chk=(), kind="creature",
               more_clear=()):
    """The Setup of a card whose subject is a creature: the hop (first to `pre_hop` = (guid, name, what) when the card reads another unit first), god mode, the clear,
    the items, GM off, the premises (alive and near, the flags, the faction) and W2 (`cls` None: the unit has no AI of its own, only the reply is the premise)."""
    chk = []
    if pre_hop:
        pg, pn, pw = pre_hop
        acts = setup_open(LEAD, "", ".go creature %d" % pg, pw, clear=True)
        acts += pick_unit(pn) + lread("gv", "return trtunit('%s')" % esc(pn), "%s: alive, within 11 yd of the lead (the lead is on the hop's spot, GM)" % pn)
        acts += [say(".go creature %d" % guid, "FALLBACK, setup: the one hop to %s" % what), w(8)]
        acts += setup_clear("the clear of the hostiles within 30 yd of the subject's ground")
        chk.append(unit_ok("gv", pn, "%s stands at his spawn (his 413 s respawn after an earlier run would leave the farewell unmeasured)" % pn))
    else:
        acts = setup_open(LEAD, "", (".go creature %d" if kind == "creature" else ".go object %d") % guid, what, clear=clear)
    if more_clear:
        # more clears of the hostiles on the subject's way (GM hops, each with the Setup's clear), then the hop back to the subject
        for (go, why) in more_clear:
            acts += [say(go, "FALLBACK, setup: the hop to %s" % why), w(4)] + setup_clear("the clear of the hostiles within 30 yd of %s" % why)
        acts += [say(".go creature %d" % guid, "FALLBACK, setup: the hop back to %s" % what), w(8)]
    if items:
        acts += [SELF, w(0.5)]
        for it in items:
            acts += [it, w(1.5)] if isinstance(it[0], dict) else [say(it[0], it[1]), w(1)]
        acts += [NO_TARGET, w(0.5)]
    if gm_off:
        acts += list(GM_OFF) + [w(2)]
    acts += pick_unit(name)
    acts += lread("v0", "return trtunit('%s')" % esc(name), "%s: alive, within 11 yd of the lead, out of combat" % name)
    acts += npc_info("ni", "%s's flags and faction before the accept" % name)
    acts += aiinfo_read("ai", "the selected %s" % name)
    acts += list(post_acts)
    acts += [NO_TARGET, mark("su")]
    chk += [unit_ok("v0", name, "%s is there" % name, near=True)]
    if not gm_off:
        chk[-1]["expect"] = "ds unit=ok near"
    if flags:
        chk.append(flag_p(flags, "ni", flags_q))
    if faction:
        chk.append(flag_p(faction[0], "ni", faction[1]))
    if cls:
        chk += aiinfo_checks("ai", cls, name, ROWS_AI)
    else:
        chk.append(E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
                     quote="W2: the `.npc aiinfo` reply came (%s has no script of his own: no class to tell the modes apart, the world is the mode)" % name))
    chk += list(post_chk)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def acc_open(c=""):
    return [lua("trtAcc = nil trtR = nil return trtwatch()", "the record is armed afresh at the accept")]


def acc_pressed(tag="ap"):
    return lread(tag, "return trtAcc and 'ds accept=pressed' or 'ds accept=none'", "the accept was pressed (the flow, not the dialog's text)")


def P_ACC(tag="ap"):
    return E("ds accept=pressed", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the accept was pressed on the quest dialog (the flow's own read); otherwise the step cannot be judged")


def Q_COMPLETE(tag, qid, quote):
    return E("Quest ID: %d - [COMPLETE]" % qid, "chat", after=tag, before=tag + "e", mn=1, quote=quote)


def says_ok(tag, rows):
    """E per (key, quote) on the Lua say record read as `tag`."""
    return [E("ds say%s=ok" % k, "lua", after=tag, before=tag + "e", mn=1, quote=q) for (k, q) in rows]


# ---------------------------------------------------------------------------------------------------------------------------------------- Beached
def card_beached():
    acts = setup_open(LEAD, "", ".go object %d" % BE1_G, "the beached sea turtle 176190 (no game_tele names the place)", clear=False)
    acts += [SELF, w(0.5)]
    for it in (12289, 31834):
        acts += [rm_item(it, "a leftover of an earlier run"), w(1.5)]
    acts += [NO_TARGET, w(0.5)] + list(GM_OFF) + [w(2)]
    acts += lab_proof()
    acts += lread("b0", "return 'ds n12289=' .. trtcount(12289) .. ' n31834=' .. trtcount(31834)", "the bag before the accepts")
    chk = [E("ds n12289=0 n31834=0", "lua", after="b0", before="b0e", mn=1, premise=True,
             quote="the bag holds neither 12289 nor 31834 before the accepts (a leftover of an earlier run is removed by the Setup); otherwise the counts cannot be judged"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to the first beached turtle, the bag emptied of the two items", acts, chk, control=True)

    acts = [lua("trtAcc = nil return trtwatch()", "the record is armed afresh"), click_obj(BE1_G, "BE1: the player's click on the beached sea turtle 176190 (4722, a source item of 12289)"),
            w(1.5)]
    acts += accept_press(QT_BE, c="the player presses Accept on 4722 \"Beached Sea Turtle\"")
    acts += [w(2)] + acc_pressed("ap")
    acts += lread("c1", "return 'ds n12289=' .. trtcount(12289)", "BE1: the bag after the accept of 4722")
    chk = [P_ACC("ap"),
           E("ds n12289=1", "lua", after="c1", before="c1e", mn=1,
              quote="BE1: the accept hook gives 12289 (`ds:1233-1260`), the quest's own source item, so the core gives none (`pl:15765`); rows: the core gives it: exactly one 12289 in the bag "
                    "after the accept of 4722, equal on both")]
    s_same = Step("Same-item", "One accepts 4722 at the first turtle: one Beached item of the asked kind in the bag (BE1)", acts, chk, timeout=120)

    acts = hop_to(".go object %d" % BE2_G, "the second beached turtle 176191, a coast away (no game_tele names it)")
    acts += [lua("trtAcc = nil return trtwatch()", "the record is armed afresh"), click_obj(BE2_G, "BE2: the player's click on the beached sea turtle 176191 (4732)"), w(1.5)]
    acts += accept_press(QT_BE, mk="acc2", c="the player presses Accept on 4732 \"Beached Sea Turtle\"")
    acts += [w(2)] + acc_pressed("ap2")
    acts += lread("c2", "return 'ds n31834=' .. trtcount(31834) .. ' total12289=' .. trtcount(12289)", "BE2: the bag after the accept of 4732")
    chk = [P_ACC("ap2"),
           E("ds n31834=1", "lua", after="c2", before="c2e", mn=1,
             quote="BE2: 4732's source item is Turtle's copy 31834, which the core gives: exactly one in the bag, judged on both modes (D12)"),
           E("total12289=1", "lua", after="c2", before="c2e", mn=1,
             quote="BE2 / module defect 3: the hook gives no stray old item 12289 on 4732: the bag's 12289 stays at the one of 4722. The fixed behaviour is judged and expected green on "
                   "both modes (the hook gave a second 12289 before the module fix; the merged hook gives nothing, `ds:1250-1255`); the rows copy only the core's item (D12)")]
    s_copy = Step("Copy-item", "One accepts 4732 at the second turtle: Turtle's copy 31834, and no stray old 12289 (BE2, the module fix)", acts, chk, timeout=150)
    steps = finish(setup, [s_same, s_copy])
    add("ds-beached", "Beached", "Darkshore: the beached quest givers -- 4722 gives one 12289, 4732 gives the copy 31834 and no stray 12289 (BE1, BE2)",
        steps, 120, SETUP_WHY + "; the bag emptied of 12289 and 31834", "clear",
        "no static is cleared or fought: the shore turtles stand on open coast and the card fights nothing",
        {}, [
            "Lead faction: One (Alliance): 4722 and 4732 are Alliance quests (`RequiredRaces` 589) and their ender Gwennyth Bly'Leggonde an Alliance NPC. Measures BE1, BE2 (SHEET 5: Setup, "
            "Same-item, Copy-item; the nine Beached Sea Creature / Turtle GOs, here 176190 at guid 48551 for 4722 and 176191 at guid 48521 for 4732). `[setup]`: `quests_rewarded = [4681]`, "
            "`quests_absent = [4722, 4732]`; no 12289 or 31834 in the bag (`.additem <id> -<the count held>` removes them, FALLBACK: the core removes nothing when asked for more than the bag holds). W2 has no creature here: the world is the mode (the run's "
            "world name); the mark `ai` is only the build proof for `lab = false`. The item quests read the bag, not `.quest status` (a quest with no objective completes at the accept). "
            "KNOWN FAILS: none expect-failed (the rows copy the core's item and agree with the C++ on BE1 and on the copy of BE2). Copy-item `total12289=1` (SHEET module defect 3, "
            "the stray old item 12289 on 4732) is expected green on the C++ worlds now: the module fix is merged and built (`ds:1250-1255`). Not covered: BE3. ORDER: independent of every other card. About 2 min.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Volcor, stealth
def card_volcor_stealth():
    setup = subj_setup("Setup: god mode, one hop to Volcor, the clear within 30 yd, his flags, faction and AI class read (W2)", VOL, VOL_G, "Volcor at his spawn above the Ashenvale road",
                       CLS_VOL, "npcFlags: 3.", "at rest he is a gossip and quest giver (npc flags 3, `w0510`); otherwise (an earlier run's escort is not over: he is back 60 s after it) cannot judge")

    acts = acc_open() + near_click(VOL, VOL_G, "the player's click on Volcor opens his gossip with the quests he gives (994 and 995)")
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += accept_press(QT_STEALTH, c="the player presses Accept on 995 \"Escape Through Stealth\" (the module's accept hook starts the stealth walk at it)")
    acts += [hold_to("trtAcc", 1.5)] + npc_info("f1", "VO8: at the accept + 1.5 s his npc flags and faction (the temporary faction 35)")
    acts += acc_pressed("ap")
    acts += [hold_to("trtAcc", 4.5)] + say_read("sy", [("1236", 0, 4.5, "trtAcc")], "VO8: the monster-say record: line 1236 within acc .. acc+4.5")
    acts += pick_unit(VOL, mx=6) + [hold_to("trtAcc", 6.8), mark("au"), say(".list auras", "FALLBACK, a GM read: the auras on the selected Volcor (the Moonstalker form 10849)"), w(2), mark("aue")]
    chk = [P_ACC("ap"),
           E("Faction: 35.", "chat", after="f1", before="f1e", mn=1,
             quote="VO8: the accept sets the temporary faction 35 (`ds:774-796`): `.npc info` at acc+1.5 says \"Faction: 35.\"; D6: rows: the same (the rows package)"),
           E("ds say1236=ok", "lua", after="sy", before="sye", mn=1,
             quote="VO8: after the bow he says -1001236 \"I'll make my way to the road now\" (`ds:856-895`; benilla's text, a part is matched), about 1 s after the accept: acc .. acc+4.5; D6"),
           E("10849", "chat", any_=["Moonstalker"], after="au", before="aue", mn=1,
             quote="VO8: 4 s after the line he casts 10849 \"Form of the Moonstalker\" on himself (`ds:856-895`): `.list auras` at acc+6.8 names it (the reply's wording is unverified: the id or the "
                   "name); the step is over by about acc+9, when he starts to walk; D6")]
    s_acc = Step("Accept", "One accepts 995 through Volcor's dialog: faction 35, he says his line, he takes the Moonstalker form (VO8)", acts, chk, timeout=150)

    acts = [mark("wk"), until("return GetTime() - (trtAcc or GetTime()) >= 55", every=1, mx=90, c="the lead stands by and watches (a player does): Volcor walks six points over about 60 yd from acc+9, until acc+55")]
    chk = [mod_prem("Faction: 35.", "the accept started the stealth walk"),
           E("gone %d " % VOL_E, "wire", after="wk", within=45, mn=1,
              quote="VO8: at the sixth point (point 5: the walk starts at acc+9 and covers about 60 yd, so acc+17 at a run, acc+35 at a walk) he vanishes "
                    "(`ds:774-796`, `ds:856-895`): wire `gone 3692` in wk .. wk+45 (wk about acc+9, the lead's wait to acc+55); D6")]
    s_walk = Step("Walk", "Volcor walks the stealth path and vanishes (VO8)", acts, chk, timeout=150)

    acts = status_reads("eq", Q_STEALTH, "VO8: the quest as the server holds it after the walk (COMPLETE)", n=4, gap=1.5)
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_STEALTH, "FALLBACK, cleanup: 995 leaves the log"), w(1), NO_TARGET, w(0.5)]
    chk = [mod_prem("Faction: 35.", "the accept started the stealth walk"),
           Q_COMPLETE("eq", Q_STEALTH, "VO8: point 5: 995 is complete for the group (`ds:856-895`): `.quest status 995` \"[COMPLETE]\" after the walk; D6 (rows: the same)")]
    s_end = Step("End", "995 is complete for One (VO8)", acts, chk, timeout=60)

    steps = finish(setup, [s_acc, s_walk, s_end])
    add("ds-volcor-stealth", "Escape-Through-Stealth",
        "Darkshore: Escape Through Stealth -- Volcor's stealth walk, his line, the Moonstalker form, the credit and his vanishing (W2, VO8)",
        steps, 90, SETUP_WHY + "; the clear within 30 yd of Volcor", "clear",
        "the Setup's `.aoedamage` clears the hostiles within 30 yd of Volcor's spawn; the stealth walk is six points over open ground and the card fights nothing",
        {}, [
            "Lead faction: One (Alliance): 995 is an Alliance quest (`RequiredRaces` 589) and Volcor an Alliance NPC. Measures W2, VO8 (SHEET 5: Setup, Accept, Walk, End; Volcor 3692 at guid 37096). "
            "`[setup]`: `quests_rewarded = [993]`, `quests_absent = [994, 995]`. Accept: 995 through the dialog (the gossip lists both quests; the title picks 995); `.npc info` at acc+1.5 "
            "(faction 35), line 1236 in acc .. acc+4.5, `.list auras` at acc+6.8 (FALLBACK, the reply's wording unverified). Walk: the lead stands by from about acc+9 to acc+55; `gone 3692` in wk .. wk+45. End: "
            "`.quest status 995` \"[COMPLETE]\", then `.quest remove 995` (cleanup). KNOWN FAILS: none (VO8, D6: rows: the same, the rows package 20261118280000). ORDER on one world: this card runs FIRST of the three Volcor cards; ds-volcor-force at least 7 min after any earlier force run "
            "(Grimclaw's 413 s respawn), then ds-terenthis. Volcor is back 60 s after this card (his respawn). About 1.5 min. Not covered: VO9-VO12.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- the Threshwackonator
def card_thresh():
    setup = subj_setup("Setup: god mode, one hop to the Threshwackonator, the clear within 30 yd, his flags and AI class read (W2)", THR, THR_G,
                       "the Threshwackonator 4100 on the shore (the AI class is read on him)", CLS_THR, "npcFlags: 1.",
                       "at rest he is a gossip NPC (npc flags 1); otherwise (an earlier run's kill: he is back 275 s after it) cannot judge")

    acts = hop_to(".go creature %d" % GEL_G, "Gelkak Gyromast, 220 yd from the Threshwackonator (the walk back is the Gossip step's)") + acc_open()
    acts += near_click(GEL, GEL_G, "the player's click on Gelkak opens his quest dialog (he gives 2078)")
    acts += accept_press(QT_THRESH, c="the player presses Accept on 2078 \"Gyromast's Revenge\" (its source item 7442 Gyromast's Key comes with it)")
    acts += [w(1.5)] + acc_pressed("ap") + lread("ky", "return 'ds n7442=' .. trtcount(7442)", "the key in the bag after the accept")
    chk = [P_ACC("ap"), E("ds n7442=1", "lua", after="ky", before="kye", mn=1, premise=True,
                          quote="the accept gave the source item 7442 Gyromast's Key (the core's, equal on both); otherwise the gossip option cannot be judged")]
    s_acc = Step("Accept", "One accepts 2078 at Gelkak (the key 7442 comes with it)", acts, chk, timeout=120)

    # from Gelkak first 10 yd south to the shore line the Lead step walks: the straight line to its middle point crosses a dip (terrain -0.6 at 7731, -764) 17 yd out
    # (a client walk stopped there, w1-20261115-204547 and i1-20261115-205442); the shore line stays over it (vmap floor 0.24 and up, nothing at body height)
    back = [(7734.7, -772.8), (7639.7, -732.8), (7534.7 + 5.3, -712.8)]
    acts = [walk(x, y, "leg %d of 3 from Gelkak back along the shore line, open ground, 10, 103 and 102 yd" % (i + 1)) for i, (x, y) in enumerate(back)]
    acts += [w(1)] + near_click(THR, THR_G, "the player's click on the Threshwackonator opens his gossip")
    acts += gossip_read("g1", "TH1: the Threshwackonator's gossip")
    acts += [lua("trtSel = GetTime() return trtgsel('Insert key')", "the player picks the option \"[PH] Insert key\" (matched by a part, the page's text is recorded)"), w(2)]
    acts += say_read("t3", [("3012", 0, 8, "trtSel")], "TH2: the text emote 3012 within the select + 8 s")
    chk = [E("Insert key", "lua", after="g1o", before="g1p", mn=1,
             quote="TH1: with 2078 INCOMPLETE the gossip shows the option \"[PH] Insert key\" on text 718 (`ds:565-572`; benilla's text, a part is matched): the options read has it; D3: rows: the same (the rows package)"),
           E("ds say3012=ok", "lua", after="t3", before="t3e", mn=1,
             quote="TH2: the select closes the menu and the Threshwackonator emotes -3012 \"prepared to follow\" (`ds:574-588`; a part of the text is matched) in select .. select+8; D3")]
    s_gos = Step("Gossip", "One walks back to the Threshwackonator and picks the gossip option: the emote (TH1, TH2)", acts, chk, timeout=240)

    P_OPT = E("Insert key", "lua", after="g1o", before="g1p", mn=1, premise=True,
              quote="the gossip showed the option (the Gossip step's options read), i.e. the gossip hook ran (the module's, or the rows package's gossip rows); otherwise there is nothing to follow and the step cannot be judged")
    # line 2704 is awaited from here: the follow's trigger may fire on the last leg (w2-20261115-223637: he attacked at 22:39:15.4 during this step and
    # the Gelkak step's own reset at 22:39:16.7 lost the line, read "ds said2704=no n=1")
    acts = pick_unit(THR) + [lua("trtNc = 0 trtSay['2704'] = nil trtCnt['2704'] = nil return 'ds lead armed'", "the line 2704 is awaited afresh from the lead's start")]
    for i, (x, y) in enumerate(THR_LEGS):
        acts += [walk(x, y, "leg %d of 4 along the shore to Gelkak, open ground (he follows the lead: no quest, no faction change)" % (i + 1))]
        if i < 2:
            # the wait selects and measures, it never follows him: on a world where he stands the lead's own follow ran it back to him (w1-20261115-221700:
            # "follow: running at 106.7 yd", the next legs over the walk cap, "blocked at X 7563.0 Y -720.0")
            acts += pick_unit(THR) + [until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return CheckInteractDistance('target', 4) and true or false"
                                            % (esc(THR), esc(THR)), every=1, mx=30,
                                            c="the lead stands and waits until the Threshwackonator is within 28 yd (the follower must stay within 100 yd), at most 30 s")]
    acts += pick_unit(THR) + lread("fl", "return trtunit('%s')" % esc(THR), "TH2: the Threshwackonator by the lead after the walk")
    chk = [P_OPT, E("ds unit=ok near", "lua", after="fl", before="fle", mn=1,
                    quote="TH2: he follows the lead (`ds:574-588`): after 220 yd along the shore he stands within 11 yd of the lead (alive); D3")]
    s_lead = Step("Lead", "One leads the Threshwackonator along the shore to Gelkak (TH2)", acts, chk, timeout=200)

    acts = [lua("return 'ds gelkak armed'", "the line is awaited since the Lead step's start"), mark("gk"),
            until("return trtSay['2704'] ~= nil", every=0.5, mx=20, c="the lead waits up to 10 s at 8 yd from Gelkak for line 2704 (the follow's own distance may be enough)"),
            walk(7740.5, -771.5, "FALLBACK, a player's step: closer to Gelkak (about 4 yd), in case the follow's trigger needs it"),
            until("return trtSay['2704'] ~= nil", every=0.5, mx=24, mk="g4", c="the lead waits up to 12 s more for line 2704"), w(2)]
    acts += lread("gs", "return 'ds spk=' .. tostring(trtSpk['2704']) .. ' ' .. trtyes('2704')", "TH3: the speaker of line 2704")
    chk = [P_OPT,
           E("ds said2704=yes", "lua", after="gs", before="gse", mn=1,
             quote="TH3: within 10 yd of Gelkak he says -2704 \"Swabie, what have ye done\" (`ds:535-558`; a part of the text is matched); D3"),
           E("ds spk=Gelkak Gyromast", "lua", after="gs", before="gse", mn=1,
             quote="TH3: the speaker of line 2704 is Gelkak Gyromast; D3"),
           E("Threshwackonator", "combat", after="gk", within=40, mn=1,
             quote="TH3: it turns faction 14 and attacks the leader (`ds:535-558`): a combat-log line naming the Threshwackonator (a blow at One) in gk .. gk+40 (the lead swings nothing yet); D3")]
    s_gel = Step("Gelkak", "At Gelkak the Threshwackonator turns hostile: Gelkak's line and its attack on One (TH3)", acts, chk, timeout=120)

    # turned to him before the first swing (w2-20261115-223637: "swing refused: facing" at the step's start)
    acts = [lua("trtDie = {} trtDieN = 0 trtAoeN = 0 trtSwN = 0 return 'ds kill armed'", "the death counts start afresh")] + pick_unit(THR)
    acts += [A({"melee": True}, "One holds melee with the Threshwackonator as a player does"), FACE, w(1, "the turn reaches the server before the first swing"),
            until("trtfg({'%s'}, 12, false) return %s" % (esc(THR), deaths_ge(THR, 1)), every=0.5, mx=160, mk="k1",
                  c="the lead fights the Threshwackonator (a swing only within 9.9 yd, again while no blow was read for 4 s); FALLBACK `.aoedamage` 12 s into the fight (count recorded) until \"The "
                    "Threshwackonator 4100 dies.\""),
            A({"melee": False}, "One lets the melee go")]
    acts += lread("kr", "return 'ds kill aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings of the kill")
    acts += status_read("qs", Q_THRESH, "TH4: the quest as the server holds it after the kill (COMPLETE)")
    chk = [P_OPT,
           E("%s dies." % THR, "combat", after="s5", before="kre", mn=1,
             quote="TH4: the Threshwackonator dies (the lead's blows, the FALLBACK `.aoedamage` at 12 s if he lives, its count in the record): \"The Threshwackonator 4100 dies.\" in the step's window; D3"),
           Q_COMPLETE("qs", Q_THRESH, "TH4: 2078's objective (kill 6669 x1) is done: `.quest status 2078` \"[COMPLETE]\"; D3 (rows: the same)")]
    s_kill = Step("Kill", "One kills the Threshwackonator: 2078 completes (TH4)", acts, chk, timeout=240)

    steps = finish(setup, [s_acc, s_gos, s_lead, s_gel, s_kill])
    add("ds-thresh", "Gyromasts-Revenge",
        "Darkshore: Gyromast's Revenge -- the key, the gossip option, the lead along the shore, Gelkak's turn and the kill (W2, TH1-TH4)",
        steps, 300, SETUP_WHY + "; the clear within 30 yd of the Threshwackonator", "clear",
        "the Setup's `.aoedamage` clears the hostiles within 30 yd of the Threshwackonator; the shore between him and Gelkak is open ground and the card fights only him",
        {}, [
            "Lead faction: One (Alliance): 2078 is an Alliance quest (`RequiredRaces` 589), Gelkak Gyromast an Alliance NPC. Measures W2, TH1-TH4 (SHEET 5: Setup, Accept, Gossip, Lead, Gelkak, "
            "Kill; the Threshwackonator 6669 at guid 36626, Gelkak 6667 at guid 36625, about 220 yd apart). `[setup]`: `quests_rewarded = [2098]`, `quests_absent = [2078]`. The Setup is at the "
            "Threshwackonator (W2 is read on him); Accept hops to Gelkak (GM-set, labelled) and takes 2078 with the key 7442; Gossip walks back along the Lead step's shore line (three legs of 10, 103 and 102 yd: the straight line from Gelkak crosses a dip a client walk stopped in) "
            "and reads the options and the page's whole text (TH1); Lead walks the shore to Gelkak with the follower within 28 yd between legs (the legs come from the planner over the "
            "server's floor; the shore's z is 0.3-3.2, the route may wade: a first-run question); Gelkak waits up to 10 s at 8 yd for line 2704, then steps to about 4 yd (the SHEET says "
            "stop 8 yd; the follow's trigger distance is 10 yd, the step is only a fallback), and judges the speaker and the first hostile combat line. KNOWN FAILS: none (TH1, TH2, D3: rows: "
            "the same, the rows package 20261118280000). ORDER: independent of the other cards. The Threshwackonator is "
            "back 275 s after the kill. About 5 min. Not covered: TH5, TH6.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Therylune
# her path's clear for the lost check (`script_waypoint` 3584: point 3, between 5 and 6, points 6, 10, 13, 17): out of combat is the lost check's condition, and a
# Twilight Disciple 38 yd from her spawn (outside the Setup's 30 yd) attacked her at point 3 and killed her (i2-20261115-205529: wire "attack start by 2338 on 3584"
# at 20:58:41, "hp- 3584 0/425" at 20:59:16), so the quest failed by her death and her place read was her corpse
THY_PATH_CLEAR = [(4507.53, 383.78, 33.0, "her point 3"), (4556.0, 371.2, 32.3, "her path between points 5 and 6"), (4592.41, 369.13, 31.5, "her point 6"),
                  (4590.23, 350.9, 36.3, "her point 10"), (4564.75, 344.04, 44.2, "her point 13"), (4563.32, 316.83, 53.2, "her point 17")]


def thy_setup(path_clear=False):
    more = [(FLOOR.go(1, x, y, z, why), why) for (x, y, z, why) in THY_PATH_CLEAR] if path_clear else ()
    return subj_setup("Setup: god mode, one hop to Therylune, the clear within 30 yd%s, her flags, faction and AI class read (W2)" % (" and along her path" if path_clear else ""),
                      THY, THY_G, "Therylune at her spawn in the Twilight camp",
                      CLS_THY, "npcFlags: 2.", "at rest she is a quest giver (npc flags 2, `w0510`); otherwise (an earlier run's escort is not over: she is back 60 s after it) cannot judge",
                      more_clear=more)


def thy_accept():
    acts = acc_open() + near_click(THY, THY_G, "the player's click on Therylune opens her quest dialog (she gives 945)")
    acts += accept_press(QT_THY, c="the player presses Accept on 945 \"Therylune's Escape\" (the module's accept hook starts the escort at it)")
    acts += [hold_to("trtAcc", 1.5)] + npc_info("f1", "TY1: at the accept + 1.5 s her flags and faction (the temporary faction 79)")
    acts += acc_pressed("ap")
    acts += [hold_to("trtAcc", 8)] + lread("by", "return trtbyat('1', '%s', 1, trtAcc, 0, 9)" % THY, "TY1: the first line of her speaker record against the accept (Darnassian: the speaker and its time, not its words)")
    chk = [P_ACC("ap"),
           E("Faction: 79.", "chat", after="f1", before="f1e", mn=1,
             quote="TY1: the accept sets the temporary faction 79 (`ds:641-654`): `.npc info` at acc+1.5 says \"Faction: 79.\"; D4: rows: the same (the rows package)"),
           E("ds by1=ok", "lua", after="by", before="bye", mn=1,
             quote="TY1: point 0 (2.5 s after the start): she says -1001189 in Darnassian (`ds:641-654`): her first monster line arrives in acc .. acc+9 (a Human hears it garbled: the speaker and its "
                   "time are judged, not its words); D4")]
    return Step("Accept", "One accepts 945 through Therylune's dialog: her faction and her first line (TY1)", acts, chk, timeout=150)


def THY_MOVED():
    return moved_ok("mv", "Therylune")


def card_therylune():
    setup = thy_setup()
    accept = thy_accept()
    names = [THY]
    acts = [esc_arm(names, "trtMv = nil "), until("trtke(true, 3, false) return GetTime() - (trtAcc or 0) >= 25", every=0.5, mx=70,
                                                   c="the lead follows Therylune and defends her (a swing only within 9.9 yd, FALLBACK `.aoedamage` 3 s into a foe's fight, count recorded) to acc+25")]
    acts += moved_read("mv", THY, THY_AT[0], THY_AT[1], 15, "TY1: at about acc+25 her distance from her spawn (the escort walks at 2.35 yd/s: about 55 yd)")
    acts += [until("trtke(true, 3, false) if trtMv == false then return true end return GetTime() - (trtAcc or 0) >= 80", every=0.5, mx=120,
                   c="the lead follows and defends her to acc+80 (the credit at point 17 is about acc+100, her 21-point walk through the Twilight camp)")]
    chk = [mod_prem("Faction: 79.", "the accept started the escort"), THY_MOVED()]
    s_walk = Step("Walk", "One follows Therylune and defends her on her walk (TY1, TY2)", acts, chk, timeout=300)

    acts = [until("trtke(true, 3, false) if trtMv == false then return true end local l = trtBy['%s'] return l and table.getn(l) >= 2" % THY, every=0.5, mx=240, mk="c1",
                  c="the lead follows and defends her until her second line is heard (point 19, about acc+110; the fights hold her path), at most 120 s")]
    acts += status_reads("cq", Q_THY, "TY2: the quest as the server holds it at point 17 (COMPLETE): the credit comes about 10 s before her second line", n=3, gap=1.0)
    chk = [mod_prem("Faction: 79.", "the accept started the escort"), THY_MOVED(),
           Q_COMPLETE("cq", Q_THY, "TY2: point 17: 945 is complete for the group (`ds:623-626`): `.quest status 945` \"[COMPLETE]\" once her second line is heard (the credit is 10 s earlier); D4")]
    s_credit = Step("Credit", "945 completes at her point 17 (TY2)", acts, chk, timeout=300)

    acts = lread("by2", "return trtbyat('2', '%s', 2, trtAcc, 95, 220)" % THY, "TY3: her second line against the accept (about acc+110 on a clear path, later by the fights)")
    chk = [mod_prem("Faction: 79.", "the accept started the escort"), THY_MOVED(),
           E("ds by2=ok", "lua", after="by2", before="by2e", mn=1,
             quote="TY3: point 19: she says -1001188 in Darnassian and runs (`ds:627-631`): her second monster line in acc+95 .. acc+220 (the speaker and the time are judged, not the words); D4")]
    s_run = Step("Run", "She says her second line and runs (TY3)", acts, chk, timeout=60)

    acts = [mark("gn"), until("trtke(true, 3, false) return GetTime() - (trtBy['%s'] and trtBy['%s'][2] or GetTime()) >= 14" % (THY, THY), every=0.5, mx=60,
                              c="the lead follows her to her path's end (point 20, 2 s wait after 1188's 4 s): about 14 s after her second line")]
    acts += [mark("bk")] + legs(THY_BACK) + pick_unit(THY, every=2, mx=45)
    acts += unit_gps("pl", THY_AT[0], THY_AT[1], 15, "TY4: her place after the respawn: she stands at her spawn")
    chk = [mod_prem("Faction: 79.", "the accept started the escort"), THY_MOVED(),
           E("gone %d " % THY_E, "wire", after="gn", within=30, mn=1,
             quote="TY4: point 20: she vanishes (no instant respawn): wire `gone 3584` in gn .. gn+30 (gn about 14 s before the end of her path); D4"),
           E("seen %d " % THY_E, "wire", after="bk", within=110, mn=1,
             quote="TY4: she is back 60 s later at her spawn (`ds:641-654`, her respawn): wire `seen 3584` again in bk .. bk+110 (the lead walks back along her path, 200 yd, while she is away); D4"),
           E("ds pl ok", "lua", after="pl", before="ple", mn=1,
             quote="TY4: the respawned Therylune stands at her spawn: `.gps` within 15 yd of (4519.74, 410.48); D4")]
    s_gone = Step("Gone", "She vanishes at her path's end and is back at her spawn 60 s later (TY4)", acts, chk, timeout=300)

    steps = finish(setup, [accept, s_walk, s_credit, s_run, s_gone])
    add("ds-therylune", "Therylunes-Escape",
        "Darkshore: Therylune's Escape -- the escort from her camp: the faction, her two lines, the credit, her vanishing and her return (W2, TY1-TY4)",
        steps, 360, SETUP_WHY + "; the clear within 30 yd of her spawn", "clear",
        "the Setup's `.aoedamage` clears the hostiles within 30 yd of her spawn (three Twilight Disciples and Firecaller Radison stand there); on her walk the lead defends her and fights only what attacks "
        "(the FALLBACK blow 3 s into a foe's fight, count recorded)",
        {}, [
            "Lead faction: One (Alliance): 945 is an Alliance quest (`RequiredRaces` 589), her ender Therysil an Alliance NPC. Measures W2, TY1-TY4 (SHEET 5: Setup, Accept, Walk, Credit, Run, Gone; "
            "Therylune 3584 at guid 36533, the quest 945). `[setup]`: `quests_absent = [945]`. Her two lines are in Darnassian: they are judged by the speaker record (the time of her n-th monster "
            "line against the accept), not by words (SHEET 7.4). The walk reads her distance from her spawn at acc+25 (a world where she has not moved ends the waits at once and the later steps are "
            "cannot-judge). Credit reads `.quest status 945` once her second line is heard (the credit is at point 17, about 10 s earlier). Gone: `gone 3584` after the second line, then the lead walks "
            "back along her path and reads `seen 3584` and her place (a place read, as the SHEET says). KNOWN FAILS: none (TY1, D4: rows: the same, the rows package "
            "20261118280000). ORDER: ds-therylune-lost runs BEFORE ds-therylune on one world (it leaves 945 abandoned and her home); she is back 60 s after "
            "this card. About 6 min. Not covered: TY5 is ds-therylune-lost's; TY6-TY8.",
        ])


def card_therylune_lost():
    setup = thy_setup(path_clear=True)
    accept = thy_accept()
    acts = [hold_to("trtAcc", 6, c="the lead stands by her to acc+6 (her first line is heard by then)")] + legs(THY_AWAY)
    acts += [w(10)] + from_point("aw", THY_AT[0], THY_AT[1], "the lead's place (a record: his distance from her spawn)")
    pts = ", ".join("%.2f, %.2f" % xy for xy in THY_PATH_6_17)
    acts += [lua("if not (trtGX and trtGY) then return 'ds away=noread' end local P = { %s } local m = 100000 "
                 "for i = 1, table.getn(P) - 3, 2 do local ax, ay, dx, dy = P[i], P[i + 1], P[i + 2] - P[i], P[i + 3] - P[i + 1] "
                 "local t = ((trtGX - ax) * dx + (trtGY - ay) * dy) / (dx * dx + dy * dy) if t < 0 then t = 0 elseif t > 1 then t = 1 end "
                 "local ex, ey = trtGX - ax - t * dx, trtGY - ay - t * dy local d = math.sqrt(ex * ex + ey * ey) if d < m then m = d end end "
                 "return (m > 100) and ('ds away=ok p=' .. string.format('%%.0f', m)) or ('ds away=off p=' .. string.format('%%.0f', m))" % pts,
                 "the lead's nearest distance (2D) to her path from point 6 to point 17: over 100 yd, so she leaves the lost check's 100 yd before her credit"), w(1), mark("aw2")]
    chk = [mod_prem("Faction: 79.", "the accept started the escort"),
           E("ds away=ok", "lua", after="aw", before="aw2", mn=1, premise=True,
             quote="the lead stands more than 100 yd from every point of her path from point 6 to point 17 (`script_waypoint` 3584; the walk away from her, a player's), so out of combat "
                   "she passes beyond the lost check's 100 yd before her credit at point 17; otherwise the lost check cannot be judged")]
    s_away = Step("Away", "The lead walks away from her out of combat, beyond 100 yd (TY5 premise)", acts, chk, timeout=200)

    acts = status_reads("ls", Q_THY, "TY5: the quest as the server holds it after the lost check (FAILED for the group's incomplete members)", n=8, gap=1.5)
    back = list(reversed(THY_AWAY[:-1])) + [(THY_AT[0], THY_AT[1] - 9.0)]
    acts += [mark("bk")] + legs(back) + pick_unit(THY, every=2, mx=30)
    acts += unit_gps("pl", THY_AT[0], THY_AT[1], 15, "TY5: her place after the lost check: she is back at her spawn (reset home)", sel=THY)
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_THY, "FALLBACK, cleanup: 945 leaves the log"), w(1), NO_TARGET, w(0.5)]
    chk = [mod_prem("Faction: 79.", "the accept started the escort"),
           E("ds away=ok", "lua", after="aw", before="aw2", mn=1, premise=True,
             quote="the lead stood more than 100 yd from her path from point 6 to point 17 (the Away step); otherwise cannot judge"),
           E("Quest ID: %d - [FAILED]" % Q_THY, "chat", after="ls", before="lse", mn=1,
             quote="TY5: One is beyond 100 yd while she is out of combat: the lost check (every 5 s, `esc:312-331`) fails 945 for the group's INCOMPLETE members (`esc:216-247`): "
                   "`.quest status 945` \"[FAILED]\" in the reads from l; D4"),
           E("ds pl ok", "lua", after="pl", before="ple", mn=1,
             quote="TY5: she is reset home (`esc:336-353`): the lead is back at her spawn and she stands within 15 yd of (4519.74, 410.48) (`.gps`); D4")]
    s_back = Step("Back", "The lost check fails 945 and she is back at her spawn (TY5)", acts, chk, timeout=240)

    steps = finish(setup, [accept, s_away, s_back])
    add("ds-therylune-lost", "Therylunes-Escape",
        "Darkshore: Therylune's Escape, the lost check -- the lead beyond 100 yd, 945 fails, she is reset home (W2, TY1, TY5)",
        steps, 210, SETUP_WHY + "; the clear within 30 yd of her spawn and along her path", "clear",
        "the Setup's `.aoedamage` clears the hostiles within 30 yd of her spawn and of six points of her path to point 17 (the lost check needs her out of combat); the walk away is out of combat (the camp's disciples stand within 40 yd of her spawn and the lead keeps god mode)",
        {}, [
            "Lead faction: One (Alliance): 945 is an Alliance quest (`RequiredRaces` 589). Measures W2, TY1, TY5 (SHEET 5: Setup, Accept, Away, Back). `[setup]`: `quests_absent = [945]`. The Setup "
            "is ds-therylune's plus the clear along her path to point 17 (six GM hops, each with the 30 yd `.aoedamage`: the lost check needs her out of combat, and a camp foe "
            "beyond the 30 yd of her spawn attacked and killed her at point 3); the Accept is ds-therylune's. Away: at acc+6 the lead walks five legs (the client's collision ends the walk at (4462.7, 391.5), "
            "measured twice) and waits 10 s out of combat; the premise is his nearest distance to her path from point 6 to point 17, over 100 yd (about 107 yd there): she walks "
            "away from him and the lost check fails 945 before her credit. Back: `.quest status 945` eight times 1.5 s apart (\"[FAILED]\", TY5), the lead walks back and "
            "reads her place (within 15 yd of her spawn); then `.quest remove 945`. KNOWN FAILS: none (TY1, TY5, D4: rows: the same, the rows package "
            "20261118280000). ORDER: this card runs BEFORE ds-therylune on one world. About 3.5 min. Not covered: TY6-TY8.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Remtravel
def rem_moved():
    return moved_ok("mv", "Prospector Remtravel")


def card_remtravel():
    setup = subj_setup("Setup: god mode, one hop to Remtravel, the clear within 30 yd, his flags, faction and AI class read (W2)", REM, REM_G, "Remtravel at his spawn by Hollee's tent",
                       CLS_REM, "npcFlags: 2.", "at rest he is a quest giver (npc flags 2); otherwise (an earlier run's escort is not over: he is back at once at its end) cannot judge",
                       faction=("Faction: 55.", "at rest his faction is 55 (`w0510`); otherwise (an earlier run's escort is not over) the card cannot judge"))

    acts = acc_open() + near_click(REM, REM_G, "the player's click on Remtravel opens his quest dialog (he gives 731)")
    acts += accept_press(QT_REM, c="the player presses Accept on 731 \"The Absent Minded Prospector\" (the module's accept hook starts the escort at it)")
    acts += [hold_to("trtAcc", 1.5)] + npc_info("f1", "RT1: at the accept + 1.5 s his flags and faction (faction 10, set)")
    acts += acc_pressed("ap")
    acts += [hold_to("trtAcc", 5)] + say_read("sy", [("925", 0, 5, "trtAcc")], "RT1: the monster-say record: line 925 within acc .. acc+5")
    chk = [P_ACC("ap"),
           E("Faction: 10.", "chat", after="f1", before="f1e", mn=1,
             quote="RT1: the accept sets faction 10 (`ds:490-505`): `.npc info` at acc+1.5 says \"Faction: 10.\"; D2: rows: the same (the rows package)"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="RT1: his npc flags go to 0 at the start (`esc:472-534`): `.npc info` says \"npcFlags: 0.\"; D2"),
           E("move %d " % REM_E, "wire", after="acc", within=6, mn=1,
             quote="RT1: the accept starts the escort walking (the first point 2.5 s after the start, `esc:30`): his first wire move in acc .. acc+6; D2: rows: the same"),
           E("ds say925=ok", "lua", after="sy", before="sye", mn=1,
             quote="RT1: at the start he says -1000925 \"let's go find where I left that mysterious fossil\" with an emote (`ds:490-505`; a part of the text is matched) in acc .. acc+5; D2")]
    s_acc = Step("Accept", "One accepts 731 through Remtravel's dialog: faction 10, flags 0, his first line, he moves (RT1)", acts, chk, timeout=150)

    names = [REM]
    P1 = [mod_prem("Faction: 10.", "the accept started the escort")]
    acts = [esc_arm(names, "trtMv = nil " + ESC_REACH), until("trtke(true, 3, false) return GetTime() - (trtAcc or 0) >= 12", every=0.5, mx=40, c="the lead follows Remtravel and defends him to acc+12")]
    acts += moved_read("mv", REM, REM_AT[0], REM_AT[1], 15, "RT1: at about acc+12 his distance from his spawn (walk speed 2.35 yd/s: about 25 yd)")
    acts += [heard("927", 130, mk="p9")]
    acts += say_read("t1", [("926", 15, 80, "trtAcc"), ("927", 30, 120, "trtAcc")], "RT2: lines 926 (point 5, about acc+26) and 927 (point 9, about acc+41) in clock windows from the accept")
    chk = P1 + [rem_moved()] + says_ok("t1", [
        ("926", "RT2: point 5: he says -1000926 \"Now where did I put that mysterious fossil\" (`ds:410-468`; a part of the text is matched), about acc+26: window acc+15 .. acc+80; D2"),
        ("927", "RT2: point 9: he says -1000927 \"nothing up here\" (`ds:410-468`), about acc+41: window acc+30 .. acc+120 (an ambush holds the clock); D2")])
    s_walk = Step("Walk", "One follows Remtravel: his first lines at points 5 and 9 (RT2)", acts, chk, timeout=240)

    # ambush 1 at point 10: one scout; then 928 at point 13
    acts = [lua("trtDie = {} trtDieN = 0 trtAoeAt = nil return 'ds amb1 armed'", "the death counts start afresh"), mark("a1"),
            until("trtke(true, 3, true) if trtMv == false then return true end return (trtDie['Gravelflint Scout'] or 0) >= 1 or GetTime() - (trtSay['927'] or GetTime()) >= 12", every=0.5, mx=60,
                  c="the lead defends him without a swing while the scout runs in (a foe still running in is beyond reach), at most 30 s; FALLBACK `.aoedamage` 3 s into his fight"),
            until("trtke(true, 3, false) if trtMv == false then return true end return %s" % deaths_ge("Gravelflint Scout", 1), every=0.5, mx=120, mk="a1d",
                  c="the lead assists him and fights the scout at reach (the swing only within 9.9 yd); FALLBACK `.aoedamage` 3 s into his fight if it lives; until \"Gravelflint Scout dies.\""),
            heard("928", 120, mk="p13")]
    acts += lread("a1r", "return 'ds amb1 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings of the ambush")
    acts += say_read("t2", [("928", 30, 160, "trtAcc")], "RT2: line 928 (point 13, about acc+53)")
    chk = P1 + [rem_moved(),
                E("seen %d " % 2158, "wire", after="a1", before="a1re", mn=1,
                  quote="RT3: point 10: one Gravelflint Scout 2158 appears at (4639.86, 631.96, 7.48) and attacks him (`ds:426-428`, `ds:478-482`): wire `seen 2158` in a1 .. the ambush's record (a1re); D2"),
                E("Gravelflint Scout dies.", "combat", after="a1", before="a1re", mn=1,
                  quote="RT3: the scout dies (the lead's blows, the FALLBACK `.aoedamage` 3 s into his fight if it lives, its count in the record): \"Gravelflint Scout dies.\" in a1 .. the ambush's record (a1re); D2")]
    chk += says_ok("t2", [("928", "RT2: point 13: he says -1000928 \"Green Hills of Stranglethorn\" (`ds:410-468`; a part is matched), about acc+53: window acc+30 .. acc+160; D2")])
    s_a1 = Step("Ambush1", "Point 10: one Gravelflint Scout ambushes him; point 13 his line (RT3, RT2)", acts, chk, timeout=330)

    # ambush 2 at point 20: two scouts; 929 and 930 before it
    acts = [lua("trtDie = {} trtDieN = 0 trtAoeAt = nil return 'ds amb2 armed'", "the death counts start afresh"), mark("a2"), heard("930", 150, mk="p19"),
            until("trtke(true, 3, false) if trtMv == false then return true end return %s" % deaths_ge("Gravelflint Scout", 2), every=0.5, mx=180, mk="a2d",
                  c="the lead assists him and fights the two scouts at reach (the swing only within 9.9 yd); FALLBACK `.aoedamage` 3 s into his fight (two scouts kill him in about "
                    "11 s: the lead's blows on one leave the other on him); until two \"Gravelflint Scout dies.\"")]
    acts += lread("a2r", "return 'ds amb2 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings of the ambush")
    acts += say_read("t3", [("929", 40, 220, "trtAcc"), ("930", 40, 220, "trtAcc")], "RT2: lines 929 (point 18, about acc+75) and 930 (point 19, about acc+77)")
    chk = P1 + [rem_moved(),
                E("Gravelflint Scout dies.", "combat", after="a2", before="a2re", mn=2,
                  quote="RT4: point 20: two Gravelflint Scouts appear beside him (offsets -10/5 and -10/7, `ds:426-428`) and attack: two \"Gravelflint Scout dies.\" in a2 .. the ambush's record (a2re) (the lead's blows, "
                        "the FALLBACK `.aoedamage` 3 s into his fight, its count in the record); D2")]
    chk += says_ok("t3", [("929", "RT2: point 18: he says -1000929 \"left it in the tent\" (`ds:410-468`; a part is matched), about acc+75: window acc+40 .. acc+220; D2"),
                          ("930", "RT2: point 19: he says -1000930 \"Hollee's tent\" (`ds:410-468`), about acc+77: window acc+40 .. acc+220; D2")])
    s_a2 = Step("Ambush2", "Points 18-20: his lines, and two Gravelflint Scouts ambush him (RT2, RT4)", acts, chk, timeout=420)

    # talks between ambush 2 and 3. The lead leaves Hollee's tent by his own door route (`script_waypoint` 2917, points 21-24) before following again: the
    # follow's straight line from the tent's back (point 20) to him at points 22-24 runs into the tent's south wall (vmap surfaces at body height along
    # x 4614.5-4619, y 634-635). i1-20261115-222631: the lead stood at (4621.3, 638.0) from 22:31:21 to 22:32:54 ("follow: running at 4.5 -> 27.5 yd"),
    # a static Gravelflint attacked him alone at 22:31:34 and he died 37 yd away at 22:31:54 ("hp- 2917 0/392"); Talks, Ambush3 and End followed from it
    REM_DOOR = [(4624.15, 637.56, 21), (4622.97, 634.02, 22), (4616.93, 630.30, 23), (4614.55, 616.98, 24)]
    acts = [lua("trtAoeAt = nil return 'ds talks armed'"), mark("tk")]
    acts += [walk(x, y, "out of Hollee's tent by his own way: his point %d" % n) for (x, y, n) in REM_DOOR]
    acts += [heard("935", 220, mk="p36", c="the lead follows and defends him until line 935 (point 36, about acc+178), at most 220 s")]
    acts += say_read("t4", [("931", 100, 330, "trtAcc"), ("932", 100, 330, "trtAcc"), ("933", 100, 330, "trtAcc"), ("935", 120, 400, "trtAcc")],
                     "RT2: lines 931 + the emote 932 (point 30, about acc+143), 933 (point 31, about acc+148) and 935 (point 36, about acc+178)")
    chk = P1 + [rem_moved()]
    chk += says_ok("t4", [("931", "RT2: point 30: he says -1000931 \"hadn't noticed this earlier\" (`ds:410-468`; a part is matched), about acc+143: window acc+100 .. acc+330; D2"),
                          ("932", "RT2: point 30: the text emote -1000932 \"inspects the ancient, mossy stone\" (a part is matched), about acc+143: window acc+100 .. acc+330; D2"),
                          ("933", "RT2: point 31: he says -1000933 \"supposed to be looking\" (`ds:410-468`), about acc+148: window acc+100 .. acc+330; D2"),
                          ("935", "RT2: point 36: he says -1000935 \"didn't leave the fossil back here\" (`ds:410-468`), about acc+178: window acc+120 .. acc+400; D2")])
    s_talks = Step("Talks", "Points 30-36: his lines and the emote at the mossy stone (RT2)", acts, chk, timeout=300)

    # ambush 3 at point 37
    acts = [lua("trtDie = {} trtDieN = 0 trtAoeAt = nil return 'ds amb3 armed'", "the death counts start afresh"), mark("a3"),
            until("trtke(true, 3, true) if trtMv == false then return true end return GetTime() - (trtSay['935'] or GetTime()) >= 8", every=0.5, mx=40,
                  c="the lead defends him without a swing while the pair runs in (point 37 is about 5 s after 935)"),
            until("trtke(true, 3, false) if trtMv == false then return true end return %s and %s" % (deaths_ge("Gravelflint Bonesnapper", 1), deaths_ge("Gravelflint Geomancer", 1)),
                  every=0.5, mx=200, mk="a3d", c="the lead assists him and fights the pair at reach; FALLBACK `.aoedamage` 3 s into his fight (they flee at 15 %); until both \"dies.\"")]
    acts += lread("a3r", "return 'ds amb3 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings of the ambush")
    chk = P1 + [rem_moved(),
                E("Gravelflint Bonesnapper dies.", "combat", after="a3", before="a3re", mn=1,
                  quote="RT5: point 37: Gravelflint Bonesnapper 2159 appears at (4564.11, 553.67) and attacks him (`ds:426-428`): \"Gravelflint Bonesnapper dies.\" in a3 .. the ambush's record (a3re) (the FALLBACK "
                        "`.aoedamage` 3 s into his fight, its count in the record: they flee at 15 %); D2"),
                E("Gravelflint Geomancer dies.", "combat", after="a3", before="a3re", mn=1,
                  quote="RT5: and Gravelflint Geomancer 2160 at (4569.33, 549.43): \"Gravelflint Geomancer dies.\" in a3 .. the ambush's record (a3re); D2")]
    s_a3 = Step("Ambush3", "Point 37: a Gravelflint Bonesnapper and Geomancer ambush him (RT5)", acts, chk, timeout=330)

    # end
    acts = [lua("trtAoeAt = nil return 'ds end armed'"), heard("937", 160, mk="e", c="the lead follows and defends him until line 937 (point 48, about acc+254), at most 160 s"), w(1)]
    acts += status_reads("eq", Q_REM, "RT7: the quest as the server holds it at point 48 (COMPLETE)", n=4, gap=1.0)
    acts += say_read("t5", [("936", 150, 500, "trtAcc"), ("937", 170, 520, "trtAcc")], "RT2: lines 936 (point 47, about acc+247) and 937 + the emote (point 48, about acc+254)")
    chk = P1 + [rem_moved(), Q_COMPLETE("eq", Q_REM, "RT7: point 48: 731 is complete for the group (`ds:463-466`): `.quest status 731` \"[COMPLETE]\" after line 937; D2 (rows: the same)")]
    chk += says_ok("t5", [("936", "RT2: point 47: he says -1000936 \"I gave the mysterious fossil to Hollee\" (`ds:410-468`; a part is matched), about acc+247: window acc+150 .. acc+500; D2"),
                          ("937", "RT2: point 48: the text emote -1000937 \"goes back to work, oblivious\" (a part is matched), about acc+254: window acc+170 .. acc+520; D2")])
    s_end = Step("End", "He says his last lines and 731 completes (RT2, RT7)", acts, chk, timeout=240)

    # home
    acts = [hold_to("trtSay['937']", 6)] + pick_unit(REM, every=1, mx=12) + unit_gps("pl", REM_AT[0], REM_AT[1], 10, "RT8: his place after the path end: at his spawn (4678.63, 601.61)")
    acts += npc_info("f9", "RT8: at the path end + 8 s his flags and faction (back at 55)")
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_REM, "FALLBACK, cleanup: 731 leaves the log (it stays complete for the card's turn-in: none)"), w(1), NO_TARGET, w(0.5)]
    chk = P1 + [rem_moved(),
                E("ds pl ok", "lua", after="pl", before="ple", mn=1,
                  quote="RT8: at the path end he is back at his spawn at once (`esc:249-334`): `.gps` within 10 yd of (4678.63, 601.61) within 10 s of the last point; D2"),
                E("Faction: 55.", "chat", after="f9", before="f9e", mn=1,
                  quote="RT8: at the path end his faction is back to 55: the escort's end respawns him at once and `JustRespawned` restores the template faction (`esc:182-197`, `esc:270-285`): "
                        "`.npc info` says \"Faction: 55.\"; the lost check's `ResetEscort` respawns him the same way (`esc:336-353`), so SHEET module defect 6 is no defect on this core; D2")]
    s_home = Step("Home", "Remtravel is back at his spawn with faction 55 (RT8)", acts, chk, timeout=120)

    steps = finish(setup, [s_acc, s_walk, s_a1, s_a2, s_talks, s_a3, s_end, s_home])
    add("ds-remtravel", "The-Absent-Minded-Prospector",
        "Darkshore: The Absent Minded Prospector -- Remtravel's escort: faction 10, his ten lines, three Gravelflint ambushes, the credit and his return (W2, RT1-RT5, RT7, RT8)",
        steps, 480, SETUP_WHY + "; the clear within 30 yd of his spawn", "clear",
        "his path is his: the lead fights only the three ambushes and what attacks him (the FALLBACK blow 3 s into a foe's fight, count recorded); the Setup's `.aoedamage` clears only his spawn",
        {}, [
            "Lead faction: One (Alliance): 731 is an Alliance quest (`RequiredRaces` 589), its ender Archaeologist Hollee an Alliance NPC. Measures W2, RT1-RT5, RT7, RT8 (SHEET 5: Setup, Accept, Walk, "
            "Ambush1, Ambush2, Talks, Ambush3, End, Home; Prospector Remtravel 2917 at guid 37085; the step Talks is added to the SHEET's list to hold his lines 931-935 between the ambushes). `[setup]`: "
            "`quests_rewarded = [729]`, `quests_absent = [731]`. The lead follows him (FollowUnit, a player's, he is friendly) and defends him: the swing only within 9.9 yd, never with a foe "
            "still running in; with the assisted foe beyond 9.9 yd the lead follows the unit it attacks (the client follows no hostile unit); after Ambush2 the lead "
            "leaves Hollee's tent by his points 21-24 (the follow's straight line meets the tent's wall); the FALLBACK `.aoedamage` is named where it stands and its count recorded. His lines are judged by the monster-say record in clock windows from the accept (the "
            "times come from the escort's own path: 2.35 yd/s, the first point 2.5 s in, 44 s of waits), each wide for the fights that hold his path; they are widened from the first C++ run "
            "(SHEET 7.1). The walk reads his distance from his spawn at acc+12: a world where he has not moved ends every wait at once and the later steps are cannot-judge. KNOWN FAILS: "
            "none (RT1, D2: rows: the same, the rows package 20261118280000). Home judges \"Faction: 55.\" at the end of "
            "the path, equal on both: SHEET module defect 6 is no defect on this core (both the path end and the lost check's reset respawn him at once, and the respawn restores 55). ORDER: independent of the other cards; the next run waits until he is "
            "home. About 8 min. Not covered: RT6, RT9-RT12.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Volcor, force
def vol_moved():
    return moved_ok("mv", "Volcor")


# the clear of the static Blackwood camp on his path (`script_waypoint` 3692, points 7-11): the waves are counted by the combat log's "X dies." per name, and
# the FALLBACK blow killed the camp's own Blackwood Ursa and Shaman (i1-20261115-221703: the static guids 0091ff and 009202 at 22:20:41, 009201 and 009208 at
# 22:20:58, 0091fd and 009207 at 22:21:10, 0091fe at 22:21:23), so Wave2 and Wave3 ended on them and point 11's four summons (22:21:41) fell into the End.
# Each hop's 30 yd covers the statics the run's wire saw: (4615, 45) the five at 4597-4630 / 27-65, (4660, 55) the three at 4647-4682 / 40-56, (4645, 90) the one at 4641.7, 85.7.
VOL_PATH_CLEAR = [(4615.0, 45.0, 68.8, "the Blackwood camp by his points 7-9"), (4660.0, 55.0, 65.5, "the Blackwood camp east of his points 8-10"),
                  (4645.0, 90.0, 60.4, "his points 10-11")]


def card_volcor_force():
    more = [(FLOOR.go(1, x, y, z, why), why) for (x, y, z, why) in VOL_PATH_CLEAR]
    setup = subj_setup("Setup: god mode, a hop to Grimclaw and the premise that he stands, one hop to Volcor, the clear there and along his path, his flags and AI class read (W2)", VOL, VOL_G,
                       "Volcor at his spawn above the Ashenvale road", CLS_VOL, "npcFlags: 3.",
                       "at rest he is a gossip and quest giver (npc flags 3); otherwise (an earlier run's escort is not over: he is back 60 s after it) cannot judge",
                       pre_hop=(GRIM_G, GRIM, "Grimclaw at his spawn, 21 yd from the last point of Volcor's path (his 413 s respawn after an earlier force run)"), more_clear=more)

    acts = acc_open() + near_click(VOL, VOL_G, "the player's click on Volcor opens his gossip with the quests he gives (994 and 995)")
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += accept_press(QT_FORCE, c="the player presses Accept on 994 \"Escape Through Force\" (the module's accept hook starts the escort at it)")
    acts += [hold_to("trtAcc", 1.5)] + npc_info("f1", "VO1: at the accept + 1.5 s his flags")
    acts += acc_pressed("ap")
    chk = [P_ACC("ap"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="VO1: his npc flags go to 0 at the start (`ds:797-819`): `.npc info` at acc+1.5 says \"npcFlags: 0.\"; D5: rows: the same (the rows package)"),
           E("move %d " % VOL_E, "wire", after="acc", within=6, mn=1,
             quote="VO1: the accept starts the escort walking (the first point 2.5 s after the start, `esc:30`): his first wire move in acc .. acc+6; D5: rows: the same")]
    s_acc = Step("Accept", "One accepts 994 through Volcor's dialog: flags 0, he walks (VO1)", acts, chk, timeout=150)

    P1 = [mod_prem("npcFlags: 0.", "the accept started the escort")]
    acts = [esc_arm([VOL], "trtMv = nil " + ESC_REACH), until("trtke(true, 3, false) return GetTime() - (trtAcc or 0) >= 11", every=0.5, mx=40, c="the lead follows Volcor and defends him to acc+11")]
    # his points 1 and 2 are his spawn with waits of 1 s and 4 s (`script_waypoint` 3692): he leaves it at about acc+7.5 and is 4 yd out at acc+9.5
    # (i1-20261115-210252: the read at acc+6 found him on his spawn, wire "move 3692 walk to 4604.5 -5.2" 0.4 s after it)
    acts += moved_read("mv", VOL, 4608.44, -6.33, 3, "VO1: at about acc+11 his distance from his spawn (he leaves it at about acc+7.5, after the waits of his points 1 and 2)")
    acts += [lua("trtDie = {} trtDieN = 0 trtAoeAt = nil return 'ds w1 armed'", "the death counts start afresh"), mark("w1"), heard("1250", 90, mk="p6")]
    # two foes on him: the lead's blows on one leave the other on him, and two took his 494 hp in 14 s (i1-20261115-210252, "hp- 3692 0/494" at 21:06:29)
    acts += [until("trtke(true, 3, false) if trtMv == false then return true end return %s and %s" % (deaths_ge("Blackwood Shaman", 1), deaths_ge("Blackwood Ursa", 1)), every=0.5, mx=150, mk="w1d",
                   c="the lead assists him and fights the Shaman and the Ursa at reach (the swing only within 9.9 yd); FALLBACK `.aoedamage` 3 s into his fight; until both \"dies.\"")]
    acts += lread("w1r", "return 'ds w1 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings of wave 1")
    acts += say_read("t1", [("1237", 1, 40, "trtAcc"), ("1250", 8, 120, "trtAcc")], "VO2 / VO3: lines 1237 (point 2, about acc+3.5) and 1250 (point 6, about acc+14.5)")
    chk = P1 + [vol_moved()] + says_ok("t1", [
        ("1237", "VO2: point 2: he says -1001237 \"now or never I suppose\" (`ds:797-819`; a part of the text is matched), about acc+3.5: window acc+1 .. acc+40; D5"),
        ("1250", "VO3: point 6: he says -1001250 \"Here they come\" (`ds:831-837`; a part is matched), about acc+14.5: window acc+8 .. acc+120 (the fights hold the clock); D5")])
    chk += [E("Blackwood Shaman dies.", "combat", after="w1", before="w1re", mn=1,
              quote="VO3: point 5: a Blackwood Shaman 2171 and an Ursa 2170 appear and attack him (`ds:831-837`): \"Blackwood Shaman dies.\" in w1 .. the wave's record (w1re) (the lead's blows, the FALLBACK "
                    "`.aoedamage` 3 s into his fight, its count in the record); D5"),
            E("Blackwood Ursa dies.", "combat", after="w1", before="w1re", mn=1,
              quote="VO3: and \"Blackwood Ursa dies.\" in w1 .. the wave's record (w1re); D5")]
    s_w1 = Step("Wave1", "Point 5: a Blackwood Shaman and an Ursa attack him; his lines at points 2 and 6 (VO2, VO3)", acts, chk, timeout=330)

    acts = [lua("trtDie = {} trtDieN = 0 trtAoeAt = nil trtAoeN = 0 return 'ds w2 armed'", "the death counts start afresh"), mark("w2"),
            until("trtke(true, 3, true) if trtMv == false then return true end return (trtDie['Blackwood Ursa'] or 0) >= 1 or GetTime() - (trtSay['1250'] or GetTime()) >= 70", every=0.5, mx=180,
                  c="the lead follows and defends him without a swing until wave 2's first death or 70 s after line 1250 (point 11 is about acc+57); FALLBACK `.aoedamage` 3 s into his fight"),
            until("trtke(true, 3, false) if trtMv == false then return true end return %s and %s" % (deaths_ge("Blackwood Shaman", 1), deaths_ge("Blackwood Ursa", 3)), every=0.5, mx=200, mk="w2d",
                  c="the lead assists him and fights wave 2 at reach (the swing only within 9.9 yd); FALLBACK `.aoedamage` 3 s into his fight; until one \"Blackwood Shaman dies.\" and three \"Blackwood Ursa dies.\"")]
    acts += lread("w2r", "return 'ds w2 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings of wave 2")
    chk = P1 + [vol_moved(),
                E("Blackwood Shaman dies.", "combat", after="w2", before="w2re", mn=1,
                  quote="VO4: point 11: a Shaman and an Ursa (spots 2 / 3) and, by the commented fall-through, two more Ursa (spots 4 / 5) appear and attack him (`ds:838-845`): one \"Blackwood Shaman "
                        "dies.\" in w2 .. the wave's record (w2re) (the lead's blows, the FALLBACK `.aoedamage` 3 s into his fight, its count in the record); D5"),
                E("Blackwood Ursa dies.", "combat", after="w2", before="w2re", mn=3,
                  quote="VO4: and three \"Blackwood Ursa dies.\" in w2 .. the wave's record (w2re) (the fall-through's two and the spot's one: 4 summons in all); D5")]
    s_w2 = Step("Wave2", "Point 11: a Shaman and three Ursa attack him (VO4)", acts, chk, timeout=420)

    acts = [lua("trtDie = {} trtDieN = 0 trtAoeAt = nil trtAoeN = 0 return 'ds w3 armed'", "the death counts start afresh"), mark("w3"),
            until("trtke(true, 3, true) if trtMv == false then return true end return (trtDie['Blackwood Ursa'] or 0) >= 1 or GetTime() - (trtDie0 or GetTime()) >= 1", every=0.5, mx=100,
                  c="the lead follows and defends him without a swing until wave 3's first death (point 13 is about 31 s after point 11); FALLBACK `.aoedamage` 3 s into his fight"),
            until("trtke(true, 3, false) if trtMv == false then return true end return %s" % deaths_ge("Blackwood Ursa", 2), every=0.5, mx=200, mk="w3d",
                  c="the lead assists him and fights wave 3 at reach; FALLBACK `.aoedamage` 3 s into his fight; until two \"Blackwood Ursa dies.\"")]
    acts += lread("w3r", "return 'ds w3 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings of wave 3")
    chk = P1 + [vol_moved(),
                E("Blackwood Ursa dies.", "combat", after="w3", before="w3re", mn=2,
                  quote="VO4: point 13: two Ursa (spots 4 / 5 again, `ds:838-845`) appear and attack him: two \"Blackwood Ursa dies.\" in w3 .. the wave's record (w3re) (the lead's blows, the FALLBACK `.aoedamage` "
                        "3 s into his fight, its count in the record); D5")]
    s_w3 = Step("Wave3", "Point 13: two more Ursa attack him (VO4)", acts, chk, timeout=420)

    acts = [lua("trtAoeAt = nil return 'ds end armed'"), mark("en"), heard("1243", 180, mk="e", c="the lead follows and defends him until line 1243 (point 15: 994 complete, a 10 s wait, then 1243), at most 180 s"), w(1)]
    acts += status_reads("eq", Q_FORCE, "VO6: the quest as the server holds it at point 15 (COMPLETE)", n=3, gap=1.0)
    acts += [until("return GetTime() - (trtSay['1243'] or GetTime()) >= 14", every=1, mx=40, c="the lead stands by while Grimclaw runs in and the farewell is played (14 s after line 1243)")]
    acts += say_read("t4", [("1243", 90, 400, "trtAcc"), ("1241", 1, 25, "(trtSay['1243'] or 0)"), ("1244", 2, 30, "(trtSay['1243'] or 0)")],
                     "VO6: lines 1243 (about acc+124), the emote 1241 and 1244 (Grimclaw, after it)")
    acts += [w(8)]
    chk = P1 + [vol_moved(), Q_COMPLETE("eq", Q_FORCE, "VO6: point 15: 994 is complete for the group, he pauses (`ds:846-955`): `.quest status 994` \"[COMPLETE]\" after line 1243; D5 (rows: the same)")]
    chk += says_ok("t4", [("1243", "VO6: 3 s after point 15: he says -1001243 \"We made it, my friend\" (`ds:846-955`; a part of the text is matched), about acc+124: window acc+90 .. acc+400; D5"),
                          ("1241", "VO6: Grimclaw turns to him and runs to him: the text emote -1001241 \"roars in excitement as he rushes Volcor\" (a part is matched) in 1243+1 .. 1243+25; D5"),
                          ("1244", "VO6: then Volcor says -1001244 \"happy to see you too, Grim\" (a part is matched) in 1243+2 .. 1243+30; D5")])
    chk += [E("gone %d " % VOL_E, "wire", after="en", within=240, mn=1,
              quote="VO6: Volcor despawns after the farewell (`ds:913-944`, back in 60 s): wire `gone 3692` in en .. en+240; D5"),
            E("gone %d " % GRIM_E, "wire", after="en", within=240, mn=1,
              quote="VO6: and Grimclaw despawns (back in 413 s): wire `gone 3695` in en .. en+240; D5")]
    s_end = Step("End", "Point 15: 994 completes, the farewell with Grimclaw, both vanish (VO6)", acts, chk, timeout=420)

    steps = finish(setup, [s_acc, s_w1, s_w2, s_w3, s_end])
    add("ds-volcor-force", "Escape-Through-Force",
        "Darkshore: Escape Through Force -- Volcor's escort with three furbolg waves and the Grimclaw farewell (W2, VO1-VO4, VO6)",
        steps, 300, SETUP_WHY + "; the hop to Grimclaw first and the clear within 30 yd of Volcor", "clear",
        "the summons are the card's subjects; the Setup's `.aoedamage` clears the hostiles within 30 yd of Grimclaw's spawn, of Volcor's and of three GM hops along his points 7-11 "
        "(the static Blackwood camp there carries the waves' names, FALLBACK)",
        {}, [
            "Lead faction: One (Alliance): 994 is an Alliance quest (`RequiredRaces` 589), Volcor an Alliance NPC. Measures W2, VO1-VO4, VO6 (SHEET 5: Setup, Accept, Wave1, Wave2, Wave3, End; "
            "Volcor 3692 at guid 37096, Grimclaw 3695 at guid 37101). `[setup]`: `quests_rewarded = [993]`, `quests_absent = [994, 995]`; premise: Grimclaw stands at his spawn at the start (else "
            "VO6 cannot be judged: his 413 s respawn after an earlier run). The lead follows Volcor and defends him: the swing only within 9.9 yd, never with a foe still running in; with the assisted "
            "foe beyond 9.9 yd the lead follows the unit it attacks (the client follows no hostile unit); the "
            "FALLBACK `.aoedamage` is named where it stands and its count recorded; deaths are the combat log's \"X dies.\" lines per name (the waves: 1 Shaman + 1 Ursa, then 1 Shaman + 3 Ursa "
            "by the commented fall-through, then 2 Ursa). The lines are judged by the monster-say record in clock windows from the accept (the path's timeline: 2.35 yd/s, the first point 2.5 s "
            "in), wide for the fights. The walk reads his distance from his spawn at acc+11, after the waits of his points 1 and 2 at his spawn (a world where he has not moved ends every wait at once). KNOWN FAILS: none "
            "(VO1, D5: rows: the same, the rows package 20261118280000). ORDER on one world: ds-volcor-stealth first, then this card at least 7 min "
            "after any earlier force run (Grimclaw's 413 s respawn), then ds-terenthis. About 5 min. Not covered: VO5, VO7, VO9-VO12.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Kerlonian
# one tick of the lead on Kerlonian's way: he is defended when he fights (the lead's swing only within 9.9 yd), else the horn is used on every sleep
KE_DEF = ("if not trtDf and UnitName('target') ~= 'Kerlonian Evershade' then TargetByName('Kerlonian Evershade', true) end "
          "if trtDf or (UnitExists('target') and UnitAffectingCombat('target')) then trtke(true, 3, false) return false end return trtwake()")


def ke_legs(pts, why):
    """The legs of his way: after each leg the lead defends him or wakes him with the horn (a sleep heard since the last horn), at most 30 s a leg."""
    acts = []
    for i, (x, y) in enumerate(pts):
        acts.append(walk(x, y, "leg %d of %d, at most 55 yd (he follows at 7 yd/s and is never 100 yd behind), %s" % (i + 1, len(pts), why)))
        acts.append(until(KE_DEF, every=0.5, mx=60, c="the lead defends him (the swing only within 9.9 yd) or, when a sleep was heard, uses the horn on him: a player's use, at most 30 s"))
    return acts


def card_sleeper():
    setup = subj_setup("Setup: god mode, one hop to Kerlonian, the clear within 30 yd, a leftover horn removed, his flags and AI class read (W2)", KERL, KERL_G,
                       "Kerlonian Evershade at his spawn by the chest", CLS_KERL, "npcFlags: 2.",
                       "at rest he is a quest giver (npc flags 2); otherwise (an earlier run's escort is not over: he is back 60 s after it) cannot judge",
                       items=[rm_item(HORN, "a leftover Horn of the Dying Wind (the core's chest gives one only to a player without it)")])

    # the accept
    acts = acc_open() + near_click(KERL, KERL_G, "the player's click on Kerlonian opens his quest dialog (he gives 5321)")
    acts += accept_press(QT_SLEEP, c="the player presses Accept on 5321 \"The Sleeper Has Awakened\" (the module's accept hook starts the follower at it)")
    acts += [hold_to("trtAcc", 1.5)] + npc_info("f1", "KE1: at the accept + 1.5 s his flags and faction (faction 290, flags 0)")
    acts += acc_pressed("ap")
    acts += [hold_to("trtAcc", 5)] + say_read("sy", [("6540", -0.5, 3.5, "trtAcc")], "KE1: the monster-say record: line 6540 within acc .. acc+3.5")
    acts += [mark("fm"), walk(KERL_SEG1[1][0], KERL_SEG1[1][1], "the first leg of his way: 49 yd, he follows"), w(3)]
    acts += pick_unit(KERL) + lread("fw", "return trtunit('%s')" % esc(KERL), "a record, not judged: within 11 yd of the lead after the leg (a sleep that came on the way leaves him behind)")
    chk = [P_ACC("ap"),
           E("Faction: 290.", "chat", after="f1", before="f1e", mn=1,
             quote="KE1: the accept starts the follower at faction 290 (`ds:278-292`): `.npc info` at acc+1.5 says \"Faction: 290.\"; D1: rows: the same"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="KE1: his npc flags go to 0 at the start (`ds:278-292`): `.npc info` says \"npcFlags: 0.\"; D1"),
           E("ds say6540=ok", "lua", after="sy", before="sye", mn=1,
             quote="KE1: at the start he says -1006540 \"Liladris has been waiting\" (`ds:278-292`; a part of the text is matched) in acc-0.5 .. acc+3.5; D1"),
           E("move %d run" % KERL_E, "wire", after="fm", within=12, mn=1,
             quote="KE1: he follows: the server moves him after the lead (`fol` StartFollow) within 12 s of the lead's first leg: wire `move 11218 run`. "
                   "His first sleep comes 10-45 s after the start and may stop him on this leg (i1-20261116-111052: asleep 8 s after the accept, 25 yd behind), "
                   "so his place after the leg is a record; D1: rows: the same")]
    s_acc = Step("Accept", "One accepts 5321 through Kerlonian's dialog: line 6540, faction 290, flags 0, he follows (KE1)", acts, chk, timeout=180)

    # the horn from the chest: its loot is quest loot (`gameobject_loot_template` 13964: 13536 at -100), so the chest opens only for a player with 5321 incomplete
    # (the core's GameObject::ActivateToQuest); before the accept the click does nothing (w1-20261115-204819, i1-20261115-205924: "no service on gameobject 48510")
    acts = [walk(KERL_SEG1[0][0], KERL_SEG1[0][1], "back to his spawn, 49 yd: he follows (a sleep on the way is the Sleep step's: its counts are cumulative)"),
            walk(5000.0, 34.2, "the chest beside his spawn (5000.0, 34.2): the open step of the chest is a player's"), w(1)]
    # the click casts Opening 6478, 4.7 s: the loot window opens only at its end, and the bag is read after it. w2-20261115-221703: "start 6478 by player" at
    # 22:18:37.5, the loot read 2 s after the click ("ds loot=none" 22:18:39.5), the hit at 22:18:42.2; w1-20261115-222157 the same (22:23:42.8 / 22:23:47.8).
    # A loot row is taken by 1.12's shift-click auto-loot (the client's switch autoLootDefault), so it is on from before the click until the horn is in the bag
    acts += [lua("CloseLoot() SetCVar('autoLootDefault', '1') return 'autoloot on'", "the player's shift-click loot (each row is taken as the window opens)"),
             click_obj(CHEST_G, "the player's click on Kerlonian's Chest opens the loot (Opening, a 5 s cast)"), w(1.5),
             until("trtloot() return trtcount(%d) > 0" % HORN, every=1, mx=14, c="the player takes the horn from the open loot (every slot), at most 15 s after the click"),
             lua("CloseLoot() SetCVar('autoLootDefault', '0') return 'autoloot off'", "the window closed and the switch off again"), w(1)]
    acts += lread("hn", "return 'ds horn=' .. trtcount(%d)" % HORN, "KE3: the bag holds the horn")
    chk = [E("ds horn=1", "lua", after="hn", before="hne", mn=1,
             quote="KE3: Kerlonian's Chest 176634 holds the Horn of the Dying Wind 13536 as quest loot (loot 13964, chance -100): with 5321 incomplete the player's click opens it "
                   "and the bag holds one (the core's, equal on both)")]
    s_horn = Step("Horn", "One opens Kerlonian's Chest with 5321 taken and takes the Horn (KE3)", acts, chk, timeout=120)

    P1 = [mod_prem("Faction: 290.", "the accept started the follower")]

    # the sleep
    acts = [lua("trtHn = 0 trtWk = 0 return 'ds sleep armed'", "the horn count starts afresh"), mark("sl"),
            until("return trtslept() > 0", every=1, mx=100, mk="sld",
                  c="the lead stands still out of combat until a sleep emote is heard (the first timer 10-45 s after the accept; a world where he never sleeps ends the wait at the cap, 100 s)"),
            w(2)]
    acts += lread("sn", "return 'ds sleep emotes=' .. trtslept() .. ' says=' .. ((trtCnt['6813'] or 0) + (trtCnt['6543'] or 0) + (trtCnt['6544'] or 0) + (trtCnt['6545'] or 0))", "KE2: the sleep: the emotes (6811 / 6542 / 6541) and the says (6813 / 6543-6545) heard")
    acts += pick_unit(KERL) + [say(".list auras", "FALLBACK, a GM read: the auras of the selected Kerlonian (25148 while he sleeps)"), w(2), mark("aue")]
    acts += [mark("sw"), walk(SLEEP_AWAY[0][0], SLEEP_AWAY[0][1], "away from the sleeper: leg 1 of 2, north from the chest (he does not follow while asleep)"),
             walk(SLEEP_AWAY[1][0], SLEEP_AWAY[1][1], "away from the sleeper: leg 2 of 2, east: 35-70 yd from him, inside his 100 yd leash"), w(2), mark("swe")]
    acts += pick_unit(KERL) + unit_gps("sg", SLEEP_AWAY[1][0], SLEEP_AWAY[1][1], 400, "KE2: where he stands: 15 yd or more from the lead (he does not follow while asleep)", lo=15)
    chk = P1 + [E("ds sleep emotes=1 says=1", "lua", after="sn", before="sne", mn=1,
                  quote="KE2: at the first timer he falls asleep (`ds:140-145`, `ds:184-219`): one of the three emotes (6811 / 6542 / 6541) and one of the four says (6813 / 6543-6545) are heard once each, at the same moment; D1: rows: the same"),
                E("25148", "chat", after="sn", before="aue", mn=1,
                  quote="KE2: the sleep aura 25148 is on him (`ds:184-219`): `.list auras` with him selected names it; D1"),
                E("ds sg ok", "lua", after="sg", before="sge", mn=1,
                  quote="KE2: he stops following: after the lead's walk he still stands 15 yd or more from the lead's place (`fol` paused, `ds:184-219`); D1"),
                F("move %d " % KERL_E, "wire", after="sw", before="swe",
                  quote="KE2: and the server never moves him while the lead walks away from the sleeper (no wire `move 11218`); D1")]
    s_sleep = Step("Sleep", "He falls asleep out of combat: emote and say, the aura, he stops following (KE2)", acts, chk, timeout=300)

    # the horn: back to him, one use with him selected
    # the horn's spell 17536 reaches 5 yd and casts 4.5 s, and a move breaks the cast: a use at 9.9 yd with the follow still running never hit
    # (i1-20261116-111052: the use at 11:15:09.8 with the lead 8 yd off and moving, no cast on the wire, no wake), so the lead follows him to the
    # client's 3 yd stop, stands, and uses it once
    acts = [walk(SLEEP_AWAY[0][0], SLEEP_AWAY[0][1], "back to the sleeper: leg 1 of 2"), walk(CHEST_AT[0], CHEST_AT[1], "back to the sleeper: leg 2 of 2, the chest")]
    acts += pick_unit(KERL) + [lua("trtNc = 0 return 'ds wake armed'", "the follow's tick count starts afresh"),
                               until("return trtnear(5, '%s')" % esc(KERL), every=0.5, mx=80,
                                     c="the lead follows the sleeper until within 9.9 yd for five ticks (the client's follow stops at 3 yd, inside the horn's 5 yd), at most 40 s"),
                               lua("trtHornT = GetTime() trtHn = (trtHn or 0) + 1 return trtuse(%d)" % HORN, "KE3: the player uses the horn from the bag with Kerlonian selected, standing"),
                               mark("hu"), w(9)]
    acts += say_read("hr", [("6612", 3.5, 8.5, "trtHornT")], "KE3: line 6612 (the wake) within use+3.5 .. use+8.5")
    acts += pick_unit(KERL) + [walk(KERL_SEG1[1][0], KERL_SEG1[1][1], "away: leg 1 of 3, he follows"), walk(KERL_SEG1[2][0], KERL_SEG1[2][1], "away: leg 2 of 3"),
                               walk(KERL_SEG1[3][0], KERL_SEG1[3][1], "away: leg 3 of 3 (110 yd from the chest)"), w(3)]
    acts += pick_unit(KERL) + lread("fw2", "return trtunit('%s')" % esc(KERL), "KE3: he follows again: within 11 yd of the lead, who has walked 61 yd")
    chk = list(P1) + [E("ds say6612=ok", "lua", after="hr", before="hre", mn=1,
                         quote="KE3: the horn's hit wakes him (`ds:178-183`, `ds:221-229`): 25148 goes, the emote -1006612 \"wakes up\" (a part of the text is matched) in use+3.5 .. use+8.5 "
                               "(spell 17536: a 4.5 s cast); D1: rows: the same"),
                      E("ds unit=ok near", "lua", after="fw2", before="fw2e", mn=1,
                         quote="KE3: and he follows again: after the lead's 110 yd he stands within 11 yd (a sleeper would stay behind); D1")]
    s_horn2 = Step("Wake", "The horn wakes him: line 6612, he follows again (KE3)", acts, chk, timeout=240)

    # wave 1
    acts = [lua("trtDie = {} trtDieN = 0 trtAoeN = 0 trtEn = { '%s' } trtDf = nil trtDs = nil trtWk = 0 return 'ds w1 armed'" % esc(KERL), "the death counts start afresh"), mark("w1")]
    acts += ke_legs(KERL_SEG1[4:], "off every hostile camp by 25 yd (the Wake step ended at its first point)")
    acts += [until("return trtSay['6867'] ~= nil", every=1, mx=30, mk="p67", c="the lead stands at the trigger until line 6867 is heard, at most 30 s"),
             lua("trtAoeAt = nil return 'ds w1 fight'", "the fight starts"),
             until("trtfg(nil, 25, false) return %s and %s" % (deaths_ge("Blackwood Totemic", 2), deaths_ge("Blackwood Ursa", 1)), every=0.5, mx=480, mk="w1d",
                   c="the lead fights what attacks him: nearest enemy within 28 yd, the swing only within 9.9 yd, the FALLBACK `.aoedamage` 25 s into the fight (count recorded); until two Totemics and one Ursa have died")]
    acts += lread("w1r", "return 'ds w1 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' horns=' .. tostring(trtHn or 0)", "a record, not judged: the FALLBACK blows, the swings and the horns of the leg")
    acts += say_read("t1", [("6867", 20, 1500, "trtAcc")], "KE4: line 6867 in a clock window from the accept")
    chk = list(P1) + says_ok("t1", [("6867", "KE4: One in area 2077 with Kerlonian within 35 yd of trigger 2574532: he says -1006867 \"Be on the alert\" (`ds:323-335`; a part is matched): window acc+20 .. acc+1500; D1")])
    chk += [E("Blackwood Totemic dies.", "combat", after="w1", before="w1re", mn=2,
              quote="KE4: One summons two Blackwood Totemics 2169 and one Ursa 2170 at fixed spots and they attack One (`ds:323-335`): two \"Blackwood Totemic dies.\" in w1 .. the wave's record (w1re) (the lead's blows, the FALLBACK `.aoedamage` count in the record); D1"),
            E("Blackwood Ursa dies.", "combat", after="w1", before="w1re", mn=1, quote="KE4: and one \"Blackwood Ursa dies.\" in w1 .. the wave's record (w1re); D1")]
    s_w1 = Step("Wave1", "Trigger 2574532: line 6867, two Blackwood Totemics and an Ursa die (KE4)", acts, chk, timeout=900)

    # wave 2
    acts = [lua("trtDie = {} trtDieN = 0 trtAoeN = 0 trtDf = nil trtDs = nil trtWk = 0 return 'ds w2 armed'", "the death counts start afresh"), mark("w2")]
    acts += ke_legs(KERL_SEG2, "off every hostile camp by 25 yd")
    acts += [until("return trtSay['6868'] ~= nil", every=1, mx=30, mk="p68", c="the lead stands at the trigger until line 6868 is heard, at most 30 s"),
             until("trtfg(nil, 25, false) return %s and %s" % (deaths_ge("Dark Strand Excavator", 2), deaths_ge("Witchwing Slayer", 1)), every=0.5, mx=480, mk="w2d",
                   c="the lead fights what attacks him (the swing only within 9.9 yd, the FALLBACK `.aoedamage` 25 s into the fight, count recorded); until two Excavators and one Slayer have died")]
    acts += lread("w2r", "return 'ds w2 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' horns=' .. tostring(trtHn or 0)", "a record, not judged: the FALLBACK blows, the swings and the horns of the leg")
    acts += say_read("t2", [("6868", 20, 3000, "trtAcc")], "KE5: line 6868 in a clock window from the accept")
    chk = list(P1) + says_ok("t2", [("6868", "KE5: One in area 331 near trigger 2574531: he says -1006868 \"Too quiet\" (`ds:336-348`; a part is matched): window acc+20 .. acc+3000; D1")])
    chk += [E("Dark Strand Excavator dies.", "combat", after="w2", before="w2re", mn=2,
              quote="KE5: One summons two Dark Strand Excavators 3730 and one Witchwing Slayer 3278 and they attack One (`ds:336-348`): two \"Dark Strand Excavator dies.\" in w2 .. the wave's record (w2re) (the lead's blows, the FALLBACK `.aoedamage` count in the record); D1"),
            E("Witchwing Slayer dies.", "combat", after="w2", before="w2re", mn=1, quote="KE5: and one \"Witchwing Slayer dies.\" in w2 .. the wave's record (w2re); D1")]
    s_w2 = Step("Wave2", "Trigger 2574531: line 6868, two Dark Strand Excavators and a Witchwing Slayer die (KE5)", acts, chk, timeout=1200)

    # the end at Liladris
    acts = [lua("trtDf = nil trtDs = nil trtWk = 0 return 'ds end armed'"), mark("en")]
    acts += ke_legs(KERL_SEG3[1:], "off every hostile camp by 25 yd")
    acts += [until("return trtSay['6643'] ~= nil", every=1, mx=40, mk="p43", c="the lead stands within 25 yd of Liladris until line 6643 is heard, at most 40 s"), w(8)]
    acts += status_reads("eq", Q_SLEEP, "KE6: the quest as the server holds it at Liladris (COMPLETE)", n=3, gap=1.0)
    acts += lread("c43", "return 'ds n6643=' .. tostring(trtCnt['6643'] or 0)", "KE6: how often the end line was said")
    chk = list(P1) + [Q_COMPLETE("eq", Q_SLEEP, "KE6: within 25 yd of Liladris with no victim 5321 is complete for the group (`ds:155-176`): `.quest status 5321` \"[COMPLETE]\"; D1 (rows: the same)"),
                      E("ds n6643=1", "lua", after="c43", before="c43e", mn=1,
                        quote="KE6 / module defect 4 (the FIXED behaviour): he says -1006643 \"I can see Liladris from here\" once at the end, not once from the trigger end and again from the completion (`ds:155-176`, `ds:349-358`): the count of the line is 1. "
                              "On this way (Liladris first) today's C++ says it once too: the Liladris check sets `m_reached` and the area 413 trigger stays silent, so the clause does not tell the fix apart; D1"),
                      E("gone %d " % KERL_E, "wire", after="en", within=240, mn=1,
                        quote="KE6: his follow completes and he vanishes (`fol`, back at his spawn after 60 s): wire `gone 11218` in en .. en+240 (the clock of the walk is the lead's); D1")]
    s_end = Step("End", "At Liladris: 5321 completes, the end line once, he vanishes (KE6)", acts, chk, timeout=900)

    # the turn-in
    nc = near_click(LILA, LILA_G, "the player's click on Liladris opens his quest dialog (he takes 5321)")
    acts = pick_unit(LILA) + nc[:-2] + [
        say(".go creature %d" % LILA_G, "FALLBACK, positioning only: Liladris stands 3 yd up (z 16.2) on a ledge the straight walk cannot climb "
            "(blocked at 3308.9 132.1, about 5.6 yd off, past the 5.56 yd of the click); the hop puts One at her, the click and the dialog stay the player's"), w(1)] + nc[-2:]
    acts += turnin_press(QT_SLEEP, c="the player works the dialog of \"The Sleeper Has Awakened\" to the reward (the horn is in the bag)")
    acts += [w(2)] + status_reads("ts", Q_SLEEP, "KE11: the quest as the server holds it after the turn-in (rewarded)", n=2, gap=1.0)
    chk = list(P1) + [E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_SLEEP, "chat", after="ts", before="tse", mn=1,
             quote="KE11: Liladris takes 5321 with the horn in the bag (the same on both once complete): `.quest status 5321` \"Quest ID: 5321 - [COMPLETE] - Rewarded: Yes\"; D1 (rows: the same)")]
    s_turn = Step("Turn-in", "Liladris takes 5321: Rewarded (KE11)", acts, chk, timeout=180)

    steps = finish(setup, [s_acc, s_horn, s_sleep, s_horn2, s_w1, s_w2, s_end, s_turn])
    add("ds-sleeper", "The-Sleeper-Has-Awakened",
        "Darkshore: The Sleeper Has Awakened -- Kerlonian's escort: the horn, his follow, the sleep, two ambush waves, the end at Liladris and the turn-in (W2, KE1-KE6, KE11)",
        steps, 900, SETUP_WHY + "; the clear within 30 yd of his spawn and a leftover horn removed", "clear",
        "the walk legs keep 25 yd off every static camp; what attacks is fought as escort defence (the swing only within 9.9 yd, the FALLBACK `.aoedamage` count recorded)",
        {}, [
            "Lead faction: One (Alliance): 5321 is an Alliance quest (`RequiredRaces` 589), Kerlonian an Alliance NPC, Liladris his turn-in. Measures W2, KE1-KE6, KE11 (SHEET 5: Setup, Accept, Horn, Sleep, "
            "Wave1, Wave2, End, Turn-in; the step Wake is added to hold the horn's use of KE3 apart from the sleep; Kerlonian 11218 at guid 39059, Liladris 11219 at guid 34183). `[setup]`: "
            "`quests_absent = [5321]`; the Setup removes a leftover horn (`.additem 13536 -<the count held>`, FALLBACK, sent only when the bag holds one); the chest's horn is quest loot: it opens only with 5321 taken, so Horn follows Accept (the lead walks back 49 yd to it). Sleep waits at the chest for his first sleep (wherever it comes between his spawn and the first leg's end) and walks 35-70 yd away from him, inside the follower's 100 yd leash (beyond it the escort fails and he vanishes); Wake follows him to the client's 3 yd stop and uses the horn standing (spell 17536: 5 yd, a 4.5 s cast that a move breaks). His way is the A* legs of "
            "the plan (every leg at most 55 yd so he is never 100 yd behind, 25 yd off every static camp); after every leg the lead defends him or, when a sleep was heard since the last horn, wakes "
            "him with the horn (a player's use, 17536). The waves attack One: the fights are the lead's (nearest enemy within 28 yd, the swing only within 9.9 yd, the FALLBACK `.aoedamage` "
            "25 s into the fight, its count recorded); deaths are the combat log's \"X dies.\" lines per name. His lines are judged by the monster-say record in clock windows from the accept "
            "(the waves come after a walk of some minutes: wide, widened from the first C++ run, SHEET 7.1). KNOWN FAILS: none (KE1-KE6, KE11, D1: rows: the same, the rows package 20261118280000 with "
            "20261118280500, whose area-check timer loads). The waves are judged with the lead near Kerlonian (the rows' area 331 matches every sub-area of Ashenvale, so only a "
            "far grouped leader would differ: divergence 2 of the rows package, never this card's way). End judges the end line said once (the fixed behaviour of SHEET module defect 4, `ds:167`); "
            "the old C++ said it once on this way too: the double line needs the area 413 trigger first (Kerlonian within 35 yd of 2574530, 70 yd past Liladris), an end walk cut short and "
            "a later pass within 25 yd of Liladris, which no player's way of this card reaches. Sleep's aura clause "
            "(25148) reads the module's own cast: the old module set the sleep stand state before its non-triggered cast of 25148 and the core refused it "
            "(`SPELL_FAILED_NOT_STANDING`, w2-20261115-221703: \"Target unit has 0 auras\" 4 s after the sleep); the merged module casts it triggered after the stand state "
            "(item 15, `ds:226-227`), so the clause is expected green on the C++ worlds now. ORDER: independent of the other cards; the next run waits until he is back at his spawn (60 s after the end). About 15 min on a C++ world. "
            "Not covered: KE7-KE10, KE12, KE13.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Terenthis
def requote(qid, why):
    """FALLBACK, GM-set (SHEET 7.3): the quest leaves the log and the rewarded list, comes back and is complete: a second turn-in of the same quest."""
    return [SELF, w(0.5), say(".quest remove %d" % qid, "FALLBACK, %s: the quest leaves the log" % why), w(1), say(".quest add %d" % qid, "FALLBACK, %s: and comes back" % why), w(1),
            say(".quest complete %d" % qid, "FALLBACK, %s: complete again" % why), w(1), NO_TARGET, w(0.5)]


def reward_read(tag, qid, what):
    """The turn-in's own premise: `.quest status` says the quest was rewarded (a press on a panel that took no reward leaves it "Rewarded: No")."""
    acts = status_reads(tag, qid, "%s: the turn-in of %d was rewarded" % (what, qid), n=2, gap=0.9)
    chk = E("Rewarded: Yes", "chat", after=tag, before=tag + "e", mn=1, premise=True,
            quote="the %s turn-in of %d was rewarded (`.quest status %d` says \"Rewarded: Yes\"); otherwise the step's clauses read a turn-in that never "
                  "happened and cannot be judged" % (what, qid, qid))
    return acts, chk


def card_terenthis():
    post = status_reads("p1", Q_STEALTH, "the premise: 995 is complete in the log", n=2, gap=0.9) + status_reads("p2", Q_BIG, "the premise: 985 is complete in the log", n=2, gap=0.9)
    post_chk = [E("Quest ID: %d - [COMPLETE]" % Q_STEALTH, "chat", after="p1", before="p1e", mn=1, premise=True,
                  quote="the premise: 995 \"Escape Through Stealth\" is complete in the log (set by `.quest add` + `.quest complete`: the escort is measured by ds-volcor-stealth); otherwise the card cannot be judged"),
                E("Quest ID: %d - [COMPLETE]" % Q_BIG, "chat", after="p2", before="p2e", mn=1, premise=True,
                  quote="the premise: 985 \"How Big a Threat?\" is complete in the log (the kills are not the module's); otherwise the card cannot be judged")]
    setup = subj_setup("Setup: god mode, one hop to Terenthis, the clear, 995 and 985 added and completed as premises, his AI read (W2: he has no script of his own)", TER, TER_G,
                       "Terenthis at his spawn", None, None, "", items=[(".quest add %d" % Q_STEALTH, "FALLBACK, setup: 995 is added (the premise of the turn-in)"),
                                                                       (".quest complete %d" % Q_STEALTH, "FALLBACK, setup: and completed"),
                                                                       (".quest add %d" % Q_BIG, "FALLBACK, setup: 985 is added"),
                                                                       (".quest complete %d" % Q_BIG, "FALLBACK, setup: and completed")],
                       post_acts=post, post_chk=post_chk)

    # TE1
    acts = acc_open() + near_click(TER, TER_G, "the player's click on Terenthis opens his dialog (he takes 995)")
    acts += turnin_press(QT_STEALTH, mk="r", c="the player works the dialog of \"Escape Through Stealth\" to the reward")
    acts += [hold_to("trtR", 33)]
    acts += say_read("t1", [("1302", 5, 16, "trtR"), ("1305", 10, 22, "trtR"), ("1303", 16, 28, "trtR"), ("1304", 21, 33, "trtR")],
                     "TE1: lines 1302 (9 s), 1305 (14 s), 1303 (20 s) and 1304 (25 s) in clock windows from the turn-in")
    acts += lread("n1", "return 'ds n1305=' .. tostring(trtCnt['1305'] or 0)", "a record: Terenthis's 1305 so far")
    racts, rchk = reward_read("q1", Q_STEALTH, "first")
    acts += racts
    chk = [rchk, E("seen %d " % SEL_E, "wire", after="r", within=4, mn=1,
             quote="TE1: with no Selarin within 40 yd the hook summons Selarin 3694 at (6409.01, 381.60, 13.80) and she runs (`ds:1209-1219`): wire `seen 3694` within 4 s of the turn-in; D7: rows: the same")]
    chk += says_ok("t1", [("1302", "TE1: Selarin says -1001302 \"Raene sent me to find you\" (`ds:1209-1219`; a part is matched) about 9 s after the turn-in: window 5 .. 16 s; D7"),
                          ("1305", "TE1: Terenthis says -1001305 \"I'm afraid I cannot help you\" (a part is matched) about 14 s after it: window 10 .. 22 s; D7 (rows: the same)"),
                          ("1303", "TE1: Selarin says -1001303 \"I shall remain here for as long as I can\" (a part is matched) about 20 s after it: window 16 .. 28 s; D7"),
                          ("1304", "TE1: Selarin says -1001304 \"send a worthy few to help Ashenvale\" (a part is matched) about 25 s after it: window 21 .. 33 s; D7")])
    s_sel = Step("Selarin", "One turns in 995: Selarin appears and speaks, Terenthis answers (TE1)", acts, chk, timeout=240)

    # TE2
    acts = requote(Q_STEALTH, "the second turn-in (SHEET 7.3)")
    acts += [lua("trtB5 = trtCnt['1305'] or 0 trtR = nil return 'ds base 1305=' .. trtB5", "the count of line 1305 before the second turn-in")]
    acts += near_click(TER, TER_G, "the player's click on Terenthis opens his dialog again")
    acts += turnin_press(QT_STEALTH, mk="r2", c="the player works the dialog again to the reward")
    acts += [w(20)] + gps_probe("gp")
    acts += lread("n2", "return 'ds again1305=' .. ((trtCnt['1305'] or 0) - (trtB5 or 0))", "TE2: how often 1305 was said by the second turn-in")
    racts, rchk = reward_read("q2", Q_STEALTH, "second")
    acts += racts
    chk = [rchk, F("seen %d " % SEL_E, "wire", after="r2", within=20,
             quote="TE2: Selarin still stands within 40 yd, so the hook returns true and no new Selarin is summoned (`ds:1211-1212`): no wire `seen 3694` in r2 .. r2+20; D8: rows: the same (the "
                   "premise is the first card step)"),
           E("ds again1305=0", "lua", after="n2", before="n2e", mn=1,
             quote="TE2: and no end script runs: Terenthis says 1305 no second time (the count since the second turn-in is 0); D8: rows: the same")]
    s_again = Step("Again", "A second 995 turn-in while Selarin stands: no second Selarin, no second 1305 (TE2)", acts, chk, timeout=180)

    # TE3
    acts = [lua("trtG0 = nil return 'ds g armed'")]
    acts += near_click(TER, TER_G, "the player's click on Terenthis opens his dialog (he takes 985)")
    acts += turnin_press(QT_BIG, mk="r3", c="the player works the dialog of \"How Big a Threat?\" to the reward")
    acts += [lua("trtG0 = GetTime() return 'ds g0 set'"), hold_to("trtG0", 10)]
    acts += say_read("t3", [("1245", 0, 40, "trtG0")], "TE3: line 1245 within the first 40 s of the show")
    racts, rchk = reward_read("q3", Q_BIG, "first")
    acts += racts
    chk = [rchk, E("seen %d " % GRIM_E, "wire", after="r3", within=6, mn=1,
             quote="TE3: `qes` 985 summons Grimclaw 3695 at (6409.01, 381.60) for 41 s and he runs to Terenthis (`ds:1221-1226`): wire `seen 3695` within 6 s of the turn-in; equal on both modes")]
    chk += says_ok("t3", [("1245", "TE3: the dialogue starts: -1001245 \"What was that noise\" (a part is matched) within 40 s of the turn-in; equal on both modes")])
    s_grim = Step("Grimclaw", "One turns in 985: Grimclaw appears and the dialogue starts (TE3)", acts, chk, timeout=240)

    # TE4
    acts = requote(Q_BIG, "the second turn-in (SHEET 7.3)")
    acts += [lua("trtB45 = trtCnt['1245'] or 0 return 'ds base 1245=' .. trtB45", "the count of line 1245 before the second turn-in")]
    acts += near_click(TER, TER_G, "the player's click on Terenthis opens his dialog again")
    acts += turnin_press(QT_BIG, mk="r4", c="the player works the dialog again to the reward")
    acts += [w(10)] + gps_probe("gq")
    acts += lread("n4", "return 'ds again1245=' .. ((trtCnt['1245'] or 0) - (trtB45 or 0))", "TE4: how often 1245 was said by the second turn-in")
    racts, rchk = reward_read("q4", Q_BIG, "second")
    acts += racts
    chk = [rchk, F("seen %d " % GRIM_E, "wire", after="r4", within=20,
             quote="TE4: Grimclaw stands within 40 yd, so the hook blocks the second summon (`ds:1221-1226`): no second wire `seen 3695` in r4 .. r4+20; D9: rows: the same"),
           E("ds again1245=0", "lua", after="n4", before="n4e", mn=1,
             quote="TE4: and no second show runs: 1245 is not said again (the count since the second turn-in is 0); D9: rows: the same")]
    s_grim2 = Step("Grimclaw-again", "A second 985 turn-in within 41 s: no second Grimclaw, no second show (TE4)", acts, chk, timeout=180)

    # the end of the show (extra)
    acts = [until("return trtSay['1384'] ~= nil", every=1, mx=60, c="the lead stands by until the show's last line is heard, at most 60 s")]
    acts += say_read("t5", [("1384", 5, 70, "trtG0")], "TE3: line 1384 within 70 s of the first 985 turn-in")
    chk = says_ok("t5", [("1384", "TE3: the show ends: Grimclaw says -1001384 \"Grimclaw and his master Volcor could use your help\" (a part is matched) within 70 s of the turn-in; equal on both modes")])
    s_show = Step("Show-end", "The 985 show runs to its last line (TE3)", acts, chk, timeout=120)

    steps = finish(setup, [s_sel, s_again, s_grim, s_grim2, s_show])
    add("ds-terenthis", "Terenthis",
        "Darkshore: Terenthis -- the turn-ins of 995 and 985: Selarin and her three lines, Grimclaw and the show, and the two blocked repeats (W2, TE1-TE4)",
        steps, 300, SETUP_WHY + "; 995 and 985 added and completed as the premises", "clear",
        "nothing stands on the way: Terenthis's ground is a camp road; the Setup's `.aoedamage` clears the hostiles within 30 yd of him",
        {}, [
            "Lead faction: One (Alliance): 994 / 995 / 985 are Alliance quests, Terenthis an Alliance NPC. Measures W2, TE1-TE4 (SHEET 5: Setup, Selarin, Again, Grimclaw, Grimclaw-again; the step "
            "Show-end is added to read the show's last line 1384). `[setup]`: `quests_rewarded = [993, 984]`, `quests_absent = [994, 995, 985, 990]`; the premises are set by FALLBACK `.quest add` "
            "+ `.quest complete` of 995 and 985 (the escort is measured by ds-volcor-stealth, the kills of 985 are not this module's) and each is read back by `.quest status`. Terenthis has no "
            "script of his own: W2 reads only that the `.npc aiinfo` reply came (the world is the mode). The repeats (Again, Grimclaw-again) are FALLBACK `.quest remove` / `.quest add` / "
            "`.quest complete` and a second turn-in (SHEET 7.3: unverified whether the remove clears the rewarded list); they are judged by a forbid of the second `seen` and by the "
            "count of the repeated line since the second turn-in, with a `.gps` probe in each window. Lines are matched by a part of the text and a clock window from the turn-in. "
            "KNOWN FAILS: none (Selarin D7, Again D8, Grimclaw-again D9: rows: the same, the rows package 20261118280000); the steps Grimclaw and Show-end "
            "are equal on both. Module-defect 2 (the raw pointer of the one-second lambda) is fixed in the merged module (a guid, `ds:1227-1233`). ORDER: after ds-volcor-stealth and "
            "ds-volcor-force of the same run (Grimclaw's 413 s respawn is not used here: Terenthis's Grimclaw is a summon); the next run waits 2 min (Selarin 120 s, Grimclaw 41 s). About 3 min.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- the bear
def card_bear():
    acts = setup_open(LEAD, "", ".go creature %d" % BEAR_G, "the Rabid Thistle Bear nearest to Tharnariun (its spawn)", clear=True)
    acts += [say(".respawn", "FALLBACK, setup: the cleared bear comes back as a fresh 2164 (the clear killed it; a captured one is gone)"), w(4)]
    acts += pick_unit(BEAR) + lread("v0", "return trtunit('%s')" % esc(BEAR), "the bear: alive, within 11 yd of the lead (GM: it does not attack)")
    acts += npc_info("ni", "the bear's flags and faction before the trap") + aiinfo_read("ai", "the selected bear") + [NO_TARGET, mark("su")]
    chk = [unit_ok("v0", BEAR, "the Rabid Thistle Bear is there, fresh (a 2164)")]
    chk += aiinfo_checks("ai", CLS_BEAR, BEAR, ROWS_AI) + [FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to the bear nearest to Tharnariun, the clear and the respawn (a fresh 2164), its AI class read (W2)", acts, chk, control=True)

    # accept at Tharnariun
    acts = acc_open() + hop_to(".go creature %d" % THA_G, "the one hop to Tharnariun Treetender") + pick_unit(THA)
    acts += near_click(THA, THA_G, "the player's click on Tharnariun opens his quest dialog (he gives 2118)")
    acts += accept_press(QT_PLAGUE, c="the player presses Accept on 2118 \"Plagued Lands\"")
    acts += [w(1), lua("if trtcount(%d) == 0 then TargetUnit('player') SendChatMessage('.additem %d', 'SAY') return 'ds trap=fallback' end return 'ds trap=bag'" % (TRAP_ITEM, TRAP_ITEM),
                       "FALLBACK, GM-set: Tharnariun's Hope into the bag when the accept did not give it"), w(2)]
    acts += lread("tb", "return 'ds trapn=' .. trtcount(%d)" % TRAP_ITEM, "the bag holds the trap")
    acts += acc_pressed("ap")
    chk = [P_ACC("ap"), E("ds trapn=1", "lua", after="tb", before="tbe", mn=1, premise=True,
                          quote="the bag holds Tharnariun's Hope 7586 (the quest gives it, else the FALLBACK did); otherwise the trap cannot be placed and the card cannot be judged")]
    s_acc = Step("Accept", "One accepts 2118 at Tharnariun; the trap is in the bag", acts, chk, timeout=150)

    # BR4: the wild bear's Rabies. The C++ resets Rage_Timer to 5000 and counts it down only while the bear has a victim, then casts 3150 on the victim and sets
    # 60000 at CAST_OK (`ds:1004-1031`); the rows give 2164 the same cadence as EventAI. i1-20261115-192617: "attack start by 2164 on player" 19:29:35.453,
    # "start 3150 by 2164 at player" 19:29:40.414 (5.0 s), its hit 1 s later
    acts = [mark("rb0")] + hop_to(".go creature %d" % BEAR_G, "the one hop to the bear") + pick_unit(BEAR, mx=8)
    acts += [until("return trtnear(3, '%s')" % esc(BEAR), every=0.5, mx=40, mk="rb",
                   c="the lead walks up to the bear (FollowUnit, a player's; no blow: a level 60 swing kills it) until it stands within 9.9 yd for three ticks, at most 20 s"), w(1.5),
             lua("if UnitAffectingCombat('target') then return 'ds rb fb=none' end SendChatMessage('.damage 1', 'SAY') return 'ds rb fb=damage'",
                 "FALLBACK, GM-set: `.damage 1` on the selected bear when it has not aggroed on the lead (a fight is the subject: the timer runs only with a victim); recorded"), w(1),
             lua("trtRb = GetTime() return 'ds rb armed'", "the fight's clock for the hold"),
             until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end return GetTime() - trtRb >= 72" % (BEAR, BEAR), every=1, mx=90,
                   c="the lead stands in the bear's fight, no blow, for 72 s: the first Rabies at about 5 s and the second 60 s after it fall inside")]
    acts += lread("rr", "return 'ds rb combat=' .. tostring(UnitAffectingCombat('target') and true or false)", "a record, not judged: the bear still fights the lead")
    chk = [E("start 3150 by %d at player" % BEAR_E, "wire", after="rb0", anchor="attack start by %d on player" % BEAR_E, plus=4, within=3, mn=1,
             quote="BR4: in a fight the wild bear casts Rabies 3150 on its victim first 5 s in (`Rage_Timer` 5000 from `Reset`, counted only with a victim, `ds:1004-1031`): "
                   "wire `start 3150 by 2164 at player` 4-7 s after its `attack start by 2164 on player`; D10: rows: the same (the rows package's EventAI 216401 at the C++ cadence)"),
           E("start 3150 by %d at player" % BEAR_E, "wire", after="rb0", anchor="start 3150 by %d at player" % BEAR_E, plus=59, within=3, mn=1,
             quote="BR4: and again 60 s after the first cast (`Rage_Timer` 60000 at CAST_OK, `ds:1025-1031`): wire `start 3150 by 2164 at player` 59-62 s after the first one; D10: rows: the same")]
    s_rab = Step("Rabies", "The wild bear fights the lead: Rabies at 5 s and again 60 s later (BR4)", acts, chk, timeout=180)

    # BR1, BR2
    acts = hop_to(".go creature %d" % BEAR_G, "the one hop to the bear") + list(GM_OFF) + [w(2)] + pick_unit(BEAR, mx=8)
    acts += [until("return trtnear(3, '%s')" % esc(BEAR), every=0.5, mx=40, mk="cl",
                   c="the lead walks up to the bear (FollowUnit, a player's; no blow: a level 60 swing kills it) until it stands within 9.9 yd for three ticks: the bear aggroes on him "
                     "or he is at its side, at most 20 s"), w(1.5),
             lua("return 'ds bear combat=' .. tostring(UnitAffectingCombat('target') and true or false)", "a record, not judged: the bear has aggroed on the lead"), w(0.5)]
    acts += [mark("us"), lua("return trtuse(%d)" % TRAP_ITEM, "BR1: the player places Tharnariun's Hope at his feet with the bear beside him (9437: a spell-focus trap, the linked trap casts 9439 on a 2164 near it)"), w(3),
             lua("if UnitName('target') ~= '%s' then TargetByName('%s', true) end return 'ds bear sel=' .. tostring(UnitName('target'))" % (BEAR, BEAR),
                 "the bear stays selected (the step back goes away from the selection)"), w(0.5),
             A({"step_back": 6}, "the player steps 6 yd back from the bear once the 2 s cast has placed the trap (radius 2) where he stood: the bear, meleeing him from "
                                 "about 3 yd, chases him across it"), w(1),
             until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end return UnitName('target') == '%s'" % (CBEAR, CBEAR, CBEAR), every=1, mx=20, mk="tr",
                   c="the lead waits for the trap to take the bear: the unit named \"Captured Rabid Thistle Bear\" (BR2), at most 20 s"),
             lua("trtFb = UnitName('target') ~= '%s' if trtFb then TargetByName('%s', true) end return 'ds trapfb=' .. (trtFb and 'select' or 'none')" % (CBEAR, BEAR),
                 "FALLBACK, the selection first (a pick is a frame late): the bear when the trap did not take it in 20 s"), w(1),
             lua("if trtFb then SendChatMessage('.cast 9439 triggered', 'SAY') return 'ds trapfb=cast' end return 'ds trapfb=none'",
                 "FALLBACK, GM-set: `.cast 9439 triggered` on the selected bear, a tick after the pick (the dummy card's cast); recorded"), w(3)]
    acts += pick_unit(CBEAR, mx=8) + lread("bn", "return 'ds bearname=' .. tostring(UnitName('target'))", "BR2: the selected unit's name")
    acts += lread("bo", "return trtobj('%s')" % esc(QT_PLAGUE), "BR2: the quest log's objective")
    chk = [E("go+ 111148 ", "wire", after="us", within=20, mn=1,
             quote="BR1: the trap's spell 9437 puts the spell-focus object 111148 (and its linked trap 109515) at the lead's feet: wire `go+ 111148` (a game object's spawn) within 20 s "
                   "of the use; equal on both modes"),
           E("ds bearname=Captured Rabid Thistle Bear", "lua", after="bn", before="bne", mn=1,
             quote="BR2: 9439 on the bear: `UpdateEntry(11836)`, credit, evade, follow the caster (`ds:1041-1062`; rows: `qd6` 9420010): the unit's name is \"Captured Rabid Thistle Bear\" "
                   "(by the trap or by the FALLBACK cast, recorded); equal by `qd6` on both"),
           E("ds obj done=1 of 1", "lua", after="bo", before="boe", mn=1,
             quote="BR2: the quest credit: the quest log shows the objective done (1 of 1); equal by `qd6`")]
    s_trap = Step("Trap", "One places the trap and the bear walks into it: object 111148, the captured bear, the quest credit (BR1, BR2)", acts, chk, timeout=240)

    # lead
    acts = [mark("ld")]
    for i, (x, y) in enumerate(BEAR_LEGS):
        acts.append(walk(x, y, "leg %d of %d toward Tharnariun over clear ground, at most 50 yd" % (i + 1, len(BEAR_LEGS))))
        acts.append(until("return trtbear()", every=0.5, mx=60, c="the lead waits for the captured bear to be within 28 yd (the client's range 4), at most 30 s: it follows the caster"))
    acts += [until("return trtbearnear()", every=0.5, mx=40, mk="nb", c="the lead stands by Tharnariun until the bear is within 9.9 yd of him (the show needs the bear within 10 yd of the player), at most 20 s")]
    acts += lread("nr", "TargetByName('%s', true) local d = UnitExists('target') and CheckInteractDistance('target', 3) return 'ds bear near=' .. tostring(d and true or false)" % CBEAR, "BR5: the bear is within 9.9 yd of the lead")
    acts += pick_unit(THA) + lread("th", "return trtunit('%s')" % esc(THA), "BR5: the lead stands by Tharnariun after the walk")
    chk = [E("ds bear near=true", "lua", after="nr", before="nre", mn=1, premise=True,
             quote="the captured bear followed the lead to Tharnariun and stands within 9.9 yd (BR5 needs it within 10 yd of the player); otherwise it was lost on the way (180 s) and the turn-in cannot be judged"),
           unit_ok("th", THA, "the walk's end: Tharnariun")]
    s_lead = Step("Lead", "One walks to Tharnariun with the captured bear following", acts, chk, timeout=420)

    # BR5
    acts = pick_unit(THA) + near_click(THA, THA_G, "the player's click on Tharnariun opens his dialog (he takes 2118)")
    acts += turnin_press(QT_PLAGUE, mk="r", c="the player works the dialog of \"Plagued Lands\" to the reward")
    acts += [hold_to("trtR", 8)]
    acts += say_read("t1", [("5937", -1, 6, "trtR")], "BR5: line 5937 within turn-in .. turn-in+6")
    chk = [E("ds say5937=ok", "lua", after="t1", before="t1e", mn=1,
             quote="BR5: Tharnariun says -1005937 \"Be cleansed!\" and the captured bear casts 9457 on itself (`ds:1097-1150`): the line within 6 s of the turn-in; D11: rows: the same"),
           E("spell 9457 by %d " % CBEAR_E, "wire", any_=["spell 9457 by %d " % CBEAR_E, "spell 9457 by %d " % BEAR_E], after="r", within=10, mn=1,
             quote="BR5: the bear casts 9457 \"Tharnariun's Heal\" on itself: wire `spell 9457 by 11836` (or 2164) within 10 s of the turn-in (the server's spell packet; "
                   "w2-20261115-221700 had the wire's \"spell 9457 by 11836 hit on 11836\" at 22:20:16.8 and its combat log no line after 22:18:43); D11"),
           E("gone %d " % CBEAR_E, "wire", any_=["gone %d " % CBEAR_E, "gone %d " % BEAR_E], after="r", within=10, mn=1,
             quote="BR5: 3.5 s after the heal the bear vanishes: wire `gone 11836` (or 2164) within 10 s of the turn-in; D11: rows: the same")]
    s_turn = Step("Turn-in", "Tharnariun takes 2118: line 5937, the heal, the bear vanishes (BR5)", acts, chk, timeout=240)

    steps = finish(setup, [s_acc, s_rab, s_trap, s_lead, s_turn])
    add("ds-bear", "Plagued-Lands",
        "Darkshore: Plagued Lands -- the trap, the captured Rabid Thistle Bear, the walk to Tharnariun and the heal (W2, BR1, BR2, BR5)",
        steps, 240, SETUP_WHY + "; the clear and the respawn of the bear nearest to Tharnariun", "clear",
        "the bear's ground is open: the Setup's `.aoedamage` clears the hostiles within 30 yd of it; the walk to Tharnariun keeps to the road legs",
        {}, [
            "Lead faction: One (Alliance): 2118 is an Alliance quest, Tharnariun an Alliance NPC. Measures W2, BR1, BR2, BR5 (SHEET 5: Setup, Trap, Lead, Turn-in; the step Accept is added to take the "
            "quest and read that the trap is in the bag). `[setup]`: `quests_absent = [2118]`. Setup: the hop to the Rabid Thistle Bear nearest to Tharnariun (guid 37275), the clear, `.respawn` so "
            "it is a fresh 2164, W2 on it (`npc_rabid_thistle_bearAI` on C++; the AI is a premise, god mode and GM stay on to the end of the Setup). Trap: the hop to the bear, GM off, the "
            "lead walks up to the bear (it aggroes or he stands at its side; no blow) and places the trap (7586) at his feet with the bear beside him, then steps 6 yd back so the bear "
            "chasing him crosses the trap (a bear meleeing from 3 yd stands outside its radius 2); FALLBACK `.cast 9439 triggered` after 20 s, the bear selected a tick before the cast, recorded (`ds trapfb=cast`). The walk to Tharnariun is A* legs over the server's floor clear of objects at body height (the bear is 403 yd from him: the "
            "lead waits at every leg for the bear within 28 yd, and at the end within 9.9 yd; a premise reads Tharnariun within 11 yd of the lead). The bear lives 180 s as a captured one; if it is lost the turn-in is cannot-judge. KNOWN FAILS: "
            "none (D11: rows: the same, the rows package 20261118280000 writes the turn-in's start script). Rabies: the hop to the bear, the lead stands at its side until it aggroes "
            "(FALLBACK `.damage 1` after 20 s, recorded), then holds the fight 72 s; BR4 judged on both modes: `start 3150 by 2164` 4-7 s after the aggro and again 59-62 s after the first "
            "(`darkshore.cpp:1004-1031`, Rage_Timer 5000 in Reset, 60000 after CAST_OK; i1-20261115-192617 aggro 19:29:35.453, cast 19:29:40.414). The raw pointers of the show (module "
            "defect 1) are fixed in the merged module (guids, `ds:1096-1160`). ORDER: independent of the other cards. About 5 min. Not covered: BR3, BR6-BR8.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Murkdeep
def card_murkdeep():
    acts = setup_open(LEAD, "", ".go object %d" % POSTER_G, "the WANTED poster", clear=False)
    acts += list(GM_OFF) + [w(2), click_obj(POSTER_G, "the player's click on the WANTED: Murkdeep! poster opens the quest dialog")]
    acts += accept_press(QT_MURK, mk="pa", c="the player presses Accept on 4740 \"WANTED: Murkdeep!\" at the poster (GM: the click is the same)")
    acts += lread("qa", "return trtq('%s')" % esc(QT_MURK), "the quest log holds 4740 open")
    acts += [say(".gm on", "FALLBACK, setup: GM again for the hops and the clear"), w(1), say(GO_BONFIRE, "FALLBACK, setup: the one hop to the bonfire of the murloc camp (all eight statics stand within 18 yd of it)"), w(8), mark("cl"),
             say(".aoedamage 20000 30", "FALLBACK, setup: the clear of the eight statics, each a Greymist Warrior 2205 or a Greymist Hunter 2206 (they would aggro, and waves 2 and 3 are counted "
                                       "by those names): the count is recorded"), w(2),
             lua("trtAoeN = 1 return 'ds setup aoe=1'", "a record, not judged: the Setup's `.aoedamage` count"), w(1), mark("cle"),
             say(GO_EAST, "FALLBACK, setup: the hop to the spot east of the camp, 26 yd from the trigger"), w(6)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("ds q=open", "lua", after="qa", before="qae", mn=1, premise=True, quote="4740 is in the log and open (the poster's accept); otherwise the card cannot be judged"),
           E("Greymist Warrior dies.", "combat", any_=["Greymist Warrior dies.", "Greymist Hunter dies."], after="cl", before="cle", mn=8, premise=True,
             quote="the eight statics around the bonfire are dead before the trigger (waves 2 and 3 are counted by the names): each spawn is a Greymist Warrior 2205 or a Greymist "
                   "Hunter 2206, picked at the spawn (`id` / `id2`), so eight \"Greymist Warrior dies.\" or \"Greymist Hunter dies.\" lines in the clear; otherwise cannot judge"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the poster and 4740, the hop to the camp and the clear of the eight statics, the hop east of it, GM off", acts, chk, control=True)

    # trigger
    acts = [lua("trtDie = {} trtDieN = 0 trtAoeN = 0 trtDf = nil trtDs = nil trtNoWave = nil return 'ds trigger armed'", "the death counts start afresh"), mark("tg"),
            walk(MURK_IN[0], MURK_IN[1], "the player walks into the area trigger 1966 (radius 11 at the bonfire): 26 yd from the east")]
    acts += [w(6)]
    chk = [E("seen 2202", "wire", after="tg", within=14, mn=3,
             quote="MU1 / MU3: One enters the trigger with 4740 open and no Murkdeep near: One summons Murkdeep (invisible) and, 1 s on, wave 1: three Greymist Coastrunners 2202 (`ds:1508-1537`, `ds:1321-1330`, "
                   "`ds:1349-1362`): three wire `seen 2202` in tg .. tg+14; D13: rows: the same")]
    s_trig = Step("Trigger", "One walks into the trigger at the bonfire: three Greymist Coastrunners appear (MU1, MU3)", acts, chk, timeout=120)
    P_TRIG = E("seen 2202", "wire", after="tg", within=14, mn=3, premise=True,
               quote="the trigger summoned wave 1 (three wire `seen 2202` in the step Trigger); otherwise (no trigger script ran) nothing is summoned and the step cannot be judged")

    # again
    acts = [mark("ag"), lua("trtAg = GetTime() return 'ds again'", "the clock of the step"),
            walk(5005.0, 547.0, "MU8: One leaves the trigger, 15 yd east"), walk(MURK_IN[0], MURK_IN[1], "and enters it again during wave 1"),
            hold_to("trtAg", 12), mark("age")]
    acts += pick_unit("Greymist Coastrunner", mx=8) + [
        lua("trtNoWave = UnitName('target') ~= 'Greymist Coastrunner' return 'ds wave1=' .. (trtNoWave and 'none' or 'seen')",
            "a record, not judged: a Coastrunner can be selected (none on a world with no trigger script: the fight waits of the later steps end at once)"), w(0.5)]
    chk = [P_TRIG,
           F("seen 2202", "wire", after="ag", before="age",
             quote="MU8: a living Murkdeep (even invisible) within visibility blocks the trigger (`ds:1508-1537`): no further wire `seen 2202` from ag to the end of the hold (ag+12, the walk out and "
                   "back in and 6 s or more inside the trigger; the three of wave 1 came before the mark); D13")]
    s_again = Step("Again", "One leaves the trigger and enters it again during wave 1: no second set (MU8)", acts, chk, timeout=90)

    # wave 1
    acts = [mark("w1"), until("trtfg(nil, 20, false) return trtNoWave or %s" % deaths_ge("Greymist Coastrunner", 3), every=0.5, mx=240, mk="w1d",
                  c="the lead fights what attacks him (nearest enemy within 28 yd, the swing only within 9.9 yd, the FALLBACK `.aoedamage` 20 s into the fight, count recorded) until three Coastrunners have died")]
    acts += lread("w1r", "return 'ds w1 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings of wave 1")
    chk = [P_TRIG, E("Greymist Coastrunner dies.", "combat", after="w1", before="w1re", mn=3,
             quote="MU3: the three Greymist Coastrunners attack One and die (the lead's blows, the FALLBACK `.aoedamage` 20 s into the fight, the count in the record): three \"Greymist Coastrunner dies.\" in w1 .. the wave's record (w1re); D13")]
    s_w1 = Step("Wave1", "Wave 1: three Greymist Coastrunners die (MU3)", acts, chk, timeout=300)

    # wave 2
    acts = [until("trtfg(nil, 20, false) return trtNoWave or %s" % deaths_ge("Greymist Warrior", 2), every=0.5, mx=240, mk="w2d",
                  c="the lead fights wave 2 (nearest enemy, the swing only within 9.9 yd, the FALLBACK `.aoedamage` 20 s into the fight, count recorded) until two Greymist Warriors have died")]
    acts += lread("w2r", "return 'ds w2 aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings so far")
    acts += lread("wr", "return 'ds warriors=' .. tostring(trtDie['Greymist Warrior'] or 0)", "MU4: the \"Greymist Warrior dies.\" lines counted since the trigger (the eight statics died in the Setup, before the count began)")
    chk = [P_TRIG, E("ds warriors=2", "lua", after="wr", before="wre", mn=1,
             quote="MU4: 30 s after the trigger wave 2: two Greymist Warriors 2205 at spots 0 and 1 (`ds:1381-1410`); the statics were killed in the Setup: exactly two \"Greymist Warrior dies.\" lines since the trigger (the combat log's lines, counted from the trigger on); D13")]
    s_w2 = Step("Wave2", "Wave 2: two Greymist Warriors die (MU4)", acts, chk, timeout=300)

    # wave 3
    acts = [mark("w3"), until("trtfg(nil, 20, false) return trtNoWave or %s" % deaths_ge("Greymist Hunter", 1), every=0.5, mx=240, mk="w3d",
                              c="the lead fights wave 3 (nearest enemy, the swing only within 9.9 yd, the FALLBACK `.aoedamage` 20 s into the fight, count recorded) until the Greymist Hunter has died")]
    acts += pick_unit("Murkdeep", mx=16) + lread("mv", "return trtunit('Murkdeep')", "MU5: Murkdeep can be selected by name (a player cannot select him while he is invisible)")
    acts += aiinfo_read("ai", "the selected Murkdeep")
    chk = [P_TRIG,
           E("ds unit=ok", "lua", any_=["ds unit=ok", "ds unit=dead"], after="mv", before="mve", mn=1,
             quote="MU5: 30 s after wave 2 (the trigger + 61 s) wave 3: Murkdeep becomes visible (`IMMUNE_TO_NPC` off) with a Greymist Hunter 2206 at spot 1 (`ds:1381-1410`): after the "
                   "Hunter's death the player selects him by name (alive, or dead by the fight's blows: a pick that only a visible unit allows); the wire `seen 10323` is in the log for the time; D13"),
           E("Greymist Hunter dies.", "combat", after="w3", before="mve", mn=1, quote="MU5: the Greymist Hunter dies: \"Greymist Hunter dies.\" in w3 .. the pick's read (mve); D13"),
           E("Murkdeep hits you", "combat", any_=["Murkdeep hits you", "Murkdeep crits you", "Murkdeep misses you"], after="w3", before="aie", mn=1,
             quote="MU5: Murkdeep attacks One: a blow of his in the combat log (\"Murkdeep hits / crits / misses you\"); D13")]
    chk += aiinfo_checks("ai", CLS_MURK, "Murkdeep", ROWS_AI)
    s_w3 = Step("Wave3", "Wave 3: Murkdeep becomes visible, a Greymist Hunter dies, Murkdeep attacks One (MU5; MU6 recorded by the wire log)", acts, chk, timeout=300)

    # kill
    acts = [mark("k0"), until("trtfg(nil, 25, false) return trtNoWave or %s" % deaths_ge("Murkdeep", 1), every=0.5, mx=360, mk="kd",
                  c="the lead fights Murkdeep (nearest enemy, the swing only within 9.9 yd, the FALLBACK `.aoedamage` 25 s into the fight, count recorded) until he has died"), w(2)]
    acts += lread("kr", "return 'ds k aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0)", "a record, not judged: the FALLBACK blows and the swings so far")
    acts += status_reads("eq", Q_MURK, "MU7: the quest as the server holds it after the kill (COMPLETE)", n=3, gap=1.0)
    acts += lread("md", "return 'ds murkdeep dies=' .. tostring(trtDie['Murkdeep'] or 0)", "MU7: the \"Murkdeep dies.\" lines counted since the trigger")
    chk = [P_TRIG,
           E("ds unit=ok", "lua", any_=["ds unit=ok", "ds unit=dead"], after="mv", before="mve", mn=1, premise=True,
             quote="Murkdeep was selectable (visible) in the step Wave3: wave 3 came; otherwise (no event, or an early death of the invisible one) the kill is not his fight and cannot be judged"),
           E("ds murkdeep dies=1", "lua", after="md", before="mde", mn=1,
             quote="MU7: Murkdeep dies (the lead's blows, the FALLBACK `.aoedamage` 25 s into the fight, the count in the record): one \"Murkdeep dies.\" line in the combat log since the trigger; D13"),
           Q_COMPLETE("eq", Q_MURK, "MU7: his death is the objective 10323 x1: `.quest status 4740` \"[COMPLETE]\"; D13")]
    s_kill = Step("Kill", "One kills Murkdeep: 4740 is complete (MU7)", acts, chk, timeout=480)

    steps = finish(setup, [s_trig, s_again, s_w1, s_w2, s_w3, s_kill])
    add("ds-murkdeep", "WANTED-Murkdeep",
        "Darkshore: WANTED: Murkdeep! -- the trigger at the murloc camp, three waves, Murkdeep and the quest (W2, MU1, MU3-MU8)",
        steps, 300, SETUP_WHY + "; the poster's accept, the hop to the camp and the clear of the eight statics", "clear",
        "the eight statics (each a Greymist Warrior or a Greymist Hunter, picked at the spawn) aggro on sight and would take the names of waves 2 and 3: the Setup clears them within 18 yd of the bonfire (a recorded `.aoedamage`)",
        {}, [
            "Lead faction: One (Alliance): 4740 is an Alliance quest (the poster 175320 on the camp), Murkdeep an Alliance bounty. Measures W2, MU1, MU3-MU8 (SHEET 5: Setup, Accept, Trigger, "
            "Wave1, Again, Wave2, Wave3, Kill; the poster's accept is part of the Setup and the step Again comes before Wave1 here: it is walked while wave 1 stands, and wave 1's fight follows). "
            "`[setup]`: `quests_absent = [4740]`. The trigger is area 1966 (radius 11 at the bonfire (4988.28, 547.69)): the lead is a player, GM off, walking in from 26 yd east. The deaths per name are "
            "the combat log's lines; the FALLBACK `.aoedamage` is named where it stands and its count recorded; wave 2 counts from the mark tg+25. KNOWN FAILS: none (MU1-MU8, D13: rows: the same, the rows package "
            "20261118280000); a world where the trigger summons nothing leaves every later step cannot-judge by the premise of the three `seen 2202` in the step Trigger. "
            "No clause forbids Murkdeep's visibility in his first update: the rows summon him visible and hide him in the same update (divergence 5 of the rows package, a core "
            "request), and the module's flash of a wave despawned in its own update is fixed (item 16, `ds:1449-1452`) but a one-run clause has no window for it. Kill also needs Murkdeep seen in Wave3 (premise). MU6 (his first Sunder Armor 11971 and Net 6533, SHEET module defect 5) is recorded, not judged: "
            "the wire log's first `spell 11971 by 10323` and `spell 6533 by 10323` against `seen 10323`; he comes from his summon spot about 50 yd north, so the fixed 0-5 s Sunder timer runs out "
            "on the way and only the Net's first time can differ, and that only by chance (0-20 s): no one-run clause tells the fixed module from the old one. Defect 5 is fixed in the merged module (`ds:1312-1313`). ORDER: with no other player at the camp (a living Murkdeep blocks the trigger; his 30 min summon is "
            "gone at the end); the poster's quest is not removed afterwards. About 4 min. Not covered: MU2, MU9-MU11.",
        ])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Darkshore/ds_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Darkshore/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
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
    L.append('family = "ds"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Darkshore"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-darkshore/",')
    L.append("]")
    L.append('dungeon = "Darkshore"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-darkshore/", "trt:crates/trt/"] + ROWS_UPDATES:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-darkshore"')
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


def add(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party))


def main():
    card_beached()
    card_volcor_stealth()
    card_thresh()
    card_therylune_lost()
    card_therylune()
    card_sleeper()
    card_remtravel()
    card_volcor_force()
    card_terenthis()
    card_bear()
    card_murkdeep()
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
