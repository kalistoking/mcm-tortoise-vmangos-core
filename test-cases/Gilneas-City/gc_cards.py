import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Gilneas-City"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Gilneas City"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Gilneas-City/gc_cards.py"

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz -1089.9 2231.4 182.9 0"  # map 0, areatrigger 5015's target (SHEET 1.3)
UNBIND = ".instance unbind 815"
ENTRANCE = ".go xyz -1100 2237.75 182.86 815"  # areatrigger 5014's landing, just inside (no door: SHEET 1.2)
ATT_ANY = "attack start by %d on "  # a boss may already fight someone else when One pulls: any victim
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"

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
               "anchor_plus", "within", "before", "min", "max", "premise", "literal", "per_unit", "per_caster", "when", "when_log", "quote"]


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
      before=None, premise=False, literal=False, any_=None):
    d = {"forbid": text}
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
    def __init__(self, cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "reload" | "held"
        self.header = header or []
        self.timeout = timeout or timeout_of(est)
        self.runs = runs or ("i2 (or i1 / w2)", "i3 (or w1)")  # the C++ run, the rows run (SHEET 5)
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


WORLD_TXT = {
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-gilneas-city loaded: i1, i2, w2) and on a rows world (the module "
            "not loaded, gilneas_city_as_rows.sql applied: i3, w1). The world picks the mode; the card neither cleans nor switches it. "
            "The Setup records the world: the instance store (W1: `.debug instancedata 0 1`, then `.debug instancedata 0` reads 0 on a C++ "
            "world, 1 on a rows world) and the AI class of the card's unit (W2: `.npc aiinfo` says the C++ script's class where the module "
            "runs, CreatureEventAI where it does not; Sutherland and Greystone say AggressorAI without the package).",
    "reload": "ONE CARD, RUN TWICE, on i2 or i3 only (Instance.UnloadDelay 20000; 1800000 on i1, w1, w2): on a C++ "
              "world (mod-gilneas-city loaded) and on a rows world (the module not loaded, gilneas_city_as_rows.sql applied). The world "
              "picks the mode; the card neither cleans nor switches it. The Setup records the world (W1).",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Gilneas-City/gc_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Gilneas-City/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT["reload" if c.world == "reload" else "both"]):
        L.append(ln)
    for ln in wrap_comment("# ", "The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows "
                                 "defect (SHEET.md 8.2). A premise that fails is `nelze posoudit`, not red. A rows world whose W2 says "
                                 "`AIName: EventAI` but whose yells are missing started before the as_rows went in (condition 43001 loads at "
                                 "start): a world restart, not a rows defect."):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    if c.companion:
        L.append("companion = [%s]   # the bots of the party; trt's \"Parta\" step brings them in and groups them"
                 % ", ".join("{ name = %s, role = \"dps\" }" % jstr(n) for n in c.companion))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "gc"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Gilneas City"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-gilneas-city/",')
    L.append("]")
    L.append('dungeon = "Gilneas City"')
    L.append("depends = [")
    for d in ["core:modules/mod-gilneas-city/", "rows:GilneasCity", "trt:crates/trt/"]:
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
    L.append("map = 815")
    L.append("instanced = true")
    L.append('module = "mod-gilneas-city"')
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
    """A card keeps the line ends it is stored with (`git ls-files --eol`); a new card is LF."""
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


def new_instance(tag, hop_cmd=None, hop_why=""):
    """Out of the crypt, unbound from outside, then (if hop_cmd) a new instance by the hop. Marks out<tag>, in<tag>.
    Returns (actions, checks)."""
    acts = [say(OUTSIDE, "FALLBACK, setup: out of the instance"), w(6),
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


def add(cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None):
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, trash_why, runs, companion))


def gm_on():
    return [say(".gm on"), w(1)]


def player():
    """GM off: One is a player again (GM visible on, so a unit sees One as it sees any player)."""
    return list(GM_OFF)




# ================================================================ Gilneas City: units, helpers
# health_max: SHEET 1.1; a kill is `.damage <HP * 1.3, rounded up to 100> 1 585`
HP = {61419: 13262, 61421: 17944, 61422: 19259, 61423: 23891, 61418: 35898, 61263: 14899, 61264: 16899, 61365: 5825, 61390: 6214}


def dmg_for(entry):
    return int(math.ceil(HP[entry] * 1.3 / 100.0)) * 100


HOLTZ, SUTHERLAND, BLACKCOWL, GREYSTONE = "Matthias Holtz", "Judge Sutherland", "Dustivan Blackcowl", "Marshal Magnus Greystone"
KNIGHT, NOBLE, GENN = "Greymane Knight", "Greymane Noble", "Genn Greymane"
CELIA, MORT = "Regent-Lady Celia Harlow", "Regent-Lord Mortimer Harlow"
G_HOLTZ, G_SUTHERLAND, G_BLACKCOWL, G_GREYSTONE = 2575853, 2575854, 2575855, 2575856
G_KNIGHT, G_NOBLE, G_GENN, G_CELIA, G_MORT = 2576039, 2576006, 2575858, 2574990, 2574991
MIDPOINT = ".go xyz -959.36 2953.31 166.32 815"  # between Celia and Mortimer (4.9 yd from each), their shared floor z: the one computed point
CHEST = 2020027
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
RAIN_NORTH = (-1100.0, 2243.0)  # 5 yd north of the entrance landing: One turns to the open street (Holtz's street) for the rain shots


def att(entry):
    return ATT_ANY % entry


def T(att_line, text, p0, span, quote, since="p", mn=1, **kw):
    """A timed line: the window starts p0 s after the first `attack start` (the wire line `att_line`) and lasts `span` s."""
    return E(text, after=since, anchor=att_line, plus=p0, within=span, mn=mn, quote=quote, **kw)


def TS(att_line, spell, entry, p0, span, quote, since="p", **kw):
    """A cast: `X by Y` matches the cast start and the cast itself (every non-triggered cast writes both, instants too), so a
    timed window wants one (mn 1); a count of casts reads `start X by Y` (one line per cast)."""
    return E("%d by %d" % (spell, entry), after=since, anchor=att_line, plus=p0, within=span, mn=1, quote=quote, **kw)


def prem_att(entry, nm, since="p", until_mark="a"):
    return E(att(entry), after=since, before=until_mark, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)


def yell_checks(rid_y, yell, rid_s, sound, nm, after="p", before="y"):
    """A yell and its sound, once each (mn 1 mx 1: a doubled line is a defect, e.g. the instance's and the rows' beside each other)."""
    return [E(yell, "chat", after=after, before=before, mn=1, mx=1,
              quote="%s: %s says it once (C++ `MonsterYell`, rows TALK `DoScriptText`: the same string)" % (rid_y, nm)),
            E("sound 2d %d" % sound, after=after, before=before, mn=1, mx=1,
              quote="%s: and plays sound %d once (C++ `PlayDirectSound`, rows the broadcast text's sound: D4 equal in the base data)" % (rid_s, sound))]


def hold_marks(first_wait, second_wait):
    """After the mark `a`: wait, the mark `y` (a+first_wait), wait, the end mark `pe`."""
    return [w(first_wait), mark("y"), w(second_wait), mark("pe")]


