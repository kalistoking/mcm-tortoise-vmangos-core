import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Durotar/du_cards.py"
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


# ==== Durotar pieces
LEAD = "Orko"
THAZ, PEON = "Foreman Thazz'ril", "Lazy Peon"
THAZ_G = 3427
Q_PEON, QT_PEON = 5441, "Lazy Peons"
QT_NEXT = "Thazz'ril's Pick"
PEON_E, TRAINEE_E, TRAINEE2_E, ARCHER_E, CMD_E, ACMD_E = 10556, 160100, 160101, 160103, 160102, 160105


def gid(entry, dbguid):
    """The wire log's full guid of a creature spawn: HIGHGUID_UNIT, the entry, the database guid."""
    return "0x%x" % ((0xF130 << 48) | (entry << 24) | dbguid)


P_HOME = (-628.48, -4340.70)  # peon 7374's spawn (`cre`), asleep
P_STAND = (-626.7, -4338.8)  # 2.6 yd from it, on the pile's side (the pile 12516 is 9.8 yd back towards Thazz'ril)
P_PILE = (-619.8, -4336.2)  # pile 12516
# The peon works at the pile's contact point, about 1.5 yd from the pile on the side of its home, so about 5.9 yd from P_STAND: past the
# blackjack's reach (spell 19938, range index 2, melee). The repeat whack is played from P_WORK, 2 yd from that point.
P_WORK = (-623.0, -4337.5)
S_AT = (-585.0, -4305.0)  # the Den's stand point S
E_AT = (-578.5, -4302.0)  # the Pass leg's end, 2.8 yd from trainee 2561826
# The other peons in turn: the count after the whack, the database guid. Each has a pile within 20 yd (the SHEET's peon table: 7373 is
# 3.8 yd from 12329, two boars at 26 and 33 yd are neutral);
# 2555967 has none within 20 yd and stays awake for good after one whack, so it is whacked last and recorded only (STUCK).
FOUR = [(2, 6525), (3, 6524), (4, 7376), (5, 7373)]
STUCK = 2555967
assert abs(math.hypot(P_WORK[0] - P_PILE[0], P_WORK[1] - P_PILE[1]) - 3.45) < 0.1
assert abs(math.hypot(P_STAND[0] - P_HOME[0], P_STAND[1] - P_HOME[1]) - 2.6) < 0.2
assert 56 < math.hypot(S_AT[0] - P_HOME[0], S_AT[1] - P_HOME[1]) < 57
assert 7 < math.hypot(E_AT[0] - S_AT[0], E_AT[1] - S_AT[1]) < 7.3

CLS_PEON = ("mod_zone_durotar", ["ReactorAI", "CreatureEventAI"])

TXT = {  # the monster-say record: pattern (plain find) per text id
    "600": "get back to work",
    "601": "so sleepy",
    "66158": "Arms steady",
    "66159": "night elves are quick",
    "66160": "den mother",
    "66161": "be so forgiving",
    "66162": "Brace for the attack",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_DU = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtTm = {} trtUs = {} trtOrd = '' trtB = nil "
    # the record: every monster line (the first hearing, the count, the speaker, each time), armed afresh by trtwatch. The frame is this
    # family's own, and its events and handler are set again on every arm: Lua state outlives a card, and a frame of another family's
    # earlier card would keep that card's handler. A `.gps` reply's X, Y, Z are kept as duGX, duGY, duGZ.
    "function trtwatch() if not duW then duW = CreateFrame('Frame') end "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM' }) do duW:RegisterEvent(e) end "
    "duW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then duGX = tonumber(x) duGY = tonumber(y) duGZ = tonumber(z) end return end "
    "for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then "
    "trtCnt[k] = (trtCnt[k] or 0) + 1 if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end "
    "table.insert(trtTm, { k, GetTime() }) trtOrd = trtOrd .. k .. '@' .. string.format('%.1f', GetTime() - (trtB or GetTime())) .. ' ' end end end) "
    "trtSay = {} trtCnt = {} trtSpk = {} trtTm = {} trtOrd = '' trtB = GetTime() return 'watch' end "
    "function trtsay(k) local n = trtCnt[k] or 0 return 'du say' .. k .. '=' .. (n > 0 and 'yes' or 'no') .. ' n=' .. n .. ' by=' .. tostring(trtSpk[k]) end "
    # the peon's lines heard between lo and hi seconds after use n (the clock trtUs[n])
    "function trtline(tag, n, lo, hi) local c, f = 0, '' for i = 1, table.getn(trtTm) do local d = trtTm[i][2] - trtUs[n] "
    "if (trtTm[i][1] == '600' or trtTm[i][1] == '601') and d >= lo and d <= hi then c = c + 1 f = f .. trtTm[i][1] .. ':' .. string.format('%.1f', d) .. ' ' end end "
    "return 'du ' .. tag .. ' n=' .. c .. ' at=' .. f end "
    "function trtord() return 'du order ' .. trtOrd end "
    # a quest's objective count by its title (the first leader board line, 'Peons Awoken: 1/5')
    "function trtobj(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then "
    "local d = GetQuestLogLeaderBoard(1, i) local _, _, a = string.find(tostring(d), '(%d+)/') return 'du obj=' .. tostring(a) .. ' text=' .. tostring(d) end end "
    "return 'du obj=absent' end "
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'du q=complete' elseif d == -1 then return 'du q=failed' end return 'du q=open' end end return 'du q=absent' end "
    # a unit as Orko sees it: the selected unit is the name, alive, (near: within 11 yd), in or out of combat
    "function trtunit(n, near) if UnitName('target') ~= n then return 'du unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'du unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'du unit=far' end "
    "return 'du unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the title of the open quest dialog (an unverified read of benilla's quest frames)
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'du dlg=' .. tostring(t) end "
    # the accept by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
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
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'du abandon=yes' end end return 'du abandon=none' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtbag() return 'du item=' .. trtcount(16114) end "
    # the blackjack used on the selected unit: the clock of use n is kept first, so a missing item still leaves a clock
    "function trtuse(n) trtUs[n] = GetTime() for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:16114:', 1, true) then UseContainerItem(b, s) return 'du use' .. n .. '=used' end end end return 'du use' .. n .. '=noitem' end "
    "return 'du helpers'")

