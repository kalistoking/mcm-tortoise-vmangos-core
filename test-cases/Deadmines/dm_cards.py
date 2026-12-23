#!/usr/bin/env python3
"""Deadmines pilot cards: the generator (DECISIONS A49, test-cases/README.md).

    python -I dm_cards.py            # writes every card folder + the MAP.tsv rows, idempotent
    python -I dm_cards.py --check    # writes nothing, exits 1 if a file would change

Python stdlib only, self-contained.
Edit this script, never a generated card.toml.

Spec: SHEET.md next to this file (the audit sheet, its section numbers are cited in the card text:
S1.., R1.., N1.., G1.., I1.., P1.., C1.., V1.., K1.., J1.., H1.., D1..).

World convention (2026-11-01): ONE card per mechanic, run
twice by the lab, the same file: on a C++ world (mod-deadmines loaded; i1, i2) and on a rows world (the module not
loaded, deadmines_as_rows.sql applied; i3, w1). The world picks the mode; the card neither cleans nor switches it.
The as_rows state under a loaded module adds nothing the C++ does not already do (read below, `ONE CARD PER MECHANIC`),
so a C++ world may carry it. The world names the mode a run played (dm-smite's Setup also reads Smite's AI class).
The C++ is the reference: both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect
(the ROWS FIX lines; the package dm-pilot-rows).

Every card is independent: no link to another card, its own SQL copies. A card plays like a player: the GM commands are
setup and reads only, each marked `# FALLBACK, setup`.

ONE MECHANIC, ONE CARD (2026-11-01). A mechanic
is judged in one card only (SHEET.md section 8: the table mechanic -> the card that proves it). A card's Setup brings the
world to the state its subject needs by the shortest means -- a new instance, a `.go` port (past a shut door too), a GM
kill or a GM state set -- each marked `# FALLBACK, setup`, and re-proves no other card's mechanic. Its premises name only
what its own subject depends on (`fresh=` below: the NEW_INSTANCE keys). A door, a lever, an alarm is judged in its own
card and nowhere else; the open door's picture is taken only by dm-door-rhahk/-sneed/-gilnid and dm-ironclad.
No card here needs an earlier boss dead: a boss's death sets only his door and the patrol timers in the C++
(instance_deadmines.cpp:104-131; the patrols are idle on the shipped data, D18), and the cannon, the powder, the lever, the
alarm, Mr. Smite and the ship's bosses read none of it (deadmines.cpp:30-74, instance_deadmines.cpp:176-203); the rows'
instance slots 10 and 11 are the cannon's and the powder's own (deadmines_as_rows.sql, generic 3600101/3600102). So no
walk-in is played: the one played lead-in is dm-smite's, the
powder, the cannon, then the fight.
"""
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Deadmines"
GENERATED_BY = "core:test-cases/Deadmines/dm_cards.py"

STORM = ".go xyz -8833.4 628.6 94.1 0"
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
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: "}[kind] + text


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
    def __init__(self, cid, group, title, steps, est, covers, world, rows_gap=None, extra_sql=None, setup=None,
                 notes=None, pre_ai=True, header=None, duration=None, preconditions=None):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.covers, self.world = est, covers, world  # world: "both" | "any"
        self.rows_gap = rows_gap or []
        self.extra_sql = extra_sql or []  # [(name, apply_text, restore_text, check, expect)]
        self.setup = setup
        self.notes = notes or []
        self.pre_ai = pre_ai
        self.header = header or []
        self.duration = duration
        self.preconditions = preconditions


_GUN_TRASH = ("the Strip Miners beside the powder chest die to GM hits before gm off: their fight interrupted the Opening "
              "the Overseer's summon runs on (i2-20261031-231734)")
TRASH_CLEAR = {"dm-gunpowder": _GUN_TRASH, "dm-gunpowderc": _GUN_TRASH}  # card id -> why it clears its spot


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


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Deadmines/dm_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Deadmines/SHEET.md (rows of section 1 are cited in the quotes).")
    world = {"both": "ONE CARD, RUN TWICE: on a C++ world (mod-deadmines loaded; i1, i2) and on a rows world "
                     "(the module not loaded, deadmines_as_rows.sql applied; i3, w1). The world picks the mode and names it.",
             "any": "Either world: the card reads no state the module or the as_rows changes."}[c.world]
    for ln in wrap_comment("# ", world):
        L.append(ln)
    L.append("# The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (package dm-pilot-rows).")
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    for g in c.rows_gap:
        for ln in wrap_comment("# ROWS FIX: ", g):
            L.append(ln)
    L.append("timeout = %d" % timeout_of(c.est))
    if c.cid in TRASH_CLEAR:
        L.append('trash = "clear"')
        L.append('trash_why = %s' % jstr(TRASH_CLEAR[c.cid]))
    else:
        L.append('trash = "n/a"')
        L.append('trash_why = %s' % jstr("the card plays at one spot, the pack on the way is not touched (the party is god and stays out of reach of the trash)"))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "dm"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["deadmines"]')
    L.append("duration = %s" % jstr(c.duration or duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append("dungeon = %s" % jstr("Deadmines"))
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
    needs = {"map": 36, "instanced": True, "module": "mod-deadmines", "exclusive_world": False, "knobs": [],
             "reload": False, "needs_two_bot": False}
    L.append("[needs]")
    for k, v in needs.items():
        L.append("%s = %s" % (k, tv(v)))
    L.append("")
    for (name, _a, _r, chk, exp) in c.extra_sql:
        L.append("[[env.sql]]")
        L.append("file = %s" % jstr("sql/%s.sql" % name))
        L.append('db = "world"')
        L.append("restore = %s" % jstr("sql/%s.restore.sql" % name))
        if chk:
            L.append("check = %s" % jstr(chk))
            L.append("expect = %s" % jstr(exp))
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
    for (name, a, r, _chk, _exp) in c.extra_sql:
        put(os.path.join(folder, "sql", name + ".sql"), a)
        put(os.path.join(folder, "sql", name + ".restore.sql"), r)


def update_map(cards):
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = [x for x in raw.split(nl) if x != ""]
    head, rows = lines[0], [x.split("\t") for x in lines[1:]]
    mine = {c.cid for c in cards}
    kept = [r for r in rows if r[0] not in mine]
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


# A spell for `.damage`'s spell form: Smite (Rank 1), holy, so no armor and next to no resist. A GM hit in that form opens
# no swing of One's: the plain `.damage N` is a DIRECT_DAMAGE melee hit, and the core's DealDamage gives a player with no
# victim `Attack(target, true)` (Unit.cpp:916-923); the spell form goes SpellNonMeleeDamageLog -> `Attack(target, false)`,
# a victim, no melee (Commands.cpp:3081-3085).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL


def pull(name, entry, mk="p0", wait=8, since=None):
    """`since`: a mark before the pull from which the attack start is looked for -- a boss One lands on takes One at
    `.gm off`, before any pull (i3-20261101-022105 dm-harvester: the attack start 1 s after `.gm off`, 2.5 s before the wait began)."""
    # The pull is a spell hit (see GM_HIT): a melee `.damage 1` opened One's swing, which a walk later had refused for
    # facing and range at every swing (dm-sneed w1-20261101-085703: 5x facing, 4x range on the walk to the door view).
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


def hp_to(name, pct, mk_before, mk_reached, dmg=800, pre_hp=None, no_swing=False):
    """Hit with .damage every 2 s until the unit is under pct %; the loop's mark is the moment it is.

    `no_swing`: the hit is GM_HIT, a spell hit, for a loop after a melee stop: the plain `.damage` opened One's swing
    again (w1-20261101-085252, `attack start by player on 646` on the `.damage 800` 450 ms after the stop)."""
    n = esc(name)
    cond = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
            "return UnitHealth('target')*100/UnitHealthMax('target') < %d" % (n, n, pct))
    hit = GM_HIT % dmg if no_swing else ".damage %d" % dmg
    return [mark(mk_before), until(cond, every=2, mx=40, mk=mk_reached, sayc=hit)]


# ---------------------------------------------------------------- guids, the route and the world read
def go_guid(entry, low):
    """The wire's guid of a gameobject: 0xF110 << 48 | entry << 24 | database guid (lower-case hex, as the wire prints it)."""
    return "0x%x" % ((0xF110 << 48) | (entry << 24) | low)


G_FACTORY = go_guid(13965, 30533)  # Factory Door, opened by Rhahk'Zor's death
G_SNEED = go_guid(17153, 26185)  # Sneed's Heavy Door
G_GILNID = go_guid(17153, 26182)  # Gilnid's Heavy Door
G_DOOR26183 = go_guid(17153, 26183)  # the third Heavy Door (the C++ never opens it)
G_IRON = go_guid(16397, 30534)  # Iron Clad Door
G_CHEST = go_guid(180024, 18927)  # the Darkmoon chest
G_VEIN = go_guid(1731, 34847)  # the Copper Vein nearest to the entrance: a premise that the wire shows objects at all

ENTRANCE = ".go xyz -14.5732 -385.475 62.4561 36"  # the instance entrance (areatrigger 78), z a little above the floor

ROUTE_EST = {"D": 85}  # seconds dm-smite's lead-in (the powder, the cannon, alarm 2) adds to its estimate

# The cannon 16398 (guid 26205) has lock 83: Lock.dbc slot 0 is an item, 5397 Defias Gunpowder. A player without it in the bag
# gets "Requires Defias Gunpowder" and no packet leaves the client (dm-smitec i2-20261031-221746: the click was dropped). With it
# the click is a CMSG_USE_ITEM at the cannon: the item's spell 6250 Fire Cannon (~2 s cast) fires it and spends the item.
POWDER = 5397
# How many of an item the bags hold (no GetItemCount in 1.12: a bag scan, as the a13 card does).
BAG_COUNT = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
             "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':') then "
             "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end ")


def give_powder(why):
    """The cannon's key into One's bag (a GM add), and a bag scan that it is there before the click."""
    return [say(".additem %d" % POWDER, "FALLBACK, setup: %s" % why), w(1),
            until(BAG_COUNT + "return trtcount(%d) > 0" % POWDER, every=1, mx=8)]


# From the powder chest 26203 to the cannon on foot (straight legs: walk_to has no pathfinding), along the floor the
# Deadmines spawns stand on: a Strip Miner's spot (79256), then the patrol 79214's points 5 and 6 down the slope (z 14 -> 8).
CHEST_TO_CANNON = [(-115.2, -621.2), (-125.6, -636.3), (-108.7, -645.0)]


