#!/usr/bin/env python3
"""Shadowfang Keep cards: the generator (the Razorfen Kraul and Blackfathom Deeps way, test-cases/README.md).

    python -I sfk_cards.py            # writes every card folder + the MAP.tsv rows, idempotent
    python -I sfk_cards.py --check    # writes nothing, exits 1 if a file would change

Python stdlib only, self-contained. Edit this script, never a generated card.toml.

Spec: SHEET.md next to this file (its section 1 rows P1.., RE1.., IN1.., FE1.., NA1.., AR1.., RA1, BA1, SP1.., OD1.., DC1.., SV1..,
PI1.. and L1.. are cited in the quotes; section 5.1 is the per-card plan, section 8.5 what was built and where it departs).

World convention: ONE card per mechanic, run twice by the lab, the same file: on a C++ world (mod-shadowfang-keep
loaded; i1, i2) and on a rows world (the module not loaded, the as_rows SQL applied; i3, w1) -- world "both" -- or, for a boss no
C++ script is bound to, "any". The world picks the mode; the card neither cleans nor switches it. The C++ is the reference: both runs
expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (SHEET.md, D-list). The module owns no creature, so
no card carries a world proof of its own.

sfk-rows (d6-wip, trt d5d89140) is the rows package that makes the doors (D4), the voidwalker count (D2), the intro (D5) and the slots
(D6) equal to the C++. It is applied on every world (d6 de753fce6, 230 2026-11-01: the rows on i3 and w1, the C++ restore on i1,
i2 and w2), so a rows-world run of the "both" cards plays on those rows (their headers name what each one changes).

A card plays like a player: the GM commands are setup and reads only, each marked FALLBACK. The cells open by their levers (a
player's click), the courtyard door by the prisoner; a GM hop never takes One past a shut door the card has not opened.
"""
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Shadowfang-Keep"
GENERATED_BY = "core:test-cases/Shadowfang-Keep/sfk_cards.py"
NEEDS_MAP = 33
NEEDS_MODULE = "mod-shadowfang-keep"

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
    name, a corpse too (round 1, sfk-fenrus: the second voidwalker pick kept the first one's corpse), so a dead pick goes on by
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
    def __init__(self, cid, group, title, steps, est, world, header=None, rows_note=None, lead="One", setup_reason=None):
        self.setup_reason = setup_reason  # trt lint setup-size: why the Setup may be long
        self.lead = lead  # the run's own character: the faction of the card's content decides (card-format.md, Lead faction)
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "any"
        self.header = header or []
        self.rows_note = rows_note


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
    "both": "ONE CARD, RUN TWICE: on a C++ world (mod-shadowfang-keep loaded; i1, i2) and on a rows world "
            "(the module not loaded, the as_rows SQL applied; i3, w1). The world picks the mode; the card neither cleans nor "
            "switches it. The module owns no creature: no world proof in the card.",
    "any": "Either world: the same rows run on both (no C++ script is bound to this creature) and the card reads no state the "
           "module changes. The lab runs it on a C++ world and on a rows world all the same.",
}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Shadowfang-Keep/sfk_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Shadowfang-Keep/SHEET.md (rows of section 1 are cited in the quotes).")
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
    L.append("timeout = %d" % timeout_of(c.est))
    L.append('trash = "n/a"')
    L.append('trash_why = %s' % jstr("the card plays at one spot; the few units that would reach One there die to GM hits in the "
                                     "Setup, the rest of the keep is not touched (the party is god)"))
    if c.setup_reason:
        L.append("setup_reason = %s" % jstr(c.setup_reason))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sfk"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Shadowfang Keep"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-shadowfang-keep/",')
    L.append("]")
    L.append('dungeon = "Shadowfang Keep"')
    L.append("depends = [")
    for d in ["core:modules/mod-shadowfang-keep/", "rows:Shadowfang Keep", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = [%s]' % jstr(c.lead))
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
    out = "\n".join(L).rstrip("\n") + "\n"
    if c.lead != "One":  # a Horde lead plays under his own name: the actions and the quotes name him, not One
        out = re.sub(r"\bOne\b", c.lead, out)
    return out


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
OUTSIDE = ".go xyz -229 1569 77 0"  # map 0, 7.4 yd from areatrigger 145: outside the keep (SHEET 1.3)
UNBIND = ".instance unbind 33"
ENTRANCE = ".go xyz -228.2 2111.4 76.9 33"  # just inside the keep, 6 yd from areatrigger 194 (the exit)
LINE_ATT = "attack start by %d on player"
GM_OFF = [say(".gm off"), w(1), say(".gm visible on"), w(1)]

# One's side by his race: UnitFactionGroup('player') is nil while GM is on (round 1, sfk-prisoners: "side=nil")
ALLY_LUA = "local al = ({ Human = 1, Dwarf = 1, ['Night Elf'] = 1, Gnome = 1, ['High Elf'] = 1 })[UnitRace('player') or ''] "
# Adamant's lines are Orcish (broadcast_text language 1) and an Alliance One cannot be taught it: the core gives a language skill
# on a spell only with a SkillRaceClassInfo row for his race (Player.cpp, addSpell), so `.learn 669` adds the spell at skill 0
# (round 2 trt.log: "language fluency {1:0 7:300}"), `.setskill 109` refuses a skill at 0 (Commands.cpp:540), and the client
# garbles the line (GM on reads it plain, but the kill and the walk are played GM off). The server's own text is in no log: the
# wire log keeps spell, sound, emote, melee and move packets, no SMSG_MESSAGECHAT (benilla HostWire). The garble is a pure
# function of the line's words at a fixed skill (benilla_formats::garble, the reference's 0x49b560): each word becomes a
# LanguageWords substitute of its own length picked by the word's hash, so a line comes out the same on every client -- w1, w2,
# i1, i3, rounds 1 and 2 all show the forms below. The card reads that form: it keeps the text id (word count, every word's length
# and hash), it needs an Alliance One (the side premise) and GM off at the line.
ORCISH_SEEN = {
    1320: "Maza maza ogar osh'kava thok ag gesh Zug ag tago ogg il mog ruk'ka'ha",  # Free from this wretched cell at last! ...
    1323: "No'ku gi gi",                                                            # There we go!
    1324: "Maza gesh zaga Nakazz L uruk nogah maza il Goth'a kek",                 # Good luck with Arugal. I must hurry back ...
    1328: "Re'ka kagg tov'osh gezzno mog thukad",                                  # About time someone killed the wretch.
}


def adamant_says(text_id):
    """Adamant's Orcish line as an Alliance One's chat log has it (see ORCISH_SEEN)."""
    return "Deathstalker Adamant says: [Orcish] " + ORCISH_SEEN[text_id]


def alliance_side(more="", why="Adamant's Orcish lines come garbled to him in the form the card reads"):
    """The side premise for a card that needs an Alliance One by race (UnitFactionGroup is nil while GM is on, round 1): by default
    for a card that reads Adamant's garbled lines (a Horde One reads them plain, so the garbled form cannot be judged); `why` names
    another reason. Returns (actions, checks)."""
    acts = [lua(ALLY_LUA + "return 'side='..(al and 'Alliance' or 'Horde')..' race='..tostring(UnitRace('player'))"), w(0.5)]
    checks = [E("side=Alliance", "lua", after="s0", within=150, mn=1, premise=True,
                quote="One is Alliance (by race): %s%s; otherwise the card cannot judge" % (why, more))]
    return acts, checks

def horde_side(more=""):
    """The side premise for a card that reads Adamant's lines plain: a Horde lead by race (an Orc knows Orcish, so the client shows
    the line as written). Returns (actions, checks)."""
    acts = [lua(ALLY_LUA + "return 'side='..(al and 'Alliance' or 'Horde')..' race='..tostring(UnitRace('player'))"), w(0.5)]
    checks = [E("side=Horde", "lua", after="s0", within=150, mn=1, premise=True,
                quote="Orko is Horde (by race, an Orc): Adamant's Orcish lines come to him as written%s; "
                      "otherwise the card cannot judge" % more)]
    return acts, checks


# the player's ear for monster says and emotes (the RFK quest helpers) and the follow loop for the prisoners
EAR_LUA = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_WHISPER' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end) end trtLog = '' return 'watch' end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function sfkfollow(name, line, hop) if trtheard(line) then return true end "
    "if UnitName('target') ~= name then ClearTarget() TargetByName(name, true) return false end "
    "if not CheckInteractDistance('target', 4) then SendChatMessage(hop, 'SAY') return false end FollowUnit('target') return false end "
    "function sfkg(tag) if not GossipFrame:IsVisible() then return tag..' gossip=none' end local o = {GetGossipOptions()} local s = '' "
    "for i = 1, table.getn(o) do s = s .. tostring(o[i]) .. ' | ' end local t = string.gsub(tostring(GetGossipText()), '%s+', ' ') "
    "return tag..' gossip=open options='..(table.getn(o) / 2)..' '..s..' text='..string.sub(t, 1, 160) end "
    "function sfkchoose(t) if not GossipFrame:IsVisible() then return 'choice: no gossip' end local o = {GetGossipOptions()} "
    "for i = 1, table.getn(o), 2 do if string.find(o[i], t, 1, true) then SelectGossipOption((i + 1) / 2) return 'choice: '..o[i] end end "
    "return 'choice: no option' end "
    "return 'helpers'")


def kill(name, entry, mk, wait=10):
    return [pick(name), w(0.5), mark(mk),
            say(".damage 50000", "FALLBACK: the killing blow is a GM hit"),
            wait_for("wire", "hp- %d 0/" % entry, wait, after=mk)]


def pull(name, entry, mk, since):
    """`since`: the step's mark. One lands at the boss with GM on; `.gm off` pulls him; the GM hit is the fallback pull."""
    return [pick(name), w(0.5), mark(mk),
            say(GM_HIT % 1, "FALLBACK: the pull is a GM hit, if `.gm off` has not pulled him already"),
            wait_for("wire", LINE_ATT % entry, 8, after=since)]


def hp_to(name, pct, mk_before, mk_reached, dmg):
    """GM hits every 2 s until the unit is under pct %; mk_reached is the moment it is. dmg is small enough to cross one trigger
    at a time."""
    n = esc(name)
    cond = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end "
            "return UnitHealth('target')*100/UnitHealthMax('target') < %d" % (n, n, pct))
    return [mark(mk_before), until(cond, every=2, mx=40, mk=mk_reached, sayc=".damage %d" % dmg,
                                   c="FALLBACK: the HP step is a GM hit, every 2 s until under %d %%" % pct)]


