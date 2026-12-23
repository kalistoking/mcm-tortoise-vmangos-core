#!/usr/bin/env python
"""Feralas test cards (FE1 box 2): the generator of test-cases/Feralas/*/<card>/card.toml.

Spec: test-cases/Feralas/SHEET.md (section 1 rows are cited in the quotes; section 5.1 is the card spec; 9.1 / 9.2 are this build's
notes and the lab’s answers to section 6). One card per zone event, the same file on a C++ world (mod-zone-feralas loaded) and on a rows world.
`python test-cases/Feralas/fe_cards.py` writes; `--check` writes nothing and exits 1 when a file differs.
"""
import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Feralas"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Feralas"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Feralas/fe_cards.py"

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
ATT_ANY = "attack start by %d on "  # a unit may already fight someone else when One pulls: any victim
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"

# ---------------------------------------------------------------- TOML writing


# ---------------------------------------------------------------- TOML writing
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


# ---------------------------------------------------------------- actions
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


def click(guid, c=None):
    """A click on a creature by its database guid (a stop of the run if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def click_object(guid, c=None):
    """A right-click on a gameobject by its database guid: `{ click = { object = N } }` (a bare number is a creature's guid,
    trt card.rs ClickTarget). The client's own route: a locked object is opened by the lock's spell, an unlocked one used."""
    return A({"click": {"object": guid}}, c)


def walk_to(x, y, c=None):
    return A({"walk_to": [x, y]}, c)


def esc(name):
    """A unit name inside a Lua '...' literal. Round 1 (SHEET 9.4): trt's slot renamer (`slot.rs` `map_text`) turns every whole-word
    One / Two / Three of a card string into the slot's name, so "Elder 'One Eye'" became "Elder 'Onem Eye'" and no pick matched. A base
    name inside a unit name is split into two literals ('...On' .. 'e...'), which the renamer passes and Lua joins."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=1, mx=8):
    """Select a unit as a player: re-pick until it is the target."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def pick_alive(name, every=1, mx=8):
    """Select a living unit of that name: a corpse of the same name is passed over. TargetByName takes the nearest unit of the
    name, a corpse too (SFK round 1: the second voidwalker pick kept the first one's corpse), so a dead pick goes on by
    the player's tab (TargetNearestEnemy skips corpses) and a living pick of another name tabs on; trtPA (the last tick's time)
    tells a new pick, which starts by the name again."""
    n = esc(name)
    return until("local n = '%s' "
                 "if UnitName('target') == n and not UnitIsDead('target') then trtPA = nil return true end "
                 "if trtPA and GetTime() - trtPA < 3 and UnitExists('target') and not UnitIsDead('target') then "
                 "trtPA = GetTime() TargetNearestEnemy() return false end "
                 "trtPA = GetTime() TargetByName(n, true) if UnitIsDead('target') then TargetNearestEnemy() end "
                 "if UnitName('target') == n and not UnitIsDead('target') then trtPA = nil return true end return false" % n,
                 every=every, mx=mx)


def clear_target():
    return lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")


# ---------------------------------------------------------------- checks
def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, without=None, premise=False, literal=False, when=None, when_log=None, per_caster=False, per_unit=False):
    d = {"expect": text}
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
      before=None, premise=False, literal=False, any_=None, latest=None):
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
    d["quote"] = qt("P" if premise else "F", quote)
    return d


def FERR(after, quote="a console error while the card plays"):
    return {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}


# ---------------------------------------------------------------- steps and cards
class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control


class Card:
    def __init__(self, cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, role="dps", setup=None):
        self.setup = setup or {}  # {"quests_rewarded": [..], "quests_absent": [..]}
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "reload" | "held"
        self.header = header or []
        self.timeout = timeout or timeout_of(est)
        self.runs = runs or ("i2 (or i1 / w2)", "i3 (or w1)")  # the C++ run, the rows run (SHEET 5)
        self.role = role
        self.companion = companion or []  # the bots of the party: ["Two"] makes party One + Two, grouped
        self.trash_why = trash_why or ("the card plays at one spot (a boss's spawn, reached by a hop) and nothing is cleared (the party is "
                                       "god): a trash unit that joins the fight is a fight with a god, and no window reads an entry "
                                       "but the card's own")


def timeout_of(seconds):
    return int(math.ceil((seconds * 1.3 + 150) / 10.0)) * 10


def duration_of(seconds):
    return "s" if seconds < 120 else "m" if seconds < 600 else "l" if seconds < 1800 else "x"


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


GM_OFF = [say(".gm off"), w(1), say(".gm visible on"), w(1)]


WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-zone-feralas loaded: i1, i2, w2) and on a rows world (the module "
             "not loaded: i3, w1; 230, SHEET 9.2). The world picks the mode; the card neither cleans nor switches it. The Setup records "
             "the world: W2 (`.npc aiinfo` at the card's own unit names the module's class where the module runs and CreatureEventAI "
             "where the rows run). W3 (the same reply's AIName) is '' on a C++ world and EventAI on a rows world for the six AI units "
             "(the lab, point 1), so it agrees with the class and is only recorded. W1 (the startup line `[mod-zone-feralas] ... registered`) "
             "is a log read for the lab, not a card clause.")

ROWS_DEFECTS = ("A clause quoted with a D number (SHEET 1.11, corrected by 9.3) is a rows defect: red on a rows "
                "world until the rows are fixed, green on a C++ world. Every other clause is green on both worlds.")

ROWS_PENDING = ("Both states (the SR / HQ / AZ convention): BEFORE the rows fix (sql/d6/feralas_as_rows.sql as it stands, 15c05c6ce) the clauses "
                "quoted D3, D9, D10, D19 and D21 are red on a rows world and green on a C++ world; AFTER the rows fix (D3: the bell's line restarts "
                "the 60 s wander; D9: condition 777452 on the phase step too; D10: a 25681 sent with the pull; D19: condition 738 on 777508's "
                "FAIL_QUEST; D21: a mana-victim condition on 799745) every clause is green on both worlds. The card's own line below names the reds "
                "it carries. D11 is no defect (SHEET 9.3 F1).")


def DQ(n, text):
    """A rows-defect clause's quote: the D number first, then both states (SHEET 9.3)."""
    return "%s: red on a rows world until the rows fix, green on a C++ world. %s" % (n, text)


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Feralas/fe_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Feralas/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", "The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run "
                                 "is a rows defect (SHEET.md 8.2), a red C++ run is a module defect (the FE2 list). A premise that fails is "
                                 "`nelze posoudit`, not red. " + ROWS_DEFECTS + " " + ROWS_PENDING):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    if c.companion:
        L.append("companion = [%s]   # the bots of the party; trt's \"Parta\" step brings them in and groups them"
                 % ", ".join("{ name = %s, role = %s }" % (jstr(n), jstr(c.role)) for n in c.companion))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "fe"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Feralas"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-feralas/",')
    L.append("]")
    L.append('dungeon = "Feralas"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-feralas/", "rows:Feralas", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-feralas"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(["One"] + list(c.companion)))
    L.append("group = %s" % ("true" if c.companion else "false"))
    L.append("")
    if c.setup:
        L.append("[setup]")
        for k in ("quests_rewarded", "quests_absent"):
            if k in c.setup:
                L.append("%s = %s" % (k, tv(c.setup[k])))
        L.append("")
    for st in c.steps:
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in st.actions:
            if "shot" in d and "+" not in d["shot"]:  # a shot is read through the mark of the same name (`eyes` names a mark)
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


CRLF = chr(13) + chr(10)  # the generators, the SHEETs and the cards are CRLF in this tree


def put(path, text):
    old = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            old = f.read()
    nl = CRLF if (old is not None and CRLF in old) else "\n"
    text = text.replace(CRLF, "\n").replace("\n", nl)
    if old == text:
        return
    DIRTY.append(path)
    if CHECK_ONLY:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def write_card(c):
    put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))


def update_map(cards):
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = [x for x in raw.split(nl) if x != ""]
    head, rows = lines[0], [x.split("\t") for x in lines[1:]]
    mine = {c.cid for c in cards}
    gone = {cid for _g, cid in RETIRED}
    kept = [r for r in rows if r[0] not in mine and r[0] not in gone]
    # only my rows are placed: each goes after the last row whose (dungeon, group, id) is not greater; no other row moves
    for c in sorted(cards, key=lambda c: (DUNGEON, c.group, c.cid)):
        key = (DUNGEON, c.group, c.cid)
        at = 0
        for i, r in enumerate(kept):
            if (r[1], r[2], r[0]) <= key:
                at = i + 1
        kept.insert(at, [c.cid, DUNGEON, c.group])
    text = nl.join([head] + ["\t".join(r) for r in kept]) + nl
    if text != raw:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)


MELEE_ON = A({"melee": True}, "the player holds melee on him")
MELEE_OFF = A({"melee": False}, "the hold ends")
# a player who stands and watches an event looks at it. The runner's `face` turns One to the selected unit; a wait_for
# cannot face, so the faces sit before and between the long waits.
FACE = A({"face": "target"}, "the player turns to the unit he has selected, so the run shows the event")


def use_object(guid, c=None):
    """The GM verb for a use of a gameobject (CMSG_GAMEOBJ_USE straight from the hand): `{ use = { object = N } }`."""
    return A({"use": {"object": guid}}, c)

def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    return out


CARDS = []


def add(cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, role="dps", setup=None):
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, trash_why, runs, companion, role, setup))


def gm_on():
    return [say(".gm on"), w(1)]


def player():
    """GM off: One is a player again (GM visible on, so a unit sees One as it sees any player)."""
    return list(GM_OFF)


# Opus review 9.3 F1 (Hateforge round 1, SHEET 9.5 on fork 5d091209f): `StopAttack()` is a nil global in benilla (the Lua call fails and
# stops nothing), and `{ melee = true }` holds facing and range but starts no swing; the hold's end (`melee = false`) is the stop.


def att(entry):
    return ATT_ANY % entry


def T(att_line, text, p0, span, quote, since="p", mn=1, **kw):
    """A timed line: the window starts p0 s after the first `attack start` (the wire line `att_line`) and lasts `span` s."""
    return E(text, after=since, anchor=att_line, plus=p0, within=span, mn=mn, quote=quote, **kw)


def timeline(*pts):
    """Marks at seconds after the last mark set: pts = ("name", seconds) in ascending order; the waits between them are made here."""
    acts, t = [], 0
    for m, s in pts:
        if s > t:
            acts.append(w(s - t))
            t = s
        acts.append(mark(m))
    return acts


def stamp(var):
    return lua("%s = GetTime() return 'stamp %s'" % (var, var), "the card's clock: %s is now" % var)


def hold_until(var, secs, every=0.5):
    """Hold the step until `secs` seconds after the stamp `var` (a wait_for cannot place a window; the clock can)."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + 45) / every))


def at(var, secs, mk, every=0.5):
    """The card's clock: hold until `secs` seconds after the stamp `var`, then set the mark (a wait_for cannot place a window)."""
    return [hold_until(var, secs, every), mark(mk)]


# ================================================================ Feralas: units, places and the cards' Lua
# Every number below is cited from SHEET 1 (rows), the lab’s section 6 (test-cases/Feralas/SHEET.md 9.2) or the old b305*/b307* cards
# (calibrated on i1 / i2 / i3 runs of 2026-10-24 .. 25; the run ids sit in their comments, now retired with them).
RETIRED_FE = [("_events", c) for c in ("b305s1", "b305s1c", "b305s2", "b305s2c", "b305s9", "b305s9c", "b307g", "b307gc", "b307k1",
                                       "b307k1c", "b307k2", "b307k2c", "b307s", "b307sc")] + \
             [("Mushgog", "b307m"), ("Mushgog", "b307mc"), ("Razza", "b307r"), ("Razza", "b307rc"), ("Skarr", "b307u"), ("Skarr", "b307uc")]

G_SHAY, G_GREGAN, G_KINDAL, G_STAND = 2569561, 50145, 50005, 50061  # Shay, Gregan, Kindal, Griniblix's spot on the stands (z 159.7)
G_SPRITE = 50062  # the first Captured Sprite Darter (the cage, 12 of them: 50062-50073)
G_SPRITES = list(range(50062, 50074))
G_BOSS = {"Mushgog": 1173150, "The Razza": 1173152, "Skarr the Unbreakable": 1173151}  # the arena floor (event 35 / 37 / 36)
DOOR_GO = 50029  # the Cage Door, template 143979 (the key opens it)
DOOR_XY = (-4533.17, 808.743)  # sql/base gameobject 50029
KINDAL_XY = (-4481.82, 858.533)  # spawn 50005
FAR_SHAY = ".go xyz -2971.3 2721.2 52.5 1"  # 144 yd from Shay: far enough to lose her, inside the 250 yd the map updates (old b305s9c)
FAR_KINDAL = ".go xyz -4589.5 914.7 61.1 1"  # spawn 50776's spot: 121 yd from Kindal (over the 100 yd of the lost check, inside 250)
HOME_KINDAL = ".go xyz -4481.8 858.5 74.6 1"
FALL = "FALLBACK, setup: %s"
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"

