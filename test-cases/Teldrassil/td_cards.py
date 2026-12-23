import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Teldrassil/td_cards.py"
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







# ==== Teldrassil pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "td_floor.tsv"), "test-cases/Teldrassil/td_cards.py", check=CHECK_ONLY)

LEAD = "One"
MIST = "Mist"
ARYNIA = "Sentinel Arynia Cloudsbreak"
SETHIR = "Sethir the Ancient"
MINION = "Minion of Sethir"
TRESHALA = "Treshala Fallowbrook"
M_ENTRY, A_ENTRY, S_ENTRY, MN_ENTRY, T_ENTRY = 3568, 3519, 6909, 6911, 4521
M_GUID, A_GUID, S_GUID, T_GUID = 49625, 46907, 2499, 46885
Q_MIST, QT_MIST = 938, "Mist"
Q_MORT, QT_MORT = 1142, "Mortality Wanes"
MIST_AT = (10758.4, 2208.9)  # Mist's spawn 49625 (`cre`), still, respawn 300 s
ARYNIA_AT = (10665.1, 1863.57, 1324.51)  # Arynia's spawn 46907 (`cre`), still, 357.7 yd south-south-west of Mist
# The walk: seven legs from Mist to Arynia, each at most 60 yd (a leg of at most 60 yd keeps a follower inside the 100 yd of the lost check when a
# leg is played by `.go xyz`), the last one ending 3 yd short of Arynia. The first three run along the straight line (59.6 yd each); the straight
# line's fourth point stands on a lower branch of a Kalidar tree 16 yd under the forest floor (the floor read there is the branch, 1320.5, the terrain
# 1336.5), its walk is blocked by the trunk and a `.go xyz` to it drops One through the branch, so the way bends east of the tree: 23.6, 59.1, 58.2 and
# 58.3 yd over the terrain, no model face over it along the legs (vmapfloor). The z of each is the server's floor (the hint is the floor read).
LEGS = [(10742.9, 2151.3, 1332.0), (10727.3, 2093.8, 1317.5), (10711.8, 2036.2, 1323.7), (10732.0, 2024.0, 1323.4),
        (10728.0, 1965.0, 1337.8), (10697.0, 1915.8, 1340.4), (10665.9, 1866.5, 1324.5)]
LEG_FB = [FLOOR.go(1, x, y, z, "leg %d of the walk to Arynia's well" % (i + 1)) for i, (x, y, z) in enumerate(LEGS)]
AWAY = (10643.5, 2305.3, 1332.6)  # 150.0 yd north-west of Mist's spawn, on the tree's top (the column's second floor), farther from the well than she is
FB_AWAY = FLOOR.go(1, AWAY[0], AWAY[1], AWAY[2], "away: 150 yd from Mist's spawn, off the way to the well")
FB_HOME = FLOOR.go(1, MIST_AT[0], MIST_AT[1], 1331.6, "home: Mist's spawn")
AWAY_MIN = 120  # yd: a hop that left One nearer than this to Mist's spawn did not take him beyond the lost check's 100 yd with margin
AWAY_D = round(math.hypot(AWAY[0] - MIST_AT[0], AWAY[1] - MIST_AT[1]), 1)
assert 149.5 <= AWAY_D <= 150.5, AWAY_D

CLS_MIST = ("npc_mistAI", ["ReactorAI", "CreatureEventAI"])
CLS_SETHIR = ("npc_sethirAI", ["AggressorAI", "CreatureEventAI"])

TXT = {  # the monster-say / monster-emote record: pattern (plain find) per broadcast text
    "1330": "I feared I would never see you again",
    "1340": "growls in acknowledgement",
    "66151": "Filfh",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in TXT.items()) + " } "


LUA_TD = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} "
    # the monster-say / monster-emote record (the time of the first hearing, the count, the speaker) and the `.gps` parse
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} return 'watch' end "
    "function trtsaid(k) return trtSay[k] ~= nil end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'td say' .. k .. '=none' end if not b then return 'td say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'td say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'td say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtn(k) return 'td n' .. k .. '=' .. tostring(trtCnt[k] or 0) end "
    # the quest log's state of a quest by its title: open (isComplete nil), complete (1), failed (-1), absent
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'td q=complete' elseif d == -1 then return 'td q=failed' end return 'td q=open' end end "
    "return 'td q=absent' end "
    # a unit as One sees it: the selected unit is the name, alive, within 11 yd, in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'td unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'td unit=dead' end local d = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "local c = UnitAffectingCombat('target') and 'fight' or 'idle' return 'td unit=ok ' .. d .. ' ' .. c end "
    # Mist as a follower: selected, alive, within the follow range of the client (CheckInteractDistance 4, 30 yd)
    "function trtmist() if UnitName('target') ~= 'Mist' then return 'td mist=gone' end if UnitIsDead('target') then return 'td mist=dead' end "
    "return 'td mist=' .. (CheckInteractDistance('target', 4) and 'near' or 'far') end "
    # the title of the open quest dialog (the detail, progress or reward panel; the greeting; the gossip's first quest): an unverified read
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end "
    "return 'td dlg=' .. tostring(t) end "
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtturnin() if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
    "if GossipFrame and GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'td abandon=yes' end end return 'td abandon=none' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "return 'td helpers'")