# Adds whose spawn row lies under the floor (0.61 and 0.34 yd, past the 0.25 yd a teleport is held at): the hop names
# the row's x, y with z on the floor + 0.25 instead of `.go creature`.
ADD_HOP = {2583246: ".go xyz -237.445 2377.14 97.69 33", 2583002: ".go xyz -226.078 2369.39 97.69 33"}


def kill_adds(adds, mk):
    """adds: [(guid, name, entry)] -- one hop and one GM kill each. Returns (actions, checks); the hop back is the caller's."""
    acts = [mark(mk)]
    counts = {}
    for (guid, name, entry) in adds:
        acts += [say(ADD_HOP.get(guid, ".go creature %d" % guid),
                     "FALLBACK, setup: %s %d would reach One at the boss; a GM hit kills it" % (name, guid)),
                 w(4), pick_alive(name), w(0.5), say(".damage 50000"), w(2)]
        counts[entry] = counts.get(entry, 0) + 1
    checks = [E("hp- %d 0/" % entry, after=mk, within=40 + 8 * len(adds), mn=n, premise=True,
                quote="the %d unit(s) of entry %d beside the boss are dead (a GM hit each); otherwise the boss is not alone and the "
                      "card cannot judge" % (n, entry)) for entry, n in sorted(counts.items())]
    return acts, checks


def new_instance(tag, hop_cmd=None, hop_why="", seen=None, seen_within=25):
    """Out of the keep, unbound from outside, then (if hop_cmd) a new instance by the hop. Marks out<tag>, in<tag>.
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
    """`lab = false` is judged on the reply to a `.npc aiinfo` said right after the mark `ai` (a release build has no knob line). The
    module owns no creature, so the reply names no module: this is the precondition's proof, not a world proof."""
    return [gm_pick(name), w(1), mark("ai", "the `lab` precondition's window: no knob line may come (Shadowfang Keep has no knob boss)"),
            say(".npc aiinfo"), w(2), clear_target(), w(0.5)]