GM_OFF = [say(".gm off", "Orko is a player again: the accept, the walks, the whacks and the turn-in are a player's"), w(1),
          say(".gm visible on", "Orko is visible first: a unit sees Orko as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names Orko: `.quest status` / `.gps` take the server's selection, Orko")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
FACE = A({"face": "target"}, "a player who uses an item on a unit faces it")


def hold_u(n, secs, every=0.25, mk=None):
    """Hold the step until `secs` seconds after the blackjack's use n."""
    return until("return GetTime() - trtUs[%d] >= %g" % (n, secs), every=every, mx=int((secs + 45) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    return A({"click": guid}, c)


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


def pick(name, every=1, mx=8):
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n), every=every, mx=mx)


def hop(guid, name, why):
    return [say(".go creature %d" % guid, "FALLBACK, setup: the hop to %s (%s)" % (name, why)), w(8)]


def step_marks(names):
    """The mark `finish` puts at the start of each step (the Setup is s0 and not in `names`)."""
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    Orko selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: Orko himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2)]


def status_read(tag, qid, what):
    """The server's own quest state: Orko selects himself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def aiinfo_read(tag, what):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI, `CreatureAISelector.cpp:44-46`) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def unit_premise(tag, name, why, near=False):
    return E("du unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive%s and out of combat (%s); otherwise a pull or a corpse is there and the card cannot be judged"
                   % (name, ", within 11 yd of Orko" if near else "", why))


def asleep(guid, before, who, premise=True, quote=None):
    """PE1: the peon `guid` carries 17743 as the wire last told it before `before`: the state of its latest line that holds `17743 [guid]` (its `seen` line at first sight,
    an `aura+` line, the `auras` summary after a change) is not an `aura-`. The first sight is often a step before the one that asks, so this is a state and not a window."""
    g = gid(PEON_E, guid)
    return E("auras: 17743 [%s]" % g, "wire", any_=["aura+ %d 17743 x1 [%s]" % (PEON_E, g), "auras %d: 17743 [%s]" % (PEON_E, g)], latest="17743 [%s]" % g,
             before=before, premise=premise,
             quote=quote or ("PE1: %s sleeps under Peon Sleeping 17743 (`du:96-100`, `spl:13830`): the latest wire line of its guid that holds 17743 is its `seen %d ... auras: 17743` line, "
                             "an `aura+ %d 17743` or the `auras` summary, not an `aura-`; rows: no aura is ever cast (R1)" % (who, PEON_E, PEON_E)))


def unit_gps(tag, x, y, near, what):
    """`.gps` on the selected unit (it answers with the unit's own place) and its distance (2D) to a point, as 'du <tag> ok|off d=..'."""
    return [lua("duGX = nil duGY = nil duGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (duGX and duGY) then return 'du %s noread' end local d = math.sqrt((duGX - (%.2f)) ^ 2 + (duGY - (%.2f)) ^ 2) "
                "if d <= %g then return 'du %s ok d=' .. string.format('%%.1f', d) end return 'du %s off d=' .. string.format('%%.1f', d)"
                % (tag, x, y, near, tag, tag), what),
            w(1), mark(tag + "e")]


PE_WALKS = ["move %d walk to " % PEON_E, "move %d ?walk to " % PEON_E]


HOME_MOVES = ["move %d walk to -628.5 -4340.7" % PEON_E, "move %d ?walk to -628.5 -4340.7" % PEON_E]


HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-durotar loaded: the Lazy Peon's AI and the Foreman's Blackjack hook of quest 5441, the Den "
    "commanders' loop and lines, the Den trainees' sparring, emotes and arrows) and on a rows world (rows run: i3 / w1, the module not loaded: the peons are "
    "ReactorAIs that never sleep, the Den units AggressorAIs and ReactorAIs, selectable, silent and still, the faction-40 trainees hostile to players). The rows "
    "(SHEET 8.2 R1) are the update 20261114180000, which is in `depends`, so no step carries `expect_fail`: every judged step is expected green on both modes. "
    "The world picks the mode; the card neither cleans nor switches it, and the "
    "AI class of peon 7374 is read as the world proof (W2). Lead faction: Orko (Horde): quest 5441 is Horde only (RequiredRaces 434); the "
    "peons, Thazz'ril and the Den are Orgrimmar's (faction 29 / 85 / 1074), the Valley of Trials is the orc start; an Alliance lead could take no quest. Orko plays alone, "
    "no bots. God mode keeps Orko alive. Quote keys: du = modules/mod-zone-durotar/src/durotar.cpp, ldr = its loader, w0510 = "
    "sql/database_updates/world/20260510092659_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, rel = "
    "sql/database_updates/world/20260507184157_world.sql, itm = sql/database_updates/world/20260505222630_world.sql, r6 = "
    "sql/database_updates/world/20261020190500_world.sql, cre = sql/base/tw_world_creature.sql, spl = sql/base/tw_world_spell_template.sql, bt = the broadcast texts, st = "
    "the script texts; the rows of SHEET 1 (W, PE, Q, DN, D) are cited in the quotes. Setup is the shortest legal way to the subject: GM on, god mode, one hop, the "
    "premises and the AI read; the accept, the walks, the whacks, the selection tries and the turn-in are a player's, GM off (the hops between the four extra peons "
    "and back to Thazz'ril are a GM's, then GM off and 2 s before anything is read: a GM is sent what a player is not and the client drops it at the next visibility "
    "pass). A quest's server state is read by `.quest status` (never `.quest complete`), the client's objective count beside it; the objective text, the speakers' lines and "
    "the dialogs as benilla shows them are unverified until a first run. Every window hangs on a mark set inside its own step; a chat forbid has a `.gps` reply inside "
    "its window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. Run one card after the other on a world (du-den first, or du-peons after "
    "peon 7374 sleeps again): the two meet only at peon 7374.")
SETUP_WHY_PEONS = "the fixed cost of a run: one hop to Foreman Thazz'ril (no game_tele names the place), god mode and the premises"
SETUP_WHY_DEN = "the fixed cost of a run: one hop to the peon 7374 (no game_tele names the place), god mode, its AI read as the world proof, and the walk to the stand point S"
TRASH_WHY = ("the only spawns hostile to the Horde within 45 yd of the cards' spots and walk legs (measured in 2D on the fork's creature rows) are the Den's "
             "faction-40 trainees, level 1 (a level 60 pulls them only within 5 yd), 9.5 yd from S at the nearest; the Mottled Boars by the peons are faction 189, "
             "neutral, and never pull; the trainee the Pass step approaches (2561826) is a subject")