def stamp(var):
    return lua("%s = GetTime() return 'stamp %s'" % (var, var), "the card's clock: %s is now" % var)


def hold_until(var, secs, every=0.5):
    """Hold the step until `secs` seconds after the stamp `var` (a wait_for cannot place a window; the clock can)."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + 45) / every))


def kill_named(name, entry, hold=1):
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


def kill_alive(name, entry, hold=1):
    """A GM kill of one of several units of a name: the living one is picked (a corpse of the same name is passed over)."""
    return [pick_alive(name), w(0.5),
            until("return UnitIsDead('target') and true or false", every=1, mx=15, sayc=GM_HIT % dmg_for(entry), face=True,
                  c="FALLBACK: the kill is a GM hit (spell form), the selection proven by the pick first"),
            w(hold)]


def boss_kill(name, entry, mk="dk", me="de", hold=5):
    """The gated kill of a boss: the mark `dk` is right before the first hit (the death line comes on the killing hit), the end mark
    `de` closes the windows `hold` s after the corpse."""
    return [mark(mk)] + kill_named(name, entry, hold) + [mark(me)]


def kill_around(keep, why, near=True, ticks=24):
    """GM-kill every living hostile unit within reach of One except the units named `keep` (a|b): TargetNearestEnemy skips corpses.
    Two phases a tick pair apart because the server's selection follows the client's a frame late: pick, then read and hit.
    `near`: CheckInteractDistance 2 (11.1 yd, the 6-8 yd of the SHEET), else 4 (about 30 yd). Same-name units in reach are spared."""
    keeps = " and ".join("UnitName('target') ~= '%s'" % esc(k) for k in keep.split("|"))
    code = ("if trtK == 1 then trtK = 0 if UnitExists('target') and %s and not UnitIsDead('target') "
            "and CheckInteractDistance('target', %d) then SendChatMessage('.damage 50000 1 %d', 'SAY') end return false end "
            "trtK = 1 TargetNearestEnemy() return false" % (keeps, 2 if near else 4, GM_HIT_SPELL))
    return [lua("trtK = 0 ClearTarget() return 'neighbours'"),
            until(code, every=0.7, mx=ticks, c=why),
            w(1), clear_target()]


def pull_loops():
    """The walk-in pull first (a silent grace loop, 0.5 s ticks, up to 10 s), then the GM-hit fallback (1 s ticks, up to 4; the
    `until` checks before it says)."""
    return [until(IN_COMBAT, every=0.5, mx=20),
            until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB)]


def engage_here(name, waited, mk="p", ma="a"):
    """The pull as a player (SHEET 5.1) where One stands: the mark `p` comes before `.gm off` (the aggro is at once there), the pick,
    the hold; a silent grace loop waits up to 10 s for the walk-in pull, only then does the fallback say a GM hit (spell form, 1
    point) while the unit is still out of combat. Then the pull is waited for: `attack start by <waited> on <anyone>`, the mark `a`.
    The melee stops at once: no swing of One's lands in a window being read (a Knight of 5825 HP would not live 23 s of it)."""
    return [mark(mk)] + player() + [pick_alive(name), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(waited), 10, after=mk), mark(ma), MELEE_OFF]


def lab_proof(name, tag=""):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (on i3 a world stall ran the chat command before the
    selection reached the server), then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), clear_target(), w(0.5)]


def w2_checks(classes, nm, tag=""):
    first, rest = classes[0], classes[1:]
    return [E(first, "chat", any_=rest or None, after="ai" + tag, within=22, mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s; neither, and the world cannot be judged" % (nm, " or ".join(classes))),
            E("AIName: ", "chat", after="ai" + tag, within=22, mn=1, premise=True,
              quote="W2: the `.npc aiinfo` reply came (its AIName line records whether the as_rows is on the world)")]


# the instance data replies in a record: the Setup's W1 read is the first digit, a later read the second (L2: the same digit)
LUA_ID = ("function trtidwatch() if not trtIDf then trtIDf = CreateFrame('Frame') trtIDf:RegisterEvent('CHAT_MSG_SYSTEM') "
          "trtIDf:SetScript('OnEvent', function() if trtIDrec then local _, _, d = string.find(tostring(arg1), 'Instance data 0 = (%d+)') "
          "if d then trtIDv = (trtIDv or '') .. d trtIDrec = false end end end) end trtIDv = '' trtIDrec = false return 'idwatch' end "
          "return 'helpers'")
ID_ARM = lua("trtIDrec = true return 'armed'", "the card's record takes the next `Instance data 0 = N` reply")
ID_SAME = ("if string.len(trtIDv or '') < 2 then return 'l2=short ' .. tostring(trtIDv) end "
           "if string.sub(trtIDv, 1, 1) == string.sub(trtIDv, 2, 2) then return 'l2=same' end return 'l2=diff ' .. trtIDv")
HOLTZ_READ = ("if UnitName('target') ~= 'Matthias Holtz' then return 'holtz=none' end if UnitIsDead('target') then return 'holtz=dead' end "
              "return 'holtz=alive'")


def w1_acts(tag="1", arm=False):
    """W1, the world proof: write slot 0, read it back (0 on a C++ world: no SetData; 1 on a rows world: GenericInstanceData)."""
    acts = [say(".debug instancedata 0 1", "FALLBACK, setup: W1, the world proof (SHEET W1): write slot 0 ..."), w(2)]
    if arm:
        acts.append(ID_ARM)
    acts += [mark("w" + tag), say(".debug instancedata 0", "... and read it back: 0 on a C++ world (no SetData), 1 on a rows world (GenericInstanceData)"),
             wait_for("chat", "Instance data 0 = ", 20, after="w" + tag)]
    return acts


def w1_check(tag="1"):
    return E("Instance data 0 = 0", "chat", any_=["Instance data 0 = 1"], after="w" + tag, within=22, mn=1, premise=True,
             quote="W1: the instance's store answers (0: the C++ module keeps no data, 1: a rows world's GenericInstanceData); "
                   "neither, and the world cannot be judged")


def gc_setup(text, boss=None, classes=None, kill=None, extra=(), checks=(), idwatch=False, pad=0, also_seen=()):
    """Setup, a control step. GM and god on, out, unbound from outside, a new instance by the entrance hop (5014's landing; no door),
    W1 (the instance store), then the hop to the card's unit `boss` = (guid, entry, name) with its `seen` premise, W2 (`classes`:
    the AI class alternatives), `kill` = (keep, why) the neighbours, `extra`. Ends with GM on."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    if idwatch:
        acts += [lua(LUA_ID, "the card's Lua helper: the instance data replies in a record"), lua("return trtidwatch()")]
    a, chk = new_instance("", ENTRANCE, "the entrance landing (Gilneas City has no door): a new instance")
    acts += a
    acts += w1_acts("1", arm=idwatch)
    chk.append(w1_check())
    if boss:
        bguid, bentry, bname = boss
        acts += [mark("bh"), say(".go creature %d" % bguid, "FALLBACK, setup: %s's spawn (Gilneas City has no door: nothing is passed)" % bname), w(5)]
        chk.append(E("seen %d hp" % bentry, after="in", within=90, mn=1, premise=True,
                     quote="a new instance: the wire's first look at %s at his spawn; otherwise cannot judge" % bname))
        for e2, n2 in also_seen:
            chk.append(E("seen %d hp" % e2, after="in", within=90, mn=1, premise=True,
                         quote="a new instance: the wire's first look at %s beside %s; otherwise cannot judge" % (n2, bname)))
        if classes:
            acts += lab_proof(bname)
            chk += w2_checks(classes, bname)
        if kill:
            acts += kill_around(*kill)
    acts += list(extra)
    chk += list(checks)
    if pad:
        acts.append(w(pad))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def EYES(shot_name, quote):
    return {"eyes": shot_name, "quote": qt("E", quote)}


def shot(n, c=None):
    return A({"shot": n}, c)


def zoom_out():
    return [lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again before the shot"), w(1)]


def push_to(name, entry, target, below, mk0, mk1, every=1):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's
    read of the unit's health (percent or points: the ratio is the same) against the table's health_max. It is said once: a guard
    keeps a second hit off for 8 s (a stalled reply would say it twice and kill). mk1 is set on the tick that sees it under `below` %."""
    n = esc(name)
    code = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
            "local p = UnitHealth('target') * 100 / UnitHealthMax('target') "
            "if p < %d then trtPT = nil return true end "
            "if trtPT and GetTime() - trtPT < 8 then return false end "
            "trtPT = GetTime() SendChatMessage('.damage ' .. math.floor((p - %d) * %d / 100) .. ' 1 %d', 'SAY') return false"
            % (n, n, below, target, HP[entry], GM_HIT_SPELL))
    return [lua("trtPT = nil return 'push'"), mark(mk0),
            until(code, every=every, mx=30, mk=mk1,
                  c="FALLBACK: the HP step is one sized GM hit (spell form) to %d %%, said once (a guard), read again every second" % target)]



