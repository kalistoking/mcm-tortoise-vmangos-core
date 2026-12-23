#!/usr/bin/env python
"""The Hillsbrad Foothills test cards: the generator of test-cases/Hillsbrad-Foothills/<subject>/<card>/card.toml (2 cards, ids `hb-*`).

Spec: test-cases/Hillsbrad-Foothills/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan). One file per
subject, played on a C++ world (mod-zone-hillsbrad-foothills loaded: i1 / i2 / w2) and on a rows world (the module not loaded: i3 / w1). Both
cards play Orko, the level 60 Orc Warrior (`[env] party = ["Orko"]`, Horde, alone). `python -I hb_cards.py` writes the cards; `--check` writes
nothing and exits 1 when a file differs. The helpers up to the line `# ==== Hillsbrad Foothills pieces` are those of
test-cases/Swamp-of-Sorrows/sw_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Hillsbrad-Foothills/hb_cards.py"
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







# ==== Hillsbrad Foothills pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "hb_floor.tsv"), "test-cases/Hillsbrad-Foothills/hb_cards.py", check=CHECK_ONLY)

LEAD = "Orko"
RUG = 20800  # the Dusty Rug 1728 (`gob:56`), in the Tarren Mill house
GRAVE = 17015  # Helcular's Grave 1767, in the Southshore graveyard
FARMER = "Captured Farmer"
HELCULAR = "Helcular's Remains"
RUG_HOP = FLOOR.go(0, 2.5, -941.5, 61.94, "the rug: 2.5 yd from it, inside the Tarren Mill house, clear of the farmers")
GRAVE_HOP = FLOOR.go(0, -735.5, -621.4, 18.62, "the grave: 3.2 yd east of it, Helcular rises 3.3 yd west of it")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-hillsbrad-foothills loaded: the two game-object AIs and their quest-reward "
    "hooks) and on a rows world (rows run: i3 / w1, the module not loaded). The world picks the mode; the card neither cleans nor switches it. W2: "
    "no in-game read tells a game object's script (`.gobject info` prints none), so the run's world names the mode and the Setup records the "
    "`.gobject info` reads. Lead faction: Orko, the level 60 Orc Warrior, Horde, alone, no bots, because both quests are Horde only (RequiredRaces "
    "434), the rug stands in Tarren Mill, the Forsaken town, and Helcular (faction 83) is friendly to the Horde and hostile to the Alliance: Orko "
    "is the default Horde lead. God mode keeps Orko alive. Quote keys: hb = modules/mod-zone-hillsbrad-foothills/src/hillsbrad_foothills.cpp, gob = "
    "sql/base/tw_world_gameobject.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, w0507b = "
    "sql/database_updates/world/20260507184157_world.sql, w0510 = sql/database_updates/world/20260510092659_world.sql, cev = "
    "sql/base/tw_world_creature_ai_events.sql:52, cas = sql/base/tw_world_creature_ai_scripts.sql:58, cmt = "
    "sql/base/tw_world_creature_movement_template.sql:46, bt = sql/base/tw_world_broadcast_text.sql:49; the lines are those of the SHEET. The quest "
    "is absent before the run (the harness's quests_absent). Setup is the shortest legal way to the subject: one hop, god mode, the quest by "
    "FALLBACK (the chains are base data, not the module's); the turn-in is a player's right-click on the game object and its quest dialog, GM off. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. `depends` names the rows of the two events (R1, SHEET 8.2), "
    "the dated update 20261111060000.")
TRASH_WHY = ("nothing hostile to a Horde level 60 stands within 40 yd of the hop spot (SHEET 1.2): the Tarren Mill Deathguards, the innkeeper and "
             "the Forsaken are friendly; the nearest Southshore guards (faction 11) stand 49.6 to 57.1 yd off the grave and wander 3-5 yd")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the place), god mode, the quest by FALLBACK and the premises"


def lua_hb(qtitle, texts):
    """The card's Lua helpers: the monster-say / yell record and the `.gps` parse, the quest log's state of the card's quest, the quest dialog's
    next panel, the yell read against a stamp, the farmers' wait and a pick of Helcular."""
    pat = "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v) for k, v in texts.items()) + " } "
    code = (
        pat + "trtSay = {} "
        "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
        "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM' }) do trtW:RegisterEvent(e) end "
        "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
        "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
        "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
        "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) and not trtSay[k] then trtSay[k] = GetTime() end end end end) end "
        "trtSay = {} return 'watch' end "
        # the quest log's state of the card's quest: open, complete (isComplete 1), failed (isComplete -1), absent
        "function trtq() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t, l, g, h, c, d = GetQuestLogTitle(i) "
        "if t == \"@Q@\" then if d == 1 then return 'hb q=complete' elseif d == -1 then return 'hb q=failed' end return 'hb q=open' end end "
        "return 'hb q=absent' end "
        # the turn-in at the game object: the next panel of the quest dialog, one per call; 'reward' is the last (the reward is taken)
        "function trtturnin() if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
        "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
        "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
        "if GossipFrame and GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
        # the yell of Helcular's spawn (602 / 603 / 604) in the record, against a stamp b: -1 to 3 s after it
        "function trtyell(b) for _, k in ipairs({ '602', '603', '604' }) do local t = trtSay[k] if t then local d = t - b "
        "if d >= -1 and d <= 3 then return 'hb yell=ok k' .. k .. ' dt=' .. string.format('%.1f', d) end "
        "return 'hb yell=off k' .. k .. ' dt=' .. string.format('%.1f', d) end end return 'hb yell=none' end "
        # the farmers' wait: the nearest Captured Farmer is selected (a frame late) and alive
        "function trtfarm() if UnitName('target') ~= '@F@' then TargetByName('@F@', true) return false end return not UnitIsDead('target') end "
        # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
        "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
        "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
        "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
        "return 'hb helpers'").replace("@Q@", qtitle).replace("@F@", FARMER)
    return code


