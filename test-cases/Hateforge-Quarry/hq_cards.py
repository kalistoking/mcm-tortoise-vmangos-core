import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Hateforge-Quarry"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Hateforge Quarry"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Hateforge-Quarry/hq_cards.py"

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz -8169.2 -3106.7 200.4 0"  # map 0 (Burning Steppes), areatrigger 5013's landing (SHEET 1.3)
UNBIND = ".instance unbind 808"
ENTRANCE = ".go xyz -8173.9 -3120.6 199.8 808"  # areatrigger 5009's landing, just inside (FALLBACK of the walk in; no door: SHEET 1.2, 1.3)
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


WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-hateforge-quarry loaded: i1, i2, w2) and on a rows world (the module "
             "not loaded, hateforge_quarry_as_rows.sql applied: i3, w1). The world picks the mode; the card neither cleans nor switches it. "
             "The Setup records the world: W2 (`.npc aiinfo` at the card's own unit says the module's class, e.g. boss_hargesh_doomcallerAI, "
             "where the module runs, CreatureEventAI where it does not) and W3 (the same reply's AIName: EventAI on all five worlds for the "
             "eight scripted entries, the lab’s section 6 point 1, so it records the reply and tells no mode). No W1: map 808 has no instance script, "
             "`.debug instancedata` reads 1 on every world.")


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Hateforge-Quarry/hq_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Hateforge-Quarry/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", "The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run "
                                 "is a rows defect (SHEET.md 8.2), a red C++ run is a module defect (the HQ2 list). A premise that fails is "
                                 "`nelze posoudit`, not red."):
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
    L.append('family = "hq"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Hateforge Quarry"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-hateforge-quarry/",')
    L.append("]")
    L.append('dungeon = "Hateforge Quarry"')
    L.append("depends = [")
    for d in ["core:modules/mod-hateforge-quarry/", "rows:HateforgeQuarry", "trt:crates/trt/"]:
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
    L.append("map = 808")
    L.append("instanced = true")
    L.append('module = "mod-hateforge-quarry"')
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


# Round 1 (SHEET 9.5): `StopAttack()` is a nil global in benilla (the lua call failed and stopped nothing); trt's `{ melee = false }` lets
# go and stops One's auto-attack as a player does, so the hold's end is the stop.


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


# ================================================================ Hateforge Quarry: units and the card's Lua
# health_max: the lab’s section 6 point 1 (the same on all five worlds); a kill is `.damage <HP * 2, rounded up to 100> 1 585`, said
# every second until the corpse is seen (the armour and resist of the spell form take part of it); the trash a card clears has no
# table entry and takes 50000
HP = {60736: 29044, 60715: 18539, 60734: 42441, 60735: 36844, 60737: 43899, 60738: 10925, 60718: 6367, 60723: 8705, 60725: 7460}


def dmg_for(entry):
    if entry not in HP:
        return 50000
    return int(math.ceil(HP[entry] * 2.0 / 100.0)) * 100


