#!/usr/bin/env python
"""The Northwind test cards: the generator of test-cases/Northwind/Darker-than-Iron/nw-keg/card.toml and
test-cases/Northwind/Jousting-Show/nw-joust/card.toml (2 cards).

Spec: test-cases/Northwind/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan, 5.1 the card specs).
Each card is one card for both modes: played on a C++ world (mod-zone-northwind loaded: i1 / i2 / w2) and on a rows world (the module
not loaded: i3 / w1). Both play One, the level 60 Human Paladin (`[env] party = ["One"]`, Alliance, alone). `python -I nw_cards.py` writes the
cards; `--check` writes nothing and exits 1 when a file differs. The helpers up to the line `# ==== Northwind pieces` are those of
test-cases/Westfall/wf_cards.py; the quest log and gossip reads are those of test-cases/Azshara/az_cards.py, the object click and
the place read those of test-cases/Balor/ba_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Northwind/nw_cards.py"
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
    if mn == 0 and mx is None:
        mx = 99  # a recorded-only clause: `min = 0` needs a `max`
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


# ==== Northwind pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "nw_floor.tsv"), "test-cases/Northwind/nw_cards.py", check=CHECK_ONLY)

LEAD = "One"
QUEST = 41677
QTITLE = "Darker than Iron"
KEG_E = 2020173
FLAME_E = 2000838
HELPER_E = 8662
KEG_A, KEG_B, KEG_C = 5025734, 5025733, 5025732
KEG_A_AT = (-7011.81, -540.19, 172.145)  # SHEET 1.2: keg A, the Golem 2585899 at 15.5 yd
KEG_B_AT = (-7019.71, -566.83, 176.508)  # keg B, 27.8 yd south of A, the Demolisher 2585875 at 21.6 yd
KEG_C_AT = (-7016.42, -567.53, 184.431)  # keg C, 3.4 yd from B on the ledge above it
# the hops: 3 yd off each keg on its own level (the floor of the column, `nw_floor.tsv`)
HOP_A = FLOOR.go(0, -7008.8, -540.2, 172.1, "3 yd east of keg A 5025734 (single floor)")
HOP_B = FLOOR.go(0, -7022.7, -566.8, 176.5, "3 yd west of keg B 5025733 (the ledge floors above it are 194.3)")
HOP_C = FLOOR.go(0, -7016.4, -570.5, 184.4, "3 yd south of keg C 5025732 on the ledge above B")
HOP_W = FLOOR.go(0, -7058.0, -510.0, 158.3, "the wait spot W: 55 yd north-west of keg A, 44 yd from the nearest faction-54 spawn")
HOP_WATCH = FLOOR.go(0, -7553.0, 1033.0, 49.0, "the watch spot: open ground west of the lane, 13 yd from it, 24.2 yd from the speaking spectator, every mover's start within 58.2 yd")
W_AT = (-7058.0, -510.0, 158.3)
WATCH_AT = (-7553.0, 1033.0, 49.0)
# The watch spot's two bounds (2D unless named): the wire writes a ground `move` only for a mover within 60 yd of One at its current spot,
# and every jouster's move starts within 58.2 yd of WATCH_AT (the defeated's spawn (-7519.59, 985.34) is the farthest; the old spot
# (-7552, 1040) had it at 63.5 yd, so J7's second point was never written); the spectator 2589385 (-7565.03, 1053.99, 50.53) stands
# 24.2 yd off in 3D, inside the say's range (ListenRange.Say: 25 in the code, 40 in mangosd.conf.dist).
S_TEST = 120  # the scaled interval of the show, seconds (final 5400)
S_FINAL = 5400
JOUSTERS = [62691, 62692, 62693, 62694, 62695, 62696, 62702, 62703, 62704, 62705]

# the card's Lua: the `.gps` reply parsed from the system chat (trtGX / trtGY / trtGZ), the deaths of the combat log (trtDK, "X dies." lines), the duke's
# yells (trtYN), the quest log (trtkn: the count of "Gunpowder kegs exploded: N/15" as a number, with the raw line behind it) and the gossip reads
# (trtgo: the option texts, trtgt: a page text, trtgsel: select the option whose text holds a string), those of az_cards.py / ba_cards.py
LUA_NW = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_MONSTER_YELL' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then "
    "if string.find(tostring(arg1), ' dies', 1, true) then trtDK = (trtDK or 0) + 1 end "
    "elseif string.find(tostring(arg2), 'Duke Sherwood', 1, true) then trtYN = (trtYN or 0) + 1 end end) end "
    "trtDK = 0 trtYN = 0 return 'watch' end "
    "function trtkn() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == '" + QTITLE + "' then "
    "local s = '' local n = '?' for j = 1, GetNumQuestLeaderBoards(i) do local x = GetQuestLogLeaderBoard(j, i) s = s .. tostring(x) .. ' ; ' "
    "local _, _, c = string.find(tostring(x), '(%d+)/15') if c then n = c end end return 'nw kegs=' .. n .. ' ; ' .. s end end "
    "return 'nw kegs=absent' end "
    "function trtgo() local t = { GetGossipOptions() } local s = '' for i = 1, table.getn(t), 2 do s = s .. '[' .. tostring(t[i]) .. ']' end return s end "
    "function trtgt(x) if string.find(tostring(GetGossipText()), x, 1, true) then return 'ok' end return 'no' end "
    "function trtgsel(x) local t = { GetGossipOptions() } for i = 1, table.getn(t), 2 do "
    "if string.find(tostring(t[i]), x, 1, true) then SelectGossipOption((i + 1) / 2) return 'sel+ ' .. x end end return 'sel- ' .. x end "
    "return 'nw helpers'")
GOSSIP_OPEN = "return GossipFrame and GossipFrame:IsVisible() and true or false"
GOSSIP_STATE = "if GossipFrame and GossipFrame:IsVisible() then return 'nw gossip=shown' end return 'nw gossip=none'"
GOSSIP_TEXT = "return 'nw spark=' .. trtgt('single spark could obliterate') .. ' opts=' .. trtgo() .. ' end'"
KEGS = "return trtkn()"

GM_OFF = [say(".gm off", "One is a player again: the clicks, the picks and every spawn / despawn read are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest add` / `.quest remove` / `.quest complete` / `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays; the click names the object)")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-northwind loaded: the keg's gossip, pick, credit, flame and helper's explosion and "
    "the keg's return, the duke's jousting show) and on a rows world (rows run: i3 / w1, the module not loaded: the rows update 20261115030000, SHEET 8.2 R1, "
    "in `depends` and applied on every lab world, makes the keg a QUESTGIVER with the rows' gossip, use script and credit, and gives the duke EventAI rows for "
    "the show; its delta 20261115120000, also in `depends`, puts them on the core's new script options: the gossip closed after the pick's gate, the keg and the "
    "flame active, the helper at speed 2, the kill by `Unit::Kill`, the evade event at every evade, the summons counted; so no step carries `expect_fail`; the \"before R1\" notes in the quotes describe a rows world before that update). The world picks the mode; the card neither cleans nor switches it. Lead faction: "
    "One (Alliance): quest 41677 is Alliance only (races 589) and its giver is the Stormwind garrison of Northwind; the show favours no faction, but it plays in "
    "an Alliance town whose guards attack a Horde watcher, so One leads both cards (DECISIONS 4). God mode keeps One alive (the lead keeps `.god on` for the "
    "whole card). Quote keys: nw = modules/mod-zone-northwind/src/northwind.cpp, ldr = its loader, w0510 = sql/database_updates/world/20260510092659_world.sql, "
    "w0605 / w0709 / w0906 = the 2026-06-05 / 07-09 / 09-06 world updates, st = the spell tables; the rows of SHEET 1 (W, J, KG, Q) are cited in the quotes. "
    "Setup is the shortest legal way to the subject: god mode, one hop, the premises; the clicks, the picks and the show are a player's, GM off. A quest's "
    "server state is read by `.quest status` (never `.quest complete` as a premise: it leaves spell-cast counters at 0). Texts as benilla shows them "
    "(the gossip's text and option, the quest log's line, the show's yells and says) are unverified until a first run, so the checks match a plain word of each. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not and the client drops it at the next visibility "
    "pass, `GameObject.cpp:1278-1284`), so no `.gm on` falls inside a `go-` / `gone` / `go+` window. Every window hangs on a mark set inside its own step and "
    "ends inside it; a chat forbid has a `.gps` reply inside its window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. "
    "`depends` holds the module, the rows update 20261115030000 (R1) and the runner.")

SETUP_WHY_KEG = "the fixed cost of a run: one hop to keg A (no game_tele names the quarry), god mode, the premises, the clear of the Dark Iron around it"
SETUP_WHY_JOUST = "the fixed cost of a run: one hop to the watch spot (no game_tele names the tilting ground), god mode; the duke's evade that starts the clock opens the Wait step, inside the lab line's window"
TRASH_WHY_KEG = ("the Dark Iron of faction 54 (levels 32-33) around kegs A and B pull a level 60 from about 23 yd (SHEET 1.2): at A the Golem 2585899 stands 15.5 yd off, "
                 "the Supervisor 2585873 25.7, the Slave Driver 2585874 30.2, the Firecaller 2585868 30.5; at B the Demolisher 2585875 21.6 yd. The card clears them by a "
                 "named FALLBACK `.aoedamage` (GM off, because the command hits only what a non-GM may attack; 100000 damage at 35 yd at A and at 25 yd at B, again at A "
                 "after the respawn) and records each count; the wait spot W stands 44 yd from the nearest faction-54 spawn, outside the 23 yd")
TRASH_WHY_JOUST = ("every unit within 45 yd of the watch spot is faction 12 (the duke 62162, Sir Amberwood 62164, the spectators 62451 / 62452 / 62685-62690 and the Northwind Guards 62166), friendly "
                   "to One (SHEET 1.2): no trash")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click_obj(guid, c=None):
    """A click on a game object by its database guid. The runner stops the run when the object is not streamed within 5 s or the client
    grays it as out of reach (benilla's 5.56 yd QUESTGIVER range), so every click is also the premise that its object stands within reach."""
    return A({"click": {"object": guid}}, c)


def use_obj(guid, c=None):
    """The GM verb `use`: CMSG_GAMEOBJ_USE for the object with this database guid, with no cursor and no range gate, so the server's own
    gate is what is judged. Only where a player's click cannot be sent at all: benilla offers no click on an object flagged IN_USE or
    NO_INTERACT (its cursor's highlightable flags), and a `click` with nothing to do stops the run."""
    return A({"use": {"object": guid}}, c)


def gps_probe(mk, wait=2):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    One selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(wait)]


