import math
import os
import shutil
import subprocess
import sys



HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Maraudon"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Maraudon"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Maraudon/ma_cards.py"

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz -1182.8 2877.4 85.9 1"  # map 1, areatrigger 3126's target, outside 3134's box (SHEET 1.3)
UNBIND = ".instance unbind 349"
ENTRANCE = ".go xyz 755.1 -617.7 -32.9 349"  # areatrigger 3134's landing, just inside
LINE_ATT = "attack start by %d on player"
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


def shot(n, c=None, watch=None):
    """A shot; `watch` aims the camera for this picture only (a db guid, {entry = n}, {object = guid}, {object_entry = n}): the
    subject is in front of the camera without a target (an unselectable unit cannot be the target, so a face on it does nothing)."""
    d = {"shot": n}
    if watch is not None:
        d["watch"] = watch
    return A(d, c)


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


# The dated rows updates a card reads past the base rows: the spewer's custom animation and Celebras' escort lost by the
# group at check time (20261117070000).
ROWS_UPDATES = {cid: ["rows:20261117070000"] for cid in ("ma-larva", "ma-escort", "ma-escort-timeout")}


class Card:
    def __init__(self, cid, group, title, steps, est, world, header=None, timeout=None, setup=None, trash_why=None):
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "any"
        self.header = header or []
        self.timeout = timeout or timeout_of(est)
        self.setup = setup or {}  # {"quests_rewarded": [..], "quests_absent": [..]}
        self.trash_why = trash_why or ("the card plays at one spot; the few units that would reach One there die to GM hits in the "
                                       "Setup, the rest of the dungeon is not touched (the party is god)")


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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-maraudon loaded) and on a rows world (the module not loaded, "
            "maraudon_as_rows.sql and maraudon_celebras_as_rows.sql applied). The world picks the mode; the card neither cleans nor "
            "switches it. The card carries a world proof (`.npc aiinfo` at the card's unit, a premise that accepts the module's class "
            "token or CreatureEventAI).",
    "any": "Either world: the same base rows run on both (no C++ script is bound to these creatures) and the card reads no state the "
           "module changes. The lab runs it on a C++ world and on a rows world all the same.",
    "reload": "ONE CARD, RUN TWICE, on i2 or i3 only (Instance.UnloadDelay 20000): on a C++ world (mod-maraudon loaded) and "
              "on a rows world (the module not loaded, the as_rows SQL applied). The world picks the mode; the card neither cleans nor "
              "switches it. The world proof is taken at the Cursed.",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Maraudon/ma_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Maraudon/SHEET.md (rows of section 1 are cited in the quotes).")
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
    L.append('family = "ma"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Maraudon"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-maraudon/",')
    L.append("]")
    L.append('dungeon = "Maraudon"')
    L.append("depends = [")
    for d in ["core:modules/mod-maraudon/", "rows:Maraudon"] + ROWS_UPDATES.get(c.cid, []) + ["trt:crates/trt/"]:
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
    needs = {"map": 349, "instanced": True, "module": "mod-maraudon", "exclusive_world": False, "knobs": [],
             "reload": False, "needs_two_bot": False}
    L.append("[needs]")
    for k, v in needs.items():
        L.append("%s = %s" % (k, tv(v)))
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
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Maraudon has no knob boss)"),
            say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def lab_near():
    """The lab proof on the nearest hostile unit (the trash at the Gong has no fixed name)."""
    return [lua("ClearTarget() TargetNearestEnemy() return 'near='..tostring(UnitName('target'))", "a GM pick: the nearest trash"),
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Maraudon has no knob boss)"),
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
    return Step("Setup", text or "a new Maraudon instance at the card's spot; the units that would reach One die to GM hits",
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


def add(cid, group, title, steps, est, world, header=None, timeout=None, setup=None, trash_why=None):
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, setup, trash_why))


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


BAG_COUNT = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
             "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':') then "
             "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end ")
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"


# ================================================================ Maraudon: units, helpers, cards
# health_max: SHEET 1.1's template values, confirmed on both worlds by the lab (section 6 point 1); a kill is `.damage <HP * 1.3, rounded up to 100> 1 585`
HP = {13282: 23914, 13456: 913, 12258: 21844, 12236: 25804, 12225: 25899, 13743: 2202, 13716: 15048, 12203: 36099, 13601: 26899,
      13596: 30189, 12201: 35481, 12238: 3626, 12237: 7502, 13533: 7240, 13696: 7225, 13739: 6849, 13738: 7240, 12242: 6333, 12243: 6567}


def dmg_for(entry):
    return int(math.ceil(HP[entry] * 1.3 / 100.0)) * 100


CURSED = "Celebras the Cursed"
REDEEMED = "Celebras the Redeemed"
FORCE = "Corrupt Force of Nature"
HOP_REDEEMED = ".go creature 55105"
STALL = ("FALLBACK: the STALL hop `.go creature 55105` is said only when One lags more than 28 yd behind him (a41's trtfollow); "
         "otherwise One follows him as a player (FollowUnit)")

# a41's Lua (the accept, the turn-in, the quest log, the monster-say record, the follow) with the quest title as a parameter,
# the gossip's available quests, and the bag helpers. benilla has no GetItemCount and no GetNumGossipAvailableQuests.
LUA_QUEST = (
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtturn() if QuestFrameRewardPanel:IsVisible() then if GetNumQuestChoices() > 0 then GetQuestReward(1) else GetQuestReward() end return 'rewarded' end "
    "if QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'complete' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
    "function trtq(t) t = t or 'The Scepter of Celebras' for i = 1, GetNumQuestLogEntries() do "
    "local ti, l, tag, h, c, done = GetQuestLogTitle(i) if ti == t then return 'qlog done=' .. tostring(done) end end return 'qlog absent' end "
    "function trtqo(t) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local d = GetQuestLogLeaderBoard(1) return 'qobj ' .. tostring(d) end end return 'qobj absent' end "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_WHISPER' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg2) .. ': ' .. tostring(arg1) end) end trtLog = '' return 'watch' end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtfollow(line, hop) if line and trtheard(line) then return true end "
    "if (not line) and trtq() == 'qlog done=1' then return true end "
    "if UnitName('target') ~= 'Celebras the Redeemed' then ClearTarget() TargetByName('Celebras the Redeemed', true) return false end "
    "if not CheckInteractDistance('target', 4) then SendChatMessage(hop, 'SAY') return false end FollowUnit('target') return false end "
    "function trtoff() local a = { GetGossipAvailableQuests() } return 'avail=' .. (table.getn(a) / 2) .. ' first=' .. tostring(a[1]) end "
    "return 'helpers'")

# the reads: a pick (the select pass), then one frame later the read (a Lua read after a select sees the old target)
LUA_READS = (
    "function trtsel(n) ClearTarget() TargetByName(n, true) if UnitIsDead('target') then TargetNearestEnemy() end return 'asked' end "
    "function trtred() if UnitName('target') == 'Celebras the Redeemed' then return 'redeemed=Celebras the Redeemed' end return 'redeemed=nil' end "
    "function trtgone() if UnitName('target') == 'Celebras the Redeemed' then return 'gn redeemed=present' end return 'gn redeemed=gone' end "
    "function trtlarva() if UnitName('target') ~= 'Spewed Larva' then return 'larva=none' end "
    "if UnitIsDead('target') then return 'larva=dead' end return 'larva=alive' end "
    "function trtcursed() if UnitName('target') ~= 'Celebras the Cursed' then return 'cursed=none' end "
    "if UnitIsDead('target') then return 'cursed=dead' end return 'cursed=alive' end "
    "function trtnox() if UnitName('target') ~= 'Noxxion' then return 'nox=aside' end "
    "if UnitCanAttack('player', 'target') then return 'nox=hostile' end return 'nox=aside' end "
    "function trtdel(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':') then PickupContainerItem(b, s) DeleteCursorItem() return 'deleted ' .. id end end end "
    "return 'none ' .. id end "
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':') then UseContainerItem(b, s) return 'used ' .. id end end end return 'missing ' .. id end "
    "function trtopt(t) local o = { GetGossipOptions() } local i = 1 while i <= table.getn(o) do "
    "if string.find(tostring(o[i]), t, 1, true) then SelectGossipOption((i + 1) / 2) return 'option ' .. ((i + 1) / 2) end i = i + 2 end "
    "return 'option none' end "
    "return 'reads'")


def sel(name, why="a player's pick by name; the read comes a frame later"):
    return lua("return trtsel('%s')" % esc(name), why)


def read_two(name, mk, reader, tail=1):
    """The two-pass read: select, a frame, the mark, the read. The mark sits right before the read."""
    return [sel(name), w(1), mark(mk), lua("return " + reader), w(tail)]


def bag(id_, tag, mk):
    """A bag scan with a trailing delimiter: `bag 17191=1 end` (a count of 1 is never read as 10)."""
    return [mark(mk), lua(BAG_COUNT + "return 'bag %s=' .. trtcount(%d) .. ' end'" % (tag, id_)), w(1)]


def self_pick():
    return [lua("TargetUnit('player') return 'self'", "the GM command's target is One himself"), w(0.5)]


def gm_add(cmd, why):
    """A GM command at One himself (.additem, .quest add ...). FALLBACK, said."""
    return self_pick() + [say(cmd, "FALLBACK, setup: " + why), w(1), clear_target(), w(0.5)]


def T(att, text, p0, span, quote, since="p", mn=1, **kw):
    """A timed line: the window starts p0 s after his first attack start (the wire line `att`) and lasts `span` s."""
    return E(text, after=since, anchor=att, plus=p0, within=span, mn=mn, quote=quote, **kw)


def TS(att, spell, entry, p0, span, quote, since="p", **kw):
    """A cast: `X by Y` is both the cast start and the cast itself (triggered and self-cast spells write the second only)."""
    return E("%d by %d" % (spell, entry), after=since, anchor=att, plus=p0, within=span, mn=1, quote=quote, **kw)


def back_off(nm, mk="rg"):
    """Round r48: One is meant to walk backwards from the unit (GM on, facing it) until it is past CheckInteractDistance 4, so a
    spell of SpellRange 54 (5-30 yd: Boulder 21832) can land on him at the pull. Ends with a read `range far=true|false` at `mk`.
    Round r3 (ma-gizlock): the walk backwards never moves One. benilla's MoveBackwardStart/Stop sit behind the reference's
    hardware-event gate (`0x494a50`, benilla-ui script/input_verbs.rs `in_binding`): outside a key binding's body they are
    silently refused, and a card's Lua is not a binding body. w2-20261102-033117: `face` 8.0 yd at 02:32:09, the until ran its
    30 ticks to 02:32:25, the next `face` 8.0 yd again. Theradras's read came true only because she walked her own path away
    (r52 i2 `move 12201 walk to 27.9 83.2` at 03:09:52, the read 0.1 s later): the until is a wait on her walk, not a back-off.
    CheckInteractDistance 4 is 30 yd here (benilla script/inspect.rs INTERACT_DIST_SQ 30^2), not 28."""
    n = esc(nm)
    return [pick_alive(nm), w(0.5), FACE, w(0.5),
            until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
                  "if UnitName('target') == '%s' and not CheckInteractDistance('target', 4) then MoveBackwardStop() return true end "
                  "MoveBackwardStart() return false" % (n, n, n), every=0.5, mx=30,
                  c="a player's walk backwards, facing him, to past 28 yd (a SpellRange 54 spell needs 5-30 yd)"),
            lua("MoveBackwardStop() return 'stopped'"), w(0.5), mark(mk),
            lua("return 'range far=' .. tostring(UnitName('target') == '%s' and not CheckInteractDistance('target', 4))" % n), w(0.5)]


def range_premise(nm, mk="rg"):
    return E("range far=true", "lua", after=mk, within=3, mn=1, premise=True,
             quote="One stands past 28 yd of %s at the pull (a SpellRange 54 spell is castable only at 5-30 yd); otherwise cannot judge" % nm)


def stand_off(nm, spot, mk="rg"):
    """Round r3: One walks forward (`walk_to`, the runner's own walk, which moves him; MoveBackwardStart from a card's Lua does
    not, see `back_off`) to `spot`, a point out along the unit's facing, faces him and reads the band at `mk`: past
    CheckInteractDistance 2 (11.1 yd) and inside CheckInteractDistance 4 (30 yd), so a 5-30 yd spell (SpellRange 54, the
    server's GetCombatDistance, centre distance less both combat reaches) has its target. Read `range mid=true|false`, the
    two raw reads after it."""
    n = esc(nm)
    return [walk_to(spot[0], spot[1], "a player's walk out from his spot into the room, to stand 5-30 yd from him at the pull"),
            w(0.5), pick_alive(nm), w(0.5), FACE, w(0.5), mark(mk),
            lua("return 'range mid=' .. tostring(UnitName('target') == '%s' and not CheckInteractDistance('target', 2) "
                "and CheckInteractDistance('target', 4) ~= nil) .. ' in11=' .. tostring(CheckInteractDistance('target', 2)) "
                ".. ' in30=' .. tostring(CheckInteractDistance('target', 4))" % n,
                "the band read: past 11.1 yd (CheckInteractDistance 2) and inside 30 yd (CheckInteractDistance 4)"), w(0.5)]


