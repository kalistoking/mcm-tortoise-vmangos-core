#!/usr/bin/env python3
"""Razorfen Downs cards: the generator (the Shadowfang Keep, Razorfen Kraul and Blackfathom Deeps way, test-cases/README.md).

    python -I rfd_cards.py            # writes every card folder + the MAP.tsv rows, idempotent
    python -I rfd_cards.py --check    # writes nothing, exits 1 if a file would change

Python stdlib only, self-contained. Edit this script, never a generated card.toml.

Spec: SHEET.md next to this file (its section 1 rows G.., TK.., BE.., PM.., HS.., LF.., MO.., AM.., GL.., RS.. and L.. are cited in
the quotes; section 5.1 is the per-card plan, section 7 the first-run guesses, 7.1 what the builder chose where the spec was open).

World convention: ONE card per mechanic, run twice by the lab, the same file: on a C++ world (mod-razorfen-downs
loaded; i1, i2 and w2, the lab’s confirmation) and on a rows world (the module not loaded, the as_rows SQL applied; i3 and w1) --
world "both" -- or, for a boss no C++ script is bound to, "any". The world picks the mode; the card neither cleans nor switches it.
The C++ is the reference: both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (SHEET.md,
D-list). Where the module owns the unit (the Tomb creatures, Lady Falther'ess, Belnistrasz) the card carries a world proof: a
premise on `.npc aiinfo` that accepts the C++ class or CreatureEventAI.

rfd-rows (trt d6-wip, GO with the D12 recheck at ed9ff938) makes D1-D4, D8, D11 and D12 equal to the C++: the ritual's hold (D2,
BE13), Plaguemaw's missing attack order (D3, BE16), the gong wave's walk back (D4, G6), Henry's greeting (D8, HS2), the solo abandon
(D11, BE31) and the starter off the map (rows D12, BE34). Until the lab applies it (and restarts the world) those clauses are red on a
rows world.

A card plays like a player: the GM commands are setup and reads only, each marked FALLBACK. Every GM hit that should look like a
spell is `.damage N 1 585`, so One does not swing.
"""
import math
import os
import shutil
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Razorfen-Downs"
GENERATED_BY = "core:test-cases/Razorfen-Downs/rfd_cards.py"

CHECK_ONLY = "--check" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "rfd_floor.tsv"), "test-cases/Razorfen-Downs/rfd_cards.py", check=CHECK_ONLY)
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


def shot(n, c=None):
    return A({"shot": n}, c)


def shot_off(n, c=None):
    """A shot with the camera left where One's heading put it."""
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
    """A click on a creature by its database guid (a stop of the run if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def click_obj(guid, c=None):
    return A({"click": {"object": guid}}, c)


def walk_to(x, y, c=None):
    return A({"walk_to": [x, y]}, c)


def esc(name):
    return name.replace("'", "\\'")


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


def gm_pick(name):
    return lua("ClearTarget() TargetByName('%s', true) return 'target='..tostring(UnitName('target'))" % esc(name),
               "a GM pick, used by dot-commands only")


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
      before=None, premise=False, literal=False):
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
    if literal:
        d["literal"] = True
    d["quote"] = qt("P" if premise else "F", quote)
    return d


def EYES(shot_name, quote):
    return {"eyes": shot_name, "quote": qt("E", quote)}


def FERR(after, quote="a console error while the card plays"):
    return {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}


def state(d):
    """A control step's check: its quote opens with "State: " (the BFD cards' "State: ...; otherwise cannot judge")."""
    d["quote"] = qt("S", d["quote"].split(": ", 1)[1])
    return d


# ---------------------------------------------------------------- steps and cards
class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control


class Card:
    def __init__(self, cid, group, title, steps, est, world, header=None, rows_note=None, timeout=None, quests=False):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "any"
        self.header = header or []
        self.rows_note = rows_note
        self.timeout = timeout or timeout_of(est)
        self.quests = quests  # the escort cards: 3523 rewarded, 3525 absent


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


WORLD_TXT = {
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-razorfen-downs loaded; i1, i2 and w2, the lab’s confirmation) and "
            "on a rows world (the module not loaded, the as_rows SQL applied; i3 and w1). The world picks the mode; the card "
            "neither cleans nor switches it. Where the module owns the unit the card carries a world proof (`.npc aiinfo`, a premise "
            "that accepts either line); Henry Stern has no AI class, so his card has none.",
    "any": "Either world: the same base rows run on both (no C++ script is bound to this creature) and the card reads no state the "
           "module changes. The lab runs it on a C++ world and on a rows world all the same.",
}


# The dated rows updates a group's cards read past the base rows: Belnistrasz' lost check by the group at check time,
# 1 s after the start and then every 5 s out of combat (20261117080000); the starter is read on his map only (20261118030000).
ROWS_UPDATES = {"Belnistrasz": ["rows:20261117080000", "rows:20261118030000"]}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Razorfen-Downs/rfd_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Razorfen-Downs/SHEET.md (rows of section 1 are cited in the quotes).")
    for ln in wrap_comment("# ", WORLD_TXT[c.world]):
        L.append(ln)
    L.append("# The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect "
             "(SHEET.md, D-list).")
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    if c.rows_note:
        for ln in wrap_comment("# ROWS PACKAGE: ", c.rows_note):
            L.append(ln)
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append('trash_why = %s' % jstr("the card plays at one spot; the few units that would reach One there die to GM hits in the "
                                     "Setup, the rest of the Downs is not touched (the party is god)"))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "rfd"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Razorfen Downs"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-razorfen-downs/",')
    L.append("]")
    L.append('dungeon = "Razorfen Downs"')
    L.append("depends = [")
    for d in ["core:modules/mod-razorfen-downs/", "rows:Razorfen Downs"] + ROWS_UPDATES.get(c.group, []) + ["trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["One"]')
    L.append("group = false")
    L.append("")
    needs = {"map": 129, "instanced": True, "module": "mod-razorfen-downs", "exclusive_world": False, "knobs": [],
             "reload": False, "needs_two_bot": False}
    L.append("[needs]")
    for k, v in needs.items():
        L.append("%s = %s" % (k, tv(v)))
    L.append("")
    if c.quests:
        L.append("[setup]")
        L.append("quests_rewarded = [3523]   # the quest before Extinguishing the Idol (One only)")
        L.append("quests_absent = [3525]")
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




# ---------------------------------------------------------------- shared constants and blocks
# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz -4659.6 -2524.2 81.4 1"  # map 1, the landing of areatrigger 444, 14 yd from areatrigger 442 (SHEET 1.3)
UNBIND = ".instance unbind 129"
LINE_ATT = "attack start by %d on player"
GM_OFF = [say(".gm off"), w(1), say(".gm visible on"), w(1)]
GONG = 32045
GONG_AT = ".go xyz 2549.5 858.5 51.5 129"  # 3 yd from the Gong (2552.44 856.98 51.50)
GPS = "FALLBACK, a GM read: its reply lands in chat inside the windows below, so the silence there is read, not assumed"
RIT_LINE = "Okay, here we go"  # Belnistrasz's START_RIT line: the ritual's clock starts here
POINT22 = ".go xyz 2547.2 977.5 50.0 129"  # script_waypoint 8516 point 22: 30-42 yd from every spawner
POINT24 = ".go xyz 2575.6 950.1 52.8 129"  # point 24, where he kneels
NEXT_TO_HIM = ".go xyz 2577 952 53 129"  # beside him, for the kills
BEL_HOP = ".go creature 87171"


def use_obj(guid, c=None):
    """CMSG_GAMEOBJ_USE on an object by guid: the locked Gong is no `click` target (a35, 2026-10-07: "no service on gameobject")."""
    return A({"use": {"object": guid}}, c)


FIEND_B = FLOOR.go(129, 2541.0, 880.0, 48.0, "FIEND_B")  # 7 yd from summon point B (2546.3 887.5), on the B group's wander ground (FD2: z 50 was 2.30 yd over the floor 47.70)
FIEND_A = ".go xyz 2508.0 848.0 49.0 129"  # 7 yd from summon point A (2502.6 844.1), on the A group's wander ground


def fiend_kill(mk):
    """One Tomb Fiend dies to a GM hit; the death is waited for (a missed kill stops the card here, not at the next ring)."""
    return [pick_alive("Tomb Fiend"), w(0.5), mark(mk),
            say(GM_HIT % 1600, "FALLBACK: a Tomb Fiend (1597 HP) dies to a GM hit; its death adds one to the count"),
            wait_for("wire", "hp- 7349 0/", 5, after=mk), w(1)]


def idat(after, n, quote, within=3, premise=False, **kw):
    return E("Instance data 1 = %d" % n, "chat", after=after, within=within, mn=1, premise=premise, quote=quote, **kw)


def kill(name, entry, mk, dmg, wait=8):
    """A GM kill in the spell form: the pick is waited for first (a Lua `.damage` hits the old selection), the hit is
    `.damage <dmg> 1 585` (dmg a little over the unit's health_max, the lab’s read of 2026-11-01)."""
    return [pick_alive(name), w(0.5), mark(mk),
            say(GM_HIT % dmg, "FALLBACK: the killing blow is a GM hit (spell form: One does not swing)"),
            wait_for("wire", "hp- %d 0/" % entry, wait, after=mk)]


def pull(name, entry, mk, since):
    """`since`: the step's mark. One lands at the boss with GM on; `.gm off` pulls him; the GM hit is the fallback pull."""
    return [pick_alive(name), w(0.5), mark(mk),
            say(GM_HIT % 1, "FALLBACK: the pull is a GM hit, if `.gm off` has not pulled him already"),
            wait_for("wire", LINE_ATT % entry, 8, after=since)]


def hp_to(name, pct, mk_before, mk_reached, dmg):
    """GM hits (spell form) every 2 s until the unit is under pct %; mk_reached is the moment it is. dmg is small enough to
    land inside the HP range of the event that is read, not past it."""
    n = esc(name)
    cond = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
            "return UnitHealth('target')*100/UnitHealthMax('target') < %d" % (n, n, pct))
    return [mark(mk_before), until(cond, every=2, mx=40, mk=mk_reached, sayc=GM_HIT % dmg,
                                   c="FALLBACK: the HP step is a GM hit (spell form), every 2 s until under %d %%" % pct)]