def status_read(tag, what):
    """The server's own quest state: One selects himself, `.quest status 41677` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % QUEST, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def here(tag, at, near, why):
    """One's own place after a hop: the GM `.gps` reads the selection, so One selects himself first. The distance is 3D to the point `at`,
    against `near` (inside the 5.56 yd use range of a QUESTGIVER object, `GameObject.h:543-552`, for a keg)."""
    x, y, z = at
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'nw %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2 + dz ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'nw %s ok ' .. t end return 'nw %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, what, near):
    return E("nw %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="same-level: the hop put One on %s's level (|dz| < 3 yd) and within %d yd of it in 3D (`.go xyz`, SHEET 1.2); otherwise cannot judge" % (what, near))


def hop(tag, cmd, at, near, what, obj_name, long_wait=False):
    """One hop (GM on already), the wait, One's place read."""
    return [say(cmd, "FALLBACK, %s" % what), w(8 if long_wait else 3)] + here(tag, at, near, "the place read after the hop: One within %d yd of %s in 3D and on its level (|dz| < 3)" % (near, obj_name))


def click_open(c, guid, what):
    """The player's click on a keg, the wait for its gossip to open (at most 2 s), then the read of the text and the options."""
    return [mark(c), click_obj(guid, "the player's right-click on %s, from 3 yd" % what),
            until(GOSSIP_OPEN, every=0.5, mx=4, c="the gossip frame opens within 2 s of the click"),
            lua(GOSSIP_TEXT, "the gossip's text and its options as the client has them"), w(1), mark(c + "e")]


def kg2(c, who, rows_note="D1: on rows the same once the rows package of SHEET 8.2 is in"):
    return [E("nw spark=ok", "lua", after=c, before=c + "e", mn=1,
              quote="KG2: a click on %s with 41677 incomplete opens the gossip (`nw:455-472`, `nw:474-505`): its text holds \"single spark could obliterate\" within 2 s of "
                    "the click; %s" % (who, rows_note)),
            E("[Blow up the keg]", "lua", after=c, before=c + "e", mn=1,
              quote="KG2: and exactly one option \"Blow up the keg\" (`nw:468`; `trtgo()` = `[Blow up the keg]`); D1")]


def aoe(tag, radius, what):
    """FALLBACK `.aoedamage` (GM off: it hits only what a non-GM may attack), the count of the combat log's "dies." lines recorded."""
    return [lua("trtDK = 0 return 'nw %s reset'" % tag, "the death count of the clear starts afresh"), w(0.5), mark(tag),
            say(".aoedamage 100000 %d" % radius, "FALLBACK, trash: the Dark Iron within %d yd of the spot (%s), one pass, GM off: the command hits only what a non-GM may attack" % (radius, what)),
            w(3), lua("return 'nw %s killed=' .. trtDK" % tag, "the count of the clear, recorded (the combat log's \"dies.\" lines)"), w(1), mark(tag + "e")]


