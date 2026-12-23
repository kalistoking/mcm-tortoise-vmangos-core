import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Ungoro-Crater/ug_cards.py"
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







# ==== Un'Goro Crater pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "ug_floor.tsv"), "test-cases/Ungoro-Crater/ug_cards.py", check=CHECK_ONLY)

TXT = {  # the monster-say / emote record: pattern (plain find; a leading = is an exact match) per text (the module's script_texts, benilla's client text unverified)
    "am1": "A-Me good. Good, A-Me", "am2": "Good... good, A-Me", "am3": "A-Me home!",
    "ag1": "no hurt A-Me", "ag2": "try hurt A-Me", "ag3": "bad!",
    "s1": "not sure how far I", "s2": "faint again",
    "f1": "The heat... I can", "f2": "you could carry me", "f3": "Uuuuuuggggghhhhh", "f4": "not feeling so well",
    "w1": "Where... Where am I", "w2": "feeling a little better", "w3": "Yes, I must go on", "w4": "Quite soaked",
    "e1": "Spraggle! I didn", "e2": "Ringo! You", "e3": "feeling faint", "e4": "collapses onto the ground", "e5": "stands up after a short pause",
    "e6": "=Ugh.", "e7": "Wake up!", "e8": "fades away after a long pause",
}

def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\\'")) for k, v in TXT.items()) + " } "


