import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Tanaris/ts_cards.py"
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

FLOOR = FL.Floors(os.path.join(HERE, "ts_floor.tsv"), "test-cases/Tanaris/ts_cards.py", check=CHECK_ONLY)

LEAD = "One"
ORKO = "Orko"
TOOGA, TORTA = "Tooga", "Torta"
T_E, TT_E = 5955, 6015
TOOGA_G = 22831  # Tooga's spawn (`.go creature`), -8398.58 -3858.42 11.93
Q_TOOGA, QT_TOOGA = 1560, "Tooga's Quest"
TORTA_AT = (-7056.02, -4812.75)
WATER_AT = (-7032.66, -4906.20)
AQ, AQ_E = "Aquementas", 9453
Q_AQ, QT_AQ = 4005, "Aquementas"
Q_CU, QT_CU = 2882, "Cuergo's Gold"
PIRATES = ["Treasure Hunting Pirate", "Treasure Hunting Swashbuckler", "Treasure Hunting Buccaneer"]
PIRATE_ES = (7899, 7901, 7902)
YK, YK_E, YK_G, IRON_G = "Yeh'kinya", 8579, 23270, 23449
Q_YK, QT_YK = 8181, "Confront Yeh'kinya"
YK_AT = (-6903.4, -4840.94)
YK_P1 = (-6909.69, -4840.58)
# Ironboot -> Yeh'kinya: a dry gully runs north-south between them, a goblin wall (Tanarisgoblinwall02 on posts) along each rim from y -4828
# south (x about -6963 and -6916); the straight walk stopped at the west wall after 17 yd in the first runs (w1-20261115-144815,
# i1-20261115-145251: "walked 17.3 yd, blocked at X -6964.6 Y -4834.1"). The way goes round the walls' north ends, down into the gully where it
# is shallow (y -4790) and up again; offline over the server's floor (vmapfloor, 0.5 yd samples): no object surface in any column of the way, the
# steepest piece 19 deg (the rims at y -4822 are 45 deg).
YK_WAY = [(-6972.0, -4826.0, "north-east from Ironboot, past the west wall's north post"),
          (-6968.0, -4792.0, "north along the west rim to where the gully is shallow"),
          (-6915.0, -4790.0, "east across the gully, past the east wall's north end")]
Q_SA, QT_SA = 41762, "A Deal Worth Taking"
Q_SH, QT_SH = 41764, "Oil-Based Grievances"
REG = 41995  # Kalke's Energy Regulator

# Tooga's way from his spawn (-8398.58, -3858.42) to 2 yd past Torta: 30 legs, every leg at least 30 yd from every hostile spawn of the
# offline table (sql/base creature; wander ignored, the hostiles within 30 yd of his spawn cleared by the Setup); the last leg ends 2 yd past her on
# the line from the leg before. Rocks: the lead's walk stops at a rock's collision while Tooga paths round it. The old leg (-7720, -4450) ->
# (-7620, -4530) ran into two rocks and stopped both runs (w1-20261115-154920, i1-20261115-155145: "walked 20.4 yd, blocked at X -7704.0
# Y -4462.7", Tooga 0.3 yd from the lead; i1 then "blocked at X -7662.7 Y -4489.5"), and the old legs (-8080, -4330) -> (-8080, -4430) ->
# (-8060, -4450) -> (-7920, -4450) ended on a rock and stopped at another ("walked 9.8 yd, blocked at X -8050.4 Y -4448.1" on both). Those
# pieces are re-laid offline over the server's models (vmapfloor, 1 yd grid, a model surface 0.6 to 6 yd over the ground is a rock): no rock
# within 2.5 yd of any new leg's line.
LEGS = [(-8420.0, -3990.0), (-8420.0, -4030.0), (-8380.0, -4050.0), (-8300.0, -4050.0), (-8280.0, -4090.0), (-8280.0, -4190.0),
        (-8300.0, -4210.0), (-8280.0, -4230.0), (-8280.0, -4250.0), (-8220.0, -4250.0), (-8200.0, -4290.0), (-8100.0, -4310.0),
        (-8081.0, -4344.0), (-8070.0, -4383.0), (-8015.0, -4394.0), (-7980.0, -4450.0), (-7920.0, -4450.0), (-7900.0, -4430.0),
        (-7860.0, -4450.0), (-7720.0, -4450.0), (-7667.0, -4454.0), (-7624.0, -4436.0), (-7590.0, -4480.0), (-7520.0, -4565.0),
        (-7500.0, -4610.0), (-7440.0, -4650.0), (-7300.0, -4670.0), (-7180.0, -4730.0), (-7140.0, -4810.0), (-7054.02, -4812.82)]
T_START = (-8398.58, -3858.42)
_p = T_START
for _q in LEGS:
    assert math.hypot(_q[0] - _p[0], _q[1] - _p[1]) <= 145, (_p, _q)
    _p = _q
assert math.hypot(LEGS[-1][0] - TORTA_AT[0], LEGS[-1][1] - TORTA_AT[1]) < 2.5

# the way away: one leg on foot to A1 (112 yd from his spawn), then the hop to A2, 141 yd from A1 (he keeps within a few yd of Pali, so only the hop puts
# her beyond the follower's 100 yd)
AWAY1 = (-8416.6, -3969.4)
AWAY2 = (-8300.0, -4050.0)
assert 110 <= math.hypot(AWAY1[0] - T_START[0], AWAY1[1] - T_START[1]) <= 115
assert math.hypot(AWAY2[0] - AWAY1[0], AWAY2[1] - AWAY1[1]) >= 120
FB_AWAY2 = FLOOR.go(1, AWAY2[0], AWAY2[1], 10.0, "away: 141 yd from the first away point, 30 yd from every hostile (the leg end of the Tooga route)")
FB_AWAY1 = FLOOR.go(1, AWAY1[0], AWAY1[1], 12.2, "back: the first away point, where Tooga stood at the move away")
FB_CIRCLE_XY = (-8165.0, -5078.0)
FB_CIRCLE = FLOOR.go(1, FB_CIRCLE_XY[0], FB_CIRCLE_XY[1], 15.9, "the circle of Aquor, 5 yd from the summoning circle")
LM_AT = (-10119.7, -4052.46)
LM_GUID = 230924                # the landmark's spawn (SHEET 2, `tw_world_gameobject.sql:56`)
FB_LM = FLOOR.go(1, LM_AT[0] + 6, LM_AT[1], 5.33, "6 yd north of the inconspicuous landmark, on the sand")
PANELS = [("Alpha", 2020225, (-9515.34, -2062.75, 121.54)), ("Beta", 2020226, (-9390.39, -2020.92, 123.82)),
          ("Gamma", 2020227, (-9430.09, -1941.62, 128.51)), ("Delta", 2020228, (-9379.01, -1879.19, 128.56))]
FB_PANEL = {n: FLOOR.go(1, p[0] + 4, p[1], p[2], "4 yd north of panel " + n) for (n, e, p) in PANELS}
FB_TOOLBOX = FLOOR.go(1, -9859.92, -2176.43, 27.97, "Kalke's Toolbox")

TXT = {  # the monster-say record: a plain word of each text as the module and the shared rows have it (benilla's client: unverified)
    "2137": "Torta, my love",
    "2138": "waiting here",
    "2139": "dearest Torta",
    "2140": "Enough with the rambling",
    "yes": "Yes Torta. Whatever",
    "2145": "try not to get lost",
    "thirst": "I'm Thirsty",
    "worried": "Torta must be so worried",
    "5465": "Who dares awaken Aquementas",
    "10457": "Blood and souls for Hakkar",
    "8181": "It is true. The wheels of doom",
    "3931": "Get away from our treasure",
    "3932": "That's our treasure",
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

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-tanaris loaded) and on a rows world (rows run: i3 / w1, the module not loaded: "
    "the creatures, the landmark and the panels run the rows package of SHEET 8.2 R1, update 20261118090000, applied on both). "
    "The world picks the mode; the card neither cleans nor switches it. Quote keys: ts = modules/mod-zone-tanaris/src/tanaris.cpp, fai = src/game/AI/"
    "ScriptedFollowerAI.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, es = the event script of event 3708, aie = the creature AI events of the pirates, "
    "go = src/game/Objects/GameObject.cpp, pl = src/game/Objects/Player.cpp, bt = sql/base/tw_world_broadcast_text.sql, w0507 / w0507r / w0510 / w0511 / "
    "w0619 = the dated world updates of 2026-05 and 2026-06; the rows of SHEET 1 (W, TG, AQ, LM, YK, SW) are cited in the quotes. Setup is the shortest legal "
    "way to the subject (the hops, god mode, the premises, the clears); the accepts, the walks, the uses, the gossips, the fights, the loot and the turn-ins are "
    "a player's, GM off. A quest's server state is read by `.quest status` (never `.quest complete` as a premise), the client's quest log beside it. "
    "The speakers' lines as benilla shows them are unverified until a first run, so the monster-say record matches a plain word of each text. A read of a spawn "
    "or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not and the client drops it at the next visibility pass, `go:1278-1284`). "
    "Every window hangs on a mark set inside its own step and ends inside it, so the steps whose windows hang on one mark are one step here; a chat forbid has a "
    "`.gps` reply inside its window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The fights: a swing starts only within 9.9 yd and "
    "again while no blow has been read for 4 s; the lab's FALLBACK blow `.aoedamage` is named where it stands and its count is recorded; deaths are the "
    "combat log's \"X dies.\" lines only. No KNOWN FAILS: the rows package of SHEET 8.2 R1 (update 20261118090000) is applied, and update 20261118330000 gives the panels' credit by rows "
    "(QUEST_CREDIT 83 with a game object source, in the core since 2d380d6dc), so D9 is closed and every step is judged on both modes. "
    "Open, never accepted: D9b (core: the panel's option shows for the whole quest, not per panel) and D10 (the follower group rule, DECISIONS 4: no group card; the core's newer escort group test, where a dead member, one out of range or one "
    "without the quest counts as lost, is the escort base's only: the follower base still counts any member within 100 yd, dead or alive, so the gap stays open). The module defects TG3 (Tooga's line odds) and YK11 (Yeh'kinya's "
    "weapons after her scene) are notes: recorded, not judged, not expect-failed. No old card covers this module. `depends` holds the module and the runner; "
    "the rows updates are in ROWS_UPDATES.")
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
        # GM off before the sweep: a GM is neutral to every unit (`GetReactionTo`, Object.cpp:3535-3536), so a GM's `.aoedamage` takes a friendly
        # subject with no reputation list too (faction 35): Tooga died to it in the first runs (w1-20261115-144049, wire `melee by player on 5955 20000`)
        acts += list(GM_OFF)
        acts += [say(".aoedamage 20000 30", "FALLBACK, setup: the clear of the hostiles within 30 yd of the subject's ground, GM off (the player's valid targets only: "
                                            "the subject is friendly to the player; a GM's sweep would take him too); the count is recorded"), w(1),
                 lua("trtAoeN = 1 return 'ts setup aoe=' .. trtAoeN", "a record, not judged: the Setup's `.aoedamage` count"), w(1)]
    return acts