# ================================================================ common headers
D_TXT = ("Expected reds: none on either mode. D1 (Genn's Fear refused inside a Drain Life channel on C++ before GC2; GC2 casts it with CF_INTERRUPT_PREVIOUS) is not "
         "read: the push is outside the channel; D3 and D4 are equal in the base data (the lab’s section 6: broadcast_text and sound_entries match the SHEET on all five "
         "worlds); D5 (a phase switch up to 1.5 s late) sits inside the windows; D6/D8 are recorded by W1/W2, not judged.")
SHARED = ("Setup records the world: the unbind answered from outside (a new instance), W1 (`Instance data 0 = [01]`), the unit's `seen` "
          "premise and W2 (the AI class of the card's unit). A failed premise is `nelze posoudit`, not red.")


def npc_info(name, tag):
    """A GM read of the unit's display: a fresh pick, the `.gps` barrier, `.npc info` (the reply waited for). Marks gb<tag>, ni<tag>, nx<tag>."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc info`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ni" + tag), say(".npc info", "FALLBACK, a GM read: the unit's display id"),
            wait_for("chat", "DisplayID: ", 20, after="ni" + tag), w(0.5), mark("nx" + tag), clear_target(), w(0.5)]


def hp_read(var, name, hpmax):
    n = esc(name)
    return lua("TargetByName('%s', true) if UnitName('target') ~= '%s' then return '%s=none' end "
               "return '%s=' .. UnitHealth('target') .. '/' .. UnitHealthMax('target')" % (n, n, var, var),
               "a read of %s's health from the client" % name)


# ================================================================ gc-entrance (W1, RN1, X1)
def entrance_card():
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    a, chk = new_instance("o")
    acts += a + player()
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "One stands outside Gilneas City on map 0 as a player; the unbind is answered from outside (a new instance)", acts, chk, control=True)
    a = [walk_to(-1096.8, 2234.8, "a player's walk onto the entrance trigger 5014 (-1096.81 2234.77, 7.7 yd from the outside point)"),
         until("return IsInInstance()", every=1, mx=25, mk="in"), stamp("trtIN"),
         walk_to(RAIN_NORTH[0], RAIN_NORTH[1], "a player's walk 5 yd north: One faces the open street (Holtz's, no roof over the rain)")] + zoom_out() + [
         hold_until("trtIN", 3), mark("gp"), say(".gps", GPS), wait_for("chat", "X: ", 20, after="gp"), w(0.5), mark("gpe"),
         hold_until("trtIN", 8), shot("in+8", "RN1: the first shot, 8 s after the walk in, facing the street"),
         hold_until("trtIN", 20), shot("in+20", "RN1: the second shot, 20 s after the walk in"), w(1)] + gm_on() + w1_acts() + [
         mark("bh"), say(".go creature %d" % G_HOLTZ, "FALLBACK, a GM read: Holtz's spawn (W2 is read at him; `lab = false` is judged on the reply)"), w(5)] + lab_proof(HOLTZ)
    c = [E("Map: 815", "chat", after="gp", before="gpe", mn=1,
           quote="X1: the entrance trigger 5014 takes a level 40+ player in: the `.gps` reply says map 815"),
         E("X: -1100", "chat", any_=["X: -1099", "X: -1101"], after="gp", before="gpe", mn=1,
           quote="X1: and he stands at the landing -1100 2237.75, walked 5 yd north (the `.gps` X; the walk stops within a yard)"),
         EYES("in+8", "RN1: it rains on entering (grade 2, permanent): rain falls in the shot 8 s after the walk in; dry is the defect (C++ `inst:30-36`, rows `rows:151-161`)"),
         EYES("in+20", "RN1: and it still rains 20 s after (the weather is permanent)"),
         w1_check()] + w2_checks(["CreatureEventAI"], HOLTZ)
    inn = Step("In", "One walks through the entrance trigger as a player: he lands inside Gilneas City and it rains on the open street (X1, RN1); the world proof (W1)", a, c)
    return finish(setup, [inn])


add("gc-entrance", "_dungeon", "Gilneas City: the entrance trigger takes a player in and it rains, the world proof (W1, RN1, X1)", entrance_card(), 60, "both",
    header=["Measures W1, RN1 and X1 (SHEET 1.4, 1.5, 1.12). One walks through areatrigger 5014 as a player; the `.gps` names the map he landed on; "
            "two shots (8 s and 20 s after the walk in) face the open street and a person judges that it rains (trt's wire has no SMSG_WEATHER line: the E class of "
            "SHEET 3). C++: `OnPlayerEnter` sets rain grade 2; rows: the MAP_ENTER script 815001 under condition 43001. " + SHARED, D_TXT],
    timeout=120)


# ================================================================ the four district bosses (HZ, SU, BO, GS)
def district_card(nm, guid, entry, classes, aggro, death, spells, hold, text_pull, rehop=False, evasion=None, kill=True):
    kill_arg = (nm, "FALLBACK, setup: what stands beside %s dies by a GM hit; %s stays" % (nm, nm), True, 10) if kill else None
    setup = gc_setup("a new Gilneas City instance; the world proof (W1, W2) is taken at %s's spawn" % nm,
                     boss=(guid, entry, nm), classes=classes, kill=kill_arg)
    acts = []
    if rehop:
        acts += [say(".go creature %d" % guid, "FALLBACK, a hop to his live spot (he patrols: `.go creature` lands on it)"), w(2)]
    acts += engage_here(nm, entry) + hold_marks(4, hold - 4)
    ry, y, rs, snd = aggro
    c = [prem_att(entry, nm)] + yell_checks(ry, y, rs, snd, nm)
    for (rid, spell, p0, span, anyl, src) in spells:
        c.append(TS(att(entry), spell, entry, p0, span,
                    "%s: %s casts %d in a+%g..a+%g (%s)" % (rid, nm, spell, p0, p0 + span, src), any_=anyl))
    pull = Step("Pull", text_pull, acts, c)
    steps = [pull]
    if evasion:
        rid, spell = evasion
        a = push_to(nm, entry, 48, 55, "h0", "h") + [w(3.5), mark("he")]
        steps.append(Step("Evasion", "%s is taken to 48 %% by one GM hit and casts Evasion (%s)" % (nm, rid),
                          a, [E("%d by %d" % (spell, entry), after="h0", before="he", mn=1,
                                quote="%s: Evasion %d at 45-55 %% (base EventAI 2200031, the same on both worlds) after the push to 48 %%" % (rid, spell))]))
    rdy, dy, rds, dsnd = death
    a = boss_kill(nm, entry)
    c = yell_checks(rdy, dy, rds, dsnd, nm, after="dk", before="de")
    steps.append(Step("Death", "%s dies to a GM hit (FALLBACK) and says his death line" % nm, a, c))
    return finish(setup, steps)


def hdr(measures, extra=""):
    return [measures + " " + SHARED + extra, D_TXT]


add("gc-holtz", "Holtz", "Gilneas City: Matthias Holtz, his aggro and death lines with their sounds, and his two spells (W1, W2, HZ1-HZ5)",
    district_card(HOLTZ, G_HOLTZ, 61419, ["CreatureEventAI"],
                  ("HZ1", "This district is currently on lockdown!", "HZ2", 60384),
                  ("HZ3", "Foolish interloper, you do not belong here...", "HZ4", 60385),
                  [("HZ5", 13608, 1, 5, None, "list 180167 at 2 s, base EventAI on both worlds"),
                   ("HZ5", 8413, 3, 5, None, "list 180167 at 4 s, base EventAI on both worlds")],
                  9, "One stands at Holtz's spawn as a player and he fights: the aggro line and its sound, 13608 and 8413"),
    90, "both",
    header=hdr("Measures HZ1-HZ5 (SHEET 1.6): the pull at the spawn (`.go creature`, GM on, then `.gm off` there), the aggro yell and sound 60384 once "
               "each, 13608 and 8413 inside their windows; then a gated GM kill and the death line and sound 60385 once each. Not carded: HZ6 "
               "(Multi-Shot at 5-30 yd: One fights at melee range)."),
    timeout=200)

add("gc-sutherland", "Sutherland", "Gilneas City: Judge Sutherland, his lines and sounds, list 180169 under either AI (W1, W2, SU1-SU6)",
    district_card(SUTHERLAND, G_SUTHERLAND, 61421, ["AggressorAI", "CreatureEventAI"],
                  ("SU1", "Order must be maintained!", "SU2", 60382),
                  ("SU3", "I will not let Gilneas fall to madness, not while I...", "SU4", 60383),
                  [("SU5", 8402, 0, 7, None, "list 180169 from the attack start (a+0 is the anchor line itself: no cast comes before it), under AggressorAI (C++) and CreatureEventAI (rows), D8"),
                   ("SU5", 10945, 3, 9, ["6060 by 61421"], "list 180169 at 4 s: 10945 or 6060, under either AI (D8)")],
                  13, "One stands at Sutherland's spawn as a player and he fights: the aggro line and its sound, 8402 and 10945 or 6060", kill=False),
    90, "both",
    header=hdr("Measures SU1-SU6 (SHEET 1.6): as gc-holtz for Sutherland; the AI class is recorded by W2 (SU6: AggressorAI where the package is "
               "not on the world, CreatureEventAI where it is: D8, both run list 180169, so the windows are equal)."),
    timeout=200)

add("gc-blackcowl", "Blackcowl", "Gilneas City: Dustivan Blackcowl, his lines and sounds, Gouge, Evasion and the list (W1, W2, BO1-BO6)",
    district_card(BLACKCOWL, G_BLACKCOWL, 61422, ["CreatureEventAI"],
                  ("BO1", "I hunt from the shadows, these streets have been cleared by my hand!", "BO2", 60391),
                  ("BO3", "This was not meant to be...", "BO4", 60392),
                  # Round 1 (SHEET 9.2 G1): Rend 11574 (list 180170 at 1 s / 8 s) was never cast in 15 s on C++ i1; base data, not read
                  [("BO5", 12540, 1, 5, None, "Gouge at 2-3 s (EventAI 2200032), base on both worlds"),
                   ("BO5", 15583, 4, 5, None, "list 180170 at 5 s, base EventAI")],
                  10, "One stands at Blackcowl's live spot as a player and he fights: the aggro line and its sound, 12540 and 15583",
                  rehop=True, evasion=("BO6", 5277)),
    100, "both",
    header=hdr("Measures BO1-BO6 (SHEET 1.6). Blackcowl patrols (BO7 is not read): `.go creature` lands on his live spot, a second hop right before "
               "the pull, and the FALLBACK GM hit pulls him if he walks off before the walk-in does. A sized GM hit takes him to 48 % and Evasion "
               "5277 is read (45-55 % window); then the gated kill and his death line and sound."),
    timeout=220)

add("gc-greystone", "Greystone", "Gilneas City: Marshal Magnus Greystone, his lines and sounds, list 180171 under either AI (W1, W2, GS1-GS6)",
    district_card(GREYSTONE, G_GREYSTONE, 61423, ["AggressorAI", "CreatureEventAI"],
                  ("GS1", "I have served as Marshal throughout all of the orcish incursions. You will not put an end to Gilneas.", "GS2", 60386),
                  ("GS3", "The brave defenders of this city... will not let you put it to ruin, outsider!", "GS4", 60387),
                  [("GS5", 8380, 0, 3, None, "list 180171 from the attack start (a+0 is the anchor line itself: no cast comes before it), under either AI (D8)"),
                   ("GS5", 11605, 1, 4, None, "list 180171 at 2 s, under either AI (D8)"),
                   ("GS5", 17142, 3, 5, None, "list 180171 at 4 s, under either AI (D8)")],
                  9, "One stands at Greystone's live spot as a player and he fights: the aggro line and its sound, 8380, 11605 and 17142",
                  rehop=True),
    90, "both",
    header=hdr("Measures GS1-GS6 (SHEET 1.6). Greystone patrols (GS7 is not read): `.go creature` lands on his live spot, a second hop right "
               "before the pull; three Greymane Footmen stand by his spawn (the Setup kills what stands near). The AI class is recorded by W2 (GS6, D8)."),
    timeout=200)


# ================================================================ gc-greymanes (KN1, KN2, NB1, NB2)
KNIGHT_NEXT = ("-1198.5", "2639.2", "183.48")  # the Knight nearest to 2576039, r87 i1 wire (SHEET 9.2 G2); z on the floor + 0.25
def greymanes_card():
    setup = gc_setup("a new Gilneas City instance; the world proof (W1, W2) is taken at a Greymane Knight's spawn",
                     boss=(G_KNIGHT, 61365, KNIGHT), classes=["greymane_knightAI", "CreatureEventAI"],
                     kill=(KNIGHT, "FALLBACK, setup: what stands beside the knight dies by a GM hit; the knights of the name stay", True, 12),
                     # Round 1 (SHEET 9.2 G2): the next Knight stands 11.5 yd off (-1198.5 2639.2) and joined the pull 1.5 s later (r87 i1):
                     # he dies by a GM hit at his own spot first, then One hops back to the pulled Knight's spawn.
                     extra=[say(".go xyz %s %s %s 815" % KNIGHT_NEXT, "FALLBACK, setup: the next Greymane Knight's spawn, 11.5 yd from the pulled one"), w(3)] +
                           kill_named(KNIGHT, 61365, hold=1) +
                           [say(".go creature %d" % G_KNIGHT, "FALLBACK, setup: back to the pulled Knight's spawn"), w(4)])
    a = engage_here(KNIGHT, 61365) + [w(23), mark("ke")] + kill_named(KNIGHT, 61365, hold=2)
    c = [prem_att(61365, KNIGHT),
         E(att(61365), after="p", before="ke", mn=1, mx=1, per_caster=True, premise=True,
           quote="one Greymane Knight fights One until the kill (counted by caster): a second knight joining would double the counts; otherwise cannot judge"),
         TS(att(61365), 18368, 61365, 0, 3, "KN1: the Knight's Strike 18368 at 1 s (C++ `inst:268-274`, rows 6136501)"),
         E("start 18368 by 61365", after="p", anchor=att(61365), plus=0, within=13, mn=2, mx=2,
           quote="KN1: and every 10 s from one source: two cast starts in a..a+13, a+1 and a+11 (a cast writes `start` and `spell`: the starts are counted; list 180150 is not run on either world, B63)"),
         TS(att(61365), 853, 61365, 11, 11, "KN2: Hammer of Justice 853 at 12-20 s (C++ `inst:277-285`, rows 6136502; the target is not read, D2)")]
    knight = Step("Knight", "One stands at a Greymane Knight's spawn as a player and he fights: Strike twice and Hammer of Justice (KN1, KN2); then he dies to a GM hit", a, c)
    a = gm_on() + [mark("bh2"), say(".go creature %d" % G_NOBLE, "FALLBACK, setup: the Noble's spawn"), w(5)] + lab_proof(NOBLE, "2") + \
        kill_around(NOBLE, "FALLBACK, setup: what stands beside the noble dies by a GM hit; the nobles of the name stay", True, 12) + \
        engage_here(NOBLE, 61390, "p2", "a2") + [w(21), mark("ne")] + kill_named(NOBLE, 61390, hold=2)
    c = [E("seen 61390 hp", after="bh2", within=25, mn=1, premise=True,
           quote="the wire's first look at the Noble at his spawn; otherwise cannot judge")] + \
        w2_checks(["greymane_nobleAI", "CreatureEventAI"], NOBLE, "2") + [
        prem_att(61390, NOBLE, "p2", "a2"),
        E(att(61390), after="p2", before="ne", mn=1, mx=1, per_caster=True, premise=True,
          quote="one Greymane Noble fights One until the kill (counted by caster): a second noble joining would double the counts; otherwise cannot judge"),
        TS(att(61390), 10945, 61390, 1, 4, "NB1: the Noble's Mind Blast 10945 at 2 s (C++ `inst:318-324`, rows 6139001)", since="p2"),
        E("start 10945 by 61390", after="p2", anchor=att(61390), plus=0, within=17, mn=2, mx=2,
          quote="NB1: and every 9 s from one source: two cast starts in a2..a2+17, a2+2 and a2+11 (a Mind Flay channel can hold the second to a2+14; the third is a2+20 at the earliest; list 180154 is not run, B63)"),
        TS(att(61390), 17312, 61390, 9, 11, "NB2: Mind Flay 17312 at 10-18 s at a random player, One (C++ `inst:327-335`, rows 6139002)", since="p2")]
    noble = Step("Noble", "One stands at a Greymane Noble's spawn as a player and he fights: Mind Blast twice and Mind Flay (NB1, NB2); then he dies to a GM hit", a, c)
    return finish(setup, [knight, noble])


add("gc-greymanes", "Greymanes", "Gilneas City: the Greymane Knight and Noble, Strike, Hammer of Justice, Mind Blast and Mind Flay (W1, W2, KN1, KN2, NB1, NB2)",
    greymanes_card(), 120, "both",
    header=hdr("Measures KN1, KN2, NB1 and NB2 (SHEET 1.7). Knight and Noble each have 17-20 spawns: the pick is the nearest after the hop to the "
               "named spawn; the Setup kills what stands within 11 yd. Strike and Mind Blast are `mn 2 mx 2` (one source: the C++ forces the "
               "cast, the rows repeat it, list 0, B63); the counted line is the cast start (`start X by Y`, one per cast), Mind Blast's window is 17 s (a Mind Flay channel can hold the second), and one attacker of each entry is a premise. Not carded: KN3 (the Hammer's target with a second attacker, D2), KN4 and NB3 (a 25 % say rule "
               "cannot be proven absent by one fight)."),
    timeout=260)


# ================================================================ gc-genn (GN1-GN11, GN13)
def genn_card():
    setup = gc_setup("a new Gilneas City instance; the world proof (W1, W2) is taken at Genn Greymane's spawn on the tower top",
                     boss=(G_GENN, 61418, GENN), classes=["genn_greymaneAI", "CreatureEventAI"],
                     kill=(GENN, "FALLBACK, setup: what stands near the tower top dies by a GM hit; Genn stays", True, 10))
    a = engage_here(GENN, 61418) + hold_marks(4, 8)
    c = [prem_att(61418, GENN)] + yell_checks("GN1", "My family has held power in Gilneas for countless generations. You will not change fate.", "GN2", 60388, GENN) + [
        TS(att(61418), 11711, 61418, 0, 3, "GN3: Curse of Agony 11711 at 1 s at a random player (C++ `inst:216-226`, rows 6141805)"),
        TS(att(61418), 21551, 61418, 1, 3, "GN4: Mortal Strike 21551 at 2 s (C++ `inst:207-214`, rows 6141804)"),
        TS(att(61418), 17620, 61418, 3, 4, "GN5: Drain Life 17620 at 4 s, a 5 s channel (C++ `inst:198-205`, rows 6141803)"),
        E("start 21551 by 61418", after="p", anchor=att(61418), plus=0, within=12, mn=1, mx=1,
          quote="GN6: one source: a single Mortal Strike cast start in the first 12 s (list 180166 is not run beside the rules, B63; the next is 17-20 s on)")]
    pull = Step("Pull", "One stands at Genn's spawn as a player and he fights: the aggro line and its sound, Curse of Agony, Mortal Strike and Drain Life (GN1-GN6)", a, c)
    a = push_to(GENN, 61418, 46, 50, "h0", "h") + [w(3.5), mark("he")]
    c = [E("Our nation stands strong!", "chat", after="h0", before="he", mn=1, mx=1,
           quote="GN7: under 50 % he says it once (C++ `inst:228-232`, rows 6141806 TALK 81055); the same line is not said again before the Death step"),
         E("sound 2d 60389", after="h0", before="he", mn=1, mx=1,
           quote="GN13: and plays the half line's own sound 60389 once"),
         E("22678 by 61418", after="h0", before="he", mn=1,
           quote="GN8: then Fear 22678 at a random player; the push is outside his Drain Life channel (a+4..a+9), so the Fear is cast on a C++ build with or without GC2 (D1: GC2 casts it with CF_INTERRUPT_PREVIOUS and retries)"),
         F("21551 by 61418", after="h0", before="he",
           quote="GN6: still one Mortal Strike source: the second is 17-20 s after the first, not inside this window")]
    half = Step("Half", "Genn is taken to 46 % by one GM hit: the half line and its sound, then Fear (GN7, GN8, GN13)", a, c)
    a = boss_kill(GENN, 61418)
    c = yell_checks("GN9", "It... it was pointless after all... This cannot be the way I fall...", "GN10", 60390, GENN, after="dk", before="de") + [
        F("Our nation stands strong!", "chat", after="dk", before="de",
          quote="GN7/GN11: the half line is not said a second time (the base 50 % rule 899705 is dead on C++ and deleted on rows, D9)"),
        F("sound 2d 60389", after="dk", before="de", quote="GN11: nor its sound")]
    death = Step("Death", "Genn dies to a GM hit (FALLBACK) and says his death line (GN9, GN10, GN11)", a, c)
    return finish(setup, [pull, half, death])


add("gc-genn", "Genn", "Gilneas City: Genn Greymane, his lines, Curse of Agony, Mortal Strike, Drain Life, the half line and Fear (W1, W2, GN1-GN11, GN13)",
    genn_card(), 130, "both",
    header=hdr("Measures GN1-GN11 and GN13 (SHEET 1.8). The Half push is a single sized GM hit 12 s after the pull, after his first Drain Life "
               "(a 5 s channel from a+4, the lab’s section 6) and well before the second, so the C++ Fear (refused inside a channel before GC2, D1) is read as "
               "cast on either build. The mx 1 of the half line is split over the Half and Death steps (a window never leaves its step). Not carded: GN12 (an evade "
               "under 50 % and a second fight; both re-arm by construction)."),
    timeout=280)


# ================================================================ the Harlows (gc-harlow, gc-harlow-reset)
def harlow_pull(mk="p", ma="a", mm="am"):
    """The pull at the midpoint (GM on at the hop, then GM off): Celia first, then Mortimer (each its own FALLBACK hit)."""
    return [say(MIDPOINT, "FALLBACK, setup: the midpoint between the Harlows (4.9 yd from each; the one computed point, said)"), w(4), mark(mk)] + \
        player() + [pick_alive(CELIA), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(61263), 10, after=mk), mark(ma), MELEE_OFF, pick_alive(MORT), w(0.5)] + pull_loops() + \
        [wait_for("wire", att(61264), 10, after=mk), mark(mm), pick_alive(CELIA), w(0.5)]


def harlow_setup(chest):
    chk = [E("go+ 2020027", after="bh", within=12, mn=1, mx=1,
             quote="CH1: the Harlow Family Chest stands from the load (spawntimesecs 604800): one object line at the hop to Celia")] if chest else []
    return gc_setup("a new Gilneas City instance; the world proof (W1, W2) is taken at Celia's spawn",
                    boss=(G_CELIA, 61263, CELIA), classes=["boss_celiaAI", "CreatureEventAI"], also_seen=[(61264, MORT)], checks=chk)


def harlow_card():
    setup = harlow_setup(True)
    a = harlow_pull() + [w(4), mark("ym"), w(14), mark("pe")]
    c = [prem_att(61263, CELIA, "p", "a"), prem_att(61264, MORT, "p", "am")] + \
        yell_checks("HA1", "Mortimer, it would appear we have someone here to interrupt our plans!", "HA2", 60400, CELIA, after="p", before="ym") + [
        E("You will not take what is mine!", "chat", after="p", before="ym", mn=1, mx=1,
          quote="MO1: Mortimer yells it once (C++ `MonsterYell(30138)`, rows 6126408 TALK; no sound in the base, D3)"),
        TS(att(61263), 11671, 61263, 5, 5, "HA3: Corruption 11671 at 6 s (C++ `celia:75-83`, rows 6126309)"),
        TS(att(61263), 25309, 61263, 7, 6, "HA4: Immolate 25309 at 8 s (C++ `celia:55-63`, rows 6126307)"),
        TS(att(61263), 2767, 61263, 10, 5, "HA5: Shadow Word: Pain 2767 at 11 s (C++ `celia:65-73`, rows 6126308)"),
        TS(att(61264), 2495, 61264, 8, 5, "MO3: Holy Strike 2495 at 9 s (C++ `mort`, rows 6126405)"),
        TS(att(61264), 20924, 61264, 11, 5, "MO4: Consecration 20924 at 12 s (C++ `mort`, rows 6126406)")]
    pull = Step("Pull", "One stands between the Harlows as a player and both fight: the aggro lines, sound 60400, Corruption, Immolate, Shadow Word: Pain, Holy Strike and Consecration (HA1-HA5, MO1, MO3, MO4)", a, c)
    a = push_to(CELIA, 61263, 45, 50, "hc0", "hc") + [stamp("trtHC")] + push_to(MORT, 61264, 45, 50, "hm0", "hm") + [stamp("trtHM"),
        hold_until("trtHC", 5), mark("hc5"), hold_until("trtHM", 5), mark("hm5"),
        hold_until("trtHC", 22), mark("hc22"), hold_until("trtHM", 22), mark("hm22"),
        hold_until("trtHC", 30.5), mark("hc30"), hold_until("trtHM", 30.5), mark("hm30")] + \
        npc_info(CELIA, "c") + npc_info(MORT, "m")
    c = [E("DisplayID: 8249 ", "chat", after="nic", before="nxc", mn=1,
           quote="HA6: under 50 % Celia is the dragonkin (display 8249; C++ `celia:36-41`, rows 6126305 MORPH); the shape holds from the push on"),
         F("25309 by 61263", any_=["2767 by 61263", "11671 by 61263"], after="hc5", before="hc30",
           quote="HA7: under 50 % her phase-0 spells stop (D5: the switch is up to 1.5 s late, the window opens at +5)"),
         F("13021 by 61263", after="hc0", before="hc22", quote="HA8: Blast Wave is not cast before 25 s under 50 % (C++ `celia:43-51`, rows 6126310 initial 25 s)"),
         E("13021 by 61263", after="hc22", before="hc30", mn=1, quote="HA8: and is cast 25 s after she crossed (D5: up to 1.5 s late)"),
         E("DisplayID: 143 ", "chat", after="nim", before="nxm", mn=1,
           quote="MO5: under 50 % Mortimer is the dragonkin (display 143; rows 6126403 MORPH)"),
         F("2495 by 61264", any_=["20924 by 61264"], after="hm5", before="hm30",
           quote="MO6: under 50 % his phase-0 spells stop (D5: the window opens at +5)"),
         F("13021 by 61264", after="hm0", before="hm22", quote="MO7: his Blast Wave is not cast before 25 s under 50 % (rows 6126407)"),
         E("13021 by 61264", after="hm22", before="hm30", mn=1, quote="MO7: and is cast 25 s after he crossed (D5)")]
    half = Step("Half", "Both Harlows are taken to 45 % by one GM hit each: the dragonkin shapes, the phase-0 spells stop, Blast Wave comes at 25 s (HA6-HA8, MO5-MO7)", a, c)
    a = [mark("dk")] + kill_named(MORT, 61264, hold=1) + kill_named(CELIA, 61263, hold=5) + [w(5), mark("de")]
    c = yell_checks("HA9", "All of our progress, our influence... What a pointless end...", "HA10", 60399, CELIA, after="dk", before="de") + [
        E("Father...", "chat", after="dk", before="de", mn=1, mx=1,
          quote="MO8: Mortimer's death yell, once (C++ `MonsterYell(30139)`, rows 6126409; no sound in the base, D3)"),
        F("go+ 2020027", after="dk", before="de",
          quote="CH2: Celia's death does not spawn the chest a second time (it stands from the load: the C++ with GC2 does nothing to it on her death, the rows' RESPAWN_GO is a no-op while it stands, `ScriptCommands.cpp:439-440`)")]
    death = Step("Death", "Mortimer, then Celia, die to a GM hit (FALLBACK): their death lines, and the chest is not spawned again (HA9, HA10, MO8, CH2)", a, c)
    return finish(setup, [pull, half, death])


add("gc-harlow", "Harlow", "Gilneas City: the Harlows Celia and Mortimer, their lines, spells, dragonkin shapes, Blast Wave and the chest (W1, W2, CH1, CH2, HA1-HA10, MO1, MO3-MO8)",
    harlow_card(), 170, "both",
    header=hdr("Measures CH1, CH2, HA1-HA10, MO1 and MO3-MO8 (SHEET 1.9, 1.10). No link between them: the pull is at their midpoint, 4.9 yd from each "
               "(the 5 yd aggro floor takes both); each has its own FALLBACK hit. Both pushed to 45 %: spells stop, Blast Wave 25 s on (D5 windows); "
               "the `.npc info` display reads follow the windows (the shape holds until an evade). Windows of the chest are split: one object "
               "line at the Setup hop (mx 1), none in the Death step. Not carded: HA14 (no heal in reach), MO2 and MO9 (30138 / 30139 carry no sound "
               "in the base, D3), CH3 (a 1000 h timer, U), CH4 (base loot)."),
    timeout=340)


def harlow_reset_card():
    setup = harlow_setup(False)
    a = harlow_pull() + [w(3)] + push_to(CELIA, 61263, 45, 50, "hc0", "hc") + [stamp("trtHC")] + push_to(MORT, 61264, 45, 50, "hm0", "hm") + npc_info(CELIA, "c") + npc_info(MORT, "m") + [
        hold_until("trtHC", 6)]
    c = [prem_att(61263, CELIA, "p", "a"), prem_att(61264, MORT, "p", "am"),
         E("DisplayID: 8249 ", "chat", after="nic", before="nxc", mn=1, premise=True,
           quote="the shape this step is about: Celia is the dragonkin under 50 % before the evade (HA6); otherwise the reset cannot be judged"),
         E("DisplayID: 143 ", "chat", after="nim", before="nxm", mn=1, premise=True,
           quote="and Mortimer is the dragonkin under 50 % before the evade (MO5): MO10 reads a change back; otherwise it cannot be judged")]
    half = Step("Half", "Both Harlows are pulled and taken to 45 %: both are the dragonkin", a, c)
    a = [mark("ev"), say(".gm on", "FALLBACK, the evade: both drop One and go home"), w(12)] + npc_info(CELIA, "c2") + npc_info(MORT, "m2") + [
        mark("cr"), hp_read("celia", CELIA, 14899), w(1), mark("cre"), mark("mr"), hp_read("mort", MORT, 16899), w(1), mark("mre"), clear_target()]
    c = [E("DisplayID: 19140 ", "chat", after="nic2", before="nxc2", mn=1,
           quote="HA11: after an evade Celia has her native display 19140 again (C++ `Reset` SetDisplayId(native), rows 6126304 EVADE MORPH 0)"),
         E("DisplayID: 19160 ", "chat", after="nim2", before="nxm2", mn=1,
           quote="MO10: after an evade Mortimer has his native display 19160 (rows 6126402)"),
         E("celia=14899/14899", "lua", any_=["celia=100/100"], after="cr", before="cre", mn=1,
           quote="HA12: after an evade Celia is at full health (the core); the client reads points or a percent"),
         E("mort=16899/16899", "lua", any_=["mort=100/100"], after="mr", before="mre", mn=1,
           quote="MO11: and Mortimer too")]
    evade = Step("Evade", "GM on: both drop One and go home; 12 s later their displays are native and their health is full (HA11, HA12, MO10, MO11)", a, c)
    a = [say(MIDPOINT, "FALLBACK, setup: back to the midpoint"), w(4), mark("p2")] + player() + [pick_alive(CELIA), w(0.5), FACE, MELEE_ON] + pull_loops() + [
        wait_for("wire", att(61263), 10, after="p2"), mark("a2"), MELEE_OFF, w(15)] + kill_named(MORT, 61264, hold=1) + kill_named(CELIA, 61263, hold=2)
    c = [prem_att(61263, CELIA, "p2", "a2"),
         TS(att(61263), 11671, 61263, 5, 5, "HA13: a new fight starts over 50 %: Corruption 11671 at 6 s again (phase 0; C++ `Reset` re-arms, rows EVADE SET_PHASE 0)", since="p2"),
         F("13021 by 61263", after="p2", anchor=att(61263), plus=0, within=14,
           quote="HA13: and no Blast Wave before 25 s under 50 % (its timer is re-armed, not carried)")]
    again = Step("Again", "One pulls Celia again at the midpoint: phase-0 spells, no early Blast Wave (HA13); then both die to a GM hit", a, c)
    return finish(setup, [half, evade, again])


add("gc-harlow-reset", "Harlow", "Gilneas City: the Harlows after an evade, native displays, full health and a new fight over 50 % (W1, W2, HA11-HA13, MO10, MO11)",
    harlow_reset_card(), 150, "both",
    header=hdr("Measures HA11-HA13, MO10 and MO11 (SHEET 1.9). Pull at the midpoint, both pushed to 45 % (both dragonkin shapes are premises), "
               "`.gm on` makes both evade; 12 s later the display reads (`.npc info`) and the health reads (Lua: points, or percent where the client "
               "shows that) are native and full; then a new fight over 50 %: Corruption at 6 s, no Blast Wave in 14 s."),
    timeout=300)


# ================================================================ gc-reload (L1, L2, RN3, X1, X2)
WITNESS = 5015087  # Gilneas City Customs (entry 2020012, type 5, DB state 1), 39.6 yd from the landing: the unload's witness


def reload_card():
    setup = gc_setup("a new Gilneas City instance; the world proof (W1) is taken and its digit recorded; Holtz dies to a GM hit",
                     boss=(G_HOLTZ, 61419, HOLTZ), classes=["CreatureEventAI"], idwatch=True,
                     extra=kill_named(HOLTZ, 61419, hold=3) + [lua("ClearTarget() TargetByName('Matthias Holtz', true) return 'asked'"), w(1), mark("e0"),
                                                                lua(HOLTZ_READ), w(1), mark("e1"), clear_target(),
                                                                say(".go object %d" % WITNESS, "FALLBACK, setup: the Gilneas City Customs plaque, the unload's witness"), w(3),
                                                                say(".gobject toggle %d" % WITNESS, "FALLBACK, setup: the plaque (type 5, DB state 1) goes to state 0; "
                                                                    "nothing saves it, so after an unload it comes back at 1"), w(1),
                                                                mark("rw"), say(".gobject info %d" % WITNESS, "FALLBACK, a GM read: the witness at state 0"),
                                                                wait_for("chat", "GO State: ", 20, after="rw"), w(0.5), mark("rwe")],
                     checks=[E("holtz=dead", "lua", after="e0", before="e1", mn=1, premise=True,
                               quote="L1: Holtz is dead before the load (his fight is gc-holtz's); otherwise cannot judge"),
                             E("GO State: 0", "chat", after="rw", before="rwe", mn=1, premise=True,
                               quote="the unload's witness: the Customs plaque %d stands at state 0 before One walks out; otherwise the load cannot be proven" % WITNESS)])
    a = gm_on() + [say(ENTRANCE, "FALLBACK, setup: back to the entrance landing"), w(5)] + player() + [
        walk_to(-1091.2, 2232.2, "a player's walk onto the exit trigger 5015 (-1091.2 2232.21, 10.4 yd from the landing)"),
        until("return not IsInInstance()", every=1, mx=20, mk="xo"), w(3), mark("gpo"), say(".gps", GPS),
        wait_for("chat", "X: ", 20, after="gpo"), w(0.5), mark("oe")]
    c = [E("Map: 0 (", "chat", after="xo", before="oe", mn=1,
           quote="X2: the exit trigger 5015 lands outside on map 0 (the `.gps` reply) ..."),
         E("X: -1089", "chat", any_=["X: -1090"], after="xo", before="oe", mn=1, quote="X2: ... at -1089.86 2231.4 (the `.gps` X)")]
    out = Step("Out", "One walks out through the exit trigger: he lands outside on map 0 (X2)", a, c)
    a = [w(25, "outside for the instance's unload delay (Instance.UnloadDelay 20000 ms on i2 / i3)"),
         walk_to(-1096.8, 2234.8, "a player's walk onto the entrance trigger 5014 (-1096.81 2234.77, 7.7 yd from the exit point)"),
         until("return IsInInstance()", every=1, mx=25, mk="in2"), stamp("trtIN2"),
         walk_to(RAIN_NORTH[0], RAIN_NORTH[1], "a player's walk 5 yd north: One faces the open street")] + zoom_out() + [
         hold_until("trtIN2", 3), mark("gp2"), say(".gps", GPS), wait_for("chat", "X: ", 20, after="gp2"), w(0.5), mark("gpe2"),
         hold_until("trtIN2", 8), shot("in2+8", "RN3: the shot 8 s after the walk in, facing the street"), w(1)]
    c = [E("Map: 815", "chat", after="gp2", before="gpe2", mn=1,
           quote="X1: the entrance trigger 5014 lands inside on map 815 (the `.gps` reply)"),
         EYES("in2+8", "RN3: after the load it rains again: rain falls in the shot 8 s after the walk in (a new map: `OnPlayerEnter` again, rows MAP_ENTER again)")]
    inn = Step("In", "after the unload delay One walks in through the entrance trigger as a player: he lands inside and it rains again (X1, RN3)", a, c)
    a = gm_on() + [say(".go object %d" % WITNESS, "FALLBACK, a GM read: the unload's witness"), w(4),
                   mark("rx"), say(".gobject info %d" % WITNESS, "FALLBACK, a GM read: the plaque after the load"),
                   wait_for("chat", "GO State: ", 20, after="rx"), w(0.5), mark("rxe"),
                   mark("rg"), say(".go creature %d" % G_HOLTZ, "FALLBACK, a GM read: Holtz's spawn, where his corpse or his absence is read"), w(5),
                   lua("ClearTarget() TargetByName('Matthias Holtz', true) return 'asked'"), w(1), mark("rd"), lua(HOLTZ_READ), w(1), mark("rde"),
                   clear_target(), ID_ARM, mark("dd"), say(".debug instancedata 0", "FALLBACK, a GM read: the store after the load"),
                   wait_for("chat", "Instance data 0 = ", 20, after="dd"), w(1), mark("ls"), lua(ID_SAME), w(1), mark("lse")]
    c = [E("GO State: 1", "chat", after="rx", before="rxe", mn=1, premise=True,
           quote="the instance was unloaded and loaded again: the plaque, at 0 before the walk out, stands at its DB state 1; otherwise the load "
                 "is not proven and L1 / L2 cannot be judged"),
         E("holtz=dead", "lua", any_=["holtz=none"], after="rd", before="rde", mn=1,
           quote="L1: after the load Holtz is still dead (a corpse) or not spawned (the core's saved respawn time, 604800 s); alive is the defect"),
         E("Instance data 0 = 0", "chat", any_=["Instance data 0 = 1"], after="dd", within=22, mn=1,
           quote="L2: the store after the load: slot 0 is 0 on a C++ world (nothing saved) or 1 on a rows world (GenericInstanceData loads the W1 write)"),
         E("l2=same", "lua", after="ls", before="lse", mn=1,
           quote="L2: and it is the same digit as the Setup's W1 read: the load changed nothing (a different digit is a rows or module defect)")]
    reads = Step("Reads", "after the load (the plaque, toggled before, is back at 1) Holtz stays dead and the instance data is what it was (L1, L2)", a, c)
    return finish(setup, [out, inn, reads])


add("gc-reload", "_dungeon", "Gilneas City: a load across the exit and the entrance, the rain again, Holtz staying dead and the store (W1, L1, L2, RN3, X1, X2)",
    reload_card(), 150, "reload",
    header=["Measures W1, L1, L2, RN3, X1 and X2 (SHEET 1.5, 1.11, 1.12). Holtz dies to a GM hit and the Customs plaque 5015087 is toggled "
            "to state 0 as the unload's witness (back at 1 after the load proves the load); One leaves through 5015, waits out the unload "
            "delay and comes back through 5014; the `.gps` after each trigger names where he landed; a shot 8 s after the walk in is judged by a "
            "person (the rain again, RN3); Holtz is read dead or absent after the load; `.debug instancedata 0` is the same digit as the Setup's "
            "(0 on C++, 1 on rows). Run on i2 / i3 only (Instance.UnloadDelay 20000 ms; 1800000 on i1, w1, w2). " + SHARED, D_TXT],
    runs=("i2", "i3"), timeout=420)


# ================================================================ the four cards this set replaces, and main
RETIRED = [("_dungeon", "a10"), ("_dungeon", "a10-d6"), ("_dungeon", "a10c"), ("_dungeon", "a10i3")]


def retire():
    """The old cards' folders go (the git rm is part of the commit; here the folders are removed if still present)."""
    for (g, cid) in RETIRED:
        d = os.path.join(HERE, g, cid)
        if os.path.isdir(d):
            DIRTY.append(d)
            if not CHECK_ONLY:
                shutil.rmtree(d)


def main():
    seen = set()
    for c in CARDS:
        assert c.cid not in seen, c.cid
        seen.add(c.cid)
        write_card(c)
    retire()
    update_map(CARDS)
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("gc_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("gc_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