def here(tag, x, y, z, near, why):
    """Orko's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "Orko's own place: the GM `.gps` reads the selection, Orko"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: Orko's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'hb %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'hb %s ok ' .. t end return 'hb %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("hb %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


GM_OFF = [say(".gm off", "Orko is a player again: the turn-in is a player's"), w(1),
          say(".gm visible on", "Orko is visible first: a unit sees Orko as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names Orko: a creature pick before it leaves the server selection on that unit (Player not found!)")


def click_obj(guid, c=None):
    """A click on a game object by its database guid."""
    return A({"click": {"object": guid}}, c)


def hold(var, secs, mk=None, every=0.5, mx_extra=45):
    """Hold the step until `secs` seconds after the stamp `var` (the clock of the turn-in), the mark `mk` set there."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk,
                 c="the clock of the turn-in, to %g s after it%s" % (secs, " (the windows hang on this mark)" if mk else ""))


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def grid(prefix, x, y, steps=3):
    """The wire's one-decimal `at x y ` text for every point within 0.1 * steps yd of (x, y), each after `prefix`: a tolerant place read."""
    out = []
    for i in range(-steps, steps + 1):
        for j in range(-steps, steps + 1):
            out.append("%sat %.1f %.1f " % (prefix, round(x, 1) + i * 0.1, round(y, 1) + j * 0.1))
    return out


def item_held(tag, item, what):
    """The bag count of the quest's item before the turn-in, kept as trtN0 for the read after the reward."""
    return lread(tag, "trtN0 = trtcount(%d) if trtN0 >= 1 then return 'hb item=held n' .. trtN0 end return 'hb item=none'" % item, what)


def item_taken(item, what):
    return lua("local n = trtcount(%d) if trtN0 and n < trtN0 then return 'hb item=taken n' .. n end return 'hb item=kept n' .. n" % item, what)


def reward_acts(var, mk, what):
    """The quest dialog by a click on the game object: each panel in turn; `var` is the clock of the reward and `mk` its mark."""
    return [until("local r = trtturnin() if r == 'reward' then %s = GetTime() end return r == 'reward'" % var, every=1, mx=15, mk=mk,
                  c="the player works the quest dialog of %s to the reward (the clock %s is the reward: the module's hook runs at it)" % (what, var))]


def step_marks(names):
    """The mark `finish` puts at the start of each step (the Setup is s0 and not in `names`)."""
    return {n: "s%d" % (i + 1) for i, n in enumerate(names)}


# ---- hb-dusty-rug -------------------------------------------------------------------------------------------------------------------------
RUG_AT = (2.5, -941.5, 61.94)
Q_RUG, QTITLE_RUG = 524, "Elixir of Agony"
KEG_XY = "0.4 -942.8"  # the keg 30031 at 0.437117 -942.794 (`gob`), as the wire prints it; the smoke is summoned at the same x y


def keg_shown():
    """The later steps' premise: the keg was sent to Orko in the TurnIn's span (DR1). The judge cuts the TurnIn's marks at its end, so it reads that step."""
    return E("go+ 1729 state ", "wire", after="t", before="te", mn=1, premise=True,
             quote="DR1 seen: the Tainted Keg was shown at the reward (the TurnIn's wire); otherwise this step cannot be judged")