FIGGLES, BROODY, HATEREAVER, BARGUL = "Engineer Figgles", "'Broody'", "Hatereaver Annihilator", "High Foreman Bargul Blackhammer"
HARGESH, TERROR = "Har'gesh Doomcaller", "Faceless Terror"
CLERIC, TASKMASTER, FIREBLADE = "Hateforge Cleric", "Hateforge Taskmaster", "Twilight Fireblade"
CHEMIST, OVERSEER, SHADOWCALLER = "Hateforge Chemist", "Hateforge Overseer", "Twilight Shadowcaller"
G_FIGGLES, G_HATEREAVER, G_BARGUL, G_HARGESH = 2570282, 2570695, 2570284, 2570675
G_OVERSEER_F = 2570347  # 19 yd from Figgles, a path
G_PATROLS = [(2570480, OVERSEER), (2570432, OVERSEER), (2570492, TASKMASTER)]  # 31-34 yd from Bargul, paths
G_PACK1 = [(2570670, SHADOWCALLER), (2570673, SHADOWCALLER), (2570674, SHADOWCALLER), (2570671, FIREBLADE), (2570672, FIREBLADE)]
G_CLERIC_A, G_TASK_A = 2571654, 2570300
G_CLERIC_B, G_FIRE_B = 2570664, 2570666
P_LEDGE = (-8281.6, -3721.6)  # P: pack 1's floor (vmap 134.8, a client stands at 135.7), 32 yd from Har'gesh: the Call's GM stand (SHEET 1.8, 4)
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
FALL_HOP = "FALLBACK, setup: %s (the dungeon has no door: nothing is passed); .go creature follows the live spot of a pathing unit"
TRASH_WHY = ("the card plays at one spot (a boss's spawn or a pack, reached by a hop); what stands within a few yards of it dies to a GM hit in the "
             "Setup where the card says so, the party is god, and no window reads an entry but the card's own")
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.quest add` takes the server's selection)")

# the card's Lua: the monster-say record (trtheard reads a line that can come just before a window), the quest log read, Two's party unit.
# Round 1 (SHEET 9.5): the record also keeps One's auto-attack state (trtSwing, PLAYER_ENTER/LEAVE_COMBAT; trtswing() starts it by the
# Attack spell, zf_cards.py's WATCH_LUA: `{ melee = true }` holds facing and range but starts no swing in benilla) and counts the Faceless
# Terrors' deaths in the combat log (trtTD: "Faceless Terror dies.", one per death whoever kills; One's kill also writes "You have slain
# Faceless Terror!" under the same event, so that line is not counted), so a GM kill stops on the count,
# not on the target (a dead target is replaced by its attacker at once: round 1's fallback killed Har'gesh)
# Round 2 (SHEET 9.6): the Attack spell 6603 starts no swing (SPELL_EFFECT_ATTACK is EffectUnused, `SpellEffects.cpp:157`; i2-124944 wire
# 1327-1362: `start 6603` every second, no `attack start by player`). trtswing() calls AttackTarget() (benilla since 740c38c87, 2026-10-08:
# CMSG_ATTACKSWING, the server's `Attack(victim, true)` starts melee even when the victim is already set); the Attack spell stays only as
# the fallback of a client without the global
LUA_HQ = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', "
    "'CHAT_MSG_COMBAT_HOSTILE_DEATH' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then if string.find(tostring(arg1), 'Faceless Terror dies', 1, true) then trtTD = (trtTD or 0) + 1 end "
    "else trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end trtLog = '' return 'watch' end "
    "function trtswing() if not trtSwing then if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtq(t) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then "
    "local s = '' for j = 1, GetNumQuestLeaderBoards(i) do local x = GetQuestLogLeaderBoard(j, i) s = s .. tostring(x) .. ' ; ' end "
    "return 'quest ' .. t .. ' ; ' .. s end end return 'quest absent' end "
    "function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
    "return 'helpers'")


def heard(text, mk="hr"):
    """A line that can come just before its window opens is read again from the monster-say record (SHEET 5.1)."""
    """Opus review F5: the read ends in its own end mark `<mk>e`, so its window closes inside the step (a `within` past the step's end is
    clipped, and a clipped expect that finds nothing is `nelze posoudit`, never red)."""
    return [mark(mk), lua("return 'heard=' .. (trtheard('%s') and 1 or 0)" % text.replace("'", "\\'")), w(1), mark(mk + "e")]


def heard_any(texts, mk="hr"):
    cond = " or ".join("trtheard('%s')" % t.replace("'", "\\'") for t in texts)
    return [mark(mk), lua("return 'heard=' .. ((%s) and 1 or 0)" % cond), w(1), mark(mk + "e")]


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


def clear_units(units, back_guid, back_why, why="a group clears it before the boss"):
    """Hop to each (guid, name) and kill the nearest living unit of that name (FALLBACK), then hop back."""
    acts = []
    for guid, name in units:
        acts += hop(guid, "%s's spawn (%d): %s" % (name, guid, why)) + kill_named(name, None, 1)
    return acts + hop(back_guid, back_why)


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


def pull_loops():
    """The walk-in pull first (a silent grace loop, 0.5 s ticks, up to 10 s), then the GM-hit fallback (1 s ticks, up to 4; the
    `until` checks before it says)."""
    return [until(IN_COMBAT, every=0.5, mx=20),
            until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB)]


def engage_here(name, waited, mk="p", ma="a"):
    """The pull as a player (SHEET 5.1) where One stands: the mark `p` comes before `.gm off` (the aggro is at once there), the pick,
    the hold; a silent grace loop waits up to 10 s for the walk-in pull, only then does the fallback say a GM hit (spell form, 1
    point) while the unit is still out of combat. Then the pull is waited for: `attack start by <waited> on <anyone>`, the mark `a`.
    The melee hold ends at once (`melee = false` stops the auto-attack): no swing of One's lands in a window being read."""
    return [mark(mk)] + list(GM_OFF) + [pick_alive(name), w(0.5), FACE, MELEE_ON] + pull_loops() + \
        [wait_for("wire", att(waited), 10, after=mk), mark(ma), MELEE_OFF]


def engage_at_spawn(guid, name, waited, mk="p", ma="a"):
    """One hops onto the spawn with GM on (`.go creature` follows a walker's live spot), steps 4 yd back, then `engage_here`."""
    return gm_on() + hop(guid, "%s's spawn" % name) + back_off(name) + engage_here(name, waited, mk, ma)


def lab_proof(name, tag=""):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (on i3 a world stall ran the chat command before the
    selection reached the server), then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20),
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
              quote="W3: %s carries ai_name EventAI (the lab’s section 6 point 1: all five worlds, only 60738 differs by mode), so the reply is "
                    "recorded and tells no mode; W2 does" % nm)]


def enter_quarry():
    """The way in as a player (SHEET 1.3): a walk into the entrance trigger 5009; the landing hop is the FALLBACK. Then a `.gps` read."""
    acts = [mark("en"),
            walk_to(-8173.0, -3114.6, "the entrance trigger 5009 (r3) at -8173.00 -3114.57, 8.8 yd from the exit's landing"),
            until("return IsInInstance() and true or false", every=1, mx=10),
            until("return IsInInstance() and true or false", every=1, mx=2, sayc=ENTRANCE,
                  c="FALLBACK, setup: the walk-in has not teleported him (5009's landing)"),
            until("return IsInInstance() and true or false", every=1, mx=15), w(4),
            mark("gp0"), say(".gps", "FALLBACK, a GM read: the map the entrance put One on"), wait_for("chat", "Map: ", 20, after="gp0")]
    chk = [E("Map: 808 (", "chat", after="gp0", within=22, mn=1, premise=True,
             quote="X1: the entrance 5009 takes a level 60 player into map 808; otherwise the card cannot judge")]
    return acts, chk


def hq_setup(text, unit, w2cls, seen=(), clear=(), clear_dead=(), pre_out=(), post_unbind=(), hop_mark=None, mid=(), post=(), checks=(),
             control=True):
    """Setup. GM and god on, the Lua helpers, `pre_out`, out, unbound from outside (a new instance), `post_unbind`, the walk in
    through 5009 and its `.gps` read, the hop to the card's unit `unit` = (guid, entry, name), `clear` (hop, kill, hop back; FALLBACK),
    W2/W3 at the unit, the `seen` premises, `mid`, the step back from the unit, `post`. Ends with GM on."""
    guid, entry, name = unit
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1),
            lua(LUA_HQ, "the card's Lua helpers: the monster-say record, the quest log read, Two's party unit by name"),
            lua("return trtwatch()", "the monster-say record is armed before anything can speak")]
    acts += list(pre_out)
    a, chk = new_instance("")
    acts += a
    # Opus review F9: the record starts again in the new instance, so a line the old instance said (Bargul's 300 s shout) cannot pass a
    # heard read of this run
    acts.append(lua("return trtwatch()", "the monster-say record starts again for the new instance"))
    acts += list(post_unbind)
    a, c2 = enter_quarry()
    acts += a
    chk += c2
    chk.append(E("seen 607", after="en", before="su", mn=1, premise=True,
                 quote="X1: a new instance: the wire's first look at a map-808 unit (60712-60738) after the entrance; otherwise cannot judge"))
    acts += hop(guid, "%s's spawn (W2 is read at him)" % name, hop_mark)
    if hop_mark:
        acts.append(stamp("trtHB"))
    if clear:
        acts += [mark("pk")]
        acts += clear_units(clear, guid, "back to %s's spawn" % name)
        acts += [mark("pke")]
        for (e2, n2) in clear_dead:
            chk.append(E("hp- %d 0/" % e2[0], after="pk", before="pke", mn=e2[1], premise=True,
                         quote="the %s of the clear die (a group clears them before the boss): %s" % (n2, "otherwise cannot judge")))
    acts += lab_proof(name)
    chk += w2_checks(w2cls, name)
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


CARDS_NOTE = ("One stops his swing after the pull (the bosses are level 54-57 against his 60) and stands in melee: the windows are read on a living "
              "boss, and each boss ends by a gated GM kill. One alone, god; the spells are read on the wire (`start X by Y`, sent for a "
              "non-triggered cast whether it lands or not), not what they do to One.")


# ================================================================ hq-figgles
def card_figgles():
    setup = hq_setup("a new Hateforge Quarry instance by the entrance; the world proof (W2, W3) at Figgles' spawn; Figgles and 'Broody' are seen; "
                     "the patrolling Overseer beside him dies",
                     (G_FIGGLES, 60736, FIGGLES), ["boss_engineer_figglesAI", "CreatureEventAI"], seen=((60715, BROODY),),
                     clear=[(G_OVERSEER_F, OVERSEER)])
    a = engage_here(FIGGLES, 60736) + timeline(("a5", 5), ("a10", 10), ("a26", 26), ("pe", 28)) + heard("You foolish outsiders", "hr1")
    c = [E(att(60736), after="p", before="pe", mn=1, premise=True, quote="Figgles fights One (the pull); otherwise cannot judge"),
         E("attack start by 60715", after="p", before="a10", mn=1, premise=True,
           quote="FG5: Broody (3.7 yd, random move) joins the fight (base list 180021, no link: the aggro radius); otherwise cannot judge"),
         E("You foolish outsiders!", "chat", after="p", before="a5", mn=1, mx=1,
           quote="FG1: Figgles says his aggro line once (C++ `DoScriptText` -1999955 `fig:30-33`, rows `rows:51` / `rows:84`: the same string)"),
         heard_check("You foolish outsiders", "hr1"),
         T(att(60736), "start 24111 by 60736", 9, 5,
           "FG2: Corrosive Poison 24111 starts in a+9..a+14 (`fig:24-28`, `fig:40-51` / `rows:53`, `rows:86`; 10 s)"),
         E("start 24111 by 60736", after="p", anchor=att(60736), plus=0, within=26, mx=1,
           quote="FG2: and only once in a..a+26 (one try whatever its result; the rows' flags 0 do the same)")]
    steps = [Step("Fight", "Figgles is pulled as a player at his spawn and held 28 s with 'Broody' beside him: his aggro line, Corrosive Poison once", a, c)]
    a = kill_named(BROODY, 60715, 1) + boss_kill(FIGGLES, 60736) + heard("Was going to build an army", "hr2")
    c = [E("Was going to build an army", "chat", after="d", before="de", mn=1, mx=1,
           quote="FG4: Figgles says his death line once (`fig:35-38` / `rows:52`, `rows:85`)"),
         heard_check("Was going to build an army", "hr2")]
    steps.append(Step("Death", "'Broody' and then Figgles die to a gated GM kill (FALLBACK): Figgles' death line", a, c))
    a = [say(".go xyz -8172.9 -3120.0 200.0 808", "FALLBACK, setup: 6 yd short of the exit trigger 5013 (the landing is inside)"), w(3),
         mark("xo"), walk_to(-8172.9, -3114.2, "the exit trigger 5013 (r3) at -8172.85 -3114.18"),
         until("return not IsInInstance()", every=1, mx=15), w(3)] + gps_probe("gpo") + [mark("xe")]
    c = [E("Map: 0 (", "chat", after="gpo", before="xe", mn=1,  # Opus review F4: the `.gps` read's own window (`xo` + 15 s was clipped)
           quote="X2: the exit 5013 takes One out to Burning Steppes, map 0 (`Map: 0 (` is the reply's first line)")]
    steps.append(Step("Out", "One walks into the exit trigger: Burning Steppes", a, c))
    add("hq-figgles", "Figgles", "Hateforge Quarry: Engineer Figgles and 'Broody'", finish(setup, steps), 110, "both",
        hdr("Measures W2, W3, FG1, FG2, FG4, FG5, X1, X2. " + CARDS_NOTE),
        timeout=240, trash_why=TRASH_WHY)


# ================================================================ hq-hatereaver
def card_hatereaver():
    setup = hq_setup("a new Hateforge Quarry instance by the entrance; the world proof (W2, W3) at the Hatereaver's spawn (the Miners 30 yd off stay)",
                     (G_HATEREAVER, 60734, HATEREAVER), ["boss_hatereaver_annhilatorAI", "CreatureEventAI"])
    a = engage_here(HATEREAVER, 60734) + timeline(("a5", 5), ("pe", 51)) + heard("Unidentified intruders", "hr1")
    c = [E(att(60734), after="p", before="pe", mn=1, premise=True, quote="the Hatereaver fights One (the pull); otherwise cannot judge"),
         E("Unidentified intruders", "chat", after="p", before="a5", mn=1, mx=1,
           quote="HA1: the Hatereaver says his aggro line once (`hat:35-38` / `rows:54`, `rows:87`)"),
         heard_check("Unidentified intruders", "hr1"),
         T(att(60734), "start 28438 by 60734", 29, 5, "HA2: Knockback 28438 starts in a+29..a+34, once (`hat:28-33`, `hat:45-58` / `rows:56`, `rows:89`; 30 s)", mx=1),
         T(att(60734), "start 19983 by 60734", 39, 5, "HA3: Cleave 19983 starts in a+39..a+44, once (`hat:60-73` / `rows:57`, `rows:90`; 40 s)", mx=1),
         T(att(60734), "start 11876 by 60734", 44, 5, "HA4: War Stomp 11876 starts in a+44..a+49, once (`hat:75-88` / `rows:58`, `rows:91`; 45 s)", mx=1)]
    steps = [Step("Fight", "the Hatereaver is pulled as a player at his spawn and held 51 s (the Knockback throws One off, the boss walks back to him): "
                  "his aggro line, Knockback, Cleave, War Stomp", a, c)]
    a = boss_kill(HATEREAVER, 60734) + heard("Activate emergency power", "hr2")
    c = [E("Activate emergency power", "chat", after="d", before="de", mn=1, mx=1,
           quote="HA5: the Hatereaver says his death line once (`hat:40-43` / `rows:55`, `rows:88`)"),
         heard_check("Activate emergency power", "hr2")]
    steps.append(Step("Death", "the Hatereaver dies to a gated GM kill (FALLBACK): his death line", a, c))
    add("hq-hatereaver", "Hatereaver", "Hateforge Quarry: Hatereaver Annihilator", finish(setup, steps), 100, "both",
        hdr("Measures W2, W3, HA1-HA5, X1. " + CARDS_NOTE), timeout=220, trash_why=TRASH_WHY)


# ================================================================ hq-bargul
SHOUTS = ["We must maintain our production", "Shadowforge shall reward us all", "see enough of you busy"]


def card_bargul():
    # BG1 is read in the Setup (the 72 s shout wait): the Setup is therefore not a control step of this card
    post = [hold_until("trtHB", 72), mark("hb72"), hold_until("trtHB", 74)] + heard_any(SHOUTS, "hrs")
    checks = [E(SHOUTS[0], "chat", any_=SHOUTS[1:], after="in", before="hb72", mn=1, mx=1,
                quote="BG1: out of combat Bargul shouts one of his three work lines once to the zone, 60 s after his AI starts (`bar:40`, "
                      "`bar:98-127` / `rows:64`, `rows:97`); the window starts at the instance, a shout between the entrance and the hop reaches "
                      "One anywhere on the map"),
              E("heard=1", "lua", after="hrs", before="hrse", mn=1,
                quote="BG1: and the shout is in the monster-say record too (armed at the Setup's start)")]
    setup = hq_setup("a new Hateforge Quarry instance by the entrance; the world proof (W2, W3) at Bargul's spawn; the three patrols near him die; "
                     "One waits 74 s with GM on, no pull: Bargul's work shout",
                     (G_BARGUL, 60735, BARGUL), ["boss_bargul_blackhammerAI", "CreatureEventAI"], clear=G_PATROLS, hop_mark="hb",
                     post=post, checks=checks, control=False)
    a = engage_here(BARGUL, 60735) + timeline(("a5", 5), ("pe", 46)) + heard("You think you contend with the High Foreman", "hr1")
    c = [E(att(60735), after="p", before="pe", mn=1, premise=True, quote="Bargul fights One (the pull); otherwise cannot judge"),
         E("You think you contend with the High Foreman?", "chat", after="p", before="a5", mn=1, mx=1,
           quote="BG2: Bargul says his aggro line once (`bar:43-46` / `rows:59`, `rows:92`)"),
         heard_check("You think you contend with the High Foreman", "hr1"),
         T(att(60735), "start 5703 by 60735", 24, 5, "BG3: Stunning Strike 5703 starts in a+24..a+29, once (`bar:53-66` / `rows:61`, `rows:94`; 25 s)", mx=1),
         T(att(60735), "start 27580 by 60735", 34, 5, "BG4: Mortal Strike 27580 starts in a+34..a+39, once (`bar:68-81` / `rows:62`, `rows:95`; 35 s)", mx=1),
         T(att(60735), "start 27579 by 60735", 39, 5, "BG5: Demoralizing Shout 27579 starts in a+39..a+44, once (`bar:83-96` / `rows:63`, `rows:96`; 40 s)", mx=1)]
    steps = [Step("Fight", "Bargul is pulled as a player at his spawn and held 46 s: his aggro line, Stunning Strike, Mortal Strike, Demoralizing Shout", a, c)]
    a = boss_kill(BARGUL, 60735) + heard("Curse you.. Damn you", "hr2")
    c = [E("Curse you.. Damn you", "chat", after="d", before="de", mn=1, mx=1,
           quote="BG6: Bargul says his death line once (`bar:48-51` / `rows:60`, `rows:93`)"),
         heard_check("Curse you.. Damn you", "hr2")]
    steps.append(Step("Death", "Bargul dies to a gated GM kill (FALLBACK): his death line", a, c))
    add("hq-bargul", "Bargul", "Hateforge Quarry: High Foreman Bargul Blackhammer", finish(setup, steps), 170, "both",
        hdr("Measures W2, W3, BG1-BG6, X1. " + CARDS_NOTE,
            " BG7 (the shouts stop in combat) is not read: the 300 s repeat outlasts every fight window."),
        timeout=320, trash_why=TRASH_WHY)


# ================================================================ hq-hargesh
def near_read(label):
    n = esc(HARGESH)
    return lua("if UnitName('target') ~= '%s' then return '%s target=none' end return '%s near=' .. "
               "(CheckInteractDistance('target', 3) and 'yes' or 'no')" % (n, label, label),
               "CheckInteractDistance 3 = 10 yd")


def kill_terror(mk, nth):
    """Round 1 (SHEET 9.5): the `nth` Terror dies to one guarded GM hit (spell form). The old shape (a melee hold that never swung, then
    `until UnitIsDead('target')` saying the hit) killed both Terrors and then Har'gesh: a dead target is replaced by its attacker at once, so
    the loop never saw the corpse and hit the next unit (i2-20261102-120036 wire 1375-1391, i3-20261102-120033 wire 1608-1622). Now the
    loop ends on the combat log's death count (trtTD >= nth), says only while the target is a living Faceless Terror, and a second hit
    only 4 s after the first while the count is still short (a stalled reply). The mark `mk` is set right before the hit, so a spell of his
    that comes back on the death is inside the window that starts at `mk`. No melee hold: no swing of One's runs on into Har'gesh."""
    n = esc(TERROR)
    code = ("if (trtTD or 0) >= %d then return true end "
            "if trtTK and GetTime() - trtTK < 4 then return false end "
            "if UnitName('target') ~= '%s' or UnitIsDead('target') then TargetByName('%s', true) "
            "if UnitIsDead('target') then TargetNearestEnemy() end return false end "
            "trtTK = GetTime() SendChatMessage('%s', 'SAY') return false" % (nth, n, n, GM_HIT % dmg_for(60738)))
    return [pick_alive(TERROR, every=1, mx=12), w(0.5), FACE, lua("trtTK = nil return 'kill %d dead=' .. (trtTD or 0)" % nth), mark(mk),
            until(code, every=1, mx=20,
                  c="FALLBACK: the Terror's kill is a GM hit (spell form), said only while the target is a living Terror and the deaths are "
                    "short of %d" % nth),
            lua("return 'kill %d done dead=' .. (trtTD or 0)" % nth)]


def three_casts():
    return ("start 12739 by 60737", ["start 11668 by 60737", "start 27646 by 60737"])


def card_hargesh():
    # Opus review F3: `.quest add` answers "added" even when the quest is already in the log, and a run before this one left it at 1/1: the
    # quest is removed first (a fresh 0/1, a premise), so only this run's kill can make Q1 green
    q = [SELF_PICK, w(1), say(".quest remove 40489", "FALLBACK, setup: a quest of an earlier run leaves the log (Q1 starts at 0/1)"), w(1),
         say(".quest add 40489", "FALLBACK, setup: quest 40489 Assaulting Hateforge (the giver is asked in SHEET section 6 point 13)"),
         w(1), clear_target(), mark("q0"), lua("return trtq('Assaulting Hateforge')"), w(1), mark("q0e")]
    setup = hq_setup("a new Hateforge Quarry instance by the entrance; quest 40489 taken; pack 1 dies; the world proof (W2, W3) at Har'gesh's spawn",
                     (G_HARGESH, 60737, HARGESH), ["boss_hargesh_doomcallerAI", "CreatureEventAI"], clear=G_PACK1,
                     clear_dead=[((60726, 3), "three Shadowcallers"), ((60725, 2), "two Fireblades")], post_unbind=q,
                     checks=[E("quest Assaulting Hateforge", "lua", after="q0", before="q0e", mn=1, premise=True,
                               quote="Q1: the quest is in the log (the `.quest add`); otherwise cannot judge"),
                             E("Har'gesh Doomcaller slain: 0/1", "lua", after="q0", before="q0e", mn=1, premise=True,
                               quote="Q1: the objective starts at 0/1 (a fresh quest, not an earlier run's 1/1); otherwise cannot judge")])
    # Fight
    a = engage_here(HARGESH, 60737) + timeline(("a5", 5), ("pe", 69)) + heard("you have been the ones that raised the alarms", "hr1")
    c = [E(att(60737), after="p", before="pe", mn=1, premise=True, quote="Har'gesh fights One (the pull); otherwise cannot judge"),
         E("you have been the ones that raised the alarms", "chat", after="p", before="a5", mn=1, mx=1,
           quote="HG1: Har'gesh says his aggro line once (`har:74-77` / `rows:65`, `rows:98`)"),
         heard_check("you have been the ones that raised the alarms", "hr1"),
         T(att(60737), "start 12739 by 60737", 9, 5, "HG2: Shadow Bolt 12739 starts in a+9..a+14 (`har:125-138` / `rows:69`, `rows:102`; 10 s)"),
         T(att(60737), "start 11668 by 60737", 29, 7, "HG3: Immolate 11668 starts in a+29..a+36 (`har:95-108` / `rows:67`, `rows:100`; 30 s)"),
         T(att(60737), "start 27646 by 60737", 59, 8, "HG4: Shadow Bolt Volley 27646 starts in a+59..a+67, once (`har:110-123` / `rows:68`, `rows:101`; 60 s, then 90 s)", mx=1)]
    steps = [Step("Fight", "Har'gesh is pulled as a player at his spawn and held 69 s: his aggro line, Shadow Bolt, Immolate, Shadow Bolt Volley", a, c)]
    # Void
    first, rest = three_casts()
    a = hp_to(HARGESH, 60737, 55, "v0", "v") + timeline(("v3", 3), ("v4", 4), ("v5", 5), ("v6", 6))
    # Round 1 (SHEET 9.5): HG6 had no swing (`melee = true` starts none in benilla). Round 2 (SHEET 9.6): the ZF shape (Attack spell, then
    # a plain `.damage 1`) did not start it here either. The spell-form push to 55 % already set One's victim without melee
    # (`Unit::DealDamage` calls `Attack(victim, false)` only while there is no victim), so the plain hit's own `Attack` never ran and no
    # `attack start by player` came (i2-124944 wire 1329 the hit, 1437 `attack stop by player` at the kill; i3-124938 wire 1471, 1578;
    # lua `vs swing=nil` on both). ZF/GN swung only because their plain hit was the first. trtswing() now asks AttackTarget() (the
    # player's swing, CMSG_ATTACKSWING: `Attack(victim, true)` turns the held victim into melee, `Unit.cpp:5122-5131`); no GM hit
    a += [mark("vs"), pick_alive(HARGESH), FACE, MELEE_ON,
          until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end trtswing() return true" % (esc(HARGESH), esc(HARGESH)),
                every=0.5, mx=4),
          w(1), mark("v8"),
          until("trtswing() return trtSwing == true", every=1, mx=6), lua("return 'vs swing=' .. tostring(trtSwing)"), w(5)]
    # Round 3 (SHEET 9.7): the push to 45 % came after the hold's stop and the 10 yd walk back. The stop cleared One's victim, so the plain
    # `.damage` (DIRECT_DAMAGE) ran `Attack(victim, true)` (`Unit.cpp:917-923`) and started One's melee from 14 yd: `swing refused: range`
    # in the same ms (i2-133807 wire 1355-1357 13:42:54.980; i3-133803 wire 1508-1510 13:42:13.973), and the client's swing then followed
    # the Terror pick (wire 1368 `attack start by player on 60738`). The push now lands inside the hold: One is in reach and already has
    # his victim (no new `Attack`), and the hold's stop comes after it, before the walk back.
    a += hp_to(HARGESH, 60737, 45, "v20", "v2", plain=True) + [w(1)] + gps_probe("gpv") + [w(2), mark("v24"), MELEE_OFF, w(1), mark("vs6")]
    a += [mark("vr"), pick_alive(HARGESH), A({"step_back": 10}, "a player walks 10 yd back from the rooted boss"), w(5), near_read("void"), w(1), mark("vr9"),
          w(1), mark("ve")]
    c = [E("The Void hungers for more souls", "chat", after="v0", before="v4", mn=1, mx=1,
           quote="HG5: under 60 % (a GM hit takes him to 55 %, D1) Har'gesh says the void line once (`har:261-264` / `rows:70`, `rows:109`)"),
         F("The Void hungers for more souls", "chat", after="v20", before="v24",
           quote="HG5: a second push to 45 % (plain form: the spell form is absorbed by Immune All) does not say it again (the once rule; the "
                 "`.gps` reply is the window's chat line)"),
         E("Har'gesh Doomcaller is immune", "combat", after="vs", before="vs6", mn=1,
           quote="HG6: One's swing at the void is answered immune (Immune All 29230, triggered on himself: `har:142-143` / `rows:104`)"),
         E("spell 12380 by 60737", after="v0", before="v5", mn=1,
           quote="HG7: Shadow Channeling 12380 on himself (triggered: `spell`, not `start`; `har:149-150` / `rows:106`)"),
         E("void near=no", "lua", after="vr", before="vr9", mn=1,
           quote="HG8: One 14 yd back finds him where he stood: rooted in the void (`har:147-148` SetRooted / `rows:105` Passive Root 17507, D10)"),
         E("seen 60738 hp", after="v0", before="v6", mn=2, mx=2,
           quote="HG9: exactly two Faceless Terrors are summoned (`har:158-170` / `rows:107-108`)"),
         E("target 60738 -> player", any_=["attack start by 60738 on player", "melee by 60738 on player"], after="v0", before="v8", mn=2, per_caster=True,
           quote="HG10: and both go for One, each under its own guid (a summon's AttackStart sends a `target` line at the spawn, no `attack start`: round 1; "
                 "D7: the C++ takes the first non-GM player of the map, HQ2 item 4 and the rows a unit of his list; with One alone the same)"),
         F(first, after="v0", anchor="seen 60738 hp", plus=1, before="ve", any_=rest,
           quote="HG11: no spell in the void (`har:254-259`, the casts only while `!m_bPhaseTwo || m_bAddsAreDead` / `rows:67-69`, inverse phase mask 6); "
                 "the `.gps` reply is the window's chat line")]
    steps.append(Step("Void", "Har'gesh is taken to 55 % by one GM hit: the void line, two Terrors, immune and rooted, no spell; a second hit to 45 % "
                      "says nothing", a, c))
    # Terrors
    a = [lua("trtTD = 0 return 'terror deaths 0'", "the combat log's Terror death count starts here")]
    a += kill_terror("t1", 1) + [stamp("trtT1"), w(1.5)] + gps_probe("gp1") + [hold_until("trtT1", 8), mark("t18"), hold_until("trtT1", 9)]
    a += kill_terror("t2", 2) + [stamp("trtT2"), hold_until("trtT2", 14), mark("t214"), hold_until("trtT2", 15)]
    a += [pick_alive(HARGESH), mark("tr"), A({"step_back": 10}, "a player walks 10 yd back from the boss"), w(5), near_read("end"), w(1), mark("tre")]
    c = [F(first, after="t1", before="t18", any_=rest,
           quote="HG12: one Terror dead, the void holds: no spell of his (`har:180-219` ends only when every summoned guid is dead / `rows:71`, "
                 "condition 808001); the `.gps` reply is the window's chat line"),
         E(first, after="t2", before="t214", any_=rest, mn=1,
           quote="HG13: both Terrors dead, the void ends and a spell of his comes back in 14 s (`har:190-200` / `rows:110-113`; D8: the rows' timers wait in the void; "
                 "round 1 saw it 0.6 s / 1.8 s after the death, so `t2` is set right before the kill)"),
         E("hp- 60738 0/", after="t1", before="t214", mn=2, mx=2, premise=True,
           quote="the two Terrors die in this step, one hit each (the guarded kill); otherwise cannot judge"),
         F("hp- 60737 0/", after="t1", before="tre", premise=True,
           quote="Har'gesh lives through the Terrors' kills (round 1's fallback killed him); otherwise cannot judge"),
         E("end near=yes", "lua", after="tr", before="tre", mn=1,  # Opus review F2: `within = 10` ran past the step's end
           quote="HG13: and he is no longer rooted: One 14+ yd back finds him in reach (root off)")]
    steps.append(Step("Terrors", "the two Terrors die to a guarded GM hit each (FALLBACK): the void holds after the first, ends after the second", a, c))
    # Death
    qread = "local s = trtq('Assaulting Hateforge') return string.find(s, 'Har\\'gesh Doomcaller slain: 1/1', 1, true) ~= nil"
    a = [pick_alive(HARGESH)] + boss_kill(HARGESH, 60737) + heard("Stronger than I have anticipated", "hr2") + [
        until(qread, every=1, mx=10), lua("return trtq('Assaulting Hateforge')", "the quest log's objectives, read once more so the log records them"),
        w(1), mark("qe"),
        SELF_PICK, w(1), say(".quest remove 40489", "FALLBACK, restore: One leaves as he came, without the quest (Opus review F3)"), w(1),
        clear_target()]
    c = [E("Stronger than I have anticipated", "chat", after="d", before="de", mn=1, mx=1,
           quote="HG15: Har'gesh says his death line once (`har:79-83` / `rows:66`, `rows:99`)"),
         heard_check("Stronger than I have anticipated", "hr2"),
         E("Har'gesh Doomcaller slain: 1/1", "lua", after="d", before="qe", mn=1,
           quote="Q1: the kill counts for quest 40489 Assaulting Hateforge (base `quest_template`; a GM-damage kill credits the player if the killer is him)")]
    steps.append(Step("Death", "Har'gesh dies to a gated GM kill (FALLBACK): his death line, and the quest objective reads 1/1", a, c))
    add("hq-hargesh", "Hargesh", "Hateforge Quarry: Har'gesh Doomcaller and the Faceless Terrors", finish(setup, steps), 260, "both",
        hdr("Measures W2, W3, HG1-HG13, HG15, Q1, X1. " + CARDS_NOTE + " HG6 is the only place One swings on purpose.",
            " Expected reds: none (D8: on the rows world a cast that came due in the void can fire at once at the second Terror's death; HG13 reads any of the three in 14 s)."),
        timeout=420, trash_why=TRASH_WHY)


# ================================================================ hq-hargesh-wipe
# Round 2 (SHEET 9.6): the Ledge step (HG21) is gone. No reachable spot puts Har'gesh's own z under 135 at pack 1: the round 2 walk to the
# lowest floor point ended his chase at z 135.1 (i2-125709 wire 1357, `ledge combat=yes` 13:00:22 on the C++ world), and no unit's move or
# `.gps` in any HQ run (rounds 1 and 2) is under 135 within 79 yd of his spawn; only pack B's own floor (79-85 yd) has 134.5. HG21 is a
# lab probe (SHEET 9.6), not a card step: a premise that never holds would keep the card from green on both worlds.


def card_wipe():
    setup = hq_setup("a new Hateforge Quarry instance by the entrance; pack 1 dies; the world proof (W2, W3) at Har'gesh's spawn",
                     (G_HARGESH, 60737, HARGESH), ["boss_hargesh_doomcallerAI", "CreatureEventAI"], clear=G_PACK1,
                     clear_dead=[((60726, 3), "three Shadowcallers"), ((60725, 2), "two Fireblades")])
    steps = []
    # Void
    a = engage_at_spawn(G_HARGESH, HARGESH, 60737, "p2", "a2") + hp_to(HARGESH, 60737, 55, "v0", "v") + timeline(("v4", 4), ("v6", 6))
    c = [E(att(60737), after="p2", before="v0", mn=1, premise=True, quote="Har'gesh fights One (the pull); otherwise cannot judge"),
         E("The Void hungers for more souls", "chat", after="v0", before="v4", mn=1, premise=True,
           quote="HG5: under 60 % he says the void line (his void is entered); otherwise cannot judge HG17"),
         E("seen 60738 hp", after="v0", before="v6", mn=2, premise=True,
           quote="HG9: two Faceless Terrors are summoned; otherwise cannot judge HG17")]
    steps.append(Step("Void", "Har'gesh is pulled at his spawn and taken to 55 %: the void with its Terrors (the premise of the wipe)", a, c))
    # Wipe
    a = [mark("w"), stamp("trtW"), say(".gm on", "FALLBACK for a wipe: One's threat refs go offline, Har'gesh's list is empty (Player.cpp:3462)"), w(8)]
    a += gps_probe("gpw") + [hold_until("trtW", 14), mark("w14"), hold_until("trtW", 16)]
    c = [E("hp+ 60737 ", after="w", before="w14", mn=1,
           quote="HG17: nobody left on his list, he evades: his health rises again (`har:85-93` / `rows:72`, `rows:114-119`)"),
         E("gone 60738", after="w", before="w14", mn=2, mx=2,
           quote="HG17: and the reset despawns both Terrors"),
         F("hp- 60738 0/", after="w", before="w14",
           quote="HG17: and nobody kills a Terror (the reset does it; the `.gps` reply is the window's chat line)")]
    steps.append(Step("Wipe", "One goes GM in the void (FALLBACK for a wipe): Har'gesh evades, is back at full health, the Terrors are gone", a, c))
    # Again
    a = [pick_alive(HARGESH), A({"step_back": 10}, "One (GM) walks to 14 yd of him: 4 yd from the spawn plus 10"), w(1), mark("r"),
         say(".gm off"), w(1), say(".gm visible on"), w(1),
         wait_for("wire", att(60737), 10, after="r"),
         until("return CheckInteractDistance('target', 3) and true or false", every=0.5, mx=24)]
    a += hp_to(HARGESH, 60737, 55, "v30", "v3") + timeline(("v34", 4), ("v36", 6), ("v37", 7))
    c = [E(att(60737), after="r", within=12, mn=1, premise=True,
           quote="HG17/HG18: he takes One and walks to him (his own evade unrooted him on both worlds); otherwise cannot judge"),
         E("The Void hungers for more souls", "chat", after="v30", before="v34", mn=1, mx=1,
           quote="HG18: the reset re-armed the void: under 60 % he says the line once more (`har:57-72`, `m_bPhaseTwo` false / the once rule re-armed)"),
         E("seen 60738 hp", after="v30", before="v36", mn=2,
           quote="HG18: and two new Faceless Terrors are summoned")]
    steps.append(Step("Again", "One walks to 14 yd of him and comes off GM: he takes One, and a push to 55 % opens the void again", a, c))
    add("hq-hargesh-wipe", "Hargesh", "Hateforge Quarry: Har'gesh, the wipe", finish(setup, steps), 120, "both",
        hdr("Measures W2, W3, HG17, HG18, X1. " + CARDS_NOTE,
            " HG21 (the ledge evade) is not measured: no reachable spot puts him under z 135 at pack 1 (SHEET 9.6, D4)."),
        timeout=360, trash_why=TRASH_WHY)


# ================================================================ hq-hargesh-call
def card_call():
    pre_out = [lua("UninviteByName('Two') return 'two kicked'",
                   "FALLBACK, setup: Two leaves the group first (the group's instance bind outlives `.instance unbind`)"), w(2),
               say(".bot remove Two", "FALLBACK, setup: the bot logs out"), w(6)]
    setup = hq_setup("Two leaves the group and logs out, a new Hateforge Quarry instance by the entrance; the world proof (W2, W3) at Har'gesh's spawn",
                     (G_HARGESH, 60737, HARGESH), ["boss_hargesh_doomcallerAI", "CreatureEventAI"], pre_out=pre_out)
    # Party. Opus review F1 (dr-zuluhed R8, i2-20261102-113032): `.bot add` makes the bot follow One once it is in the world, so an online
    # Two came to One's stand beside the boss and pulled him before the mark `p`. Two waits offline in Stormwind until the pull: the add is the
    # first action after `p`, and the invite, revive, role and the near read come in the fight (the DR R8 shape).
    a = [mark("ps"), say(".tele name Two Stormwind", "FALLBACK, setup: Two waits offline in Stormwind until the pull, out of any fight"), w(2), mark("pse")]
    c = [E("(offline) to Stormwind", "chat", after="ps", before="pse", mn=1, premise=True,
           quote="Two is offline in Stormwind before the pull (R8: an online bot follows One to Har'gesh and pulls him early); otherwise cannot judge")]
    steps = [Step("Party", "the bot Two waits offline in Stormwind while One stands at Har'gesh", a, c, control=True)]
    # Void
    near = "local u = trttwo() if not u then return 'party=absent' end return 'party=' .. UnitName(u) .. ' %s=' .. (CheckInteractDistance(u, 4) and 'yes' or 'no')"
    a = [mark("pk")] + clear_units(G_PACK1, G_HARGESH, "back to Har'gesh's spawn") + [mark("pke")] + back_off(HARGESH)
    eh = engage_here(HARGESH, 60737)
    a += [eh[0], say(".bot add Two", "FALLBACK, setup: the bot logs in and follows One to Har'gesh (R8: after `p`, so his arrival may be the pull)"),
          w(1)] + eh[1:]
    a += [say(".bot invite Two", "FALLBACK, setup: the group again, a new bind"), w(3), mark("pt"),
          lua("return 'grp ' .. GetNumPartyMembers() .. ' ' .. tostring(UnitName('party1')) .. ',' .. tostring(UnitName('party2'))"),
          say(".revive Two", "FALLBACK, setup"), w(1),
          say(".bot role Two dps", "FALLBACK, setup: the bot fights as damage"), w(1),
          until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15,
                c="the wait for Two beside One (the bot follows One once in the world)"),
          mark("nr"), lua(near % "near"),
          # Round 1 (SHEET 9.5): `.bot remove` / `.bot add` dropped the Parta step's god; Two died to the Terrors 6 s into the void (i2 wire
          # 2878), his list emptied (One GM, offline) and Har'gesh evaded before the Call. Two is selected and made god again, as Parta does.
          # Round 2 (SHEET 9.6): the pick came 9 s before Two reached the Quarry (i2-130242 trt.log 12:07:26.367Z by-name NO MATCH over 96
          # candidates, wire 2817 `seen player-31` 13:07:35.284; i3-130241 wire 2900 13:07:02.262), so `.god on` met no selected player and
          # went to One (`HandleGodCommand` falls back to the speaker) and Two died again (`void two dead=yes` on both). The pick now comes
          # after the wait for Two beside One, is retried until the target is Two (the name stays a plain 'Two': the slot renamer makes it
          # Twom/Twok), and the read that proves it comes before `.god on`.
          until("if UnitName('target') ~= 'Two' then TargetByName('Two', true) return false end return true", every=1, mx=10,
                c="Two is picked for the god command (TargetByName finds only a unit in sight)"),
          w(1), mark("gd"),
          lua("return 'god pick=' .. tostring(UnitName('target'))"),
          say(".god on", "FALLBACK, setup: Two cannot die (the re-add dropped the Parta step's god)"), w(1), mark("gde"),
          pick_alive(HARGESH),
          say(".bot attack Two", "the player's own bot command: Two attacks One's target, so both are on his list"),
          until("local u = trttwo() return u ~= nil and UnitAffectingCombat(u) and true or false", every=0.5, mx=20,
                c="the wait for Two in the fight"),
          mark("nf"), lua(near % "fight")]
    a += hp_to(HARGESH, 60737, 63, "v630", "v63")
    a += [say(".gm on", "FALLBACK (not a player's move): One goes GM so the void's summon cannot pick him; his ref on Har'gesh stays, offline"), w(2)]
    a += hp_to(HARGESH, 60737, 55, "v0", "v") + timeline(("v4", 4), ("v6", 6))
    a += [lua("local n = '%s' if UnitName('target') ~= n then return 'void target=none' end "
              "local p = UnitHealth('target') * 100 / UnitHealthMax('target') return 'void hp=' .. math.floor(p) .. ' below60=' .. (p < 60 and 'yes' or 'no')" % esc(HARGESH)),
          lua("local u = trttwo() return 'void two dead=' .. ((u == nil and 'absent') or (UnitIsDeadOrGhost(u) and 'yes') or 'no')"),
          w(1), mark("ve")]
    c = [E("hp- 60726 0/", after="pk", before="pke", mn=3, premise=True, quote="pack 1's three Shadowcallers are dead (a group clears them first); otherwise cannot judge"),
         E("hp- 60725 0/", after="pk", before="pke", mn=2, premise=True, quote="and its two Fireblades; otherwise cannot judge"),
         E("grp 1 Two,nil", "lua", after="pt", within=4, mn=1, premise=True,
           quote="Two is in the group once, after the unbind; otherwise cannot judge"),
         E("god pick=Two", "lua", after="gd", before="gde", mn=1, premise=True,
           quote="Two was selected for `.god on` (round 1: the re-added bot was mortal and died in the void); otherwise cannot judge"),
         E("void two dead=no", "lua", after="v0", before="ve", mn=1, premise=True,
           quote="Two is alive at the void's end (a dead Two leaves Har'gesh's list empty and he evades before the Call: round 1); otherwise cannot judge"),
         E("party=Two near=yes", "lua", after="nr", within=4, mn=1, premise=True, quote="Two stands near One (CheckInteractDistance 4 = 30 yd) in the fight; otherwise cannot judge"),
         E("party=Two fight=yes", "lua", after="nf", within=4, mn=1, premise=True,
           quote="Two is in the fight beside One after `.bot attack` (he must be on Har'gesh's list for the Terrors to take him); otherwise cannot judge"),
         E(att(60737), after="p", before="v630", mn=1, premise=True, quote="Har'gesh fights One (the pull); otherwise cannot judge"),
         E("seen 60738 hp", after="v0", before="v6", mn=2, mx=2, premise=True, quote="HG9: two Faceless Terrors are summoned; otherwise cannot judge"),
         E("below60=yes", "lua", after="v0", before="ve", mn=1, premise=True, quote="Har'gesh is under 60 % (the void began); otherwise cannot judge"),
         F("hp+ 60737 ", after="v0", before="ve", premise=True, quote="Har'gesh does not reset on his own before the Call (his health must not rise); otherwise cannot judge")]
    steps.append(Step("Void", "pack 1 dies, One pulls Har'gesh, Two logs in, comes to him and attacks; One goes GM just above 60 %, a GM hit takes Har'gesh to 55 %: "
                      "two Terrors that go for Two", a, c))
    # Call
    victim = ("if UnitName('target') ~= 'Faceless Terror' then TargetByName('Faceless Terror', true) return false end "
              "if not UnitExists('targettarget') then return false end trtvic = UnitName('targettarget') "
              "trtone = UnitIsUnit('targettarget', 'player') return true")
    a = [lua("trtvic = nil trtone = nil return 'call reset'"), mark("k0"),
         until(victim, every=1, mx=15, mk="victim"),
         lua("return 'k2 victim=' .. tostring(trtvic) .. ' one=' .. (trtone and 'yes' or 'no')"),
         say(".go xyz %.1f %.1f 134.8 808" % P_LEDGE, "FALLBACK (a player would run there): One, still GM and unseen, to P -- 32 yd from Har'gesh, 26 yd from the Terrors' point"), w(3)]
    a += [pick(HARGESH, every=0.5, mx=16), say(".gm off"), mark("hold"), w(1), say(".gm visible on"), w(2), say(".damage 1", "FALLBACK: fresh threat on One's online ref (Har'gesh is selected)"), w(2),
          mark("k2"), stamp("trtK2"), lua("return 'k2 hold combat=' .. (UnitAffectingCombat('player') and 'yes' or 'no')"), w(1),
          # Round 3 (SHEET 9.7): `.tele name Two Stormwind` did not keep him out. TortoiseBots brings a grouped follower whose master is in a
          # dungeon back after him (PlayerbotAI.cpp:3094-3106, Issue #644): i2-135549 console 14:01:12.056 "bringing bot Twom into the dungeon
          # after master Onem", 14:01:15.056 "Summon completed"; wire 14:01:15.012 `seen player-31` 5 yd from One, 14:01:17.103 `attack start by
          # 60738 on player-31` (i3-135547 the same, 14:00:39.942 / 14:00:41.332). The bot logs out instead: `.bot remove` stops the headless
          # session at once (`LogoutPlayer`), the group keeps him as an offline member (no uninvite: leaving the group in the instance starts
          # One's homebind timer, `Group.cpp:2321-2333`), and nothing summons a bot that is not in the world.
          say(".bot remove Two", "FALLBACK (a bot cannot type `.gm on`; a player would run out or die): the Terrors' only target logs out (a `.tele` is undone by the bot's dungeon catch-up)"),
          mark("gone"), w(2), lua("return 'k2 after combat=' .. (UnitAffectingCombat('player') and 'yes' or 'no')"),
          hold_until("trtK2", 20), mark("k220"), hold_until("trtK2", 22),
          say(".gm on", "FALLBACK (the raid wipe's stand-in: a GM is no live player for the Terror's check; a group would die or run out)"),
          mark("wp"), stamp("trtWP"), hold_until("trtWP", 20), mark("wpe")]
    c = [E("one=no", "lua", after="k0", before="k2", mn=1, premise=True, quote="the Terrors go for Two, not One (One was GM at the summon); otherwise cannot judge"),
         F("one=yes", "lua", after="k0", before="k2", premise=True, quote="the Terrors' target is not One; otherwise cannot judge"),
         F("k2 victim=nil", "lua", after="k0", before="k2", premise=True, quote="the Terrors' target was read (not nil); otherwise cannot judge"),
         F("attack start by 60738", after="hold", before="k220", premise=True,
           quote="no Terror takes a new victim after `.gm off` (One on a Terror's list would break the premise); otherwise cannot judge"),
         E("hold combat=yes", "lua", after="k2", within=4, mn=1,
           quote="HG19: One is in combat at P after `.gm off` and the hit: Har'gesh's own list holds him"),
         E("after combat=yes", "lua", after="gone", within=4, mn=1,
           quote="HG19: and still 2 s after Two left: his list is not empty"),
         F("hp+ 60737 ", after="k2", before="k220",
           quote="HG19: he does not evade while One, a live player, stands within 250 yd: the Terror's call is the raid wipe's (HQ2 item 1, fork 3beb90a87: "
                 "`FindNearestPlayer(250.f)` / rows 808002 flags 3); red on a world without HQ2 / hq-rows, where the inverted check resets him"),
         F("gone 60738", after="k2", before="k220", quote="HG19: and the Terrors stay (no reset despawns them)"),
         E("hp+ 60737 ", after="wp", before="wpe", mn=1,
           quote="HG19: with One GM (no live player within 250 yd) he evades and heals within 20 s (`har:299-322` after HQ2 item 1 / generic 6073850)"),
         E("gone 60738", after="wp", before="wpe", mn=2, quote="HG19: and both Terrors are gone (the reset despawns them)"),
         F("hp- 60738 0/", after="k2", before="k220",
           quote="HG19: nobody kills a Terror (the `.gps`-less window holds the lua lines of the step)")]
    steps.append(Step("Call", "the Terrors' only target (Two) leaves; Har'gesh still has One on his list and One is near: no evade (HQ2 item 1); "
                      "One goes GM, the raid wipe's stand-in: he evades", a, c))
    # Root
    a = [say(".gm off", "One is a player again for the walk"), w(1), say(".gm visible on"), w(1), pick(HARGESH, every=0.5, mx=16), mark("rw"),
         walk_to(-8296.2, -3732.9, "a player's walk toward him to 14 yd (P is 32 yd from his spawn)"), mark("r"), w(8),
         near_read("root"), w(5), mark("re")]
    c = [E(att(60737), after="rw", before="re", mn=1,
           quote="HG20: the reset Har'gesh takes One at 14 yd and fights; D6: on the C++ world the call (`har:313`, past his evade override `har:85-93`) left "
                 "SetRooted(true) before HQ2 item 2 (3beb90a87: his own EnterEvadeMode clears it); the rows evade unroots him"),
         E("root near=yes", "lua", after="r", within=12, mn=1,
           quote="HG20: and he walks to One (10 yd read at r+8); D6: fixed by HQ2 item 2 (3beb90a87)")]
    steps.append(Step("Root", "One, a player again, walks toward the reset Har'gesh to 14 yd: he takes him and walks to him (D6, fixed by HQ2 item 2)", a, c))
    add("hq-hargesh-call", "Hargesh", "Hateforge Quarry: the Faceless Terror's call and Har'gesh's root", finish(setup, steps), 200, "both",
        hdr("Measures W2, W3, HG19, HG20, X1. One and Two (the immortal bot of trt's Parta step, a06n's case): the Terrors' only target leaves while "
            "Har'gesh keeps One. " + CARDS_NOTE,
            " Written to HQ2 (fork 3beb90a87) and hq-rows: the Call step is red on a C++ world without HQ2 and on a rows world without hq-rows "
            "(the inverted check resets him with One near); the Root step is red on a C++ world without HQ2 (D6)."),
        timeout=420, companion=["Two"], trash_why=TRASH_WHY)


