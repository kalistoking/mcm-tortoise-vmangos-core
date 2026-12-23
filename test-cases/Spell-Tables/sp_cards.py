"""Spell-table cards (mod-spell-tw-tables): one card per row table whose effect a player can read.

Edit this script and run it again, never a card.toml:  python test-cases/Spell-Tables/sp_cards.py [--check]
The cards use the ZG generator's helpers (test-cases/ZulGurub/zg_cards.py) and read the client combat log; nothing needs the server trace.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "ZulGurub"))
sys.path.insert(0, os.path.join(ROOT, "_common"))
import zg_cards as Z  # noqa: E402
import floor as FL  # noqa: E402

CHECK_ONLY = "--check" in sys.argv
GENERATED_BY = "core:test-cases/Spell-Tables/sp_cards.py"
RELEASE = "the release named on the day of the run (the TC line is written then)"
FLOOR = FL.Floors(os.path.join(HERE, "sp_floor.tsv"), "test-cases/Spell-Tables/sp_cards.py", check=CHECK_ONLY)
DIRTY = []
CARDS = []

# ---- spell_damage_falloff: Arcane Bomb 51099, effect 0 (school damage, 1000 base): row (51099, 0, add_max 7000, full_until 1 yd, per_yd 69.69697, skip_caster 1)
SPELL = 51099
BASE, ADD_MAX, FULL_UNTIL, PER_YD = 1000, 7000, 1.0, 69.69697
CRITTER = 2673          # "Target Dummy": hostile to a player (the bomb hits enemies of its caster, a Cow is friendly: "no targets") and never moves
CRITTER_NAME = "Target Dummy"
MAP = 0
X0, Y0, Z0 = -11885.0, -1236.0, 85.14   # the old ZG exit hop: the floor the ZG cards already stand on
# Distances along the x axis from the critter; the 3-d distance is read from the floors, so a slope is part of the expectation.
OFFSETS = (1.0, 8.0, 14.0, 20.0, 24.0)   # inside the reach the lab notes showed (hits at 0.5, 20 and 22.6 yd; no targets from 40 yd, cause open: the radius row is 200 yd)


def expected(d):
    return int(BASE + max(0.0, min(ADD_MAX, ADD_MAX - (d - FULL_UNTIL) * PER_YD)))


TOL = 20
TARGETS = (1.0, 8.0, 20.0, 40.0, 60.0, 80.0, 100.0, 110.0)    # wanted 3-d distances (yd): inside 1, near, the slope, 100 and beyond 101.5


def spot(target, zc):
    """A standable point whose 3-d distance from the dummy is near `target`: the circle of radii around the dummy is searched at 15 degrees, a point is taken at the
    HIGHEST standable surface of its column (the street is a cut below the hills: the lower surface is a tunnel floor under the terrain, a teleport onto it was
    a fall in the lab notes), the 3-d distance is computed from the surface found, and the closest to the target wins. The floors are asked in one batch."""
    if target <= 1.0:
        return X0 + 0.5, Y0, zc
    cands = []
    for k in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2):
        r = target * k
        for ang in range(0, 360, 15):
            cands.append((round(X0 + r * math.cos(math.radians(ang)), 1), round(Y0 + r * math.sin(math.radians(ang)), 1)))
    keys = [FL.key(MAP, x, y, zc + 200) for x, y in cands]
    need = [k for k in keys if k not in FLOOR.rows]
    if need:
        if FLOOR.check:
            FLOOR.fail("bomb spots for %g yd are not in the table: run the generator where vmapfloor is" % target)
        FLOOR.rows.update(FL.vmapfloor(need))
        FLOOR.fresh.update(need)
    best = None
    for (x, y), k in zip(cands, keys):
        FLOOR.asked.add(k)
        tops = FL.standable(FLOOR.rows[k][1])
        if not tops:
            continue
        z = max(tops)
        d = math.sqrt((x - X0) ** 2 + (y - Y0) ** 2 + (z - zc) ** 2)
        if best is None or abs(d - target) < abs(best[0] - target):
            try:
                best = (d, x, y, FLOOR.z(MAP, x, y, z, "bomb spot %g yd" % target))
            except SystemExit:
                continue
    if best is None or abs(best[0] - target) > max(16.0, target * 0.2):
        raise SystemExit("no standable point near %g yd (best %s)" % (target, best))
    return best[1], best[2], best[3]


def make_setup(zc):
    a = Z.start_acts() + [Z.mark("gd0"), Z.say(".god off", "FALLBACK, setup: god mode caps a hit at 1 hp, the bomb is read at its full size"), Z.w(1), Z.say(".modify hp 100000", "FALLBACK, setup: health and its maximum, 8000 per hit stays far from death"), Z.w(1), Z.say(".go xyz %g %g %g %d" % (X0, Y0, zc, MAP), "FALLBACK, setup: One outdoors on the old ZG exit floor"), Z.w(5), Z.mark("ai")]   # `lab = false`: the release build, no knob boss
    sweep = ("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') ClearTarget() return false end "
             "TargetByName('%s', true) return false") % (CRITTER_NAME, CRITTER_NAME)
    a += [Z.until(sweep, 0.5, 40, c="the leftover dummies of earlier runs are deleted one by one (the lab notes: a leftover one cast the bomb from a few yards off the origin)"),
          Z.say(".npc add %d" % CRITTER, "FALLBACK, setup: the critter (the bomb's caster) is put where One stands"), Z.w(1.5),
          Z.CLEAR, Z.pick(CRITTER_NAME, every=0.5, mx=20),
          Z.say(".npc movetype idle", "FALLBACK, setup: the one dummy never walks (the lab notes: dummies put by .npc add wander and a deleted one respawns), so every spot is measured from the same point"), Z.w(0.5),
          Z.say(".npc set level 63", "FALLBACK, setup: the dummy is level 20 and a level-60 One resists nearly every cast of it"), Z.w(0.5)]
    setup = Z.setup_step("Setup: One on the floor, a Target Dummy at his feet", a, [Z.E("Mode GOD : [OFF]", "chat", after="gd0", within=4, mn=1, premise=True, quote="Premise: `.god off` answered `Mode GOD : [OFF]`; otherwise the hits are capped at 1 hp and cannot be read")])
    return setup


def build():
    zc = FLOOR.z(MAP, X0, Y0, Z0, "the critter's spot")
    setup = make_setup(zc)

    acts, chk = [], []
    for i, off in enumerate(OFFSETS):
        px, py, pz = spot(off, zc)
        d = math.sqrt((px - X0) ** 2 + (py - Y0) ** 2 + (pz - zc) ** 2)
        val = expected(d)
        mk = "b%d" % i
        # One steps to the spot; the critter is picked by name and casts back at him (a triggered cast: no mana, no range check)
        # one dummy for all spots, idle at the origin (the lab notes: fresh ones wandered and deleted ones respawned)
        # the dummy is picked, rooted and set idle BEFORE One leaves (the lab notes: it walked 3.9 yd in the 3 s after One's hop, before the idle line);
        # the root (Frost Nova, 8 s) outlasts the hop, the wait and the cast
        acts += [Z.CLEAR, Z.pick(CRITTER_NAME, every=0.5, mx=20),
                 Z.say(".aura 122", "FALLBACK: the picked dummy is rooted (Frost Nova) before One leaves: it cannot walk off the origin"), Z.w(0.3),
                 Z.say(".npc movetype idle", "FALLBACK: and idle, the same step"), Z.w(0.3),
                 Z.say(".go xyz %g %g %g %d" % (px, py, pz, MAP), "FALLBACK: One at %.1f yd from the critter" % d), Z.w(2.5),
                 Z.say(".gm off", "FALLBACK: a harmful spell skips a player in GM mode (Spell.cpp CheckTarget), so One is a player for the hit"), Z.w(0.5),
                 # picked again: the selection was once gone after the hop to the raised spot and One cast the bomb himself
                 Z.CLEAR, Z.pick(CRITTER_NAME, every=0.5, mx=20), Z.w(0.3),
                 Z.mark(mk), Z.say(".cast back %d triggered" % SPELL, "FALLBACK, a GM aid: the dummy casts Arcane Bomb at One"), Z.w(2),
                 Z.say(".gm on", "FALLBACK: GM again for the next hop"), Z.w(1)]
        # tolerance TOL damage: the falloff slope is 69.70 per yd and the lab's vmap floor differs from the server's by up to 0.25 yd (the dummy
        # stands at z 85.14 where the floor data says 85.39; the lab notes residuals 0..17) = 17.4 damage, rounded to 20; a crit is twice the hit
        vals = range(val - TOL, val + TOL + 1)
        chk.append(Z.E("Arcane Bomb hits you for %d Arcane" % val, "combat", after=mk, within=3, mn=1,
                       any_=["Arcane Bomb hits you for %d Arcane" % v for v in vals] +
                            sorted({"Arcane Bomb crits you for %d Arcane" % (2 * v + k) for v in vals for k in (-1, 0, 1)}),
                       quote="FALLOFF: at %.2f yd (3-d, centre to centre) the Bomb deals %d = 1000 + clamp(7000 - (d - 1) * 69.69697, 0, 7000), "
                             "row (51099, 0, 7000, 1, 69.69697) in spell_damage_falloff" % (d, val)))
    cast = Z.Step("Casts", "One stands at %s yd from the critter; each time it casts Arcane Bomb at him and the hit is read" %
                  ", ".join("%g" % o for o in OFFSETS), acts, chk)
    end = Z.Step("End", "The critter is removed", [Z.say(".god on", "FALLBACK, End: god mode again"), Z.say(".go xyz %g %g %g %d" % (X0, Y0, zc, MAP), "FALLBACK, back at the critter"), Z.w(3),
                                                   Z.CLEAR, Z.pick(CRITTER_NAME, every=0.5, mx=12), Z.say(".npc delete", "FALLBACK, the critter goes"), Z.w(1)], [],
                 control=True)
    c = Z.Card("sp-arcane-bomb-falloff", "Spell-Tables",
               "Spell tables / damage falloff: Arcane Bomb (51099) deals 1000 + 7000 at 1 yd, less 69.7 per yard, down to 1000 from 101.5 yd (spell_damage_falloff)",
               Z.finish(setup, [cast, end]), 150,
               ["mod-spell-tw-tables, table spell_damage_falloff, row (51099, 0, 7000, 1, 69.69697, 1); the Tortoise C++ it replaces is spell_arcane_bomb "
                "(`damage += max(0, min(7000, 7000 - (distance - 1) * 6900 / 99))`, the caster takes 0).",
                "The Target Dummy casts the bomb through the GM's `.cast back` (triggered). Not covered: skip_caster (the caster taking 0) needs a caster that is "
                "its own target, which no GM command gives."],
               trash_why="One stands on the open floor of the old ZG exit hop; the only unit near is the critter this card adds and removes",
               setup_reason="the Setup is the hop to the floor and the critter's spawn; it kills nothing")
    CARDS.append(c)


def render(c):
    L = ["# GENERATED by test-cases/Spell-Tables/sp_cards.py -- edit the script and run it again, never this file.",
         "# TC release: %s" % RELEASE,
         "# Lead faction: One: the critter is faction-neutral content, One leads."]
    for h in c.header:
        L += Z.wrap_comment("# ", h)
    L += ["", "timeout = %d" % c.timeout, 'trash = "keep"', "trash_why = %s" % Z.jstr(c.trash_why),
          "setup_reason = %s" % Z.jstr(c.setup_reason),
          getattr(c, "far_line", "# Far spots (40 yd and more) are left out: the lab notes saw \"no targets\" there although SpellRadius 22 is 200 yd; the cause is open."),
          "god_off_reason = %s" % Z.jstr(getattr(c, "god_off", None) or ("god mode caps every hit at 1 hp, so the Arcane Bomb damage cannot be read; the lead has 100000 health and god mode is on again in the End step")), ""]
    L += ["[card]", "id = %s" % Z.jstr(c.cid), "title = %s" % Z.jstr(c.title), 'family = "sp"', "generated_by = %s" % Z.jstr(GENERATED_BY),
          'suites = ["Spell-Tables"]', "duration = %s" % Z.jstr(Z.duration_of(c.est)), "covers = [", '  "modules/mod-spell-tw-tables/src/mod_spell_tw_tables.cpp",',
          '  "%s",' % getattr(c, "cover_sql", "sql:world.spell_damage_falloff:51099"), "]", 'dungeon = "Spell tables"', "depends = [", '  "core:modules/mod-spell-tw-tables",', "]", "",
          "[preconditions]", "lab = false", "", "[env]", 'party = ["One"]', "group = false", ""]
    for st in c.steps:
        L += ["[[step]]", "name = %s" % Z.jstr(st.name), "card_text = %s" % Z.jstr(st.text)]
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (dd, cm) in st.actions:
            L.append("  %s,%s" % (Z.tv(dd), ("   # " + cm) if cm else ""))
        L.append("]")
        if st.checks:
            L.append("checks = [")
            for dd in st.checks:
                L.append("  %s," % Z.tv(Z.ordered(dd)))
            L.append("]")
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


def put(path, text):
    old = open(path, encoding="utf-8", newline="").read() if os.path.exists(path) else None
    if old != text:
        DIRTY.append(path)
        if not CHECK_ONLY:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)


# ---- spell_target_condition: Shadow Bolt Volley 27831 effect 0, condition 7019002 = only a unit with Shadow Mark 27825
VOLLEY, MARK = 27831, 27825


def build_condition():
    zc = FLOOR.z(MAP, X0, Y0, Z0, "the critter's spot")
    setup = make_setup(zc)
    pickd = [Z.CLEAR, Z.pick(CRITTER_NAME, every=0.5, mx=20)]
    cast = lambda mk: [Z.say(".gm off", "FALLBACK: a harmful spell skips a player in GM mode (Spell.cpp CheckTarget), so One is a player for the hit"), Z.w(0.5),
                       Z.mark(mk), Z.say(".cast back %d triggered" % VOLLEY, "FALLBACK, a GM aid: the dummy casts Shadow Bolt Volley at One"), Z.w(2),
                       Z.say(".gm on", "FALLBACK: GM again"), Z.w(1)]
    acts = pickd + cast("v0")
    acts += [Z.CLEAR, Z.w(0.5), Z.say(".aura %d" % MARK, "FALLBACK, a GM aid: One carries Shadow Mark %d (the condition of the row)" % MARK), Z.w(1),
             Z.mark("vm")] + pickd + cast("v1")
    chk = [Z.E("spell %d by %d no targets" % (VOLLEY, CRITTER), "wire", after="v0", within=4, mn=1,
               quote="Expected: with no Shadow Mark on One the core finds no target for the Volley (the lab notes read it as `spell 27831 by 2673 no targets` on the wire)"),
           Z.E("Shadow Bolt Volley hits you for", "combat", after="v1", within=3, mn=1,
               any_=["Shadow Bolt Volley hits you for", "Shadow Bolt Volley crits you for"],
               quote="Expected: with Shadow Mark %d on One the condition 7019002 is met and the Volley hits him" % MARK)]
    step = Z.Step("Casts", "The dummy casts Shadow Bolt Volley at One twice: without Shadow Mark (no hit) and with it (a hit)", acts, chk)
    end = Z.Step("End", "The critter is removed", [Z.say(".unaura %d" % MARK, "FALLBACK, End: the mark goes"), Z.say(".god on", "FALLBACK, End: god mode again"),
                                                   Z.say(".go xyz %g %g %g %d" % (X0, Y0, zc, MAP), "FALLBACK, back at the critter"), Z.w(3),
                                                   Z.CLEAR, Z.pick(CRITTER_NAME, every=0.5, mx=12), Z.say(".npc delete", "FALLBACK, the critter goes"), Z.w(1)], [],
                 control=True)
    c = Z.Card("sp-target-condition-volley", "Spell-Tables",
               "Spell tables / target condition: Shadow Bolt Volley (27831) hits only a unit with Shadow Mark 27825 (spell_target_condition, condition 7019002)",
               Z.finish(setup, [step, end]), 120,
               ["mod-spell-tw-tables, table spell_target_condition, row (27831, 0, 7019002); the Tortoise C++ it replaces is spell_unrelenting_rider_shadow_bolt_volley "
                "(only a unit with Shadow Mark 27825 is a target).",
                "The Target Dummy casts the Volley through the GM's `.cast back` (triggered); the first cast has no Shadow Mark on One and must not hit, the second has it."],
               trash_why="One stands on the open floor of the old ZG exit hop; the only unit near is the critter this card adds and removes",
               setup_reason="the Setup is the hop to the floor and the critter's spawn; it kills nothing")
    c.god_off = "god mode makes a harmful spell skip the lead (Spell.cpp CheckTarget) and caps a hit at 1 hp, so the Volley could not be read; the lead has 100000 health and god mode is on again in the End step"
    c.cover_sql = "sql:world.spell_target_condition:27831"
    c.far_line = "# One spot, 0.5 yd: the condition, not the distance, is what the card reads."
    CARDS.append(c)


def main():
    build()
    build_condition()
    for c in CARDS:
        put(os.path.join(HERE, c.cid, "card.toml"), render(c))
    DIRTY.extend(FLOOR.finish())
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:\n  " + "\n  ".join(DIRTY))
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
    else:
        print("wrote %d cards, changed %d" % (len(CARDS), len(DIRTY)))


if __name__ == "__main__":
    main()