GM_OFF = [say(".gm off", "One is a player again: the accepts, the walk, the attack, the kills and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest add` / `.additem` / `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-teldrassil loaded: Mist's follower AI and the accept hook of quest 938, "
    "Sethir's aggro AI, Treshala's reward hook) and on a rows world (rows run: i3 / w1, the module not loaded: Mist is a ReactorAI that does nothing "
    "at the accept, Sethir an AggressorAI that fights alone, Treshala gives the reward without her cry, until the rows update 20261111140000, SHEET 8.2 R1, which is applied on all five worlds, so a rows world now runs the rows: Mist follows by her accept script, Sethir calls his minions by his aggro script, Treshala cries by the end script of 1142). "
    "The world picks the mode; the card neither cleans nor switches it, and the Setup records the unit's AI class as the world proof (W2). Lead "
    "faction: One, the level 60 Human Paladin, Alliance, alone, no bots, because both quests are Alliance only (RequiredRaces 589), Mist, Arynia and "
    "Treshala are Darnassus' (faction 80) and Teldrassil is the night elves' start zone: One is the default Alliance lead (Orko cannot take either "
    "quest). God mode keeps One alive. Quote keys: td = modules/mod-zone-teldrassil/src/teldrassil.cpp, ldr = src/mod_zone_teldrassil_loader.cpp, "
    "fol = src/game/AI/ScriptedFollowerAI.cpp, w0510 = sql/database_updates/world/20260510092659_world.sql, w0507 = "
    "sql/database_updates/world/20260507165648_world.sql, rel = sql/database_updates/world/20260507184157_world.sql, cre = sql/base/tw_world_creature.sql, "
    "bt = sql/base/tw_world_broadcast_text.sql:49; the lines are those of the SHEET. A card's quest is absent before the run (the harness's quests_absent). "
    "Setup is the shortest legal way to the subject: one hop (two in td-treshala, for the world proof), god mode, the premises and the AI read; the "
    "accepts, the walk, the attack, the kills and the turn-ins are a player's, GM off. A quest's server state is read by `.quest status` (never "
    "`.quest complete` as a premise: it leaves spell-cast counters at 0), the client's `isComplete` beside it; the objective line texts of the quest "
    "log are unverified and not judged. A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not and "
    "the client drops it at the next visibility pass, `GameObject.cpp:1278-1284`). Every window hangs on a mark set by the act and ends inside its "
    "step. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. `depends` holds the rows update 20261111140000 "
    "(SHEET 8.2's R1), applied on all five worlds.")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"
TRASH_WHY_MIST = ("Mist stands in friendly ground (Darnassus' faction 80) and the way to Arynia's well is Teldrassil's forest, whose beasts do not pull a "
                  "level 60 (SHEET 1.2, lab point 1 records any hostile met); nothing is swept")
TRASH_WHY_WALK = ("Mist stands in friendly ground (Darnassus' faction 80), but the walk to Arynia's well passes hostiles that pull a level 60 inside the 5 yd "
                  "minimum aggro radius (`Creature.cpp:1982-1985`): the Bloodfeather harpies of spawn 49473 (2019 / 2020 / 2021, wander 5 yd) 4.1 yd from "
                  "leg 1's end, and Webwood Silkspinners (2000, wander 5 yd) 4.8-8.6 yd off legs 2, 3 and 5. Nothing is swept: a pull is part of a player's "
                  "walk, Mist assists One against it (`fol:49-90`), and the windows wait for her (MI4's 15 s, MI5's fight clock)")
TRASH_WHY_SETHIR = "Sethir's six minions are the subject (SHEET 1.5); nothing else stands near his patrol that a level 60 would meet"
TRASH_WHY_TRESHALA = "Treshala stands in Darnassus, a friendly city (faction 80); nothing hostile is near"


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


def here(tag, x, y, z, near, why):
    """One's own place after a hop: the GM `.gps` reads the selection, so One selects himself first."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'td %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'td %s ok ' .. t end return 'td %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("td %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>]" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def setup_hop(guid, name, why):
    return [say(".go creature %d" % guid, "FALLBACK, setup: the one hop to %s (%s)" % (name, why)), w(8)]


def unit_premise(tag, name, quote_name, entry_note):
    return E("td unit=ok near idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive, within 11 yd of One and out of combat (%s); otherwise a pull, an earlier run's escort or a corpse is there and the card cannot be judged"
                   % (quote_name, entry_note))


def aiinfo_read(cls, what):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie")]


def aiinfo_checks(cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after="ai", before="aie", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `CreatureAISelector.cpp:44-46`) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def setup_mist(what):
    """The Setup of td-mist and td-mist-lost: god mode, the hop to Mist, her premises (MI1), the W2 read, GM off."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TD, "the card's Lua helpers: the monster-say record, the quest log, the quest dialog, the follow read"),
            lua("return trtwatch()", "the monster-say record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += setup_hop(M_GUID, "Mist, who is still on her spawn", "no game_tele names the place; `.go creature` stands One at her")
    acts += here("sp", MIST_AT[0], MIST_AT[1], 1331.6, 15, "the place read after the hop: One on Mist's level, within reach")
    acts += [pick(MIST, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('Mist')", "Mist: alive, within 11 yd of One, out of combat")
    acts += [mark("ni"), say(".npc info", "FALLBACK, a GM read: her flags and faction before the accept"), wait_for("chat", "npcFlags: ", 20, after="ni"), w(0.5), mark("nie")]
    acts += aiinfo_read(CLS_MIST, "the selected Mist")
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on Mist's level (|dz| < 3 yd) within 15 yd (2D) of her spawn (`.go creature`, `cre`); otherwise cannot judge"),
           unit_premise("v0", MIST, "Mist", "faction 80 is friendly to the Alliance, `w0510:5028`; MI1"),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="MI1: at rest Mist is a quest giver (npc flags 2, `w0510:5028`); otherwise an earlier run's follow is not over (her respawn is 300 s) and the card cannot be judged"),
           E("Faction: 80.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="MI1: at rest Mist has faction 80, Darnassus (`w0510:5028`); otherwise cannot judge")]
    chk += aiinfo_checks(CLS_MIST, "Mist", "ReactorAI from her NO_AGGRO template today, CreatureEventAI from the rows package")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", what, acts, chk, control=True)


def accept_mist():
    """MI1, Q1, MI2, MI3: the accept by Mist's own dialog (`.quest add` passes no giver, so no hook), then her faction and flags at acc+1."""
    acts = [lua("trtAcc = nil return trtwatch()", "the monster-say record is armed afresh at the accept (and no earlier run's accept clock is left)")] + pick_unit(MIST)
    acts += [click(M_GUID, "the player's click on Mist opens her quest dialog (a quest giver with one quest)"), w(1)]
    acts += lread("dl", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept() if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'", every=2, mx=10, mk="acc",
                   c="the player presses Accept on 938 \"Mist\" (the clock trtAcc is the accept: the module's hook runs at it)"), w(0.5),
             hold_until("trtAcc", 1)]
    acts += [mark("f1"), say(".npc info", "FALLBACK, a GM read at the accept + 1 s: her faction and npc flags (GM mode stays off: the command asks the account's level)"),
             wait_for("chat", "npcFlags: ", 20, after="f1"), w(0.5), mark("f1e")]
    acts += lread("ap", "return trtAcc and 'td accept=pressed' or 'td accept=none'", "MI1: the accept was pressed on Mist's dialog (the flow, not the dialog's text)")
    acts += lread("qa", "return trtq('%s')" % QT_MIST, "Q1: 938 is in the quest log")
    acts += status_read("qs", Q_MIST, "Q1: the quest as the server holds it after the accept (INCOMPLETE)")
    chk = [E("td accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="MI1: Mist's dialog opened on the click and its Accept was pressed (the flow's own read; the dialog's title text is benilla's and only recorded); otherwise the "
                   "accept was not played and the step cannot be judged"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_MIST, "chat", after="qs", before="qse", mn=1,
             quote="Q1: the server holds 938 as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`; the server's side of the quest log's read)"),
           E("td q=open", "lua", after="qa", before="qae", mn=1,
             quote="Q1: after the accept 938 is in the quest log and neither complete nor failed (`w0507:1891`, from Mist to Arynia, Alliance, MinLevel 7, no chain)"),
           E("Faction: 79.", "chat", after="f1", before="f1e", mn=1,
             quote="MI2: the accept gives Mist faction 79, Darnassus' escort faction (`td:130-142`, `fol:314-351`): `.npc info` at the accept + 1 s says \"Faction: 79.\"; "
                   "D1: rows have no accept hook (R1)"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="MI3: and her npc flags go to 0, so there is no second accept while she follows (`fol:344`): `.npc info` says \"npcFlags: 0.\"; D1 (R1)")]
    return acts, chk


def walk_leg(i, n, x, y, hop_wait=4):
    """One leg of the walk to the well: trt walk, One's place by `.gps`, and the leg's end by `.go xyz` if the walk was blocked."""
    acts = [A({"walk_to": [x, y]}, "leg %d of %d of the walk to Arynia's well, 357 yd south-south-west of Mist (trt walk; the legs are at most 60 yd)" % (i, n))]
    acts += [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"), w(0.5),
             mark("p%d" % i), say(".gps", "FALLBACK, a GM read: One's place at the leg's end"),
             until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
             lua("if not (trtGX and trtGY) then trtD = nil return 'td p%d noread' end trtD = math.sqrt((trtGX - (%.1f)) ^ 2 + (trtGY - (%.1f)) ^ 2) "
                 "return 'td p%d d=' .. string.format('%%.1f', trtD)" % (i, x, y, i), "the distance to the leg's end"), w(1)]
    acts += [lua("if not trtD or trtD > 12 then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                 "return 'td leg%d=fallback' end return 'td leg%d=walked'" % (LEG_FB[i - 1], i, i),
                 "FALLBACK: the walk did not bring One to the leg's end (a blocked leg): the point by `.go xyz`, then the player again"), w(hop_wait)]
    return acts


def card_mist():
    S = step_marks(["Accept", "Walk", "Home", "Turn in"])
    setup = setup_mist("Setup: god mode, one hop to Mist, her flags and faction before the accept and her AI class read (W2, MI1)")
    acts, chk = accept_mist()
    s_accept = Step("Accept", "One accepts 938 through Mist's dialog: faction 79, npc flags 0 (Q1, MI2, MI3)", acts, chk)

    # Walk: seven legs around the Kalidar tree; at each leg's end Mist is within the client's follow range of One.
    acts = [lua("return trtwatch()", "the monster-say record is armed afresh for the walk and the arrival"), mark("wk")]
    chk = [E("td q=open", "lua", after=S["Accept"], before="qae", mn=1, premise=True,
             quote="938 is in the quest log after the accept (the Accept step's read); otherwise there is no escort to walk"),
           F("td q=failed", "lua", after=S["Walk"],
             quote="MI4: the quest does not fail on the way (its 540 s limit is far off and Mist stays within the lost check's 100 yd): no read of 938 as failed in the quest log "
                   "for the whole step")]
    n = len(LEGS)
    for i, (x, y, z) in enumerate(LEGS[:-1], 1):
        acts += walk_leg(i, n, x, y)
        acts += pick_unit(MIST, every=0.5, mx=12)
        acts += [mark("g%d" % i),
                 until("if UnitName('target') ~= 'Mist' then TargetByName('Mist', true) return false end return CheckInteractDistance('target', 4)", every=0.5, mx=30,
                       c="MI4: One waits for Mist to come within the follow range, at most 15 s (a follower holds back while she fights a hostile that pulled One, "
                         "`fol:49-90`, and comes on at her evade, `fol:160-185`, `fol:225-231`): the premise of the next leg"),
                 lua("return trtmist() .. ' ' .. trtq('%s')" % QT_MIST, "MI4: Mist's distance to One after the wait, and 938's state in the quest log"), w(1),
                 mark("g%de" % i)]
        chk.append(E("td mist=near", "lua", after="g%d" % i, before="g%de" % i, mn=1,
                     quote="MI4: at leg %d's end Mist comes within the client's follow range (CheckInteractDistance 4, 30 yd) of One within 15 s: she follows the accepting "
                           "player (`fol:349`, `MoveFollow` at `PET_FOLLOW_DIST`). The clause is the follow, not her place at One's stop (the SHEET's read is the premise "
                           "of the next leg, she is not lost): a follower fighting a hostile that pulled One holds back for the fight (`fol:49-90`, `fol:210`) and "
                           "comes on at her evade (`fol:160-185`, `fol:225-231`); D1: on rows without R1 she stands still on her spawn, 60 yd and more away, and never "
                           "comes (R1)" % i))
    chk.append(E("move 3568 ", "wire", after="wk", before="g1e", mn=1,
                 quote="MI4: Mist's first move on the wire comes while One walks the first leg (`fol:349`, `MoveFollow`; after the accept she follows by her own `MoveFollow`, so "
                       "she moves when One does): wire `move 3568`; D1: on rows she never moves (R1)"))
    s_walk = Step("Walk", "One walks Mist to within a leg of Arynia's well: she follows at each leg's end (MI4)", acts, chk, timeout=270)

    # Home: the last leg and the arrival (1330, 1340, the credit, the vanish). Mist comes within 10 yd of Arynia while One still walks it (the leg ends
    # 3 yd short of Arynia, Mist follows a yard or two behind), so the clock and the mark w are set before the leg, and the vanish hangs on the chat line of 1330.
    # The arrival is gated by her fight (`td:66`, no victim): a hostile that pulled One on the way (the harpies by leg 1's end) holds it back until the
    # fight is over, so the wait for 1330 runs 30 s from the later of the leg's start and the last poll that saw her or One in combat (trtF).
    acts = [lua("return trtwatch()", "the monster-say record is armed afresh for the arrival"),
            lua("trtW0 = GetTime() trtF = nil return 'td w clock'", "the clock of the arrival: One sets off on the last leg (no earlier fight clock is left)"),
            mark("w")]
    acts += walk_leg(n, n, LEGS[-1][0], LEGS[-1][1], hop_wait=2)
    acts += here("ar", ARYNIA_AT[0], ARYNIA_AT[1], ARYNIA_AT[2], 5, "the place read at the well: One within 5 yd of Arynia and on her level")
    acts += [until("if trtsaid('1330') then return true end if UnitAffectingCombat('player') then trtF = GetTime() end "
                   "if UnitName('target') ~= 'Mist' then TargetByName('Mist', true) "
                   "elseif UnitAffectingCombat('target') then trtF = GetTime() end return GetTime() - math.max(trtW0, trtF or 0) > 30", every=0.5, mx=360, mk="h",
                   c="MI5: One waits at the well for Arynia's line 1330 (it is mostly heard on the way): at most 30 s from the later of the last leg's start and "
                     "the last poll that saw Mist or One in combat (her arrival waits for her fight, `td:66`), 180 s in all"),
             w(1.5, "1340 comes in the same tick: the read waits 1.5 s")]
    acts += lread("hs", "return trtsayat('1330', math.max(trtW0, trtF or 0), 0, 30) .. ' spk=' .. tostring(trtSpk['1330']) .. ' ' .. "
                        "trtsayat('1340', trtSay['1330'], -1, 1) .. ' td fight=' .. (trtF and string.format('%.1f', (trtSay['1330'] or GetTime()) - trtF) or 'none')",
                  "MI5 / MI6: the monster-say record's 1330 within 30 s of the later of the last leg's start and the last seen fight, its speaker, 1340 within "
                  "1 s of it, and a record, not judged: the seconds from the last seen fight to 1330 (none: no fight at the well)")
    acts += [w(0.5)] + status_read("hq", Q_MIST, "MI7: the quest as the server holds it at h + 3 (COMPLETE)")
    acts += lread("hq2", "return trtq('%s')" % QT_MIST, "a record, not judged: the quest log's 938 beside the server's read (benilla's isComplete is unverified)")
    acts += [until("return GetTime() - (trtSay['1330'] or trtW0) >= 10", every=0.5, mx=40, c="One waits to 10 s after 1330 for the count of the lines")]
    acts += lread("hn", "return trtn('1330') .. ' ' .. trtn('1340')", "MI5 / MI6: how many times each line was said in 10 s: exactly one")
    chk = [here_check("ar", "same-level: One stands within 5 yd of Arynia (2D) on her level (|dz| < 3) after the last leg, the premise of the arrival (MI5); otherwise cannot judge"),
           E("td say1330=ok", "lua", after="hs", before="hse", mn=1,
             quote="MI5: when Mist, following, comes within 10 yd of Arynia, Arynia says text 1330 (`td:62-74`, `DoScriptText(SAY_AT_HOME, pWho)`; broadcast text 1330, female "
                   "text, `bt:49`): the monster-say record holds it within 30 s of the later of the last leg's start (the leg is about 9 s of walk) and the last poll that saw Mist or One in combat "
                   "(the arrival needs her without a victim, `td:66`: a hostile that pulled One holds it back until the fight is over); D2: rows say nothing (R1)"),
           E("spk=" + ARYNIA, "lua", any_=["Arynia", "Cloudsbreak"], after="hs", before="hse", mn=1,
             quote="MI5: the speaker of 1330 is Arynia (`td:70`, `pWho`; the record's sender name, benilla's CHAT_MSG arg2: any of her name's words, the exact string "
                   "is unverified until a first run, lab point 7); D2"),
           E("td say1340=ok", "lua", after="hs", before="hse", mn=1,
             quote="MI6: and Mist emotes 1340, \"%s growls in acknowledgement before straightening and making her way off into the forest.\" (`td:78`, `bt:49`): the "
                   "monster-emote record holds it within 1 s of 1330; D2 (R1)"),
           E("td n1330=1", "lua", after="hn", before="hne", mn=1,
             quote="MI5: exactly one 1330 in the 10 s after it is said (no second line, no double with a rows script on a C++ world, SHEET 1.8); D2"),
           E("td n1340=1", "lua", after="hn", before="hne", mn=1, quote="MI6: exactly one 1340 in the same 10 s; D2"),
           E("Quest ID: %d - [COMPLETE]" % Q_MIST, "chat", after="hq", before="hqe", mn=1,
             quote="MI7: Mist's arrival credits 938 (`td:80-84`, `GroupEventHappens`, `Player.cpp:15977-15992`): the server holds it as COMPLETE 3 s after 1330 (`.quest status` after the "
                   "hearing h; the credit comes in 1330's tick, `td:70-84`); D2: on rows 938 can never complete (R1)"),
           E("gone 3568", "wire", anchor=TXT["1330"], anchor_log="chat", after="w", within=5, mn=1,
             quote="MI8: she vanishes at the next follow check (`td:87`, `SetFollowComplete()` with no end event, `fol:215-220`, `DisappearAndDie`): wire `gone 3568` within 5 s of "
                   "Arynia's line 1330 in the chat log (the follow check is 300 ms, the tap writes `gone` when the client's 2 s fade ends; GM has been off since the Setup); "
                   "D2, D8: the C++'s vanish 0.3 s after an emote that says she walks off is kept (the module's defect 2, R1 copies it)")]
    s_home = Step("Home", "One walks the last leg: Arynia greets Mist, Mist answers, 938 is complete and she is gone (MI5-MI8)", acts, chk, timeout=300)

    # Turn in: the quest's ender.
    acts = [lua("trtR = nil return 'td turn-in'", "no earlier run's reward clock is left")] + pick_unit(ARYNIA)
    acts += [click(A_GUID, "the player's click on Arynia opens her quest dialog (938 is complete and she is its ender, `rel`)"), w(1),
             until("local r = trtturnin() if r == 'reward' then trtR = GetTime() end return r == 'reward'", every=2, mx=12, mk="t",
                   c="the player works the quest dialog of 938 to the reward and takes the one choice (the quest has three; the first)"), w(2)]
    acts += lread("tq", "return trtq('%s')" % QT_MIST, "Q3: 938 is gone from the quest log")
    acts += status_read("tr", Q_MIST, "Q3: the quest as the server holds it after the turn-in (rewarded)")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_MIST, "chat", after="hq", before="hqe", mn=1, premise=True,
             quote="MI7's premise: the server held 938 as COMPLETE before the turn-in (the Home step's `.quest status`); otherwise (rows today) the turn-in cannot be judged"),
           E("td q=absent", "lua", after="tq", before="tqe", mn=1,
             quote="Q3: the turn-in at Arynia takes 938 out of the quest log (`rel`, `w0507:1891`, `w0511:4468-4472`; the core's reward, Darnassus +100): equal on both once MI7 holds (D9)"),
           E("Rewarded: Yes", "chat", after="tr", before="tre", mn=1,
             quote="Q3: and the server holds 938 as rewarded (`.quest status` \"Rewarded: Yes\", `Commands.cpp:4276`); equal on both once MI7 holds (D9)")]
    s_turn = Step("Turn in", "One turns 938 in at Arynia (Q3)", acts, chk, timeout=60)

    steps = finish(setup, [s_accept, s_walk, s_home, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("td-mist", "Mist",
        "Teldrassil: One escorts Mist to Sentinel Arynia Cloudsbreak: the follow, Arynia's line, the credit, Mist gone, the turn-in (W2, MI1-MI8, Q1, Q3)",
        steps, 300, SETUP_WHY, TRASH_WHY_WALK, {}, [
            "Measures W2, MI1-MI8, Q1, Q3 (SHEET 5: Setup, Accept, Walk, Home, Turn in; Mist 49625, Arynia 46907, the quest 938). FALLBACKs: the hop, god mode, the reads "
            "(`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), and a `.go xyz` to a leg's end only if a walk is blocked (a leg is at most 60 yd, so Mist stays inside "
            "the lost check's 100 yd). The accept by Mist's own dialog (`.quest add` passes no giver, so the hook would never run), the walk, the waiting and the turn-in are a "
            "player's. GM mode stays off for the reads after the accept (`.npc info` and `.quest status` ask the account's level), so the arrival's windows meet no GM. "
            "The walk is seven legs of at most 60 yd to the well (378.1 yd): three along the straight line (357.7 yd), then four that bend east of a Kalidar tree whose lower "
            "branch stands 16 yd under the forest floor on that line (a blocked walk to it and its `.go xyz` dropped One through the branch); at the end of each of the first six Mist "
            "is read within the client's follow range (30 yd) after a wait of at most 15 s for her (she holds back while she fights a hostile that pulled One). The seventh leg is the Home step's: Mist comes within 10 yd of Arynia while One still walks it (it ends 3 yd "
            "short of her), so 1330, 1340, the credit and the vanish come on the way, and the mark w and the clock trtW0 are set before the leg. Marks: acc the accept, wk the "
            "walk's start, w the last leg's start, h the hearing of 1330 (an `until`'s, usually at once; without it 30 s after the later of w and the last seen fight of Mist or One, trtF). MI8 is anchored on Arynia's 1330 in the chat log, and its window is 5 s, "
            "not the sheet's 3: the tap writes `gone` when the client's 2 s fade of the destroyed unit ends, so the follow check's 300 ms plus the fade is about 2.5 s. "
            "The dialog's title is recorded, not judged (benilla's quest frames are unverified); the accept's premise is the flow's own read. KNOWN FAILS: none declared. "
            "The rows update 20261111140000 (R1, SHEET 8.2: Mist's accept script, her follow, lines and credit) is applied on every world, so every step is expected "
            "green on both modes; Turn in keeps its premise (938 complete, MI7)."
            " RERUN: Mist is gone 300 s after the arrival "
            "(and Arynia stands still); run td-mist and td-mist-lost on one world one after the other, never at once (one Mist). The module's defects 1 and 3 (SHEET 8.2) are "
            "notes: no card meets them."])


def card_mist_lost():
    S = step_marks(["Accept", "Away", "Back", "Timer"])
    setup = setup_mist("Setup: god mode, one hop to Mist, her flags and faction before the accept and her AI class read (W2, MI1)")
    acts, chk = accept_mist()
    s_accept = Step("Accept", "One accepts 938 through Mist's dialog: faction 79, npc flags 0 (Q1, MI2, MI3)", acts, chk)

    # Away: the hop 150 yd off, Mist vanishes, the quest is left to its timer.
    acts = [hold_until("trtAcc", 4)]
    acts += [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place before the hop"), w(0.5),
             mark("l0"), say(".gm on", "FALLBACK: the hop away is a GM's (DECISIONS 3: a run on foot may never shake a follower that runs as fast)"), w(1),
             say(FB_AWAY, "FALLBACK: One goes 150 yd from Mist's spawn, off the way to the well (SHEET lab point 4)"), w(3)]
    acts += [say(".gm off", "One is a player again"), w(1), say(".gm visible on"), w(1), mark("l")]
    acts += [lua("trtL = GetTime() trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the clock of the loss; One's own place (the `.gps` reads the selection)"),
             w(0.5), mark("ad"), say(".gps", "FALLBACK, a GM read: One's place, the premise that One is beyond the lost check's 100 yd"),
             until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
             lua("if not (trtGX and trtGY) then trtD = nil return 'td ad noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                 "return 'td ad ' .. (trtD > %d and 'away' or 'near') .. ' d=' .. string.format('%%.1f', trtD)" % (MIST_AT[0], MIST_AT[1], AWAY_MIN),
                 "the distance from Mist's spawn"), w(1), mark("ade")]
    acts += [hold_until("trtL", 5)]
    acts += lread("aq", "return trtq('%s')" % QT_MIST, "MI9: 938 in the quest log 5 s after the hop: still open (isComplete nil)")
    acts += status_read("as", Q_MIST, "MI9: the quest as the server holds it after the loss (INCOMPLETE, not FAILED)")
    acts += [mark("ag")]
    chk = [E("td q=open", "lua", after=S["Accept"], before="qae", mn=1, premise=True,
             quote="938 is in the quest log after the accept (the Accept step's read); otherwise there is no escort to lose"),
           E("td ad away", "lua", after="ad", before="ade", mn=1, premise=True,
             quote="One stands more than %d yd (2D) from Mist's spawn after the hop (150.0 yd): beyond the lost check's 100 yd (`fol:15`, `fol:262-268`); otherwise cannot judge" % AWAY_MIN),
           E("gone 3568", "wire", after="l0", within=10, mn=1,
             quote="MI9: One is beyond 100 yd of her leader, so Mist vanishes at the next follow check (`fol:262-268`, `Creature.cpp:3435-3447`, `DisappearAndDie`): wire `gone 3568` "
                   "within 10 s of the hop (the 300 ms check, the tap's 2 s fade, the hop's wait); GM has been off for 2 s or more when the window ends; D3: on rows she never leaves (R1)"),
           E("td q=open", "lua", after="aq", before="aqe", mn=1,
             quote="MI9: the quest is not failed by her: 938 is still in the quest log, neither complete nor failed (isComplete nil), 5 s after the hop (`fol:262-268` leaves the "
                   "quest alone); only its 540 s limit fails it (the Timer step)"),
           E("Quest ID: %d - [INCOMPLETE]" % Q_MIST, "chat", after="as", before="ase", mn=1,
             quote="MI9: and the server still holds 938 as INCOMPLETE after the loss (`.quest status`, `Commands.cpp:4276`; `OnEscortFailed(false)` is empty, "
                   "`ScriptedFollowerAI.h:50`): the server's side of the quest log's read")]
    s_away = Step("Away", "One goes 150 yd away from Mist: she vanishes and 938 stays open (MI9)", acts, chk, timeout=90)

    # Back: wait for her respawn at her spawn.
    acts = [say(".gm on"), w(1), say(FB_HOME, "FALLBACK: One goes back to Mist's spawn to wait for her respawn (GM off at once)"), w(3)]
    acts += list(GM_OFF)
    acts += [until("return GetTime() - trtL >= 290", every=1, mx=330, mk="rw", c="MI10's window opens 290 s after the loss (she respawns 300 s after it, `cre`)"),
             until("return GetTime() - trtL >= 321", every=0.5, mx=(321 - 290 + 15) * 2, c="One waits at the spawn to the window's end (l + 320 s)")]
    acts += pick_unit(MIST, every=1, mx=15)
    acts += [mark("f2"), say(".npc info", "FALLBACK, a GM read: her faction and npc flags after the respawn (GM mode stays off)"), wait_for("chat", "npcFlags: ", 20, after="f2"),
             w(0.5), mark("f2e")]
    chk = [E("gone 3568", "wire", after="l0", before="ag", mn=1, premise=True,
             quote="MI10's premise: she vanished in the Away step (otherwise she never left, as on rows today, and her return cannot be judged)"),
           E("seen 3568", "wire", after="rw", within=31, mn=1,
             quote="MI10: 300 s after she vanished Mist is back at her spawn (`cre` respawn 300, `fol:147-158`): wire `seen 3568` from 290 to 321 s after the loss, One waiting at "
                   "the spawn with GM off long before; D3: on rows she never left"),
           E("Faction: 80.", "chat", after="f2", before="f2e", mn=1,
             quote="MI10: back with her template's faction 80, not the escort's 79 (`fol:147-158`, `Creature.cpp:2215`, `TEMPFACTION_RESTORE_RESPAWN`)"),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1, quote="MI10: and a quest giver again (npc flags 2, the template's)")]
    s_back = Step("Back", "One waits at Mist's spawn: she is back after 300 s with faction 80 and her flags (MI10)", acts, chk, timeout=520)

    # Timer: 938 fails at its 540 s limit. The server's state brackets the failure (INCOMPLETE at the accept + 534 s, FAILED at + 552 s); the
    # client's isComplete -1 is recorded beside it, not judged (benilla's quest log flag is unverified for a timed failure).
    acts = [until("return GetTime() - trtAcc >= 534", every=1, mx=400, c="Q2: One waits to 534 s after the accept; the quest's limit is 540 s (`w0507:1891`)")]
    acts += status_read("t0", Q_MIST, "Q2: the quest as the server holds it 6 s before its limit (INCOMPLETE)")
    acts += [until("return GetTime() - trtAcc >= 552", every=0.5, mx=60, c="Q2: One waits to 552 s after the accept, 12 s past the limit")]
    acts += status_read("t1", Q_MIST, "Q2: the quest as the server holds it 12 s past its limit (FAILED)")
    acts += lread("tq", "local t = GetTime() - trtAcc return 'td timer=' .. trtq('%s') .. ' t=' .. string.format('%%.0f', t)" % QT_MIST,
                  "a record, not judged: the quest log's 938 beside the server's read (failed is isComplete -1)")
    acts += [lua("return trtabandon('%s')" % QT_MIST, "cleanup, not judged: the failed 938 is abandoned, so a rerun starts clean"), w(2)]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_MIST, "chat", after="t0", before="t0e", mn=1,
             quote="Q2: 6 s before its 540 s limit the server still holds 938 as INCOMPLETE (`.quest status`, `Commands.cpp:4276`): Mist's loss did not fail it (MI9)"),
           E("Quest ID: %d - [FAILED]" % Q_MIST, "chat", after="t1", before="t1e", mn=1,
             quote="Q2: 938 fails at its 540 s limit unless complete (`w0507:1891` LimitTime 540, `ObjectMgr.cpp:4332`, `Player.cpp:1688-1712`, `FailQuest` sets "
                   "QUEST_STATUS_FAILED): the server holds it as FAILED 12 s past the limit, so it failed between 534 and 552 s after the accept; equal on both (D9)")]
    s_timer = Step("Timer", "One waits out the quest's 540 s limit: 938 fails (Q2)", acts, chk, timeout=380)

    steps = finish(setup, [s_accept, s_away, s_back, s_timer])
    assert [s.name for s in steps[1:]] == list(S)
    add("td-mist-lost", "Mist",
        "Teldrassil: One goes 150 yd from Mist: the escort is lost, she vanishes, comes back after 300 s, and 938 fails at its limit (W2, MI1-MI3, MI9, MI10, Q1, Q2)",
        steps, 600, SETUP_WHY, TRASH_WHY_MIST, {}, [
            "Measures W2, MI1-MI3, MI9, MI10, Q1, Q2 (SHEET 5: Setup, Accept, Away, Back, Timer; Mist 49625, the quest 938). FALLBACKs: the hops (the way away by `.go xyz` to "
            "%s, %.1f yd from Mist's spawn on the tree's top and off the way to the well, SHEET decision 3, lab point 4; the way back to her spawn), god mode, the reads "
            "(`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`). The accept by Mist's own dialog, the waiting and the quest's own failure are a player's. The mark l0 is set before the hop "
            "and l after `.gm off` and a second's wait: the vanish happens at the next 300 ms follow check after the hop, so MI9's window starts at l0 and ends 10 s "
            "after it, GM off for 2 s or more when it ends. MI10's window is from 290 to 321 s after the loss (Back), the clock trtL being the read after the hop. The time "
            "limit is read in this card (SHEET DECISIONS 5) on the server's side: the Timer step reads 938 by `.quest status` as INCOMPLETE 534 s after the accept and as "
            "FAILED 552 s after it (the client's isComplete -1 is recorded beside it, not judged); the abandon after it is cleanup and not judged. MI9's not-failed is "
            "read the same way, on the server and in the quest log. KNOWN FAILS: none declared. The rows update 20261111140000 (R1: Mist's accept script and her lost check) "
            "is applied on every world, so every step is expected green on both modes; Back keeps its premise (she left), Timer's Q2 is the core's. About 10 min in all. RERUN: Mist is back 300 s after the loss; do not run td-mist on the same world at the same time. MI11 (a quest "
            "abandoned while she follows) is the same abort line and is not carded."
            % (FB_AWAY.replace(".go xyz ", "").rsplit(" ", 1)[0], AWAY_D)])


