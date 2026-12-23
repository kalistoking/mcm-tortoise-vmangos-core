#!/usr/bin/env python3
"""Sunken Temple cards: the generator (the Uldaman, Zul'Farrak, Razorfen Downs and Wailing Caverns way, test-cases/README.md).

    python -I st_cards.py            # writes every card folder + the MAP.tsv rows, idempotent
    python -I st_cards.py --check    # writes nothing, exits 1 if a file would change

Python stdlib only, self-contained. Edit this script, never a generated card.toml.

Spec: SHEET.md next to this file (its section 1 rows AT.., PR.., JM.., ER.., MF.., AV.., MO.., OG.., SH.. and L.. are cited in the
quotes; section 5.1 is the per-card plan, section 6 + the port notes the lab’s answers).

World convention: ONE card per mechanic, run twice by the lab, the same file: on a C++ world (mod-sunken-temple loaded;
i1, i2, w2) and on a rows world (the module not loaded, the as_rows SQL applied; i3, w1) -- world "both" -- or, for a boss no C++
script is bound to, "any". The world picks the mode; the card neither cleans nor switches it. The C++ is the reference: both runs
expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (SHEET.md, D-list). The module owns one AI class,
npc_malfurionAI (15362); every card carries a world proof at a summoned Malfurion: `.npc aiinfo`, a premise that accepts the
class token or CreatureEventAI (st-malfurion takes it at the trigger's own Malfurion).

the lab’s facts (the port notes, all five worlds): the core D2 fix and the module D7 fix are on every C++ world (under
other shas), condition 43001 is on all five worlds, so the clauses are written to the fixed behaviour; the six statues are lock type
12 with no item key; the Eternal Flames (lock 520) need item 10460 Hakkari Blood; the Egg of Hakkar casts spell 12346.

A card plays like a player: the GM commands are setup and reads only, each marked FALLBACK. The player is One, a lone level 60
warrior, `.god on`. Every GM hit that should look like a spell is `.damage N 1 585`, so One does not swing.
"""
import math
import os
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Sunken-Temple"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Sunken Temple"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Sunken-Temple/st_cards.py"
NEEDS_MAP = 109
NEEDS_MODULE = "mod-sunken-temple"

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


