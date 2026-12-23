#!/usr/bin/env python
"""The Balor test card: the generator of test-cases/Balor/Explosives-Make-My-Heart-Go-Boom/ba-explosives/card.toml (1 card, id `ba-explosives`).

Spec: test-cases/Balor/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan, 5.1 the card spec). One card, played
on a C++ world (mod-zone-balor loaded: i1 / i2 / w2) and on a rows world (the module not loaded: i3 / w1). It plays One, the level 60 Human Paladin
(`[env] party = ["One"]`, Alliance, alone). `python -I ba_cards.py` writes the card; `--check` writes nothing and exits 1 when a file differs. The
helpers up to the line `# ==== Balor pieces` are those of test-cases/Hillsbrad-Foothills/hb_cards.py (which has those of Swamp-of-Sorrows/sw_cards.py);
the quest log and gossip reads are those of test-cases/Azshara/az_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Balor/ba_cards.py"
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






# ==== Balor pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "ba_floor.tsv"), "test-cases/Balor/ba_cards.py", check=CHECK_ONLY)

LEAD = "One"
QUEST = 41698
QTITLE = "Explosives Make My Heart Go BOOM!"
BARREL, CRATE, BOX = 5022619, 5022613, 5022612  # the guids of the Unremarkable Barrel 2020178, Crate 2020179 and Box 2020180 (`gob`)
LINE_FORGE, LINE_TOWER, LINE_WALL = ("Explosive placed at the forge", "Explosive placed at the watchtower", "Explosive placed at the outer wall")
BARREL_AT = (-9155.150, 3466.160, 70.727)
CRATE_AT = (-8892.390, 3298.420, 75.836)
BOX_AT = (-8821.170, 3037.790, 114.049)
BARREL_HOP = FLOOR.go(0, -9158.1, 3466.2, 70.6, "the barrel 3 yd west of it, at the forge, on open terrain (one floor in the column), the side away from the Ravager 2588477 (14.5 yd off, wandering 5 yd)")
CRATE_HOP = FLOOR.go(0, -8895.4, 3298.4, 75.8, "the crate 3 yd west of it, on its level by the watchtower")
BOX_HOP = FLOOR.go(0, -8821.2, 3040.8, 114.0, "the box 3 yd north of it, on the outer wall (z 114)")
_c = CRATE_HOP.split()
CRATE_CLEAR = {"x": float(_c[2]), "y": float(_c[3]), "z": float(_c[4]), "r": 10, "map": int(_c[5])}  # the Warlock on the tower is 8.1 yd off in 3D; the Raider 2588505 11.6 yd

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-balor loaded: one AllGameObjectScript that gives the three explosives "
    "objects their gossip and their quest credits) and on a rows world (rows run: i3 / w1, the module not loaded). The world picks the mode; the card "
    "neither cleans nor switches it. W2: no in-game read tells a game object's script (`.gobject info` prints none), so the run's world names the mode "
    "and the Setup records the `.gobject info` read. Lead faction: One, the level 60 Human Paladin, Alliance, alone, no bots, because quest 41698 is "
    "Alliance only (RequiredRaces 589), its giver Rufus Hammerstrike stands with the Stormwind outpost (faction 12) and the objects sit among the "
    "hostile Stormreaver orcs (faction 40): One is the default Alliance lead (Orko cannot take the quest). God mode keeps One alive. Quote keys: "
    "ba = modules/mod-zone-balor/src/balor.cpp, gob = "
    "sql/database_updates/world/20260603094447_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql; the lines are those of the SHEET. "
    "The quest is absent before the run (the harness's quests_absent). Setup is the shortest legal way to the subject: one hop, god mode, the quest by "
    "FALLBACK (the chain 41693 -> 41695 is base data, not the module's); each placement is a player's right-click on the object and a pick of its own "
    "gossip option, GM off, from 3 yd. Every window hangs on a mark set by the act (c for a click, p for a pick) and ends inside its step. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. `depends` holds the rows update 20261111110000 (SHEET 8.2's R1), "
    "applied on all five worlds.")
TRASH_WHY = ("the Stormreaver Ravager 2588508 (2.2 yd from the crate, 0.9 yd from its hop spot) and the Warlock 2588509 (3.6 yd, on the tower 4.8 yd "
             "up: 8.1 yd from the hop in 3D) stand by the crate (SHEET 1.2): the Watchtower step clears them by `.aoedamage` (clear_trash, GM off, radius 10 yd, "
             "a third pass proves it; the next hostile, the Raider 2588505, stands 11.6 yd off and does not wander). At the barrel the nearest hostile is the "
             "Ravager 2588477, 14.5 yd from the hop and wandering 5 yd; at the box the Crag Coyote 2588576, 13.5 yd and wandering 5 yd: both stay outside "
             "the 5 yd a level 29-35 unit aggroes a level 60 at, so nothing is cleared there")
SETUP_WHY = "the fixed cost of a run: one hop to the first subject (no game_tele names the place), god mode, the quest by FALLBACK and the premises"

# the card's Lua: the `.gps` reply parsed from the system chat (trtGX / trtGY / trtGZ), the quest log read (trtq: the objectives, trtqc: the complete
# flag) and the gossip reads (trtgo: the option texts, trtgt: a page text, trtgsel: select the option whose text holds a string), those of az_cards.py
LUA_BA = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') trtW:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtW:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end return 'watch' end "
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then "
    "local s = '' for j = 1, GetNumQuestLeaderBoards(i) do local x = GetQuestLogLeaderBoard(j, i) s = s .. tostring(x) .. ' ; ' end "
    "return 'quest ' .. t .. ' ; ' .. s end end return 'quest absent' end "
    "function trtqc(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, lv, tg, hd, co, cm = GetQuestLogTitle(i) "
    "if ti == t then return 'quest ' .. t .. ' complete=' .. ((cm == 1) and 'yes' or 'no') end end return 'quest ' .. t .. ' absent' end "
    "function trtqx(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then "
    "local f, w, o = '?', '?', '?' for j = 1, GetNumQuestLeaderBoards(i) do local x, k, d = GetQuestLogLeaderBoard(j, i) local s = d and 'done' or 'open' "
    "x = tostring(x) if string.find(x, 'forge', 1, true) then f = s elseif string.find(x, 'watchtower', 1, true) then w = s "
    "elseif string.find(x, 'outer wall', 1, true) then o = s end end return 'ba q forge=' .. f .. ' tower=' .. w .. ' wall=' .. o end end return 'ba q absent' end "
    "function trtgo() local t = { GetGossipOptions() } local s = '' for i = 1, table.getn(t), 2 do s = s .. '[' .. tostring(t[i]) .. ']' end return s end "
    "function trtgt(x) if string.find(tostring(GetGossipText()), x, 1, true) then return 'ok' end return 'no' end "
    "function trtgsel(x) local t = { GetGossipOptions() } for i = 1, table.getn(t), 2 do "
    "if string.find(tostring(t[i]), x, 1, true) then SelectGossipOption((i + 1) / 2) return 'sel+ ' .. x end end return 'sel- ' .. x end "
    "return 'helpers'")
GOSSIP_OPEN = "return GossipFrame and GossipFrame:IsVisible() and true or false"
GOSSIP_STATE = "if GossipFrame and GossipFrame:IsVisible() then return 'ba gossip=shown' end return 'ba gossip=none'"
GOSSIP_TEXT = "return 'ba fit=' .. trtgt('fitting place for Rufus') .. ' opts=' .. trtgo() .. ' end'"
# the quest log: first each objective's finished flag (GetQuestLogLeaderBoard's third return, the client's own count against the need), found by
# a word of its objective text; then the raw lines. The checks expect the flag and take the raw "<text>: n/1" line as an `any` alternative,
# because the line's text form is a lab point (SHEET 7.4) and the flag is not.
QLOG = "return trtqx('%s') .. ' | ' .. trtq('%s')" % (QTITLE, QTITLE)
QOPEN = "ba q forge=open tower=open wall=open"
TOKEN = {LINE_FORGE: "forge", LINE_TOWER: "tower", LINE_WALL: "wall"}
GM_OFF = [say(".gm off", "One is a player again: the placement is a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest add` / `.quest remove` / `.quest status` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays; the click names the object)")


def click_obj(guid, c=None):
    """A click on a game object by its database guid. The runner stops the run when the object is not streamed within 5 s or the client
    grays it as out of reach (benilla's 5.56 yd QUESTGIVER range), so every click is also the premise that its object stands within reach."""
    return A({"click": {"object": guid}}, c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def status_read(tag, what):
    """The server's own quest state (lesson of the Hillsbrad runs: the client's flag can lag or stay nil, the server's cannot): One selects
    himself, `.quest status 41698` answers "Quest ID: 41698 - [<state>]" (Commands.cpp:4269-4276, QuestDef.h:103-118)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % QUEST, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def obj(line, state, quote, after, before, premise=False, mn=1):
    """One objective's state in the quest log: its finished flag, or its raw line as an `any` alternative."""
    return E("%s=%s" % (TOKEN[line], state), "lua", any_=["%s: %s" % (line, "1/1" if state == "done" else "0/1")], after=after, before=before,
             mn=mn, premise=premise, quote=quote)


def here(tag, at, near, why):
    """One's own place after a hop: the GM `.gps` reads the selection, so One selects himself first. The distance is 3D to the object's own
    point, against `near` (inside the 5.56 yd use range of a QUESTGIVER object, `GameObject.h:543-552`)."""
    x, y, z = at
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'ba %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2 + dz ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'ba %s ok ' .. t end return 'ba %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, what):
    return E("ba %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="same-level: the hop put One on %s's level (|dz| < 3 yd) and within 5 yd of it in 3D, inside its 5.56 yd use range (`.go xyz`, "
                   "SHEET 1.2); otherwise cannot judge" % what)


def hop_here(tag, hop, at, what, obj_name):
    """One hop (GM on already), the wait, One's place read."""
    return [say(hop, "FALLBACK, %s" % what), w(8 if tag == "sp" else 3)] + here(tag, at, 5, "the place read after the hop: One within 5 yd of %s in 3D "
                                                                               "and on its level (|dz| < 3)" % obj_name)


def click_open(c, obj_guid, what):
    """The player's click on an object, the wait for its gossip to open (at most 2 s), then the read of the text and the options."""
    return [mark(c), click_obj(obj_guid, "the player's right-click on %s, from 3 yd" % what),
            until(GOSSIP_OPEN, every=0.5, mx=4, c="the gossip frame opens within 2 s of the click"),
            lua(GOSSIP_TEXT, "the gossip's text and its options as the client has them"), w(1), mark(c + "e")]


def ex2(c, who):
    return [E("ba fit=ok opts=[<Place the explosives.>] end", "lua", after=c, before=c + "e", mn=1,
              quote="EX2: a click on %s with its objective incomplete opens the gossip (`ba:120-137`, `ba:112-118`, `ba:79-110`): the text \"<This seems to be a fitting place for "
                    "Rufus' explosives.>\" and exactly one option \"<Place the explosives.>\" within 2 s of the click; D1: on rows the same once the rows package of SHEET 8.2 is in" % who)]


def pick_acts(p, mine, extra=None):
    """The pick of the option (a mark set by the act), a poll of up to 3 s for the frame closed and the object's own objective done, then the
    gossip frame state and the quest log."""
    acts = [mark(p), lua("return trtgsel('Place the explosives')", "the player picks the option \"<Place the explosives.>\""),
            until("return (not (GossipFrame and GossipFrame:IsVisible())) and string.find(trtqx('%s'), '%s=done', 1, true) ~= nil" % (QTITLE, TOKEN[mine]),
                  every=0.25, mx=12, c="up to 3 s for the frame to close and the objective to count (a server tick and the update's way to the client)"),
            lua(GOSSIP_STATE, "EX4: the gossip frame after the pick"), w(0.5), lua(QLOG, "EX4 / EX6: the quest log's objectives after the pick"), w(0.5)]
    if extra:
        acts += extra
    return acts + [w(0.5), mark(p + "e")]


def pick_checks(p, mine, others, who):
    out = [E("sel+ Place the explosives", "lua", after=p, before=p + "e", mn=1,
             quote="EX4: the player's pick found the option and was sent (otherwise the frame's closing below would say nothing)"),
           E("ba gossip=none", "lua", after=p, before=p + "e", mn=1,
             quote="EX4: the pick closes the gossip (`ba:162-176`, `CLOSE_GOSSIP_MENU`): no gossip frame by 3 s after the pick; D2"),
           obj(mine, "done", "EX4: the pick credits the object's own objective (`ba:162-176`, `KilledMonsterCredit`, `Player.cpp:16122-16192`): the quest log's "
                             "\"%s\" is finished by 3 s after the pick (its flag, or the line \"%s: 1/1\"); D2: on rows the same once the rows package is in" % (mine, mine),
               after=p, before=p + "e")]
    for o, st in others:
        out.append(obj(o, st, "EX6: %s credits only its own objective (`ba:31-44`, `ba:59-77`): the log's \"%s\" keeps its state (%s) after the pick; D2"
                       % (who, o, "finished" if st == "done" else "open"), after=p, before=p + "e"))
    return out


def setup_ba():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_BA, "the card's Lua helpers: the `.gps` parse, the quest log, the gossip reads"),
            lua("return trtwatch()", "the `.gps` parse is armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            mark("in")]
    acts += hop_here("sp", BARREL_HOP, BARREL_AT, "setup: the one hop to the Unremarkable Barrel 5022619 at the forge (no game_tele names the place), 3 yd from it",
                     "the barrel")
    acts += [mark("gi"), say(".gobject info %d" % BARREL, "FALLBACK, a GM read: W2 recorded (it prints no AI or script, so the run's world names the mode) and the premise that the barrel is there"),
             w(2.5), mark("gie")]
    acts += [pick("Stormreaver Ravager", mx=6)]
    acts += [w(0.5), mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: the build proof of `lab = false` on the Ravager picked by name (no knob boss stands in "
                                                     "Balor, so only a test knob line could fail it); not a verdict"), w(2.5), mark("aie"),
             SELF, w(0.5),
             say(".quest remove %d" % QUEST, "FALLBACK, setup: a leftover of an aborted run (the quest is absent otherwise, and the command then only says so)"), w(1.5),
             NO_TARGET, w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "the barrel"),
           E("Object is spawned.", "chat", after="gi", before="gie", mn=1, premise=True,
             quote="W2 recorded, EX1: `.gobject info 5022619` answers for the Unremarkable Barrel, spawned (`gob:3277`, Commands.cpp:9765-9766; it prints no AI "
                   "or script, so the run's world names the mode); otherwise the barrel is not there and cannot be judged"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, one hop to the Unremarkable Barrel at the forge, the barrel spawned (W2 recorded, EX1)", acts, chk, control=True)


def card_ba():
    setup = setup_ba()

    # No quest: a click without the quest shows nothing (EX3). Its own judged step: a control step's failure is never red.
    acts = lread("q0", QLOG, "the premise: 41698 is not in the quest log")
    acts += [mark("c0"), click_obj(BARREL, "EX3: the player's right-click on the barrel without the quest, from 3 yd"), w(2),
             lua(GOSSIP_STATE, "EX3: the gossip frame 2 s after the click"), w(1), mark("c0e")]
    chk = [E("ba q absent", "lua", after="q0", before="q0e", mn=1, premise=True, quote="41698 is not in the quest log before the click; otherwise EX3 cannot be judged"),
           E("ba gossip=none", "lua", after="c0", before="c0e", mn=1,
             quote="EX3: a click on the barrel without the quest shows nothing (`ba:131-132`, `return true` with nothing sent; on rows the core sends nothing without an option "
                   "or a quest, `Player.cpp:14236-14280`): no gossip frame 2 s after the click")]
    s_noq = Step("No quest", "One right-clicks the Unremarkable Barrel without the quest: nothing opens (EX3)", acts, chk)

    # Forge: the quest by FALLBACK, then the barrel's gossip, the pick, the first objective.
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest add %d" % QUEST, "FALLBACK, setup of the step: the quest by GM (Q1: the chain 41693 -> 41695 and the branch are base data, not the module's)"), w(1),
            until("return trtqx('%s') == '%s'" % (QTITLE, QOPEN), every=0.5, mx=10, c="up to 5 s for the quest and its three objectives to reach the log")]
    acts += lread("qs", QLOG, "Q2: 41698 is in the quest log with its three objectives open")
    acts += status_read("qv", "the quest as the server holds it after the add (INCOMPLETE)")
    acts += list(GM_OFF)
    acts += click_open("c1", BARREL, "the Unremarkable Barrel") + pick_acts("p1", LINE_FORGE)
    chk = [obj(LINE_FORGE, "open", "Q2: after the GM's add the quest log shows \"%s\" open (`w0507:453`, credit 60075); otherwise cannot judge" % LINE_FORGE,
               "qs", "qse", premise=True),
           obj(LINE_TOWER, "open", "Q2: \"%s\" open (credit 60076); otherwise cannot judge" % LINE_TOWER, "qs", "qse", premise=True),
           obj(LINE_WALL, "open", "Q2: \"%s\" open (credit 60077); otherwise cannot judge" % LINE_WALL, "qs", "qse", premise=True),
           E("Quest ID: %d - [INCOMPLETE]" % QUEST, "chat", after="qv", before="qve", mn=1, premise=True,
             quote="Q2: the server holds 41698 as INCOMPLETE after the add (`.quest status`), the state the module's `ba:65` asks; otherwise cannot judge")]
    chk += ex2("c1", "the barrel") + pick_checks("p1", LINE_FORGE, [(LINE_TOWER, "open"), (LINE_WALL, "open")], "the barrel")
    s_forge = Step("Forge", "The quest by GM; One right-clicks the Unremarkable Barrel at the forge and places the explosives: the first objective is credited (Q2, EX2, EX4, EX6)",
                   acts, chk)

    # Again: a second click on the barrel with its objective done.
    acts = lread("a0", QLOG, "the premise of the step: the forge is done and the other two are not")
    acts += [mark("c2"), click_obj(BARREL, "EX5: the player's right-click on the barrel again, its objective done"), w(1.5),
             lua(QLOG, "EX5: the quest log 1.5 s after the click"), w(0.5),
             lua(GOSSIP_STATE, "EX5, recorded not judged: whether a gossip frame opened (C++ none; rows the gossip of the rows package, D3)"), w(0.5),
             lua("if GossipFrame and GossipFrame:IsVisible() then CloseGossip() return 'ba closed' end return 'ba none to close'", "the gossip, if one opened, is closed without a pick"), w(0.5),
             lua(QLOG, "EX5: the quest log 3 s after the click"), w(1), mark("c2e")]
    chk = [obj(LINE_FORGE, "done", "the forge objective is done before the second click (the Forge step's pick); otherwise EX5 cannot be judged", "a0", "a0e", premise=True),
           obj(LINE_TOWER, "open", "the watchtower objective is still open before the second click; otherwise EX5 cannot be judged", "a0", "a0e", premise=True),
           obj(LINE_FORGE, "done", "EX5: a click on the barrel after its own credit, the quest still incomplete, credits nothing (`ba:59-77`, the count is at its required count): "
                                   "the forge objective stays finished in both reads from the click to 3 s after it; D3: on rows the gossip may open again and its pick "
                                   "credits nothing (accepted), only the unchanged counts are judged", "c2", "c2e", mn=2),
           obj(LINE_TOWER, "open", "EX5: the watchtower objective stays open for 3 s after the click (the barrel credits no other objective)", "c2", "c2e", mn=2),
           obj(LINE_WALL, "open", "EX5: the outer wall objective stays open for 3 s after the click", "c2", "c2e", mn=2)]
    s_again = Step("Again", "One right-clicks the barrel a second time: nothing is credited (EX5)", acts, chk)

    # Watchtower: the crate.
    acts = [say(".gm on"), w(1), A({"clear_trash": CRATE_CLEAR}, "the crate's Ravager 2588508 and Warlock 2588509: the hop and the clear in one action, GM off "
                                                                 "(`.aoedamage` hits only what a non-GM may attack), GM on again after it"),
            w(3)]
    acts += here("tw", CRATE_AT, 5, "the place read after the hop: One within 5 yd of the crate in 3D and on its level (|dz| < 3)")
    acts += [NO_TARGET, w(0.5)] + list(GM_OFF)
    acts += click_open("c3", CRATE, "the Unremarkable Crate") + pick_acts("p3", LINE_TOWER)
    chk = [here_check("tw", "the crate"),
           obj(LINE_TOWER, "open", "the watchtower objective is open before the click (the Forge step's read after its pick); otherwise cannot judge",
               "p1", "p1e", premise=True)]
    chk += ex2("c3", "the crate") + pick_checks("p3", LINE_TOWER, [(LINE_FORGE, "done"), (LINE_WALL, "open")], "the crate")
    s_tower = Step("Watchtower", "One clears the crate's two guards, right-clicks the Unremarkable Crate by the watchtower and places the explosives (EX2, EX4, EX6)", acts, chk)

    # Outer wall: the box, the third objective, the quest complete.
    acts = [say(".gm on"), w(1)] + hop_here("ow", BOX_HOP, BOX_AT, "the one hop to the Unremarkable Box 5022612 on the outer wall (z 114), 3 yd from it", "the box")
    acts += [NO_TARGET, w(0.5)] + list(GM_OFF)
    acts += click_open("c4", BOX, "the Unremarkable Box")
    acts += pick_acts("p4", LINE_WALL, [lua("return trtqc('%s')" % QTITLE, "EX7, recorded: the client's complete flag after the third pick"), w(0.5)]
                      + status_read("qd", "EX7: the quest as the server holds it after the third pick (COMPLETE)"))
    chk = [here_check("ow", "the box"),
           obj(LINE_WALL, "open", "the outer wall objective is open before the click (the Watchtower step's read after its pick); otherwise cannot judge",
               "p3", "p3e", premise=True)]
    chk += ex2("c4", "the box") + pick_checks("p4", LINE_WALL, [(LINE_FORGE, "done"), (LINE_TOWER, "done")], "the box")
    chk.append(E("Quest ID: %d - [COMPLETE]" % QUEST, "chat", after="qd", before="qde", mn=1,
                 quote="EX7: the third placement completes 41698 (`KilledMonsterCredit` -> `CompleteQuest`, `Player.cpp:16122-16192`): the server holds it as "
                       "COMPLETE after the third pick (`.quest status`; the client's complete flag is recorded beside it, not judged); D2: on rows the quest "
                       "cannot be completed until the rows package is in"))
    s_wall = Step("Outer wall", "One right-clicks the Unremarkable Box on the outer wall and places the explosives: the third objective is credited and the quest is complete (EX2, EX4, EX6, EX7)", acts, chk)

    # Done: a click once the quest is complete.
    acts = [mark("c5"), click_obj(BOX, "EX8: the player's right-click on the box with the quest complete"), w(2),
            lua(GOSSIP_STATE, "EX8: the gossip frame 2 s after the click"), w(1), mark("c5e")]
    chk = [E("Quest ID: %d - [COMPLETE]" % QUEST, "chat", after="qd", before="qde", mn=1, premise=True,
             quote="the server holds 41698 as COMPLETE before the click (the Outer wall step's `.quest status`); otherwise EX8 cannot be judged"),
           E("ba gossip=none", "lua", after="c5", before="c5e", mn=1,
             quote="EX8: a click after the quest is complete shows nothing (`ba:65`, status COMPLETE is not INCOMPLETE; on rows the incomplete-quest conditions of the rows package fail and "
                   "nothing is sent): no gossip frame 2 s after the click")]
    s_done = Step("Done", "One right-clicks the box once more with the quest complete: nothing opens (EX8)", acts, chk)

    # Cleanup (not judged): the quest goes, so the next run starts from none.
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest remove %d" % QUEST, "FALLBACK, cleanup: the quest goes, so the next run starts from no quest"), w(1.5)]
    acts += lread("cq", QLOG, "the cleanup's read: the quest is gone") + list(GM_OFF)
    chk = [E("ba q absent", "lua", after="cq", before="cqe", mn=1, premise=True,
             quote="cleanup: the quest is gone for the next run (not a verdict)")]
    s_clean = Step("Cleanup", "Cleanup (not judged): the quest is removed so a rerun starts from none", acts, chk)

    steps = finish(setup, [s_noq, s_forge, s_again, s_tower, s_wall, s_done, s_clean])
    assert [s.name for s in steps[1:7]] == ["No quest", "Forge", "Again", "Watchtower", "Outer wall", "Done"]
    add("ba-explosives", "Explosives-Make-My-Heart-Go-Boom",
        "Balor: One places Rufus' explosives at the barrel, the crate and the box: the gossip, the credits, the quest complete (W2, EX1-EX8, Q2)",
        steps, 150, SETUP_WHY, TRASH_WHY, {},
        ["Measures W2, EX1-EX8, Q2 (SHEET 5: Setup, No quest, Forge, Again, Watchtower, Outer wall, Done; the objects 5022619, 5022613, 5022612, the quest 41698). "
         "FALLBACKs: the hops, god mode, the quest by `.quest add` (and its removal in the Setup and the Cleanup), the reads (`.gobject info`, `.gps`, `.npc aiinfo`, "
         "`.quest status`), and the crate's clear (`clear_trash`: it plays GM off, because `.aoedamage` hits only what a non-GM may attack). The placements are a "
         "player's: the right-click on the object and the pick of \"<Place the explosives.>\", GM off. Every window hangs on a mark set by the act (c for a click, "
         "p for a pick) and ends inside its step. EX1 is carried by the `.gobject info` premise and by every click: the runner stops the run when an object is not "
         "streamed or is out of the client's reach, so a click that runs reached its object. EX3 is its own judged step, No quest: in the control Setup a failure "
         "would only turn the run into nelze posoudit. The objectives are read by their finished flags (the raw \"<text>: n/1\" line is an `any` alternative, its "
         "text form being a lab point), the quest complete by the server (`.quest status`; the client's flag is recorded). DECISIONS taken: lead One, the quest "
         "by FALLBACK, D3 accepted (only the unchanged counts of a second click are judged; whether a gossip frame opened is recorded and closed without a pick), "
         "no turn-in at Rufus (the card stops at the quest complete). KNOWN FAILS: none declared. The rows update 20261111110000 (R1, SHEET 8.2: "
         "the three gossip menus behind the objects' data3 and their credit scripts) is applied on every world, so every step is expected green on both modes; "
         "Again and Done keep their premises (the forge objective done, the quest complete). Not covered: the E and U rows (SHEET 3): the chain, the turn-in, the module's unload, "
         "a pick from too far, a raid, a non-player user, a second spawn, GM mode, the client's text cache."],
        timeout=timeout_of(150))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Balor/ba_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Balor/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: right-click the object and pick its gossip option where the flow can be played; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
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
    L.append('family = "ba"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Balor"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-balor/",')
    L.append("]")
    L.append('dungeon = "Balor"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-balor/", "rows:20261111110000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-balor"')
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
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, QUEST, "clear", timeout))


def main():
    card_ba()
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