def powder_run(why, mk):
    """the owner’s way to the cannon ( addendum 2): `.go object` to the powder chest, one AoE hit and out of
    combat, the powder looted, then a run to the cannon; face_view("cannon") after it ends turned to the cannon and the
    door. A teleport to the cannon put One inside its model, stuck. The AoE's 65 yd reach every Strip Miner
    spawn on the run (the farthest, 79261 at -115.4 -651.5, is 35 yd from the chest). The chest's Opening also summons the
    Overseer (P1), who walks to the powder: One is at the cannon then, 40 yd from it. powder_got(mk) is the clause that the
    powder was looted, read before the run."""
    a = goto_object(26203, "at the powder chest: %s" % why)
    a += clear_near("the trash at the chest and on the run to the cannon dies first: a player in combat loots nothing")
    a += loot_powder(mk)
    a += [say(".additem %d" % POWDER, "FALLBACK, only for a failed loot (its clause is red already): the card goes on to the "
              "cannon. With the powder looted the add is refused, 5397 being max_count 1"), w(1)]
    # The run is a GM's and the cannon spot is cleared after it ( ports): with the route's bosses alive the run
    # drew Gilnid (1763) and the foundry's Taskmasters, Wizards and Craftsmen onto One, and their hits broke the Fire Cannon
    # cast (w1-20261101-093405 dm-ironclad: `start 6250 by player` at 235/2699 hp, no door). The old walk-in had killed them.
    a += [say(".gm on", "FALLBACK, setup: the run to the cannon passes the live foundry (no boss of the route "
                        "killed); a GM draws nobody"), w(1)]
    a += [A({"walk_to": list(pt)}, "the run to the cannon, leg %d" % k) for k, pt in enumerate(CHEST_TO_CANNON, 1)]
    a += [say(".gm off"), w(1), say(".gm visible on"), w(1)]
    a += clear_near("whatever stands at the cannon dies before the shot: a hit breaks the Fire Cannon cast")
    return a


# The chest's lock 57 is opened by the player's Opening (3365, a 5 s cast): the loot window, the core's Use and so the
# Overseer come at the cast's end, not at the click.
LOOT_OPEN = "return GetNumLootItems() > 0"
# The player's loot is 1.12's shift-click auto-loot, set as the client's own switch `autoLootDefault` (benilla ui_loot: each
# ALLOW_LOOT row is taken as the window opens). A card cannot take a row by hand: a scripted `LootButton:Click()` does nothing
# and `LootSlot` is only the bind-on-pickup confirm (benilla script/loot.rs), so the row was found and nothing was taken
# (i2-20261101-004300 "powder slot=1", the bag empty). 5397 is quality 1: no bind confirm is asked.
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"
# A powder left in the bag by an earlier card (5397 is max_count 1) would make the loot refuse the chest's.
DROP_POWDER = ("local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
               "if l and string.find(l, 'item:%d:') then PickupContainerItem(b, s) DeleteCursorItem() n = n + 1 end end end "
               "return 'powder dropped=' .. n" % POWDER)


def loot_powder(mk):
    """The player opens the powder chest (`mk` at the click) and loots it; `powder got=N` is the lua line powder_got reads."""
    return [lua(DROP_POWDER, "no powder from an earlier card in the bag"), w(1),
            lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"),
            until("return not UnitAffectingCombat('player')", every=2, mx=5, sayc=".aoedamage 50000 65",
                  c="FALLBACK, setup: nothing in combat with One as the Opening starts (a hit interrupts it)"),
            mark(mk), click(26203),
            until(BAG_COUNT + "return trtcount(%d) > 0" % POWDER, every=1, mx=14),
            lua(BAG_COUNT + "return 'powder got=' .. trtcount(%d)" % POWDER),
            lua(AUTO_LOOT % ("0", "off"))]


def powder_got(mk, premise=False, within=25):
    """The clause that the loot put the powder in the bag, read after the click `mk` and before the run to the cannon."""
    q = ("the player loots the Defias Gunpowder from the chest (5397, its loot 17155 at 100 %) into the bag, before the run "
         "to the cannon")
    if premise:
        q += "; otherwise the cannon is not the player's and the card cannot judge"
    return E("powder got=1", "lua", after=mk, within=within, mn=1, premise=premise, quote=q)


def clear_near(why, rng=65):
    """The trash around One dies to one AoE GM hit (`.aoedamage <damage> <range>`, Commands.cpp:2952: every unit
    IsValidAttackTarget within range), then the card waits until One is out of combat ("so that it
    aoe dmg a je to"). After `.gm off`: a GM's faction is friendly to all, so neither the AoE nor TargetNearestEnemy finds
    anyone while One is a GM (i2-20261101-002321: two Strip Miners interrupted the Opening, cast failed 3365 0x23).
    65 yd and a re-hit while One is in combat: what stood just outside the reach joined 1.5 s after the hit and broke the
    Opening (the lab’s wave at 50dc994a4: the Taskmaster 79214 49 yd off on i3 dm-ironclad, three Strip Miners on i3
    dm-gunpowder). No boss stands within 75 yd of the chest (the nearest, Gilnid, 83 yd)."""
    return [say(".aoedamage 50000 %d" % rng, "FALLBACK, setup: %s" % why), w(2),
            until("return not UnitAffectingCombat('player')", every=2, mx=8, sayc=".aoedamage 50000 %d" % rng,
                  c="FALLBACK, setup: a unit that joins after the hit dies to the next one"),
            clear_target(), w(0.5)]


def kill_fight(boss, why, adds=5):
    """Every living enemy in the fight but `boss` dies to a GM hit: TAB (`TargetNearestEnemy`, the living within 41 yd,
    those fighting One first) picks one, then the hit, `adds` times. The two are apart because the `target` token is the
    frame's snapshot: a TAB and a read of it in one chunk read the old target (i3-20261101-063325: twelve TABs in one
    `until` found none of the five adds hitting One). A name lookup took the nearest of the name, dead or alive, so a
    corpse hid the next one (i3-20261101-061502). A pick that finds none leaves the hit nothing to do."""
    q = ("UnitExists('target') and not UnitIsDead('target') and UnitName('target') ~= '%s' "
         "and (UnitAffectingCombat('target') or UnitIsUnit('targettarget', 'player'))" % esc(boss))
    a = []
    for _ in range(adds):
        a += [until("if %s then return true end TargetNearestEnemy() return false" % q, every=0.5, mx=8,
                    c="FALLBACK, setup: %s -- TAB to the next one fighting" % why),
              until("if %s then return false end return true" % q, every=1, mx=6, sayc=".damage 50000",
                    c="FALLBACK, setup: the picked one dies to a GM hit")]
    return a


# Where One stands to see a door change: two points of a player's walk, the second ~2 yd on toward the door, so that One ends
# facing it and the camera behind One has the door ahead (server coordinates, the doors' and bosses' spawns from d6_world).
VIEW = {
    # Factory Door 30533 at -191.4 -457.4; Rhahk'Zor (79168) stands 9 yd north of it: One goes 10 yd north of him and turns.
    "factory": ((-193.0, -438.0), (-192.8, -440.0)),
    # Sneed's Heavy Door 26185 at -290.3 -537.0; the Shredder (79223) 24 yd north of it: One walks 6 yd south of him.
    "sneed": ((-289.8, -517.0), (-289.9, -519.0)),
    # Gilnid's Heavy Door 26182 at -168.5 -579.9; Gilnid (79206) 10 yd west-north-west of it: One stands 8 yd behind him.
    "gilnid": ((-184.2, -570.3), (-182.5, -571.3)),
    # Iron Clad Door 30534 at -100.5 -668.8; the cannon 26205 at -107.6 -659.7: One steps 3 yd back from the cannon, the
    # cannon and the door ahead (the owner: run a little and turn the view toward the doors, to see it fire).
    "cannon": ((-110.3, -656.1), (-109.4, -657.3)),
    # The lever 26206 at -96.9 -670.6, 4 yd from the door on its ship side: One steps 3 yd back from the lever, away from the
    # door, and turns to it (4.2 yd, behind the lever's plate: no line of sight for a use, so the click comes first).
    "lever": ((-93.3, -672.4), (-94.2, -671.9)),
}


def face_view(key, why):
    """A player's walk to the viewpoint, ending turned to the door; the camera follows nothing from here to the step's end."""
    far, near = VIEW[key]
    return [A({"watch": False}, "the camera stays behind One, turned to the door by the walk"),
            A({"walk_to": list(far)}, why), A({"walk_to": list(near)}, "the last yards toward the door: One faces it"), w(0.5)]


# A new instance, read on the wire as a player sees it (no `.trace state`: 1181dev on i2 has no trace). Every object and unit
# of the instance is sent at the entry (i2-20261031-221746: the doors at +1 s after the `.go`), and its first look says its
# state. Weaker than `fresh` (nothing in the instance was killed): a trash kill is not seen. a card names only
# the keys its own subject depends on (one_card's `fresh`); the unbind's answer is every card's premise of a new instance.
NEW_INSTANCE = {
    "factory": ("go+ 13965 state 1 at -191.4 -457.4 [%s]" % G_FACTORY, "the Factory Door is shut (Rhahk'Zor's death has not opened it)"),
    "sneed": ("go+ 17153 state 1 at -290.3 -537.0 [%s]" % G_SNEED, "Sneed's Heavy Door is shut"),
    "gilnid": ("go+ 17153 state 1 at -168.5 -579.9 [%s]" % G_GILNID, "Gilnid's Heavy Door is shut"),
    "iron": ("go+ 16397 state 1 at -100.5 -668.8 [%s]" % G_IRON, "the Iron Clad Door is shut (the cannon has not been fired)"),
    "rhahk": ("seen 644 hp 5357/5357 ", "Rhahk'Zor stands at full health"),
}


def new_instance(after, keys, within=20):
    """The premises in place of `fresh`: the instance's first look on the wire after the entry mark, the keys asked only."""
    return [E(NEW_INSTANCE[k][0], after=after, within=within, mn=1, premise=True,
              quote="a new instance: %s at the entry; otherwise cannot judge" % NEW_INSTANCE[k][1]) for k in keys]


def stage(letter):
    """dm-smite's lead-in (only powder -> cannon -> Smite fight): the powder looted as a player
    loots it, the run to the cannon and its shot. The powder (P6), the blown door (I3, I10) and the alarms (I4/I5) are
    dm-gunpowder's and dm-ironclad's to judge: here they are played and waited for, and Setup's one premise is that the
    shot raised Smite's alarm (the trigger of the fight that follows)."""
    if letter == "D":
        return (powder_run("the port passes the shut boss doors (no walk-in, no boss of the route killed)", "rp")
                + face_view("cannon", "a few steps back from the cannon, the cannon and the Iron Clad Door ahead")
                + [mark("rd"), click(26205),
                   wait_for("chat", "Repel the invaders", 25, after="rd"), w(1)])
    raise ValueError(letter)


def route(stages):
    out = []
    for letter in stages:
        out += stage(letter)
    return out


def route_text(stages):
    names = {"D": "the powder, the run to the cannon and its shot"}
    return "; ".join(names[s] for s in stages)


