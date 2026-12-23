"""The shared Setup helpers of the card generators ( guard A, the owner’s rule of 2026-11-08: a card tests only its own
thing, and its Setup is the shortest legal way to the subject).

The order a Setup follows (`setup()`):

1. **The trash first, from outside.** `clear_area()` is the server's own clear (the card action `{ clear = { at, r } }`, `.trace clear`,
   B321 12.3): it despawns the hostile trash within r yd (3D) of a point and keeps the bosses, what is tied to a boss and the encounter
   machinery (`ServerTraceTest.cpp` DoClear). No hop, no death, GM stays on. `aoe_at()` is `.aoedamage` from a spot, for a Setup whose
   subject needs the trash *dead* (an instance counter that counts deaths): GM off for the sweep only (a GM hits nothing: faction 35),
   and the spot is checked in the generator against every unit the sweep must not reach.
2. **Then one teleport to the subject** (`at_subject()`): one hop, then One's `.gps` against the subject's spot, read as a premise that
   One stands on the subject's own level within pull reach. At most one hop; no retry against a static spawn point (a patrolling or
   dead unit is elsewhere and the retry hopped over corpses link 5).

The helpers write the generator's own action and check shapes: `kit(globals())` binds them to the generator's `say` / `w` / `lua` /
`mark` / `until` / `E` / `A` / `SELF_PICK` / `GM_OFF` / `gm_on`, so a card renders as every other action of that generator.

The premise marker of `at_subject` is the Lua return text `same-level ok dz=<dz> d=<d>` (SAME_LEVEL); a lint that guards a straight
`until CheckInteractDistance` hold looks for it.
"""
import math

SAME_LEVEL = "same-level ok"
DZ_MAX = 3.0  # yd: One's z against the subject's
D_MAX = 15.0  # yd: One's 2D distance to the subject (pull reach, no walk-in)