def pick_alive(name, every=1, mx=8, also=None):
    """Select a living unit of that name: a corpse of the same name is passed over. TargetByName takes the nearest unit of the
    name, a corpse too (SFK round 1: the second voidwalker pick kept the first one's corpse), so a dead pick goes on by
    the player's tab (TargetNearestEnemy skips corpses) and a living pick of another name tabs on; trtPA (the last tick's time)
    tells a new pick, which starts by the name again. `also`: the name benilla's TargetByName knows the unit by after an
    UPDATE_ENTRY (see AVATAR_SPAWN_NAME); UnitName must still read `name`."""
    n = esc(name)
    alt = (" if UnitName('target') ~= n then TargetByName('%s', true) end" % esc(also)) if also else ""
    return until("local n = '%s' "
                 "if UnitName('target') == n and not UnitIsDead('target') then trtPA = nil return true end "
                 "if trtPA and GetTime() - trtPA < 3 and UnitExists('target') and not UnitIsDead('target') then "
                 "trtPA = GetTime() TargetNearestEnemy() return false end "
                 "trtPA = GetTime() TargetByName(n, true)%s if UnitIsDead('target') then TargetNearestEnemy() end "
                 "if UnitName('target') == n and not UnitIsDead('target') then trtPA = nil return true end return false" % (n, alt),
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
    def __init__(self, cid, group, title, steps, est, world, header=None, timeout=None, setup=None, trash_why=None):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "any"
        self.header = header or []
        self.timeout = timeout or timeout_of(est)
        self.setup = setup or {}  # {"quests_rewarded": [..], "quests_absent": [..]}
        self.trash_why = trash_why or ("the card plays at one spot; the few units that would reach One there die to GM hits in the "
                                       "Setup, the rest of the temple is not touched (the party is god)")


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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-sunken-temple loaded; i1, i2, w2) and on a rows world (the "
            "module not loaded, the as_rows SQL applied; i3, w1). The world picks the mode; the card neither cleans nor switches it. "
            "The card carries a world proof (`.npc aiinfo` at a Malfurion Stormrage, a premise that accepts the module's class token "
            "or CreatureEventAI).",
    "any": "Either world: the same base rows run on both (no C++ script is bound to these creatures) and the card reads no state the "
           "module changes. The lab runs it on a C++ world and on a rows world all the same; the world proof is still taken.",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Sunken-Temple/st_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Sunken-Temple/SHEET.md (rows of section 1 are cited in the quotes).")
    for ln in wrap_comment("# ", WORLD_TXT[c.world]):
        L.append(ln)
    L.append("# The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect "
             "(SHEET.md, D-list).")
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "st"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Sunken Temple"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-sunken-temple/",')
    L.append("]")
    L.append('dungeon = "Sunken Temple"')
    L.append("depends = [")
    for d in ["core:modules/mod-sunken-temple/", "rows:Sunken Temple", "trt:crates/trt/"]:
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
    L.append("[needs]")
    L.append("map = %d" % NEEDS_MAP)
    L.append("instanced = true")
    L.append("module = %s" % jstr(NEEDS_MODULE))
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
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
OUTSIDE = ".go xyz -10176.6 -3995.4 -112.2 0"  # map 0, areatrigger 448's target, 13.9 yd from areatrigger 446's centre (r 11), SHEET 1.3
UNBIND = ".instance unbind 109"
ENTRANCE = ".go xyz -315.9 100.2 -131.8 109"  # areatrigger 446's landing, just inside
LINE_ATT = "attack start by %d on player"
GM_OFF = [say(".gm off"), w(1), say(".gm visible on"), w(1)]
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


def use_obj(guid, c=None):
    """CMSG_GAMEOBJ_USE on an object by guid (for an object that is no `click` target)."""
    return A({"use": {"object": guid}}, c)


def idat(slot, after, n, quote, within=3, premise=False, **kw):
    """The reply of `.debug instancedata <slot>` in chat (the read is said right after the mark `after`)."""
    return E("Instance data %d = %d" % (slot, n), "chat", after=after, within=within, mn=1, premise=premise, quote=quote, **kw)


def EC(spell, entry, quote, **kw):
    """A cast by a creature: the cast start, or the cast itself for an instant spell (the RFK idiom). A clause with a `max`
    counts the start alone: every line of `expect` and `any` counts, and each cast writes its start and then its result
    (`spell ... hit on` / `no targets` / `Resist`), so one Knock Away read as two (round 2, all five worlds: one `start 10101`
    and one `spell 10101` each). Every Ironaya cast of round 2 (8374 instant, 10101, 11876) had its start line."""
    if kw.get("mx") is not None:
        return E("start %d by %d" % (spell, entry), quote=quote, **kw)
    return E("start %d by %d" % (spell, entry), any_=["spell %d by %d" % (spell, entry)], quote=quote, **kw)


AURA = "id: 10255 eff: 0 type: "  # `.list auras` on a stone unit (Stoned 10255): the form the RFK 9.1 rule asks for
MELEE_ON = A({"melee": True}, "the player holds melee on him")
MELEE_OFF = A({"melee": False}, "the hold ends")
# a player who stands and watches an event looks at it. The runner's `face` turns One to the selected unit; a wait_for
# cannot face, so the faces sit before and between the long waits. A face sets its own camera distance: zoom_out() comes after the
# last face, right before a shot (the zf_cards.py idiom, e450cbd81).
FACE = A({"face": "target"}, "the player turns to the unit he has selected, so the run shows the event")


def look(name, friendly=False, mx=4):
    """Select a living unit of that name and turn to it. `friendly`: a pick by name alone (a friendly unit, or any unit while One
    is a GM: TargetNearestEnemy finds nobody then)."""
    return [pick(name, mx=mx) if friendly else pick_alive(name, mx=mx), FACE]


def zoom_out():
    return [lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again before the shot"), w(1)]


def pick_foe(name, every=0.7, mx=14):
    """Select a living unit of that name that One can attack: a stone unit (faction 35) is friendly, so a sleeping stone keeper or
    minion is passed over by the player's tab (TargetNearestEnemy), and the awake one is picked."""
    n = esc(name)
    return until("if UnitExists('target') and UnitName('target') == '%s' and not UnitIsDead('target') and "
                 "UnitCanAttack('player', 'target') then return true end TargetNearestEnemy() return false" % n,
                 every=every, mx=mx)


def aura_info(name, ma, mn_=None):
    """GM reads at a unit picked by name: `.list auras` after the mark `ma`, `.npc info` after `mn_` (if given). Ends cleared."""
    acts = [gm_pick(name), w(1), mark(ma), say(".list auras"), w(2)]
    if mn_:
        acts += [mark(mn_), say(".npc info"), w(2)]
    return acts + [clear_target(), w(0.5)]


def gossip_read(tag):
    """The options and the text of the open gossip frame (the Wailing Caverns read). The text is its first 200 and last 240 characters."""
    return ("local o = { GetGossipOptions() } local s = '' local i = 1 while i <= table.getn(o) do s = s .. '[' .. tostring(o[i]) .. ']' i = i + 2 end "
            "local t = string.gsub(tostring(GetGossipText()), '%%s+', ' ') "
            "return '%s options=' .. (table.getn(o) / 2) .. ' ' .. s .. ' text=' .. string.sub(t, 1, 200) .. ' ... ' .. string.sub(t, -240)" % tag)



def kill(name, entry, mk, dmg, wait=8, also=None):
    """A GM kill in the spell form: the pick is waited for first (a Lua `.damage` hits the old selection), the hit is
    `.damage <dmg> 1 585` (dmg a little over the unit's health_max, the lab’s read of 2026-11-01)."""
    return [pick_alive(name, also=also), w(0.5), mark(mk),
            say(GM_HIT % dmg, "FALLBACK: the killing blow is a GM hit (spell form: One does not swing)"),
            wait_for("wire", "hp- %d 0/" % entry, wait, after=mk)]


def pull(name, entry, mk, since, also=None):
    """`since`: the step's mark. One lands at the boss with GM on; `.gm off` pulls him; the GM hit is the fallback pull."""
    return [pick_alive(name, also=also), w(0.5), mark(mk),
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


def lab_proof(name):
    """`lab = false` is judged on the reply to a `.npc aiinfo` said right after the mark `ai` (a release build has no knob line)."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20),
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (the Sunken Temple has no knob boss)"),
            say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def lab_near():
    """The lab proof on the nearest hostile unit (the trash at the Gong has no fixed name)."""
    return [lua("ClearTarget() TargetNearestEnemy() return 'near='..tostring(UnitName('target'))", "a GM pick: the nearest trash"),
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (the Sunken Temple has no knob boss)"),
            say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def world_proof(cls, mk, why):
    """A premise on the reply of a `.npc aiinfo` read at `mk`: the C++ class or CreatureEventAI (the RFK 9.1 rule)."""
    return E(cls, "chat", any_=["CreatureEventAI"], after=mk, within=3, mn=1, premise=True,
             quote="%s; neither, and the world cannot be judged" % why)


def kill_around(keep, ticks=24, radius_note="28 yd", why=None):
    """GM-kill every living hostile unit within reach of One except `keep` (the boss): TargetNearestEnemy skips corpses. Two
    phases a tick pair apart because the server's selection follows the client's a frame late: pick, then read and hit."""
    keeps = " and ".join("UnitName('target') ~= '%s'" % esc(k) for k in keep.split("|"))  # "A|B": two units stay
    code = ("if trtK == 1 then trtK = 0 if UnitExists('target') and %s and not UnitIsDead('target') "
            "and CheckInteractDistance('target', 4) then SendChatMessage('.damage 50000 1 %d', 'SAY') end return false end "
            "trtK = 1 TargetNearestEnemy() return false" % (keeps, GM_HIT_SPELL))
    return [lua("trtK = 0 ClearTarget() return 'neighbours'"),
            until(code, every=0.7, mx=ticks,
                  c=why or "FALLBACK, setup: what stands within %s of the boss dies to GM hits, so the boss alone is pulled" % radius_note),
            w(1), clear_target()]


def setup_step(hop_cmd, hop_why, seen=None, after_hop=(), more_checks=(), text=None):
    """Setup, a control step: GM and god on, out, unbound, a new instance by the hop, then the caller's `after_hop` actions
    (trash, lab proof, world proof)."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    a, checks = new_instance("", hop_cmd, hop_why, seen)
    acts += a + list(after_hop)
    checks += list(more_checks)
    return Step("Setup", text or "a new Sunken Temple instance at the card's spot; the units that would reach One die to GM hits",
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



# ================================================================ cards, places and helpers of the Sunken Temple
CARDS = []


def add(cid, group, title, steps, est, world, header=None, timeout=None, setup=None, trash_why=None):
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, setup, trash_why))


# the lab’s health_max (the port notes, 2026-11-01); a kill is `.damage <HP * 1.3, rounded up to 100> 1 585`
HP = {8580: 28422, 5712: 10910, 5713: 8181, 5714: 8181, 5715: 10259, 5716: 21978, 5717: 14068, 5710: 28999, 5711: 16984,
      5708: 8181, 5721: 30789, 5720: 31899, 5719: 31801, 5722: 33223, 5709: 40048, 8440: 5848, 8443: 32988, 8438: 7522, 8497: 8595}


def dmg_for(entry):
    return int(math.ceil(HP[entry] * 1.3 / 100.0)) * 100


# the six statues in click order (SHEET 1.2): name, spawn guid, entry, small light index (guid 315000 + i), position
STATUES = [("S", 27898, 148830, (-515.6, 95.3)), ("N", 27899, 148831, (-419.8, 94.5)), ("SW", 28111, 148832, (-491.4, 136.0)),
           ("SE", 28112, 148833, (-491.5, 53.5)), ("NW", 28113, 148834, (-443.9, 136.1)), ("NE", 28114, 148835, (-443.4, 53.8))]
STATUE_ORDER = ["S", "N", "SW", "SE", "NW", "NE"]


def statue(name):
    for i, s in enumerate(STATUES):
        if s[0] == name:
            return i, s
    raise KeyError(name)


def light_line(name):
    """The wire line of an UNLIT small light (148883, guid 315000 + the statue's index) when a GM toggles off: `go- 148883 [guid]`."""
    i, _ = statue(name)
    return "go- 148883 [0xf110%06x%06x]" % (148883, 315000 + i)


TRAP_SPELLS = [(18948, 177484), (18949, 177485), (12354, 148837)]  # Dark Energy, Atal'ai Poison, Flame of Hakkar; the trap objects
TRAP_RESULTS = ["hit", "Resist", "Immune", "Absorb", "Miss", "Reflect"]
TRAP_LINES = ["spell %d by %d %s on player [" % (s, e, r) for (s, e) in TRAP_SPELLS for r in TRAP_RESULTS]
TRAP_PREFIX = ["spell %d by" % s for (s, _e) in TRAP_SPELLS]  # a forbid reads the launch whatever its result

HELPERS = ("function trtpick(n) ClearTarget() TargetByName(n, true) return 'asked' end "
           "function trtread(t) local n = UnitName('target') if not n then return t .. ' [nil]' end local c = 'no' "
           "if UnitAffectingCombat('target') then c = 'yes' end local d = 'alive' if UnitIsDead('target') then d = 'dead' end "
           "return t .. ' [' .. n .. '] combat=' .. c .. ' ' .. d end return 'helpers'")


def helpers():
    return lua(HELPERS, "the card's two Lua helpers: a player's pick by name and its read")


def read_pick(tag, name, also=None):
    """A player's pick by name (GM off) and the read: `<tag> [nil]` for a unit the client cannot select, `<tag> [<name>] ...`
    for one it can. The mark is set right before the read. `also`: as pick_alive's."""
    if also:
        pk = lua("local r = trtpick([[%s]]) if UnitName('target') ~= '%s' then TargetByName('%s', true) end return r"
                 % (name, esc(name), esc(also)),
                 "a player's pick by name; then by the name benilla's TargetByName gives a unit after UPDATE_ENTRY (AVATAR_SPAWN_NAME)")
    else:
        pk = lua("return trtpick([[%s]])" % name, "a player's pick by name")
    return [pk, w(1), mark(tag), lua("return trtread('%s')" % tag), w(1)]


def gm_on():
    return [say(".gm on"), w(1)]


def hop(cmd, why, wait=6):
    """A setup move: GM on (nothing aggroes on the landing), then the port. FALLBACK, said."""
    return gm_on() + [say(cmd, "FALLBACK, setup: %s" % why), w(wait)]


def player():
    """GM off: One is a player again (GM visible on, so a unit sees One as it sees any player)."""
    return list(GM_OFF)


def tidy(keep, ticks=10):
    """What stands within 28 yd of One dies to GM hits except `keep`, with GM OFF: a GM's faction is friendly to all and
    TargetNearestEnemy finds nobody while One is a GM (DM, i2-20261101-002321). Ends with the combat released."""
    return kill_around(keep, ticks) + [say(".combatstop One", "FALLBACK, setup: what the hop pulled and did not die lets go of One"), w(2),
                                       clear_target(), w(0.5)]


def world_line(mk="ai"):
    return world_proof("npc_malfurionAI", mk, "Malfurion Stormrage runs the module's class (a C++ world) or EventAI (a rows world): "
                                              "the line names the mode this run played (MF15)")


def proof_actions():
    """The lint's lab proof: a Malfurion is summoned beside One (the one unit the module owns a class for) and `.npc aiinfo` is read.
    Round 1: with One GM off the summon reaches the client 3.0-3.2 s later (w1-20261101-225343 st-statues: summon 21:54:21.875,
    `seen 15362` 22:54:25.059), so a one-shot pick after 3 s found nobody and the aiinfo read "You should select a creature.":
    the pick loops until he is the target (up to 10 s)."""
    return [say(".npc summon 15362", "FALLBACK, setup: a Malfurion only to read the world: his AI says the mode"), w(1)] + \
        lab_proof("Malfurion Stormrage")


def st_setup(hop_cmd, hop_why, keep="", clean=True, extra=(), checks=(), text=None, seen=None):
    """Setup, a control step: GM and god on, out, unbound, a new instance by the hop; then (GM off) the tidy, then the helper
    and the world proof. Ends with GM OFF."""
    after = []
    if clean:
        after += player() + tidy(keep)
    after += [helpers()] + proof_actions() + list(extra)
    return setup_step(hop_cmd, hop_why, seen, after, more_checks=[world_line()] + list(checks), text=text)


def SP(entry, ids):
    """(text, any) for E: a cast of one of these spells by that creature, as its start or its cast."""
    xs = ["start %d by %d" % (i, entry) for i in ids] + ["spell %d by %d" % (i, entry) for i in ids]
    return xs[0], xs[1:]


def espell(entry, ids, after, within, quote, mn=1):
    t, a = SP(entry, ids)
    return E(t, any_=a, after=after, within=within, mn=mn, quote=quote)


def engage(name, entry, mk, why="the pull"):
    """One lands beside the unit with GM on; the mark is set right before `.gm off`, which pulls him as a player; the GM
    hit (spell form, 1 point) is the fallback pull. `mk` is the moment of the pull."""
    return [mark(mk)] + player() + [pick_alive(name), w(0.5),
                                    say(GM_HIT % 1, "FALLBACK: the pull is a GM hit, if `.gm off` has not pulled him already"),
                                    wait_for("wire", LINE_ATT % entry, 8, after=mk)]


def slot_read(slot, mk):
    return [mark(mk), say(".debug instancedata %d" % slot), w(3)]


def door_read(guid, mk):
    return [mark(mk), say(".gobject info %d" % guid), w(3)]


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


# the six protectors (SHEET 1.1): name, entry, spawn guid
PROTECTORS = [("Zolo", 5712, 39843), ("Gasher", 5713, 39844), ("Loro", 5714, 39845), ("Hukku", 5715, 39846),
              ("Zul'Lor", 5716, 34522), ("Mijan", 5717, 39847)]
BARRIER = 399323
DOOR1, DOOR2 = 399321, 399322
# 5.8 yd from the barrier (SHEET 5.1), a GM read spot: the floor there is about -90.8, so the landing is half a yard above it (the
# spec's -91.2 is under it). Which side of the barrier the point lies on is a first-run look; `.gobject info` reads the state by
# guid either way (no range check, Commands.cpp:9723-9775).
BARRIER_AT = ".go xyz -515.0 -80.0 -90.3 109"


def kill_protectors(why):
    """The six protectors die to GM hits, one hop each (they stand 60+ yd apart): the fight is st-protectors', here the barrier
    opens so a card behind it may play. FALLBACK, quoted. Ends at the sixth, GM on."""
    a = []
    for (nm, entry, g) in PROTECTORS:
        a += hop(".go creature %d" % g, "%s: %s dies to a GM hit (%s)" % (why, nm, "st-protectors plays the fight")) + \
            gm_kill(nm, entry) + [say(".combatstop One"), w(1)]
    return a


# ================================================================ st-statues (AT1-AT11, AT13, AT15, AT17)
FLOOR_WHY = ("the gallery rings a pit and a straight walk between the statues is not proven, so the clicks are the player's "
             "and the way between the statues is a hop")


def statue_hop(name, mk=None, ticks=8):
    """GM on, the hop to the statue (the object's own spawn), then GM off, then the tidy. `mk` is set right before `.gm off`: the
    `go-` lines of the unspawned objects (the unlit lights) come at it. Ends with One a player beside the statue."""
    _i, s = statue(name)
    a = hop(".go object %d" % s[1], FLOOR_WHY)
    if mk:
        a += [mark(mk)]
    return a + player() + tidy("Atal'alarion", ticks)


def toggle(mk):
    """The light read without a hop: GM on, off again; `mk` is set right before `.gm off`."""
    return [say(".gm on"), w(2), mark(mk), say(".gm off"), w(2), say(".gm visible on"), w(1)]


def right_click(name, mk, wait=9):
    """The player clicks the statue (an Opening cast of 5 s); the trap windows run from the mark to +10."""
    _i, s = statue(name)
    a = [mark(mk), click_obj(s[1], "the player clicks the statue %s (Opening, a 5 s cast)" % name)]
    return a + [w(wait)] if wait else a


def no_trap(mk, why, within=10):
    return F(TRAP_PREFIX[0], any_=TRAP_PREFIX[1:], after=mk, within=within, quote=why)


def one_trap(mk, why, mx=1, within=10):
    return E(TRAP_LINES[0], any_=TRAP_LINES[1:], after=mk, within=within, mn=1, mx=mx, quote=why)


def toggled(mk):
    return E("go- ", after=mk, within=4, mn=1, premise=True,
             quote="the GM toggle sent the player the unspawned objects (an unlit light's `go-` line); otherwise the read gave nothing "
                   "and the card cannot judge")


def lit(name, mk, why):
    """F: the statue's small light is lit (spawned), so the toggle gives no `go-` line of its guid."""
    return F(light_line(name), after=mk, within=4, quote=why)


def unlit(name, mk, why):
    return E(light_line(name), after=mk, within=4, mn=1, quote=why)


def statues_in_order(reads):
    """The six right clicks in order, with a wrong click at NE after the first (AT5). Returns (actions, checks): the card
    st-reload uses it with reads=False (the clicks only), st-statues with the reads."""
    a, c = [], []
    seq = [("S", "r1", None), ("NE", "w2", "S"), ("N", "r2", "NE"), ("SW", "r3", "N"), ("SE", "r4", "SW"), ("NW", "r5", "SE")]
    n = 1
    for (st, mk, prev) in seq:
        g = "g%d" % (n + 1)
        n += 1
        a += statue_hop(st, mk=g if reads else None) + right_click(st, mk)
        if not reads:
            continue
        if prev == "S":
            c += [toggled(g), lit("S", g, "AT4: S's small light (315000) is lit after its right click: no `go-` line of its guid (`inst:320-335`; rows 1090009)")]
        elif prev == "NE":
            c += [toggled(g), unlit("NE", g, "AT3/AT5: the wrong NE lit nothing: its small light (315005) is still unspawned (a `go-` line)")]
        elif prev:
            c += [toggled(g), lit(prev, g, "AT4: %s's small light (%d) is lit after its right click: no `go-` line of its guid"
                                  % (prev, 315000 + statue(prev)[0]))]
        if mk == "w2":
            c.append(one_trap(mk, "AT5: a wrong statue between right ones springs exactly one trap (NE after S) and resets nothing (`inst:131-159`, "
                                  "a member counter)"))
        else:
            c.append(no_trap(mk, "AT4/AT5: the right statue %s springs no trap, though a wrong one came between (`inst:320-335`, the order "
                                 "is not reset)" % st))
    return a, c


def statues_card():
    # ---- Setup: the statue floor beside N, tidied; the helper and the world proof (st_setup); then the hidden Atal'alarion read
    setup = st_setup(".go object %d" % statue("N")[1][1], "into the instance at the statue N: " + FLOOR_WHY, keep="Atal'alarion")
    setup.actions += [mark("q0")] + read_pick("h1", "Atal'alarion") + [w(6)]
    setup.checks += [
        E("h1 [", "lua", after="h1", within=3, mn=1, premise=True, quote="the read h1 ran (its window has a line); otherwise cannot judge"),
        F("h1 [Atal'alarion]", "lua", after="h1", within=3,
          quote="AT1: Atal'alarion is hidden until the sixth statue: a player cannot pick him (`inst:230-238`; rows hook 1090034 under 230064)"),
        F("seen 8580", after="q0", within=8,
          quote="AT1: and he is not sent to the player on the statue floor (a quiet GM-off hold: a GM toggle would send him again)")]

    # ---- Wrong: N first (the second in order), then the same statue again
    a = right_click("N", "w0", wait=8) + slot_read(4, "i4") + toggle("g1") + [
        mark("w1"), use_obj(statue("N")[1][1], "FALLBACK: the second click is sent as a use: the client greys a statue that is IN_USE, and "
                                              "the server must be the one that judges the second click (a34e5)"), w(11)]
    c = [one_trap("w0", "AT2: a wrong statue springs exactly one trap at the player, one of 12354 / 18948 / 18949 (`inst:337-352`, one Use "
                        "since the core's D2 fix; rows 1090003-1090008 -> 1090015-1090032)"),
         idat(4, "i4", 1, "AT6: the first use sets slot 4 = 1 (`st:190`; rows 1090040-1090045 p0)"),
         toggled("g1"),
         unlit("N", "g1", "AT3: a wrong statue lights nothing: N's small light (315001) is still unspawned (its `go-` line)"),
         one_trap("w1", "AT3: a wrong statue stays usable: a second click springs a trap again (`inst:337-352` sets no flag; rows WRONG_k sets none)",
                  mx=None)]
    wrong = Step("Wrong", "the wrong statue N first: one trap, slot 4 = 1, no light; the second click springs a trap again (AT2, AT3, AT6)", a, c)

    # ---- Order: S, NE wrong, N, SW, SE, NW
    a, c = statues_in_order(True)
    order = Step("Order", "S right, NE wrong, then N, SW, SE, NW right: no trap at a right one, each light lit, the order not reset (AT4, AT5)",
                 a, c)

    # ---- Sixth: NE; the yell, Atal'alarion, the Idol and the big lights
    a = statue_hop("NE", mk="g8") + [lua("return 'quiet hold'", "a quiet GM-off hold: Atal'alarion is still hidden"), mark("q1"), w(5.5)] + \
        right_click("NE", "r6", wait=0) + [
        wait_for("chat", "Atal'alarion yells:", 14, after="r6"), mark("ban"), w(1)] + look("Atal'alarion") + [w(1)] + zoom_out() + \
        [shot("atalalarion"), w(2)] + read_pick("a6", "Atal'alarion") + [w(2)]
    c = [toggled("g8"), lit("NW", "g8", "AT4: NW's small light (315004) is lit after its right click: no `go-` line of its guid"),
         F("seen 8580", after="q1", within=5, quote="AT1: Atal'alarion is still hidden just before the sixth statue (a quiet GM-off hold)"),
         E("Atal'alarion yells:", "chat", after="r6", within=14, mn=1,
           quote="AT7: the sixth statue: \"Atal'alarion yells: My banishment is ended! Let the blood flow!\" (Troll: the speaker is read; "
                 "`inst:103-129` -1109014; rows 1090033 p0). The window runs from the click: the yell can come before `ban`"),
         E("sound 2d 5859", after="r6", within=14, mn=1, quote="AT7: and the yell's sound 5859"),
         E("seen 8580", after="r6", within=14, mn=1, quote="AT8: Atal'alarion is visible after the sixth statue (`inst:103-129`; rows 1090033 p1-p2)"),
         E("go+ 148838", after="r6", within=14, mn=1, quote="AT9: the Idol of Hakkar 148838 appears (`inst:103-129`; rows 1090033 p3)"),
         E("go+ 148937", after="r6", within=14, mn=1, quote="AT10: the big lights 148937 come (mn 1: some may be in sight already; `inst:192-199`; rows 1090033 p4-p9)"),
         E("a6 [Atal'alarion]", "lua", after="a6", within=3, mn=1, quote="AT8: and a player can pick him (selectable)"),
         EYES("atalalarion", "AT17: Atal'alarion rises beside the Idol (a screenshot)")]
    sixth = Step("Sixth", "NE is the sixth statue: the banishment yell and its sound, Atal'alarion visible and selectable, the Idol and the big lights (AT7-AT10, AT17)", a, c)

    # ---- Again: a click on S after the sixth
    a = statue_hop("S") + [mark("a1"), use_obj(statue("S")[1][1], "FALLBACK: the click is sent as a use: the client greys a statue with no "
                                                                 "interaction, and the server must be the one that judges it"), w(8)] + \
        door_read(statue("S")[1][1], "ga") + [w(3)]
    c = [no_trap("a1", "AT11: a click on S after the sixth springs no trap (`NO_INTERACT` on every right statue; rows 1090033 p10-p15)", within=12),
         E("GO State: ", "chat", after="ga", within=4, mn=1, premise=True,
           quote="a `.gobject info` reply is in the window (the chat line the forbid below reads); otherwise cannot judge"),
         F("Atal'alarion yells:", "chat", after="a1", within=12,
           quote="AT11: and no second banishment yell (the sixth statue's script ran once)")]
    again = Step("Again", "a use of S after the sixth statue: no trap, no second yell (AT11)", a, c)

    # ---- Fight: Atal'alarion's aggro yell and his spells, the kill
    a = hop(".go creature 34521", "the pit floor where he stands: the way down is not a player's here (" + FLOOR_WHY + ")") + \
        engage("Atal'alarion", 8580, "y0") + [FACE, MELEE_ON, w(26), MELEE_OFF] + \
        kill("Atal'alarion", 8580, "kd", dmg_for(8580)) + [say(".combatstop One"), w(2)]
    c = [E(LINE_ATT % 8580, after="y0", within=14, mn=1, premise=True, quote="Atal'alarion fights One (the pull); otherwise cannot judge"),
         E("Atal'alarion yells:", "chat", after="y0", within=20, mn=1,
           quote="AT13: his aggro: \"Atal'alarion yells: I'll feast on your bones!\" (Troll: the speaker is read; `inst:281-290` -1109013; rows 858002 "
                 "under 43001). The mark is before `.gm off`: he aggroes as GM drops"),
         E("sound 2d 5860", after="y0", within=20, mn=1, quote="AT13: and the yell's sound 5860"),
         espell(8580, [12887, 6524], "y0", 30, "AT15: his fight: Sweeping Slam 12887 and Ground Tremor 6524 (list)")]
    fight = Step("Fight", "Atal'alarion is pulled and held: his aggro yell, his spells, then the kill (AT13, AT15)", a, c)

    return finish(setup, [wrong, order, sixth, again, fight])


add("st-statues", "Atalalarion", "Sunken Temple: the six statues and Atal'alarion (AT1-AT11, AT13, AT15, AT17)", statues_card(), 420, "both",
    header=["Measures AT1-AT11, AT13, AT15, AT17 (SHEET 1.4). The statues are the player's clicks; the way between them is a marked hop "
            "(FALLBACK): the gallery rings a pit and a straight walk is not proven. The lights are read by the GM toggle (a34e1's read): "
            "an unlit small light gets a `go-` line, a lit one none. A GM toggle sends Atal'alarion again, so his `seen` is forbidden only "
            "in quiet GM-off holds (Setup, and just before the sixth click). The yell windows of the sixth statue (AT7-AT10) run from the "
            "click mark `r6`, not from `ban`: the lines can come before the wait_for returns. AT12 (slot 4 after the sixth) and AT16 "
            "(his spawn yell at the grid load) are not carded (SHEET). the lab’s facts: the D2 core fix is on every C++ world, so AT2 and AT4 "
            "are written to the fixed behaviour."],
    timeout=640)


# ================================================================ st-protectors (PR1-PR13)
ST2 = ("Pending fix ST2 (module fork 8f390b983, the rows in the st-rows package): red until the lab’s build and the rows apply land; "
       "not a known red to keep")
PROT_SPELLS = {5712: [12058, 12506], 5713: [15580], 5714: [3639, 8242], 5715: [12279, 12790, 12471, 9081], 5716: [12530],
               5717: [12492, 8362, 11899]}
PROT_ROWS = {5712: "PR8", 5713: "PR9", 5714: "PR10", 5715: "PR11", 5716: "PR12", 5717: "PR13"}
LIST_TXT = {5712: "Chain Lightning 12058 / 12506", 5713: "15580", 5714: "3639 / Shield Slam 8242", 5715: "12279 / 12790 / 12471 / 9081",
            5716: "12530", 5717: "Healing Wave 12492 / 8362 / 11899"}


def protectors_card():
    # ---- Setup: Zul'Lor's channel is read here (PR2); the barrier is shut (PR1)
    setup = st_setup(".go creature 34522", "into the instance at Zul'Lor: the six protectors stand 60+ yd apart, a walk between them is not "
                                           "this card's", keep="Zul'Lor", clean=False,
                     text="a new instance at Zul'Lor; the barrier is read shut, the channel is read, the world proof is taken")
    setup.actions += hop(BARRIER_AT, "5.8 yd from Jammal'an's barrier, to read its state", 5) + door_read(BARRIER, "gb0")
    setup.checks += [
        E("13540 by 5716", after="in", within=40, mn=1, any_=["start 13540 by 5716"], premise=False,
          quote="PR2: the protectors channel Green Channeling 13540 out of combat (Zul'Lor read; base 5716xx)"),
        E("GO State: 1", "chat", after="gb0", within=4, mn=1,
          quote="PR1: Jammal'an's barrier (399323) is shut at the start (base state 1; `inst:161-203` opens it only if slot 5 is DONE; "
                "rows gameobject_spawn_state under 230211)")]

    # ---- Five: Zolo, Gasher, Loro, Hukku, Zul'Lor
    a, c = [], []
    for n, (nm, entry, g) in enumerate(PROTECTORS[:5], 1):
        p, k = "p%d" % n, "k%d" % n
        a += hop(".go creature %d" % g, "%s: the protectors stand 60+ yd apart" % nm, 6) + engage(nm, entry, p) + \
            [FACE, MELEE_ON, w(15), MELEE_OFF] + kill(nm, entry, k, dmg_for(entry)) + [say(".combatstop One"), w(2)]
        c.append(E(LINE_ATT % entry, after=p, within=14, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm))
        c.append(espell(entry, PROT_SPELLS[entry], p, 18, "%s: %s, his list (%s)" % (PROT_ROWS[entry], nm, LIST_TXT[entry])))
        if n == 1:
            a += slot_read(5, "i5a")
            c += [E("Instance data 5 = ", "chat", after="i5a", within=3, mn=1, premise=True,
                    quote="the slot read after the first death has its reply in the window; otherwise cannot judge"),
                  F("Instance data 5 = 3", "chat", after="i5a", within=3,
                    quote="PR4: after ONE protector slot 5 is not DONE: 1 on a C++ world, not 3 on a rows world (`inst:357-385` stores DONE only at the sixth "
                          "death). " + ST2)]
    a += slot_read(5, "i5b") + hop(BARRIER_AT, "5.8 yd from the barrier, to read its state", 5) + door_read(BARRIER, "gb5") + [mark("e5"), w(1)]
    c += [F("13540 by 5716", after="p5+3", within=9,
            quote="PR3: a pull ends Zul'Lor's channel: no Green Channeling 13540 from him in p5+3..p5+12 (base: removed on aggro)"),
          E("Instance data 5 = ", "chat", after="i5b", within=3, mn=1, premise=True,
            quote="the slot read after the fifth death has its reply in the window; otherwise cannot judge"),
          F("Instance data 5 = 3", "chat", after="i5b", within=3,
            quote="PR4: after FIVE protectors slot 5 is still not DONE (`inst:357-385`). " + ST2),
          E("GO State: 1", "chat", after="gb5", within=4, mn=1,
            quote="PR5: five dead: the barrier is still shut (`inst:360-375`; rows 109060 fails)"),
          F("The shield be down", "chat", after="k1", before="e5",
            quote="PR5: and Jammal'an's \"The shield be down\" yell has not come from the first death to the fifth (`inst:360-375`). The window "
                  "holds the slot and barrier replies, so the silence is read")]
    five = Step("Five", "Zolo, Gasher, Loro, Hukku and Zul'Lor are pulled, held and killed one by one: their spells; the barrier stays shut, slot 5 is not 3 (PR3-PR5, PR8-PR12)", a, c)

    # ---- Sixth: Mijan, and the barrier opens
    nm, entry, g = PROTECTORS[5]
    a = hop(".go creature %d" % g, "Mijan: the protectors stand 60+ yd apart", 6) + engage(nm, entry, "p6") + [FACE, w(2)] + \
        aura_info(nm, "au6") + [pick_alive(nm), FACE, MELEE_ON, w(12), MELEE_OFF] + kill(nm, entry, "k6", dmg_for(entry)) + [say(".combatstop One"), w(2)] + \
        slot_read(5, "i5c") + hop(BARRIER_AT, "5.8 yd from the barrier, to read its state", 5) + door_read(BARRIER, "gb6") + [w(2)]
    c = [E(LINE_ATT % entry, after="p6", within=14, mn=1, premise=True, quote="Mijan fights One (the pull); otherwise cannot judge"),
         E("id: 8148 eff: 0 type: ", "chat", after="au6", within=3, mn=1,
           quote="PR13: Mijan has Thorns Aura 8148 from his aggro (base 571702; the aura list of the unit)"),
         espell(entry, PROT_SPELLS[entry], "p6", 20, "PR13: Mijan: %s, his list (571706, list)" % LIST_TXT[entry]),
         E("The shield be down! Rise up Atal'ai! Rise up!", "chat", after="k6", within=6, mn=1, mx=1,
           quote="PR6: the sixth dead: \"Jammal'an the Prophet yells: The shield be down! Rise up Atal'ai! Rise up!\" once (`inst:376-383` -1109005, "
                 "zone; rows 1090037 p1-p2, 4490 datalong 6)"),
         E("sound 2d 5861", after="k6", within=6, mn=1, quote="PR6: and the yell's sound 5861"),
         idat(5, "i5c", 3, "PR4: the sixth protector's death sets slot 5 = 3, the first time it does (`inst:357-385`; base death row). " + ST2),
         E("GO State: 0", "chat", after="gb6", within=4, mn=1,
           quote="PR7: the barrier opens at the sixth death (`inst:376-379` `DoUseDoorOrButton`; rows 1090037 p0, cmd 80 state 0)")]
    sixth = Step("Sixth", "Mijan is pulled and killed: Thorns Aura, his spells, then slot 5 = 3, Jammal'an's yell and the barrier open (PR4, PR6, PR7, PR13)", a, c)
    return finish(setup, [five, sixth])


add("st-protectors", "Protectors", "Sunken Temple: the six protectors and Jammal'an's barrier (PR1-PR13)", protectors_card(), 360, "both",
    header=["Measures PR1-PR13 (SHEET 1.5). Each protector is reached by a marked hop (FALLBACK: they stand 60+ yd apart) and pulled by "
            "`.gm off`; the kills are GM hits after a held fight. The barrier's state is read next to it (a setup move).",
            "L4 / " + ST2 + ". After the fix slot 5 reaches 3 only at the SIXTH protector's death (before it: 1 on a C++ world, not 3 on a rows "
            "world), and the barrier opens and the yell comes at that death alone. PR4 is therefore read at the sixth kill, and forbidden "
            "after the first and after the fifth."],
    timeout=620)


# ================================================================ shared: a quiet hold, Jammal'an's death by a GM hit
JAMMALAN = "Jammal'an the Prophet"
ERANIKUS = "Shade of Eranikus"


def quiet(mk, secs, why="a quiet GM-off hold: a GM toggle would send the hidden units again"):
    """The mark is directly before a world action (the lint's anchor rule); the hold is `secs` long."""
    return [mark(mk), lua("return 'quiet hold'", why), w(secs)]


def jammalan_dies(why):
    """A GM kill of Jammal'an (the fight is st-jammalan's): hop, the pick is waited for, `.damage`, the combat released. Ends GM on."""
    return hop(".go creature 39737", "Jammal'an: %s" % why) + gm_kill(JAMMALAN, 5710) + [say(".combatstop One"), w(1)]


def barrier_read(mk):
    return hop(BARRIER_AT, "5.8 yd from Jammal'an's barrier, to read its state", 5) + door_read(BARRIER, mk)


# ================================================================ st-jammalan (JM1-JM6, JM8-JM13)
JM_MANA = lua("return 'jmana ' .. tostring(UnitName('target')) .. ' mana ' .. tostring(UnitMana('target')) .. '/' .. "
              "tostring(UnitManaMax('target')) .. ' hp ' .. tostring(UnitHealth('target')) .. '/' .. tostring(UnitHealthMax('target'))",
              "a read only: his mana and HP around the Healing Wave's window (round 2: 4-92 of 2041 after the pull, below its 145)")


def jammalan_card():
    # ---- Setup: the six protectors die to GM hits (st-protectors plays their fight); the barrier is open
    setup = st_setup(".go creature 39843", "into the instance at Zolo: the six protectors die to GM hits and the barrier opens",
                     clean=False, extra=kill_protectors("st-protectors plays the fight") + barrier_read("gb0") + slot_read(5, "i5"),
                     checks=[E("GO State: 0", "chat", after="gb0", within=4, mn=1, premise=True,
                               quote="the barrier is open after the six protectors (PR7; st-protectors' mechanic, a premise here); otherwise cannot judge"),
                             idat(5, "i5", 3, "slot 5 = 3 after the six protectors (PR4; a premise here); otherwise cannot judge", premise=True)],
                     text="a new instance; the six protectors die to GM hits, the barrier is read open; the world proof is taken")

    # ---- Before: Dreamscythe and Weaver hidden, the Shade of Eranikus not selectable (JM1)
    a = hop(".go creature 1177976", "Dreamscythe's place: he is hidden before Jammal'an's death, a player there sees nothing", 6) + \
        player() + tidy("Dreamscythe", 6) + quiet("q1", 6) + \
        hop(".go creature 1177977", "Weaver's place: the same", 6) + player() + tidy("Weaver", 6) + quiet("q2", 6) + \
        hop(".go creature 39842", "the Shade of Eranikus: asleep and unselectable before Jammal'an's death", 6) + player() + \
        tidy(ERANIKUS, 6) + read_pick("e1", ERANIKUS) + [w(1)]
    c = [F("seen 5721", after="q1", within=5.5,
           quote="JM1: Dreamscythe is hidden and idle before Jammal'an dies (`inst:240-271`; rows hook 1090035 under 229237): a quiet hold at his place"),
         F("seen 5720", after="q2", within=5.5, quote="JM1: and Weaver is hidden (the same hook, 1090036)"),
         E("e1 [", "lua", after="e1", within=3, mn=1, premise=True, quote="the read e1 ran (its window has a line); otherwise cannot judge"),
         F("e1 [" + ERANIKUS + "]", "lua", after="e1", within=3,
           quote="JM1: the Shade of Eranikus is not selectable before Jammal'an dies: a player's pick finds nobody (`inst:240-271`; rows 1090035)")]
    before = Step("Before", "before Jammal'an's death: Dreamscythe and Weaver are not sent to a player at their places, the Shade of Eranikus cannot be picked (JM1)", a, c)

    # ---- Pull: the yell, slot 6 = 1, the trolls, the Hex
    a = hop(".go creature 39737", "Jammal'an: behind the barrier, a hop is the way (his pack stands around him)", 6) + \
        engage(JAMMALAN, 5710, "jp") + [FACE, JM_MANA] + slot_read(6, "i6a") + [MELEE_ON, w(17), MELEE_OFF, JM_MANA]
    c = [E(LINE_ATT % 5710, after="jp", within=14, mn=1, premise=True, quote="Jammal'an fights One (the pull); otherwise cannot judge"),
         E("The Soulflayer comes!", "chat", after="jp", within=7, mn=1,
           quote="JM2: his aggro: \"Jammal'an the Prophet yells: The Soulflayer comes!\" (base 571001)"),
         E("sound 2d 5862", after="jp", within=7, mn=1, quote="JM2: and the yell's sound 5862"),
         idat(6, "i6a", 1, "JM2: his aggro sets slot 6 = 1 (IN_PROGRESS; base 571001, `inst:430-444`)"),
         E(LINE_ATT % 5263, any_=[LINE_ATT % 5271, LINE_ATT % 5273], after="jp", within=10, mn=1,
           quote="JM3: the trolls within 150 yd join the fight, one of 5263 / 5271 / 5273 (`inst:430-444`; rows 571012 under 43001, by entry). "
                 "The tidy spared the pack"),
         E("12479 by 5710", after="jp+6", within=10, mn=1, quote="JM4: Hex of Jammal'an 12479 at 7-12 s into the fight (base 571003)"),
         E("Join us!", "chat", after="jp+6", within=10, mn=1, quote="JM4: and \"Join us!\" with it (sound 5864)"),
         espell(5710, [12468, 8376], "jp", 22, "JM12: his list: 12468 / 8376")]
    pull = Step("Pull", "Jammal'an is pulled and held: his yell, slot 6 = 1, the trolls join, the Hex and \"Join us!\", his spells (JM2-JM4, JM12)", a, c)

    # ---- Fight: the Healing Wave below 80 %, the yell at 15 %
    # Round 2 (w1-20261101-234255 and i2-20261101-234325 st-jammalan, the jmana reads): he enters this step with 4-92 mana of
    # 2041 on both modes and stays there, below Healing Wave 12492's 145 (spell_template), so no 12492 by 5710 comes at all. His
    # seen casts (2 x Flamestrike 12468 at 260, 4 x Earthgrab Totem 8376 at 95 on w1) spend 900; the rest of the drain is not on
    # the wire (SHEET 9.3). The card restores his mana before the HP step: the event is what is measured, not his mana budget
    a = kill_around(JAMMALAN, 24) + [pick_alive(JAMMALAN), w(0.5), JM_MANA, mark("mm"),
                                     say(".modify mana 2041", "FALLBACK, setup: his mana is full again (2041/2041) before the HP step, "
                                                              "so the Healing Wave below 80 % can be paid"), w(1), JM_MANA] + \
        hp_to(JAMMALAN, 78, "b79", "h79", 800) + \
        [JM_MANA, w(8), JM_MANA, w(8), JM_MANA] + hp_to(JAMMALAN, 13, "b14", "h14", 1500) + [JM_MANA, w(4)]
    c = [E("You changed MANA of <creature> to 2041/2041", "chat", after="mm", within=3, mn=1, premise=True,
           quote="his mana is full after the GM set (2041/2041), so the Healing Wave can be paid; otherwise cannot judge"),
         espell(5710, [12492], "b79", 40, "JM5: Healing Wave 12492 on himself below 80 % (base 571006) with his mana restored. The window starts "
                                          "before the HP step: the event fires when the HP crosses 80, a tick before 78"),
         E("Hakkar shall live again!", "chat", after="b14", within=30, mn=1, quote="JM6: at 15 %: \"Hakkar shall live again!\" (base 571011)"),
         E("sound 2d 5865", after="b14", within=30, mn=1, quote="JM6: and the yell's sound 5865")]
    fight = Step("Fight", "Jammal'an is brought to 78 % and 13 % by GM hits: the Healing Wave, the yell at 15 % (JM5, JM6)", a, c)

    # ---- Death: slot 6 = 3, Dreamscythe's yell, the Shade of Eranikus selectable
    a = kill(JAMMALAN, 5710, "jd", dmg_for(5710)) + [w(2)] + slot_read(6, "i6b") + [say(".combatstop One"), w(1)] + \
        hop(".go creature 39842", "the Shade of Eranikus: 230 yd from Jammal'an, a player's pick needs him in view", 6) + player() + \
        read_pick("e2", ERANIKUS) + [w(1)]
    c = [idat(6, "i6b", 3, "JM8: his death sets slot 6 = 3 (base 571002; `inst:386`)"),
         E("You know not what you do!", "chat", after="jd", within=12, mn=1,
           quote="JM9: his death: \"Dreamscythe yells: You know not what you do! We must destroy you for your own good.\" (`inst:386-429` -1109011; "
                 "rows 1090038 p4)"),
         E("seen 5721", after="jd", within=5, mn=1,
           quote="JM10: Dreamscythe is shown at Jammal'an's death (`inst:386-429`; rows 1090038 p1-p3, p5-p7): the client is sent him at once, "
                 "One GM off at the corpse (round 1: a later GM hop finds him already in view, no new `seen`)"),
         E("seen 5720", after="jd", within=5, mn=1, quote="JM10: and Weaver is shown (the same hook)"),
         E("e2 [" + ERANIKUS + "]", "lua", after="e2", within=3, mn=1,
           quote="JM11: the Shade of Eranikus is selectable after Jammal'an's death: a player's pick finds him (`inst:386-429`; rows 1090038 p0)")]
    death = Step("Death", "Jammal'an dies to a GM hit: slot 6 = 3, Dreamscythe's yell, the dragons are shown, the Shade of Eranikus can be "
                          "picked (JM8-JM11)", a, c)

    # ---- Dragons: Dreamscythe and Weaver shown, selectable, on their waypoints
    a = [mark("dg1")] + hop(".go creature 1177976", "Dreamscythe's place after Jammal'an's death (GM on: he is not drawn into a fight, and "
                                                       "a patrol is read)", 6) + quiet("dm1", 10, "a hold at his place: he walks his waypoints") + \
        look("Dreamscythe", friendly=True) + zoom_out() + [shot("dragons"), w(2)] + [mark("dg2")] + hop(".go creature 1177977", "Weaver's place after Jammal'an's death", 6) + \
        quiet("dm2", 8) + [w(1)]
    c = [E("move 5721", after="dg1", within=30, mn=2,
           quote="JM10: Dreamscythe walks his waypoints (movement 2): two moves in 30 s from the hop (round 1: he pauses at a waypoint, "
                 "a 10 s hold caught one move on w1)"),
         EYES("dragons", "JM13: the dragons over the ring after Jammal'an's death (a screenshot at Dreamscythe's place)")]
    dragons = Step("Dragons", "Dreamscythe walks his waypoints after Jammal'an's death; a screenshot (JM10, JM13)", a, c)
    return finish(setup, [before, pull, fight, death, dragons])


add("st-jammalan", "Jammalan", "Sunken Temple: Jammal'an the Prophet, his pack and what his death changes (JM1-JM6, JM8-JM13)", jammalan_card(), 320, "both",
    header=["Measures JM1-JM6 and JM8-JM13 (SHEET 1.6). The six protectors die to GM hits in Setup (st-protectors plays their fight). Jammal'an's "
            "HP steps are GM hits in the spell form, 800 per 2 s to 78 % and 1500 per 2 s to 13 %. The pack within 28 yd is killed in the "
            "Fight step, after JM3's window (jp+10). The Shade of Eranikus is picked at his own place (a hop: 230 yd from Jammal'an). JM7 "
            "(his kill sound) is not carded (One never dies). the lab’s HP (28999) is used for the kill. His mana is set full (`.modify mana 2041`, "
            "FALLBACK) before the HP steps: in round 2 he reached them with 4-92 of 2041, below Healing Wave's 145, on both modes."],
    timeout=560)


# ================================================================ st-eranikus (MF1, ER1-ER10)
def eranikus_card():
    # ---- Setup: the protectors and Jammal'an die (st-protectors' and st-jammalan's)
    setup = st_setup(".go creature 39843", "into the instance at Zolo: the protectors and Jammal'an die to GM hits (st-protectors' and st-jammalan's fights)",
                     clean=False, extra=kill_protectors("st-protectors plays the fight") + jammalan_dies("st-jammalan plays the fight") + slot_read(6, "i6"),
                     checks=[idat(6, "i6", 3, "slot 6 = 3 after Jammal'an (JM8; st-jammalan's mechanic, a premise here); otherwise cannot judge", premise=True)],
                     text="a new instance; the six protectors and Jammal'an die to GM hits; the world proof is taken")

    # ---- Walk: over 4016 without 8555 (MF1)
    a = hop(".go xyz -662.1 -22.0 -90.8 109", "the Eranikus room, 26 yd from the trigger 4016's centre (r 20): a player walks over it", 6) + player() + \
        tidy(ERANIKUS, 8) + [mark("t4"), walk_to(-662.1, 12.0, "a player's walk onto and across the trigger 4016 (centre y 3.8, r 20)"), w(12)]
    c = [F("seen 15362", after="t4", within=12,
           quote="MF1: without quest 8555 rewarded the trigger summons nobody (`st:159-162`; rows 10109010 condition 45). The walk is not read "
                 "back (the client has no position in an instance); the trigger's centre is 26 yd from the start, so a walk of 34 yd crosses it")]
    walk = Step("Walk", "One has not been rewarded 8555: a walk across the trigger 4016 summons no Malfurion (MF1)", a, c)

    # ---- Dreamscythe: sees One at 80 yd, aggro yell, spells
    # The mark is before `.gm off`: Dreamscythe walks a path and may see One the moment GM drops. The whelps there stand 4.7-10 yd
    # from the landing, so the tidy (GM off) runs before the walk; Dreamscythe himself is 85 yd off, out of its 28 yd.
    a = hop(".go xyz -512.0 0.0 -90.4 109", "85 yd south of Dreamscythe, on the way a player comes (floor about -90.9)", 6) + \
        [mark("dlm")] + player() + tidy("Dreamscythe", 8) + \
        [walk_to(-510.0, 40.0, "a player's walk towards him: inside his 80 yd sight"),
         wait_for("chat", "Turn back! Do not wake the dreamer!", 40, after="dlm")] + look("Dreamscythe") + [w(1)] + \
        hop(".go creature 1177976", "Dreamscythe: he walks a path, the pull is at his spawn", 6) + engage("Dreamscythe", 5721, "dp") + [w(2)] + \
        [pick_alive("Dreamscythe"), FACE, MELEE_ON, w(20), MELEE_OFF] + kill("Dreamscythe", 5721, "dk", dmg_for(5721)) + [say(".combatstop One"), w(2)]
    c = [E("Turn back! Do not wake the dreamer!", "chat", after="dlm", within=42, mn=1,
           quote="ER1: Dreamscythe sees the player within 80 yd: \"Dreamscythe yells: Turn back! Do not wake the dreamer!\" (base 572101). The "
                 "window holds the tidy (GM off) and the walk"),
         E(LINE_ATT % 5721, after="dp", within=14, mn=1, premise=True, quote="Dreamscythe fights One (the pull); otherwise cannot judge"),
         E("Turn back! Do not wake the dreamer!", "chat", after="dp", within=7, mn=1,
           quote="ER2: his aggro: the instance's \"Turn back! Do not wake the dreamer!\" (`inst:277-280` -1109012; rows 572103 under 43001)"),
         E("sound 2d 5866", after="dp", within=7, mn=1, quote="ER2: and the yell's sound 5866"),
         E("You know not what you do!", "chat", after="dp", within=7, mn=1, quote="ER3: his aggro: \"You know not what you do! ...\" (base 572102)"),
         E("12884 by 5721", any_=["12882 by 5721"], after="dp", within=24, mn=1, quote="ER4: Dreamscythe's list: 12884 / 12882")]
    dream = Step("Dreamscythe", "Dreamscythe sees One and calls, is pulled and held: his aggro yells, his spells, then the kill (ER1-ER4)", a, c)

    # ---- Weaver
    a = hop(".go creature 1177977", "Weaver: 85 yd from Dreamscythe", 6) + engage("Weaver", 5720, "wp") + [w(2), pick_alive("Weaver"), FACE, MELEE_ON, w(20), MELEE_OFF] + \
        kill("Weaver", 5720, "wk", dmg_for(5720)) + [say(".combatstop One"), w(2)]
    c = [E(LINE_ATT % 5720, after="wp", within=14, mn=1, premise=True, quote="Weaver fights One (the pull); otherwise cannot judge"),
         E("12884 by 5720", any_=["12882 by 5720"], after="wp", within=24, mn=1, quote="ER5: Weaver's list: 12884 / 12882")]
    weaver = Step("Weaver", "Weaver is pulled and held: his spells, then the kill (ER5)", a, c)

    # ---- Eranikus: stands up, slot 9 = 1, the yell, the whelps, War Stomp, Deep Slumber
    a = hop(".go creature 39842", "the Shade of Eranikus: the pull is at his spawn", 6) + engage(ERANIKUS, 5709, "ep") + slot_read(9, "i9") + \
        [FACE] + zoom_out() + [shot("eranikus"), pick_alive(ERANIKUS), MELEE_ON, w(32), MELEE_OFF] + kill(ERANIKUS, 5709, "ek", dmg_for(5709)) + [say(".combatstop One"), w(2)]
    c = [E(LINE_ATT % 5709, after="ep", within=14, mn=1, premise=True, quote="the Shade of Eranikus fights One (the pull); otherwise cannot judge"),
         EYES("eranikus", "ER6: the Shade of Eranikus stands up at the pull (a screenshot; rows 570903 p0)"),
         idat(9, "i9", 1, "ER7: his aggro sets slot 9 = 1 (base 570901)"),
         E("This evil cannot be allowed to enter this world", "chat", after="ep", within=8, mn=1,
           quote="ER7: and \"Shade of Eranikus yells: This evil cannot be allowed to enter this world! Come my children!\" (base 570901)"),
         E(LINE_ATT % 8319, after="ep", within=14, mn=1,
           quote="ER8: the dragonkin within 300 yd join: a Nightmare Whelp 8319 attacks (`inst:451-484`; rows 570903 p1-p4 under 43001)"),
         E("11876 by 5709", after="ep", within=28, mn=1, quote="ER9: War Stomp 11876 (base 570902)"),
         E("12890 by 5709", any_=["3391 by 5709"], after="ep", within=34, mn=1, quote="ER10: Deep Slumber 12890 / Thrash 3391 (list)")]
    eran = Step("Eranikus", "the Shade of Eranikus is pulled and held: he stands up, slot 9 = 1, his yell, the whelps, War Stomp, Deep Slumber, then the kill (ER6-ER10)", a, c)
    return finish(setup, [walk, dream, weaver, eran])


add("st-eranikus", "Eranikus", "Sunken Temple: the trigger without 8555, Dreamscythe, Weaver and the Shade of Eranikus (MF1, ER1-ER10)", eranikus_card(), 360, "both",
    header=["Measures MF1 and ER1-ER10 (SHEET 1.7, 1.8). The protectors and Jammal'an die to GM hits in Setup (st-protectors' and st-jammalan's "
            "fights). One has not been rewarded 8555, so the walk across the trigger 4016 summons no Malfurion. Dreamscythe's 80 yd sight is "
            "walked into from a hop 85 yd south of him (half a yard above the floor; the whelps there die to the tidy before the walk, and "
            "the ER1 mark is before `.gm off`: he walks a path and may see One as GM drops). The approach's collision is a first-run look. "
            "The world proof's Malfurion stands at Zolo, about 200 yd from the trigger. ER11 is not carded (a design note, SHEET 8.4)."],
    setup={"quests_absent": [8555]},
    timeout=600)


# ================================================================ st-malfurion (MF2-MF6, MF8-MF13, MF15)
TRIGGER_EDGE = ".go xyz -662.1 -16.5 -90.8 109"  # 20.3 yd from the trigger 4016's centre (-662.1, 3.8): a step puts a player in
SOUTH = (-662.1, -30.0)  # outside the trigger, in sight of the place Malfurion appears
MF_AT = (-662.1, -11.2)  # where he appears
QUEST_8733 = "Eranikus, Tyrant of the Dream"  # quest_template 8733's Title (sql/base tw_world_quest_template.sql; no update renames it)
QUEST_LOG = ("local n = GetNumQuestLogEntries() local f = 'no' for i = 1, n do local t = GetQuestLogTitle(i) "
             "if t and string.find(t, '%s', 1, true) then f = 'yes' end end "
             "return 'ql eranikus=' .. f .. ' entries=' .. n" % QUEST_8733)
# benilla 1.12 has no GetNumGossipAvailableQuests (round 1: a Lua error, i2 and w1): the gossip frame's available quests are
# GetGossipAvailableQuests' (title, level) pairs (benilla-ui script/gossip.rs:134-155)
MF_QUEST = ("local t = { GetGossipAvailableQuests() } local a = table.getn(t) / 2 local b = GetNumAvailableQuests() "
            "return 'mq g=' .. tostring(a) .. ' q=' .. tostring(b) .. ' title=' .. tostring(GetTitleText())")


def malfurion_card():
    # ---- Setup: no helper summon here (a Malfurion in sight would spoil the `seen` windows); the world proof is taken at his own Malfurion
    setup = setup_step(".go xyz -662.1 -22.0 -90.8 109", "into the instance south of the trigger 4016 (r 20); the trigger reads no instance state (`st:150-173`)",
                       None, [], [], "a new instance south of the trigger; quest 8555 is rewarded, 8733 is not taken")

    # ---- Quest taken: 8733 in the log, a walk across the trigger summons nobody (MF2)
    a = [lua("TargetUnit('player') return 'self'", "the GM command's target is One himself"), w(0.5),
         say(".quest add 8733", "FALLBACK, setup: the quest is taken by a GM command (its giver is Malfurion himself)"), w(1),
         lua(QUEST_LOG), w(1), clear_target(), w(0.5)] + hop(TRIGGER_EDGE, "the edge of the trigger 4016, on the south side", 5) + player() + \
        [mark("t1"), walk_to(-662.1, -2.0, "a player's walk onto the trigger 4016 with 8733 taken"), w(12), walk_to(*SOUTH), w(2)] + gm_on() + \
        [lua("TargetUnit('player') return 'self'", "the GM command's target is One himself"), w(0.5),
         say(".quest remove 8733", "FALLBACK, setup: the quest goes again, so the next walk has 8733 not taken"), w(1), clear_target(), w(0.5)]
    c = [E("ql eranikus=yes", "lua", any_=["ql eranikus=yes entries"], after="s1", within=14, mn=1, premise=True,
           quote="quest 8733 \"%s\" is in the quest log after the GM add (its title, quest_template 8733); otherwise cannot judge" % QUEST_8733),
         F("seen 15362", after="t1", within=12,
           quote="MF2: with 8733 taken the trigger summons nobody (`st:160`; rows 10109010 condition 109012)")]
    taken = Step("Quest taken", "8733 is in the log: a walk across the trigger 4016 summons no Malfurion (MF2)", a, c)

    # ---- Summon and lines: the walk onto the trigger, his appearance, his four lines, his npc flags
    a = hop(TRIGGER_EDGE, "the edge of the trigger 4016, on the south side", 5) + player() + \
        [mark("t0"), walk_to(*MF_AT, c="a player's walk onto the trigger 4016: quest 8555 rewarded, 8733 not taken"),
         wait_for("wire", "seen 15362 hp", 20, after="t0"), mark("roar"),
         wait_for("wire", "emote 2 by 15362", 6, after="roar"), mark("bow"),
         wait_for("chat", "Malfurion Stormrage says: Be steadfast", 6, after="bow"), mark("say1"), w(0.5)] + \
        gm_on() + [gm_pick("Malfurion Stormrage"), w(1), mark("ai", "the `lab` precondition's window: no knob line may come (the Sunken Temple has no knob boss)"),
                   say(".npc aiinfo"), w(2), mark("f0"), say(".npc info"), w(2), clear_target(), w(0.5)] + \
        look("Malfurion Stormrage", friendly=True) + \
        [wait_for("chat", "bring him back into this world", 45, after="say1",
                  c="his fourth line: the npc flags turn 3 five seconds after it (rows 1090051 -> 1090052; the C++ timer the same)"),
         mark("l4"), w(6.5), gm_pick("Malfurion Stormrage"), w(1), mark("f3"), say(".npc info"), w(2), clear_target(), w(0.5)]
    c = [E("seen 15362 hp", after="t0", within=14, mn=1,
           quote="MF3: with 8555 rewarded and 8733 not taken Malfurion comes at -662.1 -11.2 -90.8 (`st:168-170`; rows 1090001)"),
         F("seen 15362", after="t0", within=2.5,
           quote="MF5: and he is hidden at first (ctor `VISIBILITY_OFF`; rows `SET_VISIBILITY` 0): no `seen` in the first 2.5 s"),
         E("seen 15362 hp", after="t0+2.5", within=4, mn=1,
           quote="MF6: he becomes visible at 3 s (`st` timer; rows 1090046 p0): the first `seen` in t0+2.5..t0+6.5 (the walk onto the "
                 "trigger is a step from its edge)"),
         E("The walls of the chamber tremble", "chat", after="t0", within=4, mn=1,
           quote="MF4: the text emote \"The walls of the chamber tremble. Something is happening...\" at his coming (ctor -1109000 type 2; "
                 "rows 1536201 -> 11191). The C++ says it in the AI's constructor: whether a client hears it is a first-run fact (SHEET 7)"),
         E("emote 2 by 15362", after="roar+0.6", within=1.2, mn=1, quote="MF8: the bow (emote 2) at 4.5 s (`st` timer; rows 1090047)"),
         E("Malfurion Stormrage says: Be steadfast", "chat", after="bow+0.75", within=1.5, mn=1,
           quote="MF9: at 6.5 s \"Malfurion Stormrage says: Be steadfast, champion. ...\" (-1109001; rows 1090048)"),
         world_proof("npc_malfurionAI", "ai", "MF15: Malfurion Stormrage (the trigger's own) runs the module's class (a C++ world) or EventAI (a rows world)"),
         E("Tyrant of the Dream", "chat", after="say1+8.5", within=3, mn=1, quote="MF10: at 16.5 s his second line (-1109002; rows 1090049)"),
         E("wants nothing more than", "chat", after="say1+18.5", within=3, mn=1, quote="MF10: at 26.5 s his third line (-1109003; rows 1090050)"),
         E("bring him back into this world", "chat", after="say1+26.5", within=3, mn=1, quote="MF10: at 34.5 s his fourth line (-1109004; rows 1090051)"),
         F("Malfurion Stormrage says:", "chat", after="say1+1", within=7,
           quote="MF10: and none of his lines comes between the first and the second (the window holds the aiinfo and npc info replies)"),
         E("npcFlags: 0.", "chat", after="f0", within=3, mn=1, quote="MF11: his npc flags are 0 while he speaks (ctor; rows 1536201 flags off)"),
         E("npcFlags: 3.", "chat", after="f3", within=3, mn=1,
           quote="MF11: and 3 at 39.5 s, 5 s after his fourth line (the quest giver and gossip; rows 1090052). Read 7.5 s after the line "
                 "(round 1: a fixed wait read w1's rows at 4.98 s after it, a frame early)")]
    summon = Step("Summon", "One walks onto the trigger: the chamber trembles, Malfurion comes hidden, is seen at 3 s, bows and speaks his four lines, his npc flags are 0 then 3; the world proof is taken at him (MF3-MF6, MF8-MF11, MF15)", a, c)

    # ---- Quest: he offers 8733 (MF12). Round 2 (i2-20261101-234325, w1-20261101-235659: `mq g=0 q=0` on both modes): 8733 asks
    # Brood of Nozdormu (910) at Neutral or better (quest_template RequiredMinRepFaction 910, RequiredMinRepValue 0;
    # Player::SatisfyQuestReputation, Player.cpp:15595, via CanTakeQuest 14649 in PrepareQuestMenu 14433) and One stands at the
    # faction's base -42000 (Hated), so no quest is offered. A player at this point of the chain has the Brood's standing from the
    # quests before it; the card sets it (.modify rep 910 0, Neutral)
    a = [lua("TargetUnit('player') return 'self'", "the GM command's target is One himself"), w(0.5), mark("rp"),
         say(".modify rep 910 0", "FALLBACK, setup: One is Neutral with Brood of Nozdormu (910), as 8733 asks (RequiredMinRepValue 0); "
                                  "the faction's base is Hated"), w(1), clear_target(), w(0.5)] + \
        player() + [walk_to(-662.1, -14.2, "a player's walk to 3 yd from him"), w(1)] + look("Malfurion Stormrage", friendly=True) + \
        [click("Malfurion Stormrage"), w(2), mark("mq"), lua(MF_QUEST), w(1)]
    c = [E("reputation of", "chat", after="rp", within=3, mn=1, premise=True,
           quote="One is Neutral with Brood of Nozdormu (910) after the GM set (\"Faction ... reputation of ... was set to 0\"), as 8733 "
                 "asks; otherwise cannot judge"),
         E("mq g=1", "lua", any_=["q=1", "title=" + QUEST_8733], after="mq", within=3, mn=1,
           quote="MF12: he offers quest 8733: a gossip or quest frame with one available quest, or the quest's own frame (its title) "
                 "(base npc_flags and the quest relation)")]
    quest = Step("Quest", "One clicks Malfurion: he offers the quest 8733 (MF12)", a, c)

    # ---- Again: a second pass with him in sight summons nobody (MF13)
    a = [walk_to(*SOUTH, c="a player's walk off the trigger, to the south"), w(2), mark("t2"),
         walk_to(-662.1, -12.5, "a player's walk onto the trigger again, with Malfurion standing within 50 yd"), w(12)]
    c = [F("seen 15362", after="t2", within=12,
           quote="MF13: a second pass with a Malfurion within 50 yd summons none (`st:165-166`; rows 10109010 condition 109013 reversed). He stays in "
                 "sight, so a second create line would be a second Malfurion")]
    again = Step("Again", "One walks off the trigger and on again: no second Malfurion (MF13)", a, c)
    return finish(setup, [taken, summon, quest, again])


add("st-malfurion", "Malfurion", "Sunken Temple: the trigger 4016, Malfurion's appearance, his lines and his quest (MF2-MF6, MF8-MF13, MF15)", malfurion_card(), 200, "both",
    header=["Measures MF2-MF6, MF8-MF13 and MF15 (SHEET 1.8). Quest 8555 is rewarded and 8733 is absent by the card's [setup]. The trigger is "
            "walked onto from a hop to its south edge (areatriggers ignore a GM: GM off first). The world proof is taken at the trigger's own "
            "Malfurion (a premise on the class token), not at a summoned one, which would stand in sight and spoil the `seen` windows. MF4 "
            "(the text emote \"The walls of the chamber tremble\") is read in t0..t0+4: the C++ says it in the AI's constructor, and whether "
            "a client hears it is a first-run fact (SHEET 7: if the C++ run misses it, MF4 becomes U). MF7 is not carded (SHEET). The "
            "quest-log premise reads 8733's own title, \"" + QUEST_8733 + "\". Before the click One is set Neutral with Brood of Nozdormu "
            "(`.modify rep 910 0`, FALLBACK): 8733 asks 910 >= 0 and the faction's base is Hated (round 2: no quest offered on both modes)."],
    setup={"quests_rewarded": [8555], "quests_absent": [8733]},
    timeout=360)


# How many of an item the bags hold (no GetItemCount in 1.12: a bag scan, the Deadmines cards' idiom), and the client's shift-click loot switch.
BAG_COUNT = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
             "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':') then "
             "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end ")
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"


# ================================================================ st-avatar (AV1-AV13, AV19), st-avatar-fail (AV14-AV16, AV18)
FOCUS = 99877
EGG = 10465
BLOOD = 10460
FLAMES = [(47561, -435.4, 248.9), (47562, -499.1, 248.6), (47563, -499.1, 303.5), (47564, -434.9, 303.8)]
CIRCLE = (-467.0, 276.0)
EGG_USE = ("for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
           "if l and string.find(l, 'item:%d:') then UseContainerItem(b, s) return 'egg used' end end end return 'egg missing'" % EGG)
AVATAR_NAME = "Avatar of Hakkar"
# Round 3 (w1-20261102-001634 st-avatar): flame 4's 850219 turns the Shade into the Avatar by UPDATE_ENTRY 8440 -> 8443 on the
# same guid (wire 1732 `start 12639 by 8443 at 8443 [0xf1300020f87a1668 ...]`, the Shade's guid since 1027). benilla's
# TargetByName names its candidates by the guid's entry (`target/by_name.rs:272` and `ui_unit/held.rs:242` call
# `names.peek(guid)`, which keys a creature off `guid::entry`, `names.rs:136-138`), not by the descriptor's, so a pick by
# "Avatar of Hakkar" finds nobody (trt.log 2557: "NO MATCH over 207 named candidates") while UnitName reads the descriptor
# (`held.rs:265` `peek_unit(guid, Some(store))`; the run's name cache holds 8443 "Avatar of Hakkar"). WORKAROUND for a benilla
# defect: the Avatar's picks go on by the spawn's name; the reads still need UnitName "Avatar of Hakkar"
AVATAR_SPAWN_NAME = "Shade of Hakkar"


def near_flame(x, y, d=2.2):
    """A point `d` yd from the flame towards the circle: inside the click's reach."""
    dx, dy = CIRCLE[0] - x, CIRCLE[1] - y
    n = math.sqrt(dx * dx + dy * dy)
    return round(x + dx / n * d, 1), round(y + dy / n * d, 1)


# Hakkari Blood is max_count 1 and spent by its own spell (12253, charges -1): a Blood left in the bag by an earlier card would make
# the Bloodkeeper's loot refuse its own, so the Setup drops it (the Deadmines cards' DROP idiom).
DROP_BLOOD = ("local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
              "if l and string.find(l, 'item:%d:') then PickupContainerItem(b, s) DeleteCursorItem() n = n + 1 end end end "
              "return 'blood dropped=' .. n" % BLOOD)
SUPPRESSOR = "Nightmare Suppressor"


def avatar_setup(text):
    return st_setup(".go object %d" % FOCUS, "into the instance at the Evil God Spell Focus 99877 in the summoning room", keep="",
                    extra=[lua(DROP_BLOOD, "no Hakkari Blood from an earlier card in the bag"), w(1),
                           say(".additem %d" % EGG, "FALLBACK, setup: the Egg of Hakkar comes from a quest"), w(2)], text=text)


def blood_in_bag():
    """One Hakkari Blood in the bag before a flame: the loot gave the first; a Bloodkeeper comes only every 60-110 s, so the next ones
    are GM items. FALLBACK, said only while the bag has none."""
    return [until(BAG_COUNT + "return trtcount(%d) > 0" % BLOOD, every=2, mx=2, sayc=".additem %d 1" % BLOOD,
                  c="FALLBACK: a Hakkari Blood for this flame (max_count 1, spent by the use; one Bloodkeeper per 60-110 s)")]


def suppressor_sweep():
    """What a player does in the event: the Nightmare Suppressors (one from 60 s out of combat, 844004) die before their third
    Suppression fails the summoning. Two phases a tick apart (the server's selection follows the client's a frame late): pick by
    name, then hit a living one. Done when the name finds none, or a corpse. FALLBACK, GM hits in the spell form."""
    code = ("local n = '%s' if trtS == 1 then trtS = 0 if UnitName('target') == n and not UnitIsDead('target') then "
            "SendChatMessage('.damage %d 1 %d', 'SAY') return false end return true end "
            "trtS = 1 ClearTarget() TargetByName(n, true) return false" % (SUPPRESSOR, dmg_for(8497), GM_HIT_SPELL))
    return [lua("trtS = 0 return 'suppressors'"),
            until(code, every=0.7, mx=10,
                  c="FALLBACK: a Nightmare Suppressor in reach of the name dies to a GM hit, so the event is not failed while the flames are walked"),
            clear_target(), w(0.5)]


def minion_sweep(ticks):
    """Round 2 (w1-20261101-234255 / i2-20261101-234325 st-avatar): the Hakkari Minions follow One and their hits interrupt the
    Blood's cast at the flame (wire `cast failed 12253 reason 0x23`, SPELL_FAILED_INTERRUPTED), so what stands within 28 yd of One
    dies to GM hits before a flame, as a party's tank holds them off the user. Round 4 (r46, w1-20261102-004321 /
    i2-20261102-004342): a fixed-length sweep ended 2-10 s before flame 4's click and new minions had come in the meantime: the
    brazier scripts summon them at the six circles all through the event (generic_scripts 850213 at +46..73 s after flame 1,
    850215 at +0..74 s after flame 2, 850217 at +7..76 s after flame 3; command 10, entry 8437, despawn 300000), so the sweep
    now runs until no living hostile stands within 28 yd (two phases: ClearTarget + TargetNearestEnemy, then the hit or done)."""
    code = ("if trtK == 1 then trtK = 0 if UnitExists('target') and UnitName('target') ~= 'Shade of Hakkar' and not UnitIsDead('target') "
            "and CheckInteractDistance('target', 4) then SendChatMessage('.damage 50000 1 %d', 'SAY') return false end return true end "
            "trtK = 1 ClearTarget() TargetNearestEnemy() return false" % GM_HIT_SPELL)
    return [lua("trtK = 0 ClearTarget() return 'neighbours'"),
            until(code, every=0.7, mx=ticks,
                  c="FALLBACK: the minions (and a Bloodkeeper or Suppressor) within 28 yd of One die to GM hits until none is left, so "
                    "no hit interrupts the Blood's cast at the flame (a party's part of the event)"),
            clear_target()]


# 12253 Dowse Eternal Flame: InterruptFlags 31, with 0x10 SPELL_INTERRUPT_FLAG_ABORT_ON_DMG: any direct damage while it is cast
# aborts it (Unit.cpp:1004; absorbed damage too, :795). `.god on` is no help: it only keeps HP >= 1 (SetInvincibilityHpThreshold,
# Commands.cpp:14380), the hit still lands (r46 i2: `hp- player 821/2699` 0.7 s before the abort). An immune hit lands nothing
# (Unit.cpp:1565-1599, VICTIMSTATE_IS_IMMUNE, damage 0): Divine Shield 642 (aura 39 school immunity, physical; 10 s) on One for
# the cast. The minions' hits are melee, physical
SHIELD = 642


def shield_on(mk):
    return [lua("TargetUnit('player') return 'self'", "the GM command's target is One himself"), w(0.5), mark(mk),
            say(".aura %d" % SHIELD, "FALLBACK: Divine Shield on One for the Blood's cast, so a minion that comes in after the sweep "
                                     "lands no hit (12253 aborts on any damage; a party's healer and tank keep the user clear)"),
            w(0.5), clear_target()]


def shield_off():
    return [lua("TargetUnit('player') return 'self'", "the GM command's target is One himself"), w(0.5),
            say(".unaura %d" % SHIELD, "the shield goes again after the flame"), w(0.5), clear_target()]


def egg_use(mk):
    return [mark(mk), lua(EGG_USE, "the player uses the Egg of Hakkar beside the focus (item 10465, spell 12346)")]


def avatar_card():
    setup = avatar_setup("a new instance at the summoning room's focus; the trash around dies to GM hits; the Egg is in the bag; the world proof is taken")

    # ---- Egg: the Shade of Hakkar, the circles, the doors, the minions
    a = egg_use("eg") + [wait_for("wire", "seen 8440", 15, after="eg"), w(1)] + look("Shade of Hakkar", friendly=True) + [w(1)] + zoom_out() +         [shot("summoning"), w(2)] + slot_read(8, "i8") + door_read(DOOR1, "gd") + [w(1)]
    c = [E("egg used", "lua", after="eg", within=2, mn=1, premise=True, quote="the Egg was found in the bag and used; otherwise cannot judge"),
         E("seen 8440", after="eg", within=15, mn=1, quote="AV1: the Egg at the focus summons the Shade of Hakkar (event 8502, condition 8502). The window is wider "
                                                          "than the SHEET's 6 s: the Egg's cast time is a first-run check"),
         idat(8, "i8", 1, "AV2: the event sets slot 8 = 1 (850200)"),
         E("go+ 148998", after="eg", within=15, mn=1, quote="AV2: the eight Evil God Summoning Circles come (850200)"),
         E("GO State: 1", "chat", after="gd", within=4, mn=1, quote="AV3: DOOR1 is shut at +1 s (850200; `.gobject info` 399321)"),
         E("seen 8437", after="eg", within=20, mn=4, quote="AV4: at +4 s a Hakkari Minion at each circle (850200): at least four seen"),
         E("seen 8438", after="eg", within=20, mn=1, quote="AV5: a Hakkari Bloodkeeper at 4-5 s (844005)"),
         EYES("summoning", "AV19: the summoning: the circles, the Shade and the minions (a screenshot)")]
    egg = Step("Egg", "the Egg is used at the focus: the Shade of Hakkar, slot 8 = 1, the circles, DOOR1 shut, the minions and the Bloodkeeper (AV1-AV5, AV19)", a, c)

    # ---- Bloodkeeper: its loot holds Hakkari Blood
    # round 1 (w1-20261101-231722): the GM hit killed him 19 yd off at -455.8 289.0 and the loot click was out of reach (trt.log
    # `click ... -> OutOfRange`): One walks in on the melee hold before the kill and stays in reach to the corpse
    a = [pick_alive("Hakkari Bloodkeeper"), lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), w(0.5),
         A({"melee": True}, "the player walks in to the Bloodkeeper and holds melee: the corpse is in the loot's reach"), w(5)] + \
        kill("Hakkari Bloodkeeper", 8438, "bk", dmg_for(8438)) + [MELEE_OFF, w(1), click("Hakkari Bloodkeeper"), w(3),
                                                                 lua(BAG_COUNT + "return 'blood got=' .. trtcount(%d)" % BLOOD), w(1),
                                                                 lua(AUTO_LOOT % ("0", "off"))]
    c = [E("hp- 8438 0/", after="bk", within=10, mn=1, premise=True, quote="the Bloodkeeper dies to the GM hit; otherwise cannot judge"),
         E("blood got=", "lua", after="bk", within=12, mn=1, premise=True, quote="the bag was counted after the loot; otherwise cannot judge"),
         F("blood got=0", "lua", after="bk", within=12,
           quote="AV6: the Bloodkeeper's loot holds Hakkari Blood 10460 (base loot; section 6): the bag has some after the loot")]
    blood = Step("Bloodkeeper", "a Hakkari Bloodkeeper is killed and looted: Hakkari Blood in the bag (AV6)", a, c)

    # ---- Flames: the four Eternal Flames in order. Round 2 (w1-20261101-234255 wire: `cast failed 12253 reason 0x23` then
    # `melee by 8437 on player` at flames 1, 2 and 4; slot 10 read 0, 0, 1, 1): the minions that follow One interrupt the Blood's
    # cast, so what stands within 28 yd dies before every flame (minion_sweep)
    SAY = [("I DRAW CLOSER TO THIS WORLD!", 5867), ("I TASTE THE BLOOD OF LIFE!", 5868), ("I AM NEAR!", 5869)]
    a, c = [], []
    for n, (g, fx, fy) in enumerate(FLAMES, 1):
        px, py = near_flame(fx, fy)
        if n > 1:
            a += suppressor_sweep()
        # round 4: the Blood first, then the sweep until clear, the shield, and the click at once
        a += [walk_to(px, py, "a player's walk to the Eternal Flame %d (reach 2.2 yd)" % n)] + blood_in_bag() + \
            minion_sweep(40 if n == 1 else 30) + shield_on("sh%d" % n) + [mark("f%d" % n),
              click_obj(g, "the player uses the Eternal Flame %d with Hakkari Blood in the bag (lock 520; the Blood's spell 12253 takes "
                           "a second to cast)" % n), w(3)] + slot_read(10, "i%d" % n) + shield_off()
        c += [E("aura+ player %d" % SHIELD, after="sh%d" % n, within=3, mn=1, premise=True,
                quote="the shield is on One before flame %d's click (Divine Shield 642); otherwise cannot judge" % n)]
        if n < 4:
            txt, snd = SAY[n - 1]
            c += [idat(10, "i%d" % n, n, "AV%d: flame %d: slot 10 = %d (850220 -> 8504-8507)" % (6 + n, n, n)),
                  E(txt, "chat", after="f%d" % n, within=6, mn=1, quote="AV%d: and \"Shade of Hakkar yells: %s\"" % (6 + n, txt)),
                  E("sound 2d %d" % snd, after="f%d" % n, within=6, mn=1, quote="AV%d: and the yell's sound %d" % (6 + n, snd))]
            a += [w(1)]
    a += slot_read(8, "i8b") + [w(1)] + read_pick("a10", AVATAR_NAME, also=AVATAR_SPAWN_NAME) + [FACE, w(1)]
    c += [idat(10, "i4", 4, "AV10: flame 4: slot 10 = 4 (850219)"),
          E("I AM HERE!", "chat", after="f4", within=6, mn=1, quote="AV10: flame 4: \"I AM HERE!\" (850219)"),
          E("HAKKAR LIVES!", "chat", after="f4", within=6, mn=1, quote="AV10: and \"HAKKAR LIVES!\""),
          E("DIE, MORTALS!", "chat", after="f4+2", within=6, mn=1, quote="AV10: and 3 s on \"DIE, MORTALS!\" (sound 5871)"),
          E("a10 [" + AVATAR_NAME + "]", "lua", after="a10", within=3, mn=1,
            quote="AV10: and 6 s on the Avatar can be picked (attackable)"),
          idat(8, "i8b", 3, "AV11: the success sets slot 8 = 3 (850201)"),
          E("go- 148998", after="f4", within=10, mn=1, quote="AV11: and the circles go (850201)")]
    flames = Step("Flames", "the four Eternal Flames in order: slot 10 = 1..4, the Shade's calls, the Avatar rises and can be picked, slot 8 = 3 (AV7-AV11)", a, c)

    # ---- Avatar: the fight and the doors
    a = pull(AVATAR_NAME, 8443, "av", "av", also=AVATAR_SPAWN_NAME) + [MELEE_ON, w(26), MELEE_OFF] + \
        kill(AVATAR_NAME, 8443, "ak", dmg_for(8443), also=AVATAR_SPAWN_NAME) + [w(2)] + door_read(DOOR1, "gd2") + [w(1)]
    c = [E(LINE_ATT % 8443, after="av", within=12, mn=1, premise=True, quote="the Avatar fights One (the pull); otherwise cannot judge"),
         E("6607 by 8443", any_=["12888 by 8443"], after="av", within=30, mn=1, quote="AV13: the Avatar's list 84430: 6607 / 12888"),
         E("GO State: 0", "chat", after="gd2", within=4, mn=1,
           quote="AV12: the doors are open after the Avatar's death (844002 on the Shade's death or evade, if 8440's EventAI outlives `UPDATE_ENTRY`; DOOR1)")]
    avatar = Step("Avatar", "the Avatar is pulled and held: his spells, then the kill; the doors open (AV12, AV13)", a, c)
    return finish(setup, [egg, blood, flames, avatar])