# ---------------------------------------------------------------- the setup (control) step
def setup_step(world, stages="", read="plain", boss=None, fresh=()):
    """Setup, a control step: out of the instance and unbound, a new instance at its entrance, dm-smite's lead-in (`stages`
    "D": the powder and the cannon, played), then the world read. `fresh`: the NEW_INSTANCE keys the card's subject needs.
      read "smite"  : .npc aiinfo at Mr. Smite after the lead-in (ai class), on the deck spot the fight starts from
      read "plain"  : nothing more: the card's own steps port to their place (no read the subject does not need)
      read "boss"   : (guid, entry, name, premise_ai) of a single card: straight to the boss, his own `.npc aiinfo`
      read "chest"  : nothing here; the chest card enters the instance itself, as a player
    """
    acts = [mark("s0"),
            say(".gm on"), w(1),
            say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    acts += [say(STORM, "FALLBACK, setup: out of the instance"), w(6),
             until("return not IsInInstance() and GetZoneText() == 'Stormwind City'", every=1, mx=30, mk="out"),
             say(".instance unbind 36", "from outside: the next entry is a new instance"),
             wait_for("chat", "instances unbound: ", 10)]
    checks = []
    text = "a new Deadmines instance"
    if read == "chest":
        acts += [mark("ai", "the `lab` precondition's window: Deadmines has no knob boss, no lab line may come")]
        checks += [E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
                     quote="the unbind answered from outside the instance: the chest step's entry is a new instance; "
                           "otherwise the card cannot judge")]
        return Step("Setup", "out of the instance and unbound: the next entry (the chest step's) is a new instance", acts, checks, control=True)
    checks.append(E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
                    quote="the unbind answered from outside the instance: the entry below is a new instance; otherwise the "
                          "card cannot judge"))
    text += " (the unbind answered from outside)"
    direct = (read == "boss" and not stages)  # a single card goes straight to its boss
    if direct:
        acts += [mark("in")]
    else:
        acts += [mark("in"), say(ENTRANCE, "FALLBACK, setup: the instance entrance; from here the card ports to its place "
                                           "(no walk-in)"), w(8),
                 clear_target()]
        text += ", One at its entrance"
        if stages:
            text += ", then %s, played as a player does (the owner’s lead-in for this card)" % route_text(stages)
    if fresh:
        checks += new_instance("in", fresh)
        text += "; the wire's first look at the instance proves what this card's subject needs of a new instance: %s" % (
            "; ".join(NEW_INSTANCE[k][1] for k in fresh))
    if read == "plain":
        acts += [mark("ai", "the `lab` precondition's window: Deadmines has no knob boss, no lab line may come")]
    acts += route(stages)
    if "D" in stages:
        checks.append(E("Repel the invaders", "chat", after="rd", within=30, mn=1, premise=True,
                        quote="the cannon was fired and Mr. Smite raised his alarm: the fight below follows the powder and the "
                              "cannon (the owner’s shape); the powder, the door and the alarms themselves are "
                              "dm-gunpowder's and dm-ironclad's to judge; otherwise the card cannot judge"))
    if read == "smite":
        acts += [say(".gm on"), w(1),
                 #: the read needs only Smite as the
                 # target, and the deck spot of the fight's first step sees him 42 yd off (its pick and aim work from there),
                 # so One is ported once, to the spot the fight starts from, not to Smite and then down to the deck.
                 say(".go xyz 5.7 -766.5 10.8 36", "FALLBACK, setup: the deck spot 42 yd from Mr. Smite"), w(8),
                 lua("ClearTarget() TargetByName('Mr. Smite', true) return 'target='..tostring(UnitName('target'))",
                     "a GM pick, used by dot-commands only"), w(1),
                 mark("ai"), say(".npc aiinfo"), w(2),
                 shot("aiinfo"),
                 clear_target()]
        checks += [E("AIName:", "chat", after="ai", within=3, mn=1, premise=True,
                     quote=".npc aiinfo answered for Mr. Smite; otherwise the world cannot be judged")]
        if world == "both":
            checks += [E("mod_deadmines", "chat", after="ai", within=3, mn=1, any_=["CreatureEventAI"], premise=True,
                         quote="Mr. Smite runs on the module's class (a C++ world) or on EventAI (a rows world): the line names "
                               "the mode this run played; neither, and the world cannot be judged")]
        text += "; .npc aiinfo at Mr. Smite proves which mode this is (rows: EventAI, C++: mod_deadmines)"
    elif read == "boss":
        guid, entry, name, premise_ai = boss
        acts += [say(".gm on"), w(1)] if not direct else []
        acts += [say(".go creature %d" % guid, "FALLBACK, setup: %s" % (
                     "into Deadmines at %s" % name if direct else "%s" % name)), w(8),
                 lua("ClearTarget() TargetByName('%s', true) return 'target='..tostring(UnitName('target'))" % esc(name),
                     "a GM pick, used by dot-commands only"), w(1),
                 mark("ai"), say(".npc aiinfo"), w(2),
                 shot("aiinfo"),
                 clear_target()]
        checks += [E("AIName:", "chat", after="ai", within=3, mn=1, premise=True,
                     quote=".npc aiinfo answered for %s; otherwise the world cannot be judged" % name)]
        if premise_ai:
            checks.append(E("CreatureEventAI", "chat", after="ai", within=3, mn=1, premise=True,
                            quote="%s runs on EventAI (the same rows on both worlds); otherwise cannot judge" % name))
        else:
            checks.append(F("CreatureEventAI", "chat", after="ai", within=3, premise=True,
                            quote="%s has no EventAI script (ai_name empty); otherwise cannot judge" % name))
        text += "; .npc aiinfo proves %s's AI" % name
    return Step("Setup", text, acts, checks, control=True)


def finish(world, steps, stages="", read="plain", boss=None, fresh=()):
    """Setup step first; every later step starts with a mark; the world-wide console clauses per step."""
    out = [setup_step(world, stages, read, boss, fresh)]
    i = 0
    for st in steps:
        i += 1
        mk = "s%d" % i
        own = bool(st.actions)
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks)
        # A step with no actions of its own (a step read on Setup's lines, as dm-smite's Iron Clad alarm was) has no span: from its mark to
        # its end is no window (i3-20261101-084100: "nelze posoudit"), and lint refuses a console clause on Setup's
        # marks. Its lines are Setup's, which has none; the next step's clauses run from its own mark.
        if not own:
            out.append(st)
            continue
        st.checks.append(FERR(mk))
        out.append(st)
    return out


# ---------------------------------------------------------------- the card table
CARDS = []


def one_card(base, group, title, make_steps, est, covers, rows_gap=None, setup=None, header=None, stages="", read="plain",
             fresh=()):
    """ONE card `base` for both modes: the lab runs it on a C++ world and on a rows world, same file.
    `fresh`: the NEW_INSTANCE keys its subject depends on; `stages` "D" is dm-smite's lead-in only."""
    # No key that needs `.trace state` (1181dev on i1/i2 has none): `lab = false` is judged on the chat after the mark `ai`;
    # the mode (module on/off, Smite's AI class) and the new instance are Setup reads on the chat, console and wire.
    body = make_steps("both")
    c = Card(base, group, "%s [C++ and rows, one card]" % title, finish("both", body, stages, read, fresh=fresh),
             est + sum(ROUTE_EST[s] for s in stages), covers, "both", rows_gap=rows_gap or [], setup=setup,
             header=header, preconditions={"lab": False})
    CARDS.append(c)


COV_SMITE = ["modules/mod-deadmines/src/boss_mr_smite.cpp", "sql/d6/deadmines_as_rows.sql",
             "sql:world.creature_ai_events:64601-64607", "sql:world.generic_scripts:16777201-16777202"]
COV_DM = ["modules/mod-deadmines/src/deadmines.cpp", "modules/mod-deadmines/src/instance_deadmines.cpp",
          "sql/d6/deadmines_as_rows.sql"]