AOE = ".aoedamage 20000 30"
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
    "trtSay = {} trtCnt = {} trtDie = {} trtDieN = 0 return 'ug watch' end "
    "function trtyes(k) return 'ug said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') end "
    # the first hearings of the lines in the order given: ok, or the first that is missing or came before its predecessor
    "function trtorder(l) local p = 0 for _, k in ipairs(l) do local t = trtSay[k] if not t then return 'ug order=missing ' .. k end "
    "if t < p then return 'ug order=off ' .. k end p = t end return 'ug order=ok' end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'ug q=complete' elseif d == -1 then return 'ug q=failed' end return 'ug q=open' end end return 'ug q=absent' end "
    # the objectives of the quest by its title: 'ug obj done=<n> of <m>' and the objective texts (a record, tolerant substrings are judged)
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local n = GetNumQuestLeaderBoards() local d = 0 local s = '' for j = 1, n do local tx, ty, dn = GetQuestLogLeaderBoard(j) if dn then d = d + 1 end "
    "s = s .. ' [' .. tostring(tx) .. ']' end return 'ug obj done=' .. d .. ' of ' .. n .. s end end return 'ug obj none' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'ug unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'ug unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'ug unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'ug dlg=' .. tostring(t) end "
    "function trtaccept(t) if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumAvailableQuests() do "
    "if string.find(tostring(GetAvailableTitle(i)), t, 1, true) then SelectAvailableQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipAvailableQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    # the turn-in presses only a panel whose title is its own quest (a stale panel of another quest is closed, never answered)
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
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'ug use=' .. id end end end return 'ug use=none' end "
    # an open gossip frame: the options and the page text (its first 200 and last 200 characters), benilla's frames, unverified
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'ug ' .. tag .. ' closed' end "
    "local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return 'ug ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' ... ' .. string.sub(t, -200) end "
    # the follow tick: the unit by name selected, followed; true within `r` yd by the client's own range (2 = 11.1, 3 = 9.9 yd)
    "function trtfd(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    # the click's reach: the client's service range is 5.56 yd, closer than any CheckInteractDistance range, so One follows on for `n` ticks inside 9.9 yd
    "function trtnear(n, nm) if trtfd(nm, 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    # one tick of a fight: a living enemy within 28 yd (by the full names when `nm` is a list) selected, the swing started only within 9.9 yd and again while no
    # blow of One's has been read for 4 s, at most once in 2.5 s; the lab's FALLBACK blow (`.aoedamage 20000 30`, One's valid targets only: the
    # escort and the followers are friendly) `aoe` seconds into the fight, at most once in 5 s, counted in trtAoeN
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
    # combat and near, the FALLBACK blow (`.aoedamage 20000 30`) `aoe` seconds into its fight (not at all with aoe nil), at most once in `aoe` s, counted
    # in trtAoeN; true when it is dead
    "function trtgd(n, aoe) if UnitName('target') ~= n then TargetByName(n, true) return false end if UnitHealth('target') <= 0 then return true end "
    "if not CheckInteractDistance('target', 2) then FollowUnit('target') return false end "
    "if UnitAffectingCombat('target') then FollowUnit('target') if not trtGd0 then trtGd0 = GetTime() end "
    "if aoe and GetTime() - trtGd0 >= aoe and GetTime() - (trtAoe or 0) >= aoe then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end return false end trtGd0 = nil return false end "
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 return 'ug helpers'")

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
            lua("if not (trtGX and trtGY and trtGZ) then return 'ug %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'ug %s ok ' .. t end return 'ug %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("ug %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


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
        out = [E(cls[0], "chat", after=tag, before=tag + "e", mn=1,
                 quote="DC1: %s answers `.npc aiinfo` with %s, the module's AI (`CreatureAISelector.cpp:44-46`); the react state is not in the reply, so the class is the proof "
                       "(%s until R1)" % (who, cls[0], row_note))]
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
            lua("if not (trtGX and trtGY) then trtD = nil return 'ug %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'ug %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), "the distance to the walk's end"), w(1),
            lua("if not trtD or trtD > %d then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "return 'ug %s=fallback' end return 'ug %s=walked'" % (near, fb, tag, tag), "FALLBACK: %s" % why), w(4)]


def legs(*legs_):
    """A walk by straight legs, each (point, why) (a walk_to is one straight line; the runner stops it at a wall)."""
    return [A({"walk_to": list(pt)}, why) for pt, why in legs_]


ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_AME = ("npc_ame01AI", ROWS_AI)
CLS_RINGO = ("npc_ringoAI", ROWS_AI)
CLS_OOZE = ("mob_captured_felwood_oozeAI", ROWS_AI)
CLS_SIMONE = ("npc_simone_the_inconspicuousAI", ROWS_AI)

AME, AME_G, AME_AT = "A-Me 01", 24268, (-6380.13, -1970.0, -257.195)
KARNA, KARNA_G = "Karna Remtravel", 24252
RINGO, RINGO_G, RINGO_AT = "Ringo", 23708, (-7196.18, -1387.11, -231.449)
SPR, SPR_G, SPR_AT = "Spraggle Frock", 23706, (-6176.27, -1080.49, -203.81)
TORWA, TORWA_G, TORWA_AT = "Torwa Pathfinder", 24253, (-7840.34, -2117.32, -254.269)
MATE = "Lar'korwi Mate"
PRIMAL, PRIMAL_G, PRIMAL_AT = "Primal Ooze", 24373, (-7353.55, -1682.43, -274.366)
CAP, GARG = "Captured Felwood Ooze", "Gargantuan Ooze"
CLEANER = "The Cleaner"
SIM, SIM_G = "Simone the Inconspicuous", 24439
PREC, SEDUC = "Precious", "Simone the Seductress"
STOMPER = "Un'Goro Stomper"
Q_AME, QT_AME = 4245, "Chasing A-Me 01"
Q_RG, QT_RG = 4491, "A Little Help From My Friends"
Q_LK, QT_LK = 4291, "The Scent of Lar'korwi"
Q_OZ, QT_OZ = 4642, "Melding of Influences"
Q_SM, QT_SM = 7636, "Stave of the Ancients"
TRG = {1730: (-7449.9, -2111.57), 1729: (-7395.19, -1735.68), 1737: (-7612.56, -1930.87)}  # areatrigger_template, radius 12

# Ringo's way to Spraggle: the legs of a path planned over the extracted floors (every leg at most 60 yd; a leg's floor read at 1 yd steps across an 8 yd band, no step up
# over 1.0 of its run, the doodad trees and rocks of the plateau kept off the line: a straight walk stops at a trunk, as the old route did at the tree at
# (-7018.7, -1532.5)). The last point is 2 yd short of Spraggle on the last leg's line (the SHEET's stop): Ringo follows 2 yd at One's side, inside the 5 yd of his credit.
# Ringo stands in a den (a WMO under the terrain): its east side is wall and rock, so the first four points leave it by its south mouth (the old route's, walked in the
# runs). The next five pass the Scorching Elemental 24169 below the mouth at 20.5 yd or more (2D; its reach is 15 yd of aggro for a level 55 against One's 60, plus its
# 5 yd wander: the old fifth point stood 5 yd from it and it attacked the lead there); from the ninth point on every leg keeps 25 yd or more off every hostile spawn.
RINGO_ROUTE = [(-7219.0, -1400.0), (-7224.0, -1400.0), (-7228.0, -1405.0), (-7230.0, -1412.0), (-7229.0, -1423.0), (-7211.0, -1431.0), (-7205.0, -1467.0), (-7209.0, -1471.0),
               (-7205.0, -1485.0), (-7161.0, -1476.0), (-7139.0, -1498.0), (-7092.0, -1526.0), (-7056.0, -1537.0), (-7002.0, -1546.0), (-6947.0, -1546.0), (-6892.0, -1546.0),
               (-6837.0, -1546.0), (-6782.0, -1546.0), (-6728.0, -1547.0), (-6678.0, -1567.0), (-6629.0, -1591.0), (-6611.0, -1581.0), (-6574.0, -1542.0), (-6530.0, -1510.0),
               (-6475.0, -1510.0), (-6428.0, -1482.0), (-6400.0, -1461.0), (-6362.0, -1423.0), (-6324.0, -1385.0), (-6295.0, -1361.0), (-6295.0, -1353.0), (-6300.0, -1345.0),
               (-6302.0, -1343.0), (-6302.0, -1327.0), (-6288.0, -1274.0), (-6288.0, -1219.0), (-6288.0, -1167.0), (-6250.0, -1129.0), (-6224.0, -1120.0), (-6182.0, -1085.0),
               (-6178.1, -1081.3)]
RINGO_MOUTH = RINGO_ROUTE[1:4]   # the bends of the den's mouth, walked again after the first wake
RINGO_FAINT_AWAY = RINGO_ROUTE[4]   # the fifth point, 11 yd below the mouth: about 24 yd in a line from the first point, where Ringo lies

# the floors under every literal hop (the lint's rule)
FB_RINGO_LOST = FLOOR.go(1, -7260.0, -1525.0, -269.5, "ug-ringo-lost: 152 yd from Ringo's spawn, open ground 54 yd from every hostile spawn")
FB_AME_LOST = FLOOR.go(1, -6360.0, -2095.0, -192.6, "ug-ame-lost: 127 yd from A-Me's spawn across the drop below her ledge, 70 yd from every hostile spawn")
FB_1730 = FLOOR.go(1, TRG[1730][0], TRG[1730][1] - 20.0, -271.8, "ug-larkorwi: 20 yd east of trigger 1730 (the west side has a Ravasaur Hunter 12 yd off), 38 yd from the nearest")
FB_1729 = FLOOR.go(1, TRG[1729][0] - 20.0, TRG[1729][1], -276.8, "ug-larkorwi: 20 yd south of trigger 1729, 44 yd from the nearest hostile")
FB_1737 = FLOOR.go(1, TRG[1737][0], TRG[1737][1] + 20.0, -271.8, "ug-larkorwi: 20 yd west of trigger 1737, 33 yd from the nearest hostile")
OOZE_BACK = (PRIMAL_AT[0] - 25.0, PRIMAL_AT[1])  # 25 yd south of the Primal Ooze's spawn, open ground

LUA_UG = (
    # the escort's player as the follow tick defends: the escort `en` selected and followed; while it is in combat the player takes its attacker (assist, else the
    # nearest enemy), follows it and starts the swing once per target within 9.9 yd (never from beyond reach), until it is dead; with aoe a foe fought for 3 s
    # gets the FALLBACK blow (`.aoedamage 20000 30`, valid targets of the player's only: the escort is friendly), at most once in 5 s, counted in trtAoeN
    "function trtke(en, df, aoe, ns) if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then "
    "FollowUnit('target') if not ns and not trtDs and CheckInteractDistance('target', 3) then trtDs = true AttackTarget() end "
    "if aoe and GetTime() - (trtDf0 or GetTime()) >= 3 and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('.aoedamage 20000 30', 'SAY') end return false end trtDf = nil trtDs = nil end "
    "if UnitName('target') ~= en then TargetByName(en, true) return false end if UnitHealth('target') <= 0 then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0) then TargetNearestEnemy() end "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and UnitAffectingCombat('target') then "
    "trtDf = true trtDf0 = GetTime() trtDs = nil trtDN = (trtDN or 0) + 1 FollowUnit('target') return false end TargetByName(en, true) end "
    "FollowUnit('target') return false end "
    # a gossip option picked by a substring of its text (the options come as text, type pairs)
    "function trtgo(s) if not (GossipFrame and GossipFrame:IsVisible()) then return 'ug go=closed' end local o = { GetGossipOptions() } "
    "for i = 1, table.getn(o), 2 do if string.find(tostring(o[i]), s, 1, true) then SelectGossipOption((i + 1) / 2) return 'ug go=picked' end end return 'ug go=none' end "
    # Ringo's faints and wakes as the record counts them (the four faint says, the four wake says), and one tick of the wake: while a faint has no wake after it,
    # Ringo is selected and followed, and the canteen used after three ticks of the follow inside 9.9 yd (its spell 15591 has the interact range, 5 yd, closer than
    # any CheckInteractDistance range, so the follow closes in first), at most once in 6 s (its own cooldown is 45 s); true when no faint is pending
    "function trtfw() local f, ww = 0, 0 for _, k in ipairs({ 'f1', 'f2', 'f3', 'f4' }) do f = f + (trtCnt[k] or 0) end "
    "for _, k in ipairs({ 'w1', 'w2', 'w3', 'w4' }) do ww = ww + (trtCnt[k] or 0) end return f, ww end "
    "function trtrg() local f, ww = trtfw() if f <= ww then return true end "
    "if UnitName('target') ~= 'Ringo' then TargetByName('Ringo', true) trtRn = 0 return false end "
    "if CheckInteractDistance('target', 3) then trtRn = (trtRn or 0) + 1 else trtRn = 0 end if trtRn < 3 then FollowUnit('target') return false end "
    "if GetTime() - (trtCan or 0) >= 6 then trtCan = GetTime() trtCanN = (trtCanN or 0) + 1 trtuse(11804) end return false end "
    # the monster yells (The Cleaner's) as a record: the count and the last text
    "function trtyl() if not trtYF then trtYF = CreateFrame('Frame') trtYF:RegisterEvent('CHAT_MSG_MONSTER_YELL') "
    "trtYF:SetScript('OnEvent', function() trtYN = (trtYN or 0) + 1 trtYT = string.sub(tostring(arg1), 1, 80) end) end trtYN = 0 trtYT = '' return 'ug yells armed' end "
    # a distance between two stored places (x, y) as the `.gps` reads gave them
    "function trtdist(a, b) if not (trtPos and trtPos[a] and trtPos[b] and trtPos[a][1] and trtPos[b][1]) then return nil end "
    "return math.sqrt((trtPos[a][1] - trtPos[b][1]) ^ 2 + (trtPos[a][2] - trtPos[b][2]) ^ 2) end "
    "trtCanN = 0 return 'ug helpers 2'")


def gps_of(tag, who, why):
    """The place of the player (who None) or of the unit `who`, by `.gps` on the selection (GM off: the command asks the account's level), stored as trtPos[tag]."""
    sel = "TargetUnit('player')" if who is None else "TargetByName('%s', true)" % esc(who)
    return [lua("trtGX = nil trtGY = nil %s return 'ug sel'" % sel, "the selection of the `.gps` read: %s" % why), w(0.7), say(".gps", "FALLBACK, a GM read: %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("trtPos = trtPos or {} if UnitName('target') == %s then trtPos['%s'] = { trtGX, trtGY } return 'ug pos %s' end trtPos['%s'] = {} return 'ug pos %s nopick'"
                % ("UnitName('player')" if who is None else "'%s'" % esc(who), tag, tag, tag, tag),
                "the place is kept only when the selection is the unit asked (a failed pick leaves the last selection, whose place is not this one)")]


def pair_read(tag, who, why, near=None, far=None):
    """The distance between the player and `who` by two `.gps` reads; recorded as 'ug <tag> d=..' and, with `near` / `far`, as 'ug <tag> ok|off d=..'."""
    acts = gps_of(tag + "p", None, "the player's place for %s" % why) + gps_of(tag + "q", who, "%s's place for %s" % (who, why))
    cond = "true"
    if near is not None:
        cond = "d < %g" % near
    if far is not None:
        cond = "d > %g" % far
    acts += [mark(tag), lua("local d = trtdist('%sp', '%sq') if not d then return 'ug %s noread' end return 'ug %s ' .. (%s and 'ok' or 'off') .. ' d=' .. string.format('%%.1f', d)"
                            % (tag, tag, tag, tag, cond), why), w(1), mark(tag + "e")]
    return acts


def aggro_read(tag):
    return lread(tag, "return 'ug aggro=' .. ((trtCnt['ag1'] or 0) + (trtCnt['ag2'] or 0) + (trtCnt['ag3'] or 0)) .. ' defended=' .. (trtDN or 0) .. ' aoe=' .. (trtAoeN or 0)",
                 "a record, not judged (AM5): the aggro lines heard, the foes One took on for her, the FALLBACK blows")


def npc_info(tag, what):
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), wait_for("chat", "npcFlags: ", 20, after=tag), w(0.5), mark(tag + "e")]


def from_spawn(tag, at, why):
    """One's 2D distance to a spawn as trtD (the follow's progress)."""
    return gps_of(tag, None, why) + [lua("if not (trtPos['%s'] and trtPos['%s'][1]) then trtD = nil return 'ug %s noread' end "
                                         "trtD = math.sqrt((trtPos['%s'][1] - (%.2f)) ^ 2 + (trtPos['%s'][2] - (%.2f)) ^ 2) return 'ug %s d=' .. string.format('%%.1f', trtD)"
                                         % (tag, tag, tag, tag, at[0], tag, at[1], tag), why), w(1)]


def standin(name, entry, tag, cond, why):
    """The loot click's guard. A click on a corpse that is not there stops the run, so when the fight saw no death (`cond`, a Lua expression) a temporary
    creature of the same entry is summoned at the player (`.npc summon`, never `.npc add`) and killed by `.die` (GM.CreditOnDie: the player is its
    looter), only so that the click has a corpse and the run goes on. Never where the fight killed one. The mark `<tag>x` stands before it: every
    judged window on the fight closes there, so the stand-in proves nothing."""
    return [mark(tag + "x"),
            lua("trtSI = nil if %s then trtSI = true SendChatMessage('.npc summon %d', 'SAY') return 'ug %s standin=summoned' end return 'ug %s standin=none'"
                % (cond, entry, tag, tag), "FALLBACK, named: %s; a temporary %s %d for the loot click, which would otherwise stop the run" % (why, name, entry)), w(2),
            lua("if trtSI then TargetByName('%s', true) end return 'ug pre'" % esc(name), "the stand-in by name (a frame late)"), w(0.5),
            lua("if trtSI and UnitName('target') == '%s' and UnitHealth('target') > 0 and CheckInteractDistance('target', 2) then SendChatMessage('.die', 'SAY') "
                "return 'ug %s die=gm' end return 'ug %s die=none'" % (esc(name), tag, tag),
                "FALLBACK, named: `.die` on the stand-in within 11.1 yd (GM.CreditOnDie: the player is its looter)"), w(1.5)]


def loot(name, tag):
    """The player's loot of a corpse: the pick of the corpse by name, the right click, every row taken (a `standin` before it guards the click)."""
    return [pick(name, every=0.5, mx=12), w(0.5), A({"click": name}, "One right-clicks the corpse of %s" % name), w(3),
            lua("local n = GetNumLootItems() for i = 1, n do LootSlot(i) end CloseLoot() return 'ug %s rows=' .. n" % tag, "the pending rows confirmed (benilla's LootSlot), the window closed"), w(2)]


def quest_state_checks(tag, qid, absent=True):
    """The not-yet-taken premise of an accept card: the status reply came and holds no state word."""
    return [E("Quest ID: %d - " % qid, "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the server answers `.quest status %d` (`Commands.cpp:4276`); otherwise the read did not run and the card cannot be judged" % qid),
            F("Quest ID: %d - [INCOMPLETE]" % qid, "chat", after=tag, before=tag + "e", premise=True,
              quote="%d is not on the quest log before the accept (the harness's quests_absent); otherwise a leftover quest and the card cannot be judged" % qid),
            F("Quest ID: %d - [COMPLETE]" % qid, "chat", after=tag, before=tag + "e", premise=True,
              quote="%d is not complete before the accept; otherwise the card cannot be judged" % qid),
            F("Quest ID: %d - [FAILED]" % qid, "chat", after=tag, before=tag + "e", premise=True,
              quote="%d is not failed before the accept (a failed quest from an earlier run); otherwise the card cannot be judged" % qid)]


def setup_step(name, guid, at, cls, row_note, qid, text, trash=None, add_quest=None, extra=None, w2=True, unit_near=None, qpremise="absent"):
    """Setup: god mode, the hop to the subject (`.go creature`), its place, its AI class (W2), the quest premise, GM off."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_EP, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the fight tick"),
            lua(LUA_UG, "the card's Lua helpers: the escort follow, the gossip pick, Ringo's faints, the place reads"),
            lua("return trtwatch()", "the monster-say record, the death record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    if add_quest:
        acts += [say(".quest add %d" % add_quest, "FALLBACK, setup: the quest is added (its chain starts far away; the card's subject is the later part)"), w(1.5)]
    acts += [mark("hp"), say(".go creature %d" % guid, "FALLBACK, setup: the one hop to %s (no game_tele names the place)" % name), w(8)]
    if trash:
        acts += trash
    chk = []
    late = []
    if at:
        acts += here("pl", at[0], at[1], at[2], 15, "the place read after the hop: One on the subject's level, within 15 yd")
        chk.append(here_check("pl", "same-level: the hop put One within 15 yd (2D) of %s's spawn (%.1f, %.1f) and on its level (|dz| < 3 yd); otherwise cannot judge" % (name, at[0], at[1])))
    if unit_near:
        acts += [say(".go creature %d" % guid, "FALLBACK, setup: the second hop: her grid is loaded now, so `.go creature` lands on her live spot (the first lands on the spawn)"), w(3)]
        late += [until("return trtnear(3, '%s')" % esc(name), every=0.5, mx=60,
                       c="One, a player again, follows %s (she walks a loop) until he stands inside 9.9 yd for three ticks" % name),
                 pick(name, every=0.5, mx=16)] + lread("un", "return trtunit('%s')" % esc(name), "%s as One sees it: selected, alive, within 11 yd" % name)
        chk.append(E("ug unit=ok near", "lua", after="un", before="une", mn=1, premise=True,
                     quote="%s is the selection, alive and within 11.1 yd after the hops and the follow (she walks a loop: `.go creature` takes the spawn while her grid is not loaded and "
                           "her live spot once it is, `Commands.cpp:9275-9279`; One then follows her to 9.9 yd); otherwise cannot judge" % name))
    if w2:
        acts += [pick(name, every=0.5, mx=16), w(0.5)] + aiinfo_read(name)
        chk += aiinfo_checks(cls, name, row_note)
    if qpremise == "absent":
        acts += status_read("q0", qid, "%d before the accept: not taken" % qid)
        chk += quest_state_checks("q0", qid)
    elif qpremise == "incomplete":
        acts += status_read("q0", qid, "%d after the add: INCOMPLETE" % qid)
        chk.append(E("Quest ID: %d - [INCOMPLETE]" % qid, "chat", after="q0", before="q0e", mn=1, premise=True,
                     quote="%d is on the quest log after the add, not complete (`Commands.cpp:4276`); otherwise the card cannot be judged" % qid))
    if extra:
        (late if unit_near else acts).extend(extra[0])
        chk += extra[1]
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2)] + late + [mark("su")]
    if not w2:
        acts += [mark("ai")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def accept_acts(name, guid, qt_, qtitle, sub=None):
    """The accept by the giver's own dialog: pick, click, the dialog's title recorded, Accept pressed (the clock trtAcc and the mark acc)."""
    return [lua("trtAcc = nil return trtwatch()", "the record is armed afresh at the accept (no earlier clock is left)"), pick(name, every=0.5, mx=16), w(0.5),
            click(guid, "One's click on %s opens the quest dialog" % name), w(1)] + \
        lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)") + \
        [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % esc(sub or qtitle), every=2, mx=10, mk="acc",
               c="One presses Accept on %d \"%s\"" % (qt_, qtitle)), w(0.5), hold_until("trtAcc", 1)]


def flow_checks(qid, qtitle, tag=""):
    """The accept's flow premises: Accept pressed, the quest in the log and not failed, not rewarded."""
    return [E("ug accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
              quote="the giver's dialog opened on the click and Accept was pressed (the flow's own read; the dialog's title is benilla's and only recorded); otherwise the accept was not played and the step cannot be judged"),
            F("ug q=absent", "lua", after="qa", before="qae", premise=True,
              quote="%d \"%s\" is in the quest log after the accept; otherwise the accept did not happen and the step cannot be judged" % (qid, qtitle)),
            F("ug q=failed", "lua", after="qa", before="qae", premise=True,
              quote="%d is not failed right after the accept; otherwise the card cannot be judged" % qid),
            F("Quest ID: %d - [FAILED]" % qid, "chat", after="qs", before="qse", premise=True, quote="the server does not hold %d as failed after the accept" % qid),
            F("Rewarded: Yes", "chat", after="qs", before="qse", premise=True,
              quote="%d is not rewarded yet (the harness's quests_absent); otherwise the card cannot be judged" % qid)]


def accept_reads(qid, qtitle):
    return lread("ap", "return trtAcc and 'ug accept=pressed' or 'ug accept=none'", "the accept was pressed on the giver's dialog (the flow, not the dialog's text)") +         lread("qa", "return trtq('%s')" % esc(qtitle), "the quest log's %d after the accept" % qid) +         status_read("qs", qid, "%d after the accept: the server's own state (the word is recorded)" % qid)


def turnin_acts(giver, guid, qid, qtitle, sub=None, pre=True):
    """The turn-in: the giver followed until inside 9.9 yd for three ticks, the click, the reward button, the server's state read before and after."""
    acts = []
    if pre:
        acts += status_read("pc", qid, "%d before the turn-in: complete, not rewarded" % qid)
    acts += [pick(giver, every=0.5, mx=16), until("return trtnear(3, '%s')" % esc(giver), every=0.5, mx=80,
                                                   c="One follows %s until he stands inside 9.9 yd for three ticks (a click needs 5.6 yd)" % giver), w(0.5),
             click(guid, "One's click on %s opens the dialog: the quest is ready to turn in" % giver), w(1),
             until("local r = trtturnin('%s') return r == 'reward'" % esc(sub or qtitle), every=1, mx=15, mk="tin", c="One completes and takes the reward of %d" % qid), w(2)]
    acts += lread("tq", "return trtq('%s')" % esc(qtitle), "%d after the turn-in: out of the log" % qid, wait=0.5)
    acts += status_read("ts", qid, "%d after the turn-in: rewarded" % qid)
    return acts


def turnin_checks(qid, qtitle, row):
    return [E("Quest ID: %d - [COMPLETE]" % qid, "chat", after="pc", before="pce", mn=1, premise=True,
              quote="%d is complete before the turn-in (`Commands.cpp:4276`); otherwise nothing credited it and the turn-in cannot be judged" % qid),
            E("ug q=absent", "lua", after="tq", before="tqe", mn=1,
              quote="%s: the turn-in took %d out of the log" % (row, qid)),
            E("Rewarded: Yes", "chat", after="ts", before="tse", mn=1,
              quote="%s: the server holds %d as rewarded after the turn-in (`.quest status`, `Commands.cpp:4276`)" % (row, qid))]


KARNA_AT = (-6298.29, -1182.65)
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"
ROW_NOTE = "no rows yet: the creature keeps its template's AI"


def say_chk(key_text, any_, after, within, quote, mn=1, anchor=None, anchor_log="chat"):
    return E(key_text, "chat", any_=any_, after=after, within=within, mn=mn, quote=quote, anchor=anchor, anchor_log=anchor_log)


def follow_until(en, cond, mx, mk=None, c=None, aoe=True, ns=False, every=1):
    """One follows the escort `en` with the defence tick until `cond` (a Lua expression) holds."""
    return until("trtke('%s', true, %s, %s) return %s" % (esc(en), "true" if aoe else "nil", "true" if ns else "nil", cond), every=every, mx=mx, mk=mk, c=c)


def karna_d(tag):
    return lua("local p = trtPos['%s'] if not (p and p[1]) then return 'ug %s noread' end return 'ug %s d=' .. string.format('%%.1f', "
               "math.sqrt((p[1] - (%.2f)) ^ 2 + (p[2] - (%.2f)) ^ 2))" % (tag, tag, tag, KARNA_AT[0], KARNA_AT[1]), "a record, not judged: A-Me's distance to Karna from the `.gps` read")


def clock_lua(keys, lo, hi, name):
    """A Lua read of the first hearing of any of the monster-say `keys` against the accept's clock trtAcc: 'ug <name> ok' inside lo .. hi seconds of it."""
    ks = ", ".join("'%s'" % k for k in keys)
    return ("local t for _, k in ipairs({ %s }) do local x = trtSay[k] if x and (not t or x < t) then t = x end end "
            "if not (t and trtAcc) then return 'ug %s=none' end local d = t - trtAcc "
            "return 'ug %s ' .. ((d >= %g and d <= %g) and 'ok' or 'off') .. ' t=' .. string.format('%%.1f', d)" % (ks, name, name, lo, hi))


# ---------------------------------------------------------------------------------------------------------------------------------------- A-Me
def ame_setup(lost=False):
    if lost:
        aoe = say(".aoedamage 20000 60", "FALLBACK, named: the Stompers 24081, 24066 and 24072 by A-Me's spawn and 24090 by her points 2-4 (55 yd: in the last run it fought her there "
                                         "until she died, so her distance check never ran), with 24078, 24080 and 24091 within 60 yd of her spawn, die (GM off: One's valid attack "
                                         "targets only, A-Me is spared), the count recorded")
    else:
        aoe = say(".aoedamage 20000 30", "FALLBACK, named: the Stompers 24081 (3.6 yd), 24066 and 24072 within 30 yd of A-Me's spawn die (GM off: One's valid attack targets only, "
                                         "A-Me is spared), the count recorded")
    trash = [lua("trtDieN = 0 return 'ug trash armed'", "the death count of the clear starts at 0"),
             say(".gm off", "FALLBACK, setup: GM off for the clear (under GM the player's faction is 35, every reaction is neutral, and the AoE also takes a friendly unit "
                            "whose faction has no reputation: A-Me would be one)"), w(1),
             aoe, w(2),
             say(".gm on", "FALLBACK, setup: GM again for the rest of the Setup"), w(1)] + \
        lread("tr", "return 'ug trash dies=' .. trtDieN", "a record, not judged: the \"X dies.\" lines the clear made")
    return setup_step(AME, AME_G, AME_AT, CLS_AME, ROW_NOTE, Q_AME,
                      "Setup: One stands at A-Me 01's ledge, the Stompers near her%s cleared, 4245 not taken" % (" and on her first points" if lost else ""), trash=trash)


def ame_accept():
    acts = accept_acts(AME, AME_G, Q_AME, QT_AME) + npc_info("ni", "AM1: A-Me's faction and npc flags") + accept_reads(Q_AME, QT_AME)
    chk = flow_checks(Q_AME, QT_AME) + [
        E("Faction: 250.", "chat", after="ni", before="nie", mn=1,
          quote="AM1: A-Me takes faction 250 at the accept (`uc:115-128`); a read within seconds of the accept, `.npc info` on the selection; D1 (R1)"),
        E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1,
          quote="AM1: and her npc flags are 0 (no questgiver flag while she walks); D1 (R1)")]
    return Step("Accept", "Accept: One takes 4245 from A-Me 01; she takes her escort faction", acts, chk)


