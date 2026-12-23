import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Mirage-Raceway/mr_cards.py"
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


def until(code, every=1, mx=10, mk=None, c=None):
    d = {"until": code, "every": every, "max": mx}
    if mk:
        d["mark"] = mk
    return A(d, c)


def esc(name):
    """A unit name inside a Lua '...' literal (the slot renamer turns whole-word One / Two / Three into the slot's name)."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=0.5, mx=16):
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n), every=every, mx=mx)


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, premise=False, when=None, when_log=None, per_unit=False):
    d = {"expect": text}
    if any_:
        d["any"] = any_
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
    if per_unit:
        d["per_unit"] = True
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", before=None, any_=None):
    d = {"forbid": text}
    if any_:
        d["any"] = any_
    d["log"] = log
    if after:
        d["after"] = after
    if within is not None:
        d["within"] = within
    if before:
        d["before"] = before
    d["quote"] = qt("F", quote)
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
        self.name, self.text, self.actions = name, text, actions
        self.checks = checks or []
        self.control, self.timeout, self.ferr = control, timeout, ferr


# ==== the floor under the literal teleport points
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "mr_floor.tsv"), "test-cases/Mirage-Raceway/mr_cards.py", check=CHECK_ONLY)

# ==== Mirage Raceway: places, guids, quests, the race tables (miraclerace_* of the base dump)
DAISY, DAISY_GUID = "Daisy", 2574946
DOLORES, DOLORES_GUID = "Dolores", 2555593
JIZZLE, JIZZLE_GUID = "Jizzle Grikbot", 2555590
Q_GT, Q_GR, Q_NT, Q_NR, Q_RAT = 50310, 50311, 50312, 50313, 50316
T_GT, T_GR, T_RAT = "Goblin Engineering At Its Finest", "Mirage Raceway: Goblin", "Race Against Time"
CAR_GOBLIN, CAR_GNOME, ROOT = 50062, 50061, 20548

FB_JIZ = FLOOR.go(1, -6215.0, -3952.0, -58.3, "3 yd from Jizzle Grikbot (50310 / 50311)")
FB_DOL = FLOOR.go(1, -6250.0, -4010.0, -58.7, "beside Dolores, 2 yd from the test line's start")
FB_DAI = FLOOR.go(1, -6204.0, -3905.0, -60.3, "3 yd from Daisy, beside the loop's start")
FB_FAR = FLOOR.go(1, -5800.0, -3600.0, -60.0, "about 500 yd from the loop's start, on map 1 (the far racer)")
# One's walk from Jizzle to Dolores: the straight line runs into the Goblinhut.wmo between them (x -6239..-6213, y -3950..-3973;
# the walk stalled 18.5 yd in, at -6227.6 -3965.5) and the Gnomebleachers.m2 (x -6250..-6203, y -3989..-3992) stands across the
# way south. The legs go north of the hut, west of the bleachers and in to Dolores: the first leg leaves the hop's spot (2.2 yd from
# the nearest vmap surface) and keeps 3.9 yd past its first 2 yd, the others 5 yd or more (a tools/vmapfloor grid at 1 yd over
# x -6270..-6181, y -3935..-4020).
JIZ_TO_DOL = [((-6211.0, -3940.0), "One walks north-east of Jizzle, clear of the torch and the hut (12 yd)"),
              ((-6262.0, -3940.0), "One walks west, north of the hut (51 yd)"),
              ((-6262.0, -4006.0), "One walks south, west of the bleachers (66 yd)"),
              ((-6250.0, -4010.0), "One walks in to Dolores (13 yd)")]

# miraclerace_checkpoint: (id, x, y), race 1 = the loop (19 points, id 1 the start, id 19 the finish), race 2 = the straight line (9)
R1 = [(-6206.02, -3901.59), (-6349.51, -3901.63), (-6423.49, -3959.21), (-6431.67, -4072.98), (-6399.11, -4167.99), (-6304.85, -4215.72),
      (-6202.22, -4193.91), (-6065.1, -4190.8), (-5896.48, -4199.06), (-5754.72, -4184.97), (-5656.34, -4105.89), (-5649.65, -3994.44),
      (-5663.82, -3871.84), (-5735.98, -3791.8), (-5848.82, -3783.54), (-5956.71, -3834.48), (-6076.11, -3887.01), (-6143.04, -3901.29),
      (-6192.59, -3901.66)]
R2 = [(-6252.26, -4011.71), (-6210.75, -4013.92), (-6159.15, -4014.44), (-6086.55, -4014.02), (-6022.28, -4015.71), (-5949.27, -4018.5),
      (-5895.45, -4018.76), (-5833.77, -4017.99), (-5786.09, -4017.94)]
# miraclerace_gameobject (speed-ups: x, y, chance)
SU1 = [(-6138.99, -3902.99, 71), (-6033.26, -3867.92, 39), (-5986.01, -3846.16, 62), (-5800.41, -3782.72, 93), (-5716.76, -3800.1, 90),
       (-5647.85, -4058.74, 71), (-5651.06, -3945.75, 76), (-5712.37, -4170.39, 67), (-5819.0, -4196.16, 94), (-5980.63, -4199.89, 82),
       (-6181.22, -4191.54, 27), (-6295.57, -4214.81, 58), (-6433.23, -4051.22, 20), (-6415.71, -3941.8, 98), (-6292.88, -3899.84, 57)]
SU2 = [(-6177.14, -4014.28, 70), (-6069.95, -4014.93, 81), (-5998.69, -4016.71, 96), (-5940.98, -4018.31, 46), (-5903.8, -4018.31, 20),
       (-5832.07, -4018.69, 45)]
CAR_SPEED = 17.5  # yd/s, the car's mounted speed (SHEET 1.8 E8)
ROOT_S, CAR_S, LIMIT_S = 3, 120, 110


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0 if l2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def line_dist(p, pts):
    return min(seg_dist(p, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def split_legs(pts, mx=140.0):
    """Every leg at most `mx` yd (a walk_to is one straight line)."""
    out = [pts[0]]
    for q in pts[1:]:
        p = out[-1]
        n = int(math.ceil(dist(p, q) / mx))
        for i in range(1, n):
            out.append((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n))
        out.append(q)
    return out


def length(pts):
    return sum(dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


# ---- the test race's line: through every crystal point 2-9 and every speed-up (in the order of x), crystal points exact
def test_line():
    stops = [(p[0], p[1], "c%d" % (i + 2)) for i, p in enumerate(R2[1:])] + [(x, y, "u%d" % c) for (x, y, c) in SU2]
    stops.sort(key=lambda s: s[0])
    return [(s[0], s[1]) for s in stops], [s[2] for s in stops]


# ---- the real lap's cut line: each crystal point 2-19 moved toward the loop's inside by CUT yd (inside the 15 yd), with a detour to every
# speed-up of 90 % or more that lies within 25 yd of the cut line
CUT = 13.0
MAX_DETOUR = 12.0
CEN = (sum(p[0] for p in R1) / len(R1), sum(p[1] for p in R1) / len(R1))


def cut_point(p):
    d = dist(p, CEN)
    return (p[0] + (CEN[0] - p[0]) / d * CUT, p[1] + (CEN[1] - p[1]) / d * CUT)


def lap_line():
    base = [cut_point(p) for p in R1[1:]]
    names = ["c%d" % (i + 2) for i in range(len(base))]
    pts = list(base)
    nm = list(names)
    # speed-ups of 90 % or more within 25 yd of the cut line, inserted after the nearest cut-line vertex
    for (x, y, c) in SU1:
        if c < 90:
            continue
        if line_dist((x, y), base) > 25:
            continue
        k = min(range(len(base)), key=lambda i: dist((x, y), base[i]))
        j = nm.index(names[k]) + 1
        trial = pts[:j] + [(x, y)] + pts[j:]
        if length(trial) - length(pts) > MAX_DETOUR:  # a detour that costs more than the buff gives (30 % of 5 s = 26 yd) is not driven
            continue
        pts, nm = trial, nm[:j] + ["u%d" % c] + nm[j:]
    return pts, nm


TL_PTS, TL_NAMES = test_line()
LL_PTS, LL_NAMES = lap_line()
for i, p in enumerate(R2[1:]):  # the test line passes every crystal at 0 yd
    assert line_dist(p, TL_PTS) < 1.0
for i, p in enumerate(R1[1:]):  # the cut line stays inside the 15 yd of every crystal (its own vertex is CUT yd off)
    assert line_dist(p, LL_PTS) <= CUT + 0.5, (i, line_dist(p, LL_PTS))
LL_LEN = length([R1[0]] + LL_PTS)
# the creation of a speed-up the lap detours to (its wire line carries the row's place to one decimal)
LL_SU_SEEN = ["go+ 1000051 state 1 at %.1f %.1f " % (x, y) for (x, y, c) in SU1 if "u%d" % c in LL_NAMES]
assert LL_SU_SEEN
LL_SEC = LL_LEN / CAR_SPEED
LL_FITS = (ROOT_S + LL_SEC) < (LIMIT_S - 15)  # the 50316 limit minus the accept-to-start slack (the join, the tick, the root)
print("test line: %d stops, %.0f yd; real lap: cut line %.0f yd = %.0f s at %.1f yd/s (+%d s root); 50316 %s" %
      (len(TL_PTS), length([R2[0]] + TL_PTS), LL_LEN, LL_SEC, CAR_SPEED, ROOT_S, "fits" if LL_FITS else "recorded, not judged"),
      file=sys.stderr)
LL_SU = [n for n in LL_NAMES if n.startswith("u")]
for st, pts in ((R2[0], TL_PTS), (R1[0], LL_PTS)):  # every walk_to of a drive stays under the walk's 150 yd cap
    assert max(dist(a, b) for a, b in zip(split_legs([st] + pts)[:-1], split_legs([st] + pts)[1:])) <= 140.0 + 1e-6

# ==== Lua
LUA_MR = (
    "trtMsg = {} trtVia = {} trtDie = {} trtS = nil trtB = 0 trtDb = 0 trtAi = nil "
    "function trtnb() local n = 0 while true do local b = GetPlayerBuff(n, 'HELPFUL') if not b or b < 0 then break end n = n + 1 end return n end "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_SYSTEM', 'UI_INFO_MESSAGE', 'UI_ERROR_MESSAGE', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'UNIT_AURA', 'PLAYER_AURAS_CHANGED' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "if string.find(tostring(arg1), 'AIName: ', 1, true) then trtAi = GetTime() end "
    # the countdown words come as the module's area trigger message (UI_INFO_MESSAGE) or as the rows' notification (SMSG_NOTIFICATION, which
    # the client shows as UI_ERROR_MESSAGE: C2's form, w1-20261122-013747); the error arm takes only the exact word, so no other red toast counts
    "elseif event == 'UI_INFO_MESSAGE' or event == 'UI_ERROR_MESSAGE' then local m = tostring(arg1) local v = (event == 'UI_INFO_MESSAGE') and 'info' or 'error' "
    "for k, p in pairs({ THREE = 'THREE', TWO = 'TWO', ONE = 'ONE', BEGUN = 'THE RACE HAS BEGUN' }) do "
    "if m == p or (v == 'info' and string.find(m, p, 1, true)) then trtMsg[k] = (trtMsg[k] or 0) + 1 trtVia[v] = (trtVia[v] or 0) + 1 "
    "if k == 'THREE' and not trtS then trtS = GetTime() end end end "
    "elseif event == 'UNIT_AURA' or event == 'PLAYER_AURAS_CHANGED' then if (event == 'PLAYER_AURAS_CHANGED' or arg1 == 'player') and not trtS and trtnb() > trtB then trtS = GetTime() end "
    "else local _, _, nm = string.find(tostring(arg1), '^(.+) dies%.') if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 end end "
    "end) end return 'mr watch' end "
    # the race's own clock: armed before the join (the car's buff count at the arm is the base), stamped at the start by the first of
    # PLAYER_AURAS_CHANGED with one buff more, StartRace's THREE (a UI info message, sent in the car's tick) and the poll of trtst() in the
    # start's `until`. UNIT_AURA alone never stamped on i2 although the car's aura came: benilla rebuilds the buff cache GetPlayerBuff reads
    # on its own notice, the one that fires PLAYER_AURAS_CHANGED
    "function trtarm() trtS = nil trtB = trtnb() trtMsg = {} trtVia = {} return 'mr armed buffs=' .. trtB end "
    "function trtst() if not trtS and trtnb() > trtB then trtS = GetTime() end return trtS ~= nil end "
    "function trtmsg() return 'mr msg TWO=' .. (trtMsg.TWO or 0) .. ' ONE=' .. (trtMsg.ONE or 0) .. ' BEGUN=' .. (trtMsg.BEGUN or 0) .. ' info=' .. (trtVia.info or 0) .. ' error=' .. (trtVia.error or 0) .. ' THREE=' .. (trtMsg.THREE or 0) .. ' end' end "
    "function trtdies(n) return 'mr dies ' .. n .. '=' .. (trtDie[n] or 0) .. ' end' end "
    # a sheep's touch in the drive: a "Sheep dies." line heard since the arm at the drive's start
    "function trth1arm() trtDb = trtDie['Sheep'] or 0 return 'mr h1 armed' end "
    "function trth1() return 'mr h1 ' .. (((trtDie['Sheep'] or 0) > (trtDb or 0)) and 'touched' or 'none') end "
    # the car's buff cancelled as a player does: the helpful buff with the longest time left (the car's 120 s)
    "function trtcancel() local best, bt, n = nil, 0, 0 while true do local b = GetPlayerBuff(n, 'HELPFUL') if not b or b < 0 then break end "
    "local t = GetPlayerBuffTimeLeft(b) or 0 if t > bt then best = b bt = t end n = n + 1 end "
    "if best then CancelPlayerBuff(best) return 'mr cancel left=' .. string.format('%.0f', bt) end return 'mr cancel none' end "
    # a unit as One sees it: selected by name, alive, within 11 yd
    "function trtunit(n) if UnitName('target') ~= n then return 'mr unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'mr unit=dead' end return 'mr unit=ok ' .. (CheckInteractDistance('target', 2) and 'near' or 'far') end "
    # an open gossip frame: the options and the page text
    "function trtgossip(tag) if not (GossipFrame and GossipFrame:IsVisible()) then return 'mr ' .. tag .. ' closed' end "
    "local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
    "local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "local a = { GetGossipAvailableQuests() } "
    "return 'mr ' .. tag .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' quests=' .. (table.getn(a) / 2) .. ' text=' .. string.sub(t, 1, 160) end "
    # the gossip option whose text holds `s`
    "function trtchoose(s) if not (GossipFrame and GossipFrame:IsVisible()) then return 'mr choose=closed' end local o = { GetGossipOptions() } "
    "local i, k = 1, 1 while i <= table.getn(o) do if string.find(tostring(o[i]), s, 1, true) then SelectGossipOption(k) return 'mr choose=sent' end "
    "i = i + 2 k = k + 1 end return 'mr choose=none' end "
    # the quest dialog: accept / turn in by the quest's title (the greeting's list, the gossip's lists, the detail and reward panels)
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
    # a quest on offer by its title, in any of the dialogs
    "function trtoffer(t) local s = 'no' if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() and string.find(tostring(GetTitleText()), t, 1, true) then s = 'yes' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumAvailableQuests() do "
    "if string.find(tostring(GetAvailableTitle(i)), t, 1, true) then s = 'yes' end end end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then s = 'yes' end end end return 'mr offer=' .. s end "
    # the quest list of the open gossip page holds the title
    "function trtlisted(t) local a = { GetGossipAvailableQuests() } local s = 'no' for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then s = 'yes' end end return 'mr listed=' .. s end "
    # the bag scan and the delete of an item
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtdel(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then PickupContainerItem(b, s) DeleteCursorItem() n = n + 1 end end end return 'mr del ' .. id .. '=' .. n end "
    "return 'mr helpers'")

SELF = lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.quest status`, `.list auras` and `.gps` read the selection)")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end puts one there (a plain wait, not a wait_for)."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself"), say(".gps", GPS), w(2), mark(mk + "e")]


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def hold_until(var, secs, every=0.25, mx_extra=40, mk=None, c=None):
    """Hold until `secs` seconds after the clock stamp `var` (never reached while it is nil: the maximum ends the hold)."""
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def list_auras(mk, who="One"):
    return [SELF, w(0.5), mark(mk), say(".list auras", "FALLBACK, a GM read: %s's auras as the server holds them" % who), w(2), mark(mk + "e")]


def status_read(tag, qid, what):
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def status_check(tag, qid, state, who, premise=False):
    return E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=premise,
             quote="%s is %s on the server (`.quest status`)" % (who, state.lower()))


def click(guid, c=None):
    return A({"click": guid}, c)


def dialog(tag, name, guid):
    """The click on a giver or manager: its gossip page recorded under `g_<tag>` (options, quest list count, the text's start)."""
    return pick_unit(name) + [click(guid, "the click on %s opens its page" % name), w(1)] + \
        lread("g_" + tag, "return trtgossip('%s')" % tag, "a record: the page's options, quest list and text start (benilla's, unverified)", wait=0.5)


def page_check(tag, opts, text, what):
    """The page's option count and a text substring, judged (the page is one of SHEET Q1 / Q3 / Q7 / Q8)."""
    return [E("mr %s options=%d " % (tag, opts), "lua", after="g_" + tag, before="g_" + tag + "e", mn=1, quote="%s: %d option(s) on the page" % (what, opts)),
            E(text, "lua", after="g_" + tag, before="g_" + tag + "e", mn=1, quote="%s: the page text holds \"%s\" (a tolerant substring)" % (what, text))]


def accept_act(title, mk, what):
    return until("local r = trtaccept('%s') return r == 'accepted'" % title, every=1, mx=10, mk=mk, c="the lead presses Accept on %s" % what)


def turnin_acts(title, what, mk="tin"):
    return [until("local r = trtturnin('%s') return r == 'reward'" % title, every=1, mx=15, mk=mk, c="the lead completes and takes the reward of %s" % what), w(2)]


def choose(sub, mk, what):
    """The gossip option by its text: the mark is the click."""
    return [mark(mk), lua("return trtchoose('%s')" % sub.replace("'", "\\'"), "the lead chooses the option \"%s\" (%s)" % (sub, what)), w(0.5)]


def here(tag, x, y, near, why):
    """The player's own place by `.gps` against (x, y): `mr <tag> ok d=` within `near` yd, else `mr <tag> off d=`."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the GM `.gps` reads the selection"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the player's place"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not trtGX then return 'mr %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if d <= %d then return 'mr %s ok d=' .. string.format('%%.1f', d) end return 'mr %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text, premise=False):
    return E("mr %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=premise, quote=text)


def at_texts(x, y):
    """The wire's ` at X Y` of a create at (x, y): one decimal from float32, so both neighbours of each coordinate."""
    def c(v):
        return sorted({"%.1f" % (math.floor(v * 10) / 10), "%.1f" % (math.ceil(v * 10) / 10)})
    return [" at %s %s" % (a, b) for a in c(x) for b in c(y)]


def drive(start, pts, names, fl_back=1):
    """A walk by straight legs (a walk_to is one line), with no stop between them: the mark `fl` before the last `fl_back` legs (a crystal's
    15 yd are reached before the walk arrives, so the end's lines may come before the arrival; on the real lap the second ask of the
    leg before the last may already bring One inside the last crystal's 15 yd, so the lap sets it two legs early: a yell 35 ms before
    a mark at the last leg was missed, w2-20261122-080750; the test line keeps one, its last two legs hold the speed-up u45). Every leg is asked twice: a sheep's
    explosion on One stalls the walk (`blocked at`), and the second ask drives the rest of the leg from where he stands; after an
    arrival it is `walked 0.0 yd, reached` at once. Without it every later leg is measured from the stall and runs over the 150 yd cap.
    A leg longer than 140 yd from `start` or the point before it is cut into equal parts first: the walk refuses a walk_to over
    150 yd ("over the 150 yd cap, not walked"), and every later leg is then measured from where One stopped."""
    legs, lnames, prev = [], [], start
    for p, n in zip(pts, names):
        parts = split_legs([prev, p])[1:]
        for i, q in enumerate(parts):
            legs.append(q)
            lnames.append(n if i == len(parts) - 1 else "%s (part %d of %d)" % (n, i + 1, len(parts)))
        prev = p
    out = []
    for k, (p, n) in enumerate(zip(legs, lnames)):
        if k == max(0, len(legs) - fl_back):
            out.append(mark("fl"))
        out.append(A({"walk_to": [round(p[0], 1), round(p[1], 1)]}, "the lead drives to %s (%.0f %.0f)" % (n, p[0], p[1])))
        out.append(A({"walk_to": [round(p[0], 1), round(p[1], 1)]}, "the same point again: the rest of the leg after a stall, a no-op after an arrival"))
    return out


def start_reads(tag, x, y, near, why):
    """The reads at a race's start, inside the 3 s root: `.list auras` and `.gps` sent together (both read the selection, One), the
    place judged as `mr <tag> ok d=` within `near` yd of (x, y)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "FALLBACK, a GM read's target: One himself"),
            w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: One's auras as the server holds them"),
            say(".gps", "FALLBACK, a GM read: the player's place"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not trtGX then return 'mr %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if d <= %d then return 'mr %s ok d=' .. string.format('%%.1f', d) end return 'mr %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def countdown_read(tag):
    return [mark(tag), lua("return trtmsg()", "the countdown messages heard since the arm (a UI info event on a C++ world, a UI error event on a rows world: C2's form, recorded as info= / error=)"), w(1), mark(tag + "e")]


def countdown_check(tag, quote):
    """TWO, ONE and THE RACE HAS BEGUN once each, judged only where the client heard THREE (StartRace's own message) in either form: the
    module's area trigger message (a UI info event) or the rows' notification (a UI error event, C2); with no THREE heard the clause is n/a."""
    return E("mr msg TWO=1 ONE=1 BEGUN=1 ", "lua", after=tag, before=tag + "e", mn=1, when=["THREE=1 end"], when_log="lua", quote=quote)


def start_acts():
    return [mark("s0"), say(".gm on", "FALLBACK, setup: GM for the hop"), w(1), say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible, and `.gm off` keeps that): a unit sees, pulls and touches One as any player"), w(0.5),
            lua(LUA_MR, "the card's Lua helpers"), lua("return trtwatch()", "the death record, the message record, the car clock and the `.gps` parse are armed"),
            w(0.5)]


GM_OFF = [say(".gm off", "One is a player again: the clicks, the accepts, the drive and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first"), w(1)]


def aiinfo_read(what, tag="ai"):
    return [lua("trtAi = nil return 'mr ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(who, tag="ai"):
    return [E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: the `.npc aiinfo` reply of %s came (its class is the mode read, recorded in the chat log: npc_race_manager's AI on a C++ world, the core's default on a rows world)" % who)]


def race_end_restore(tag):
    """The Restore's own end of a race the card began: the car's buff cancelled by the player (idempotent), then the reads."""
    return [lua("return trtcancel()", "Restore: a race still running is ended the player's way (the car's buff cancelled; 'none' when no race runs)"), w(4)]


# ==== the cards
CARDS = []

SETUP_WHY = "the fixed cost of the run: the hop to the giver and the manager (no game_tele names the place), the quest premises and the world proof"
FIX = ("the module fixes of SHEET 8.2 items 1-5 and 7 (owner check, countdown reset, winner-only credit, race-scoped crystals, the start checks, the active manager) "
       "and 50316's say as a quest start script (DECISIONS 2, 4, 5)")
# expect_fail, by the runs on all five worlds with the fixed module and updates 870000, 880000 and 890000. The C++ worlds carry none: their
# reds were the cards' own (the test race's K1 window closed before the last crystal's destroy reached the wire; the lap's legs over the
# walk's 150 yd cap; the bot following One after its summon, or summoned beyond its 5 yd talk reach of the giver; the rebook's start
# read after the root; `.die` on a bot in god mode). The rows worlds keep a step only for a named open bridge or rows defect:
# - the test race's Race and the real race's Race: K1 / B1, a crystal or speed-up is not destroyed for the racer alone (core request C3);
# - the countdown clauses are judged on both modes: the rows' countdown comes as a notification (a UI error event, core request C2's form), counted too.
EXPECT_TEST = {"i3": ["Race"], "w1": ["Race"]}
EXPECT_REAL = {"i3": ["Race"], "w1": ["Race"]}
EXPECT_ABANDON = {}

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-event-mirage-raceway loaded: the race manager on Daisy and Dolores, the crystals, the speed-ups, the sheep) and on a rows world (rows run: i3 / w1, the module not loaded: "
    "the rows package mr-rows, ids 5502901-5502999, updates 870000 and 890000: the menus, the booking, the start, the cars, the crystals, the marks and the end as rows). The world picks the mode; the card neither cleans nor switches it. "
    "`depends` holds the module, the rows updates 870000 and 890000 (the fixed module has no menu of its own: the menus, the booking and the 50316 say are those rows on both worlds) and the harness crate. "
    "NO WORLD-WIDE COMMAND: event 161 \"Mirage Race\" is hardcoded and inert, the races start by gossip, so the cards run on all five worlds. "
    "Quote keys: W / Q / S / K / B / H / E / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; C1 / C2 / C3 = the core requests of SHEET 8.2. "
    "THE FIXED MODULE IS JUDGED: items 1-5 and 7 of SHEET 8.2 (the Tanaris crystal owner check, the countdown reset in StartRace, the winner's own quest only, crystals scoped to their race, the start checks, the active manager) and the 50316 say as a quest start script "
    "(DECISIONS 2, 4, 5) are judged as FIXED: a step that meets one is red on a C++ world until the fix is built, with no `expect_fail` on a C++ world for it. Items 6, 8 and 9 are notes and judged as the C++ is. "
    "No C++ world carries an `expect_fail`: the fixed module and its rows run on i1, i2 and w2. "
    "THE ROWS BRIDGES: an i3 / w1 `expect_fail` stays only on a step with a named open bridge or rows defect: K1 / B1 (D7, D9: a crystal or speed-up is not destroyed for its racer alone, core request C3) "
    "in both races' Race. "
    "The countdown clauses (S3 / S4, D5) are judged on both modes: the words are counted as the module's area trigger message (a UI info event) or as the rows' notification "
    "(a UI error event, the form of core request C2), and the read records which (info= / error=). "
    "Setup and Restore carry none: they read only what both modes give (the AI read, the hops, the quests, the bag, the auras, the world's silence). "
    "A race has no kill: no `.god`, no fight; the sheep (faction 35) only explode on a racer. The players drive as players: the clicks, the accepts, the joins, the leave, the cancel (the car's buff cancelled by the player) and the drive by the walk; card Lua cannot move One. "
    "A timer is read on the wire or in the chat (the whisper, the yells, the crystals' creates and destroys, the car's aura): every window hangs on a mark set inside its own step, and no step waits on a line a rows world never sends. "
    "A race window is cut at its step's end; both marks of every window are in the step; a read after a closing mark falls outside it. "
    "Count deaths by \"X dies.\" lines only (the Lua death record: `mr h1 touched` when a \"Sheep dies.\" was heard in the drive). A GM is sent every object, so every read of the crystals comes after `.gm off` and 2 s. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

NOT_WITH = {"mr-test-race": "mr-real-race, mr-real-abandon", "mr-real-race": "mr-real-abandon, mr-test-race", "mr-real-abandon": "mr-real-race, mr-test-race"}


class Card:
    def __init__(self, cid, title, steps, est, setup_why, expect_fail, header, rewarded, absent, party="One"):
        self.cid, self.title, self.steps, self.est = cid, title, steps, est
        self.setup_why, self.expect_fail, self.header = setup_why, expect_fail, header
        self.rewarded, self.absent, self.party = rewarded, absent, party
        self.timeout = timeout_of(est)


def add(*a, **k):
    CARDS.append(Card(*a, **k))


# ------------------------------------------------------------------------------------------------------------ mr-test-race
def card_test_race():
    # ---- Setup
    acts = start_acts() + [say(FB_JIZ, "FALLBACK, setup: the hop to Jizzle Grikbot (no game_tele names the place)"), w(8)]
    acts += pick_unit(JIZZLE) + lread("v0", "return trtunit('%s')" % esc(JIZZLE), "Jizzle Grikbot: alive, within 11 yd")
    acts += [say(FB_DOL, "FALLBACK, setup: the hop to Dolores, so the world proof reads her"), w(8)] + pick_unit(DOLORES) + aiinfo_read("the selected Dolores")
    acts += [say(FB_JIZ, "FALLBACK, setup: back to Jizzle"), w(8), lua("ClearTarget() return 'clear'"), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("mr unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True, quote="Jizzle is alive and selected after the hop; otherwise cannot judge")]
    chk += aiinfo_checks("Dolores")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: the hop to Jizzle, the AI read on Dolores (W2), GM off", acts, chk, control=True)

    # ---- Book: 50310 taken, Dolores's page (Q8), the join (Q9), the start (S1-S4, S6, Q10), the cancel and the end (E1, E3, K2, B2, H2):
    # one step, so the creates of the start and the removes of the cancel share the window of B2 / H2's `when`
    a = pick_unit(JIZZLE) + [click(JIZZLE_GUID, "the click on Jizzle opens his quest list"), w(1), accept_act(T_GT, "acc", "50310 \"Goblin Engineering At Its Finest!\""), w(1)]
    a += status_read("q1", Q_GT, "50310 after the accept")
    a += [A({"walk_to": [p[0], p[1]]}, c) for p, c in JIZ_TO_DOL] + [w(1)] + dialog("dol", DOLORES, DOLORES_GUID)
    a += [lua("return trtarm()", "the race clock is armed before the join: the buff count now is the base"), w(0.5)]
    a += choose("test drive the Goblin", "b", "the booking: the mark is the click")
    a += [until("return trtst()", every=0.25, mx=60, mk="s", c="the start: the car's buff arrives in the client (stamped by PLAYER_AURAS_CHANGED, THREE or the poll)")]
    a += start_reads("st", -6252.26, -4011.71, 3, "the place after the start: the line's start (S2)")
    a += [hold_until("trtS", 4.5, c="the countdown is over (THE RACE HAS BEGUN at s+3 on the server)")] + countdown_read("m1") + [w(1), mark("sx")]
    a += [mark("c"), lua("return trtcancel()", "One cancels the car's buff as a player does (a right-click: CancelPlayerBuff): the mark is the cancel"), w(6), mark("c6")]
    a += list_auras("lc") + gps_probe("gc") + status_read("q2", Q_GT, "50310 after the cancel: no credit") + [w(1), mark("cx")]
    c = [E("mr dol options=1 ", "lua", after="g_dol", before="g_dole", mn=1, quote="Q8: Dolores's page has one option (the goblin test drive: 50310 taken, 50312 not)"),
         E("test drive the Goblin", "lua", after="g_dol", before="g_dole", mn=1, quote="Q8: the option is \"I want to test drive the Goblin team's racecar.\" (the gnome option, with its two dots, is absent)"),
         E("no secret", "lua", after="g_dol", before="g_dole", mn=1, quote="Q8: the page is text 90251 (\"There's no secret. You just press the accelerator to the floor and steer left.\", a tolerant substring)"),
         status_check("q1", Q_GT, "INCOMPLETE", "50310 after the accept", premise=True),
         E("You are registered for a test race", "chat", after="b", within=3, quote="Q9: the whisper \"You are registered for a test race.\" in b..b+3"),
         E("id: %d " % CAR_GOBLIN, "chat", after="st", before="ste", mn=1, quote="Q10 / S2: the goblin car 50062 (50310 incomplete, so the goblin one, not 50061) is on One (`.list auras`)"),
         E("id: %d " % ROOT, "chat", after="st", before="ste", mn=1, quote="S2: Root Self 20548 is on One right after the start (3 s)"),
         E("go+ 1000039 ", "wire", after="b", before="sx", mn=4, per_unit=True,
           quote="S6: the crystals of race 2 within 250 yd of the start (points 2-5; the rest stream in on the drive) are created: four distinct 1000039 in b..sx"),
         here_check("st", "S2: One stands within 3 yd of the line's start (-6252.26, -4011.71): the car was cast, then the teleport to the start point"),
         countdown_check("m1", "S3 / S4 / D5 (item 2, FIXED: the old module counts down only in its manager's first race since the boot): TWO, ONE and THE RACE HAS BEGUN are each heard once (the message form is C2 on a rows world); "
                               "n/a when THREE was not heard (open check 4)"),
         E("cancelled the race!", "chat", after="c", within=3, quote="E1: Dolores yells \"One cancelled the race!\" in c..c+3 (One stands 2 yd from her)"),
         E("The race has ended!", "chat", after="c", within=3, quote="E3: Dolores yells \"The race has ended!\" in c..c+3"),
         F("id: %d " % CAR_GOBLIN, "chat", after="lc", before="gce", quote="E3: the car is gone from One's auras after the end (the chat holds the `.list auras` reply and the `.gps` after it)"),
         F("id: %d " % ROOT, "chat", after="lc", before="gce", quote="E3: and the root is gone"),
         status_check("q2", Q_GT, "INCOMPLETE", "50310 after the cancel (no credit)"),
         E("go- 1000039 ", "wire", after="c", before="c6", mn=4, per_unit=True,
           quote="K2: each crystal seen within 250 yd of the start disappears within 6 s of the cancel (no race runs anywhere; the remove list plus the visibility pass)"),
         E("go- 1000051 ", "wire", after="b", before="c6", mn=1, when=["go+ 1000051 "], when_log="wire",
           quote="B2: a speed-up created in sight after the booking disappears by 6 s after the cancel (n/a when none was created in sight: the chance is random; "
                 "One stands at the start, 75 yd from the nearest speed-up, so a destroy before the cancel cannot be his pass)"),
         E("gone 50513 ", "wire", after="b", before="c6", mn=1, when=["seen 50513 "], when_log="wire",
           quote="H2: a sheep seen after the booking despawns by 6 s after the cancel (n/a when none was seen)")]
    book = Step("Book", "Book: 50310 accepted, Dolores's page and the test drive chosen (Q8, Q9), the start: car, root, place, crystals, countdown (Q10, S1-S4, S6); "
                "the car's buff cancelled after the countdown (E1), the yells, the car and root gone, no credit, the crystals, speed-ups and sheep gone (E1, E3, K2, B2, H2)",
                a, c, timeout=300)

    # ---- Race: rebook (S4), the drive (K1, B1, H1), the end at the finish (E5, E6, E7)
    a = [lua("return trtarm()", "the clock is re-armed for the second race after the cancel, the car gone: its buff count is the base again "
                                "(an arm with the car still on makes the next start no buff more, and the stamp's THREE comes only at the start)"), w(0.5)]
    a += pick_unit(DOLORES) + [click(DOLORES_GUID, "the click on Dolores opens her page again"), w(1)]
    a += choose("test drive the Goblin", "b2", "the second booking: the mark is the click")
    a += [until("return trtst()", every=0.25, mx=60, mk="t2", c="the second start: the car's buff arrives in the client")]
    a += start_reads("st2", -6252.26, -4011.71, 3, "the place after the second start")
    a += [hold_until("trtS", 4.5, c="the countdown and the root are over: the drive starts at s2+4.5")] + countdown_read("m2")
    a += [mark("dv"), lua("return trth1arm()", "the sheep's touch is recorded from here")] + drive(R2[0], TL_PTS, TL_NAMES)
    a += [mark("f"), lua("return trth1()", "the sheep's touch record at the finish (a \"Sheep dies.\" heard in the drive)"), w(2)]
    a += list_auras("lf") + gps_probe("gf") + status_read("q3", Q_GT, "50310 after the finish: complete") + [w(3), mark("fx")]
    c = [E("You are registered for a test race", "chat", after="b2", within=3, quote="Q9: the second whisper \"You are registered for a test race.\" in b2..b2+3 (the rebooking)"),
         E("id: %d " % CAR_GOBLIN, "chat", after="st2", before="st2e", mn=1, premise=True,
           quote="S1 / S2: the car 50062 is on One again (a second race started: the premise of the rest of the step)"),
         E("id: %d " % ROOT, "chat", after="st2", before="st2e", mn=1, quote="S2: and the root 20548"),
         E("go+ 1000039 ", "wire", after="b2", before="m2", mn=4, per_unit=True, quote="S6: the crystals of the second race are created (four within 250 yd of the start; the rest stream in on the drive)"),
         countdown_check("m2", "S4 / D5 (item 2, FIXED: the countdown index is reset in StartRace): the countdown shows in the SECOND race too (TWO, ONE, THE RACE HAS BEGUN once each); "
                               "a C++ build with the old module shows THREE only (C2 on a rows world); n/a when THREE was not heard"),
         E("go- 1000039 ", "wire", after="t2", before="lf", mn=8, per_unit=True,
           quote="K1 (C3 on a rows world): eight crystals (points 2-9) are destroyed for One by f+2 (the walk passes each at 0 yd, inside the 15 yd; the last one's destroy "
                 "reaches the wire up to 2 s after the server marks it, so after the walk's arrival; "
                 "a crystal left behind beyond 250 yd also leaves the stream, so the proof of every mark is the end at the finish, E5 / E7)"),
         E("aura+ player 6600 ", "wire", after="dv", before="fl", mn=1, when=["go- 1000051 "], when_log="wire",
           quote="B1 (D9, C3 on a rows world): a speed-up destroyed for One in the drive (the walk passes every speed-up at 0 yd) gave him Speed 6600 "
                 "(n/a when no speed-up was created: the chance is random)"),
         E("aura+ player 6601 ", "wire", after="dv", before="fx", mn=1, when=["mr h1 touched"], when_log="lua",
           quote="H1 (D10): a sheep that exploded on One's line (a \"Sheep dies.\" heard in the drive) put Slow 6601 on One (n/a when no sheep came within 3 yd: they wander)"),
         F("id: %d " % CAR_GOBLIN, "chat", after="lf", before="gfe",
           quote="E5 (item 7, FIXED: the manager is an active object for the race): the end comes at the last crystal even beyond the manager's 250 yd: no car on One at f+2"),
         F("id: %d " % ROOT, "chat", after="lf", before="gfe", quote="E5: and no root"),
         status_check("q3", Q_GT, "COMPLETE", "50310 after the finish (E7: the credit of the race's quest)"),
         F("has won the race!", "chat", after="fl", before="fx", quote="E6: no \"has won the race!\" reaches One at the finish (468 yd from Dolores, beyond the 300 yd yell range; the chat holds the reads)"),
         F("The race has ended!", "chat", after="fl", before="fx", quote="E6: and no \"The race has ended!\"")]
    race = Step("Race", "Race: the second booking, the car, the countdown in the second race, the drive through the eight crystals and the speed-ups, the end at the finish "
                "(S1, S4, S6, K1, B1, H1, E5, E6, E7)", a, c, timeout=360)

    # ---- Turn-in
    a = [say(FB_JIZ, "FALLBACK: the hop to Jizzle (the race is over)"), w(8)] + pick_unit(JIZZLE) + [click(JIZZLE_GUID, "the click on Jizzle"), w(1)]
    a += turnin_acts(T_GT, "50310 (item 50522)") + [mark("ti")]
    a += [lua("return 'mr bag 50522=' .. trtcount(50522) .. ' end'", "the bag scan: the reward item 50522"), w(1), mark("tie"),
          click(JIZZLE_GUID, "the click on Jizzle again: 50311 is on offer"), w(1), lua("return trtoffer('%s')" % T_GR, "the offer of 50311"), w(1), mark("to")]
    c = [E("mr bag 50522=1 end", "lua", after="ti", before="tie", mn=1, quote="the turn-in of 50310: item 50522 is in the bags"),
         E("mr offer=yes", "lua", after="tie", before="to", mn=1, quote="50311 is on offer at Jizzle after 50310 is rewarded (not taken)")]
    turn = Step("Turn-in", "Turn-in: 50310 at Jizzle, item 50522, 50311 on offer", a, c, timeout=120)

    # ---- Restore
    a = [lua("CloseGossip() CloseQuest() return 'closed'", "Restore: the dialogs are closed"), w(1)]
    a += race_end_restore("r")
    a += [SELF, w(0.5)]
    for q in (Q_GT, Q_GR):
        a += [say(".quest remove %d" % q, "FALLBACK, Restore: %d out of the log" % q), w(1)]
    a += [NO_TARGET, w(0.5), lua("return trtdel(50522)", "Restore: the reward item destroyed"), w(1),
          say(FB_DOL, "FALLBACK, Restore: back at Dolores (nothing was left of the race at the line)"), w(8), mark("rs")]
    a += lread("rb", "return 'mr bag 50522=' .. trtcount(50522) .. ' end'", "the bag scan after the delete")
    a += list_auras("lr") + gps_probe("gr") + status_read("rq", Q_GT, "50310 removed")
    a += dialog("dolr", DOLORES, DOLORES_GUID) + [lua("CloseGossip() return 'closed'"), w(1), mark("rx")]
    c = [E("mr bag 50522=0 end", "lua", after="rb", before="rbe", mn=1, quote="Restore: item 50522 is gone from the bags"),
         F("id: %d " % CAR_GOBLIN, "chat", after="lr", before="gre", quote="Restore: no car on One"),
         F("id: %d " % ROOT, "chat", after="lr", before="gre", quote="Restore: no root on One"),
         E("Quest ID: %d - [NONE]" % Q_GT, "chat", after="rq", before="rqe", mn=1, quote="Restore: 50310 is not in the log"),
         F("go+ 1000039 ", "wire", after="rs", before="rx", quote="Restore: no crystal comes into sight after the race (nothing is left running)"),
         F("seen 50513 ", "wire", after="rs", before="rx", quote="Restore: no sheep comes into sight (a creature: `seen` on the wire)")]
    restore = Step("Restore", "Restore: any race ended, 50310 and 50311 removed, item 50522 destroyed, Dolores read back; the card leaves nothing but One's place at Dolores", a, c, timeout=180)

    steps = finish(setup, [book, race, turn, restore])
    add("mr-test-race", "Mirage Raceway: the test race at Dolores, the booking, the cancel, the rebooking and the drive of the line to the finish (W2, Q8-Q10, S1-S4, S6, K1, K2, B1, B2, H1, H2, E1, E3, E5-E7)",
        steps, 330, SETUP_WHY, EXPECT_TEST, [
            "Lead faction: One (neutral content: faction 35 managers, no race mask on the quests, SHEET 4.1). NOT WITH mr-real-race and mr-real-abandon (one race manager, one track; both races at once write past a vector, item 4): "
            "run it alone of the three on its world. None of the three is 'alone on its world': no global state. "
            "Measures W2, Q8, Q9, Q10, S1, S2, S3, S4, S6, K1, K2, B1, B2, H1, H2, E1, E3, E5, E6, E7 (SHEET 5.1: Setup; Book = Book + Start + Cancel merged, a window and its `when` "
            "cannot cross a step end, so the creates at the start and the removes after the cancel share B2 / H2's window; Race = Rebook + Drive + Finish merged for the same reason; Turn-in; Restore). "
            "THE LINE: the drive walks the test race's straight line through every crystal point 2-9 at 0 yd (inside the 15 yd) and through all six speed-ups in the order of x (%d stops, %.0f yd); "
            "B1 is read on the wire (`aura+ player 6600` when a speed-up was destroyed for One in the drive), no stop in the drive. The sheep wander (movement_type 1), so a touch is not forced: "
            "H1 (6601 on One) is judged when a \"Sheep dies.\" was heard in the drive (`mr h1 touched`), n/a otherwise (SHEET 5.1 asked to steer 8 yd off every sheep row; the line runs through "
            "the speed-ups, so a sheep within 3 yd stays possible and cannot be aimed at). "
            "THE CAR LIMIT: the line is %.0f yd = %.0f s at the car's %.1f yd/s plus %d s of root, inside the car's %d s. "
            "THE FINISH: Dolores's cell is asleep beyond 250 yd unless a sheep keeps it active; item 7 (the manager an active object for the race) is judged FIXED: the car and root are gone within 2 s of the last crystal. "
            "No eyes: the countdown messages (a client UI info or UI error event: the countdown clauses are n/a unless THREE was heard) and the car's buff cancel are read as lines and Lua reads, never by a look. "
            "FALLBACKs: the hops, the reads (`.npc aiinfo`, `.quest status`, `.list auras`, `.gps`), `.quest remove` in the Restore. "
            "WHAT THE CARD LEAVES: One at Dolores with GM off (the Restore's last hop), no quest of the race, no item 50522; the race's crystals, speed-ups and sheep remove themselves within seconds of the end, and the Restore reads that none comes into sight. "
            "The card judges items 2 and 7 FIXED. About 5 min." % (len(TL_PTS), length([R2[0]] + TL_PTS), length([R2[0]] + TL_PTS), length([R2[0]] + TL_PTS) / CAR_SPEED, CAR_SPEED, ROOT_S, CAR_S)],
        [], [Q_GT, Q_GR, Q_NT, Q_NR, Q_RAT])


# ------------------------------------------------------------------------------------------------------------ the two-player cards
TWO_SEAT = "the second seat: Two, the bot of the party"


def two_status(tag, qid, what):
    """`.quest status <id> Two`: the bot's quest state by its name (no selection needed)."""
    return [mark(tag), say(".quest status %d Two" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def two_status_check(tag, qid, state, quote, premise=False):
    return E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=premise, quote=quote)


def two_join(tag, reread=False):
    """Two books as a member of One's party does: One holds Daisy selected, the bot's `talk` opens her page at its master's selection
    and whispers the options back (`[1] <option>`), `talk 1` chooses the first; `reread` asks for the page once more (a queued
    player's page offers the leave). With One queued first, `talk 1` starts the race: the wait after it is 0.5 s, so the start's
    reads (`.list auras` about 1 s later) land inside the 3 s root."""
    a = pick_unit(DAISY) + [mark(tag),
                            say(".bot command Two talk", "FALLBACK, %s: the bot opens Daisy's page (One's selection) and whispers its options" % TWO_SEAT), w(2),
                            say(".bot command Two talk 1", "FALLBACK, %s: the bot chooses the first option, the join" % TWO_SEAT), w(2 if reread else 0.5)]
    if reread:
        a += [say(".bot command Two talk", "FALLBACK, %s: the bot's page again" % TWO_SEAT), w(2)]
    return a + [mark(tag + "e")]


def two_join_check(tag):
    return E("] I'll join the Goblin", "chat", after=tag, before=tag + "e", mn=1,
             quote="the second seat: Two's page at Daisy lists \"I'll join the Goblin's Team.\" (the bot's whisper `[1] ...`: Daisy's page reaches the bot)")


def two_premise():
    """Two's quests for the join, made at Jizzle: the log cleared, 50310 added and completed by GM lines, turned in by the bot itself
    (its `talk` turns a complete quest in at One's selection), 50311 added (the add needs 50310 rewarded)."""
    a = [lua("TargetByName('Two', true) return 'two picked'", "FALLBACK, setup: the bot selected for the GM line"), w(1),
         say(".additem 50522 -1", "FALLBACK, setup: a 50522 left with Two from an earlier run is destroyed (a no-op otherwise)"), w(1),
         lua("ClearTarget() return 'clear'"), w(0.5)]
    for q in (Q_GT, Q_GR, Q_NT, Q_NR, Q_RAT):
        a += [say(".quest remove %d Two" % q, "FALLBACK, setup: Two's %d out of the log (the harness's quest setup serves the lead only)" % q), w(1)]
    a += [say(".quest add %d Two" % Q_GT, "FALLBACK, setup: 50310 on Two"), w(1),
          say(".quest complete %d Two" % Q_GT, "FALLBACK, setup: 50310 complete on Two (an event objective)"), w(1)]
    a += pick_unit(JIZZLE) + [say(".bot command Two talk", "FALLBACK, setup: the bot turns 50310 in at One's selection, Jizzle (its talk to the quest giver)"), w(4),
                              say(".quest add %d Two" % Q_GR, "FALLBACK, setup: 50311 on Two (taken only when 50310 is rewarded)"), w(1)]
    return a


FACE = A({"face": "target"}, "One turns to the unit he has selected: the bot's summon lands it 5 yd in front of him, so within 3 yd of the giver he stands 3 yd from")


def summon_two(why):
    """`.bot summon Two` with One facing his selection (the giver 3 yd ahead: the bot lands 5 yd in front of One, within 30 degrees, so
    within 3 yd of the giver and inside the bot's 5 yd talk reach), then `.bot stay Two`: a summon gives the bot its follow back when
    it lands unless a stay is ordered after the request, and a following bot runs after One (`.bot strategy +stay` does not hold it)."""
    return [FACE, w(0.5), say(".bot summon Two", why), w(1),
            say(".bot stay Two", "FALLBACK, %s: the bot holds where it lands (ordered after the summon's request, so the summon keeps the hold)" % TWO_SEAT), w(4)]


def setup_real(cid):
    """The shared Setup of the two-player cards: the hop to Jizzle, Two beside One and held, Two's quest premise, 50311 accepted by
    One (50310 rewarded by the harness), the hop to Daisy with Two, the W2 read on Daisy, GM off."""
    acts = start_acts() + [say(FB_JIZ, "FALLBACK, setup: the hop to Jizzle Grikbot (no game_tele names the place)"), w(8)]
    acts += pick_unit(JIZZLE) + lread("v0", "return trtunit('%s')" % esc(JIZZLE), "Jizzle Grikbot: alive, within 11 yd")
    acts += summon_two("FALLBACK, setup: Two is brought to One, in front of him at Jizzle") + [
             say(".bot strategy +stay Two", "FALLBACK, setup: the stay strategy (saved with the bot: the Restore takes it off; the hold itself is the `.bot stay` above)"), w(2),
             say(".bot strategy +passive Two", "FALLBACK, setup: Two takes no action but staying"), w(2)]
    acts += two_premise()
    acts += list(GM_OFF) + [w(2), click(JIZZLE_GUID, "the click on Jizzle opens his quest list"), w(1),
                            accept_act(T_GR, "acc", "50311 \"Mirage Raceway: Goblin's Team\" (50310 is rewarded by the harness)"), w(1)]
    acts += status_read("q1", Q_GR, "50311 after the accept")
    acts += [say(".gm on", "FALLBACK, setup: GM for the hop"), w(1), say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible, and `.gm off` keeps that): a unit sees, pulls and touches One as any player"), w(0.5), say(FB_DAI, "FALLBACK, setup: the hop to Daisy"), w(8)]
    acts += pick_unit(DAISY) + summon_two("FALLBACK, setup: Two beside One at Daisy (within the 5 yd of her)") + aiinfo_read("the selected Daisy") + [lua("ClearTarget() return 'clear'"), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("mr unit=ok", "lua", after="v0", before="v0e", mn=1, premise=True, quote="Jizzle is alive and selected after the hop; otherwise cannot judge"),
           status_check("q1", Q_GR, "INCOMPLETE", "50311 after the accept", premise=True)] + aiinfo_checks("Daisy") + [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: Two beside One and held, Two's 50310 rewarded and 50311 taken, One's 50311 taken, the hop to Daisy, the AI read on Daisy (W2), GM off",
                acts, chk, control=True, timeout=240)


def restore_real(extra_quests=(Q_RAT,), revive=False):
    a = [lua("CloseGossip() CloseQuest() return 'closed'", "Restore: the dialogs are closed"), w(1)]
    a += race_end_restore("r")
    # the queue: One leaves by the page's own option (Q3), a no-op when One is not queued; Two leaves it by its logout (the manager drops
    # a queued player who is not on the map)
    a += pick_unit(DAISY) + [click(DAISY_GUID, "the click on Daisy"), w(1), lua("return trtchoose('leave the race queue')", "Restore: the queue is left by the page's option when One stands in it"), w(1),
                             lua("CloseGossip() return 'closed'"), w(1)]
    a += [say(".gm on", "FALLBACK, Restore: GM for the bot's cleanup and the hop"), w(1)]
    if revive:
        a += [say(".revive Two", "FALLBACK, Restore: Two is revived (GM on first)"), w(2)]
    a += [say(".bot summon Two", "FALLBACK, Restore: Two beside One for its item delete"), w(4),
          lua("TargetByName('Two', true) return 'two picked'", "FALLBACK, Restore: the bot selected for the GM line"), w(1),
          say(".additem 50522 -1", "FALLBACK, Restore: Two's 50522 from its premise turn-in destroyed"), w(1), lua("ClearTarget() return 'clear'"), w(0.5)]
    for q in (Q_GT, Q_GR, Q_NT, Q_NR, Q_RAT):
        a += [say(".quest remove %d Two" % q, "FALLBACK, Restore: Two's %d out of the log (and its reward mark)" % q), w(1)]
    a += two_status("rt", Q_GR, "Two's 50311 removed")
    a += [say(".bot strategy -passive Two", "FALLBACK, Restore: Two acts again (`+passive` is saved with the bot)"), w(1),
          say(".bot strategy -stay Two", "FALLBACK, Restore: Two follows again (`+stay` is saved with the bot)"), w(1),
          lua("UninviteByName('Two') return 'two kicked'", "FALLBACK, Restore: Two leaves the group"), w(2),
          say(".bot remove Two", "FALLBACK, Restore: the bot logs out (and so leaves any race queue)"), w(2), SELF, w(0.5)]
    for q in (Q_GT, Q_GR, Q_NT, Q_NR) + tuple(extra_quests):
        a += [say(".quest remove %d" % q, "FALLBACK, Restore: %d out of the log" % q), w(1)]
    a += [NO_TARGET, w(0.5)]
    for it in (50522, 50523, 51004, 51005, 51009):
        a += [lua("return trtdel(%d)" % it, "Restore: the reward item %d destroyed" % it), w(0.5)]
    a += [say(FB_DAI, "FALLBACK, Restore: back at Daisy"), w(8)] + list(GM_OFF) + [w(2), mark("rs")]
    a += lread("rb", "return 'mr bag ' .. trtcount(50522) .. '/' .. trtcount(50523) .. '/' .. trtcount(51004) .. '/' .. trtcount(51005) .. '/' .. trtcount(51009) .. ' end'", "the bag scan after the deletes")
    a += list_auras("lr") + gps_probe("gr") + status_read("rq", Q_RAT, "50316 removed")
    a += dialog("daisr", DAISY, DAISY_GUID) + [lua("CloseGossip() return 'closed'"), w(1), mark("rx")]
    c = [two_status_check("rt", Q_GR, "NONE", "Restore: Two's 50311 is out of its log (the premise taken back before the bot logs out)"),
         E("mr bag 0/0/0/0/0 end", "lua", after="rb", before="rbe", mn=1, quote="Restore: none of the five reward items is left in One's bags"),
         F("id: %d " % CAR_GOBLIN, "chat", after="lr", before="gre", quote="Restore: no goblin car on One"),
         F("id: %d " % CAR_GNOME, "chat", after="lr", before="gre", quote="Restore: no gnome car on One"),
         F("id: %d " % ROOT, "chat", after="lr", before="gre", quote="Restore: no root on One"),
         E("Quest ID: %d - [NONE]" % Q_RAT, "chat", after="rq", before="rqe", mn=1, quote="Restore: 50316 is not in the log"),
         F("go+ 1000039 ", "wire", after="rs", before="rx", quote="Restore: no crystal comes into sight after the race (nothing is left running)"),
         F("seen 50513 ", "wire", after="rs", before="rx", quote="Restore: no sheep comes into sight (a creature: `seen` on the wire)")]
    return Step("Restore", "Restore: any race ended, One out of the queue, Two's quests and item taken back, Two out of the group and the bot gone, the quests and items of the race removed, "
                "Daisy read back", a, c, timeout=300)


def real_header(cid):
    return [
        "Lead faction: One (neutral content, SHEET 4.1); the second seat is the bot Two (the SHEET names Pali; trt has one human client, so the seat is a bot grouped with One). "
        "NOT WITH %s (one race manager, one track): run it alone of the three on its world. None is 'alone on its world': no global state." % NOT_WITH[cid],
        "THE SECOND SEAT: Two books as a party member does. One holds Daisy selected; `.bot command Two talk` makes the bot open her page at its master's selection "
        "(the bots' gossip hello passes its menu-row check because Daisy's gossip_menu_id 0 has the base dump's default rows, then the module's hook builds the page) "
        "and whisper the options back (`[1] I'll join the Goblin's Team.`); `talk 1` chooses the first. Two's premise (50310 rewarded, 50311 taken) is made in the Setup by GM lines "
        "and the bot's own turn-in at Jizzle: the harness's quest setup serves the lead only. "
        "THE BOT'S PLACE: every `.bot summon Two` comes with One facing the giver he stands 3 yd from (the bot lands 5 yd in front of him, so within its 5 yd talk reach of the giver) "
        "and is followed by `.bot stay Two` (a summon gives the bot its follow back unless a stay is ordered after the request; a following bot runs after One on the lap and meets the road's mobs). "
        "No C++ world carries an `expect_fail` (the second seat books through Daisy's gossip_menu rows on every world); a rows world's names its bridge or rows defect in the header's list."]


# ------------------------------------------------------------------------------------------------------------ mr-real-race
def card_real_race():
    setup = setup_real("mr-real-race")

    # ---- Pages: One's pages (Q1, Q5), the join (Q4), the leave (Q3)
    a = [lua("return trtarm()", "the clock is armed")] + dialog("p1", DAISY, DAISY_GUID)
    a += [lua("return trtlisted('%s')" % T_RAT, "50316 in the quest list of the page"), w(1), mark("ql"), w(0.5)]
    a += choose("join the Goblin", "j1", "the join: the mark is the click") + [w(3)]
    a += [click(DAISY_GUID, "One clicks Daisy again: he is in the queue"), w(1)] + lread("g_p2", "return trtgossip('p2')", "the page of a queued player", wait=0.5)
    a += choose("leave the race queue", "lv", "the leave (no whisper)") + [w(3)]
    a += [click(DAISY_GUID, "One clicks Daisy again: out of the queue"), w(1)] + lread("g_p3", "return trtgossip('p3')", "the page after the leave", wait=0.5)
    a += [lua("CloseGossip() return 'closed'"), w(1)] + gps_probe("gp") + [mark("px")]
    c = [E("mr p1 options=1 ", "lua", after="g_p1", before="g_p1e", mn=1, quote="Q1: Daisy's page for One (50310 rewarded, 50311 incomplete) has one option"),
         E("join the Goblin", "lua", after="g_p1", before="g_p1e", mn=1, quote="Q1: the option is \"I'll join the Goblin's Team.\""),
         E("waiting for somebody", "lua", after="g_p1", before="g_p1e", mn=1, quote="Q1: the page is text 90255 (\"We are currently waiting for somebody to join the Goblin team.\", a tolerant substring)"),
         E("mr listed=yes", "lua", after="g_p1", before="ql", mn=1, quote="Q5 (D2): 50316 \"Race Against Time!\" is in the quest list of the page, because a test quest is rewarded (a rows world offers it to everyone until the relation condition lands)"),
         E("Get ready! Shimmering Flats race event is about to start!", "chat", after="j1", within=3, quote="Q4: the whisper \"Get ready! Shimmering Flats race event is about to start! Make haste if you wish to attend!\" in j1..j1+3"),
         E("mr p2 options=1 ", "lua", after="g_p2", before="g_p2e", mn=1, quote="Q3: a queued player's page has one option"),
         E("leave the race queue", "lua", after="g_p2", before="g_p2e", mn=1, quote="Q3: and it is \"I want to leave the race queue.\""),
         E("refuses to lose", "lua", after="g_p2", before="g_p2e", mn=1, quote="Q3: the page is text 90250 (\"The winner ain't the one with the fastest car, it's the one who refuses to lose.\")"),
         F("Get ready!", "chat", after="lv", before="px", quote="Q3: the leave whispers nothing (the chat holds the `.gps` reply)"),
         E("join the Goblin", "lua", after="g_p3", before="g_p3e", mn=1, quote="Q3: after the leave the join option is back")]
    pages = Step("Pages", "Pages: Daisy's page with 50316 listed (Q1, Q5), the join whisper (Q4), the queued page, the leave and the page again (Q3)", a, c, timeout=180)

    # ---- Book: 50316 accepted (Q6)
    a = pick_unit(DAISY) + [click(DAISY_GUID, "One clicks Daisy: the quest list"), w(1), accept_act(T_RAT, "a", "50316 \"Race Against Time!\"")]
    a += [w(3), mark("ae"), lua("CloseGossip() CloseQuest() return 'closed'"), w(1)]
    c = [E("Go ahead and queue for a race!", "chat", after="a", before="ae", mn=1,
           quote="Q6 (D3, DECISIONS 4: one say on both modes, from the quest start script): Daisy says \"Go ahead and queue for a race!\" within 3 s of the accept")]
    book = Step("Book", "Book: 50316 accepted and Daisy's say (Q6)", a, c, timeout=120)

    # ---- Race: the join (Q4), the second seat, the start (Q10, S1-S3, S6), the lap and the finish (K1, B1, E3, E4, E7, E8)
    a = two_status("tp", Q_GR, "Two's 50311, the premise of its join")
    a += [lua("return trtarm()", "the clock is armed before the joins"), w(0.5)] + pick_unit(DAISY) + [click(DAISY_GUID, "One clicks Daisy"), w(1)]
    a += choose("join the Goblin", "b", "One's booking: the mark is the click") + [w(2)]
    a += two_join("tj")
    a += [until("return trtst()", every=0.25, mx=60, mk="s", c="the start at the second join: the car's buff arrives in the client")]
    a += start_reads("st", -6206.02, -3901.59, 3, "the place after the start: the loop's start (S2)")
    a += [hold_until("trtS", 3.5, c="the root is over (3 s): the lap starts at s+3.5; the countdown is read after the finish, out of the lap's time")]
    a += [mark("dv")] + drive(R1[0], LL_PTS, LL_NAMES, fl_back=2)
    a += [mark("f"), w(2)] + list_auras("lf") + gps_probe("gf") + status_read("q2", Q_GR, "One's 50311 after the finish")
    a += two_status("q4", Q_GR, "Two's 50311 after One's win (the loser)")
    a += status_read("q3", Q_RAT, "50316 after the finish (recorded)") + countdown_read("m1") + [w(1), mark("fx")]
    c = [two_status_check("tp", Q_GR, "INCOMPLETE", "the second seat's premise: Two holds 50311 (added only with 50310 rewarded), so Daisy offers it the join", premise=True),
         E("Get ready! Shimmering Flats race event is about to start!", "chat", after="b", within=3, quote="Q4: One's join whisper \"Get ready! Shimmering Flats race event is about to start! Make haste if you wish to attend!\" in b..b+3"),
         two_join_check("tj"),
         E("id: %d " % CAR_GOBLIN, "chat", after="st", before="ste", mn=1, premise=True, quote="Q10 / S1 / S2: the goblin car 50062 is on One (50311 incomplete, so the goblin car): the race started at the second seat's join, the premise of the rest of the step"),
         E("id: %d " % ROOT, "chat", after="st", before="ste", mn=1, quote="S2: and the root 20548"),
         here_check("st", "S2: One stands within 3 yd of the loop's start (-6206.02, -3901.59; the racers land 2 yd either side)"),
         E("go+ 1000039 ", "wire", after="b", before="dv", mn=4, per_unit=True, quote="S6: crystals of the loop within 250 yd of the start are created (the loop is 19 points; the rest stream in on the lap)"),
         E("aura+ player 6600 ", "wire", after="dv", before="fl", mn=1, when=LL_SU_SEEN, when_log="wire",
           quote="B1 (D9, C3 on a rows world): a speed-up destroyed for One on the lap gave him Speed 6600 (the lap detours to the 93 % one; n/a when that "
                 "speed-up was not created in this race: each row is summoned by its chance, and another speed-up leaving One's view is no pass)"),
         E("go- 1000039 ", "wire", after="s", before="fx", mn=18, per_unit=True,
           quote="K1 (C1, C3 on a rows world): the eighteen crystals leave One's view in the lap (the cut line passes each inside the 15 yd; a crystal left beyond 250 yd also leaves the stream, so the proof of every mark is the win, E4)"),
         E("has won the race!", "chat", after="fl", before="fx", mn=1, quote="E4: Daisy yells \"One has won the race!\" at the last crystal (the mark fl is set before the last two legs: the 15 yd are reached before the walk arrives)"),
         E("The race has ended!", "chat", after="fl", before="fx", mn=1, quote="E3: and \"The race has ended!\""),
         F("id: %d " % CAR_GOBLIN, "chat", after="lf", before="gfe", quote="E3 / E4: One's car is gone after the finish"),
         F("id: %d " % ROOT, "chat", after="lf", before="gfe", quote="E3: and the root"),
         status_check("q2", Q_GR, "COMPLETE", "One's 50311 after the win (E4 / E7: the winner's own quest)"),
         two_status_check("q4", Q_GR, "INCOMPLETE", "E7 (item 3, FIXED: the winner's own quest only): the loser Two's 50311 stays incomplete although Two is still in its car at the win"),
         countdown_check("m1", "S3 / S4 / D5 (item 2, FIXED: an earlier race on this manager left the index past its end): TWO, ONE and THE RACE HAS BEGUN were heard once each in this race "
                               "(read after the finish, the counts since the arm); n/a when THREE was not heard")]
    if LL_FITS:
        c.append(status_check("q3", Q_RAT, "COMPLETE", "50316 after the win (E4, E8: the cut line fits the %d s limit)" % LIMIT_S))
    race = Step("Race", "Race: the joins of One and Two and the start (Q4, Q10, S1-S4, S6), the lap along the cut line through the crystals and the speed-up, the finish, the win, "
                "the credits (K1, B1, E3, E4, E7, E8)", a, c, timeout=420)

    # ---- Turn-in
    a = [say(FB_DAI, "FALLBACK: the hop to Daisy (the race is over)"), w(8)] + pick_unit(DAISY) + [click(DAISY_GUID, "the click on Daisy"), w(1)]
    a += turnin_acts(T_RAT, "50316 (item 51009)") + [mark("ti"), lua("return 'mr bag 51009=' .. trtcount(51009) .. ' end'", "the bag scan: the reward item 51009"), w(1), mark("tie")]
    c = [E("mr bag 51009=1 end", "lua", after="ti", before="tie", mn=1, quote="the turn-in of 50316 (judged only where the cut line fits the limit): item 51009 is in the bags")] if LL_FITS else \
        [E("mr bag 51009=", "lua", after="ti", before="tie", mn=1, premise=True, quote="the bag scan of item 51009 came (50316 is recorded, not judged: the cut line does not fit its 110 s limit)")]
    turn = Step("Turn-in", "Turn-in: 50316 at Daisy where it completed (E8)", a, c, timeout=120)

    steps = finish(setup, [pages, book, race, turn, restore_real()])
    add("mr-real-race", "Mirage Raceway: the real race at Daisy, her pages and 50316, the booking, a lap of the loop with the second seat, the win and the credits (W2, Q1, Q3-Q6, S1-S4, S6, K1, B1, E3, E4, E7, E8)",
        steps, 480, SETUP_WHY, EXPECT_REAL, real_header("mr-real-race") + [
            "Measures W2, Q1, Q3, Q4, Q5, Q6, Q10, S1, S2, S3, S4, S6, K1, B1, E3, E4, E7, E8 (SHEET 5.1: Setup; Pages; Book; Race = Join + Start + Lap + Finish merged, a window cannot cross a step end; "
            "Turn-in; Restore). Q3 is One's (the SHEET gives it to Pali). Q7, Pali's click on Daisy during the race, is not judged: One drives the lap and the harness has no "
            "third client to click; a coverage gap named in REVIEW-cards.md. "
            "Items judged FIXED (DECISIONS 2, 4): item 2 (the countdown index reset), item 3 (the winner's own quest only: the loser Two's 50311 stays incomplete, read by `.quest status 50311 Two`), "
            "item 4 (race-scoped crystals), the 50316 say from a quest start script (one say on both modes). "
            "THE LAP: the cut line moves each crystal point 2-19 toward the loop's middle by %d yd (inside the 15 yd) and detours to the speed-ups of 90 %% or more within 25 yd of it that cost at most 12 yd of road (%s); "
            "it is %.0f yd = %.0f s at the car's %.1f yd/s, started at s+3.5 (the root's 3 s), against the car's %d s: no read stops the lap (the place and auras are read inside the root, "
            "the countdown after the finish). DECISIONS 1: 50316 is %s. "
            "WHAT THE CARD LEAVES: One at Daisy with GM off; the quests and items of One and Two, Two's strategies and group seat are taken back by the Restore; the race's crystals, "
            "speed-ups and sheep remove themselves at the end. About 8 min."
            % (CUT, ", ".join(n[1:] + " %" for n in LL_SU) or "none", LL_LEN, LL_SEC, CAR_SPEED, CAR_S,
               "JUDGED (the first lap's time fits the limit with 15 s to spare)" if LL_FITS else "RECORDED, not judged: the cut line's time leaves less than 15 s inside the 110 s limit, so a lap that ends at 50316's limit would fail on defect 8, a design note"),
        ], [Q_GT], [Q_GR, Q_NT, Q_NR, Q_RAT], party="Two")


# ------------------------------------------------------------------------------------------------------------ mr-real-abandon
def card_real_abandon():
    setup = setup_real("mr-real-abandon")

    # ---- Far: the far racer (S5, E1, E3): Two books, is taken 500 yd away and stays there; One joins
    a = two_status("tp", Q_GR, "Two's 50311, the premise of its join")
    a += [lua("return trtarm()", "the clock is armed"), w(0.5)] + two_join("tj", reread=True)
    a += [say(".gm on", "FALLBACK, the premise of S5: GM for the hops"), w(1),
          say(FB_FAR, "FALLBACK, the premise of S5: One goes about 500 yd from Daisy on map 1"), w(6),
          say(".bot summon Two", "FALLBACK, the premise of S5: Two (booked) is brought there"), w(1),
          say(".bot stay Two", "FALLBACK, the premise of S5: Two holds there (ordered after the summon's request; a following bot would run after One)"), w(3),
          say(FB_DAI, "FALLBACK: One is back at Daisy; Two stays 500 yd away"), w(6)]
    a += list(GM_OFF) + [w(2)] + pick_unit(DAISY) + [click(DAISY_GUID, "One clicks Daisy"), w(1)]
    a += choose("join the Goblin", "b", "One joins: the queue holds two, the mark is the click") + [w(5)]
    a += list_auras("la") + gps_probe("gb") + [w(1), mark("bx")]
    c = [two_status_check("tp", Q_GR, "INCOMPLETE", "the second seat's premise: Two holds 50311, so Daisy offers it the join", premise=True),
         two_join_check("tj"),
         E("] I want to leave the race queue", "chat", after="tj", before="tje", mn=1, premise=True,
           quote="S5's premise: Two stands in the real queue (its page again offers \"I want to leave the race queue.\")"),
         E("Get ready! Shimmering Flats race event is about to start!", "chat", after="b", within=3, quote="One's join whisper in b..b+3"),
         F("cancelled the race!", "chat", after="b", before="bx",
           quote="S5 / E1 (item 5, FIXED: the far racer is dropped from the queue at the start, not pulled across the map with the race cancelled at once): no \"cancelled the race!\" yell"),
         F("id: %d " % CAR_GOBLIN, "chat", after="la", before="gbe", quote="S5 / E3: no car on One: no race started with a racer 500 yd away (the chat holds the `.gps` reply)")]
    far = Step("Far", "Far: Two booked, then 500 yd away; One joins: the far racer is dropped, no pull and no cancel (S5, E3)", a, c, timeout=240)

    # ---- Rebook: Two back, both booked: the race starts and counts down (S1, S2, S4)
    a = [lua("return trtarm()", "the clock is armed"), w(0.5), say(".gm on", "FALLBACK: GM for Two's return"), w(1)]
    a += pick_unit(DAISY) + summon_two("FALLBACK: Two is back in front of One at Daisy") + list(GM_OFF) + [w(2)]
    a += pick_unit(DAISY) + [click(DAISY_GUID, "One clicks Daisy"), w(1)]
    a += choose("join the Goblin", "b2", "One joins when he is not queued (after a dropped far racer he still is: then the page has no join, a no-op)") + [w(1)]
    a += two_join("tj2")
    a += [until("return trtst()", every=0.25, mx=60, mk="t2", c="the start at Two's join (the second of the queue): the car's buff arrives in the client")]
    a += start_reads("st2", -6206.02, -3901.59, 3, "the place after the start: the loop's start (S2)")
    a += [hold_until("trtS", 4.5, c="the countdown is over")] + countdown_read("m2") + [w(1), mark("sx2")]
    c = [two_join_check("tj2"),
         E("id: %d " % CAR_GOBLIN, "chat", after="st2", before="st2e", mn=1, premise=True, quote="S1 / S2: the goblin car is on One after both joins (a race started): the premise of the step"),
         E("id: %d " % ROOT, "chat", after="st2", before="st2e", mn=1, quote="S2: and the root"),
         here_check("st2", "S2: One stands within 3 yd of the loop's start"),
         countdown_check("m2", "S4 / D5 (item 2, FIXED: the countdown index is reset in StartRace): TWO, ONE and THE RACE HAS BEGUN are heard in this race whatever ran on the manager before "
                               "(C2 on a rows world); n/a when THREE was not heard")]
    rebook = Step("Rebook", "Rebook: Two back at Daisy, One queued, Two's join starts the race, which counts down (S1, S2, S4)", a, c, timeout=240)

    # ---- Death: Two dies in the race (E2, E3)
    a = [hold_until("trtS", 5, c="s+5: the root is over"),
         lua("TargetByName('Two', true) return 'two picked'", "FALLBACK: the bot selected for the GM lines"), w(1),
         mark("go"), say(".god off", "FALLBACK, a GM premise: Two's god mode off (the party setup turns it on, and god mode keeps a unit at 1 hp under `.die`)"), w(1), mark("goe"),
         mark("d"), say(".die", "FALLBACK, a GM premise: a racer dies (E2); the mark is the line"), w(1), lua("ClearTarget() return 'clear'"), w(3)]
    a += list_auras("ld") + gps_probe("gd") + status_read("qd", Q_GR, "50311 after the death: no credit") + [w(1), mark("dx")]
    c = [E("Mode GOD : [OFF]", "chat", after="go", before="goe", mn=1, premise=True,
           quote="Two's god mode is off before the death (`.god off` with Two selected, its reply); otherwise `.die` leaves it at 1 hp: cannot judge"),
         E("The race has ended!", "chat", after="d", within=4, premise=True, quote="E2 / E3: Daisy yells \"The race has ended!\" within 4 s of the death (a race ran: the premise of the step)"),
         F("cancelled the race!", "chat", after="d", within=4, quote="E2: no \"cancelled the race!\" yell: a dead racer ends the race with no credit and no cancel line"),
         F("id: %d " % CAR_GOBLIN, "chat", after="ld", before="gde", quote="E3: One's car is gone after the end"),
         status_check("qd", Q_GR, "INCOMPLETE", "50311 after the death (no credit)")]
    death = Step("Death", "Death: Two dies in the car: the race ends with no cancel yell and no credit (E2, E3)", a, c, timeout=180)

    steps = finish(setup, [far, rebook, death, restore_real(extra_quests=(), revive=True)])
    add("mr-real-abandon", "Mirage Raceway: the abandon paths of the real race, a far racer and a dead racer (W2, S1, S2, S4, S5, E1, E2, E3)",
        steps, 360, SETUP_WHY, EXPECT_ABANDON, real_header("mr-real-abandon") + [
            "Measures W2, S1, S2, S4, S5, E1, E2, E3 (SHEET 5.1: Setup; Far; Rebook; Death; Restore). Items judged FIXED (DECISIONS 2): item 5 (a far racer is dropped from the queue at the start, "
            "not pulled and the race cancelled: no \"cancelled the race!\" in the far step) and item 2 (the countdown shows in every race). "
            "SHEET POINTS NOT FOLLOWED: E1's \"cancelled\" yell is judged absent for the far racer (item 5 fixed), not recorded as present; the buff-cancel path of E1 is mr-test-race's. "
            "Two is moved by `.bot summon` (the bot is taken to One, `.bot stay` after it keeps it there): a `.go` moves only the GM himself. "
            "THE DEATH: the party setup gives Two god mode, which keeps it at 1 hp under `.die`; the step turns it off first (`.god off` with Two selected, a premise), and the bot's next login gives it back. "
            "WHAT THE CARD LEAVES: One at Daisy with GM off; Two revived, its quests and item taken back, out of the group, its strategies off and the bot gone; the quests and items of the race removed. About 6 min.",
        ], [Q_GT], [Q_GR, Q_NT, Q_NR, Q_RAT], party="Two")


def render(c):
    two = c.party == "Two"
    L = []
    L.append("# GENERATED by test-cases/Mirage-Raceway/mr_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Mirage-Raceway/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-event-mirage-raceway loaded. Rows run: i3 / w1, the world with the module not loaded (the rows package mr-rows, updates 870000 and 890000).")
    L.append("# Plays like a player: the clicks, the accepts, the joins, the cancel and the drive; GM only for the setup (`.gm`, `.go` to the place, the quest removals) and the reads")
    L.append("# (`.npc aiinfo`, `.quest status`, `.list auras`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    if two:
        L.append('companion = [{ name = "Two", role = "dps" }]   # the bot of the party; the Parta step brings it in and groups it')
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append('trash_why = "no hostile spawn stands on the flats near the start (SHEET 1.2); the sheep are faction 35 and no fight happens; nothing is cleared"')
    L.append('setup_reason = %s' % jstr(c.setup_why))
    if c.cid == "mr-real-abandon":
        L.append('god_off_reason = %s' % jstr("the death of the second racer, the party's bot, in the Death step (E2): the `.god off` goes to the bot selected, never to the lead; "
                                              "the party setup gives the bot god mode, which keeps it at 1 hp under `.die`"))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-event-mirage-raceway"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = %s" % ("true" if c.cid in ("mr-real-abandon", "mr-real-race") else "false"))
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "mr"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Mirage-Raceway"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for cv in ["modules/mod-event-mirage-raceway/", "sql:world.creature_template:4507,50533,50513", "sql:world.gameobject_template:1000039,1000051",
               "sql:world.quest_template:50310,50311,50312,50313,50316", "sql:world.miraclerace_checkpoint", "sql:world.miraclerace_creaturespool",
               "sql:world.miraclerace_gameobject"]:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append('dungeon = "Mirage-Raceway"')
    L.append("depends = [")
    for d in ["core:modules/mod-event-mirage-raceway/", "core:sql/database_updates/world/20261118870000_world.sql",
              "core:sql/database_updates/world/20261118890000_world.sql", "core:sql/database_updates/world/20261118990000_world.sql", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = %s' % ('["One", "Two"]' if two else '["One"]'))
    L.append("group = %s" % ("true" if two else "false"))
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
    card_test_race()
    card_real_race()
    card_real_abandon()
    for c in CARDS:
        put(os.path.join(HERE, c.cid, "card.toml"), render(c))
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