# ================================================================ 1. Mr. Smite (S1-S21)
def smite_steps(world):
    # One stands at the deck spot (y3-smite's), where the setup's read left him as a GM.
    a = [say(".gm off"), w(1), say(".gm visible on"), w(1)]
    # The hold goes on after the pull: the GM's hit starts One's swing 40 yd from Smite, and that refusal is the pull's
    # only while no hold is on yet (the judge's GM-pull exemption, B245; i3-20261101-001745 failed on it).
    # S2 from the deck: Smite stands 42 yd off on the ship. No nearer spot is free of trash: a stealthed Defias Blackguard
    # (636) stands on the straight line to him 14 yd ahead (i3-20261101-015736 `seen 636 ... at -4.0 -777.1`), and a pull
    # of his pack is a pull of Smite. So the far shot is aimed (Smite in the middle, not at the frame's top edge), the sword
    # is read on the wire (`latest` items line at the pull), and a second shot is taken as he reaches One after the pull.
    a += [pick("Mr. Smite"), A({"aim": "target"}, "the camera framed on Smite 42 yd up on the deck"), shot("sword"),
          mark("p0"), say(".damage 100", "FALLBACK: the pull is a GM hit; he comes to One"), w(1),
          pick("Mr. Smite"), say(".damage 100", "FALLBACK"),
          wait_for("wire", "attack start by 646 on player", 10, after="p0"),
          A({"melee": True}, "FALLBACK: a wait_for cannot face; the player holds melee through the long waits across the weapon changes (let go before the kill)"),
          say(".gps", "FALLBACK, a GM read: its reply lands in chat inside S3's window, so the silence there is read, not assumed"), w(2)]
    # Smite's pack joins at the pull (i3-20261101-052256: two Defias Blackguards 636 with him, a Pirate 657, a
    # Squallshaper 1732 and a pet 3450 1.5 s later) and stands between the camera behind One and Smite in every frame of
    # S2/S8-S10. They die first; Smite keeps One, only his hits and the weapon changes are asked of him.
    a += kill_fight("Mr. Smite", "Smite's pack dies, the frames show him")
    a += [pick("Mr. Smite"), A({"face": "target"}), w(1),
          wait_for("wire", "melee by 646 on player", 10, after="p0"),
          A({"aim": "target"}, "his first swing: he stands at One with the spawn's sword, the whole model framed"), shot("sword-near")]
    a += kill_fight("Mr. Smite", "a late add dies before the chest, the kneel shows him", adds=2) + [pick("Mr. Smite")]
    # One's swing stops before each Stomp. With the hold on, One ran after Smite to his chest, toward the
    # bridge (the owner, w1 slot 15), and a swing pressed under the Stomp's stun came back at the stun's end facing
    # the way One had run: "swing refused: facing" (w1-20261101-083616 08:39:31.319, the tick of `aura- player 6432`,
    # Smite back with the hammer behind One). One now stays where the port put him; GM hits take Smite's health down.
    a += [A({"melee": False}, "One's swing stops before the first Stomp: One stays where he stands while Smite walks to his chest")]
    a += hp_to("Mr. Smite", 64, "h66", "p66", no_swing=True)
    # S8-S10 on the wire's equipment lines, not on fixed waits (i3-20261101-015736, i2-20261101-013035, w1-20261101-011952:
    # the old `w(4)` + `w(2)` put the kneel shot 1.7-2.2 s after the axes line, so the kneel and axes frames were one).
    # `items 646 0 0 0` is his arrival at the chest: the C++'s SplineFinished does LoadEquipment(0), the unarmed sheath and
    # UNIT_STAND_STATE_KNEEL in one tick (boss_mr_smite.cpp:134-145), the rows the same generic step (SHEET S9). The kneel
    # lasts until `items 646 7427 7427 0` (+3 s, PhaseEquipProcess stands him up with the axes); the aim's own read of his
    # model at the kneel shot is `sequence 114` (AnimationData KneelStart; 115 KneelLoop after it) on i2 (C++) and i3/w1
    # (rows): i2-20261101-052257, i3-20261101-052256, w1-20261101-052354 -- S9's clause. He is back with the axes drawn at
    # the second `attack start` (PhaseEquipEnd: sheath melee, AttackStart). The chest and the kneel are aimed from 15 yd
    # behind One: on w1 the 9 yd camera had One and the Blackguards at One between it and the kneeling Smite.
    a += [wait_for("wire", "items 646 0 0 0 ", 20, after="h66"),
          A({"aim": "target", "zoom": 15}, "at the chest, unarmed: the chest beside him"), shot("chest"),
          w(1, "KneelStart plays out; he kneels until the axes line, 3 s after the unarmed one"),
          mark("kneel-aim", "S9's window: the kneel shot's own aim reads his model's sequence"),
          A({"aim": "target", "zoom": 15}), shot("kneel"),
          wait_for("wire", "items 646 7427 7427 ", 10, after="h66"),
          wait_for("wire", "attack start by 646 on player", 20, after="p66"),
          A({"aim": "target"}, "back at One, the axes drawn"), shot("axes"),
          pick("Mr. Smite"), A({"melee": True}, "he is back at One: the hold faces him again for the axes' fight"),
          A({"face": "target"}), w(1),
          wait_for("wire", "start 3391 by 646", 10, after="p66")]
    a += [A({"melee": False}, "One's swing stops before the second Stomp: no chase to the chest, no swing back at the stun's end")]
    a += hp_to("Mr. Smite", 31, "h33", "p33", no_swing=True)
    # One stops swinging at 31 %: his last third must outlive both Slams (S15, 9 s and 11 s into the hammer fight). With
    # One's melee on, i2-20261101-065433 brought him to the hammer at 855 hp and killed him 16.5 s in, before the second
    # Slam (i3-20261101-065431: 1307 hp, both). Smite still fights One; only the killing blow is the GM's. The stop waits
    # for the second Stomp's stun (6432 on One, 10 s) to end: pressed under it, the server sent no stop and the swing came
    # back with the stun's end (i3-20261101-070321: stun 07:07:47.864-57.807, the stop at 07:07:49.320; w1-20261101-070419).
    # Since the stop comes before the Stomp (above), so nothing is pressed under the stun; the premise's
    # window still opens once the stun is over.
    a += [w(4), A({"aim": "target"}), shot("chest-2"),
          wait_for("wire", "aura- player 6432", 15, after="h33"),
          mark("m31", "from here One does not swing: the premise below"),
          wait_for("wire", "attack start by 646 on player", 20, after="p33"), shot("hammer"),
          pick("Mr. Smite"), A({"face": "target"}), w(1),
          wait_for("wire", "start 6435 by 646", 20, after="p33"), w(12)]
    a += kill("Mr. Smite", 646, "kl")
    anchor_attack = "attack start by 646 on player"
    chk = [
        F("Repel the invaders", "chat", after="p0", anchor=anchor_attack, within=4,
          quote="S3/D1: no aggro yell (the C++ is silent, smite:82-107); the old rows' 64601 yelled text 1149 here (a chat reply, .gps, lands in this window)"),
        E("start 6432 by 646", after="h66", within=70, mn=1, quote="S4: Smite Stomp when he is under 66 %"),
        E("You land lubbers are tougher", "chat", after="h66", anchor="start 6432 by 646", within=3,
          quote="S5: the line 1344 with the first Stomp"),
        E("aura- 646 6433", after="h66", anchor="start 6432 by 646", within=3,
          quote="S6: Nimble Reflexes removed with the first Stomp"),
        E("attack stop by 646", after="h66", anchor="start 6432 by 646", within=3,
          quote="S7: he leaves the fight for the weapon change"),
        F(anchor_attack, after="h66", anchor="start 6432 by 646", within=5,
          quote="S11: not back in the fight inside 5 s of the Stomp (the weapon change takes longer)"),
        E(anchor_attack, after="h66", anchor="start 6432 by 646", plus=5, within=10, mn=1,
          quote="S11: back in the fight 5-15 s after the Stomp (C++ 2.5 s + walk + 3 s + 1 s; rows follow the same chain)"),
        E("start 3391 by 646", after="p66", anchor=anchor_attack, within=5, mn=1,
          quote="S12: Thrash within 5 s of the axes' fight (C++ exactly 4 s)"),
        E("start 6432 by 646", after="h33", within=40, mn=1, quote="S13: the second Smite Stomp when he is under 33 %"),
        E("D'ah! Now you're making me angry!", "chat", after="h33", anchor="start 6432 by 646", within=3,
          quote="S13: the line 1345 with the second Stomp"),
        E("items 646 19766 ", after="h33", anchor="start 6432 by 646", within=16, mn=1,
          quote="S14: the hammer (item 10756, display 19766) in his hand within 16 s of the second Stomp (C++ arrival + 3 s)"),
        E("start 6436 by 646", after="h33", anchor="start 6432 by 646", within=16, mn=1,
          quote="S14: Smite's Hammer 6436 cast with the hammer (+50 physical damage done, -51 % attack speed); "
                "he stands before the cast in the module and the rows since the D19 fix; a passive aura with no visual has no "
                "client slot, so its cast start is the wire's proof"),
        E(anchor_attack, after="h33", anchor="start 6432 by 646", plus=5, within=14, mn=1,
          quote="S14: back in the fight with the hammer"),
        E("start 6435 by 646", after="p33", anchor=anchor_attack, within=24, mn=2,
          quote="S15: Smite Slam, the first 9 s and the second 11 s after the hammer fight begins"),
        E("hp- 646 0/", after="kl", within=10, mn=1, quote="S21: Mr. Smite dies"),
        F("melee by player on 646", after="m31", before="kl", premise=True,
          quote="One does not swing from the stop at 31 % to the GM's kill: S15's two Slams are his own, not luck in One's "
                "damage (i2-20261101-065433 died before the second)"),
        dict(E("items 646 7420 0 0 ", before="p0",
               quote="S2: his own sword (2179, display 7420) is what he holds at the pull: the last items line of 646 "
                     "before it, the spawn's (the deck shot is 42 yd off)"), latest="items 646 "),
        EYES("sword", "S2: his own sword in hand, standing, before the pull"),
        EYES("sword-near", "S2 is wire-judged (the items clause above); this is its picture: his own sword in hand, standing, as he "
                           "reaches One after the pull (no weapon change before the first Stomp)"),
        dict(E("items 646 0 0 0 ", before="chest",
               quote="S8: at the weapon chest 144111 after the first Stomp -- the unarmed change comes only on his arrival at "
                     "the chest's contact point (boss_mr_smite.cpp:134-167, the rows' GEN_TO_CHEST point 0); wire-judged"),
             latest="items 646 "),
        EYES("chest", "S8 is wire-judged (the arrival clause above); the picture: Smite at the weapon chest, which stands on the "
                      "line from One, so One may hide part of him"),
        dict(E("items 646 0 0 0 ", before="kneel",
               quote="S9: empty hands at the kneel shot (the unarmed change's items line; the kneel itself has no wire line)"),
             latest="items 646 "),
        E("sequence 114", "trt", after="kneel-aim", within=2, mn=1, any_=["sequence 115"],
          quote="S9: kneeling at the kneel shot -- the shot's own aim reads his model playing KneelStart (114) or "
                "KneelLoop (115), the stand state's animation; S9 is trt.log-judged by this clause and the empty-hands "
                "one. Anchored on a mark before that aim: the shot's mark is stamped before its aim's line "
                "(w1-20261101-070419: mark 16.226, aim 16.227043), so the last aim before the shot was the one 1 s earlier"),
        EYES("kneel", "S9 is trt.log-judged (sequence 114/115 and `items 646 0 0 0` above): every camera verb (aim, watch, "
                      "face) stands behind One on the line to Smite, so One may hide the kneel; no side camera for the pilot "
                      ""),
        dict(E("items 646 7427 7427 ", before="axes",
               quote="S10: an axe (2183, display 7427) in each hand at the axes shot"), latest="items 646 "),
        EYES("axes", "S10: an axe in each hand when he is back"),
        EYES("hammer", "S14: the hammer in hand when he is back the second time"),
    ]
    return [Step("Fight",
                 "from the deck: the pull, the Stomp at 66 % (line 1344, Nimble Reflexes off, attack stop), the walk to the chest and the axes, Thrash, the Stomp at 33 % (line 1345), the hammer, Smite Slam, the kill",
                 a, chk)]


# (only powder -> cannon -> fight): the powder, the cannon, the fight; no Rhahk'Zor,
# Shredder/Sneed or Gilnid, no door judged. Setup's premises: the Iron Clad Door shut at the entry (the cannon has a door to
# blow) and Smite's alarm after the shot; the alarm's once-ness (the old `alarm_once` step) is dm-ironclad's I4/I5 `max = 1`.
one_card("dm-smite", "Mr-Smite", "Deadmines: Mr. Smite, the whole fight (S1-S21)", smite_steps, 230, COV_SMITE,
     stages="D", read="smite", fresh=("iron",),
     rows_gap=["S3 / D1: the old rows' event 64601 ran script 16777201 TALK 1149 at aggro; the C++ says nothing at aggro "
               "(boss_mr_smite.cpp:82-107). The package dm-pilot-rows drops 64601 and rebuilds Smite's rules (D1-D7)."])


# ================================================================ ONE CARD PER MECHANIC
# The owner (2026-11-01, after A72's one-pass card dm-smitem): in place of a pair `x` / `xc`, one card
# the lab runs twice, on a C++ world (module loaded) and on a rows world (module not loaded); i3-20261101-084100 played
# A72's two passes green on one rows world. deadmines_as_rows.sql keeps the C++ script names, so a C++ world may carry it
# and no clean / restore SQL runs. What the as_rows state adds under the module (read 2026-11-01, core a26fddbb4):
#  - the cannon's data2 3600101: GOHello_go_defias_cannon returns false, so its event runs after the C++ -- the C++ has
#    already blown the Iron Clad Door (UseDoorOrButton in SetData), so the event's first step (command 32, condition
#    3600102 "the door closed") ends it: no second blow, no second alarm. dm-ironclad measures it (I4/I5 `max = 1`).
#  - the gunpowder's gameobject_scripts 26203: GOHello_go_defias_gunpowder returns true, GameObject::Use stops there.
#  - the lever's step 26206 condition 3600102: the C++ GOHello blocks the use while the door is open, the condition the same.
#  - the doors' gameobject_requirement rows: the C++ asks the same (the boss dead).