# ---------------------------------------------------------------------------------------------------------------------------------------- Tooga
def setup_tooga():
    acts = setup_open(LEAD, "", ".go creature %d" % TOOGA_G, "Tooga at his spawn (no game_tele names the place); he wanders about 20 yd, so the place is read, not assumed")
    acts += [w(2)]  # GM is off already: the clear's sweep runs as a player's
    acts += pick_unit(TOOGA)
    acts += [until("if trtfd('%s', 2) then return true end return false" % TOOGA, every=0.5, mx=40,
                   c="Tooga wanders: if he is more than 11 yd from the lead (3D), the lead follows him until he is (GM is off already, so the follow is a player's), at most 20 s"), w(0.5)]
    acts += pick_unit(TOOGA)
    acts += lread("v0", "return trtunit('%s')" % TOOGA, "Tooga: alive, within 11 yd of the lead (3D), out of combat")
    acts += npc_info("ni", "his flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected Tooga")
    acts += [lua("ClearTarget() return 'clear'", "the pick goes"), w(0.5)]
    acts += gps_probe("sg") + [mark("su")]
    chk = [E("ts unit=ok near idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Tooga is alive, within 11 yd of the lead and out of combat (the Setup cleared the hostiles by his spawn); otherwise a pull, an earlier run's escort or a "
                   "corpse is there and the card cannot be judged"),
           P_FLAG("npcFlags: 2.", "ni", "at rest Tooga is a quest giver (npc flags 2, `w0507r:1865`); otherwise an earlier run's follow is not over (he is back 300 s after "
                                        "his despawn) and the card cannot be judged"),
           P_FLAG("Faction: 35.", "ni", "at rest Tooga has faction 35 (the template); otherwise cannot judge")]
    chk += aiinfo_checks("ai", ("npc_toogaAI", ["AggressorAI", "CreatureEventAI"]), "Tooga", "AggressorAI from his template on a C++ world (ai_name ''), CreatureEventAI from the rows package")
    chk.append(F("gone %d " % T_E, "wire", after="s0", before="su", premise=True,
                 quote="Tooga is not despawned from the Setup's start to its end; otherwise an earlier run's follow is still running and the card cannot be judged"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Setup: god mode, one hop to Tooga, the clear by his spawn, his flags and faction before the accept and his AI class read (W2)", acts, chk, control=True)


def accept_tooga():
    acts = [lua("trtAcc = nil return trtwatch()", "the record is armed afresh at the accept")]
    acts += near_click(TOOGA, TOOGA_G, "the player's click on Tooga opens his quest dialog (a quest giver with 1560 to give, `w0507r:1865`)")
    acts += lread("dd", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % esc(QT_TOOGA), every=2, mx=10, mk="acc",
                   c="the player presses Accept on 1560 \"Tooga's Quest\" (the module's accept hook runs at it)"), w(0.5),
             hold_until("trtAcc", 1)]
    acts += npc_info("f1", "TG1: at the accept + 1 s his npc flags and faction (GM mode stays off: the command asks the account's level)")
    acts += [mark("ae")]
    chk = [E("Faction: 290.", "chat", after="f1", before="f1e", mn=1,
             quote="TG1: at the accept his faction goes to 290 (`ts:499-508`, `fai:314-351`): `.npc info` at the accept + 1 s says \"Faction: 290.\""),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="TG1: and his npc flags go to 0, so there is no second accept while he follows (`fai:314-351`): \"npcFlags: 0.\""),
           F("gone %d " % T_E, "wire", after="s1", before="ae",
             quote="TG9 / TG11: no early abort: Tooga does not vanish between the Setup's end and the accept's end")]
    return Step("Accept", "One accepts 1560 through Tooga's dialog: his faction goes to 290 and his npc flags to 0 (TG1)", acts, chk, timeout=120)


def P_FLAGS0():
    return P_FLAG("npcFlags: 0.", "f1", "the follow started: Tooga's npc flags are 0 at the accept + 1 s (the Accept step's read; TG1); otherwise there is no "
                                        "follow to judge")


SUB = 50  # yd: the longest piece of a leg between two guards of the follower


def guard(why):
    return until("return trtgd('%s')" % TOOGA, every=0.5, mx=120,
                 c="the guard on Tooga %s: he is selected; farther than 11 yd the lead follows him back; in a fight the lead stays by him and the FALLBACK "
                   "`.aoedamage` comes 3 s into it (count recorded); done when he is near and out of combat, at most 60 s" % why)


def legs_on_foot(p, q, i, n, row="TG2"):
    """The walk from p to q in pieces of at most SUB yd on the same straight line, a guard after each piece but the last: the hostiles stand
    30 yd off the way but wander 25 yd, so a foe can jump Tooga while the lead walks on, and a piece keeps the lead within about 60 yd of
    him (the follower's 100 yd)."""
    k = max(1, int(math.ceil(math.hypot(q[0] - p[0], q[1] - p[1]) / SUB)))
    acts = []
    for j in range(1, k):
        acts += [walk(round(p[0] + (q[0] - p[0]) * j / k, 2), round(p[1] + (q[1] - p[1]) * j / k, 2), "%s: leg %d of %d, piece %d of %d, on foot" % (row, i, n, j, k)),
                 guard("after piece %d of leg %d" % (j, i))]
    acts += [walk(q[0], q[1], "%s: leg %d of %d%s, on foot (a walk is at most 150 yd, a straight line through the world's collision)"
                  % (row, i, n, (", piece %d of %d" % (k, k)) if k > 1 else ""))]
    return acts


def leg_acts(i, x, y, p):
    t = "g%d" % i
    acts = legs_on_foot(p, (x, y), i, len(LEGS))
    acts += [until("return trtfg(nil, 8, true)", every=0.5, mx=60,
                   c="a defend after the leg: the nearest enemy within 28 yd is fought (a swing only within 9.9 yd, FALLBACK `.aoedamage` after 8 s of it, the count is recorded); "
                     "the way keeps 30 yd from every hostile spawn, so this is mostly one idle tick"),
             guard("at the leg's end"),
             walk(x, y, "back to the leg's end if the guard took the lead off it (a walk of 0 yd otherwise; a walk ends the client's follow)"),
             w(2.5)]
    acts += pick_unit(TOOGA, mx=8)
    acts += unit_gps(t, x, y, 6, "TG2: Tooga's place after leg %d, against the leg's end where the lead stands" % i)
    return acts, E("ts %s ok" % t, "lua", after=t, before=t + "e", mn=1,
                   quote="TG2: after leg %d he is within 6 yd of the lead (`.gps` on him against the leg's end, (%.0f, %.0f)): he follows at his gait (`fai:314-351`, `MoveFollow`)" % (i, x, y))