def new_instance(tag, hop_cmd=None, hop_why="", seen=None, seen_within=25):
    """Out of the Downs, unbound from outside, then (if hop_cmd) a new instance by the hop. Marks out<tag>, in<tag>.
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


def lab_proof(name):
    """`lab = false` is judged on the reply to a `.npc aiinfo` said right after the mark `ai` (a release build has no knob line)."""
    return [gm_pick(name), w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Razorfen Downs has no knob boss)"),
            say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def lab_near():
    """The lab proof on the nearest hostile unit (the trash at the Gong has no fixed name)."""
    return [lua("ClearTarget() TargetNearestEnemy() return 'near='..tostring(UnitName('target'))", "a GM pick: the nearest trash"),
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Razorfen Downs has no knob boss)"),
            say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def world_proof(cls, mk, why):
    """A premise on the reply of a `.npc aiinfo` read at `mk`: the C++ class or CreatureEventAI (the RFK 9.1 rule)."""
    return E(cls, "chat", any_=["CreatureEventAI"], after=mk, within=3, mn=1, premise=True,
             quote="%s; neither, and the world cannot be judged" % why)


def kill_around(keep, ticks=24, radius_note="28 yd"):
    """GM-kill every living hostile unit within reach of One except `keep` (the boss): TargetNearestEnemy skips corpses. Two
    phases a tick pair apart because the server's selection follows the client's a frame late: pick, then read and hit."""
    code = ("if trtK == 1 then trtK = 0 if UnitExists('target') and UnitName('target') ~= '%s' and not UnitIsDead('target') "
            "and CheckInteractDistance('target', 4) then SendChatMessage('.damage 50000 1 %d', 'SAY') end return false end "
            "trtK = 1 TargetNearestEnemy() return false" % (esc(keep), GM_HIT_SPELL))
    return [lua("trtK = 0 ClearTarget() return 'neighbours'"),
            until(code, every=0.7, mx=ticks,
                  c="FALLBACK, setup: what stands within %s of the boss dies to GM hits, so the boss alone is pulled" % radius_note),
            w(1), clear_target()]


def setup_step(hop_cmd, hop_why, seen=None, after_hop=(), more_checks=(), text=None):
    """Setup, a control step: GM and god on, out, unbound, a new instance by the hop, then the caller's `after_hop` actions
    (trash, lab proof, world proof)."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    a, checks = new_instance("", hop_cmd, hop_why, seen)
    acts += a + list(after_hop)
    checks += list(more_checks)
    return Step("Setup", text or "a new Razorfen Downs instance at the card's spot; the units that would reach One die to GM hits",
                acts, checks, control=True)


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


def add(cid, group, title, steps, est, world, header=None, rows_note=None, timeout=None, quests=False):
    CARDS.append(Card(cid, group, title, steps, est, world, header, rows_note, timeout, quests))


RFD_ROWS = ("rfd-rows (trt d6-wip, GO with the D12 recheck at ed9ff938) is the rows package that makes D1-D4, D8, D11 and D12 "
            "equal to the C++; whether a world carries it is the lab’s to say (SHEET 6.1, point 12), and it shows only after a world "
            "restart. Until then BE13 (D2), BE16 (D3), BE31 (D11) and BE34 (rows D12) are red on a rows world.")


# ================================================================ rfd-gong (G1-G14, TK1-TK3)
def gong_steps():
    na, nc = new_instance("", GONG_AT, "into the Downs 3 yd from the Gong", None)
    setup_acts = na + lab_near() + [
        say(".aoedamage 50000 40", "FALLBACK, setup: the trash round the Gong dies to the GM's `.aoedamage` (GM on: it hits all in reach)"),
        w(2), say(".aoedamage 50000 40"), w(2), say(".combatstop One", "FALLBACK, setup: what the sweep pulled lets go of One"), w(2),
        clear_target(), w(0.5), mark("g0"), say(".debug instancedata 1"), w(2)]
    setup = Step("Setup", "a new Razorfen Downs instance at the Gong; the trash round it dies to GM hits; the count is read",
                 [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)] + setup_acts,
                 nc + [idat("g0", 0, "G1: a new instance: the Gong's count is 0 (slot 1); otherwise cannot judge", premise=True)],
                 control=True)

    a = GM_OFF + [mark("r1"), click_obj(GONG, "the player rings the Gong (G2): a click from 3 yd"), w(1), shot("gong"), w(0.5),
                  mark("d1"), say(".debug instancedata 1"), w(2.5),
                  mark("u2"), use_obj(GONG, "a second ring on the locked Gong: a use (CMSG_GAMEOBJ_USE); the server drops it on "
                                            "NO_INTERACT before any distance check (SpellHandler.cpp:311); a `click` refuses a locked Gong"),
                  w(1.5), mark("d2"), say(".debug instancedata 1"), w(2),
                  say(".gm on", "FALLBACK: the Fiends do not aggro a GM, so the wave stays alive and the Gong's count stays"), w(1),
                  w(5.5), w(16)]
    c = [idat("d1", 1, "G2: one ring: the count is 1", within=4),
         idat("d2", 1, "G3: the Gong locked at 1: the second use changed nothing, the count is still 1", within=4),
         E("seen 7349 hp 1597/1597", after="r1", within=6, mn=8, mx=8, quote="G4: wave 1 is eight Tomb Fiends (1597 HP each)"),
         E("seen 7349 hp 1597/1597 at 249", any_=["seen 7349 hp 1597/1597 at 250"], after="r1", within=6, mn=4, mx=4,
           quote="G4: four of them near summon point A (2502.6 844.1: x 2497-2507)"),
         E("seen 7349 hp 1597/1597 at 254", any_=["seen 7349 hp 1597/1597 at 255"], after="r1", within=6, mn=4, mx=4,
           quote="G4: four near summon point B (2546.3 887.5: x 2541-2551)"),
         E("move 7349 run", after="r1", within=8, mn=4, quote="G5: they run to the gather point (at least four run lines)"),
         E("move 7349", after="r1+14", within=16, mn=1,
           quote="G6 (D4): from r1+14 to r1+30 a Fiend moves again (the template's random walk back toward its summon point); "
                 "red on a rows world until a35's 'stops wandering' step is dropped (SHEET 8.4)")]
    ring1 = Step("Ring 1", "One rings the Gong: the count is 1, the Gong locks; eight Tomb Fiends run to the gather point (G2-G6, G14)", a, c)

    # Round 1 (SHEET 9.2): by r1+30 the wave has walked back to its two summon points (G6), four round A, four round B. From the
    # Gong the B group (32-38 yd) was killed, the A group (45-50 yd) was not: TargetByName gave the nearest Fiend, a corpse, and the
    # tab found no living one in reach, so the count stayed 5. The kills are now made from beside each group, each one waited for.
    a = [pick_alive("Tomb Fiend"), w(0.5), mark("ai2"), say(".npc aiinfo", "FALLBACK, a GM read: the world proof"), w(2),
         clear_target(), say(FIEND_B, "FALLBACK: beside summon point B, where four Fiends wander (G6)"), w(2)]
    for i in range(1, 8):
        if i == 5:
            a += [clear_target(), say(FIEND_A, "FALLBACK: beside summon point A, where the other four wander"), w(2)]
        a += fiend_kill("f%d" % i)
    a += [clear_target(), mark("d3"), say(".debug instancedata 1"), w(2),
          say(GONG_AT, "FALLBACK: back at the Gong, 3 yd, for the use"), w(2)] + GM_OFF + [
        mark("u3"), use_obj(GONG, "a use at count 8: still locked (G7)"), w(1.5),
        say(".gm on", "FALLBACK: the Fiends do not aggro a GM"), w(1), mark("d4"), say(".debug instancedata 1"), w(2),
        say(FIEND_A, "FALLBACK: back beside summon point A for the last Fiend"), w(2)] + fiend_kill("f8") + [
        clear_target(), mark("d5"), say(".debug instancedata 1"), w(2),
        say(GONG_AT, "FALLBACK: back at the Gong, 3 yd, for the second ring"), w(2)]
    c = [world_proof("npc_tomb_creatureAI", "ai2", "a Tomb Fiend runs the module's class (a C++ world) or EventAI (a rows world): "
                                                    "the line names the mode this run played"),
         idat("d3", 8, "G7: seven dead: the count is 8"),
         idat("d4", 8, "G7: the Gong is still locked at 8: a use changed nothing, the count is still 8"),
         idat("d5", 9, "G8: the eighth dead: the count is 9, the Gong usable")]
    fiends = Step("Fiends", "seven Tomb Fiends die to GM hits: the count 8 and the Gong still locked; the eighth: the count 9 (G7, G8)", a, c)

    a = GM_OFF + [mark("r2"), click_obj(GONG, "the player rings the Gong again (count 10)"), w(1.5), mark("d6"),
                  say(".debug instancedata 1"), w(5), mark("a1"),
                  say(".aoedamage 1 40", "FALLBACK: one point of damage makes the Reavers fight One (a35's idiom: they do not aggro a level 60)"),
                  w(12)]
    c = [idat("d6", 10, "G9: the second ring: the count is 10"),
         E("seen 7351 hp 4769/4769", after="r2", within=6, mn=4, mx=4, quote="G9: wave 2 is four Tomb Reavers (4769 HP each)"),
         E("seen 7351 hp 4769/4769 at 249", any_=["seen 7351 hp 4769/4769 at 250"], after="r2", within=6, mn=2, mx=2,
           quote="G9: two near summon point A"),
         E("seen 7351 hp 4769/4769 at 254", any_=["seen 7351 hp 4769/4769 at 255"], after="r2", within=6, mn=2, mx=2,
           quote="G9: two near summon point B"),
         E("start 745 by 7351", after="a1", within=12, mn=1,
           quote="G10: a Reaver casts Web (745) on its victim, first after 5-8 s of the fight")]
    ring2 = Step("Ring 2", "the second ring: the count is 10, four Tomb Reavers; they fight One and cast Web (G9, G10)", a, c)

    # Round 1 (SHEET 9.2): `.gm on` and `.combatstop` before the kills would send the Reavers home to points A and B, 32-50 yd
    # off, the Fiends' trap; they die while they still stand round One, each death waited for, and only then does the fight end.
    a = []
    for i in range(1, 5):
        a += [pick_alive("Tomb Reaver"), w(0.5), mark("rv%d" % i),
              say(GM_HIT % 4800, "FALLBACK: a Tomb Reaver (4769 HP) dies to a GM hit while it fights One; its death adds one to the count"),
              wait_for("wire", "hp- 7351 0/", 5, after="rv%d" % i), w(1)]
    a += [say(".gm on", "FALLBACK: the fight is over, Tuten'kash is not pulled yet"), w(1), say(".combatstop One"), w(1),
          clear_target(), mark("d7"), say(".debug instancedata 1"), w(2)]
    reavers = Step("Reavers", "four Tomb Reavers die to GM hits: the count 14, the Gong usable (G11)", a,
                   [idat("d7", 14, "G11: four Reavers dead: the count is 14, the Gong usable")])

    a = GM_OFF + [mark("r3"), click_obj(GONG, "the player rings the Gong a third time (count 15)"), w(1.5), mark("d8"),
                  say(".debug instancedata 1"), w(2), say(".gm on", "FALLBACK: Tuten'kash is not pulled yet"), w(3)]
    c = [idat("d8", 15, "G12: the third ring: the count is 15, the Gong locked"),
         E("seen 7355 hp 17442/17442 at 250", after="r3", within=6, mn=1,
           quote="G12: Tuten'kash (17442 HP) appears at summon point A (x 2500-2507)")]
    ring3 = Step("Ring 3", "the third ring: the count is 15 and Tuten'kash stands at point A (G12)", a, c)

    a = [say(FLOOR.go(129, 2506.5, 846.5, 47, "4 yd from point A"), "FALLBACK: 4 yd from point A, so the fight starts where he stands, not after a 50 yd walk"),
         w(2), pick("Tuten'kash"), w(0.5), mark("ta"), say(".list auras"), w(3), clear_target(), w(0.5)] + GM_OFF
    a += pull("Tuten'kash", 7355, "p", "s6") + [w(16)]
    a += kill("Tuten'kash", 7355, "d", 17500) + [w(2),
          say(GONG_AT, "FALLBACK: back at the Gong, 3 yd"), w(3), mark("u4"),
          use_obj(GONG, "a use after his death: the Gong stays locked (G13)"), w(1.5), mark("d9"), say(".debug instancedata 1"), w(2)]
    c = [E("id: 8876 eff: 0 type: ", "chat", after="ta", within=4, mn=1, quote="TK1: the template aura 8876"),
         E("id: 12254 eff: 0 type: ", "chat", after="ta", within=4, mn=1, quote="TK1: the template aura 12254"),
         E(LINE_ATT % 7355, after="s6", within=12, mn=1, premise=True, quote="Tuten'kash fights One (the pull); otherwise cannot judge"),
         E("start 12252 by 7355", after="p", within=6, mn=1, quote="TK2: Web Spray (12252), first cast 3-5 s into the fight"),
         E("start 12252 by 7355", after="p", within=16, mn=2, quote="TK2: and again, two in 16 s (every 6-8 s)"),
         E("start 12255 by 7355", after="p+8", within=7, mn=1, quote="TK3: Curse of Tuten'kash (12255), first cast 9-14 s into the fight"),
         E("hp- 7355 0/", after="d", within=10, mn=1, premise=True, quote="Tuten'kash dies to the GM hit"),
         idat("d9", 15, "G13: nothing unlocks the Gong above 15: after his death the count is still 15", within=4)]
    tk = Step("Tuten'kash", "Tuten'kash: his template auras, Web Spray, the Curse; he dies and the Gong stays locked (TK1-TK3, G13)", a, c)
    return finish(setup, [ring1, fiends, ring2, reavers, ring3, tk])


