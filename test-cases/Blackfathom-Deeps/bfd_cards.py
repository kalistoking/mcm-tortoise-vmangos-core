#!/usr/bin/env python3
"""Blackfathom Deeps cards: the generator (the Deadmines pilot's way, test-cases/README.md).

    python -I bfd_cards.py            # writes every card folder + the MAP.tsv rows, idempotent
    python -I bfd_cards.py --check    # writes nothing, exits 1 if a file would change

Python stdlib only, self-contained. Edit this script, never a generated card.toml.

Spec: SHEET.md next to this file (the audit sheet; its row ids V1.., S1.., A1.., KE1.., GR1.., SA1.., GE1.., BL1.., LJ1..,
SE1.., AK1.. and D1.. are cited in the card text; its "Coverage check" maps every row to its card or to none).

World convention (2026-11-01): ONE card per mechanic, run twice by the lab, the same file: on a
C++ world (mod-blackfathom-deeps loaded; i1, i2) and on a rows world (the module not loaded, blackfathom_deeps_as_rows.sql
applied; w1). The world picks the mode; the card neither cleans nor switches it. The as_rows state under a loaded module
adds nothing the C++ does not already do (SHEET.md, "Under the loaded module"), so a C++ world may carry it. The C++ is the
reference: both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (D1..D6; the package
bfd-rows). A boss without an AI difference (no script, no rows) is a plain single card.

Every card is independent: no link to another card, its own SQL copies. A card plays like a player: the GM commands are
setup and reads only, each marked `# FALLBACK, setup`. A card tests only what it is for: what its mechanic
needs beforehand is a marked port or GM state, never a walk-in through another boss or door. Aku'mai stands behind the
Portal of Aku'mai: his card is ported past it (the shrine that opens it is bfd-shrine's card).
"""
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Blackfathom-Deeps"  # the folder name, MAP.tsv's dungeon column
DUNGEON_NAME = "Blackfathom Deeps"
GENERATED_BY = "core:test-cases/Blackfathom-Deeps/bfd_cards.py"
NEEDS_MAP = 48
NEEDS_MODULE = "mod-blackfathom-deeps"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)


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
               "anchor_plus", "within", "before", "min", "max", "premise", "per_unit", "quote"]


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


def shot(n, c=None):
    return A({"shot": n}, c)


def shot_off(n, c=None):
    """A shot with the camera left where One's heading put it (a `watch` on an object once turned it 165 deg off, a22bc)."""
    return A({"shot": n, "watch": False}, c)


def wait_for(log, text, within, after=None, c=None):
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    return A({"wait_for": d}, c)


def until(code, every=1, mx=10, mk=None, sayc=None, c=None):
    d = {"until": code}
    if sayc:
        d["say"] = sayc
    d["every"] = every
    d["max"] = mx
    if mk:
        d["mark"] = mk
    return A(d, c)


def click(guid, c=None):
    return A({"click": {"object": guid}}, c)


def use(guid, c=None):
    return A({"use": {"object": guid}}, c)


def esc(name):
    return name.replace("'", "\\'")


def pick(name, every=1, mx=8):
    """Select a unit as a player (GM off): re-pick until it is the target."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def clear_target():
    return lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")


# ---------------------------------------------------------------- checks
def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, without=None, premise=False):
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
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, without=None,
      before=None, premise=False):
    d = {"forbid": text}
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
    d["quote"] = qt("P" if premise else "F", quote)
    return d


def EYES(shot_name, quote):
    return {"eyes": shot_name, "quote": qt("E", quote)}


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
    def __init__(self, cid, group, title, steps, est, covers, world, rows_gap=None, setup=None,
                 notes=None, pre_ai=True, header=None, duration=None, preconditions=None):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.covers, self.world = est, covers, world  # world: "both" | "any"
        self.rows_gap = rows_gap or []
        self.setup = setup
        self.notes = notes or []
        self.pre_ai = pre_ai
        self.header = header or []
        self.duration = duration
        self.preconditions = preconditions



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



TRASH_CLEAR = {}  # card id -> why it clears its spot (none: the party is god, the trash is not pulled)


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Blackfathom-Deeps/bfd_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Blackfathom-Deeps/SHEET.md (the row ids V1.., S1.., A1.. are cited in the quotes).")
    world = {"both": "ONE CARD, RUN TWICE: on a C++ world (mod-blackfathom-deeps loaded; i1, i2) and on a rows world "
                     "(the module not loaded, blackfathom_deeps_as_rows.sql applied; w1). The world picks the mode and names it.",
             "any": "Either world: the card reads no state the module or the as_rows changes."}[c.world]
    for ln in wrap_comment("# ", world):
        L.append(ln)
    L.append("# The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (package bfd-rows).")
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    for g in c.rows_gap:
        for ln in wrap_comment("# ROWS FIX: ", g):
            L.append(ln)
    L.append("timeout = %d" % timeout_of(c.est))
    L.append('trash = "n/a"')
    L.append('trash_why = %s' % jstr("the card plays at one spot, the pack on the way is not touched (the party is god and stays out of reach of the trash)"))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "bfd"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["blackfathom-deeps"]')
    L.append("duration = %s" % jstr(c.duration or duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append("dungeon = %s" % jstr(DUNGEON_NAME))
    L.append("")
    L.append("[preconditions]")
    pre = c.preconditions
    if pre is None:
        pre = {"lab": False}
    for k, v in pre.items():
        L.append("%s = %s" % (k, tv(v)))
    L.append("")
    L.append("[env]")
    L.append('party = ["One"]')
    L.append("group = false")
    L.append("")
    L.append("[needs]")
    L.append("map = %d" % NEEDS_MAP)
    L.append("instanced = true")
    if any(str(cv).startswith("modules/" + NEEDS_MODULE + "/") for cv in c.covers):
        L.append("module = %s" % jstr(NEEDS_MODULE))
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    if c.setup:
        L.append("[setup]")
        for k, v in c.setup.items():
            L.append("%s = %s" % (k, tv(v)))
        L.append("")
    for st in c.steps:
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        if st.actions:  # a checks-only control step (bfd-reload's "The load") has none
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


def put(path, text):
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
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_card(c):
    folder = os.path.join(HERE, c.group, c.cid)
    put(os.path.join(folder, "card.toml"), render(c))


def update_map(cards):
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = [x for x in raw.split(nl) if x != ""]
    head, rows = lines[0], [x.split("\t") for x in lines[1:]]
    mine = {c.cid for c in cards}
    # every bfd-* row of this dungeon is the generator's: one it no longer makes (a removed card) goes
    kept = [r for r in rows if r[0] not in mine and not (r[1] == DUNGEON and r[0].startswith("bfd-"))]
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


# ---------------------------------------------------------------- shared play blocks
def goto_creature(guid, why, as_gm=()):
    """as_gm: actions done before `.gm off`, while nothing attacks One (One lands on the unit: gm off is the pull)."""
    return [say(".gm on"), w(1),
            say(".go creature %d" % guid, "FALLBACK, setup: %s" % why), w(6),
            clear_target(), w(0.5)] + list(as_gm) + [
            say(".gm off"), w(1),
            say(".gm visible on"), w(1)]


def goto_object(guid, why, as_gm=()):
    """as_gm: actions done before `.gm off`, while nothing attacks One."""
    return [say(".gm on"), w(1),
            say(".go object %d" % guid, "FALLBACK, setup: %s" % why), w(6),
            clear_target(), w(0.5)] + list(as_gm) + [
            say(".gm off"), w(1),
            say(".gm visible on"), w(1)]


def goto_xyz(x, y, z, why):
    return [say(".gm on"), w(1),
            say(".go xyz %s %s %s 36" % (x, y, z), "FALLBACK, setup: %s" % why), w(5),
            clear_target(), w(0.5),
            say(".gm off"), w(1),
            say(".gm visible on"), w(1)]


# `.damage`'s spell form (Smite rank 1, holy): a GM hit that opens no swing of One's. The plain `.damage N` is a melee hit
# and the core gives a player with no victim `Attack(target, true)` (Unit.cpp:916-923), so One auto-attacks after it; a
# fear (Velthelaxx's Howl of Terror) or a walk then turns that swing into "swing refused: facing/range" reds (Deadmines,
# dm-sneed w1-20261101-085703). Pulls and HP loops use this form; only the killing blow stays plain.
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL


def pull(name, entry, mk="p0", wait=8, since=None):
    """`since`: a mark before the pull from which the attack start is looked for -- a boss One lands on takes One at
    `.gm off`, before any pull (i3-20261101-022105 dm-harvester: the attack start 1 s after `.gm off`, 2.5 s before the wait began)."""
    return [pick(name), w(0.5),
            mark(mk),
            say(GM_HIT % 1, "FALLBACK: the pull is a GM hit, if `.gm off` has not pulled him already"
                if since else "FALLBACK: the pull is a GM hit; the boss comes to One"),
            wait_for("wire", "attack start by %d on player" % entry, wait, after=since or mk)]


def kill(name, entry, mk, wait=10):
    return [pick(name), w(0.5),
            mark(mk),
            say(".damage 50000", "FALLBACK: the killing blow is a GM hit"),
            wait_for("wire", "hp- %d 0/" % entry, wait, after=mk)]


def hp_to(name, pct, mk_before, mk_reached, dmg=800, pre_hp=None):
    """Hit with .damage every 2 s until the unit is under pct %; the loop's mark is the moment it is."""
    n = esc(name)
    cond = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
            "return UnitHealth('target')*100/UnitHealthMax('target') < %d" % (n, n, pct))
    return [mark(mk_before), until(cond, every=2, mx=40, mk=mk_reached, sayc=GM_HIT % dmg)]