def setup_step(hop_cmd, hop_why, seen, adds=(), back=None, more_acts=(), more_checks=(), text=None, ai_name=None):
    """Setup, a control step: GM and god on, out, unbound, a new instance by the hop, the units that would reach One dead
    (`adds`), One out of combat. `back`: the hop that returns to the boss after the adds (default: the same hop)."""
    acts = [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: the fights are read, not survived"), w(1)]
    a, checks = new_instance("", hop_cmd, hop_why, seen)
    acts += a
    if adds:
        a2, c2 = kill_adds(adds, "kn")
        acts += a2 + [say(back or hop_cmd, "FALLBACK, setup: back at the boss"), w(6)]
        checks += c2
    acts += [say(".combatstop One", "FALLBACK, setup: what the hops pulled and did not kill lets go of One"), w(2),
             clear_target(), w(0.5)]
    acts += list(more_acts)
    if ai_name:
        acts += lab_proof(ai_name)
    checks += list(more_checks)
    return Step("Setup", text or "a new Shadowfang Keep instance at the boss; the units that would reach One die to GM hits", acts,
                checks, control=True)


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


def add(cid, group, title, steps, est, world, header=None, rows_note=None, lead="One", setup_reason=None):
    CARDS.append(Card(cid, group, title, steps, est, world, header, rows_note, lead, setup_reason))


CELL_SETUP_WHY = ("the Setup hops once into the keep and kills the six units of the cell block by one GM hit each (a hop per unit): they "
                  "stand between the keep's entry and the cells and would reach the lead at the lever and the prisoner; the prisoner's cell "
                  "and its lever are the subject")

ROWS_APPLIED = ("sfk-rows (trt d5d89140, d6 de753fce6) is applied on every world (230 2026-11-01: the rows on i3 and w1, the C++ "
                "restore on i1, i2 and w2): a red rows run beside a green C++ run is a defect of that package.")

# units that would reach One at each boss: (database guid, name, entry)
WHITESCALPS = [(3483, "Shadowfang Whitescalp", 3851), (18313, "Shadowfang Whitescalp", 3851), (3480, "Shadowfang Whitescalp", 3851)]
BLEAKS = [(13352, "Bleak Worg", 3861), (13353, "Bleak Worg", 3861), (3478, "Bleak Worg", 3861)]
CELLBLOCK = WHITESCALPS + BLEAKS


# ================================================================ sfk-prisoners (P1-P8)
LEVER_ASH = 34006  # opens Ashcrombe's cell (-249.2 2123.1), 3 yd from Rethilgore
LEVER_ADA = 32442  # opens Adamant's cell (-252.7 2114.2)
# Beside the levers: 1 yd north of each, on the cell block's floor (81.18, Rethilgore's) + 0.25, 1.7 yd from the lever.
# The rows (z 82.81) sit in the wall 1.6 yd over that floor, and at their x, y the floor data has faces 0.7-1.3 yd over
# the rows' z (and more 2 yd apart over those), so `.go object` to them left One under a face.
LEVER_ASH_HOP = ".go xyz -249.22 2124.1 81.43 33"
LEVER_ADA_HOP = ".go xyz -252.696 2115.22 81.43 33"
DOOR_HOP = ".go xyz -238 2152 91 33"  # beside the courtyard door: the follow loop's hop when the prisoner is 28 yd ahead
ASH = "Sorcerer Ashcrombe"
ADA = "Deathstalker Adamant"


def prisoners_steps():
    ear, ear_c = alliance_side(why="Ashcrombe (faction 12, Stormwind) is his side's prisoner and talks to him")
    setup = setup_step(".go creature 16242", "into the keep at Rethilgore, 3 yd from the lever of Ashcrombe's cell; the walk "
                                              "through the keep is not what this card tests", 3914, CELLBLOCK, ai_name="Rethilgore",
                       more_acts=[lua(EAR_LUA, "the player's ears for monster says and emotes, the follow loop, the gossip reader"),
                                  w(1), lua("return trtwatch()"), w(1)] + ear,
                       more_checks=ear_c,
                       text="a new instance beside Rethilgore; the six units of the cell block die to GM hits; the player's ears open")
    # --- before Rethilgore dies (GM on: Rethilgore stands 11 yd from the cell and would take One)
    a = [say(".go creature 16262", "FALLBACK, setup: One stands in the closed cell, the gossip is read before Rethilgore dies"),
         w(5), clear_target(), w(0.5)] + GM_OFF + [
         mark("g0m"), click(16262), w(2), lua("return sfkg('g0')"), w(1),
         lua("CloseGossip() return 'closed'"),
         say(".go creature 16261", "FALLBACK, a GM read of Adamant's gossip flag"), w(5), gm_pick(ADA), w(1),
         mark("n0"), say(".npc info"), w(2), clear_target(),
         say(".gm on"), w(1), say(".combatstop One", "FALLBACK, setup: if Rethilgore saw him through the wall"), w(2)]
    c = [E("g0 gossip=open", "lua", after="g0m", within=8, mn=1, premise=True,
           quote="the prisoner's gossip opens on a click; otherwise cannot judge"),
         F("unlock the courtyard", "lua", after="g0m", within=8,
           quote="P1: before Rethilgore dies the prisoner's gossip has no \"Please unlock the courtyard door.\" (condition 3704)"),
         E("npcFlags: 1.", "chat", after="n0", within=3, mn=1, premise=True,
           quote="Adamant has his gossip flag before anyone chose; otherwise P8 cannot be read")]
    before = Step("Before", "Rethilgore alive: the prisoner's gossip has no courtyard option (P1)", a, c)
    # --- Ashcrombe: Rethilgore dies, the lever, the gossip, the walk, the door
    a = [say(".go creature 16242", "FALLBACK, setup: Rethilgore dies to a GM hit (his own card is sfk-rethilgore)"), w(5)]
    a += kill("Rethilgore", 3914, "rk") + [w(2), mark("i2"), say(".debug instancedata 2"), w(2)]
    a += GM_OFF
    a += [say(LEVER_ASH_HOP, "FALLBACK, setup: beside the lever of Ashcrombe's cell, on the floor 1 yd from it"), w(4), clear_target(), w(0.5),
          mark("lv"), click_obj(LEVER_ASH), w(3),
          say(".go creature 16262", "FALLBACK, setup: into the opened cell, beside Ashcrombe (the click needs reach)"), w(5),
          clear_target(), w(1), mark("g1m"), click(16262), w(2), lua("return sfkg('g1')"), w(2),
          mark("ch"), lua("return sfkchoose('unlock the courtyard')"), w(1),
          gm_pick(ASH), w(1), mark("nf"), say(".npc info", "a GM read of his gossip flag after the choice (P3)"), w(2), clear_target(), w(0.5),
          until("return sfkfollow('%s', 'I have just the spell', '%s')" % (ASH, DOOR_HOP), every=1, mx=70, mk="pt",
                c="the player follows Ashcrombe; the hop is said only when he is more than 28 yd ahead"),
          w(1), mark("gb"), say(".gobject info 20835"), w(5.5),
          mark("ib"), say(".debug instancedata 1"), w(1.5),
          mark("gc"), say(".gobject info 20835"), w(4),
          w(1.5, "the shot at about +14 s: Ashcrombe despawns at +12"), shot_off("doorway"), w(1), mark("rm"),
          say(".go creature 16261", "FALLBACK, a GM read of Adamant's gossip flag after the choice (P8)"), w(5), gm_pick(ADA), w(1),
          mark("nf2"), say(".npc info"), w(2), clear_target()]
    c = [E("Instance data 2 = 3", "chat", after="i2", within=3, mn=1, premise=True,
           quote="Rethilgore is dead: slot 2 = 3, the option may show; otherwise cannot judge"),
         E("g1 gossip=open", "lua", after="g1m", within=8, mn=1, premise=True,
           quote="the prisoner's gossip opens in the opened cell; otherwise cannot judge"),
         E("unlock the courtyard", "lua", after="g1m", before="ch", mn=1,
           quote="P2: after Rethilgore's death the gossip shows \"Please unlock the courtyard door.\""),
         E("choice: ", "lua", after="ch", within=3, mn=1, premise=True,
           quote="the option was chosen; otherwise cannot judge"),
         E("Follow me and I'll open the courtyard door", "chat", after="ch", within=4, mn=1,
           quote="P3: Ashcrombe says 1331 at the choice"),
         E("npcFlags: 2.", "chat", after="nf", within=3, mn=1,
           quote="P3: the choice strips his gossip flag (1); his quest-giver flag (2) stays: npc_flags 3 -> 2"),
         E("move 3850", after="ch", before="pt", mn=1, quote="P4: his walk (creature_movement_special 3850) starts at the choice"),
         E("I have just the spell", "chat", after="ch", before="rm", mn=1, premise=True,
           quote="the walk reached the door; otherwise cannot judge"),
         E("start 6421 by 3850", after="ch", before="rm", mn=1, mx=1,
           quote="P5: at the door Ashcrombe casts Ashcrombe's Unlock (6421) once"),
         E("GO State: 1", "chat", after="gb", within=3, mn=1, premise=True,
           quote="the courtyard door is still shut one second after the arrival line; otherwise the opening cannot be read"),
         E("There it is! Wide open", "chat", after="pt", within=8, mn=1, quote="P6: Ashcrombe says 1334 when the door opens (+5 s)"),
         E("Instance data 1 = 3", "chat", after="ib", within=3, mn=1, quote="P6: the door opening writes slot 1 = 3"),
         E("GO State: 0", "chat", after="gc", within=3, mn=1,
           quote="P6: the courtyard door (20835) is open at about +8 s (it opens at +5, is removed at +11; D4: rows command 11 under "
                 "sfk-rows)"),
         E("vanishes", "chat", after="pt", within=15, mn=1, quote="P7: \"%s vanishes.\" (1343) at +11 s"),
         EYES("doorway", "P7: the doorway is empty at +14 s (the door removed, Ashcrombe gone)"),
         E("npcFlags: 0.", "chat", after="nf2", within=3, mn=1,
           quote="P8: the choice also strips the other prisoner's gossip flag (within 50 yd, priority 4)")]
    ashc = Step("Ashcrombe", "Rethilgore dies, the lever opens the cell, the gossip shows the courtyard option; Ashcrombe walks to the "
                             "door, casts, the door opens and he vanishes; Adamant's gossip flag goes too (P2-P8)", a, c)
    return finish(setup, [before, ashc])


add("sfk-prisoners", "_events", "Shadowfang Keep: Ashcrombe, the courtyard option, the walk and the courtyard door (P1-P8)",
    prisoners_steps(), 280, "both",
    header=["Ashcrombe, the Alliance prisoner (faction 12 Stormwind), played by One, the Human lead; Adamant, the Horde prisoner, is "
            "sfk-prisoners-adamant (Orko). One walks behind the prisoner (a follow loop); the hop "
            "beside the courtyard door is said only if he is more than 28 yd behind. "
            "The gossip choice is read by the client's own gossip frame (SelectGossipOption), not a GM line. "
            "P9 (the door already open by lever 32443) is not read: the lever stands behind the door (U, D4)."],
    rows_note=ROWS_APPLIED + " D4 (the door by RESET/OPEN/CLOSE, P6) and D6 (slot 1 saved) are what it changes here.",
    setup_reason=CELL_SETUP_WHY)


def adamant_steps():
    hs, hs_c = horde_side(", and Adamant is his side's prisoner")
    setup = setup_step(".go creature 16242", "into the keep at Rethilgore; the walk through the keep is not what this card tests", 3914,
                       CELLBLOCK, ai_name="Rethilgore",
                       more_acts=[lua(EAR_LUA, "the player's ears for monster says and emotes, the follow loop, the gossip reader"),
                                  w(1), lua("return trtwatch()"), w(1)] + hs,
                       more_checks=hs_c,
                       text="a new instance beside Rethilgore; the six units of the cell block die to GM hits; the player's ears open")
    a = [say(".go creature 16242", "FALLBACK, setup: Rethilgore dies to a GM hit (his own card is sfk-rethilgore)"), w(5)]
    a += kill("Rethilgore", 3914, "rkb") + [w(2)]
    a += GM_OFF
    a += [say(LEVER_ADA_HOP, "FALLBACK, setup: beside the lever of Adamant's cell, on the floor 1 yd from it"), w(4), clear_target(), w(0.5),
          click_obj(LEVER_ADA), w(3),
          say(".go creature 16261", "FALLBACK, setup: into the opened cell, beside Adamant"), w(5),
          clear_target(), w(1), mark("g3m"), click(16261), w(2), lua("return sfkg('g3')"), w(2),
          mark("chb"), lua("return sfkchoose('unlock the courtyard')"), w(1),
          until("return sfkfollow('%s', 'fumbles with the rusty lock', '%s')" % (ADA, DOOR_HOP), every=1, mx=70, mk="pt2",
                c="the player follows Adamant; the hop is said only when he is more than 28 yd ahead"),
          w(1), mark("gb2"), say(".gobject info 20835"), w(7.5, "the door opens at +6 s, is removed at +11 s: the read at about +9 s"),
          mark("gc2"), say(".gobject info 20835"), w(4),
          mark("rm2"),
          say(".go creature 16262", "FALLBACK, a GM read of Ashcrombe's gossip flag after the choice (P8)"), w(5), gm_pick(ASH), w(1),
          mark("nf3"), say(".npc info"), w(2), clear_target()]
    c = [
        E("g3 gossip=open", "lua", after="g3m", within=8, mn=1, premise=True, quote="Adamant's gossip opens; otherwise cannot judge"),
        E("choice: ", "lua", after="chb", within=3, mn=1, premise=True, quote="the option was chosen; otherwise cannot judge"),
        E("Free from this wretched cell at last!", "chat", after="chb", within=4, mn=1,
          quote="P3: Adamant says 1320 \"Free from this wretched cell at last! ...\" at the choice (Orcish, plain to an Orc)"),
        E("move 3849", after="chb", before="pt2", mn=1, quote="P4: his walk (creature_movement_special 3849) starts at the choice"),
        E("fumbles with the rusty lock", "chat", after="chb", before="rm2", mn=1, premise=True,
          quote="the walk reached the door (emote 1322); otherwise cannot judge"),
        E("GO State: 1", "chat", after="gb2", within=3, mn=1, premise=True,
          quote="the courtyard door is still shut one second after the arrival emote; otherwise the opening cannot be read"),
        E("There we go!", "chat", after="pt2", within=9, mn=1,
          quote="P6: Adamant says 1323 \"There we go!\" when the door opens (+6 s; Orcish, plain to an Orc)"),
        E("GO State: 0", "chat", after="gc2", within=3, mn=1,
          quote="P6: the courtyard door (20835) is open at about +9 s (it opens at +6, is removed at +11; D4: rows command 11 under "
                "sfk-rows)"),
        E("Good luck with Arugal.", "chat", after="pt2", within=13, mn=1,
          quote="P7: Adamant says 1324 \"Good luck with Arugal. ...\" at +10 s (Orcish, plain to an Orc)"),
        E("npcFlags: 2.", "chat", after="nf3", within=3, mn=1,
          quote="P8: the choice also strips the other prisoner's gossip flag (here Ashcrombe's: npc_flags 3 -> 2, the quest-giver "
                "flag stays)")]
    adam = Step("Adamant", "Rethilgore dies, the lever opens the cell, the gossip shows the courtyard option; Adamant walks to the "
                           "door, the door opens and he leaves; Ashcrombe's gossip flag goes too (P3-P8, Adamant)", a, c)
    return finish(setup, [adam])


add("sfk-prisoners-adamant", "_events", "Shadowfang Keep: Adamant, the courtyard option, the walk and the courtyard door (P3-P8)",
    adamant_steps(), 200, "both", lead="Orko",
    header=["Adamant (Deathstalker Adamant 3849, faction 68 Undercity), the Horde prisoner, played by Orko, the level 60 Orc Warrior "
            "(`[env] party = [\"Orko\"]`, Horde, alone: a Horde lead takes no bots). The faction is friendly to Orko: the gossip opens "
            "with no change of faction, and his Orcish lines are plain to an Orc. Orko walks behind the prisoner (a follow loop); the hop "
            "beside the courtyard door is said only if he is more than 28 yd behind. The gossip choice is read by the client's own "
            "gossip frame (SelectGossipOption), not a GM line."],
    rows_note=ROWS_APPLIED + " D4 (the door by RESET/OPEN/CLOSE, P6) and D6 (slot 1 saved) are what it changes here.",
    setup_reason=CELL_SETUP_WHY)


# ================================================================ sfk-rethilgore (RE1-RE4)
def rethilgore_steps():
    ATT = LINE_ATT % 3914
    ear, ear_c = alliance_side()
    setup = setup_step(".go creature 16242", "into the keep at Rethilgore; the walk through the keep is not what any card tests",
                       3914, CELLBLOCK, ai_name="Rethilgore", more_acts=ear, more_checks=ear_c,
                       text="a new instance at Rethilgore; the six units of the cell block die to GM hits; One's side is "
                            "read (Adamant's Orcish line is read in its garbled form)")
    a = GM_OFF + pull("Rethilgore", 3914, "p", "s1") + [
        w(1), mark("i1"), say(".debug instancedata 2", "a GM read of the instance slot"), w(2),
        w(13, "the Soul Drain window: first cast 1-14 s after the aggro")]
    a += kill("Rethilgore", 3914, "d") + [
        w(1), mark("i3"), say(".debug instancedata 2"), w(2), w(6), shot_off("cells")]
    chk = [
        E(ATT, after="s1", within=10, mn=1, premise=True, quote="Rethilgore fights One (the pull); otherwise cannot judge"),
        E("Instance data 2 = 1", "chat", after="i1", within=3, mn=1,
          quote="RE1: his aggro writes slot 2 = 1 (EventAI 391402 -> SetData; rows: the generic store)"),
        E("start 7295 by 3914", after="s1", anchor=ATT, within=16, mn=1,
          quote="RE2: Soul Drain (7295) on the victim, first cast 1-14 s after the aggro (list 39140)"),
        E("hp- 3914 0/", after="d", within=10, mn=1, premise=True, quote="Rethilgore dies to the GM hit"),
        E("Instance data 2 = 3", "chat", after="i3", within=3, mn=1, quote="RE3: his death writes slot 2 = 3 (391403)"),
        E(adamant_says(1328), "chat", after="d", within=4, mn=1,
          quote="RE4: Deathstalker Adamant says 1328 \"About time someone killed the wretch.\" at once (Orcish, the garbled form)"),
        E("For once I agree with you", "chat", after="d", within=9, mn=1,
          quote="RE4: Sorcerer Ashcrombe answers 4 s later (1329)"),
        EYES("cells", "RE4: Rethilgore's corpse in the cell block"),
    ]
    st = Step("Fight", "pull Rethilgore: slot 2 = 1, Soul Drain; the kill: slot 2 = 3 and the two prisoners' lines (RE1-RE4)", a, chk)
    return finish(setup, [st])


add("sfk-rethilgore", "Rethilgore", "Shadowfang Keep: Rethilgore, Soul Drain, the slot and the prisoners' lines (RE1-RE4)",
    rethilgore_steps(), 100, "both",
    header=["RE5 (the evade writes 2) is not read: a card cannot leash a boss (SHEET.md class U)."], rows_note=ROWS_APPLIED +
    " D6 (the slot rows, slot 2 saved on DONE) is what it changes here.")


# ================================================================ sfk-intro (IN1-IN8)
def intro_steps():
    a, c = new_instance("")
    setup = Step("Setup", "out of the keep, unbound from outside; the next entry is a new instance whose grid load starts the intro",
                 [mark("s0"), say(".gm on"), w(1), say(".god on", "One cannot die: nothing here is survived"), w(1)] + a +
                 [lua(EAR_LUA, "the player's ears"), w(1), lua("return trtwatch()"), w(1)], c, control=True)
    a = [mark("ht"), say(".go creature 16260", "FALLBACK, setup: into the keep at Deathstalker Vincent, 3.4 yd from the invisible intro "
                                              "Arugal: the grid load starts the intro"),
         until("return IsInInstance()", every=1, mx=30, mk="inn", c="the loading screen is over"), w(2),
         mark("d5"), say(".debug instancedata 5", "a GM read of the instance slot"), w(2),
         until("return trtheard('If you will not serve my Master')", every=1, mx=30,
               c="the player's ear: IN5 at +13 s, the laugh comes 4 s later (a miss goes on, it does not stop the card)"),
         lua("TargetByName('Arugal', true) return 'target='..tostring(UnitName('target'))", "the camera on the intro Arugal"),
         A({"face": "target"}), w(2.5), shot("laugh"),
         until("return trtheard('Your moldering remains')", every=1, mx=12, c="the player's ear: IN7 at +20 s, Vincent lies down"),
         lua("TargetByName('Deathstalker Vincent', true) return 'target='..tostring(UnitName('target'))", "the camera on Vincent"),
         A({"face": "target"}), w(1.5), shot("vincent"), w(8, "IN8, the portal at +25 s")] + lab_proof("Deathstalker Vincent")
    # the windows count from the wire's first sight of the intro Arugal (One is GM: an invisible unit is sent to him), which
    # is the grid load that starts the intro; a sight that never came makes each clause "cannot judge", never red
    chk = [
        E("seen 10000 hp", after="ht", within=30, mn=1, premise=True,
          quote="the wire sees the intro Arugal (10000) after the hop: the intro's start, the clauses' anchor; otherwise cannot judge"),
        E("Instance data 5 = 3", "chat", after="d5", within=3, mn=1,
          quote="IN1: the intro writes slot 5 = 3 at its start (generic 10000 command 37 -> SetData; rows: the generic store)"),
        E("I have changed my mind loyal servants", "chat", after="ht", anchor="seen 10000 hp", within=6, mn=1,
          quote="IN2: Arugal says 1456 at +3 s (the first line may fall into the loading screen: SHEET 7)"),
        E("10418 by 10000", any_=["spell 10418 by 10000"], after="ht", anchor="seen 10000 hp", within=7, mn=1,
          quote="IN3: he casts 10418 at +4 s"),
        E("You and your pathetic ilk", "chat", after="ht", anchor="seen 10000 hp", within=11, mn=1,
          quote="IN4: Arugal says 5680 at +8 s"),
        E("If you will not serve my Master", "chat", after="ht", anchor="seen 10000 hp", within=16, mn=1,
          quote="IN5: Arugal says 5681 at +13 s"),
        EYES("laugh", "IN6: Arugal laughs at +17 s (emote 11; the shot 3 s after IN5)"),
        E("Your moldering remains will serve ME", "chat", after="ht", anchor="seen 10000 hp", within=23, mn=1,
          quote="IN7: Arugal says 5682 at +20 s, as Vincent lies down dead"),
        EYES("vincent", "IN7: Vincent lies dead after the line"),
        E("6700 by 10000", any_=["spell 6700 by 10000"], after="ht", anchor="seen 10000 hp", within=28, mn=1,
          quote="IN8: the Dimensional Portal 6700 at +25 s"),
    ]
    st = Step("Intro", "the intro runs from the entry: slot 5 = 3, the six lines and the portal in 25 s (IN1-IN8)", a, chk)
    return finish(setup, [st])


add("sfk-intro", "_events", "Shadowfang Keep: Arugal's intro, the slot, the lines and the portal (IN1-IN8)",
    intro_steps(), 90, "both",
    header=["The intro starts as One enters (the grid load spawns the invisible Arugal): the first line at +3 s may fall into the "
            "loading screen and never reach One's chat log (SHEET.md 7). The windows count from the wire's first sight of the intro "
            "Arugal (the grid load that starts the intro; One is GM, so the invisible unit is sent to him). Vincent's own EventAI and "
            "the intro after a load (sfk-reload) are not read here."],
    rows_note=ROWS_APPLIED + " D5 (the intro Arugal hidden, Vincent dead at creation) and D6 (slot 5 saved on DONE) are what it changes here.")


# ================================================================ sfk-fenrus (FE1-FE8, FE10)
VW = "Arugal's Voidwalker"
VOID_SOUTH = ".go xyz -147.1 2163.2 129.1 33"  # the south voidwalker's point (9536), 12.7-17.8 yd from the other three
VOID_NORTH = ".go xyz -148.9 2180.9 129.3 33"  # the north one's point, 17.8 yd from the south one
# One tick of the second pick: an unhurt living voidwalker selected is pulled by a 1-HP spell-form GM hit (or counted, if it
# fights One already: the assistance call); else the next pick, by name first, then the player's tab (TargetByName takes the
# nearest, which may be the wounded one). Round 2: on w2 no other voidwalker was in combat, the wounded one's own casts were all
# `no targets` and FE8 read red; on w1 the assistance call (CreatureFamilyAssistanceRadius 10 yd, delay 1.5 s) had brought one.
SECOND_VW = ("local n = '%s' "
             "if UnitName('target') == n and not UnitIsDead('target') and UnitHealth('target') >= UnitHealthMax('target') then "
             "if UnitIsUnit('targettarget', 'player') then trtVY = 'second=assist' return true end "
             "SendChatMessage('%s', 'SAY') trtVY = 'second=pulled' return true end "
             "if trtVT then TargetNearestEnemy() else trtVT = 1 TargetByName(n, true) end return false" % (esc(VW), GM_HIT % 1))
# The four kills, one at each point (round 3, SHEET 9.5). Which voidwalkers join One's fight is a roll of their wander against
# the 10 yd assistance radius, not C++ vs rows: on i1 and w2 the west one never joined, stood 10-12 yd off out of the camera's
# view, and the old pick at One's feet took a corpse (TargetByName) and then an on-screen Lupine Horror 29 yd off on the floor
# below (the tab ranks on-screen units first), whose GM hit stopped the run. Now `.gm on` lets all of them go home first, and
# each kill picks the nearest from its own point, where it is the nearest unit of the name (the corpses lie 10+ yd off).
VOID_WEST = ".go xyz -155.4 2172.8 129.0 33"  # the west one's point, 10.4 yd from the north one, 12.7 from the south one
VOID_EAST = ".go xyz -140.2 2175.3 129.0 33"  # the east one's point, 10.3 yd from the north one
VOID_POINTS = [("south", VOID_SOUTH), ("west", VOID_WEST), ("north", VOID_NORTH), ("east", VOID_EAST)]


def kill_vw(i):
    """The GM kill only on a living voidwalker selected: a failed pick says so in lua.log and hits nothing else (round 3)."""
    return lua("local n = '%s' if UnitName('target') == n and not UnitIsDead('target') then SendChatMessage('%s', 'SAY') "
               "return 'v%d=hit' end return 'v%d=no voidwalker: '..tostring(UnitName('target'))" % (esc(VW), GM_HIT % 30000, i, i),
               "FALLBACK: a GM hit kills the voidwalker (the spell form: One does not start to swing), sent only if the pick "
               "holds a living one")


def fenrus_steps():
    ATT = LINE_ATT % 4274
    sons = [(16245, "Son of Arugal", 2529), (18710, "Son of Arugal", 2529)]
    setup = setup_step(".go creature 18714", "into the keep at Fenrus", 4274, sons, ai_name="Fenrus the Devourer")
    a = GM_OFF + pull("Fenrus the Devourer", 4274, "p", "s1") + [w(1), mark("i3a"), say(".debug instancedata 3", "a GM read"), w(2), w(8)]
    c = [E(ATT, after="s1", within=10, mn=1, premise=True, quote="Fenrus fights One (the pull); otherwise cannot judge"),
         E("Instance data 3 = 1", "chat", after="i3a", within=3, mn=1, quote="FE1: his aggro writes slot 3 = 1 (427402 -> SetData)"),
         E("start 7125 by 4274", after="s1", anchor=ATT, within=9, mn=1,
           quote="FE2: Toxic Saliva (7125), first cast 2-7 s after the aggro (list 42740)")]
    fight = Step("Fight", "pull Fenrus: slot 3 = 1 and Toxic Saliva (FE1, FE2)", a, c)
    a = kill("Fenrus the Devourer", 4274, "d") + [
        w(1), mark("i3b"), say(".debug instancedata 3"), w(1.5), mark("at"),
        lua("TargetByName('Archmage Arugal', true) if UnitName('target') ~= 'Archmage Arugal' then return 'arugal=none' end "
            "if UnitCanAttack('player', 'target') then return 'arugal=attackable' end return 'arugal=not'"),
        w(1), A({"face": "target"}), w(2), shot("focus"), clear_target(), w(1)]
    c = [E("hp- 4274 0/", after="d", within=10, mn=1, premise=True, quote="Fenrus dies to the GM hit"),
         E("Instance data 3 = 3", "chat", after="i3b", within=3, mn=1, quote="FE3: his death writes slot 3 = 3 (427403)"),
         E("Who dares interfere with the Sons of Arugal", "chat", after="d", within=5, mn=1,
           quote="FE4: Archmage Arugal yells 1435 above the gate"),
         E("seen 4275", after="d", within=5, mn=1, quote="FE4: Archmage Arugal appears (427403 command 10)"),
         E("arugal=not", "lua", after="at", within=3, mn=1, quote="FE5: he cannot be attacked (unit flags 898)"),
         E("6422 by 4275", any_=["spell 6422 by 4275"], after="d", within=6, mn=1, quote="FE6: Teleport (6422) at +2 s"),
         EYES("focus", "FE6: Arugal's Focus (32447) is lit at +8 s"),
         E("seen 4627", after="d", within=20, mn=4,
           quote="FE7: four Arugal's Voidwalkers appear at +14 s (generic 9536); read in this step, which holds to d+20 (round "
                 "2: from the next step the window was cut at this step's end)")]
    arug = Step("Arugal", "Fenrus dies: slot 3 = 3, Archmage Arugal above the gate, unattackable, teleporting away (FE3-FE6)", a, c)
    a = [lua("trtVT = nil trtVY = nil return 'second: reset'"),
         say(VOID_SOUTH, "FALLBACK, setup: One stands at the south voidwalker's point; the four wander and do not take a "
                         "level-60 One, their points are 10.3-17.8 yd apart"), w(2),
         pick_alive(VW), w(0.5), mark("h0"),
         say(GM_HIT % 300, "FALLBACK: a voidwalker missing 300 HP (774/832 HP): another heals it with Dark Offering. The spell "
                           "form of the hit: the plain `.damage` starts One's auto-attack, which killed the wounded one in round 1 "
                           "and left the four kills below one short"), w(0.5),
         say(VOID_NORTH, "FALLBACK, setup: 18 yd north, at another voidwalker's point: the wounded one runs after One, so the "
                         "nearest voidwalker here is an unhurt one"), w(0.5),
         until(SECOND_VW, every=0.5, mx=30, mk="h",
               c="FALLBACK: a second voidwalker fights One -- the nearest unhurt one (TargetByName, then the player's tab) is "
                 "pulled by a 1-HP spell-form GM hit, unless the assistance call already brought it; Dark Offering is an "
                 "in-combat event (EVENT_T_FRIENDLY_HP: the healer and the wounded both in combat, 10 yd)"),
         mark("hy"), lua("return tostring(trtVY or 'second=none')"), w(8),
         say(".gm on", "FALLBACK, setup: the voidwalkers let go of One and go back to their four points, so each kill below "
                       "finds its own at its point (round 3: the one that never joined stood out of the tab's view)"), w(8)]
    for i, (where, go) in enumerate(VOID_POINTS, 1):
        a += [say(go, "FALLBACK, setup: One at the %s voidwalker's point; it is the nearest of the name there" % where), w(1),
              pick_alive(VW), w(0.5), A({"face": "target"}), mark("v%d" % i), kill_vw(i),
              wait_for("wire", "hp- 4627 0/", 8, after="v%d" % i), w(2)]
        if i in (3, 4):
            a += [mark("g%d" % i), say(".gobject info 33785"), w(2.5)]
        if i == 3:
            a += [mark("gp"), say(".gps"), w(1.5)]
    c = [E("second=pulled", "lua", any_=["second=assist"], after="hy", within=3, mn=1, premise=True,
           quote="a second, unhurt voidwalker fights One beside the wounded one; otherwise no voidwalker can heal and FE8 "
                 "cannot be judged"),
         E("7154 by 4627 hit on 4627", after="h0", within=16, mn=1,
           quote="FE8: another voidwalker heals the wounded one with Dark Offering (7154; instant: the wire has its hit, no "
                 "start line). From the wound on: the assistance call (10 yd, 1.5 s) may bring the healer before the pull. The "
                 "wounded one's own casts log `no targets` (7154 cannot target self, attributesEx 0x80000) and do not count"),
         E("GO State: 1", "chat", after="g3", before="g4", mn=1,
           quote="FE10: the Sorcerer's Gate (33785) is still shut after the third death"),
         E("GO State: 0", "chat", after="g4", within=4, mn=1,
           quote="FE10: it is open after the fourth (D2: rows count in slot 7, command 11 at 4, under sfk-rows)")]
    voids = Step("Voidwalkers", "the four voidwalkers: a heal on the wounded one; then each killed at its own "
                                "point, the Sorcerer's Gate opens on the fourth death (FE7, FE8, FE10)", a, c)
    return finish(setup, [fight, arug, voids])


add("sfk-fenrus", "Fenrus", "Shadowfang Keep: Fenrus, Arugal's appearance, the voidwalkers and the Sorcerer's Gate (FE1-FE8, FE10)",
    fenrus_steps(), 190, "both",
    header=["FE9 (slot 6) and FE11 (the count after the fourth) are not read: no behaviour keys off them / a fifth voidwalker "
            "does not exist (SHEET.md class U, D1-D3)."],
    rows_note=ROWS_APPLIED + " D2 (the count in slot 7, the 4th death opens the gate, the count back to 0) and D4 (the gate by "
                         "OPEN) are what it changes here.")


# ================================================================ sfk-nandos (NA1-NA8)
WOLVES = [(16238, "Lupine Horror", 3863), (16239, "Bleak Worg", 3861), (16240, "Slavering Worg", 3862),
          (16241, "Wolfguard Worg", 5058)]


def nandos_steps():
    ATT = LINE_ATT % 3927
    setup = setup_step(".go creature 16237", "into the keep at Wolf Master Nandos", 3927, [(16245, "Son of Arugal", 2529)], ai_name="Wolf Master Nandos",
                       more_acts=[mark("d0"), say(".gobject info 33241", "a GM read: Arugal's Door is shut"), w(2)],
                       more_checks=[E("GO State: 1", "chat", after="d0", within=3, mn=1, premise=True,
                                      quote="Arugal's Door (33241) is shut before the fight; otherwise cannot judge")])
    a = []
    c = []
    for i, (guid, name, entry) in enumerate(WOLVES, 1):
        a += [say(".go creature %d" % guid, "FALLBACK, setup: beside the wolf (GM on: Nandos does not take One)"), w(4),
              pick_alive(name), w(0.5), mark("w%d" % i), say(".damage 30000"),
              wait_for("wire", "hp- %d 0/" % entry, 8, after="w%d" % i), w(1.5)]
        c.append(E("hp- %d 0/" % entry, after="w%d" % i, within=10, mn=1, premise=True, quote="the %s dies to the GM hit" % name))
        if i == 3:
            a += [mark("gp"), say(".gps", "FALLBACK: a chat line inside the NA6 window"), w(2)]
    a += [w(7, "Nandos yells and runs")]
    c += [F("destroyed my pack", "chat", after="w3", before="w4",
            quote="NA6: no yell after three of the four wolves (the phase is 3)"),
          E("destroyed my pack", "chat", after="w4", within=7, mn=1, quote="NA5: after the fourth he yells 2086"),
          E("move 3927 run", after="w4", within=9, mn=1, quote="NA5: he runs to (-171.0 2182.2 151.9)")]
    pack = Step("Pack", "the four wolves die one by one (GM on): no yell after three, the yell and the run after the fourth (NA5, NA6)", a, c)
    a = [say(".go xyz -171 2182.2 151.9 33", "FALLBACK, setup: his run's end"), w(6)] + GM_OFF
    a += pull("Wolf Master Nandos", 3927, "p", "s2") + [w(1), mark("i4a"), say(".debug instancedata 4", "a GM read"), w(2)]
    a += hp_to("Wolf Master Nandos", 75, "b75", "h75", 300) + [w(6)]
    a += hp_to("Wolf Master Nandos", 50, "b50", "h50", 300) + [w(6)]
    a += hp_to("Wolf Master Nandos", 25, "b25", "h25", 300) + [w(6), mark("fe")]
    c = [E(ATT, after="s2", within=10, mn=1, premise=True, quote="Nandos fights One (the pull); otherwise cannot judge"),
         E("Instance data 4 = 1", "chat", after="i4a", within=3, mn=1, quote="NA1: his aggro writes slot 4 = 1 (392704)"),
         F("start 7487 by 3927", before="b75", quote="NA2: no call before 75 %"),
         E("start 7487 by 3927", after="b75", before="b50", mn=1, quote="NA2: Call Bleak Worg (7487) under 75 % (392701)"),
         F("start 7488 by 3927", before="b50", quote="NA3: no Slavering call before 50 %"),
         E("start 7488 by 3927", after="b50", before="b25", mn=1, quote="NA3: Call Slavering Worg (7488) under 50 % (392702)"),
         F("start 7489 by 3927", before="b25", quote="NA4: no Lupine call before 25 %"),
         E("start 7489 by 3927", after="b25", before="fe", mn=1, quote="NA4: Call Lupine Horror (7489) under 25 % (392703)")]
    fight = Step("Fight", "pull Nandos at the end of his run: slot 4 = 1, then a call at each of 75, 50 and 25 % (NA1-NA4)", a, c)
    a = [mark("d1"), say(".gobject info 33241", "a GM read: Arugal's Door before the death"), w(2)]
    a += kill("Wolf Master Nandos", 3927, "nd") + [w(1), mark("i4b"), say(".debug instancedata 4"), w(1.5),
                                                 mark("g5"), say(".gobject info 33241"), w(4), mark("g8"),
                                                 say(".gobject info 33241"), w(2), shot_off("door")]
    c = [E("GO State: 1", "chat", after="d1", within=3, mn=1, premise=True, quote="the door is shut before the death; otherwise cannot judge"),
         E("hp- 3927 0/", after="nd", within=10, mn=1, premise=True, quote="Nandos dies to the GM hit"),
         E("Instance data 4 = 3", "chat", after="i4b", within=3, mn=1, quote="NA7: his death writes slot 4 = 3 (392705)"),
         E("GO State: 0", "chat", after="g5", before="g8", mn=1,
           quote="NA8: Arugal's Door (33241) is open at +3 s (D4: rows command 11 under sfk-rows)"),
         E("GO State: 0", "chat", after="g8", within=3, mn=1, quote="NA8: and still open at +8 s (the door never closes again)"),
         EYES("door", "NA8: Arugal's Door stands open"),
         FERR("nd", "NA8: a console error from the death on (the door command)")]
    door = Step("Door", "the kill: slot 4 = 3 and Arugal's Door open (NA7, NA8)", a, c)
    return finish(setup, [pack, fight, door])


add("sfk-nandos", "Nandos", "Shadowfang Keep: Wolf Master Nandos, his pack, the calls and Arugal's Door (NA1-NA8)",
    nandos_steps(), 220, "both",
    header=["NA9 (the evade) and NA10 (the door already open by lever 32480) are not read (SHEET.md class U)."],
    rows_note=ROWS_APPLIED + " D4 (the door by RESET/OPEN/CLOSE, NA8) and D6 (slot 4 saved on DONE) are what it changes here.")


# ================================================================ sfk-reload (L1-L6)
RELOAD_UNLOAD_DELAY_MS = 20000  # the most `Instance.UnloadDelay` may be on the world for this card
RELOAD_WAIT = 30  # s outside the instance: RELOAD_UNLOAD_DELAY_MS plus 10 s for the map tick and the unload itself
EXIT_AT = (-230.95, 2105.06)  # areatrigger 194's centre, map 33 (the exit)
ENTRY_AT = (-229.49, 1576.35)  # areatrigger 145's centre, map 0 (the entrance)
RELOAD_CONF = ("NEEDS `Instance.UnloadDelay <= %d` in the world's mangosd.conf (release default 1800000; i2 and i3 have 20000, "
               "i1, w1, w2 and s1 do not): a lab conf value set by the lab, never in a release conf. One leaves the bound instance, "
               "waits %d s outside and enters again; the empty map has unloaded and the entry builds a new map from the save. No "
               "lab build is needed. L4 (the intro Arugal hidden after the load) is not read: his spawn flag 64 hides him from a non-GM One on every map, so no world can fail it (SHEET 9). If the map did not unload, the load marker (a summoned Rabbit, never saved) is still there "
               "and the control step makes the card \"cannot judge: Instance.UnloadDelay too long on this world\", never red."
               % (RELOAD_UNLOAD_DELAY_MS, RELOAD_WAIT))


def reload_steps():
    a, c = new_instance("", ".go creature 16260", "into the keep at Vincent: the intro runs (slot 5 = 3)", None)
    setup = Step("Setup", "a new instance; the intro runs to its end (slot 5 = 3); the courtyard door, the Sorcerer's Gate and Arugal's "
                          "Door are set done by GM state; a Rabbit marks the map", [mark("s0"), say(".gm on"), w(1), say(".god on"), w(1)] + a + [
        w(RELOAD_WAIT, "the intro: Arugal's lines, Vincent lies down (slot 5 = 3 at its start, saved on DONE)"),
        mark("d5"), say(".debug instancedata 5"), w(2),
        mark("a1"), say(".debug instancedata 1 3", "FALLBACK, setup: the three doors' events have their own cards; the C++ opens the "
                                                    "courtyard door and Arugal's Door live, which the load marker separates from the load"), w(2),
        mark("a3"), say(".debug instancedata 3 3"), w(2),
        mark("a4"), say(".debug instancedata 4 3"), w(2),
        mark("mk"), say(".npc summon 721", "FALLBACK, setup: a Rabbit (entry 721, no spawn on map 33) as the load marker: a summon is "
                                           "not saved"), w(3),
        lua("TargetByName('Rabbit', true) local r = UnitName('target') ClearTarget() if r == 'Rabbit' then return 'marker=present' end "
            "return 'marker=none'"), w(1)] + lab_proof("Deathstalker Vincent"),
        c + [E("Instance data 5 = 3", "chat", after="d5", within=3, mn=1, premise=True,
               quote="the intro wrote slot 5 = 3; otherwise cannot judge"),
             E("Instance data 1 set to 3", "chat", after="a1", within=3, mn=1, premise=True, quote="the GM state took; otherwise cannot judge"),
             E("Instance data 3 set to 3", "chat", after="a3", within=3, mn=1, premise=True, quote="the GM state took; otherwise cannot judge"),
             E("Instance data 4 set to 3", "chat", after="a4", within=3, mn=1, premise=True, quote="the GM state took; otherwise cannot judge"),
             E("marker=present", "lua", after="mk", within=8, mn=1, premise=True,
               quote="the Rabbit stands before the unload; otherwise cannot judge")],
        control=True)
    out = Step("Out", "One walks out through the exit, still bound, and waits outside while the empty map unloads", [
        say(ENTRANCE, "FALLBACK, setup: beside the exit inside the same instance; the way out is a player's")] + [w(4)] + GM_OFF + [
        walk_to(*EXIT_AT, c="a player's walk into areatrigger 194 (the exit): out to map 0, still bound"),
        until("return not IsInInstance()", every=1, mx=20, mk="out2"),
        until("return not IsInInstance()", every=8, mx=3, sayc=OUTSIDE,
              c="FALLBACK, setup: a GM port out, said only if the walk did not take One through the exit"),
        w(RELOAD_WAIT, "outside, the instance empty: Instance.UnloadDelay (<= %d ms on this world) runs out and the map unloads"
          % RELOAD_UNLOAD_DELAY_MS)], [])
    inn = Step("In", "One walks back in through the entrance: a new map loads the save", [
        mark("re0"), walk_to(*ENTRY_AT, c="a player's walk into areatrigger 145 (the entrance): back into the bound instance"),
        until("return IsInInstance()", every=1, mx=20, mk="re"),
        until("return IsInInstance()", every=8, mx=3, sayc=ENTRANCE,
              c="FALLBACK, setup: a GM port in, said only if the walk did not take One through the entrance"),
        lua("if IsInInstance() then return 'sfk-reload: inside' end return 'sfk-reload: outside'", "where One is: the control step reads it"),
        w(20), mark("gp"), say(".gps", "FALLBACK: a chat line inside the L6 window"), w(3), mark("ge")],
        [F("I have changed my mind", "chat", after="re", before="ge",
           quote="L6: slot 5 = 3, so no intro again (condition 3705): no Arugal line after the re-entry")])
    a = [say(".go creature 16260", "FALLBACK, a GM read at Vincent's spot, the intro spot"), w(8),
         lua("TargetByName('Deathstalker Vincent', true) return 'target='..tostring(UnitName('target'))"), A({"face": "target"}), w(0.5),
         shot("vincent"), clear_target(), w(0.5),
         mark("g1"), say(".gobject info 20835"), w(2), mark("g3"), say(".gobject info 33785"), w(2),
         mark("g4"), say(".gobject info 33241"), w(2.5)]
    c = [EYES("vincent", "L5: Vincent lies dead after the load"),
         E("GO State: 0", "chat", after="g1", before="g3", mn=1, quote="L1: slot 1 = 3, the Courtyard Door spawns open"),
         E("GO State: 0", "chat", after="g3", before="g4", mn=1, quote="L2: slot 3 = 3, the Sorcerer's Gate spawns open"),
         E("GO State: 0", "chat", after="g4", within=3, mn=1, quote="L3: slot 4 = 3, Arugal's Door spawns open")]
    doors = Step("Doors", "after the load: Vincent lies dead, the three doors are open (L1-L3, L5)", a, c)
    ctl = Step("The load (control)", "the map One entered after the wait is a new one, built from the save (the Rabbit marker is gone); "
                                     "otherwise Instance.UnloadDelay is too long on this world and the card cannot judge", [
        mark("sc"), say(".go creature 16260", "FALLBACK: back to the marker's spot"), w(6),
        lua("TargetByName('Rabbit', true) local r = UnitName('target') ClearTarget() if r == 'Rabbit' then return 'marker=present' end "
            "return 'marker=none'"), w(1)], [
        state(E("sfk-reload: inside", "lua", after="re0", within=120, mn=1,
                quote="One is back inside the bound instance after the walk into the entrance (or its marked GM port); "
                      "otherwise nothing after the load was read and the card cannot judge")),
        state(E("marker=none", "lua", after="sc", within=10, mn=1,
                quote="the Rabbit is gone: the map One entered is a new one, built from the save. Still there: the map did not "
                      "unload in the %d s outside, Instance.UnloadDelay too long on this world (the card needs <= %d ms); the card "
                      "cannot judge" % (RELOAD_WAIT, RELOAD_UNLOAD_DELAY_MS)))], control=True)
    return finish(setup, [out, inn, doors]) + [ctl]


add("sfk-reload", "_events", "Shadowfang Keep: the state after a load, the three doors, Vincent and no second intro (L1-L3, L5, L6)",
    reload_steps(), 170, "both",
    header=[RELOAD_CONF, "Runs on i2 and i3 only (Instance.UnloadDelay 20000). L7 (IN_PROGRESS after a load) is not read: nothing "
           "keys off it (SHEET.md class U, D6)."],
    rows_note=ROWS_APPLIED + " D4 (the doors spawn open by the slot), D5 (the intro Arugal hidden at the load, Vincent dead) and D6 "
                         "(the slot rows: 1-5 saved on DONE) are exactly what it changes here.")


# ================================================================ sfk-arugal (AR1, AR3, AR6-AR8)
def arugal_steps():
    ATT = LINE_ATT % 4275
    NM = "Archmage Arugal"
    setup = setup_step(".go creature 16255", "into the keep at Archmage Arugal", 4275, [(18691, "Son of Arugal", 2529)], ai_name=NM)
    # One step from the pull to the kill: the AR7/AR8 windows run from the aggro and a step owns the windows of its marks
    # (round 1: split into Range and Melee they were cut at the Range step's end, `cannot judge` on i1 and i3)
    hop = ".go creature 16255"
    a = [say(".go xyz -91.8 2152.4 155.8 33", "FALLBACK, setup: 15 yd from Arugal, out of melee")] + [w(5)] + GM_OFF
    a += pull(NM, 4275, "p", "s1") + [w(12)]
    a += [mark("m"), say(hop, "FALLBACK: beside Arugal (2 yd); re-said after each Shadow Port, he teleports"), w(1),
          A({"melee": True}, "the player holds melee on him for the Void Bolt read"), mark("m1"), w(9), mark("m9"),
          A({"melee": False}, "the hold ends before the first Shadow Port (round 1, i3: its step back took One off the ledge, "
                              "out of Thundershock's reach); One stands where the hop puts him from here"), w(5),
          say(hop, "FALLBACK: beside him after Shadow Port 7586 (pull +22 s)"), w(10),
          say(hop, "FALLBACK: beside him after Shadow Port 7587 (pull +34 s)"), w(13),
          say(hop, "FALLBACK: beside him after Shadow Port 7136 (pull +48 s)"), w(16, "Thundershock's fourth try at pull +60 s")]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="Arugal fights One (the pull); otherwise cannot judge"),
         E("You, too, shall serve!", "chat", after="s1", anchor=ATT, within=4, mn=1, quote="AR1: Arugal yells 6115 at the aggro"),
         E("start 7588 by 4275", after="s1", anchor=ATT, plus=1, within=11, mn=3,
           quote="AR3: Void Bolt (7588) back to back while One is out of melee (event every 1 s; its 3 s cast caps it at one "
                 "start per 3 s: three or more in 11 s)"),
         E("start 7588 by 4275", after="m1", before="m9", mn=1, mx=2,
           quote="AR3: in melee Void Bolt every 5-7 s: one or two in the first 9 s of melee (out of melee it would be three)"),
         E("start 7803 by 4275", after="m", within=54, mn=1,
           quote="AR6: Thundershock (7803) with One beside him: tried every 15 s from pull +15 s at 80 % (a failed roll waits the "
                 "next 15 s); the window holds the tries at about +15, +30, +45 and +60 s with One hopped back after each port: "
                 "all of the first three missing is 0.8 %"),
         E("start 7586 by 4275", after="s1", anchor=ATT, plus=20, within=6, mn=1, quote="AR7: Shadow Port (7586) at 22 s"),
         E("start 7587 by 4275", after="s1", anchor=ATT, plus=32, within=6, mn=1, quote="AR7: Shadow Port (7587) at 34 s"),
         E("aura+ 4275 7587", after="s1", anchor="start 7587 by 4275", within=2, mn=1,
           quote="AR8: 7587's root lands (aura+ on him) within 2 s of its start; green only after the sfk-rows-2 base update "
                 "(427507 / 427511, trt 70074877), red before it on every world"),
         E("spell 7586 by 4275", after="s1", anchor="start 7587 by 4275", plus=9, within=4, mn=1,
           quote="AR8: the root ends after 10 s and the every-5-s check (427508) casts 7586 (triggered: no start line, so the go "
                 "line is read) in s+9..s+13; green only after the sfk-rows-2 base update (427507 / 427511, trt 70074877)"),
         F("spell 7586 by 4275", after="s1", anchor="start 7587 by 4275", within=9,
           quote="AR8: no 7586 in s..s+9 (before sfk-rows-2 427508 replaced 7587 at once, in the same pass; base data, every world)")]
    fight = Step("Fight", "One 15 yd off, then beside him: the aggro yell, Void Bolt out of and in melee, Thundershock, "
                          "the three Shadow Ports and the port after 7587 (AR1, AR3, AR6-AR8)", a, c)
    a = kill(NM, 4275, "d") + [w(1)]
    done = Step("Kill", "the killing blow (a GM hit) ends the fight", a,
                [E("hp- 4275 0/", after="d", within=10, mn=1, premise=True, quote="Arugal dies to the GM hit")])
    return finish(setup, [fight, done])