def ame_start():
    acts = [lua("trtAoeN = 0 trtDN = 0 return 'ug counters'", "the counters of the FALLBACK blows and of the defended foes start at 0"),
            follow_until(AME, "trtSay['am1'] ~= nil", 30, mk="st", c="One follows A-Me (the defence tick); her first line has been read, at most 30 s")]
    acts += lread("a1c", clock_lua(["am1"], 0, 12, "am1"), "AM2: the first hearing of her start line against the accept's clock", wait=0.5)
    chk = [E("ug am1 ok", "lua", after="a1c", before="a1ce", mn=1,
             quote="AM2: A-Me says -1000446 \"A-Me good. Good, A-Me. Follow... follow A-Me.\" at her point 0 (`uc:75-76`) within 12 s of the accept (the line is matched by a tolerant substring "
                   "of benilla's unverified text, in the monster-say record, whose clock is the accept's); D1 (R1)")]
    return Step("Start", "Start: A-Me says her first line", acts, chk)


def ame_walk():
    acts = gps_of("a1", AME, "A-Me's place at the start of the walk") + [karna_d("a1")]
    acts += [follow_until(AME, "trtSay['am2'] ~= nil", 150, mk="p19", c="One follows A-Me through her points (the defence tick, the FALLBACK blow after 3 s of a fight); her second line has been read, at most 150 s"),
             w(1)]
    acts += gps_of("a2", AME, "A-Me's place after the walk's first half") + [karna_d("a2")]
    acts += [lua("local a, b = trtPos['a1'], trtPos['a2'] if not (a and a[1] and b and b[1]) then return 'ug am3 noread' end "
                 "local dk = function(p) return math.sqrt((p[1] - (%.2f)) ^ 2 + (p[2] - (%.2f)) ^ 2) end return 'ug am3 gain=' .. string.format('%%.1f', dk(a) - dk(b))"
                 % (KARNA_AT[0], KARNA_AT[1]), "a record, not judged (AM3): how far A-Me came nearer to Karna between the two reads")]
    acts += aggro_read("ag")
    acts += lread("a2c", clock_lua(["am2"], 40, 120, "am2"), "AM4: the first hearing of her second line against the accept's clock", wait=0.5)
    chk = [E("move 9623 walk to", "wire", after="s3", within=30, mn=1,
             quote="AM3: A-Me walks her path: a wire move of 9623 (walking) in the first 30 s of the walk (the `.gps` distances to Karna are recorded, not judged); D1 (R1)"),
           E("ug am2 ok", "lua", after="a2c", before="a2ce", mn=1,
             quote="AM4: at her point 19 A-Me says -1000447 \"Good... good, A-Me. A-Me good.\" (`uc:78-79`) in acc+40 .. acc+120 (a FALLBACK window: the first C++ run narrows it; read in the "
                   "monster-say record against the accept's clock); D1 (R1)")]
    return Step("Walk", "Walk: One follows A-Me along her path; she says her second line", acts, chk, timeout=260)


def ame_home():
    acts = [follow_until(AME, "trtSay['am3'] ~= nil", 330, mk="end", c="One follows A-Me to her last point; \"A-Me home!\" has been read, at most 330 s"),
            lua("trtEnd = GetTime() return 'ug end'", "the clock of the end line"), w(1)]
    acts += status_read("hq", Q_AME, "4245 after the end line: the server's own state")
    acts += lread("a3c", clock_lua(["am3"], 150, 330, "am3"), "AM6: the first hearing of her end line against the accept's clock", wait=0.5)
    acts += [w(13, "A-Me despawns after her last points (the 5 s wait at 39 and DisappearAndDie)")]
    chk = [E("ug am3 ok", "lua", after="a3c", before="a3ce", mn=1,
             quote="AM6: at her point 37 A-Me says -1000448 \"A-Me home! A-Me good! Good A-Me. Home. Home. Home.\" and credits 4245 (`uc:81-85`) in acc+150 .. acc+330 (a FALLBACK window; read in "
                   "the monster-say record against the accept's clock); D1 (R1)"),
           E("Quest ID: 4245 - [COMPLETE]", "chat", after="hq", before="hqe", mn=1,
             quote="AM6: the server holds 4245 as COMPLETE after the end line (`.quest status`, `Commands.cpp:4276`); D1 (R1)"),
           E("gone 9623", "wire", after="end", within=15, mn=1,
             quote="AM7: A-Me leaves after her last point (questgiver flag back, DisappearAndDie): a wire `gone` for 9623 within 15 s of the end line; D1 (R1)")]
    return Step("Home", "Home: A-Me reaches her last point, says the end line and credits the quest; she leaves", acts, chk, timeout=420)


def ame_turnin():
    acts = turnin_acts("Karna Remtravel", KARNA_G, Q_AME, QT_AME)
    chk = turnin_checks(Q_AME, QT_AME, "AM13")
    return Step("Turn-in", "Turn-in: One hands 4245 in at Karna Remtravel", acts, chk)


# ---------------------------------------------------------------------------------------------------------------------------------------- A-Me, lost
def ame_lost_away():
    acts = [mark("out"), say(".gm on", "FALLBACK, the way away: a GM hop (the ledge drops steeply on every side, no floor chain leads 100 yd from it)"), w(1),
            say(FB_AME_LOST, "FALLBACK: the hop 127 yd from A-Me's spawn, across the drop, open ground 70 yd from every hostile spawn"), w(6)]
    acts += here("ar", -6360.0, -2095.0, -192.6, 15, "the place read after the hop: One across the drop below the ledge, within 15 yd of the hop's point")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(14, "A-Me's check runs every 5 s: One has been beyond 100 yd for three of them"),
             until("return trtq('%s') == 'ug q=failed'" % esc(QT_AME), every=1, mx=100,
                   c="her check runs only while she is out of combat (the Setup cleared the Stompers on her first points): the quest log shows 4245 failed with her vanish, at most 100 s"),
             w(4, "the vanish's wire line")]
    chk = [here_check("ar", "One stands within 15 yd (2D) of (-6360, -2095) on its level (|dz| < 3 yd), 127 yd from A-Me; otherwise cannot judge"),
           E("gone 9623", "wire", after="out", within=130, mn=1,
             quote="AM8: One beyond 100 yd for one 5 s check: A-Me teleports home and vanishes (`esc:168-180`, `esc:304-353`): a wire `gone` for 9623 from the hop's mark on, within 130 s (a GM "
                   "hop starts the window: the check may fire while One is still a GM; it runs only while she is out of combat, so the Setup clears the Stompers on her first points, and a "
                   "Stomper that kills her instead fails the quest without the vanish: red here; One is sent her moves and blows at 174 yd, so the despawn reaches him); D1 (R1)")]
    return Step("Away", "Away: One goes 127 yd from A-Me, without waiting for her; she vanishes", acts, chk)


