import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Moonglade/mg_cards.py"
ROWS_UPDATES = ["rows:20261118370000"]
ROWS_UPDATES_BY_CARD = {k: ["rows:20261118450000"] for k in ("mg-legends", "mg-nightmare", "mg-remulos-fail")}
ROWS_UPDATES_BY_CARD["mg-nightmare"] = ROWS_UPDATES_BY_CARD["mg-nightmare"] + ["rows:20261118590000"]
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
        st.checks = list(st.checks) + ([dict(FERR(mk), **({"before": st.ferr_before} if st.ferr_before else {}))] if st.ferr else [])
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
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None, ferr=True, ferr_before=None):
        self.name = name
        self.ferr = ferr
        self.ferr_before = ferr_before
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









# ==== the floor under the literal teleport points
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

# ==== Moonglade pieces
FLOOR = FL.Floors(os.path.join(HERE, "mg_floor.tsv"), "test-cases/Moonglade/mg_cards.py", check=CHECK_ONLY)

ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_REM = ("npc_keeper_remulosAI", ROWS_AI)

REM, REM_GUID, REM_ENTRY = "Keeper Remulos", 42340, 11832
BEAR, BEAR_GUID = "Great Bear Spirit", 42356
ERA = "Eranikus, Tyrant of the Dream"
SHRINE = (7848.3, -2216.35)
LAKE = (7749.48, -2304.86)
STAND = (7928.52, -2625.95)
HOUSE = (7835.45, -2571.1)
OURS = (7850.0, -2570.0)
BEAR_AT = (8060.0, -2290.0)
Q_A, Q_H, Q_LEG, Q_NIGHT, Q_STAG = 5929, 5930, 8447, 8736, 41342
# the quest-log titles from the fork's quest_template (`20260507165648_world.sql`): 8447, 8736, 5929 / 5930 (one title for both halves), 41342
QT_LEG, QT_NIGHT, QT_BEAR, QT_STAG = "Waking Legends", "The Nightmare Manifests", "Great Bear Spirit", "The White Stag"

FB_OURS = FLOOR.go(1, OURS[0], OURS[1], 489.3, "One's stand between the house and warden 42388, 15 yd from Remulos at the house")
FB_HOME = FLOOR.go(1, 7848.3, -2216.35, 470.888, "Remulos's home spot (the shrine)")
FB_S3 = FLOOR.go(1, 7888.32, -2566.25, 487.02, "the third shade spot (the phantasms' random spot 3)")
FB_S4 = FLOOR.go(1, 7946.12, -2577.10, 489.97, "the fourth shade spot (random spot 4)")
FB_S5 = FLOOR.go(1, 7963.00, -2492.03, 487.84, "the fifth shade spot (random spot 5)")
FB_TY = FLOOR.go(1, 7955.83, -2369.38, 486.54, "Tyrande's spawn (`aTyrandeLocations[0]`): where the 85 % step summons her and the 83 % step the priestesses within 10 yd")
# the fight stand: the third shade spot is Tyrande's heal spot, 13.5 yd from her place beside Eranikus, 18.3 yd from his redeemed point and 10.9 yd
# from Remulos's point 31: inside the 25 yd say range of every line of the fight's end (One's house stand is 52-57 yd from the last two places)
FB_FIGHT = FB_S3