add("sfk-arugal", "Arugal", "Shadowfang Keep: Archmage Arugal, the yell, Void Bolt, Thundershock and Shadow Port (AR1, AR3, AR6-AR8)",
    arugal_steps(), 145, "any",
    header=["AR2 (a player killed), AR4 (melee on/off), AR9 (mana under 20 %) and AR10 (evade) are not read (SHEET.md class U). "
            "AR5 (Arugal's Curse 7621) is U: a charm the core refuses with one unit on his threat list and on targets above level 40 "
            "(SHEET.md 1.9, trt 70074877). AR8 is anchored on 7587's start; 7586 is triggered and logs no start, so the go line is read. "
            "AR8 is green only after the sfk-rows-2 base update (427507 / 427511) is applied and red before it, on every world."])


# ================================================================ the plain bosses: one fight each
def plain_boss(cid, group, title, nm, entry, hop, adds, est, hold, checks_fn, header=None, melee=False):
    ATT = LINE_ATT % entry
    setup = setup_step(".go creature %d" % hop, "into the keep at %s" % nm, entry, adds, ai_name=nm)
    a = GM_OFF + pull(nm, entry, "p", "s1")
    if melee:
        a += [A({"melee": True}, "the player holds melee on him")]
    a += [w(hold)]
    if melee:
        a += [A({"melee": False}, "the hold ends before the killing blow")]
    a += kill(nm, entry, "d") + [w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % nm)]
    c += checks_fn(ATT)
    st = Step("Fight", "pull %s and hold the fight; the spell lines are read, then the kill" % nm, a, c)
    add(cid, group, title, finish(setup, [st]), est, "any", header=header)


