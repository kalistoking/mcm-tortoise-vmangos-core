import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Moonwhisper-Coast/mw_cards.py"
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


# ==== Moonwhisper Coast pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "mw_floor.tsv"), "test-cases/Moonwhisper-Coast/mw_cards.py", check=CHECK_ONLY)

LEAD = "Orko"
STAR, TORGAN = "Elder Starstrider", "Torgan the Wise"
CELEB, ANCESTOR = "Moonhoof Celebrator", "Embodiment of Ancestors"
STAR_G, TORGAN_G = 2596022, 2596005
STAR_E, CELEB_E, ANC_E = 63083, 63093, 63202
STAR_AT = (8333.8, -5302.28, 46.6567)  # Starstrider's spawn 2596022 (`w0618`)
TORGAN_AT = (8315.52, -5445.09, 3.874)  # Torgan's spawn 2596005
Q_CARAVANS, QT_CARAVANS = 41970, "The Missing Caravans"
Q_CELEB, QT_CELEB, Q_PREV = 42085, "The Moonhoof Celebration", 42084
SPELL_CHANNEL = 51187
# the three caravan sites: the first is a point on the beach the module polls, the other two are the DBC triggers 5660 and 5661
P1 = (8495.28, -5853.27)
T60 = (8293.25, -5914.31)
T61 = (8366.79, -5804.49)
S1 = (8475.3, -5853.3)  # 20.0 yd west of the first caravan's point
S2 = (8305.0, -5898.0)  # 20.1 yd north-east of trigger 5660's centre
S3 = (8366.8, -5784.5)  # 20.0 yd north of trigger 5661's centre
WATCH = (8336.2, -5299.9)  # 3.4 yd north-east of Starstrider (inside the 5.56 yd click reach) on bare ground (a model's surface lies 1.5 yd south of it), east of the ring of the eight summon points (all west of him)
for (a, b, lo, hi) in [(S1, P1, 19.5, 20.5), (S2, T60, 19.5, 20.5), (S3, T61, 19.5, 20.5), (WATCH, STAR_AT, 3.0, 3.8),
                       (STAR_AT, TORGAN_AT, 140, 148)]:
    assert lo <= math.hypot(a[0] - b[0], a[1] - b[1]) <= hi, (a, b)
HOP_P1 = FLOOR.go(1, P1[0], P1[1], 0.2, "the first caravan's point: the clear's centre, 40 yd")
HOP_S1 = FLOOR.go(1, S1[0], S1[1], 0.8, "S1: the first walk-in spot, 20 yd west of the point")
HOP_T60 = FLOOR.go(1, T60[0], T60[1], 3.97, "trigger 5660's centre: the clear's centre, 30 yd")
HOP_S2 = FLOOR.go(1, S2[0], S2[1], 5.5, "S2: the second walk-in spot, 20 yd north-east of 5660's centre")
HOP_T61 = FLOOR.go(1, T61[0], T61[1], 1.5, "trigger 5661's centre: the clear's centre, 45 yd")
HOP_S3 = FLOOR.go(1, S3[0], S3[1], 3.5, "S3: the third walk-in spot, 20 yd north of 5661's centre")
HOP_WATCH = FLOOR.go(1, WATCH[0], WATCH[1], 46.58, "the watch spot: 3.4 yd north-east of Starstrider, inside a click's reach, east of the summons' ring")

CLS_STAR = ("npc_elder_starstriderAI", ["AggressorAI", "ReactorAI", "CreatureEventAI"])
FALLEN = [(62929, "the Stalker"), (62931, "the Harbingers"), (62930, "the Seers"), (63088, "Tama'an the Ruthless")]

LUA_MW = (
    "trtEv = {} trtK = nil trtE = nil trtA1 = nil trtSys = 0 "
    # the monster-line record: every yell, say and emote (the time, its kind, the speaker, the text) from the arm on; the system lines are counted (the `.gps` replies
    # are the live signal) and a `.gps` reply's X, Y, Z kept. trtK is the accept's clock, trtE the first emote of Starstrider after it, trtA1 the first say of
    # the ancestor after it. The frame is this family's own and its handler is set again on every arm.
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') end "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then trtSys = trtSys + 1 "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end return end "
    "local k = 'emote' if event == 'CHAT_MSG_MONSTER_YELL' then k = 'yell' elseif event == 'CHAT_MSG_MONSTER_SAY' then k = 'say' end "
    "local t = GetTime() local who = tostring(arg2) table.insert(trtEv, { t = t, k = k, w = who, x = tostring(arg1) }) "
    "if trtK then if k == 'emote' and not trtE and string.find(who, 'Starstrider', 1, true) then trtE = t end "
    "if k == 'say' and not trtA1 and string.find(who, 'Embodiment', 1, true) then trtA1 = t end end end) "
    "trtEv = {} trtK = nil trtE = nil trtA1 = nil trtSys = 0 return 'watch' end "
    # the lines of one kind from one speaker between lo and hi seconds after a base clock (K accept, E first emote, A first ancestor say): ok when the count is
    # within mn..mx; the count and the first line's offset are printed, the line's own text kept in the record and not judged (unverified)
    "function trtn(tag, kind, who, base, lo, hi, mn, mx) local b = nil if base == 'K' then b = trtK elseif base == 'E' then b = trtE elseif base == 'A' then b = trtA1 end "
    "if not b then return 'mw ' .. tag .. ' nobase' end local n, f = 0, nil "
    "for i = 1, table.getn(trtEv) do local e = trtEv[i] local d = e.t - b "
    "if e.k == kind and string.find(e.w, who, 1, true) and d >= lo and d <= hi then n = n + 1 if not f then f = d end end end "
    "local ok = n >= mn and (mx == nil or n <= mx) "
    "return 'mw ' .. tag .. (ok and ' ok' or ' no') .. ' n=' .. n .. ' first=' .. (f and string.format('%.1f', f) or 'none') end "
    # the record is live: system lines reached it (the `.gps` probe of a forbid window)
    "function trtlive() return 'mw live=' .. (trtSys > 0 and 'yes' or 'no') .. ' sys=' .. trtSys end "
    # a quest by its title: open / complete / failed / absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'mw q=complete' elseif d == -1 then return 'mw q=failed' end return 'mw q=open' end end return 'mw q=absent' end "
    # the quest's three objectives as the log's board has them: the finished flag of each ('mw board 1=0 2=0 3=0 ')
    "function trtbd(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then "
    "local s = 'mw board' for j = 1, 3 do local d, ty, fin = GetQuestLogLeaderBoard(j, i) s = s .. ' ' .. j .. '=' .. (fin and '1' or '0') end "
    "return s .. ' ' end end return 'mw board absent' end "
    # a unit as Orko sees it: the selected unit is the name, alive (by health: UnitIsDead reports a lying unit as dead), within 11 yd, in or out of combat
    "function trtunit(n, near) if UnitName('target') ~= n then return 'mw unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'mw unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'mw unit=far' end "
    "return 'mw unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the dialog as the client has it: which frame is shown
    "function trtfr() if GossipFrame and GossipFrame:IsVisible() then return 'mw frame=gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then return 'mw frame=quest' end return 'mw frame=none' end "
    # the title of the open quest dialog (an unverified read of benilla's quest frames)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'mw dlg=' .. tostring(t) end "
    # the accept and the turn-in by the quest's title (the gossip lists give two values per quest)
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
    "return 'mw helpers'")

