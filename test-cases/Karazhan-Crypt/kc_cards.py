import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Karazhan-Crypt"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Karazhan Crypt"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Karazhan-Crypt/kc_cards.py"

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz -11068.9 -1828.6 60.26 0"  # map 0, areatrigger 5011's target, 4 yd outside the gate (SHEET 1.3)
UNBIND = ".instance unbind 800"
ENTRANCE = ".go xyz -11068.1 -1806.4 52.7 800"  # areatrigger 5008's landing, just inside (the gate 14032 stands between it and OUTSIDE)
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
               "anchor_plus", "within", "before", "min", "max", "premise", "literal", "per_unit", "when", "when_log", "quote"]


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
      any_=None, before=None, without=None, premise=False, literal=False, when=None, when_log=None):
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
    def __init__(self, cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None,
                 lab=False, expect_fail=None):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "reload" | "held" | "diag" (a one-off read: its own header, no mode pair)
        self.header = header or []
        self.timeout = timeout or timeout_of(est)
        self.runs = runs or ("i2 (or i1 / w2)", "i3 (or w1)")  # the C++ run, the rows run (SHEET 5); "diag": one text
        self.lab = lab  # [preconditions] lab: true only on a card whose `ai` mark is followed by a LAB_LINES reply
        self.expect_fail = expect_fail or {}  # world -> step names (B228)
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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-karazhan-crypt loaded) and on a rows world (the module not "
            "loaded, karazhan_crypt_as_rows.sql applied). The world picks the mode; the card neither cleans nor switches it. The Setup "
            "records the world: the instance store (W1: `.debug instancedata`) and the AI of the Crypt Watcher 91931 (W2: `.npc aiinfo` "
            "says the AI class, trigger_summon_alarusAI where the module runs and CreatureEventAI where it does not, and the AI name).",
    "reload": "ONE CARD, RUN TWICE, on i2 or i3 only (Instance.UnloadDelay 20000; 1800000 on i1, w1, w2): on a C++ "
              "world (mod-karazhan-crypt loaded) and on a rows world (the module not loaded, karazhan_crypt_as_rows.sql applied). The "
              "world picks the mode; the card neither cleans nor switches it. The Setup records the world (W1, W2).",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Karazhan-Crypt/kc_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Karazhan-Crypt/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    if c.world == "diag":
        for ln in wrap_comment("# ", "Runs: " + c.runs):
            L.append(ln)
    else:
        L.append("# C++ run: %s. Rows run: %s." % c.runs)
        for ln in wrap_comment("# ", WORLD_TXT["reload" if c.world == "reload" else "both"]):
            L.append(ln)
        for ln in wrap_comment("# ", "The C++ is the reference as KC2 fixed it (fork trt/kc2-karazhan-crypt 179e8ffa7: the zone pull runs, a rune "
                                     "used in combat stays shut, the doors' state is saved); a C++ world shows it only after the lab’s build, and "
                                     "before that a C++ run reads the old module (RN10, L2, ZP1, ZP2 red there). Both runs expect the C++ "
                                     "behaviour; a red rows run beside a green C++ run is a rows defect (SHEET.md, D-list). Round 1 "
                                     "(the lab’s r82/r83, SHEET 9.2) ran the C++ worlds on KC2 and the rows world on kc-rows: no red is "
                                     "expected on either. The one behaviour the rows cannot say, the C++ notification \"You are in "
                                     "combat.\" (D4: no script command notifies), is asked per world in kc-rune-combat RN11 (a `when` "
                                     "on the instance store's reply)."):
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
    if c.expect_fail:
        L.append("expect_fail = %s" % tv(c.expect_fail))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "kc"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Karazhan Crypt"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-karazhan-crypt/",')
    L.append("]")
    L.append('dungeon = "Karazhan Crypt"')
    L.append("depends = [")
    extra = ["rows:20261117160000"] if c.cid in ("kc-rune-combat", "kc-gate") else []
    for d in ["core:modules/mod-karazhan-crypt/", "rows:KarazhanCrypt"] + extra + ["trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = %s" % tv(c.lab))
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(["One"] + list(c.companion)))
    L.append("group = %s" % ("true" if c.companion else "false"))
    L.append("")
    L.append("[needs]")
    L.append("map = 800")
    L.append("instanced = true")
    L.append('module = "mod-karazhan-crypt"')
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


def lab_proof(name):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (round 1 of Crescent Grove: in a world stall the chat
    command ran before the selection reached the map and answered "You should select a creature" 7 s late), then `.npc aiinfo`
    waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20),
            mark("gb"), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb"),
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Karazhan Crypt has no knob boss)"),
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


def add(cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, lab=False,
        expect_fail=None):
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, trash_why, runs, companion, lab, expect_fail))


def gm_on():
    return [say(".gm on"), w(1)]


def player():
    """GM off: One is a player again (GM visible on, so a unit sees One as it sees any player)."""
    return list(GM_OFF)


# ================================================================ Karazhan Crypt: units, helpers
# health_max: the lab’s section 6 point 1 (the same on all five worlds); a kill is `.damage <HP * 1.3, rounded up to 100> 1 585`
HP = {91911: 15759, 91916: 41670, 91917: 40822, 91919: 42838, 91920: 42850, 91928: 44884, 91929: 39156, 92935: 42959}


def dmg_for(entry):
    return int(math.ceil(HP[entry] * 1.3 / 100.0)) * 100


def gm_kill(name, entry, mk=None, hold=2):
    """A GM kill of a unit the card does not fight (or ends): the pick is waited for, then `.damage` (spell form) every second
    until the client sees the corpse. FALLBACK, said."""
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


def boss_kill(name, entry, mk="d", me="de", hold=5):
    """The gated kill: the pick is proven by the loop, `.damage <max HP * 1.3> 1 585` every second until the client sees the
    corpse. The mark `d` is right before the first hit; the end mark `de` closes the windows."""
    return gm_kill(name, entry, mk, hold) + [mark(me)]


# Hivaxxis's spawn 2565594 is -11255.0 -1744.53 -15.69; One's stand is 3.5 yd south-west of it (SHEET 9.3 K7)
HX_STAND = (-11257.7, -1746.8)
MARROW, HIVAXXIS, ALARUS, GORT = "Marrowspike", "Hivaxxis", "Alarus", "Guard Captain Gort"
ENKHRAZ, CORPSE, ANDREON = "Archlich Enkhraz", "Corpsemuncher", "Commander Andreon"
WATCHER_NAME, WATCHER = "Crypt Watcher", 2565680
SOUL, REMAINS, FEARFEASTER, GUARD = "Forgotten Soul", "Skeletal Remains", "Crypt Fearfeaster", "Risen Crypt Guard"
# the six Necrotic Runes in the order of the clicks (SHEET 1.2): spawn guid, gameobject entry
RUNES = [(4013143, 177302), (4013144, 177305), (4013145, 177306), (4013147, 177307), (4013148, 177308), (4013149, 177309)]
TOMB_DOOR, PAUPER_DOOR, GATE, KEY = 4013011, 4013110, 14032, 51356
CLEAR_R = 25  # the trash round a rune dies to one AoE GM hit within this range (Andreon stands 34.6 yd from 4013147, outside it)
FALL_SPAWN = ("FALLBACK, setup: the pull at the spawn itself (SHEET 1.3: no computed stand point, two of five fell under the map in "
              "Crescent Grove round 1)")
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


def once(text, quote, after, within=None, before=None, log="chat", any_=None):
    """A line or a sound exactly once in its window (D2 shows a doubled one as red)."""
    return E(text, log, after=after, within=within, before=before, mn=1, mx=1, any_=any_, quote=quote)


def prem_att(entry, nm, since="p"):
    return E(att(entry), after=since, within=24, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)


# the card's Lua: the monster-say record (trtheard reads a line that can come just before a window), the UI-message record
# (the C++ "You are in combat." notification), the quest log read and the dungeon's quest title by One's race (UnitFactionGroup is
# nil while GM is on: the add, the title read and the status read all go by `trtal`, One's race)
LUA_KC = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', "
    "'CHAT_MSG_MONSTER_EMOTE' } for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end) end trtLog = '' return 'watch' end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtnotewatch() if not trtN then trtN = CreateFrame('Frame') trtN:RegisterEvent('UI_ERROR_MESSAGE') "
    "trtN:RegisterEvent('UI_INFO_MESSAGE') trtN:SetScript('OnEvent', function() trtNote = (trtNote or '') .. ' | ' .. tostring(arg1) end) end trtNote = nil return 'notewatch' end "
    "function trtq(t) for i = 1, GetNumQuestLogEntries() do "
    "local ti, l, tag, h, c, done = GetQuestLogTitle(i) if ti == t then return 'qlog done=' .. tostring(done) end end return 'qlog absent' end "
    "function trtal() return ({ Human = 1, Dwarf = 1, ['Night Elf'] = 1, Gnome = 1, ['High Elf'] = 1 })[UnitRace('player') or ''] end "
    "function trtqt() if trtal() then return 'The Mystery of Karazhan VII' end return 'The Depths of Karazhan VII' end "
    "return 'helpers'")
LUA_QDUMP = ("local s = '' for i = 1, GetNumQuestLogEntries() do local ti, l, tag, h, c, done = GetQuestLogTitle(i) "
             "s = s .. i .. '=' .. tostring(ti) .. '/' .. tostring(l) .. '/' .. tostring(h) .. '/' .. tostring(done) .. '; ' end "
             "return 'qdump n=' .. GetNumQuestLogEntries() .. ' ' .. s")