# ---------------------------------------------------------------- guids, names, the world read
def go_guid(entry, low):
    """The wire's guid of a gameobject: 0xF110 << 48 | entry << 24 | database guid (lower-case hex, as the wire prints it)."""
    return "0x%x" % ((0xF110 << 48) | (entry << 24) | low)


G_PORTAL = go_guid(21117, 32682)
G_WOJI = "0x%x" % ((0xF130 << 48) | (62531 << 24) | 2589822)  # Woji the Toad on the wire (a09-20261007-095514: 0xf13000f44327847e)  # Portal of Aku'mai (door, state 1 = shut), opened by the shrine
OUTSIDE = ".go xyz 4246.7 743.4 -24.9 1"  # outside the instance: map 1, the exit of areatrigger 259
ENTRANCE = ".go xyz -150.234 106.594 -39.779 48"  # areatrigger 257's target, map 48

# creature database guids (the base dump; the lab worlds are read by the sheet's open SELECTs)
KELRIS, VELTH, GHAMOO, SAREVESS, GELIHAST, AKUMAI, LORGUS = 27424, 2589823, 25732, 26129, 18743, 27433, 26329
# the four fires in the order the old a09 card lit them: (db guid, template entry)
FIRES = [(32930, 21118), (32931, 21121), (32932, 21119), (32933, 21120)]
# Kelris's waves, the n-th lit fire summons the n-th: (entry, size, name)
WAVES = [(4825, 4, "Aku'mai Snapjaw"), (4978, 2, "Aku'mai Servant"), (4815, 4, "Murkshallow Snapclaw"),
         (4977, 8, "Murkshallow Softshell")]
AOE = ".aoedamage 50000 60"
# A boss behind a shut door is reached by a marked port (a card tests only what it is for).
PORT_WHY = {
    AKUMAI: "Aku'mai, ported past the shut Portal of Aku'mai: the shrine that opens it is bfd-shrine's mechanic, not this "
            "card's; nothing of his fight reads the portal",
}
# Lorgus Jett is pool 12902 (one of three spawns per instance; base pool_creature 26329, 27414, 26173, pool_template
# max 1; a09-20261007-095514 first saw him at 26173). The landing tries the spawns in turn until he is picked within
# 28 yd (CheckInteractDistance 4): a pick takes a frame, so one pass picks and the next one reads it or ports on.
LORGUS_SPAWNS = (26329, 27414, 26173)
LORGUS_FIND = ("if UnitName('target') == 'Lorgus Jett' and CheckInteractDistance('target', 4) then return true end "
               "if trtLjT == 0 then trtLjT = 1 TargetByName('Lorgus Jett', true) return false end "
               "trtLjT = 0 trtLj = trtLj + 1 if trtLj > 3 then trtLj = 1 end "
               "local g = {%d, %d, %d} SendChatMessage('.go creature ' .. g[trtLj], 'SAY') return false" % LORGUS_SPAWNS)
LORGUS_LAND = [lua("trtLj = 1 trtLjT = 0 ClearTarget() return 'lorgus: spawn 1 of 3'", "the finder's state"),
               say(".go creature %d" % LORGUS_SPAWNS[0], "FALLBACK, setup: Lorgus Jett's first spawn of three (pool 12902); "
                   "no door stands between the entrance and any of them"), w(8),
               until(LORGUS_FIND, every=4, mx=10,
                     c="FALLBACK, setup: not picked near here, the next spawn of pool 12902 (a `.go creature` sent from the Lua)"),
               w(1)]  # the waves stand 50 yd off Kelris's room (x -768 / -867): in reach of the room's fires


def ATK(entry):
    return "attack start by %d on player" % entry


# A new instance, read on the wire as a player sees it (no `.trace state`): every object and unit of the instance is sent at
# the entry and its first look says its state. Nothing of the walk-in has happened in this instance.
# The whole instance is sent at the entry (a09-20261007-095514: Kelris, Woji, Lorgus and the portal at one timestamp).
# Kelris is read by a forbid on his corpse, not by his max HP: the lab's 8971 is not the base dump's 5520.
NEW_INSTANCE = [
    ("go+ 21117 state 1 at -818.4 -200.6 [%s]" % G_PORTAL, "the Portal of Aku'mai is shut (the shrine has not been done)"),
]


def new_instance(after, within=25):
    return [E(text, after=after, within=within, mn=1, premise=True,
              quote="a new instance: %s at the entry; otherwise cannot judge" % why) for (text, why) in NEW_INSTANCE] + [
        F("seen 4832 hp 0/", after=after, within=within, premise=True,
          quote="a new instance: Twilight Lord Kelris is not a corpse at the entry (a09-20261007-095514 first saw him 0/8971 "
                "in a kept instance); otherwise cannot judge")]


def ai_checks(name, kind):
    """The premises on `.npc aiinfo` (mark `ai`): which AI the world gives this creature. kind: event | none | velth (the line names the mode)."""
    ch = [E("AIName:", "chat", after="ai", within=3, mn=1, premise=True,
            quote=".npc aiinfo answered for %s; otherwise the world cannot be judged" % name)]
    if kind == "event":
        ch.append(E("CreatureEventAI", "chat", after="ai", within=3, mn=1, premise=True,
                    quote="%s runs on EventAI (the same rows on every world); otherwise cannot judge" % name))
    elif kind == "none":
        ch.append(F("CreatureEventAI", "chat", after="ai", within=3, premise=True,
                    quote="%s has no EventAI script (ai_name empty on both worlds); otherwise cannot judge" % name))
    elif kind == "velth":
        ch.append(E("mod_blackfathom_deeps", "chat", after="ai", within=3, mn=1, any_=["CreatureEventAI"], premise=True,
                    quote="Velthelaxx runs on the module's class (a C++ world) or on EventAI (a rows world): the line names "
                          "the mode this run played; neither, and the world cannot be judged"))
    return ch


def goto_pick(guid, name, why, land=None):
    """Land One on a creature (a GM move, setup), pick it for the dot-commands, read its AI with `.npc aiinfo`.
    `land`: actions in place of the one `.go creature` + pick (a pooled spawn is looked for, Lorgus Jett)."""
    if land is None:
        land = [say(".go creature %d" % guid, "FALLBACK, setup: %s" % why), w(8),
                lua("ClearTarget() TargetByName('%s', true) return 'target='..tostring(UnitName('target'))" % esc(name),
                    "a GM pick, used by dot-commands only"), w(1)]
    return [say(".gm on"), w(1)] + list(land) + [
            mark("ai"), say(".npc aiinfo"), w(2),
            shot("aiinfo"),
            clear_target()]