add("st-avatar", "Avatar", "Sunken Temple: the Egg of Hakkar, the Eternal Flames and the Avatar of Hakkar (AV1-AV13, AV19)", avatar_card(), 280, "both",
    header=["Measures AV1-AV13 and AV19 (SHEET 1.9). The Egg is used with a Lua UseContainerItem beside the spell focus 99877 (the player's "
            "item use); the four Eternal Flames are clicked in order with Hakkari Blood (lock 520 needs item 10460). Hakkari Blood is "
            "max_count 1 and spent by its use: the Setup drops any left in the bag (AV6 reads a fresh loot), and before each flame one "
            "is added only while the bag has none (FALLBACK: a Bloodkeeper comes every 60-110 s). What stands within 28 yd of One dies to GM "
            "hits before each flame, until none is left, and One has Divine Shield 642 for the click (FALLBACK: the minions' melee aborts the "
            "Blood's cast 12253, reason 0x23, and the brazier scripts keep summoning them); the walk past the four flames takes about 95 s from the Egg, past the first Suppressor at 60 s, so "
            "before flames 2-4 the Suppressors in reach of the name die to GM hits (FALLBACK, a player's part of the event). The doors "
            "are read with `.gobject info` from where One stands. the lab’s HP (32988) is used for the Avatar."],
    timeout=560)


