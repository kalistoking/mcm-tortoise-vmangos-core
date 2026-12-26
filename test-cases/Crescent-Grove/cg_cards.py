import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Crescent-Grove"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Crescent Grove"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Crescent-Grove/cg_cards.py"

CHECK_ONLY = "--check" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "cg_floor.tsv"), "test-cases/Crescent-Grove/cg_cards.py", check=CHECK_ONLY)
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz 1722 -1272.6 163.26 1"  # map 1, areatrigger 5005 / 5012's target (SHEET 1.3)
UNBIND = ".instance unbind 802"
ENTRANCE = ".go xyz 579.1 90.7 276.1 802"  # areatrigger 5004's landing, just inside
ATT_ANY = "attack start by %d on "  # a boss may already fight someone else when One pulls: any victim


def STAND(x, y, z):
    """The pull stand point (SHEET 1.3): 8 yd east of a spawn, on the floor there (_common/floor.py: the floor + 0.25 within 2 yd of the
    spawn's z; FD2: the spawn's own z was 0.49-1.03 yd under the floor at Raxxieth, Treeshade and the Warrior). Computed, not walked (SHEET 7)."""
    return FLOOR.go(802, round(x + 8, 1), y, z, "STAND(%g, %g, %g)" % (x, y, z))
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
               "anchor_plus", "within", "before", "min", "max", "premise", "literal", "per_unit", "quote"]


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
      any_=None, before=None, without=None, premise=False, literal=False):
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
    def __init__(self, cid, group, title, steps, est, world, header=None, timeout=None, setup=None, trash_why=None, runs=None,
                 companion=None):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "base" | "reload"
        self.header = header or []
        self.timeout = timeout or timeout_of(est)
        self.setup = setup or {}  # {"quests_rewarded": [..], "quests_absent": [..]}
        self.runs = runs or ("i2 (or i1 / w2)", "i3 (or w1)")  # the C++ run, the rows run (SHEET 5)
        self.companion = companion or []  # the bots of the party: ["Two"] makes party One + Two, grouped
        self.trash_why = trash_why or ("the card plays at one spot of a door-less dungeon; the pull stand point is 8 yd from a spawn "
                                       "and nothing is cleared (the party is god): a trash unit that joins the fight is a "
                                       "fight with a god, and no window reads an entry but the card's own")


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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-crescent-grove loaded) and on a rows world (the module not "
            "loaded, crescent_grove_as_rows.sql applied). The world picks the mode; the card neither cleans nor switches it. The "
            "Setup records the world: the instance store (W1: `.debug instancedata`) and the AI class of a unit the base gives no "
            "AI name (W2: EventAI with the as_rows, AggressorAI without).",
    "base": "Either world: the rows it reads are base rows that run the same on both (the module has no creature or object script). The "
            "Setup still records the world (W1, W2). ONE CARD, RUN TWICE.",
    "reload": "ONE CARD, RUN TWICE, on i2 or i3 only (Instance.UnloadDelay 20000; 1800000 on i1, w1, w2): on a C++ "
              "world (mod-crescent-grove loaded) and on a rows world (the module not loaded, crescent_grove_as_rows.sql applied). The "
              "world picks the mode; the card neither cleans nor switches it. The Setup records the world (W1, W2).",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Crescent-Grove/cg_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Crescent-Grove/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT[c.world]):
        L.append(ln)
    for ln in wrap_comment("# ", "The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a "
                                 "rows defect (SHEET.md, D-list). D2 is fixed by cg-rows (trt 6cf382c7): every as_rows rule runs under "
                                 "43001 (CONDITION_INSTANCE_SCRIPTED reversed), so a C++ world that carries the as_rows yells once; a "
                                 "doubled `mx 1` yell or sound on such a world means it carries the as_rows from before cg-rows."):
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
    L.append('family = "cg"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Crescent Grove"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-crescent-grove/",')
    L.append("]")
    L.append('dungeon = "Crescent Grove"')
    L.append("depends = [")
    for d in ["core:modules/mod-crescent-grove/", "rows:CrescentGrove", "trt:crates/trt/"]:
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
    L.append("map = 802")
    L.append("instanced = true")
    L.append('module = "mod-crescent-grove"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = %s" % ("true" if "Two" in c.companion else "false"))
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
            if "shot" in d:  # a shot is read through the mark of the same name (`eyes` names a mark)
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
# cannot face, so the faces sit before and between the long waits. A face sets its own camera distance: zoom_out() comes after the
# last face, right before a shot (the zf_cards.py idiom, e450cbd81).
FACE = A({"face": "target"}, "the player turns to the unit he has selected, so the run shows the event")


def hp_to(name, pct, mk_before, mk_reached, dmg):
    """GM hits (spell form) every 2 s until the unit is under pct %; mk_reached is the moment it is. dmg is small enough to
    land inside the HP range of the event that is read, not past it."""
    n = esc(name)
    cond = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
            "return UnitHealth('target')*100/UnitHealthMax('target') < %d" % (n, n, pct))
    return [mark(mk_before), until(cond, every=2, mx=40, mk=mk_reached, sayc=GM_HIT % dmg,
                                   c="FALLBACK: the HP step is a GM hit (spell form), every 2 s until under %d %%" % pct)]


def new_instance(tag, hop_cmd=None, hop_why="", seen=None, seen_within=25):
    """Out of the temple, unbound from outside, then (if hop_cmd) a new instance by the hop. Marks out<tag>, in<tag>.
    Returns (actions, checks)."""
    acts = [say(OUTSIDE, "FALLBACK, setup: out of the instance; floor-ok: areatrigger 5005 / 5012's own target (SHEET 1.3), where the exit puts a player, 2.18 yd over the static floor 161.08"), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk="out" + tag),
            say(UNBIND, "from outside: the next entry is a new instance"),
            wait_for("chat", "instances unbound: ", 10),
            mark("in" + tag)]
    checks = [E("instances unbound: ", "chat", after="out" + tag, within=12, mn=1, premise=True,
                quote="the unbind answered from outside the instance: the entry is a new instance; otherwise the card cannot judge")]
    if hop_cmd:
        acts += [say(hop_cmd, "FALLBACK, setup: %s" % hop_why), w(8)]
        if seen:
            checks.append(E("seen %d hp" % seen, after="in" + tag, within=seen_within, mn=1, premise=True,
                            quote="a new instance: the wire's first look at the unit at the entry; otherwise cannot judge"))
    return acts, checks