def ame_lost_failed():
    acts = status_read("fs", Q_AME, "4245 after the loss: the server's own state (the word is the one the failed quest answers)")
    acts += lread("el", "return 'ug endline=' .. (trtSay['am3'] and 'said' or 'none')", "a record: A-Me's end line, ever said since the accept", wait=0.5)
    chk = [E("Quest ID: 4245 - ", "chat", after="fs", before="fse", mn=1, premise=True,
             quote="the server answers `.quest status 4245` (`Commands.cpp:4276`); otherwise the read did not run and the card cannot be judged"),
           E("Quest ID: 4245 - [FAILED]", "chat", after="fs", before="fse", mn=1,
             quote="AM8: the escort quest fails for the group (`GroupEventFailHappens`): the server reads 4245 as FAILED (the word of the failed quest, Arathi's PH11 reads it the same); D1 (R1)"),
           F("ug endline=said", "lua", after="el", before="ele",
             quote="AM8: A-Me never says her end line on a lost escort: the monster-say record, armed at the accept, holds no \"A-Me home!\" (the record's own read); D1 (R1)")]
    return Step("Failed", "Failed: 4245 reads as failed; A-Me never reaches home", acts, chk)


# ---------------------------------------------------------------------------------------------------------------------------------------- Ringo
def ringo_setup():
    return setup_step(RINGO, RINGO_G, RINGO_AT, CLS_RINGO, ROW_NOTE, Q_RG, "Setup: One stands at Ringo's spawn, 4491 not taken")


def ringo_accept(leg):
    acts = accept_acts(RINGO, RINGO_G, Q_RG, QT_RG) + npc_info("ni", "RG1: Ringo's faction and npc flags") + accept_reads(Q_RG, QT_RG)
    acts += lread("it", "return 'ug canteen=' .. (trtcount(11804) >= 1 and 'yes' or 'no')", "the canteen 11804 is in the bags", wait=0.5)
    chk = flow_checks(Q_RG, QT_RG) + [
        E("ug canteen=yes", "lua", after="it", before="ite", mn=1, premise=True,
          quote="the accept put Spraggle's canteen 11804 in the bags; otherwise the card cannot be judged"),
        E("Faction: 113.", "chat", after="ni", before="nie", mn=1,
          quote="RG1: Ringo follows at faction 113 (`uc:367-381`, `fol:314-351`): `.npc info` on the selection; D2 (R1)"),
        E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1, quote="RG1: and his npc flags are 0; D2 (R1)"),
        say_chk("not sure how far I", ["feeling kind of faint"], "acc", 6,
                "item 6 FIXED, RG7: the accept makes Ringo say his start line -1000416 (`uc:141-142`, text unverified, a tolerant substring) within 6 s of the accept; red on the C++ worlds until the "
                "module fix lands, never accepted")]
    if leg:
        acts += legs(([RINGO_ROUTE[0][0], RINGO_ROUTE[0][1]], "One walks 26 yd along the route to the den's south mouth (the Scorching Elementals stand up the ridge)"))
        acts += pair_read("fl", RINGO, "RG1: Ringo's distance to One after the walk", near=10)
        chk.append(E("ug fl ok", "lua", after="fl", before="fle", mn=1,
                     quote="RG1: Ringo follows: his distance to One is under 10 yd after One's 26 yd walk (two `.gps` reads); D2 (R1)"))
    return Step("Accept", "Accept: One takes 4491 from Ringo; he starts following", acts, chk)


def ringo_faint():
    acts = [lua("trtCanN = 0 return 'ug canteens 0'", "the canteen count starts at 0"),
            until("local f = trtfw() return f >= 1", every=0.5, mx=110, mk="f1", c="One stands still beside Ringo until his first faint line has been read, at most 55 s")]
    acts += legs(*([(list(p), "One walks on through the den's mouth while Ringo lies") for p in RINGO_MOUTH] +
                   [(list(RINGO_FAINT_AWAY), "and 11 yd down the route: about 30 yd walked, 24 yd in a line from where Ringo lies")]))
    acts += lread("fr", clock_lua(["f1", "f2", "f3", "f4"], 30, 65, "faint1"), "RG2: the first faint line against the accept's clock", wait=0.5)
    acts += [w(3)] + pair_read("fd", RINGO, "RG2: Ringo's distance to One while he lies", far=15)
    acts += legs(*[(list(p), "One walks back up through the den's mouth to Ringo (the follow is a straight line: from below the mouth it runs into the rock)")
                   for p in reversed(RINGO_MOUTH)])
    acts += [until("trtrg() return (trtCanN or 0) >= 1", every=0.5, mx=120, mk="wk", c="One walks back, selects Ringo and uses the canteen after three ticks of the follow inside 9.9 yd (its spell's range is 5 yd; the wake mark)")]
    acts += [until("return trtrg()", every=0.5, mx=60, c="One stands beside Ringo until his wake line is heard: the canteen's cast is longer than 2 s and a walk inside it interrupts it "
                                                       "(`cast failed 15591 reason 0x23`, w2-20261116-030801); a failed cast is used again after 6 s")]
    acts += [w(2)] + legs(*([(list(p), "One leads Ringo out through the den's mouth again") for p in RINGO_MOUTH] +
                           [(list(RINGO_ROUTE[4]), "One walks on to the route's fifth point, below the mouth")]))
    acts += pair_read("fa", RINGO, "RG3: Ringo's distance to One after the wake", near=10)
    faint_any = [TXT["f2"], TXT["f3"], TXT["f4"]]
    wake_any = [TXT["w2"], TXT["w3"], TXT["w4"]]
    chk = [E("ug faint1 ok", "lua", after="fr", before="fre", mn=1,
             quote="RG2: Ringo faints 30-60 s after the accept and says one of the four lines -1000418..-1000421 (`uc:222-248`; matched by tolerant substrings of benilla's unverified texts "
                   "in the monster-say record, read against the accept's clock): acc+30 .. acc+65; D2 (R1)"),
           E("ug fd ok", "lua", after="fd", before="fde", mn=1,
             quote="RG2 / RG4: he stays down: his distance to One is over 15 yd after One walks about 30 yd on (two `.gps` reads); D2 (R1)"),
           say_chk(TXT["w1"], wake_any, "wk", 4,
                   "RG3: spell 15591 from the canteen wakes him: one of the four lines -1000422..-1000425 (text unverified, any-of) within 4 s of the use (the SHEET's 3 s plus the poll); D2 (R1)"),
           E("ug fa ok", "lua", after="fa", before="fae", mn=1,
             quote="RG3: he follows again: his distance to One is under 10 yd after the walk on; D2 (R1)")]
    return Step("Faint", "Faint: Ringo faints and lies; One wakes him with the canteen", acts, chk, timeout=240)


def ringo_walk():
    acts = []
    for i, p in enumerate(RINGO_ROUTE[5:], 6):
        acts += legs(([p[0], p[1]], "route leg %d of %d (at most 60 yd, clear of the trees and rocks; 20.5 yd off the elemental below the mouth, from the ninth point 25 yd off every hostile spawn)" % (i, len(RINGO_ROUTE))))
        acts += [until("return trtrg()", every=0.5, mx=70, c="a faint on the leg gets the canteen at once: One goes back to Ringo, follows him for three ticks inside 9.9 yd and uses it (no pending faint: nothing to do)")]
    acts += [w(4)] + pair_read("wk2", RINGO, "RG1: Ringo's distance to One at the route's end", near=12)
    acts += lread("fw", "local f, ww = trtfw() return 'ug fw ' .. (f == ww and 'ok' or 'off') .. ' faints=' .. f .. ' wakes=' .. ww .. ' canteens=' .. (trtCanN or 0)",
                  "every faint and wake on the way counted: a faint with no wake after it is 'off'")
    chk = [E("ug wk2 ok", "lua", after="wk2", before="wk2e", mn=1,
             quote="RG1: Ringo walked the whole route behind One: his distance to One is under 12 yd at the route's end (two `.gps` reads; every faint on the way was woken by the canteen); D2 (R1)"),
           F("gone 9999", "wire", after="s3", before="wk2",
             quote="RG8: Ringo never vanishes on the way: One stayed within 60 yd of him (no loss); D2 (R1)"),
           E("ug fw ok", "lua", after="fw", before="fwe", mn=1,
             quote="RG3: every faint on the way has its wake (the counts of the record; the canteen's own 45 s cooldown is shorter than the 60 s faint interval); D2 (R1)")]
    return Step("Walk", "Walk: One leads Ringo along the route to Marshal's Refuge, waking him at every faint", acts, chk, timeout=520)


def ringo_arrival():
    acts = [until("return trtrg()", every=0.5, mx=70, c="no faint is pending at the end of the route"), w(4), mark("arr")]
    acts += status_read("aq", Q_RG, "4491 at the arrival: the server's own state")
    acts += gps_of("r1", RINGO, "Ringo's place at the arrival") + gps_of("r2", SPR, "Spraggle's place at the arrival")
    acts += [mark("ra"), lua("local d = trtdist('r1', 'r2') if not d then return 'ug ra noread' end return 'ug ra ' .. (d < 5 and 'ok' or 'off') .. ' d=' .. string.format('%.1f', d)",
                 "Ringo's distance to Spraggle")]
    acts += [w(1), mark("rae")]
    chk = [E("ug ra ok", "lua", after="ra", before="rae", mn=1, premise=True,
             quote="Ringo stands within 5 yd of Spraggle (the two `.gps` reads), the arrival's condition; otherwise the arrival did not happen and the step cannot be judged"),
           E("Quest ID: 4491 - [COMPLETE]", "chat", after="arr", within=5, mn=1,
             quote="RG5: Ringo within 5 yd of Spraggle credits 4491 (`GroupEventHappens`, `uc:196-214`): the server reads [COMPLETE] within 5 s of the arrival mark (One's stop plus 4 s); D2 (R1)"),
           F("Quest ID: 4491 - [FAILED]", "chat", after="aq", before="aqe",
             quote="RG5: 4491 is not failed at the arrival; D2 (R1)"),
           F("gone 9999", "wire", after="s4", before="arr",
             quote="RG8: Ringo does not vanish before the arrival; D2 (R1)")]
    return Step("Arrival", "Arrival: One stops at Spraggle Frock with Ringo behind; the quest is credited", acts, chk)


def ringo_show():
    acts = [until("return trtSay['e8'] ~= nil", every=1, mx=80, mk="e8", c="the show's last line (Ringo's emote \"fades away\") has been read, at most 80 s"), w(1)]
    acts += lread("od", "return trtorder({ 'e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'e7', 'e8' })", "the first hearings of the eight lines in the module's order")
    acts += [w(8, "Ringo's despawn after the last line")]
    row = "RG6: the end show (`uc:284-344`, about 38 s)"
    names = [("e1", "Ringo says RIN_END_1 \"Spraggle! I didn't think\" ..."), ("e2", "Spraggle answers SPR_END_2 \"Ringo! You...\""), ("e3", "Ringo says RIN_END_3 \"... feeling faint\""),
             ("e4", "Ringo's emote \"collapses onto the ground\""), ("e5", "Ringo's emote \"stands up after a short pause\""), ("e6", "Ringo says RIN_END_6 \"Ugh.\""),
             ("e7", "Spraggle says SPR_END_7 \"Wake up!\""), ("e8", "Ringo's emote \"fades away after a long pause\"")]
    chk = []
    for k, what in names:
        acts += lread("h" + k, "return 'ug show %s ' .. (trtSay['%s'] and 'heard' or 'none')" % (k, k), "the show line %s, in the monster-say record" % k, wait=0.2)
        chk.append(E("ug show %s heard" % k, "lua", after="h" + k, before="h" + k + "e", mn=1,
                     quote="%s: %s; read in the monster-say record (armed at the accept, the lines come in Arrival's time too); D2 (R1)" % (row, what)))
    chk += [
           E("ug order=ok", "lua", after="od", before="ode", mn=1,
             quote="%s: the eight lines come in the module's order (the first hearing of each, by the Lua record); D2 (R1)" % row),
           E("gone 9999", "wire", after="e8", within=9, mn=1,
             quote="RG6: Ringo vanishes after the last line (`fol:215-219`): a wire `gone` for 9999 within 9 s of it; D2 (R1)")]
    return Step("Show", "Show: the end show between Ringo and Spraggle plays, Ringo fades away", acts, chk, timeout=140)


def ringo_turnin():
    acts = turnin_acts(SPR, SPR_G, Q_RG, QT_RG)
    chk = turnin_checks(Q_RG, QT_RG, "RG12")
    return Step("Turn-in", "Turn-in: One hands 4491 in at Spraggle Frock", acts, chk)