# sfk-razorclaw is dropped (review, SHEET 9): RA1's Butcher Drain (7485) drains mana, and Creature::TryToCast refuses a non-AoE
# spell whose target has the wrong power type (src/game/Objects/Creature.cpp:3724), so on One (a warrior) it is never cast on
# either world: the card could not fail where it should and could not pass at all.
plain_boss("sfk-baron", "Baron", "Shadowfang Keep: Baron Silverlaine, Veil of Shadow (BA1)", "Baron Silverlaine", 3887,
           16254, [(16292, "Haunted Servitor", 3875), (16282, "Haunted Servitor", 3875)], 80, 38,
           lambda att: [E("start 7068 by 3887", after="s1", anchor=att, within=4, mn=1,
                          quote="BA1: Veil of Shadow (7068) on the victim, first cast 1 s after the aggro"),
                        E("start 7068 by 3887", after="s1", anchor=att, within=37, mn=2,
                          quote="BA1: and a second within 37 s (every 22-35 s)")],
           header=["BA2 / SP5 (the patrol revealed by the death) are not read: no such spawn exists (SHEET.md D7, class U)."])


# ================================================================ sfk-springvale (SP1-SP4)
def springvale_steps():
    nm = "Commander Springvale"
    ATT = LINE_ATT % 4278
    setup = setup_step(".go creature 16256", "into the keep at Commander Springvale", 4278,
                       [(16294, "Wailing Guardsman", 3877), (16298, "Wailing Guardsman", 3877)], ai_name=nm)
    a = GM_OFF + pull(nm, 4278, "p", "s1") + [w(4)]
    a += [pick_alive("Wailing Guardsman"), w(0.5), mark("g"),
          say(".damage 1000 1 585", "FALLBACK: a friend missing 1000 HP within 40 yd (the guardsman has 2005 HP)"), w(8)]
    a += [pick_alive("Wailing Guardsman"), w(0.5), say(".damage 50000", "FALLBACK: the guardsman dies so his heals do not pollute SP2"),
          w(2)]
    a += hp_to(nm, 75, "b75", "h75", 400) + [w(8)]
    # the 25 % read rides on the HP loop: each tick lists his auras before its hit (round 1, i1: 498 came at 25.5 %, a Holy Light
    # put him back over 25 % and the one read after the loop came 6 s later, 0.1 s after the aura ended)
    n = esc(nm)
    cond = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end SendChatMessage('.list auras', 'SAY') "
            "return UnitHealth('target')*100/UnitHealthMax('target') < 25" % (n, n))
    a += [mark("b25"), until(cond, every=2, mx=40, mk="h25", sayc=".damage 200",
                             c="FALLBACK: the HP step is a GM hit every 2 s until under 25 %; each tick first lists his auras "
                               "(Divine Protection lasts 6 s: two or three reads fall in it)"),
          gm_pick(nm), w(0.5), mark("la"), say(".list auras", "the last read, under 25 %"), w(3), clear_target(), w(8)]
    a += kill(nm, 4278, "d") + [w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="Springvale fights One (the pull); otherwise cannot judge"),
         E(LINE_ATT % 3877, after="s1", anchor=ATT, within=8, mn=1, premise=True,
           quote="SP4: his group's Wailing Guardsman joins the pull (flags 2); otherwise cannot judge"),
         E(LINE_ATT % 3875, after="s1", anchor=ATT, within=8, mn=1, premise=True,
           quote="SP4: his group's Haunted Servitor joins the pull; otherwise cannot judge"),
         E("start 1026 by 4278", after="g", within=7, mn=1, quote="SP1: Holy Light (1026) on a friend missing HP (427801)"),
         E("start 1026 by 4278", after="b75", within=24, mn=1,
           quote="SP2: Holy Light (1026) on himself under 80 %, every 7.5-15.3 s (427802)"),
         E("id: 498 eff: 0 type: ", "chat", after="b25", before="d", mn=1,
           quote="SP3: Divine Protection (498) at 25 % (427803), read by a `.list auras` every 2 s from the 75 % mark on"),
         F("start 498 by 4278", after="s1", before="b25",
           quote="SP3: no Divine Protection before the 25 % loop (he is over 70 % until then)")]
    st = Step("Fight", "pull Springvale: the group joins; the heal on a wounded friend, on himself under 80 %, Divine Protection at 25 % "
                       "(SP1-SP4)", a, c)
    return finish(setup, [st])


