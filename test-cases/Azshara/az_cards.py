#!/usr/bin/env python
"""Azshara test cards (AZ1 box 2): the generator of test-cases/Azshara/*/<card>/card.toml.

Spec: test-cases/Azshara/SHEET.md (section 1 rows are cited in the quotes; section 5.1 is the card spec; 9.1 / 9.2 are this build's
notes and the lab’s answers to section 6). One card per zone event, the same file on a C++ world (mod-zone-azshara loaded) and on a rows world.
`python test-cases/Azshara/az_cards.py` writes; `--check` writes nothing and exits 1 when a file differs.
"""
import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Azshara"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Azshara"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Azshara/az_cards.py"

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


def pick(name, every=1, mx=8, also=None):
    """Select a unit as a player: re-pick until it is the target. `also`: a second name the pick accepts (the unit's other entry, see NAGA2);
    the search is by `name` only."""
    n = esc(name)
    if also:
        return until("local u = UnitName('target') if u ~= '%s' and u ~= '%s' then TargetByName('%s', true) return false end return true"
                     % (n, esc(also), n), every=every, mx=mx)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def pick_alive(name, every=1, mx=8, also=None):
    """Select a living unit of that name: a corpse of the same name is passed over. TargetByName takes the nearest unit of the
    name, a corpse too (SFK round 1: the second voidwalker pick kept the first one's corpse), so a dead pick goes on by
    the player's tab (TargetNearestEnemy skips corpses) and a living pick of another name tabs on; trtPA (the last tick's time)
    tells a new pick, which starts by the name again. `also`: a second name the pick accepts (the unit's other entry, see NAGA2); the
    search is by `name` only."""
    n = esc(name)
    head, isn = "local n = '%s' " % n, "UnitName('target') == n"
    if also:
        head += "local n2 = '%s' " % esc(also)
        isn = "(UnitName('target') == n or UnitName('target') == n2)"
    return until(head +
                 "if %s and not UnitIsDead('target') then trtPA = nil return true end " % isn +
                 "if trtPA and GetTime() - trtPA < 3 and UnitExists('target') and not UnitIsDead('target') then "
                 "trtPA = GetTime() TargetNearestEnemy() return false end "
                 "trtPA = GetTime() TargetByName(n, true) if UnitIsDead('target') then TargetNearestEnemy() end "
                 "if %s and not UnitIsDead('target') then trtPA = nil return true end return false" % isn,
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
    def __init__(self, cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, role="dps"):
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


WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-zone-azshara loaded: i1, i2, w2) and on a rows world (the module "
             "not loaded: i3, w1; the lab found it loaded on i1 / i2 / w2 only, SHEET 9.2). The world picks the mode; the card neither cleans nor "
             "switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's own unit says the module's class, "
             "mobs_spitelashesAI or mob_mawsAI, where the module runs, CreatureEventAI at a Spitelash and the core's default class at Maws "
             "where it does not). W3 (the same reply's AIName: EventAI) reads EventAI at every Spitelash on all five worlds, and the "
             "Spitelash tail rows are on all five worlds too (the lab, 2026-11-02): neither tells the mode, only the class does. W1 (the startup "
             "line) is a log read for the lab, not a card clause.")

# Opus review F10 (SHEET 9.3): the rows package that closes D7 / D8 is trt branch az-rows, d6 wip `Claude outputs/d6-wip/az-rows/` (its
# README: menus 778300-778305 for Loramus, 40 EventAI rules 1557111-1557164 for Maws, kept K1-K4). Until the lab applies it to the rows worlds
# the D7 / D8 clauses are red there; after it, green, the kept K1-K4 included (no clause reads K2 or K4; K1 and K3 sit inside the windows).
ROWS_PENDING = ("Rows package pending (the SR / HQ convention: red on the rows world until the package): the AZ rows (trt branch az-rows, d6 "
                "wip `az-rows`) close D7 (Loramus) and D8 (Maws). Before they apply on i3 / w1 the clauses quoted D7 / D8 are red on the rows "
                "world; after, every clause is green on both worlds except a kept K of az-rows (K1-K4), and none of these cards reads one red.")
D7Q = "D7: red on a rows world until the AZ rows apply"
D8Q = "D8: red on a rows world until the AZ rows apply"


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Azshara/az_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Azshara/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", "The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run "
                                 "is a rows defect (SHEET.md 8.2), a red C++ run is a module defect (the AZ2 list). A premise that fails is "
                                 "`nelze posoudit`, not red. " + ROWS_PENDING):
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
    L.append('family = "az"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Azshara"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-azshara/",')
    L.append("]")
    L.append('dungeon = "Azshara"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-azshara/", "rows:Azshara", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-azshara"')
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


CRLF = chr(13) + chr(10)  # a CRLF working copy (another tree's checkout) stays CRLF; the index and a new file are LF (FD2)


def put(path, text):
    old = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            old = f.read()
    if old is not None and CRLF in old:
        text = text.replace(chr(10), CRLF)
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


def add(cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, role="dps"):
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, trash_why, runs, companion, role))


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


# ================================================================ Azshara: units and the card's Lua
# health_max: the lab’s section 6 point 1 (the same on all five worlds): a kill is `.damage <HP * 2, rounded up to 100> 1 585`, said every second
# until the corpse is seen (the armour and resist of the spell form take part of it)
HP = {6190: 3016, 6193: 3125, 16479: 46, 7783: 4532, 15571: 1700000}


def dmg_for(entry):
    if entry not in HP:
        return 50000
    return int(math.ceil(HP[entry] * 2.0 / 100.0)) * 100


NAGA, MAWS = "Spitelash Warrior", "Maws"
# Round 1 (SHEET 9.4): the four guids are random-entry spawns (id 6190, id2 6193): each life is a Spitelash Warrior or a Spitelash
# Screamer (i2 20261102-155715: 35327 came as 6193, hp 3125). The wire names the life's entry; the guid keeps 6190's bits
# (0xf13000182e00xxxx), so benilla's TargetByName('Spitelash Warrior') (by_name.rs reads the name of the guid's entry) selects a Screamer
# life too, while UnitName says 'Spitelash Screamer'. Every naga pick accepts both names, every naga wire line reads both entries.
NAGA2 = "Spitelash Screamer"
G_NAGA = [35324, 35325, 35326, 35327]  # id 6190 / id2 6193 on all five worlds (the lab, S6.4); 51 such spawns in all


def ng(guid):
    """A naga's wire guid tag: the entry bits are 6190's (0x182e) whatever the life's entry."""
    return "[0xf13000182e00%04x]" % guid


def NE(fmt, guid=None):
    """A naga wire text for both entries: `fmt` holds `%d` for the entry (6190 the text, 6193 its `any`), `guid` adds the guid tag."""
    tail = (" " + ng(guid)) if guid else ""
    return dict(text=(fmt % 6190) + tail, any_=[(fmt % 6193) + tail])


def quest_clear(c="FALLBACK, setup: One without Fragmented Magic"):
    """`.quest remove 9364` until the log has no 9364: `.quest add` gives every call a new log slot (Player::AddQuest into FindQuestSlot(0),
    no duplicate check) and `.quest remove` frees only the first slot holding it (FindQuestSlot(9364)), so one remove can leave copies
    (round 1, SHEET 9.4: four adds, one remove, the Out read still saw the quest). The check comes before the say."""
    return [SELF_PICK, until("return trtq('%s') == 'quest absent'" % QUEST_SP, every=2, mx=6, sayc=".quest remove 9364",
                             c=c + "; said again while a copy is left (`.quest add` stacks copies, one remove frees one slot)")]