def aoe_check(tag, what):
    return E("nw %s killed=" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="recorded: the count of the clear of %s (SHEET 7.5); the line is the premise that the clear ran" % what)


def card_keg():
    # ---- Setup (control): premises only
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_NW, "the card's Lua helpers: the `.gps` parse, the death count, the quest log, the gossip reads"),
            lua("return trtwatch()", "the `.gps` parse and the death count are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1), mark("in")]
    acts += hop("sp", HOP_A, KEG_A_AT, 5, "setup: the one hop to keg A 5025734 at Sherwood Quarry (no game_tele names the place), 3 yd from it", "keg A", long_wait=True)
    acts += [mark("gi"), say(".gobject info %d" % KEG_A, "FALLBACK, a GM read: W2 recorded (it prints no AI or script, so the run's world names the mode) and the premise that keg A is there"),
             w(2.5), mark("gie")]
    acts += [pick("Dark Iron Golem", mx=6), w(0.5),
             mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: the build proof of `lab = false` on the Dark Iron Golem picked by name (no knob boss stands in the quarry, so only a "
                                            "test knob line could fail it); not a verdict"), w(2.5), mark("aie"),
             SELF, w(0.5),
             say(".quest remove %d" % QUEST, "FALLBACK, setup: a leftover of an aborted run (the quest is absent otherwise, and the command then only says so)"), w(1.5),
             NO_TARGET, w(0.5)] + list(GM_OFF)
    acts += aoe("ca", 35, "the Golem 2585899, the Supervisor 2585873, the Slave Driver 2585874, the Firecaller 2585868 and any slave in reach") + [w(3), mark("su")]
    chk = [here_check("sp", "keg A", 5),
           E("Object is spawned.", "chat", after="gi", before="gie", mn=1, premise=True,
             quote="KG1, W2 recorded: `.gobject info 5025734` answers for keg A, spawned (`w0605:6179-6184`; it prints no AI or script, so the run's world names the mode); "
                   "otherwise the keg is not there and cannot be judged"),
           F("In Use", "chat", after="gi", before="gie", premise=True,
             quote="keg A is not stuck: `.gobject info`'s \"Flags:\" line has no \"In Use\" (a plain BUTTON clicked on a rows world before R1 stays IN_USE until the "
                   "server restarts: autoclose 0, `GameObject.cpp:1513-1525`, `:664-672`); otherwise the player's click at c0 has nothing to do and the run cannot judge"),
           aoe_check("ca", "keg A's Dark Iron (35 yd)"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to keg A at Sherwood Quarry, the keg spawned (KG1, W2 recorded), the Dark Iron around it cleared (count recorded), the quest absent, GM off",
                 acts, chk, control=True)

    # ---- No quest: KG3
    acts = lread("q0", KEGS, "the premise: 41677 is not in the quest log")
    acts += [mark("c0"), click_obj(KEG_A, "KG3: the player's right-click on keg A without the quest, from 3 yd (KG1: no \"too far\" error)"), w(2),
             lua(GOSSIP_STATE, "KG3: the gossip frame 2 s after the click"), w(1), mark("c0e")]
    chk = [E("nw kegs=absent", "lua", after="q0", before="q0e", mn=1, premise=True, quote="41677 is not in the quest log before the click; otherwise KG3 cannot be judged"),
           E("nw gossip=none", "lua", after="c0", before="c0e", mn=1,
             quote="KG3: a click on the keg without the quest shows nothing (`nw:465-466`; on rows a plain BUTTON, and R1's use row ends the click): no gossip frame 2 s after the click")]
    s_noq = Step("No quest", "One right-clicks keg A without the quest: nothing opens (KG3)", acts, chk)

    # ---- Keg A: the quest, the gossip, the pick, the explosion
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest add %d" % QUEST, "FALLBACK, setup of the step: the quest by GM (Q1: the giver Colonel Driscol is 1165 yd away and base data, not the module's)"), w(1),
            until("return string.find(trtkn(), 'nw kegs=0 ;', 1, true) ~= nil", every=0.5, mx=10, c="up to 5 s for the quest and its objective to reach the log")]
    acts += lread("qs", KEGS, "Q2: 41677 is in the quest log with 0/15")
    acts += status_read("qv", "the quest as the server holds it after the add (INCOMPLETE)")
    acts += list(GM_OFF) + [w(1)]
    acts += click_open("c1", KEG_A, "keg A")
    acts += [mark("p1"), lua("trtP1 = GetTime() return trtgsel('Blow up the keg')", "the player picks the option \"Blow up the keg\""),
             until("return (not (GossipFrame and GossipFrame:IsVisible())) and string.find(trtkn(), 'nw kegs=1 ;', 1, true) ~= nil", every=0.25, mx=8,
                   c="up to 2 s for the frame to close and the objective to count (a server tick and the update's way to the client)"),
             lua(GOSSIP_STATE, "KG4: the gossip frame after the pick"), w(0.25), lua(KEGS, "KG4: the quest log after the pick"), w(0.25), mark("p1e"),
             hold_until("trtP1", 2, every=0.25),
             mark("c2"), use_obj(KEG_A, "FALLBACK, KG6: a use of keg A at p1+2, while its explosion is pending: benilla offers the player no click on it "
                                       "(GO_FLAG_NO_INTERACT is not highlightable, and a `click` with nothing to do stops the run), so the GM verb sends "
                                       "the use and the server's gates are judged (`SpellHandler.cpp:310-312` NO_INTERACT, `nw:461-462` pending)"), w(2),
             lua(GOSSIP_STATE, "KG6: the gossip frame 2 s after the click"), w(0.5), mark("c2e"),
             hold_until("trtP1", 9, every=0.25)]
    acts += gps_probe("g1", wait=1) + [mark("e1")]
    chk = [E("nw kegs=0 ;", "lua", after="qs", before="qse", mn=1, premise=True,
             quote="Q2: after the GM's add the quest log shows \"Gunpowder kegs exploded: 0/15\" (`w0507:432`, credit 60070); otherwise cannot judge"),
           E("Quest ID: %d - [INCOMPLETE]" % QUEST, "chat", after="qv", before="qve", mn=1, premise=True,
             quote="Q2: the server holds 41677 as INCOMPLETE after the add (`.quest status`); otherwise cannot judge")]
    chk += kg2("c1", "keg A")
    chk += [E("sel+ Blow up the keg", "lua", after="p1", before="p1e", mn=1,
              quote="KG4: the player's pick found the option and was sent (otherwise the checks below would say nothing); D1: on rows no gossip opened, so no option was found"),
            E("nw gossip=none", "lua", after="p1", before="p1e", mn=1,
              quote="KG4: the pick closes the gossip (`nw:513`, `CLOSE_GOSSIP_MENU`; rows: gossip script 4800050's CLOSE_GOSSIP after the gate, 20261115120000): no gossip frame by 2 s after the pick; D2"),
            E("nw kegs=1 ;", "lua", after="p1", before="p1e", mn=1,
              quote="KG4: the pick credits 60070 (`nw:507-517`, `nw:605-615`): the quest log's \"Gunpowder kegs exploded\" is 1/15 by 2 s after the pick; D2: on rows the same once R1 credits it"),
            E("go+ %d " % FLAME_E, "wire", after="p1", within=2, mn=1,
              quote="KG5: the flame 2000838 appears on the keg (`nw:518`, `nw:549-568`): a wire `go+ 2000838` in p1..p1+2; D2"),
            E("go- %d " % FLAME_E, "wire", after="p1+4", within=5, mn=1,
              quote="KG5: and is gone after its 6 s: `go- 2000838` in p1+4..p1+9 (the 6 s run on whole seconds, `GameObject.cpp:480-520`: 5 to 6 s after the summon); D2"),
            E("nw gossip=none", "lua", after="c2", before="c2e", mn=1,
              quote="KG6: during the 5 s the keg takes no click (`nw:461-462`, `nw:519`, GO_FLAG_NO_INTERACT; on rows the same flag after R1): a use sent at p1+2 opens no gossip frame by c2+2"),
            E("seen %d " % HELPER_E, "wire", after="p1+4", within=3, mn=1,
              quote="KG7: at p1+5 the helper 8662 appears (`nw:522-547`, `nw:570-590`): a wire `seen 8662` in p1+4..p1+7; D2"),
            E("spell 27745 by %d" % HELPER_E, "wire", after="p1+4", within=3, mn=1,
              quote="KG7: and casts Explosion 27745 (`st:21263`): a wire `spell 27745 by 8662` in p1+4..p1+7; D2"),
            E("gone %d " % HELPER_E, "wire", after="p1+6", within=5, mn=1,
              quote="KG7: and is gone after 2 s (`nw:600-606`, TEMPSUMMON_TIMED_DESPAWN 2000 ms; rows: TEMP_SUMMON_CREATURE 2000 ms, despawn type 3, the same): `gone 8662` in "
                    "p1+6..p1+11 (the client sees the helper about 4 s, seen p1+5.4 to gone p1+9.4, both spawns of a run alike); D2"),
            E("move %d " % HELPER_E, "wire", after="p1+4", within=6, mn=0,
              quote="recorded, KG7: the helper's `move` line (it drifts 1.5 yd at speed 2, `nw:617`; rows: SF_MOVETO_SPEED 2.00 since 20261115120000)"),
            E("go- %d " % KEG_E, "wire", after="p1+4", within=4, mn=1,
              quote="KG8: at p1+5 the keg despawns (`nw:545-546`, `GameObject.cpp:751-781`): a wire `go- 2020173` in p1+4..p1+8, GM off; D2"),
            F("exploded: 2/15", "chat", after="p1", before="e1",
              quote="KG4: one pick credits once: no \"exploded: 2/15\" line from the pick to e1"),
            F("nw kegs=2 ;", "lua", after="p1", before="p1e",
              quote="KG4: and the log does not show 2/15 after the pick")]
    s_a = Step("Keg A", "The quest by GM; One right-clicks keg A and picks \"Blow up the keg\": 1/15, the flame, the helper's explosion, the keg gone, no click while it is pending (Q2, KG2, KG4-KG8)",
               acts, chk)

    # ---- Keg B: the second credit
    acts = [say(".gm on"), w(1)] + hop("hb", HOP_B, KEG_B_AT, 5, "the one hop to keg B 5025733, 3 yd from it (keg A is sent again under GM and leaves after `.gm off`)", "keg B")
    acts += list(GM_OFF)
    acts += aoe("cb", 25, "the Demolisher 2585875 and any survivor") + [w(3)]
    acts += click_open("c3", KEG_B, "keg B")
    acts += [mark("p3"), lua("trtP3 = GetTime() return trtgsel('Blow up the keg')", "the player picks the option \"Blow up the keg\" at keg B"),
             until("return (not (GossipFrame and GossipFrame:IsVisible())) and string.find(trtkn(), 'nw kegs=2 ;', 1, true) ~= nil", every=0.25, mx=8,
                   c="up to 2 s for the frame to close and the objective to count"),
             lua(GOSSIP_STATE, "KG9: the gossip frame after the pick"), w(0.25), lua(KEGS, "KG9: the quest log after the pick"), w(0.25), mark("p3e"),
             hold_until("trtP3", 9, every=0.25), mark("e3")]
    chk = [here_check("hb", "keg B", 5), aoe_check("cb", "keg B's Dark Iron (25 yd)")]
    chk += kg2("c3", "keg B")
    chk += [E("nw kegs=2 ;", "lua", after="p3", before="p3e", mn=1,
              quote="KG9: a second keg credits again (`nw:507-517`): the quest log shows 2/15 by 2 s after B's pick; D2"),
            E("nw gossip=none", "lua", after="p3", before="p3e", mn=1,
              quote="KG9: the pick closes the gossip (`nw:513`; rows: 4800050's CLOSE_GOSSIP, 20261115120000); D2"),
            E("go- %d " % KEG_E, "wire", after="p3+4", within=4, mn=1,
              quote="KG8 at keg B: the keg despawns at p3+5: a wire `go- 2020173` in p3+4..p3+8, GM off; D2")]
    s_b = Step("Keg B", "One hops to keg B (the Dark Iron cleared, count recorded) and blows it up: 2/15, the keg gone (KG2, KG8, KG9)", acts, chk)

    # ---- Complete: the quest complete, a click shows nothing (KG10)
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest complete %d" % QUEST, "FALLBACK: 13 more kegs would be KG9 again (DECISIONS 6); the turn-in is not played (base data)"), w(1.5)]
    acts += status_read("qc", "the quest as the server holds it after the complete (COMPLETE; lesson b: not the client's flag)")
    acts += hop("hc", HOP_C, KEG_C_AT, 5, "the one hop to keg C 5025732 on the ledge above B, 3 yd from it", "keg C")
    acts += list(GM_OFF) + [w(1)]
    acts += [mark("c4"), click_obj(KEG_C, "KG10: the player's right-click on keg C with the quest complete, from 3 yd"), w(2),
             lua(GOSSIP_STATE, "KG10: the gossip frame 2 s after the click"), w(1), mark("c4e")]
    chk = [E("Quest ID: %d - [COMPLETE]" % QUEST, "chat", after="qc", before="qce", mn=1, premise=True,
             quote="KG10: the server holds 41677 as COMPLETE after the GM's complete (`.quest status`, lesson b); otherwise cannot judge"),
           here_check("hc", "keg C", 5),
           E("nw gossip=none", "lua", after="c4", before="c4e", mn=1,
             quote="KG10: a click on a keg with the quest complete shows nothing (`nw:465-466`; R1's use row ends the click): no gossip frame 2 s after the click")]
    s_c = Step("Complete", "The quest is complete (by GM); One right-clicks keg C: nothing opens (KG10)", acts, chk)

    # ---- Respawn: the keg is back after 300 s (KG11)
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest remove %d" % QUEST, "FALLBACK: the quest incomplete again for the click after the respawn"), w(1.5),
            say(".quest add %d" % QUEST, "FALLBACK: the quest by GM again (Q1)"), w(1),
            until("return string.find(trtkn(), 'nw kegs=0 ;', 1, true) ~= nil", every=0.5, mx=10, c="up to 5 s for the quest to reach the log again"),
            mark("qr"), lua(KEGS, "the premise: 41677 shows 0/15 again"), w(1), mark("qre"), NO_TARGET, w(0.5)]
    acts += hop("hw", HOP_W, W_AT, 4, "the one hop to the wait spot W, 55 yd north-west of keg A (the cleared Dark Iron respawn at 300 s, 44 yd from W at the nearest)", "the wait spot W")
    acts += list(GM_OFF) + [w(1),
                            lua("if GetTime() - trtP1 < 240 then return 'nw early=ok' end return 'nw early=late'",
                                "the premise: the setup of the step ended before p1+240 (no GM command falls in p1+250..p1+312)")]
    for k in (150, 180, 210, 240, 270):
        acts += [hold_until("trtP1", k, every=0.5)] + gps_probe("w%d" % k, wait=2)
    acts += [hold_until("trtP1", 300, every=0.25), mark("rb"), w(13), mark("rbe")]
    chk = [E("nw kegs=0 ;", "lua", after="qr", before="qre", mn=1, premise=True,
             quote="Q2: the quest shows 0/15 again after the remove and the add; otherwise cannot judge"),
           here_check("hw", "the wait spot W", 4),
           E("nw early=ok", "lua", after="s5", before="rb", mn=1, premise=True,
             quote="the step's setup ended before p1+240: no GM command falls in p1+250..p1+312 (SHEET 5.1); otherwise cannot judge"),
           E("go+ %d " % KEG_E, "wire", after="rb", within=12, mn=1,
             quote="KG11: 300 s after its explosion keg A is back (`nw:546`, `GameObject.cpp:751-763`; rows: DESPAWN_GAMEOBJECT with 300 s): a wire `go+ 2020173` in p1+300..p1+312 "
                   "at W, GM off; B's respawn falls at p3+305, after the window (p3 is at least 15 s after p1); D2")]
    acts_tail = [say(".gm on"), w(1)] + hop("ha", HOP_A, KEG_A_AT, 5, "the one hop back to keg A, 3 yd from it", "keg A")
    acts_tail += list(GM_OFF)
    acts_tail += aoe("cr", 35, "the Dark Iron are back too") + [w(3)]
    acts_tail += click_open("c5", KEG_A, "keg A after its return")
    acts_tail += [lua("CloseGossip() return 'nw closed'", "no pick: the gossip closes, the keg stays for the next run"), w(1)]
    chk += [here_check("ha", "keg A", 5), aoe_check("cr", "keg A's Dark Iron (35 yd) after the respawn")]
    chk += kg2("c5", "keg A after its return",
               rows_note="KG11: the despawn reset the no-interact flag (`GameObject.cpp:480-540`), so the gossip opens again; D2")
    s_r = Step("Respawn", "One waits at W: keg A is back 300 s after its explosion (a wire go+ at p1+300..p1+312), and its gossip opens again (KG2, KG11)", acts + acts_tail, chk)

    # ---- Cleanup (not judged)
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest remove %d" % QUEST, "FALLBACK, cleanup: the quest off the character (the harness checks quests_absent at the next start)"), w(1.5), NO_TARGET, w(0.5)] + list(GM_OFF)
    s_x = Step("Cleanup", "Cleanup, not judged: the quest off One", acts, [], control=True)

    steps = finish(setup, [s_noq, s_a, s_b, s_c, s_r, s_x])
    # the step marks: the Setup is s0, No quest s1, Keg A s2, Keg B s3, Complete s4, Respawn s5, Cleanup s6
    return steps


def card_joust():
    S = S_TEST
    hs = S - 8  # j: the probe's second before the show's intro yell
    # ---- Setup (control)
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_NW, "the card's Lua helpers: the `.gps` parse, the duke's yell count"),
            lua("return trtwatch()", "the `.gps` parse and the yell count are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1), mark("in")]
    acts += hop("sp", HOP_WATCH, WATCH_AT, 4, "setup: the one hop to the watch spot on the tilting ground (no game_tele names the place), open ground west of the lane", "the watch spot", long_wait=True)
    acts += list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "the watch spot", 4),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to the watch spot, GM off", acts, chk, control=True)

    # ---- Wait: W2 and the lab line, the evade that starts the clock, then a plain wait to t0+S-10
    acts = [pick("Duke Sherwood", every=0.5, mx=16), w(0.5),
            mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the duke (the world proof: the module's class or EventAI), and on a C++ lab "
                                           "build the knob's `timer scale` line of the module fix (the `lab = true` proof)"),
            wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie"),
            mark("t0"), say(".npc evade", "FALLBACK: no player can start the show; the evade's Reset sets the interval timer to S on both modes (`ScriptedAI.cpp:88-106`, `nw:218-230`; "
                                          "rows: the evade event's SET_EVENT_TIMER, and the rows lab overlay's `timer scale` text, the `lab = true` proof of a rows world), and its mark is the clock's t0"),
            lua("trtT0 = GetTime() return 'nw t0'", "the clock of the show: t0, the evade (the card's wait is `S` seconds from it)"), w(1),
            NO_TARGET, w(0.5),
            hold_until("trtT0", 60, every=0.5)]
    acts += gps_probe("pw", wait=2)
    acts += [hold_until("trtT0", S - 10, every=0.5), mark("we")]
    chk = [E("npc_duke_sherwoodAI", "chat", any_=["CreatureEventAI"], after="ai", before="aie", mn=1,
             quote="W2: the duke answers `.npc aiinfo` with the class npc_duke_sherwoodAI (the C++ world: the module's GetAI, `CreatureAISelector.cpp:44-46`) or CreatureEventAI "
                   "(the rows world, `ai_name` EventAI from R1); a rows world before R1 had the core's permit AI (D3): neither"),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
             quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           F("Duke Sherwood yells", "chat", after="t0+1", before="we",
             quote="J1: no show from t0 + 1 to t0 + S - 10 (the evade restarted the timer, and cleaned up a show in progress, `nw:218-230`: a later yell would mean it did not; "
                   "nothing a player does starts a show, `nw:196-230`)"),
           E("X: ", "chat", after="pw", before="we", mn=1, premise=True,
             quote="a `.gps` reply inside the window: the chat forbid above can tell silence from a dead log")]
    s_w = Step("Wait", "One idles at the watch spot (GM off): the duke's AI class (W2), the evade that starts the show's clock, no show before t0 + S - 10 (J1)", acts, chk)

    # ---- Show: every window on j
    j = "j"
    acts = [hold_until("trtT0", hs, every=0.25), mark(j),
            lua("trtYN = 0 return 'nw yells armed'", "the duke's yell count starts at j"),
            hold_until("trtT0", hs + 58, every=0.25)]
    acts += gps_probe("pj", wait=1)
    acts += [hold_until("trtT0", hs + 60, every=0.25), mark("je")]
    pt = lambda x, y: "to %s %s " % (x, y)
    chk = [
        E("Duke Sherwood yells", "chat", after="j+6", within=5, mn=1, mx=1,
          quote="J6 / J1: at s the duke yells his intro (one of 6216210-6216214, `nw:327`; the run records which pairing came, J3): one \"Duke Sherwood yells\" line in j+6..j+11 "
                "(j is set by the clock, so the yell lands at about j+7.3..j+8.4: the evade's tick against trtT0, the hold's 0.25 s poll, the timer's last tick); D3"),
        E("seen %d " % JOUSTERS[0], "wire", any_=["seen %d " % e for e in JOUSTERS[1:]], after="j+6", within=5, mn=2, per_unit=True,
          quote="J4: both jousters appear at their spawn points (`nw:301-306`): two wire `seen` lines of jouster entries (62691-62696, 62702-62705, any of the ten) in j+6..j+11; D3"),
        E(pt(-7534.9, 1064.0), "wire", after="j+11", within=5, mn=1,
          quote="J7: at s+4.5 both run to their ready points (`nw:338-343`): the first, (-7534.9 1064.0), in j+11..j+16 (the wire's `move <entry> run to x y z`, one decimal); D3"),
        E(pt(-7540.1, 996.9), "wire", after="j+11", within=5, mn=1,
          quote="J7: and the second, (-7540.1 996.9), in j+11..j+16; D3"),
        E("dust tossed", "chat", any_=["too much dust"], after="j+11", within=5, mn=1,
          quote="J7 / J19: the spectator says \"Hopefully I don't get too much dust tossed my way.\" (6269001, the fixed guid 2589385) in j+11..j+16; D3"),
        E("determine which knight", "chat", any_=["bring glory to its homeland"], after="j+22", within=5, mn=1,
          quote="J8: at s+16 \"Now, let us determine which knight will bring glory to its homeland!\" (`nw:345-346`) in j+22..j+27; D3"),
        E("Onwards, to victory", "chat", any_=["to victory!"], after="j+31", within=5, mn=1,
          quote="J9: at s+24.5 \"Onwards, to victory!\" (`nw:348-354`) in j+31..j+36; D3"),
        E("Here it comes", "chat", after="j+31", within=5, mn=1,
          quote="J9: and the spectator's \"Here it comes!\" (6269002, J19) in j+31..j+36; D3"),
        E(pt(-7534.8, 1030.0), "wire", after="j+31", within=5, mn=1,
          quote="J9: the first jouster charges to (-7534.8 1030.0) in j+31..j+36; D3"),
        E(pt(-7540.2, 1029.9), "wire", after="j+31", within=5, mn=1,
          quote="J9: and the second to (-7540.2 1029.9) in j+31..j+36; D3"),
        E("spell 42035 by ", "wire", after="j+34", within=5, mn=1, mx=1,
          quote="J10: at s+28.25 the winner casts Jousting Slam 42035 on the defeated, a visual (`nw:356-358`, `st:24111`): exactly one `spell 42035 by` in j+34..j+39; D3"),
        E("dies.", "combat", after="j+34", within=7, mn=1, mx=1,
          quote="J11: at s+28.75 the winner kills the defeated (`nw:360-362`; rows: DEAL_DAMAGE in its kill mode, `Unit::Kill` as the C++, no damage line, since 20261115120000): exactly one \"dies.\" line of the combat log in j+34..j+41; D3"),
        E("Duke Sherwood yells", "chat", after="j+38", within=4, mn=1,
          quote="J12: at s+31.75 the victory yell (one of 6216217-6216221, `nw:364-366`) in j+38..j+42; D3"),
        E(pt(-7534.5, 996.2), "wire", any_=[pt(-7534.6, 996.2)], after="j+38", within=4, mn=1,
          quote="J12: the winner runs to the victory point (-7534.549805 996.187012, `nw:130`, on the rounding edge: the wire writes the path's end, -7534.6 996.2 on both "
                "modes in i3-20261115-061239 and i1-20261115-061940; either is the point) in j+38..j+42; D3"),
        E("masterful display", "chat", any_=["bliss to behold"], after="j+40", within=5, mn=1,
          quote="J13: at s+34 the spectator: \"What a masterful display. A bliss to behold time and time again.\" (6269003, `nw:368-370`) in j+40..j+45; D3"),
        E("knightly joust!", "chat", after="j+43", within=4, mn=1,
          quote="J14: at s+36.5 the glory yell (one of 6216222-6216226, each ending \"knightly joust!\", `nw:372-374`) in j+43..j+47; D3"),
        E(pt(-7519.6, 985.3), "wire", after="j+43", within=4, mn=1,
          quote="J14: the winner runs to the exit (-7519.6 985.3) in j+43..j+47; D3"),
        E("gone %d " % JOUSTERS[0], "wire", any_=["gone %d " % e for e in JOUSTERS[1:]], after="j+49", within=6, mn=2, per_unit=True,
          quote="J15: at s+43 both jousters despawn (`nw:376-391`): two wire `gone` lines of jouster entries in j+49..j+55; D3"),
        E("Duke Sherwood yells", "chat", after="j", before="je", mn=5, mx=5,
          quote="J6-J14, J15: exactly five duke yells from j to j+60 (the intro, the determine, Onwards, the victory and the glory yell): a sixth would mean a second show started"),
        F("hp- %d 0/" % JOUSTERS[0], "wire", any_=["hp- %d 0/" % e for e in JOUSTERS[1:]], after="j", within=34,
          quote="J11: no jouster at 0 health before the winner's kill (j..j+34): the wire writes the kill as `hp- <entry> 0/<max>` on both modes "
                "(`hp- 62695 0/3045` in i3-20261115-085201, `hp- 62704 0/3045` in i1-20261115-085804), and the wire is live here (J4, J7, J9 are read in the window); "
                "the combat log holds only the death line, so it cannot show the absence"),
        F("hp- %d 0/" % JOUSTERS[0], "wire", any_=["hp- %d 0/" % e for e in JOUSTERS[1:]], after="j+41", before="je",
          quote="J11: no jouster at 0 health from j+41 to j+60, a second kill (the wire's `hp- <entry> 0/` line; the wire is live here, J12-J15 are read in the window)"),
        E("X: ", "chat", after="pj", before="je", mn=1, premise=True,
          quote="a `.gps` reply inside the window: the chat forbids above can tell silence from a dead log"),
        E("spell 42035 by ", "wire", after="j+34", within=5, mn=0,
          quote="recorded, J10: the cast's target, and whether a hit or \"Immune\" follows (the defeated is IMMUNE_TO_NPC)"),
        E("Duke Sherwood yells", "chat", after="j+6", within=5, mn=0,
          quote="recorded, J3: the intro's text names the pairing (one of five)")]
    s_s = Step("Show", "The show at t0 + S, every window from j (S - 8 s after the evade): the intro, the ready points, the charge, the slam, the kill, the victory and glory yells, the despawn (J1, J4, J6-J15)", acts, chk)

    # ---- After: no new show before S
    acts = [lua("return 'nw yells=' .. tostring(trtYN) .. ' ;'", "the premise: the show was heard (the Show step counted the duke's yells)"), w(0.5), mark("ya"),
            hold_until("trtT0", hs + 73, every=0.5)]
    acts += gps_probe("pa", wait=1)
    acts += [hold_until("trtT0", hs + 75, every=0.5), mark("ax")]
    chk = [F("nw yells=0 ;", "lua", after="s3", before="ya", premise=True,
             quote="the Show step heard the duke's yells; with none (a rows world before R1, or a world without its scale) there was no show and the check below cannot be judged"),
           F("Duke Sherwood yells", "chat", after="s3", before="ax",
             quote="J15: no new show before the interval (`nw:381-391`; rows: SET_EVENT_TIMER at the show's end): no \"Duke Sherwood yells\" from j+60 to j+75, with the `.gps` reply inside the window"),
           E("X: ", "chat", after="pa", before="ax", mn=1, premise=True,
             quote="a `.gps` reply inside the window: the chat forbid above can tell silence from a dead log")]
    s_a = Step("After", "15 more seconds after the show: no new show (J15)", acts, chk)

    return finish(setup, [s_w, s_s, s_a])