def lab_proof(name):
    """`lab = false` is judged on the reply to a `.npc aiinfo` said right after the mark `ai` (a release build has no knob line).
    Round 1 (SHEET 9.4, cg-fenektis on i3): in a world stall the chat command (PACKET_PROCESS_WORLD) ran before the selection
    (CMSG_SET_SELECTION, PACKET_PROCESS_SPELLS: the map's update) and answered "You should select a creature" 7 s late. A `.gps`
    round trip after the pick is the barrier: its reply comes after the stall, and the map's update of that tick takes the selection
    before the next say. The reply to `.npc aiinfo` is waited for too."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20),
            mark("gb"), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb"),
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Crescent Grove has no knob boss)"),
            say(".npc aiinfo"), wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), clear_target(), w(0.5)]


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


def add(cid, group, title, steps, est, world, header=None, timeout=None, setup=None, trash_why=None, runs=None, companion=None):
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, setup, trash_why, runs, companion))


def gm_on():
    return [say(".gm on"), w(1)]


def hop(cmd, why, wait=6):
    """A setup move: GM on (nothing aggroes on the landing), then the port. FALLBACK, said."""
    return gm_on() + [say(cmd, "FALLBACK, setup: %s" % why), w(wait)]


def player():
    """GM off: One is a player again (GM visible on, so a unit sees One as it sees any player)."""
    return list(GM_OFF)


def gm_kill(name, entry, mk=None, hold=2):
    """A GM kill of a unit the card does not fight: the pick is waited for, then `.damage` (spell form) every second until the
    client sees the corpse. FALLBACK, said."""
    n = esc(name)
    acts = []
    if mk:
        acts.append(mark(mk))
    acts += [lua("ClearTarget() TargetByName('%s', true) return 'asked'" % n), w(1),
             until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
                   "return (UnitName('target') == '%s' and UnitIsDead('target')) and true or false" % (n, n, n),
                   every=1, mx=15, sayc=GM_HIT % dmg_for(entry), face=True,
                   c="FALLBACK: the kill is a GM hit (spell form), the selection proven by the loop first (a Lua .damage hits the old selection)"),
             w(hold)]
    return acts


# ================================================================ Crescent Grove: units, helpers, cards
# health_max: SHEET 1.1 (creature_template after 20260510092659); a kill is `.damage <HP * 1.3, rounded up to 100> 1 585`
HP = {92105: 3820, 92106: 4224, 92107: 11198, 92108: 13120, 92109: 12825, 92110: 18839, 92111: 13713, 92128: 5979, 92129: 5979,
      92100: 3592}


def dmg_for(entry):
    return int(math.ceil(HP[entry] * 1.3 / 100.0)) * 100


ENGRYSS, ONE_EYE, BLACKMAW = "Grovetender Engryss", "Elder 'One Eye'", "Elder Blackmaw"
ALATHEA, RANATHOS, FENEKTIS, RAXXIETH = "High Priestess A'lathea", "Keeper Ranathos", "Fenektis the Deceiver", "Master Raxxieth"
LIFEROOT, TREESHADE, WARRIOR_NAME = "Warden Liferoot", "Warden Treeshade", "Groveweald Warrior"
WARRIOR = 2566322  # Groveweald Warrior 92100 at 500.9 80.7 261.9, the nearest spawn to the entrance: the W2 read and the zone-pull card's victim
FALL_STAND = ("FALLBACK, setup: the pull stand point, 8 yd east of the spawn (SHEET 1.3): a level 60 One is outside a level 32-38 unit's "
              "aggro radius there; computed, not walked (SHEET 7)")
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"


def att(entry):
    return ATT_ANY % entry


def T(att_line, text, p0, span, quote, since="p", mn=1, **kw):
    """A timed line: the window starts p0 s after the first `attack start` (the wire line `att_line`) and lasts `span` s."""
    return E(text, after=since, anchor=att_line, plus=p0, within=span, mn=mn, quote=quote, **kw)


def TS(att_line, spell, entry, p0, span, quote, since="p", **kw):
    """A cast: `X by Y` is both the cast start and the cast itself (triggered and self-cast spells write the second only)."""
    return E("%d by %d" % (spell, entry), after=since, anchor=att_line, plus=p0, within=span, mn=1, quote=quote, **kw)


# the quest log read (Maraudon's trtq) and the dungeon's quest title by One's race (round 2, cg-raxxieth: UnitFactionGroup is nil
# while GM is on, so the setup added the Horde quest and the read after `.gm off` asked for the Alliance one; sfk's ALLY_LUA)
LUA_Q = ("function trtq(t) for i = 1, GetNumQuestLogEntries() do "
         "local ti, l, tag, h, c, done = GetQuestLogTitle(i) if ti == t then return 'qlog done=' .. tostring(done) end end return 'qlog absent' end "
         "function trtal() return ({ Human = 1, Dwarf = 1, ['Night Elf'] = 1, Gnome = 1, ['High Elf'] = 1 })[UnitRace('player') or ''] end "
         "function trtqt() if trtal() then return 'The Crescent Grove' end return 'Rooting Out Evil' end "
         "return 'helpers'")
# every quest log line: title / level / header / done (round 1: the reviewer's view when `trtq` says absent)
LUA_QDUMP = ("local s = '' for i = 1, GetNumQuestLogEntries() do local ti, l, tag, h, c, done = GetQuestLogTitle(i) "
             "s = s .. i .. '=' .. tostring(ti) .. '/' .. tostring(l) .. '/' .. tostring(h) .. '/' .. tostring(done) .. '; ' end "
             "return 'qdump n=' .. GetNumQuestLogEntries() .. ' ' .. s")
# Two's party unit by name (a18p's idea: the slot is not assumed), then his combat flag, whether One's client holds him (a unit it
# does not hold has no fresh flags) and whether he is beyond 30 yd (CheckInteractDistance 4)
LUA_TWO = ("function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end "
           "return nil end return 'helpers'")
TWO_STATE = ("local u = trttwo() if not u then return 'two=none' end return 'two=' .. (UnitAffectingCombat(u) and 'combat' or 'calm') .. "
             "' vis=' .. (UnitIsVisible(u) and 1 or 0) .. ' far=' .. (CheckInteractDistance(u, 4) and 0 or 1)")
TWO_IN = "local u = trttwo() return (u and UnitAffectingCombat(u)) and true or false"
ENGRYSS_READ = ("if UnitName('target') ~= 'Grovetender Engryss' then return 'engryss=none' end if UnitIsDead('target') then return 'engryss=dead' end "
                "return 'engryss=alive'")


def gossip_open(tag):
    """The open gossip frame: its flag, the option count and the start of its text. Read a moment after a click."""
    return ("local o = { GetGossipOptions() } local t = string.gsub(tostring(GetGossipText()), '%%s+', ' ') "
            "return '%s open=' .. (GossipFrame:IsVisible() and 1 or 0) .. ' options=' .. (table.getn(o) / 2) .. "
            "' text=' .. (string.len(t) > 0 and 'yes' or 'none') .. ' ' .. string.sub(t, 1, 200)" % tag)


def cg_setup(text, boss=None, w2="warrior", pre=(), extra=(), checks=(), summon=False):
    """Setup, a control step. GM and god on, out, unbound, a new instance by the entrance hop (5004's landing; no door), then
    (summon) the second player, W1 (the instance store), W2 (`.npc aiinfo` at a Groveweald Warrior, or at the boss when
    `w2 == "boss"`), `pre`, the hop to the boss `boss` = (guid, entry, name) with its `seen` premise, `extra`. Ends with GM on."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    a, chk = new_instance("", ENTRANCE, "the entrance landing (Crescent Grove has no door): a new instance")
    acts += a
    if summon:
        acts += [mark("sm"), say(".summon Two", "FALLBACK, setup: the second player stands at the entrance landing (a bot cannot walk in "
                                                 "behind One before the instance exists)"), w(4),
                 say(".combatstop Two", "FALLBACK, setup: Two is out of combat"), w(1),
                 say(".bot strategy +stay Two", "FALLBACK, setup: Two stays where he stands, about 71 yd from the pull"), w(2),
                 lua(LUA_TWO, "the card's Lua helper: Two's party unit by name"),
                 lua("return 'roster two=' .. tostring(trttwo())"), w(1)]
        chk.append(E("roster two=party", "lua", after="sm", within=14, mn=1, premise=True,
                     quote="Two is in One's party (the zone-pull read is his party unit's combat flag); otherwise cannot judge"))
    acts += [say(".debug instancedata 0 1", "FALLBACK, setup: W1, the world proof (SHEET 1.4): write slot 0 ..."), w(2),
             mark("w"), say(".debug instancedata 0", "... and read it back: 0 on a C++ world (no SetData); a rows world has no store on this map"),
             wait_for("chat", "nstance data", 20, after="w")]
    chk.append(E("Instance data 0 = 0", "chat", any_=["This map has no instance data."], after="w", within=22, mn=1, premise=True,
                 quote="W1: `.debug instancedata` answers (0: the C++ module's store, which keeps no data; no store: a rows world, "
                       "whose rows need none); neither, and the world cannot be judged"))
    w2_q = ("W2: the unit answers `.npc aiinfo` with EventAI (the as_rows is on the world) or the default AggressorAI (without it); "
            "neither, and the world cannot be judged")
    if boss:
        bguid, bentry, bname = boss
        hop_boss = [mark("bh"), say(".go creature %d" % bguid, "FALLBACK, setup: %s's spawn (Crescent Grove has no door, nothing is passed)" % bname),
                    w(5)]
        seen_boss = E("seen %d hp" % bentry, after="in", within=90, mn=1, premise=True,
                      quote="a new instance: the wire's first look at %s at his spawn; otherwise cannot judge" % bname)
    if w2 == "boss":
        acts += hop_boss + lab_proof(bname)
        chk += [seen_boss]
    else:
        acts += [mark("wh"), say(".go creature %d" % WARRIOR, "FALLBACK, setup: the Groveweald Warrior at the entrance side (W2 is read at a "
                                                              "unit the base gives no AI name)"), w(5)]
        chk.append(E("seen 92100 hp", after="in", within=60, mn=1, premise=True,
                     quote="a new instance: the wire's first look at the Groveweald Warrior; otherwise cannot judge"))
        acts += lab_proof(WARRIOR_NAME)
    chk.append(E("AIName: EventAI", "chat", any_=["AggressorAI"], after="ai", within=22, mn=1, premise=True, quote=w2_q))
    acts += list(pre)
    if boss and w2 != "boss":
        acts += hop_boss
        chk.append(seen_boss)
    acts += list(extra)
    chk += list(checks)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def engage_cg(stand, name, waited, mk="p", ma="a"):
    """The pull as a player (SHEET 5.1): One hops to the stand point with GM on, `.gm off` there, the mark `p`, he picks the unit and
    walks in (the runner's own walk and hold; the hold presses no Attack): the unit's aggro radius (5 yd at this level gap) pulls
    him on the walk. A silent grace loop waits up to 10 s for that (SHEET 5.1); only then does the fallback loop say a GM hit (spell form,
    1 point) while the unit is still out of combat (`pull_loops`). Then the pull is waited for: `attack start by <waited> on
    <anyone>`, the mark `a`. The melee stops at once: a hold would kill a 3.5-18k unit inside the windows being read."""
    return [say(STAND(*stand), FALL_STAND), w(5)] + player() + \
        [mark(mk), pick_alive(name), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(waited), 10, after=mk), mark(ma), MELEE_OFF]