def d3(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def d2(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class Kit:
    """The generator's primitives (its namespace), so the helpers' actions are the generator's own."""

    def __init__(self, ns):
        for k in ("A", "say", "w", "lua", "mark", "until", "E", "SELF_PICK", "GM_OFF", "gm_on"):
            setattr(self, k, ns[k])


def kit(ns):
    return Kit(ns)


def check_reach(where, at, r, must=(), never=(), margin=3.0):
    """A sweep's geometry, asserted when the card is generated: every `must` (name, (x, y, z), slack) lies within r - slack of `at`
    (slack: the unit's wander or patrol drift); every `never` (name, (x, y, z), slack) lies beyond r + slack + margin (3D, as the
    clear's and the AoE's own distance checks are). Returns the smallest spare yards, for the card's comment."""
    spare = []
    for nm, p, s in must:
        d = d3(at, p)
        if d + s > r:
            raise SystemExit("%s: %s is %.1f yd from the sweep point %s, past r %g - %g" % (where, nm, d, at, r, s))
        spare.append(r - s - d)
    for nm, p, s in never:
        d = d3(at, p)
        if d < r + s + margin:
            raise SystemExit("%s: %s is %.1f yd from the sweep point %s, inside r %g + %g + %g" % (where, nm, d, at, r, s, margin))
        spare.append(d - r - s)
    return min(spare) if spare else None


def aoe_cover(where, units, never, r_max, margin=3.0, cands=None, whole=False):
    """Sweep spots for `units` [(name, (x, y, z), slack)] that keep away from `never` [(name, (x, y, z), keep[, far])]: a spot is a
    unit's own place, its r the least that reaches each unit it takes (distance + slack + 1), at most r_max, and every `never` at least
    r + keep + margin off (the sweep does not reach it) and at least `far` off (One with GM off at the spot is outside its aggro).
    `cands`: the candidate spots [(x, y, z)] (default: the units' own places). Greedy, the spot that takes the most units first (ties: the smaller r). Returns [((x, y, z), r, [names])];
    a unit no spot can take is a generator error.
    `whole`: a unit is taken only when the whole-yard r it needs (ceil(distance + slack + 1)) is within the cap, so the search moves the spot
    away from a `never` instead of leaving a fractional r to squeeze it (`.aoedamage` reads its radius as an integer: ExtractInt32,
    Commands.cpp:2965-2966; "4.5" fails the parse and leaves the default 10 yd, st-crystals round A, w2-20261108-164618). Default off:
    the old test (distance + slack + 1 <= cap)."""
    left = list(units)
    spots = []
    while left:
        best = None
        for c in (cands or [p for _nm, p, _s in units]):
            if any(d3(c, n[1]) < (n[3] if len(n) > 3 else 0.0) for n in never):
                continue
            free = min([d3(c, n[1]) - n[2] - margin for n in never] or [r_max])
            cap = min(r_max, free)
            took = [(nm, p, s) for nm, p, s in left if (math.ceil(d3(c, p) + s + 1.0) if whole else d3(c, p) + s + 1.0) <= cap]
            if not took:
                continue
            r = math.ceil(max(d3(c, p) + s + 1.0 for _n, p, s in took))
            key = (len(took), -r)
            if best is None or key > best[0]:
                best = (key, c, r, took)
        if best is None:
            raise SystemExit("%s: no sweep spot reaches %s without a unit it must not reach" % (where, ", ".join(nm for nm, _p, _s in left)))
        _k, c, r, took = best
        spots.append((c, r, [nm for nm, _p, _s in took]))
        left = [u for u in left if u not in took]
    return spots


def split_cover(where, circles, must):
    """Several sweeps over one area: each `must` unit (name, (x, y, z), slack) goes to the first circle ((x, y, z), r) that takes it
    whole (distance + slack <= r, 3D); a unit no circle takes is a generator error. Returns [[the units of circle i]]."""
    out = [[] for _c in circles]
    for u in must:
        for i, (at, r) in enumerate(circles):
            if d3(at, u[1]) + u[2] <= r:
                out[i].append(u)
                break
        else:
            raise SystemExit("%s: %s (%.1f %.1f %.1f, slack %g) is in no sweep circle" % ((where, u[0]) + tuple(u[1]) + (u[2],)))
    return out


def clear_area(k, at, r, tag, why, must=(), never=()):
    """The server's clear round `at` (x, y, z), r yd (`{ clear = { at, r } }`, the reply waited for by the harness, a failed one is
    `nelze posoudit`), its reply read back as a premise. `must` / `never`: check_reach. Returns (actions, checks)."""
    check_reach("clear_area(%s)" % tag, at, r, must, never)
    mk = "cl" + tag
    acts = [k.mark(mk), k.A({"clear": {"at": [round(at[0], 2), round(at[1], 2), round(at[2], 2)], "r": r}},
                            "the server's clear (`.trace clear`, B321 12.3): %s" % why), k.w(0.5), k.mark(mk + "e")]
    chk = [k.E("creatures cleared", "chat", after=mk, before=mk + "e", mn=1, premise=True,
               quote="the server's clear round %.1f %.1f %.1f (r %g) answered: %s; otherwise the fight is not the subject's alone" % (at[0], at[1], at[2], r, why))]
    return acts, chk


def aoe_at(k, hop, hop_why, r, dmg, tag, deaths=(), passes=1, settle=1.5, gm_back=True, at=None, must=(), never=(), quick=False, exact=False):
    """`.aoedamage <dmg> <r>` from a spot: the hop (GM on, so nothing aggroes on the way), One selected (the GM command acts round the
    selection's caster, and the client's auto-attack would take a hostile selection), GM off (a GM hits nothing: faction 35), the
    sweep `passes` times, GM on again (`gm_back`). `deaths`: [(entry, count, what)] read back as premises between the marks (the wire's
    `hp- <entry> 0/`, distinct units); the end mark comes 2 s after the last sweep, so the death packets are inside the window. `at`
    with `must` / `never`: check_reach. `quick`: the first sweep 0.3 s after `.gm off`, without the generator's GM_OFF tail (`.gm visible on`
    and its waits): `.gm off` gives One his faction back at once (Player.cpp:3471-3472) and One is already GM-visible, so a formation that
    aggroes together on the GM-off has about 1 yd of run before the hit (st-crystals round A). `exact`: each deaths premise is exactly n
    (min = max = n), so a sweep that also kills a unit it must not reach is nelze at the sweep, not at the pull later. Both default off
    (the old actions and checks). Returns (actions, checks)."""
    if at is not None:
        check_reach("aoe_at(%s)" % tag, at, r, must, never)
    mk = "ae" + tag
    off = [k.GM_OFF[0], k.w(0.3)] if quick else list(k.GM_OFF)
    acts = ([k.say(hop, hop_why), k.w(settle)] if hop else []) + [k.SELF_PICK, k.w(0.5), k.mark(mk)] + off
    for i in range(passes):
        acts += [k.say(".aoedamage %d %g" % (dmg, r), "FALLBACK, setup: the sweep (GM off: a GM hits nothing), %d of %d" % (i + 1, passes)), k.w(1.5)]
    acts += [k.w(0.5)] + (k.gm_on() if gm_back else []) + [k.mark(mk + "e")]
    if exact:
        chk = [k.E("hp- %d 0/" % e, after=mk, before=mk + "e", mn=n, mx=n, per_unit=True, premise=True,
                   quote="the sweep killed exactly %d distinct %s (%s), none it must not reach; otherwise cannot judge" % (n, e, what)) for e, n, what in deaths]
    else:
        chk = [k.E("hp- %d 0/" % e, after=mk, before=mk + "e", mn=n, per_unit=True, premise=True,
                   quote="the sweep killed %d distinct %s (%s); otherwise cannot judge" % (n, e, what)) for e, n, what in deaths]
    return acts, chk


def at_subject(k, hop, hop_why, tag, spot=None, read_target=None, dz_max=DZ_MAX, d_max=D_MAX, what="the subject"):
    """One teleport next to the subject, then the same-level premise. `spot` (x, y, z): the subject's place (a still boss's spawn);
    `read_target`: actions that select the subject (a walker, a summon) whose `.gps` is read first as the place. One's `.gps` after
    the hop; the Lua returns `same-level ok dz=<dz> d=<d>` when |dz| < dz_max and the 2D distance <= d_max. Returns (actions, checks)."""
    if (spot is None) == (read_target is None):
        raise SystemExit("at_subject(%s): give the spot or the target read, one of them" % tag)
    mk = "as" + tag
    acts = [k.say(hop, hop_why), k.w(3), k.mark(mk)]
    if read_target is not None:
        acts += list(read_target) + [
            k.lua("trtGX = nil trtGY = nil trtGZ = nil return 'subject read'", "the subject's own place: the GM `.gps` reads the selection"), k.w(0.3),
            k.say(".gps", "FALLBACK, a GM read: %s's place" % what),
            k.until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            k.lua("trtUX = trtGX trtUY = trtGY trtUZ = trtGZ return 'subject at ' .. tostring(trtUX) .. ' ' .. tostring(trtUY) .. ' ' .. tostring(trtUZ)")]
        sx, sy, sz = "trtUX", "trtUY", "trtUZ"
        have = "trtUX and trtUY and trtUZ and "
    else:
        sx, sy, sz = "%g" % spot[0], "%g" % spot[1], "%g" % spot[2]
        have = ""
    acts += [k.lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"),
             k.w(0.3), k.say(".gps", "FALLBACK, a GM read: One's place after the hop"),
             k.until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
             k.lua("if not (%strtGX and trtGY and trtGZ) then return 'same-level noread' end "
                   "local dz = math.abs(trtGZ - %s) local d = math.sqrt((trtGX - %s) ^ 2 + (trtGY - %s) ^ 2) "
                   "local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                   "if dz < %g and d <= %g then return '%s ' .. t end return 'same-level off ' .. t" % (have, sz, sx, sy, dz_max, d_max, SAME_LEVEL),
                   "the same-level read: One on %s's level (|dz| < %g) within %g yd (2D), so the pull needs no walk-in" % (what, dz_max, d_max)),
             k.mark(mk + "e")]
    chk = [k.E(SAME_LEVEL, "lua", after=mk, before=mk + "e", mn=1, premise=True,
               quote="One stands on %s's level (|dz| < %g yd) within %g yd of it after the one teleport (`%s`); otherwise the pull would be a walk "
                     "over stairs or walls, not the subject" % (what, dz_max, d_max, hop))]
    return acts, chk


def setup(clears, subject, between=()):
    """The Setup's order (2026-11-08): every clear first (from outside, [(actions, checks)]), then `between` (what the
    subject's own mechanic needs placed first, e.g. a companion at his stand: [(actions, checks)]), then the one teleport to the
    subject (`at_subject`'s (actions, checks)). Returns (actions, checks)."""
    acts, chk = [], []
    for a, c in list(clears) + list(between) + [subject]:
        acts += list(a)
        chk += list(c)
    return acts, chk
