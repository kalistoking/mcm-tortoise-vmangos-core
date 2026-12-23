import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Frostmane-Hollow"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Frostmane Hollow"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Frostmane-Hollow/fh_cards.py"

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz -5024.0 -1443.1 499.8 0"  # map 0, areatrigger 5663's target (SHEET 1.3)
UNBIND = ".instance unbind 822"
ENTRANCE = ".go xyz -7522.7 -3588.8 200.0 822"  # areatrigger 5662's landing, just inside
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
        self.trash_why = trash_why or ("the card plays at one spot of a door-less dungeon: a boss room holds only the boss and his linked "
                                       "units (SHEET 1.1, 1.3), the pull is at the spawn and nothing is cleared (the party is god): a "
                                       "trash unit that joins the fight is a fight with a god, and no window reads an entry but the "
                                       "card's own")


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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-frostmane-hollow loaded) and on a rows world (the module not "
            "loaded, frostmane_hollow_as_rows.sql applied). The world picks the mode; the card neither cleans nor switches it. The "
            "Setup records the world: the instance store (W1: `.debug instancedata 0` reads a clean slot 0 on both) and the AI class "
            "of Hailar (W2: boss_hailar_the_frigidAI on a C++ world, CreatureEventAI on a rows world).",
    "reload": "ONE CARD, RUN TWICE, on i2 or i3 only (Instance.UnloadDelay 20000; 1800000 on i1, w1, w2): on a C++ "
              "world (mod-frostmane-hollow loaded) and on a rows world (the module not loaded, frostmane_hollow_as_rows.sql applied). "
              "The world picks the mode; the card neither cleans nor switches it. The Setup records the world (W1, W2).",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Frostmane-Hollow/fh_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Frostmane-Hollow/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT[c.world]):
        L.append(ln)
    for ln in wrap_comment("# ", "The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a "
                                 "rows defect (SHEET.md 8.2). A premise that fails is `nelze posoudit`, not red."):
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
    L.append('family = "fh"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Frostmane Hollow"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-frostmane-hollow/",')
    L.append("]")
    L.append('dungeon = "Frostmane Hollow"')
    L.append("depends = [")
    for d in ["core:modules/mod-frostmane-hollow/", "rows:FrostmaneHollow", "trt:crates/trt/"]:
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
    L.append("map = 822")
    L.append("instanced = true")
    L.append('module = "mod-frostmane-hollow"')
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
# cannot face, so the faces sit before and between the long waits. A face sets its own camera distance: zoom_out() comes after the
# last face, right before a shot (the zf_cards.py idiom, e450cbd81).
FACE = A({"face": "target"}, "the player turns to the unit he has selected, so the run shows the event")


def hp_to(name, pct, mk_before, mk_reached, dmg, every=2):
    """GM hits (spell form) every 2 s until the unit is under pct %; mk_reached is the moment it is. dmg is small enough to
    land inside the HP range of the event that is read, not past it."""
    n = esc(name)
    cond = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
            "return UnitHealth('target')*100/UnitHealthMax('target') < %d" % (n, n, pct))
    return [mark(mk_before), until(cond, every=every, mx=40, mk=mk_reached, sayc=GM_HIT % dmg,
                                   c="FALLBACK: the HP step is a GM hit (spell form), every 2 s until under %d %%" % pct)]


def new_instance(tag, hop_cmd=None, hop_why="", seen=None, seen_within=25):
    """Out of the temple, unbound from outside, then (if hop_cmd) a new instance by the hop. Marks out<tag>, in<tag>.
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
        if seen:
            checks.append(E("seen %d hp" % seen, after="in" + tag, within=seen_within, mn=1, premise=True,
                            quote="a new instance: the wire's first look at the unit at the entry; otherwise cannot judge"))
    return acts, checks


def lab_proof(name, tag=""):
    """`lab = false` is judged on the reply to a `.npc aiinfo` said right after the mark `ai`<tag> (a release build has no knob line).
    The pick is followed by a `.gps` round trip (the barrier, CG round 1 / SHEET 9.4: on i3 a world stall ran the chat command before
    the selection reached the server): its reply comes after the stall, and the next say finds the selection taken. The reply to
    `.npc aiinfo` is waited for too (20 s; i3 stalls 6-7 s)."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag, "the `lab` precondition's window: no knob line may come (Frostmane Hollow has no knob boss)"),
            say(".npc aiinfo"), wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), clear_target(), w(0.5)]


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


# ================================================================ Frostmane Hollow: units, helpers
# health_max: SHEET 1.1 (the lab’s section 6 point 1); a kill is `.damage <HP * 1.3, rounded up to 100> 1 585`
HP = {63130: 2791, 36519: 356, 63129: 1894, 63137: 943, 63132: 816, 63133: 1599, 63131: 2147}


def dmg_for(entry):
    return int(math.ceil(HP[entry] * 1.3 / 100.0)) * 100


HAILAR, RITUALIST, KANZA, SNOWCALLER = "Hailar the Frigid", "Frostmane Ritualist", "Kan'za the Seer", "Frostmane Snowcaller"
OBOKA, TANSHA, UBUKAZ = "Handler Oboka", "Tan'sha the Sleek", "Battlemaster Ubukaz"
RANIX, EVENPIKE = "Ranix Crackbolt", "Archaeologist Evenpike"
HAILAR_GUID, RIT_GUID, KANZA_GUID, OBOKA_GUID, TANSHA_GUID, UBUKAZ_GUID = 2596345, 2596501, 2596344, 2596338, 2596336, 2596335
RANIX_GUID, EVENPIKE_GUID, TABLET = 2597325, 2597323, 5030898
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


# the quest log read (Maraudon's trtq) and the side by race (UnitFactionGroup is nil while GM is on; sfk's ALLY_LUA: never by faction)
LUA_Q = ("function trtq(t) for i = 1, GetNumQuestLogEntries() do "
         "local ti, l, tag, h, c, done = GetQuestLogTitle(i) if ti == t then return 'qlog done=' .. tostring(done) end end return 'qlog absent' end "
         "function trtal() return ({ Human = 1, Dwarf = 1, ['Night Elf'] = 1, Gnome = 1, ['High Elf'] = 1 })[UnitRace('player') or ''] end "
         "return 'helpers'")
LUA_QDUMP = ("local s = '' for i = 1, GetNumQuestLogEntries() do local ti, l, tag, h, c, done = GetQuestLogTitle(i) "
             "s = s .. i .. '=' .. tostring(ti) .. '/' .. tostring(l) .. '/' .. tostring(h) .. '/' .. tostring(done) .. '; ' end "
             "return 'qdump n=' .. GetNumQuestLogEntries() .. ' ' .. s")
# the quest frame (Maraudon's a41 helpers): accept, turn in, through the greeting panel or the gossip
LUA_QUEST = (
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtturn() if QuestFrameRewardPanel:IsVisible() then if GetNumQuestChoices() > 0 then GetQuestReward(1) else GetQuestReward() end return 'rewarded' end "
    "if QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'complete' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
    "return 'helpers'")
BAG_COUNT = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
             "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':') then "
             "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end ")