# ================================================================ render
def render(c):
    L = []
    L.append("# GENERATED by test-cases/Northwind/nw_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Northwind/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Lead faction: One (Alliance, the Human Paladin): %s" % c.lead_why)
    L.append("# Plays like a player: %s; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads" % c.plays)
    L.append("# (%s). Every other GM line is a FALLBACK, marked where it stands." % c.reads)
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
    if c.cid != "nw-joust":
        L.append("map = 0")
        L.append("instanced = false")
    L.append('module = "mod-zone-northwind"')
    L.append("exclusive_world = %s" % ("true" if c.cid == "nw-joust" else "false"))
    L.append('knobs = ["rows_edit"]' if c.cid == "nw-joust" else "knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "nw"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Northwind"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-northwind/",')
    L.append("]")
    L.append('dungeon = "Northwind"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-northwind/", "rows:20261115030000", "rows:20261115120000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = %s" % ("true" if c.lab else "false"))
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % LEAD)
    L.append("group = false")
    L.append("")
    if c.quest_absent:
        L.append("[setup]")
        L.append("quests_absent = [%d]" % c.quest_absent)
        L.append("")
    for sc in c.scaled:
        L.append("[[scaled]]")
        for k, v in sc.items():
            if k.startswith("#"):
                for ln in wrap_comment("# ", v):
                    L.append(ln)
            else:
                L.append("%s = %s" % (k, tv(v)))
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, header, lead_why, plays, reads,
                 lab=False, scaled=None, quest_absent=None, trash="clear"):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = trash
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.lead_why, self.plays, self.reads = lead_why, plays, reads
        self.lab, self.scaled, self.quest_absent = lab, scaled or [], quest_absent
        self.timeout = timeout_of(est)