add("rfd-gong", "_events", "Razorfen Downs: the Gong, its three waves and Tuten'kash (G1-G14, TK1-TK3)", gong_steps(), 420, "both",
    header=["G14 (the Gong's own use animation) is an eyes clause: the shot `gong` one second after the ring (D5: the rows world plays the "
            "goober's default use, the C++ never does). G6 (D4) is red on a rows world until rfd-rows "
            "(it drops a35's 'stops wandering' step) is applied (SHEET 8.4). The Fiends and Reavers are killed one by one in the spell form, small steps; the Gong is rung by a click while "
            "it is usable and by a `use` while it is locked.",
            "the lab’s read of 2026-11-01 (SHEET 6.1): the Gong's spawn time is 0 on every world, boss health_max as the SHEET lists it."],
    timeout=600)


# ================================================================ rfd-reload (L1-L3)
RELOAD_UNLOAD_DELAY_MS = 20000  # the most `Instance.UnloadDelay` may be on the world for this card
RELOAD_WAIT = 30  # s outside the instance: RELOAD_UNLOAD_DELAY_MS plus 10 s for the map tick and the unload itself
EXIT_AT = (2593.94, 1124.64)  # areatrigger 444's centre, map 129 (the exit)
ENTRY_AT = (-4666.52, -2536.82)  # areatrigger 442's centre, map 1 (the entrance)
LANDING = ".go xyz 2593.7 1111.2 51.0 129"  # just inside the entrance, 13 yd from areatrigger 444
RELOAD_CONF = ("NEEDS `Instance.UnloadDelay <= %d` in the world's mangosd.conf (release default 1800000; i2 and i3 have 20000, "
               "i1, w1 and w2 have 1800000 by the lab’s read of 2026-11-01): a lab conf value set by the lab, never in a release conf. One "
               "leaves the bound instance, waits %d s outside and enters again; the empty map has unloaded and the entry builds a "
               "new map. No lab build is needed. If the map did not unload, the load marker (a summoned Rabbit, never saved) is "
               "still there and the control step makes the card \"cannot judge: Instance.UnloadDelay too long on this world\", "
               "never red." % (RELOAD_UNLOAD_DELAY_MS, RELOAD_WAIT))
MARKER_LUA = ("TargetByName('Rabbit', true) local r = UnitName('target') ClearTarget() if r == 'Rabbit' then return 'marker=present' end "
              "return 'marker=none'")


def reload_steps():
    na, nc = new_instance("", GONG_AT, "into the Downs 3 yd from the Gong", None)
    setup = Step("Setup", "a new instance; the Gong is rung once (count 1, the Fiends spawn); a Rabbit marks the map",
                 [mark("s0"), say(".gm on"), w(1), say(".god on"), w(1)] + na + lab_near() + [
        say(".aoedamage 50000 40", "FALLBACK, setup: the trash round the Gong dies to the GM's `.aoedamage`"), w(2),
        say(".aoedamage 50000 40"), w(2), say(".combatstop One"), w(2), clear_target(), w(0.5)] + GM_OFF + [
        mark("r"), click_obj(GONG, "the player rings the Gong once: count 1, the Fiends spawn"), w(2),
        say(".gm on", "FALLBACK: the Fiends do not aggro a GM"), w(1),
        mark("g1"), say(".debug instancedata 1"), w(2),
        mark("mk"), say(LANDING, "FALLBACK, setup: the entrance, where the Rabbit is summoned (it is a marker, not the mechanic)"), w(4),
        say(".npc summon 721", "FALLBACK, setup: a Rabbit (entry 721, no spawn on map 129) as the load marker: a summon is not saved"),
        w(3), lua(MARKER_LUA), w(1)],
                 nc + [idat("g1", 1, "the ring wrote slot 1 = 1; otherwise cannot judge", premise=True),
                       E("marker=present", "lua", after="mk", within=14, mn=1, premise=True,
                         quote="the Rabbit stands before the unload; otherwise cannot judge")],
                 control=True)
    out = Step("Out", "One walks out through the exit, still bound, and waits outside while the empty map unloads", GM_OFF + [
        walk_to(*EXIT_AT, c="a player's walk into areatrigger 444 (the exit): out to map 1, still bound"),
        until("return not IsInInstance()", every=1, mx=20, mk="out2"),
        until("return not IsInInstance()", every=8, mx=3, sayc=OUTSIDE,
              c="FALLBACK, setup: a GM port out, said only if the walk did not take One through the exit"),
        w(RELOAD_WAIT, "outside, the instance empty: Instance.UnloadDelay (<= %d ms on this world) runs out and the map unloads"
          % RELOAD_UNLOAD_DELAY_MS)], [])
    inn = Step("In", "One walks back in through the entrance: a new map loads", [
        mark("re0"), walk_to(*ENTRY_AT, c="a player's walk into areatrigger 442 (the entrance): back into the bound instance"),
        until("return IsInInstance()", every=1, mx=20, mk="re"),
        until("return IsInInstance()", every=8, mx=3, sayc=LANDING,
              c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
        lua("if IsInInstance() then return 'rfd-reload: inside' end return 'rfd-reload: outside'", "where One is: the control step reads it"),
        w(10)], [])
    gong = Step("The gong", "after the load the count is 0 and the Gong rings again: the Fiends come (L1-L3)", [
        say(GONG_AT, "FALLBACK, setup: the Gong, 3 yd"), w(5), mark("g0"), say(".debug instancedata 1"), w(2)] + GM_OFF + [
        mark("r2"), click_obj(GONG, "the player rings the Gong after the load"), w(2), mark("g2"), say(".debug instancedata 1"), w(6)], [
        idat("g0", 0, "L1: the count is 0 after the load (it was 1; nothing is saved, slot 1 is TRANSIENT on the rows)", within=4),
        idat("g2", 1, "L2: the Gong is usable after the load: one ring, the count is 1", within=4),
        E("seen 7349", after="r2", within=8, mn=8, quote="L3: the ring after the load brings wave 1 again (eight Tomb Fiends)")])
    ctl = Step("The load (control)", "the map One entered after the wait is a new one (the Rabbit marker is gone); "
                                     "otherwise Instance.UnloadDelay is too long on this world and the card cannot judge", [
        mark("sc"), say(LANDING, "FALLBACK: back to the marker's spot"), w(6), lua(MARKER_LUA), w(1)], [
        state(E("rfd-reload: inside", "lua", after="re0", within=120, mn=1,
                quote="One is back inside the bound instance after the walk into the entrance (or its marked GM port); "
                      "otherwise nothing after the load was read and the card cannot judge")),
        state(E("marker=none", "lua", after="sc", within=10, mn=1,
                quote="the Rabbit is gone: the map One entered is a new one. Still there: the map did not unload in the %d s "
                      "outside, Instance.UnloadDelay too long on this world (the card needs <= %d ms); the card cannot judge"
                      % (RELOAD_WAIT, RELOAD_UNLOAD_DELAY_MS)))], control=True)
    return finish(setup, [out, inn, gong]) + [ctl]


add("rfd-reload", "_events", "Razorfen Downs: the state after a load, the count 0 and the Gong usable again (L1-L3)",
    reload_steps(), 210, "both",
    header=[RELOAD_CONF, "Runs on i2 and i3 only (Instance.UnloadDelay 20000)."])


# ================================================================ the escort cards (Belnistrasz)
BEL = "Belnistrasz"
BEL_GUID = 87171
SWEEP_PTS = ((2570.69, 753.57, 55.0), (2530.08, 797.48, 46.5), (2495.25, 789.41, 40.0), (2486.64, 826.65, 44.0),
             (2538.96, 877.36, 48.0), (2544.29, 909.12, 46.8), (2522.69, 933.55, 48.0), (2540.23, 973.34, 50.5),
             (2558.75, 969.24, 51.0), (2577.0, 947.0, 53.5))
BOAR_X = 2540  # Belnistrasz's .gps X under this on the walk: the Withered Battle Boar is summoned (BE26)
# BE26: his mana (current and max) from his first Fireball. Fireball 9053 (90) and Frost Nova 11831 (75) are spell level 20 with
# SPELL_ATTR_LEVEL_DAMAGE_CALCULATION: Spell::CalculatePowerCost (Spell.cpp:7227-7228) divides by 1.117*20/36 - 0.1327 for his
# level 36, so 184 and 153; CreatureAI::CanCastSpell (C++, CreatureAI.cpp:68) and Spell::CheckPower (rows) both read that cost.
BEL_MANA = 170
RFD_LUA = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'CHAT_MSG_SYSTEM' then local a, b, x, y = string.find(tostring(arg1), 'X: ([%d%.%-]+) Y: ([%d%.%-]+)') "
    "if x then trtX = tonumber(x) trtY = tonumber(y) local c, d, z = string.find(tostring(arg1), 'Z: ([%d%.%-]+)') "
    "if z then trtZ = tonumber(z) end end "
    "else trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end trtLog = '' return 'watch' end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtqf() if QuestFrameDetailPanel:IsVisible() then return 'qf=' .. tostring(GetTitleText()) end "
    "if QuestFrameGreetingPanel:IsVisible() then return 'qf=' .. tostring(GetAvailableTitle(1)) end "
    "if GossipFrame:IsVisible() then return 'qf=' .. tostring(GetGossipAvailableQuests()) end return 'qf=none' end "
    "function trtq() for i = 1, GetNumQuestLogEntries() do local t, l, tag, h, c, done = GetQuestLogTitle(i) "
    "if t == 'Extinguishing the Idol' then if done == 1 then return 'qlog done=1' end if done == -1 then return 'qlog failed=1' end "
    "return 'qlog done=nil failed=0' end end return 'qlog absent' end "
    "function rfdabandon() for i = 1, GetNumQuestLogEntries() do local t, l, tag, h = GetQuestLogTitle(i) "
    "if t == 'Extinguishing the Idol' then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'abandoned' end end "
    "return 'abandon: absent' end "
    "function rfdwalk(hop, mode) if UnitName('target') ~= 'Belnistrasz' then ClearTarget() TargetByName('Belnistrasz', true) return false end "
    "if not CheckInteractDistance('target', 4) then SendChatMessage(hop, 'SAY') return false end "
    "FollowUnit('target') SendChatMessage('.gps', 'SAY') "
    "if mode == 1 and trtX and trtX < @BOARX@ and not trtB then trtB = 1 SendChatMessage('.npc summon 7333', 'SAY') return true end "
    "if mode == 2 and ((trtX and math.abs(trtX - 2547.2) < 9 and math.abs(trtY - 977.5) < 9) or trtheard('Okay, here we go')) then "
    "SendChatMessage('@P22@', 'SAY') return true end return false end return 'helpers'").replace("@BOARX@", str(BOAR_X)).replace("@P22@", POINT22)