# ---------------------------------------------------------------- the setup (control) step
def setup_step(target=None, land=None, what="a new Blackfathom Deeps instance", portal=True):
    """Setup, a control step: out of the instance, a new instance at its entrance (the wire's first look proves it new), then
    the landing at `target` = (guid, name, ai kind) with the `.npc aiinfo` premises. No walk-in plays another boss or door
    (a card tests only what it is for); a boss behind a shut door is reached by a marked port.
    `portal=False`: no NEW_INSTANCE premises (the Portal of Aku'mai shut, Kelris not a corpse). The client gets the portal
    only near it (round 1, 2026-11-01: the go+ came 9 s after `in` where the landing is within ~470 yd of it -- Kelris,
    Gelihast, Lorgus -- and never inside the 25 s on Ghamoo-ra (558 yd), Sarevess (797 yd), or Aquanis and Velthelaxx,
    whose setup lands nowhere: 26 s, at their first step's landing), so the premise is kept only by the cards that land in its sight; a card whose mechanic
    reads neither the shrine nor Kelris rests on the unbind premise alone."""
    acts = [mark("s0"),
            say(".gm on"), w(1),
            say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    acts += [say(OUTSIDE, "FALLBACK, setup: out of the instance"), w(6),
             until("return not IsInInstance()", every=1, mx=30, mk="out"),
             say(".instance unbind 48", "from outside: the next entry is a new instance"),
             wait_for("chat", "instances unbound: ", 10),
             mark("in"), say(ENTRANCE, "FALLBACK, setup: the instance entrance (areatrigger 257); the way on is below"), w(8),
             clear_target()]
    checks = [E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
                quote="the unbind answered from outside the instance: the entry is a new instance; otherwise the card cannot judge")]
    if portal:
        checks += new_instance("in")
        text = "%s, One at its entrance; the wire's first look proves it new (the Portal of Aku'mai shut, Kelris not a corpse)" % what
    else:
        text = "%s, One at its entrance (the unbind answered from outside)" % what
    if target:
        guid, name, kind = target
        why = PORT_WHY.get(guid, "%s: no door stands between the entrance and him" % name)
        acts += goto_pick(guid, name, why, land)
        checks += ai_checks(name, kind)
        text += "; .npc aiinfo proves %s's AI" % name
    return Step("Setup", text, acts, checks, control=True)


def finish(steps, setup):
    """Setup step first; every later step starts with a mark (and `.gm off` unless the step handles the GM mode itself)."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        pre = [mark(mk)]
        if getattr(st, "gm_off", True):
            pre += [say(".gm off"), w(1), say(".gm visible on"), w(1)]
        st.actions = pre + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    return out


def S(name, text, actions, checks, gm_off=True):
    st = Step(name, text, actions, checks)
    st.gm_off = gm_off
    return st


# ---------------------------------------------------------------- the card table
CARDS = []
COV_MOD = "modules/mod-blackfathom-deeps/src/"
COV_AS_ROWS = "sql/d6/blackfathom_deeps_as_rows.sql"


def one_card(base, group, title, make_steps, est, covers, target=None, rows_gap=None, header=None, setup=None, portal=True):
    """ONE card `base` for both modes: the lab runs it on a C++ world and on a rows world, same file."""
    CARDS.append(Card(base, group, "%s [C++ and rows, one card]" % title,
                      finish(make_steps(), setup_step(target, portal=portal)), est,
                      covers, "both", rows_gap=rows_gap or [], header=header, setup=setup, preconditions={"lab": False}))


def single(cid, group, title, target, steps, est, covers, land=None, header=None, portal=True):
    """One card for a creature without an AI difference: either world, no SQL."""
    CARDS.append(Card(cid, group, title, finish(steps, setup_step(target, land, portal=portal)), est, covers, "any",
                      header=header, pre_ai=False, preconditions={"lab": False}))


FB = "FALLBACK: the pull is a GM hit, if `.gm off` has not pulled him already"
GPS = "FALLBACK, a GM read: its reply lands in chat inside the windows below, so the silence there is read, not assumed"


# ================================================================ Velthelaxx (V1..V12)
VELTH_MAX_HP = 9163  # the lab's max HP (wire, round 1 on i2 and i3: hp- 62530 .../9163)


def gated_dmg(gate, threshold, max_hp=VELTH_MAX_HP, margin=1.0):
    """The biggest `.damage` step that, from any HP at or above `gate` %, ends above `threshold` % (by `margin` points): the
    gate's mark then always falls before the HP trigger it guards."""
    dmg = int((gate - threshold - margin) * max_hp / 100) // 50 * 50
    assert 0 < dmg * 100.0 / max_hp < gate - threshold - margin + 1e-9, (gate, threshold, dmg)
    return dmg


def velth_steps():
    vn, ve = "Velthelaxx the Defiler", 62530
    idle = S("Idle", "One lands beside Velthelaxx under GM, nothing pulled: his AI is read, the arcane beam he holds on Woji the Toad "
                     "is read on the wire (the aura on Woji) and framed in a shot, and no real cast of the channel spell comes from him",
             [mark("i0")] + goto_pick(VELTH, vn, "Velthelaxx: no door stands between the entrance and him") +
             [lua("ClearTarget() TargetByName('%s', true) return 'target='..tostring(UnitName('target'))" % vn,
                  "a GM pick, used for the camera only"), w(1),
              A({"aim": "target"}, "the camera on Velthelaxx, Woji and the beam between them"), w(3), shot("idle"), clear_target(),
              w(15, "the rows' 5 s ticks and the C++'s 5 s checks run on: a cast, if there is one, shows in this window")],
             ai_checks(vn, "velth") +
             [E("aura+ 62531 51187", any_=["auras: 51187", "51187 [%s]" % G_WOJI], after="i0", within=30, mn=1,
                quote="V1: Woji the Toad carries the channel aura 51187 while Velthelaxx idles (C++ boss_velthelaxx_the_defiler.cpp:164-174 "
                      "AddAura on Woji, rows 6253001 cast with flag 32); read as the aura's arrival or in Woji's first look"),
              F("start 51187 by 62530", after="i0", within=30,
                quote="V2 / D1: no real cast of 51187 by Velthelaxx: the C++ writes the channel fields and the aura, it never casts (the rows' 6253001 does cast, D1)"),
              EYES("idle", "V11: a beam from Velthelaxx to Woji the Toad, both standing")],
             gm_off=False)
    a = [pick(vn), w(0.5), mark("p0"),
         say(GM_HIT % 1, FB),
         wait_for("wire", ATK(ve), 8, after="s2"),
         say(".gps", GPS), w(2), shot("fight"), w(22)]
    # The C++ triggers on HP alone (velt:83-105: the line and the Howl at <= 50 %, the Enrage at <= 20 %, no timer). A gate
    # mark (p56, p26) is set at the loop's poll AFTER the hit that crossed it, so the forbid windows that end on it are only
    # right if that hit cannot also cross the threshold: round 1 (i2/i3) went 56.3 % -> 47.6 % on one 800 hit, the line
    # and the Howl came 1 s before p56. Each gate's step is held under its gap (gated_dmg).
    a += hp_to(vn, 56, "h56", "p56", dmg=gated_dmg(56, 50)) + hp_to(vn, 50, "h50", "p50", dmg=400) + [w(3), shot("half")]
    a += hp_to(vn, 26, "h26", "p26", dmg=gated_dmg(26, 20)) + hp_to(vn, 20, "h20", "p20", dmg=300) + [w(3), shot("fifth")]
    a += kill(vn, ve, "kl")
    chk = [
        E("The power of Elune shall be mine!", "chat", after="s2", anchor=ATK(ve), within=3, mn=1,
          quote="V3: the aggro line 6253001 at the pull"),
        E("aura- 62531 51187", after="s2", anchor=ATK(ve), within=4, mn=1,
          quote="V4: the idle channel ends at aggro (C++ StopIdleChannel removes the aura from Woji, rows 6253002 command 14)"),
        E("start 18807 by 62530", any_=["spell 18807 by 62530"], after="s2", anchor=ATK(ve), within=5, mn=1,
          quote="V5: the first Mind Flay about 1 s into the fight (timer 1 s)"),
        E("start 18807 by 62530", any_=["spell 18807 by 62530"], after="s2", anchor="start 18807 by 62530", plus=14, within=9, mn=1,
          quote="V6: the next Mind Flay 16-19 s after the first (urand 16000-19000)"),
        F("Behold the power of Velthelaxx!", "chat", after="p0", before="p56",
          quote="V7: not above half health"),
        E("Behold the power of Velthelaxx!", "chat", after="p56", within=25, mn=1, mx=1,
          quote="V7: the half-health line 6253002, once, as he drops under 50 %"),
        F("start 5484 by 62530", after="p0", before="p56",
          quote="V8: no Howl of Terror above half health"),
        E("start 5484 by 62530", any_=["spell 5484 by 62530"], after="p56", within=25, mn=1,
          quote="V8: Howl of Terror 5484 at the victim once he is under 50 %"),
        F("start 8269 by 62530", after="p0", before="p26",
          quote="V9: no Enrage above a fifth"),
        E("start 8269 by 62530", any_=["spell 8269 by 62530"], after="p26", within=25, mn=1,
          quote="V9: Enrage 8269 on himself once he is under 20 %"),
        E("I serve in death", "chat", after="kl", within=10, mn=1, quote="V10: the death line 6253003"),
        E("hp- 62530 0/", after="kl", within=10, mn=1, quote="he dies to the party"),
        EYES("half", "the half-health fight: he stands at One, the Howl of Terror on the wire"),
    ]
    fight = S("Fight", "pull Velthelaxx, hold 22 s for the Mind Flays, then take him down in HP steps: under 50 %, under 20 %, dead",
              a, chk)
    return [idle, fight]