def mid_premise(nm, mk="rg"):
    return E("range mid=true", "lua", after=mk, within=3, mn=1, premise=True,
             quote="One stands 11-30 yd from %s at the pull (a SpellRange 54 spell needs 5-30 yd of combat distance); otherwise cannot judge" % nm)


def fight_actions(guid, nm, entry, hold_s, mk="p", ranged=False, stand=None, stand_hold=0):
    """The pull and the melee hold: a hop to the spawn (GM on), the pull (`.gm off`, a GM hit as the fallback pull), the hold.
    `ranged`: One "backs off" past 30 yd before the pull (`back_off`; in fact a wait for the unit to walk away), so the boss
    opens with his 5-30 yd spell on the way in. `stand` (x, y): One walks out to that spot and pulls from 11-30 yd
    (`stand_off`), and keeps the spot `stand_hold` s after the pull before the melee hold walks him in."""
    pre = stand_off(nm, stand) if stand else (back_off(nm) if ranged else [])
    keep = [w(stand_hold, "One keeps his spot 11-30 yd off until the ranged spell's window is over; then the melee hold walks in")] \
        if stand and stand_hold else []
    return hop(".go creature %d" % guid, "%s: the pull is at his spawn" % nm) + pre + engage(nm, entry, mk) + \
        [w(1)] + keep + [pick_alive(nm), FACE, MELEE_ON, w(max(1.0, hold_s)), MELEE_OFF]


def premise_att(entry, nm, mk="p"):
    return E(LINE_ATT % entry, after=mk, within=14, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)


def ma_setup(hop_cmd, hop_why, name, seen, cls=None, keep=None, ticks=10, pre=(), extra=(), checks=(), text=None, lab=True):
    """Setup, a control step: GM and god on, out, unbound, a new instance by the hop; then (GM on) the lab proof at `name`; then
    (if `keep` is given) GM off and the tidy; then the card's Lua helpers and `extra`. `cls`: the world proof's class token."""
    after = list(pre)
    if lab:
        after += lab_proof(name)
    if keep is not None:
        after += player() + tidy(keep, ticks)
    after += [lua(LUA_QUEST, "the card's Lua helpers: the accept, the turn-in, the quest log, the monster-say record, the follow"),
              lua(LUA_READS, "the card's Lua reads: a pick and the read of it a frame later")] + list(extra)
    chk = []
    if cls:
        chk.append(world_proof(cls, "ai", "%s runs the module's class (a C++ world) or EventAI (a rows world): the line names the mode "
                                          "this run played" % name))
    chk += list(checks)
    return setup_step(hop_cmd, hop_why, seen, after, more_checks=chk,
                      text=text or "a new Maraudon instance at %s; what stands within 28 yd of him dies to GM hits; the world proof is taken" % name)


# ================================================================ ma-celebras-cursed (CC1-CC8)
def cursed_card():
    setup = ma_setup(".go creature 55104", "into the instance at the Cursed's spot (the long walk through Maraudon is not what is tested)",
                     CURSED, 12225, cls="celebras_the_cursedAI", keep=CURSED + "|" + FORCE,
                     extra=slot_read(1, "ci"),
                     checks=[idat(1, "ci", 0, "CC5: slot 1 is 0 before the Cursed dies (a premise of the death read); otherwise cannot judge", premise=True)],
                     text="a new Maraudon instance at the Cursed and his three Forces; what else stands near them dies to GM hits; the world proof is taken; slot 1 is read 0")
    att = LINE_ATT % 12225
    # review (SHEET 9.1): the `.gm off` of the pull is the only one; a second one before the mark `p` pulled him early and every
    # window anchored on `p` missed. A GM sees every unit, a VISIBILITY_OFF one too (Unit.cpp "GMs see ... all units"), so the
    # Redeemed is read only at GM off: r0 right after the pull, the forbid from `p` (the last GM-on hop is before it) to `fe`.
    a = hop(".go creature 55104", "the Cursed's spot: the pull, then the Redeemed is read at GM off") + engage(CURSED, 12225, "p") + \
        [w(1)] + read_two(REDEEMED, "r0", "trtred()") + \
        [pick_alive(CURSED), FACE, MELEE_ON, w(22), MELEE_OFF, w(0.5)] + \
        read_two(REDEEMED, "r1", "trtred()") + \
        [pick_alive(CURSED), FACE, MELEE_ON, w(8), mark("fe")]
    c = [premise_att(12225, "the Cursed"),
         E(LINE_ATT % 13743, after="p", within=12, mn=3,
           quote="CC7: the three Forces pull with him (`creature_groups` leader 55104, flags 2; read from the pull: a Force may start first)"),
         TS(att, 12747, 12225, 1, 3, "CC3: Entangling Roots 12747 on the victim at 2 s (`cc:82-83`; rows 1222502/1222503 `rows:36`)"),
         TS(att, 21807, 12225, 7, 3, "CC2: Wrath 21807 on a random attacker at 8 s (`cc:72-75`; `rows:35`)"),
         TS(att, 21968, 12225, 29, 4, "CC4: Corrupt Forces 21968 at 30 s (`cc:86-93`; `rows:37`, `:61-62`)"),
         T(att, "seen 13743 hp", 29, 7, "CC4: and a new Corrupt Force of Nature comes with it (the summoned 13743)"),
         E("redeemed=nil", "lua", after="r0", within=3, mn=1,
           quote="CC1: the Redeemed is not there while the Cursed lives, read at GM off (`inst:46-49` VISIBILITY_OFF; rows: despawned at +1 s, `rows:33`, `:94`)"),
         E("redeemed=nil", "lua", after="r1", within=3, mn=1, quote="CC1: and still not there 30 s into the fight"),
         F("seen 13716", after="p", before="fe",
           quote="CC1: no Celebras the Redeemed comes into view while the Cursed lives, One at GM off from the pull on (D2 either way)")]
    fight = Step("Fight", "the Cursed is pulled and held with his three Forces: Roots, Wrath, Corrupt Forces and a new Force; the Redeemed is not there (CC1-CC4, CC7)", a, c)

    a = player() + kill_around(CURSED, 24, why="FALLBACK: the Forces (the three and the summoned one) are not the card's: they die to GM hits so the Cursed alone dies to the kill") + \
        kill(CURSED, 12225, "d", dmg_for(12225)) + [w(3)] + slot_read(1, "i1d") + \
        [pick(REDEEMED, mx=12), w(1), mark("rr"), lua("return trtred()"), w(1), FACE] + zoom_out() + [shot("redeemed", watch={"entry": 13716}), w(1)]
    c = [idat(1, "i1d", 3, "CC5: his death sets slot 1 = 3 (`cc:57-61`, `inst:136-157`; rows `rows:57`)"),
         E("seen 13716 hp", after="d", within=8, mn=1, mx=1,
           quote="CC6: the Redeemed appears at his death, one of him (`inst:139-140` VISIBILITY_ON; rows respawn 55105, `rows:58`)"),
         F("seen 13716", after="s2", before="d", quote="CC1: and he does not appear before the Cursed is dead"),
         E("redeemed=Celebras the Redeemed", "lua", after="rr", within=3, mn=1, quote="CC6: and a player can pick him (a07's read)"),
         EYES("redeemed", "CC6: the Redeemed stands where the Cursed fell")]
    death = Step("Death", "the Forces die to GM hits, the Cursed to a gated kill: slot 1 = 3 and Celebras the Redeemed appears, one of him (CC5, CC6)", a, c)
    return finish(setup, [fight, death])


add("ma-celebras-cursed", "Celebras", "Maraudon: Celebras the Cursed, his three Forces, the Redeemed's appearance and slot 1 (CC1-CC8)", cursed_card(), 140, "both",
    header=["Measures CC1-CC8 (SHEET 1.4). The Cursed is pulled with his three Forces and held 31 s: Roots, Wrath, the Corrupt Forces cast and a "
            "new Force. The windows count from his first attack start. The Redeemed is read twice while the Cursed lives (`redeemed=nil`, "
            "a07's Lua, two passes: a Lua read after a select sees the old target). At his death the Forces die to GM hits (FALLBACK) so "
            "the Cursed alone is killed, slot 1 is read 3 and the Redeemed is picked. CC6 reads one `seen 13716` in d..d+8 on both worlds "
            "(D2: the way the Redeemed is kept away differs, not the result)."],
    timeout=420)


# ================================================================ ma-escort (CE1, CE3-CE16, CE20, CE22, CE23, GS1-GS3), ma-escort-timeout
def escort_setup(text):
    """The Forces and the Cursed die to GM hits (their fight is ma-celebras-cursed's), the Redeemed appears; the monster-say record
    starts; the world proof is taken at him. The Forces die at GM on, the Cursed at GM off (round r48). Ends with GM off, at his spot."""
    after = []
    for g in (55107, 55108, 55109):
        after += hop(".go creature %d" % g, "a Corrupt Force of Nature: it dies to a GM hit (the fight is ma-celebras-cursed's)") + \
            gm_kill(FORCE, 13743)
    # round r48: a GM sees every unit, the hidden Redeemed (C++ VISIBILITY_OFF) and the despawned one (rows) too, so a GM-on One
    # logged his one `seen 13716` at the entry and none at the Cursed's death (i1 02:14:19, i3 02:11:12). `.gm off` before the
    # kill takes him out of One's view ("gone"), and his appearance at kc is a fresh create, the player's view, on both worlds.
    after += hop(".go creature 55104", "the Cursed's spot: he dies to a GM hit (his fight is ma-celebras-cursed's)") + \
        player() + gm_kill(CURSED, 12225, "kc") + [w(2)]
    after += [lua(LUA_QUEST, "the card's Lua helpers: the accept, the turn-in, the quest log, the monster-say record, the follow"),
              lua(LUA_READS, "the card's Lua reads: a pick and the read of it a frame later"),
              lua("return trtwatch()", "the client's monster-say record starts before he speaks"),
              lua("return trtdel(17191) .. ' ' .. trtdel(17702) .. ' ' .. trtdel(17703)", "setup: the scepter and its two parts are not in the bags"),
              pick(REDEEMED, mx=12), w(1)] + lab_proof(REDEEMED)
    chk = [E("seen 13716 hp", after="kc", within=15, mn=1, premise=True,
             quote="the Redeemed appears at the Cursed's death (CC6), seen at GM off (a GM sees him hidden); otherwise cannot judge"),
           world_proof("celebrasSpiritAI", "ai", "CE23: the Redeemed runs the module's escort class (a C++ world) or EventAI (a rows world)")]
    return setup_step(".go creature 55107", "into the instance at the first Force: the Forces and the Cursed die to GM hits", 13743, after,
                      more_checks=chk, text=text)


def accept_actions():
    return [gm_pick(REDEEMED), w(1), mark("f0"), say(".npc info"), w(2), clear_target(), w(0.5)] + look(REDEEMED, friendly=True) + \
        [mark("a1"), click(55105), w(1.5), until("return trtaccept() == 'accepted'", every=2, mx=10, mk="acc"), w(2),
         gm_pick(REDEEMED), w(1), mark("f1"), say(".npc info"), w(2), clear_target(), w(0.5),
         mark("qa"), lua("return trtq()"), w(1)]


def accept_checks():
    return [E("npcFlags: 3.", "chat", after="f0", within=3, mn=1, premise=True,
              quote="before the accept the Redeemed is gossip and quest giver (npcFlags 3); otherwise cannot judge"),
            # round r48: the window was a1+30 and held the step 20 s past its last action (i1 "step Accept held 19.9 s"): the escort
            # unpaused at acc+5 (`cs:129-134`) and he said WP1 / WP3 out of One's hearing. The say is in `QuestAccepted` itself, so
            # the window is the click to the `.npc info` read 3 s after the accept (`f1`): no hold.
            E("You wish to learn of the stone? Follow me.", "chat", after="a1", before="f1", mn=1,
              quote="CE3: at the accept he says 8952 \"You wish to learn of the stone? Follow me.\" (`cs:122-127`, in the accept itself; rows `cr:107-113` delay 0)"),
            E("npcFlags: 0.", "chat", after="f1", within=3, mn=1, quote="CE4: and his npc flags are 0 during the escort (`npc_escortAI::Start`; rows `cr:111`)"),
            E("qlog done=nil", "lua", after="qa", within=3, mn=1, premise=True,
              quote="7046 is in the quest log and not done; otherwise cannot judge")]