# corpse-safe: TargetByName takes the nearest unit of the name, a corpse too (round 1, SHEET 9.2: rfd-belnistrasz-fail read
# `bel=found` off his corpse); a dead Belnistrasz reads `bel=dead`, so no `bel=found`/`bel=nil` clause takes it
BEL_READ = ("ClearTarget() TargetByName('Belnistrasz', true) if UnitName('target') == nil then return 'bel=nil' end "
            "if UnitIsDead('target') then return 'bel=dead' end return 'bel=found'")


def sel_bel():
    return lua("ClearTarget() TargetByName('Belnistrasz', true) return 'sel '..tostring(UnitName('target'))")


def bel_proof():
    """Lab proof + world proof + the flags at Belnistrasz (the reply to one `.npc aiinfo`, one `.npc info`)."""
    return [gm_pick(BEL), w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Razorfen Downs has no knob boss); "
                                           "the same reply names the AI class (the world proof)"),
            say(".npc aiinfo"), w(2), mark("f0"), say(".npc info", "FALLBACK, a GM read: his flags before the accept"), w(2),
            clear_target(), w(0.5)]


def bel_setup(tag, text):
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    a, checks = new_instance("", ".go creature %d" % BEL_GUID, "into the Downs at Belnistrasz (the walk through the Downs is not what is tested)", 8516)
    acts += a + [lua(RFD_LUA, "the card's chat watcher, quest and follow helpers"), w(1)] + bel_proof()
    checks += [world_proof("npc_belnistraszAI", "ai", "Belnistrasz runs the module's escort class (a C++ world) or EventAI (a rows world): "
                                                      "the line names the mode this run played"),
               E("npcFlags: 2.", "chat", after="f0", within=3, mn=1, premise=True,
                 quote="BE1: before the accept Belnistrasz is a questgiver (npc flags 2); otherwise cannot judge")]
    return Step("Setup", text, acts, checks, control=True)


def sweep_step():
    a = [say(".gm off", "setup: the path is swept as a non-GM, so `.aoedamage` kills what a non-GM may attack and spares Belnistrasz (faction 35)"),
         w(1), say(".god on"), w(1)]
    for i, (x, y, z) in enumerate(SWEEP_PTS):
        a += [say(".go xyz %.2f %.2f %.1f 129" % (x, y, z), "FALLBACK, setup: the trash on the path dies to the GM's `.aoedamage` (not tested here)" if i == 0 else None),
              w(2), say(".aoedamage 50000 50"), w(2), say(".aoedamage 50000 50"), w(1)]
    a += [say(".combatstop One", "FALLBACK, setup: what the sweep pulled lets go of One"), w(2),
          say(".go creature %d" % BEL_GUID, "FALLBACK, setup: back at Belnistrasz"), w(5), say(".gm visible on"), w(2),
          until("return not UnitAffectingCombat('player')", every=2, mx=10, mk="oc", sayc=".combatstop One",
                c="FALLBACK, setup: out of combat before the accept"),
          lua("return 'combat='..tostring(UnitAffectingCombat('player'))"), w(1)]
    return Step("Sweep", "the path to the Idol is swept with the GM's `.aoedamage` (setup), One is back at Belnistrasz out of combat", a,
                [E("combat=nil", "lua", after="oc", within=6, mn=1, premise=True, quote="One is out of combat when the quest is taken; otherwise cannot judge")],
                control=True)


def accept_actions(q):
    """The click, the offer read (BE1), the accept. `q` is the click's mark."""
    return [mark(q), click(BEL_GUID, "the player clicks Belnistrasz (the questgiver)"),
            until("return QuestFrameDetailPanel:IsVisible() or QuestFrameGreetingPanel:IsVisible() or GossipFrame:IsVisible()", every=1, mx=8),
            w(1), lua("return trtqf()"), w(0.5),
            until("return trtaccept() == 'accepted'", every=2, mx=12, mk=q + "acc"), w(2), sel_bel(), w(1)]


