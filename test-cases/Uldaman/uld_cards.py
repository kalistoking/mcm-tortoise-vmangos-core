#!/usr/bin/env python3
"""Uldaman cards: the generator (the Shadowfang Keep, Razorfen Downs, Razorfen Kraul and Blackfathom Deeps way, test-cases/README.md).

    python -I uld_cards.py            # writes every card folder + the MAP.tsv rows, idempotent
    python -I uld_cards.py --check    # writes nothing, exits 1 if a file would change

Python stdlib only, self-contained. Edit this script, never a generated card.toml.

Spec: SHEET.md next to this file (its section 1 rows IR.., SK.., AR.., JB.., AN.., LK.., RV.., AK.., GF.., GR.., OS.., LD.. and L..
are cited in the quotes; section 5.1 is the per-card plan, section 6.1 the lab’s answers, section 7.1 what the builder chose where the
spec was open).

World convention: ONE card per mechanic, run twice by the lab, the same file: on a C++ world (mod-uldaman loaded; i1,
i2, w2 by the SHEET's split) and on a rows world (the module not loaded, the as_rows SQL applied; i3, w1) -- world "both" -- or, for a
boss no C++ script is bound to, "any". The world picks the mode; the card neither cleans nor switches it, and does not depend on the
split. The C++ is the reference: both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (SHEET.md,
D-list). Where the module owns the unit (Ironaya, Archaedas and his minions, the basilisk, Annora) the card carries a world proof: a
premise on `.npc aiinfo` that accepts the C++ class or CreatureEventAI. The creature_template rows are the same on every world
(SHEET 6.1 point 1: the as_rows carry `ai_name` EventAI everywhere), so only the aiinfo reply tells the worlds apart.

A card plays like a player: the GM commands are setup and reads only, each marked FALLBACK. The player is One, a lone level 60
warrior with no mana: he walks into reach before a click; the altars are 3-player rituals, started by One's GM cast (FALLBACK).
Every GM hit that should look like a spell is `.damage N 1 585`, so One does not swing.
"""
import math
import os
import re
import shutil
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Uldaman"
GENERATED_BY = "core:test-cases/Uldaman/uld_cards.py"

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
    def __init__(self, cid, group, title, steps, est, world, header=None, rows_note=None, timeout=None, quests=False, lead="One"):
        self.lead = lead  # the card's player: One (Alliance) or Orko (Horde, plays alone)
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "any"
        self.header = header or []
        self.rows_note = rows_note
        self.timeout = timeout or timeout_of(est)
        self.quests = quests  # the Lore Keeper card: 2278 absent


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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-uldaman loaded; i1, i2, w2 by the SHEET's split) and on a rows "
            "world (the module not loaded, the as_rows SQL applied; i3, w1). The world picks the mode; the card neither cleans nor "
            "switches it and does not depend on the split. Where the module owns the unit the card carries a world proof (`.npc "
            "aiinfo`, a premise that accepts either line).",
    "any": "Either world: the same base rows run on both (no C++ script is bound to this creature) and the card reads no state the "
           "module changes. The lab runs it on a C++ world and on a rows world all the same.",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Uldaman/uld_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Uldaman/SHEET.md (rows of section 1 are cited in the quotes).")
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
                                     "Setup, the rest of Uldaman is not touched (the party is god)"))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "uld"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Uldaman"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-uldaman/",')
    L.append("]")
    L.append('dungeon = "Uldaman"')
    L.append("depends = [")
    for d in ["core:modules/mod-uldaman/", "rows:Uldaman", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % c.lead)
    L.append("group = false")
    L.append("")
    needs = {"map": 70, "instanced": True, "module": "mod-uldaman", "exclusive_world": False, "knobs": [],
             "reload": False, "needs_two_bot": False}
    L.append("[needs]")
    for k, v in needs.items():
        L.append("%s = %s" % (k, tv(v)))
    L.append("")
    if c.quests:
        L.append("[setup]")
        L.append("quests_absent = [2278]   # The Platinum Discs: absent for the greeting without it (One only)")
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
    text = "\n".join(L).rstrip("\n") + "\n"
    if c.lead != "One":  # the player's name in the card's own words and GM commands
        text = re.sub(r"\bOne\b", c.lead, text)
    return text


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
OUTSIDE = ".go xyz -6066.2 -2954.6 209.8 0"  # map 0, areatrigger 288's target, 12.5 yd from areatrigger 286 (SHEET 1.3)
UNBIND = ".instance unbind 70"
ENTRANCE = ".go xyz -228.9 46.1 -46.0 70"  # areatrigger 286's landing, just inside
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
    """Out of Uldaman, unbound from outside, then (if hop_cmd) a new instance by the hop. Marks out<tag>, in<tag>.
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
    return [gm_pick(name), w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Uldaman has no knob boss)"),
            say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def lab_near():
    """The lab proof on the nearest hostile unit (the trash at the Gong has no fixed name)."""
    return [lua("ClearTarget() TargetNearestEnemy() return 'near='..tostring(UnitName('target'))", "a GM pick: the nearest trash"),
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Uldaman has no knob boss)"),
            say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def world_proof(cls, mk, why):
    """A premise on the reply of a `.npc aiinfo` read at `mk`: the C++ class or CreatureEventAI (the RFK 9.1 rule)."""
    return E(cls, "chat", any_=["CreatureEventAI"], after=mk, within=3, mn=1, premise=True,
             quote="%s; neither, and the world cannot be judged" % why)


def kill_around(keep, ticks=24, radius_note="28 yd"):
    """GM-kill every living hostile unit within reach of One except `keep` (the boss, or a tuple of the names the card reads):
    TargetNearestEnemy skips corpses. Two phases a tick pair apart because the server's selection follows the client's a frame
    late: pick, then read and hit."""
    if isinstance(keep, str):
        spare, first = "UnitName('target') ~= '%s'" % esc(keep), "trtK = 0 ClearTarget() return 'neighbours'"
    else:
        spare = "not trtKeep[UnitName('target') or '']"
        first = "trtK = 0 trtKeep = { %s } ClearTarget() return 'neighbours'" % ", ".join("['%s'] = 1" % esc(n) for n in keep)
    code = ("if trtK == 1 then trtK = 0 if UnitExists('target') and %s and not UnitIsDead('target') "
            "and CheckInteractDistance('target', 4) then SendChatMessage('.damage 50000 1 %d', 'SAY') end return false end "
            "trtK = 1 TargetNearestEnemy() return false" % (spare, GM_HIT_SPELL))
    return [lua(first),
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
    return Step("Setup", text or "a new Uldaman instance at the card's spot; the units that would reach One die to GM hits",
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


def add(cid, group, title, steps, est, world, header=None, rows_note=None, timeout=None, quests=False, lead="One"):
    CARDS.append(Card(cid, group, title, steps, est, world, header, rows_note, timeout, quests, lead))


# the cards' fixed places (SHEET 1.1, 1.2)
KEYSTONE = 14393  # Keystone 124371 (-234.7 239.6 -50.9)
# The Keystone's own z (-50.9) is under the WMO floor 3 yd from it: a hop at (-232, 242, -50.9) fell through and the
# anti-undermap check sent One to the Badlands graveyard 9-10 s later (uld-ironaya i1-20261101-181603, uld-reload
# i2-20261101-181603). The hop lands on lurker 29653's spawn (-242.07 241.26 -47.99, on the floor, 7.6 yd from the Keystone)
# and the player walks the last yards.
KEYSTONE_AT = ".go xyz -242.07 241.26 -47.5 70"  # lurker 29653's spawn, 7.6 yd from the Keystone
KEYSTONE_NEAR = (-236.8, 240.4)  # 2.3 yd from the Keystone: the player walks into reach before a click
SEAL_FRONT = (-234.6, 290.0)  # 4.8 yd in front of Ironaya's Seal 124372 (-234.6 294.8): no door is crossed
KEEPERS_ALTAR = 40696  # Altar of the Keepers 130511 (104.8 272.5 -26.5)
KEEPERS_AT = ".go xyz 104.8 268.5 -26.5 70"  # 4 yd from the altar
KEEPERS_NEAR = (104.8, 270.0)  # 2.5 yd: the player walks into reach before the click
ARCH_ALTAR = 40698  # Altar of Archaedas 133234 (96.5 269.1 -52.1)
ARCH_DOOR = 14441  # Archaedas's Temple Door 141869
ARCH_OUTSIDE = ".go xyz 66.0 254.0 -52.1 70"  # outside his door, 42 yd from his spawn
ARCH_INSIDE = ".go xyz 92.5 267.5 -52.1 70"  # inside the room (a FALLBACK past the door)
ARCH_ALTAR_AT = (93.5, 268.0)  # 3.2 yd from the altar
ARCH_ALTAR_HOP = ".go xyz 93.5 268.0 -52.1 70"
ARCH_OUT = ".go xyz 50.0 247.2 -26.5 70"  # 60 yd 2D from his spawn, beyond the 38 yd room (AR18)
LORE = 1246087
ANNORA = 52882
STAFF = 7733  # Staff of Prehistoria


def world_line(name, cls, mk="ai"):
    return world_proof(cls, mk, "%s runs the module's class (a C++ world) or EventAI (a rows world): the line names the mode this run played" % name)


def clean_around(keep, ticks=24):
    """What stands within 28 yd of One (a hop's landing) dies to GM hits except the unit (or the units) the card reads."""
    return kill_around(keep, ticks) + [say(".combatstop One", "FALLBACK, setup: what the hops pulled and did not kill lets go of One"), w(2),
                                clear_target(), w(0.5)]


# ================================================================ uld-ironaya (IR1-IR8, IR10-IR12, IR14)
def ironaya_steps():
    after = clean_around("Ironaya") + [
        say(".go creature 54080", "FALLBACK, setup: Ironaya stands behind the Seal, out of a player's pick from the Keystone"), w(5)] + \
        clean_around("Ironaya") + lab_proof("Ironaya") + aura_info("Ironaya", "a1", "n1") + [
        say(KEYSTONE_AT, "FALLBACK, setup: back at the Keystone"), w(5),
        walk_to(*KEYSTONE_NEAR, c="the player walks into reach of the Keystone (2.3 yd)"), w(1),
        mark("i0"), say(".debug instancedata 0"), w(2)]
    checks = [world_line("Ironaya", "boss_ironayaAI"),
              E(AURA, "chat", after="a1", within=3, mn=1,
                quote="IR2: Ironaya is stone at spawn (`SetFrozenState`, `inst:118-123`; rows 722805 gated 349002, `rows:130-164`): aura 10255"),
              E("Faction: 35", "chat", after="n1", within=3, mn=1,
                quote="IR2: and faction 35 (the freeze; template faction 415)"),
              idat(0, "i0", 0, "slot 0 = 0 before the use; otherwise cannot judge", premise=True)]
    setup = setup_step(KEYSTONE_AT, "into the instance 7.6 yd from the Keystone; the walk through Uldaman is not what this card tests",
                       None, after, checks,
                       text="a new Uldaman instance at the Keystone; what stands near the Keystone and the Seal dies to GM hits; Ironaya "
                            "is read in stone")
    # --- no staff
    a = GM_OFF + [mark("c0"), click_obj(KEYSTONE, "a click on the Keystone without the Staff of Prehistoria"), w(6), mark("i1"),
                  say(".debug instancedata 0", GPS), w(2)]
    c = [idat(0, "i1", 0, "IR1: without the staff a click does nothing: slot 0 stays 0 (lock 359 needs the Staff of Prehistoria 7733, "
                          "`uld:39-56`; rows 14393 p3, `rows:469-472`)"),
         F("go~ 124371", after="c0", within=6,
           quote="IR1: and the Keystone does not change state (no `go~ 124371` after the click)")]
    nostaff = Step("No staff", "a click on the Keystone without the staff: nothing happens (IR1)", a, c)
    # --- the Keystone, the wake
    a = [say(".additem %d" % STAFF, "FALLBACK, setup: the Staff of Prehistoria is a quest reward"), w(2),
         mark("ks"), click_obj(KEYSTONE, "the player clicks the Keystone with the staff: the 5 s cast starts"), w(7),
         mark("i2"), say(".debug instancedata 0"), w(1.5),
         mark("gi"), say(".gobject info %d" % KEYSTONE, "a GM read of the Keystone by its guid (with no guid the command reads the "
                                                       "selection and finds none): its flags line"), w(2),
         # No second click (round 1, all five worlds: "nothing to do: no service on gameobject 14393", trt.log
         # `click on 0xf11001e5d3003839 -> NoAction`): the used Keystone carries IN_USE | INTERACT_COND, which the 1.12
         # client's highlight gate refuses (benilla `cursor_mode.rs:298-302`, `0x5f2f80`), so a player gets the plain
         # pointer and can send nothing; trt stops a click with no service. IR4 is the flags line below.
         walk_to(*SEAL_FRONT, c="the player walks in front of the Seal, through no door"),
         wait_for("wire", "go~ 124372 state 1 -> 0", 40, after="ks"), w(2),
         pick("Ironaya"), A({"face": "target"}), shot("ironaya"), w(0.5),
         mark("a2"), say(".list auras", "reads at the picked Ironaya (GM off: a player's pick, used by dot-commands only)"), w(2),
         mark("n2"), say(".npc info"), w(2)]
    c = [E("go~ 124371 state 1 -> 0", after="ks", within=8, mn=1,
           quote="IR3: the staff click uses the Keystone (`GOHello`, `uld:39-56`; rows 14393 p0, p3): its state goes 1 -> 0 within the cast"),
         idat(0, "i2", 3, "IR3: and saves slot 0 = 3 (`SetData` in `GOHello`; rows 14393 p3)", within=3),
         E("Interact Condition", "chat", after="gi", within=3, mn=1,
           quote="IR4: the used Keystone carries `GO_FLAG_INTERACT_COND` (flags 4, `uld:50`; rows 14393 p0 flags 4, `rows:469`): "
                 "`.gobject info` names it \"Interact Condition\" (`SharedDefines.h:311`); the template has flags 32 only. That flag "
                 "with no per-player activate bit is what the 1.12 client refuses a use cursor (benilla `cursor_mode.rs:298-302`): a "
                 "player cannot use the Keystone again (round 1: a second click got no service on all five worlds)"),
         E("go~ 124372 state 1 -> 0", after="ks+30", within=6, mn=1,
           quote="IR6: Ironaya's Seal opens with her wake, about 27 s after the use (`DoOpenDoor`, `inst:541-552`; rows 7000110 OPEN "
                 "14394, `rows:460-463`)"),
         E(LINE_ATT % 7228, after="ks+30", within=8, mn=1,
           quote="IR7: she attacks the one who used the Keystone (`AttackStart(GetData64(0))`, `iron`; rows 14393 p2 ATTACK_START at +28)"),
         E("None may steal the secrets of the Makers!", "chat", after="ks+30", within=10, mn=1, mx=1,
           quote="IR8: her aggro yell, once (`SAY_AGGRO` 3261, `iron`; rows 722801)"),
         EYES("ironaya", "IR14: the wake looks like a statue coming to life, the Seal open behind her"),
         F(AURA, "chat", after="a2", within=3,
           quote="IR5: awake: Stoned 10255 is gone (`SetUnFrozenState`; rows 7000110 at +27, `rows:460-463`)"),
         E("Faction: 14", "chat", after="n2", within=3, mn=1,
           quote="IR5: and her faction is 14 (rows 7000110: faction 14)")]
    wake = Step("Keystone and wake", "the staff opens the Keystone (slot 0 = 3) and leaves it unusable; about 27 s on the Seal opens, "
                                     "she wakes, speaks and attacks One (IR3-IR8, IR14)", a, c)
    # --- the fight
    a = [pick_alive("Ironaya"), MELEE_ON, w(26), say(GM_HIT % 11000, "FALLBACK: the HP step is a GM hit (spell form), the first big one to about 54 %"), w(2)]
    a += hp_to("Ironaya", 48, "b48", "h48", 600) + [w(6)]
    a += hp_to("Ironaya", 23, "b23", "h23", 600) + [w(6)]
    a += [MELEE_OFF] + kill("Ironaya", 7228, "d", 24000) + [w(1)]
    # IR11's window is this step's first 30 s (s3 is 6-9 s after the pull). Round 2 counted it from s2, the Keystone step's
    # start, 34-37 s before the pull, so its 30 s ended before the fight on every world (i3 rows: 8374 at pull+3, +16, +29).
    # Not anchored on her attack line: that line lies in the Keystone step, and a clause's window is cut at the end of the
    # step that owns its `after` mark (judge.rs `owner_span`), 6-9 s after the pull. A 13 s repeat puts two casts in any 30 s.
    c = [EC(8374, 7228, "IR11: Arcing Smash 8374, twice in the fight's first 30 s (rows 722803: at 3 s, then every 13 s). Red on a "
                        "C++ world while UL2 is open: `Arcing_Timer` is never set (`boss_ironaya.cpp:47`, `Reset` 52-56), so the first "
                        "cast falls on whatever the field held (round 2: i2, w2 at the pull, i1 none in 75 s)",
            after="s3", within=30, mn=2),
         EC(10101, 7228, "IR10: Knock Away 10101 below 50 %, once (`hasCastedKnockaway`; rows 722802 HP 49, D5: the HP steps sit below both)",
            after="b48", within=50, mn=1, mx=1),
         EC(11876, 7228, "IR12: War Stomp 11876 below 25 %, once (`hasCastedWstomp`; rows 722804 HP 24, D5)", after="b23", within=40, mn=1, mx=1),
         E("hp- 7228 0/", after="d", within=10, mn=1, premise=True, quote="Ironaya dies to the GM hit; otherwise cannot judge")]
    fight = Step("Fight", "hold the fight: Arcing Smash, Knock Away below 50 %, War Stomp below 25 %, then the kill (IR10-IR12)", a, c)
    return finish(setup, [nostaff, wake, fight])


add("uld-ironaya", "Ironaya", "Uldaman: Ironaya, the Keystone, the Seal and the wake (IR1-IR8, IR10-IR12, IR14)", ironaya_steps(), 220, "both",
    header=["IR9 (the zone in combat) and IR13 (her melee) are not read (SHEET class U). IR4 is read on `.gobject info 14393`'s flags line "
            "(\"Interact Condition\"), not as a second click: the client gives the used Keystone no use cursor (SHEET 9.3). IR11 may be red on a C++ world: UL2 (SHEET D4), the "
            "module's defect, not the card's. The Arcing Smash window is the fight step's first 30 s; IR10 and IR12 count cast starts only."],
    timeout=360)


ALTAR_SCRIPT = {11568: (2228, 1, "uld:59-71"), 10340: (2268, 2, "arch:48-61")}  # spell: (its SEND_EVENT, the slot, the event script)


def altar_start(spell, mk, write=True):
    """One's stand-in for an altar's 3-player ritual (data0 3), the same start on both worlds (Opus review, SHEET 9.1).

    One selects himself first: `.cast self` casts from the server's selection (`Commands.cpp:5194-5223`), and `ClearTarget()` leaves
    it on the last GM pick, which would cast the spell itself. The cast (5 s, effect 61 SEND_EVENT) carries no altar: the ritual
    sets its GO target (`GameObject.cpp:2151-2161`), `.cast self` cannot, and `EffectSendEvent` hands the event script no target
    (`SpellEffects.cpp:1579-1582`). The module's script then returns at `if (!target)` before its `SetData` and blocks the event's
    rows too, so on a C++ world the cast starts nothing. A rows world runs the event's rows from the cast (their steps use the
    source, One, and no target). 7 s after the cast's start One writes the slot the script writes, `SetData(slot, IN_PROGRESS)`:
    the C++ starts there; a rows world holds that value already and the same value writes nothing (`InstanceData.cpp:112`).
    `write=False` (a cast after DONE) casts only: the write would turn a rows world's DONE slot back to 1."""
    ev, slot, cite = ALTAR_SCRIPT[spell]
    a = [lua("TargetUnit('player') return 'self'", "One selects himself: the cast's caster is the server's selection"), w(1),
         mark(mk), say(".cast self %d" % spell, "FALLBACK: the altar is a 3-player ritual (data0 3): One's cast of its spell %d (effect 61 "
                                                 "SEND_EVENT %d) stands in; a rows world runs event %d's rows from it" % (spell, ev, ev))]
    if write:
        a += [w(7), mark(mk + "w"),
              say(".debug instancedata %d 1" % slot, "FALLBACK: the event script's body, `SetData(%d, IN_PROGRESS)` (`%s`): the cast reaches "
                                                    "it with no altar, so on a C++ world this write is the start; on a rows world the "
                                                    "event wrote %d = 1 already and the same value writes nothing" % (slot, cite, slot))]
    return a


def cast_seen(spell, mk):
    """A premise: One's cast of the altar's spell starts (a GM command that fails prints and casts nothing)."""
    return E("start %d by player" % spell, after=mk, within=3, mn=1, premise=True,
             quote="One's cast of the altar's spell %d starts; otherwise cannot judge" % spell)


# ================================================================ uld-keepers (SK1, SK2, SK4-SK11, SK14)
def keepers_steps():
    after = clean_around("Stone Keeper") + lab_proof("Stone Keeper") + aura_info("Stone Keeper", "a1", "n1") + [
        mark("i0"), say(".debug instancedata 1"), w(2)]
    checks = [world_proof("CreatureEventAI", "ai", "a Stone Keeper runs base EventAI on both worlds (the module owns no class here)"),
              E(AURA, "chat", after="a1", within=3, mn=1,
                quote="SK1: the keepers are stone at spawn (template aura 10255, `creature_template.auras`; rows 485703 freeze)"),
              E("Faction: 35", "chat", after="n1", within=3, mn=1, quote="SK1: and faction 35 (template; D2)"),
              idat(1, "i0", 0, "slot 1 = 0 before the ritual; otherwise cannot judge", premise=True)]
    setup = setup_step(KEEPERS_AT, "into the instance 4 yd from the Altar of the Keepers; the walk is not what this card tests", None,
                       after, checks, text="a new Uldaman instance at the Altar of the Keepers; the Earthen trash near it dies to GM hits; "
                                           "a Stone Keeper is read in stone")
    # --- a lone click
    a = GM_OFF + [walk_to(*KEEPERS_NEAR, c="the player walks into reach of the altar"), mark("c0"),
                  click_obj(KEEPERS_ALTAR, "the player clicks the altar: a lone click on a 3-player ritual"), w(6),
                  mark("i1"), say(".debug instancedata 1"), w(2)]
    c = [idat(1, "i1", 0, "SK2: a lone click on the altar starts nothing: slot 1 stays 0 (ritual data0 3, `GameObject.cpp:1877-1944`; rows "
                          "the same, SHEET 6.1 point 2)"),
         F("attack start by 4857", after="c0", within=8, quote="SK2: and no keeper attacks (event 2228 never fires)")]
    lone = Step("Lone click", "one click on the altar starts nothing (SK2)", a, c)
    # --- the start
    a = altar_start(11568, "c1") + [w(1.5), mark("i2"), say(".debug instancedata 1"), w(3)] + altar_start(11568, "c1b") + [w(6)]
    c = [cast_seen(11568, "c1"),
         idat(1, "i2", 1, "SK4: the start writes slot 1 = 1 (event 2228, `uld:59-71`, `inst:299-330`, on a C++ world by the FALLBACK write, "
                          "the script's body; rows 2228 p1 under 10070021, `rows:484-485`, the write after it a no-op)"),
         E(LINE_ATT % 4857, after="c1", within=11, mn=1, mx=1,
           quote="SK4: and one keeper wakes and attacks (`inst:299-330` the first in creation order, D1; rows 2228 p0 7000101 the nearest: "
                 "D1, which keeper differs, the clause reads any one)"),
         F("attack start by 4857", after="c1b", within=12,
           quote="SK5: a second start while one is awake wakes nobody (C++ 'one awake' break, `inst:309-315`, on the second write; rows "
                 "70017 gate on the second cast)")]
    start = Step("Start", "One's cast of the altar's spell starts the event: slot 1 = 1 and one keeper attacks; a second cast wakes nobody (SK4, SK5)", a, c)
    # --- the fail
    a = [mark("g"), say(".gm on", "FALLBACK: One is no longer a target: the keeper evades (SK10)"), w(12), mark("i3"),
         say(".debug instancedata 1"), w(2), w(11), gm_pick("Stone Keeper"), w(1), mark("a3"), say(".list auras"), w(2), clear_target()]
    c = [idat(1, "i3", 2, "SK10: an evade fails the event: slot 1 = 2 (485701 evade -> `SetData(1, 2)`, `inst:339-361`; rows 485701 + 7000102)",
              within=3),
         E(AURA, "chat", after="a3", within=3, mn=1,
           quote="SK10: and the keepers are stone again (the FAIL respawns them frozen, `inst:339-361`; rows 7000102)")]
    fail = Step("Fail", "One turns GM: the awake keeper evades, the event fails (slot 1 = 2) and the keepers are stone again (SK10)", a, c)
    # --- the restart
    a = GM_OFF + altar_start(11568, "c2") + [w(1.5), mark("i4"), say(".debug instancedata 1"), w(2), pick_foe("Stone Keeper"),
                                             MELEE_ON, w(18), MELEE_OFF]
    c = [cast_seen(11568, "c2"),
         idat(1, "i4", 1, "SK11: after a fail the start runs again: slot 1 = 1 (`inst:299`; rows 70017 passes on 2)"),
         E(LINE_ATT % 4857, after="c2", within=11, mn=1, quote="SK11: and a keeper attacks again"),
         EC(5568, 4857, "SK6: the keeper's Trample 5568 (list 48570, base rows on both worlds)", after="c2", within=26, mn=1)]
    restart = Step("Restart", "the cast starts the event again; the awake keeper tramples (SK11, SK6)", a, c)
    # --- the four kills
    a = []
    c = []
    for i in range(1, 5):
        a += [pick_foe("Stone Keeper"), w(0.5), mark("k%d" % i), say(GM_HIT % 6400, "FALLBACK: the killing blow is a GM hit (spell form); the "
                                                                                   "awake keeper is the one picked (hostile)"),
              wait_for("wire", "hp- 4857 0/", 8, after="k%d" % i), w(7)]
    a += [mark("i5"), say(".debug instancedata 1"), w(2)]
    c += [E("9874 by 4857", after="k1", within=8, mn=1,
            quote="SK7: Self Destruct 9874 at each death (485702 death, base rows on both worlds)")]
    for i in (1, 2, 3):
        c.append(E(LINE_ATT % 4857, after="k%d" % i, within=14, mn=1,
                   quote="SK8: the death wakes the next keeper (485702 `SetData(1, 1)`, `inst:299-337`; rows + 7000101, D1): a new attack "
                         "start after kill %d" % i))
    c += [idat(1, "i5", 3, "SK9: the 4th death: slot 1 = 3 (`encounterDone`; rows 485702 under 10070038)"),
          E("go~ 124367 state 1 -> 0", after="k4", within=10, mn=1,
            quote="SK9: and the Temple Door of the keepers opens (`DoOpenDoor`, `inst:299-337`; rows 485702 OPEN 14411)")]
    four = Step("Four", "four GM kills, the next keeper waking each time; after the fourth slot 1 = 3 and the door opens (SK7-SK9)", a, c)
    # --- after
    a = altar_start(11568, "c3", write=False) + [w(7), mark("i6"), say(".debug instancedata 1"), w(1), mark("gp"), say(".gps", GPS), w(2)]
    c = [cast_seen(11568, "c3"),
         idat(1, "i6", 3, "SK14: a cast after DONE leaves slot 1 = 3 (rows 70017 / 349003 gates). On a C++ world the cast reaches no script "
                          "(no altar target, SHEET 9.1) and no write follows (it would undo a rows world's DONE): there the clause holds "
                          "by construction; the C++'s own path, IN_PROGRESS back to DONE in one call (`inst:299-337`), is not played"),
         F("attack start by 4857", after="c3", within=10, quote="SK14: and wakes nobody (no keeper left; rows gated)")]
    after_step = Step("After", "a cast after the keepers are dead leaves slot 1 = 3 and wakes nobody (SK14)", a, c)
    return finish(setup, [lone, start, fail, restart, four, after_step])


add("uld-keepers", "Stone-Keepers", "Uldaman: the Stone Keepers and their altar (SK1, SK2, SK4-SK11, SK14)", keepers_steps(), 330, "both",
    header=["SK3 (three players start the ritual), SK12 (no target within 80 yd) and SK13 (dead code) are not read (SHEET class U). The "
            "awake keeper is picked by `UnitCanAttack` (a stone keeper is faction 35, friendly)."],
    timeout=500)


# ================================================================ uld-archaedas (AR1-AR3, AR5-AR16, AR25), uld-archaedas-reset (AR18-AR20)
def archaedas_setup(full):
    """Setup at his altar: outside his door, the door tried by a player's use (then a marked hop past it), walk to the altar; the lab
    proof and the world proof at him (and, if `full`, at a Custodian), the stone reads, slot 2 = 0."""
    after = [mark("gb"), say(".gobject info %d" % ARCH_DOOR, "a GM read of his Temple Door by its guid (with no guid the command reads "
                                                          "the selection and finds none)"), w(2),
             say(".gm off", "FALLBACK, setup: the player's door try and the walk are played GM off"), w(1), say(".gm visible on"), w(1),
             mark("dr"), use_obj(ARCH_DOOR, "the player uses his Temple Door"), w(3),
             say(ARCH_INSIDE, "FALLBACK, setup: the room whether or not the use opened the door (SHEET 6.1 point 9: no lock answer; the "
                              "door is not what this card tests)"), w(5),
             walk_to(*ARCH_ALTAR_AT, c="the player walks into reach of the altar (3.2 yd)"), w(2),
             say(".gm on", "FALLBACK, setup: the reads pick stone units, which a player cannot select (UNIT_FLAG_NOT_SELECTABLE; a GM is "
                           "sent them without it)"), w(1)]
    checks = [E("GO State: 1", "chat", after="gb", within=3, mn=1, premise=True,
                quote="his Temple Door is shut before anyone used it (spawn state closed); otherwise cannot judge")]
    after += lab_proof("Archaedas")
    checks.append(world_line("Archaedas", "boss_archaedasAI"))
    after += aura_info("Archaedas", "a1", "n1")
    checks += [E(AURA, "chat", after="a1", within=3, mn=1,
                 quote="AR1: Archaedas is stone at spawn (template aura 10255; rows 274801 freeze, 230090)"),
               E("Faction: 35", "chat", after="n1", within=3, mn=1, quote="AR1: and faction 35 (template; D2)")]
    if full:
        after += [gm_pick("Earthen Custodian"), w(1), mark("ai2"), say(".npc aiinfo"), w(2), clear_target(), w(0.5)]
        checks.append(world_proof("mob_archaedas_minionsAI", "ai2", "an Earthen Custodian runs the module's minion class (a C++ world) "
                                                                    "or EventAI (a rows world): the line names the mode this run played"))
        after += aura_info("Earthen Custodian", "a2") + aura_info("Earthen Guardian", "a3")
        checks += [E(AURA, "chat", after="a2", within=3, mn=1,
                     quote="AR2: the wall is stone: an Earthen Custodian (template aura 10255, `RespawnMinion`; rows 730901 base + freeze)"),
                   E(AURA, "chat", after="a3", within=3, mn=1, quote="AR2: and an Earthen Guardian (the same)")]
    after += [mark("i0"), say(".debug instancedata 2"), w(2)] + GM_OFF
    checks.append(idat(2, "i0", 0, "slot 2 = 0 before the ritual; otherwise cannot judge", premise=True))
    return setup_step(ARCH_OUTSIDE, "into the instance outside Archaedas's door; the walk through Uldaman is not what this card tests", None,
                      after, checks, text="a new Uldaman instance outside Archaedas's door; One goes into the room and stands at his altar; "
                                          "he and his wall are read in stone")


def arch_cast(mk):
    return altar_start(10340, mk)


def archaedas_steps():
    setup = archaedas_setup(True)
    # --- a lone click
    a = [mark("c0"), click_obj(ARCH_ALTAR, "the player clicks his altar: a lone click on a 3-player ritual"), w(6), mark("i1"),
         say(".debug instancedata 2"), w(2)]
    c = [idat(2, "i1", 0, "AR3: a lone click on his altar starts nothing: slot 2 stays 0 (ritual data0 3, `GameObject.cpp:1877-1944`; rows the same)")]
    lone = Step("Lone click", "one click on his altar starts nothing (AR3)", a, c)
    # --- the awakening, the wall, the 66 % step (one step: every window is counted from the cast, c)
    a = arch_cast("c") + [w(1.5), mark("i2"), say(".debug instancedata 2"), w(1.5),
                          mark("go1"), say(".gobject info %d" % ARCH_DOOR, "a GM read of his Temple Door by its guid, from the altar"),
                          w(7.5, "the time the old hop to his door and back took: the windows after it keep their place"),
                          pick_alive("Archaedas"), MELEE_ON, w(10), shot("wall"), w(12),
                          say(GM_HIT % 9200, "FALLBACK: the HP step is a GM hit (spell form), the first big one to about 72 %")]
    a += hp_to("Archaedas", 64, "b64", "h64", 490)
    a += [wait_for("wire", "start 6524 by 2748", 80, after="c"), w(1), MELEE_OFF]
    c = [cast_seen(10340, "c"),
         idat(2, "i2", 1, "AR5: the start: slot 2 = 1 (event 2268, `arch:48-61`, on a C++ world by the FALLBACK write, the script's body; "
                          "rows 2268's slot write under 10070023, the write after it a no-op)"),
         E("GO State: 1", "chat", after="go1", within=3, mn=1,
           quote="AR5: and his Temple Door is shut (`arch:48-57` shuts door 141869; rows 2268 p0 command 80)"),
         E("10347 by", after="c", within=12, mn=1,
           quote="AR6: the awaken spell 10347 (`CastSpell(10347)`, `arch`; rows 2268 p2 -> 7000103: the caster is not proven, SHEET 7.1)"),
         E("Who dares awaken Archaedas", "chat", after="c", within=16, mn=1, mx=1, quote="AR7: his awaken yell, once (`SAY_AGGRO` 3400; rows 274802)"),
         E(LINE_ATT % 2748, after="c+8", within=10, mn=1,
           quote="AR8: he attacks 4 s after the awaken (`SelectNearestTarget(80)`; rows 7000107 the nearest player, D6): the C++ wakes "
                 "from the write at c+7, the rows from the cast at c+5"),
         E("10259 by 2748", after="c+13", within=28, mn=2,
           quote="AR9: the wall: a minion wakes every 10 s, 10259 on it (`SetData(2, IN_PROGRESS)`, `arch`; rows 274803 -> 7000104, D1)"),
         E(LINE_ATT % 7309, any_=[LINE_ATT % 7077], after="c+13", within=28, mn=1,
           quote="AR10: a woken minion attacks (10254, `AttackStart`; rows 7000106 at +4)"),
         EYES("wall", "AR25: the wall waking: stone minions come to life, the room around him"),
         EC(10252, 2748, "AR11: at or below 66 % the Earthen Guardians (10252, `SAY_SUMMON`, `arch`; rows 274804 HP 65, D5: the HP steps sit below both)",
            after="b64", within=40, mn=1),
         E("Awake, ye servants! Defend the Disks!", "chat", after="b64", within=40, mn=1, quote="AR11: and the summon yell (`SAY_SUMMON`; rows 274804)"),
         EC(6524, 2748, "AR13: Ground Tremor 6524 60 s into his fight (`uiTremorTimer` runs from his attack, about c+12.5 on a C++ world; "
                        "rows 274806)", after="c+64", within=14, mn=1)]
    awaken = Step("Awaken and wall", "the cast starts the ritual: slot 2 = 1, his door shuts, he wakes, speaks and attacks; the wall wakes every "
                                     "10 s; below 66 % the Guardians; at 60 s Ground Tremor (AR5-AR11, AR13, AR25)", a, c)
    # --- 50 %
    a = [pick_alive("Archaedas"), MELEE_ON] + hp_to("Archaedas", 48, "b48", "h48", 660) + [w(14), MELEE_OFF]
    c = [EC(10260, 7309, "AR14: a Custodian's Reconstruct 10260 on him below 50 % (the minion AI's heal; rows 730906 under 70043 HP < 49, D5): "
                         "a guess, a Custodian woken by the wall must still live (SHEET 7.1)", after="b48", within=34, mn=1)]
    half = Step("50 %", "below 50 % a Custodian reconstructs him (AR14)", a, c)
    # --- 33 %
    a = [pick_alive("Archaedas"), MELEE_ON] + hp_to("Archaedas", 31, "b31", "h31", 660) + [w(14), MELEE_OFF]
    c = [E("gone 10120", after="b31", within=36, mn=2,
           quote="AR12: at or below 33 % the two furniture warders go (`arch` 33 % block, `despawn`; rows 274805 HP 32, D5, D9)"),
         E("To my side, brothers! For the Makers!", "chat", after="b31", within=36, mn=1, quote="AR12: and the yell (`arch`; rows 274805)"),
         EC(10258, 2748, "AR12: Awaken Vault Warder 10258 (`spell_uldaman_awaken_vault_warder`, `uld:80-86`; rows 274805)", after="b31", within=36, mn=1),
         E(LINE_ATT % 10120, after="b31", within=36, mn=1,
           quote="AR12: and the fighting warders wake and attack (faction 14, 10254; rows 1012003-1012005)"),
         EC(5568, 10120, "AR15: the warders' Trample 5568 (the minion AI; rows 1012001 base): a guess on the timing (SHEET 7.1)",
            after="b31", within=36, mn=1)]
    third = Step("33 %", "below 33 % the furniture warders go and the fighting warders wake (AR12, AR15)", a, c)
    # --- death
    a = [pick_alive("Archaedas"), w(0.5), mark("d"), say(GM_HIT % 33000, "FALLBACK: the killing blow is a GM hit (spell form)"),
         wait_for("wire", "hp- 2748 0/", 8, after="d"), w(3), mark("i3"), say(".debug instancedata 2"), w(2), w(6)]
    c = [idat(2, "i3", 3, "AR16: his death: slot 2 = 3 (`JustDied`, `inst:465-490`; rows 274811 -> 7000109)"),
         E("go~ 124369 state 1 -> 0", after="d", within=9, mn=1,
           quote="AR16: the Ancient Vault opens (`inst:465-490`; rows 7000109 OPEN 14422)"),
         E("go~ 141869 state 1 -> 0", after="d", within=9, mn=1, quote="AR16: and his Temple Door opens (`inst:465-490`; rows 7000109 OPEN 14441)"),
         E("gone 7309", after="d", within=10, mn=1, quote="AR16: and the minions go (`inst:465-490`; rows 7000109)"),
         E("hp- 2748 0/", after="d", within=10, mn=1, premise=True, quote="Archaedas dies to the GM hit; otherwise cannot judge")]
    death = Step("Death", "the kill: slot 2 = 3, the vault and his door open, the minions go (AR16)", a, c)
    return finish(setup, [lone, awaken, half, third, death])


add("uld-archaedas", "Archaedas", "Uldaman: Archaedas, his altar, the wall and the Vault Warders (AR1-AR3, AR5-AR16, AR25)", archaedas_steps(), 440, "both",
    header=["AR4 (three players), AR17 (his kill yell: One never dies), AR21 / D7 (the minions' evade), AR22 / D12 (the minions' base EventAI), "
            "AR23 / D9 (10258's two targets) and AR24 (his melee) are not read (SHEET class U or a maintainer call). The windows of the "
            "awakening are counted from the cast's start, c (the sheet's a = c + 5). AR6 and AR14 / AR15 are guesses (SHEET 7.1)."],
    timeout=600)


def archaedas_reset_steps():
    setup = archaedas_setup(False)
    a = arch_cast("c") + [w(2), pick_alive("Archaedas"), MELEE_ON, w(8), MELEE_OFF]
    c = [cast_seen(10340, "c"),
         E(LINE_ATT % 2748, after="c+8", within=10, mn=1, premise=True, quote="he wakes and attacks One; otherwise cannot judge")]
    start = Step("Start", "the cast wakes Archaedas; he attacks One", a, c)
    a = [mark("o"), say(ARCH_OUT, "FALLBACK: his door is shut during the fight; a wipe is the player's way out and One is god"),
         until("return false", every=0.3, mx=16, sayc=".debug instancedata 2",
               c="AR18: slot 2 read every 0.3 s from the port: FAIL (2) lasts only until he is home, about 1.3 s when he fought at his "
                 "spawn (`JustReachedHome` -> NOT_STARTED, `arch:122-126`; i1-20261101-181603 read 0 at o+8 and o+12)"),
         mark("gp"), say(".gps", GPS), w(5)]
    c = [E("Instance data 2 = 2", "chat", after="o", within=7, mn=1,
           quote="AR18: One out of the room: he evades and the event fails: slot 2 = 2 (room check `arch:164`, FAIL `arch:227-239`; rows 274808 / "
                 "274809, D8), read before he is home"),
         E("go~ 141869 state 1 -> 0", after="o", within=14, mn=1,
           quote="AR18: and his Temple Door opens on the fail (`arch:227-239`; rows 274809 door open)")]
    out = Step("Out", "One leaves the room: he evades, slot 2 = 2 and his door opens (AR18)", a, c)
    a = [w(16), say(".gm on", "FALLBACK: the read picks the stone Archaedas, whom a player cannot select (UNIT_FLAG_NOT_SELECTABLE)"), w(1),
         say(ARCH_ALTAR_HOP, "FALLBACK, setup: back at the altar"), w(3), mark("i3"), say(".debug instancedata 2"), w(2),
         gm_pick("Archaedas"), w(1), mark("a3"), say(".list auras"), w(2), clear_target()]
    c = [idat(2, "i3", 0, "AR19: home: slot 2 = 0 (`JustReachedHome` -> `SetData(2, NOT_STARTED)`, `arch`; rows 274810 -> 7000108)"),
         E(AURA, "chat", after="a3", within=3, mn=1, quote="AR19: and he is stone again (`arch`; rows 7000108 freeze)")]
    home = Step("Home", "back at home: slot 2 = 0 and he is stone again (AR19)", a, c)
    a = GM_OFF + arch_cast("c2") + [w(1.5), mark("ia"), say(".debug instancedata 2"), w(1), pick_alive("Archaedas"), MELEE_ON, w(8), MELEE_OFF,
                                    say(".gm on", "FALLBACK: One is out of the fight"), w(1),
                                    say(ARCH_OUT, "FALLBACK: out by the same port: the card leaves him to reset")]
    c = [idat(2, "ia", 1, "AR20: after a reset the cast starts him again: slot 2 = 1 (event 2268; rows 230090 passes on 0)"),
         cast_seen(10340, "c2"),
         E(LINE_ATT % 2748, after="c2+8", within=10, mn=1, quote="AR20: and he attacks again")]
    again = Step("Again", "the cast wakes him again after the reset (AR20)", a, c)
    return finish(setup, [start, out, home, again])


add("uld-archaedas-reset", "Archaedas", "Uldaman: Archaedas, One out of the room, the reset and the second start (AR18-AR20)",
    archaedas_reset_steps(), 240, "both",
    header=["The port out is 60 yd (2D) from his spawn, beyond the 38 yd room check; D8 (the room evade) is the known difference: One "
            "alone, both worlds FAIL. The fail's slot value 2 lasts until he is home (about 1.3 s): it is read every 0.3 s from the "
            "port (SHEET 9.2)."],
    timeout=420)


# ================================================================ uld-reload (L1-L7, X2)
RELOAD_UNLOAD_DELAY_MS = 20000  # the most `Instance.UnloadDelay` may be on the world for this card
RELOAD_WAIT = 30  # s outside the instance: RELOAD_UNLOAD_DELAY_MS plus 10 s for the map tick and the unload itself
EXIT_AT = (-228.19, 34.16)  # areatrigger 288's centre, map 70 (the exit)
ENTRY_AT = (-6053.73, -2954.63)  # areatrigger 286's centre, map 0 (the entrance)
RELOAD_CONF = ("NEEDS `Instance.UnloadDelay <= %d` in the world's mangosd.conf (release default 1800000; i2 and i3 have 20000, "
               "i1, w1 and w2 have 1800000 by the lab’s read, SHEET 6.1): a lab conf value set by the lab, never in a release conf. One "
               "leaves the bound instance, waits %d s outside and enters again; the empty map has unloaded and the entry builds a "
               "new map from the save. No lab build is needed. If the map did not unload, the load marker (a summoned Rabbit, never saved) "
               "is still there and the control step makes the card \"cannot judge: Instance.UnloadDelay too long on this world\", "
               "never red." % (RELOAD_UNLOAD_DELAY_MS, RELOAD_WAIT))
MARKER_LUA = ("TargetByName('Rabbit', true) local r = UnitName('target') ClearTarget() if r == 'Rabbit' then return 'marker=present' end "
              "return 'marker=none'")
MAP_LUA = "if IsInInstance() then return '%s map=' .. tostring(GetRealZoneText()) end return '%s map=outside'"


def reload_steps():
    a, c0 = new_instance("")
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on"), w(1)] + a + [
        walk_to(*ENTRY_AT, c="a player's walk into areatrigger 286 (the entrance): into a new instance"),
        until("return IsInInstance()", every=1, mx=20, mk="ent"),
        until("return IsInInstance()", every=8, mx=3, sayc=ENTRANCE,
              c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
        w(4), mark("m1"), lua(MAP_LUA % ("m1", "m1"), "X2: where One is after the entrance"), w(1),
        mark("mk"), say(".npc summon 721", "FALLBACK, setup: a Rabbit (entry 721, no spawn on map 70) as the load marker: a summon is not saved"),
        w(3), lua(MARKER_LUA), w(1)]
    acts += [say(".go creature 54080", "FALLBACK, setup: Ironaya, for the lab proof"), w(5)] + lab_proof("Ironaya")
    chk = c0 + [E("m1 map=Uldaman", "lua", after="m1", within=4, mn=1, premise=True,
                  quote="X2: the walk into areatrigger 286 lands on map 70 (Uldaman); otherwise cannot judge (a guess on the read: the client has "
                        "no map id, SHEET 7.1)"),
                E("marker=present", "lua", after="mk", within=8, mn=1, premise=True, quote="the Rabbit stands before the unload; otherwise cannot judge"),
                world_line("Ironaya", "boss_ironayaAI")]
    setup = Step("Setup", "a new instance through areatrigger 286; a Rabbit marks the map; the module's unit is proven", acts, chk, control=True)
    # --- the Keystone (slot 0)
    a = [say(KEYSTONE_AT, "FALLBACK, setup: the Keystone (the trash near it dies first)"), w(5)] + clean_around("Ironaya") + GM_OFF + [
        walk_to(*KEYSTONE_NEAR, c="the player walks into reach of the Keystone (2.3 yd)"), w(1),
        say(".additem %d" % STAFF, "FALLBACK, setup: the Staff of Prehistoria is a quest reward"), w(2),
        mark("ks"), click_obj(KEYSTONE, "the player clicks the Keystone with the staff"), w(6),
        say(".gm on", "FALLBACK: she wakes at a GM and finds no target (the keystone itself is uld-ironaya's)"), w(1),
        mark("i0"), say(".debug instancedata 0"), w(2)]
    c = [idat(0, "i0", 3, "the Keystone is used: slot 0 = 3 before the load (uld-ironaya's mechanic, a premise here); otherwise cannot judge",
              premise=True)]
    keystone = Step("Keystone", "the Keystone is used with the staff (slot 0 = 3), a premise of the load", a, c)
    # --- the keepers (slot 1)
    a = [say(KEEPERS_AT, "FALLBACK, setup: the Altar of the Keepers (the Earthen trash near it dies first)"), w(5)] + clean_around("Stone Keeper") + \
        GM_OFF + [walk_to(*KEEPERS_NEAR)] + altar_start(11568, "c1") + [w(3)]
    for i in range(1, 5):
        a += [pick_foe("Stone Keeper"), w(0.5), mark("k%d" % i), say(GM_HIT % 6400, "FALLBACK: the killing blow is a GM hit (spell form)"),
              wait_for("wire", "hp- 4857 0/", 8, after="k%d" % i), w(7)]
    a += [mark("i1"), say(".debug instancedata 1"), w(2)]
    c = [idat(1, "i1", 3, "the keepers are dead: slot 1 = 3 before the load (uld-keepers' mechanic, a premise here); otherwise cannot judge",
              premise=True)]
    keepers = Step("Keepers", "the four keepers die to GM hits after the cast (slot 1 = 3), a premise of the load", a, c)
    # --- Archaedas (slot 2)
    a = [say(".gm on"), w(1), say(ARCH_ALTAR_HOP, "FALLBACK past his door, setup: his fight is uld-archaedas's"), w(6),
         gm_pick("Archaedas"), w(1), say(".die", "FALLBACK: a stone kill, so slot 2 = 3 without a fight"), w(4), clear_target(),
         mark("i2"), say(".debug instancedata 2"), w(2)]
    c = [idat(2, "i2", 3, "Archaedas is dead: slot 2 = 3 before the load (uld-archaedas's mechanic, a premise here); otherwise cannot judge",
              premise=True)]
    arch = Step("Archaedas", "Archaedas dies to a GM kill (slot 2 = 3), a premise of the load", a, c)
    # --- out, in
    a = [say(ENTRANCE, "FALLBACK, setup: beside the exit inside the same instance; the way out is a player's"), w(4)] + GM_OFF + [
        walk_to(*EXIT_AT, c="a player's walk into areatrigger 288 (the exit): out to map 0, still bound"),
        until("return not IsInInstance()", every=1, mx=20, mk="out2"),
        until("return not IsInInstance()", every=8, mx=3, sayc=OUTSIDE,
              c="FALLBACK, setup: a GM port out, said only if the walk did not take One through the exit"),
        mark("m2"), lua(MAP_LUA % ("m2", "m2"), "X2: where One is after the exit"), w(1),
        w(RELOAD_WAIT, "outside, the instance empty: Instance.UnloadDelay (<= %d ms on this world) runs out and the map unloads"
          % RELOAD_UNLOAD_DELAY_MS)]
    c = [E("m2 map=outside", "lua", after="m2", within=4, mn=1,
           quote="X2: areatrigger 288 takes One out to map 0 (`areatrigger_teleport` 288); the instance stays bound")]
    out = Step("Out", "One walks out through the exit, still bound, and waits outside while the empty map unloads (X2)", a, c)
    a = [mark("re0"), walk_to(*ENTRY_AT, c="a player's walk into areatrigger 286 (the entrance): back into the bound instance"),
         until("return IsInInstance()", every=1, mx=20, mk="re"),
         until("return IsInInstance()", every=8, mx=3, sayc=ENTRANCE,
               c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
         lua("if IsInInstance() then return 'uld-reload: inside' end return 'uld-reload: outside'", "where One is: the control step reads it"),
         w(10), mark("m3"), lua(MAP_LUA % ("m3", "m3"), "X2: where One is after the entrance"), w(1)]
    c = [E("m3 map=Uldaman", "lua", after="m3", within=4, mn=1,
           quote="X2: areatrigger 286 takes One back in, to map 70 (`areatrigger_teleport` 286)")]
    inn = Step("In", "One walks back in through the entrance: a new map loads the save (X2)", a, c)
    # --- the reads
    a = [mark("r0"), say(".debug instancedata 0"), w(2), mark("r1"), say(".debug instancedata 1"), w(2), mark("r2"), say(".debug instancedata 2"), w(2),
         say(KEYSTONE_AT, "FALLBACK, a GM read at the Keystone"), w(6), clear_target(), w(0.5),
         mark("gi"), say(".gobject info %d" % KEYSTONE, "a GM read of the Keystone by its guid: its flags line (L3); no click, "
                                                       "the client gives it no use cursor (IR4, SHEET 9.3)"), w(2),
         say(".go creature 54080", "FALLBACK, a GM read: Ironaya at her spawn (the Seal's front has no proven floor z for a hop)"), w(6),
         gm_pick("Ironaya"), w(1), mark("n7"), say(".npc info"), w(2), mark("a7"), say(".list auras"), w(2), clear_target()]
    # The doors are sent once, at the entry (`go+ <guid> state <s>` in wire.log as One comes in at re); a hop inside the map
    # sends them no more (i2-20261101-181603: all five doors at the first entry, none at a later hop), so the reads are
    # anchored on the walk back in, re0.
    c = [idat(0, "r0", 3, "L1: slot 0 = 3 survives a load (`Load`, `inst:509-530`; rows flags 3 keep 3, SHEET 6.1 point 3)"),
         idat(1, "r1", 3, "L1: slot 1 = 3 survives a load"), idat(2, "r2", 3, "L1: slot 2 = 3 survives a load"),
         E("Interact Condition", "chat", after="gi", within=3, mn=1,
           quote="L3: the Keystone comes used: flags 4, \"Interact Condition\" (`inst:175-178`; rows 14393 flags set 4 under 10070024): "
                 "the 1.12 client gives it no use cursor (benilla `cursor_mode.rs:298-302`)"),
         E("go+ 124372 state 0", after="re0", within=60, mn=1,
           quote="L2: the Seal comes open at the entry (`inst:170-174`; rows 14394 state 0 under 10070024)"),
         E("Faction: 415", "chat", after="n7", within=3, mn=1, quote="L7: Ironaya comes awake: her template faction 415 (no freeze, `inst:118-123`; rows 722805 gated 349002)"),
         F(AURA, "chat", after="a7", within=3, quote="L7: and without Stoned 10255"),
         E("go+ 124367 state 0", after="re0", within=60, mn=1,
           quote="L4: the keepers' Temple Door comes open (`inst:153-157`; rows 14411 state 0 under 10070025)"),
         E("go+ 141869 state 0", after="re0", within=60, mn=1, quote="L5: Archaedas's door comes open (`inst:158-162`; rows 14441 state 0 under 70026)"),
         E("go+ 124369 state 0", after="re0", within=60, mn=1,
           quote="L6: the Ancient Vault comes open (`inst:163-169`; rows 14422 ord 1 under 70026)")]
    reads = Step("Reads", "after the load: the three slots are 3, the Keystone is used, the Seal, the keepers' door, his door and the vault "
                          "are open, Ironaya is awake (L1-L7)", a, c)
    ctl = Step("The load (control)", "the map One entered after the wait is a new one, built from the save (the Rabbit marker is gone); "
                                     "otherwise Instance.UnloadDelay is too long on this world and the card cannot judge", [
        mark("sc"), say(ENTRANCE, "FALLBACK: back to the marker's spot"), w(6), lua(MARKER_LUA), w(1)], [
        state(E("uld-reload: inside", "lua", after="re0", within=120, mn=1,
                quote="One is back inside the bound instance after the walk into the entrance (or its marked GM port); "
                      "otherwise nothing after the load was read and the card cannot judge")),
        state(E("marker=none", "lua", after="sc", within=10, mn=1,
                quote="the Rabbit is gone: the map One entered is a new one, built from the save. Still there: the map did not "
                      "unload in the %d s outside, Instance.UnloadDelay too long on this world (the card needs <= %d ms); the card "
                      "cannot judge" % (RELOAD_WAIT, RELOAD_UNLOAD_DELAY_MS)))], control=True)
    return finish(setup, [keystone, keepers, arch, out, inn, reads]) + [ctl]


add("uld-reload", "_dungeon", "Uldaman: the state after a load, the three slots, the doors and Ironaya awake (L1-L7, X2)", reload_steps(), 400, "both",
    header=[RELOAD_CONF, "Runs on i2 and i3 only (Instance.UnloadDelay 20000). L8 (a FAIL slot after a load, D11) and L9 (IN_PROGRESS after "
                         "a load) are not read (SHEET: no failing read; class U)."],
    timeout=720)


# ================================================================ uld-lorekeeper (LK1-LK5)
LK_TEXTS = [  # the options after the n-th SelectGossipOption(1) (SHEET 1.9: `cre:88-160`), the old ar21's reads
    "What is a \"subterranean being matrix\"?",
    "What are the anomalies you speak of?",
    "What is a resilient foundation of construction?",
    "So... the Earthen were made out of stone?",
    "Anything else I should know about the Earthen?",
    "I think I understand the Creators' design intent",
    "What high-stress environments would cause the Earthen to destabilize?",
    "What happens when the Earthen destabilize?",
    "Troggs?! Are the troggs you mention",
    "You mentioned two results when the Earthen destabilize.",
    "Dwarves!!! Now you're telling me",
    "These dwarves are the same ones today, yes?",
    "Who are the Creators?",
    "This is a lot to think about.",
    "I will access the discs now.",
]
LK_READ = ("local o = { GetGossipOptions() } return '%s n=' .. (table.getn(o) / 2) .. ' o1=' .. tostring(o[1]) .. "
           "' text=' .. string.sub(tostring(GetGossipText()), 1, 40)")
# benilla has no GetNumGossip*Quests (a Lua error in i1-20261101-181603): GetGossipAvailableQuests / GetGossipActiveQuests
# return (title, level) pairs, so a count is half the values
LK_NQ = ("local a = { GetGossipAvailableQuests() } local b = { GetGossipActiveQuests() } "
         "return '%s nq=' .. ((table.getn(a) + table.getn(b)) / 2)")
LK_QUEST = ("for i = 1, GetNumQuestLogEntries() do local t, l, g, h, c, d = GetQuestLogTitle(i) if t == 'The Platinum Discs' then "
            "return '%s done=' .. tostring(d) end end return '%s done=none'")


def lorekeeper_steps():
    nm = "Lore Keeper of Norgannon"
    after = lab_proof(nm)
    setup = setup_step(".go xyz 145.0 309.0 -52.2 70",
                       "into the instance beside the Lore Keeper, past the vault door (the vault opens on Archaedas's death, which is "
                       "uld-archaedas's)", None, after, [],
                       text="a new Uldaman instance beside the Lore Keeper of Norgannon; quest 2278 is absent")
    # --- no quest
    a = GM_OFF + [A({"walk_to": [146.6, 310.2]}, "the player walks into reach of the Lore Keeper (1.3 yd)"),
                  click(LORE, "the player clicks the Lore Keeper: the greeting without the quest 2278"),
                  until("return GossipFrame:IsVisible() and true or false", every=1, mx=6), mark("g1"),
                  lua(LK_READ % "g1", "LK1: the greeting's option count and text"), w(1),
                  lua(LK_NQ % "g1", "LK5: the quests listed in the greeting"), w(1),
                  lua("CloseGossip() ClearTarget() return 'closed'"), w(1)]
    c = [E("g1 n=0", "lua", after="g1", within=4, mn=1,
           quote="LK1: without 2278 the greeting has no option (`cre:76`; rows menu 717200 option 0 under 70005, SHEET 6.1 point 5)"),
         E("text=Salutations. My function is to offer", "lua", after="g1", within=4, mn=1,
           quote="LK1: and it is his own greeting, text 1079 (`cre:74-86`), not the generic one"),
         E("g1 nq=0", "lua", after="g1", within=4, mn=1,
           quote="LK5: no quest is listed in the greeting (no `prepareQuestMenu` in the C++; rows: no quest relation for 7172)")]
    noq = Step("No quest", "without the quest 2278 the greeting has his text and no option, and lists no quest (LK1, LK5)", a, c)
    # --- the chain
    a = [clear_target(), say(".quest add 2278", "FALLBACK: normally the Discs 131474's quest, which the lab does not walk to"), w(2),
         mark("q1"), lua(LK_QUEST % ("q1", "q1")), w(1),
         click(LORE, "the player clicks the Lore Keeper again, with the quest"),
         until("return GossipFrame:IsVisible() and true or false", every=1, mx=6), mark("g2"),
         lua(LK_READ % "g2", "LK2: the option with the quest"), w(1), lua(LK_NQ % "g2", "LK5: and still no quest listed"), w(1)]
    c = [E("q1 done=nil", "lua", after="q1", within=3, mn=1, premise=True,
           quote="quest 2278 is in the log and not complete before the chain; otherwise cannot judge"),
         E("g2 n=1 o1=Who are the Earthen?", "lua", after="g2", within=4, mn=1,
           quote="LK2: with 2278 taken the greeting offers \"Who are the Earthen?\" (`cre:78`; rows option 0)"),
         E("g2 nq=0", "lua", after="g2", within=4, mn=1, quote="LK5: and lists no quest")]
    for i, t in enumerate(LK_TEXTS):
        n = i + 2
        a += [lua("SelectGossipOption(1) return 'sel%d'" % (n - 1)), w(1.5), mark("lk%d" % n), lua(LK_READ % ("lk%d" % n)), w(0.5)]
        c.append(E("lk%d n=1 o1=%s" % (n, t), "lua", after="lk%d" % n, within=3, mn=1,
                   quote="LK3: option %d of the chain: %s (`cre:88-160`; rows menu %d)" % (n, t, 717200 + n - 1)))
    a += [lua("SelectGossipOption(1) return 'sel16'"), w(2), mark("q2"),
          lua("return 'q2 open=' .. (GossipFrame:IsVisible() and 1 or 0)", "LK4: the gossip frame after the last option"),
          lua(LK_QUEST % ("q2", "q2"), "LK4: the quest log after the last option"), w(1),
          say(".quest remove 2278", "FALLBACK, cleanup: One keeps no quest"), w(1)]
    c += [E("q2 open=0", "lua", after="q2", within=4, mn=1,
            quote="LK4: the last option closes the gossip (`cre:150-159`; rows 717215)"),
          E("q2 done=1", "lua", after="q2", within=4, mn=1,
            quote="LK4: and completes 2278 (`AreaExploredOrEventHappens`; rows gossip_scripts 717215 QUEST_EXPLORED)")]
    chain = Step("Chain", "with the quest: \"Who are the Earthen?\", then fifteen options in order; the last closes the window and completes "
                          "2278 (LK2-LK5)", a, c)
    return finish(setup, [noq, chain])


add("uld-lorekeeper", "Lore-Keeper", "Uldaman: the Lore Keeper of Norgannon, the greeting and the chain of sixteen options (LK1-LK5)",
    lorekeeper_steps(), 130, "both", quests=True, timeout=300,
    header=["The Lore Keeper is reached by a GM hop past the vault door (it opens on Archaedas's death, uld-archaedas's). Quest 2278 is absent for "
            "the greeting without it ([setup] quests_absent) and added by `.quest add` (FALLBACK) for the chain. The option texts are the old "
            "ar21's reads. The reads are Lua on the open gossip frame; the form of `GetGossipOptions()` is a first-run note (SHEET 7.1)."])


# ================================================================ uld-annora (AN1-AN3, AN6)
SCORPID_HP = 1200  # a little over 1139 (230: 7078 health_max)


def annora_steps():
    after = clean_around("Cleft Scorpid") + lab_near()
    checks = [world_proof("CreatureEventAI", "ai", "a Cleft Scorpid runs base EventAI on both worlds (the module owns no class for it)")]
    # `.go creature 52882` (the old a11's hop): a hop at (-150, 196, -49.6) fell under the floor and the anti-undermap check
    # sent One to the Badlands graveyard 10 s later (i1-20261101-181603); her spawn is on the floor.
    setup = setup_step(".go creature 52882", "into the instance at Annora's spawn (GM on: she and the scorpids do not aggro)", None, after, checks,
                       text="a new Uldaman instance at Annora's spawn; the Rockchewer and the Oracle near the scorpids die to GM hits")
    # --- hidden
    a = [mark("hg"), lua("ClearTarget() TargetByName('Annora', true) local n = UnitName('target') ClearTarget() return 'gm=' .. tostring(n)",
                         "a GM's pick of Annora by name: a GM is sent every unit (`Unit.cpp:7047`)"), w(1.5),
         mark("g0")] + GM_OFF + [w(1), mark("h"),
                                 lua("ClearTarget() TargetByName('Annora', true) local n = UnitName('target') ClearTarget() return 'an=' .. tostring(n)",
                                     "AN1: a player's pick of Annora by name, while the scorpids live"), w(2)]
    c = [E("gm=Annora", "lua", after="hg", within=3, mn=1, premise=True,
           quote="One at GM on is sent Annora and picks her (a GM sees every unit, `Unit.cpp:7047`); otherwise cannot judge"),
         E("gone 11073", after="g0", within=5, mn=1,
           quote="AN5: at `.gm off` the client loses her: a player is not sent a hidden Annora (`VISIBILITY_OFF`, `crea:165`, "
                 "`Unit.cpp:7057`; `SetGameMaster` updates the visibility). Expected red on rows until uld-rows is applied (D10: the "
                 "line rows give her model 11686 and keep her sent; uld-rows D6 sets SET_VISIBILITY 0)"),
         E("an=nil", "lua", after="h", within=4, mn=1,
           quote="AN1: Annora is hidden while a Cleft Scorpid lives (`VISIBILITY_OFF`; rows 1107301): no pick by name finds her. Expected "
                 "red on rows until uld-rows is applied (D10: model 11686, not selectable, still sent; uld-rows D6)")]
    hidden = Step("Hidden", "at GM off the client loses Annora, and a pick by name finds nobody while the scorpids live (AN1, AN5)", a, c)
    # --- the scorpids and the walk out
    # Each kill starts with a hop onto that scorpid's live spot (`.go creature` takes the unit's live position, `Commands.cpp:9278-9279`,
    # and has no combat gate; 230: the ten are guids 27461-27470). Round 2 (i1 k9, i2 k8): `TargetByName` takes the nearest unit of the name, a corpse too (benilla
    # `by_name.rs:10`, filter mode 0: no liveness test), and the corpse of a scorpid that had come to fight One lay at 0.8-1 yd;
    # the pick's TAB fallback takes only on-screen units while any is on screen (`scan.rs:112-114`), and the two left alive
    # wandered 18-22 yd behind the camera, so the eight ticks cycled the corpse, a Stonevault Oracle 4852 and a Rockchewer
    # 4851 at 35 yd, and the `.damage` hit the Oracle. On the scorpid's own spot it is the nearest of the name (0 yd).
    a = []
    for i in range(1, 11):
        a += [say(".go creature %d" % (27460 + i), "FALLBACK: onto Cleft Scorpid %d's live spot, so the pick by name finds it "
                                                   "before any corpse" % (27460 + i)), w(1)]
        a += kill("Cleft Scorpid", 7078, "k%d" % i, SCORPID_HP) + [w(1.5)]
    a += [lua("ClearTarget() TargetByName('Annora', true) return 'annora target=' .. tostring(UnitName('target'))",
              "the player picks her as she walks out"), A({"face": "target"}), w(0.5), shot("annora"), w(1.5),
          mark("h2"), lua("ClearTarget() TargetByName('Annora', true) local n = UnitName('target') ClearTarget() return 'an=' .. tostring(n)",
                          "AN2: a player's pick of Annora by name, after the last scorpid"), w(2.5)]
    a += [gm_pick("Annora"), w(1), mark("ai2"), say(".npc aiinfo"), w(2), clear_target(), w(2),
          # Her walk is not on the wire as a `move` line: `SetVisibility` is deferred to the next visibility update
          # (`Unit.cpp:7162-7173`) while `MovePoint` (C++) or MOVE_TO (rows 1107302, the same tick) starts the spline at
          # once, so One is sent her create block with the spline inside (`Object.cpp:448`), never an SMSG_MONSTER_MOVE
          # (round 1, all five worlds: `seen 11073` 0.04-0.3 s after the kill, no `move 11073`). Where she stands is read.
          gm_pick("Annora"), w(1), mark("gp"), say(".gps", GPS), w(2), clear_target(), w(0.5)]
    c = [E("hp- 7078 0/", after="k10", within=10, mn=1, premise=True, quote="the tenth Cleft Scorpid dies; otherwise cannot judge"),
         E("seen 11073", after="k10", within=6, mn=1,
           quote="AN2: she shows after the last scorpid died: One is sent her again (`VISIBILITY_ON`, `AnnoraAI`; rows 1107302 under 70003, "
                 "SHEET 6.1 point 9: ten scorpids within 30 yd)"),
         E("an=Annora", "lua", after="h2", within=4, mn=1,
           quote="AN2: and she is there to pick by name (visible, selectable)"),
         E("X: -164.", "chat", after="gp", within=3, mn=1, any_=["X: -163.", "X: -165."],
           quote="AN2: and she has walked out to her point (`MovePoint` -164.37 210.77, `AnnoraAI`; rows 1107302 MOVE_TO): `.gps` on her "
                 "reads x -164 (her spawn is -159.8 196.2, 15 yd off)"),
         E("Y: 210.", "chat", after="gp", within=3, mn=1, any_=["Y: 209.", "Y: 211."],
           quote="AN2: and y 210 at her point"),
         EYES("annora", "AN6: Annora walking out to her point (-164.4 210.8) after the last scorpid"),
         world_proof("AnnoraAI", "ai2", "Annora runs the module's class (a C++ world) or EventAI (a rows world): the line names the mode this run played")]
    scorp = Step("Scorpids", "the ten Cleft Scorpids die one by one; after the last she shows and walks out (AN2, AN6)", a, c)
    # --- trainer
    a = [A({"walk_to": [-164.0, 208.0]}, "the player walks to her point (2.8 yd)"), w(1),
         click(ANNORA, "the player clicks Annora"), w(2.5),
         lua("if GossipFrame:IsVisible() then SelectGossipOption(1) end return 'gossip checked'",
             "if a gossip frame opened first, its one option is the trainer"), w(2.5), mark("t"),
         lua("local n = GetNumTrainerServices() if (n and n > 0) or (ClassTrainerFrame and ClassTrainerFrame:IsVisible()) then return 'tr=open' end "
             "return 'tr=none'", "AN3: the trainer window after the click (a guess on the read, SHEET 7.1)"), w(1),
         lua("CloseTrainer() CloseGossip() ClearTarget() return 'closed'"), w(1)]
    c = [E("tr=open", "lua", after="t", within=3, mn=1,
           quote="AN3: her trainer window opens on a click (npc_flags 16, trainer type 2; `GetNumTrainerServices()` above 0)")]
    trainer = Step("Trainer", "a click on Annora opens her trainer window (AN3)", a, c)
    return finish(setup, [hidden, scorp, trainer])


add("uld-annora", "Annora", "Uldaman: Annora, hidden until the last Cleft Scorpid dies, then her walk and her trainer window (AN1-AN3, AN5, AN6)",
    annora_steps(), 175, "both", timeout=330,
    header=["AN4 (her melee) is class U. AN5 is read at `.gm off`: a GM is sent every unit, a player not the hidden Annora, so the client "
            "loses her (`gone 11073`). AN1 and AN5 are expected red on a rows world until uld-rows is applied (D10, fixed by uld-rows D6). "
            "The sheet's Scorpids and Out steps are one step here (every window counts from the last death, k10)."])


# ================================================================ uld-basilisk (JB1, JB3)
def basilisk_steps():
    nm, entry = "Jadespine Basilisk", 4863
    ATT = LINE_ATT % entry
    after = clean_around(nm) + lab_proof(nm)
    checks = [world_line(nm, "mob_jadespine_basiliskAI")]
    setup = setup_step(".go xyz -176.0 321.7 -52.7 70", "into the instance 3 yd from where the wandering basilisk 30084 stands",
                       None, after, checks, text="a new Uldaman instance beside the Jadespine Basilisk; what stands within 28 yd dies to GM hits")
    a = GM_OFF + pull(nm, entry, "p", "s1") + [MELEE_ON, w(34), MELEE_OFF] + kill(nm, entry, "d", 5700) + [w(1)]
    c = [E(ATT, after="s1", within=14, mn=1, premise=True, quote="the basilisk fights One (the pull); otherwise cannot judge"),
         E("start 3636 by 4863", after="s1", anchor=ATT, plus=0, within=5, mn=1,
           quote="JB1: Crystalline Slumber 3636 at 2 s (`Cslumber` in `UpdateAI`; rows 486301)"),
         E("start 3636 by 4863", after="s1", anchor=ATT, plus=0, within=33, mn=2,
           quote="JB1: and again every 28 s: two inside 33 s"),
         F("start 9906 by 4863", after="s1", anchor=ATT, plus=0, within=33,
           quote="JB3: list 48630 never runs: no 9906 (the C++ `UpdateAI` override; rows `spell_list_id` 0)")]
    return finish(setup, [Step("Fight", "pull the basilisk and hold the fight 34 s: Crystalline Slumber twice, no 9906; then the kill", a, c)])


add("uld-basilisk", "Jadespine-Basilisk", "Uldaman: the Jadespine Basilisk, Crystalline Slumber and the list that never runs (JB1, JB3)",
    basilisk_steps(), 90, "both", timeout=timeout_of(150),
    header=["JB2 (the retarget after the slumber) is class U: one player, no other target. The basilisk 30084 wanders (3 yd): the setup picks "
            "it by name where it stands."])


# ================================================================ the "any" bosses (base rows only)
def boss_setup(nm, entry, hop_cmd, hop_why):
    after = clean_around(nm) + lab_proof(nm)
    return setup_step(hop_cmd, hop_why, entry, after,
                      text="a new Uldaman instance at %s; what stands within 28 yd of him dies to GM hits" % nm)


def boss_card(cid, group, title, nm, entry, hop_cmd, dmg, est, fight_fn, header=None):
    """fight_fn(ATT) -> (actions after the pull, checks). The timed windows are counted from his first attack start (the anchor)."""
    ATT = LINE_ATT % entry
    setup = boss_setup(nm, entry, hop_cmd, "into the instance at %s" % nm)
    acts, checks = fight_fn(ATT)
    a = GM_OFF + pull(nm, entry, "p", "s1") + acts + kill(nm, entry, "d", dmg) + [w(1)]
    c = [E(ATT, after="s1", within=14, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)] + checks
    add(cid, group, title, finish(setup, [Step("Fight", "pull %s and hold the fight; the spell lines are read, then the kill" % nm, a, c)]),
        est, "any", header=header, timeout=timeout_of(est + 60))


def T(att, text, p0, span, quote, **kw):
    """A timed line: the window starts p0 s after his first attack start and lasts `span` s."""
    return E(text, after="s1", anchor=att, plus=p0, within=span, mn=kw.pop("mn", 1), quote=quote, **kw)


def revelosh_fight(att):
    acts = [MELEE_ON, w(19), MELEE_OFF]
    # Chain Lightning is due 8-13 s in (list 69100), but the 3 s Lightning Bolts (always ready: repeat 2 s) hold it to the
    # next bolt's end, every 3.8-3.9 s: it starts at about 11.4 or 15.0-15.6 s, the latest 13 + 3.9 = 16.9 s. Round 1
    # (base list on every world, no module class): i1 15.2, i2 15.0, w2 15.6 (red at the old 14 s end), i3 11.4, w1 11.7.
    ch = [T(att, "start 16006 by 6910", 7, 11, "RV1: Chain Lightning 16006, due 8-13 s into the fight (list 69100); the 3 s Lightning "
                                               "Bolts queue it to the next bolt's end, at most 3.9 s (round 1: 11.4-15.6 s)"),
          T(att, "start 15801 by 6910", 0, 8, "RV2: Lightning Bolt 15801 at once, then every 2 s: two in 8 s (list 69100)", mn=2)]
    return acts, ch


boss_card("uld-revelosh", "Revelosh", "Uldaman: Revelosh, Chain Lightning and Lightning Bolt (RV1, RV2)", "Revelosh", 6910, ".go creature 27532",
          12100, 70, revelosh_fight)


def ancient_fight(att):
    acts = [MELEE_ON, w(10), MELEE_OFF]
    ch = [T(att, "start 10132 by 7206", 3, 5, "AK1: Sand Storms 10132, first 4-7 s into the fight (list 72060)")]
    return acts, ch


boss_card("uld-ancient-keeper", "Ancient-Stone-Keeper", "Uldaman: the Ancient Stone Keeper and his Sand Storms (AK1)", "Ancient Stone Keeper", 7206,
          ".go creature 27553", 17000, 70, ancient_fight)


def galgann_fight(att):
    acts = [MELEE_ON, w(22), MELEE_OFF]
    ch = [E("By Thaurissan's beard! Slay them!", "chat", after="s1", within=12, mn=1, quote="GF1: the aggro yell 6212 (729101)"),
          T(att, "start 9482 by 7291", 0, 3, "GF2: Amplify Flames 9482 on the victim at the aggro (729102)"),
          T(att, "start 3356 by 7291", 12, 4, "GF3: Flame Lash 3356, 13-14 s into the fight (list 72910)"),
          T(att, "start 8053 by 7291", 8, 3, "GF4: Flame Shock 8053, 9 s into the fight (list 72910)"),
          T(att, "start 11969 by 7291", 16, 4, "GF5: Fire Nova 11969, 17 s into the fight (list 72910)")]
    return acts, ch


boss_card("uld-galgann", "Galgann", "Uldaman: Galgann Firehammer, his yell and his four spells (GF1-GF5)", "Galgann Firehammer", 7291, ".go creature 27491",
          19600, 90, galgann_fight)


def grimlok_fight(att):
    acts = [MELEE_ON, w(27)]
    acts += [say(GM_HIT % 9000, "FALLBACK: the HP step is a GM hit (spell form), the first big one to about 40 %"), w(2)]
    acts += hp_to("Grimlok", 29, "b29", "h29", 200) + [w(6), MELEE_OFF]
    ch = [E("Me Grimlok, king!", "chat", after="s1", within=12, mn=1, quote="GR2: the aggro yell 6213 (485402)"),
          T(att, "start 9532 by 4854", 0, 4, "GR7: Lightning Bolt 9532 at once, then every 2 s (list 48540)"),
          T(att, "start 8143 by 4854", 4, 9, "GR6: Tremor Totem 8143, due 5 s into the fight (list 48540); the 3 s Lightning Bolts "
                                             "queue it (i2-20261101-181603: at 7.5 s)"),
          T(att, "start 8292 by 4854", 7, 10, "GR5: Chain Bolt 8292, due 8 s into the fight (list 48540); the 3 s Lightning Bolts "
                                              "queue it (i2-20261101-181603: at 10 s)"),
          # Shrink is due 18-25 s in (list 48540: initial 18-25, repeat 25-35); the 3 s Lightning Bolt in flight holds it to
          # its end: the latest start is about 25 + 3 + 0.9 = 28.9 s. Round 1: i2 27.6 (red at the old 26 s end), i1 21.4,
          # w2 19.6, w1 23.4, i3 23.8; i2-20261101-181603 23.8.
          T(att, "start 11892 by 4854", 17, 13, "GR4: Shrink 11892, due 18-25 s into the fight (list 48540); a 3 s Lightning Bolt in "
                                                "flight queues it (round 1: 19.6-27.6 s)"),
          EC(6742, 4854, "GR1: Bloodlust 6742 at 30 % (485401)", after="b29", within=45, mn=1)]
    return acts, ch


boss_card("uld-grimlok", "Grimlok", "Uldaman: Grimlok, his yell, five spells and Bloodlust at 30 % (GR1, GR2, GR4-GR7)", "Grimlok", 4854,
          ".go creature 27528", 15100, 110, grimlok_fight,
          header=["GR3 (the kill yell) is class U: One never dies. His group (27529, 27530, 27531) and the Brawler 30100 die to the setup's sweep."])


def obsidian_fight(att):
    nm = "Obsidian Sentinel"
    acts = [MELEE_ON, w(3), mark("au"), say(".list auras", "FALLBACK, a GM read: Spell Reflection on the Sentinel"), w(2)]
    for pct, big in ((79, 1500), (59, 1500), (39, 1500), (19, 1500)):
        acts += [say(GM_HIT % big, "FALLBACK: the HP step is a GM hit (spell form), the first big one before the step at %d %%" % (pct + 1)), w(2)]
        acts += hp_to(nm, pct, "b%d" % pct, "h%d" % pct, 150) + [w(5)]
    acts += [MELEE_OFF]
    ch = [E("id: 9941 eff: 0 type: ", "chat", after="au", within=4, mn=1, quote="OS4: Spell Reflection 9941 kept up (event 27, missing aura; 702305)")]
    bounds = {79: "b59", 59: "b39", 39: "b19", 19: None}
    for pct in (79, 59, 39, 19):
        kw = {"before": bounds[pct]} if bounds[pct] else {"within": 30}
        ch += [E("chips and splinters", "chat", after="b%d" % pct, mn=1,
                 quote="OS1: at %d %% the emote (702301-702304)" % (pct + 1), **kw),
               E("aura+ 7023 10072", any_=["aura~ 7023 10072"], after="b%d" % pct, mn=1,
                 quote="OS2: and Splintered Obsidian 10072 (702301-702304): a stack more on the Sentinel (the wire has no cast line "
                       "for it, only the aura, i2-20261101-181603)", **kw),
               E("seen 7209", after="b%d" % pct, mn=1, quote="OS3: and Summon Obsidian Shard 10061: a shard appears", **kw)]
    return acts, ch


boss_card("uld-obsidian", "Obsidian-Sentinel", "Uldaman: the Obsidian Sentinel, Spell Reflection and the four steps (OS1-OS4)", "Obsidian Sentinel", 7023,
          ".go creature 29650", 10300, 200, obsidian_fight,
          header=["The shards the steps summon are left alone (One is god): the card hits the Sentinel by name. The HP steps are a big GM hit "
                  "and then `.damage 150 1 585` every 2 s until under 79 %, 59 %, 39 % and 19 %; each step's lines are read from the mark set "
                  "before it to the mark before the next."])


# ================================================================ uld-lost-dwarves (LD1-LD4)
def lost_dwarves_steps():
    nm, entry = "Baelog", 6906
    ERIC = "Eric \"The Swift\""
    # The three are hostile to the lead (faction 122, Ironforge): the clean-up keeps all three, and the lead then steps off to
    # about 10 yd from Baelog, 15 yd from Eric and 17.5 yd from Olaf, outside a level-40s dwarf's aggro reach (5 yd for a level 60).
    after = clean_around((nm, ERIC, "Olaf"), ticks=40) + lab_proof(nm)
    setup = setup_step(".go xyz -350.0 120.0 -44.4 70", "into the instance among the three lost dwarves", None, after, [],
                       text="a new Uldaman instance among Baelog, Eric and Olaf; the Oracles and the Cave Lurkers near them die to GM hits")
    PULL_1 = ("FALLBACK: the pull is a 1-point GM hit (spell form) on the picked dwarf: a level-60 "
              "One stands outside a level-40s dwarf's aggro radius (`Creature::GetAttackDistance`, about 1 yd less per level above)")
    # --- Baelog and Eric: Eric stands 5.6 yd from Baelog with the same faction template, so Baelog's aggro calls him in
    # (`Creature::CallAssistance`: 10 yd, 1.5 s); he joins from 15 yd and charges. If he has not joined 6 s after the pull,
    # a 1-point GM hit pulls him (the two phases of kill_around: the server's selection follows the client's a frame late).
    ATT, ATT_E = LINE_ATT % 6906, LINE_ATT % 6907
    eric_in = ("local n = '%s' if trtE == 1 then trtE = 0 if UnitName('target') == n then "
               "if UnitAffectingCombat('target') then trtEJ = 'assist' else trtEJ = 'pulled' SendChatMessage('%s', 'SAY') end "
               "return true end return false end trtE = 1 TargetByName(n, true) return false" % (esc(ERIC), GM_HIT % 1))
    a = [walk_to(-343.5, 121.0, "GM on: the player steps off to about 10 yd from Baelog, 15 yd from Eric and 17.5 yd from Olaf, "
                                "so `.gm off` pulls none of them and Eric's charge has room"), w(1)]
    a += GM_OFF + [pick(nm), w(1)] + pull(nm, 6906, "p", "s1")
    a += [wait_for("wire", ATT_E, 6, after="p"),
          lua("trtE = 0 trtEJ = 'none' return 'eric'"),
          until(eric_in, every=0.7, mx=8, c="FALLBACK: Eric is pulled by a 1-point GM hit only if he is not in the fight yet"),
          lua("return 'eric joined=' .. tostring(trtEJ)", "how Eric came in: assist (Baelog's call) or pulled (the fallback)"),
          w(4), mark("ej", "the end of Eric's window: his aggro and his charge come before it"),
          pick(nm), w(1), MELEE_ON, w(6)]
    a += [say(GM_HIT % 3500, "FALLBACK: the HP step is a GM hit (spell form), the first big one to about 33 %"), w(2)]
    a += hp_to(nm, 14, "b14", "h14", 100) + [w(5), MELEE_OFF] + kill(nm, 6906, "d1", 5300) + [w(1)]
    a += kill(ERIC, 6907, "d2", 5100) + [w(1)]
    c = [E(ATT, after="s1", within=14, mn=1, premise=True, quote="Baelog fights One (the pull); otherwise cannot judge"),
         E("start 14516 by 6906", any_=["start 15620 by 6906"], after="s1", anchor=ATT, plus=0, within=10, mn=1,
           quote="LD2: Strike 14516 (4-7 s) or Shoot 15620 (list 69060)"),
         E(ATT_E, after="s1", before="ej", mn=1, premise=True,
           quote="Eric fights One (Baelog's call for assistance, or the fallback pull); otherwise cannot judge"),
         E("start 6268 by 6907", after="s1", before="ej", mn=1,
           quote="LD3: Rushing Charge 6268 at the aggro (690701), from about 15 yd"),
         E("move 6906", after="b14", within=30, mn=1,
           quote="LD1: Baelog flees at 15 % (690601): he moves; the window is from before the step because the flee fires on the tick that "
                 "crosses 15 %")]
    both = Step("Baelog and Eric", "Baelog is hostile to One, strikes or shoots and flees at 15 %; Eric joins him and charges (LD1-LD3)", a, c)
    # --- Olaf: 13 yd from Eric and 15 yd from Baelog, beyond the call; the lead stands 17.5 yd off
    ATT = LINE_ATT % 6908
    a = [pick("Olaf"), w(0.5), mark("po"), say(GM_HIT % 1, PULL_1),
         wait_for("wire", ATT, 8, after="po"),
         MELEE_ON, w(8), MELEE_OFF] + kill("Olaf", 6908, "d3", 5950) + [w(1)]
    c = [E(ATT, after="po", within=10, mn=1, premise=True, quote="Olaf fights One; otherwise cannot judge"),
         E("start 8242 by 6908", after="po", within=8, mn=1, quote="LD4: Shield Slam 8242, first 0-5 s into the fight (690801)")]
    olaf = Step("Olaf", "Olaf is hostile to One and slams his shield (LD4)", a, c)
    return finish(setup, [both, olaf])


add("uld-lost-dwarves", "Lost-Dwarves", "Uldaman: the three lost dwarves, Baelog, Eric and Olaf (LD1-LD4)", lost_dwarves_steps(), 150, "any",
    timeout=timeout_of(220),
    lead="Orko",
    header=["The lost dwarves are faction 122 (Ironforge, hostile to the Horde only), so the card plays Orko, the level 60 Orc Warrior "
            "(Horde, alone, no bots): they are hostile to him by faction and no faction is changed. The setup's clean-up keeps all "
            "three. Eric stands 5.6 yd from Baelog with the same faction, so he joins Baelog's fight by the call for assistance "
            "(10 yd, 1.5 s) and the two are read in one step; a GM pull of Eric is the fallback. `.god on`: the fights are read, "
            "not survived, and Orko meets two dwarves at once. Baelog's flee window (LD1) is counted from before the HP step."])


# ================================================================ main
RETIRED = []  # nothing retires here: a11, a11-d6 and ar21 left with the sheet's commit


def main():
    for c in CARDS:
        write_card(c)
    update_map(CARDS)
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("uld_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("uld_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