add("sfk-springvale", "Springvale", "Shadowfang Keep: Commander Springvale, Holy Light and Divine Protection (SP1-SP4)",
    springvale_steps(), 110, "any",
    header=["SP5 (the patrol) and SP6 (Hammer of Justice, never cast) are not read (SHEET.md class U). The guardsman of his group "
            "dies after SP1 so a Holy Light on him does not count for SP2 (the heal of SP2 is the one after the 75 % mark)."])


# ================================================================ sfk-odo (OD1-OD4)
def odo_steps():
    nm = "Odo the Blindwatcher"
    ATT = LINE_ATT % 4279
    setup = setup_step(".go creature 16257", "into the keep at Odo the Blindwatcher", 4279, ai_name=nm)
    a = GM_OFF + pull(nm, 4279, "p", "s1") + [w(6)]
    for pct, mk_b, mk_h, sp in [(80, "b80", "h80", 7481), (45, "b45", "h45", 7483), (22, "b22", "h22", 7484)]:
        a += hp_to(nm, pct, mk_b, mk_h, 250) + [w(1), gm_pick(nm), w(0.5), mark("l%d" % sp), say(".list auras"), w(3), clear_target(), w(1)]
    a += kill(nm, 4279, "d") + [w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="Odo fights One (the pull); otherwise cannot judge"),
         E(LINE_ATT % 3868, after="s1", anchor=ATT, within=8, mn=1,
           quote="OD1: his group's Blood Seeker joins the pull (flags 2, call for help)"),
         E(LINE_ATT % 3866, after="s1", anchor=ATT, within=8, mn=1, quote="OD1: his group's Vile Bat joins the pull")]
    for sp, od in [(7481, "OD2"), (7483, "OD3"), (7484, "OD4")]:
        c.append(E("id: %d eff: 0 type: " % sp, "chat", after="l%d" % sp, within=4, mn=1,
                   quote="%s: Howling Rage (%d) on him at the %s HP step" % (od, sp, {7481: "80 %", 7483: "45 %", 7484: "22 %"}[sp])))
    st = Step("Fight", "pull Odo: his group joins; Howling Rage at 85, 50 and 25 % (OD1-OD4)", a, c)
    return finish(setup, [st])