FALL_SPAWN = ("FALLBACK, setup: the pull at the spawn itself (round 1, SHEET 9.4: the stand point 8 yd east is off this boss's floor, "
              "One fell through or below it and no swing reached)")


def engage_at_spawn(guid, name, waited, mk="p", ma="a"):
    """The pull for a boss whose stand point is off his floor (round 1, SHEET 9.4): One hops onto the spawn with GM on, the mark `p`
    comes before `.gm off` (the aggro is at once there), then the pick, the hold and `pull_loops` as in `engage_cg`."""
    return gm_on() + [say(".go creature %d" % guid, FALL_SPAWN), w(5), mark(mk)] + player() + \
        [pick_alive(name), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(waited), 10, after=mk), mark(ma), MELEE_OFF]


def pull_loops():
    """SHEET 5.1's pull, review F1: the walk-in pull first (a silent grace loop, 0.5 s ticks, up to 10 s), then the GM-hit fallback
    (1 s ticks, up to 4; the `until` checks before it says). One loop with the say on its first tick made every pull a GM hit:
    the check came before the 8 yd walk had ended."""
    return [until(IN_COMBAT, every=0.5, mx=20),
            until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB)]


def prem_att(entry, nm, since="p"):
    return E(att(entry), after=since, within=24, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)


def yell_checks(rid_y, yell, rid_s, sound, nm, after="p", before="y", what="yells it"):
    """A yell and its sound, once each (D2: a C++ world carrying the as_rows shows them twice, a rows defect)."""
    return [E(yell, "chat", after=after, before=before, mn=1, mx=1,
              quote="%s: %s once (C++ `MonsterYell` or the rows' broadcast text, the same string; D2: not twice)" % (rid_y, what)),
            E("sound 2d %d" % sound, after=after, before=before, mn=1, mx=1,
              quote="%s: and %s plays sound %d once (`PlayDirectSound` or `DoScriptText`'s broadcast sound; D2)" % (rid_s, nm, sound))]


def hold_marks(first_wait, second_wait):
    """After the mark `a`: wait, the mark `y` (a+first_wait), wait, the end mark `pe`."""
    return [w(first_wait), mark("y"), w(second_wait), mark("pe")]


def boss_kill(name, entry, mk="d", hold=5):
    """The gated kill: the pick is proven by the loop (a Lua .damage hits the old selection), `.damage <max HP * 1.3> 1 585` every
    second until the client sees the corpse. The mark `d` is right before the first hit; the end mark `de` closes the step."""
    return gm_kill(name, entry, mk, hold) + [mark("de")]


