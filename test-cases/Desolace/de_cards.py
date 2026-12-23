import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Desolace/de_cards.py"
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









# ==== Desolace pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "de_floor.tsv"), "test-cases/Desolace/de_cards.py", check=CHECK_ONLY)

ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_MELIZZA = ("npc_melizza_brimbuzzleAI", ROWS_AI)
CLS_DALINDA = ("npc_dalinda_malemAI", ROWS_AI)
CLS_CORK = ("npc_cork_gizeltonAI", ROWS_AI)
CLS_KRAGARU = ("CreatureEventAI", ROWS_AI)
CLS_SPECTRE = ("npc_magrami_spetreAI", ROWS_AI)

MEL, MEL_GUID, MEL_AT = "Melizza Brimbuzzle", 29197, (-1151.77, 2707.09, 111.197)
HORN, HORN_GUID = "Hornizz Brimbuzzle", 29066
P4 = (-1245.09, 2676.43, 111.572)
P8 = (-1362.24, 2561.74, 110.848)
# the middle of Melizza's leg from point 3 (-1183.4, 2709.5) to point 4, 35 yd from each end: the cage clear (35 yd) reaches point 3 and the point 4
# clear 30 yd, so the leg's middle was never cleared; a world Maraudine Wrangler (4655) wandering there (-1212, 2681) pulled her at p1+24 in
# w2-20261116-061532 and held her in fights for the rest of the card: point 4 never came, no Marauders were summoned
P34 = (-1214.3, 2693.0, 112.3)
P19 = (-1404.81, 2088.68, 61.8162)
DAL, DAL_GUID, DAL_AT = "Dalinda Malem", 2562736, (-330.445, 1768.92, 139.565)
DAL_P10 = (-416.016, 1721.19, 129.807)
VAH, VAH_GUID = "Vahlarriel Demonslayer", 26954
DAL_AWAY = (-231.42, 1669.92, 101.06)  # 140 yd south-east of her spawn
TAIGA, TAIGA_GUID = "Taiga Wisemane", 28522
CRYSTAL = 32541
AZORE, AZORE_GUID = "Azore Aldamort", 28131
STATUE, STATUE_AT = 12609, (252.513, 2963.7, 1.642)
FOCUS = 99892
CORK, CORK_GUID, CORK_AT = "Cork Gizelton", 28714, (-1888.72, 2458.89, 59.8224)
RIGGER = "Rigger Gizelton"
SMEED, SMEED_GUID = "Smeed Scrabblescrew", 27923
CP14 = (-1810.22, 2209.43, 59.8226)
CP141 = (-710.764, 1470.11, 91.3034)
CP164 = (-653.384, 1249.74, 89.1694)
Q_ME, Q_DA, Q_IR, Q_KR, Q_GM, Q_C1, Q_C2 = 6132, 1440, 5381, 6027, 6134, 5943, 5821
QT_ME, QT_DA, QT_IR, QT_KR, QT_GM, QT_C1, QT_C2 = ("Get Me Out of Here", "Return to Vahlarriel", "Hand of Iruxos", "Book of the Ancients",
                                                   "Ghost-o-plasm Round Up", "Gizelton Caravan", "Bodyguard for Hire")

FB_P4 = FLOOR.go(1, P4[0], P4[1], P4[2], "Melizza's point 4: the Scout 7 yd from it is cleared before the escort passes")
FB_P34 = FLOOR.go(1, P34[0], P34[1], P34[2], "the middle of Melizza's leg from point 3 to point 4: a wandering Wrangler there is cleared before the escort passes")
FB_P8 = FLOOR.go(1, P8[0], P8[1], P8[2], "Melizza's point 8: the two Scouts 16-19 yd from it are cleared before the escort passes")
FB_P19 = FLOOR.go(1, P19[0], P19[1], P19[2], "Melizza's point 19, by Hornizz: where she says her three lines")
FB_AWAY = FLOOR.go(1, DAL_AWAY[0], DAL_AWAY[1], DAL_AWAY[2], "140 yd south-east of Dalinda's spawn: beyond the escort's 100 yd")
FB_CP14 = FLOOR.go(1, CP14[0], CP14[1], CP14[2], "the caravan's first stop, point 14")
FB_CP141 = FLOOR.go(1, CP141[0], CP141[1], CP141[2], "the caravan's first camp, point 141: the Vendor-Tron's stand")
FB_CP164 = FLOOR.go(1, CP164[0], CP164[1], CP164[2], "the caravan's second stop, point 164")

TXT = {  # the monster-say record: pattern (plain find; a leading = is an exact match) per broadcast text (benilla's text, unverified)
    "784": "Now let's get out of here", "785": "We made it", "786": "Hey Hornizz", "787": "scratch the Maraudines", "788": "off to the Gelkis",
    "7475": "Rigger Gizelton asking for assistance", "7474": "looking for some bodyguards",
    "7330": "Demons appear hungry", "7331": "What am I paying you for", "7332": "Only if I were about five feet taller",
    "7310": "you call yourself a body guard", "7311": "Mister body guard", "7312": "You're fired",
    "7333": "Wow! We did it", "7334": "Blast those stupid centaurs", "7505": "So sorry to leave a customer", "7506": "Time for the Gizleton Caravan",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\\'")) for k, v in TXT.items()) + " } "


AOE = ".aoedamage 100000 30"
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
    "if string.find(tostring(arg1), 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(tostring(arg1), 'AIName: ', 1, true) then trtAi = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(tostring(arg1), '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDieN = trtDieN + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then trtHL = GetTime() "
    "else for k, p in pairs(trtPat) do local m = false if string.sub(p, 1, 1) == '=' then m = (tostring(arg1) == string.sub(p, 2)) "
    "else m = string.find(tostring(arg1), p, 1, true) end if m then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() end end end end end) end "
    "trtSay = {} trtCnt = {} trtDie = {} trtDieN = 0 trtEscOff = nil trtCvOff = nil trtSpecOff = nil return 'de watch' end "
    "function trtyes(k) return 'de said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') end "
    # the first hearings of the lines in the order given: ok, or the first that is missing or came before its predecessor
    "function trtorder(l) local p = 0 for _, k in ipairs(l) do local t = trtSay[k] if not t then return 'de order=missing ' .. k end "
    "if t < p then return 'de order=off ' .. k end p = t end return 'de order=ok' end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'de q=complete' elseif d == -1 then return 'de q=failed' end return 'de q=open' end end return 'de q=absent' end "
    # the objectives of the quest by its title: 'de obj done=<n> of <m>' and the objective texts (a record, tolerant substrings are judged)
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local n = GetNumQuestLeaderBoards() local d = 0 local s = '' for j = 1, n do local tx, ty, dn = GetQuestLogLeaderBoard(j) if dn then d = d + 1 end "
    "s = s .. ' [' .. tostring(tx) .. ']' end return 'de obj done=' .. d .. ' of ' .. n .. s end end return 'de obj none' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'de unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'de unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'de unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'de dlg=' .. tostring(t) end "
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
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'de use=' .. id end end end return 'de use=none' end "
    # an open gossip frame: the options and the page text (its first 200 and last 200 characters), benilla's frames, unverified
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'de ' .. tag .. ' closed' end "
    "local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return 'de ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' ... ' .. string.sub(t, -200) end "
    # the follow tick: the unit by name selected, followed; true within `r` yd by the client's own range (2 = 11.1, 3 = 9.9 yd)
    "function trtfd(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    # the click's reach: the client's service range is 5.56 yd, closer than any CheckInteractDistance range, so One follows on for `n` ticks inside 9.9 yd
    "function trtnear(n, nm) if trtfd(nm, 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    # one tick of a fight: a living enemy within 28 yd (by the full names when `nm` is a list) selected, the swing started only after three ticks in a row
    # within 9.9 yd (the melee hold turns One and walks him in first: a swing in the hold's first frame was refused, `facing` 18 ms after a 68 degree turn,
    # w1-20261116-041807, and `range` on a walking spectre, w2-20261116-034804) and again while no
    # blow of One's has been read for 4 s, at most once in 2.5 s; the lab's FALLBACK blow (`.aoedamage 100000 30`, One's valid targets only: the
    # Darrowshire allies are friendly) `aoe` seconds into the fight, at most once in 5 s, counted in trtAoeN
    "function trtfg(nm, aoe) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return true end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil trtInT = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end else TargetNearestEnemy() end "
    "if not ok() then ClearTarget() return false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end "
    "if CheckInteractDistance('target', 3) then trtInT = trtInT or GetTime() else trtInT = nil end "
    "if trtInT and GetTime() - trtInT >= 2 and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    # one tick of the guard on a friendly unit `n` (no swing: a foe still running in is beyond reach): the unit selected by name and followed; while it is in
    # combat and near, the FALLBACK blow (`.aoedamage 100000 30`) `aoe` seconds into its fight (not at all with aoe nil), at most once in `aoe` s, counted
    # in trtAoeN; true when it is dead
    "function trtgd(n, aoe) if UnitName('target') ~= n then TargetByName(n, true) return false end if UnitHealth('target') <= 0 then return true end "
    "if not CheckInteractDistance('target', 2) then FollowUnit('target') return false end "
    "if UnitAffectingCombat('target') then FollowUnit('target') if not trtGd0 then trtGd0 = GetTime() end "
    "if aoe and GetTime() - trtGd0 >= aoe and GetTime() - (trtAoe or 0) >= aoe then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end return false end trtGd0 = nil return false end "
    # the follow tick of an escort the lead defends: as `trtfd`, and while the unit is in combat the FALLBACK blow (`.aoedamage 100000 30`, One's valid
    # targets only) `aoe` seconds into its fight, at most once in `aoe` s, counted in trtAoeN
    "function trtfdg(n, r, aoe) if UnitName('target') ~= n then TargetByName(n, true) return false end FollowUnit('target') "
    "if UnitAffectingCombat('target') then trtFd0 = trtFd0 or GetTime() if GetTime() - trtFd0 >= aoe and GetTime() - (trtAoe or 0) >= aoe then "
    "trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 SendChatMessage('" + AOE + "', 'SAY') end else trtFd0 = nil end "
    "return CheckInteractDistance('target', r) and true or false end "
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 return 'de helpers'")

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
            lua("if not (trtGX and trtGY and trtGZ) then return 'de %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'de %s ok ' .. t end return 'de %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("de %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>]" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def aiinfo_read(what, tag="ai"):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation. The reply is waited for by an `until`
    (at most 20 s), never a `wait_for`: on a world where the unit never came nothing is selected, and a missed `wait_for` stops the run."""
    return [lua("trtAi = nil return 'de ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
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
            lua("if not (trtGX and trtGY) then trtD = nil return 'de %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'de %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), "the distance to the walk's end"), w(1),
            lua("if not trtD or trtD > %d then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "return 'de %s=fallback' end return 'de %s=walked'" % (near, fb, tag, tag), "FALLBACK: %s" % why), w(4)]


def legs(*legs_):
    """A walk by straight legs, each (point, why) (a walk_to is one straight line; the runner stops it at a wall)."""
    return [A({"walk_to": list(pt)}, why) for pt, why in legs_]


def fight_acts(name, key, first_mk, kill_mk, aoe, who):
    """Walk in with the melee hold, swing from reach until a blow of the lead's has been read (mark `first_mk`), then fight on to the kill."""
    n = esc(name)
    return [lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtInT = nil trtKd0 = trtDie['%s'] or 0 return 'de fight armed'" % n,
                "the fight counts start afresh; the deaths of this name are counted from here (trtDie runs over the whole card)"),
            A({"melee": True}, "One holds melee with the selected %s as a player does: turned to it and within reach" % name),
            until("trtfg({'%s'}, %d) return trtHL ~= nil and trtHL >= trtF0" % (n, aoe), every=0.5, mx=120, mk=first_mk, face=True,
                  c="%s: the swing starts only within 9.9 yd and again while no blow has been read for 4 s; the mark is the first blow of One's in the combat log" % who),
            until("trtfg({'%s'}, %d) return (trtDie['%s'] or 0) > trtKd0" % (n, aoe, n), every=0.25, mx=int((aoe + 120) / 0.25), mk=kill_mk, face=True,
                  c="One fights it down (FALLBACK `%s` after %d s, count recorded) until the combat log's \"%s dies.\"" % (AOE, aoe, name)),
            A({"melee": False}, "the melee hold ends"), w(1)] + lread("fr_" + key, "return 'de fight %s aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDie['%s'] or 0)" % (key, n),
                                                                  "a record, not judged: the FALLBACK blows, the swings and the deaths of the fight")




# The second block of Lua helpers: what the Desolace cards add to the first (a plain-substring quest title, the swing tick with a nearest-enemy fallback,
# the follow-and-defend tick, the quest abandon, the loot).
LUA_DE = (
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti and string.find(ti, t, 1, true) then if d == 1 then return 'de q=complete' elseif d == -1 then return 'de q=failed' end return 'de q=open' end end return 'de q=absent' end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti and string.find(ti, t, 1, true) then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'de abandon=sent' end end return 'de abandon=none' end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'de loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'de loot=' .. n end "
    # the same swing tick as trtfg, with the nearest enemy as a second pick: a corpse of the same name is not picked again
    # `sgl`: the FALLBACK blow is a single-target `.damage 100000` on the foe selected and held for 0.4 s (the caravan's members stand among the foes,
    # so no `.aoedamage`); trtDmU / trtDmS: the selection and when it began
    "function trtfg(nm, aoe, sgl, nosw) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return true end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil trtInT = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end end "
    "if not ok() then TargetNearestEnemy() end if not ok() then ClearTarget() return false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "local u = UnitName('target') if u ~= trtDmU then trtDmU = u trtDmS = GetTime() end "
    "if aoe and sgl and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 2 and GetTime() - trtDmS >= 0.4 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('.damage 100000', 'SAY') end "
    "if aoe and not sgl and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('" + AOE + "', 'SAY') end "
    "if CheckInteractDistance('target', 3) then trtInT = trtInT or GetTime() else trtInT = nil end "
    "if not nosw and trtInT and GetTime() - trtInT >= 2 and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    # one tick of an escort's follow with a defence: a living foe of the list within 28 yd is fought by trtfg; else the escort `e` is selected and followed
    # a pick that is a corpse of a listed name is passed over: the nearest enemies are cycled (at most 10) for a living unit of a listed name
    # `nosw`: no raw swing (trtfg's AttackTarget); a step with no melee hold has no Lua test of melee reach, and a swing at 9.9 yd was refused for range
    "function trtfw(e, nm, aoe, sgl, nosw) local function lf() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 "
    "and CheckInteractDistance('target', 4)) then return false end local u = UnitName('target') for _, m in ipairs(nm) do if u == m then return true end end return false end "
    # `trtKeep` (set by the melee-hold fights): a living listed foe already selected is kept: re-picking by name each tick flipped the selection
    # between foes, and trtfg's swing went out before the hold turned to the new one (`swing refused: facing`, w1-20261117-034852, i2-20261117-040415)
    "if trtKeep and lf() then trtfg(nm, aoe, sgl, nosw) return false end "
    "for _, n in ipairs(nm) do TargetByName(n, true) if lf() then trtfg(nm, aoe, sgl, nosw) return false end "
    "if UnitExists('target') and UnitName('target') == n and UnitHealth('target') <= 0 then for i = 1, 10 do TargetNearestEnemy() if lf() then trtfg(nm, aoe, sgl, nosw) return false end end end end "
        "trtFg0 = nil TargetByName(e, true) if UnitName('target') == e then FollowUnit('target') end return false end "
    # the sum of the dies-lines of the names in the list
    "function trtds(nm) local s = 0 for _, n in ipairs(nm) do s = s + (trtDie[n] or 0) end return s end "
    "return 'de helpers2'")


# The caravan cards' variant of the second block: `trtNoFol` (set by the caravan's melee-hold fights) stops the follow of the leader between
# foes, since benilla's follow steers the facing to its followee every frame (`follow.rs` steer_follow) against the hold's turn
# (`swing refused: facing`, i3-20261117-105324 Ambush 2). The other cards keep the block as it is.
FOL_OLD = "trtFg0 = nil TargetByName(e, true) if UnitName('target') == e then FollowUnit('target') end return false end "
assert LUA_DE.count(FOL_OLD) == 1
LUA_DE_CV = LUA_DE.replace(FOL_OLD, "trtFg0 = nil if trtNoFol then return false end TargetByName(e, true) if UnitName('target') == e then FollowUnit('target') end return false end ")