def escort_card():
    setup = escort_setup("a new Maraudon instance; the Forces and the Cursed die to GM hits and the Redeemed appears; the world proof is taken at him")

    # ---- Legends: 7044 is taken and turned in (CE1, GS1)
    # round r48: option 1's condition 53502 is CONDITION_QUESTTAKEN 7044 with value2 1 = INCOMPLETE only (`Player.cpp`
    # IsCurrentQuest), so the menu is read with 7044 taken and the two parts NOT yet in the bags (i1 read it complete: options=0).
    a = gm_add(".quest add 7044", "7044 \"Legends of Maraudon\" is taken by a GM command (Cavindra gives it outside the dungeon)") + \
        player() + [walk_to(724.5, 78.0, "a player's walk into reach of him (2 yd)"), w(1)] + look(REDEEMED, friendly=True) + \
        [lua("return 'rv name=' .. tostring(UnitName('target')) .. ' dead=' .. tostring(UnitIsDead('target')) .. ' friend=' .. "
             "tostring(UnitIsFriend('player', 'target')) .. ' near=' .. tostring(CheckInteractDistance('target', 3))",
             "a diagnostic read (i3 r48: the click found no service at 1.6 yd): the client's view of him before the click"), w(0.5),
         click(55105), w(1.5), mark("g1"), lua(gossip_read("g1")), w(1), lua("CloseGossip() return 'closed'"), w(1)] + \
        self_pick() + [say(".additem 17703", "FALLBACK, setup: the two parts of the scepter are loot (CE2)"), w(1),
                       say(".additem 17702", "FALLBACK, setup: the two parts of the scepter are loot (CE2)"), w(1), clear_target(), w(0.5)] + \
        look(REDEEMED, friendly=True) + \
        [click(55105), w(1.5),
         mark("t44"), until("return trtturn() == 'rewarded'", every=2, mx=10), w(2),
         mark("q44"), lua("return trtq('Legends of Maraudon')"), w(1)] + look(REDEEMED, friendly=True) + \
        [click(55105), w(1.5), mark("o46"), lua("return trtoff()"), w(1), lua("CloseGossip() return 'closed'"), w(1)]
    c = [E("How can I find the two parts", "lua", after="g1", within=3, mn=1,
           quote="GS1: with 7044 taken and not complete the menu offers \"How can I find the two parts of your scepter?\" (base gossip 5349 / "
                 "condition 53502: QUESTTAKEN 7044, value2 1 = incomplete)"),
         E("At last, I am free of the corruption", "lua", after="g1", within=3, mn=1,
           quote="GS4: before 7046 his text is 6354 / 8925 \"At last, I am free of the corruption...\" (gossip_menu 5349: no other condition fits; 230 point 12)"),
         E("qlog absent", "lua", after="q44", within=3, mn=1, quote="CE1: 7044 is turned in to the Redeemed (the log no longer has it)"),
         E("first=The Scepter of Celebras", "lua", after="o46", within=3, mn=1, quote="CE1: and he offers 7046 \"The Scepter of Celebras\" (prev quest 7044)")]
    legends = Step("Legends", "7044 is taken and his menu read; the two parts come and 7044 is turned in to the Redeemed; the next quest is read (CE1, GS1)", a, c)

    # ---- Accept
    accept = Step("Accept", "One takes 7046: he says \"You wish to learn of the stone? Follow me.\" and loses his gossip and quest flags (CE3, CE4)",
                  accept_actions(), accept_checks())

    # ---- Tome: the follow to the stone, the tome, the emote, the click (CE5-CE13)
    # round r48: on i1 the follow began 20 s late (the Accept hold), he said WP3 out of hearing and the until ran its 120 s; it now
    # also ends on the stone's line, and the waits count from the follow's start (`fl`), not from a late mark.
    a = [sel(REDEEMED), w(1), mark("fl"),
         until("if trtheard('Read this tome') then return true end return trtfollow('Please do as I instruct you', '%s')" % HOP_REDEEMED,
               every=3, mx=40, c=STALL),
         mark("hd"), lua("return 'heard1=' .. tostring(trtheard('For so long I have drifted'))"), w(1),
         wait_for("chat", "Read this tome I have placed", 150, after="fl"), mark("rd"), w(2),
         mark("g0"), say(".gobject info 32917"), w(2),
         wait_for("chat", "begins to channel his energy", 150, after="fl"), mark("em"),
         walk_to(652.5, 77.0, "a player's walk 2.9 yd north of the tome, clear of him"), w(1),
         mark("tk"), click_obj_entry(178965), w(12), mark("te")]
    c = [E("heard1=true", "lua", after="hd", within=3, mn=1,
           quote="CE5: at WP1 he says 8953 \"For so long I have drifted in my cursed form...\" (`cs:75`; rows `cr:46`; the client's monster-say record, "
                 "since the line comes before the follow)"),
         # round r48: `within=130` held the step to fl+130; the step's end `te` bounds them instead.
         E("Please do as I instruct you", "chat", after="fl", before="te", mn=1, quote="CE6: at WP3 he says 8954 \"Please do as I instruct you\" to the player (`cs:81-82`; `cr:47`)"),
         E("Read this tome I have placed before you", "chat", after="fl", before="te", mn=1,
           quote="CE7: 4 s on he says 8950 \"Read this tome I have placed before you, and speak the words aloud.\" (`cs:157`; `cr:77`)"),
         # round r52: `.gobject near` lists every GO of the grid with no spawned check (GridNotifiers.h:1425), so the DB tome 1371690
         # (spawntime -60, `cr:203`) is listed on both worlds before it is spawned and after it is used (i1 and i3 03:12:03 / 03:11:19).
         # What a player sees is the client's create and destroy of entry 178965: the C++ summon (i1 go+ 03:11:46.987, guid 7003998)
         # or the rows respawn of 1371690 (i3 go+ 03:11:03.077). The GM saw the unspawned DB tome at the entry (go+ before kc, go- at
         # the GM off), so the windows start at `fl`, long after it.
         E("go+ 178965", after="fl", before="tk", mn=1,
           quote="CE8: the tome appears beside the stone (`cs:161` a summon; rows the DB tome 1371690 respawned, `cr:78`; the client's create of 178965)"),
         E("GO State: 1", "chat", after="g0", within=3, mn=1, premise=True, quote="CE10: the staff creator 32917 is closed before WP6; otherwise cannot judge"),
         E("begins to channel his energy", "chat", after="fl", anchor="Read this tome I have placed", anchor_log="chat", plus=0, within=6, mn=1,
           quote="CE9: the emote \"begins to channel his energy, focusing on the stone\" 2 s after 8950 (`cs:157-166`, phases 2-4 at 1 s each; "
                 "rows `cr:79` under 349013; D11)"),
         E("Shal myrinan ishnu daldorah", "chat", after="tk", within=7, mn=1,
           quote="CE11: the player says the words after the tome's click (`cs:211-228`; rows `cr:98-101`)"),
         E("Together, the two parts shall become one", "chat", after="tk", within=10, mn=1,
           quote="CE12: a second on he says 8948 \"Together, the two parts shall become one, once again.\" and walks on (`cs:178`, `:182`; `cr:86-87`)"),
         # round r52: the C++ deletes its summon (`pGo->Delete()`, `cs:216`: off the map); the rows tome is a goober with a charge,
         # despawned by its use (state 1 -> 0, then off for its respawn, which never comes: spawntime -60). For the player both are
         # the same: the client destroys 178965 about 2 s after the Opening hit (i1 go- 03:12:01.058, i3 go- 03:11:17.132).
         E("go- 178965", after="tk", before="te", mn=1,
           quote="CE11: and the tome is gone after the reading: the client loses it (`cs:211-228` deletes the summon; rows `cr:98-101`, the used tome despawns)"),
         F("go+ 178965", after="tk", before="te",
           quote="CE11: and no tome comes (back) after the click while One stands there"),
         F("21916 by 13716", after="rd", before="te", quote="CE13: the channel spell 21916 is never cast (`cs:33` unused, `cs:165` commented)")]
    tome = Step("Tome", "One follows him to the stone: he speaks, the tome stands, the emote; One clicks the tome, says the words and he answers (CE5-CE13)", a, c)

    # ---- Stone: the stone line and the blue aura, the creator opens (CE14, CE15, CE22)
    a = [sel(REDEEMED), w(1), mark("w5"),
         until("return trtfollow('Celebras the Redeemed: Shal myrinan ishnu daldorah', '%s')" % HOP_REDEEMED, every=3, mx=30, c=STALL),
         mark("sh"), lua("return 'stone line heard=' .. tostring(trtheard('Celebras the Redeemed: Shal myrinan ishnu daldorah'))",
                         "the record names the speaker: the player's own words at the tome are the same text (CE11), only his count"), w(1),
         mark("au"), say(".gobject near 20"), w(2),
         until("return trtfollow('My scepter will once again become whole', '%s')" % HOP_REDEEMED, every=3, mx=30, c=STALL),
         mark("gd"), lua("return 'scepter line heard=' .. tostring(trtheard('Celebras the Redeemed: My scepter will once again become whole'))",
                         "round r63: he can say it before the Stone step starts (i3 04:58:01.275, w5 04:58:02.007), so the record asks the chat memory"),
         w(1.5), mark("g2"), say(".gobject info 32917"), w(3), FACE] + zoom_out() + [shot("stone", watch={"object": 32917}), w(1)]
    c = [E("stone line heard=true", "lua", after="sh", within=3, mn=1, quote="CE14: at WP5 he says 8949 \"Shal myrinan ishnu daldorah...\" at the stone (`cs:92-99`; `cr:66-68`)"),
         E("Celebras Blue Aura", "chat", after="au", within=3, mn=1, quote="CE14: and the Celebras Blue Aura stands on the stone (the DB one, guid 1262070, respawned for 6 min; MA2 2478ecacb and ma-rows-3 dropped the 12 s summoned one, D10)"),
         E("scepter line heard=true", "lua", after="gd", within=3, mn=1, quote="CE15: at WP6 he says 8955 \"My scepter will once again become whole!\" (`cs:103-107`; `cr:69-70`)"),
         E("GO State: 0", "chat", after="g2", within=3, mn=1, quote="CE15: and the staff creator 32917 opens (`cs:103-107`; `cr:70`)"),
         EYES("stone", "CE22: the stone scene: the blue aura on the stone and the opened creator")]
    stone = Step("Stone", "One follows him on: the stone line and the blue aura, then \"My scepter will once again become whole!\" and the opened creator (CE14, CE15, CE22)", a, c)

    # ---- End: the credit at the end of the path, the turn-in (CE16, CE20)
    a = [sel(REDEEMED), w(1),
         until("return trtfollow(nil, '%s')" % HOP_REDEEMED, every=3, mx=40, mk="end", c=STALL),
         w(2), mark("qc"), lua("return trtq()"), w(1), gm_pick(REDEEMED), w(1), mark("f2"), say(".npc info"), w(2), clear_target(), w(0.5)] + \
        look(REDEEMED, friendly=True) + \
        [mark("t46"), click(55105), w(1.5), until("return trtturn() == 'rewarded'", every=2, mx=10), w(2),
         mark("q46"), lua("return trtq()"), w(1)] + bag(17191, "17191", "b46")
    c = [E("qlog done=1", "lua", after="qc", within=3, mn=1, quote="CE16: 3 s after WP13 7046 is done (`cs:185`, `:191`; rows `cr:51`, `:71`, `:88-89`)"),
         E("npcFlags: 3.", "chat", after="f2", within=3, mn=1, quote="CE16: and he has his gossip and quest flags back (npcFlags 3)"),
         E("qlog absent", "lua", after="q46", within=3, mn=1, quote="CE20: 7046 is turned in (the log no longer has it)"),
         E("bag 17191=1 end", "lua", after="b46", within=3, mn=1, quote="CE20: and the Scepter of Celebras 17191 is in the bags")]
    end = Step("End", "One follows him to the end of the path: 7046 is done and his flags are back; One turns it in and gets the Scepter of Celebras (CE16, CE20)", a, c)

    # ---- Lost: the menu after the turn-in, and the lost scepter (GS2, GS3)
    a = look(REDEEMED, friendly=True) + [click(55105), w(1.5), mark("g2m"), lua(gossip_read("g2m")), w(1),
                                       lua("return trtdel(17191)", "the scepter is thrown away by the player (PickupContainerItem + DeleteCursorItem)"), w(1),
                                       lua("CloseGossip() return 'closed'"), w(1)] + look(REDEEMED, friendly=True) + \
        [click(55105), w(1.5), mark("g3"), lua(gossip_read("g3")), w(1),
         mark("ls"), lua("return trtopt('lost my Scepter')"), w(6)] + bag(17191, "17191", "b3")
    c = [E("Please explain how the scepter works", "lua", after="g2m", within=3, mn=1, quote="GS2: with 7046 rewarded the menu offers \"Please explain how the scepter works.\" (base 5349 / 53492)"),
         E("Thank you for what you have done", "lua", after="g2m", within=3, mn=1,
           quote="GS4: with 7046 rewarded his text is 6373 / 8926 \"Thank you for what you have done...\" (condition 53493, the highest that fits; 230 point 12)"),
         E("Please tell me more about Maraudon", "lua", after="g2m", within=3, mn=1, quote="GS2: and \"Please tell me more about Maraudon.\""),
         E("lost my Scepter", "lua", after="g3", within=3, mn=1, premise=True, quote="the scepter is gone from the bags: the menu offers \"Celebras, I lost my Scepter...\" (base 53501); otherwise cannot judge"),
         E("bag 17191=1 end", "lua", after="b3", within=3, mn=1, quote="GS3: the option makes a new scepter (`gossip_scripts` 53500, spell 21939 at +3 s)")]
    lost = Step("Lost", "his menu after the turn-in; One throws the scepter away and asks for a new one (GS2, GS3)", a, c)
    return finish(setup, [legends, accept, tome, stone, end, lost])