def escort_steps():
    setup = bel_setup("", "a new Razorfen Downs instance at Belnistrasz; the world and his flags are read")
    sweep = sweep_step()
    a = [lua("return trtwatch()", "the watcher hears the monsters' chat and the `.gps` replies from here on")] + accept_actions("q") + [
        w(3), mark("f1"), say(".npc info", "FALLBACK, a GM read: his flags after the accept"), w(2), shot("accepted"), w(0.5),
        mark("qa"), lua("return trtq()"), w(1)]
    a += [sel_bel(), w(1),
          until("return rfdwalk('.go creature %d', 1)" % BEL_GUID, every=3, mx=70, mk="bo",
                c="FALLBACK: One follows him by FollowUnit; when he is more than 28 yd ahead one `.go creature` hop; at X < %d (the walk's "
                  "tenth point) a Withered Battle Boar is summoned at One's position (BE26)" % BOAR_X),
          # round 2 (SHEET 9.3): on i2 the pick ran 0.06 s before the summon streamed and `.modify hp` hit a boar 173 yd away
          wait_for("wire", "seen 7333", 4, after="bo"), w(0.5), pick_alive("Withered Battle Boar"), w(0.5),
          say(".modify hp 5000", "FALLBACK, setup: the boar lasts the windows below (1521 HP falls to his Fireballs in about 40 s)"), w(0.5),
          sel_bel(), w(0.5),
          # round 2 (SHEET 9.3): a nova try inside a Fireball's 3 s cast fails and its 10-15 s timer is reset anyway, and after 5-6
          # Fireballs he is out of mana for both: over 10 runs the first try cast 5 times. Round 3 (SHEET 9.4): both spells carry
          # SPELL_ATTR_LEVEL_DAMAGE_CALCULATION, so their cost is scaled by his level 36 (Spell.cpp:7227-7228): Fireball 9053 costs
          # 184, Frost Nova 11831 153, not the template's 90 and 75 (80 mana stopped both). Mana and max at BEL_MANA (153..183):
          # no Fireball can start (the in-combat regen stops at the max), the one in its cast fails the power check at its end,
          # and the nova's next try casts; his mana is put back after the nova
          wait_for("wire", "start 9053 by 8516", 6, after="bo"), mark("mn"),
          say(".modify mana %d %d" % (BEL_MANA, BEL_MANA),
              "FALLBACK, setup: his mana under a Fireball's scaled cost (184), over a Frost Nova's (153) (BE26)"), w(0.5),
          say(".gps", "FALLBACK, a GM read: his place, and the chat line the forbids below need inside their window"),
          wait_for("wire", "start 11831 by 8516", 26, after="mn"), w(0.5),
          say(".modify mana 1097", "FALLBACK, setup: his mana back to the template's 1097"), w(1), say(".gps"), w(4),
          say(".aoedamage 50000 12", "FALLBACK: the boar dies to the GM's `.aoedamage` if the walk's fight has not killed it"),
          w(1), say(".combatstop One"), w(1)]
    c = [E("All right, stay close", "chat", after="q", within=20, mn=1, quote="BE2: accepting: 'All right, stay close...' (C++ esc:279-287; rows bel:140)"),
         E("qf=Extinguishing the Idol", "lua", after="q", within=20, mn=1, quote="BE1: he offers 3525 once 3523 is rewarded: the quest frame shows it"),
         E("Faction Template: 250.", "chat", after="f1", within=3, mn=1, quote="BE3: faction 250 while he walks"),
         E("npcFlags: 0.", "chat", after="f1", within=3, mn=1, quote="BE3: no npc flags while he walks"),
         E("move 8516", after="q", within=10, mn=1, quote="BE4: he walks the path"),
         E("seen 7333", after="bo", within=4, mn=1, premise=True, quote="the boar stands (BE26); otherwise cannot judge"),
         E("start 9053 by 8516", after="bo", within=6, mn=1, quote="BE26: Fireball 9053 at the boar, first cast about 1 s into the fight"),
         E("start 11831 by 8516", after="mn", within=26, mn=1,
           quote="BE26: Frost Nova 11831 (timer 6 s, then 10-15 s); a try inside a Fireball's 3 s cast fails and the timer is reset "
                 "anyway (esc:250-264, rows 851604 the same), so his mana is held at %d from his first Fireball (mark `mn`): "
                 "under Fireball's level-scaled 184, over the nova's 153 (Spell.cpp:7227-7228), no Fireball can cast, the nova can"
                 % BEL_MANA),
         F("You'll rue the day", "chat", after="bo", within=12, quote="BE27: on the walk no aggro line (the line is for the ritual only)"),
         F("look sharp, friends", "chat", after="bo", within=12, quote="BE27: on the walk no aggro line (the second line)")]
    walk = Step("Escort", "One accepts 3525 (the READY line, faction 250, no flags), follows him; a boar on the walk gets a Fireball and a Frost Nova; no aggro line (BE1-BE4, BE26, BE27)", a, c)

    # ---- the ritual: One stays at point 22 for waves 1 and 2, at point 24 for 3, 4, 5 and Plaguemaw
    a = [until("return rfdwalk('.go creature %d', 2)" % BEL_GUID, every=3, mx=60,
               c="FALLBACK: he is followed to point 22 (the .gps within 9 yd of 2547.2 977.5); One then hops there and stays: 30-42 yd from every "
                 "spawner, past the wave's 15 yd player search, so wave 1 and 2 go for him"),
         wait_for("chat", RIT_LINE, 90), mark("rit"), w(0.5), sel_bel(), w(1), say(".gps", "FALLBACK, a GM read: where he stopped (BE5)"), w(1),
         # wave 1 (+2). Round 1 (SHEET 9.2): a wave left on him 6-8 s took him from 1328 to 88 HP (i1), and wave 2 killed him on i1,
         # i2 and w1; each wave now dies 1.5 s after its first hit on him (the aggro line, the kneel shot), on the hit, not a clock.
         wait_for("wire", "seen 8611", 8, after="rit"), mark("sp1"),
         wait_for("wire", "hp- 8516", 8, after="sp1"), A({"face": "target"}), shot("kneel"), w(0.5),
         mark("w1"), say(".go xyz 2577 952 53 129", "FALLBACK, setup: beside him, to kill the wave: it was meant for him, not One"), w(1),
         say(".aoedamage 50000 35"), w(2), say(".combatstop One"), w(1), say(POINT22, "FALLBACK, setup: back at point 22"), w(2), sel_bel(), w(1),
         say(".gps", "FALLBACK, a GM read: the chat line the `move` forbid below needs inside its window"), w(3),
         # wave 2 (+41)
         mark("m1"), wait_for("wire", "seen 8611", 50, after="m1"), mark("sp2"), wait_for("wire", "hp- 8516", 8, after="sp2"), w(0.5), mark("w2"),
         say(".go xyz 2577 952 53 129"), w(1), say(".aoedamage 50000 35"), w(2), say(".combatstop One"), w(1), say(POINT22), w(2),
         sel_bel(), w(1), say(".gps"), w(3),
         # waves 3, 4, 5 at point 24, the waves go for One
         mark("m2"), say(POINT24, "FALLBACK, setup: One at point 24 beside him: waves 3-5 and Plaguemaw go for One"), w(2)]
    for n, nxt in ((3, "m3"), (4, "m4"), (5, "m5")):
        mk = "m2" if n == 3 else "mm%d" % n
        if n != 3:
            a += [mark(mk)]
        a += [wait_for("wire", "seen 8611", 60, after=mk), w(6), mark("w%d" % n), say(".aoedamage 50000 35"), w(2), say(".combatstop One"), w(2)]
    a += [mark("m6"), wait_for("chat", "more minute", 60, after="m6"), mark("om"),
          wait_for("wire", "seen 7356", 60, after="om"), w(1), sel_bel(), w(0.5), say(".gps", "FALLBACK, a GM read: the chat line the Plaguemaw forbid needs inside its window"),
          w(3.5), mark("pmk"), pick_alive("Plaguemaw the Rotting"), w(0.5),
          say(GM_HIT % 18500, "FALLBACK: the killing blow is a GM hit (spell form); the wave of the ritual is not what the card tests here"),
          wait_for("wire", "hp- 7356 0/", 8, after="pmk"), w(1), sel_bel(), w(1), say(".gps"),
          w(1), mark("rend", "the bound of BE13's channel forbid (before the finish yell at +241)"),
          # round 2 (SHEET 9.3): on w2 the Ritual step's hold ended at rit+241.30 and the yell came 16 ms later: BE18's window
          # (its mark `rit` is this step's) was cut at the step's end. The yell, the brazier and the cheer shot are in this step now
          wait_for("chat", "we made it", 60, after="om"), mark("fin"), sel_bel(), w(1), A({"face": "target"}), shot("finish"), w(1.5)]
    c = [E("X: 2575.", "chat", after="rit", within=8, mn=1, quote="BE5: at point 24 (2575.6 950.1) he stops"),
         E("12774 by 8516", after="rit", within=5, mn=1, quote="BE6: +1 s Idol Shutdown 12774, channelled onto the Idol Oven Fire Target 8662 (spell_script_target 12774 -> 8662)"),
         E("seen 8611", after="rit", before="om", mn=5, mx=5, quote="BE7: five spawners before the one-minute yell"),
         E("seen 8611", after="om", within=60, mn=1, mx=1, quote="BE7: one spawner after the one-minute yell (Plaguemaw's)"),
         E("seen 7333", after="rit", anchor="seen 8611", within=3, mn=2, quote="BE8: the first spawner brings two Withered Battle Boars"),
         E("seen 7329", after="rit", anchor="seen 8611", within=3, mn=1, quote="BE8: and a Withered Quilguard"),
         E("seen 7335", after="rit", anchor="seen 8611", within=3, mn=1, quote="BE8: and a Death's Head Geomancer"),
         E("Three minutes left", "chat", after="rit+58", within=8, mn=1, literal=True, quote="BE9: +61 s 'Three minutes left'"),
         E("Just two minutes to go", "chat", after="rit+118", within=8, mn=1, literal=True, quote="BE9: +121 s 'Just two minutes to go'"),
         E("One more minute", "chat", after="rit+178", within=8, mn=1, literal=True, quote="BE9: +181 s 'One more minute'"),
         E("seen 7356", after="om", within=60, mn=1, quote="BE10: the last spawner brings Plaguemaw"),
         F("seen 7333", after="om", within=55, quote="BE10: and nothing else: no Battle Boar after the one-minute yell"),
         F("start 9053 by 8516", after="rit", within=235, quote="BE11: no Fireball during the ritual"),
         F("start 11831 by 8516", after="rit", within=235, quote="BE11: no Frost Nova during the ritual"),
         E("You'll rue the day you crossed me", "chat", any_=["look sharp, friends"], after="rit", within=75, mn=1, mx=1,
           quote="BE12: the first hit while he kneels: one of the two aggro lines, once (D9: wave 2 may say it again without rfd-rows)"),
         F("move 8516", after="w1", within=9, quote="BE13: wave 1 dead: he goes on channelling, he does not evade (D2: red on a rows world until rfd-rows)"),
         F("move 8516", after="w2", within=9, quote="BE13: wave 2 dead: the same"),
         F("aura- 8662 12774", after="w1", before="rend",
           quote="BE13: the channel is not broken: Idol Shutdown stays on the Idol Oven Fire Target to the end of the ritual (D2: the line "
                 "rows' evade interrupts it; 12774 lasts until removed, durationIndex 21)"),
         EYES("kneel", "BE14: he kneels and does not turn to the wave (D2)"),
         E("attack start by 7333 on player", after="m2", anchor="seen 8611", within=3, mn=1,
           quote="BE15: wave 3 goes for the nearest hostile player within 15 yd (One at point 24)"),
         E("seen 7356", after="om", within=60, mn=1, premise=True, quote="Plaguemaw stands; otherwise cannot judge BE16"),
         F("attack start by 7356 on player", after="om", anchor="seen 7356", within=4,
           quote="BE16: Plaguemaw gets no attack order (D3: red on a rows world until rfd-rows)"),
         E("hp- 7356 0/", after="pmk", within=8, mn=1, premise=True, quote="Plaguemaw died to the GM hit; otherwise cannot judge"),
         E("we made it", "chat", after="rit+238", within=10, mn=1, quote="BE18: +241 s the finish yell"),
         E("go+ 152097", after="fin", within=6, mn=1, quote="BE21: +244 s Belnistrasz's Brazier (152097) appears"),
         E("at 2577.2 947.1", after="fin", within=6, mn=1, quote="BE21: at his place (2577.2 947.1)"),
         ]
    ritual = Step("Ritual", "he kneels at point 24, waves 1-2 go for him, waves 3-5 for One; the minute yells; Plaguemaw alone at the end; the finish yell and the brazier (BE5-BE16, BE18, BE21)", a, c)

    a = [  # round 1 (SHEET 9.2): the read at fin+2.6 came before the +244 s credit (fin+3, the server's [COMPLETE] at fin+4);
         # the read now waits on the quest log, up to 10 s
         until("return trtq() == 'qlog done=1'", every=1, mx=10), mark("qc"), lua("return trtq()"), w(1), clear_target(), mark("qs"), say(".quest status 3525", "FALLBACK, a GM read"), w(2.5),
         mark("g1"), say(".gobject info 32029", "FALLBACK, a GM read: the oven fire"), w(2), say(".gobject info 32031", "the mouth fire"), w(2),
         say(".gobject info 32027", "the cup fire"), w(2), say(".gobject info 32030", "the other cup fire"), w(2),
         until("ClearTarget() TargetByName('Belnistrasz', true) return UnitName('target') == nil", every=3, mx=8),
         mark("bz"), lua(BEL_READ), w(1.5)]
    c = [E("qlog done=1", "lua", after="qc", within=3, mn=1, quote="BE19: +244 s the quest is complete for the starter"),
         E("Quest ID: 3525 - [COMPLETE]", "chat", after="qs", within=3, mn=1, quote="BE19: the same, as the server holds it"),
         E("Not spawned", "chat", after="g1", within=10, mn=4, quote="BE22: the oven, mouth and two cup fires are out (4 x 'Not spawned')"),
         E("bel=nil", "lua", after="bz", within=3, mn=1, quote="BE24: he walks to point 25 and is gone")]
    fin = Step("Finish", "the quest is complete, the fires are out, he disappears (BE19, BE22, BE24)", a, c)
    return finish(setup, [sweep, walk, ritual, fin])


BEL_HEADER = [
    "A card that plays the escort as a player: the quest from the quest frame, FollowUnit behind him (a hop only when he is 28 yd ahead), "
    "the ritual by clock. The path is swept by the GM's `.aoedamage` first (a non-GM sweep spares him). " + RFD_ROWS,
    "BE13 reads 'he does not evade' as a forbid on `move 8516` after each of the two waves that reach him, and 'the channel holds' as a "
    "forbid on `aura- 8662 12774` from wave 1 to the Ritual step's end (Idol Shutdown 12774 is a channel onto the Idol Oven Fire Target "
    "8662, not an aura on him: a43's `.list auras` showed nothing on him). BE20 (the +244 s removal acts on him, who never holds it) is "
    "U, no clause (SHEET 9.1).",
    "the lab’s read of 2026-11-01 (SHEET 6.1): his script_waypoint path has 25 points on every world; the creature_movement_template path is "
    "on i1, i3 and w1 (the Belnistrasz as_rows; inert on i1, whose module takes him by script name)."]