GM_OFF = [say(".gm off", "Orko is a player again: the accepts, the walks, the dialogs and the turn-ins are a player's"), w(1),
          say(".gm visible on", "Orko is visible first: a unit sees Orko as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names Orko: `.quest status` / `.gps` take the server's selection, Orko")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read puts one there. Orko selects himself first (`.gps` reads the selection); a plain wait."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: Orko himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the window"), w(2)]


def hold_k(secs, mk=None, every=0.25, extra=45):
    """Hold the step until `secs` seconds after the accept's clock trtK (a rows world that never set it stops at the bound)."""
    return until("return trtK ~= nil and GetTime() - trtK >= %g" % secs, every=every, mx=int((secs + extra) / every), mk=mk,
                 c="Orko stands; the step holds until %g s after the accept (the Lua clock trtK, set at the accept)" % secs)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    return A({"click": guid}, c)


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


def hop(guid, name, why):
    return [say(".go creature %d" % guid, "FALLBACK, setup: the hop to %s (%s)" % (name, why)), w(8)]


def here(tag, x, y, z, near, why):
    """Orko's own place after a hop or a walk: the `.gps` reads the selection, so Orko selects himself first. 'mw <tag> ok' when within `near` yd (2D)
    and |dz| < 3 of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "Orko's own place: the `.gps` reads the selection, Orko"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: Orko's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'mw %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'mw %s ok ' .. t end return 'mw %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("mw %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: Orko selects himself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def status_check(tag, qid, state, text, premise=False):
    return E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=premise, quote=text)


def aiinfo_read(tag, what):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI, `CreatureAISelector.cpp:37-95`) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def unit_premise(tag, name, why):
    return E("mw unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive (by health), within 11 yd of Orko and out of combat (%s); otherwise a pull or a corpse is there and the card cannot be judged" % (name, why))


def pick_read(tag, name, what):
    return [pick(name, every=0.5, mx=16), w(0.5)] + lread(tag, "return trtunit('%s', true)" % esc(name), what)


ROWS_NOTE = "the core default by permit (`ai_name` '', `w0618:13626-13630`), AggressorAI expected (lab point 7)"

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-moonwhisper-coast loaded: the player update hook that credits the first caravan, the "
    "area trigger script of 5660 and 5661, Elder Starstrider's event AI and his quest-accept hook of 42085) and on a rows world (rows run: i3 / w1, the module not "
    "loaded: the rows update 20261114230000, SHEET 8.2 R1, in `depends`, credits the three caravans by a map player script and area trigger scripts and plays the celebration "
    "from 42085's `quest_start_scripts`); the delta 20261117010000, also in `depends`, gives 42085 `SpecialFlags` 2 on every world (so it completes at the event's end, not at the accept) and the rows the end credit, so no step carries `expect_fail`: every judged step is expected green on both modes. The world picks the mode; the card neither cleans nor switches it, and the Setup records Starstrider's AI class as the "
    "world proof (W2). Lead faction: Orko (Horde), alone, no bots: 41970 and 42085 are Horde quests (RequiredRaces 434), Torgan and Starstrider are Thunder Bluff's "
    "(faction 104, hostile to the Alliance); trt refuses a second Horde character today and neither card needs one. God mode keeps Orko alive. Quote keys: mw = "
    "modules/mod-zone-moonwhisper-coast/src/moonwhisper_coast.cpp, ldr = its loader, w0507 = sql/database_updates/world/20260507165648_world.sql, w0510 = "
    "sql/database_updates/world/20260510092659_world.sql, w0618 = sql/database_updates/world/20260618114919_world.sql, at = "
    "sql/database_updates/world/20260513084003_world.sql, sat = sql/database_updates/world/20260915075403_world.sql, rel = "
    "sql/database_updates/world/20260507184157_world.sql; the rows of SHEET 1 (W, CV, CE, D) are cited in the quotes. Setup is the shortest legal way to the subject: "
    "GM on, god mode, the hops, the same-level premise, the AI read and the quest premises; the accepts, the walks into the sites, the dialogs, the watch of the event "
    "and the turn-ins are a player's, GM off (the clears, the GM passes and the hops between the sites are a GM's, then GM off and 2 s before anything is read: a GM is "
    "sent what a player is not, and the client drops it at the next visibility pass; the module and the rows both skip a GM's credit). A quest's server state is read "
    "by `.quest status` (never `.quest complete`), the quest log's board beside it; the texts as benilla shows them (the board lines, the quest titles, the speakers' "
    "lines) are unverified until a first run: the lines are judged by their kind (yell, say, emote) and speaker, and their text is recorded. Every window hangs on a "
    "mark set inside its own step, and a window that must reach into the step after it is held open by its own step. Do not run between 02:00 and 03:00: event 152 "
    "makes map-0 console errors. The two cards play Orko one after the other on a world, in either order.")
SETUP_WHY_CARAVANS = ("the fixed cost of a run: one hop to Starstrider for the AI read (W2, 144 yd north of Torgan, so a second hop), one to Torgan for his dialog, "
                      "god mode and the premises")
SETUP_WHY_CELEB = "the fixed cost of a run: one hop to Starstrider (no game_tele names the hill), a 3.4 yd step to the watch spot east of the summons' ring and inside a click's reach (5.56 yd: the accept and the turn-in are clicks), god mode, his AI read as the world proof and the premises"
TRASH_WHY_CARAVANS = ("the Fallen Ones of the three sites are faction 51, hostile to every player, and a level 60 pulls from about 23 yd, so each site is cleared in its own step "
                      "under .gm on by one `.aoedamage 10000 <r>` from the site's centre before Orko goes to the walk-in spot 20 yd off: the first caravan r 40 "
                      "(2595941, 2595942, 2595939), trigger 5660 r 30 (2595937, 2595935, 2595936; the elekk 2594957 at 40.8 yd is left), trigger 5661 r 45 (2593963, "
                      "Tama'an 2596004, the four Seers and the three Harbingers out to 43.2 yd); the deaths are read on the wire (at least 3, 3 and 8) and they respawn "
                      "after 300 s, longer than any site's stay")
TRASH_WHY_CELEB = ("nothing hostile stands within 100 yd of Starstrider: the village and the summons are faction 104 / 105 (celebrators, Ortak, Erna, Moonhoof Defenders), "
                   "friendly to Orko")


def deaths(tag, entries, n, why):
    """The clear's premise: at least n hostile deaths on the wire between the `.aoedamage` and 2 s after it (one hp line each, counted per unit)."""
    first, rest = entries[0], entries[1:]
    return E("hp- %d 0/" % first, "wire", any_=["hp- %d 0/" % e for e in rest] or None, after=tag, before=tag + "e", mn=n, per_unit=True, premise=True,
             quote="the clear: at least %d of %s die to the `.aoedamage` (%s); otherwise a hostile is left standing and the walk-in may pull it, and the card cannot be judged" % (n, why, "the wire's `hp- <entry> 0/` lines, one per unit"))