# ================================================================ cg-engryss (W1, W2, EL1, EL2, EN1-EN8)
def engryss_card():
    setup = cg_setup("a new Crescent Grove instance; the world proof (W1, W2) is taken; Engryss's spawn is seen; One stands at it with GM on",
                     boss=(2565832, 92107, ENGRYSS))
    a = engage_cg((266.3, -158.4, 276.3), ONE_EYE, 92105) + hold_marks(4, 10)
    ln = att(92107)
    c = [prem_att(92105, "Elder 'One Eye'"),
         E(ln, after="p", within=24, mn=1,
           quote="EL1: One's pull of One Eye brings Engryss (`creature_linking_template` 92105 -> 92107, flag 2: an Elder's aggro pulls the master)")] + \
        yell_checks("EN1", "I am the leader of the tribes", "EN2", 30268, "Engryss", what="Engryss yells it") + [
        TS(ln, 12057, 92107, 3, 3, "EN6: Strike 12057 on the victim at 4 s, every 8 s (base list 201058)"),
        TS(ln, 10101, 92107, 7, 3, "EN7: Knock Away 10101 at 8 s, every 10-12 s (base list 201058)")]
    pull = Step("Pull", "One pulls Elder 'One Eye' as a player from 16 yd off Engryss: Engryss comes by the link, yells and plays his sound once, "
                        "and opens with Strike and Knock Away (EL1, EN1, EN2, EN6, EN7)", a, c)
    a = [pick_alive(ENGRYSS), w(0.5), FACE] + hp_to(ENGRYSS, 48, "h0", "h", 1500) + [w(3), mark("hx"), w(23), mark("he")]
    c = [E("The Furbolg must survive!", "chat", after="h0", before="hx", mn=1, mx=1,
           quote="EN5: at 50 % he says it once (base event 2200008, text 30005; the window opens before the push, which crosses 50 % "
                 "a tick before the mark `h`)"),
         E("9839 by 92107", after="h", before="he", mn=1,
           quote="EN8: Rejuvenation 9839 from 14 s, every 24 s, on the friend missing most (> 50 %, himself included): "
                 "inside h..h+26 under 50 % (base list 201058, target 15)"),
         E("14900 by 92105", any_=["14900 by 92106"], after="h", before="he", mn=1,
           quote="EL2: an Elder's Chain Heal 14900 on the friend missing more than 50 % (base list 201069, target 15), inside h..h+26")]
    half = Step("Half", "Engryss is pushed under 50 % by GM hits: he says his line once, heals himself (Rejuvenation) and an Elder heals him "
                        "(Chain Heal) (EN5, EN8, EL2)", a, c)
    a = gm_kill(ONE_EYE, 92105, hold=1) + gm_kill(BLACKMAW, 92106, hold=1) + gm_kill(ENGRYSS, 92107, "d", 5) + [mark("de")]
    c = yell_checks("EN3", "I.. I can see clearly now", "EN4", 30270, "Engryss", after="d", before="de", what="Engryss yells his death line")
    death = Step("Death", "the Elders die to GM hits (their fight is not the card's), Engryss to a gated kill: his death yell and sound, once (EN3, EN4)", a, c)
    return finish(setup, [pull, half, death])


add("cg-engryss", "Engryss", "Crescent Grove: Grovetender Engryss and the Elders, the link, the yells and sounds, Strike, Knock Away and the heals "
    "(EL1, EL2, EN1-EN8)", engryss_card(), 150, "both",
    header=["Measures EL1, EL2, EN1-EN8 (SHEET 1.5). One Eye is pulled as a player from the east (16 yd off Engryss) and the pull waits for "
            "One Eye's attack start; Engryss joins by the link (an Elder's aggro pulls the master, flag 2; EL1 is a clause, so a missing link "
            "is a red, not a stopped timeline; Engryss, 11 yd from One Eye, may also come by assistance: the same line), yells once and plays 30268 once (D2: a C++ world that carries the as_rows shows "
            "both twice), and casts Strike and Knock Away on his timers (windows counted from his first attack start). One's swing stops at "
            "the pull (the fight is read, not won). The Half step pushes Engryss under 50 % by GM hits (FALLBACK): his 50 % line once, "
            "Rejuvenation and an Elder's Chain Heal inside the 26 s after. The Elders then die to GM hits and Engryss to a gated kill: his "
            "death yell and sound 30270 once. This card replaces a01c and a01i3."],
    timeout=300)


# ================================================================ cg-alathea (W1, W2, AL1-AL3)
def alathea_card():
    setup = cg_setup("a new Crescent Grove instance; the world proof is taken at High Priestess A'lathea (W2 at her); One stands at her spawn with GM on",
                     boss=(2565836, 92108, ALATHEA), w2="boss")
    # round 1 (SHEET 9.4): from STAND(-308.9, -307.7, 295.9) One dropped off her level, she evaded the GM-hit pull and cast nothing
    a = engage_at_spawn(2565836, ALATHEA, 92108) + [w(4), mark("y"), w(5), say(".gps", GPS), w(1), mark("ye"), w(1), mark("pe")]
    ln = att(92108)
    c = [prem_att(92108, "High Priestess A'lathea"),
         TS(ln, 25298, 92108, 0, 7, "AL2: Starfire 25298 from 1 s, every 5 s (a cast; base list 201059)"),
         TS(ln, 23380, 92108, 4, 3, "AL1: Moonfire 23380 at 5 s, every 14 s (base list 201059)"),
         F("sound 2d ", after="p", before="ye",
           quote="AL3: she plays no sound at the pull (no C++ case in `inst:32-50`, no rows TALK: `rows:79` is the zone pull only); the .gps chat "
                 "line at a+9 closes the window")]
    fight = Step("Fight", "A'lathea is pulled as a player at her spawn and held 10 s: Moonfire and Starfire on their timers, no yell sound (AL1-AL3)", a, c)
    a = boss_kill(ALATHEA, 92108)
    c = [E("hp- 92108 0/", after="d", within=10, mn=1, premise=True,
           quote="the gated kill lands (the card's own end, no SHEET clause; she has no death line: no C++ case, no rows death rule)")]
    death = Step("Death", "a gated kill of A'lathea (the card's end)", a, c, control=True)
    return finish(setup, [fight, death])


add("cg-alathea", "Alathea", "Crescent Grove: High Priestess A'lathea, Moonfire and Starfire, and no yell sound (AL1-AL3)", alathea_card(), 80, "both",
    header=["Measures AL1-AL3 (SHEET 1.6). W2 is read at her (she has no base AI name: EventAI with the as_rows, AggressorAI without). She "
            "is pulled as a player at her spawn (round 1: the stand point 8 yd east is off her floor, SHEET 9.4); Starfire and Moonfire are read on their timers from her first attack start; a forbid on any `sound 2d` from "
            "the pull to a+10 (a `.gps` chat line inside the window) reads that she plays none."],
    timeout=200)