# ================================================================ 2. Gunpowder (P1-P5)
OVERSEER_AT = "at -131.3 -591.2 auras"  # the first look of a unit summoned at the gunpowder's point (-131.29, -591.24)
# The second leg of his walk (dm:76-90: MovePoint -128.93 -616.49, then -115.26 -617.40, SetHomePosition): the wire's
# `move 634 walk|run to -115.3 -617.4` as he leaves the ramp's foot (C++ i2-20261101-014931: summon +10.3 s, a 5.5 s walk;
# rows i3-20261101-015343 / w1-20261101-015435: +3.2 s, a 1.7 s run). The fixed +3/+17 s shots missed him: at +3 he was
# up the ramp, out of sight, and the C++'s +17 s came 1 s before he arrived.
OVERSEER_LEG2 = "to -115.3 -617.4"
# P7: the C++ summons him with no attack target and walks him (dm:63-82, no AttackStart; i2-20261101-054554:
# `move 634 walk` both legs, no target line). The rows' summon once had dataint3 0 = attack the player (i3-20261101-054242:
# `attack start by 634 on player` at the summon, `target 634 -> player`, both legs `run`), fixed in trt 2cbb5613 / d6
# 7d910fe13. Each leg's wire line says walk or run; the window ends at his arrival shot, before the kill's own attack start.
OVERSEER_WALK1 = "move 634 walk to -128.9 -616.5"
OVERSEER_WALK2 = "move 634 walk to -115.3 -617.4"
# He is at the powder point: within 10 yd of One at the powder chest (the point is 8.9 yd from it, the ramp's foot 22.5 yd).
OVERSEER_NEAR = ("if UnitName('target') ~= 'Defias Overseer' then TargetByName('Defias Overseer', true) end "
                 "return CheckInteractDistance('target', 3) ~= nil")


def gunpowder_steps(world):
    a = goto_object(26203, "at the powder chest")
    a += clear_near("the trash at the chest dies first: a fight interrupts the Opening (the C++'s summon runs on the Opening)")
    a += [mark("c1"), click(26203),
          until(LOOT_OPEN, every=1, mx=12, mk="loot1"), shot("loot"),
          lua("CloseLoot() return 'loot closed'", "the first look leaves the powder in the chest: it is taken after the Overseer"),
          wait_for("wire", OVERSEER_LEG2, 25, after="c1"),
          pick("Defias Overseer"), A({"aim": "target"}), shot("overseer-walk"),
          until(OVERSEER_NEAR, every=0.5, mx=24, mk="at_powder"), A({"aim": "target"}), shot("overseer-at-powder")]
    a += kill("Defias Overseer", 634, "ko")
    # Out of combat before the loot (the owner saw the loot tried with trash still on One, the bag empty).
    a += clear_near("the Overseer's fight ends before the loot: a player in combat loots nothing")
    a += [mark("c2"), click(26203),
          until(LOOT_OPEN, every=1, mx=12, mk="loot2"), shot("second-click"),
          lua("CloseLoot() return 'loot closed'", "the second click's window is seen; the take is the player's loot below")]
    a += loot_powder("c3")
    a += [lua("OpenAllBags() return 'bags open'"), w(1), shot("powder-bag"),
          lua("CloseAllBags() return 'bags closed'")]
    chk = [
        E(OVERSEER_AT, after="c1", within=10, mn=1, mx=1,
          quote="P1: one Defias Overseer appears at the click's Opening (5 s), at the gunpowder's summon point (-131.29 -591.24), not any other 634 of the instance"),
        E(OVERSEER_LEG2, after="c1", within=25, mn=1,
          quote="P2: the Overseer goes on from the ramp's foot to the powder point -115.26 -617.40 (dm:76-90): the second leg of his walk"),
        E(OVERSEER_WALK1, after="c1", within=25, mn=1,
          quote="P7: he walks down the ramp (the C++'s MovePoint out of combat), not a run at the player"),
        E(OVERSEER_WALK2, after="c1", within=25, mn=1,
          quote="P7: he walks on to the powder point, not a run"),
        F("target 634 -> player", after="c1", before="overseer-at-powder",
          quote="P7: he does not take the player as his target on the way (the C++'s summon has no AttackStart)"),
        F("attack start by 634 on player", after="c1", before="overseer-at-powder",
          quote="P7: he does not attack the player before he is at the powder (rows' dataint3 -1, as the C++)"),
        EYES("overseer-walk", "P2: the Overseer walking from the ramp's foot toward the powder (the shot as the wire sends his second leg)"),
        EYES("overseer-at-powder", "P2: the Overseer at the powder point, 9 yd from the powder chest at One's feet"),
        EYES("loot", "P4/D17: a loot window opens on the click (the core opens it in both modes, SpellEffects.cpp:1907-1941)"),
        E("hp- 634 0/", after="ko", within=10, mn=1, quote="premise of P3: the first Overseer is dead before the second click",
          premise=True),
        F(OVERSEER_AT, after="c2", within=12,
          quote="P3/D15: a second click brings no second Overseer at the summon point (the C++ blocks it for the instance; the Opening takes 5 s)"),
        E("powder got=1", "lua", after="c3", within=25, mn=1,
          quote="P6: the player loots the Defias Gunpowder (5397, the chest's loot 17155 at 100 %) and it is in the bag"),
        EYES("second-click", "P6: the loot window of the second click shows the Defias Gunpowder"),
        EYES("powder-bag", "P6: the Defias Gunpowder in the open bags"),
    ]
    return [Step("Click", "click the powder chest: one Overseer, shots of his walk; kill him; click again: none comes, and the powder is looted into the bag", a, chk)]


one_card("dm-gunpowder", "_events", "Deadmines: Defias Gunpowder (P1-P4, P6)", gunpowder_steps, 125, COV_DM,
     rows_gap=["P3 / D15: the C++ (deadmines.cpp:56-74) blocks every later click for the instance; the old rows blocked only while "
               "the first Overseer lived. The package dm-pilot-rows: gameobject_use_generic_script 17155 -> generic 3600102 (slot 11)."])


# ================================================================ 3. Iron Clad Door: cannon first (I3-I5, I7, I2, I10)
def ironclad_steps(world):
    a = powder_run("the powder for the cannon", "p1")
    a += face_view("cannon", "a few steps back from the cannon, the cannon and the Iron Clad Door ahead")
    # The client draws the blown model a moment after the wire line: on i3-20261101-014929 the shot 37 ms after
    # `go~ 16397 state 1 -> 2` still had both leaves in the arch (the Fire Cannon bar up); i2/w1 at 127/154 ms had it open.
    a += [mark("u1"), click(26205),
          wait_for("wire", "go~ 16397 state 1 -> 2 [%s]" % G_IRON, 8, after="u1"),
          w(1, "the blown model drawn after the wire line (the shot's anchor is the line above)"), shot_off("door-blown"),
          wait_for("chat", "Repel the invaders", 25, after="u1")]
    a += give_powder("a second powder, so that the second use reaches the server and the C++ guard (I7) is what stops it")
    a += [mark("u2"), click(26205), w(3),
          say(".gps", "FALLBACK, a GM read: its reply lands in chat inside I7's window, so the silence there is read, not assumed"), w(6)]
    a += goto_object(26206, "at the lever (the cannon has blown the door; the lever is on the ship side)")
    # The click from where `.go object` leaves One (the view spot is behind the lever's plate: no line of sight for a use,
    # dm-ironlever), then a player's walk back to that card's viewpoint, the lever and the door ahead: the `.go` spot left
    # the camera on the cave wall (i3-20261101-014929, w1-20261101-015100, i2-20261101-012120). No line marks a lever that
    # moves nothing, so the shot is at the end of I2's 5 s window from the click.
    a += [mark("l1"), click(26206)]
    a += face_view("lever", "a few steps back from the lever, the lever and the blown Iron Clad Door ahead")
    a += [w(3, "to the end of I2's 5 s window from the click"), shot_off("lever-after")]
    blown = "go~ 16397 state 1 -> 2 [%s]" % G_IRON
    chk = [
        powder_got("p1"),
        E(blown, after="u1", within=6, mn=1, quote="I3: the cannon blows the Iron Clad Door (state 2), the powder's Fire Cannon cast (~2 s) after the click"),
        E("out that noise", "chat", after="u1", anchor=blown, within=5, mn=1, mx=1,
          quote="I4: alarm 1 by Mr. Smite 3 s after the cannon (common words of -1036000 and 1148)"),
        E("Repel the invaders", "chat", after="u1", anchor="out that noise", anchor_log="chat", plus=13, within=6, mn=1, mx=1,
          quote="I5: alarm 2 by Mr. Smite 13-19 s after alarm 1 (15 s in the C++ inst:297 and the rows 3 s -> 18 s; a busy shared world ran it 2.5 s late, w1-20261101-095343)"),
        EYES("door-blown", "I10: the door's blown look"),
        F("[%s]" % G_IRON, after="u2", within=6, quote="I7: a second cannon use moves nothing (no wire line of the Iron Clad Door)"),
        F("out that noise", "chat", after="u2", within=8,
          quote="I7: a second cannon use raises no second alarm (a chat reply, .gps, lands in this window)"),
        F("[%s]" % G_IRON, after="l1", within=5, quote="I2: the lever does not move the blown door"),
        F("go~ 101833", after="l1", within=5,
          quote="I2/D10: the lever itself does not toggle (the C++ lever script returns true, dm:30-40)"),
        EYES("lever-after", "I2: the lever and the door as they stand"),
    ]
    return [Step("Cannon, then lever",
                 "use the cannon: the door is blown, Mr. Smite raises two alarms; use it again: nothing; then the lever: nothing moves",
                 a, chk)]


one_card("dm-ironclad", "_events", "Deadmines: Iron Clad Door, the cannon first (I2-I5, I7, I10)", ironclad_steps, 125, COV_DM,
     fresh=("iron",),
     rows_gap=["I2 / D10: the C++ go_door_lever_dm returns true (deadmines.cpp:30-40) and nothing toggles; the old rows' button toggled "
               "(GameObject.cpp:1502-1513). The package dm-pilot-rows: gameobject_use_generic_script on the lever (101833)."])