add("rfd-belnistrasz", "Belnistrasz", "Razorfen Downs: Belnistrasz, the escort, the Idol ritual and Plaguemaw (BE1-BE16, BE18, BE19, BE21, BE22, BE24, BE26, BE27)",
    escort_steps(), 640, "both", header=BEL_HEADER, timeout=840, quests=True)


# ---------------------------------------------------------------- rfd-belnistrasz-fail
# round 2 (SHEET 9.3): the Gong's spot (2552 857) was 140 yd from his spawn, but at the mark `far` he stood at about 2552.6 758.0,
# 99 yd from it, walking toward it (his next points 84 and 66 yd away): the 100 yd check never fired on any world, C++ or rows.
# The entrance landing is 320-365 yd from every point of his path
FAR_SPOT = (2593.7, 1111.2, 51.0)


def fail_sweep(pts):
    """Round 1 (SHEET 9.2): a sweep of the start area only left the pack at 2550-2565 745-750 (7328/7329/7337 and pet 8477) on
    his path: he died in it at about 15 s on every world, and One, put at the unswept Gong spot, was pulled into combat. The
    points his walk reaches (and the far spot) are swept as a non-GM, as the escort card's Sweep step does, then One is back at
    him out of combat."""
    a = [say(".gm off", "setup: the points his walk reaches are swept as a non-GM (spares Belnistrasz, faction 35)"), w(1), say(".god on"), w(1)]
    for i, (x, y, z) in enumerate(pts):
        a += [say(".go xyz %.2f %.2f %.1f 129" % (x, y, z), "FALLBACK, setup: the trash dies to the GM's `.aoedamage` (not tested here)" if i == 0 else None),
              w(2), say(".aoedamage 50000 50"), w(2), say(".aoedamage 50000 50"), w(1)]
    a += [say(".combatstop One"), w(1), say(".go creature %d" % BEL_GUID, "FALLBACK, setup: back at Belnistrasz"), w(4),
          say(".gm visible on"), w(1),
          until("return not UnitAffectingCombat('player')", every=2, mx=10, sayc=".combatstop One", c="FALLBACK, setup: out of combat before the accept")]
    return a


def fail_steps():
    setup = bel_setup("", "a new Razorfen Downs instance at Belnistrasz; the world and his flags are read")
    a = fail_sweep([SWEEP_PTS[0], SWEEP_PTS[1], FAR_SPOT]) + [lua("return trtwatch()")]
    a += accept_actions("q") + [
        sel_bel(), w(1),
        until("return rfdwalk('.go creature %d', 0)" % BEL_GUID, every=3, mx=5, c="FALLBACK: One follows him by FollowUnit"),
        w(9), mark("bf"), lua(BEL_READ), w(1), sel_bel(), w(1), say(".gps", "FALLBACK, a GM read: his last place before the player is gone"), w(2),
        until("return not UnitAffectingCombat('player')", every=2, mx=10, sayc=".combatstop One", c="FALLBACK, setup: out of combat: the fail check runs out of combat only"),
        mark("far"), say(LANDING, "FALLBACK: One is over 300 yd away from him (the entrance landing), out of combat: the escort fails"), w(10),
        lua("if trtX then SendChatMessage('.go xyz '..trtX..' '..trtY..' '..(trtZ or 52)..' 129', 'SAY') end return 'back to '..tostring(trtX)"),
        w(5), lua("return trtq()"), w(1), lua(BEL_READ), w(1.5)]
    c = [E("move 8516", after="q", within=15, mn=1, premise=True, quote="he walks after the accept; otherwise cannot judge"),
         E("bel=found", "lua", after="bf", within=3, mn=1, premise=True,
           quote="he is alive on his path when One goes far (round 1: he died in a pack, SHEET 9.2); otherwise the fail cannot be judged"),
         E("qlog failed=1", "lua", after="far", within=22, mn=1, quote="BE29: the player over 100 yd away out of combat: the quest is failed (C++ escort base:307-326; rows 10129050 -> 851630)"),
         E("bel=nil", "lua", after="far", within=22, mn=1, quote="BE29: and he is gone from his path")]
    far = Step("Far", "One takes 3525, follows him, then is over 300 yd away out of combat: the quest is failed and he disappears (BE29)", a, c)

    # second instance: the failed quest is taken out of the log, a new escort is started, then abandoned
    # round 2 (SHEET 9.3): on w1 and w2 the hop was refused (transfer abort 3, too many instances: the PC worlds' one account had
    # entered 5 instances that hour) because the Far step's sweep left One a non-GM; a GM is not counted (Player::CheckInstanceCount)
    a2, c2 = new_instance("2", ".go creature %d" % BEL_GUID, "into a new instance at Belnistrasz", 8516)
    a = [say(".gm on", "setup: a GM enters a new instance past the 5-an-hour limit"), w(1)] + a2 + [clear_target(), say(".quest remove 3525", "FALLBACK, setup: the failed entry is taken out of the log, so the quest can be taken again"), w(2)]
    a += fail_sweep(SWEEP_PTS[:5])
    a += accept_actions("q2") + [sel_bel(), w(1),
          until("return rfdwalk('.go creature %d', 0)" % BEL_GUID, every=3, mx=4, c="FALLBACK: One follows him by FollowUnit"),
          mark("ab"), lua("return rfdabandon()", "the player abandons the quest from the log"), w(1),
          until("return rfdwalk('.go creature %d', 0)" % BEL_GUID, every=3, mx=2, c="One keeps following him"),
          # round 1: the read came at ab+16, past its ab+14 window; now at about ab+7, and One follows on through the move window
          mark("abr"), lua(BEL_READ), w(1),
          until("return rfdwalk('.go creature %d', 0)" % BEL_GUID, every=3, mx=3), mark("ab8"), w(1)]
    c = c2 + [E("move 8516", after="q2", within=15, mn=1, premise=True, quote="he walks after the accept; otherwise cannot judge"),
              E("bel=found", "lua", after="abr", within=3, mn=1,
                quote="BE31: a solo player who abandons 3525: the C++ escort walks on (D11: the line rows fail at once; red on a rows world until rfd-rows)"),
              E("move 8516", after="ab+6", within=7, mn=1, quote="BE31: and he is still walking 6-12 s after the abandon")]
    aband = Step("Abandon", "in a new instance One takes 3525, follows him and abandons it: the C++ escort walks on (BE31)", a, c)

    # the same instance: the starter leaves the map mid-escort and comes back (rfd-rows D12, SHEET BE34)
    a = [mark("om0"), lua(BEL_READ), w(1), sel_bel(), w(1), say(".gps", "FALLBACK, a GM read: his place, the way back in"), w(2),
         mark("off"), say(OUTSIDE, "FALLBACK: One, the escort's starter, leaves the map mid-escort (a port out stands for a hearth or a log-off)"),
         until("return not IsInInstance()", every=1, mx=20, mk="out3"), w(6), lua("return 'inst='..tostring(IsInInstance())"),
         lua("if trtX then SendChatMessage('.go xyz '..trtX..' '..trtY..' '..(trtZ or 52)..' 129', 'SAY') end return 'back to '..tostring(trtX)",
             "FALLBACK: back into the same instance at his last place (the bind holds it)"),
         until("return IsInInstance()", every=1, mx=20, mk="bk"), w(3),
         until("return rfdwalk('.go creature %d', 0)" % BEL_GUID, every=3, mx=4, c="One looks for him and follows"),
         mark("bz2"), lua(BEL_READ), w(1), sel_bel(), w(1), mark("f2"), say(".npc info", "FALLBACK, a GM read: still escorting (no questgiver flag)"), w(2),
         w(6)]
    c = [E("bel=found", "lua", after="om0", within=3, mn=1, premise=True,
           quote="he still walks after the abandon (BE31 green); otherwise BE34 cannot be judged"),
         E("inst=nil", "lua", after="out3", within=10, mn=1, premise=True, quote="One is off the instance's map; otherwise cannot judge"),
         E("bel=found", "lua", after="bz2", within=3, mn=1,
           quote="BE34: the starter off the map: the C++ check finds no player (GetPlayerForEscort null) and he walks on "
                 "(rows D12: update 20261118030000 reads the starter on his map only, condition 129060 first, as the C++ finds him)"),
         E("npcFlags: 0.", "chat", after="f2", within=3, mn=1,
           quote="BE34: and the escort still runs: no questgiver flag (a failed escort or an unloaded instance gives him npcFlags 2 back)"),
         E("move 8516", after="bk", within=20, mn=1, quote="BE34: he walks after the starter is back")]
    offmap = Step("Off the map", "the same instance: One, the starter, ports out mid-escort and back: the C++ escort walks on (BE34)", a, c)
    return finish(setup, [far, aband, offmap])


add("rfd-belnistrasz-fail", "Belnistrasz", "Razorfen Downs: Belnistrasz, the escort fails far away, a solo abandon, the starter off the map (BE29, BE31, BE34)",
    fail_steps(), 300, "both", quests=True, timeout=660,
    header=["BE31 (D11) and BE34 (rfd-rows D12) are red on a rows world until rfd-rows is applied (SHEET 8.4). Two instances (the second "
            "in the Abandon step, the Off-the-map step stays in it); the failed entry of the first is removed from the log by a GM "
            "command before the quest is taken again. Off the map One is away about 10 s: under i2/i3's Instance.UnloadDelay 20000 the "
            "instance stays loaded; if it unloaded he would stand at his spawn as a questgiver, which `npcFlags: 0.` reads red."])


# ================================================================ rfd-henry (HS1-HS7)
HENRY_LUA = (
    "function trthas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do "
    "if string.find(o[i], label, 1, true) then n = n + 1 end end return n end "
    "function trtpick(label) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do "
    "if string.find(o[i], label, 1, true) then SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end return 'no option ' .. label end "
    "function trtread(tag) return tag .. ' cook=' .. trthas('Teach me the cooking recipe') .. ' alch=' .. trthas('Teach me the alchemy recipe') .. "
    "' text=' .. string.sub(tostring(GetGossipText()), 1, 48) end return 'helpers'")
COOK = "Teach me the cooking recipe"
ALCH = "Teach me the alchemy recipe"


def henry_visit(mk, tag):
    """A click and the options read (`<tag> cook=N alch=M text=...`); the caller closes."""
    return [mark(mk), click(87169, "the player clicks Henry Stern"), until("return GossipFrame:IsVisible()", every=1, mx=8), w(1),
            lua("return trtread('%s')" % tag), w(1)]  # round 1: the reply came at or after the caller's next mark (SHEET 9.2)