def clear(tag, hop_cmd, radius, centre_why):
    return [say(".gm on", "FALLBACK, a GM's hop and clear"), w(1), say(hop_cmd, "FALLBACK, the hop to %s (a level 60 pulls from about 23 yd, so the clear comes first)" % centre_why), w(6),
            mark(tag), say(".aoedamage 10000 %d" % radius, "FALLBACK, the trash: every hostile within %d yd of the site's centre dies" % radius), w(2), mark(tag + "e")]


def polls(prefix, n, code):
    """n board reads, 1 s apart: the window of a credit hangs on the mark before the walk and ends on the last read's end mark."""
    acts = []
    for i in range(n):
        acts += lread("%s%d" % (prefix, i), code, "the quest log's board, read %d" % (i + 1))
    return acts


def trigger_read(tag, what):
    return [mark(tag), say(".trigger active", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


BOARD = "return trtbd('%s')" % QT_CARAVANS


# ---------------------------------------------------------------------------------------------------------------------------------------- mw-caravans
def card_caravans():
    # Setup: Starstrider for W2, then Torgan.
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_MW, "the card's Lua helpers: the monster-line record, the quest log and its board, the dialogs"),
            lua("return trtwatch()", "the monster-line record is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += hop(STAR_G, "Elder Starstrider on the hill", "W2 is read on him; no game_tele names the place")
    acts += here("sp", STAR_AT[0], STAR_AT[1], STAR_AT[2], 15, "the place read after the hop: Orko on Starstrider's level, within reach")
    acts += pick_read("v0", STAR, "Starstrider: alive, within 11 yd of Orko, out of combat")
    acts += aiinfo_read("ai", "the selected Starstrider")
    acts += hop(TORGAN_G, "Torgan the Wise in Moonhoof Village", "41970's giver and ender, 144 yd south of Starstrider")
    acts += here("tp", TORGAN_AT[0], TORGAN_AT[1], TORGAN_AT[2], 15, "the place read after the hop: Orko on Torgan's level, within reach")
    acts += pick_read("v1", TORGAN, "Torgan: alive, within 11 yd of Orko, out of combat")
    acts += status_read("q0", Q_CARAVANS, "the quest before the accept (NONE: the setup list gave it absent)")
    acts += [NO_TARGET, w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put Orko on Starstrider's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 2596022 (`.go creature`, `w0618`); otherwise cannot judge"),
           unit_premise("v0", STAR, "faction 104, Thunder Bluff's, `w0510:2088`")]
    chk += aiinfo_checks("ai", CLS_STAR, "Elder Starstrider", ROWS_NOTE)
    chk += [here_check("tp", "same-level: the hop put Orko on Torgan's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 2596005 (`.go creature`, `w0618`); otherwise cannot judge"),
            unit_premise("v1", TORGAN, "faction 104, `w0510:2092`"),
            status_check("q0", Q_CARAVANS, "NONE", "41970 is not in the log before the accept: the server holds it as NONE (`Commands.cpp:4276`, the setup list gave it absent); otherwise cannot judge", premise=True),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, a hop to Starstrider (W2) and one to Torgan, 41970 not taken", acts, chk, control=True)

    # Accept (CV1): Torgan's own dialog.
    acts = [pick(TORGAN, every=0.5, mx=16), w(0.5), click(TORGAN_G, "the player's click on Torgan opens his dialog (41970's giver, `rel`; he has a gossip menu, `w0624`)"), w(1)]
    acts += lread("gf", "return trtfr()", "the dialog as the client has it: which frame")
    acts += lread("da", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("return trtaccept('%s') == 'accepted'" % QT_CARAVANS, every=2, mx=12, mk="t",
                   c="the player presses Accept on 41970 \"The Missing Caravans\" (mark t); the accept has no hook, the module is not in it"), w(1.5)]
    acts += lread("qa", "return trtq('%s')" % QT_CARAVANS, "the quest log's 41970 after the accept")
    acts += lread("bd", BOARD, "CV1: the quest log's board after the accept (three objectives, none finished)")
    acts += status_read("qs", Q_CARAVANS, "CV1: the quest as the server holds it after the accept (INCOMPLETE)")
    chk = [E("mw frame=gossip", "lua", any_=["mw frame=quest"], after="gf", before="gfe", mn=1, premise=True,
             quote="CV1: Torgan's click opens a dialog (a gossip window, he has a menu, `w0624:398-433`; the quest frame is accepted too: the frame kind is benilla's, unverified); "
                   "otherwise there is nothing to accept from and the card cannot be judged"),
           E("mw q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="41970 is in the quest log and neither complete nor failed after the accept (`w0507:724`, MinLevel 50, Horde); otherwise the accept did not happen and the card cannot be judged"),
           E("mw board 1=0 2=0 3=0 ", "lua", after="bd", before="bde", mn=1, premise=True,
             quote="CV1: the board holds the three objectives \"First / Second / Third Caravan Investigated\" (`w0507:724`; the texts unverified), none finished; otherwise the Sites cannot be judged"),
           status_check("qs", Q_CARAVANS, "INCOMPLETE", "CV1: the server holds 41970 as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`): the premise of the Sites", premise=True)]
    s_acc = Step("Accept", "Orko accepts 41970 through Torgan's dialog: three objectives, none finished (CV1)", acts, chk, timeout=90)

    # Site 1 (CV2, CV3).
    acts = clear("c1", HOP_P1, 40, "the first caravan's point")
    acts += [say(HOP_S1, "FALLBACK, setup of the step: the hop to S1, 20 yd west of the point"), w(6)]
    acts += here("s1p", S1[0], S1[1], 0.8, 8, "the place read after the hop: Orko at the walk-in spot S1")
    acts += [mark("g1"), walk(P1[0], P1[1], "CV3: Orko walks from S1 onto the first caravan's point, GM on (on foot): the module and the tick skip a GM"), w(3)]
    acts += here("g1p", P1[0], P1[1], 0.2, 4, "the place read at the stop: Orko stands on the point (within 4 yd of it)")
    acts += lread("gb", BOARD, "CV3: the board at the stop + 3 s or later, GM on (the first objective still open)")
    acts += [walk(S1[0], S1[1], "Orko walks back to S1"), w(0.5)] + list(GM_OFF)
    acts += [mark("w1"), walk(P1[0], P1[1], "CV2: Orko walks from S1 onto the point as a player (GM off, alive, on foot): the first caravan's credit")]
    acts += polls("b1", 4, BOARD)
    acts += status_read("s1q", Q_CARAVANS, "CV2: the quest as the server holds it after the first credit (INCOMPLETE: two objectives open)")
    chk = [deaths("c1", [62929, 62931], 3, "the Stalker 2595941 and the Harbingers 2595942 and 2595939 within 40 yd (2595942 wanders 5 yd at 31.4 yd)"),
           here_check("s1p", "same-level: the hop put Orko at S1, 20 yd from the point (within 8 yd of it, |dz| < 3); otherwise cannot judge"),
           here_check("g1p", "same-level: the GM pass stands on the point (within 4 yd, |dz| < 3), inside the module's 5 yd circle; otherwise the pass proves nothing and cannot be judged"),
           E("mw board 1=0 ", "lua", after="gb", before="gbe", mn=1,
             quote="CV3: under `.gm on` the first caravan gives no credit (`mw:445`, the player update hook returns for a GM): the board's first objective is not finished at the stop + 3 s; "
                   "R1's flag 0x2 (the tick skips a GM) the same"),
           E("mw board 1=1 ", "lua", after="w1", before="b13e", mn=1,
             quote="CV2: a living non-GM player with 41970 incomplete within 5 yd (2D) of (8495.28, -5853.27) and 5 yd of height gets credit 51691 (`mw:438-460`): the board's first "
                   "objective is finished in the walk from S1 onto the point (w1 .. the last read, the credit comes while the stop is reached); D1: on rows nothing watches the point (R1)"),
           E("mw board 1=1 2=0 3=0 ", "lua", after="w1", before="b13e", mn=1,
             quote="CV2: and only the first: the other two objectives are open (the credit is 51691 alone)"),
           status_check("s1q", Q_CARAVANS, "INCOMPLETE", "CV2: the server still holds 41970 as INCOMPLETE after the first credit (`.quest status`, `Commands.cpp:4276`): two objectives are open")]
    s_s1 = Step("Site 1", "Orko walks onto the first caravan's point with GM on (no credit), then as a player (credit 1) (CV2, CV3)", acts, chk, timeout=200)

    # Site 2 (CV7).
    acts = clear("c2", HOP_T60, 30, "trigger 5660's centre")
    acts += [say(HOP_S2, "FALLBACK, setup of the step: the hop to S2, 20 yd north-east of 5660's centre"), w(6)]
    acts += here("s2p", S2[0], S2[1], 5.5, 8, "the place read after the hop: Orko at the walk-in spot S2") + list(GM_OFF)
    acts += [mark("w2"), walk(T60[0], T60[1], "CV7: Orko walks from S2 into trigger 5660's volume to its centre as a player (GM off, alive, on foot): the client sends the trigger once on entry")]
    acts += trigger_read("ta", "the server's own read: the trigger volumes Orko stands in") + polls("b2", 4, BOARD)
    acts += status_read("s2q", Q_CARAVANS, "CV7: the quest as the server holds it after the second credit (INCOMPLETE)")
    chk = [deaths("c2", [62931], 3, "the Harbingers 2595937, 2595935 and 2595936 within 30 yd; the elekk 2594957 at 40.8 yd is left"),
           here_check("s2p", "same-level: the hop put Orko at S2, 20 yd from trigger 5660's centre (within 8 yd, |dz| < 3); otherwise cannot judge"),
           E("Trigger 5660", "chat", after="ta", before="tae", mn=1, premise=True,
             quote="CV7's premise: `.trigger active` lists 5660 while Orko stands at its centre (`Commands.cpp:8935-8960`, the server sees him inside its 5 yd radius, `at:347`); otherwise the trigger never "
                   "reached the server's volume and the card cannot be judged"),
           E("mw board 1=1 2=1 3=0 ", "lua", after="w2", before="b23e", mn=1,
             quote="CV7: trigger 5660 gives credit 51692 (`mw:477-479`, the script returns true): the board's second objective is finished from the walk's start to the last read, the first still "
                   "finished, the third open; D2: on rows the trigger finds no script and no generic row (R1)"),
           status_check("s2q", Q_CARAVANS, "INCOMPLETE", "CV7: the server still holds 41970 as INCOMPLETE after the second credit (`.quest status`, `Commands.cpp:4276`)")]
    s_s2 = Step("Site 2", "Orko walks into trigger 5660 as a player: the second caravan's credit (CV7)", acts, chk, timeout=200)

    # Site 3 (CV8, CV9, CV12).
    acts = clear("c3", HOP_T61, 45, "trigger 5661's centre")
    acts += [say(HOP_S3, "FALLBACK, setup of the step: the hop to S3, 20 yd north of 5661's centre"), w(6)]
    acts += here("s3p", S3[0], S3[1], 3.5, 8, "the place read after the hop: Orko at the walk-in spot S3")
    acts += [mark("g3"), walk(T61[0], T61[1], "CV9: Orko walks from S3 into trigger 5661's volume to its centre, GM on (on foot): the trigger script returns false for a GM"), w(3)]
    acts += trigger_read("tg", "the server's own read: Orko stands inside 5661's volume under GM") + lread("gb3", BOARD, "CV9: the board at the stop + 3 s or later, GM on (the third objective still open)")
    acts += [walk(S3[0], S3[1], "Orko walks back to S3, outside the volume: the client's latch re-arms only after leaving"), w(0.5)] + list(GM_OFF)
    acts += [mark("w3"), walk(T61[0], T61[1], "CV8: Orko walks from S3 into trigger 5661's volume to its centre as a player (GM off, alive, on foot)")]
    acts += trigger_read("tp3", "the server's own read: Orko stands inside 5661's volume") + polls("b3", 4, BOARD)
    acts += status_read("s3q", Q_CARAVANS, "CV12: the quest as the server holds it after the third credit (COMPLETE)")
    acts += lread("qc", "return trtq('%s')" % QT_CARAVANS, "CV12: the quest log's complete flag")
    chk = [deaths("c3", [62931, 62930, 63088], 8, "the Harbinger 2593963, Tama'an 2596004, the four Seers and the three Harbingers within 45 yd"),
           here_check("s3p", "same-level: the hop put Orko at S3, 20 yd from trigger 5661's centre (within 8 yd, |dz| < 3); otherwise cannot judge"),
           E("Trigger 5661", "chat", after="tg", before="tge", mn=1, premise=True,
             quote="CV9's premise: `.trigger active` lists 5661 while Orko stands at its centre under GM (the server sees him inside, `Commands.cpp:8935-8960`); otherwise the pass proves nothing and cannot be judged"),
           E("mw board 1=1 2=1 3=0 ", "lua", after="gb3", before="gb3e", mn=1,
             quote="CV9: under `.gm on` trigger 5661 gives no credit (`mw:469-470`, false for a GM, so the core's generic rows run next and find none): the board's third objective is "
                   "not finished at the stop + 3 s, the first two finished; R1's flag 0x2 the same"),
           E("Trigger 5661", "chat", after="tp3", before="tp3e", mn=1, premise=True,
             quote="CV8's premise: `.trigger active` lists 5661 while Orko stands at its centre as a player; otherwise the trigger never reached the server's volume and the card cannot be judged"),
           E("mw board 1=1 2=1 3=1 ", "lua", after="w3", before="b33e", mn=1,
             quote="CV8: trigger 5661 gives credit 51693 (`mw:480-482`): the board's third objective is finished from the walk's start to the last read; D2: on rows no script, no generic row (R1)"),
           status_check("s3q", Q_CARAVANS, "COMPLETE", "CV12: the three credits complete 41970 (`w0507:724`, `ReqCreatureOrGOId` 51691-51693): `.quest status` says \"[COMPLETE]\" after the third; D1, D2: on rows never"),
           E("mw q=complete", "lua", after="qc", before="qce", mn=1, quote="CV12: and the quest log's complete flag is set; D1, D2")]
    s_s3 = Step("Site 3", "Orko walks into trigger 5661 with GM on (no credit), then as a player: the third credit, 41970 complete (CV8, CV9, CV12)", acts, chk, timeout=240)

    # Turn-in (CV13).
    acts = status_read("tq", Q_CARAVANS, "CV13's premise: 41970 is COMPLETE before the turn-in")
    acts += [say(".gm on", "FALLBACK, a GM's hop back to Torgan"), w(1)] + hop(TORGAN_G, "Torgan the Wise", "the ender of 41970, 360-470 yd from the sites") + list(GM_OFF)
    acts += pick_read("vt", TORGAN, "Torgan: alive, within 11 yd of Orko, out of combat")
    acts += [click(TORGAN_G, "the player's click on Torgan opens his dialog (41970's ender, `rel:5833`)"), w(1)]
    acts += lread("gt", "return trtfr()", "the dialog as the client has it: which frame")
    acts += [until("return trtturnin('%s') == 'reward'" % QT_CARAVANS, every=2, mx=12, mk="r",
                   c="the player works the dialog of 41970 to its reward and takes it (the quest has no choice items: `GetQuestReward(1)`, lab point 1)"), w(2)]
    acts += status_read("rs", Q_CARAVANS, "CV13: the quest as the server holds it after the turn-in (rewarded)")
    chk = [status_check("tq", Q_CARAVANS, "COMPLETE", "CV12 as the premise: 41970 is COMPLETE after the third credit; otherwise there is nothing to turn in (rows: the credits never come) and the step cannot be judged", premise=True),
           unit_premise("vt", TORGAN, "faction 104, friendly to the Horde"),
           E("mw frame=gossip", "lua", any_=["mw frame=quest"], after="gt", before="gte", mn=1, premise=True,
             quote="CV13's premise: Torgan's click opens a dialog (the frame kind is benilla's, unverified); otherwise the turn-in cannot be played"),
           E("Rewarded: Yes", "chat", after="rs", before="rse", mn=1,
             quote="CV13: Torgan ends 41970 once it is complete (`rel:5833`, the core's turn-in): `.quest status 41970` says \"Rewarded: Yes\" after the reward; on rows the quest never completes (D1, D2), "
                   "so the premise above fails and the step is cannot judge")]
    s_turn = Step("Turn-in", "Orko turns 41970 in at Torgan: rewarded (CV13)", acts, chk, timeout=150)

    # Clean.
    acts = [say(".gm on", "FALLBACK, cleanup: GM again; nothing to undo, the setup list drops 41970 before the next run and the cleared Fallen Ones come back after 300 s by themselves"), w(1)]
    s_clean = Step("Clean", "Cleanup (not judged): GM again; the setup list drops 41970 before the next run", acts, [], timeout=60)

    steps = finish(setup, [s_acc, s_s1, s_s2, s_s3, s_turn, s_clean])
    add("mw-caravans", "The-Missing-Caravans",
        "Moonwhisper Coast: Orko takes The Missing Caravans from Torgan and walks into the three sites: the module credits the first caravan's point and the two triggers, "
        "and the GM passes give nothing (W2, CV2, CV3, CV7-CV9, CV12, CV13)",
        steps, 260, SETUP_WHY_CARAVANS, TRASH_WHY_CARAVANS, {}, {"quests_absent": [Q_CARAVANS]}, [
            "Measures W2, CV1, CV2, CV3, CV7, CV8, CV9, CV12, CV13 (SHEET 5: Setup, Accept, Site 1, Site 2, Site 3, Turn-in, Clean; Torgan 2596005, Starstrider 2596022 for the AI read, "
            "the three sites). FALLBACKs: the hops, god mode, the clears (`.aoedamage`), the reads (`.npc aiinfo`, `.quest status`, `.gps`, `.trigger active`). The accept, the walks into the "
            "sites and the turn-in are a player's; the two GM passes (CV3, CV9) are a GM's on purpose. "
            "KNOWN FAILS: none (the rows updates 20261114230000, R1, and 20261117010000 are in `depends`)."
            " SHEET points followed in other words: each clear is hopped to the site's own centre first (the SHEET's `.aoedamage` from the walk-in spot would miss the "
            "far spawns: 2595939 stands 32 yd from the first caravan's point, 50 yd from S1), then Orko hops to the walk-in spot; the credit windows hang on the walk's mark and end on the "
            "last board read (the walk's length is open), not on w + 8; the trigger premises are read with `.trigger active` and a plain wait (no reply text is certain on a world "
            "without the template rows). Module defects (SHEET 8.2) are recorded, not expect-failed. About 4.5 min. RERUN: the cleared Fallen Ones come back after 300 s. Not covered: "
            "CV4, CV5, CV6, CV10, CV11, CV14 (SHEET 3)."],
        depends=["core:modules/mod-zone-moonwhisper-coast/", "rows:20261114230000", "rows:20261117010000", "trt:crates/trt/"], trash="clear")


# ---------------------------------------------------------------------------------------------------------------------------------------- mw-celebration
def card_celebration():
    # Setup: Starstrider, the watch spot.
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_MW, "the card's Lua helpers: the monster-line record, the quest log, the dialogs"),
            lua("return trtwatch()", "the monster-line record is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += hop(STAR_G, "Elder Starstrider on the hill", "the subject; no game_tele names the place")
    acts += [say(HOP_WATCH, "FALLBACK, setup: Orko steps to the watch spot, 3.4 yd north-east of Starstrider, east of the ring of the summon points and inside a click's reach"), w(4)]
    acts += here("sp", STAR_AT[0], STAR_AT[1], STAR_AT[2], 5, "the place read after the hop: Orko on Starstrider's level, within 5 yd of his spawn (a click reaches 5.56 yd)")
    acts += pick_read("v0", STAR, "Starstrider: alive, within 11 yd of Orko, out of combat")
    acts += aiinfo_read("ai", "the selected Starstrider")
    acts += status_read("qp", Q_PREV, "the quest before it (rewarded: the setup list gave it)")
    acts += status_read("q0", Q_CELEB, "the quest before the accept (NONE: the setup list gave it absent)")
    acts += [NO_TARGET, w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hops put Orko on Starstrider's level (|dz| < 3 yd) within 5 yd (2D) of his spawn 2596022 (`.go creature`, `w0618`; a click reaches 5.56 yd, so the accept and the turn-in clicks need it); otherwise cannot judge"),
           unit_premise("v0", STAR, "faction 104, Thunder Bluff's, `w0510:2088`; not in an event")]
    chk += aiinfo_checks("ai", CLS_STAR, "Elder Starstrider", ROWS_NOTE)
    chk += [F("seen %d " % ANC_E, "wire", after="s0", before="su", premise=True,
              quote="no event is running: no Embodiment of Ancestors 63202 is seen from the Setup's start to its end (the ancestor exists only during the event, `mw:238-248`); otherwise an earlier "
                    "accept's event is not over and the card cannot be judged"),
            E("Rewarded: Yes", "chat", after="qp", before="qpe", mn=1, premise=True,
              quote="42084 is rewarded (`q0604:234`, 42085's previous quest, the setup list gave it); otherwise the offer is not made and the card cannot be judged"),
            status_check("q0", Q_CELEB, "NONE", "42085 is not in the log before the accept: the server holds it as NONE (`Commands.cpp:4276`); otherwise cannot judge", premise=True),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, a hop to Starstrider and a step to the watch spot, W2, 42084 rewarded and 42085 not taken", acts, chk, control=True)

    # Accept: the dialog, the accept (k), the first 6 s and the event's first 31 s. One step: a window hangs on a mark of its own step.
    acts = [lua("return trtwatch()", "the monster-line record is armed afresh at the accept (no earlier run's line, no clock is left)"),
            pick(STAR, every=0.5, mx=16), w(0.5), click(STAR_G, "the player's click on Starstrider opens his dialog (42085's giver, `rel`; text 6308301, recorded only, CE1)"), w(1)]
    acts += lread("gf", "return trtfr()", "the dialog as the client has it: which frame")
    acts += lread("da", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtK = GetTime() end return r == 'accepted'" % QT_CELEB, every=2, mx=12, mk="k",
                   c="the player presses Accept on 42085 \"The Moonhoof Celebration\" (mark k, the clock trtK): the module's hook starts the event"), w(0.1)]
    # CE16 at k + 1: the quest's state at the accept (incomplete until the event's end)
    acts += [hold_k(1.0, extra=20), SELF, w(0.2), mark("qs"), say(".quest status %d" % Q_CELEB, "FALLBACK, a GM read: CE16, the quest at k + 1 (incomplete: it completes at the event's end)"), w(1.0), mark("qse"), NO_TARGET]
    # CE3 at k + 3: the server's read of his npc flags (a click on a unit with no flag is a click error that stops the run, so no click here)
    acts += [hold_k(3.0, extra=20), pick(STAR, every=0.5, mx=16), w(0.3),
             mark("ni"), say(".npc info", "FALLBACK, a GM read: CE3, Starstrider's npc flags at k + 3 (the selection)"), w(1.5), mark("nie"), NO_TARGET]
    acts += gps_probe("gp") + [mark("gpe")]
    acts += [hold_k(31.0, mk="k31", extra=40), A({"shot": "k31"}, "CE5-CE9: a shot at k + 31, eyes only")]
    acts += lread("em", "return trtn('em', 'emote', 'Elder Starstrider', 'K', 0, 17, 1)", "CE7: Starstrider's monster emote in k .. k + 17 (kind and speaker; the text recorded)", wait=0.6)
    acts += lread("cs", "return trtn('cs', 'say', 'Moonhoof Celebrator', 'K', 9, 30, 3)", "CE10: at least three says from a Moonhoof Celebrator in k + 9 .. k + 30", wait=0.6)
    acts += lread("a1", "return trtn('a1', 'say', 'Embodiment of Ancestors', 'K', 12, 30, 1)", "CE11: the ancestor's first say in k + 12 .. k + 30", wait=0.6)
    acts += lread("ye", "return trtn('ye', 'yell', 'Elder Starstrider', 'K', -1, 6, 1, 1)", "CE2 / CE22: Starstrider's yells in the first 6 s: exactly one (kind and speaker; the text recorded)", wait=0.6)
    acts += lread("lv", "return trtlive()", "the record is live: system lines reached it (the `.gps` probe's reply is one)", wait=0.6)
    chk = [E("mw frame=gossip", "lua", any_=["mw frame=quest"], after="gf", before="gfe", mn=1, premise=True,
             quote="CE1: Starstrider's click opens a dialog (a gossip window, `w0624:397-433`; his text 6308301 is recorded only; the frame kind is benilla's, unverified); otherwise there is "
                   "nothing to accept from and the card cannot be judged"),
           E("Quest ID: %d - [" % Q_CELEB, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="for CE16: `.quest status 42085` at k + 1 answers (a chat line inside the window); otherwise the state read proves nothing"),
           status_check("qs", Q_CELEB, "INCOMPLETE",
                        "CE16: 42085 is not complete at the accept: `.quest status 42085` at k + 1 says \"[INCOMPLETE]\" (42085 has no objectives; with `SpecialFlags` 2, update 20261117010000 on every "
                        "world, the core does not complete it at the accept, `QuestHandler.cpp:189-190`; it waits for the event's end, CE17)"),
           E("mw ye ok", "lua", after="ye", before="yee", mn=1,
             quote="CE2: accepting 42085 starts the event and Starstrider yells (`mw:427-436`, `mw:142`, text 2593100 \"Gather Moonhoof, we are about to begin\", chat type 1): a monster YELL from "
                   "\"Elder Starstrider\" within 6 s of the accept, exactly one (CE22 below); the text is recorded, not judged; D5: on rows the `StartScript` 42085 has no row (R1)"),
           E("mw live=yes", "lua", after="lv", before="lve", mn=1, premise=True,
             quote="CE22's premise: the monster-line record is live (the `.gps` reply inside the window reached it, so silence is a measured silence); otherwise the yell count proves nothing"),
           E("Entry: %d." % STAR_E, "chat", after="ni", before="nie", mn=1, premise=True,
             quote="CE3's premise: the `.npc info` at k + 3 reads Starstrider (\"Entry: %d.\"); otherwise the flags read is not his and CE3 cannot be judged" % STAR_E),
           E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1,
             quote="CE3: during the event his npc flags are 0 (`mw:140`, `mw:368`), so a player's click opens no dialog: `.npc info` at k + 3 says \"npcFlags: 0.\" (the server's read; a "
                   "click on a unit with no npc flag is a click error that stops the run, so the card does not click); D9: on rows the flags are never removed (R1)"),
           E("mw em ok", "lua", after="em", before="eme", mn=1,
             quote="CE7: after the eighth summon he emotes (`mw:229`, text 2593101 \"%s prepares for the celebration\", chat type 2): a monster EMOTE from \"Elder Starstrider\" in k .. k + 17 "
                   "(the sheet's e is k + D, D 0-15 s; text recorded); D5, D6"),
           E("mw cs ok", "lua", after="cs", before="cse", mn=1,
             quote="CE10: three celebrator lines one second apart, each a random one of 2593102-2593104 by a random summoned celebrator (`mw:259-266`): at least three monster SAYs from "
                   "\"Moonhoof Celebrator\" in k + 9 .. k + 30 (the speaker only, D7; the texts recorded); D5"),
           E("mw a1 ok", "lua", after="a1", before="a1e", mn=1,
             quote="CE11: the ancestor's first line 2593105 comes 13 s after the emote (`mw:268-301`): a monster SAY from \"Embodiment of Ancestors\" in k + 12 .. k + 30 (the clock of the later "
                   "windows, a1); D5"),
           E("seen %d " % CELEB_E, "wire", after="k", within=17, mn=8, per_unit=True,
             quote="CE5: eight Moonhoof Celebrators appear at the eight points over 0-15 s (`mw:146`, `mw:210-236`): eight new `seen %d ` of eight distinct guids in k .. k + 17 (the nine static ones "
                   "were seen at the hop, before k); D5, D6" % CELEB_E),
           E("seen %d " % ANC_E, "wire", after="k+7", within=19, mn=1,
             quote="CE8: the Embodiment of Ancestors appears 8 s after the emote (`mw:238-248`): `seen %d ` in k + 7 .. k + 26; D5" % ANC_E),
           E("spell %d by %d" % (SPELL_CHANNEL, STAR_E), "wire", any_=["start %d by %d" % (SPELL_CHANNEL, STAR_E)], after="k+8", within=19, mn=1,
             quote="CE9: Starstrider channels Targeted Arcane Channeling on the ancestor (`mw:250-257`, spell %d, a channeled dummy aura): wire `spell %d by %d` or `start %d by %d` in k + 8 .. k + 27; D5"
                   % (SPELL_CHANNEL, SPELL_CHANNEL, STAR_E, SPELL_CHANNEL, STAR_E)),
           EYES("k31", "CE5-CE9: a shot at k + 31: the celebrators stand in their ring and the ancestor is there, the beam on it (the channel beam is not in a log)")]
    s_acc = Step("Accept", "Orko accepts 42085 through Starstrider's dialog: the quest is not yet complete, he yells, his dialog is shut, eight celebrators appear, the emote, the ancestor, the channel, the celebrators' and the ancestor's first lines (CE2, CE3, CE5, CE7-CE11, CE16, CE22)",
                 acts, chk, timeout=140)

    # Farewell: the ancestor's lines, the bow, the despawns (CE11, CE13, CE14).
    # f0 = k + 45: Accept ends at about k + 35 .. k + 38, so the anchor lies after that, and its lag is read at once
    acts = [hold_k(45.0, mk="f0", extra=60)]
    acts += lread("fl", "if trtK and GetTime() - trtK <= 46.5 then return 'mw f0 ok' end return 'mw f0 late'", "the anchor's lag: f0 within 1.5 s of k + 45", wait=0.5)
    # the shots wait on a1; without the ancestor's first line (a rows world) they fall back to a1's latest time, k + 28
    acts += [until("return (trtA1 ~= nil and GetTime() - trtA1 >= 50) or (trtA1 == nil and trtK ~= nil and GetTime() - trtK >= 78)", every=0.5, mx=300, mk="y1",
                   c="Orko stands until the ancestor's first line + 50 s (no line: k + 78): a shot"), A({"shot": "y1"}, "the ancestor at about a1 + 50, eyes only")]
    acts += [until("return (trtA1 ~= nil and GetTime() - trtA1 >= 106) or (trtA1 == nil and trtK ~= nil and GetTime() - trtK >= 134)", every=0.5, mx=300, mk="y2",
                   c="and to a1 + 106, after the bow (no line: k + 134): a shot"), A({"shot": "y2"}, "the ancestor's bow at about a1 + 106, eyes only")]
    acts += [hold_k(137.0, extra=60)]
    acts += lread("tr", "return trtn('tr', 'emote', 'Embodiment of Ancestors', 'A', 19, 22, 1)", "CE11: the ancestor's emote (\"begins to shed a tear\") in a1 + 19 .. a1 + 22", wait=0.6)
    acts += lread("ls", "return trtn('ls', 'say', 'Embodiment of Ancestors', 'A', 97, 100, 1)", "CE11: the ancestor's last say (\"May our blessing ...\") in a1 + 97 .. a1 + 100", wait=0.6)
    acts += lread("nn", "return trtn('nn', 'say', 'Embodiment of Ancestors', 'A', -1, 100, 9, 9)", "CE11: nine says from the ancestor in a1 - 1 .. a1 + 100 (ten lines, one of them the emote)", wait=0.6)
    acts += [hold_k(160.0, mk="f160", extra=60)]
    chk = [E("mw f0 ok", "lua", after="fl", before="fle", mn=1, premise=True,
             quote="the anchor f0 is k + 45 within 1.5 s (the Lua clock trtK); otherwise the despawn windows in f0 are shifted and the step cannot be judged"),
           E("mw tr ok", "lua", after="tr", before="tre", mn=1,
            quote="CE11: the ancestor's seventh line is a text emote, 20 s after the first (`mw:286-287`, text 2593107 \"%s begins to shed a tear in longing\"): a monster EMOTE from \"Embodiment of "
                  "Ancestors\" in a1 + 19 .. a1 + 22 (a1 = the clock of his first say; the text recorded); D5"),
           E("mw ls ok", "lua", after="ls", before="lse", mn=1,
             quote="CE11: the last line 2593114 \"May our blessing grant you the wisdom, and strength to guide us to the next coming\" comes 98 s after the first (`mw:293`): a monster SAY from the ancestor in "
                   "a1 + 97 .. a1 + 100; D5"),
           E("mw nn ok", "lua", after="nn", before="nne", mn=1,
             quote="CE11: the ancestor says nine lines from the first to the last (2593105, 2593106, 2593108-2593114, `mw:268-301`; 2593107 is the emote): exactly nine monster SAYs in a1 - 1 .. a1 + 100; D5"),
           E("gone %d" % ANC_E, "wire", after="f0+81", within=22, mn=1,
             quote="CE13: the ancestor despawns after the bow (`mw:312-323`; the sheet's a1 + 114 .. a1 + 118, a1 being k + 12 .. k + 30, so k + 126 .. k + 148, here f0 + 81 .. f0 + 103, f0 = k + 45): "
                   "wire `gone %d`; D5" % ANC_E),
           E("gone %d" % CELEB_E, "wire", after="f0+82", within=30, mn=8, per_unit=True,
             quote="CE14: the eight celebrators despawn one a second after the ancestor, in random order (`mw:316-341`; a1 + 115 .. a1 + 127, so k + 127 .. k + 157, here f0 + 82 .. f0 + 112): "
                   "eight `gone %d` of eight distinct guids (the nine static ones do not despawn); D5, D8" % CELEB_E),
           EYES("y1", "CE11: a shot at a1 + 50: the ancestor stands among the celebrators, the beam on him"),
           EYES("y2", "CE12: a shot at a1 + 106: the ancestor's bow, one-shot emote (its wire line is lab point 6)")]
    s_far = Step("Farewell", "Orko watches to the end: the ancestor's emote, his last line, nine says, his despawn and the celebrators' (CE11, CE13, CE14)", acts, chk, timeout=240)

    # Turn-in (CE17, CE15, CE18).
    acts = status_read("cq", Q_CELEB, "CE17: the quest after the event's end, before the turn-in click (COMPLETE)")
    acts += [pick(STAR, every=0.5, mx=16), w(0.5)] + lread("vt", "return trtunit('%s', true)" % esc(STAR), "Starstrider: alive, within 11 yd of Orko")
    acts += [click(STAR_G, "CE15: the player's click on Starstrider after the event (k + 160, past the latest finish k + 153): his flags are back, his dialog opens"), w(1.5)]
    acts += lread("gt", "return trtfr()", "CE15: the dialog frame at about 2 s after the click")
    acts += [until("return trtturnin('%s') == 'reward'" % QT_CELEB, every=2, mx=12, mk="r",
                   c="the player works the dialog of 42085 to its reward and takes it (a choice reward, `q0604b`: the first, `GetQuestReward(1)`)"), w(2)]
    acts += status_read("rs", Q_CELEB, "CE18: the quest as the server holds it after the turn-in (rewarded)")
    chk = [status_check("cq", Q_CELEB, "COMPLETE",
                        "CE17: the event's end completes 42085 for the accepting player: `.quest status 42085` at about k + 160, before the turn-in click, says \"[COMPLETE]\" (C++: `FinishEvent` "
                        "credits an incomplete quest after the last despawn, `mw:356-361` at 8bb8a7b11; rows: the start script's last step at k + 152, QUEST_EXPLORED 42085 under condition 6300011, "
                        "update 20261117010000; both rely on its `SpecialFlags` 2, the same update)"),
           unit_premise("vt", STAR, "faction 104, friendly to the Horde; the event is over"),
           E("mw frame=gossip", "lua", any_=["mw frame=quest"], after="gt", before="gte", mn=1,
             quote="CE15: the event ends with `RestoreStarstrider` (`mw:350-351`, `mw:372-378`, 152 s after the accept on the rows plan): his npc flags are back and a click opens a dialog (a gossip window "
                   "with the active quest, or the reward frame; the kind is benilla's, unverified); D9: on rows today his flags were never removed, so it opens at once"),
           E("Rewarded: Yes", "chat", after="rs", before="rse", mn=1,
             quote="CE18: Starstrider ends 42085 (`rel:5831`) with a choice reward (`q0604b:1726-1743`): the dialog to its reward, `CompleteQuest()`, `GetQuestReward(1)`; `.quest status 42085` says "
                   "\"Rewarded: Yes\" after the reward (42085 is complete from the event's end, CE17)")]
    s_turn = Step("Turn-in", "Orko turns 42085 in at Starstrider after the event: the quest is complete, his dialog is back, the quest is rewarded (CE15, CE17, CE18)", acts, chk, timeout=150)

    # Clean.
    acts = [say(".gm on", "FALLBACK, cleanup: GM again"), w(1), SELF, w(0.5),
            lua("if trtq('%s') ~= 'mw q=absent' then SendChatMessage('.quest remove %d', 'SAY') return 'mw remove sent' end return 'mw remove none'" % (QT_CELEB, Q_CELEB),
                "FALLBACK, cleanup: 42085 goes if it is still in the log (a red Turn-in)"), w(1.5), NO_TARGET]
    s_clean = Step("Clean", "Cleanup (not judged): GM again; 42085 is removed if it is still in the log", acts, [], timeout=60)

    steps = finish(setup, [s_acc, s_far, s_turn, s_clean])
    add("mw-celebration", "The-Moonhoof-Celebration",
        "Moonwhisper Coast: Orko accepts The Moonhoof Celebration from Elder Starstrider and watches the whole event: the yell, the celebrators, the ancestor, the channel, his lines, the despawns, "
        "then turns the quest in (W2, CE2, CE3, CE5, CE7-CE11, CE13-CE18, CE22)",
        steps, 330, SETUP_WHY_CELEB, TRASH_WHY_CELEB, {}, {"quests_rewarded": [Q_PREV], "quests_absent": [Q_CELEB]}, [
            "Measures W2, CE1 (recorded), CE2, CE3, CE5, CE7, CE8, CE9, CE10, CE11, CE13, CE14, CE15, CE16, CE17, CE18, CE22 (SHEET 5: Setup, Accept, Gather, Ancestor, Farewell, Turn-in, Clean; "
            "Starstrider 2596022, the watch spot 3.4 yd north-east of him). FALLBACKs: the hop, the step to the watch spot, god mode, the reads (`.npc aiinfo`, `.quest status`, `.gps`, `.npc info`). The "
            "accept, the watch and the turn-in are a player's; CE3 is the server's `.npc info` read of his npc flags at k + 3 (a click on a unit with no npc flag is a click error that stops the run). "
            "KNOWN FAILS: none (the rows updates 20261114230000, R1, and 20261117010000 are in `depends`)."
            " SHEET points followed in other words: the sheet's Gather and Ancestor are one step with Accept (the judge cuts a window at the end of the step "
            "that owns its mark, and every window of the event hangs on the accept's mark k: the step that owns k holds to k + 31 by its own windows); Farewell hangs on its own anchored clock mark f0 "
            "= k + 45 (the step's first action, an `until` on the accept's clock, after Accept's end at about k + 38; its lag is a premise), the sheet's a1-based wire windows are written in k and f0 (a1 is k + 12 .. k + 30, so the despawn windows are widened "
            "to the whole range), and the sheet's e- and a1-narrowed variants are not carded for the wire log (their anchor is a text of the client's chat: unverified); the event's lines are read from "
            "the card's own monster-line record by kind and speaker, with e and a1 as the record's clocks (trtE, trtA1) where a window hangs on them (the ancestor's emote, last say and nine says); CE22 is "
            "the exactly-one yell in the first 6 s (a second yell would come within the same second, so the window starts at the accept's clock, not at k + 0.5), with the record's liveness read as "
            "its premise instead of a chat forbid (the texts are unverified); CE16 is the `.quest status` reply at k + 1, judged \"[INCOMPLETE]\", and CE17 the one at the Turn-in's start, judged \"[COMPLETE]\". CE12 (the bow) and CE4 / CE6 / CE19-CE21 are not "
            "judged (SHEET 3); two eyes shots at a1 + 50 and a1 + 106. Module defects (SHEET 8.2) are recorded, not expect-failed. Not yet carded: a card that despawns the ancestor after his first line, to read the credit, the flags back and the celebrators gone within 1 s. About 5.5 min. RERUN: wait until the event is over "
            "(k + 160) and run on a world with 42085 absent; the Clean step removes it. Not covered: CE4, CE6, CE12, CE19-CE21, CE23."],
        depends=["core:modules/mod-zone-moonwhisper-coast/", "rows:20261114230000", "rows:20261117010000", "rows:20261117200000", "trt:crates/trt/"], trash="n/a")


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Moonwhisper-Coast/mw_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Moonwhisper-Coast/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded (the steps named in `expect_fail` are red there until the rows exist, R1).")
    L.append("# Lead faction: Orko (Horde): 41970 and 42085 are Horde quests (RequiredRaces 434); Torgan and Starstrider are Thunder Bluff's.")
    L.append("# Plays like a player: the quest dialogs, the walks into the sites, the watch of the event and the turn-ins; GM only for the setup (`.gm`, `.god`, `.go` to the place), the clears, the GM passes")
    L.append("# and the reads (`.npc aiinfo`, `.quest status`, `.gps`, `.trigger active`). Every other GM line is a FALLBACK, marked where it stands.")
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
    L.append('module = "mod-zone-moonwhisper-coast"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "mw"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Moonwhisper Coast"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-moonwhisper-coast/",')
    L.append("]")
    L.append('dungeon = "Moonwhisper Coast"')
    L.append("depends = [")
    for d in c.depends:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % LEAD)
    L.append("group = false")
    L.append("")
    L.append("[setup]")
    for k in ("quests_rewarded", "quests_absent"):
        if k in c.setup:
            L.append("%s = %s" % (k, tv(c.setup[k])))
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, depends, timeout=None, trash="n/a"):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash, self.setup = trash, setup
        self.setup_why, self.trash_why, self.expect_fail, self.header, self.depends = setup_why, trash_why, expect_fail, header, depends
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, depends, timeout=None, trash="n/a"):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, depends, timeout, trash))


def main():
    card_caravans()
    card_celebration()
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