# ================================================================ 4. Iron Clad Door: lever first (I1, I6)
# The lever (-96.9 -670.6) is on the ship side of the shut Iron Clad Door: no walk reaches it while the door is shut, so the
# setup is a marked GM teleport (the owner kept the pair, 2026-11-01). The measured steps stay the player's
# click and the door's state change; the cannon after it is reached through the open door's side by the same marked teleport.
def ironlever_steps(world):
    door_open = "go~ 16397 state 1 -> 0 [%s]" % G_IRON
    a = goto_object(26206, "at the lever, past the shut Iron Clad Door: no walk reaches it (the owner kept the card)")
    # The click comes from where `.go object` leaves One: the core's use of a lever model (display 295) needs line of
    # sight (GameObject.cpp, BUTTON), and the view spot is behind the lever's plate (i2-20261031-235933: no flip, no
    # door). The door stays open 300 s (gameobject_scripts 26206), so the shot after the walk still shows it.
    a += [mark("l1"), click(26206),
          wait_for("wire", door_open, 8, after="l1")]
    a += face_view("lever", "a few steps back from the lever, the Iron Clad Door ahead")
    a += [shot_off("door-open"), w(2)]
    a += powder_run("the powder for the cannon (the door is open now)", "p1")
    a += face_view("cannon", "a few steps back from the cannon, the cannon and the open Iron Clad Door ahead")
    a += [mark("u1"), click(26205), w(1),
          wait_for("chat", "Repel the invaders", 25, after="u1")]
    chk = [
        E(door_open, after="l1", within=5, mn=1, quote="I1: the lever opens the closed Iron Clad Door (state 1 -> 0)"),
        EYES("door-open", "I1: the Iron Clad Door open, seen from the lever"),
        powder_got("p1"),
        E("out that noise", "chat", after="u1", within=10, mn=1, mx=1,
          quote="I6/D9: the cannon after the lever still raises alarm 1 (inst:176-194 has no break; the Fire Cannon cast ~2 s, then 3 s)"),
        E("Repel the invaders", "chat", after="u1", anchor="out that noise", anchor_log="chat", plus=13, within=6, mn=1, mx=1,
          quote="I6/D9: and alarm 2, 13-19 s after alarm 1 (15 s in the C++ inst:297 and the rows 3 s -> 18 s; a busy shared world ran it 2.5 s late, w1-20261101-095343)"),
    ]
    return [Step("Lever, then cannon",
                 "use the lever: the door opens; then the cannon: the C++ still raises both alarms",
                 a, chk)]


one_card("dm-ironlever", "_events", "Deadmines: Iron Clad Door, the lever first (I1, I6)", ironlever_steps, 105, COV_DM,
     fresh=("iron",),
     rows_gap=["I6 / D9: the old rows' event 3600101 stopped at its first step unless the door was READY, so no alarm came after "
               "the lever; the C++ sets the alarm timer anyway (instance_deadmines.cpp:176-194). The package dm-pilot-rows: event_scripts 3600101."])

# ================================================================ 5. Boss doors (R3-R5, N5-N8, G3-G5)
def door_open(entry, guid):
    return "go~ %d state 1 -> 0 [%s]" % (entry, guid)


# A door's own entry, wire guid and name, by the VIEW key of its boss's side.
DOOR = {
    "factory": (30533, 13965, G_FACTORY, "the Factory Door (30533)"),
    "sneed": (26185, 17153, G_SNEED, "Sneed's Heavy Door (26185)"),
    "gilnid": (26182, 17153, G_GILNID, "Gilnid's Heavy Door (26182)"),
}
# The open door's picture is taken 7 yd from it, on the line every world walked from the door to VIEW's far point (`.go
# object` then `walk 18-20 yd -> reached` on i2/i3/w1, 2026-11-01): the door fills the frame. Only the dead boss's side: the
# living boss stands on this line (Rhahk'Zor 9 yd from his door, Gilnid 11 yd), so the shut door is shot from VIEW.
DOOR_NEAR = {"factory": (-192.0, -450.4), "sneed": (-290.1, -530.0), "gilnid": (-174.5, -576.3)}
# Within a player's reach of Sneed's door (2.5 yd from its spawn point, on the same line): a use is dropped beyond the door's
# interact box (SpellHandler.cpp:314), and the old N6 use from VIEW (18 yd) proved nothing about the door's flag.
SNEED_DOOR_AT = (-290.2, -534.5)


def door_read(view, mk):
    """`.gobject info` of the card's own door just before its picture: the chat in the frame names this door and its state
    (N7's frame showed the setup's Factory Door read, i2-20261101-005601), and the clauses read what a picture cannot."""
    door = DOOR[view][0]
    return [mark(mk), say(".gobject info %d" % door, "a GM read beside the picture: this door's state and flags"), w(2)]


def door_read_checks(view, mk, label, state):
    door, entry, _, name = DOOR[view]
    out = [E("Entry: %d, GUID: %d" % (entry, door), "chat", after=mk, within=3, mn=1, premise=True,
             quote=".gobject info %d answered for %s; otherwise the picture's door cannot be named" % (door, name))]
    if state == "shut":
        out += [E("GO State: 1,", "chat", after=mk, within=3, mn=1,
                  quote="%s: %s is shut at the picture's moment (GO State 1)" % (label[0], name)),
                E("No Interact", "chat", after=mk, within=3, mn=1,
                  quote="%s: %s is NO_INTERACT, no cursor for a player (C++ instance_deadmines.cpp:153-154; rows "
                        "gameobject_spawn_state flags 16): what the picture cannot show" % (label[1], name))]
    else:
        out += [E("GO State: 0,", "chat", after=mk, within=3, mn=1,
                  quote="%s: %s is open at the picture's moment (GO State 0)" % (label, name))]
    return out


def door_shot(view, label):
    door = DOOR[view][0]
    return A({"shot": label, "watch": {"object": door}},
             "the camera turns to the door (watch: its bearing, beyond 4 yd), not to where One's walk left it")


def gm_walk_back(view, why):
    """The walk back to VIEW as a GM: the boss's pack stands along it and took One on the way (R4 i3-20261101-005206: an
    Overseer fight filled the frame); a GM draws no aggro, and `.gm on` ends a fight the use at the door began."""
    return ([say(".gm on", "FALLBACK, setup: a GM walks back, nothing follows; the picture is of the door, not a fight"), w(1)]
            + face_view(view, why))


def gm_off_again():
    return [say(".gm off"), w(1), say(".gm visible on"), w(1)]


def door_steps(view, label):
    door, entry, guid, name = DOOR[view]
    a = goto_object(door, "at the door")
    a += [mark("d0"),
          use(door, "FALLBACK, marked: a NO_INTERACT door drops a player's click (inst:153-154, SpellHandler.cpp:311); `use` is the GM verb"),
          w(3)]
    a += gm_walk_back(view, "back to the boss's side of the door, turned to it")
    a += door_read(view, "gs") + [door_shot(view, "door-shut")] + gm_off_again()
    return Step("Door shut", "the door is used while the boss lives: it does not move",
                a, [F(door_open(entry, guid), after="d0", within=5, quote="%s: the door stays shut while the boss lives" % label[0])]
                + door_read_checks(view, "gs", label, "shut")
                + [EYES("door-shut", "%s: %s shut, in the middle of the frame, the boss idle before it (the chat: its "
                                     ".gobject info, GO State 1, No Interact)" % (label[1], name))])


def dead_then_door(view, mk, why):
    """The kill's own picture (picking the boss turned One to him), then the open door: the owner saw the door cards end
    on the boss and never on the door his death opened. The picture waits for the wire's state change of this
    door, the boss's pack dies first (an open door behind a Watchman's or a Woodcarver's fight, R5/N8 2026-11-01), and One
    walks to 7 yd from the door."""
    door, entry, guid, name = DOOR[view]
    return ([w(1), shot_off("boss-dead"),
             wait_for("wire", door_open(entry, guid), 5, after=mk)]
            + clear_near("the boss is dead: his pack, still on One, dies before the open door's picture")
            + [A({"watch": False}, "the camera is the shot's to turn"),
               A({"walk_to": list(DOOR_NEAR[view])}, why), w(1)]
            + door_read(view, "gp") + [door_shot(view, "door-open")])


def with_door3(steps):
    """C2: Heavy Door 26183 belongs to no boss of the pilot (the C++ never opens it): nothing moves it in any step."""
    # The window closes on a mark at the step's end: a fixed `within` (90 s) held every step until it ran out, and the
    # held time was not in the card's est (i2-20261031-232210/232808 aborted on their timeout).
    for i, st in enumerate(steps, 1):
        st.actions.append(mark("e%d" % i))
        for to in ("0", "2"):
            st.checks.append(F("go~ 17153 state 1 -> %s [%s]" % (to, G_DOOR26183), after="s%d" % i, before="e%d" % i,
                               quote="the third Heavy Door (26183) is not moved by anything in this card"))
    return steps


def door_rhahk_steps(world):
    s1 = door_steps("factory", ("R3", "R4"))
    a = goto_creature(79168, "at Rhahk'Zor")
    a += face_view("factory", "north of Rhahk'Zor, so that the Factory Door is ahead")
    a += kill("Rhahk'Zor", 644, "k0")
    a += dead_then_door("factory", "k0", "7 yd from the Factory Door, past Rhahk'Zor's body")
    s2 = Step("Death opens the door", "kill Rhahk'Zor: the Factory Door opens in the same tick",
              a, [E(door_open(13965, G_FACTORY), after="k0", anchor="hp- 644 0/", within=3, mn=1,
                    quote="R5/D13: the door opens on his death (C++ instance_deadmines.cpp:104-111; rows rule 64402)")]
              + door_read_checks("factory", "gp", "R5", "open")
              + [EYES("door-open", "R5: the Factory Door (30533) open, filling the frame, no fight before it")])
    return with_door3([s1, s2])


def door_sneed_steps(world):
    s1 = door_steps("sneed", ("N5", "N7"))
    a = goto_creature(79223, "at the Shredder")
    a += face_view("sneed", "south of the Shredder, so that Sneed's door is ahead")
    a += kill("Sneed's Shredder", 642, "k1")
    a += [w(1), shot_off("shredder-dead")]
    # Sneed is on One from his eject: no `.gm on` in this window (he is a spell's summon, Eject Sneed 5141, and an evade
    # could unsummon him before step 3). One walks to the door as a player, Sneed following.
    a += [A({"watch": False}, "the camera is the shot's to turn"),
          A({"walk_to": list(SNEED_DOOR_AT)}, "a player's walk to the door, within reach of it: the use is judged by the "
                                               "door's flag, not dropped by distance"), w(0.5),
          mark("d1"),
          use(26185, "FALLBACK, marked: as above"), w(3),
          A({"walk_to": list(DOOR_NEAR["sneed"])}, "4.5 yd back from the door, Sneed still on One"), w(1)]
    a += door_read("sneed", "ge") + [door_shot("sneed", "door-eject")]
    s2 = Step("Door in the eject window", "kill the Shredder (Sneed is ejected), use the door from beside it: it stays shut until Sneed is dead",
              a, [E("hp- 642 0/", after="k1", within=10, mn=1, quote="premise of N6: the Shredder is dead", premise=True),
                  F(door_open(17153, G_SNEED), after="d1", within=5,
                    quote="N6/D11: Sneed's door is not opened between the Shredder's death and Sneed's (C++ keeps NO_INTERACT)")]
              + door_read_checks("sneed", "ge", ("N6", "N6"), "shut")
              + [EYES("door-eject", "N6: Sneed's Heavy Door (26185) still shut, filling the frame, Sneed on One "
                                    "(the chat: its .gobject info, GO State 1)")])
    b = [A({"watch": False}, "One still stands 7 yd from the door, Sneed on him")]
    b += kill("Sneed", 643, "k2")
    b += dead_then_door("sneed", "k2", "7 yd from Sneed's door")
    s3 = Step("Sneed's death opens the door", "kill Sneed: the door opens in the same tick",
              b, [E(door_open(17153, G_SNEED), after="k2", anchor="hp- 643 0/", within=3, mn=1,
                    quote="N8/D13: Sneed's door (26185) opens on Sneed's death (C++ instance_deadmines.cpp:112-119; rows rule 64301)")]
              + door_read_checks("sneed", "gp", "N8", "open")
              + [EYES("door-open", "N8: Sneed's Heavy Door (26185) open, filling the frame, no fight before it")])
    return with_door3([s1, s2, s3])