# ---- st-avatar-fail
# Map event 8502 (850200) fails on condition 237 (CONDITION_NEARBY_PLAYER 50 yd, flags 1 reversed): no living non-GM player in 50 yd
# (NearestAlivePlayerCheck skips a GM, GridNotifiers.h:1332) runs 850204, so One waits GM off at FAIL_HOLD: 30 yd from the focus,
# between the two southern flames, outside the circles.
FAIL_HOLD = (-467.0, 246.0)
FOCUS_AT = (-467.1, 274.4)  # 2.2 yd south of the focus 99877 (-467.1 276.6): the Egg's reach


def avatar_fail_card():
    setup = avatar_setup("a new instance at the summoning room's focus; the Egg is in the bag; the world proof is taken")
    a = egg_use("eg") + [wait_for("wire", "seen 8440", 15, after="eg"), w(3)] + slot_read(8, "i8") + \
        [walk_to(FAIL_HOLD[0], FAIL_HOLD[1], "the player steps back from the circle and waits in sight of the Shade, a player (god on): "
                                             "the minions may hit him; within 50 yd a living non-GM player keeps the event alive (condition 237)"),
         w(1)]
    c = [E("egg used", "lua", after="eg", within=2, mn=1, premise=True, quote="the Egg was found in the bag and used; otherwise cannot judge"),
         E("seen 8440", after="eg", within=15, mn=1, premise=True, quote="the Shade of Hakkar comes (AV1; st-avatar's mechanic, a premise here); otherwise cannot judge"),
         idat(8, "i8", 1, "the event runs: slot 8 = 1 (AV2; a premise here); otherwise cannot judge", premise=True)]
    egg = Step("Egg", "the Egg is used: the event starts (a premise of the fail)", a, c)

    a = look("Shade of Hakkar", friendly=True) + [mark("sp"), wait_for("chat", "begins casting a counterspell", 180, after="sp"), mark("cs"), w(1)]
    c = [E("seen 8497", after="sp", within=110, mn=1, quote="AV14: at 60 s a Nightmare Suppressor comes (844004)"),
         E("begins casting a counterspell", "chat", after="sp", within=180, mn=1,
           quote="AV14: at its point \"<Suppressor> begins casting a counterspell...\" and Suppression 12623 at the Shade (849701)")]
    sup = Step("Suppressors", "One waits a player 30 yd south of the focus: the event runs on its own; a Nightmare Suppressor comes and "
                              "casts its counterspell (AV14)", a, c)

    a = look(SUPPRESSOR, friendly=True) + [mark("fs"), wait_for("chat", "NOOOO!!", 90, after="fs"), mark("ns"), w(2)] + slot_read(8, "i8f") + slot_read(10, "i10f") + door_read(DOOR1, "gdf") + player() + \
        read_pick("sh", "Shade of Hakkar") + [w(1)]
    c = [E("NOOOO!!", "chat", after="fs", within=92, mn=1,
           quote="AV15: the third Suppression hit: \"Shade of Hakkar yells: NOOOO!!\" and the event fails (844001)"),
         idat(8, "i8f", 2, "AV16: the fail sets slot 8 = 2 (850204)"),
         idat(10, "i10f", 0, "AV16: and slot 10 = 0 (850204)"),
         E("GO State: 0", "chat", after="gdf", within=4, mn=1, quote="AV16: the doors open on the fail (850204; DOOR1)"),
         E("sh [", "lua", after="sh", within=3, mn=1, premise=True, quote="the read sh ran (its window has a line); otherwise cannot judge"),
         F("sh [Shade of Hakkar]", "lua", after="sh", within=3, quote="AV16: the Shade of Hakkar is gone after the fail (850204)")]
    fail = Step("Fail", "the third Suppression hits: the Shade's cry, slot 8 = 2, slot 10 = 0, the doors open, the Shade gone (AV15, AV16)", a, c)

    a = [walk_to(FOCUS_AT[0], FOCUS_AT[1], "the player walks back to the spell focus (the Egg needs it beside him)"), w(1),
         say(".additem %d" % EGG, "FALLBACK: a second Egg (max_count 1: if the first was not spent the add is refused and the first is used)"),
         w(1)] + egg_use("eg2") + [w(9)]
    c = [E("egg used", "lua", after="eg2", within=2, mn=1, premise=True, quote="the second Egg was found in the bag and used; otherwise cannot judge"),
         F("seen 8440", after="eg2", within=9, quote="AV18: after a fail the Egg does nothing: slot 8 = 2 fails condition 8502, no second Shade")]
    again = Step("Egg again", "the Egg is used a second time: nothing comes (AV18)", a, c)
    return finish(setup, [egg, sup, fail, again])