def ringo_lost_away():
    acts = [mark("out"), say(".gm on", "FALLBACK, the way away: a GM hop (a 150 yd walk across the crater passes camps; the hop is the shortest legal way beyond 100 yd)"), w(1),
            say(FB_RINGO_LOST, "FALLBACK: the hop 152 yd from Ringo's spawn, open ground 54 yd from every hostile spawn"), w(6)]
    acts += here("ar", -7260.0, -1525.0, -269.5, 15, "the place read after the hop: One within 15 yd of the hop's point")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(8, "Ringo's check runs every 300 ms: One has been beyond 100 yd for a while")]
    acts += status_read("fs", Q_RG, "4491 after the loss: the server's own state")
    acts += gps_probe("pge")
    acts += [say(".quest remove 4491", "FALLBACK, clean (not judged): the quest goes so the next card's `[setup]` holds"), w(1)]
    chk = [here_check("ar", "One stands within 15 yd (2D) of (-7260, -1525) on its level (|dz| < 3 yd), 152 yd from Ringo; otherwise cannot judge"),
           E("gone 9999", "wire", after="out", within=40, mn=1,
             quote="RG8: One beyond 100 yd: Ringo vanishes (`fol:241-268`): a wire `gone` for 9999 from the hop's mark on (the check may fire while One is still a GM; Ringo is within the 250 yd "
                   "visibility range, so One is sent the despawn); D2 (R1)"),
           E("Quest ID: 4491 - ", "chat", after="fs", before="fse", mn=1, premise=True,
             quote="the server answers `.quest status 4491` (`Commands.cpp:4276`); otherwise the read did not run"),
           F("Quest ID: 4491 - [FAILED]", "chat", after="fs", before="fse",
             quote="RG8: the vanish is no quest fail: the server does not hold 4491 as FAILED (the reply is inside the window); D2 (R1)")]
    return Step("Away", "Away: One goes 152 yd from Ringo; he vanishes and the quest is not failed", acts, chk)


# ---------------------------------------------------------------------------------------------------------------------------------------- Lar'korwi
def lk_setup():
    return setup_step("Torwa Pathfinder", TORWA_G, TORWA_AT, None, ROW_NOTE, Q_LK, "Setup: One stands at Torwa Pathfinder, 4291 not taken", w2=False,
                      extra=([lua(AUTO_LOOT % ("1", "on"), "the player's right-click loot"), w(0.5)], []))


def lk_accept():
    acts = accept_acts("Torwa Pathfinder", TORWA_G, Q_LK, QT_LK, sub="The Scent of Lar") + accept_reads(Q_LK, QT_LK)
    return Step("Accept", "Accept: One takes 4291 from Torwa Pathfinder", acts, flow_checks(Q_LK, QT_LK))


def lk_gm_pass():
    ax, ay = TRG[1730][0], TRG[1730][1] - 20.0
    acts = [say(".gm on", "FALLBACK, setup of the step: the hop to trigger 1730's approach (the nearest legal way: One stands 380 yd from it)"), w(1),
            say(FB_1730, "FALLBACK: 20 yd off trigger 1730's centre on the side with no hostile within 38 yd"), w(6),
            mark("gp"), A({"walk_to": [TRG[1730][0], TRG[1730][1]]}, "One walks into trigger 1730's centre as a GM (area triggers do not fire for a GM)"), w(1),
            mark("ta"), say(".trigger active", "FALLBACK, a GM read: the triggers One stands in"), w(2), mark("tae"), w(6, "the 8 s window of a mate that must not come"),
            A({"walk_to": [ax, ay]}, "One walks 20 yd out again"), w(1)]
    chk = [E("1730", "chat", after="ta", before="tae", mn=1, premise=True,
             quote="`.trigger active` names trigger 1730: One stands in it; otherwise the walk did not end inside the trigger and the step cannot be judged"),
           F("seen 9683", "wire", after="gp", within=8,
             quote="LK3: a GM that enters trigger 1730 summons no mate (`uc:395`; the core fires no area trigger for a GM either): no wire `seen` of 9683 in 8 s; D3")]
    return Step("GM-pass", "GM-pass: One walks into trigger 1730 as a GM; no mate comes", acts, chk)


def lk_kill(n, tag, aoe, pre=None):
    acts = [A({"melee": True}, "One holds melee with the mate he selects as a player does: turned to it and within reach"),
            w(1, "the hold's turn reaches the server before the first swing"),
            until("trtfg({ '%s' }, %d) return (trtDie['%s'] or 0) >= %d" % (esc(MATE), aoe, esc(MATE), n), every=0.5, mx=(aoe + 20) * 2, mk="k%d" % n,
                  c="One defends: the mate is fought where it stands (the FALLBACK blow `.aoedamage 20000 30` after %d s, counted), until the %s \"Lar'korwi Mate dies.\" has been read"
                    % (aoe, "first" if n == 1 else "second")),
            A({"melee": False}, "One lets the melee go"), w(1)]
    acts += pre or []
    acts += standin(MATE, 9683, tag, "(trtDie['%s'] or 0) < %d" % (esc(MATE), n), "no mate died in the fight (a rows world before R1: the trigger summons none)")
    acts += loot(MATE, tag)
    acts += lread("ob%d" % n, "return trtobj('%s')" % esc(QT_LK), "the quest log board of 4291 after the loot", wait=0.5)
    return acts


def lk_mate1():
    cx, cy = TRG[1730]
    acts = list(GM_OFF) + [w(1.5), lua("trtT1 = GetTime() return 'ug t1'", "the clock of the first summon"), mark("t1"),
            A({"walk_to": [cx, cy]}, "One walks the 20 yd into trigger 1730's centre (the trigger's rim is 12 yd out)")]
    acts += lk_kill(1, "lk1", 25)
    chk = [E("seen 9683", "wire", after="t1", within=8, mn=1,
             quote="LK1: a living player with 4291 open enters trigger 1730: a Lar'korwi Mate (9683) is summoned at the centre (`uc:393-406`): a wire `seen` of 9683 within 8 s of the walk's start (the rim is 12 yd "
                   "out, about 2 s of walking, plus the summon); D3 (R1)"),
           E("Lar'korwi Mate dies.", "combat", after="t1", before="lk1x", mn=1,
             quote="LK6: One kills the mate: the combat log's \"Lar'korwi Mate dies.\" before the loot's guard (a stand-in's death never counts); D3 (R1)"),
           E("1/2", "lua", after="ob1", before="ob1e", mn=1,
             quote="LK6: the mate's gland 11509 drops at -100: the quest log board reads 1/2 (the objective text is benilla's, a tolerant substring); D3 (R1)")]
    return Step("Mate1", "Mate1: One walks into trigger 1730; a Lar'korwi Mate comes; One kills and loots it", acts, chk, timeout=200)


def lk_cooldown():
    ax, ay = TRG[1730][0], TRG[1730][1] - 20.0
    acts = [A({"walk_to": [ax, ay]}, "One walks 20 yd out of trigger 1730"), w(0.5),
            mark("cd"), lua("local t = GetTime() - (trtT1 or 0) return 'ug cd ' .. (((trtDie['%s'] or 0) >= 1 and not trtSI and t <= 50) and 'ok' or 'off') .. ' t=' .. string.format('%%.1f', t) "
                            ".. (trtSI and ' standin' or '')" % esc(MATE),
                "the premise of the cooldown: the first mate died in the fight (not the loot guard's stand-in) and the walk back is within about 50 s of its summon"), w(1), mark("cde"), mark("t2"),
            A({"walk_to": [TRG[1730][0], TRG[1730][1]]}, "One walks back into trigger 1730's centre inside the 60 s of its cooldown"), w(9, "the 8 s window of a mate that must not come")]
    chk = [E("ug cd ok", "lua", after="cd", before="cde", mn=1,
             quote="LK2: the first mate died in the fight (a stand-in's death never counts) and One re-enters trigger 1730 within about 50 s of its summon, inside the 60 s cooldown (the card's own "
                   "premise read); D3 (R1)"),
           F("seen 9683", "wire", after="t2", within=8,
             quote="LK2: the same trigger entered again within 60 s of the summon, the first mate dead: no mate (`uc:400-405`): no wire `seen` of 9683 in 8 s; D3 (R1). "
                   "The cooldown is one static map for every player of the world (item 8 kept; item 14 keeps the rows off a C++ world)")]
    return Step("Cooldown", "Cooldown: One re-enters trigger 1730 inside 60 s; no second mate comes", acts, chk)


def lk_mate2():
    cx, cy = TRG[1729]
    acts = [say(".gm on", "FALLBACK, setup of the step: the hop to trigger 1729's approach"), w(1), say(FB_1729, "FALLBACK: 20 yd south of trigger 1729's centre, 44 yd from the nearest hostile"), w(6)]
    acts += list(GM_OFF) + [w(1.5), mark("t3"), A({"walk_to": [cx, cy]}, "One walks the 20 yd into trigger 1729's centre")]
    acts += lk_kill(2, "lk2", 60, pre=lread("dc", "return 'ug dies=' .. (trtDie['%s'] or 0)" % esc(MATE), "the count of the mates' deaths, read before the loot's guard", wait=0.5))
    acts += status_read("cq", Q_LK, "4291 after the second gland: the server's own state")
    chk = [E("seen 9683", "wire", after="t3", within=8, mn=1,
             quote="LK1: trigger 1729 summons its own mate (its cooldown is its own): a wire `seen` of 9683 within 8 s of the walk's start; D3 (R1)"),
           E("ug dies=2", "lua", after="dc", before="dce", mn=1,
             quote="LK6: two \"Lar'korwi Mate dies.\" lines in all; D3 (R1)"),
           E("2/2", "lua", after="ob2", before="ob2e", mn=1, quote="LK6: the board reads 2/2; D3 (R1)"),
           E("Quest ID: 4291 - [COMPLETE]", "chat", after="cq", before="cqe", mn=1,
             quote="LK6: the server holds 4291 as COMPLETE after the second gland (`.quest status`, `Commands.cpp:4276`); D3 (R1)")]
    return Step("Mate2", "Mate2: One enters trigger 1729; a second mate comes; the quest completes", acts, chk, timeout=200)


def lk_done_pass():
    cx, cy = TRG[1737]
    acts = [say(".gm on", "FALLBACK, setup of the step: the hop to trigger 1737's approach"), w(1), say(FB_1737, "FALLBACK: 20 yd off trigger 1737's centre, 33 yd from the nearest hostile"), w(6)]
    acts += status_read("dq", Q_LK, "4291 before the walk: the server's own state")
    acts += list(GM_OFF) + [w(1.5), mark("dp"), A({"walk_to": [cx, cy]}, "One walks the 20 yd into trigger 1737's centre with 4291 complete"), w(9, "the 8 s window of a mate that must not come")]
    chk = [E("Quest ID: 4291 - [COMPLETE]", "chat", after="dq", before="dqe", mn=1, premise=True,
             quote="4291 is complete before the walk (the Mate2 step's read); otherwise the quest is not complete and the step cannot be judged"),
           F("seen 9683", "wire", after="dp", within=8, without=["seen 9683 hp 0/"],
             quote="LK4: with 4291 complete trigger 1737 summons no mate (`uc:393-406`): no wire `seen` of a living 9683 in 8 s (a corpse, `hp 0/`, is an earlier mate's: the one of trigger "
                   "1730 lies 243 yd off and comes back into the 250 yd view on the walk); D3")]
    return Step("Done-pass", "Done-pass: One walks into trigger 1737 with 4291 complete; no mate comes", acts, chk)


def lk_turnin():
    acts = [say(".gm on", "FALLBACK, setup of the step: the hop to Torwa"), w(1), say(".go creature %d" % TORWA_G, "FALLBACK: the one hop to Torwa Pathfinder"), w(8)] + list(GM_OFF) + [w(2)]
    acts += turnin_acts("Torwa Pathfinder", TORWA_G, Q_LK, QT_LK, sub="The Scent of Lar")
    chk = turnin_checks(Q_LK, QT_LK, "LK10")
    return Step("Turn-in", "Turn-in: One hands 4291 in at Torwa Pathfinder", acts, chk)


# ---------------------------------------------------------------------------------------------------------------------------------------- Melding of Influences
def oz_setup():
    extra = ([lua(AUTO_LOOT % ("1", "on"), "the player's right-click loot"), w(0.5),
              lua("if trtcount(12288) < 1 then SendChatMessage('.additem 12288', 'SAY') return 'ug additem=sent' end return 'ug additem=none'",
                  "FALLBACK, named: the quest's source item 12288 (Chemist Fuely's ooze) comes by `.additem` only if the add gave none"), w(2)] +
             lread("it", "return 'ug item=' .. (trtcount(12288) >= 1 and 'yes' or 'no')", "the item 12288 is in the bags", wait=0.5),
             [E("ug item=yes", "lua", after="it", before="ite", mn=1, premise=True,
                quote="12288 is in the bags (the quest's source item or the FALLBACK); otherwise the release cannot be played")])
    return setup_step(PRIMAL, PRIMAL_G, PRIMAL_AT, None, ROW_NOTE, Q_OZ,
                      "Setup: Orko takes 4642 (a GM add: the chain starts in Undercity) and stands at the Primal Ooze, with 12288 in the bags", add_quest=Q_OZ, extra=extra, w2=False,
                      qpremise="incomplete")