# The player's loot is 1.12's shift-click auto-loot as the client's own switch (dm_cards.py: a scripted loot click takes nothing)
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"
SELF = [lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.quest add/remove` act on the selected player)"), w(0.5)]


def drop_item(item, why):
    return lua("local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
               "if l and string.find(l, 'item:%d:') then PickupContainerItem(b, s) DeleteCursorItem() n = n + 1 end end end "
               "return 'dropped %d=' .. n" % (item, item), why)


def gossip_read(tag):
    """The open gossip frame: its options, the available quests' titles and its text (first 200 characters)."""
    return ("local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
            "local a = { GetGossipAvailableQuests() } local q = '' i = 1 while i <= table.getn(a) do q = q .. '[' .. tostring(a[i]) .. ']' i = i + 2 end "
            "local t = string.gsub(tostring(GetGossipText()), '%%s+', ' ') "
            "return '%s open=' .. (GossipFrame:IsVisible() and 1 or 0) .. ' options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' quests=' .. q .. "
            "' gossip=' .. string.sub(t, 1, 200)" % tag)


def EYES(shot_name, quote):
    return {"eyes": shot_name, "quote": qt("E", quote)}


def shot(n, watch=None, c=None):
    d = {"shot": n}
    if watch is not None:
        d["watch"] = watch
    return A(d, c)


def zoom_out():
    return [lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again before the shot"), w(1)]


def kill_around(keep, ticks=24, radius_note="30 yd", why=None):
    """GM-kill every living hostile unit within reach of One except `keep`: TargetNearestEnemy skips corpses. Two phases a tick pair
    apart because the server's selection follows the client's a frame late: pick, then read and hit."""
    keeps = " and ".join("UnitName('target') ~= '%s'" % esc(k) for k in keep.split("|"))
    code = ("if trtK == 1 then trtK = 0 if UnitExists('target') and %s and not UnitIsDead('target') "
            "and CheckInteractDistance('target', 4) then SendChatMessage('.damage 50000 1 %d', 'SAY') end return false end "
            "trtK = 1 TargetNearestEnemy() return false" % (keeps, GM_HIT_SPELL))
    return [lua("trtK = 0 ClearTarget() return 'neighbours'"),
            until(code, every=0.7, mx=ticks,
                  c=why or "FALLBACK, setup: what stands within %s of the spot dies to GM hits" % radius_note),
            w(1), clear_target()]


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


def prem_att(entry, nm, since="p"):
    return E(att(entry), after=since, within=24, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)


def yell_checks(rid_y, yell, rid_s, sound, nm, after="p", before="y", within=None, what="yells it"):
    """A yell and its sound, once each (mn 1 mx 1: a doubled line is a defect)."""
    kw = {"within": within} if within is not None else {"before": before}
    return [E(yell, "chat", after=after, mn=1, mx=1, quote="%s: %s once (`DoScriptText` / the rows' broadcast text carry the same string)" % (rid_y, what), **kw),
            E("sound 2d %d" % sound, after=after, mn=1, mx=1, quote="%s: and %s plays sound %d once" % (rid_s, nm, sound), **kw)]


def hold_marks(first_wait, second_wait):
    """After the mark `a`: wait, the mark `y` (a+first_wait), wait, the end mark `pe`."""
    return [w(first_wait), mark("y"), w(second_wait), mark("pe")]


def boss_kill(name, entry, mk="d", hold=5):
    """The gated kill: the pick is proven by the loop (a Lua .damage hits the old selection), `.damage <max HP * 1.3> 1 585` every
    second until the client sees the corpse. The mark `d` is right before the first hit; the end mark `de` closes the step."""
    return gm_kill(name, entry, mk, hold) + [mark("de")]


def pull_loops():
    """The walk-in pull first (a silent grace loop, 0.5 s ticks, up to 10 s), then the GM-hit fallback (1 s ticks, up to 4)."""
    return [until(IN_COMBAT, every=0.5, mx=20),
            until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB)]


def pull(name, entry, melee_on=False):
    """The pull as a player (SHEET 5.1): One stands on the spawn with GM on; the mark `p`, `.gm off` there is the pull (0 yd), the pick
    and the hold. A silent grace loop waits up to 10 s for the unit's aggro; only then does the fallback loop say a GM hit (spell form,
    1 point) while the unit is still out of combat. Then the pull is waited for: `attack start by <entry> on <anyone>`, the mark `a`."""
    acts = [mark("p")] + player() + [pick_alive(name), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(entry), 10, after="p"), mark("a")]
    return acts if melee_on else acts + [MELEE_OFF]


def fh_setup(text, boss=None, hop_hailar=True, pre=(), extra=(), checks=()):
    """Setup, a control step. GM and god on, out, unbound, a new instance by the entrance hop (5662's landing; no door), W1 (the
    instance store answers, slot 0 clean). With `hop_hailar` the hop to Hailar's spawn and W2 (`.npc aiinfo` at him), then `pre`, the
    hop to the card's boss `boss` = (guid, name, [(entry, mn, name) ...] units to be seen) with its `seen` premises, `extra`."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    a, chk = new_instance("", ENTRANCE, "the entrance landing (Frostmane Hollow has no door): a new instance")
    acts += a
    acts += [mark("w"), say(".debug instancedata 0", "FALLBACK, setup: W1, the instance store (SHEET 1.4): a clean slot 0 on both worlds"),
             wait_for("chat", "Instance data 0 = ", 20, after="w")]
    chk.append(E("Instance data 0 = 0", "chat", after="w", within=22, mn=1, premise=True,
                 quote="W1: the instance's store answers with a clean slot 0 (GenericInstanceData on both worlds); otherwise cannot judge"))
    if hop_hailar:
        acts += [mark("wh"), say(".go creature %d" % HAILAR_GUID, "FALLBACK, setup: Hailar's spawn (Frostmane Hollow has no door, nothing is passed)"),
                 w(5)]
        chk.append(E("seen 63130 hp", after="in", within=90, mn=1, premise=True,
                     quote="a new instance: the wire's first look at Hailar at his spawn; otherwise cannot judge"))
        acts += lab_proof(HAILAR)
        chk += w2_checks()
    acts += list(pre)
    if boss:
        bguid, bname, seen = boss
        acts += [mark("bh"), say(".go creature %d" % bguid, "FALLBACK, setup: %s's spawn (Frostmane Hollow has no door)" % bname), w(5)]
        for entry, mn, nm in seen:
            chk.append(E("seen %d hp" % entry, after="bh", within=30, mn=mn, premise=True,
                         quote="a new instance: the wire's first look at %s at %s's spawn; otherwise cannot judge" % (nm, bname)))
    acts += list(extra)
    chk += list(checks)
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


def w2_checks(tag="ai"):
    return [E("boss_hailar_the_frigidAI", "chat", any_=["CreatureEventAI"], after=tag, within=22, mn=1, premise=True,
              quote="W2: Hailar answers `.npc aiinfo` with his C++ AI class (a C++ world) or CreatureEventAI (a rows world); neither, and "
                    "the world cannot be judged"),
            E("AIName: ", "chat", after=tag, within=22, mn=1, premise=True,
              quote="W2: the `.npc aiinfo` reply came (its AIName line records whether the as_rows is on the world)")]


RT2_ANY = ["63130: 41592", "aura+ 63130 41592", "41592 by 36519"]


def ritual_checks():
    """fh-hailar and fh-ritualists (Opus review F2): the hop to Hailar's spawn sits in the control Setup, so W2 and RT1 are premises of a
    control step and a world that cannot be told stops the card. The Setup holds 4 s more after its `.npc aiinfo` read, so it lasts past
    wh+12 and RT2's window (rt2_check) ends inside it."""
    return [E("seen 36519 hp", after="wh", within=12, mn=5, mx=5, premise=True,
              quote="RT1: five Frostmane Ritualists stand around Hailar, the entry's only spawns (SHEET 1.6); otherwise cannot judge")]


def rt2_check():
    """RT2, read from the Setup's mark `wh` by the first later step (not a control: a missing ritual is red, not `nelze posoudit`)."""
    return E("auras: 41592", any_=RT2_ANY, after="wh", within=12, mn=1,
             quote="RT2: the ritualists channel Frostmane Ritual 41592 at Hailar from their spawn (his aura list at the first look, or the aura / "
                   "cast line within 12 s of the hop; `boss:102-129` against 3651902 TIMER_OOC)")


RIT_SETUP = ("a new Frostmane Hollow instance; the store answers (W1); One stands at Hailar's spawn with GM on, five ritualists around him (RT1) "
             "and the world told from his AI class (W2)")


RIT_HITS = ["Frostmane Ritualist crits you", "Frostmane Ritualist misses you", "Frostmane Ritualist attacks"]


def rt5_checks(after, before, rid="RT5"):
    return [F("Frostmane Ritualist hits you", "combat", any_=RIT_HITS, after=after, before=before,
              quote="%s: no ritualist swings at One (REACT_PASSIVE / MELEE 0)" % rid),
            F("move 36519", after=after, before=before, quote="%s: and none moves (combat movement off)" % rid)]


# ================================================================ fh-hailar (W1, W2, RT1, RT2, HL1-HL8, RT3, RT5, RT6, RT8, RT14)
def hailar_card():
    setup = fh_setup(RIT_SETUP, extra=[w(4)], checks=ritual_checks())
    ln = att(63130)
    # Pull: melee held to a+34 (the five channels keep him full): the second Flash Freeze comes at 24-28 s, up to 3 s later behind a
    # Frostbolt cast (Opus review F8)
    a = pull(HAILAR, 63130, melee_on=True) + hold_marks(4, 30) + [MELEE_OFF]
    c = [rt2_check(), prem_att(63130, "Hailar the Frigid")] + \
        yell_checks("HL1", "Embrace the cold...", "HL2", 60706, "Hailar", what="Hailar yells it") + [
        TS(ln, 16803, 63130, 0, 3, "HL7: Flash Freeze 16803 at 0-1 s (base list 63130 slot 1)"),
        T(ln, "16803 by 63130", 0, 33, "HL7: and again every 24-28 s (up to 3 s later behind a Frostbolt cast): two casts inside the first 33 s",
          mn=2),
        TS(ln, 8406, 63130, 3, 5, "HL8: Frostbolt 8406 at 1-3 s plus its 3 s cast (base list 63130 slot 2)")] + \
        rt5_checks("s1", "pe") + [
        F("aura- 63130 41592", after="s1", before="pe",
          quote="RT6: the ritual stays on Hailar through the fight (rows: the channel is kept, 31756 has no enter-combat bit; C++: not in combat)")]
    pull_s = Step("Pull", "Hailar is pulled as a player at his spawn and held 34 s: the ritual was on him at the hop (RT2), his yell and sound once, Flash Freeze and Frostbolt on their "
                          "timers, no ritualist swings or moves and the ritual stays up (RT2, HL1, HL2, HL7, HL8, RT5, RT6)", a, c)
    # Half (Opus review F3): one GM hit of 1850 leaves 941 (33 %). The five channels heal 750 a second; the rows' HP rule is read every
    # 500 ms and holds at 1395 or less (49 %): 941 + 450 at the worst read = 1391. A crit (2775) still leaves 16. No hit loop: two
    # queued hits in an i3 stall would kill him.
    a = [pick_alive(HAILAR), w(0.5), FACE, mark("h0"),
         say(GM_HIT % 1850, "FALLBACK: the HP step is one GM hit (spell form) of 1850 of 2791: he is at 33 % for the HP checks of both worlds"),
         wait_for("wire", "hp- 63130", 10, after="h0"), mark("h"), w(6), mark("dk")]
    c = [E("Let the chill overcome...", "chat", after="h0", before="dk", mn=1, mx=1,
           quote="HL3: under half health he says it once (`boss:49-58`; rows 6313002 HP rule; the window opens before the push)"),
         E("sound 2d 60707", after="h0", before="dk", mn=1, mx=1, quote="HL4: and plays sound 60707 once"),
         E("hp+ 63130", after="h", within=6, mn=3,
           quote="RT3: the ritual heals Hailar (150 a second per channel): at least three health gains in the 6 s after the push")] + \
        rt5_checks("s2", "dk") + [
        F("aura- 63130 41592", after="s2", before="dk", quote="RT6: and the ritual still stays up through the push")]
    half = Step("Half", "Hailar is pushed under half health by one GM hit: his line and sound once, and the ritual heals him back (HL3, HL4, RT3; "
                        "RT5 / RT6 run on to the mark dk, the end of this step)", a, c)
    a = gm_kill(HAILAR, 63130, "d", 2) + [w(0.8), say(".gps", GPS), w(3), mark("cb"),
                                          lua("return 'combat=' .. tostring(UnitAffectingCombat('player'))"), w(2), mark("de")]
    c = [E("hp- 63130 0/", after="d", within=10, mn=1, premise=True, quote="the gated kill lands (the step's own premise)")] + \
        yell_checks("HL5", "Destruction...", "HL6", 60708, "Hailar", after="d", within=4, what="Hailar yells his death line") + [
        E("combat=nil", "lua", after="cb", within=3, mn=1,
          quote="RT8: after Hailar's death One is out of combat (C++: no ritualist enters combat, the positive channel adds none and a "
                "re-cast waits for the channel's end; rows: fh-rows abefdbfe sets the link flag to 2, D1, so no ritualist AttackStarts One; "
                "red only on a rows world still on the older package)"),
        F("41592 by 36519", after="d", before="de", quote="RT14: after Hailar's death no ritual is cast (no living Hailar: FindNearestCreature / SKIP_MISSING)")]
    death = Step("Death", "Hailar dies to a gated kill: his death line and sound once, One leaves combat, no ritual is cast (HL5, HL6, RT8, RT14)", a, c)
    return finish(setup, [pull_s, half, death])


add("fh-hailar", "Hailar", "Frostmane Hollow: Hailar the Frigid, his three lines, Flash Freeze and Frostbolt, the five ritualists' ritual, One out of combat "
    "after the kill (RT1-RT3, RT5, RT6, RT8, RT14, HL1-HL8)", hailar_card(), 160, "both",
    header=["Measures W1, W2, RT1, RT2, RT3, RT5, RT6, RT8, RT14 and HL1-HL8 (SHEET 1.4-1.6; HL9 and RT15 have no card, 8.1). The Setup is the new "
            "instance, W1, the hop to Hailar, W2 and RT1 (premises of a control step); RT2 is read from the hop by the Pull step (not a control, so "
            "a missing ritual is red and not `nelze posoudit`). Hailar is pulled as a player at his spawn (GM on, `.gm off` is the pull) and held "
            "34 s with melee on: his aggro line and sound once, "
            "Flash Freeze and Frostbolt on their timers, no ritualist swings or moves and the ritual never drops (forbids split per step: the judge "
            "cuts a window at its step). The Half step pushes him under 50 % with one GM hit of 1850 (the five channels heal 750 a second, so a "
            "hit of 1400 every 2 s as in SHEET 7 would never get there; 941 left is under the rows' 49 % at its next 500 ms read): his 50 % line "
            "once and the heal after it. The Death step is a gated kill: the death line, One out of combat at d+8 (RT8) and no ritual cast "
            "(RT14). RT8 is green on a rows world with fh-rows abefdbfe (D1 fixed: the link flag 2), red on one still on the older package. "
            "This card replaces a48c and a48i3."],
    timeout=320)


# ================================================================ fh-ritualists (W1, W2, RT1, RT2, RT4, RT7, RT9-RT13)
def ritualists_card():
    setup = fh_setup(RIT_SETUP, extra=[w(4)], checks=ritual_checks())
    # Sight: the ritualist at 2596501 (14.1 yd from Hailar, outside his 5 yd floor); RT7 is read with GM on; then GM off, 10 s
    a = [say(".go creature %d" % RIT_GUID, "FALLBACK, setup: the ritualist 2596501's spawn (14.1 yd from Hailar)"), w(5)] + \
        lab_proof(RITUALIST, "2") + [
        mark("r"), say(".gm off"), w(1), say(".gm visible on"), w(8),
        lua("return 'r_near combat=' .. tostring(UnitAffectingCombat('player'))"), w(1), mark("re0"),
        say(".gps", GPS), w(1.5), mark("re")]
    c = [rt2_check(),
         E("Combat-Movement is off", "chat", after="ai2", within=22, mn=1,
           quote="RT7: the ritualist's AI has combat movement off (C++ `Reset`; rows 3651901 COMBAT_MOVEMENT 0)"),
         E("Melee attacking is off", "chat", after="ai2", within=22, mn=1,
           quote="RT7: and melee off (C++ `Reset`; rows 3651901 MELEE 0)"),
         E("r_near combat=nil", "lua", after="r", within=12, mn=1,
           quote="RT4: One stands at 0 yd from the ritualist (GM off, Hailar 14 yd off) and is not in combat after 10 s"),
         F("attack start by 36519", after="r", before="re",
           quote="RT4: no ritualist attacks on sight (REACT_PASSIVE / NO_AGGRO); the .gps chat line closes the window"),
         F("attack start by 63130", after="r", before="re", quote="RT4: and Hailar does not come either")]
    sight = Step("Sight", "The ritual was on Hailar at the hop; One reads the ritualist's AI flags, then stands among them as a player: "
                          "nobody attacks him (RT2, RT4, RT7)", a, c)
    # Hit: a GM hit stands in for a swing (FALLBACK); the master comes by the link and the hit ritualist stays passive
    a = [pick_alive(RITUALIST), w(0.5), FACE, mark("k"),
         say(GM_HIT % 100, "FALLBACK: a GM hit (spell form) stands in for a swing at the ritualist (a player would swing)"),
         w(10), mark("ke"), say(".gps", GPS), w(1.5), mark("kg")]
    c = [E("attack start by 63130", after="k", within=5, mn=1,
           quote="RT9: a hit on a ritualist pulls Hailar (linking 2596501 -> 2596345, flag 2: an aggro pulls the master)")] + \
        rt5_checks("k", "kg", "RT10") + [
        F("attack start by 36519", after="k", before="kg", quote="RT10: the hit ritualist does not start a fight of its own"),
        F("target 36519 -> player", after="k", before="kg",
          quote="RT10: and does not turn to One (C++: AttackStart is empty). Rows: D10 (the EventAI AttackStart sets the target with melee off) "
                "is masked: the ritual channel keeps Hailar as the cast target, so no target line to One is sent (fh-rows-2 GO 74b5cb1b; "
                "green on rows in the lab’s r81)")]
    hit = Step("Hit", "One hits a ritualist: Hailar comes by the link, the ritualist neither swings nor moves (RT9, RT10)", a, c)
    # Evade: GM on drops One from every threat list: every unit evades
    a = [mark("ev"), say(".gm on"), w(11), lua("ClearTarget() return 'clear'"), pick(RITUALIST, every=0.5, mx=20),
         mark("gb3"), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
         wait_for("chat", "X: ", 20, after="gb3"), w(1), mark("ai3"), say(".npc aiinfo"), wait_for("chat", "AIName: ", 20, after="ai3"), w(0.5),
         mark("rd"),
         lua("if UnitName('target') ~= 'Frostmane Ritualist' then return 'rit target=none' end "
             "local h, m = UnitHealth('target'), UnitHealthMax('target') local hp = 'full' if h < m then hp = h .. '/' .. m end "
             "return 'rit combat=' .. tostring(UnitAffectingCombat('target')) .. ' hp=' .. hp"),
         w(1), clear_target(), mark("ee")]
    c = [E("Combat-Movement is off", "chat", after="ai3", within=22, mn=1,
           quote="RT11: after the fight is dropped the ritualist is still passive: combat movement off (rows: OnCombatStop turns it on, D2; "
                 "fh-rows abefdbfe's leave-combat rule 3651905 turns it off again: red only on a rows world still on the older package)"),
         E("Melee attacking is off", "chat", after="ai3", within=22, mn=1,
           quote="RT11: and melee off (rows: D2, fixed by 3651905 in fh-rows abefdbfe)"),
         E("rit combat=nil", "lua", after="rd", within=4, mn=1,
           quote="RT12: with its attacker gone the hit ritualist leaves combat (C++: D9, UpdateAI never evades: expected red on C++ until FH2 item 1)"),
         E("hp=full", "lua", after="rd", within=4, mn=1, quote="RT12: and is healed to full (C++: D9)"),
         E("aura+ 63130 41592", any_=["41592 by 36519"], after="ev", within=15, mn=1,
           quote="RT13: after the evade the ritual is back on Hailar (his evade removes 41592, which ends each channel: `Unit.cpp:4414`; "
                 "C++ re-cast within 1-5 s; rows 3651902 500 ms after Reset)")]
    ev = Step("Evade", "One goes GM: every unit evades. 15 s later the ritualist is still passive, out of combat and healed, and the ritual is back on Hailar "
                       "(RT11, RT12, RT13)", a, c)
    return finish(setup, [sight, hit, ev])


add("fh-ritualists", "Hailar", "Frostmane Hollow: the five Frostmane Ritualists, passive, never aggro, pull Hailar when hit, and what is left after an evade "
    "(RT1, RT2, RT4, RT7, RT9-RT13)", ritualists_card(), 140, "both",
    header=["Measures W1, W2, RT1, RT2, RT4, RT7 and RT9-RT13 (SHEET 1.6). The Setup takes the hop to Hailar, W2 and RT1 (premises of a control "
            "step); RT2 is read from the hop by the Sight step (not a control). The "
            "Sight step reads `.npc aiinfo` at the ritualist 2596501 (RT7: combat movement and melee off), then stands One among them as a "
            "player for 10 s (RT4). The Hit step: a GM hit stands in for a swing (FALLBACK); Hailar comes by the link (RT9), the ritualist neither "
            "swings, moves nor turns to One (RT10). The Evade step: `.gm on` drops One from every threat list; 15 s later the ritualist's AI flags, combat flag "
            "and health are read (RT11, RT12) and the ritual back on Hailar (RT13). Expected reds: RT12 on a C++ world (D9, FH2 item 1; the read decides whether it is a defect) and RT11 only "
            "on a rows world still on the package before abefdbfe (D2). RT10 is green on rows: D10 is masked by the ritual channel's cast target. This card replaces a48c and a48i3."],
    timeout=300)


# ================================================================ fh-kanza (W1, W2, KZ1-KZ6)
def kanza_card():
    setup = fh_setup("a new Frostmane Hollow instance; the world proof is taken at Hailar; Kan'za and her two Snowcallers are seen; One stands at "
                     "Kan'za's spawn with GM on",
                     boss=(KANZA_GUID, KANZA, [(63129, 1, KANZA), (63137, 2, SNOWCALLER)]))
    ln = att(63129)
    a = pull(KANZA, 63129) + hold_marks(4, 16)
    c = [prem_att(63129, "Kan'za the Seer")] + \
        yell_checks("KZ1", "I have seen da future", "KZ2", 60711, "Kan'za", what="Kan'za yells it") + [
        TS(ln, 6141, 63129, 0, 3, "KZ3: Blizzard 6141 at 0-1 s (channel, random target; base list 63129 slot 1)"),
        TS(ln, 837, 63129, 5, 13, "KZ4: Frostbolt 837 at 5-10 s, every 6-10 s (skipped while she channels; base list 63129 slot 2)"),
        E("attack start by 63137", after="p", before="y", mn=2,
          quote="KZ5: both Snowcallers join her fight (linking 2596505 / 2596507 -> 2596344, flag 3; they stand 3.2 yd off, inside the 5 yd floor, "
                "so the link and the proximity are one read)"),
        TS(ln, 837, 63137, 0, 6, "KZ6: the Snowcallers' Frostbolt 837 from 0 s, every 6-8 s (base list 63137)")]
    pull_s = Step("Pull", "Kan'za is pulled as a player at her spawn and held 20 s: her yell and sound once, Blizzard and Frostbolt, both Snowcallers join and "
                          "cast (KZ1-KZ6)", a, c)
    a = kill_named(SNOWCALLER, 63137) + kill_named(SNOWCALLER, 63137) + boss_kill(KANZA, 63129, hold=2)
    c = [E("hp- 63129 0/", after="d", within=10, mn=1, premise=True, quote="the gated kill lands (the card's own end, no SHEET clause)")]
    death = Step("Death", "the Snowcallers die to GM hits (FALLBACK), Kan'za to a gated kill (the card's end)", a, c)
    return finish(setup, [pull_s, death])


add("fh-kanza", "Kanza", "Frostmane Hollow: Kan'za the Seer, her yell and sound, Blizzard, Frostbolt and the two Snowcallers (KZ1-KZ6)", kanza_card(), 100, "both",
    header=["Measures W1, W2 and KZ1-KZ6 (SHEET 1.7; KZ7 is a load-time line, no card). Kan'za is pulled as a player at her spawn; her aggro yell is a base "
            "EventAI TALK on both worlds (the as_rows repoints it to the broadcast text: the same string and sound, D8), read once with its sound 60711. "
            "Blizzard and Frostbolt are read from her first attack start; both Snowcallers (3.2 yd off) join and cast Frostbolt. The Snowcallers then die "
            "to GM hits and Kan'za to a gated kill."],
    timeout=220)


# ================================================================ fh-oboka (W1, W2, OB1-OB7)
def oboka_card():
    pre = [lua(LUA_Q, "the card's Lua helpers: the quest log read"),
           drop_item(42300, "no pelt from an earlier card in the bag (the OB7 read counts it)"), w(1)] + SELF + [
        say(".quest remove 42008", "FALLBACK, setup: a fresh 42008 (The Finest Pelt), not one an earlier card left"), w(1),
        say(".quest add 42008", "FALLBACK, setup: 42008 in the log: the pelt drops only for a player on the quest (the giver 61840 stands outside)"),
        w(1.5), clear_target(), w(0.5), mark("qa"), lua("return trtq('The Finest Pelt')"), w(1)]
    setup = fh_setup("a new Frostmane Hollow instance; the world proof is taken; 42008 is in the log, not done, no pelt in the bag; One stands at Oboka's "
                     "spawn with GM on", pre=pre,
                     boss=(OBOKA_GUID, OBOKA, [(63132, 1, OBOKA), (63133, 1, TANSHA)]),
                     checks=[E("qlog done=nil", "lua", after="qa", within=4, mn=1, premise=True,
                               quote="OB7: 42008 \"The Finest Pelt\" is in the log and not done before the kill; otherwise cannot judge")])
    ln = att(63132)
    a = pull(OBOKA, 63132) + hold_marks(4, 24)
    c = [prem_att(63132, "Handler Oboka")] + \
        yell_checks("OB1", "Tan'sha, kill them all!", "OB2", 60709, "Oboka", what="Oboka yells it") + [
        E("attack start by 63133", after="p", before="y", mn=1,
          quote="OB3: Tan'sha joins (linking 2596336 -> 2596338, flag 3; she stands 2.8 yd off, inside the 5 yd floor)"),
        TS(att(63133), 3143, 63133, 19, 7, "OB4: Tan'sha's Glacial Roar 3143 at 20-21 s, every 17-24 s (base list 63133)")]
    pull_s = Step("Pull", "Oboka is pulled as a player at his spawn and held 28 s: his yell and sound once, Tan'sha joins and roars (OB1-OB4)", a, c)
    a = [pick_alive(TANSHA), w(0.5), FACE] + hp_to(TANSHA, 48, "h0", "h", 900) + [w(3), mark("hx"), w(14), mark("he")]
    c = [E("19134 by 63133", after="h0", before="hx", mn=1,
           quote="OB5: Tan'sha shouts Intimidating Shout 19134 under 50 % (base event 6313301, HP 50; the window opens before the push)"),
         E("8005 by 63132", after="h", before="he", mn=1,
           quote="OB6: Oboka heals a friend under 50 % within 40 yd with Healing Wave 8005 (triggered; base list 63132, every 15-16 s): inside h..h+17")]
    half = Step("Half", "Tan'sha is pushed under half health by GM hits: she shouts, and Oboka heals her (OB5, OB6; One is feared for about 8 s)", a, c)
    # Opus review F7: the melee hold walks One into Tan'sha's reach before the kill, so her corpse lies within the click's reach (an
    # OutOfRange click stops the run); the fear (about 8 s from h0) is over by h+17
    a = [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), pick_alive(TANSHA), w(0.5), FACE, MELEE_ON, w(3)] + \
        gm_kill(TANSHA, 63133, "d", 3) + [MELEE_OFF, w(1),
        mark("o"), click(TANSHA_GUID, "the player's right-click on Tan'sha's corpse (the melee hold kept One within her reach)"),
        until(BAG_COUNT + "return trtcount(42300) > 0", every=1, mx=14),
        lua(BAG_COUNT + "return 'bag 42300=' .. trtcount(42300) .. ' end'"), w(1), mark("oe"), lua(AUTO_LOOT % ("0", "off"))] + \
        gm_kill(OBOKA, 63132, hold=1)
    c = [E("bag 42300=1 end", "lua", after="o", before="oe", mn=1,
           quote="OB7: Tan'sha drops The Finest Pelt 42300 for 42008 (creature_loot_template 63133, -100; the lab’s section 6 point 13: loot_id 63133)")]
    loot = Step("Loot", "Tan'sha dies to a gated kill, One loots her corpse as a player (auto-loot): the pelt is in his bag; Oboka then dies to a GM hit (OB7)", a, c)
    return finish(setup, [pull_s, half, loot])


add("fh-oboka", "Oboka", "Frostmane Hollow: Handler Oboka and Tan'sha the Sleek, the yell and sound, Glacial Roar, Intimidating Shout, Healing Wave and the pelt "
    "(OB1-OB7)", oboka_card(), 150, "both",
    header=["Measures W1, W2 and OB1-OB7 (SHEET 1.8). Oboka is pulled as a player at his spawn; Tan'sha (2.8 yd off) joins. Glacial Roar is read at 19-26 s "
            "from Tan'sha's own attack start. The Half step pushes Tan'sha under 50 % (900 a hit): Intimidating Shout, then Oboka's Healing Wave inside "
            "the 17 s after; One is feared for about 8 s. The Loot step: 42008 is in the log (FALLBACK, the giver stands outside), auto-loot is the "
            "client's own switch, Tan'sha dies to a gated kill, One (held in her reach by the melee hold) clicks her corpse and a bag scan reads 42300 (the lab’s section 6 point 13: her "
            "loot_id is 63133 with the pelt at -100). Oboka then dies to a GM hit."],
    timeout=300)


# ================================================================ fh-ubukaz (W1, W2, UB1-UB4)
def ubukaz_card():
    pre = [lua(LUA_Q, "the card's Lua helpers: the quest log read")] + SELF + [
        say(".quest remove 42039", "FALLBACK, setup: a fresh 42039 (Chieftain Ubukaz), not one an earlier card completed"), w(1),
        say(".quest add 42039", "FALLBACK, setup: 42039 in the log (the giver 63168 stands outside)"), w(1.5),
        clear_target(), w(0.5), mark("qa"), lua("return trtq('Chieftain Ubukaz')"), w(1)]
    setup = fh_setup("a new Frostmane Hollow instance; the world proof is taken; 42039 is in the log, not done; One stands at Ubukaz's spawn with GM on",
                     pre=pre, boss=(UBUKAZ_GUID, UBUKAZ, [(63131, 1, UBUKAZ)]),
                     checks=[E("qlog done=nil", "lua", after="qa", within=4, mn=1, premise=True,
                               quote="UB4: 42039 \"Chieftain Ubukaz\" is in the log and not done before the kill; otherwise cannot judge")])
    a = pull(UBUKAZ, 63131) + hold_marks(4, 4)
    c = [prem_att(63131, "Battlemaster Ubukaz")] + \
        yell_checks("UB1", "The Frostmane be da strongest", "UB2", 60710, "Ubukaz", what="Ubukaz yells it")
    pull_s = Step("Pull", "Ubukaz is pulled as a player at his spawn: his long aggro yell and its sound, once each (UB1, UB2)", a, c)
    a = [pick_alive(UBUKAZ), w(0.5), FACE] + hp_to(UBUKAZ, 23, "h0", "h", 1700) + [w(4), mark("he")]
    c = [E("28131 by 63131", after="h0", before="he", mn=1, mx=1,
           quote="UB3: Enrage 28131 under 25 % (base event 6313101), once: inside h0..h+4 (the window opens before the push)")]
    enrage = Step("Enrage", "Ubukaz is pushed under 25 % by a GM hit: he enrages once (UB3)", a, c)
    a = boss_kill(UBUKAZ, 63131, hold=3)[:-1] + [
        until("return trtq('Chieftain Ubukaz') == 'qlog done=1'", every=1, mx=10), mark("qc"), lua("return trtq('Chieftain Ubukaz')"),
        lua(LUA_QDUMP, "the whole quest log, for the reviewer")] + SELF + [
        mark("qs"), say(".quest status 42039", "FALLBACK, a GM read: the quest as the server holds it"), w(2.5), mark("qe"), clear_target(), w(0.5)]
    c = [E("qlog done=1", "lua", after="qc", before="qe", mn=1,
           quote="UB4: his death counts for 42039 \"Chieftain Ubukaz\" (kill 63131 x1) in the quest log"),
         E("Quest ID: 42039 - [COMPLETE]", "chat", after="qs", before="qe", mn=1, quote="UB4: the same, as the server holds it (`.quest status`)")]
    death = Step("Death", "Ubukaz dies to a gated kill: 42039 is done in the log and on the server (UB4)", a, c)
    return finish(setup, [pull_s, enrage, death])


add("fh-ubukaz", "Ubukaz", "Frostmane Hollow: Battlemaster Ubukaz, his yell and sound, Enrage and the quest kill (UB1-UB4)", ubukaz_card(), 110, "both",
    header=["Measures W1, W2 and UB1-UB4 (SHEET 1.9). Ubukaz stands alone (nothing within 30 yd) and is pulled as a player at his spawn: the yell "
            "(base EventAI TALK on both worlds, the as_rows repoints it to a broadcast text with the same string and sound, D8) and its sound 60710 once "
            "each. The Enrage step pushes him under 25 % with one GM hit (1700 of 2147): Enrage 28131 once. The Death step is a gated kill: 42039 "
            "(added by a GM command, FALLBACK: the giver stands outside) is done in the log (waited for up to 10 s, the log dumped) and `[COMPLETE]` by "
            "`.quest status`."],
    timeout=260)


# ================================================================ fh-tablet (W1, W2, TB1, TB2)
def tablet_card():
    pre = [lua(LUA_Q, "the card's Lua helpers: the quest log read"),
           drop_item(42326, "no tablet piece from an earlier card in the bag"), w(1)] + SELF + [
        say(".quest remove 42040", "FALLBACK, setup: 42040 is not in the log (the tablet gives nothing without it)"), w(1.5), clear_target(), w(0.5)]
    extra = [say(".go object %d" % TABLET, "FALLBACK, setup: the Tablet of Kaz'gan 5030898 (Frostmane Hollow has no door)"), w(8)] + \
        kill_around("", ticks=24, radius_note="30 yd (Berserkers stand 11-17 yd off)") + \
        player() + [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot")]
    setup = fh_setup("a new Frostmane Hollow instance; the world proof is taken; no 42040 and no 42326; One stands at the tablet as a player",
                     pre=pre, extra=extra)
    calm = until("return not UnitAffectingCombat('player')", every=2, mx=5, sayc=".aoedamage 50000 30",
                 c="FALLBACK, setup: nothing in combat with One as he kneels (a hit breaks the open, a player in combat loots nothing)")
    # Opus review F1: no click without 42040. The tablet's GO_FLAG_INTERACT_COND (flags 4) leaves it unclickable to the client without the
    # quest (benilla's highlightable_flags): the click answers NoAction and stops the run; `use` opens no loot either. TB2 has no card (SHEET 8.1).
    a = SELF + [say(".quest add 42040", "FALLBACK, setup: 42040 \"A Grave Misunderstanding!\" in the log (Ranix's offer is fh-friends' FR2)"), w(1.5),
                clear_target(), w(0.5), mark("qa"), lua("return trtq('A Grave Misunderstanding!')"), w(1)]
    a += [calm, mark("t1"), click_object(TABLET, "the player's right-click on the tablet (lock 43, Open Kneeling)"),
          until(BAG_COUNT + "return trtcount(42326) > 0", every=1, mx=14),
          lua(BAG_COUNT + "return 'bag 42326=' .. trtcount(42326) .. ' end'"), w(1), mark("t1e"), lua(AUTO_LOOT % ("0", "off"))]
    c = [E("qlog done=nil", "lua", after="qa", within=4, mn=1, premise=True,
           quote="TB1: 42040 is in One's log and not done (the tablet is usable only then); otherwise cannot judge"),
         E("bag 42326=1 end", "lua", after="t1", before="t1e", mn=1,
           quote="TB1: with 42040 in the log the tablet (lock 43, Open Kneeling) gives 42326 to a player (base `gameobject` 5030898, loot 2020339 at -100)")]
    opened = Step("Open", "One has 42040 in the log and clicks the tablet: the piece is in his bag (TB1)", a, c)
    return finish(setup, [opened])


add("fh-tablet", "_dungeon", "Frostmane Hollow: the Tablet of Kaz'gan gives 42326 to a player on 42040 (TB1)", tablet_card(), 50, "both",
    header=["Measures W1, W2 and TB1 (SHEET 1.10; TB2 has no card, 8.1). One stands at the tablet as a player (the Berserkers within 30 yd die to GM hits first, "
            "FALLBACK). The Open step adds 42040 (FALLBACK) and clicks it with auto-loot on: a bag scan reads 42326. Without the quest the "
            "client does not offer the click (GO_FLAG_INTERACT_COND), so TB2 is not played. Base data on both worlds: C++ and rows read the same."],
    trash_why="a Berserker stands 11-17 yd from the tablet (SHEET 1.10); the Setup kills what stands within 30 yd by GM hits before One is a player, "
              "and an `.aoedamage` fallback clears what pulls him anyway before the click",
    timeout=150)


# ================================================================ fh-friends (W1, W2, FR1-FR5)
def friends_card():
    setup = fh_setup("a new Frostmane Hollow instance; the world proof is taken at Hailar")
    a = hop(".go creature %d" % RANIX_GUID, "Ranix Crackbolt's spawn (Frostmane Hollow has no door; the three Undermarket Mercenaries stand 19 yd off)") + \
        SELF + [say(".quest remove 42040", "FALLBACK, setup: 42040 is offered only when it is not in the log nor done (fh-tablet adds it)"),
                w(1.5), clear_target(), w(0.5)] + \
        player() + [pick(RANIX, mx=6), A({"step_back": 3}, "a player's walk 3 yd straight away from him, into gossip reach"), FACE,
                    click(RANIX_GUID), until("return GossipFrame:IsVisible()", every=1, mx=8), mark("g"), w(1),
                    lua(gossip_read("ranix")), w(1), mark("ge"), lua("CloseGossip() return 'closed'"), w(1)]
    c = [E("gossip=Woah now, there is no need", "lua", after="g", before="ge", mn=1,
           quote="FR1: Ranix opens gossip 63190: \"Woah now, there is no need for any hostilities between us...\" (npc_text 6319001)"),
         E("A Grave Misunderstanding", "lua", after="g", before="ge", mn=1,
           quote="FR2: and offers 42040 \"A Grave Misunderstanding!\" in the same frame (base `creature_questrelation`)")]
    ranix = Step("Ranix", "One walks into reach of Ranix Crackbolt and clicks him: his gossip and the quest he offers (FR1, FR2)", a, c)
    a = hop(".go creature %d" % EVENPIKE_GUID, "Evenpike's spawn (-7855.33 -3462.09 143.77)") + [
        lua(LUA_Q, "the card's Lua helpers: the quest log read and the side by race"),
        lua(LUA_QUEST, "the card's Lua helpers: the quest frame (accept, turn in)"),
        drop_item(42299, "no disc from an earlier card in the bag (the quest's source item)"), w(1)] + \
        SELF + [say(".quest remove 42007", "FALLBACK, setup: a fresh 42007"), w(1),
                say(".quest remove 42006", "FALLBACK, setup: a fresh 42006"), w(1),
                say(".quest add 42006", "FALLBACK, setup: 42006 in the log (the giver 5384 stands outside)"), w(1.5), clear_target(), w(0.5),
                mark("qa"), lua("return 'ally=' .. tostring(trtal()) .. ' q42006 ' .. trtq('Searching for Archaeologist Evenpike')"), w(1)] + \
        player() + [pick(EVENPIKE, mx=6), FACE] + zoom_out() + [
            shot("evenpike", {"entry": 63182}, "FR3: Evenpike lies dead-looking (APPEAR_DEAD, stand state 7); the camera is on him without a target"),
            mark("e1"), click(EVENPIKE_GUID, "the player's right-click on Evenpike"), w(1.5),
            until("return trtturn() == 'rewarded'", every=2, mx=10), w(2), mark("e2"),
            lua("return 'q42006 ' .. trtq('Searching for Archaeologist Evenpike')"), w(1),
            lua("CloseGossip() CloseQuest() return 'closed'"), w(1),
            click(EVENPIKE_GUID, "the player's right-click on Evenpike again: 42007 is on offer"), w(1.5),
            until("return trtaccept() == 'accepted'", every=2, mx=10), w(2),
            until(BAG_COUNT + "return trtcount(42299) > 0", every=1, mx=10),
            lua(BAG_COUNT + "return 'bag 42299=' .. trtcount(42299) .. ' end'"), w(1),
            lua("return 'q42007 ' .. trtq('The Shattered Disc')"), w(1), mark("e3"),
            lua("CloseGossip() CloseQuest() return 'closed'"), w(1)] + SELF + [
            mark("qs"), say(".quest status 42006", "FALLBACK, a GM read: the quest as the server holds it"), w(2.5), mark("qe"), clear_target(), w(0.5)]
    c = [E("ally=1", "lua", after="qa", within=4, mn=1, premise=True,
           quote="42006 and 42007 are Alliance quests (races 589): One's race is an Alliance race (UnitRace; UnitFactionGroup is nil under GM); otherwise cannot judge"),
         E("q42006 qlog done=", "lua", after="qa", within=4, mn=1, premise=True,
           quote="FR4: 42006 is in One's log before the click; otherwise cannot judge"),
         EYES("evenpike", "FR3: Evenpike lies dead-looking (the pose) and stays clickable"),
         E("q42006 qlog absent", "lua", after="e2", before="e3", mn=1,
           quote="FR4: Evenpike ends 42006 \"Searching for Archaeologist Evenpike\": it leaves the log when handed in"),
         E("Rewarded: Yes", "chat", after="qs", before="qe", mn=1, quote="FR4: and the server holds it as rewarded (`.quest status 42006`)"),
         E("q42007 qlog done=", "lua", after="e2", before="e3", mn=1, quote="FR5: Evenpike starts 42007 \"The Shattered Disc\": it is in the log after the accept"),
         E("bag 42299=1 end", "lua", after="e1", before="e3", mn=1,
           quote="FR5: and gives the disc 42299 (SrcItemId) in the same frame")]
    even = Step("Evenpike", "One clicks Archaeologist Evenpike, who lies dead-looking: he hands in 42006, offers 42007 and gives the disc (FR3, FR4, FR5)", a, c)
    return finish(setup, [ranix, even])


add("fh-friends", "_dungeon", "Frostmane Hollow: Ranix Crackbolt's gossip and quest, Archaeologist Evenpike's two quests and his disc (FR1-FR5)", friends_card(),
    90, "both",
    header=["Measures W1, W2 and FR1-FR5 (SHEET 1.11; FR6, QS1 and QS2 have no card, 8.1). The Ranix step: One hops to Ranix with GM on, drops 42040 (FALLBACK), goes GM off, "
            "steps 3 yd back into gossip reach by the runner's walk and clicks him: the gossip text (6319001) and the quest titles are read from the open "
            "frame. The Evenpike step: 42006 is added by a GM command (FALLBACK: the giver stands outside; `.quest add` checks no race, so the premise "
            "reads One's race), a shot with the camera on Evenpike (`watch`; a person judges the pose), a click, the hand-in, a second click, the accept "
            "of 42007 and a bag scan for the disc 42299. Base data on both worlds: C++ and rows read the same. Open question (SHEET 7): whether the "
            "client opens the quest frame on a unit with the dead dynamic flag; a refused click is a card question, not a `.quest complete` fallback."],
    trash_why="Ranix stands 19 yd from three hostile Undermarket Mercenaries (faction 16), outside the 5 yd aggro floor of a level 60; Evenpike stands "
              "alone; nothing is cleared and no window reads an entry but the card's own",
    timeout=200)


# ================================================================ fh-reload (W1, W2, L1-L3, X1, X2)
HAILAR_READ = ("if UnitName('target') ~= 'Hailar the Frigid' then return 'hailar=none' end if UnitIsDead('target') then return 'hailar=dead' end "
               "return 'hailar=alive'")


def reload_card():
    setup = fh_setup("a new Frostmane Hollow instance; the world proof is taken at Hailar")
    a = gm_kill(HAILAR, 63130, hold=3) + [
        lua("ClearTarget() TargetByName('Hailar the Frigid', true) return 'asked'"), w(1), mark("e0"), lua(HAILAR_READ), w(1), mark("e1"), clear_target()]
    c = [E("hailar=dead", "lua", after="e0", before="e1", mn=1, premise=True,
           quote="L1: Hailar is dead before the load (his fight is fh-hailar's); otherwise cannot judge")]
    done = Step("Done", "Hailar dies to a GM hit (FALLBACK): the state to carry across a load", a, c)
    a = gm_on() + [say(ENTRANCE, "FALLBACK, setup: back to the entrance landing (the walk through the hollow is not what the card tests)"), w(5)] + \
        player() + [walk_to(-7515.4, -3590.9, "a player's walk onto the exit trigger 5663 (-7515.4 -3590.92, radius 5)"),
                    until("return not IsInInstance()", every=1, mx=20, mk="xo"), w(3), say(".gps", GPS), w(2), mark("oe")]
    c = [E("Map: 0 (", "chat", after="xo", before="oe", mn=1, literal=True,
           quote="X2: the exit trigger 5663 lands outside on map 0 (the `.gps` reply; target -5023.99 -1443.13)")]
    out = Step("Out", "One walks out through the exit trigger: he lands on map 0 (X2)", a, c)
    a = [w(25, "outside for the instance's unload delay (Instance.UnloadDelay 20000 ms on i2 / i3)"),
         walk_to(-5020.4, -1449.4, "a player's walk onto the entrance trigger 5662 (-5020.44 -1449.43, radius 5, 7 yd from the landing)"),
         until("return IsInInstance()", every=1, mx=25, mk="in2"), w(2), say(".gps", GPS), w(2), mark("ie")]
    c = [E("Map: 822 (", "chat", after="in2", before="ie", mn=1, literal=True,
           quote="X1: the entrance trigger 5662 lands inside on map 822 (the `.gps` reply; target -7522.73 -3588.76)"),
         F("41592 by 36519", after="in2", before="ie", quote="L2: after the load the living ritualists cast no ritual (no living Hailar); first half of in..in+20"),
         F("aura+ 63130 41592", after="in2", before="ie", quote="L2: and no ritual aura appears on Hailar; first half of in..in+20")]
    inn = Step("In", "One walks back in through the entrance trigger: he lands inside on map 822 (X1)", a, c)
    a = gm_on() + [say(".go creature %d" % HAILAR_GUID, "FALLBACK, a GM read: Hailar's spawn, where his corpse or his absence is read"), w(5),
                   lua("ClearTarget() TargetByName('Hailar the Frigid', true) return 'asked'"), w(1), mark("rd"), lua(HAILAR_READ), w(1), mark("rde"),
                   clear_target(), mark("dd"), say(".debug instancedata 0", "FALLBACK, a GM read: the store after the load"),
                   wait_for("chat", "Instance data 0 = ", 20, after="dd"), w(5), mark("re")]
    c = [E("hailar=dead", "lua", any_=["hailar=none"], after="rd", before="rde", mn=1,
           quote="L1: after the load Hailar is still dead (a corpse) or not spawned (the core's saved respawn, 86400 s); alive is the defect"),
         E("Instance data 0 = 0", "chat", any_=["Instance data 0 = 1"], after="dd", within=22, mn=1,
           quote="L3: the store after the load: slot 0 is 0 (nothing writes it) or 1 (the AC7 prototype's death write, on all five worlds, D7); "
                 "recorded, not a pass or fail"),
         F("41592 by 36519", after="s4", before="re", quote="L2: after the load the living ritualists cast no ritual; second half of in..in+20"),
         F("aura+ 63130 41592", after="s4", before="re", quote="L2: and no ritual aura appears on Hailar; second half of in..in+20")]
    reads = Step("Reads", "after the load Hailar stays dead, no ritual is cast, and the store is read (L1, L2, L3)", a, c)
    return finish(setup, [done, out, inn, reads])


add("fh-reload", "_dungeon", "Frostmane Hollow: a load across an exit and an entrance, the triggers, Hailar staying dead and the store (L1-L3, X1, X2)",
    reload_card(), 150, "reload",
    header=["Measures W1, W2, L1-L3, X1 and X2 (SHEET 1.12, 1.13). Hailar dies to a GM hit; One leaves through 5663, waits out the unload delay and comes "
            "back through 5662; the `.gps` after each trigger names the map he landed on; Hailar is read dead or absent after the load, no ritual is "
            "cast (forbids split in two windows, one per step), and `.debug instancedata 0` records slot 0 (0, or 1 where the AC7 prototype writes it "
            "at his death: it is on all five worlds). Run on i2 / i3 only (Instance.UnloadDelay 20000 ms; 1800000 on i1, w1, w2)."],
    runs=("i2", "i3"), timeout=420)


# ================================================================ the two cards this set replaces, and main
RETIRED = [("Hailar", "a48c"), ("Hailar", "a48i3")]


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
        print("fh_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("fh_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
