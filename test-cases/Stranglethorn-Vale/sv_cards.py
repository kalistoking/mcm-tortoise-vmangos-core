import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Stranglethorn-Vale/sv_cards.py"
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

GM_OFF = [say(".gm off", "the lead is a player again: the accepts, the follow, the fights, the run away and the turn-ins are a player's"), w(1),
          say(".gm visible on", "the lead is visible first: a unit sees the lead as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names the lead: `.quest status` / `.gps` take the server's selection, the lead")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")

def hold_until(var, secs, every=0.5, mx_extra=45, mk=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)

def step_marks(names):
    """The mark `finish` puts at the start of each step (the Setup is s0 and not in `names`)."""
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    The lead selects itself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: the lead itself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2)]


def status_read(tag, qid, what):
    """The server's own quest state: the lead selects itself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def npc_info(tag, what, wait_text="npcFlags: "):
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), wait_for("chat", wait_text, 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_read(tag, what):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI, `CreatureAISelector.cpp:44-46`) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)



CFG = {  # card id: (lead, quests_rewarded, quests_absent, the lead-faction line)
    "sv-yenniku": ("Orko", [591], [592, 593],
                   "Orko (Horde): 592 and 593 are Horde only and their NPCs (Kin'weelay, Yenniku, Nimboya) are Darkspear content; trt refuses a second Horde character, so Orko plays alone"),
    "sv-transpolyporter": ("Orko", [], [],
                           "Orko (Horde): the Goblin Transponder 9173 comes only from the Horde quest 2843; the card gives it by `.additem`; Orko plays alone"),
    "sv-heart-of-hakkar": ("One", [], [8183],
                           "One (neutral content): 8183 and Molthor are for both factions"),
    "sv-stranglethorn-fever": ("One", [], [348, 349],
                               "One (neutral content): 348 / 349, Fin Fizracket and Witch Doctor Unbagwa are for both factions"),
}

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-stranglethorn-vale loaded: Yenniku's, Molthor's, the Heart's and Unbagwa's AIs, the "
    "transpolyporter pads' gate and the accept / reward hooks) and on a rows world (rows run: i3 / w1, the module not loaded: the same units run the rows of the "
    "updates 20261115040000 (SHEET 8.2 R1) and 20261116000000, in `depends` and applied on every lab world; the \"rows today\" and \"D-n: rows ... (R1)\" notes in the quotes describe a "
    "rows world before that update). The world picks the mode; the card neither cleans nor switches it, and the "
    "Setup records the subject's AI class as the world proof (W2; the pads have no creature, so sv-transpolyporter records the realm name). Quote keys: "
    "sv = modules/mod-zone-stranglethorn-vale/src/stranglethorn_vale.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, qt = the quest templates, w0516 = the "
    "prerequisite update of 591 -> 592 -> 593; the rows of SHEET 1 (W, Y, T, H, F, Q) are cited in the quotes. Setup is the shortest legal way to the subject: one hop, "
    "god mode, the premises and the AI read; the dialogs, the walks, the fights and the turn-ins are a player's, GM off. A quest's server state is read by "
    "`.quest status` (never `.quest complete` as a premise: it leaves spell-cast counters at 0). The speakers' lines as benilla shows them and the dialogs' texts are "
    "unverified until a first run, so the monster-say record matches a plain word of each text, and no window waits for a line one mode may never produce. A read of a "
    "spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not and the client drops it at the next visibility pass, "
    "`GameObject.cpp:1278-1284`). Every window hangs on a mark set inside its own step; a chat forbid has a `.gps` reply inside its window. The checks that read a "
    "clock window from a mark an `until` sets start 2 s before it (the mark is a moment seen). Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. "
    "The four cards of the zone touch different units and places and may run in parallel, except that sv-yenniku and sv-transpolyporter share Orko and "
    "sv-heart-of-hakkar and sv-stranglethorn-fever share One: one after the other per character. `depends` holds the module, the rows updates 20261115040000 (R1) "
    "and 20261116000000, and the runner. Every judged step is expected green on both modes.")


# ==== Stranglethorn Vale pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "sv_floor.tsv"), "test-cases/Stranglethorn-Vale/sv_cards.py", check=CHECK_ONLY)

# ---- the places and the units (sql/base creature / gameobject rows, the module's literals)
YEN_G, KIN_G, NIM_G = 1235, 722, 630          # Yenniku, Kin'weelay, Nimboya (creature guids)
YEN_AT = (-13650.9, -268.997, 8.30)           # Yenniku's spawn
MOL_G, MOL_E = 391, 14875                     # Molthor
MOL_AT = (-11812.3, 1260.91)                  # his spawn
P6 = (-11825.6, 1323.25)                      # points 6 / 7 of his path
HEART_AT = (-11818.55, 1344.40)               # the Heart of Hakkar's spot
UNB_G, FIN_G = 1219, 542                      # Witch Doctor Unbagwa, Fin Fizracket
UNB = "Witch Doctor Unbagwa"
# The player's loot is 1.12's shift-click auto-loot, set as the client's own switch `autoLootDefault` (benilla ui_loot: each row is taken as
# the window opens); a scripted LootSlot is only the bind-on-pickup confirm (benilla script/loot.rs), so without it the window opens and nothing is taken.
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"
GOR, KON, MOK = "Enraged Silverback Gorilla", "Konda", "Mokk the Savage"
BB_PAD, BB_LAND = (-14468.0, 457.873), (-14462.0, 460.0, 16.0)
DM_PAD, DM_LAND = (-5096.71, 750.027), (-5100.3, 754.3, 260.55)
# where the pads' teleports put the player (read by `.gps` in a run: 5.3 and 3.8 yd from the landings the hops use)
DM_ARRIVE, BB_ARRIVE = (-5095.58, 756.76), (-14460.0, 463.28)
GO_BB = FLOOR.go(0, BB_LAND[0], BB_LAND[1], BB_LAND[2], "the Booty Bay landing, 6.4 yd from the pad")
GO_DM = FLOOR.go(0, DM_LAND[0], DM_LAND[1], DM_LAND[2], "the Dun Morogh landing, 5.6 yd from the pad")
assert 6 <= math.hypot(BB_LAND[0] - BB_PAD[0], BB_LAND[1] - BB_PAD[1]) <= 7
assert 5 <= math.hypot(DM_LAND[0] - DM_PAD[0], DM_LAND[1] - DM_PAD[1]) <= 6


def _off(dx, dy):
    return (YEN_AT[0] + dx, YEN_AT[1] + dy)


# Back: the way 15 yd off Yenniku is the flattest of four (the floor under each, vmapfloor); a slope or a wall would spoil the walk
_BACK = []
for _dx, _dy in ((15, 0), (-15, 0), (0, 15), (0, -15)):
    _p = _off(_dx, _dy)
    _BACK.append((abs(FLOOR.z(0, _p[0], _p[1], YEN_AT[2], "15 yd off Yenniku") - YEN_AT[2]), _p))
BACK_AT = min(_BACK)[1]

CLS_YEN = ("mob_yennikuAI", ["CreatureEventAI"])
CLS_MOL = ("npc_molthorAI", ["AggressorAI", "ReactorAI", "CreatureEventAI", "NullCreatureAI"])
CLS_UNB = ("npc_witch_doctor_unbagwaAI", ["AggressorAI", "ReactorAI", "CreatureEventAI", "NullCreatureAI"])

TXT = {  # the monster-say / -yell record: pattern (plain find) per text (benilla's client: unverified)
    "10473": "only one step remains",
    "10474": "Begin the ritual",
    "10537": "slayer of Hakkar",
    "apes": "Here come de apes",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_SV = (
    _pat() + "trtSay = {} trtCnt = {} trtDie = {} trtDn = 0 trtDH = 0 trtAoeN = 0 trtAoe = 0 trtLs = GetTime() trtWs = GetTime() "
    # the record: monster says and yells (the time of the first hearing), the `.gps` parse (place and map), the faction of `.npc info`,
    # the deaths by name ("X dies." lines only), the hits Unbagwa takes, the player's own blows (a hit or a miss naming the selected foe)
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES', 'CHAT_MSG_COMBAT_CREATURE_VS_CREATURE_HITS' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, f = string.find(m, 'Faction: (%d+)') if f then trtFac = tonumber(f) trtFacT = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then local _, _, n = string.find(m, '^(.+) dies%.') "
    "if n then trtDie[n] = (trtDie[n] or 0) + 1 trtDn = trtDn + 1 trtDT = GetTime() trtLs = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then "
    "if trtNm and string.find(m, trtNm, 1, true) then trtHR = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_CREATURE_VS_CREATURE_HITS' then if string.find(m, '" + UNB + " for', 1, true) then "
    "local _, _, d = string.find(m, 'for (%d+)') trtDH = trtDH + (tonumber(d) or 0) end "
    "else for k, p in pairs(trtPat) do if string.find(m, p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() end end end end end) end "
    "trtSay = {} trtCnt = {} trtDie = {} trtDn = 0 trtDH = 0 return 'watch' end "
    "function trtsaid(k) return trtSay[k] ~= nil end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'sv say' .. k .. '=none' end if not b then return 'sv say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'sv say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'sv say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    # the accept and the turn-in by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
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
    # the bag scan (benilla has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the use of an item by its bag slot, a player's right click (benilla has no UseItemByName); true once used
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return true end end end return false end "
    # the lead's place by `.gps` on a unit: one read per tick, the last reply judged; two replies in a row within `r` yd of the point stop the run (trtP6)
    "function trtpn(name, x, y, r) if UnitName('target') ~= name then TargetByName(name, true) return false end FollowUnit('target') "
    "if trtGX then local d = math.sqrt((trtGX - x) ^ 2 + (trtGY - y) ^ 2) trtDl = d if d <= r then trtNr = (trtNr or 0) + 1 else trtNr = 0 end "
    "if trtNr >= 2 then trtP6 = GetTime() return true end end trtGX = nil trtGY = nil trtGZ = nil SendChatMessage('.gps', 'SAY') return false end "
    # the lead's own distance to a point as a word (the pads): read by `.gps` on the lead
    "function trtdist(x, y, r, tag) if not (trtGX and trtGY) then return 'sv ' .. tag .. ' noread' end local d = math.sqrt((trtGX - x) ^ 2 + (trtGY - y) ^ 2) "
    "if d <= r then return 'sv ' .. tag .. ' ok d=' .. string.format('%.1f', d) end return 'sv ' .. tag .. ' off d=' .. string.format('%.1f', d) end "
    # a tolerant read of the player's buffs by name (the tooltip route; a client that cannot be read says so, never a false yes)
    "function trtbuff(n) local ok, r = pcall(function() if not trtTT then trtTT = CreateFrame('GameTooltip', 'trtTipTT', nil, 'GameTooltipTemplate') end "
    "for i = 1, 32 do local t = UnitBuff('player', i) if not t then return 'no' end trtTT:SetOwner(UIParent, 'ANCHOR_NONE') trtTT:SetUnitBuff('player', i) "
    "local l = getglobal('trtTipTTTextLeft1') if l and l:GetText() == n then return 'yes' end end return 'no' end) "
    "if ok then return 'sv buff=' .. tostring(r) end return 'sv buff=notip' end "
    # one tick of a wave's fight (Unbagwa's gorillas): the nearest hostile within 28 yd selected (only the three names of the event), the swing started once
    # per pick after three ticks in a row within 9.9 yd (a swing from beyond reach is refused, and a foe still running in is not swung at), started again
    # while no blow of the lead's (a hit or a miss in the combat log) has named the foe for 4.5 s, at most once in 2.5 s. True when the wave's deaths are in
    # (`ng` gorillas in all, and `sp` once), when 50 s pass with no foe in sight and no death (the event did not run), or at once after the FALLBACK blow
    # of the wave (`.aoedamage 20000 40`, the player's valid targets only: Unbagwa is friendly): 1000 hits on him or 75 s since the wave's start, at most once in 5 s
    "function trtfw(ng, sp) local g = trtDie['" + GOR + "'] or 0 "
    "if g >= ng and (not sp or (trtDie[sp] or 0) >= 1) then trtKT = trtDT or GetTime() return true end "
    "if GetTime() - trtLs > 50 then trtKT = GetTime() trtStale = true return true end "
    "if (trtDH >= 1000 or GetTime() - trtWs >= 75) and GetTime() - trtLs <= 15 and GetTime() - trtAoe >= 5 then trtDH = 0 trtAoe = GetTime() trtAoeN = trtAoeN + 1 "
    "SendChatMessage('.aoedamage 20000 40', 'SAY') end "
    "local function ok() local n = UnitName('target') return UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 "
    "and (n == '" + GOR + "' or n == '" + KON + "' or n == '" + MOK + "') end "
    "if not ok() then trtFs = nil trtNc = 0 TargetNearestEnemy() if not ok() then ClearTarget() return false end end "
    "trtLs = GetTime() trtNm = UnitName('target') "
    "if CheckInteractDistance('target', 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end "
    "if trtNc >= 3 and (not trtFs or (GetTime() - (trtHR or 0) >= 4.5 and GetTime() - (trtSwT or 0) >= 2.5)) then trtFs = true trtSwT = GetTime() AttackTarget() end "
    "return false end "
    "trtNr = 0 trtNc = 0 return 'sv helpers'")

SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"


def at(var, secs, mk=None):
    """Hold the step until `secs` s after the stamp `var` (every 0.5 s); with `mk` the until's mark, which a window reads 2 s early."""
    return hold_until(var, secs, mk=mk)