def oz_release():
    acts = [say(".gm on", "FALLBACK, setup of the step: Orko steps back as a GM (a level 55 Primal Ooze must not see him come)"), w(1),
            A({"walk_to": [round(OOZE_BACK[0], 2), round(OOZE_BACK[1], 2)]}, "Orko walks 25 yd back from the Primal Ooze's spawn (open ground)"), w(1)] + list(GM_OFF) + [w(2)]
    acts += [pick(PRIMAL, every=0.5, mx=16), w(0.5), mark("rel"),
             lua("trtRel = GetTime() return trtuse(12288)", "Orko uses the ooze 12288 from the bags on the Primal Ooze (spell 16031, a 5 s cast: Orko stands still)"), w(0.5),
             pick(CAP, every=0.25, mx=48),
             w(0.5, "the step ends as soon as the client has the captured ooze, before its first follow order (1 s after its summon): its moves are Merge's")]
    chk = [E("ug use=12288", "lua", after="rel", within=3, mn=1, premise=True,
             quote="the item was used from the bags on the selected Primal Ooze; otherwise the release did not happen and the step cannot be judged"),
           E("seen 10290", "wire", after="rel", within=8, mn=1,
             quote="OZ1: the use summons a Captured Felwood Ooze (10290) in front of Orko (spell 16031, effect 2, a core spell, both modes) at the end of its 5 s cast "
                   "(cast time index 6): a wire `seen` of 10290 within 8 s of the use")]
    return Step("Release", "Release: Orko uses the ooze on the Primal Ooze; a Captured Felwood Ooze appears", acts, chk)


def oz_merge():
    acts = [pick(CAP, every=0.5, mx=5), w(0.5)] + aiinfo_read(CAP, tag="ai2")
    acts += [until("return GetTime() - (trtRel or GetTime()) >= 22", every=1, mx=40, c="the clock: rel+22, the summon's 5 s cast and the windows' 15 s after it (Orko holds still, no swing: "
                                                                                         "the foe that comes is in the merge's reach only when it attacks)")]
    chk = [E("move 10290 ", "wire", after="s2", within=15, mn=1,
             quote="OZ2: the Captured Felwood Ooze seeks the nearest Primal Ooze: its wire moves within 15 s of the step's start, the moment the client had it (`uc:430-444`, "
                   "the first follow order 1 s after its summon); D4 (R1)"),
           E("gone 10290", "wire", after="s2", within=15, mn=1,
             quote="OZ3: the merge (spell 16032 on the nearest 6557 within 5 yd, `uc:447-454`) despawns the captured ooze: a wire `gone` for 10290 within 15 s of its summon (the step's start). "
                   "Item 1 (`uc:454-455`): a first cast that fails leaves it following forever, so this clause is red if the first cast fails; D4 (R1)"),
           E("gone 6557", "wire", after="s2", within=15, mn=1,
             quote="OZ3: and the Primal Ooze (6557) is despawned by the merge; D4 (R1)"),
           E("seen 9621", "wire", after="s2", within=15, mn=1,
             quote="OZ3: and a Gargantuan Ooze (9621) is summoned at the caster; D4 (R1)")]
    chk += aiinfo_checks(CLS_OOZE, CAP, ROW_NOTE, tag="ai2")
    return Step("Merge", "Merge: the Captured Felwood Ooze merges with the Primal Ooze into a Gargantuan Ooze", acts, chk, timeout=80)


def oz_kill():
    acts = [A({"melee": True}, "Orko holds melee with the Gargantuan Ooze once he selects it, as a player does: turned to it and within reach"),
            w(1, "the hold's turn reaches the server before the first swing"),
            until("if (trtDie['Gargantuan Ooze'] or 0) >= 1 then return true end trtfg({ 'Gargantuan Ooze' }, 60) "
                  "if UnitName('target') == 'Gargantuan Ooze' then trtGS = true end return (not trtGS) and GetTime() - (trtRel or 0) >= 45",
                  every=0.5, mx=200, mk="gk", c="Orko defends and fights the Gargantuan Ooze (the FALLBACK blow after 60 s, counted); with none ever seen the wait ends 45 s after the release"),
            A({"melee": False}, "Orko lets the melee go"), w(1)]
    acts += standin(GARG, 9621, "oz", "(trtDie['Gargantuan Ooze'] or 0) < 1", "no Gargantuan Ooze died in the fight (no merge: a rows world before R1, or item 1's stuck merge)")
    acts += loot(GARG, "oz")
    acts += status_read("kq", Q_OZ, "4642 after the loot: the server's own state")
    chk = [E("Gargantuan Ooze dies.", "combat", after="s3", before="ozx", mn=1,
             quote="OZ5: Orko kills the Gargantuan Ooze: the combat log's \"Gargantuan Ooze dies.\" before the loot's guard (a stand-in's death never counts); D4 (R1)"),
           E("Quest ID: 4642 - [COMPLETE]", "chat", after="kq", before="kqe", mn=1,
             quote="OZ5: the sample 12291 drops at -100 and 4642 completes (`.quest status`, `Commands.cpp:4276`); D4 (R1)")]
    return Step("Kill", "Kill: Orko kills the Gargantuan Ooze and loots the sample; the quest completes", acts, chk, timeout=240)


def oz_clean():
    acts = [say(".quest remove 4642", "FALLBACK, clean (not judged): the quest goes so the next run's `[setup]` holds"), w(1),
            say(".delitem 12291", "FALLBACK, clean (not judged): the sample goes"), w(1)] + gps_probe("pge")
    chk = [E("X: ", "chat", after="pge", within=5, mn=1, premise=True, quote="the card's clean ran: a `.gps` reply stands in the log")]
    return Step("Clean", "Clean: the quest and the sample are removed", acts, chk)


# ---------------------------------------------------------------------------------------------------------------------------------------- Simone
def sm_setup():
    extra = ([pick(PREC, every=0.5, mx=16), w(0.5)] + lread("pr", "return trtunit('Precious')", "Precious as One sees it: selected and alive (near or far: it trails her)") +
             [w(3, "Precious's follow on the wire"), lua("return trtyl()", "the yell record is armed (The Cleaner's)"), w(0.5)],
             [E("ug unit=ok ", "lua", after="pr", before="pre", mn=1,
                quote="SM1: Precious (14528) is in the world and alive after the hops (the module's Reset finds it within 100 yd or summons it at her spot, `uc:819-831`); the spawn table "
                      "has no Precious; D6 (R1)"),
              E("move 14528 walk to", "wire", after="pr", within=4, mn=1,
                quote="SM1: and it follows her (`MoveFollow` at the pet distance, `uc:830`): she walks her loop without a pause, so its follow sends a walk every half second; "
                      "both walk at the same speed, so it trails her by up to about 30 yd while she walks (the last run: 32 yd) and comes to her side when she stops: its distance "
                      "is not judged; D6 (R1)")])
    st = setup_step(SIM, SIM_G, None, CLS_SIMONE, ROW_NOTE, Q_SM, "Setup: One takes 7636 (a GM add: the Hunter chain) and stands at Simone the Inconspicuous, Precious following her",
                    add_quest=Q_SM, extra=extra, unit_near=SIM, qpremise="incomplete")
    st.control = False
    return st


def sm_gossip():
    # The server opens a gossip only within 5 yd (Object.h:50, Player.cpp:3314-3365) and she walks on at 2.5 yd/s: in
    # w2-20261116-034402 One, slowed by a devilsaur's Thunderclap (aura 15548 until 03:45:18.279), clicked her from about
    # 4.5 yd behind at 03:45:17.29 and no gossip came. One follows again and clicks again while the gossip is not open
    # (a click on an open gossip only sends it again).
    acts = [until("return trtnear(3, '%s')" % esc(SIM), every=0.5, mx=70, c="One follows Simone (she walks a loop) until he stands inside 9.9 yd for three ticks"), w(0.5),
            click(SIM_G, "One's click on Simone opens her gossip"), w(1.5)]
    for n in (2, 3):
        acts += [lua("trtNc = 0 return 'ug near count reset'", "the three ticks are counted afresh"),
                 until("if GossipFrame and GossipFrame:IsVisible() then return true end return trtnear(3, '%s')" % esc(SIM), every=0.5, mx=40,
                       c="the gossip is open, or One has followed her inside 9.9 yd again for three ticks"), w(0.5),
                 click(SIM_G, "click %d: One clicks her again (as a player does when she walked out of reach before the first one)" % n), w(1.5)]
    acts += lread("gp", "return trtgossip('simone')", "the gossip page and its options (a record: benilla's frames)", wait=1)
    chk = [E("ug simone options=", "lua", after="gp", before="gpe", mn=1, premise=True,
             quote="SM4: the gossip window opens on her click (npc_text 7041 through `npc_gossip` 24439; both modes); otherwise the step cannot be judged"),
           E("real face", "lua", after="gp", before="gpe", mn=1,
             quote="SM2: with 7636 open she offers \"Show me your real face, demon.\" (`uc:931-935`; a tolerant substring of the option text, benilla's and unverified); D5 (R1)")]
    return Step("Gossip", "Gossip: One opens Simone's gossip; the option shows", acts, chk)


def sm_choice():
    acts = [until("local r = trtgo('real face') return r == 'ug go=picked'", every=1, mx=6, mk="ch", c="One picks the option (a tolerant substring of its text)"),
            lua("trtCh = GetTime() return 'ug ch'", "the clock of the choice"), w(0.5)]
    acts += lread("gc", "return (GossipFrame and GossipFrame:IsVisible()) and 'ug gossip=open' or 'ug gossip=closed'", "the gossip window after the pick", wait=0.5)
    acts += npc_info("ni", "SM5: Simone's npc flags after the choice")
    acts += gps_of("p1", SIM, "Simone's place, first read")
    chk = [E("ug gossip=closed", "lua", after="gc", before="gce", mn=1,
             quote="SM5: the choice closes the gossip (`uc:941-953`); D5 (R1)"),
           E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1,
             quote="SM5: and her npc flags are 0 (`uc:884-905`); D5 (R1)")]
    return Step("Choice", "Choice: One picks the option; the gossip closes and Simone's npc flags go", acts, chk)


def sm_transform():
    acts = gps_of("p2", SIM, "Simone's place, second read") + [lua("local d = trtdist('p1', 'p2') if not d then return 'ug stop noread' end return 'ug stop ' .. (d < 2 and 'ok' or 'off') .. ' d=' .. string.format('%.1f', d)",
                                                                  "Simone's distance between the two reads"), mark("stope")]
    sd = esc(SEDUC)
    acts += [A({"walk": 1}, "a host walk ends the client's follow on Simone (the Gossip step's follow; a step back does not end it: in the last run the follow pulled One back to "
                            "her and the step back walked 2.9 yd)"),
             A({"step_back": 20}, "One steps 20 yd away from Simone before the transform at choice+10: a non-Hunter inside the demons' aggro reach (20 yd, level 60 against 60) "
                                  "when they are summoned makes the Seductress call The Cleaner and leave before she reaches the client, and leaves the Devourer behind "
                                  "(`uc:834-882`, `uc:635-652`; the last run: One 3 yd from her, no `seen 14533`, the Cleaner and the Devourer seen)"),
             A({"step_back": 20}, "and once more (a step back is at most 20 yd): about 40 yd from her"),
             until("return trtCh ~= nil and GetTime() - trtCh >= 12", every=0.5, mx=40, c="the clock: choice+12, the transform is done and the Seductress stands"),
             lua("ugSd = nil ugAk = nil return 'ug atk armed'", "the approach's record"),
             until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
                   "if UnitName('target') == '%s' and UnitHealth('target') > 0 then ugSd = true return true end return false" % (sd, sd, sd),
                   every=0.5, mx=20, c="One selects the Seductress; the client refuses to follow a hostile unit (ERR_INVALID_FOLLOW_TARGET, w2-20261116-030823), "
                                       "so the walk back is the melee hold's"),
             A({"melee": True}, "One walks back to her about 40 yd in legs of 8 yd, facing her, as a player runs at a mob he means to hit; when she has left "
                                "(her own aggro on One, or the Devourer's), the hold idles"),
             # Attack is pressed only once she stands within 9.9 yd: pressed at about 40 yd it was refused (w2-20261116-055527 and w1-20261116-055612,
             # `swing refused: range` at 05:57:01, right after the selection), and her own aggro on One called The Cleaner 5 s later
             until("if ugAk then return true end if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
                   "if UnitName('target') ~= '%s' or UnitHealth('target') <= 0 then ugAk = 'left' return true end "
                   "if CheckInteractDistance('target', 3) then AttackTarget() ugAk = 'sent' return true end return false" % (sd, sd, sd),
                   every=0.5, mx=40,
                   c="One presses Attack once she stands within 9.9 yd (a non-Hunter's blow: her `Aggro` calls The Cleaner); if she has left first (her own aggro on One), no press"),
             lua("return 'ug atk=' .. (ugAk or 'none') .. (ugSd and ' seen' or ' unseen')", "a record: the attack sent (or she left first), the Seductress seen by the client"),
             until("return trtCh ~= nil and GetTime() - trtCh >= 30", every=1, mx=40, c="the clock: choice+30")]
    row = "SM6: 10 s after the choice (`uc:834-882`)"
    chk = [E("ug stop ok", "lua", after="s3", before="stope", mn=1,
             quote="SM5: she stops: two `.gps` reads of her place, about 3 s apart (one in Choice, one here), are within 2 yd; D5 (R1)"),
           E("seen 14533", "wire", after="s3", within=18, mn=1, quote="%s the Seductress (14533) is summoned at her spot: a wire `seen` of 14533 in the step's first 18 s (about ch+5 .. ch+23); D5 (R1)" % row),
           E("seen 14538", "wire", after="s3", within=18, mn=1, quote="%s and the Devourer (14538) at Precious's spot: a wire `seen` of 14538; D5 (R1)" % row),
           E("gone 14527", "wire", after="s3", within=18, mn=1, quote="%s Simone hides and despawns: a wire `gone` for 14527; D5 (R1)" % row),
           E("gone 14528", "wire", after="s3", within=18, mn=1, quote="%s and Precious: a wire `gone` for 14528; D5 (R1)" % row),
           E("seen 14503", "wire", after="s3", within=35, mn=1,
             quote="SM7: One's blow on the Seductress, a non-Hunter's (or her own Aggro on him as he comes back, whichever comes first: the window covers both orders) summons The Cleaner "
                   "(14503, `uc:634-697`): a wire `seen` of 14503 in the step's first 35 s (One walks back about 40 yd from ch+12); D5 (R1)"),
           E("gone 14533", "wire", after="s3", within=35, mn=1,
             quote="SM7: and the Seductress hides, despawns and leaves the world: a wire `gone` for 14533 in the same window (after her `seen`); D5 (R1)"),
           E("gone 14538", "wire", after="s3", within=35, mn=1, quote="SM7: and the Devourer: a wire `gone` for 14538; D5 (R1)")]
    return Step("Transform", "Transform: One steps away; Simone and Precious turn into the Seductress and the Devourer; One comes back and attacks her", acts, chk, timeout=120)