add("sfk-odo", "Odo", "Shadowfang Keep: Odo the Blindwatcher, his group and the three Howling Rages (OD1-OD4)",
    odo_steps(), 110, "any")


# ================================================================ sfk-captain (DC1-DC4)
CAPTAIN_LAND = [
    lua("trtDc = nil return 'dc reset'"),
    until("if not trtDc then TargetByName('Deathsworn Captain', true) if UnitName('target') == 'Deathsworn Captain' then trtDc = 'pooled' return true end "
          "ClearTarget() TargetByName('Tormented Officer', true) trtDc = 1 return false end "
          "if trtDc == 1 then if UnitName('target') == 'Tormented Officer' and not UnitIsDead('target') then SendChatMessage('.damage 50000', 'SAY') end "
          "trtDc = 2 return false end "
          "if trtDc == 2 then SendChatMessage('.npc summon 3872', 'SAY') trtDc = 3 return false end "
          "ClearTarget() TargetByName('Deathsworn Captain', true) if UnitName('target') == 'Deathsworn Captain' then trtDc = 'summoned' return true end return false",
          every=2, mx=10, mk="dc",
          c="FALLBACK, setup: the Captain on his spot whatever pool 1601 rolled -- the Tormented Officer 134517 dies to a GM hit, `.npc summon 3872`"),
    lua("return 'captain='..tostring(trtDc)"), w(1)]