def hop(go, what):
    """A GM hop to a place, then a player again; 2 s before anything is judged (a GM is sent what a player is not, GameObject.cpp:1278-1284)."""
    return [say(".gm on", "FALLBACK, a GM hop: %s" % what), w(1), say(go, "the hop: %s" % what), w(6), say(".gm off", "a player again"), w(1),
            say(".gm visible on", "visible first: a unit sees the lead as it sees any player"), w(1), w(2)]


def bag(tag, ids, what):
    """The bag counts of items as a word 'sv <tag> <id>=<n> ...' (a record the checks read)."""
    code = "return 'sv %s ' .. " % tag + " .. ' ' .. ".join("'%d=' .. trtcount(%d)" % (i, i) for i in ids)
    return lread(tag, code, what)


def dialog_accept(guid, title, mk, who):
    return [click(guid, "the player's click on %s opens the dialog" % who),
            until("local r = trtaccept('%s') return r == 'accepted'" % title, every=2, mx=10, mk=mk,
                  c="the player presses Accept on \"%s\" (the dialog's flow; its texts are benilla's, unverified)" % title), w(1)]


def dialog_reward(guid, title, mk, who, var=None):
    """The turn-in: a click, then the dialog's ticks until the reward is taken; `var` stamps the moment (a Lua global)."""
    stamp = ("%s = GetTime() " % var) if var else ""
    return [click(guid, "the player's click on %s opens the dialog" % who),
            until("local r = trtturnin('%s') if r == 'reward' then %s end return r == 'reward'" % (title, stamp.strip() or "trtTI = GetTime()"),
                  every=2, mx=15, mk=mk, c="the player completes and takes the reward of \"%s\" (the dialog's flow; its texts are benilla's, unverified)" % title), w(1)]


def P83():
    return E("Faction: 83.", "chat", after="y1", before="y1e", mn=1, premise=True,
             quote="the gem worked: Yenniku read faction 83 at g + 2 s (Y1); otherwise the quests after it cannot be judged")