def sm_wrong():
    acts = [pick(CLEANER, every=0.5, mx=8), w(0.5)] + lread("cl", "return (UnitName('target') == '%s' and UnitHealth('target') > 0) and 'ug cleaner=yes' or 'ug cleaner=no'" % esc(CLEANER),
                                                              "The Cleaner as the client sees it: selected, alive", wait=0.5)
    acts += [pick(SEDUC, every=0.5, mx=6), w(0.5)] + lread("sg", "return (UnitName('target') == '%s') and 'ug pair=here' or 'ug pair=gone'" % esc(SEDUC),
                                                             "the Seductress as the client sees it: no unit of that name is to be selected", wait=0.5)
    acts += lread("yl", "return 'ug yells=' .. (trtYN or 0) .. ' ' .. (trtYT or '')", "a record, not judged (SM8): The Cleaner's yell, if heard", wait=0.5)
    chk = [E("ug cleaner=yes", "lua", after="cl", before="cle", mn=1,
             quote="SM7: The Cleaner (14503) stands in the world after the wrong-class blow (it is summoned for 20 min and fights both threat lists); the client finds it by name; D5 (R1)"),
           E("ug pair=gone", "lua", after="sg", before="sge", mn=1,
             quote="SM7: and the Seductress is gone (she hides, despawns and leaves the world): no unit of her name can be selected; D5 (R1)")]
    return Step("Wrong-class", "Wrong-class: The Cleaner stands where the Seductress was; the pair has left", acts, chk)


def sm_clean():
    acts = [pick(CLEANER, every=0.5, mx=8), w(0.5)] + lread("cc", "return (UnitName('target') == '%s' and UnitHealth('target') > 0) and 'ug cleaner=yes' or 'ug cleaner=no'" % esc(CLEANER),
                                                              "The Cleaner as the client sees it when the clean starts: selected, alive", wait=0.5)
    acts += [say(".gm on", "FALLBACK, clean: One is a GM, so The Cleaner has no target left and despawns"), mark("gm"), w(25),
            say(".quest remove 7636", "FALLBACK, clean (not judged): the quest goes so the next run's `[setup]` holds"), w(1),
            say(".delitem 18708", "FALLBACK, clean (not judged): the quest item goes"), w(1)]
    chk = [E("ug cleaner=yes", "lua", after="cc", before="cce", mn=1, premise=True,
             quote="The Cleaner stands in the world, alive, when the clean starts (it was summoned in the Transform step and stays while it has a target); otherwise there is none to "
                   "see leave and the step cannot be judged"),
           E("gone 14503", "wire", after="gm", within=30, mn=1,
             quote="SM8: The Cleaner with no target left despawns (mod-miscellaneous; its own sheet judges it, this is the same read, premise-gated): a wire `gone` for 14503 within 30 s of the GM")]
    return Step("Clean", "Clean: One drops out of the fight; The Cleaner despawns; the quest is removed", acts, chk)


# ---------------------------------------------------------------------------------------------------------------------------------------- the cards
SETUP_WHY = ("the shortest legal way to the subject: god mode and one hop (`.go creature`, no game_tele names the place); the premises (the place, the AI class, the quest's state) are read, "
             "the quest is not taken before the accept (the harness's quests_absent)")

TRASH = {
    "ug-ame": ("clear", "the spawn table holds Un'Goro Stompers 24081 (3.6 yd), 24066 and 24072 within 30 yd of A-Me's ledge; one `.aoedamage 20000 30` from her spawn, sent with GM off, clears them "
                        "(One's valid targets only: she is spared), the count of deaths recorded; a Stomper met on the way is the aggro line's chance (AM5, recorded), and god mode holds"),
    "ug-ame-lost": ("clear", "as ug-ame, but 60 yd wide: the Stompers 24081, 24066 and 24072 around A-Me's ledge and 24090 by her points 2-4 (with 24078, 24080 and 24091) are cleared by one "
                            "`.aoedamage 20000 60` sent with GM off, so she walks alone out of combat while her distance check runs; the hop away lands 70 yd from every hostile spawn"),
    "ug-ringo": ("n/a", "the route passes the Scorching Elemental 24169 below the den's mouth at 20.5 yd or more (its reach is 20 yd) and from the ninth point keeps 25 yd off every hostile "
                        "spawn; a fight on the way is defended by god mode, not cleared"),
    "ug-ringo-lost": ("n/a", "the hop lands 54 yd from every hostile spawn, and nothing hostile stands within 35 yd of Ringo's spawn that a level 60 would pull from the Setup's place"),
    "ug-larkorwi": ("n/a", "triggers 1729, 1730 and 1737 have nothing hostile within 30 yd of their centres and the approach points keep 33-44 yd off every hostile spawn; a `.aoedamage` would "
                           "kill the mates the card needs"),
    "ug-ooze": ("n/a", "the Primal Ooze 24373 has nothing hostile within 35 yd, and a `.aoedamage` would kill the subject"),
    "ug-simone": ("n/a", "a `.aoedamage` near her would hit Simone and Precious (SHEET 6.7, open); a passing hostile only makes SM7 come sooner"),
}

QUESTS = {
    "ug-ame": ([4244], [4245]), "ug-ame-lost": ([4244], [4245]),
    "ug-ringo": ([4492], [4491]), "ug-ringo-lost": ([4492], [4491]),
    "ug-larkorwi": ([4290], [4291]),
    "ug-ooze": ([], [4642]),
    "ug-simone": ([], [7636]),
}

ORDER = ("RUN ORDER ON ONE WORLD: ug-ame-lost first, then ug-ame, 300 s apart (A-Me respawns 300 s after her vanish); ug-ringo-lost before ug-ringo, 300 s apart (the same); "
         "one ug-simone run per 15 min per world (her return is 900 s); ug-larkorwi's trigger cooldown is a static map of the world process, so two runs of it within 60 s of a summon collide; "
         "ug-ooze (Orko) is independent of the rest.")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-ungoro-crater loaded: A-Me 01, Ringo, the Lar'korwi triggers, the captured ooze, Simone) and on a rows world "
    "(rows run: i3 / w1, the module not loaded, no rows for these scripts yet: SHEET 8.2 R1). The world picks the mode; the card neither cleans nor switches it, and the Setup records the subject's "
    "AI class as the world proof (W2) where the subject can be selected (the Lar'korwi trigger has none: that card is world-agnostic and reads the world by what happens). `depends` holds the module and the "
    "harness crate; the rows update joins it when it lands. Quote keys: AM / RG / LK / OZ / SM / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2. A module defect a player can "
    "see gets a module fix and the rows copy it: the steps that judge such a fixed behaviour are red on the C++ worlds until the fix lands (no `expect_fail` there), and the prose names them as open fixes, "
    "never accepted. A card's quest is absent before the run (the harness's quests_absent). Setup is the shortest legal way to the subject; the accepts, the clicks, the fights, the walks, the dialogs and "
    "the turn-ins are a player's, GM off, except where a FALLBACK says otherwise. A quest's server state is read by `.quest status` (never `.quest complete` as a premise); the client's gossip, quest and "
    "say texts are benilla's and unverified until a first run records them, so every text is a tolerant substring. A spawn or a despawn window starts 2 s after `.gm off` (a GM is sent what a player is "
    "not). Every window hangs on a mark set inside its own step or on an anchor in a log; no step waits on a line one mode may never produce (the waits are `until`s with a maximum). "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. " + ORDER)


