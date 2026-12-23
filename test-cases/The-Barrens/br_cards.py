import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/The-Barrens/br_cards.py"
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




GM_OFF = [say(".gm off", "One is a player again: the accept, the walks, the fights and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest status` / `.gps` take the server's selection, One")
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
    One selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2)]


def here(tag, x, y, z, near, why):
    """One's own place after a hop or a walk: the `.gps` reads the selection, so One selects himself first. 'br <tag> ok' when within `near` yd (2D)
    and |dz| < 3 of the point."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'br %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'br %s ok ' .. t end return 'br %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("br %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def status_read(tag, qid, what):
    """The server's own quest state: One selects himself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def npc_info(tag, what, wait_text="npcFlags: "):
    return [mark(tag), say(".npc info", "FALLBACK, a GM read: %s" % what), wait_for("chat", wait_text, 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_record(tag, what):
    """W2 recorded, not judged: `.npc aiinfo` on the selected unit and a plain wait (no wait_for: a unit that died in an earlier run and is not back yet leaves the server
    selection on One, and the command answers "select a creature"); the reply, either way, is in the chat log."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read, recorded: W2, the AI class of %s" % what), w(2.5), mark(tag + "e")]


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
    return E("br unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s is alive%s and out of combat (%s); otherwise a pull, an earlier run's escort or a corpse is there and the card cannot be judged"
                   % (name, ", within 11 yd of One" if near else "", why))


def fallback_go(cmd, cond, tag, why):
    """`.go xyz` in Lua when `cond` (a Lua test of the reads above) says the walk did not bring One there, then the player again."""
    return [lua("if %s then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "SendChatMessage('.gm visible on', 'SAY') return 'br %s=fallback' end return 'br %s=walked'" % (cond, cmd, tag, tag), "FALLBACK: %s" % why), w(4)]


def from_point(tag, x, y, why):
    """One's distance to a point (2D) as trtD, read by `.gps` (GM off: the command asks the account's level)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place, %s" % why),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then trtD = nil return 'br %s noread' end trtD = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "return 'br %s d=' .. string.format('%%.1f', trtD)" % (tag, x, y, tag), why), w(1), mark(tag + "e")]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


# ==== The Barrens pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "br_floor.tsv"), "test-cases/The-Barrens/br_cards.py", check=CHECK_ONLY)

GIL, GIL_E, GIL_G = "Gilthares Firebough", 3465, 15031
SHR, SHR_E, SHR_G = "Wizzlecrank's Shredder", 3439, 14387
TWG, TWG_E, TWG_G, KLA_G = "Twiggy Flathead", 6248, 14349, 14137
REG, REG_E, REG_G = "Regthar Deathgate", 3389, 13979
FIZ, FIZ_E, FIZ_G = "Taskmaster Fizzule", 7233, 13985
KRO = "Warlord Krom'zar"
Q_GI, QT_GI = 898, "Free From the Hold"
Q_SH, QT_SH = 863, "The Escape"
Q_AF, QT_AF = 1719, "The Affray"
Q_CA, QT_CA = 4021, "Counterattack!"
Q_DC, QT_DC = 2458, "Deep Cover"
Q_MP, QT_MP = 2478, "Mission: Possible But Not Probable"
Q_PO, QT_PO = 2381, "Plundering the Plunderers"
BRIGHT_G, SPUTTER_G, WRENIX_G = 13169, 14388, 20954
GIL_AT = (-2101.0, -3656.2, 61.8)  # Gilthares' cell, spawn 15031 (`cre`)
SHR_AT = (1109.2, -3104.1, 82.4)  # the shredder's spawn 14387
TWG_AT = (-1686.1, -4323.0, 4.3)
REG_AT = (-307.1, -1972.0, 96.5)
FIZ_AT = (1236.8, -2994.6, 91.8)
# the lost card: 136 yd west of the cell, uphill, one floor, no spawn within 40 yd; the mid leg is half way (a leg is at most 150 yd)
GIL_AWAY = (-2236.0, -3640.0)
GIL_MID = (-2168.5, -3648.1)
GIL_AWAY_MIN = 110  # yd: a walk that left the lead nearer than this to the cell is finished by the fallback
FB_GIL_AWAY = FLOOR.go(1, GIL_AWAY[0], GIL_AWAY[1], 126.9, "away: 136 yd west of Gilthares' cell, uphill, open ground")
assert 135 <= math.hypot(GIL_AWAY[0] - GIL_AT[0], GIL_AWAY[1] - GIL_AT[1]) <= 137
# the escort's guard: 30 % of his health (the template's hit points), the hits on him that fire the lab's FALLBACK blow
GUARD = {GIL: (GIL_E, 425, 127), SHR: (SHR_E, 496, 148)}  # the health the wire reads on both modes (`seen 3465 hp 425/425`, `seen 3439 hp 496/496`)

CLS = {  # the AI class: the module's class on a C++ world, the table's today / the rows package's on a rows world
    "gil": ("npc_giltharesAI", ["AggressorAI", "CreatureEventAI"]),
    "shr": ("npc_wizzlecranks_shredderAI", ["AggressorAI", "CreatureEventAI"]),
    "twg": ("npc_twiggy_flatheadAI", ["AggressorAI", "CreatureEventAI"]),
    "reg": ("npc_regthar_deathgateAI", ["ReactorAI", "CreatureEventAI"]),
    "fiz": ("npc_taskmaster_fizzuleAI", ["AggressorAI", "CreatureEventAI"]),
    "pol": ("npc_pollyAI", ["AggressorAI", "CreatureEventAI"]),
    "sar": ("npc_sarilus_foulborneAI", ["AggressorAI", "CreatureEventAI"]),
    "sta": ("npc_razormane_stalkerAI", ["AggressorAI", "CreatureEventAI"]),
    "mis": ("npc_mission_possible_but_not_probableAI", ["AggressorAI", "CreatureEventAI"]),
}

TXT = {  # the monster-say / monster-emote record: pattern (plain find) per script text number (benilla, unverified)
    "370": "Stay close", "371": "At last! Free from", "372": "Now I feel better", "373": "Southsea Freebooters", "378": "Almost back to Ratchet",
    "379": "sweet salt air", "380": "Captain Brightsun",
    "298": "figure out how to operate", "299": "This isn't right", "300": "I've got it, now", "301": "stolen shredder", "302": "out of woods",
    "303": "break down on me", "304": "close one", "305": "blinking red",
    "123": "Ready when you are", "124": "Affray has begun", "125": "Enter the fray", "126": "Challenger is down", "127": "Affray is over",
    "211": "Look to the west", "212": "defender has fallen", "213": "charges", "214": "Half way there", "215": "Defend the bunkers", "216": "Our foes will fall",
    "217": "For the Horde", "218": "are the strongest", "219": "are retreating",
    "66149": "chemically altered", "66150": "What the squawk",
}


def nostatic(entry, guids):
    """The `without` of a summon's wire check: the corpses and every static spawn of the entry (0xF130 << 48 | entry << 24 | the database guid)."""
    return [" hp 0/"] + ["0x%x" % ((0xF130 << 48) | (entry << 24) | g) for g in guids]


MERC_STATIC = list(range(20721, 20736))  # Venture Co. Mercenary 3282, `cre`


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, esc(v)) for k, v in TXT.items()) + " } "