def add(*a, **kw):
    CARDS.append(Card(*a, **kw))


KNOWN_KEG = (
    "KNOWN FAILS: none. The rows updates 20261115030000 (SHEET 8.2 R1) and 20261115120000 (its delta on the core's new script options) are in `depends`: the keg is a QUESTGIVER (data3 4800040) on both modes, so on a rows world "
    "keg A, keg B and the Respawn step (KG2 the gossip, KG4 the credit, KG5 the flame, KG7 the helper and its cast, KG8 the despawn, KG9 the second credit, KG11 "
    "the return and its gossip), red there before it, are expected green as on C++. THE STUCK KEG of a rows world before R1 (a plain BUTTON stayed IN_USE after "
    "a click until a restart) is gone: the use row ends every inert click. The keg's type is a QUESTGIVER on the C++ worlds too (O1), so a client that cached "
    "the BUTTON template shows the old cursor until its WDB cache is cleared; no clause reads the cursor or the 5.56 yd reach. "
    "KG6 is judged by the GM verb `use` (FALLBACK): benilla offers the player no click on a NO_INTERACT object, and the server refuses its use too "
    "(`SpellHandler.cpp:310-312`), before the module's pending gate. "
    "Since 20261115120000 the rows close the gossip after the pick's gate (O2: 4800050's CLOSE_GOSSIP; KG16, the losing picker, is still not played: it needs two "
    "players) and make the kegs and the flame active (O3; the kegs from the map's start, not visible to a player; KG18 is not visible either). "
    "Open items, named as open, never accepted, each with its core reason: O1 (the core drops a gossip option on a BUTTON, `Player.cpp:14169-14171`, so the keg stays "
    "a QUESTGIVER on both worlds with a 5.56 yd reach; core fix: let the option pass for a BUTTON) and the facing (a written facing of 0 reads as none, 2 pi; core fix: "
    "a \"facing even when 0\" flag; not visible). Module defects of SHEET 8.2 are notes, not expect-failed. The kegs' Dark Iron are cleared by "
    "a FALLBACK `.aoedamage` with a count recorded at keg A (35 yd), keg B (25 yd) and A again after the respawn. The pick at keg B (p3) comes about 35 s after "
    "keg A's (p1), so B's respawn (p3 + 305) falls after the Respawn window (p1 + 300 .. p1 + 312); keg A's own return is due at p1 + 305 .. p1 + 307 (the 5 s "
    "explosion timer, then 300 s on whole seconds). The quest comes by FALLBACK `.quest add 41677` (DECISIONS 5); "
    "the other 13 kegs and the turn-in are not played (DECISIONS 6). Order of the steps on one world: the steps run in the written order; the keg returns 300 s after "
    "its pick, so the card is about 7 minutes.")

