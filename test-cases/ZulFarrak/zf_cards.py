import math
import os
import re
import shutil
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "ZulFarrak"
GENERATED_BY = "core:test-cases/ZulFarrak/zf_cards.py"

CHECK_ONLY = "--check" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "zf_floor.tsv"), "test-cases/ZulFarrak/zf_cards.py", check=CHECK_ONLY)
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
    def __init__(self, cid, group, title, steps, est, world, header=None, rows_note=None, timeout=None, lead="One"):
        self.lead = lead  # the card's player: One (Alliance) or Orko (Horde, plays alone)
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "any"
        self.header = header or []
        self.rows_note = rows_note
        self.timeout = timeout or timeout_of(est)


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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-zulfarrak loaded; i1, i2, w2) and on a rows "
            "world (the module not loaded, the as_rows SQL applied; i3, w1). The world picks the mode; the card neither cleans nor "
            "switches it and does not depend on the split. Where the module owns the unit the card carries a world proof (`.npc "
            "aiinfo`, a premise that accepts either line).",
    "any": "Either world: the same base rows run on both (no C++ script is bound to this creature) and the card reads no state the "
           "module changes. The lab runs it on a C++ world and on a rows world all the same.",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/ZulFarrak/zf_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/ZulFarrak/SHEET.md (rows of section 1 are cited in the quotes).")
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
                                     "Setup, the rest of Zul'Farrak is not touched (the party is god)"))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "zf"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["ZulFarrak"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zulfarrak/",')
    L.append("]")
    L.append('dungeon = "ZulFarrak"')
    L.append("depends = [")
    for d in ["core:modules/mod-zulfarrak/", "rows:ZulFarrak", "rows:20261116160000", "trt:crates/trt/"]:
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
    needs = {"map": 209, "instanced": True, "module": "mod-zulfarrak", "exclusive_world": False, "knobs": [],
             "reload": False, "needs_two_bot": False}
    L.append("[needs]")
    for k, v in needs.items():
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
    gone = set() if os.environ.get("ZF_NO_RETIRE") else {cid for _g, cid in RETIRED}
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
# Zel'jeb's Ancient Embalming 52694 takes 90 % off every school but fire (aura 87, misc 123): his GM hits are Fireball 133's
GM_FIRE = ".damage %d 2 133"
OUTSIDE = ".go xyz -6795.6 -2890.7 8.9 1"  # map 1, areatrigger 922's exit target, 22 yd from 924's centre (SHEET 1.3)
UNBIND = ".instance unbind 209"
ENTRANCE = ".go xyz 1212.7 842.0 8.9 209"  # areatrigger 924's target, 22.4 yd from the exit 922 (outside its r 20)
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
    """A cast by a creature: the cast start, or the cast itself for an instant spell. A clause with a `max` counts the start alone
    (every line of `expect` and `any` counts, and each cast writes its start and then its result)."""
    if kw.get("mx") is not None:
        return E("start %d by %d" % (spell, entry), quote=quote, **kw)
    return E("start %d by %d" % (spell, entry), any_=["spell %d by %d" % (spell, entry)], quote=quote, **kw)


MELEE_ON = A({"melee": True}, "the player holds melee on him")
MELEE_OFF = A({"melee": False}, "the hold ends")
# a player who stands and watches an event looks at it. The runner's `face` turns One to the selected unit; a wait_for
# cannot face, so the faces sit before and between the long waits. A face sets its own camera distance: zoom_out() comes after the
# last face, right before a shot.
FACE = A({"face": "target"}, "the player turns to the unit he has selected, so the run shows the event")


def look(name, friendly=False, mx=4):
    """Select a living unit of that name and turn to it (a corpse of the name is passed over; a friendly unit is picked by name)."""
    return [pick(name, mx=mx) if friendly else pick_alive(name, mx=mx), FACE]


def look_any(mx=4):
    """Select the nearest living hostile unit (a troll of the wave) and turn to it."""
    return [pick_any(mx=mx), FACE]


def zoom_out():
    return [lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again before the shot"), w(1)]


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



def kill(name, entry, mk, dmg, wait=8, hit=None):
    """A GM kill in the spell form: the pick is waited for first (a Lua `.damage` hits the old selection), the hit is
    `.damage <dmg> 1 585` (dmg a little over the unit's health_max, the lab’s read of 2026-11-01)."""
    return [pick_alive(name), w(0.5), mark(mk),
            say((hit or GM_HIT) % dmg, "FALLBACK: the killing blow is a GM hit (spell form: One does not swing)"),
            wait_for("wire", "hp- %d 0/" % entry, wait, after=mk)]


def pull(name, entry, mk, since):
    """`since`: the step's mark. One lands at the boss with GM on; `.gm off` pulls him; the GM hit is the fallback pull."""
    return [pick_alive(name), w(0.5), mark(mk),
            say(GM_HIT % 1, "FALLBACK: the pull is a GM hit, if `.gm off` has not pulled him already"),
            wait_for("wire", LINE_ATT % entry, 8, after=since)]


def hp_to(name, pct, mk_before, mk_reached, dmg, hit=None):
    """GM hits (spell form) every 2 s until the unit is under pct %; mk_reached is the moment it is. dmg is small enough to
    land inside the HP range of the event that is read, not past it."""
    n = esc(name)
    cond = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
            "return UnitHealth('target')*100/UnitHealthMax('target') < %d" % (n, n, pct))
    return [mark(mk_before), until(cond, every=2, mx=40, mk=mk_reached, sayc=(hit or GM_HIT) % dmg,
                                   c="FALLBACK: the HP step is a GM hit (spell form), every 2 s until under %d %%" % pct)]


def new_instance(tag, hop_cmd=None, hop_why="", seen=None, seen_within=25):
    """Out of Zul'Farrak, unbound from outside, then (if hop_cmd) a new instance by the hop. Marks out<tag>, in<tag>.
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
    return [gm_pick(name), w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Zul'Farrak has no knob boss)"),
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
    return Step("Setup", text or "a new Zul'Farrak instance at the card's spot; the units that would reach One die to GM hits",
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


def add(cid, group, title, steps, est, world, header=None, rows_note=None, timeout=None, lead="One"):
    CARDS.append(Card(cid, group, title, steps, est, world, header, rows_note, timeout, lead))


# ---------------------------------------------------------------- Zul'Farrak's places, ids and shared blocks (SHEET 1.1, 1.2)
CAGE = 27093            # Troll Cage 141070 (the hop lands at it, ~1886 1297 48); lock 420 needs the Executioner's Key 8444
BLY, WEEGLI = 81555, 81553   # spawn guids; entries 7604 / 7607
WEEGLI_N, BLY_N, SEZZ_N = "Weegli Blastfuse", "Sergeant Bly", "Shadowpriest Sezz'ziz"   # the templates' names
DOOR = 27086            # the End Door 146084 (1854.53 1142.89 16.08)
GONG = 27140            # Gong of Zul'Farrak 141832 (1650.91 1171.88 10.90); lock 459 needs the Mallet of Zul'Farrak 9240
TABLET = 27094          # Tablet of Theka 142715 (1800.81 857.59 8.66)
RAZJAL_G = 2589526      # Champion Razjal the Quick (1483.08 1011.05 12.15)
TOP_AT = (1885.0, 1268.0)        # the top of the stairs, where the crew waits for the waves
BELOW_AT = (1877.5, 1199.6)      # Weegli's place below the pyramid after the waves (1877.5, 1199.6 - 1202.5, z 8.9)
BELOW_HOP = ".go xyz 1877.5 1199.6 8.9 209"
ENTRY_AT = (-6773.49, -2889.77)  # areatrigger 924's centre, map 1 (the entrance)
EXIT_AT = (1190.35, 840.59)      # areatrigger 922's centre, map 209 (the exit)
AOE = ".aoedamage 999999 100"
KEY, MALLET, FLAME_ITEM, SPIDER_GOD = 8444, 9240, 41685, 2936
WAVE = [7787, 7788, 7789, 8876, 8877]   # the wave trolls
CREW = [7604, 7605, 7606, 7608]         # Bly, Raven, Oro, Murta (Weegli 7607 throws bombs)
DOOR_YELL = "Who dares step into my domain"
GOSSIP_UP = "return GossipFrame:IsVisible() and GetGossipText() ~= nil"
SELECT_1 = "SelectGossipOption(1) return 'chosen'"
SANCTUM_YELL = "How dare you enter my sanctum!"
HOP_WHY = "the climb to the spot is not what this card tests"


def world_line(name, cls, mk="ai", alt="CreatureEventAI"):
    return E(cls, "chat", any_=[alt], after=mk, within=3, mn=1, premise=True,
             quote="%s runs the module's class (a C++ world) or its rows (a rows world): the line names the mode this run played; "
                   "neither, and the world cannot be judged" % name)


def clean_around(keep):
    """What stands within 28 yd of One (a hop's landing) dies to GM hits except the unit the card reads."""
    return kill_around(keep) + [say(".combatstop One", "FALLBACK, setup: what the hops pulled and did not kill lets go of One"), w(2),
                                clear_target(), w(0.5)]


def gossip_open(guid, mk, obj=False):
    """A click on a creature (or an object) and the wait for its gossip frame; the mark is the moment the frame is up."""
    return [click_obj(guid) if obj else click(guid), until(GOSSIP_UP, every=1, mx=6), mark(mk)]


def gossip_pair(tag, guid):
    """Open, read and close a creature's menu."""
    return gossip_open(guid, tag) + [lua(gossip_read(tag), "the options and the text of the open menu"), w(1),
                                     lua("CloseGossip() return 'closed'"), w(1)]


def pick_any(every=1, mx=12):
    """Select any living hostile unit: the player's tab (TargetNearestEnemy skips corpses and friendly units)."""
    return until("if UnitExists('target') and not UnitIsDead('target') and UnitCanAttack('player', 'target') then return true end "
                 "TargetNearestEnemy() return false", every=every, mx=mx)


def crew_setup(hop, hop_why, seen, proof_name, proof_cls, after=(), checks=(), clean="", text=None, proof_alt="CreatureEventAI"):
    """Setup at a unit of the module (Bly, Weegli, Razjal): new instance, the hop, what stands near dies, the lab proof."""
    aft = ([] if clean is None else clean_around(clean)) + lab_proof(proof_name) + list(after)
    return setup_step(hop, hop_why, seen, aft, [world_line(proof_name, proof_cls, alt=proof_alt)] + list(checks), text=text)


def bly_proof_setup(second_hop, second_why, text, clean="", after=(), checks=()):
    """The cards with no AI class of their own (graves, tablet, gong): the world proof is Bly's (setup moves: a hop to Bly and a hop
    to the card's spot), the spot's trash dies."""
    aft = lab_proof("Sergeant Bly") + [say(second_hop, "FALLBACK, setup: %s" % second_why), w(6)] + \
        ([] if clean is None else clean_around(clean)) + list(after)
    return setup_step(".go creature %d" % BLY, "into the instance at Sergeant Bly, for the world proof (%s)" % HOP_WHY, 7604, aft,
                      [world_line("Sergeant Bly", "npc_sergeant_blyAI")] + list(checks), text=text)


def door_blast(mk_open="wo"):
    """With Weegli's menu at phase 8 open: the player chooses his option (mark mk_open)."""
    return [mark(mk_open), lua(SELECT_1, "the player chooses Weegli's option: \"Will you blow up that door now?\"")]


def phase_to(n, mk, why="the pyramid's phase set by GM: the waves themselves are zf-pyramid's"):
    return [mark(mk), say(".debug instancedata 1 %d" % n, "FALLBACK: " + why), w(2)]


def blow_door_by_gm(prefix, premise_checks):
    """The door as a setup of another card: phase 8 by GM, Weegli's option, the yell, slot 3 = 3. Returns (actions, checks); every
    check is a premise (the door is zf-pyramid's and zf-bly's)."""
    acts = phase_to(8, prefix + "p") + GM_OFF + gossip_open(WEEGLI, prefix + "g") + [w(0.5)] + door_blast(prefix + "o") + look(WEEGLI_N, friendly=True) + [
        wait_for("chat", DOOR_YELL, 45, after=prefix + "o"), mark(prefix + "d"), w(2), mark(prefix + "i"),
        say(".debug instancedata 3"), w(2)]
    chk = [E(DOOR_YELL, "chat", after=prefix + "o", within=50, mn=1, premise=True,
             quote="Weegli blows the End Door and Ukorz yells (zf-pyramid's and zf-bly's mechanic, a premise here); otherwise cannot judge"),
           idat(3, prefix + "i", 3, "the End Door is broken: slot 3 = 3 (`inst:269-277`, zf-pyramid's CR6, a premise here); otherwise cannot "
                                    "judge", premise=True)]
    return acts, chk + list(premise_checks)


# the yell watcher (ar24dc's): the client's percent rounds up (i3-20261024-132016), so a push to a threshold ends on the unit's yell,
# not on a percent; trtheard(t) is true once a monster yell or say contained t since the install
WATCH_LUA = ("if not trtW then trtW = CreateFrame('Frame') trtW:RegisterEvent('CHAT_MSG_MONSTER_YELL') trtW:RegisterEvent('CHAT_MSG_MONSTER_SAY') "
             "trtW:RegisterEvent('PLAYER_ENTER_COMBAT') trtW:RegisterEvent('PLAYER_LEAVE_COMBAT') trtW:SetScript('OnEvent', function() "
             "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false else "
             "trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end "
             "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
             "function trtswing() if not trtSwing then CastSpellByName('Attack') end return tostring(trtSwing) end trtLog = '' return 'watch'")
RAZ = "Champion Razjal the Quick"


def push_to_yell(name, yell, dmg, mk, mx=15, sayc=None):
    """GM hits (spell form) once a second until the unit's yell is heard; mk is the moment the yell is heard."""
    n = esc(name)
    return until("if trtheard(%s) then return true end if UnitName('target') ~= '%s' then TargetByName('%s', true) end return false"
                 % (jstr_lua(yell), n, n), every=1, mx=mx, mk=mk, sayc=sayc or (GM_HIT % dmg),
                 c="FALLBACK: the push is a GM hit (spell form) once a second until his yell is heard (the client's percent rounds up)")


def jstr_lua(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\'") + "'"


# ---------------------------------------------------------------- small readers
def slot_read(mk, n, wait=2):
    return [mark(mk), say(".debug instancedata %d" % n), w(wait)]


def npc_info(name, mk):
    """A GM read of a unit's `.npc info` (faction, npc flags): the unit is picked by the GM, the read is said after the mark."""
    return [gm_pick(name), w(1), mark(mk), say(".npc info"), w(2), clear_target(), w(0.5)]


def near_lua(name, idx=3):
    """True when the unit is selected and within CheckInteractDistance index idx (3: 10 yd, 4: 28 yd). A pass that finds another
    target selects the unit and is false: CheckInteractDistance in the chunk of a TargetByName reads the previous frame's target
    (b306k), so the read waits for the next pass. It reads `~= nil` (the call gives 1 / nil). The selection stays."""
    n = esc(name)
    return ("local n = '%s' if UnitName('target') ~= n then TargetByName(n, true) return false end "
            "return CheckInteractDistance('target', %d) ~= nil" % (n, idx))


def gone_lua(tag, name):
    n = esc(name)
    return "ClearTarget() TargetByName('%s', true) return '%s asked'" % (n, tag)


WAVE_SEEN = ["seen %d hp" % e for e in WAVE]
WAVE_ATT = ["attack start by %d on player" % e for e in WAVE]
CREW_ATT = ["attack start by %d on player" % e for e in CREW]
# round 1 (both worlds): the trolls go at the crew ("attack start by 7787 on 7606") and the crew at the trolls ("attack start by
# 7604 on 7787"), seldom at the player: a start counts on any victim
WAVE_ANY = ["attack start by %d on " % e for e in WAVE]
CREW_ANY = ["attack start by %d on " % e for e in CREW]


def wave_seen(**kw):
    return E(WAVE_SEEN[0], any_=WAVE_SEEN[1:], **kw)


# ================================================================ zf-pyramid (PY1-PY12, CR1 at 8, CR3-CR8)
def pyramid_steps():
    setup = crew_setup(".go object %d" % CAGE, "by the cages, at the cage itself (%s)" % HOP_WHY, 7607, "Weegli Blastfuse",
                       "npc_weegli_blastfuseAI", after=slot_read("i0", 1),
                       checks=[idat(1, "i0", 0, "a new instance: the pyramid's phase is 0; otherwise cannot judge", premise=True)],
                       text="a new Zul'Farrak instance by the cages; what stands within 28 yd (the Executioner) dies to GM hits; the pyramid's phase is read")
    # --- PY1: a cage without its key
    a = GM_OFF + [mark("c0"), click_obj(CAGE, "the player clicks a cage without the Executioner's Key"), w(4),
                  mark("c4"), say(".debug instancedata 1"), w(2)]
    c = [F("go~ 14107", after="c0", within=5,
           quote="PY1: a cage without its key opens nothing (lock 420, `zf:236-249` / rows 2090001 under 230000): no cage object changes"),
         idat(1, "c4", 0, "PY1: and the pyramid's phase stays 0")]
    locked = Step("Locked", "a cage clicked without its key opens nothing and starts nothing (PY1)", a, c)
    # --- PY2-PY7: the cage with the key, Weegli's line, wave 1 at the foot, the fight at the top
    a = [say(".additem %d" % KEY, "FALLBACK: the Executioner's Key (lock 420 = item %d, the lab’s read); the card does not fight him" % KEY), w(1),
         mark("cg"), click_obj(CAGE, "the player opens the cage with the key"),
         w(7, "the key's Unlocking 10738 is a 5 s cast: the phase is read after it (round 1: read at cg+3, before the open)"),
         mark("i1"), say(".debug instancedata 1"), w(1)]
    a += npc_info("Sergeant Bly", "bf")
    a += [walk_to(*TOP_AT, c="the player follows the crew to the top of the stairs"),
          wait_for("chat", "Oh no! Here they come!", 45, after="cg"), mark("oh")]
    a += look(WEEGLI_N, friendly=True) + [w(4.5), mark("i3"), say(".debug instancedata 1"), w(2)]
    # the player at the top faces Weegli at his yell, then the first troll of the wave; the hold is 3 s shorter by what the faces and the zoom take
    a += look_any(mx=12) + [MELEE_ON, w(9)] + look_any(mx=12) + [w(1.5)] + zoom_out() + [shot("stairs"), w(4), MELEE_OFF, w(1)]
    c = [E("go~ 14107", after="cg", within=8, mn=1, quote="PY2: the cage opens after the key's 5 s Unlocking 10738 (`zf:236-249` / rows 2090001 p0)"),
         idat(1, "i1", 1, "PY2: the opened cage sets the phase to 1 (CAGES_OPEN, `zf:240`)"),
         E("Faction: 250", "chat", after="bf", within=3, mn=1, quote="PY3: the crew is freed: Bly's faction 250 (`zf:221-234` / rows 2090001 p1-p15)"),
         E("move 7604", after="cg", within=6, mn=1, quote="PY3: and walks to the top of the stairs"),
         E("Oh no! Here they come!", "chat", after="cg", within=50, mn=1, mx=1,
           quote="PY4: Weegli at the top: \"Oh no! Here they come!\" (`zf:394-397` / rows 760701, `rows:132-135`)"),
         idat(1, "i3", 3, "PY5: the phase is 3 (wave 1 at the foot, `inst:287-293` / rows 2090012)"),
         wave_seen(after="cg", within=50, mn=10,
                   quote="PY5: wave 1 stands at the foot of the pyramid: at least ten of its 23 trolls are seen (`inst:379-391` / rows 2090012 p1-p25)"),
         E(WAVE_ANY[0], any_=WAVE_ANY[1:], after="oh", within=26, mn=2,
           quote="PY6: the trolls come up the stairs in growing groups and attack (the crew or the player) (`inst:301-306`, `:414-430` / rows 2090006-2090011)"),
         E(CREW_ANY[0], any_=CREW_ANY[1:], after="oh", within=26, mn=1,
           quote="PY7: the crew fights the trolls beside the player (Weegli's assist `zf:353-366` / rows 760704)"),
         EYES("stairs", "PY12: the trolls on the stairs, the crew at the top")]
    cage = Step("Cage", "the cage is opened with the key: the crew goes to the top, Weegli calls the trolls, wave 1 stands at the foot and "
                        "comes up the stairs (PY2-PY7, PY12)", a, c)
    # --- PY8: wave 1 dead, the pause, wave 2
    a = [mark("sw1"), say(AOE, "FALLBACK: wave 1 dies to a sweep (`.aoedamage` skips the friendly crew)"), w(3), say(AOE), w(1),
         say(".combatstop One", "FALLBACK: One lets go of what the sweep did not kill"), w(1)]
    a += slot_read("i4", 1) + [w(9)] + slot_read("i5", 1) + look_any()
    c = [idat(1, "i4", 4, "PY8: wave 1 dead: the phase is 4 (`inst:297-300` / rows 2090013)"),
         wave_seen(after="sw1+8", within=8, mn=1, quote="PY8: 10 s later wave 2 stands (`inst:309-318`)"),
         idat(1, "i5", 5, "PY8: and the phase is 5")]
    wave1 = Step("Wave 1", "wave 1 is swept; the phase is 4, then wave 2 comes and the phase is 5 (PY8)", a, c)
    # --- PY9, PY10: wave 2 dead, wave 3 at once, the crew to the foot
    a = [mark("sw2"), say(AOE, "FALLBACK: wave 2 dies to one sweep (wave 3 must outlive the crew's 5 s walk)"), w(2.5)]
    a += slot_read("i6", 1) + [w(3.5)] + slot_read("i7", 1) + [w(1)] + look(SEZZ_N)
    c = [E("seen 7275 hp", after="sw2", within=5, mn=1, quote="PY9: wave 2 dead: wave 3 at once, Sezz'ziz (`inst:320-325` / rows 2090014 p0-p8)"),
         E("seen 7796 hp", after="sw2", within=5, mn=1, quote="PY9: and Nekrum"),
         idat(1, "i6", 6, "PY9: the phase is 6"),
         E("move 7604", after="sw2+4", within=5, mn=1, quote="PY10: 5 s later the crew walks to the foot of the stairs (`inst:328-341` / rows 2090014 +5)"),
         idat(1, "i7", 7, "PY10: and the phase is 7")]
    wave2 = Step("Wave 2", "wave 2 is swept: wave 3 comes at once, the crew goes to the foot of the stairs (PY9, PY10)", a, c)
    # --- PY11: wave 3 dead
    a = [mark("sw3"), say(AOE, "FALLBACK: wave 3 dies to a sweep"), w(3), say(AOE), w(1), say(".combatstop One"), w(1)]
    a += slot_read("i8", 1)
    c = [idat(1, "i8", 8, "PY11: wave 3 dead: the phase is 8 (`inst:345-356` / rows 2090015)"),
         E("move 7604", after="sw3", within=5, mn=1, quote="PY11: the crew goes to its places below")]
    wave3 = Step("Wave 3", "wave 3 is swept: the phase is 8 and the crew goes to its places below (PY11)", a, c)
    # --- CR1 at 8, CR3-CR8: Weegli's door
    a = [walk_to(*BELOW_AT, c="the player walks down to Weegli's place below the pyramid"), pick(WEEGLI_N), FACE, w(0.5),
         until(near_lua("Weegli Blastfuse"), every=8, mx=3, sayc=BELOW_HOP,
               c="FALLBACK, setup: a GM hop to Weegli's place, said only if the walk did not bring One within 10 yd of him"),
         clear_target(), w(0.5)]
    a += gossip_open(WEEGLI, "g8") + [lua(gossip_read("w8")), w(1)] + door_blast("wo")
    a += [w(0.5)] + npc_info("Weegli Blastfuse", "wf") + look(WEEGLI_N, friendly=True)
    a += [wait_for("chat", DOOR_YELL, 45, after="wo"), mark("d1"), w(3), mark("gd"), say(".gobject info %d" % DOOR), w(2)]
    a += slot_read("i9", 3) + [w(7), lua(gone_lua("q2", "Weegli Blastfuse")), w(1), mark("q2"),
                              lua("return 'q2 weegli=' .. tostring(UnitName('target'))"), w(1), clear_target(), w(1)]
    c = [E("w8 options=1 [Will you blow up that door now?] text=Thanks, ", "lua", after="g8", within=3, mn=1,
           quote="CR1: Weegli at phase 8: text 1514 \"Thanks, ...\" and one option (`zf:495-513` / rows 760700)"),
         E("Ok, here I go!", "chat", after="wo", within=3, mn=1, quote="CR3: Weegli turns friendly and runs to the door: \"Ok, here I go!\" (`zf:447-458` / rows 760701 -> 2090002)"),
         E("Faction: 35", "chat", after="wf", within=3, mn=1, quote="CR3: and is faction 35"),
         E("go+ 144065", after="wo", within=30, mn=1, quote="CR4: he plants the Explosive Charge 144065 (`zf:410-416` / rows 760711)"),
         E("GO State: 2", "chat", after="gd", within=3, mn=1,
           quote="CR5: the End Door is open: state 2 on both worlds (C++ `DoUseDoorOrButton(door, 0, true)`, `zf:419-424`; rows 760712 cmd 80 state 2; D11)"),
         idat(3, "i9", 3, "CR6: the door is saved: slot 3 = 3 (`inst:269-277` / rows 760712 p2)"),
         E(DOOR_YELL, "chat", after="wo", within=50, mn=1, mx=1, quote="CR7: Ukorz yells \"Who dares step into my domain!\" (`zf:431-432` / rows 760712 p3)"),
         E("q2 weegli=nil", "lua", after="q2", within=3, mn=1, quote="CR8: Weegli runs off and despawns (`zf:433-436`, `:471-480` / rows 760712 p4, 760713)")]
    door = Step("Door", "Weegli's menu at phase 8, his option: he runs to the door, plants the charge, the door opens, Ukorz yells, Weegli is gone (CR1, CR3-CR8)", a, c)
    return finish(setup, [locked, cage, wave1, wave2, wave3, door])


add("zf-pyramid", "Pyramid", "Zul'Farrak: the cage, the three waves of trolls, Weegli's door (PY1-PY12, CR1, CR3-CR8)", pyramid_steps(), 420, "both",
    header=["The pyramid is the whole event: a cage without the key (PY1), the cage with it (PY2-PY4), wave 1 at the foot and up the stairs "
            "(PY5-PY7), the three waves swept by `.aoedamage` one after the other (PY8-PY11), then Weegli's menu at phase 8 and his door run (CR1, CR3-CR8). "
            "The phase is read in slot 1 (C++ slots 1, 3, 4 only).",
            "DEPARTURE from SHEET 5.1: the hop is `.go object` at the cage (proven by ar24) instead of a `.go xyz` by the cages; the hold at the top and "
            "PY5-PY7 live in the Cage step because a window cannot span steps; the door read (`.gobject info`) is made from where One stands "
            "(it reads by guid), so no door hop. The End Door reads `GO State: 2` (D11); no card clicks the door after the event.",
            "No click on the End Door after the event: on a rows world a click closes it, the C++ ignores it.",
            "CR16 (Weegli's Bomb 8858) is not read: the spell's range is 5-30 yd (SpellRange 54) and Weegli fights his victim in melee, so neither "
            "world casts it in the hold at the top (round 1, SHEET 9.2)."],
    timeout=600)


# ================================================================ zf-bly (CR1, CR2, CR5-CR7, CR9-CR15, CR19)
def bly_steps():
    setup = crew_setup(".go creature %d" % BLY, "at Sergeant Bly (%s)" % HOP_WHY, 7604, "Sergeant Bly", "npc_sergeant_blyAI", clean="",
                       text="a new Zul'Farrak instance at Bly's cage; what stands within 28 yd dies to GM hits")
    # --- the menus by phase
    a = list(GM_OFF)
    for n in (0, 1, 8):
        if n:
            a += phase_to(n, "p%d" % n)
        a += gossip_pair("w%d" % n, WEEGLI) + gossip_pair("b%d" % n, BLY)
    c = [E("w0 options=0  text=Help! If you get me out of here", "lua", after="w0", within=10, mn=1,
           quote="CR1: Weegli at phase 0: text 1511, no option (`zf:495-513` / rows 760700)"),
         E("b0 options=0  text=Help! My band and I have been captured", "lua", after="b0", within=10, mn=1,
           quote="CR2: Bly at phase 0: text 1515, no option (`zf:182-198` / rows 760400)"),
         E("w1 options=0  text=We have to kill more trolls!", "lua", after="w1", within=10, mn=1, quote="CR1: Weegli at phase 1: text 1513, no option"),
         E("b1 options=0  text=We don't have time to talk!", "lua", after="b1", within=10, mn=1, quote="CR2: Bly at phase 1: text 1516, no option"),
         E("w8 options=1 [Will you blow up that door now?] text=Thanks, ", "lua", after="w8", within=10, mn=1,
           quote="CR1: Weegli at phase 8: text 1514 and the option \"Will you blow up that door now?\""),
         E("b8 options=1 [That's it! I'm tired of helping you out.", "lua", after="b8", within=10, mn=1,
           quote="CR2: Bly at phase 8: the option \"That's it! I'm tired of helping you out. ...\" (1517)"),
         E("text=Thanks a lot, ", "lua", after="b8", within=10, mn=1, quote="CR2: and his text \"Thanks a lot, ...\"")]
    menus = Step("Menus", "Weegli's and Bly's menus at phase 0, 1 and 8: the texts by phase, the option only at 8 (CR1, CR2)", a, c)
    # --- the betrayal
    # round 1 (both worlds): Bly's AttackStart at bo+10 put no threat on him and dropped 50 ms later ("attack stop by 7604"), the hold
    # had never swung (he was friendly when it began), so he stood hostile with no victim and never cast; One now hits him once he
    # is hostile and swings, as a player who is betrayed would
    a = [lua(WATCH_LUA, "the swing state (ar24dc's watcher)")]
    a += gossip_open(BLY, "bg") + [w(0.5), mark("bo"), lua(SELECT_1, "the player chooses Bly's option: \"That's it! I'm tired of helping you out. ...\"")] + look(BLY_N, friendly=True) + [
        w(8.5), pick(BLY_N), MELEE_ON,
        until("if UnitName('target') ~= 'Sergeant Bly' then TargetByName('Sergeant Bly', true) return false end return UnitIsEnemy('player', 'target') and true or false",
              every=0.5, mx=8, mk="bh"),
        until("if UnitName('target') ~= 'Sergeant Bly' then TargetByName('Sergeant Bly', true) return false end trtswing() return true", every=0.5, mx=4),
        say(".damage 1", "FALLBACK: the hit that starts the swing (benilla) and puts One on Bly's threat list"), w(1),
        until("return trtSwing == true", every=1, mx=4, mk="bs"), w(1.5), pick(BLY_N), FACE] + zoom_out() + [shot("betrayal")]
    a += [gm_pick("Sergeant Bly"), w(1), mark("bf"), say(".npc info"), w(2), clear_target(), w(0.5), pick("Sergeant Bly"), w(18),
          wait_for("chat", DOOR_YELL, 20, after="bo"), mark("d1"), MELEE_OFF, w(1)]
    c = [E("How dare you say that to me", "chat", after="bo", within=3, mn=1, quote="CR9: Bly at once: \"What? How dare you say that to me?!?\" (`zf:100-104` / rows 760401 +0)"),
         E("After all we've been through", "chat", after="bo+4", within=3, mn=1, quote="CR10: 5 s later: \"After all we've been through? ...\" (`zf:106-108` / rows 760401 +5)"),
         E(LINE_ATT % 7604, after="bo+9", within=5, mn=1, quote="CR11: 10 s later Bly attacks the chooser (`zf:110-114` / rows 760401 +10)"),
         E("Faction: 14", "chat", after="bf", within=3, mn=1, quote="CR11: and is hostile, faction 14"),
         E("I'm out of here!", "chat", after="bo+9", within=4, mn=1, quote="CR12: Weegli: \"I'm out of here!\" (`zf:116-120` / rows 760401 +10 p2-p3)"),
         E(CREW_ATT[1], any_=CREW_ATT[2:], after="bo+9", within=7, mn=2,
           quote="CR13: Raven, Oro and Murta turn hostile (`zf:122-124` / rows 760401 +10 p4-p6)"),
         EC(11972, 7604, "CR14: Bly's Shield Bash 11972 (`zf:126-134` / rows 760401, 760402): 5 s after he has a victim, then every 15 s",
            after="bo+12", within=18, mn=1),
         E("start 11974 by 7608", any_=["spell 11974 by 7608"], after="bo", anchor=LINE_ATT % 7608, plus=0, within=4, mn=1,
           quote="CR15: Murta's Power Word: Shield 11974 at his aggro (base 760801)"),
         E(DOOR_YELL, "chat", after="bo", within=50, mn=1, mx=1, quote="CR7: Ukorz yells \"Who dares step into my domain!\" (`zf:431-432` / rows 760712 p3)"),
         EYES("betrayal", "CR19: Bly and the crew fighting the player")]
    bet = Step("Betrayal", "Bly's option at phase 8: two lines, then he turns on the player, the crew with him, Weegli leaves for the door (CR7, CR9-CR15, CR19)", a, c)
    # --- the door
    a = [mark("dr"), say(".gobject info %d" % DOOR), w(2)] + slot_read("i3", 3)
    c = [E("GO State: 2", "chat", after="dr", within=3, mn=1,
           quote="CR5: the End Door is open: state 2 on both worlds (C++ `DoUseDoorOrButton(door, 0, true)`; rows 760712 cmd 80 state 2; D11)"),
         idat(3, "i3", 3, "CR6: the door is saved: slot 3 = 3 (`inst:269-277` / rows 760712 p2)")]
    door = Step("Door", "Weegli's door run came without his option: the End Door is open and saved (CR5, CR6)", a, c)
    return finish(setup, [menus, bet, door])


add("zf-bly", "Pyramid", "Zul'Farrak: Bly's menus and betrayal, the crew turns, Weegli blows the door anyway (CR1, CR2, CR5-CR7, CR9-CR15, CR19)", bly_steps(), 200, "both",
    header=["The phases 1 and 8 are set by `.debug instancedata 1 N` (the card's only slot write, FALLBACK: the waves are zf-pyramid's). The betrayal "
            "step holds the fight with Bly in melee (the player fights back as one would) and reads CR7 (Ukorz's yell) there because a window cannot span steps.",
            "CR15 anchors on Murta's first attack start: if Murta never attacks the player the clause cannot be judged."],
    timeout=360)


# ================================================================ zf-reload (L1-L3, L6)
RELOAD_UNLOAD_DELAY_MS = 20000
RELOAD_WAIT = 30
RELOAD_CONF = ("NEEDS `Instance.UnloadDelay <= %d` in the world's mangosd.conf (release default 1800000; i2 and i3 have 20000, i1, w1 and w2 have "
               "1800000, SHEET 6): a lab conf value set by the lab, never in a release conf. One leaves the bound instance, waits %d s outside and enters "
               "again; the empty map has unloaded and the entry builds a new map from the save. If the map did not unload, the load marker (a summoned "
               "Rabbit, never saved) is still there and the control step makes the card \"cannot judge: Instance.UnloadDelay too long on this world\", "
               "never red." % (RELOAD_UNLOAD_DELAY_MS, RELOAD_WAIT))
MARKER_LUA = ("TargetByName('Rabbit', true) local r = UnitName('target') ClearTarget() if r == 'Rabbit' then return 'marker=present' end "
              "return 'marker=none'")
MAP_LUA = "if IsInInstance() then return '%s map=' .. tostring(GetRealZoneText()) end return '%s map=outside'"


def reload_steps():
    a, c0 = new_instance("")
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on"), w(1)] + a + [
        walk_to(*ENTRY_AT, c="a player's walk into areatrigger 924 (the entrance): into a new instance"),
        until("return IsInInstance()", every=1, mx=20, mk="ent"),
        until("return IsInInstance()", every=8, mx=3, sayc=ENTRANCE,
              c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
        w(4), mark("m1"), lua(MAP_LUA % ("m1", "m1"), "where One is after the entrance"), w(1),
        mark("mk"), say(".npc summon 721", "FALLBACK, setup: a Rabbit (entry 721) as the load marker: a summon is not saved"),
        w(3), lua(MARKER_LUA), w(1)]
    acts += [say(".go creature %d" % BLY, "FALLBACK, setup: Sergeant Bly, for the world proof (the climb is not what this card tests)"), w(6)] + lab_proof("Sergeant Bly")
    chk = c0 + [E("m1 map=Zul'Farrak", "lua", after="m1", within=4, mn=1, premise=True,
                  quote="the walk into areatrigger 924 lands in Zul'Farrak; otherwise cannot judge (a guess on the read: the client has no map id, the zone name is read)"),
                E("marker=present", "lua", after="mk", within=8, mn=1, premise=True, quote="the Rabbit stands before the unload; otherwise cannot judge"),
                world_line("Sergeant Bly", "npc_sergeant_blyAI")]
    setup = Step("Setup", "a new instance through areatrigger 924; a Rabbit marks the map; the module's unit is proven", acts, chk, control=True)
    # --- the door by Weegli (slot 3 = 3 is a premise here)
    d_acts, d_chk = blow_door_by_gm("r", [])
    door = Step("Door", "the pyramid's phase set by GM, Weegli's option: the End Door is broken and saved (a premise of the load)", d_acts, d_chk)
    # --- out, in
    a = [say(ENTRANCE, "FALLBACK, setup: beside the exit inside the same instance; the way out is a player's"), w(4)] + GM_OFF + [
        walk_to(*EXIT_AT, c="a player's walk into areatrigger 922 (the exit): out to map 1, still bound"),
        until("return not IsInInstance()", every=1, mx=20, mk="out2"),
        until("return not IsInInstance()", every=8, mx=3, sayc=OUTSIDE,
              c="FALLBACK, setup: a GM port out, said only if the walk did not take One through the exit"),
        mark("m2"), lua(MAP_LUA % ("m2", "m2"), "where One is after the exit"), w(1),
        w(RELOAD_WAIT, "outside, the instance empty: Instance.UnloadDelay (<= %d ms on this world) runs out and the map unloads" % RELOAD_UNLOAD_DELAY_MS)]
    c = [E("m2 map=outside", "lua", after="m2", within=4, mn=1, quote="the walk into areatrigger 922 takes One out; the instance stays bound")]
    out = Step("Out", "One walks out through the exit, still bound, and waits outside while the empty map unloads", a, c)
    a = [mark("re0"), walk_to(*ENTRY_AT, c="a player's walk into areatrigger 924 (the entrance): back into the bound instance"),
         until("return IsInInstance()", every=1, mx=20, mk="re"),
         until("return IsInInstance()", every=8, mx=3, sayc=ENTRANCE,
               c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
         lua("if IsInInstance() then return 'zf-reload: inside' end return 'zf-reload: outside'", "where One is: the control step reads it"),
         w(10), mark("m3"), lua(MAP_LUA % ("m3", "m3"), "where One is after the entrance"), w(1)]
    c = [E("m3 map=Zul'Farrak", "lua", after="m3", within=4, mn=1, quote="the walk back through areatrigger 924 lands in Zul'Farrak")]
    inn = Step("In", "One walks back in through the entrance: a new map loads the save", a, c)
    # --- the reads (the door is read by its guid, from where One stands)
    a = slot_read("ra", 3) + slot_read("rb", 1) + [mark("rc"), say(".gobject info %d" % DOOR), w(2)]
    c = [idat(3, "ra", 3, "L1: slot 3 = 3 survives a load (`Load`, `inst:437-456`; rows slot 3 flags 0, SHEET 1.12)"),
         idat(1, "rb", 0, "L3: the pyramid's phase is back to 0 (a member, rows flags 4)"),
         E("GO State: 2", "chat", after="rc", within=3, mn=1,
           quote="L2: the broken End Door comes open (`inst:197-207` `DoUseDoorOrButton`, state 2; rows `gameobject_spawn_state` 27086 state 2 under 532003; D11)")]
    reads = Step("Reads", "after the load: slot 3 is 3, the phase is 0, the End Door is open (L1-L3)", a, c)
    ctl = Step("The load (control)", "the map One entered after the wait is a new one, built from the save (the Rabbit marker is gone); "
                                     "otherwise Instance.UnloadDelay is too long on this world and the card cannot judge", [
        mark("sc"), lua(MARKER_LUA), w(1)], [
        state(E("zf-reload: inside", "lua", after="re0", within=120, mn=1,
                quote="One is back inside the bound instance after the walk into the entrance (or its marked GM port); otherwise nothing after the load was read and the card cannot judge")),
        state(E("marker=none", "lua", after="sc", within=10, mn=1,
                quote="the Rabbit is gone: the map One entered is a new one, built from the save (L6). Still there: the map did not unload in the %d s outside, "
                      "Instance.UnloadDelay too long on this world (the card needs <= %d ms); the card cannot judge" % (RELOAD_WAIT, RELOAD_UNLOAD_DELAY_MS)))],
        control=True)
    return finish(setup, [door, out, inn, reads]) + [ctl]


add("zf-reload", "_dungeon", "Zul'Farrak: the state after a load, the End Door still open, the phase back to 0 (L1-L3, L6)", reload_steps(), 240, "both",
    header=[RELOAD_CONF, "Runs on i2 and i3 only (Instance.UnloadDelay 20000). DEPARTURE from SHEET 5.1: the way out starts at ENTRANCE (22.4 yd from areatrigger 922's centre, "
                         "outside its radius), not at a hop beside the exit; the door is read in place."],
    timeout=720)


# ================================================================ zf-gahzrilla (GZ1-GZ5, GZ7)
def gahz_steps():
    setup = bly_proof_setup(".go object %d" % GONG, "at the gong (the walk from the entrance is not what this card tests)",
                            "a new Zul'Farrak instance; the module's unit is proven at Bly, then One is put at the gong")
    # a lab seed may carry the mallet already (the lab notes: slot 4 had item 9240 in bag 0): it goes first, else the click rings the gong and `.additem` below is refused
    a = GM_OFF + [say(".additem %d -1" % MALLET, "FALLBACK, setup: the character carries no mallet, whatever the lab seed holds"), w(1),
                  mark("g0"), click_obj(GONG, "the player clicks the gong without the Mallet"), w(6)]
    c = [F("seen 7273", after="g0", within=6, quote="GZ1: the gong needs the Mallet of Zul'Farrak (lock 459): no Gahz'rilla comes")]
    nom = Step("No mallet", "the gong clicked without the mallet summons nothing (GZ1)", a, c)
    a = [say(".additem %d" % MALLET, "FALLBACK: the Mallet of Zul'Farrak (lock 459 = item %d, the lab’s read), a quest item" % MALLET), w(1),
         mark("g1"), click_obj(GONG, "the player rings the gong with the mallet"), w(1.5)] + look("Gahz'rilla") + [w(0.5)] + zoom_out() + [shot("gahzrilla"), w(3),
         mark("g2"), use_obj(GONG, "the second ring: a use, not a second click"), w(11),
         say(".gm on", "FALLBACK, setup: to the fight"), w(1),
         say(".go xyz 1701.5 1223 9 209", "FALLBACK, setup: beside the spot he walks to (proven, ar24 a37)"), w(4)]
    c = [E("seen 7273", after="g1+1", within=5, mn=1, quote="GZ2: a ring with the mallet summons Gahz'rilla 2 s later (base `event_scripts` 2488)"),
         E("move 7273", after="g1+2", within=8, mn=1, quote="GZ3: he walks out of the water (base 2090101 / spell 33007 / event 2489)"),
         F("SCRIPT_COMMAND_MOVE_TO (script id 2489)", "console", after="s2", quote="GZ3: and event 2489 raises no MOVE_TO console error"),
         E("seen 7273", after="g1", within=28, mx=1, quote="GZ4: a second ring brings no second Gahz'rilla (C++ `DisappearAndDie`, `inst:188-193`; rows 727311); "
                                                       "a guess on whether a vanished one reaches the client as `seen`"),
         F(LINE_ATT % 7273, after="g2", within=10, quote="GZ4: and none fights"),
         EYES("gahzrilla", "GZ7: Gahz'rilla rises from the pool")]
    gong = Step("Gong", "the gong rung with the mallet summons Gahz'rilla, he walks out of the water; a second ring brings no second one (GZ2-GZ4, GZ7)", a, c)
    a = GM_OFF + pull("Gahz'rilla", 7273, "pg", "s3") + [MELEE_ON, w(25), MELEE_OFF] + kill("Gahz'rilla", 7273, "gd", 35300) + [w(1)]
    s5 = ["start 11836 by 7273", "spell 11836 by 7273", "start 11902 by 7273", "spell 11902 by 7273", "start 11131 by 7273", "spell 11131 by 7273"]
    c = [E(LINE_ATT % 7273, after="s3", within=14, mn=1, premise=True, quote="Gahz'rilla fights One (the pull); otherwise cannot judge"),
         E(s5[0], any_=s5[1:], after="pg", within=25, mn=2, quote="GZ5: his spells: Freeze Solid 11836, Gahz'rilla Slam 11902, Icicle 11131 (list 72730)")]
    fight = Step("Fight", "Gahz'rilla is pulled and fought for 25 s; his spells are read, then the kill (GZ5)", a, c)
    return finish(setup, [nom, gong, fight])


add("zf-gahzrilla", "Gahzrilla", "Zul'Farrak: the gong, Gahz'rilla rises and walks out, a second ring, his spells (GZ1-GZ5, GZ7)", gahz_steps(), 200, "both",
    header=["The gong's event is base `event_scripts` 2488 on both worlds; the mode shows in the second ring (C++ `DisappearAndDie`, rows 727311 despawn). "
            "DEPARTURE from SHEET 5.1: the first and the second ring are one step (the second must be a `use`, a second click would double-click a used object) and the hop to the fight "
            "ends it.",
            "GZ4's `seen 7273 mx 1` is a guess (section 7): if the C++ run shows `seen 7273` twice the clause becomes the forbid alone."],
    timeout=360)


# ================================================================ zf-zumrah (ZM1-ZM12, ZM15)
ZUM = "Witch Doctor Zum'rah"
WARD = "Ward of Zum'rah"


def pull_nowait(name, mk):
    """A pull for a unit that may already be fighting: pick, mark, one GM hit (spell form); nothing is waited for."""
    return [pick_alive(name), w(0.5), mark(mk), say(GM_HIT % 1, "FALLBACK: the pull is a GM hit (spell form)"), w(1)]


def ward_proof(mk="aw"):
    """The lab proof at the ward: a premise accepts the module's class or TotemAI. Called with MELEE_OFF in force: the ward has 6 HP."""
    return [gm_pick(WARD), w(1), mark(mk), say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def zumrah_steps():
    # FD2: z 11.6 was 2.72 yd over the terrain 8.88 there; the hop is on the floor (_common/floor.py)
    setup = setup_step(FLOOR.go(209, 1880.0, 1016.0, 9.0, "32 yd from Zum'rah"), "32 yd from Zum'rah, outside areatrigger 962's radius and his 30 yd (%s)" % HOP_WHY, 7271,
                       clean_around(ZUM) + lab_proof(ZUM),
                       text="a new Zul'Farrak instance 32 yd from Zum'rah; what stands near One dies to GM hits")
    # --- ZM1, ZM2: the sanctum
    a = npc_info(ZUM, "z1") + slot_read("z4", 4) + GM_OFF + [
        walk_to(1897.5, 1015.1, c="the player walks to the edge of the sanctum (outside areatrigger 962, r 10 at 1909.27)"), mark("at"),
        walk_to(1900.5, 1015.1, c="and one step into it (not deeper: his aggro radius)"), w(1.5), mark("a4"), say(".debug instancedata 4"), w(2)]
    a += npc_info(ZUM, "zf")
    c = [E("Faction: 35", "chat", after="z1", within=3, mn=1, quote="ZM1: Zum'rah stands friendly at spawn: faction 35 (template)"),
         idat(4, "z4", 0, "ZM1: and slot 4 is 0"),
         E(SANCTUM_YELL, "chat", after="at", within=4, mn=1, quote="ZM2: One steps into the sanctum: \"How dare you enter my sanctum!\" (`zf:589-595` / rows 2090005 under 209021, flags 0)"),
         idat(4, "a4", 1, "ZM2: slot 4 = 1 (`zf:589-595` / rows 2090005)"),
         E("Faction: 37", "chat", after="zf", within=3, mn=1, quote="ZM2: and he turns: faction 37")]
    sanc = Step("Sanctum", "Zum'rah friendly at spawn; One steps into his sanctum: he turns and says so (ZM1, ZM2)", a, c)
    # --- ZM3
    a = [walk_to(1894.3, 1015.1, c="the player walks out of the sanctum"), w(1), mark("at2"),
         walk_to(1900.5, 1015.1, c="and in again"), w(2), mark("gp"), say(".gps", GPS), w(2)]
    c = [F(SANCTUM_YELL, "chat", after="at2", within=6, quote="ZM3: a second step in says nothing more (the faction check `zf:589`; rows: the first step of 2090005 is TERMINATE_CONDITION 32 under 309321, IS_HOSTILE_TO, with Zum'rah as the target, so the script ends while he is hostile to the player)")]
    again = Step("Again", "One steps out of the sanctum and in again: he says nothing more (ZM3)", a, c)
    # --- ZM4-ZM10, ZM15: the fight and the ward
    a = [mark("zw"), walk_to(1909.0, 1016.0, c="the player walks up to Zum'rah")] + pull_nowait(ZUM, "zp") + [MELEE_ON,
         wait_for("wire", "seen 7785", 34, after="zp"), mark("wd"), MELEE_OFF] + ward_proof("aw") + [
         pick_alive(ZUM), MELEE_ON, w(5.5), shot("ward"), w(4), MELEE_OFF, w(1)]
    c = [E("Witch Doctor Zum'rah yells:", "chat", after="zw", within=16, mn=1, quote="ZM4: his aggro yell, in Zandali (base 727101), from the walk up to him on"),
         E("seen 7286 hp", any_=["seen 7276 hp"], after="zp", within=8, mn=1,
           quote="ZM5: Awaken Zul'Farrak Zombie 10731 (base 727103 under 125, 1-5 s) wakes the dead at once: 10731 is hidden (attributes 0x80), so its "
                 "work is read; the line \"Come to me, my children!\" is 727103's 30 % START_SCRIPT 10747 and not read (round 1)"),
         E("seen 7286 hp", any_=["seen 7276 hp"], after="zp", within=25, mn=1,
           quote="ZM6: the risen zombies and dead heroes (base 728601 / 727601 under 298); a guess on what 10731 does (SHEET 7)"),
         EC(11086, 7271, "ZM7: his Ward of Zum'rah 11086 (list 72710)", after="zp+6", within=28, mn=1),
         E("seen 7785 hp", after="zp", within=36, mn=1, quote="ZM7: and the ward stands"),
         E("ward_zumrahAI", "chat", any_=["TotemAI"], after="aw", within=3, mn=1, premise=True,
           quote="ZM8: the ward runs the module's class `ward_zumrahAI` (a C++ world) or `TotemAI` plus the rows aura (a rows world); neither, and the world cannot be judged"),
         E("seen 7786 hp", after="wd", within=16, mn=2, quote="ZM9: the ward raises a Zombie Skeleton every 5 s (C++ `tw:20-50`; rows aura 11087, first at about +6 s; D14)"),
         E("start 12739 by 7271", any_=["start 15245 by 7271", "spell 12739 by 7271", "spell 15245 by 7271"], after="zp", within=30, mn=1,
           quote="ZM10: his spells: Shadow Bolt 12739, Shadow Bolt Volley 15245 (list 72710)"),
         EYES("ward", "ZM15: skeletons pouring out of the ward")]
    fight = Step("Fight", "Zum'rah is pulled: his yells, the ward, the risen dead; the ward raises skeletons (ZM4-ZM10, ZM15)", a, c)
    # --- ZM11: death
    a = kill(ZUM, 7271, "zd", 20100) + [w(1)] + slot_read("zi", 4)
    c = [idat(4, "zi", 3, "ZM11: his death sets slot 4 = 3 (base 727104 -> C++ `SetData`, rows 727104 -> the store)")]
    death = Step("Death", "Zum'rah dies to a GM hit: slot 4 = 3 (ZM11)", a, c)
    # --- ZM12: after
    a = [walk_to(1892.0, 1015.1, c="the player walks out of the sanctum"), w(1), mark("at3"),
         walk_to(1902.0, 1015.1, c="and in again"), w(2), mark("gq"), say(".gps", GPS), w(2)]
    c = [F(SANCTUM_YELL, "chat", after="at3", within=6, quote="ZM12: after his death the sanctum says nothing (the alive check `zf:584-586`; rows: trigger 962 runs 2090005 under 209021, NEARBY_CREATURE 7271 within 30, alive only, with flags 0)")]
    after = Step("After", "Zum'rah dead: One steps out and in, the sanctum says nothing (ZM12)", a, c)
    return finish(setup, [sanc, again, fight, death, after])


add("zf-zumrah", "Zumrah", "Zul'Farrak: Zum'rah's sanctum, his fight, the ward and the skeletons, his death (ZM1-ZM12, ZM15)", zumrah_steps(), 240, "both",
    header=["DEPARTURE from SHEET 5.1: the ZM1 reads (faction 35, slot 4 = 0) are in the Sanctum step, not the control Setup (a window cannot span steps); One walks to "
            "(1900.5, 1015.1), not (1907.0, 1015.0), at areatrigger 962 (r 10 at 1909.27) so that he is not deep in his aggro radius; the pull has no `wait_for` on his "
            "attack start (he may already be fighting).",
            "ZM4's yell is read from the walk up to him (mark zw) for 16 s: his template's IMMUNE_TO_PLAYER (unit_flags 33088) keeps him from pulling One, 727101 lifts "
            "it at his aggro, so the GM hit is the pull; the window holds an aggro on the walk too. GUESSES: ZM6 (what 10731 raises) is a guess, SHEET 7; ZM9's mn 2 in 16 s is inside a45's mn 3 in 22 s."],
    timeout=420)


# ================================================================ zf-graves (GV1-GV3)
GRAVES = [(27101, 1876.14, 976.482), (27110, 1888.64, 977.75), (27112, 1890.27, 970.862), (27107, 1897.08, 980.836),
          (27109, 1897.98, 985.276), (27127, 1869.28, 1020.08), (27122, 1863.41, 1044.78), (27136, 1866.33, 1049.64),
          (27116, 1836.74, 1029.36)]


def graves_steps():
    setup = bly_proof_setup(".go xyz 1880.0 976.5 9.0 209", "by the first grave (the walk from the entrance is not what this card tests)",
                            "a new Zul'Farrak instance; the module's unit is proven at Bly, then One is put by the graves", clean="")
    a = list(GM_OFF)
    c = []
    for i, (g, x, y) in enumerate(GRAVES, 1):
        a += [walk_to(x + 1.5, y, c="the player walks up to the grave %d" % g), w(0.5), mark("o%d" % i), click_obj(g, "the player opens the grave"), w(6),
              mark("l%d" % i), lua("return 'o%d loot=' .. (LootFrame:IsVisible() and 1 or 0)" % i), w(0.5), lua("CloseLoot() return 'closed'"), w(0.5)]
        a += kill_around("", ticks=8)
        c.append(E("o%d loot=1" % i, "lua", after="l%d" % i, within=3, mn=1, quote="GV1: grave %d opens to a loot (lock 1539, loot 8367)" % g))
    c += [E("seen 7286 hp", any_=["seen 7276 hp"], after="o1", within=250, mn=3,
            quote="GV2: openings raise a Zombie or a Dead Hero about three times in four: at least 3 of 9 (`zf:548-554` / rows 2090003, 2090004; D6); a guess that no "
                  "other zombie of the area is counted"),
          E("melee by 7286 on player", any_=["melee by 7276 on player", "target 7286 -> player", "target 7276 -> player",
                                              "attack start by 7286 on player", "attack start by 7276 on player"], after="o1", within=250, mn=1,
            quote="GV3: a raised one attacks the opener (base hostile, aggro): it comes up already in the fight, so its target and swings are read, "
                  "no attack start (round 1)")]
    gr = Step("Nine graves", "the nine Shallow Graves in tour order: each opens to a loot and raises a Zombie or a Dead Hero about three times in four (GV1-GV3)", a, c)
    return finish(setup, [gr])


add("zf-graves", "Zumrah", "Zul'Farrak: the nine Shallow Graves, their loot and the dead they raise (GV1-GV3)", graves_steps(), 200, "both",
    header=["Every grave is reached outside areatrigger 962 (Zum'rah stays friendly); what a grave raises dies to GM hits before the next walk. GV2's `mn 3` of 9 fails "
            "by chance at 0.2 % on a 74 % draw; the count may include a zombie that was not raised by a grave (a guess)."],
    timeout=360)


# ================================================================ zf-tablet (TK1-TK3)
QLOG = ("for i = 1, GetNumQuestLogEntries() do local t, l, tag, h, c, done = GetQuestLogTitle(i) if t == 'The Spider God' then "
        "return '%s qlog done=' .. tostring(done) end end return '%s qlog absent'")
TABLET_LUA = ("return '%s text=' .. string.sub(tostring(GetGossipText()), 1, 15) .. ' quests=' .. "
              "((table.getn({ GetGossipActiveQuests() }) + table.getn({ GetGossipAvailableQuests() })) / 2)")


def tablet_steps():
    setup = bly_proof_setup(".go object %d" % TABLET, "at the tablet", "a new Zul'Farrak instance; the module's unit is proven at Bly, then One is put at the tablet", clean="")
    a = GM_OFF + [say(".quest remove %d" % SPIDER_GOD, "FALLBACK, setup: the quest is not in the log"), w(2),
                  mark("q0"), lua(QLOG % ("q0", "q0")), w(1)]
    # round 1 (both worlds): the click without the quest aborted, "no service on gameobject 27094": the tablet (142715, type 2) has
    # flags 4 (interact condition) and ActivateToQuest gives no activate dyn flag without 2936, so a player's cursor stays the
    # plain pointer -- the tablet cannot be used without the quest, and no card click can say so; TK1 is read in the Quest step
    c = [E("q0 qlog absent", "lua", after="q0", within=3, mn=1, quote="TK3: without the quest nothing is credited: it is not in the log")]
    noq = Step("No quest", "without the quest: The Spider God is not in the log, nothing credited (TK3)", a, c)
    a = [say(".quest add %d" % SPIDER_GOD, "FALLBACK: The Spider God is Master Gadrin's (Horde); the chain is not what the card tests"), w(2),
         mark("t1"), click_obj(TABLET, "the player uses the tablet with the quest in the log"),
         until("return GossipFrame:IsVisible()", every=1, mx=8, mk="tb1"), lua(TABLET_LUA % "t1"), w(1), lua("CloseGossip() return 'closed'"), w(2),
         mark("qa"), lua(QLOG % ("qa", "qa")), w(1)]
    c = [E("t1 text=Eraka no Kimbul quests=0", "lua", after="t1", within=12, mn=1,
           quote="TK1: the tablet shows its text and no quest (`tw:16` / gossip menu 1053 -> 1653, the option gated)"),
         E("qa qlog done=1", "lua", after="qa", within=3, mn=1, quote="TK2: with the quest in the log the tablet completes its objective (`tw:12-13` / rows 2091501 under 209081)")]
    q = Step("Quest", "the tablet used with The Spider God in the log: its text, no quest in the window, the objective is done (TK1, TK2)", a, c)
    return finish(setup, [noq, q])


add("zf-tablet", "Theka", "Zul'Farrak: the Tablet of Theka, with and without The Spider God (TK1-TK3)", tablet_steps(), 80, "both", timeout=160, lead="Orko",
    header=["The Spider God (2936) is a Horde quest (Master Gadrin, Darkspear), so the card plays Orko, the level 60 Orc Warrior (Horde, alone, no bots); "
            "his race can take it, so the quest is added by a GM command as before."])


# ================================================================ zf-velratha (VE1, VE2)
def velratha_steps():
    nm = "Hydromancer Velratha"
    after = clean_around(nm) + lab_proof(nm)
    setup = setup_step(".go creature 81570", "into the instance at %s (%s)" % (nm, HOP_WHY), 7795, after,
                       text="a new Zul'Farrak instance at %s; what stands within 28 yd of her dies to GM hits" % nm)
    a = GM_OFF + pull(nm, 7795, "p", "s1") + [wait_for("wire", "seen 7785", 30, after="p"), mark("wd")] + ward_proof("aw") + [
        pick_alive(nm), FACE, w(10)] + kill(nm, 7795, "d", 5100) + [w(1)]
    c = [E(LINE_ATT % 7795, after="s1", within=14, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm),
         EC(11086, 7795, "VE1: she casts her Ward of Zum'rah 11086 (list 77950)", after="p", within=30, mn=1),
         E("seen 7785 hp", after="p", within=30, mn=1, quote="VE1: and the ward stands"),
         E("ward_zumrahAI", "chat", any_=["TotemAI"], after="aw", within=3, mn=1, premise=True,
           quote="VE2: the ward runs the module's class `ward_zumrahAI` (a C++ world) or `TotemAI` plus the rows aura 11087 (list 77950 `scriptId_2` 2091502, `tw_rows:65`); "
                 "neither, and the world cannot be judged"),
         E("seen 7786 hp", after="wd", within=16, mn=2, quote="VE2: her ward raises skeletons (C++ `tw:20-50`; rows aura 11087; D14)")]
    fight = Step("Fight", "Velratha is pulled: she casts her ward, the ward raises skeletons; then the kill (VE1, VE2)", a, c)
    return finish(setup, [fight])


add("zf-velratha", "Velratha", "Zul'Farrak: Hydromancer Velratha, her Ward of Zum'rah and its skeletons (VE1, VE2)", velratha_steps(), 100, "both", timeout=200,
    header=["The ward is the module's ward (ZM8/ZM9's class), so the card is 'both'. The hop is `.go creature 81570` (her path point, SHEET 5.1 gave a `.go xyz` 3 yd off)."])


# ================================================================ the Farraki arena (zf-arena, zf-razjal-death)
KATH, JUTH = "Kath'zen the Brutal", "Juthza the Cunning"
SANDS_YELL = "Be consumed by the sand!"
SELECT_CHAL = ("local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do if o[i] == 'I challenge you to combat.' then "
               "SelectGossipOption((i + 1) / 2) n = 1 end end return '%s challenge=' .. n")
AURA13236 = "id: 13236 eff: 0 type: "
ARENA_HOP = ".go xyz 1480.0 1011.0 12.2 209"


def arena_setup(text):
    return setup_step(ARENA_HOP, "3 yd from Razjal (%s)" % HOP_WHY, 62498, lab_proof(RAZ),
                      [world_line(RAZ, "npc_champion_razjal_the_quickAI")], text=text)


def alive_kill_lua(name, yell):
    """One tick of a gated kill: nothing until the unit's yell is heard; then pick it, and on the next tick hit it once (spell form)."""
    return ("if not trtheard(%s) then return false end if UnitName('target') == [[%s]] and not UnitIsDead('target') then "
            "SendChatMessage('%s', 'SAY') return true end TargetByName([[%s]], true) return false" % (jstr_lua(yell), name, GM_HIT % 11800, name))


# ---------------------------------------------------------------- zf-arena
def arena_steps():
    setup = arena_setup("a new Zul'Farrak instance at Razjal; his module class is proven; nothing around him is killed (Kath'zen and Juthza stand friendly)")
    # --- the first challenge: the timers, Kath'zen's Enrage
    a = GM_OFF + [lua(WATCH_LUA, "the yell watcher (ar24dc's)")] + gossip_open(RAZJAL_G, "ga") + [lua(gossip_read("a1")), w(1), mark("ch"), lua(SELECT_CHAL % "c0")]
    a += [w(1)] + npc_info(RAZ, "n0")
    a += [wait_for("chat", "I shall crush your bones", 20, after="ch"), mark("k0"), w(1.5), pick_alive(KATH), FACE, w(0.5), mark("b58"),
          say(GM_HIT % 4500, "FALLBACK: a first push on Kath'zen's health (spell form)"), w(1)]
    a += hp_to(KATH, 48, "b48", "h48", 300)
    # the player looks at the champion who joins (a wait_for cannot face)
    a += [wait_for("chat", "I be elusive", 45, after="ch"), mark("j0")] + look(JUTH) + [wait_for("chat", "I am Razjal, champion", 80, after="ch"), mark("r0")] +         look(RAZ) + [w(3)]
    k10 = ["start 21553 by 62496", "start 16095 by 62496", "spell 21553 by 62496", "spell 16095 by 62496"]
    c = [E("a1 options=1 [I challenge you to combat.]", "lua", after="ga", within=3, mn=1, quote="AZ1: Razjal offers one option: \"I challenge you to combat.\" (menu 62498)"),
         E("c0 challenge=1", "lua", after="ch", within=3, mn=1, premise=True, quote="the option was chosen; otherwise cannot judge"),
         E("npcFlags: 0", "chat", after="n0", within=3, mn=1, quote="AZ2: the challenge closes his gossip: no npc flags (`arena:492` / rows 6249801 p3, cmd 4)"),
         E("You challenge me?", "chat", after="ch+4", within=3, mn=1, quote="AZ3: 5 s later \"You challenge me? You'll have to beat my best warriors first.\" (`arena:531-535` / rows 6249801 +5)"),
         E(LINE_ATT % 62496, after="ch+12", within=4, mn=1, quote="AZ4: 13 s in Kath'zen is hostile and at the challenger (`arena:538-548`, `:309-319` / rows 6249801 +13)"),
         E("I shall crush your bones", "chat", after="ch+12", within=4, mn=1, quote="AZ4: and says so"),
         E(LINE_ATT % 62497, after="ch+42", within=5, mn=1, quote="AZ5: Kath'zen alive 30 s: Juthza joins (`arena:550-556` / rows 6249801 +43)"),
         E("I be elusive", "chat", after="ch+42", within=5, mn=1, quote="AZ5: \"I be elusive... You cannot escape me!\""),
         E(LINE_ATT % 62498, after="ch+72", within=5, mn=1, quote="AZ8: Kath'zen and Juthza alive 30 s more: Razjal joins (`arena:558-563` / rows 6249801 +73)"),
         E(k10[0], any_=k10[1:], after="ch+13", within=30, mn=1, quote="AZ10: Kath'zen's spells: 21553, 16095 (list 62496)"),
         E("15716 by 62496", after="b48", before="h48+4", quote="AZ9: Kath'zen's Enrage 15716 at half health (`arena:191-195` / rows 6249613 at HP 49; D15)")]
    # a premise-free read of the yells of AZ4 is the chat's; the yells are in `chat`, the attack starts in the wire
    ch1 = Step("Challenge", "Razjal's challenge: the timers of Kath'zen, Juthza and Razjal; Kath'zen at half health enrages (AZ1-AZ5, AZ8-AZ10)", a, c)
    # --- the evade: the reset (AZ19)
    a = [mark("rs"), say(".gm on", "FALLBACK: One out of the fight for the wipe"), w(1),
         say(".go creature 81611", "FALLBACK: a Blood Drinker 105 yd away: the three evade"), w(14),
         say(".go creature %d" % RAZJAL_G, "FALLBACK: back to Razjal (twice, B85)"), w(4), say(".go creature %d" % RAZJAL_G), w(3)] + GM_OFF
    a += gossip_open(RAZJAL_G, "ga2") + [lua(gossip_read("a2")), w(1), lua("CloseGossip() return 'closed'"), w(1)]
    a += npc_info(KATH, "kn") + npc_info(RAZ, "rn")
    c = [E("a2 options=1 [I challenge you to combat.]", "lua", after="ga2", within=3, mn=1, quote="AZ19: the evade resets the arena: Razjal offers the challenge again (`arena:437-468`, `:515-521` / rows 6249614, 2090026)"),
         E("npcFlags: 1", "chat", after="rn", within=3, mn=1, quote="AZ19: and has his gossip flag back"),
         E("Faction: ", "chat", after="kn", within=3, mn=1, premise=True, quote="Kath'zen's `.npc info` answered; otherwise cannot judge"),
         F("Faction: 14", "chat", after="kn", within=3, quote="AZ19: Kath'zen is back as she was: not hostile (D8, D9)")]
    rs = Step("Reset", "the three evade (One is far away): the arena resets, the gossip is back, Kath'zen is as she was (AZ19)", a, c)
    # --- the pause (D8)
    pause = Step("Pause", "a pause: the old timers of the first challenge run out (D8)", [w(30), w(25)] + GM_OFF, [])
    # --- the second challenge: both killed
    a = gossip_open(RAZJAL_G, "gb") + [w(0.5), mark("ch2"), lua(SELECT_CHAL % "c2"), w(6)] + look(KATH) + [w(8.5)] + kill(KATH, 62496, "kz", 10800) + kill(JUTH, 62497, "jz", 10800) + [w(4)]
    c = [E("c2 challenge=1", "lua", after="ch2", within=3, mn=1, premise=True, quote="the option was chosen; otherwise cannot judge"),
         E(LINE_ATT % 62497, after="kz", within=3, mn=1, quote="AZ6: Kath'zen dead: Juthza at once (`arena:498-502` / rows 6249611 -> 2090017; D7)"),
         E(LINE_ATT % 62498, after="jz", within=3, mn=1, quote="AZ7: both dead: Razjal at once (`arena:503-507` / rows 6249612, 6249711 -> 2090016; D7)"),
         E("I am Razjal, champion", "chat", after="jz", within=3, mn=1, quote="AZ7: \"I am Razjal, champion of Zul'Farrak, who you be mon?\"")]
    ch2 = Step("Challenge again", "a second challenge: Kath'zen killed, Juthza at once, Juthza killed, Razjal at once (AZ6, AZ7)", a, c)
    # --- the sands
    a = [pick_alive(RAZ), w(0.5), mark("sb"), say(GM_HIT % 4900, "FALLBACK: a first push on Razjal's health (spell form)"), w(1),
         push_to_yell(RAZ, SANDS_YELL, 200, "s"), lua("trtSands = GetTime() return 'sands clock'", "the sands' start on the client's clock (n2 waits on it)"),
         gm_pick(RAZ), w(2.5), mark("na"), say(".list auras"), w(2),
         # round 1: a GM `.damage` passes the immunity on both worlds (SpellNonMeleeDamageLog / DealDamage check none) and broke the
         # channel; the player's own swing is what the immunity holds off (the melee damage roll's immune check)
         # round 2 (both worlds): the sands teleport him to the middle, 35.6 yd from One; the swing was pressed there and never started.
         # round 3 (both worlds, w2-20261101-235056, i3-20261102-000055): One walked in to about 3.5 yd and pressed Attack and the
         # `.damage 1` there, and still no `attack start by player` came (wire `spell 6603 by player no targets`, then the GM hit),
         # so the swing until ran out and mark hd never came. The card no longer needs the swing: hd is set unconditionally and the
         # immunity is read off a GM holy hit, `.cast 585 triggered` (wc-ectoplasm's form: a triggered cast has no range check, its
         # result is the spell log's `Immune`, which both SpellHitResult checks give for an IMMUNITY_DAMAGE all-schools unit). The
         # `.damage 1` is gone: it took 1 HP past the immunity and ended the channel 11 s early. n2 waits on the client's clock
         # for s+26 (the channel ends at s+22-23), whatever the walk-in took.
         MELEE_ON, until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
                         "return CheckInteractDistance('target', 3) and true or false" % (RAZ, RAZ), every=0.5, mx=24),
         w(1.5), shot("sands"),
         gm_pick(RAZ), w(0.5), mark("hd"),
         say(".cast 585 triggered", "FALLBACK: the immunity probe is a GM holy hit (Smite) with the triggered flag; One's swing never starts in the sands"),
         w(3), MELEE_OFF, w(1), clear_target(), w(1),
         until("return GetTime() - (trtSands or 0) >= 26", every=0.5, mx=60,
               c="the read after the sands waits for s+26 (the channel ends at s+22-23), whatever the walk-in took"),
         mark("n2"), gm_pick(RAZ), w(1), say(".list auras"), w(2.5), clear_target()]
    c = [E(SANDS_YELL, "chat", after="sb", before="s+1", mn=1, quote="AZ11: at half health \"Be consumed by the sand!\" (`arena:354-374` / rows 6249811 -> 2090023; D15)"),
         E(AURA13236, "chat", after="na", within=3, mn=1, quote="AZ11: and he channels Nature Channeling 13236"),
         E("spell 585 by player ", after="hd", within=3, mn=1, premise=True,
           quote="the holy probe reached Razjal (the wire's spell result line); otherwise cannot judge"),
         E("spell 585 by player Immune on 62498", after="hd", within=3, mn=1,
           quote="AZ12: in the sands he takes no damage: a holy hit reads immune (`ApplySpellImmune` all schools, `arena:100-110` / rows cmd 101)"),
         F("hp- 62498 ", after="hd", within=3, quote="AZ12: and his health does not move"),
         F(LINE_ATT % 62498, after="s+1", within=19, quote="AZ13: in the sands he does not attack (passive, `arena:470-483` / rows cmd 106, 59)"),
         E("seen 62499 hp", after="s", within=26, mn=10, mx=10, quote="AZ14: ten scorpids, one every 2 s (`arena:577-598` / rows 2090023 +5..+23)"),
         E(LINE_ATT % 62499, after="s+4", within=22, mn=1, quote="AZ14: and they attack the challenger"),
         E(LINE_ATT % 62498, after="s+20", within=8, mn=1,
           quote="AZ16: after the tenth the channel ends and he attacks the challenger again (`arena:376-389` / rows 2090023 +23; the core's script clock "
                 "counts whole seconds, so a rows delay of 23 lands 22-23 s in, the mark s comes up to 1 s after the start)"),
         F(AURA13236, "chat", after="n2", within=4, quote="AZ16: and the channel aura is off"),
         EYES("sands", "AZ23: Razjal channelling in the middle, the scorpids pouring in")]
    sands = Step("Sands", "Razjal at half health: the sands, immune and passive, ten scorpids, then he attacks again (AZ11-AZ14, AZ16, AZ23)", a, c)
    # --- the finale
    a = [pick_alive(RAZ), w(0.5), mark("hb"), say(GM_HIT % 4100, "FALLBACK: a push on Razjal's health to about 11 % (spell form)"), w(1),
         push_to_yell(RAZ, "I am the only champion", 200, "h8"), w(1),
         until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end return UnitIsDead('target') and true or false" % (RAZ, RAZ),
               every=1, mx=6, sayc=GM_HIT % 11600,
               c="FALLBACK: the kill, said only if his own Hellfire has not killed him already")]
    c = [E("I am the only champion", "chat", after="hb", before="h8+1", mn=1, quote="AZ17: at a tenth \"I am the only champion, not you, not anyone!\" (`arena:615-623` / rows 6249812 at HP 9; D15)"),
         E("11684 by 62498", after="hb", before="h8+4", mn=1, quote="AZ17: and his Hellfire 11684")]
    fin = Step("Final", "Razjal at a tenth: his line and Hellfire; then the kill (AZ17)", a, c)
    return finish(setup, [ch1, rs, pause, ch2, sands, fin])


add("zf-arena", "Razjal", "Zul'Farrak: the Farraki arena, the three champions, the reset, the sands and Hellfire (AZ1-AZ14, AZ16, AZ17, AZ19, AZ23)", arena_steps(), 480, "both",
    header=["The whole arena on one instance: a first challenge for the timers and Kath'zen's Enrage, an evade for the reset, a pause (D8), a second challenge killed "
            "at once for AZ6/AZ7, then Razjal pushed into the sands and to a tenth. GM hits are in the spell form (`.damage N 1 585`), the pushes end on the unit's own yell "
            "(the client's percent rounds up). The yell watcher is ar24dc's.",
            "DEPARTURE from SHEET 5.1: AZ2 is read as `.npc info` `npcFlags: 0` (no second click on the closed gossip); the first challenge also reads the timers by the "
            "chat lines; the sands' reads follow the push at once (`.list auras` at s+3). AZ12 is read off a GM holy hit, `.cast 585 triggered`, after One "
            "has walked in (wire `spell 585 by player Immune on 62498`, no `hp- 62498`): One's own swing never starts in the sands on either world (SHEET 9.3). "
            "The AZ16 channel-off read is a chat forbid whose window holds the `.list auras` output; it waits for s+26 on the client's clock."],
    timeout=720)


# ---------------------------------------------------------------- zf-razjal-death
def razjal_death_steps():
    setup = arena_setup("a new Zul'Farrak instance at Razjal; his module class is proven")
    a = GM_OFF + [lua(WATCH_LUA, "the yell watcher and the swing state (ar24dc's)")] + gossip_open(RAZJAL_G, "ga") + [mark("ch"), lua(SELECT_CHAL % "c0"), w(1),
         walk_to(1505.0, 1014.0, c="the player walks into the arena's middle")] + look(KATH) + [
         until(alive_kill_lua(KATH, "I shall crush your bones"), every=1, mx=25, mk="k0",
               c="FALLBACK: Kath'zen killed once she has yelled (a GM hit in the spell form, a pick first)"),
         ] + look(JUTH, mx=3) + [until(alive_kill_lua(JUTH, "I be elusive"), every=1, mx=10, mk="j0", c="FALLBACK: and Juthza"),
         until("return trtheard('I am Razjal')", every=1, mx=6, mk="r0")] + look(RAZ, mx=3) + [w(2)]
    c = [E("c0 challenge=1", "lua", after="ch", within=3, mn=1, premise=True, quote="the option was chosen; otherwise cannot judge"),
         E("I shall crush your bones", "chat", after="ch", before="k0", mn=1, premise=True, quote="Kath'zen fights One; otherwise cannot judge"),
         E("I be elusive", "chat", after="k0", within=5, mn=1, premise=True, quote="Kath'zen dead: Juthza at once; otherwise cannot judge"),
         E("I am Razjal, champion", "chat", after="j0", within=4, mn=1, premise=True, quote="both dead: Razjal; otherwise cannot judge")]
    ch = Step("Challenge", "the challenge: Kath'zen and Juthza are killed as they come, Razjal follows", a, c)
    a = [pick_alive(RAZ), w(0.5), mark("sb"), say(GM_HIT % 4900, "FALLBACK: a first push on Razjal's health (spell form)"), w(1),
         push_to_yell(RAZ, SANDS_YELL.rstrip("!"), 200, "sd"), w(1)]
    c = [E(SANDS_YELL, "chat", after="sb", before="sd+1", mn=1, quote="AZ11: at half health \"Be consumed by the sand!\" (`arena:354-374` / rows 6249811 -> 2090023; D15)")]
    sands = Step("Sands", "Razjal pushed under half: the sands begin (AZ11)", a, c)
    a = [w(1.5), until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end SendChatMessage('.damage 999999', 'SAY') return true" % (RAZ, RAZ),
                       every=0.5, mx=4, mk="kd", c="FALLBACK: a plain `.damage` passes his sands immunity (ar24): Razjal dies mid-sands"),
         w(1), lua("ClearTarget() TargetByName('%s', true) return 'asked'" % RAZ, "the kill clears One's target: the corpse is picked by name"), w(1),
         mark("k1"), lua("return 'k1 ' .. tostring(UnitName('target')) .. ' dead=' .. tostring(UnitIsDead('target'))"), w(1.5)]
    c = [E("k1 %s dead=1" % RAZ, "lua", after="k1", within=2, mn=1, premise=True, quote="Razjal died mid-sands; otherwise cannot judge")]
    death = Step("Death", "Razjal killed in the middle of the sands (a GM hit passes the immunity)", a, c)
    a = [walk_to(1487.5, 1011.8, c="the player walks toward his spawn point, the corpse still selected"),
         until("if UnitName('target') == '%s' and UnitIsDead('target') then SendChatMessage('.respawn', 'SAY') return true end TargetByName('%s', true) return false" % (RAZ, RAZ),
               every=0.5, mx=4, mk="rs", c="FALLBACK: `.respawn` with the corpse selected respawns only him"), w(1),
         until("if UnitName('target') == '%s' and not UnitIsDead('target') then return true end ClearTarget() TargetByName('%s', true) return false" % (RAZ, RAZ),
               every=0.5, mx=6, mk="rb"),
         lua("return 'rb ' .. tostring(UnitName('target')) .. ' dead=' .. tostring(UnitIsDead('target'))"),
         mark("fa"), say(".modify faction 14", "FALLBACK: the respawn gave him his own faction 35 back; 14 makes him a target again (no immunity touched)"), w(1),
         MELEE_ON, until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end trtswing() return true" % (RAZ, RAZ), every=0.5, mx=4),
         say(".damage 1", "FALLBACK: the hit that starts the swing (benilla)"), w(1),
         until("return trtSwing == true", every=1, mx=6, mk="h0"), lua("return 'h0 swing=' .. tostring(trtSwing)"), w(4), MELEE_OFF, w(1)]
    c = [E("rb %s dead=nil" % RAZ, "lua", after="rb", within=3, mn=1, premise=True, quote="Razjal alive again after `.respawn`; otherwise cannot judge"),
         E("Faction to 14", "chat", after="fa", within=2, mn=1, premise=True, quote="Razjal hostile again, faction 14; otherwise cannot judge"),
         F("%s is immune" % RAZ, "combat", after="h0", within=4, quote="AZ18: after death the sands' immunity is gone: no swing reads immune (`arena:523-526` / rows 6249813)"),
         E("You hit %s for" % RAZ, "combat", any_=["You crit %s for" % RAZ], after="h0", within=4, mn=1, quote="AZ18: One's swing hits Razjal")]
    resp = Step("Respawn", "Razjal respawned in the time of the sands, hostile again: One's swing hits, nothing reads immune (AZ18)", a, c)
    return finish(setup, [ch, sands, death, resp])


add("zf-razjal-death", "Razjal", "Zul'Farrak: Razjal killed mid-sands, respawned: the sands' immunity is gone (AZ11, AZ18)", razjal_death_steps(), 160, "both", timeout=300,
    header=["ar24dc's flow on both worlds. The clock: the sands' release (rows 2090023 +23) still runs on the dead or respawned Razjal and takes the immunity off at sands+23, so the "
            "hit window must close before then (the card is fast: the kill, the walk, the respawn, the faction, the swing). A late window can only read green by the release, "
            "never red."])


# ================================================================ the "any" bosses (base rows only: the same list on every world)
def zf_boss(cid, group, title, nm, entry, hop_cmd, dmg, est, fight_fn, header=None, kmark="d", kstep_checks=None, hit=None):
    """fight_fn(ATT) -> (actions between the pull and the kill, checks). Windows are counted from his first attack start (ATT)."""
    ATT = LINE_ATT % entry
    after = clean_around(nm) + lab_proof(nm)
    setup = setup_step(hop_cmd, "into the instance at %s (%s)" % (nm, HOP_WHY), entry, after,
                       text="a new Zul'Farrak instance at %s; what stands within 28 yd of him dies to GM hits" % nm)
    acts, checks = fight_fn(ATT)
    a = GM_OFF + pull(nm, entry, "p", "s1") + acts + kill(nm, entry, kmark, dmg, hit=hit) + [w(1)]
    c = [E(ATT, after="s1", within=14, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)] + checks
    if kstep_checks:
        c += kstep_checks(kmark)
    add(cid, group, title, finish(setup, [Step("Fight", "pull %s and hold the fight; the lines are read, then the kill" % nm, a, c)]),
        est, "any", header=header, timeout=timeout_of(est + 60))


def T(att, text, p0, span, quote, **kw):
    """A timed line: the window starts p0 s after his first attack start and lasts `span` s."""
    return E(text, after=kw.pop("since", "s1"), anchor=att, plus=p0, within=span, mn=kw.pop("mn", 1), quote=quote, **kw)


def TC(att, spell, entry, p0, span, quote, **kw):
    return EC(spell, entry, quote, after=kw.pop("since", "s1"), anchor=att, plus=p0, within=span, **kw)


def yell(text, entry, quote, since="s1"):
    """An aggro yell: the window is the pull (the step start to 16 s on): `.gm off` may pull him before the mark p."""
    return E(text, "chat", after=since, within=16, mn=1, quote=quote)


def at_hp(text, mb, mh, quote, log="wire", slack=4, **kw):
    return E(text, log, after=mb, before="%s+%d" % (mh, slack), mn=1, quote=quote, **kw)


# ---------------------------------------------------------------- zf-antusul
def antusul_fight(att):
    acts = hp_to("Antu'sul", 74, "b74", "h74", 250) + hp_to("Antu'sul", 59, "b59", "h59", 250) + \
        hp_to("Antu'sul", 29, "b29", "h29", 200) + hp_to("Antu'sul", 24, "b24", "h24", 150)
    c = [yell("Lunch has arrived", 8127, "AS1: his aggro yell \"Lunch has arrived, my beautiful children. Tear them to pieces!\" (rows 812701)"),
         T(att, "seen 8138 hp", 2, 5, "AS2: at 3 s four Sul'lithuz basilisks (8138, 120 s; rows 812702)", mn=4),
         T(att, "start 8376 by 8127", 10, 16, "AS3: Earthgrab Totem 8376 or Healing Ward 11899 (rows 812704)",
           any_=["spell 8376 by 8127", "start 11899 by 8127", "spell 11899 by 8127"]),
         at_hp("Rise and defend your master!", "b74", "h74", "AS4: at 75 % \"Rise and defend your master!\" (rows 812705)", log="chat"),
         at_hp("start 10915 by 8127", "b59", "h59", "AS5: at 60 % Flash Heal 10915 (rows 812709)", any_=["spell 10915 by 8127"]),
         E("11895 by 8127", after="b29", before="b24", mn=1,
           quote="AS6: at 30 % (and at 20 %) 11895 (rows 812708, 812707): the heal fires at 30 % and lifts him over 29 %, so the window is the "
                 "push's whole step, b29 to b24 (round 1: h29 never came on either world)"),
         at_hp("The children of Sul will protect their master", "b24", "h24",
               "AS7: at 25 % \"The children of Sul will protect their master. Rise once more Sul'lithuz!\" (rows 812706)", log="chat")]
    return acts, c


zf_boss("zf-antusul", "Antusul", "Zul'Farrak: Antu'sul, his basilisks, the totem, the heals and the guardians at 75, 60, 30 and 25 % (AS1-AS7)",
        "Antu'sul", 8127, ".go creature 81519", 16400, 220, antusul_fight,
        header=["Base rows on every world (no module class): the card carries no mode proof, only the `lab` proof. DEPARTURE from SHEET 5.1: the hop is `.go creature 81519` "
                "(the spawn itself, not `.go xyz` 3 yd off); AS1's window is the pull (step start +16 s), the boss may be pulled by `.gm off` before the mark p. "
                "The HP steps are GM hits in the spell form; the creature name \"Antu'sul\" is the template's (Opus review 9.1)."])


# ---------------------------------------------------------------- zf-theka
def theka_fight(att):
    acts = hp_to("Theka the Martyr", 29, "b29", "h29", 400)
    c = [TC(att, 8600, 7272, 0, 20, "TH2: Fevered Plague 8600 (list 72720)"),
         at_hp("11089 by 7272", "b29", "h29", "TH1: Theka's transform 11089 at 30 % (rows 727202)")]
    return acts, c


zf_boss("zf-theka", "Theka", "Zul'Farrak: Theka the Martyr, Fevered Plague and the transform at 30 % (TH1, TH2)",
        "Theka the Martyr", 7272, ".go creature 81463", 11800, 150, theka_fight,
        header=["Base rows on every world. DEPARTURE from SHEET 5.1: the hop is `.go creature 81463`; the name \"Theka the Martyr\" is the template's (Opus review 9.1)."])


# ---------------------------------------------------------------- zf-executioner
def executioner_fight(att):
    acts = [MELEE_ON, w(22), MELEE_OFF]
    c = [yell("Let the executions begin!", 7274, "EX1: his aggro yell \"Let the executions begin!\" (rows 727401)"),
         TC(att, 15496, 7274, 0, 20, "EX2: Cleave 15496 (list 72740)")]
    return acts, c


zf_boss("zf-executioner", "Executioner", "Zul'Farrak: the Sandfury Executioner, his yell and Cleave (EX1, EX2)",
        "Sandfury Executioner", 7274, ".go creature 81552", 11800, 80, executioner_fight,
        header=["Base rows on every world. DEPARTURE from SHEET 5.1: the hop is `.go creature 81552`; the name \"Sandfury Executioner\" is the template's (Opus review 9.1)."])


# ---------------------------------------------------------------- zf-zeljeb
def zeljeb_fight(att):
    acts = hp_to("Zel'jeb the Ancient", 49, "b49", "h49", 1000, hit=GM_FIRE)
    c = [yell("These halls be sacred", 62495, "ZJ1: his aggro yell \"These halls be sacred, you shall be banished from them.\" (rows 6249501)"),
         at_hp("I shall live forever!", "b49", "h49", "ZJ2: at 50 % \"I shall live forever!\" (rows 6249502)", log="chat"),
         at_hp("start 52695 by 62495", "b49", "h49", "ZJ2: and Curse of Years 52695 (rows 6249504)", any_=["52695 by 62495"], slack=5),
         T(att, "start 8147 by 62495", 0, 25, "ZJ4: his spells 8147, 22678, 11876 (list 62495)",
           any_=["spell 8147 by 62495", "start 22678 by 62495", "spell 22678 by 62495", "start 11876 by 62495", "spell 11876 by 62495"])]
    return acts, c


zf_boss("zf-zeljeb", "Zeljeb", "Zul'Farrak: Zel'jeb the Ancient, his yell, Curse of Years at 50 %, his spells and his death line (ZJ1-ZJ4)",
        "Zel'jeb the Ancient", 62495, ".go creature 2589561", 28300, 220, zeljeb_fight, kmark="k", hit=GM_FIRE,
        kstep_checks=lambda k: [E("No! Once more I return to sand", "chat", after=k, within=5, mn=1,
                                  quote="ZJ3: his death line \"No! Once more I return to sand...\" (rows 6249503)")],
        header=["Base rows on every world. DEPARTURE from SHEET 5.1: the hop is `.go creature 2589561`; the pick name is the template's \"Zel'jeb the Ancient\" (update 20260510092659; \"Zel'jeb\" alone never matched TargetByName, Opus review 9.1); the death line is read from the "
                "kill's mark `k`.",
                "His Ancient Embalming 52694 takes 90 % off every school but fire: the GM hits are Fireball 133's (`.damage N 2 133`); round 1's holy "
                "hits did a tenth (500 -> 50, 28300 -> 2830) and neither the 49 % push nor the kill came (SHEET 9.2)."])


# ---------------------------------------------------------------- zf-ukorz
# the item count in the bags (benilla's Lua has no GetItemCount); one stack is enough for a quest item
BAG_COUNT = ("local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
             "if l and string.find(l, 'item:%d:') then n = n + 1 end end end return 'flame=' .. n")


def ukorz_steps():
    setup = crew_setup(".go creature %d" % BLY, "into the instance at Sergeant Bly (%s)" % HOP_WHY, 7604, "Sergeant Bly", "npc_sergeant_blyAI", clean=None,
                       text="a new Zul'Farrak instance at Sergeant Bly; the module's unit is proven (the door is set up next)")
    d_acts, d_chk = blow_door_by_gm("u", [])
    door = Step("Door", "the pyramid's phase set by GM, Weegli's option: the End Door is broken, Ukorz yells (a premise of this card)", d_acts, d_chk)
    a = [say(".gm on", "FALLBACK, setup: the climb is walked as GM (the pyramid's trash does not stop it)"), w(1),
         walk_to(*TOP_AT, c="the player walks from the cages to the top of the stairs"),
         walk_to(*BELOW_AT, c="down the stairs to Weegli's place"),
         walk_to(1856.0, 1146.0, c="and to the broken End Door (Ukorz's platform, 1735 1022, is 169 yd on, over walk_to's 150 yd cap)"),
         until(near_lua("Ruuzlu", 4), every=6, mx=4, sayc=".go xyz 1735.0 1022.0 54.9 209", mk="nr",
               c="FALLBACK, setup: a GM hop past the broken door beside them, said while One is not within 28 yd of Ruuzlu"),
         w(1), lua("return 'near=' .. tostring(UnitName('target') == 'Ruuzlu' and CheckInteractDistance('target', 4) ~= nil)",
                   "where One is: within 28 yd of Ruuzlu (the selection the until left)"), w(1)]
    c = [E("near=true", "lua", after="nr", within=6, mn=1, premise=True, quote="One stands within 28 yd of Ruuzlu; otherwise cannot judge")]
    climb = Step("Climb", "One walks up through the broken door to Ukorz and Ruuzlu", a, c)
    att, attr = LINE_ATT % 7267, LINE_ATT % 7797
    a = GM_OFF + pull("Chief Ukorz Sandscalp", 7267, "p", "s3") + [MELEE_ON, w(22), MELEE_OFF] + kill("Ruuzlu", 7797, "kr", 11800) + [w(1)]
    a += hp_to("Chief Ukorz Sandscalp", 59, "b59", "h59", 700) + hp_to("Chief Ukorz Sandscalp", 29, "b29", "h29", 700) + \
        kill("Chief Ukorz Sandscalp", 7267, "d", 32900) + [w(1)]
    c = [E(att, after="s3", within=14, mn=1, premise=True, quote="Ukorz fights One (the pull); otherwise cannot judge"),
         yell("This desert be mine!", 7267, "UK1: his aggro yell \"This desert be mine!\" (rows 726701)", since="s3"),
         T(att, "start 15496 by 7267", 0, 20, "UK4: Ukorz's Cleave 15496 or Wide Slash 11837 (list 72670)", since="s3",
           any_=["spell 15496 by 7267", "start 11837 by 7267", "spell 11837 by 7267"]),
         TC(att, 15496, 7797, 0, 20, "UK6: Ruuzlu's Cleave 15496 (list 77970)", since="s3"),
         at_hp("8269 by 7267", "b59", "h59", "UK2: at 60 % Frenzy 8269 (rows 726706)"),
         at_hp("The Sandfury reign supreme!", "b59", "h59", "UK2: and \"The Sandfury reign supreme!\"", log="chat"),
         at_hp("Feel the fury of the sands!", "b29", "h29", "UK3: at 30 % \"Feel the fury of the sands!\" (rows 726707)", log="chat")]
    fight = Step("Fight", "Ukorz and Ruuzlu are pulled and held 22 s; Ruuzlu is killed; Ukorz is pushed through 60 and 30 %, then killed (UK1-UK4, UK6)", a, c)
    a = [walk_to(1726.0, 1029.0, c="the player walks to the Flame of Farrak beside the dead Ukorz")] + gossip_open(5025115, "fg", obj=True) + [
        lua(gossip_read("fg")), w(1), mark("fo"), lua(SELECT_1, "the player chooses \"Take the Flame of Farrak.\""), w(2),
        lua(BAG_COUNT % FLAME_ITEM, "benilla has no GetItemCount (round 1: a Lua error): the bags are counted"), w(1.5)]
    c = [E("flame=1", "lua", after="fo", within=6, mn=1, quote="UK8: the Flame of Farrak gives the item 41685 (base `gossip_scripts` 4184501)")]
    flame = Step("Flame", "the Flame of Farrak: the option gives the item (UK8)", a, c)
    return finish(setup, [door, climb, fight, flame])


add("zf-ukorz", "Ukorz", "Zul'Farrak: Chief Ukorz Sandscalp and Ruuzlu, the yell, Cleave, Frenzy, the fury lines and the Flame of Farrak (UK1-UK4, UK6, UK8)",
    ukorz_steps(), 360, "any", timeout=timeout_of(430),
    header=["Base rows on every world; the module's unit is proven at Bly (the same as zf-reload's door). DEPARTURE from SHEET 5.1: Setup is the door by GM (the Door step); the climb "
            "is its own step (the walk down to the broken door, then a marked GM hop past it: the platform is over walk_to's 150 yd cap); Ruuzlu is killed first; the Flame is walked to (1726.0, 1029.0) with no hop. "
            "The names \"Chief Ukorz Sandscalp\" and \"Ruuzlu\" are the templates' (Opus review 9.1)."])


# ---------------------------------------------------------------- zf-sezzziz
def sezzziz_steps():
    sz, nk = "Shadowpriest Sezz'ziz", "Nekrum Gutchewer"
    after = [mark("sm"), say(".npc summon 7275", "FALLBACK, setup: Sezz'ziz comes only with wave 3 (SHEET 5.1)"), w(3)] + clean_around(sz) + lab_proof(sz)
    setup = setup_step(ENTRANCE, "the entrance (a place where a summon stands alone)", None, after,
                       [E("seen 7275 hp", after="sm", within=6, mn=1, premise=True, quote="the summoned Sezz'ziz is on the wire; otherwise cannot judge")],
                       text="a new Zul'Farrak instance at the entrance; Sezz'ziz is summoned beside One (FALLBACK)")
    att = LINE_ATT % 7275
    a = GM_OFF + pull(sz, 7275, "p", "s1") + [MELEE_ON, w(22), MELEE_OFF] + hp_to(sz, 14, "b14", "h14", 450) + kill(sz, 7275, "d", 10000) + [w(1)]
    sn1 = ["start 13704 by 7275", "spell 13704 by 7275", "start 15537 by 7275", "spell 15537 by 7275"]
    c = [E(att, after="s1", within=14, mn=1, premise=True, quote="Sezz'ziz fights One (the pull); otherwise cannot judge"),
         T(att, sn1[0], 0, 24, "SN1: Sezz'ziz's spells: Psychic Scream 13704, Shadow Bolt 15537 (list 72750)", any_=sn1[1:]),
         at_hp("move 7275", "b14", "h14", "SN2: Sezz'ziz flees at 15 % (rows 727501)")]
    s1 = Step("Sezz'ziz", "Sezz'ziz is pulled and held 22 s, pushed under 15 %, then killed (SN1, SN2)", a, c)
    a = [say(".gm on", "FALLBACK, setup: Nekrum is summoned beside One (he comes only with wave 3)"), w(1), mark("sn"), say(".npc summon 7796"), w(3)] + GM_OFF + \
        pull(nk, 7796, "np", "s2") + [MELEE_ON, w(20), MELEE_OFF] + kill(nk, 7796, "nd", 7200) + [w(1)]
    c = [E("seen 7796 hp", after="sn", within=6, mn=1, premise=True, quote="the summoned Nekrum is on the wire; otherwise cannot judge"),
         E(LINE_ATT % 7796, after="s2", within=16, mn=1, premise=True, quote="Nekrum fights One (the pull); otherwise cannot judge"),
         EC(8600, 7796, "NK1: Nekrum's Fevered Plague 8600, his list 77960's one spell (first at 6-16 s, then every 16-21 s)", after="np", within=24, mn=1)]
    s2 = Step("Nekrum", "Nekrum is summoned, pulled and held 20 s, then killed (NK1)", a, c)
    return finish(setup, [s1, s2])


add("zf-sezzziz", "Pyramid", "Zul'Farrak: Shadowpriest Sezz'ziz and Nekrum Gutchewer, their spells and his flight at 15 % (SN1, SN2, NK1)", sezzziz_steps(), 200, "any",
    timeout=timeout_of(260),
    header=["Base rows on every world. Both are summoned by GM at the entrance (FALLBACK: they come only with wave 3, which is zf-pyramid's). The names \"Shadowpriest Sezz'ziz\" "
            "and \"Nekrum Gutchewer\" are the templates'; NK1 reads Fevered Plague 8600, list 77960's one spell (base and update 20260510092659 alike)."])


# ---------------------------------------------------------------- zf-rares
def rares_steps():
    sa, zr, dw = "Sandarr Dunereaver", "Zerillis", "Dustwraith"
    after = [mark("sm"), say(".npc summon 10080", "FALLBACK, setup: Sandarr Dunereaver (pooled 25 %, SHEET 5.1)"), w(3)] + clean_around(sa) + lab_proof(sa)
    setup = setup_step(ENTRANCE, "the entrance (a place where a summon stands alone)", None, after,
                       [E("seen 10080 hp", after="sm", within=6, mn=1, premise=True, quote="the summoned Sandarr is on the wire; otherwise cannot judge")],
                       text="a new Zul'Farrak instance at the entrance; Sandarr Dunereaver is summoned beside One (FALLBACK)")
    a = GM_OFF + pull(sa, 10080, "p", "s1") + hp_to(sa, 14, "b14", "h14", 250) + kill(sa, 10080, "d", 6900) + [w(1)]
    c = [E(LINE_ATT % 10080, after="s1", within=14, mn=1, premise=True, quote="Sandarr fights One (the pull); otherwise cannot judge"),
         at_hp("move 10080", "b14", "h14", "RA1: Sandarr flees at 15 % (base)")]
    r1 = Step("Sandarr", "Sandarr Dunereaver is pulled, pushed under 15 % and killed (RA1)", a, c)
    a = [say(".gm on", "FALLBACK, setup: Zerillis is summoned beside One (pooled 30 %)"), w(1), mark("sz"), say(".npc summon 10082"), w(3)] + GM_OFF + \
        pull(zr, 10082, "p2", "s2") + hp_to(zr, 14, "c14", "i14", 250) + kill(zr, 10082, "d2", 6900) + [w(1)]
    c = [E("seen 10082 hp", after="sz", within=6, mn=1, premise=True, quote="the summoned Zerillis is on the wire; otherwise cannot judge"),
         E(LINE_ATT % 10082, after="s2", within=16, mn=1, premise=True, quote="Zerillis fights One (the pull); otherwise cannot judge"),
         at_hp("move 10082", "c14", "i14", "RA2: Zerillis flees at 15 % (base)")]
    r2 = Step("Zerillis", "Zerillis is summoned, pulled, pushed under 15 % and killed (RA2)", a, c)
    a = [say(".gm on", "FALLBACK, setup: the Dustwraith has no local spawn: it is summoned beside One"), w(1), mark("sd"), say(".npc summon 10081"), w(2), w(2)] + GM_OFF + \
        pull(dw, 10081, "p3", "s3") + kill(dw, 10081, "d3", 6900) + [w(1)]
    c = [E("12254 by 10081", after="sd", within=4, mn=1, quote="RA3: the Dustwraith casts 12254 on its spawn (base)"),
         E(LINE_ATT % 10081, after="s3", within=16, mn=1, premise=True, quote="the Dustwraith fights One (the pull); otherwise cannot judge")]
    r3 = Step("Dustwraith", "the Dustwraith is summoned: its spawn spell; then pulled and killed (RA3)", a, c)
    return finish(setup, [r1, r2, r3])


add("zf-rares", "Rares", "Zul'Farrak: the rare spawns, Sandarr and Zerillis flee at 15 %, the Dustwraith's spawn spell (RA1-RA3)", rares_steps(), 240, "any",
    timeout=timeout_of(300),
    header=["Base rows on every world. The three are summoned by GM at the entrance (FALLBACK: pooled 25 % / 30 % and no local spawn of 10081). The names \"Sandarr Dunereaver\", "
            "\"Zerillis\" and \"Dustwraith\" are the templates' (Opus review 9.1)."])


# ================================================================ main
# the nine cards the 17 replace (SHEET 5.1); the generator removes their folders and their INDEX.md lines unless ZF_NO_RETIRE is set
RETIRED = [("_dungeon", "a37"), ("_dungeon", "a37i3"), ("_dungeon", "ar24"), ("Razjal", "ar24d"), ("Razjal", "ar24dc"),
           ("Zumrah", "a45"), ("Zumrah", "a45c"), ("_events", "a37k3"), ("_events", "a37k3b")]


def retire():
    if os.environ.get("ZF_NO_RETIRE"):
        return
    for grp, cid in RETIRED:
        d = os.path.join(HERE, grp, cid)
        if os.path.isdir(d):
            DIRTY.append(d)
            if not CHECK_ONLY:
                shutil.rmtree(d)
    path = os.path.join(ROOT, "INDEX.md")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            raw = f.read()
        gone = {"%s/%s/%s" % (DUNGEON, g, c) for g, c in RETIRED}
        nl = "\r\n" if "\r\n" in raw else "\n"
        kept = [x for x in raw.split(nl) if not (x.startswith("| ") and len(x.split(" | ")) > 2 and x.split(" | ")[1] in gone)]
        text = nl.join(kept)
        if text != raw:
            DIRTY.append(path)
            if not CHECK_ONLY:
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(text)


def main():
    for c in CARDS:
        write_card(c)
    update_map(CARDS)
    retire()
    DIRTY.extend(FLOOR.finish())  # FD2: the floor table, exactly the rows this run asked
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("zf_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("zf_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