# ================================================================ the shrine of Kelris (S1..S16)
def fire_early_steps():
    """S1 alone: a fire clicked while Kelris lives (its own card: the fire stays lit for good, so the shrine card would
    need a second new instance after it)."""
    a1 = goto_object(32930, "the first fire, Kelris alive (he stands 6 yd off and takes One at `.gm off`)")
    a1 += [mark("e0"), click(32930), w(6),
           mark("e13"), say(".debug instancedata 13"), w(2),
           mark("e11"), say(".debug instancedata 11"), w(2),
           mark("einfo"), say(".gobject info 32930"), w(2), shot("early-lit")]
    c1 = [
        F("seen 4825 hp", after="e0", within=8,
          quote="S1: no wave while Kelris lives (the C++ OnUse returns false, inst:408-409; the rows' use row needs slot 10 = 3)"),
        E("Instance data 13 = 0", "chat", after="e13", within=3, mn=1,
          quote="S1: no fire counted (the C++ answers 0 for slot 13; an early click does not reach the rows' count)"),
        E("Instance data 11 = 0", "chat", after="e11", within=3, mn=1, quote="S1: the shrine did not start (slot 11 = 0)"),
        E("GO State: 0", "chat", after="einfo", within=3, mn=1,
          quote="S1: the early click lights the fire for good: the core button branch (autoclose 0), on both worlds"),
        EYES("early-lit", "S1: the fire burns, no wave around it"),
    ]
    return [S("Early click", "Kelris alive: the player clicks the first fire; no wave, the shrine does not start, the fire is lit "
                             "for good", a1, c1, gm_off=False)]


def shrine_steps():
    kn = "Twilight Lord Kelris"
    # Step 1: Kelris dead, the state the fires need (his death is bfd-kelris's KE5; here a marked GM kill)
    a1 = [mark("fresh"), say(".gobject info 32930"), w(2),
          pick(kn), w(0.5), mark("kd"),
          say(".damage 50000", "FALLBACK, setup: Kelris dies to a GM hit; the fires need him dead (his death is bfd-kelris's card)"),
          wait_for("wire", "hp- 4832 0/", 10, after="kd"), w(2), mark("d10"), say(".debug instancedata 10"), w(2)]
    c1 = [
        E("GO State: 1", "chat", after="fresh", within=3, mn=1, premise=True,
          quote="the fire 32930 is unlit in the new instance; otherwise cannot judge"),
        E("hp- 4832 0/", after="kd", within=10, mn=1, premise=True, quote="Kelris is dead; otherwise cannot judge"),
        E("Instance data 10 = 3", "chat", after="d10", within=3, mn=1, premise=True,
          quote="slot 10 reads 3 (the fires' gate); otherwise cannot judge"),
    ]
    st1 = S("Kelris dead", "setup state: Kelris dies to a GM hit and slot 10 reads 3, the fire beside him still unlit", a1, c1)
    # Step 2: the four fires and their waves (S3..S9, S16)
    a3, c3 = [], []
    for i, ((g, _e), (we, n, nm)) in enumerate(zip(FIRES, WAVES), 1):
        f, k = "f%d" % i, "k%d" % i
        a3 += goto_object(g, "fire %d, a few yards from the others" % i)
        a3 += [mark(f), click(g), w(2)]
        if i == 1:
            a3 += [mark("d11"), say(".debug instancedata 11"), w(2),
                    mark("f1_info"), say(".gobject info 32930"), w(2), w(1),
                    mark("f1_again"), use(32930, "the lit fire used again, in reach: the server drops a NO_INTERACT use "
                                                 "(SpellHandler.cpp:311)"), w(6)]
        else:
            a3 += [w(7)]
        a3 += [w(6), mark(k), say(AOE, "FALLBACK, setup: the wave dies to an AoE GM hit once it has reached One"), w(3),
               say(AOE, "FALLBACK, setup: a mob that joined late dies to the next"), w(2)]
        c3 += [
            E("seen %d hp" % we, after=f, within=12, mn=n, mx=n,
              quote="S%d: fire %d summons the wave of %d x %s (3 s after the click, by Kelris)" % (i + 2, i, n, nm)),
            E("spell 7741 by %d" % we, after=f, within=12, mn=n,
              quote="S16: each mob of wave %d arrives with the summon visual 7741 cast on itself (C++ inst:330 CastSpell; "
                    "rows the wave mob's script)" % i),
            E(ATK(we), after=f, within=12, mn=1,
              quote="S7: wave %d goes for One at once, 50 yd off, before the AoE (instance_blackfathom_deeps.cpp:332 "
                    "SetInCombatWithZone; rows the same)" % i),
            E("hp- %d 0/" % we, after=k, within=15, mn=n,
              quote="S10: the wave's %d mobs die (each death counts toward the 18)" % n),
        ]
    c3 += [
        E("Instance data 11 = 1", "chat", after="d11", within=3, mn=1,
          quote="S9: the first lit fire starts the shrine (slot 11 = 1, IN_PROGRESS)"),
        E("No Interact", "chat", after="f1_info", within=3, mn=1,
          quote="S8: a lit fire is No Interact (C++ instance_blackfathom_deeps.cpp:411 SetFlag GO_FLAG_NO_INTERACT; rows the "
                "use row's flag); the C++'s OnUse returns true, so no core button branch sets In Use"),
        F("seen 4978 hp", after="f1_again", within=6,
          quote="S8: a lit fire cannot be used again: no second wave (the 2nd wave's Servants) from it, 3 s after the use"),
        F("go~ 21117 state 1 -> 0 [%s]" % G_PORTAL, after="f1", before="k4",
          quote="S11: the Portal of Aku'mai stays shut until all 18 wave mobs are dead"),
        E("go~ 21117 state 1 -> 0 [%s]" % G_PORTAL, after="k4", within=30, mn=1,
          quote="S11: the Portal of Aku'mai opens after the 18th wave mob (C++ instance_blackfathom_deeps.cpp:365-370 checks each "
                "second and :192-193 opens it; rows the 1 s poll, D6)"),
    ]
    # the step runs until the portal has opened (or 30 s): its clause is read inside this step, not cut at its end
    a3 += [wait_for("wire", "go~ 21117 state 1 -> 0 [%s]" % G_PORTAL, 30, after="k4")]
    st3 = S("Four fires", "the four fires in turn: each click brings its wave (4 Snapjaw, 2 Servant, 4 Snapclaw, 8 Softshell) to One, "
                          "which dies to an AoE; the first fire, used again, brings nothing", a3, c3, gm_off=False)
    # Step 3: the portal (S10, S11)
    a4 = [mark("d11b"), say(".debug instancedata 11"), w(2),
          mark("pinfo"), say(".gobject info 32682"), w(2)]
    c4 = [
        E("Instance data 11 = 3", "chat", after="d11b", within=3, mn=1, quote="S10: the shrine is done (slot 11 = 3)"),
        E("GO State: 0", "chat", after="pinfo", within=3, mn=1, quote="S11: .gobject info 32682 reads the portal open"),
    ]
    st4 = S("Portal", "the Portal of Aku'mai open (waited for at the end of the fires): the shrine reads done, the portal reads open", a4, c4, gm_off=False)
    return [st1, st3, st4]