def door_gilnid_steps(world):
    s1 = door_steps("gilnid", ("G3", "G4"))
    a = goto_creature(79206, "at Gilnid")
    a += face_view("gilnid", "behind Gilnid, so that his door is ahead")
    a += kill("Gilnid", 1763, "k0")
    a += dead_then_door("gilnid", "k0", "7 yd from Gilnid's door, past his body")
    s2 = Step("Death opens the door", "kill Gilnid: Gilnid's Heavy Door opens in the same tick",
              a, [E(door_open(17153, G_GILNID), after="k0", anchor="hp- 1763 0/", within=3, mn=1,
                    quote="G5/D13: Gilnid's door (26182) opens on his death (C++ instance_deadmines.cpp:120-125; rows rule 176302)")]
              + door_read_checks("gilnid", "gp", "G5", "open")
              + [EYES("door-open", "G5: Gilnid's Heavy Door (26182) open, filling the frame, no fight before it")])
    return with_door3([s1, s2])


RULE_GAP = ("%s / D13: the C++ opens the door in OnCreatureDeath (instance_deadmines.cpp:%s). The lab worlds had no death rule %s; the "
            "package dm-pilot-rows adds it (00_doors_first.sql: JUST_DIED -> OPEN_DOOR %d) and makes the doors NO_INTERACT in rows mode "
            "(gameobject_spawn_state, D11/D12).")
one_card("dm-door-rhahk", "_events", "Deadmines: Factory Door, shut until Rhahk'Zor dies (R3-R5)", door_rhahk_steps, 90, COV_DM,
     fresh=("factory", "rhahk"),
     rows_gap=[RULE_GAP % ("R5", "104-111", "64402", 30533)])
one_card("dm-door-sneed", "_events", "Deadmines: Sneed's Heavy Door, shut until Sneed dies (N5-N8)", door_sneed_steps, 120, COV_DM,
     fresh=("sneed",),
     rows_gap=[RULE_GAP % ("N8", "112-119", "64301", 26185) +
               " N6 / D11: the old requirement 26185 <- 79223 let the Shredder's death open the click; the package removes the requirement rows."])
one_card("dm-door-gilnid", "_events", "Deadmines: Gilnid's Heavy Door, shut until Gilnid dies (G3-G5)", door_gilnid_steps, 90, COV_DM,
     fresh=("gilnid",),
     rows_gap=[RULE_GAP % ("G5", "120-125", "176302", 26182)])


# ================================================================ 6. Darkmoon chest (C1, C2)
def chest_steps(world, quest):
    """The chest is judged by what the party is sent as a player (gm off before the entry): a GM sees the C++'s hidden chest."""
    a = [say(".gm off", "One is a player from here on: the chest is judged by what a player is sent, never by a GM's sight"), w(1),
         mark("g0"), say(ENTRANCE, "FALLBACK, setup: the instance entrance, entered as a player"), w(10),
         say(".go xyz -28 -372 60 36", "FALLBACK, setup: beside the chest 180024 (spawn 18927), 5 yd away"), w(5),
         # `.go xyz` keeps One's facing, and a chest is no target to aim at: on i2/w1 the shot was of the wall
         # (w1-20261101-023831, i2-20261101-023531). A 1.5 yd step toward it left the chest a sliver at the frame's edge
         # (w1-20261101-025046, i2-20261101-024949): benilla's Smart auto-follow turns the camera only while One moves
         # (180 deg/s, the stop cancels it), and the step lasted 0.2 s. The shot's watch turns the camera to the chest's
         # bearing itself: One stands 5.1 yd off (beyond the 4 yd hold), the chest 20 deg aside of One. Without the quest
         # the chest is not streamed and the camera holds (`watch: ... not streamed; camera holds`): C1 is the wire's.
         w(1), A({"shot": "chest", "watch": {"object": 18927}}, "the camera turns to the chest 180024 (spawn 18927)")]
    pre = []  # the doors are not the chest's; Setup's unbind answer is the new instance
    if quest:
        chk = pre + [E("[%s]" % G_CHEST, after="g0", within=18, mn=1,
                 quote="C2: the chest is sent to the party (a player with quest 7938 complete entered; the C++ makes it visible for the whole "
                       "instance, not per player, inst:168-172): a wire line of the chest 180024"),
               EYES("chest", "C2: the Darkmoon chest is in view")]
    else:
        chk = pre + [E("[%s]" % G_VEIN, after="g0", within=18, mn=1, premise=True,
                 quote="the wire shows One the Copper Vein 34847 at the entrance, so the chest's silence is read, not a silent wire"),
               F("[%s]" % G_CHEST, after="g0", within=18,
                 quote="C1/D14: the chest is never sent to a party whose entrant lacks quest 7938 (no wire line of the chest 180024)"),
               EYES("chest", "C1: no Darkmoon chest in view")]
    return [Step("Chest", "the quest %s: the chest is %s" % ("7938 is complete" if quest else "7938 is not complete",
                                                           "sent to the party" if quest else "not sent to the party"), a, chk)]


def chest_noquest(world):
    return chest_steps(world, False)


def chest_quest(world):
    return chest_steps(world, True)


one_card("dm-dmfchest", "_events", "Deadmines: the Darkmoon chest is invisible without quest 7938 (C1)", chest_noquest, 60,
     COV_DM, setup={"quests_absent": [7938]}, read="chest",
     rows_gap=["C1 / D14: the C++ hides the chest at load unless an entrant has quest 7938 complete (instance_deadmines.cpp:156-174). "
               "The package dm-pilot-rows keeps it unspawned instead (gameobject_spawn_state 18927 + map_player_script on enter); "
               "with gm off the two look the same."])
one_card("dm-dmfquest", "_events", "Deadmines: the Darkmoon chest is visible with quest 7938 complete (C2)", chest_quest, 60,
     COV_DM, setup={"quests_rewarded": [7938]}, read="chest")


# ================================================================ 8. EventAI bosses: Rhahk'Zor, Sneed's Shredder + Sneed, Gilnid (R1-R2, N1-N4, G1-G2)
def rhahk_steps(world):
    # One lands on him: gm off is the pull, a player walking into his aggro (i2-20261031-234136: attack start and the
    # yell 1 s before the old mark), so p0 comes before it; the GM hit only pulls if he has not come.
    a = goto_creature(79168, "at Rhahk'Zor", as_gm=[mark("p0")])
    a += [pick("Rhahk'Zor"), w(0.5),
          say(".damage 1", "FALLBACK: a GM hit, in case his aggro has not pulled him"),
          wait_for("wire", "attack start by 644 on player", 8, after="p0"), w(14), A({"aim": "target"}), shot("fight")]
    chk = [
        E("VanCleef pay big for you heads!", "chat", after="p0", anchor="attack start by 644 on player", within=3, mn=1,
          quote="R1: the aggro yell 5619 at the pull (the same rule on both worlds, fixture 64401)"),
        E("start 6304 by 644", after="p0", within=12, mn=1, quote="R2: Rhahk'Zor Slam (initial 1-8 s)"),
    ]
    return [Step("Fight", "pull Rhahk'Zor: the aggro yell and his Slam", a, chk)]


def sneed_steps(world):
    a = goto_creature(79223, "at the Shredder")
    a += pull("Sneed's Shredder", 642, "p0") + [w(16), A({"aim": "target"}), shot("shredder")]
    a += kill("Sneed's Shredder", 642, "k1")
    a += [wait_for("wire", "seen 643", 6, after="k1"),
          pick("Sneed"), A({"aim": "target"}), shot("sneed"), mark("p1"), say(GM_HIT % 1, "FALLBACK: Sneed is hit so that he is in the fight"), w(1),
          wait_for("wire", "start 6713 by 643", 22, after="k1")]
    # Sneed dies to a GM hit: the fight's end.
    # the door his death opens is dm-door-sneed's (N8), seen there.
    a += kill("Sneed", 643, "k2")
    chk = [
        E("start 3603 by 642", after="p0", within=14, mn=1, quote="N1: Distracting Pain (initial 8-12 s)"),
        E("start 7399 by 642", after="p0", within=16, mn=1, quote="N2: Terrify (initial 9-14 s)"),
        E("spell 5141 by 642", after="k1", anchor="hp- 642 0/", within=3, mn=1,
          quote="N3: Eject Sneed at the Shredder's death (a triggered death cast: its go, no start; i2-20261031-234505)"),
        E("seen 643", after="k1", anchor="hp- 642 0/", within=3, mn=1, quote="N3: Sneed appears with it"),
        E("start 6713 by 643", after="k1", anchor="seen 643", within=22, mn=1, quote="N4: Sneed's Disarm (initial 7-17 s)"),
        EYES("sneed", "N3: Sneed on the wreck of the Shredder"),
    ]
    return [Step("Shredder and Sneed", "pull the Shredder: Distracting Pain, Terrify; kill it: Eject Sneed and Sneed's Disarm", a, chk)]


def gilnid_steps(world):
    # His say is an out-of-combat timer: at gm off beside him he and his workers attack (i2-20261031-234942), so One
    # waits for it as a GM, then gm off is the pull.
    a = goto_creature(79206, "at Gilnid", as_gm=[
        mark("o0"), wait_for("chat", "Gilnid says:", 125, after="o0",
                             c="FALLBACK, setup: One waits as a GM beside him, unattacked, so that he stays out of combat"),
        mark("p0")])
    a += [pick("Gilnid"), w(0.5),
          say(".damage 1", "FALLBACK: a GM hit, in case his aggro has not pulled him"),
          wait_for("wire", "attack start by 1763 on player", 8, after="p0"), w(7), A({"aim": "target"}), shot("fight")]
    chk = [
        E("Gilnid says:", "chat", after="o0", within=125, mn=1,
          quote="G1: the out-of-combat say every 120 s (1147 'Anyone want to take a break?' or 1146 'Get those parts moving down to the ship!')"),
        E("start 5213 by 1763", after="p0", within=6, mn=1, quote="G2: Molten Metal (initial 2-4 s)"),
    ]
    return [Step("Gilnid", "wait out of combat for his say (up to 125 s); pull him: Molten Metal", a, chk)]