# Sethir's wait spot: on his patrol between its sixth point (11024.5, 1910.8, a 10 s wait) and its seventh (11038.2, 1916.3), which he passes both
# ways (0.6 and 0.9 yd off his line; the rows run's pull stopped him 4.2 yd from it, at 11033.2 1914.4). The whole patrol is a Kalidar tree's
# branch high over the terrain and narrower than a walk-in leg, so One waits on it for Sethir and never walks after him.
S_WAIT = (11037.3, 1915.3, 1329.4)
FB_S_WAIT = FLOOR.go(1, S_WAIT[0], S_WAIT[1], S_WAIT[2], "Sethir's wait spot on his patrol, between its sixth and seventh points")

# The swing's guard (as test-cases/Elwynn-Forest/el_cards.py's): AttackTarget() toggles the swing, so a poll that calls it on every repeat turns
# it off every second time; trtswing() calls it only while One is not swinging (PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT are the swing's own
# start and end). trthunt(n, lim): one kill of a living unit named n, a player's: the pick by the name, a corpse passed over by the tab
# (TargetNearestEnemy skips corpses) and another living name tabbed on; the swing 0.5 s after the pick (the turns come first); true once the
# unit One swung at is dead or gone, or when none is found in lim seconds (trtKF: this hunt and the rest give up).
LUA_SWING = (
    "function trtswatch() if not trtSW then trtSW = CreateFrame('Frame') trtSW:RegisterEvent('PLAYER_ENTER_COMBAT') "
    "trtSW:RegisterEvent('PLAYER_LEAVE_COMBAT') trtSW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "else trtSwing = false end end) end return 'td swatch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() AttackTarget() end return 'td swing=' .. tostring(trtSwing) end "
    "function trthunt(n, lim) if trtKF then return true end if GetTime() - trtKs > lim then trtKF = true return true end "
    "if UnitName('target') == n and not UnitIsDead('target') then if not trtPk then trtPk = GetTime() end "
    "if GetTime() - trtPk >= 0.5 then trtCur = true trtswing() end return false end "
    "trtPk = nil if trtCur then trtCur = nil return true end "
    "if trtPA and GetTime() - trtPA < 3 and UnitExists('target') and not UnitIsDead('target') then trtPA = GetTime() TargetNearestEnemy() return false end "
    "trtPA = GetTime() TargetByName(n, true) if UnitIsDead('target') then TargetNearestEnemy() end return false end "
    "return trtswatch()")