def card_tooga():
    S = step_marks(["Accept", "Walk", "Arrive", "Turn-in"])
    setup = setup_tooga()
    accept = accept_tooga()
    acts, chk = [lua("trtAoeN = 0 trtSwN = 0 trtDieN = 0 trtGdN = 0 return 'ts walk armed'", "the fight counts of the walk start afresh")], [P_FLAGS0()]
    p = T_START
    for i, (x, y) in enumerate(LEGS[:-1], 1):
        a, c = leg_acts(i, x, y, p)
        acts += a
        chk.append(c)
        p = (x, y)
    acts += lread("tr", "return trtyes('thirst') .. ' ' .. trtyes('worried') .. ' aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDieN or 0) .. "
                        "' guards=' .. tostring(trtGdN or 0)",
                  "TG3 / TG4: a record, not judged: the random lines heard on the walk (the module's odds are a defect, 2/51 each), the FALLBACK blows, the swings, the deaths and "
                  "the guard's fights")
    acts += [mark("z2")]
    chk.append(F("gone %d " % T_E, "wire", after="s2", before="z2",
                 quote="TG9: Tooga does not vanish on the way (the card keeps him within 100 yd of the lead and 30 yd from every hostile)"))
    s_walk = Step("Walk", "One walks the way to Torta in %d legs: Tooga follows and is within 6 yd after each one (TG2)" % (len(LEGS) - 1), acts, chk, timeout=1500)

    # Arrive + Talk + Water: every window hangs on the arrival mark a.
    x, y = LEGS[-1]
    acts = [lua("trtA = nil return trtwatch()", "the monster-say record is armed afresh at the arrival")]
    acts += legs_on_foot(LEGS[-2], LEGS[-1], len(LEGS), len(LEGS))[:-1]
    acts += [walk(x, y, "TG7: the last leg ends 2 yd past Torta, so Tooga comes within 5 yd of her"),
             mark("a"), lua("trtA = GetTime() return 'ts a clock'", "the arrival's clock")]
    acts += status_reads("as", Q_TOOGA, "TG7: the quest as the server holds it at the arrival (COMPLETE; the credit waits for his next move within 5 yd of her)")
    acts += [hold_until("trtA", 34.5, c="One stands by Torta and Tooga to a+34.5: the six lines come at about +6, +11, +16, +21, +26, +31 s")]
    acts += lread("tl", "return trtsayat('2137', trtA, 4, 9) .. ' ' .. trtsayat('2138', trtA, 9, 14) .. ' ' .. trtsayat('2139', trtA, 14, 19) .. ' ' .. "
                        "trtsayat('2140', trtA, 19, 24) .. ' ' .. trtsayat('yes', trtA, 24, 29) .. ' ' .. trtsayat('2145', trtA, 29, 34) .. ' spk=' .. tostring(trtSpk['2137']) .. "
                        "'/' .. tostring(trtSpk['2138']) .. '/' .. tostring(trtSpk['2139']) .. '/' .. tostring(trtSpk['2140']) .. '/' .. tostring(trtSpk['yes']) .. '/' .. tostring(trtSpk['2145'])",
                  "TG8: the monster-say record: each of the six lines within its window from the arrival, with its speaker (a record)")
    acts += gps_probe("gp")
    acts += pick_unit(TOOGA, mx=8)
    acts += unit_gps("wp", WATER_AT[0], WATER_AT[1], 85, "TG9: Tooga on his way to the water, read at about a+38 (the walk starts at +31, his gait 8 yd/s)", lo=3)
    acts += [hold_until("trtA", 91, c="One waits to a+91: Tooga reaches the water 96 yd off at about a+45 and vanishes there"), mark("z3")]
    chk = [P_FLAGS0(),
           E("Quest ID: %d - [COMPLETE]" % Q_TOOGA, "chat", after="a", within=3, mn=1,
             quote="TG7: Torta is within 5 yd of him and he has no victim: 1560 is complete for the leader's group (`ts:388-406`, his line-of-sight check, on his next move): "
                   "`.quest status`, read three times about 0.9 s apart, says \"[COMPLETE]\" in a+0 .. a+3")]
    for k, (key, who, lo, hi, nm) in enumerate([("2137", "Tooga", 4, 9, "2137"), ("2138", "Torta", 9, 14, "2138"), ("2139", "Tooga", 14, 19, "the module's 2139"),
                                                ("2140", "Torta", 19, 24, "2140"), ("yes", "Tooga", 24, 29, "\"Yes Torta. Whatever your heart desires...\""),
                                                ("2145", "Torta", 29, 34, "the module's 2145")]):
        chk.append(E("ts say%s=ok" % key, "lua", after="tl", before="tle", mn=1,
                     quote="TG8: %s says %s (`ts:419-464`, benilla, unverified) in a+%d .. a+%d: the monster-say record holds it within that window" % (who, nm, lo, hi)))
    chk += [F("I'm Thirsty", "chat", any_=["Torta must be so worried"], after="a+3", before="gpe",
              quote="TG3: the random lines stop at the arrival (the follow is complete, `ts:466-482` runs only in progress): neither \"I'm Thirsty.\" nor \"Torta must be so worried.\" from "
                    "a+3 (the credit's own window: a line in its last moment of follow is no fault) to a+36 (the Walk's lines are recorded, not judged: random); a `.gps` reply is "
                    "inside the window"),
            E("ts wp ok", "lua", after="wp", before="wpe", mn=1,
              quote="TG9: at about a+38 he is on his way to the water (-7032.66, -4906.20): between 3 and 85 yd from it (96 yd at the start of his walk at +31; `ts:408-417`, `fai:209-278`)"),
            E("gone %d " % T_E, "wire", after="a+33", within=57, mn=1,
              quote="TG9: he walks to the water and vanishes on arrival: wire `gone %d ` in a+33 .. a+90 (96 yd at his gait, about 7.1 yd/s)" % T_E)]
    s_arr = Step("Arrive", "One arrives at Torta: 1560 completes, the six lines are said in turn, Tooga walks to the water and vanishes (TG7, TG8, TG9)", acts, chk, timeout=240)

    # Turn-in.
    acts = [lua("trtR = nil return 'ts turn-in'", "no earlier clock is left")]
    acts += near_click(TORTA, TORTA, "the player's click on Torta opens her dialog (1560 is complete and she is its ender, `w0507r:1865`)")
    acts += lread("dt", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % esc(QT_TOOGA), every=2, mx=12, mk="r",
                   c="the player works the dialog of 1560 to the reward and takes the first choice if there is one"), w(2)]
    acts += status_read("ts", Q_TOOGA, "TG18: the quest as the server holds it after the turn-in (rewarded)")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_TOOGA, "chat", after="as", before="ase", mn=1, premise=True,
             quote="1560 was complete at the arrival (TG7); otherwise the turn-in cannot be judged"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_TOOGA, "chat", after="ts", before="tse", mn=1,
             quote="TG18: Torta ends 1560 (`w0507r:1865`): the turn-in is taken and the server holds the quest as rewarded; equal on both once TG7 holds")]
    s_turn = Step("Turn-in", "One turns 1560 in at Torta: the server holds it as rewarded (TG18)", acts, chk, timeout=120)

    steps = finish(setup, [accept, s_walk, s_arr, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("ts-tooga", "Toogas-Quest",
        "Tanaris: Tooga's Quest -- the follow to Torta in %d legs, 1560 completes, the six lines, the water, the turn-in (W2, TG1, TG2, TG7, TG8, TG9, TG18)" % len(LEGS),
        steps, 800, SETUP_WHY + "; the clear by his spawn", "clear",
        "the Setup's `.aoedamage` clears the Blisterpaw Hyena 24.5 yd from his spawn (the only hostile within 50 yd); every leg of the way keeps 30 yd from every hostile spawn "
        "of the offline table, but they wander 25 yd, so a foe may still jump Tooga: the legs are walked in pieces of at most %d yd with a guard on him after each "
        "(FALLBACK blow 3 s into his fight), and a defend after each leg end" % SUB,
        {}, [
            "Lead faction: One (Alliance): neutral goblin content, 1560 for every race. Measures W2, TG1, TG2, TG7, TG8, TG9, TG18 (SHEET 5: Setup, Accept, Walk, Arrive, Talk, Water, "
            "Turn-in; Tooga 5955, Torta 6015, the quest 1560); Arrive, Talk and Water are one step here because their windows hang on the arrival mark a. The Setup's order differs "
            "from the SHEET's in one point: GM goes off before the clear and the premises: the follow to him is a player's, and a GM's `.aoedamage` takes Tooga too (a GM is neutral to every unit; the first runs w1-20261115-144049 and i1-20261115-144053 lost him to it). FALLBACKs: the hop to him, god mode, the clear, the reads "
            "(`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), the defend's and the guard's `.aoedamage` (count recorded). The accept, the walk, the follow-up and the turn-in are "
            "a player's. The legs of the way (%d legs, about %d yd, planned offline from the spawn tables and the server's floor, none walked yet: a blocked leg shows as a TG2 miss, "
            "the first run sets the legs) end each on open ground; the last leg ends 2 yd past Torta so that he comes within 5 yd of her. Every hostile spawn stands 30 yd or more "
            "off the way, but they wander 25 yd and a foe that jumps Tooga holds him while the lead walks on: each leg is walked in pieces of at most %d yd on its own line, and after "
            "each piece a guard on him (followed back when farther than 11 yd; in a fight the FALLBACK blow 3 s into it, count recorded), so the lead is never far beyond his "
            "100 yd. TG2 reads him against the leg's end where One stands, within 6 yd, 2.5 s after the leg (One walks back to the end if the guard took him off it). A forbid on "
            "`gone 5955` runs from the Setup to the arrival (no early abort). TG7 is read three times in a+0 .. a+3 (the credit waits for his next move by her). TG3 (his random "
            "lines) is recorded on the walk, never judged; the chat forbid from a+3 to a+36 has a `.gps` reply inside it. The lines are matched by a plain word of each text "
            "(benilla, unverified). No KNOWN FAILS: the rows of R1 (update 20261118090000) play the subject on i3 / w1, so every step is judged on both modes. "
            "About 13 min. RERUN: he is back "
            "300 s after the water; run ts-tooga-lost first on a world, then this card at least 300 s later (per world). Not covered: TG3 (random), TG4-TG6, TG10, TG12-TG17 (E / U rows)."
            % (len(LEGS), round(sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip([T_START] + LEGS, LEGS))), SUB),
        ])


def card_tooga_lost():
    S = step_marks(["Accept", "Away", "End"])
    setup = setup_tooga()
    accept = accept_tooga()
    acts = [lua("trtD = nil trtAoeN = 0 trtGdN = 0 return 'ts away armed'", "no earlier read is left")]
    acts += legs_on_foot(T_START, AWAY1, 1, 1, "TG11: the lead runs 112 yd from his spawn to open ground (he follows at 8 yd/s, faster than the lead's 7)")
    acts += [guard("at the first away point (a foe on him holds his distance check: it runs only with no victim)")]
    acts += [walk(AWAY1[0], AWAY1[1], "back to the first away point if the guard took the lead off it (a walk of 0 yd otherwise; a walk ends the client's follow)"), w(1)]
    acts += pick_unit(TOOGA, mx=8)
    acts += unit_gps("tp", AWAY1[0], AWAY1[1], 100, "TG11: Tooga's place against the lead's: the abort needs more than 100 yd")
    acts += [mark("l"),
             lua("trtL = GetTime() return 'ts l clock'", "the clock of the move away")]
    acts += fallback_go(FB_AWAY2, "true", "away", "he keeps within a few yd of the lead on foot (his run speed is above the lead's), so only a hop puts the lead beyond the follower's 100 yd "
                                                   "(141 yd from the first away point); the hop's z is the server's floor; then the player again")
    acts += from_point("ar", AWAY1[0], AWAY1[1], "the lead's distance from the first away point after the hop (a record)")
    acts += [until("return GetTime() - trtL >= 11", every=0.5, mx=40, c="the window of TG11 closes at l+10"),
             hold_until("trtL", 25, c="the lead stays at the second away point to l+25: a follower that kept his follow runs after him (8 yd/s) and is back in view within 100 yd in "
                                      "a few seconds")]
    acts += fallback_go(FB_AWAY1, "true", "back", "the hop back to the first away point, where he stood at l: a Tooga still standing there is in view again (his respawn is 300 s off "
                                                   "and his spawn 112 yd from here); then the player again")
    acts += [w(2, "the client's visibility pass after the hop"), mark("z2")]
    chk = [P_FLAGS0(),
           E("gone %d " % T_E, "wire", after="l", within=10, mn=1,
             quote="TG11: the leader is beyond 100 yd: he vanishes (`fai:209-278`, MAX_PLAYER_DISTANCE, checked every 300 ms with no victim): wire `gone %d ` in l+0 .. l+10 of the "
                   "move away" % T_E),
           F("seen %d " % T_E, "wire", after="l", before="z2",
             quote="TG11: the `gone` is his despawn, not the client's range (the hop alone takes him out of it: 141 yd): no wire `seen %d ` from l to the step's end, through the "
                   "lead's stay at the second away point to l+25 (a follower that missed the abort runs after him into view) and 6 s after the hop back to the first away point (one "
                   "that stood still is in view there); his respawn is 300 s off" % T_E)]
    s_away = Step("Away", "One moves beyond 100 yd from Tooga: he vanishes, and is not in view when One comes back (TG11)", acts, chk, timeout=300)

    acts = [lua("trtGX = nil return 'ts end'", "no earlier read is left")]
    acts += status_read("es", Q_TOOGA, "TG11: the quest as the server holds it after the abort (INCOMPLETE: the abort fails nothing, SHEET 8.2 item 1)")
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_TOOGA, "FALLBACK, cleanup, not judged: 1560 is removed, so a rerun starts clean"), w(2), NO_TARGET, w(0.5)]
    acts += lread("eq", "return trtq('%s')" % esc(QT_TOOGA), "a record, not judged: the quest log's 1560 after the removal")
    chk = [P_FLAGS0(),
           E("Quest ID: %d - [INCOMPLETE]" % Q_TOOGA, "chat", after="es", before="ese", mn=1,
             quote="TG11: the abort only makes him vanish, 1560 is not failed (`fai:209-278`, SHEET 8.2 item 1, DECISIONS 3): `.quest status` says \"[INCOMPLETE]\"")]
    s_end = Step("End", "1560 is still incomplete, not failed; it is removed for the next run (TG11)", acts, chk, timeout=120)

    steps = finish(setup, [accept, s_away, s_end])
    assert [s.name for s in steps[1:]] == list(S)
    add("ts-tooga-lost", "Toogas-Quest",
        "Tanaris: Tooga's Quest -- the lead beyond 100 yd: Tooga vanishes, 1560 is kept (W2, TG1, TG11)",
        steps, 190, SETUP_WHY + "; the clear by his spawn", "clear",
        "the Setup's `.aoedamage` clears the Blisterpaw Hyena 24.5 yd from his spawn (11 yd off the way to the first away point: it may be beyond the clear when he stood "
        "away from his spawn, and the guard meets it); the second away point keeps 30 yd from every hostile spawn",
        {}, [
            "Lead faction: One (Alliance): neutral goblin content, 1560 for every race. Measures W2, TG1, TG11 (SHEET 5: Setup, Accept, Away, End; Tooga 5955, the quest 1560). "
            "FALLBACKs: the hop to him, god mode, the clear (GM off: a GM's `.aoedamage` takes Tooga too, w1-20261115-144049), the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), `.quest remove` at the end, and the `.go xyz` to the second "
            "away point: Tooga runs at 1.14 times the lead's speed and keeps within a few yd of him on foot, so the lead's run alone never passes the follower's 100 yd; the hop "
            "does (the SHEET's \"on foot, FALLBACK `.go xyz`\" is the hop in every run). The mark l stands before the hop and the `gone` window runs l+0 .. l+10. The hop alone takes "
            "him out of the client's range too, so the `gone` cannot tell the abort from the range: a forbid on `seen 5955` from l to the step's end does, through the "
            "stay at the second away point to l+25 and 6 s after a FALLBACK hop back to the first one (`.go xyz`, his place at l). The walk to the first away point is "
            "walked in pieces with a guard on him after each (a foe on him holds his distance check). No KNOWN FAILS: the rows of R1 (update 20261118090000) play the subject on i3 / w1, so every step is judged on both modes. About 2 min. RERUN: he is "
            "back 300 s after his despawn (his spawn time); run this card first on a world, then ts-tooga at least 300 s later. Not covered: TG12 (the same abort), TG14 (D10, open).",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Aquementas
# A player's step by the circle after the switch to faction 91: the switch alone starts no fight (SetFactionTemplateId schedules no AI notice,
# Unit.cpp:5535-5562), a unit's move does (OnRelocated -> ScheduleAINotify, the 1 s Visibility.AIRelocationNotifyDelay -> MoveInLineOfSight).
# The first runs stood still and he never attacked on either mode (w2-20261115-144750, i3-20261115-145136: "Faction: 91." at s+12, no
# `attack start by 9453`). Two points 3.5 yd apart, both within 6 yd of his place (-8170.7, -5078.1): one of the two walks moves One whatever
# spot the fight before left him on.
AQ_STEP = (walk(-8167.5, -5075.5, "a player's step towards Aquementas (3.5 yd): the move his hostile faction needs to see One (MoveInLineOfSight)"),
           walk(FB_CIRCLE_XY[0], FB_CIRCLE_XY[1], "a player's step back to the hop point, 5.7 yd from him"))
def card_aquementas():
    S = step_marks(["First", "Kill", "Second"])
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TS, "the card's Lua helpers"), lua("return trtwatch()", "the record is armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            SELF, w(0.5),
            say(".quest add %d" % Q_AQ, "FALLBACK, setup: 4005 is in the log (the accept is not the subject; the giver is in another zone)"), w(1),
            say(".additem 11169 1", "FALLBACK, setup: the Book of Aquor"), w(0.5), say(".additem 11172 10", "FALLBACK, setup: ten Shards... claws (11172), the claw of the "
                                                                                                   "totem's price minus one"), w(0.5),
            say(".additem 11173 1", "FALLBACK, setup: the third item of the totem's price"), w(1), NO_TARGET, w(0.5),
            say(FB_CIRCLE, "FALLBACK, setup: the one hop, 5 yd from the circle of Aquor (no game_tele names the place)"), w(8)]
    # A leftover: an earlier run's summon (despawn type 1, a 300 s timer that runs only while he is updated) whose cell no player stood in keeps his
    # timer until a player comes; the cell's first update then hands him the whole idle time and he despawns (w2-20261115-154202: the unit of
    # w2-20261115-144750 seen 15:42:47 after the hop, `gone 9453` 15:42:49). One waits for that; a living one still there is killed (named FALLBACK).
    acts += [lua("trtLo = GetTime() return 'ts leftover clock'", "the clock of the wait for a leftover Aquementas"),
             until("TargetByName('%s', true) if GetTime() - trtLo >= 15 then return true end if GetTime() - trtLo < 4 then return false end "
                   "return not (UnitName('target') == '%s' and UnitHealth('target') > 0)" % (AQ, AQ), every=1, mx=20,
                   c="One stands 4 s at least, at most 15 s, until no living Aquementas is picked by name (a leftover despawns at the cell's first update)"),
             w(0.7, "the pick lands a frame late"),
             lua("if UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'ts leftover=died' end "
                 "return 'ts leftover=none'" % AQ, "FALLBACK, named: a living leftover still there at 15 s dies by `.die` (recorded)"), w(1.5),
             NO_TARGET, w(0.5), mark("sc")]
    acts += list(GM_OFF) + [w(2)]
    acts += lread("bc", "return 'ts items=' .. trtcount(11169) .. '/' .. trtcount(11172) .. '/' .. trtcount(11173) .. '/' .. trtcount(11522)",
                  "the premises: the bag counts of 11169 / 11172 / 11173 / 11522 (benilla's 1.12 API has no GetItemCount)")
    acts += status_read("qs", Q_AQ, "the quest premise: 4005 is open on the server")
    acts += gps_probe("sg") + [mark("su")]
    chk = [E("ts items=1/10/1/0", "lua", after="bc", before="bce", mn=1, premise=True,
             quote="the premises: one Book of Aquor, ten claws, one third item and no totem in the bags; otherwise an earlier run's items are there and the card cannot be judged"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_AQ, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="4005 is open (added by the Setup); otherwise the card cannot be judged"),
           F("seen %d " % AQ_E, "wire", after="sc", before="su", premise=True,
             quote="no Aquementas comes into view after the wait for a leftover (an earlier run's unit is gone or dead by then); otherwise a summon is still there and the card "
                   "cannot be judged; a `.gps` reply is inside the window"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the quest and the items, one hop to the circle, the premises", acts, chk, control=True)

    # First: the Book, the summon, the faction, the switch, the yell, no totem with ten claws, Frost Shock and Aqua Jet.
    acts = [lua("trtAcc = nil trtDieN = 0 trtAoeN = 0 trtSwN = 0 return 'ts first armed'", "the fight counts start afresh"),
            mark("u"), lua("trtU = GetTime() trtU1 = trtU return trtuse(11169)", "One uses the Book of Aquor (UseContainerItem, a player's); u is the use, trtU1 the cooldown's start"),
            until("return GetTime() - trtU >= 5", every=0.5, mx=20, c="the summon comes 3 s after the use (the event 3708, rows on both modes)"),
            lua("TargetByName('%s', true) return 'ts pick'" % AQ, "Aquementas by name (a frame late)"), w(0.7),
            lua("if UnitName('target') ~= '%s' or UnitHealth('target') <= 0 then SendChatMessage('.cast 13978', 'SAY') return 'ts book=fallback' end return 'ts book=used'" % AQ,
                "FALLBACK, named: the use did not summon (no Aquementas in view at u+5.7), so the Book's own spell 13978 is cast by `.cast`; recorded (the AQ1 window then misses)"),
            until("if UnitName('target') ~= '%s' or UnitHealth('target') <= 0 then TargetByName('%s', true) return false end return true" % (AQ, AQ), every=0.5, mx=24, mk="s",
                  c="Aquementas is in view and selected: s, the first sighting by the client"),
            lua("trtS = GetTime() return 'ts s clock'", "the summon's clock"), w(0.5)]
    acts += npc_info("f1", "AQ2: at s+1 his faction")
    acts += aiinfo_read("ai", "the selected Aquementas")
    acts += [hold_until("trtS", 10, c="One stands and waits: the faction switches 10 s after the summon (about s+8)"),
             AQ_STEP[0], hold_until("trtS", 11.5, c="the step's AI notice is 1 s behind it (`Visibility.AIRelocationNotifyDelay`)")]
    acts += npc_info("f2", "AQ3: at s+12 his faction")
    acts += [wait_for("wire", "attack start by %d on " % AQ_E, 30, after="u", mark="c",
                      c="the attack start, counted from the use: a rows world's Aquementas (faction 14) attacks at the summon, before s, and a wait from s would miss it and "
                        "stop the timeline"),
             lua("trtC = GetTime() return 'ts c clock'", "the clock of the attack start (a poll late)"), w(1)]
    acts += [hold_until("trtC", 6.5, c="One stands to c+6.5 and reads the bags at about c+8 (the totem is never given for ten claws)"), w(1)]
    acts += lread("tc", "return 'ts totem=' .. trtcount(11522) .. ' ' .. trtsayat('5465', trtC, -2.5, 4) .. ' spk=' .. tostring(trtSpk['5465'])",
                  "AQ6: the totem's bag count with ten claws; AQ4: his yell 5465 within a few seconds of the attack start, with its speaker")
    acts += [hold_until("trtC", 19.5, c="One stands to c+19.5: the second Frost Shock is due at c+15 .. c+18"), mark("z1")]
    chk = [E("ts items=1/10/1/0", "lua", after="bc", before="bce", mn=1, premise=True, quote="the Setup's bag premise (see the Setup)"),
           E("seen %d " % AQ_E, "wire", after="u+2", within=4, mn=1,
             quote="AQ1: the Book of Aquor at the circle summons him (event 3708, 3 s, `es:58`, rows on both modes): wire `seen %d ` in u+2 .. u+6" % AQ_E),
           E("Faction: 35.", "chat", after="f1", before="f1e", mn=1,
             quote="AQ2: he stands at faction 35 after the summon (`ts:147-156`): `.npc info` at s+1 says \"Faction: 35.\""),
           E("Faction: 91.", "chat", after="f2", before="f2e", mn=1,
             quote="AQ3: after 10 s his faction is 91, so he attacks (`ts:179-188`): `.npc info` at s+12 says \"Faction: 91.\""),
           E("attack start by %d on " % AQ_E, "wire", after="s+10", within=6, mn=1,
             quote="AQ3: he attacks the lead in s+10 .. s+16 (`ts:179-188`): a wire `attack start by %d on `" % AQ_E),
           E("ts say5465=ok", "lua", after="tc", before="tce", mn=1,
             quote="AQ4: his aggro yell \"Who dares awaken Aquementas?\" (`ts:172-175`, broadcast text 5465, benilla, unverified) within 2.5 s before to 4 s after the attack start in the "
                   "monster-yell record"),
           E("ts totem=0", "lua", after="tc", before="tce", mn=1,
             quote="AQ6: with ten claws in the bags no totem is given (`ts:158-170`): the bag count of 11522 is 0 at about c+8"),
           E("Frost Shock", "combat", after="c", within=3, mn=1,
             quote="AQ7: Frost Shock 15089 on the victim 1 s into combat (`ts:203-208`): a combat-log \"Frost Shock\" in c+0 .. c+3"),
           E("Aqua Jet", "combat", after="c+4", within=3, mn=1,
             quote="AQ8: Aqua Jet 13586 on himself 5 s into combat (`ts:210-215`): a combat-log \"Aqua Jet\" in c+4 .. c+7"),
           E("Frost Shock", "combat", after="c+15", within=3, mn=1,
             quote="AQ7: and the second Frost Shock 15 s later (`ts:203-208`): in c+15 .. c+18")]
    s_first = Step("First", "One uses the Book of Aquor with ten claws: Aquementas is friendly at the summon, hostile at 10 s, yells, gives no totem, casts Frost Shock and Aqua Jet "
                            "(AQ1-AQ4, AQ6-AQ8)", acts, chk, timeout=240)

    # Kill.
    P_F35 = E("Faction: 35.", "chat", after="f1", before="f1e", mn=1, premise=True,
              quote="the summon's faction was 35 in the First step (AQ2); otherwise the step cannot be judged")
    acts = [A({"melee": True}, "One holds melee with the selected Aquementas as a player does: turned to him and within reach"),
            FACE, w(1, "the turn reaches the server before the first swing: the fight's first tick swung 18 ms after the hold's turn and the server refused it "
                       "(w2-20261115-154202 15:43:42.232, i3-20261115-154204 15:45:15.695: `swing refused: facing`)"),
            until("trtfg({'%s'}, 90, false) return (trtDie['%s'] or 0) >= 1" % (AQ, AQ), every=0.5, mx=400, mk="k",
                  c="One fights him down: the full name picked, the swing only within 9.9 yd and again after 4 s with no blow read, FALLBACK `.aoedamage` after 90 s (count recorded); "
                    "until the combat log's \"Aquementas dies.\""),
            A({"melee": False}, "One lets the melee go")]
    acts += lread("kr", "return 'ts kill aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDie['%s'] or 0)" % AQ,
                  "a record, not judged: the FALLBACK blows, the swings and the deaths of the fight")
    acts += [mark("z2")]
    chk = [P_F35, E("Aquementas dies.", "combat", after="s2", before="z2", mn=1,
                    quote="the first Aquementas dies by One's hand (AQ11: he despawns at death; the FALLBACK blow, if any, is counted in the record)")]
    s_kill = Step("Kill", "One fights Aquementas down", acts, chk, timeout=500)

    # Second (the Second and the Totem steps): eleven claws, the Book again, the totem.
    acts = [lua("trtDieN = 0 trtDie = {} trtAoeN = 0 trtSwN = 0 return 'ts second armed'",
                "the fight counts start afresh, the deaths by name too: the Kill step's \"Aquementas dies.\" left trtDie at 1 and the second fight's `until` "
                "ended at its first tick, with no blow of One's (w2-20261115-174900: `melee: off ... after 1.0 s` 17:55:32, z3 4 s after the totem read)"),
            say(".gm on", "FALLBACK, a GM verb: the eleventh claw"), w(1), SELF, w(0.5), say(".additem 11172 1", "FALLBACK: the eleventh claw (the totem is given at eleven)"), w(1), NO_TARGET, w(0.5)]
    acts += GM_OFF + [w(2)]
    acts += lread("bc2", "return 'ts items=' .. trtcount(11169) .. '/' .. trtcount(11172) .. '/' .. trtcount(11173) .. '/' .. trtcount(11522)", "the bag counts before the second summon")
    acts += [walk(FB_CIRCLE_XY[0], FB_CIRCLE_XY[1], "One walks back to the hop point, 5.7 yd from the circle: the Book's spell 13978 needs the circle's spell focus near, and "
                                                    "Aqua Jet's knockbacks in the first fight carry One away (i3-20261115-174903: four hits, One 21 yd off at -8154.4 -5065.0, "
                                                    "the second use `cast failed 13978 reason 0x5e`, requires spell focus)"), w(1),
             hold_until("trtU1", 303, c="One waits out the Book's cooldown as a player does: spell 13978's item cooldown is 300 s (item 11169, spellcooldown_1 300000); "
                                         "the runs that used it again at u+133 had no `start 13978 by player` after the second use and no summon "
                                         "(w2-20261115-154202 15:45:16, i3-20261115-154204 15:46:50)"),
             mark("u2"), lua("trtU = GetTime() return trtuse(11169)", "One uses the Book of Aquor again (UseContainerItem; the Book's cooldown, SHEET 7.3)"),
             # No `.cast` FALLBACK after the second use: a name pick takes the nearer namesake, the first one's corpse included, and `.cast 13978` cannot stand in
             # for the use anyway (w2-20261115-174900: the summon came, the pick read the corpse, `cast failed 13978 reason 0x3c`, not ready: the Book's cooldown is the
             # spell's; i3-20261115-174903: `reason 0x5e` like the use). AQ1 judges the summon.
             until("return GetTime() - trtU >= 14.5", every=0.5, mx=40,
                   c="One stands to u2+14.5: the second Aquementas switches to faction 91 about 13 s after the use (the summon at 3 s, the switch 10 s later)"),
             AQ_STEP[1], AQ_STEP[0],
             wait_for("wire", "attack start by %d on " % AQ_E, 40, after="u2", mark="c2"),
             lua("trtC = GetTime() return 'ts c2 clock'", "the clock of the second attack start (a poll late)"), w(1.0)]
    acts += lread("t2", "return 'ts totem=' .. trtcount(11522)", "AQ5: the totem's bag count with eleven claws, one second into the fight")
    acts += status_read("qc", Q_AQ, "AQ5: the quest as the server holds it with the totem (COMPLETE)")
    acts += [lua("TargetNearestEnemy() return 'ts pick2'",
                 "the nearest enemy selected before the turn (the first one's corpse is no enemy): with nothing selected the hold's turn faced nothing, and the "
                 "fight's first pick swung at once (w2-20261115-183926 18:45:59.981 `swing refused: facing`, the next blow 133 ms later)"), w(0.7),
             A({"melee": True}, "One holds melee with Aquementas"), FACE, w(1, "the turn reaches the server before the first swing"),
             until("trtfg(nil, 90, false) return (trtDie['%s'] or 0) >= 1" % AQ, every=0.5, mx=400,
                   c="One fights him down, the nearest enemy picked (the first one's corpse is a namesake a name pick may take; nothing else hostile stands by the circle), "
                     "FALLBACK `.aoedamage` after 90 s (count recorded); until the combat log's \"Aquementas dies.\""), A({"melee": False}, "One lets the melee go"), mark("z3")]
    chk = [P_F35,
           E("seen %d " % AQ_E, "wire", after="u2+2", within=4, mn=1,
             quote="AQ1: the Book again summons him (event 3708, rows on both modes): wire `seen %d ` in u2+2 .. u2+6" % AQ_E),
           E("ts totem=1", "lua", after="t2", before="t2e", mn=1,
             quote="AQ5: fighting a player with all the items he gives the Totem of Hakkar... 11522 (`ts:158-170`, `ts:192-201`): the bag count is 1 at about c2+1 (c2+0 .. c2+3)"),
           E("Quest ID: %d - [COMPLETE]" % Q_AQ, "chat", after="qc", before="qce", mn=1,
             quote="AQ5: and the server holds 4005 as COMPLETE (the totem is the quest's item)"),
           E("Aquementas dies.", "combat", after="u2", before="z3", mn=1,
             quote="the second Aquementas dies by One's hand (the FALLBACK blow, if any, is counted in the record)")]
    s_second = Step("Second", "One waits out the Book's 300 s cooldown and uses it again with eleven claws: Aquementas gives the totem and 4005 completes (AQ1, AQ5); "
                              "One kills him", acts, chk, timeout=800)

    steps = finish(setup, [s_first, s_kill, s_second])
    assert [s.name for s in steps[1:]] == list(S)
    add("ts-aquementas", "Aquementas",
        "Tanaris: Aquementas -- the Book of Aquor, friendly then hostile, the yell, no totem with ten claws, Frost Shock, Aqua Jet, the totem with eleven (W2, AQ1-AQ8)",
        steps, 540, SETUP_WHY + "; the quest 4005 and the items by GM (the accept is not the subject)", "n/a",
        "nothing hostile stands by the circle of Aquor; Aquementas is the subject",
        {}, [
            "Lead faction: One (Alliance): neutral content, 4005 for every race. Measures W2, AQ1-AQ8 (SHEET 5: Setup, First, Kill, Second, Totem; Aquementas 9453, the quest 4005); the "
            "Second and the Totem steps are one step here because the totem's window hangs on the second attack start. `[setup]`: `quests_rewarded = [4084]`, `quests_absent = [4005]`, "
            "then `.quest add 4005` and `.additem` 11169 / 11172 x10 / 11173 in the Setup. FALLBACKs: the hop, god mode, the quest and the items, the reads, the Book's own spell "
            "13978 by `.cast` if the first use does not summon (recorded), the eleventh claw, and `.aoedamage` after 90 s of a fight (count recorded). The switch to faction 91 alone starts no fight (it schedules no AI notice; the first runs w2-20261115-144750 and i3-20261115-145136 stood still and read \"Faction: 91.\" with no attack on either mode), so One takes a step by him after each switch (s+10, u2+14.5) as a player does. The Book's use, the stand, the steps, the fights are "
            "a player's. Item counts are a bag scan (benilla's 1.12 API has no GetItemCount). The attack start's mark c is the wire's own `attack start by 9453 on` line (a rows world "
            "attacks at once, at the summon and before s, so the wait counts from the use u and the line comes there too). No KNOWN FAILS: the rows of R1 (update 20261118090000) play the subject on i3 / w1, so every step is judged on both modes. "
            "The Setup waits up to 15 s for an earlier run's Aquementas to despawn (a summon in a cell no player stood in keeps his timer until one comes) and kills a living one by `.die` "
            "(recorded). One waits out the Book's 300 s cooldown between the two uses as a player does, and walks back to the hop point before the second (Aqua Jet knocks him away from the circle's spell focus). About 9 min. RERUN: he dies in the card and respawns by the event only; the Book's cooldown is the world's. Not covered: AQ9-AQ12 (E / U rows).",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Cuergo
def card_cuergo():
    S = step_marks(["Map", "Use", "Loot", "Turn-in"])
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TS, "the card's Lua helpers"), lua("return trtwatch()", "the record is armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1), SELF, w(0.5),
            say(".additem 9254 1", "FALLBACK, setup: the treasure map (the item that gives 2882)"), w(1), NO_TARGET, w(0.5),
            say(FB_LM, "FALLBACK, setup: the one hop, 6 yd north of the landmark on its sand (no game_tele names the place)"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += lab_proof()
    acts += lread("bc", "return 'ts items=' .. trtcount(9254) .. '/' .. trtcount(9275)", "the premises: the bag counts of the map 9254 and Cuergo's Key 9275")
    acts += gps_probe("sg") + [mark("su")]
    pirate_any = ["seen %d " % PIRATE_ES[1], "seen %d " % PIRATE_ES[2]]
    chk = [E("ts items=1/0", "lua", after="bc", before="bce", mn=1, premise=True,
             quote="the premises: the map is in the bags and the key is not; otherwise an earlier run's items are there and the card cannot be judged"),
           F("seen %d " % PIRATE_ES[0], "wire", any_=pirate_any, after="s0", before="sge", premise=True,
             quote="no pirate is seen before the use: nothing summoned them (the landmark is locked for 10 minutes after a use: an earlier run's pirates are the reason to wait); "
                   "a `.gps` reply is inside the window"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the map, one hop to the landmark, the premises", acts, chk, control=True)

    # Map: the map, the accept, the status.
    acts = [lua("return trtuse(9254)", "One uses the treasure map (UseContainerItem, a player's): the quest dialog of 2882 opens"), w(2),
            until("local r = trtaccept('%s') return r == 'accepted'" % esc(QT_CU), every=2, mx=6, c="the player presses Accept on 2882 \"Cuergo's Gold\""), w(1.5),
            lua("if trtq('%s') == 'ts q=absent' then SendChatMessage('.quest add %d', 'SAY') return 'ts accept=fallback' end return 'ts accept=played'" % (esc(QT_CU), Q_CU),
                "FALLBACK, named: the map's dialog did not give 2882 (no accept in the log), so `.quest add` does; recorded"), w(1.5)]
    acts += status_read("ms", Q_CU, "the quest premise of the use: 2882 is open on the server")
    acts += gps_probe("mg") + [mark("z1")]
    chk = [F("seen %d " % PIRATE_ES[0], "wire", any_=pirate_any, after="s1", before="mge",
             quote="no pirate is seen before the use; a `.gps` reply is inside the window"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_CU, "chat", after="ms", before="mse", mn=1, premise=True,
             quote="2882 is open (the map's accept): the landmark is usable only then (`go:1323-1395`); otherwise the use cannot be judged")]
    s_map = Step("Map", "One uses the treasure map and accepts 2882", acts, chk, timeout=120)

    # Use (the Use and the Fight steps): the five pirates, their attack, the kills.
    acts = [lua("trtDieN = 0 trtDie = {} trtAoeN = 0 trtSwN = 0 trtSay = {} trtCnt = {} return 'ts use armed'", "the fight and line counts start afresh"),
            walk(LM_AT[0] + 2.5, LM_AT[1], "One walks up to the landmark, 2.5 yd north of it: a goober is used within 5 yd only (the client's range of a type 10 "
                                           "object; the first runs clicked from the hop point 6 yd off and the client refused, w1-20261115-145123)"), w(1),
            mark("u"), A({"click": {"object_entry": 142189}}, "One right-clicks the inconspicuous landmark (a goober, `go:1555-1603`); u is the use"),
            lua("trtU = GetTime() return 'ts u clock'", "the use's clock"),
            until("return GetTime() - trtU >= 7", every=0.5, mx=30,
                  c="the click is the 5 s Opening cast (6478): the five pirates come and attack at its end, about u+5.3 (LM1, LM2; w1-20261115-155920: `start 6478 by "
                    "player` 16:00:26.81, `seen` and `attack start` 16:00:31.68; i1-20261115-160513: u 16:08:16, `seen` 16:08:21.34); the second use comes at u+7, "
                    "after the cast"),
            A({"use": {"object": LM_GUID}}, "LM6, recorded: a second use at u+7 while the landmark is in use, sent by the GM's hand (CMSG_GAMEOBJ_USE): a player's "
                                             "right-click on the in-use goober does nothing in the client and sends nothing (`click on 0xf110022b6d03860c -> NoAction`, "
                                             "w1-20261115-181006, i1-20261115-181727), and a click that does nothing ends the run; the server's answer, no sixth pirate, "
                                             "is in the wire log"), w(1),
            A({"melee": True}, "One holds melee with the pirates as a player does"),
            until("trtfg({'%s', '%s', '%s'}, 60, false) return trtDieN >= 5" % tuple(PIRATES), every=0.5, mx=360, mk="k",
                  c="One fights the five down: the full names picked, the swing only within 9.9 yd and again after 4 s with no blow read, FALLBACK `.aoedamage` after 60 s (count recorded); "
                    "until five \"X dies.\" lines"),
            A({"melee": False}, "One lets the melee go")]
    acts += lread("ur", "return 'ts use aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' deaths=' .. tostring(trtDieN or 0) .. ' ' .. trtyes('3931') .. ' ' .. trtyes('3932')",
                  "LM3 / LM9: a record, not judged: the FALLBACK blows, the swings, the deaths, the pirates' aggro lines 3931 / 3932")
    acts += [mark("z2")]
    chk = [E("seen %d " % PIRATE_ES[0], "wire", any_=pirate_any, after="u", within=9, mn=5, per_unit=True,
             quote="LM1: a use with 2882 incomplete summons five pirates, three fixed and two random (`ts:563-629`), at the end of the click's 5 s Opening cast (6478): five wire "
                   "`seen 7899 / 7901 / 7902` in u+0 .. u+9 (measured about u+5.3), the entries in the wire log (LM9)"),
           E("attack start by %d on " % PIRATE_ES[0], "wire", any_=["attack start by %d on " % PIRATE_ES[1], "attack start by %d on " % PIRATE_ES[2]], after="u", within=9, mn=5, per_caster=True,
             quote="LM2: each attacks the user at the summon (`ts:563-629`, `AttackStart`): five distinct wire `attack start by 789x/790x on ` in u+0 .. u+9 (measured about u+5.3)"),
           E(" dies.", "combat", after="u", before="z2", mn=5,
             quote="LM2: the five are killed by One's hand (the FALLBACK blow, if any, is counted in the record): five \"X dies.\" lines")]
    s_use = Step("Use", "One uses the landmark: five pirates appear, attack and are killed (LM1, LM2; LM3, LM6, LM9 recorded)", acts, chk, timeout=500)

    # Loot.
    acts = [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), w(0.5)]
    for k, nm in enumerate(PIRATES):
        acts += [lua("TargetByName('%s', true) return 'ts pick'" % esc(nm), "the corpse by name (a name pick takes a corpse too; a frame late)"), w(0.5),
                 A({"click": nm}, "One right-clicks the corpse of %s" % nm), w(2.5),
                 lua("return trtloot()", "the pending row confirmed (benilla's LootSlot)"), w(1.5), lua("CloseLoot() return 'closed'"), w(0.5)]
    acts += [lua(AUTO_LOOT % ("0", "off")), w(0.5)]
    acts += lread("lk", "return 'ts items=' .. trtcount(9254) .. '/' .. trtcount(9275) .. ' ' .. trtq('%s')" % esc(QT_CU),
                  "LM4: Cuergo's Key in the bags and the quest log's 2882; the map is gone (the server destroys a quest's starting item at the accept when the quest "
                  "does not require it, Player.cpp:15024-15042)")
    acts += status_read("ls", Q_CU, "LM4: the quest as the server holds it after the loot (COMPLETE)")
    acts += [mark("z3")]
    chk = [E(" dies.", "combat", after="s2", before="z2", mn=5, premise=True, quote="the pirates died in the Use step; otherwise there is nothing to loot and the step cannot be judged"),
           E("ts items=0/1", "lua", after="lk", before="lke", mn=1,
             quote="LM4: each pirate drops Cuergo's Key for the quest (`w0511`, rows on both modes): no map (taken at the accept) and one key in the bags after the loot of the "
                   "three fixed pirates' corpses: each of "
                   "7899 / 7901 / 7902 drops 9275 as a quest drop (-100, `w0511`), so the first corpse looted gives it and the next give none (the quest needs one); the SHEET loots "
                   "one corpse, the card loots the three names in turn, which reads the same"),
           E("Quest ID: %d - [COMPLETE]" % Q_CU, "chat", after="ls", before="lse", mn=1,
             quote="LM4: and the server holds 2882 as COMPLETE (the key is the quest's item), not rewarded")]
    s_loot = Step("Loot", "One loots the pirates' corpses: Cuergo's Key completes 2882 (LM4)", acts, chk, timeout=240)

    # Turn-in.
    acts = [lua("trtR = nil return 'ts turn-in'", "no earlier clock is left"),
            walk(LM_AT[0] + 2.5, LM_AT[1], "One walks back beside the landmark, 1.7 yd from the chest (-10118.8, -4052.89): the fight and the loot may have moved him, "
                                           "and the client uses a chest within its range only"), w(1),
            A({"click": {"object_entry": 142194}}, "One right-clicks the chest (Cuergo's Gold, `w0507r:12110`): its dialog is the quest's end"), w(1.5)]
    acts += lread("dt", "return trtdlg()", "a record, not judged: the dialog's quest title")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % esc(QT_CU), every=2, mx=12, mk="r",
                   c="the player works the dialog of 2882 to the reward and takes the first choice if there is one"), w(2)]
    acts += status_read("ts", Q_CU, "LM5: the quest as the server holds it after the turn-in (rewarded)")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_CU, "chat", after="ls", before="lse", mn=1, premise=True, quote="2882 was complete after the loot (LM4); otherwise the turn-in cannot be judged"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_CU, "chat", after="ts", before="tse", mn=1,
             quote="LM5: the chest takes the quest in (`w0507r:12110`, rows on both modes): the turn-in is taken and the server holds the quest as rewarded")]
    s_turn = Step("Turn-in", "One turns 2882 in at the chest: the server holds it as rewarded (LM5)", acts, chk, timeout=120)

    steps = finish(setup, [s_map, s_use, s_loot, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("ts-cuergo", "Cuergos-Gold",
        "Tanaris: Cuergo's Gold -- the landmark summons five pirates, their key, the chest (LM1-LM5; LM3, LM6, LM9 recorded)",
        steps, 150, SETUP_WHY + "; the map by GM (the item that gives 2882)", "n/a",
        "nothing hostile stands near the landmark (the nearest Surf Gliders stand 65 yd away); the pirates are the subject",
        {}, [
            "Lead faction: One (Alliance): neutral content, 2882 for every race. Measures LM1-LM5 (SHEET 5: Setup, Map, Use, Fight, Loot, Turn-in; the landmark 142189, the chest 142194, the "
            "pirates 7899 / 7901 / 7902); Use and Fight are one step here because the windows hang on the use mark u. `[setup]`: `quests_absent = [2882]`, then `.additem 9254` in the "
            "Setup. FALLBACKs: the hop, god mode, the map, the reads, `.quest add 2882` if the map's dialog does not give the quest (recorded), and `.aoedamage` after 60 s of the fight "
            "(count recorded). The map's use, the accept, the landmark's click, the fight, the loot and the turn-in are a player's. The lead lands 6 yd north of the landmark on its sand and walks to 2.5 yd north of it before the click (a goober's use range is 5 yd). LM6: "
            "a second use at u+7 is sent by the GM's hand and recorded (a player's right-click on the in-use goober does nothing in the client, NoAction, so it cannot be the probe). LM3 and LM9: the pirates' lines and the entries in the wire log are recorded, not judged. The "
            "loot clicks take the three fixed pirates' corpses in turn: the key is a quest drop of each, so the first corpse gives it and the others none (the SHEET loots one corpse). No KNOWN FAILS: the rows of R1 (update 20261118090000) play the subject on i3 / w1, so every step is judged on both modes. "
            "About 3 min. RERUN: the landmark is locked for 10 minutes after a use: run this card once per 10 "
            "minutes per world. Not covered: LM7, LM8, LM10, LM11 (E / U rows).",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Yeh'kinya
def card_yehkinya():
    S = step_marks(["Accept", "Walk", "Reward"])
    esc_yk = esc(YK)
    acts = setup_open(LEAD, "", ".go creature %d" % YK_G, "Yeh'kinya at her spawn (no game_tele names the place)", clear=False)
    acts += list(GM_OFF) + [w(2)]
    acts += pick_unit(YK)
    acts += lread("v0", "return trtunit('%s')" % esc_yk, "Yeh'kinya: alive, within 11 yd of the lead (3D), out of combat")
    acts += unit_gps("y0", YK_AT[0], YK_AT[1], 2, "the premise: she stands within 2 yd of her spawn")
    acts += npc_info("ni", "her flags before the accept")
    acts += aiinfo_read("ai", "the selected Yeh'kinya")
    acts += [lua("ClearTarget() return 'clear'", "the pick goes"), w(0.5),
             say(".gm on", "FALLBACK, setup: the hop to the giver"), w(1), say(".go creature %d" % IRON_G, "FALLBACK, setup: the one hop to Ironboot, the giver of 8181"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += gps_probe("sg") + [mark("su")]
    chk = [E("ts unit=ok near idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="Yeh'kinya is alive, within 11 yd of the lead and out of combat; otherwise an earlier run's scene is still running (she is back at once at its end) and the card cannot be judged"),
           E("ts y0 ok", "lua", after="y0", before="y0e", mn=1, premise=True, quote="she stands within 2 yd of her spawn (-6903.4, -4840.94); otherwise the card cannot be judged"),
           P_FLAG("npcFlags: 3.", "ni", "at rest she is a quest giver and vendor (npc flags 3, the template); otherwise cannot judge")]
    chk += aiinfo_checks("ai", ("npc_yehkinyaAI", ["AggressorAI", "CreatureEventAI"]), "Yeh'kinya", "AggressorAI from her template on a C++ world (ai_name ''), CreatureEventAI from the rows package")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to Yeh'kinya, her place and flags read and her AI class read (W2), then one hop to Ironboot", acts, chk, control=True)

    acts = [lua("trtAcc = nil return trtwatch()", "the record is armed afresh at the accept")]
    acts += near_click("Ironboot", IRON_G, "the player's click on Ironboot opens his quest dialog (the giver of 8181, `w0507r:8881`)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % esc(QT_YK), every=2, mx=10, mk="acc",
                   c="the player presses Accept on 8181 \"Confront Yeh'kinya\""), w(1)]
    acts += status_read("qa", Q_YK, "the quest as the server holds it after the accept (8181 has no objective: COMPLETE, not rewarded)")
    acts += [mark("z1")]
    chk = [E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_YK, "chat", after="qa", before="qae", mn=1,
             quote="8181 has no objective: the server holds it as COMPLETE, not rewarded, right after the accept (`w0507r:8881`; equal on both)")]
    s_acc = Step("Accept", "One accepts 8181 at Ironboot", acts, chk, timeout=120)

    acts = [walk(x, y, "the player's way round the port's gully, leg %d of %d: %s" % (i, len(YK_WAY) + 1, why)) for i, (x, y, why) in enumerate(YK_WAY, 1)]
    acts += [walk(YK_AT[0], YK_AT[1] + 4.0, "leg %d of %d: to a spot 4 yd west of Yeh'kinya, off her line to points 1 and 2 (point 1 lies 6 yd south of her, point 2 "
                                            "86 yd east)" % (len(YK_WAY) + 1, len(YK_WAY) + 1))]
    acts += [mark("z2")]
    s_walk = Step("Walk", "One walks round the port's gully to Yeh'kinya and stands 4 yd west of her", acts, [], timeout=150)

    # Reward (the Reward, Run, Point, Yell, Fly and End steps): every window hangs on r and p1.
    acts = [lua("trtR = nil trtP = nil trtGX = nil return trtwatch()", "the record is armed afresh at the reward")]
    acts += pick_unit(YK)
    acts += near_click(YK, YK_G, "the player's click on Yeh'kinya opens her dialog (8181 is complete and she is its ender)")
    acts += [until("local r = trtturnin('%s') if r == 'reward' then trtR = GetTime() end return r == 'reward'" % esc(QT_YK), every=2, mx=12, mk="r",
                   c="the player works the dialog of 8181 to the reward and takes the first choice if there is one; r is the reward"), w(0.3),
             walk(YK_AT[0], YK_AT[1] + 4.0, "back to the spot 4 yd west of her: the walk ends the client's follow of the click, so the lead does not trail her to points 1 and 2"),
             hold_until("trtR", 1)]
    acts += npc_info("f1", "YK2: at r+1 her npc flags")
    acts += [hold_until("trtR", 3.2)]
    acts += lread("ys", "return trtsayat('8181', trtR, -1, 3.2) .. ' spk=' .. tostring(trtSpk['8181'])",
                  "YK1: her line 8181 within r+0 .. r+3 in the monster-say record, with its speaker")
    acts += [lua("trtGX = nil trtP = nil return 'ts flight armed'", "no earlier read is left"),
             until("return trtgp('%s', %.2f, %.2f, 2)" % (esc_yk, YK_P1[0], YK_P1[1]), every=1, mx=6, mk="p1",
                   c="YK3: the lead reads her place by `.gps` every second until a reply is within 2 yd of point 1 (she runs there 2.5 s after the reward and stands 3 s), at most 6 s")]
    acts += lread("p1r", "return trtP and 'ts p1=ok d=' .. string.format('%.1f', trtDl or -1) or 'ts p1=none d=' .. string.format('%.1f', trtDl or -1)",
                  "YK3: the reply within 2 yd of point 1 (-6909.69, -4840.58), the last read distance")
    acts += [hold_until("trtP", 2, c="YK5: to p1+2 s"), mark("p1s"), A({"shot": "p1s"}, "YK5: Yeh'kinya at point 1 with the display 1336, flying, the weapons cleared (by eyes; no client call reads an NPC's display)"),
             hold_until("trtP", 5.3, c="YK6: to p1+5.3 s")]
    # p1 is the first `.gps` reply at point 1, not her arrival: the read loop starts at r+4, about 2 s after she is there, so the yell (3 s after her cast
    # at point 1) came 0.7 to 0.9 s after p1 (w1-20261115-160222, i2-20261115-154207: "ts say10457=off dt=0.9 / 0.7"). The yell's window counts from r.
    acts += lread("yy", "return trtsayat('10457', trtR, 4.5, 8.5) .. ' spk=' .. tostring(trtSpk['10457'])",
                  "YK6: her yell 10457 within r+4.5 .. r+8.5 in the monster-yell record, with its speaker")
    acts += [lua("trtP1 = trtP trtGX = nil trtGZ = nil trtZ = nil return 'ts fly armed'", "no earlier read is left; trtP1 keeps the clock of p1"),
             until("return trtgz('%s', 20)" % esc_yk, every=1, mx=12, mk="fl", c="YK7: the lead reads her place by `.gps` every second until z is above 20, at most 12 s (p1+5 .. p1+17)")]
    acts += lread("fz", "return trtP and trtZ and trtZ > 20 and 'ts fly z=ok ' .. string.format('%.1f', trtZ) or 'ts fly z=none ' .. string.format('%.1f', trtZ or -1)",
                  "YK7: her z above 20 on the flight to point 2")
    acts += [lua("trtGX = nil trtP = nil return 'ts back armed'", "no earlier read is left"), lua("trtP0 = nil return 'ts arm'", "no earlier clock is left"),
             until("if not trtP0 then trtP0 = GetTime() end return trtgp('%s', %.2f, %.2f, 2)" % (esc_yk, YK_AT[0], YK_AT[1]), every=1, mx=22, mk="e",
                   c="YK8: the lead reads her place every second until a reply is within 2 yd of her spawn again, at most 22 s: the end of the flight and her blink home; e is that moment"),
             lua("trtE = GetTime() return trtP and 'ts back=ok' or 'ts back=none d=' .. string.format('%.1f', trtDl or -1)",
                 "YK8: the clock of e; whether a reply within 2 yd of her spawn came (back) or the loop ran out (none, the last distance)")]
    acts += [hold_until("trtE", 1.8), mark("es"), A({"shot": "es"}, "YK11: Yeh'kinya after her respawn, her weapons (by eyes; recorded: a module defect)"), w(0.3)]
    acts += pick_unit(YK, mx=12)
    acts += unit_gps("eg", YK_AT[0], YK_AT[1], 2, "YK8: her place at e+2 against her spawn")
    acts += npc_info("f3", "YK9: at e+2 her npc flags")
    acts += [until("return GetTime() - trtE >= 5", every=0.5, mx=30), hold_until("(trtP1 or 0)", 25.5, c="the window of YK8 runs to p1+25"), mark("z3")]
    chk = [E("ts say8181=ok", "lua", after="ys", before="yse", mn=1,
             quote="YK1: at the reward of 8181 she says \"It is true. The wheels of doom ...\" (`ts:698-714`, benilla, unverified) in r+0 .. r+3: the monster-say record holds it"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="YK2: her npc flags go to 0 (`esc:466-527`): `.npc info` at r+1 says \"npcFlags: 0.\""),
           E("ts p1=ok", "lua", after="p1r", before="p1re", mn=1,
             quote="YK3: she runs to point 1, 2.5 s after the start (`esc:30`, `swp:44`): a `.gps` reply within 2 yd of (-6909.69, -4840.58) in r+2 .. r+8"),
           E("spell 24085", "wire", any_=["24085"], after="r+2", within=6, mn=1,
             quote="YK4: at point 1 she casts 24085 on herself (`ts:659-673`): a wire cast of 24085 in r+2 .. r+8 (a record if the client shows none, SHEET 7.4: the form of the line is the first run's)"),
           EYES("p1s", "YK5: display 1336, flying, the weapons cleared (`ts:659-673`); read by eyes at p1+2; D7"),
           E("ts say10457=ok", "lua", after="yy", before="yye", mn=1,
             quote="YK6: 3 s after her cast at point 1 she yells \"Blood and souls for Hakkar! HAHAHAH!\" (`ts:676-691`, broadcast text 10457) in r+4.5 .. r+8.5 in the "
                   "monster-yell record (she runs 2.5 s after the reward and casts on arrival, about r+3; measured r+5.9 and r+6.1)"),
           E("ts fly z=ok", "lua", after="fz", before="fze", mn=1,
             quote="YK7: she flies to point 2 (`swp:44`, (-6914.06, -4926.77, 28.71)): a `.gps` reply with z above 20 in p1+5 .. p1+18"),
           E("ts back=ok", "lua", after="p1+8", within=17, mn=1,
             quote="YK8: at the end of the flight she vanishes and is back at her spawn at once (`esc:245-305`, DisappearAndDie and Respawn): a `.gps` reply within 2 yd of "
                   "her spawn in p1+8 .. p1+25. The blink keeps her guid and leaves no `gone` / `seen` on the wire on either mode (i2-20261115-154207: the server's replies "
                   "put her at point 2 at 15:47:06.5 and at her spawn at 15:47:08.6, the wire has no line of 8579 after the flight's start)"),
           E("ts eg ok", "lua", after="eg", before="ege", mn=1,
             quote="YK8: and her place at e+2 is within 2 yd of her spawn (-6903.4, -4840.94)"),
           E("npcFlags: 3.", "chat", after="f3", before="f3e", mn=1,
             quote="YK9: her npc flags 3 are back (`esc:245-305`, the template): `.npc info` at e+2 says \"npcFlags: 3.\"; the rows set it back too, so this reads green on both"),
           EYES("es", "YK11: after the respawn her weapons (`cr:2289-2307`, `ts:649-657`); read by eyes at e+2: recorded, a module defect (item 2, D12)")]
    s_rew = Step("Reward", "One turns 8181 in: she says her line, runs to point 1, casts, yells, flies to point 2, vanishes and is back at her spawn with npc flags 3 (YK1-YK4, YK6-YK9; YK5, YK11 shots)",
                 acts, chk, timeout=300)

    steps = finish(setup, [s_acc, s_walk, s_rew])
    assert [s.name for s in steps[1:]] == list(S)
    add("ts-yehkinya", "Confront-Yehkinya",
        "Tanaris: Confront Yeh'kinya -- the reward starts her scene: the line, the run, the cast, the yell, the flight, the blink home (W2, YK1-YK4, YK6-YK9)",
        steps, 150, SETUP_WHY + "; the hop to Ironboot, the giver", "n/a",
        "nothing hostile stands by the port; the guards of the port are friendly to the Alliance and not near the route",
        {}, [
            "Lead faction: One (Alliance): neutral goblin content, 8181 for every race. Measures W2, YK1-YK4, YK6-YK9, YK5 and YK11 as shots (SHEET 5: Setup, Accept, Walk, Reward, Run, Point, "
            "Yell, Fly, End; Yeh'kinya 8579 at guid 23270, Ironboot 10460 at guid 23449, the quest 8181); the Reward, Run, Point, Yell, Fly and End steps are one step here because their "
            "windows hang on the reward mark r and the point mark p1. `[setup]`: `quests_rewarded = [4788]`, `quests_absent = [8181]`. FALLBACKs: the hops to her and to Ironboot, god mode, "
            "the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). The accept, the walk, the reward click and the standing are a player's; the walk from Ironboot goes round the port's gully in four legs (the straight line meets the gully's west wall, w1-20261115-144815); the lead stands 4 yd west of her, "
            "off her line to points 1 and 2, and walks back there right after the reward (the walk ends the follow that brought him into the click's range). Her place is read by `.gps` on her every second (the lead's `.gps` reads the selection, her); a read of her flight needs her selected, which "
            "the loop re-picks by name each tick. The wire form of her cast 24085 is the first run's to set (SHEET 7.4). No KNOWN FAILS: the rows of R1 (update 20261118090000) play the subject on i3 / w1, so every step is judged on both modes. "
            "The module defect YK11 (her weapons after the scene stay cleared, D12) is a shot at e+2, recorded, never expect-failed. About 2 min. RERUN: she is back at once after "
            "the scene; the card can run again at once. Not covered: YK10, YK12, YK13 (E / U rows).",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- Slickwick
def panel_step(lead, name, entry, pt, qtitle, opt, what, with_hop):
    k = "pn%d" % ([q[0] for q in PANELS].index(name) + 1)
    acts = [lua("trtAoeN = 0 return 'ts panel armed'", "the count of the step starts afresh")]
    if with_hop:
        acts += [say(".gm on", "FALLBACK: the hop to the next panel"), w(1), say(FB_PANEL[name], "FALLBACK: the hop, 4 yd north of panel %s (the rig has several levels; the floor is the server's)" % name), w(5),
                 say(".aoedamage 20000 30", "FALLBACK: the clear of the Workers and the Animated Oil within 30 yd of the panel (the count is recorded)"), w(1)]
        acts += GM_OFF + [w(2)]
    acts += [A({"click": {"object_entry": entry}}, "%s right-clicks panel %s (a gossip panel, `ts:89-100`)" % (lead, name)), w(1.5)]
    acts += lread(k + "g", "return trtgos()", "SW1: the gossip as the lead sees it: the number of options and the first text")
    acts += [mark(k + "s"), lua("SelectGossipOption(1) return 'ts select'", "the player selects the option"),
             A({"shot": k + "s"}, "SW9: the panel's custom animation (a shot at s+0, recorded)")]
    acts += [w(1.0)]
    acts += lread(k + "r", "return trtframe() .. ' ' .. trtobj('%s')" % esc(qtitle), "SW3: the gossip frame at s+1; SW2: the quest log's objectives for the quest (a record of the texts)")
    acts += [lua("CloseGossip() return 'ts closed'", "the player closes the dialog if it is still open (cleanup, not judged)"), w(0.5), mark(k + "z")]
    n = [p[0] for p in PANELS].index(name) + 1
    chk = [E("ts gos n=1", "lua", after=k + "g", before=k + "ge", mn=1,
            quote="SW1: the panel's gossip offers \"%s\" while the %d objective is open (`ts:89-100`, npc_text 2020225): one option in `GetGossipOptions()`" % (opt, qtitle_id(qtitle))),
           E(opt, "lua", after=k + "g", before=k + "ge", mn=1,
             quote="SW1: and its text is \"%s\" (benilla, unverified: the angle brackets may be stripped)" % opt),
           E("ts obj done=%d of" % n, "lua", after=k + "s", within=2.5, mn=1,
             quote="SW2: the option credits the panel's objective to the user (`ts:102-122`, `pl:16214-16284`): the quest log reads %d objective(s) done in s+0 .. s+2, on both modes (the rows' "
                   "QUEST_CREDIT, update 20261118330000)" % n),
           E("ts gframe=closed", "lua", after=k + "s", within=2.5, mn=1,
             quote="SW3: the gossip closes (`ts:102-122`): `GossipFrame:IsShown()` is false at s+1"),
           EYES(k + "s", "SW9: the panel's custom anim at s+0; a record (no client call reads it)")]
    return Step(name, "%s selects the option at panel %s: %s (SW1-SW3; SW9 a shot)" % (lead, name, what), acts, chk, timeout=180)


def qtitle_id(t):
    return {QT_SA: Q_SA, QT_SH: Q_SH}[t]


def card_slickwick():
    S = step_marks([p[0] for p in PANELS] + ["End"])
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TS, "the card's Lua helpers"), lua("return trtwatch()", "the record is armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1), SELF, w(0.5),
            say(".quest add %d" % Q_SA, "FALLBACK, setup: 41762 is in the log (the accept is not the subject)"), w(1), NO_TARGET, w(0.5),
            say(FB_PANEL["Alpha"], "FALLBACK, setup: the one hop, 4 yd north of panel Alpha (no game_tele names the place)"), w(5),
            say(".aoedamage 20000 30", "FALLBACK, setup: the clear of the Workers (hostile to the Alliance) and the Animated Oil within 30 yd (the count is recorded)"), w(1),
            lua("trtAoeN = 1 return 'ts setup aoe=' .. trtAoeN", "a record, not judged"), w(1)]
    acts += list(GM_OFF) + [w(2)]
    acts += lab_proof()
    acts += status_read("qs", Q_SA, "the quest premise: 41762 is open on the server")
    acts += [mark("su")]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_SA, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="41762 is open (added by the Setup); otherwise the card cannot be judged"), FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, 41762, one hop to panel Alpha, the clear", acts, chk, control=True)
    steps = []
    for i, (n, e, pt) in enumerate(PANELS):
        steps.append(panel_step(LEAD, n, e, pt, QT_SA, "Sabotage the pump station", "the option credits the objective and closes", i > 0))
    acts = status_read("es", Q_SA, "SW4: the quest as the server holds it after the four panels (COMPLETE)")
    acts += lread("eo", "return trtobj('%s')" % esc(QT_SA), "a record, not judged: the objectives' texts after the four panels")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_SA, "chat", after="es", before="ese", mn=1,
             quote="SW4: four panels credited: the quest is complete (the quest's four objectives), on both modes (the rows' QUEST_CREDIT, update 20261118330000)")]
    steps.append(Step("End", "41762 is complete after the four panels (SW4)", acts, chk, timeout=120))
    allsteps = finish(setup, steps)
    assert [s.name for s in allsteps[1:]] == [p[0] for p in PANELS] + ["End"]
    add("ts-slickwick", "Slickwick-Oil-Rig",
        "Tanaris: Slickwick Oil Rig -- the four control panels, the sabotage option, the credit, the quest completes (SW1-SW4; SW9 a shot)",
        allsteps, 200, SETUP_WHY + "; 41762 by GM (the accept is not the subject)", "clear",
        "the Workers (hostile to the Alliance) and the Animated Oil stand around each panel: a `.aoedamage` clears them at each hop (count recorded)",
        {}, [
            "Lead faction: One (Alliance): 41762 is Alliance only. Measures SW1-SW4 (SHEET 5: Setup, Alpha, Beta, Gamma, Delta, End; the panels 2020225-2020228, the quest 41762); SW9 is a "
            "shot at s+0, recorded. `[setup]`: `quests_absent = [41762]`, then `.quest add 41762` in the Setup. FALLBACKs: the hops, 4 yd north of each panel on the server's floor, god "
            "mode, `.quest add`, the clears (`.aoedamage`, count recorded), the reads. The clicks, the gossip select and the credit are a player's. The panels' options are read by "
            "`GetGossipOptions()` (two values per option); the objective by the quest log's leader boards (the count of done objectives). No KNOWN FAILS: the panels' credit by rows (update 20261118330000) closes D9, so every step is judged on both modes. Open, met by no step: D9b (core: the panel's option shows for the whole quest, not per panel; each panel is used once while its objective is open). "
            "About 4 min. RERUN: the panels never despawn and the credit is "
            "per player: a player who finished 41762 cannot rerun it; the card re-adds it. The two Slickwick cards may run back to back. Not covered: SW7, SW8 (E rows).",
        ])


def card_slickwick_horde():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TS, "the card's Lua helpers"), lua("return trtwatch()", "the record is armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1), SELF, w(0.5),
            say(".quest add %d" % Q_SH, "FALLBACK, setup: 41764 is in the log (the accept is not the subject)"), w(1), NO_TARGET, w(0.5),
            say(FB_PANEL["Alpha"], "FALLBACK, setup: the one hop, 4 yd north of panel Alpha (no game_tele names the place)"), w(5),
            say(".aoedamage 20000 30", "FALLBACK, setup: the clear of the Animated Oil within 30 yd (the Workers are friendly to the Horde; the count is recorded)"), w(1),
            lua("trtAoeN = 1 return 'ts setup aoe=' .. trtAoeN", "a record, not judged"), w(1)]
    acts += list(GM_OFF) + [w(2)]
    acts += lab_proof()
    acts += lread("bc", "return 'ts items41995=' .. trtcount(%d)" % REG, "the premise: the bag count of Kalke's Energy Regulator 41995")
    acts += status_read("qs", Q_SH, "the quest premise: 41764 is open on the server")
    acts += [mark("su")]
    chk = [E("ts items41995=0", "lua", after="bc", before="bce", mn=1, premise=True,
             quote="the regulator is not in the bags; otherwise an earlier run's item is there and the card cannot be judged"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_SH, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="41764 is open (added by the Setup); otherwise the card cannot be judged"), FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, 41764, one hop to panel Alpha, the clear, no regulator", acts, chk, control=True)

    # No-item.
    acts = [A({"click": {"object_entry": PANELS[0][1]}}, "Orko right-clicks panel Alpha without the regulator"), w(1.5)]
    acts += lread("g", "return trtgos()", "SW5: the gossip as the lead sees it: the number of options and the first text")
    acts += [lua("CloseGossip() return 'ts closed'", "the player closes the dialog"), w(0.5), mark("z1")]
    chk = [E("ts gos n=0", "lua", after="g", before="ge", mn=1,
             quote="SW5: without Kalke's Energy Regulator the 41764 option is not offered (`ts:89-100`): zero options in `GetGossipOptions()`; the same on both modes")]
    s_no = Step("No-item", "Orko clicks panel Alpha without the regulator: no option is offered (SW5)", acts, chk, timeout=120)

    # Toolbox.
    acts = [say(".gm on", "FALLBACK: the hop to Kalke's Toolbox"), w(1), say(FB_TOOLBOX, "FALLBACK: the hop to Kalke's Toolbox, about 360 yd south-south-east of panel Alpha (the pumps' own way is a walk "
                                                                                        "through the oil field)"), w(5)]
    acts += GM_OFF + [w(2)]
    acts += [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), w(0.5),
             A({"click": {"object_entry": 2020254}}, "Orko right-clicks Kalke's Toolbox (a chest, loot 2020254 = 41995 at 100 %)"), w(2.5),
             lua("return trtloot()", "the pending row confirmed (benilla's LootSlot)"), w(1.5), lua("CloseLoot() return 'closed'"), w(0.5), lua(AUTO_LOOT % ("0", "off")), w(0.5)]
    acts += lread("t1", "return 'ts items41995=' .. trtcount(%d)" % REG, "the bag count of the regulator after the loot")
    acts += [lua("if trtcount(%d) == 0 then TargetUnit('player') SendChatMessage('.additem %d 1', 'SAY') return 'ts regulator=fallback' end return 'ts regulator=looted'" % (REG, REG),
                 "FALLBACK, named: the chest gave no regulator (locked, or the loot refused), so `.additem` does; recorded"), w(2)]
    acts += lread("t2", "return 'ts items41995=' .. trtcount(%d)" % REG, "the bag count of the regulator after the fallback")
    acts += [mark("z2")]
    chk = [E("ts items41995=1", "lua", after="t2", before="t2e", mn=1,
             quote="the regulator is in the bags (the toolbox's loot, `w0619:723`, or the FALLBACK, recorded): one 41995")]
    s_tool = Step("Toolbox", "Orko takes Kalke's Energy Regulator from the toolbox", acts, chk, timeout=240)

    steps = [s_no, s_tool]
    for i, (n, e, pt) in enumerate(PANELS):
        steps.append(panel_step(ORKO, n, e, pt, QT_SH, "Deactivate the buzzing control panel", "the option credits the 41764 objective and closes", True))
    acts = status_read("es", Q_SH, "SW4: the quest as the server holds it after the four panels (COMPLETE)")
    acts += lread("eo", "return trtobj('%s') .. ' ' .. 'ts items41995=' .. trtcount(%d)" % (esc(QT_SH), REG), "SW8: a record, not judged: the objectives' texts and the regulator's count (it is not taken)")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_SH, "chat", after="es", before="ese", mn=1,
             quote="SW4: four panels credited: 41764 is complete, on both modes (the rows' QUEST_CREDIT, update 20261118330000)")]
    steps.append(Step("End", "41764 is complete after the four panels, the regulator is still held (SW4; SW8 recorded)", acts, chk, timeout=120))
    allsteps = finish(setup, steps)
    names = [s.name for s in allsteps[1:]]
    assert names == ["No-item", "Toolbox", "Alpha", "Beta", "Gamma", "Delta", "End"], names
    add("ts-slickwick-horde", "Slickwick-Oil-Rig",
        "Tanaris: Slickwick Oil Rig -- the Horde side: no option without the regulator, the toolbox, the four panels, 41764 completes (SW4, SW5, SW6)",
        allsteps, 260, SETUP_WHY + "; 41764 by GM (the accept is not the subject)", "clear",
        "the Animated Oil stands around each panel (hostile to the Horde): a `.aoedamage` clears it at each hop; the Workers are friendly to the Horde (count recorded)",
        {}, [
            "Lead faction: Orko alone (Horde): 41764 is Horde only, Kalke and the Workers are Horde friendly (DECISIONS 8). `party = [\"Orko\"]`, `group = false`. Measures SW4, SW5, SW6 "
            "(SHEET 5: Setup, No-item, Toolbox, Alpha..Delta, End; the panels 2020225-2020228, the toolbox 2020254, the quest 41764, the regulator 41995). `[setup]`: `quests_absent = [41764]`, "
            "then `.quest add 41764` in the Setup. FALLBACKs: the hops, god mode, `.quest add`, the clears (`.aoedamage`, count recorded), `.additem 41995` if the toolbox gives none "
            "(recorded), the reads. The clicks, the loot and the gossip select are a player's. No KNOWN FAILS: the panels' credit by rows (update 20261118330000) closes D9, so every step is judged on both modes. Open, met by no step: D9b (core: "
            "the panel's option shows for the whole quest, not per panel; each panel is used once while its objective is open). About 5 min. RERUN: the panels never despawn and the credit is per "
            "player: the card re-adds 41764; the regulator is kept by the card (taken from the bags with the quest's end, SHEET 7.8). The two Slickwick cards may run back to back. "
            "Not covered: SW7, SW8 (E rows; SW8 recorded).",
        ], party=[ORKO])


# ---------------------------------------------------------------------------------------------------------------------------------------- output
ROWS_UPDATES = ["rows:20261118090000", "rows:20261118330000"]
ROWS_UPDATES_BY_CARD = {k: ["rows:20261118470000"] for k in ("ts-tooga", "ts-tooga-lost")}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Tanaris/ts_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Tanaris/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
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
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-tanaris"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "ts"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Tanaris"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-tanaris/",')
    L.append("]")
    L.append('dungeon = "Tanaris"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-tanaris/", "trt:crates/trt/"] + ROWS_UPDATES + ROWS_UPDATES_BY_CARD.get(c.cid, []):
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


SETUP_Q = {
    "ts-tooga": ([], [Q_TOOGA]),
    "ts-tooga-lost": ([], [Q_TOOGA]),
    "ts-aquementas": ([4084], [Q_AQ]),
    "ts-cuergo": ([], [Q_CU]),
    "ts-yehkinya": ([4788], [Q_YK]),
    "ts-slickwick": ([], [Q_SA]),
    "ts-slickwick-horde": ([], [Q_SH]),
}


def add(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, party))


def main():
    card_tooga_lost()
    card_tooga()
    card_aquementas()
    card_cuergo()
    card_yehkinya()
    card_slickwick()
    card_slickwick_horde()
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