LUA_TWO = ("function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end "
           "return nil end return 'helpers'")
TWO_STATE = ("local u = trttwo() if not u then return 'two=none' end return 'two=' .. (UnitAffectingCombat(u) and 'combat' or 'calm') .. "
             "' vis=' .. (UnitIsVisible(u) and 1 or 0) .. ' far=' .. (CheckInteractDistance(u, 4) and 0 or 1)")
TWO_IN = "local u = trttwo() return (u and UnitAffectingCombat(u)) and true or false"
BAG_COUNT = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
             "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':') then "
             "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end ")
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.quest add` takes the server's selection)")
REM_READ = ("if UnitExists('target') and UnitName('target') == 'Skeletal Remains' then return 'rem=sel' end return 'rem=none'")
MS_READ = ("if UnitName('target') ~= 'Marrowspike' then return 'ms=none' end if UnitIsDead('target') then return 'ms=dead' end "
           "return 'ms=alive'")
FF_READ = ("ClearTarget() TargetByName('Crypt Fearfeaster', true) if UnitName('target') ~= 'Crypt Fearfeaster' then return 'ff=none' end "
           "if CheckInteractDistance('target', 4) then return 'ff=near' end return 'ff=far'")


def kc_setup(text, boss=None, w2=True, summon=False, pre=(), extra=(), checks=()):
    """Setup, a control step. GM and god on, the Lua helpers, out, unbound, a new instance by the entrance hop (5008's landing; the
    gate 14032 stands between it and the outside: kc-gate and kc-reload walk it), (summon) the second player, W1 (the instance
    store), W2 (`.npc aiinfo` at the Crypt Watcher; `w2=False` leaves it to the card), `pre`, the hop to the unit `boss` = (guid,
    entry, name) with its `seen` premise, `extra`. Ends with GM on."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1),
            lua(LUA_KC, "the card's Lua helpers: the monster-say record, the UI-message record, the quest log read"),
            lua("return trtwatch()"), lua("return trtnotewatch()")]
    a, chk = new_instance("", ENTRANCE, "the entrance landing (inside the gate): a new instance")
    acts += a
    if summon:
        acts += [mark("sm"), say(".summon Two", "FALLBACK, setup: the second player stands at the entrance landing (a bot cannot walk in "
                                                 "behind One before the instance exists)"), w(4),
                 say(".combatstop Two", "FALLBACK, setup: Two is out of combat"), w(1),
                 say(".bot strategy +stay Two", "FALLBACK, setup: Two stays where he stands, about 63 yd from the pull"), w(2),
                 lua(LUA_TWO, "the card's Lua helper: Two's party unit by name"),
                 lua("return 'roster two=' .. tostring(trttwo())"), w(1)]
        chk.append(E("roster two=party", "lua", after="sm", within=14, mn=1, premise=True,
                     quote="Two is in One's party (the zone-pull read is his party unit's combat flag); otherwise cannot judge"))
    acts += [say(".debug instancedata 0 1", "FALLBACK, setup: W1, the world proof (SHEET 1.4): write slot 0 ..."), w(2),
             mark("w"), say(".debug instancedata 0", "... and read it back: 0 on a C++ world (no SetData), 1 on a rows world (GenericInstanceData)"),
             wait_for("chat", "Instance data 0 = ", 20, after="w")]
    chk.append(E("Instance data 0 = 0", "chat", any_=["Instance data 0 = 1"], after="w", within=22, mn=1, premise=True,
                 quote="W1: the instance's store answers (0: the C++ module keeps no data, 1: a rows world's GenericInstanceData); "
                       "neither, and the world cannot be judged"))
    if w2:
        acts += [mark("wh"), say(".go creature %d" % WATCHER, "FALLBACK, setup: the Crypt Watcher's spawn (an invisible trigger a GM sees; W2 is read at him)"),
                 w(5)] + lab_proof(WATCHER_NAME)
        chk.append(E("trigger_summon_alarusAI", "chat", any_=["CreatureEventAI"], after="ai", within=22, mn=1, premise=True,
                     quote="W2: the Watcher's AI class answers `.npc aiinfo`: trigger_summon_alarusAI where the module runs, CreatureEventAI where it "
                           "does not; neither, and the world cannot be judged"))
        chk.append(E("AIName: EventAI", "chat", any_=["AIName: NullAI"], after="ai", within=22, mn=1, premise=True,
                     quote="W2: and his AI name: EventAI (the lab’s section 6 point 1: all five worlds carry it for 91931) or NullAI (the base); "
                           "neither, and the world cannot be judged"))
    acts += list(pre)
    if boss:
        bguid, bentry, bname = boss
        acts += [mark("bh"), say(".go creature %d" % bguid, "FALLBACK, setup: %s's spawn (every hop inside is to a spawn or an object; "
                                                           "none passes a shut door)" % bname), w(5)]
        chk.append(E("seen %d hp" % bentry, after="in", within=90, mn=1, premise=True,
                     quote="a new instance: the wire's first look at %s at his spawn; otherwise cannot judge" % bname))
    acts += list(extra)
    chk += list(checks)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def engage_here(name, waited, mk="p", ma="a"):
    """The pull as a player (SHEET 5.1) where One stands: the mark `p` comes before `.gm off` (the aggro is at once there), the pick,
    the hold; a silent grace loop waits up to 10 s for the walk-in pull, only then does the fallback say a GM hit (spell form, 1
    point) while the unit is still out of combat. Then the pull is waited for: `attack start by <waited> on <anyone>`, the mark `a`.
    The melee stops at once: a hold would kill a 40k unit inside the windows being read."""
    return [mark(mk)] + player() + [pick_alive(name), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(waited), 10, after=mk), mark(ma), MELEE_OFF]


def engage_at_spawn(guid, name, waited, mk="p", ma="a"):
    """One hops onto the spawn with GM on (`.go creature` follows a walker's live spot), then `engage_here`."""
    return gm_on() + [say(".go creature %d" % guid, FALL_SPAWN), w(5)] + engage_here(name, waited, mk, ma)


def pull_loops():
    """The walk-in pull first (a silent grace loop, 0.5 s ticks, up to 10 s), then the GM-hit fallback (1 s ticks, up to 4; the
    `until` checks before it says)."""
    return [until(IN_COMBAT, every=0.5, mx=20),
            until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB)]


# ================================================================ kc-runes (W1, W2, RN1-RN8)
CLEAR_WHY = ("FALLBACK, setup: the trash within %d yd of the rune dies to one AoE GM hit after `.gm off` (a GM's faction is friendly to all, "
             "the AoE finds nobody before); the card's mechanic is the rune, not the trash" % CLEAR_R)
YELLS = {1: ("RN3", "Those runes hold the remains of heroes"), 3: ("RN4", "Do my words fall on deaf ears?"),
         5: ("RN5", "to defile sacred graves")}
NO_YELL = ["Those runes hold the remains", "deaf ears", "sacred graves"]


def rune_acts(n, guid):
    """One rune as a player: the hop (GM on), `.gm off`, the AoE on what stands round it, out of combat, the click, the state read,
    a `.gps` that closes the chat windows, GM on again."""
    return gm_on() + [say(".go object %d" % guid, "FALLBACK, setup: rune %d's spot (the click is the player's; the hall lies 150-250 yd from the entrance)" % n),
                      w(3)] + player() + [
        say(".aoedamage 50000 %d" % CLEAR_R, CLEAR_WHY), w(2),
        until("return not UnitAffectingCombat('player')", every=1, mx=6, sayc=".aoedamage 50000 %d" % CLEAR_R,
              c="FALLBACK, setup: what joined after the hit dies to the next one; the click is out of combat"),
        mark("o%d" % n), lua("return 'ooc=' .. (UnitAffectingCombat('player') and 0 or 1)",
                             "the click's branch: the use script kneels and yells only out of combat"), w(0.5),
        mark("u%d" % n), click_object(guid, "the player's right-click on the rune (the use script runs)"), w(3),
        mark("i%d" % n), say(".gobject info %d" % guid, "FALLBACK, a GM read: the rune's state as the server holds it"), w(2.5),
        say(".gps", GPS), w(1), say(".gm on"), w(1)]


def rune_checks(n, guid, entry):
    c = [E("ooc=1", "lua", after="o%d" % n, before="u%d" % n, mn=1, premise=True,
           quote="One is out of combat at click %d (the AoE `until` gives up after 6 s and goes on); otherwise the click is RN9's, not RN1-RN6's: "
                 "cannot judge" % n),
         E("go~ %d state 1 -> 0" % entry, "wire", after="u%d" % n, within=4, mn=1,
           quote="RN1: the click opens rune %d (%d): its state goes 1 -> 0 on the wire (C++ `UseDoorOrButton(10800)`, rows: the door branch with data2 3 h)" % (n, entry)),
         E("GO State: 0", "chat", after="i%d" % n, within=4, mn=1,
           quote="RN1: and `.gobject info %d` says it stands open (the second reader)" % guid),
         once("emote 16 by player", "RN2: the player kneels once per click (C++ `HandleEmote`, rows: the kneel step under 800002)", "u%d" % n, within=3, log="wire")]
    if n in YELLS:
        rid, text = YELLS[n]
        c.append(once(text, "%s: at %d the Watcher yells it once (C++ `MonsterYell` raw text, rows broadcast text, chat type yell)" % (rid, entry),
                      "u%d" % n, within=5))
    else:
        c.append(F(NO_YELL[0], "chat", any_=NO_YELL[1:], after="u%d" % n, within=5,
                   quote="RN6: %d makes the Watcher say nothing (no C++ case, no rows yell step); the `.gps` reply after the window closes it" % entry))
    return c


def runes_card():
    setup = kc_setup("a new Karazhan Crypt instance; the world proof (W1, W2) is taken at the Crypt Watcher; the Watcher's yells are recorded; "
                     "One stands at the Watcher with GM on")
    steps = []
    for lo, hi, name in ((0, 3, "Runes 1-3"), (3, 5, "Runes 4-5")):
        a, c = [], []
        for n in range(lo + 1, hi + 1):
            g, e = RUNES[n - 1]
            a += rune_acts(n, g)
            c += rune_checks(n, g, e)
        steps.append(Step(name, "One clicks runes %d-%d as a player, one by one: each opens and he kneels once; the Watcher yells at %s and "
                                "is silent at the other%s (RN1-RN6)" % (lo + 1, hi, "177302 and 177306" if lo == 0 else "177308",
                                                                         "" if lo == 0 else " one"), a, c))
    # Round 1 (SHEET 9.2 K1): a clause's window may not outlast the step that holds its `after` mark (the judge cuts it there), so the
    # sixth click (mark u6) and Alarus's windows u6..u6+8 (RN7) and u6+8..u6+30 (RN8) are one step; it is held to u6+30 by the wait.
    g, e = RUNES[5]
    # Round 2 (SHEET 9.3 K6): a chat forbid needs a chat line inside its window (judge.rs: none = cannot say); the step's own `.gps`
    # came at u6+30.5, half a second past RN8's end. It now comes at about u6+27.5, inside u6+8..u6+30.
    a = rune_acts(6, g) + [w(20), mark("g6"), say(".gps", GPS), w(2), lua("return 'heard=' .. (trtheard('words alone') and 1 or 0)"), w(1)]
    c = rune_checks(6, g, e) + [once("words alone aren't enough to deter you",
              "RN7: the sixth open rune brings Alarus at the Watcher and he yells it once (C++ `inst:172-181`, rows 8000001); the yell comes in "
              "the Watcher's own update, so the window is the 8 s after the click", "u6", within=8),
         E("heard=1", "lua", after="g6", within=6, mn=1,
           quote="RN7: and the line is in the monster-say record (a yell that came a tick before the window is still heard)"),
         F("words alone aren't enough", "chat", after="u6+8", within=22,
           quote="RN8: no second Alarus while one lives or his sign stands (800022 / 800023, C++ `inst:153`, `:172`): the line is not said again "
                 "to u6+30; the `.gps` reply at g6 (about u6+27.5) is the chat line inside the window that makes the silence read")]
    steps.append(Step("Rune 6 and Alarus", "One clicks rune 6 as a player: it opens, he kneels once and the Watcher is silent; Alarus comes "
                                           "at the Watcher and yells once; no second one comes (RN1, RN2, RN6, RN7, RN8)", a, c))
    return finish(setup, steps)


add("kc-runes", "Runes", "Karazhan Crypt: the six Necrotic Runes, the Crypt Watcher's three yells and Alarus's summon (W1, W2, RN1-RN8)",
    runes_card(), 200, "both",
    header=["Measures RN1-RN8 (SHEET 1.5). One walks the hall by GM hops (the click is the player's): per rune he hops (GM on), goes `.gm off`, "
            "the trash within 25 yd dies to one AoE GM hit (FALLBACK; Andreon, 34.6 yd from 4013147, is left), the click is out of combat. Each "
            "click opens the rune (wire `go~` and `.gobject info`) and One kneels once; the Watcher yells at 177302, 177306, 177308 once each and "
            "at the other three the chat is silent (RN6, windows closed by a `.gps` reply). The sixth open rune brings Alarus (RN7: his yell once, "
            "also read from the monster-say record) and no second one comes to u6+30 (RN8). the lab’s section 6 point 5: the runes' data2 is 3 h on "
            "all five worlds, so a rune does not re-arm within the card. SHEET 7: if no Alarus line comes within 8 s on both worlds the Watcher's "
            "cell was not active (a lab fact)."],
    timeout=360)


# ================================================================ kc-rune-combat (W1, W2, RN9-RN11)
def rune_combat_card():
    setup = kc_setup("a new Karazhan Crypt instance; the world proof (W1, W2) is taken at the Watcher; the UI-message record is armed; "
                     "One stands at the Watcher with GM on")
    a = gm_on() + [say(".go object 4013149", "FALLBACK, setup: rune 6's spot (the Forgotten Soul 2565574 stands on it)"), w(4)] + player() + [
        pick_alive(SOUL), w(0.5),
        until("return UnitAffectingCombat('player') and true or false", every=0.5, mx=20),
        until("return UnitAffectingCombat('player') and true or false", every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB),
        mark("f0"), lua("return 'combat=' .. (UnitAffectingCombat('player') and 1 or 0)"), w(1),
        say(".go object 4013143", "FALLBACK, setup: rune 1 (177302, a Watcher line), 11 yd from the Soul: a hop in combat, the Soul follows"), w(3),
        mark("f0b"), lua("return 'combat=' .. (UnitAffectingCombat('player') and 1 or 0)", "still in combat after the hop"), w(0.5),
        lua("return trtnotewatch()", "the UI-message record is cleared right before the click"),
        w(0.5), mark("f1"), click_object(4013143, "the player's right-click on rune 1, in combat"), w(2),
        lua("return 'note=' .. (string.find(trtNote or '', 'You are in combat', 1, true) and 'combat' or 'none') .. ' all=' .. tostring(trtNote)",
            "every client notification / error text since the click (a later error does not hide the notice)"), w(0.5),
        say(".debug instancedata 0", "FALLBACK, a GM read: W1 again inside RN11's window (0 a C++ world, 1 a rows world), the `when` of RN11's two variants"),
        w(1), mark("g1"), say(".gobject info 4013143", "FALLBACK, a GM read: the rune's state as the server holds it after the use"), w(2.5),
        say(".gps", GPS), w(1.5), mark("f1e")]
    c = [E("combat=1", "lua", after="f0", within=3, mn=1, premise=True,
           quote="One is in combat (the Forgotten Soul fights him); otherwise cannot judge"),
         E("combat=1", "lua", after="f0b", before="f1", mn=1, premise=True,
           quote="One is still in combat after the hop to rune 1, right before the click; otherwise cannot judge"),
         F("emote 16 by player", "wire", after="f1", within=4,
           quote="RN9: a rune used in combat: no kneel (C++ `inst:138-141`, rows: the kneel step is under 999 = not in combat)"),
         F("Those runes hold the remains", "chat", after="f1", within=6,
           quote="RN9: and the Watcher says nothing; the `.gps` reply at f1+6 closes the window"),
         # RN10 is read by the server's state, not the wire: kc-rows' shut-again step (D4) may open and shut the rune in one use.
         E("GO State: 1", "chat", after="g1", within=4, mn=1,
           quote="RN10: a rune used in combat stays shut (KC2 item 2: the use script returns true, the core's door branch does not run). RED on the "
                 "rows world until kc-rows' shut-again step (D4), and on a C++ world before the lab’s build of KC2 (the old `return false` opened it)"),
         F("GO State: 0", "chat", after="g1", within=4, quote="RN10: it does not stand open after the in-combat use"),
         # D4 (kc-rows D11): the C++ says "You are in combat." (SendNotification, `inst:140`, KC2 line 209); no script command sends a notification,
         # so the rows cannot say it. Round 1 (SHEET 9.2 K4): RN11 is asked per world by `when` on W1 read again in the window; each
         # world is asked what it does, and a world W1 cannot name leaves both variants n/a (the step nelze posoudit, never a pass).
         E("note=combat", "lua", after="f1", within=5, mn=1, when=["Instance data 0 = 0"], when_log="chat",
           quote="RN11 (C++ world, W1 = 0): in combat the C++ shows the notification \"You are in combat.\" (`inst:140` SendNotification; "
                 "line 209 in KC2 179e8ffa7)"),
         E("note=none", "lua", after="f1", within=5, mn=1, when=["Instance data 0 = 1"], when_log="chat",
           quote="RN11 (rows world, W1 = 1): the rows show no notification: D4 (kc-rows D11), no script command sends one; the documented gap, "
                 "not parity. Red here means the rows gained a notification: then RN11 is the C++ variant on both worlds")]
    combat = Step("Combat", "One is pulled by the Forgotten Soul at rune 6, hops to rune 1 in combat and clicks it: no kneel, no Watcher line, "
                            "the rune stays shut, the C++ notifies (RN9-RN11)", a, c)
    a = gm_kill(SOUL, 91911, "d", 2) + [say(".gm on"), w(1)]
    c = []
    death = Step("Soul", "the Forgotten Soul dies to a GM hit (the card's own end)", a, c, control=True)
    return finish(setup, [combat, death])


add("kc-rune-combat", "Runes", "Karazhan Crypt: a rune used in combat, no kneel, no Watcher line, stays shut, the C++ notice (W1, W2, RN9-RN11)",
    rune_combat_card(), 90, "both",
    header=["Measures RN9-RN11 (SHEET 1.5). RN11 is the C++ notification \"You are in combat.\" (SMSG_NOTIFICATION, read by a frame on UI_ERROR_MESSAGE "
            "and UI_INFO_MESSAGE, every message since the click kept); no script command sends a notification (D4, kc-rows D11), so RN11 is "
            "asked per world (SHEET 9.2 K4): `.debug instancedata 0` is read again inside its window and each variant carries a `when` on the "
            "reply, `note=combat` where it says 0 (C++), `note=none` where it says 1 (rows). RN10 is KC2 item 2's behaviour (the use script "
            "returns true, the rune stays shut), read by `.gobject info`; kc-rows' shut-again step gives it on the rows world (round 1 green)."],
    timeout=200)


# ================================================================ kc-alarus (W1, W2, AL1, AL2, AL4-AL7)
def alarus_card():
    pre = [SELF_PICK, w(0.5),
           lua("local q = 40310 if trtal() then q = 40317 end SendChatMessage('.quest add ' .. q, 'SAY') return 'quest add ' .. q",
               "FALLBACK, setup: 40310 The Depths of Karazhan VII (Horde) / 40317 The Mystery of Karazhan VII (Alliance) by a GM command (the givers stand "
               "in Stonard and Deadwind)"),
           w(1.5), clear_target(), w(0.5), mark("qa"), lua("return trtq(trtqt())"), w(1)]
    setup = kc_setup("a new Karazhan Crypt instance; the world proof is taken at the Watcher; the dungeon's quest is in the log, not done",
                     pre=pre,
                     checks=[E("qlog done=nil", "lua", after="qa", within=4, mn=1, premise=True,
                               quote="AL7: the quest is in the log and not done before the kill; otherwise cannot judge")])
    a = []
    for n, (g, e) in enumerate(RUNES, 1):
        a += [say(".go object %d" % g, "FALLBACK, setup: rune %d (kc-runes plays the clicks; a toggle runs no use script but sets the state the Watcher reads)" % n),
              w(3)]
        if n == len(RUNES):
            a.append(mark("t6", "before the sixth toggle: the Watcher (C++ every update, rows a 1 s timer) may summon within the second after it"))
        a += [say(".gobject toggle %d" % g, "FALLBACK, setup: the rune stands open"), w(1)]
    a += [say(".go creature %d" % WATCHER, "FALLBACK, setup: the Watcher's spawn (Alarus is summoned beside him)"), w(6)]
    c = [E("words alone aren't enough", "chat", after="t6", within=16, mn=1, premise=True,
           quote="AL: the sixth open rune has brought Alarus (his summon yell); otherwise cannot judge"),
         E("seen 91928 hp", after="t6", within=16, mn=1, premise=True,
           quote="AL: and the wire's first look at Alarus; otherwise cannot judge")]
    summon = Step("Summon", "the six runes are opened by GM toggles and Alarus comes at the Crypt Watcher (the card's premise, SHEET 5.1)", a, c, control=True)
    a = engage_here(ALARUS, 91928) + [w(10), mark("pe")]
    ln = att(91928)
    c = [prem_att(91928, "Alarus"),
         TS(ln, 15232, 91928, 0, 5, "AL1: 15232 on the victim from 1 s, every 3 s (cast flags 12; base list 201054)"),
         TS(ln, 16431, 91928, 5, 3, "AL2: 16431 on himself at 6 s, every 12 s (base list 201054, target 0)")]
    fight = Step("Fight", "Alarus is pulled as a player at the Watcher and held 10 s: 15232 on the victim and 16431 on himself (AL1, AL2)", a, c)
    a = boss_kill(ALARUS, 91928) + [
        mark("g"), say(".gobject info %d" % PAUPER_DOOR, "FALLBACK, a GM read: Pauper's Walk as the server holds it (the door stands 5 yd from the Watcher)"), w(2.5),
        until("return trtq(trtqt()) == 'qlog done=1'", every=1, mx=10), mark("qc"), lua("return trtq(trtqt())"),
        lua(LUA_QDUMP, "the whole quest log, for the reviewer"), SELF_PICK, w(0.5), mark("qs"),
        lua("local q = 40310 if trtal() then q = 40317 end SendChatMessage('.quest status ' .. q, 'SAY') return 'quest status ' .. q",
            "FALLBACK, a GM read: the quest as the server holds it"),
        w(2.5), mark("qe"), clear_target(), w(0.5),
        mark("hr"), lua("return 'heard=' .. (trtheard('to the pile') and 1 or 0)"), w(1)]
    c = [once("Another... corpse... to the pile.", "AL4: his death says it once (C++ `inst:63-69` while Pauper's Walk is shut, rows `rows:71`, `:92`; AL8: "
                                                    "the rows' door step aborts on the C++'s open door, so a C++ world carrying the as_rows says it once)", "d", before="de"),
         E("heard=1", "lua", after="hr", within=3, mn=1,
           quote="AL4: and the line is in the monster-say record (a death line racing the kill's mark is still heard)"),
         once("sound music 6762", "AL5: the door-creak 6762 on the music channel once (C++ `PlayDirectMusic`, rows command 16 flag 8)", "d", before="de", log="wire"),
         E("go~ 2006634 state 1 -> 0", "wire", after="d", before="de", mn=1,
           quote="AL6: his death opens Pauper's Walk 4013110 (2006634) for 3 h: its state goes 1 -> 0 on the wire"),
         E("GO State: 0", "chat", after="g", within=4, mn=1, quote="AL6: and `.gobject info 4013110` says it stands open"),
         E("qlog done=1", "lua", after="qc", before="qe", mn=1,
           quote="AL7: his death counts for 40310 / 40317 (kill 91928 x1) in the quest log"),
         E("Quest ID: 40310 - [COMPLETE]", "chat", any_=["Quest ID: 40317 - [COMPLETE]"], after="qs", before="qe", mn=1,
           quote="AL7: the same, as the server holds it (`.quest status`)")]
    death = Step("Death", "a gated kill of Alarus: his line and the door-creak once, Pauper's Walk opens, the quest is done (AL4-AL7)", a, c)
    return finish(setup, [summon, fight, death])


add("kc-alarus", "Alarus", "Karazhan Crypt: Alarus, 15232 and 16431, his death line, Pauper's Walk and the quest (W1, W2, AL1, AL2, AL4-AL7)",
    alarus_card(), 150, "both",
    header=["Measures AL1, AL2, AL4-AL7 (SHEET 1.6); AL3 (17738 on the second target) is unobservable with One alone. The six runes are opened by GM "
            "toggles (FALLBACK: kc-runes plays the clicks) and Alarus comes at the Watcher; he is pulled as a player there. His death line and "
            "the door-creak are read once each (AL8: on a C++ world carrying the as_rows the rows' door step aborts on the open door). The quest "
            "is added by One's race (`trtal`, FALLBACK) and read done in the log and by `.quest status`."],
    timeout=300)


# ================================================================ kc-marrowspike (W1, W2, MS1, MS4-MS7, HX1)
def marrowspike_card():
    setup = kc_setup("a new Karazhan Crypt instance; the world proof is taken; Marrowspike is seen at his spawn; the Tomb of the Unrepentant is shut",
                     boss=(2565347, 91920, MARROW),
                     extra=[say(".go object %d" % TOMB_DOOR, "FALLBACK, setup: the Tomb of the Unrepentant (68 yd from Marrowspike)"), w(4),
                            mark("dg"), say(".gobject info %d" % TOMB_DOOR, "FALLBACK, a GM read: the door as the server holds it"), w(2)],
                     checks=[E("GO State: 1", "chat", after="dg", within=4, mn=1, premise=True,
                               quote="the Tomb of the Unrepentant stands shut before the kill; otherwise cannot judge")])
    a = engage_at_spawn(2565347, MARROW, 91920) + [w(13), mark("pe")]
    c = [prem_att(91920, "Marrowspike"),
         TS(att(91920), 16727, 91920, 9, 3, "MS1: 16727 on the victim at 10 s, every 15-18 s (base list 201052)")]
    fight = Step("Fight", "Marrowspike is pulled as a player at his spawn and held 13 s: 16727 on its timer (MS1)", a, c)
    a = boss_kill(MARROW, 91920) + [
        say(".go object %d" % TOMB_DOOR, "FALLBACK, setup: the Tomb of the Unrepentant, where the state is read"), w(4),
        mark("g"), say(".gobject info %d" % TOMB_DOOR, "FALLBACK, a GM read: the door as the server holds it"), w(2.5)]
    c = [once("A loud creaking echoes across the crypt", "MS5: his death emote once (C++ `MonsterTextEmote` 66108, rows TALK type 2)", "d", before="de"),
         once("sound music 6762", "MS6: the door-creak 6762 on the music channel once (C++ `PlayDirectMusic`, rows command 16 flag 8)", "d", before="de", log="wire"),
         E("go~ 177312 state 1 -> 0", "wire", after="d", before="de", mn=1,
           quote="MS4: his death opens the Tomb of the Unrepentant 4013011 (177312) for 3 h: its state goes 1 -> 0 on the wire (the door stands 68 yd off)"),
         E("GO State: 0", "chat", after="g", within=4, mn=1, quote="MS4: and `.gobject info 4013011` says it stands open (the second reader)")]
    death = Step("Death", "a gated kill of Marrowspike: his emote and the door-creak once, the Tomb of the Unrepentant opens (MS4-MS6)", a, c)
    # Round 2 (SHEET 9.3 K7): the hop puts One on Hivaxxis's own spot; at the pull the core backs him out of One (DoBackMovement,
    # TargetedMovementGenerator.cpp:429) at an angle One does not choose. Backed out east (r82, r84 i2) he had no sight of One,
    # re-pathed 1.3 yd onto a ledge and stood: no swing, no cast. Backed out south-west (rows r83) he swung and cast from 4.8 yd.
    # One now walks off the spot 3.5 yd along that proven south-west line, a player's stand in front of him, before the pull.
    a = [mark("hx"), say(".gobject info %d" % TOMB_DOOR, "FALLBACK, a GM read: the door still stands open before the hop"), w(2.5)] + \
        gm_on() + [say(".go creature 2565594", FALL_SPAWN), w(5),
                   walk_to(HX_STAND[0], HX_STAND[1], "a player's stand in front of Hivaxxis: 3.5 yd south-west of his spawn, on the line the rows "
                                                     "run proved in sight (he swung and cast from 4.8 yd there, SHEET 9.3 K7); floor z -15.7"), w(2)] + \
        engage_here(HIVAXXIS, 91929, "p2", "a2") + [
            w(5), mark("hv"),
            say(".npc aiinfo", "FALLBACK, a GM read, record only (SHEET 9.2 K5, 9.3 K7): on C++ Hivaxxis twice swung once and then "
                               "stood; the reply says his combat movement, melee and motion type 5 s into the fight"),
            w(11), mark("pe2")] + boss_kill(HIVAXXIS, 91929, "d2", "de2", 4)
    c = [E("GO State: 0", "chat", after="hx", within=4, mn=1,
           quote="MS7: the door stays open while the card goes on to Hivaxxis (the hop through it is read open)"),
         prem_att(91929, "Hivaxxis", "p2"),
         E("melee by 91929 on player", after="a2", within=7, mn=2, premise=True,
           quote="Hivaxxis swings at One (he stands in reach and in sight of One); otherwise HX1 cannot be judged: a boss that cannot reach "
                 "One casts nothing either (SHEET 9.3 K7)"),
         TS(att(91929), 12252, 91929, 7, 6, "HX1: Hivaxxis casts 12252 (instant) on the victim 8-12 s into the fight, then every 8-12 s "
                                            "(list 201053: initial 8-12 s, repeat 8-12 s); the window is the first cast's, a+7..a+13", since="p2"),
         E("hp- 91929 0/", after="d2", within=10, mn=1, premise=True,
           quote="the gated kill of Hivaxxis lands (the card's own end, no SHEET clause)")]
    hiv = Step("Hivaxxis", "the Tomb door still stands open; One goes on to Hivaxxis, pulls him as a player and holds 16 s: 12252 on its timer (MS7, HX1)", a, c)
    return finish(setup, [fight, death, hiv])


add("kc-marrowspike", "Marrowspike", "Karazhan Crypt: Marrowspike and Hivaxxis, 16727, the Tomb of the Unrepentant and 12252 (W1, W2, MS1, MS4-MS7, HX1)",
    marrowspike_card(), 150, "both",
    header=["Measures MS1, MS4-MS7 and HX1 (SHEET 1.7); MS2, MS3, HX2, HX3 (targets 2 and 5) are unobservable with One alone. Marrowspike is pulled "
            "as a player at his spawn and held 13 s; his gated kill opens the Tomb of the Unrepentant (wire `go~` and `.gobject info`), says the "
            "emote once and plays the door-creak once. The door is read open again before the hop to Hivaxxis (MS7), whom One then pulls and holds "
            "(HX1). No hop passes a shut door: Hivaxxis is reached after the open read."],
    timeout=300)



# ================================================================ kc-gort (W1, W2, GO1-GO4)
def gort_card():
    setup = kc_setup("a new Karazhan Crypt instance; the world proof is taken; Gort is seen (he walks a 21-point path: the hop lands at his live spot)",
                     boss=(2567485, 92935, GORT))
    a = engage_at_spawn(2567485, GORT, 92935) + [w(4), mark("y"), w(9), mark("pe")]
    # D2: the as_rows' 9293501 / 9293502 have condition 0 and fire beside the C++ hook, so the `mx 1` lines below are red on every C++ world
    # (the lab’s section 6 point 1: i1, i2, w2 all carry them) until kc-rows gates them on 43001; on i3 / w1 they fire once. Written to the C++ (once).
    c = [prem_att(92935, "Gort"),
         once("You have come farther than most", "GO1: his aggro says it once (C++ `inst:42-43` MonsterSay 66105; D2: the rows' 9293501 fire beside it, so RED on the C++ worlds "
                                                 "i1, i2, w2 until kc-rows gates it on 43001)", "p", before="y"),
         TS(att(92935), 16867, 92935, 6, 5, "GO2: 16867 on himself at 7-10 s, every 15 s (base list 111210)")]
    pull = Step("Pull", "Gort is pulled as a player at his live spot and held 13 s: his aggro line once and 16867 on its timer (GO1, GO2)", a, c)
    a = boss_kill(GORT, 92935) + [say(".gps", GPS), w(2), mark("hr"), lua("return 'heard=' .. (trtheard('His grips holds me') and 1 or 0)"), w(1)]
    c = [once("His grips holds me no longer", "GO3: his death says it once (C++ `inst:76` MonsterSay 66107; D2: the rows' 9293502 fire beside it, so RED on the C++ worlds "
                                              "i1, i2, w2 until kc-rows gates it on 43001)", "d", before="de"),
         E("heard=1", "lua", after="hr", within=3, mn=1, quote="GO3: and the line is in the monster-say record (a death line racing the kill's mark is still heard)"),
         once("sound music 6762", "GO4: the door-creak 6762 at his death, no door, unconditional (C++ `inst:77`; D2: the rows' 9293502 play it too, so RED on the C++ worlds "
                                  "i1, i2, w2 until kc-rows gates it on 43001)", "d", before="de", log="wire")]
    death = Step("Death", "a gated kill of Gort: his death line and the door-creak once each (GO3, GO4)", a, c)
    return finish(setup, [pull, death])


add("kc-gort", "Gort", "Karazhan Crypt: Guard Captain Gort, his aggro and death lines, the door-creak and 16867 (W1, W2, GO1-GO4)",
    gort_card(), 100, "both",
    header=["Measures GO1-GO4 (SHEET 1.8); GO5 (his path) is base. He is pulled as a player where he walks (`.go creature` follows his live spot). D2: the "
            "rows rules 9293501 / 9293502 carry no gate (condition 0) and the lab’s section 6 point 1 finds them on all five worlds, so the `mx 1` "
            "lines (aggro line, death line, door-creak) are expected red on the C++ worlds i1, i2, w2, where the C++ hook runs beside them, until "
            "kc-rows gates them on 43001; on the rows worlds i3, w1 they fire once and pass. The card is written to the C++ behaviour."],
    timeout=250)


# ================================================================ kc-enkhraz, kc-corpsemuncher, kc-andreon (base only)
def plain_boss(name, guid, entry, hold, spells, what):
    setup = kc_setup("a new Karazhan Crypt instance; the world proof is taken; %s is seen at his spawn" % name, boss=(guid, entry, name))
    a = engage_at_spawn(guid, name, entry) + [w(hold + 1), mark("pe")]
    c = [prem_att(entry, name)] + [TS(att(entry), sp, entry, p0, span, q) for (sp, p0, span, q) in spells]
    fight = Step("Fight", "%s is pulled as a player at his spawn and held %d s: %s" % (name, hold, what), a, c)
    a = boss_kill(name, entry)
    c = [E("hp- %d 0/" % entry, after="d", within=10, mn=1, premise=True,
           quote="the gated kill lands (the card's own end, no SHEET clause; he has no death line: no C++ case, no rows rule)")]
    death = Step("Death", "a gated kill of %s (the card's end)" % name, a, c, control=True)
    return finish(setup, [fight, death])


add("kc-enkhraz", "Enkhraz", "Karazhan Crypt: Archlich Enkhraz, 18763, 18099, 12096 and 17715 (W1, W2, EK1-EK4)",
    plain_boss(ENKHRAZ, 2565412, 91916, 53, [
        (18763, 3, 7, "EK1: 18763 on the victim at 4-9 s, every 8-14 s (base list 201002)"),
        (18099, 5, 5, "EK2: 18099 on the victim at 6-9 s, every 10-15 s (base list 201002)"),
        (12096, 11, 7, "EK3: 12096 on the victim at 12-17 s, every 15-16 s (base list 201002)"),
        (17715, 39, 13, "EK4: 17715 on himself at 40-50 s, every 30-35 s (base list 201002)")],
        "18763, 18099, 12096 and 17715 on their timers (EK1-EK4)"), 100, "both",
    header=["Measures EK1-EK4 (SHEET 1.9). Base only: the same rows on both worlds, no module or rows rule. The card proves the spell list runs under either "
            "AI (the zone pull aside, D1). Midnight 91927 (EK5) is a prop and has no clause. Held 54 s so 17715 (40-50 s) falls in its window."],
    timeout=250)

add("kc-corpsemuncher", "Corpsemuncher", "Karazhan Crypt: Corpsemuncher, 25052 and 26103 (W1, W2, CM1, CM2)",
    plain_boss(CORPSE, 2565409, 91917, 8, [
        (25052, 0, 3, "CM1: 25052 on the victim from 1 s, every 4 s (cast flags 12; base list 201051)"),
        (26103, 4, 3, "CM2: 26103 on the victim at 5 s, every 25 s (cast flags 41; base list 201051)")],
        "25052 and 26103 on their timers (CM1, CM2)"), 70, "both",
    header=["Measures CM1 and CM2 (SHEET 1.9). Base only: the same rows on both worlds."],
    timeout=200)

add("kc-andreon", "Andreon", "Karazhan Crypt: Commander Andreon, 15708, 26048 and 16867 (W1, W2, AN1-AN3)",
    plain_boss(ANDREON, 2565558, 91919, 12, [
        (15708, 0, 3, "AN1: 15708 on the victim at 1-2 s, every 20 s (base list 180104)"),
        (26048, 2, 3, "AN2: 26048 on the victim at 3-4 s, every 45 s (base list 180104)"),
        (16867, 6, 5, "AN3: 16867 on himself at 7-10 s, every 15 s (base list 180104)")],
        "15708, 26048 and 16867 on their timers (AN1-AN3)"), 70, "both",
    header=["Measures AN1-AN3 (SHEET 1.9). Base only: the same rows on both worlds. He stands 34.6 yd from rune 4013147."],
    timeout=200)


# ================================================================ kc-remains (W1, W2, SR1-SR5)
def remains_card():
    setup = kc_setup("a new Karazhan Crypt instance; the world proof (W1, W2) is taken at the Watcher")
    a = [say(".go creature 2565503", "FALLBACK, setup: a Skeletal Remains 28 yd from the nearest Remains Trigger, outside its 15 yd"), w(6)] + player() + [
        lua("ClearTarget() TargetByName('Skeletal Remains', true) return 'asked'"), w(1.5),
        mark("rb"), lua(REM_READ, "compare, never print: a failed select leaves another unit's name"), w(1.5)]
    c = [E("rem=none", "lua", after="rb", within=3, mn=1,
           quote="SR1: a remains out of every trigger's reach lies dead and cannot be selected (C++ `Reset`, rows `rows:75`, `:99-101` and the template's flag)"),
         F("rem=sel", "lua", after="rb", within=3, quote="SR1: it cannot be selected")]
    lying = Step("Lying", "a Skeletal Remains far from every trigger lies dead and cannot be selected (SR1)", a, c)
    a = gm_on() + [say(".go xyz -11145 -1805 -28.5 800", "FALLBACK, setup: 7.8 yd from the Remains Trigger 4013151 and from the remains 2565490 (a31's point). "
                                                    "The mark comes right after the say: the trigger fires on the arrival")] + [
        mark("rm"), w(2)] + player() + [w(2), pick(REMAINS, every=1, mx=6), mark("ra"), lua(REM_READ, "compare, never print"), w(10), mark("pe"),
                                       say(".gm on"), w(1)]
    c = [once("sound music 335", "SR2: a player within 15 yd of a trigger hears music 335, once (C++ `trig:141-146`, rows `rows:118`, `:129`)", "rm", within=20, log="wire"),
         E("go+ 177311", "wire", after="rm", within=6, mn=1,
           quote="SR3: the trigger places a Remains Active 177311 (C++ `trig:143`, rows `rows:128`)"),
         E("rem=sel", "lua", after="ra", within=3, mn=1,
           quote="SR4: a remains within 30 yd of the sign stands and can be selected (C++ `inst:202-206`, rows `rows:77`, `:105-107`)"),
         E("attack start by 91924", "wire", after="rm", within=12, mn=1,
           quote="SR5: a risen remains attacks a player in reach (C++ `inst:207-211`, rows: EventAI melee)")]
    trig = Step("Trigger", "One steps within 15 yd of a Remains Trigger as a player: music 335 once, the sign appears, the remains rise, can be selected and attack (SR2-SR5)", a, c)
    return finish(setup, [lying, trig])


add("kc-remains", "_events", "Karazhan Crypt: the Skeletal Remains lie dead, then rise at a Remains Trigger (W1, W2, SR1-SR5)",
    remains_card(), 90, "both",
    header=["Measures SR1-SR5 (SHEET 1.10); SR6 (an evade) and SR7 (the 30 min respawn, D8) are not played. One goes `.gm off` at a remains far from every "
            "trigger (cannot be selected), then hops to a31's point 7.8 yd from trigger 4013151; the trigger fires on the arrival (a GM counts as a player "
            "in the trigger's search), so the mark `rm` follows the say at once. Music 335 once, `go+ 177311`, a remains selected and an attack start by "
            "91924. The hop's ground z is the point's own, -28.5."],
    trash_why="the card stands at the Skeletal Remains by hops; nothing is cleared (the party is god): a unit that joins is a fight with a god and no window reads "
              "an entry but 91924's attack start (SR5), which is the card's own",
    timeout=200)


# ================================================================ kc-tombbats (W1, W2, TB1-TB4)
def tombbats_card():
    setup = kc_setup("a new Karazhan Crypt instance (the landing is 37 yd from the Tomb Bats Waiting trigger); the world proof W1 is taken (W2 follows at the end)", w2=False)
    a = player() + [
        walk_to(-11081, -1797.5, "a player's walk from the landing toward the Watcher, first leg: 23 yd from the trigger 4013008, outside its 20 yd"), w(0.5),
        mark("tb0"),
        walk_to(-11088, -1797.5, "second leg into the trigger's 20 yd (16.3 yd from 4013008, 25 yd from where the Fearfeaster comes); the trigger "
                                 "fires about 0.5 s into it"),
        wait_for("wire", "sound music 1171", 20, after="tb0"), mark("tb"), w(1)]
    # Round 1 (SHEET 9.2 K3): a window holds its step to its end; tb0+20 / tb0+12 held this one 18.7 s and TB4's "no Fearfeaster yet"
    # was read 19 s after the music. The windows end at tb+1 (the music came, mark tb); the second music is forbidden in the Ambush step.
    c = [once("sound music 1171", "TB1: a player within 20 yd of the trigger hears music 1171, once (C++ `trig:95-98`, rows `rows:120`, `:132`)", "tb0",
              before="tb+1", log="wire"),
         E("go+ 177301", "wire", after="tb0", before="tb+1", mn=1,
           quote="TB2: the trigger places a Tomb Bats Active 177301 (C++ `trig:97`, rows `rows:131`)")]
    walk = Step("Walk", "One walks from the landing across the 20 yd of Tomb Bats Waiting as a player: music 1171 once, the sign appears (TB1, TB2)", a, c)
    a = [mark("e1"), lua(FF_READ, "the Fearfeaster by name: near (within 30 yd), far or none (streamed out)"), w(0.5), mark("e1e"), w(7),
         mark("e2"), lua(FF_READ), w(1.5), lua(FF_READ), w(1.5), lua(FF_READ), w(0.5), mark("e2e")] + gm_on() + [
        mark("wh"), say(".go creature %d" % WATCHER, "FALLBACK, setup: the Crypt Watcher's spawn (28 yd from the trigger, so W2 is read after the ambush)"), w(5)] + lab_proof(WATCHER_NAME)
    c = [F("sound music 1171", "wire", after="e1", before="e2e",
           quote="TB1: and no second music 1171 to the last Fearfeaster read (the music once, read past the Walk step)"),
         E("ff=far", "lua", any_=["ff=none"], after="e1", before="e1e", mn=1,
           quote="TB4: right after the music no Fearfeaster stands near yet (the natural one 2567894 is 170 yd off): it comes no sooner than 7 s (C++ delayed call "
                 "`trig:100-104`, rows `rows:133-134` delay 7)"),
         F("ff=near", "lua", after="e1", before="e1e", quote="TB4: and none stands within 30 yd before the 7 s"),
         E("ff=near", "lua", after="e2", before="e2e", mn=1,
           quote="TB3: 7 s later a Crypt Fearfeaster comes near the entrance (-11063.4 -1795.69 56.65), within 30 yd of One"),
         E("trigger_summon_alarusAI", "chat", any_=["CreatureEventAI"], after="ai", within=22, mn=1, premise=True,
           quote="W2: the Watcher's AI class answers `.npc aiinfo`: trigger_summon_alarusAI where the module runs, CreatureEventAI where it "
                 "does not; neither, and the world cannot be judged"),
         E("AIName: EventAI", "chat", any_=["AIName: NullAI"], after="ai", within=22, mn=1, premise=True,
           quote="W2: and his AI name: EventAI or NullAI; neither, and the world cannot be judged")]
    amb = Step("Ambush", "no Crypt Fearfeaster for 7 s, then one comes near the entrance; the world proof W2 follows at the Watcher (TB3, TB4)", a, c)
    return finish(setup, [walk, amb])


add("kc-tombbats", "_events", "Karazhan Crypt: the tomb-bat ambush, music 1171 once, the sign and a Crypt Fearfeaster 7 s later (W1, W2, TB1-TB4)",
    tombbats_card(), 80, "both",
    header=["Measures TB1-TB4 (SHEET 1.11); TB5 (the 150 s despawn) and TB6 (no Tomb Bat is spawned) are not played. The landing is 37 yd from the trigger "
            "4013008, so only this card meets it. One walks two legs as a player: to 23 yd (outside its 20 yd), then to 16.3 yd (inside); the second leg "
            "ends 25 yd from where the Fearfeaster comes (SHEET 5.1 gave -11100, 36.6 yd from it, where `CheckInteractDistance(.., 4)` = 30 yd would "
            "read `far`). W2 is taken at the end: the Watcher stands 28 yd from the trigger. The Fearfeaster is read by name and distance: `far|none` "
            "1 s after the music, `near` 8.5-11.5 s after it (the Walk step's windows end at tb+1, SHEET 9.2 K3)."],
    trash_why="the card walks 12 yd across the entrance hall; nothing is cleared (the party is god): the Fearfeaster the ambush brings is the card's own",
    timeout=200)


# ================================================================ kc-gate (W1, W2, GT1-GT4)
def gate_card():
    setup = kc_setup("a new Karazhan Crypt instance; the world proof (W1, W2) is taken; One stands 4 yd outside the gate on map 0",
                     extra=[say(OUTSIDE, "FALLBACK, setup: out of the instance, 4 yd outside the gate (areatrigger 5011's target, a31g's proven click point)"), w(6),
                            until("return not IsInInstance()", every=1, mx=30, mk="ox")])
    a = [say(".additem %d -1" % KEY, "FALLBACK, setup: no key in the bags if a former run left one"), w(1), mark("kz"),
         lua(BAG_COUNT + "return 'key=' .. trtcount(%d)" % KEY), w(1)] + player() + [
        walk_to(-11067.9, -1828.5, "a player's walk to the gate, 3.8 yd from it, still outside"), w(0.5),
        mark("g0"), say(".gobject info %d" % GATE, "FALLBACK, a GM read: the gate before"), w(2),
        mark("g1"), use_object(GATE, "the GM verb: CMSG_GAMEOBJ_USE without the key (a click could be refused by the client before it reaches the server)"), w(1),
        mark("g2"), say(".gobject info %d" % GATE, "FALLBACK, a GM read: the gate after the try"), w(2)]
    c = [E("key=0", "lua", after="kz", within=3, mn=1, premise=True, quote="no Karazhan Crypt Key 51356 in the bags; otherwise cannot judge"),
         E("GO State: 1", "chat", after="g0", within=3, mn=1, premise=True, quote="the gate 14032 stands shut before the try; otherwise cannot judge"),
         E("GO State: 1", "chat", after="g2", within=3, mn=1,
           quote="GT1: without the key a player's use leaves the gate shut (the lock refuses before `Use`: `GameObject.cpp:2349-2370`, `SpellHandler.cpp:318`)"),
         F("GO State: 0", "chat", after="g2", within=3, quote="GT1: and it does not open")]
    nokey = Step("No key", "without the Karazhan Crypt Key the use leaves the gate shut (GT1)", a, c)
    a = gm_on() + [say(".additem %d 1" % KEY, "FALLBACK, setup: the key (its quest chain 40309 / 40316 is outside the card)"), w(1)] + player() + [
        mark("k0"), click_object(GATE, "the player's right-click on the gate (the client casts Opening 6247 on it)"), w(1),
        mark("k1"), say(".gobject info %d" % GATE, "FALLBACK, a GM read: the gate after the click (sent with the click it was answered before the gate opened)"), w(2),
        w(11, "the step holds to k0+14: GT4's shut window k0+8..k0+14 is read from this step's mark k0 (SHEET 9.2 K2)")]
    c = [E("go~ 177203 state 1 -> 0", "wire", after="k0", within=2, mn=1,
           quote="GT2: with the key the player's click opens the gate at once (C++ `trig:21-23` `UseDoorOrButton(10)`, rows: the door branch, data2 10 s)"),
         E("GO State: 0", "chat", after="k1", within=3, mn=1, quote="GT2: and `.gobject info 14032` says it stands open"),
         F("GO State: 1", "chat", after="k1", within=3, quote="GT2: with the key it does not stay shut"),
         once("emote 16 by player", "GT3: the player kneels once (C++ `trig:24`, rows: B282's `gameobject_scripts` 14032)", "k0", within=2, log="wire"),
         E("go~ 177203 state 0 -> 1", "wire", after="k0+8", within=6, mn=1,
           quote="GT4: it shuts about 10 s after the open (C++ `UseDoorOrButton(10)`, rows data2 655360 = 10 s)")]
    key = Step("Key", "with the Karazhan Crypt Key a click opens the gate and the player kneels; about 10 s later it shuts (GT2-GT4)", a, c)
    a = [w(2), mark("c0"), say(".gobject info %d" % GATE, "FALLBACK, a GM read: the gate 16 s after the click"), w(2)]
    c = [E("GO State: 1", "chat", after="c0", within=3, mn=1, quote="GT4: and 16 s after the click `.gobject info 14032` says it stands shut"),
         F("GO State: 0", "chat", after="c0", within=3, quote="GT4: it did not stay open")]
    shut = Step("Shut", "16 s after the click the server holds the gate shut (GT4)", a, c)
    return finish(setup, [nokey, key, shut])


add("kc-gate", "_events", "Karazhan Crypt: the Karazhan Crypt Gate, shut without the key, open with it, the kneel, shut after 10 s (W1, W2, GT1-GT4)",
    gate_card(), 90, "both",
    header=["Measures GT1-GT4 (SHEET 1.13); this is a31g rewritten (its three steps and checks kept, W1 / W2 added, the kneel bounded `mx 1`). GT5 (a lock skill "
            "without the key, D3) is unobservable for a warrior; GT6 (the C++'s 25 s reset) is gone with KC2 item 5: the gate autocloses at 10 s by its "
            "template on both worlds. the lab’s section 6 point 12: lock 1658 opens "
            "with item 51356 or lockpicking 300. The key is added by `.additem` (FALLBACK)."],
    trash_why="the card stands outside the crypt on map 0 and nothing is fought; a unit that pulls One there is the card's noise only",
    timeout=250)


# ================================================================ kc-reload (W1, W2, L1, L2, GT7, X1, X2)
def reload_card():
    setup = kc_setup("a new Karazhan Crypt instance; the world proof (W1, W2) is taken; the key is in the bags",
                     extra=[SELF_PICK, say(".additem %d 1" % KEY, "FALLBACK, setup: the key for the gate on the way back in"), w(1), clear_target(), w(0.5)],
                     # B344 (SHEET 9.3 K8): this premise sat in "Done" with a 120 s window from `in`, a mark Setup owns (38-92.5 s long):
                     # cut, and green only because the line came 2 s after `in`. The wire logs a unit's `seen` once, at its first sight
                     # (in round 1 none came at Done's `.gm on` or hop), so the read belongs to the step that owns `in`.
                     checks=[E("seen 91920 hp", after="in", within=30, mn=1, premise=True,
                               quote="a new instance: the wire's first look at Marrowspike (about 2 s after the entrance hop; the wire logs a unit's "
                                     "`seen` once, at its first sight, so no later step can read it); otherwise cannot judge")])
    a = gm_on() + [say(".go object %d" % RUNES[0][0], "FALLBACK, setup: rune 1, the unload's witness"), w(3),
                   say(".gobject toggle %d" % RUNES[0][0], "FALLBACK, setup: the rune stands open (data2 3 h); nothing saves a rune's state, so after "
                                                         "an unload it comes back shut"), w(1),
                   mark("rw"), say(".gobject info %d" % RUNES[0][0], "FALLBACK, a GM read: the witness stands open"), w(2.5),
                   mark("bh"), say(".go creature 2565347", "FALLBACK, setup: Marrowspike's spawn"), w(5)] + \
        gm_kill(MARROW, 91920, hold=3) + [lua("ClearTarget() TargetByName('Marrowspike', true) return 'asked'"), w(1), mark("e0"),
                                          lua(MS_READ), w(1), mark("e1"), clear_target(), mark("de")]
    c = [E("GO State: 0", "chat", after="rw", within=3, mn=1, premise=True,
           quote="the unload's witness: rune 1 (4013143) stands open before One walks out; otherwise the load cannot be proven"),
         E("ms=dead", "lua", after="e0", before="e1", mn=1, premise=True,
           quote="L1: Marrowspike is dead before the load (a GM hit: his fight is kc-marrowspike's); otherwise cannot judge")]
    done = Step("Done", "Marrowspike dies to a GM hit (FALLBACK): the state to carry across a load", a, c)
    a = gm_on() + [say(ENTRANCE, "FALLBACK, setup: back to the entrance landing"), w(5)] + player() + [
        walk_to(-11068.3, -1814.1, "a player's walk onto the exit trigger 5011 (-11068.3 -1814.1, 7.7 yd from the landing)"),
        until("return not IsInInstance()", every=1, mx=20, mk="xo"), w(3), say(".gps", GPS), w(2), mark("xoe")]
    c = [E("Map: 0 (Eastern Kingdoms)", "chat", after="xo", before="xoe", mn=1,
           quote="X2: the exit trigger 5011 lands outside on map 0 (the `.gps` reply) ..."),
         E("Y: -1828", "chat", after="xo", before="xoe", mn=1,
           quote="X2: ... at -11068.9 -1828.6, 4 yd outside the gate (the `.gps` reply; X and Z may be ground-snapped, so the Y is read)")]
    out = Step("Out", "One walks out through the exit trigger: he lands outside the gate (X2)", a, c)
    a = [w(25, "outside for the instance's unload delay (Instance.UnloadDelay 20000 ms on i2 / i3)"),
         mark("xk"), click_object(GATE, "the player's right-click on the gate with the key (GT7)"), w(2.5),
         walk_to(-11068.3, -1811.7, "a player's walk through the open gate onto the entrance trigger 5008 (-11068.3 -1811.7), inside the gate's 10 s"),
         until("return IsInInstance()", every=1, mx=25, mk="xi"), w(2), say(".gps", GPS), w(2), mark("xie")]
    c = [E("go~ 177203 state 1 -> 0", "wire", after="xk", within=4, mn=1,
           quote="GT7: the keyed click opens the gate after the load, and the walk through it reaches 5008"),
         E("X: -11068", "chat", after="xi", before="xie", mn=1, quote="X1: the entrance trigger 5008 lands inside at -11068.1 -1806.4 (the `.gps` reply) ..."),
         E("Y: -1806", "chat", after="xi", before="xie", mn=1, quote="X1: ... (the `.gps` Y)")]
    inn = Step("In", "after the unload delay One clicks the gate with the key and walks in through the entrance trigger: he lands at the landing (GT7, X1)", a, c)
    a = [w(8)] + gm_on() + [mark("rg"), say(".go creature 2565347", "FALLBACK, a GM read: Marrowspike's spawn, where his corpse or his absence is read"), w(5),
                            lua("ClearTarget() TargetByName('Marrowspike', true) return 'asked'"), w(1), mark("rd"),
                            lua(MS_READ), w(1), mark("rde"), clear_target(),
                            say(".go object %d" % TOMB_DOOR, "FALLBACK, a GM read: the Tomb of the Unrepentant"), w(4),
                            mark("ld"), say(".gobject info %d" % TOMB_DOOR, "FALLBACK, a GM read: the door as the server holds it after the load"), w(2.5),
                            say(".go object %d" % RUNES[0][0], "FALLBACK, a GM read: the unload's witness"), w(4),
                            mark("rx"), say(".gobject info %d" % RUNES[0][0], "FALLBACK, a GM read: rune 1 after the load"), w(2.5)]
    c = [E("ms=dead", "lua", any_=["ms=none"], after="rd", before="rde", mn=1,
           quote="L1: after the load Marrowspike is still dead (a corpse) or not spawned (the core's saved respawn time, 604800 s); alive is the defect"),
         # L2 is written to KC2 item 6 (fork 179e8ffa7): Marrowspike's death is saved and OnObjectCreate opens the Tomb door again after a load.
         # The rows have no such hook (D10): red on the rows world unless kc-rows solves it, and on a C++ world before the lab’s build.
         E("GO State: 0", "chat", after="ld", within=4, mn=1,
           quote="L2: after the load the Tomb of the Unrepentant stands open again, Hivaxxis is not sealed (KC2 item 6: the death saved, the door opened "
                 "on its creation). RED on the rows world (D10: nothing reopens it) unless kc-rows solves it, and on a C++ world before the lab’s build of KC2"),
         F("GO State: 1", "chat", after="ld", within=4, quote="L2: it does not come back shut"),
         E("GO State: 1", "chat", after="rx", within=4, mn=1, premise=True,
           quote="the instance was unloaded and loaded again: rune 1, open before the walk out (3 h), stands shut; otherwise the load is not proven "
                 "and L1 / L2 cannot be judged")]
    reads = Step("Reads", "after the load (rune 1, opened before, is shut again) Marrowspike stays dead and the Tomb door stands open (L1, L2)", a, c)
    return finish(setup, [done, out, inn, reads])


add("kc-reload", "_dungeon", "Karazhan Crypt: a load across the exit and the gate, Marrowspike staying dead, the Tomb door open again (W1, W2, L1, L2, GT7, X1, X2)",
    reload_card(), 160, "reload",
    header=["Measures L1, L2, GT7, X1 and X2 (SHEET 1.14, 1.13, 1.16). Rune 1 is opened by a GM toggle as the unload's witness (no save keeps a rune's "
            "state: shut again after the load proves the load); Marrowspike dies to a GM hit; One walks out through 5011, waits out the unload "
            "delay, clicks the gate with the key and walks in through 5008; the `.gps` after each trigger names where he landed; Marrowspike is read dead or "
            "absent after the load and the Tomb door open (KC2 item 6; D10 on the rows world). Run on i2 / i3 only (Instance.UnloadDelay 20000 ms; 1800000 on "
            "i1, w1, w2). "
            "the lab’s section 6 point 14: no instance_data_slot rows for map 800 (L3 has no reader)."],
    runs=("i2", "i3"), trash_why="the card plays at the entrance landing and one spawn; nothing is cleared (the party is god) and no window reads a trash entry",
    timeout=420)


# ================================================================ kc-zone-pull (W1, W2, ZP1, ZP2), two players
def zone_pull_card():
    setup = kc_setup("a new Karazhan Crypt instance for the group; Two is summoned to the entrance landing and stays; the world proof is taken", summon=True)
    a = gm_on() + [say(".go creature 2565643", "FALLBACK, setup: a Risen Crypt Guard 2565643 (-11091.4 -1747.0 43.6), 63 yd from the landing"), w(5),
                   mark("pk"), lua(TWO_STATE), w(1), mark("pke")]
    c = [E("two=calm", "lua", after="pk", before="pke", mn=1, premise=True, quote="ZP1: Two is not in combat before the pull; otherwise cannot judge"),
         E("vis=1 far=1", "lua", after="pk", before="pke", mn=1, premise=True,
           quote="ZP1: and One's client holds him (fresh flags) beyond 30 yd (the entrance landing, about 63 yd off); otherwise cannot judge")]
    park = Step("Park", "Two stands at the entrance landing, calm and about 63 yd from One, who stands beside a Risen Crypt Guard (ZP1 premises)", a, c)
    a = [mark("p")] + player() + [pick_alive(GUARD), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(91925), 10, after="p"), mark("a"), MELEE_OFF,
         until(TWO_IN, every=0.5, mx=12), mark("z1"), lua(TWO_STATE), w(1), mark("pe")]
    c = [prem_att(91925, "the Guard"),
         E("vis=1 far=1", "lua", after="z1", before="pe", mn=1, premise=True,
           quote="ZP1: Two is still held by One's client and still beyond 30 yd at the read (a far pull, not a walk-in); otherwise cannot judge"),
         E("two=combat", "lua", after="z1", before="pe", mn=1,
           quote="ZP1: Two, about 63 yd off, is in combat within 6 s of the pull (the zone pull, KC2 item 1). RED on the rows world until kc-rows' pull "
                 "rules (D1), and on a C++ world before the lab’s build of KC2 (the old hook's dead `!IsInCombat()` test)")]
    pull = Step("Pull", "One pulls a Risen Crypt Guard as a player: the group's far member is pulled into the fight (ZP1)", a, c)
    a = [w(9), mark("z3"), lua(TWO_STATE), w(1), mark("z3e")] + gm_kill(GUARD, 91925, "d", 2) + \
        [say(".combatstop Two", "FALLBACK, setup: the group's far member lets go"), w(1),
         say(".bot strategy -stay Two", "FALLBACK, setup: Two follows again (+stay is saved with the bot)"), w(1), mark("de")]
    c = [E("vis=1 far=1", "lua", after="z3", before="z3e", mn=1, premise=True,
           quote="ZP2: Two is still held by One's client and beyond 30 yd; otherwise cannot judge"),
         E("two=combat", "lua", after="z3", before="z3e", mn=1,
           quote="ZP2: and Two is still in combat about 12 s into the fight (the 3 s re-pulse, `Creature.cpp:930`; D1: RED on the rows world until "
                 "kc-rows' pull rules, and on a C++ world before the lab’s build of KC2)")]
    held = Step("Held", "the fight lasts: Two is still in combat about 12 s after the pull (ZP2); the Guard then dies to a gated kill", a, c)
    return finish(setup, [park, pull, held])


HEALTH_GUARD = 10259
HP[91925] = 11285

add("kc-zone-pull", "_events", "Karazhan Crypt: the zone pull, a far player of the group pulled into a trash fight (W1, W2, ZP1, ZP2)", zone_pull_card(), 100, "both",
    header=["Live: KC2 item 1 (fork 179e8ffa7) dropped the hook's dead `!IsInCombat()` test, so the C++ pulls the instance once 230 has built it; the "
            "rows' pull rules (command 49 under 43001-gated map conditions) come with kc-rows: until then the rows world is red (D1), as is a C++ world "
            "before the build. Measures ZP1 and ZP2 (SHEET 1.12) with two players: One "
            "(the login) and the bot Two, grouped by trt's Parta step. Two is summoned to the entrance landing and kept there (`+stay`), about 63 yd from the "
            "Risen Crypt Guard 2565643 One pulls. The read is Lua on One's client: Two's party unit found by name, `UnitAffectingCombat`, `UnitIsVisible` "
            "and `CheckInteractDistance(u, 4)` (beyond 30 yd). A run stopped inside the card leaves Two's `+stay` saved: `.bot strategy -stay Two` by hand."],
    companion=["Two"], timeout=300)


# ================================================================ the three cards this set replaces, and main
RETIRED = [("_dungeon", "a31"), ("_dungeon", "a31i3"), ("_events", "a31g")]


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
        print("kc_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("kc_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