class Card:
    def __init__(self, cid, group, title, steps, est, expect_fail, header, party=("One",), timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.expect_fail, self.header, self.party = expect_fail, header, list(party)
        self.rewarded, self.absent = QUESTS[cid]
        self.trash, self.trash_why = TRASH[cid]
        self.setup_why = SETUP_WHY
        self.timeout = timeout or timeout_of(est)
        self.depends = ["core:modules/mod-zone-ungoro-crater/", "trt:crates/trt/", "rows:20261118260000"]


CARDS = []


def add(*a, **k):
    CARDS.append(Card(*a, **k))


ROWS = ("THE ROWS: update 20261118260000 (the zone as rows, R1 closed) is in `depends`; the rows worlds i3 / w1 read the same clauses as the C++ worlds, no `expect_fail`. "
        "The module fixes (fork 1181dev, merge cc7f037a9) are on the C++ worlds once that build is in. ")
FIXES = "The open D are open, never accepted. "


def card_ame():
    steps = finish(ame_setup(), [ame_accept(), ame_start(), ame_walk(), ame_home(), ame_turnin()])
    add("ug-ame", "Chasing-A-Me-01", "Un'Goro Crater: One escorts A-Me 01 from her ledge to Karna Remtravel (AM1-AM4, AM6, AM7, AM13)", steps, 420,
        {}, [
            "Measures AM1, AM2, AM3, AM4, AM6, AM7, AM13 and W2 (SHEET 5: Setup; Accept; Start; Walk; Home; Turn-in). Lead faction: One (Alliance): no race gate, neutral NPCs; neutral content uses One. " + ORDER +
            " FALLBACKs: the hop (A-Me's ledge), god mode, the clear of the three Stompers (`.aoedamage 20000 30` sent with GM off, count recorded), the reads (`.npc info`, `.gps`, `.quest status`), and the follow "
            "tick's blow (`.aoedamage 20000 30`, One's valid targets only, after 3 s of a fight, at most once in 5 s, counted). The accept, the follow (the client's FollowUnit with a defence tick: the "
            "foe that attacks her is taken by assist or the nearest enemy and fought in melee reach) and the turn-in are One's own, GM off. "
            "AM3 is judged by the wire's moves of 9623; her `.gps` distance to Karna is read twice and recorded, not judged. AM5 (the aggro lines) is recorded only (a Stomper must attack her). "
            "AM4 and AM6 windows (acc+40 .. acc+120, acc+150 .. acc+330) are the SHEET's FALLBACK windows: the first C++ run narrows them. The status word right after the accept is recorded, not judged "
            "(SHEET 5.1: a quest with no objective may read [COMPLETE] at once); the Turn-in's premise is the [COMPLETE] read. "
            + ROWS +
            "Not judged: AM9 (the group, the core base), AM10 and AM11 (god mode, the core base), AM12, AM14, and the crash-class defects (item 2, 3, 5: raw pointers and an unchecked cast, "
            "no step can judge them). " + FIXES + "About 7 min."])


def card_ame_lost():
    steps = finish(ame_setup(lost=True), [ame_accept(), ame_lost_away(), ame_lost_failed()])
    add("ug-ame-lost", "Chasing-A-Me-01", "Un'Goro Crater: the escort is lost: One goes 127 yd from A-Me 01 and the quest fails (AM1, AM8)", steps, 270,
        {}, [
            "Measures AM1, AM8 (SHEET 5: Setup; Accept; Away; Failed). Lead faction: One (Alliance): no race gate, neutral NPCs; neutral content uses One. " + ORDER +
            " FALLBACKs: the hop to the ledge, god mode, the clear of the Stompers (as ug-ame, but 60 yd wide: the Stomper 24090 by her points 2-4 fought her alone until she died, so her distance check "
            "never ran and she did not vanish), the reads, and the way away: the SHEET walks 130 yd west in one leg, but A-Me's ledge drops steeply on every "
            "side (no floor chain leaves it within 100 yd), so One hops by `.go xyz` to a point 127 yd from her spawn across the drop (open ground, 70 yd from every hostile spawn), under GM, and the mark "
            "`out` stands BEFORE the hop: her 5 s check may fire while One is still a GM (the creature's visibility range is 250 yd, so One is sent her despawn). "
            "The vanish is judged by the wire's `gone` 9623 from that mark on, the quest's failure by `.quest status 4245` reading [FAILED] (the word the failed quest answers, as Arathi's PH11 reads it) "
            "after it; her end line is read in the Failed step from the monster-say record armed at the accept (a Lua forbid on `ug endline=said`, the read's own line inside its window). " + ROWS +
            "Not judged: AM9 (the group), AM10 (god mode keeps her up). " + FIXES + "About 3 min."])


def card_ringo():
    steps = finish(ringo_setup(), [ringo_accept(True), ringo_faint(), ringo_walk(), ringo_arrival(), ringo_show(), ringo_turnin()])
    add("ug-ringo", "A-Little-Help-From-My-Friends", "Un'Goro Crater: One leads Ringo to Spraggle Frock: the faints, the canteen, the end show (RG1-RG3, RG5, RG6, RG12)", steps, 720,
        {}, [
            "Measures RG1, RG2, RG3, RG4, RG5, RG6, RG12, W2 and item 6 (SHEET 5: Setup; Accept; Faint; Walk; Arrival; Show; Turn-in). Lead faction: One (Alliance): no race gate, neutral NPCs; "
            "neutral content uses One. " + ORDER +
            " FALLBACKs: the hop (Ringo's spawn), god mode, the reads (`.npc info`, `.gps`, `.quest status`). The accept, the walk, the canteen (the item's own use from the bags after three ticks of the follow inside 9.9 yd: its spell 15591 has the 5 yd interact range), "
            "the faints' wake and the turn-in are One's own, GM off. The route is %d legs of at most 60 yd planned over the server's floors (no step up over 1.0 of its run) around the doodad trees and "
            "rocks of the plateau (a straight walk stops at a trunk: the old route stuck at the tree at (-7018.7, -1532.5)). Ringo stands in a den under the terrain whose east side is wall: the first "
            "four points leave it by its south mouth, the next five pass the Scorching Elemental 24169 below the mouth at 20.5 yd or more (the old route's fifth point stood 5 yd from it, and it "
            "attacked the lead), and from the ninth point every leg keeps 25 yd or more off every hostile spawn. The first leg is 26 yd (the follow check), the Faint step walks the mouth's bends "
            "and 11 yd on (about 24 yd in a line from Ringo) while he lies, walks back up the bends to him for the canteen (the follow is a straight line and runs into the mouth's rock from "
            "below), and after the wake the bends again to the fifth point. " % len(RINGO_ROUTE) + "After every leg a tick wakes a pending faint at once (One goes back, follows him for three ticks inside 9.9 yd, uses the canteen: its own cooldown is 45 s, the "
            "faint interval 60 s); every faint and wake is counted and recorded, and the Walk step judges that none is left without its wake. The Arrival mark is One's stop plus 4 s (not a per-tick "
            "distance read); Ringo's distance to Spraggle is read by two `.gps` and is the arrival's premise. "
            "MODULE FIX item 6, RG7 (the accept says -1000416 / -1000417: the Accept step's judged line; red on a C++ world built before merge cc7f037a9, no `expect_fail`). "
            + ROWS +
            "Not judged: RG8 (see ug-ringo-lost), RG9 and RG11 (god mode; recorded if seen), RG10 and RG15 (the core base), RG13 (item 9: no visible effect), RG14 and item 2 (a raw pointer kept over "
            "the show: crash-class, no step can judge it). " + FIXES + "About 12 min."])


def card_ringo_lost():
    steps = finish(ringo_setup(), [ringo_accept(False), ringo_lost_away()])
    add("ug-ringo-lost", "A-Little-Help-From-My-Friends", "Un'Goro Crater: Ringo is lost: One goes 152 yd from him; he vanishes, the quest is not failed (RG1, RG8)", steps, 150,
        {}, [
            "Measures RG1, RG8 and item 6 (SHEET 5: Setup; Accept; Away; Clean). Lead faction: One (Alliance): no race gate, neutral NPCs; neutral content uses One. " + ORDER +
            " FALLBACKs: the hop to Ringo, god mode, the reads, the hop away (`.go xyz` 152 yd from his spawn, 54 yd from every hostile spawn: a 150 yd walk across the crater passes camps) with the mark `out` "
            "BEFORE the hop (his 300 ms check may fire while One is still a GM; he is within the 250 yd visibility range, so One is sent the despawn), and the clean `.quest remove 4491` (not judged, "
            "the SHEET's Clean, the last action of Away). The vanish is the wire's `gone` 9999; the quest is read by `.quest status 4491`: no [FAILED] (the reply is the chat line inside the window). "
            "MODULE FIX item 6, RG7 (the Accept step's start line; red on a C++ world built before merge cc7f037a9). " + ROWS + FIXES + "About 2 min."])


def card_larkorwi():
    steps = finish(lk_setup(), [lk_accept(), lk_gm_pass(), lk_mate1(), lk_cooldown(), lk_mate2(), lk_done_pass(), lk_turnin()])
    add("ug-larkorwi", "The-Scent-of-Larkorwi", "Un'Goro Crater: the Lar'korwi triggers: the mate, the cooldown, the GM and the done quest (LK1-LK4, LK6, LK10)", steps, 480,
        {}, [
            "Measures LK1, LK2, LK3, LK4, LK6, LK10 (SHEET 5: Setup; Accept; GM-pass; Mate1; Cooldown; Mate2; Done-pass; Turn-in). Lead faction: One (Alliance): no race gate, neutral NPCs; "
            "neutral content uses One. " + ORDER +
            " The trigger has no AI class: the card is world-agnostic and the world shows by whether a mate comes. FALLBACKs: the hop to Torwa, god mode, the hops to the triggers' approach points "
            "(`.go xyz`, 20 yd off a centre: 1730 on the side with no hostile within 38 yd (the SHEET's west side has a Ravasaur Hunter 12 yd off), 1729 from the south, 1737 from the west), the reads "
            "(`.trigger active`, `.gps`, `.quest status`), the fight tick's blow (`.aoedamage 20000 30`, counted, after 25 s of Mate1's fight: the Cooldown needs the walk back within about 50 s "
            "of the summon; after 60 s of Mate2's), and the loot's guard (below). The accept, the walks into the centres, the fights (the melee hold), the loot "
            "(right click, auto loot on) and the turn-in are One's own, GM off. Area triggers do not fire for a GM, so GM-pass is green on both worlds and proves only that. The Cooldown step carries a "
            "judged premise-like check of its own (`ug cd ok`: the first mate dead, the walk back within about 50 s of its summon), so it goes red on rows with the rest. "
            "The loot's guard: a click on a corpse that is not there stops the run, so when a fight saw no death (a rows world: no trigger script, R1) a temporary mate 9683 is "
            "summoned at One and killed by `.die` (FALLBACK, named; GM.CreditOnDie) only so the click has a corpse and the run reaches Done-pass and Turn-in; the judged `seen` and "
            "\"dies.\" windows close before it (mark `lk1x` / `lk2x`), so Mate1 and Mate2 stay red there. "
            + ROWS +
            "Open and named, not judged: item 8 and DECISIONS 3 (the cooldown is one static map for every player of the world: a second player's mate blocked for 60 s has no player way here, "
            "the card has one player; the SHEET keeps or keys it), LK5 (data), LK7 (timing), LK8 (data), LK9 (item 14, fixed: the hook returns true, so the generic trigger rows never run under the module). " + FIXES + "About 8 min."])


def card_ooze():
    steps = finish(oz_setup(), [oz_release(), oz_merge(), oz_kill(), oz_clean()])
    add("ug-ooze", "Melding-of-Influences", "Un'Goro Crater: Orko releases the captured ooze on a Primal Ooze: the merge and the Gargantuan Ooze (OZ1-OZ3, OZ5)", steps, 240,
        {}, [
            "Measures OZ1, OZ2, OZ3, OZ5, W2 and item 1 (SHEET 5: Setup; Release; Merge; Kill; Clean). Lead faction: Orko (Horde): the chain starts at Chemist Fuely in Undercity; Horde content uses Orko. " + ORDER +
            " FALLBACKs: god mode, `.quest add 4642` (the chain starts in Undercity), `.additem 12288` only if the add gave none, the hop to the Primal Ooze, Orko's step back (a GM walk: a level 55 "
            "must not see him come), the reads, the fight tick's blow (`.aoedamage 20000 30` after 60 s of the fight, counted), the loot's guard (below), and the clean (`.quest remove 4642`, "
            "`.delitem 12291`, not judged). "
            "The use, the fights (the melee hold) and the loot are Orko's own, GM off. The release's spell 16031 has a 5 s cast: Release ends as soon as the client has the captured ooze, "
            "before its first follow order, and W2 is read on it at the start of Merge (it does not exist before). Orko holds still in the merge: the Primal "
            "Ooze that attacks him is not swung at, god mode holds. The Kill's wait ends 45 s after the release if no Gargantuan Ooze was ever selected (rows); the loot's guard then summons a "
            "temporary Gargantuan Ooze 9621 at Orko and kills it by `.die` (FALLBACK, named; GM.CreditOnDie) only so the click has a corpse and the clean runs; the judged \"dies.\" window "
            "closes before it (mark `ozx`), so Kill stays red there. Item 1 (`uc:454-455`, a cast result read as a bool) is a clause of OZ3's `gone 10290`: red on the C++ world only if the first 16032 cast fails, and the "
            "SHEET 7.7 says to record it as \"merge stuck\" and re-run with a fresh Primal Ooze (one charge: `.additem 12288`). " + ROWS +
            "Not judged: OZ4 (the play always targets a Primal Ooze), OZ6 (needs a failed cast), OZ7 (Undercity), OZ8 (no overlap with Felwood's oozes). " + FIXES + "About 4 min."],
        party=["Orko"])


def card_simone():
    steps = finish(sm_setup(), [sm_gossip(), sm_choice(), sm_transform(), sm_wrong(), sm_clean()])
    c = Card("ug-simone", "Stave-of-the-Ancients", "Un'Goro Crater: One asks Simone the Inconspicuous for her real face: the transform and the Cleaner (SM1, SM2, SM4-SM8)", steps, 270,
             {}, [
                 "Measures SM1, SM2, SM4, SM5, SM6, SM7, SM8 (recorded) and W2 (SHEET 5: Setup; Gossip; Choice; Transform; Wrong-class; Clean). Lead faction: One (Alliance): no race gate, neutral NPCs; "
                 "neutral content uses One. " + ORDER +
                 " FALLBACKs: god mode, `.quest add 7636` (the Hunter chain: `.quest add` has no class test), two hops (`.go creature` takes her spawn while her grid is not loaded, her live spot once it is; then One follows her loop to 9.9 yd), the reads, and the clean "
                 "(`.gm on`: The Cleaner has no target left; `.quest remove 7636`, `.delitem 18708`, not judged). The click, the pick of the option, the wrong-class attack are One's own, GM off. "
                 "One is not a Hunter: the whole run ends in the Cleaner (SM7), the Hunter fight (SM3, SM9-SM15, SM17) has no seat. The Setup judges SM1 (Precious in the world, alive and following her: it trails her by up to 30 yd while she walks), on both modes "
                 "(the rows of update 20261118260000 summon Precious with her, as the C++ does; before it there was no 14528 spawn, SHEET 1.1). Her two `.gps` reads finish before the transform at 10 s; then a 1 yd walk ends the client's follow on her (a step back "
                 "does not, and the follow pulled One back to her) and One steps back about 40 yd (two steps of 20 yd): a non-Hunter "
                 "inside the demons' aggro reach when they are summoned makes the Seductress call The Cleaner before she reaches the client and leaves the Devourer behind (`uc:834-882`: the "
                 "Devourer's guid is kept only after both summons). From choice+12 One walks back to the Seductress and attacks her. The Cleaner's yell is recorded, not judged "
                 "(mod-miscellaneous judges it). The `depends` carry the rows updates `20261020143700` and `20261118260000` and mod-miscellaneous. "
                 + ROWS +
                 "Fixed in the module (merge cc7f037a9), not judged (no player way meets them): item 3 (Precious kept by guid), item 4 / SM16 (the abandoned transform: no second player "
                 "to leave), item 5 (a checked cast), item 7 (the Seductress's Hunter test: it needs a Hunter without 7636, no Hunter seat), item 10 (no `RemoveFromWorld`). " + FIXES + "About 4 min."])
    CARDS.append(c)
    c.depends += ["rows:20261020143700", "core:modules/mod-miscellaneous/"]


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Ungoro-Crater/ug_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Ungoro-Crater/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-zone-ungoro-crater loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the quest dialogs, the gossip, the use of items, the fights, the walks, the clicks and the turn-in; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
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
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-ungoro-crater"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "ug"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Un\'Goro Crater"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-ungoro-crater/",')
    L.append("]")
    L.append('dungeon = "Un\'Goro Crater"')
    L.append("depends = [")
    for d in c.depends:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(c.party))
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
    card_ame_lost()
    card_ame()
    card_ringo_lost()
    card_ringo()
    card_larkorwi()
    card_ooze()
    card_simone()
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