def card_peons():
    S = step_marks(["Accept", "Sleep", "Whack", "Work", "Back", "Four more", "Turn-in"])
    g74 = gid(PEON_E, 7374)

    # Setup: Thazz'ril.
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_DU, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the blackjack"),
            lua("return trtwatch()", "the monster-say record is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += hop(THAZ_G, "Foreman Thazz'ril in the Valley of Trials", "no game_tele names the place; he gives 5441 by his dialog")
    acts += [pick(THAZ, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % esc(THAZ), "Thazz'ril: alive, within 11 yd of Orko, out of combat")
    acts += [lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's"), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [unit_premise("v0", THAZ, "faction 29, Orgrimmar's, friendly to the Horde", near=True), FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to Foreman Thazz'ril, his premises (W2 is read in Sleep)", acts, chk, control=True)

    # Accept (Q1, PE14).
    acts = [pick(THAZ, every=0.5, mx=16), w(0.5), click(THAZ_G, "the player's click on Thazz'ril opens his quest dialog (5441's giver, `rel`)"), w(1)]
    acts += lread("da", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("return trtaccept('%s') == 'accepted'" % QT_PEON, every=2, mx=12, mk="acc",
                   c="the player presses Accept on 5441 \"Lazy Peons\" (the blackjack comes with the accept)"), w(1.5)]
    acts += lread("qa", "return trtq('%s')" % QT_PEON, "the quest log's 5441 after the accept")
    acts += lread("oa", "return trtobj('%s')" % QT_PEON, "Q1: the objective count after the accept (0 of 5)")
    acts += lread("ib", "return trtbag()", "PE14: the bag scan for the blackjack 16114")
    acts += status_read("qs", Q_PEON, "the quest as the server holds it after the accept (INCOMPLETE)")
    chk = [E("du q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="5441 is in the quest log and neither complete nor failed after the accept (`w0507:3485`, Horde, MinLevel 3); otherwise the accept did not happen and the card cannot be judged"),
           E("du obj=0 ", "lua", after="oa", before="oae", mn=1,
             quote="Q1: the quest log holds 5441 with 0 of 5 \"Peons Awoken\" after the accept (`w0507:3485`, `ReqCreatureOrGOCount1` 5; benilla's objective text unverified)"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_PEON, "chat", after="qs", before="qse", mn=1,
             quote="Q1: the server holds 5441 as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`)"),
           E("du item=1", "lua", after="ib", before="ibe", mn=1, premise=True,
             quote="PE14: the accept gives the blackjack 16114 (`w0507:3485` `SrcItem`, `itm:11399`): the bag scan holds 1; otherwise there is nothing to whack with and the card cannot be judged")]
    s_acc = Step("Accept", "Orko accepts 5441 through Thazz'ril's dialog: 0 of 5, the blackjack in the bag (Q1, PE14)", acts, chk, timeout=90)

    # Sleep (W2, PE1).
    acts = [walk(P_STAND[0], P_STAND[1], "Orko walks from Thazz'ril to 2.6 yd of peon 7374, on the pile's side (on foot, about 22 yd; the boar 3098 stands 25 yd beyond the peon)"),
            pick(PEON, every=0.5, mx=16), w(0.5)]
    acts += lread("v1", "return trtunit('%s', true)" % PEON, "peon 7374: the selected Lazy Peon, alive, within 11 yd of Orko, out of combat")
    acts += aiinfo_read("ai", "the selected peon 7374")
    acts += [mark("pse")]
    chk = [unit_premise("v1", "peon 7374", "faction 29, NO_AGGRO, `w0510:8614`", near=True)]
    chk += aiinfo_checks("ai", CLS_PEON, "the peon", "ReactorAI from its NO_AGGRO flag today, CreatureEventAI after R1")
    chk.append(asleep(7374, "pse", "peon 7374", premise=False,
                      quote="PE1: peon 7374 sleeps under Peon Sleeping 17743 from its spawn (`du:96-100`, `spl:13830`): its wire `seen %d ... auras: 17743` line at first sight (the Setup's "
                            "hop streamed it) or an `aura+ %d 17743` line of its guid; D1: on rows no aura is ever cast (R1), so no such line" % (PEON_E, PEON_E)))
    s_sleep = Step("Sleep", "Orko walks to peon 7374 and selects it: the AI class is the world proof, the peon sleeps under 17743 (W2, PE1)", acts, chk, timeout=120)

    # Whack (PE3, PE5, PE6, PE7).
    acts = [lua("return trtwatch()", "the monster-say record is armed afresh for the whack"), FACE, mark("u"),
            lua("return trtuse(1)", "PE3: Orko uses the blackjack on the sleeping peon 7374 (the player's use of the item with the peon selected), mark u")]
    acts += [hold_u(1, 2.1)] + lread("c1", "return trtobj('%s')" % QT_PEON, "PE3: the objective count at u + 2", wait=0.5)
    acts += [hold_u(1, 7.1)] + lread("l1", "return trtline('w1', 1, 4, 7)", "PE7: the peon's line heard from u + 4 to u + 7 (the count and the times)", wait=0.5)
    acts += lread("sp", "return trtsay('600') .. ' | ' .. trtsay('601')", "a record, not judged: which of the two lines was heard and the speaker's name (benilla's text unverified)", wait=0.5)
    acts += [hold_u(1, 11), mark("a"), A({"shot": "a"}, "PE8: a shot of the peon at its pile, about 2.5 s after its arrival (u + 8.5)")]
    acts += [hold_u(1, 12)] + unit_gps("pw", P_PILE[0], P_PILE[1], 3, "PE6: the place of the selected peon 7374 at u + 12, its distance to pile 12516")
    acts += [hold_u(1, 15.5)]
    chk = [asleep(7374, "u", "peon 7374", quote="PE1 as the premise: peon 7374 slept before the whack (its `seen` or `aura+ 10556 17743` line since the Setup); otherwise there is nothing to whack and the step cannot be judged"),
           E("du item=1", "lua", after="ib", before="ibe", mn=1, premise=True, quote="PE14 as the premise: the blackjack is in the bag after the accept; otherwise cannot judge"),
           E("du obj=1 ", "lua", after="c1", before="c1e", mn=1,
             quote="PE3: the blackjack on a sleeping peon gives one \"Peons Awoken\" credit (`du:184-194`, `itm`, `w0507`): the quest log's count is 1 of 5 at u + 2; D2: on rows `r6`'s credit "
                   "needs 17743 and never fires"),
           E("aura- %d 17743 [%s]" % (PEON_E, g74), "wire", after="u+2", within=3, mn=1,
             quote="PE5: 3 s after the hit the sleep aura goes (`du:113-123`): wire `aura- %d 17743` of peon 7374 in u + 2 .. u + 5; D1" % PEON_E),
           E(PE_WALKS[0], "wire", any_=PE_WALKS[1:], after="u+4", within=3, mn=1,
             quote="PE6: 2 s later it walks (walk flag, pathfinding) to the contact point of the nearest pile within 20 yd (`du:124-146`): a wire `move %d walk to` in u + 4 .. u + 7 "
                   "(no other peon within 60 yd of the stand); D1" % PEON_E),
           E("du pw ok ", "lua", after="pw", before="pwe", mn=1,
             quote="PE6: and it ends within 3 yd of pile 12516 (-619.8 -4336.2): `.gps` on the selected peon at u + 12, its distance to the pile (2D) is 3 yd or less; D1: on rows it "
                   "never leaves its spawn, 9.8 yd from the pile"),
           E("du w1 n=1 ", "lua", after="l1", before="l1e", mn=1,
             quote="PE7: at the same moment it says one of -1000600 \"Ow! Ok, I'll get back to work, Orko!\" or -1000601 \"Sleepy... so sleepy...\" (`du:148-154`, `st`; the monster-say "
                   "record, benilla's text unverified): exactly one line heard from u + 4 to u + 7, which one recorded; D1"),
           E("emotestate %d 0 -> 234 [%s]" % (PEON_E, g74), "wire", after="u+6", within=9, mn=1,
             quote="PE8: at the pile it faces it and chops wood (`du:162-172`, emote state 234): wire `emotestate %d 0 -> 234` of peon 7374 in u + 6 .. u + 15, the arrival at about "
                   "u + 8.5; D1" % PEON_E),
           EYES("a", "PE8: a shot at about 2.5 s after the arrival: the peon stands at its pile and chops wood")]
    s_whack = Step("Whack", "Orko whacks the sleeping peon 7374 with the blackjack: one credit, the aura goes, it says a line, walks to its pile and chops wood (PE3, PE5-PE8)",
                   acts, chk, timeout=80)

    # Work (PE4): the repeat whack, from within the blackjack's reach of the working peon.
    acts = [walk(P_WORK[0], P_WORK[1], "Orko steps 3.9 yd towards the pile, to 2 yd of the working peon: the blackjack is a melee-range item"), w(1),
            pick(PEON, every=0.5, mx=16), w(0.5)]
    acts += lread("vw", "return trtunit('%s', true)" % PEON, "peon 7374: still the selected Lazy Peon, alive, within 11 yd of Orko")
    acts += [FACE, mark("uw"), lua("return trtuse(0)", "PE4: Orko uses the blackjack on the awake, working peon 7374 again (the 5 s cooldown is long over), mark uw")]
    acts += [hold_u(0, 2.1)] + lread("cw", "return trtobj('%s')" % QT_PEON, "PE4: the objective count at uw + 2 (still 1)", wait=0.5)
    acts += [hold_u(0, 8.1)] + lread("lt", "return trtline('late', 0, 2, 8)", "PE4: the peon's lines heard from uw + 2 to uw + 8 (none)", wait=0.5)
    acts += gps_probe("pg") + [mark("pge")]
    chk = [E("du item=1", "lua", after="ib", before="ibe", mn=1, premise=True, quote="PE14 as the premise: the blackjack is in the bag; otherwise cannot judge"),
           E("du obj=1 ", "lua", after="c1", before="c1e", mn=1, premise=True, quote="PE3 as the premise: the first whack gave its credit; otherwise the second use proves nothing"),
           E("du pw ok ", "lua", after="pw", before="pwe", mn=1, premise=True,
             quote="PE6 as the premise: the peon works at its pile, so P_WORK is within reach of it; otherwise the second use may not reach it and the step cannot be judged"),
           unit_premise("vw", "peon 7374", "faction 29, NO_AGGRO, `w0510:8614`", near=True),
           E("spell 19938 by player hit on %d " % PEON_E, "wire", after="uw", within=3, mn=1, premise=True,
             quote="the second use lands: a wire `spell 19938 by player hit on %d` within 3 s of uw (the blackjack's Awaken Peon, `itm`); otherwise it never reached the peon and its "
                   "\"nothing\" proves nothing" % PEON_E),
           E("du obj=1 ", "lua", after="cw", before="cwe", mn=1,
             quote="PE4: the blackjack on an awake peon does nothing (`du:83`, `du:188`; `r6`'s condition 9420004 the same): the count is still 1 at uw + 2; equal on both"),
           E("du late n=0 ", "lua", after="lt", before="lte", mn=1,
             quote="PE4: and no new wake-up: no peon line heard from uw + 2 to uw + 8 (the monster-say record)"),
           F("so sleepy", "chat", after="uw+2", before="pge",
             quote="PE4: no second \"Sleepy... so sleepy...\" in the chat from uw + 2 to the end of the `.gps` probe (the probe's reply is the chat line inside the window; benilla's text unverified)"),
           F("get back to work", "chat", after="uw+2", before="pge",
             quote="PE4: no second \"... get back to work ...\" in the chat from uw + 2 to the end of the `.gps` probe (benilla's text unverified)")]
    s_work = Step("Work", "Orko steps to the working peon and whacks it again: an awake peon gives nothing and says nothing (PE4)", acts, chk, timeout=90)

    # Back (PE9, PE10).
    acts = [until("return GetTime() - trtUs[1] >= 100", every=1, mx=130, mk="ba", c="Orko waits by the pile; mark ba is u + 100"),
            until("return GetTime() - trtUs[1] >= 146", every=1, mx=70, mk="be", c="and on to u + 146, after the peon is back and asleep")]
    chk = [E("emotestate %d 0 -> 234 [%s]" % (PEON_E, g74), "wire", latest="-> 234 [%s]" % g74, before="ba", premise=True,
             quote="PE8 as the premise: the peon reached its pile and chopped wood in the Whack step and still works at ba (u + 100, before its 120 s are up); otherwise there is no 120 s of work to wait for and the step cannot be judged"),
           E("emotestate %d 234 -> 0 [%s]" % (PEON_E, g74), "wire", after="ba+26", within=10, mn=1,
             quote="PE9: after 120 s of work the emote state goes back to 0 (`du:101-112`): wire `emotestate %d 234 -> 0` of peon 7374 in u + 126 .. u + 136 (the arrival was at about u + 9; "
                   "the window is centred on arrival + 120, widened by 6 s each side, to be narrowed from the first C++ run); D1" % PEON_E),
           E(HOME_MOVES[0], "wire", any_=HOME_MOVES[1:], after="ba+26", within=10, mn=1,
             quote="PE9: and it walks home (`du:101-112`, its spawn -628.5 -4340.7): wire `move %d walk to -628.5 -4340.7` in the same window; D1" % PEON_E),
           E("aura+ %d 17743 x1 [%s]" % (PEON_E, g74), "wire", after="ba+28", within=16, mn=1,
             quote="PE10: at home it sleeps again (`du:173-178`): wire `aura+ %d 17743` of peon 7374 in u + 128 .. u + 144 (arrival + 120 .. 132 widened); D1" % PEON_E)]
    s_back = Step("Back", "The peon stops working after 120 s, walks home and sleeps again (PE9, PE10)", acts, chk, timeout=240)

    # Four more (PE3, PE7, Q2; PE11 recorded).
    acts, chk = [], [E("du obj=1 ", "lua", after="c1", before="c1e", mn=1, premise=True, quote="PE3 as the premise: the first whack gave its credit (count 1); otherwise the four more cannot be counted")]
    for (k, dbg) in FOUR:
        tag = "m%d" % k
        acts += [say(".gm on", "FALLBACK, a GM's hop: to peon %d, one of the four others (130 yd and more from the first; DECISIONS 9)" % dbg), w(1),
                 say(".go creature %d" % dbg, "FALLBACK: the hop to peon %d (a walk of 130-380 yd over boar and scorpid ground is not worth its time and pulls)" % dbg), w(5)]
        acts += list(GM_OFF)
        acts += [lua("return trtwatch()", "the monster-say record is armed afresh for this peon"), NO_TARGET, w(0.3), pick(PEON, every=0.5, mx=16), w(0.5)]
        acts += lread(tag + "v", "return trtunit('%s', true)" % PEON, "peon %d: the selected Lazy Peon, alive, within 11 yd of Orko, out of combat" % dbg)
        acts += [FACE, mark(tag + "u"), lua("return trtuse(%d)" % k, "PE3: the blackjack on peon %d" % dbg)]
        acts += [hold_u(k, 2.1)] + lread(tag + "c", "return trtobj('%s')" % QT_PEON, "PE3: the objective count at the use + 2 (%d of 5)" % k, wait=0.5)
        acts += [hold_u(k, 7.1)] + lread(tag + "l", "return trtline('f%d', %d, 4, 7)" % (k, k), "PE7: the peon's line heard from the use + 4 to the use + 7", wait=0.5)
        chk += [unit_premise(tag + "v", "peon %d" % dbg, "faction 29, `w0510:8614`; no boar or scorpid pulled", near=True),
                asleep(dbg, tag + "u", "peon %d" % dbg),
                E("du obj=%d " % k, "lua", after=tag + "c", before=tag + "ce", mn=1,
                  quote="PE3: the blackjack on a sleeping peon gives one more credit (`du:184-194`): the quest log's count is %d of 5 at the use + 2; D2" % k),
                E("du f%d n=1 " % k, "lua", after=tag + "l", before=tag + "le", mn=1,
                  quote="PE7: peon %d says one of its two lines from the use + 4 to the use + 7 (`du:148-154`); D1" % dbg)]
    acts += status_read("q2", Q_PEON, "Q2: the quest as the server holds it after the fifth credit (COMPLETE)")
    # PE11, recorded only: the peon with no pile within 20 yd, whacked after the count is complete, so its stuck state (it never sleeps
    # again until it dies) costs no later run anything.
    acts += [say(".gm on", "FALLBACK, a GM's hop: to peon %d, the one with no pile within 20 yd (PE11, recorded)" % STUCK), w(1),
             say(".go creature %d" % STUCK, "FALLBACK: the hop to peon %d" % STUCK), w(5)] + list(GM_OFF)
    acts += [lua("return trtwatch()", "the monster-say record is armed afresh for this peon"), NO_TARGET, w(0.3), pick(PEON, every=0.5, mx=16), w(0.5)]
    acts += lread("m6v", "return trtunit('%s', true)" % PEON, "a record, not judged: peon %d selected, alive, near, out of combat" % STUCK)
    acts += [FACE, mark("m6u"), lua("return trtuse(6)", "PE11, a record: the blackjack on peon %d (asleep if the world is fresh)" % STUCK)]
    acts += [hold_u(6, 12.1)] + lread("m6l", "return trtline('f6', 6, 4, 7)", "a record, not judged: its line from the use + 4 to the use + 7; the wire log holds whether it "
                                       "walks (`move 10556 ` of its guid) in the use + 4 .. + 12 (PE11: it must not, a module defect)", wait=0.5)
    chk += [E("Quest ID: %d - [COMPLETE]" % Q_PEON, "chat", after="q2", before="q2e", mn=1,
              quote="Q2: five credits complete 5441 (`w0507`, `ReqCreatureOrGOCount1` 5): `.quest status` says \"Quest ID: 5441 - [COMPLETE]\" at the fifth use + 3 or later; D2: on rows "
                    "5441 can never be completed (R1)")]
    s_four = Step("Four more", "Orko hops to four more sleeping peons and whacks each: 5 of 5, the quest is complete (PE3, PE7, Q2; the stuck peon 2555967 recorded, PE11)",
                  acts, chk, timeout=300)

    # Turn-in (Q3, PE14).
    acts = [say(".gm on", "FALLBACK, a GM's hop back to Thazz'ril"), w(1), say(".go creature %d" % THAZ_G, "FALLBACK: the hop to Thazz'ril, the ender of 5441"), w(5)] + list(GM_OFF)
    acts += [pick(THAZ, every=0.5, mx=16), w(0.5)]
    acts += lread("vt", "return trtunit('%s', true)" % esc(THAZ), "Thazz'ril: alive, within 11 yd of Orko, out of combat")
    acts += [click(THAZ_G, "the player's click on Thazz'ril opens his dialog (5441's ender, `rel`)"), w(1)]
    acts += lread("dt", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("return trtturnin('%s') == 'reward'" % QT_PEON, every=2, mx=12, mk="r", c="the player works the dialog of 5441 to the reward and takes it (Q3)"), w(2)]
    acts += status_read("rs", Q_PEON, "Q3: the quest as the server holds it after the turn-in (rewarded)")
    acts += lread("it", "return trtbag()", "a record, not judged: the bag scan after the turn-in (the blackjack goes back, PE14)")
    acts += [pick(THAZ, every=0.5, mx=16), w(0.5), click(THAZ_G, "the player's click on Thazz'ril again: his dialog after the turn-in")]
    acts += lread("dn", "return trtdlg()", "a record, not judged: his dialog after the turn-in (it offers 6394 \"Thazz'ril's Pick\"; benilla's text unverified)")
    acts += lread("ab", "return trtabandon('%s')" % esc(QT_NEXT), "cleanup, not judged: 6394 is abandoned if the dialog accepted it")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_PEON, "chat", after="q2", before="q2e", mn=1, premise=True,
             quote="Q2 as the premise: 5441 was complete after the fifth whack; otherwise there is nothing to turn in and the step cannot be judged"),
           unit_premise("vt", THAZ, "faction 29, friendly to the Horde", near=True),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_PEON, "chat", after="rs", before="rse", mn=1,
             quote="Q3: Thazz'ril ends 5441 once it is complete (`rel`, the blackjack goes back) and offers 6394 (`w0507`): `.quest status 5441` says \"Rewarded: Yes\" after the reward; "
                   "D2: on rows 5441 never completes, so it cannot be turned in (R1)")]
    s_turn = Step("Turn-in", "Orko turns 5441 in at Thazz'ril: rewarded; the blackjack goes back, 6394 is offered (Q3, PE14; recorded)", acts, chk, timeout=120)

    steps = finish(setup, [s_acc, s_sleep, s_whack, s_work, s_back, s_four, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    assert S["Back"] == "s5" and S["Work"] == "s4"
    add("du-peons", "Lazy-Peons",
        "Durotar: Orko takes Lazy Peons from Thazz'ril and wakes five sleeping peons with the blackjack: one credit each, the first peon's wake, walk, work, walk home and sleep, "
        "the quest done (W2, Q1-Q3, PE1, PE3-PE10, PE14)",
        steps, 390, SETUP_WHY_PEONS, TRASH_WHY, {}, {"quests_absent": [Q_PEON, 6394]}, [
            "Measures W2, Q1, PE14, PE1, PE3-PE8, PE9, PE10, Q2, Q3 and records PE11 (SHEET 5: Setup, Accept, Sleep, Whack, Work, Back, Four more, Turn-in; Thazz'ril 3427, peons 7374, 6525, "
            "6524, 7376, 7373, and 2555967 recorded). FALLBACKs: the hops (to Thazz'ril, to the extra peons, back to Thazz'ril), god mode, the reads (`.npc aiinfo`, `.quest status`, "
            "`.gps`). The accept, the walks to peon 7374 and to its pile, the whacks and the turn-in are a player's. KNOWN FAILS: none. Since the rows update 20261114180000 (R1) the peons sleep on the rows worlds too, so every judged step is expected green on both modes."
            " SHEET points followed in other words: PE8 (the chopping, u + 6 .. u + 15) is "
            "judged in the Whack step (Back's premise reads the latest emote state up to ba = u + 100, not up to Back's start mark: a window from Back's start to its own start mark has no length), which holds to u + 15.5, so its window hangs on the step's own mark u; the repeat whack of PE4 is the Work step's, played after Orko steps to "
            "P_WORK, 2 yd from the working peon (from the stand point the peon at its pile is about 5.9 yd off, past the blackjack's melee reach), with the use's wire `spell 19938 "
            "by player hit` as its premise; PE6's \"within 3 yd of the pile\" is read by `.gps` on the selected peon at u + 12; Back's windows hang on its own mark ba = u + 100 "
            "and are centred on the sheet's arrival + 118 .. 124 and + 120 .. 132, widened by 6 s each side, to be narrowed from the first C++ run. The extra peons are reached by "
            "hops, the client target cleared before each pick (the pick keeps a selected Lazy Peon, so round 1 kept peon 6525, far off, at the next hop), and each whack is played at the spot the hop lands on (no 2.5 yd walk: the hop lands on the peon, within the blackjack's reach). The fifth credit is peon 7373 "
            "(pile 12329 at 3.8 yd), not the sheet's 2555967: that one has no pile within 20 yd and stays awake until it dies after one whack, so a second run on the same world "
            "would lose Four more and Turn-in to their premises; 2555967 is whacked after the count is complete, its PE11 (no `move %d ` of it in the use + 4 .. + 12, no `aura+ %d "
            "17743` of it later) recorded in the wire log, not judged (a module defect). Module defects (SHEET 8.2) are recorded, not expect-failed. About 6.5 min, 2 of them the "
            "peon's work. RERUN: peon 7374 sleeps again about 146 s after the whack; the extra peons sleep again only after their own cycle (about 2.5 min after the whack); 2555967 "
            "stays awake until a world restart (it costs nothing: it is not judged). Wait 3 min between two runs on one world, or run on a fresh world. Not covered: PE2, PE12, PE13 "
            "(SHEET 3). It replaced the old card zone-quest-peon, retired once this one was green on both modes."
            % (PEON_E, PEON_E)],
        depends=["core:modules/mod-zone-durotar/", "rows:20261020190500", "rows:20261114180000", "rows:20261117140000", "trt:crates/trt/"])


def card_den():
    S = step_marks(["Select", "Watch", "Pass"])

    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_DU, "the card's Lua helpers: the monster-say record and the reads"),
            lua("return trtwatch()", "the monster-say record is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += hop(7374, "peon 7374 in the Valley of Trials", "no game_tele names the place; the peon is the world proof (W2) and the Den is 56 yd from it")
    acts += [mark("h0"), pick(PEON, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', true)" % PEON, "peon 7374: the selected Lazy Peon, alive, within 11 yd of Orko, out of combat")
    acts += aiinfo_read("ai", "the selected peon 7374")
    acts += [lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's"), w(0.5)] + list(GM_OFF)
    acts += [walk(S_AT[0], S_AT[1], "Orko walks to the stand point S (on foot, about 56 yd north-east, past Thazz'ril at 3.7 yd): 9.5 yd from the nearest faction-40 trainee, open ground"),
             mark("su")]
    chk = [unit_premise("v0", "peon 7374", "faction 29, NO_AGGRO, `w0510:8614`", near=True)]
    chk += aiinfo_checks("ai", CLS_PEON, "the peon", "ReactorAI from its NO_AGGRO flag today, CreatureEventAI after R1")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, one hop to peon 7374 (its AI class is the world proof, W2), then the walk to the stand point S in the Den", acts, chk, control=True, timeout=150)

    # Select (DN1).
    acts = []
    for key, nm in (("c", "Den Commander"), ("a", "Den Archer Commander"), ("t", "Den Trainee")):
        acts += [lua("ClearTarget() TargetByName('%s') return 'du pick %s'" % (nm, key), "the player's selection try on a Den unit (`TargetByName`)"), w(0.5)]
        acts += lread("se" + key, "return 'du sel %s=' .. (UnitExists('target') and ('yes ' .. tostring(UnitName('target'))) or 'no')" % key,
                      "DN1: the target a frame later (the 1.12 client's rule for NOT_SELECTABLE: no target)", wait=0.5)
    acts += [lua("ClearTarget() return 'clear'", "the client target goes"), w(0.5)]
    chk = []
    for key, nm in (("c", "Den Commander"), ("a", "Den Archer Commander"), ("t", "Den Trainee")):
        chk.append(E("du sel %s=no" % key, "lua", after="se" + key, before="se" + key + "e", mn=1,
                     quote="DN1: every Den unit is unselectable (`du:208`, `du:315`; lab point 2, benilla's rule for NOT_SELECTABLE): `TargetByName('%s')` leaves no target a frame later; "
                           "D3: on rows they are selectable (R1)" % nm))
    s_sel = Step("Select", "Orko tries to select the Den Commander, the Den Archer Commander and a Den Trainee: none can be selected (DN1)", acts, chk, timeout=60)

    # Watch (DN2, DN3, DN4, DN6, DN9, DN10, DN12).
    acts = [lua("return trtwatch()", "the monster-say record is armed afresh at the step's start"),
            until("return GetTime() - trtB >= 120", every=1, mx=165, mk="w120", c="Orko stands at S for 120 s (no melee: the Den is watched)"),
            ]
    acts += lread("rd", "return trtsay('66162') .. ' | ' .. trtsay('66160') .. ' | ' .. trtsay('66161') .. ' | ' .. trtsay('66158') .. ' | ' .. trtsay('66159')",
                  "DN10, DN12: the lines heard in the 120 s")
    acts += lread("ro", "return trtord()", "a record, not judged: the order and the times of the lines (DN10's gaps, DN12's gap)")
    acts += gps_probe("wp") + [mark("wpe")]

    def nomove(entry):
        return F("move %d run to " % entry, "wire", any_=["move %d walk to " % entry, "move %d ?run to " % entry, "move %d ?walk to " % entry, "move %d fly to " % entry],
                 after=S["Watch"], before="w120",
                 quote="DN2: the Den units are rooted (`du:316`): no wire move of the entry %d to a place (a `stop at` is no move) from the step's start to s + 120; D4: on rows they chase (R1)" % entry)

    chk = [nomove(TRAINEE_E), nomove(TRAINEE2_E), nomove(ARCHER_E),
           E("hp- %d " % TRAINEE_E, "wire", after=S["Watch"], before="w120", mn=3, per_unit=True,
             quote="DN3: each 160100 attacks the nearest 160101 within 3 yd and they melee each other (`du:341-364`; pairs 2.1, 1.9, 2.6, 3.6 yd apart): wire `hp- %d ` lines of at least 3 of the "
                   "4 guids in s .. s + 120 (lab point 5: the fourth pair is 3.6 yd apart); D5: rows have no order (R1)" % TRAINEE_E),
           E("hp- %d " % TRAINEE2_E, "wire", after=S["Watch"], before="w120", mn=3, per_unit=True,
             quote="DN3: and the reverse: wire `hp- %d ` lines of at least 3 of the 4 guids in s .. s + 120; D5" % TRAINEE2_E),
           E("emote 18 by %d " % TRAINEE_E, "wire",
             any_=["emote %d by %d " % (e, en) for en in (TRAINEE_E, TRAINEE2_E, ARCHER_E) for e in (18, 15, 11)][1:], after=S["Watch"], before="w120", mn=3,
             quote="DN4: every 10-30 s, at 50 %, each trainee and archer plays cry 18, roar 15 or laugh 11 (`du:365-381`): at least 3 wire `emote 18|15|11 by 160100|160101|160103` lines in "
                   "s .. s + 120 (about 30 expected; the entry split is in the wire log); D5: rows have no emotes (R1)"),
           E("start 2480 by %d" % ARCHER_E, "wire", after=S["Watch"], before="w120", mn=10,
             quote="DN6: each archer shoots 2480 at the nearest invisible target within 20 yd every 1-5 s (`du:401-414`, `spl:2041`): at least 10 wire `start 2480 by 160103` lines in "
                   "s .. s + 120 (about 80 expected); D6: rows' archers idle (R1)"),
           E("start 2480 by %d" % ARCHER_E, "wire", after=S["Watch"], before="w120", mn=2, per_caster=True,
             quote="DN6: and both archer guids (2561833 and 2561834) are among them: at least 2 distinct casters (the first guid of the brackets, the target is the second); D6")]
    for (x, y, n) in ((-580.9, -4305.1, "first"), (-576.4, -4297.8, "second"), (-571.2, -4288.8, "third")):
        mv = ["move %d %s to %.1f %.1f " % (CMD_E, mode, x, y) for mode in ("run", "?run", "walk", "?walk")]
        chk.append(E(mv[0], "wire", any_=mv[1:], after=S["Watch"], before="w120", mn=1,
                     quote="DN9: the commander walks a loop of three points (`du:229-272`): a wire `move %d run|walk to` the %s point %.1f %.1f at least once in s .. s + 120 (the "
                           "mode word and the move count per leg are in the wire log, lab point 4); D7, D12: on rows he stands (R1)" % (CMD_E, n, x, y)))
    for (k, who, t) in (("66162", "the commander", "Brace for the attack! Watch your enemy's movement!"), ("66160", "the commander", "My den mother hits harder than that!"),
                        ("66161", "the commander", "Harder! The Alliance won't be so forgiving!"), ("66158", "the archer commander", "Lok-Narash! Arms steady! Shoot!"),
                        ("66159", "the archer commander", "The night elves are quick. Shoot ahead of their movements!")):
        row = "DN10" if k in ("66162", "66160", "66161") else "DN12"
        spec = "`du:232-269`, `bt`" if row == "DN10" else "`du:276-302`, `bt`: both lines in one update, every 25-60 s (item 2)"
        chk.append(E("du say%s=yes" % k, "lua", after="rd", before="rde", mn=1,
                     quote="%s: %s says \"%s\" (%s) at least once in the 120 s (the monster-say record, benilla's text unverified; the order and gaps are in the `du order` line); "
                           "D7 / D8: rows are silent (R1)" % (row, who, t, spec)))
    s_watch = Step("Watch", "Orko stands in the Den for 120 s: the trainees stay rooted and spar, emote and shoot; the commander walks his loop and speaks, the archer commander speaks "
                            "(DN2, DN3, DN4, DN6, DN9, DN10, DN12)", acts, chk, timeout=240)

    # Pass (DN14).
    acts = [walk(E_AT[0], E_AT[1], "Orko walks from S to E, 2.8 yd from the faction-40 trainee 2561826 (on foot, 7.2 yd)"), mark("e"), w(8), mark("e8"),
            walk(S_AT[0], S_AT[1], "Orko walks back to S")]
    chk = [F("attack start by %d on player" % TRAINEE2_E, "wire", after=S["Pass"], before="e8",
             quote="DN14: no Den unit attacks a player (NOT_SELECTABLE makes `CanInitiateAttack` false, `Creature.cpp:2533-2550`): no wire `attack start by %d on player` from the walk's start "
                   "to e + 8; D9: on rows the faction-40 trainees attack players (a level 60 within 5 yd, R1)" % TRAINEE2_E),
           F("attack start by %d on player" % ARCHER_E, "wire", after=S["Pass"], before="e8",
             quote="DN14: nor the archers: no wire `attack start by %d on player` in the same window; D9" % ARCHER_E),
           F("target %d -> player" % TRAINEE2_E, "wire", after=S["Pass"], before="e8",
             quote="DN14: nor a trainee that takes Orko as its target: no wire `target %d -> player` in the same window; D9" % TRAINEE2_E)]
    s_pass = Step("Pass", "Orko walks to 2.8 yd of the faction-40 trainee 2561826 and waits 8 s: nothing attacks him (DN14)", acts, chk, timeout=90)

    steps = finish(setup, [s_sel, s_watch, s_pass])
    assert [s.name for s in steps[1:]] == list(S)
    add("du-den", "The-Den",
        "Durotar: Orko stands in the Den of Trials: its units cannot be selected, the trainees stay rooted and spar, emote and shoot, the commander walks and speaks, "
        "and nothing attacks Orko (W2, DN1-DN4, DN6, DN9, DN10, DN12, DN14)",
        steps, 210, SETUP_WHY_DEN, TRASH_WHY, {}, {}, [
            "Measures W2, DN1, DN2, DN3, DN4, DN6, DN9, DN10, DN12, DN14 (SHEET 5: Setup, Select, Watch, Pass; peon 7374 for the world proof, the Den around S = (-585.0 -4305.0)). FALLBACKs: "
            "the hop to peon 7374, god mode, the reads (`.npc aiinfo`, `.gps`). The walk to S, the selection tries and the walk to E are a player's. KNOWN FAILS: none. Since the rows update 20261114180000 (R1) the Den plays on the rows worlds too, so every judged step is expected green on both modes; "
            "an unexpected red on i3 or w1 is a rows defect to report."
            " SHEET points followed in other words: DN2 forbids the moves to a place (`move <entry> run|walk|?run|?walk|fly to`), not "
            "the bare `move <entry> ` of the sheet, so a `stop at` line (a halt in place) is no move; DN9 reads the commander's three points as `move 160102 run|walk to <x> <y>` "
            "on the wire (any of the run, walk and their `?` forms); Pass's forbids open at the walk's start, not at the arrival mark e, so a pull during the walk counts; "
            "a first-run point for DN2 on C++: the trainees' rooting sets only the movement flag, not the unit's rooted state, so it does not stop a chase; the pairs stand "
            "within melee reach of each other, so no move is expected, and a move would make DN2 red on C++ (a module defect to record, not a card fault); "
            "DN11 (the commander's facing at his third line) is not read: no clock places a shot at it (U). The Select step adds the Den Archer Commander to the sheet's two tries "
            "(DN1: every Den unit). The shots of DN7, DN8, DN13 and the first-sight `target` lines of the sparring pairs (DN3) are in the wire log, recorded, not judged. Module defects "
            "(SHEET 8.2) are recorded, not expect-failed. About 3.5 min. RERUN: the Den respawns by itself; no state is left. Not covered: DN5, DN7, DN8, DN11, DN13 (SHEET 3). "
            "Do not run it while du-peons runs on the same world."],
        depends=["core:modules/mod-zone-durotar/", "rows:20261114180000", "rows:20261117140000", "trt:crates/trt/"])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Durotar/du_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Durotar/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Lead faction: Orko (Horde): quest 5441 is Horde only; the peons, Thazz'ril and the Den are Orgrimmar's.")
    L.append("# Plays like a player: the quest dialogs, the walks, the whacks and the selection tries where the flow can be played; GM only for the setup "
             "(`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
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
    L.append('family = "du"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Durotar"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-durotar/",')
    L.append("]")
    L.append('dungeon = "Durotar"')
    L.append("depends = [")
    for d in c.depends:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-durotar"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % LEAD)
    L.append("group = false")
    L.append("")
    if c.setup:
        L.append("[setup]")
        L.append("quests_absent = %s" % tv(c.setup["quests_absent"]))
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, depends, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash, self.setup = "n/a", setup
        self.setup_why, self.trash_why, self.expect_fail, self.header, self.depends = setup_why, trash_why, expect_fail, header, depends
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, depends, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, setup, header, depends, timeout))


def main():
    card_peons()
    card_den()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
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
