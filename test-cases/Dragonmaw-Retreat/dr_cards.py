import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Dragonmaw-Retreat"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Dragonmaw Retreat"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Dragonmaw-Retreat/dr_cards.py"

CHECK_ONLY = "--check" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "dr_floor.tsv"), "test-cases/Dragonmaw-Retreat/dr_cards.py", check=CHECK_ONLY)
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz -3813.1 -3587.6 -48.1 0"  # map 0 (Wetlands), areatrigger 5344's target (SHEET 1.3)
UNBIND = ".instance unbind 816"
ENTRANCE = ".go xyz -6105.4 -3629.9 242.5 816"  # areatrigger 5343's landing, just inside (no door: SHEET 1.2, 1.3)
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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-dragonmaw-retreat loaded: i1, i2, w2) and on a rows world (the module "
            "not loaded, dragonmaw_retreat_as_rows.sql applied: i3, w1). The world picks the mode; the card neither cleans nor switches it. "
            "The Setup records the world: the instance store (W1: `.debug instancedata 0 1`, then `.debug instancedata 0` reads 0 on a C++ "
            "world, 1 on a rows world) and the AI class of Gowlfang (W2: `.npc aiinfo` says boss_gowlfangAI where the module "
            "runs, CreatureEventAI where it does not).",
    "reload": "ONE CARD, RUN TWICE, on i2 or i3 only (Instance.UnloadDelay 20000; 1800000 on i1, w1, w2): on a C++ "
              "world (mod-dragonmaw-retreat loaded) and on a rows world (the module not loaded, dragonmaw_retreat_as_rows.sql applied). The world "
              "picks the mode; the card neither cleans nor switches it. The Setup records the world (W1).",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Dragonmaw-Retreat/dr_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Dragonmaw-Retreat/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT["reload" if c.world == "reload" else "both"]):
        L.append(ln)
    for ln in wrap_comment("# ", "The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows "
                                 "defect (SHEET.md 8.2). A premise that fails is `nelze posoudit`, not red. A world whose lines of the five script-less "
                                 "bosses (Torkon, Garlok, Slagfist, Blackheart, Hollowblood) are silent does not carry the as_rows (D7, "
                                 "SHEET 1.18): a data fact of that world, not a module or rows defect."):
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
    L.append('family = "dr"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Dragonmaw Retreat"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-dragonmaw-retreat/",')
    L.append("]")
    L.append('dungeon = "Dragonmaw Retreat"')
    L.append("depends = [")
    for d in ["core:modules/mod-dragonmaw-retreat/", "rows:DragonmawRetreat", "trt:crates/trt/"]:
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
    L.append("map = 816")
    L.append("instanced = true")
    L.append('module = "mod-dragonmaw-retreat"')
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


def w1_acts(tag="1"):
    """W1, the world proof: write slot 0, read it back (0 on a C++ world: no SetData; 1 on a rows world: GenericInstanceData)."""
    acts = [say(".debug instancedata 0 1", "FALLBACK, setup: W1, the world proof (SHEET W1): write slot 0 ..."), w(2)]
    acts += [mark("w" + tag), say(".debug instancedata 0", "... and read it back: 0 on a C++ world (no SetData), 1 on a rows world (GenericInstanceData)"),
             wait_for("chat", "Instance data 0 = ", 20, after="w" + tag)]
    return acts


def w1_check(tag="1"):
    return E("Instance data 0 = 0", "chat", any_=["Instance data 0 = 1"], after="w" + tag, within=22, mn=1, premise=True,
             quote="W1: the instance's store answers (0: the C++ module keeps no data, 1: a rows world's GenericInstanceData); "
                   "neither, and the world cannot be judged")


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


# ================================================================ Dragonmaw Retreat: units and the card's Lua
# health_max: SHEET 1.1; a kill is `.damage <HP * 1.3, rounded up to 100> 1 585`
HP = {62057: 13981, 62056: 3394, 62066: 16788, 62067: 14811, 62071: 16710, 62069: 14899, 62068: 18761, 62070: 17891,
      62038: 15988, 62072: 19099, 62453: 3190, 62037: 19494}


def dmg_for(entry):
    return int(math.ceil(HP[entry] * 1.3 / 100.0)) * 100


GOWLFANG, BOGPAW, BROOD, TORKON, GARLOK = "Gowlfang", "Bogpaw Truthsay", "Cavernweb Broodmother", "Web Master Torkon", "Garlok Flamekeeper"
HALGAN, SLAGFIST, BLACKHEART, HOLLOW = "Halgan Redbrand", "Slagfist Destroyer", "Overlord Blackheart", "Elder Hollowblood"
SEARISTRASZ, ENCH, ZULUHED = "Searistrasz", "Dragonmaw Enchanter", "Zuluhed the Whacked"
G_GOWLFANG, G_BOGPAW, G_BROOD, G_TORKON, G_GARLOK = 2584734, 2584735, 2584915, 2584972, 2584836
G_HALGAN, G_SLAGFIST, G_BLACKHEART, G_HOLLOW = 2584748, 2584745, 2585059, 2585105
G_SEARISTRASZ, G_ZULUHED = 2584790, 2584835
ENCHANTERS = [2588795, 2588796, 2588799, 2588800, 2588798]  # the first five (SHEET 5.1)
SIXTH = 2588797  # 42 yd from Searistrasz's spawn: in view of the wire when it dies (SHEET EN4)
ALL_ENCH = ENCHANTERS + [SIXTH]
# the unload's witness (Opus review F8): gameobject 2816001, entry 3002965 (an instance-portal doodad, type 5, DB state 1, u0529:1562) at
# -6095.64 -3630.84 241.63, on the Front Exit trigger: never `.go object` onto it (that walks One out); read from the exit hop and the landing
WITNESS = 2816001
# spawn x, y, orientation (u0630): the stand of a boss that holds still is 3.5 yd in front of him (K7: One on the spawn itself leaves
# the core's back-out angle undefined)
SPAWN = {G_GOWLFANG: (-5964.98, -3626.33, 3.12), G_BROOD: (-6074.10, -3977.02, 2.90), G_TORKON: (-6292.16, -4069.22, 1.59),
         G_GARLOK: (-6293.57, -4095.59, 1.49), G_HALGAN: (-6594.90, -3991.17, 1.53), G_BLACKHEART: (-6305.66, -4316.22, 4.71),
         G_HOLLOW: (-6170.29, -4353.98, 0.18), G_ZULUHED: (-6104.23, -4102.83, 1.56)}
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
FALL_HOP = "FALLBACK, setup: %s (the dungeon has no door: nothing is passed); .go creature follows the live spot of a pathing unit"
TRASH_WHY = ("the card plays at one spot (a boss's spawn, reached by a hop); what stands within a few yards of it dies to a GM hit in the Setup "
             "where the card says so, the party is god, and no window reads an entry but the card's own")
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.quest add` takes the server's selection)")

# the card's Lua: the monster-say record (trtheard reads a line that can come just before a window), the quest log read, Two's party unit
LUA_DR = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end) end trtLog = '' return 'watch' end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtdb() for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == 'The Dragonmaw Brood' then "
    "local s = '' for j = 1, GetNumQuestLeaderBoards(i) do local t = GetQuestLogLeaderBoard(j, i) s = s .. tostring(t) .. ' ; ' end "
    "return 'db ' .. s end end return 'db absent' end "
    "function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
    "return 'helpers'")


def heard(text, mk="hr"):
    """A line that can come just before its window opens is read again from the monster-say record (SHEET 5.1)."""
    return [mark(mk), lua("return 'heard=' .. (trtheard('%s') and 1 or 0)" % text.replace("'", "\\'")), w(1)]


def heard_check(text, mk="hr"):
    return E("heard=1", "lua", after=mk, within=3, mn=1,
             quote="and the line is in the monster-say record too (%s): a line racing the mark is still heard" % text)


def stand_of(guid):
    x, y, o = SPAWN[guid]
    return walk_to(round(x + 3.5 * math.cos(o), 1), round(y + 3.5 * math.sin(o), 1),
                   "a player's stand 3.5 yd in front of the boss on his facing (SHEET 7, K7: a hop puts One on the spawn itself, where the "
                   "core's back-out angle is undefined); a block is a warning, not a stop")


def gps_probe(mk):
    """Opus review F2: a chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps`
    read before the window's end mark puts one there (its reply lands in chat), so the silence is read."""
    return [mark(mk), say(".gps", GPS), wait_for("chat", "X: ", 20, after=mk), w(0.5)]