def click_obj_entry(entry, c=None):
    """A click on a game object by its entry (the C++ summons the tome, the rows spawn it: no common guid)."""
    return A({"click": {"object_entry": entry}}, c)


add("ma-escort", "Celebras", "Maraudon: the escort of 7046 The Scepter of Celebras, the tome, the stone, the menus and the lost scepter (CE1, CE3-CE16, CE20, CE22, GS1-GS3)",
    escort_card(), 420, "both",
    header=["Measures CE1, CE3-CE16, CE20, CE22, CE23 and GS1-GS3 (SHEET 1.5, 1.7). a41's reads are kept (npcFlags, trtfollow, the tome click by object "
            "entry, the monster-say record, GO State). Setup: the Forces and the Cursed die to GM hits (their fight is ma-celebras-cursed's) and "
            "the Redeemed appears; the quests 7044 and 7046 are absent by [setup]. Everything after the Setup runs at GM off. DEVIATIONS "
            "from SHEET 5.1: CE5 is read from the client's monster-say record (the line comes before the follow starts), the tome's "
            "appearance and absence (CE8, CE11) are the client's create and destroy of 178965 on the wire (round r52: `.gobject near` lists "
            "the unspawned DB tome on both worlds), and the Lost step opens the menu twice (the frame is stale after the item is deleted)."],
    setup={"quests_absent": [7044, 7046]}, timeout=900)


def timeout_card():
    setup = escort_setup("a new Maraudon instance; the Forces and the Cursed die to GM hits and the Redeemed appears; the world proof is taken at him")
    accept = Step("Accept", "One takes 7046: he says \"You wish to learn of the stone? Follow me.\" (CE3)",
                  player() + [walk_to(724.5, 78.0, "a player's walk into reach of him (2 yd)"), w(1)] + accept_actions(), accept_checks())

    # round r48: `within=130` after fl2 held the step to fl2+130, so the `gn` read came after his 60 s respawn (i1: gone 02:16:44,
    # read 02:17:41 alive). The step's end `gp` bounds the windows; the wire `gone 13716` reads his going at its moment.
    a = [sel(REDEEMED), w(1), mark("fl2"),
         until("return trtfollow('Read this tome', '%s')" % HOP_REDEEMED, every=3, mx=40, c=STALL),
         mark("rd2"), w(3), FACE] + zoom_out() + [shot("tome_unread", watch={"object_entry": 178965}), w(40), mark("gp"), say(".gps", GPS), w(2)]
    c = [E("Read this tome I have placed before you", "chat", after="fl2", before="gp", mn=1, premise=True,
           quote="CE7: he reached the stone and said 8950 \"Read this tome...\" (the tome waits); otherwise cannot judge"),
         E("begins to channel his energy", "chat", after="fl2", anchor="Read this tome I have placed", anchor_log="chat", plus=0, within=6, mn=1,
           quote="CE9: and the emote \"begins to channel his energy\" 2 s after 8950 (`cs:157-166`; the tome is unread)"),
         E("gone 13716", after="rd2", before="gp", mn=1,
           quote="CT1: he leaves One's sight about 30 s after the emote (C++ 30 s wait then `DisappearAndDie`, `cs:171-175`, i1 emote+32 s; "
                 "rows 1371621 `cr:80-85`); the window is rd2..gp, about rd2+44 (rd2 is at 8950 or a poll later)"),
         F("Together, the two parts shall become one", "chat", after="fl2", before="gp",
           quote="CT4: he does not walk on when nobody reads the tome (no 8948; rows no 1371622)")]
    unread = Step("Unread", "One follows him to the stone and does not read the tome; about 30 s after the emote he goes (CE7, CE9, CT1, CT4)", a, c)

    a = [sel(REDEEMED), w(1), mark("gn"), lua("return trtgone()"), w(1),
         mark("q2"), lua("return trtq()"), w(1),
         mark("rbq"), until("if UnitName('target') ~= 'Celebras the Redeemed' then TargetByName('Celebras the Redeemed', true) end "
                            "return UnitName('target') == 'Celebras the Redeemed'", every=4, mx=20, mk="rb"), w(1),
         gm_pick(REDEEMED), w(1), mark("f3"), say(".npc info"), w(2), clear_target(), w(0.5)]
    c = [E("gn redeemed=gone", "lua", after="gn", within=3, mn=1,
           quote="CT1: about 30 s after the emote he is gone (C++ `ResetEscort` -> `DisappearAndDie`, `cs:171-175`; rows 1371621, `cr:80-85`)"),
         E("qlog done=nil", "lua", after="q2", within=3, mn=1, quote="CT2: the quest stays in the log, not done (neither side fails it)"),
         E("npcFlags: 3.", "chat", after="f3", within=3, mn=1, quote="CT3: he is back with his gossip and quest flags (C++ `ResetEscort` -> `DisappearAndDie`, `ScriptedEscortAI.cpp:345`; both: his 60 s respawn, 230 point 9)")]
    back = Step("Back", "he is gone after the timeout, the quest stays, he comes back with his flags (CT1-CT3)", a, c)

    a = [lua("for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == 'The Scepter of Celebras' then SelectQuestLogEntry(i) "
             "SetAbandonQuest() AbandonQuest() return 'abandoned' end end return 'not in the log'", "the player abandons 7046"), w(1),
         mark("ab"), lua("return trtq()"), w(1),
         say(HOP_REDEEMED, "FALLBACK: next to him again (both worlds respawn him at his spot; the walk back is not what is tested)"), w(3)] + \
        look(REDEEMED, friendly=True) + \
        [mark("a2"), click(55105), w(1.5), until("return trtaccept() == 'accepted'", every=2, mx=10, mk="acc2"), w(3), mark("e2")]
    c = [E("qlog absent", "lua", after="ab", within=3, mn=1, premise=True, quote="7046 is abandoned; otherwise cannot judge"),
         E("You wish to learn of the stone? Follow me.", "chat", after="a2", before="e2", mn=1,
           quote="CT6: a second escort after the return: abandon 7046, accept again, 8952 again (C++ a respawned AI; rows 349006 cleared)")]
    again = Step("Again", "One abandons 7046 and takes it again: he says the line again (CT6)", a, c)
    return finish(setup, [accept, unread, back, again])


add("ma-escort-timeout", "Celebras", "Maraudon: the escort's tome left unread, the timeout and a second escort (CE7, CE9, CT1-CT4, CT6)", timeout_card(), 260, "both",
    header=["Measures CE7, CE9, CE23, CT1-CT4 and CT6 (SHEET 1.6). 7044 is rewarded and 7046 absent by [setup] (a41's form). One follows him to the "
            "stone and never reads the tome: about 30 s after the emote he is gone (the wire `gone 13716` in Unread; the read is a two-pass select, about rd2+48), the quest stays "
            "in the log, he comes back (80 s at most). The second escort starts from a GM hop next to him (FALLBACK). CT5 (the tome stays on "
            "C++) is module defect 2 and is not read."],
    setup={"quests_rewarded": [7044], "quests_absent": [7046]}, timeout=720)


# ================================================================ ma-larva (LV1, LV4, LV6; NX13)
SPEWER = ".go xyz 935.5 -372.0 -50.4 349"  # by the larva spewer 32892 (937.8 -378.8 -50.3)
SPEWER_GUID = 32892  # the Larva Spewer's spawn (gameobject guid), the camera's subject for LV3


def larva_card():
    setup = ma_setup(".go creature 54445", "into the instance at Noxxion (the world proof is taken at him), then by the spewer", "Noxxion", 13282,
                     cls="boss_noxxionAI",
                     extra=hop(SPEWER, "by the larva spewer 32892 and the Spewed Larva (933.8 -375.6)") + player() + tidy("Spewed Larva", 12) +
                     aura_info("Spewed Larva", "lv") + read_two("Spewed Larva", "l0", "trtlarva()"),
                     checks=[E("id: 21862 eff: 0 type: ", "chat", after="lv", within=3, mn=1,
                               quote="LV6: the larva carries Radiation 21862 (the template aura)"),
                             E("larva=alive", "lua", after="l0", within=3, mn=1, premise=True, quote="the larva stands by the spewer; otherwise cannot judge")],
                     text="a new Maraudon instance; the world proof is taken at Noxxion; One stands by the larva spewer, what else is near dies to GM hits")

    def spew(mk, rd, n):
        # LV3: the spewer's custom animation is not on the wire (trt logs no GO anim line), so it is read by eyes: a shot of the
        # spewer before the kill (the idle loop) and one at the spew, right after the death line, the camera on GameObject 32892.
        idle, sp = "%si" % mk, "%ss" % mk
        a = zoom_out() + [shot(idle, "LV3: the spewer idle before the kill, the picture the spew is compared with", watch={"object": SPEWER_GUID}), w(0.5)] +             kill("Spewed Larva", 13533, mk, dmg_for(13533)) +             [shot(sp, "LV3: the spewer at the spew, right after the larva's death line", watch={"object": SPEWER_GUID}), w(4)] +             read_two("Spewed Larva", rd, "trtlarva()")
        # round r48 (after the ma-rows apply): the C++ drops the corpse at +2 s and makes him anew at the spewer at +3.6 s
        # (`gone`, then `seen 13533 hp`, i1 02:17:58 / 02:18:00); the rows revive the same object at +3.6 s, so the wire has
        # `hp+ 13533 <full>` and no gone/seen (w1 02:30:23.5 -> 02:30:27.1, i3 the same). Both are his return; a form, no D.
        c = [E("seen 13533 hp", any_=["hp+ 13533"], after=mk, within=8, mn=1,
               quote="LV1 (kill %d): the larva comes back 4 s after its death while the spewer works: made anew (C++ `inst:122-131`) or revived "
                     "where he lay (rows `rows:105`, `:93`); he is dead at the mark, so any hp+ is the revive" % n),
             E("larva=alive", "lua", after=rd, within=3, mn=1, quote="LV1 (kill %d): and it is alive 7 s after the kill" % n),
             EYES(sp, "LV3 (kill %d): at the larva's death the spewer plays its custom animation, the spewing (C++ `instance_maraudon.cpp:178`, "
                      "SendGameObjectCustomAnim in SpewLarva, `:172-181`; rows 1353303 step 0, PLAY_CUSTOM_ANIM 89 on GameObject 32892 under 43001): "
                      "the shot %s differs from the idle shot %s; read by eyes" % (n, sp, idle))]
        return a, c

    a, c = spew("k1", "v1", 1)
    first = Step("Spew", "the larva is killed: the spewer spews and it comes back there (LV1, LV3)", a, c)
    a, c = spew("k2", "v2", 2)
    again = Step("Again", "killed again: the spewer spews again and it comes back again (LV1, LV3)", a, c)

    a = [pick_alive("Spewed Larva", mx=14), w(0.5), mark("d3"),
         say(".debug instancedata 0 3", "FALLBACK: the disarm by GM; lock 99 is not One's (LV5)"), w(2)] + \
        kill("Spewed Larva", 13533, "k3", dmg_for(13533)) + [w(3), mark("gps"), say(".gps", GPS), w(1)] + slot_read(0, "i0") + [w(3)] + \
        read_two("Spewed Larva", "v3", "trtlarva()")
    c = [idat(0, "i0", 3, "LV4: slot 0 = 3 after the write (the disarm's value; stored the same on both worlds)"),
         E("larva=none", "lua", any_=["larva=dead"], after="v3", within=3, mn=1,
           quote="LV4: slot 0 = 3 stops the larva for good: none, or only the corpse (`inst:77-87`; rows `rows:105-107` gated; D14)"),
         F("larva=alive", "lua", after="v3", within=3, quote="LV4: and no living larva stands by the spewer after the kill (D14 either way)")]
    stopped = Step("Stopped", "slot 0 is written 3 and the larva is killed: it does not come back (LV4)", a, c)
    return finish(setup, [first, again, stopped])


add("ma-larva", "Larva", "Maraudon: the larva spewer, its spewing, the Spewed Larva's return and slot 0 = 3 (LV1, LV3, LV4, LV6)", larva_card(), 140, "both",
    header=["Measures LV1, LV3, LV4 and LV6 (SHEET 1.8); LV3, the spewer's custom animation at each spew, is read by eyes (trt's wire log "
            "has no GO anim line): a shot of the spewer before each kill and one at the spew; the world proof is taken at Noxxion (NX13), the instance script has no unit of its own. Slot 0 is "
            "read only at 3 (never at 1: D1). The write `.debug instancedata 0 3` stands in for the disarm (LV5, lock 99). The larva is read by a "
            "two-pass pick (`larva=alive|dead|none`). D14: after the write a C++ world without the as_rows may respawn the larva and drop it at "
            "once, so the clause takes `none` or `dead` and forbids `alive` only."],
    timeout=420)


# ================================================================ ma-vines (VV1-VV3, VV5; NX13)
POOL = ".go xyz -1516.6 2740.0 85.3 1"  # the orange crystal pool's focus 178907 (base dump: map 1, 85.25), not in the instance
VINE = ".go xyz 941.8 -133.6 -61.1 349"  # 3 yd from the corrupted vine 32907