G_LORAMUS = 35865  # Loramus Thalipedes 7783 (S6.4)
MAELSTROM = ".go xyz 3512.29 -6618.08 0.01 1"  # the GO 99900 (template 300057, focus 1349), SHEET 1.2 / 1.3 (S6.8)
QUEST_SP = "Fragmented Magic"  # quest 9364 (S6.6)
FALL_HOP = "FALLBACK, setup: %s (open world: no door, nothing is passed); .go creature follows the live spot of a pathing unit"
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.quest add` / `.additem` take the server's selection)")
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
PULL_FB = "FALLBACK: a GM hit pulls him only if the walk-in has not (the check comes before the say)"
TRASH_WHY = ("the card plays at one spot of the open world (a hop to a unit, or to the maelstrom); nothing is cleared (the party is god): another "
             "naga that joins is a naga that cannot hurt a god, and no window reads an entry but the card's own")

# the card's Lua: One's auto-attack state (trtSwing by PLAYER_ENTER/LEAVE_COMBAT, trtswing() starts it by AttackTarget(): LUA_HQ's shape),
# the quest log read (trtq: objectives, trtqc: the complete flag, the 6th return of GetQuestLogTitle), the gossip reads (trtgo: the option
# texts, trtgt: a page text, trtgsel: select the option whose text holds a string), the `.gps` reply parsed from the system chat
# (trtGX / trtGY / trtGZ) with Maws' patrol comparison (trtgsnap, trtgcmp) and the hop to his live spot (trtgohop), and the anti-kite
# feeder (trtping)
LUA_AZ = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "trtW:RegisterEvent('PLAYER_ENTER_COMBAT') trtW:RegisterEvent('PLAYER_LEAVE_COMBAT') trtW:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "else local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end end) end return 'watch' end "
    "function trtswing() if not trtSwing then if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtq(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then "
    "local s = '' for j = 1, GetNumQuestLeaderBoards(i) do local x = GetQuestLogLeaderBoard(j, i) s = s .. tostring(x) .. ' ; ' end "
    "return 'quest ' .. t .. ' ; ' .. s end end return 'quest absent' end "
    "function trtqc(t) ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti, lv, tg, hd, co, cm = GetQuestLogTitle(i) "
    "if ti == t then return 'quest ' .. t .. ' complete=' .. ((cm == 1) and 'yes' or 'no') end end return 'quest ' .. t .. ' absent' end "
    "function trtgo() local t = { GetGossipOptions() } local s = '' for i = 1, table.getn(t), 2 do s = s .. '[' .. tostring(t[i]) .. ']' end return s end "
    "function trtgt(x) if string.find(tostring(GetGossipText()), x, 1, true) then return 'ok' end return 'no' end "
    "function trtgsel(x) local t = { GetGossipOptions() } for i = 1, table.getn(t), 2 do "
    "if string.find(tostring(t[i]), x, 1, true) then SelectGossipOption((i + 1) / 2) return 'sel+ ' .. x end end return 'sel- ' .. x end "
    "function trtgsnap() trtSX = trtGX trtSY = trtGY return 'snap ' .. tostring(trtSX) .. ' ' .. tostring(trtSY) end "
    "function trtgcmp() if not (trtSX and trtGX and trtSY and trtGY) then return 'mw patrol nogps' end "
    "local d = math.sqrt((trtGX - trtSX) * (trtGX - trtSX) + (trtGY - trtSY) * (trtGY - trtSY)) "
    "return 'mw patrol moved=' .. ((d > 10) and 'yes' or 'no') .. ' d=' .. math.floor(d) end "
    "function trtgohop() if not trtGX then return 'mw hop none' end "
    "SendChatMessage('.go xyz ' .. trtGX .. ' ' .. trtGY .. ' ' .. trtGZ .. ' 1', 'SAY') return 'mw hop done' end "
    "function trtping() if UnitName('target') ~= 'Maws' then TargetByName('Maws', true) end "
    "SendChatMessage('.damage 1 1 585', 'SAY') return 'mw ping' end "
    "return 'helpers'")


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


def pull_loops():
    """The walk-in pull first (a silent grace loop, 0.5 s ticks, up to 10 s), then the GM-hit fallback (1 s ticks, up to 4; the
    `until` checks before it says)."""
    return [until(IN_COMBAT, every=0.5, mx=20),
            until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB)]


def att(entry):
    return ATT_ANY % entry


def T(att_line, text, p0, span, quote, since="p", mn=1, **kw):
    """A timed line: the window starts p0 s after the first `attack start` (the wire line `att_line`) and lasts `span` s."""
    return E(text, after=since, anchor=att_line, plus=p0, within=span, mn=mn, quote=quote, **kw)


def ping():
    return lua("return trtping()", "FALLBACK: a 1-point GM hit feeds Maws' anti-kite timer (az:307-310), so a timed window is not cut by his reset; "
                                   "One's swing alone may miss for 30 s")

def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there (its reply lands in chat), so the silence is read."""
    return [mark(mk), say(".gps", GPS), wait_for("chat", "X: ", 20, after=mk), w(0.5)]


def back_off(name, steps=4, c="a player's step back from the unit (a hop puts One on its spot; a pull from inside the model leaves the core's back-out angle undefined)"):
    return [pick(name, every=0.5, mx=16), A({"step_back": steps}, c), w(1)]


def hop(guid, why, mk=None):
    acts = [say(".go creature %d" % guid, FALL_HOP % why)]
    if mk:
        acts.append(mark(mk))
    return acts + [w(5)]


def kill_named(name, entry=None, hold=1, also=None):
    """A GM kill of a living `name` only: the pick tries the name, then tabs at most 8 times, and gives up with no hit when none
    lives; the hit's `until` asks first and says only while the target is a living `name` (never the next mob by tab). `also`: a second
    name the gate accepts (the unit's other entry, see NAGA2)."""
    n = esc(name)
    live = "UnitName('target') == '%s' and not UnitIsDead('target')" % n
    if also:
        live = "(UnitName('target') == '%s' or UnitName('target') == '%s') and not UnitIsDead('target')" % (n, esc(also))
        name = "%s or %s" % (name, also)
    return [until("if %s then trtKN = nil return true end trtKN = (trtKN or 0) + 1 "
                  "if trtKN > 9 then trtKN = nil return true end "
                  "if trtKN == 1 then TargetByName('%s', true) else TargetNearestEnemy() end return false" % (live, n),
                  every=1, mx=11),
            w(0.5),
            until("return not (%s)" % live, every=1, mx=15, sayc=GM_HIT % dmg_for(entry), face=True,
                  c="FALLBACK: the kill is a GM hit (spell form), said only while the target is a living %s" % name),
            w(hold)]


gm_kill = kill_named


def boss_kill(name, entry, mk="d", me="de", hold=5):
    """The gated kill of a boss (after its windows): the mark `d` is right before the first hit (the death line comes on the killing hit),
    the end mark `de` closes the windows `hold` s after the corpse."""
    return [mark(mk)] + kill_named(name, entry, hold) + [mark(me)]


def hp_to(name, entry, target, mk0, mk1, every=1, plain=False):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's read of
    the unit's percent against the table's health_max. It is said once: a guard keeps a second hit off for 8 s (a stalled reply would say
    it twice and kill) unless the health has moved (then 3 s), and the size of the next hit is corrected by what the last one did (armour
    and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the unit under target + 5 %.
    Round 1 (SHEET 9.5): `plain` says the plain form `.damage N` (flat damage, DealDamage straight: Commands.cpp:3032-3040), which passes
    Immune All 29230; the spell form is absorbed by it ("Your Smite is absorbed by Har'gesh Doomcaller"), so a push in the void is plain."""
    n = esc(name)
    form = "''" if plain else "' 1 %d'" % GM_HIT_SPELL
    code = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
            "local p = UnitHealth('target') * 100 / UnitHealthMax('target') "
            "if p < %d then trtPT = nil return true end "
            "if trtPT then local d = GetTime() - trtPT local moved = trtPP and trtPP - p > 0.3 "
            "if d < 3 or (d < 8 and not moved) then return false end "
            "if moved then trtEF = (trtPP - p) / trtPW end end "
            "local h = (p - %d) / (trtEF or 1) trtPT = GetTime() trtPP = p trtPW = h "
            "SendChatMessage('.damage ' .. math.floor(h * %d / 100) .. %s, 'SAY') return false"
            % (n, n, target + 5, target, HP[entry], form))
    return [lua("trtPT = nil trtPP = nil trtEF = nil return 'push'"), mark(mk0),
            until(code, every=every, mx=30, mk=mk1,
                  c="FALLBACK: the HP step is one sized GM hit (%s form) to %d %%, said once (a guard), read again every second"
                    % ("plain" if plain else "spell", target))]


def lab_proof(name, tag="", also=None):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (on i3 a world stall ran the chat command before the
    selection reached the server), then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20, also=also),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), clear_target(), w(0.5)]


def w2_checks(classes, nm, tag=""):
    # Opus review F5: the windows close on the end mark `aie` (a `within = 22` ran past the Setup's end and was clipped)
    first, rest = classes[0], classes[1:]
    return [E(first, "chat", any_=rest or None, after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s; neither, and the world cannot be judged" % (nm, " or ".join(classes))),
            E("AIName: ", "chat", after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2: the `.npc aiinfo` reply came"),
            E("AIName: EventAI", "chat", after="ai" + tag, before="aie" + tag, mn=1,
              quote="W3: %s carries ai_name EventAI on all five worlds (the lab’s section 6 point 1; the tail rows `tail:109` are on all five "
                    "too, point 2), so the reply is recorded and tells no mode; W2 does" % nm)]


# ================================================================ the Spitelash naga helpers
SHEEP = "for i = 1, 16 do local t = UnitDebuff('target', i) if t and string.find(t, 'Polymorph') then return true end end return false"


def poly_cast(t):
    """One's Polymorph: a mage casts it by the spell's name; any other class says the cast (`.cast 118 triggered`, still a player's cast:
    the module's gate reads the hitter's type, az:59, and so do the rows' conditions)."""
    return [lua("if UnitClass('player') == 'Mage' then CastSpellByName('Polymorph') return '%s cast=spell' end "
                "SendChatMessage('.cast 118 triggered', 'SAY') return '%s cast=gm'" % (t, t),
                "FALLBACK when One is not a mage: `.cast 118 triggered` (a player's cast still)"),
            w(2)]


def sheep(t):
    """The sheep is read (Lua UnitDebuff): a resisted Polymorph is cast again (the check comes before the say), then the read says it."""
    return [until(SHEEP, every=2, mx=2, sayc=".cast 118 triggered", c="FALLBACK: a resisted Polymorph is cast again"),
            lua("for i = 1, 16 do local t = UnitDebuff('target', i) if t and string.find(t, 'Polymorph') then return '%s sheep=yes' end end "
                "return '%s sheep=no'" % (t, t)),
            w(0.5)]


def naga_prep(tag, guid, quest, why):
    """GM on; a far hop (Loramus's spawn, about 1700 yd from every naga: the wire creates the naga again, so its `seen` is fresh); the hop to the
    Warrior's live spot; the quest set; the pick; 20 yd back (its aggro is 18 yd, Polymorph reaches 30 yd); GM off."""
    acts = gm_on()
    acts += [mark("k" + tag),
             say(".go creature %d" % G_LORAMUS, FALL_HOP % "out of sight of the nagas: the next hop creates them again on the wire"), w(4)]
    acts += hop(guid, why, mk="in" + tag)
    acts += quest_clear("FALLBACK, setup: One without Fragmented Magic (an earlier run or step may have left it)")
    if quest == "add":
        acts += [say(".quest add 9364", "FALLBACK: Fragmented Magic (9364) from Archmage Xylem needs 9362 and a mage (Q2); the giver is not what is tested"),
                 w(2)]
    acts += [lua("return trtq('%s')" % QUEST_SP)]
    acts += GM_OFF
    acts += [pick_alive(NAGA, every=0.5, mx=16, also=NAGA2),
             A({"step_back": 20}, "a player's step back from the naga (a hop puts One on its spot): Polymorph reaches 30 yd, its aggro 18 yd"),
             w(1)]
    return acts


def naga_premises(tag, with_quest):
    """The premises every naga step starts with: the naga seen at the hop and the quest as the step needs it."""
    out = [E(after="in" + tag, before="p" + tag, mn=1, premise=True,
             quote="a far hop first, so the wire creates the naga again: its `seen` at the hop (35324-35327: a Warrior 6190 or a Screamer 6193 "
                   "each life, SHEET 9.4); otherwise cannot judge", **NE("seen %d hp"))]
    if with_quest:
        out.append(E("quest %s ; Polymorph Clone slain: " % QUEST_SP, "lua", after="k" + tag, before="p" + tag, mn=1, premise=True,
                     quote="Fragmented Magic (9364) is in the log, incomplete; otherwise cannot judge"))
    else:
        out.append(E("quest absent", "lua", after="k" + tag, before="p" + tag, mn=1, premise=True,
                     quote="One has no Fragmented Magic (9364); otherwise cannot judge"))
    return out


# ================================================================ az-spitelash
def card_spitelash():
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the nagas hit a god for nothing"), w(1),
            lua(LUA_AZ, "the card's Lua helpers: the swing, quest log, gossip and `.gps` reads"),
            lua("return trtwatch()", "the swing and `.gps` watcher is armed"),
            say(".go creature %d" % G_LORAMUS, FALL_HOP % "out of sight of the nagas (their `seen` is read after the next hop)"), w(4)]
    acts += hop(G_NAGA[0], "the first Warrior's live spot (W2 is read at him)", mk="in")
    acts += lab_proof(NAGA, also=NAGA2)
    acts += quest_clear("FALLBACK, setup: One without Fragmented Magic (an earlier run may have left it)")
    acts += [lua("return trtq('%s')" % QUEST_SP), w(1, "F1: the read's line lands before the window's end mark"), mark("su")]
    chk = w2_checks(["mobs_spitelashesAI", "CreatureEventAI"], NAGA)
    chk.append(E(after="in", before="su", mn=1, premise=True,
                 quote="the wire's first look at the naga at the hop (35324: a Warrior 6190 or a Screamer 6193 each life, SHEET 9.4); otherwise "
                       "cannot judge", **NE("seen %d hp")))
    chk.append(E("quest absent", "lua", after="in", before="su", mn=1, premise=True,
                 quote="One has no Fragmented Magic (9364); otherwise cannot judge"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "the world proof at a Spitelash Warrior (W2, W3): `.npc aiinfo` names the module's class or EventAI; One has no 9364", acts, chk)

    # ---- No quest (SP2) at 35324
    a = naga_prep("nq", G_NAGA[0], "remove", "the first Warrior's live spot") + [mark("pnq"), stamp("trtP")] + poly_cast("aznq") + sheep("aznq")
    a += at("trtP", 14, "enq")
    a += [lua("return 'aznq t=' .. (UnitExists('target') and tostring(UnitName('target')) or 'none')", "the naga is still there at p+14"), w(1)]
    a += at("trtP", 16, "enq2")
    c = naga_premises("nq", False) + [
        E("aznq sheep=yes", "lua", after="pnq", before="enq2", mn=1, premise=True, quote="the Warrior is a sheep (Polymorph on it); otherwise cannot judge"),
        F("seen 16479 ", after="pnq", within=14,
          quote="SP2: without Fragmented Magic a Polymorph starts no tail: no Polymorph Clone (16479) in p..p+14 (`az:61` / condition 9026802)"),
        F(after="pnq", within=14, quote="SP2: and the Warrior (35324) is not despawned in p..p+14 (an ordinary Polymorph)",
          **NE("gone %d", G_NAGA[0])),
        E("aznq t=Spitelash", "lua", after="enq", before="enq2", mn=1, quote="SP2: the Warrior is still selectable at p+14 (35324 stays)")]
    st_nq = Step("No quest", "Without Fragmented Magic: a Polymorph on the Warrior makes a sheep and nothing more -- no clones, the naga stays", a, c)

    # ---- Tail (SP1, SP4-SP7, SP9, SP14) at 35325
    a = naga_prep("tl", G_NAGA[1], "add", "the second Warrior's live spot") + [mark("ptl"), stamp("trtP")] + poly_cast("aztl") + sheep("aztl")
    a += at("trtP", 4, "ptl4")
    a += [wait_for("wire", "seen 16479 ", 12, after="ptl"), w(0.5),
          pick("Polymorph Clone", every=0.5, mx=8), FACE,
          lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot (round 3, "
              "SHEET 9.6: no step back, the slope behind One hid every clone)"), w(1),
          A({"shot": "clones"}, "the clones stand where the sheep stood; no Warrior in the shot"), w(1),
          mark("kctl"), say(GM_HIT % 200, "FALLBACK: One's blow on one clone (the kill is One's: quest credit); a GM hit in the spell form: "
                                          "a plain `.damage` with no victim starts One's melee from range (Hateforge 9.7), and the swing "
                                          "would then follow the next naga pick and break its Polymorph (F2)"), w(2),
          lua("return trtq('%s')" % QUEST_SP), w(1)]
    a += at("trtP", 31, "etl")
    c = naga_premises("tl", True) + [
        E("aztl sheep=yes", "lua", after="ptl", before="etl", mn=1, premise=True, quote="the Warrior is a sheep (Polymorph on it); otherwise cannot judge"),
        F("seen 16479 ", after="ptl", within=3, quote="SP7: no clone before p+3 (the tail waits 5 s after the hit, D1: 4.0-5.0 s on rows, `az:80-84`)"),
        E("seen 16479 ", after="ptl", within=14, mn=2, mx=5, per_unit=True,
          quote="SP1 / SP7: with Fragmented Magic incomplete, Polymorph on the Warrior makes 2-5 Polymorph Clones (16479) in p..p+14 "
                "(`az:87-98` / `tail:95-97`, `tail:100-105`)"),
        F(after="ptl", within=6, **NE("start 29124 by %d"),
          quote="SP4: 'become a sheep' 29124 is not cast on a sheep (not cast: removed, AZ2 item 2; was refused, `az:65`, `CreatureAI.cpp:50-80` / `tail:84`)"),
        F(after="ptl", within=14, **NE("start 28406 by %d"),
          quote="SP5: 'summon copies' 28406 is not cast by the sheep (not cast: removed, AZ2 item 1; was refused, `az:85` / `tail:93` under 9026804); else its own 1+1d4 clones double the tail"),
        F(after="ptl", within=14, **NE("start 6924 by %d"),
          quote="SP6: 'visual explosion' 6924 sends no start: it is cast triggered (no start, see the spell line below; AZ2 item 2)"),
        E(after="ptl", within=9, mn=1, **NE("spell 6924 by %d"),
          quote="SP6 / AZ2 item 2: the sheep's 'visual explosion' 6924 goes out triggered (a spell go, no start) with the clones, `az:84` / `tail:94` datalong2 2; "
                "p..p+9 holds the rows' 4.0-5.0 s (D1) after the hit and the FALLBACK cast's lag (az-rows-2 GO-review L1)"),
        E(after="ptl4", within=5, mn=1,
          quote="SP9: the Warrior (35325) despawns after the summons, in p+4..p+9 (`az:73-77` ForcedDespawn / `tail:98` DESPAWN 1 ms)",
          **NE("gone %d", G_NAGA[1])),
        F(after="ptl", within=14, quote="SP9: no kill: the Warrior leaves without dying (no corpse, no loot)", **NE("hp- %d 0/")),
        E("Polymorph Clone slain: 1/50", "lua", after="kctl", before="etl", mn=1,
          quote="SP14: a clone killed by One counts 1/50 for 9364 (`quest_template` 9364: 16479 x 50, S6.6)"),
        E("gone 16479 ", any_=["hp- 16479 0/"], after="ptl", within=30, mn=2, per_unit=True,
          quote="SP7: every clone is gone by p+30 (12 s timed-or-dead, or the one One killed)"),
        EYES("clones", "Polymorph Clones (small sheep models) stand where the Warrior's sheep stood and the target frame names one 'Polymorph Clone' with a sheep portrait; no Warrior in the shot (the 2-5 count is the wire's SP1 above: the clones stand up to ~7 yd apart, so not every one is in the frame; i3-20261103-062045 showed 1 of 2)")]
    st_tl = Step("Tail", "With Fragmented Magic: a Polymorph makes 2-5 Polymorph Clones about 5 s later and the Warrior vanishes; no 29124 / 28406 cast, 6924 shows; one clone killed counts 1/50", a, c)

    # ---- Kill (SP10) at 35327
    a = naga_prep("kl", G_NAGA[3], "add", "the fourth Warrior's live spot") + [mark("pkl"), stamp("trtP")] + poly_cast("azkl") + sheep("azkl")
    a += [mark("kdkl")] + kill_named(NAGA, 6193, 1, also=NAGA2)
    a += at("trtP", 16, "ekl")
    c = naga_premises("kl", True) + [
        E("azkl sheep=yes", "lua", after="pkl", before="ekl", mn=1, premise=True, quote="the Warrior is a sheep (Polymorph on it); otherwise cannot judge"),
        E(after="kdkl", within=8, mn=1, premise=True,
          quote="the sheep is dead inside its 5 s (a GM hit at p+2..p+4, FALLBACK; a Warrior 6190 or a Screamer 6193 this life, SHEET 9.4); "
                "otherwise cannot judge", **NE("hp- %d 0/")),
        F("seen 16479 ", after="pkl", within=14,
          quote="SP10: a sheep killed inside the 5 s gives no clones (`az:70-98`: `UpdateAI` does not run for the dead / condition 1000 on every tail step)")]
    st_kl = Step("Kill", "A Polymorph on a fresh Warrior and the sheep killed inside the 5 s: no clones", a, c)

    # ---- Twice (SP3) at 35326
    a = naga_prep("tw", G_NAGA[2], "add", "the third Warrior's live spot") + [mark("ptw"), stamp("trtP")] + poly_cast("aztw") + sheep("aztw")
    a += poly_cast("aztwb")
    a += at("trtP", 20, "etw")
    c = naga_premises("tw", True) + [
        E("aztw sheep=yes", "lua", after="ptw", before="etw", mn=1, premise=True, quote="the Warrior is a sheep (Polymorph on it); otherwise cannot judge"),
        E("aztwb cast=", "lua", after="ptw", before="etw", mn=1, premise=True, quote="the second Polymorph is cast, 2-4 s after the first; otherwise cannot judge"),
        E("seen 16479 ", after="ptw", within=18, mn=2, mx=5, per_unit=True,
          quote="SP3: two Polymorphs make one tail: 2-5 clones, not up to 10 (`az:59` !spellhit / inverse phase mask 2 after SET_PHASE 1, `tail:85`)"),
        E(after="ptw", within=18, mn=1, mx=1, quote="SP3 / SP9: the Warrior (35326) despawns once", **NE("gone %d", G_NAGA[2]))]
    st_tw = Step("Twice", "Two Polymorphs on one fresh Warrior inside the window: one tail (2-5 clones, not more), one despawn", a, c)

    # ---- Broken (SP17) at 35324 again (a Warrior the No-quest step left whole: its Polymorph ended, no spellhit was set without the quest)
    a = naga_prep("br", G_NAGA[0], "add", "the first Warrior's live spot again (the No-quest step left it whole)") + [mark("pbr"), stamp("trtP")]
    a += poly_cast("azbr") + sheep("azbr")
    a += [mark("bkbr"), say(GM_HIT % 1, "FALLBACK: one point of damage breaks the Polymorph, so the naga is not a sheep when its 5 s run out (SP17)"), w(1),
          lua("for i = 1, 16 do local t = UnitDebuff('target', i) if t and string.find(t, 'Polymorph') then return 'azbrb sheep=yes' end end "
              "return 'azbrb sheep=no'")]
    a += at("trtP", 3, "pbr3")
    a += at("trtP", 16, "ebr")
    c = naga_premises("br", True) + [
        E("azbr sheep=yes", "lua", after="pbr", before="ebr", mn=1, premise=True, quote="the Warrior is a sheep (Polymorph on it); otherwise cannot judge"),
        E(after="bkbr", within=4, mn=1, premise=True, **NE("aura- %d 118"),
          quote="the hit broke the Polymorph (aura 118 off the Warrior) before its 5 s; otherwise cannot judge"),
        F(after="pbr", within=14, **NE("start 28406 by %d"),
          quote="SP17 / AZ2 item 1: a Warrior that broke free casts no 'summon copies' 28406 (the cast is gone, old `az:85` / old `tail:93`)"),
        E("seen 16479 ", after="pbr", within=14, mn=2, mx=5, per_unit=True,
          quote="SP17 / AZ2 item 1: the scripted 2-5 clones only, no 28406 clones on top (`az:87-98` / `tail:95-97`, `tail:100-105`)"),
        E(after="pbr3", within=6, mn=1, **NE("spell 6924 by %d"),
          quote="SP17 / AZ2 item 2: the explosion 6924 goes out triggered with the clones, in p+3..p+9 (a spell go, no start)")]
    st_br = Step("Broken", "A Polymorph broken by one point of damage inside the 5 s: the naga casts no 'summon copies' and the clones stay 2-5 (AZ2 item 1 fixed)", a, c)

    # ---- Out
    a = gm_on() + [mark("kot")] + quest_clear("FALLBACK, setup: One without Fragmented Magic again") + [
        lua("return trtq('%s')" % QUEST_SP), w(1), mark("eot")]
    c = [E("quest absent", "lua", after="kot", before="eot", mn=1, quote="Q2: Fragmented Magic is out of the log again")]
    st_out = Step("Out", "One without Fragmented Magic again", a, c)

    hd = ("Measures W2, W3, SP1-SP7, SP9, SP10, SP14, SP17, Q2 (as set by the card). Steps: Setup, No quest (35324), Tail (35325), Kill (35327), "
          "Twice (35326), Broken (35324 again: a Warrior the No-quest step left whole). Expected reds: none on either world, before and after the AZ rows apply, except the AZ2 pair named below (SP1-SP7, SP9, SP10, SP14 and SP17 "
          "are equal by construction, SHEET 1.9; the az-rows package does not touch the tail rows). SP17 reads AZ2 item 1 fixed (no 28406, 2-5 clones, the explosion 6924 shows); it and the Tail step's SP6 expect are red on a world without the AZ2 module build or az-rows-2. A rerun within 333 s finds "
          "the Tail, Kill, Twice and Broken Warriors dead or gone: the premises say 'nelze posoudit', restart or wait. One alone, god; One is a "
          "mage if the lab has one, else Polymorph is the marked `.cast 118 triggered` FALLBACK.")
    add("az-spitelash", "_trash", "Azshara: the Spitelash Polymorph tail for Fragmented Magic (SP1-SP7, SP9, SP10, SP14, SP17)",
        finish(setup, [st_nq, st_tl, st_kl, st_tw, st_br, st_out]), 200, "both", [hd], trash_why=TRASH_WHY)



# ================================================================ az-loramus
def gossip_open(tag, c="a player's click on Loramus (faction 35, npc_flags 3): the gossip window opens"):
    return [click(G_LORAMUS, c), until("return GossipFrame:IsVisible() and true or false", every=0.5, mx=14), w(0.5)]


def gossip_close():
    return lua("CloseGossip() CloseQuest() return 'closed'", "the window is closed the way a player closes it")


STORY = [  # (page text prefix, the one option's text prefix, the row's source)
    ("In the age of war", "Please continue", "npc_text 1813 / broadcast 4246, `az:143-145`"),
    ("Tragically", "I do not understand", "npc_text 1814 / broadcast 4248, `az:146-148`"),
    ("What Sevine", "Indeed", "npc_text 1815 / broadcast 4250, `az:149-151`"),
    ("Their minds are now tainted", "I will do this with", "npc_text 1816 / broadcast 4253, `az:152-154`: the option reads '... with or without your help' (AZ2 item 3), the card reads the prefix"),
    ("Then let us pretend", "Yes", "npc_text 1817 / broadcast 4255, `az:155-157`"),
]


def card_loramus():
    # Setup: W2 at a Spitelash (Loramus's script has gossip hooks and no AI: both worlds give him the core's default class), then Loramus
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the card is read, not survived"), w(1),
            lua(LUA_AZ, "the card's Lua helpers: quest log, gossip reads"), lua("return trtwatch()", "the watcher is armed"),
            say(".go creature %d" % G_LORAMUS, FALL_HOP % "out of sight of the nagas (their `seen` is read after the next hop)"), w(4)]
    acts += hop(G_NAGA[0], "the first Warrior's live spot (W2 is read at him, not at Loramus: his script has no AI)", mk="in")
    acts += lab_proof(NAGA, also=NAGA2)
    acts += hop(G_LORAMUS, "Loramus Thalipedes' spawn (7783 stands still)", mk="inl")
    acts += [SELF_PICK, say(".quest remove 2744", "FALLBACK, setup: One without The Demon Hunter (an earlier run may have left it)"), w(2),
             say(".quest remove 3141", "FALLBACK, setup: One without Loramus (3141)"), w(2),
             lua("return trtqc('The Demon Hunter')"), lua("return trtqc('Loramus')"), w(1, "F1: the reads land before the end mark"), mark("su")]
    chk = w2_checks(["mobs_spitelashesAI", "CreatureEventAI"], NAGA)
    chk += [E(after="in", before="su", mn=1, premise=True,
              quote="the wire's first look at the naga at the hop (a Warrior 6190 or a Screamer 6193 each life, SHEET 9.4); otherwise cannot judge",
              **NE("seen %d hp")),
            E("seen 7783 hp", after="inl", before="su", mn=1, premise=True,
              quote="the wire's first look at Loramus Thalipedes (7783, guid %d, S6.4); otherwise cannot judge" % G_LORAMUS),
            E("quest The Demon Hunter absent", "lua", after="inl", before="su", mn=1, premise=True, quote="One has no 2744 (Q1); otherwise cannot judge"),
            E("quest Loramus absent", "lua", after="inl", before="su", mn=1, premise=True, quote="One has no 3141 (Q1); otherwise cannot judge"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "the world proof at a Spitelash (W2, W3), then Loramus Thalipedes; One has neither 2744 nor 3141", acts, chk)

    # ---- Greeting (LO1, LO7)
    a = GM_OFF + [mark("gr0")] + gossip_open("gr") + [
        lua("return 'lo greet open=' .. (GossipFrame:IsVisible() and 'yes' or 'no')"),
        lua("return 'lo greet text=' .. trtgt('Can you see them, mortal?') .. ' opts=' .. trtgo()", "the greeting text and the option texts the window holds"),
        w(0.5), gossip_close(), w(1), mark("gr1")]
    c = [E("lo greet open=yes", "lua", after="gr0", before="gr1", mn=1, premise=True, quote="the click opened Loramus' gossip window; otherwise cannot judge"),
         E("lo greet text=ok", "lua", after="gr0", before="gr1", mn=1,
           quote="LO1: the greeting is npc_text 1796 'Can you see them, mortal? ...' (`az:121-122`, `az:130` / the core's gossip: npc_gossip 35865 -> 1796, S6.5)"),
         E("lo greet text=ok opts=", "lua", after="gr0", before="gr1", mn=1, premise=True,
           quote="the greeting read came (`trtgo()` lists the options as '[text]', nothing for none); otherwise cannot judge"),
         F("opts=[", "lua", after="gr0", before="gr1",
           quote="LO7: without 2744 or 3141 the window holds no option (`az:124`, `az:127`; the same on a rows world today); round 1 (SHEET 9.4) "
                 "expected 'opts=[]', which an empty list never prints")]
    st_gr = Step("Greeting", "One clicks Loramus without either quest: the greeting text and no option", a, c)

    # ---- Help (LO2, LO3, Q1)
    a = gm_on() + [mark("hp0"), SELF_PICK, say(".quest add 2744", "FALLBACK: The Demon Hunter (2744) from Gizelton / the chain 2743; the giver is not what is tested"), w(2),
                   lua("return trtqc('The Demon Hunter')")] + GM_OFF + gossip_open("hp") + [
        lua("return 'lo help open=' .. (GossipFrame:IsVisible() and 'yes' or 'no') .. ' opts=' .. trtgo()", "the option texts the window holds"),
        lua("return trtgsel('Can you help me?')", "a player's pick of the option"), w(2),
        lua("return 'lo help closed=' .. (GossipFrame:IsVisible() and 'no' or 'yes')"),
        lua("return trtqc('The Demon Hunter')"), gossip_close(), w(1), mark("hp1")]
    c = [E("quest The Demon Hunter complete=no", "lua", after="hp0", before="hp1", mn=1, premise=True,
           quote="2744 is in the log, not complete, before the pick (SpecialFlags 2: only the gossip completes it, Q1); otherwise cannot judge"),
         E("lo help open=yes", "lua", after="hp0", before="hp1", mn=1, premise=True, quote="the click opened Loramus' gossip window; otherwise cannot judge"),
         E("opts=[Can you help me?]", "lua", after="hp0", before="hp1", mn=1,
           quote="LO2: while 2744 is incomplete the window holds 'Can you help me?' (`az:124-125` / " + D7Q + ")"),
         E("sel+ Can you help me?", "lua", after="hp0", before="hp1", mn=1,
           quote="LO2 / LO3: the option is there to pick (`az:124-125` / " + D7Q + "; F11: no premise, a missing option is the rows defect itself, "
                 "so the step reads red, not `nelze posoudit`)"),
         E("lo help closed=yes", "lua", after="hp0", before="hp1", mn=1,
           quote="LO3: choosing it closes the window (`az:139-142`, CLOSE_GOSSIP_MENU / " + D7Q + ")"),
         E("quest The Demon Hunter complete=yes", "lua", after="hp0", before="hp1", mn=1,
           quote="LO3 / Q1: and completes 2744 (`AreaExploredOrEventHappens(2744)`, `az:139-142` / " + D7Q + ")")]
    st_hp = Step("Help", "With 2744: Loramus offers 'Can you help me?'; picking it closes the window and completes The Demon Hunter", a, c)

    # ---- Story (LO4, LO5, LO6, Q1)
    a = gm_on() + [mark("sy0"), SELF_PICK, say(".quest add 3141", "FALLBACK: Loramus (3141) from Loramus after 2744; the giver is not what is tested"), w(2),
                   lua("return trtqc('Loramus')")] + GM_OFF + gossip_open("sy") + [
        lua("return 'lo story open=' .. (GossipFrame:IsVisible() and 'yes' or 'no') .. ' opts=' .. trtgo()", "the option texts the window holds"),
        lua("return trtgsel('Tell me your story')", "a player's pick of the option"),
        until("return trtgt('%s') == 'ok'" % STORY[0][0], every=0.5, mx=6)]
    for i, (txt, opt, src) in enumerate(STORY, 1):
        a += [lua("return 'lo p%d text=' .. trtgt('%s') .. ' opts=' .. trtgo()" % (i, txt), "page %d: its text and its option" % i)]
        a += [lua("return trtgsel('%s')" % opt, "a player's pick of the page's option"), w(0.5)]
        if i < len(STORY):
            a += [until("return trtgt('%s') == 'ok'" % STORY[i][0], every=0.5, mx=6)]
        else:
            a += [w(2)]
    a += [lua("return 'lo story closed=' .. (GossipFrame:IsVisible() and 'no' or 'yes')"), lua("return trtqc('Loramus')"), gossip_close(), w(1), mark("sy1")]
    c = [E("quest Loramus complete=no", "lua", after="sy0", before="sy1", mn=1, premise=True,
           quote="3141 is in the log, not complete, before the story (SpecialFlags 2, Q1); otherwise cannot judge"),
         E("lo story open=yes", "lua", after="sy0", before="sy1", mn=1, premise=True, quote="the click opened Loramus' gossip window; otherwise cannot judge"),
         E("opts=[Tell me your story]", "lua", after="sy0", before="sy1", mn=1,
           quote="LO4: while 3141 is incomplete the window holds 'Tell me your story' (and not 'Can you help me?', 2744 being done) (`az:127-128` / " + D7Q + ")")]
    for i, (txt, opt, src) in enumerate(STORY, 1):
        c.append(E("lo p%d text=ok opts=[%s" % (i, opt), "lua", after="sy0", before="sy1", mn=1,
                   quote="LO5: page %d reads '%s...' and offers '%s...' (%s / %s)" % (i, txt, opt, src, D7Q)))
    c += [E("lo story closed=yes", "lua", after="sy0", before="sy1", mn=1, quote="LO6: 'Yes' closes the window (`az:163-166` / " + D7Q + ")"),
          E("quest Loramus complete=yes", "lua", after="sy0", before="sy1", mn=1,
            quote="LO6 / Q1: and completes 3141 (`AreaExploredOrEventHappens(3141)`, `az:163-166` / " + D7Q + ")")]
    st_sy = Step("Story", "With 3141: 'Tell me your story', the five pages, 'Yes' closes the window and completes Loramus", a, c)

    # ---- Out
    a = gm_on() + [mark("ou0"), SELF_PICK, say(".quest remove 2744", "FALLBACK, setup: both quests out again"), w(2),
                   say(".quest remove 3141", "FALLBACK, setup: both quests out again"), w(2),
                   lua("return trtqc('The Demon Hunter')"), lua("return trtqc('Loramus')"), w(1, "F1: the reads land before the end mark"), mark("ou1")]
    c = [E("quest The Demon Hunter absent", "lua", after="ou0", before="ou1", mn=1, quote="Q1: 2744 is out of the log again"),
         E("quest Loramus absent", "lua", after="ou0", before="ou1", mn=1, quote="Q1: 3141 is out of the log again")]
    st_out = Step("Out", "Both quests out of the log again", a, c)

    hd = ("Measures W2, W3 (at the Spitelash Warrior 35324: Loramus' script has gossip hooks and no AI, so he cannot prove the world), LO1-LO7, Q1. "
          "Expected reds: none on the C++ world. On the rows world before the AZ rows apply: Help (LO2, LO3) and Story (LO4-LO6) (D7: "
          "no gossip_menu, no gossip_menu_option, no QUEST_EXPLORED; 2744 and 3141 cannot be completed there); after them: none (menus "
          "778300-778305 close D7, no kept K is read here). Greeting (LO1, LO7) is equal on both "
          "(the core's gossip). Quests are set by `.quest add` (FALLBACK, marked); the window is opened by a click and the options picked by "
          "SelectGossipOption, as a player does.")
    add("az-loramus", "Loramus", "Azshara: Loramus Thalipedes' gossip for The Demon Hunter and Loramus (LO1-LO7, Q1)",
        finish(setup, [st_gr, st_hp, st_sy, st_out]), 120, "both", [hd], trash_why=TRASH_WHY)



# ================================================================ az-maws, az-maws-reset
USE_BUOY = ("for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
            "if l and string.find(l, 'item:21136', 1, true) then UseContainerItem(b, s) return 'mw use bag ' .. b .. ' slot ' .. s end end end "
            "return 'mw use none'")
# Opus review F3: TargetByName's target is read a frame late (memory: card Lua pitfalls), so a loop that picks and reads in one tick answers
# false on its first tick; the old buoy fallback said `.cast 25783 triggered` on that tick and could call a second Maws. The pick asks first,
# picks only when the target is not Maws yet, and the next tick reads it.
MAWS_PICK = "if UnitName('target') == 'Maws' then return true end TargetByName('Maws', true) return false"
# W2 at Maws: the module's class on a C++ world; on a rows world CreatureEventAI once the AZ rows set ai_name EventAI, before them the core's
# permit pick for a creature with no ai_name (AggressorAI for a hostile faction, ReactorAI for one neutral to all: `CreatureAISelector.cpp:37-87`).
MAWS_CLASSES = ["mob_mawsAI", "CreatureEventAI", "AggressorAI", "ReactorAI"]


def maws_setup():
    """Setup of both Maws cards: the maelstrom, any living Maws of an earlier run killed (he lives 9000000 ms), the buoy from the bag at the focus
    (FALLBACK `.cast 25783 triggered`), Maws seen, W2 at him. Maws has no spawn on any world (S6.4), so the buoy is the only way to him."""
    acts = [mark("s0"), say(".gm on"), w(1),
            say(".god on", "One cannot die: the invincibility threshold keeps 1 hp, also under water (z -7.5) and against Rampage; the fights are read, not survived"), w(1),
            lua(LUA_AZ, "the card's Lua helpers: the swing, `.gps` parse, patrol comparison, anti-kite feeder, reset recorder"),
            lua("return trtwatch()", "the swing and `.gps` watcher is armed"),
            say(".go creature %d" % G_LORAMUS, FALL_HOP % "out of sight of the maelstrom (about 490 yd): the summon is created fresh on the wire"), w(4),
            say(MAELSTROM, "FALLBACK, setup: the maelstrom's shore, the focus GO 99900 under One's feet (open world; nothing is passed); "
                          "floor-ok: the GO 99900's own spot on the sea's surface, the lint reads no liquid (the sea floor is 66.7 yd down)"), w(6), mark("mel")]
    acts += kill_named(MAWS, 15571, 1)
    acts += [SELF_PICK, say(".additem 21136", "FALLBACK, setup: the Arcanite Buoy (quest 8729's source item; the questline is not played)"), w(2),
             mark("u"), lua(USE_BUOY, "a player's use of the buoy from the bag, at the focus (MW1, X1): 25783 casts and sends event 9542"),
             wait_for("wire", "seen 15571", 30, after="u"), w(1),
             until(MAWS_PICK, every=1, mx=8, c="the pick of the called Maws (a frame late: the next tick reads it)"),
             until(MAWS_PICK, every=12, mx=2, sayc=".cast 25783 triggered",
                   c="FALLBACK: the buoy's cast by GM (triggered: no focus, no item) only if no Maws could be picked; the check comes before the say (F3)"),
             w(1)]
    acts += lab_proof(MAWS)
    acts += [mark("su")]
    chk = [E("seen 15571 hp", after="u", before="su", mn=1, premise=True,
             quote="MW1 / X1: the buoy at the focus 1349 calls Maws (event 9542, delay 7: 15571 at 3561.73 -6647.2 -7.5); the wire's first look at him; "
                   "otherwise cannot judge"),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came; otherwise the world cannot be judged"),
           E(MAWS_CLASSES[0], "chat", any_=MAWS_CLASSES[1:], after="ai", before="aie", mn=1, premise=True,
             quote="W2: Maws answers `.npc aiinfo` with %s: the class names the world (mob_mawsAI = the module, CreatureEventAI = the AZ rows, "
                   "AggressorAI / ReactorAI = a rows world before them); none of them, and the world cannot be judged" % " or ".join(MAWS_CLASSES)),
           E("mob_mawsAI", "chat", any_=["CreatureEventAI"], after="ai", before="aie", mn=1,
             quote="W2 / %s: Maws runs a script, the module's mob_mawsAI (`az:337-340`) or the AZ rows' EventAI (ai_name EventAI, rules "
                   "1557111-1557164); a rows world before them answers the core's default class (230 S6.3: the base rules 1557101-07 lie inactive "
                   "under ai_name '')" % D8Q),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "the maelstrom: the buoy called Maws (MW1); the world proof at Maws (W2)", acts, chk)


def maws_to_him(tag, steps=8):
    """One goes to where Maws is now: he has no spawn, so no `.go creature`: a `.gps` read of the selected Maws, a `.go xyz` built from the reply, a
    pick and a step back (a hop puts One on his spot; his model is scale 8)."""
    return [pick(MAWS, every=0.5, mx=16), lua("trtGX = nil return 'gps cleared'"), mark("gh" + tag), say(".gps", GPS),
            wait_for("chat", "X: ", 20, after="gh" + tag), w(1),
            lua("return trtgohop()", "FALLBACK, setup: .go xyz to his live spot, read from `.gps` (open world; no spawn for `.go creature`)"), w(3)] + \
        back_off(MAWS, steps, "a player's step back from Maws (a hop puts One on his spot)")


def maws_rejoin(tag):
    """Opus review F8 (Stormwrought SHEET 9.5 / 9.7): Rampage 25744 knocks One back; where his chase has no path the core counts Maws as evading
    after 3 s (`Creature::IsEvadeBecauseTargetNotReachable`): no UpdateAI, the out-of-combat regeneration, every spell-form GM hit dropped
    (`DealSpellDamage` on `IsInEvadeMode`). Before a push or a gated kill One is put back beside him (the hop clears One's own swing, a near
    teleport's CombatStop: `Player.cpp:2684-2688`), then One swings again, so a plain `.damage` finds his victim and starts no melee from range."""
    return maws_to_him(tag, 4) + [FACE, lua("return trtswing()", "One's swing again after the hop (AttackTarget())"), w(1)]


def maws_kill_out():
    return maws_rejoin("k") + boss_kill(MAWS, 15571, "d", "de", 5)


def card_maws():
    setup = maws_setup()

    # ---- Patrol (MW2)
    a = gm_on() + [pick(MAWS, every=0.5, mx=16), lua("trtGX = nil return 'gps cleared'"), mark("g1"), say(".gps", GPS),
                   wait_for("chat", "X: ", 20, after="g1"), w(1), lua("return trtgsnap()", "his first position, parsed from the `.gps` reply"),
                   lua("trtGX = nil return 'gps cleared'"), w(12), mark("g2"), say(".gps", GPS), wait_for("chat", "X: ", 20, after="g2"), w(1),
                   lua("return trtgcmp()", "the two positions, about 15 s apart: the distance between them"),
                   w(1, "F1: the read's line lands before the window's end mark"), mark("g3")]
    c = [E("X: ", "chat", after="g1", before="g3", mn=2, premise=True, quote="both `.gps` replies came; otherwise cannot judge"),
         E("mw patrol moved=yes", "lua", after="g1", before="g3", mn=1,
           quote="MW2: out of combat Maws patrols the 15-point ring (57 yd around the maelstrom): two `.gps` reads 15 s apart differ by more than 10 yd "
                 "(`az:186-206`, `az:212`, `az:227-239` / %s: before them he stands)" % D8Q),
         E("move 15571 ", after="g1", before="g3", mn=1,
           quote="MW2 (wire): and the wire shows him moving (a `move 15571` line, he is within 60 yd of One at the maelstrom) (`az:232-234` / %s)" % D8Q)]
    st_pa = Step("Patrol", "Maws walks his ring: two positions 15 s apart differ by more than 10 yd", a, c)

    # ---- Fight (MW15, MW5)
    a = gm_on() + maws_to_him("f") + [mark("p")] + GM_OFF + [pick_alive(MAWS), w(0.5), FACE, MELEE_ON,
                                                           lua("return trtswing()", "the swing: AttackTarget() (the melee hold alone starts none)")]
    a += pull_loops()
    a += [wait_for("wire", att(15571), 12, after="p"), mark("a"), stamp("trtA")]
    for t in (11, 22, 33, 44):
        a += [hold_until("trtA", t), ping()]
    a += [hold_until("trtA", 56), mark("fe")]
    c = [E(att(15571), after="p", before="fe", mn=1, premise=True, quote="Maws fights One (the pull); otherwise cannot judge"),
         T(att(15571), "melee by 15571 on player", 0, 10, "MW15: Maws hits his victim in melee in a..a+10 (`az:300`; the core default does it too)"),
         T(att(15571), "start 19812 by 15571", 23, 5, "MW5: Frenzy 19812 on himself 25 s into the fight, in a+23..a+28 (`az:277-283`, `az:328-329` / %s)" % D8Q),
         T(att(15571), "start 19812 by 15571", 48, 5, "MW5: and again 25 s later, in a+48..a+53 (`az:277-283` / %s)" % D8Q)]
    st_fi = Step("Fight", "Maws is pulled as a player and held 56 s: he fights One, Frenzy at 25 s and 50 s", a, c)

    # ---- Phase two (MW6-MW9)
    a = [ping()] + maws_rejoin("2") + [pick(MAWS, every=0.5, mx=16)] + hp_to(MAWS, 15571, 18, "h0", "h", plain=True) + [stamp("trtH"),
        lua("local m = UnitHealthMax('target') or 0 if m <= 0 then return 'mw p2 low=no pct=none' end "
            "local p = math.floor((UnitHealth('target') or 0) * 100 / m) return 'mw p2 low=' .. ((p < 20) and 'yes' or 'no') .. ' pct=' .. p",
            "the push took him below 20 %: health over health_max (round 1, SHEET 9.4: benilla's UnitHealth gives the raw health of an enemy, "
            "not a percent)")]
    a += [hold_until("trtH", 10), ping()] + at("trtH", 13, "h13") + [hold_until("trtH", 22), ping(), hold_until("trtH", 32), ping()]
    a += at("trtH", 42, "h42")
    c = [E("mw p2 low=yes", "lua", after="h0", before="h42", mn=1, premise=True, quote="the GM push took Maws below 20 % (phase two); otherwise cannot judge"),
         E("start 25744 by 15571", after="h", within=13, mn=1,
           quote="MW6: below 20 %% Rampage 25744 comes within 12 s of the entry (`az:253-263`, timer clamped; the AZ rows set it, K1: the window holds both / %s)" % D8Q),
         E("start 25744 by 15571", after="h", anchor="start 25744 by 15571", plus=11, within=2, mn=1,
           quote="MW7: phase two: Rampage again 11-13 s after the first (`az:256`, `az:272` / %s)" % D8Q),
         E("start 19812 by 15571", after="h", within=16, mn=1,
           quote="MW6: Frenzy 19812 within 15 s of the entry (`az:257`, timer clamped; K1 as above / %s)" % D8Q),
         E("start 19812 by 15571", after="h", anchor="start 19812 by 15571", plus=14, within=2, mn=1,
           quote="MW8: phase two: Frenzy again 14-16 s after the first (`az:257`, `az:280` / %s)" % D8Q),
         E("start 25743 by 15571", after="h13", within=4, mn=1,
           quote="MW9: Dark Water 25743 15 s after the entry, in h+13..h+17 (`az:285-294`, `az:330` / %s)" % D8Q),
         E("start 25743 by 15571", after="h", anchor="start 25743 by 15571", plus=14, within=2, mn=1,
           quote="MW9: and every 15 s: again 14-16 s later (`az:285-294` / %s)" % D8Q)]
    st_p2 = Step("Phase two", "One back beside him, then a GM push to 18 %: Rampage every 12 s, Frenzy every 15 s, Dark Water from 15 s on", a, c)

    # ---- Death (MW13)
    a = maws_kill_out()
    c = [E("hp- 15571 0/", after="d", before="de", mn=1, premise=True, quote="the gated GM kill landed (FALLBACK); otherwise cannot judge"),
         E("The beast returns from whence it came", "chat", after="d", before="de", mn=1, mx=1,
           quote="MW13: his death tells the server 'The beast returns from whence it came. The wrath of Neptulon has subsided.' once, in d..d+5 "
                 "(`az:312-315` SendWorldText 11160 / %s: TALK 11160 chat type 8, the world text, as S6.9 asked)" % D8Q)]
    st_de = Step("Death", "One back beside him, then Maws dies to a gated GM kill (FALLBACK): the world text", a, c)

    hd = ("Measures W2 (at Maws; W3 is recorded by the same reply), MW1, MW2, MW5-MW9, MW13, MW15, X1. Maws has no spawn on any world (the lab, S6.4): "
          "the card calls him with the Arcanite Buoy at the maelstrom, as a player does (a living Maws of an earlier run is killed first, FALLBACK). "
          "One is `.god` (the invincibility threshold keeps 1 hp, also under water at z -7.5: the SHEET's 'no .god' (section 4) would drown One at "
          "Maws' ring; MW15 is read from his melee line instead, 9.1). Expected reds: none on the C++ world. On the rows world before the AZ rows "
          "apply: the Setup's script clause (W2 / D8), Patrol (MW2), Fight (MW5), Phase two (MW6-MW9) and Death (MW13) (D8; MW15 equals); after "
          "them: none (K1, the phase-two clamp, sits inside the MW6 windows; K3, 500 ms ticks, inside every window; K2 / K4 are not read). The world "
          "text goes to every player of the server: on a shared world another session hears it. A One-alone run; a rerun finds any earlier Maws "
          "killed. Before the push and the kill One is put back beside him (F8: a Rampage knockback can leave One where he evades).")
    add("az-maws", "Maws", "Azshara: Maws from the Arcanite Buoy -- patrol, Frenzy, phase two, Dark Water, death text (MW1-MW9, MW13, MW15)",
        finish(setup, [st_pa, st_fi, st_p2, st_de]), 320, "both", [hd], trash_why=TRASH_WHY)


# Opus review F6: after the reset Maws is out of combat and the core refills a third of his health every 2 s (`Creature.cpp:1022-1060`,
# `RegenerateHealth`: max / 3, regeneration 3 on 15571), so a read seconds later sees 100 % on both worlds. The recorder catches the first
# moment the client sees him out of combat and keeps his health then: from 50 % (or 25 % on a crit of the pull) one tick gives at most 83 %,
# a full heal 100 %. It gives up after 56 ticks (14 s) without a record (the read then says ooc=no, a premise).
# Round 1 (SHEET 9.4): benilla's UnitHealth is the raw health (850000), so the record is a ratio; MW12 itself is read on the wire (the
# first regeneration tick after the combat stop), the record only says the moment and the percent.
RESET_SEEN = ("trtRN = (trtRN or 0) + 1 if UnitName('target') ~= 'Maws' then TargetByName('Maws', true) return false end "
              "if not UnitAffectingCombat('target') then local m = UnitHealthMax('target') or 0 "
              "trtRH = (m > 0) and math.floor(UnitHealth('target') * 100 / m) or -1 return true end "
              "if trtRN > 56 then return true end return false")


def card_maws_reset():
    setup = maws_setup()

    # ---- Fight: a pull of 50 %, then no damage at all
    a = gm_on() + maws_to_him("f") + [mark("p"), say(".gm visible on"), w(1),
        say(".gm off", "One is a player again right before the hit: a GM off earlier lets Maws pull One by sight first and starts his timers "
                       "before the hit (F5: the reset must land about 5 s after Frenzy, well before its natural end)"),
        pick(MAWS, every=0.25, mx=16), FACE, mark("a"), stamp("trtA"),
        say(GM_HIT % 850000, "FALLBACK: the pull is one GM hit of 50 % (spell form: no swing of One's; a crit leaves 25 %, still phase one): Maws "
                             "takes damage once, then none (MW11), and his health is low enough that one regeneration tick cannot refill it (MW12)"),
        wait_for("wire", att(15571), 12, after="p"), MELEE_ON, w(5), mark("fe")]
    c = [E(att(15571), after="p", before="fe", mn=1, premise=True, quote="Maws fights One (the hit pulled him); otherwise cannot judge")]
    st_fi = Step("Fight", "Maws is pulled by one GM hit of 50 % and One does nothing more: no damage, no swing; the melee hold keeps One beside him", a, c)

    # ---- Reset (MW11, MW12)
    a = [MELEE_ON] + at("trtA", 22, "r22") + at("trtA", 27, "r27")  # the hold is per step: kept on through the reset (F7)
    a += [lua("trtRN = nil trtRH = nil return 'mwr armed'", "the reset recorder: his health at the first moment he is out of combat"),
          until(RESET_SEEN, every=0.25, mx=64, mk="ro"), w(0.5),
          lua("return 'mwr reset ooc=' .. (trtRH and 'yes' or 'no') .. ' pct=' .. tostring(trtRH)",
              "his health (percent of health_max) at the reset: a record, MW12 is read on the wire"),
          w(1, "F1: the read's line lands before the window's end mark"), mark("roe"),
          FACE, mark("rsw"), lua("return trtswing()", "One attacks him again, as a player does: a new fight after the reset"), w(2),
          lua("return trtping()", "FALLBACK: a 1-point GM hit lands the first blow after the reset (round 1, SHEET 9.4: he runs his ring at once, "
              "MW3, One's swing does not reach him, and faction 7 does not pull on sight)")]
    a += at("trtA", 55, "r55")
    a += [MELEE_OFF, mark("rend")]
    c = [E("aura+ 15571 19812", after="r22", within=8, mn=1,
           quote="MW5 / MW11: Frenzy 19812 landed on him at 25 s, the aura the reset takes off (`az:277-283`; F11: no premise, a world with no "
                 "Frenzy is the rows defect itself, so the step reads red, not `nelze posoudit`) (%s)" % D8Q),
         E("attack stop by 15571", after="r27", within=10, mn=1,
           quote="MW11: 30 s without damage taken he resets: his combat stops in a+27..a+37 (`az:245-250`, `az:307-310`, `az:317-333`, "
                 "CombatStop(true); the AZ rows' COMBAT_STOP / %s)" % D8Q),
         E("aura- 15571 19812", after="r22", anchor="aura+ 15571 19812", plus=3, within=3.5, mn=1,
           quote="MW11: and the reset takes his auras off (RemoveAllAuras, `az:321`, in the tick of the combat stop; the AZ rows' REMOVE_AURA 0): "
                 "Frenzy off 3-6.5 s after it landed (the reset comes about 5 s after it: Frenzy at 25 s of combat, the reset 30 s after the "
                 "pull's hit), before its natural end at 8 s (F5; duration index 31, 8 s by the standard table, not read) (%s)" % D8Q),
         E("mwr reset ooc=yes", "lua", after="r27", before="roe", mn=1,
           quote="MW11: the client sees him out of combat in a+27..a+41 (the reset's moment, the recorder's poll; F11: no premise, a Maws that "
                 "never leaves combat is the rows defect itself) (%s)" % D8Q),
         E("hp+ 15571 ", after="r27", anchor="attack stop by 15571", plus=0, within=4, mn=1,
           quote="MW12: the core's regeneration ticks on him after the combat stop (a third of health_max every 2 s, F6): the read for the line below "
                 "(%s)" % D8Q),
         F("hp+ 15571 1700000/1700000", after="r27", anchor="attack stop by 15571", plus=0, within=1.9,
           quote="MW12: the reset keeps his health: no refill to full at the combat stop (no SetHealth, no evade home, `az:317-333`); from 50 %% "
                 "(25 %% on a crit) one regeneration tick reaches at most 83 %%, and a second tick comes 2 s after the first (round 1, SHEET 9.4: "
                 "'hp+ 15571 1416666/1700000 (+566666)' 1.6 s after the stop) (%s)" % D8Q),
         E(att(15571), after="rsw", within=8, mn=1,
           quote="MW11 / MW12: and he fights again when One attacks him after the reset (a normal mob, `az:303-304`): from One's swing, the "
                 "FALLBACK ping 2 s later included, his attack start within 8 s (round 1, SHEET 9.4: he runs his ring, MW3, faction 7 does not "
                 "pull on sight; round 2, SHEET 9.5: his attack start came 1.1 s before the first `hp-` line, so the window opens on the swing, "
                 "not on a hit) (%s)" % D8Q)]
    st_re = Step("Reset", "Nothing hits Maws for 30 s: he resets (combat stops, Frenzy off) and keeps his health", a, c)

    # ---- Out
    a = maws_kill_out()
    c = [E("hp- 15571 0/", after="d", before="de", mn=1, premise=True, quote="the gated GM kill landed (FALLBACK); his world text is not asserted here (az-maws MW13)")]
    st_out = Step("Out", "One back beside him, then Maws dies to a gated GM kill (FALLBACK): the lab is left clean", a, c)

    hd = ("Measures W2 (at Maws; W3 recorded), MW1, MW11, MW12, X1. Maws is called by the Arcanite Buoy as in az-maws. One pulls him with one GM "
          "hit of 50 % (spell form, FALLBACK) and then does nothing but hold melee range (no swing, no damage); he fights One (god) and 30 s after "
          "the hit he resets. Expected reds: none on the C++ world. On the rows world before the AZ rows apply: the Setup's script clause (W2 / D8) "
          "and Reset (MW11, MW12) (D8); after them: none (K2, the tap, is not read; K3 sits inside the windows). The Frenzy clause is anchored on "
          "the combat stop (F5); MW12 is read at the moment he leaves combat, before the core's regeneration (F6). No hop inside the Fight and "
          "Reset steps: a near teleport stops One's combat and would put an `attack stop` on the wire.")
    add("az-maws-reset", "Maws", "Azshara: Maws' anti-kite reset keeps his health (MW11, MW12)",
        finish(setup, [st_fi, st_re, st_out]), 170, "both", [hd], trash_why=TRASH_WHY)



# ================================================================ build
card_spitelash()
card_loramus()
card_maws()
card_maws_reset()


# ================================================================ retire, index, main
RETIRED = [("_trash", "z7"), ("_trash", "z7c")]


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
