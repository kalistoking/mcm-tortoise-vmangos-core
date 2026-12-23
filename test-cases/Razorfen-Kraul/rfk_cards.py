#!/usr/bin/env python3
"""Razorfen Kraul cards: the generator (the Deadmines pilot's way, test-cases/README.md).

    python -I rfk_cards.py            # writes every card folder + the MAP.tsv rows, idempotent
    python -I rfk_cards.py --check    # writes nothing, exits 1 if a file would change

Python stdlib only, self-contained. Edit this script, never a generated card.toml.

Spec: SHEET.md next to this file (the audit sheet; its row ids F1.., K1.., W1.., G1.., R1.., C1.., A1.., M1.., J1.., H1.., O1.., B1.., T1..
and D1.. are cited in the card text).

World convention (2026-11-01): ONE card per mechanic, run twice by the
lab, the same file: on a C++ world (mod-razorfen-kraul loaded; i1, i2) and on a rows world (the module not loaded, the as_rows
SQL applied; i3, w1). The world picks the mode; the card neither cleans nor switches it. What the as_rows state adds under a
loaded module is read in SHEET.md section 7 ("under the loaded module"). The C++ is the reference: both runs expect the C++
behaviour; a red rows run beside a green C++ run is a rows defect (the ROWS FIX lines, the D-list).

Every card is independent: no link to another card, its own SQL copies. A card plays like a player: the GM commands are setup and
reads only, each marked `# FALLBACK, setup`, and none goes past a shut door (the only door in the dungeon is Agathelos's ward).
"""
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Razorfen-Kraul"
GENERATED_BY = "core:test-cases/Razorfen-Kraul/rfk_cards.py"