def back_off(name, c="a player's step back from the unit (B345: a hop puts One on its spot; a pull from inside the model leaves the core's back-out angle undefined)"):
    """Opus review F4: One steps 4 yd back from a unit he was hopped onto (a pathing boss or an Enchanter, where no fixed stand exists)."""
    return [pick(name, every=0.5, mx=16), A({"step_back": 4}, c), w(1)]


def read_count(mk, n, within=22):
    """`.debug instancedata 2` waited for: the reply says `Instance data 2 = <n>`."""
    return [mark(mk), say(".debug instancedata 2", "FALLBACK, a GM read: the Enchanter count (slot 2) on both sides"),
            wait_for("chat", "Instance data 2 = ", 20, after=mk)]


def dr_setup(text, boss=None, also_seen=(), kill=None, pre_out=(), post_unbind=(), pre=(), extra=(), checks=(), stand=None, seen_within=None,
             back=False):
    """Setup, a control step. GM and god on, the Lua helpers, `pre_out` (before the unbind), out, unbound from outside, `post_unbind`, a new
    instance by the entrance hop (5343's landing; no door), W1 (the instance store), the hop to Gowlfang's spawn and W2 (`.npc aiinfo`:
    the module's class), `pre`, then the hop to the card's unit `boss` = (guid, entry, name) with its `seen` premise, `kill` = (keep, why,
    near, ticks) the neighbours, `stand` the boss's guid (a walk to the stand), `extra`. Ends with GM on."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1),
            lua(LUA_DR, "the card's Lua helpers: the monster-say record, the quest log read, Two's party unit by name"),
            lua("return trtwatch()")]
    acts += list(pre_out)
    a, chk = new_instance("")
    acts += a
    acts += list(post_unbind)
    acts += [say(ENTRANCE, FALL_HOP % "the entrance landing, 5343's target"), w(8)]
    acts += w1_acts("1")
    chk.append(w1_check())
    acts += [say(".go creature %d" % G_GOWLFANG, FALL_HOP % "Gowlfang's spawn (W2 is read at him)"), w(5)]
    seen_end = {"within": seen_within} if seen_within else {"before": "su"}  # F6: to the Setup's end (the hops before can take minutes)
    chk.append(E("seen 62057 hp", after="in", mn=1, premise=True, **seen_end,
                 quote="a new instance: the wire's first look at Gowlfang at his spawn; otherwise cannot judge"))
    acts += lab_proof(GOWLFANG)
    chk += w2_checks(["boss_gowlfangAI", "CreatureEventAI"], GOWLFANG)
    for e2, n2 in also_seen:
        chk.append(E("seen %d hp" % e2, after="in", mn=1, premise=True, **seen_end,
                     quote="a new instance: the wire's first look at %s beside Gowlfang; otherwise cannot judge" % n2))
    acts += list(pre)
    if boss:
        bguid, bentry, bname = boss
        acts += [say(".go creature %d" % bguid, FALL_HOP % ("%s's spawn" % bname)), w(5)]
        chk.append(E("seen %d hp" % bentry, after="in", mn=1, premise=True, **seen_end,
                     quote="a new instance: the wire's first look at %s at his spawn; otherwise cannot judge" % bname))
    if kill:
        acts += kill_around(*kill)
    if stand:
        acts += [stand_of(stand), w(2)]
    elif back and boss:
        acts += back_off(boss[2])
    acts += list(extra)
    acts += [mark("su")]
    chk += list(checks)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


D_TXT = ("Expected reds: none on the C++ world with the module and the as_rows, none on the rows world. D7: on a C++ world that does not carry "
         "dragonmaw_retreat_as_rows.sql the line checks of Torkon, Garlok, Slagfist, Blackheart and Hollowblood are red (a data fact of that world: "
         "the base text ids are negative and the core says nothing); the lab’s section 6 point 1 says all five worlds carry it today. D1 (the half-health "
         "boundary 50.0 against 49) is outside the 45 % pushes; D8 (random targets) is equal with One alone.")
SHARED = ("Setup records the world: the unbind answered from outside (a new instance), W1 (`Instance data 0 = [01]`), W2 (Gowlfang's AI class: "
          "boss_gowlfangAI where the module runs, CreatureEventAI where it does not) and the card's `seen` premises. A failed premise is "
          "`nelze posoudit`, not red. One stops his swing after the pull (the bosses are level 26-32 against his 60): the windows are read "
          "on a living boss, and each boss ends by a gated GM kill.")


def hdr(measures, extra=""):
    return [measures + " " + SHARED + extra, D_TXT]


# ================================================================ the one-boss card
def boss_card(name, guid, entry, aggro, spells, half=None, half_spell=None, death=None, kill=None, stand=True, d7=False, what="",
              half_hold=5):
    """Setup; Fight (the pull at the spawn, the spells on their timers, the aggro line); Half (a push to 45 %, the half line once;
    a second push to 30 % shows it stays spent); Death (a gated kill, the death line once). `aggro`, `half`, `death` = (row id, text)
    or None; `half_spell` = (row id, spell) cast on the half rule; `spells` = (row id, spell, p0, span, source)."""
    tag = " (D7: needs the as_rows on this world)" if d7 else ""
    setup = dr_setup("a new Dragonmaw Retreat instance; the world proof (W1, W2) is taken at Gowlfang's spawn; %s is seen at his spawn" % name,
                     boss=(guid, entry, name), kill=kill, stand=guid if stand else None, back=not stand)
    hold = max([p0 + span for (_r, _s, p0, span, _x) in spells] + [6]) + 2
    a = engage_here(name, entry) + [w(hold), mark("pe")]
    c = [prem_att(entry, name, until_mark="pe")]
    if aggro:
        c.append(E(aggro[1], "chat", after="p", before="pe", mn=1, mx=1,
                   quote="%s: %s says his aggro line once%s" % (aggro[0], name, tag)))
    for (rid, spell, p0, span, src) in spells:
        c.append(TS(att(entry), spell, entry, p0, span, "%s: %s casts %d in a+%g..a+%g (%s)" % (rid, name, spell, p0, p0 + span, src)))
    steps = [Step("Fight", "%s is pulled as a player at his spawn and held %d s: %s" % (name, hold, what), a, c)]
    if half:
        a = push_to(name, entry, 45, 55, "h0", "h") + [w(half_hold), mark("he")]
        a += push_to(name, entry, 30, 40, "g0", "g") + [w(5)] + gps_probe("gp") + [mark("ge")]
        c = [E(half[1], "chat", after="h0", before="he", mn=1, mx=1,
               quote="%s: under half (a GM hit takes him to 45 %%) %s says his half line once%s" % (half[0], name, tag))]
        if half_spell:
            c.append(E("start %d by %d" % (half_spell[1], entry), after="h0", before="he", mn=1, mx=1,
                       quote="%s: and casts %d once (D1: the push is outside the 49/50 boundary; `start` is one line per cast, the hit lines "
                             "are one per target)" % (half_spell[0], half_spell[1])))
        c.append(F(half[1], "chat", after="g0", before="ge",
                   quote="%s: a second push to 30 %% does not say it again (the rule fires once per reset; the `.gps` reply is the window's chat line)" % half[0]))
        if half_spell:
            c.append(F("%d by %d" % (half_spell[1], entry), after="g0", before="ge",
                       quote="%s: nor casts %d again" % (half_spell[0], half_spell[1])))
        steps.append(Step("Half", "%s is taken to 45 %% by one GM hit: his half line%s; a second hit to 30 %% repeats nothing" % (
            name, " and " + str(half_spell[1]) if half_spell else ""), a, c))
    a = boss_kill(name, entry)
    if death:
        a += heard(death[1])
        c = [E(death[1], "chat", after="dk", before="de", mn=1, mx=1, quote="%s: %s says his death line once%s" % (death[0], name, tag)),
             heard_check(death[1])]
        steps.append(Step("Death", "%s dies to a GM hit (FALLBACK) and says his death line" % name, a, c))
    else:
        c = [E("hp- %d 0/" % entry, after="dk", within=12, mn=1, premise=True,
               quote="the gated kill lands (the card's own end: %s has no death line in any source)" % name)]
        steps.append(Step("Death", "a gated kill of %s (the card's end)" % name, a, c, control=True))
    return finish(setup, steps)


# ================================================================ the cards
HDR_G = ("The Gowlfang pair: Bogpaw stands 3.7 yd from Gowlfang and joins at the pull (230: no creature_linking row; the aggro radius). The order "
         "is cut so Bogpaw's own heal (BP4) is read while Gowlfang is above 50 % (the C++ heals Gowlfang first when he is at or under half), "
         "then Gowlfang is pushed under half and Bogpaw's heal on him (BP3) is read; Bogpaw is above half again by then, because his own heal "
         "put him there. D2 (trash that joins the fight may take Bogpaw's heal instead) is a red with `hit on <another entry>`, not a parity failure.")


def card_gowlfang():
    setup = dr_setup("a new Dragonmaw Retreat instance; the world proof (W1, W2) is taken at Gowlfang's spawn; Bogpaw is seen beside him",
                     also_seen=((62056, BOGPAW),), stand=G_GOWLFANG)
    a = engage_here(GOWLFANG, 62057) + [w(13), mark("pe")]
    c = [prem_att(62057, GOWLFANG, until_mark="pe"),
         E(att(62056), after="p", before="pe", mn=1, premise=True,
           quote="Bogpaw joins the fight (230 point 8: no link, the aggro radius); otherwise cannot judge BP1-BP4"),
         E("Who messes with Mosshide?", "chat", after="p", before="pe", mn=1, mx=1,
           quote="GW1: Gowlfang says his aggro line once (C++ MonsterYell, rows rows:109: the same string)"),
         TS(att(62056), 19513, 62056, 0, 6, "BP1: Bogpaw casts Lightning Cloud 19513 in a..a+6 (bog:26-31 / rows:114)"),
         TS(att(62056), 22415, 62056, 4, 5, "BP2: Bogpaw casts Entangling Roots 22415 in a+4..a+9 (bog:33-39 / rows:115)")]
    steps = [Step("Fight", "Gowlfang is pulled as a player at his spawn and held 13 s; Bogpaw comes with him: his aggro line, Bogpaw's Lightning Cloud "
                  "and Entangling Roots", a, c)]
    a = push_to(BOGPAW, 62056, 40, 50, "b0", "b") + [w(15), mark("be")]
    c = [E("spell 10395 by 62056 hit on 62056", after="b0", before="be", mn=1,
           quote="BP4: Bogpaw (a GM hit takes him to 40 %%, Gowlfang is above half) heals himself with Healing Wave 10395 (bog:50-53 / rows:116)"),
         F("spell 10395 by 62056 hit on 62057", after="b0", before="be",
           quote="BP4: and not Gowlfang, who is above half (bog:41-55: only at or under 50 %; rows:116: friends under 50 % only)")]
    steps.append(Step("Bogpaw", "Bogpaw is taken to 40 % by one GM hit: he heals himself, not Gowlfang", a, c))
    a = push_to(GOWLFANG, 62057, 45, 55, "h0", "h") + [w(18), mark("he")]
    a += push_to(GOWLFANG, 62057, 30, 40, "g0", "g") + [w(5)] + gps_probe("gp") + [mark("ge")]
    c = [E("start 8715 by 62057", after="h0", before="he", mn=1, mx=1,
           quote="GW2: under half (a GM hit takes him to 45 %, D1) Gowlfang casts Terrifying Howl 8715 on himself once (gow:42-50 / rows:78, :111; "
                 "`start` is one line per cast)"),
         E("No one defeats Gowlfang", "chat", after="h0", before="he", mn=1, mx=1,
           quote="GW3: and says \"No one defeats Gowlfang, I am leader!\" once (gow:47 / rows:112)"),
         E("spell 10395 by 62056 hit on 62057", after="h0", before="he", mn=1,
           quote="BP3: Bogpaw heals Gowlfang with Healing Wave 10395 (D2: trash in the fight may take the heal instead)"),
         F("8715 by 62057", after="g0", before="ge",
           quote="GW2: a second push to 30 % does not cast the howl again (the rule fires once per reset)"),
         F("No one defeats Gowlfang", "chat", after="g0", before="ge",
           quote="GW3: nor says the line again (the `.gps` reply is the window's chat line)")]
    steps.append(Step("Half", "Gowlfang is taken to 45 % by one GM hit: Terrifying Howl, his line, Bogpaw's heal on him; a second hit to 30 % repeats "
                      "nothing", a, c))
    a = kill_named(BOGPAW, 62056) + boss_kill(GOWLFANG, 62057) + heard("Mosshide is mine")
    c = [E("Mosshide is mine!", "chat", after="dk", before="de", mn=1, mx=1,
           quote="GW5: Gowlfang says \"Mosshide is mine! No-no one else...\" once on his death (gow:32-35 / rows:77, :110)"),
         heard_check("Mosshide is mine")]
    steps.append(Step("Death", "Bogpaw and then Gowlfang die to a gated GM kill (FALLBACK): Gowlfang's death line", a, c))
    add("dr-gowlfang", "Gowlfang", "Dragonmaw Retreat: Gowlfang and Bogpaw Truthsay", finish(setup, steps), 140, "both",
        hdr("Measures W1, W2, GW1-GW3, GW5, BP1-BP4.", " " + HDR_G), timeout=280, trash_why=TRASH_WHY)


def card_simple(cid, group, title, name, guid, entry, est, timeout, measures, **kw):
    add(cid, group, title, boss_card(name, guid, entry, **kw), est, "both", hdr(measures), timeout=timeout, trash_why=TRASH_WHY)


def card_enchanters():
    setup = dr_setup("a new Dragonmaw Retreat instance; the world proof (W1, W2) is taken at Gowlfang's spawn; the Enchanter count reads 0",
                     pre=[mark("n0"), say(".debug instancedata 2", "FALLBACK, a GM read: the count starts at 0"),
                          wait_for("chat", "Instance data 2 = ", 20, after="n0")],
                     checks=[E("Instance data 2 = 0", "chat", after="n0", within=22, mn=1, premise=True,
                               quote="a new instance: the Enchanter count is 0 before the first death; otherwise cannot judge")])

    def one(n, guid):
        return [mark("m%d" % n), say(".go creature %d" % guid, FALL_HOP % ("Enchanter %d's spawn (%d)" % (n, guid))), w(4)] + \
            kill_around(ENCH + "|" + SEARISTRASZ, "FALLBACK: every other hostile unit within about 30 yd of the Enchanter dies to a GM hit, so the fight "
                        "is Enchanter against One (Searistrasz is spared: he paths, and EN4 reads him)", False, 18) + \
            back_off(ENCH) + \
            player() + [mark("e%d" % n), pick_alive(ENCH), w(0.5), FACE, MELEE_ON,
                        until("return UnitIsDead('target') and true or false", every=0.5, mx=30)] + \
            kill_named(ENCH, 62453, 1) + [MELEE_OFF, mark("k%d" % n)] + gm_on() + read_count("c%d" % n, n)

    a = []
    for n, g in enumerate(ENCHANTERS, 1):
        a += one(n, g)
    a += [mark("ze")]
    c = [E("Instance data 2 = %d" % n, "chat", after="c%d" % n, within=22, mn=1,
           quote="EN1: the %s Enchanter's death counts once in slot 2 (inst:31-37, :71-75 / rows:67, :96; D5)" % ["first", "second", "third", "fourth", "fifth"][n - 1])
         for n in range(1, 6)]
    c += [F("The enchanted flame has left!", "chat", after="e1", before="ze",
            quote="EN5: deaths one to five say nothing: the flame stays (inst:38 count < 6 / 816004, 816002 fail)"),
          F("aura- 62072 52249", after="e1", before="ze",
            quote="EN5: and Enchanting Flames 52249 stays on Searistrasz")]
    steps = [Step("Enchanters 1-5", "five Enchanters die one by one (hop, neighbours, a played melee fight): the count reads 1 to 5, the flame stays", a, c)]
    a = one(6, SIXTH) + [w(6), mark("he6")] + heard("enchanted flame has left")
    c = [E("Instance data 2 = 6", "chat", after="c6", within=22, mn=1, quote="EN1: the sixth death counts: slot 2 reads 6"),
         E("The enchanted flame has left!", "chat", after="e6", before="he6", mn=1, mx=1,
           quote="EN2/SE1: the sixth death, with the flame on Searistrasz, makes him yell once (inst:38-43 / rows:97 under 816004); "
                 "green means the flame was on him at spawn"),
         heard_check("enchanted flame has left"),
         E("sound 2d 60526", after="e6", before="he6", mn=1, mx=1,
           quote="EN3: and the yell plays sound 60526 once (script_texts -1999902 / broadcast 6245301)"),
         E("aura- 62072 52249", after="e6", before="he6", mn=1,
           quote="EN4/SE1: and Enchanting Flames 52249 leaves Searistrasz (inst:44 / rows:98 under 816002); he is 42 yd from the sixth Enchanter, in view")]
    steps.append(Step("Enchanter 6", "the sixth Enchanter dies: the count reads 6, Searistrasz yells and loses the flame", a, c))
    add("dr-enchanters", "Searistrasz", "Dragonmaw Retreat: the six Enchanters and the flame", finish(setup, steps), 150, "both",
        hdr("Measures W1, W2, EN1-EN5, SE1.",
            " The Enchanters are played: One walks to each ring spot, kills what stands within 30 yd by GM hit, drops GM and fights the Enchanter "
            "(level 31, 3190 hp) in melee; a GM kill follows only if he is still alive after 15 s. Searistrasz's hall is reached by the hop; if the "
            "hall lies behind the shut Reserve Gate (X6) only, the sixth Enchanter's wire sees no Searistrasz and EN4 is red (a data barrier)."),
        timeout=420, trash_why=TRASH_WHY)


def card_searistrasz():
    def kill_ench(n, guid):
        return [say(".go creature %d" % guid, FALL_HOP % ("Enchanter %d's spawn" % n)), w(3)] + kill_named(ENCH, 62453, 1)

    pre = [SELF_PICK, w(1), say(".quest add 41751", "FALLBACK, setup: quest 41751 The Dragonmaw Brood (the giver is 62637; 230 point 13)"), w(1),
           clear_target(), mark("e0")]
    for n, g in enumerate(ALL_ENCH, 1):
        pre += kill_ench(n, g)
    pre += [mark("ec")] + read_count("n6", 6)
    setup = dr_setup("a new Dragonmaw Retreat instance; the world proof (W1, W2) is taken at Gowlfang's spawn; quest 41751 taken; the six Enchanters "
                     "dead, the count 6, the flame gone; Searistrasz seen at his spawn", boss=(G_SEARISTRASZ, 62072, SEARISTRASZ), pre=pre, back=True,
                     checks=[E("Instance data 2 = 6", "chat", after="n6", within=22, mn=1, premise=True,
                               quote="the six Enchanters are dead (dr-enchanters plays them): the count reads 6; otherwise cannot judge"),
                             E("The enchanted flame has left!", "chat", after="e0", before="ec", mn=1, premise=True,
                               quote="the sixth death took the flame off Searistrasz (inst:44 / rows:98): the fight is without it; otherwise cannot judge")])
    a = engage_here(SEARISTRASZ, 62072) + [w(10), mark("pe")]
    c = [prem_att(62072, SEARISTRASZ, until_mark="pe"),
         E("This sanctum is mine", "chat", after="p", before="pe", mn=1, mx=1,
           quote="SE3: Searistrasz says \"This sanctum is mine... Begone from this place.\" once (sea:47-50 / rows:68, :99)"),
         TS(att(62072), 12882, 62072, 0, 4, "SE4: Wing Flap 12882 in a..a+4 (sea:68-78 / rows:73, :106)"),
         TS(att(62072), 16396, 62072, 1, 5, "SE5: Flame Breath 16396 in a+1..a+6 (sea:80-86 / rows:74, :107)"),
         TS(att(62072), 8401, 62072, 4, 5, "SE6: Fireball 8401 in a+4..a+9 (sea:88-98 / rows:75, :108)")]
    steps = [Step("Fight", "Searistrasz is pulled as a player and held 10 s: his aggro line, Wing Flap, Flame Breath, Fireball", a, c)]
    a = push_to(SEARISTRASZ, 62072, 45, 55, "h0", "h") + [w(5), mark("he")] + push_to(SEARISTRASZ, 62072, 30, 40, "g0", "g") + [w(5)] + \
        gps_probe("gp") + [mark("ge")]
    c = [E("Bathe in fire, and fury.", "chat", after="h0", before="he", mn=1, mx=1,
           quote="SE7: under half (a GM hit takes him to 45 %, D1) he says \"Bathe in fire, and fury.\" once (sea:62-66 / rows:70, :101)"),
         F("Bathe in fire, and fury.", "chat", after="g0", before="ge",
           quote="SE7: a second push to 30 % does not say it again (the `.gps` reply is the window's chat line)")]
    steps.append(Step("Half", "Searistrasz is taken to 45 % by one GM hit: his half line; a second hit to 30 % repeats nothing", a, c))
    a = boss_kill(SEARISTRASZ, 62072) + heard("Free, once again") + [
        until("local s = trtdb() return string.find(s, 'Searistrasz slain: 1/1', 1, true) ~= nil", every=1, mx=10),
        lua("return trtdb()", "the quest log's objectives, read once more so the log records them")]
    c = [E("I am... Free, once again.", "chat", after="dk", before="de", mn=1, mx=1,
           quote="SE8: Searistrasz says \"I am... Free, once again.\" once on his death (sea:52-55 / rows:69, :100)"),
         heard_check("Free, once again"),
         E("Searistrasz slain: 1/1", "lua", after="dk", within=30, mn=1,
           quote="Q1: the kill counts for quest 41751 The Dragonmaw Brood (base u0507; a GM-damage kill credits the player if the killer is him)")]
    steps.append(Step("Death", "Searistrasz dies to a gated GM kill (FALLBACK): his death line, and the quest objective reads 1/1", a, c))
    add("dr-searistrasz", "Searistrasz", "Dragonmaw Retreat: Searistrasz", finish(setup, steps), 130, "both",
        hdr("Measures W1, W2, SE3-SE8, Q1.",
            " The six Enchanters die in the Setup by GM hits (dr-enchanters plays them), so the flame is off for this fight and the C++ "
            "Reset reads count 6 on both sides."), timeout=320, trash_why=TRASH_WHY)


def card_zuluhed():
    pre_out = [lua("UninviteByName('Two') return 'two kicked'",
                   "FALLBACK, setup: Q8 defect 1: Two leaves the group first (the group's instance bind outlives `.instance unbind`)"), w(2),
               say(".bot remove Two", "FALLBACK, setup: the bot logs out"), w(6)]
    post_unbind = [mark("ps"), say(".tele name Two Stormwind", "FALLBACK, setup: Two waits offline in Stormwind until the pull, out of any fight"), w(2)]
    # R2 (i2-20261102-105904): grouped in the Setup, the bot followed One into the instance, met trash while One took the world proof at
    # Gowlfang's spawn, and was still in combat at the summon. Two is now added and grouped only in the Party step, One already at Zuluhed.
    setup = dr_setup("Two leaves the group, a new Dragonmaw Retreat instance; the world proof (W1, W2) is taken at "
                     "Gowlfang's spawn; Zuluhed is seen at his spawn", boss=(G_ZULUHED, 62037, ZULUHED), pre_out=pre_out,
                     stand=G_ZULUHED)
    # R8 (i2-20261102-113032, i3-20261102-113031): `.bot add` makes the bot follow One once it is in the world, so Two came to One's stand
    # 3.5 yd from Zuluhed and pulled him 2 s before the mark `p` (his aggro yell and first cast outside the windows, `a` a later re-target).
    # Two stays offline until the pull now: the Party step only parks him in Stormwind, and the add is the first action after `p`.
    a = list(post_unbind)
    c = [E("(offline) to Stormwind", "chat", after="ps", within=4, mn=1, premise=True,
           quote="Two is offline in Stormwind before the pull (R8: an online bot follows One to Zuluhed and pulls him early)")]
    steps = [Step("Party", "the bot Two waits offline in Stormwind while One stands at Zuluhed", a, c, control=True)]
    keep = ("local t = 'Zuluhed the Whacked' if UnitName('target') ~= t then TargetByName(t, true) end return false")
    near = "local u = trttwo() if not u then return 'party=absent' end return 'party=' .. UnitName(u) .. ' %s=' .. (CheckInteractDistance(u, 4) and 'yes' or 'no')"
    eh = engage_here(ZULUHED, 62037)
    a = [eh[0], say(".bot add Two", "FALLBACK, setup: the bot logs in and follows One to Zuluhed (R8: after `p`, so his arrival may be the pull)"),
         w(1)] + eh[1:] +         [say(".bot invite Two", "FALLBACK, setup: the group again, a new bind (Q8)"), w(3), mark("pt"),
         lua("return 'grp ' .. GetNumPartyMembers() .. ' ' .. tostring(UnitName('party1')) .. ',' .. tostring(UnitName('party2'))"),
         say(".revive Two", "FALLBACK, setup"), w(1), say(".bot role Two dps", "FALLBACK, setup: the bot fights as damage"), w(1),
         until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15,
               c="the wait for Two beside One (the bot follows One once in the world)"),
         mark("nr"), lua(near % "near"),
         say(".bot attack Two", "the player's own bot command: Two attacks One's target (he must be on the list for Soul Domination, B61)"),
         w(1), mark("nf"), lua(near % "fight"),
         until(keep, every=4, mx=9, sayc=GM_HIT % 100, face=True,
               c="FALLBACK: One adds threat by a 100 GM hit every 4 s (a released charm victim rejoins with none: a04c), Zuluhed stays on Two and One"),
         mark("pe")]
    c = [prem_att(62037, ZULUHED, until_mark="pe"),
         E("grp 1 Two,nil", "lua", after="pt", within=4, mn=1, premise=True,
           quote="Q8: Two is in the group once, after the unbind (a04c's Krok 3 finding); otherwise cannot judge"),
         E("party=Two near=yes", "lua", after="nr", within=4, mn=1, premise=True, quote="Two stands near One (CheckInteractDistance 4 = 30 yd) before the pull"),
         E("party=Two fight=yes", "lua", after="nf", within=4, mn=1, premise=True, quote="Two stands near One (CheckInteractDistance 4 = 30 yd) in the fight"),
         E("The Dragonmaw Clan shall live forever!", "chat", after="p", before="pe", mn=1, mx=1,
           quote="ZU1: Zuluhed says his aggro line once (zul:38-41 / rows:87, :123)"),
         T(att(62037), "start 52042 by 62037", 0, 32,
           "ZU2: Soul Domination 52042 starts at least twice in a..a+32, with Two on his list (zul:53-66 / rows:89, :125; every cast is resisted at level 60 and still sent)",
           mn=2),
         T(att(62037), "You are under MY command!", 0, 34,
           "ZU3: and each cast that starts says \"You are under MY command!\" (zul:61 / rows:126)", mn=2, log="chat")]
    steps.append(Step("Fight", "Two is summoned to One, Zuluhed is pulled as a player, Two attacks: his aggro line, Soul Domination twice with its line", a, c))
    a = push_to(ZULUHED, 62037, 45, 55, "h0", "h") + [stamp("trtH"), until("return GetTime() - trtH >= 5", every=0.5, mx=24, mk="h5"), until("return GetTime() - trtH >= 15", every=0.5, mx=40, mk="he")] + push_to(ZULUHED, 62037, 30, 40, "g0", "g") + [w(5)] + \
        gps_probe("gp") + [mark("ge")]
    c = [E("start 52044 by 62037", after="h0", before="he", mn=1, mx=1,
           quote="ZU4: under half (a GM hit takes him to 45 %, D1) Zuluhed casts Withering Soul 52044 once (zul:68-76 / rows:90, :127; `start` is "
                 "one line per cast, the hit lines are one per target and Two stands in it too)"),
         E("Your power is mine!", "chat", after="h0", before="he", mn=1, mx=1, quote="ZU5: and says \"Your power is mine!\" once (zul:73 / rows:128)"),
         E("spell 52045 by 62037", after="h5", before="he", mn=1,
           quote="ZU6: after the channel Debilitated Soul 52045, in about h+6..h+15 (zul:78-86 at 6.5 s, DR2: once, triggered / rows:129, :135 at 8 s; "
                 "D3 is 1.5 s apart: not told apart; a triggered cast sends no `start`, so the hit lines are read, one per target)"),
         E("aura+ 62037 52046", after="h5", before="he", mn=1,
           quote="ZU7: then Empowered Soul 52046 lands on him (zul:87-90 / rows:136; triggered: its aura is the reader, the wire writes the "
                 "unit's entry first)"),
         F("52044 by 62037", after="g0", before="ge", quote="ZU4: a second push to 30 % does not cast Withering Soul again"),
         F("Your power is mine!", "chat", after="g0", before="ge", quote="ZU5: nor says the line again (the `.gps` reply is the window's chat line)")]
    steps.append(Step("Half", "Zuluhed is taken to 45 % by one GM hit: Withering Soul, his line, Debilitated and Empowered Soul; a second hit to 30 % repeats nothing", a, c))
    a = boss_kill(ZULUHED, 62037) + heard("will never be destroyed")
    c = [E("The Dragonmaw will never be destroyed", "chat", after="dk", before="de", mn=1, mx=1,
           quote="ZU8: Zuluhed says \"The Dragonmaw will never be destroyed... Another will take my place, whelps!\" once on his death (zul:43-46 / rows:88, :124)"),
         heard_check("will never be destroyed")]
    steps.append(Step("Death", "Zuluhed dies to a gated GM kill (FALLBACK): his death line", a, c))
    add("dr-zuluhed", "Zuluhed", "Dragonmaw Retreat: Zuluhed the Whacked", finish(setup, steps), 200, "both",
        hdr("Measures W1, W2, ZU1-ZU8 (the three old cards a04, a04c and a04i3 are rewritten into this one).",
            " Two (the immortal bot of trt's Parta step) fights beside One (B61): Soul Domination is refused while one unit stands on his list, so "
            "Two is summoned before the pull and ordered to attack right after it, and One adds a 100 GM hit every 4 s. D3: the rows' Debilitated Soul "
            "comes 1.5 s after the C++'s; both inside the window."),
        timeout=420, companion=["Two"], trash_why=TRASH_WHY)


def card_reload():
    a = []
    for n, g in enumerate(ALL_ENCH, 1):
        a += [say(".go creature %d" % g, FALL_HOP % ("Enchanter %d's spawn" % n)), w(3)] + kill_named(ENCH, 62453, 1)
    a += read_count("n6", 6)
    c = [E("Instance data 2 = 6", "chat", after="n6", within=22, mn=1, premise=True,
           quote="the six Enchanters are dead: the count reads 6 before the unload; otherwise cannot judge")]
    done = Step("Done", "the six Enchanters die by GM hits (dr-enchanters plays them); the count reads 6", a, c, control=True)
    a = [say(FLOOR.go(816, -6101.0, -3630.5, 241.9, "5 yd from the Front Exit trigger"), "FALLBACK, setup: 5 yd from the Front Exit trigger (5344)"), w(3),
         say(".gobject toggle %d" % WITNESS, "FALLBACK, setup: the unload's witness, the portal doodad %d (type 5, DB state 1) goes to state 0; "
             "nothing saves it, so after an unload it comes back at 1" % WITNESS), w(1),
         mark("rw"), say(".gobject info %d" % WITNESS, "FALLBACK, a GM read: the witness at state 0"),
         wait_for("chat", "GO State: ", 20, after="rw"), w(0.5), mark("rwe"),
         walk_to(-6095.6, -3630.8, "the Front Exit trigger 5344 (r4) at -6095.64 -3630.84"),
         until("return not IsInInstance()", every=1, mx=15, mk="ot"), w(3), mark("gp"),
         say(".gps", "FALLBACK, a GM read: the map the Front Exit put One on"), wait_for("chat", "Map: ", 20, after="gp"), w(25)]
    c = [E("GO State: 0", "chat", after="rw", before="rwe", mn=1, premise=True,
           quote="the unload's witness: the portal doodad %d stands at state 0 before One walks out; otherwise the load cannot be proven" % WITNESS),
         E("Map: 0 (", "chat", after="gp", within=22, mn=1,
           quote="X2: the Front Exit 5344 takes One out to Wetlands, map 0 (5344's target; `Map: 0 (` is the reply's first line, not its "
                 "`(Map: 0 VMap` height line)")]
    out = Step("Out", "One walks into the Front Exit and waits outside 25 s: the instance unloads (20 s)", a, c)
    a = [mark("rx"), walk_to(-3812.3, -3595.8, "the Front Entrance trigger 5343 (r5) at -3812.28 -3595.80"),
         until("return IsInInstance()", every=1, mx=4, sayc=ENTRANCE, c="FALLBACK: the walk-in has not teleported him (5343's landing)"),
         until("return IsInInstance()", every=1, mx=15), w(5), mark("g2"), say(".gps", "FALLBACK, a GM read: the map the Front Entrance put One on"),
         wait_for("chat", "Map: ", 20, after="g2")]
    c = [E("Map: 816 (", "chat", after="g2", within=22, mn=1, quote="X1: the Front Entrance 5343 takes a level 25 player into map 816")]
    inn = Step("In", "One walks into the Front Entrance: the instance loads again", a, c)
    a = [mark("wx"), say(".gobject info %d" % WITNESS, "FALLBACK, a GM read: the witness after the load (9.8 yd from the landing)"),
         wait_for("chat", "GO State: ", 20, after="wx"), w(0.5), mark("wxe")] + read_count("r1", 6) + [mark("r2"), say(".go creature %d" % SIXTH, FALL_HOP % "the sixth Enchanter's spawn"), w(3), mark("g3"),
                               say(".gps", "FALLBACK, a GM read: the hop landed"), wait_for("chat", "X: ", 20, after="g3"), w(5), mark("r2e"),
                               mark("r3"), say(".go creature %d" % G_SEARISTRASZ, FALL_HOP % "Searistrasz's spawn"), w(5), pick_alive(SEARISTRASZ),
                               lua("local s = '' for i = 1, 16 do local t = UnitBuff('target', i) if not t then break end s = s .. tostring(t) .. ';' end "
                                   "return 'buffs=' .. s", "L2: the visible buffs of Searistrasz by texture (a print beside the shot)"),
                               FACE, w(1)] + zoom_out() + [shot("fl"), mark("fle")]
    c = [E("GO State: 1", "chat", after="wx", before="wxe", mn=1, premise=True,
           quote="the instance was unloaded and loaded again: the witness, at 0 before the walk out, stands at its DB state 1; otherwise the load "
                 "is not proven and L1-L3 cannot be judged"),
         E("Instance data 2 = 6", "chat", after="r1", within=22, mn=1,
           quote="L1: after the load slot 2 still reads 6 (rows: GenericInstanceData saves it; C++ since DR2 a65f35dbf: Save/Load slot 2) - D4: a C++ "
                 "build before DR2 does not save the count and reads 0 (red there)"),
         E("X: -6021.", "chat", after="g3", within=10, mn=1, premise=True, quote="the hop to the sixth Enchanter's spawn landed (-6021.87); otherwise cannot judge L3"),
         F("seen 62453 hp", after="r2", before="r2e", without=["seen 62453 hp 0/"],
           quote="L3: no live Enchanter at the ring after the load: the dead stay dead (the bind keeps the corpses' respawn; R1: a corpse is "
                 "seen too, at `hp 0/`, and `without` drops that line)"),
         E("seen 62072 hp", after="wx", before="r2e", mn=1, premise=True,
           quote="Searistrasz is seen again after the load (the hop to the sixth spawn is in his view); otherwise cannot judge L2"),
         F("52249", latest="seen 62072 ", before="r2e",
           quote="L2: Searistrasz carries no Enchanting Flames 52249 after the load: his first look after it lists no 52249 in its auras "
                 "(rows: off, slot 2 saved; C++ since DR2: the flame is decided in world from the loaded count; D4: a C++ build before DR2 puts "
                 "the flame back with a count of 0; R1: read from the wire, the shot `fl` stays a picture)"),
         F("aura+ 62072 52249", after="wx", before="fle",
           quote="L2: nor is the flame put on him later in the step")]
    reads = Step("Reads", "after the load: the count, no live Enchanter at the ring, Searistrasz without the flame", a, c)
    setup = dr_setup("a new Dragonmaw Retreat instance; the world proof (W1, W2) is taken at Gowlfang's spawn")
    add("dr-reload", "_dungeon", "Dragonmaw Retreat: the state after a load and the doors", finish(setup, [done, out, inn, reads]), 160, "reload",
        hdr("Measures W1, W2, L1-L3, X1, X2. Runs on i2 (C++) and i3 (rows) only: Instance.UnloadDelay is 20 s there, 30 min on i1, w1, w2.",
            " The unload is proven by a witness: the portal doodad %d (at the Front Exit) is toggled to state 0 before the walk out and read at "
            "its DB state 1 after the walk in. Expected reds: none with DR2 (a65f35dbf saves slot 2); on a C++ build before DR2, L1 (D4, the "
            "count is not saved) and L2 (the flame back on, read on the wire)." % WITNESS),
        timeout=420, runs=("i2", "i3"), trash_why=TRASH_WHY)


# ================================================================ the cards, one call each
card_gowlfang()
card_simple("dr-broodmother", "Broodmother", "Dragonmaw Retreat: Cavernweb Broodmother", BROOD, G_BROOD, 62066, 70, 200, "Measures W1, W2, BM1, BM2.",
            aggro=None, spells=[("BM1", 13884, 0, 4, "list 62066, 0-1 s / 14-17 s"), ("BM2", 22595, 2, 5, "list 62066, 3-4 s / 8-10 s")],
            what="Withering Poison and Poison Shock; she has no line in any source")
card_simple("dr-torkon", "Torkon", "Dragonmaw Retreat: Web Master Torkon", TORKON, G_TORKON, 62067, 90, 240, "Measures W1, W2, TK1-TK5.",
            aggro=("TK3", "You won't interrupt my plans"), spells=[("TK1", 5416, 0, 4, "list 62067, 0-1 s / 10-14 s"), ("TK2", 3815, 2, 6, "list 62067, 3-5 s / 18-22 s")],
            half=("TK4", "The brood will live on"), death=("TK5", "Pointless..."), d7=True,
            kill=("Web Master Torkon", "FALLBACK, setup: the two Cavernweb Creepers beside Torkon (2585464, 2585465) die to a GM hit: their Sneak and bite are not the card's", True, 24),
            what="Venom Sting and Poison Cloud; his aggro, half and death lines (needs the as_rows)")
card_simple("dr-garlok", "Garlok", "Dragonmaw Retreat: Garlok Flamekeeper", GARLOK, G_GARLOK, 62071, 90, 240, "Measures W1, W2, GK1-GK6.",
            aggro=("GK4", "keep our sacred flame"),
            spells=[("GK1", 18958, 0, 4, "list 62071, 1-2 s / 10-12 s"), ("GK2", 10452, 2, 6, "list 62071, 3-5 s / 18-22 s"), ("GK3", 6725, 5, 6, "list 62071, 6-8 s / 24-30 s")],
            half=("GK5", "You have no place here!"), death=("GK6", "My duty... Is failed..."), d7=True,
            what="Flame Lash, Flame Buffet and Flame Spike; his aggro, half and death lines (needs the as_rows)")
card_simple("dr-halgan", "Halgan", "Dragonmaw Retreat: Halgan Redbrand", HALGAN, G_HALGAN, 62069, 90, 240, "Measures W1, W2, HR1-HR6.",
            aggro=("HR1", "These halls are a sacred place"),
            spells=[("HR2", 11711, 1, 5, "hal:67-76 / rows:85, :121"), ("HR3", 17311, 4, 5, "hal:78-87 / rows:86, :122")],
            half=("HR5", "I shall not falter."), half_spell=("HR4", 22884), death=("HR6", "To the great... Beyond."),
            what="Curse of Agony and Mind Flay; his aggro line (aura 22650 stands on him)")
card_simple("dr-slagfist", "Slagfist", "Dragonmaw Retreat: Slagfist Destroyer", SLAGFIST, G_SLAGFIST, 62068, 90, 240, "Measures W1, W2, SF1-SF6.",
            aggro=("SF4", "Unidentified intruder detected."),
            spells=[("SF1", 6864, 0, 4, "list 62068, 1-2 s / 10-14 s"), ("SF2", 12734, 1, 10, "list 62068, 2-4 s / 22-26 s, castFlags 64 = CF_ONLY_IN_MELEE: the timer waits for melee reach, and the pulled walker runs about 5 s to One; the next cast is 22 s later"), ("SF3", 3574, 2, 5, "list 62068, 3-5 s / 12-16 s")],
            half=("SF5", "Execute destruction measure 13."), death=("SF6", "Protocal failure..."), d7=True, stand=False,
            what="Strength of Stone, Ground Smash and Skin of Rock; his aggro, half and death lines (needs the as_rows; he walks a path: the hop follows him)")
card_simple("dr-blackheart", "Blackheart", "Dragonmaw Retreat: Overlord Blackheart", BLACKHEART, G_BLACKHEART, 62070, 100, 240, "Measures W1, W2, BH1-BH6.",
            aggro=("BH4", "More Slaves?"),
            spells=[("BH1", 13444, 0, 4, "list 62070, 1-2 s / 14-18 s"), ("BH2", 15588, 1, 5, "list 62070, 2-4 s / 12-15 s"), ("BH3", 16095, 12, 5, "list 62070, 13-15 s / 10-12 s")],
            half=("BH5", "Get into order, maggots!"), death=("BH6", "begins to laugh maniacally"), d7=True,
            what="Sunder Armor, Thunderclap and Vicious Rend (13-15 s); his aggro and half yells and his death emote (needs the as_rows)")
card_simple("dr-hollowblood", "Hollowblood", "Dragonmaw Retreat: Elder Hollowblood", HOLLOW, G_HOLLOW, 62038, 100, 240, "Measures W1, W2, HB1-HB8.",
            aggro=("HB6", "The destiny of our clan is set in stone"),
            spells=[("HB1", 15038, 1, 4, "list 62038, 2-3 s / 11-14 s"), ("HB2", 15786, 5, 4, "list 62038, 6-7 s / 28-35 s"), ("HB3", 930, 7, 4, "list 62038, 8-9 s / 14-18 s"),
                    ("HB4", 8264, 10, 4, "list 62038, 11-12 s / 24-30 s"), ("HB5", 6041, 12, 5, "list 62038, 13-15 s / 7-10 s")],
            half=("HB7", "Behold, the power of the elements!"), death=("HB8", "My legacy..."), d7=True,
            what="four totems, Chain Lightning and Lightning Bolt (13-15 s); his aggro, half and death lines (needs the as_rows)")
card_enchanters()
card_searistrasz()
card_zuluhed()
card_reload()

# ================================================================ retire, main
RETIRED = [("Zuluhed", "a04"), ("Zuluhed", "a04c"), ("Zuluhed", "a04i3")]


def retire():
    for g, cid in RETIRED:
        p = os.path.join(HERE, g, cid)
        if os.path.isdir(p):
            DIRTY.append(p)
            if not CHECK_ONLY:
                shutil.rmtree(p)


def main():
    for c in CARDS:
        write_card(c)
    retire()
    update_map(CARDS)
    DIRTY.extend(FLOOR.finish())  # FD2: the floor table, exactly the rows this run asked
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