# ---------------------------------------------------------------------------------------------------------------------------------------- sv-yenniku
def card_yenniku():
    S = step_marks(["Accept", "Gem", "Soul", "Back", "Turn-in"])

    # Setup
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_SV, "the card's Lua helpers: the speech record, the `.gps` and faction parse, the dialogs, the bag scan"),
            lua("return trtwatch()", "the record is armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".additem 3912 -1", "FALLBACK, setup: no Soul Gem 3912 is left from an earlier run"), w(1),
            say(".additem 3913 -1", "FALLBACK, setup: no Filled Soul Gem 3913 is left"), w(1),
            say(".go creature %d" % KIN_G, "FALLBACK, setup: the one hop to Kin'weelay (no game_tele names the place)"), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += status_read("q1", 591, "the prerequisite 591 is rewarded")
    acts += bag("b0", [3912, 3913], "no gem in the bags before the accept")
    acts += gps_probe("sg") + [mark("su")]
    chk = [E("Rewarded: Yes", "chat", after="q1", before="q1e", mn=1, premise=True,
             quote="591 is rewarded (the Setup's quest rows), the prerequisite of 592 (`w0516:490-495`); otherwise cannot judge"),
           E("sv b0 3912=0 3913=0", "lua", after="b0", before="b0e", mn=1, premise=True,
             quote="no Soul Gem and no Filled Soul Gem in the bags: 592 gives the first at the accept and 593 turns it into the second; otherwise an earlier run is left and the card cannot be judged"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to Kin'weelay, the prerequisite and the bags read", acts, chk, control=True)

    # Accept
    acts = [lua("trtGX = nil return 'sv accept armed'", "no earlier read is left")]
    acts += dialog_accept(KIN_G, "Saving Yenniku", "acc", "Kin'weelay")
    acts += status_read("q2", 592, "Q: the quest as the server holds it after the accept")
    acts += bag("b1", [3912], "the source item 3912 is in the bags after the accept")
    chk = [E("Quest ID: 592 - [INCOMPLETE]", "chat", after="q2", before="q2e", mn=1,
             quote="the accept of 592 \"Saving Yenniku\" (Kin'weelay gives it, `qt` 592): the server holds it INCOMPLETE (`Commands.cpp:4276`)"),
           E("sv b1 3912=1", "lua", after="b1", before="b1e", mn=1,
             quote="the accept gives the source item, the Soul Gem 3912 (Y1's premise, `w0516:490-495`); the dialog's text is benilla's and unverified, so the bag is the read")]
    s_acc = Step("Accept", "Orko accepts 592 \"Saving Yenniku\" from Kin'weelay: the Soul Gem is in the bags", acts, chk, timeout=120)

    # Gem
    acts = [say(".gm on", "FALLBACK, a GM hop to Yenniku"), w(1), say(".go creature %d" % YEN_G, "the hop to Yenniku (guid %d)" % YEN_G), w(8)]
    acts += [pick("Yenniku", every=0.5, mx=16), w(0.5)]
    acts += aiinfo_read("ai", "the selected Yenniku (W2)")
    acts += npc_info("ni", "his faction before the gem (28)")
    acts += list(GM_OFF) + [w(2)]
    acts += [pick("Yenniku", every=0.5, mx=16), w(0.5)]
    acts += [lua("trtU = 0 trtFac = nil trtG = nil return 'sv gem armed'", "the gem's clocks start afresh"),
             until("if trtFac == 83 then trtG = trtG or GetTime() return true end if UnitName('target') ~= 'Yenniku' then TargetByName('Yenniku', true) return false end "
                   "if GetTime() - trtU >= 8 then trtU = GetTime() trtuse(3912) end trtFac = nil SendChatMessage('.npc info', 'SAY') return false",
                   every=2, mx=12, mk="g",
                   c="Orko uses the Soul Gem on the selected Yenniku (again every 8 s while he is not friendly yet) and reads his faction by `.npc info` every 2 s: "
                     "mark g at the first read of 83 (the cast lands about 0 - 2 s before it)"),
             lua("trtG = trtG or GetTime() return 'sv g clock'", "the clock of the gem, the first read of 83 (set if the loop ran out)")]
    acts += [at("trtG", 2)] + npc_info("y1", "Y1: his faction at g + 2 s")
    acts += [at("trtG", 3.5)] + lread("y2", "return 'sv y2 combat=' .. (UnitAffectingCombat('target') and 'yes' or 'no') .. ' ' .. tostring(UnitName('target'))",
                                      "Y2: Yenniku (selected) is out of combat at g + 3 s")
    acts += [mark("y3"), A({"shot": "y3"}, "Y3: Yenniku with the stun emote state (64) at g + 3 s, by eyes (no client call reads an NPC's emote state)")]
    chk = [E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           E(CLS_YEN[0], "chat", any_=CLS_YEN[1], after="ai", before="aie", mn=1, premise=True,
             quote="W2: Yenniku answers `.npc aiinfo` with %s (the C++ world: the module's GetAI) or %s (the rows world: his event row 9026110); neither, and the world cannot be judged" % (CLS_YEN[0], " / ".join(CLS_YEN[1]))),
           E("Faction: 28.", "chat", after="ni", before="nie", mn=1, premise=True, quote="before the gem Yenniku has his template faction 28 (`w0516`); otherwise an earlier run's gem is still on him and the card cannot be judged"),
           E("Faction: 83.", "chat", after="y1", before="y1e", mn=1,
             quote="Y1: the Soul Gem's 3607 on Yenniku from a player with 592 incomplete: faction 83 (`sv:56-68`; rows: event 9026110, condition 9026801, SET_FACTION 83): `.npc info` at g + 2 s says \"Faction: 83.\"; equal on both"),
           E("sv y2 combat=no", "lua", after="y2", before="y2e", mn=1,
             quote="Y2: his fight stops and his threat list is cleared (`sv:63-64`; rows: COMBAT_STOP, `ScriptCommands.cpp:3165-3169`): Yenniku selected is not in combat at g + 3 s"),
           EYES("y3", "Y3: Yenniku stands with the emote state STUN (64) for the 60 s (`sv:62`; rows: FIELD_SET 148 = 64); read by eyes, no client call reads an NPC's emote state")]
    s_gem = Step("Gem", "Orko uses the Soul Gem on Yenniku: faction 83 and out of combat (W2, Y1-Y3)", acts, chk, timeout=240)

    # Soul
    acts = [pick("Yenniku", every=0.5, mx=16), w(0.5)]
    acts += dialog_accept(YEN_G, "Filling the Soul Gem", "acc2", "Yenniku (593, \"Filling the Soul Gem\")")
    acts += dialog_reward(YEN_G, "Filling the Soul Gem", "sr", "Yenniku")
    acts += [w(2)] + bag("b2", [3912, 3913], "Q1: the gem is taken and the filled gem is given")
    chk = [P83(), E("sv b2 3912=0 3913=1", "lua", after="b2", before="b2e", mn=1,
             quote="Q1: after the gem Yenniku offers 593; its turn-in takes the Soul Gem 3912 and gives the Filled Soul Gem 3913 (`qt` 593, `w0516:496-501`; rows the same): 3912 is 0 and 3913 is 1 in the bags")]
    s_soul = Step("Soul", "Orko takes 593 from Yenniku and turns it in: 3912 goes, 3913 comes (Q1)", acts, chk, timeout=200)

    # Back
    acts = [pick("Yenniku", every=0.5, mx=16), w(0.5), walk(BACK_AT[0], BACK_AT[1], "Orko walks 15 yd off Yenniku (the flattest of four ways, the floor read) and keeps him selected"),
            lua("trtFac = nil trtF28 = nil return 'sv back armed'", "the last faction read goes")]
    acts += [at("trtG", 54),
             until("if trtFac == 28 then trtF28 = trtF28 or GetTime() return true end if UnitName('target') ~= 'Yenniku' then TargetByName('Yenniku', true) return false end "
                   "trtFac = nil SendChatMessage('.npc info', 'SAY') return false", every=1, mx=30, mk="y4",
                   c="Y4: from g + 54 s Orko reads his faction by `.npc info` every second until it is 28 again (mark y4 at that read), at most 30 s")]
    acts += lread("y4d", "local d = trtF28 and trtG and (trtF28 - trtG) if not d then return 'sv y4=none' end if d >= 57 and d <= 66 then return 'sv y4=ok dt=' .. string.format('%.1f', d) end "
                         "return 'sv y4=off dt=' .. string.format('%.1f', d)", "Y4: the seconds from the gem to the read of 28 (57 .. 66)")
    acts += [say(".gm on", "FALLBACK: he is hostile again, a GM is not pulled"), w(1)]
    chk = [P83(), E("Faction: 28.", "chat", after="y4", within=2, mn=1,
             quote="Y4: at +60 s he evades and his faction goes back to 28 (`sv:77-84`; rows: `generic_scripts` 9026801 at +60, faction 0 = the template's 28): `.npc info` says \"Faction: 28.\" in g + 58 .. g + 66 s; equal on both"),
           E("sv y4=ok", "lua", after="y4d", before="y4de", mn=1, quote="Y4: and the read came 57 .. 66 s after the gem (the 60 s, the 2 s of the loop's read, the tick)")]
    s_back = Step("Back", "Orko walks 15 yd off: Yenniku is hostile again 60 s after the gem (Y4)", acts, chk, timeout=240)

    # Turn-in
    acts = [say(".go creature %d" % NIM_G, "FALLBACK, a GM hop to Nimboya (guid %d)" % NIM_G), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += dialog_reward(NIM_G, "Saving Yenniku", "tr", "Nimboya")
    acts += [w(2)] + status_read("q3", 592, "Q2: the quest as the server holds it after the turn-in")
    chk = [E("sv b2 3912=0 3913=1", "lua", after="b2", before="b2e", mn=1, premise=True,
             quote="the Filled Soul Gem 3913 is in the bags (Q1); otherwise 592 cannot be turned in and the step cannot be judged"),
           E("Rewarded: Yes", "chat", after="q3", before="q3e", mn=1,
             quote="Q2: 592 is turned in to Nimboya with the Filled Soul Gem 3913 (`qt` 592, `w0516:490-495`): `.quest status 592` says Rewarded: Yes")]
    s_tin = Step("Turn-in", "Orko turns 592 in to Nimboya: the server holds it rewarded (Q2)", acts, chk, timeout=200)

    steps = finish(setup, [s_acc, s_gem, s_soul, s_back, s_tin])
    assert [s.name for s in steps[1:]] == list(S)
    add("sv-yenniku", "Saving-Yenniku",
        "Stranglethorn Vale: Orko frees Yenniku with the Soul Gem, he is friendly for 60 s and hostile again, and 592 is turned in (W2, Y1, Y2, Y4, Q1, Q2)",
        steps, 200, SETUP_WHY, TRASH_YEN, {}, [
            "Measures W2, Y1-Y4, Q1, Q2 (SHEET 5: Setup, Accept, Gem, Soul, Back, Turn-in; Yenniku guid %d, Kin'weelay guid %d, Nimboya guid %d). Lead faction: Orko (Horde): 592 and 593 are "
            "Horde only and their NPCs are Darkspear content; a second Horde character is refused by the runner, so Orko plays alone. Setup removes 3912 and 3913 and reads 591 rewarded. The Gem step "
            "hops to Yenniku as a GM, selects him, reads W2 (`.npc aiinfo`) and his faction 28, then plays as a player: the Soul Gem is used on him (again every 8 s until the read says 83; the item is "
            "used from its bag slot (a right click: benilla's client has no use by name), the cast is not read from the combat log: mark g is the first read of 83, so it is 0 - 2 s after the cast, and the clocks of Y2 and Y4 start there). Y3 is a shot by eyes. "
            "Back reads his faction by `.npc info` every second from g + 54 s and judges the read at 57 .. 66 s after g; Orko walks 15 yd off first (the flattest of four ways by the server floor). "
            "KNOWN FAILS: none: the rows (r150, and 20261115040000 for D1, the emote an evade inside the 60 s now clears) equal the C++ for every judged clause; D1 is not touched by the card. Y5-Y7 are not covered "
            "(U / E rows). About 3 min. RERUN: Yenniku is hostile again at once; 592 is turned in, so a rerun needs the quest rows reset by the Setup." % (YEN_G, KIN_G, NIM_G)])


TRASH_YEN = ("Orko meets Yenniku as a GM and then as a god-mode player; the Bloodscalps around him are grey to a level 60 (no pull is expected from the hop spot, a first run confirms), "
             "and every hostile the card meets is a subject")


# ---------------------------------------------------------------------------------------------------------------------------------------- sv-transpolyporter
def pad_step(k, name, text, go, pad, land, dest, have, what):
    """One pad: a hop to the landing, the bag set, a walk onto the pad, 8 s (two 4 s cooldowns), the place read by `.gps`.
    `have` is True when the Transponder 9173 is in the bags; `what` is the check's quote."""
    acts = [say(".gm on", "FALLBACK, a GM hop: %s" % what), w(1), say(go, "the hop to the landing, 5.6 - 6.4 yd off the pad (never on it)"), w(6)]
    if have:
        acts += [lua("if trtcount(9173) < 1 then SendChatMessage('.additem 9173', 'SAY') end return 'sv give'", "the Goblin Transponder 9173 is in the bags"), w(2)]
    else:
        acts += [lua("local n = trtcount(9173) if n > 0 then SendChatMessage('.additem 9173 -' .. n, 'SAY') end return 'sv take'", "the Goblin Transponder 9173 is out of the bags (the count it holds: a larger count than it holds removes nothing)"), w(2)]
    acts += [say(".gm off", "a player again: the pad is walked onto by a player"), w(1), say(".gm visible on", "visible first"), w(1), w(2)]
    acts += bag("hv" + k, [9173], "the bag as the pad meets it")
    acts += [walk(pad[0], pad[1], "Orko walks onto the pad (%.1f, %.1f)" % pad), mark("st" + k), w(8)]
    acts += [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "Orko's own place: the `.gps` reads the selection, Orko"), w(0.5), mark("pd" + k),
             say(".gps", "FALLBACK, a GM read: Orko's place and map, a chat line inside the window"), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
             lua(("return trtdist(%.2f, %.2f, 3, 'pad')" % (dest[0], dest[1])), "the distance (2D) to the point the step expects"), w(1), mark("pde" + k)]
    chk = [E("sv hv%s 9173=%d" % (k, 1 if have else 0), "lua", after="hv" + k, before="hv" + k + "e", mn=1, premise=True,
             quote="the Transponder is %s the bags as the step needs; otherwise cannot judge" % ("in" if have else "out of")),
           E("Map: 0 (", "chat", after="pd" + k, before="pde" + k, mn=1, premise=True, quote="the reply names map 0, Eastern Kingdoms (both pads stand on it)"),
           E("sv pad ok", "lua", after="pd" + k, before="pde" + k, mn=1, quote=what)]
    return Step(name, text, acts, chk, timeout=120)


def card_transpolyporter():
    S = step_marks(["NoItemBB", "ItemBB", "ItemDM", "NoItemDM"])
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_SV, "the card's Lua helpers: the speech record, the `.gps` parse, the bag scan"),
            lua("return trtwatch()", "the record is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".additem 9173 -9", "FALLBACK, setup: no Goblin Transponder 9173 in the bags"), w(1),
            mark("ai", "the `lab` precondition's window: no knob boss stands in Stranglethorn Vale and the card has no creature subject, so no lab line may come (no `.npc aiinfo` with nothing selected)"), w(1)]
    acts += list(GM_OFF) + [w(2)]
    acts += bag("b0", [9173], "no Transponder before the first pad")
    acts += [lua("return 'sv realm=' .. tostring(GetRealmName())", "a record, not judged: the realm name of the run's world (the card has no creature subject, so the world is named by the run and by the boot line)"), w(1)]
    chk = [E("sv b0 9173=0", "lua", after="b0", before="b0e", mn=1, premise=True, quote="no Transponder in the bags at the start; otherwise cannot judge"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the bags read, the world named (no creature subject)", acts, chk, control=True)

    n_bb = pad_step("1", "NoItemBB", "Orko walks onto the Booty Bay pad without the Transponder: nothing happens (T2)", GO_BB, BB_PAD, BB_LAND, BB_PAD, False,
                    "T2: Orko stands on the Booty Bay pad without 9173 (the C++ gate: `sv:157-159`, the pad's OnUse returns true with nothing cast): 8 s later (two 4 s cooldowns) `.gps` puts him within 3 yd of the pad (-14468, 457.9); "
                    "rows: the trap's target condition of 20261115040000 refuses a non-holder (D3: before it he was carried away)")
    i_bb = pad_step("2", "ItemBB", "Orko walks onto the Booty Bay pad with the Transponder: he is carried to Dun Morogh (T1)", GO_BB, BB_PAD, BB_LAND, DM_ARRIVE, True,
                    "T1: with 9173 in the bags the Booty Bay pad casts Teleport to Gnomeregan (`sv:148-156`, `GameObject.cpp:540-640`; rows: the trap): 8 s later `.gps` puts Orko within 3 yd of the pad's arrival point in Dun Morogh (-5095.6, 756.8); equal on both")
    i_dm = pad_step("3", "ItemDM", "Orko walks onto the Dun Morogh pad with the Transponder: he is carried to Booty Bay (T3)", GO_DM, DM_PAD, DM_LAND, BB_ARRIVE, True,
                    "T3: with 9173 in the bags the Dun Morogh pad casts Teleport to Booty Bay (`sv:148-156`; rows: the trap): 8 s later `.gps` puts Orko within 3 yd of the pad's arrival point in Booty Bay (-14460, 463.3); equal on both")
    n_dm = pad_step("4", "NoItemDM", "Orko walks onto the Dun Morogh pad without the Transponder: nothing happens (T4)", GO_DM, DM_PAD, DM_LAND, DM_PAD, False,
                    "T4: Orko stands on the Dun Morogh pad without 9173 (`sv:157-159`): 8 s later `.gps` puts him within 3 yd of the pad (-5096.7, 750.0); rows: the trap's target condition refuses a non-holder (D3: before it he was carried to Booty Bay)")

    steps = finish(setup, [n_bb, i_bb, i_dm, n_dm])
    assert [s.name for s in steps[1:]] == list(S)
    add("sv-transpolyporter", "Transpolyporter",
        "Stranglethorn Vale: the two Transpolyporter pads carry Orko only with the Goblin Transponder (T1-T4)",
        steps, 120, SETUP_WHY, TRASH_PAD, {}, [
            "Measures T1-T4 (SHEET 5: Setup, NoItemBB, ItemBB, ItemDM, NoItemDM; the pads 11011 and 32371). Lead faction: Orko (Horde): the Goblin Transponder 9173 comes from the Horde quest 2843; "
            "the card gives it by `.additem`. Every step starts with a GM hop to the pad's landing (5.6 - 6.4 yd off it, never on it: a GM on a pad counts as a player, T5), the bag set, `.gm off` and 2 s, then "
            "Orko walks onto the pad as a player, waits 8 s (two 4 s cooldowns) and reads his place by `.gps` (within 3 yd of the expected point). A step hops at its start, so a rows pad that carried him "
            "away does not break the next step. No creature subject exists, so the world is not read by `.npc aiinfo`: the realm name is recorded and the lab’s boot-line read names the mode. "
            "KNOWN FAILS: none. The rows update 20261115040000 (R1, in `depends`) gives the pads' trap its target condition (D3), so NoItemBB and NoItemDM (T2, T4), red on a rows world "
            "before it, are expected green as on C++; T1 and T3 are green on both. Open, not judged: on a rows world the trap still fires for a non-holder and takes its cooldown "
            "(sl-rows open item 2, a core condition column); each step hops away and waits 8 s, so no holder step meets that cooldown. About 2 min. RERUN: Orko ends each step on a landing or a pad; run the card from the start."])


TRASH_PAD = ("both landings stand in a town or on open ground with nothing hostile within 23 yd (a first run confirms), and every hostile the card meets is a subject; "
             "the card meets none")
def render(c):
    L = []
    lead = CFG[c.cid][0]
    L.append("# GENERATED by test-cases/Stranglethorn-Vale/sv_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Stranglethorn-Vale/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Lead faction: %s." % CFG[c.cid][3])
    L.append("# Plays like a player: the quest dialogs, the follow, the fights and the turn-ins where the flow can be played; GM only for the setup "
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
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-stranglethorn-vale"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sv"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Stranglethorn-Vale"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-stranglethorn-vale/",')
    L.append("]")
    L.append('dungeon = "Stranglethorn-Vale"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-stranglethorn-vale/", "rows:20261115040000", "rows:20261116000000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % lead)
    L.append("group = false")
    L.append("")
    if CFG[c.cid][1] or CFG[c.cid][2]:
        L.append("[setup]")
        if CFG[c.cid][1]:
            L.append("quests_rewarded = %s" % CFG[c.cid][1])
        if CFG[c.cid][2]:
            L.append("quests_absent = %s" % CFG[c.cid][2])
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = "n/a"
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout))


# ---------------------------------------------------------------------------------------------------------------------------------------- sv-heart-of-hakkar
def P_F0(tag="f2"):
    """The premise of the steps after the reward: Molthor's npc flags are 0 (the escort started)."""
    return E("npcFlags: 0.", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the escort started: Molthor's npc flags are 0 at the reward + 1 s (the Reward step's read, H2); otherwise (rows today) there is no escort to judge")


def P_P6():
    return E("sv p6=ok", "lua", after="p6r", before="p6re", mn=1, premise=True,
             quote="Molthor reached point 6 (the Run step's read: two `.gps` replies within 2 yd of it, H3); otherwise the ritual never started and the step cannot be judged")


def card_heart():
    S = step_marks(["Accept", "Reward", "Run", "Kneel", "Ritual", "Blast", "Yell", "Ritual end", "Home"])

    # Setup
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_SV, "the card's Lua helpers: the speech record, the `.gps` parse, the dialogs, the buff read"),
            lua("return trtwatch()", "the record is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".unaura 24425", "FALLBACK, setup: a former run's Spirit of Zandalar (it lasts about 2 h) is taken off One"), w(1),
            say(".additem 19948 -1", "FALLBACK, setup: no former run's 8183 reward is left (unique: a second reward is refused and the escort never starts)"), w(1),
            say(".additem 19949 -1", "FALLBACK, setup: no former run's 8183 reward is left (unique: a second reward is refused and the escort never starts)"), w(1),
            say(".additem 19950 -1", "FALLBACK, setup: no former run's 8183 reward is left (unique: a second reward is refused and the escort never starts)"), w(1),
            say(".additem 19802 -1", "FALLBACK, setup: no Heart of Hakkar 19802 is left"), w(1),
            say(".additem 19802", "FALLBACK, setup: the Heart of Hakkar 19802, the item that starts 8183"), w(1),
            say(".go creature %d" % MOL_G, "FALLBACK, setup: the one hop to Molthor (guid %d; no game_tele names the place)" % MOL_G), w(8),
            pick("Molthor", every=0.5, mx=16), w(0.5)]
    acts += aiinfo_read("ai", "the selected Molthor (W2)")
    acts += npc_info("ni", "his flags and faction before the reward")
    acts += [mark("sg")]
    acts += list(GM_OFF) + [w(2), mark("sq")]
    acts += gps_probe("sp") + [mark("su")]
    chk = [E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           E(CLS_MOL[0], "chat", any_=CLS_MOL[1], after="ai", before="aie", mn=1, premise=True,
             quote="W2: Molthor answers `.npc aiinfo` with %s (the C++ world: the module's GetAI) or %s (the rows world: EventAI from R1; before it his template's AI); neither, and the world cannot be judged" % (CLS_MOL[0], " / ".join(CLS_MOL[1]))),
           E("npcFlags: 3.", "chat", after="ni", before="nie", mn=1, premise=True, quote="at rest Molthor is a quest giver and a gossip NPC (npc flags 3); otherwise an earlier run's escort is not over and the card cannot be judged"),
           E("Faction: 1574.", "chat", after="ni", before="nie", mn=1, premise=True, quote="at rest Molthor has faction 1574; otherwise cannot judge"),
           E("seen 15080 ", "wire", after="s0", before="sg", mn=2, per_unit=True, premise=True,
             quote="the two static Servants of the Hand 15080 (guids 723 and 385) are seen while One is a GM at Molthor: the Setup's record of the servants the ritual's four are told apart from (H8); otherwise cannot judge"),
           F("seen 15069 ", "wire", after="sq", before="su", premise=True,
             quote="no Heart of Hakkar 15069 is seen from 2 s after `.gm off` to the Setup's end: nothing summons it before the ritual (H6); otherwise an earlier run's ritual is still there; a `.gps` reply is inside the window"),
           F("seen 15073 ", "wire", after="sq", before="su", premise=True,
             quote="no Pat's Hellfire Guy 15073 is seen over the same window (H9); otherwise an earlier ritual is still there"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the Heart of Hakkar in the bags, one hop to Molthor, his AI class, flags and faction read (W2)", acts, chk, control=True)

    # Accept
    acts = [lua("trtGX = nil return 'sv accept armed'", "no earlier read is left"), lua("return trtuse(19802) and 'sv use=yes' or 'sv use=none'", "One uses the Heart of Hakkar 19802 from its bag slot (a right click): the item starts 8183"), w(2),
            until("local r = trtaccept('The Heart of Hakkar') return r == 'accepted'", every=2, mx=10, mk="acc",
                  c="One presses Accept on 8183 \"The Heart of Hakkar\" (the item's dialog; its texts are benilla's, unverified)"), w(1)]
    acts += lread("ql", "ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) if t == 'The Heart of Hakkar' then return 'sv log=yes' end end return 'sv log=no'",
                  "the quest log holds \"The Heart of Hakkar\"")
    acts += status_read("q2", 8183, "the quest as the server holds it after the accept")
    chk = [E("sv log=yes", "lua", after="ql", before="qle", mn=1, quote="the item's accept puts 8183 \"The Heart of Hakkar\" in the quest log (the item start of 8183, SHEET 1.8)"),
           E("Quest ID: 8183 - [", "chat", after="q2", before="q2e", mn=1, quote="and the server holds it (`.quest status`, `Commands.cpp:4276`)")]
    s_acc = Step("Accept", "One uses the Heart of Hakkar and accepts 8183: it is in the quest log", acts, chk, timeout=120)

    # Reward
    acts = [lua("trtRew = nil return 'sv reward armed'", "no earlier clock is left"), pick("Molthor", every=0.5, mx=16), w(0.5)]
    acts += dialog_reward(MOL_G, "The Heart of Hakkar", "rewm", "Molthor", var="trtRew")
    acts += lread("rw", "return trtRew and 'sv rew=ok' or 'sv rew=none'", "the reward was taken (the clock trtRew is the moment)")
    acts += [lua("trtRew = trtRew or GetTime() return 'sv rew clock'", "the clock stays set (a reward that was not taken leaves every later step cannot judge)"), at("trtRew", 1)]
    acts += npc_info("f2", "H2: his npc flags at the reward + 1 s (GM mode stays off)")
    acts += [at("trtRew", 3.5)]
    acts += lread("h1", "return trtsayat('10473', trtRew, -1, 3)", "H1: 10473 in the monster-say record within rew .. rew + 3 s")
    chk = [E("sv rew=ok", "lua", after="rw", before="rwe", mn=1, premise=True, quote="the reward of 8183 was taken at Molthor's dialog (the flow's own read); otherwise the step cannot be judged"),
           E("sv say10473=ok", "lua", after="h1", before="h1e", mn=1,
             quote="H1: at the reward he says 10473, \"Now, only one step remains to rid us of the Soulflayer's...\" (`sv:294-297`, broadcast text 10473; benilla, unverified): the monster-say record holds it in rew .. rew + 3 s; D4: rows say nothing (R1)"),
           E("npcFlags: 0.", "chat", after="f2", before="f2e", mn=1,
             quote="H2: at the reward his npc flags go to 0 (`ScriptedEscortAI.cpp:513`): `.npc info` at rew + 1 s says \"npcFlags: 0.\"; D4: rows keep \"npcFlags: 3.\" (R1)")]
    s_rew = Step("Reward", "One completes 8183 at Molthor: he says 10473 and his npc flags are 0 (H1, H2)", acts, chk, timeout=120)

    # Run
    acts = [lua("trtP6 = nil trtNr = 0 trtDl = nil trtGX = nil trtGY = nil trtGZ = nil return 'sv run armed'", "no earlier read of his place is left"),
            pick("Molthor", every=0.5, mx=16), w(0.5),
            until("return trtpn('Molthor', %.2f, %.2f, 2)" % P6, every=1, mx=45, mk="p6",
                  c="H3: One follows Molthor (FollowUnit) and reads his place by `.gps` every second: two replies in a row within 2 yd of point 6 (%.2f, %.2f; `swp`), at most 45 s; the first move comes 2.5 s after the reward" % P6)]
    acts += lread("p6r", "return trtP6 and 'sv p6=ok d=' .. string.format('%.1f', trtDl or -1) or 'sv p6=none d=' .. string.format('%.1f', trtDl or -1)",
                  "H3: the two replies within 2 yd of point 6, his last read distance", wait=0.5)
    acts += [lua("trtP6 = trtP6 or GetTime() return 'sv p6 clock'", "the clock stays set (the step ends here: the saying comes about 2 s after his arrival)")]
    chk = [P_F0(), E("sv p6=ok", "lua", after="p6r", before="p6re", mn=1,
                     quote="H3: he runs `script_waypoint` 14875 to point 6, the first move 2.5 s after the reward (`ScriptedEscortAI.cpp:26-46`, `:519`; rows: `creature_movement_template` 14875, R1): two `.gps` replies within 2 yd of (-11825.6, 1323.25); D4: rows do not move him")]
    s_run = Step("Run", "One follows Molthor to point 6, 65 yd from his spawn (H3)", acts, chk, timeout=200)

    # Kneel
    acts = [until("return trtsaid('10474') or trtP6 == nil or GetTime() - trtP6 >= 2", every=0.5, mx=16, mk="p7",
                  c="H5: until 10474 is in the record, else 2 s after point 6 (the stop there is 2 s: the FALLBACK is p7 = p6 + 2; no wait_for waits for a line one mode may never produce)"),
            lua("trtP7 = trtSay['10474'] or ((trtP6 or GetTime()) + 2) return 'sv p7 clock'", "the clock p7: the saying of 10474, else point 6 + 2 s")]
    acts += lread("k5", "return trtsayat('10474', trtP6, -2, 6)", "H5: 10474 in the monster-say record within p6 .. p6 + 6 s", wait=0.5)
    acts += [walk(-11827.0, 1319.5, "One stops following: a short walk 4 yd south of point 6 (he stays at point 6, 65 yd from his spawn, inside the lost check's 100 yd)"),
             at("trtP7", 7)]
    chk = [P_F0(), P_P6(), E("sv say10474=ok", "lua", after="k5", before="k5e", mn=1,
                     quote="H5: at point 7 he says 10474, \"Begin the ritual, my servants...\" (`sv:213`, broadcast text 10474; benilla, unverified): the monster-say record holds it within p6 .. p6 + 6 s; D4: rows say nothing (R1)"),
           E("seen 15069 ", "wire", after="p7", within=6, mn=1, per_unit=True,
             quote="H6: the Heart of Hakkar 15069 appears with the saying (`sv:215-219`, the summon in the same `WaypointReached`; rows: R1): one wire `seen 15069 ` in p7 - 2 .. p7 + 6 s "
                   "(the Kneel step's until mark p7, read 2 s early; the Kneel step lives to p7 + 7 s); D5"),
           E(" at -11818.5 1344.4 auras", "wire", any_=[" at -11818.6 1344.4 auras"], after="p7", within=6, mn=1,
             quote="H6: and at its spot (-11818.55, 1344.40): a unit line at that place (0.1 yd rounded; the 3 yd of the sheet is wider than the wire's rounding, no other unit stands there)"),
           E("go+ 180402 ", "wire", after="p7", within=6, mn=1,
             quote="H7: the Heart summons the object 180402 (`sv:368-374`; the casts 24202 / 24203 are recorded: 180249 / 180250 / 180401 are in the wire log); D5"),
           E("seen 15080 ", "wire", after="p7", within=6, mn=4, per_unit=True,
             quote="H8: four Servants 15080 appear at their spots (`sv:350-360`, the Heart's first update; the two static ones were seen in the Setup, so four are new in p7 - 2 .. p7 + 6 s; 180404 is recorded); D5")]
    s_kn = Step("Kneel", "Molthor kneels at point 7 and says 10474, the Heart, its object and four Servants appear (H5-H8; the step lives to p7 + 7 s, its spawn windows hang on its mark p7)",
                acts, chk, timeout=120)

    # Ritual
    acts = [at("trtP7", 7.5), mark("p6s"), A({"shot": "p6s"}, "H4: Molthor kneeling at point 7 (by eyes), 7.5 s after the saying")]
    chk = [P_F0(), P_P6(),
           EYES("p6s", "H4: at point 7 he kneels (`sv:212`; rows: STAND_STATE, R1); read by eyes, no client call reads an NPC's stand state")]
    s_rit = Step("Ritual", "Molthor kneels through the ritual: the shot (H4)", acts, chk, timeout=120)

    # Blast
    acts = [at("trtP7", 14, mk="b0"), at("trtP7", 19.5)]
    chk = [P_F0(), P_P6(),
           E("seen 15073 ", "wire", after="b0", within=2, mn=1,
             quote="H9: at +13 s the Heart casts 24215 and Pat's Hellfire Guy 15073 appears (`sv:380-387`; its 24207 is recorded, H11): one wire `seen 15073 ` in p7 + 12 .. p7 + 16 s; D5"),
           E("gone 15069 ", "wire", after="b0+0.5", within=4.5, mn=1,
             quote="H10: the Heart despawns 2 s later (`sv:388`, `ForcedDespawn(2000)`): a wire `gone 15069 ` in p7 + 14.5 .. p7 + 19 s (the step holds to p7 + 19.5 s); D5")]
    s_bl = Step("Blast", "The Heart blasts: Pat's Hellfire Guy appears and the Heart is gone (H9, H10)", acts, chk, timeout=120)

    # Yell
    acts = [at("trtP7", 21, mk="y0"), at("trtP7", 23.5)]
    acts += lread("yl", "return trtsayat('10537', trtP7, 19, 23)", "H13: 10537 in the monster-yell record within p7 + 19 .. p7 + 23 s")
    acts += [at("trtP7", 25)]
    acts += lread("yb", "return trtbuff('Spirit of Zandalar')", "H14: One's buffs by name at p7 + 25 s (a tooltip read, tolerant)")
    chk = [P_F0(), P_P6(),
           E("sv say10537=ok", "lua", after="yl", before="yle", mn=1,
             quote="H13: at p7 + 20 s the zone yell 10537, \"All Hail $n, slayer of Hakkar, and hero of Azeroth!\" (`sv:255-258`; benilla, unverified; matched by \"slayer of Hakkar\"): the monster-yell record holds it in p7 + 19 .. p7 + 23 s; D4: rows say nothing (R1)"),
           E("Spirit of Zandalar", "combat", any_=["Spirit of Zandalar"], after="y0", within=3, mn=1,
             quote="H14: the five emitters cast Spirit of Zandalar 24425 on the friendly players near them (`sv:226-245`, `GameObject.cpp:1665-1690`): the combat log has \"You gain Spirit of Zandalar.\" in p7 + 19 .. p7 + 24 s; D6: the rows update 20261116000000 summons the emitters (before it none)"),
           E("sv buff=yes", "lua", any_=["sv buff=notip"], after="yb", before="ybe", mn=1,
             quote="H14: and One's buffs name it at p7 + 25 s (UnitBuff through the tooltip; a client that cannot read the name leaves \"notip\", and the combat-log line alone judges); D6")]
    s_yl = Step("Yell", "The zone yell and Spirit of Zandalar: 10537 and the buff (H13, H14)", acts, chk, timeout=120)

    # Ritual end
    acts = [at("trtP7", 26, mk="e0"), at("trtP7", 34)]
    chk = [P_F0(), P_P6(),
           E("gone 15080 ", "wire", after="e0", within=7, mn=4, mx=4, per_unit=True,
             quote="H12: the four summoned Servants vanish (`sv:418-440`: 24221 Teleport Spawn-out, an invisibility aura, cast at 25.5 or 26.5 s with about 1 s of cast; the 30 s timed despawn after it, "
                   "`TemporarySummon.cpp`): four wire `gone 15080 ` in p7 + 24 .. p7 + 33 s, and no more: the two static ones stay (H21); D5"),
           E("move %d run to " % MOL_E, "wire", any_=["move %d ?run to " % MOL_E], after="e0", within=12, mn=3,
             quote="H16: at p7 + 25 s he stands and runs back over points 8-13 (`sv:262-267`, `SetWalk(false)`): the legs to points 8, 9 and 10 start within 60 yd of One (the wire writes a ground move "
                   "only there; the legs to 11-13 start 68-70 yd off and are not written): three wire `move 14875 run to` in p7 + 24 .. p7 + 38 s (he stands still from p7 to p7 + 25 s; a run wrote the first leg at p7 + 28.5 and five moves to p7 + 35 s, so the window runs to p7 + 38 s); D4")]
    s_re = Step("Ritual end", "The four Servants vanish, the two static ones stay, Molthor runs off toward his spawn (H12, H16)", acts, chk, timeout=120)

    # Home
    acts = [at("trtP7", 34, mk="h0"), at("trtP7", 56), pick("Molthor", every=0.5, mx=16), w(0.5)]
    acts += npc_info("h17", "H17: his npc flags after the end of the line (GM mode stays off)")
    acts += [lua("trtGX = nil trtGY = nil trtGZ = nil return 'home read'", "no earlier `.gps` reply is left; Molthor stays selected"), w(0.5), mark("hg"),
             say(".gps", "FALLBACK, a GM read: Molthor's place after the end of the line (`.gps` reads the selection, him)"),
             until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
             lua("return trtdist(%.2f, %.2f, 3, 'home')" % MOL_AT, "H17: his distance (2D) from his spawn"), w(1), mark("hge")]
    chk = [P_F0(), P_P6(),
           E("gone %d " % MOL_E, "wire", after="h0", within=22, mn=0, mx=99,
             quote="recorded, H17: the end of the line at his spawn (-11812.3, 1260.9; about 95 yd from p7 + 25 s at 8 yd/s, so near p7 + 37 s) despawns and respawns him in one "
                   "update (`ScriptedEscortAI.cpp:274-282`, `DisappearAndDie` then `Respawn`, the escort started with instant respawn, `sv:302`): the client's frames never "
                   "miss him, so a wire `gone 14875 ` in p7 + 32 .. p7 + 56 s is not expected and not judged; the npc flags below are"),
           E("sv home ok", "lua", after="hg", before="hge", mn=1,
             quote="H17: the respawn puts him at his spawn (`ScriptedEscortAI.cpp:274-282`, `Respawn`): a `.gps` on him right after the `.npc info` below, within 3 yd (2D) of (-11812.3, 1260.9). "
                   "It replaces the read of a `seen` after a `gone`, which the lab never writes: the despawn and the respawn come in one update (i2-20261115-043241, "
                   "i3-20261115-043645: no `gone 14875 `); D7"),
           E("npcFlags: 3.", "chat", after="h17", before="h17e", mn=1,
             quote="H17: after the respawn his npc flags are 3 again (the template's, `ScriptedEscortAI.cpp:274-282`): `.npc info` at p7 + 56 s says \"npcFlags: 3.\"; D7")]
    s_home = Step("Home", "Molthor reaches his spawn, vanishes and returns with his npc flags 3 (H17)", acts, chk, timeout=200)

    steps = finish(setup, [s_acc, s_rew, s_run, s_kn, s_rit, s_bl, s_yl, s_re, s_home])
    assert [s.name for s in steps[1:]] == list(S)
    add("sv-heart-of-hakkar", "The-Heart-of-Hakkar",
        "Stranglethorn Vale: One carries the Heart of Hakkar to Molthor and the ritual at point 7 runs: the Heart, the Servants, the blast, the yell and the way home (W2, H1-H10, H12-H14, H16, H17)",
        steps, 230, SETUP_WHY, TRASH_HEART, {}, [
            "Measures W2, H1-H10, H12-H14, H16, H17 (SHEET 5: Setup, Accept, Reward, Run, Kneel, Ritual, Blast, Yell, Ritual end, Home; Molthor guid %d, the static servants 723 and 385). Lead faction: One "
            "(neutral content): 8183 and Molthor are for both factions. Setup gives the Heart of Hakkar 19802 and takes off a former run's Spirit of Zandalar (`.unaura 24425`: the buff lasts about 2 h), "
            "hops to Molthor and reads W2 (`.npc aiinfo`), his flags 3 and faction 1574. The accept (the item's dialog), the reward at his dialog, the follow to point 6 and the waits are a player's. "
            "The timeline hangs on p7, the moment 10474 is in the monster-say record (else point 6 + 2 s, the stop there): every later step holds to its offset from p7 (a Lua clock) and its windows hang "
            "on an until's mark (a window reads it 2 s early) in a step that lives through the window: the ritual's spawns (H6-H8) are judged in the Kneel step on its mark p7, so the Run step ends right "
            "at its read of point 6 and Kneel holds to p7 + 7 s; the Ritual step is H4's shot. H12's window opens at p7 + 24 s (the servants' spawn-out is an invisibility cast at 25.5 or 26.5 s). H16 counts the three legs home "
            "the wire can write (a ground move is written only within 60 yd of One: the legs to points 11-13 start 68-70 yd off). The place of the Heart is read as a unit line at (-11818.5, 1344.4) (0.1 yd, the wire's rounding; "
            "the sheet's 3 yd is not expressible) beside the entry. The buff is judged by the combat-log line and by a tolerant tooltip read of UnitBuff. One stays at point 6 (65 yd from his spawn, inside "
            "the lost check's 100 yd). KNOWN FAILS: none. The rows update 20261115040000 (R1, in `depends`) "
            "summoned no emitter, so no Spirit of Zandalar came (D6); the update 20261116000000 (in `depends`) summons them, so H14 is expected green on both modes. The rest of Yell (H13, the zone yell) and Reward, Run and Kneel "
            "(H1-H3, H5-H8), red or cannot judge on a rows world before R1, are expected green as on C++. D9 (Molthor joining a fight, H19) is open and not covered. Module defects are notes: no clause reads them. "
            "About 3 min. RERUN: Molthor is back at once with npc flags 3; 8183 is rewarded, so a rerun needs the quest rows reset by the Setup. Not covered: H11, H15, H18-H20, H22-H24 (U / E rows)." % MOL_G])


TRASH_HEART = ("nothing hostile stands on Yojamba Isle; the Heart (faction 14, not selectable) and its summons are subjects, and One keeps `.god on` for the whole card")


# ---------------------------------------------------------------------------------------------------------------------------------------- sv-stranglethorn-fever
def P_W(n, g, k, m):
    return E("sv w%d gor=%d konda=%d mokk=%d" % (n, g, k, m), "lua", after="d%d" % n, before="d%de" % n, mn=1, premise=True,
             quote="wave %d's deaths are in (%d gorillas, Konda %d, Mokk %d; \"X dies.\" lines only); otherwise the next step cannot be judged" % (n, g, k, m))


def death_read(n):
    return lread("d%d" % n, "return 'sv w%d gor=' .. (trtDie['%s'] or 0) .. ' konda=' .. (trtDie['%s'] or 0) .. ' mokk=' .. (trtDie['%s'] or 0) .. ' tot=' .. trtDn .. ' aoe=' .. trtAoeN .. ' stale=' .. tostring(trtStale)"
                 % (n, GOR, KON, MOK), "the deaths by name (the combat log's \"X dies.\" lines only), the FALLBACK blows of the wave and whether the loop ran dry")


def wave_step(n, name, text, start_acts, ng, sp, chk, extra=None):
    fight = [lua("trtWs = %s trtLs = GetTime() trtStale = nil trtFs = nil trtNc = 0 return 'sv wave%d armed'" % ("trtRew + 10" if n == 1 else "trtKT + 10", n), "the wave's clocks start afresh")]
    fight += start_acts
    fight += [A({"melee": True}, "One holds melee with the foe he has selected, as a player does: turned to it and within reach (they run in to Unbagwa, where One stands)"),
              until("return trtfw(%d, %s)" % (ng, ("'%s'" % sp) if sp else "nil"), every=0.5, mx=260,
                    c="One selects the nearest hostile within the event's names and swings at it once it is in reach (three ticks within 9.9 yd), until the wave's deaths are in (%d gorillas%s), "
                      "or 50 s pass with no foe in sight; FALLBACK: `.aoedamage 20000 40` (the player's valid targets only, Unbagwa is friendly) when 1000 hits fell on Unbagwa or the wave "
                      "lives 75 s after its start, at most once in 5 s, the count recorded" % (ng, (" and " + sp) if sp else "")),
              A({"melee": False}, "One lets the melee go and stops swinging"), mark("k%d" % n)]
    fight += death_read(n)
    return Step(name, text, fight, chk, timeout=420)


def card_fever():
    S = step_marks(["Accept", "Reward", "Yell", "Wave 1", "Wave 2", "Wave 3", "Loot", "Reset", "Fin"])

    # Setup
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_SV, "the card's Lua helpers: the speech record, the deaths, the dialogs, the bag scan, the wave's fight tick"),
            lua("return trtwatch()", "the record is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".additem 2797 -1", "FALLBACK, setup: no Heart of Mokk 2797 is left"), w(1), say(".additem 2799 -10", "FALLBACK, setup: no Gorilla Fang 2799 is left"), w(1),
            say(".go creature %d" % FIN_G, "FALLBACK, setup: the one hop to Fin Fizracket (guid %d; no game_tele names the place)" % FIN_G), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += bag("b0", [2797, 2799], "no 2797 and no 2799 before the accept")
    acts += gps_probe("sg") + [mark("su")]
    chk = [E("sv b0 2797=0 2799=0", "lua", after="b0", before="b0e", mn=1, premise=True, quote="no Heart of Mokk and no Gorilla Fang in the bags at the start; otherwise cannot judge"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to Fin Fizracket, the bags read", acts, chk, control=True)

    # Accept
    acts = [lua("trtGX = nil return 'sv accept armed'", "no earlier read is left")]
    acts += dialog_accept(FIN_G, "Stranglethorn Fever", "acc", "Fin Fizracket")
    acts += status_read("q2", 348, "the quest 348 as the server holds it after the accept")
    acts += [say(".gm on", "FALLBACK, a GM hop to Unbagwa"), w(1), say(".go creature %d" % UNB_G, "the hop to Witch Doctor Unbagwa (guid %d)" % UNB_G), w(8),
             pick(UNB, every=0.5, mx=16), w(0.5)]
    acts += aiinfo_read("ai", "the selected Unbagwa (W2)")
    acts += npc_info("ni", "his flags and faction before the reward")
    acts += [say(".additem 2799 10", "FALLBACK, a GM gift: the ten Gorilla Fangs 349 asks for"), w(1)]
    acts += list(GM_OFF) + [w(2), mark("ug")]
    acts += gps_probe("ap") + [mark("ue")]
    chk = [E("Quest ID: 348 - [INCOMPLETE]", "chat", after="q2", before="q2e", mn=1,
             quote="the accept of 348 \"Stranglethorn Fever\" at Fin (`qt` 348): the server holds it INCOMPLETE (`Commands.cpp:4276`); the dialog's text is benilla's, unverified"),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           E(CLS_UNB[0], "chat", any_=CLS_UNB[1], after="ai", before="aie", mn=1, premise=True,
             quote="W2: Unbagwa answers `.npc aiinfo` with %s (the C++ world: the module's GetAI) or %s (the rows world: his template's AI); neither, and the world cannot be judged" % (CLS_UNB[0], " / ".join(CLS_UNB[1]))),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True, quote="at rest Unbagwa is a quest giver (npc flags 2); otherwise an earlier run's event is not over and the card cannot be judged"),
           E("Faction: 35.", "chat", after="ni", before="nie", mn=1, premise=True, quote="at rest Unbagwa has faction 35 (friendly); otherwise cannot judge")]
    for e in (1511, 1514, 1516):
        chk.append(F("seen %d " % e, "wire", after="ug", before="ue", premise=True,
                     quote="no creature %d is seen from 2 s after `.gm off` to the end: no wave runs before the reward (F3); otherwise an earlier run's wave is there; a `.gps` reply is inside the window" % e))
    s_acc = Step("Accept", "One accepts 348 from Fin Fizracket, hops to Unbagwa and reads his AI class, flags and faction (W2)", acts, chk, timeout=240)

    # Reward
    acts = [lua("trtRew = nil return 'sv reward armed'", "no earlier clock is left"), pick(UNB, every=0.5, mx=16), w(0.5)]
    acts += dialog_accept(UNB_G, "Stranglethorn Fever", "acc2", "Unbagwa (349)")
    acts += dialog_reward(UNB_G, "Stranglethorn Fever", "rewm", "Unbagwa", var="trtRew")
    acts += lread("rw", "return trtRew and 'sv rew=ok' or 'sv rew=none'", "the reward was taken (the clock trtRew is the moment)")
    acts += [lua("trtRew = trtRew or GetTime() return 'sv rew clock'", "the clock stays set")]
    acts += status_read("q3", 349, "the quest 349 as the server holds it after the reward")
    chk = [E("sv rew=ok", "lua", after="rw", before="rwe", mn=1, premise=True, quote="the reward of 349 was taken at Unbagwa's dialog (the flow's own read); otherwise the step cannot be judged"),
           E("Rewarded: Yes", "chat", after="q3", before="q3e", mn=1, quote="349 is turned in at Unbagwa: the server holds it rewarded (Q3's start; `qt` 349)")]
    s_rew = Step("Reward", "One accepts and completes 349 at Unbagwa: the quest is rewarded", acts, chk, timeout=200)

    # Yell
    acts = [at("trtRew", 0.5), pick(UNB, every=0.5, mx=3), at("trtRew", 1)]
    acts += npc_info("f2", "F2: his npc flags and faction at the reward + 1 s (GM mode stays off)")
    acts += [at("trtRew", 3.5)]
    acts += lread("yl", "return trtsayat('apes', trtRew, -1, 3)", "F1: the apes' yell in the monster-yell record within rew .. rew + 3 s")
    chk = [E("sv sayapes=ok", "lua", after="yl", before="yle", mn=1,
             quote="F1: the reward of 349 makes Unbagwa yell \"Get ready everyone! Here come de apes!\" (`sv:585`; benilla, unverified; matched by \"Here come de apes\"): the monster-yell record holds it in rew .. rew + 3 s; D12, D13: rows say nothing (R1)"),
           E("npcFlags: 0.", "chat", after="f2", before="f2e", mn=1,
             quote="F2: the quest giver flag goes (`sv:586-587`): `.npc info` at rew + 1 s says \"npcFlags: 0.\"; D12: rows keep \"npcFlags: 2.\" (R1)"),
           E("Faction: 113.", "chat", after="f2", before="f2e", mn=1, quote="F2: and his faction is 113 (`sv:586-587`): \"Faction: 113.\"; D12 (R1)")]
    s_yell = Step("Yell", "Unbagwa yells and turns hostile to the apes' side: no quest flag, faction 113 (F1, F2)", acts, chk, timeout=120)
    P0 = E("npcFlags: 0.", "chat", after="f2", before="f2e", mn=1, premise=True,
           quote="the event started: Unbagwa's npc flags are 0 at the reward + 1 s (the Yell step's read, F2); otherwise (rows today) no wave runs and the step cannot be judged")

    # Wave 1
    chk = [P0,
           E("seen 1511 ", "wire", after="w1", within=2, mn=3, per_unit=True,
             quote="F3: wave 1: three Enraged Silverback Gorillas 1511 appear 10 s after the reward (`sv:592-626`, `sv:536-546`; rows: R1): three wire `seen 1511 ` in rew + 9 .. rew + 13 s (the sheet's 6 yd of the apes' spot "
                   "(-13773.6, -3.9) is not expressible); D12"),
           E("sv f4 combat=yes", "lua", after="f4", before="f4e", mn=1,
             quote="F4: the summons go for Unbagwa (threat 5, `AttackStart`, `sv:573-580`): Unbagwa (selected) is in combat at rew + 19 s (the wave came at rew + 10 s); D12"),
           E("sv w1 gor=3 konda=0 mokk=0", "lua", after="d1", before="d1e", mn=1,
             quote="three \"Enraged Silverback Gorilla dies.\" lines end wave 1 (the combat log's death lines only; FALLBACK blows are recorded in the same word)")]
    acts1 = [at("trtRew", 11, mk="w1"), at("trtRew", 19), pick(UNB, every=0.5, mx=16), w(0.5)]
    acts1 += lread("f4", "return 'sv f4 combat=' .. (UnitAffectingCombat('target') and 'yes' or 'no') .. ' ' .. tostring(UnitName('target'))", "F4: Unbagwa (selected) is in combat")
    s_w1 = wave_step(1, "Wave 1", "Wave 1: three gorillas run in, One defends Unbagwa until all three are dead (F3, F4)", acts1, 3, None, chk)

    # Wave 2
    chk = [P_W(1, 3, 0, 0),
           E("seen 1511 ", "wire", after="w2", within=2, mn=4, per_unit=True,
             quote="F5: wave 2: four gorillas 1511 appear 10 s after wave 1's last death (`sv:562-571`, `sv:592-626`; R1): four wire `seen 1511 ` in k1 + 9 .. k1 + 13 s; D12"),
           E("seen 1516 ", "wire", after="w2", within=2, mn=1, per_unit=True, quote="F5: and Konda 1516: one wire `seen 1516 ` in the same window; D12"),
           E("sv w2 gor=7 konda=1 mokk=0", "lua", after="d2", before="d2e", mn=1,
             quote="four more gorillas and one \"Konda dies.\" line end wave 2 (seven gorilla deaths in all)")]
    s_w2 = wave_step(2, "Wave 2", "Wave 2: four gorillas and Konda, the same defence (F5)", [at("trtKT", 11, mk="w2")], 7, KON, chk)

    # Wave 3
    chk = [P_W(2, 7, 1, 0),
           E("seen 1511 ", "wire", after="w3", within=2, mn=5, per_unit=True,
             quote="F6: wave 3: five gorillas 1511 appear 10 s after wave 2's last death (`sv:562-571`; R1): five wire `seen 1511 ` in k2 + 9 .. k2 + 13 s; D12"),
           E("seen 1514 ", "wire", after="w3", within=2, mn=1, per_unit=True, quote="F6: and Mokk the Savage 1514: one wire `seen 1514 ` in the same window; D12"),
           E("sv w3 gor=12 konda=1 mokk=1 tot=14", "lua", after="d3", before="d3e", mn=1,
             quote="F6: five more gorillas and one \"Mokk the Savage dies.\" line end wave 3: 14 \"dies\" lines over the three waves")]
    s_w3 = wave_step(3, "Wave 3", "Wave 3: five gorillas and Mokk the Savage, the same defence (F6)", [at("trtKT", 11, mk="w3")], 12, MOK, chk)

    # Loot
    acts = [lua("trtLt = nil return 'sv loot armed'", "no earlier loot read is left"),
            until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end if CheckInteractDistance('target', 3) then return true end FollowUnit('target') return false" % (MOK, MOK),
                  every=0.5, mx=60, c="One selects Mokk's corpse again by his full name (the client clears the target on death) and follows it into 9.9 yd"),
            lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot: each row is taken as the window opens (a card cannot take a row by hand; LootSlot only confirms)"), w(0.5),
            w(0.5), click(MOK, "One right-clicks Mokk's corpse (by name: the summon's guid is not known): the loot window"), w(3),
            lua("local n = GetNumLootItems() for i = 1, n do LootSlot(i) end CloseLoot() return 'sv loot rows=' .. n", "the pending rows confirmed (benilla's LootSlot), the window closed"), w(2),
            lua(AUTO_LOOT % ("0", "off")), w(1)]
    acts += bag("lt", [2797], "Q3: the Heart of Mokk 2797 in the bags")
    chk = [P_W(3, 12, 1, 1), E("sv lt 2797=1", "lua", after="lt", before="lte", mn=1,
                               quote="Q3: Mokk the Savage drops the Heart of Mokk 2797 (a quest drop: `qt` 348, SHEET 1.8): one in the bags after the loot")]
    s_loot = Step("Loot", "One loots Mokk the Savage: the Heart of Mokk is in the bags (Q3)", acts, chk, timeout=200)

    # Reset
    acts = [pick(UNB, every=0.5, mx=16), w(0.5)]
    acts += npc_info("rs", "F7: his flags and faction after wave 3's last death (GM mode stays off)")
    chk = [P_W(3, 12, 1, 1),
           E("npcFlags: 2.", "chat", after="rs", before="rse", mn=1,
             quote="F7: after wave 3's last death the quest giver flag is back (`sv:569-570`, `sv:536-546`; R1): `.npc info` says \"npcFlags: 2.\" (read a loot's seconds after the death, not at k3 + 2 s); D12"),
           E("Faction: 35.", "chat", after="rs", before="rse", mn=1, quote="F7: and his faction is 35 again: \"Faction: 35.\"; D12")]
    s_reset = Step("Reset", "Unbagwa resets after the last death: quest flag and faction 35 (F7)", acts, chk, timeout=120)

    # Fin
    acts = [say(".gm on", "FALLBACK, a GM hop to Fin"), w(1), say(".go creature %d" % FIN_G, "the hop to Fin Fizracket (guid %d)" % FIN_G), w(8)]
    acts += list(GM_OFF) + [w(2)]
    acts += dialog_reward(FIN_G, "Stranglethorn Fever", "fin", "Fin Fizracket")
    acts += [w(2)] + status_read("q4", 348, "Q3: the quest 348 as the server holds it after the turn-in")
    chk = [E("sv lt 2797=1", "lua", after="lt", before="lte", mn=1, premise=True, quote="the Heart of Mokk 2797 is in the bags (the Loot step); otherwise 348 cannot be turned in and the step cannot be judged"),
           E("Rewarded: Yes", "chat", after="q4", before="q4e", mn=1,
             quote="Q3: 348 \"Stranglethorn Fever\" is turned in to Fin Fizracket with the Heart of Mokk (`qt` 348): `.quest status 348` says Rewarded: Yes")]
    s_fin = Step("Fin", "One turns 348 in to Fin Fizracket: the server holds it rewarded (Q3)", acts, chk, timeout=240)

    steps = finish(setup, [s_acc, s_rew, s_yell, s_w1, s_w2, s_w3, s_loot, s_reset, s_fin])
    assert [s.name for s in steps[1:]] == list(S)
    add("sv-stranglethorn-fever", "Stranglethorn-Fever",
        "Stranglethorn Vale: One completes 349 at Witch Doctor Unbagwa and beats his three waves of gorillas, then turns 348 in at Fin (W2, F1-F7, Q3)",
        steps, 330, SETUP_WHY, TRASH_FEVER, {}, [
            "Measures W2, F1-F7, Q3 (SHEET 5: Setup, Accept, Reward, Yell, Wave 1, Wave 2, Wave 3, Loot, Reset, Fin; Unbagwa guid %d, Fin Fizracket guid %d). Lead faction: One (neutral content): 348 / 349, "
            "Fin and Unbagwa are for both factions. The accept of 348 at Fin, the accept and the completion of 349 at Unbagwa (the ten Gorilla Fangs are a GM gift) and Fin's turn-in are a player's dialogs; "
            "the quest titles of 348 and 349 are the same, so a quest is read by `.quest status`, never by its title. One stands on Unbagwa's spot: the apes' spot is 43.6 yd off, they run in and attack Unbagwa "
            "(threat 5). A wave the lead must beat gets the swing loop (the swing starts only in 9.9 yd after three ticks in a row, restarts until a combat-log blow names the foe, no swing at a foe that still "
            "runs in) and a named FALLBACK `.aoedamage 20000 40` with the count recorded (1000 hits on Unbagwa or 75 s after the wave's start, at most once in 5 s), so the event reaches its end; the death "
            "lines are counted by name from \"X dies.\" lines only. The wave windows hang on a mark inside their own step: an until's mark placed at the sheet's offset + 2 s (a window reads it 2 s early). "
            "The Reset read comes a loot's seconds after the death, not at k3 + 2 s; the apes' spot's 6 yd is not expressible, so the count of `seen` is judged. KNOWN FAILS: none. The rows update 20261115040000 (R1, in `depends`) gives Unbagwa his event (D12, D13), so the Yell step (F1, F2), red on a rows world before it, and "
            "the waves, Loot, Reset and Fin after it are expected green as on C++. Module defects are notes: no clause reads them. About 5 min. RERUN: 348 and 349 are rewarded, so a rerun needs the quest rows reset by the Setup. "
            "Not covered: F8-F11 (U rows)." % (UNB_G, FIN_G)])


TRASH_FEVER = ("the gorillas are the card's subjects; no other hostile stands within 23 yd of Unbagwa's spot by the spawn read (a first run confirms), and One keeps `.god on` for the whole card")


def main():
    card_yenniku()
    card_transpolyporter()
    card_heart()
    card_fever()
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