def card_sethir():
    S = step_marks(["Pull", "Kill"])
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TD, "the card's Lua helpers: the monster-say record, the unit read"),
            lua("return trtwatch()", "the monster-say record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += setup_hop(S_GUID, "Sethir the Ancient (his live spot on the patrol)", "no game_tele names the place; `.go creature` follows his live spot, SE1")
    acts += [pick(SETHIR, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s')" % SETHIR, "Sethir: alive and out of combat, near or far (his patrol may have taken him on during the hop's wait)")
    acts += aiinfo_read(CLS_SETHIR, "the selected Sethir")
    acts += [clear_target(), w(0.5),
             say(FB_S_WAIT, "FALLBACK, setup: One goes to the wait spot on Sethir's patrol (the branch he walks; GM stays on, so he does not pull One yet)"), w(3)]
    acts += here("sw", S_WAIT[0], S_WAIT[1], S_WAIT[2], 3, "the place read on the wait spot: One on the branch of Sethir's patrol")
    acts += [mark("su")]
    chk = [E("td unit=ok near idle", "lua", any_=["td unit=ok far idle"], after="v0", before="v0e", mn=1, premise=True,
             quote="Sethir the Ancient is alive and out of combat after the hop, within 11 yd of One or farther (`.go creature` follows his live spot and he walks on, SE1); "
                   "GM mode is still on, so he does not pull One here (faction 14 is hostile; level 12 against One's 60 he pulls only within 5 yd, `Creature.cpp:2110-2113`, "
                   "`w0510:7155`); otherwise a pull, an earlier run's fight or a corpse is there and the card cannot be judged"),
           here_check("sw", "same-level: One stands on the wait spot of Sethir's patrol (within 3 yd 2D, |dz| < 3), the branch he walks between his sixth and seventh "
                            "points (`tw_world_creature_movement.sql`, guid 2499); otherwise One is off the branch and the pull cannot be judged"),
           F("seen 6911", "wire", after="s0", before="su", premise=True,
             quote="SE9: the Minion of Sethir 6911 has no spawn of its own (`cre`): none is seen in the Setup; otherwise a minion of an earlier pull stands about and the six cannot "
                   "be counted"),
           FERR("s0", "a console error while the Setup plays")]
    chk += aiinfo_checks(CLS_SETHIR, "Sethir", "AggressorAI from his template today, CreatureEventAI from the rows package")
    setup = Step("Setup", "Setup: god mode, one hop to Sethir the Ancient, alive and out of combat, his AI class read, One on the wait spot of his patrol; GM stays on to the pull (W2, SE1, SE9)",
                 acts, chk, control=True)

    # Pull: GM off at a0; One stands on the wait spot in Sethir's way and he pulls One when his patrol brings him within 5 yd. One neither walks
    # after him (the branch) nor swings: the fight is his, and Sethir lives on for the Kill.
    acts = [lua("return trtwatch()", "the monster-say record is armed afresh for the pull")] + pick_unit(SETHIR, every=0.5, mx=16)
    acts += lread("pv", "return trtunit('%s')" % SETHIR, "the premise: Sethir selected, alive, still out of combat (GM is on)")
    acts += [mark("a0")] + list(GM_OFF)
    acts += [clear_target(), w(0.5)] + pick_unit(SETHIR, every=0.5, mx=16)
    acts += [until("return UnitAffectingCombat('player')", every=0.25, mx=480, mk="a",
                   c="One waits on the spot, a player in Sethir's way: he pulls One when his patrol brings him within 5 yd (at most 120 s, a round of the patrol "
                     "with its two 10 s waits); the mark a is One in combat"),
             w(3.5, "the window of the pull: the line, the six minions and their attacks")]
    acts += lread("ps", "return trtn('66151')", "SE2: the monster-say record's count of 66151 in the pull")
    acts += [w(1), mark("ae")]
    FILFH = TXT["66151"]
    chk = [E("td unit=ok near idle", "lua", any_=["td unit=ok far idle"], after="pv", before="pve", mn=1, premise=True,
             quote="Sethir is selected, alive and out of combat before GM goes off; otherwise cannot judge"),
           F("seen 6911", "wire", after=S["Pull"], before="a0", premise=True,
             quote="SE9: no Minion of Sethir is seen before GM goes off (they are summoned only, `cre`, and no aggro is possible under GM); otherwise cannot judge"),
           E("attack start by 6909 on player", "wire", after="a0", before="ae", mn=1,
             quote="SE6: Sethir fights One in melee (`td:116-122`; the core's AggressorAI on rows, D10): `attack start by 6909` on One after GM goes off; equal on both"),
           E(FILFH, "chat", after="a", within=2, mn=1,
             quote="SE2: at aggro Sethir says text 66151, \"Filfh! Filfh everywhere! The forests must be cleansed!\" (`td:105-107`, `MonsterSay`; broadcast text 66151, `bt:49`, "
                   "the data's typo; D11): the chat log holds it within 2 s of One's entering combat (the mark a is an `until`'s, so the window starts 2 s before it); "
                   "D4: rows have no aggro line (R1)"),
           E("td n66151=1", "lua", after="ps", before="pse", mn=1, quote="SE2: exactly one 66151 in the pull (the C++ and a rows script on one world say it once, SHEET 1.8); D4"),
           E("seen 6911", "wire", anchor=FILFH, anchor_log="chat", after="a0", within=2, mn=6, per_unit=True,
             quote="SE3: at aggro, right after his line, six Minions of Sethir 6911 appear within 8 yd of him (`td:108-113`, six `DoSpawnCreature(6911, 8.0f, ...)`): six "
                   "distinct `seen 6911` on the wire within 2 s of the line in the chat log; D4: rows summon none (R1)"),
           E("seen 6911", "wire", after="a0", before="ae", mn=6, mx=6, per_unit=True,
             quote="SE3: and no seventh in the step: exactly six distinct minions are seen from GM off to the step's end; D4"),
           E("melee by 6911 on player", "wire", any_=["attack start by 6911 on player"], anchor=FILFH, anchor_log="chat", after="a0", within=4, mn=6, per_caster=True,
             quote="SE4: each minion attacks the aggressor (`td:111-112`, `AttackStart(pUnit)`, the unit that started the fight): six distinct minions swing at One (a "
                   "`melee by 6911 on player`, hit or miss, or an `attack start by 6911 on player`) within 4 s of the line; the attack start alone is no count: a minion "
                   "summoned and set on One in one tick sends it before the client has the unit (the rows run had two of six, its six swings 1.9 s after the line); D4")]
    s_pull = Step("Pull", "One waits in Sethir the Ancient's way and he pulls One: he says his line and six minions attack One (SE2-SE4, SE6)", acts, chk, timeout=180)

    # Kill: six minions by melee, each corpse goes about 1 s after its death, then Sethir. The melee hold keeps One turned to his target (they all
    # stand on him: a walk-in is the hold's only if one is out of reach).
    acts = [lua(LUA_SWING, "the swing's guard and the hunt: AttackTarget() only while One is not swinging (it toggles), a corpse passed over by the tab"),
            lua("trtKF = false trtCur = nil trtPk = nil trtPA = nil return 'td kill'", "the kills start: no hunt has given up and none is on"),
            A({"melee": True}, "One holds melee with his target (turned to it, a walk-in only if it stands out of reach): the swings land")]
    for i in range(1, 7):
        acts += [lua("trtKs = GetTime() return 'td kill %d'" % i, "the clock of minion %d's hunt" % i), mark("k%d" % i),
                 until("return trthunt('%s', 40)" % esc(MINION), every=0.25, mx=200, mk="d%d" % i, face=True,
                       c="One kills minion %d of 6 by melee: picks a live Minion of Sethir, swings 0.5 s after the pick and holds the swing until it is dead (the mark d%d, "
                         "at most 0.25 s late); a hunt that finds none in 40 s ends this one and the rest at once (no minion: the step is the premise's)" % (i, i))]
    acts += [lua("trtKF = false trtCur = nil trtPk = nil trtPA = nil trtKs = GetTime() return 'td kill sethir'", "the six minions are dead: Sethir's hunt"),
             until("return trthunt('%s', 60)" % esc(SETHIR), every=0.25, mx=280, mk="sk", face=True, c="One kills Sethir by melee (the mark sk is his death)"),
             w(6, "the last corpse's `gone`"), mark("ke")]
    chk = [E("hp- 6911 0/", "wire", after=S["Kill"], before="ke", mn=6, per_unit=True, premise=True,
             quote="SE5's premise: six distinct minions died in the step (their death lines on the wire); otherwise their corpses cannot be judged")]
    for i in range(1, 7):
        chk.append(E("gone 6911", "wire", anchor="hp- 6911 0/", anchor_log="wire", after="k%d" % i, within=6, mn=1,
                     quote="SE5: minion %d's corpse goes about 1 s after its death (`TemporarySummon.cpp:101-122`, `TIMED_OR_CORPSE_DESPAWN` 1000 ms; the tap writes `gone` when the "
                           "client's 2 s fade ends): a `gone 6911` within 6 s of the first death line after its hunt's start (the hunts go in turn, so the first is its own); "
                           "D4: rows summon none (R1)" % i))
    chk.append(E("gone 6911", "wire", after=S["Kill"], before="ke", mn=6, per_unit=True,
                 quote="SE5: all six corpses are gone by the step's end: six distinct `gone 6911`; D4"))
    s_kill = Step("Kill", "One kills the six minions and Sethir: each minion's corpse is gone within seconds (SE5)", acts, chk, timeout=240)

    steps = finish(setup, [s_pull, s_kill])
    assert [s.name for s in steps[1:]] == list(S)
    add("td-sethir", "Sethir-the-Ancient",
        "Teldrassil: Sethir the Ancient pulls One: his line, six minions on One, their corpses gone after death (W2, SE1-SE6, SE9)",
        steps, 180, SETUP_WHY, TRASH_WHY_SETHIR, {}, [
            "Measures W2, SE1-SE6, SE9 (SHEET 5: Setup, Pull, Kill; Sethir 2499 and his minions 6911). FALLBACKs: the hops (`.go creature 2499` follows his live spot on the "
            "patrol, for the premise and the AI read; then a `.go xyz` to the wait spot %s on his patrol, between its sixth and seventh points), god mode, the reads "
            "(`.npc aiinfo`, `.gps`). The waiting in his way, the swings (`AttackTarget()` under a guard: it toggles) and the kills are a player's. His whole patrol is a "
            "Kalidar tree's branch high over the terrain, so One never walks after him: a walk-in along it fell off the branch (the C++ world's first run). GM stays on "
            "through the Setup and the Pull's premises and goes off at the mark a0: level 12 against One's 60 Sethir pulls only within 5 yd (`Creature.cpp:2110-2113`), "
            "so he pulls One when his patrol brings him by (he passes the spot twice a round). One does not swing in the Pull, so Sethir lives on to the Kill. Every Pull "
            "window counts from a0 or from his line 66151 in the chat log. The marks: a0 GM off, a One in combat (an `until`'s), k1-k6 each minion hunt's start, d1-d6 its "
            "end (the death, an `until` poll), sk Sethir's death. SE3's six minions are counted per unit on the wire (`seen 6911`) within 2 s of the line, SE4's per "
            "caster (a swing or an attack start) within 4 s of it; \"no seventh\" is the clause's max from a0 to the step's end. SE5's windows are 6 s from the minion's "
            "death line, not the sheet's 4: the tap writes `gone` when the client's 2 s fade ends, so a corpse unsummoned 1 s after its death is on the wire about 3 s "
            "after it. KNOWN FAILS: none declared. The rows update 20261111140000 (R1, SHEET 8.2: Sethir's aggro line and his six minions) is applied "
            "on every world, so every step is expected green on both modes; Kill keeps its premise (six minions died, SE5). RERUN: Sethir respawns 120 s after his death; the Setup's "
            "premise (alive, out of combat) reads a world that still waits as cannot judge."
            % FB_S_WAIT.replace(".go xyz ", "").rsplit(" ", 1)[0]])


def card_treshala():
    S = step_marks(["Turn in"])
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TD, "the card's Lua helpers: the monster-say record, the quest dialog, the bag count"),
            lua("return trtwatch()", "the monster-say record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += setup_hop(M_GUID, "Mist, only for the world proof", "Treshala's class is the same on both worlds (no GetAI), so W2 is read on Mist, SHEET DECISIONS 4")
    acts += [pick(MIST, every=0.5, mx=16), w(0.5)]
    acts += aiinfo_read(CLS_MIST, "the selected Mist (Treshala has no GetAI: her class is the same on both worlds)")
    acts += [clear_target(), w(0.5)]
    acts += setup_hop(T_GUID, "Treshala Fallowbrook in Darnassus", "no game_tele names the place; `.go creature` stands One at her")
    acts += [pick(TRESHALA, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s')" % TRESHALA, "Treshala: alive, within 11 yd of One, out of combat")
    acts += [SELF, w(0.5),
             say(".quest add %d" % Q_MORT, "FALLBACK, setup: 1142 by GM (Q4: the giver Heralath stands in Razorfen Kraul after a dungeon drop, not the module's; `.quest add` passes no giver)"), w(1.5),
             say(".additem 5825", "FALLBACK, setup: Treshala's Pendant, the quest's item (Q4)"), w(1.5)]
    acts += status_read("qv", Q_MORT, "Q4: the quest as the server holds it with the pendant in the bags (COMPLETE)")
    acts += [pick(TRESHALA, every=0.5, mx=16), w(0.5)]
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [unit_premise("v0", TRESHALA, "Treshala Fallowbrook", "faction 80, `w0510:5777`"),
           E("Quest ID: %d - [COMPLETE]" % Q_MORT, "chat", after="qv", before="qve", mn=1, premise=True,
             quote="Q4: the server holds 1142 as COMPLETE after the GM's add and the pendant (the dungeon chain is not the subject; the line text of the client's log is not read); "
                   "otherwise the turn-in cannot be played")]
    chk += aiinfo_checks(CLS_MIST, "Mist (the world proof: Treshala has no GetAI)", "ReactorAI from her NO_AGGRO template today, CreatureEventAI from the rows package")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, a hop to Mist for the world proof (W2), a hop to Treshala in Darnassus, 1142 and the pendant by GM, GM off (W2, Q4)", acts, chk, control=True)

    acts = [lua("trtR = nil return trtwatch()", "the monster-say record is armed afresh for the turn-in (and no earlier run's reward clock is left)")] + pick_unit(TRESHALA)
    acts += [click(T_GUID, "the player's click on Treshala opens her quest dialog (1142 is complete and she is its ender, `rel:1517`)"), w(1)]
    acts += lread("dl", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [lua("trtN0 = trtcount(6751) + trtcount(6752) return 'td items0=' .. trtN0", "TR3: the choices 6751 / 6752 are not in the bags yet"), w(0.5),
             until("local r = trtturnin() if r == 'reward' then trtR = GetTime() end return r == 'reward'", every=2, mx=14, mk="r",
                   c="the player works the quest dialog of 1142 to the reward and takes the first choice (the mark r is the reward: Treshala's hook runs at it)"), w(2.5)]
    acts += lread("rr", "return trtR and 'td reward=taken' or 'td reward=none'", "TR1: the dialog reached the reward and the choice was taken (the flow's own read)")
    acts += lread("tq", "return trtq('%s') .. ' items=' .. (trtcount(6751) + trtcount(6752))" % QT_MORT,
                  "TR3: 1142 is gone from the quest log and a choice (6751 or 6752) is in the bags (a bag scan)")
    acts += status_read("ts", Q_MORT, "TR3: the quest as the server holds it after the turn-in (rewarded)")
    acts += [until("return GetTime() - trtR >= 5.5", every=0.5, mx=24, c="One waits to 5.5 s after the reward for the cry's count")]
    chk = [E("td reward=taken", "lua", after="rr", before="rre", mn=1, premise=True,
             quote="TR1: Treshala's dialog took 1142 to its reward panel and the choice was taken (she ends only 1142, `rel:1517`; the flow's own read, the dialog's title text "
                   "is benilla's and only recorded); otherwise the turn-in was not played and cannot be judged"),
           E("emote 18 by 4521", "wire", after="r", within=2, mn=1,
             quote="TR2: at the 1142 reward Treshala cries (`td:150-161`, `HandleEmoteCommand(EMOTE_ONESHOT_CRY)` 18, `SharedDefines.h:588`): wire `emote 18 by 4521` within 2 s of the reward "
                   "(the mark r is an `until`'s, so its window starts 2 s earlier); D5: rows have no reward hook (R1)"),
           E("emote 18 by 4521", "wire", after="r", within=5, mn=1, mx=1,
             quote="TR2: exactly one cry in the 5 s after the reward (the hook returns false, so the core's reward runs once; with a rows end script on a C++ world the gate on 230121 "
                   "keeps it single, SHEET 1.8); D5"),
           E("td q=absent", "lua", after="tq", before="tqe", mn=1,
             quote="TR3: the core's reward still runs after the cry (`td:160`, `Player.cpp:15313-15321`; on rows no hook at all, D9): 1142 is gone from the quest log by 2.5 s after "
                   "the reward"),
           E("items=1", "lua", after="tq", before="tqe", mn=1,
             quote="TR3: and one choice, 6751 or 6752, is in the bags (a bag scan); equal on both (D9)"),
           E("Rewarded: Yes", "chat", after="ts", before="tse", mn=1,
             quote="TR3: and the server holds 1142 as rewarded (`.quest status` \"Rewarded: Yes\", `Commands.cpp:4276`); equal on both (D9)")]
    s_turn = Step("Turn in", "One turns 1142 in at Treshala: she cries, and the core's reward still runs (TR1-TR3)", acts, chk, timeout=75)

    steps = finish(setup, [s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("td-treshala", "Mortality-Wanes",
        "Teldrassil: One turns in Mortality Wanes at Treshala Fallowbrook: she cries, then the reward (W2, TR1-TR3, Q4)",
        steps, 70, SETUP_WHY, TRASH_WHY_TRESHALA, {}, [
            "Measures W2 (on Mist, DECISIONS 4: Treshala has no GetAI, so her class is the same on both worlds), TR1-TR3, Q4 (SHEET 5: Setup, Turn in; Treshala 46885, the quest "
            "1142). FALLBACKs: two hops (Mist for the world proof, then Treshala in Darnassus), god mode, `.quest add 1142` and `.additem 5825` (the chain from Heralath in "
            "Razorfen Kraul is base data, `.quest add` passes no giver), the reads (`.npc aiinfo`, `.quest status`). The turn-in is a player's: the click on Treshala, her "
            "dialog and the reward, GM off, the Setup's `.gm off` two seconds before it. The server's state of 1142 is read by `.quest status` (\"Quest ID: 1142 - [COMPLETE]\"); the "
            "client's objective line text (\"Treshala's Pendant: 1/1\") is unverified and not read. A core `emote 1 by 4521` beside the cry is expected, not a defect (SHEET 6.5). "
            "KNOWN FAILS: none declared. The rows update 20261111140000 (R1, SHEET 8.2: the end script of 1142 with her cry) is applied on every "
            "world, so every step is expected green on both modes."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Teldrassil/td_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Teldrassil/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the quest dialogs, the walk, the attack and the kills where the flow can be played; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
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
    L.append('module = "mod-zone-teldrassil"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "td"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Teldrassil"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-teldrassil/",')
    L.append("]")
    L.append('dungeon = "Teldrassil"')
    L.append("depends = [")
    extra = ["rows:20261117170000"] if c.cid in ("td-mist", "td-mist-lost") else []
    for d in ["core:modules/mod-zone-teldrassil/", "rows:20261111140000"] + extra + ["trt:crates/trt/"]:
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
    if c.quest:
        L.append("[setup]")
        L.append("quests_absent = [%d]" % c.quest)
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, quest, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash, self.quest = "n/a", quest
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
    quest = {"td-treshala": Q_MORT, "td-sethir": None}.get(cid, Q_MIST)  # Sethir's card has no quest
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, quest, timeout))


def main():
    card_mist()
    card_mist_lost()
    card_sethir()
    card_treshala()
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