def lua_chunks(cv=False):
    return [lua(LUA_EP, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the fight tick"),
            lua(LUA_DE_CV if cv else LUA_DE, "the card's second block of Lua helpers: the plain-substring quest title, the follow-and-defend tick, the loot"),
            lua("return trtwatch()", "the monster-say record, the death record and the `.gps` parse are armed")]


def npcinfo(tag, c="FALLBACK, a GM read: the selected unit's npc flags and faction"):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for` (a rows world may have no such unit)."""
    return [lua("trtNi = nil return 'de ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def gps_read(tag, name, why):
    """The `.gps` of the selected unit: its place in trtGX / trtGY (the player selects it first, the reply is waited for)."""
    return [pick(name, every=0.5, mx=16), w(0.5), lua("trtGX = nil trtGY = nil trtGZ = nil return 'de gps armed'"), mark(tag), say(".gps", why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5)]


def gps_dist(tag, x, y, lo=None, hi=None, what="the distance"):
    cond = " and ".join(c for c in (("trtD > %g" % lo) if lo is not None else None, ("trtD <= %g" % hi) if hi is not None else None) if c) or "true"
    return [lua("if not (trtGX and trtGY) then return 'de %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if %s then return 'de %s ok d=' .. string.format('%%.1f', trtD) end return 'de %s off d=' .. string.format('%%.1f', trtD)" % (tag, x, y, cond, tag, tag), what),
            w(1), mark(tag + "e")]


def moved_read(tag, name, x, y, lo=2, hi=None, what=None):
    return gps_read(tag, name, "FALLBACK, a GM read: the place of %s" % name) + gps_dist(tag, x, y, lo, hi, what or "the distance of %s from the given point" % name)


def moved_premise(tag, name, x, y, lo=2, quote=None):
    """The premise of a step that follows an escort: it left its spawn (a world with no escort script leaves it standing, and the step cannot be judged)."""
    return moved_read(tag, name, x, y, lo), E("de %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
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


def clear_acts(tag, what, radius_note, cmd=AOE):
    """A named `.aoedamage` with its count of deaths recorded (the FALLBACK is a GM clear of the trash)."""
    return [lua("trtDieN0 = trtDieN return 'de clear armed'"), say(cmd, "FALLBACK, the trash: %s (the lead's valid attack targets only: %s)" % (what, radius_note)), w(2)] + barrier(tag) + \
        [lua("return 'de %s dies=' .. tostring(trtDieN - trtDieN0)" % tag, "a record, not judged: the clear's count of dies-lines"), w(1)]


def status_check(tag, qid, state, who):
    return E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is %s on the server (`.quest status`, `Commands.cpp:4276`); otherwise cannot judge" % (who, state.lower()))


def follow_until(esc_name, expr, every=0.5, mx=240, mk=None, c=None, guard=None):
    """The lead follows an escort until `expr` (a Lua expression) is true; with `guard` he defends it: the FALLBACK blow `guard` s into its fight."""
    tick = "trtfdg('%s', 2, %d)" % (esc(esc_name), guard) if guard else "trtfd('%s', 2)" % esc(esc_name)
    return until("%s return (%s) or trtEscOff == true" % (tick, expr), every=every, mx=mx, mk=mk,
                 c=(c or "the lead follows %s (FollowUnit) until the mark's condition" % esc_name) + "; an escort that never started (trtEscOff) ends it at once")


def moving_read(tag, name, why):
    """Two `.gps` reads 8 s apart: the unit moved on (more than 3 yd)."""
    return gps_read(tag + "a", name, why) + [lua("trtX1 = trtGX trtY1 = trtGY return 'de %sa read'" % tag), w(8)] + gps_read(tag, name, why) + [
        lua("if not (trtGX and trtX1) then return 'de %s noread' end local d = math.sqrt((trtGX - trtX1) ^ 2 + (trtGY - trtY1) ^ 2) "
            "if d > 3 then return 'de %s moving d=' .. string.format('%%.1f', d) end return 'de %s still d=' .. string.format('%%.1f', d)" % (tag, tag, tag), "the unit's two places, 8 s apart"),
        w(1), mark(tag + "e")]


def start_acts(cv=False):
    return [mark("s0"), say(".gm on"), w(1)] + lua_chunks(cv) + [say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]


def tail_setup(subject=None, w2=None, w2_who=None, w2_note=None, forbid=None, trash_note=None):
    """The end of a Setup: the selection read, the W2 read, GM off, the 2 s, the marks. Returns (actions, checks)."""
    acts, chk = [], []
    if subject:
        name, guid_note = subject
        acts += pick_unit(name) + lread("v0", "return trtunit('%s')" % esc(name), "%s: alive, within 11 yd of the lead" % name)
        chk.append(E("de unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True,
                     quote="%s is alive and selected after the hop and the clear (the clear spares it); near or far and its fight are recorded; otherwise cannot judge" % name))
        acts += npcinfo("ni0", "FALLBACK, a GM read: %s's flags before the accept" % name)
        chk.append(E("npcFlags: 2.", "chat", after="ni0", before="ni0e", mn=1, premise=True,
                     quote="%s stands with the quest giver flag (`npcFlags: 2.`) before the accept; otherwise an earlier run left it running and the card cannot be judged" % name))
    if w2:
        acts += aiinfo_read(w2_who or "the selected unit")
        chk += aiinfo_checks(w2, w2_who or "the subject", w2_note or "CreatureEventAI: the rows")
    return acts, chk


# ==== de-melizza
# A Scout the clears missed attacks her on the way (w2-20261116-033028: 4654 at 03:32:08, she fought it alone for 70 s, came late
# to the Marauders and died to them at 03:35:21): the lead defends her against it as against the summons.
MEL_FOES = ["Maraudine Marauder", "Maraudine Wrangler", "Maraudine Bonepaw", "Maraudine Scout"]
# The two Scouts by the cage stand 31 yd from her (SHEET 1.2; wire 03:31:05 Scout 4654 at -1180.1 2693.6, 31.4 yd from her
# spawn), beyond the 30 yd clear: the cage's clear reaches 35 yd.
AOE_CAGE = ".aoedamage 100000 35"
MEL_WAVE = ["Maraudine Wrangler", "Maraudine Bonepaw"]


def lst(names):
    return "{ " + ", ".join("'%s'" % esc(n) for n in names) + " }"


# The FALLBACK blow of an escort whose escortee the lab character's damage cannot keep alive: `.damage 100000` on the foe One has fought for
# `secs` s (a single target: `.aoedamage` takes every valid attack target in its range, and Melizza's faction after point 1 is an escortee's,
# 113, which no run has shown it spares).
# trtFg0 is set only on a fight tick (trtfw clears it on a follow tick), so the selection the server holds is a foe, never the escortee.
# Melizza died to the point-4 Marauders while One fought them beside her on all three w2 runs (03:35:21, 06:19:04, 10:34:13 on 2026-11-16:
# "Melizza Brimbuzzle dies.", then "Get Me Out of Here! failed."; 1995 hp gone in 52 s, w2-20261116-103040, One's blows 66-88 each).
# The blow goes only on a selection the client has held since an earlier tick: a pick and a GM line in one frame reach the server line first, and
# the `.damage` of the Credit step's first tick hit Melizza, whom the premise read had just selected (w1-20261116-211723, 21:22:43.109).
def dmg_fb(secs):
    return ("local u = UnitName('target') if u ~= trtDmU then trtDmU = u trtDmS = GetTime() end "
            "if trtFg0 and GetTime() - trtFg0 >= %d and GetTime() - (trtDmT or 0) >= 5 and GetTime() - trtDmS >= 0.4 and UnitExists('target') and UnitIsEnemy('player', 'target') "
            "and UnitHealth('target') > 0 then trtDmT = GetTime() trtAoeN = (trtAoeN or 0) + 1 SendChatMessage('.damage 100000', 'SAY') end " % secs)


MEL_FB = 15


def fw_until(name, foes, aoe, expr, mx, mk=None, c=None, fb=None, nosw=False):
    """The follow-and-defend tick of an escort, until the Lua expression `expr` is true; `fb`: the single-target FALLBACK blow `fb` s into a fight."""
    return until("trtfw('%s', %s, %s%s) %sreturn (%s) or trtEscOff == true" % (esc(name), lst(foes), "nil" if aoe is None else str(aoe), ", nil, true" if nosw else "", dmg_fb(fb) if fb else "", expr),
                 every=0.5, mx=mx, mk=mk,
                 c=(c or "the follow-and-defend tick") + ("; FALLBACK `.damage 100000` on the foe fought for %d s, count recorded" % fb if fb else "")
                 + "; an escort that never started (trtEscOff) ends it at once")


def clock_expr(var, secs):
    return "%s ~= nil and GetTime() - %s >= %g" % (var, var, secs)


def setup_melizza():
    acts = start_acts()
    acts += [say(FB_P4, "FALLBACK, setup: the hop to point 4, the shortest legal way to the Scout 7 yd from it"), w(8)]
    acts += clear_acts("c4", "the Scout at point 4", "Melizza is neutral, faction 474: lab check 7.3 records the units the clear hit")
    acts += [say(FB_P34, "FALLBACK, setup: the hop to the middle of the leg from point 3 to point 4, where Maraudine Wranglers wander"), w(8)]
    acts += clear_acts("c34", "the wanderers on the leg from point 3 to point 4", "the same; 35 yd reaches both ends' clears", cmd=AOE_CAGE)
    acts += [say(FB_P8, "FALLBACK, setup: the hop to point 8, where two Scouts stand 16-19 yd off"), w(8)]
    acts += clear_acts("c8", "the two Scouts at point 8", "the same")
    acts += [say(".go creature %d" % MEL_GUID, "FALLBACK, setup: the hop to Melizza in her cage (no game_tele names the place)"), w(8)]
    acts += clear_acts("cc", "the Mauler and the two Scouts by the cage", "the same; 35 yd, the Scouts stand 31 yd off", cmd=AOE_CAGE)
    acts += pick_unit(MEL) + lread("v0", "return trtunit('%s')" % MEL, "Melizza: alive, within 11 yd of the lead")
    acts += npcinfo("ni0", "FALLBACK, a GM read: Melizza's flags before the accept")
    acts += aiinfo_read("the selected Melizza")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2)] + gps_probe("gp") + [clear_target(), w(0.5), mark("su")]
    chk = [E("de unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Melizza is alive and selected after the clears (a clear that killed her would show here: lab check 7.3); otherwise cannot judge"),
           E("npcFlags: 2.", "chat", after="ni0", before="ni0e", mn=1, premise=True,
             quote="Melizza stands with the quest giver flag (`npcFlags: 2.`) before the accept; otherwise an earlier run left her running and the card cannot be judged")]
    # No forbid on `seen 4659` here: spawn 27579 (tw_world_creature.sql, entry 4658 or 4659 at random) stands at -1065.5 2860.5,
    # in view from the cage (w2-20261116-033028, wire 03:31:29); an earlier run's escort still on shows in the flags premise above.
    chk += aiinfo_checks(CLS_MELIZZA, "Melizza", "CreatureEventAI on the rows")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Setup: the lead stands by Melizza's cage: the Scouts and the Mauler cleared, her AI class read (W2)", acts, chk, control=True)


def melizza_accept():
    acts = dialog_open("mel", MEL, MEL_GUID)
    acts += [accept_act(QT_ME, "acc", "6132 \"%s\"" % QT_ME), w(0.5), hold_until("trtAcc", 1, mx_extra=6, c="acc+1")]
    acts += npcinfo("ni", "FALLBACK, a GM read (ME1): Melizza's npc flags at acc+1")
    acts += [hold_until("trtAcc", 3, mx_extra=6, c="acc+3")] + shot("cs", "a shot at acc+3: the cage door, recorded (ME2 is judged by the wire)")
    acts += [until("return trtSay['784'] ~= nil", every=0.5, mx=24, mk="p1", c="Melizza's line 784 at point 1 has been read (the mark p1), at most 12 s"),
             lua("trtP1 = trtSay['784'] return 'de p1'", "the clock of the line"), hold_until("trtP1", 1, mx_extra=6, c="p1+1")]
    acts += pick_unit(MEL) + npcinfo("nf", "FALLBACK, a GM read (ME3): Melizza's faction at p1+1")
    acts += [lua("trtD = nil return 'de d armed'"), hold_until("trtAcc", 6, mx_extra=12, c="acc+6")] + moved_read("mv", MEL, MEL_AT[0], MEL_AT[1], lo=2)
    acts += [lua("trtEscOff = (trtSay['784'] == nil) and not (trtD and trtD > 2) return 'de escort=' .. (trtEscOff and 'off' or 'on')",
                 "no line at point 1 and no walk: the escort never started (a world without the script), so the later waits of the card end at once (their premises stay cannot-judge)")]
    acts += status_read("q1", Q_ME, "6132 after the accept: the server's own state")
    chk = [status_check("q1", Q_ME, "INCOMPLETE", "6132"),
           E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1,
             quote="ME1: the accept starts the escort: Melizza's npc flags are 0 at acc+1 (`de:239-248`, `esc:517`)"),
           E("Now let's get out of here", "chat", after="acc", within=8, mn=1,
             quote="ME3: at point 1 she says -1000784 \"Thanks $N. Now let's get out of here!\" in acc .. acc+8 (benilla's text, unverified: a tolerant substring)"),
           E("Faction: 113.", "chat", after="nf", before="nfe", mn=1,
             quote="ME3: at point 1 her faction is 113 (`.npc info` at p1+1)"),
           E("de mv ok", "lua", after="mv", before="mve", mn=1,
             quote="ME1: at acc+6 she is more than 2 yd from her spawn: the escort walks (the first move 2.5 s after the accept, `esc:30`)"),
           E("go~ 177706 state 1 -> 0", "wire", after="acc", within=3, mn=1,
             quote="ME2: the accept opens the cage door 177706 (`de:117`): wire `go~ 177706 state 1 -> 0` in acc .. acc+3 (w2-20261117-050407 and w1-20261117-050407: 0.1 s after the accept)")]
    return Step("Accept", "Accept: the lead takes 6132 from Melizza: her flags 0, the line at point 1, faction 113, the walk, the cage door (ME1-ME3)", acts, chk, timeout=120)


def melizza_out():
    a, p = moved_premise("mo", MEL, MEL_AT[0], MEL_AT[1])
    acts = [mark("o0")] + a
    acts += [fw_until(MEL, MEL_FOES, None, clock_expr("trtP1", 30), 200, fb=MEL_FB, mk="m30", c="the lead follows Melizza (and fights a Marauder that comes) until p1+30"),
             fw_until(MEL, MEL_FOES, None, clock_expr("trtP1", 39), 60, fb=MEL_FB, mk="m4", c="p1+39: about when she reaches point 4"),
             fw_until(MEL, MEL_FOES, None, clock_expr("trtP1", 60), 100, fb=MEL_FB, mk="m60", c="p1+60: the window of the four Marauders ends")]
    acts += [w(2), until("local function lv() return UnitExists('target') and UnitName('target') == 'Maraudine Marauder' and UnitIsEnemy('player', 'target') and UnitHealth('target') > 0 end "
                         "if lv() then trtMkM = 0 if trtMkN == 1 then SendChatMessage('.damage 5000', 'SAY') else trtMkN = 1 end "
                         "else trtMkN = 0 TargetByName('Maraudine Marauder', true) if not lv() then for i = 1, 10 do TargetNearestEnemy() if lv() then break end end end "
                         "if lv() then trtMkM = 0 else trtMkM = (trtMkM or 0) + 1 end end "
                         "return (trtMkM or 0) >= 3", every=0.5, mx=30, mk="mk",
                         c="FALLBACK \"marauder-clear\" (named): the four Marauders of point 4 kill Melizza and the lead alone cannot hold them, so each is selected by name (a corpse of the name is passed over: the nearest enemies are cycled for a living one) and given a single-target `.damage 5000`, one by one "
                           "(never `.aoedamage`: Melizza stands among them), until no living one is found three ticks in a row, at most 15 s")]
    acts += lread("mr", "return 'de marauders dies=' .. tostring(trtDie['Maraudine Marauder'] or 0) .. ' fb=' .. tostring(trtAoeN or 0)", "ME5, a record, not judged: the Marauders that died by the lead's blows and the FALLBACK blows so far (the wire log holds each `gone 4659`)")
    chk = [p,
           E("seen 4659 ", "wire", after="m30", before="m60", mn=4,
             quote="ME4: at point 4 four Maraudine Marauders (4659) are summoned at two spots 56-62 yd ahead: four wire `seen 4659` in p1+30 .. p1+60 (`de:WaypointReached 4`); "
                   "ME5 (they vanish alive after 25 s out of combat, usually before she reaches spot 1) is recorded, not judged: lab check 7.1; D14 is the module defect item 2, open"),
           ]
    return Step("Out", "Out: the lead follows Melizza to point 4: four Marauders appear (ME4; ME5 recorded)", acts, chk, timeout=300)


def melizza_wranglers():
    a, p = moved_premise("mw", MEL, MEL_AT[0], MEL_AT[1])
    acts = [mark("w0")] + a
    acts += [lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtInT = nil trtKw0 = trtDie['Maraudine Wrangler'] or 0 trtKb0 = trtDie['Maraudine Bonepaw'] or 0 trtKeep = true return 'de wave armed'",
                 "the wave's counts start afresh: Wranglers that wander the path die before the wave (w2-20261117-034943: three at 03:50, the wave's third after k)"),
             fw_until(MEL, MEL_FOES, None, "UnitExists('target') and UnitHealth('target') > 0 and UnitName('target') == 'Maraudine Bonepaw'", 600, fb=MEL_FB, nosw=True,
                      mk="w", c="the lead follows Melizza until a Bonepaw is selected (the mark w: the wave is in view; Wranglers also wander the path, Bonepaws come only with the wave); "
                                "no raw swing before the melee hold: a Maraudine Scout of the path drew trtfg's swing at 9.9 yd, refused for range (w2-20261117-050407, 05:07:15)"),
             A({"melee": True}, "the lead holds melee with the selected foe as a player does"),
             until("trtfw('%s', %s, nil) %sreturn ((trtDie['Maraudine Wrangler'] or 0) - trtKw0 >= 3 and (trtDie['Maraudine Bonepaw'] or 0) - trtKb0 >= 3) or trtEscOff == true" % (MEL, lst(MEL_FOES), dmg_fb(MEL_FB)), every=0.5, mx=int(260 / 0.5), mk="k", face=True,
                   c="the lead fights the wave down beside Melizza (a swing only within 9.9 yd): until six \"X dies.\" lines of 4655 / 4660 are read (the mark k); FALLBACK `.damage 100000` on the foe fought for %d s, count recorded" % MEL_FB),
             A({"melee": False}, "the melee hold ends"), w(1)]
    acts += lread("fr", "return 'de wave aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' wranglers=' .. tostring(trtDie['Maraudine Wrangler'] or 0) .. ' bonepaws=' .. tostring(trtDie['Maraudine Bonepaw'] or 0)",
                  "a record, not judged: the FALLBACK blows, the swings and the deaths of the wave")
    chk = [p,
           E("seen 4660 ", "wire", after="w0", before="k", mn=3,
             quote="ME6: at point 8 three Maraudine Bonepaws (4660) are summoned by the wrangler spot: three wire `seen 4660` in m4+15 .. m4+90 (widened to the step's start .. k); `de:WaypointReached 8`"),
           E("seen 4655 ", "wire", after="w0", before="k", mn=3, quote="ME6: and three Maraudine Wranglers (4655): three wire `seen 4655` in the same window"),
           E("attack start by 4655 on player", "wire", any_=["attack start by 4660 on player"], after="w0", before="k", mn=1,
             quote="ME6: each attacks the player: a wire attack start of 4655 or 4660 on the lead in w .. w+40 (`de:WaypointReached 8`: the summons attack the player; widened to the step's start .. k: the wave attacks 10-12 s before a Bonepaw is selected, w2-20261117-030807)"),
           E("Maraudine Wrangler dies.", "combat", after="w0", before="k", mn=3,
             quote="ME6: three Wranglers fall to the lead's blows (the FALLBACK blow, if any, is counted in the record): three \"Maraudine Wrangler dies.\" lines in w .. w+120 (bounded by k: a fixed w+120 held the step 84 s past the fight while Melizza walked on, w1-20261117-030652)"),
           E("Maraudine Bonepaw dies.", "combat", after="w0", before="k", mn=3,
             quote="ME6: and three Bonepaws: three \"Maraudine Bonepaw dies.\" lines in w .. w+120 (these two entries only; bounded by k as above)")]
    return Step("Wranglers", "Wranglers: at point 8 six Marauders attack and the lead kills them beside Melizza (ME6)", acts, chk, timeout=420)


def melizza_credit():
    a, p = moved_premise("mc", MEL, MEL_AT[0], MEL_AT[1])
    acts = [mark("c0"), lua("trtFg0 = nil return 'de c0'", "the fight clock starts afresh: no FALLBACK blow on the step's first tick")] + a
    acts += [fw_until(MEL, MEL_FOES, None, "trtSay['785'] ~= nil", 200, fb=MEL_FB, nosw=True, mk="c", c="the lead follows Melizza until her line 785 at point 12 has been read (the mark c), at most 100 s; no raw swing (no Lua test says melee reach, and a swing at 9.9 yd was refused for range): the FALLBACK blow ends a fight"),
             lua("trtC = trtSay['785'] return 'de c'", "the clock of the line"), hold_until("trtC", 2, mx_extra=8, c="c+2")]
    acts += lread("ql", "return trtq('%s')" % QT_ME, "6132 in the quest log at c+2")
    acts += status_read("q2", Q_ME, "6132 at c+3: the server's own state")
    acts += pick_unit(MEL) + npcinfo("nf2", "FALLBACK, a GM read (ME9, recorded): Melizza's faction after the credit")
    chk = [p,
           E("We made it", "chat", after="c0", before="ql", mn=1,
             quote="ME8: at point 12 she says -1000785 \"We made it! ...\" to the player (benilla's text, unverified: a tolerant substring) before the quest log is read (c0 .. ql)"),
           E("de q=complete", "lua", after="ql", before="qle", mn=1,
             quote="ME8: the quest log's 6132 is complete at c+2 (`QUEST_EXPLORED` for the group, `de:174-221`, `Player.cpp:15994`); the rows can never complete it (R1)"),
           E("Quest ID: 6132 - [COMPLETE]", "chat", after="q2", before="q2e", mn=1,
             quote="ME8: `.quest status 6132` reads \"[COMPLETE]\" at c+3 (the server's own state)")]
    return Step("Credit", "Credit: at point 12 she says her line and 6132 completes (ME8; ME9 recorded)", acts, chk, timeout=300)


def melizza_hornizz():
    a, p = moved_premise("mh", MEL, MEL_AT[0], MEL_AT[1])
    acts = [mark("h0"), lua("trtFg0 = nil return 'de h0'", "the fight clock starts afresh")] + a
    acts += [follow_until(MEL, clock_expr("trtC", 37), mx=200, c="the lead follows her as she runs (she is faster than a player: the next action is the FALLBACK) until c+37")]
    acts += walk_fallback("pw", P19[0], P19[1], FB_P19, 30, "the follow did not bring the lead within 30 yd of point 19, by Hornizz: the stand by `.go xyz`")
    acts += [until("return trtSay['788'] ~= nil or trtEscOff == true", every=0.5, mx=200, mk="h3", c="her third line 788 at point 19 has been read (the mark h3), at most 100 s; no escort ends it at once"),
             lua("trtH3 = trtSay['788'] return 'de h3'", "the clock of the line")]
    acts += lread("od", "return trtorder({ '786', '787', '788' })", "the first hearings of the three lines in the order the module gives")
    chk = [p,
           E("Hey Hornizz", "chat", after="h0", within=110, mn=1, quote="ME10: at point 19 she faces Hornizz and says -1000786 \"Hey Hornizz! ...\" (benilla's text, unverified: a tolerant substring) in c+30 .. c+90"),
           E("scratch the Maraudines", "chat", after="h0", within=110, mn=1, quote="ME10: then -1000787 \"... scratch the Maraudines ...\" 4 s later (a tolerant substring)"),
           E("off to the Gelkis", "chat", after="h0", within=110, mn=1, quote="ME10: then -1000788 \"... off to the Gelkis ...\" 5 s later (a tolerant substring)"),
           E("de order=ok", "lua", after="od", before="ode", mn=1, quote="ME10: the three lines come in the order 786, 787, 788"),
           E("gone 12277", "wire", after="h3", within=40, mn=1,
             quote="ME11: at point 24, the end of the path, she disappears: wire `gone 12277` in h3 .. h3+40 (`esc:256-287`; the respawn is 300 s, not instant)")]
    return Step("Hornizz", "Hornizz: she runs to point 19 and says her three lines to Hornizz (ME10)", acts, chk, timeout=420)


def melizza_end():
    a, p = moved_premise("me", MEL, MEL_AT[0], MEL_AT[1])
    acts = [until("return trtSay['788'] ~= nil", every=0.5, mx=10, mk="h3b", c="the mark h3 at her third line (already read in the step before)")] + a
    acts += [follow_until(MEL, clock_expr("trtH3", 30), mx=80, c="the lead follows her toward point 24 until h3+30")]
    chk = [p]
    return Step("End", "End: she runs on to point 24 and disappears (ME11)", acts, chk, timeout=200)


def melizza_turnin():
    acts = status_read("qp", Q_ME, "6132 before the turn-in: complete and not yet rewarded")
    acts += hop(HORN_GUID, "FALLBACK: the hop to Hornizz Brimbuzzle, the ender (the follow may have left the lead short of him)") + list(GM_OFF)
    acts += dialog_open("horn", HORN, HORN_GUID)
    acts += turnin_acts(QT_ME, "6132 \"%s\"" % QT_ME)
    acts += lread("tq", "return trtq('%s')" % QT_ME, "6132 after the turn-in: out of the log", wait=0.5)
    acts += status_read("qr", Q_ME, "6132 after the turn-in: the server's own state")
    chk = [status_check("qp", Q_ME, "COMPLETE", "6132"),
           E("de q=absent", "lua", after="tq", before="tqe", mn=1, quote="ME15: the turn-in at Hornizz took 6132 out of the log"),
           E("Rewarded: Yes", "chat", after="qr", before="qre", mn=1, quote="ME15: `.quest status 6132` reads \"Rewarded: Yes\" after the turn-in (the server's own state)")]
    return Step("Turn-in", "Turn-in: the lead hands in 6132 at Hornizz (ME15)", acts, chk, timeout=120)


def card_melizza():
    steps = finish(setup_melizza(), [melizza_accept(), melizza_out(), melizza_wranglers(), melizza_credit(), melizza_hornizz(), melizza_end(), melizza_turnin()])
    add("de-melizza", "Get-Me-Out-of-Here",
        "Desolace: the lead escorts Melizza Brimbuzzle out of the Maraudine camp: the accept, the Marauders, the Wranglers, the credit, Hornizz, the end, the turn-in (ME1-ME11, ME15)",
        steps, 420, SETUP_WHY + "; the hops to points 4 and 8 and the Scouts' clears (the camp's trash stands on her path)", TRASH["de-melizza"], {}, [
            "Lead faction: One (Alliance): 6132 is open to any race and Melizza is neutral (faction 474). "
            "Measures W2, ME1-ME4, ME6, ME8, ME10, ME11, ME15 (SHEET 5: Setup; Accept; Out; Wranglers; Credit; Hornizz; End; Turn-in; ME5 and ME9 are records). "
            "RUN ORDER ON ONE WORLD: free; it may run beside the other cards (it shares no NPC with them). "
            "FALLBACKs: the hops (points 4 and 8, the cage, Hornizz, and point 19 when the follow does not arrive), god mode, the named `.aoedamage 100000 30` clears with their counts recorded "
            "(Scout at point 4, two Scouts at point 8, Mauler and two Scouts by the cage; the clear must spare Melizza, lab check 7.3: a premise reads her alive), "
            "the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), and in every fight after the accept a single-target `.damage 100000` on the foe fought for 15 s, count recorded "
            "(the lab character's damage did not keep her alive against the point-4 Marauders on three w2 runs; a single target never takes her). "
            "The dialog, the accept, the follow, the fights and the turn-in are the lead's own, GM off. "
            "The steps after Accept carry a premise that Melizza has left her spawn (`.gps`): on a world where the escort never starts they cannot be judged, which is the SHEET's \"nelze posoudit\" and needs no `expect_fail`. "
            "No `expect_fail`: the rows play Melizza's escort since update 20261118520000 (R1). "
            "The open D are open, never accepted: D1, D2 (rows wrong; the rows update is in `depends`), D14 (module wrong, item 2: the point-4 Marauders summoned 56-62 yd ahead for 25 s with no attack order, "
            "so they usually vanish alive before she arrives; the fix form is open, an attack order or a longer clock, so ME5 is recorded and no step judges it). "
            "THE MODULE FIXES: none of items 1, 3 and 4 is met by this card; item 2 is recorded as above; items 5-8 are notes (no player way meets them). "
            "A crash-class defect (a raw pointer kept across a timer) is fixed by guids in the module and no step can judge it. "
            "The first run records every text (benilla's, unverified) and the Marauders' fate (lab 7.1); the windows are clock windows from the lines the lead hears. About 7 min."])


AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"


def loot_corpse(name, why):
    """A player's loot of the named corpse: the corpse is picked again (the client clears the target on death), right-clicked, the rows confirmed."""
    return [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), w(0.5), pick(name, every=0.5, mx=16), w(0.5),
            click(name, "One right-clicks the corpse of %s: %s" % (name, why)), w(2.5),
            lua("return trtloot()", "the pending rows confirmed (benilla's LootSlot)"), w(1.5), lua("CloseLoot() return 'closed'"), w(0.5), lua(AUTO_LOOT % ("0", "off")), w(0.5)]


def hop_back(guid, why, kind="creature"):
    """The hop to a spawn by a GM, then a player again: the 2 s a GM's view needs to go."""
    return hop(guid, why, kind) + list(GM_OFF) + [w(2)]


def setup_dal(what, zone_clear="the Burning Blade within 35 yd of her courtyard"):
    acts = start_acts()
    acts += [say(".go creature %d" % DAL_GUID, "FALLBACK, setup: the hop to Dalinda Malem (no game_tele names the place)"), w(8)]
    acts += clear_acts("cd", zone_clear, "Dalinda is faction 10 and immune to NPCs, the clear spares her: lab check 7.3 records the units it hit")
    acts += pick_unit(DAL) + lread("v0", "return trtunit('%s')" % DAL, "Dalinda Malem: alive, within 11 yd of the lead")
    acts += npcinfo("ni0", "FALLBACK, a GM read: Dalinda's flags before the accept")
    acts += aiinfo_read("the selected Dalinda Malem")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("de unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Dalinda is alive and selected after the clear (the clear spares her); otherwise cannot judge"),
           E("npcFlags: 2.", "chat", after="ni0", before="ni0e", mn=1, premise=True,
             quote="Dalinda stands with the quest giver flag (`npcFlags: 2.`) before the accept (DA1); otherwise an earlier run left her running and the card cannot be judged")]
    chk += aiinfo_checks(CLS_DALINDA, "Dalinda Malem", "CreatureEventAI on the rows")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", what, acts, chk, control=True)


def dal_accept():
    acts = dialog_open("dal", DAL, DAL_GUID)
    acts += [accept_act(QT_DA, "acc", "1440 \"%s\"" % QT_DA), w(0.5), hold_until("trtAcc", 1, mx_extra=6, c="acc+1")]
    acts += npcinfo("ni", "FALLBACK, a GM read (DA2): Dalinda's flags and faction at acc+1")
    acts += [hold_until("trtAcc", 3, mx_extra=6, c="acc+3")] + shot("cs", "DA3: a shot at acc+3: she stands up, recorded, not judged (neither a client call nor the wire log reads a stand state)")
    acts += status_read("q1", Q_DA, "1440 after the accept: the server's own state")
    chk = [status_check("q1", Q_DA, "INCOMPLETE", "1440"),
           E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1,
             quote="DA2: the accept starts the escort: Dalinda's npc flags are 0 at acc+1 (`de:294-306`, `esc:517`)"),
           E("Faction: 10.", "chat", after="ni", before="nie", mn=1, quote="DA2: her faction stays 10 (the module sets it to 10 again)")]
    return Step("Accept", "Accept: the lead takes 1440 from Dalinda: her flags 0, faction 10, the shot of her standing up recorded (DA2)", acts, chk, timeout=120)


# The read of her walk: her path (`script_waypoint` 5644, points 1-9) is 121 yd long to where she is 80 yd in a straight line from her
# spawn, and she walks it at 2.5 yd/s from about acc+3 (w2-20261116-035353: 19.2 yd to point 1 in 7.7 s, 20.2 yd on to point 2 in 8.1 s),
# so with no fight on the road she is 80 yd out only at about acc+51; a read at acc+50 could not pass. At acc+60 the walk has 8 s spare
# for the Burning Blade on her road (two fights of about 3.5 s each in that run: 61.5 yd at acc+50, past point 9 at acc+60).
DAL_WALK_AT = 60


def dal_walk():
    a, p = moved_premise("dm", DAL, DAL_AT[0], DAL_AT[1])
    acts = [mark("w0"), lua("trtD = nil return 'de d armed'")] + a
    acts += [lua("trtEscOff = not (trtD and trtD > 2) return 'de escort=' .. (trtEscOff and 'off' or 'on')",
                 "Dalinda has not left her spawn: the escort never started (a world without the script), so the later waits of the card end at once (their premises stay cannot-judge)")]
    acts += [follow_until(DAL, clock_expr("trtAcc", DAL_WALK_AT), mx=200, guard=3, c="the lead follows Dalinda (FollowUnit; god mode keeps him alive on the road) until acc+%d; a Burning Blade on her road outside the Setup's clear (one at 46 yd stood on it: she fought it from acc+29 for a minute, w2-20261116-031714) gets the lead's FALLBACK blow 3 s into her fight, as a player defends his escort" % DAL_WALK_AT)]
    acts += gps_read("wk", DAL, "FALLBACK, a GM read: Dalinda's place at acc+%d" % DAL_WALK_AT)
    acts += gps_dist("wk", DAL_AT[0], DAL_AT[1], lo=80, what="the distance of Dalinda from her spawn") + [mark("wp")]
    acts += gps_dist("wp", DAL_P10[0], DAL_P10[1], hi=30, what="the distance of Dalinda from the path's point 10")
    chk = [p,
           E("de wk ok", "lua", after="wk", before="wke", mn=1,
             quote="DA4: at acc+%d she is more than 80 yd from her spawn (the escort's walk at 2.5 yd/s, the first move 2.5 s after the accept, `esc:30`; point 9 of `script_waypoint` 5644 is 82.5 yd out, 123 yd along her path)" % DAL_WALK_AT),
           E("de wp ok", "lua", after="wp", before="wpe", mn=1,
             quote="DA4: and within 30 yd of the path's point 10 (lab check 7.2 widens it)")]
    return Step("Walk", "Walk: the lead follows Dalinda: at acc+%d she is far from her spawn and near the path's point 10 (DA4)" % DAL_WALK_AT, acts, chk, timeout=300)


def dal_credit():
    a, p = moved_premise("cm", DAL, DAL_AT[0], DAL_AT[1])
    acts = [mark("c0")] + a
    acts += [until("trtfdg('%s', 2, 3) return string.find(trtq('%s'), 'complete', 1, true) ~= nil or trtEscOff == true" % (DAL, QT_DA), every=1, mx=190, mk="c",
                   c="the lead follows Dalinda until 1440 is complete in the quest log (the mark c), at most 190 s"),
             lua("trtC = GetTime() return 'de c'", "the clock of the credit"), w(2)]
    acts += lread("cw", "local d = trtC - (trtAcc or 0) if d >= 90 and d <= 145 then return 'de cwin ok d=' .. string.format('%.0f', d) end return 'de cwin off d=' .. string.format('%.0f', d)",
                  "the credit came in acc+90 .. acc+145")
    acts += lread("ql", "return trtq('%s')" % QT_DA, "1440 in the quest log at c+3")
    acts += status_read("q2", Q_DA, "1440 at c+5: the server's own state")
    chk = [p,
           E("de cwin ok", "lua", after="cw", before="cwe", mn=1, quote="DA5: the credit (point 18) comes in acc+90 .. acc+145 (a widened window: lab check 7.2)"),
           E("de q=complete", "lua", after="ql", before="qle", mn=1, quote="DA5: the quest log's 1440 is complete (`QUEST_EXPLORED` for the group); the rows can never complete it (R1)"),
           E("Quest ID: 1440 - [COMPLETE]", "chat", after="q2", before="q2e", mn=1, quote="DA5: `.quest status 1440` reads \"[COMPLETE]\" (the server's own state)")]
    return Step("Credit", "Credit: at point 18 1440 completes (DA5)", acts, chk, timeout=300)


def dal_end():
    a, p = moved_premise("em", DAL, DAL_AT[0], DAL_AT[1])
    acts = [mark("e0")] + a
    acts += [follow_until(DAL, clock_expr("trtC", 17), mx=60, guard=3, c="the lead follows Dalinda to her end at point 19 until c+17")]
    acts += [until("return trtC ~= nil and GetTime() - trtC >= 22", every=0.5, mx=60, mk="c22", c="c+22: she has gone")]
    acts += hop_back(DAL_GUID, "FALLBACK: the hop back to her spawn (a GM), where she is back 25 s after the end")
    acts += [hold_until("trtC", 26, mx_extra=20, mk="c26", c="c+26: the window of her return opens")]
    acts += [until("TargetByName('%s', true) return UnitExists('target') and UnitName('target') == '%s'" % (DAL, DAL), every=0.5, mx=100, mk="back",
                   c="Dalinda is back at her spawn and selected (the mark back), at most 50 s")]
    acts += npcinfo("nf", "FALLBACK, a GM read (DA6): her flags after the return") + [mark("ee")]
    chk = [p,
           E("gone 5644", "wire", after="e0", within=24, mn=1,
             quote="DA6: at point 19 she disappears: wire `gone 5644` in c .. c+20 (the step begins at about c+4, so e0 .. e0+24 holds it; `esc:256-287`)"),
           E("seen 5644", "wire", after="c22", before="ee", mn=1, quote="DA6: she is back at her spawn 25 s later: wire `seen 5644` for the lead who hopped there (c+25 .. c+60)"),
           E("npcFlags: 2.", "chat", after="nf", before="nfe", mn=1, quote="DA6: the quest giver flag is back (`.npc info` after the return)")]
    return Step("End", "End: she disappears at point 19 and is back at her spawn 25 s later, flag 2 again (DA6)", acts, chk, timeout=260)


def dal_turnin():
    acts = status_read("qp", Q_DA, "1440 before the turn-in: complete and not yet rewarded")
    acts += hop_back(VAH_GUID, "FALLBACK: the hop to Vahlarriel Demonslayer, the ender (670 yd)")
    acts += dialog_open("vah", VAH, VAH_GUID)
    acts += turnin_acts(QT_DA, "1440 \"%s\"" % QT_DA)
    acts += lread("tq", "return trtq('%s')" % QT_DA, "1440 after the turn-in: out of the log", wait=0.5)
    acts += status_read("qr", Q_DA, "1440 after the turn-in: the server's own state")
    chk = [status_check("qp", Q_DA, "COMPLETE", "1440"),
           E("de q=absent", "lua", after="tq", before="tqe", mn=1, quote="DA10: the turn-in at Vahlarriel took 1440 out of the log"),
           E("Rewarded: Yes", "chat", after="qr", before="qre", mn=1, quote="DA10: `.quest status 1440` reads \"Rewarded: Yes\" after the turn-in")]
    return Step("Turn-in", "Turn-in: the lead hands in 1440 at Vahlarriel Demonslayer (DA10)", acts, chk, timeout=150)


DAL_HEAD = ("Lead faction: One (Alliance): 1440 is Alliance only. Dalinda Malem is faction 10 and immune to NPCs. "
            "FALLBACKs: the hop to her, god mode, the named `.aoedamage 100000 30` clear of the Burning Blade (about nine, count recorded; the clear spares her) and the same blow 3 s into any fight of hers on the road (counted), the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). "
            "The dialog, the accept, the follow and the turn-in are the lead's own, GM off. About %d min.")


def card_dalinda():
    steps = finish(setup_dal("Setup: the lead stands by Dalinda Malem in her courtyard, the Burning Blade cleared, her AI class read (W2)"),
                   [dal_accept(), dal_walk(), dal_credit(), dal_end(), dal_turnin()])
    add("de-dalinda", "Return-to-Vahlarriel",
        "Desolace: the lead escorts Dalinda Malem to the end: the accept, the walk, the credit, her return, the turn-in (DA2-DA6, DA10)",
        steps, 260, SETUP_WHY + "; the Burning Blade's clear (the courtyard's trash)", None, {}, [
            DAL_HEAD % 4 + " Measures W2, DA2, DA4-DA6, DA10 (SHEET 5: Setup; Accept; Walk; Credit; End; Turn-in; DA3 is a record: a shot, not judged). "
            "RUN ORDER ON ONE WORLD: de-dalinda-lost first (it ends with Dalinda back at her spawn and 1440 abandoned), then this card, then de-iruxos (it stands in the same courtyard). "
            "The steps after Accept carry a premise that Dalinda has left her spawn (`.gps`): on a world where the escort never starts they cannot be judged (\"nelze posoudit\"), which needs no `expect_fail`. "
            "No `expect_fail`: the rows play Dalinda's escort since update 20261118520000 (R1). "
            "The open D are open, never accepted: D3, D4 (rows wrong; the rows update is in `depends`). "
            "No module defect of 8.2 is met by this card (item 6 is a note: Dalinda's no-op faction call; a player cannot see it). The quests chain is read from quest_template: 1437, 1465, 1438 and 1439 (each PrevQuestId the one before, 1440's 1439) are given as rewarded."])


def lost_steps():
    setup = setup_dal("Setup: the lead stands by Dalinda Malem in her courtyard, the Burning Blade cleared, her AI class read (W2)")
    acc = dal_accept()
    a, p = moved_premise("lm", DAL, DAL_AT[0], DAL_AT[1])
    acts = [hold_until("trtAcc", 8, mx_extra=6, c="acc+8")] + a
    acts += legs(([DAL_AWAY[0], DAL_AWAY[1]], "the lead runs 140 yd south-east of her spawn: beyond the escort's 100 yd, out of combat"))
    acts += walk_fallback("aw", DAL_AWAY[0], DAL_AWAY[1], FB_AWAY, 30, "the walk did not bring the lead within 30 yd of the far point: the stand by `.go xyz`")
    acts += [mark("l"), lua("trtL = GetTime() return 'de l'", "the clock of the arrival"),
             until("return string.find(trtq('%s'), 'failed', 1, true) ~= nil" % QT_DA, every=0.5, mx=44, mk="f", c="1440 fails in the quest log (the mark f), at most 22 s"),
             lua("trtF = GetTime() return 'de f'", "the clock of the failure"), w(1)]
    acts += lread("ql", "return trtq('%s')" % QT_DA, "1440 in the quest log after the failure")
    acts += status_read("q2", Q_DA, "1440 at f+3: the server's own state")
    chk = [p,
           E("de q=failed", "lua", after="ql", before="qle", mn=1, quote="DA7: the lead beyond 100 yd out of combat fails 1440: the quest log's 1440 is failed in l .. l+20 (`esc:216-247`)"),
           E("Quest ID: 1440 - [FAILED]", "chat", after="q2", before="q2e", mn=1, quote="DA7: `.quest status 1440` reads \"[FAILED]\" at f+3 (the server's own state)")]
    away = Step("Away", "Away: the lead runs 140 yd off: 1440 fails (DA7)", acts, chk, timeout=240)
    b = lread("bq", "return trtq('%s')" % QT_DA, "1440 in the quest log before the hop back: failed in Away")
    b += [hold_until("trtF", 5, mx_extra=6, c="f+5"), mark("b0")] + hop_back(DAL_GUID, "FALLBACK: the hop back to her spawn (a GM)")
    b += [hold_until("trtF", 28, mx_extra=40, mk="f28", c="f+28: she is back")]
    b += [until("TargetByName('%s', true) return UnitExists('target') and UnitName('target') == '%s'" % (DAL, DAL), every=0.5, mx=100, mk="bk", c="Dalinda is selected at her spawn (the mark bk), at most 50 s")]
    b += npcinfo("nf", "FALLBACK, a GM read (DA7): her flags after the return") + [mark("be")]
    b += [lua("return trtabandon('%s')" % QT_DA, "the lead abandons the failed 1440 so the next card starts clean"), w(1)]
    b += status_read("q3", Q_DA, "1440 after the abandon: out of the log")
    bchk = [E("de q=failed", "lua", after="bq", before="bqe", mn=1, premise=True,
              quote="1440 failed in Away; otherwise the escort never ran (she stood at her spawn) and her return cannot be judged"),
            E("seen 5644", "wire", after="b0", before="be", mn=1,
              quote="DA7: she is put home, disappears and comes back: wire `seen 5644` at her spawn in b0 .. be (the lead hops there; the module's return is 25 s after the end of the escort)"),
            E("npcFlags: 2.", "chat", after="nf", before="nfe", mn=1, quote="DA7: the quest giver flag is back after the lost check (`.npc info`)"),
            E("Quest ID: 1440 - [NONE]", "chat", after="q3", before="q3e", mn=1, premise=True,
              quote="1440 is out of the quest log after the abandon (the next card's start); otherwise recorded")]
    # the abandon needs no judgment of its own; the premise above is a record of it
    back = Step("Back", "Back: the lead hops to her spawn: she is back, flag 2, and 1440 is abandoned (DA7)", b, bchk, timeout=150)
    return setup, acc, away, back


def card_dalinda_lost():
    setup, acc, away, back = lost_steps()
    steps = finish(setup, [acc, away, back])
    add("de-dalinda-lost", "Return-to-Vahlarriel",
        "Desolace: the lead runs far from Dalinda Malem: 1440 fails and she goes home (DA2, DA7)",
        steps, 130, SETUP_WHY + "; the Burning Blade's clear (the courtyard's trash)", None, {}, [
            DAL_HEAD % 2 + " Measures W2, DA2, DA7 (SHEET 5: Setup; Accept; Away; Back). "
            "RUN ORDER ON ONE WORLD: this card first, then de-dalinda (the same NPC: this one ends with her back at her spawn and 1440 failed and abandoned), then de-iruxos. "
            "The Away leg is a walk to a point 140 yd south-east of her spawn with the named `.go xyz` as the FALLBACK. The Away and Back steps carry a premise that Dalinda has left her spawn at acc+8: on a world where the escort never starts they cannot be judged. "
            "No `expect_fail`: the rows play Dalinda's escort since update 20261118520000 (R1); the open D (D3, D4) are open, never accepted, and the rows update is in `depends`. "
            "DA8 and DA9 (her death, the group's lost rule) are not judged: she cannot be attacked and the card is one player."])


# ==== de-iruxos
def iruxos_setup():
    acts = start_acts()
    acts += hop(32541, "FALLBACK, setup: the hop to the Hand of Iruxos crystal (no game_tele names the place)", "object")
    acts += clear_acts("ci", "the Burning Blade within 35 yd of the crystal", "Dalinda is faction 10 and immune: the clear spares her: lab check 7.3 records the units it hit")
    acts += [say(".quest add %d" % Q_IR, "FALLBACK, setup: the quest by `.quest add` (the giver is 1800 yd away and is not what is tested)"), w(2)]
    acts += lread("pk0", "return 'de pick=' .. trtcount(14523)", "the Demon Pick 14523 in the bags after the add", wait=0.5)
    acts += [lua("if trtcount(14523) == 0 then TargetUnit('player') SendChatMessage('.additem 14523 1', 'SAY') return 'de pick=fallback' end return 'de pick=given'",
                 "FALLBACK, named: the add gave no Demon Pick (SHEET 6.10), so `.additem` does; recorded"), w(2)]
    acts += status_read("q0", Q_IR, "5381 after the add: the server's own state")
    acts += pick_unit(DAL) + aiinfo_read("Dalinda Malem in the courtyard (the world proof)")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2)] + gps_probe("gp") + [mark("su")]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_IR, "chat", after="q0", before="q0e", mn=1, premise=True,
             quote="5381 is on the quest log, not complete (`Commands.cpp:4276`); otherwise the add did not give it and the card cannot be judged"),
           E("de pick=", "lua", after="pk0", before="pk0e", mn=1, premise=True, quote="the pick read is recorded"),
           F("seen 11876", "wire", after="s0", before="su", premise=True,
             quote="IR1: no Demon Spirit is seen over the Setup (the hop and the clear use nothing); otherwise an earlier use's spirit is still there and the card cannot be judged")]
    chk += aiinfo_checks(CLS_DALINDA, "Dalinda Malem", "CreatureEventAI on the rows")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Setup: Orko stands at the crystal with 5381 and the Demon Pick, the Burning Blade cleared, the world read on Dalinda (W2)", acts, chk, control=True)


def iruxos_use():
    acts = [lua("trtU = GetTime() return trtuse(14523)", "Orko uses the Demon Pick from the bags (UseContainerItem): the spell cursor is up"), mark("u"),
            A({"left_click": {"object": 32541}}, "Orko left-clicks the crystal: the pick's spell (18559, a 5 s cast) lands on the object (IR1)"), w(14), mark("ue")]
    chk = [E("seen 11876", "wire", after="u", within=10, mn=1,
             quote="IR1: the pick on the crystal summons a Demon Spirit 11876 at the cast's end: wire `seen 11876` in u .. u+10 (18559 casts 5 s, castingTimeIndex 6 as Opening 6478; `de:45-54`; "
                   "the rows: the crystal's use script, R1)"),
           E("attack start by 11876 on player", "wire", after="u", within=14, mn=1,
             quote="IR1: and it attacks the user: a wire attack start of 11876 on Orko in u .. u+14")]
    return Step("Use", "Use: Orko uses the Demon Pick on the crystal: a Demon Spirit appears and attacks (IR1)", acts, chk, timeout=120)


def iruxos_kill():
    acts = [mark("k0")] + pick_unit("Demon Spirit") + lread("kv", "return trtunit('Demon Spirit')", "the Demon Spirit is selected and alive")
    acts += [lua("trtSpirit = (UnitName('target') == 'Demon Spirit' and UnitHealth('target') > 0) "
                 "if not trtSpirit then TargetUnit('player') SendChatMessage('.npc summon 11876', 'SAY') return 'de spirit=summoned' end return 'de spirit=came'",
                 "FALLBACK, named: no spirit came (a world without the script), so a temporary one is summoned at Orko (`.npc summon`, never `.npc add`): the loot click "
                 "below then has a corpse and the run goes on; the step stays cannot-judge on the premise above"), w(2)]
    acts += pick_unit("Demon Spirit")
    acts += fight_acts("Demon Spirit", "ds", "kf", "k", 60, "Orko")
    acts += loot_corpse("Demon Spirit", "the Demon Box 13542 (100 %)")
    acts += lread("ql", "return trtq('%s')" % QT_IR, "5381 in the quest log after the loot")
    chk = [E("de unit=ok", "lua", after="kv", before="kve", mn=1, premise=True, quote="a Demon Spirit stands selected and alive; otherwise no use summoned one and the step cannot be judged"),
           E("Demon Spirit dies.", "combat", after="k0", within=120, mn=1, quote="IR5: Orko kills the Demon Spirit: \"Demon Spirit dies.\" in k0 .. k0+120 (the combat log)"),
           E("de q=complete", "lua", after="ql", before="qle", mn=1, quote="IR5: the Demon Box drops (100 %) and 5381's objectives are done: the quest log's 5381 is complete")]
    return Step("Kill", "Kill: Orko kills the Demon Spirit and loots the Demon Box: 5381 completes (IR5)", acts, chk, timeout=300)


def iruxos_again():
    acts = lread("av", "return 'de spirit=' .. (trtSpirit and 'came' or 'none')", "whether the Use step's spirit came (the Kill step's read)")
    acts += lread("aq", "return trtq('%s')" % QT_IR, "5381 in the quest log before the second use: complete, the pick still in the bags")
    acts += [lua("trtU2 = GetTime() return trtuse(14523)", "item 3: Orko uses the Demon Pick again, 5381 complete (no spirit lives: the first fell in Kill)"), mark("ua"),
             A({"left_click": {"object": 32541}}, "item 3: the second use lands on the crystal (a 5 s cast; nothing hits Orko now, so it completes)"), w(12), mark("uae")]
    chk = [E("de spirit=came", "lua", after="av", before="ave", mn=1, premise=True,
             quote="the Use step's spirit came (on a world with no crystal script the Kill step summoned one by FALLBACK): otherwise the step cannot be judged"),
           E("de q=complete", "lua", after="aq", before="aqe", mn=1, premise=True, quote="5381 is complete before the second use; otherwise the step cannot be judged"),
           F("seen 11876", "wire", after="ua", before="uae",
             quote="item 3 FIXED: with 5381 complete the pick on the crystal summons no second spirit: no wire `seen 11876` in ua .. uae (the cast's end is about ua+5); red on the C++ worlds "
                   "until the module fix (a check of 5381 incomplete, and the object in use while a spirit lives) lands: an open fix, never accepted; the rows copy the fix")]
    return Step("Again", "Again: Orko, 5381 complete, uses the pick on the crystal again: no second Demon Spirit comes (item 3)", acts, chk, timeout=90)


def iruxos_turnin():
    acts = status_read("qp", Q_IR, "5381 before the turn-in: complete and not yet rewarded")
    acts += hop_back(TAIGA_GUID, "FALLBACK: the hop to Taiga Wisemane, the ender (1800 yd)")
    acts += dialog_open("tai", TAIGA, TAIGA_GUID)
    acts += turnin_acts(QT_IR, "5381 \"%s\"" % QT_IR)
    acts += lread("tq", "return trtq('%s')" % QT_IR, "5381 after the turn-in: out of the log", wait=0.5)
    acts += status_read("qr", Q_IR, "5381 after the turn-in: the server's own state")
    chk = [status_check("qp", Q_IR, "COMPLETE", "5381"),
           E("de q=absent", "lua", after="tq", before="tqe", mn=1, quote="IR7: the turn-in at Taiga Wisemane took 5381 out of the log"),
           E("Rewarded: Yes", "chat", after="qr", before="qre", mn=1, quote="IR7: `.quest status 5381` reads \"Rewarded: Yes\" after the turn-in")]
    return Step("Turn-in", "Turn-in: Orko hands in 5381 at Taiga Wisemane (IR7)", acts, chk, timeout=150)


def card_iruxos():
    steps = finish(iruxos_setup(), [iruxos_use(), iruxos_kill(), iruxos_again(), iruxos_turnin()])
    add("de-iruxos", "Hand-of-Iruxos",
        "Desolace: Orko uses the Demon Pick on the Hand of Iruxos crystal, kills the Demon Spirit and turns in 5381 (IR1, IR5, IR7)",
        steps, 240, SETUP_WHY + "; the Burning Blade's clear (the courtyard's trash)", None, {}, [
            "Lead faction: Orko alone (Horde): 5381 is Horde only. Measures W2, IR1, IR5, IR7 (SHEET 5: Setup; Use; Kill; Turn-in, with Again added for item 3). "
            "RUN ORDER ON ONE WORLD: after de-dalinda (it stands in Dalinda's courtyard and its Burning Blade clear is the same; the W2 read is on Dalinda, who must be back at her spawn); the other cards in parallel. "
            "FALLBACKs: the hop to the crystal (`.go object 32541`), god mode, `.quest add 5381` (the giver is 1800 yd away) and `.additem 14523` if the add did not give the pick (named, recorded), the named `.aoedamage 100000 30` clear of the Burning Blade (about fourteen, count recorded), "
            "the fight's `.aoedamage` 60 s in (count recorded), the hop to Taiga, the reads; when no spirit came (a world without the script) a temporary one by `.npc summon 11876` (named, recorded) so the loot click has a corpse and the run goes on. "
            "The uses of the pick, the fight, the loot and the turn-in are Orko's own, GM off. "
            "No `expect_fail`: the rows summon the spirit from the crystal's use script since update 20261118520000 (R1); on a world without it Kill and Again carry a premise (a spirit came in Use) and cannot be judged; "
            "Turn-in (IR7, base data) is judged on both. "
            "THE MODULE FIX: the Again step (no `seen 11876` when Orko uses the pick again with 5381 complete: SHEET 8.2 item 3, the crystal has no quest check and no use state) judges the FIXED behaviour: "
            "it is red on the C++ worlds until the module fix lands, an open fix, never accepted; the rows copy it (update 20261118520000, in `depends`). "
            "The fix's in-use half (no second spirit while one lives) is not played by one player: the pick is a 5 s cast that a hit aborts (18559 interruptFlags 31, `Unit.cpp:1004`), "
            "so a second use under the spirit's blows never lands on any world. "
            "The open D (D5) are open. About 4 min."])


# ==== de-kragaru
def kragaru_setup():
    acts = start_acts()
    acts += hop_back(AZORE_GUID, "FALLBACK, setup: the hop to Azore Aldamort, the giver of 6027 (no game_tele names the place)")
    acts += dialog_open("aza", AZORE, AZORE_GUID)
    acts += [accept_act(QT_KR, "acc", "6027 \"%s\"" % QT_KR), w(1)]
    acts += lread("gm0", "return 'de gem=' .. trtcount(15766)", "the Gem of the Serpent 15766 in the bags after the accept (the source item)", wait=0.5)
    acts += [lua("if trtcount(15766) == 0 then TargetUnit('player') SendChatMessage('.additem 15766 1', 'SAY') return 'de gem=fallback' end return 'de gem=given'",
                 "FALLBACK, named: the accept gave no gem, so `.additem` does; recorded"), w(2)]
    acts += status_read("q0", Q_KR, "6027 after the accept: the server's own state")
    acts += [say(".gm on", "FALLBACK, setup: the hop to the statue"), w(1), say(".go object 12609", "FALLBACK, setup: the hop to the Serpent Statue"), w(8)]
    acts += clear_acts("ck", "the Slitherblade within 40 yd of the statue", "lab check 7.3 records the units it hit")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2)] + gps_probe("gp") + [mark("su")]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_KR, "chat", after="q0", before="q0e", mn=1, premise=True,
             quote="6027 is on the quest log, not complete; otherwise Azore did not give it and the card cannot be judged"),
           E("de gem=", "lua", after="gm0", before="gm0e", mn=1, premise=True, quote="the gem read is recorded"),
           F("seen 12369", "wire", after="s0", before="su", premise=True,
             quote="KR1: no Lord Kragaru is seen over the Setup (the hop and the clear use nothing); otherwise an earlier summon is still there and the card cannot be judged"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: One stands at the Serpent Statue with 6027 and the gem, the Slitherblade cleared", acts, chk, control=True)


def gem_use(mk, note):
    return [lua("trtU = GetTime() return trtuse(15766)", "One uses the Gem of the Serpent from the bags: the spell cursor is up"), mark(mk),
            A({"left_click": {"object": STATUE}}, note)]


def kragaru_use():
    acts = gem_use("u", "One left-clicks the Serpent Statue: the gem's spell (19470, a 5 s cast) lands on the object (KR1)")
    acts += [w(11)] + gps_read("kg", "Lord Kragaru", "FALLBACK, a GM read: Lord Kragaru's place at u+12")
    acts += gps_dist("kg", STATUE_AT[0], STATUE_AT[1], hi=6, what="the distance of Lord Kragaru from the statue")
    acts += pick_unit("Lord Kragaru") + aiinfo_read("Lord Kragaru, the summon (the world's class, recorded)")
    chk = [E("seen 12369", "wire", after="u", within=14, mn=1,
             quote="KR1: the gem on the statue summons Lord Kragaru 12369: wire `seen 12369` in u .. u+14 (19470 casts 5 s, castingTimeIndex 6; then the module at once, the rows' `gos` 2 s later: both inside)"),
           E("de kg ok", "lua", after="kg", before="kge", mn=1, quote="KR1: at about u+12 he stands within 6 yd of the statue (`.gps`)")]
    chk += aiinfo_checks(CLS_KRAGARU, "Lord Kragaru", "CreatureEventAI on both worlds (KR6): recorded")
    return Step("Use", "Use: One uses the Gem of the Serpent on the statue: Lord Kragaru appears at it (KR1)", acts, chk, timeout=120)


def kragaru_kill():
    acts = [mark("k0")] + pick_unit("Lord Kragaru")
    acts += fight_acts("Lord Kragaru", "kr", "kf", "k", 100, "One")
    acts += [lua("trtK = GetTime() return 'de k'", "the clock of the kill")]
    acts += loot_corpse("Lord Kragaru", "the Book of the Ancients 15803 (100 %)")
    acts += lread("ql", "return trtq('%s')" % QT_KR, "6027 in the quest log after the loot")
    chk = [E("Lord Kragaru dies.", "combat", after="k0", within=150, mn=1, quote="KR5: One kills Lord Kragaru: \"Lord Kragaru dies.\" in k0 .. k0+150 (the combat log)"),
           E("de q=complete", "lua", after="ql", before="qle", mn=1, quote="KR5: the Book of the Ancients drops and 6027 is complete in the quest log")]
    return Step("Kill", "Kill: One kills Lord Kragaru and loots the Book of the Ancients: 6027 completes (KR5)", acts, chk, timeout=400)


def kragaru_again():
    acts = lread("ak", "return 'de killed=' .. tostring(trtDie['Lord Kragaru'] or 0) .. ' clock=' .. (trtK and 'set' or 'none')", "the first Kragaru fell in Kill (the death record and the kill's clock)")
    acts += [mark("a0"), lua("for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:15803:', 1, true) then "
                             "PickupContainerItem(b, s) DeleteCursorItem() return 'de book=deleted' end end end return 'de book=none'",
                             "the lead destroys the Book of the Ancients (a player's own delete): 6027 is open again and the statue can be tried a second time"), w(2)]
    acts += status_read("q1", Q_KR, "6027 after the book is gone: open again")
    acts += [hold_until("trtK", 125, mx_extra=40, mk="a125", c="k+125: the 120 s lockout (from the first use, before the kill) is over; his corpse still stands (out of combat 310 s)")]
    acts += gem_use("ua", "item 4: One uses the gem again on the statue, the corpse of the first Kragaru still on the map") + [w(14), mark("uae")]
    chk = [E("de killed=1 clock=set", "lua", after="ak", before="ake", mn=1, premise=True,
             quote="the first Kragaru died in Kill (one \"Lord Kragaru dies.\" line, the kill's clock set); otherwise the lockout and the corpse are not what the step measures and it cannot be judged"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_KR, "chat", after="q1", before="q1e", mn=1, premise=True,
             quote="6027 is open again after the book was destroyed; otherwise the quest stays complete and the use cannot summon (KR2): the step cannot be judged"),
           E("seen 12369", "wire", after="ua", before="uae", mn=1,
             quote="item 4 FIXED: 125 s after the kill, with the first Kragaru's corpse still on the map, a second use summons a new Lord Kragaru: wire `seen 12369` in ua .. ua+14 (a 5 s cast, then the module at once or the rows 2 s later); "
                   "red on the C++ worlds until the module fix (`IsAlive()` of the guid in `CheckCanStartEvent`) lands, an open fix, never accepted; the rows copy it")]
    return Step("Again", "Again: the lead destroys the book and uses the gem again 125 s after the kill: a new Kragaru comes (item 4)", acts, chk, timeout=300)


def kragaru_book():
    n = "Lord Kragaru"
    acts = [mark("b0"), lua("trtB0 = GetTime() trtSawK = nil trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtInT = nil trtKd0 = trtDie['%s'] or 0 return 'de book fight armed'" % n,
                            "the fight's counts start afresh; the deaths are counted from here")]
    acts += [A({"melee": True}, "One holds melee with the second Kragaru as a player does"),
             until("trtfg({'%s'}, 100) if UnitName('target') == '%s' and UnitHealth('target') > 0 then trtSawK = true end "
                   "return (trtDie['%s'] or 0) > trtKd0 or (not trtSawK and GetTime() - trtB0 > 20)" % (n, n, n), every=0.25, mx=int(260 / 0.25), mk="bk", face=True,
                   c="One fights the second Kragaru down (a swing only within 9.9 yd; FALLBACK `%s` 100 s in, count recorded) until his \"dies.\" line; "
                     "no living Kragaru in 20 s (no second one came) ends it at once" % AOE),
             A({"melee": False}, "the melee hold ends"), w(1)]
    acts += [lua("if trtcount(15803) == 0 then TargetUnit('player') SendChatMessage('.additem 15803 1', 'SAY') return 'de book=fallback' end return 'de book=held'",
                 "FALLBACK, named: the Book of the Ancients back by `.additem` for the turn-in (its loot is KR5, judged in Kill; a name click here could take the first, "
                 "looted corpse, still on the map, and a click with nothing to do stops the run)"), w(2)]
    acts += lread("ql2", "return trtq('%s')" % QT_KR, "6027 in the quest log before the turn-in")
    chk = [E("de q=complete", "lua", after="ql2", before="ql2e", mn=1, premise=True, quote="6027 is complete again (the book back); otherwise the turn-in cannot be judged")]
    return Step("Book", "Book: the lead kills the second Kragaru; the book is given back by a named FALLBACK for the turn-in (6027 complete)", acts, chk, timeout=330)


def kragaru_turnin():
    acts = status_read("qp", Q_KR, "6027 before the turn-in: complete and not yet rewarded")
    acts += hop_back(AZORE_GUID, "FALLBACK: the hop to Azore Aldamort, the ender")
    acts += dialog_open("aza2", AZORE, AZORE_GUID)
    acts += turnin_acts(QT_KR, "6027 \"%s\"" % QT_KR)
    acts += lread("tq", "return trtq('%s')" % QT_KR, "6027 after the turn-in: out of the log", wait=0.5)
    acts += status_read("qr", Q_KR, "6027 after the turn-in: the server's own state")
    chk = [status_check("qp", Q_KR, "COMPLETE", "6027"),
           E("de q=absent", "lua", after="tq", before="tqe", mn=1, quote="KR8: the turn-in at Azore Aldamort took 6027 out of the log"),
           E("Rewarded: Yes", "chat", after="qr", before="qre", mn=1, quote="KR8: `.quest status 6027` reads \"Rewarded: Yes\" after the turn-in")]
    return Step("Turn-in", "Turn-in: the lead hands in 6027 at Azore Aldamort (KR8)", acts, chk, timeout=150)


def card_kragaru():
    steps = finish(kragaru_setup(), [kragaru_use(), kragaru_kill(), kragaru_again(), kragaru_book(), kragaru_turnin()])
    add("de-kragaru", "Book-of-the-Ancients",
        "Desolace: the lead summons Lord Kragaru with the Gem of the Serpent, kills him, and turns in 6027 (KR1, KR5, KR8; item 4)",
        steps, 420, SETUP_WHY + "; the Slitherblade's clear (the statue's trash)", None, {}, [
            "Lead faction: One (Alliance): 6027 is open to any race. Measures KR1, KR5, KR8 (SHEET 5: Setup; Use; Kill; Turn-in, with Again and Book added for item 4; KR3, a second use while Kragaru lives, is not played: on the C++ worlds his blows abort the 5 s cast and nothing is measured, on the rows he may not attack, the cast lands and a second Kragaru breaks the Kill). "
            "RUN ORDER ON ONE WORLD: free; it may run beside the other cards (it shares no NPC with them). "
            "FALLBACKs: the hop to Azore and to the statue (`.go object 12609`), god mode, `.additem 15766` if the accept gave no gem (named, recorded), the named `.aoedamage 100000 30` clear of the Slitherblade (count recorded), "
            "the fights' `.aoedamage` 100 s in (count recorded), `.additem 15803 1` in Book only if the book is not in the bags (named, recorded: its loot is judged once, in Kill), the hop back to Azore, the reads. The dialogs, the use of the gem, the fights, the loot, the destroy of the book and the turn-in are the lead's own, GM off. "
            "No `expect_fail`: the rows summon Kragaru from the statue's own row (SHEET 5 Expected: green on the rows within the windows). "
            "THE MODULE FIX: the Again step judges the FIXED behaviour of SHEET 8.2 item 4 (the statue waits for the last Kragaru to leave the map, and his corpse counts: after the 120 s lockout the next player waits up to five minutes): "
            "a second use 125 s after the kill with the first corpse still standing must summon a new Kragaru; it is red on the C++ worlds until the module fix (`IsAlive()` of the guid) lands, an open fix, never accepted; the rows copy the fix (update 20261118520000, in `depends`). "
            "D6 (the lockout and the despawn time) is open. About 7 min."])


# ==== de-magnet
MAG_FOES = ["Magrami Spectre"]
# the rows updates a card needs beyond the zone's first
EXTRA_DEPENDS = {"de-magnet": ["rows:20261118610000"]}


def magnet_setup():
    acts = start_acts()
    acts += hop_back(HORN_GUID, "FALLBACK, setup: the hop to Hornizz Brimbuzzle, the giver of 6134 (no game_tele names the place)")
    acts += dialog_open("hor", HORN, HORN_GUID)
    acts += [accept_act(QT_GM, "acc", "6134 \"%s\"" % QT_GM), w(1)]
    acts += lread("cr0", "return 'de crate=' .. trtcount(15848)", "the Crate of Ghost Magnets 15848 in the bags after the accept (the source item)", wait=0.5)
    acts += [lua("if trtcount(15848) == 0 then TargetUnit('player') SendChatMessage('.additem 15848 1', 'SAY') return 'de crate=fallback' end return 'de crate=given'",
                 "FALLBACK, named: the accept gave no crate, so `.additem` does; recorded"), w(2)]
    acts += status_read("q0", Q_GM, "6134 after the accept: the server's own state")
    acts += [say(".gm on", "FALLBACK, setup: the hop to the focus"), w(1), say(".go object %d" % FOCUS, "FALLBACK, setup: the hop to the Ghost Magnet Spell Focus"), w(8)]
    acts += clear_acts("cm", "the Undead Ravagers and the Necromancer within 40 yd of the focus", "lab check 7.3 records the units it hit (about six)")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2)]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_GM, "chat", after="q0", before="q0e", mn=1, premise=True,
             quote="6134 is on the quest log, not complete; otherwise Hornizz did not give it and the card cannot be judged"),
           E("de crate=", "lua", after="cr0", before="cr0e", mn=1, premise=True, quote="the crate read is recorded"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: One stands by the Ghost Magnet Spell Focus with 6134 and the crate, the trash cleared", acts, chk, control=True)


def magnet_place():
    acts = [lua("trtP = GetTime() return trtuse(15848)", "One uses the Crate of Ghost Magnets from the bags: the spell (19588) places the magnet within 30 yd of the focus"), mark("p"), w(12)]
    # The Ghost Magnet 177746 is a server-only object (its template's GENERIC serverOnly is set, gameobject_template data2 in
    # 20260508192404_world.sql:7548), so no client is ever sent it (GameObject.cpp:1287): the wire shows the spell landing, and the
    # magnet's own AI puts its aura 177749 at the magnet's place (desolace.cpp:403-419), which GM2 reads.
    chk = [E("spell 19588 by player hit", "wire", after="p", within=8, mn=1,
             quote="GM1: the crate within 30 yd of the focus places the Ghost Magnet 177746 (a core spell; both modes): wire `spell 19588 by player hit` in p .. p+8; "
                   "the magnet itself is server-only and never reaches a client, its aura (GM2) shows where it stands"),
           E("go+ 177749 ", "wire", after="p", within=10, mn=1,
             quote="GM2: the magnet sets its aura 177749 unless one stands within 30 yd: wire `go+ 177749` in p .. p+10 (the rows send it since update 20261118610000)")]
    return Step("Place", "Place: One places the Ghost Magnet with the crate: the magnet and its aura appear (GM1, GM2)", acts, chk, timeout=90)


def magnet_spectres():
    acts = [mark("sp0")]
    acts += [until("TargetByName('Magrami Spectre', true) return UnitExists('target') and UnitName('target') == 'Magrami Spectre'", every=0.5, mx=160, mk="sp1",
                   c="a Magrami Spectre is in view and selected (the mark sp1), at most 80 s"),
             lua("trtSpecOff = not (UnitExists('target') and UnitName('target') == 'Magrami Spectre') trtS1 = GetTime() return 'de spectres came=' .. (trtSpecOff and 'none' or 'yes')",
                 "the clock of the first spectre; none in 80 s (the rows have no magnet script) lets the later waits of the card end at once")]
    acts += aiinfo_read("the selected Magrami Spectre (the world proof)") + [clear_target(), w(0.5)]
    # A green spectre is hostile (faction 16) but the module never starts its attack (desolace.cpp:509-515, UpdateAI 517-535 only
    # fights a victim it has): it attacks by proximity (ScriptedAI.cpp:27-45) within the aggro radius, 18 yd less the level
    # difference and at least 5 yd (Creature.cpp:2070-2115), and after its point it walks back about its spawn (w2-20261116-034804:
    # 0xf130002d287a1677 reached the magnet at 03:49:32 and walked to -2299.1 1393.6 at once). The lead, far above level 38-39,
    # stood 2 yd from the magnet and none came within 5 yd of him at the right moment: he walks up to a hostile spectre, no swing.
    acts += [until("for i = 1, 6 do TargetNearestEnemy() if UnitExists('target') and UnitName('target') == 'Magrami Spectre' and UnitIsEnemy('player', 'target') "
                   "and not UnitIsDead('target') then return true end end ClearTarget() return trtSpecOff == true", every=0.5, mx=100, mk="sp2",
                   c="a green (hostile) Magrami Spectre is selected, at most 50 s; a blue one is neutral (template faction 7) and is passed over"),
             A({"melee": True}, "the lead walks up to the hostile spectre as a player does (the hold only walks and faces; no swing)"),
             until("return UnitAffectingCombat('player') or trtSpecOff == true", every=0.5, mx=60, mk="sp3",
                   c="the spectre attacks the lead once he stands within its reach, at most 30 s"),
             lua("trtS3 = GetTime() return 'de s3'", "the clock of the spectre's attack"),
             A({"melee": False}, "the hold ends; the spectre's own attack goes on"), w(1)]
    # GM5 is read here: the curse comes 5-9 s after the spectre has a victim (its curseTimer, urand(5000, 9000) from Reset, counts down only while
    # it has one, `de:481-483`, `de:517-531`) and a cast of 2 s; w2-20261116-063312 had the attack at 06:34:43.3 and "You are afflicted by Curse of the
    # Fallen Magram." at 06:34:53.8, in this step; the aura stays on the lead, so no second cast came in Fight (`de:524-525`)
    acts += [hold_until("trtS3", 14, mx_extra=20, c="sp3+14: the curse's 9 s and its 2 s cast are over")]
    acts += [hold_until("trtP", 64, mx_extra=20, c="p+64: the first minute of the magnet is over; the lead stands by the magnet, no swing first (they turn hostile at it)")]
    acts += lread("sc", "return 'de spectres=' .. tostring(trtCnt['m'] or 0)", "a record, not judged: GM6's count is read from the wire log's `seen 11560` lines")
    acts += gps_probe("gp") + [mark("sp9")]
    chk = [E("seen 11560 ", "wire", after="sp0", before="sp9", mn=4,
             quote="GM3: spectres come every 3-8 s, up to eight, walking to the magnet: at least four wire `seen 11560` in the window (p+13 .. p+70, widened from p+3 .. p+60 because the step begins after Place)"),
           E("attack start by 11560 on player", "wire", after="sp0", before="sp9", mn=1,
             quote="GM4: at the magnet a spectre turns green and hostile (faction 16) and attacks the lead: a wire attack start of 11560 on One in the window "
                   "(One walks up to a hostile one and does not swing first; the attack is the core's proximity aggro)"),
           E("Curse of the Fallen Magram", "combat", after="sp3", before="sp9", mn=1,
             quote="GM5: the spectre casts Curse of the Fallen Magram on its victim 5-9 s after its attack starts (`de:517-531`): a combat log line naming it in sp3 .. the step's end (at least sp3+14)")]
    chk += aiinfo_checks(CLS_SPECTRE, "the Magrami Spectre", "CreatureEventAI on the rows")
    return Step("Spectres", "Spectres: spectres come to the magnet; one turns hostile, attacks and curses the lead (GM3-GM5)", acts, chk, timeout=240)


def magnet_fight():
    acts = [mark("f0"), lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtInT = nil return 'de fight armed'", "the fight's counts start afresh"),
            A({"melee": True}, "the lead holds melee with the selected spectre as a player does"),
            until("trtfg({ 'Magrami Spectre' }, 8) return (trtDie['Magrami Spectre'] or 0) >= 4 or trtSpecOff == true", every=0.5, mx=int(260 / 0.5), mk="fk", face=True,
                  c="the lead fights the spectres down by the magnet (a swing only within 9.9 yd; FALLBACK `%s` 8 s into a fight, count recorded: the spectres leave 120 s after their summon and a fight of the lab character's blows took 37 s, w2-20261116-204852) until four \"Magrami Spectre dies.\" lines are read; "
                    "no spectre came in Spectres (a world without the script) ends it at once" % AOE),
            A({"melee": False}, "the melee hold ends"), w(1), mark("frm")]
    acts += lread("fr", "return 'de fight aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDie['Magrami Spectre'] or 0) .. ' plasm=' .. trtcount(15849)",
                  "a record, not judged: the FALLBACK blows, the swings, the deaths and the plasm looted")
    acts += [lua("local n = trtcount(15849) if n < 8 then TargetUnit('player') SendChatMessage('.additem 15849 ' .. (8 - n), 'SAY') return 'de plasm=fallback ' .. (8 - n) end return 'de plasm=held'",
                 "FALLBACK, named: the eight Ghost-o-plasm of 6134 by `.additem` (the corpses are not looted: a name click takes the nearest Magrami Spectre, living or already looted, "
                 "and a click with nothing to do stops the run; the card does not wait out the second and third magnet, GM9); recorded"), w(2)]
    acts += lread("ql", "return trtq('%s')" % QT_GM, "6134 in the quest log after the plasm")
    chk = [E("Magrami Spectre dies.", "combat", after="f0", before="frm", mn=4, quote="GM7: the lead kills the spectres: four \"Magrami Spectre dies.\" lines (these entries only; the fight ends at the fourth)")]
    return Step("Fight", "Fight: the lead fights the spectres by the magnet (GM7); the plasm is given by a named FALLBACK for the turn-in", acts, chk, timeout=420)


def magnet_turnin():
    acts = status_read("qp", Q_GM, "6134 before the turn-in: complete and not yet rewarded")
    acts += hop_back(HORN_GUID, "FALLBACK: the hop to Hornizz Brimbuzzle, the ender")
    acts += dialog_open("hor2", HORN, HORN_GUID)
    acts += turnin_acts(QT_GM, "6134 \"%s\"" % QT_GM)
    acts += lread("tq", "return trtq('%s')" % QT_GM, "6134 after the turn-in: out of the log", wait=0.5)
    acts += status_read("qr", Q_GM, "6134 after the turn-in: the server's own state")
    chk = [status_check("qp", Q_GM, "COMPLETE", "6134"),
           E("de q=absent", "lua", after="tq", before="tqe", mn=1, quote="GM11: the turn-in at Hornizz took 6134 out of the log"),
           E("Rewarded: Yes", "chat", after="qr", before="qre", mn=1, quote="GM11: `.quest status 6134` reads \"Rewarded: Yes\" after the turn-in")]
    return Step("Turn-in", "Turn-in: the lead hands in 6134 at Hornizz Brimbuzzle (GM11)", acts, chk, timeout=150)


def card_magnet():
    steps = finish(magnet_setup(), [magnet_place(), magnet_spectres(), magnet_fight(), magnet_turnin()])
    add("de-magnet", "Ghost-o-plasm-Round-Up",
        "Desolace: the lead places the Ghost Magnet, fights the Magrami Spectres and turns in 6134 (GM1-GM5, GM7, GM11)",
        steps, 400, SETUP_WHY + "; the Undead Ravagers' and Necromancer's clear (the focus's trash)", None, {}, [
            "Lead faction: One (Alliance): 6134 is open to any race. Measures GM1-GM5, GM7, GM11 (SHEET 5: Setup; Place; Spectres; Fight; Turn-in; GM6 and GM8 are not judged). "
            "RUN ORDER ON ONE WORLD: free; it may run beside the other cards (it shares no NPC with them), but not beside de-melizza's Hornizz turn-in at the same instant. "
            "FALLBACKs: the hops (Hornizz, the focus `.go object 99892`), god mode, `.additem 15848` if the accept gave no crate (named, recorded), the named `.aoedamage 100000 30` clear of the Ravagers and the Necromancer (about six, count recorded), "
            "the fight's `.aoedamage` 90 s into a fight (count recorded), and `.additem 15849` for the eight Ghost-o-plasm (named, recorded: the corpses are not looted, a name click may take a living or an already looted spectre and stop the run, so the 80 % drop is not judged; "
            "the card does not wait out the second and third magnet's 120 s auras, GM9, so a SHEET point (several magnets) is shortened to one). "
            "The dialogs, the use of the crate, the fights and the turn-in are One's own, GM off; One stands by the magnet and swings only once a spectre is in reach (they run in hostile only at the magnet). "
            "KNOWN FAILS: none. The rows play the magnet and the spectres since update 20261118610000 (a use row started when the spell summons the magnet, core d6eb2e806), so every step is judged on both modes. "
            "The open D (D7) are open, never accepted; the rows update is in `depends`. No module defect of 8.2 is met here. About 6 min."])


# ==== the caravan
def cv_reset_acts():
    """The reset (a GM's, recorded, not a player's way): the caravan's leader dies and is respawned at his spawn with nothing selected."""
    return pick_unit(CORK) + [say(".die", "FALLBACK, a GM reset (named, recorded): the caravan's leader dies, so the caravan goes and starts afresh"), w(3), NO_TARGET, w(1),
                              mark("r"), lua("trtR = GetTime() return 'de r'", "the clock of the reset"), say(".respawn", "FALLBACK, a GM reset: the leader is respawned at his spawn with nothing selected"), w(0.5),
                              say(".go creature %d" % CORK_GUID, "FALLBACK, a GM reset: the lead hops to Cork, now at his spawn (the respawn moves the corpse there, Creature.cpp:482-484), "
                                  "in case he died where his loop had taken him"), w(1.5)]


# A Deepstrider Giant (4686) wanders the road and fights the caravan when it meets it: in w2-20261117-034918 one killed Rigger during
# the ambushes and failed the caravan. The lead defends the caravan from it in an ambush fight as a player would; it is not counted.
CV_WANDER = ["Deepstrider Giant"]
# The Kolkar of the camps by the road join a fight at the stop on their own: in w2-20261117-050446 a Kolkar Scout (4633) shot Cork during
# Ambush 1 and held him in combat after the last ambusher died, so the escort stood still (`still d=0.0`) until it was killed. After the
# counted fight the lead defends the caravan from such a native while Cork is in combat, as a player would; only a native in combat is fought.
# The demons of Mannoroc Coven by the southern road do the same: in w1-20261117-075036 a Nether Maiden (4679) killed a kodo at 07:58:19
# while the lead waited for Cork to leave combat after an ambush, and the caravan failed. The camp also holds Doomwarders, Nether
# Sorceresses and Lesser Infernals of the ambush names: one of them in combat after the counted fight holds Cork the same way.
CV_NATIVE = ["Kolkar Centaur", "Kolkar Scout", "Kolkar Mauler", "Kolkar Windchaser", "Kolkar Battle Lord", "Kolkar Destroyer",
             "Nether Maiden", "Nether Sister", "Doomwarder Captain", "Mana Eater", "Doomwarder", "Nether Sorceress", "Lesser Infernal"]
CV_ON = "return 'de caravan=' .. ((trtCvOff == nil) and 'unread' or (trtCvOff and 'off' or 'on'))"
# A failed caravan (a kodo or Rigger died: `SummonedCreatureJustDied`, FailEscort, "Gizelton Caravan failed.") never says another line: every
# later wait ends at once instead of running to its maximum (w2-20261116-105413 sat 54 min after the kodo fell at 11:01:56).
CV_LOST = "trtq('%s') == 'de q=failed' or trtq('%s') == 'de q=failed'" % (QT_C1, QT_C2)


def cv_probe(tag):
    """Rigger is the caravan's first summon (r+2): none in view at r+10 means the world has no caravan script (a world without the script).
    The flag lets every later wait of the card end at once and the steps after the reset read it as their premise."""
    return [until("TargetByName('%s', true) return UnitExists('target') and UnitName('target') == '%s'" % (RIGGER, RIGGER), every=0.5, mx=20,
                  c="Rigger Gizelton in view, at most 10 s"),
            lua("trtCvOff = not (UnitExists('target') and UnitName('target') == '%s') return 'de caravan probe'" % RIGGER,
                "no Rigger in view: the caravan did not start"), NO_TARGET, w(0.5)] + lread(tag, CV_ON, "a record: the caravan started (Rigger came) or not", wait=0.5)


def cv_on(p):
    """A judged step after the reset carries its own premise: the caravan started. Returns (actions, check)."""
    return [lua("trtNoFol = nil return 'de follow allowed'", "the leader may be followed again (a fight before may have stopped it)")] + \
        lread(p + "o", CV_ON, "the caravan started in the reset (Rigger came)", wait=0.5), \
        E("de caravan=on", "lua", after=p + "o", before=p + "oe", mn=1, premise=True,
          quote="the caravan started in the reset (Rigger came at r+2); otherwise the world has no caravan script (a world without the script) and the step cannot be judged")


def say_clear(key):
    """A caravan line read before its step is the old loop's, not this caravan's: in w2-20261117-103353 Rigger's 7475 came at 10:34:34 during
    the Setup (the loop before the reset), the follow ended at once and the stop was read 230 yd ahead of the caravan (it yelled at 10:37:25)."""
    return lua("trtSay['%s'] = nil return 'de say cleared %s'" % (key, key), "a line read before the step is the old loop's: forgotten")


def cv_stop(p, name, key, cp, fb, fbwhy, ptext, what):
    """The lead follows the caravan to its stop at `cp`; the zone yell `key` has been read. Returns (actions, checks)."""
    a, pr = moved_premise(p + "m", CORK, CORK_AT[0], CORK_AT[1], lo=10)
    oa, oc = cv_on(p)
    acts = [mark(p + "0"), say_clear(key)] + oa + a
    acts += [until("trtfd('%s', 2) return trtSay['%s'] ~= nil or trtCvOff == true" % (esc(CORK), key), every=0.5, mx=int(260 / 0.5), mk=p + "y",
                   c="the lead follows the caravan (FollowUnit) until the zone yell %s has been read (the mark %sy), at most 260 s; no caravan (the reset's probe) ends it at once" % (key, p)),
             lua("trtA = GetTime() return 'de a'", "the clock of the yell")]
    acts += walk_fallback(p + "w", cp[0], cp[1], fb, 40, fbwhy)
    acts += pick_unit(name) + npcinfo(p + "n", "FALLBACK, a GM read: %s's flags at the stop" % name)
    return acts, [oc, pr]


def cv_accept(p, giver, giver_entry, qt, qid, cp, what):
    oa, oc = cv_on(p)
    acts = oa + [lua("if trtCvOff then SendChatMessage('.npc summon %d', 'SAY') return 'de giver=summoned' end return 'de giver=caravan'" % giver_entry,
                     "FALLBACK, named: no caravan came (the reset's probe), so a temporary %s is summoned at the lead (`.npc summon`, never `.npc add`) for the dialog: "
                     "a click on a unit that is not there stops the run; the step stays cannot-judge on its premise. Never where the caravan runs" % giver), w(2)]
    # the giver stops where his place in the caravan puts him, not at the leader's point: in w2-20261116-065219 Rigger stood at (-1824.1, 2220.9),
    # 18 yd from point 14, and the click from the stop aborted `out of range: a .go to "Rigger Gizelton" first` (the client's service range is 5.56 yd)
    acts += pick_unit(giver) + [
        lua("trtNc = 0 return 'de near armed'", "the follow's tick count starts afresh"),
        until("return trtnear(5, '%s') or trtCvOff == true" % esc(giver), every=0.5, mx=80,
              c="the lead walks up to %s (FollowUnit, a player's) until he has been within 9.9 yd of him for five ticks in a row (2 s of follow: the client's "
                "service range is 5.56 yd), at most 40 s; no caravan (the summoned giver stands at the lead) ends it at once" % giver)]
    acts += dialog_open(p + "g", giver, giver)
    acts += [accept_act(qt, p + "acc", "%d \"%s\"" % (qid, qt)), w(0.5)]
    acts += pick_unit(CORK) + [hold_until("trtAcc", 12, mx_extra=8, c="acc+12")] + npcinfo(p + "f", "FALLBACK, a GM read: the caravan leader's faction at acc+12")
    acts += [hold_until("trtAcc", 20, mx_extra=8, c="acc+20")] + moved_read(p + "v", CORK, cp[0], cp[1], lo=10, what="the distance of the caravan leader from the stop")
    acts += pick_unit(giver) + [lua("if trtCvOff and UnitName('target') == '%s' then SendChatMessage('.die', 'SAY') return 'de giver=removed' end return 'de giver=kept'" % giver,
                                    "FALLBACK, named: the summoned %s goes again (only where no caravan came)" % giver), w(1), NO_TARGET, w(0.5)]
    return acts, oc


def cv_ambush(p, n, foes, key, kills, entries, aoe=90, wait_foe=None):
    # The follow to the stop fights nothing: the ambushers come with the line (`Ambush` summons them, then `DoTalk`, de:822-842), and a fight on
    # the way took a swing with no turn (w2-20261116-103021 Ambush 2: `swing refused: facing` 1 s into the step). The fight holds melee, as the
    # Wranglers' does: the lead's own swings at 9.9 yd were refused for range (10:37:55 there, 11:01:33 in w2-20261116-105413).
    oa, _oc = cv_on(p)
    acts = [mark(p + "0"), say_clear(key)] + oa
    acts += [lua("trtDs0 = trtds(%s) trtHL = nil trtFg0 = nil trtInT = nil trtSwT = nil trtKeep = true return 'de ambush armed'" % lst(foes),
                 "the deaths are counted from here (the second half's ambushers share their names); the last fight's swing clocks start afresh (a stale clock swung "
                 "before the hold turned: w2-20261117-034918 Ambush 2)"),
             until("trtfw('%s', {}, nil) return trtSay['%s'] ~= nil or trtCvOff == true or %s" % (esc(CORK), key, CV_LOST), every=0.5, mx=int(200 / 0.5), mk=p + "z",
                   c="the lead follows the caravan to the stop until the ambush's line %s has been read (the mark %sz), at most 200 s; no caravan or a failed one ends it at once" % (key, p)),
    ] + ([until("TargetByName('%s', true) return (UnitExists('target') and UnitName('target') == '%s' and UnitHealth('target') > 0) or trtCvOff == true or %s" % (esc(wait_foe), esc(wait_foe), CV_LOST), every=0.5, mx=60, mk=p + "s",
                c="the lead waits until a living %s is sighted by name (the mark %ss), at most 30 s; no caravan or a failed one ends it at once" % (wait_foe, p))] if wait_foe else []) + [
             NO_TARGET, w(0.5),
             lua("trtNoFol = true return 'de follow off'", "no follow of Cork from here to the step's end: the fight owns the facing"),
             A({"walk": 1}, "the lead takes one step, as a player who leaves a follow does: a movement start ends the follow of Cork (`host_walk.rs:285`), which left running steered the facing back to Cork every frame against the hold's turn (`swing refused: facing` 11:04:03 in i3-20261117-105324 Ambush 2, the held Doomwarder standing still at 2.1 yd while the hold turned 30-65 degrees every 0.2-0.5 s)"),
             A({"melee": True}, "the lead holds melee with the unit he has selected, as a player does: turned to it and within reach"),
             until("trtfw('%s', %s, %d, true) return trtds(%s) - trtDs0 >= %d or trtCvOff == true or %s" % (esc(CORK), lst(foes + CV_WANDER), aoe, lst(foes), kills, CV_LOST), every=0.5, mx=int(240 / 0.5), mk=p + "k", face=True,
                   c="the lead defends the caravan (a swing only within 9.9 yd; FALLBACK single-target `.damage 100000` on the selected foe %d s into a fight, count recorded, never `.aoedamage` among the caravan) until %d more \"X dies.\" lines of the ambushers are read (the mark %sk), at most 240 s; a failed caravan ends it at once" % (aoe, kills, p)),
             lua("trtCq = 0 return 'de natives armed'", "Cork's quiet ticks are counted from here"),
             until("local function nf() if not (UnitExists('target') and UnitHealth('target') > 0 and UnitAffectingCombat('target') and CheckInteractDistance('target', 4)) then return false end "
                   "local u = UnitName('target') for _, m in ipairs(%s) do if u == m then return true end end return false end "
                   "if nf() then trtfg(%s, %d, true) trtCq = 0 return false end "
                   "for _, n in ipairs(%s) do TargetByName(n, true) if nf() then trtfg(%s, %d, true) trtCq = 0 return false end end "
                   "TargetByName('%s', true) if UnitName('target') == '%s' then FollowUnit('target') if UnitAffectingCombat('target') then trtCq = 0 else trtCq = trtCq + 1 end end "
                   "return trtCq >= 4 or trtCvOff == true or %s" % (lst(CV_NATIVE), lst(CV_NATIVE), aoe, lst(CV_NATIVE), lst(CV_NATIVE), aoe, esc(CORK), esc(CORK), CV_LOST), every=0.5, mx=int(90 / 0.5), mk=p + "n", face=True,
                   c="the lead defends the caravan from a native Kolkar in combat (a camp by the road joins the stop's fight; the same FALLBACK blow as the fight) until Cork has been out of combat for four ticks in a row (2 s, the mark %sn), at most 90 s; a failed caravan ends it at once" % p),
             A({"melee": False}, "the melee hold ends"), w(1)]
    acts += moving_read(p + "v", CORK, "FALLBACK, a GM read: the caravan leader's place, 8 s apart")
    return acts


def cv_ambush_checks(p, entries, line_text, key, kills_each, quote_pre):
    chk = [cv_on(p)[1]]
    for entry, nm, cnt in entries:
        chk.append(E("seen %d " % entry, "wire", after=p + "0", before=p + "k", mn=cnt,
                     quote="%s: %d `seen %d` (%s) come at the stop, each on a random caravan member (`de:832-862`; the rows: Cork's EventAI, R1)" % (quote_pre, cnt, entry, nm)))
        chk.append(E("%s dies." % nm, "combat", after=p + "0", before=p + "ve", mn=cnt,
                     quote="%s: the lead kills them: %d \"%s dies.\" lines (these entries only)" % (quote_pre, cnt, nm)))
    chk.append(E(line_text, "chat", after=p + "0", before=p + "k", mn=1, quote="%s: the stop's line %s (benilla's text, unverified: a tolerant substring)" % (quote_pre, key)))
    chk.append(E("de %sv moving" % p, "lua", after=p + "v", before=p + "ve", mn=1,
                 quote="item 1 FIXED: after the ambusher count falls the caravan moves on: the leader is more than 3 yd further 8 s apart in the next 20 s (a stall by an ambusher gone alive, `de:815-819`, would show as `still`); "
                       "red on the C++ worlds only when the stall happens, until the module fix (`SummonedCreatureDespawn` drops the count) lands: an open fix, never accepted; the rows copy it"))
    return chk


def cv_credit(p, key, qt, qid, line_text, quote_pre):
    oa, oc = cv_on(p)
    acts = [mark(p + "0"), say_clear(key)] + oa + [until("trtfd('%s', 2) return trtSay['%s'] ~= nil or trtCvOff == true or %s" % (esc(CORK), key, CV_LOST), every=0.5, mx=int(260 / 0.5), mk=p + "c",
                                 c="the lead follows the caravan until the credit line %s has been read (the mark %sc), at most 260 s; no caravan or a failed one ends it at once" % (key, p)),
            lua("trtC = GetTime() return 'de c'", "the clock of the credit"), hold_until("trtC", 2, mx_extra=6, c="c+2")]
    acts += lread(p + "q", "return trtq('%s')" % qt, "%d in the quest log at c+2" % qid)
    acts += [hold_until("trtC", 5, mx_extra=6, c="c+5")] + pick_unit(CORK) + npcinfo(p + "f", "FALLBACK, a GM read: the leader's faction at c+5")
    chk = [oc, E(line_text, "chat", after=p + "0", before=p + "c", mn=1, quote="%s: the credit line %s (benilla's text, unverified: a tolerant substring) at the complete point" % (quote_pre, key)),
           E("de q=complete", "lua", after=p + "q", before=p + "qe", mn=1,
             quote="%s: %d is complete for the group in the quest log within c-2 .. c+5 (`QUEST_EXPLORED` within 100 yd, `Player.cpp:15994`); the rows can never complete it (R1)" % (quote_pre, qid)),
           E("Faction: 35.", "chat", after=p + "f", before=p + "fe", mn=1, quote="%s: the caravan's faction is back to 35 at c+5" % quote_pre)]
    return acts, chk


def cv_turnin(p, qt, qid, quote_pre):
    acts = status_read(p + "p", qid, "%d before the turn-in: complete and not yet rewarded" % qid)
    acts += hop_back(SMEED_GUID, "FALLBACK: the hop to Smeed Scrabblescrew, the ender")
    acts += dialog_open(p + "s", "Smeed Scrabblescrew", SMEED_GUID)
    acts += turnin_acts(qt, "%d \"%s\"" % (qid, qt))
    acts += lread(p + "t", "return trtq('%s')" % qt, "%d after the turn-in: out of the log" % qid, wait=0.5)
    acts += status_read(p + "r", qid, "%d after the turn-in: the server's own state" % qid)
    chk = [status_check(p + "p", qid, "COMPLETE", str(qid)),
           E("de q=absent", "lua", after=p + "t", before=p + "te", mn=1, quote="%s: the turn-in at Smeed Scrabblescrew took %d out of the log" % (quote_pre, qid)),
           E("Rewarded: Yes", "chat", after=p + "r", before=p + "re", mn=1, quote="%s: `.quest status %d` reads \"Rewarded: Yes\" after the turn-in" % (quote_pre, qid))]
    return acts, chk


def cv_setup():
    # The caravan runs its loop on its own (desolace.cpp:1027-1037 starts it 2 s after a spawn, POINT_END 281), so Cork is seldom at
    # his spawn; `.go creature` from another map lands on the spawn and takes the live place only on the creature's own map
    # (Commands.cpp:9281-9285): in w2-20261116-033050 and -034243 the one hop from map 0 found no Cork, and the reset had nothing to kill.
    acts = start_acts(cv=True)
    acts += [say(".go creature %d" % CORK_GUID, "FALLBACK, setup: the hop to Cork Gizelton's map (no game_tele names the place)"), w(8),
             say(".go creature %d" % CORK_GUID, "FALLBACK, setup: the hop again, on his map: to his live place, wherever his loop has taken him"), w(4)]
    # an earlier run can leave Cork dead at his spawn (w2-20261116-062548: `seen 11625 hp 0/1764` at the spawn, `de unit=dead`); the card's own
    # Reset kills and respawns him anyway, so the setup respawns a dead one first (the same GM reset, named) and hops to him again
    acts += pick_unit(CORK) + [lua("if UnitExists('target') and UnitName('target') == '%s' and UnitIsDead('target') then SendChatMessage('.respawn', 'SAY') "
                                   "return 'de cork=respawned' end return 'de cork=alive'" % CORK,
                                   "FALLBACK, a GM reset (named, recorded): a Cork an earlier run left dead is respawned at his spawn"), w(4),
                               say(".go creature %d" % CORK_GUID, "FALLBACK, setup: the hop to Cork again, wherever he stands now"), w(4)]
    # a Cork an earlier run left far along his loop respawns out of view: the reset's `.die` 1300 yd from his spawn left the corpse there
    # 11 s, and Rigger appeared at the spawn unseen (w1-20261117-044321; i3-20261117-040435 killed him 57 yd from it and saw Rigger at r+2):
    # the setup resets him once first, so the judged reset finds him near his spawn
    acts += pick_unit(CORK) + [say(".die", "FALLBACK, a GM reset in the setup (named, recorded): Cork dies where his loop has taken him"), w(3), NO_TARGET, w(1),
                               say(".respawn", "FALLBACK, a GM reset in the setup: Cork is respawned at his spawn"), w(14),
                               say(".go creature %d" % CORK_GUID, "FALLBACK, setup: the hop to Cork at his spawn"), w(4)]
    # a `.respawn` 4 s after a `.die` far along the loop left Cork dead on all three caravan runs of w2-20261117-055533, w1-20261117-055548 and
    # w2-20261117-065106 (no `creature_respawn` DELETE on the console; `de unit=dead` at v0), while the same command 26-31 s after the death worked:
    # the setup repeats the `.respawn` on the selected dead Cork every 8 s until he lives, at most 60 s, then hops to him again
    acts += [lua("trtRsT = GetTime() return 'de cork retry armed'", "the first retry comes 8 s after this"),
             until("TargetByName('%s', true) if UnitName('target') ~= '%s' then return false end if not UnitIsDead('target') then return true end "
                   "if GetTime() - trtRsT >= 8 then trtRsT = GetTime() SendChatMessage('.respawn', 'SAY') end return false" % (CORK, CORK), every=0.5, mx=int(60 / 0.5),
                   c="FALLBACK, a GM reset in the setup (named): a Cork still dead after the `.respawn` is respawned again with him selected, every 8 s, until he lives, at most 60 s"),
             say(".go creature %d" % CORK_GUID, "FALLBACK, setup: the hop to Cork, now alive at his spawn"), w(4)]
    acts += pick_unit(CORK) + lread("v0", "return trtunit('%s')" % CORK, "Cork Gizelton: alive and selected")
    acts += aiinfo_read("the selected Cork Gizelton")
    acts += [clear_target(), w(0.5)]
    chk = [E("de unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True, quote="Cork Gizelton is alive and selected where his loop has taken him; otherwise the caravan is gone and the card cannot be judged")]
    chk += aiinfo_checks(CLS_CORK, "Cork Gizelton", "CreatureEventAI on the rows")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return acts, chk


def cv_reset_step():
    acts = cv_reset_acts()
    acts += [hold_until("trtR", 5, mx_extra=6, c="r+5")] + pick_unit(CORK) + npcinfo("rn", "FALLBACK, a GM read (GZ2): Cork's flags at r+5")
    acts += [hold_until("trtR", 9, mx_extra=6, c="r+9")] + list(GM_OFF) + [w(1)] + cv_probe("cv") + [mark("re")]
    chk = [E("seen 11626", "wire", after="r", within=8, mn=1,
             quote="GZ1: 2 s after Cork spawns his Rigger (11626) is summoned: wire `seen 11626` in r .. r+8; on a rows world Cork stands (R1)"),
           E("seen 11564", "wire", after="r", within=8, mn=2, quote="GZ1: and the two kodos (11564): two wire `seen 11564` in r .. r+8"),
           E("npcFlags: 0.", "chat", after="rn", before="rne", mn=1, quote="GZ2: the start clears Cork's quest flag: `npcFlags: 0.` at r+5 (`esc:517`); on the rows he keeps flag 2 (R1)")]
    return Step("Reset", "Reset: the caravan is reset by a GM: Rigger and two kodos appear, Cork's flag is 0 (GZ1, GZ2)", acts, chk, timeout=120)


# Each bottom stop summons one Doomwarder, one Nether Sorceress and one Lesser Infernal (Ambusher[0..8], de:642-653; Ambush, de:826-842), not
# three of one kind: w2-20261116-103021 saw one `seen` of each at point 28 (0x...7a1677, 7a1678, 7a1679), and the Sorceress the lead left alone
# killed a kodo (10:38:36 "Gizelton Caravan Kodo dies.", "Gizelton Caravan failed.").
CP_BOTTOM_FOES = [(4677, "Doomwarder", 1), (4684, "Nether Sorceress", 1), (4676, "Lesser Infernal", 1)]
BOTTOM_NAMES = [n for _e, n, _c in CP_BOTTOM_FOES]
# The FALLBACK blow comes early at the bottom stops: a kodo fell 42 s into ambush 1 (w2-20261116-103021) and 25 s into ambush 2
# (w2-20261116-105413), and a kodo's death fails the caravan. On rows a kodo fell 29 s into ambush 1 while the lead
# fought the first of three (w1-20261117-030717): the blow comes at 8 s, as at the top stops.
BOTTOM_AOE = 8
CP_TOP_FOES = [(12977, "Kolkar Ambusher", 2), (12976, "Kolkar Waylayer", 2)]
BOTTOM_LINES = [("7330", "Demons appear hungry", "4677"), ("7331", "What am I paying you for", "4684"), ("7332", "Only if I were about five feet taller", "4676")]
TOP_LINES = [("7310", "you call yourself a body guard", None), ("7311", "Mister body guard", None), ("7312", "You're fired", None)]


def bottom_steps():
    setup_acts, setup_chk = cv_setup()
    setup = Step("Setup", "Setup: One stands by Cork Gizelton where his loop has taken him, his AI class read (W2)", setup_acts, setup_chk, control=True)
    reset = cv_reset_step()
    sa, sp = cv_stop("st", RIGGER, "7475", CP14, FB_CP14, "the follow did not bring the lead within 40 yd of point 14: the stand by `.go xyz`", "7475", "GZ3")
    stop = Step("Stop", "Stop: the lead follows the caravan to point 14: Rigger yells and offers the quest (GZ3)", sa, sp + [
                E("asking for assistance", "chat", after="st0", within=260, mn=1,
                  quote="GZ3: at point 14 Rigger Gizelton yells 7475 \"... asking for assistance ...\" in the step (r+90 .. r+150 widened; benilla's text, unverified: a tolerant substring)"),
                E("npcFlags: 2.", "chat", after="stn", before="stne", mn=1, quote="GZ3: Rigger's quest flag is on at the stop: `npcFlags: 2.` (`.npc info`)")], timeout=420)
    # a camp creature (11576) 25 yd from point 14 engaged the moving caravan after the accept and held it there (w2-20261116-200949, 20:15:50)
    stop.actions += [say(".aoedamage 100000 35", "FALLBACK, named: the camp by point 14 is cleared before the accept (One's valid targets only: the caravan is spared)"), w(1)]
    acc_acts, acc_on = cv_accept("ac", RIGGER, 11626, QT_C1, Q_C1, CP14, "")
    acc = Step("Accept", "Accept: the lead takes 5943 from Rigger: 12 s later Cork's faction is 495 and the caravan moves (GZ5)", acc_acts, [acc_on,
        E("Faction: 495.", "chat", after="acf", before="acfe", mn=1, quote="GZ5: 10 s after the accept the leader's faction is 495 (`.npc info` at acc+12)"),
        E("de acv ok", "lua", after="acv", before="acve", mn=1, quote="GZ5: at acc+20 the leader is more than 10 yd from point 14: the caravan moves")], timeout=150)
    amb = []
    for i, (key, text, _e) in enumerate(BOTTOM_LINES, 1):
        p = "a%d" % i
        acts = cv_ambush(p, i, BOTTOM_NAMES, key, 3, CP_BOTTOM_FOES, aoe=BOTTOM_AOE)
        chk = cv_ambush_checks(p, CP_BOTTOM_FOES, text, key, 3, "GZ6")
        amb.append(Step("Ambush %d" % i, "Ambush %d: a Doomwarder, a Nether Sorceress and a Lesser Infernal attack the caravan at its stop: the lead kills them and the caravan moves on (GZ6)" % i,
                        acts, chk, timeout=480))
    ca, cc = cv_credit("cr", "7333", QT_C1, Q_C1, "Wow! We did it", "GZ9")
    credit = Step("Credit", "Credit: at point 42 Rigger says his line and 5943 completes (GZ9)", ca, cc, timeout=480)
    ta, tc = cv_turnin("tn", QT_C1, Q_C1, "GZ23")
    turnin = Step("Turn-in", "Turn-in: the lead hands in 5943 at Smeed Scrabblescrew (GZ23)", ta, tc, timeout=150)
    return setup, [reset, stop, acc] + amb + [credit, turnin]


def card_caravan_bottom():
    setup, rest = bottom_steps()
    steps = finish(setup, rest)
    add("de-caravan-bottom", "Gizelton-Caravan",
        "Desolace: the lead rides the Gizelton Caravan's first half: the stop, the accept, three ambushes, the credit, the turn-in (GZ1-GZ3, GZ5, GZ6, GZ9, GZ23)",
        steps, 900, SETUP_WHY + "; the GM reset of the caravan (its leader dies and respawns)", None, {}, [
            CARAVAN_HEAD % "de-caravan-bottom first, then de-caravan-top (each resets the caravan: one after the other, never at once; leave about 2 min between them so the previous caravan's summons are gone)" +
            " Measures W2, GZ1-GZ3, GZ5, GZ6, GZ9, GZ23 (SHEET 5: Setup; Stop; Accept; Ambush 1-3; Credit; Turn-in, with Reset added for GZ1 and GZ2, which a control Setup cannot carry an `expect_fail` for). About 15 min."])


# ==== the caravan's second half
def top_setup():
    acts, chk = cv_setup()
    acts += cv_reset_acts() + [hold_until("trtR", 9, mx_extra=6, c="r+9")]
    sa, _pr = cv_stop("ts", RIGGER, "7475", CP14, FB_CP14, "the follow did not bring the lead within 40 yd of point 14: the stand by `.go xyz`", "7475", "")
    acts += list(GM_OFF) + [w(1)] + cv_probe("cv") + sa
    acts += cv_accept("tc", RIGGER, 11626, QT_C1, Q_C1, CP14, "")[0]
    for i, line in enumerate(BOTTOM_LINES, 1):
        acts += cv_ambush("tb%d" % i, i, BOTTOM_NAMES, line[0], 3, CP_BOTTOM_FOES, aoe=BOTTOM_AOE)
    ca, _cc = cv_credit("tr", "7333", QT_C1, Q_C1, "Wow! We did it", "")
    acts += ca
    # its own limit: the first half takes about 12 min from the reset (w2-20261116-103021: reset 10:31:28, ambush 1 10:37:54); with none the
    # card's whole timeout was the limit and a failed caravan held the slot 54 min (w2-20261116-105413)
    return Step("Setup", "Setup: One plays 5943 through as a player (the reset, the stop, the accept, the three ambushes, the credit): not judged; the caravan is on its way to the camp", acts, chk, control=True,
                timeout=1500)


def card_caravan_top():
    setup = top_setup()
    # the camp
    camp = [mark("g0"), say(FB_CP141, "FALLBACK: the lead hops ahead of the caravan to point 141, the Vendor-Tron's stand, GM off (a GM is sent what a player is not: every unit at the camp is sent after g0)"), w(8)]
    camp += gps_probe("gp") + [mark("g2")]
    camp += [until("TargetByName('Cork Gizelton', true) return (UnitExists('target') and UnitName('target') == 'Cork Gizelton' and CheckInteractDistance('target', 2)) or trtCvOff == true or " + CV_LOST, every=0.5, mx=int(900 / 0.5), mk="cp",
                   c="Cork Gizelton arrives within 11 yd of the lead, who stands at the camp's point (the mark cp), at most 900 s; no caravan ends it at once"),
             lua("trtCp = GetTime() return 'de cp'", "the clock of the arrival"), w(12), mark("cps"), clear_target(), w(0.5)]
    camp += [until("return trtSay['7505'] ~= nil or trtCvOff == true or " + CV_LOST, every=0.5, mx=int(700 / 0.5), mk="lv", c="Cork's leave line 7505 has been read (the mark lv), at most 700 s: the camp lasts 10 min; no caravan ends it at once"),
             w(6), mark("lve")]
    cchk = [F("seen 12245", "wire", after="g0", before="g2",
              quote="GZ18: the vendors start hidden: no Vendor-Tron 1000 (12245) is seen over the hop to the camp before the caravan comes (the hop with GM off, g0 .. g0+10; the `.gps` probe puts a chat line in the window); "
                    "the rows show the vendor always (R1)"),
            E("seen 12245", "wire", after="cp", before="cps", mn=1, quote="GZ10: the camp shows the Vendor-Tron when the caravan arrives: wire `seen 12245` in cp .. cp+12 (GM off; widened from 5 s: the lead stands at the camp's point and Cork comes within 11 yd a few seconds before he stops)"),
            E("So sorry to leave a customer", "chat", after="cp", before="lve", mn=1,
              quote="GZ11: at the camp's end Cork says 7505 \"So sorry to leave a customer ...\" (cp+590 .. cp+620; benilla's text, unverified: a tolerant substring)"),
            E("gone 12245", "wire", after="lv", before="lve", mn=1, quote="GZ11: the Vendor-Tron is hidden again: wire `gone 12245` in lv .. lv+5")]
    camp_step = Step("Camp", "Camp: at the first camp the Vendor-Tron is hidden before the caravan and shown with it, and hidden at the end (GZ10, GZ11, GZ18)", camp, cchk, timeout=1800)
    sa, sp = cv_stop("up", "Cork Gizelton", "7474", CP164, FB_CP164, "the follow did not bring the lead within 40 yd of point 164: the stand by `.go xyz`", "7474", "GZ12")
    stop = Step("Stop", "Stop: the lead follows the caravan to point 164: Cork yells and offers 5821 (GZ12)", sa, sp + [
                E("looking for some bodyguards", "chat", after="up0", within=300, mn=1,
                  quote="GZ12: at point 164 Cork's quest flag is on and he yells 7474 \"... looking for some bodyguards ...\" in the step (lv+70 .. lv+120 widened; benilla's text, unverified: a tolerant substring)"),
                E("npcFlags: 2.", "chat", after="upn", before="upne", mn=1, quote="GZ12: Cork's quest flag is on at the stop: `npcFlags: 2.`")], timeout=480)
    acc_acts, acc_on = cv_accept("ua", "Cork Gizelton", 11625, QT_C2, Q_C2, CP164, "")
    acc = Step("Accept", "Accept: the lead takes 5821 from Cork: 12 s later his faction is 495 and the caravan moves (GZ13)", acc_acts, [acc_on,
        E("Faction: 495.", "chat", after="uaf", before="uafe", mn=1, quote="GZ13: 10 s after the accept the leader's faction is 495 (`.npc info` at acc+12)"),
        E("de uav ok", "lua", after="uav", before="uave", mn=1, quote="GZ13: at acc+20 the leader is more than 10 yd from point 164: the caravan moves")], timeout=150)
    amb = []
    for i, (line, text, _x) in enumerate(TOP_LINES, 1):
        p = "t%d" % i
        names = [n for _e, n, _c in CP_TOP_FOES]
        acts = cv_ambush(p, i, names, line, 4, CP_TOP_FOES, aoe=8, wait_foe=("Kolkar Ambusher" if i >= 2 else None))
        chk = cv_ambush_checks(p, CP_TOP_FOES, text, line, 4, "GZ14")
        amb.append(Step("Ambush %d" % i, "Ambush %d: two Kolkar Ambushers and two Waylayers attack the caravan at its stop: the lead kills them and the caravan moves on (GZ14)" % i, acts, chk, timeout=480))
    ca, cc = cv_credit("tq", "7334", QT_C2, Q_C2, "Blast those stupid centaurs", "GZ15")
    credit = Step("Credit", "Credit: at point 195 Cork says his line and 5821 completes (GZ15)", ca, cc, timeout=480)
    ta, tc = cv_turnin("tw", QT_C2, Q_C2, "GZ23")
    turnin = Step("Turn-in", "Turn-in: the lead hands in 5821 at Smeed Scrabblescrew (GZ23)", ta, tc, timeout=150)
    steps = finish(setup, [camp_step, stop, acc] + amb + [credit, turnin])
    add("de-caravan-top", "Gizelton-Caravan",
        "Desolace: the lead rides the Gizelton Caravan's second half: the camp, the stop, the accept, three ambushes, the credit, the turn-in (GZ10-GZ15, GZ18, GZ23)",
        steps, 2400, SETUP_WHY + "; the GM reset of the caravan and the first half played through (not judged)", None, {}, [
            CARAVAN_HEAD % "de-caravan-bottom first, then this card (each resets the caravan: one after the other, never at once; leave about 2 min between them so the previous caravan's summons are gone)" +
            " Measures W2, GZ10-GZ15, GZ18, GZ23 (SHEET 5: Setup (the reset and 5943 as a player, not judged); Camp; Stop; Accept; Ambush 1-3; Credit; Turn-in). About 40 min (the camp lasts 10 min; DECISIONS 3). "
            "The Setup rides the first half as a player: the follow, the dialog with Rigger, the ambushes' fights with their FALLBACK `.aoedamage`. The hop to the camp is made with GM off, so the camp's units are all sent after g0. "
            "GZ16 and GZ17 (the second camp, the end) are 15 and 40 min after the last judged step and are not played."])


CARAVAN_HEAD = (
    "Lead faction: One (Alliance): 5943 and 5821 are open to any race; the caravan is friendly to all. RUN ORDER ON ONE WORLD: %s. "
    "FALLBACKs: the hop to Cork and the GM reset (`.die` on Cork, then `.respawn` with nothing selected: named, recorded, not a player's way), god mode, the hop to Smeed, the stands by `.go xyz` where a follow did not arrive, "
    "the ambush fights' named `.aoedamage 100000 30` 15 s into a fight at the bottom stops (a kodo fell 25 s into one) and 90 s at the top stops (count recorded), the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). "
    "The dialogs, the accepts, the follow and the fights are the lead's own, GM off. "
    "No `expect_fail`: the rows run the caravan from Cork's EventAI since update 20261118520000 (R1); the reset probes for Rigger (none in view at r+10 on a world without the script: no caravan) and every later step but the camp carries that premise and ends its waits at once; "
    "where no caravan came a temporary Rigger or Cork is summoned for the accept's dialog by a named FALLBACK `.npc summon` (a click on a unit that is not there stops the run) and removed by `.die` after it. "
    "The open D (D8, D9, D15) are open, never accepted; the rows update is in `depends`. "
    "THE MODULE FIX: the ambush steps' last clause (the caravan moves on after the count falls) judges the FIXED behaviour of SHEET 8.2 item 1 (an ambusher gone alive after 30 s out of combat leaves the count above 0 and the caravan stops for good): "
    "it goes red only when that stall happens, and stays red on the C++ worlds until the module fix lands, an open fix, never accepted; the rows copy it (update 20261118520000). "
    "Item 7 (the base lost check never arms, a taker who leaves keeps the quest open) is recorded: the card does not run away. No player way meets the stall itself.")


# ---------------------------------------------------------------------------------------------------------------------------------------- the cards' shared prose, render, main
SETUP_WHY = "the fixed cost of the run: the hop to the subject (no game_tele names the place), god mode, the premises and the world proof"
FIX = "the module fixes of SHEET 8.2 items 1, 3 and 4 are on the module since its rebuild with the rows update"
ROWS = "the rows update 20261118520000"
TRASH = {
    "de-melizza": ("clear", "Melizza's path passes a Maraudine Scout at point 4 (7 yd), two Scouts at point 8 (16-19 yd) and a Mauler and two Scouts by her cage (the SHEET's counts 1, 2 and 3): a named `.aoedamage 100000 30` after each hop kills them in Setup "
                   "so the escort's waypoint clock is not held by a fight; the clear must spare Melizza (neutral, faction 474), which a premise reads after it"),
    "de-dalinda": ("clear", "nine Burning Blade stand within 35 yd of Dalinda's courtyard (SHEET 6.7): a named `.aoedamage 100000 30` after the hop kills them in Setup; Dalinda is faction 10 and immune to NPCs, the clear spares her"),
    "de-dalinda-lost": ("clear", "nine Burning Blade stand within 35 yd of Dalinda's courtyard (SHEET 6.7): a named `.aoedamage 100000 30` after the hop kills them in Setup; Dalinda is faction 10 and immune to NPCs, the clear spares her"),
    "de-iruxos": ("clear", "about fourteen Burning Blade stand within 35 yd of the crystal in Dalinda's courtyard: a named `.aoedamage 100000 30` after the hop kills them in Setup; Dalinda is immune, the clear spares her"),
    "de-kragaru": ("clear", "the Slitherblade naga stand within 40 yd of the Serpent Statue: a named `.aoedamage 100000 30` after the hop kills them in Setup so they do not join Lord Kragaru's fight"),
    "de-magnet": ("clear", "the Undead Ravagers and the Necromancer within 40 yd of the focus (the SHEET's count 6): a named `.aoedamage 100000 30` after the hop kills them in Setup so they do not join the spectres"),
    "de-caravan-bottom": ("n/a", "the caravan's fights are its subject; road trash on the way is recorded (SHEET 7.9) and god mode absorbs it; nothing is cleared"),
    "de-caravan-top": ("n/a", "the caravan's fights are its subject; road trash on the way is recorded (SHEET 7.9) and god mode absorbs it; nothing is cleared"),
}
HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-desolace loaded: Melizza, Dalinda, the crystal, the statue, the magnet, the Gizelton Caravan) and on a rows world (rows run: i3 / w1, the module not loaded: "
    "the rows update of SHEET 8.2 R1, 20261118520000). The world picks the mode; the card neither cleans nor switches it, and the Setup records the subject's AI class as the world proof (W2) where the subject can be selected. "
    "`depends` holds the module, the harness crate and the rows update. "
    "Quote keys: ME / DA / IR / KR / GM / GZ / W / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2. A module defect a player can see gets a module fix and the rows copy it; the cards judge the FIXED behaviour, "
    "so a step that meets such a defect is red on the C++ worlds until the fix lands (an open fix, never accepted; " + FIX + "), with no `expect_fail` on a C++ world. "
    "A crash-class defect (a raw pointer kept across a timer) is fixed by guids in the module and no step judges it. "
    "A card's quest is absent before the run (the harness's quests_absent). Setup is the shortest legal way to the subject: hops, god mode, the premises and the AI read; the accepts, the use of items, the fights, the walks, the clicks and the turn-ins are a player's, GM off. "
    "A quest's server state is read by `.quest status` (never `.quest complete` as a premise); the client's gossip, quest and monster texts are benilla's and unverified until a first run records them, so every text is a tolerant substring and every gossip read records the page. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not). Every window hangs on a mark set inside its own step; no step waits on a line one mode may never produce (the waits are `until`s with a maximum). "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, rewarded, absent, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.expect_fail, self.header = setup_why, expect_fail, header
        self.rewarded, self.absent = rewarded, absent
        self.trash, self.trash_why = TRASH[cid]
        self.party = "Orko" if cid == "de-iruxos" else "One"
        self.timeout = timeout or timeout_of(est)


QUESTS = {
    "de-melizza": ([], [Q_ME]),
    "de-dalinda": ([1437, 1465, 1438, 1439], [Q_DA]),
    "de-dalinda-lost": ([1437, 1465, 1438, 1439], [Q_DA]),
    "de-iruxos": ([], [Q_IR]),
    "de-kragaru": ([5741], [Q_KR]),
    "de-magnet": ([], [Q_GM]),
    "de-caravan-bottom": ([], [Q_C1, Q_C2]),
    "de-caravan-top": ([], [Q_C1, Q_C2]),
}


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
    rewarded, absent = QUESTS[cid]
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, rewarded, absent, timeout))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Desolace/de_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Desolace/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-zone-desolace loaded. Rows run: i3 / w1, the world with the module not loaded.")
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
    L.append('family = "de"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Desolace"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-desolace/",')
    L.append("]")
    L.append('dungeon = "Desolace"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-desolace/", "trt:crates/trt/", "rows:20261118520000"] + EXTRA_DEPENDS.get(c.cid, []):
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-desolace"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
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
    card_melizza()
    card_dalinda_lost()
    card_dalinda()
    card_iruxos()
    card_kragaru()
    card_magnet()
    card_caravan_bottom()
    card_caravan_top()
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