LUA_BR = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtSD = {} trtLst = {} trtPL = {} trtQT = nil trtDW = {} trtDT = 0 trtDB = 0 trtSL = 0 trtLD = nil trtQF = nil "
    # the record: monster says / emotes (first hearing, count, speaker), the `.gps` parse, the quest log's failed event, the hostile deaths of trtDW's names
    # (the combat log's "<name> dies." only: a kill of the lead's also prints "You have slain <name>!", and in r1 i1-20261114-180453 the two lines of each kill
    # counted twice, so the assassins' fight ended after two of four; the lead's own kills, "You have slain <name>!", are counted apart as trtSL), the death
    # count at a text's first hearing (trtSD), every hearing's time per text (trtLst, read by trtnth / trtgap), the says of Pilot Wizzlecrank by speaker (trtPL,
    # read by trtpil), and the hits on the escort trtEN (the creature-vs-creature melee and spell lines)
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM', 'QUEST_LOG_UPDATE', "
    "'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_CREATURE_VS_CREATURE_HITS', 'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_DAMAGE' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "elseif event == 'QUEST_LOG_UPDATE' then if not trtQF and trtQT and trtqx(trtQT) == -1 then trtQF = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then local s = tostring(arg1) if string.find(s, ' dies', 1, true) then "
    "for _, n in ipairs(trtDW) do if string.find(s, n, 1, true) then trtDT = trtDT + 1 trtLD = GetTime() break end end "
    "elseif string.find(s, 'You have slain', 1, true) then for _, n in ipairs(trtDW) do if string.find(s, n, 1, true) then trtSL = trtSL + 1 break end end end "
    "elseif event == 'CHAT_MSG_COMBAT_CREATURE_VS_CREATURE_HITS' or event == 'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_DAMAGE' then local s = tostring(arg1) "
    "if trtEN and string.find(s, trtEN .. ' for ', 1, true) then local _, _, d = string.find(s, trtEN .. ' for (%d+)') trtEH = (trtEH or 0) + (tonumber(d) or 0) end "
    "else if string.find(tostring(arg2), 'Pilot Wizzlecrank', 1, true) then table.insert(trtPL, GetTime()) end "
    "for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "if not trtLst[k] then trtLst[k] = {} end table.insert(trtLst[k], GetTime()) "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) trtSD[k] = trtDT end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtSD = {} trtLst = {} trtPL = {} trtQF = nil trtDT = 0 trtDB = 0 trtSL = 0 trtLD = nil return 'watch' end "
    # a text heard inside [b + lo, b + hi] on the Lua clock; the forbid form: not earlier than b - 1
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'br say' .. k .. '=none' end if not b then return 'br say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'br say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'br say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtnosay(k, b) local t = trtSay[k] if not t or t >= b - 1 then return 'br nosay' .. k .. '=ok' end "
    "return 'br nosay' .. k .. '=early dt=' .. string.format('%.1f', t - b) end "
    "function trtspk(k, n) local s = trtSpk[k] if s and string.find(s, n, 1, true) then return 'br spk' .. k .. '=ok' end return 'br spk' .. k .. '=off ' .. tostring(s) end "
    "function trtn(k) return 'br n' .. k .. '=' .. tostring(trtCnt[k] or 0) end "
    "function trtqx(t) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) if ti == t then return d end end return nil end "
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, l, g, h, c, d = GetQuestLogTitle(i) "
    "if ti == t then if d == 1 then return 'br q=complete' elseif d == -1 then return 'br q=failed' end return 'br q=open' end end return 'br q=absent' end "
    # a unit as the lead sees it (alive is read by the health: a unit in stand state 7 is UnitIsDead to the 1.12 client)
    "function trtunit(n, near) if UnitName('target') ~= n then return 'br unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'br unit=dead' end if near and not CheckInteractDistance('target', 2) then return 'br unit=far' end "
    "return 'br unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    "function trtdlg() local t if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetAvailableTitle(1) or GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipAvailableQuests() or GetGossipActiveQuests() end return 'br dlg=' .. tostring(t) end "
    # the accept by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtaccept(t) if QuestFrameDetailPanel and QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumAvailableQuests() do "
    "if string.find(tostring(GetAvailableTitle(i)), t, 1, true) then SelectAvailableQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipAvailableQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipAvailableQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    "function trtabandon(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti == t then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'br abandon=yes' end end return 'br abandon=none' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the use of an item by its bag slot (a player's right click); true once used
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return true end end end return false end "
    # the loot of the open window: every slot
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return false end for i = n, 1, -1 do LootSlot(i) end return true end "
    # the player's auto-attack state (trtSwing, set by PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT): AttackTarget() toggles the swing, so trtswing() starts
    # it only when it is off; trtreach() starts it only once the target has stood within 9.9 yd (CheckInteractDistance 3) for a second, the follow or the
    # melee hold walking the lead the last yards in, so no swing is started out of reach. No swing is started on a target below a quarter of its health with no
    # target of its own: a fleeing unit clears its target and runs off inside the 9.9 yd (a Mercenary at 11 of 397, `target 3284 -> none`, the swing stopped,
    # and the restart 1.5 s later at 7.7 yd was `swing refused: range`, w1-20261116-033506 03:37:52-53)
    "function trtswing() if not trtSF then trtSF = CreateFrame('Frame') trtSF:RegisterEvent('PLAYER_ENTER_COMBAT') trtSF:RegisterEvent('PLAYER_LEAVE_COMBAT') "
    "trtSF:SetScript('OnEvent', function() trtSwing = (event == 'PLAYER_ENTER_COMBAT') end) end if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    "function trtreach() if UnitHealth('target') * 4 < (UnitHealthMax('target') or 0) and not UnitExists('targettarget') then trtIR = nil return end "
    "if CheckInteractDistance('target', 3) then trtIR = trtIR or GetTime() if GetTime() - trtIR >= 1 then trtswing() end else trtIR = nil end end "
    # the escort n as the lead's follow: selected, alive, followed (a tick; false = go on). With df the tick also defends him as the escort's
    # player does: when n fights, the lead takes his target (AssistUnit on the unit token), follows it and swings once in reach, until it is dead (the
    # health, never UnitIsDead), then follows n again. With fb, a defence that lasts fb seconds ends by one named FALLBACK `.aoedamage` (the lab
    # character's damage; the escort's fights are not the step's subject where fb is given). With ns the defence starts no swing: the client refuses
    # FollowUnit on a hostile, so a lead whose escort fights away from him never closes in, and trtreach's 9.9 yd swing is refused out of melee reach
    # (r2 i1-20261114-222415: five `swing refused: range` while Torek's outpost defenders fought him 10-25 yd off the lead).
    # The escort's guard (trtguard, every follow and fight tick): the hits on the escort trtEN are summed from the combat log, and at trtEG (30 % of his
    # health) the lab's FALLBACK blow (`.aoedamage 20000 40`, the player's valid targets only: the escort is friendly) ends the fight around him, at most
    # once in 5 s, because the lab character cannot hold an ambush off him (r1 i1-20261114-180453: the assassins killed Feero, `hp- 4484 0/532`)
    "function trtguard() if trtEN and (trtEH or 0) >= (trtEG or 99999) and GetTime() - (trtGA or 0) >= 5 then trtEH = 0 trtGA = GetTime() trtGN = (trtGN or 0) + 1 "
    "SendChatMessage('.aoedamage 20000 40', 'SAY') end end "
    "function trtkm(n, df, fb, ns) trtguard() if trtDf then if df and UnitExists('target') and UnitHealth('target') > 0 and UnitCanAttack('player', 'target') then "
    "if fb and not trtKA and GetTime() - trtDS > fb then trtKA = true SendChatMessage('.aoedamage 5000 30', 'SAY') end "
    "if not ns then trtreach() end FollowUnit('target') return false end trtDf = nil end "
    "if UnitName('target') ~= n then TargetByName(n, true) return false end if UnitHealth('target') <= 0 then return false end "
    "if df and UnitAffectingCombat('target') then AssistUnit('target') "
    "if UnitExists('target') and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 then "
    "trtDf = true trtIR = nil trtDS = GetTime() trtKA = nil trtDN = (trtDN or 0) + 1 FollowUnit('target') return false end TargetByName(n, true) end "
    "FollowUnit('target') return false end "
    # one tick of a fight: a hostile of the names as the target (picked by name, else the nearest enemy), within the client's range rng when given (4: 28 yd;
    # r1 i1-20261114-183329 picked a static Thistlefur Totemic far off the ambush), the swing started once in reach (trtreach); true when
    # `need` deaths of trtDW's names were counted since trtDB, or when none has been left for 4 ticks. After `aoe` seconds of the fight (nil: never) a
    # named FALLBACK `.aoedamage` ends it once (the lab character's damage is about 35 a second)
    "function trtft(names, need, aoe, rng) trtguard() local function ok() local n = UnitName('target') if not (UnitExists('target') and n and UnitCanAttack('player', 'target') "
    "and (not rng or CheckInteractDistance('target', rng)) "
    "and UnitHealth('target') > 0) then return false end for _, m in ipairs(names) do if n == m then return true end end return false end "
    "if not trtFS then trtFS = GetTime() end "
    "if aoe and not trtAoe and GetTime() - trtFS > aoe then trtAoe = true SendChatMessage('.aoedamage 5000 30', 'SAY') end "
    "if not ok() then trtIR = nil for _, n in ipairs(names) do TargetByName(n, true) if ok() then break end end end if not ok() then TargetNearestEnemy() end "
    "if ok() then trtNone = 0 trtNone1 = nil trtreach() return trtDT - trtDB >= need end "
    "ClearTarget() trtNone = (trtNone or 0) + 1 if trtNone == 1 then trtNone1 = GetTime() end return trtNone >= 4 or (trtDT - trtDB >= need and trtNone >= 1) end "
    # a unit by name found: selected and alive (a pick that finds nothing keeps the selection)
    "function trtfind(n) TargetByName(n, true) return UnitName('target') == n and UnitHealth('target') > 0 end "
    "trtNone = 0 trtNone1 = nil trtIR = nil trtFS = nil trtAoe = nil return 'br helpers'")


def sayread(tag, base, specs, spk=None, what="", wait=0.6):
    """The monster-say record: each (key, lo, hi) heard inside base + lo - 1 .. base + hi + 0.5 (the Lua clock against the runner's marks, which are
    up to 0.5 s late), the speakers of `spk` (key, name)."""
    parts = ["trtsayat('%s', %s, %g, %g)" % (k, base, lo - 1, hi + 0.5) for (k, lo, hi) in specs]
    parts += ["trtspk('%s', '%s')" % (k, esc(n)) for (k, n) in (spk or [])]
    return lread(tag, "return " + " .. ' ' .. ".join(parts), what, wait=wait)


def sayE(tag, key, quote):
    return E("br say%s=ok" % key, "lua", after=tag, before=tag + "e", mn=1, quote=quote)


def spkE(tag, key, quote):
    return E("br spk%s=ok" % key, "lua", after=tag, before=tag + "e", mn=1, quote=quote)


def nosayE(tag, key, quote):
    return E("br nosay%s=ok" % key, "lua", after=tag, before=tag + "e", mn=1, quote=quote)


def setup_esc(lead, name, gid, at, clears, cls, flags, text, sw, extra=None, pre=None, hop=None, near=True, rad=15):
    """The Setup: god mode, the clears (each a `.go xyz` and an `.aoedamage`), the hop to the subject (`.go creature` by default, else the `.go xyz` of `hop`), his premises
    and the AI class (cls None: only the reply is a premise, a unit with no AI of its own), the player again. flags None: no npc flags / faction premise."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_BR, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and the fight ticks"),
            lua(LUA_BR2, "the gossip frame, the order and count reads, the Affray's fight tick"),
            lua(LUA_BR3, "the Flare Gun, the objective counters, the opener casts"),
            lua("trtQT = nil return trtwatch()", "the monster-say record, the deaths and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    for (x, y, z, r, why) in clears:
        acts += [say(FLOOR.go(1, x, y, z, why), "FALLBACK, setup: %s" % why), w(1.5),
                 say(".aoedamage 5000 %d" % r, "FALLBACK, the trash: every hostile within %d yd dies (the player's valid targets only; the wire deaths are recorded)" % r), w(2)]
    acts += [say(hop or ".go creature %d" % gid, "FALLBACK, setup: the one hop to %s (no game_tele names the place)" % sw), w(8)]
    acts += list(pre or [])
    acts += here("sp", at[0], at[1], at[2], rad, "the place read after the hop: on %s's level, within reach" % name)
    acts += [pick(name, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtunit('%s', %s)" % (esc(name), "true" if near else "nil"), "%s: alive%s, out of combat" % (name, ", within 11 yd of %s" % lead if near else ""))
    if flags:
        acts += npc_info("ni", "his flags and faction before the accept")
    acts += aiinfo_read("ai", "the selected %s" % name)
    if extra:
        acts += extra[0]
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put %s on %s's level (|dz| < 3 yd) within %d yd (2D) of the spot (`.go creature` / `.go xyz`, `cre`); otherwise cannot judge" % (lead, name, rad)),
           unit_premise("v0", name, "the subject is at rest", near=near)]
    if flags:
        chk += [E("npcFlags: %s." % flags[1], "chat", after="ni", before="nie", mn=1, premise=True,
                  quote="at rest %s has npc flags %s (`w0510`, `cre`); otherwise an earlier run's event is not over (he is back after his respawn) and the card cannot be judged" % (name, flags[1])),
                E("Faction: %s." % flags[0], "chat", after="ni", before="nie", mn=1, premise=True,
                  quote="at rest %s has faction %s (`w0510`, `cre`); otherwise cannot judge" % (name, flags[0]))]
    if cls:
        chk += aiinfo_checks("ai", cls, name, "%s from his template today (ai_name ''), CreatureEventAI from the rows package" % cls[1][0])
    else:
        chk += [E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
                  quote="W2: the `.npc aiinfo` reply came (%s has no AI class of its own: gossip only; the reply is recorded in the chat log)" % name)]
    if extra:
        chk += extra[1]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def setup_lite(lead, clears, hop, at, rad, text, sw, mid=None):
    """A Setup for a card whose subject is no creature to pick: god mode, the clears, the hop (a `.go xyz`), the place read, the card's own GM lines (mid), the player again."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_BR, "the card's Lua helpers: the monster-say record, the quest log, the dialogs, the follow and the fight ticks"),
            lua(LUA_BR2, "the gossip frame, the order and count reads, the Affray's fight tick"),
            lua(LUA_BR3, "the Flare Gun, the objective counters, the opener casts"),
            lua("trtQT = nil return trtwatch()", "the monster-say record, the deaths and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    for (x, y, z, r, why) in clears:
        acts += [say(FLOOR.go(1, x, y, z, why), "FALLBACK, setup: %s" % why), w(1.5),
                 say(".aoedamage 5000 %d" % r, "FALLBACK, the trash: every hostile within %d yd dies (the player's valid targets only; the wire deaths are recorded)" % r), w(2)]
    acts += [say(hop, "FALLBACK, setup: the one hop to %s (no game_tele names the place)" % sw), w(8)]
    acts += here("sp", at[0], at[1], at[2], rad, "the place read after the hop: on the spot's level, within reach")
    chk = [here_check("sp", "same-level: the hop put %s on the spot's level (|dz| < 3 yd) within %d yd (2D) of the point (`.go xyz` on the server's floor); otherwise cannot judge" % (lead, rad))]
    if mid:
        acts += list(mid[0])
        chk += list(mid[1])
    acts += [clear_target(), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def moved_block(name, secs, dist, at):
    """The premise of every later step: the escort moves (the lead, who follows him, stands > dist yd from his spawn `secs` s after the accept)."""
    e, hp, g = GUARD[name]
    acts = [lua("if not trtReach0 then trtReach0 = trtreach trtreach = function() if trtSwing and UnitExists('target') and not UnitExists('targettarget') then "
                "AttackTarget() trtSwing = false trtIR = nil return end trtReach0() end end return 'br flee guard'",
                "the defence's swing stops while its target flees (a fleeing unit targets no one: wire `target 3385 -> none`, then `swing refused: range`, i1-20261115-203105), "
                "and starts again once the unit has turned back and stood in reach for 1 s"),
            lua("trtDf = nil trtDN = 0 return 'br defence armed'", "the follow tick's defence starts clean: no earlier target, no count"),
            lua("trtEN = '%s' trtEG = %d trtEH = 0 trtGA = nil trtGN = 0 return 'br guard armed'" % (esc(name), g),
                "the escort's guard: the hits on %s are summed, and at %d (30 %% of his %d) a FALLBACK `.aoedamage 20000 40` ends the fight around him, "
                "at most once in 5 s (the lab character cannot hold an ambush off him)" % (name, g, hp)),
            until("trtkm('%s', false) return GetTime() - trtAcc >= %d" % (esc(name), secs), every=1, mx=secs + 40, mk="p0",
                  c="the lead follows %s (FollowUnit, a player's) to %d s after the accept" % (name, secs))]
    acts += from_point("pm", at[0], at[1], "the escort has left his spawn: the lead, following, stands away from it")
    acts += [lua("trtMoved = trtD ~= nil and trtD > %d return 'br moved=' .. tostring(trtMoved)" % dist,
                 "the escort moved if the lead, who follows him, is more than %d yd from the spawn" % dist)]
    acts += lread("mv", "return 'br moved=' .. tostring(trtMoved)", "the premise of the step and of every later one: %s walks the path" % name)
    return acts


def moved_premise(name):
    return E("br moved=true", "lua", after="mv", before="mve", mn=1, premise=True,
             quote="the escort moves: the lead, who follows %s, stands away from his spawn after the accept; otherwise he stands and the step cannot be judged" % name)


def fight_acts(tag, names, need, aoe, why, rng=4):
    """A fight as a player plays it: melee hold, the swing started once per target, `need` deaths (cumulative since the card's baseline) or none left;
    the tag's mark is the last death (the chat event's clock, else the first empty tick). A target is picked within the client's range rng (4: 28 yd),
    and the lead turns to it on every tick (the facing rule)."""
    nm = "{" + ", ".join("'%s'" % esc(n) for n in names) + "}"
    return [lua("trtFS = nil trtAoe = nil trtNone = 0 trtNone1 = nil trtIR = nil return 'br fight armed'", "the fight tick starts clean"),
            A({"melee": True}, "the lead holds melee with the unit he has selected, as a player does: turned to it and within reach"),
            until("return trtft(%s, %d, %s, %s)" % (nm, need, aoe if aoe else "nil", rng if rng else "nil"), every=0.5, mx=720, mk=tag, face=True,
                  c="%s; a FALLBACK `.aoedamage` ends it once if it lasts %s s (the lab character's damage), at most 360 s" % (why, aoe or "never")),
            lua("trt%s = trtLD or trtNone1 or GetTime() return 'br %s clock'" % (tag.upper(), tag), "the clock of the last death: the chat line's event, else the first empty tick"),
            A({"melee": False}, "the lead lets the melee go and stops swinging before he follows again")]


def deaths_arm(names):
    """The hostile deaths counted from here: the names, a fresh baseline."""
    return lua("trtDW = { %s } trtDB = trtDT return 'br deaths armed'" % ", ".join("'%s'" % esc(n) for n in names),
               "the death count starts here: the names of this step's hostiles, a fresh baseline")


def follow_until(name, cond, tag, why, df=False, mx=200, fb=None, ns=False):
    """The follow tick until cond; a defending follow (df) turns to the target on every tick (the facing rule: r1 i3-20261114-183202 had a swing refused
    "facing" in a defence); ns: the defence selects and faces but starts no swing (see trtkm)."""
    return until("trtkm('%s', %s, %s, %s) return %s" % (esc(name), "true" if df else "false", fb if fb else "nil", "true" if ns else "nil", cond),
                 every=0.5, mx=mx, mk=tag, c=why, face=df)

def esc_read(tag, name):
    """The premise read of a step after a fight: the escort's quest has not failed (the quest log's event) and he is not dead (the guard's own count is
    recorded with it)."""
    return lread(tag, "return 'br esc=' .. (trtQF and 'failed' or 'on') .. ' guard=' .. tostring(trtGN or 0)",
                 "the premise: %s's escort is on (the quest log has not failed it); the guard's FALLBACK blows so far are recorded" % name)


def esc_premise(tag, name):
    return E("br esc=on", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s's escort is still on at the step's start (the quest log has not read it failed); otherwise he died or was lost in a step before "
                   "and this step cannot be judged" % name)


def esc_alive(step_mark, name, before):
    e = GUARD[name][0]
    return F("hp- %d 0/" % e, "wire", after=step_mark, before=before,
             quote="%s survives the step's fight: no wire `hp- %d 0/` from the step's start to its last read (the lead defends him, the guard's FALLBACK blow at "
                   "30 %% of his health)" % (name, e))


# ---------------------------------------------------------------------------------------------------------------------------------------- shared pieces
LUA_BR2 = (
    # the gossip frame (the options give two values each: the text and the kind; the page text is recorded in every read), the turn-in by the quest's title,
    # the objective line of a quest by a word of its text, the order / count / time reads of the monster-say record, and the Affray's fight tick
    "function trtgossip() local o = { GetGossipOptions() } local s = '' for i = 1, table.getn(o), 2 do s = s .. '[' .. tostring(o[i]) .. ']' end "
    "return 'br gossip n=' .. (table.getn(o) / 2) .. ' opts=' .. s .. ' text=' .. tostring(GetGossipText()) end "
    "function trtgsel(t) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do if string.find(tostring(o[i]), t, 1, true) then "
    "SelectGossipOption((i + 1) / 2) return true end end return false end "
    "function trtturnin(t) if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then local c = GetNumQuestChoices() GetQuestReward(c > 0 and 1 or 0) return 'rewarded' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumActiveQuests() do "
    "if string.find(tostring(GetActiveTitle(i)), t, 1, true) then SelectActiveQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipActiveQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipActiveQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    "function trtobj(t, w) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "for j = 1, GetNumQuestLeaderBoards() do local d = GetQuestLogLeaderBoard(j) if d and string.find(d, w, 1, true) then local _, _, h = string.find(d, '(%d+)/') "
    "return 'br obj ' .. w .. '=' .. tostring(h) end end return 'br obj ' .. w .. '=nolines' end end return 'br obj ' .. w .. '=noquest' end "
    "function trtord(a, b) local x = trtSay[a] local y = trtSay[b] if x and y and x <= y then return 'br ord' .. a .. '<' .. b .. '=ok' end return 'br ord' .. a .. '<' .. b .. '=off' end "
    "function trtyes(k) return 'br heard' .. k .. '=' .. ((trtCnt[k] or 0) > 0 and 'yes' or 'no') end "
    "function trtnth(k, n, b, lo, hi) local l = trtLst[k] if not (l and l[n]) then return 'br nth' .. k .. '#' .. n .. '=none' end local d = l[n] - b "
    "if d >= lo and d <= hi then return 'br nth' .. k .. '#' .. n .. '=ok dt=' .. string.format('%.1f', d) end return 'br nth' .. k .. '#' .. n .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtgap(k, i, lo, hi) local l = trtLst[k] if not (l and l[i] and l[i - 1]) then return 'br gap' .. k .. '#' .. i .. '=none' end local d = l[i] - l[i - 1] "
    "if d >= lo and d <= hi then return 'br gap' .. k .. '#' .. i .. '=ok dt=' .. string.format('%.1f', d) end return 'br gap' .. k .. '#' .. i .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtpil(b, lo, hi) local n = 0 for _, t in ipairs(trtPL) do local d = t - b if d >= lo and d <= hi then n = n + 1 end end return 'br pilot=' .. n end "
    "function trtdies(need) local n = trtDT - trtDB if n >= need then return 'br dies>=' .. need .. ' n=' .. n end return 'br dies<' .. need .. ' n=' .. n end "
    # the Affray's tick: the hostile challenger is the target and is fought once in reach; a challenger that lives 20 s after its 125 ends by one named
    # FALLBACK `.aoedamage 2000` (the lead's valid targets only), at most once per 125; true at `need` deaths
    "function trtfa(nm, need) if trtDT - trtDB >= need then return true end local c = trtCnt['125'] or 0 "
    "if c > (trtC125 or 0) then trtC125 = c trtT125 = GetTime() trtFB = nil end "
    "if trtT125 and not trtFB and GetTime() - trtT125 > 20 and (trtDT - trtDB) < c then trtFB = true trtFBn = (trtFBn or 0) + 1 SendChatMessage('.aoedamage 2000 30', 'SAY') end "
    "local function ok() local n = UnitName('target') return UnitExists('target') and n and UnitCanAttack('player', 'target') and UnitHealth('target') > 0 and string.find(n, nm, 1, true) end "
    "if not ok() then trtIR = nil TargetNearestEnemy() end if ok() then trtreach() else ClearTarget() end return false end "
    "return 'br helpers2'")


def fight_to(tag, names, need, aoe, why, mx=720, rng=4):
    """A fight as a player plays it until `need` deaths of trtDW's names (cumulative since the baseline): melee hold, the swing started once in reach per target,
    one named FALLBACK `.aoedamage` after `aoe` s of the fight (nil: never). The tag's mark is the last death; trt<TAG> is its clock."""
    nm = "{" + ", ".join("'%s'" % esc(n) for n in names) + "}"
    return [lua("trtFS = nil trtAoe = nil trtNone = 0 trtNone1 = nil trtIR = nil return 'br fight armed'", "the fight tick starts clean"),
            A({"melee": True}, "the lead holds melee with the unit he has selected, as a player does: turned to it and within reach"),
            until("trtft(%s, %d, %s, %s) return trtDT - trtDB >= %d" % (nm, need, aoe if aoe else "nil", rng if rng else "nil", need), every=0.5, mx=mx, mk=tag, face=True,
                  c="%s; a FALLBACK `.aoedamage` ends it once if it lasts %s s (the lab character's damage), at most %d s" % (why, aoe or "never", mx // 2)),
            lua("trt%s = trtLD or GetTime() return 'br %s clock'" % (tag.upper(), tag), "the clock of the last death: the chat line's event, else the tick"),
            A({"melee": False}, "the lead lets the melee go and stops swinging")]


def hop_acts(gid, why):
    """A hop to a creature by its database guid with GM on, then the player again; 2 s more before any `seen` / `gone` (a GM is sent what a player is not)."""
    return [say(".gm on", "FALLBACK, a GM hop: %s" % why), w(1), say(".go creature %d" % gid, "FALLBACK, a GM hop: %s (the walk is not the subject)" % why), w(8),
            clear_target(), w(0.5)] + list(GM_OFF) + [w(2)]


def accept_br(lead, name, gid, qid, qt, row, says=(), fac=None, more=(), extra_acts=(), hold=4):
    """The accept by the giver's own dialog (`.quest add` passes no giver, so no hook): the click, the dialog's Accept (mark acc, the clock trtAcc), the quest as the
    client and the server hold it, then with `fac` = (faction, flags) his npc info one second after the accept, and the say record of `says` (key, lo, hi, quote)."""
    acts = [lua("trtAcc = nil trtQT = '%s' return trtwatch()" % esc(qt), "the record is armed afresh at the accept; the quest log's event watches %d" % qid),
            pick(name, every=0.5, mx=16), w(0.5), click(gid, "the player's click on %s opens his dialog" % name), w(1)]
    acts += lread("dm", "return trtdlg()", "a record, not judged: the dialog's quest title (an unverified read of benilla's quest frames)")
    acts += [until("local r = trtaccept('%s') if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'" % esc(qt), every=2, mx=10, mk="acc",
                   c="the player presses Accept on %d \"%s\" (the clock trtAcc is the accept)" % (qid, qt)), w(0.5), hold_until("trtAcc", 1)]
    if fac:
        acts += npc_info("f1", "at the accept + 1 s: his npc flags and faction (GM mode stays off: the command asks the account's level)")
    acts += lread("ap", "return trtAcc and 'br accept=pressed' or 'br accept=none'", "the accept was pressed on the dialog (the flow, not the dialog's text)")
    acts += lread("qa", "return trtq('%s')" % esc(qt), "the quest log's %d after the accept" % qid)
    acts += status_read("qs", qid, "the quest as the server holds it after the accept (INCOMPLETE)")
    acts += list(extra_acts)
    acts += [hold_until("trtAcc", hold)]
    if says:
        acts += sayread("sy", "trtAcc", [(k, lo, hi) for (k, lo, hi, q) in says], None, "%s: the texts in the monster-say record inside their windows (benilla, unverified)" % row)
    acts += [mark("ae")]
    chk = [E("br accept=pressed", "lua", after="ap", before="ape", mn=1, premise=True,
             quote="the dialog opened on the click and its Accept was pressed (the flow's own read; the title is benilla's and only recorded); otherwise the accept was not played and "
                   "the step cannot be judged"),
           E("br q=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="%d is in the quest log and neither complete nor failed after the accept; otherwise the accept did not happen" % qid),
           E("Quest ID: %d - [INCOMPLETE]" % qid, "chat", after="qs", before="qse", mn=1,
             quote="the server holds %d as INCOMPLETE after the accept (`.quest status`, `Commands.cpp:4276`; an event quest has no objective count, open check 6.8)" % qid)]
    if fac:
        chk += [E("Faction: %s." % fac[0], "chat", after="f1", before="f1e", mn=1,
                  quote="%s: at the accept he takes faction %s (the module's hook); `.npc info` at the accept + 1 s says \"Faction: %s.\"" % (row, fac[0], fac[0])),
                E("npcFlags: %s." % fac[1], "chat", after="f1", before="f1e", mn=1,
                  quote="%s: and his npc flags go to %s, so there is no second accept while he walks (`esc:517`): \"npcFlags: %s.\"" % (row, fac[1], fac[1]))]
    chk += [sayE("sy", k, q) for (k, lo, hi, q) in says]
    chk += list(more)
    return Step("Accept", "%s accepts %d through %s's dialog (%s)" % (lead, qid, name, row), acts, chk, timeout=90)


def turnin_step(lead, name, gid, qid, qt, row, hop=None):
    """The turn-in by the giver's dialog (the click, Complete, the reward); the server's state after (Rewarded: Yes) and the log's absence."""
    acts = []
    if hop:
        acts += hop_acts(hop, "%s" % name)
    acts += lread("tq", "return trtq('%s')" % esc(qt), "the premise: %d is complete in the log before the turn-in" % qid)
    acts += [pick(name, every=0.5, mx=16), w(0.5), click(gid, "the player's click on %s opens his dialog" % name), w(1),
             until("return trtturnin('%s') == 'rewarded'" % esc(qt), every=2, mx=10, mk="tn",
                   c="the player completes %d \"%s\" in the dialog and takes the reward (the dialog's frames are benilla's, unverified)" % (qid, qt)), w(2)]
    acts += lread("tl", "return trtq('%s')" % esc(qt), "the quest log after the turn-in")
    acts += status_read("ts", qid, "the quest as the server holds it after the turn-in (Rewarded: Yes)")
    chk = [E("br q=complete", "lua", after="tq", before="tqe", mn=1, premise=True,
             quote="%d is complete in the log before the turn-in; otherwise the event did not end in the steps before and this step cannot be judged" % qid),
           E("br q=absent", "lua", after="tl", before="tle", mn=1,
             quote="%s: the turn-in takes %d out of the quest log (core)" % (row, qid)),
           E("Rewarded: Yes", "chat", after="ts", before="tse", mn=1,
             quote="%s: and the server holds %d as rewarded (`.quest status`, `Commands.cpp:4276`)" % (row, qid))]
    return Step("Turn-in", "%s turns in %d at %s (%s)" % (lead, qid, name, row), acts, chk, timeout=120)


def hdr_world(lead_line, covers_line):
    return (
        "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-the-barrens loaded: the module's scripted AI, quest hooks, gossip and area trigger) and on a rows "
        "world (rows run: i3 / w1, the module not loaded: the rows package of the module, R1 of the SHEET, is applied (updates 20261118190000, 20261118200000, 20261118240000, 20261118250000, in `depends`) and the module fix (fork/1181dev accf0cf32, build d15bd65f on i1 / i2 / w2) is live, so every step is judged on both modes; a world on the old module or without the rows goes red there). "
        "A ms delay runs one tick late on the rows, so a window that hangs on one (the escorts' ends, the shredder's lines, Fizzule's 120 s, the Affray's and Counterattack's timers) is widened at its end by one world tick (100 ms). The world picks the mode; the card neither cleans nor switches it, and the Setup records the "
        "unit's AI class as the world proof (W2). " + lead_line + " God mode keeps the lead alive. Quote keys: tb = modules/mod-zone-the-barrens/src/the_barrens.cpp, "
        "esc = src/game/AI/ScriptedEscortAI.cpp, w0510 = sql/database_updates/world/20260510092659_world.sql, cre = sql/base/tw_world_creature.sql, swp = "
        "sql/base/tw_world_script_waypoint.sql, mp = sql/database_updates/world/20261020143700_world.sql; the rows of the SHEET (W, GI, SH, AF, CA, FZ, MP, PO, DR, JO, FI, RS, D) are "
        "cited in the quotes. " + covers_line + " Setup is the shortest legal way to the subject: god mode, the clears where the card says so, one hop, the premises and the AI "
        "read; the accept, the follow, the fights, the click, the item use and the loot are a player's, GM off. A quest's server state is read by `.quest status` (never "
        "`.quest complete` as a premise), the client's quest log beside it; the dialog and gossip frames, the monster texts and their speakers and the wire forms of objects "
        "are unverified until a first run, and a gossip page is read tolerantly (a substring; the page text is recorded in every read: a menu whose npc_text row is missing "
        "shows the client's fallback page). A spawn or a despawn is read after `.gm off` and at least 2 s (a GM is sent what a player is not). The monster-say record keeps the "
        "Lua clock: a say window is read against the clock of its mark, one second early to cover the runner's late marks; a chat forbid has a `.gps` reply inside its window. "
        "Every window hangs on a mark set inside its own step; a window that opens at a mark + N opens at the mark and its lower bound is not judged. "
        "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")


H_ORKO = "Lead faction: Orko (Horde): %s"
H_ROGO = "Lead faction: Rogo (Horde, Rogue): %s"
SETUP_WHY = "the fixed cost of a run: the clears the card names, one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"


# ---------------------------------------------------------------------------------------------------------------------------------------- more shared pieces
LUA_BR3 = (
    # the Flare Gun (item 8051): one use per tick when its cooldown is over, trtFL counts the uses; the objective counter as a number; one cast per tick until the counter is up
    "function trtflare() if (trtFL or 0) >= 2 then return true end if GetTime() - (trtFLT or 0) < 3 then return false end "
    "for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:8051:', 1, true) then "
    "local st = GetContainerItemCooldown(b, s) if (st or 0) == 0 then UseContainerItem(b, s) trtFL = (trtFL or 0) + 1 trtFLT = GetTime() end return (trtFL or 0) >= 2 end end end return false end "
    "function trtobjn(t, w) local r = trtobj(t, w) local _, _, n = string.find(r, '=(%d+)$') return tonumber(n) or 0 end "
    "function trtcast(sp, t, w, need) if trtobjn(t, w) >= need then return true end CastSpellByName(sp) return false end "
    "return 'br helpers3'")

ORDER = ["br-gilthares-lost", "br-gilthares", "br-shredder", "br-affray", "br-counterattack", "br-fizzule", "br-mission", "br-polly", "br-principal", "br-sarilus", "br-jorn", "br-fissure",
         "br-stalker", "br-counterattack-talk"]
ORDER_NOTE = ("ORDER on one world: " + ", ".join(ORDER) + ". Why: br-gilthares-lost ends by respawning Gilthares, which br-gilthares then escorts (413 s respawn; its Setup waits for him, "
              "at most 500 s); br-counterattack runs before br-counterattack-talk, which starts the same 20 min event and so runs last of the world's day; br-fizzule and br-mission share the "
              "tower's ground but not a subject; br-principal clears around the pool and not Sarilus, who br-sarilus kills after it.")


def fight_to(tag, names, need, aoe, why, mx=720, rng=4, gate=None, done=None):
    """A fight as a player plays it until `need` deaths of trtDW's names (cumulative since the baseline): melee hold, the swing started once in reach per target,
    one named FALLBACK `.aoedamage` after `aoe` s of the fight (nil: never). The tag's mark is the last death; trt<TAG> is its clock. `gate`: a Lua condition; false ends the loop at once
    (the event did not start: a rows world has no event). `done`: a Lua condition that ends the fight instead of the count (a text heard, the lead's own kills)."""
    nm = "{" + ", ".join("'%s'" % esc(n) for n in names) + "}"
    g = ("if not (%s) then return true end " % gate) if gate else ""
    end = done if done else "trtDT - trtDB >= %d" % need
    return [lua("trtFS = nil trtAoe = nil trtNone = 0 trtNone1 = nil trtIR = nil return 'br fight armed'", "the fight tick starts clean"),
            A({"melee": True}, "the lead holds melee with the unit he has selected, as a player does: turned to it and within reach"),
            until("%strtft(%s, %d, %s, %s) return %s" % (g, nm, need, aoe if aoe else "nil", rng if rng else "nil", end), every=0.5, mx=mx, mk=tag, face=True,
                  c="%s; a FALLBACK `.aoedamage` ends it once if it lasts %s s (the lab character's damage), at most %d s" % (why, aoe or "never", mx // 2)),
            lua("trt%s = trtLD or GetTime() return 'br %s clock'" % (tag.upper(), tag), "the clock of the last death: the chat line's event, else the tick"),
            A({"melee": False}, "the lead lets the melee go and stops swinging")]


def loot_acts(click_act, cond, what, mk="lt"):
    """The player's loot: the switch `autoLootDefault` on (a row is taken as the window opens), the click, the loot tick until `cond`, the window closed, the switch off."""
    return [lua("CloseLoot() SetCVar('autoLootDefault', '1') return 'autoloot on'", "the player's shift-click loot (each row is taken as the window opens)"),
            click_act, w(1.5),
            until("trtloot() if %s then trtLT = GetTime() return true end return false" % cond, every=1, mx=14, mk=mk, c=what),
            lua("trtLT = trtLT or GetTime() CloseLoot() SetCVar('autoLootDefault', '0') return 'autoloot off'", "the window closed and the switch off again"), w(2)]


def tower_hop(cmd, why, stealth=True):
    """A hop while a GM (combat ends, no unit attacks a GM), Stealth cast there (stealth), then the player again and 2.5 s before the next act (a GM is sent what a player is not)."""
    st = [lua("CastSpellByName('Stealth') return 'br stealth cast'", "the Rogue's own Stealth, cast where he stands"), w(2)] if stealth else []
    return [say(".gm on", "FALLBACK, a GM hop: %s" % why), w(1), say(cmd, "FALLBACK, a GM hop: %s (the walk is not the subject)" % why), w(7)] + st \
        + [clear_target(), w(0.5)] + list(GM_OFF) + [w(1.5)]


def behind(x, y, o, d=3.0):
    """The point d yd behind a unit that stands at x, y facing o."""
    return (x - d * math.cos(o), y - d * math.sin(o))


# ---------------------------------------------------------------------------------------------------------------------------------------- br-counterattack
CA_F = (-291.0, -1895.0)
# the listen spot for Krom'zar's coming: 215 is a say (25 yd) by the last phase-2 Axe Thrower at (-301.6, -1916.3) (`tb:869-898`, wire `seen 9458 ... at -301.6 -1916.3`);
# r2 heard none from CA_F's fight (the lead at -292.2, -1890.2, 27.7 yd off, i1-20261115-235049 `br say215=none`). The spot is 10 yd from the sayer.
CA_L = (-298.0, -1907.0)
# the off-position place (SHEET 8.2 item 4): the module summons four kolkars and four guards within 20 yd of (-207.98, -1925.86) (`tb:829-837`, `tb:856-867`);
# the lead stands 20 yd west of its centre, 88 yd from Regthar's rise (the leg's floor sampled: off the rise 100.4 -> 91.9 in 15 yd, then flat at about 93)
CA_OFF = (-228.0, -1932.0)
# the deaths and the says in the client's combat log: the 1.12 death-log range raised where the client has the setting (a missing setting is recorded)
LOG_RANGE = ("local r = {} for _, c in ipairs({ 'CombatDeathLogRange', 'CombatLogRangeCreature' }) do pcall(SetCVar, c, '200') local ok, v = pcall(GetCVar, c) "
             "table.insert(r, c .. '=' .. tostring(ok and v)) end return 'br logrange ' .. table.concat(r, ' ')")
KOLKAR = ["Kolkar Invader", "Kolkar Stormseer"]
SEEN_KOLKAR = dict(any_=["seen 9523 "])
GUARD_NOTE = "the event's units are the module's summons: the Setup clears nothing (the line of the guards is the event's own)"


def ca_setup(extra=None):
    """Both counterattack cards' Setup. Its premise: no event is on (another card's accept or gossip on the same world starts it: r2's talk card selected while
    br-counterattack's event ran on w2, and br-counterattack accepted while the talk card's ran on w1, so 211 was not said at either)."""
    acts, chk = (list(extra[0]), list(extra[1])) if extra else ([], [])
    chk.append(F("seen 9524 ", "wire", any_=["seen 9523 ", "seen 9457 ", "seen 9458 "], after="s0", before="su", premise=True,
                 quote="at rest the line holds no kolkar and no guard, alive or a corpse: no wire `seen 9524` / `9523` / `9457` / `9458` in the Setup; otherwise an "
                       "earlier run's event is on (the accept or the gossip starts it; it ends 30 s after Krom'zar) and the card cannot be judged"))
    return setup_esc("One", REG, REG_G, REG_AT, [], CLS["reg"], ("125", "3"), "Setup: god mode, one hop to Regthar, his flags and faction before the accept and his AI class read (W2)",
                     "Regthar at the Crossroads' watch", extra=(acts, chk))


def card_counterattack():
    S = step_marks(["Accept", "Fight", "Banner", "End", "Turn-in"])
    setup = ca_setup()
    accept = accept_br("One", REG, REG_G, Q_CA, QT_CA, "CA1",
                       says=[("211", 0, 3, "CA1: at the accept Regthar says 211 (\"Beware, $N! Look to the west!\", `tb:899-913`; benilla's text and speaker unverified): in the record in acc..acc+3; both modes")],
                       extra_acts=[deaths_arm(KOLKAR), lua("trtGO = nil return 'br ca armed'", "the event's flag starts clean"),
                                   lua(LOG_RANGE, "the client's combat-log range for deaths raised to 200 yd where the setting exists (the line's far slots are 95 yd from the fight spot); recorded")], hold=11,
                       more=[F("seen 9524 ", "wire", any_=["seen 9523 ", "seen 9457 ", "seen 9458 "], after=S["Accept"], before="acc", without=[" hp 0/"],
                               quote="at rest the line holds no kolkar and no guard: no wire `seen 9524` / `9523` / `9457` / `9458` from the step's start to the accept (the event summons them)"),
                             E("seen 9524 ", "wire", any_=["seen 9523 "], after="acc", within=10.1, mn=12, without=[" hp 0/"],
                               quote="CA2: the accept starts the event: 12 kolkar slots (Invaders 9524 and Stormseers 9523, `tb:815-839`): at least twelve wire `seen 9524 ` / `seen 9523 ` in acc..acc+10.1 (a ms delay runs one tick late on the rows); D12"),
                             E("seen 9457 ", "wire", any_=["seen 9458 "], after="acc", within=10.1, mn=5, without=[" hp 0/"],
                               quote="CA3: and five guards walk to the line (4 Defenders 9457, 1 Axe Thrower 9458, `tb:840-868`): at least five wire `seen 9457 ` / `seen 9458 ` in acc..acc+10.1 (a ms delay runs one tick late on the rows); D12")])

    # Fight: first the off-position kolkars east of the road (the lead's own kills there, SHEET 8.2 item 4), then the line's north end: the fight until
    # Lanti'gah's 214, the death count then; the fight until Krom'zar's 218, the count then.
    acts = lread("gp", "trtGO = (trtCnt['211'] or 0) > 0 return trtyes('211')", "the premise: the event started (211 was said at the accept)")
    acts += [walk(CA_OFF[0], CA_OFF[1], "the lead runs east off Regthar's rise to the off-position kolkars, 88 yd (one leg)")]
    acts += from_point("od", CA_OFF[0], CA_OFF[1], "the lead stands at the off-position place")
    acts += fallback_go(FLOOR.go(1, CA_OFF[0], CA_OFF[1], 93.6, "the off-position place, 20 yd west of its centre"), "not trtD or trtD > 15", "ogo",
                        "the walk did not bring the lead to the off-position place (a blocked leg): the place by `.go xyz`, then the player again")
    acts += [lua("trtSL0 = trtSL return 'br off armed'", "the lead's own kills are counted from here")]
    acts += fight_to("off", KOLKAR, 0, 60, "CA6 (item 4): the lead kills the off-position kolkars around him as a player does, until four of his own \"You have slain\" lines, "
                     "or one and none left within 28 yd", mx=480, gate="trtGO", done="trtSL - trtSL0 >= 4 or (trtSL - trtSL0 >= 1 and (trtNone or 0) >= 4)")
    acts += lread("ok", "trtOFF = trtSL - trtSL0 trtDB = trtDB + trtOFF return 'br off=' .. (trtOFF >= 1 and 'ok' or 'none') .. ' slain=' .. trtOFF .. ' ' .. trtyes('214')",
                  "CA6 (item 4): the lead's own off-position kills are taken out of the count (the baseline moves by them); recorded with whether 214 was yelled already")
    acts += [walk(CA_F[0], CA_F[1], "the lead walks west to the line's north end, 73 yd on flat ground (one leg), 18 yd from Lanti'gah")]
    acts += from_point("fd", CA_F[0], CA_F[1], "the lead stands at the fight spot")
    acts += fallback_go(FLOOR.go(1, CA_F[0], CA_F[1], 91.8, "the fight spot at the line's north end, 18 yd from Lanti'gah"), "not trtD or trtD > 12", "fgo",
                        "the walk did not bring the lead to the spot (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += fight_to("k10", KOLKAR, 10, 90, "CA6: the lead fights the kolkars at the line as a player does until Lanti'gah yells 214", mx=1200, gate="trtGO", done="trtSay['214'] ~= nil")
    acts += [lua("trtK10 = trtSay['214'] or trtK10 return 'br k10 clock'", "the clock of 214's first hearing")]
    acts += [hold_until("trtK10", 2, mk="k10h")]
    acts += lread("y10", "return trtyes('214') .. ' ' .. trtdies(10)",
                  "CA6: 214 heard; the kolkar deaths in the log at 214 + 2 s, the lead's off-position kills taken out (the yell is sent before the tenth death's update reaches the client)")
    # Phase 2 needs ten more deaths of the 12 slot kolkars (`tb:955-1000`), which stand at their slots 20-60 yd north of the guards (`tb:741-760`), while only one
    # defender at a time is sent at an Invader every 10 s (`tb:1083-1087`) and the defenders lose: held within 11 yd of the listen spot the lead killed three in
    # 10 min and the count stopped at 15 (i2-20261116-033432) and 18 (i3-20261116-031320), no Krom'zar. So the lead hunts the line as in phase 1 until two short
    # of twenty, then waits for the last two at the listen spot within the say's range of the phase-2 sayer.
    acts += fight_to("kh", KOLKAR, 18, 90, "CA7: the lead fights the kolkars along the line as a player does until two short of twenty deaths (or Krom'zar's 218 already)", mx=1200,
                     gate="trtGO", done="trtSay['218'] ~= nil or trtDT - trtDB >= 18")
    acts += lread("y18", "return trtdies(18) .. ' ' .. trtyes('218')", "a record, not judged: the deaths counted when the lead leaves the hunt for the listen spot")
    acts += [walk(CA_L[0], CA_L[1], "the lead walks back along the line to the guards' middle, 10 yd from the phase-2 sayer's slot (215 is a say: 25 yd)")]
    acts += from_point("ld", CA_L[0], CA_L[1], "the lead stands at the listen spot")
    acts += fallback_go(FLOOR.go(1, CA_L[0], CA_L[1], 91.8, "the listen spot in the line's middle, 10 yd from the phase-2 sayer's slot"), "not trtD or trtD > 8", "lgo",
                        "the walk did not bring the lead to the listen spot (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += fight_to("kz", KOLKAR, 20, 90, "CA7: and until Krom'zar comes with his yell 218, the lead's targets within 11 yd so he stays within the say's 25 yd", mx=1200, gate="trtGO",
                     done="trtSay['218'] ~= nil", rng=2)
    acts += [lua("trtKZ = trtSay['218'] or trtKZ return 'br kz clock'", "the clock of 218's first hearing")]
    acts += [hold_until("trtKZ", 2, mk="kz2")] + lread("n20", "return trtdies(20)", "CA7: the kolkar deaths in the log at 218 + 2 s, the lead's off-position kills taken out")
    acts += [hold_until("trtKZ", 6, mk="kz6")]
    acts += sayread("y20", "trtKZ", [("218", 0, 6), ("215", -3, 5)], None, "CA7: 218 (Krom'zar's yell) and 215 (a phase-2 guard) around Krom'zar's coming")
    acts += lread("kr", "return trtyes('213') .. ' ' .. trtn('212') .. ' ' .. trtn('216') .. ' ' .. trtn('217') .. ' fallback=' .. tostring(trtAoe)", "CA15: the emote 213 heard; CA5, CA17: the lines 212, 216, 217 recorded; the last fight's FALLBACK recorded")
    fix4 = ("the fixed module (SHEET 8.2 item 4: only the 12 slot kolkars count, once per phase): the off-position kolkars are counted nowhere, the lead's own kills there "
            "among them, which this count leaves out, so the yell comes with the slot kolkars' deaths in the log")
    chk = [E("br heard211=yes", "lua", after="gp", before="gpe", mn=1, premise=True, quote="the event started at the accept (211 was said); otherwise there is no fight to judge"),
           E("br off=ok", "lua", after="ok", before="oke", mn=1,
             quote="CA6 (item 4's place): the module summons four kolkars off the line, within 20 yd of (-207.98, -1925.86) (`tb:829-837`), and the lead kills at least one of them "
                   "(his own \"You have slain Kolkar ...!\" line); D12"),
           E("br heard214=yes", "lua", after="y10", before="y10e", mn=1, quote="CA6: Lanti'gah yells 214 (\"Half way there...\", `tb:975-980`; benilla's text unverified) during the fight; D12"),
           E("br dies>=10", "lua", after="y10", before="y10e", mn=1,
             quote="CA6, " + fix4 + ": at 214 + 2 s at least ten \"Kolkar Invader dies.\" / \"Kolkar Stormseer dies.\" lines are counted since the accept, the lead's off-position kills "
                   "taken out (the tenth slot kolkar's death yells 214, `tb:955-980`); D12"),
           E("seen 9456 ", "wire", after="k10", before="y20e", mn=1, without=[" hp 0/"],
             quote="CA7: Krom'zar 9456 is summoned with two Invaders at (-288.3, -1852.8, 92.5) (`tb:981-1019`, `tb:869-898`): a wire `seen 9456 ` after 214; D12"),
           E("br dies>=20", "lua", after="n20", before="n20e", mn=1,
             quote="CA7, " + fix4 + ": at 218 + 2 s at least twenty kolkar deaths are counted since the accept, the lead's off-position kills taken out (`tb:981-1019`); D12"),
           sayE("y20", "218", "CA7: Krom'zar yells 218 (\"The Kolkar are the strongest!\", `tb:981-1019`): heard, the clock kz; D12"),
           sayE("y20", "215", "CA7: and one of the eight phase-2 guards says 215 (\"Defend the bunkers!\") in kz-3..kz+5; D12"),
           E("br heard213=yes", "lua", after="kr", before="kre", mn=1,
             quote="CA15: a Kolkar Invader charges (the beyond-12-yd Charge 6268 with the text emote 213, \"Kolkar Invader charges!\", `tb:1147-1235`): the emote is in the record; D14: rows have their own rows (Rushing Charge on aggro)"),
           E("spell 10277 by 9458", "wire", after=S["Fight"], before="kre", mn=1,
             quote="CA17: a Horde Axe Thrower throws (Throw 10277 every second, `tb:1236-1272`): a wire `spell 10277 by 9458` in the step; D15: rows give it AggressorAI, melee only"),
           EYES("kz", "CA7: the line at Krom'zar's coming, his formation in view (a shot)")]
    s_fight = Step("Fight", "Orko kills off-position kolkars east of the road, then fights at the line: Lanti'gah yells 214 at the tenth slot kolkar's death, Krom'zar comes at the twentieth "
                   "with his yell (CA6, CA7, CA15, CA17)", acts, chk, timeout=1800)

    # Banner: kill Krom'zar; the banner appears, Lanti'gah yells 219; the loot completes 4021.
    acts = lread("bp", "return trtyes('218')", "the premise: Krom'zar came (218 was yelled)")
    acts += [deaths_arm([KRO]), walk(-288.5, -1870.0, "the lead walks 17 yd toward Krom'zar's formation (open ground, continuous floor)")]
    acts += fight_to("d", [KRO], 1, 120, "CA8: the lead fights Warlord Krom'zar until he is dead (his two Invaders are left to the guards: the End reads whether they are gone)", mx=700,
                     gate="trtyes('218') == 'br heard218=yes'")
    acts += [hold_until("trtD", 1, mk="d1")]
    acts += fight_to("dc", KOLKAR, 0, None, "CA9: the lead first kills the kolkars still on him (Krom'zar's two Invaders and any other): r3's click cast Opening 6477 and three kolkars' "
                     "blows interrupted it (`cast failed 6477 reason 0x23`, w2-20261116-012649 01:40:13.147), until none is within 9.9 yd for 2 s", mx=120, rng=3,
                     done="(trtNone or 0) >= 4")
    acts += loot_acts(click({"object_entry": 164690}, "CA9: the player opens the banner chest (a click on the object, within reach)"), "trtcount(11227) > 0",
                      "CA9: the player takes what the banner holds (the banner piece 11227), at most 15 s after the click")
    acts += [hold_until("trtD", 6, mk="d6")]
    acts += lread("dq", "return trtdies(1) .. ' ' .. trtsayat('219', trtD, -1, 6.1) .. ' ' .. trtq('%s') .. ' item11227=' .. trtcount(11227)" % esc(QT_CA),
                  "CA8, CA9: Krom'zar's death counted, 219 in d..d+6, the quest log's 4021, the item 11227 in the bags")
    acts += status_read("qs", Q_CA, "CA9: the quest as the server holds it after the loot (COMPLETE, not rewarded)")
    chk = [E("br heard218=yes", "lua", after="bp", before="bpe", mn=1, premise=True, quote="Krom'zar came in the step before (218 was yelled); otherwise there is no banner and the step cannot be judged"),
           E("br dies>=1", "lua", after="dq", before="dqe", mn=1, quote="CA8: \"Warlord Krom'zar dies.\" (`tb:1020-1029`): the death is counted by the combat log's line; D12"),
           E("164690", "wire", any_=["0x28352"], after=S["Banner"], before="dqe", mn=1,
             quote="CA8: his death spawns Krom'zar's Banner 164690 (spell 13965, his own rows on both worlds; `tb:1273-1310`, `aie` 945602): a wire line naming the object (164690 / 0x28352) in the step; D12 (the rows summon Krom'zar, so the banner comes from his own row)"),
           E("br say219=ok", "lua", after="dq", before="dqe", mn=1, quote="CA8: Lanti'gah yells 219 (\"The Kolkar invaders are retreating!\", `tb:1020-1029`) in d..d+6.1 (a ms delay runs one tick late on the rows); D12"),
           E("item11227=1", "lua", after="dq", before="dqe", mn=1, quote="CA9: the banner's loot is the piece 11227 (core, `go` 164690): one in the bags; D12"),
           E("br q=complete", "lua", after="dq", before="dqe", mn=1, quote="CA9: and 4021 is complete in the quest log (the item objective); D12"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_CA, "chat", after="qs", before="qse", mn=1, quote="CA9: and the server holds 4021 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D12")]
    s_banner = Step("Banner", "Orko kills Krom'zar: the banner appears, Lanti'gah yells 219, the loot completes 4021 (CA8, CA9)", acts, chk, timeout=900)

    # End: 30 s after Krom'zar every unit is unsummoned.
    acts = [hold_until("trtD", 40, mk="e40", mx_extra=300)] + gps_probe("pg") + [hold_until("trtD", 56, mk="e56"), mark("pge")]
    acts += lread("ad", "TargetByName('Kolkar Invader', true) local s = 'none' if UnitExists('target') and UnitName('target') == 'Kolkar Invader' then "
                  "s = (UnitHealth('target') > 0) and 'alive' or 'dead' end ClearTarget() return 'br adds=' .. s",
                  "CA19 (item 6): a Kolkar Invader near the lead after the end: Krom'zar's two (alive, or a corpse) or none")
    chk = [E("br adds=none", "lua", after="ad", before="ade", mn=1,
             quote="CA19, the fixed module (SHEET 8.2 item 6: Krom'zar's two Invaders are removed at the end): at d+56 no Kolkar Invader is there, alive or dead (`tb:998-1017`, `tb:914-953`); D12"),
           F("seen 9524 ", "wire", any_=["seen 9523 ", "seen 9457 ", "seen 9458 ", "seen 9456 "], after="e40", before="pge", without=[" hp 0/"],
             quote="CA10: 30 s after Krom'zar's death the end comes: every guard and kolkar is unsummoned (`tb:914-953`, `tb:1031-1047`): no wire `seen 9524` / `9523` / `9457` / `9458` / `9456` in d+40..d+56 "
                   "(a `.gps` reply is inside the window; the `gone` lines are in the wire log, recorded); D12")]
    s_end = Step("End", "The event ends 30 s after Krom'zar: no guard and no kolkar is seen after d+40, and Krom'zar's two Invaders are gone too (CA10, CA19)", acts, chk, timeout=500)

    s_turn = turnin_step("One", REG, REG_G, Q_CA, QT_CA, "CA9", hop=REG_G)

    steps = finish(setup, [accept, s_fight, s_banner, s_end, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-counterattack", "Counterattack",
        "The Barrens: Orko holds the Crossroads' line against the Kolkar: the event's 211, 214, 218, Krom'zar and his banner, the end, the turn-in of 4021 (W2, CA1-CA3, CA6-CA10, CA15, CA17, CA19)",
        steps, 1100, SETUP_WHY, "none", "no hostile is cleared: the kolkars and the guards are the event's own, the Zhevra Runners near the line are passive",
        {}, {"quests_rewarded": [852], "quests_absent": [Q_CA]}, "Orko", H_ORKO % "4021 is a Horde group quest (a level 60 and the defenders suffice, played alone).", [
            "Measures W2, CA1-CA3, CA6-CA10, CA15, CA17, CA19 (SHEET 5: Setup, Accept, Fight, Banner, End, Turn-in; Regthar 3389, Lanti'gah 9990, the kolkars 9524 / 9523, the guards 9457 / 9458, "
            "Krom'zar 9456, the banner 164690, the quest 4021). CA4, CA5 and CA12 are recorded (the defenders' fights, the lines 212, the re-summons), not judged. FALLBACKs: god mode, "
            "the hop, the reads (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`), a `.go xyz` to the off-position place or the fight spot only if a walk is blocked, a `.aoedamage 5000 30` once per "
            "fight after 60 s (the off-position place), 90 s (the line) or 120 s (Krom'zar), recorded, and the Turn-in's hop to Regthar. The accept, the walks, the fights, the loot and the turn-in "
            "are a player's, GM off. Deviations: windows that open before their mark open at the step's start; the kolkar death count is the combat log's \"X dies.\" lines since the accept (the "
            "defenders' kills count) less the lead's own \"You have slain\" kills at the off-position place; the client's death-log range is raised to 200 yd where the setting exists (recorded). "
            "The module fixes this card judges in their fixed behaviour (SHEET 8.2): item 4 (only the 12 slot kolkars count, once per phase): the lead kills some off-position kolkars first, as a player who "
            "rides past them does, and the Fight's counts at 214 and 218 leave his kills out; item 6 (Krom'zar's two Invaders are removed at the end): the lead leaves them to the guards and End reads "
            "at d+56 that none is there. Item 8 (215 said by the last summoned guard, null if that summon failed) has no player way: the summon does not fail in play, so CA7's 215 reads "
            "the module as it is. " + R1_NOTE + " The rows summon Krom'zar, so the banner comes from his own row. "
            "Every step is expected green on both modes. About 18 min; the event lasts 20 min at most. "
            "RERUN: wait until the event is over (20 min after the accept, or its end 30 s after Krom'zar). "
            "Not covered: CA11 (20 min), CA16, CA18, CA20 (own rows / dead code)."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-counterattack-talk
def card_counterattack_talk():
    S = step_marks(["Talk"])
    ex_acts = [SELF, w(0.5), say(".quest add %d" % Q_CA, "FALLBACK, setup: 4021 into the log (the accept itself would start the event; this card starts it by the gossip)"), w(1.5)] \
        + status_read("q0", Q_CA, "the quest as the server holds it before the talk (INCOMPLETE)")
    ex_chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_CA, "chat", after="q0", before="q0e", mn=1, premise=True,
                quote="4021 is in the log and incomplete before the talk (`.quest add`; `.quest status`, `Commands.cpp:4276`); otherwise the option is not offered and the card cannot be judged")]
    setup = ca_setup(extra=(ex_acts, ex_chk))

    acts = [lua("trtSay['211'] = nil trtCnt['211'] = nil return 'br rec reset'", "the record's 211 starts clean"), pick(REG, every=0.5, mx=16), w(0.5),
            click(REG_G, "the player's click on Regthar opens his gossip"), w(1.5)]
    acts += lread("g1", "return trtgossip()", "CA14: the gossip page: its options and its text are recorded (benilla's frames, unverified)")
    acts += [mark("sel"), lua("trtS = GetTime() return trtgsel('Krom') and 'br sel=ok' or 'br sel=none'", "CA13: the player selects the option that names Krom'zar (any option starts the event)"), w(2)]
    acts += lread("g2", "return GossipFrame and GossipFrame:IsVisible() and 'br gframe=open' or 'br gframe=closed'", "CA13: the gossip frame at sel + 2 s")
    acts += [hold_until("trtS", 3, mk="s3")]
    acts += sayread("sy", "trtS", [("211", 0, 3)], None, "CA13: 211 / bt 4926 (\"Beware, $n! Look to the west!\") within 3 s of the select (the C++ says it, the rows' TALK row says it)")
    acts += [hold_until("trtS", 10.5, mk="s10")]
    acts += [lua("return trtabandon('%s')" % esc(QT_CA), "cleanup, not judged: 4021 abandoned (the event runs on for its 20 min; wait before br-counterattack)"), w(1)]
    chk = [E("Krom", "lua", after="g1", before="g1e", mn=1,
             quote="CA14: with 4021 taken and no banner piece the option \"Where is Warlord Krom'zar?\" is listed (`cond` 1097; benilla's text unverified, a substring): the page's options hold \"Krom\"; both worlds (the same rows)"),
           E("br sel=ok", "lua", after="sel", before="g2", mn=1, premise=True, quote="the option was there and selected; otherwise the card cannot go on"),
           sayE("sy", "211", "CA13: the select says 211 / 4926 to the player (`tb:1116-1134`): in the record in sel..sel+3; both worlds"),
           E("br gframe=closed", "lua", after="g2", before="g2e", mn=1,
             quote="CA13: the menu closes at once (`tb:1116-1134`, CloseGossipMenu): no frame at sel + 2; both worlds"),
           E("seen 9524 ", "wire", any_=["seen 9523 "], after="sel", within=10.1, mn=1, without=[" hp 0/"],
             quote="CA13: and the event starts: kolkars are summoned (`tb:1116-1134`, `tb:815-839`): a wire `seen 9524 ` / `seen 9523 ` in sel..sel+10.1 (a ms delay runs one tick late on the rows); both worlds")]
    s_talk = Step("Talk", "Orko talks to Regthar with 4021 taken: the option is listed, the select starts the event and says 211 (CA13, CA14)", acts, chk, timeout=150)

    steps = finish(setup, [s_talk])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-counterattack-talk", "Counterattack",
        "The Barrens: Orko talks to Regthar with 4021 taken: the gossip option starts the Counterattack event (W2, CA13, CA14)",
        steps, 90, SETUP_WHY, "none", "no hostile is cleared: the kolkars of the started event are the card's end, nothing is fought",
        {}, {"quests_rewarded": [852], "quests_absent": [Q_CA]}, "Orko", H_ORKO % "4021 is a Horde group quest; the gossip option shows only with it taken.", [
            "Measures W2, CA13, CA14 (SHEET 5: Setup, Talk; Regthar 3389, gossip menu 1882, the quest 4021). FALLBACKs: god mode, the hop, `.quest add 4021` (the accept would start the event), "
            "the reads (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`) and the Talk step's abandon of 4021. The click, the gossip select are a player's, GM off. The gossip frame, the option and the "
            "page texts are benilla's and recorded in every read; the option is found by a substring. " + R1_NOTE + " Every step is expected green on both worlds: the rows close the window and start the event. "
            "Module fix SHEET 8.2 item 5 (only the gossip option starts the event) has no player way: the menu has one option, so this card's one "
            "option reads the module as it is; items 4, 6 and 8 belong to the event's fight (br-counterattack). "
            "The event this card starts lasts 20 min and its kolkars stay: this card runs last of the world's day, and br-counterattack waits out the event. About 1.5 min. RERUN: wait 20 min. "
            "Not covered: CA3-CA12 (br-counterattack)."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-fizzule
FZ_NORTH = (1236.8, -2979.6)


def card_fizzule():
    S = step_marks(["Flares", "Salute", "Turn-in", "Back"])
    ex_acts = [SELF, w(0.5), say(".quest add %d" % Q_DC, "FALLBACK, setup: 2458 into the log (the giver is in Orgrimmar); it also gives the Flare Gun 8051, the quest's source item"), w(1.5)] \
        + status_read("q0", Q_DC, "the quest as the server holds it before the card (a talk quest: COMPLETE, not rewarded)")
    ex_chk = [E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_DC, "chat", after="q0", before="q0e", mn=1, premise=True,
                quote="2458 is in the log, not rewarded yet (a talk quest: `.quest add` leaves it COMPLETE, i1-20261115-201116; `.quest status`, `Commands.cpp:4276`); otherwise the card cannot be judged")]
    setup = setup_esc("One", FIZ, FIZ_G, (FZ_NORTH[0], FZ_NORTH[1], 92.0), [], CLS["fiz"], ("16", "2"),
                      "Setup: god mode, one hop 15 yd north of Fizzule on open ground, 2458 (with its Flare Gun) by GM, his flags and faction and his AI class read (W2)", "15 yd north of Taskmaster Fizzule",
                      extra=(ex_acts, ex_chk), hop=FLOOR.go(1, FZ_NORTH[0], FZ_NORTH[1], 91.8, "15 yd north of Fizzule, one floor, no other spawn within 35 yd"), near=False, rad=6)

    # Flares: a salute with no flare changes nothing; two Flare Gun uses count.
    acts = [lua("trtFL = 0 trtFLT = nil return 'br flare armed'", "the Flare Gun's use counter starts at zero"), pick(FIZ, every=0.5, mx=16), w(0.5),
            lua("DoEmote('SALUTE') return 'br salute0'", "FZ1: the player salutes his target with no flare used (`/salute`; benilla's DoEmote with no name sends the target's guid)"), w(1.5)]
    acts += npc_info("z0", "FZ1: his faction after a salute with no flare")
    acts += [until("return trtflare()", every=2, mx=20, mk="f2", c="FZ2: the player fires the Flare Gun at him twice (a use each time its cooldown is over), at most 40 s"),
             lua("trtF2 = GetTime() return 'br f2 clock'", "the clock of the second flare"), w(2), mark("fe")]
    chk = [E("Faction: 16.", "chat", after="z0", before="z0e", mn=1,
            quote="FZ1: a salute with fewer than two flares changes nothing (`tb:269-286`): `.npc info` still says \"Faction: 16.\""),
           E("spell 10113 by player", "wire", any_=["spell 10137 by player"], after=S["Flares"], before="fe", mn=2,
             quote="FZ2: Flare 10113 or Fizzule's Folly 10137 counts toward his friend state (`tb:243-252`, `sst`): two wire `spell 10113 by player` in the step; rows: the spells are cast, nothing reacts (D16)")]
    s_flares = Step("Flares", "Rogo salutes (nothing), then fires the Flare Gun at Fizzule twice (FZ1, FZ2)", acts, chk, timeout=150)

    # Salute: two flares, the salute makes him friendly.
    acts = [pick(FIZ, every=0.5, mx=16), w(0.5), mark("s"), lua("DoEmote('SALUTE') trtS = GetTime() return 'br salute'", "FZ3: the player salutes his target after two flares"), w(1.2)]
    acts += npc_info("sn", "FZ3: his faction one second after the salute")
    acts += lread("fr", "return UnitIsFriend('player', 'target') and 'br friend=yes' or 'br friend=no'", "FZ3: the client's own read: he is a friend now")
    chk = [E("Faction: 35.", "chat", after="sn", before="sne", mn=1,
             quote="FZ3: the salute after two flares removes his auras and threat, stops his combat and gives him faction 35, and he salutes back (`tb:269-286`, `tb:230-240`; the salute is an animation, recorded): "
                   "\"Faction: 35.\" at s + 1; both modes"),
           E("br friend=yes", "lua", after="fr", before="fre", mn=1, quote="FZ3: and the client reads him as a friend (UnitIsFriend); D16")]
    s_salute = Step("Salute", "Rogo salutes Fizzule after two flares: he turns friendly (FZ3)", acts, chk, timeout=60)

    # Turn-in: 2458 turned in at him, 2478 accepted from him.
    acts = lread("tf", "return UnitIsFriend('player', 'target') and 'br friend=yes' or 'br friend=no'", "the premise: he is a friend (the Salute step worked)")
    acts += [walk(FZ_NORTH[0], -2990.6, "the player walks up to 4 yd from him (one leg, open ground), for the dialog's reach"), pick(FIZ, every=0.5, mx=16), w(0.5),
             click(FIZ_G, "the player's click on Fizzule opens his dialog"), w(1),
             until("return trtturnin('%s') == 'rewarded'" % esc(QT_DC), every=2, mx=10, mk="tn", c="FZ4: the player completes 2458 \"%s\" in his dialog and takes the reward" % QT_DC), w(2),
             click(FIZ_G, "the player's click on Fizzule again: the follow-up quest is offered"), w(1),
             until("local r = trtaccept('%s') return r == 'accepted' or trtq('%s') ~= 'br q=absent'" % (esc(QT_MP), esc(QT_MP)), every=2, mx=10, mk="ac", c="FZ4: the player accepts 2478 \"%s\" from him" % QT_MP), w(1.5)]
    acts += lread("tl", "return trtq('%s')" % esc(QT_MP), "FZ4: the quest log's 2478")
    acts += status_read("ts", Q_DC, "FZ4: the quest as the server holds 2458 after the turn-in (Rewarded: Yes)")
    acts += lread("in", "return (GetTime() - trtF2 < 100) and 'br inwin=yes' or 'br inwin=late'", "FZ4: both inside f2 + 100 s (his friend state lasts 120 s)")
    chk = [E("br friend=yes", "lua", after="tf", before="tfe", mn=1, premise=True, quote="he is a friend after the salute; otherwise he is still hostile (rows, D16) and no dialog can be played"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: Yes" % Q_DC, "chat", after="ts", before="tse", mn=1, quote="FZ4: 2458 is turned in at him: the server holds it as rewarded (core; `.quest status`); D16"),
           E("br q=open", "lua", after="tl", before="tle", mn=1, quote="FZ4: and 2478 is accepted from him: in the quest log, open (core); D16"),
           E("br inwin=yes", "lua", after="in", before="ine", mn=1, quote="FZ4: both inside the 120 s of his friend state (inside f2 + 100); D16")]
    s_turn = Step("Turn-in", "Rogo turns in 2458 at Fizzule and takes 2478 from him (FZ4)", acts, chk, timeout=150)

    # Back: 120 s after the second flare he is hostile again.
    acts = [walk(FZ_NORTH[0], FZ_NORTH[1], "the player walks 15 yd away from him before his state ends (he turns hostile at f2 + 120)"), hold_until("trtF2", 117, mk="f117", mx_extra=200),
            pick(FIZ, every=0.5, mx=16), w(0.5), hold_until("trtF2", 123, mk="f123")]
    acts += npc_info("bk", "FZ5: his faction at f2 + 123 .. + 125: his 120 s run from the second flare's hit (the Flare is instant, the hit about 0.1 s after the use), "
                     "so the read comes 3 s after it, inside the SHEET's f2+118..f2+130")
    acts += [hold_until("trtF2", 128.1, mk="f128")]
    chk = [E("Faction: 16.", "chat", after="bk", before="bke", mn=1,
             quote="FZ5: 120 s after the second flare he evades, resets and is hostile again (`tb:254-263`, `tb:222-228`): `.npc info` says \"Faction: 16.\" at f2+123 (inside f2+118..f2+130.1, a ms delay runs one tick late on the rows; a read at f2+119 came before his 120 s were over); rows: he was never friendly (D16)")]
    s_back = Step("Back", "120 s after the second flare Fizzule is hostile again (FZ5)", acts, chk, timeout=300)

    steps = finish(setup, [s_flares, s_salute, s_turn, s_back])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-fizzule", "Deep-Cover",
        "The Barrens: Rogo salutes Taskmaster Fizzule after two flares: he turns friendly, 2458 is turned in, 2478 taken, he is hostile again after 120 s (W2, FZ1-FZ5)",
        steps, 330, SETUP_WHY, "none", "no hostile stands within 35 yd of the spot: Fizzule stands alone, the Sunscale Scytheclaw is 19 yd off the other side",
        {}, {"quests_rewarded": [2460], "quests_absent": [Q_DC, Q_MP]}, "Rogo", H_ROGO % "2458 is Rogue and Horde only.", [
            "Measures W2, FZ1-FZ5 (SHEET 5: Setup, Flares, Salute, Turn-in, Back; Fizzule 7233, the Flare Gun 8051, the quests 2458 and 2478). FZ6 is not covered (one Rogue only). FALLBACKs: god mode, the "
            "hop, `.quest add 2458` (the giver is in Orgrimmar; it gives the Flare Gun too), the reads (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`). The flares, the salutes, the dialogs and the "
            "walks are a player's, GM off. The salute is `DoEmote('SALUTE')` with no name, so it goes to the target (a name argument is a player name: 'target' sent guid 0, i1-20261115-201116) and his own salute is an animation, recorded only. " + R1_NOTE + " Every judged step is "
            "expected green on both modes. About 5.5 min. RERUN: wait 10 min (his 600 s respawn is the cost of a death only), abandon 2478 and 2458."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-mission
MP_AT = {15075: (1227.4, -2920.36, 93.2948), 15070: (1234.63, -2931.05, 107.019), 15067: (1238.85, -2925.31, 120.677), 14412: (1235.16, -2925.27, 141.818)}  # `cre`: the tower's spawns


def mp_pt(guid):
    return (guid, 0) + MP_AT[guid]


def card_mission():
    S = step_marks(["Drones", "Patrollers", "Lookouts", "Puzik"])
    DR, PA, LO, PU = "Mutated Venture Co. Drone", "Venture Co. Patroller", "Venture Co. Lookout", "Grand Foreman Puzik Gallywix"

    def go_behind(guid, o, why):
        r = mp_pt(guid)
        bx, by = behind(r[2], r[3], o)
        return FLOOR.go(1, bx, by, r[4], why), (bx, by, r[4])

    # The Drone is opened from Stealth 3 yd behind it on the side away from the second Drone 15076: the old hop point (3 yd west of 15075) stood 1.6 yd from 15076,
    # inside the core's 1.5 yd collision detection (`Unit.cpp` CanDetectStealthOf), and 15076 attacked 0.2 s after `.gm visible on` (w2-20261115-235354 23:55:00.122).
    # The point is 162 deg off 15075's facing (0.93) and 129 deg off 15076's (1.76): behind both, 3.0 yd from both centres (about 2.2 yd after the bounding radii).
    # A wider swing (1.80) lands in the stairwell (floor 91.7, not the ground floor's 93.3).
    cmd_dr, at_dr = go_behind(15075, 1.25, "3 yd behind the Drone 15075 on the tower's ground floor, on the side away from the second Drone 15076 (3 yd from it)")
    learn = [(1787, "Stealth"), (11290, "Garrote"), (11269, "Ambush"), (11294, "Sinister Strike"), (11275, "Rupture"), (11300, "Eviscerate")]
    ex_acts = [SELF, w(0.5)]
    for sid, nm in learn:
        ex_acts += [say(".learn %d" % sid, "FALLBACK, setup: the lab Rogue learns %s (no trainer visit: the slot character knows none of the openers, i1-20261115-202149)" % nm), w(1)]
    ex_acts += [say(".quest add %d" % Q_MP, "FALLBACK, setup: 2478 into the log (the giver is Fizzule behind br-fizzule's dance)"), w(1.5)] \
        + status_read("q0", Q_MP, "the quest as the server holds it before the card (INCOMPLETE)") \
        + [mark("sk"), lua("CastSpellByName('Stealth') return 'br stealth cast'", "the Rogue's own Stealth, cast where he stands (GM mode: no unit is engaged)"), w(2), mark("ske")]
    ex_chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_MP, "chat", after="q0", before="q0e", mn=1, premise=True, quote="2478 is in the log and incomplete (`.quest add`; `.quest status`, `Commands.cpp:4276`); otherwise the card cannot be judged"),
              E("aura+ player 1787", "wire", after="sk", before="ske", mn=1, premise=True,
                quote="the Rogue is in Stealth 1787 (the learned rank): a wire `aura+ player 1787` within 2 s of the cast; otherwise no opener can be cast and the card cannot be judged")]
    setup = setup_esc("One", DR, 15075, at_dr, [], CLS["mis"], None,
                      "Setup: god mode, one hop behind the Drone on the tower's ground floor, the rogue abilities and 2478 by GM, Stealth, the Drone's AI class read (W2)", "the Venture Co. tower's Drone", extra=(ex_acts, ex_chk), hop=cmd_dr,
                      near=False, rad=8)

    def kill(word, tag, why, hold=True):
        """The kill that counts: 2478's objectives are kills (`quest_template` 2478: ReqCreatureOrGOId 7310, 7307, 7308, two each); the unit's own cast after the rogue
        ability is the module's flavour, not the credit. The target's health down to 1 (a FALLBACK: it was raised so it outlives the ability), then Rogo's melee kills it."""
        a = [say(".modify hp 1", "FALLBACK, the target's health back down to 1 (it was raised so it outlives the ability): the next blow kills it, the kill is Rogo's"), w(0.5)]
        swing = ""
        if hold:
            # the melee hold walks and faces but never swings; after the Drone's self-kill the player's swing is off (`attack stop by player on 7310`,
            # w2-20261116-035604 03:57:14.688) and the next Drone stood at 1 hp beside Rogo for 30 s without a blow: the swing is started once in reach
            a += [A({"melee": True}, "Rogo holds melee with the target as a player does: turned to it and within reach")]
            swing = "trtreach() "
        a += [until("if trtobjn('%s', '%s') >= 1 then return true end %sreturn false" % (esc(QT_MP), word, swing), every=0.5, mx=60, mk=tag, face=True,
                    c="%s: Rogo kills it (his swing started once the target has stood in reach for a second), until its objective counter is up, at most 30 s" % why),
              A({"melee": False}, "Rogo lets the melee go")]
        return a

    def finisher(name, spell, tag, why):
        """Pick the target, raise its health so it outlives the blows (a FALLBACK), Sinister Strike in melee until a combo point is on it, then the finisher until the points are spent.
        No Stealth: the Patrollers and the Lookouts walk and each attacked the Rogue in Stealth within 14 s, before any opener (w2-20261115-235354 23:55:43.677 and
        23:56:22.330; w1-20261115-235732 the same); the module asks only for the finisher (`tb:1359-1425`)."""
        return [pick(name, every=0.5, mx=16), w(0.5),
                say(".modify hp 500000", "FALLBACK, the target's health is raised so it outlives the combo point and the finisher (a level 60's blows kill a level 20 unit first; open check 7.4)"), w(1),
                FACE, w(0.5), A({"melee": True}, "Rogo holds melee with the target as a player does: turned to it and within reach"),
                until("if GetComboPoints() > 0 then return true end CastSpellByName('Sinister Strike') return false", every=1, mx=12, mk=tag + "c", face=True,
                      c="%s: Sinister Strike until a combo point is on the target, at most 12 s" % why),
                mark(tag + "f"),
                until("if GetComboPoints() == 0 then return true end CastSpellByName('%s') return false" % spell, every=1, mx=8, mk=tag + "x", face=True,
                      c="%s: %s until the combo points are spent, at most 8 s" % (why, spell)), w(2)]

    def finisher_chk(tag, spell_id, entry, own, own_name, row, rows, what):
        return [E("spell %d by player hit on %d" % (spell_id, entry), "wire", after=tag + "f", within=10, mn=1, premise=True,
                  quote="the finisher landed: a wire `spell %d by player hit on %d` in %sf..%sf+10; otherwise (no combo point, the target out of reach) the unit's answer cannot be judged" % (spell_id, entry, tag, tag)),
                E("start %d by %d " % (own, entry), "wire", after=tag + "f", within=10, mn=1,
                  quote="%s: %s makes it cast %s %d on itself (`tb:1359-1425`; rows `mp` %s): a wire `start %d by %d` in %sf..%sf+10; both worlds" % (row, what, own_name, own, rows, own, entry, tag, tag))]

    # Drones: Garrote on a Drone, turned to it first (an until casts before its first turn: r2's Ambush on the Patroller failed `cast failed 11269 reason 0x7c`, not in front).
    acts = [pick(DR, every=0.5, mx=16), w(0.5), FACE, w(1), mark("dgo"),
            lua("CastSpellByName('Garrote') return 'br garrote cast'", "MP1: the opener Garrote from Stealth, behind the Drone, turned to it"), w(2.5)]
    # the Garroted Drone kills itself: Juggler Vein Rupture 10265 is an instant kill on itself (`hp- 7310 0/847 (-847)`, w1-20261116-013511 01:36:20.166),
    # all of its damage is its own, so no player is credited (`Creature.h:1080-1083`); the kill that counts is the next Drone's, which attacks Rogo at once
    # (r3: `attack start by 7310 on player` 01:36:21.627) while the client still held the corpse
    acts += [until("local n = '%s' if UnitName('target') == n and not UnitIsDead('target') then return true end "
                   "if trtPk then TargetNearestEnemy() else ClearTarget() TargetByName(n, true) end trtPk = not trtPk return false" % esc(DR), every=0.5, mx=24,
                   c="MP1: Rogo selects a living Drone (by name, else the next enemy, as a player tabs past the corpse), at most 12 s"), w(0.5), FACE, w(0.5)]
    acts += kill("Drone", "dk", "MP1")
    acts += [w(1.5)] + lread("o1", "return trtobj('%s', 'Drone')" % esc(QT_MP), "MP1: the objective counter of the Drones")
    chk = [E("spell 11290 by player hit on 7310", "wire", after="dgo", within=4, mn=1, premise=True,
             quote="the opener landed: a wire `spell 11290 by player hit on 7310` in dgo..dgo+4; otherwise (Rogo seen before it, out of Stealth) the Drone's answer cannot be judged"),
           E("start 10265 by 7310 ", "wire", after="dgo", within=4, mn=1,
             quote="MP1: Garrote on a Mutated Venture Co. Drone 7310 makes it cast Juggler Vein Rupture 10265 on itself (`tb:1359-1425`; rows `mp` 9026020-9026032): a wire `start 10265 by 7310` in dgo..dgo+4; both worlds"),
           E("br obj Drone=1", "lua", after="o1", before="o1e", mn=1, any_=["br obj Drone=2"],
             quote="MP1: and Rogo's kill of the Drone counts for 2478 (core: the objective is a kill, `quest_template` 2478 ReqCreatureOrGOId 7310 x2): the Drones counter reads 1 (benilla's quest frames, unverified); both worlds")]
    s_dr = Step("Drones", "Rogo opens on a Drone with Garrote from Stealth: it casts 10265, and its kill counts (MP1)", acts, chk, timeout=150)

    # Patrollers: Sinister Strike, then Rupture.
    cmd_pa, _ = go_behind(15070, 0.0, "3 yd behind the Patroller 15070 on the tower's second floor")
    acts = tower_hop(cmd_pa, "the Patroller 15070 (floor 107)", stealth=False)
    acts += finisher(PA, "Rupture", "pa", "MP2: Rupture on the Patroller 7308")
    acts += kill("Patroller", "pk", "MP2", hold=False)
    acts += [w(1.5)] + lread("o2", "return trtobj('%s', 'Patroller')" % esc(QT_MP), "MP2: the objective counter of the Patrollers")
    chk = finisher_chk("pa", 11275, 7308, 10266, "Lung Puncture", "MP2", "9026040-9026048", "Rupture on a Venture Co. Patroller 7308")
    chk += [E("br obj Patroller=1", "lua", after="o2", before="o2e", mn=1, any_=["br obj Patroller=2"],
              quote="MP2: and Rogo's kill of the Patroller counts (core: ReqCreatureOrGOId 7308 x2): the Patrollers counter reads 1; both worlds")]
    s_pa = Step("Patrollers", "Rogo strikes a Patroller, then Rupture: it casts 10266, and its kill counts (MP2)", acts, chk, timeout=150)

    # Lookouts: Sinister Strike, then Eviscerate. The Lookouts walk: the hop is to 15067 where it is.
    acts = tower_hop(".go creature 15067", "the Lookout 15067 where it walks (floor 120.7; the Lookouts walk, so a fixed point behind the spawn was 4.3 yd off in r2)", stealth=False)
    acts += finisher(LO, "Eviscerate", "lo", "MP3: Eviscerate on the Lookout 7307")
    acts += kill("Lookout", "lk", "MP3", hold=False)
    acts += [w(1.5)] + lread("o3", "return trtobj('%s', 'Lookout')" % esc(QT_MP), "MP3: the objective counter of the Lookouts")
    chk = finisher_chk("lo", 11300, 7307, 10267, "Slush", "MP3", "9026060-9026071", "Eviscerate on a Venture Co. Lookout 7307")
    chk += [E("br obj Lookout=1", "lua", after="o3", before="o3e", mn=1, any_=["br obj Lookout=2"],
              quote="MP3: and Rogo's kill of the Lookout counts (core: ReqCreatureOrGOId 7307 x2): the Lookouts counter reads 1; both worlds")]
    s_lo = Step("Lookouts", "Rogo strikes a Lookout, then Eviscerate: it casts 10267, and its kill counts (MP3)", acts, chk, timeout=150)

    # Puzik: Ambush from Stealth, turned to him; then the kill and his head.
    cmd_pu, _ = go_behind(14412, 0.0, "3 yd behind Grand Foreman Puzik 14412 on the tower's top floor")
    acts = tower_hop(cmd_pu, "Grand Foreman Puzik 14412 (floor 141.8)")
    acts += [pick(PU, every=0.5, mx=16), w(0.5), say(".modify hp 500000", "FALLBACK, the target's health is raised so it outlives the opener (open check 7.4)"), w(1),
             FACE, w(1), mark("puo"), lua("CastSpellByName('Ambush') return 'br ambush cast'", "MP4: Ambush from Stealth, behind Puzik, turned to him"), w(1.5), mark("pu"), w(1),
             say(".modify hp 1", "FALLBACK, Puzik's health back down to 1 (it was raised so he outlives the opener): the next blow kills him, the kill is Rogo's"), w(0.5),
             A({"melee": True}, "Rogo holds melee with Puzik as a player does"),
             until("return UnitIsDead('target') or not UnitExists('target')", every=0.5, mx=60, mk="pk4", face=True, c="MP4: Rogo kills Puzik, at most 30 s"),
             A({"melee": False}, "Rogo lets the melee go"), w(1),
             lua("TargetByName('%s', true) return 'br corpse pick'" % esc(PU), "Puzik's corpse by name (a name pick takes a corpse too)"), w(0.5)]
    acts += loot_acts(A({"click": PU}, "MP4: Rogo right-clicks Puzik's corpse (within reach)"), "trtcount(8074) > 0",
                      "MP4: Rogo takes Puzik's head 8074 from the corpse, at most 15 s after the click", mk="lt4")
    acts += lread("o4", "return 'br item8074=' .. trtcount(8074) .. ' ' .. trtobj('%s', 'Head')" % esc(QT_MP), "MP4: Puzik's credit: his head 8074 in the bags, the objective line recorded")
    chk = [E("spell 11269 by player hit on 7288", "wire", after="puo", within=4, mn=1, premise=True,
             quote="the opener landed: a wire `spell 11269 by player hit on 7288` in puo..puo+4; otherwise Puzik's answer cannot be judged"),
           E("start 10268 by 7288 ", "wire", after="puo", within=4, mn=1,
             quote="MP4: Ambush on Grand Foreman Puzik 7288 makes him cast Decimate 10268 on himself (`tb:1359-1425`; rows `mp` 9026080-9026086): a wire `start 10268 by 7288` in puo..puo+4; both worlds"),
           E("br item8074=1", "lua", after="o4", before="o4e", mn=1,
             quote="MP4: and Puzik's credit is his head: Rogo's kill drops 8074 (core: `quest_template` 2478 ReqItemId 8074, `creature_loot_template` 7288 a quest drop) and the loot puts it in the bags; both worlds"),
           EYES("pu", "MP4: Puzik after the Ambush, the tower's top floor (a shot)")]
    s_pu = Step("Puzik", "Rogo opens on Grand Foreman Puzik with Ambush: he casts 10268; his kill and loot give the head (MP4)", acts, chk, timeout=200)

    steps = finish(setup, [s_dr, s_pa, s_lo, s_pu])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-mission", "Mission-Possible",
        "The Barrens: Rogo takes the Venture Co. tower with rogue abilities: Drone, Patroller, Lookout and Puzik each answer with their own cast, and their kills count for 2478 (W2, MP1-MP4)",
        steps, 420, SETUP_WHY, "none", "the tower's Venture Co. units are the card's subjects, not trash: each step strikes one of them",
        {}, {"quests_rewarded": [Q_DC], "quests_absent": [Q_MP]}, "Rogo", H_ROGO % "2478 is Rogue and Horde only and the credits need rogue abilities.", [
            "Measures W2, MP1-MP4 (SHEET 5: Setup, Drones, Patrollers, Lookouts, Puzik; the tower's units 7310, 7308, 7307, 7288, the quest 2478). MP5 is reading. The module's clause is the "
            "unit's own cast after the rogue ability (10265, 10266, 10267, 10268 on the wire); the credit is the core's: 2478's objectives are kills of two Drones, two Patrollers and two "
            "Lookouts and Puzik's head (`quest_template` 2478: ReqCreatureOrGOId 7310 / 7307 / 7308, ReqItemId 8074; `creature_loot_template` 7288 drops 8074), so each step kills its unit "
            "and the Puzik step loots him (r2 read the counters with every unit alive at 500000 health: 0 on both modes). FALLBACKs: god mode, a GM hop to each target's floor (the tower "
            "has no walk up that a straight line gives), `.learn` of Stealth 1787, Garrote 11290, Ambush 11269, Sinister Strike 11294, Rupture 11275 and Eviscerate 11300 (the slot Rogue knew "
            "none of the openers, i1-20261115-202149), `.quest add 2478`, Stealth cast in GM mode (a GM is attacked by no unit, so combat is over before it), `.modify hp 500000` on the "
            "Patroller, the Lookout and Puzik before the ability (a level 60's blows kill a level 20 unit first, open check 7.4) and `.modify hp 1` after the unit's cast (the next blow "
            "kills it: the kill is Rogo's), the reads (`.npc aiinfo`, `.quest status`, `.gps`). The Drone is opened with Garrote from Stealth 3 yd behind it, on the side away from the "
            "second Drone (r2: the old point stood 1.6 yd from that Drone, inside the core's collision detection, and Stealth broke at once); the Patroller and the Lookout take their "
            "combo point from Sinister Strike in melee, without Stealth (they walk, and in r2 each attacked the Rogue in Stealth before an opener); Puzik is opened with Ambush from "
            "Stealth 3 yd behind him. Every ability is cast turned to the target, GM off. The Setup's Stealth is a premise (its aura on the wire), each landed ability is a premise of its "
            "step. The objective frames and the counters' text are benilla's and unverified. No expect_fail: the module and the rows (`mp` 9026020-9026086) are equal (MP1-MP4 parity "
            "\"=\"). Open parity differences are open, never accepted. About 7 min. RERUN: the units respawn after 413 s (Puzik 360 s); abandon 2478 first."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-polly
POLLY_HOP = (-1457.7, -3955.5)
WRENIX_AT = (-841.1, -3767.8, 18.0)


def card_polly():
    S = step_marks(["Accept", "Jewel", "Cracker", "Aggro"])
    WR = "Wrenix the Wretched"
    setup = setup_esc("One", WR, WRENIX_G, WRENIX_AT, [], None, None, "Setup: god mode, one hop to Wrenix in Ratchet, the reply of his `.npc aiinfo` recorded",
                      "Wrenix the Wretched in Ratchet", near=True, rad=15)
    accept = accept_br("One", WR, WRENIX_G, Q_PO, QT_PO, "PO-accept", says=[])

    # Jewel: open it, Polly comes.
    ex = tower_hop(FLOOR.go(1, POLLY_HOP[0], POLLY_HOP[1], 0.5, "3 yd from the Jewel of the Southsea, on the shore"), "beside the Jewel (a GM hop, Stealth cast there)")
    acts = [SELF, w(0.5), say(".additem 7970", "FALLBACK, setup: the E.C.A.C. (item 7970), the quest's tool; the quest's own source is Wrenix"), w(1.5),
            say(".additem 5060", "FALLBACK, setup: Thieves' Tools (item 5060), the tool Pick Lock 1804 requires (Spell.dbc Totem 5060): without it the client refuses the cast "
                "before its cursor (benilla `cast_send.rs:1600-1605`, the reagent and totem check), so the click had no cursor to complete (w1-20261116-013449)"), w(1.5),
            say(".learn 1804", "FALLBACK, setup: the lab Rogue learns Pick Lock (it brings the Lockpicking skill, `Player.cpp:7493`): the Jewel is locked (lock 23, Lockpicking), "
                "and a click with no opening spell is refused (i1-20261115-202720)"), w(1),
            say(".setskill 633 300 300", "FALLBACK, setup: Lockpicking 300, past the Jewel's requirement"), w(1),
            say(".learn 1787", "FALLBACK, setup: the lab Rogue learns Stealth for the GM hop's cast"), w(1), clear_target(), w(0.5)] + ex
    acts += from_point("jp", POLLY_HOP[0], POLLY_HOP[1], "the lead stands at the Jewel")
    acts += [mark("o"), lua("trtO = GetTime() return 'br o clock'", "the clock of the click"),
             lua("CastSpellByName('Pick Lock') return 'br picklock cursor'", "PO1: the player casts Pick Lock (its cursor up)"), w(0.5),
             A({"left_click": {"object_entry": 123462}}, "PO1: and opens the Jewel of the Southsea with it (a left click on the locked object completes the cursor; r2's right-click "
               "only interacted, `Acted(\"Interact\")`, and no `start 1804` came; r3's had no cursor: the tool was missing)"), w(2),
             hold_until("trtO", 18, mk="o18")]
    chk = [E("start 1804 by player", "wire", after="o", within=8, mn=1, premise=True,
             quote="Pick Lock was cast at the Jewel: a wire `start 1804 by player` in o..o+8; otherwise the Jewel is not opened by the player and the step cannot be judged"),
           E("seen 7167 ", "wire", after="o", within=18, mn=1, without=[" hp 0/"],
             quote="PO1: the Jewel opened with 2381 runs event 2153: Polly 7167 is summoned after 5 s (900 s; core, `es` 2153, `go` 123462): a wire `seen 7167 ` after Pick Lock's cast and "
                   "the event's 5 s, in o..o+18 (the window opens at o); both worlds")]
    s_jewel = Step("Jewel", "Rogo opens the Jewel of the Southsea: Polly appears after 5 s (PO1)", acts, chk, timeout=150)

    # Cracker: the E.C.A.C. on Polly makes Polly Jr. and she vanishes.
    # Polly is seen once, in the Jewel step (i3-20261116-033056: `seen 7167` 03:34:10.062, the step began 03:34:18.236), and a window
    # never leaves the step that sets its mark: the premise is the client's own read of her before the use.
    acts = [pick("Polly", every=0.5, mx=16), w(0.5)]
    acts += lread("pp", "return (UnitName('target') == 'Polly' and UnitHealth('target') > 0) and 'br polly=here' or 'br polly=none'", "Polly as the client sees her before the use: selected, alive", wait=0.5)
    acts += [mark("c"), lua("trtC = GetTime() return trtuse(7970) and 'br eca used' or 'br eca missing'", "PO2: the player uses the E.C.A.C. on Polly (item 7970)"), w(3),
            pick("Polly", every=0.5, mx=16), w(0.5)]
    acts += aiinfo_read("pj", "the selected Polly Jr.")
    acts += [hold_until("trtC", 5, mk="c5")]
    chk = [E("br polly=here", "lua", after="pp", before="ppe", mn=1, premise=True,
             quote="Polly is there before the cracker (the client selects her, alive, just before the use); otherwise the Jewel step brought no Polly and this step cannot be judged"),
           E("seen 7168 ", "wire", after="c", within=5, mn=1, without=[" hp 0/"],
             quote="PO2: the E.C.A.C. on Polly makes her cast 9998: Polly Jr. 7168 is summoned (core `SpellEffects.cpp:739-748`, `sst` 9976 -> 7167): a wire `seen 7168 ` in c..c+4; both worlds"),
           E("gone 7167 ", "wire", after="c", within=5, mn=1,
             quote="PO2: and Polly vanishes: a wire `gone 7167 ` in c..c+4; both worlds")]
    chk += aiinfo_checks("pj", CLS["pol"], "Polly Jr.", "AggressorAI from her template today (ai_name ''), CreatureEventAI from the rows package")
    s_cr = Step("Cracker", "Rogo uses the E.C.A.C. on Polly: Polly Jr. appears and Polly is gone (PO2)", acts, chk, timeout=120)

    # Aggro: her first aggro says 66149 and 66150.
    # Polly Jr. is seen in the Cracker step (`seen 7168` 1.1 s after c) and the attack's mark came at the step's start, so the old
    # window from the step's start to it had no length: the premise is the client's own read of her before the attack.
    # Polly and Polly Jr. are both named "Polly" in the client (creaturecache.bin of w2-20261116-055549: 7167 "Polly", 7168 "Polly", no
    # leading space; ' Polly' never matched and `br jr=none` came with Polly Jr. selected and swinging). Polly is gone 2 s after the
    # use (`gone 7167`, Cracker), so the one "Polly" left is Polly Jr.
    acts = [pick("Polly", every=0.5, mx=16), w(0.5)]
    acts += lread("jr", "return (UnitName('target') == 'Polly' and UnitHealth('target') > 0) and 'br jr=here' or 'br jr=none'", "Polly Jr. as the client sees her before the attack: selected, alive", wait=0.5)
    acts += [mark("a"), lua("trtA = GetTime() return 'br a clock'", "the clock of the attack")]
    acts += fight_to("pk", ["Polly"], 1, 40, "PO3: the lead attacks Polly Jr. (a swing once in reach): her first aggro says 66149 and 66150", mx=240)
    acts += [hold_until("trtA", 4, mk="a4")]
    acts += lread("ps", "return trtsayat('66149', trtC, 0, (trtA - trtC) + 3.5) .. ' ' .. trtsayat('66150', trtC, 0, (trtA - trtC) + 3.5)",
                  "PO3: 66149 and 66150 in the record from the cracker's use to a+3 (Polly Jr. may pull on her own before the attack: the first aggro is either)")
    chk = [E("br jr=here", "lua", after="jr", before="jre", mn=1, premise=True,
             quote="Polly Jr. is there before the attack (the client selects her, alive, just before it); otherwise the Cracker step made none and this step cannot be judged"),
           sayE("ps", "66149", "PO3: Polly Jr.'s first aggro says 66149 (\"Mmmmm-mmmmm... Enormous chemically altered cracker...\", `tb:49-77`; broadcast text, benilla's, unverified): in the record up to a+3; both modes"),
           sayE("ps", "66150", "PO3: and 66150 (\"What the squawk? Squawk squawk, squawk? SQUAWK!\"); D17")]
    s_ag = Step("Aggro", "Rogo attacks Polly Jr.: her first aggro says 66149 and 66150 (PO3)", acts, chk, timeout=300)

    steps = finish(setup, [accept, s_jewel, s_cr, s_ag])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-polly", "Plundering-the-Plunderers",
        "The Barrens: Rogo opens the Jewel of the Southsea, cracks Polly with the E.C.A.C. and fights Polly Jr. (W2, PO1-PO3)",
        steps, 330, SETUP_WHY, "none", "no hostile stands near the Jewel: the Slimeshell Makrura 29.5 yd off is beyond a level 60's pull, Polly and Polly Jr. are the card's subjects",
        {}, {"quests_rewarded": [2382], "quests_absent": [Q_PO]}, "Rogo", H_ROGO % "2381 is Rogue and Horde only.", [
            "Measures W2, PO1-PO3 (SHEET 5: Setup, Accept, Jewel, Cracker, Aggro; Wrenix 7161, the Jewel 123462, Polly 7167, Polly Jr. 7168, the E.C.A.C. 7970, the quest 2381). PO4 is reading. FALLBACKs: god mode, "
            "the hop to Wrenix, the GM hop to the shore beside the Jewel (Stealth cast there), `.additem 7970`, `.additem 5060` (Thieves' Tools, Pick Lock's tool), `.learn 1804` with `.setskill 633 300 300` (Pick Lock: the Jewel is locked) and `.learn 1787` (Stealth), the reads (`.npc aiinfo`, `.gps`). The accept, the click on the Jewel, the item use "
            "and the fight are a player's, GM off. W2 is read on Polly Jr. in the Cracker step (the Setup reads Wrenix's reply only). The says are benilla's broadcast texts, unverified; the rows say them "
            "too. " + R1_NOTE + " Jewel and Cracker are the core's and read the same on both worlds. "
            "About 5.5 min. RERUN: Polly lasts 900 s: wait for her to leave or kill her; the Jewel respawns after 10 s."])


# ---------------------------------------------------------------------------------------------------------------------------------------- helpers of the escorts
R1_NOTE = ("The rows (updates 20261118190000, 20261118200000, 20261118240000, 20261118250000) are applied and the module fix (fork/1181dev accf0cf32, build d15bd65f on i1 / i2 / w2) is live, so every step is judged on both modes; a world on the old module or without the rows goes red there.")
ORDER_OPEN = ("The open parity differences are open, never accepted: every D the quotes name (the rows' path, event, texts and credits) is a rows defect until the "
              "rows package copies the C++.")


def resp_acts(name, gid):
    """The wait for the subject when he is not there or dead (an earlier run's escort is over and he is gone for his 413 s, or his corpse lies where the escort
    ended: the w1 repeat w1-20261116-002112 hopped to Gilthares' corpse at Ratchet, `seen 3465 hp 0/425`, and a name pick took it). Every 30 s the hop to him again
    (`.go creature`, GM on: the Setup's), so the pick sees him once he is back at his place. No `.respawn`: the server selection is One's own (a Lua ClearTarget
    leaves the server's selection), so the command would answer "select a creature" and respawn nothing; a vanished escort leaves no corpse to select either.
    It runs before the place read, which then reads the place he is back at."""
    n = esc(name)
    return [lua("trtRH = GetTime() trtRHn = 0 return 'br resp armed'", "the wait's clock"),
            until("if UnitName('target') == '%s' and not UnitIsDead('target') then return true end "
                  "if GetTime() - trtRH >= 30 then trtRH = GetTime() trtRHn = trtRHn + 1 SendChatMessage('.go creature %d', 'SAY') end "
                  "TargetByName('%s', true) return false" % (n, gid, n), every=5, mx=100,
                  c="the Setup waits until %s is alive and seen (an earlier run's escort is over: his 413 s respawn), at most 500 s; FALLBACK, the hop to him again every 30 s" % name),
            lua("return 'br resp hops=' .. trtRHn", "recorded: the hops the wait took"), w(3)]


def moved_read(tag):
    return lread(tag, "return 'br moved=' .. tostring(trtMoved)", "the premise: the escort walks (read from the Run step's own test)")


def moved_pre(tag, who):
    return E("br moved=true", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="%s walks (the lead who follows him stood away from his spawn after the accept); otherwise he stands and the step cannot be judged" % who)


def walk_phase(esc_name, key, base, cap, mk, why, fb=60, ns=False):
    """Follow (and defend) the escort until the text `key` is heard, at most `cap` s after the clock `base`, or at once where he does not walk; the clock trt<MK> is the hearing."""
    return [follow_until(esc_name, "trtSay['%s'] ~= nil or GetTime() - %s >= %d or not trtMoved" % (key, base, cap), mk, why, df=True, mx=cap * 2 + 80, fb=fb, ns=ns),
            lua("trt%s = trtSay['%s'] or GetTime() return 'br %s clock'" % (mk.upper(), key, mk), "the clock of %s's hearing (else the cap's)" % key)]


def heard_read(tag, key, base, lo, hi, what):
    return lread(tag, "return trtsayat('%s', %s, %g, %g)" % (key, base, lo - 1, hi + 0.5), what)


# ---------------------------------------------------------------------------------------------------------------------------------------- br-gilthares
def gil_setup():
    return setup_esc("One", GIL, GIL_G, GIL_AT, [], CLS["gil"], ("35", "2"), "Setup: god mode, one hop to Gilthares' cell, his flags and faction before the accept and his AI class read (W2)",
                     "Gilthares at Northwatch Hold", pre=resp_acts(GIL, GIL_G))


def gil_accept():
    return accept_br("One", GIL, GIL_G, Q_GI, QT_GI, "GI1, GI2", says=[("370", 0, 3, "GI1: at the accept he says 370 in Orcish (`tb:182-196`; benilla's text and speaker unverified): the record holds it in acc..acc+3; both modes")],
                     fac=("232", "0"))


def card_gilthares():
    S = step_marks(["Accept", "Run", "Coast", "Ratchet", "End", "Turn-in"])
    setup, accept = gil_setup(), gil_accept()

    # Run: the hold's way out, points 16-18.
    acts = moved_block(GIL, 10, 5, GIL_AT)
    # ns (as the Coast, Ratchet and End phases): r2 had a swing refused for facing in each Run, the defence swinging while the hold's guards circle
    # Gilthares at 0.3-3 yd (i2-20261115-233926 23:43:58.186, w1-20261116-000057 00:04:40.586)
    acts += walk_phase(GIL, "371", "trtAcc", 330, "p16", "the lead follows Gilthares (walking, Start with run false) and defends him against the hold's guards to point 16 (371, then a 30 s wait), at most 330 s after the accept", ns=True)
    acts += lread("r0", "return trtsayat('371', trtAcc, 0, 330)", "GI4: 371 is in the record after the accept")
    acts += walk_phase(GIL, "372", "trtP16", 60, "p17", "he waits 30 s at point 16 out of combat and says 372 at point 17: the lead follows and defends, at most 60 s after 371", ns=True)
    acts += walk_phase(GIL, "373", "trtP17", 60, "p18", "point 18: 373, at most 60 s after 372", ns=True)
    acts += heard_read("r5", "372", "trtP16", 29, 60, "GI5: 372 in p16+29..p16+60 (the 30 s wait of point 16, `swp` 3465 16)")
    acts += lread("r6", "return trtord('372', '373') .. ' ' .. trtnosay('372', trtP16 + 29) .. ' ' .. trtn('374') .. ' ' .. trtn('375') .. ' ' .. trtn('376') .. ' ' .. trtn('377')",
                  "GI6: 373 after 372; GI4: no 372 before p16+29; GI14, recorded: the aggro lines heard on the way")
    acts += esc_read("ge", GIL) + lread("fb", "return 'br fallback guard=' .. tostring(trtGN or 0) .. ' aoe=' .. tostring(trtKA)", "the FALLBACK blows of the step, recorded")
    chk = [E("br moved=true", "lua", after="mv", before="mve", mn=1,
             quote="GI3: after the accept he walks the 54 points of `script_waypoint` 3465 (Start with run false, `tb:192`): the lead, who follows him, stands more than 5 yd from his spawn 10 s "
                   "after the accept; both modes"),
           moved_premise(GIL),
           E("br say371=ok", "lua", after="r0", before="r0e", mn=1,
             quote="GI4: at point 16 he says 371 (`tb:117-128`; benilla's text unverified): in the record after the accept; D2"),
           E("br say372=ok", "lua", after="r5", before="r5e", mn=1,
             quote="GI5: and 372 at point 17, 29-60 s after 371 (the 30 s wait of point 16, `swp` 3465 16; a fight widens it, the window is the wait's plus the fights' 30 s); D2"),
           E("br ord372<373=ok", "lua", after="r6", before="r6e", mn=1,
             quote="GI6: and 373 at point 18 after 372 (`tb:132-134`); D2"),
           E("br nosay372=ok", "lua", after="r6", before="r6e", mn=1,
             quote="GI4: and no 372 before p16 + 29 s (the wait): the record's first 372 is not earlier; D2"),
           esc_premise("ge", GIL), esc_alive(S["Run"], GIL, "gee")]
    s_run = Step("Run", "Orko follows Gilthares out of the hold: he walks, says 371 at point 16, waits 30 s, says 372 and 373 (GI3-GI6)", acts, chk, timeout=700)

    acts = moved_read("mq") + walk_phase(GIL, "378", "trtP18", 600, "p37",
                                         "the coast: the lead follows and defends against the Southsea Freebooters to point 37 (378), at most 600 s after 373 (it came 455 s after it in i1-20261115-203105)", ns=True)
    acts += lread("c7", "return trtsayat('378', trtP18, 0, 600)", "GI7: 378 in the record after 373")
    acts += esc_read("ge", GIL) + lread("n14", "return trtn('374') .. ' ' .. trtn('375') .. ' ' .. trtn('376') .. ' ' .. trtn('377')", "GI14, recorded: the aggro lines 374-377 heard on the coast")
    chk = [moved_pre("mq", GIL),
           E("br say378=ok", "lua", after="c7", before="c7e", mn=1,
             quote="GI7: at point 37 he says 378 (`tb:135-137`, `swp` 3465 37): in the record after 373; D2"),
           esc_premise("ge", GIL), esc_alive(S["Coast"], GIL, "gee")]
    s_coast = Step("Coast", "Gilthares walks the Merchant Coast under the lead's defence and says 378 at point 37 (GI7; the aggro lines are recorded, GI14)", acts, chk, timeout=760)

    acts = moved_read("mq") + walk_phase(GIL, "379", "trtP37", 200, "p47", "Ratchet: the lead follows to point 47 (379), at most 200 s after 378", ns=True)
    acts += lread("c8", "return trtsayat('379', trtP37, 0, 200)", "GI8: 379 in the record after 378")
    acts += esc_read("ge", GIL)
    chk = [moved_pre("mq", GIL),
           E("br say379=ok", "lua", after="c8", before="c8e", mn=1, quote="GI8: at point 47 he says 379 (`tb:138-140`): in the record after 378; D2"),
           esc_premise("ge", GIL), esc_alive(S["Ratchet"], GIL, "gee")]
    s_rat = Step("Ratchet", "Gilthares reaches Ratchet and says 379 at point 47 (GI8)", acts, chk, timeout=300)

    acts = moved_read("mq") + walk_phase(GIL, "380", "trtP47", 150, "h", "the last points: the lead follows to point 53 (380, at the Captain), at most 150 s after 379", ns=True)
    acts += [hold_until("trtH", 3, mk="h3")]
    acts += lread("h0", "return trtsayat('380', trtP47, 0, 150) .. ' ' .. trtq('%s')" % esc(QT_GI), "GI9: 380 in the record, and the quest log's 898 three seconds after it")
    acts += status_read("hs", Q_GI, "GI9: the quest as the server holds it three seconds after 380 (COMPLETE, not rewarded)")
    acts += [hold_until("trtH", 17, mk="h17")]
    chk = [moved_pre("mq", GIL),
           E("br say380=ok", "lua", after="h0", before="h0e", mn=1, quote="GI9: at point 53 he says 380 (`tb:141-145`, `swp` 3465 53): in the record after 379; D3"),
           E("br q=complete", "lua", after="h0", before="h0e", mn=1,
             quote="GI9: and 898 is complete for the player in the quest log (`GroupEventHappens`, `tb:141-145`), 3 s after 380; both modes"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_GI, "chat", after="hs", before="hse", mn=1,
             quote="GI9: and the server holds 898 as COMPLETE, not rewarded (`.quest status`, `Commands.cpp:4276`); D3"),
           E("gone %d " % GIL_E, "wire", after="h", within=17.1, mn=1,
             quote="GI10: at the path's end he is gone, DisappearAndDie (`esc:270-283`, no instant respawn): a wire `gone 3465 ` in h..h+17.1 (a ms delay runs one tick late on the rows; the window opens at h, its lower bound h+7 is not judged); D3"),
           EYES("h", "GI9: Gilthares at the Captain's side at 380 (a shot of the end of the escort)")]
    s_end = Step("End", "Gilthares says 380 at the Captain: 898 is complete for the lead and he is gone (GI9, GI10)", acts, chk, timeout=300)

    s_turn = turnin_step("One", "Captain Thalo'thas Brightsun", BRIGHT_G, Q_GI, QT_GI, "GI12", hop=BRIGHT_G)

    steps = finish(setup, [accept, s_run, s_coast, s_rat, s_end, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-gilthares", "Free-From-the-Hold",
        "The Barrens: Orko escorts Gilthares Firebough from Northwatch Hold to Ratchet and turns in 898 (W2, GI1-GI10, GI12)",
        steps, 1410, SETUP_WHY, "none", "no trash is cleared: the hold's guards and the coast's pirates are the escort's fights, defended by the lead",
        {}, {"quests_rewarded": [], "quests_absent": [Q_GI]}, "Orko", H_ORKO % "898 is Horde only and Gilthares speaks Orcish.", [
            "Measures W2, GI1-GI10, GI12 (SHEET 5: Setup, Accept, Run, Coast, Ratchet, End, Turn-in; Gilthares 3465, the quest 898, Captain Brightsun 3339). GI14, GI17 and GI18 are recorded "
            "(the aggro lines, the escort joining the lead's fight, the pauses), not judged. FALLBACKs: god mode, the hop, the reads "
            "(`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), the clock windows, a `.aoedamage 5000 30` after 60 s of a defence, and the escort's guard (one `.aoedamage 20000 40` once "
            "his hits taken reach 30 % of his 425 health, at most once in 5 s; its count is recorded). The accept, the follow, the defence and the turn-in are a player's, GM off. "
            "Deviations: a window that opens before its mark opens at the step's start; the Run, Coast, Ratchet and End windows are clock windows from the text heard before. Order on one "
            "world: Gilthares is gone for 413 s after this card and after br-gilthares-lost; the Setup waits up to 500 s for him at his cell (his respawn), then its premise is Gilthares alive there. "
            + R1_NOTE + " " + ORDER_OPEN + " Every judged step is expected green on both modes. About 17 min (the coast's fights stretch it: point 37 came 455 s after point 18), up to 8 min more while the Setup waits for his respawn. RERUN: wait 7 min (413 s) after the card or run br-gilthares-lost first. "
            "Not covered: GI11, GI13, GI16, GI19 (time, reading, a second Horde player, nothing is let kill him)."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-gilthares-lost
def card_gilthares_lost():
    S = step_marks(["Accept", "Away", "Back", "Clean"])
    setup, accept = gil_setup(), gil_accept()

    acts = [walk(GIL_MID[0], GIL_MID[1], "GI15: the lead runs west away from his path, first leg (a leg is at most 150 yd; on foot, uphill)"),
            walk(GIL_AWAY[0], GIL_AWAY[1], "the second leg, 136 yd from his cell: over the lost check's 100 yd from Gilthares, who walks north and east")]
    acts += from_point("ad", GIL_AT[0], GIL_AT[1], "the premise that the lead is beyond the lost check's 100 yd from Gilthares' cell")
    acts += fallback_go(FB_GIL_AWAY, "not trtD or trtD < %d" % GIL_AWAY_MIN, "away", "the walk did not bring the lead 110 yd off (a blocked leg): the spot by `.go xyz`, then the player again")
    acts += from_point("ar", GIL_AT[0], GIL_AT[1], "the distance again after the fallback, if it went")
    acts += lread("aw", "return trtD and trtD > %d and 'br ad away' or 'br ad near'" % GIL_AWAY_MIN, "the distance from the cell against the lost check's 100 yd")
    acts += [mark("l"), lua("trtL = GetTime() return 'br l clock'", "the clock of the arrival away"),
             lua("if UnitAffectingCombat('player') then SendChatMessage('.aoedamage 5000 40', 'SAY') return 'br clear=sent' end return 'br clear=none'",
                 "FALLBACK, a fight at the away spot would stop the lost check (it runs out of combat): the foes around die to one named blow, recorded"),
             until("return trtq('%s') == 'br q=failed'" % esc(QT_GI), every=1, mx=25, mk="f",
                   c="the lost check runs every 5 s out of combat (`esc:312-331`): until 898 reads failed (it mostly has already, on the way), at most 25 s"),
             lua("trtF = GetTime() return 'br f clock'", "the clock of the fail"), hold_until("trtL", 8, mk="l8")]
    acts += lread("qf", "return trtq('%s')" % esc(QT_GI), "GI15: the quest log's 898 after the lost check")
    acts += status_read("fs", Q_GI, "GI15: the quest as the server holds it after the loss (FAILED), at away + 8 s")
    chk = [E("move %d " % GIL_E, "wire", any_=["melee by %d " % GIL_E], after=S["Away"], before="l", mn=1, premise=True,
             quote="Gilthares walks or fights when the lead goes: a wire move or melee of 3465 between the step's start and the arrival away (he leaves at the accept and meets "
                   "the hold's guards at once: in i1-20261115-201705 he fought them through the whole run away, `melee by 3465`); otherwise the step cannot be judged (D1: rows have no escort)"),
           E("br ad away", "lua", after="aw", before="awe", mn=1, premise=True,
             quote="the lead stands farther than %d yd (2D) from the cell after the run (136 yd west; his path leaves the cell north and east): beyond the lost check's 100 yd; "
                   "otherwise cannot judge" % GIL_AWAY_MIN),
           E("br q=failed", "lua", after="l", before="qfe", mn=1,
             quote="GI15: the lead is more than 100 yd from his escort and out of combat, so the lost check (every 5 s) fails 898 (`esc:216-247`, `esc:312-331`, `esc:168-180`): the quest log "
                   "reads it failed within 25 s of the arrival away (mostly on the way); both modes"),
           E("Quest ID: %d - [FAILED]" % Q_GI, "chat", after="fs", before="fse", mn=1,
             quote="GI15: and the server holds 898 as FAILED at away + 8 s (`.quest status`, `Commands.cpp:4276`; the window away+6..away+20 holds the read); D5")]
    # His vanishing (ResetEscort, DisappearAndDie) is destroyed only for players inside the visibility range (`Object.cpp:2710`): the lead, 136 yd off,
    # got no `gone 3465` (i1-20261115-201705), so the vanishing is judged in Back, where the lead stands at the cell.
    s_away = Step("Away", "The lead runs 136 yd away from Gilthares: the lost check fails 898 (GI15)", acts, chk, timeout=200)

    acts = lread("bq", "return trtq('%s')" % esc(QT_GI), "the premise: 898 failed in the step before")
    acts += [walk(GIL_MID[0], GIL_MID[1], "the player walks back toward the cell, first leg"), walk(GIL_AT[0] - 5, GIL_AT[1] + 2, "the second leg: 5 yd from the cell")]
    acts += from_point("hm", GIL_AT[0] - 5, GIL_AT[1] + 2, "the place of the wait")
    acts += fallback_go(".go creature %d" % GIL_G, "not trtD or trtD > 15", "home", "the walk did not bring the lead to the cell (a blocked leg): `.go creature` to the cell, then the player again")
    acts += [w(2)] + gps_probe("bk") + [w(18), mark("bke")]
    chk = [E("br q=failed", "lua", after="bq", before="bqe", mn=1, premise=True,
             quote="the quest failed in the step before; otherwise Gilthares never left and the step cannot be judged"),
           F("seen %d " % GIL_E, "wire", after="bk", before="bke",
             quote="GI15: he vanished, ResetEscort and DisappearAndDie (`esc:336-353`, `esc:270-283`), so back at the cell he is not there: no wire `seen 3465 ` in the 20 s of the wait "
                   "(he is gone until his respawn, 413 s; a `.gps` reply is inside the window); D5")]
    s_back = Step("Back", "The lead walks back to the cell: Gilthares is gone until his respawn (GI15)", acts, chk, timeout=200)

    acts = [lua("return trtabandon('%s')" % esc(QT_GI), "cleanup, not judged: the failed 898 is abandoned, so br-gilthares can take it"), w(2)]
    s_clean = Step("Clean", "Cleanup, not judged: 898 abandoned; Gilthares is back after his 413 s respawn, which br-gilthares' Setup waits for", acts, [], timeout=60)

    steps = finish(setup, [accept, s_away, s_back, s_clean])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-gilthares-lost", "Free-From-the-Hold",
        "The Barrens: Orko runs 136 yd away from Gilthares' escort: the lost check fails 898 and he vanishes (W2, GI1, GI2, GI15)",
        steps, 150, SETUP_WHY, "none", "no hostile stands by the walk or the away spot: the Theramore Marines 26 yd off the first leg are friendly to nothing, a fight there is cleared by a named blow",
        {}, {"quests_rewarded": [], "quests_absent": [Q_GI]}, "Orko", H_ORKO % "898 is Horde only and Gilthares speaks Orcish.", [
            "Measures W2, GI1, GI2, GI15 (SHEET 5: Setup, Accept, Away, Back, Clean; Gilthares 3465, the quest 898). FALLBACKs: the hop, god mode, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.quest status`), a `.go xyz` to the away spot or the cell only if a walk is blocked, a `.aoedamage 5000 40` if a fight "
            "stops the lost check at the away spot (recorded). The accept, the run away and the walk back are a player's, on foot in two legs. "
            "SHEET point not followed: the SHEET names 110 yd north-east; the hold's guards stand there, so the away spot is 136 yd west of the cell (uphill, one floor, no spawn within "
            "40 yd). Deviations: the windows that open before their mark open at the step's start. Order on one world: Gilthares is gone for 413 s after this card; the Setups of "
            "both Gilthares cards wait up to 500 s for him at his cell (no `.respawn`: the server selection is One's own). " + R1_NOTE + " "
            + ORDER_OPEN + " Every judged step is expected green on both modes. About 3 min. RERUN: abandon 898 first. Not covered: GI16 (a second Horde player), GI3-GI14 (br-gilthares)."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-shredder
def shr_setup():
    return setup_esc("One", SHR, SHR_G, SHR_AT, [(1105.0, -3100.0, 82.4, 35, "the camp's Venture Co. units within 35 yd of the shredder's start (the ones he would meet at once)")],
                     CLS["shr"], ("69", "2"), "Setup: god mode, the camp around the shredder cleared, one hop to the shredder, his flags and faction before the accept and his AI class read (W2)",
                     "the shredder by the Venture Co. camp", pre=resp_acts(SHR, SHR_G))


def card_shredder():
    S = step_marks(["Accept", "Run", "Ambush", "End", "Turn-in"])
    setup = shr_setup()
    accept = accept_br("One", SHR, SHR_G, Q_SH, QT_SH, "SH1", says=[("298", 0, 3, "SH1: at the accept he says 298 (`tb:692-706`; benilla's text and speaker unverified): the record holds it in acc..acc+3; both modes")],
                       fac=("637", "0"))

    acts = moved_block(SHR, 32, 15, SHR_AT)
    # ns on the shredder's way (as Gilthares's): the camp's Mercenaries meet it on its path, and the lead, who follows it at about 4.5 yd and
    # cannot follow a hostile, stood 5.4 yd from the one it fought (the `face target` reading) when the 9.9 yd swing went off: `swing refused:
    # range` (w1-20261116-055648 05:58:40.917, the static Mercenary at (1095.6, -3061.5)); the C++ run's swing at the same one came from 4.8 yd
    # (w2-20261116-052502 05:26:51.503). The fights on the way are not the subject; the guard's blow ends them
    acts += walk_phase(SHR, "300", "trtAcc", 120, "p9", "the lead follows the shredder (it runs) and defends it, until 300 is heard (start of point 9), at most 120 s after the accept", ns=True)
    acts += heard_read("r2", "299", "trtAcc", 0, 10, "SH2: 299 in acc..acc+10 (point 0)")
    acts += lread("r3", "return trtord('299', '300')", "SH3: 300 after 299")
    acts += esc_read("ge", SHR)
    chk = [E("br moved=true", "lua", after="mv", before="mve", mn=1,
             quote="SH1: after the accept the shredder runs its 25 points (Start with run true, `tb:692-706`): the lead, who follows it, stands more than 15 yd from its spawn 32 s after the accept (points 0-8 stay within 11 yd of the spawn, with waits, `swp` 3439; point 9 comes about 20 s after the accept and point 10 is 23 yd off, w2-20261115-195604); both modes"),
           moved_premise(SHR),
           E("br say299=ok", "lua", after="r2", before="r2e", mn=1, quote="SH2: at point 0 it says 299 (`tb:606-609`): in the record in acc..acc+10; D7"),
           E("br ord299<300=ok", "lua", after="r3", before="r3e", mn=1, quote="SH3: and 300 at the start of point 9 after it (`tb:610-612`, `tb:630-633`); D7"),
           esc_premise("ge", SHR)]
    s_run = Step("Run", "Orko follows the shredder: it runs, says 299 at point 0 and 300 at point 9 (SH2, SH3)", acts, chk, timeout=300)

    acts = moved_read("mq")
    acts += walk_phase(SHR, "301", "trtP9", 150, "amb", "point 17: the Mercenaries are summoned and the first yells 301; the lead follows and defends, at most 150 s after 300", ns=True)
    # the death count starts at the yell, not at the step's start: the camp's static Mercenaries share the name, and the guard's blows on the way to
    # point 17 killed two of them before the summons (i1-20261116-083614: n=2 at 301's hearing, so the defence ended as the ambush began and the
    # shredder died at point 17 on the C++, where the escort waits out the fight)
    acts += [deaths_arm(["Venture Co. Mercenary"])]
    acts += [follow_until(SHR, "trtDT - trtDB >= 2 or GetTime() - trtAMB >= 70 or not trtMoved", "dd", "the ambush is fought: the lead defends the shredder (it pauses) until both Mercenaries have died, "
                          "a FALLBACK `.aoedamage 5000 30` after 45 s of a defence", df=True, mx=220, fb=45)]
    acts += lread("r4", "return trtdies(2) .. ' ' .. trtsayat('301', trtP9, 0, 150) .. ' fallback=' .. tostring(trtKA)", "SH4, SH5: the deaths counted (Mercenary dies lines), 301 in the record, the FALLBACK recorded")
    acts += [until("return trtSay['302'] ~= nil or GetTime() - trtAMB >= 120 or not trtMoved", every=0.5, mx=300, mk="p18", c="SH6: the lead follows to the start of point 18 (302), at most 120 s after the yell"),
             lua("trtP18 = trtSay['302'] or GetTime() return 'br p18 clock'", "the clock of 302 (else the cap's)")]
    acts += lread("r6", "return trtsayat('302', trtAMB, 0, 125) .. ' ' .. trtord('301', '302')", "SH6: 302 after the ambush")
    acts += esc_read("ge", SHR)
    chk = [moved_pre("mq", SHR),
           E("seen 3282 ", "wire", after=S["Ambush"], before="r4", mn=2, without=nostatic(3282, MERC_STATIC),
             quote="SH4: at point 17 two Venture Co. Mercenaries are summoned (`tb:613-619`, `tb:642-649`): at least two wire `seen 3282 ` of units that are not the camp's static spawns, in the step; D7"),
           E("br say301=ok", "lua", after="r4", before="r4e", mn=1, quote="SH4: and the first yells 301 (\"There's the stolen shredder!\", `tb:642-649`): in the record in p9..p9+150; D7"),
           E("br dies>=2", "lua", after="r4", before="r4e", mn=1,
             quote="SH5: the ambush is fought and both Mercenaries die (`esc:252`, the escort pauses): two \"Venture Co. Mercenary dies.\" lines counted from 301's hearing (the camp's static Mercenaries killed before it do not count; the FALLBACK blow, if it fired, "
                   "is recorded in the same read); D7"),
           E("br say302=ok", "lua", after="r6", before="r6e", mn=1, quote="SH6: at the start of point 18 it says 302 (`tb:634-638`) and runs again: in the record after the yell; D7"),
           esc_premise("ge", SHR), esc_alive(S["Ambush"], SHR, "gee")]
    s_amb = Step("Ambush", "The Mercenaries ambush the shredder at point 17: both are summoned, the first yells 301, both die; 302 follows (SH4-SH6)", acts, chk, timeout=500)

    acts = moved_read("mq") + walk_phase(SHR, "305", "trtP18", 200, "e", "the lead follows to point 24; its talk-out is every 5 s out of combat: 303, 304, 305, at most 200 s after 302", ns=True)
    acts += lread("r7", "return trtord('303', '304') .. ' ' .. trtord('304', '305') .. ' ' .. trtsayat('304', trtSay['303'], 3, 7.6) .. ' ' .. trtsayat('305', trtSay['304'], 3, 7.6)",
                  "SH7: 303, 304, 305 in that order, about 5 s apart")
    acts += [until("return trtq('%s') == 'br q=complete' or GetTime() - trtE >= 30" % esc(QT_SH), every=1, mx=40, mk="h", c="SH8: 863 is complete in the quest log in e..e+25 (mark h)"),
             lua("trtH = GetTime() return 'br h clock'", "the clock of the completion")]
    acts += lread("h0", "return trtq('%s')" % esc(QT_SH), "SH8: the quest log's 863")
    acts += [hold_until("trtH", 3, mk="h3")] + status_read("hs", Q_SH, "SH8: the quest as the server holds it three seconds after the completion (COMPLETE, not rewarded)")
    acts += [hold_until("trtH", 21.1, mk="h21")]
    acts += lread("pl", "return trtpil(trtH, 3, 21.1)", "SH9: the Pilot's says, counted in h+3..h+21.1 (the speaker; the two texts 1045 and 1046 are unverified)")
    acts += [hold_until("trtH", 46, mk="h46")]
    chk = [moved_pre("mq", SHR),
           E("br ord303<304=ok", "lua", after="r7", before="r7e", mn=1, quote="SH7: 303 comes before 304 (`tb:651-669`, out of combat, every 5 s); D7"),
           E("br ord304<305=ok", "lua", after="r7", before="r7e", mn=1, quote="SH7: and 304 before 305; D7"),
           E("br say304=ok", "lua", after="r7", before="r7e", mn=1, quote="SH7: 304 comes 3-7.6 s after 303 (about 5 s apart); D7"),
           E("br say305=ok", "lua", after="r7", before="r7e", mn=1, quote="SH7: and 305 3-7.6 s after 304; D7"),
           E("br q=complete", "lua", after="h0", before="h0e", mn=1,
             quote="SH8: then 863 is complete for the player (`tb:670-683`, `GroupEventHappens`): the quest log reads it complete in e..e+25; both modes"),
           E("Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_SH, "chat", after="hs", before="hse", mn=1, quote="SH8: and the server holds 863 as COMPLETE, not rewarded (`.quest status`); D8"),
           E("seen 3451 ", "wire", after="e", within=27, mn=1,
             quote="SH8: Pilot Wizzlecrank 3451 is summoned beside the shredder (`tb:670-683`, `obj:2206`): a wire `seen 3451 ` in e..e+27; both modes"),
           E("br pilot=2", "lua", after="pl", before="ple", mn=1,
             quote="SH9: and the Pilot's own EventAI says 1045 at 6 s and 1046 at 12 s (`aie` 345101 / 345102): two says by the Pilot in h+3..h+21.1 (the speaker counted; the texts are unverified); D8"),
           E("gone %d " % SHR_E, "wire", after="h", within=47.1, mn=1,
             quote="SH10: 40 s at point 24, then the escort ends, DisappearAndDie (`swp` 3439 24, `esc:270-283`): a wire `gone 3439 ` in h..h+47.1 (a ms delay runs one tick late on the rows); D8")]
    s_end = Step("End", "The shredder talks out at point 24 (303-305), 863 is complete and the Pilot comes; it is gone after 40 s (SH7-SH10)", acts, chk, timeout=400)

    s_turn = turnin_step("One", "Sputtervalve", SPUTTER_G, Q_SH, QT_SH, "SH15", hop=SPUTTER_G)

    steps = finish(setup, [accept, s_run, s_amb, s_end, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-shredder", "The-Escape",
        "The Barrens: Orko escorts Wizzlecrank's Shredder: the ambush at point 17, the talk-out at point 24, 863 complete (W2, SH1-SH10, SH15)",
        steps, 750, SETUP_WHY, "cleared: the camp's Venture Co. units within 35 yd of the shredder's start (`.aoedamage 5000 35`, a GM blow)",
        "the units around the shredder's start would meet the lead at once; the units along the path are the escort's fights",
        {}, {"quests_rewarded": [858], "quests_absent": [Q_SH]}, "Orko", H_ORKO % "863 has no race gate; the Barrens are Horde ground and Ratchet is neutral.", [
            "Measures W2, SH1-SH10, SH15 (SHEET 5: Setup, Accept, Run, Ambush, End, Turn-in; the shredder 3439, the Pilot 3451, Sputtervalve 3442, the quest 863). FALLBACKs: god mode, the "
            "clear, the hop, the reads (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`), the clock windows, a `.aoedamage 5000 30` after "
            "45 s of a defence (recorded), and the escort's guard (one `.aoedamage 20000 40` once its hits taken reach 30 % of its 496 health). The accept, the follow, the defence and the "
            "turn-in are a player's. The `seen 3282` count leaves out the camp's static spawns (20721-20735) by their wire guids. Deviations: windows that open before their mark open at "
            "the step's start. Order on one world: the shredder is gone for 413 s after this card (the Setup waits up to 500 s for it). " + R1_NOTE + " "
            + ORDER_OPEN + " Every judged step is expected green on both modes. About 6 min, up to 8 min more while the Setup waits for the shredder's respawn. RERUN: wait 7 min. Not covered: SH11-SH14."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-affray
def card_affray():
    S = step_marks(["Accept", "Start", "Fray", "Will", "Turn-in"])
    klan = ("Klannoc Macleod", KLA_G)
    setup = setup_esc("One", TWG, TWG_G, TWG_AT, [], CLS["twg"], ("35", "0"), "Setup: god mode, one hop to Twiggy at the ring, his flags and faction and his AI class read (W2), then to Klannoc",
                      "Twiggy at the Affray ring",
                      extra=([say(".go creature %d" % KLA_G, "FALLBACK, setup: the second hop, to Klannoc 24 yd off (the accept's click needs reach)"), w(8)], []))
    accept = accept_br("One", klan[0], KLA_G, Q_AF, QT_AF, "AF-accept", says=[],
                       more=[F("seen 6240 ", "wire", after=S["Accept"], before="ae", without=[" hp 0/"],
                               quote="AF1: at rest the ring holds no challenger: no wire `seen 6240 ` from the step's start to the accept's end (they are summoned by the event only)")])

    acts = [say(".gm off", "One is a player again (a repeat; the area trigger does not fire for a GM)"), w(2),
            say(".go creature %d" % TWG_G, "FALLBACK: the hop back to Twiggy inside the ring, 9 yd from the trigger (the walk from Klannoc stops at the ring's edge: "
                "walked 13.6 of 29.9 yd, blocked at X -1695.5 Y -4330.0, w2-20261115-193858)"), w(8), mark("t0"),
            walk(-1679.3, -4329.0, "the lead walks south-east into trigger 522 (-1679.3, -4329.0, radius 4), 9 yd across the ring's floor"),
            lua("trtT = GetTime() return 'br t clock'", "the clock of the arrival in the trigger")]
    acts += [hold_until("trtT", 9, mk="t9")]
    acts += lread("a1", "return trtsayat('124', trtT, -6, 4.1) .. ' ' .. trtn('125')", "AF1: 124 within the arrival (the walk ends in the trigger; the say is at the trigger's firing, up to 6 s before the clock)")
    chk = [E("br say124=ok", "lua", after="a1", before="a1e", mn=1,
             quote="AF1: with 1719 incomplete and Twiggy within 30 yd the trigger starts the event and Twiggy says 124 (`tb:536-552`, `tb:371-383`; benilla's text unverified); both modes"),
           E("seen 6240 ", "wire", after="t0", within=14.1, mn=6, without=[" hp 0/"],
             quote="AF2: six Affray Challengers are summoned at the ring (`tb:385-402`, 600 s or dead, faction 35, the spawning flag): six wire `seen 6240 ` in t..t+14.1 (a ms delay runs one tick late on the rows); D9")]
    s_start = Step("Start", "The lead walks into trigger 522: Twiggy says 124 and six challengers appear (AF1, AF2)", acts, chk, timeout=120)

    acts = lread("fp", "return trtyes('124')", "the premise: Twiggy said 124 in the step before (the event started)")
    acts += [deaths_arm(["Affray Challenger"]), lua("trtC125 = nil trtT125 = nil trtFB = nil trtFBn = 0 return 'br fray armed'", "the fray tick starts clean"), A({"melee": True}, "the lead holds melee with the challenger that turned hostile")]
    acts += [until("if not trtCnt['124'] and GetTime() - trtT > 20 then return true end return trtfa('Affray Challenger', 6)", every=0.5, mx=500, mk="f6", face=True,
                   c="AF3, AF4: the lead fights only the challenger that turned hostile (a nearest-enemy pick after each 125, the swing once in reach); a challenger that lives 20 s after its 125 ends by one "
                     "named FALLBACK `.aoedamage 2000 30` (recorded); until six have died, at most 250 s"),
             lua("trtF6 = trtLD or GetTime() return 'br f6 clock'", "the clock of the sixth death"), A({"melee": False}, "the melee goes")]
    # the sixth death's 126 and corpse removal come on the module's 2.5 s check (`tb:416-433`): r3 read 0.4 s after the death and had five of each
    # (w2-20261116-014111: `hp- 6240 0/866` 01:45:03.709, the read 01:45:04.109, `gone 6240` 01:45:07.996)
    acts += [hold_until("trtF6", 6, mk="f6h")]
    acts += lread("fr", "return trtn('125') .. ' ' .. trtn('126') .. ' ' .. trtdies(6) .. ' ' .. trtnth('125', 1, trtT, 3, 9.1) .. ' ' .. trtgap('125', 2, 23, 28.1) .. ' ' .. trtgap('125', 3, 23, 28.1) "
                      ".. ' ' .. trtgap('125', 4, 23, 28.1) .. ' ' .. trtgap('125', 5, 23, 28.1) .. ' ' .. trtgap('125', 6, 23, 28.1) .. ' fallback=' .. tostring(trtFBn or 0)",
                  "AF3, AF4: the counts of 125 and 126, the deaths, the first 125 in t+3..t+9 and the gaps of 23-28 s, the FALLBACK recorded")
    chk = [E("br heard124=yes", "lua", after="fp", before="fpe", mn=1, premise=True,
             quote="the event started in the step before (Twiggy said 124); otherwise there is no fray to judge"),
           E("br n125=6", "lua", after="fr", before="fre", mn=1,
             quote="AF3: every 25 s Twiggy says 125 and the next challenger turns hostile (`tb:403-409`, `tb:453-466`): six 125 in the record; D9"),
           E("br nth125#1=ok", "lua", after="fr", before="fre", mn=1, quote="AF3: the first in t+4..t+8 (the clock of the arrival, a second wider each way, one tick more at the end); D9")] \
        + [E("br gap125#%d=ok" % i, "lua", after="fr", before="fre", mn=1, quote="AF3: the %dth 125 comes 24-27 s after the one before (23-28.1 s with the runner's marks and the rows' tick); D9" % i) for i in range(2, 7)] + [
           E("br dies>=6", "lua", after="fr", before="fre", mn=1,
             quote="AF4: six \"Affray Challenger dies.\" lines (a kill by the lead prints its own \"slain\" line, which is not counted) (`tb:416-433`); D9"),
           E("br n126=6", "lua", after="fr", before="fre", mn=1,
             quote="AF4: and Twiggy says 126 for each death (`tb:416-433`, within 2.5 s): six 126 in the record; D9"),
           E("gone 6240 ", "wire", after=S["Fray"], before="fr", mn=6,
             quote="AF4: and each corpse is removed within 4 s (`tb:416-433`): six wire `gone 6240 ` in the step; D9")]
    s_fray = Step("Fray", "The challengers come one by one every 25 s; the lead kills each; Twiggy says 125 and 126 (AF3, AF4)", acts, chk, timeout=400)

    acts = lread("wp", "return trtyes('125')", "the premise: the fray ran (a 125 was said)")
    acts += [deaths_arm(["Big Will"]), A({"melee": True}, "the lead holds melee with Big Will")]
    acts += [until("return trtSay['123'] ~= nil or GetTime() - trtF6 >= 75", every=0.5, mx=170, mk="w", c="AF5, AF6: Big Will walks to the ring and turns hostile 15 s later, saying 123, at most 75 s after the sixth death"),
             lua("trtW = trtSay['123'] or GetTime() return 'br w clock'", "the clock of 123")]
    acts += [until("trtft({'Big Will'}, 1, 90, 4) return trtDT - trtDB >= 1 or (trtNone or 0) >= 4", every=0.5, mx=300, mk="d", face=True,
                   c="AF7: the lead fights Big Will (the swing once in reach); a FALLBACK `.aoedamage 2000 30` after 90 s of the fight, at most 150 s"),
             lua("trtD = trtLD or GetTime() return 'br d clock'", "the clock of the death"), A({"melee": False}, "the melee goes"), hold_until("trtD", 8, mk="d8")]
    acts += lread("wl", "return trtsayat('123', trtF6, 15, 70.1) .. ' ' .. trtsayat('127', trtD, -1, 6.1) .. ' ' .. trtq('%s') .. ' ' .. trtdies(1)" % esc(QT_AF),
                  "AF5-AF7: 123 after the sixth death, 127 after Big Will's death, the quest log's 1719, the death counted")
    acts += status_read("ws", Q_AF, "AF7: the quest as the server holds it after Big Will (COMPLETE, not rewarded)")
    chk = [E("br heard125=yes", "lua", after="wp", before="wpe", mn=1, premise=True, quote="the fray ran in the step before (a 125 was said); otherwise Big Will is not summoned and the step cannot be judged"),
           E("seen 6238 ", "wire", after=S["Will"], before="w", mn=1, without=[" hp 0/"],
             quote="AF5: after the sixth the Big Will 6238 is summoned (`tb:467-476`, 300 s or dead) and walks to the ring: a wire `seen 6238 ` before 123; D9"),
           E("br say123=ok", "lua", after="wl", before="wle", mn=1, quote="AF6: 15 s later Will turns hostile and says 123 to the player (`tb:477-485`): in the record 15-70 s after the sixth death; D9"),
           E("br dies>=1", "lua", after="wl", before="wle", mn=1, quote="AF7: \"Big Will dies.\" (`tb:486-496`); D9"),
           E("br say127=ok", "lua", after="wl", before="wle", mn=1, quote="AF7: Twiggy says 127 within 6 s of the death and the event resets; D9"),
           E("br q=complete", "lua", after="wl", before="wle", mn=1, quote="AF7: 1719 is complete in the quest log by the kill (core kill credit); both modes"),
           E("Quest ID: %d - [COMPLETE]" % Q_AF, "chat", after="ws", before="wse", mn=1, quote="AF7: and the server holds 1719 as COMPLETE (`.quest status`, `Commands.cpp:4276`); D9"),
           EYES("d", "AF7: Big Will's corpse at the ring after the fray (a shot)")]
    s_will = Step("Will", "Big Will comes after the sixth, says 123, dies; Twiggy says 127 and 1719 is complete (AF5-AF7)", acts, chk, timeout=500)

    s_turn = turnin_step("One", klan[0], KLA_G, Q_AF, QT_AF, "AF8", hop=KLA_G)

    steps = finish(setup, [accept, s_start, s_fray, s_will, s_turn])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-affray", "The-Affray",
        "The Barrens: Orko fights The Affray at the Crossroads: six challengers, Big Will, 1719 (W2, AF1-AF8)",
        steps, 330, SETUP_WHY, "none", "no hostile stands at the ring: the spectators are friendly, the Muck Frenzies swim in the pit below",
        {}, {"quests_rewarded": [1718], "quests_absent": [Q_AF]}, "Orko", H_ORKO % "1719 is Warrior only and any race; Orko is the Warrior.", [
            "Measures W2, AF1-AF8 (SHEET 5: Setup, Accept, Start, Fray, Will, Turn-in; Twiggy 6248, Klannoc 6236, the trigger 522, the challengers 6240, Big Will 6238, the quest 1719). AF10 (the ambient "
            "roars and cheers) is recorded by the wire, not judged. FALLBACKs: god mode, the three hops (Twiggy for the AI read, Klannoc for the accept, Twiggy again 9 yd from the trigger, since the ring's edge stops a walk from Klannoc), the reads (`.npc info`, `.npc aiinfo`, "
            "`.quest status`), the clock windows, and a `.aoedamage 2000 30` only if a challenger lives 20 s after its 125 (one per 125, counted) or Big Will lives 90 s (one). The accept, "
            "the walk into the trigger, the fights and the turn-in are a player's, GM off (the trigger does not fire for a GM). Deviations: the windows that open before their mark open at the "
            "step's start; the first 125 window is read against the arrival's clock. Open module fixes this card does not meet (SHEET 8.2 items 1-3: Twiggy's reset paths "
            "start a wave with no event, a missing challenger carries its count into the next event, Reset leaves the summons): a player meets them by dying or leaving mid event, by a challenger "
            "lost from the ring, or by Twiggy's evade; this card plays one whole event from rest with one god-mode lead who stays, so none of those paths runs and no step reads them. They stay "
            "open fixes, named here, never accepted; a card for them needs a lead who dies or logs out mid event. " + R1_NOTE
            + " " + ORDER_OPEN + " Every judged step is expected green on both modes. About 5.5 min. RERUN: Twiggy respawns after 275 s; wait 5 min. Not covered: AF9-AF13."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-sarilus
SAR, SAR_E, SAR_G = "Sarilus Foulborne", 3986, 15084
SAR_AT = (319.0, -2263.8, 243.1)
SAR_SPOT = (336.0, -2281.0)  # 24 yd from him on the pool's terrace; his Burning Blade neighbours die to the clear (radius 20 does not reach him)
SAR_NEAR = (327.4, -2272.3)  # 12 yd from him, the floor rises continuously from the spot
SAR_MELEE = (321.1, -2265.9)  # 3 yd from him on the line from the spot: a level 60 pulls a creature 25 or more levels below only inside 5 yd (`Creature.cpp` GetAttackDistance)
SAR_MELEE_Z = FLOOR.z(1, SAR_MELEE[0], SAR_MELEE[1], 243.0, "3 yd from Sarilus Foulborne on the pool's terrace (the walk's end)")


def card_sarilus():
    S = step_marks(["Fight"])
    setup = setup_esc("One", SAR, SAR_G, (SAR_SPOT[0], SAR_SPOT[1], 239.4), [(SAR_SPOT[0], SAR_SPOT[1], 239.4, 20, "the Burning Blade units around the pool's terrace, within 20 yd of the spot (Sarilus is 24 yd off)")],
                      CLS["sar"], None, "Setup: god mode, the units around the spot cleared, one hop to the terrace 24 yd from Sarilus, his AI class read (W2)", "the terrace 24 yd from Sarilus Foulborne",
                      hop=FLOOR.go(1, SAR_SPOT[0], SAR_SPOT[1], 239.4, "24 yd from Sarilus Foulborne on the pool's terrace"), near=False, rad=6)

    acts = [deaths_arm([SAR]), mark("a"), lua("trtA = GetTime() return 'br a clock'", "the clock of the pull"),
            walk(SAR_NEAR[0], SAR_NEAR[1], "the lead walks 12 yd toward Sarilus (the floor rises continuously)"),
            walk(SAR_MELEE[0], SAR_MELEE[1], "and on to 3 yd from him: his aggro (a level 60 pulls him only inside 5 yd), the fight; no swing yet (he must live 20 s)"),
            hold_until("trtA", 36, mk="a36", mx_extra=60)]
    acts += lread("c0", "return 'br fought=' .. (UnitAffectingCombat('player') and 'yes' or 'no')", "the premise: the lead is in the fight with him")
    acts += fight_to("k", [SAR, "Minor Water Guardian"], 1, 60, "DR1, DR2 done: the lead kills Sarilus (and the guardians he summons are fought as they come)", mx=400)
    acts += [mark("kend")] + lread("kd", "return trtdies(1)", "the death of Sarilus counted")
    chk = [E("br fought=yes", "lua", after="c0", before="c0e", mn=1, premise=True, quote="the lead is in combat 36 s after the pull's start (Sarilus aggroed him); otherwise the pull did not happen and the step cannot be judged"),
           E("seen 3950 ", "wire", after="a", within=36, mn=2, without=[" hp 0/"],
             quote="DR1: Sarilus summons through 6490 every 9 s, the first in 1.5-9 s, and buffs each summon (`tb:1449-1472`): at least two wire `seen 3950 ` (Minor Water Guardian) in a..a+36: "
                   "the walk in (about 4 s), then both spells take 3 s to cast (cast time index 14) and wait for each other, so the second summon lands at the aggro + 27 s at the latest; both modes"),
           E("spell 20806 by 3986", "wire", after="a", within=36, mn=3,
             quote="DR2: he casts Frostbolt 20806 every 3.5-4.5 s after a cast starts (`tb:1474-1480`, a 3 s cast): at least three wire `spell 20806 by 3986` in a..a+36; D18"),
           E("br dies>=1", "lua", after="kd", before="kde", mn=1, quote="the lead kills Sarilus Foulborne: \"Sarilus Foulborne dies.\" is counted; on both worlds"),
           EYES("a36", "DR1: Sarilus and his water guardians around the lead (a shot)")]
    s_fight = Step("Fight", "One pulls Sarilus: he summons water guardians and casts Frostbolt for 36 s, then One kills him (DR1, DR2)", acts, chk, timeout=500)

    steps = finish(setup, [s_fight])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-sarilus", "Sarilus-Foulborne",
        "Dreadmist Peak: One pulls Sarilus Foulborne: his water guardians and Frostbolts, then his death (W2, DR1, DR2)",
        steps, 120, SETUP_WHY, "cleared: the Burning Blade units within 20 yd of the terrace spot (`.aoedamage 5000 20`, a GM blow; Sarilus is 24 yd off)",
        "the units around the spot would pull with him; the clear does not reach him", {}, {"quests_rewarded": [], "quests_absent": []}, "One",
        "Lead faction: One (Human Paladin, Alliance): Sarilus' only quest, 1017, is Alliance, and he is hostile to both factions.", [
            "Measures W2, DR1, DR2 (SHEET 5: Setup, Fight; Sarilus Foulborne 3986, the Minor Water Guardians 3950). FALLBACKs: god mode, the clear, the hop, the reads (`.npc aiinfo`, `.gps`), a `.aoedamage 5000 30` "
            "after 60 s of the kill's fight (recorded). The pull (a walk in to 3 yd: a level 60 pulls him only inside 5 yd), the 36 s of standing in his fire and the kill are a player's, GM off; the lead swings only after the "
            "windows' 36 s (he must live 20 s or more to summon twice: his 573 health dies in seconds to a level 60). Deviations: the SHEET's a..a+20 are a..a+36 (the walk in, and the "
            "3 s casts of 6490 and 20806, which wait for each other: the second summon can land at the aggro + 27 s). Order on one world: br-principal first "
            "(its clear does not reach him), this card after. " + R1_NOTE + " Every step is expected green on both modes. "
            "About 2 min. RERUN: he respawns after 413 s."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-principal
PR_SPOT = (342.2, -2287.2)


def card_principal():
    S = step_marks(["Sample"])
    ex = ([SELF, w(0.5), say(".additem 15842", "FALLBACK, setup: the sampler (item 15842): the quest 6127 is a Druid's, no Druid lead exists"), w(1.5)], [])
    setup = setup_lite("One", [(PR_SPOT[0], PR_SPOT[1], 240.0, 20, "the Burning Blade units around the pool, within 20 yd of the spot (Sarilus is 33 yd off and stays)")],
                       FLOOR.go(1, PR_SPOT[0], PR_SPOT[1], 240.0, "the pool's far side, 8 yd from the pool, 33 yd from Sarilus"), (PR_SPOT[0], PR_SPOT[1], 240.2), 6,
                       "Setup: god mode, the units around the spot cleared, one hop to the pool's far side, the sampler by GM", "the pool at Dreadmist Peak",
                       mid=(ex[0] + [pick(SAR, every=0.5, mx=16), w(0.5)] + aiinfo_record("ai", SAR + " (33 yd off: his class is the world's mode)") + [clear_target(), w(0.5)],
                            ex[1]))

    acts = [deaths_arm(["Burning Blade Toxicologist"]), mark("u"), lua("trtU = GetTime() return trtuse(15842) and 'br sampler used' or 'br sampler missing'", "DR3: the player uses the sampler at the pool (spell 19565, focus 1004)"),
            until("return trtcount(15843) > 0", every=0.5, mx=24, mk="u2", c="DR4: the sample (item 15843) is in the bags, at most 12 s after the use"), w(0.5)]
    acts += lread("it", "return 'br item15843=' .. trtcount(15843)", "DR4: the bag scan: the sample 15843")
    acts += fight_to("tx", ["Burning Blade Toxicologist"], 3, 25, "DR3: the three Toxicologists attack the player; the lead fights them (they die; Demon Skin, Drain Life are their own rows)", mx=120)
    acts += [hold_until("trtTX", 1, mk="tx1")]
    acts += lread("td", "return trtdies(3)", "DR3: the Toxicologists' deaths counted (\"Burning Blade Toxicologist dies.\")")
    chk = [E("seen 12319 ", "wire", after="u", within=12, mn=3, without=[" hp 0/"],
             quote="DR3: the sampler at the pool (spell 19565, focus 1004) sends event 5246: three Burning Blade Toxicologists 12319 are summoned at the pool, 120 s or dead, attacking the player "
                   "(`tb:1515-1541`, `go` 19464): three wire `seen 12319 ` in u..u+12 (SHEET: u..u+4, the cast's time added); both modes"),
           E("br dies>=3", "lua", after="td", before="tde", mn=1, quote="DR3: and the three die: three \"Burning Blade Toxicologist dies.\" lines (a FALLBACK `.aoedamage 5000 30` after 25 s, recorded); D19"),
           E("br item15843=1", "lua", after="it", before="ite", mn=1, quote="DR4: the same spell creates the sample 15843 (core): one in the bags; both worlds")]
    s_sample = Step("Sample", "Orko samples the pool: three Toxicologists come and die, the sample 15843 is made (DR3, DR4)", acts, chk, timeout=240)

    steps = finish(setup, [s_sample])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-principal", "The-Principal-Source",
        "Dreadmist Peak: Orko takes the pool's sample: the event's three Toxicologists, then the sample (DR3, DR4)",
        steps, 120, SETUP_WHY, "cleared: the Burning Blade units within 20 yd of the spot (`.aoedamage 5000 20`, a GM blow; Sarilus is 33 yd off and stays for br-sarilus)",
        "the units around the pool would pull while the sampler is used", {}, {"quests_rewarded": [], "quests_absent": []}, "Orko",
        H_ORKO % "6127 is a Horde Druid quest and no Druid lead exists; the sampler is added by GM and the event needs no quest.", [
            "Measures DR3, DR4 (SHEET 5: Setup, Sample; the pool GO 19464, the sampler 15842, the sample 15843, the Toxicologists 12319). FALLBACKs: god mode, the clear, the hop, `.additem 15842` "
            "(item class -1, race -1, `w0505`: no Druid lead), a `.aoedamage 5000 30` after 25 s of the Toxicologists' fight (recorded). The sampler's use and the fight are a player's, GM off. "
            "Deviations: the SHEET's u..u+4 is u..u+12 (the sampler's spell 19565 casts for 3 s, cast time index 14, and the event fires at its end). W2 is recorded, not judged: the Setup reads `.npc aiinfo` on Sarilus 33 yd off with a plain wait (his class is the world's mode; after br-sarilus he is dead for 413 s and the reply is \"select a creature\", which blocks nothing); the event's summons are not templates this card picks. Order on one world: before br-sarilus. "
            + R1_NOTE + " Every step is expected green on both modes; the sample's item reads the same on both. "
            "About 2 min. RERUN: the pool needs no reset."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-jorn
JOR, JOR_G = "Jorn Skyseer", 13949
JOR_AT = (-2382.8, -1922.7, 95.9)
JO_OPT = "Blessing of the Wind"


def card_jorn():
    S = step_marks(["Talk", "Bless", "Again"])
    ex = ([SELF, w(0.5), say(".unaura 16618", "FALLBACK, setup: no Spirit of the Wind on the player, so the option is offered"), w(1.5)], [])
    setup = setup_esc("One", JOR, JOR_G, JOR_AT, [], None, ("83", "3"), "Setup: god mode, one hop to Jorn, Spirit of the Wind removed, his flags and faction read, the reply of `.npc aiinfo` recorded (he has no AI of his own)",
                      "Jorn Skyseer at Camp Taurajo", extra=ex)

    acts = [pick(JOR, every=0.5, mx=16), w(0.5), click(JOR_G, "the player's click on Jorn opens his gossip"), w(1.5)]
    acts += lread("g1", "return trtgossip()", "JO1, JO2: the gossip page: its options and its text are recorded (benilla's frames, unverified)")
    chk = [E(JO_OPT, "lua", after="g1", before="g1e", mn=1,
             quote="JO1: with 3580 rewarded and no Spirit of the Wind on the player the option \"Jorn, I need another Blessing of the Wind!\" is offered (`tb:1546-1562`; benilla's text unverified, a substring); both modes"),
           E("still wandering around", "lua", after="g1", before="g1e", mn=1,
             quote="JO2, the fixed module (SHEET 8.2 item 7): with 3580 rewarded and no Spirit of the Wind the page shown is his own page 90152 (\"Oh, you're still wandering "
                   "around? ...\", npc_text 90152, benilla's text unverified, a substring), sent once with the option (`tb:1555`, `tb:1560`), on both modes: the module fix and the rows send it once; the page text is recorded")]
    s_talk = Step("Talk", "Orko talks to Jorn: the option for another Blessing of the Wind is listed (JO1, JO2)", acts, chk, timeout=90)

    acts = [mark("b"), lua("trtB = GetTime() return trtgsel('%s') and 'br sel=ok' or 'br sel=none'" % JO_OPT, "JO3: the player selects the option"), w(1.5), SELF, w(0.5), mark("bl"),
            say(".list auras", "FALLBACK, a GM read: the player's auras at b + 2.5 s"), w(2), mark("ble"), NO_TARGET, w(0.5)]
    chk = [E("br sel=ok", "lua", after="b", before="bl", mn=1, premise=True, quote="the option was listed and selected; otherwise the blessing cannot be asked for and the step cannot be judged (rows, D20)"),
           E("id: 16618", "chat", after="bl", before="ble", mn=1,
             quote="JO3: the option makes the player cast Spirit of the Wind 16618 on himself (`tb:1564-1576`; `.list auras` replies \"id: 16618 eff: ...\"): the aura is on the player in b..b+4; both modes")]
    s_bless = Step("Bless", "Orko selects the option: Spirit of the Wind 16618 is on him (JO3)", acts, chk, timeout=90)

    acts = [clear_target(), w(0.5), pick(JOR, every=0.5, mx=16), w(0.5), click(JOR_G, "the player's click on Jorn opens his gossip again"), w(1.5)]
    acts += lread("g3", "return trtgossip()", "JO4: the gossip page with the aura on the player: no option (recorded)")
    chk = [E("br gossip n=", "lua", after="g3", before="g3e", mn=1, premise=True, quote="the gossip frame answered (the read printed); otherwise Jorn's dialog did not open and the step cannot be judged"),
           F(JO_OPT, "lua", after="g3", before="g3e",
             quote="JO4: with Spirit of the Wind on the player there is no option (`tb:1551`; the rows have none either): the second page lists no \"Blessing of the Wind\"; the page's read is inside the window; both worlds")]
    s_again = Step("Again", "Orko talks to Jorn again with the aura: no option is listed (JO4)", acts, chk, timeout=90)

    steps = finish(setup, [s_talk, s_bless, s_again])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-jorn", "Jorn-Skyseer",
        "Camp Taurajo: Orko asks Jorn Skyseer for another Blessing of the Wind: the option, the aura, and no option while it lasts (W2, JO1-JO4)",
        steps, 100, SETUP_WHY, "none", "no hostile stands near Jorn: Camp Taurajo's guards are friendly",
        {}, {"quests_rewarded": [3580], "quests_absent": []}, "Orko",
        H_ORKO % "Jorn is a Horde NPC and 3580 is Tauren only, so it is set by `quests_rewarded = [3580]`.", [
            "Measures W2, JO1-JO4 (SHEET 5: Setup, Talk, Bless, Again; Jorn Skyseer 3387, gossip menu 1242, the aura 16618). JO5 is reading. FALLBACKs: god mode, the hop, `.unaura 16618`, the reads "
            "(`.npc info`, `.npc aiinfo`, `.list auras`, `.gps`). The click and the select are a player's, GM off. W2 is the reply of `.npc aiinfo` only (Jorn has no AI of his own: the module changes "
            "his gossip, not an AI). The gossip frame, the option's text and the page's text are benilla's and recorded in every read. " + R1_NOTE + " Again reads green on both (no option either way). "
            "Talk's JO2 judges the fixed page (SHEET 8.2 item 7): 90152 is sent once and the option casts 16618 and closes the window, on both modes. About 1.5 min. RERUN: the aura lasts; Setup removes it."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-fissure
FI_AT = (-1275.5, -3012.4, 71.2)
FI_FAR = (-1290.5, -3012.4)  # 15 yd due west of the object, on the pool's floor (71.8)
FI_NEAR = (-1278.5, -3012.4)  # 3 yd west of the object on the same line; the floor stays at 71.1-71.8, so a swim at the start's depth ends within 1 yd of the object's height


def card_fissure():
    S = step_marks(["Near"])
    ex = ([SELF, w(0.5), say(".unaura 17775", "FALLBACK, setup: no Air Bubbles on the player, so the fissure gives it"), w(1.5)], [])
    ex = (ex[0] + [pick("Oasis Snapjaw", every=0.5, mx=16), w(0.5)] + aiinfo_record("ai", "the Oasis Snapjaw (an AggressorAI on both worlds: the reply only shows the command answers)")
          + [say(".aoedamage 5000 20", "FALLBACK, the trash: the Snapjaw 8.8 yd from the spot (15 yd from the fissure) dies (a GM blow)"), w(2), clear_target(), w(0.5)],
          ex[1])
    setup = setup_lite("One", [],
                       FLOOR.go(1, FI_FAR[0], FI_FAR[1], 71.8, "15 yd west of the Bubbling Fissure on the pool's floor (the water stands at 87.7)"), (FI_FAR[0], FI_FAR[1], 71.8), 6,
                       "Setup: god mode, the Snapjaw cleared, one hop 15 yd from the fissure at its depth, Air Bubbles removed", "the Bubbling Fissure", mid=ex)

    acts = [walk(FI_NEAR[0], FI_NEAR[1], "FI1: the player swims to 3 yd from the fissure, level at the floor's depth (the pool's water stands at 87.7 over a floor of 71.1-71.8; a swim from the bank above stayed 6.6 yd off in 3D, w2-20261115-195457)"), mark("n"), lua("trtN = GetTime() return 'br n clock'", "the clock of the arrival"),
            hold_until("trtN", 3, mk="n3"), SELF, w(0.5), mark("nl"), say(".list auras", "FALLBACK, a GM read: the player's auras at n + 3.5 s"), w(2), mark("nle"), NO_TARGET, w(0.5)]
    chk = [E("id: 17775", "chat", after="nl", before="nle", mn=1,
             quote="FI1: the nearest player within 5 yd without Air Bubbles 17775 gets it (`tb:1578-1600`; `.list auras` replies \"id: 17775 eff: ...\"): the aura is on the player 3 s after the arrival; "
                   "the trigger creature is a rows-world helper only, nothing to judge")]
    s_near = Step("Near", "Orko walks to the Bubbling Fissure: Air Bubbles 17775 is on him (FI1)", acts, chk, timeout=120)

    steps = finish(setup, [s_near])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-fissure", "Bubbling-Fissure",
        "The Barrens: Orko walks up to the Bubbling Fissure: it gives him Air Bubbles (FI1)",
        steps, 60, SETUP_WHY, "cleared: the Oasis Snapjaw 8.8 yd from the spot (`.aoedamage 5000 20`, a GM blow)", "the Snapjaw stands 9 yd from the spot and 15 yd from the fissure and would pull on the swim",
        {}, {"quests_rewarded": [], "quests_absent": []}, "Orko", H_ORKO % "877 is a Horde quest; the fissure serves the nearest player.", [
            "Measures FI1 (SHEET 5: Setup, Near; the fissure GO 3737, guid 14509, the aura 17775). FI2 and FI3 are not covered (one player; the core's quest use). FALLBACKs: god mode, the clear, the hop, "
            "`.unaura 17775`, the reads (`.list auras`, `.gps`, and `.npc aiinfo` on the Snapjaw, recorded with a plain wait, not judged: the fissure is an object with no AI class to read, the Snapjaw's "
            "AggressorAI is the same on both worlds, and a Snapjaw dead from an earlier run leaves the reply \"select a creature\", which blocks nothing). The swim in is a player's, GM off; the hop starts it at the fissure's depth on the pool's floor, because the fissure (z 71.2) lies under 16 yd of water (the map's liquid at 87.7) and the reach is 5 yd in 3D. " + R1_NOTE
            + " The trigger creature is a rows-world helper only; nothing is judged on it. About 1 min."])


# ---------------------------------------------------------------------------------------------------------------------------------------- br-stalker
STA, STA_G = "Razormane Stalker", 14448
STA_AT = (-4055.13, -1858.32, 93.7)


def card_stalker():
    S = step_marks(["Hold"])
    setup = setup_esc("One", STA, STA_G, STA_AT, [], CLS["sta"], None, "Setup: god mode, one hop to a lone Razormane Stalker's spawn (alone within 35 yd), his AI class read (W2)", "a lone Razormane Stalker", near=False, rad=15)

    acts = [until("return UnitAffectingCombat('player') and true or false", every=0.5, mx=240, mk="a",
                  c="the stalker pulls the lead (the lead waits at its spawn and swings no blow: god mode keeps him alive); it patrols (`.npc aiinfo` reads WAYPOINT_MOTION_TYPE, "
                    "wire `move 3457 walk to -4023.0 -1848.0`, 33 yd off) and came back 41 s after the hop in w2-20261115-194948, so at most 120 s"),
            lua("trtA = GetTime() return 'br a clock'", "the clock of the pull"),
            hold_until("trtA", 41, mk="a41", mx_extra=60)]
    acts += lread("hd", "return 'br held=' .. (UnitAffectingCombat('player') and 'yes' or 'no')", "the premise: the lead is still in the fight at a + 41 s")
    acts += [deaths_arm([STA])]
    acts += fight_to("k", [STA], 1, 40, "the lead kills the stalker after the count (a swing once in reach)", mx=240)
    chk = [E("br held=yes", "lua", after="hd", before="hde", mn=1, premise=True, quote="the stalker fought the lead for the 40 s hold; otherwise it never pulled and the step cannot be judged"),
           E("spell 15667 by 3457", "wire", after="a", within=40, mn=3, mx=4,
             quote="RS2: Sinister Strike 15667 first at 8 s, then every 15 / 12 / 15 s (`tb:1329`, `tb:1340-1348`): three or four wire `spell 15667 by 3457` in a..a+40; D22: rows cast spell 1758 from "
                   "spell list 34570 (first at 6 s, then by the list's 1.25-1.35 s tick), recorded"),
           EYES("a", "RS1: the stalker at the pull (a shot; a stealthed unit is not readable by the client)")]
    s_hold = Step("Hold", "A Razormane Stalker pulls Orko: Sinister Strike three or four times in 40 s (RS2)", acts, chk, timeout=500)

    steps = finish(setup, [s_hold])
    assert [s.name for s in steps[1:]] == list(S)
    add("br-stalker", "Razormane-Stalker",
        "The Barrens: a Razormane Stalker fights Orko for 40 s: its Sinister Strike timing (W2, RS1, RS2)",
        steps, 220, SETUP_WHY, "none", "no other spawn stands within 35 yd of this stalker (guid 14448); the 17 stalkers are 20-150 yd apart",
        {}, {"quests_rewarded": [], "quests_absent": []}, "Orko", H_ORKO % "the stalkers are the Razormane of the Horde's Barrens.", [
            "Measures W2, RS1 (a shot), RS2 (SHEET 5: Setup, Hold; Razormane Stalker 3457, guid 14448 at (-4055.1, -1858.3)). RS3 is the template aura on both. FALLBACKs: god mode, the hop, the reads "
            "(`.npc aiinfo`, `.gps`), a `.aoedamage 5000 30` after 40 s of the kill's fight (recorded). The pull and the kill are a player's, GM off; the lead waits at the spawn for the stalker's patrol to bring it back (it walks a path: the Setup reads it alive, not near), and swings nothing during the 40 s. "
            + R1_NOTE + " Every step is expected green on both modes. "
            "About 2-4 min. RERUN: the stalker respawns after 413 s."])


# ---------------------------------------------------------------------------------------------------------------------------------------- render
def lt(s, lead):
    return re.sub(r"\bOne\b", lead, s) if lead != "One" else s


def prep_steps(c):
    """Marks are unique per card (a mark a later step sets again is renamed in that step) and every `eyes` check has its own shot, taken right after
    the action that sets the mark the check names (the shot's label is the eyes name)."""
    seen = set()
    for i, st in enumerate(c.steps):
        mine = [d["mark"] for (d, cm) in st.actions if "mark" in d]
        ren = {m: "%s_%d" % (m, i) for m in set(mine) if m in seen}
        if ren:
            acts = []
            for (d, cm) in st.actions:
                d = dict(d)
                if d.get("mark") in ren:
                    d["mark"] = ren[d["mark"]]
                if d.get("after") in ren:
                    d["after"] = ren[d["after"]]
                acts.append((d, cm))
            st.actions = acts
            for d in st.checks:
                for k in ("after", "before", "eyes"):
                    if d.get(k) in ren:
                        d[k] = ren[d[k]]
        seen.update(d["mark"] for (d, cm) in st.actions if "mark" in d)
        for d in st.checks:
            if "eyes" not in d:
                continue
            mk = d["eyes"]
            lab = mk + "v"
            at = len(st.actions)
            for j, (a, cm) in enumerate(st.actions):
                if a.get("mark") == mk:
                    at = j + 1
                    break
            ins = [(lua_act("CameraZoomOut(10) return 'zoom'"), "out again right before the shot"), ({"wait": 0.5}, None), ({"mark": lab}, None),
                   ({"shot": lab}, "the shot named after the mark (recorded, not read as a check)")]
            st.actions = st.actions[:at] + ins + st.actions[at:]
            d["eyes"] = lab
            seen.add(lab)


def lua_act(code):
    return {"lua": code}


# a card's own later rows updates (the landed stamps); the other cards keep theirs unchanged
ROWS_UPDATES_BY_CARD = {"br-shredder": ["rows:20261118500000"]}


def render(c):
    prep_steps(c)
    lead = c.lead
    L = []
    L.append("# GENERATED by test-cases/The-Barrens/br_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/The-Barrens/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# " + c.lead_line)
    L.append("# Plays like a player: the quest dialogs, the follow, the fights, the clicks, the item use and the loot where the flow can be played; GM only for the setup "
             "(`.gm`, `.god`, `.go` to the place, the clears) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.list auras`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", hdr_world(c.lead_line, "")):
        L.append(ln)
    for ln in wrap_comment("# ", ORDER_NOTE):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", lt(h, lead)):
            L.append(ln)
    L.append("")
    L.append(("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items())) if c.expect_fail else "expect_fail = {}")
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr("clear" if c.trash.startswith("cleared") else "n/a"))
    L.append('trash_why = %s' % jstr(lt(c.trash_why, lead)))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-the-barrens"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "br"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["The-Barrens"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-the-barrens/",')
    L.append("]")
    L.append('dungeon = "The Barrens"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-the-barrens/", "trt:crates/trt/", "rows:20261118190000", "rows:20261118200000", "rows:20261118240000", "rows:20261118250000"] + ROWS_UPDATES_BY_CARD.get(c.cid, []):
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    if any(a.get("mark") == "ai" for st in c.steps for (a, cm) in st.actions):
        L.append("lab = false")
    else:
        L.append("fresh = false      # open world: no instance, nothing saved to reset")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % lead)
    L.append("group = false")
    L.append("")
    if c.setup["quests_rewarded"] or c.setup["quests_absent"]:
        L.append("[setup]")
        L.append("quests_rewarded = %s" % tv(c.setup["quests_rewarded"]))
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
        L.append("card_text = %s" % jstr(lt(st.text, lead)))
        if st.control:
            L.append("control = true")
        if st.timeout:
            L.append("timeout = %d" % st.timeout)
        L.append("actions = [")
        for (d, cm) in st.actions:
            line = "  %s," % tv(d)
            if cm:
                line += "   # " + lt(cm, lead)
            L.append(line)
        L.append("]")
        if st.checks:
            L.append("checks = [")
            for d in st.checks:
                d = dict(d)
                if "quote" in d:
                    d["quote"] = lt(d["quote"], lead)
                L.append("  %s," % tv(ordered(d)))
            L.append("]")
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, setup, lead, lead_line, header):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.trash, self.trash_why, self.expect_fail, self.setup = setup_why, trash, trash_why, expect_fail, setup
        self.lead, self.lead_line, self.header = lead, lead_line, header
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, setup, lead, lead_line, header):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, setup, lead, lead_line, header))


def main():
    card_gilthares_lost()
    card_gilthares()
    card_shredder()
    card_affray()
    card_counterattack()
    card_fizzule()
    card_mission()
    card_polly()
    card_principal()
    card_sarilus()
    card_jorn()
    card_fissure()
    card_stalker()
    card_counterattack_talk()
    assert [c.cid for c in CARDS] == ORDER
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