# ================================================================ the load (S14 / D4)
# One card, a load inside it, on the release build (round 2, 2026-11-01): no lab command. An instance map that its last
# player leaves unloads after `Instance.UnloadDelay` (World.cpp:1196, default 1800000 ms): DungeonMap::Remove starts the
# timer when the last player goes (Map.cpp, 1181dev 2312-2318, d6 2588-2594), MapManager::Update counts it down on every
# map tick whether or not the empty map is updated (MapManager.cpp, 1181dev 440, d6 447; Map.h CanUnload), and a player
# entering first stops it (DungeonMap::Add, m_unloadTimer = 0). The unload keeps the save and the bind: the respawn times
# and the data are deleted only for a reset (DungeonMap::UnloadAll, m_resetAfterUnload), and One's solo bind keeps the
# persistent state alive. Entering again finds no map for the bound instance id, so CreateInstance builds one with the
# save (CreateDungeonMap: load_data = save != nullptr -> CreateInstanceData(true) -> Load of `instance.data`).
# The world needs `Instance.UnloadDelay` at most RELOAD_UNLOAD_DELAY_MS: a lab conf value (230 sets it on one C++ world and
# one rows world, never in a release conf; DECISIONS A45/A46). The card waits RELOAD_WAIT outside.
# Slot 12 is the load marker: set IN_PROGRESS (1) after the last DONE save, it is 1 while the old map lives and 0 once a
# new map has loaded the save (the C++ never saves a non-DONE value, inst:202-212, and Load turns IN_PROGRESS to
# NOT_STARTED, inst:285-287; the rows' generic store: flags 17 = SAVE_ON_DONE | RESET_IN_PROGRESS, a 1 is not saved,
# InstanceData.cpp:138, and Load turns a 1 to 0, InstanceData.cpp:84). A 1 after the re-entry means the old map was
# still there: the world's UnloadDelay is longer than the wait. That is the world's conf, not the mechanic, so the marker
# is read by the last step, a control step: if it fails, every step is "cannot judge" (judge.rs control_failed), never red.
# The way out and in is a player's: areatrigger 259 (map 48, -148.633 121.08 -33.41, radius 12) takes him out to map 1
# (4246.68 743.40), 2.7 yd outside areatrigger 257 (map 1, 4252.37 756.97 -23.06, radius 12), which takes him back in
# (base areatrigger_template / areatrigger_teleport; the client sends CMSG_AREATRIGGER as he walks into the volume, the
# server teleports, MiscHandler.cpp HandleAreaTriggerOpcode). Kelris's room is over 700 yd from the entrance by water
# and through the trash, too long for one card and not this card's mechanic, so One is ported to the entrance (a marked
# setup move inside the same map) and walks out from there. A marked GM port out or in follows each walk only if it did
# not take him through (an `until` that says it only while he is still on the wrong side).
RUN_ONLY = "Only a run can tell (Opus review 2026-11-01, SHEET 9): "
RELOAD_UNLOAD_DELAY_MS = 20000  # the most `Instance.UnloadDelay` may be on the world for this card
RELOAD_WAIT = 30  # s outside the instance: RELOAD_UNLOAD_DELAY_MS plus 10 s for the map tick and the unload itself
EXIT_AT = (-148.6, 121.1)  # areatrigger 259's centre, map 48 (the exit)
ENTRY_AT = (4252.4, 757.0)  # areatrigger 257's centre, map 1 (the entrance)
RELOAD_CONF = ("NEEDS `Instance.UnloadDelay <= %d` in the world's mangosd.conf (release default 1800000): a lab conf value "
               "set by the lab on one C++ world and one rows world, never in a release conf (DECISIONS A45/A46). One leaves the "
               "bound instance, waits %d s outside and enters again; the empty map has unloaded and the entry builds a new "
               "map from the save. No lab build is needed (no `.instance unload`). If the map did not unload, the load "
               "marker still reads 1 and the control step makes the card \"cannot judge: Instance.UnloadDelay too long on "
               "this world\", never red." % (RELOAD_UNLOAD_DELAY_MS, RELOAD_WAIT))


def state(d):
    """A control step's check: its quote opens with "State: " (the BRD cards' "State: ...; otherwise cannot judge")."""
    d["quote"] = qt("S", d["quote"].split(": ", 1)[1])
    return d