LUA_FE = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_WHISPER', 'CHAT_MSG_SYSTEM' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "else trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end trtLog = '' return 'watch' end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtsel(n) ClearTarget() TargetByName(n, true) return tostring(UnitName('target')) end "
    "function trtshay() return trtsel('Shay Leafrunner') end "
    "function trtq(t) for i = 1, GetNumQuestLogEntries() do local ti, lv, tg, hd, co, dn = GetQuestLogTitle(i) "
    "if ti == t then return 'qlog ' .. t .. ' done=' .. tostring(dn) end end return 'qlog ' .. t .. ' absent' end "
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtgossip() local o = { GetGossipOptions() } local s = '' for i = 1, table.getn(o), 2 do s = s .. '[' .. tostring(o[i]) .. ']' end "
    "return 'text=' .. tostring(GossipGreetingText:GetText()) .. ' opts=' .. s .. ' merchant=' .. tostring(MerchantFrame:IsVisible() and true or false) end "
    "function trtgsel(x) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do "
    "if string.find(tostring(o[i]), x, 1, true) then SelectGossipOption((i + 1) / 2) return 'sel+ ' .. x end end return 'sel- ' .. x end "
    "function trtobj() for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) if t == 'Screecher Spirits' then "
    "SelectQuestLogEntry(i) local s = '' for j = 1, GetNumQuestLeaderBoards() do s = s .. '[' .. tostring(GetQuestLogLeaderBoard(j)) .. ']' end "
    "return 'obj=' .. s end end return 'obj=none' end "
    "function trtbell() for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:9189:') then UseContainerItem(b, s) return 'bell=used' end end end return 'bell=no item' end "
    "function trtbellcold() for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:9189:') then local st = GetContainerItemCooldown(b, s) if st and st > 0 then return true end "
    "UseContainerItem(b, s) return false end end end return false end "
    "function trtkey() for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:12301:') then return 'key=yes' end end end return 'key=no' end "
    "function trtdp(tag, x, y, lo, hi) if not trtGX then return tag .. ' nogps' end "
    "local d = math.sqrt((trtGX - x) * (trtGX - x) + (trtGY - y) * (trtGY - y)) "
    "return tag .. ' ok=' .. ((d >= lo and d <= hi) and 'yes' or 'no') .. ' d=' .. math.floor(d) end "
    "function trtdq(tag, lo, hi) if not (trtGX and trtPX) then return tag .. ' nogps' end return trtdp(tag, trtPX, trtPY, lo, hi) end "
    "function trtpos() SetMapToCurrentZone() local x, y = GetPlayerMapPosition('player') return x, y end "
    "function trtS() local x, y = trtpos() trtSX, trtSY = x, y return string.format('S %.4f %.4f', x, y) end "
    "function trtB() local x, y = trtpos() trtBX, trtBY = x, y return string.format('B %.4f %.4f', x, y) end "
    "function trtwhere() local x, y = trtpos() local ds = (x - trtSX) ^ 2 + (y - trtSY) ^ 2 "
    "local dsb = (trtBX - trtSX) ^ 2 + (trtBY - trtSY) ^ 2 if ds > dsb / 16 then return 'boss' end return 'stand' end "
    "return 'helpers'")


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


def lvl(n):
    return lua("TargetUnit('player') local l = UnitLevel('player') if l < %d then SendChatMessage('.levelup '..(%d - l), 'SAY') end "
               "return 'level '..l..' race '..tostring(UnitRace('player'))" % (n, n), "FALLBACK, setup: the level")


def as_gm():
    return [say(".gm on"), w(1), say(".god on"), w(1)]


def as_player(c=None):
    """GM off, god on (a god cannot die and the bosses and followers still see a player: GM visible on)."""
    return [say(".gm off", c), w(1), say(".god on"), w(1), say(".gm visible on"), w(1)]


def self_pick(c="the GM command's target is One himself (`.quest add` / `.quest remove` take the server's selection)"):
    return lua("TargetUnit('player') return 'self'", c)


QUEST_TITLE = {3909: "The Videre Elixir", 3520: "Screecher Spirits", 2845: "Wandering Shay", 2969: "Freedom for All Creatures"}


def quest_clear(qid, c=None):
    """`.quest remove` repeated until the log has no such quest: `.quest add` over a quest already held makes a second log slot, and one
    remove takes one slot (Azshara SHEET 9.4 R3). The selection is One (self_pick before it)."""
    why = "repeated until the quest is gone from the log (a duplicate slot needs a second remove, Azshara 9.4 R3)"
    return until("return string.find(trtq('%s'), ' absent', 1, true) ~= nil" % QUEST_TITLE[qid], every=2, mx=5, sayc=".quest remove %d" % qid,
                 c=(c + "; " + why) if c else why)


def lab_proof(name, tag=""):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (the selection reaches the server before `.npc aiinfo`),
    then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), clear_target(), w(0.5)]