def captain_steps():
    nm = "Deathsworn Captain"
    ATT = LINE_ATT % 3872
    setup = setup_step(".go creature 99291", "into the keep at the Captain's spot (pool 1601: the Captain 30 %, the Tormented Officer "
                                             "134517 70 %)", None,
                       [(18189, "Tormented Officer", 3873), (18241, "Tormented Officer", 3873), (18183, "Tormented Officer", 3873)],
                       back=".go xyz -192.0 2124.5 97.4 33", more_acts=CAPTAIN_LAND, ai_name=nm,
                       more_checks=[E("captain=pooled", "lua", any_=["captain=summoned"], after="dc", within=30, mn=1, premise=True,
                                      quote="DC1: the Captain stands on his spot, pooled or summoned (the line names which); "
                                            "otherwise cannot judge")],
                       text="a new instance at the Captain's spot; if pool 1601 rolled the Tormented Officer, he dies and the Captain "
                            "is summoned there (FALLBACK)")
    a = GM_OFF + pull(nm, 3872, "p", "s1") + [w(2), gm_pick(nm), w(0.5), mark("la"), say(".list auras"), w(3), clear_target(), w(8)]
    a += kill(nm, 3872, "d") + [w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="the Captain fights One (the pull); otherwise cannot judge"),
         E("id: 7165 eff: 0 type: ", "chat", after="la", within=5, mn=1, quote="DC2: Battle Stance (7165) at the first combat tick"),
         E("start 15584 by 3872", after="s1", anchor=ATT, plus=3, within=4, mn=1,
           quote="DC3: Cleave (15584), first cast 4-5 s after the aggro"),
         E("start 9080 by 3872", after="s1", anchor=ATT, plus=5, within=4, mn=1,
           quote="DC4: Hamstring (9080), first cast 6-7 s after the aggro")]
    st = Step("Fight", "pull the Captain: Battle Stance, Cleave, Hamstring (DC2-DC4)", a, c)
    return finish(setup, [st])


add("sfk-captain", "DeathswornCaptain", "Shadowfang Keep: the Deathsworn Captain, Battle Stance, Cleave and Hamstring (DC1-DC4)",
    captain_steps(), 110, "any",
    header=["The Captain's spawn 99291 is pool 1601 (max 1): the Captain 30 %, the Tormented Officer 134517 70 %, the same on every "
            "world (SHEET 6). The Setup makes sure of him: the Officer dies to a GM hit and `.npc summon 3872` puts the Captain on "
            "the spot (the line `captain=pooled|summoned` names the way). DC5 (his patrol path) is not read (class U)."])


# ================================================================ sfk-sever (SV1-SV4)
def sever_steps():
    nm = "Sever"
    ATT = LINE_ATT % 14682
    setup = setup_step(".go xyz -225.1 2303.4 94.7 33", "into the keep at Sever's spot (he spawns only in game event 81)", None,
                       ai_name=nm,
                       more_acts=[mark("sm"), say(".npc summon 14682", "FALLBACK, setup: Sever, absent without game event 81"), w(4),
                                  lua("TargetByName('Sever', true) local r = UnitName('target') ClearTarget() "
                                      "if r == 'Sever' then return 'sever=summoned' end return 'sever=none'"), w(1)],
                       more_checks=[E("sever=summoned", "lua", after="sm", within=12, mn=1, premise=True,
                                      quote="SV1: Sever stands on his spot (summoned); otherwise cannot judge")],
                       text="a new instance at Sever's spot; Sever is summoned there (FALLBACK, game event 81 is not running)")
    a = GM_OFF + pull(nm, 14682, "p", "s1") + [w(27)]
    a += hp_to(nm, 29, "b29", "h29", 300) + [w(1), gm_pick(nm), w(0.5), mark("la"), say(".list auras"), w(3), clear_target(), w(1)]
    a += kill(nm, 14682, "d") + [w(1)]
    c = [E(ATT, after="s1", within=12, mn=1, premise=True, quote="Sever fights One (the pull); otherwise cannot judge"),
         E("start 17745 by 14682", after="s1", anchor=ATT, within=6, mn=1, quote="SV3: Diseased Spit (17745), first cast 2-5 s after the aggro"),
         E("start 16508 by 14682", after="s1", anchor=ATT, plus=19, within=7, mn=1,
           quote="SV2: Intimidating Roar (16508), first cast 20-25 s after the aggro"),
         E("20554 by 14682", after="b29", before="la", mn=1, quote="SV4: Berserking (20554) cast under 30 % (1468202)"),
         E("id: 26635 eff: 0 type: ", "chat", any_=["id: 20554 eff: 0 type: "], after="la", within=4, mn=1,
           quote="SV4: and its aura on him (26635, the haste aura 20554 triggers; 20554 itself if it carries the aura)")]
    st = Step("Fight", "pull Sever: Diseased Spit, Intimidating Roar, Berserking at 30 % (SV2-SV4)", a, c)
    return finish(setup, [st])


add("sfk-sever", "Sever", "Shadowfang Keep: Sever, Diseased Spit, Intimidating Roar and Berserking (SV1-SV4)",
    sever_steps(), 100, "any")


# ================================================================ sfk-ironmane (PI1-PI6)
def ironmane_steps():
    nm = "Prelate Ironmane"
    ATT = LINE_ATT % 61969
    setup = setup_step(".go creature 2582940", "into the keep at Prelate Ironmane", 61969,
                       [(2583227, "Shadowfang Darksoul", 3855), (2583228, "Shadowfang Darksoul", 3855),
                        (2583246, "Spectral Cleric", 61970), (2583002, "Spectral Cleric", 61970)], ai_name=nm)
    a = [gm_pick(nm), w(0.5), mark("a"), say(".list auras"), w(3), clear_target(), w(0.5)] + GM_OFF
    a += pull(nm, 61969, "p", "s1") + [w(16)]
    a += kill(nm, 61969, "d") + [w(4)]
    c = [E("id: 9617 ", "chat", after="a", within=4, mn=1, quote="PI1: the aura 9617 from his template, before the pull"),
         E(ATT, after="s1", within=12, mn=1, premise=True, quote="Ironmane fights One (the pull); otherwise cannot judge"),
         E("What, you come for confession?", "chat", after="s1", anchor=ATT, within=4, mn=1, quote="PI2: he says 30241 at the aggro"),
         E("start 6060 by 61969", after="s1", anchor=ATT, within=4, mn=1, quote="PI4: Smite (6060), first cast 2 s after the aggro"),
         E("start 6060 by 61969", after="s1", anchor=ATT, within=12, mn=2, quote="PI4: and again, two in 12 s (every 5-8 s)"),
         E("start 11711 by 61969", after="s1", anchor=ATT, within=15, mn=1, quote="PI3: Curse of Agony (11711) within 15 s"),
         E("hp- 61969 0/", after="d", within=10, mn=1, premise=True, quote="Ironmane dies to the GM hit"),
         E("At last", "chat", after="d", within=3, mn=1, quote="PI6: he says 30242 \"Free... At last...\" at the death")]
    st = Step("Fight", "read his aura, pull him: the yell, Smite, Curse of Agony; the death line (PI1-PI4, PI6)", a, c)
    return finish(setup, [st])


add("sfk-ironmane", "Ironmane", "Shadowfang Keep: Prelate Ironmane, his aura, the lines, Smite and Curse of Agony (PI1-PI4, PI6)",
    ironmane_steps(), 90, "any",
    header=["PI5 (Drain Mana 6226) is not read: Creature::TryToCast refuses a non-AoE mana drain on a target with no mana "
            "(src/game/Objects/Creature.cpp:3724), and One is a warrior (SHEET 9, class U)."])


# ================================================================ main
# the old a32 (Nandos, the door) and a32i3 (its i3 twin) are replaced by sfk-nandos and sfk-reload (SHEET 8.2).
# The review (SHEET 9) drops sfk-razorclaw: Butcher Drain is never cast on a warrior One.
RETIRED = [("_events", "a32"), ("_events", "a32i3"), ("Razorclaw", "sfk-razorclaw")]


def retire():
    """The folders of retired cards are removed; the MAP.tsv rows too (update_map only adds)."""
    for group, cid in RETIRED:
        folder = os.path.join(HERE, group, cid)
        if os.path.isdir(folder):
            DIRTY.append(folder)
            if not CHECK_ONLY:
                shutil.rmtree(folder)


def main():
    for c in CARDS:
        write_card(c)
    retire()
    update_map(CARDS)
    if CHECK_ONLY:
        if DIRTY:
            for p in DIRTY:
                print("would change: %s" % p)
            sys.exit(1)
        print("sfk_cards.py: %d cards up to date" % len(CARDS))
    else:
        print("sfk_cards.py: %d cards, %d files written" % (len(CARDS), len(DIRTY)))


main()