# ================================================================ cg-ranathos (W1, W2, KR1-KR7, KR9)
def ranathos_card():
    setup = cg_setup("a new Crescent Grove instance; the world proof is taken; Ranathos's spawn and the six Deranged Ancients are seen; "
                     "One stands at his spawn with GM on", boss=(2565835, 92109, RANATHOS),
                     checks=[E("seen 92117 hp", after="in", within=90, mn=6, premise=True,
                               quote="KR9: the six Deranged Ancients (77-96 yd off his stand point, inside the 250 yd view) are streamed "
                                     "to One; otherwise their attack starts cannot be counted")])
    a = engage_cg((122.6, 67.9, 230.4), RANATHOS, 92109) + hold_marks(4, 19)
    ln = att(92109)
    c = [prem_att(92109, "Keeper Ranathos")] + \
        yell_checks("KR1", "What? Who..Who are you?", "KR2", 30256, "Ranathos", what="Ranathos yells it") + [
        TS(ln, 6780, 92109, 0, 5, "KR6: Wrath 6780 from 1 s, every 2 s (main ranged; base list 201060)"),
        TS(ln, 11922, 92109, 0, 4, "KR7: Entangling Roots 11922 at 1 s, every 15-20 s (triggered; base list 201060)"),
        E("attack start by 92117", after="p", before="y", mn=6,
          quote="KR9: his pull brings all six Deranged Ancients from the whole map (linking 92117 -> 92109, flag 1, range 0: each slave's "
                "AttackStart at the master's first aggro); from the pull, not from his own line (the same tick may write theirs first)")]
    pull = Step("Pull", "Ranathos is pulled as a player and held 23 s: his yell and sound once, Wrath, Roots, and the Deranged Ancients "
                        "come (KR1, KR2, KR6, KR7, KR9)", a, c)
    a = [pick_alive(RANATHOS), w(0.5), FACE] + hp_to(RANATHOS, 48, "h0", "h", 1800) + [w(3), mark("hx"), w(1), mark("he")]
    c = [E("The Grove must be protected!", "chat", after="h0", before="hx", mn=1, mx=1,
           quote="KR5: at 50 % he says it once (base event 2200009, text 30006; the window opens before the push)")]
    half = Step("Half", "Ranathos is pushed under 50 % by GM hits: his line, once (KR5)", a, c)
    a = boss_kill(RANATHOS, 92109)
    c = yell_checks("KR3", "We must.. Stop.. The shadow", "KR4", 30258, "Ranathos", after="d", before="de", what="Ranathos yells his death line")
    death = Step("Death", "a gated kill of Ranathos (the Ancients are left): his death yell and sound, once (KR3, KR4)", a, c)
    return finish(setup, [pull, half, death])


add("cg-ranathos", "Ranathos", "Crescent Grove: Keeper Ranathos, the Deranged Ancients, his yells and sounds, Wrath and Roots (KR1-KR7, KR9)",
    ranathos_card(), 120, "both",
    header=["Measures KR1-KR7 and KR9 (SHEET 1.7); KR8 (Regrowth 8941, slot 3, not triggered) is unobservable with One alone: Wrath (slot 1, "
            "a 2 s cast every 2 s) takes every 1.2 s tick of `DoSpellsListCasts`, which skips a non-triggered spell while he casts (round 1, "
            "SHEET 9.4: 0 Regrowth in 37 s on both worlds). Ranathos is pulled as a player; the six Deranged Ancients come by the link (KR9 `mn 6`: the Setup's "
            "premise proves all six streamed, 77-96 yd off, inside the 250 yd view). His yells and sounds are read once each (D2). The 50 % line is read from a "
            "mark before the GM push to a mark 3 s after the push is under 48 % (the push crosses 50 % a tick before the mark `h`)."],
    timeout=300)


# ================================================================ cg-fenektis (W1, W2 at him, FK1-FK7)
def fenektis_card():
    setup = cg_setup("a new Crescent Grove instance; the world proof is taken at Fenektis (W2 at him: no base AI name); One stands at his spawn with GM on",
                     boss=(2566182, 92111, FENEKTIS), w2="boss")
    # round 1 (SHEET 9.4): STAND(-510.1, 62.3, 328.7) fell 120 yd ([UNDERMAP] z 207 / 206 on both worlds): no swing, no melee spell
    a = engage_at_spawn(2566182, FENEKTIS, 92111) + hold_marks(4, 28)
    ln = att(92111)
    c = [prem_att(92111, "Fenektis")] + \
        yell_checks("FK1", "We will serve at the Master's will!", "FK2", 30252, "Fenektis", what="Fenektis yells it") + [
        TS(ln, 15667, 92111, 3, 3, "FK5: Sinister Strike 15667 at 4 s, every 6-8 s (base list 201062)"),
        TS(ln, 7357, 92111, 7, 3, "FK6: Poisonous Stab 7357 at 8 s, every 18 s (base list 201062)"),
        TS(ln, 13877, 92111, 27, 3, "FK7: Blade Flurry 13877 at 28 s, every 15 s (base list 201062)")]
    fight = Step("Fight", "Fenektis is pulled as a player at his spawn and held 32 s: his yell and sound once, Sinister Strike, Poisonous Stab and Blade Flurry (FK1, FK2, FK5-FK7)", a, c)
    a = boss_kill(FENEKTIS, 92111)
    c = yell_checks("FK3", "You think.. This.... Is the end?", "FK4", 30253, "Fenektis", after="d", before="de", what="Fenektis yells his death line")
    death = Step("Death", "a gated kill of Fenektis: his death yell and sound, once (FK3, FK4)", a, c)
    return finish(setup, [fight, death])


add("cg-fenektis", "Fenektis", "Crescent Grove: Fenektis the Deceiver, his yells and sounds, Sinister Strike, Poisonous Stab and Blade Flurry (FK1-FK7)",
    fenektis_card(), 100, "both",
    header=["Measures FK1-FK7 (SHEET 1.8). W2 is read at him (no base AI name: EventAI with the as_rows, AggressorAI without; both run the spell list "
            "the same, D5). He is pulled as a player at his spawn (round 1: the stand point 8 yd east falls through his floor, SHEET 9.4) and held 32 s so Blade Flurry (28 s) falls in its window; One's swing stops at the pull."],
    timeout=250)