def vines_card():
    setup = ma_setup(".go creature 54445", "into the instance at Noxxion (the world proof is taken at him)", "Noxxion", 13282, cls="boss_noxxionAI",
                     extra=gm_add(".quest add 7041", "7041 \"Vyletongue Corruption\" (the Alliance form of the quest) is taken by a GM command (its giver is outside the dungeon)") +
                     [lua(BAG_COUNT + "if trtcount(17693) == 0 then SendChatMessage('.additem 17693', 'SAY') return 'vial added' end return 'vial in the bags'",
                          "FALLBACK, setup: the Coated Cerulean Vial 17693 is 7041's source item"), w(2)],
                     text="a new Maraudon instance; the world proof is taken at Noxxion; quest 7041 is taken, the coated vial is in the bags")

    # review (SHEET 9.1): 21885 is TARGET_FOCUS_OR_SCRIPTED_GAMEOBJECT (40): the server takes the nearest scripted object (178905),
    # no cursor is raised and a right-click on the trap has nothing to do (a stop of the run). The item use alone casts it. Before
    # each item cast nothing stands in reach (the sweep) and One wears Divine Shield (a hit aborts an item cast, the ST rule).
    shield = gm_add(".aura 642", "Divine Shield on One: a hit cannot abort the item's cast (the ST round 2 rule)")
    unshield = gm_add(".unaura 642", "the shield goes: the Scion's spells land on One again")
    a = hop(POOL, "the orange crystal pool beside the dungeon's portal (base dump: its focus stands on map 1)") + player() + tidy("", 10) + shield + \
        [mark("fv"), lua("return trtuse(17693)", "the player uses the Coated Cerulean Vial at the pool"), w(6)] + bag(17696, "17696", "bv")
    c = [E("21884 by player", "wire", after="fv", within=7, mn=1, premise=True, quote="the vial is used at the pool (Collect Orange Crystal Liquid 21884); otherwise cannot judge"),
         E("bag 17696=1 end", "lua", after="bv", within=3, mn=1, quote="VV1: the coated vial at the pool gives the Filled Cerulean Vial 17696 (base 21884)")]
    vial = Step("Vial", "One fills the coated vial at the orange pool (VV1)", a, c)

    a = hop(VINE, "3 yd from the corrupted vine 32907") + player() + tidy("", 20) + shield + \
        [mark("hv"), lua("return trtuse(17696)", "the player uses the Filled Cerulean Vial: the server takes the nearest corrupted vine (target 40)"),
         wait_for("wire", "21885 by player", 6, after="hv"), w(1)] + unshield + \
        [mark("g3"), say(".gobject near 10"), w(2), pick_alive("Noxxious Scion", mx=10), w(1)]
    c = [E("21885 by player", "wire", after="hv", within=6, mn=1, premise=True, quote="the Heal Vylestem Vine 21885 is cast on the vine; otherwise cannot judge"),
         E("seen 13696 hp", after="hv", within=8, mn=1, quote="VV2: the trap 21883 summons a Noxxious Scion (base)"),
         # round r48: the healed vine stands on the caster's trap spot 939.8 -139.4 (wire `go+ 178904`, i2 02:33:19 and w1 02:36:36),
         # 6.1 yd from One at 941.8 -133.6, so `.gobject near 5` never listed it on either world; 10 yd takes it (the vines of map 349
         # stand >= 45 yd apart, so VV3's read still sees only this vine).
         E("go+ 178904", after="hv", within=4, mn=1, quote="VV2: the healed vine 178904 is made where the corrupted one was healed (the client's view; base 21883)"),
         E("Healed Celebrian Vine", "chat", after="g3", within=3, mn=1, quote="VV2: and the healed vine 178904 stands there (base 21883; name 230 point 8)"),
         # round r48: the client loses the corrupted vine 2.0 s after the hit on both worlds (`go- 178905`, i2 02:33:21.6, w1 02:36:38.9),
         # the trap's charge spent. `.gobject near` walks the grid with no spawned check (GridNotifiers.h AllGameObjectsInRange), so it
         # still lists a vine despawned for its respawn (3600 s) and not one taken off the map (AddObjectToRemoveList: `inst:186-193`,
         # rows cmd 41 alike). i2 listed none, w1 listed 32907 after the ma-rows apply: the take-off did not happen there (D6).
         E("go- 178905", after="hv", within=4, mn=1, quote="VV3: the corrupted vine leaves the player's sight after the heal (both worlds, the trap's charge)"),
         F("Vylestem Vine", "chat", after="g3", within=3,
           quote="VV3 (D6): the corrupted vine 178905 is off the map after the heal, not only despawned for its respawn (`inst:186-193`); "
                 "a red rows run here is a rows defect")]
    heal = Step("Heal", "the filled vial heals the corrupted vine 32907: a healed vine and a Noxxious Scion, the corrupted vine is gone (VV2, VV3)", a, c)

    a = [pick_alive("Noxxious Scion", mx=10), w(0.5), FACE, MELEE_ON, mark("sc"), w(24), MELEE_OFF] + \
        kill("Noxxious Scion", 13696, "ks", dmg_for(13696)) + [w(2), mark("qs"), lua("return trtqo('Vyletongue Corruption')"), w(1)]
    c = [E("21068 by 13696", any_=["5413 by 13696"], after="sc", within=25, mn=1,
           quote="VV4: the Scion casts Corruption 21068 (range 0-30, every 14-21 s) or Noxious Catalyst 5413 (0-5 yd, every 30-45 s) on One "
                 "(base 1369601-1369602, 230 point 6)"),
         E("1/8", "lua", after="qs", within=3, mn=1, quote="VV5: the Scion's death counts for 7041 (13696 x8: 1/8; base `quest_template`)")]
    scion = Step("Scion", "the Noxxious Scion is held 24 s and dies: his spells, and 7041 counts him (VV4, VV5)", a, c)
    return finish(setup, [vial, heal, scion])


add("ma-vines", "Vyletongue", "Maraudon: the corrupted vines, the filled vial and the Noxxious Scion (VV1-VV5)", vines_card(), 190, "both",
    header=["Measures VV1-VV5 (SHEET 1.9); the world proof is taken at Noxxion (NX13). DEVIATION from SHEET 5.1: the orange crystal pool's "
            "focus (gameobject_template 178907) stands on MAP 1 in the base dump (-1516.6 2740.0 85.3; 230 point 7: none on map 349), so the "
            "vial is filled by a hop out of the dungeon (FALLBACK) and the card goes back into the bound instance by a hop to the vine. The "
            "first run decides whether the cast of 21884 lands there (a premise on `21884 by player`). 21885 takes the nearest scripted "
            "object itself (target 40): the item use alone casts it, no click (review). Before each item cast the sweep clears the reach and "
            "One wears Divine Shield 642 (FALLBACK). VV3 is D6: a red rows run there is a rows defect. VV4: the Scion is held 24 s (his "
            "Corruption repeats every 14-21 s)."],
    timeout=540)


def quest_7044(item):
    """7044 "Legends of Maraudon" in the log (its two parts are quest drops: 230 point 15) and the part not in the bags."""
    return gm_add(".quest add 7044", "7044 \"Legends of Maraudon\" is taken by a GM command (Cavindra gives it outside the dungeon)") + \
        [lua("return trtdel(%d)" % item, "setup: the part is not in the bags, so the quest wants it"), w(1)]


def loot_part(name, item, mk):
    """The player loots the corpse (auto-loot on, a right-click on it), then the bag is counted at `mk`."""
    return [lua(AUTO_LOOT % ("1", "on"), "the player's shift-click loot"), w(0.5), click(name), w(3)] + bag(item, str(item), mk) + \
        [lua(AUTO_LOOT % ("0", "off"))]


# ================================================================ ma-noxxion (NX1-NX7, NX9, NX11, NX13)
NOX = "Noxxion"
SPAWN = "Noxxion's Spawn"


def noxxion_card():
    setup = ma_setup(".go creature 54445", "into the instance at Noxxion", NOX, 13282, cls="boss_noxxionAI", keep=NOX,
                     extra=quest_7044(17702),
                     text="a new Maraudon instance at Noxxion; what stands within 28 yd of him dies to GM hits; the world proof is taken; 7044 is taken")
    att = LINE_ATT % 13282
    a = fight_actions(54445, NOX, 13282, 13.5)
    c = [premise_att(13282, "Noxxion"),
         TS(att, 21687, 13282, 6, 3, "NX1: Toxic Volley 21687 at 7 s (`nx:95-96`; rows 1328201, `rows:41`)"),
         TS(att, 22916, 13282, 15, 3, "NX2: Uppercut 22916 at 16 s (`nx:104-105`; `rows:42`)")]
    fight = Step("Fight", "Noxxion is pulled and held: Toxic Volley and Uppercut (NX1, NX2)", a, c)

    a = [wait_for("wire", "seen 13456 hp", 12, after="s2"), mark("s"), w(2), sel(NOX), w(1), mark("na"), lua("return trtnox()"), w(1)] + \
        zoom_out() + [shot("aside", watch={"entry": 13282}), w(1)]
    for _ in range(5):
        a += [pick_alive(SPAWN, mx=8), w(0.5), say(GM_HIT % 1000, "FALLBACK: the Spawn are not the card's: five GM hits"), w(1)]
    c = [E("seen 13456 hp", after="s2", within=20, mn=5, quote="NX5: five Noxxion's Spawn come (`nx:62-67`, `:119-120`; rows `rows:74-78`)"),
         E("nox=aside", "lua", after="na", within=3, mn=1, quote="NX3: at 19 s he stands aside: friendly and not selectable (`nx:113-116`; `rows:71-72`)"),
         EYES("aside", "NX4: his other shape 11686 while aside (`nx:117`; `rows:73`)"),
         E(LINE_ATT % 13456, after="s2", within=20, mn=3,
           quote="NX9 (D5): the Spawn attack at once (`nx:66` AttackStart; rows by range on a ring at 8 yd)"),
         F("21687 by 13282", after="s", within=13, quote="NX7: no Toxic Volley while he is aside (`nx:81-86`; phase mask 2)"),
         F("22916 by 13282", after="s", within=13, quote="NX7: and no Uppercut while he is aside")]
    aside = Step("Aside", "at 19 s he stands aside: not hostile, his other shape, five Spawn that die to GM hits (NX3, NX4, NX5, NX7, NX9)", a, c)

    a = [mark("nbq"), until("if UnitName('target') ~= 'Noxxion' then ClearTarget() TargetByName('Noxxion', true) return false end "
                            "return UnitCanAttack('player', 'target') and true or false", every=1, mx=12, mk="nb"),
         w(1), mark("b"), lua("return trtnox()"), w(1), pick_alive(NOX, mx=8), FACE, MELEE_ON, w(14), MELEE_OFF]
    c = [E("nox=hostile", "lua", after="b", within=3, mn=1,
           quote="NX6: 15 s on he is back: hostile and selectable (`nx:71-79`; rows `rows:95-98`)"),
         E("21687 by 13282", "wire", any_=["22916 by 13282"], after="b", within=15, mn=1,
           quote="NX6 (D7): and he casts again: Volley or Uppercut, whichever the timers give (paused on C++, run down on rows)")]
    back = Step("Back", "he comes back hostile and casts again (NX6)", a, c)

    a = kill(NOX, 13282, "d", dmg_for(13282)) + [w(2), gm_pick(NOX), w(1), mark("ni"), say(".npc info"), w(2), clear_target(), w(0.5)] + \
        loot_part(NOX, 17702, "lp")
    c = [E("Faction: 16", "chat", after="ni", within=3, mn=1, quote="NX11: his corpse has his own faction (`nx:55-60`; rows `rows:80-82`)"),
         E("bag 17702=1 end", "lua", after="lp", within=3, mn=1,
           quote="CE2: with 7044 in the log his corpse gives the Celebrian Rod 17702 (base quest drop, 230 point 15)")]
    death = Step("Death", "Noxxion dies to a gated kill: his corpse is of his own faction, and One loots the rod of the scepter (NX11, CE2)", a, c)
    return finish(setup, [fight, aside, back, death])


add("ma-noxxion", "Noxxion", "Maraudon: Noxxion, Volley and Uppercut, the aside with five Spawn, his return and his corpse (NX1-NX7, NX9, NX11)", noxxion_card(), 160, "both",
    header=["Measures NX1-NX7, NX9, NX11 and NX13 (SHEET 1.10). The windows count from his first attack start; the aside is anchored on the first "
            "`seen 13456` (the Spawn appear at the aside's start), so a window slip of the pull cannot move it. The five Spawn die to GM hits "
            "(FALLBACK) inside the 15 s. NX3: if the 1.12 client still targets him while he is aside, `trtnox` answers `nox=aside` from "
            "`UnitCanAttack` false (SHEET 7). NX6 takes Volley or Uppercut within 15 s of the return (D7). NX9 is D5: a rows Spawn aggroes by range."],
    timeout=480)