CHECK_ONLY = "--check" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (FD2: the server's floor under the literal teleport points, test-cases/_common/floor.py)
FLOOR = FL.Floors(os.path.join(HERE, "rfk_floor.tsv"), "test-cases/Razorfen-Kraul/rfk_cards.py", check=CHECK_ONLY)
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




TRASH_CLEAR = {}  # card id -> why it clears its spot (filled where a card kills the pack at its spot)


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
    L.append("# GENERATED by test-cases/Razorfen-Kraul/rfk_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Razorfen-Kraul/SHEET.md (rows of section 1 are cited in the quotes).")
    world = {"both": "ONE CARD, RUN TWICE: on a C++ world (mod-razorfen-kraul loaded; i1, i2) and on a rows world "
                     "(the module not loaded, the as_rows SQL applied; w1, also i3). The world picks the mode and names it. "
                     "The Windows share: the rows run plays on w1, the C++ runs on i1/i2.",
             "any": "Either world: the same rows run on both (no C++ script is bound to this creature), the card reads no state the module changes. "
                    "The Windows share: the rows run plays on w1, the C++ runs on i1/i2."
             }[c.world]
    for ln in wrap_comment("# ", world):
        L.append(ln)
    L.append("# The C++ is the reference. Both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (SHEET.md, D-list).")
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
    L.append('family = "rfk"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["razorfen-kraul"]')
    L.append("duration = %s" % jstr(c.duration or duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append("dungeon = %s" % jstr("Razorfen Kraul"))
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
    needs = {"map": 47, "instanced": True}
    if any(cv.startswith("modules/") for cv in c.covers):
        needs["module"] = "mod-razorfen-kraul"
    needs.update({"exclusive_world": False, "knobs": [], "reload": False, "needs_two_bot": False})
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


# A spell for `.damage`'s spell form: Smite (Rank 1), holy. A GM hit in that form opens no swing of One's: the plain
# `.damage N` is a DIRECT_DAMAGE melee hit, and the core's DealDamage gives a player with no victim `Attack(target, true)`
# (Unit.cpp:916-923); the spell form goes SpellNonMeleeDamageLog -> `Attack(target, false)` (the Deadmines cards' lesson,
# dm-sneed w1-20261101-085703: a swing opened by the pull was refused for facing and range on a later walk).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL


def pull(name, entry, mk="p0", wait=8, since=None):
    """`since`: a mark before the pull from which the attack start is looked for -- a boss One lands on takes One at
    `.gm off`, before any pull. The pull is GM_HIT, a spell hit: One does not swing unless a card holds melee."""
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
    return [mark(mk_before), until(cond, every=2, mx=40, mk=mk_reached, sayc=".damage %d" % dmg)]


def pick_alive(name, every=1, mx=8):
    """Select a living unit of that name as a player (GM off): a corpse of the same name is passed over."""
    n = esc(name)
    return until("TargetByName('%s', true) if UnitIsDead('target') then return false end return UnitName('target') == '%s'" % (n, n),
                 every=every, mx=mx)


def gm_pick(name):
    return lua("ClearTarget() TargetByName('%s', true) return 'target='..tostring(UnitName('target'))" % esc(name),
               "a GM pick, used by dot-commands only")


def go_guid(entry, low):
    """The wire's guid of a gameobject: 0xF110 << 48 | entry << 24 | database guid (lower-case hex, as the wire prints it)."""
    return "0x%x" % ((0xF110 << 48) | (entry << 24) | low)


G_WARD = go_guid(21099, 35698)  # Agathelos's ward (the only door of the dungeon)
OUTSIDE = FLOOR.go(1, -4708, -3727, 54, "OUTSIDE")  # outside Razorfen Kraul (a35's point on map 1, z 54 was 0.61 yd under the floor 54.61, FD2): leaves the instance
DEFENDER = (87359, 4442, "Razorfen Defender")  # a lone Defender at 2036.8 1475.8 67.6 (the nearest 4442 are 23 and 24 yd away)
DEF_NEIGHBOURS = (87294, 87351)  # the two Defenders 23-24 yd from 87359: GM kills in the setup, so one unit is counted
KEEPER = "Death's Head Ward Keeper"
LINE_ATT = "attack start by %d on player"

# ---------------------------------------------------------------- the player's quest helpers (Lua), from the old a42c
QUEST_LUA = (
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtturn() if QuestFrameRewardPanel:IsVisible() then if GetNumQuestChoices() > 0 then GetQuestReward(1) else GetQuestReward() end return 'rewarded' end "
    "if QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'complete' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
    "function trtq() for i = 1, GetNumQuestLogEntries() do local t, l, tag, h, c, done = GetQuestLogTitle(i) "
    "if t == 'Willix the Importer' then return 'qlog done=' .. tostring(done) end end return 'qlog absent' end "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_WHISPER' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end) end trtLog = '' return 'watch' end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtfollow(line, hop) if line and trtheard(line) then return true end "
    "if UnitName('target') ~= 'Willix the Importer' then ClearTarget() TargetByName('Willix the Importer', true) return false end "
    "if not CheckInteractDistance('target', 4) then SendChatMessage(hop, 'SAY') return false end FollowUnit('target') return false end "
    "return 'helpers'")

# the combat log of a boar fighting Willix, either side (ar13)
BOAR_FIGHT = ["Raging Agam'ar crits Willix the Importer", "Raging Agam'ar misses Willix the Importer",
              "Raging Agam'ar attacks. Willix the Importer", "Willix the Importer hits Raging Agam'ar",
              "Willix the Importer misses Raging Agam'ar"]

# the sweep of Willix's path (the old a42c): [x, y, z], each spot gets two `.aoedamage 50000 50` with One god and GM off
SWEEP = [(2194.38, 1791.65, 66.48), (2163.27, 1851.67, 57.73), (2096.18, 1789.03, 52.13), (2037.83, 1748.62, 61.27),
         (2067.66, 1701.84, 58.77), (2106.44, 1720.98, 55.41), (2163.49, 1706.33, 55.42), (2118.31, 1671.54, 60.21),
         (2062.82, 1633.31, 65.35), (2063.67, 1577.22, 66.89), (2045.22, 1543.4, 77.65), (2021.34, 1538.67, 81.8),
         (2006.54, 1562.72, 82.11), (1998.96, 1596.87, 81.22), (1967.22, 1600.18, 81.62), (1948.35, 1571.35, 81.96)]


def stick(item, tag):
    return ("for b=0,4 do for s=1,GetContainerNumSlots(b) do local l=GetContainerItemLink(b,s) if l and string.find(l,'item:%d:') "
            "then UseContainerItem(b,s) return '%s=used' end end end return '%s=no item'" % (item, tag, tag))


# ---------------------------------------------------------------- the world: it picks the mode, the card only reads it
AI_DEF = {"both": [("A", "RazorfenDefenderAI", ["CreatureEventAI"],
                    "the Defender runs the module's class (a C++ world) or EventAI (a rows world): the line names the mode this run played")]}
AI_WILLIX = {"both": [("A", "npc_willix_the_importerAI", ["CreatureEventAI"],
                       "Willix runs the module's escort class (a C++ world) or EventAI (a rows world): the line names the mode this run played")]}


def ai_any(expect, name):
    kind = "E" if expect else "F"
    return {"any": [(kind, "CreatureEventAI",
                     "%s runs on EventAI (the same rows on both worlds)" % name if expect else
                     "%s has no EventAI script (ai_name empty)" % name)]}


def setup_step(world, hop, ai, kind=None, more_acts=(), more_checks=(), text=None, land=(), seen_within=20):
    """Setup, a control step: out of the instance, unbound, a new instance by the `.go creature` of the hop, then the world read
    (`.npc aiinfo` at the hop's unit proves which world this is), then `more_acts`.  hop: (guid, entry, name, why).
    `land`: actions right after the hop, before the pick (a pooled unit made sure of, Halmgar)."""
    guid, entry, name, why = hop
    acts = [mark("s0"),
            say(".gm on"), w(1),
            say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    acts += [say(OUTSIDE, "FALLBACK, setup: out of the instance"), w(6),
             until("return not IsInInstance()", every=1, mx=30, mk="out"),
             say(".instance unbind 47", "from outside: the next entry is a new instance"),
             wait_for("chat", "instances unbound: ", 10),
             mark("in"),
             say(".go creature %d" % guid, "FALLBACK, setup: %s" % why), w(8)] + list(land) + [
             gm_pick(name), w(1),
             mark("ai", "the `lab` precondition's window: Razorfen Kraul has no knob boss, no lab line may come"),
             say(".npc aiinfo"), w(2), shot("aiinfo"), clear_target()]
    checks = [E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
                quote="the unbind answered from outside the instance: the entry is a new instance; otherwise the card cannot judge"),
              E("seen %d hp" % entry, after="in", within=seen_within, mn=1, premise=True,
                quote="a new instance: the wire's first look at %s at the entry; otherwise cannot judge" % name),
              E("AIName:", "chat", after="ai", within=3, mn=1, premise=True,
                quote=".npc aiinfo answered for %s; otherwise the world cannot be judged" % name)]
    for (k, txt, k2, why2) in [(x[0], x[1], x[2], x[3]) if len(x) == 4 else (x[0], x[1], None, x[2]) for x in ai[world]]:
        if k == "A":
            checks.append(E(txt, "chat", after="ai", within=3, mn=1, any_=k2, premise=True, quote="%s; neither, and the world cannot be judged" % why2))
        elif k == "E":
            checks.append(E(txt, "chat", after="ai", within=3, mn=1, premise=True, quote="%s; otherwise cannot judge" % why2))
        else:
            checks.append(F(txt, "chat", after="ai", within=3, premise=True, quote="%s; otherwise cannot judge" % why2))
    acts += list(more_acts)
    checks += list(more_checks)
    t = text or ("a new Razorfen Kraul instance at %s; .npc aiinfo proves which world this is" % name)
    return Step("Setup", t, acts, checks, control=True)


def finish(world, setup, steps):
    """Setup step first; every later step starts with a mark; the world-wide console clauses per step."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks)
        st.checks.append(FERR(mk))
        out.append(st)
    return out


# ---------------------------------------------------------------- the card table
CARDS = []

def one_card(base, group, title, make_steps, est, covers, rows_gap=None, header=None, trash=None):
    """ONE card `base` for both modes: the lab runs it on a C++ world and on a rows world, same file.
    make_steps("both") -> the full step list (the Setup step included). No clean SQL, no reload, no [env] d6 pin."""
    c = Card(base, group, "%s [C++ and rows, one card]" % title, make_steps("both"), est, covers, "both",
             rows_gap=rows_gap or [], header=header, preconditions={"lab": False})
    if trash:
        TRASH_CLEAR[base] = trash
    CARDS.append(c)


def single(cid, group, title, hop, ai, steps, est, covers, more_acts=(), more_checks=(), header=None, text=None, trash=None,
           land=(), seen_within=20):
    """One card, the same rows on both worlds (no C++ script on this creature)."""
    out = [setup_step("any", hop, ai, None, more_acts, more_checks, text, land, seen_within)]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk), say(".gm off"), w(1), say(".gm visible on"), w(1)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    CARDS.append(Card(cid, group, title, out, est, covers, "any", header=header, preconditions={"lab": False}))
    if trash:
        TRASH_CLEAR[cid] = trash


COV_DEF = ["modules/mod-razorfen-kraul/src/razorfen_kraul.cpp", "sql/d6/razorfen_kraul_as_rows.sql",
           "sql:world.creature_ai_events:444201-444206"]
COV_WARD = ["modules/mod-razorfen-kraul/src/instance_razorfen_kraul.cpp", "sql/d6/razorfen_kraul_as_rows.sql",
            "sql:world.creature_ai_scripts:462501", "sql:world.gameobject_spawn_state:35698"]
COV_Q = ["modules/mod-razorfen-kraul/src/razorfen_kraul_quests.cpp", "sql/d6/razorfen_kraul_quests_as_rows.sql",
         "sql:world.creature_ai_events:450801-450809", "sql:world.creature_ai_events:478101-478104"]
COV_RFK = ["sql:world.creature_ai_events:4420xx-4424xx", "sql:world.creature_spells:44200-61680"]


# ================================================================ 1. Razorfen Defender (F1-F9)
def defender_steps(world):
    ATT = LINE_ATT % 4442
    nb = []
    for g in DEF_NEIGHBOURS:
        nb += [say(".go creature %d" % g, "FALLBACK, setup: a Defender beside the lone one; a GM hit kills it, so one unit's timers are read"),
               w(5), gm_pick("Razorfen Defender"), w(1), say(".damage 50000"), w(2)]
    more = [mark("nb")] + nb + [say(".go creature %d" % DEFENDER[0], "FALLBACK, setup: back at the lone Defender"), w(6),
                                gm_pick("Razorfen Defender"), w(1)]
    mchk = [E("hp- 4442 0/", after="nb", within=40, mn=2, premise=True,
              quote="the two Defenders beside the lone one are dead (a GM hit each); otherwise the counts per unit cannot be read")]
    setup = setup_step(world, DEFENDER + ("into Razorfen Kraul at the lone Defender 87359",), AI_DEF, "def", more, mchk,
                       "a new instance at the lone Defender; the two Defenders 23 yd away die to GM hits; .npc aiinfo proves which world this is")
    st1 = Step("Stance", "the Defender stands in Defensive Stance before any fight (F1), read off his buff row",
               [mark("st"),
                say(".list auras", "FALLBACK, a GM read: his auras as the server holds them (the client's UnitBuff on an NPC "
                                   "returned none in round 1, while the wire showed aura+ 4442 7164)"),
                w(2), shot("stance")],
               [E("id: 7164 eff: 0 type: ", "chat", after="st", within=3, mn=1,
                  quote="F1: the Defender has Defensive Stance (7164) at spawn: `.list auras` on him names 7164"),
                EYES("stance", "F1: the Defender at rest, in his stance")])
    # GM off before the pull: the setup and the stance read run with GM on, and a creature does not attack a GM (the
    # first build of this card fought with GM on). One lands on the Defender, so `.gm off` is the pull; One does not swing
    # (GM_HIT), the Defender's timers alone are read.
    a = [say(".gm off"), w(1), say(".gm visible on"), w(1)]
    a += pull("Razorfen Defender", 4442, "p0", since="s2") + [w(18), shot("fight"), w(1)]
    a += kill("Razorfen Defender", 4442, "kl")
    chk = [
        E(ATT, after="s2", within=8, mn=1, premise=True, quote="the Defender fights One (the pull)"),
        E("spell 3248 by 4442", after="s2", anchor=ATT, within=2.5, mn=1,
          quote="F4: Improved Blocking first, 1.0 s into the fight (self, every unit's first 1000 ms)"),
        F("spell 3248 by 4442", after="s2", anchor=ATT, within=0.5,
          quote="F4: not before the 1.0 s of the timer"),
        E("spell 3248 by 4442", after="s2", anchor=ATT, within=12, mn=2,
          quote="F5: the second Improved Blocking 6-9 s after the first (a lone unit)"),
        E("spell 11972 by 4442", after="s2", anchor=ATT, within=9, mn=1,
          quote="F6: Shield Bash first at 6.6 s (on the 500 ms ticks of the rows: inside 9 s)"),
        F("spell 11972 by 4442", after="s2", anchor=ATT, within=6,
          quote="F6: no Shield Bash before 6.6 s (the unmigrated rows had 12-17 s at 0-5 yd)"),
        E("spell 11972 by 4442", after="s2", anchor=ATT, within=17, mn=2,
          quote="F7: the second Shield Bash 8.1 s after the first (14.7 s into the fight)"),
        EYES("fight", "F6: the Defender and One in the fight"),
        E("hp- 4442 0/", after="kl", within=10, mn=1, quote="the Defender dies to the GM hit"),
    ]
    st2 = Step("Fight", "GM off and the pull of the lone Defender: Improved Blocking at 1 s and again, Shield Bash at 6.6 s and 8.1 s later; then the kill", a, chk)
    return finish(world, setup, [st1, st2])


one_card("rfk-defender", "_trash", "Razorfen Kraul: the Razorfen Defender, stance, Improved Blocking and Shield Bash (F1-F7)",
     defender_steps, 100, COV_DEF,
     header=["F2 (the stance back after an evade), F3 (SetInCombatWithZone) and F8 (the cast flag: interrupt-previous in the C++, triggered in the rows) "
             "are not read: SHEET.md classes them U."],
     trash="the two Defenders 23-24 yd from the lone one die to GM hits in the setup, so the spell counts of the entry are one unit's")


# ================================================================ 2. Agathelos's ward (K1-K6)
# Where One stands to see the ward: east of it on the keepers' side, two points of a walk so that One ends facing west to the
# ward (2060.4 2015.7; keepers 87481 at 2069.2 2015.3 and 87482 at 2063.8 2008.8). The GM hit's face turned One to the keeper,
# so the view is walked back after each kill (the Deadmines lesson, w1-20261101-091424).
WARD_VIEW = ((2076.0, 2016.0), (2074.0, 2015.9))
# 2.5 yd short of the second keeper (2063.8 2008.8) on the line from the ward view's last point: One ends facing him, in melee reach.
KEEPER2_REACH = (2065.9, 2010.2)


def ward_view():
    far, near = WARD_VIEW
    return [A({"watch": False}, "the camera stays behind One, turned to the ward by the walk"),
            A({"walk_to": list(far)}, "back from the body"), A({"walk_to": list(near)}, "the last yards toward the ward: One faces it"),
            w(0.5)]


def ward_steps(world):
    more = [mark("wd"), say(".go creature 87481", "FALLBACK, setup: the Ward Keepers' room, the ward in sight"), w(8),
            clear_target(), shot("keepers")]
    mchk = [E("go+ 21099 state 1 at 2060.4 2015.7 [%s]" % G_WARD, after="wd", within=20, mn=1, premise=True,
              quote="a new instance: the ward is shut (state 1) when the instance loads; otherwise cannot judge"),
            E("seen 4625 hp", after="wd", within=20, mn=1, premise=True, quote="the Ward Keepers stand there; otherwise cannot judge"),
            E("seen 4422 hp", after="wd", within=20, mn=1, premise=True,
              quote="Agathelos (76 yd behind the ward) is in the wire's sight: his run can be read; otherwise cannot judge")]
    setup = setup_step(world, DEFENDER + ("into Razorfen Kraul at a Defender: the AI class read of the world",), AI_DEF, "def",
                       more, mchk, "a new instance; .npc aiinfo at a Defender proves the world; then One at the Ward Keepers, the ward shut")
    s1 = Step("One keeper", "the first Ward Keeper dies: the ward stays shut and Agathelos stands (K1)",
              [say(".gm off"), w(1), say(".gm visible on"), w(1),
               A({"click": 87481}, "the player clicks the first Ward Keeper (by its spawn: the nearest one to One here)"), w(0.5), mark("k1"),
               say(".damage 50000", "FALLBACK: the killing blow is a GM hit"),
               wait_for("wire", "hp- 4625 0/", 10, after="k1")] + ward_view() + [w(6), shot_off("one-dead")],
              [E("hp- 4625 0/", after="k1", within=10, mn=1, premise=True, quote="the first keeper is dead"),
               F("go~ 21099", after="k1", within=8, quote="K1: one keeper dead, the ward stays shut (the C++ counts one of two, the rows condition 47001 is not true yet)"),
               F("move 4422", after="k1", within=8, quote="K1: Agathelos does not move with one keeper dead"),
               EYES("one-dead", "K1: the ward still shut after the first keeper")])
    s2 = Step("Both keepers", "the second Ward Keeper dies: the ward opens (state 1 -> 0) and Agathelos runs off along his path (K2, K3)",
              [A({"walk_to": list(KEEPER2_REACH)}, "the player walks to the second Ward Keeper: from the ward view he stands 12 yd "
                                                   "off, out of melee reach (round 2: swing refused: range)"), w(0.5),
               A({"click": 87482}, "the player clicks the second Ward Keeper by its spawn: a pick by name took the first one's "
                                    "corpse 5 yd off (round 1)"), w(0.5),
               mark("k2"), say(".damage 50000", "FALLBACK: the killing blow is a GM hit"),
               wait_for("wire", "hp- 4625 0/", 10, after="k2")] + ward_view() + [
               wait_for("wire", "go~ 21099 state 1 -> 0 [%s]" % G_WARD, 8, after="k2"), w(4), shot_off("ward-open"),
               w(2, "the view stays on the open ward")],
              [E("hp- 4625 0/", after="k2", within=10, mn=1, premise=True, quote="the second keeper is dead"),
               E("go~ 21099 state 1 -> 0 [%s]" % G_WARD, after="k2", within=8, mn=1,
                 quote="K2: the second death opens Agathelos's ward (C++ SetData(TYPE_AGATHELOS) -> DoUseDoorOrButton; rows: script 462501 step 2 with condition 47001)"),
               E("move 4422 run to", after="k2", within=14, mn=1,
                 quote="K3: Agathelos runs off along his waypoints once the ward is open (C++ SetWalk(false) + MoveWaypoint; rows: SET_RUN + movement type 2)"),
               F("move 4422 walk to", after="k2", within=14, quote="K3: he runs, he does not walk"),
               EYES("ward-open", "K2: the ward open, the keepers dead")])
    return finish(world, setup, [s1, s2])


one_card("rfk-ward", "_events", "Razorfen Kraul: Agathelos's ward opens with the second Ward Keeper (K1-K3)",
     ward_steps, 110, COV_WARD,
     header=["K4 (the ward open again after a re-entry: the saved DONE), K5 (the C++ counts the keepers created, the rows a fixed 2) and "
             "K6 (the DB death rule 462501 -> SET_INSTANCE_DATA, the same rows on both worlds) are not read: SHEET.md classes them U."])


# ================================================================ 3. Willix the Importer (W1-W11)
def willix_setup(world):
    more = [say(".gm off"), w(1), say(".god on"), w(1)]
    for (x, y, z) in SWEEP:
        more += [say(".go xyz %s %s %s 47" % (x, y, z), "FALLBACK, setup: the sweep of the path, a GM hop and `.aoedamage` (GM off, god on)"
                     if (x, y, z) == SWEEP[0] else None),
                 w(2), say(".aoedamage 50000 50"), w(2), say(".aoedamage 50000 50"), w(1)]
    more += [say(".go creature 87445", "FALLBACK, setup: back at Willix"), w(3),
             say(".combatstop One", "FALLBACK, setup: what the sweep pulled and did not kill drops One (CombatStop + the threat "
                                    "references deleted, they go home): round 2 w1-20261101-130353 had a Bramblehide pack, Quilguard "
                                    "Champions and a Defender on him from the far spots, combat=1 after 60 s"), w(2),
             until("return not UnitAffectingCombat('player')", every=3, mx=20, mk="oc",
                   sayc=".aoedamage 50000 50"),
             lua("return 'combat='..tostring(UnitAffectingCombat('player'))"), w(1),
             say(".gm visible on"), w(2),
             lua(QUEST_LUA, "the player's helpers: accept, turn in, follow, hear"), w(1),
             lua("return trtwatch()"), w(1)]
    mchk = [E("combat=nil", "lua", after="oc", within=60, mn=1, premise=True,
              quote="the path is swept and One is out of combat: nothing the sweep pulled follows him to Willix (an assisting Willix died to it, a42c); otherwise cannot judge")]
    return setup_step(world, (87445, 4508, "Willix the Importer", "into Razorfen Kraul at Willix; the walk through the warren is not what is tested"),
                      AI_WILLIX, "quest", more, mchk,
                      "a new instance at Willix; .npc aiinfo proves the world; the GM sweeps the path and One is out of combat")


def willix_steps(world):
    sel = lambda: lua("ClearTarget() TargetByName('Willix the Importer', true) return 'sel '..tostring(UnitName('target'))")
    s1 = Step("Accept", "One takes Willix the Importer from Willix by click: he says the ready line, goes to faction 113 and loses his quest flag (W1)",
              [sel(), w(1), mark("f0"), say(".npc info"), w(2), mark("a1"), A({"click": 87445}, "the player clicks Willix"), w(1),
               until("return trtaccept() == 'accepted'", every=2, mx=10, mk="acc"), w(2),
               sel(), w(1), mark("f1"), say(".npc info"), w(2), mark("qa"), lua("return trtq()"), w(1),
               A({"face": "target"}), shot("accepted"), w(1)],
              [E("npcFlags: 3.", "chat", after="f0", within=3, mn=1, premise=True, quote="before the accept Willix is gossip + questgiver (npcFlags 3)"),
               E("Finally getting out of here", "chat", after="a1", within=30, mn=1, quote="W1: after the accept he says 'Woo hoo! Finally getting out of here...'"),
               E("Faction Template: 113.", "chat", after="f1", within=3, mn=1, quote="W1: during the escort he is faction 113 (neutral, passive)"),
               E("npcFlags: 0.", "chat", after="f1", within=3, mn=1, quote="W1: during the escort he has no npc flags (0)"),
               E("qlog done=nil", "lua", after="qa", within=3, mn=1, quote="W1: the quest is in the log and not done")])
    follow = lambda line: until("return trtfollow('%s', '.go creature 87445')" % line, every=3, mx=100)
    s2 = Step("Lines 1-5", "One follows him: WP2 'Up there is where Charlga Razorflank resides', WP6 the tuber trench, WP9 'danger around every corner', "
                           "WP14 'foul animals' and two Raging Agam'ar at once, WP25 'twisted mess of a bramble' (W2-W6)",
              [sel(), w(1), mark("fl"), follow("Charlga Razorflank"), mark("w2"), lua("return 'w2 heard='..tostring(trtheard('Charlga Razorflank'))"), w(1),
               follow("blueleaf tuber in this trench"), mark("w6"), lua("return 'w6 heard='..tostring(trtheard('blueleaf tuber in this trench'))"), w(1),
               follow("danger around every corner"), mark("w9"), follow("foul animals live in this place"),
               mark("w14"), w(3), sel(), w(1), A({"face": "target"}), shot("boars"),
               w(10, "no GM pulse: the boars run about 56 yd from their spawn and fight him (ar13)"),
               sel(), w(1),
               until("return trtfollow('twisted mess of a bramble', '.go creature 87445')", sayc=".aoedamage 50000 35", every=3, mx=100),
               mark("w25"), lua("return 'w25 heard='..tostring(trtheard('twisted mess of a bramble'))"), w(1)],
              [E("Charlga Razorflank", "chat", after="fl", before="w2", mn=1, quote="W2: at WP2 he says 'Up there is where Charlga Razorflank resides...'"),
               E("w2 heard=true", "lua", after="w2", within=3, mn=1, quote="W2: the client heard it"),
               E("blueleaf tuber in this trench", "chat", after="w2", before="w6", mn=1, quote="W3: at WP6 'There's blueleaf tuber in this trench!...'"),
               E("w6 heard=true", "lua", after="w6", within=3, mn=1, quote="W3: the client heard it"),
               E("danger around every corner", "chat", after="w6", before="w9", mn=1, quote="W4: at WP9 'There could be danger around every corner here.'"),
               E("foul animals live in this place", "chat", after="w9", before="w14", mn=1, quote="W5: at WP14 'I don't see how these foul animals live in this place...'"),
               E("at 2151.4 1733.2", after="w9", before="w25", mn=1, mx=1,
                 quote="W5: at WP14 a Raging Agam'ar appears at (2151.4, 1733.2) (razorfen_kraul_quests.cpp:101-106; rows 450804 summons at the same spot)"),
               E("at 2144.5 1726.9", after="w9", before="w25", mn=1, mx=1, quote="W5: and the second at (2144.5, 1726.9)"),
               E("Raging Agam'ar hits Willix the Importer", "combat", any_=BOAR_FIGHT, after="w14", within=16, mn=1,
                 quote="W5: the boars fight Willix, not One (JustSummoned: AttackStart(Willix), :83-86)"),
               EYES("boars", "W5: the Raging Agam'ar run at Willix"),
               E("move 4508 walk to", after="fl", before="w9", mn=1, quote="W15: he walks the path (Start(false); rows: the template walk)"),
               F("move 4508 run to", after="fl", before="w9",
                 quote="W15: he does not run on the way to WP9 (the window ends before the first boars: his chase of them is a combat move, round 1)"),
               E("twisted mess of a bramble", "chat", after="w14", before="w25", mn=1, quote="W6: at WP25 'I think I see a way for us to get out of this big twisted mess of a bramble.'"),
               E("w25 heard=true", "lua", after="w25", within=3, mn=1, quote="W6: the client heard it")])
    s3 = Step("Lines 6-8", "he walks on: WP33 'Glad to be out of that wretched trench', WP44 'Finally! I'll be glad to get out of this place' and two more boars, "
                           "WP45 'I think I'll rest a moment and catch my breath' (W7-W9)",
              [sel(), w(1), mark("ch"), follow("wretched trench"), mark("w33"), lua("return 'w33 heard='..tostring(trtheard('wretched trench'))"), w(1),
               follow("glad to get out of this place"), mark("w44"), w(3), sel(), w(1),
               A({"face": "target"}), shot("boars2"), w(6, "no GM pulse: the boars spawn beside him and fight him"), sel(), w(1),
               until("return trtfollow('rest a moment and catch my breath', '.go creature 87445')", sayc=".aoedamage 50000 35", every=3, mx=100),
               mark("w45"), lua("return 'w45 heard='..tostring(trtheard('rest a moment and catch my breath'))"), w(1),
               sel(), w(1), A({"face": "target"}), shot("the_end"), w(1)],
              [E("wretched trench", "chat", after="ch", before="w33", mn=1, quote="W7: at WP33 'Glad to be out of that wretched trench...'"),
               E("w33 heard=true", "lua", after="w33", within=3, mn=1, quote="W7: the client heard it"),
               E("glad to get out of this place", "chat", after="w33", before="w44", mn=1, quote="W8: at WP44 'Finally! I'll be glad to get out of this place.'"),
               E("at 1956.4 1598.0", after="w33", before="w45", mn=1, mx=1,
                 quote="W8: at WP44 a Raging Agam'ar appears at (1956.4, 1598.0) (razorfen_kraul_quests.cpp:113-118; rows 450807)"),
               E("at 1959.0 1599.0", after="w33", before="w45", mn=1, mx=1, quote="W8: and the second at (1959.0, 1599.0)"),
               E("Raging Agam'ar hits Willix the Importer", "combat", any_=BOAR_FIGHT, after="w44", within=12, mn=1,
                 quote="W8: the boars fight Willix (AttackStart(Willix))"),
               EYES("boars2", "W8: the boars at the end of the path run at Willix"),
               E("rest a moment and catch my breath", "chat", after="w44", before="w45", mn=1, quote="W9: at WP45 'I think I'll rest a moment and catch my breath before heading back to Ratchet...'"),
               E("w45 heard=true", "lua", after="w45", within=3, mn=1, quote="W9: the client heard it")])
    s4 = Step("Credit and turn-in", "at the end the quest is done for One, Willix stands with the questgiver flag only (npcFlags 2) and stays at WP45 "
                                    "past its 30 s wait, One turns the quest in (W10, W11)",
              [mark("st"), sel(), w(1), mark("qc"), lua("return trtq()"), w(1), mark("f2"), say(".npc info"), w(2),
               w(30, "he stays: WP45's 30 s wait runs out with the escort paused for good"),
               mark("t1"), A({"click": 87445}, "the player clicks Willix"), w(1), until("return trtturn() == 'rewarded'", every=2, mx=10), w(2),
               mark("t2"), lua("return trtq()"), w(1), sel(), w(1), A({"face": "target"}), shot("turned_in"), w(1)],
              [E("qlog done=1", "lua", after="qc", within=3, mn=1, quote="W10: the quest is done at the end of the path (the group credit)"),
               E("npcFlags: 2.", "chat", after="f2", within=3, mn=1, quote="W10: at the end Willix has the questgiver flag only (npcFlags 2, as the C++ set it)"),
               F("move 4508", after="st", before="t1",
                 quote="W10: he stays at WP45 until One clicks him (the window ends at the click: a questgiver hello may turn him to One) (SetEscortPaused(true), razorfen_kraul_quests.cpp:119-125; rows 450808 ends the escort and homes him on the spot), no step to WP46"),
               E("qlog absent", "lua", after="t2", within=3, mn=1, quote="W11: after the turn-in the quest is not in the log"),
               EYES("turned_in", "W11: Willix at the end of the path, the quest turned in")])
    return finish(world, willix_setup(world), [s1, s2, s3, s4])


one_card("rfk-willix", "Willix", "Razorfen Kraul: Willix the Importer, the whole escort (W1-W11, W15)",
     willix_steps, 780, COV_Q,
     header=["W12 (his aggro line, 4 chances in 7: random), W13 (the failure of the quest: he dies or the group is away), W14 (immune to NPCs on respawn) and "
             "W16 (the credit to a second group member) are not read: SHEET.md classes them U. The path is 835 yd at 2.5 yd/s plus the waits (about 10 min); the lines arrive at about +26 s (WP2), +84 (WP6), "
             "+117 (WP9), +160 (WP14), +267 (WP25), +306 (WP33), +352 (WP44) and +364 s (WP45) from the accept; a fight on the way pauses the escort."],
     trash="the sweep of his path: the GM kills what stands within 50 yd of 16 spots, so the pack does not reach Willix (an assisting Willix died to a pack, a42c i2-20261019-204042)")


# ================================================================ 4. The Snufflenose gopher (G1-G7)
def gopher_setup(world):
    more = [say(".go xyz 2079 1674 61.5 47", "FALLBACK, setup: 4 yd from the Blueleaf Tuber 632448, Tuber Nodes 6-7 yd off (the crate's focus)"), w(4),
            say(".gm off"), w(1), say(".god on"), w(1),
            say(".aoedamage 50000 50"), w(2), say(".aoedamage 50000 50"), w(1),
            say(".quest add 1221", "FALLBACK, setup: Blueleaf Tubers (1221) is the quest the crate belongs to; its source is a quest-giver in Ratchet"), w(1),
            say(".additem 5880", "FALLBACK, setup: the Crate With Holes comes from that quest"), w(1),
            say(".additem 6684", "FALLBACK, setup: the Snufflenose Command Stick comes from the Barrens' vendor"), w(1),
            lua(QUEST_LUA, "the player's helpers (the watch for monster says)"), w(1),
            say(".gm visible on"), w(1)]
    return setup_step(world, (87445, 4508, "Willix the Importer", "into Razorfen Kraul at Willix (the world read); the gopher's spot is 150 yd on"),
                      AI_WILLIX, "quest", more, [],
                      "a new instance; .npc aiinfo at Willix proves the world; One at the tuber nest with the crate and the stick")


def gopher_steps(world):
    gopher = lambda: lua("ClearTarget() TargetByName('Snufflenose Gopher', true) return 'gopher='..tostring(UnitName('target'))")
    s1 = Step("Crate", "One uses the Crate With Holes: a Snufflenose Gopher comes out 'nervously crawls from the crate' and can be selected, faction 35; the nearest tuber is still hidden and covered (G1, G9)",
              [mark("g0"), say(".gobject info 632448"), w(2),
               lua("return trtwatch()", "the player's ear opens before the crate: the gopher's emote comes at its use"), w(1),
               mark("cr"), lua("for b=0,4 do for s=1,GetContainerNumSlots(b) do local l=GetContainerItemLink(b,s) if l and string.find(l,'item:5880:') then UseContainerItem(b,s) return 'crate=used' end end end return 'crate=no item'"), w(5),
               gopher(), w(1), mark("ai2"), say(".npc aiinfo"), w(2), mark("fa"), say(".npc info"), w(2),
               mark("sp"), lua("return 'sp heard='..tostring(trtheard('nervously crawls from the crate'))"), w(1),
               A({"face": "target"}), shot("gopher"), w(1)],
              [E("Not spawned", "chat", after="g0", within=3, mn=1, premise=True, quote="the Blueleaf Tuber 632448 is hidden (not spawned) before the search"),
               E("Interact Condition", "chat", after="g0", within=3, mn=1, premise=True, quote="the Blueleaf Tuber 632448 is covered (Interact Condition)"),
               E("crate=used", "lua", after="cr", within=3, mn=1, premise=True, quote="the Crate With Holes is in the bag and UseContainerItem used it"),
               E("gopher=Snufflenose Gopher", "lua", after="cr", within=10, mn=1, quote="G1: after the crate a Snufflenose Gopher stands and can be selected"),
               E("sp heard=true", "lua", after="sp", within=3, mn=1, quote="G1: the gopher 'nervously crawls from the crate' (the client heard it)"),
               E("nervously crawls from the crate", "chat", after="cr", within=10, mn=1, quote="G1: the emote in One's chat"),
               E("Faction Template: 35.", "chat", after="fa", within=3, mn=1,
                 quote="G9: the gopher is faction 35 (Reset, razorfen_kraul_quests.cpp:189-194, over the owner's faction the guardian summon set; rows 478101 SET_FACTION 35, D13)")]
              + [E("npc_snufflenose_gopherAI", "chat", after="ai2", within=3, mn=1, any_=["CreatureEventAI", "PetEventAI"], premise=True,
                   quote="the gopher runs the module's follower class (a C++ world) or EventAI (a rows world: a summoned pet's class PetEventAI): the line names the mode this run played; neither, and the world cannot be judged")])
    s2 = Step("Refusal", "One has himself selected and uses the stick: the gopher does nothing, no whiskers, no sniff, the tuber stays hidden (G2)",
              [lua("if not trtE then trtE = CreateFrame('Frame') trtE:RegisterEvent('UI_ERROR_MESSAGE') trtE:SetScript('OnEvent', function() trtErr = (trtErr or '') .. ' | ' .. tostring(arg1) end) end trtErr = '' return 'errwatch'"),
               lua("TargetUnit('player') return 'select self'"), w(1),
               mark("r0"), lua("return 'target='..tostring(UnitName('target'))"), w(1),
               lua("return trtwatch()"),
               mark("r1"), lua(stick(6684, "stickself")), w(4),
               mark("r2"), lua("return 'wig self='..tostring(trtheard('wiggles its whiskers'))..' sniff self='..tostring(trtheard('sniffs at the ground'))..' err='..tostring(trtErr)"), w(1),
               w(8), mark("r3"), lua("return 'sniff self late='..tostring(trtheard('sniffs at the ground'))"), w(1),
               mark("r4"), say(".gobject info 632448"), w(2)],
              [E("target=One", "lua", after="r0", within=3, mn=1, premise=True, quote="One has himself selected, not the gopher"),
               E("stickself=used", "lua", after="r1", within=3, mn=1, premise=True, quote="the stick was used with the own selection"),
               E("wig self=false", "lua", after="r2", within=3, mn=1, quote="G2: with no gopher selected there are no whiskers (the C++ lets the cast end and sends a pet cast fail, the rows refuse at CheckCast: the client sees the same nothing)"),
               E("sniff self=false", "lua", after="r2", within=3, mn=1, quote="G2: no sniff"),
               E("sniff self late=false", "lua", after="r3", within=3, mn=1, quote="G2: no sniff 8 s later either"),
               E("Not spawned", "chat", after="r4", within=3, mn=1, quote="G2: the tuber 632448 stays hidden")])
    s3 = Step("First tuber", "One selects the gopher and uses the stick: 'wiggles its whiskers', 'sniffs at the ground', the gopher digs up the nearest tuber, 632448, which appears uncovered (G3, G4)",
              [gopher(), w(1), mark("s0g"), lua("return 'gopher='..tostring(UnitName('target'))"), w(1),
               lua("return trtwatch()"),
               mark("c1"), lua(stick(6684, "stick")), w(4),
               mark("e1"), lua("return 'wig heard='..tostring(trtheard('wiggles its whiskers'))..' sniff heard='..tostring(trtheard('sniffs at the ground'))"), w(1),
               w(12), mark("g1"), say(".gobject info 632448"), w(2),
               A({"face": "target"}), shot("dug"), w(1)],
              [E("gopher=Snufflenose Gopher", "lua", after="s0g", within=3, mn=1, premise=True, quote="the gopher is selected"),
               E("stick=used", "lua", after="c1", within=3, mn=1, premise=True, quote="the stick was used on the gopher"),
               E("wig heard=true", "lua", after="e1", within=3, mn=1, quote="G3: the gopher 'wiggles its whiskers' at One"),
               E("sniff heard=true", "lua", after="e1", within=3, mn=1, quote="G3: the gopher 'sniffs at the ground'"),
               E("go+ 20920", after="c1", within=25, mn=1, quote="G4: the dug tuber is sent to the client (Refresh)"),
               E("Object is spawned", "chat", after="g1", within=3, mn=1, quote="G4: the tuber 632448 is spawned (3 min)"),
               F("Interact Condition", "chat", after="g1", within=3, quote="G4: and no longer covered"),
               EYES("dug", "G4: the dug tuber beside the gopher")])
    s4 = Step("Second tuber", "a second Command goes to the next tuber (632450, seen from One at 4 yd); the first stays up (G5)",
              [say(".go xyz 2081.0 1699.5 57.6 47", "FALLBACK, setup: One at the ground of the second tuber (the walk was blocked at the trench's lip, a42g); the gopher follows"), w(4),
               until("if UnitName('target') ~= 'Snufflenose Gopher' then TargetByName('Snufflenose Gopher', true) return false end return CheckInteractDistance('target', 3) == 1", every=1, mx=25),
               gopher(), w(1),
               mark("g2"), say(".gobject info 632450"), w(2),
               lua("return trtwatch()"),
               mark("c2"), lua(stick(6684, "stick2")), w(4),
               mark("e2"), lua("return 'wig2 heard='..tostring(trtheard('wiggles its whiskers'))..' sniff2 heard='..tostring(trtheard('sniffs at the ground'))"), w(1),
               w(16), mark("g3"), say(".gobject info 632450"), w(2),
               mark("g4"), say(".gobject info 632448"), w(2),
               gopher(), w(1), A({"face": "target"}), shot("dug2"), w(1)],
              [E("Not spawned", "chat", after="g2", within=3, mn=1, premise=True, quote="the second tuber 632450 is hidden before the Command"),
               E("stick2=used", "lua", after="c2", within=3, mn=1, premise=True, quote="the stick used the second time"),
               E("wig2 heard=true", "lua", after="e2", within=3, mn=1, quote="G5: 'wiggles its whiskers' the second time"),
               E("sniff2 heard=true", "lua", after="e2", within=3, mn=1, quote="G5: 'sniffs at the ground' the second time"),
               E("Object is spawned", "chat", after="g3", within=3, mn=1, quote="G5: the second tuber 632450 is spawned"),
               F("Interact Condition", "chat", after="g3", within=3, quote="G5: and uncovered"),
               E("Object is spawned", "chat", after="g4", within=3, mn=1, quote="G5: the first tuber 632448 stands on (3 min)"),
               EYES("dug2", "G5: the gopher at the second dug tuber")])
    s5 = Step("Too high", "a third Command: the only hidden tuber within 60 yd, 632456, is 20 yd above One: the gopher takes it not (G6: |dz| <= 15)",
              [w(6), gopher(), w(1),
               mark("g5"), say(".gobject info 632456"), w(2),
               lua("return trtwatch()"),
               mark("c3"), lua(stick(6684, "stick3")), w(4),
               mark("e3"), lua("return 'wig3 heard='..tostring(trtheard('wiggles its whiskers'))..' sniff3 heard='..tostring(trtheard('sniffs at the ground'))"), w(1),
               w(12), mark("e4"), lua("return 'sniff3 late='..tostring(trtheard('sniffs at the ground'))"), w(1),
               mark("g6"), say(".gobject info 632456"), w(2)],
              [E("Not spawned", "chat", after="g5", within=3, mn=1, premise=True, quote="the high tuber 632456 is hidden before the third Command"),
               E("stick3=used", "lua", after="c3", within=3, mn=1, premise=True, quote="the stick used the third time"),
               E("wig3 heard=true", "lua", after="e3", within=3, mn=1, quote="G6: the Command is answered ('wiggles its whiskers')"),
               E("sniff3 heard=false", "lua", after="e3", within=3, mn=1, quote="G6: but no sniff: the tuber 20 yd above One does not count"),
               E("sniff3 late=false", "lua", after="e4", within=3, mn=1, quote="G6: no sniff 12 s later either"),
               E("Not spawned", "chat", after="g6", within=3, mn=1, quote="G6: the tuber 632456 stays hidden")])
    return finish(world, gopher_setup(world), [s1, s2, s3, s4, s5])


one_card("rfk-gopher", "_events", "Razorfen Kraul: the Snufflenose gopher, the crate, the refusal, the dig and the height rule (G1-G6, G9)",
     gopher_steps, 230, COV_Q,
     rows_gap=["G3-G6 need the core's target type 28 (1181dev 948049aa / d9b02824) and the PetEventAI point-motion fix; a rows world without them fails "
               "the dig (the a42g note): that is the rows' defect, not the card's.",
               "G9: the shipped d6 line's 478101 has no SET_FACTION 35 (README D13, fixed in the rfk-rows wip only); a rows world without the wip "
               "shows the owner's faction: a rows defect. The C++ gopher is 35 (EffectSummonGuardian sets the owner's faction before AIM_Initialize, "
               "SpellEffects.cpp:2614 ff., and Reset sets 35 after it)."],
     header=["G7a (the 3 s follow hold after the spawn) is rfk-gopher-hold's. G7b (the 5 s hold after a dig: no second tuber is in the owner's sight at "
             "either spot), G7c (a Command during the walk: the 4 yd walk is shorter than the cast) and G8 (the client's cast-fail text) are not read: SHEET.md classes them U."],
     trash="`.aoedamage` clears what lurks within 50 yd of the tuber nest before the crate (a42g)")


# ================================================================ 4b. The gopher's follow hold after the spawn (G7a)
# The C++ pauses the follow for 3 s after the spawn (constructor SetFollowPaused(true), Reset m_followPausedTimer 3000,
# razorfen_kraul_quests.cpp:170-194, UpdateAI :274-285); a Command while paused only un-pauses (:317-322), it does not search.
# The rows: 478101 sets phase 2 and the 3 s timer 478105; in phase 2 a Command runs 478103 (whiskers, follow, phase 0), never
# the search 478102 (phase 0 only). The client fires the stick from an OnUpdate the first frame the gopher can be selected.
# That the Command landed inside the hold is read off the wire, not the client clock (GetTime is one value per frame, so a
# Lua gap between "selectable" and "used" measured nothing): the player's SpellGo 8283 within 2.5 s of the gopher's create
# block. Both lines travel the same server-to-client path, so the client gap is the server gap; the hold ends 3 s after the
# spawn, which leaves 0.5 s. A slow client (or a slow summon) that lands the Command later did not exercise the hold: the
# premise makes that cannot judge, never red. A second Command after the hold proves the tuber was there to be found.
# ROWS: the shipped d6 line (sql/d6/razorfen_kraul_quests_as_rows.sql) has no hold -- no 478105 timer, no phase 2 (README D8);
# only the rfk-rows wip adds it. On a rows world without the wip G7a is red: the rows' defect, not the card's.
HOLD_ARM = ("if not trtH then trtH = CreateFrame('Frame') end trtHu = nil trtHgo = 1 "
            "trtH:SetScript('OnUpdate', function() if not trtHgo or trtHu then return end "
            "if UnitName('target') ~= 'Snufflenose Gopher' then TargetByName('Snufflenose Gopher', true) return end "
            "for b=0,4 do for s=1,GetContainerNumSlots(b) do local l=GetContainerItemLink(b,s) if l and string.find(l,'item:6684:') "
            "then UseContainerItem(b,s) trtHu = GetTime() return end end end trtHu = -1 end) return trtwatch()")
HOLD_READ = ("if not trtHu then return 'hold stick=not used' end if trtHu < 0 then return 'hold stick=no item' end "
             "return 'hold stick=used wig='..tostring(trtheard('wiggles its whiskers'))..' sniff='..tostring(trtheard('sniffs at the ground'))")


def gopher_hold_steps(world):
    gopher = lambda: lua("ClearTarget() TargetByName('Snufflenose Gopher', true) return 'gopher='..tostring(UnitName('target'))")
    s1 = Step("Spawn hold", "One uses the crate and fires the Command the moment the gopher can be selected: inside its 3 s hold it wiggles its whiskers "
                            "but does not search, the tuber stays hidden; a second Command after the hold digs it up (G7a)",
              [mark("g0"), say(".gobject info 632448"), w(2),
               mark("arm"), lua(HOLD_ARM, "the client fires the stick on the first frame the gopher is selected"), w(0.5),
               mark("cr"), lua(stick(5880, "crate")),
               until("return trtHu ~= nil", every=0.5, mx=20, mk="used"), w(3),
               mark("h1"), lua(HOLD_READ), w(1), A({"face": "target"}), shot("hold"),
               w(8), mark("h2"), lua("return 'sniff late='..tostring(trtheard('sniffs at the ground'))"), w(1),
               mark("h3"), say(".gobject info 632448"), w(2),
               mark("c2"), gopher(), w(1), lua("return trtwatch()"), lua(stick(6684, "stick2")), w(4),
               mark("e2"), lua("return 'sniff2 heard='..tostring(trtheard('sniffs at the ground'))"), w(1),
               w(12), mark("g2"), say(".gobject info 632448"), w(2)],
              [E("Not spawned", "chat", after="g0", within=3, mn=1, premise=True, quote="the Blueleaf Tuber 632448 is hidden before the crate"),
               E("Interact Condition", "chat", after="g0", within=3, mn=1, premise=True, quote="and covered (Interact Condition)"),
               E("crate=used", "lua", after="cr", within=3, mn=1, premise=True, quote="the Crate With Holes was used"),
               E("hold stick=used", "lua", after="h1", within=3, mn=1, premise=True, quote="the client fired the Command at the gopher"),
               E("spell 8283 by player", after="cr", anchor="seen 4781 hp", within=2.5, mn=1, premise=True,
                 quote="the Command 8283 went off within 2.5 s of the gopher's create block, inside its 3 s hold; a later Command did not test the hold"),
               E("wig=true", "lua", after="h1", within=3, mn=1,
                 quote="G7a: the Command in the hold is answered: 'wiggles its whiskers' (razorfen_kraul_quests.cpp:313; rows 478103)"),
               E("sniff=false", "lua", after="h1", within=3, mn=1,
                 quote="G7a: but no search: in the hold a Command only un-pauses the follow (:317-322; rows: phase 2 runs 478103, not the search 478102)"),
               E("sniff late=false", "lua", after="h2", within=3, mn=1, quote="G7a: no sniff 8 s later either"),
               E("Not spawned", "chat", after="h3", within=3, mn=1, quote="G7a: the tuber 632448 stays hidden"),
               F("go+ 20920", after="cr", before="c2", quote="G7a: no tuber is dug in the hold"),
               EYES("hold", "G7a: the gopher beside One, no tuber dug"),
               E("stick2=used", "lua", after="c2", within=8, mn=1, premise=True, quote="the second Command after the hold was used"),
               E("sniff2 heard=true", "lua", after="e2", within=3, mn=1, premise=True,
                 quote="the second Command searches ('sniffs at the ground'): a tuber was there to be found; otherwise the first 'no sniff' proves nothing"),
               E("Object is spawned", "chat", after="g2", within=3, mn=1, premise=True, quote="and 632448 is dug up by it")])
    return finish(world, gopher_setup(world), [s1])


one_card("rfk-gopher-hold", "_events", "Razorfen Kraul: the Snufflenose gopher's 3 s follow hold after the spawn (G7a)",
     gopher_hold_steps, 130, COV_Q,
     rows_gap=["G7a: the shipped d6 line has no follow hold (no timer 478105, no phase 2; README D8, fixed in the rfk-rows wip only): a rows world "
               "without the wip searches on the first Command -- a rows defect, not the card's."],
     header=["G7b (the 5 s hold after a dig) and G7c (a Command during the walk) are not read: SHEET.md classes them U. The second Command is a "
             "premise, not a claim: the dig itself is rfk-gopher's G4."],
     trash="`.aoedamage` clears what lurks within 50 yd of the tuber nest before the crate (a42g)")


# ================================================================ 5. The bosses: one card each, the same rows on both worlds
def fight_pull(name, entry, mk="p0"):
    return pull(name, entry, mk, since="s1")


def rumbler_read():
    """H1/O1: the Stone Rumbler (4528, no static spawn on map 47) beside its summoner, read as a player at the step's start."""
    return [mark("rb"), until("TargetByName('Stone Rumbler', true) return UnitName('target') == 'Stone Rumbler'", every=0.5, mx=6), mark("rb2"),
            lua("return 'rumbler near='..(UnitName('target') == 'Stone Rumbler' and tostring(CheckInteractDistance('target', 4)) or 'none')"), w(0.5)]


def ramtusk_steps():
    a = [pick("Overlord Ramtusk"), w(0.5), mark("st"),
         say(".list auras", "FALLBACK, a GM read: his auras as the server holds them, before the pull (the client's UnitBuff "
                            "on an NPC returned none in round 1, while the wire showed his aura 7165)"), w(2)]
    a += fight_pull("Overlord Ramtusk", 4420) + [A({"melee": True}, "the player holds melee on him"), w(30), shot("fight"),
                                                 A({"melee": False}, "the hold ends before the killing blow")]
    a += kill("Overlord Ramtusk", 4420, "kl")
    ATT = LINE_ATT % 4420
    chk = [
        E("id: 7165 eff: 0 type: ", "chat", after="st", within=3, mn=1,
          quote="R1: Ramtusk stands in Battle Stance (7165, 442001 at spawn, no duration): `.list auras` on him names 7165"),
        E("Victory! For Agamaggan!", "chat", after="s1", anchor=ATT, within=3, mn=1, quote="R2: the aggro yell 6178"),
        E("spell 9128 by 4420", after="s1", anchor=ATT, within=5, mn=1, quote="R4: Battle Shout (initial 1-3 s)"),
        E("spell 15548 by 4420", after="s1", anchor=ATT, within=3, mn=1,
          quote="R3: Thunderclap at the aggro (442004 is a range event, 0-10 yd: its time is 0 at EnterCombat, CreatureEventAI.cpp:703-711, so it fires on the first 500 ms tick in range, :1022-1027)"),
        E("spell 15548 by 4420", after="s1", anchor=ATT, within=7.5, mn=1, mx=1, quote="R3: no second Thunderclap before the 8 s repeat"),
        E("spell 15548 by 4420", after="s1", anchor=ATT, within=16, mn=2, quote="R3: the second Thunderclap 8-14 s after the first"),
        EYES("fight", "R2: Ramtusk and One in the fight"),
        E("hp- 4420 0/", after="kl", within=10, mn=1, quote="Ramtusk dies"),
    ]
    return [Step("Fight", "Ramtusk in Battle Stance; the pull: the aggro yell, Battle Shout, Thunderclap at once and 8-14 s later; then the kill", a, chk)]


def charlga_steps():
    a = fight_pull("Charlga Razorflank", 4421) + [A({"melee": True}, "the player holds melee on her"), w(4),
                                                  lua("return 'charlga hp='..math.floor(UnitHealth('target')*100/UnitHealthMax('target'))")]
    a += hp_to("Charlga Razorflank", 60, "h60", "p60", dmg=600) + [w(3)]
    a += hp_to("Charlga Razorflank", 40, "h40", "p40", dmg=600) + [w(3), shot("fight"), A({"melee": False}, "the hold ends before the killing blow")]
    a += kill("Charlga Razorflank", 4421, "kl")
    ATT = LINE_ATT % 4421
    chk = [
        E("Troublesome whelps. I'll teach you to interfere!", "chat", after="s1", anchor=ATT, within=3, mn=1, quote="C1: the aggro yell 6179"),
        F("You outsiders will pay for encroaching on our land!", "chat", after="s1", before="h60", quote="C2: not above 60 %"),
        E("You outsiders will pay for encroaching on our land!", "chat", after="h60", within=40, mn=1, quote="C2: the yell 6181 between 60 and 41 %"),
        F("Bah! My power rules here!", "chat", after="s1", before="h40", quote="C3: not above 40 %"),
        E("Bah! My power rules here!", "chat", after="h40", within=40, mn=1, quote="C3: the yell 6182 below 40 %"),
        E("Our new allies will avenge us!", "chat", after="kl", anchor="hp- 4421 0/", within=3, mn=1, quote="C4: the death yell 6183"),
        E("spell 8361 by 4421", after="s1", anchor=ATT, within=16, mn=1, quote="C5a: Purity on herself (list 44210: initial 9-13 s, repeat 9-15)"),
        E("start 8292 by 4421", any_=["spell 8292 by 4421"], after="s1", anchor=ATT, within=20, mn=1,
          quote="C5b: Chain Bolt with One in melee (list 44210: 50 percent in melee, every 2-4 s)"),
        F("spell 6077 by 4421", after="s1", before="h60", quote="C5c: no Renew while she is unhurt: the window is the pull and 4 s of One's melee, before the HP steps (friendly injured, target_param2 10: "
            "more than 10 percent missing, ScriptMgr.cpp:4179-4183, Unit.cpp:10167 ff.)"),
        E("spell 6077 by 4421", any_=["start 6077 by 4421"], after="h60", within=45, mn=1,
          quote="C5c: Renew once she is hurt: the HP steps take her under 90 percent at once (list 44210, target friendly injured over 10 percent; "
            "a cast with no target is retried each update)"),
        EYES("fight", "C2: Charlga and One in the fight"),
        E("hp- 4421 0/", after="kl", within=10, mn=1, quote="Charlga dies"),
    ]
    return [Step("Fight", "pull Charlga in HP steps: the aggro yell, Purity, Chain Bolt; 60 percent, Renew under half, 40 percent; the kill and the death yell", a, chk)]


def aggem_steps():
    a = fight_pull("Aggem Thorncurse", 4424) + [A({"melee": True}, "the player holds melee on him"), w(10)]
    a += hp_to("Aggem Thorncurse", 74, "h75", "p75", dmg=200) + [w(20), shot("fight"), A({"melee": False}, "the hold ends before the killing blow")]
    a += kill("Aggem Thorncurse", 4424, "kl")
    ATT = LINE_ATT % 4424
    chk = [
        E("spell 6192 by 4424", after="s1", anchor=ATT, within=5, mn=1, quote="M1: Battle Shout (initial 1-3 s)"),
        E("start 8286 by 4424", any_=["spell 8286 by 4424"], after="s1", anchor=ATT, within=18, mn=1,
          quote="M2: Summon Boar Spirit (initial 9-15 s)"),
        F("start 14900 by 4424", after="s1", before="h75", quote="M3: no Chain Heal above 75 %"),
        E("start 14900 by 4424", any_=["spell 14900 by 4424"], after="h75", within=40, mn=1, quote="M3: Chain Heal below 75 % (repeat 13-18 s)"),
        EYES("fight", "M2: Aggem and the Boar Spirit he called"),
        E("hp- 4424 0/", after="kl", within=10, mn=1, quote="Aggem dies"),
    ]
    return [Step("Fight", "pull Aggem: Battle Shout, the Boar Spirit; below 75 percent: Chain Heal; the kill", a, chk)]


def jargba_steps():
    a = fight_pull("Death Speaker Jargba", 4428) + [A({"melee": True}, "the player holds melee on him"), w(25), shot("fight"),
                                                      A({"melee": False}, "the hold ends before the killing blow")]
    a += kill("Death Speaker Jargba", 4428, "kl")
    ATT = LINE_ATT % 4428
    chk = [
        E("start 9613 by 4428", any_=["spell 9613 by 4428"], after="s1", anchor=ATT, within=25, mn=1, quote="J2: Shadow Bolt in the fight"),
        EYES("fight", "J2: Jargba and One in the fight"),
        E("hp- 4428 0/", after="kl", within=10, mn=1, quote="Jargba dies"),
    ]
    return [Step("Fight", "pull Death Speaker Jargba (a spell list and no EventAI): Shadow Bolt; the kill", a, chk)]


def halmgar_steps():
    a = rumbler_read() + fight_pull("Earthcaller Halmgar", 4842) + [A({"melee": True}, "the player holds melee on him, after him when he runs"), w(8),
                                                                    say(".gps", GPS), w(2)]
    a += hp_to("Earthcaller Halmgar", 15, "h15", "p15", dmg=250) + [w(4), shot("flee"), A({"melee": False}, "the hold ends before the killing blow")]
    a += kill("Earthcaller Halmgar", 4842, "kl")
    ATT = LINE_ATT % 4842
    chk = [
        E("rumbler near=1", "lua", after="rb2", within=3, mn=1,
          quote="H1: a Stone Rumbler stands within 28 yd of Halmgar: his spawn summon 8270 (484202, a 1 s timer out of combat; 4528 has no static spawn)"),
        E("spell 2484 by 4842", any_=["start 2484 by 4842"], after="s1", anchor=ATT, within=5, mn=1, quote="H2: Earthbind Totem (initial 0-2 s)"),
        E("start 9532 by 4842", any_=["spell 9532 by 4842"], after="s1", anchor=ATT, within=20, mn=1, quote="H4: Lightning Bolt in the fight"),
        F("attempts to run away in fear", "chat", after="s1", before="h15", quote="H3: he does not flee above 15 %"),
        E("attempts to run away in fear", "chat", after="h15", within=90, mn=1,
          quote="H3: at 15 % he flees: the flee emote (text 1150, Creature::DoFlee / DoFleeToGetAssistance, Creature.cpp:1128, :1159; event 484201 command 47)"),
        E("move 4842 run to", after="h15", within=90, mn=1, quote="H3: and runs (the window holds the HP loop, up to 80 s)"),
        EYES("flee", "H3: Halmgar running away"),
        E("hp- 4842 0/", after="kl", within=10, mn=1, quote="Halmgar dies"),
    ]
    return [Step("Fight", "his Stone Rumbler beside him; pull Halmgar: Earthbind Totem, Lightning Bolt; at 15 percent he runs; the kill", a, chk)]


def roogug_steps():
    a = rumbler_read() + fight_pull("Roogug", 6168) + [A({"melee": True}, "the player holds melee on him"), w(25), shot("fight"),
                                                       A({"melee": False}, "the hold ends before the killing blow")]
    a += kill("Roogug", 6168, "kl")
    ATT = LINE_ATT % 6168
    chk = [
        E("rumbler near=1", "lua", after="rb2", within=3, mn=1,
          quote="O1: a Stone Rumbler stands within 28 yd of Roogug: his spawn summon 8270 (616801, a 1 s timer out of combat; 4528 has no static spawn)"),
        E("start 9532 by 6168", any_=["spell 9532 by 6168"], after="s1", anchor=ATT, within=24, mn=1,
          quote="O2: Lightning Bolt (list 61680: 50 percent in melee, every 2-4 s)"),
        EYES("fight", "O2: Roogug and One in the fight"),
        E("hp- 6168 0/", after="kl", within=10, mn=1, quote="Roogug dies"),
    ]
    return [Step("Fight", "his Stone Rumbler beside him; pull Roogug: Lightning Bolt; the kill", a, chk)]


# The Blind Hunter (B1) has no card: he has no script, so a card of his judges nothing of a mechanic (an attack start and no
# says pass whatever he does). Retired by the Opus review, see RETIRED.


# Halmgar's spawn 590008 is pool 4702 (max 1, base pool_creature): Halmgar 30 %, the Razorfen Earthbreaker 87327 (4525) 70 %. When the
# pool rolled the Earthbreaker, it dies to a GM hit and Halmgar is summoned on his spot (One stands there after `.go creature 590008`).
# One step per tick: a Lua `.damage` right after a TargetByName hits the old selection.
HALMGAR_LAND = [
    lua("trtHg = nil return 'hg reset'"),
    until("if not trtHg then TargetByName('Earthcaller Halmgar', true) if UnitName('target') == 'Earthcaller Halmgar' then trtHg = 'pooled' return true end "
          "ClearTarget() TargetByName('Razorfen Earthbreaker', true) trtHg = 1 return false end "
          "if trtHg == 1 then if UnitName('target') == 'Razorfen Earthbreaker' and not UnitIsDead('target') then SendChatMessage('.damage 50000', 'SAY') end "
          "trtHg = 2 return false end "
          "if trtHg == 2 then SendChatMessage('.npc summon 4842', 'SAY') trtHg = 3 return false end "
          "ClearTarget() TargetByName('Earthcaller Halmgar', true) if UnitName('target') == 'Earthcaller Halmgar' then trtHg = 'summoned' return true end return false",
          every=2, mx=10, mk="hg",
          c="FALLBACK, setup: Halmgar on his spot whatever pool 4702 rolled -- the Earthbreaker dies to a GM hit, `.npc summon 4842`"),
    lua("return 'halmgar='..tostring(trtHg)"), w(1)]


# A chat line inside a chat forbid's window, so its silence is read, not "cannot judge" (BFD round 1, H3 round 1).
GPS = "FALLBACK, a GM read: its reply lands in chat inside the windows below, so the silence there is read, not assumed"


BOSS_TXT = "the same rows on both worlds (SHEET.md: no C++ script on this creature)"
single("rfk-ramtusk", "Ramtusk", "Razorfen Kraul: Overlord Ramtusk, Battle Stance, yell, Battle Shout and Thunderclap (R1-R4)",
       (87386, 4420, "Overlord Ramtusk", "into Razorfen Kraul at Overlord Ramtusk"), ai_any(True, "Ramtusk"),
       ramtusk_steps(), 100, COV_RFK)
single("rfk-charlga", "Charlga", "Razorfen Kraul: Charlga Razorflank, the HP-gated yells, her death yell and her three spells (C1-C5)",
       (87487, 4421, "Charlga Razorflank", "into Razorfen Kraul at Charlga Razorflank"), ai_any(True, "Charlga"),
       charlga_steps(), 140, COV_RFK)
single("rfk-aggem", "Aggem", "Razorfen Kraul: Aggem Thorncurse, Battle Shout, the Boar Spirit and Chain Heal (M1-M3)",
       (87357, 4424, "Aggem Thorncurse", "into Razorfen Kraul at Aggem Thorncurse"), ai_any(True, "Aggem"),
       aggem_steps(), 110, COV_RFK)
single("rfk-jargba", "Jargba", "Razorfen Kraul: Death Speaker Jargba, Shadow Bolt (J2)",
       (87400, 4428, "Death Speaker Jargba", "into Razorfen Kraul at Death Speaker Jargba"), ai_any(False, "Jargba"),
       jargba_steps(), 90, COV_RFK,
       header=["J1 (Dominate Mind 14515) is not read: its target is a random hostile but the top one (castTarget 5), which a party of one never has: SHEET.md classes it U."])
single("rfk-halmgar", "Halmgar", "Razorfen Kraul: Earthcaller Halmgar, the Stone Rumbler, the totem, the bolt and the flight at 15 percent (H1-H4)",
       (590008, 4842, "Earthcaller Halmgar", "into Razorfen Kraul at Earthcaller Halmgar"), ai_any(True, "Halmgar"),
       halmgar_steps(), 100, COV_RFK, land=HALMGAR_LAND, seen_within=40,
       text="a new instance at Halmgar's spot; if pool 4702 rolled the Razorfen Earthbreaker, it dies and Halmgar is summoned there "
            "(FALLBACK); .npc aiinfo proves the world",
       header=["Halmgar's spawn 590008 is pool 4702 (max 1): Halmgar 30 %, the Razorfen Earthbreaker 87327 (4525, 2 yd off) 70 %, the same on "
               "both worlds (base pool_creature; i3-20261101-124304 rolled the Earthbreaker). The Setup makes sure of him: the Earthbreaker "
               "dies to a GM hit and `.npc summon 4842` puts Halmgar on the spot. A summon runs the AI of a spawned one: "
               "WorldObject::SummonCreature -> TemporarySummon::Summon -> AIM_Initialize -> FactorySelector::selectAI (not a pet, not "
               "charmed: the template's ScriptName, else its AIName EventAI); the Setup's `halmgar=` line says which way he came."])
single("rfk-roogug", "Roogug", "Razorfen Kraul: Roogug, the Stone Rumbler and Lightning Bolt (O1-O2)",
       (87346, 6168, "Roogug", "into Razorfen Kraul at Roogug"), ai_any(True, "Roogug"),
       roogug_steps(), 70, COV_RFK)


# ---- Agathelos: behind the ward. (a card tests only what it is for): no walk-in through the keepers and the
# ward (rfk-ward's mechanic); the setup ports to him (FALLBACK). Rushing Charge 8260 is a self-aura (implicit target 1,
# auras 31/13), not a charge: it needs no gap, so One fights where he lands (the Opus coverage check, 2026-11-01).


def agathelos_steps():
    a = fight_pull("Agathelos the Raging", 4422)
    a += [A({"melee": True}, "the player holds melee on him"), w(12)]
    a += hp_to("Agathelos the Raging", 59, "h60", "p60", dmg=700) + [w(3)]
    a += hp_to("Agathelos the Raging", 39, "h40", "p40", dmg=700) + [w(3), shot("fight"), A({"melee": False}, "the hold ends before the killing blow")]
    a += kill("Agathelos the Raging", 4422, "kl")
    ATT = LINE_ATT % 4422
    chk = [
        E("start 8260 by 4422", any_=["spell 8260 by 4422"], after="s1", anchor=ATT, within=3, mn=1,
          quote="A1: Rushing Charge on the aggro (442201, type 4; a self-aura of speed, no gap needed)"),
        E("spell 8285 by 4422", any_=["start 8285 by 4422"], after="s1", anchor=ATT, within=16, mn=1, quote="A4: Rampage (initial 8-14 s)"),
        F("spell 8269 by 4422", after="s1", before="h60", quote="A3: no Enrage above 60 %"),
        E("spell 8269 by 4422", after="h60", before="h40", mn=1, mx=1, quote="A3: Enrage once at 60 %, before the 40 % mark (442204)"),
        E("spell 8269 by 4422", after="h40", within=40, mn=1, quote="A3: Enrage at 40 % again (442205)"),
        EYES("fight", "A1: Agathelos in the fight"),
        E("hp- 4422 0/", after="kl", within=10, mn=1, quote="Agathelos dies"),
    ]
    return [Step("Fight", "pull Agathelos: Rushing Charge, Rampage; Enrage at 60 and at 40 percent; the kill", a, chk)]


single("rfk-agathelos", "Agathelos", "Razorfen Kraul: Agathelos the Raging, Charge, Rampage and Enrage (A1, A3, A4)",
       (87486, 4422, "Agathelos the Raging", "into Razorfen Kraul at Agathelos, a port past the shut ward (the ward is rfk-ward's mechanic)"),
       ai_any(True, "Agathelos"), agathelos_steps(), 120, COV_RFK,
       text="a new instance at Agathelos (a port past the ward, FALLBACK); .npc aiinfo proves the world",
       header=["A2 (Left for Dead 8555) is not read: its target is a random hostile but the top one (castTarget 5), which a party of one never has: "
               "SHEET.md classes it U (round 1). While One is in its 0-5 yd range the event retries every 500 ms and the core logs "
               "'FindScriptTargets' for script 442203 (base data, data_flags 8 without 0x10): this card's console check reads it red "
               "until that line is silenced in the data or listed in the world noise; it is reported, not hidden."])


# ---- Rotthorn (62503): no card (the Opus review, 2026-11-01). He is a member of the Turtle-custom Bramblehide pack (62501-62503, core
# sql/database_updates/world/20260620152800_world.sql:154), respawn 86400 like the trash (bosses 604800), an EventAI spell list (62503) and
# no module code: the same rows on both worlds, so a card would compare a world with itself -- trash by SHEET.md X1, like the rest of the pack.


# ================================================================ main
def retire():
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


# (the owner: no C++ twin; one card, run on both worlds): the four twins go.
RETIRED = [("_trash", "rfk-defenderc"), ("_events", "rfk-wardc"), ("Willix", "rfk-willixc"), ("_events", "rfk-gopherc"),
           ("BlindHunter", "rfk-blindhunter"),  # the Opus review: no mechanic to measure (B1)
           # the Opus coverage check (2026-11-01, RK1): the old cards, each mechanic now judged by one rfk card, run on both worlds
           ("_trash", "a08"), ("Willix", "a42"), ("Willix", "a42c"), ("_events", "a42g"), ("_events", "a42gc"),
           ("_events", "b305g"), ("_events", "b305gc"), ("_dungeon", "ar13"),
           ("Rotthorn", "rfk-rotthorn")]  # the Opus review (2026-11-01): trash of the Bramblehide pack, the same rows on both worlds (X1)


def main():
    for c in CARDS:
        write_card(c)
    retire()
    update_map(CARDS)
    DIRTY.extend(FLOOR.finish())  # FD2: the floor table, exactly the rows this run asked
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("rfk_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("rfk_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