# ================================================================ cg-raxxieth (W1, W2, RX1-RX7, RX9)
def raxxieth_card():
    pre = [lua(LUA_Q, "the card's Lua helpers: the quest log read and the dungeon's quest title by faction"),
           lua("TargetUnit('player') return 'self'", "the GM command's target is One himself"), w(0.5),
           lua("local q = 40147 if trtal() then q = 40091 end "
               "SendChatMessage('.quest add ' .. q, 'SAY') return 'quest add ' .. q",
               "FALLBACK, setup: 40091 The Crescent Grove (Alliance) / 40147 Rooting Out Evil (Horde) by a GM command (the givers stand outside)"),
           w(1.5), clear_target(), w(0.5), mark("qa"), lua("return trtq(trtqt())"), w(1)]
    setup = cg_setup("a new Crescent Grove instance; the world proof is taken; the dungeon's quest is in the log, not done; One stands at Raxxieth's spawn with GM on",
                     boss=(2566312, 92110, RAXXIETH), pre=pre,
                     checks=[E("qlog done=nil", "lua", after="qa", within=4, mn=1, premise=True,
                               quote="RX9: the quest is in the log and not done before the kill; otherwise cannot judge")])
    a = engage_cg((-659.3, -390.5, 352.4), RAXXIETH, 92110) + hold_marks(4, 10)
    ln = att(92110)
    c = [prem_att(92110, "Master Raxxieth")] + \
        yell_checks("RX1", "Do you think you can withstand the might", "RX2", 30271, "Raxxieth", what="Raxxieth yells it") + [
        TS(ln, 15579, 92110, 3, 3, "RX6: Cleave 15579 at 4 s, every 8 s (base list 201061)"),
        TS(ln, 12471, 92110, 9, 3, "RX7: Shadow Bolt 12471 at 10 s, every 12 s (triggered; base list 201061)")]
    pull = Step("Pull", "Raxxieth is pulled as a player and held 14 s: his yell and sound once, Cleave and Shadow Bolt (RX1, RX2, RX6, RX7)", a, c)
    a = [pick_alive(RAXXIETH), w(0.5), FACE] + hp_to(RAXXIETH, 48, "h0", "h", 2200) + [w(3), mark("hx"), w(1), mark("he")]
    c = [E("Your interference will not stop us!", "chat", after="h0", before="hx", mn=1, mx=1,
           quote="RX5: at 50 % he says it once (base event 2200010, text 30007; the window opens before the push)")]
    half = Step("Half", "Raxxieth is pushed under 50 % by GM hits: his line, once (RX5)", a, c)
    # round 1 (SHEET 9.4): `qlog absent` 4.7 s after the kill on both worlds; the read now waits up to 10 s on the log (rfd's way),
    # dumps the whole log for the reviewer and asks the server (`.quest status`, Commands.cpp:4269) by a self pick
    a = boss_kill(RAXXIETH, 92110, hold=3) + [
        until("return trtq(trtqt()) == 'qlog done=1'", every=1, mx=10), mark("qc"), lua("return trtq(trtqt())"),
        lua(LUA_QDUMP, "the whole quest log, for the reviewer"),
        lua("TargetUnit('player') return 'self'", "the GM command's target is One himself"), w(0.5), mark("qs"),
        lua("local q = 40147 if trtal() then q = 40091 end "
            "SendChatMessage('.quest status ' .. q, 'SAY') return 'quest status ' .. q", "FALLBACK, a GM read: the quest as the server holds it"),
        w(2.5), mark("qe"), clear_target(), w(0.5)]
    c = yell_checks("RX3", "My death.. Means little in the grand scheme", "RX4", 30273, "Raxxieth", after="d", before="de", what="Raxxieth yells his death line") + [
        E("qlog done=1", "lua", after="qc", before="qe", mn=1,
          quote="RX9: his death counts for the dungeon's quest (40091 / 40147: kill 92110 x1) in the quest log"),
        E("Quest ID: 40147 - [COMPLETE]", "chat", any_=["Quest ID: 40091 - [COMPLETE]"], after="qs", before="qe", mn=1,
          quote="RX9: the same, as the server holds it (`.quest status`)")]
    death = Step("Death", "a gated kill of Raxxieth: his death yell and sound once, and the dungeon's quest is done in the log (RX3, RX4, RX9)", a, c)
    return finish(setup, [pull, half, death])


add("cg-raxxieth", "Raxxieth", "Crescent Grove: Master Raxxieth, his yells and sounds, Cleave, Shadow Bolt and the dungeon's quest (RX1-RX7, RX9)",
    raxxieth_card(), 120, "both",
    header=["Measures RX1-RX7 and RX9 (SHEET 1.9); RX8 (Flamestrike needs a second target) is unobservable with One alone. The quest 40091 (Alliance) / "
            "40147 (Horde) is added by a GM command per One's race (FALLBACK: the givers stand outside) and read as done in the quest log "
            "after the kill (waited for up to 10 s, the whole log dumped) and as `[COMPLETE]` by `.quest status` (round 1, SHEET 9.4)."],
    timeout=300)


# ================================================================ cg-wardens (W1, W2, WD1, WD2)
def warden_steps():
    steps = []
    for n, (nm, guid, entry, pos) in enumerate([(LIFEROOT, 2566098, 92128, (-6.2, -96.0, 293.1)),
                                                (TREESHADE, 2566099, 92129, (-50.7, 27.3, 297.4))], 1):
        p, a_ = "p%d" % n, "a%d" % n
        a = gm_on() + [mark("h%d" % n), say(".go creature %d" % guid, "FALLBACK, setup: %s's spawn (Crescent Grove has no door)" % nm), w(5)]
        a += engage_cg(pos, nm, entry, p, a_)
        a += [w(9), mark("pe%d" % n)] + gm_kill(nm, entry, "d%d" % n, 2) + [mark("de%d" % n)]
        ln = att(entry)
        c = [E("seen %d hp" % entry, after="h1", within=20, mn=1, premise=True,
               quote="the wire's first look at %s at Liferoot's spawn hop (Treeshade, 131 yd off, is streamed there: his own hop "
                     "shows no new look); otherwise cannot judge" % nm),
             prem_att(entry, nm, p),
             T(ln, "6780 by %d" % entry, 0, 5, "WD1: Wrath 6780 from 1 s, every 3 s (base list 201079)", since=p),
             T(ln, "20654 by %d" % entry, 5, 3, "WD2: Entangling Roots 20654 at 6 s, every 26-30 s (base list 201079)", since=p)]
        steps.append(Step(nm.split()[1], "%s is pulled as a player and held 10 s: Wrath and Entangling Roots on their timers, then a gated kill (WD1, WD2)" % nm, a, c))
    return steps


def wardens_card():
    setup = cg_setup("a new Crescent Grove instance; the world proof (W1, W2) is taken at the entrance side", w2="warrior")
    return finish(setup, warden_steps())


add("cg-wardens", "Wardens", "Crescent Grove: Warden Liferoot and Warden Treeshade, Wrath and Entangling Roots (WD1, WD2)", wardens_card(), 90, "both",
    header=["Measures WD1 and WD2 (SHEET 1.10) on both Wardens (list 201079). Each is pulled as a player from its own stand point and held 10 s "
            "from its first attack start, then killed by a gated kill (FALLBACK) so the next fight starts clean."],
    timeout=250)