def w2_checks(classes, nm, tag=""):
    """W2 (the class names the mode) and W3 (the AIName of the same reply, '' on a C++ world and EventAI on a rows world, 230 point 1):
    both premises, neither asserted: the card is the same on both worlds."""
    first, rest = classes[0], classes[1:]
    return [E(first, "chat", any_=rest or None, after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s; neither, and the world cannot be judged" % (nm, " or ".join(classes))),
            E("AIName: ", "chat", after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W3: the `.npc aiinfo` reply came (its AIName is '' on a C++ world, EventAI on a rows world, 230 point 1; recorded, "
                    "the class tells the mode)")]


def seen(entry, after, before, why):
    return E("seen %d hp" % entry, after=after, before=before, mn=1, premise=True, quote=why)


def gps_read(sel_lua, mk):
    """Select a unit (the GM command acts on the server's selection), then `.gps`: the reply's X Y Z land in trtGX / trtGY / trtGZ."""
    return [lua(sel_lua), w(0.5), mark(mk), say(".gps", GPS), wait_for("chat", "X: ", 20, after=mk), w(0.5)]


def dist_probe(tag, sel_lua, lo, hi):
    """The distance between One and the selected unit from two `.gps` reads (One first, then the unit): the line
    `<tag> ok=yes d=N` says whether it lies in [lo, hi] yards. One stands still while it runs."""
    acts = gps_read("TargetUnit('player') return 'self'", tag + "a")
    acts += [lua("trtPX = trtGX trtPY = trtGY return 'one at ' .. tostring(trtPX)")]
    acts += gps_read(sel_lua, tag + "b")
    acts += [mark(tag + "r"), lua("return trtdq('%s', %g, %g)" % (tag, lo, hi)), w(0.7)]
    return acts


def click_unit(guid):
    return click(guid)


def heard_any(texts):
    return [t for t in texts]


GOSSIP_CLOSE = lua("CloseGossip() CloseMerchant() return 'closed'")
TRASH_FE = ("the card plays at one spot of the open world; nothing is cleared (the party is god): another unit that joins is a unit that "
            "cannot hurt a god, and no window reads an entry but the card's own")


def accept_loop(t="", c=None):
    """The player's accept: the click opens the quest frame, the loop presses Accept (a 2 s tick, up to 10 ticks) and stamps the accept
    (trtA, the card's clock for every timed window: the C++ and the rows start their timers at the accept)."""
    return until("local r = trtaccept() if r == 'accepted' then trtA = GetTime() end return r == 'accepted'", every=2, mx=10, mk="acc" + t, c=c)


# ================================================================ fe-gregan
def card_gregan():
    acts = [mark("s0")] + as_gm() + [lvl(50), lua(LUA_FE, "the card's Lua helpers: the chat record, quest log, gossip, `.gps` reads"),
                                     lua("return trtwatch()", "the chat record and the `.gps` watcher are armed"),
                                     say(".go creature %d" % G_SHAY, FALL % "Shay's live spot (W2 is read at her: Gregan has no AI of his own)"), w(6)]
    acts += lab_proof("Shay Leafrunner")
    acts += [mark("gh"), say(".go creature %d" % G_GREGAN, FALL % "Gregan's camp (the open world, nothing is passed)"), w(6),
             self_pick(), quest_clear(3909, FALL % "One without The Videre Elixir (an earlier run may have left it)"),
             lua("return trtq('The Videre Elixir')")] + as_player() + [w(1, "F1: the read's line lands before the window's end mark"), mark("su")]
    chk = w2_checks(["npc_shay_leafrunnerAI", "CreatureEventAI"], "Shay Leafrunner")
    chk.append(seen(7774, "s0", "su", "the wire's first look at Shay at the hop (W2 is read at her); otherwise cannot judge"))
    chk.append(seen(7775, "gh", "su", "the wire's first look at Gregan (spawn 50145, sql/base) at the hop; otherwise cannot judge"))
    chk.append(E("qlog The Videre Elixir absent", "lua", after="gh", before="su", mn=1, premise=True,
                 quote="One has no The Videre Elixir (3909); otherwise cannot judge"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "the world proof at Shay (W2, W3: Gregan has no AI of his own), then Gregan's camp; One has no 3909", acts, chk)

    a = [mark("c1"), click_unit(G_GREGAN), w(3), lua("return 'noquest ' .. trtgossip()"), w(1), shot_("no-option"), GOSSIP_CLOSE, w(4,
         "the step outlasts the 8 s windows after c1")]
    c = [E("name's Gregan", "lua", after="c1", within=8, mn=1, quote="GR1: the greeting is text 2433 (\"Hi there! The name's Gregan. What can I do for ya?\"; `fe:43`, gossip_menu 1802 -> 2433)"),
         F("Buy somethin", "lua", after="c1", within=8, quote="GR2: without 3909 incomplete there is no \"Buy somethin', will ya?\" option (`fe:39`, condition 777451)"),
         E("merchant=false", "lua", after="c1", within=8, mn=1, quote="GR2: and no vendor window opens by itself")]
    st_nq = Step("No quest", "Without The Videre Elixir: the click greets (\"The name's Gregan\") and lists no \"Buy somethin'\" option; no vendor window", a, c)

    a = [self_pick(), say(".quest add 3909", FALL % "The Videre Elixir (3909) taken: the giver is not what is tested"), w(2),
         mark("q2"), lua("return trtq('The Videre Elixir')"), w(1),
         mark("c2"), click_unit(G_GREGAN), w(3), lua("return 'quest1 ' .. trtgossip()"), w(1), shot_("option"),
         lua("return trtgsel('Buy somethin')"), w(3), lua("return 'quest2 ' .. trtgossip()"), w(1),
         lua("return trtgsel('browse your goods')"), w(3),
         lua("return 'quest3 merchant=' .. tostring(MerchantFrame:IsVisible() and true or false) .. ' n=' .. tostring(GetMerchantNumItems()) "
             ".. ' link=' .. tostring(GetMerchantItemLink(1))"), w(1), shot_("vendor"), mark("c2e"), GOSSIP_CLOSE, w(1)]
    c = [E("qlog The Videre Elixir done=nil", "lua", after="q2", within=3, mn=1, premise=True, quote="The Videre Elixir is in the log, incomplete; otherwise cannot judge"),
         E("Buy somethin", "lua", after="c2", within=10, mn=1, quote="GR3: with 3909 incomplete the option \"Buy somethin', will ya?\" is listed (`fe:39-40`, condition 777451 on 1802/0, broadcast 4720)"),
         E("Evoroot", "lua", after="c2", before="c2e", mn=1, quote="GR4: picking it shows text 2434 (\"... Takes one Evoroot plant ...\"; `fe:48-52`, menu 1801)"),
         E("browse your goods", "lua", after="c2", before="c2e", mn=1, quote="GR4: and its option \"I want to browse your goods.\" (menu 1801/0, broadcast 3370)"),
         E("n=1", "lua", after="c2", before="c2e", mn=1, quote="GR5 / T3: the vendor list has one item (`fe:53-54`, npc_vendor 7775: 11141 only)"),
         E("item:11141", "lua", after="c2", before="c2e", mn=1, quote="GR5 / T3: and it is Bait (11141)")]
    st_q = Step("Quest", "With The Videre Elixir: \"Buy somethin', will ya?\" is listed; it opens the Evoroot text; \"I want to browse your goods.\" opens the vendor (Bait only)", a, c)

    a = [self_pick(), quest_clear(3909, FALL % "The Videre Elixir off the log again"), mark("qo"), lua("return trtq('The Videre Elixir')"), w(1)]
    c = [E("qlog The Videre Elixir absent", "lua", after="qo", within=3, mn=1, quote="Q4: the quest is off the log again; the lab is left as it was found")]
    st_out = Step("Out", "The quest is taken off the log again", a, c)

    hd = ("Measures W2, W3 (at Shay: Gregan has no AI of his own), GR1-GR5, Q4, T3. Expected reds: none on either world. Gregan's hello is the "
          "C++ hook on a C++ world and gossip menu 1802 -> 1801 on a rows world (230 point 2: the options exist on i3 / w1 only, with condition "
          "777451); the card reads the texts, so both worlds give the same lines.")
    add("fe-gregan", "_events", "Feralas: Gregan Brewspewer's gossip and vendor (GR1-GR5)", finish(setup, [st_nq, st_q, st_out]), 100, "both", [hd],
        trash_why=TRASH_FE)


def shot_(name):
    return A({"shot": name})


# ================================================================ fe-screecher
def click_name(n):
    return A({"click": n})


SPIRIT2_XY = (-3545.3, 2306.0)  # 6 yd east of the first spirit (-3551.3 2306.0, One's spot at Gregan's camp, i1-20261102-165819)


def card_screecher():
    acts = [mark("s0")] + as_gm() + [lvl(50), lua(LUA_FE, "the card's Lua helpers"), lua("return trtwatch()"),
                                     say(".go creature %d" % G_SHAY, FALL % "Shay's live spot (W2 is read at her: the spirit has no AI and no spawn)"), w(6)]
    acts += lab_proof("Shay Leafrunner")
    acts += [mark("gh"), say(".go creature %d" % G_GREGAN, FALL % "an open spot (Gregan's camp): the spirit has no spawn row, so a spirit is put at One's feet"), w(6),
             self_pick(), quest_clear(3520, FALL % "One without Screecher Spirits (3520)")] + as_player() + [w(1), mark("su")]
    chk = w2_checks(["npc_shay_leafrunnerAI", "CreatureEventAI"], "Shay Leafrunner")
    chk.append(seen(7774, "s0", "su", "the wire's first look at Shay at the hop (W2 is read at her); otherwise cannot judge"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "the world proof at Shay (W2, W3), then an open spot at Gregan's camp; One has no 3520", acts, chk)

    a = [self_pick(), say(".gm on"), w(1), say(".npc summon 8612", FALL % "the spirit has no spawn row (SHEET 1.6); played: walk Shay 616 yd, use 10699 on a Screecher corpse"), w(3)] + \
        as_player() + [mark("p0"), lua("return 'pre sel=' .. trtsel('Screecher Spirit')"), w(1),
                       mark("c1"), click_name("Screecher Spirit"), w(3), lua("return 'talk ' .. trtgossip()"), w(1), shot_("spirit-noquest"), GOSSIP_CLOSE, w(2),
                       mark("q1"), lua("return trtobj()"), w(1), mark("sx1"), lua("return 'post sel=' .. trtsel('Screecher Spirit')"), w(2),
                       mark("q1e"), lua("return trtq('Screecher Spirits')"), w(1)]
    c = [E("pre sel=Screecher Spirit", "lua", after="p0", within=3, mn=1, premise=True, quote="the summoned spirit can be selected before the talk; otherwise cannot judge"),
         E("hovers over", "lua", after="c1", within=8, mn=1, quote="SC1: the click shows npc text 2039 (\"This spirit hovers over its fallen body...\"; `fe:64`, gossip_menu 1405 -> 2039)"),
         E("obj=none", "lua", after="q1", within=3, mn=1, quote="SC4: without 3520 the click credits nothing and the log has no Screecher Spirits line (`fe:65`, TalkedToCreature credits nothing)"),
         E("post sel=nil", "lua", after="sx1", within=4, mn=1, quote="SC4 / SC3: and the spirit is not selectable afterwards (unit flag NOT_SELECTABLE, `fe:66`, 777480 flag 33554432)"),
         E("qlog Screecher Spirits absent", "lua", after="q1e", within=3, mn=1, quote="Q3: no quest was added by the click")]
    st_nq = Step("No quest", "Without Screecher Spirits (3520): a summoned spirit shows \"hovers over its fallen body\", the log gains no objective and the spirit is not selectable afterwards", a, c)

    a = [self_pick(), say(".quest add 3520", FALL % "Screecher Spirits (3520) taken: the giver is not what is tested"), w(2), say(".gm on"), w(1),
         walk_to(SPIRIT2_XY[0], SPIRIT2_XY[1], "a player's few steps off the first spirit's spot: `.npc summon` puts a spirit at One's feet, and two spirits on "
                 "one spot made the click and TargetByName take the first, unselectable one (\"no service\", i1-20261102-165819, SHEET 9.4 F5)"), w(1),
         say(".npc summon 8612", FALL % "a second spirit (the first is not selectable any more), 6 yd from the first: the nearest of the name is the new one"), w(3)] + as_player() + [
        mark("p2"), lua("return 'pre sel=' .. trtsel('Screecher Spirit')"), w(1),
        mark("c2"), click_name("Screecher Spirit"), w(3), lua("return 'talk ' .. trtgossip()"), w(1), shot_("spirit-quest"), GOSSIP_CLOSE, w(2),
        mark("q2"), lua("return trtobj()"), w(1), mark("sx2"), lua("return 'post sel=' .. trtsel('Screecher Spirit')"), w(2)]
    c = [E("pre sel=Screecher Spirit", "lua", after="p2", within=3, mn=1, premise=True, quote="the second spirit can be selected before the talk; otherwise cannot judge"),
         E("hovers over", "lua", after="c2", within=8, mn=1, quote="SC1: the same text 2039 with the quest taken"),
         E("1/3", "lua", after="q2", within=3, mn=1, quote="SC2: with 3520 taken the click is the first talked-to credit, 1/3 (`fe:65`, 777480 command 83)"),
         E("post sel=nil", "lua", after="sx2", within=4, mn=1, quote="SC3: and the second spirit is not selectable afterwards (`fe:66`, flag 33554432)")]
    st_q = Step("Quest", "With Screecher Spirits (3520) taken: a second spirit shows the same text, the log goes to 1/3 and the spirit is not selectable afterwards", a, c)

    a = [self_pick(), quest_clear(3520, FALL % "the quest off the log again"), mark("qo"), lua("return trtq('Screecher Spirits')"), w(1)]
    c = [E("qlog Screecher Spirits absent", "lua", after="qo", within=3, mn=1, quote="Q3: the quest is off the log again; the lab is left as it was found")]
    st_out = Step("Out", "The quest is taken off the log again (the spirits stay unselectable until they despawn)", a, c)

    hd = ("Measures W2, W3 (at Shay: the spirit has no AI of its own), SC1-SC4, Q3. Expected reds: none on either world. The spirit (8612) has no "
          "spawn on any world (230 point 5), so the card puts one at One's feet with `.npc summon 8612` (FALLBACK, marked; the played route is "
          "SHEET 5.1's: walk Shay 616 yd and use 10699 on a Screecher corpse). The click is a C++ hook on a C++ world and gossip menu 1405 with "
          "script 777480 on a rows world.")
    add("fe-screecher", "_events", "Feralas: Screecher Spirit's gossip, talked-to credit and unselectable (SC1-SC4)", finish(setup, [st_nq, st_q, st_out]), 100, "both", [hd],
        trash_why=TRASH_FE, setup={"quests_absent": [3520]})


# ================================================================ the Shay cards
SHAY_Q = "Wandering Shay"
SHAY_NOW = "return 'shay=' .. trtshay()"


def shay_fresh():
    """A fresh Shay at her spawn and 2845 off the log: she is found where she walks, killed and respawned (calibrated on i1 / i2 / i3
    2026-10-24 .. 25: the card before in a batch can have her on the escort)."""
    return [self_pick(), quest_clear(2845, FALL % "One without Wandering Shay (2845)"),
            until("return trtshay() == 'Shay Leafrunner'", every=5, mx=66, mk="found", sayc=".go creature %d" % G_SHAY,
                  c=FALL % "to Shay (`.go creature` follows the live spot)"), w(1),
            lua("if UnitName('target') == 'Shay Leafrunner' then SendChatMessage('.die', 'SAY') return 'killed' end return 'no shay'",
                FALL % "Shay killed and respawned so she is at her spawn, flags 2, fresh"), w(2),
            say(".respawn", FALL % "a fresh Shay"), w(3), say(".go creature %d" % G_SHAY), w(6),
            until("return trtshay() == 'Shay Leafrunner'", every=1, mx=10, mk="fresh"), w(1)]


def shay_setup(card_note):
    acts = [mark("s0")] + as_gm() + [lvl(50), lua(LUA_FE, "the card's Lua helpers"), lua("return trtwatch()"),
                                     say(".go creature %d" % G_SHAY, FALL % "Shay at her camp (-2842 2785 94)"), w(6)]
    acts += shay_fresh()
    acts += lab_proof("Shay Leafrunner")
    acts += [say(".additem 9189", FALL % "Shay's Bell would come from the chest beside her; the quest needs it in the bag"), w(1)]
    acts += as_player() + [w(1), mark("su")]
    chk = w2_checks(["npc_shay_leafrunnerAI", "CreatureEventAI"], "Shay Leafrunner")
    chk.append(seen(7774, "s0", "su", "the wire's first look at a fresh Shay (spawn 2569561); otherwise cannot judge"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "a fresh Shay at her camp, the world proof at her (W2, W3), the bell in the bag; 2844 rewarded and 2845 absent by the setup section; " + card_note, acts, chk)


def shay_accept(t="", lean=False):
    """The accept as a player: select, `.npc info` (before), click, press Accept, `.npc info` (after), the quest log. `lean` keeps
    the click, the accept and the quest log (a second accept that must leave the wander clock its seconds)."""
    if lean:
        return [lua(SHAY_NOW), w(0.5), mark("a1" + t), click_unit(G_SHAY), w(1), accept_loop(t), w(1), mark("qa" + t),
                lua("return trtq('%s')" % SHAY_Q), w(1)]
    return [lua(SHAY_NOW), w(1), mark("f0" + t), say(".npc info", "FALLBACK, a GM read: her flags before the accept"), w(2),
            mark("a1" + t), click_unit(G_SHAY), w(1), accept_loop(t), w(2), lua(SHAY_NOW), w(1),
            mark("f1" + t), say(".npc info", "FALLBACK, a GM read: her flags and faction after the accept"), w(2),
            mark("qa" + t), lua("return trtq('%s')" % SHAY_Q), w(1)]


def shay_accept_checks(t="", full=True, lean=False):
    c = []
    if not lean:
        c.append(E("npcFlags: 2.", "chat", after="f0" + t, within=3, mn=1, premise=True, quote="before the accept Shay is a questgiver (npcFlags 2); otherwise cannot judge"))
    c += [E("get my bell", "chat", after="a1" + t, before=("qa" if lean else "f1") + t, mn=1,
            quote="SH1: the accept gives \"Don't forget to get my bell out of the chest here...\" (-1001106; `fe:253`, 777439)"),
          E("qlog Wandering Shay done=nil", "lua", after="qa" + t, within=3, mn=1, quote="Q1: Wandering Shay (2845) is in the log, not complete")]
    if full:
        c += [E("npcFlags: 0.", "chat", after="f1" + t, within=3, mn=1, quote="SH4: while she follows she has no npc flags (`fol:314-351`, `rows:453`)"),
              E("Faction Template: ", "chat", after="f1" + t, within=3, mn=1, premise=True, quote="the `.npc info` reply carries her faction template; otherwise cannot judge SH3"),
              F("Faction Template: 80.", "chat", after="f1" + t, within=3, quote="SH3: while she follows her faction is not her template's 80 (C++: the player's own template, `fe:256`; rows: 113, `rows:452`; "
                                                                               "D1 is the difference between the two, the value is in the reply)")]
    return c


BELL_CLOCK = ("trtBL = nil if not trtBF then trtBF = CreateFrame('Frame') trtBF:RegisterEvent('CHAT_MSG_MONSTER_SAY') "
              "trtBF:SetScript('OnEvent', function() if not trtBL and arg2 == 'Shay Leafrunner' then trtBL = GetTime() end end) end return 'bell clock'")
BELL_CLOCK_WHY = ("the card's clock trtBL is the moment the client gets her first line after the bell (the recall line), not the moment the "
                  "card's poll hears it: round 1 heard it 13 s late (i1-20261102-165819, SHEET 9.4 F2)")


def card_shay():
    setup = shay_setup("the bell is the player's, from the bag")
    # Accept
    a = shay_accept() + [lua("MoveForwardStart() return 'walking'"), w(3), lua("MoveForwardStop() return 'stopped'"), w(6), lua(SHAY_NOW), w(0.5)] + \
        dist_probe("follow", "return trtshay()", 0, 8) + [FACE, shot_("accepted"), w(1)]
    c = shay_accept_checks() + [E("follow ok=yes", "lua", after="followr", within=3, mn=1,
                                  quote="SH5: after One walks 20 yd she follows him and stands within 8 yd (`fe:175`, `fol:314-351`, `rows:456`)")]
    st_acc = Step("Accept", "The accept at Shay: she says her line, loses her npc flags, takes another faction than her template's and follows One at 5 yd", a, c)
    # Wander: a+27 .. a+34
    a = [lua("return trtwatch()")] + at("trtA", 27, "w27") + [
        until("return trtheard('begins to wander off')", every=0.5, mx=24, mk="wd"), w(0.7), mark("wl"),
        lua("return 'wander line=' .. tostring(trtheard('scenic route') or trtheard('beautiful flower') or trtheard('right way') or trtheard('over this way'))"),
        stamp("trtWD"), hold_until("trtWD", 12), lua(SHAY_NOW), w(0.5)] + dist_probe("wander", "return trtshay()", 20, 45) + [shot_("wandered")]
    c = [E("begins to wander off", "chat", after="w27", within=7, mn=1,
           quote="SH7: 30 s after the accept the emote \"Shay Leafrunner begins to wander off.\" (-1001114; `fe:208-226`, 777402, `rows:144`)"),
         E("scenic route", "chat", any_=["beautiful flower", "right way", "over this way"], after="w27", within=7, mn=1,
           quote="SH7: and one of four lines with it (-1001107..-1001110: scenic route / beautiful flower / right way / over this way)"),
         E("wander ok=yes", "lua", after="wanderr", within=3, mn=1,
           quote="SH8: 12 s after the emote she stands 20-45 yd from One, who stands still (`fe:208`, `fe:229-231`, `rows:221-223`: a random point 25-40 yd off at a random angle; "
                 "a point the path cannot reach leaves her standing, SHEET 9.2)")]
    st_wan = Step("Wander", "30 s after the accept: the emote \"begins to wander off\" with one of four lines; 12 s later she stands 20-45 yd off", a, c)
    # No second wander: until wd+45
    a = [lua("return trtwatch()")] + gps_read("TargetUnit('player') return 'self'", "n0") + [hold_until("trtWD", 30)] + \
        gps_read("TargetUnit('player') return 'self'", "n1") + [hold_until("trtWD", 45), w(0.5), mark("nw")]
    c = [E("X: ", "chat", after="s3", before="nw", mn=2, premise=True, quote="two `.gps` replies land inside the window, so the silence of the forbid below is read"),
         F("begins to wander off", "chat", after="s3", before="nw", quote="SH9: no second wander before the bell (the timer stops at 0, `fe:210`; phase 2 stops 777402, `rows:218`)")]
    st_nw = Step("No second wander", "Until the bell: no second \"begins to wander off\"", a, c)
    # Bell
    a = [lua("return trtwatch()"), lua(SHAY_NOW), w(1),
         until("if CheckInteractDistance('target', 4) then return true end FollowUnit('target') return false", every=1, mx=30,
               c="One closes to 28 yd (CheckInteractDistance 4) as a player who walks to a lost friend does; the bell reaches her from 28 yd"),
         A({"walk": 1}, "trt's walk ends a benilla follow (a Lua MoveForwardStart does not: the old b305s1 i3 run)"), w(1),
         lua("if CheckInteractDistance('target', 4) then return 'reach=walked' end SendChatMessage('.go creature %d', 'SAY') return 'reach=fallback'" % G_SHAY,
             FALL % "her point can be one the follow cannot reach (i2-20261025-055815): `.go creature` puts One at her"), w(5),
         lua("return trtwatch()"), lua(SHAY_NOW), w(1), lua(BELL_CLOCK, BELL_CLOCK_WHY),
         mark("b1"), lua("return trtbell()"), w(6),
         until("return trtbellcold()", every=6, mx=3, c="a use the server never saw is pressed again (i3-20261025-114259): a cold slot after 6 s means no cast"),
         w(6), lua("MoveForwardStart() return 'walking'", "the C++ says the recall line in MoveInLineOfSight once she moves to One (`fe:144-163`)"), w(3),
         lua("MoveForwardStop() return 'stopped'"), w(1), lua(SHAY_NOW), w(1), FACE, w(1),
         until("return trtheard('quite an adventure') or trtheard('wandered off again') or trtheard('The bell again')", every=1, mx=45),
         w(0.7), mark("b2"), lua("if not trtBL then trtBL = GetTime() return 'bell clock=heard' end "
                                 "return 'bell clock=' .. string.format('%.1f', GetTime() - trtBL) .. ' s before'",
                                 "the clock stays the heard moment only if the line's own was missed"), w(4), lua(SHAY_NOW), w(0.5)] + dist_probe("bell", "return trtshay()", 0, 8) + [shot_("recalled")]
    c = [E("bell=used", "lua", after="b1", within=3, mn=1, premise=True, quote="Shay's Bell is in the bag and was used on her; otherwise cannot judge"),
         E("quite an adventure", "chat", any_=["wandered off again", "The bell again"], after="b1", before="b2", mn=1,
           quote="SH11: the bell's line, one of three (-1001111..-1001113): at the bell on both modes (the rows at once, `rows:226`; the C++ since FE2 item 2, c1ba6327a, "
                 "`fe:145-164`); the window runs to the heard line, up to 45 s (SHEET 9.2)"),
         E("bell ok=yes", "lua", after="bellr", within=3, mn=1, quote="SH10: after the bell she follows again and stands within 8 yd (`fe:261-275`, `fe:180-185`; 777403, `rows:224-227`)")]
    st_bell = Step("Bell", "One rings Shay's Bell from the bag within 28 yd: she says one of three lines and runs back to follow", a, c)
    # Again
    a = [lua("return trtwatch()")] + at("trtBL", 55, "r55") + [until("return trtheard('begins to wander off')", every=0.5, mx=24, mk="wd2"), w(0.7), mark("r66")]
    c = [E("begins to wander off", "chat", after="r55", before="r66", mn=1,
           quote="SH12: she wanders again 60 s after the bell's line (`fe:147-148`: the recall line sets the wander timer to 60 s; the 60 s repeat of 777402 in "
                 "phase 1, `rows:144`): the emote in L+55..L+66, L the bell's line as the client got it (trtBL; SHEET 9.4 F2: round 1's clock was the moment "
                 "the card heard the line, 13 s late, and the wander at L+60 fell before the window)")]
    st_again = Step("Again", "60 s after the bell's line she wanders off again", a, c)
    # Out
    a = [self_pick(), quest_clear(2845, FALL % "the quest off the log"), lua(SHAY_NOW), w(1), say(".gm on"), w(1),
         lua("if UnitName('target') == 'Shay Leafrunner' then SendChatMessage('.die', 'SAY') return 'killed' end return 'no shay'", FALL % "Shay put back: killed and respawned"), w(2),
         say(".respawn"), w(2), mark("qo"), lua("return trtq('%s')" % SHAY_Q), w(1)]
    c = [E("qlog Wandering Shay absent", "lua", after="qo", within=3, mn=1, quote="Q1: the quest is off the log; the lab is left as it was found")]
    st_out = Step("Out", "The quest is taken off the log and Shay is respawned", a, c)
    hd = ("Measures W2, W3, SH1, SH3-SH5, SH7-SH12, Q1. Expected reds: none on either world (D1/D2/D4 are values the card records: the faction, "
          "the bell line's moment, the wander distance; D3 is fe-shay-lost's Early bell; D6 needs a second player, SHEET 9.2). The 30 s wander timer starts "
          "at the accept (trtA, the card's clock); every wander window hangs on it.")
    add("fe-shay", "_events", "Feralas: Shay Leafrunner's escort, wander and bell (SH1-SH12)",
        finish(setup, [st_acc, st_wan, st_nw, st_bell, st_again, st_out]), 260, "both", [hd],
        trash_why=TRASH_FE, setup={"quests_rewarded": [2844], "quests_absent": [2845]})


# ================================================================ fe-shay-rockbiter
def card_shay_rockbiter():
    setup = shay_setup("Rockbiter is a temporary summon (his spawn is 620 yd away)")
    a = shay_accept()
    c = shay_accept_checks(full=False)
    st_acc = Step("Accept", "The accept at Shay (her line, the quest in the log)", a, c)
    # Rockbiter at r: a temporary one beside her; both lines r..r+7; the quest; gone r+28..r+35
    a = [lua("return trtwatch()"), lua(SHAY_NOW), w(1), say(".gm on"), w(1), stamp("trtR"), mark("r"),
         say(".npc summon 7765", FALL % "a temporary Rockbiter beside her; the real one is 620 yd away (his spawn is 50082)"), w(1)] + as_player() + [
        w(3), mark("ln"), mark("qc"), lua("return trtq('%s')" % SHAY_Q), w(1), FACE, shot_("met"), w(1),
        hold_until("trtR", 28), mark("g28"), hold_until("trtR", 36), mark("g36"), w(0.5), lua(SHAY_NOW), w(1)]
    c = [E("here you are, Rockbiter", "chat", after="r", before="ln", mn=1, quote="SH13: Shay's line to him (-1001115, \"Oh, here you are, Rockbiter!...\"; `fe:123-130`, 777404 / 777420, `rows:146`, `rows:228`, `rows:356-357`)"),
         E("glad yer back Shay", "chat", after="r", before="ln", mn=1, quote="SH13: and his line to her (-1001116, \"I'm so glad yer back Shay...\")"),
         E("qlog Wandering Shay done=1", "lua", after="qc", within=3, mn=1, quote="SH14: Wandering Shay is credited complete to the group (`fe:131-133`, `rows:358`)"),
         E("gone 7774", after="g28", before="g36", mn=1, quote="SH15: she walks to his contact point and is gone 30 s later: `gone 7774` in r+28..r+36 (`fe:134-143`, `rows:359-363`)")]
    st_rock = Step("Rockbiter", "Rockbiter (a temporary summon) within 20 yd of her: both lines, the quest done, Shay gone 30 s later", a, c)
    a = [say(".gm on"), w(1), lua("return 'rock=' .. trtsel('Rockbiter')"), w(1),
         lua("if UnitName('target') == 'Rockbiter' then SendChatMessage('.die', 'SAY') return 'killed' end return 'no rock'", FALL % "the summoned Rockbiter put away"), w(2),
         self_pick(), quest_clear(2845, FALL % "the quest off the log (done, not rewarded)"),
         say(".respawn"), w(2), mark("qo"), lua("return trtq('%s')" % SHAY_Q), w(1)]
    c = [E("qlog Wandering Shay absent", "lua", after="qo", within=3, mn=1, quote="Q1: the quest is off the log; the lab is left as it was found")]
    st_out = Step("Out", "The summoned Rockbiter dies, the quest is taken off the log, Shay is respawned", a, c)
    hd = ("Measures W2, W3, SH1, SH13-SH15, Q1. Expected reds: none on either world (D5, the rows' Rockbiter rule, is a difference of the timing the "
          "windows leave room for: both lines inside r..r+7). Rockbiter is a temporary summon (`.npc summon 7765`, FALLBACK: the real one's spawn 50082 is 620 yd off), "
          "put down 5 s after the accept, before the 30 s wander.")
    add("fe-shay-rockbiter", "_events", "Feralas: Shay meets Rockbiter, quest done, Shay gone (SH13-SH15)",
        finish(setup, [st_acc, st_rock, st_out]), 100, "both", [hd], trash_why=TRASH_FE,
        setup={"quests_rewarded": [2844], "quests_absent": [2845]})


# ================================================================ fe-shay-lost
SHAY_STEP = ((-2850.0, 2793.0), (-2843.0, 2786.0))  # on Shay's plateau (z 95), where she followed One in the earlier runs


def card_shay_lost():
    setup = shay_setup("the escort is lost, respawned, accepted again and ended by her death")
    a = shay_accept("")
    c = shay_accept_checks("")
    st_acc = Step("Accept", "The accept at Shay (her line, npc flags 0, the quest in the log)", a, c)
    # Lost: far hop; back after 10 s
    a = [mark("l"), say(FAR_SHAY, FALL % "144 yd away at once: not her 620 yd (out of the cells the map updates), a player who walks off keeps her updated"), w(10),
         mark("qf"), lua("return trtq('%s')" % SHAY_Q), w(1), say(".go creature %d" % G_SHAY, FALL % "back to her spot"), w(6),
         mark("gn"), lua("return 'shay after=' .. trtshay()"), w(1), shot_("left"), w(1)]
    c = [E("qlog Wandering Shay done=nil", "lua", after="qf", within=3, mn=1,
           quote="SH17: the quest stays in the log, incomplete, not failed (`fol:209-278`; rows: 777426 despawns her without a fail, `rows:365-366`)"),
         E("shay after=nil", "lua", after="gn", within=3, mn=1, quote="SH17: with no member within 100 yd she disappears (`fol:209-278`; rows: condition 777436 chain, `rows:51-55`, 777426)"),
         E("gone 7774", after="l", before="gn", mn=1, quote="SH17: and the wire sees her gone (`gone 7774`, in l..l+17)")]
    st_lost = Step("Lost", "One is 144 yd away and back: Shay has disappeared, the quest is still in the log, incomplete", a, c)
    # Respawn: flags 2 and the faction back
    a = [say(".gm on"), w(1), say(".go creature %d" % G_SHAY), w(4), lua("ClearTarget() return 'clear'"), w(1), say(".respawn", FALL % "Shay back in at once (her respawn is 300 s)"), w(3),
         until("return trtshay() == 'Shay Leafrunner'", every=1, mx=10, mk="rs"), w(1), mark("fr"), say(".npc info", "FALLBACK, a GM read: SH19"), w(2),
         self_pick(), quest_clear(2845, FALL % "the lost escort's quest off the log for the second accept"),
         say(".additem 9189", FALL % "the bell into the bag again: `.quest remove 2845` destroys it (a quest-bound ReqItem of 2845, Player::RemoveQuestAtSlot; "
                                     "i1-20261102-172224 read 'bell=no item', SHEET 9.4 F6)"), w(1)]
    c = [E("npcFlags: 2.", "chat", after="fr", within=3, mn=1, quote="SH19: at her respawn she is a questgiver again (npc flags 2; `fol:147-158`, `fe:113-117`, the template)"),
         E("Faction Template: 80.", "chat", after="fr", within=3, mn=1, quote="SH19: and her template's faction again (80, 230 point 5; the SHEET said 79)"),
         E("seen 7774 hp", after="s3", before="fr", mn=1, premise=True, quote="the wire sees a fresh Shay; otherwise cannot judge")]
    st_resp = Step("Respawn", "Shay is back, a questgiver with her template's faction", a, c)
    # Accept 2: lean, so the Early bell starts a few seconds after the accept
    a = as_player() + shay_accept("2", lean=True)
    c = shay_accept_checks("2", full=False, lean=True)
    st_acc2 = Step("Accept again", "The second accept (the quest was removed): her line again, the quest in the log", a, c)
    # Early bell (D3): the bell 3 s after the accept, One walks 10 yd and back until her recall line L; no wander a+27..a+52; a wander L+57..L+66
    a = [lua("return trtwatch()"), hold_until("trtA", 3), mark("eb"), lua("return trtbell()"), w(6),
         until("return trtbellcold()", every=6, mx=2, c="a use the server never saw is pressed again (i3-20261025-114259)"),
         walk_to(SHAY_STEP[0][0], SHAY_STEP[0][1], "the C++ says the recall line in MoveInLineOfSight when a player moves in her sight (`fe:145-164`): One "
                                                     "walks 10 yd on her plateau (the old MoveForwardStart pulses moved nobody: benilla binds them to the keys, "
                                                     "i1-20261102-180915 `.gps` read her spot, SHEET 9.5 R3)"), w(1),
         walk_to(SHAY_STEP[1][0], SHAY_STEP[1][1], "and back to her spot: a second relocation in her sight"), w(1),
         until("return trtheard('quite an adventure') or trtheard('wandered off again') or trtheard('The bell again') or GetTime() - trtA >= 26",
               every=1, mx=30, c="her recall line, or a+26"),
         w(0.5)] + at("trtA", 27, "e27") + gps_read("TargetUnit('player') return 'self'", "e30") + [hold_until("trtA", 42)] +         gps_read("TargetUnit('player') return 'self'", "e44") + [hold_until("trtA", 52), w(0.5), mark("e52"),
                                                                 hold_until("trtA", 94, every=1), w(0.5), mark("e94")]
    c = [E("bell=used", "lua", after="eb", within=3, mn=1, premise=True, quote="the bell is in the bag and was used on her four seconds after the accept; otherwise cannot judge"),
         E("quite an adventure", "chat", any_=["wandered off again", "The bell again"], after="eb", before="e27", mn=1, premise=True,
           quote="her recall line (one of three) was said before a+27, so the 30 s timer was still running when the bell reset it; otherwise cannot judge"),
         E("X: ", "chat", after="e27", before="e52", mn=2, premise=True, quote="two `.gps` replies land inside the forbid's window, so its silence is read"),
         F("begins to wander off", "chat", after="e27", before="e52",
           quote=DQ("D3", "SH12: a bell before the first wander restarts her wander timer at the bell's line (60 s, `fe:147-148`): no wander at a+27..a+52; "
                          "the rows' accept timer of 30 s runs on (777402 in phase 1, `rows:144`): the rows wander at a+30")),
         E("begins to wander off", "chat", anchor="Shay Leafrunner says:", anchor_log="chat", after="eb", plus=57, within=9, mn=1,
           quote=DQ("D3", "SH12: and her wander comes 60 s after the bell's line: in L+57..L+66, L being the first line she says after the bell (the recall "
                          "line, one of three; at the bell on both modes: the rows at once, the C++ since FE2 item 2 (c1ba6327a), `fe:145-164`; the timer `fe:147-148`). "
                          "The rows wandered at a+30 and, in phase 2, have no second wander without a second bell"))]
    st_eb = Step("Early bell", "The bell 3 s after the accept: no wander at a+30, her wander comes 60 s after the bell's line (D3)", a, c)
    # Death
    a = [lua(SHAY_NOW), w(1), say(".gm on"), w(1), mark("d"), say(".die", FALL % "Shay dies (the selected unit): SH18"), w(3), mark("rd"), lua("return trtq('%s')" % SHAY_Q), w(1)]
    c = [E("qlog Wandering Shay done=-1", "lua", after="rd", within=3, mn=1, quote="SH18: her death fails the quest for the group (`fol:119-145`, `fe:166-171`; rows: 777426 FAIL_QUEST under 738, `rows:364`)")]
    st_death = Step("Death", "Shay dies: Wandering Shay is failed (done = -1)", a, c)
    # Out
    a = [self_pick(), quest_clear(2845, FALL % "the failed quest off the log"), say(".respawn"), w(2), mark("qo"), lua("return trtq('%s')" % SHAY_Q), w(1)]
    c = [E("qlog Wandering Shay absent", "lua", after="qo", within=3, mn=1, quote="Q1: the quest is off the log; the lab is left as it was found")]
    st_out = Step("Out", "The quest is taken off the log, Shay is respawned", a, c)
    hd = ("Measures W2, W3, SH1, SH17-SH19, D3, Q1. Expected reds: on a C++ world none; on a rows world BEFORE the rows fix the Early bell step's two D3 "
          "clauses (the forbid at a+27..a+52 and the expect at L+57..L+66, L her recall line, anchored on the line itself); AFTER the rows fix none. SH17 hops One 144 yd off (FAR_SHAY, FALLBACK): the quest stays in the log, "
          "incomplete, and Shay is gone. SH19 reads the template's faction 80 (230 point 5).")
    add("fe-shay-lost", "_events", "Feralas: Shay lost, respawned, early bell (D3) and dead (SH17-SH19)",
        finish(setup, [st_acc, st_lost, st_resp, st_acc2, st_eb, st_death, st_out]), 280, "both", [hd], trash_why=TRASH_FE,
        setup={"quests_rewarded": [2844], "quests_absent": [2845]})


# ================================================================ the Kindal cards
KINDAL_Q = "Freedom for All Creatures"
KINDAL_NOW = "return 'kindal=' .. trtsel('Kindal Moonweaver')"
CAMP = [50022, 50024, 50025, 50039, 50052, 50023, 50040, 50016, 50027, 50019, 50051, 50026]
# Grimtotems within about 40 yd of the sprites' paths from the door (the wire's `seen` spots of i2-20261102-175926): the freed sprites (faction 10)
# ran past them and they fought: 15 attacks, six sprites dead, the quest failed in round 2 (SHEET 9.5 R1)
CAMP_PATH = [50015, 50018, 50020, 50036, 50038, 50048, 50050]
KWALK = (-4493.7, 842.2)  # 20 yd from Kindal's spot on the way she followed One to the door in i2-20261102-180915
DOOR_GO_TXT = ("the door is gameobject 50029, the Cage Door 143979 at -4533.17 808.743 60.29, state 1, respawn 900 s, on all five worlds "
               "(the lab’s 10.1b; the earlier \"none\" was a LIMIT 5 artifact, SHEET 9.3)")


def camp_clear(t=""):
    """The Grimtotem camp at the cage (twelve spawns within 48 yd) killed Kindal and the sprites on i2 and i3 in the old runs, and the seven
    near the sprites' paths killed six freed sprites in round 2 (SHEET 9.5 R1): a player clears them first, spawn by spawn. One 2 s round each:
    tick 1 `.go creature <guid>`, tick 3 select the nearest enemy (a frame late), tick 4 `.die` it if it is a living Grimtotem, and the list again
    while a pass misses one (a round's tab target is the nearest living enemy, not the round's guid; at most 3 passes, fewer when a pass has no
    skip or kills nothing: SHEET 9.8 R166). They respawn after 300 s: the quest is done inside that."""
    camp = CAMP + CAMP_PATH
    return [lua("trtG = { %s } trtI = 0 trtP = 0 trtKills = 0 trtSkips = 0 trtPass = 1 trtPK = 0 trtPS = 0 return 'camp ' .. table.getn(trtG)" % ", ".join(str(g) for g in camp),
                FALL % "the camp at the cage is cleared before Kindal walks there (i2-20261025-065723: it killed Kindal and 11 sprites)"),
            until("trtP = trtP + 1 if trtP == 1 then trtI = trtI + 1 SendChatMessage('.go creature ' .. trtG[trtI], 'SAY') elseif trtP == 3 then ClearTarget() "
                  "TargetNearestEnemy() elseif trtP >= 4 then trtP = 0 local n = UnitName('target') if n and string.find(n, 'Grimtotem', 1, true) "
                  "and not UnitIsDead('target') then SendChatMessage('.die', 'SAY') trtKills = trtKills + 1 trtPK = trtPK + 1 else trtSkips = trtSkips + 1 trtPS = trtPS + 1 end "
                  "if trtI >= table.getn(trtG) then if trtPS == 0 or trtPK == 0 or trtPass >= 3 then return true end "
                  "trtPass = trtPass + 1 trtI = 0 trtPK = 0 trtPS = 0 end end return false", every=0.5, mx=3 * 4 * len(camp) + 12, mk="cc" + t),
            w(1), lua("return 'camp killed=' .. trtKills .. ' skips=' .. trtSkips .. ' passes=' .. trtPass"), w(1)]


def kindal_guard(mk):
    return [lua(KINDAL_NOW), w(1), mark(mk), say(".modify hp 500000", FALL % "Kindal unkillable by what is left of the camp (`.modify hp` sets health and max)"), w(1)]


def kindal_setup(card_note):
    acts = [mark("s0")] + as_gm() + [lvl(50), lua(LUA_FE, "the card's Lua helpers"), lua("return trtwatch()"),
                                     say(".go creature %d" % G_KINDAL, FALL % "Kindal at her spot (-4482 859 75)"), w(6),
                                     lua("ClearTarget() return 'clear'"), w(1), say(".respawn", FALL % "Kindal, the sprites and the camp back in (a fresh start)"), w(4)]
    acts += camp_clear()
    acts += [say(".go creature %d" % G_KINDAL), w(6)]
    acts += lab_proof("Kindal Moonweaver")
    acts += [say(".go creature %d" % G_SPRITE, FALL % "a sprite in the cage (W2 is read at it too)"), w(6)]
    acts += lab_proof("Captured Sprite Darter", "s")
    acts += [say(".go creature %d" % G_KINDAL), w(6), self_pick(), quest_clear(2969, FALL % "One without Freedom for All Creatures (2969)")]
    acts += kindal_guard("hp1") + as_player() + [w(1), mark("su")]
    chk = w2_checks(["npc_kindal_moonweaverAI", "CreatureEventAI"], "Kindal Moonweaver")
    chk += w2_checks(["npc_captured_sprite_darterAI", "CreatureEventAI"], "Captured Sprite Darter", "s")
    chk.append(seen(7956, "s0", "su", "the wire's first look at Kindal (spawn 50005); otherwise cannot judge"))
    chk.append(seen(7997, "s0", "su", "the wire's first look at a Captured Sprite Darter (spawns 50062-50073); otherwise cannot judge"))
    chk.append(E("to 500000/500000", "chat", after="hp1", within=3, mn=1, premise=True, quote="Kindal has 500000 health (the setup's guard against the camp)"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Kindal, the sprites and the camp respawned and the camp cleared; the world proof at Kindal and at a sprite (W2, W3); One has no 2969; " + card_note, acts, chk)


def kindal_accept(t="", full=True):
    """The accept at Kindal (a player's click and Accept) and the reads of the first seconds."""
    a = [lua(KINDAL_NOW), w(1), mark("a1" + t), click_unit(G_KINDAL), w(1), accept_loop(t), w(0.5), mark("ka" + t)]
    if full:
        a += gps_read(KINDAL_NOW, "kg" + t) + [lua("return trtdp('kspot', %g, %g, 0, 4)" % KINDAL_XY), w(1)]
    a += [mark("qa" + t), lua("return trtq('%s')" % KINDAL_Q), w(1)]
    if full:
        a += [walk_to(KWALK[0], KWALK[1], "One walks 20 yd toward the door along the navmesh (the old MoveForwardStart moved nobody: benilla binds it "
                                          "to the keys, so round 2's kfollow read d=0 at her spot, SHEET 9.5 R1)"), w(6), lua(KINDAL_NOW), w(0.5)]
        a += dist_probe("kfollow", KINDAL_NOW, 0, 5)
        a += [lua(KINDAL_NOW), w(1), mark("kf1"), say(".npc info", "FALLBACK, a GM read: her npc flags and faction while she follows"), w(2),
              mark("kk"), lua("return trtkey()"), w(1), FACE, shot_("accepted"), w(1)]
    return a


def kindal_accept_checks(t="", full=True):
    c = [E("ready when you are", "chat", after="a1" + t, before="qa" + t, mn=1, quote="KI1: the accept gives her line 4079 (\"I'm ready when you are, ...\"; `fe:946-949`, `rows:460-463`)"),
         E("qlog Freedom for All Creatures done=nil", "lua", after="qa" + t, within=3, mn=1, quote="Q2: Freedom for All Creatures (2969) is in the log, not complete")]
    if full:
        c += [E("kspot ok=yes", "lua", after="kg" + t, within=4, mn=1, quote="KI3: just after the accept she still stands at her spot (within 4 yd of spawn 50005): the follow starts 3 s later (`fe:950`, `fe:952-961`, `rows:469` delay 3)"),
              E("kfollow ok=yes", "lua", after="kfollowr", within=3, mn=1, quote="KI3: and after One walks 20 yd she follows him at 2 yd, within 5 yd (`fe:950`, `fol:314-351`)"),
              E("npcFlags: 0.", "chat", after="kf1", within=3, mn=1, quote="KI2: while she follows she has no npc flags (`fe:948`, `rows:462`)"),
              E("Faction Template: 231.", "chat", after="kf1", within=3, mn=1, quote="KI2: and faction 231 (`fe:950`, `rows:464-465`; her template is 124, 230 point 5)"),
              E("key=yes", "lua", after="kk", within=3, mn=1, premise=True, quote="Q2: the Bamboo Cage Key (12301, the quest's source item) arrived with the accept; otherwise cannot judge")]
    return c


def kindal_door(t="", shot=True, click=True):
    """The way to the cage as a player (walk_to the navmesh), the key at the door, the shot. The key's lock is a 5 s cast (3366): the door
    opens about o+5 (i2-20261102-165819 / -171023, SHEET 9.4 F3). `shot=False` ends the step at o+6.5. `click=False` ends it before the
    key: One and Kindal stand at the shut door (fe-kindal-lost kills the sprites in the cage, SHEET 9.5 R2)."""
    a = [say(".gm off"), w(1),
            lua("return trtwatch()"),
            walk_to(DOOR_XY[0] + 1.9, DOOR_XY[1] - 2.3, "walks toward the Cage Door (50029 at -4533.2 808.7) along the navmesh: a GO is used within 5.55 yd (the old -4528 813 was 6.7 yd)"),
            w(1)] + gps_read("TargetUnit('player') return 'self'", "dg" + t) + [
        lua("if not trtGX or math.sqrt((trtGX + 4531.3) ^ 2 + (trtGY - 806.4) ^ 2) > 5.5 then SendChatMessage('.go xyz -4531.3 806.4 60.4 1', 'SAY') return 'door=fallback' end return 'door=walked'",
            FALL % "the walk did not reach the door's 5.5 yd: `.go xyz` puts One 3 yd before it; Kindal follows"), w(3),
        lua(KINDAL_NOW), w(1),
        until("return CheckInteractDistance('target', 4)", every=2, mx=30, mk="k2" + t, c="she walks about 70 yd to him"), w(1)] + kindal_guard("hp2" + t)
    if not click:
        return a
    return a + [
        lua("return trtwatch()"),
        mark("o" + t), click_object(DOOR_GO, "the key's route: the lock opens the door (if the lock refuses the right-click, `{ use = { object = 50029 } }` is the GM verb; " + DOOR_GO_TXT + ")"),
        w(6.5)] + ([lua("return 'sprite=' .. trtsel('Captured Sprite Darter')", "the shot looks at a sprite at the door, not at Kindal beside One (round 1's freed shot showed her back)"),
                    w(1), FACE, w(1), lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"),
                    w(0.5), shot_("freed" + t), w(1)] if shot else [])


def kindal_door_checks(t="", shot=True, click=True):
    c = [E("to 500000/500000", "chat", after="hp2" + t, within=3, mn=1, premise=True, quote="Kindal has 500000 health again before the door")]
    if not click:
        return c
    c += [
         E("go~ 143979 state 1 -> 0", after="o" + t, within=9, mn=1,
           quote="KI4 / X3: the door was shut (state 1) until the key opened it (state 0): in o..o+9, the key's lock being a 5 s cast (3366; round 1 "
                 "opened at o+5.0 on i2, SHEET 9.4 F3) (`fe:860`, `rows:468`, 50029 `rows:432-435`)"),
         E("move 7997 ", anchor="go~ 143979 state 1 -> 0", after="o" + t, plus=0, within=4, mn=1,
           quote="KI6: a sprite starts to run within 4 s of the door's opening (each starts 0-3 s later; `fe:780-795`, 777484-777504 `rows:373-412`)")]
    return c + ([EYES("freed" + t, "the cage door stands open and a sprite runs out")] if shot else [])


def card_kindal_saved():
    setup = kindal_setup("the sprites run out and are saved")
    a = kindal_accept()
    c = kindal_accept_checks()
    st_acc = Step("Accept", "The accept at Kindal: her line, the quest, she stands at her spot, follows One at 2 yd, no npc flags, faction 231, the key in the bag", a, c)
    st_door = Step("Door", "One walks to the Cage Door with Kindal in his steps and uses the key: the door opens (state 1 -> 0), the sprites run out", kindal_door(), kindal_door_checks())
    a = [until("return trtheard('done it')", every=2, mx=40, mk="dn"), w(1), mark("q3"), lua("return trtq('%s')" % KINDAL_Q), w(1), w(20), shot_("saved")]
    c = [E("gone 7997", after="s3", within=60, mn=6, per_unit=True, quote="KI8: at its end point a sprite counts as saved and is gone: six distinct sprites gone (`fe:819-826`, `fe:880-882`, 799722 / 799747-799753 `rows:286-317`)"),
         E("done it", "chat", after="s3", before="q3", mn=1, mx=1, quote="KI9: six saved: her line 4080, once (\"We've done it! ...\"; `fe:884-897`, 777505 `rows:413-419`)"),
         E("qlog Freedom for All Creatures done=1", "lua", after="q3", within=3, mn=1, quote="KI9: Freedom for All Creatures is complete for the group (`fe:921-928`, `rows:413-419`)"),
         E("gone 7956", after="dn", within=6, mn=1, quote="KI9: Kindal is gone after the success (about 0.3 s under the C++, at once under the rows; D20)"),
         E("seen 7956 hp", anchor="We've done it", anchor_log="chat", after="s3", plus=8, within=7, mn=1,
           quote="KI9: and back about 10 s later: `seen 7956` 8-15 s after her \"We've done it\" line (C++ 11.6 s, rows 9.8 s; the wire's `gone` comes about "
                 "2 s after the despawn, so round 3 on i3 anchored on it saw her 7.8 s later, fe-rows-2 README, red 1)")]
    st_saved = Step("Saved", "Six sprites run to their end points: she says \"done it\" once, the quest is complete, Kindal is gone and back 10 s later", a, c)
    a = [self_pick(), quest_clear(2969, FALL % "the quest off the log"), mark("qo"), lua("return trtq('%s')" % KINDAL_Q), w(1)]
    c = [E("qlog Freedom for All Creatures absent", "lua", after="qo", within=3, mn=1, quote="Q2: the quest is off the log; the lab is left as it was found")]
    st_out = Step("Out", "The quest is taken off the log", a, c)
    hd = ("Measures W2, W3 (at Kindal and at a sprite), KI1-KI4, KI6, KI8, KI9, Q2, X3. Expected reds: none on either world (D16 is a path difference the "
          "card does not read, D20 a 0.3 s the windows leave room for), before and after the rows fix. The door's click is `{ click = { object = 50029 } }`: " + DOOR_GO_TXT + ". "
          "The camp at the cage and the Grimtotems near the sprites' paths are cleared by a loop in the Setup (the old runs lost Kindal and sprites to "
          "the camp, round 2 lost six freed sprites to the path ones, SHEET 9.5 R1); Kindal's health is raised as a guard.")
    add("fe-kindal-saved", "_events", "Feralas: Kindal's escort, the cage door and six sprites saved (KI1-KI9)",
        finish(setup, [st_acc, st_door, st_saved, st_out]), 245, "both", [hd], trash_why=TRASH_FE, setup={"quests_absent": [2969]})


def kill_loop(ret, mk, mx):
    """One 2 s round per sprite spawn, in order, wrapping: tick 1 `.go creature <guid>`, tick 3 select the sprite (a frame late),
    tick 4 `.die` it if it lives (a corpse or nothing selected is a skip). From the sixth kill on the round is 3 s: tick 4 hops One to
    Kindal's live spot (`.go creature 50005`) with the sprite still selected, tick 6 `.die`s it there, so her line 4081 at the sixth death is
    said within her 40 yd say range (round 1 heard nothing: she fought a Grimtotem 50 yd off, SHEET 9.4 F4). `ret` is the loop's end."""
    return until("trtP = trtP + 1 local live = UnitName('target') == 'Captured Sprite Darter' and not UnitIsDead('target') "
                 "if trtP == 1 then trtI = trtI + 1 if trtI > table.getn(trtG) then trtI = 1 end SendChatMessage('.go creature ' .. trtG[trtI], 'SAY') "
                 "elseif trtP == 3 then ClearTarget() TargetByName('Captured Sprite Darter', true) "
                 "elseif trtP == 4 and trtKills >= 5 then if live then SendChatMessage('.go creature %d', 'SAY') end "
                 "elseif trtP == 5 and trtKills >= 5 then "
                 "elseif trtP >= 4 then trtP = 0 if live then SendChatMessage('.die', 'SAY') trtKills = trtKills + 1 "
                 "else trtSkips = trtSkips + 1 end end return %s" % (G_KINDAL, ret), every=0.5, mx=mx, mk=mk)


def kindal_back(t):
    """After an ending: Kindal and the sprites back in. `.respawn` at her spot; the camp that comes back with it is cleared again."""
    return [say(".gm on"), w(1), say(".go creature %d" % G_KINDAL), w(5), lua("ClearTarget() return 'clear'"), w(1),
            say(".respawn", FALL % "Kindal and the sprites back at once (their respawn is 30 s, 230 point 5)"), w(4)] + camp_clear("b" + t) + [
        say(".go creature %d" % G_KINDAL), w(5), lua(KINDAL_NOW), w(1),
        until("return trtsel('Kindal Moonweaver') == 'Kindal Moonweaver' and not UnitIsDead('target') and CheckInteractDistance('target', 4)", every=2, mx=15, mk="kb" + t), w(1),
        mark("kr" + t), lua("return 'kback ' .. tostring(UnitName('target')) .. ' ' .. (UnitIsDead('target') and 'dead' or 'alive')",
                            "Kindal back, read as a player sees her: under `.gm on` the wire writes no `seen` for a respawn (a GM sees the dead and the despawned)"), w(1),
        self_pick(), quest_clear(2969, FALL % "the ended escort's quest off the log for the next accept")] + kindal_guard("hpb" + t) + as_player() + [w(1)]


def card_kindal_lost():
    setup = kindal_setup("six sprites are killed, the escort is lost far away, the quest is abandoned, Kindal dies")
    a = kindal_accept()
    c = kindal_accept_checks()
    st_acc = Step("Accept", "The accept at Kindal: her line, the quest, she follows One, the key in the bag", a, c)
    st_cage = Step("Cage", "One walks to the Cage Door with Kindal in his steps; the key is not used, the door stays shut and the sprites stay in the cage",
                   kindal_door(shot=False, click=False), kindal_door_checks(shot=False, click=False))
    # Lost: six sprites killed in the shut cage, GM off. The deaths count from the accept on (C++ BeginEvent arms the sprites within 40 yd
    # of the door at the accept, `fe:849-878`; rows 799746 counts under 777454 while the escort runs); an open door let six sprites run
    # out and be saved before the sixth kill in round 2 (i2-20261102-180915: the success line, SHEET 9.5 R2)
    a = [say(".god on", "GM stays off (the Cage step's `.gm off`): a GM sees the dead and the despawned, so round 1's wire wrote no `gone` (SHEET 9.4 F4)"), w(0.5),
         lua("return trtwatch()"), mark("k0"),
         lua("trtG = { %s } trtI = 0 trtP = 0 trtKills = 0 trtSkips = 0 return 'sprites ' .. table.getn(trtG)" % ", ".join(str(g) for g in G_SPRITES),
             FALL % "the sprites are killed in the shut cage with `.die` (a GM act: the player does not fight them), one 2 s round per spawn"),
         kill_loop("trtKills >= 1", "k1", 60), stamp("trtK1"),
         kill_loop("trtheard('making it') or trtKills >= 8", "kl", 160), stamp("trtKL"), w(1),
         lua("return 'kills=' .. trtKills .. ' skips=' .. trtSkips"), w(1),
         mark("q3"), lua("return trtq('%s')" % KINDAL_Q), w(1), hold_until("trtK1", 16), hold_until("trtKL", 10), mark("kz"), w(0.5), shot_("lost")]
    c = [E("gone 7997", after="k1+8", within=5, mn=1, quote="KI10: a sprite that died is gone 10 s later: a `gone 7997` in k1+8..k1+13 (`fe:759-771`, `fe:900-904`, 799746 `rows:210`, `rows:341-343`; "
                                                            "a sprite saved in the window is gone too: SHEET 9.2)"),
         E("making it", "chat", after="k0", before="kz", mn=1, quote="KI11: the sixth death gives her line 4081 (\"No! The faerie dragons aren't making it...\"; `fe:906-918`, 777506 `rows:420-426`), "
                                                                     "heard because One stands at her for each kill from the sixth on"),
         E("qlog Freedom for All Creatures done=-1", "lua", after="q3", within=3, mn=1, quote="KI11: and fails Freedom for All Creatures (D18 is the group-vs-leader difference, one player here)"),
         F("done it", "chat", after="k0", before="kz", quote="KI11: no success line 4080 in the same fight"),
         E("gone 7956", after="k0", before="kz", mn=1,
           quote="KI11: and Kindal is gone after the failure: `SetFollowComplete(false)` despawns her on the follower's next 300 ms tick out of combat "
                 "(`fe:906-918`, `fol:211-218`; 777506): in k0..kz, kz being 10 s after the loop's end"),
         F("attack start by 7725 on 7956", any_=["attack start by 7726 on 7956", "attack start by 7727 on 7956",
                                                 "melee by 7956 on 7725", "melee by 7956 on 7726", "melee by 7956 on 7727"],
           after="k0", before="kz", premise=True,
           quote="no Grimtotem (7725-7727) fights Kindal in k0..kz: a fight holds her despawn on both worlds (`fol:211-218` "
                 "`!GetVictim()`; rows 795613 condition 117), so KI11 cannot be judged (i3-20261103-014450: 50025 survived the "
                 "Setup's clear and fought her to 01:49:33)")]
    st_lost = Step("Lost", "Six sprites are killed in the shut cage: a dead sprite is gone 10 s later, she says \"making it\", the quest fails, Kindal is gone", a, c)
    st_r1 = Step("Respawn", "Kindal and the sprites come back; the camp is cleared; the quest is off the log", kindal_back("1"), [
        E("kback Kindal Moonweaver alive", "lua", after="kr1", within=3, mn=1, premise=True,
          quote="One's client selects a living Kindal again (under `.gm on` the wire writes no `seen` for her respawn, SHEET 9.4 F4); otherwise cannot judge")])
    # Away
    a = [lua(KINDAL_NOW), w(1), mark("a12"), click_unit(G_KINDAL), w(1), accept_loop("2"), w(1.5), mark("ka2"), w(3),
         lua("return trtwatch()"), mark("l"), say(FAR_KINDAL, FALL % "121 yd away: over the 100 yd of her lost check, inside the 250 yd the map updates"), w(1.5),
         say(HOME_KINDAL, FALL % "and back at once, so the quest is read where Kindal was"), w(6), mark("qf"), lua("return trtq('%s')" % KINDAL_Q), w(1),
         lua(KINDAL_NOW), w(1), shot_("away")]
    c = [E("ready when you are", "chat", after="a12", before="ka2", mn=1, premise=True, quote="the second accept gave her line; otherwise cannot judge"),
         E("gone 7956", after="l", within=8, mn=1, quote="KI16: with no member within 100 yd she disappears (`fe:700-704`, `fol:209-278`; rows: 777508, `rows:370-372`)"),
         E("qlog Freedom for All Creatures done=nil", "lua", after="qf", within=3, mn=1,
           quote=DQ("D19", "KI16: a lost escort leaves the quest incomplete until its 360 s limit (C++ `fol:119-145` fails only on her death); the rows' 777508 "
                            "fails the group's quest at once (`rows:370-372`) until it gets condition 738, as 777426 has for Shay"))]
    st_away = Step("Away", "One is 121 yd away for 1.5 s: Kindal has disappeared, the quest is still in the log, incomplete (D19)", a, c)
    st_r2 = Step("Respawn again", "Kindal and the sprites come back for the next ending", kindal_back("2"), [])
    # Abandon: the leader leaves the quest within her hearing
    a = [lua(KINDAL_NOW), w(1), mark("a13"), click_unit(G_KINDAL), w(1), accept_loop("3"), w(1.5), mark("ka3"), w(3),
         lua("return trtwatch()"), mark("ab"),
         lua("for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) if t == '%s' then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'abandoned' end end return 'not in log'" % KINDAL_Q,
             "the player abandons the quest: the leader is off the quest, her lost check fires within 300 ms (`fol:209-278`)"), w(3), mark("qab"),
         lua("return trtq('%s')" % KINDAL_Q), w(1), FACE, shot_("abandoned")]
    c = [E("ready when you are", "chat", after="a13", before="ka3", mn=1, premise=True, quote="the third accept gave her line; otherwise cannot judge"),
         E("abandoned", "lua", after="ab", within=3, mn=1, premise=True, quote="the quest was in the log and abandoned; otherwise cannot judge"),
         E("run out of time", "chat", after="ab", within=6, mn=1, quote="KI16: the lost escort says 5285 (\"Oh, no! We've run out of time.\") with One in her hearing (`fe:700-704`; rows 777508 `rows:370-372` if alive)"),
         E("gone 7956", after="ab", within=6, mn=1, quote="KI16: and she is gone")]
    st_ab = Step("Abandon", "One abandons the quest next to her: she says \"run out of time\" and is gone", a, c)
    st_r3 = Step("Respawn once more", "Kindal comes back for the death", kindal_back("3"), [])
    # Death
    a = [lua(KINDAL_NOW), w(1), mark("a14"), click_unit(G_KINDAL), w(1), accept_loop("4"), w(1.5), mark("ka4"), w(2),
         lua(KINDAL_NOW), w(1), say(".gm on"), w(1), mark("d"), say(".die", FALL % "Kindal dies (the selected unit): KI15"), w(3), mark("rd"), lua("return trtq('%s')" % KINDAL_Q), w(1),
         w(14), mark("de")]
    c = [E("qlog Freedom for All Creatures done=-1", "lua", after="rd", within=3, mn=1, quote="KI15: her death fails the quest for the group (`fe:693-698`, `fol:119-145`; rows 777459-777463 -> 777508 `rows:65-69`, `rows:370-372`)"),
         E("hp+ 7956 ", any_=["seen 7956 hp"], after="d+8", within=8, mn=1,
           quote="KI15: and she is back about 10 s later (`fe:693-698`; rows 795612 respawn 10, `rows:212`, `rows:345`): under `.gm on` the wire writes her "
                 "respawn as `hp+ 7956 <template>/<template>` (a GM sees her corpse, so no `gone` / `seen`; round 1: d+10.1, SHEET 9.4 F4), without GM as `seen`")]
    st_death = Step("Death", "Kindal dies: Freedom for All Creatures is failed (done = -1) and she is back in 10 s", a, c)
    # Sprite fight (D21): One, a warrior, is the sprite's victim
    a = as_player() + [lua("return trtwatch()"),
                       say(".go creature %d" % G_SPRITE, FALL % "into the cage beside a sprite (the Setup's lab-proof spot): in the played quest nobody fights a sprite"), w(5),
                       mark("ms"), lua("return 'sprite=' .. trtsel('Captured Sprite Darter')"), w(1), mark("mb"),
                       say(".damage 1", FALL % "One hits the sprite (a GM hit of 1, no school: the sprite is attacked and fights back); One, god, does not swing"), w(13),
                       mark("mbe"), say(".gm on", "the fight ends (GM on drops it)"), w(1)]
    c = [E("sprite=Captured Sprite Darter", "lua", after="ms", within=2, mn=1, premise=True, quote="a sprite is selected; otherwise cannot judge"),
         E("attack start by 7997 on", any_=["melee by 7997 on"], after="mb", within=4, mn=1, premise=True, quote="the sprite fights One; otherwise cannot judge"),
         F("11981 by 7997", after="mb", before="mbe",
           quote=DQ("D21", "KI13: a sprite casts Mana Burn 11981 on its victim only when the victim uses mana (`fe:834-843`); One is a warrior (rage), so no `start` "
                           "and no `spell 11981 by 7997` in the 13 s fight. The rows' 799745 casts it on any victim at 3-6 s, then every 7-10 s (`rows:209`, "
                           "`rows:340`): a creature's power burn on a no-mana target is not refused (Spell.cpp CheckCast checks the power type for a player "
                           "caster only; EffectPowerBurn then does nothing), so the wire shows the cast"))]
    st_sprite = Step("Sprite fight", "One, a warrior, hits a caged sprite and lets it fight him 13 s: no Mana Burn on a no-mana victim (KI13, D21)", a, c)
    a = [self_pick(), quest_clear(2969, FALL % "the failed quest off the log"), mark("qo"), lua("return trtq('%s')" % KINDAL_Q), w(1)]
    c = [E("qlog Freedom for All Creatures absent", "lua", after="qo", within=3, mn=1, quote="Q2: the quest is off the log; the lab is left as it was found")]
    st_out = Step("Out", "The quest is taken off the log", a, c)
    hd = ("Measures W2, W3 (at Kindal and at a sprite), KI1, KI10, KI11, KI13, KI15, KI16, Q2. Expected reds: on a C++ world none; on a rows world "
          "BEFORE the rows fix the Away step's `qlog ... done=nil` (D19: the rows' 777508 fails the group's quest at once when she is lost) and the Sprite "
          "fight's Mana Burn forbid (D21: the rows' 799745 burns a warrior); AFTER the rows fix none. D18 (group vs leader on the sixth death) needs a "
          "second player and is not read. "
          "The Abandon step carries the 5285 line: it can be heard only in her say range, so the 121 yd Away hop (which reads D19) does not hear it. "
          "The camp and the Grimtotems near the sprites' paths are cleared in the Setup and after each respawn. The card never uses the key: the six "
          "sprites die in the shut cage (the deaths count from the accept on, both worlds), so none runs out to be saved before the sixth death (round 2 "
          "opened the door and got the success, SHEET 9.5 R2), and no sprite runs with no escort after the failure (FE2 item 3); KI4 / KI6 / X3 are "
          "fe-kindal-saved's.")
    add("fe-kindal-lost", "_events", "Feralas: Kindal's escort lost: sprites dead, away, abandoned, Kindal dead (KI10-KI16)",
        finish(setup, [st_acc, st_cage, st_lost, st_r1, st_away, st_r2, st_ab, st_r3, st_death, st_sprite, st_out]), 590, "both", [hd], trash_why=TRASH_FE,
        setup={"quests_absent": [2969]})


# ================================================================ the arena cards (Mushgog, The Razza, Skarr)
ARENA = {
    "fe-mushgog": dict(group="Mushgog", name="Mushgog", entry=11447, event=35, floor=1173150, home="-3758.47 1096.15 131.97", cls=["MushgogAI", "CreatureEventAI"],
                       yell="Leaf him alone Mushgog", yq="MU1: Griniblix yells 777450 once (\"Leaf him alone Mushgog!\"; `fe:311-324`, 1144717 `rows:153`, `rows:236`, 777450 `rows:105`)",
                       spells=[(12747, 4.5, 1.2, "MU3", "Entangling Roots 12747 on the victim at 2 s (`fe:357-363`, 1144712 `rows:148`, `rows:230`)"),
                               (21748, 6.0, 2.7, "MU4", "Thorn Volley 21748 at 3.5 s (`fe:365-371`, 1144713 `rows:149`, `rows:231`)"),
                               (22948, 18.5, 5.2, "MU2", "Spore Cloud 22948 at 6 s, then 7.5-12 s once a cast lands (`fe:348-355`, 1144711 `rows:147`, `rows:229`)")],
                       inv="MU6", rows_inv="1144715 (`rows:151`, `rows:233-234`), condition 777452 (`rows:58`, G30)", nxt="MU7 (`fe:393`, 1144716 `rows:152`, `rows:235`)",
                       est=190, cid_title="Feralas: Mushgog's arena fight, the invocation twice and the Enrage (MU1-MU7)"),
    "fe-razza": dict(group="Razza", name="The Razza", entry=11497, event=37, floor=1173152, home="-3753.2 1097.89 131.97", cls=["TheRazzaAI", "CreatureEventAI"],
                     yell="They are into it now", yq="RZ1: Griniblix yells 9504 (\"Woohoo! They are into it now!\"; `fe:430-443`, 1149715 `rows:160`, `rows:244`)",
                     spells=[(22937, 15.0, 4.2, "RZ2", "Poison Bolt 22937 on the victim at 5 s, then every 6 s (`fe:450-456`, 1149711 `rows:156`, `rows:239`)"),
                             (16033, 18.0, 8.2, "RZ3", "Chain Lightning 16033 on the victim at 9 s, then 4-7 s (`fe:458-464`, 1149712 `rows:157`, `rows:240`)")],
                     inv="RZ4", rows_inv="1149713 (`rows:158`, `rows:242`)", nxt="RZ5 (`fe:466-485`, 1149714 `rows:159`, `rows:243`)",
                     est=160, cid_title="Feralas: The Razza's arena fight and the invocation twice (RZ1-RZ5)"),
    "fe-skarr": dict(group="Skarr", name="Skarr the Unbreakable", entry=11498, event=36, floor=1173151, home="-3758.47 1096.15 131.97", cls=["SkarrTheUnbreakableAI", "CreatureEventAI"],
                     yell="found his next challenger", yq="SK1: Griniblix yells 9507 (\"Looks like Skarr has found his next challenger! ...\"; `fe:521-534`, 1149816 `rows:166`, `rows:251`)",
                     spells=[(15496, 12.5, 6.2, "SK2", "Cleave 15496 at 7-10 s, then 7-10 s (`fe:541-547`, 1149811 `rows:162`, `rows:246`)"),
                             (15708, 14.5, 7.2, "SK3", "Mortal Strike 15708 at 8-12 s, then 9-15 s (`fe:549-555`, 1149812 `rows:163`, `rows:247`)"),
                             (11428, 14.5, 4.2, "SK4", "Knockdown 11428 on the victim at 5-7 s, then 10-13 s once a cast lands; melee range, so the first lands after the second pull (`fe:495`, `fe:517`, `fe:557-563`; 1149813, fe-rows-4)")],
                     inv="SK5", rows_inv="1149814 (`rows:164`, `rows:249`)", nxt="SK6 (`fe:565-584`, 1149815 `rows:165`, `rows:250`)",
                     est=160, cid_title="Feralas: Skarr the Unbreakable's arena fight and the invocation twice (SK1-SK6)"),
}
# The Maul's three events (sql/base game_event 35 / 36 / 37: start 2010-03-24 17:00, 2010-03-25 00:00, 2010-03-25 07:00, each 420 min of every
# 1260): exactly one boss is up at any hour, in turn. `.event` is refused under the lab's lease (lease.rs WORLD_WIDE_CHAT, round 1), so a card no
# longer starts or stops one: it plays only inside its own boss's hours and stops at once, with the reason, outside them (SHEET 9.4 F1).
EVENT_HOURS = ("the server clock's minutes since 2010-03-24 17:00, modulo 1260: 0-419 Mushgog (35), 420-839 Skarr (36), 840-1259 The Razza (37); "
               "w1's events run one hour later than the other worlds'")


def polls(prefix, n, gap=0.4):
    out = []
    for i in range(n):
        out += [lua("return '%s%d=' .. trtat()" % (prefix, i)), w(gap)]
    return out


def on_boss(fl, why):
    """One onto the boss's own ground spot (`.go creature <guid>` takes the creature's live spot, the Setup's hop proves it)."""
    return say(".go creature %d" % fl, FALL % ("One onto the boss's own ground spot, " + why + ": an invocation drops its victim 5 yd above the boss "
                                                "(`fe:386-392`), and where the boss stood on his way to the stand (the corridor under the stands) One hung "
                                                "out of his reach and sight; after 3 s of that the core stops calling his AI (`Creature.cpp:947-977`, the "
                                                "unreachable evade) and every timer of it freezes, the invocation's too (round r161, SHEET 9.7 F3). On his "
                                                "own spot he reaches One and his AI runs on"))


ZOOM = lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again after the last face, right before the shot "
                                              "(round r161: i1's 01-again.png was the camera inside One's head, SHEET 9.7 F2)")


def card_arena(cid):
    d = ARENA[cid]
    nm, en, ev, fl = d["name"], d["entry"], d["event"], d["floor"]
    acts = [mark("s0")] + as_gm() + [lvl(50), lua(LUA_FE, "the card's Lua helpers"), lua("return trtwatch()"),
                                     say(".go creature %d" % G_STAND, FALL % "the stand (Griniblix, z 159.7)"), w(6),
                                     until("trtS() return trtSX ~= 0", every=1, mx=15, c="the first read after the continent change was 0.0000 (the old b307 cards)"),
                                     lua("return trtS()"), w(1),
                                     lua("function trtat() if UnitName('target') ~= '%s' then return 'none' end if CheckInteractDistance('target', 2) "
                                         "then return 'boss' end return 'stand' end return 'trtat'" % esc(nm),
                                         "One's place by the boss's selection: 'boss' within 11.1 yd of him (benilla's interact distance is 3D), else 'stand'; "
                                         "trtwhere's map-only span read 'stand' with One under the stand beside the boss (i1-20261102-181950, SHEET 9.5 R4)"),
                                     say(".go creature %d" % fl, FALL % "the arena floor at the boss's spawn (the hop works whether his event runs or not)"),
                                     wait_for("wire", "seen %d " % en, 12, after="s0",
                                              c="X1: the boss is up only while event %d runs (%s). The card neither starts nor stops an event (refused under the "
                                                "lease): outside the hours it stops here, and that stop is the reason to play it again inside them" % (ev, EVENT_HOURS)),
                                     w(4), until("trtB() return trtBX ~= 0", every=1, mx=15), lua("return trtB()"), w(1),
                                     lua("return 'boss=' .. trtsel('%s')" % esc(nm)), w(1),
                                     say(".respawn", FALL % "a boss an earlier run left dead (his respawn is 25200 s, the rest of the event) stands up again; "
                                                            "on a living boss the command does nothing (HandleRespawnCommand: a selected creature is respawned only if dead)"), w(2),
                                     say(".go creature %d" % G_STAND), w(6)] + as_player() + lab_proof(nm) + [w(1), mark("su")]
    chk = w2_checks(d["cls"], nm)
    chk.append(seen(en, "s0", "su", "X1: the boss is up inside its event (%d, %s); otherwise cannot judge" % (ev, EVENT_HOURS)))
    chk.append(seen(14395, "s0", "su", "Griniblix 14395 is on the stands (spawn 50061), alive: the yell needs him; otherwise cannot judge"))
    chk.append(E("S ", "lua", after="s0", before="su", mn=1, premise=True, quote="the stand's point was measured"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "inside event %d's hours (the card stops at once outside them); the stand and the boss's floor measured; the world proof at %s (W2, W3); "
                          "One on the stand" % (ev, nm), acts, chk)

    # Pull and second pull: one step (the second pull follows the first by 5-10 s). The hop back comes at once (no shot between), so
    # the forbid g1+1..g6 is a real stretch before the earliest second pull (g+6); the second pull is stamped (trtP2) for the Floor wait.
    a = [lua("return 'boss=' .. trtsel('%s')" % esc(nm)), w(1), mark("pre"),
         lua("return 'pre=' .. trtat()", "'stand' = the boss is selected and over 11.1 yd from One (the mark before the read: round 2's read came before its mark)"), w(0.5),
         lua("trtG = GetTime() trtP2 = trtG + 10 return 'stamp trtG'", "the card's clock: trtG is the pull (trtP2 a stand-in until the second pull is seen)"),
         mark("g"), say(".damage 1", FALL % "the pull: a GM hit on the selected boss from the stand (a GM damage needs no range)")] + polls("pull", 5) + [
        mark("g1"), say(".go creature %d" % G_STAND, FALL % "back to the stand at once: the invocation picks him again")] + polls("up", 3) + \
        at("trtG", 5.5, "g6") + [
        until("if trtat() == 'boss' then trtP2 = GetTime() return true end return false", every=0.25, mx=60, mk="p2",
              c="the second pull as One's client sees it: trtP2 is the Floor wait's clock"),
        on_boss(fl, "at once after the second pull and well inside the 3 s"), w(1), FACE, w(1), ZOOM, w(0.5), shot_("again"), w(1), mark("ze")]
    c = [E("pre=stand", "lua", after="pre", within=2, mn=1, premise=True, quote="X2: One stands on the stands, over 11.1 yd from the selected boss; otherwise cannot judge"),
         E(d["yell"], "chat", after="g", within=4, mn=1, mx=1, quote=d["yq"]),
         E("=boss", "lua", after="g", within=2.5, mn=1,
           quote="%s: the invocation at 1 s: a random attacker above z 142 is pulled to the boss, so One's place is \"boss\" within 2.5 s of the pull (`fe:380-398`; %s; D9 / D10 are the rows' defects)" % (d["inv"], d["rows_inv"])),
         E("spell 25681 by %d" % en, any_=["start 25681 by %d" % en], after="g", within=3, mn=1,
           quote=DQ("D10", "%s: the invocation's visual 25681 goes with the pull: `Unit::SendSpellGo` (`fe:391`, `fe:478`, `fe:577`) sends an SMSG_SPELL_GO "
                           "with One as its hit target, which the wire writes `spell 25681 by %d hit on ...` (SHEET 9.3 F6); the rows send none" % (d["inv"], en)))]
    for sp, hi, lo, row, why in d["spells"]:
        c.append(E("spell %d by %d" % (sp, en), any_=["start %d by %d" % (sp, en)], after="g", within=hi, mn=1, quote="%s: %s: the first cast by g+%g" % (row, why, hi)))
        c.append(F("spell %d by %d" % (sp, en), after="g", within=lo, quote="%s: and not before g+%g" % (row, lo)))
        c.append(F("start %d by %d" % (sp, en), after="g", within=lo, quote="%s: (the cast's start) not before g+%g either" % (row, lo)))
    c += [E("=stand", "lua", after="g1", within=2, mn=1, premise=True, quote="One is on the stands again for the second pull; otherwise cannot judge"),
          F("teleport: snapped to", "trt", after="g1+1", before="g6",
            quote="%s: the next invocation not before 5 s after the first (the timer is 5-10 s from the pull at g+1, `fe:393`): no pull from g1+1 (the hop's own "
                  "snap lies before) to g+5.5" % d["nxt"][:3]),
          E("teleport: snapped to", "trt", after="g6", within=9, mn=1,
            quote="%s: and by 10 s: One is pulled again in g+5.5..g+14.5 (C++ g+6..g+11.3; the rows' phase round trip and 500 ms ticks put theirs at "
                  "g+7..g+13.5; %s)" % (d["nxt"][:3], d["nxt"])),
          EYES("again", "One is beside the boss again after the second pull (the shot follows the GM hop onto the boss's own spot; the pull itself is the "
                        "trt log's snap above): the boss and One both in the picture, the target frame names the boss")]
    st_pull = Step("Pull and second pull", "The pull from the stand (a GM hit): Griniblix yells, One is brought to the boss, the spells come in their windows; back on the stand at once, he is brought down again 5-10 s later", a, c)

    # Floor wait (D9): One stays on the floor 12 s after the second pull, then hops up
    a = at("trtP2", 11, "fp") + [lua("return 'floorpre=' .. trtat()"), w(0.5)] + at("trtP2", 12, "u") + [
        say(".go creature %d" % G_STAND, FALL % "up to the stand 12 s after the second pull: the C++'s 5-10 s timer has run out and asks every update; the rows "
                                                 "asked once with One on the floor (refused) and went quiet 5-10 s")] + polls("floor", 9, 0.25) + [
        w(0.5), mark("ue"),
        until("return trtat() == 'boss'", every=0.5, mx=30, c="the boss brings him down again on either world before the next step (the rows within about 12 s)"), w(1)]
    c = [E("floorpre=boss", "lua", after="fp", within=1.5, mn=1, premise=True,
           quote="One stands on the floor beside the boss since the second pull (within 11.1 yd: every invocation try is refused; on the boss's own spot "
                 "since the card's hop, so the boss reaches him and his AI runs, SHEET 9.7 F3); otherwise cannot judge"),
         E("teleport: snapped to", "trt", after="u", within=1, mn=1, premise=True, quote="the hop to the stand happened (its own snap); otherwise cannot judge"),
         E("teleport: snapped to", "trt", after="u", within=2, mn=2,
           quote=DQ("D9", "%s: an invocation that finds its victim on the floor asks again every update (`fe:380-398`: the timer is reset only by a pull), so One, up "
                          "on the stand 12 s after the second pull, is pulled down again within a second: two snaps in u..u+2, the hop and the pull (round 2: "
                          "76 ms apart, SHEET 9.5 R4). It holds only while the boss's AI runs: with One out of his reach and sight for 3 s the core "
                          "stops calling it (`Creature.cpp:947-977`) and the timer freezes (r161 on i1: the pull 5.4 s after the hop), so the card puts One "
                          "on the boss's own spot after the second pull (SHEET 9.7 F3). The rows' SET_PHASE 1 runs whether the teleport's "
                          "condition held (%s), so the try refused in P2+6..P2+11.5 keeps them quiet 5-10 s more and One stays on the stand: red unless the two "
                          "5-10 s draws sum to under about 12 s (about 1 run in 20, SHEET 9.3)" % (d["inv"], d["rows_inv"])))]
    st_floor = Step("Floor wait", "One stays on the floor beside the boss 12 s after the second pull, then hops up to the stand: the C++ brings him down at once, "
                                  "the rows 5-10 s later (D9)", a, c)

    steps = [st_pull, st_floor]
    if cid == "fe-mushgog":
        # Round r161 (SHEET 9.7 F1): the health is set, not pushed. The worlds' max health is 67144 (the template's 61040 times the worlds'
        # health rate, the wire's `hp+ 11447 67144/67144` on i1 and i3), and One's own swings (`melee by player on 11447 47`, 49, 63 ...) drift
        # the health between `.damage` pushes, so exact `hp-` premises never held. `.modify hp <health> <max>` sets both at once on the
        # selected unit (HandleModifyHPCommand: SetMaxHealth, then SetHealth), so every world shares one base, 61040, and every push lands
        # where the card says whatever came before. Both thresholds read the live maximum: the C++'s `GetHealthPercent()` is health * 100 /
        # GetMaxHealth() (Unit.h:446), the rows' EVENT_T_HP is (GetHealth() * 100) / GetMaxHealth() (CreatureEventAI.cpp:173), both polled
        # every update (no damage event needed).
        a = [on_boss(fl, "before the pushes: the Roots the pushes wait for need his AI running"), w(1.5),
             lua("return 'boss=' .. trtsel('Mushgog')"), w(1), mark("h0"),
             say(".modify hp 24416 61040", FALL % "health 24416 of a maximum 61040 = 40.0 %, on the selected boss: the maximum is the template's base on "
                                                 "both worlds (`.modify hp` sets health and maximum; a `.damage` push drifted with One's swings)"), w(1.5),
             wait_for("wire", "spell 12747 by 11447", 20, after="h0", c="the Enrage is one try: a cast started inside Entangling Roots' 1.5 s is refused (feralas.cpp:374-378), so the push waits for a Roots to land"),
             mark("h"), say(".modify hp 11903 61040", FALL % "to 11903 = 19.5 %: below 20 % on both worlds (the C++'s `GetHealthPercent() < 20.0f`, `fe:373`; the "
                                                             "rows' HP 19..0 reads the integer percent, 19 here: SHEET 9.3 F1)"), w(3.2), mark("h3"),
             wait_for("wire", "spell 12747 by 11447", 20, after="h3", c="the next Roots lands before the third push"),
             mark("h2"), say(".modify hp 10376 61040", FALL % "to 10376 = 17 %: lower still, the Enrage must not come again"), w(3.5), mark("he"),
             FACE, w(1), ZOOM,
             lua("local s = '' for i = 1, 16 do local b = UnitBuff('target', i) if b then s = s .. '[' .. b .. ']' end end "
                 "return 'buffs ' .. tostring(UnitName('target')) .. ' ' .. s", "a record for the shot: the selected boss's buff icons (the clause reads the wire's aura line)"),
             w(0.5), shot_("enraged"), w(1)]
        c = [E("to 24416/61040", "chat", after="h0", within=3, mn=1, premise=True,
               quote="the command's reply: the selected unit was set to 24416 of 61040 (40.0 %); otherwise cannot judge"),
             E("hp- 11447 24", after="h0", within=3, mn=1, premise=True,
               quote="and the wire shows Mushgog there: `hp- 11447 24xxx/61040`, 39.3-40.9 % (a swing of One's in the same server tick moves it a few dozen); "
                     "otherwise cannot judge"),
             F("spell 8599 by 11447", any_=["start 8599 by 11447"], after="h0", before="h",
               quote="MU5: no Enrage at 40 % (`fe:373-377`: below 20 % only; 1144714 HP 19..0 `rows:150`)"),
             E("to 11903/61040", "chat", after="h", within=3, mn=1, premise=True,
               quote="the second set's reply: 11903 of 61040 (19.5 %); otherwise cannot judge"),
             E("hp- 11447 119", any_=["hp- 11447 118", "hp- 11447 117"], after="h", within=3, mn=1, premise=True,
               quote="and the wire shows Mushgog at 11700-11999 of 61040, 19.2-19.7 % (below 20 % = 12208, above 17 %); otherwise cannot judge"),
             E("spell 8599 by 11447", any_=["start 8599 by 11447"], after="h", within=3, mn=1,
               quote="MU5: at 19.5 % Mushgog enrages, on both worlds: the C++'s threshold is below 20.0 % (`fe:373-377`); the rows' HP 19..0 (1144714, `rows:150`) "
                     "compares the integer percent, (health * 100) / max = 19 at 19.5 % (CreatureEventAI EVENT_T_HP): the same threshold, D11 is no defect (SHEET 9.3 F1)"),
             E("aura+ 11447 8599", after="h", within=3, mn=1,
               quote="MU5: and Mushgog wears the Enrage: the wire's `aura+ 11447 8599` on him (the shot's claim, read from the log, SHEET 9.7 F2)"),
             E("to 10376/61040", "chat", after="h2", within=3, mn=1, premise=True,
               quote="the third set's reply: 10376 of 61040 (17 %); otherwise cannot judge"),
             E("hp- 11447 103", any_=["hp- 11447 102", "hp- 11447 101"], after="h2", within=3, mn=1, premise=True,
               quote="and the wire shows Mushgog at 10100-10399 of 61040, 16.5-17.0 %; otherwise cannot judge"),
             E("spell 8599 by 11447", after="h", before="he", mn=1, mx=1,
               quote="MU5: and it lands exactly once by 17 % (once per reset, `fe:373-377`; 1144714 `rows:150`)"),
             EYES("enraged", "Mushgog in the picture beside One, the target frame names him (the Enrage itself is the wire's `aura+ 11447 8599` above; "
                             "the lua `buffs` line lists his buff icons)")]
        steps.append(Step("Enrage", "His health set to 40 % of a 61040 base, then 19.5 %: Mushgog enrages (both worlds; D11 is no defect); then 17 %: no second Enrage", a, c))
    a = [lua("return 'boss=' .. trtsel('%s')" % esc(nm)), w(1), mark("zk"),
         until("return UnitIsDead('target') or not UnitExists('target')", every=1.5, mx=8, sayc=".damage 70000",
               c=FALL % "the boss is put away with plain damage (GM off: `.gm on` would drop the fight first); the client drops a dead target (round 2: "
                        "`no target` 1.4 s after the death), so the loop ends on either"), w(2),
         say(".gm on"), w(1), mark("zz"), lua("return 'dead=' .. tostring(UnitIsDead('target'))"), w(1),
         say(".go xyz %s 1" % d["home"], FALL % "One stands at the boss's spawn before the respawn: the wire reports health only within 60 yd of One "
                                             "(wire.rs:93), and round 3 on i3 killed The Razza 92.8 yd from it (fe-rows-2 README, red 2)"), w(2),
         mark("rs"), say(".respawn", FALL % "the dead boss (still selected) stands up again at once, fresh: his own respawn is 25200 s, the rest of the event, and the "
                                            "event is not stopped any more (refused under the lease)"), w(4)]
    c = [E("hp- %d 0/" % en, after="zk", before="zz", mn=1, premise=True,
           quote="the boss died of the clean-up damage (the wire's `hp- %d 0/<max>`; the client drops a dead target, so round 2's lua read dead=nil, SHEET 9.5 R4); "
                 "otherwise the respawn below is a no-op on a living boss" % en),
         E("hp+ %d " % en, any_=["seen %d hp" % en], after="rs", within=4, mn=1,
           quote="the boss is up again, fresh, for the next run and the event's players: under `.gm on` the wire writes the respawn as `hp+ %d <max>/<max>` "
                 "(a GM sees the corpse), without GM as `seen`" % en)]
    steps.append(Step("Out", "The boss is put away and respawned: his event runs on", a, c))

    hd = ("Measures W2, W3, %s, X1, X2. Expected reds: on a C++ world none; on a rows world BEFORE the rows fix the pull's D10 expect (the visual 25681) "
          "and the Floor wait's D9 expect (no pull at once after the hop up); AFTER the rows fix none.%s The first pull and the second pull are ONE step "
          "(the second invocation follows the first by 5-10 s; the windows hang on g and g6); the Floor wait's hop is timed from the second pull as One's "
          "client saw it (trtP2). The card keeps `.god on` in the arena, as the old b307 cards did and passed (SHEET 9.2), and keeps GM off while the boss "
          "fights (`.gm on` takes One off every threat list and stops his combat, Player::SetGameMaster). The three arena cards share one arena and never "
          "run in parallel on one instance."
          % ({"fe-mushgog": "MU1-MU7", "fe-razza": "RZ1-RZ5", "fe-skarr": "SK1-SK6"}[cid],
             {"fe-mushgog": " MU5's Enrage at 19.5 % is green on both worlds (D11 is no defect, SHEET 9.3 F1).", "fe-razza": "", "fe-skarr": " SK4's Knockdown 11428 read is red on a C++ world before the FE2 module build (trt/fe2-module 2c887327b) and on a rows world before fe-rows-4 (1149813)."}[cid]))
    hd += (" The card starts and stops no game event (`.event` is refused under the lab's lease, SHEET 9.4 F1): its boss is up only in its event's "
           "hours (" + EVENT_HOURS + "); outside them the Setup stops at once on the `seen` wait. The boss is respawned in the Out step, so the next "
           "run in the same hours finds him.")
    add(cid, d["group"], d["cid_title"], finish(setup, steps), d["est"], "both", [hd], trash_why=TRASH_FE)


# ================================================================ build
card_gregan()
card_screecher()
card_shay()
card_shay_rockbiter()
card_shay_lost()
card_kindal_saved()
card_kindal_lost()
card_arena("fe-mushgog")
card_arena("fe-razza")
card_arena("fe-skarr")

# ================================================================ retire, index, main
RETIRED = RETIRED_FE


def retire():
    for g, cid in RETIRED:
        p = os.path.join(HERE, g, cid)
        if os.path.isdir(p):
            DIRTY.append(p)
            if not CHECK_ONLY:
                shutil.rmtree(p)
                parent = os.path.dirname(p)
                if os.path.isdir(parent) and not os.listdir(parent):
                    os.rmdir(parent)


def update_index(cards):
    """INDEX.md is generated by `trt cases list --index`; the Azshara rows are kept in step here: the two retired ids go, the new ones come in id order."""
    path = os.path.join(ROOT, "INDEX.md")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    tail = raw.endswith(nl)
    lines = raw.split(nl)
    if tail:
        lines = lines[:-1]
    mine = {c.cid for c in cards}
    gone = {cid for _g, cid in RETIRED}

    def rid(line):
        return line.split("|")[1].strip() if line.startswith("| ") else None
    lines = [x for x in lines if rid(x) not in mine and rid(x) not in gone]
    for c in sorted(cards, key=lambda c: c.cid):
        row = "| %s | %s/%s/%s | %s | %s |" % (c.cid, DUNGEON, c.group, c.cid, DUNGEON, c.title)
        at_ = len(lines)
        for i, x in enumerate(lines):
            r = rid(x)
            if r and r not in ("id", "---") and not x.startswith("|---") and r > c.cid:
                at_ = i
                break
        lines.insert(at_, row)
    text = nl.join(lines) + (nl if tail else "")
    if text != raw:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)


def main():
    for c in CARDS:
        write_card(c)
    retire()
    update_map(CARDS)
    update_index(CARDS)
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:")
            for p in DIRTY:
                print("  " + p)
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
    else:
        print("wrote %d cards%s" % (len(CARDS), (", changed " + str(len(DIRTY))) if DIRTY else ""))


main()
