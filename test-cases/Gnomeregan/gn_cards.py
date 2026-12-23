import math
import os
import shutil
import subprocess
import sys



HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Gnomeregan"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Gnomeregan"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Gnomeregan/gn_cards.py"

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
OUTSIDE = ".go xyz -5162.6 927.8 257.2 0"  # map 0, outside areatrigger 324's box (SHEET 1.3)
UNBIND = ".instance unbind 90"
ENTRANCE = ".go xyz -329.1 -3.2 -152.9 90"  # areatrigger 324's landing, just inside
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


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read inside the
    window puts one there (its reply lands in chat), so the silence is read."""
    return [mark(mk), say(".gps", GPS), wait_for("chat", "X: ", 20, after=mk), w(0.5)]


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
      any_=None, before=None, without=None, premise=False, literal=False, per_unit=False):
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
    if per_unit:
        d["per_unit"] = True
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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-gnomeregan loaded) and on a rows world (the module not loaded, "
            "gnomeregan_as_rows.sql applied). The world picks the mode; the card neither cleans nor switches it. The card carries a "
            "world proof (`.npc aiinfo` at the card's unit, a premise that accepts the module's class token or CreatureEventAI).",
    "any": "Either world: the same base rows run on both (no C++ script is bound to these creatures) and the card reads no state the "
           "module changes. The lab runs it on a C++ world and on a rows world all the same.",
    "reload": "ONE CARD, RUN TWICE, on i2 or i3 only (Instance.UnloadDelay 20000): on a C++ world (mod-gnomeregan loaded) and "
              "on a rows world (the module not loaded, the as_rows SQL applied). The world proof is taken at Emi and at Thermaplugg.",
}


# The rows updates a card reads beyond the base line: Emi's escort timers and her lost check (update 20261117110000) change
# only what the two escort cards time; the other cards read her at rest or her AI class, which it leaves as they were.
ROWS_DEPENDS = {
    "gn-emi-escort": ["rows:20261117110000", "rows:20261117220000", "rows:20261118040000"],
    "gn-emi-fail": ["rows:20261117110000"],
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Gnomeregan/gn_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Gnomeregan/SHEET.md (rows of section 1 are cited in the quotes).")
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
    L.append('family = "gn"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Gnomeregan"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/%s/",' % getattr(c, "module", "mod-gnomeregan"))
    L.append("]")
    L.append('dungeon = "Gnomeregan"')
    L.append("depends = [")
    for d in ["core:modules/%s/" % getattr(c, "module", "mod-gnomeregan"), "rows:Gnomeregan", "rows:20261116130000"] + ROWS_DEPENDS.get(c.cid, []) + ["trt:crates/trt/"]:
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
    needs = {"map": 90, "instanced": True, "module": getattr(c, "module", "mod-gnomeregan"), "exclusive_world": False,
             "knobs": [], "reload": False, "needs_two_bot": False}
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


def pull(name, entry, mk, since, att=None):
    """`since`: the step's mark. One lands at the boss with GM on; `.gm off` pulls him; the GM hit is the fallback pull.
    `att`: the attack line to wait for, when he may already be fighting someone else (Grubbis on Emi, r3)."""
    return [pick_alive(name), w(0.5), mark(mk),
            say(GM_HIT % 1, "FALLBACK: the pull is a GM hit, if `.gm off` has not pulled him already"),
            wait_for("wire", att or LINE_ATT % entry, 8, after=since)]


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
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Gnomeregan has no knob boss)"),
            say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def lab_near():
    """The lab proof on the nearest hostile unit (the trash at the Gong has no fixed name)."""
    return [lua("ClearTarget() TargetNearestEnemy() return 'near='..tostring(UnitName('target'))", "a GM pick: the nearest trash"),
            w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Gnomeregan has no knob boss)"),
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
    return Step("Setup", text or "a new Gnomeregan instance at the card's spot; the units that would reach One die to GM hits",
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


def fight_actions(guid, nm, entry, hold_s, mk="p"):
    """The pull and the melee hold: a hop to the spawn (GM on), the pull (`.gm off`, a GM hit as the fallback pull), the hold."""
    return hop(".go creature %d" % guid, "%s: the pull is at his spawn" % nm) + engage(nm, entry, mk) + \
        [w(1), pick_alive(nm), FACE, MELEE_ON, w(max(1.0, hold_s)), MELEE_OFF]


def premise_att(entry, nm, mk="p"):
    return E(LINE_ATT % entry, after=mk, within=14, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)



# ================================================================ Gnomeregan: units, Lua, helpers
EMI = "Blastmaster Emi Shortfuse"
KERN = "Kernobee"
BOMB = "Alarm-a-bomb 2600"
THERMA = "Mekgineer Thermaplugg"
AMBASSADOR = "Dark Iron Ambassador"
# health_max from the lab’s section 6 (point 1; the SHEET's 9304 for Thermaplugg was the template of another line); a kill is
# `.damage <HP * 1.3, rounded up to 100> 1 585`
HP = {7998: 923, 7361: 6288, 6215: 1136, 7800: 19063, 7850: 985, 7079: 8099, 6235: 9716, 6229: 13716, 6228: 5734, 7849: 83,
      6233: 4390, 6207: 857}


def dmg_for(entry):
    return int(math.ceil(HP[entry] * 1.3 / 100.0)) * 100


# the b306 cards' own Lua, verbatim: the monster-say record, the follow, the enemy scan, the gossip count and pick, the kill loop
LUA_BASE = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', "
    "'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_WHISPER' } for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end) end trtLog = '' return 'watch' end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trttarget(n) ClearTarget() TargetByName(n, true) return tostring(UnitName('target')) end "
    "function trtfollow(n) ClearTarget() TargetByName(n, true) FollowUnit('target') return 'follow=' .. tostring(UnitName('target')) end "
    "function trtopts(t) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do "
    "if string.find(o[i], t, 1, true) then n = n + 1 end end return n end "
    "function trtpick(t) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do "
    "if string.find(o[i], t, 1, true) then SelectGossipOption((i + 1) / 2) return 'picked' end end return 'no option' end ")
LUA_FOES = (
    "function trtfoes() local now = GetTime() trtSeen = trtSeen or {} if UnitExists('target') and UnitIsEnemy('player', 'target') "
    "and not UnitIsDead('target') then trtSeen[UnitName('target')] = now end TargetNearestEnemy() "
    "local function b(n) if trtSeen[n] and now - trtSeen[n] < 3 then return 1 end return 0 end "
    "return ' amb=' .. b('Caverndeep Ambusher') .. ' bur=' .. b('Caverndeep Burrower') .. ' gru=' .. b('Grubbis') .. "
    "' cho=' .. b('Chomper') .. ' bomb=' .. b('Walking Bomb') end ")
LUA_KILL = (
    "function trtkill(n, cmd) local now = GetTime() if not trtKT or now - trtKT > 2.5 then trtN = 0 trtK = 0 end trtKT = now "
    "if UnitExists('target') and UnitIsEnemy('player', 'target') and not UnitIsDead('target') then SendChatMessage(cmd, 'SAY') "
    "trtN = trtN + 1 trtK = 0 else trtK = trtK + 1 end TargetNearestEnemy() local done = trtN >= n or trtK >= 3 "
    "if done then trtKT = nil end return done end ")
LUA_QUEST = (
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtq(t) t = t or 'A Fine Mess' for i = 1, GetNumQuestLogEntries() do "
    "local ti, l, tag, h, c, done = GetQuestLogTitle(i) if ti == t then return 'qlog done=' .. tostring(done) end end return 'qlog absent' end "
    "function trtqo(t, k) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) if ti == t then SelectQuestLogEntry(i) "
    "local d = GetQuestLogLeaderBoard(k) return 'qobj' .. k .. ' ' .. tostring(d) end end return 'qobj absent' end ")
LUA_EMI = LUA_BASE + LUA_FOES + LUA_KILL + "return 'helpers'"
LUA_KERN = LUA_BASE + LUA_QUEST + (
    "function trtpk(n) ClearTarget() TargetByName(n, true) return 'asked' end "
    "function trtkd2(n) if UnitName('target') ~= n then return 'nil' end if UnitIsDead('target') then return 'dead' end return 'alive' end "
    "return 'helpers'")
LUA_TH = LUA_BASE + LUA_FOES + "return 'helpers'"
# b306k's route of 23 spots (spawns, waypoints and path spots); trtlead hops One 15-55 yd at a time, the next leg only once he is
# within 9.9 yd; trtstart takes the spot nearest his `.npc info` Position; trtleadsay says where it stopped
LUA_R = (
    "trtR = { {-618.8, 153.2, -199.7}, {-637.1, 101.8, -194.5}, {-639.9, 71.6, -183.2}, {-621.4, 51.8, -199.6}, {-600.1, 16.0, -179.7}, "
    "{-577.7, 28.6, -197.7}, {-533.1, 34.7, -199.1}, {-546.2, 76.7, -201.2}, {-553.2, 99.7, -202.1}, {-550.3, 138.4, -202.1}, "
    "{-542.8, 165.3, -193.6}, {-516.6, 208.8, -193.6}, {-493.9, 198.7, -193.6}, {-496.6, 163.4, -154.7}, {-503.0, 118.5, -154.7}, "
    "{-499.0, 71.5, -154.7}, {-509.6, 36.7, -156.5}, {-524.1, 17.9, -156.4}, {-508.7, 36.3, -156.5}, {-472.1, 43.8, -154.7}, "
    "{-451.3, 40.4, -154.7}, {-410.2, 39.5, -154.7}, {-390.8, 42.3, -154.8} } "
    "if not trtKS then trtKS = CreateFrame('Frame') trtKS:RegisterEvent('CHAT_MSG_SYSTEM') trtKS:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(arg1 or '', '^Position: (%-?%d+%.?%d*) (%-?%d+%.?%d*) (%-?%d+%.?%d*)') "
    "if x then trtK = { tonumber(x), tonumber(y), tonumber(z) } end end) end trtK = nil trtI = nil trtLegs = '' trtDone = false "
    "function trtstart() if not trtK then return 'start=nil' end local b, bd = 1, 1e9 for i = 1, table.getn(trtR) do local p = trtR[i] "
    "local dx, dy, dz = p[1] - trtK[1], p[2] - trtK[2], p[3] - trtK[3] local d = dx * dx + dy * dy + dz * dz "
    "if d < bd then b, bd = i, d end end trtI = b - 1 return string.format('start=%d at %.1f %.1f %.1f', b, trtK[1], trtK[2], trtK[3]) end "
    "function trtlead() if not trtI then return false end if UnitName('target') == 'Kernobee' and CheckInteractDistance('target', 3) ~= nil then "
    "trtLegs = trtLegs .. ' ' .. trtI if trtI >= table.getn(trtR) then trtDone = true return true end trtI = trtI + 1 local p = trtR[trtI] "
    "SendChatMessage(string.format('.go xyz %.1f %.1f %.1f 90', p[1], p[2], p[3]), 'SAY') end trttarget('Kernobee') return false end "
    "function trtleadsay() if trtDone then return 'lead done legs=' .. trtLegs end if trtI then SendChatMessage('.npc info', 'SAY') "
    "SendChatMessage('.mmaps path', 'SAY') end return 'lead stopped at ' .. tostring(trtI) .. ' legs=' .. trtLegs end return 'route ' .. table.getn(trtR)")
# a13's punchograph Lua: the bag count, the options (acquire, engineering), the pick by label, the drop
LUA_PG = (
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':') then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtopts() local o = { GetGossipOptions() } local a, e = 0, 0 for i = 1, table.getn(o), 2 do "
    "if o[i] == 'Acquire Higher Level Access Card' then a = a + 1 end if string.find(o[i], 'hidden schematics') then e = e + 1 end end return a, e end "
    "function trtpick(label) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do if string.find(o[i], label) then "
    "SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end return 'no option ' .. label end "
    "function trtdrop(id) local n = trtcount(id) if n > 0 then SendChatMessage('.additem ' .. id .. ' -' .. n, 'SAY') end "
    "return 'drop ' .. id .. ' x' .. n end return 'helpers'")
# the reload's reads and the valve's: a pick (the select pass), the read a frame later
LUA_RD = (
    "function trtsel(n) ClearTarget() TargetByName(n, true) return 'asked' end "
    "function trtth() if UnitName('target') ~= 'Mekgineer Thermaplugg' then return 'therma=none' end "
    "if UnitIsDead('target') then return 'therma=dead' end return 'therma=alive' end "
    "function trtgo() if GossipFrame:IsVisible() then local o = { GetGossipOptions() } return 'opts=' .. (table.getn(o) / 2) end return 'opts=0' end "
    "return 'reads'")
AUTO_STAT = "the card's Lua helpers: the monster-say record, the follow, the enemy scan, the kill loop"


def click_name(n, c=None):
    return A({"click": n}, c)


def heard(t, every=2, mx=40, mk=None):
    return until("return trtheard('%s')" % esc(t), every=every, mx=mx, mk=mk)


def see(flag, every=1, mx=40, mk=None):
    return until("return string.find(trtfoes(), '%s=1', 1, true) ~= nil" % flag, every=every, mx=mx, mk=mk)


def kills(n, mx=30):
    return until("return trtkill(%d, '.damage 30000 1 585')" % n, every=1, mx=mx,
                 c="FALLBACK: the pack falls to a GM hit (spell form), one by one; Emi stays out of it (the loop never hits a friendly unit)")


def flw(name=EMI):
    return lua("return trtfollow('%s')" % esc(name))


def gm_read(name, mk, cmd, tail=2):
    """A GM read at a unit picked by name: the pick, the mark, the dot-command (`.npc info`, `.list auras`)."""
    return [gm_pick(name), w(1), mark(mk), say(cmd), w(tail), clear_target(), w(0.5)]


def gobj(guid, mk, tail=2):
    return [mark(mk), say(".gobject info %d" % guid), w(tail)]


def spot(cmd, walk, why):
    return [say(cmd, "FALLBACK, shot spot: %s" % why), walk_to(*walk)]


def gn_setup(hop_cmd, hop_why, name, seen, cls=None, keep=None, ticks=10, lua_src=LUA_BASE + "return 'helpers'", pre=(), mid=(), extra=(),
             checks=(), text=None, after_keep=()):
    """Setup, a control step: GM and god on, out, unbound, a new instance by the hop; `pre` (hops, GM setup); the Lua helpers; the lab
    proof at `name`; `mid`; (if `keep`) GM off and the tidy; `extra`."""
    after = [lua(lua_src, AUTO_STAT)] + list(pre)
    if name:
        after += lab_proof(name)
    after += list(mid)
    if keep is not None:
        after += player() + tidy(keep, ticks) + list(after_keep)
    after += list(extra)
    chk = []
    if cls:
        chk.append(world_proof(cls, "ai", "%s runs the module's class (a C++ world) or EventAI (a rows world): the line names the mode "
                                          "this run played" % name))
    chk += list(checks)
    return setup_step(hop_cmd, hop_why, seen, after, more_checks=chk,
                      text=text or "a new Gnomeregan instance at %s; what stands within 28 yd of him dies to GM hits; the world proof is taken" % name)


def F_when(text, when, **kw):
    d = F(text, **kw)
    d["when"] = when
    return d


CPP_EMI = "npc_blastmaster_emi_shortfuseAI"
CPP_KERN = "npc_kernobeeAI"
CPP_TH = "boss_thermapluggAI"


# ================================================================ Emi: gn-emi-escort, gn-emi-fail
def emi_setup(modify_hp):
    flags = gm_read(EMI, "f0", ".npc info")
    mid = flags + slot_read(0, "sl0") + gobj(17633, "cs0") + gobj(6447, "cn00")
    if modify_hp:
        mid += [gm_pick(EMI), w(1),
                say(".modify hp 100000", "FALLBACK: the troggs killed her in i2-20261025-005739; `.modify hp` sets the maximum too, so it is "
                                         "set once here and never \"healed\""), w(1),
                mark("eh"), lua("return 'emi hp='..tostring(UnitHealthMax('target'))"), w(1), clear_target(), w(0.5)]
    chk = [E("npcFlags: 1.", "chat", after="f0", within=3, mn=1, premise=True, quote="EM1: at rest her npc flags are 1 (menu 799800 / `gn:579-590`); otherwise cannot judge"),
           idat(0, "sl0", 0, "EM1: slot 0 is 0 before the start; otherwise cannot judge", premise=True),
           E("GO State: 1", "chat", after="cs0", within=3, mn=1, premise=True, quote="EM8: the south cave-in 17633 rests shut (state 1); otherwise cannot judge"),
           E("GO State: 1", "chat", after="cn00", within=3, mn=1, premise=True, quote="EM16: the north cave-in 6447 rests shut (state 1); otherwise cannot judge")]
    if modify_hp:
        chk.append(E("emi hp=100000", "lua", after="eh", within=3, mn=1, premise=True, quote="she has 100000 hp (FALLBACK for a tank); otherwise cannot judge"))
    return gn_setup(".go creature 30136", "into the instance at Emi's spawn (the way through the tunnels is not what is tested)", EMI, 7998,
                    cls=CPP_EMI, keep=EMI, ticks=8, lua_src=LUA_EMI, mid=mid, checks=chk,
                    text="a new Gnomeregan instance at Emi; what stands near her dies to GM hits; the world proof, her flags, slot 0 and both cave-ins are read")


def emi_start_actions(sx):
    """Gossip and start: g1 the menu, s<sx> the pick."""
    return player() + [lua("return trtwatch()", "the client's monster-say record starts before she speaks")] + look(EMI, friendly=True) + \
        [click(30136), until("return GossipFrame:IsVisible()", every=1, mx=8), mark("g1"),
         lua("return 'opts='..trtopts('I am ready to begin')"), w(1), mark("op"), lua("return trtpick('I am ready to begin')"), w(3),
         lua("CloseGossip() return trtfollow('Blastmaster Emi Shortfuse')"), w(1)]


def grubbis_kill(mk):
    """Grubbis takes only half of a GM hit (`.damage 8200 1 585` removed 4100 of 6288 in gn-emi-escort-20261221-030038), so the hit is
    repeated every second until the client sees the corpse, then the wire death is waited for (the EventAI death rule 799803 needs it)."""
    n = "Grubbis"
    return [pick_alive(n), w(0.5), mark(mk),
            until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
                  "return (UnitName('target') == '%s' and UnitIsDead('target')) and true or false" % (n, n, n),
                  every=1, mx=20, sayc=GM_HIT % dmg_for(7361),
                  c="FALLBACK: the kill is a GM hit (spell form) repeated every second until the corpse is seen: one hit took only half of his health"),
            wait_for("wire", "hp- 7361 0/", 8, after=mk)]


def emi_escort_card():
    setup = emi_setup(True)
    a = emi_start_actions(1) + [mark("i1"), say(".debug instancedata 0"), w(2), gm_pick(EMI), w(1), mark("r1"), say(".npc info"), w(3),
                                clear_target(), flw()]
    c = [E("opts=1", "lua", after="g1", within=3, mn=1, quote="EM1: the menu \"I am ready to begin.\" is offered (slot 0 = 0; `gn:579-590`, `rows:553-562`)"),
         E("evaluate these tunnels", "chat", after="op", within=6, mn=1, quote="EM2: the start line \"With your help, I can evaluate these tunnels.\" (`gn:327-328`, `rows:283`)"),
         idat(0, "i1", 1, "EM2: slot 0 = 1 at the start (`gn:235-241`, `rows:470-473`)"),
         E("npcFlags: 0.", "chat", after="r1", within=3, mn=1, quote="EM3: her npc flags 1 -> 0 while she works (`gn:330`, `rows:285`)"),
         E("Faction Template: 113.", "chat", after="r1", within=3, mn=1, quote="EM4: her faction is 113 while she works (`gn:329`, `rows:284`)"),
         E("where these Troggs", "chat", anchor="evaluate these tunnels", anchor_log="chat", after="op", plus=4.5, within=1.5, mn=1,
           quote="EM5: INTRO_1 \"...find out where these Troggs are coming from\", 5 s after the start line (8bb8a7b11 `gn:331-340`: SAY_START, "
                 "the 5000 ms phase step; rows 799840 d1 -> d6)")]
    start = Step("Start", "she is clicked, the menu is read, option 0 starts the event: the line, slot 0 = 1, flags 0, faction 113 (EM1-EM5)", a, c)

    a = [flw(), heard("Such devastation", 2, 40), heard("quiet here", 2, 40), heard("too quiet", 2, 20), flw(),
         heard("Look! Over there", 2, 30), heard("Trogg incursion", 2, 20, "h1"),
         see("amb", 1, 40, "p1"), lua("return 'p1'..trtfoes()"), w(5)] + gobj(17633, "cs1") + \
        [mark("ec"), lua("return 'emi combat p1='..tostring(UnitAffectingCombat('target') == 1)", "printed, not judged"), w(1)] + \
        spot(".go xyz -527.0 -98.1 -155.3 90", (-527.8, -100.0), "the camera behind One hid her and the pack (b306e); the 2-yd walk sets the heading") + \
        [shot_off("pack1"), mark("kp1"), kills(9, 40), w(6), kills(2, 30), w(1), mark("kp1d"), flw(),
         see("amb", 1, 60, "p2"), lua("return 'p2'..trtfoes()"), w(1)] + gps_probe("g2p") + [kills(4, 20),
         heard("one charge is going to cut it", 2, 40, "ch1"), w(2), mark("gn1"), say(".gobject near 12"), w(3)] + \
        spot(".go xyz -527.0 -98.1 -155.3 90", (-528.9, -98.8), "charge 1 is left of One, the cave-in above (b306e)") + \
        [shot_off("charge1"), flw(), see("amb", 1, 60, "p3"), w(6), say(".debug instancedata 0", "a chat line inside the hold's window (EM13)"), w(8),
         mark("h3"), kills(2, 20), heard("The charges are set", 1, 40, "ch2"), flw(), w(1), mark("se")]
    c = [E("Such devastation", "chat", after="s2", before="se", mn=1, quote="EM6: WP4 \"Such devastation... what a horrible mess...\" (`gn:279-281`, `rows:174`)"),
         E("It's quiet here", "chat", after="s2", before="se", mn=1, literal=True, quote="EM7: INTRO_3 (`gn:348-352`, `rows:290`)"),
         E("too quiet", "chat", anchor="quiet here", anchor_log="chat", after="s2", plus=5.5, within=1.5, mn=1,
           quote="EM7: INTRO_4, 6 s after INTRO_3 (8bb8a7b11 `gn:352-358`, the 6000 ms phase step; rows 799842 d2 -> d8)"),
         E("Look! Over there", "chat", anchor="too quiet", anchor_log="chat", after="s2", plus=10.5, within=1.5, mn=1,
           quote="EM7: LOOK_1, 11 s after INTRO_4 (8bb8a7b11 `gn:356-370`: 9000 + 2000 ms, the turn to the cave-in between; rows 799842 d8 -> d19)"),
         E("Trogg incursion", "chat", anchor="Look! Over there", anchor_log="chat", after="s2", plus=4.5, within=1.5, mn=1,
           quote="EM7: HEAR_1, 5 s after LOOK_1 (8bb8a7b11 `gn:368-374`; rows 799842 d19 -> d24)"),
         F("go~ 146086 state 1 -> 0", anchor="Look! Over there", anchor_log="chat", after="s2", plus=0, within=4.5,
           quote="EM8: the south cave-in does not open before HEAR_1: the forbid window runs from LOOK_1 to HEAR_1 - 0.5 s (LOOK_1 is HEAR_1 - 5 s, "
                 "rows 799803 d19 -> d24)"),
         E("go~ 146086 state 1 -> 0", anchor="Look! Over there", anchor_log="chat", after="s2", plus=4.5, within=1.5, mn=1,
           quote="EM8: the south cave-in opens in the same tick as HEAR_1, window HEAR_1 - 0.5 s .. + 1 s (read from LOOK_1 + 4.5 s: HEAR_1 is LOOK_1 + 5 s): generic script 799803 (WP9 point script, "
                 "waittime 27000) d24 p0 says 4132 (HEAR_1), d24 p1 opens GO 17633 (command 11), d24 p2-4 summon pack 1"),
         E("GO State: 0", "chat", after="cs1", within=3, mn=1, quote="EM8: the south cave-in 17633 is open at p1 + 5 s (rows 799803 d24 p1)"),
         E("amb=1", "lua", after="p1", within=3, mn=1, quote="EM9: pack 1 (Caverndeep Ambushers) is out (`gn:372-375`, `rows:300-305`)"),
         E("attack start by 7998 on 6207", after="p1", within=16, mn=1,
           quote="EM10: she fights back when the Ambushers attack her: upstream has no passivity row, her only EventAI rows are 799801 (aggro say), "
                 "799802 (reached home -> emote 69, face the charges) and 799803 (summoned unit 7361 died)"),
         E("emotestate 7998 0 -> 69", after="p2", before="ch1", mn=1,
           quote="EM10: after the fight at WP11 she reaches home and EventAI 799802 p0 sets emote state 69 again (emotestate 0 -> 69)"),
         E("hp- 6207 0/", after="kp1", before="kp1d", per_unit=True, mn=9, quote="EM9: the nine Ambushers of pack 1 fell (the kill loop; wire deaths)"),
         E("attack start by 6207 on 7998", after="p1", within=16, mn=1,
           quote="EM25: pack 1 comes out at the open south cave-in and attacks Emi (the summons walk to the cave-in, `gn:143-158`; i1 r619 07:01:47, w1 07:06:56, "
                 "3 s after the spawn; the shot pack1 stays for the eye)"),
         F("one charge is going to cut it", "chat", anchor="at -571.4 -108.8", after="s2", within=9.5,
           quote="EM11: CHARGE_1 does not come before pack 2 + 10 s: pack 2 is WP11 arrival + 10 s (point script 799804 d10), CHARGE_1 (4133) is "
                 "point 12's script 799805, reached when WP11's 20000 ms wait ends. Pack 2 is read at its first spawn spot"),
         E("one charge is going to cut it", "chat", anchor="at -571.4 -108.8", after="s2", plus=9.5, before="se", mn=1,
           quote="EM11: CHARGE_1 \"I don't think one charge is going to cut it...\" = WP11 arrival + 20 s + her combat time (the wait does not "
                 "count in a fight), i.e. pack 2 + 10 s and later (pack 2 + 13.4 s in run gn-emi-escort-20261221-030038); script 799805 on point 12"),
         E("Explosive Charge", "chat", after="gn1", within=4, mn=1, quote="EM11: charge 1 stands at the south cave-in (`inst:156-158`)"),
         E("go+ 144065 state 1 at -535.2 -105.6", anchor="at -571.4 -108.8", after="s2", within=1, mn=1,
           quote="EM25: charge 1 appears at the south cave-in beside Emi with pack 2: phase 11 summons pack 2 and charge 1 in one step (`gn:381-386`, "
                 "`inst:166-168`; i1 and w1 r619: the same update as pack 2's first Ambusher; the shot charge1 stays for the eye)"),
         E("amb=1", "lua", after="p2", within=3, mn=1, quote="EM11: pack 2 (four) is out (`gn:377-390`)"),
         E("move 7998 run to", after="kp1", before="p2", mn=1,
           quote="EM12: after pack 1's fight she runs back to where it began (`ScriptedEscortAI.cpp:212` ReturnToCombatStartPosition; "
                 "i1-20261115-065801 `move 7998 run to -527.3 -98.5`); rows: update 20261118040000 starts her escort with the escort "
                 "state (START_MAP_EVENT datalong4 6), so her home after a fight is where it began"),
         # r619 (C++ i1-20261115-065801 red): the walk from CHARGE_1 to WP13 is not a fixed 3 s. On C++ she ran back after pack 1's fight to
         # where it began (`ScriptedEscortAI.cpp:212` ReturnToCombatStartPosition: `move 7998 run to -527.3 -98.5` 07:02:01.353), so the walk
         # from CHARGE_1 (07:02:32.5) took 6.3 s (WP13's `emotestate 7998 0 -> 69` 07:02:38.818) and pack 3 came at 07:02:48.767, CHARGE_1
         # + 16.2 s; rows w1 stayed at WP11 (no run back) and walked 3.3 s. EM12 reads the 10 s step from her arrival at WP13 (the stand
         # emote of `gn:293-295`): i1 + 9.95 s, w1 + 10.03 s
         E("at -571.3 -114.4", anchor="emotestate 7998 0 -> 69", after="ch1", plus=9, within=3, mn=1,
           quote="EM12: pack 3's first Ambusher, 10 s after she reaches WP13 (8bb8a7b11 `gn:264-265` CHARGE_1 as she leaves WP11, "
                 "`gn:293-295` the stand emote and the 10000 ms step at WP13, `gn:396-405` pack 3; rows 799844 p4 the map timer 799877 at 10000 ms). "
                 "r51 i3 (rows): pack 3 came 5 s before CHARGE_1, a rows defect (SHEET 9.2)"),
         E("go+ 144065 state 1 at -541.9 -98.5", anchor="at -571.3 -114.4", after="ch1", within=1, mn=1,
           quote="EM12: charge 2 appears with pack 3: phase 13 summons both in one step (`gn:396-401`, `inst:170-172`)"),
         E("at -570.3 -111.8", anchor="emotestate 7998 0 -> 69", after="ch1", plus=9, within=3, mn=1,
           quote="EM12: and pack 3's second Ambusher with it (8bb8a7b11 `gn:58-96`, the spawn table; rows 799877 p1)"),
         E("The charges are set", "chat", after="p3", before="se", mn=1, quote="EM13: CHARGE_2 \"The charges are set. Get back before they blow!\" is script 799806 d21, 11 s after pack 3 whether or not she fights: the upstream timer does not wait for a victim (rows 799806; the old C++ held it, a class-b difference); "
           "the window ends at se, not h3 + 15: a `within` holds the step open, and BLOW_1_10 (9.6 s after CHARGE_2 on i3) fell before the Blast step (r2, SHEET 9.3)")]
    south = Step("South", "she walks to the south cave-in: the lines, pack 1 and her passive stretch, charge 1, pack 3 held 13 s, CHARGE_2 (EM6-EM13, EM25)", a, c)

    a = [flw(), heard("Incoming blast in 10 seconds", 2, 60), heard("Incoming blast in 5 seconds", 1, 12, "bl5")] + gobj(17633, "cs2") + \
        [heard("FIRE IN THE HOLE", 1, 12, "b1"), w(5), mark("g12"), say(".gps", GPS), w(2), flw()] + \
        [w(0.5)] + gobj(17633, "cs3") + \
        spot(".go xyz -527.0 -98.1 -155.3 90", (-528.9, -98.8), "the cave-in above One, charges 1 and 2 left and right (b306e)") + \
        [shot_off("blast1"), flw(), heard("Well done! Without your help", 2, 40), heard("Did you hear something", 2, 20), w(1), mark("be")]
    c = [E("Incoming blast in 10 seconds", "chat", after="s3", before="be", mn=1, quote="EM14: BLOW_1_10 (`gn:293-302`, `rows:324`)"),
         E("Incoming blast in 5 seconds", "chat", anchor="Incoming blast in 10 seconds", anchor_log="chat", after="s3", plus=3.5, within=3, mn=1,
           quote="EM14: BLOW_1_5, 5 s after BLOW_1_10 (8bb8a7b11 `gn:297-305`, `:417-419`; rows 799845 d0 -> d5)"),
         E("GO State: 0", "chat", after="cs2", within=3, mn=1, quote="EM14: the south cave-in is still open before the blast"),
         E("FIRE IN THE HOLE", "chat", anchor="Incoming blast in 10 seconds", anchor_log="chat", after="s3", plus=8.5, within=3, mn=1,
           quote="EM14: BLOW_1 \"FIRE IN THE HOLE!\", 10 s after BLOW_1_10 (8bb8a7b11 `gn:417-423`; rows 799845 d10)"),
         E("start 12159 by 7998", anchor="Incoming blast in 10 seconds", anchor_log="chat", after="s3", plus=8.5, within=3, mn=1,
           quote="EM14: Explosion South 12159 is cast by Emi in the same tick as the shout: script 799807 d10 p0 yells 4137, d10 p1 casts 12159 "
                 "(wire `start 12159 by 7998`)"),
         E("spell 12159 by 7998 no targets", anchor="Incoming blast in 10 seconds", anchor_log="chat", after="s3", plus=8.5, within=3, mn=1,
           quote="EM14: the cast lands with no targets (wire `spell 12159 by 7998 no targets`), then d11 uses the charges and shuts the cave-in, "
                 "d12 despawns them"),
         E("GO State: 1", "chat", after="cs3", within=3, mn=1, quote="EM14: the south cave-in is shut again after the blast (`gn:428-437`)"),
         E("go- 144065", after="b1", before="be", mn=2, per_unit=True,
           quote="EM25: charges 1 and 2 are gone after the blast: phase 19 shuts the cave-in and uses both (`gn:428-437`, `inst:182-189`), and the used "
                 "charges despawn (i1 r619 07:03:39.131, w1 07:08:45.114, 7 s after the use); the cave-in shut is EM14's read (the shot blast1 stays for the eye)"),
         E("Well done! Without your help", "chat", after="b1", before="be", mn=1, quote="EM15: FINISH_1 (`gn:438-443`, `rows:334`)"),
         E("Did you hear something", "chat", after="b1", before="be", mn=1, quote="EM15: LOOK_2 (`gn:447`)")]
    blast = Step("Blast", "the south blast: 10 / 5 s, \"FIRE IN THE HOLE!\", Explosion 12159, the cave-in shut, her three lines (EM14, EM15, EM25)", a, c)

    a = [flw(), heard("heard something over there", 2, 20, "h2"), mark("cn0p")] + gobj(6447, "cn0") + [heard("More troggs! Ward them off", 2, 30, "ch3"), w(3)] + gobj(6447, "cn1") + \
        [see("amb", 1, 30, "p4"), lua("return 'p4'..trtfoes()"), w(1), kills(4, 30),
         see("bur", 1, 50, "p5"), lua("return 'p5'..trtfoes()"), w(1), kills(4, 30), w(4), kills(2, 30), flw(),
         wait_for("wire", "at -485.2 -89.6", 150, after="p5"), see("amb", 1, 30, "p6"), lua("return 'p6'..trtfoes()"), w(1)] + gps_probe("g6p") + \
        [wait_for("wire", "at -473.9 -107.4", 30, after="p6"), kills(8, 40), w(2), mark("p6d"),
         heard("The final charge is set", 2, 40, "ch4")] + \
        spot(".go xyz -511.7 -99.7 -152.3 90", (-510.2, -98.4), "the north cave-in ahead above One, charge 3 right, charge 4 and Emi left (b306e)") + \
        [shot_off("charge4"), flw(), w(1), mark("ne")]
    c = [E("heard something over there", "chat", after="s4", before="cn1", mn=1, quote="EM15: HEAR_2 (`gn:459`), read at the start of the north step, where pack 4's clause anchors on it"),
         E("GO State: 1", "chat", after="cn0", within=3, mn=1, quote="EM16: the north cave-in 6447 is shut before CHARGE_3 (`gn:263-270`)"),
         E("More troggs! Ward them off", "chat", anchor="heard something over there", anchor_log="chat", after="s4", plus=8.5, within=1.5, mn=1,
           quote="EM16: CHARGE_3 \"More troggs! Ward them off as I prepare the explosives!\" is HEAR_2 + 9 s: script 799807 (WP15 point script) d34 "
                 "HEAR_2, d43 line 4209"),
         E("go~ 146085 state 1 -> 0", anchor="heard something over there", anchor_log="chat", after="s4", plus=5.5, within=1.5, mn=1,
           quote="EM16: the north cave-in opens at HEAR_2 + 6 s, before the line: script 799807 d40 opens GO 6447 (command 11)"),
         E("GO State: 0", "chat", after="cn1", within=3, mn=1, quote="EM16: the north cave-in is open after CHARGE_3 (8bb8a7b11 `gn:267-274`; rows 799857 p2)"),
         E("at -477.9 -108.7", anchor="heard something over there", anchor_log="chat", after="s4", plus=11.5, within=1.5, mn=1,
           quote="EM16: pack 4's first Ambusher comes at HEAR_2 + 12 s at its first spawn spot (script 799807 d46, -477.94 -108.66); the four come one "
                 "every 5 s (d46, d51, d56, d61)"),
         E("at -474.6 -104.1", anchor="heard something over there", anchor_log="chat", after="s4", plus=26.5, within=1.5, mn=1,
           quote="EM29: pack 4's last Ambusher comes at HEAR_2 + 27 s (script 799807 d61, -474.60 -104.07)"),
         E("amb=1", "lua", after="p4", within=3, mn=1, quote="EM16: pack 4 (four) is out"),
         E("bur=1", "lua", after="p5", within=3, mn=1, quote="EM17: pack 5 has a Caverndeep Burrower 6206 (`gn:468-478`, `rows:345-351`)"),
         E("amb=1", "lua", after="p6", within=3, mn=1, quote="EM18: pack 6 (eight) is out (`gn:483-500`)"),
         E("hp- 6207 0/", after="p6", before="p6d", per_unit=True, mn=8,
           quote="EM18: the eight Ambushers of pack 6 fell: they come over 21 s (799809 d10 x4, d16, d21, d26, d31), so the kill window starts at the "
                 "last unit and runs through the kill time"),
         F("The final charge is set", "chat", anchor="at -485.2 -89.6", after="s4", within=9.5,
           quote="EM18: CHARGE_4 does not come before pack 6's first unit + 10 s: script 799809 (WP17 point script) d10 summons the first four, "
                 "d20 p1 says 4325. Pack 6 is read at its first spawn spot"),
         E("The final charge is set", "chat", anchor="at -485.2 -89.6", after="s4", plus=9.5, within=1.5, mn=1,
           quote="EM18: CHARGE_4 \"The final charge is set. Stand back!\" at pack 6's first unit + 10 s (799809 d20 p1, line 4325; d20 p0 resets "
                 "the emote, p2 sets run), 10 s before the last unit (d31)"),
         E("go+ 144065 state 1 at -503.9 -97.2", anchor="at -475.1 -100.0", after="s4", within=1, mn=1,
           quote="EM25: charge 3 appears at the north cave-in with pack 5: phase 26 summons both in one step (`gn:469-474`, `inst:174-176`; pack 5's "
                 "Burrower is read at its spawn spot, `gn:83`)"),
         E("go+ 144065 state 1 at -506.6 -88.8", anchor="at -485.2 -89.6", after="s4", within=1, mn=1,
           quote="EM25: charge 4 appears with pack 6's first four units: script 799809 d10 p0 respawns charge 4 (GO 3997158) in the same tick as "
                 "the summons p1-4 (the shot charge4 stays for the eye)")]
    north = Step("North", "the north cave-in opens with CHARGE_3, packs 4-6 (a Burrower in pack 5), CHARGE_4 (EM16-EM18, EM25)", a, c)

    a = [flw(), heard("10 seconds to blast", 2, 170), heard("5 seconds until detonation", 1, 12, "g3"), heard("We come from below", 1, 12), w(2),
         see("gru", 1, 8), flw()] + \
        spot(".go xyz -519.1 -122.0 -155.5 90", (-519.1, -123.0), "3 yd up the WP19 leg; Grubbis walks to her (b306e)") + \
        [until("if UnitName('target') ~= 'Grubbis' then TargetByName('Grubbis', true) return false end return CheckInteractDistance('target', 2) and true or false",
               every=1, mx=30, c="the selection proven first; Grubbis within 11 yd (a miss takes the shot anyway)"), FACE] + zoom_out() + \
        [shot_off("grubbis")] + \
        pull("Grubbis", 7361, "a7", "s5", att="attack start by 7361 on ") + [w(1), flw(), w(0.5), pick_alive("Grubbis"), FACE, MELEE_ON, w(3), MELEE_OFF,
                                             lua("return trtwatch()", "the record restarts before the finale")] + \
        grubbis_kill("gd") + kill_around(EMI, 10, why="FALLBACK: Chomper falls to a GM hit (kill_nearby); Emi is friendly and stays") + \
        [w(2), mark("i3"), say(".debug instancedata 0"), w(2),
         heard("Nice work!", 1, 15), heard("FIRE IN THE HOLE", 1, 15), w(6)] + gobj(6447, "cn2") + \
        [heard("Superb!", 2, 20, "fw"), lua("return 'emi='..trttarget('Blastmaster Emi Shortfuse')"), w(1), FACE] + zoom_out() + \
        [shot("fireworks"), w(1), mark("r2"), say(".npc info"), w(4)]
    c = [E("10 seconds to blast", "chat", anchor="move 7998 run to -520.0 -124.8", after="s5", plus=4.5, within=1.5, mn=1,
           quote="EM19: BLOW_2_10 at WP19 arrival + 2 s (the run to WP19 ends 3.0 s after its `move` line): script 799810 d2 p1 yells 4326"),
         E("5 seconds until detonation", "chat", anchor="move 7998 run to -520.0 -124.8", after="s5", plus=9.5, within=1.5, mn=1,
           quote="EM19: BLOW_2_5 at WP19 arrival + 7 s (script 799810 d7 p0, line 4327; d7 also summons Grubbis and Chomper)"),
         E("We come from below", "chat", anchor="move 7998 run to -520.0 -124.8", after="s5", plus=11.5, within=1.5, mn=1,
           quote="EM19: Grubbis \"We come from below! You can never stop us!\" at WP19 arrival + 9 s (Grubbis's script 799803 d2, after the d7 summon); "
                 "the WP17 wait does not count in a fight, so leftover Ambushers delay the arrival: anchored on the arrival, not on the step"),
         E("seen 7361 ", after="g3", within=14, mn=1, quote="EM19: Grubbis comes into view (pack 7; `gn:502-519`)"),
         E("seen 6215 ", after="g3", within=14, mn=1, quote="EM19: and Chomper with him"),
         E("at -476.4 -108.2", after="g3", within=14, mn=1, quote="EM25: Grubbis comes at the north cave-in, at his spawn spot (`gn:95`)"),
         E("at -473.1 -103.1", after="g3", within=14, mn=1,
           quote="EM25: and Chomper beside him, 6 yd off at his own spot (`gn:96`), in Grubbis's formation (`gn:165-168`; the shot grubbis stays for the eye)"),
         E("attack start by 6215 on ", after="g3", before="gd", mn=1, quote="EM20: Chomper joins the fight with Grubbis (`gn:163-165`, aggro together; `rows:374`); "
           "they start on Emi before One's pull, and Chomper stays on her (r2, SHEET 9.3)"),
         idat(0, "i3", 3, "EM21: Grubbis's death sets slot 0 = 3 (`gn:170-179`; `rows:184`, `:376`)"),
         E("Nice work!", "chat", after="gd", within=25, mn=1, quote="EM22: BLOW_SOON \"Nice work! I'll set off the charges...\" 7 s after his death: EventAI 799803 (summoned unit 7361 died) starts "
                 "generic script 799807, d7 p0 says 4329"),
         E("FIRE IN THE HOLE", "chat", anchor="Nice work!", anchor_log="chat", after="gd", plus=4.5, within=1.5, mn=1,
           quote="EM22: BLOW_2, 5 s after BLOW_SOON (script 799807 d7 -> d12, yell 4137)"),
         E("12158 by 7998", anchor="FIRE IN THE HOLE", anchor_log="chat", after="gd", plus=2.5, within=1.5, mn=1,
           quote="EM22: Explosion North 12158 by Emi, 3 s after BLOW_2 (script 799807 d12 -> d15 p1, triggered cast)"),
         E("GO State: 1", "chat", after="cn2", within=3, mn=1, quote="EM22: the north cave-in is shut after the blast (script 799807 d16 p2, command 87)"),
         E("go+ 103820", after="gd", before="r2", mn=3, per_unit=True,
           quote="EM22: the three Red Rockets respawn on Grubbis's death: EventAI 799803 p1-3 respawn GO guids 8100283-8100285 (entry 103820) for 3600 s"),
         E("Superb!", "chat", anchor="FIRE IN THE HOLE", anchor_log="chat", after="gd", plus=12.5, within=1.5, mn=1,
           quote="EM22: FINISH_2 \"Superb! Because of your help...\", 13 s after BLOW_2 (script 799807 d12 -> d25 p1, line 4446)"),
         E("11542 by 7998", anchor="FIRE IN THE HOLE", anchor_log="chat", after="gd", plus=12.5, within=1.5, mn=1,
           quote="EM22: the Fireworks 11542 by Emi with FINISH_2 (script 799807 d25 p0, triggered cast; p2 ends the map event with success)"),
         E("npcFlags: 0.", "chat", after="r2", within=4, mn=1, quote="EM23: after the finale her npc flags stay 0: no second start (D8; read while One stands by her: the C++'s walk-off "
           "defect, slot 0 3 -> 2 and the menu again, gn-rows README GN2, is not read)")]
    grubbis = Step("Grubbis", "WP19: the countdown, Grubbis and Chomper, the fight, slot 0 = 3, the north blast and the fireworks (EM19-EM23, EM25)", a, c)
    return finish(setup, [start, south, blast, north, grubbis])


add("gn-emi-escort", "Emi-Shortfuse", "Gnomeregan: Emi Shortfuse's trogg defence, the whole escort, both worlds (EM1-EM23, EM25, EM26)", emi_escort_card(), 540, "both",
    header=["Measures EM1-EM23, EM25, EM26 (SHEET 1.4). One card for the whole escort: it is one timeline of 19 waypoints that cannot be started "
            "half-way. Emi's packs and Grubbis fall to GM hits once their reads are taken (FALLBACK); she gets 100000 hp so the troggs do not kill "
            "her (`.modify hp` sets the maximum too). The expectations follow the upstream escort rows (generic scripts 799803-799810, EventAI 799801-799803): "
            "each timed line and event is anchored on the event before it, from the row delays, a window of - 0.5 s to + 1 s. Emi has no passivity "
            "row (EM10 reads that she fights back and the emote 69 reset); the waits do not count in a fight, so WP11's CHARGE_1 and WP19's countdown "
            "are read from their own arrival, not from the step. The Grubbis kill repeats the GM hit (it lands half). The shots are taken at b306e's spots. "
            "Known difference not read: her aggro line (EM24, a chance)."],
    timeout=1200)


def emi_fail_card():
    setup = emi_setup(False)
    a = emi_start_actions(1) + [flw(), heard("Trogg incursion", 2, 80), see("amb", 1, 40, "p1"), lua("return 'p1'..trtfoes()"),
                                wait_for("wire", "go~ 146086 state 1 -> 0", 40, after="op"), w(0.5), mark("go")]
    c = [E("evaluate these tunnels", "chat", after="op", within=6, mn=1, quote="EM2: the start line (`gn:327-328`, `rows:283`)"),
         E("go~ 146086 state 1 -> 0", anchor="Look! Over there", anchor_log="chat", after="op", plus=4.5, within=1.5, mn=1,
           quote="EM8: the south cave-in opens while she lives, in the same tick as HEAR_1 (LOOK_1 + 5 s) (script 799803 d24 p0 says 4132, p1 opens GO 17633)")]
    start = Step("Start", "the event is started and run to pack 1: the south cave-in opens (EM2, EM8)", a, c)

    a = [pick(EMI), w(0.5), mark("ed"), say(GM_HIT % 5000, "FALLBACK: the troggs' job; her death by a GM hit (spell form)"),
         wait_for("wire", "hp- 7998 0/", 12, after="p1"), mark("k2"), w(0.3), mark("i2"), say(".debug instancedata 0", "read at once: her death ends it at once"),
         w(2), clear_target()] + \
        gobj(17633, "cs2") + gobj(6447, "cn2") + [w(0.5), mark("am"), lua("return 'after'..trtfoes()"), w(1)]
    c = [E("hp- 7998 0/", after="s2", before="i2", mn=1, premise=True, quote="she dies (the GM hit or the troggs); otherwise cannot judge"),
         idat(0, "i2", 2, "EF1: her death sets slot 0 = 2 (FAIL) at once, read 0.3 s after it: her JustDied sets it in the death's own update "
              "(8bb8a7b11 `gn:220-225`; `inst:108-146`); rows: the death event 799805 ends the map event 799860, failed, and its failure script "
              "799850 p0 sets it (before this update the map event's 1 s condition tick)", within=1.5),
         E("GO State: 1", "chat", after="cs2", within=3, mn=1, quote="EF2: the south cave-in she opened is shut again (8bb8a7b11 `gn:227-230`; rows 799850 p1-p2)"),
         E("GO State: 1", "chat", after="cn2", within=3, mn=1, quote="EF2: and the north cave-in is shut"),
         E("amb=0", "lua", after="am", within=3, mn=1, quote="EF3: her summons are gone (`gn:225-229` by guid; rows after gn-rows: each summon a map event target with the failure "
           "script 799852, D6 fixed; the old rows' 90 yd sweep: a red there is D6)")]
    dies = Step("Dies", "she dies to a GM hit: slot 0 = 2, both cave-ins shut, her summons gone (EF1-EF3)", a, c)

    a = gm_on() + [pick(EMI), say(".respawn", "FALLBACK: her respawn time is a week"), w(2), mark("rs0"), w(5)] + [say(".go creature 30136", "FALLBACK, setup: back to her spawn"), w(5)] + \
        player() + [lua("return trtwatch()")] + gm_read(EMI, "rs", ".npc info") + look(EMI, friendly=True) + \
        [click(30136), until("return GossipFrame:IsVisible()", every=1, mx=8), mark("g2"), lua("return 'opts='..trtopts('I am ready to begin')"), w(1),
         mark("op2"), lua("return trtpick('I am ready to begin')"), w(3), lua("CloseGossip() return trtfollow('Blastmaster Emi Shortfuse')"), w(1),
         mark("i4"), say(".debug instancedata 0"), w(2)]
    c = [E("npcFlags: 1.", "chat", after="rs", within=3, mn=1, quote="EF4: after her respawn her npc flags are 1 again (`gn:583`; template flags; rows 10901348)"),
         E("opts=1", "lua", after="g2", within=3, mn=1, quote="EF4: and the menu is offered again with slot 0 = 2 (`gn:583`; menu 799800)"),
         E("evaluate these tunnels", "chat", after="op2", within=6, mn=1, quote="EF5: the second start line"),
         idat(0, "i4", 1, "EF5: a second start sets slot 0 = 1 again (`gn:592-606`; `rows:470`)")]
    again = Step("Again", "she respawns (a GM command): the menu is back and a second start works as the first (EF4, EF5)", a, c)

    a = [heard("where these Troggs", 1, 15), w(5), mark("lp"), say(".debug instancedata 0", "the second escort runs: her check is armed"), w(2)] + gm_on() + \
        [mark("lo"), say(".go xyz -524.1 17.9 -156.4 90", "FALLBACK: One leaves her, 157 yd from her spawn: past the escort's 100 yd, inside the instance's "
                         "250 yd view, so her AI still runs (GM on: nothing aggroes on the landing)"),
         w(0.5), walk_to(-522.8, 19.4, "the 2-yd walk ends the follow"), w(5), mark("lx"), say(".debug instancedata 0"), w(2),
         say(".go creature 30136", "FALLBACK: back at her spawn, to look for her"), w(3)] + player() + [
         w(1), mark("lg"), lua("return 'emi='..trttarget('Blastmaster Emi Shortfuse')"), w(1)]   # GM off first: a GM sees a despawned unit (`Creature.cpp:2400-2402`), gn-emi-fail r619
    c = [idat(0, "lp", 1, "she escorts One again before he leaves (slot 0 = 1, 13 s after the second start, One beside her); otherwise cannot judge",
              premise=True),
         idat(0, "lx", 2, "EF6: the escort fails within 5 s of One leaving: the lost check runs every 5 s out of combat (8bb8a7b11 "
              "`ScriptedEscortAI.cpp:307-326`), One alone past 100 yd is lost (`:17`, `:239`), and that calls her JustDied (slot 0 = 2, `gn:220-225`) "
              "and ResetEscort (`:332-349`); rows: the held 5001 ms check 799804 ends the map event 799860, failed, where 901354 holds "
              "(CONDITION_ESCORT 25, 5, 100), its failure script 799850 p0. Read 6 s after the port"),
         E("emi=nil", "lua", after="lg", within=3, mn=1,
           quote="EF6: and she is gone from her spawn: ResetEscort's DisappearAndDie with no instant respawn (8bb8a7b11 `ScriptedEscortAI.cpp:332-349`, "
                 "`:34`; her spawn time is a week); rows 799850 p9. Read with GM off: a GM in GM mode sees a despawned unit (`Creature.cpp:2400-2402`), "
                 "and the GM off redraws One's view")]
    lost = Step("Lost", "One leaves her past 100 yd during the second escort: it fails within 5 s and she disappears (EF6)", a, c)
    return finish(setup, [start, dies, again, lost])


add("gn-emi-fail", "Emi-Shortfuse", "Gnomeregan: Emi Shortfuse's failure, a second start and a lost player, both worlds (EM2, EM8, EM26, EF1-EF6)", emi_fail_card(), 230, "both",
    header=["Measures EM2, EM8, EM26 and EF1-EF6 (SHEET 1.5). Emi is started and followed to pack 1 (the south cave-in opens), then killed by a GM hit "
            "(FALLBACK: the troggs' job) as soon as the cave-in opens: r51 held Start 120 s (EM8's window) and pack 1 killed her inside it, before Dies. EF3 reads `amb=0` beside her: equal after the gn-rows apply (D6 fixed); on the old rows (the 90 yd sweep) a red is D6. "
            "EF6: after the second start One ports 157 yd away (FALLBACK) and the slot is read 6 s later; the C++'s first check of a second run "
            "comes after what the first run left (0-5 s), the rows' 1.5 s after the +9 s step, so One leaves 13 s after the start, when both have "
            "checked once. Cites marked 8bb8a7b11 are that commit's lines; rows cites by id are the line of update 20261117110000. Not carded: EF7."],
    timeout=400)



# ================================================================ Kernobee: gn-kernobee, -fuse, -killed, -timer
LUA_KB = "return 'kern='..trttarget('Kernobee')..' bomb='..trttarget('Alarm-a-bomb 2600')"


# b306k's 23 route spots (LUA_R) and the end spot: the walk's ground, cleared before the accept (gn-kernobee r70)
KERN_ROUTE = [(-618.8, 153.2, -199.7), (-637.1, 101.8, -194.5), (-639.9, 71.6, -183.2), (-621.4, 51.8, -199.6), (-600.1, 16.0, -179.7),
              (-577.7, 28.6, -197.7), (-533.1, 34.7, -199.1), (-546.2, 76.7, -201.2), (-553.2, 99.7, -202.1), (-550.3, 138.4, -202.1),
              (-542.8, 165.3, -193.6), (-516.6, 208.8, -193.6), (-493.9, 198.7, -193.6), (-496.6, 163.4, -154.7), (-503.0, 118.5, -154.7),
              (-499.0, 71.5, -154.7), (-509.6, 36.7, -156.5), (-524.1, 17.9, -156.4), (-508.7, 36.3, -156.5), (-472.1, 43.8, -154.7),
              (-451.3, 40.4, -154.7), (-410.2, 39.5, -154.7), (-390.8, 42.3, -154.8), (-331.0, -3.0, -153.0)]


def route_clear():
    """The route's trash dies before the accept (GM on, a GM AoE at every spot, FALLBACK). gn-kernobee r70 (i2-20261102-051011): the
    hops pulled a train onto One near leg 16, Kernobee fought it ~90 s and stood; the 5 min timer ran out (27745) and the lead stopped
    at 17. The C++ walk takes ~300 s of the 300 s even without a stall, so nothing may hold him on the way."""
    a = gm_on()
    for k, (x, y, z) in enumerate(KERN_ROUTE, 1):
        a += [say(".go xyz %.1f %.1f %.1f 90" % (x, y, z), "FALLBACK, setup: route spot %d of %d, GM on" % (k, len(KERN_ROUTE)) if k == 1 else None),
              w(2), say(".aoedamage 60000 35", "FALLBACK, setup: the trash within 35 yd of the spot dies (no train on the walk)" if k == 1 else None), w(1)]
    return a + [say(".combatstop"), w(1), say(".go creature id 7850", "FALLBACK, setup: back at Kernobee"), w(4)]


def kern_setup(clear=False):
    chk = [E("npcFlags: 2.", "chat", after="f0", within=3, mn=1, premise=True,
             quote="KN1: at rest he lies as dead, npc flags 2 (`gn:651-655`, `:806-813`; `rows:185`, `:222-223`); otherwise cannot judge")]
    return gn_setup(".go creature 30135", "into the instance at the first of the pool's spots (the long way through the tunnels is not what is tested)",
                    KERN, 7850, cls=CPP_KERN, keep=None, lua_src=LUA_KERN,
                    pre=[say(".go creature id 7850", "FALLBACK, setup: pool 9002 (max 1) has put him on one of eight spots; from inside the map this "
                                                     "picks the spawned member (b306k)"), w(4)],
                    mid=(route_clear() if clear else []) + gm_read(KERN, "f0", ".npc info"), checks=chk,
                    text="a new Gnomeregan instance at Kernobee, the pool's spawned member; %sthe world proof and his npc flags are read" %
                         ("his route's trash is dead; " if clear else ""))


def kern_accept():
    a = player() + [lua("return trtwatch()", "the client's monster-say record starts before he speaks"),
                    lua("return 'kern='..trttarget('Kernobee')"), w(1), mark("a1"), A({"click": KERN}), w(1),
                    until("return trtaccept() == 'accepted'", every=2, mx=10), w(3),
                    lua("return 'kern='..trttarget('Kernobee')"), w(1), mark("f1"), say(".npc info"), w(2),
                    mark("qa"), lua("return trtq()"), w(1), shot_off("accepted", )]
    a[-1] = shot_off("accepted", "the camera only: a face would turn One off the walk")
    c = [E("Get me out of here", "chat", after="a1", within=25, mn=1, quote="KN2: the accept: \"Get me out of here!\" and he stands (`gn:816-817`, `rows:477-478`)"),
         E("Self-destruct sequence activated", "chat", after="a1", within=25, mn=1, quote="KN3: the bomb: \"Self-destruct sequence activated.\" (`gn:828`, `rows:486`)"),
         E("npcFlags: 0.", "chat", after="f1", within=3, mn=1, quote="KN4: his npc flags 2 -> 0 while he walks (`FollowerAI::StartFollow`; `rows:480`)"),
         E("qlog done=nil", "lua", after="qa", within=3, mn=1, quote="KN1: quest 2904 is in the log and not complete"),
         EYES("accepted", "KN2: Kernobee stands and the bomb runs to him")]
    return Step("Accept", "One clicks him and takes A Fine Mess: the line, the bomb's line, npc flags 0, the quest in the log (KN1-KN4)", a, c)


def kern_walk_acts():
    return [w(20, "the bomb walks about 86 yd to him first (phase 1: he waits for it)"), pick(KERN),
            mark("w"), A({"step_back": 15}, "a player's walk 15 yd straight away from him, then facing him again"), w(8),
            lua("return trttarget('Kernobee')"), w(1), mark("n1"),
            lua("return 'near follow='..tostring(CheckInteractDistance('target', 3) ~= nil)", "CheckInteractDistance answers 1 or nil"), w(1),
            lua("return trttarget('Alarm-a-bomb 2600')"), w(1), mark("n2"),
            lua("return 'bomb near='..tostring(CheckInteractDistance('target', 4) ~= nil)"), w(1),
            lua("return trttarget('Kernobee')"), w(1), FACE] + zoom_out() + [shot_off("walk")]


WALK_SHORT = [", blocked after %d." % n for n in range(1, 5)] + ["target gone"]


def walk_premises(mk):
    """b306k's walk premise, for `step_back`: the client logged the step (`test: step back 15.0 yd -> ...`), and it was not stopped
    by a wall within 5 yd (`, blocked after 0.x yd walked` ... `4.x`): otherwise "he follows" proves nothing (b306k: a wall east of
    the spawns 1246216 and 1246217 stopped a walk within 1.7 yd, i3-20261025-112159)."""
    return [E("test: step back 15.0 yd -> ", "trt", after=mk, within=9, mn=1, premise=True,
              quote="the walk was made and the client answered it; otherwise cannot judge"),
            F(", blocked after 0.", "trt", after=mk, within=9, any_=WALK_SHORT, premise=True,
              quote="One walked at least 5 yd (no wall stopped him sooner); otherwise \"he follows\" proves nothing")]


def kern_walk():
    c = walk_premises("w") + [E("near follow=true", "lua", after="n1", within=3, mn=1, quote="KN5: he follows One at a walk once the bomb is within 10 yd (`gn:695-711`; `rows:186`, `:224-225`, `:403-404`; D9, D10)"),
         E("bomb near=true", "lua", after="n2", within=3, mn=1, quote="KN6: the bomb follows him (`gn:827`, `rows:485`)"),
         EYES("walk", "KN14: Kernobee walks with the bomb behind him")]
    return Step("Walk", "One walks 15 yd away from him: he follows and the bomb with him (KN5, KN6, KN14)", kern_walk_acts(), c)


def kern_exit_acts():
    """The legs to the exit spot; marks hop1, st, led, exit, x (the bomb's line), xe (the step's end: KN7 / KN8 read up to it, so
    the step is not held and the fuse's 20 s fall in the next step, r51)."""
    return [mark("hop1"), lua("return trtwatch()"), lua(LUA_R, "b306k's route: 23 spawn, waypoint and path spots; trtlead hops One 15-55 yd at a time"),
            lua("return 'kern='..trttarget('Kernobee')"), w(1), mark("p0"), say(".npc info"), w(2),
            mark("st"), lua("return trtstart()", "the spot nearest his `.npc info` Position"),
            until("return trtlead()", every=2, mx=180,
                  c="FALLBACK: the legs are `.go xyz` hops (said by trtlead), the next one only when he is within 9.9 yd; One stays a player (`.gm off`) "
                    "for the escort checks; the 250 yd run through the tunnels is not what is tested"),
            mark("led"), lua("return trtleadsay()"), heard("I see the exit", 1, 10), FACE, shot_off("exit"),
            heard("Anti-escape countermeasures", 1, 10, "x"), w(1), mark("xe")]


def kern_exit_checks():
    return [E("start=", "lua", after="st", within=2, mn=1, premise=True, quote="the route starts at his spot (his `.npc info` Position was read); otherwise cannot judge"),
            F("start=nil", "lua", after="st", within=2, premise=True, quote="his Position from `.npc info` was read; otherwise the lead does not start"),
            E("lead done", "lua", after="led", within=3, mn=1, quote="he came after One on every leg to the exit spot (within 9.9 yd)"),
            E("I see the exit", "chat", after="hop1", before="xe", mn=1, quote="KN8: near the exit spot: \"I see the exit! Hurry, hurry!\" (`gn:743-748`; `rows:188`, `:228-229`; D9)"),
            E("Anti-escape countermeasures", "chat", after="hop1", before="xe", mn=1, quote="KN7: the bomb near the exit spot: \"Anti-escape countermeasures activated. Self-destruct in t-minus 20 seconds...\" (`gn:728-740`; `rows:187`, `:226-227`, `:405-406`; D9)"),
            EYES("exit", "KN8: Kernobee and the bomb at the exit spot")]


def kern_exit():
    return Step("Exit", "the legs to the exit spot: he says he sees the exit, the bomb starts its 20 s fuse (KN7, KN8)", kern_exit_acts(), kern_exit_checks())


def kernobee_card():
    setup = kern_setup(clear=True)
    a = [mark("hop2")] + gm_on() + [say(".go xyz -331 -3 -153 90", "FALLBACK: One at the end spot (75 yd); he must follow inside the fuse"), w(5)] + player() + \
        [lua("return trtwatch()"), heard("Thank you for rescuing me", 1, 40, "end"), w(1), mark("qe"), lua("return trtq()"), w(1), w(5),
         mark("gone"), lua(LUA_KB), w(1), FACE, shot_off("kend")]
    c = [E("Thank you for rescuing me", "chat", after="hop2", within=45, mn=1, quote="KN9: within 20 s of the bomb's line he is at the end: \"Thank you for rescuing me!\" (`gn:751-760`; `rows:189`, `:230-231`, `:411-413`; D11)"),
         E("qlog done=1", "lua", after="qe", within=3, mn=1, quote="KN9: A Fine Mess is complete"),
         E("spell 27745 by", after="end", within=3, mn=1, quote="KN10: 2.5 s after the thanks (end is the poll that heard it, at most 1 s late), 27745 by the bomb: the end sets `nextStep = 5` with `m_nextStepTimer = 2500` (`gn:750-752`) and step 5 explodes it (`gn:660-690`); rows 901345 -> MAP_TIMER 2500 ms -> 785041 (`rows:414-416`)"),
         E("kern=nil bomb=nil", "lua", after="gone", within=3, mn=1, quote="KN10: both are gone (DisappearAndDie)"),
         EYES("kend", "KN10: neither Kernobee nor the bomb stands")]
    end = Step("End", "One is at the end spot: the thanks, the credit, the explosion, both gone (KN9, KN10)", a, c)
    return finish(setup, [kern_accept(), kern_walk(), kern_exit(), end])


add("gn-kernobee", "Kernobee", "Gnomeregan: Kernobee's walk, quest 2904 A Fine Mess, the whole way (KN1-KN10, KN13, KN14)", kernobee_card(), 300, "both",
    header=["Measures KN1-KN10, KN13, KN14 (SHEET 1.6). One walk: accept, the bomb comes, he follows, the exit spot, the end. The route to the exit spot "
            "is led by `.go xyz` hops (FALLBACK, said): the 250 yd run through the tunnels is not what is tested. KN11 and KN12 (the group) need a "
            "bot and are not carded."],
    timeout=900, setup={"quests_absent": [2904]})


def kernobee_fuse_card():
    setup = kern_setup()
    a = [say(".gps", GPS), w(8), say(".gps", GPS), w(8), say(".gps", GPS), w(8), say(".gps", GPS), w(4),
         mark("fz"), lua("return trtq()"), w(1), lua("return trtpk('Kernobee')"), w(1), mark("fk"), lua("return 'kern='..trtkd2('Kernobee')"), w(1),
         lua("return trtpk('Alarm-a-bomb 2600')"), w(1), mark("fb"), lua("return 'bomb='..trtkd2('Alarm-a-bomb 2600')"), w(1)]
    c = [F("Thank you for rescuing me", "chat", after="s3", within=27, quote="KF5: One stays at the exit spot: no \"Thank you\" (the end spot is not reached; `gn:751-760`)"),
         E("spell 27745 by", after="s3", within=27, mn=1, quote="KF3: 20 s after the bomb's line, 27745 (`gn:767-782`; `rows:405-410`)"),
         E("hp- 7850 0/", after="s3", within=27, mn=1, quote="KF3: and he dies (the explosion's damage)"),
         E("qlog done=-1", "lua", after="fz", within=3, mn=1, quote="KF3: A Fine Mess is failed (his JustDied; `rows:421-422` in the same way)"),
         E("kern=dead", "lua", any_=["kern=nil"], after="fk", within=3, mn=1, quote="KF4: he is dead or gone"),
         E("bomb=dead", "lua", any_=["bomb=nil"], after="fb", within=3, mn=1, quote="KF4: and the bomb is gone too (`gn:775`; `rows:409`)")]
    fuse = Step("Fuse", "One stays at the exit spot and does not go on: 20 s after the bomb's line it explodes and kills him, the quest fails (KF3-KF5)", a, c)
    return finish(setup, [kern_accept(), kern_exit(), fuse])


add("gn-kernobee-fuse", "Kernobee", "Gnomeregan: Kernobee, the 20 s fuse at the exit spot (KN1, KN7, KN8, KN13, KF3-KF5)", kernobee_fuse_card(), 200, "both",
    header=["Measures KN1, KN7, KN8, KN13, KF3-KF5 (SHEET 1.7). One leads him to the exit spot (the route is FALLBACK hops, as in gn-kernobee) and "
            "stops there, 61 yd short of the end spot: the fuse runs out. The fuse windows count from the step mark of Fuse (set two seconds after "
            "the bomb's line was heard; the Exit step ends there and is not held, r51)."],
    timeout=600, setup={"quests_absent": [2904]})


def kernobee_killed_card():
    setup = kern_setup()
    a = [w(20, "the bomb walks to him first"), pick(KERN), A({"step_back": 15}, "a player's walk away from him: he follows"), w(8),
         lua("return trttarget('Kernobee')"), w(1), mark("kd"),
         say(GM_HIT % 5000, "FALLBACK: the troggs' job; his death by a GM hit (spell form)"),
         wait_for("wire", "hp- 7850 0/", 8, after="kd"), w(3), mark("qf"), lua("return trtq()"), w(4), mark("bg"),
         lua("return 'bomb='..trttarget('Alarm-a-bomb 2600')"), w(1), shot_off("dead")]
    c = [E("hp- 7850 0/", after="kd", within=8, mn=1, premise=True, quote="he dies to the GM hit; otherwise cannot judge"),
         E("qlog done=-1", "lua", after="qf", within=3, mn=1, quote="KF1: his death fails 2904 (`gn:799-805`; `rows:421-422`)"),
         E("bomb=nil", "lua", after="bg", within=3, mn=1, quote="KF1: the bomb is gone (DisappearAndDie)"),
         EYES("dead", "KF1: Kernobee lies dead and the bomb is nowhere")]
    killed = Step("Killed", "he dies while he walks: the quest fails and the bomb is gone (KF1)", a, c)
    a = gm_on() + [gm_pick(KERN), w(1), mark("rc"), say(".npc info", "the GM's selection is his corpse: `.respawn` respawns only a dead "
                                                                      "selected creature (`Commands.cpp:4972-4990`); r51's `.respawn` without it did nothing"), w(2),
                   mark("rs"), say(".respawn", "FALLBACK: his respawn time is a week"), w(6),
                   say(".go creature id 7850", "FALLBACK, setup: pool 9002 (max 1) may put the respawned member on another spot (b306k)"), w(4)] + \
        gm_read(KERN, "f2", ".npc info")
    c = [E("(current): 0.", "chat", after="rc", within=3, mn=1, premise=True, quote="the GM's selection before `.respawn` is his corpse (health 0); otherwise the respawn is not asked and cannot judge"),
         E("(current): 985.", "chat", after="f2", within=3, mn=1, premise=True, quote="the unit read after `.respawn` is a living Kernobee (health 985); otherwise cannot judge"),
         E("npcFlags: 2.", "chat", after="f2", within=3, mn=1, quote="KF2: after the respawn he lies again, npc flags 2, the quest offered (`gn:651-655`; `rows:185`, `:222-223`)")]
    resp = Step("Respawn", "he respawns (a GM command): npc flags 2 again, the quest is offered (KF2)", a, c)
    return finish(setup, [kern_accept(), killed, resp])


add("gn-kernobee-killed", "Kernobee", "Gnomeregan: Kernobee dies while he walks, and respawns (KN1, KN13, KF1, KF2)", kernobee_killed_card(), 150, "both",
    header=["Measures KN1, KN13, KF1, KF2 (SHEET 1.7). He is killed by a GM hit (FALLBACK: the troggs' job) after One has walked 15 yd away and he "
            "follows."],
    timeout=400, setup={"quests_absent": [2904]})


def kernobee_timer_card():
    setup = kern_setup()
    acc = kern_accept()
    a = acc.actions + [until("if UnitName('target') ~= 'Alarm-a-bomb 2600' then TargetByName('Alarm-a-bomb 2600', true) return false end "
               "return CheckInteractDistance('target', 4) ~= nil", every=2, mx=60, mk="t0",
               c="the bomb has come to One and Kernobee (28 yd: a few seconds before it is within 10 yd of him, where the C++ starts the 5 minutes, `gn:695-711`)"),
         say(".gps", GPS),
         until("return trttarget('Kernobee') == 'nil'", every=10, mx=40, sayc=".gps", mk="tx",
               c="One stays; a chat line every 10 s keeps the forbid's window readable; the loop ends when he is gone"),
         w(1), lua("return 'timer kern='..trttarget('Kernobee')..' bomb='..trttarget('Alarm-a-bomb 2600')"), w(1), mark("tm"),
         lua("return 'timer kern='..trttarget('Kernobee')..' bomb='..trttarget('Alarm-a-bomb 2600')"), w(1),
         mark("qt"), lua("return trtq()"), w(1), shot_off("timer")]
    c = acc.checks + [
         F("spell 27745 by", after="a1", within=300, quote="KF6: no explosion before the 5 minutes are up: the 5 minutes start after the accept (a1), "
           "when the bomb is within 10 yd of him (`gn:695-711`, step 1 -> 2), and run out in step 2 (`gn:712-725`; `rows:190`, `:417-420`)"),
         E("spell 27745 by", after="a1", before="tx", mn=1, quote="KF6: 5 minutes after the bomb came, 27745 by the bomb"),
         E("timer kern=nil bomb=nil", "lua", after="tm", within=3, mn=1, quote="KF6: both are gone"),
         E("qlog done=-1", "lua", after="qt", within=3, mn=1, quote="KF6: the quest fails for the group: GN2 (fork 2f1607273) calls `FollowerAI::JustDied` "
           "on the expiry; the rows end map event 785050 as failed 0.2 s after the explosion (901346 -> 785043 (MAP_TIMER 200 ms) -> 901341; Q2 turned)"),
         F("Thank you for rescuing me", "chat", after="a1", before="tx", quote="KF6: no completion without the end spot"),
         EYES("timer", "KF6: neither Kernobee nor the bomb stands")]
    wait = Step("Wait", "One takes A Fine Mess and stays: 5 minutes after the bomb came it explodes, both are gone, the quest stays open "
                        "(KN1-KN4, KF6; one step, so the windows count from the accept, r51)", a, c)
    return finish(setup, [wait])


add("gn-kernobee-timer", "Kernobee", "Gnomeregan: Kernobee, the 5-minute timer (KN1, KN13, KF6)", kernobee_timer_card(), 420, "both",
    header=["Measures KN1, KN13, KF6 (SHEET 1.7). One stays where he is: 5 minutes after the bomb came, 27745, both gone, the quest failed. "
            "The origin of the 5 minutes on the card is the accept (a1, the mark before the click): the C++ starts them later, when the bomb is "
            "within 10 yd of him (`gn:695-711`, step 1 -> 2, about 9 s on), so the explosion comes after a1+300 and the forbid to a1+300 holds "
            "(r51: 309.7 s on C++, 311 s on rows). The accept and the wait are one step: a mark of a later step would start after the accept's "
            "holds. The quest is left open, not failed: "
            "`DisappearAndDie` does not call `JustDied` (`Creature.cpp:3288`)."],
    timeout=800, setup={"quests_absent": [2904]})


# ================================================================ Thermaplugg: gn-thermaplugg, gn-thermaplugg-evade
FACES = [9593, 9265, 11994, 6388, 6755, 28327]
ATT7800 = LINE_ATT % 7800
BOMB_ATT = ATT7800


def faces_read(mk):
    acts = [mark(mk)]
    for g in FACES:
        acts += [say(".gobject info %d" % g), w(2)]
    return acts


def therm_rest(premise):
    """The reads of TP1: slot 1, the door, the six faces. Returns (actions, checks)."""
    a = slot_read(1, "sl1") + door_read(6910, "dr0") + faces_read("fz0")
    c = [idat(1, "sl1", 0, "TP1: slot 1 is 0 before the fight; otherwise cannot judge", premise=True),
         E("GO State: 1", "chat", after="dr0", within=3, mn=1, premise=True, quote="TP1: the Final Chamber door 6910 rests in state 1; otherwise cannot judge"),
         F("GO State: 0", "chat", after="fz0", within=14, premise=True, quote="TP1: the six faces are dark before the fight (state 1); otherwise cannot judge")]
    return a, c


def therm_setup():
    a, c = therm_rest(True)
    return gn_setup(".go creature 30139", "into the instance at Thermaplugg (the way through the workshop is not what is tested; the hop passes the "
                    "Workshop Door 12003 and the lift)", THERMA, 7800, cls=CPP_TH, keep=None, lua_src=LUA_TH, mid=a, checks=c,
                    text="a new Gnomeregan instance at Thermaplugg, One stays a GM (no tidy: nothing else stands in his room, and `.gm off` at his "
                         "spawn would pull him before the Pull step, r51); the world proof is taken; slot 1, the door and the six faces are read at rest")


def therm_card():
    setup = therm_setup()
    # --- Pull
    a = engage(THERMA, 7800, "a") + [lua("CastSpellByName('Attack') return 'attack'", "the pull: `.damage 1` and Attack (b306t)"), FACE, MELEE_ON,
                                         w(2), mark("s1p"), say(".debug instancedata 1"), w(2), mark("d1"), say(".gobject info 6910"), w(2),
                                         mark("fa"), say(".gobject info 11994"), w(2), w(10), FACE] + zoom_out() + [shot_off("bombs"),
                                         w(31, "the six faces are read from a+50 on: the third Activate Bomb comes by a+49 (10-15 s, then 12-17 s)"),
                                         ] + faces_read("fl") + [w(2), MELEE_OFF]
    c = [premise_att(7800, THERMA, "a"),
         T(ATT7800, "Usurpers! Gnomeregan is mine", 0, 3, "TP2: the aggro yell (`tp:93`; `rows:234`)", since="a", log="chat"),
         idat(1, "s1p", 1, "TP3: slot 1 = 1 at the pull (`tp:97`; `rows:235`)"),
         E("GO State: 1", "chat", after="d1", within=3, mn=1, quote="TP4: the door stays state 1 in the fight (`inst:189-197`; `rows:236-237`; D18)"),
         E("GO State: 0", "chat", after="fa", within=3, mn=1, quote="TP5: face 3 (11994) is lit at the pull (`inst:198-199`; `rows:238`)"),
         T(ATT7800, "seen 7915 hp", 0, 17, "TP6: the first Walking Bomb about 3 s on (`inst:296`; `rows:239`, `:426`)", since="a"),
         TS(ATT7800, 11511, 7800, 8, 10, "TP7: Activate Bomb at 10-15 s (`tp:69`, `:184-194`; `rows:195`, `:244`)", since="a"),
         TS(ATT7800, 10101, 7800, 15, 8, "TP8: Knock Away on the victim at 17-20 s (`tp:68`, `:177-180`; `rows:192`, `:240`)", since="a"),
         TS(ATT7800, 11504, 7915, 0, 50, "TP12: a Walking Bomb within 5 yd casts 11504 (base 791501)", since="a"),
         E("GO State: 0", "chat", after="fl", within=14, mn=2, quote="TP9: Activate Bomb lights a random face: two or more are lit at a+50, after three casts (`tp:184-194`, `:235-245`; `rows:427-434`; D16: a chance of about (1/6)^3 = 0.5 % that every pick hits face 3)"),
         EYES("bombs", "TP11: the Walking Bombs fall between him and the lit face and follow him (D14)")]
    pull_s = Step("Pull", "the pull: the yell, slot 1 = 1, the door shut, face 3 lit, the first bomb, Activate Bomb and Knock Away, a second face by a+50 (TP2-TP9, TP11, TP12)", a, c)
    # --- Button
    a = [mark("kw"), wait_for("wire", "spell 10101 by 7800 ", 22, after="kw",
                              c="r2 (SHEET 9.3): the hop waits for his Knock Away (every 17-20 s, `tp:68`, `:177-180`); a knock between the hop "
                                "and the click threw One off the button (OutOfRange, i1 and i3), so the click now lands about 9 s into the 17 s gap"),
         say(".go object 6748", "FALLBACK: a hop across the room to the button of face 3; One stays a player (`.gm on` takes One off his threat "
                                 "list, `Player::SetGameMaster`, and he would evade and darken every face himself)"), w(2)] + \
        slot_read(1, "sb") + door_read(11994, "fb0") + [mark("bt"), click_obj(6748), w(3), mark("fb"), say(".gobject info 11994"), w(2), shot_off("button")]
    c = [idat(1, "sb", 1, "the fight is still on at the button (slot 1 = 1, no evade); otherwise face 3 may be dark for another reason and the card cannot judge", premise=True),
         E("GO State: 0", "chat", after="fb0", within=3, mn=1, premise=True, quote="face 3 is lit right before the click; otherwise the click cannot be judged"),
         E("GO State: 1", "chat", after="fb", within=3, mn=1, quote="FB1: the button 6748 darkens face 3 (`tp:257-258`, `inst:303-308`; `rows:452`)"),
         EYES("button", "FB1: face 3 is dark")]
    button = Step("Button", "One uses the button of face 3: the face goes dark (FB1)", a, c)
    # --- Phase
    a = [pick_alive(THERMA), FACE,
                                                                                          lua("CastSpellByName('Attack') return 'attack'", "he came after One to the button; the hold walks One in"), MELEE_ON] + \
        hp_to(THERMA, 48, "h", "p", 1500) + [w(22), MELEE_OFF]
    yell = "My machines are the future"
    c = [E(yell, "chat", after="h", within=84, mn=1, quote="TP13: below half: \"My machines are the future! They'll destroy you all!\" (`tp:162-166`; `rows:193`, `:241`; D20)"),
         E("11130 by 7800", after="h", anchor=yell, anchor_log="chat", plus=0, within=21, mn=1, quote="TP14: phase two: Knock Away 11130 (area) every 12 s (`tp:170-175`; `rows:194`, `:243`; D17)"),
         E("11795 by 7800", after="h", anchor=yell, anchor_log="chat", plus=0, within=18, mn=1, quote="TP15: phase two: Activate Bomb 11795 every 6-12 s (`tp:186-189`; `rows:196`, `:247-249`)")]
    phase = Step("Phase", "below half: the yell, then Knock Away 11130 and Activate Bomb 11795 (TP13-TP15)", a, c)
    # --- Death
    a = kill(THERMA, 7800, "d", dmg_for(7800)) + [w(3)] + slot_read(1, "dd") + door_read(6910, "dr") + faces_read("fz")
    c = [idat(1, "dd", 3, "TP18: his death sets slot 1 = 3 (DONE; `tp:83-89`, `inst:200-213`; `rows:204`, `:257-265`)"),
         E("GO State: 0", "chat", after="dr", within=3, mn=1, quote="TP18: the door 6910 is open (state 0)"),
         F("GO State: 0", "chat", after="fz", within=14, quote="TP18: and every face is dark")]
    death = Step("Death", "he dies to a GM hit: slot 1 = 3, the door open, every face dark (TP18)", a, c)
    return finish(setup, [pull_s, button, phase, death])


add("gn-thermaplugg", "Thermaplugg", "Gnomeregan: Mekgineer Thermaplugg, the whole fight (TP1-TP9, TP11-TP15, TP18, TP20, FB1)", therm_card(), 280, "both",
    header=["Measures TP1-TP9, TP11-TP15, TP18, TP20 and FB1 (SHEET 1.8, 1.10). The timed windows count from his first attack on One (the wire's "
            "`attack start` line); the phase windows from the phase yell. D16 (which faces light) can be red by chance (about 0.5 %): run it again. "
            "TP11 is a shot with him selected: the bombs are the picture, a falling bomb is not selectable. The Button step hops One to the button 6748 as "
            "a player (no `.gm on`: a GM is taken off the threat list and he would evade, which darkens the faces by itself); he follows One there "
            "and the Phase step picks him again where he stands. The hop waits for his Knock Away first, so no knock throws One off the button before the click "
            "(r2, SHEET 9.3). A premise reads slot 1 = 1 and face 3 lit right before the click."],
    timeout=600)


def therm_evade_card():
    setup = therm_setup()
    a = engage(THERMA, 7800, "a") + [w(2), mark("s1p"), say(".debug instancedata 1"), w(2), mark("fa"), say(".gobject info 11994"), w(2)]
    c = [premise_att(7800, THERMA, "a"),
         T(ATT7800, "Usurpers! Gnomeregan is mine", 0, 3, "TP2: the aggro yell (`tp:93`; `rows:234`)", since="a", log="chat"),
         idat(1, "s1p", 1, "TP3: slot 1 = 1 at the pull (`tp:97`; `rows:235`)"),
         E("GO State: 0", "chat", after="fa", within=3, mn=1, quote="TP5: face 3 (11994) is lit at the pull (`inst:198-199`; `rows:238`)")]
    pull_s = Step("Pull", "the pull: the yell, slot 1 = 1, face 3 lit (TP2, TP3, TP5)", a, c)
    a = [mark("lv"), say(OUTSIDE, "FALLBACK: One leaves the instance as a player (`.gm on` would make him evade by itself); he evades"),
         until("return not IsInInstance()", every=1, mx=20), w(20, "outside, 20 s: he goes home")]
    leave = Step("Leave", "One leaves the instance for 20 s: he evades (TE1)", a, [])
    a = [mark("bk")] + gm_on() + [say(".go creature 30139", "FALLBACK, setup: back to him with GM on (he is at home and would fight a player)"), w(12),
         mark("sl2"), say(".debug instancedata 1"), w(2), mark("dr2"), say(".gobject info 6910"), w(2), mark("fe"), say(".gobject info 11994"), w(2)]
    c = [E("seen 7800 hp", after="bk", within=20, mn=1, premise=True, quote="the landing shows him to the wire (the room's units are in view); otherwise the bomb forbid proves nothing"),
         idat(1, "sl2", 2, "TE1: he went home: slot 1 = 2 (FAIL; `tp:106-109`; `rows:266-267`)"),
         E("GO State: 0", "chat", after="dr2", within=3, mn=1, quote="TE2: the door 6910 is open at home (`inst:200-213`; `rows:268-275`)"),
         E("GO State: 1", "chat", after="fe", within=3, mn=1, quote="TE2: face 3 is dark at home"),
         F("seen 7915 ", after="bk", within=18, quote="TE3: his Walking Bombs are gone at home (`tp:110-117`; `rows:276`): none comes into view on the landing")]
    back = Step("Back", "One returns: slot 1 = 2, the door open, face 3 dark, no bombs (TE1-TE3)", a, c)
    a = engage(THERMA, 7800, "a2") + [w(2), mark("sl3"), say(".debug instancedata 1"), w(2), mark("fa2"), say(".gobject info 11994"), w(2)] + \
        kill(THERMA, 7800, "d", dmg_for(7800), 10)
    c = [T(ATT7800, "Usurpers! Gnomeregan is mine", 0, 3, "TE4: a second pull behaves like the first: the yell (`tp:93`)", since="a2", log="chat"),
         idat(1, "sl3", 1, "TE4: slot 1 = 1 again"),
         E("GO State: 0", "chat", after="fa2", within=3, mn=1, quote="TE4: face 3 is lit again")]
    again = Step("Again", "the second pull: the yell, slot 1 = 1, face 3 lit; he is killed to leave the instance clean (TE4)", a, c)
    return finish(setup, [pull_s, leave, back, again])


add("gn-thermaplugg-evade", "Thermaplugg", "Gnomeregan: Thermaplugg evades and is pulled again (TP1-TP3, TP5, TP20, TE1-TE4)", therm_evade_card(), 200, "both",
    header=["Measures TP1-TP3, TP5, TP20 and TE1-TE4 (SHEET 1.9). One leaves the instance as a player for 20 s (FALLBACK) and returns with GM on; he went home. The bombs "
            "(TE3) are read from the wire as a forbid on `seen 7915` after the landing (GM is on from the return to the second pull: a GM sees nothing hostile "
            "by TargetNearestEnemy, so b306te's Lua count proved nothing)."],
    timeout=500)



# ================================================================ gn-punchographs (EM26 proof, PG1-PG6, PG8)
PG_A, PG_B, PG_C, PG_D = 32374, 29116, 31904, 32381


def pg_hop(guid, why):
    """A hop to a Punchograph by its guid (`.go object`, as a13 did: the server picks the spot beside it), GM off, what stands near dies."""
    return gm_on() + [say(".go object %d" % guid, "FALLBACK, setup: %s" % why), w(8)] + player() + tidy("-", 8) + [w(1)]


def pg_menu(guid, mk, tag, shot_name=None):
    """Click the object, wait for the frame, read its options and text (tag), turn to it and take the shot."""
    acts = [mark(mk), click_obj(guid), until("return GossipFrame:IsVisible()", every=1, mx=8), w(1), lua(gossip_read(tag)), w(1)]
    if shot_name:
        acts += [FACE] + zoom_out() + [shot_off(shot_name)]
    return acts


def pg_pick(label, tag, wait=4):
    return [lua("return trtpick('%s')" % label), w(wait), lua("CloseGossip() return 'closed'"), w(2)]


def pg_bag(id_, mk):
    return [mark(mk), lua("return 'bag %d=' .. trtcount(%d) .. ' end'" % (id_, id_)), w(1)]


def pg_drop(*ids):
    acts = [clear_target()]
    for i in ids:
        acts += [lua("return trtdrop(%d)" % i, "FALLBACK, setup: no card of an earlier run in the bags"), w(1)]
    return acts


def punch_card():
    pre = gm_add(".quest add 2930", "Data Rescue (2930) is incomplete: the access options are offered only then") + \
        pg_drop(9279, 9280, 9281, 9282, 9316, 9327) + \
        [say(".additem 9279", "FALLBACK, setup: the White Punch Card is the quest's start item"), w(1),
         say(".unlearn 3959", "FALLBACK, setup: the Discombobulator Ray is not known (the engineering option's condition)"), w(1),
         say(".learn 4036", "FALLBACK, setup: Engineering (apprentice), so that `.setskill` takes"), w(1),
         say(".setskill 202 1 300", "FALLBACK, setup: Engineering 1 of 300 (a13)"), w(1)]
    setup = setup_step(None, "", None, [lua(LUA_PG, "the card's Lua helpers: the bag count, the options, the pick by label, the drop")] + pre,
                       text="the quest 2930 is taken, the White Punch Card is in the bags, Engineering is 1 and the Discombobulator Ray unknown; "
                            "One stands outside Gnomeregan on map 0")
    # --- A: 3005-A on map 0 (PG1, PG8)
    a = pg_hop(PG_A, "to Punchograph 3005-A (guid 32374), outside on map 0") + \
        pg_menu(PG_A, "pa", "pa", "menuA") + pg_pick("Acquire Higher Level", "pa") + pg_bag(9280, "pa9")
    c = [E("pa options=1 [Acquire Higher Level Access Card]", "lua", after="pa", within=15, mn=1,
           quote="PG1, PG8: 3005-A outside on map 0 offers the access card with 9279 held and no 9280 (`pg:15-22`; `rows:492-501`)"),
         E("bag 9280=1 end", "lua", after="pa9", within=3, mn=1, quote="PG1: the option gives the Yellow Punch Card 9280 (`pg:70`; `rows:463`)"),
         EYES("menuA", "PG1: the gossip window of 3005-A with one option")]
    st_a = Step("A", "3005-A outside on map 0: the access option, the Yellow Punch Card 9280 (PG1, PG8)", a, c)
    # --- B: a new instance (the world proof at Emi), 3005-B (PG2)
    acts, chk = new_instance("b", ".go creature 30136", "into the instance at Emi (the world proof is taken at her)", 7998)
    a = gm_on() + acts + lab_proof(EMI) + pg_hop(PG_B, "to Punchograph 3005-B (guid 29116)") + \
        pg_menu(PG_B, "pb", "pb", "menuB") + pg_pick("Acquire Higher Level", "pb") + pg_bag(9282, "pb9")
    c = list(chk) + [world_proof(CPP_EMI, "ai", "Emi runs the module's class (a C++ world) or EventAI (a rows world): the line names the mode this run played"),
                     E("pb options=1 [Acquire Higher Level Access Card]", "lua", after="pb", within=15, mn=1,
                       quote="PG2: 3005-B offers the access card with 9280 held and no 9282 (`pg:23-30`; `rows:503-512`)"),
                     E("bag 9282=1 end", "lua", after="pb9", within=3, mn=1, quote="PG2: the option gives the Blue Punch Card 9282 (`pg:71`; `rows:464`)"),
                     EYES("menuB", "PG2: the gossip window of 3005-B with one option")]
    st_b = Step("B", "a new instance (the world proof at Emi); 3005-B: the access option, the Blue Punch Card 9282 (PG2, EM26)", a, c)
    # --- C: 3005-C (PG3)
    a = pg_hop(PG_C, "to Punchograph 3005-C (guid 31904)") + pg_menu(PG_C, "pc", "pc", "menuC") + pg_pick("Acquire Higher Level", "pc") + \
        pg_bag(9281, "pc9") + pg_menu(PG_C, "pc2", "pc2") + [lua("CloseGossip() return 'closed'"), w(2)]
    c = [E("pc options=1 [Acquire Higher Level Access Card]", "lua", after="pc", within=15, mn=1,
           quote="PG3: 3005-C offers the access card with 9282 held and no 9281 (`pg:31-38`; `rows:514-523`)"),
         E("bag 9281=1 end", "lua", after="pc9", within=3, mn=1, quote="PG3: the option gives the Red Punch Card 9281 (`pg:72`; `rows:465`)"),
         E("pc2 options=0 ", "lua", after="pc2", within=15, mn=1, quote="PG3: with 9281 held no option is offered again (a13 step 1)"),
         EYES("menuC", "PG3: the gossip window of 3005-C with one option")]
    st_c = Step("C", "3005-C: the access option, the Red Punch Card 9281; with it held no option again (PG3)", a, c)
    # --- D: 3005-D (PG4)
    a = pg_hop(PG_D, "to Punchograph 3005-D (guid 32381)") + \
        [mark("pd"), click_obj(PG_D), until("return GossipFrame:IsVisible()", every=1, mx=8), w(1),
         lua("local a, e = trtopts() return 'pd acq=' .. a .. ' eng=' .. e"), w(1), lua(gossip_read("pdx")), w(1)] + [FACE] + zoom_out() + \
        [shot_off("menuD")] + pg_pick("Acquire Higher Level", "pd") + pg_bag(9316, "pd9")
    c = [E("pd acq=1 eng=0", "lua", after="pd", within=15, mn=1,
           quote="PG4: 3005-D offers the access card with 9281 held and no 9316, and no engineering option without 9327 (`pg:39-44`; `rows:525-534`)"),
         E("bag 9316=1 end", "lua", after="pd9", within=3, mn=1, quote="PG4: the option gives the Prismatic Punch Card 9316 (`pg:73`; `rows:466`)"),
         EYES("menuD", "PG4: the gossip window of 3005-D with one option")]
    st_d = Step("D", "3005-D: the access option, the Prismatic Punch Card 9316 (PG4)", a, c)
    # --- Engineering (PG5)
    a = gm_add(".additem 9327", "the Security DELTA Data Access Card is in the bags (PG5)") + \
        [mark("pe1"), click_obj(PG_D), until("return GossipFrame:IsVisible()", every=1, mx=8), w(1),
         lua("local a, e = trtopts() return 'pe1 eng=' .. e"), w(1), lua("CloseGossip() return 'closed'"), w(2)] + \
        gm_add(".setskill 202 160 300", "Engineering 160 (PG5)") + \
        [mark("pe2"), click_obj(PG_D), until("return GossipFrame:IsVisible()", every=1, mx=8), w(1),
         lua("local a, e = trtopts() return 'pe2 eng=' .. e"), w(1),
         lua("return trtpick('hidden schematics')"), w(5), lua("CloseGossip() return 'closed'"), w(2),
         mark("pe3"), click_obj(PG_D), until("return GossipFrame:IsVisible()", every=1, mx=8), w(1),
         lua("local a, e = trtopts() return 'pe3 eng=' .. e"), w(1), lua("CloseGossip() return 'closed'"), w(2)]
    c = [E("pe1 eng=0", "lua", after="pe1", within=15, mn=1, quote="PG5: with 9327 but Engineering 1 no engineering option (`pg:41-42`, `:58-63`; condition 901330 / 901331)"),
         E("pe2 eng=1", "lua", after="pe2", within=15, mn=1, quote="PG5: with 9327 and Engineering 160, 3959 unknown: the option \"Use engineering to access hidden schematics!\" (`rows:536-551`)"),
         E("pe3 eng=0", "lua", after="pe3", within=15, mn=1, quote="PG5: after the option 4031 taught 3959, the option is gone (`pg:74`)")]
    st_e = Step("Engineering", "3005-D's engineering option: not at Engineering 1, offered at 160, taught, then gone (PG5)", a, c)
    # --- No quest (PG6)
    a = pg_drop(9281) + [say(".additem 9282", "FALLBACK, setup: the Blue Punch Card, so that 3005-C would offer with the quest"), w(1)] + \
        gm_add(".quest remove 2930", "without Data Rescue no access option (PG6)") + \
        pg_hop(PG_C, "back to Punchograph 3005-C (guid 31904)") + pg_menu(PG_C, "pq", "pq") + [lua("CloseGossip() return 'closed'"), w(2)]
    c = [E("pq options=0 ", "lua", after="pq", within=15, mn=1, quote="PG6: without 2930 no access option, though 9282 is held (`pg:52-64`; condition 901302)")]
    st_q = Step("No quest", "without the quest 2930 3005-C offers nothing, though the Blue Punch Card is held (PG6)", a, c)
    return finish(setup, [st_a, st_b, st_c, st_d, st_e, st_q])


add("gn-punchographs", "_events", "Gnomeregan: the Matrix Punchographs, quest 2930 Data Rescue, the whole card chain (EM26, PG1-PG6, PG8)", punch_card(), 260, "both",
    header=["Measures EM26 (the world proof at Emi, in step B), PG1-PG6 and PG8 (SHEET 1.11). The chain goes A (outside, map 0), B, C, D and the "
            "engineering option; each Punchograph is reached by `.go object <guid>` (FALLBACK, as a13) and its menu read from Lua. The card chain "
            "relies on the card each step gives (9280, 9282, 9281, 9316); the bags are emptied of an earlier run's cards first. The create spells "
            "are instant except 4031 (the engineering one): castingTimeIndex 14 is 3000 ms (the index of Greater Heal 2060 and Frostbolt 25304), and the "
            "card waits 5 s after the pick, standing still."],
    timeout=600, setup={"quests_absent": [2930]})


# ================================================================ gn-reload (EM26, TP18, TP20, L1-L4, X1, X2)
RELOAD_UNLOAD_DELAY_MS = 20000
RELOAD_WAIT = 30
EXIT_AT = (-312.2, -4.6)  # areatrigger 322's box, map 90 (the exit)
ENTRY_AT = (-5161.3, 939.6)  # areatrigger 324's box, map 0 (the entrance)
RELOAD_CONF = ("NEEDS `Instance.UnloadDelay <= %d` in the world's mangosd.conf (release default 1800000; i2 and i3 have 20000, "
               "i1, w1 and w2 have 1800000): a lab conf value set by the lab, never in a release conf. One leaves the bound instance, waits %d s "
               "outside and enters again; the empty map has unloaded and the entry builds a new map from the save. If the map did not unload, "
               "the load marker (a summoned Rabbit, never saved) is still there and the control step makes the card \"cannot judge: "
               "Instance.UnloadDelay too long on this world\", never red." % (RELOAD_UNLOAD_DELAY_MS, RELOAD_WAIT))
MARKER_LUA = ("TargetByName('Rabbit', true) local r = UnitName('target') ClearTarget() if r == 'Rabbit' then return 'marker=present' end "
              "return 'marker=none'")


def out_in(tag):
    """Two steps: out through the areatrigger 322 (still bound) and the wait; in through 324. A Rabbit (entry 721, never saved)
    marks the map. Marks mk<tag>, out<tag>, wx<tag>, m2<tag>, gx<tag>, re0<tag>, re<tag>, wi<tag>, gi<tag>, m3<tag>."""
    a = [say(ENTRANCE, "FALLBACK, setup: beside the exit inside the same instance; the way out is a player's"), w(4)] + player() + [
        mark("mk" + tag), say(".npc summon 721", "FALLBACK, setup: a Rabbit (entry 721) as the load marker: a summon is not saved"), w(3),
        lua(MARKER_LUA), w(1),
        walk_to(*EXIT_AT, c="a player's walk into areatrigger 322 (the exit): out to map 0, still bound"),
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
           quote="X2: the player's walk into areatrigger 322 takes One out to map 0 (`areatrigger_teleport` 322), no GM port; the instance stays bound"),
         E("Map: 0 (", "chat", after="gx" + tag, within=3, mn=1, literal=True,
           quote="X2: and the `.gps` read says map 0 (the exit's landing; the reply's first line `Map: 0 (Eastern Kingdoms)`)")]
    out = Step("Out " + tag, "One walks out through the exit, still bound, and waits outside while the empty map unloads", a, c)
    a = [mark("re0" + tag), walk_to(*ENTRY_AT, c="a player's walk into areatrigger 324 (the entrance): back into the bound instance"),
         until("return IsInInstance()", every=1, mx=20, mk="re" + tag),
         mark("wi" + tag), lua("if IsInInstance() then return 'wi%s inside' end return 'wi%s outside'" % (tag, tag),
                               "where the walk alone took One (before any GM fallback)"), w(0.5),
         until("return IsInInstance()", every=8, mx=3, sayc=ENTRANCE,
               c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
         lua("if IsInInstance() then return 'gn-reload: inside' end return 'gn-reload: outside'", "where One is: the control step reads it"),
         mark("gi" + tag), say(".gps", GPS), w(2),
         w(8), mark("m3" + tag), lua("if IsInInstance() then return 'm3%s inside' end return 'm3%s outside'" % (tag, tag), "where One is after the entrance"), w(1)]
    c = [E("wi%s inside" % tag, "lua", after="wi" + tag, within=3, mn=1,
           quote="X1: the player's walk into areatrigger 324 takes One back in, to map 90 (`areatrigger_teleport` 324), no GM port"),
         E("Map: 90 (", "chat", after="gi" + tag, within=3, mn=1, literal=True,
           quote="X1: the `.gps` read says map 90 (the reply's first line `Map: 90 (Gnomeregan)`; its last line's `(Map: 1 VMap: 1)` cannot match)"),
         E("X: -329", "chat", after="gi" + tag, within=3, mn=1, quote="X1: and the landing is the entrance's -329.1 -3.2 -152.85 (`areatrigger_teleport` 324)")]
    inn = Step("In " + tag, "One walks back in through the entrance: a new map loads the save", a, c)
    return [out, inn]


def lab_proof2(name, mk):
    """The lab proof's twin for a second unit (the first is `ai`): a pick by name, the mark, `.npc aiinfo`."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20), w(1), mark(mk), say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def reload_card():
    mid = [say(".debug instancedata 0 3", "FALLBACK: Emi's event is gn-emi-escort's; this card reads the load"), w(1)] + \
        slot_read(0, "d0") + hop(".go creature 30139", "to Thermaplugg: the Final Chamber (his fight is gn-thermaplugg's)") + lab_proof2(THERMA, "ai2")
    chk = [idat(0, "d0", 3, "slot 0 = 3 before the load (the write; a premise of the load); otherwise cannot judge", premise=True),
           world_proof(CPP_TH, "ai2", "Thermaplugg runs the module's class (a C++ world) or EventAI (a rows world): the line names the mode this run played")]
    setup = gn_setup(".go creature 30136", "into the instance at Emi's spawn (the world proof is taken at her)", EMI, 7998, cls=CPP_EMI, keep=None,
                     lua_src=LUA_BASE + "return 'helpers'", pre=[lua(LUA_RD, "the card's Lua reads: a pick and the read of it a frame later")],
                     mid=mid, checks=chk,
                     text="a new Gnomeregan instance at Emi (the world proof), slot 0 written 3, then at Thermaplugg (the world proof); One stays a GM "
                          "(no tidy: `.gm off` there would pull him before the Done step, r51)")
    a = engage(THERMA, 7800, "a") + [w(1)] + kill(THERMA, 7800, "d", dmg_for(7800)) + [w(3)] + slot_read(1, "d1") + [w(1)]
    c = [idat(1, "d1", 3, "TP18: his death sets slot 1 = 3 before the load (a premise of the load); otherwise cannot judge", premise=True)]
    done = Step("Done", "Thermaplugg is pulled and dies to a GM hit: slot 1 reads 3 before the load (TP18)", a, c)

    cyc = out_in("1")

    a = slot_read(1, "l1") + slot_read(0, "l0") + \
        hop(".go creature 30136", "Emi's spot: the read needs her in view") + gm_read(EMI, "lf", ".npc info") + \
        hop(".go creature 30139", "Thermaplugg's spot: the read needs his corpse in view") + player() + \
        [sel(THERMA), w(1), mark("lt"), lua("return trtth()"), w(1)] + \
        [mark("lg"), say(".gobject info 6910", "a GM read of the Final Chamber door: a note, no clause (module defect 13)"), w(3)]
    c = [idat(1, "l1", 3, "L1: slot 1 = 3 survives a load (`inst:219-231`, `:233-251`; rows the generic save)"),
         idat(0, "l0", 3, "L2: slot 0 = 3 survives a load (the same)"),
         E("npcFlags: 0.", "chat", after="lf", within=3, mn=1, quote="L3: Emi has no npc flags after a load with slot 0 = 3 (`gn:104-106`; `rows:182`, `:219`)"),
         E("therma=dead", "lua", any_=["therma=none"], after="lt", within=3, mn=1, quote="L4: Thermaplugg stays dead (base instance corpse save)"),
         F("therma=alive", "lua", after="lt", within=3, quote="L4: and he is not alive after the load")]
    reads = Step("Reads", "after the load: slots 0 and 1 are 3, Emi has no npc flags, Thermaplugg is dead (L1-L4; the door is read as a note, L6)", a, c)

    ctl = Step("The load (control)", "the map One entered after the wait is a new one, built from the save (the Rabbit marker is gone); "
                                     "otherwise Instance.UnloadDelay is too long on this world and the card cannot judge", [
        mark("sc"), say(".gm on"), w(1), say(ENTRANCE, "FALLBACK: back to the marker's spot"), w(6), lua(MARKER_LUA), w(1)], [
        state(E("gn-reload: inside", "lua", after="re01", within=300, mn=1,
                quote="One is back inside the bound instance after the walk into the entrance (or its marked GM port); "
                      "otherwise nothing after the load was read and the card cannot judge")),
        state(E("marker=none", "lua", after="sc", within=10, mn=1,
                quote="the Rabbit is gone: the map One entered is a new one, built from the save. Still there: the map did not "
                      "unload in the %d s outside, Instance.UnloadDelay too long on this world (the card needs <= %d ms); the card "
                      "cannot judge" % (RELOAD_WAIT, RELOAD_UNLOAD_DELAY_MS)))], control=True)
    return finish(setup, [done] + cyc + [reads]) + [ctl]


add("gn-reload", "_dungeon", "Gnomeregan: the state after a load, the slots, Emi's flags and Thermaplugg (EM26, TP18, TP20, L1-L4, X1, X2)", reload_card(), 240, "reload",
    header=[RELOAD_CONF, "Runs on i2 and i3 only (Instance.UnloadDelay 20000). One load: slot 0 is written 3 (FALLBACK) and Thermaplugg dies to a GM "
                         "hit (slot 1 = 3), then One walks out through 322, waits, and walks in through 324 (X1, X2). After the load slots 0 and 1 "
                         "read 3, Emi has no npc flags, Thermaplugg is dead. The Final Chamber door is read as a note (L6, module defect 13). The world "
                         "proof is taken at Emi and at Thermaplugg (EM26, TP20)."],
    timeout=600)


# ================================================================ the "any" bosses (base rows only: the same list on every world)
def any_boss(cid, group, title, nm, entry, guid, windows, hold, est, header, first=(), checks_first=(), pre=(), mid_after=()):
    """The window of every clause counts from the boss's first attack start on One. `first`: reads in the Setup before its tidy (the
    tidy's `.gm off` pulls the boss, and the Fight's `.gm on` hop makes him evade, which takes his auras); `checks_first` read them."""
    att = LINE_ATT % entry
    setup = gn_setup(".go creature %d" % guid, "into the instance at %s's spawn" % nm, nm, entry, keep=nm, ticks=10, pre=pre, mid=first,
                     text="a new Gnomeregan instance at %s; what stands within 28 yd of him dies to GM hits (the tidy's `.gm off` pulls him; the "
                          "Fight's `.gm on` hop makes him evade home, then a fresh pull, r51)" % nm)
    a = fight_actions(guid, nm, entry, hold, "a") + list(mid_after) + kill(nm, entry, "d", dmg_for(entry)) + [w(1)]
    c = list(checks_first) + [premise_att(entry, nm, "a")] + windows(att)
    add(cid, group, title, finish(setup, [Step("Fight", "pull %s and hold the fight in melee; the lines are read, then the kill" % nm, a, c)]),
        est, "any", header=header, timeout=300)


def TA(att, spell, entry, p0, span, quote, **kw):
    return TS(att, spell, entry, p0, span, quote, since="a", **kw)


def fallout_windows(att):
    return [TA(att, 21687, 7079, 4, 6, "VF1: Toxic Volley 21687 at 5-8 s (base list 70790)"),
            TA(att, 21687, 7079, 15, 9, "VF1: and again at 16-22 s, every 11-14 s (base list 70790)")]


any_boss("gn-fallout", "Viscous-Fallout", "Gnomeregan: Viscous Fallout, Toxic Volley (VF1)", "Viscous Fallout", 7079, 30137, fallout_windows, 24, 60,
         ["Base rows on every world. Viscous Fallout walks a path (VF2 is not carded); the Setup lands at his spawn and the pick is by name. The windows "
          "count from his first attack start; the second volley has its own window because a cast writes two lines (start and result)."])


def electro_windows(att):
    return [E("Electric justice!", "chat", after="a", within=4, mn=1, quote="EL1: the aggro yell \"Electric justice!\" (broadcast 6177; base 623501)"),
            TA(att, 11082, 6235, 0, 4, "EL2: Megavolt 11082 at once (0-30 yd; base 623502)"),
            TA(att, 15605, 6235, 14, 13, "EL3: 15605 at 15-26 s (base list 62350)"),
            TA(att, 11085, 6235, 16, 18, "EL3: 11085 at 17-33 s (base list 62350)")]


any_boss("gn-electrocutioner", "Electrocutioner", "Gnomeregan: Electrocutioner 6000, the yell, Megavolt and his list (EL1-EL3)", "Electrocutioner 6000", 6235, 30133,
         electro_windows, 34, 70,
         ["Base rows on every world. The yell is read in the chat log from the pull's mark; the spell windows count from his first attack start."])


def pummel_windows(att):
    return [TA(att, 10887, 6229, 8, 10, "CP1: Crowd Pummel 10887 on a unit in its radius at 9-17 s (base list 62290)"),
            TA(att, 5568, 6229, 8, 15, "CP2: Trample 5568 at 9-22 s (base list 62290)"),
            TA(att, 8374, 6229, 10, 5, "CP3: Arcing Smash 8374 on the victim at 11-13 s (base list 62290)")]


any_boss("gn-pummeler", "Crowd-Pummeler", "Gnomeregan: Crowd Pummeler 9-60, Crowd Pummel, Trample and Arcing Smash (CP1-CP3)", "Crowd Pummeler 9-60", 6229, 30121,
         pummel_windows, 23, 60,
         ["Base rows on every world. One is in melee from the pull (Crowd Pummel waits for an enemy in its radius); the windows count from his first attack start."])


# --- the Ambassador (DA1-DA3): the pool 9001 gives him 30 % of the time, the Dark Iron Agent otherwise
def ambassador_windows(att):
    return [TA(att, 10870, 6228, 0, 4, "DA2: Summon Burning Servant 10870 at the pull (base 622801)"),
            T(att, "seen 7738 ", 0, 8, "DA2: and the Burning Servant 7738 comes into view (spell 10870's summon)", since="a"),
            TA(att, 184, 6228, 0, 3, "DA3: Fire Shield 184 on himself at 1 s (base list 62280)"),
            TA(att, 9053, 6228, 0, 4, "DA3: Fireball 9053 at 1-2 s (base list 62280)"),
            T(att, "start 9053 by 6228", 0, 9, "DA3: and a second cast: two cast starts by a+9 (9053 has a 3 s cast, castingTimeIndex 14; the list repeats "
              "every 2 s; base list 62280)", since="a", mn=2)]


amb_pre = [lua("ClearTarget() TargetByName('Dark Iron Ambassador', true) return 'asked'", "a GM pick by name: is he the pool's spawn"), w(1),
           lua("if UnitName('target') == 'Dark Iron Ambassador' then return 'amb=here' end ClearTarget() SendChatMessage('.npc summon 6228', 'SAY') "
               "return 'amb=summoned'",
               "FALLBACK, setup: the pool 9001 gave the Dark Iron Agent (70 %, DA4); the Ambassador is summoned by a GM command so that his spells can be read"),
           w(4)]
amb_first = aura_info(AMBASSADOR, "da")
amb_da1 = [E("id: 12544 eff: 0 type: ", "chat", after="da", within=3, mn=1,
             quote="DA1: Frost Armor 12544 from his spawn, read as `.list auras` before the pull (base 622802; the spawn event)")]
any_boss("gn-ambassador", "Rares", "Gnomeregan: the Dark Iron Ambassador, Frost Armor, the Servant, Fire Shield and Fireball (DA1-DA3)", AMBASSADOR, 6228, 590004,
         ambassador_windows, 9, 70,
         ["Base rows on every world. He is the rare of pool 9001 (30 %; the Dark Iron Agent 70 %): if the Agent stands there, the Ambassador is "
          "summoned by a GM command (FALLBACK, DA4 is a chance and is not carded). DA1 is a `.list auras` read in the Setup before its tidy (the evade after a pull takes his auras, r51). The Burning Servant "
          "is entry 7738 (spell 10870). The second Fireball is read on the cast-start line (`start 9053 by 6228`, two by a+9): a cast writes a start "
          "and a result line, and 9053's 3 s cast puts the first cast's result into a window from a+4."],
         first=amb_first, checks_first=amb_da1, pre=amb_pre, mid_after=kill_around(AMBASSADOR, 8, why="FALLBACK: the Burning Servant dies to GM hits; the Ambassador stays"))


# ================================================================ gn-alert-system (MA1-MA3)
def alert_card():
    setup = gn_setup(".go creature id 7849", "to the first spawn of the Mobile Alert System", "Mobile Alert System", 7849, keep="Mobile Alert System",
                     ticks=10, text="a new Gnomeregan instance at a Mobile Alert System; what stands within 28 yd of it dies to GM hits")
    a = [pick_alive("Mobile Alert System"), w(0.5), mark("a"),
         say(GM_HIT % 1, "FALLBACK: the pull is a GM hit (the alert has 83 hp and flees in 7 s; One does not swing at it)"),
         w(5.5), mark("a6", "the Sentries' and the flee's windows start here (a+5.5), not at a hand offset from `a`"),
         pick_alive("Mechanized Sentry", every=1, mx=6), FACE, w(5)] + kill_around("-", 8, why="FALLBACK: the sentries and the alert die to GM hits")
    c = [E("Intruder alert", "chat", after="a", within=4, mn=1, quote="MA1: the alarm yell \"Warning! Warning! Intruder alert! Intruder alert!\" (broadcast 4142; base 784901-784903)"),
         E("1543 by 7849", after="a", within=9, mn=1, quote="MA1: Flare 1543 at 4.8 s, with the third yell (base 784904, combat timer 4800)"),
         E("seen 6233 ", after="a6", within=7.5, mn=2, quote="MA2: at 6.8 s two Mechanized Sentries 6233 (base 784905); window 0-7.5 s: 0.5 s tolerance past the 7 s edge (Q16 L3)"),
         E("attempts to run away in fear", "chat", after="a6", within=5, mn=1,
           quote="MA3: at 7 s it flees: \"... attempts to run away in fear!\" (base 784906, script command 47; `Creature::DoFlee`, broadcast 1150)")]
    return finish(setup, [Step("Alarm", "a GM hit pulls the Mobile Alert System: the yell, Flare, two Sentries at 6.8 s, the flee at 7 s", a, c)])


add("gn-alert-system", "_dungeon", "Gnomeregan: the Mobile Alert System, the alarm, two Sentries and the flee (MA1-MA3)", alert_card(), 60, "any",
    header=["Base rows on every world. The alert has 83 hp: One does not swing, a GM hit pulls it. It may show no attack start, so the windows count from "
            "the pull's mark `a` (one second of slack) and from the mark `a6` (a+5.5). Which of the three spawns has no pack around it is not read; the Setup takes the first and "
            "sweeps."],
    timeout=300)


# ================================================================ gn-backup-system (BS1-BS3), mod-miscellaneous
LUA_BS = ("function trtbs(tag) for i = 1, GetNumQuestLogEntries() do local ti, l, tg, h, c, done = GetQuestLogTitle(i) "
          "if ti == 'Backup System Activation' then SelectQuestLogEntry(i) local d1 = GetQuestLogLeaderBoard(1) local d2 = GetQuestLogLeaderBoard(2) "
          "local a, b = 0, 0 if d1 and string.find(d1, '1/1', 1, true) then a = 1 end if d2 and string.find(d2, '1/1', 1, true) then b = 1 end "
          "return tag .. ' obj1=' .. a .. ' obj2=' .. b .. ' done=' .. tostring(done) end end return tag .. ' qlog absent' end return 'helpers'")
VALVE, LEVER = 5015102, 5015104
# The valve's spot: its row's x, y with z on the floor + 0.25. The row's z -315.87 is 2.17 yd under the floor the valve
# stands in (-313.70), where the server finds no floor at all, so `.go object` to it leaves One under it.
VALVE_HOP = ".go xyz -820.96 365.187 -313.45 90"


def bs_menu(guid, mk, tag):
    return [mark(mk), click_obj(guid), until("return GossipFrame:IsVisible()", every=1, mx=6), w(1), lua(gossip_read(tag)), w(1)]


def backup_card():
    setup = gn_setup(VALVE_HOP, "to the Alpha Channel Valve (guid 5015102), its spot on the floor", None, None,
                     lua_src=LUA_BS, pre=lab_near(), keep="-", ticks=10,
                     text="a new Gnomeregan instance at the Alpha Channel Valve; what stands within 28 yd of it dies to GM hits")
    a = bs_menu(VALVE, "bs0", "bs0") + [mark("bf0"), lua("return 'bs0 frame=' .. (GossipFrame:IsVisible() and 1 or 0)"), w(1),
                                         lua("CloseGossip() return 'closed'"), w(2)]
    c = [E("bs0 options=0 ", "lua", after="bs0", within=15, mn=1,
           quote="BS3: without 40856 the valve offers no option (`random_scripts_3.cpp:6258-6262`)"),
         E("bs0 frame=0", "lua", after="bf0", within=3, mn=1,
           quote="BS3: and no gossip window opens at all: `GOHello` sends no menu without the quest and returns true (`random_scripts_3.cpp:6256-6266`)")]
    nq = Step("No quest", "without the quest 40856 the valve offers nothing (BS3)", a, c)
    a = gm_add(".quest add 40856", "Backup System Activation (40856) is incomplete: the valve offers its option only then") + \
        bs_menu(VALVE, "bs1", "bs1") + [FACE] + zoom_out() + [shot_off("valve"), mark("v1"), lua("SelectGossipOption(1) return 'picked'"), w(3),
                                                              lua("CloseGossip() return 'closed'"), w(1), lua("return trtbs('bs1')"), w(1)]
    c = [E("bs1 options=1 ", "lua", after="bs1", within=15, mn=1, quote="BS1: with 40856 taken the valve offers one option (`random_scripts_3.cpp:6256-6295`; menu 30113)"),
         E("bs1 obj1=1 obj2=0 ", "lua", after="v1", within=8, mn=1, quote="BS1: the option credits objective 1 (60042) and not the second"),
         EYES("valve", "BS1: the valve's gossip window with one option")]
    valve = Step("Valve", "with the quest taken the valve offers its option and credits the first objective (BS1)", a, c)
    a = gm_on() + [say(".go object %d" % LEVER, "FALLBACK, setup: to the Reserve Pump Lever (guid 5015104)"), w(8)] + player() + tidy("-", 8) + [w(1)] + \
        bs_menu(LEVER, "bs2", "bs2") + [FACE] + zoom_out() + [shot_off("lever"), mark("v2"), lua("SelectGossipOption(1) return 'picked'"), w(3),
                                                              lua("CloseGossip() return 'closed'"), w(1), lua("return trtbs('bs2')"), w(1)]
    c = [E("bs2 options=1 ", "lua", after="bs2", within=15, mn=1, quote="BS2: the lever offers one option (`random_scripts_3.cpp:6297-6335`; menu 30114)"),
         E("bs2 obj1=1 obj2=1 done=1", "lua", after="v2", within=8, mn=1, quote="BS2: the option credits objective 2 (60043): both are done and the quest is complete (it has only these two; 230, point 6)"),
         EYES("lever", "BS2: the lever's gossip window with one option")]
    lever = Step("Lever", "the lever offers its option and credits the second objective: the quest is complete (BS2)", a, c)
    return finish(setup, [nq, valve, lever])


add("gn-backup-system", "_events", "Gnomeregan: the Backup System, quest 40856, the valve and the lever (BS1-BS3)", backup_card(), 90, "any",
    header=["Base rows and mod-miscellaneous (loaded on both worlds: the same). The valve (guid 5015102) and the lever (5015104) are reached by "
            "`.go object` (FALLBACK). The quest has two objectives, 60042 and 60043; each object credits one."],
    timeout=300, setup={"quests_absent": [40856]})
CARDS[-1].module = "mod-miscellaneous"


# ================================================================ the 19 cards this one replaces, and main
RETIRED = [("Emi-Shortfuse", "b306e"), ("Emi-Shortfuse", "b306ec"), ("Emi-Shortfuse", "b306ef"), ("Emi-Shortfuse", "b306efc"),
           ("Kernobee", "b306k"), ("Kernobee", "b306kc"), ("Kernobee", "b306kf"), ("Kernobee", "b306kfc"), ("Kernobee", "b306kt"), ("Kernobee", "b306ktc"),
           ("Thermaplugg", "b306t"), ("Thermaplugg", "b306tc"), ("Thermaplugg", "b306te"), ("Thermaplugg", "b306tec"), ("Thermaplugg", "b306tp"),
           ("Thermaplugg", "b306tpc"), ("_dungeon", "ar07"), ("_events", "a13"), ("_events", "a13i3")]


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
        print("gn_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("gn_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