# ================================================================ ma-landslide (LS1-LS4, LS6)
def landslide_card():
    setup = ma_setup(".go creature 89018", "into the instance at Landslide", "Landslide", 12203, cls="boss_landslideAI", keep="Landslide",
                     text="a new Maraudon instance at Landslide; what stands within 28 yd of him dies to GM hits; the world proof is taken")
    att = LINE_ATT % 12203
    a = fight_actions(89018, "Landslide", 12203, 8.5)
    c = [premise_att(12203, "Landslide"),
         TS(att, 5568, 12203, 1, 3, "LS2: Trample 5568 at 2 s (`ls:68-69`; rows 1220302, `rows:39`)"),
         TS(att, 18670, 12203, 7, 3, "LS1: Knock Away 18670 at 8 s (`ls:60-61`; `rows:38`)")]
    fight = Step("Fight", "Landslide is pulled and held: Trample and Knock Away (LS1, LS2)", a, c)

    a = [pick_alive("Landslide", mx=8), w(0.5)] + \
        hp_to("Landslide", 70, "b70", "h70", 3000) + hp_to("Landslide", 56, "b56", "h56", 1800) + hp_to("Landslide", 52, "b5", "h5", 360) + \
        [mark("h"), say(GM_HIT % 2000, "FALLBACK: one GM hit takes him under half (52 % to about 46 %)"), w(10)]
    c = [F("21808 by 12203", after="s2", before="h",
           quote="LS3: no Landslide above half health (`ls:74` < 50; rows `rows:40` at 49); his health stood at 52 % before the hit"),
         E("21808 by 12203", "wire", after="h", within=4, mn=1, quote="LS3: Landslide 21808 under half health (D3: both 49 and 50 hold at 46 %)"),
         E("seen 11783 hp", after="h", within=10, mn=1, quote="LS4: Landslide brings Theradrim Shardlings (base 21808 -> 21809)")]
    half = Step("Half", "his health is taken to 52 % in steps and then one hit under half: Landslide, the Shardlings (LS3, LS4)", a, c)

    a = kill("Landslide", 12203, "d", dmg_for(12203)) + [w(1)] + player() + kill_around("", 14, why="FALLBACK: the Shardlings are not the card's: they die to GM hits") + \
        [say(".combatstop One", "FALLBACK, setup: no flags-15 pack stands within 40 yd of him"), w(2)]
    death = Step("Death", "Landslide dies to a gated kill; the Shardlings die to GM hits", a, [])
    return finish(setup, [fight, half, death])


add("ma-landslide", "Landslide", "Maraudon: Landslide, Trample, Knock Away and the Landslide under half health (LS1-LS4)", landslide_card(), 120, "both",
    header=["Measures LS1-LS4 and LS6 (SHEET 1.11). The windows count from his first attack start. His health is taken down by GM hits in steps "
            "(70, 56, 52 %; the client rounds the percent up) and then by one hit of 2000 to about 46 %: under both thresholds (C++ < 50, rows 49: "
            "D3). DEVIATION from SHEET 5.1: the forbid of 21808 reads from the Half step's start to the mark `h` (a window across two steps "
            "is refused); the Fight step ends at 12 s, long before the half."],
    timeout=360)


# ================================================================ ma-theradras (TD1, TD2, TD4-TD8, ZS1, ZS2)
ZAETAR = "Zaetar's Spirit"


def theradras_card():
    setup = ma_setup(".go creature 55342", "into the instance at Princess Theradras", "Princess Theradras", 12201, cls="boss_ptheradrasAI",
                     keep="Princess Theradras",
                     pre=gm_add(".quest add 7065", "7065 \"Corruption of Earth and Seed\" (the Alliance form of the quest) is taken by a GM command (its giver is outside the dungeon)"),
                     text="a new Maraudon instance at the Princess; what stands within 28 yd of her dies to GM hits; the world proof is taken; 7065 is taken")
    att = LINE_ATT % 12201
    # round r48: Boulder 21832 is SpellRange 54 (5-30 yd) and has a 2 s cast: on a melee One it could not start on any world
    # (w1, i2 0x). One now backs off past 28 yd and pulls: at 2 s (`pt:92-103` Boulder_Timer 2000) she is still on her way in.
    a = fight_actions(55342, "Princess Theradras", 12201, 23.5, ranged=True)
    c = [premise_att(12201, "the Princess"), range_premise("the Princess"),
         TS(att, 21832, 12201, 1, 4, "TD2: Boulder 21832 on a random attacker at 2 s, One at 5-30 yd (`pt:92-103`; rows 1220102, `rows:46`)"),
         TS(att, 3391, 12201, 4, 3, "TD5: Thrash 3391 at 5 s (`pt:118-119`; `rows:48`)"),
         TS(att, 21909, 12201, 7, 3, "TD1: Dust Field 21909 at 8 s (`pt:86-87`; `rows:45`)"),
         TS(att, 21869, 12201, 22, 3, "TD4: Repulsive Gaze 21869 at 23 s (`pt:110-111`; `rows:47`)")]
    fight = Step("Fight", "the Princess is pulled and held: Boulder, Thrash, Dust Field and Repulsive Gaze (TD1, TD2, TD4, TD5)", a, c)

    a = kill("Princess Theradras", 12201, "d", dmg_for(12201)) + [w(3), mark("qd"), lua("return trtq('Corruption of Earth and Seed')"), w(1)]
    c = [E("seen 12238 hp", after="d", within=8, mn=1, quote="TD6: at her death Zaetar's Spirit stands at 28.1 61.9 (`pt:57-60`; rows `rows:49`, `:87`)"),
         E("qlog done=1", "lua", after="qd", within=3, mn=1, quote="TD8: her death counts for 7065 \"Corruption of Earth and Seed\" (base `quest_template`)")]
    death = Step("Death", "the Princess dies to a gated kill: Zaetar's Spirit appears and the quest counts her (TD6, TD8)", a, c)

    # round r52 (w1, i2): the walk reached 28.0 64.9, but she wanders about her summon spot 28.07 61.88 (wire `move 12238 walk to`
    # 25.6 58.0 on w1, 29.4 58.9 on i2, every 10-12 s, up to 4.6 yd from it) and stood 7.3 / 6.1 yd off: past the client's NPC
    # service reach 5.56 yd, so the click was refused (OutOfRange, the run stopped). A creature cannot be followed (the client's
    # follow gate) and no `.go creature` reaches a summon, so One walks onto the spot she wanders about: she stays within ~5 yd of it.
    a = [pick(ZAETAR, mx=10), w(1), walk_to(28.07, 61.88, "a player's walk onto the spot she wanders about (her summon spot, `pt:59`)"), w(1)] + \
        look(ZAETAR, friendly=True) + \
        [click(ZAETAR), w(1.5), mark("zg"), lua(gossip_read("zg")), w(1), lua("return trtoff()"), w(1)]
    c = [E("I greet you,", "lua", after="zg", within=3, mn=1, quote="ZS1: her menu shows text 6336 / 8921 \"I greet you, $r.\" (base gossip 50006, broadcast_text 8921)"),
         E("options=0", "lua", after="zg", within=3, mn=1, quote="ZS1: and no options"),
         E("first=Seed of Life", "lua", after="zg", within=4, mn=1, quote="ZS2: she offers 7066 \"Seed of Life\" (base `creature_questrelation`)")]
    zaetar = Step("Zaetar", "One walks to Zaetar's Spirit and opens her menu: her text, no options, the quest 7066 (ZS1, ZS2)", a, c)
    return finish(setup, [fight, death, zaetar])


add("ma-theradras", "Theradras", "Maraudon: Princess Theradras, her spells, Zaetar's Spirit and the quest credit (TD1, TD2, TD4-TD8, ZS1, ZS2)", theradras_card(), 140, "both",
    header=["Measures TD1, TD2, TD4-TD8, ZS1 and ZS2 (SHEET 1.12). The windows count from her first attack start. Round r48: Boulder 21832 is "
            "SpellRange 54 (5-30 yd), so One backs off past 28 yd before the pull (premise `range far=true`). 7065, One's form of the quest (7064 is Horde "
            "only), is taken. Zaetar's Spirit is picked in a loop (a summon reaches a GM-off client about 3 s late) and One walks onto "
            "her summon spot before the click (round r52: she wanders about it, up to ~5 yd). ZS1 reads the text's opening \"I greet you,\" and `options=0` from the open gossip frame."],
    timeout=420)


# ================================================================ ma-reload (CC8, L1-L5, L7, X1, X2)
RELOAD_UNLOAD_DELAY_MS = 20000  # the most `Instance.UnloadDelay` may be on the world for this card
RELOAD_WAIT = 30  # s outside the instance: RELOAD_UNLOAD_DELAY_MS plus 10 s for the map tick and the unload itself
EXIT_AT = (756.9, -634.0)  # areatrigger 3126's centre, map 349 (the exit)
ENTRY_AT = (-1182.0, 2862.0)  # areatrigger 3134's centre, map 1 (the entrance)
RELOAD_CONF = ("NEEDS `Instance.UnloadDelay <= %d` in the world's mangosd.conf (release default 1800000; i2 and i3 have 20000, "
               "i1, w1 and w2 have 1800000): a lab conf value set by the lab, never in a release conf. One leaves the bound instance, waits %d s "
               "outside and enters again; the empty map has unloaded and the entry builds a new map from the save. If the map did not unload, "
               "the load marker (a summoned Rabbit, never saved) is still there and the control step makes the card \"cannot judge: "
               "Instance.UnloadDelay too long on this world\", never red." % (RELOAD_UNLOAD_DELAY_MS, RELOAD_WAIT))
MARKER_LUA = ("TargetByName('Rabbit', true) local r = UnitName('target') ClearTarget() if r == 'Rabbit' then return 'marker=present' end "
              "return 'marker=none'")