def henry_steps():
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on"), w(1)]
    a, checks = new_instance("", ".go creature 87169", "into the Downs at Henry Stern", 8696)
    acts += a + [lua(HENRY_LUA, "the card's gossip helpers"), lua("ClearTarget() TargetUnit('player') return 'self'"), w(1),
                 say(".learn 2550", "FALLBACK, setup: Cooking (skill 185), so that `.setskill` takes; the skills are the premise, not the mechanic"), w(1),
                 say(".setskill 185 174 300"), w(1), say(".unlearn 13028", "Goldthorn Tea"), w(1),
                 say(".learn 2259", "Alchemy (skill 171)"), w(1), say(".setskill 171 179 300"), w(1),
                 say(".unlearn 3451", "Mighty Troll's Blood Potion"), w(1),
                 say(".go creature 87169", "FALLBACK, setup: back at Henry"), w(5)]
    acts += lab_proof("Henry Stern")
    setup = Step("Setup", "a new Razorfen Downs instance at Henry Stern; cooking 174, alchemy 179, neither recipe known", acts, checks, control=True)

    a = [say(".gm off"), w(1), say(".gm visible on"), w(1), say(".god on"), w(1), say(".aoedamage 50000 30", "FALLBACK, setup: the trash round the pen; Henry (faction 35) is spared"),
         w(3), say(".combatstop One"), w(1)] + henry_visit("h0", "h0") + [A({"face": "target"}), shot("greeting"), w(1), lua("CloseGossip() return 'closed'"), w(2)]
    low = Step("Low skills", "cooking 174 and alchemy 179: no recipe option; the greeting is read (HS1, HS2)", a,
               [E("h0 cook=0 alch=0", "lua", after="h0", within=8, mn=1, quote="HS1: below the skill gates neither recipe option shows"),
                E("text=Greetings", "lua", after="h0", within=8, mn=1,
                  quote="HS2: the greeting is the default 'Greetings, ...' (C++ GetGossipTextId; D8: the line rows send npc_text 2113 'Thank you for saving me!', red on a rows world until rfd-rows)")])

    a = [clear_target(), say(".setskill 185 175 300", "FALLBACK, setup: cooking 175, the gate (the base value counts)"), w(1),
         say(".setskill 171 180 300", "alchemy 180, the gate"), w(1)]
    a += henry_visit("h1", "h1") + [mark("c"), lua("return trtpick('%s')" % COOK, "the player chooses the cooking option"), w(3),
                                    lua("return 'p1 text='..string.sub(tostring(GetGossipText()), 1, 40)"), lua("CloseGossip() return 'closed'"), w(2)]
    a += henry_visit("h2", "h2") + [mark("a"), lua("return trtpick('%s')" % ALCH, "the player chooses the alchemy option"), w(3),
                                    lua("return 'p2 text='..string.sub(tostring(GetGossipText()), 1, 56)"), lua("CloseGossip() return 'closed'"), w(2)]
    a += henry_visit("h3", "h3") + [lua("CloseGossip() return 'closed'"), w(10)]
    c = [E("h1 cook=1 alch=1", "lua", after="h1", before="c", mn=1, quote="HS3 / HS4: at cooking 175 and alchemy 180 both options show"),
         E("13029 by 8696", after="c", before="h2", mn=1, quote="HS5: the cooking option: Henry casts 13029 on the player"),
         F("13030 by 8696", after="c", before="h2", quote="HS5: and not the other recipe"),
         E("p1 text=Hm... yes, I do have a recipe", "lua", after="c", before="h2", mn=1, quote="HS5: the answer 'Hm... yes, I do have a recipe...' (npc_text 2114)"),
         E("h2 cook=0 alch=1", "lua", after="h2", before="a", mn=1, quote="HS7: the known recipe hides its option, the other stays"),
         E("13030 by 8696", after="a", before="h3", mn=1, quote="HS6: the alchemy option: Henry casts 13030 on the player"),
         E("p2 text=Well yes, I do know a rare alchemical recipe", "lua", after="a", before="h3", mn=1, quote="HS6: the answer 'Well yes, I do know a rare alchemical recipe...' (npc_text 2115)"),
         E("h3 cook=0 alch=0", "lua", after="h3", within=10, mn=1, quote="HS7: both recipes known: no options")]
    rec = Step("Recipes", "cooking 175, alchemy 180: both options; each teaches its recipe, answers and hides itself (HS3-HS7)", a, c)
    return finish(setup, [low, rec])


add("rfd-henry", "Henry-Stern", "Razorfen Downs: Henry Stern, the recipes and the greeting (HS1-HS7)", henry_steps(), 120, "both", timeout=360,
    header=["Henry has no AI class (his script is a gossip script): the card carries no world proof; its clauses expect the C++ on both "
            "worlds. HS2 (D8) is red on a rows world until rfd-rows: the line rows send npc_text 2113, the C++ the default greeting (230: no npc_gossip "
            "row for his guid); rfd-rows puts a never-true condition (129036) on that gossip_menu row."])


# ================================================================ rfd-faltheress (LF2), rfd-plaguemaw (PM1)
def summoned_boss(cid, group, title, nm, entry, summon_id, hop_cmd, hop_why, hold, dmg, est, checks_fn, world, class_name=None, faction=None, header=None):
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    a, checks = new_instance("", hop_cmd, hop_why, None)
    acts += a + kill_around("") + [say(".combatstop One", "FALLBACK, setup: what the hops pulled and did not kill lets go of One"), w(2), clear_target(), w(0.5),
            say(".npc summon %d" % summon_id, "FALLBACK, setup: %s is a summon (the Scourge invasion event / the ritual starts her / him; not what this card tests)" % nm), w(4)]
    acts += lab_proof(nm)
    if class_name:
        checks.append(world_proof(class_name, "ai", "%s runs the module's class (a C++ world) or EventAI (a rows world): the line names the mode this run played" % nm))
    if faction:
        acts += [gm_pick(nm), w(1), say(".modify faction %d" % faction, "FALLBACK, setup: she is faction 35 (the refreshed template): hostile, so that she fights"), w(1)]
    acts += [clear_target(), w(0.5)]
    checks.append(E("seen %d hp" % entry, after="in", within=40, mn=1, premise=True, quote="%s stands; otherwise the card cannot judge" % nm))
    setup = Step("Setup", "a new Razorfen Downs instance at the spot; %s is summoned" % nm, acts, checks, control=True)
    ATT = LINE_ATT % entry
    a = GM_OFF + pull(nm, entry, "p", "s1") + [w(hold)] + kill(nm, entry, "d", dmg) + [w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)] + checks_fn(ATT)
    add(cid, group, title, finish(setup, [Step("Fight", "pull %s and hold the fight; the spell lines are read, then the kill" % nm, a, c)]), est, world, header=header,
        timeout=timeout_of(est))


summoned_boss("rfd-faltheress", "Faltheress", "Razorfen Downs: Lady Falther'ess, Mind Blast (LF2)", "Lady Falther'ess", 14686, 14686,
              ".go xyz 2582.7 695.8 56.9 129", "into the Downs where she stands", 20, 10800, 80,
              lambda att: [E("start 8105 by 14686", after="p", within=10, mn=1, quote="LF2: Mind Blast 8105 on her victim, the first about 8 s after the pull"),
                           E("start 8105 by 14686", after="p+6", within=12, mn=2, quote="LF2: and again every 8 s (two in p+6..p+18)")],
              "both", class_name="boss_ladyFaltheressAI", faction=14,
              header=["LF1 (she spawns only in game event 81) is not read: the card summons her. Her template faction is 35, so `.modify faction 14` "
                      "makes her hostile (setup). LF3 (the hostile transform) has no caller."])

summoned_boss("rfd-plaguemaw", "Plaguemaw", "Razorfen Downs: Plaguemaw the Rotting, Putrid Stench (PM1)", "Plaguemaw the Rotting", 7356, 7356,
              ".go xyz 2582.8 954.4 52.5 129", "into the Downs at the first spawner's place", 15, 18500, 70,
              lambda att: [E("start 12946 by 7356", after="p", within=14, mn=1, quote="PM1: Putrid Stench 12946, the first about 8-12 s into the fight")],
              "any", header=["PM2 (Withered Touch) is never cast and PM3 (his 60 s despawn) has no player path: no clause. The ritual's Plaguemaw is "
                             "rfd-belnistrasz's; this one is a GM summon."])


# ================================================================ the four bosses of base rows (world "any")
def boss_setup(nm, entry, hop_cmd, hop_why, pre=(), seen=True, more_checks=()):
    """Setup: a new instance by the hop, what stands within 28 yd of the boss dies to GM hits, lab proof at him."""
    after = kill_around(nm) + [say(".combatstop One", "FALLBACK, setup: what the hops pulled and did not kill lets go of One"), w(2),
                               clear_target(), w(0.5)] + list(pre) + lab_proof(nm)
    return setup_step(hop_cmd, hop_why, entry if seen else None, after_hop=after, more_checks=more_checks,
                      text="a new Razorfen Downs instance at %s; what stands within 28 yd of him dies to GM hits" % nm)


def boss_card(cid, group, title, nm, entry, hop_cmd, dmg, est, fight_fn, header=None, world="any"):
    """fight_fn(ATT) -> (actions after the pull, checks)."""
    ATT = LINE_ATT % entry
    setup = boss_setup(nm, entry, hop_cmd, "into the Downs at %s" % nm)
    acts, checks = fight_fn(ATT)
    a = GM_OFF + pull(nm, entry, "p", "s1") + acts + kill(nm, entry, "d", dmg) + [w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)] + checks
    add(cid, group, title, finish(setup, [Step("Fight", "pull %s and hold the fight; the spell lines are read, then the kill" % nm, a, c)]),
        est, world, header=header, timeout=timeout_of(est + 60))


# ---------------------------------------------------------------- rfd-mordresh (MO1-MO4)
def mordresh_fight(att):
    acts = [A({"melee": True}, "the player holds melee on him"), w(14), A({"melee": False}, "the hold ends before the step back"),
            mark("sb"), A({"step_back": 12}, "the player steps back to about 15 yd: Fireball is read at range (MO4)"), w(14), w(20)]
    ch = [E("Slay them, my brethren", "chat", after="s1", within=22, mn=1, quote="MO1: the yell 6184 at the aggro"),
          E("enslave the quilboar", "chat", any_=["spread across this barren land", "the Scourge will rule the world"], after="p+28", within=14, mn=1,
            quote="MO2: a random yell (4435 / 4436 / 4437) every 30-40 s in combat"),
          E("start 12470 by 7357", after="p+7", within=7, mn=1, quote="MO3: Fire Nova 12470, first cast 8-12 s into the fight"),
          E("start 12466 by 7357", after="sb", within=15, mn=2, quote="MO4: Fireball 12466 every 2 s with One at 15 yd (two in 15 s)")]
    return acts, ch