one_card("dm-rhahkzor", "Rhahkzor", "Deadmines: Rhahk'Zor, the yell and Slam (R1-R2)", rhahk_steps, 60, COV_DM,
     fresh=("rhahk",))
one_card("dm-sneed", "Sneed", "Deadmines: Sneed's Shredder and Sneed (N1-N4)", sneed_steps, 95, COV_DM)
one_card("dm-gilnid", "Gilnid", "Deadmines: Gilnid, the say and Molten Metal (G1-G2)", gilnid_steps, 200, COV_DM)


# ================================================================ 9. Single cards: no module claim, the same rows on both worlds
def single(cid, group, title, guid, entry, name, premise_ai, steps, est, covers, stages="", rows_gap=None):
    out = [setup_step("any", stages, "boss", (guid, entry, name, premise_ai))]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk), say(".gm off"), w(1), say(".gm visible on"), w(1)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    CARDS.append(Card(cid, group, title, out, est + sum(ROUTE_EST[s] for s in stages), covers, "any",
                      rows_gap=rows_gap or [], pre_ai=False, preconditions={"lab": False}))


def vancleef_steps():
    # One lands 2 yd from him: he and his two Blackguards take One at `.gm off`, before any pull (i3-20261101-014021:
    # attack start 1.5 s before p0), so the aggro is read from the step's start (s1). He steps round One, so a hold
    # turns One to him (w1-20261101-013316: "swing refused: facing" with no hold).
    a = [pick("Edwin VanCleef"), w(0.5), mark("p0"),
         say(".damage 1", "FALLBACK: the pull is a GM hit, if `.gm off` has not pulled him already"),
         wait_for("wire", "attack start by 639 on player", 8, after="s1"),
         A({"melee": True}, "the player holds melee on him: he steps round One (let go before the kill)"), w(2),
         say(".gps", "FALLBACK, a GM read: its reply lands in chat inside V2's window, so the silence there is read, not assumed"), w(1)]
    a += hp_to("Edwin VanCleef", 74, "h75", "p75", dmg=200)
    a += hp_to("Edwin VanCleef", 49, "h50", "p50", dmg=200) + [w(3), shot("allies")]
    a += hp_to("Edwin VanCleef", 34, "h35", "p35", dmg=200)
    a += hp_to("Edwin VanCleef", 9, "h10", "p10", dmg=200)
    a += [A({"melee": False}, "the hold ends before the killing blow")]
    a += kill("Edwin VanCleef", 639, "kl")
    chk = [
        E("None may challenge the Brotherhood!", "chat", after="s1", anchor="attack start by 639 on player", within=3, mn=1,
          quote="V1: the aggro yell 6061 at the pull"),
        E("start 3391 by 639", after="s1", anchor="attack start by 639 on player", within=14, mn=1,
          quote="V7: Thrash (initial 8-12 s)"),
        F("Lapdogs, all of you!", "chat", after="p0", before="h75", quote="V2: not above 75 %"),
        E("Lapdogs, all of you!", "chat", after="h75", within=80, mn=1, quote="V2: the yell 6063 while he is between 75 and 51 %"),
        F("calls more of his allies", "chat", after="p0", before="h50", quote="V3: not above 50 %"),
        E("start 5200 by 639", after="h50", within=80, mn=1, quote="V3: VanCleef's Allies at 50 %"),
        E("seen 636", after="h50", within=80, mn=1, quote="V3: Defias Blackguards stand there"),
        E("calls more of his allies", "chat", after="h50", within=80, mn=1, quote="V3: the emote 1048"),
        E("Fools! Our cause is righteous!", "chat", after="h35", within=80, mn=1, quote="V4: the yell 6064 between 35 and 11 %"),
        E("The Brotherhood shall prevail!", "chat", after="h10", within=80, mn=1, quote="V5: the yell 6065 at 10 %"),
        E("hp- 639 0/", after="kl", within=10, mn=1, quote="V5: VanCleef dies"),
        EYES("allies", "V3: the Blackguards he called out of the shadows"),
    ]
    return [Step("Fight", "pull VanCleef and take him down in four HP steps: 75, 50, 35, 10 percent", a, chk)]


def cookie_steps():
    # The hold goes on after the pull (the GM-pull exemption, B245) and walks after him when he runs at 15 %, as a player
    # does (i3/w1-20261101-012453: "swing refused: range" 1.4 s into his run with no hold).
    a = pull("Cookie", 645, "p0", since="s1") + [A({"melee": True}, "the player holds melee on him, after him when he runs (let go before the kill)"), w(9)]
    a += hp_to("Cookie", 49, "h50", "p50", dmg=150)
    a += [wait_for("wire", "start 5174 by 645", 12, after="h50")]
    a += hp_to("Cookie", 14, "h15", "p15", dmg=150) + [w(3), shot("flee"), A({"melee": False}, "the hold ends before the killing blow")]
    a += kill("Cookie", 645, "kl")
    chk = [
        E("start 6306 by 645", after="p0", within=8, mn=1, quote="K3: Acid Splash (initial 5 s)"),
        F("start 5174 by 645", after="p0", before="h50", quote="K1: no Cooking above 50 %"),
        E("start 5174 by 645", after="h50", within=60, mn=1, quote="K1: Cookie's Cooking below 50 % (a 2 s heal on himself)"),
        EYES("flee", "K2: Cookie runs away at 15 %"),
        E("hp- 645 0/", after="kl", within=10, mn=1, quote="K2: Cookie dies"),
    ]
    return [Step("Fight", "pull Cookie: Acid Splash; below 50 percent: Cookie's Cooking; at 15 percent he runs", a, chk)]


def voss_steps():
    # One lands on him: he takes One at `.gm off` (the attack start is read from the step's start, s1).
    a = pull("Jared Voss", 61961, "p0", since="s1") + [w(3)]
    a += kill("Jared Voss", 61961, "kl")
    chk = [
        E("What?! You're not the ones from Stranglethorn!", "chat", after="s1", anchor="attack start by 61961 on player", within=3, mn=1,
          quote="J1: the aggro say 30243"),
        E("I was going to make a fortune on this work!", "chat", after="kl", anchor="hp- 61961 0/", within=3, mn=1,
          quote="J2: the death say 30244"),
    ]
    return [Step("Fight", "pull Jared Voss: his aggro say; kill him: his death say", a, chk)]


def harvester_steps():
    # One lands on it: it takes One at `.gm off` (the attack start is read from the step's start, s1).
    a = pull("Masterpiece Harvester", 61963, "p0", since="s1") + [w(3)]
    a += kill("Masterpiece Harvester", 61963, "kl")
    chk = [
        E("Conducting routine sub-measure 3b, KILL!", "chat", after="s1", anchor="attack start by 61963 on player", within=3, mn=1,
          quote="H1: the aggro say 30239"),
        E("Core power unresponsive", "chat", after="kl", anchor="hp- 61963 0/", within=3, mn=1,
          quote="H2: the death say 30240"),
    ]
    return [Step("Fight", "pull the Masterpiece Harvester: his aggro say; kill him: his death say", a, chk)]


def greenskin_steps():
    a = pull("Captain Greenskin", 647, "p0") + [w(3),
        say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the two windows below, so the silence there is read, not assumed"),
        w(5), shot("fight")]
    a += kill("Captain Greenskin", 647, "kl")
    chk = [
        E("attack start by 647 on player", after="p0", within=10, mn=1, quote="he fights the party (plain melee AI)"),
        F("Captain Greenskin says:", "chat", after="p0", within=25, quote="no script: he says nothing in the fight (neither world has a row or a class for 647)"),
        F("Captain Greenskin yells:", "chat", after="p0", within=25, quote="no script: he yells nothing in the fight"),
        E("hp- 647 0/", after="kl", within=10, mn=1, quote="he dies to the party"),
    ]
    return [Step("Fight", "pull Captain Greenskin, who has no script: plain melee, no says, then the kill", a, chk)]


# every single card ports straight to its boss (`.go creature`, setup); the ship's bosses read no instance state.
single("dm-vancleef", "VanCleef", "Deadmines: Edwin VanCleef, the whole fight (V1-V5, V7)", 79336, 639, "Edwin VanCleef", True,
       vancleef_steps(), 200, COV_DM)
single("dm-cookie", "Cookie", "Deadmines: Cookie, Acid Splash, Cooking and the flight (K1-K3)", 79344, 645, "Cookie", True,
       cookie_steps(), 120, COV_DM)
single("dm-greenskin", "Greenskin", "Deadmines: Captain Greenskin has no script, the same on both worlds", 79333, 647, "Captain Greenskin", False,
       greenskin_steps(), 70, COV_DM)
single("dm-voss", "JaredVoss", "Deadmines: Jared Voss, aggro and death says (J1-J2)", 2582921, 61961, "Jared Voss", True,
       voss_steps(), 60, COV_DM)
single("dm-harvester", "Harvester", "Deadmines: the Masterpiece Harvester, aggro and death says (H1-H2)", 2582924, 61963, "Masterpiece Harvester", True,
       harvester_steps(), 60, COV_DM)


# ================================================================ main
def retire(cards):
    """The folders of retired cards are removed; the MAP.tsv rows too (update_map only adds)."""
    for group, cid in RETIRED:
        folder = os.path.join(HERE, group, cid)
        if os.path.isdir(folder):
            DIRTY.append(folder)
            if not CHECK_ONLY:
                shutil.rmtree(folder)
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    gone = {cid for _g, cid in RETIRED}
    lines = [x for x in raw.split(nl) if x != ""]
    kept = [x for x in lines if x.split("\t")[0] not in gone]
    if kept != lines:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(nl.join(kept) + nl)


# I1/I6 came back (the owner kept dm-ironlever(c)): a marked `.go object 26206` reaches the lever. R6/G6/I9 (patrols): the C++ patrol code is idle on the shipped data (SHEET.md, D18).
RETIRED = [("_events", c) for c in ("dm-patrol-rhahk", "dm-patrol-rhahkc", "dm-patrol-gilnid",
                                     "dm-patrol-gilnidc", "dm-patrol-pirates", "dm-patrol-piratesc")]
# (remove the smitec variant and test the same card twice): one card per mechanic, run on both
# worlds; the C++ twins and A72's one-pass dm-smitem go.
RETIRED += [("Mr-Smite", "dm-smitec"), ("Mr-Smite", "dm-smitem")] + [
    (g, c + "c") for (g, c) in (("_events", "dm-gunpowder"), ("_events", "dm-ironclad"), ("_events", "dm-ironlever"),
                                ("_events", "dm-door-rhahk"), ("_events", "dm-door-sneed"), ("_events", "dm-door-gilnid"),
                                ("_events", "dm-dmfchest"), ("_events", "dm-dmfquest"), ("Rhahkzor", "dm-rhahkzor"),
                                ("Sneed", "dm-sneed"), ("Gilnid", "dm-gilnid"))]


def main():
    for c in CARDS:
        write_card(c)
    retire(CARDS)
    update_map(CARDS)
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("dm_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("dm_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
