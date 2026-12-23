import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Stormwrought-Ruins"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Stormwrought Ruins"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Stormwrought-Ruins/sr_cards.py"

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz -8821.2 2900.4 135.5 0"  # map 0 (Swamp of Sorrows), the front exit's landing (SHEET 1.3)
UNBIND = ".instance unbind 818"
ENTRANCE = ".go xyz -5632.7 -4393.3 250.0 818"  # areatrigger 5347's landing (FALLBACK of the walk in; SHEET 1.3)
OUTSIDE_BACK = ".go xyz -9283.1 2994.6 147.0 0"  # map 0, the back exit's landing (SHEET 1.3)
ATT_ANY = "attack start by %d on "  # a boss may already fight someone else when One pulls: any victim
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
      any_=None, before=None, without=None, premise=False, literal=False, when=None, when_log=None, per_caster=False):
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


WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-stormwrought-ruins loaded: i1, i2, w2) and on a rows world (the "
              "module not loaded, stormwrought_ruins_as_rows.sql applied: i3, w1). The world picks the mode; the card neither cleans nor "
              "switches it. The Setup records the world: W1 (`.debug instancedata 0 1`, then `.debug instancedata 0` reads 0 on a C++ world, "
              "1 on a rows world: the map has an instance script) and W2 (`.npc aiinfo` at the card's own unit says the module's class, e.g. "
              "boss_dagar_the_gluttonAI, where the module runs, CreatureEventAI where it does not). W3 (the same reply's AIName: EventAI) "
              "reads EventAI on all five worlds (the lab, 2026-11-02: the as_rows package is on every world), so it records the reply and tells "
              "neither the mode nor the world.")


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Stormwrought-Ruins/sr_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Stormwrought-Ruins/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", "The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run "
                                 "is a rows defect (SHEET.md 8.2), a red C++ run is a module defect (the SR2 list). A premise that fails is "
                                 "`nelze posoudit`, not red."):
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
    L.append('family = "sr"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Stormwrought Ruins"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-stormwrought-ruins/",')
    L.append("]")
    L.append('dungeon = "Stormwrought Ruins"')
    L.append("depends = [")
    for d in ["core:modules/mod-stormwrought-ruins/", "rows:StormwroughtRuins", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(["One"] + list(c.companion)))
    L.append("group = %s" % ("true" if c.companion else "false"))
    L.append("")
    L.append("[needs]")
    L.append("map = 818")
    L.append("instanced = true")
    L.append('module = "mod-stormwrought-ruins"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = %s" % ("true" if "Two" in c.companion else "false"))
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


def new_instance(tag, hop_cmd=None, hop_why="", outside=OUTSIDE):
    """Out of the crypt, unbound from outside, then (if hop_cmd) a new instance by the hop. Marks out<tag>, in<tag>.
    Returns (actions, checks)."""
    acts = [say(outside, "FALLBACK, setup: out of the instance"), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk="out" + tag),
            say(UNBIND, "from outside: the next entry is a new instance"),
            wait_for("chat", "instances unbound: ", 10),
            mark("in" + tag)]
    checks = [E("instances unbound: ", "chat", after="out" + tag, within=12, mn=1, premise=True,
                quote="the unbind answered from outside the instance: the entry is a new instance; otherwise the card cannot judge")]
    if hop_cmd:
        acts += [say(hop_cmd, "FALLBACK, setup: %s" % hop_why), w(8)]
    return acts, checks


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




# ================================================================ Stormwrought Ruins: units and the card's Lua
# health_max: the lab’s section 6 point 1 (the same on all five worlds); a kill is `.damage <HP * 2, rounded up to 100> 1 585`, said every
# second until the corpse is seen (the armour and resist of the spell form take part of it); a unit with no table entry takes 50000
HP = {62547: 16832, 62548: 16521, 62549: 16302, 62550: 21438, 62551: 17479, 62552: 16432, 62652: 17809, 62661: 18571, 62664: 19703,
      62665: 18382, 62671: 11981, 62673: 17514, 62674: 3199, 62675: 658, 62742: 3732}


def dmg_for(entry):
    if entry not in HP:
        return 50000
    return int(math.ceil(HP[entry] * 2.0 / 100.0)) * 100