boss_card("rfd-mordresh", "Mordresh", "Razorfen Downs: Mordresh Fire Eye, the yells, Fire Nova and Fireball (MO1-MO4)", "Mordresh Fire Eye", 7357,
          ".go creature 87187", 13100, 90, mordresh_fight,
          header=["MO5 (the call for help) has nothing to call once the trash within 28 yd is dead (setup). The step back (about 15 yd, "
                  "`step_back 12` from melee) is the player's walk for MO4; One stays there to the end."])


# ---------------------------------------------------------------- rfd-amnennar (AM1-AM7, AM10)
def amnennar_fight(att):
    acts = [w(16)]
    acts += hp_to("Amnennar the Coldbringer", 78, "b78", "h78", 1200) + [w(3)]
    # round 1 (SHEET 9.2): on i1 and w1 he had moved over 25 yd away (the move away from a nova), so the 62 % emote did not reach One
    # (a monster text emote's range) while the yell did; One is put back beside him before the step
    acts += [say(".go creature 87209", "FALLBACK: back beside him, inside the emote's reach (AM6)"), w(1.5), pick_alive("Amnennar the Coldbringer"), w(0.5)]
    acts += hp_to("Amnennar the Coldbringer", 62, "b62", "h62", 1200) + [w(5)]
    acts += hp_to("Amnennar the Coldbringer", 30, "b30", "h30", 1200) + [w(5)]
    acts += [pick_alive("Amnennar the Coldbringer"), w(0.5)]
    # the kill is the caller's (kill()); the spectres are read after it
    ch = [E("You'll never leave this place alive", "chat", after="s1", within=22, mn=1, quote="AM1: the yell 6187 at the aggro"),
          E("start 15530 by 7358", after="p", within=10, mn=1, quote="AM2: Frostbolt 15530"),
          # round 1 (SHEET 9.2): the windows are read from his attack start (p is about 1.5 s after it); the first nova came at
          # +15.6 to +20.9 s and the first Wrath at +7.6 to +20.9 s (a cast that falls inside a Frostbolt's cast waits)
          E("start 15531 by 7358", after="s1", anchor=att, within=28, mn=1, quote="AM3: Frost Nova 15531, every 10-15 s"),
          E("start 13009 by 7358", after="s1", anchor=att, within=24, mn=1, quote="AM4: Amnennar's Wrath 13009, first 8 s into the fight"),
          F("start 13009 by 7358", after="s1", anchor=att, within=6, quote="AM4: and not before 8 s"),
          E("I am the hand of the Lich King", "chat", after="b78", within=22, mn=1, quote="AM5: at 80-66 % the yell 6192"),
          E("begins to summon wraiths", "chat", after="b62", within=22, mn=1, quote="AM6: at 66-33 % the emote 4483"),
          E("To me, my servants", "chat", after="b62", within=22, mn=1, quote="AM6: and the yell 6189"),
          E("12642 by 7358", after="b62", within=22, mn=1, quote="AM6: Summon Frost Spectres 12642"),
          E("seen 8585", after="b62", within=24, mn=1, quote="AM6: the Frost Spectres appear"),
          E("Come, spirits", "chat", after="b30", within=22, mn=1, quote="AM7: at 33-1 % the yell 6190")]
    return acts, ch


def amnennar_card():
    nm, entry = "Amnennar the Coldbringer", 7358
    ATT = LINE_ATT % entry
    setup = boss_setup(nm, entry, ".go creature 87209", "into the Downs at Amnennar")
    acts, ch = amnennar_fight(ATT)
    # round 2 (SHEET 9.3): on w2 Amnennar's Wrath 13009 (a knock-back) threw One 63 yd away and down 2 s before the kill; the
    # Smite killed him (the combat log) but the wire had no `hp- 7358 0/`; One is put back beside him before the kill
    a = GM_OFF + pull(nm, entry, "p", "s1") + acts + [say(".go creature 87209", "FALLBACK: back beside him for the kill (his Wrath knocks One back)"),
                                                      w(1.5), pick_alive(nm), w(0.3),
                                                      mark("d"), say(GM_HIT % 17000, "FALLBACK: the killing blow is a GM hit (spell form)"),
                                                      wait_for("wire", "hp- 7358 0/", 8, after="d"), w(4), mark("sp"),
                                                      lua("ClearTarget() TargetByName('Frost Spectre', true) return 'spec='..(UnitName('target') == 'Frost Spectre' and 'alive' or 'none')"),
                                                      w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)] + ch + [
        E("hp- 7358 0/", after="d", within=8, mn=1, premise=True, quote="Amnennar died to the GM hit; otherwise cannot judge"),
        E("spec=none", "lua", after="sp", within=4, mn=1, quote="AM10: his death kills the Frost Spectres")]
    add("rfd-amnennar", "Amnennar", "Razorfen Downs: Amnennar the Coldbringer, the spells, the HP yells and the spectres (AM1-AM7, AM10)",
        finish(setup, [Step("Fight", "pull Amnennar; the spells, then the HP steps 78, 62 and 30 % by GM hits, then the kill (the spectres die with him)", a, c)]),
        140, "any", timeout=timeout_of(260),
        header=["AM8 (the move away from a rooted target) is class U since round 1 (SHEET 9.2): every Wrath is followed about 0.6 s later by a "
                "`move 7358 run` (a chase), before any nova too, so a move after the nova proves nothing; the long move away does show 2.5-7.5 s "
                "after a nova on i1, i2 and w1, but no wire line tells it from the chase. "
                "AM9 and AM11 are U (One never dies; an evade). The HP steps are `.damage 1200 1 585` every 2 s until under 78 %, 62 % and 30 %; every "
                "HP yell is read from the mark set before its step, so a yell that fires one tick early is still inside the window."])


amnennar_card()


# ---------------------------------------------------------------- rfd-glutton (GL1-GL3)
def glutton_card():
    nm, entry = "Glutton", 8567
    ATT = LINE_ATT % entry
    setup = boss_setup(nm, entry, ".go creature 87242", "into the Downs where Glutton walks (the live spot)")
    a = GM_OFF + [pick(nm), w(0.5), mark("au0"), say(".list auras", "FALLBACK, a GM read: his template auras"), w(2)]
    a += pull(nm, entry, "p", "s1") + [w(4)]
    a += hp_to(nm, 48, "b48", "h48", 1000) + [w(2), mark("au1"), say(".list auras", "FALLBACK, a GM read: Frenzy after the 50 % event"), w(2)]
    a += hp_to(nm, 13, "b13", "h13", 1000) + [w(3)]
    a += kill(nm, entry, "d", 20400) + [w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm),
         E("id: 8876 eff: 0 type: ", "chat", after="au0", within=4, mn=1, quote="GL1: the template aura 8876"),
         E("id: 12627 eff: 0 type: ", "chat", after="au0", within=4, mn=1, quote="GL1: the template aura 12627"),
         E("is getting really hungry", "chat", after="b48", within=30, mn=1, quote="GL2: at 50 % the emote 4515"),
         E("id: 12795 eff: 0 type: ", "chat", after="au1", within=4, mn=1, quote="GL2: and Frenzy 12795"),
         E("is VERY HUNGRY", "chat", after="b13", within=30, mn=1, quote="GL3: at 15 % the emote 4516")]
    add("rfd-glutton", "Glutton", "Razorfen Downs: Glutton, his auras and the two hunger steps (GL1-GL3)",
        finish(setup, [Step("Fight", "pull Glutton; his auras, then 48 % and 13 % by GM hits, then the kill", a, c)]),
        90, "any", timeout=timeout_of(180),
        header=["Glutton walks a path (GL4, class U): the card follows his live spot (`.go creature 87242`) and picks him by name. The HP steps "
                "are `.damage 1000 1 585` every 2 s until under 48 % and under 13 %; the emotes are read from the mark set before each step."])


glutton_card()


# ---------------------------------------------------------------- rfd-ragglesnout (RS1-RS4)
def ragglesnout_card():
    nm, entry = "Ragglesnout", 7354
    ATT = LINE_ATT % entry
    pre = [lua("ClearTarget() TargetByName('Ragglesnout', true) "
                 "if UnitName('target') == 'Ragglesnout' then return 'rs=pooled' end "
                 "SendChatMessage('.npc summon 7354', 'SAY') return 'rs=summoned'",
                 "FALLBACK, setup: Ragglesnout is pooled (12901, 30 %) against the Splinterbone Warrior; when the pool left the Warrior, the Warrior "
                 "died with the other trash and Ragglesnout is summoned (RS1)"),
             w(4)]
    rs1 = [E("rs=pooled", "lua", any_=["rs=summoned"], after="s0", within=120, mn=1, quote="RS1: Ragglesnout stands at his spot (pooled or summoned)")]
    setup = boss_setup(nm, entry, ".go xyz 2413.04 1025.87 37.88 129", "into the Downs at Ragglesnout's spot", pre, seen=False, more_checks=rs1)
    a = GM_OFF + pull(nm, entry, "p", "s1") + [A({"melee": True}, "the player holds melee on him"), w(8), A({"melee": False}),
                                               mark("sb"), A({"step_back": 12}, "the player steps back to about 15 yd: Shadow Bolt is read at range (RS3)"), w(12)]
    a += hp_to(nm, 50, "b50", "h50", 1000) + [w(18)]
    a += kill(nm, entry, "d", 10500) + [w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm),
         E("start 11639 by 7354", after="p", within=7, mn=1, quote="RS2: Shadow Word: Pain 11639, first about 3-5 s into the fight"),
         E("start 12471 by 7354", after="sb", within=14, mn=2, quote="RS3: Shadow Bolt 12471 every 2 s with One at 15 yd (two in 14 s)"),
         E("start 12039 by 7354", after="h50", within=18, mn=1, quote="RS4 (a guess, SHEET 7): Heal 12039 on himself once he is hurt (50 %)")]
    add("rfd-ragglesnout", "Ragglesnout", "Razorfen Downs: Ragglesnout, Shadow Word: Pain, Shadow Bolt and Heal (RS1-RS4)",
        finish(setup, [Step("Fight", "pull Ragglesnout; his spells, then the Heal after 50 %, then the kill", a, c)]),
        100, "any", timeout=timeout_of(200),
        header=["RS1: Ragglesnout is pooled (12901, 30 %) against the Splinterbone Warrior 87241: the setup reads which one stands (`rs=pooled`) and "
                "summons him when it is the Warrior (`rs=summoned`). RS4 (the Heal) is a guess from the list's HP threshold: 50 % is not read from the "
                "rows (SHEET 7). RS5 (Dominate Mind) is class U: the core refuses a charm on a level 60 player."])


ragglesnout_card()


# ================================================================ main
RETIRED = []  # the five old cards (a35, a35i3, a43, a43c, ar12) are removed by the board's next step, not by this generator


def main():
    for c in CARDS:
        write_card(c)
    update_map(CARDS)
    DIRTY.extend(FLOOR.finish())  # FD2: the floor table, exactly the rows this run asked
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("rfd_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("rfd_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