KNOWN_JOUST = (
    "KNOWN FAILS: none. The rows updates 20261115030000 (SHEET 8.2 R1, part B: the duke's EventAI rows, the timer set at spawn, evade and the show's end, the "
    "`COMBAT_HOLD`) and 20261115120000 (the kill by `Unit::Kill`, J11; the evade event at every evade; the summons counted) are in `depends`, so on a rows world the Wait step (W2's EventAI line) and the Show step (J1, J4, J6-J15), red there before it, are expected green "
    "as on C++ once the world carries the scale (below). Open items, named as open, never accepted: O1-O3 do not touch the show; the rows' timing residues (the "
    "steps tick with the map, the jousters' flags one script update late) fall inside windows of 0.7 s or more; since 20261115120000 the evade event fires at every evade on a rows "
    "world too (0x400), so a rerun there needs no respawn of the duke between two runs; D4 / D5 / D9 (the duke fights back, is not an active object, and his jousters stand if he dies): J17, J18, J2 are not played. THE INTERVAL: the show comes 90 min after the AI is made or reset (S = 5400 s); this card is "
    "the scaled card, S = %d s, set on a lab overlay only, never in the release (DECISIONS 1). The C++ world scales by the conf knob "
    "`mod-zone-northwind.JoustIntervalSecs` of the module fix (on 1181dev; a lab world sets it to %d, a repoint resets it), the rows world by the nw-rows "
    "lab overlay `northwind_lab_overlay.sql` over the R1 rows' `SET_EVENT_TIMER` values (the lab applies it on a rows lab world, then a restart). Restore and proof per the scaled-constant rule, the verdict carries the flag tested-scaled. "
    "THE PROOF OF THE SCALE: the `[[scaled]]` live line, the intro yell after the mark j inside the Show step. On a world that runs the real constant (every world "
    "without its scale) no yell comes, the scaled proof fails and the run is cannot judge (exit 6), on either mode. THE LAB LINE: `lab = true` (a development card: the "
    "scale lives on a lab overlay only) is judged on a chat line holding `timer scale` from the mark `ai` to the end of the Wait step, which holds the duke's "
    "`.npc aiinfo` and his evade. Each mode carries it its own way, both open, not accepted: the C++ world by the module fix's knob line in the duke's "
    "`.npc aiinfo` (SHEET 8.2 item 1, as the Naxx knob bosses print theirs); the rows world by its lab overlay, a lab-only talk row on the duke's evade event "
    "(the event whose SET_EVENT_TIMER the overlay scales) whose text holds `timer scale` (for example \"Jousting show timer scale: 120 s\"), restored with the "
    "overlay. Until a world carries its line the run is cannot judge by the precondition, never red. "
    "THE CLOCK: j is set by the clock (t0 + %d, t0 the stamp after the evade's say), not by a wait on the yell; the module starts the show on the tick its timer "
    "runs out, so the intro lands at about j+7.3..j+8.4 and every later beat keeps its offset from it (`nw:279-298`); each window has at least 0.7 s on either side. "
    "J4 and J15 take any of the ten entries as an alternative (SHEET 7.9: yes). The run records which pairing came (J3), the cast's target and whether a hit or "
    "\"Immune\" follows the slam (J10, lab point 7.8)." % (S_TEST, S_TEST, S_TEST - 8))