add("st-avatar-fail", "Avatar", "Sunken Temple: the Nightmare Suppressors, the failed summoning and the dead Egg (AV14-AV16, AV18)", avatar_fail_card(), 320, "both",
    header=["Measures AV14-AV16 and AV18 (SHEET 1.9). After the Egg One walks 30 yd south of the focus and waits there a player "
            "(god on): the event runs on its own to the third Suppression (about 60 s plus the Suppressor's walk). One is never GM "
            "while it runs: map event 8502's failure condition 237 (a living non-GM player within 50 yd, reversed) fails it at once "
            "for a GM (round 1: the `.gm on` after the Egg set slot 8 = 2 in a second). The Egg is used with a Lua UseContainerItem "
            "beside the spell focus 99877; One walks back to it for the second Egg."],
    timeout=640)


# ================================================================ st-reload (L1-L5, L8)
RELOAD_UNLOAD_DELAY_MS = 20000  # the most `Instance.UnloadDelay` may be on the world for this card
RELOAD_WAIT = 30  # s outside the instance: RELOAD_UNLOAD_DELAY_MS plus 10 s for the map tick and the unload itself
EXIT_AT = (-300.0, 99.0)  # areatrigger 448's centre, map 109 (the exit)
ENTRY_AT = (-10162.7, -3998.65)  # areatrigger 446's centre, map 0 (the entrance)
RELOAD_CONF = ("NEEDS `Instance.UnloadDelay <= %d` in the world's mangosd.conf (release default 1800000; i2 and i3 have 20000, "
               "i1, w1 and w2 have 1800000 by the lab’s read, SHEET 6.1): a lab conf value set by the lab, never in a release conf. One "
               "leaves the bound instance, waits %d s outside and enters again; the empty map has unloaded and the entry builds a "
               "new map from the save. If the map did not unload, the load marker (a summoned Rabbit, never saved) is still there and "
               "the control step makes the card \"cannot judge: Instance.UnloadDelay too long on this world\", never red."
               % (RELOAD_UNLOAD_DELAY_MS, RELOAD_WAIT))