# ================================================================ cg-zone-pull (W1, W2, ZP1, ZP3), two players
def zone_pull_card():
    setup = cg_setup("a new Crescent Grove instance for the group; Two is summoned to the entrance landing and stays; the world proof is taken", summon=True)
    a = gm_on() + [say(STAND(500.9, 80.7, 261.9), FALL_STAND + " (the Warrior 2566322's east side, about 71 yd from Two)"), w(5),
                   mark("pk"), lua(TWO_STATE), w(1), mark("pke")]
    c = [E("two=calm", "lua", after="pk", before="pke", mn=1, premise=True, quote="ZP1: Two is not in combat before the pull; otherwise cannot judge"),
         E("vis=1 far=1", "lua", after="pk", before="pke", mn=1, premise=True,
           quote="ZP1: and One's client holds him (fresh flags) beyond 30 yd (the entrance landing, about 71 yd off); otherwise cannot judge")]
    park = Step("Park", "Two stands at the entrance landing, calm and about 71 yd from One, who stands beside a Groveweald Warrior (ZP1 premises)", a, c)
    a = player() + [mark("p"), pick_alive(WARRIOR_NAME), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(92100), 10, after="p"), mark("a"), MELEE_OFF,
         until(TWO_IN, every=0.5, mx=12), mark("z1"), lua(TWO_STATE), w(1), mark("pe")]
    c = [prem_att(92100, "the Warrior"),
         E("vis=1 far=1", "lua", after="z1", before="pe", mn=1, premise=True,
           quote="ZP1: Two is still held by One's client and still beyond 30 yd at the read (a far pull, not a walk-in); otherwise cannot judge"),
         E("two=combat", "lua", after="z1", before="pe", mn=1,
           quote="ZP1: Two, about 71 yd off, is in combat within 6 s of the pull (the zone pull: C++ `OnCreatureEnterCombat` on every aggro since "
                 "CG2 e293b0bd1, the rows' command 49 with the initial pulse; equal, D1)")]
    pull = Step("Pull", "One pulls a Groveweald Warrior as a player: the group's far member is pulled into the fight (ZP1)", a, c)
    a = [w(9), mark("z3"), lua(TWO_STATE), w(1), mark("z3e")] + gm_kill(WARRIOR_NAME, 92100, "d", 2) + \
        [say(".combatstop Two", "FALLBACK, setup: the group's far member lets go"), w(1),
         say(".bot strategy -stay Two", "FALLBACK, setup: Two follows again (+stay is saved with the bot)"), w(1), mark("de")]
    c = [E("vis=1 far=1", "lua", after="z3", before="z3e", mn=1, premise=True,
           quote="ZP3: Two is still held by One's client and beyond 30 yd; otherwise cannot judge"),
         E("two=combat", "lua", after="z3", before="z3e", mn=1,
           quote="ZP3: and Two is still in combat about 12 s into the fight (on the Warrior's threat list; the 3 s re-pulse, `Creature.cpp:930`; equal, D1)")]
    held = Step("Held", "the fight lasts: Two is still in combat about 12 s after the pull (ZP3); the Warrior then dies to a gated kill", a, c)
    return finish(setup, [park, pull, held])


add("cg-zone-pull", "_events", "Crescent Grove: the zone pull, a far player of the group pulled into a trash fight (ZP1, ZP3)", zone_pull_card(), 100, "both",
    header=["Measures ZP1 and ZP3 (SHEET 1.11) with two players: One (the login) and the bot Two, grouped by trt's Parta step (in Stormwind: a "
            "fresh group has no 802 bind, so the Setup's unbind and entrance give a new instance). Two is summoned to the entrance landing and kept "
            "there (`+stay`), about 71 yd from the pull. One pulls a Groveweald Warrior as a player. The read is Lua on One's client: Two's party unit "
            "found by name, its `UnitAffectingCombat`, `UnitIsVisible` (the client holds him: Two is streamed at 71 yd, inside the 250 yd view) and "
            "`CheckInteractDistance(u, 4)` (beyond 30 yd); the wire has no line for a player's combat flag. The expected value is `two=combat` on "
            "BOTH worlds (D1 is equal since CG2 e293b0bd1: a C++ world must carry it). A run stopped inside the card leaves Two's `+stay` saved: "
            "`.bot strategy -stay Two` by hand."],
    companion=["Two"], timeout=250)


# ================================================================ cg-friends (W1, W2, FR1, FR2)
def friends_card():
    setup = cg_setup("a new Crescent Grove instance; the world proof is taken; One stands between Daelus and Inuvias, a player",
                     extra=[say(".go xyz -523.0 -393.0 312.6 802", "FALLBACK, setup: between the two friendly NPCs (Crescent Grove has no door)"), w(5)] + player())
    steps = []
    for tag, nm, guid, menu, spot in (("daelus", "Swordsman Daelus", 2567388, 60180, (-524.2, -394.3)),
                                      ("inuvias", "Inuvias Brightlance", 2567387, 60181, (-523.0, -398.4))):
        rid = "FR1" if tag == "daelus" else "FR2"
        a = [walk_to(spot[0], spot[1], "a player's walk into reach of %s (3 yd)" % nm), w(1), pick(nm, mx=6), FACE,
             click(guid), w(1.5), mark("g" + tag), lua(gossip_open(tag)), w(1), mark("ge" + tag),
             lua("CloseGossip() return 'closed'"), w(1)]
        c = [E("%s open=1" % tag, "lua", after="g" + tag, before="ge" + tag, mn=1,
               quote="%s: a click on %s opens his gossip frame (menu %d); the Lua line also records the options and the text for the reviewer" % (rid, nm, menu)),
             E("text=yes", "lua", after="g" + tag, before="ge" + tag, mn=1, quote="%s: and the frame has a greeting text" % rid)]
        steps.append(Step(nm.split()[0], "One walks to %s and clicks him: his gossip opens (%s)" % (nm, rid), a, c))
    return finish(setup, steps)


add("cg-friends", "_dungeon", "Crescent Grove: Swordsman Daelus and Inuvias Brightlance open their gossips (FR1, FR2)", friends_card(), 60, "both",
    header=["Measures FR1 and FR2 (SHEET 1.12). One walks to each friendly NPC and clicks him; the gossip frame is read (open flag, option count, "
            "text present). The exact menu text is SHEET 6 point 12: the clauses read that the frame opens with a text, and the Lua line "
            "records the text and the options for the reviewer."],
    timeout=150)


# ================================================================ cg-reload (W1, W2, L1, X1, X2)
def reload_card():
    setup = cg_setup("a new Crescent Grove instance; the world proof is taken at the entrance side", w2="warrior")
    a = gm_on() + [say(".go creature 2565832", "FALLBACK, setup: Engryss's spawn (the Elders stand beside him)"), w(5)] + \
        gm_kill(ONE_EYE, 92105, hold=1) + gm_kill(BLACKMAW, 92106, hold=1) + gm_kill(ENGRYSS, 92107, hold=3) + \
        [lua("ClearTarget() TargetByName('Grovetender Engryss', true) return 'asked'"), w(1), mark("e0"),
         lua(ENGRYSS_READ), w(1), mark("e1"), clear_target(), mark("de")]
    c = [E("engryss=dead", "lua", after="e0", before="e1", mn=1, premise=True,
           quote="L1: Engryss is dead before the load (the Elders and he died to GM hits: their fight is cg-engryss's); otherwise cannot judge")]
    done = Step("Done", "Engryss and the Elders die to GM hits (FALLBACK): the state to carry across a load", a, c)
    a = gm_on() + [say(ENTRANCE, "FALLBACK, setup: back to the entrance landing (the walk through the grove is not what the card tests)"), w(5)] + \
        player() + [walk_to(585.6, 96.7, "a player's walk onto the exit triggers 5005 / 5012 (585.6 96.7, radius 3)"),
                    until("return not IsInInstance()", every=1, mx=20, mk="xo"), w(3), say(".gps", GPS), w(2), mark("xoe")]
    c = [E("Map: 1 (Kalimdor)", "chat", after="xo", before="xoe", mn=1,
           quote="X2: the exit triggers 5005 / 5012 land outside on map 1 (the `.gps` reply) ..."),
         E("Y: -1272.6", "chat", after="xo", before="xoe", mn=1,
           quote="X2: ... at 1722 -1272.6 (the `.gps` reply; its X is ground-snapped, 1721.965 in round 1, so the Y is read)")]
    out = Step("Out", "One walks out through the exit triggers: he lands at the outside point (X2)", a, c)
    a = [w(25, "outside for the instance's unload delay (Instance.UnloadDelay 20000 ms on i2 / i3)"),
         walk_to(1689.8, -1272.2, "a player's walk onto the entrance trigger 5004 (1689.78 -1272.15, radius 3, 32 yd west of the landing)"),
         until("return IsInInstance()", every=1, mx=25, mk="xi"), w(2), say(".gps", GPS), w(2), mark("xie")]
    c = [E("X: 579", "chat", after="xi", before="xie", mn=1, quote="X1: the entrance trigger 5004 lands inside at 579.13 90.7 (the `.gps` reply)")]
    inn = Step("In", "One walks back in through the entrance trigger: he lands at the entrance landing (X1)", a, c)
    a = [w(8)] + gm_on() + [say(".go creature 2565832", "FALLBACK, a GM read: Engryss's spawn, where his corpse or his absence is read"), w(5),
                            lua("ClearTarget() TargetByName('Grovetender Engryss', true) return 'asked'"), w(1), mark("rd"),
                            lua(ENGRYSS_READ), w(1), mark("rde"), clear_target()]
    c = [E("engryss=dead", "lua", any_=["engryss=none"], after="rd", before="rde", mn=1,
           quote="L1: after the load Engryss is still dead (a corpse) or not spawned (the core's saved respawn time, 604800 s); alive is the defect")]
    reads = Step("Reads", "after the load Engryss stays dead (L1)", a, c)
    return finish(setup, [done, out, inn, reads])