DAGAR, ORONOK, BALOR, TIDEBANE, STORMSONG = "Dagar the Glutton", "Oronok Torn-Heart", "Duke Balor the IV", "Deathlord Tidebane", "Chieftain Stormsong"
THEODORUS, HALTHAS, ELDERMAW = "Librarian Theodorus", "Subjugator Halthas Shadecrest", "Eldermaw the Primordial"
MYCELLAKOS, DRAZARE, IGHALFOR, MERGOTHID = "Mycellakos", "Lady Drazare", "Ighal'for", "Mergothid"
CROCOLISK, GROWTH, ELEMENTAL = "Eldermaw Crocolisk", "Growth of Mycellekos", "Enraged Sea Elemental"
G_DAGAR, G_ORONOK, G_BALOR, G_TIDEBANE, G_STORMSONG = 2589867, 2589955, 2589868, 2589870, 2589869
G_THEODORUS, G_HALTHAS, G_ELDERMAW, G_MYCELLAKOS, G_DRAZARE, G_IGHALFOR = 2589993, 2590842, 2590843, 2590841, 2590844, 2590846
LEVER_GUIDS = [5025429, 5025430, 5025431, 5025432]
DOOR = 5025428
# the secret door (-5561.22 -3933.33 255.59, orientation 1.5876: the model faces +y), Remains of the Innocent stands 64 yd north of it, Ighal'for
# 76 yd south-east: the passage runs north to south. Eight yards either side of it, FALLBACK points (the first run's `.gps` corrects them).
DOOR_NEAR = ".go xyz -5561.2 -3925.3 256.0 818"
DOOR_PAST = (-5561.2, -3941.3)
DOOR_PAST_GO = ".go xyz -5561.2 -3941.3 256.0 818"
# IG1 (C++ round 1, SHEET 9.6): the core calls MoveInLineOfSight only for a player within MaxCreaturesAttackRadius x Rate.Creature.Aggro
# of the creature (35 yd on conf.dist; Unit.cpp RelocationNotifyEvent), so neither the C++'s 80 yd nor the rows' OOC_LOS 80 yd sees One 72 yd
# away at the door. The temple walk ends 25 yd west of Ighal'for: inside the 35 yd, outside his aggro (level 38 against 60: the least radius).
TEMPLE_POINT = (-5519.0, -3968.6)
# Round 2 (SHEET 9.7): the straight walk from DOOR_PAST to TEMPLE_POINT stopped on both worlds after 24.8 of 50.3 yd at -5538.5 -3951.3
# (trt.log, i1-20261102-144309 and i3-20261102-145536), 47.7 yd from him: a wall stands between the door room and the temple, its only opening
# at y -3972..-3965 (map 818's navmesh, tile 8184239: x -5541..-5532 is walkable only there), and a block lies across the door room at
# y -3945..-3949 from x -5563 to -5552. The walk goes in three straight legs, each on the navmesh at every 0.25 yd: east along the
# door room's north part, south past the block's east end, east through the opening along his spawn's y.
TEMPLE_LEGS = [(-5548.0, -3943.0), (-5546.0, -3968.6), TEMPLE_POINT]
FALL_HOP = "FALLBACK, setup: %s (the dungeon is walked in by its entrance, nothing is passed); .go creature follows the live spot of a pathing unit"
TRASH_WHY = ("the card plays at one spot (a boss's spawn, reached by a hop); what stands within a few yards of it is not cleared (the party is god), "
             "and no window reads an entry but the card's own")
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.quest add` takes the server's selection)")
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"

# the card's Lua: the monster-say record (trtheard reads a line that can come just before a window), One's auto-attack state (review F2:
# trtSwing by PLAYER_ENTER/LEAVE_COMBAT, trtswing() starts it by the Attack spell, zf_cards.py's shape), the quest log read, Two's party unit,
# and Stormsong's threat hook (SS5): on the system line after "Threat list for" it reads the number of the first entry line (the core prints
# `<threat> - <guid>`) and keeps `pos` or `zero`
LUA_SR = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "else trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end trtLog = '' return 'watch' end "
    "function trtswing() if not trtSwing then if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtq(t) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then "
    "local s = '' for j = 1, GetNumQuestLeaderBoards(i) do local x = GetQuestLogLeaderBoard(j, i) s = s .. tostring(x) .. ' ; ' end "
    "return 'quest ' .. t .. ' ; ' .. s end end return 'quest absent' end "
    "function trtqe(t, k) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then "
    "return 'quest ' .. t .. ' obj' .. k .. ' ' .. tostring(GetQuestLogLeaderBoard(k, i)) end end return 'quest absent' end "
    "function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
    "function trtarm() if not trtT then trtT = CreateFrame('Frame') trtT:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtT:SetScript('OnEvent', function() local m = tostring(arg1) "
    "if string.find(m, 'Threat list for', 1, true) then trtTL = 1 trtThr = 'none' "
    "elseif trtTL == 1 then local _, _, n = string.find(m, '^([%d%.eE%+%-]+) %- ') "
    "if n then trtThr = ((tonumber(n) or 0) > 0) and 'pos' or 'zero' trtTL = 2 end end end) end trtThr = 'none' trtTL = 0 return 'armed' end "
    "return 'helpers'")


def heard(text, mk="hr"):
    """A line that can come just before its window opens is read again from the monster-say record (SHEET 5.1). The read ends in its own
    end mark `<mk>e`, so its window closes inside the step."""
    return [mark(mk), lua("return 'heard=' .. (trtheard('%s') and 1 or 0)" % text.replace("'", "\\'")), w(1), mark(mk + "e")]


def heard_check(text, mk="hr"):
    return E("heard=1", "lua", after=mk, before=mk + "e", mn=1,
             quote="and the line is in the monster-say record too (%s): a line racing the mark is still heard" % text)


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


def kill_named(name, entry=None, hold=1):
    """A GM kill of a living `name` only: the pick tries the name, then tabs at most 8 times, and gives up with no hit when none
    lives; the hit's `until` asks first and says only while the target is a living `name` (never the next mob by tab)."""
    n = esc(name)
    live = "UnitName('target') == '%s' and not UnitIsDead('target')" % n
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


def rejoin(guid, name):
    """C++ round 1 (sr-eldermaw, i2-20261102-133807, SHEET 9.5): a knockback (Tail Slap 44041's effect 2) can land One where the boss's
    chase has no path. After 3 s the core counts the boss as evading (`Creature::IsEvadeBecauseTargetNotReachable`, `IsInEvadeMode`):
    every spell-form GM hit is dropped (`DealSpellDamage` returns), he regenerates as out of combat, and after 24 s he evades home. Before
    a gated GM kill One is put back where the boss stands: a hop to his live spot and a player's step back, as in the Setup."""
    return [say(".go creature %d" % guid, "FALLBACK, setup for the GM kill: back beside %s, on ground his chase reaches (a knockback can "
                "leave One where it has no path: the core then drops every hit; SHEET 9.5)" % name), w(3)] + back_off(name)


def hp_to(name, entry, target, mk0, mk1, every=1):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's read of
    the unit's percent against the table's health_max. It is said once: a guard keeps a second hit off for 8 s (a stalled reply would say
    it twice and kill) unless the health has moved (then 3 s), and the size of the next hit is corrected by what the last one did (armour
    and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the unit under target + 5 %."""
    n = esc(name)
    code = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
            "local p = UnitHealth('target') * 100 / UnitHealthMax('target') "
            "if p < %d then trtPT = nil return true end "
            "if trtPT then local d = GetTime() - trtPT local moved = trtPP and trtPP - p > 0.3 "
            "if d < 3 or (d < 8 and not moved) then return false end "
            "if moved then trtEF = (trtPP - p) / trtPW end end "
            "local h = (p - %d) / (trtEF or 1) trtPT = GetTime() trtPP = p trtPW = h "
            "SendChatMessage('.damage ' .. math.floor(h * %d / 100) .. ' 1 %d', 'SAY') return false"
            % (n, n, target + 5, target, HP[entry], GM_HIT_SPELL))
    return [lua("trtPT = nil trtPP = nil trtEF = nil return 'push'"), mark(mk0),
            until(code, every=every, mx=30, mk=mk1,
                  c="FALLBACK: the HP step is one sized GM hit (spell form) to %d %%, said once (a guard), read again every second" % target)]


def pull_loops():
    """The walk-in pull first (a silent grace loop, 0.5 s ticks, up to 10 s), then the GM-hit fallback (1 s ticks, up to 4; the
    `until` checks before it says)."""
    return [until(IN_COMBAT, every=0.5, mx=20),
            until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB)]


def engage_here(name, waited, mk="p", ma="a"):
    """The pull as a player (SHEET 5.1) where One stands: the mark `p` comes before `.gm off` (the aggro is at once there), the pick,
    the hold; a silent grace loop waits up to 10 s for the walk-in pull, only then does the fallback say a GM hit (spell form, 1
    point) while the unit is still out of combat. Then the pull is waited for: `attack start by <waited> on <anyone>`, the mark `a`.
    The melee hold ends at once (`melee = false`; review F1: no StopAttack, a nil global in benilla): no swing of One's lands in a window being read."""
    return [mark(mk)] + list(GM_OFF) + [pick_alive(name), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(waited), 10, after=mk), mark(ma), MELEE_OFF]


def fresh_view(back_why):
    """Opus review 9.3 F4: a fresh view of the altar. Visibility.Distance.Instances is 250 yd (conf.dist): Drazare's spot (148 yd, the imps
    about 163 yd) stays in sight and nothing is created again, so the hop goes to Dagar's spawn (about 505 yd). The mark `v` comes before the
    hop back: the create lines (`seen ...`) arrive right after it."""
    return [say(".go creature %d" % G_DAGAR, "FALLBACK, setup: out of sight of the altar (Dagar's spawn, about 505 yd: past the 250 yd instance view)"), w(5),
            mark("v"), say(".go creature %d" % G_IGHALFOR, "FALLBACK, setup: and %s" % back_why), w(5)]


def fresh_view_check():
    return E("seen 62671", after="v", before="ve", mn=1, premise=True,
             quote="the view was made again: Ighal'for is created on the hop back (else a silent window proves nothing); otherwise cannot judge")


def at(var, secs, mk, every=0.5):
    """The card's clock: hold until `secs` seconds after the stamp `var`, then set the mark (a wait_for cannot place a window)."""
    return [hold_until(var, secs, every), mark(mk)]


def lab_proof(name, tag=""):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (a world stall can run the chat command before the
    selection reached the server), then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), clear_target(), w(0.5)]


def w2_checks(cls, nm, tag="", w3=True):
    """W2 (the class) is the premise that names the mode; W3 (`AIName: EventAI`) is recorded only: the lab found the as_rows on all five worlds
    (2026-11-02), so it reads EventAI everywhere. Both windows close on the end mark `aie`."""
    out = [E(cls, "chat", any_=["CreatureEventAI"], after="ai" + tag, before="aie" + tag, mn=1, premise=True,
             quote="W2: %s answers `.npc aiinfo` with the module's %s (a C++ world) or CreatureEventAI (a rows world); neither, and the world "
                   "cannot be judged" % (nm, cls)),
           E("AIName: ", "chat", after="ai" + tag, before="aie" + tag, mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came")]
    if w3:
        out.append(E("AIName: EventAI", "chat", after="ai" + tag, before="aie" + tag, mn=1,
                     quote="W3: %s carries ai_name EventAI on every world (the lab’s section 6 point 1: the as_rows package is on all five), so the "
                           "reply is recorded and tells neither the mode nor the world; W1 and W2 do" % nm))
    return out


def w1_read():
    """W1: the instance store answers a write. `.debug instancedata 0 1` writes slot 0, `.debug instancedata 0` reads it: 0 on a C++ world
    (the module's script keeps no slot 0), 1 on a rows world (the generic store)."""
    acts = [mark("w1"), say(".debug instancedata 0 1", "FALLBACK, a GM write: W1, the instance store answers a write to slot 0"), w(2),
            mark("w1r"), say(".debug instancedata 0", "FALLBACK, a GM read: W1, slot 0 reads 0 (the C++ script) or 1 (the generic store)"),
            wait_for("chat", "Instance data 0 = ", 20, after="w1r"), w(0.5), mark("w1e")]
    chk = [E("Instance data 0 = 0", "chat", any_=["Instance data 0 = 1"], after="w1r", before="w1e", mn=1, premise=True,
             quote="W1: the map answers `.debug instancedata 0` with 0 (a C++ world) or 1 (a rows world); either is the world's mode, neither "
                   "and the card cannot judge")]
    return acts, chk


def enter_ruins(back=False):
    """The way in as a player (SHEET 1.3): a walk into the entrance trigger (5347 in Swamp of Sorrows, or 5605 at the back); the landing
    hop is the FALLBACK. Then a `.gps` read."""
    if back:
        walk = walk_to(-9278.4, 2995.4, "the back entrance trigger 5605 (r3) at -9278.35 2995.44")
        fb = ".go xyz -6391.7 -3836.8 218.6 818"
        why = "5605's landing"
        row = "X3: the back entrance 5605"
    else:
        walk = walk_to(-8823.1, 2903.2, "the front entrance trigger 5347 (r3) at -8823.10 2903.17")
        fb = ENTRANCE
        why = "5347's landing"
        row = "X1: the front entrance 5347"
    acts = [mark("en"), walk,
            until("return IsInInstance() and true or false", every=1, mx=10),
            until("return IsInInstance() and true or false", every=1, mx=2, sayc=fb,
                  c="FALLBACK, setup: the walk-in has not teleported him (%s)" % why),
            until("return IsInInstance() and true or false", every=1, mx=15), w(4),
            mark("gp0"), say(".gps", "FALLBACK, a GM read: the map the entrance put One on"), wait_for("chat", "Map: ", 20, after="gp0")]
    chk = [E("Map: 818 (", "chat", after="gp0", within=22, mn=1, premise=True,
             quote="%s takes a level 60 player into map 818; otherwise the card cannot judge" % row)]
    return acts, chk


def sr_setup(text, unit, cls, back=False, pre_out=(), post_unbind=(), seen=(), before_hop=(), before_hop_checks=(), mid=(), post=(),
             checks=(), control=True, quest=False, arm=()):
    """Setup. GM and god on, the Lua helpers, `pre_out`, out (by the front exit's landing, or the back exit's), unbound from outside (a new
    instance), `post_unbind`, the walk in through the entrance trigger and its `.gps` read, W1, `before_hop` (levers and the like), the hop to the
    card's unit `unit` = (guid, entry, name), W2 (and W3) at the unit, the `seen` premises, `mid`, the step back from the unit, `post`.
    Ends with the mark `su` and GM on."""
    guid, entry, name = unit
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1),
            lua(LUA_SR, "the card's Lua helpers: the monster-say record, the quest log read, Two's party unit, Stormsong's threat hook"),
            lua("return trtwatch()", "the monster-say record is armed before anything can speak")]
    acts += list(pre_out)
    a, chk = new_instance("", outside=OUTSIDE_BACK if back else OUTSIDE)
    acts += a
    # the record starts again in the new instance, so a line the old instance said cannot pass a heard read of this run
    acts.append(lua("return trtwatch()", "the monster-say record starts again for the new instance"))
    acts += list(post_unbind)
    a, c2 = enter_ruins(back)
    acts += a
    chk += c2
    chk.append(E("seen 62", after="en", before="su", mn=1, premise=True,
                 quote="X1: a new instance: the wire's first look at a map-818 unit (62532-62742) after the entrance; otherwise cannot judge"))
    a, c3 = w1_read()
    acts += a
    chk += c3
    acts += list(arm)
    acts += list(before_hop)
    chk += list(before_hop_checks)
    acts += hop(guid, "%s's spawn (W2 is read at him)" % name)
    acts += lab_proof(name)
    chk += w2_checks(cls, name)
    chk.append(E("seen %d hp" % entry, after="in", before="su", mn=1, premise=True,
                 quote="a new instance: the wire's first look at %s at his spawn; otherwise cannot judge" % name))
    for e2, n2 in seen:
        chk.append(E("seen %d hp" % e2, after="in", before="su", mn=1, premise=True,
                     quote="a new instance: the wire's first look at %s beside him; otherwise cannot judge" % n2))
    acts += list(mid)
    acts += back_off(name)
    acts += list(post)
    acts += [mark("su")]
    chk += list(checks)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=control)


def hdr(measures, extra=""):
    return [measures + extra]


CARDS_NOTE = ("One holds no swing after the pull (the bosses are level 34-40 against his 60) and stands in melee: the windows are read on a living "
              "boss, and each boss ends by a gated GM kill. One alone, god (sr-halthas adds the bot Two); the spells are read on the wire "
              "(`start X by Y`, sent for a non-triggered cast whether it lands or not), not what they do to One.")


# ---------------------------------------------------------------- the generic boss card
def prem_att(entry, name, until_mark="pe"):
    return E(att(entry), after="p", before=until_mark, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % name)


def heard_pair(text, row, name, src, mk="hr1"):
    """The aggro line once in p..a+5 and its monster-say read."""
    return [E(text, "chat", after="p", before="a5", mn=1, mx=1, quote="%s: %s says his aggro line once (%s)" % (row, name, src)),
            heard_check(text, mk)]


def std_fight(unit, hold, aggro, timed, desc, row="", marks=(("a5", 5), ("a6", 6))):
    """Fight: the pull as a player, the melee stopped, marks at a+5 and a+6, held to a+hold. `aggro` = (text, row, source) or None."""
    guid, entry, name = unit
    a = engage_here(name, entry) + timeline(*(list(marks) + [("pe", hold)]))
    c = [prem_att(entry, name)]
    if aggro:
        a += heard(aggro[0], "hr1")
        c += heard_pair(aggro[0], aggro[1], name, aggro[2])
    c += list(timed)
    return Step("Fight", desc, a, c)


def std_death(unit, text, row, src):
    guid, entry, name = unit
    a = boss_kill(name, entry) + heard(text, "hr2")
    c = [E(text, "chat", after="d", before="de", mn=1, mx=1, quote="%s: %s says his death line once (%s)" % (row, name, src)),
         heard_check(text, "hr2")]
    return Step("Death", "%s dies to a gated GM kill (FALLBACK): his death line" % name, a, c)


def boss_card(cid, group, title, setup, steps, est, timeout, measures, extra=""):
    add(cid, group, title, finish(setup, steps), est, "both", hdr(measures + " " + CARDS_NOTE, extra), timeout=timeout, trash_why=TRASH_WHY)


def std_setup(unit, cls, back=False, **kw):
    name = unit[2]
    return sr_setup("a new Stormwrought Ruins instance by the %s entrance; the world proof (W1, W2, W3) at %s's spawn" %
                    ("back" if back else "front", name), unit, cls, back=back, **kw)


def out_step(front=True):
    if front:
        a = [say(".go xyz -5634.9 -4393.3 250.0 818", "FALLBACK, setup: 6 yd short of the exit trigger 5348 (the entrance's landing is beside it)"), w(3),
             mark("xo"), walk_to(-5628.9, -4393.2, "the front exit trigger 5348 (r3) at -5628.88 -4393.19"),
             until("return not IsInInstance()", every=1, mx=15), w(3)] + gps_probe("gpo") + [mark("oute")]
        c = [E("Map: 0 (", "chat", after="gpo", before="oute", mn=1,
               quote="X2: the front exit 5348 takes One out to Swamp of Sorrows, map 0 (`Map: 0 (` is the reply's first line)")]
        return Step("Out", "One walks into the front exit trigger: Swamp of Sorrows", a, c)
    a = [say(".go xyz -6391.6 -3835.5 218.6 818", "FALLBACK, setup: 6 yd short of the back exit trigger 5606"), w(3),
         mark("xo"), walk_to(-6391.6, -3841.5, "the back exit trigger 5606 (r3) at -6391.57 -3841.45"),
         until("return not IsInInstance()", every=1, mx=15), w(3)] + gps_probe("gpo") + [mark("oute")]
    c = [E("Map: 0 (", "chat", after="gpo", before="oute", mn=1,
           quote="X4: the back exit 5606 takes One out to map 0 (`Map: 0 (` is the reply's first line)")]
    return Step("Out", "One walks into the back exit trigger: Swamp of Sorrows", a, c)


def near_read(label, name, yd=3):
    n = esc(name)
    return lua("if UnitName('target') ~= '%s' then return '%s target=none' end return '%s near=' .. "
               "(CheckInteractDistance('target', %d) and 'yes' or 'no')" % (n, label, label, yd),
               "CheckInteractDistance 3 = 10 yd")


def info_read(guid, mk):
    """`.gobject info <guid>` between the marks mk and mk+'e': the reply is a chat line inside the window (a forbid there is read)."""
    return [mark(mk), say(".gobject info %d" % guid, "FALLBACK, a GM read: the object's state"),
            wait_for("chat", "GO State: ", 20, after=mk), w(0.5), mark(mk + "e")]


def no_reds(d=""):
    """The header names the expected reds of the D rows per mode (SHEET section 5); a card no D row lands on says so."""
    return " Expected reds: none on either world%s." % ((" (%s)" % d) if d else "")


CARD_ORDER_NOTE = " A kill can write a loot console red into FERR (B348 / B349); the lab found the loot lists empty on all five worlds (2026-11-02), so none is expected."


# ================================================================ sr-dagar
def card_dagar():
    u = (G_DAGAR, 62547, DAGAR)
    setup = std_setup(u, "boss_dagar_the_gluttonAI")
    timed = [T(att(62547), "start 3393 by 62547", 5, 5, "DG2: Consume Flesh 3393 starts in a+5..a+10, once (`dag:17-19`, `dag:39-40` / `rows:85`, `rows:148`; 6-8 s)", mx=1),
             T(att(62547), "start 3393 by 62547", 17, 9, "DG2: and again in a+17..a+26 (12-16 s later, re-timed on CAST_OK)")]
    steps = [std_fight(u, 28, ("More meat to devour!", "DG1", "`dag:22-24` / `rows:83`, `rows:146`"), timed,
                       "Dagar is pulled as a player at his spawn and held 28 s: his aggro line, Consume Flesh twice"),
             std_death(u, "The hunger... never ends", "DG3", "`dag:27-29` / `rows:84`, `rows:147`"),
             out_step(True)]
    boss_card("sr-dagar", "Dagar", "Stormwrought Ruins: Dagar the Glutton", setup, steps, 130, 260,
              "Measures W1, W2, W3, DG1, DG2, DG3, X1, X2.", no_reds() + CARD_ORDER_NOTE)


# ================================================================ sr-oronok
def card_oronok():
    u = (G_ORONOK, 62548, ORONOK)
    setup = std_setup(u, "boss_oronok_torn_heartAI")
    timed = [E("start 11433 by 62548", after="p", before="a5", mn=1, mx=1,
               quote="OR2: Death and Decay 11433 starts in p..a+5, once (`oro:19-23`, `oro:51-52` / `rows:89`, `rows:152`; 1 s)"),
             T(att(62548), "start 11433 by 62548", 22, 22, "OR2: and again in a+22..a+44 (22-30 s later)"),
             T(att(62548), "start 10101 by 62548", 7, 17, "OR3: Knock Away 10101 starts in a+7..a+24 (`oro:43-44` / `rows:88`, `rows:151`; the channel can hold it)"),
             T(att(62548), "start 11660 by 62548", 4, 16, "OR4: Shadow Bolt 11660 starts in a+4..a+20 (`oro:61-62` / `rows:90`, `rows:153`)")]
    steps = [std_fight(u, 46, ("Let me tear your heart asunder!", "OR1", "`oro:26-28` / `rows:86`, `rows:149`"), timed,
                       "Oronok is pulled as a player at his spawn and held 46 s: his aggro line, Death and Decay, Knock Away, Shadow Bolt"),
             std_death(u, "Your legacy", "OR5", "`oro:31-33` / `rows:87`, `rows:150`: \"Gul'dan...! Your legacy...\"")]
    boss_card("sr-oronok", "Oronok", "Stormwrought Ruins: Oronok Torn-Heart", setup, steps, 130, 260,
              "Measures W1, W2, W3, OR1-OR5, X1.", no_reds() + CARD_ORDER_NOTE)


# ================================================================ sr-balor
def card_balor():
    u = (G_BALOR, 62549, BALOR)
    setup = std_setup(u, "boss_duke_balor_ivAI")
    timed = [T(att(62549), "start 47386 by 62549", 4, 5, "BA2: Mind Flay 47386 starts in a+4..a+9, once (`bal:20-25`, `bal:45-46` / `rows:93`, `rows:156`; 5 s)", mx=1),
             T(att(62549), "start 22574 by 62549", 6, 10, "BA3: Dark Strike 22574 starts in a+6..a+16 (`bal:69-70` / `rows:96`, `rows:159`)"),
             T(att(62549), "start 7713 by 62549", 9, 11, "BA4: Wailing Dead 7713 starts in a+9..a+20 (`bal:61-62` / `rows:95`, `rows:158`)"),
             T(att(62549), "start 13704 by 62549", 14, 13, "BA5: Psychic Scream 13704 starts in a+14..a+27 (`bal:53-54` / `rows:94`, `rows:157`)")]
    steps = [std_fight(u, 29, ("Yet again do the forces of darkness", "BA1", "`bal:28-30` / `rows:91`, `rows:154`"), timed,
                       "Balor is pulled as a player at his spawn and held 29 s: his aggro line, Mind Flay, Dark Strike, Wailing Dead, Psychic Scream"),
             std_death(u, "Old friends", "BA6", "`bal:33-35` / `rows:92`, `rows:155`: \"Olivert... Philmore... Old friends...\"")]
    boss_card("sr-balor", "Balor", "Stormwrought Ruins: Duke Balor the IV", setup, steps, 110, 240,
              "Measures W1, W2, W3, BA1-BA6, X1.",
              no_reds() + " Psychic Scream and Mind Flay move or hold One; no distance is read in their windows, and the card does not walk him back (trt's `walk_to` takes a point, "
              "not a unit): the boss walks to him." + CARD_ORDER_NOTE)


# ================================================================ sr-tidebane
def card_tidebane():
    u = (G_TIDEBANE, 62550, TIDEBANE)
    setup = std_setup(u, "boss_deathlord_tidebaneAI", back=True)
    timed = [T(att(62550), "start 18270 by 62550", 3, 9, "TB2: Dark Plague 18270 starts in a+3..a+12 (`tid:61-62` / `rows:100`, `rows:163`)"),
             T(att(62550), "start 11990 by 62550", 8, 12, "TB3: Rain of Fire 11990 starts in a+8..a+20 (`tid:50-51` / `rows:99`, `rows:162`)"),
             T(att(62550), "start 17631 by 62550", 15, 17, "TB4: Wail of Souls 17631 starts in a+15..a+32 (`tid:70-73` / `rows:101`, `rows:164-165`)"),
             T(att(62550), "Darkness shall come", 15, 17, "TB4: and says \"Darkness shall come, and consume you all!\" once after a cast that took (data_flags 12)", mx=1, log="chat")]
    steps = [std_fight(u, 34, ("Accept the cold embrace of death", "TB1", "`tid:26-28` / `rows:97`, `rows:160`"), timed,
                       "Tidebane is pulled as a player at his spawn and held 34 s: his aggro line, Dark Plague, Rain of Fire, Wail of Souls with its line"),
             std_death(u, "they beckon me", "TB5", "`tid:31-33` / `rows:98`, `rows:161`: \"The waves... they beckon me...\""),
             out_step(False)]
    boss_card("sr-tidebane", "Tidebane", "Stormwrought Ruins: Deathlord Tidebane (back entrance)", setup, steps, 140, 280,
              "Measures W1, W2, W3, TB1-TB5, X3, X4.",
              no_reds() + " The back entrance lands 5 yd from the back exit and 9 yd from the locked Castle Gate 5026069: if the gate shuts the landing off from Tidebane, "
              "the card still reaches him by the hop (the gate is opened by no card)." + CARD_ORDER_NOTE)


# ================================================================ sr-stormsong
def card_stormsong():
    u = (G_STORMSONG, 62551, STORMSONG)
    setup = std_setup(u, "boss_chieftain_stormsongAI", arm=[lua("return trtarm()", "the threat hook: the system line after `Threat list for` is read into thr=pos|zero")])
    timed = [T(att(62551), "start 20299 by 62551", 4, 8, "SS2: Forked Lightning 20299 starts in a+4..a+12 (`sto:51-52` / `rows:104`, `rows:168`)"),
             T(att(62551), "start 52422 by 62551", 11, 11, "SS3: Lightning Strike 52422 starts in a+11..a+22 (`sto:70-71` / `rows:106`, `rows:170`)"),
             T(att(62551), "start 16497 by 62551", 24, 10, "SS4: Stun Bomb 16497 starts in a+24..a+34, once (`sto:61-62` / `rows:105`, `rows:169`; 25-30 s)", mx=1)]
    fight = std_fight(u, 36, ("The dark sea will swallow your souls!", "SS1", "`sto:28-30` / `rows:102`, `rows:166`"), timed,
                      "Stormsong is pulled as a player at his spawn and held 36 s: his aggro line, Forked Lightning, Lightning Strike, Stun Bomb")
    # Wipe: One hits him for 4 s as a player (a threat above 0 on his list), the list is read, one GM hit takes him to 45 %, the list is read again
    # Opus review 9.3 F2: `melee = true` starts no swing in benilla (HQ round 1). Hateforge round 2 (its SHEET 9.6): the Attack spell 6603
    # starts none either (EffectUnused), and a plain `.damage 1` starts melee only while One has no victim yet; trtswing() now asks
    # AttackTarget() (benilla 740c38c87, CMSG_ATTACKSWING). The swing is held 4 s, `melee = false` ends it (trtSwing proves it ended)
    a = [mark("sw0"), pick_alive(STORMSONG), FACE, MELEE_ON,
         until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end trtswing() return true" % (esc(STORMSONG), esc(STORMSONG)),
               every=0.5, mx=4),
         w(1),
         until("trtswing() return trtSwing == true", every=1, mx=6), lua("return 'sw on=' .. tostring(trtSwing)"), w(4), MELEE_OFF, w(1),
         lua("return 'sw off=' .. tostring(trtSwing)"), mark("sw1"), mark("t0"),
         say(".list threat", "FALLBACK, a GM read: the threat list of the selected boss"), wait_for("chat", "Threat list for", 15, after="t0"), w(1),
         lua("return 'thr=' .. tostring(trtThr)", "the hook's reading of the first entry's number"), mark("t0e")]
    a += hp_to(STORMSONG, 62551, 45, "h0", "h") + [w(3), mark("t1"),
         say(".list threat", "FALLBACK, a GM read: the threat list again, 3 s after the push"), wait_for("chat", "Threat list for", 15, after="t1"), w(1),
         lua("return 'thr=' .. tostring(trtThr)", "the hook's reading of the first entry's number"), w(0.5), mark("t1e")]
    # C++ round 1 (SHEET 9.5): a mark set right after a lua read takes the frame's start time, the read's lua.log line the time after the
    # eval (`sw off=false` 13:49:15.216 against sw1 15.215, `thr=zero` 21.849 against t1e 21.848): a window that mark closes ends +0.5 s.
    # t1e also ends the step (the Wipe ended 21.848, its own read came after it): a 0.5 s wait before it keeps the last read inside the step
    c = [E("sw on=true", "lua", after="sw0", before="sw1+0.5", mn=1, premise=True,
           quote="SS5: One swings at him as a player (trtSwing by PLAYER_ENTER_COMBAT; review F2); otherwise cannot judge"),
         E("sw off=false", "lua", after="sw0", before="sw1+0.5", mn=1, premise=True,
           quote="SS5: and the swing has ended before the reads (a swing after the push would put threat back on the list); otherwise cannot judge"),
         E("thr=pos", "lua", after="t0", before="t0e+0.5", mn=1, premise=True,
           quote="SS5: before the push One's threat on the list is above 0 (a 4 s swing as a player and the 1-point hit); otherwise cannot judge"),
         E("thr=zero", "lua", after="t1", before="t1e+0.5", mn=1,
           quote="SS5: under half (a GM hit takes him to 45 %, D1) every threat on his list is 0, the units stay on it (`sto:43-45` DoResetThreat / `rows:107`, `rows:171`)")]
    wipe = Step("Wipe", "One swings at him for 4 s, the threat list is read, one GM hit takes him to 45 %, the threat list is read again: every threat 0", a, c)
    steps = [fight, wipe, std_death(u, "You know so little, whelps", "SS6", "`sto:33-35` / `rows:103`, `rows:167`")]
    boss_card("sr-stormsong", "Stormsong", "Stormwrought Ruins: Chieftain Stormsong", setup, steps, 140, 280,
              "Measures W1, W2, W3, SS1-SS6, X1.", no_reds("D1: the push goes to 45 %, past either boundary") + " The hook reads only the first entry line after `Threat list for`; with One alone that is One." + CARD_ORDER_NOTE)


# ================================================================ sr-theodorus
def card_theodorus():
    u = (G_THEODORUS, 62552, THEODORUS)
    setup = std_setup(u, "boss_librarian_theodorusAI")
    fight = std_fight(u, 26, ("the archives are not ready for public viewing", "TH1", "`the:28-30` / `rows:108`, `rows:172`"),
                      [E("start 10159 by 62552", after="p", before="a5", mn=1, mx=1,
                         quote="TH2: Cone of Cold 10159 starts in p..a+5, once (`the:54-55` / `rows:110`, `rows:174`; 1 s)"),
                       T(att(62552), "start 8406 by 62552", 3, 9, "TH3: Frostbolt 8406 starts in a+3..a+12 (`the:64-65` / `rows:111`, `rows:175`)"),
                       T(att(62552), "start 30093 by 62552", 9, 15, "TH4: Blizzard 30093 starts in a+9..a+24 (`the:75-76` / `rows:112`, `rows:176`)")],
                      "Theodorus is pulled as a player at his spawn and held 26 s: his aggro yell, Cone of Cold, Frostbolt, Blizzard")
    a = [pick_alive(THEODORUS)] + hp_to(THEODORUS, 62552, 45, "h0", "h") + [stamp("trtH")] + at("trtH", 4, "h4") + at("trtH", 8, "h8") + at("trtH", 10, "he") + \
        kill_named(ELEMENTAL, 62742, 1)
    c = [E("Behold, my signature attack!", "chat", after="h0", before="h4", mn=1, mx=1,
           quote="TH5: under half (a GM hit takes him to 45 %, D1) he calls 44100 (triggered: no `start`) and yells \"Behold, my signature attack!\" once (`the:43-47` / `rows:113`, `rows:177-178`)"),
         E("seen 62742 hp", after="h0", before="h4", mn=1, quote="TH6: the Enraged Sea Elemental 62742 comes (44100 summons it)"),
         E("target 62742 -> player", any_=["attack start by 62742 on player", "melee by 62742 on player"], after="h0", before="h8", mn=1,
           quote="TH6: and goes for One (a summon's AttackStart sends a `target` line, no `attack start`: Hateforge round 1, review F3)")]
    wave = Step("Wave", "one GM hit takes him to 45 %: the wave yell and the Sea Elemental; the Elemental dies (FALLBACK)", a, c)
    steps = [fight, wave, std_death(u, "These pages were mine to organize", "TH7", "`the:33-35` / `rows:109`, `rows:173`")]
    boss_card("sr-theodorus", "Theodorus", "Stormwrought Ruins: Librarian Theodorus", setup, steps, 130, 260,
              "Measures W1, W2, W3, TH1-TH7, X1.", no_reds("D1: the push goes to 45 %") + CARD_ORDER_NOTE)


# ================================================================ sr-halthas
def card_halthas():
    u = (G_HALTHAS, 62652, HALTHAS)
    pre_out = [lua("UninviteByName('Two') return 'two kicked'",
                   "FALLBACK, setup: Two leaves the group first (the group's instance bind outlives `.instance unbind`)"), w(2),
               say(".bot remove Two", "FALLBACK, setup: the bot logs out"), w(6)]
    post_unbind = [mark("ps"), say(".tele name Two Stormwind", "FALLBACK, setup: Two waits offline in Stormwind until the pull, out of any fight"), w(2)]
    setup = std_setup(u, "boss_subjugator_halthas_shadecrestAI", pre_out=pre_out, post_unbind=post_unbind,
                      checks=[E("(offline) to Stormwind", "chat", after="ps", within=4, mn=1, premise=True,
                                quote="Two is offline in Stormwind before the pull (R8: an online bot follows One to the boss and pulls him early)")])
    near = "local u = trttwo() if not u then return 'party=absent' end return 'party=' .. UnitName(u) .. ' %s=' .. (CheckInteractDistance(u, 4) and 'yes' or 'no')"
    eh = engage_here(HALTHAS, 62652)
    a = [eh[0], say(".bot add Two", "FALLBACK, setup: the bot logs in and follows One to the boss (R8: after `p`, so his arrival may be the pull)"), w(1)] + eh[1:]
    a += [stamp("trtA")]
    # Opus review 9.3 F5 (Hateforge round 1): `.bot remove` / `.bot add` drop the Parta step's god, so Two is selected and made god again; the
    # boss is picked again before `.bot attack`, and Two is waited for in the fight. The bot actions take 10-25 s, so no mark is set at a
    # fixed second behind them: HS1 reads p..pe, HS2 is anchored on the pull line.
    a += [say(".bot invite Two", "FALLBACK, setup: the group"), w(2), mark("pt"),
          lua("return 'grp ' .. GetNumPartyMembers() .. ' ' .. tostring(UnitName('party1')) .. ',' .. tostring(UnitName('party2'))"),
          say(".revive Two", "FALLBACK, setup"), w(1),
          # Hateforge round 2 (its SHEET 9.6): a pick before Two is in sight finds nobody and `.god on` falls back to One; the pick now comes
          # after the wait for Two beside One and is retried until the target is Two, the proving read before `.god on`
          until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15, c="the wait for Two beside One"),
          until("if UnitName('target') ~= 'Two' then TargetByName('Two', true) return false end return true", every=1, mx=10,
                c="Two is picked for the god command (TargetByName finds only a unit in sight)"),
          w(1), mark("gd"),
          lua("return 'god pick=' .. tostring(UnitName('target'))"),
          say(".god on", "FALLBACK, setup: Two cannot die (the re-add dropped the Parta step's god)"), w(1), mark("gde"),
          pick_alive(HALTHAS),
          say(".bot role Two tank", "FALLBACK, setup: the bot holds the boss as a tank"), w(1),
          mark("nr"), lua(near % "near"),
          say(".bot attack Two", "the player's own bot command: Two attacks One's target (he must be on the list, Dominate Mind on the only unit of a list empties it, B61)"),
          until("local u = trttwo() return u ~= nil and UnitAffectingCombat(u) and true or false", every=0.5, mx=20, c="the wait for Two in the fight"),
          mark("nf"), lua(near % "fight")] + at("trtA", 32, "pe")
    c = [prem_att(62652, HALTHAS),
         E("grp 1 Two,nil", "lua", after="pt", within=4, mn=1, premise=True, quote="Two is in the group once; otherwise cannot judge"),
         E("god pick=Two", "lua", after="gd", before="gde", mn=1, premise=True,
           quote="Two was selected for `.god on` (the re-add drops the Parta step's god: Hateforge round 1); otherwise cannot judge"),
         E("party=Two near=yes", "lua", after="nr", within=4, mn=1, premise=True, quote="Two stands near One (CheckInteractDistance 4 = 30 yd); otherwise cannot judge"),
         E("party=Two fight=yes", "lua", after="nf", within=4, mn=1, premise=True,
           quote="Two is in the fight beside One after `.bot attack` (he must be on the list before Dominate Mind, B61); otherwise cannot judge"),
         E("You shall be brought under heel", "chat", after="p", before="pe", mn=1, mx=1,
           quote="HS1: Halthas says his aggro line once (`hal:26-28` / `rows:114`, `rows:179`)"),
         T(att(62652), "start 11829 by 62652", 0, 6, "HS2: Flamestrike 11829 starts in a+0..a+6, once (`hal:54-55` / `rows:117`, `rows:183`; at once, then 12-16 s)", mx=1),
         T(att(62652), "start 11829 by 62652", 11, 8, "HS2: and again in a+11..a+19 (12-16 s later; a Dominate Mind cast can push it)"),
         # C++ round 1 (SHEET 9.5): 15859's charm aura (effect 1, aura 6, base points 24) caps the target level at 25; Spell::CheckCast refuses
         # a level-60 victim (SPELL_FAILED_HIGHLEVEL) before any start, so no cast shows; the C++ says the line on its attempt anyway (D15)
         F("15859 by 62652", after="p", before="pe",
           quote="HS3: Dominate Mind 15859 never starts or lands on a level-60 victim (`hal:43-46` / `rows:116`, `rows:181-182`): its charm aura (effect 1 base points 24) caps the target level at 25 and `Spell::CheckCast` refuses it before the start (SPELL_FAILED_HIGHLEVEL; SHEET 9.5)"),
         # round 2 (SHEET 9.7): SR2 item 12 (lab core b8bcc358) says the line only when 15859 sits in his spell slot after the call, which a level-60
         # victim never lets happen; the rows say it only on a cast that took (data_flags 8): a forbid on both modes
         F("My will is unbreakable", "chat", after="p", before="pe",
           quote="HS3 (D15): no \"My will is unbreakable, you shall bend your knee.\" on a Dominate Mind that never started, on both modes (the C++ since "
                 "SR2 item 12, lab core b8bcc358: the line only with 15859 in his spell slot, `hal:43-46`; the rows only on a cast that took, `rows:181-182`, "
                 "data_flags 8); red on a C++ before b8bcc358"),
         T(att(62652), "start 27641 by 62652", 17, 13, "HS4: Fear 27641 starts in a+17..a+30 (`hal:62-63` / `rows:118`, `rows:184`)"),
         heard_check("You shall be brought under heel", "hr1")]
    a += heard("You shall be brought under heel", "hr1")
    fight = Step("Fight", "Two is added after the mark p, Halthas is pulled as a player, Two tanks him: his aggro line, Flamestrike, a Dominate Mind attempt (no cast at level 60, no line), Fear", a, c)
    steps = [fight, std_death(u, "I was going to change the world", "HS5", "`hal:31-33` / `rows:115`, `rows:180`: \"This cannot be! I was going to change the world!\"")]
    add("sr-halthas", "Halthas", "Stormwrought Ruins: Subjugator Halthas Shadecrest", finish(setup, steps), 160, "both",
        hdr("Measures W1, W2, W3, HS1-HS5, X1. " + CARDS_NOTE,
            " Expected reds: none on either world (D15: the rows say the line only on a cast that took; the C++ since SR2 item 12, lab core b8bcc358; a C++ before it shows HS3's line forbid red)."
            " The party is One and the immortal bot Two (tank): Dominate Mind on the only unit of a list empties it (B61), so Two must be on the list. "
            "Dominate Mind's charm aura caps the target level at 25 (effect 1 base points 24, not maxTargetLevel; C++ round 1, SHEET 9.5): it never takes on One or Two, so HS3 forbids its start and its line."
            + CARD_ORDER_NOTE),
        timeout=320, trash_why=TRASH_WHY, companion=["Two"], role="tank")


# ================================================================ sr-eldermaw
def card_eldermaw():
    u = (G_ELDERMAW, 62661, ELDERMAW)
    setup = std_setup(u, "boss_eldermaw_the_primordialAI")
    timed = [T(att(62661), "start 44041 by 62661", 3, 5, "EM1: Tail Slap 44041 starts in a+3..a+8 (`eld:18-20`, `eld:46-56` / `rows:119`, `rows:185`; 4-6 s)"),
             T(att(62661), "start 44041 by 62661", 13, 7, "EM1: and again in a+13..a+20 (10-12 s later)")]
    fight = std_fight(u, 21, None, timed, "Eldermaw is pulled as a player at his live spot and held 21 s: Tail Slap twice (he has no lines)")
    # round 2 (SHEET 9.7, i3-20261102-144306): Tail Slap threw One out of his chase's reach 6.3 s before the push; the hit landed (45 %) but
    # the unreachable-target evade began within 1.5 s (hp+ max/3 at 14:50:37.975): Creature::Update calls no UpdateAI while
    # IsEvadeBecauseTargetNotReachable(), so neither the rows' HP event nor the C++'s HP test ran, and he regenerated to full. The push now
    # comes after the same hop back beside him as the kills.
    a = rejoin(G_ELDERMAW, ELDERMAW) + [pick_alive(ELDERMAW)] + hp_to(ELDERMAW, 62661, 45, "h0", "h") + [stamp("trtH")] + at("trtH", 4, "h4") + at("trtH", 8, "h8") + at("trtH", 10, "he") + \
        rejoin(G_ELDERMAW, ELDERMAW) + kill_named(CROCOLISK, 62674, 1) + kill_named(CROCOLISK, 62674, 1)
    c = [E("spell 44043 by 62661", after="h0", before="h4", mn=1, mx=1,
           quote="EM2: under half (a GM hit takes him to 45 %, D1) he casts Call of the Primordial 44043 (triggered: `spell`, not `start`) once (`eld:29-44` / `rows:120`, `rows:186-187`)"),
         E("aura+ 62661 44042", after="h0", before="h4", mn=1, quote="EM2: and Primordial Regeneration 44042 comes on him"),
         E("seen 62674 hp", after="h0", before="h4", mn=2,
           quote="EM3: two Eldermaw Crocolisks 62674 come (44043's own summon may add one: no mx)"),
         E("target 62674 -> player", any_=["attack start by 62674 on player", "melee by 62674 on player"], after="h0", before="h8", mn=1,
           quote="EM4: the crocolisks join the fight (zone pull; a summon's AttackStart sends a `target` line: review F3)")]
    call = Step("Call", "One back beside him (FALLBACK hop), one GM hit takes him to 45 %: Call of the Primordial, Regeneration, the crocolisks; One back beside him (FALLBACK hop), the crocolisks die (FALLBACK)", a, c)
    a = rejoin(G_ELDERMAW, ELDERMAW) + boss_kill(ELDERMAW, 62661)
    c = [E("hp- 62661 0/", after="d", before="de", mn=1, premise=True, quote="the gated kill took: Eldermaw is dead (he has no death line)")]
    death = Step("Death", "One back beside him (FALLBACK hop: a Tail Slap can leave One out of his chase's reach), Eldermaw dies to a gated GM kill (FALLBACK); he has no death line", a, c)
    boss_card("sr-eldermaw", "Eldermaw", "Stormwrought Ruins: Eldermaw the Primordial", setup, [fight, call, death], 110, 240,
              "Measures W1, W2, W3, EM1-EM4, X1. EM5 (the crocolisks last 60 s) is not read: the card kills them.",
              no_reds("D1: the push goes to 45 %; D14: Tail Slap's retry differs by 1 s, EM1's windows hold both") + " Eldermaw walks a path of 14 points: the hop follows his live spot. If three crocolisks come on both worlds the SHEET says so (9.1). Tail Slap knocks One back (44041 effect 2): before the push to 45 % and before each gated kill a FALLBACK hop to his live spot and a step back put One where his chase reaches, else the core counts Eldermaw as evading, drops the GM hits (C++ round 1, SHEET 9.5) and runs no AI, so the call at half health never comes (round 2, SHEET 9.7)." + CARD_ORDER_NOTE)


# ================================================================ sr-mycellakos
def card_mycellakos():
    u = (G_MYCELLAKOS, 62664, MYCELLAKOS)
    setup = std_setup(u, "boss_mycellakosAI")
    a = engage_here(MYCELLAKOS, 62664) + [stamp("trtA")] + at("trtA", 16, "g16") + kill_named(GROWTH, 62675, 1) + kill_named(GROWTH, 62675, 1) + \
        at("trtA", 33, "pe")
    c = [prem_att(62664, MYCELLAKOS),
         T(att(62664), "go+ 300420", 7, 3, "MY1: the Volatile Fungus 300420 appears at his spot in a+7..a+10, once (`myc:23-30`, `myc:68-77` / `rows:125`, `rows:194`; 8 s)", mx=1),
         T(att(62664), "spell 44048 by", 10, 4, "MY2: 3 s later the blast 44048 goes off in a+10..a+14 (`myc:43-48` / `rows:195`, `rows:246`; the caster is not pinned: D4)"),
         T(att(62664), "seen 62675 hp", 10, 4, "MY3: with the blast two Growths of Mycellekos 62675 come (`myc:32-40` / `rows:244-245`)", mn=2),
         T(att(62664), "target 62675 -> player", 10, 6, "MY4: the Growths join the fight (zone pull; `myc:38` / `rows:122`, `rows:191`; a summon's AttackStart sends a `target` line: review F3)",
           any_=["attack start by 62675 on player", "melee by 62675 on player"]),
         T(att(62664), "go+ 300420", 22, 9, "MY5: the fungus again 15-20 s after the first, in a+22..a+31 (`myc:76` / `rows:125`)"),
         T(att(62664), "start 44050 by 62664", 24, 8, "MY6: Decaying Mold 44050 starts in a+24..a+32 (`myc:79-84` / `rows:124`, `rows:193`)")]
    fight = Step("Fight", "Mycellakos is pulled as a player at his live spot and held 33 s: the fungus, its blast, the Growths, the second fungus, Decaying Mold; the Growths die (FALLBACK)", a, c)
    a = [pick_alive(MYCELLAKOS)] + hp_to(MYCELLAKOS, 62664, 15, "m0", "m") + [wait_for("wire", "go+ 300420", 45, after="m"), mark("d")] + \
        kill_named(MYCELLAKOS, 62664, 1) + gps_probe("gpd") + [w(3), mark("de")]
    c = [F("spell 44048 by", after="d", before="de", quote="MY7: Mycellakos dies within the 3 s of a fungus: no blast (his AI stops, `myc:50-52`; 818015 skips `rows:244-246`)"),
         F("seen 62675 hp", after="d", before="de", quote="MY7: and no Growths come (the `.gps` reply is the window's chat line, its silence is read)")]
    death = Step("Death", "a GM hit takes him to 15 %, the next fungus is waited for and he dies at once after it (FALLBACK): no blast, no Growths", a, c)
    boss_card("sr-mycellakos", "Mycellakos", "Stormwrought Ruins: Mycellakos", setup, [fight, death], 120, 260,
              "Measures W1, W2, W3, MY1-MY7, X1.",
              no_reds("D4: no matcher pins the blast's caster, an evade in the 3 s is not played") + " Mycellakos walks a path of 43 points: the hop follows his live spot. The fungus trap 300420 can cast 44048 itself on One standing in it (MY2 is mn 1)."
              + CARD_ORDER_NOTE)


# ================================================================ sr-drazare
def card_drazare():
    u = (G_DRAZARE, 62665, DRAZARE)
    setup = std_setup(u, "boss_lady_drazareAI")
    timed = [T(att(62665), "start 44053 by 62665", 11, 15, "DZ2: Drazare's Embrace 44053 starts in a+11..a+26 (`dra:34-37`, `dra:59-62` / `rows:129`, `rows:200`; a random player)"),
             T(att(62665), "start 44051 by 62665", 18, 6, "DZ3: Dark Seduction 44051 starts in a+18..a+24, once (`dra:47-52` / `rows:128`, `rows:198-199`)", mx=1),
             T(att(62665), "Share your darkest secrets", 18, 6, "DZ3: and says \"Share your darkest secrets with me!\" once on success", mx=1, log="chat")]
    fight = std_fight(u, 27, ("New toys", "DZ1", "`dra:24-26` / `rows:126`, `rows:196`"), timed,
                      "Drazare is pulled as a player at her live spot and held 27 s: her aggro line, the Embrace, Dark Seduction with its line")
    a = [SELF_PICK, w(1), mark("emb"), stamp("trtE"),
         say(".aura 44053", "FALLBACK: the Embrace on One himself (a level 60 One resists the boss's cast, B271)")] + \
        [hold_until("trtE", 4)] + gps_probe("gpe") + at("trtE", 6.5, "emb6") + at("trtE", 14, "embe") + [clear_target()]
    c = [F("spell 44052 by", after="emb", before="emb6",
           quote="DZ4: the Embrace lasts 8 s (durationIndex 31): nothing explodes in emb..emb+6 (the `.gps` reply is the window's chat line)"),
         E("spell 44052 by player", after="emb6", before="embe", mn=1,
           quote="DZ4: when the Embrace expires its target casts 44052 on itself in emb+6..emb+13 (`spl:23-31` AURA_REMOVE_BY_EXPIRE / B263's aura_event_script 44053 EXPIRE -> generic 9263001; D2)")]
    emb = Step("Embrace", "the Embrace is put on One (FALLBACK), 8 s: it expires and One casts Drazare's Embrace 44052", a, c)
    steps = [fight, emb, std_death(u, "Impossible... You... vile", "DZ5", "`dra:29-31` / `rows:127`, `rows:197`")]
    boss_card("sr-drazare", "Drazare", "Stormwrought Ruins: Lady Drazare", setup, steps, 140, 280,
              "Measures W1, W2, W3, DZ1-DZ5, X1.",
              no_reds("D2 was a SHEET miss: B263's aura_event_script gives the rows the 44052 explosion, a19h green on i3") + " Drazare walks a path of 30 points: the hop follows her live spot."
              + CARD_ORDER_NOTE)


# ================================================================ sr-levers
def lever_click(g, li):
    return gm_on() + [say(".go object %d" % g, "FALLBACK, setup: to the lever %d (a player walks up to it)" % g), w(3)] + list(GM_OFF) + \
        [click_object(g, "the player's right-click on the lever %d" % g), w(3)] + info_read(g, li)


def card_levers():
    u = (G_DRAZARE, 62665, DRAZARE)
    post = [say(".go object %d" % DOOR, "FALLBACK, setup: to the near side of the secret door (no hop passes it)"), w(3)] + info_read(DOOR, "dg0")
    setup = std_setup(u, "boss_lady_drazareAI", post=post,
                      checks=[E("GO State: 1", "chat", after="dg0", before="dg0e", mn=1, premise=True,
                                quote="LV4: the secret door starts shut (GO State 1); otherwise cannot judge")])
    a, c = [], []
    for i, g in enumerate(LEVER_GUIDS[:3], 1):
        a += lever_click(g, "li%d" % i)
    for i in (1, 2, 3):
        c += [F("GO State: 1", "chat", after="li%d" % i, before="li%de" % i,
                quote="LV1: lever %d moved when clicked (not state 1; the info reply is the window's chat line)" % i),
              E("GO State: 2", "chat", after="li%d" % i, before="li%de" % i, mn=1,
                quote="LV2: lever %d's own state is 2 (ALTERNATIVE; `inst:105-126` UseDoorOrButton(0, true); D7: the rows leave it at 0, red on the rows world)" % i)]
    a += info_read(DOOR, "dg3")
    c += [E("GO State: 1", "chat", after="dg3", before="dg3e", mn=1, quote="LV3: three levers leave the door shut (GO State 1; `inst:69-74` / 818014 needs all four)")]
    a += lever_click(LEVER_GUIDS[3], "li4") + info_read(DOOR, "dg4")
    c += [F("GO State: 1", "chat", after="li4", before="li4e", quote="LV1: lever 4 moved when clicked (not state 1)"),
          E("GO State: 2", "chat", after="li4", before="li4e", mn=1, quote="LV2: lever 4's own state is 2 (D7: 0 on the rows)"),
          E("Flags: In Use", "chat", after="li4", before="li4e", mn=1,
            quote="LV6's ground: the clicked lever 4 is In Use (`SwitchDoorOrButton` sets GO_FLAG_IN_USE): the 1.12 client shows no cursor on an "
                  "In Use object (0x5f2f80; benilla cursor_mode.rs `highlightable_flags`), so a player cannot right-click it again (C++ round 1, "
                  "i1-20261102-140340: \"no service on gameobject 5025432\"); the re-use below is the packet"),
          E("GO State: 2", "chat", after="dg4", before="dg4e", mn=1,
            quote="LV4: the fourth lever opens the door (GO State 2, ALTERNATIVE; `inst:69-74` / `rows:281-287` SET_GO_STATE 2 under 818014)"),
          F("GO State: 1", "chat", after="dg4", before="dg4e", quote="LV4: and the door is not shut any more")]
    a += [mark("rc"), use_object(LEVER_GUIDS[3], "FALLBACK, the packet: a second use of the In Use lever 4 (CMSG_GAMEOBJ_USE; the client offers no "
                                               "cursor, the server takes the packet: SpellHandler.cpp HandleGameObjectUseOpcode checks NO_INTERACT, "
                                               "not IN_USE); it changes nothing"), w(3)] + info_read(LEVER_GUIDS[3], "rcl") + info_read(DOOR, "rcd") + [mark("rce")]
    c += [F("GO State: 1", "chat", after="rc", before="rce",
            quote="LV6: lever 4 used again changes nothing (neither the lever nor the door goes back to 1; both info replies are in the window)")]
    levers = Step("Levers", "the levers 1-3 are clicked as a player, each state is read, the door stays shut; lever 4 opens it; lever 4, In Use, is used again by the packet", a, c)
    a = [say(DOOR_NEAR, "FALLBACK, setup: 8 yd before the door on its near side (the first run's `.gps` corrects the points)"), w(3),
         mark("tw"), walk_to(DOOR_PAST[0], DOOR_PAST[1], "the player's walk through the open door, 8 yd past it"), w(1), mark("twe")] + gps_probe("gpt") + [mark("gpte")]
    c = [E(", reached", "trt", after="tw", before="twe", mn=1,
           quote="LV5: One walks through the open door (GO state 2: no collision) and reaches the point 8 yd past it"),
         E("Map: 818 (", "chat", after="gpt", before="gpte", mn=1, quote="LV5: and the `.gps` read after the walk is still on map 818 (nothing teleported him)")]
    through = Step("Through", "One walks from 8 yd before the open door to 8 yd past it", a, c)
    boss_card("sr-levers", "_events", "Stormwrought Ruins: the Chamber Levers and the secret door", setup, [levers, through], 160, 320,
              "Measures W1, W2 (Drazare), LV1-LV6, X1.",
              " Expected reds: the C++ none; the rows world LV2 until the SR rows package (D7: the lever's own state stays 0 on the rows; SR2 item 7). D8 is a data risk "
              "on LV4 (another package's 818012 / 818013). SR2 item 4 (fork trt/sr2-stormwrought-ruins 2aae0af51, live on the lab core c7f44d0f): the lever and door "
              "checks are `== GO_STATE_READY`; LV1-LV4 hold (a click takes a lever from READY 1 to ALTERNATIVE 2, the fourth takes the door from 1 to 2) and LV6 is "
              "what the change pins: a re-use finds lever 4 at 2 and does nothing, and the door at 2 is not used again (the old `!= GO_STATE_ACTIVE` could use it "
              "again and close it). A clicked lever is In Use and the client offers no cursor on it (C++ round 1, SHEET 9.6), so LV6's second use is the packet "
              "(`use`, FALLBACK), not a click. The points for LV5 are 8 yd either side of the door along its facing "
              "(+y), a guess until the first run's `.gps`." + CARD_ORDER_NOTE)


# ================================================================ sr-ighalfor and sr-ighalfor-wipe
def levers_setup(with_checks=True):
    """The four levers as a player (clicks), the door read (premise GO State 2), the walk through it with One not GM (mark dw)."""
    a = []
    for g in LEVER_GUIDS:
        a += gm_on() + [say(".go object %d" % g, "FALLBACK, setup: to the lever %d (a player walks up to it)" % g), w(3)] + list(GM_OFF) + \
            [click_object(g, "the player's right-click on the lever %d" % g), w(3)]
    a += info_read(DOOR, "dgp")
    a += [mark("dw"), say(DOOR_NEAR, "FALLBACK, setup: 8 yd before the open door on its near side"), w(3),
          walk_to(DOOR_PAST[0], DOOR_PAST[1], "the player's walk through the open door, 8 yd past it"), w(2)] + gm_on()
    c = [E("GO State: 2", "chat", after="dgp", before="dgpe", mn=1, premise=True,
           quote="the four levers opened the secret door (GO State 2) before the walk; otherwise cannot judge")]
    return a, c


def ighalfor_unit():
    return (G_IGHALFOR, 62671, IGHALFOR)


def ighalfor_pre_fight(wipe):
    u = ighalfor_unit()
    q, qc = [], []
    if not wipe:
        q = [SELF_PICK, w(1), say(".quest remove 41787", "FALLBACK, setup: a quest of an earlier run leaves the log"), w(1),
             say(".quest add 41787", "FALLBACK, setup: quest 41787 Heart of Darkness (the giver is asked in SHEET section 6 point 13)"), w(1),
             clear_target(), mark("q0"), lua("return trtq('Heart of Darkness')"), w(1), mark("q0e")]
        qc = [E("quest Heart of Darkness", "lua", after="q0", before="q0e", mn=1, premise=True,
                quote="Q1: the quest is in the log (the `.quest add`); otherwise cannot judge")]
    la, lc = levers_setup()
    checks = list(qc) + lc
    return sr_setup("a new Stormwrought Ruins instance by the front entrance; W1, W2, W3 at Ighal'for's spawn%s; the four levers are clicked and One walks through the "
                    "opened door as a player" % ("; quest 41787 taken" if not wipe else ""),
                    u, "boss_ighalforAI", before_hop=q + la, checks=checks)


def temple_step():
    """IG1 (C++ round 1, SHEET 9.6): a step of its own, not the control Setup (a red IG1 there made the whole card nelze posoudit). The door is
    72 yd from Ighal'for, outside the core's 35 yd MoveInLineOfSight reach; One goes back to the end of the Setup's walk through the door (the far
    side: no door between him and Ighal'for), then walks as a player to 25 yd of him; GM on and back to the spawn for the pull.
    Round 2 (SHEET 9.7): the walk is three legs (TEMPLE_LEGS) round the door room's block and through the temple's one opening; only the last
    leg comes within 35 yd of him."""
    tx = "My master prepared me for this moment"
    legs = ["the player's walk east along the door room's north part (59.8 yd from him)",
            "the player's walk south past the east end of the block across the door room, to the temple's opening on his spawn's y (52.0 yd from him)",
            "the player's walk east through the opening toward Ighal'for, to 25 yd west of him: inside the core's 35 yd MoveInLineOfSight reach, outside his aggro"]
    walk = []
    for (x, y), why in zip(TEMPLE_LEGS, legs):
        walk += [walk_to(x, y, why), w(1)]
    a = gm_on() + [say(DOOR_PAST_GO, "FALLBACK, setup: back to the end of the Setup's walk through the door (8 yd past it, 72 yd from him, no door between)"),
                   w(3)] + list(GM_OFF) + \
        [mark("tl")] + walk + [w(2)] + \
        heard(tx, "ht") + [mark("tle")] + gm_on() + hop(G_IGHALFOR, "back to Ighal'for's spawn for the pull") + back_off(IGHALFOR)
    c = [E(", reached", "trt", after="tl", before="tle", mn=len(TEMPLE_LEGS), premise=True,
           quote="One walked as a player (not GM) from 8 yd past the door to 25 yd of Ighal'for, all three legs reached (round 2: a straight walk "
                 "stopped at the temple's wall, SHEET 9.7); otherwise cannot judge"),
         E(tx, "chat", after="tl", before="tle", mn=1, mx=1,
           quote="IG1: out of combat the first player in reach and LOS makes Ighal'for yell his temple line once, here as One walks up to him not GM "
                 "(`igh:106-115` / `rows:130`, `rows:201`; D10; the reach is the core's 35 yd, MaxCreaturesAttackRadius, not the scripts' 80 yd: SHEET 9.6; "
                 "SR2 item 13 adds IsTargetable and IsHostileTo to the C++ test: One not GM, alive and hostile passes both)"),
         heard_check(tx, "ht")]
    return Step("Temple", "One walks as a player from the far side of the door to 25 yd of Ighal'for: his temple line", a, c)


def card_ighalfor():
    u = ighalfor_unit()
    setup = ighalfor_pre_fight(False)
    temple = temple_step()
    timed = [T(att(62671), "start 8423 by 62671", 6, 6, "IG3: Flamestrike 8423 starts in a+6..a+12, once (`igh:79-99` / `rows:133`, `rows:204`; 7 s)", mx=1),
             T(att(62671), "start 6789 by 62671", 11, 6, "IG4: Death Coil 6789 starts in a+11..a+17, once (`rows:132`, `rows:203`; 12 s)", mx=1),
             T(att(62671), "start 11712 by 62671", 17, 8, "IG5: Curse of Agony 11712 starts in a+17..a+25, once (`rows:134`, `rows:205`; 18 s)", mx=1)]
    fight = std_fight(u, 26, ("Your intrusion ends here!", "IG2", "`igh:101-104` / `rows:131`, `rows:202`"), timed,
                      "Ighal'for is pulled as a player at his altar and held 26 s: his aggro yell, Flamestrike, Death Coil, Curse of Agony; One then walks 15 yd west and he follows")
    fight.actions += [walk_to(-5509.0, -3968.6, "the player's walk 15 yd west of the spawn, the boss following"), w(3), pick(IGHALFOR, every=0.5, mx=8),
                      mark("mv"), near_read("mv", IGHALFOR), w(1), mark("mve")]
    fight.checks.insert(1, E("mv near=yes", "lua", after="mv", before="mve", mn=1, premise=True,
                             quote="IG8: One dragged him 15 yd west and he stands within 10 yd (CheckInteractDistance 3); otherwise cannot judge"))
    # Channel
    a = [pick(IGHALFOR, every=0.5, mx=8)] + hp_to(IGHALFOR, 62671, 22, "h0", "h") + \
        [wait_for("chat", "The Bloodstone is ready", 15, after="h0"), mark("chan"), stamp("trtC")]
    a += at("trtC", 2, "c2") + [pick(IGHALFOR, every=0.5, mx=6),
        lua("if UnitName('target') ~= '%s' then return 'att=none' end return 'att=' .. (UnitCanAttack('player', 'target') and 1 or 0)" % esc(IGHALFOR),
            "UnitCanAttack: 0 for a NOT_ATTACKABLE unit"), near_read("ch", IGHALFOR)]
    a += at("trtC", 4, "c4") + at("trtC", 9, "c9") + at("trtC", 10, "c10") + at("trtC", 19, "c19") + gps_probe("g20") + at("trtC", 24, "c24") + \
        at("trtC", 36, "c36") + at("trtC", 38, "c38") + at("trtC", 39, "c39") + at("trtC", 41, "c41") + at("trtC", 43, "c43") + gps_probe("g44") + \
        at("trtC", 46, "c46")
    c = [E("The Bloodstone is ready", "chat", after="h0", before="c2", mn=1, mx=1,
           quote="IG6: under 25 % (a GM hit takes him to 22 %, D1) he yells \"Enough! The Bloodstone is ready...\" once (`igh:187-199` / `rows:135`, `rows:206-210`)"),
         E("att=0", "lua", after="c2", before="c4", mn=1, quote="IG6: and is unattackable (UnitCanAttack 0)"),
         E("spell 8734 by 62671", after="h0", before="c4", mn=1, quote="IG7: he channels Blackfathom Channeling 8734 (triggered, self: `spell`, not `start`; `igh:201-221` / `rows:212-213`)"),
         E("ch near=no", "lua", after="c2", before="c4", mn=1,
           quote="IG8: he went home first: One's 15 yd west of the altar is out of 10 yd of him (`igh:187-199` / `rows:211`)"),
         E("seen 62672 hp", after="chan", before="c9", mn=3, quote="IG9: the first three Rifttorn Nether Imps come at 5 s, at the altar (counted from chan; `igh:237-258` / `rows:247-255`)"),
         E("seen 62672 hp", after="chan", before="c24", mn=6, quote="IG9: six at 20 s"),
         E("seen 62672 hp", after="chan", before="c39", mn=9, quote="IG9: nine at 35 s"),
         E("target 62672 -> player", any_=["attack start by 62672 on player", "melee by 62672 on player"], after="chan", before="c10", mn=1,
           quote="IG9: and the imps go for One (`igh:10-30` threat; `rows:123`, `rows:273` zone pull; D5, D13; a summon's AttackStart sends a `target` line: review F3)"),
         E("Great Mergothid, lay your eyes upon this feast of souls", "chat", after="c36", before="c41", mn=1, mx=1,
           quote="IG10: at 38 s he yells \"Great Mergothid, lay your eyes upon this feast of souls!\" once (`igh:319-354` / `rows:256`)"),
         E("seen 62673 hp", after="c36", before="c43", mn=1, mx=1, quote="IG11: at 40 s Mergothid comes at the altar (`igh:260-272` / `rows:257`, `rows:138`, `rows:232-235`), once"),
         F("attack start by 62673", any_=["target 62673 -> player", "melee by 62673 on player"], after="c39", before="c46",
           quote="IG11: and is passive until the release (unattackable; the `.gps` reply at chan+44 is the window's chat line)"),
         F("start 8423 by 62671", any_=["start 6789 by 62671", "start 11712 by 62671"], after="chan", before="c46",
           quote="IG13: his spells wait through the channel (`igh:356-380`; D6: the rows' timers run but the rows have their own phase gate, one due fires at the release); "
                 "the `.gps` replies at chan+20 and chan+44 are the window's chat lines")]
    chan = Step("Channel", "a GM hit takes him to 22 %: the Bloodstone yell, unattackable, home first, the channel, the imps at 5 / 20 / 35 s, his yell at 38 s, Mergothid at 40 s", a, c)
    # Release
    a = [mark("r0"), wait_for("chat", "Too soon, incessant weakling", 14, after="r0"), mark("rel"), stamp("trtR")] + at("trtR", 6, "r6") + at("trtR", 28, "r28")
    c = [E("Too soon, incessant weakling", "chat", after="r0", before="r6", mn=1, mx=1,
           quote="IG12: at 48 s Mergothid yells \"Too soon, incessant weakling...\" once (`igh:274-290` / `rows:258-272`)"),
         E("attack start by 62673", any_=["target 62673 -> player", "melee by 62673 on player"], after="r0", before="r6", mn=1,
           quote="IG12: and attacks (released: attackable, Ighal'for's threat list; a summon may write the `target` form: review F3)"),
         E("attack start by 62671", after="r0", before="r6", mn=1, quote="IG12: Ighal'for attacks at his top threat again"),
         E("start 8423 by 62671", any_=["start 6789 by 62671", "start 11712 by 62671"], after="r0", before="r28", mn=1,
           quote="IG13: and his spells come again after the channel, in r0..rel+27 (D6: the C++ paused its timers, the rows' run and one due fires at the release)")]
    rel = Step("Release", "the release at 48 s: Mergothid's yell, both attack, Ighal'for's spells come again", a, c)
    # Mergothid
    a = [pick(MERGOTHID, every=0.5, mx=10)] + hp_to(MERGOTHID, 62673, 45, "mh0", "mh") + [w(5), mark("mhe")] + boss_kill(MERGOTHID, 62673, "md", "mde", 2) + \
        heard("The nether, calls yet again", "hrm")
    c = [E("More souls to feast upon!", "chat", after="mh0", before="mhe", mn=1, mx=1,
           quote="MG1: under half (a GM hit takes him to 45 %, D1) Mergothid yells \"More souls to feast upon!\" once (`igh:388-420` / `rows:139`, `rows:236`)"),
         E("The nether, calls yet again!", "chat", after="md", before="mde", mn=1, mx=1,
           quote="MG2: Mergothid yells his death line once (`igh:388-420` / `rows:140`, `rows:237`)"),
         heard_check("The nether, calls yet again", "hrm")]
    merg = Step("Mergothid", "Mergothid is taken to 45 % by one GM hit (his half yell) and killed by a gated GM hit (his death yell)", a, c)
    # Death
    a = boss_kill(IGHALFOR, 62671, "d2", "d2e", 2) + [lua("return trtqe('Heart of Darkness', 1)"), w(1), lua("return trtqe('Heart of Darkness', 2)"), w(1), mark("q1e")]
    a += gm_on() + fresh_view("back to his spawn (his corpse)") + gps_probe("gpv") + [w(2), mark("ve")]
    c = [E("slain: 1/1", "lua", after="d2", before="q1e", mn=2,
           quote="Q1: both kills count for quest 41787 Heart of Darkness (62671 x1, 62673 x1)"),
         fresh_view_check(),
         F("seen 62672 hp", without=["hp 0/"], after="v", before="ve",
           quote="IG16: his death despawns the imps: a fresh view finds none alive (`igh:133-136` / `rows:137`, `rows:224-231`; a corpse also matches `seen X hp 0/`)")]
    death = Step("Death", "Ighal'for dies to a gated GM kill (FALLBACK): the quest, then a fresh view shows no imps", a, c)
    boss_card("sr-ighalfor", "Ighalfor", "Stormwrought Ruins: Ighal'for and Mergothid", setup, [temple, fight, chan, rel, merg, death], 350, 510,
              "Measures W1, W2, IG1-IG13, IG16, MG1, MG2, Q1, X1.",
              " Expected reds: none on either world (D5 and D13: One alone, the imps and the release pull him the same; D6: IG13 reads any of the three spells; "
              "D10: IG1 is taken with One not GM, in its own step Temple, by a walk to 25 yd of him: the core calls MoveInLineOfSight within 35 yd only, SHEET 9.6; "
              "the walk is three legs through the temple's one opening, SHEET 9.7; SR2 item 13 (lab core b8bcc358) keeps the C++ line to a targetable, hostile player, which One not GM is; D11: SR2 item 1 despawns a Mergothid not yet released on Ighal'for's death, a released one stays for quest 41787, "
              "and the card kills him first). The kill comes before chan+110 (the imps' 120 s would hide IG16). Remains of the Innocent stands 64 yd north of the door: the card does not clear it (a pull would show "
              "in the Setup's windows, and the party is god)." + CARD_ORDER_NOTE)


def card_ighalfor_wipe():
    u = ighalfor_unit()
    setup = ighalfor_pre_fight(True)
    fight = Step("Fight", "Ighal'for is pulled as a player at his altar and held 5 s", engage_here(IGHALFOR, 62671) + [w(5), mark("pe")], [prem_att(62671, IGHALFOR)])
    a = [pick(IGHALFOR, every=0.5, mx=8)] + hp_to(IGHALFOR, 62671, 22, "h0", "h") + \
        [wait_for("chat", "The Bloodstone is ready", 15, after="h0"), mark("chan"), stamp("trtC")] + at("trtC", 41, "c41")
    chan = Step("Channel", "a GM hit takes him to 22 %: the Bloodstone yell; the channel runs 41 s", a, [])
    ihp = ("if UnitName('target') ~= '%s' then return 'ihp=none' end return 'ihp=' .. ((UnitHealth('target') * 100 / UnitHealthMax('target') < 50) and 'low' or 'full')"
           % esc(IGHALFOR))
    a = [hold_until("trtC", 42), mark("w"), say(".gm on", "FALLBACK: the wipe, One is off every threat list (GM)"), w(1), pick(IGHALFOR, every=0.5, mx=8)] + \
        at("trtC", 45, "w3") + [lua(ihp, "his health at w+3: a record (SR2: the evade has begun; before SR2 the channel goes on, low)"), w(1), mark("w3e")] + \
        at("trtC", 50, "g50") + gps_probe("gw") + at("trtC", 53, "c53") + at("trtC", 58, "ih") + \
        [pick(IGHALFOR, every=0.5, mx=8), lua(ihp, "his health at chan+58: full after an evade"), w(1), mark("ihe")]
    a += fresh_view("back (GM on: nothing is pulled)") + gps_probe("gpv") + \
        [lua("ClearTarget() TargetByName('Mergothid', true) return 'try'"), w(1),
         lua("if UnitName('target') == 'Mergothid' and not UnitIsDead('target') then return 'merg=alive' end return 'merg=none'",
             "IG17: Mergothid after the evade (SR2 item 1 on the C++, the SR rows package on the rows: despawned on the evade)"), w(1), mark("ve")] + at("trtC", 70, "vz")
    c = [F("Too soon, incessant weakling", "chat", after="w", before="c53",
           quote="IG14: a wipe in the channel evades him (SR2 item 2, live on the lab core c7f44d0f: the channel goes on only while a live unit is on his list; "
                 "the rows already evade, D3): no release, Mergothid never yells \"Too soon, incessant weakling...\" (the `.gps` reply at chan+50 is the window's "
                 "chat line; red only on a C++ before SR2, where `igh:356-380` returns before `SelectHostileTarget`)"),
         E("ihp=full", "lua", after="ih", before="ihe", mn=1,
           quote="IG14 / IG15: at chan+58 his evade has ended the channel and he is at full health (SR2 item 2; `igh:138-143`, `igh:304-317` / `rows:136`, "
                 "`rows:216-223`; the read ends 1 s after the Lua, C++ round 1: SHEET 9.6)"),
         fresh_view_check(),
         F("seen 62672 hp", without=["hp 0/"], after="v", before="ve",
           quote="IG15: his evade despawns the imps: a fresh view finds none alive"),
         E("merg=none", "lua", after="v", before="ve", mn=1,
           quote="IG17: Mergothid is gone after the evade, on both modes (SR2 item 1: the C++ despawns him on Ighal'for's evade or Reset; the SR rows package, "
                 "trt 7037cdef, adds the same despawn to the rows' evade rule)"),
         F("My master prepared me for this moment", "chat", after="w", before="ve",
           quote="D10 / SR2 item 13: after the evade (his Reset clears the line's flag) he does not yell the temple line at One, GM from w on: the C++ "
                 "needs a targetable, hostile player (lab core b8bcc358: IsTargetable turns away a GM), the rows' OOC_LOS is hostile-only (a GM has "
                 "faction 35); red on a C++ before b8bcc358 (chat 13:59:59.194 in i2-20261102-135549, SHEET 9.6)")]
    wipe = Step("Wipe", "One goes GM at chan+42: he evades (SR2 / the rows), no release, full health, no temple line at the GM; a fresh view shows no imps; Mergothid is looked for", a, c)
    boss_card("sr-ighalfor-wipe", "Ighalfor", "Stormwrought Ruins: Ighal'for, a wipe in the channel", setup, [fight, chan, wipe], 220, 360,
              "Measures W1, W2, IG14, IG15, IG17, X1; D10 after the evade (no temple line at a GM: SR2 item 13, lab core b8bcc358).",
              " Expected reds: none on either world. The C++ runs SR2 (fork trt/sr2-stormwrought-ruins 2aae0af51, live on the lab core c7f44d0f; item 2: the "
              "channel goes on only while a live unit is on his list, else he evades; item 1: Mergothid despawns on the evade); the rows evade already (D3 gone) and "
              "despawn Mergothid with the SR rows package (trt 7037cdef). A C++ before SR2 would show IG14 and IG17 red; a rows world before the package, IG17; a C++ before b8bcc358 (SR2 item 13), the Wipe's temple-line forbid. "
              "Setup as sr-ighalfor, no quest, no IG1." + CARD_ORDER_NOTE)


# ================================================================ the cards, one call each
card_dagar()
card_oronok()
card_balor()
card_tidebane()
card_stormsong()
card_theodorus()
card_halthas()
card_eldermaw()
card_mycellakos()
card_drazare()
card_levers()
card_ighalfor()
card_ighalfor_wipe()

# ================================================================ retire, index, main
RETIRED = [("_dungeon", "a19"), ("_dungeon", "a19i3"), ("Drazare", "a19h"), ("Drazare", "a19hc"), ("_events", "a19levers")]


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
    """INDEX.md is generated by `trt cases list --index`; the SR rows are kept in step here: the five retired ids go, the new ones come in id order."""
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