def out_in(tag):
    """Two steps: out through the areatrigger 3126 (still bound) and the wait; in through 3134. A Rabbit (entry 721, never saved)
    marks the map. Marks mk<tag>, out<tag>, m2<tag>, gx<tag>, re0<tag>, re<tag>, gi<tag>, m3<tag>."""
    a = [say(ENTRANCE, "FALLBACK, setup: beside the exit inside the same instance; the way out is a player's"), w(4)] + player() + [
        mark("mk" + tag), say(".npc summon 721", "FALLBACK, setup: a Rabbit (entry 721) as the load marker: a summon is not saved"), w(3),
        lua(MARKER_LUA), w(1),
        walk_to(*EXIT_AT, c="a player's walk into areatrigger 3126 (the exit): out to map 1, still bound"),
        until("return not IsInInstance()", every=1, mx=20, mk="out" + tag),
        mark("wx" + tag), lua("if IsInInstance() then return 'wx%s inside' end return 'wx%s outside'" % (tag, tag),
                              "where the walk alone took One (before any GM fallback)"), w(0.5),
        until("return not IsInInstance()", every=8, mx=3, sayc=OUTSIDE,
              c="FALLBACK, setup: a GM port out, said only if the walk did not take One through the exit"),
        mark("m2" + tag), lua("if IsInInstance() then return 'm2%s inside' end return 'm2%s outside'" % (tag, tag), "where One is after the exit"), w(1),
        mark("gx" + tag), say(".gps", GPS), w(2),
        w(RELOAD_WAIT, "outside, the instance empty: Instance.UnloadDelay (<= %d ms on this world) runs out and the map unloads" % RELOAD_UNLOAD_DELAY_MS)]
    c = [E("marker=present", "lua", after="mk" + tag, within=8, mn=1, premise=True, quote="the Rabbit stands before the unload; otherwise cannot judge"),
         E("wx%s outside" % tag, "lua", after="wx" + tag, within=3, mn=1,
           quote="X2: the player's walk into areatrigger 3126 takes One out to map 1 (`areatrigger_teleport` 3126), no GM port; the instance stays bound"),
         E("Map: 1 (", "chat", after="gx" + tag, within=3, mn=1, literal=True,
           quote="X2: and the `.gps` read says map 1 (the exit's landing; the reply's first line `Map: 1 (Kalimdor)`)")]
    out = Step("Out " + tag, "One walks out through the exit, still bound, and waits outside while the empty map unloads", a, c)
    a = [mark("re0" + tag), walk_to(*ENTRY_AT, c="a player's walk into areatrigger 3134 (the entrance): back into the bound instance"),
         until("return IsInInstance()", every=1, mx=20, mk="re" + tag),
         mark("wi" + tag), lua("if IsInInstance() then return 'wi%s inside' end return 'wi%s outside'" % (tag, tag),
                               "where the walk alone took One (before any GM fallback)"), w(0.5),
         until("return IsInInstance()", every=8, mx=3, sayc=ENTRANCE,
               c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
         lua("if IsInInstance() then return 'ma-reload: inside' end return 'ma-reload: outside'", "where One is: the control step reads it"),
         mark("gi" + tag), say(".gps", GPS), w(2),
         w(8), mark("m3" + tag), lua("if IsInInstance() then return 'm3%s inside' end return 'm3%s outside'" % (tag, tag), "where One is after the entrance"), w(1)]
    c = [E("wi%s inside" % tag, "lua", after="wi" + tag, within=3, mn=1,
           quote="X1: the player's walk into areatrigger 3134 takes One back in, to map 349 (`areatrigger_teleport` 3134), no GM port"),
         E("X: 755", "chat", after="gi" + tag, within=3, mn=1, quote="X1: and the landing is the entrance's 755.078 -617.696 (`areatrigger_teleport` 3134)")]
    inn = Step("In " + tag, "One walks back in through the entrance: a new map loads the save", a, c)
    return [out, inn]


def reload_card():
    setup = ma_setup(".go creature 55104", "into the instance at the Cursed's spot", CURSED, 12225, cls="celebras_the_cursedAI", keep=None,
                     text="a new Maraudon instance at the Cursed; the world proof is taken at him")
    a = []
    for g in (55107, 55108, 55109):
        a += hop(".go creature %d" % g, "a Corrupt Force of Nature: it dies to a GM hit (the fight is ma-celebras-cursed's)") + gm_kill(FORCE, 13743)
    a += hop(".go creature 55104", "the Cursed's spot: he dies to a GM hit (his fight is ma-celebras-cursed's)") + gm_kill(CURSED, 12225, "kc") + [w(2)]
    a += [say(".debug instancedata 0 3", "FALLBACK: the disarm by GM; lock 99 is not One's (LV5)"), w(1)] + slot_read(0, "d0") + slot_read(1, "d1") + [w(1)]
    c = [idat(0, "d0", 3, "slot 0 = 3 before the load (the write; a premise of the load); otherwise cannot judge", premise=True),
         idat(1, "d1", 3, "slot 1 = 3 before the load (the Cursed's death; a premise of the load); otherwise cannot judge", premise=True)]
    done = Step("Done", "the Forces and the Cursed die to GM hits and slot 0 is written 3: both slots read 3 before the load", a, c)

    cyc = out_in("1")

    a = slot_read(1, "l1") + slot_read(0, "l0") + \
        hop(HOP_REDEEMED, "the Redeemed's (and the Cursed's) spot: the reads need him in view") + player() + \
        read_two(REDEEMED, "lr", "trtred()") + read_two(CURSED, "lc", "trtcursed()") + \
        hop(SPEWER, "by the larva spewer 32892 and the larva's spot") + \
        [mark("lb"), say(".gobject info 32892"), w(3)] + read_two("Spewed Larva", "lv", "trtlarva()")
    c = [idat(1, "l1", 3, "L1: slot 1 = 3 survives a load (`inst:144-157`, `:94-105`; rows the generic save)"),
         idat(0, "l0", 3, "L3: slot 0 = 3 survives a load (the same)"),
         E("redeemed=Celebras the Redeemed", "lua", after="lr", within=3, mn=1,
           quote="L2: the Redeemed is there after a load (`inst:46-49` not hidden; rows 1222501 does not fire for a dead Cursed)"),
         E("cursed=dead", "lua", any_=["cursed=none"], after="lc", within=3, mn=1, quote="L7: the Cursed stays dead (base instance corpse save)"),
         F("cursed=alive", "lua", after="lc", within=3, quote="L7: and he is not alive after the load"),
         E("GO State: 2", "chat", after="lb", within=4, mn=1, quote="L4: the larva spewer stands in state 2 after the load (`inst:69-72`; rows `rows:113`)"),
         E("larva=none", "lua", any_=["larva=dead"], after="lv", within=3, mn=1,
           quote="L5: the larva is gone after the load (`inst:51-55`; rows `rows:32`, `:55`; D14)"),
         F("larva=alive", "lua", after="lv", within=3, quote="L5: and no living larva stands by the spewer")]
    reads = Step("Reads", "after the load: slots 0 and 1 are 3, the Redeemed is there, the Cursed is dead, the spewer is in state 2 and the larva is gone (L1-L5, L7)", a, c)

    ctl = Step("The load (control)", "the map One entered after the wait is a new one, built from the save (the Rabbit marker is gone); "
                                     "otherwise Instance.UnloadDelay is too long on this world and the card cannot judge", [
        mark("sc"), say(".gm on"), w(1), say(ENTRANCE, "FALLBACK: back to the marker's spot"), w(6), lua(MARKER_LUA), w(1)], [
        state(E("ma-reload: inside", "lua", after="re01", within=300, mn=1,
                quote="One is back inside the bound instance after the walk into the entrance (or its marked GM port); "
                      "otherwise nothing after the load was read and the card cannot judge")),
        state(E("marker=none", "lua", after="sc", within=10, mn=1,
                quote="the Rabbit is gone: the map One entered is a new one, built from the save. Still there: the map did not "
                      "unload in the %d s outside, Instance.UnloadDelay too long on this world (the card needs <= %d ms); the card "
                      "cannot judge" % (RELOAD_WAIT, RELOAD_UNLOAD_DELAY_MS)))], control=True)
    return finish(setup, [done] + cyc + [reads]) + [ctl]


add("ma-reload", "_dungeon", "Maraudon: the state after a load, the slots, the Redeemed, the spewer and the larva (CC8, L1-L5, L7, X1, X2)", reload_card(), 330, "reload",
    header=[RELOAD_CONF, "Runs on i2 and i3 only (Instance.UnloadDelay 20000). One load: after the Cursed's death and the slot 0 write (FALLBACK, LV5), "
                         "slots 0 and 1 read 3 before and after, the Redeemed is there, the Cursed is dead, the spewer is in state 2 and the "
                         "larva is gone (D14). The walk out and in read the areatriggers 3126 and 3134 (X1, X2). The world proof is taken at the "
                         "Cursed (CC8)."],
    timeout=600)


# ================================================================ the "any" bosses (base rows only: the same list on every world)
def plain_boss(cid, group, title, nm, entry, guid, keep, est, windows, hold_end, header, part=None, ranged=False, stand=None, stand_hold=0):
    """windows(att) -> the checks; their windows count from the boss's first attack start. `part` = (item, quote): 7044 is
    taken in the Setup and the corpse is looted after the kill (the quest drop, CE2). `ranged`: the pull from past 30 yd;
    `stand` (x, y): the pull from that spot, 11-30 yd off, held `stand_hold` s (`stand_off`, premise `range mid=true`)."""
    att = LINE_ATT % entry
    setup = ma_setup(".go creature %d" % guid, "into the instance at %s's spawn" % nm, nm, entry, keep=keep,
                     extra=quest_7044(part[0]) if part else (),
                     text="a new Maraudon instance at %s; what stands within 28 yd of him dies to GM hits%s" % (nm, "; 7044 is taken" if part else ""))
    a = fight_actions(guid, nm, entry, hold_end - 1.5, ranged=ranged, stand=stand, stand_hold=stand_hold) + \
        kill(nm, entry, "d", dmg_for(entry)) + [w(1)]
    c = [premise_att(entry, nm)] + ([mid_premise(nm)] if stand else [range_premise(nm)] if ranged else []) + windows(att)
    if part:
        a += loot_part(nm, part[0], "lp")
        c.append(E("bag %d=1 end" % part[0], "lua", after="lp", within=3, mn=1, quote=part[1]))
    add(cid, group, title, finish(setup, [Step("Fight", "pull %s and hold the fight; the lines are read, then the kill%s"
                                               % (nm, " and the loot" if part else ""), a, c)]),
        est, "any", header=header, timeout=timeout_of(est + 120), setup={"quests_absent": [7044]} if part else None)


def vyletongue_windows(att):
    return [TS(att, 7964, 12236, 7, 6, "VY1: Smoke Bomb 7964 (8-12 s; base list 122360)"),
            TS(att, 21655, 12236, 19, 12, "VY2: Blink 21655 (20-30 s; base list 122360)"),
            E(LINE_ATT % 11792, after="p", within=12, mn=2,
              quote="VY4: the two Putridus Shadowstalkers pull with him (`creature_groups` 54579, flags 2; read from the pull: one may start first)")]


plain_boss("ma-vyletongue", "Vyletongue", "Maraudon: Lord Vyletongue, Smoke Bomb, Blink, his two Shadowstalkers and the scepter's head (VY1, VY2, VY4, CE2)",
           "Lord Vyletongue", 12236, 54579, "Lord Vyletongue|Putridus Shadowstalker", 100, vyletongue_windows, 31,
           ["Base rows on every world (no AI class). The Shadowstalkers stand beside him and pull with him (group flags 2): the tidy keeps them. "
            "VY3 (Multi-Shot, Shoot) is not read: ranged spells on a melee One may not come. CE2: with 7044 in the log his corpse gives the "
            "Celebrian Diamond 17703 (base quest drop, 230 point 15); the player loots it."],
           part=(17703, "CE2: with 7044 in the log his corpse gives the scepter's head 17703 (base quest drop -100, 230 point 15)"))


def razorlash_windows(att):
    return [TS(att, 15584, 12258, 6, 6, "RZ1: Cleave 15584 (7-11 s; base 1225802)"),
            TS(att, 3391, 12258, 7, 6, "RZ2: Thrash 3391 (8-12 s; base list 122580)"),
            TS(att, 15976, 12258, 0, 25, "RZ3: Puncture 15976 (base list 122580)")]


plain_boss("ma-razorlash", "Razorlash", "Maraudon: Razorlash, Cleave, Thrash and Puncture (RZ1-RZ3)", "Razorlash", 12258, 54474, "Razorlash", 70, razorlash_windows, 25,
           ["Base rows on every world (EventAI 1225802 and list 122580)."])


def gizlock_windows(att):
    return [E("Gizlock is the ruler of this domain", "chat", after="p", anchor=att, plus=0, within=4, mn=1,
              quote="GL1: his yell at the pull \"Mine! Mine! Mine! Gizlock is the ruler of this domain!\" (base 1360101, text 8852)"),
            TS(att, 9143, 13601, 1, 3, "GL2: Bomb 9143 (2-3 s; base list 136011), One at 5-30 yd (SpellRange 54; round r48: at melee it never came)"),
            TS(att, 29419, 13601, 4, 3, "GL4: Flash Bomb 29419 (5 s; base list 136011)"),
            TS(att, 21833, 13601, 6, 3, "GL3: Goblin Dragon Gun 21833 (7-8 s; base list 136011)")]


plain_boss("ma-gizlock", "Gizlock", "Maraudon: Tinkerer Gizlock, his yell, Bomb, Flash Bomb and Dragon Gun (GL1-GL4)", "Tinkerer Gizlock", 13601, 56538, "Tinkerer Gizlock", 60,
           gizlock_windows, 10, ["Base rows on every world (EventAI 1360101 and list 136011). The yell is a chat line (anchored on his attack start). "
                                 "Bomb 9143 is SpellRange 54 (5-30 yd) on a random hostile in range (list 136011 castTarget 4, "
                                 "Creature::MeetsSelectAttackingRequirement -> SpellEntry::IsTargetInRange): at melee it has no target. "
                                 "Round r3: One walks 13 yd out along his facing (spawn 56538 at 134.9 -313.7, orientation 6.07: east, "
                                 "into the room) to 147.6 -316.5 and pulls from there (premise `range mid=true`: past 11.1 yd, inside "
                                 "30 yd); his Shoot 16100 (SpellRange 54, CF_MAIN_RANGED_SPELL) keeps him at his spot, and One keeps his "
                                 "until the Bomb window is over, then walks in for the melee hold. The r48/r52 back-off never moved One "
                                 "(MoveBackwardStart is refused outside a key binding)."], stand=(147.6, -316.5), stand_hold=3)
# round r3 (w2-20261102-033117, C++): the lead walk worked (`walk 8.0 yd -> walked 8.0 yd, reached X 142.8 Y -315.4`, trt.log
# 02:32:08) and `face` turned One -180 deg to him at 8.0 yd; the walk backwards then never moved (MoveBackwardStart is gated to a
# key binding's body, benilla-ui script/input_verbs.rs `in_binding`): 30 ticks to 02:32:25, `face` 8.0 yd again at 02:32:28, and
# `range far=false`. At 8.0 yd he opened with Shoot 16100 and stopped at his spot (wire 03:32:27.187), and Bomb started at
# a+2.6 s (`start 9143 by 13601` 03:32:29.786, GL2 green under the failed premise); the melee hold walked One in at a+3.0..3.8 s.
# r52 (i2): One at 1.9 yd, Shoot and Bomb out of their 5 yd minimum, no Bomb. Now: 13 yd along his facing 6.07 rad (base
# `creature` 56538) is 147.6 -316.5 (the packs walk this floor: 2914 to 156.8 -340.8, 11789 to 168.6 -287.8); the band read
# needs past 11.1 yd (CheckInteractDistance 2, benilla INTERACT_DIST_SQ) and the hold keeps the spot to a+4 (GL2's window end).


def rotgrip_windows(att):
    return [TS(att, 15976, 13596, 6, 4, "RG2: Puncture 15976 (7-9 s; base 1359602)"),
            TS(att, 16495, 13596, 10, 6, "RG1: Fatal Bite 16495 (11-15 s; base 1359601)")]


plain_boss("ma-rotgrip", "Rotgrip", "Maraudon: Rotgrip, Puncture and Fatal Bite (RG1, RG2)", "Rotgrip", 13596, 89002, "Rotgrip", 60, rotgrip_windows, 17,
           ["Base rows on every world (EventAI 1359601-1359602)."])


# ================================================================ ma-rares (MS1-MS3)
MESHLOK = "Meshlok the Harvester"


def rares_card():
    pool = ".go xyz 731.1 -74.0 -57.5 349"
    setup = ma_setup(pool, "3 yd from the pool spot 731.1 -77.0 where Meshlok or the Cavern Lurker stands", MESHLOK, None, lab=False,
                     text="a new Maraudon instance at the rare pool; the unit that stands there is read; the lab proof is taken at Meshlok")
    a = [lua("return trtsel('%s')" % MESHLOK, "a pick by name, GM on (a hostile unit can be picked)"), w(1), mark("m1"),
         lua("if UnitName('target') == 'Meshlok the Harvester' then return 'rare=Meshlok the Harvester' end ClearTarget() "
             "TargetByName('Cavern Lurker', true) return 'rare=pending'"), w(1), mark("m2"), lua("return 'rare=' .. tostring(UnitName('target'))"), w(1),
         lua("if UnitName('target') == 'Cavern Lurker' then SendChatMessage('.npc summon 12237', 'SAY') return 'summoned' end return 'pool gave Meshlok'",
             "FALLBACK, setup: the pool gave the Lurker; Meshlok by GM for his spells"), w(3)] + player() + tidy(MESHLOK, 10) + gm_on() + \
        lab_proof(MESHLOK) + [w(4, "GM on: Meshlok, pulled by the tidy's GM off, lets go and walks home; the pull at `p` is his first")]
    c = [E("rare=Meshlok the Harvester", "lua", any_=["rare=Cavern Lurker"], after="m1", within=6, mn=1,
           quote="MS1: the pool 34901 gives Meshlok the Harvester or the Cavern Lurker at 731.1 -77.0 (base pool)")]
    pool_step = Step("Pool", "the unit at the rare pool is read; if it is the Lurker, Meshlok is summoned by a GM command; the rest near dies to GM hits", a, c)

    att = LINE_ATT % 12237
    a = engage(MESHLOK, 12237, "p") + [w(1), pick_alive(MESHLOK), FACE, MELEE_ON, w(18.5), MELEE_OFF] + kill(MESHLOK, 12237, "d", dmg_for(12237)) + [w(1)]
    c = [premise_att(12237, "Meshlok"),
         TS(att, 15593, 12237, 10, 7, "MS2: War Stomp 15593 (11-16 s; base list 122370)"),
         TS(att, 13446, 12237, 0, 20, "MS3: Strike 13446 (base 1223701)")]
    mesh = Step("Meshlok", "Meshlok is pulled and held: War Stomp and Strike", a, c)
    # the Pool step is not a control step: it reads the pool (MS1)
    return finish(_pool_setup(setup), [pool_step, mesh])


def _pool_setup(setup):
    return setup


add("ma-rares", "Rares", "Maraudon: the rare pool, Meshlok the Harvester, War Stomp and Strike (MS1-MS3)", rares_card(), 80, "any",
    header=["Base rows on every world. The pool 34901 gives Meshlok the Harvester or the Cavern Lurker; if the Lurker holds it, Meshlok is summoned "
            "by a GM command (FALLBACK) so his spells can be read. The pick is a three-pass read (a pick, a read, a second pick, a read)."],
    timeout=300)


# ================================================================ ma-khans (KH1-KH5)
MARAUDOS = "Spirit of Maraudos"
VENG = "Spirit of Veng"
AMULET = "17757"


def use_amulet():
    """Round r48 (w2 02:09:53): `amulet used` came back and the wire had no 21960 at all, no start and no `cast failed`: the client
    sent nothing. The return now names the target, its reaction and the cursor before and after, so the next run tells a local
    refusal (a target the spell does not take) from a server one."""
    return lua("for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
               "if l and string.find(l, 'item:17757:') then UseContainerItem(b, s) local t1 = SpellIsTargeting() "
               "if t1 then SpellTargetUnit('target') end "
               "return 'amulet used target=' .. tostring(UnitName('target')) .. ' reaction=' .. tostring(UnitReaction('player', 'target')) .. "
               "' attackable=' .. tostring(UnitCanAttack('player', 'target')) .. ' cursor=' .. tostring(t1) .. ' after=' .. tostring(SpellIsTargeting()) "
               "end end end return 'amulet missing'")


# the client's own refusals (no packet goes out): the last UI error text, read after the use
UI_ERR = ("if not trtErrF then trtErrF = CreateFrame('Frame') trtErrF:RegisterEvent('UI_ERROR_MESSAGE') "
          "trtErrF:SetScript('OnEvent', function() trtUIErr = arg1 end) end trtUIErr = nil return 'ui errors watched'")


def pick_khan(spirit, khan, mk=None):
    """The khan after the update entry: the client may still name him by his guid's entry (the spirit's name), so either name is
    taken, and only once he is hostile (the update entry gives him the khan's faction). `mk` is the moment he is."""
    return until("local t = UnitName('target') if UnitExists('target') and (t == '%s' or t == '%s') and not UnitIsDead('target') "
                 "and UnitCanAttack('player', 'target') then return true end "
                 "ClearTarget() TargetByName('%s', true) if not UnitExists('target') then TargetByName('%s', true) end return false"
                 % (spirit, khan, khan, spirit), every=1, mx=12, mk=mk)


def kill_khan(spirit, khan, entry, mk):
    """The kill of a khan: the pick by either name first (a Lua `.damage` hits the old selection), then the GM hit; the wire
    names him by his new entry (`hp- <entry> 0/`)."""
    return [pick_khan(spirit, khan), w(0.5), mark(mk),
            say(GM_HIT % dmg_for(entry), "FALLBACK: the killing blow is a GM hit (spell form: One does not swing)"),
            wait_for("wire", "hp- %d 0/" % entry, 8, after=mk)]


def amulet_cast(spirit, guid, mk, keep):
    """At GM off: the sweep (the khans' guards would hit One and abort the item's cast), Divine Shield, a hop to the spirit's live
    spot, the pick of the spirit, the use at `mk`, the shield off again once the cast is out.
    Round r52 (w2 03:07:29-03:07:32): the use came back `uierr=Out of range.` with the spirit 88.0 yd off (by-name): the client
    refused it, so no packet went out (no 21960, no `cast failed`; r48 the same). Both spirits walk a 40-point patrol with no pause
    (base `creature` 54684 / 53970 movement type 2, `creature_movement` 1-40, walk speed 0.8), and the sweep takes ~15 s. Manifest
    Spirit 21960 is range index 3 (20 yd) with a 5 s cast that movement breaks (interrupt flags 31), and the server takes the range
    again at its end with 6.25 yd of give (Spell.cpp CheckRange, not strict). A creature cannot be followed (the client's follow
    gate), so right before the use One hops to his live spot (`.go creature` takes the live position, Commands.cpp:9201-9202):
    about 5 s on he is ~10 yd off, at the cast's end ~20 yd, inside 26."""
    return player() + tidy(keep, 14) + \
        gm_add(".aura 642", "Divine Shield on One: a hit cannot abort the amulet's cast (the ST round 2 rule)") + \
        [lua(BAG_COUNT + "if trtcount(17757) == 0 then SendChatMessage('.additem 17757', 'SAY') return 'amulet added' end return 'amulet in the bags'",
             "FALLBACK, setup: the amulet again if the last one was used up"), w(2),
         lua(UI_ERR, "a diagnostic (round r48): the client's UI errors are kept"), w(0.5)] + \
        hop(".go creature %d" % guid, "the spirit walks his patrol on; the amulet reaches 20 yd, so One is put beside him at his live spot", wait=2) + \
        player() + \
        [pick(spirit, mx=8), mark(mk), use_amulet(), w(1.5),
         lua("return 'amulet diag uierr=' .. tostring(trtUIErr) .. ' casting=' .. tostring(CastingBarFrame:IsVisible()) .. "
             "' cursor=' .. tostring(SpellIsTargeting()) .. ' near=' .. tostring(CheckInteractDistance('target', 3))",
             "a diagnostic (round r48): what the client says 1.5 s after the use"),
         wait_for("wire", "21960 by player", 8, after=mk), w(1)] + \
        gm_add(".unaura 642", "the shield goes: the khan's spells land on One")


def khans_card():
    setup = ma_setup(".go creature 54684", "into the instance at the Spirit of Maraudos", MARAUDOS, 12242, lab=False,
                     extra=gm_add(".additem 17757", "the Amulet of Spirits is 7067's chain") + lab_proof(MARAUDOS),
                     text="a new Maraudon instance at the Spirit of Maraudos; the Amulet of Spirits is in the bags; the lab proof is taken")
    a = amulet_cast(MARAUDOS, 54684, "u1", MARAUDOS) + \
        [pick_khan(MARAUDOS, "Maraudos", "k1"), w(1), lua("return 'khan=' .. tostring(UnitName('target'))", "an info line: the name the client shows"), w(1),
         FACE, MELEE_ON, mark("m"), w(16), MELEE_OFF] + kill_khan(MARAUDOS, "Maraudos", 13739, "dm") + [w(1)]
    c = [E("amulet used", "lua", after="u1", within=3, mn=1, premise=True, quote="the amulet is in the bags and used with the Spirit selected; otherwise cannot judge"),
         F("cast failed 21960", after="u1", within=8, quote="a diagnostic (round r48): the server refuses the amulet's cast (the reason code names why)"),
         E("21960 by player", "wire", after="u1", within=8, mn=1, premise=True, quote="the amulet is used on the Spirit (Amulet of Spirits 21960); otherwise cannot judge"),
         E(LINE_ATT % 13739, after="u1", within=20, mn=1,
           quote="KH1: the amulet on the Spirit of Maraudos makes Maraudos, who attacks (base 1224201, update entry 13739; the wire names him by the new entry)"),
         E("6533 by 13739", "wire", any_=["15667 by 13739", "15795 by 13739"], after="m", within=17, mn=1,
           quote="KH3: Maraudos fights: Net 6533, Sinister Strike 15667 or Throw 15795 (base list 137390)")]
    mar = Step("Maraudos", "the amulet turns the Spirit of Maraudos into Maraudos: he is fought and killed (KH1, KH3)", a, c)

    a = hop(".go creature 53970", "the Spirit of Veng") + amulet_cast(VENG, 53970, "u2", VENG) + \
        [pick_khan(VENG, "Veng", "k2"), w(1), lua("return 'khan=' .. tostring(UnitName('target'))", "an info line: the name the client shows"), w(1),
         FACE, MELEE_ON, mark("v"), w(14), MELEE_OFF]
    c = [E("21960 by player", "wire", after="u2", within=8, mn=1, premise=True, quote="the amulet is used on the Spirit; otherwise cannot judge"),
         E(LINE_ATT % 13738, after="u2", within=20, mn=1,
           quote="KH2: the amulet on the Spirit of Veng makes Veng, who attacks (base 1224301, update entry 13738)"),
         E("14030 by 13738", "wire", any_=["18651 by 13738", "15620 by 13738"], after="v", within=15, mn=1,
           quote="KH4: Veng fights: Hooked Net 14030, Multi-Shot 18651 or Shoot 15620 (base list 137380)")]
    veng = Step("Veng", "the same at the Spirit of Veng: Veng is fought (KH2, KH4)", a, c)

    a = self_pick() + [mark("r"), say(".aura 12747", "FALLBACK: One roots nothing of his own; Entangling Roots 12747 by a GM command"), w(1),
                       mark("rt"), lua("for i = 1, 16 do local t = UnitDebuff('player', i) if t and string.find(t, 'StrangleVines') then "
                                       "return 'rooted=yes' end end return 'rooted=no'", "the root is on One (its icon)"), w(3),
                       mark("rg"), say(".gps", GPS), w(2), clear_target(), w(0.5)] + kill_khan(VENG, "Veng", 13738, "dv") + [w(1)]
    c = [E("rooted=yes", "lua", after="rt", within=3, mn=1, premise=True, quote="One wears the GM's Entangling Roots; otherwise cannot judge"),
         E("move 13738", "wire", after="r", within=5, mn=1, quote="KH5: a khan backs away from a rooted target (base 1224302 / 1373801, event 33, condition 2428)")]
    rooted = Step("Rooted", "One is rooted by a GM command: Veng backs away (KH5), then he dies to a gated kill", a, c)
    return finish(setup, [mar, veng, rooted])


add("ma-khans", "Khans", "Maraudon: the khans' spirits, the Amulet of Spirits, Maraudos and Veng, and the backing away (KH1-KH5)", khans_card(), 170, "any",
    header=["Base rows on every world. The amulet 17757 is added by a GM command (FALLBACK: it is 7067's chain) and used by the player on the Spirit "
            "(UseContainerItem, then SpellTargetUnit if the cursor asks), after a sweep of the reach and under Divine Shield 642 (FALLBACK; a "
            "hit aborts an item cast). Round r52: each spirit walks a long patrol, so right before the use One hops to his live spot "
            "(FALLBACK, `.go creature`; the amulet's 21960 reaches 20 yd and casts 5 s). KH1/KH2 are read on the wire (`attack start by 13739/13738`): the update entry may leave the client "
            "naming him by the spirit's name, so the picks take either name once he is hostile. KH5 roots One by a GM command; a premise reads "
            "the root on One, so a missing aura is `cannot judge`, not red."],
    timeout=520)


# ================================================================ the 6 cards this one replaces, and main
RETIRED = [("Celebras", "a07"), ("Celebras", "a07-d6"), ("Celebras", "a07i3"), ("Celebras", "a41"), ("Celebras", "a41c"), ("Celebras", "ar08")]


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
        print("ma_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("ma_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