# ================================================================ hq-trash
def card_trash():
    setup = hq_setup("a new Hateforge Quarry instance by the entrance; the world proof (W2, W3) at the Cleric of pack A; the Taskmaster is seen",
                     (G_CLERIC_A, 60718, CLERIC), ["mob_hateforge_clericAI", "CreatureEventAI"], seen=((60723, TASKMASTER),))
    # Pack A
    a = engage_here(TASKMASTER, 60723) + timeline(("a4", 4), ("a5", 5), ("a6", 6), ("a10", 10), ("a20", 20), ("pe", 22))
    c = [E(att(60723), after="p", before="pe", mn=1, premise=True, quote="a Taskmaster of pack A fights One (the pull); otherwise cannot judge"),
         E(att(60718), after="p", before="pe", mn=1, premise=True, quote="and the Cleric joins (call for help 5); otherwise cannot judge"),
         E("start 11668 by 60718", after="p", before="a6", mn=1,
           quote="CL1: the Cleric starts Immolate 11668 as it fights (`trash:54-70` / `rows:74`, `rows:123`)"),
         E("start 11668 by 60718", after="p", before="a20", mn=1, mx=1,
           quote="CL1: and only once in p..a+20 (retried until it takes, then spent; round 1: the cast comes in the pull's own packet, before `a`)"),
         E("start 13608 by 60723", after="p", before="a5", mn=1, mx=2,
           quote="TM1: a Taskmaster starts Hooked Net 13608 on its victim (`trash:100-105`, `trash:125-138` / `rows:77`, `rows:126`; 1 s; two Taskmasters)"),
         E("start 56522 by 60723", after="p", anchor=att(60723), plus=4, within=6, mn=1, mx=2,
           quote="TM2: a Taskmaster starts Whipped Into Shape 56522 once on a friend within 5 yd at 5 s (`trash:107-123` / `rows:76`, `rows:125`; D3)")]
    steps = [Step("Pack A", "the Taskmasters and the Cleric (2-3 yd apart) are pulled as a player and held 22 s: Immolate, Hooked Net, Whipped Into Shape", a, c)]
    # Heal
    a = [pick_alive(TASKMASTER)] + hp_to(TASKMASTER, 60723, 50, "h0", "h") + timeline(("h14", 14), ("he", 16))
    c = [E("start 10965 by 60718", after="h0", before="h14", mn=1,
           quote="CL2: the Cleric starts Greater Heal 10965 on the Taskmaster missing half his health within 14 s of the hit (C++ `trash:36-52`: "
                 "missing more than 1 hp; D2: the rows' target 15 with param2 99 heals only a friend under 1 %: red on the rows world)")]
    a += kill_named(CLERIC, 60718, 1) + kill_named(TASKMASTER, 60723, 1) + kill_named(TASKMASTER, 60723, 1)
    steps.append(Step("Heal", "a Taskmaster is taken to 50 % by one GM hit: the Cleric heals him (D2: red on the rows world); then the pack dies (FALLBACK)", a, c))
    # Pack B
    a = gm_on() + hop(G_FIRE_B, "the Fireblade of pack B (the Cleric 2570664 and the Chemist 2570662 stand 3 yd off)") + back_off(FIREBLADE)
    a += engage_here(FIREBLADE, 60725, "p2", "a2") + timeline(("a26", 6), ("a220", 20), ("pe2", 22))
    a += kill_named(FIREBLADE, 60725, 1) + kill_named(CLERIC, 60718, 1) + kill_named(CHEMIST, None, 1)
    c = [E(att(60725), after="p2", before="pe2", mn=1, premise=True, quote="the Fireblade of pack B fights One (the pull); otherwise cannot judge"),
         E("start 56524 by 60725", after="p2", before="a26", mn=1,
           quote="FB1: the Fireblade starts Fire-Blessed Weapon 56524 on himself, a friend within 10 yd (`trash:181-203` / `rows:78`, `rows:127`; D3)"),
         E("start 56524 by 60725", after="p2", before="a220", mn=1, mx=1,
           quote="FB1: and only once in p..a+20 (retried until it takes, then spent; round 1: the cast comes in the pull's own packet, before `a`; "
                 "D12: the C++ never casts it, red on the C++ world until HQ2 item 6)")]
    steps.append(Step("Pack B", "the Fireblade, a Cleric and a Chemist (3 yd apart) are pulled as a player and held 22 s: Fire-Blessed Weapon once; then the pack dies (FALLBACK)", a, c))
    add("hq-trash", "_trash", "Hateforge Quarry: Cleric, Taskmasters and Fireblade", finish(setup, steps), 150, "both",
        hdr("Measures W2, W3, CL1, CL2, TM1, TM2, FB1, X1. " + CARDS_NOTE,
            " Expected reds: the Heal step on the rows world (CL2, D2: the generator's param2 99 until it is fixed); FB1 in Pack B on the C++ world "
            "(D12: the mana-less Fireblade fails CanCastSpell's power check, until HQ2 item 6)."),
        timeout=360, trash_why=TRASH_WHY)


# ================================================================ the cards, one call each
card_figgles()
card_hatereaver()
card_bargul()
card_trash()
card_hargesh()
card_wipe()
card_call()

# ================================================================ retire, main
RETIRED = [("Hargesh", cid) for cid in ["a06", "a06c", "a06i3", "a06n", "a06nc", "a06w", "a06wc"]]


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