def main():
    steps = card_keg()
    add("nw-keg", "Darker-than-Iron", "Northwind: Darker than Iron -- the keg's gossip, the pick, the credit, the flame and the helper's explosion, the keg's return (KG1-KG11, Q2)",
        steps, 470, SETUP_WHY_KEG, TRASH_WHY_KEG,
        {}, [KNOWN_KEG],
        "quest 41677 is Alliance only (races 589) and its giver, Colonel Driscol, is the Stormwind garrison of Northwind",
        "the keg's right-click, its gossip, the pick and the wait for the keg's return where the flow can be played",
        "`.gobject info`, `.npc aiinfo`, `.quest status`, `.gps`",
        lab=False, quest_absent=QUEST)
    steps = card_joust()
    scaled = [{
        "what": "Jousting show interval",
        "final": str(S_FINAL),
        "test": str(S_TEST),
        "where": ("cpp: mod-zone-northwind conf mod-zone-northwind.JoustIntervalSecs (the module fix of SHEET 8.2 item 1, 5400 -> %d on a lab overlay) "
                  "| db: creature_ai_scripts 4800002 and 4800003 and generic_scripts 4800027 SET_EVENT_TIMER 5400000 -> %d (the nw-rows lab overlay northwind_lab_overlay.sql over the R1 rows)" % (S_TEST, S_TEST * 1000)),
        "live": {"mark": "j", "expect": "Duke Sherwood yells"},
        "#": ("Seconds of the interval between the evade (or a show's end) and the next show. The live line is the intro yell at j+8 inside the step Show (mark j at "
              "t0 + S - 8). The restore is proved per the scaled-constant rule: the conf back to 5400 on the C++ world, the rows world through the overlay's restore, "
              "then `scaled-restore <run> --seen \"Jousting show interval=5400\"` writes `restore: final value confirmed`."),
    }]
    add("nw-joust", "Jousting-Show", "Northwind: Duke Sherwood's jousting show, tested-scaled 5400 -> %d s -- the intro, the charge, the kill, the despawn, no second show (W2, J1, J4, J6-J15)" % S_TEST,
        steps, S_TEST + 130, SETUP_WHY_JOUST, TRASH_WHY_JOUST,
        {}, [KNOWN_JOUST],
        "the show favours no faction (neutral content, One by default), but it plays in an Alliance town whose guards attack a Horde watcher, so Orko could not stand at the watch spot",
        "nothing: the show is watched, GM off, with no player action",
        "`.npc aiinfo`, `.npc evade`, `.gps`",
        lab=True, scaled=scaled, trash="n/a")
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