add("cg-reload", "_dungeon", "Crescent Grove: a load across an exit and an entrance, the triggers and Engryss staying dead (L1, X1, X2)", reload_card(), 150, "reload",
    header=["Measures L1, X1 and X2 (SHEET 1.14, 1.15). Engryss and the Elders die to GM hits; One leaves through 5005 / 5012, waits out the unload "
            "delay and comes back through 5004; the `.gps` after each trigger names where he landed; Engryss is read dead or absent after the load. "
            "Run on i2 / i3 only (Instance.UnloadDelay 20000 ms; 1800000 on i1, w1, w2)."],
    runs=("i2", "i3"), timeout=420)


# ================================================================ cg-strongbox (SB1)
# Lock 43 (the lab’s section 6 point 9, maintainer 1d1d0d40): one slot, lock type 13 'Open Kneeling', no key, no skill: the player's click
# opens it (the client casts the kneel-open itself). The template's flags 4 (interact condition): the box is usable only while the
# loot holds a quest item for One, so 40326 "Kalanar's Mallet" goes into the log first (`.quest add` checks no race; the premise reads the log).
# Review 9.3: the click is a gameobject's (`click_object`); the `.quest` lines go to One by a self pick (a GM command without a name
# takes the server's selection, Chat.cpp:3512 GetSelectedPlayer, and a creature there answers "player not found"); the premise is
# `qlog done=nil` (a complete 40326 is not INCOMPLETE: no activate bit, no drop, Player.cpp:16405).
STRONGBOX, MALLET, MALLET_Q = 5001319, 60472, "Kalanar's Mallet"
BAG_COUNT = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
             "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':') then "
             "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end ")
# The player's loot is 1.12's shift-click auto-loot as the client's own switch (dm_cards.py: a scripted loot click takes nothing)
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"
DROP_MALLET = ("local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
               "if l and string.find(l, 'item:%d:') then PickupContainerItem(b, s) DeleteCursorItem() n = n + 1 end end end "
               "return 'mallet dropped=' .. n" % MALLET)


def strongbox_card():
    pre = [lua(DROP_MALLET, "no mallet from an earlier card in the bag (a quest item: a second one is refused)"), w(1),
           lua("TargetUnit('player') return 'self'", "the GM command's target is One himself"), w(0.5),
           say(".quest remove 40326", "FALLBACK, setup: a fresh Kalanar's Mallet (40326), not one an earlier card completed"), w(1),
           say(".quest add 40326", "FALLBACK, setup: 40326 in the log: the box's loot holds 60472 only for a player on the quest"), w(1),
           clear_target(), w(0.5),
           lua(LUA_Q, "the card's Lua helper: the quest log read"), w(0.5), mark("q"),
           lua("return trtq('%s')" % esc(MALLET_Q)), w(1)]
    chk = [E("qlog done=nil", "lua", after="q", within=3, mn=1, premise=True,
             quote="40326 \"Kalanar's Mallet\" is in One's log, not done (the box is usable only then, flags 4); otherwise cannot judge")]
    setup = cg_setup("a new Crescent Grove instance; the world proof is taken; 40326 is in the log; One stands 3 yd from Kalanar's Strongbox, a player",
                     pre=pre, checks=chk,
                     extra=gm_on() + [say(".go xyz 452.0 144.6 264.6 802", "FALLBACK, setup: 3 yd west of the strongbox 5001319 (454.7 144.6 264.6)"), w(5)] +
                     player())
    a = [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"),
         until("return not UnitAffectingCombat('player')", every=2, mx=5, sayc=".aoedamage 50000 30",
               c="FALLBACK, setup: nothing in combat with One as he kneels (a hit breaks the open, a player in combat loots nothing)"),
         mark("o"), click_object(STRONGBOX, "the player's right-click on the strongbox: the client kneels it open (lock 43, Open Kneeling)"),
         until(BAG_COUNT + "return trtcount(%d) > 0" % MALLET, every=1, mx=14),
         lua(BAG_COUNT + "return 'bag %d=' .. trtcount(%d) .. ' end'" % (MALLET, MALLET)), w(1), mark("oe"),
         lua(AUTO_LOOT % ("0", "off"))]
    c = [E("bag %d=1 end" % MALLET, "lua", after="o", before="oe", mn=1,
           quote="SB1: the strongbox (lock 43, loot 2010860) gives Kalanar's Mallet 60472 to a player with 40326 in the log (base `gameobject` 5001319)")]
    return finish(setup, [Step("Open", "One clicks Kalanar's Strongbox and loots it: the mallet is in his bag (SB1)", a, c)])


add("cg-strongbox", "_dungeon", "Crescent Grove: Kalanar's Strongbox gives Kalanar's Mallet on the quest (SB1)", strongbox_card(), 60, "both",
    header=["Measures SB1 (SHEET 1.13). One has 40326 in the log, stands 3 yd from the strongbox as a player and clicks it: lock 43 is "
            "'Open Kneeling' (no key, no skill; the lab’s section 6 point 9), the loot is shift-click auto-loot, and a bag scan reads 60472. "
            "Base data on both worlds: C++ and rows read the same."],
    trash_why="nothing is fought: One stands 8.4 yd from the nearest Groveweald Warrior (2566052; level 30-31, so a 5 yd aggro radius "
              "for a level 60), 10.7 and 19.2 yd from two more and 26 yd from a Grove Sprite Corruptor; nothing is cleared, and a unit "
              "that pulls One anyway dies to the `.aoedamage` fallback before the click",
    timeout=200)


# ================================================================ the two cards this set replaces, and main
RETIRED = [("Engryss", "a01c"), ("Engryss", "a01i3")]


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
    DIRTY.extend(FLOOR.finish())  # FD2: the floor table, exactly the rows this run asked
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("cg_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("cg_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