def setup_rug():
    acts = [mark("s0"), say(".gm on"), w(1), lua(lua_hb(QTITLE_RUG, {}), "the card's Lua helpers: the quest log, the quest dialog, the farmers' wait"),
            lua("return trtwatch()", "the `.gps` parse is armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            mark("in"), say(RUG_HOP, "FALLBACK, setup: the one hop to the Dusty Rug inside the Tarren Mill house (no game_tele names the place), 2.5 yd from it"), w(8)]
    acts += here("sp", RUG_AT[0], RUG_AT[1], RUG_AT[2], 15, "the place read after the hop: Orko on the rug's level, within reach")
    acts += [until("return trtfarm()", every=2, mx=160, c="FALLBACK, setup: the farmers must be alive (a run within 5 min of an earlier one waits for their 300 s respawn, up to 320 s)"),
             w(0.5), mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: the build proof of `lab = false` (no test knob line), the selected farmer; not a verdict"), w(2.5), mark("aie"),
             mark("gi"), say(".gobject info 30031", "FALLBACK, a GM read: W2 recorded and the premise of DR1, the keg 30031 is not spawned"), w(2.5), mark("gie"),
             SELF, w(0.5),
             say(".quest add %d" % Q_RUG, "FALLBACK, setup: the quest by GM (the chain 517 -> 524 is base data; the source item 3520 is the required item, so it is complete at once)"), w(1.5)]
    acts += lread("qs", "return trtq()", "Q1: 524 is in the quest log, complete")
    acts += item_held("bg", 3520, "Q2's premise: the keg item 3520 is in the bags (the quest's source item, given by the add)")
    acts += [lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays; the click on the rug names the rug)"), w(0.5), mark("gf")] + list(GM_OFF) + [
        w(4), mark("su")]  # the next visibility pass takes the unspawned keg away from the player who is no GM any more (about 2 s after `.gm off`)
    chk = [here_check("sp", "same-level: the hop put Orko on the rug's level (|dz| < 3 yd) within 15 yd (2D) of the spot (`.go xyz`, SHEET 1.2); otherwise cannot judge"),
           E("seen 2284 hp 95/95", "wire", after="in", before="su", mn=3, premise=True, per_unit=True,
             quote="the three farmers 15891-15893 are alive at the hop (95 hp, `cre`, respawn 300 s, `w0510:3915`): the wire's first look at three distinct farmers; otherwise "
                   "the walk, the kneel and the deaths cannot be judged"),
           E("Not spawned.", "chat", after="gi", before="gie", mn=1, premise=True,
             quote="DR1, W2 recorded: `.gobject info 30031` says the Tainted Keg is not spawned before the turn-in (`gob`, spawntimesecs -6, `Commands.cpp:9771`); otherwise cannot judge"),
           E("go- 1729", "wire", after="gf", before="su", mn=1, premise=True,
             quote="the keg is taken from Orko after `.gm off` (DR1's premise: a GM is sent the unspawned keg, `GameObject.cpp:1278-1284`, so the client holds it from the hop; "
                   "a player is not, so the next visibility pass removes it and only the rug's event shows it again); otherwise cannot judge"),
           F("go+ 1729", "wire", after="gf", before="su", premise=True,
             quote="the keg is not sent again before the turn-in once Orko is no GM (DR1's premise: it is shown only by the rug's event); otherwise cannot judge"),
           F("go+ 1730", "wire", after="in", before="su", premise=True,
             quote="the smoke has not been sent to Orko since the hop (DR4's premise: no earlier event is still burning); otherwise cannot judge"),
           E("hb q=complete", "lua", after="qs", before="qse", mn=1, premise=True,
             quote="Q1: 524 is in the quest log and complete (isComplete 1) after the GM's add (`w0507:1497`, source item 3520 = required item); otherwise the turn-in cannot be played"),
           E("hb item=held", "lua", after="bg", before="bge", mn=1, premise=True,
             quote="Q2's premise: the keg item 3520 is in the bags before the turn-in (a bag scan); otherwise its taking cannot be judged"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, one hop to the Dusty Rug in the Tarren Mill house, the three farmers alive, the keg hidden (W2 recorded), quest 524 by GM and complete",
                acts, chk, control=True)


def card_rug():
    S = step_marks(["TurnIn", "Walk", "Kneel", "Smoke", "Fade"])
    setup = setup_rug()

    # TurnIn: the player's click and dialog; t is the reward. The step ends 1.5 s after it, the next step opens before the farmers move (t + 2 s).
    acts = [click_obj(RUG, "the player's click on the Dusty Rug: a quest ender object (the ender of 524, `w0507b:12162`), usable at 2.5 yd"), w(1)]
    acts += reward_acts("trtT", "t", "524 \"Elixir of Agony\"")
    acts += [hold("trtT", 1.0, every=0.1), mark("q"), lua("return trtq()", "Q2: 524 is gone from the quest log a second after the reward"),
             item_taken(3520, "Q2: the keg item 3520 is taken from the bags"), w(0.2), hold("trtT", 1.5, mk="te", every=0.1)]
    chk = [E("hb q=absent", "lua", after="q", before="te", mn=1,
             quote="Q2: the rug ends 524 (`w0507b:12162`): the reward is given and 524 is gone from the quest log a second after it (the premise of DR1-DR8)"),
           E("hb item=taken", "lua", after="q", before="te", mn=1,
             quote="Q2: the keg item 3520 (the quest's source item) is taken at the reward: the bag count a second after it is below the Setup's"),
           E("go+ 1729 state 1 at %s " % KEG_XY, "wire", after="t", before="te", mn=1, any_=["go+ 1729 state %s at %s " % (s, KEG_XY) for s in ("0", "2", "?")],
             quote="DR1: at the reward the hidden Tainted Keg 1729 (spawn 30031 at 0.437 -942.794) is shown for 120 s (`hb:139-150` `StartEvent`, `SetRespawnTime(120)` and "
                   "`Refresh`; `GameObject.cpp:822-829`): wire `go+ 1729 state <any> at 0.4 -942.8 ` in the 1.5 s after the reward; D1: on rows the same by the dated update 20261111060000 (R1)"),
           F("hp- 2284", "wire", after="t", before="te",
             quote="DR6: no farmer dies before the smoke (`hb:100-122`: they die at t + 8.5 s with it): none in the first 1.5 s after the reward")]
    s_turn = Step("TurnIn", "Orko right-clicks the Dusty Rug, completes 524 and takes the reward: the Tainted Keg appears (Q2, DR1)", acts, chk)

    # Walk: the three farmers walk to the keg, 2 s after the reward.
    acts = [hold("trtT", 5, mk="wk", every=0.1)]
    chk = [keg_shown(),
           E("move 2284 ", "wire", after=S["Walk"], before="wk", mn=3, per_unit=True,
             quote="DR2: 2 s after the reward every living farmer within 30 yd walks to the keg (`hb:81-99`, `MovePoint(1, the keg's contact point, MOVE_PATHFINDING)`, "
                   "`PointMovementGenerator.cpp:43-46`): wire `move 2284 ` lines of three distinct farmers from the step's start (1.5 s after the reward) to 5 s after it (their "
                   "stop within 2 yd of the keg is read by eyes in the Smoke step's shot); D1, D6: on rows the same by the dated update 20261111060000 (R1)"),
           F("hp- 2284", "wire", after=S["Walk"], before="wk",
             quote="DR6: the farmers walk, they do not die yet (`hb:100-122`: the deaths come with the smoke at t + 8.5 s)")]
    s_walk = Step("Walk", "The three Captured Farmers walk to the Tainted Keg (DR2)", acts, chk)

    # Kneel: one farmer kneels at the keg (6.5 s after the reward): a shot at t + 7.2; the step ends by t + 7.6, before the deaths at t + 8.5.
    acts = [pick(FARMER, every=0.5, mx=16), w(0.3), FACE,
            lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(0.3),
            hold("trtT", 7.2, every=0.1), A({"shot": "kn"}, "DR3: one farmer kneels at the keg (by eyes; the wire has no stand-state line)"),
            hold("trtT", 7.6, mk="k8", every=0.1)]
    chk = [keg_shown(),
           EYES("kn", "DR3: at 6.5 s after the reward the first farmer of the event kneels by the keg (`hb:100-105`, `UNIT_STAND_STATE_KNEEL`; any of the three, D5); the shot "
                      "at about 7.2 s shows one farmer kneeling at the keg and the others standing; read by eyes"),
           F("hp- 2284", "wire", after=S["Kneel"], before="k8",
             quote="DR6: the farmers die only with the smoke (`hb:107-122`), 8.5 s after the reward: none dies before the step's end (7.6 s, later only by the shot's own time); D1")]
    s_kneel = Step("Kneel", "One farmer kneels at the keg (DR3)", acts, chk)

    # Smoke: at t + 8.5 the smoke rises and every farmer of the event dies.
    acts = [hold("trtT", 11, mk="sm", every=0.1), A({"shot": "sk"}, "DR2 / DR4 / DR6: the smoke over the keg and three bodies at it (by eyes)"), w(0.3)]
    chk = [keg_shown(),
           E("go+ 1730 state 1 at %s " % KEG_XY, "wire", after=S["Smoke"], before="sm", mn=1, any_=["go+ 1730 state %s at %s " % (s, KEG_XY) for s in ("0", "2", "?")],
             quote="DR4: at 8.5 s after the reward the Tainted Keg Smoke 1730 rises 1 yd over the keg for 120 s (`hb:107-112`, `SummonGameObject` at the keg's x y, "
                   "`Object.cpp:2274`): wire `go+ 1730 state <any> at 0.4 -942.8 ` between the step's start (about 7.6 s after the reward) and 11 s after it; D1: on rows the same by the dated update 20261111060000 (R1)"),
           E("hp- 2284 0/95", "wire", after=S["Smoke"], before="sm", mn=3, per_unit=True,
             quote="DR6: at the same moment every farmer of the event falls dead, each by its own full-health `DealDamage` (`hb:113-122`): wire `hp- 2284 0/95` lines of three "
                   "distinct farmers in the same window; D1"),
           EYES("sk", "DR2 / DR4 / DR6: the smoke over the Tainted Keg and three dead Captured Farmers lying within about 2 yd of it (their walk's stop, DR2); read by eyes")]
    s_smoke = Step("Smoke", "The smoke rises over the keg and the three farmers fall dead (DR4, DR6)", acts, chk)

    # Fade: the keg is hidden at t + 120, the smoke is gone at t + 128.5; no second event.
    acts = [hold("trtT", 115, mk="f1"), hold("trtT", 123, mk="f3"), hold("trtT", 126, mk="f2"), hold("trtT", 135, mk="f4")]
    chk = [keg_shown(),
           E("go- 1729", "wire", after="f1", before="f2", mn=1,
             quote="DR7: 120 s after the reward the keg is hidden again (`SetRespawnTime(120)`, `hb:145-149`, `GameObject.cpp:480-521`): wire `go- 1729` from 115 to 126 s after it; D1"),
           E("go- 1730", "wire", after="f3", before="f4", mn=1,
             quote="DR8: the smoke is gone 120 s after it rose, 128.5 s after the reward (`hb:111`, `Object.cpp:2274`): wire `go- 1730` from 123 to 135 s after the reward; D1"),
           F("go+ 1729", "wire", after=S["Fade"], before="f4",
             quote="the keg is not sent again: no second event runs (the lock, `hb:141-142`; the farmers' respawn at about 308 s is not waited for, DR11)")]
    s_fade = Step("Fade", "Orko waits by the rug: the keg is hidden at 120 s and the smoke is gone at 128.5 s (DR7, DR8)", acts, chk, timeout=220)

    steps = finish(setup, [s_turn, s_walk, s_kneel, s_smoke, s_fade])
    assert [s.name for s in steps[1:]] == list(S)
    add("hb-dusty-rug", "Elixir-of-Agony",
        "Hillsbrad Foothills: Orko turns in Elixir of Agony at the Dusty Rug: the keg, the farmers' walk and deaths, the smoke (W2, Q2, DR1-DR4, DR6-DR8)",
        steps, 200, SETUP_WHY, TRASH_WHY, {},
        ["Measures W2, Q2, DR1, DR2, DR3, DR4, DR6, DR7, DR8 (SHEET 5: Setup, TurnIn, Walk, Kneel, Smoke, Fade -> TurnIn, Walk, Kneel, Smoke, Fade; the rug 20800, the keg "
         "30031, the farmers 15891-15893). FALLBACKs: the hop, god mode, the quest 524 by `.quest add` (the chain 517 -> 524 is base data), the reads (`.gobject info`, "
         "`.gps`, `.npc aiinfo`). The turn-in is a player's: the click on the rug and its quest dialog, GM off. Every window hangs on a mark set inside its own step from the "
         "clock of the reward (a window counted from another step's mark is cut at that step's end), so each step ends at the second the next one needs, the edges polled "
         "every 0.1 s: TurnIn 1.5 s after the reward, Walk at 5 s, Kneel at 7.6 s (the shot at 7.2 s), Smoke at 11 s (the shot), Fade at 135 s. Walk, Kneel, Smoke and "
         "Fade read the keg's `go+` of the TurnIn as their premise. No known fails: the rows worlds (i3, w1) carry the event as "
         "rows since the dated update 20261111060000 (R1, SHEET 8.2: quest_end_scripts 524 with the lock of 120 s, the steps at 3, 6 and 9 s; its GO review found every "
         "window of this card holds), so every step is expected green on both modes; a red on a rows world is a rows defect to name, and only its first rows run may add "
         "one to the list. RERUN: the farmers respawn 300 s after their deaths and the Setup "
         "waits for them (up to 320 s); run this card and hb-helcular one after the other, either order. Read by eyes only: the farmers' stopping places (within 2 yd of "
         "the keg, DR2), in the Smoke shot; the wire's `move` line carries no end point a text match can bound. DR5, DR9-DR12 are unplayable (SHEET 1.4)."],
        timeout=timeout_of(200 + 320))


# ---- hb-helcular ----------------------------------------------------------------------------------------------------------------------------
Q_HEL, QTITLE_HEL = 553, "Helcular's Revenge"
HEL_TXT = {"602": "I have risen!", "603": "Revenge shall be mine", "604": "Southshore shall pay"}
HEL_LUA = esc(HELCULAR)
GRAVE_AT = (-735.5, -621.4, 18.62)
HEL_AT = (-741.982, -621.186)  # Helcular's summon point (`hb:47`)


def pick_hel():
    """Helcular as a target: picked, read a frame later ('hb hel=present' or 'absent')."""
    return [lua("TargetByName('%s', true) return 'pick'" % HEL_LUA, "Orko selects Helcular by name"), w(0.5)]


def hel_read(tag, what):
    return lread(tag, "if UnitName('target') == '%s' then return 'hb hel=present' end return 'hb hel=absent'" % HEL_LUA, what, wait=1.0)


def setup_hel():
    acts = [mark("s0"), say(".gm on"), w(1), lua(lua_hb(QTITLE_HEL, HEL_TXT), "the card's Lua helpers: the monster-yell record, the quest log, the quest dialog"),
            lua("return trtwatch()", "the monster-yell record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            mark("in"), say(GRAVE_HOP, "FALLBACK, setup: the one hop to Helcular's Grave in the Southshore graveyard (no game_tele names the place), 3.2 yd from it"), w(8)]
    acts += here("sp", GRAVE_AT[0], GRAVE_AT[1], GRAVE_AT[2], 15, "the place read after the hop: Orko on the grave's level, within reach")
    acts += [mark("gi"), say(".gobject info %d" % GRAVE, "FALLBACK, a GM read: W2 recorded and the premise that the grave is there"), w(2.5), mark("gie"),
             SELF, w(0.5)]
    # A leftover Helcular of an aborted run is removed (FALLBACK), then read again.
    acts += [lua("TargetByName('%s', true) return 'pick'" % HEL_LUA, "FALLBACK, setup: a leftover Helcular (an aborted run) is picked by name"), w(0.5),
             lua("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') return 'hb left=deleted' end return 'hb left=none'" % HEL_LUA,
                 "FALLBACK, setup: a leftover Helcular is removed (`.npc delete`, an `UnSummon`, no database row)"), w(3),
             SELF, w(0.5)] + pick_hel()
    acts += lread("lf", "if UnitName('target') == '%s' then return 'hb left=yes' end return 'hb left=no'" % HEL_LUA, "the premise: no Helcular stands by the grave")
    acts += [SELF, w(0.5),
             say(".quest add %d" % Q_HEL, "FALLBACK, setup: the quest by GM (the chain 552 -> 553 and the rod charged at three flames 140-1000 yd apart are base data)"), w(1.5),
             say(".quest complete %d" % Q_HEL, "FALLBACK, setup: the rod and the three flame credits by GM"), w(1.5)]
    # `.quest complete` gives the server's COMPLETE but leaves the GO-cast counters at 0 (`FullQuestComplete` passes the negative entry to
    # `CastedCreatureOrGO`), so the client's isComplete, counted from the counters, stays nil: the premise is the server's state
    acts += [mark("qs"), say(".quest status %d" % Q_HEL, "FALLBACK, a GM read: 553 as the server holds it (Orko selected)"), w(2), mark("qse")]
    acts += item_held("bg", 3710, "Q5's premise: the rod 3710 is in the bags (the quest's source and required item, given by the add)")
    acts += [lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays; the click on the grave names the grave)"), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put Orko on the grave's level (|dz| < 3 yd) within 15 yd (2D) of the spot (`.go xyz`, SHEET 1.2); otherwise cannot judge"),
           E("Object is spawned.", "chat", after="gi", before="gie", mn=1, premise=True,
             quote="W2 recorded: `.gobject info 17015` answers for Helcular's Grave, spawned (`gob`, `Commands.cpp:9723`; it prints no AI or script, so the run's world names the mode); "
                   "otherwise the grave is not there and cannot be judged"),
           E("hb left=no", "lua", after="lf", before="lfe", mn=1, premise=True,
             quote="HG1's premise: no Helcular stands by the grave before the turn-in (a leftover of an aborted run is removed in the Setup; he is a summon only, no `creature` row of 2433); "
                   "otherwise cannot judge"),
           E("Quest ID: 553 - [COMPLETE]", "chat", after="qs", before="qse", mn=1, premise=True,
             quote="Q3, Q4: the server holds 553 complete after the GM's add and complete (`.quest status`, `Commands.cpp:4276`; `w0507:1524`, the rod 3710 and the credits; "
                   "the client's isComplete stays nil, because `.quest complete` leaves the flame counters at 0); otherwise the turn-in cannot be played"),
           E("hb item=held", "lua", after="bg", before="bge", mn=1, premise=True,
             quote="Q5's premise: the rod 3710 is in the bags before the turn-in (a bag scan); otherwise its taking cannot be judged"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, one hop to Helcular's Grave in the Southshore graveyard, no Helcular there (W2 recorded), quest 553 by GM and complete",
                acts, chk, control=True)


def card_hel():
    S = step_marks(["TurnIn", "Rise", "Again", "Cleanup"])
    setup = setup_hel()

    # TurnIn: the player's click and dialog; t is the reward. Helcular rises at t; the reads run to about 4 s after it.
    acts = [lua("return trtwatch()", "the monster-yell record is armed afresh for the turn-in"),
            click_obj(GRAVE, "the player's click on Helcular's Grave: a quest ender object (the ender of 553, `w0507b:12219`), usable at 3.2 yd"), w(1)]
    acts += reward_acts("trtT", "t", "553 \"Helcular's Revenge\"")
    acts += [hold("trtT", 1.0, every=0.1), mark("q"), lua("return trtq()", "Q5: 553 is gone from the quest log a second after the reward"),
             item_taken(3710, "Q5: the rod 3710 is taken from the bags"), w(0.2), hold("trtT", 1.5, mk="qe", every=0.1),
             hold("trtT", 3.0, every=0.1), mark("y"), lua("return trtyell(trtT)", "HR1: Helcular's yell (602, 603 or 604) in the monster-yell record, within 3 s of the reward"),
             w(1), mark("ye")]
    hg1 = grid("seen 2433 hp 4706/4706 ", HEL_AT[0], HEL_AT[1], steps=3)
    chk = [E("hb q=absent", "lua", after="q", before="qe", mn=1,
             quote="Q5: the grave ends 553 (`w0507b:12219`): the reward is given and 553 is gone from the quest log a second after it (the premise of HG1)"),
           E("hb item=taken", "lua", after="q", before="qe", mn=1,
             quote="Q5: the rod 3710 (the quest's source and required item) is taken at the reward: the bag count a second after it is below the Setup's"),
           E("seen 2433 hp 4706/4706 at ", "wire", after="t", before="ye", mn=1,
             quote="HG1: at the reward Helcular's Remains 2433 rises, alive and at full health (`hb:41-52`; 4706 hp, `w0510:4038`): a wire `seen 2433 hp 4706/4706` line in the "
                   "4 s from the reward; D2: on rows the same by the dated update 20261111060000 (R1)"),
           E(hg1[0], "wire", after="t", before="ye", mn=1, any_=hg1[1:],
             quote="HG1: he rises at -741.982 -621.186 18.3853, 3.3 yd west of the grave (`hb:47`): the `seen` line's place within 0.3 yd of -742.0 -621.2 (a tolerant read: his "
                   "first leg starts at the spawn); D2"),
           E("spell 3390 by 2433", "wire", after="t", before="ye", mn=1,
             quote="HR1: at his spawn he casts 3390 \"Helcular's Spawn\" (`cev` 243301, `cas`): wire `spell 3390 by 2433` in the 4 s from the reward; D2"),
           E("hb yell=ok", "lua", after="y", before="ye", mn=1,
             quote="HR1: at his spawn he yells one of 602 \"I have risen!\", 603 \"Revenge shall be mine at last!\" or 604 \"Southshore shall pay in blood!\" (`cev` 243301, `bt`): the "
                   "monster-yell record holds one within 3 s of the reward; D2"),
           F("gone 2433", "wire", after="t", before="ye",
             quote="HG3: he stays (no timer, `TEMPSUMMON_DEAD_DESPAWN`, `hb:47`): no `gone 2433` in the 4 s from the reward")]
    s_turn = Step("TurnIn", "Orko right-clicks Helcular's Grave, completes 553 and takes the reward: Helcular's Remains rises (Q5, HG1, HR1)", acts, chk)

    # Rise: he walks his path; the first leg (16 yd to point 1 at walk) ends about 7 s after the reward, so the window runs to 15 s.
    acts = pick_hel() + hel_read("h0", "the premise of the step: Helcular stands, as Orko sees him")
    acts += [lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays; no later action uses it)"), hold("trtT", 15, mk="r15")]
    chk = [E("hb hel=present", "lua", after="h0", before="h0e", mn=1, premise=True,
             quote="Helcular stands by the grave after the turn-in (HG1); otherwise the step cannot be judged"),
           E("move 2433 ", "wire", after=S["Rise"], before="r15", mn=1,
             quote="HR2: he walks his 17-point path, 2 s at points 2-17, round and round (`cmt`, `movement_type` 2, `Creature.cpp:568`): a wire `move 2433 ` line from the step's start "
                   "(about 4 s after the reward) to 15 s after it (the first leg, 16 yd to point 1 at -747.137 -605.765, ends about 7 s after the reward and the next starts there; "
                   "the lab records the gait and the legs' end points)"),
           F("gone 2433", "wire", after=S["Rise"], before="r15",
             quote="HG3: he stays (no timer, `TEMPSUMMON_DEAD_DESPAWN`, `hb:47`): he does not disappear while Orko stands by the grave")]
    s_rise = Step("Rise", "Helcular walks his path (HR2)", acts, chk)

    # Again: a second turn-in at t + 20 summons no second Helcular. With GM on, Helcular selected: the `.npc aiinfo` read (the build proof).
    acts = [hold("trtT", 20), say(".gm on"), w(1)] + pick_hel() + hel_read("h1", "the premise of the step: Helcular still stands")
    acts += [mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: the build proof of `lab = false` (no test knob line) and Helcular's AI, recorded; not a verdict"), w(2.5), mark("aie"),
             SELF, w(0.5),
             say(".quest remove %d" % Q_HEL, "FALLBACK: 553 again (the quest can be done again after `.quest remove`, `Commands.cpp:4151`)"), w(1.5),
             say(".quest add %d" % Q_HEL, "FALLBACK: 553 again"), w(1.5), say(".quest complete %d" % Q_HEL, "FALLBACK: the rod and the credits again"), w(1.5)]
    acts += [mark("qa"), say(".quest status %d" % Q_HEL, "FALLBACK, a GM read: 553 as the server holds it, for the second turn-in"), w(2), mark("qae")]
    acts += [lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays; the click on the grave names the grave)"), w(0.5)] + list(GM_OFF)
    acts += [click_obj(GRAVE, "the player's click on the grave again"), w(1)]
    acts += reward_acts("trtT2", "t2", "553 \"Helcular's Revenge\"")
    acts += [hold("trtT2", 1.0, every=0.1), mark("q2"), lua("return trtq()", "Q5: 553 is gone from the quest log a second after the second reward"), w(0.2),
             hold("trtT2", 1.5, mk="q2e", every=0.1), hold("trtT2", 10, mk="a10")]
    chk = [E("hb hel=present", "lua", after="h1", before="h1e", mn=1, premise=True,
             quote="the Helcular of the first turn-in still stands at the second; otherwise cannot judge"),
           E("Quest ID: 553 - [COMPLETE]", "chat", after="qa", before="qae", mn=1, premise=True,
             quote="the server holds 553 complete for the second turn-in (`.quest status`); otherwise cannot judge"),
           E("hb q=absent", "lua", after="q2", before="q2e", mn=1,
             quote="Q5: the grave ends 553 again: the reward is given and 553 is gone from the quest log"),
           F("seen 2433", "wire", after=S["Again"], before="a10",
             quote="HG2: while the Helcular it summoned exists, a second turn-in summons none (`hb:25-30`, `hb:45`): no new `seen 2433` from the step's start to 10 s after the second "
                   "reward (the first one is the TurnIn's); D2"),
           F("gone 2433", "wire", after=S["Again"], before="a10",
             quote="HG3: he stays, no timer (`hb:47`, `TemporarySummon.cpp:92-100`): no `gone 2433` from the step's start to 10 s after the second reward (Orko stays by the grave, "
                   "within 60 yd of his path); D2")]
    s_again = Step("Again", "Orko turns 553 in a second time: no second Helcular rises, and the first stays (Q5, HG2, HG3)", acts, chk, timeout=120)

    # Cleanup (not judged): Helcular is removed so a rerun starts clean, then read gone.
    acts = [say(".gm on"), w(1), SELF] + pick_hel()
    acts += [mark("cl"), lua("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') return 'hb clean=found' end return 'hb clean=none'" % HEL_LUA,
                              "FALLBACK, cleanup: Helcular is removed (`.npc delete`, an `UnSummon`, no database row), so the next run finds no leftover"), w(3), mark("cle"),
             SELF, w(0.5)] + pick_hel() + hel_read("cx", "the cleanup's read: no Helcular is left by the grave") + list(GM_OFF)
    chk = [E("hb hel=absent", "lua", after="cx", before="cxe", mn=1, premise=True,
             quote="cleanup: no Helcular is left by the grave for the next run (not a verdict; on either world)")]
    s_clean = Step("Cleanup", "Cleanup (not judged): Helcular is removed so a rerun starts clean", acts, chk)

    steps = finish(setup, [s_turn, s_rise, s_again, s_clean])
    assert [s.name for s in steps[1:]] == list(S)
    add("hb-helcular", "Helculars-Revenge",
        "Hillsbrad Foothills: Orko turns in Helcular's Revenge at the grave: Helcular rises, walks, and a second turn-in summons no second one (W2, Q5, HG1-HG3, HR1, HR2)",
        steps, 100, SETUP_WHY, TRASH_WHY, {},
        ["Measures W2, Q5, HG1, HG2, HG3, HR1, HR2 (SHEET 5: Setup, TurnIn, Rise, Again, Cleanup; the grave 17015, Helcular 2433). FALLBACKs: the hop, god mode, the quest 553 by "
         "`.quest add` and `.quest complete` (the chain 552 -> 553 and the rod's three flames are base data), the quest again at the second turn-in (`.quest remove`, `add`, "
         "`complete`), the reads (`.gobject info`, `.gps`, `.npc aiinfo` on Helcular in Again, GM on), and the removal of a leftover Helcular in the Setup and of this run's in "
         "the Cleanup (`.npc delete`). The turn-ins are a player's: the click on the grave and its quest dialog, GM off. Every window hangs on a mark set inside its own step "
         "from the clock of the reward (a window counted from another step's mark is cut at that step's end): TurnIn runs to about 4 s after the reward (the wire's `seen` "
         "and spell, the yell record), Rise to 15 s, Again to 10 s after the second reward (the second reward at about 30 s). No known fails: the "
         "rows worlds (i3, w1) summon Helcular as rows since the dated update 20261111060000 (R1, SHEET 8.2: quest_end_scripts 553, one living Helcular within 200 yd), "
         "so every step is expected green on both modes; a red on a rows world is a rows defect to name, and only its first rows run may add one to the list. Helcular is a summon "
         "with no timer: the Cleanup removes him so a rerun finds none; a run stopped before it leaves him, which the next Setup removes. Not covered: the end points of "
         "his legs (the first at -747.137 -605.765, HR2), which the `move` line's gait word and the unbounded end make a text match unfit for until the lab records them; "
         "HG4-HG6 and HR3-HR4 are unplayable (SHEET 1.5, 1.6)."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Hillsbrad-Foothills/hb_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Hillsbrad-Foothills/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: click / use the quest dialog where the flow can be played; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.gobject info`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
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
    L.append('family = "hb"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Hillsbrad Foothills"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-hillsbrad-foothills/",')
    L.append("]")
    L.append('dungeon = "Hillsbrad Foothills"')
    L.append("depends = [")
    extra = ["rows:20261117150000"] if c.cid == "hb-dusty-rug" else []
    for d in ["core:modules/mod-zone-hillsbrad-foothills/", "rows:20261111060000"] + extra + ["trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-hillsbrad-foothills"')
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
            if "shot" in d and "+" not in d["shot"]:
                line = "  %s, %s," % (tv({"mark": d["shot"]}), tv(d))
            else:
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, quest, trash, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash, self.quest = trash, quest
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, timeout=None):
    """`est` is the run's usual length (the duration class); `timeout` overrides the timeout when a Setup may wait longer (a rerun's respawn wait)."""
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, Q_RUG if cid == "hb-dusty-rug" else Q_HEL, "n/a", timeout))


def main():
    card_rug()
    card_hel()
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