TXT = {  # the monster-say record: pattern (plain find; a leading = is an exact match) per broadcast text (benilla's text, unverified)
    "7437": "The bear looks at you calm",
    "10866": "The lake is just around the bend", "10867": "I will protect you should anything go wrong", "10868": "Malfurion!",
    "10869": "It is good to see you once more", "10870": "shrouded in nightmares", "10871": "I fear for the worst", "10872": "Dark days loom ahead",
    "10873": "Prepare the mortal races", "10874": "You have been gone too long", "10876": "Cenarius fights at my side", "10878": "I am being drawn back",
    "10877": "Farewell, old friend", "10879": "Let us return to the grove",
    "11030": "Pitiful, predictable mortals", "11282": "We will locate the origin of the Nightmare", "11283": "To Nighthaven!",
    "11290": "The rift will be opened there", "11291": "He will stop at nothing", "11292": "Defend Nighthaven, hero", "11293": "Face the might of Cenarius",
    "11294": "You are certainly not your father", "11295": "Who is the predictable one", "11296": "sinister laugh", "11297": "You are bold, little one",
    "11298": "roars furiously", "11299": "Rise, servants of the Nightmare", "11300": "We must find protective cover", "11301": "protect our people",
    "11302": "We will battle these fiends", "11303": "It will be done, Eranikus", "11304": "Where is your savior", "11305": "Defeated my minions",
    "11306": "look how easy they fall", "11309": "Elune, hear my prayers", "11310": "Seek absolution", "11311": "You will be forgiven, Eranikus",
    "11312": "The grasp of the Old Gods", "11313": "wholly consumed by the Light of Elune", "11314": "IT BURNS", "11315": "Why did this happen",
    "11316": "touch of Elune upon my being", "11317": "Tend to the injuries", "11319": "falls to one knee", "11320": "Eranikus is redeemed",
    "11323": "For so long, I was lost", "11324": "They need me. I must return", "11326": "I am unworthy of your prayer", "11327": "the shard of the Green Flight",
    "11329": "Let us leave Nighthaven", "30226": "Your deeds and commitment", "err": "<error>",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\'")) for k, v in TXT.items()) + " } "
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
    "trtSay = {} trtCnt = {} trtDie = {} trtDieN = 0 trtEscOff = nil trtCvOff = nil trtSpecOff = nil return 'mg watch' end "
    "function trtyes(k) return 'mg said' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') end "
    # the first hearings of the lines in the order given: ok, or the first that is missing or came before its predecessor
    "function trtorder(l) local p = 0 for _, k in ipairs(l) do local t = trtSay[k] if not t then return 'mg order=missing ' .. k end "
    "if t < p then return 'mg order=off ' .. k end p = t end return 'mg order=ok' end "
    # the quest log's state of the quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'mg q=complete' elseif d == -1 then return 'mg q=failed' end return 'mg q=open' end end return 'mg q=absent' end "
    # the objectives of the quest by its title: 'mg obj done=<n> of <m>' and the objective texts (a record, tolerant substrings are judged)
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local n = GetNumQuestLeaderBoards() local d = 0 local s = '' for j = 1, n do local tx, ty, dn = GetQuestLogLeaderBoard(j) if dn then d = d + 1 end "
    "s = s .. ' [' .. tostring(tx) .. ']' end return 'mg obj done=' .. d .. ' of ' .. n .. s end end return 'mg obj none' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd (3D), in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'mg unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'mg unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "return 'mg unit=ok ' .. d .. ' ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the quest dialog by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'mg dlg=' .. tostring(t) end "
    # the detail panel is accepted only when it is the quest named: a quest giver with one quest on offer opens its detail page at once,
    # and pressing Accept on any open page took another quest when the named one was not offered
    "function trtaccept(t) if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then "
    "if string.find(tostring(GetTitleText()), t, 1, true) then AcceptQuest() return 'accepted' end return 'other' end "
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
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'mg use=' .. id end end end return 'mg use=none' end "
    # an open gossip frame: the options and the page text (its first 200 and last 200 characters), benilla's frames, unverified
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'mg ' .. tag .. ' closed' end "
    "local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return 'mg ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' ... ' .. string.sub(t, -200) end "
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
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 return 'mg helpers'")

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
            lua("if not (trtGX and trtGY and trtGZ) then return 'mg %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'mg %s ok ' .. t end return 'mg %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("mg %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>]" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def aiinfo_read(what, tag="ai"):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation. The reply is waited for by an `until`
    (at most 20 s), never a `wait_for`: on a world where the unit never came nothing is selected, and a missed `wait_for` stops the run."""
    return [lua("trtAi = nil return 'mg ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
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
            lua("if not (trtGX and trtGY) then trtD = nil return 'mg %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'mg %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), "the distance to the walk's end"), w(1),
            lua("if not trtD or trtD > %d then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "return 'mg %s=fallback' end return 'mg %s=walked'" % (near, fb, tag, tag), "FALLBACK: %s" % why), w(4)]


def legs(*legs_):
    """A walk by straight legs, each (point, why) (a walk_to is one straight line; the runner stops it at a wall)."""
    return [A({"walk_to": list(pt)}, why) for pt, why in legs_]


def fight_acts(name, key, first_mk, kill_mk, aoe, who):
    """Walk in with the melee hold, swing from reach until a blow of the lead's has been read (mark `first_mk`), then fight on to the kill."""
    n = esc(name)
    return [lua("trtF0 = GetTime() trtHL = nil trtAoeN = 0 trtSwN = 0 trtFg0 = nil trtKd0 = trtDie['%s'] or 0 return 'mg fight armed'" % n,
                "the fight counts start afresh; the deaths of this name are counted from here (trtDie runs over the whole card)"),
            A({"melee": True}, "One holds melee with the selected %s as a player does: turned to it and within reach" % name),
            until("trtfg({'%s'}, %d) return trtHL ~= nil and trtHL >= trtF0" % (n, aoe), every=0.5, mx=120, mk=first_mk, face=True,
                  c="%s: the swing starts only within 9.9 yd and again while no blow has been read for 4 s; the mark is the first blow of One's in the combat log" % who),
            until("trtfg({'%s'}, %d) return (trtDie['%s'] or 0) > trtKd0" % (n, aoe, n), every=0.25, mx=int((aoe + 120) / 0.25), mk=kill_mk, face=True,
                  c="One fights it down (FALLBACK `%s` after %d s, count recorded) until the combat log's \"%s dies.\"" % (AOE, aoe, name)),
            A({"melee": False}, "the melee hold ends"), w(1)] + lread("fr_" + key, "return 'mg fight %s aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDie['%s'] or 0)" % (key, n),
                                                                  "a record, not judged: the FALLBACK blows, the swings and the deaths of the fight")




# The second block of Lua helpers: what the Desolace cards add to the first (a plain-substring quest title, the swing tick with a nearest-enemy fallback,
# the follow-and-defend tick, the quest abandon, the loot).
LUA_DE = (
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti and string.find(ti, t, 1, true) then if d == 1 then return 'mg q=complete' elseif d == -1 then return 'mg q=failed' end return 'mg q=open' end end return 'mg q=absent' end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti and string.find(ti, t, 1, true) then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'mg abandon=sent' end end return 'mg abandon=none' end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'mg loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'mg loot=' .. n end "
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
    "return 'mg helpers2'")

# The third block: the monster-say record read as windows (seconds from a base time), as an order and as a count; the gossip page's quest list and its
# first option; a unit's absence; and the wave poll (a living phantasm within 41 yd, the reach of TargetNearestEnemy, is struck with the lab's named FALLBACK `.aoedamage 60000 45` 8 s after the first
# sight of the first group, 5 s after a later group's, again every 5 s; a group still alive after 30 s is chased: `.gm on`, a hop to a shade spot, the blow, the
# hop back, `.gm off`; the poll ends when the landing line 11305 is heard).
LUA_MG = (
    "function trtwins(b, l) local s = 'mg wins' if not b then return s .. ' nobase' end local i = 1 while i <= table.getn(l) do "
    "local k = l[i] local lo = l[i + 1] local hi = l[i + 2] local t = trtSay[k] "
    "if not t then s = s .. ' ' .. k .. '=none' else local d = t - b if d >= lo and d <= hi then s = s .. ' ' .. k .. '=ok d=' .. string.format('%.0f', d) "
    "else s = s .. ' ' .. k .. '=off d=' .. string.format('%.0f', d) end end i = i + 3 end return s end "
    "function trtord(tag, l) local p = 0 for _, k in ipairs(l) do local t = trtSay[k] if not t then return 'mg ord ' .. tag .. '=missing ' .. k end "
    "if t < p then return 'mg ord ' .. tag .. '=off ' .. k end p = t end return 'mg ord ' .. tag .. '=ok' end "
    "function trtcnt(k, n) local c = trtCnt[k] or 0 if c >= n then return 'mg cnt ' .. k .. '=ok ' .. c end return 'mg cnt ' .. k .. '=low ' .. c end "
    "function trtglq() local a = { GetGossipAvailableQuests() } local b = { GetGossipActiveQuests() } "
    "return 'mg gq avail=' .. (table.getn(a) / 2) .. ' active=' .. (table.getn(b) / 2) end "
    "function trtsel() if not (GossipFrame and GossipFrame:IsVisible()) then return 'mg sel=closed' end SelectGossipOption(1) return 'mg sel=sent' end "
    "function trtgone(n) TargetByName(n, true) if UnitExists('target') and UnitName('target') == n then return 'mg gone=no' end return 'mg gone=yes' end "
    "function trthp(n) TargetByName(n, true) if UnitName('target') == n then local m = UnitHealthMax('target') if m and m > 0 then "
    "return 'mg hp ' .. n .. ' ' .. UnitHealth('target') .. ' of ' .. m end end return 'mg hp ' .. n .. ' none' end "
    "trtHopN = 0 trtGrp = 0 trtWE = nil trtPh0 = nil trtLH = nil trtEsc = 0 "
    "function trtwave(st, hop) if trtSay['11305'] ~= nil or trtEscOff == true then return true end local t = GetTime() "
    # the waves come mostly at the shade spots 3-5, 96-137 yd from the stand, and bleed Remulos where he fights: hops 21-30 s apart let them kill
    # him around wave 9 (his death despawns Eranikus, so 11305 never comes: i2-20261116-211547, w1-20261116-200822). So One stays at Remulos:
    # every 4 s, 3 s after the arm, a hop to his live place (`.gm on`, `.go creature`), 1.5 s later a 12 yd blow (the phantasms on him; the
    # hovering Eranikus, hostile until his redemption, stays out of it), then `.gm off`; his lowest health is kept for the record
    "if trtWE then if t - trtWE.t < 1.5 then return false end "
    "if trtWE.s == 1 then SendChatMessage('.aoedamage 60000 12', 'SAY') trtAoeN = trtAoeN + 1 trtWE.s = 2 trtWE.t = t "
    "TargetByName('Keeper Remulos', true) if UnitName('target') == 'Keeper Remulos' then local h = UnitHealth('target') "
    "if not trtRemLow or h < trtRemLow then trtRemLow = h end end return false end "
    "SendChatMessage('.gm off', 'SAY') trtWE = nil return false end "
    "if t - trtWv0 >= 3 and t - (trtLH or 0) >= 4 then SendChatMessage('.gm on', 'SAY') SendChatMessage(hop, 'SAY') trtWE = { s = 1, t = t } "
    "trtHopN = trtHopN + 1 trtLH = t end return false end "
    "return 'mg helpers3'")


def lua_chunks():
    return [lua(LUA_EP, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the fight tick"),
            lua(LUA_DE, "the card's second block of Lua helpers: the plain-substring quest title, the follow-and-defend tick, the loot"),
            lua(LUA_MG, "the card's third block of Lua helpers: the windows read from the monster-say record, the gossip page and the wave poll"),
            lua("return trtwatch()", "the monster-say record, the death record and the `.gps` parse are armed")]


def npcinfo(tag, c="FALLBACK, a GM read: the selected unit's npc flags and faction"):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for` (a rows world may have no such unit)."""
    return [lua("trtNi = nil return 'mg ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def gps_read(tag, name, why):
    """The `.gps` of the selected unit: its place in trtGX / trtGY (the player selects it first, the reply is waited for)."""
    return [pick(name, every=0.5, mx=16), w(0.5), lua("trtGX = nil trtGY = nil trtGZ = nil return 'mg gps armed'"), mark(tag), say(".gps", why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5)]


def gps_dist(tag, x, y, lo=None, hi=None, what="the distance"):
    cond = " and ".join(c for c in (("trtD > %g" % lo) if lo is not None else None, ("trtD <= %g" % hi) if hi is not None else None) if c) or "true"
    return [lua("if not (trtGX and trtGY) then return 'mg %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if %s then return 'mg %s ok d=' .. string.format('%%.1f', trtD) end return 'mg %s off d=' .. string.format('%%.1f', trtD)" % (tag, x, y, cond, tag, tag), what),
            w(1), mark(tag + "e")]


def moved_read(tag, name, x, y, lo=2, hi=None, what=None):
    return gps_read(tag, name, "FALLBACK, a GM read: the place of %s" % name) + gps_dist(tag, x, y, lo, hi, what or "the distance of %s from the given point" % name)


def moved_premise(tag, name, x, y, lo=2, quote=None):
    """The premise of a step that follows an escort: it left its spawn (a world with no escort script leaves it standing, and the step cannot be judged)."""
    return moved_read(tag, name, x, y, lo), E("mg %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
                                               quote=quote or "%s has left its spawn by more than %d yd (the escort runs); otherwise no escort started and the step cannot be judged" % (name, lo))


def dialog_open(tag, name, guid):
    """The click on a quest giver: its gossip page recorded (a substring is read, never the whole text). Remulos is clicked by his name: a temporary
    one from the Setup's `.npc summon` has no database guid, and a click by guid on a unit that is not there stops the run."""
    target = name if name == REM else guid
    return pick_unit(name) + [click(target, "the click on %s opens its dialog" % name), w(1)] +lread("g_" + tag, "return trtgossip('%s')" % tag, "a record, not judged: the gossip page's options and text", wait=0.5)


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
    return [lua("trtDieN0 = trtDieN return 'mg clear armed'"), say(AOE, "FALLBACK, the trash: %s (the lead's valid attack targets only: %s)" % (what, radius_note)), w(2)] + barrier(tag) + \
        [lua("return 'mg %s dies=' .. tostring(trtDieN - trtDieN0)" % tag, "a record, not judged: the clear's count of dies-lines"), w(1)]


def status_check(tag, qid, state, who):
    return E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is %s on the server (`.quest status`, `Commands.cpp:4276`); otherwise cannot judge" % (who, state.lower()))


def follow_until(esc_name, expr, every=0.5, mx=240, mk=None, c=None):
    """The lead follows an escort until `expr` (a Lua expression) is true."""
    return until("trtfd('%s', 2) return (%s) or trtEscOff == true" % (esc(esc_name), expr), every=every, mx=mx, mk=mk,
                 c=(c or "the lead follows %s (FollowUnit) until the mark's condition" % esc_name) + "; an escort that never started (trtEscOff) ends it at once")


def moving_read(tag, name, why):
    """Two `.gps` reads 8 s apart: the unit moved on (more than 3 yd)."""
    return gps_read(tag + "a", name, why) + [lua("trtX1 = trtGX trtY1 = trtGY return 'mg %sa read'" % tag), w(8)] + gps_read(tag, name, why) + [
        lua("if not (trtGX and trtX1) then return 'mg %s noread' end local d = math.sqrt((trtGX - trtX1) ^ 2 + (trtGY - trtY1) ^ 2) "
            "if d > 3 then return 'mg %s moving d=' .. string.format('%%.1f', d) end return 'mg %s still d=' .. string.format('%%.1f', d)" % (tag, tag, tag), "the unit's two places, 8 s apart"),
        w(1), mark(tag + "e")]


def start_acts():
    return [mark("s0"), say(".gm on"), w(1)] + lua_chunks() + [say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]


def tail_setup(subject=None, w2=None, w2_who=None, w2_note=None, forbid=None, trash_note=None):
    """The end of a Setup: the selection read, the W2 read, GM off, the 2 s, the marks. Returns (actions, checks)."""
    acts, chk = [], []
    if subject:
        name, guid_note = subject
        acts += pick_unit(name) + lread("v0", "return trtunit('%s')" % esc(name), "%s: alive, within 11 yd of the lead" % name)
        chk.append(E("mg unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True,
                     quote="%s is alive and selected after the hop and the clear (the clear spares it); near or far and its fight are recorded; otherwise cannot judge" % name))
        acts += npcinfo("ni0", "FALLBACK, a GM read: %s's flags before the accept" % name)
        chk.append(E("npcFlags: 2.", "chat", after="ni0", before="ni0e", mn=1, premise=True,
                     quote="%s stands with the quest giver flag (`npcFlags: 2.`) before the accept; otherwise an earlier run left it running and the card cannot be judged" % name))
    if w2:
        acts += aiinfo_read(w2_who or "the selected unit")
        chk += aiinfo_checks(w2, w2_who or "the subject", w2_note or "CreatureEventAI: the rows")
    return acts, chk




# ---------------------------------------------------------------------------------------------------------------------------------------- Moonglade's own pieces
def ensure_rem():
    """Remulos selected after the hop: if he is not there (an earlier card left him dead or despawned) a named FALLBACK `.respawn`, then, if he is still
    not there, a temporary `.npc summon 11832` so a click on him never stops a run (a click on a unit that is not there does)."""
    return (pick_unit(REM) +
            [lua("if UnitName('target') == '%s' then return 'mg rem=there' end SendChatMessage('.respawn', 'SAY') return 'mg rem=respawn'" % REM,
                 "FALLBACK, recorded: Remulos is not at the shrine (dead or despawned by an earlier card): `.respawn`"), w(3)] + pick_unit(REM) +
            [lua("if UnitName('target') ~= '%s' then SendChatMessage('.npc summon %d', 'SAY') return 'mg rem=summon' end return 'mg rem=ok'" % (REM, REM_ENTRY),
                 "FALLBACK, recorded: still not there: a temporary Remulos by `.npc summon` (so the click does not stop the run; the premises below then read what it is)"),
             w(2)] + pick_unit(REM))


def setup_rem(what, forbid_eranikus=False, nozdormu=False):
    """The Setup of the three Remulos cards: the hop to the shrine, god mode, Remulos selected (alive, flag 2, faction 635), W2, GM off, 2 s.
    With `nozdormu`, One's Brood of Nozdormu standing is set to 0 first: 8736 asks for it (below)."""
    acts = start_acts() + [say(".go creature %d" % REM_GUID, "FALLBACK, setup: the hop to Keeper Remulos (no game_tele names the place)"), w(8)]
    if nozdormu:
        # 8736 carries RequiredMinRepFaction 910 (Brood of Nozdormu), RequiredMinRepValue 0 (quest_template, `20260507165648_world.sql:4770`):
        # below it Remulos offers 8736 to no one (`Player.cpp:14671`, `Player.cpp:15634`), a new character starts the Brood far below 0,
        # and a quest giver with nothing on offer gives the lead no click at all
        acts += [SELF, w(0.5), say(".modify rep 910 0", "FALLBACK, setup: One stands at 0 (neutral) with the Brood of Nozdormu, 8736's reputation gate"),
                 w(1), NO_TARGET, w(0.5)]
    acts += ensure_rem()
    acts += lread("v0", "return trtunit('%s')" % REM, "Keeper Remulos: alive, within 11 yd of the lead")
    acts += npcinfo("ni0", "FALLBACK, a GM read: Remulos's flags and faction before the accept")
    acts += aiinfo_read("the selected Keeper Remulos")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("mg unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Remulos is alive and selected after the hop (a respawn or a temporary one is recorded); otherwise cannot judge"),
           E("npcFlags: 2.", "chat", after="ni0", before="ni0e", mn=1, premise=True,
             quote="Remulos stands with the quest giver flag (`npcFlags: 2.`) before the accept; otherwise an earlier run left him running and the card cannot be judged"),
           E("Faction: 635.", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="Remulos is faction 635 (neutral) before the accept")]
    chk += aiinfo_checks(CLS_REM, "Keeper Remulos", "CreatureEventAI after the rows, the core's default today")
    if forbid_eranikus:
        chk.append(F("seen 15491", "wire", after="s0", before="su", quote="NM5 premise: no Eranikus is in sight of the hop and the setup (an earlier run left none); he comes only by the cast of 25813"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", what, acts, chk, control=True)


def esc_prem(tag):
    """The escort premise of a step: the accept step read that Remulos left his stand (`trtEscOff` otherwise); on a world with no escort script the step cannot be judged."""
    return (lread(tag, "return 'mg escort=' .. (trtEscOff and 'off' or 'on')", "the escort state the Accept step read: a world that never started the walk cannot be judged"),
            E("mg escort=on", "lua", after=tag, before=tag + "e", mn=1, premise=True,
              quote="the escort runs (Remulos left his stand after the accept); on a world with no escort script this step cannot be judged (the SHEET's \"nelze posoudit\")"))


def phantasm_clear(tag):
    """FALLBACK \"phantasm-clear\" (named, counted): a single-target `.damage 60000` on each living Nightmare Phantasm near the lead, at most 12 picks; a corpse of the name is
    passed over (the nearest enemies are cycled for a living one), a pick that is not a phantasm (Eranikus) is never struck, and the poll ends when none is found three ticks in a row."""
    return [lua("trtPhM = 0 trtPhN = 0 trtPhC = 0 return 'mg phantasm-clear armed'", "the phantasm clear's counts start afresh"),
            until("local function lv() return UnitExists('target') and UnitName('target') == 'Nightmare Phantasm' and UnitIsEnemy('player', 'target') and UnitHealth('target') > 0 end "
                  "if lv() then trtPhM = 0 if trtPhN == 1 then if trtPhC < 12 then SendChatMessage('.damage 60000', 'SAY') trtPhC = trtPhC + 1 end else trtPhN = 1 end "
                  "else trtPhN = 0 TargetByName('Nightmare Phantasm', true) if not lv() then for i = 1, 10 do TargetNearestEnemy() if lv() then break end end end "
                  "if lv() then trtPhM = 0 else trtPhM = trtPhM + 1 end end "
                  "return trtPhM >= 3 or trtPhC >= 12", every=0.5, mx=60, mk=tag,
                  c="FALLBACK \"phantasm-clear\" (named, counted): on the module the phantasms stay on Remulos after the landing; the lead alone cannot hold them off him. "
                    "Each living Nightmare Phantasm is selected by name (a corpse of the name is passed over: the nearest enemies are cycled for a living one) and given a single-target `.damage 60000`, "
                    "at most 12 picks, until none is found three ticks in a row, at most 30 s; Eranikus is never struck (the name is checked before each blow)")] + \
        lread(tag + "r", "return 'mg phantasm-clear blows=' .. tostring(trtPhC or 0)", "a record, not judged: the phantasm-clear blows", wait=0.5)


def esc_probe(tag, secs, line=None):
    """At acc+`secs`: is Remulos more than 2 yd from the shrine? The answer is `trtEscOff` (the later steps' premise). With `line`, the probe is
    that escort line heard instead: 8736's escort stands at points 0 and 1, both on his spawn, until acc+20 (`script_waypoint` 11832 0-1, waits
    15 s and 5 s), so a place read at acc+6 cannot tell a running escort from none; point 0's 11282 can."""
    acts = [hold_until("trtAcc", secs, mx_extra=10, c="acc+%d" % secs)]
    if line:
        return acts + lread(tag, "trtEscOff = (trtSay['%s'] == nil) return 'mg escort=' .. (trtEscOff and 'off' or 'on')" % line,
                            "the escort's first line %s heard by acc+%d: none (the rows today, no escort script) and the later waits end at once, "
                            "their premises stay cannot-judge" % (line, secs), wait=0.5)
    acts += moved_read(tag, REM, SHRINE[0], SHRINE[1], lo=2, what="the distance of Remulos from his stand")
    acts += [lua("trtEscOff = not (trtD and trtD > 2) return 'mg escort=' .. (trtEscOff and 'off' or 'on')",
                 "Remulos has not left his stand: the escort never started (the rows today), so the later waits end at once and their premises stay cannot-judge")]
    return acts


def wins(tag, base, items, what):
    """The windows read from the monster-say record: each (key, lo, hi) seconds from `base` (a Lua number)."""
    flat = ", ".join("'%s', %g, %g" % (k, lo, hi) for k, lo, hi in items)
    return lread(tag, "return trtwins(%s, { %s })" % (base, flat), what, wait=0.5)


def win_checks(tag, items, quotes):
    return [E("%s=ok" % k, "lua", after=tag, before=tag + "e", mn=1, quote=q) for (k, lo, hi), q in zip(items, quotes)]


def gossip_pages(tag, n):
    """The bear's dialog: `n` selects of option 1, a read after each (the options of the new page)."""
    out = []
    for i in range(1, n + 1):
        out += [lua("return trtsel()", "One picks the dialog's option 1 (a player's click on it)"), w(1.5)]
        out += lread("%s%d" % (tag, i), "return trtgossip('%s%d')" % (tag, i), "a record, not judged: the new page's options and text (benilla's, unverified)", wait=0.5)
    return out


def bear_hello(tag, qid, what):
    acts = [SELF, w(0.5), say(".quest add %d" % qid, "FALLBACK, a GM line: %s is put on One (One is no druid and no %s; `.quest add` checks neither)" % (what, "Horde member" if qid == Q_H else "druid")), w(1)]
    acts += status_read("q" + tag, qid, "%d after `.quest add`: the server's own state" % qid)
    acts += lread("l" + tag, "return trtq('%s')" % QT_BEAR, "%d in the quest log (\"%s\")" % (qid, QT_BEAR))
    acts += dialog_open("h" + tag, BEAR, BEAR_GUID)
    acts += lread("hq" + tag, "return trtglq()", "a record and the count of quests the dialog lists", wait=0.5)
    chk = [status_check("q" + tag, qid, "INCOMPLETE", str(qid)),
           E("mg q=open", "lua", after="l" + tag, before="l%se" % tag, mn=1, premise=True,
             quote="%d is open in the client's quest log as \"%s\" (the title of 5929 and 5930 in quest_template); otherwise cannot judge" % (qid, QT_BEAR)),
           E("h%s options=1 " % tag, "lua", after="g_h" + tag, before="g_h%se" % tag, mn=1,
             quote="GB1: with %d open the bear's Hello shows one option (7439) on page 4719 (`mg:50-55`); the rows' menu 0 shows none (D1)" % qid),
           E("avail=0 active=0", "lua", after="hq" + tag, before="hq%se" % tag, mn=1,
             quote="GB1: and no available or active quest is listed (the C++ sends no quest menu on page 4719; the rows list the quests, D1)")]
    return acts, chk


def bear_chain(tag, qid):
    acts = gossip_pages("c" + tag, 3)
    acts += [lua("return trtsel()", "the fourth select: the last page, which gives the event credit"), w(1.5)]
    acts += lread("c4r" + tag, "return trtgossip('c4%s')" % tag, "a record: the last page's options and text", wait=0.5)
    acts += status_read("qd" + tag, qid, "%d after the last page: the credit" % qid)
    acts += lread("lc" + tag, "return trtq('%s')" % QT_BEAR, "%d in the quest log after the last page" % qid)
    chk = [E("c%s%d options=1 " % (tag, i), "lua", after="c%s%d" % (tag, i), before="c%s%de" % (tag, i), mn=1,
             quote="GB3: page %d of the chain shows one option (7442 / 7444 / 7446; `mg:66-80`); the rows have no chain (D2)" % i) for i in (1, 2, 3)]
    chk.append(E("c4%s options=0 " % tag, "lua", any_=["c4%s closed" % tag], after="c4r" + tag, before="c4r%se" % tag, mn=1,
                 quote="GB3: the last page (4735) shows no option (or the frame closed)"))
    chk.append(E("Quest ID: %d - [COMPLETE]" % qid, "chat", after="qd" + tag, before="qd%se" % tag, mn=1,
                 quote="GB%d: the last page gives %d its event credit: `.quest status %d` reads \"[COMPLETE]\" (`mg:81-85`); on the rows 5929 / 5930 are impossible (D2)" % (4 if qid == Q_A else 5, qid, qid)))
    chk.append(E("mg q=complete", "lua", after="lc" + tag, before="lc%se" % tag, mn=1,
                 quote="GB%d: and the client's quest log shows \"%s\" complete" % (4 if qid == Q_A else 5, QT_BEAR)))
    return acts, chk


# ----------------------------------------------------------------------------------------------------------------------------------------- mg-bear
def card_bear():
    acts = start_acts() + [say(".go creature %d" % BEAR_GUID, "FALLBACK, setup: the hop to the Great Bear Spirit (no game_tele names the place)"), w(8)]
    acts += pick_unit(BEAR) + lread("v0", "return trtunit('%s')" % BEAR, "the Great Bear Spirit: alive, within 11 yd of the lead")
    acts += npcinfo("ni0", "FALLBACK, a GM read: the bear's flags before the dialog")
    acts += aiinfo_read("the selected Great Bear Spirit")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("mg unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True, quote="the bear is alive and selected after the hop; otherwise cannot judge"),
           E("npcFlags: 3.", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="the bear stands with the gossip and quest giver flags (`npcFlags: 3.`); otherwise cannot judge"),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
             quote="W2: the `.npc aiinfo` reply came; the bear is a gossip script with no AI class of its own, so the reply is recorded in the chat log, not judged"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: the hop to the Great Bear Spirit, god mode, the premises and the AI read", acts, chk, control=True)

    a1, c1 = bear_hello("a", Q_A, "5929 (the Alliance half)")
    hello = Step("Hello", "Hello: with 5929 open the bear's dialog shows one option and no quest (GB1)", a1, c1, timeout=90)

    a2, c2 = bear_chain("a", Q_A)
    chain = Step("Chain", "Chain: three options, three pages, the fourth select ends it and 5929 completes (GB3, GB4)", a2, c2, timeout=120)

    a3 = [lua("CloseGossip() return 'closed'", "the dialog is closed"), w(1)] + dialog_open("ag", BEAR, BEAR_GUID)
    a3 += [SELF, w(0.5), say(".quest remove %d" % Q_A, "FALLBACK, cleanup: 5929 is taken out of the log so the Horde half starts clean"), w(1), NO_TARGET, w(0.5)]
    c3 = [E("ag options=0 ", "lua", after="g_ag", before="g_age", mn=1,
            quote="GB2: with 5929 complete (not incomplete) the bear's Hello is the quest list and page 4718: no option (`mg:56-60`)"),
          E("The bear looks at you", "lua", after="g_ag", before="g_age", mn=1,
            quote="GB2: and the page text is 4718's \"The bear looks at you calmy ...\" (benilla's text, tolerant substring; the rows show the core's fallback page, D3)")]
    again = Step("Again", "Again: with 5929 complete the Hello shows no option and page 4718 (GB2)", a3, c3, timeout=90)

    a4 = [lua("CloseGossip() return 'closed'", "the dialog is closed"), w(1)]
    ah, ch = bear_hello("b", Q_H, "5930 (the Horde half)")
    ab, cb = bear_chain("b", Q_H)
    a4 += ah + ab + [SELF, w(0.5), say(".quest remove %d" % Q_H, "FALLBACK, cleanup: 5930 is taken out of the log"), w(1), NO_TARGET, w(0.5)]
    horde = Step("Horde", "Horde half: 5930 put on One by GM: the same Hello and chain, and 5930 completes (GB5)", a4, ch + cb, timeout=200)

    steps = finish(setup, [hello, chain, again, horde])
    add("mg-bear", "Great-Bear-Spirit",
        "Moonglade: the lead talks to the Great Bear Spirit with 5929 open, walks the four pages to the credit, and again with 5930 (GB1-GB5)",
        steps, 130, SETUP_WHY, TRASH["mg-bear"], {}, [
            "Lead faction: One (Alliance): 5929 is the Alliance half, so it is the first quest put on him; the Horde half 5930 is put on the same character by `.quest add` (the C++ branch \"ally or horde quest\" is an OR "
            "on the quest status, not on the faction: one character drives both halves, so no Horde card is needed; SHEET 4.1, DECISIONS 1). "
            "Measures W2 (a record: the bear is a gossip script), GB1-GB5 (SHEET 5.1: Setup; Hello; Chain; Again; Horde). "
            "RUN ORDER ON ONE WORLD: free; the card shares no NPC with the other three. "
            "FALLBACKs: the hop to the bear, god mode, `.quest add` / `.quest remove` of 5929 and 5930 (One is no druid and no Horde: `.quest add` checks neither), the reads (`.npc info`, `.npc aiinfo`, `.quest status`). "
            "The dialog, the option clicks and the reads of the pages are the lead's own, GM off. Every gossip page is recorded (options and text, benilla's, unverified); only the option counts and the credit are judged, "
            "the one text judged is page 4718's \"The bear looks at you\" (a tolerant substring). "
            "KNOWN FAILS: none expected on either world: the rows now carry the bear's gossip chain and no step carries an `expect_fail`. "
            "Divergences left in the rows, none accepted: the ms timers of the scripts EventAI starts tick on the map update; the HP steps run once per EventAI update; the heal target reads a percent where the C++ reads 1 hp; the summons' movement and random offsets; the 8447 absence of ten minutes or more; the rest of the builder's list. "
            "No module defect of SHEET 8.2 is met by this card. About 2 min."])


# ----------------------------------------------------------------------------------------------------------------------------------------- mg-legends
def card_legends():
    setup = setup_rem("Setup: the hop to Keeper Remulos, god mode, the premises and the AI read")

    # Stag: 41342 (put on One, complete by GM as a premise only) is turned in at Remulos: his yell
    a = [SELF, w(0.5), say(".quest add %d" % Q_STAG, "FALLBACK, a GM line: the stag's quest is put on One (its chain is not the subject; QR1 is the reward yell)"), w(1),
         say(".quest complete %d" % Q_STAG, "FALLBACK, a GM line: the turn-in's premise only (never judged as the completion)"), w(1)]
    a += status_read("qs", Q_STAG, "41342 before the turn-in: complete")
    a += lread("ls", "return trtq('%s')" % QT_STAG, "41342 in the quest log before the turn-in")
    a += dialog_open("st", REM, REM_GUID)
    a += turnin_acts(QT_STAG, "41342 \"%s\"" % QT_STAG, mk="r")
    a += [lua("trtRw = GetTime() return 'mg rw'", "the clock of the reward"), w(4)]
    a += wins("y", "trtRw", [("30226", -3, 6)], "a window: 30226 heard within 6 s of the reward")
    a += status_read("qr", Q_STAG, "41342 after the turn-in: the server's own state")
    a += lread("la", "return trtq('%s')" % QT_STAG, "41342 in the quest log after the turn-in")
    c = [status_check("qs", Q_STAG, "COMPLETE", "41342"),
         E("mg q=complete", "lua", after="ls", before="lse", mn=1, premise=True,
           quote="41342 is complete in the client's quest log as \"%s\" (its quest_template title) before the turn-in; otherwise cannot judge" % QT_STAG),
         E("30226=ok", "lua", after="y", before="ye", mn=1,
           quote="QR1: the reward of 41342 makes Remulos yell 30226 (`MonsterYell`, and play the talk emote; `mg:1464-1475`) within seconds of it; the rows have no `CompleteScript` (D8). "
                 "The module yells with no addressee while 30226 names `$N`, and a 1.12 client drops such a line: red until the yell names the player"),
         E("Rewarded: Yes", "chat", after="qr", before="qre", mn=1, quote="QR1: `.quest status 41342` reads \"Rewarded: Yes\" after the turn-in"),
         E("mg q=absent", "lua", after="la", before="lae", mn=1, quote="QR1: and \"%s\" has left the client's quest log" % QT_STAG)]
    stag = Step("Stag", "Stag: the lead turns in 41342 at Remulos: he says 30226 (QR1)", a, c, timeout=150)

    # Accept
    a = dialog_open("lg", REM, REM_GUID)
    a += [accept_act(QT_LEG, "acc", "8447 \"%s\"" % QT_LEG), w(0.5), hold_until("trtAcc", 1, mx_extra=6, c="acc+1")]
    a += npcinfo("ni", "FALLBACK, a GM read (WL1): Remulos's flags at acc+1")
    a += [hold_until("trtAcc", 4, mx_extra=8, c="acc+4")]
    a += wins("w1", "trtAcc", [("10866", 0, 5)], "a window: 10866 heard within 5 s of the accept")
    a += status_read("q1", Q_LEG, "8447 after the accept: the server's own state")
    a += esc_probe("em", 10)
    c = [status_check("q1", Q_LEG, "INCOMPLETE", "8447"),
         E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1,
           quote="WL1: the accept starts the escort: Remulos's quest giver flag is off at acc+1 (`mg:1040-1045`)"),
         E("10866=ok", "lua", after="w1", before="w1e", mn=1, quote="WL1: Remulos says 10866 to the player within 5 s of the accept (`mg:718-729`)")]
    accept = Step("Accept", "Accept: the lead takes 8447 from Remulos: his quest giver flag goes and he says 10866 (WL1)", a, c, timeout=180)

    # Lake
    pa, pc = esc_prem("e2")
    a = pa + [follow_until(REM, "trtSay['10867'] ~= nil", mx=300, mk="t", c="the lead follows Remulos to the lake shore until he says 10867")]
    a += [follow_until(REM, "trtSay['10867'] ~= nil and GetTime() - trtSay['10867'] >= 26", mx=120, mk="t26", c="and on to t+26: the cast and Malfurion's arrival")]
    a += gps_read("p4", REM, "FALLBACK, a GM read: Remulos's place at the lake") + gps_dist("p4", LAKE[0], LAKE[1], hi=6, what="the distance of Remulos from the lake shore")
    a += wins("w2", "trtAcc", [("10867", 25, 70)], "a window: 10867 heard 25-70 s after the accept")
    c = [pc, E("mg p4 ok", "lua", after="p4", before="p4e", mn=1, quote="WL2: Remulos walks to the lake shore: within 6 yd of (7749.48, -2304.86) when he calls out"),
         E("10867=ok", "lua", after="w2", before="w2e", mn=1, quote="WL3: 10867 is said at the shore, 25-70 s after the accept (about acc+36; a widened window: the first run records it)"),
         E("start 25004 by 11832", "wire", any_=["spell 25004 by 11832"], after="t", within=14, mn=1, quote="WL3: he casts 25004 (Throw Nightmare Object) about 7 s after 10867"),
         E("seen 15362", "wire", after="t", within=26, mn=1, quote="WL3: Malfurion appears at (7734.58, -2312.12) about 15 s after 10867 (96 s lifetime)")]
    lake = Step("Lake", "Lake: the lead follows Remulos to the shore: 10867, the cast, Malfurion appears (WL2, WL3)", a, c, timeout=360)

    # Dialog
    pa, pc = esc_prem("e3")
    ordered_all = ["10868", "10869", "10870", "10871", "10872", "10873", "10874", "10876", "10878", "10877"]
    items = [("10868", 10, 30), ("10869", 13, 34), ("10870", 21, 42), ("10871", 34, 55), ("10872", 50, 72)]
    items_b = [("10876", 8, 45)]
    items_c = [("10878", 14, 32)]
    items_d = [("10877", 8, 18)]
    a = pa + [follow_until(REM, "trtSay['10878'] ~= nil", mx=240, mk="m5", c="the lead stays with Remulos until Malfurion says 10878")]
    a += [follow_until(REM, "trtSay['10877'] ~= nil", mx=60, mk="dd", c="and until Remulos says 10877: the dialog is over")]
    a += lread("ob", "return trtord('b', { %s })" % ", ".join("'%s'" % k for k in ordered_all), "the first hearings of the dialog's lines, 10873 AND 10874 (the fixed behaviour)", wait=0.5)
    a += wins("w3", "trtSay['10867']", items, "the dialog's first five lines as windows from 10867 (SHEET windows from Malfurion's arrival m = about t+15, widened: the first run records them)")
    a += wins("w3b", "trtSay['10872']", items_b, "a chain window: 10876 from 10872 (one or both of 10873 / 10874 between them)")
    a += wins("w3c", "trtSay['10876']", items_c, "a chain window: 10878 from 10876")
    a += wins("w3d", "trtSay['10878']", items_d, "a chain window: 10877 from 10878")
    a += lread("w5", "return trtyes('10873') .. ' ' .. trtyes('10874')", "a record, not judged: which of 10873 / 10874 was heard (module defect 2)", wait=0.5)
    quotes = ["WL4: Remulos's 10868 comes about 3 s after Malfurion's arrival (t+18)", "WL4: Malfurion's 10869 about 6 s after (t+21)", "WL4: Remulos's 10870 (t+29)",
              "WL4: Malfurion's 10871 (t+42)", "WL4: Remulos's 10872 (t+58)"]
    c = [pc] + win_checks("w3", items, quotes)
    c += win_checks("w3b", items_b, ["WL4: Malfurion's 10876 comes about 26 s after 10872 (10873 at +10 s, 10874 at +15 s, with the module fix)"])
    c += win_checks("w3c", items_c, ["WL4: Malfurion's 10878 comes about 21 s after 10876"])
    c += win_checks("w3d", items_d, ["WL4: Remulos's 10877 comes about 12 s after 10878"])
    c += [E("mg ord b=ok", "lua", after="ob", before="obe", mn=1,
            quote="WL4 / item 2 (the module fix, red until it lands): BOTH 10873 and 10874 are said, in order, between 10872 and 10876 (the module's duplicated timer block lets only one fire, `mg:906-931`); "
                  "item 7: the fix must keep Malfurion's 10878 inside his 96 s life, else 10878 is missing and this clause stays red"),
          E("gone 15362", "wire", after="m5", within=20, mn=1, quote="WL7: Malfurion leaves 96 s after he came: wire `gone 15362` at about t+111 (m+96), 12-16 s after his 10878")]
    dialog = Step("Dialog", "Dialog: Remulos and Malfurion talk: the lines in order, then Malfurion leaves (WL4, WL7)", a, c, timeout=420)

    # Home
    pa, pc = esc_prem("e4")
    a = pa + [follow_until(REM, "trtSay['10879'] ~= nil", mx=300, mk="b", c="the lead follows Remulos until he says 10879")]
    a += [follow_until(REM, "string.find(trtq('%s'), 'complete', 1, true) ~= nil" % QT_LEG, mx=300, mk="k", c="and home until 8447 is complete in the quest log")]
    a += [w(3)]
    a += wins("w6", "trtSay['10877']", [("10879", 6, 14)], "a chain window: 10879 heard 6-14 s after 10877 (the module: 9 s)")
    a += lread("ql", "return trtq('%s')" % QT_LEG, "8447 in the quest log at k+3")
    a += status_read("q2", Q_LEG, "8447 at k+4: the server's own state")
    a += gps_read("hm", REM, "FALLBACK, a GM read: Remulos's place at home") + gps_dist("hm", SHRINE[0], SHRINE[1], hi=6, what="the distance of Remulos from his stand")
    a += npcinfo("nh", "FALLBACK, a GM read (WL6): Remulos's flags at home")
    a += aiinfo_read("Remulos at home, after the credit", tag="ah")
    c = [pc, E("10879=ok", "lua", after="w6", before="w6e", mn=1, quote="WL6: Remulos says 10879 (about 9 s after 10877) and walks home"),
         E("mg q=complete", "lua", after="ql", before="qle", mn=1, quote="WL6: the quest log's 8447 is complete (the escort player's group)"),
         E("Quest ID: %d - [COMPLETE]" % Q_LEG, "chat", after="q2", before="q2e", mn=1, quote="WL6: `.quest status 8447` reads \"[COMPLETE]\""),
         # the credit, `ForcedDespawn()` and `Respawn()` run in one update (`mg:1003-1008`); `Respawn()` brings him back at the next tick
         # (`Creature.cpp:2289-2307`), so a player is told no despawn (w2-20261116-040733: no `gone` / `seen 11832` after the credit at 04:12:16);
         # what the respawn leaves is his escort reset (`esc:182-196`), from the paused walk home (`mg:726`)
         # the rows world has no escort AI: there the respawn starts a fresh CreatureEventAI, so its class is the read (w1-20261116-170422)
         E("State=0x0", "chat", any_=["(class CreatureEventAI)"], after="ah", before="ahe", mn=1,
           quote="WL6: at home the credit, then he despawns and respawns: `.npc aiinfo` reads the escort reset by the respawn, `State=0x0` (`mg:1003-1008`, `esc:182-196`); "
                 "on the rows world a fresh CreatureEventAI (no escort state)"),
         E("mg hm ok", "lua", after="hm", before="hme", mn=1, quote="WL6: he stands at home, within 6 yd of (7848.3, -2216.35)"),
         E("npcFlags: 2.", "chat", after="nh", before="nhe", mn=1, quote="WL6: the quest giver flag is back (`npcFlags: 2.`)")]
    home = Step("Home", "Home: Remulos says 10879, walks home, 8447 completes and he stands again with flag 2 (WL6)", a, c, timeout=480, ferr_before="b")

    # Turn-in
    a = [say(".gm on", "FALLBACK: the hop to Remulos for the turn-in (his last legs home may end out of the lead's reach)"), w(1),
         say(".go creature %d" % REM_GUID, "FALLBACK: the hop to Remulos at his shrine"), w(8)] + list(GM_OFF) + [w(3)]
    a += dialog_open("tw", REM, REM_GUID) + turnin_acts(QT_LEG, "8447 \"%s\"" % QT_LEG) + status_read("q3", Q_LEG, "8447 after the turn-in: the server's own state")
    c = [E("Rewarded: Yes", "chat", after="q3", before="q3e", mn=1, premise=True,
           quote="the turn-in's premise: 8447 is rewarded after the turn-in (it never completes on a world with no escort: cannot judge there)")]
    turnin = Step("Turn-in", "Turn-in: the lead hands in 8447 at Remulos (the card leaves the quest done)", a, c, timeout=120)

    steps = finish(setup, [stag, accept, lake, dialog, home, turnin])
    add("mg-legends", "Keeper-Remulos",
        "Moonglade: the lead turns in the stag quest, takes Waking Legends from Keeper Remulos and follows him to the lake: Malfurion, the dialog, the walk home and the credit (QR1, WL1-WL4, WL6, WL7)",
        steps, 480, SETUP_WHY + "; the quest 41342 put on the lead and completed by GM as the reward's premise", TRASH["mg-legends"], {}, [
            "Lead faction: One (Alliance): 41342 and 8447 have no race gate and Keeper Remulos is neutral (faction 635); the quests carry no Horde variant. "
            "RUN ORDER ON ONE WORLD: mg-legends, then mg-nightmare, then mg-remulos-fail (this card ends with Remulos home and respawned; mg-nightmare ends with him despawned for 600 s, mg-remulos-fail's Setup respawns him). "
            "Measures W2, QR1, WL1-WL4, WL6, WL7 (SHEET 5.1: Setup; Stag; Accept; Lake; Dialog; Home; Turn-in). "
            "FALLBACKs: the hop to Remulos (and `.respawn` / `.npc summon` when he is not there, recorded), god mode, `.quest add` / `.quest complete` of 41342 (the turn-in's premise only), the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). "
            "The dialogs, the accepts, the follow (FollowUnit: Remulos is friendly) and the turn-ins are the lead's own, GM off. "
            "The steps after Accept carry a premise that Remulos left his stand (`.gps` at acc+10): on a world where the escort never starts they cannot be judged, which is the SHEET's \"nelze posoudit\" and needs no `expect_fail`. "
            "The monster texts are benilla's and unverified: every line is a tolerant substring read from the monster-say record, and the windows are clock windows from the lines the lead hears (the first run records them, SHEET 7.1 and 7.6). "
            "The SHEET's dialog window m..m+95 ends before Remulos's last line 10877 (about m+96): the card reads 10868-10872 as windows from 10867 and every later line as a chain window from the line before it "
            "(10876 from 10872, 10878 from 10876, 10877 from 10878, 10879 from 10877), each from the module's timers (`mg:836-990`), so the random 10873 / 10874 of today and the fixed order both fit; "
            "the follow ends on 10878 and 10877 heard, not on a clock. "
            "KNOWN FAILS: none expected on either world: the rows carry Remulos's script and no step carries an `expect_fail`. "
            "Divergences left in the rows, none accepted: the ms timers tick on the map update, so the windows below allow one tick more; the HP steps run once per EventAI update; the 8447 absence of ten minutes or more drops the held script; the rest of the builder's list. "
            "THE MODULE FIXES, judged as FIXED, red on a C++ world whose module build lacks 8382bc693 (no `expect_fail` on a C++ world): item 2 (both 10873 and 10874 are said, 10873 first: the `mg ord b` clause of Dialog; 10873 comes 10 s after 10872, 10874 5 s after 10873, 10876 11 s after 10874). "
            "Item 8 (the \"Waypoint out of order ... <5> instead of <0>\" console line on every 8447 success, WL10): Home's `forbid_err` ends at the mark b (10879 heard), so the one line the module logs at the end is not read, and no clause judges it. "
            "Item 7 (a Malfurion line skipped or stalled when he is gone) is met by the item 2 fix itself: one block per line pushes his 10878 to about t+115, after his 96 s end (t+111), "
            "so `mg ord b` (all ten lines) stays red unless the fix keeps his lines inside his life; no other player way reaches it. "
            "Item 1 (one quest id shared by every Remulos accept) needs a second player's accept while the escort runs: Remulos has no quest giver flag mid-event and there is one spawn, so a single lead cannot show it. "
            "Items 5 (a group), 6 (an evade above 20 %) and 10 (a one-tick kill) belong to mg-nightmare / mg-remulos-fail and no step here meets them; item 9 is judged by mg-remulos-fail; "
            "item 4 is a crash-class pointer cast fixed by `dynamic_cast` and no step judges it. About 8 min."])


# ----------------------------------------------------------------------------------------------------------------------------------------- mg-nightmare
def card_nightmare():
    setup = setup_rem("Setup: the hop to Keeper Remulos, the Brood of Nozdormu at neutral, god mode, the premises, no Eranikus in sight and the AI read",
                      forbid_eranikus=True, nozdormu=True)

    a = dialog_open("nm", REM, REM_GUID)
    a += [accept_act(QT_NIGHT, "acc", "8736 \"%s\"" % QT_NIGHT), w(0.5), hold_until("trtAcc", 1, mx_extra=6, c="acc+1")]
    a += npcinfo("ni", "FALLBACK, a GM read (NM1): Remulos's flags at acc+1")
    a += [hold_until("trtAcc", 6, mx_extra=8, c="acc+6")]
    a += wins("w1", "trtAcc", [("11282", 0, 6)], "a window: 11282 heard within 6 s of the accept")
    a += status_read("q1", Q_NIGHT, "8736 after the accept: the server's own state")
    a += esc_probe("em", 6, line="11282")
    c = [status_check("q1", Q_NIGHT, "INCOMPLETE", "8736"),
         E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1,
           quote="NM1: the accept starts the escort (no lost check): Remulos's quest giver flag is off at acc+1 (`mg:1030-1038`)"),
         E("11282=ok", "lua", after="w1", before="w1e", mn=1, quote="NM1: point 0: Remulos says 11282 to the player within 6 s of the accept (`mg:417-421`)")]
    accept = Step("Accept", "Accept: the lead takes 8736 from Remulos: his flag goes and he says 11282 (NM1)", a, c, timeout=180)

    pa, pc = esc_prem("e2")
    a = pa + [follow_until(REM, "trtSay['11283'] ~= nil", mx=200, mk="p1", c="the lead follows Remulos until he says 11283 (point 1)"), w(1)]
    a += npcinfo("nf", "FALLBACK, a GM read (NM2): Remulos's faction at p1+1")
    a += wins("w2", "trtAcc", [("11283", 8, 40)], "a window: 11283 heard 8-40 s after the accept (SHEET acc+15..acc+25, widened: the first run records it)")
    c = [pc, E("11283=ok", "lua", after="w2", before="w2e", mn=1, quote="NM2: point 1: Remulos says 11283 (`mg:422-426`)"),
         E("Faction: 1254.", "chat", after="nf", before="nfe", mn=1, quote="NM2: his faction is 1254 (he stops healing the shades) at p1+1")]
    first = Step("Point 1", "Point 1: the lead follows Remulos: he says 11283 and his faction is 1254 (NM2)", a, c, timeout=300)

    pa, pc = esc_prem("e3")
    a = pa + [follow_until(REM, "trtSay['11290'] ~= nil", mx=400, mk="s", c="the lead follows Remulos over the lake to the stand until he says 11290 (point 13)"), w(1)]
    a += gps_read("sp", REM, "FALLBACK, a GM read: Remulos's place at the stand") + gps_dist("sp", STAND[0], STAND[1], hi=6, what="the distance of Remulos from the stand")
    a += lread("tm", "return 'mg stand t=' .. string.format('%.0f', GetTime() - (trtAcc or GetTime()))", "a record, not judged: the seconds from the accept to the stand (NM3)", wait=0.5)
    a += [follow_until(REM, "trtSay['11292'] ~= nil", mx=160, mk="e92", c="and until 11292")]
    a += wins("w3", "trtSay['11290']", [("11291", 8, 26), ("11292", 18, 40)], "11291 and 11292 as windows from 11290")
    c = [pc, E("mg sp ok", "lua", after="sp", before="spe", mn=1, quote="NM3: the walk over the lake ends within 6 yd of (7928.52, -2625.95) when he says 11290 (the time is recorded)"),
         E("11291=ok", "lua", after="w3", before="w3e", mn=1, quote="NM4: 11291 about 14 s after 11290 (11290 itself is the base)"),
         E("11292=ok", "lua", after="w3", before="w3e", mn=1, quote="NM4: 11292 about 26 s after 11290")]
    stand_step = Step("Stand", "Stand: Remulos walks over the lake to the stand and says his three lines (NM3, NM4)", a, c, timeout=480)

    # Rift: 25813, Eranikus, the seven lines, 11300
    pa, pc = esc_prem("e4")
    a = pa + [follow_until(REM, "trtSay['11290'] ~= nil and GetTime() - trtSay['11290'] >= 22", mx=100, mk="r0", c="the lead stays with Remulos until the stand's s+22: the cast comes at about s+31")]
    a += [until("TargetByName('%s', true) return UnitName('target') == '%s' or trtEscOff == true" % (ERA, ERA), every=0.5, mx=160, mk="e",
                c="Eranikus is in sight and selected (the mark e), at most 80 s")]
    a += [w(2), FACE] + shot("sh", "NM5: a shot of Eranikus over the lake (EYES: he hovers over the water at his spawn); the lead turns to him first, so he is in the frame")
    a += [follow_until(REM, "trtSay['11300'] ~= nil", mx=300, mk="f", c="and with Remulos until he says 11300 (point 24)")]
    seven = [("11030", 35, 60), ("11293", 45, 70), ("11294", 52, 80), ("11295", 60, 90), ("11297", 72, 100), ("11300", 85, 115)]
    a += wins("w4", "trtSay['11290']", seven, "the rift's lines as windows from 11290 (SHEET e..e+75 and e+60..e+90, shifted: e is about s+41)")
    a += lread("o4", "return trtord('n', { '11030', '11293', '11294', '11295', '11297', '11300' })", "the first hearings of the five yells and 11300 in order", wait=0.5)
    a += lread("r4", "return trtyes('11296') .. ' ' .. trtyes('11298')",
               "a record, not judged: Eranikus's two text emotes 11296 (the laugh) and 11298 (the roar); a text emote reaches 40 yd and no standable point lies "
               "within 40 yd of his hover over the lake (`mg_floor.tsv`), so no player hears them", wait=0.5)
    c = [pc, E("start 25813 by 11832", "wire", any_=["spell 25813 by 11832"], after="r0", within=40, mn=1, quote="NM5 / SP1: Remulos casts 25813 (Conjure Rift) at point 16, about s+31"),
         E("seen 15491", "wire", anchor="start 25813 by 11832", anchor_log="wire", within=16, mn=1,
           quote="NM5 / SP1: Eranikus appears at his spawn within 16 s of the cast (on a C++ world the module's dummy hook summons him; the rows `zqd`)"),
         EYES("sh", "NM5: a shot of the hovering Eranikus"),
         E("mg ord n=ok", "lua", after="o4", before="o4e", mn=1,
           quote="NM7 / NM8: 11030, 11293, 11294, 11295, 11297 (Eranikus's yells) and Remulos's 11300 come in this order (`mg:442-480`; the two text emotes between them are recorded only)"),
         E("move 15491 ", "wire", after="f", within=15, mn=1, quote="NM8: at point 24 Eranikus flies to the flight point and faces Remulos: a wire move of 15491 within 15 s of 11300")]
    c += win_checks("w4", seven, ["NM7 / NM8: %s heard in its window from 11290" % k for k, lo, hi in seven])
    rift = Step("Rift", "Rift: Remulos opens it: 25813, Eranikus appears, the seven lines, 11300 (NM5, NM7, NM8, SP1)", a, c, timeout=600)

    # House and wave 1
    pa, pc = esc_prem("e5")
    a = pa + [follow_until(REM, "trtSay['11302'] ~= nil", mx=400, mk="h", c="the lead follows Remulos to the house until he says 11302 (point 30)"), w(1)]
    a += gps_read("hp", REM, "FALLBACK, a GM read: Remulos's place at the house") + gps_dist("hp", HOUSE[0], HOUSE[1], hi=6, what="the distance of Remulos from the house")
    a += wins("w5", "trtSay['11300']", [("11301", 20, 60)], "a window: 11301 heard 20-60 s after 11300 (the walk of 167 yd at 5.5 yd/s: about 30 s)")
    a += wins("w5b", "trtSay['11301']", [("11299", 4, 10)], "a chain window: 11299 heard 4-10 s after 11301 (the next point: about 6 s)")
    a += wins("w5c", "trtSay['11299']", [("11302", 2, 8)], "a chain window: 11302 heard 2-8 s after 11299 (about 4 s)")
    a += [say(".gm on", "FALLBACK: the hop to the stand"), w(1), say(FB_OURS, "FALLBACK: One's stand between the house and warden 42388, 15 yd from Remulos"), w(2)] + list(GM_OFF) + [w(2)]
    a += [say_hold("11302", 10, mx_extra=10, c="h+10: wave 1 comes at h+5 (the shade timer of 5 s set at point 30)")]
    a += lread("y1", "return trtyes('11304')", "a read: 11304 heard", wait=0.5)
    c = [pc, E("mg hp ok", "lua", after="hp", before="hpe", mn=1, quote="NM9: Remulos stands within 6 yd of (7835.45, -2571.1) at point 30"),
         E("11301=ok", "lua", after="w5", before="w5e", mn=1, quote="NM9: point 28: 11301"), E("11299=ok", "lua", after="w5b", before="w5be", mn=1, quote="NM9: point 29: 11299 (Eranikus)"),
         E("11302=ok", "lua", after="w5c", before="w5ce", mn=1, quote="NM9: point 30: 11302"),
         E("seen 15629 ", "wire", after="h", within=12, mn=4, quote="NM10: wave 1, 5 s after 11302: four Nightmare Phantasms come at a shade spot (`mg:556-575`)"),
         E("attack start by 15629 on ", "wire", after="h", within=14, mn=1, quote="NM10: they attack Remulos (wave 1's 5 s timer, counted from the event as in the C++)"),
         E("mg said11304=yes", "lua", after="y1", before="y1e", mn=1, quote="NM10: Eranikus yells 11304 at wave 1")]
    house = Step("House", "House: Remulos walks to the house and says 11301, 11299, 11302; wave 1: 11304 and four phantasms attack him (NM9, NM10)", a, c, timeout=600)

    # Waves 2-10 and the landing
    pa, pc = esc_prem("e7")
    a = pa + [lua("trtAoeN = 0 trtHopN = 0 trtGrp = 0 trtWE = nil trtPh0 = nil trtLH = nil trtRemLow = nil trtEsc = 0 trtWv0 = GetTime() trtD0 = trtDie['Nightmare Phantasm'] or 0 return 'mg waves armed'",
                  "the wave counts start afresh; the deaths of the phantasms are counted from here"), mark("wv0")]
    a += [until("return trtwave('%s', '.go creature %d')" % (FB_OURS, REM_GUID), every=1, mx=620, mk="l",
                c="FALLBACK \"shade-clear\" (named, counted): One stays at Remulos through the waves: every 4 s a hop to his live place (`.gm on`, `.go creature`), "
                  "1.5 s later `.aoedamage 60000 12` on the phantasms there, then `.gm off`; the poll ends when 11305 is heard (the landing: no blow after it, Eranikus is not struck)"),
          w(8)]
    a += [say(".gm on", "FALLBACK: back to the stand if a chase was under way"), w(1), say(FB_OURS, "FALLBACK: One's stand"), w(2)] + list(GM_OFF) + [w(2)]
    a += lread("wv", "return 'mg waves aoe=' .. trtAoeN .. ' hops=' .. trtHopN .. ' remulos_low=' .. tostring(trtRemLow) .. ' dies=' .. ((trtDie['Nightmare Phantasm'] or 0) - trtD0) .. ' fallback=yes'",
               "a record, not judged: the FALLBACK blows, the chases, the groups seen and the deaths of the phantasms (NM11, NM13)", wait=0.5)
    a += wins("w7", "trtSay['11304']", [("11305", 210, 320)], "the landing: 11305 heard 210-320 s after wave 1 (the wave clock: wave 2 at 15 s, then eight gaps of 25-35 s, then his flight of about 24 yd)")
    c = [pc, E("seen 15629 ", "wire", after="wv0", before="l", mn=36,
               quote="NM11: waves 2-10 bring 40 more Nightmare Phantasms (four on odd turns, five on even ones; `mg:576-640`); "
                     "wave 10 comes about 4 s before the landing and spots 4 and 5 lie 96 and 137 yd from the stand, so waves 2-9 (36) are judged and the rest recorded"),
         E("seen 15495 ", "wire", after="wv0", before="l", mn=2,
           quote="NM11: Nighthaven Defenders come with the waves (two per wave, 18 in all) at the wave's random spot and do not run in: "
                 "at least one wave's two at a spot in view (the count is recorded)"),
         E("11305=ok", "lua", after="w7", before="w7e", mn=1, quote="NM14: after wave 10 Eranikus lands and says 11305, 210-320 s after wave 1 (the module's random gaps: 218-300 s; the SHEET gives no window)"),
         E("attack start by 15491 on ", "wire", after="l", within=8, mn=1, quote="NM14: one second after the landing Eranikus attacks Remulos")]
    waves = Step("Waves", "Waves 2-10: the lead stands by the house and clears each wave by the FALLBACK; Eranikus lands (NM11, NM14)", a, c, timeout=720)

    # Landing: the spells (ER1) and Remulos's heals (NM15)
    pa, pc = esc_prem("e8")
    a = pa + [until("return (trtSay['11305'] ~= nil and GetTime() - trtSay['11305'] >= 50) or trtEscOff == true", every=1, mx=80, mk="l50", c="l+50: the fight's first minute is read")]
    a += pick_unit(REM) + lread("h0", "return trthp('%s')" % REM, "a record, not judged: Remulos's health at l+50 (SHEET 7.5)", wait=0.5)
    a += pick_unit(REM) + [say(".modify hp 90650", "FALLBACK \"remulos-heal\" (named): Remulos back to full; on the module Eranikus tanks on him and would kill him before the blow (he has 90650)"), w(1)]
    heals = ["start 20665 by 11832", "start 20664 by 11832", "start 21668 by 11832", "spell 23381 by 11832", "spell 20665 by 11832", "spell 20664 by 11832", "spell 21668 by 11832"]
    c = [pc,
         E("start 24839 by 15491", "wire", any_=["spell 24839 by 15491"], after="e8", within=55, mn=1, quote="ER1: Eranikus casts Acid Breath (24839, every 15 s) within a minute of the landing (read on the wire)"),
         E("start 24818 by 15491", "wire", any_=["spell 24818 by 15491"], after="e8", within=55, mn=1, quote="ER1: Noxious Breath (24818, every 30 s)"),
         E("start 25586 by 15491", "wire", any_=["spell 25586 by 15491"], after="e8", within=55, mn=1, quote="ER1: Shadow Bolt Volley (25586, every 25 s)"),
         E("start 23381 by 11832", "wire", any_=heals, after="e8", within=55, mn=1, quote="NM15: Remulos heals the lowest friend every 10 s (23381 / 20665 / 20664) or casts Starfire (21668): read on the wire")]
    landing = Step("Landing", "Landing: Eranikus fights Remulos: his breaths and bolts, Remulos's heals (ER1, NM15)", a, c, timeout=180)

    # Fight 1: 85 % and 83 %
    pa, pc = esc_prem("e9")
    a = pa + pick_unit(REM) + lread("h1", "return trthp('%s')" % REM, "a record, not judged: Remulos's health at d1 (SHEET 7.5)", wait=0.5)
    a += pick_unit(REM) + [say(".modify hp 90650", "FALLBACK \"remulos-heal\" (named): Remulos back to full; on the module Eranikus tanks on him and would kill him before the blow (he has 90650)"), w(1)]
    a += pick_unit(ERA) + [lua("trtD1 = GetTime() return 'mg d1'", "the clock of the first blow"),
                           say(".damage 470000", "FALLBACK \"rift-damage\" (named): one blow to about 81.6 % of Eranikus's 2,552,390 health: the 85 % and 83 % steps fire"), mark("d1"), w(1.5)]
    a += [say(".gm on", "FALLBACK: the hop to Tyrande's spawn: no spot of the fight sees both her spawn and Eranikus"), w(1), say(FB_TY, "FALLBACK: Tyrande's spawn (about 210 yd from the fight)"), w(6)]
    a += [say(FB_FIGHT, "FALLBACK: the fight stand (shade spot 3), in say range of Tyrande's and the redeemed Eranikus's lines"), w(2)] + list(GM_OFF) + [w(3)]
    a += wins("w9", "trtD1", [("11306", -2, 12), ("11309", -2, 20)], "11306 and 11309 as windows from the blow")
    c = [pc, E("seen 15633", "wire", after="d1", within=14, mn=1, quote="ER3: below 85 % Tyrande is summoned at her spawn (7955.83, -2369.38) (`mg:1386-1392`)"),
         E("seen 15634 ", "wire", after="d1", within=14, mn=7, quote="ER4: below 83 % seven Priestesses of the Moon appear within 10 yd of her spawn (`mg:1393-1397`)"),
         E("11306=ok", "lua", after="w9", before="w9e", mn=1, quote="ER3: Eranikus says 11306 at 85 %"),
         E("11309=ok", "lua", after="w9", before="w9e", mn=1, quote="ER3: Tyrande says 11309")]
    fight1 = Step("Fight 1", "Fight 1: one blow takes Eranikus under 85 % and 83 %: Tyrande and seven Priestesses appear (ER3, ER4)", a, c, timeout=200)

    # Heal
    pa, pc = esc_prem("e10")
    a = pa + phantasm_clear("pc1") + pick_unit(REM) + [say(".modify hp 90650", "FALLBACK \"remulos-heal\" (named): Remulos back to full; on the module Eranikus tanks on him and would kill him before the blow (he has 90650)"), w(1)]
    a += [until("return trtSay['11317'] ~= nil or trtEscOff == true", every=1, mx=100, mk="ty", c="Tyrande reaches the heal spot and says 11317 (the mark ty), at most 100 s")]
    a += [until("return trtSay['11310'] ~= nil or (trtSay['11317'] ~= nil and GetTime() - trtSay['11317'] >= 30) or trtEscOff == true", every=1, mx=40, c="and 11310 within 30 s")]
    a += wins("w10", "trtD1", [("11317", 8, 90)], "11317 as a window from the first blow")
    a += wins("w11", "trtSay['11317']", [("11310", 0, 30)], "11310 as a window from 11317")
    c = [pc, E("11317=ok", "lua", after="w10", before="w10e", mn=1, quote="ER5: Tyrande at the heal spot says 11317 (`mg:1244-1252`)"),
         E("start 25839 by 15633", "wire", any_=["spell 25839 by 15633"], after="e10", within=20, mn=1, quote="ER5: and casts Mass Healing (25839)"),
         E("11310=ok", "lua", after="w11", before="w11e", mn=1, quote="ER11: Tyrande moves next to him: 11310 within 30 s of 11317 (her walk is pathfound, about 22 s) (`mg:1253-1254`)")]
    heal = Step("Heal", "Heal: Tyrande reaches the heal spot: 11317, Mass Healing, 11310 (ER5, ER11)", a, c, timeout=260)

    # Fight 2: the lines and the credit
    pa, pc = esc_prem("e11")
    a = pa + phantasm_clear("pc2") + pick_unit(REM) + [say(".modify hp 90650", "FALLBACK \"remulos-heal\" (named): Remulos back to full; on the module Eranikus tanks on him and would kill him before the blow (he has 90650)"), w(1)]
    a += [until("return (trtSay['11317'] ~= nil and GetTime() - trtSay['11317'] >= 21) or trtEscOff == true", every=1, mx=50, c="ty+21")]
    a += pick_unit(REM) + lread("h2", "return trthp('%s')" % REM, "a record, not judged: Remulos's health at d2 (SHEET 7.5)", wait=0.5)
    a += pick_unit(ERA) + [lua("trtD2 = GetTime() return 'mg d2'", "the clock of the second blow"),
                           say(".damage 1600000", "FALLBACK \"rift-damage\" (named): one blow to about 18.9 %: the 75, 35, 31, 27, 25 and 20 % steps fire one per tick"), mark("d2"), w(1)]
    a += [until("return trtSay['11316'] ~= nil or trtEscOff == true", every=0.5, mx=60, mk="rd", c="Eranikus says 11316 at 20 % (the mark rd), at most 30 s"), w(3)]
    a += wins("w12", "trtD2", [("11314", -2, 14), ("11311", -2, 14), ("11312", -2, 14), ("11315", -2, 14), ("11316", -2, 17)], "the steps' lines as windows from the second blow (11316 starts a map-update script: one tick of 1 s more)")
    a += lread("o12", "return trtord('e', { '11314', '11311', '11312', '11315', '11316' }) .. ' ' .. trtcnt('11306', 2)", "the first hearings of the five lines in order, and 11306 heard twice (85 % and 75 %)", wait=0.5)
    a += status_read("q2", Q_NIGHT, "8736 at rd+3: the credit")
    a += lread("ql", "return trtq('%s')" % QT_NIGHT, "8736 in the quest log at rd+4")
    a += [say_hold("11316", 8, mx_extra=10, c="rd+8: the redeem text comes at rd+5")]
    a += lread("r13", "return trtyes('11313')", "the redeem text 11313 heard by the lead (module defect 3: the module sends it as a world text from a string that does not exist)", wait=0.5)
    a += gps_probe("gp") + [mark("gpe")]
    c = [pc, E("mg ord e=ok", "lua", after="o12", before="o12e", mn=1, quote="ER6: 11314 (35 %), 11311 (Tyrande, 31 %), 11312 (Tyrande, 27 %), 11315 (25 %) and 11316 (20 %) in this order (`mg:1398-1425`)"),
         E("mg cnt 11306=ok", "lua", after="o12", before="o12e", mn=1, quote="ER6: 11306 is said a second time at 75 %"),
         E("Quest ID: %d - [COMPLETE]" % Q_NIGHT, "chat", after="q2", before="q2e", mn=1, quote="ER7: below 20 % every living player in 200 yd gets 8736's credit: `.quest status 8736` reads \"[COMPLETE]\" (`mg:1123-1156`)"),
         E("mg q=complete", "lua", after="ql", before="qle", mn=1, quote="ER7: the quest log's 8736 is complete"),
         E("mg said11313=yes", "lua", after="r13", before="r13e", mn=1,
           quote="ER9 / item 3 (the module fix, red until it lands): the redeem text 11313 (\"... wholly consumed by the Light of Elune\"), 5 s after 11316, is heard as a monster emote (the record keeps no system line), not lost to a missing string"),
         F("<error>", "chat", after="rd", before="gpe", quote="ER9 / item 3 (the module fix, red until it lands): no player online gets the \"<error>\" system line of the missing `mangos_string` 11313 (at rd+5)")]
    c += win_checks("w12", [("11314", 0, 0), ("11311", 0, 0), ("11312", 0, 0), ("11315", 0, 0), ("11316", 0, 0)],
                    ["ER6: %s heard within 14 s of the second blow" % k for k in ("11314", "11311", "11312", "11315", "11316")])
    fight2 = Step("Fight 2", "Fight 2: one blow takes Eranikus to 18.9 %: the lines, 11316 at 20 %, the credit and the redeem text (ER6, ER7, ER9)", a, c, timeout=240)

    # Redemption
    pa, pc = esc_prem("e12")
    items = [("11319", 2, 20), ("11320", 6, 30), ("11323", 15, 55), ("11324", 25, 65), ("11326", 35, 75), ("11327", 45, 90)]
    a = pa + [until("return trtSay['11327'] ~= nil or trtEscOff == true", every=0.5, mx=220, mk="g0", c="the redemption's last line 11327 (the mark g0), at most 110 s"), w(1)]
    a += wins("w13", "trtSay['11316']", items, "the redemption's lines as windows from 11316 (the module's timers: about 71 s in all; the rows count each timer as the C++ does)")
    a += lread("o13", "return trtord('r', { '11319', '11320', '11323', '11324', '11326', '11327' })", "the first hearings of the six lines in order", wait=0.5)
    quotes = ["ER8: Tyrande kneels: 11319", "ER8: he lies down and Remulos says 11320", "ER8: he walks to the redeemed point and says 11323", "ER8: 11324", "ER8: 11326", "ER8: 11327"]
    c = [pc] + win_checks("w13", items, quotes)
    c += [E("mg ord r=ok", "lua", after="o13", before="o13e", mn=1, quote="ER8: the six lines come in this order"),
          E("start 25846 by 15491", "wire", any_=["spell 25846 by 15491"], after="e12", within=30, mn=1,
            quote="ER8: he casts 25846 (Eranikus Redeemed) 6 s after 11320 (about rd+16; e12 is about rd+11)")]
    redeem = Step("Redemption", "Redemption: Tyrande kneels, Eranikus is redeemed: the lines and the cast (ER8)", a, c, timeout=200)

    # Outro
    pa, pc = esc_prem("e13")
    a = pa + [follow_until(REM, "trtSay['11329'] ~= nil", every=1, mx=100, mk="g",
                          c="the lead follows Remulos until the outro's last line 11329 (the mark g), at most 100 s: he walks back to where his fight started, and a line carries only 40 yd (w1-20261117-030741: 45-75 yd away, 11303 unheard)"), w(8)]
    a += wins("w14", "trtSay['11327']", [("11303", 6, 17)], "11303 as a window from 11327 (the module: about 10 s; the outro script ticks on the map update: one tick of 1 s more)")
    a += wins("w15", "trtSay['11303']", [("11329", 1, 10)], "11329 as a window from 11303")
    a += [say(".gm on", "FALLBACK: the hop to Remulos's home spot"), w(1), say(FB_HOME, "FALLBACK: Remulos's home spot: he is gone from it after 11329 (the wire shows no destroy: he is teleported home and despawned in one tick)"), w(3)] + list(GM_OFF) + [w(3), NO_TARGET, w(0.5)]
    a += lread("og", "return trtgone('%s')" % REM, "Remulos absent at his home spot? the pick is made now ...", wait=1.5)
    a += lread("og2", "return trtgone('%s')" % REM, "... and read a second time: the unit is not selectable", wait=0.5)
    c = [pc, E("11303=ok", "lua", after="w14", before="w14e", mn=1, quote="OT1: the outro: 11303 about 10 s after 11327 (`mg:506-522`)"),
         E("11329=ok", "lua", after="w15", before="w15e", mn=1, quote="OT1: 3 s later 11329"),
         E("gone 15491", "wire", after="e13", within=12, mn=1, quote="ER8: Eranikus bows and leaves 9 s after 11327: wire `gone 15491`"),
         E("gone 15633", "wire", after="e13", within=22, mn=1, quote="ER8: Tyrande leaves 16 s after 11327 (her despawn of 9 s set 7 s after it): wire `gone 15633`"),
         E("mg gone=yes", "lua", after="og", before="og2e", mn=1,
           quote="OT1: with 11329 Remulos goes home and despawns for his 600 s respawn (D13): not selectable at his home spot right after (`mg:547-571`: NearTeleportTo home and ForcedDespawn in one tick, so the wire shows no destroy)")]
    outro = Step("Outro", "Outro: Eranikus and Tyrande leave; Remulos says 11303 and 11329 and goes home, despawned (ER8, OT1)", a, c, timeout=230)

    steps = finish(setup, [accept, first, stand_step, rift, house, waves, landing, fight1, heal, fight2, redeem, outro])
    add("mg-nightmare", "Keeper-Remulos",
        "Moonglade: the lead escorts Keeper Remulos through The Nightmare Manifests: the walk, the rift, Eranikus, ten waves, the fight, the redemption and the outro (NM1-NM5, NM7-NM11, NM14, NM15, ER1, ER3-ER9, ER11, OT1, SP1)",
        steps, 1100, SETUP_WHY + "; the named clears of the waves and the two named blows on Eranikus (the lead cannot kill 44 phantasms or 2.55 M health by play)", TRASH["mg-nightmare"],
        {}, [
            "Lead faction: One (Alliance): 8736 has no race gate and Keeper Remulos is neutral (faction 635). "
            "RUN ORDER ON ONE WORLD: after mg-legends, before mg-remulos-fail (this card ends with Remulos despawned for his 600 s respawn). "
            "Measures W2, NM1-NM5, NM7-NM11, NM14, NM15, ER1, ER3-ER9, ER11, OT1, SP1 (SHEET 5.1: Setup; Accept; Point 1; Stand; Rift; House; Wave 1; Waves; Landing; Fight 1; Heal; Fight 2; Redemption; Outro; the SHEET's Wave 1 is read inside House, because wave 1 comes 5 s after 11302). "
            "FALLBACKs: the hop to Remulos, `.modify rep 910 0` (8736 asks for neutral with the Brood of Nozdormu), god mode, the stand by `.go xyz`, the \"shade-clear\" `.aoedamage 60000 45` on each wave (counts, chases and deaths recorded), the two `.damage` blows on Eranikus (470000 to about 81.6 %, 1600000 to about 18.9 %), "
            "the hop to Tyrande's spawn and on to the fight stand, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). "
            "The dialog, the accept, the follow (FollowUnit) and the stand are the lead's own, GM off; he never swings at a phantasm or at Eranikus. "
            "A bare `.aoedamage` hits the lead's valid attack targets only, so Remulos (faction 635, then 1254 on a C++ world: both Cenarion Circle, which the lead is not at war with), Tyrande, the priestesses and the wardens are spared; "
            "whether Eranikus, hovering with the spawning flag, is spared is lab check 7.2: "
            "no blow is made after the landing, and Remulos's and Eranikus's health are recorded. "
            "The steps after Accept carry a premise that the escort started: point 0's 11282 heard by acc+6 (a place read cannot tell: points 0 and 1 are both on his spawn, he first moves at acc+20); "
            "on a world where the escort never starts they cannot be judged (\"nelze posoudit\"), and need no `expect_fail`. "
            "The monster texts are benilla's and unverified (tolerant substrings from the monster-say record); the windows hang on the line or blow that causes them (the accept, 11290, 11300, 11301, 11299, 11302, 11304, the blows, 11317, 11316, 11327), "
            "the SHEET's e+60..e+90 for 11300 is too late (11300 comes at about e+57) and is widened; the arrivals at the stand and the house are `.gps` reads. "
            "Eranikus's text emotes 11296 and 11298 are recorded, not judged: a text emote reaches 40 yd and no standable point lies within 40 yd of his hover over the lake. "
            "The spells and the heals are read on the wire (`start <id> by <entry>`), not in the lead's own combat log. "
            "Tyrande's and the Priestesses' spawn (`aTyrandeLocations[0]`, 7955.83, -2369.38) is about 210 yd from the fight, so the lead hops there for a few seconds after the first blow (`seen 15633`, `seen 15634` are wire lines of units in view), "
            "then to the fight stand (shade spot 3): One's stand by the house is 38-57 yd from the heal spot, Tyrande's place and the redeemed point, beyond a say's 40 yd. "
            "KNOWN FAILS: none expected on either world: the rows carry Remulos's script, and the redeem text 11313 is zone-wide on the rows too, so no step carries an `expect_fail`. "
            "Divergences left in the rows, none accepted: the wave 1, landing, redemption and Tyrande's timers now count from the event as the C++ does, and their windows are exact; the outro started from the second half and the second blow's lines start one tick late (w12, w14, Remulos's leave), so those windows still allow 1 s more; the HP steps (Eranikus's lines at 85 to 20 %) run once per EventAI update; "
            "the heal target reads a percent where the C++ reads 1 hp; the summons' movement and random offsets; the rest of the builder's list. "
            "THE MODULE FIXES, judged as FIXED, red on a C++ world whose module build lacks 8382bc693 (no `expect_fail` on a C++ world): item 3 (the redeem text 11313 is sent as a world text from a string that does not exist: Fight 2 reads it heard as a monster emote, the fix of DECISIONS 3, and no \"<error>\" chat line from 11316 to a `.gps` probe at about rd+11). "
            "Item 1 (any player's accept of a Remulos quest sets the shared quest id and breaks a running event) needs a second player's accept mid-event (Remulos has no quest giver flag then, and there is one spawn): no one-lead step; "
            "item 5 (a group's quest stays open after Remulos dies) needs a group; item 6 (Eranikus evades above 20 %) has no player way, but a blow's threat could set it off: if Eranikus vanishes between the blows, Fight 2's lines never come and its clauses go red, which the lab reads as item 6; "
            "item 10 (a one-tick kill from above 20 %) is avoided by the second blow's 18.9 % and no step judges it; item 11 (the quest id never cleared after 8736) changes nothing a player sees; "
            "item 4 is a crash-class pointer cast and no step judges it; items 7 and 8 are 8447's. About 18 min."])


# ----------------------------------------------------------------------------------------------------------------------------------------- mg-remulos-fail
def card_fail():
    setup = setup_rem("Setup: the hop to Keeper Remulos (respawned by `.respawn` if he is gone), the Brood of Nozdormu at neutral, god mode, the premises and the AI read",
                      nozdormu=True)

    # Death: 8736 accepted, Remulos killed at point 1: the quest fails
    a = dialog_open("fa", REM, REM_GUID)
    a += [accept_act(QT_NIGHT, "acc", "8736 \"%s\"" % QT_NIGHT), w(0.5)]
    a += esc_probe("em", 6, line="11282")
    a += [follow_until(REM, "trtSay['11283'] ~= nil", mx=100, mk="p1", c="the lead follows Remulos until he says 11283 (point 1; at most 50 s)"), w(1)]
    a += npcinfo("nf", "FALLBACK, a GM read (NM2): Remulos's faction at p1+1")
    a += wins("w1", "trtAcc", [("11283", 8, 40)], "a window: 11283 heard 8-40 s after the accept")
    a += pick_unit(REM) + [w(1), say(".die", "FALLBACK, named: the stand-in for a killing blow (the subject is the fail path, NF1): Remulos is selected"), mark("k"), w(1)]
    # the death clears the selection ("You should select a creature.", w2-20261116-180024): the corpse is picked again by name
    a += pick_unit(REM)
    a += npcinfo("nd", "FALLBACK, a GM read (item 9): the corpse's faction, picked again right after the death")
    a += status_read("q2", Q_NIGHT, "8736 at about k+3: the server's own state")
    a += lread("ql", "return trtq('%s')" % QT_NIGHT, "8736 in the quest log at k+4")
    a += [w(4), mark("kf")]
    a += pick_unit(REM) + [say(".respawn", "FALLBACK, recorded: Remulos is dead: `.respawn` brings him back for the next test"), w(6)]
    a += ensure_rem()
    a += npcinfo("nr", "FALLBACK, a GM read: Remulos's flags after the respawn")
    a += [w(0.5)]
    c = [E("11283=ok", "lua", after="w1", before="w1e", mn=1, quote="NM2: point 1: Remulos says 11283 (`mg:422-426`)"),
         E("Faction: 1254.", "chat", after="nf", before="nfe", mn=1, quote="NM2: his faction is 1254 at p1+1"),
         E("Quest ID: %d - [FAILED]" % Q_NIGHT, "chat", after="q2", before="q2e", mn=1,
           quote="NF1: Remulos dies during 8736: the quest is failed for the escort player: `.quest status 8736` reads \"[FAILED]\" at k+3 (`mg:384-403`); the rows have no failure script (D4)"),
         E("mg q=failed", "lua", after="ql", before="qle", mn=1, quote="NF1: the quest log's 8736 is failed"),
         F("seen 15491", "wire", after="acc", before="kf", quote="NF1: Eranikus never appears: Remulos died before the rift (the fail path ends the event)"),
         E("Faction: 635.", "chat", after="nd", before="nde", mn=1,
           quote="item 9 (the module fix, red until it lands): the module's death handler sets faction 996, not the template's 635 (`mg:401`; the outro does the same, `mg:519`); "
                 "read on the corpse, because the respawn resets the faction to the template's anyway (`esc:192`)"),
         E("npcFlags: 2.", "chat", after="nr", before="nre", mn=1, premise=True, quote="the respawned Remulos stands with the quest giver flag (`npcFlags: 2.`); otherwise the next step cannot be judged")]
    death = Step("Death", "Death: the lead accepts 8736, Remulos dies at point 1: the quest fails, no Eranikus; the respawn (NM2, NF1)", a, c, timeout=300)

    # Lost: 8447 accepted, the lead runs away: the lost check fails the quest
    a = [lua("trtEscOff = nil return 'mg escort reset'", "the escort state of the Death step is forgotten")]
    a += ensure_rem()
    a += dialog_open("lo", REM, REM_GUID)
    a += [accept_act(QT_LEG, "a2", "8447 \"%s\"" % QT_LEG), w(3)]
    a += wins("w2", "trtAcc", [("10866", 0, 5)], "a window: 10866 heard within 5 s of the accept")
    a += legs(([7955.0, -2255.0], "the lead runs east, away from Remulos (leg 1: 117 yd from the shrine)"),
              ([BEAR_AT[0], BEAR_AT[1]], "and on to the Great Bear Spirit: about 220 yd from the shrine, beyond the lost check's 100 yd"))
    a += walk_fallback("wf", BEAR_AT[0], BEAR_AT[1], ".go creature %d" % BEAR_GUID, 40, "the hop to the bear's spawn (the walk did not arrive; recorded)")
    a += [list(GM_OFF)[0], list(GM_OFF)[1], mark("l"), w(10)]
    a += status_read("q3", Q_LEG, "8447 at l+10: the server's own state")
    a += lread("ql2", "return trtq('%s')" % QT_LEG, "8447 in the quest log at l+12")
    a += [say(".gm on", "FALLBACK: the hop back to the shrine"), w(1), say(".go creature %d" % REM_GUID, "FALLBACK: back to Remulos's shrine"), w(8)] + list(GM_OFF) + [w(3)]
    a += [lua("ClearTarget() return 'clear'", "no unit is selected: a stale selection would pass for Remulos")]
    a += lread("ab", "return trtgone('%s')" % REM, "Remulos absent? the pick is made now ...", wait=1.5)
    a += lread("ab2", "return trtgone('%s')" % REM, "... and read a second time: the unit is not selectable", wait=0.5)
    a += lread("n7", "return trtyes('10867')", "10867 heard? (a record read: he never reaches the lake call)", wait=0.5)
    a += [say(".respawn", "FALLBACK, cleanup: Remulos back for the next card (recorded)"), w(3), lua("return trtabandon('%s')" % QT_LEG, "cleanup: 8447 is abandoned"), w(1)]
    c = [E("10866=ok", "lua", after="w2", before="w2e", mn=1, quote="WL1: Remulos says 10866 within 5 s of the accept"),
         E("Quest ID: %d - [FAILED]" % Q_LEG, "chat", after="q3", before="q3e", mn=1,
           quote="WL8: the lead beyond 100 yd and out of combat: the lost check fails 8447 for the escort player (`esc:249-353`, `mg:404-410`); the rows have no lost check (D7)"),
         E("mg q=failed", "lua", after="ql2", before="ql2e", mn=1, quote="WL8: the quest log's 8447 is failed"),
         E("mg gone=yes", "lua", after="ab2", before="ab2e", mn=1,
           quote="WL8: Remulos is home and `DisappearAndDie` (600 s respawn): he is not at the shrine (a Lua read after the hop back; the wire `gone` is out of the lead's view 200 yd away)"),
         E("mg said10867=no", "lua", after="n7", before="n7e", mn=1, quote="WL8: he never reaches the lake call: 10867 was not said (the lead left at a2+3)")]
    lost = Step("Lost", "Lost: the lead accepts 8447 and runs 220 yd away: the lost check fails the quest and Remulos is gone (WL8)", a, c, timeout=360)

    steps = finish(setup, [death, lost])
    add("mg-remulos-fail", "Keeper-Remulos",
        "Moonglade: Remulos dies during The Nightmare Manifests and the quest fails; the lead runs away from Waking Legends and the lost check fails it (NM2, NF1, WL8)",
        steps, 300, SETUP_WHY + "; the named `.die` (the stand-in for a killing blow) and the `.respawn`s", TRASH["mg-remulos-fail"], {}, [
            "Lead faction: One (Alliance): 8736 and 8447 have no race gate and Keeper Remulos is neutral (faction 635). "
            "RUN ORDER ON ONE WORLD: last of the three Remulos cards: mg-legends, mg-nightmare, then this card (its Setup respawns Remulos by `.respawn` after mg-nightmare, recorded; a temporary `.npc summon` follows only if that fails). "
            "Measures W2, NM2, NF1, WL8, item 9 (SHEET 5.1: Setup; Death; Lost). "
            "FALLBACKs: the hop to Remulos (and `.respawn` / `.npc summon`, recorded), `.modify rep 910 0` (8736 asks for neutral with the Brood of Nozdormu), god mode, `.die` on Remulos at point 1 (the subject is the fail path, not the killing blow), `.respawn` after it, the hop to the bear when the run does not arrive "
            "and back to the shrine, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). The dialogs, the accepts, the follow and the run away are the lead's own, GM off. "
            "WL8's wire `gone 11832` is replaced by a Lua read after the hop back to the shrine (Remulos is not selectable there): 220 yd away Remulos is out of the lead's view anyway, so a wire line would prove nothing; "
            "no clause reads the wire for it. Death's follow ends at once only when point 0's 11282 was not heard by acc+6 (points 0 and 1 are both on his spawn, so a place read would call a running escort off). "
            "KNOWN FAILS: none expected on either world: the rows carry Remulos's script and the failure script, so no step carries an `expect_fail`. "
            "Divergences left in the rows, none accepted: the HP steps run once per EventAI update; the rest of the builder's list. "
            "THE MODULE FIX, judged as FIXED, red on a C++ world whose module build lacks 8382bc693 (no `expect_fail` on a C++ world): item 9 (after Remulos's death and the `.respawn` the module leaves faction 996, not the template's 635: "
            "Death reads `Faction: 635.` on the corpse right after the death: the respawn resets the faction to the template's anyway, so the defect shows only between the death and the respawn; the same 996 at the success outro, `mg:519`, is followed by his despawn). Item 5 (a group's quest stays open after Remulos dies, NF2) needs a group and no player way is met here; item 4 is a crash-class pointer cast and no step judges it. About 5 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- the cards' shared prose, render, main
SETUP_WHY = "the fixed cost of the run: the hop to the subject (no game_tele names the place), god mode, the premises and the world proof"
FIX = "the module fixes of SHEET 8.2 items 2, 3 and 9 are the module commit 8382bc693; a world with an older module build stays red on them"
TRASH = {
    "mg-bear": ("n/a", "no hostile spawn stands within 140 yd of the bear (SHEET 1.2: the spawns near the event are deer, Lunar Festival revelers and wardens); nothing is cleared"),
    "mg-legends": ("n/a", "no hostile spawn stands within 140 yd of the shrine, the lake shore or the walk between them (SHEET 1.2); every unit the card meets is a subject; nothing is cleared"),
    "mg-nightmare": ("n/a", "no hostile spawn stands within 140 yd of the shrine, the stand or the house (SHEET 1.2); the phantasms and Eranikus are the subject, cleared wave by wave by the named FALLBACK"),
    "mg-remulos-fail": ("n/a", "no hostile spawn stands within 140 yd of the shrine or the bear (SHEET 1.2); nothing is cleared"),
}
HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-moonglade loaded: Keeper Remulos, the Great Bear Spirit, Eranikus) and on a rows world (rows run: i3 / w1, the module not loaded: "
    "the rows package mg-rows, dated update 20261118370000, carries Remulos, the bear and Eranikus; it needs core build d6d5ef98a or later, whose HEALTH_PERCENT flags its health tests use, and an older build refuses them at load). The world picks the mode; the card neither cleans nor switches it, and the Setup records the subject's AI class as the world proof (W2) where the subject has one. "
    "`depends` holds the module, the rows update 20261118370000 and the harness crate; the module fix is 8382bc693 (modules/mod-zone-moonglade). "
    "Quote keys: GB / RM / NM / ER / OT / NF / WL / QR / SP / W / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2. A module defect a player can see gets a module fix and the rows copy it; the cards judge the FIXED behaviour, "
    "so a step that meets such a defect is red on the C++ worlds until the fix lands (" + FIX + "), with no `expect_fail` on a C++ world. "
    "A crash-class defect (a raw pointer kept across a timer) is fixed by guids in the module and no step judges it. Where no player way meets a defect the card says so. "
    "A card's quests are absent before the run (the harness's quests_absent) and their prerequisites rewarded (quests_rewarded). Setup is the shortest legal way to the subject: hops, god mode, the premises and the AI read; the accepts, the clicks, the walks and the turn-ins are a player's, GM off. "
    "A quest's server state is read by `.quest status` (never `.quest complete` as a premise); the client's gossip and monster texts are benilla's and unverified until a first run records them, so every text is a tolerant substring and every gossip page is recorded. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not). Every window hangs on a mark or a clock set inside its own step; no step waits on a line one mode may never produce (the waits are `until`s with a maximum). "
    "Death is read by health, never by `UnitIsDead`; a melee would start only within 9.9 yd after walking in to 11.1 yd with the unit faced, and no step here swings. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, rewarded, absent, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.expect_fail, self.header = setup_why, expect_fail, header
        self.rewarded, self.absent = rewarded, absent
        self.trash, self.trash_why = TRASH[cid]
        self.party = "One"
        self.timeout = timeout or timeout_of(est)


QUESTS = {
    "mg-bear": ([], [Q_A, Q_H]),
    "mg-legends": ([8446, 41340, 41341], [Q_LEG, Q_STAG]),
    "mg-nightmare": ([8735], [Q_NIGHT]),
    "mg-remulos-fail": ([8735, 8446], [Q_NIGHT, Q_LEG]),
}


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
    rewarded, absent = QUESTS[cid]
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, rewarded, absent, timeout))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Moonglade/mg_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Moonglade/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-zone-moonglade loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the quest dialogs, the option clicks, the follow and the turn-ins; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append(("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items())) if c.expect_fail else "expect_fail = {}")
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-moonglade"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "mg"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Moonglade"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-moonglade/",')
    L.append("]")
    L.append('dungeon = "Moonglade"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-moonglade/"] + ROWS_UPDATES + ROWS_UPDATES_BY_CARD.get(c.cid, []) + ["trt:crates/trt/"]:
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
    card_bear()
    card_legends()
    card_nightmare()
    card_fail()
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