MARKER_LUA = ("TargetByName('Rabbit', true) local r = UnitName('target') ClearTarget() if r == 'Rabbit' then return 'marker=present' end "
              "return 'marker=none'")


def out_in(tag):
    """Two steps: out through the areatrigger 448 (still bound) and the wait; in through 446. A Rabbit (entry 721, never saved)
    marks the map. Marks out<tag>, mk<tag>, m2<tag>, re0<tag>, re<tag>, m3<tag>."""
    a = [say(ENTRANCE, "FALLBACK, setup: beside the exit inside the same instance; the way out is a player's"), w(4)] + player() + [
        mark("mk" + tag), say(".npc summon 721", "FALLBACK, setup: a Rabbit (entry 721) as the load marker: a summon is not saved"), w(3),
        lua(MARKER_LUA), w(1),
        walk_to(*EXIT_AT, c="a player's walk into areatrigger 448 (the exit): out to map 0, still bound"),
        until("return not IsInInstance()", every=1, mx=20, mk="out" + tag),
        until("return not IsInInstance()", every=8, mx=3, sayc=OUTSIDE,
              c="FALLBACK, setup: a GM port out, said only if the walk did not take One through the exit"),
        mark("m2" + tag), lua("if IsInInstance() then return 'm2%s inside' end return 'm2%s outside'" % (tag, tag), "where One is after the exit"), w(1),
        w(RELOAD_WAIT, "outside, the instance empty: Instance.UnloadDelay (<= %d ms on this world) runs out and the map unloads" % RELOAD_UNLOAD_DELAY_MS)]
    c = [E("marker=present", "lua", after="mk" + tag, within=8, mn=1, premise=True, quote="the Rabbit stands before the unload; otherwise cannot judge"),
         E("m2%s outside" % tag, "lua", after="m2" + tag, within=4, mn=1,
           quote="X1: areatrigger 448 takes One out to map 0 (`areatrigger_teleport` 448); the instance stays bound")]
    out = Step("Out " + tag, "One walks out through the exit, still bound, and waits outside while the empty map unloads (L8)", a, c)
    a = [mark("re0" + tag), walk_to(*ENTRY_AT, c="a player's walk into areatrigger 446 (the entrance): back into the bound instance"),
         until("return IsInInstance()", every=1, mx=20, mk="re" + tag),
         until("return IsInInstance()", every=8, mx=3, sayc=ENTRANCE,
               c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
         lua("if IsInInstance() then return 'st-reload: inside' end return 'st-reload: outside'", "where One is: the control step reads it"),
         w(10), mark("m3" + tag), lua("if IsInInstance() then return 'm3%s inside' end return 'm3%s outside'" % (tag, tag), "where One is after the entrance"), w(1)]
    c = [E("m3%s inside" % tag, "lua", after="m3" + tag, within=4, mn=1,
           quote="X1: areatrigger 446 takes One back in, to map 109 (`areatrigger_teleport` 446)")]
    inn = Step("In " + tag, "One walks back in through the entrance: a new map loads the save (L8)", a, c)
    return [out, inn]


def reload_card():
    setup = st_setup(".go object %d" % statue("N")[1][1], "into the instance at the statue N: " + FLOOR_WHY, keep="Atal'alarion",
                     text="a new instance at the statue floor; the units that would reach One die to GM hits; the world proof is taken")

    # ---- cycle 1: ONE protector dies, a load, the barrier stays shut (L4, pending fix ST2)
    a = hop(".go creature 39843", "Zolo: the first protector dies to a GM hit (the fight is st-protectors')") + gm_kill("Zolo", 5712) + [say(".combatstop One"), w(1)]
    one = Step("One protector", "Zolo, the first protector, dies to a GM hit: a premise of the first load", a, [])
    cyc1 = out_in("1")
    a = slot_read(5, "a5") + barrier_read("ab") + [w(1)]
    c = [E("Instance data 5 = ", "chat", after="a5", within=3, mn=1, premise=True, quote="the slot read after the first load has its reply in the window; otherwise cannot judge"),
         F("Instance data 5 = 3", "chat", after="a5", within=3,
           quote="L4: one protector killed, then a load: slot 5 is not 3 (DONE is stored at the sixth death only). " + ST2),
         E("GO State: 1", "chat", after="ab", within=4, mn=1,
           quote="L4: and the barrier spawns SHUT (`inst:161-203` opens it only if slot 5 is DONE; rows 230211 fails). " + ST2),
         F("The shield be down", "chat", after="a5", within=6, quote="L4: and no yell of Jammal'an's after the load (the barrier opens at the sixth death)")]
    shut = Step("Shut", "after the load with ONE protector dead: slot 5 is not 3, the barrier is shut (L4)", a, c)

    a = []
    for (nm, entry, g) in PROTECTORS[1:]:
        a += hop(".go creature %d" % g, "%s: dies to a GM hit (st-protectors plays the fight)" % nm) + \
            gm_kill(nm, entry, "z6" if entry == 5717 else None) + [say(".combatstop One"), w(1)]
    a += [w(2)] + slot_read(5, "z5") + barrier_read("zb") + [w(1)]
    c = [E("The shield be down! Rise up Atal'ai! Rise up!", "chat", after="z6", within=12, mn=1,
           quote="L4: the other five die: Jammal'an's intro yell comes at the sixth death, after the load too (`inst:376-383`; rows 1090037)"),
         idat(5, "z5", 3, "L4: and slot 5 = 3 at the sixth death. " + ST2),
         E("GO State: 0", "chat", after="zb", within=4, mn=1, quote="L4: and the barrier opens at the last kill (`inst:376-379`; rows 1090037 p0). " + ST2)]
    rest = Step("Rest", "the other five protectors die: the yell, slot 5 = 3 and the barrier open at the last kill (L4)", a, c)

    # ---- the statues, Jammal'an
    a, _c = statues_in_order(False)
    a += statue_hop("NE") + right_click("NE", "r6", wait=0) + [wait_for("chat", "Atal'alarion yells:", 14, after="r6"), w(4)] + slot_read(4, "i4")
    c = [E("Atal'alarion yells:", "chat", after="r6", within=14, mn=1, premise=True,
           quote="the sixth statue is right: his banishment yell (AT7; st-statues' mechanic, a premise here); otherwise cannot judge"),
         idat(4, "i4", 3, "slot 4 = 3 after the six statues (a premise here); otherwise cannot judge", premise=True)]
    statues = Step("Statues", "the six statues in order (the clicks are st-statues'): slot 4 = 3, a premise of the load", a, c)

    a = jammalan_dies("st-jammalan plays the fight") + slot_read(6, "i6") + [w(1)]
    c = [idat(6, "i6", 3, "slot 6 = 3 after Jammal'an (JM8; a premise here); otherwise cannot judge", premise=True)]
    jam = Step("Jammal'an", "Jammal'an dies to a GM hit: slot 6 = 3, a premise of the load", a, c)

    cyc2 = out_in("2")

    # ---- the reads after the second load
    a = slot_read(4, "l4") + slot_read(5, "l5") + slot_read(6, "l6") + barrier_read("lb") + \
        [mark("la")] + hop(".go creature 34521", "Atal'alarion's floor: the pit floor where he stands", 6) + player() + read_pick("l2", "Atal'alarion") + [w(1)] + \
        [mark("ld")] + hop(".go creature 1177976", "Dreamscythe's place", 6) + hop(".go creature 39842", "the Shade of Eranikus", 6) + player() + \
        read_pick("l5e", ERANIKUS) + [w(1)]
    c = [idat(4, "l4", 3, "L1: the statues' DONE survives a load: slot 4 = 3 (the save at the nested DONE; rows flags 17)"),
         idat(5, "l5", 3, "L3: the protectors' DONE survives: slot 5 = 3 (rows flags 17)"),
         E("GO State: 0", "chat", after="lb", within=4, mn=1,
           quote="L3: and the barrier spawns open (`inst:161-203`; rows `gameobject_spawn_state` 399323 under 230211)"),
         idat(6, "l6", 3, "L5: Jammal'an's DONE survives: slot 6 = 3 (rows flags 17)"),
         E("seen 8580", after="re02", within=20, mn=1,
           quote="L2: Atal'alarion is visible after a load (`inst:232`, D7 fixed; rows 1090034 under 230064 reversed): the client is sent him on the "
                 "re-entry walk, One a player (round 1: the later GM hop finds him already in view, no new `seen`)"),
         E("l2 [Atal'alarion]", "lua", after="l2", within=3, mn=1, quote="L2: and a player can pick him"),
         E("seen 5721", after="re02", within=20, mn=1,
           quote="L5: Dreamscythe is shown after a load (`inst:240-271`; the rows hooks under 229237 do not run): sent on the re-entry walk, "
                 "as Atal'alarion"),
         E("l5e [" + ERANIKUS + "]", "lua", after="l5e", within=3, mn=1, quote="L5: and the Shade of Eranikus can be picked (selectable)")]
    reads = Step("Reads", "after the second load: slots 4, 5 and 6 are 3, the barrier is open, Atal'alarion is seen and pickable, Dreamscythe is shown, the Shade of Eranikus is pickable (L1-L3, L5)", a, c)

    ctl = Step("The load (control)", "the map One entered after the wait is a new one, built from the save (the Rabbit marker is gone); "
                                     "otherwise Instance.UnloadDelay is too long on this world and the card cannot judge", [
        mark("sc"), say(".gm on"), w(1), say(ENTRANCE, "FALLBACK: back to the marker's spot"), w(6), lua(MARKER_LUA), w(1)], [
        state(E("st-reload: inside", "lua", after="re02", within=300, mn=1,
                quote="One is back inside the bound instance after the walk into the entrance (or its marked GM port); "
                      "otherwise nothing after the load was read and the card cannot judge")),
        state(E("marker=none", "lua", after="sc", within=10, mn=1,
                quote="the Rabbit is gone: the map One entered is a new one, built from the save. Still there: the map did not "
                      "unload in the %d s outside, Instance.UnloadDelay too long on this world (the card needs <= %d ms); the card "
                      "cannot judge" % (RELOAD_WAIT, RELOAD_UNLOAD_DELAY_MS)))], control=True)
    return finish(setup, [one] + cyc1 + [shut, rest, statues, jam] + cyc2 + [reads]) + [ctl]


add("st-reload", "_dungeon", "Sunken Temple: the state after a load, the slots, the barrier and the hidden units (L1-L5, L8)", reload_card(), 560, "both",
    header=[RELOAD_CONF, "Runs on i2 and i3 only (Instance.UnloadDelay 20000). Two loads: the first after ONE protector (L4: slot 5 is not 3 "
                         "and the barrier is shut; the other five then die and the barrier opens at the last kill), the second after the "
                         "statues, all six protectors and Jammal'an (L1-L3, L5). L4 and the shut barrier are " + ST2 + ". L6 and L7 are not "
                         "read (SHEET: no slot in progress, no flame lit); L9 is st-malfurion's."],
    timeout=1100)


# ================================================================ st-morphaz (MO1, MO2), st-ogom (OG1, SH1): base rows, either world
def morphaz_card():
    setup = st_setup(".go creature 33657", "into the instance at Morphaz, Hazzas stands 5 yd from him", keep="Morphaz|Hazzas",
                     text="a new instance at Morphaz and Hazzas; the units that would reach One die to GM hits; the world proof is taken")
    a = hop(".go creature 33657", "Morphaz: the pull is at his spawn (the tidy let go of One)") + engage("Morphaz", 5719, "p") + [w(1), pick_alive("Morphaz"), MELEE_ON, w(20), MELEE_OFF] + \
        kill("Morphaz", 5719, "kp", dmg_for(5719)) + [say(".combatstop One"), w(2)]
    c = [E(LINE_ATT % 5719, after="p", within=14, mn=1, premise=True, quote="Morphaz fights One (the pull); otherwise cannot judge"),
         E("12884 by 5719", any_=["12882 by 5719"], after="p", within=26, mn=1, quote="MO1: Morphaz's list: 12884 / 12882 (no AI)")]
    m = Step("Morphaz", "Morphaz is pulled and held: his spells, then the kill (MO1)", a, c)
    a = hop(".go creature 33658", "Hazzas: the pull is at his spawn (the combat with Morphaz is let go)") + engage("Hazzas", 5722, "p2") + [w(1), pick_alive("Hazzas"), MELEE_ON, w(20), MELEE_OFF] + \
        kill("Hazzas", 5722, "kq", dmg_for(5722)) + [say(".combatstop One"), w(2)]
    c = [E(LINE_ATT % 5722, after="p2", within=14, mn=1, premise=True, quote="Hazzas fights One (the pull); otherwise cannot judge"),
         E("12884 by 5722", any_=["12882 by 5722"], after="p2", within=26, mn=1, quote="MO2: Hazzas's list: 12884 / 12882 (no AI)")]
    h = Step("Hazzas", "Hazzas is pulled and held: his spells, then the kill (MO2)", a, c)
    return finish(setup, [m, h])


add("st-morphaz", "Morphaz", "Sunken Temple: Morphaz and Hazzas (MO1, MO2)", morphaz_card(), 160, "any",
    header=["Measures MO1 and MO2 (SHEET 1.10). Neither unit has an AI: their spell lists are base rows on both worlds. They stand 5 yd apart, "
            "so the tidy keeps both; the pull of each is a hop (the earlier combat is let go) and `.gm off`. the lab’s HP (31801, 33223) is used."],
    timeout=360)


def ogom_card():
    # ---- Setup (SHEET 5.1): the six protectors die (st-protectors plays their fight) and the barrier is read open; then Jammal'an dies
    # (st-jammalan's fight): Ogom stands 5 yd from him behind the barrier, so a pull of Ogom would pull him too
    setup = st_setup(".go creature 39843", "into the instance at Zolo: the six protectors die to GM hits and the barrier opens, the way to Ogom",
                     clean=False, keep="",
                     extra=kill_protectors("st-protectors plays the fight") + barrier_read("gb0") +
                     jammalan_dies("Ogom stands 5 yd from him; st-jammalan plays the fight") + player() + tidy("Ogom the Wretched", 12),
                     checks=[E("GO State: 0", "chat", after="gb0", within=4, mn=1, premise=True,
                               quote="the barrier is open after the six protectors (PR7; st-protectors' mechanic, a premise here): the way to Ogom is a "
                                     "player's; otherwise cannot judge")],
                     text="a new instance; the six protectors die to GM hits and the barrier is read open; Jammal'an and what reaches One "
                          "at him die to GM hits; the world proof is taken")
    a = hop(".go creature 39827", "Ogom: the pull is at his spawn (the tidy let go of One)") + engage("Ogom the Wretched", 5711, "p") +         [w(1), pick_alive("Ogom the Wretched"), FACE, MELEE_ON, w(20), MELEE_OFF] + kill("Ogom the Wretched", 5711, "ko", dmg_for(5711)) +         [say(".combatstop One"), w(2)]
    c = [E(LINE_ATT % 5711, after="p", within=14, mn=1, premise=True, quote="Ogom fights One (the pull); otherwise cannot judge"),
         espell(5711, [12493, 11639, 12471], "p", 26, "OG1: Ogom's list: 12493 / 11639 / 12471 (no AI)")]
    o = Step("Ogom", "Ogom the Wretched is pulled and held: his spells, then the kill (OG1)", a, c)
    spawn_why = "the Spawn of Hakkar on the statue floor (-531.0 24.0 -148.8, the gallery's level, not the pit's)"
    a = hop(".go creature 33621", spawn_why + ": a hop, as between the statues (" + FLOOR_WHY + ")") + player() + tidy("Spawn of Hakkar", 10) +         hop(".go creature 33621", "the Spawn of Hakkar again: the tidy let go of One, the pull is at his spawn") + engage("Spawn of Hakkar", 5708, "p2") +         [w(1), pick_alive("Spawn of Hakkar"), FACE, MELEE_ON, w(20), MELEE_OFF] + kill("Spawn of Hakkar", 5708, "ks", dmg_for(5708)) +         [say(".combatstop One"), w(2)]
    c = [E(LINE_ATT % 5708, after="p2", within=14, mn=1, premise=True, quote="the Spawn of Hakkar fights One (the pull); otherwise cannot judge"),
         E("12280 by 5708", after="p2", within=26, mn=1, quote="SH1: the Spawn of Hakkar's 12280 (a list spell, read as `X by Y`)")]
    s = Step("Spawn of Hakkar", "the Spawn of Hakkar is pulled and held: his spell, then the kill (SH1)", a, c)
    return finish(setup, [o, s])


add("st-ogom", "Ogom", "Sunken Temple: Ogom the Wretched and the Spawn of Hakkar (OG1, SH1)", ogom_card(), 260, "any",
    header=["Measures OG1 and SH1 (SHEET 1.10). Neither unit has an AI: their spell lists are base rows on both worlds. Ogom stands 5 yd from "
            "Jammal'an behind the barrier: as SHEET 5.1 says, the six protectors die to GM hits first (FALLBACK, st-protectors plays their "
            "fight) and the open barrier is a premise, so the way to Ogom is one a player has; Jammal'an then dies to a GM hit (FALLBACK, "
            "st-jammalan's fight), else Ogom's pull would pull him too. The Spawn of Hakkar stands on the statue floor (z -148.8). the lab’s HP "
            "(16984, 8181) is used."],
    timeout=600)


# ================================================================ the 14 cards this one replaces, and main
RETIRED = [("Atalalarion", "a34e1"), ("Atalalarion", "a34ed1"), ("Jammalan", "a34e2"), ("Jammalan", "a34ed2"), ("Jammalan", "a34e3"),
           ("Jammalan", "a34ed3"), ("Eranikus", "a34e4"), ("Eranikus", "a34ed4"), ("_events", "a34e5"), ("_events", "a34ed5"),
           ("Malfurion", "a34"), ("Malfurion", "a34d"), ("Malfurion", "ar19"), ("_dungeon", "b221st")]


def retire():
    """The old cards' folders go (the git rm is the owner’s commit; here the folders are removed if still present)."""
    for (g, cid) in RETIRED:
        d = os.path.join(HERE, g, cid)
        if os.path.isdir(d):
            DIRTY.append(d)
            if not CHECK_ONLY:
                shutil.rmtree(d)
        gd = os.path.join(HERE, g)
        if not CHECK_ONLY and os.path.isdir(gd) and not os.listdir(gd):
            os.rmdir(gd)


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
        print("st_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("st_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