def reload_steps():
    kn = "Twilight Lord Kelris"
    a1 = [pick(kn), w(0.5), mark("kd"),
          say(".damage 50000", "FALLBACK, setup: Kelris dies to a GM hit (his death is bfd-kelris's card)"),
          wait_for("wire", "hp- 4832 0/", 10, after="kd"), w(2),
          mark("set"), say(".debug instancedata 11 3", "FALLBACK, setup: the shrine done as a GM state (its fires and waves are "
                                                         "bfd-shrine's card); a DONE saves the instance"), w(2),
          mark("m12"), say(".debug instancedata 12 1", "FALLBACK, setup: the load marker, set after the last DONE save: "
                                                        "IN_PROGRESS is never saved and a load clears it"), w(2),
          mark("d10"), say(".debug instancedata 10"), w(2),
          mark("d11"), say(".debug instancedata 11"), w(2),
          mark("d12"), say(".debug instancedata 12"), w(2),
          say(".gm on"), w(1),
          say(ENTRANCE, "FALLBACK, setup: back to the entrance inside the same instance (Kelris's room is over 700 yd away by "
                        "water and through the trash); the way out below is a player's"), w(6),
          clear_target(), w(0.5),
          say(".gm off"), w(1),
          say(".gm visible on"), w(1),
          mark("exit"), A({"walk_to": list(EXIT_AT)}, "a player's walk into areatrigger 259 (the exit): out to map 1, still bound"),
          until("return not IsInInstance()", every=1, mx=20, mk="out2"),
          until("return not IsInInstance()", every=8, mx=3, sayc=OUTSIDE,
                c="FALLBACK, setup: a GM port out, said only if the walk did not take One through the exit"),
          w(RELOAD_WAIT, "outside, the instance empty: Instance.UnloadDelay (<= %d ms on this world) runs out and the map "
                         "unloads" % RELOAD_UNLOAD_DELAY_MS)]
    c1 = [
        E("hp- 4832 0/", after="kd", within=10, mn=1, premise=True, quote="Kelris is dead; otherwise cannot judge"),
        E("Instance data 11 set to 3", "chat", after="set", within=3, mn=1, premise=True,
          quote="the GM state took (the shrine done, saved); otherwise cannot judge"),
        E("Instance data 12 set to 1", "chat", after="m12", within=3, mn=1, premise=True,
          quote="the load marker took; otherwise cannot judge"),
        E("Instance data 10 = 3", "chat", after="d10", within=3, mn=1, premise=True,
          quote="slot 10 = 3 before the load (Kelris done); otherwise cannot judge"),
        E("Instance data 11 = 3", "chat", after="d11", within=3, mn=1, premise=True,
          quote="slot 11 = 3 before the load (the shrine done); otherwise cannot judge"),
        E("Instance data 12 = 1", "chat", after="d12", within=3, mn=1, premise=True,
          quote="the marker reads 1 on the old map; otherwise cannot judge"),
    ]
    st1 = S("Saved, then left", "Kelris dies to a GM hit, the shrine is set done by a GM state, the load marker is set; One "
                                "walks out through the exit, still bound, and waits outside while the empty map unloads",
            a1, c1)
    a2 = [mark("in2"), A({"walk_to": list(ENTRY_AT)}, "a player's walk into areatrigger 257 (the entrance): back into the "
                                                       "bound instance, a new map loads the save"),
          until("return IsInInstance()", every=1, mx=20, mk="back"),
          until("return IsInInstance()", every=8, mx=3, sayc=ENTRANCE,
                c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
          lua("if IsInInstance() then return 'bfd-reload: inside' end return 'bfd-reload: outside'",
              "where One is: the control step reads it")]
    a2 += goto_object(32930, "the first fire after the load")
    a2 += [mark("e12"), say(".debug instancedata 12"), w(2),
           mark("e10"), say(".debug instancedata 10"), w(2),
           mark("e11"), say(".debug instancedata 11"), w(2),
           mark("pinfo"), say(".gobject info 32682"), w(2),
           mark("finfo"), say(".gobject info 32930"), w(2)]
    c2 = [
        E("Instance data 10 = 3", "chat", after="e10", within=3, mn=1, premise=True,
          quote="the load kept Kelris done (slot 10 = 3); otherwise cannot judge"),
        E("Instance data 11 = 3", "chat", after="e11", within=3, mn=1, premise=True,
          quote="the load kept the shrine done (slot 11 = 3); otherwise cannot judge"),
        E("GO State: 0", "chat", after="pinfo", before="finfo", mn=1,
          quote="S14: the Portal of Aku'mai is open after the load (C++ OnObjectCreate inst:164-168, both done; rows the "
                "portal poll)"),
        E("GO State: 1", "chat", after="finfo", within=3, mn=1,
          quote="S14 / D4: the fire 32930 spawns unlit after the load (the C++ sets nothing on the fires at load)"),
        F("No Interact", "chat", after="finfo", within=3,
          quote="S14 / D4: the fire is usable after the load (the old as_rows spawned it lit and No Interact)"),
    ]
    st2 = S("After the load", "One walks back in through the entrance: the slots read 3 and 3, the portal open, the fire "
                              "unlit and usable (the last step proves the map new)", a2, c2, gm_off=False)
    a3 = [mark("f1"), click(32930), w(2),
          mark("d11b"), say(".debug instancedata 11"), w(2), w(8), shot("wave")]
    c3 = [
        E("seen 4825 hp", after="f1", within=12, mn=4, mx=4,
          quote="S14: the fire brings the first wave again, 4 x Aku'mai Snapjaw (the C++ OnUse needs Kelris DONE, loaded from "
                "the save inst:259-290, and counts the lit fires from 0)"),
        E("Instance data 11 = 1", "chat", after="d11b", within=3, mn=1,
          quote="S14: the click starts the shrine again (slot 11 = 1, C++ SetData TYPE_SHRINE IN_PROGRESS)"),
    ]
    st3 = S("A fire after the load", "the player clicks the fire: the first wave comes again and slot 11 reads 1", a3, c3,
            gm_off=False)
    return [st1, st2, st3]


def reload_control():
    """The last step, a control step with no actions (the BRD cards' "World (control)" shape): it reads marks of
    "After the load". A failed check here is the run's fault (the world's conf), so every step goes "cannot judge"."""
    checks = [
        state(E("bfd-reload: inside", "lua", after="in2", within=90, mn=1,
                quote="One is back inside the bound instance after the walk into the entrance (or its marked GM port); "
                      "otherwise nothing after the load was read and the card cannot judge")),
        state(E("Instance data 12 = 0", "chat", after="e12", within=3, mn=1,
                quote="the load marker reads 0: the map One entered is a new one, built from the save (the old map "
                      "would still read 1). Still 1: the map did not unload in the %d s outside, Instance.UnloadDelay "
                      "too long on this world (the card needs <= %d ms); the card cannot judge"
                      % (RELOAD_WAIT, RELOAD_UNLOAD_DELAY_MS))),
    ]
    return Step("The load (control)", "the map One entered after the wait is a new one, built from the save (slot 12, the "
                                      "load marker, reads 0); otherwise Instance.UnloadDelay is too long on this world and "
                                      "the card cannot judge", [], checks, control=True)


# ================================================================ Baron Aquanis (A1..A6)
def aquanis_steps():
    an = "Baron Aquanis"
    a1 = goto_object(32686, "the Fathom Stone")
    a1 += [mark("u1"),
           use(32686, "a `use` (CMSG_GAMEOBJ_USE): the stone's lock 93 may refuse a click on the client (sheet: open SELECT 1)"), w(3),
           lua("CloseLoot() return 'loot closed'", "the stone is a chest: its window closes, the card plays on"),
           mark("d12a"), say(".debug instancedata 12"), w(2), shot("aquanis"),
           w(14, "his spell list runs: Frostbolt at once, Frost Nova 7-12 s into the fight")]
    c1 = [
        E("seen 12876 hp", after="u1", within=10, mn=1, mx=1,
          quote="A1: using the Fathom Stone summons Baron Aquanis once (C++ GOUse_go_fathom_stone, rows the stone's script)"),
        E(ATK(12876), after="u1", within=12, mn=1, quote="A3: the summoned Baron fights the player"),
        E("Instance data 12 = 1", "chat", after="d12a", within=3, mn=1, quote="A2: the summon sets slot 12 = 1 (IN_PROGRESS)"),
        E("start 15043 by 12876", any_=["spell 15043 by 12876"], after="u1", anchor=ATK(12876), within=6, mn=1,
          quote="A8: Frostbolt 15043 at the victim from the start (spell list 128760: initial 0, repeat 2 s): his list runs "
                "under the AI the world gives him (ai_name '' on both: AggressorAI, whose UpdateAI runs the list, "
                "AggressorAI.cpp:60-68)"),
        E("start 14907 by 12876", any_=["spell 14907 by 12876"], after="u1", anchor=ATK(12876), plus=5, within=10, mn=1,
          quote="A8: Frost Nova 14907 on himself, first 7-12 s into the fight (spell list 128760)"),
    ]
    st1 = S("Summon", "the player uses the Fathom Stone: Baron Aquanis is summoned and attacks, slot 12 reads 1; a hold for "
                      "his Frostbolt and Frost Nova", a1, c1, gm_off=False)
    a2 = [say(".gm on"), w(1),
          lua("ClearTarget() TargetByName('%s', true) return 'target='..tostring(UnitName('target'))" % an, "a GM pick, used by dot-commands only"), w(1),
          mark("ai"), say(".npc aiinfo"), w(2), shot("aiinfo"), clear_target(),
          say(".gm off"), w(1), say(".gm visible on"), w(1),
          pick(an), w(0.5), mark("kl"), say(".damage 50000", "FALLBACK: the killing blow is a GM hit"),
          wait_for("wire", "hp- 12876 0/", 10, after="kl"), w(2),
          mark("d12b"), say(".debug instancedata 12"), w(2)]
    c2 = [E("AIName:", "chat", after="ai", within=3, mn=1, premise=True, quote=".npc aiinfo answered for Baron Aquanis (EventAI on a rows world, none on a C++ world; his death rule sets the value the C++ sets); otherwise the world cannot be judged")]
    c2 += [E("hp- 12876 0/", after="kl", within=10, mn=1, quote="A5: Baron Aquanis dies to the party"),
           E("Instance data 12 = 3", "chat", after="d12b", within=3, mn=1,
             quote="A5: his death sets slot 12 = 3 (C++ OnCreatureDeath, rows 1287601)")]
    st2 = S("Aquanis dies", "his AI is read, then he dies to a GM hit: slot 12 reads 3", a2, c2, gm_off=False)
    a3 = [w(11, "the chest respawns 10 s after its use"), mark("gi"), say(".gobject info 32686"), w(2),
          mark("u2"), use(32686), w(4),
          lua("CloseLoot() return 'loot closed'"),
          mark("d12c"), say(".debug instancedata 12"), w(2)]
    c3 = [E("Object is spawned.", "chat", after="gi", within=3, mn=1, premise=True,
            quote="the Fathom Stone is up for the second use (a despawned one drops a use, SpellHandler.cpp:303); otherwise cannot judge"),
          F("seen 12876 hp", after="u2", within=10, quote="A6: the stone summons nobody once Aquanis is done (instance_blackfathom_deeps.cpp:429 NOT_STARTED check)"),
          E("Instance data 12 = 3", "chat", after="d12c", within=3, mn=1, quote="A6: slot 12 stays 3")]
    st3 = S("Used again", "Aquanis done: using the stone again summons nobody", a3, c3, gm_off=False)
    return [st1, st2, st3]


# ================================================================ the single bosses
# Kelris's Sleep (KE4, rule 483203: in combat 9-12 s, then 15-20 s) picks TARGET_T_HOSTILE_RANDOM_NOT_TOP (ScriptMgr.cpp:4088-4090,
# position 1): a party of One has no second target, so every try writes "[err] FindScriptTargets: Failed to find target for
# script with id 483203 ... (target_type: 5)" (Map.cpp:2625) -- base data, the same on both worlds (round 1: i1 11.9 s, i3
# 9.7 s after his attack start). The card asks nothing of the Sleep, so he dies before its first try: about 7 s in, after
# the first Mind Blast (2-5 s), not after a 10 s hold. The console stays strict (forbid_err unchanged).
KELRIS_SLEEP_FIRST = 9  # s after aggro, rule 483203's initial min


def kelris_steps():
    n = "Twilight Lord Kelris"
    a = [pick(n), w(0.5), mark("p0"), say(GM_HIT % 1, FB),
         wait_for("wire", ATK(4832), 8, after="s1"),
         say(".gps", GPS), w(2), shot("fight"),
         w(3.5, "the first Mind Blast comes 2-5 s into the fight (list 48320); the kill follows about 7 s in (round 1: the "
                "shot 3 s after p0), under the Sleep rule's first try at %d s; a fixed hold, not a wait_for (a missed cast "
                "would abort the run and lose KE5)" % KELRIS_SLEEP_FIRST)]
    a += kill(n, 4832, "kl") + [w(2), mark("d10"), say(".debug instancedata 10"), w(2)]
    chk = [
        E("Who dares disturb my meditation?", "chat", after="s1", anchor=ATK(4832), within=3, mn=1,
          quote="KE1: the aggro yell 6171"),
        E("aura- 4832 8734", after="s1", anchor=ATK(4832), within=4, mn=1,
          quote="KE2: the meditation aura 8734 leaves at aggro (rule 483206)"),
        E("start 15587 by 4832", any_=["spell 15587 by 4832"], after="s1", anchor=ATK(4832), within=9, mn=1,
          quote="KE3: Mind Blast 15587, first cast 2-5 s into the fight (spell list 48320)"),
        E("hp- 4832 0/", after="kl", within=10, mn=1, quote="Kelris dies to the party"),
        E("Instance data 10 = 3", "chat", after="d10", within=3, mn=1,
          quote="KE5: his death sets slot 10 = 3 (rule 483204: the C++ instance's TYPE_KELRIS on a C++ world, the generic "
                "slot on a rows world)"),
    ]
    return [S("Fight", "pull Kelris, hold for his first Mind Blast (2-5 s), then the kill about 7 s in (before his Sleep "
                       "rule's first try at 9 s) and slot 10", a, chk)]


def ghamoo_steps():
    n = "Ghamoo-ra"
    a = [pick(n), w(0.5), mark("p0"), say(GM_HIT % 1, FB),
         wait_for("wire", ATK(4887), 8, after="s1"),
         say(".gps", GPS), w(2), shot("fight"), w(24)]
    a += kill(n, 4887, "kl")
    chk = [
        E(ATK(4887), after="s1", within=10, mn=1, quote="GR1: he fights the party (plain melee AI)"),
        E("start 5568 by 4887", any_=["spell 5568 by 4887"], after="s1", anchor=ATK(4887), within=10, mn=1,
          quote="GR2: Trample 5568 on himself, first cast 5-8 s into the fight (spell list 48870)"),
        E("start 5568 by 4887", any_=["spell 5568 by 4887"], after="s1", anchor="start 5568 by 4887", plus=8, within=8, mn=1,
          quote="GR3: Trample repeats 9-13 s after the first"),
        F("Ghamoo-ra says:", "chat", after="p0", within=28, quote="GR4: no script: he says nothing in the fight"),
        F("Ghamoo-ra yells:", "chat", after="p0", within=28, quote="GR4: no script: he yells nothing in the fight"),
        E("hp- 4887 0/", after="kl", within=10, mn=1, quote="GR5: he dies to the party"),
    ]
    return [S("Fight", "pull Ghamoo-ra: plain melee and Trample every 9-13 s, no says, then the kill", a, chk)]


def sarevess_steps():
    n = "Lady Sarevess"
    a = [pick(n), w(0.5), mark("p0"), say(GM_HIT % 1, FB),
         wait_for("wire", ATK(4831), 8, after="s1"),
         say(".gps", GPS), w(2), shot("fight"), w(14)]
    a += kill(n, 4831, "kl")
    chk = [
        E(ATK(4831), after="s1", within=10, mn=1, quote="SA1: she fights the party"),
        E("You should not be here! Slay them!", "chat", after="s1", anchor=ATK(4831), within=3, mn=1,
          quote="SA4: the aggro yell 6169 (EventAI 483102, 100 %)"),
        E("start 8435 by 4831", any_=["spell 8435 by 4831"], after="s1", anchor=ATK(4831), within=12, mn=1,
          quote="SA2: Forked Lightning 8435 (spell list 48310: 80 %, repeat 1-3 s)"),
        E("hp- 4831 0/", after="kl", within=10, mn=1, quote="SA3: she dies to the party"),
    ]
    return [S("Fight", "pull Lady Sarevess: her aggro yell, melee and Forked Lightning, then the kill", a, chk)]


def gelihast_steps():
    n = "Gelihast"
    a = [pick(n), w(0.5), mark("p0"), say(GM_HIT % 1, FB),
         wait_for("wire", ATK(6243), 8, after="s1"),
         say(".gps", GPS), w(2), shot("fight"), w(34)]
    a += kill(n, 6243, "kl")
    chk = [
        E(ATK(6243), after="s1", within=10, mn=1, quote="GE1: he fights the party"),
        E("start 12024 by 6243", any_=["spell 12024 by 6243"], after="s1", anchor=ATK(6243), within=6, mn=1,
          quote="GE2: Net 12024 as soon as the victim is in range 0-20 (EventAI 624301)"),
        E("start 12024 by 6243", any_=["spell 12024 by 6243"], after="s1", anchor="start 12024 by 6243", plus=14, within=13, mn=1,
          quote="GE3: Net repeats 15.5-25.3 s after the first"),
        E("hp- 6243 0/", after="kl", within=10, mn=1, quote="he dies to the party"),
    ]
    return [S("Fight", "pull Gelihast: Net on the range rule, repeated 15-25 s later, then the kill", a, chk)]


def lorgus_steps():
    n = "Lorgus Jett"
    a = [pick(n), w(0.5),
         mark("buf"), say(".list auras", "FALLBACK, a GM read: his auras as the server holds them, before the pull (the "
                                          "client's UnitBuff listed none on him in round 1, a24's guardian the same)"), w(2),
         mark("p0"), say(GM_HIT % 1, FB),
         wait_for("wire", ATK(12902), 8, after="s1"),
         say(".gps", GPS), w(2), shot("fight"), w(14)]
    a += kill(n, 12902, "kl")
    chk = [
        E("id: 12550 eff: 0 type: 43 ", "chat", after="buf", within=3, mn=1,
          quote="LJ3: he stands in Lightning Shield 12550 as One meets him, before any hit (template aura 12550, renewed by "
                "EventAI 1290201): `.list auras` on him names 12550, its proc-damage aura (type 43)"),
        E(ATK(12902), after="s1", within=10, mn=1, quote="LJ1: he fights the party"),
        E("start 12167 by 12902", any_=["spell 12167 by 12902"], after="s1", anchor=ATK(12902), within=12, mn=1,
          quote="LJ2: his spell list entry 12167 (spell list 129020)"),
        E("hp- 12902 0/", after="kl", within=10, mn=1, quote="he dies to the party"),
    ]
    return [S("Fight", "Lorgus Jett's Lightning Shield read before the pull (`.list auras`); melee and his list spell, then the "
                       "kill", a, chk)]


def morridune_steps():
    n = "Aku'mai"
    a = [pick(n), w(0.5), mark("kl"),
         say(".damage 50000", "FALLBACK, setup: Aku'mai dies to a GM hit (his fight is bfd-akumai's card)"),
         wait_for("wire", "hp- 4829 0/", 10, after="kl"),
         wait_for("wire", "seen 6729", 10, after="kl"), w(3),
         A({"walk_to": [-857.0, -455.5]}, "a player's walk to Morridune, 11 yd off the corpse (summon point -859.4 -454.3)"), w(1),
         mark("g"), A({"click": "Morridune"}), w(2),
         mark("opt"), lua("local o = { GetGossipOptions() } return 'gossip ' .. tostring(o[1])"), w(1), shot("gossip"),
         mark("tp"), lua("SelectGossipOption(1) return 'picked'"), w(2),
         until("return not IsInInstance()", every=1, mx=20, mk="out2"), w(3),
         mark("zone"), lua("return 'zone ' .. tostring(GetRealZoneText())"), w(1)]
    chk = [
        E("hp- 4829 0/", after="kl", within=10, mn=1, premise=True, quote="Aku'mai is dead; otherwise cannot judge"),
        E("seen 6729", after="kl", within=12, mn=1, premise=True,
          quote="Morridune stands at the corpse (EventAI 482901, bfd-akumai's AK5); otherwise cannot judge"),
        E("Aku'mai is dead! At last, I can leave this wretched place.", "chat", after="kl", within=12, mn=1,
          quote="AK7: Morridune's line 2848, 1 s after his summon (EventAI 672901)"),
        E("gossip Please port me to Darnassus.", "lua", after="opt", within=3, mn=1,
          quote="AK8: his gossip 321 offers the port to an Alliance player (option condition 3, One is Alliance)"),
        E("spell 17608 by 6729", any_=["start 17608 by 6729"], after="tp", within=6, mn=1,
          quote="AK9: the option casts Teleport to Darnassus 17608 (gossip script 12, Morridune on the player)"),
        E("zone Darnassus", "lua", after="zone", within=3, mn=1, quote="AK9: One stands in Darnassus, out of the instance"),
        EYES("gossip", "AK8: Morridune's gossip window with the Darnassus port"),
    ]
    return [S("Morridune", "Aku'mai dies to a GM hit; Morridune speaks, the player walks to him, his gossip offers the port and "
                           "the option takes One to Darnassus", a, chk)]


def blessing_steps():
    gn = "Gelihast"
    a = [pick(gn), w(0.5), mark("kl"),
         say(".damage 50000", "FALLBACK, setup: Gelihast dies to a GM hit: he stands 4 yd off the shrine (his fight is "
                              "bfd-gelihast's card)"),
         wait_for("wire", "hp- 6243 0/", 10, after="kl"), w(1),
         lua("TargetUnit('player') return 'self'", "One selects himself: the server selection is One, so the unaura is his"),
         w(1), mark("un"), say(".unaura 8733", "FALLBACK, setup: a Blessing left from an earlier run goes"), w(1),
         clear_target(), w(0.5)]
    a += goto_object(32610, "the Shrine of Gelihast, in reach")
    a += [mark("b0"), click(32610), w(4), shot("blessing")]
    chk = [
        E("hp- 6243 0/", after="kl", within=10, mn=1, premise=True, quote="Gelihast is dead; otherwise cannot judge"),
        E("aura+ player 8733", after="b0", within=5, mn=1,
          quote="BL1: the Shrine of Gelihast (103015, a button) fires its linked trap 94039 on the player: Blessing of "
                "Blackfathom 8733"),
        EYES("blessing", "BL1: the Blessing of Blackfathom in One's buff bar"),
    ]
    return [S("Blessing", "Gelihast dies to a GM hit; the player clicks the Shrine of Gelihast and gets the Blessing of "
                          "Blackfathom", a, chk)]


def akumai_steps():
    n = "Aku'mai"
    a = [mark("alt0"), say(".gobject info 32935"), w(2),
         pick(n), w(0.5), mark("p0"), say(GM_HIT % 1, FB),
         wait_for("wire", ATK(4829), 8, after="s1"),
         say(".gps", GPS), w(2), shot("fight"), w(24)]
    a += kill(n, 4829, "kl") + [w(3), mark("alt1"), say(".gobject info 32935"), w(2)]
    chk = [
        E("No Interact", "chat", after="alt0", within=3, mn=1,
          quote="AK1: the Altar of the Deeps (32935) is locked while Aku'mai lives (flags 16)"),
        E("start 3815 by 4829", any_=["spell 3815 by 4829"], after="s1", anchor=ATK(4829), within=11, mn=1,
          quote="AK2: Poison Cloud 3815 on himself, first cast 5-9 s into the fight (spell list 48290)"),
        E("start 3490 by 4829", any_=["spell 3490 by 4829"], after="s1", anchor=ATK(4829), plus=13, within=6, mn=1,
          quote="AK3: Frenzied Rage 3490 15 s into the fight (EventAI 482902: in-combat timer 15000/15000, repeat 20000)"),
        E("goes into a frenzy", "chat", after="s1", anchor=ATK(4829), plus=13, within=6, mn=1,
          quote="AK3: the emote 1191 with the frenzy"),
        E("hp- 4829 0/", after="kl", within=10, mn=1, quote="AK4: Aku'mai dies to the party"),
        E("seen 6729", after="kl", within=12, mn=1, quote="AK5: Morridune is summoned for 120 s as he dies (EventAI 482901)"),
        F("No Interact", "chat", after="alt1", within=3,
          quote="AK4: the Altar of the Deeps is open once Aku'mai is dead (EventAI 482901 removes the flag)"),
    ]
    return [S("Fight", "the Altar read locked, Aku'mai pulled: Poison Cloud, the frenzy at 15-20 s, the kill, Morridune, the altar open", a, chk)]


# ================================================================ the card table
INST = COV_MOD + "instance_blackfathom_deeps.cpp"
one_card("bfd-velthelaxx", "Velthelaxx", "Blackfathom Deeps: Velthelaxx the Defiler, the idle beam and the whole fight (V1-V11)",
     velth_steps, 145, [COV_MOD + "boss_velthelaxx_the_defiler.cpp", COV_AS_ROWS], target=None,
     rows_gap=["D1: the rows cast 51187 for real; the C++ only holds the channel and the aura on Woji (V2).",
               "D2: the idle channel returns after a reset within 5 s on the rows, 1 s on the C++ (V12, not carded)."],
     portal=False)
one_card("bfd-shrine", "_events", "Blackfathom Deeps: the four fires, 18 wave mobs and the Portal of Aku'mai (S3-S11, S16)",
     shrine_steps, 300, [INST, COV_AS_ROWS], target=(KELRIS, "Twilight Lord Kelris", "event"),
     rows_gap=["D5: slot 13 counts lit fires on the rows, the C++ answers 0; this card reads slots 10 and 11 only.",
               "D6: the C++ opens the portal on its 1 s check, the rows on their 1 s poll (S11, a timing note)."])
one_card("bfd-fire-early", "_events", "Blackfathom Deeps: a fire clicked while Kelris lives brings no wave (S1)",
     fire_early_steps, 60, [INST, COV_AS_ROWS], target=(KELRIS, "Twilight Lord Kelris", "event"),
     rows_gap=["D5: slot 13 is read here: an early click leaves it 0 on both worlds (the C++ answers 0 for any slot 13)."])
CARDS.append(Card("bfd-reload", "_events",
                  "Blackfathom Deeps: after a load the portal stays open, the fires are unlit and bring their wave again "
                  "(S14, D4) [C++ and rows, one card]",
                  finish(reload_steps(), setup_step((KELRIS, "Twilight Lord Kelris", "event"))) + [reload_control()], 185,
                  [INST, COV_AS_ROWS], "both",
                  rows_gap=["D4: the old as_rows spawned the fires lit and No Interact once the shrine was done; the C++ "
                            "spawns them unlit and usable (package bfd-rows deletes the spawn state)."],
                  header=[RELOAD_CONF, RUN_ONLY + "that the walks into areatriggers 259 and 257 take One out and back in "
                          "(else the marked GM ports do, said in chat); that %d s outside is enough on the lab worlds; the "
                          "dead Kelris summoning the wave after the load (the source says yes)." % RELOAD_WAIT],
                  preconditions={"lab": False}))
one_card("bfd-aquanis", "Aquanis", "Blackfathom Deeps: the Fathom Stone and Baron Aquanis (A1-A8)",
     aquanis_steps, 135, [INST, COV_AS_ROWS], target=None,
     header=[RUN_ONLY + "that the summoned Baron (faction 91) takes One (A3); the live Frostbolt and Frost Nova timing (A8)."],
     portal=False)
one_card("bfd-kelris", "Kelris", "Blackfathom Deeps: Twilight Lord Kelris, yell, aura, Mind Blast and death (KE1-KE5)",
     kelris_steps, 80, ["sql:world.creature_template:4832", "sql:world.creature_ai_events:483201", INST, COV_AS_ROWS],
     target=(KELRIS, "Twilight Lord Kelris", "event"))
single("bfd-ghamoora", "GhamooRa", "Blackfathom Deeps: Ghamoo-ra, Trample and no script (GR1-GR5)",
       (GHAMOO, "Ghamoo-ra", "none"), ghamoo_steps(), 80, ["sql:world.creature_template:4887", "sql:world.creature_spells:48870"],
       portal=False)
single("bfd-sarevess", "Sarevess", "Blackfathom Deeps: Lady Sarevess, aggro yell and Forked Lightning (SA1-SA4)",
       (SAREVESS, "Lady Sarevess", "event"), sarevess_steps(), 70, ["sql:world.creature_template:4831", "sql:world.creature_spells:48310",
                                                                     "sql:world.creature_ai_events:483102"],
       portal=False)
single("bfd-gelihast", "Gelihast", "Blackfathom Deeps: Gelihast, Net on the range rule (GE1-GE3)",
       (GELIHAST, "Gelihast", "event"), gelihast_steps(), 100, ["sql:world.creature_template:6243", "sql:world.creature_ai_events:624301"])
single("bfd-blessing", "Gelihast", "Blackfathom Deeps: the Shrine of Gelihast gives the Blessing of Blackfathom (BL1)",
       (GELIHAST, "Gelihast", "event"), blessing_steps(), 60, ["sql:world.gameobject_template:103015",
                                                                "sql:world.gameobject_template:94039"],
       header=[RUN_ONLY + "the linked trap's aura+ on One within 5 s (the trap path is source-proven, no GM check)."])
single("bfd-lorgus", "LorgusJett", "Blackfathom Deeps: Lorgus Jett, Lightning Shield and his list spell (LJ1-LJ3)",
       (LORGUS, "Lorgus Jett", "event"), lorgus_steps(), 90, ["sql:world.creature_template:12902", "sql:world.creature_ai_events:1290201"],
       land=LORGUS_LAND, portal=False)
single("bfd-akumai", "Akumai", "Blackfathom Deeps: Aku'mai behind the portal, Poison Cloud, frenzy, the altar (AK1-AK5)",
       (AKUMAI, "Aku'mai", "event"), akumai_steps(), 110,
       ["sql:world.creature_template:4829", "sql:world.creature_ai_events:482902", "sql:world.creature_ai_events:482901"])
single("bfd-morridune", "Akumai", "Blackfathom Deeps: Morridune after Aku'mai, his line and the port to Darnassus (AK7-AK9)",
       (AKUMAI, "Aku'mai", "event"), morridune_steps(), 70,
       ["sql:world.creature_ai_events:672901", "sql:world.gossip_menu_option:321", "sql:world.gossip_scripts:12"],
       header=[RUN_ONLY + "the click by name opening his gossip; the 17608 cast on the wire before the far teleport (the zone "
                          "read backs it); GetRealZoneText right after the loading screen."])


# ================================================================ main
def main():
    for c in CARDS:
        write_card(c)
    update_map(CARDS)
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("bfd_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("bfd_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
