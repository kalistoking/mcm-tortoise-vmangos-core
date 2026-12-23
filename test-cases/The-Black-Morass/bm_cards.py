#!/usr/bin/env python
"""The Black Morass test cards (BM1 box 2): the generator of test-cases/The-Black-Morass/*/<card>/card.toml.

Spec: test-cases/The-Black-Morass/SHEET.md (the row ids of section 1 are cited in the quotes; section 5.1 is the card spec; section 7 are
the guesses a first run settles). One card per planned unit, the same file on a C++ world (mod-black-morass loaded: i1, i2, w2) and on a
rows world (the module not loaded, `sql/d6/black_morass_as_rows.sql` and `sql/d6/black_morass_neto_as_rows.sql` applied: i3, w1).
`python test-cases/The-Black-Morass/bm_cards.py` writes the 18 cards and keeps MAP.tsv and INDEX.md (outside this folder) in step; `--check`
writes nothing and exits 1 when a file differs. The 8 old cards are retired here (`RETIRED`: the folder, the MAP.tsv row and the
INDEX.md row; decided 2026-11-08).
"""
import copy
import math
import os
import re
import shutil
import subprocess
import sys


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "The-Black-Morass"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "The-Black-Morass"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/The-Black-Morass/bm_cards.py"
# (2026-11-08): the shared Setup helpers (the server's clear, the same-level premise) live in
# test-cases/_common/setup_clear.py; the path is the file's own, so the generator runs from any folder.
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "_common"))
import setup_clear as SC  # noqa: E402

CHECK_ONLY = "--check" in sys.argv
DIRTY = []  # files that would change (for --check)

# A spell for `.damage`'s spell form: Smite (Rank 1). A GM hit in that form opens no swing of One's (the Deadmines cards' lesson).
GM_HIT_SPELL = 585
GM_HIT = ".damage %%d 1 %d" % GM_HIT_SPELL
ATT_ANY = "attack start by %d on "  # a boss may already fight someone else when One pulls: any victim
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
               "anchor_plus", "within", "before", "min", "max", "premise", "literal", "per_unit", "per_caster", "when", "when_log", "latest", "quote"]


def ordered(d):
    keys = [k for k in CHECK_ORDER if k in d] + [k for k in d if k not in CHECK_ORDER]
    return {k: d[k] for k in keys}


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


def click_object(guid, c=None):
    """A right-click on a gameobject by its database guid: `{ click = { object = N } }` (a bare number is a creature's guid,
    trt card.rs ClickTarget). The client's own route: a locked object is opened by the lock's spell, an unlocked one used."""
    return A({"click": {"object": guid}}, c)


def walk_to(x, y, c=None):
    return A({"walk_to": [x, y]}, c)


def esc(name):
    """A unit name inside a Lua '...' literal. Round 1 (SHEET 9.4): trt's slot renamer (`slot.rs` `map_text`) turns every whole-word
    One / Two / Three of a card string into the slot's name, so "Elder 'One Eye'" became "Elder 'Onem Eye'" and no pick matched. A base
    name inside a unit name is split into two literals ('...On' .. 'e...'), which the renamer passes and Lua joins."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=1, mx=8, also=None, hmax=None):
    """Select a unit as a player: re-pick until it is the target. `also`: a second name the pick accepts (the unit's other entry, see NAGA2);
    the search is by `name` only. `hmax`: a dead-looking entry (DEADLOOK, r223): the pick is gated on its max health too (a unit of the
    same name, a corpse too, is not it)."""
    n = esc(name)
    if hmax:
        assert not also
        return until("if UnitName('target') ~= '%s' or UnitHealthMax('target') ~= %d then TargetByName('%s', true) return false end return true"
                     % (n, hmax, n), every=every, mx=mx)
    if also:
        return until("local u = UnitName('target') if u ~= '%s' and u ~= '%s' then TargetByName('%s', true) return false end return true"
                     % (n, esc(also), n), every=every, mx=mx)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def pick_alive(name, every=1, mx=8, also=None, hmax=None):
    """Select a living unit of that name: a corpse of the same name is passed over. TargetByName takes the nearest unit of the
    name, a corpse too (SFK round 1: the second voidwalker pick kept the first one's corpse), so a dead pick goes on by
    the player's tab (TargetNearestEnemy skips corpses) and a living pick of another name tabs on; trtPA (the last tick's time)
    tells a new pick, which starts by the name again. `also`: a second name the pick accepts (the unit's other entry, see NAGA2); the
    search is by `name` only. `hmax`: a dead-looking entry (DEADLOOK, r223: UnitIsDead is true while he lives, and TAB skips him): the gate
    is his name and max health, the selection he has is kept, else the pick is by his name (the nearest of it; a corpse fails the gate)."""
    n = esc(name)
    if hmax:
        assert not also
        isn = "UnitName('target') == n and UnitHealthMax('target') == %d" % hmax
        return until("local n = '%s' if %s then trtPA = nil return true end TargetByName(n, true) "
                     "if %s then trtPA = nil return true end return false" % (n, isn, isn), every=every, mx=mx)
    head, isn = "local n = '%s' " % n, "UnitName('target') == n"
    if also:
        head += "local n2 = '%s' " % esc(also)
        isn = "(UnitName('target') == n or UnitName('target') == n2)"
    return until(head +
                 "if %s and not UnitIsDead('target') then trtPA = nil return true end " % isn +
                 "if trtPA and GetTime() - trtPA < 3 and UnitExists('target') and not UnitIsDead('target') then "
                 "trtPA = GetTime() TargetNearestEnemy() return false end "
                 "trtPA = GetTime() TargetByName(n, true) if UnitIsDead('target') then TargetNearestEnemy() end "
                 "if %s and not UnitIsDead('target') then trtPA = nil return true end return false" % isn,
                 every=every, mx=mx)


def clear_target():
    return lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, without=None, premise=False, literal=False, when=None, when_log=None, per_caster=False, per_unit=False,
      latest=None):
    d = {"expect": text}
    if latest:
        d["latest"] = latest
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
    if per_caster:
        d["per_caster"] = True
    if per_unit:
        d["per_unit"] = True
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, without=None,
      before=None, premise=False, literal=False, any_=None, latest=None, when=None, when_log=None):
    d = {"forbid": text}
    if latest:
        d["latest"] = latest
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
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    d["quote"] = qt("P" if premise else "F", quote)
    return d


def FERR(after, quote="a console error while the card plays"):
    return {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}


class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control


class Card:
    def __init__(self, cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, role="dps",
                 trash="clear", setup_reason=None):
        self.setup_reason = setup_reason  # trt lint setup-size: why the Setup may be long (r308: the linked units' per-spawn kill)
        self.cid, self.group, self.title, self.steps = cid, group, title, steps
        self.est, self.world = est, world  # world: "both" | "reload" | "held"
        self.header = header or []
        self.timeout = timeout or timeout_of(est)
        self.runs = runs or ("i2 (or i1 / w2)", "i3 (or w1)")  # the C++ run, the rows run (SHEET 5)
        self.role = role
        self.companion = companion or []  # the bots of the party: ["Two"] makes party One + Two, grouped
        self.lead = "One"  # the run's own character ("Pali", the Human Paladin, leads the -pali variants)
        self.trash = trash  # SHEET 9.7: "clear" (the Setup kills the wing's trash near the fight) or "keep"
        self.trash_why = trash_why or ("the card plays at one spot (a boss's spawn, reached by a hop) and nothing is cleared (the party is "
                                       "god): a trash unit that joins the fight is a fight with a god, and no window reads an entry "
                                       "but the card's own")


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


def render(c):
    L = []
    L.append("# GENERATED by test-cases/The-Black-Morass/bm_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/The-Black-Morass/SHEET.md (rows of section 1 are cited in the quotes; section 5.1 is the card's spec).")
    L.append("# C++ run: %s. Rows run: %s." % c.runs)
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for ln in wrap_comment("# ", "The card is written to the C++ behaviour (the reference). Both runs expect it; a red rows run beside a green C++ run "
                                 "is a rows defect (SHEET.md 8.2), a red C++ run is a module defect (the BM2 list). A premise that fails is "
                                 "`nelze posoudit`, not red. " + ROWS_PENDING):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    if c.companion:
        L.append("companion = [%s]   # the bots of the party; trt's \"Parta\" step brings them in and groups them"
                 % ", ".join("{ name = %s, role = %s }" % (jstr(n), jstr(c.role)) for n in c.companion))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = %s' % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    if c.setup_reason:
        L.append('setup_reason = %s' % jstr(c.setup_reason))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "bm"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["The-Black-Morass"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-black-morass/",')
    L.append("]")
    L.append('dungeon = "The-Black-Morass"')
    L.append("depends = [")
    for d in ["core:modules/mod-black-morass/", "rows:The-Black-Morass", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv([c.lead] + list(c.companion)))
    L.append("group = %s" % ("true" if c.companion else "false"))
    L.append("")
    L.append("[needs]")
    L.append("map = 269")
    L.append("instanced = true")
    L.append('module = "mod-black-morass"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = %s" % ("true" if "Two" in c.companion else "false"))
    L.append("")
    for st in c.steps:
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in st.actions:
            if "shot" in d and "+" not in d["shot"]:  # a shot is read through the mark of the same name (`eyes` names a mark)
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


CRLF = chr(13) + chr(10)  # the generators, the SHEETs and the cards are CRLF in this tree


def put(path, text):
    """A card keeps the line ends it is stored with (`git ls-files --eol`); a new card is LF."""
    old = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            old = f.read()
    if old is not None and CRLF in old:
        text = text.replace(chr(10), CRLF)
    if old == text:
        return
    DIRTY.append(path)
    if CHECK_ONLY:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def write_card(c):
    text = render(c)
    if c.lead != "One":
        # the one literal name in a card's actions is the Setup's `.levelup One` (the slot mapper maps it to the slot's name)
        assert text.count(".levelup One ") == 1, c.cid
        text = text.replace(".levelup One ", ".levelup %s " % c.lead)
    put(os.path.join(HERE, c.group, c.cid, "card.toml"), text)


# RG4, AN4 and WH3 need a caster One (mana, a cast-time spell, `Unit::IsCaster`); the Warrior One leaves them n/a. Each card
# gets a twin led by Pali, the Human Paladin the lab seeds on i1 (C++, Pali) and i3 (rows, Palii). HB8 needs a second member on the
# Harbinger's threat list (`CreatureAI.cpp:83`), so his twin brings Two as a bot in Pali's group. The twin is the same card otherwise.
PALI_TWINS = {"bm-dragonspawn": [], "bm-antnormi": [], "bm-whelp": [], "bm-harbinger": ["Two"]}


# r227 (bm-harbinger-pali i3-20261107-235034): Two (a bot beside One) was on the Harbinger from the summon (`target 65114 -> player-12`, then his hit 1.3 s
# later), so One's pull never produced `attack start by 65114` and HB1 / HB4 fired on Two. r241 (i1-20261108-032155 / i3-20261108-032157): a bot under a GM master
# does not run to a far ATTACK target, but a grouped bot still follows its master's `.go xyz` (Two ran after One within 0.15 s and stood 5.5 yd from the summon).
# So Two is pinned at the entrance with `.bot stay Two` (TortoiseBots Party.cpp:415) before One moves 40 yd or more away, and the Harbinger comes in there.
# A refused stay makes the Setup nelze posoudit (premise on "will stay."), not red. Fallback if the stay does not hold: the dr-zuluhed pattern (dr_cards.py
# ~964-991): Two stays offline in Stormwind through the Setup, then `.bot add` / `.bot invite` / `.bot summon` after `a`. At the pull (GM off) Two assists and
# joins the threat list (HB8). The spot is SUMMON_SPOT's xy (43 yd in from the entrance, where Two stands), its z the one standable floor within +-2 yd of the
# entrance's z (`vmapfloor.exe point 269 -1964 6556 -154.9`: -154.15, nothing else within 2 yd) plus 0.25.
TWO_FAR = (-1964.0, 6556.0, -153.90)  # SUMMON_SPOT's xy


STAY_TWO = [until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15,
                  c="the wait for Two beside One at the entrance (the bot follows One in through the trigger, about 4 s later)"),
            lua("local u = trttwo() return 'twoin=' .. ((u and CheckInteractDistance(u, 4)) and 'yes' or 'no')",
                "Two's read before the stay (review r241): within 30 yd of One at the entrance, so the stay pins him inside the instance"), w(0.5),
            mark("ts"), say(".bot stay Two", "FALLBACK, setup: r241: Two holds at the entrance (a grouped bot follows its master's `.go xyz`: "
                            "i1 wire 2558 / i3 wire 2596, Two 5.5 yd from the summon); TortoiseBots Party.cpp:415"),
            wait_for("chat", "will stay.", 5, after="ts"), w(0.5)]


def harbinger_pali_setup(setup):
    """bm-harbinger-pali's Setup: One moves 40 yd or more from Two before `.npc summon`; premises: Two out of 30 yd there, Two never hits the Harbinger
    and the Harbinger attacks no one between the summon and the end of the Setup (the pull's `p` comes after it)."""
    i = next(j for j, a in enumerate(setup.actions) if a == mark("n"))
    move = [mark("tw0")] + STAY_TWO + [say(".go xyz %g %g %g 269" % TWO_FAR,
                             "FALLBACK, setup: One (GM on) moves 39 yd from Two, who stays at the entrance (r227: a bot beside One hits a Harbinger summoned at his feet)"), w(5),
            lua("local u = trttwo() return 'two30=' .. (not u and 'none' or (CheckInteractDistance(u, 4) and 'near' or 'far'))",
                "Two's distance read: out of 30 yd (CheckInteractDistance 4) before the summon; `none` when Two is not in the party (review bm-pali-r227: no `far` by default)"), w(1), mark("tw0e")]
    setup.actions[i:i] = move
    setup.checks += [
        E("twoin=yes", "lua", after="tw0", before="ts", mn=1, premise=True,
          quote="Two stood within 30 yd of One at the entrance when the stay was ordered (review r241: a Two left outside the instance also reads "
                "`two30=far`, and would never join for HB8); otherwise cannot judge"),
        E("will stay.", "chat", after="ts", within=6, mn=1, premise=True,
          quote="the bot took the stay order (`.bot stay`, TortoiseBots Party.cpp:415); otherwise Two follows One to the summon and cannot judge"),
        E("two30=far", "lua", after="tw0", before="tw0e", mn=1, premise=True,
          quote="Two is out of 30 yd of One before the summon (the card moved One about 39 yd from him, r241); otherwise cannot judge"),
        F("attack start by player-", after="n", before="su", premise=True,
          quote="Two does not attack the Harbinger between the summon and the pull (r227: his early hit took the pull and HB1 / HB4 off One); otherwise cannot judge"),
        F("attack start by 65114 on ", after="n", before="su", premise=True,
          quote="the Harbinger attacks no one between the summon and the pull (One is GM, Two about 39 yd off, his aggro radius 22 yd: detection 20 + 2 levels; "
                "review bm-pali-r227); otherwise cannot judge")]


def harbinger_pali_pull(pull):
    """r241: Two joins at the pull, once the Harbinger fights One (`a`): HB8 needs him grouped and on the threat list."""
    i = next(j for j, a in enumerate(pull.actions) if a == mark("a"))
    k = next(j for j in range(i, len(pull.actions)) if pull.actions[j] == MELEE_OFF) + 1
    # r243 item 4: Two may attack 1-2 s after the pull, before this follow: a bot combat assist under `stay` (no move until the follow), not
    # proximity; HB1/HB4 anchor on One's `attack start by 65114 on ` line, so no clause is at risk. No change.
    pull.actions[k:k] = [mark("tf"), say(".bot follow Two", "FALLBACK, setup: Two follows One again and assists (HB8)"),
                         say(".bot attack Two", "the player's own bot command: Two attacks One's target (as dr_cards.py:990-991)")]
    # Review r241: recorded, never asserted (min 0): a bot command's reply is no rows behaviour; HB8's own gate (`hb8two`) reads Two alive and in the fight.
    pull.checks.append(E("now following", "chat", after="tf", within=4, mn=0, mx=1,
                         quote="recorded: Two left the stay for the fight (HB8's second member; recorded, not asserted)"))


# REVIEW-bm-antnormi-pali Fix 1 (Opus, 2026-11-08): the C++ Shadow Shock goes only at GetHostileCasterInRange(0, 30) (`tra:2000-2006`;
# Creature.cpp:3647 walks the threat list for Unit::IsCaster, Unit.cpp:11303: a Paladin is a caster only while he casts or with Divine
# Favor 20216), and its timer is re-armed only on CAST_OK, so with no caster it waits. The rows 6512505 (`rows:273`, TARGET_T_HOSTILE_RANDOM
# with SELECT_FLAG_POWER_MANA) hit any mana user: i3-20261108-194737 shows Shadow Shock at a+25.3 and a+35.7 on a Paladin who casts nothing,
# C++ i1-20261108-184943 none after a+15. AN4 asks only for the cast at k (both modes fire there), so it cannot see the gap. At the a+20 hold
# (Holy Light ended at about a+16.5) the mark `nk` and a read of One as a non-caster to Unit::IsCaster (a Paladin without Divine Favor in his
# spellbook); then no Shadow Shock nk..pe (a+20..a+30, the rows' a+25 tick inside). Expected red on rows until the rows fix (a caster target).
SHOCK_FREE = ("local df = false for i = 1, 300 do local n = GetSpellName(i, 'spell') if not n then break end if n == 'Divine Favor' then df = true end end "
              "return 'shock-free=' .. ((UnitClass('player') == 'Paladin' and not df) and 'yes' or 'no')")


def antnormi_pali_pull(pull):
    """bm-antnormi-pali's Pull: at the a+20 hold (before its heal) the mark `nk` and the shock-free read; the AN4 forbid nk..pe."""
    i = next(j for j, a in enumerate(pull.actions) if a == hold_until("trtA", 20)) + 1
    pull.actions[i:i] = [mark("nk"), lua(SHOCK_FREE, "One as Unit::IsCaster sees him from now on: a Paladin casting nothing, without Divine Favor "
                                                     "20216 in his spellbook (Unit.cpp:11303), is no caster")]
    pull.checks.append(F("start 17234 by 65125", after="nk", before="pe", when=["shock-free=yes"], when_log="lua",
                         quote="AN4: no Shadow Shock while One casts nothing and is no caster to Unit::IsCaster (a Paladin without Divine Favor), "
                               "a+20..a+30 (GetHostileCasterInRange(0, 30), `tra:2000-2006` / 6512505; the rows' random mana user is a rows defect, "
                               "REVIEW-bm-antnormi-pali Fix 1)"))


def pali_twins(cards):
    out = []
    for c in cards:
        if c.cid not in PALI_TWINS:
            continue
        t = copy.copy(c)
        t.cid = c.cid + "-pali"
        t.steps = copy.deepcopy(c.steps)  # r268: the plain card then loses the twin-only clauses (plain_of)
        if c.cid == "bm-harbinger":
            harbinger_pali_setup(t.steps[0])
            harbinger_pali_pull(t.steps[1])
        if c.cid == "bm-antnormi":
            antnormi_pali_pull(t.steps[1])
        t.lead = "Pali"
        t.companion = list(c.companion) + PALI_TWINS[c.cid]
        t.runs = ("i1 with Pali", "i3 with Palii")
        t.header = list(c.header) + ["The Paladin twin of %s: the same card, led by Pali (Human Paladin, level 60, the Warrior One's gear), "
                                     "so the clauses gated on `class=Paladin` are judged%s." % (c.cid, "; Two is a bot in his group, so HB8's charm has "
                                     "a second member on the threat list (`hb8two=yes`)" if PALI_TWINS[c.cid] else "")]
        out.append(t)
    assert len(out) == len(PALI_TWINS), [t.cid for t in out]
    return out


# r268 (w1-/w2-20261108-152225, the owner’s decision): a clause whose `when` can come true only with the twin's lead is the -pali twin's
# alone: RG4 and AN4 (`class=Paladin`), WH3 (`spend=set`: a mana class at half mana) and HB8 (`hb8two=yes`: Two beside Pali, the twin's own
# Setup). On the Warrior card each was n/a and left its step "cannot judge" on both modes; the twins judge them (green on i1 and i3, r241-r243).
# The plain card keeps the rest and its actions (the Warrior's Holy Light try and the GM move back, harmless in r268); a step left with nothing
# to judge (Insanity: HB8's 9 % push and its 10 s wait) is dropped.
PALI_ONLY = ("class=Paladin", "spend=set", "hb8two=yes")
PLAIN = {  # cid: (title, [(header old, new)], {step: text}, steps dropped)
    "bm-antnormi": ("The Black Morass: Antnormi -- the yells, Thrash, the roar, Enrage (AN1-AN3, AN5, AN7)",
                    [("X1, AN1-AN5, AN7.", "X1, AN1-AN3, AN5, AN7 (AN4 is the -pali twin's, r268).")],
                    {"Pull": "Antnormi is pulled as a player and fights One 30 s: her yells, Thrash, the roar (AN1-AN3; One's Holy Light try at a+14 "
                             "is AN4's cue, judged on the -pali twin)"}, ()),
    "bm-dragonspawn": ("The Black Morass: the Infinite Dragonspawn and Riftguard -- Rend, Cleave, Echoing Roar (DS3, DS4, RG3)",
                       [("X1, DS3, DS4, RG3, RG4.", "X1, DS3, DS4, RG3 (RG4 is the -pali twin's, r268).")],
                       {"Riftguard": "The Riftguard pair is pulled; at a+6 a GM move takes One 24 yd back (RG4's cue, judged on the -pali twin): "
                                     "Echoing Roar (RG3; RG1 recorded)"}, ()),
    "bm-whelp": ("The Black Morass: the Infinite Whelp -- 1 % mana, 150 mana per 3 s, the warning, Arcane Explosion, the evade (WH1, WH2, WH4-WH6)",
                 [("X1, WH1-WH6.", "X1, WH1, WH2, WH4-WH6 (WH3 is the -pali twin's, r268).")],
                 {"Pull": "The Whelp is pulled as a player and left to fight One: its mana grows 150 per 3 s (WH2; One's 5 % per 3 s, WH3, is "
                          "judged on the -pali twin)"}, ()),
    "bm-harbinger": ("The Black Morass: the Harbinger of Death -- the yell, Veil, the volleys, the larvae, Shadowform (HB1, HB2, HB4-HB7)",
                     [("X1, HB1, HB2, HB4-HB8. HB3 (the force field) is U. Cause Insanity charms One alone (lab question 7.4): the card waits it "
                       "out 10 s before the kill.", "X1, HB1, HB2, HB4-HB7. HB3 (the force field) is U. HB8 (Cause Insanity) is the -pali twin's "
                       "(r268: the charm needs Two on his threat list), so this card has no 9 % push."),
                      ("/ 13 / 9 (the SHEET's", "/ 13 (the SHEET's")], {}, ("Insanity",)),
}
CLASS_NA = "on any other class they are n/a (`when`), the rest of the card is judged"


def pali_only(k):
    return any(g in PALI_ONLY for g in k.get("when", []))


def plain_of(cards):
    """The plain card of each twin without the twin-only clauses (r268, PLAIN); runs after pali_twins copied the steps."""
    for c in cards:
        if c.cid not in PALI_TWINS:
            continue
        title, heads, texts, drop = PLAIN[c.cid]
        texts = dict(texts)
        c.title = title
        for old, new in heads:
            assert sum(h.count(old) for h in c.header) == 1, (c.cid, old)
            c.header = [h.replace(old, new) for h in c.header]
        gone = 0
        for st in c.steps:
            keep = [k for k in st.checks if not pali_only(k)]
            gone += len(st.checks) - len(keep)
            st.checks = keep
            for k in st.checks:
                if CLASS_NA in k.get("quote", ""):
                    k["quote"] = k["quote"].replace(CLASS_NA, "they are judged on the -pali twin only (r268), this card judges the rest")
            if st.name in texts:
                st.text = texts.pop(st.name)
        assert gone and not texts, (c.cid, texts)
        n = len(c.steps)
        c.steps = [st for st in c.steps if st.name not in drop]
        assert len(c.steps) == n - len(drop), (c.cid, drop)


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


MELEE_ON = A({"melee": True}, "the player holds melee on him")
MELEE_OFF = A({"melee": False}, "the hold ends")
# a player who stands and watches an event looks at it. The runner's `face` turns One to the selected unit; a wait_for
# cannot face, so the faces sit before and between the long waits.
FACE = A({"face": "target"}, "the player turns to the unit he has selected, so the run shows the event")
# r201 (bs-halycon, bs-wyrmthalak, bs-zigris on C++, i2-20261107-110625): `melee = false` stops only an auto-attack the client already sees,
# and the client sees it on the server's attack start, about 0.1 s after AttackTarget(). A hold that ended in that gap found nothing to
# stop and One swung on ("swing refused: range / facing" after a knock). The settle waits for the client's swing (trtSwing,
# PLAYER_ENTER_COMBAT) or 2 s past the last AttackTarget() (trtSWT, set by trtswing) before the hold ends (SO round 3's fix).
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")
CS_ARM = lua("trtCS = nil return 'cs armed'", "the combat start is armed: PLAYER_REGEN_DISABLED from now on sets trtCS")
CS_STAMP = lua("trtA = trtCS or GetTime() return 'stamp trtA lag=' .. math.floor((GetTime() - trtA) * 10) / 10",
               "the card's clock trtA: One's combat start (trtCS) where it came, else now; the lag is logged (r201 bs-halycon: the walk-in "
               "aggro at `.gm off` came 3 s before the old stamp)")


def use_object(guid, c=None):
    """The GM verb for a use of a gameobject (CMSG_GAMEOBJ_USE straight from the hand): `{ use = { object = N } }`."""
    return A({"use": {"object": guid}}, c)

def guard_reads(st):
    """Every `.gobject info` read of a step (a mark, then the say) gets its reply premise (door_reply) unless the step has it: a read
    from where One stands answers only while the object's grid is loaded (`Chat.cpp:3056-3064` looks it up in One's map), so a read
    with no reply is "cannot judge", never a red or a green (SHEET 9, F4)."""
    have = set(c.get("after") for c in st.checks if c.get("premise") and c.get("expect") == "GO State: ")
    for i in range(1, len(st.actions)):
        d, prev = st.actions[i][0], st.actions[i - 1][0]
        if str(d.get("say", "")).startswith(".gobject info ") and "mark" in prev and prev["mark"] not in have:
            have.add(prev["mark"])
            st.checks.append(door_reply(prev["mark"]))


def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause. Every door read is
    guarded by its reply premise (guard_reads)."""
    guard_reads(setup)
    out = [setup]
    for i, st in enumerate(steps, 1):
        guard_reads(st)
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    return out


CARDS = []


def add(cid, group, title, steps, est, world, header=None, timeout=None, trash_why=None, runs=None, companion=None, role="dps", trash="clear"):
    key = TRASH_KEY.get(trash_why)
    CARDS.append(Card(cid, group, title, steps, est, world, header, timeout, trash_why, runs, companion, role, trash,
                      setup_reason=setup_reason(key) if key else None))


def gm_on():
    return [say(".gm on"), w(1)]


def player():
    """GM off: One is a player again (GM visible on, so a unit sees One as it sees any player)."""
    return list(GM_OFF)


# Opus review 9.3 F1 (Hateforge round 1, SHEET 9.5 on fork 5d091209f): `StopAttack()` is a nil global in benilla (the Lua call fails and
# stops nothing), and `{ melee = true }` holds facing and range but starts no swing; the hold's end (`melee = false`) is the stop.


def att(entry):
    return ATT_ANY % entry


def T(att_line, text, p0, span, quote, since="p", mn=1, **kw):
    """A timed line: the window starts p0 s after the first `attack start` (the wire line `att_line`) and lasts `span` s."""
    return E(text, after=since, anchor=att_line, plus=p0, within=span, mn=mn, quote=quote, **kw)


def timeline(*pts):
    """Marks at seconds after the last mark set: pts = ("name", seconds) in ascending order; the waits between them are made here."""
    acts, t = [], 0
    for m, s in pts:
        if s > t:
            acts.append(w(s - t))
            t = s
        acts.append(mark(m))
    return acts


def stamp(var):
    return lua("%s = GetTime() return 'stamp %s'" % (var, var), "the card's clock: %s is now" % var)


def hold_until(var, secs, every=0.5):
    """Hold the step until `secs` seconds after the stamp `var` (a wait_for cannot place a window; the clock can)."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + 45) / every))


def at(var, secs, mk, every=0.5):
    """The card's clock: hold until `secs` seconds after the stamp `var`, then set the mark (a wait_for cannot place a window)."""
    return [hold_until(var, secs, every), mark(mk)]


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


def pull_loops():
    """The walk-in pull first (a silent grace loop, 0.5 s ticks, up to 10 s), then the GM-hit fallback (1 s ticks, up to 4; the
    `until` checks before it says)."""
    return [until(IN_COMBAT, every=0.5, mx=20),
            until(IN_COMBAT, every=1, mx=4, sayc=GM_HIT % 1, c=PULL_FB)]


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there (its reply lands in chat), so the silence is read."""
    return [mark(mk), say(".gps", GPS), wait_for("chat", "X: ", 20, after=mk), w(0.5)]


def back_off(name, steps=4, c="a player's step back from the unit (a hop puts One on its spot; a pull from inside the model leaves the core's back-out angle undefined)",
             hmax=None):
    return [pick(name, every=0.5, mx=16, hmax=hmax), A({"step_back": steps}, c), w(1)]


def hop(guid, why, mk=None):
    acts = [say(".go creature %d" % guid, FALL_HOP % why)]
    if mk:
        acts.append(mark(mk))
    return acts + [w(5)]


def kill_named(name, entry=None, hold=1, also=None, plain=False, die=False, both=False, once=False):
    """A GM kill of a living `name` only: the pick tries the name, then tabs at most 8 times, and gives up with no hit when none
    lives; the hit's `until` asks first and says only while the target is a living `name` (never the next mob by tab). `also`: a second
    name the gate accepts (the unit's other entry, see NAGA2). The pick counts in trtKC, its own: trtKN is the trash clear's table of
    names (`trash_kill`), and `trtKN + 1` on it was a Lua error on every tick, so a kill whose unit was not selected already never picked
    it (sm-cathedral round 6, SHEET 9.10: Whitemane lived through the Wipe and the Both).
    `both` (with `also`): the pick tries the second name by name too before it tabs (r2, bs-urok i2-20261107-123828: after death 4 only Urok Ogre
    Magi lived, holding at their circles 16-44 yd away, and a tab from One's spot never reached them, so no `.die` was said; `.die` is a GM
    command and needs no reach). A name pick may be a corpse (TargetByName passes no dead unit over): the tab, alive only and 41 yd, is
    what finds the living ogre, so the card stands One where every ogre is in tab range and no other living enemy is (bs-urok).
    `once` (a `.die` kill): one `.die` per call (the hit's `until` at mx 1). r3 (bs-urok i2-20261107-134258): the client target moved to a living ogre by itself
    right after the first death, so the next tick saw a living target and said `.die` again: 8 deaths in 6 k-steps (k1 and k5 took two). `.die` never
    misses a selected living unit, so one is enough; the next ogre is the next k-step's.
    A dead-looking entry (DEADLOOK) never comes here: its UnitIsDead gate cannot pass (r223); it dies by deadlook_kill."""
    assert entry not in DEADLOOK, "dead-looking %s: deadlook_kill, not a UnitIsDead-gated kill" % entry
    n = esc(name)
    live = "UnitName('target') == '%s' and not UnitIsDead('target')" % n
    if also:
        live = "(UnitName('target') == '%s' or UnitName('target') == '%s') and not UnitIsDead('target')" % (n, esc(also))
        name = "%s or %s" % (name, also)
    return [until("if %s then trtKC = nil return true end trtKC = (trtKC or 0) + 1 "
                  "if trtKC > 9 then trtKC = nil return true end "
                  "if trtKC == 1 then TargetByName('%s', true)%s else TargetNearestEnemy() end return false"
                  % (live, n, (" elseif trtKC == 2 then TargetByName('%s', true)" % esc(also)) if (both and also) else ""),
                  every=1, mx=11),
            w(0.5),
            until("return not (%s)" % live, every=1, mx=1 if once else 15,
                  sayc=(".die" if die else (".damage %d" % dmg_for(entry)) if plain else (GM_HIT % dmg_for(entry))), face=True,
                  c=("FALLBACK: the kill is a GM `.die`, said only while the target is a living %s" if die else
                     "FALLBACK: the kill is a GM hit (spell form), said only while the target is a living %s") % name),
            w(hold)]


gm_kill = kill_named


def boss_kill(name, entry, mk="d", me="de", hold=5, plain=False, die=False):
    """The gated kill of a boss (after its windows): the mark `d` is right before the first hit (the death line comes on the killing hit),
    the end mark `de` closes the windows `hold` s after the corpse."""
    return [mark(mk)] + kill_named(name, entry, hold, plain=plain, die=die) + [mark(me)]



def lab_proof(name, tag="", also=None, hmax=None):
    """W2's read: a fresh pick of the unit, a `.gps` round trip as the barrier (on i3 a world stall ran the chat command before the
    selection reached the server), then `.npc aiinfo` waited for. The reply says the AI name and the AI class in one line."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(name, every=0.5, mx=20, also=also, hmax=hmax),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), clear_target(), w(0.5)]



KILL_SEC = 7  # one hop, the arrival read, the pick, the `.die` and its read: about 7 s a spawn (the card's est)
TRASH_OK = ("local u = UnitName('target') local ok = false if u and not UnitIsDead('target') and CheckInteractDistance('target', 2) then "
            "for i = 1, table.getn(trtKN) do if u == trtKN[i] then ok = true end end end ")


def hops(key, pts=None):
    """The clear's points: [([guid], [entry])], one hop to each spawn; the walkers (WALKERS) after every other spawn, twice, but before
    the list's last spawn when that one stands (the hop that leaves One at the card's focus, e.g. the trap's 8 yd off spot). `pts`: a part
    of CLEAR[key] (split_clear's kills)."""
    pts = CLEAR[key] if pts is None else pts
    if not pts:
        return []
    last = [pts[-1]] if pts[-1][0] not in WALKERS else []
    still = [p for p in pts[:len(pts) - len(last)] if p[0] not in WALKERS]
    walk = [p for p in pts if p[0] in WALKERS]
    return [([g], [e]) for g, e in still + walk + walk + last]


# Lab round 3 (i1-20261107-070738 sv-rat-trap): the lab stalled 7.5 s (the wire silent 07:10:19.2-07:10:26.7, trt.log silent
# 06:10:19.1-06:10:23.4Z) as the hop to the Shadow Creeper 2568933 was said; the hop never began within its wait (trt.log "the teleport said
# 3.6 s ago never began"), One stood on at the Wicked Skitterer 2568926's spot, and the name-gated pick took the Shadow Creeper 2568925 10.4
# yd off (inside the 11.1 yd gate): `.die` killed it, its own hop later found it dead, 2568933 lived (8 of 9 creepers, the premise n/a).
# A still spawn's hop is now read back: One's `.gps` against the spawn's place (`sql/base` creature, map 269); more than 3 yd off, the hop is
# said again and waited for. A walker is not read (it walks off its spawn); it is hopped twice instead (WALKERS).
# r217 (i1 18:39:24.699 `seen 65100 hp 0/14220`): the Dragonspawn pick 2563141 is spawned dead (spawn_flags 128, SPAWN_FLAG_DEAD): no pull, the
# run aborted. A dead spawn is no unit to pick, clear or fight: `_spawns` reads spawn_flags and leaves such spawns out (DEAD keeps them).
SPAWN_FLAG_DEAD = 0x80


def _spawns():
    """The map-269 creature spawns of `sql/base`: ({guid: (x, y, z, wander, movement_type, entry)} of the living spawns, {guid} of the dead ones)."""
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature.sql")
    num = r"(-?[\d.]+(?:e-?\d+)?)"
    rx = re.compile(r"\((\d+),(\d+),\d+,\d+,\d+,269,%s,%s,%s,%s,\d+,\d+,%s,%s,%s,(\d+),(\d+)," % ((num,) * 7))
    out, dead = {}, set()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature`" not in line:
                continue
            for m in rx.finditer(line):
                if int(m.group(11)) & SPAWN_FLAG_DEAD:
                    dead.add(int(m.group(1)))
                    continue
                out[int(m.group(1))] = (float(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(7)), int(m.group(10)), int(m.group(2)))
    return out, dead


SPAWN, DEAD = _spawns()
ARRIVE_TOL = 3.0  # yd: `.go creature` puts One on a still spawn's own spot


def arrival(guid):
    """After a still spawn's hop: One's `.gps` (the reply waited for by a Lua flag, never a stop) against the spawn's place; more than
    ARRIVE_TOL yd off (or no reply), the hop is said again and 2.5 s waited for it."""
    x, y, _z, wander, mtype, _e = SPAWN[guid]
    assert wander == 0 and mtype == 0, "trash spawn %d is not still (wander %g, movement %d): make it a walker" % (guid, wander, mtype)
    hop_cmd = ".go creature %d" % guid
    return [lua("trtGX = nil TargetUnit('player') return 'arrive %d'" % guid,
                "the arrival read: the GM `.gps` reads the selection, One himself"), w(0.5),
            say(".gps", "FALLBACK, a GM read: One's position after the hop"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s (none goes on)"),
            lua("if not trtGX or math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) > %g then SendChatMessage('%s', 'SAY') trtRH = GetTime() "
                "return 'hop %d again' end trtRH = nil return 'at %d'" % (x, y, ARRIVE_TOL, hop_cmd, guid, guid),
                "FALLBACK, setup: the hop did not land on the spawn (a lab stall, round 3): the hop again"),
            until("return not trtRH or GetTime() - trtRH > 2.5", every=0.5, mx=8, c="the second hop's arrival, only if it was said")]


# BN1 (SHEET 1.2, `inst:372-385`): Bannok Grimaxe 9596 replaces one of three Firebrand Grunt 9259 spawns, 5 % per candidate. r201
# (bs-voone): 43764 was Bannok, the name-gated pick never matched him and `.die` was never said (the Grunt read-back 1x of 2).
BANNOK, BANNOK_GUIDS = "Bannok Grimaxe", (44020, 43764, 44327)


def trash_kill(guid, entries):
    """One spawn: a GM hop to its live spot (a still spawn's arrival read back by `.gps`, the hop said again when it did not land), a pick
    by its name gated on a living unit within 11.1 yd (TargetByName takes the nearest of the name, a corpse too, so a dead or far pick goes
    on by name and then by the player's tab), then `.die` said only while that living unit is selected (the until checks before it says;
    the selection is a tick old). A spawn already dead or not there is passed."""
    names = sorted({TRASH_NAME[e] for e in entries} | ({BANNOK} if guid in BANNOK_GUIDS else set()))
    nl = "{ %s }" % ", ".join("'%s'" % esc(n) for n in names)
    walker = guid in WALKERS
    return [lua("trtKN = %s trtKA = 0 return 'trash %d'" % (nl, guid)),
            say(".go creature %d" % guid, "FALLBACK, setup: the trash clear (SHEET 5.1), a hop to the spawn's live spot"),
            w(1.0 if walker else 1.5)] + ([] if walker else arrival(guid)) + [
            until(TRASH_OK + "if ok then return true end trtKA = trtKA + 1 if trtKA <= table.getn(trtKN) then TargetByName(trtKN[trtKA], true) "
                  "else TargetNearestEnemy() end return false", every=0.5, mx=len(names) + 6),
            w(0.5),
            until(TRASH_OK + "return not ok", every=1, mx=3, sayc=".die",
                  c="FALLBACK, setup: the trash clear kills the selected %s by `.die`, said only while it lives within 11.1 yd" % " or ".join(names))]


def trash_groups(key, pts=None):
    """The read-back groups: [([entry], count)], one per entry, in entry order."""
    count = {}
    for _g, e in (CLEAR[key] if pts is None else pts):
        count[e] = count.get(e, 0) + 1
    return [([e], count[e]) for e in sorted(count)]


def trash_clear(key):
    """The trash clear as Setup actions and its read-back (premises), first the server's clear circles (split_clear,
    setup_clear.clear_area: despawned, each circle's reply a premise); before them the spawns no circle can take without a unit the card
    fights: each hopped to and killed, the marks tc0 / tce; for each of their entries the number of distinct units whose `hp- <entry> 0/`
    the wire wrote since the Setup's start (killed first, so a circle that reaches one finds a corpse, its read-back already on the wire).
    Returns (actions, checks)."""
    circles, kills = split_clear(key)
    acts, chk = [], []
    if kills:
        acts += [mark("tc0")]
        for gs, es in hops(key, kills):
            for g in gs:
                acts += trash_kill(g, es)
        acts += [w(1), mark("tce")]
    bannok = any(g in BANNOK_GUIDS for g, _e in kills)
    for es, n in trash_groups(key, kills):
        nm = ", ".join("%s %d" % (TRASH_NAME[e], e) for e in es)
        alt = ["hp- 9596 0/"] if bannok and 9259 in es else None
        if alt:
            nm += " (or Bannok Grimaxe 9596 in a Grunt's place, BN1)"
        chk.append(E("hp- %d 0/" % es[0], any_=alt, after="s0", before="tce", mn=n, per_unit=True, premise=True,
                     quote="the trash clear (SHEET 5.1): %d distinct %s (%s) died in the Setup, the listed spawns within reach of %s; "
                           "otherwise the fight is not the boss's alone and cannot be judged" % (n, "units" if n > 1 else "unit", nm, CLEAR_WHERE[key])))
    left = {g for g, _e in CLEAR[key]} - {g for g, _e in kills}
    for i, (at, r, names) in enumerate(circles, 1):
        took = [u for u in _clear_units(key, left) if u[0] in names]
        a, c = SC.clear_area(K, at, r, "%s%d" % (key[:2], i), "the trash round %s, %d of its spawns" % (CLEAR_WHERE[key], len(took)),
                             must=took, never=_clear_never(key))
        acts += a
        chk += c
    return acts, chk


def clear_est(key):
    circles, kills = split_clear(key)
    return KILL_SEC * sum(len(gs) for gs, _es in hops(key, kills)) + 2 * len(circles)


# r218 (bm-dragonspawn Dragon, i1 20:40:32.235 / i3 20:36:21 `attack start by 65100 on player [0xf13000fe4c271b13 -> 0x1a]`): the
# pulled Dragonspawn 2562835 is a 65100 like the clear's trash, so the forbid tripped on the boss's own attack (premise n/a, the card
# unjudged). `own` = (entry, spawn guid) of the pulled unit: its lines are left out by `without` on its full guid (0xf130 + entry + low
# guid; the first guid in the brackets is the caster), the other units of its entry stay forbidden. A clear that holds the pulled unit's
# entry with no `own` and no `drop` is a generator error.
def guid_of(entry, guid):
    return "0xf130%06x%06x" % (entry, guid)


def no_trash(key, after, before, drop=(), own=None, entry=None):
    """No listed trash entry starts an attack in a fight window (a premise: a trash unit in the fight makes it unjudgeable); the pulled
    unit `own` = (entry, guid) is left out by its guid."""
    es = sorted({e for _gs, ps in hops(key) for e in ps} - set(drop))
    if entry in es and not own:
        raise SystemExit("no_trash(%s): the pulled entry %d is among the clear's entries: give `own` (entry, guid) or `drop`" % (key, entry))
    wo = ["[" + guid_of(*own)] if own and own[0] in es else None
    return F(att(es[0]), any_=[att(e) for e in es[1:]] or None, after=after, before=before, premise=True, without=wo,
             quote="no trash of the clear's entries (%s) starts an attack in the fight (SHEET 5.1)%s; otherwise cannot judge"
                   % (", ".join(str(e) for e in es), ", the pulled %d's own lines (%s) left out" % (own[1], guid_of(*own)) if wo else ""))


TRASH_KEY = {}  # trash_why text -> CLEAR key: add() gives a card the key's setup_reason


def trash_why(key, extra=""):
    TRASH_KEY[_trash_why(key, extra)] = key
    return _trash_why(key, extra)


def _trash_why(key, extra=""):
    es = sorted({e for _gs, ps in hops(key) for e in ps})
    circles, kills = split_clear(key)
    how = []
    if circles:
        how.append("the server's clear (`.trace clear`, B321 12.3) despawns %s in %d circle%s that keep the card's own units out, each reply "
                   "read as a premise" % ("them" if not kills else "%d of them" % (len(CLEAR[key]) - len(kills)), len(circles), "" if len(circles) == 1 else "s"))
    if kills:
        # r308: a linked unit is no circle's, wherever it stands (DoClear's K_LINK, _link_kept); the others stand too near a unit the card fights
        linked = [g for g, e in kills if apart(g, e) == "link"]
        neutral = [g for g, e in kills if apart(g, e) == "neutral"]
        near = [g for g, e in kills if not apart(g, e)]
        why = []
        if near:
            why.append("%s stand%s too near a unit the card fights for a circle" % (", ".join(str(g) for g in near), "s" if len(near) == 1 else ""))
        if linked:
            why.append("%s %s creature_linking unit%s the server's clear keeps (`link`)" % (", ".join(str(g) for g in linked),
                                                                                           "is a" if len(linked) == 1 else "are", "" if len(linked) == 1 else "s"))
        if neutral:
            why.append("%s %s not hostile to players, which the server's clear passes over" % (", ".join(str(g) for g in neutral),
                                                                                              "is" if len(neutral) == 1 else "are"))
        how.append("%s: %s to GM `.die`, one `.go creature` hop per spawn (a walker twice) and a name-gated pick, read back per unit by "
                   "`hp- <entry> 0/`" % ("; ".join(why), "it dies" if len(kills) == 1 else "they die"))
    return ("the trash within reach of %s (%d spawns of %s): %s (SHEET 5.1)%s" % (CLEAR_WHERE[key], len(CLEAR[key]), ", ".join(str(e) for e in es), "; ".join(how), extra))


def dmg_for(entry):
    return 50000


def heard(text, mk="hr"):
    """A line that can come just before its window opens is read again from the monster-say record. The read ends in its own end mark
    `<mk>e`, so its window closes inside the step."""
    return [mark(mk), lua("return 'heard=' .. (trtheard('%s') and 1 or 0)" % text.replace("'", "\\'")), w(1), mark(mk + "e")]


def heard_check(text, mk="hr"):
    return E("heard=1", "lua", after=mk, before=mk + "e", mn=1,
             quote="and the line is in the monster-say record too (%s): a line racing the mark is still heard" % text)


def gps_self(tag):
    """One's own position: select himself (the GM `.gps` reads the selection), `.gps`, wait for the reply (trtGX / trtGY / trtGZ / trtGO)."""
    return [SELF_PICK, w(0.5), mark(tag), say(".gps", GPS), wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def gps_unit(tag):
    """The selected unit's position (the caller selected it): `.gps`, wait for the reply."""
    return [mark(tag), say(".gps", "FALLBACK, a GM read: the selected unit's position, parsed to trtGX / trtGY / trtGO"),
            wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def door_read(guid, mk):
    """`.gobject info <guid>`: the reply holds `GO State: N,` (0 open, 1 shut). The read is from where One stands (the grid is loaded): a
    guess the first run settles (SHEET 7); the first read of a card has its own premise (a reply at all)."""
    return [mark(mk), say(".gobject info %d" % guid, "FALLBACK, a GM read: the object's state"), w(2)]


def door_check(mk, state, text, premise=False, mn=1, within=3):
    return E("GO State: %d" % state, "chat", after=mk, within=within, mn=mn, premise=premise, quote=text)


def door_reply(mk):
    return E("GO State: ", "chat", after=mk, within=3, mn=1, premise=True,
             quote="the `.gobject info` read answers (a state line at all, from where One stands); otherwise the reads cannot be judged")


def go_to(tag, x, y, hop_cmd, tol, why, z=None):
    """The walk to a spot (navmesh), then a `.gps` read of One: if he is not within `tol` yd the marked FALLBACK hop `hop_cmd` puts him
    there (checked in Lua, so the hop is said only then). With `z` the check is 3D."""
    if z is None:
        far = "not trtGX or math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) > %g" % (x, y, tol)
    else:
        far = "not trtGX or not trtGZ or math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2 + (trtGZ - %g) ^ 2) > %g" % (x, y, z, tol)
    return [walk_to(x, y, "walks to %s along the navmesh" % why), w(1)] + gps_self("gt" + tag) + [
        lua("if %s then SendChatMessage('%s', 'SAY') return 'go%s=hop' end "
            "return 'go%s=walked'" % (far, hop_cmd, tag, tag),
            FALL_HOP % ("the walk did not reach %s (%g yd%s): the hop" % (why, tol, "" if z is None else ", 3D"))), w(4)]


REACH = "return CheckInteractDistance('target', 2) and true or false"


def reach(mx=80):
    """The melee hold walks One in (8 yd steps) until the selected unit is within 11.1 yd (CheckInteractDistance 2, 3D), then a breath
    for the last step: a swing said before One is in reach is refused `range`."""
    return [until(REACH, every=0.5, mx=mx, face=True,
                  c="the hold walks One in until the unit is within 11.1 yd: the swing comes in reach, never before"), w(1.5)]


def engage_here(name, waited, mk="p", ma="a", first=None):
    """The pull as a player (SHEET 5.1) where One stands: the mark `p` comes before `.gm off` (a walk-in aggro can come at once), the pick
    (GM off: a player's pick, lint gm-target), the hold; the hold walks One into reach, then a face and the swing; a silent grace loop waits
    up to 10 s for the pull, only then does the fallback say a GM hit (spell form, 1 point) while the unit is still out of combat. Then the
    pull is waited for: `attack start by <waited> on <anyone>` (a unit with no melee sends none: `first` is the wire line to wait for
    instead), the mark `a`, the card's clock trtA (One's combat start, CS_ARM / CS_STAMP). The melee hold ends once the client sees the
    swing (SWING_SETTLE): no swing of One's lands in a window being read."""
    return [mark(mk), CS_ARM] + list(GM_OFF) + [pick_alive(name, hmax=DEADLOOK.get(waited)), w(0.5), FACE, MELEE_ON] + reach() + [
        FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)")] + pull_loops() + \
        [wait_for("wire", first or att(waited), 10, after=mk), mark(ma), CS_STAMP, SWING_SETTLE, MELEE_OFF]


def back_in(guid, t0, tmax):
    """After a knock (SO's back-in, r201 bs-halycon / bs-wyrmthalak): from trtA+t0 the card waits until the unit is out of 11.1 yd (the
    knock) or trtA+tmax, then the hold walks One back into reach and the hold ends (`.go creature` only if the walk did not reach). A
    chase that cannot reach One for 3 s stops the boss's UpdateAI (his timers freeze): without the back-in a knocked One lost the timer
    windows after it (Halycon's second Crowd Pummel 0x)."""
    return [hold_until("trtA", t0),
            until("return (not CheckInteractDistance('target', 2)) or GetTime() - trtA >= %g" % tmax, every=0.25, mx=int((tmax - t0 + 45) * 4),
                  c="the knock: the unit out of 11.1 yd, or the clock's end"),
            FACE, MELEE_ON, until(REACH, every=0.5, mx=8, face=True, c="the hold walks One back in after the knock"),
            until(REACH, every=1, mx=2, sayc=".go creature %d" % guid, c=FALL_HOP % "back to the boss after the knock (the walk did not reach)"),
            MELEE_OFF]


def with_back_in(guid, t0, tmax):
    """timer_card's `mid`: back_in spliced into the pull before its final hold."""
    def f(st):
        st.actions = st.actions[:-2] + back_in(guid, t0, tmax) + st.actions[-2:]
        return st
    return f


def hp_push(name, target, mk0, mk1, plain=False, every=1, gate=""):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %: the damage is computed from the client's read of
    the unit's percent (UnitHealth * 100 / UnitHealthMax, both raw for an enemy). It is said once: a guard keeps a second hit off for 8 s
    (a stalled reply would say it twice and kill) unless the health has moved (then 3 s), and the size of the next hit is corrected by
    what the last one did (armour and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the unit
    under target + tol, tol = min(1, target / 4) % (round 1: with + 5 % a push that began under it never hit -- Tham 8 -> 5, Damian 8 -> 4,
    Volkan 8 -> 4, Nazorna 4 -> 1.5 -- and its window was read on a boss that had crossed nothing). `plain` says the plain form `.damage N`
    (flat damage), which passes Immune. `gate`: Lua said first on each tick (a condition that returns true ends the push with no hit)."""
    n = esc(name)
    tol = min(1.0, target / 4.0)
    form = "''" if plain else "' 1 %d'" % GM_HIT_SPELL
    code = gate + ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
            "local m = UnitHealthMax('target') if not m or m < 2 then return false end "
            "local p = UnitHealth('target') * 100 / m "
            "if p < %g then trtPT = nil return true end "
            "if trtPT then local d = GetTime() - trtPT local moved = trtPP and trtPP - p > 0.3 "
            "if d < 3 or (d < 8 and not moved) then return false end "
            "if moved then trtEF = (trtPP - p) / trtPW end end "
            "local h = (p - %g) / (trtEF or 1) trtPT = GetTime() trtPP = p trtPW = h "
            "SendChatMessage('.damage ' .. math.floor(h * m / 100) .. %s, 'SAY') return false"
            % (n, n, target + tol, target, form))
    return [lua("trtPT = nil trtPP = nil trtEF = nil return 'push'"), mark(mk0),
            until(code, every=every, mx=30, mk=mk1,
                  c="FALLBACK: the HP step is one sized GM hit (%s form) to %g %%, said once (a guard), read again every second"
                    % ("plain" if plain else "spell", target))]


def new_swing():
    return lua("return trtwatch()", "the swing record and the monster-say record are armed")


def set_level(n):
    acts = [lua("ClearTarget() return 'clear'", "`.levelup` takes a selected creature first (a15's lesson), hence the ClearTarget"),
            lua("local l = UnitLevel('player') if l ~= %d then SendChatMessage('.levelup One ' .. (%d - l), 'SAY') end return 'level0=' .. l" % (n, n),
                "FALLBACK, setup: One's level to %d (SHEET 4)" % n),
            w(3), mark("lv"), lua("return 'level=' .. UnitLevel('player')"), w(1)]
    chk = [E("level=%d" % n, "lua", after="lv", within=3, mn=1, premise=True,
             quote="One is level %d (set by `.levelup`, read back by UnitLevel); otherwise the card cannot judge" % n)]
    return acts, chk


def big_hp(tag="hm"):
    """One's health: `.modify hp 500000` sets the maximum and the health (fine on One, never on a boss); read back as UnitHealthMax."""
    acts = [SELF_PICK, w(0.5), say(".modify hp %d" % BIG_HP, "FALLBACK, setup: One's health buffer, so the hits on him stay readable "
                                                         "far above god mode's 1 HP floor (SHEET 4)"), w(1.5),
            mark(tag), lua("return 'hpmax=' .. UnitHealthMax('player')", "One's maximum health, read back")]
    chk = [E("hpmax=%d" % BIG_HP, "lua", after=tag, within=3, mn=1, premise=True,
             quote="One has %d health (`.modify hp`, read by UnitHealthMax); otherwise the ratio reads of the card cannot be judged" % BIG_HP)]
    return acts, chk


HP_ARM = lua("trtHP = nil return 'hp armed'", "the `.modify hp` reply is waited for (trtHP, set by the system chat's `You changed HP`)")
HP_HOLD = until("return trtHP ~= nil", every=0.5, mx=40,
                c="the hold for the `.modify hp` reply: the command has run before the next pick changes the server's selection")


def heal():
    """One healed: self-pick, `.modify hp`, and the hold for its reply before anything selects again. Round 1 (sv-nazorna, i2 08:30:14):
    the command ran 4.5 s after it was said, when the next pick had made Nazorna the server's selection, and set her to 500000
    (`You changed HP of <creature>`)."""
    return [SELF_PICK, w(0.5), HP_ARM,
            say(".modify hp %d" % BIG_HP, "FALLBACK: One healed to full (`.modify hp` sets max too: fine on One, never on a boss)"),
            HP_HOLD, w(0.5)]


def pick_two(every=0.5, mx=8):
    """Two selected. The name stays a plain 'Two' in the Lua: the slot renamer makes it the bot's name (Twoj, ...), as in `trttwo()`.
    Round 1: `pick("Two")` split it ('Tw' .. 'o') past the renamer, searched the literal "Two" and never matched (every heal of Two,
    the Evade's `.die`, VK2's read)."""
    return until("if UnitName('target') ~= 'Two' then TargetByName('Two', true) return false end return true", every=every, mx=mx)


def say_if_two(cmd, c):
    """A GM command said only while Two is the selection (the pick above may have given up)."""
    return lua("if UnitName('target') == 'Two' then SendChatMessage('%s', 'SAY') return 'two said' end return 'two not picked'" % cmd, c)


def heal_two():
    return [pick_two(), w(0.5), HP_ARM, say_if_two(".modify hp %d" % BIG_HP, "FALLBACK: Two healed to full (said only while Two is selected)"),
            HP_HOLD, w(0.5)]


def heal_three():
    """Three healed like Two (r2, bs-emberseer 12:35:26: Three had 2699 HP, never healed, died in the first add fight and could not count as the
    altar's third user). The name stays a plain 'Three' in the Lua: the slot renamer makes it the bot's name, as for Two."""
    return [until("if UnitName('target') ~= 'Three' then TargetByName('Three', true) return false end return true", every=0.5, mx=8), w(0.5), HP_ARM,
            lua("if UnitName('target') == 'Three' then SendChatMessage('.modify hp %d', 'SAY') return 'three said' end return 'three not picked'" % BIG_HP,
                "FALLBACK: Three healed to full (said only while Three is selected)"),
            HP_HOLD, w(0.5)]


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]


def w2_sv(classes, nm, tag=""):
    """W2: the unit's AI class names the world; the `AIName:` reply (W3) is recorded, not asserted. The windows close on the end mark `aie`."""
    first, rest = classes[0], classes[1:]
    return [E(first, "chat", any_=rest or None, after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s; neither, and the world cannot be judged" % (nm, " or ".join(classes))),
            E("AIName: ", "chat", after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2 / W3: the `.npc aiinfo` reply came (its AIName is recorded in the chat log, not asserted)")]


def proof(name, entry, classes, tag=""):
    """The world proof at the unit (W2, W3) and the wire's first look at it (a new instance). Returns (actions, checks)."""
    acts = lab_proof(name, tag)
    chk = w2_sv(classes, name, tag)
    chk.append(E("seen %d hp" % entry, after="in", before="su", mn=1, premise=True,
                 quote="a new instance: the wire's first look at %s; otherwise cannot judge" % name))
    return acts, chk


def head(god_off=False):
    """The Setup's first actions: GM on, the Lua helpers, One's level and health. Returns (actions, checks).

    God mode (SHEET 4): the profile's `.god on` stays unless the card judges One's death (`god_off=True`: `.god off` and its
    premise). In this core god is `SetInvincibilityHpThreshold(1)` (Commands.cpp:14380): every hit still lands down to 1 HP
    (Unit.cpp:910-913) and only the kill is skipped (Unit.cpp:882), so the hits, the auras and the lines a card reads are the same; the
    `.modify hp` buffer keeps One far above that floor, so the ratio reads (trthr) and IN4's halving (EnvironmentalDamage health / 2,
    MovementHandler.cpp:1156) are unchanged. No Black Morass card judges One's death (MO9, his kill line, has no card; the BRS DA7 /
    DA9 reason the old `.god off` named does not apply here)."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_SV, "the card's Lua helpers: the swing record, the monster-say record, the `.gps` parse, Two, the quest log"),
            new_swing()]
    a2, c2 = set_level(60)
    a3, c3 = big_hp()
    a4, c4 = [], []
    if god_off:
        a4 = [SELF_PICK, w(0.5), mark("gd"), say(".god off", "FALLBACK, setup: the card judges One's death, so god mode is off (SHEET 4)"),
              wait_for("chat", "Mode GOD : ", 20, after="gd"), w(0.5)]
        c4 = [E("Mode GOD : [OFF]", "chat", after="gd", within=22, mn=1, premise=True,
                quote="One's god mode is off (`.god off`, its reply); otherwise a kill of One cannot be judged")]
    return acts + a2 + a3 + a4, c2 + c3 + c4


def setup_step(text, acts, chk, control=True):
    """Close the Setup: the mark `su` and the console clause."""
    acts = list(acts) + [mark("su")]
    chk = list(chk) + [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=control)


RW = "CreatureEventAI"


def cls(c):
    return [c, RW]


# Round 1 (sv-arctiras, i1 09:23:07): the party step leaves Two online and grouped, so the bot followed One into the instance, stood at the
# entrance (3.7 38.7) fighting its trash through the whole clear (One a GM, Two the only target), and two creatures off the card's list
# (60604 2568941, 93105 2568944) followed him to Arc'tiras. Two is offline until the clear is done, as dr-zuluhed has him (R8,
# i2-20261102-113032): out of the group and logged out before the way in, logged in, invited and summoned where the card wants him.
TWO_OFF = [lua("UninviteByName('Two') return 'two uninvited'",
               "FALLBACK, setup: Two leaves the group (a grouped online bot follows One into the instance and fights its trash)"), w(2),
           say(".bot remove Two", "FALLBACK, setup: the bot logs out until the clear is done"), w(6)]


def with_two(tag="sm"):
    """Two (a bot) back: logged in, invited, his role, summoned to One (a bot cannot walk in behind One), out of combat, healed; his party
    unit and his distance read back. A bot added again has no god (the party step's `.god on` goes with the logout, dr_cards R8)."""
    acts = [mark(tag), say(".bot add Two", "FALLBACK, setup: the bot logs in (offline since the way in)"), w(6),
            say(".bot invite Two", "FALLBACK, setup: the group again"), w(3),
            say(".bot role Two dps", "FALLBACK, setup: the bot fights as damage"), w(1),
            say(".summon Two", "FALLBACK, setup: the second player stands at One"), w(4),
            say(".combatstop Two", "FALLBACK, setup: Two is out of combat"), w(1)] + heal_two() + [
            until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15,
                  c="the wait for Two beside One (the summon, or the bot's own follow)"),
            lua("local u = trttwo() return 'roster two=' .. tostring(u) .. ' near=' .. ((u and CheckInteractDistance(u, 4)) and 'yes' or 'no')"),
            w(1), mark(tag + "e")]
    chk = [E("roster two=party", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="Two is in One's party (the whisper and the threat clauses need a group); otherwise cannot judge"),
           E("near=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="Two stands within 30 yd of One (CheckInteractDistance 4) where the card summoned him; otherwise cannot judge")]
    return acts, chk


def rejoin(name):
    """One beside the unit again with the hold on (a player steps back to the fight; nothing the card did put him elsewhere)."""
    return [pick_alive(name, every=0.5, mx=16), FACE, MELEE_ON]


def refocus(name):
    """The unit is selected again and faced (a one-shot turn; no melee hold)."""
    return [pick_alive(name, every=0.5, mx=16), FACE]


def chat(text, after, quote, within=None, before=None, mx=1, **kw):
    return E(text, "chat", after=after, within=within, before=before, mn=1, mx=mx, quote=quote, **kw)


def pull_step(name, entry, hold, checks, text, step="Pull", trash=None, drop=(), first=None, heal_at=()):
    """The pull: engage_here (marks p, a, the clock trtA), held to a+hold s, the end mark `pe`. `trash`: the clear's key, whose entries
    (less `drop`) must not attack in the window (SHEET 5.1). `heal_at`: seconds after a at which One is healed."""
    acts = engage_here(name, entry, first=first)
    for t in heal_at:
        acts += [hold_until("trtA", t)] + heal()
    acts += [hold_until("trtA", hold), mark("pe")]
    chk = [E(first or att(entry), after="p", before="pe", mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % name)]
    if trash:
        chk.append(no_trash(trash, "p", "pe", drop, entry=entry))
    return Step(step, text, acts, chk + list(checks))


def out_step(name, entry, text, plain=False, checks=(), pre=(), hold=5, step="Death"):
    acts = list(pre) + rejoin(name) + boss_kill(name, entry, hold=hold, plain=plain) + [MELEE_OFF]
    chk = [E("hp- %d 0/" % entry, after="d", before="de", mn=1, premise=True,
             quote="the gated GM kill landed (FALLBACK); otherwise cannot judge")] + list(checks)
    return Step(step, text, acts, chk)


def push_window(name, pct, n, plain=False, wait=3.5, p="h"):
    """A health push to pct % between the marks <p><n> (before) / <p><n>e (under) and the window end <p><n>x, `wait` s after the push."""
    return hp_push(name, pct, "%s%s" % (p, n), "%s%se" % (p, n), plain=plain) + [w(wait), mark("%s%sx" % (p, n))]


def hdr(measures, extra=""):
    return [measures + extra]



# ================================================================ the cards
def die_at(guid, name, entry, why):
    """A boss killed in the Setup by a GM hop and a gated `.die` (the Setup's GM is on, so nothing fights back)."""
    return [say(".go creature %d" % guid, FALL_HOP % why), w(4)] + kill_named(name, entry, 1, die=True)


def zoom_shot(name, why):
    return [lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"),
            A({"shot": name}, why)]


# ---------------------------------------------------------------- Arc'tiras


#@@LUA@@
# the combat start (trtCS, PLAYER_REGEN_DISABLED) and the last AttackTarget() (trtSWT): SO's round 1 / round 3 (r201: a walk-in aggro at
# `.gm off` came up to 3 s before the old stamp, and a hold that ended before the client saw its swing let One swing on: "swing refused")

# ================================================================ The Black Morass: the world, the way in, the units
WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-black-morass loaded: i1, i2, w2) and on a rows world (the "
             "module not loaded, `rows` = sql/d6/black_morass_as_rows.sql and `nrows` = sql/d6/black_morass_neto_as_rows.sql applied beside the "
             "1181dev core: i3, w1). The world picks the mode; the card neither cleans nor switches it. The Setup records the world: W2 "
             "(`.npc aiinfo` at the card's module unit says the module's class where the module runs and CreatureEventAI where the rows do). "
             "W3 (the same reply's AIName:) is recorded in the chat log and not asserted. W1 (the startup line) is a log read for the lab, not a "
             "card clause.")

# The whole module exists as rows on fork/1181dev (SHEET header): no package is pending.
ROWS_PENDING = ("Rows package: none pending (the whole module exists as rows on fork/1181dev, SHEET header): any clause is red on a rows "
                "world only for a rows defect, and the expected reds of the SHEET (section 5) are named in the card.")

# the module's entries (the names are read from creature_template: the nine unspawned ones have no creature row)
MODULE_NAMES = {50080, 50088, 50109, 50117, 65100, 65101, 65102, 65103, 65104, 65105, 65107, 65108, 65109, 65110, 65111, 65112, 65113,
                65114, 65115, 65116, 65117, 65118, 65119, 65120, 65122, 65123, 65124, 65125, 65127, 65130, 66003}
# the world proof's class per entry (SHEET 1.4, W2; a rows world answers CreatureEventAI)
CLASS = {50109: "npc_frostbitten_bronze_soldierAI", 65100: "npc_infinite_dragonspawnAI", 65127: "npc_infinite_dragonspawnAI",
         65101: "npc_infinite_riftguardAI", 65102: "npc_infinite_riftweaverAI", 65103: "npc_infinite_whelpAI",
         65104: "npc_infinite_timeripperAI", 65105: "npc_infinite_riftlordAI", 65107: "npc_aqir_addAI", 65108: "npc_aqir_addAI",
         65109: "npc_aqir_addAI", 65110: "npc_swamp_mobAI", 65111: "npc_swamp_mobAI", 65112: "npc_swamp_mobAI", 65113: "boss_chronarAI",
         65114: "boss_harbingerAI", 65116: "boss_epochronosAI", 65117: "npc_shadeAI", 65118: "npc_shadeAI", 65119: "npc_shadeAI",
         65122: "npc_rotmawAI", 65124: "npc_mossheartAI", 65125: "npc_antnormiAI", 50117: "boss_chronormuAI", 50080: "boss_gerastraszAI",
         65130: "npc_logistical_officerAI"}

LUA_SV = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', "
    "'CHAT_MSG_SYSTEM', 'PLAYER_REGEN_DISABLED' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_REGEN_DISABLED' then trtCS = GetTime() "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, o = string.find(tostring(arg1), 'Orientation: ([%-%d%.]+)') if o then trtGO = tonumber(o) end "
    "if string.find(tostring(arg1), 'You changed HP', 1, true) then trtHP = GetTime() end "
    "else trtLog = (trtLog or '') .. ' | ' .. tostring(arg1) end end) end trtLog = '' return 'watch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtheard(t) return string.find(trtLog or '', t, 1, true) ~= nil end "
    "function trtsnap() trtSX = trtGX trtSY = trtGY trtSO = trtGO return 'snap ' .. tostring(trtSX) .. ' ' .. tostring(trtSY) end "
    "function trtmoved(tag, lim) if not (trtSX and trtGX and trtSY and trtGY) then return tag .. ' nogps' end "
    "local d = math.sqrt((trtGX - trtSX) * (trtGX - trtSX) + (trtGY - trtSY) * (trtGY - trtSY)) "
    "return tag .. ' moved=' .. ((d > lim) and 'yes' or 'no') .. ' d=' .. math.floor(d) end "
    "function trtpose(tag, lim, olim) if not (trtSX and trtGX and trtSY and trtGY and trtSO and trtGO) then return tag .. ' nogps' end "
    "local d = math.sqrt((trtGX - trtSX) * (trtGX - trtSX) + (trtGY - trtSY) * (trtGY - trtSY)) local o = math.abs(trtGO - trtSO) "
    "return tag .. ' moved=' .. ((d > lim) and 'yes' or 'no') .. ' turned=' .. ((o > olim) and 'yes' or 'no') "
    "end "
    "function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
    "function trthp0() trtH0 = UnitHealth('player') / UnitHealthMax('player') return 'h0=' .. math.floor(trtH0 * 100) end "
    "function trthr(tag) local r = UnitHealth('player') / UnitHealthMax('player') local q = r / trtH0 "
    "return tag .. ' ratio=' .. math.floor(r * 100) .. ' half=' .. ((q > 0.4 and q < 0.6) and 'yes' or 'no') end "
    "return 'helpers'")


UNBIND = ".instance unbind 269"
FALL_HOP = "FALLBACK, setup: %s (no shut door on the route); .go creature follows the live spot of a pathing unit"
IN_COMBAT = "return UnitAffectingCombat('target') and true or false"
PULL_FB = "FALLBACK: a GM hit pulls him only if the 10 s walk-in has not (the check comes before the say)"
SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (`.levelup` / `.modify` / `.die` / `.revive` take the server's selection)")
# r217: One died in bm-chronormu (Time Lapse 23310 at a+40: C++ i2 `hp- player 0/1349`, rows w1 `hp- player 0/500000 (-500000)`) and in
# bm-mossheart (Dredge Sickness 14535 / the moss: `hp- player 38/2399`, then `0/2699`): a stat-changing aura makes the core recompute his
# maximum health, so the `.modify hp 500000` of the heals is gone. With One dead the boss evaded (Chronormu asleep before CH7, Mossheart
# stealthed off before Push24). These two cards said `.god on` after head()'s old `.god off`; since head() keeps the profile's god in
# every card (SHEET 4), and the two still say it once more: their fight recomputes One's maximum health, so a heal cannot keep him alive.
GOD_ON = [SELF_PICK, w(0.5), say(".god on", "FALLBACK, setup: One cannot die: an aura of the fight resets his `.modify hp` maximum (r217); the fight is read, not survived"), w(1)]
BIG_HP = 500000
RW = "CreatureEventAI"


def cls(c):
    return [c, RW]


# ---------------------------------------------------------------- the same-level premise before a straight walk-in
# trt lint `straight-walk-in`: the pull's hold walks One in a straight line (`until` with `face = true` and CheckInteractDistance 2), with
# no navmesh, so a wall or a stair stops it (st-anastari at her ziggurat). Every pull of these cards starts where a hop or a summon put One
# beside the unit; the premise reads that he stands on the unit's own level there: setup_clear.at_subject's read and its marker
# (`same-level ok dz=<dz> d=<d>`), taken right after the hop or the summon that is already in the card (at_subject's own hop is the card's
# hop, so only the read is added here). One's z against the unit's within SC.DZ_MAX yd, his 2D distance within d_max yd; a failed read
# is `nelze posoudit`, never red. Nothing of the judged part changes: the read is GM reads in the Setup (or before the pull's first mark).
K = SC.kit(globals())
LEVEL_WALKER = 30.0  # yd: a walking unit (Mossheart's patrol) moves on while the reads run; the walk-in itself starts within this


def level_read(tag, what, spot=None, read_target=None, d_max=SC.D_MAX, after_what="the hop"):
    """The same-level premise where One stands (setup_clear.at_subject without its hop: the card's own hop or summon came before).
    `spot`: a still spawn's place; `read_target`: actions that select the unit (a walker, a summon), whose `.gps` is read first.
    Marks sl<tag> .. sl<tag>e. Returns (actions, checks)."""
    if (spot is None) == (read_target is None):
        raise SystemExit("level_read(%s): give the spot or the target read, one of them" % tag)
    mk = "sl" + tag
    acts = [mark(mk)]
    if read_target is not None:
        acts += list(read_target) + [
            lua("trtGX = nil trtGY = nil trtGZ = nil return 'subject read'", "the unit's own place: the GM `.gps` reads the selection"), w(0.3),
            say(".gps", "FALLBACK, a GM read: %s's place" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("trtUX = trtGX trtUY = trtGY trtUZ = trtGZ return 'subject at ' .. tostring(trtUX) .. ' ' .. tostring(trtUY) .. ' ' .. tostring(trtUZ)")]
        sx, sy, sz, have = "trtUX", "trtUY", "trtUZ", "trtUX and trtUY and trtUZ and "
    else:
        sx, sy, sz, have = "%g" % spot[0], "%g" % spot[1], "%g" % spot[2], ""
    acts += [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"),
             w(0.3), say(".gps", "FALLBACK, a GM read: One's place after %s" % after_what),
             until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
             lua("if not (%strtGX and trtGY and trtGZ) then return 'same-level noread' end "
                 "local dz = math.abs(trtGZ - %s) local d = math.sqrt((trtGX - %s) ^ 2 + (trtGY - %s) ^ 2) "
                 "local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                 "if dz < %g and d <= %g then return '%s ' .. t end return 'same-level off ' .. t" % (have, sz, sx, sy, SC.DZ_MAX, d_max, SC.SAME_LEVEL),
                 "the same-level read: One on %s's level (|dz| < %g) within %g yd (2D), so the pull's straight walk-in meets no stair or wall"
                 % (what, SC.DZ_MAX, d_max)),
             # r306 (w2-20261108-223532 bm-harbinger-pali): the mark right after the read stood 1 ms before the read's lua.log line (a tick's
             # time is taken before its actions; trt 880b3255 stamps marks by the wall clock); the wait keeps the line inside on any trt
             w(0.5), mark(mk + "e")]
    chk = [E(SC.SAME_LEVEL, "lua", after=mk, before=mk + "e", mn=1, premise=True,
             quote="same-level: One stands on %s's level (|dz| < %g yd) within %g yd of it after %s; otherwise the pull's straight walk-in "
                   "could meet a stair or a wall, not the subject (cannot judge)" % (what, SC.DZ_MAX, d_max, after_what))]
    return acts, chk


def level_at_spawn(guid, tag, name):
    """level_read after a hop to a spawn: a still spawn by its place, a walker (WALKERS) by its live `.gps` (LEVEL_WALKER yd)."""
    if guid in WALKERS:
        return level_read(tag, name, read_target=[pick_alive(name, every=0.5, mx=16)], d_max=LEVEL_WALKER,
                          after_what="the hop to %d" % guid)
    return level_read(tag, name, spot=sp(guid), after_what="the hop to %d" % guid)



# ---------------------------------------------------------------- names, spawns, the trash clear (SHEET 5.1; the SM rule)
def _names():
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature_template.sql")
    bs = chr(92)
    rxn = re.compile(r"\((\d+),\d+,\d+,\d+,\d+,\d+,'((?:[^'" + bs + bs + r"]|" + bs + bs + r".|'')*)'")
    want = {v[5] for v in SPAWN.values()} | set(MODULE_NAMES)
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature_template`" not in line:
                continue
            for m in rxn.finditer(line):
                if int(m.group(1)) in want:
                    out[int(m.group(1))] = m.group(2).replace(bs + "'", "'").replace("''", "'")
    return out


TRASH_NAME = _names()


# r223 (bm-dragonspawn i1-20261107-225551 Dragon2Pull / Dragon2Death): 65127's creature_template row has dynamic_flags 32
# (UNIT_DYNFLAG_DEAD, `SharedDefines.h:1332`); the core sends the template's flags (`Creature.cpp:726-728`), so the client reads the living
# 65127 as dead: UnitIsDead is true (benilla `unit.rs:136-140`, `ui_unit.rs:907-908`), TAB drops him (`scan.rs:236-239`) and One's swing is
# refused. The gate `not UnitIsDead('target')` never passed on him, TargetByName took the nearer corpse 2562835 of 65100 (the same name), no
# `.die` was said and `hp- 65127 0/` came 0x (it never came in any run). Such an entry is picked by its name AND its max health (UnitHealthMax
# has no dead gate; 65127 has 16524, the 65100 corpse 14220), and killed through the attacker acquire (no selection: his next swing selects
# him, `scan.rs:750-790`; no dead test there) with one flagged `.die` (UnitIsDead cannot end a loop on a dead-looking unit). DEADLOOK =
# {entry: max health} of the module's entries with `dynamic_flags & 32` in `sql/base` (a fixed health, health_min = health_max, asserted).
def _deadlook():
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature_template.sql")
    tok = re.compile(r"'(?:[^'\\]|\\.|'')*'|\(|\)|[^,()']+")
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature_template`" not in line:
                continue
            row, depth = None, 0
            for t in tok.findall(line.split(" VALUES ", 1)[1]):
                if t == "(":
                    depth += 1
                    if depth == 1:
                        row = []
                        continue
                elif t == ")":
                    depth -= 1
                    if depth == 0:
                        entry = int(row[0])
                        if entry in MODULE_NAMES and int(row[35]) & 32:
                            assert row[11] == row[12], "dead-looking %d has a health range %s..%s: no fixed max to gate on" % (entry, row[11], row[12])
                            out[entry] = int(row[12])
                        continue
                if depth == 1 and t.strip():
                    row.append(t.strip())
    return out


DEADLOOK = _deadlook()
assert DEADLOOK == {65127: 16524}, DEADLOOK  # r223: only 65127 among the module's entries (65100 has 0); a new one needs its own read
# the units no clear ever kills: the base units that carry no script and are not hostile trash (Medivh, the Drifting Avatar, the Temporal Dust,
# Epidamu, the Bronze Defenders), the Entity, and every module unit the cards read (a card that reads one kills it itself). r217: the Echo of
# Time 61318 is hostile trash after all (i1 18:40:06.134 `attack start by 61318 on player`, `start 25055 by 61318`, 22 yd from the old
# Dragonspawn pick; again at the Timeripper's spot): it is cleared like any trash.
NEVER = {66003, 50105, 61316, 61317, 61575, 65126, 65128, 65130}
# the spawns that walk or wander: hopped to after every standing spawn, and twice (SV round 1: a walker walks off its spawn)
WALKERS = {g for g, v in SPAWN.items() if v[3] > 0 or v[4] != 0}


def _group_members():
    """{member: leader} of `sql/base` creature_groups (map 269 spawns only)."""
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature_groups.sql")
    rx = re.compile(r"\((\d+),(\d+),[-\d.e]+,[-\d.e]+,(\d+)\)")
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature_groups`" not in line:
                continue
            for m in rx.finditer(line):
                ld, mb = int(m.group(1)), int(m.group(2))
                if ld in SPAWN and mb in SPAWN and mb != ld:
                    out[mb] = ld
    return out


# r201 (bs-rookery-egg, i2-20261107-110625): the Rage Talon Fire Tongue 10366 spawn 1068268 stands still in `creature` but is a
# formation member of the walker 1068257: it walked off its spawn with him, the arrival read found it gone and the trash premise
# `hp- 10366 0/` came 0x. A member of a walking leader's formation walks too.
WALKERS |= {mb for mb, ld in _group_members().items() if ld in WALKERS}
KILL_SEC = 7


def _paths():
    """{guid: [(x, y, z)]} of the waypoint paths (`sql/base` creature_movement) of the map-269 spawns."""
    path = os.path.join(os.path.dirname(ROOT), "sql", "base", "tw_world_creature_movement.sql")
    num = r"(-?[\d.]+(?:e-?\d+)?)"
    rx = re.compile(r"\((\d+),\d+,%s,%s,%s," % (num, num, num))
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature_movement`" not in line:
                continue
            for m in rx.finditer(line):
                g = int(m.group(1))
                if g in SPAWN:
                    out.setdefault(g, []).append((float(m.group(2)), float(m.group(3)), float(m.group(4))))
    return out


# r218 (bm-dragonspawn Dragon2Pull, i1 20:41:04.871 / i3 20:36:53.881 `attack start` by 0xf13000fe4c272f06): the waypoint walker 65100
# 2567942 spawns 63 yd from the Dragonspawn pick but its path (creature_movement, 19 points) passes 18 yd from it; the clear read only spawn
# points, so it lived, joined the second fight and, being named "Infinite Dragonspawn" like the 65127 boss, took the name-gated `.die`
# (i1 20:41:21.789 / i3 20:37:10.867 `hp- 65100 0/14220 [..272f06]`): the 65127 lived and `hp- 65127 0/` came 0x on both C++ worlds.
# A spawn now counts by its whole route: the spawn point and every waypoint of its own path or its formation leader's (a random wanderer's
# 5 yd radius is left to the 40 yd margin: no run shows one joining). The dragon clear gains 2567942 and the Riftguard walker 2567944
# (its path 37 yd from the pair); no other clear changes.
PATHS = _paths()
ROUTE = {g: [v[:3]] + PATHS.get(g, []) for g, v in SPAWN.items()}
for _mb, _ld in _group_members().items():
    ROUTE[_mb] = ROUTE[_mb] + PATHS.get(_ld, [])


def clear_list(foci, radius=40.0, drop=(), skip=()):
    """The trash spawns within `radius` yd (3D) of any focus by their route (ROUTE: the spawn and its waypoints), the farthest
    first from the last focus (the last hop leaves One near it)."""
    out = []
    for g, (x, y, z, _w, _m, e) in SPAWN.items():
        if e in NEVER or e in drop or g in skip:
            continue
        d = min(math.dist(p, f) for p in ROUTE[g] for f in foci)
        if d <= radius:
            out.append((math.dist((x, y, z), foci[-1]), g, e))
    out.sort(key=lambda t: (-t[0], t[1]))
    return [(g, e) for _d, g, e in out]



# ================================================================ places
OUT_LAND = (-8756.8, -4191.3, -209.4)  # map 1: the target of the way out (areatrigger_teleport 1629), 87 yd from 1632's centre (outside its 70 yd)
TRIG_IN = (-8799.19, -4115.16)  # areatrigger_teleport 1632, map 1, radius 70
WALK_IN = (-8769.0, -4169.4)  # 25 yd along the way to the trigger: 8 yd inside its radius
ENTRANCE = (-2002.5, 6575.3, -154.9)  # the target of 1632 (X1)
TRIG_OUT = (-2061.12, 6635.97)  # areatrigger_teleport 1629, map 269, radius 70, 84 yd from the entrance
WALK_OUT = (-2043.0, 6618.0)  # 26 yd from the entrance, 8 yd inside the radius
ENTITY = (-1591.57, 7106.07, 23.73)  # IN1: the Entity's summon place
# IN4: zone 2366's graveyard, where the core's undermap repop lands a player: `game_graveyard_zone` (945, 2366, 0) in sql/base
# (tw_world_game_graveyard_zone.sql:40), (145, 2366, 0) since sql/database_updates/world/20260803161618_world.sql:260 (a DELETE and a new
# list); WorldSafeLocs.dbc 145 "Caverns of Time" on map 1 (no 945 in the dbc); world_safe_locs_facing 945 and 145 both 4.9.
GRAVE = (-8453.4, -4690.7, -202.9)
GRAVE_TOL = 10.0
PYTHON_2562798 = 2562798
BOSS_TOL = 5.0


def sp(g):
    return SPAWN[g][:3]


def unit_at(guid):
    """(guid, entry, name, x, y, z) of a spawn."""
    x, y, z, _w, _m, e = SPAWN[guid]
    return (guid, e, TRASH_NAME[e], x, y, z)


def NM(entry):
    return TRASH_NAME[entry]


# ---------------------------------------------------------------- the trash clear (SHEET 5.1 table): CLEAR[key] = [(guid, entry)]
CLEAR, CLEAR_WHERE = {}, {}


def mk_clear(key, lst, where):
    CLEAR[key] = lst
    CLEAR_WHERE[key] = where


# r217: the old pick 2563141 is spawned dead (spawn_flags 128). 2562835 is the living still Dragonspawn with the fewest spawns within 40 yd
# (two more 65100 at 9 and 35 yd, which the clear kills; no base unit, no Echo of Time, 362 yd from the Riftguard pair).
DR_PICK = 2562835
RG_PAIR = 2562893  # the Riftguard pair 2562893 / 2562894
mk_clear("dragon", clear_list([sp(DR_PICK), sp(RG_PAIR)], 40.0, skip={DR_PICK, 2562893, 2562894}),
         "the Dragonspawn %d and the Riftguard pair %d / 2562894" % (DR_PICK, RG_PAIR))
mk_clear("weaver", clear_list([sp(2562899), sp(2562920)], 40.0, skip={2562899, 2562920}), "the Riftweaver 2562899 and the Rift-Lord 2562920")
mk_clear("whelp", clear_list([sp(2562907)], 40.0, skip={2562907}), "the Whelp 2562907")
mk_clear("timeripper", clear_list([(-1418.0, 6903.0, -138.0)], 40.0), "the Timeripper's spot -1418 6903 -138")
mk_clear("chronar", clear_list([sp(2562926)], 41.0, skip={2562926}), "Chronar 2562926 (the Riftguard 2562893 stands 40.3 yd off)")
mk_clear("epochronos", clear_list([sp(2562922)], 40.0, skip={2562922}), "Epochronos 2562922")
mk_clear("rotmaw", clear_list([sp(2577960)], 40.0, skip={2577960}), "Rotmaw 2577960")
mk_clear("mossheart", clear_list([sp(2577961)], 40.0, skip={2577961}), "Mossheart 2577961")
mk_clear("antnormi", clear_list([sp(2563178)], 40.0, skip={2563178}), "Antnormi 2563178")


def _swamp_pick(entry):
    """The still swamp spawn with the fewest other spawns within 40 yd (ties: the lowest guid)."""
    best = None
    for g, (x, y, z, wnd, mt, e) in sorted(SPAWN.items()):
        if e != entry or wnd or mt:
            continue
        n = sum(1 for g2, v in SPAWN.items() if g2 != g and math.dist(v[:3], (x, y, z)) <= 40.0)
        if best is None or n < best[0]:
            best = (n, g)
    return best[1]


PY_PICK, CR_PICK, TA_PICK = _swamp_pick(65110), _swamp_pick(65111), _swamp_pick(65112)
mk_clear("python", clear_list([sp(PY_PICK)], 40.0, skip={PY_PICK}), "the Swamp Python %d" % PY_PICK)
mk_clear("croc", clear_list([sp(CR_PICK)], 40.0, skip={CR_PICK}), "the Swamp Crocolisk %d" % CR_PICK)
mk_clear("tarantula", clear_list([sp(TA_PICK)], 40.0, skip={TA_PICK}), "the Swamp Tarantula %d" % TA_PICK)


# ---------------------------------------------------------------- the server's clear first, the per-spawn kill only where it cannot
# The owner, 2026-11-08: a Setup is the clear, then one teleport to the subject (with the same-level premise, level_read). The clear is the
# server's (`{ clear = { at, r } }`, setup_clear.clear_area: DoClear despawns the free hostile units within r yd, 3D, of the point, a whole free
# formation with them, no hop and no death; ServerTraceTest.cpp on fork/1181dev). Its circles are the generator's (setup_clear.aoe_cover): each
# unit of CLEAR[key] taken whole in one circle (a still or wandering spawn by its spawn, wander + 0.5 yd: GM on, nothing aggroes before the
# clear, which needs no hop; a waypoint walker by the sphere round its whole route, its own path and its formation leader's, + 6 yd), while
# every unit the card fights (CLEAR_KEEP: a still one with wander + 1 yd, a walker at every 2 yd of its route with 6.5 yd) and every
# NEVER-entry spawn (wander + 1 yd) stays CLEAR_MARGIN yd beyond r + its slack. A spawn no circle can take that way stands too near a unit
# the card fights: it keeps the old hop, the name-gated `.die` and its `hp-` read-back, said before the circles (a circle that reaches its
# corpse changes nothing). A circle that reaches a member of a kept unit's formation (DoClear would take the whole formation) is a generator
# error, and so is a Setup left with more than 6 `.go creature` (lint setup-size). The old way hopped to every spawn (a walker twice) and
# could hop again on a static spot ( item 5): lint setup-size counted 13 `.go` on bm-dragonspawn.
CLEAR_KEEP = {"dragon": (DR_PICK, 2562893, 2562894), "weaver": (2562899, 2562920), "whelp": (2562907,), "timeripper": (),
              "chronar": (2562926,), "epochronos": (2562922,), "rotmaw": (2577960,), "mossheart": (2577961,), "antnormi": (2563178,),
              "python": (PY_PICK,), "croc": (CR_PICK,), "tarantula": (TA_PICK,)}
CLEAR_R_MAX = 60.0
CLEAR_MARGIN = 3.0  # setup_clear.check_reach's own margin
_GM = _group_members()


# DoClear keeps every unit sCreatureLinkingMgr.IsLinkedEventTrigger answers for (Tie: K_LINK, the reply's `link` count; ServerTraceTest.cpp
# on fork/1181dev, CreatureLinkingMgr.cpp:246-261): a master by guid or by entry, and a slave whose own link carries a FLAG_TO_ flag
# (EVENT_MASK_TRIGGER_TO = FLAG_TO_AGGRO_ON_AGGRO 0x2 | FLAG_TO_RESPAWN_ON_EVADE 0x8 | FLAG_FOLLOW 0x200). No circle takes such a unit, so
# it goes to the per-spawn kill (the hop, the name-gated `.die`, its `hp-` read-back). `sql/base` creature_linking, map 269: 2562834 is the
# master of the Whelp 2562907 and of 2562836 / 2562914; 2562844 of the Riftweaver 2562899 and of 2565188; every map-269 link has flag 3 (aggro
# on aggro both ways), so a slave of the pulled unit or of a kept one joins the pull 1 s in. r308 (ddd06cb20, w1/w2-20261108-225044): the
# lint pass took only the masters out of the circles; the slaves 2562837 (of the Dragonspawn 2562835), 2562851, 2562881 (of the Riftguard
# 2562894), 2562914, 2562836, 2565188 and 2562893 were each answered `0 creatures cleared (kept ... link N ...)`, and 2562837 / 2562914 /
# 2565188 started an attack 1 s after the pull (bm-dragonspawn, bm-whelp, bm-riftweaver and their -pali twins red on both worlds; 2562881
# joined the Riftguard pull unread). A slave without a FLAG_TO_ flag is free to DoClear as long as its master is no boss to it
# (BossByDbGuid); the masters here are 65100 / 65101 trash, no boss.
LINK_TO_FLAGS = 0x0002 | 0x0008 | 0x0200  # EVENT_MASK_TRIGGER_TO (CreatureLinkingMgr.cpp:241)


def _link_kept():
    """The units DoClear keeps as K_LINK: ({guid} of the masters and the FLAG_TO_ slaves of `sql/base` creature_linking, {entry} of the
    masters and the FLAG_TO_ slaves of creature_linking_template on map 269)."""
    base = os.path.join(os.path.dirname(ROOT), "sql", "base")
    guids, entries = set(), set()
    with open(os.path.join(base, "tw_world_creature_linking.sql"), encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature_linking`" in line:
                for m in re.finditer(r"\((\d+),(\d+),(\d+)\)", line):
                    guids.add(int(m.group(2)))
                    if int(m.group(3)) & LINK_TO_FLAGS:
                        guids.add(int(m.group(1)))
    with open(os.path.join(base, "tw_world_creature_linking_template.sql"), encoding="utf-8", errors="replace") as f:
        for line in f:
            if "INSERT INTO `creature_linking_template`" in line:
                for m in re.finditer(r"\((\d+),269,(\d+),(\d+),\d+\)", line):
                    entries.add(int(m.group(2)))
                    if int(m.group(3)) & LINK_TO_FLAGS:
                        entries.add(int(m.group(1)))
    return guids, entries


LINK_KEPT, LINK_KEPT_ENTRIES = _link_kept()


# DoClear takes only the units hostile to the party (pass 2's `hostile(c)`: IsHostileTo(hostRef), or IsHostileToPlayers with no party; a unit
# that is not is dropped without a count, so its circle answers `0 creatures cleared` and the premise on the reply still passes). Hostile to
# a player is the FactionTemplateEntry rule (DBCStructure.h IsHostileTo): an enemy faction, or hostile_mask & the player's our_mask
# (FACTION_MASK_PLAYER 1 | ALLIANCE 2 | HORDE 4). NONHOSTILE = the CLEAR entries whose `sql/base` creature_template faction has neither:
# the Time Anomaly 50106 (faction 7) and the Snake 2914 (faction 190). They go to the per-spawn kill like a linked unit. r308/r309
# (bm-epochronos w2-20261108-225044 / w2-20261108-230958): the lint pass's three r7 circles over the anomalies 2562816 / 2562821 / 2562822
# answered `0 creatures cleared`, the anomalies lived within 25 yd of Epochronos, his Arcane Blast (black_morass_trash.cpp, 10 s timer,
# SelectRandomUnfriendlyTarget(nullptr, 25.f): a neutral unit is not friendly) picked them, the cast failed after CAST_OK reset the timer, and
# EP4 `start 24857 by 65116` came 0x (r309) where the green runs, whose Setup killed them (w2-20261108-184918 `hp- 50106 0/` 18:56:39.720,
# 18:56:42.615, 18:56:45.670), had it every 10 s.
def _nonhostile():
    base = os.path.join(os.path.dirname(ROOT), "sql", "base")
    tok = re.compile(r"'(?:[^'\\]|\\.|'')*'|\(|\)|[^,()']+")

    def rows(name, table):
        with open(os.path.join(base, name), encoding="utf-8", errors="replace") as f:
            for line in f:
                if "INSERT INTO `%s`" % table not in line:
                    continue
                row, depth = None, 0
                for t in tok.findall(line.split(" VALUES ", 1)[1]):
                    if t == "(":
                        depth += 1
                        if depth == 1:
                            row = []
                            continue
                    elif t == ")":
                        depth -= 1
                        if depth == 0:
                            yield row
                        continue
                    if depth == 1 and t.strip():
                        row.append(t.strip())

    want = {e for lst in CLEAR.values() for _g, e in lst}
    fac = {int(r[0]): int(r[16]) for r in rows("tw_world_creature_template.sql", "creature_template") if int(r[0]) in want}
    tpl = {int(r[0]): r for r in rows("tw_world_faction_template.sql", "faction_template")}
    out = {}
    for e, f in fac.items():
        r = tpl[f]  # id, faction_id, faction_flags, our_mask, friendly_mask, hostile_mask, enemy_faction1..4, friend_faction1..4
        if not int(r[5]) & 0x7 and not any(int(x) for x in r[6:10]):
            out[e] = f
    return out


NONHOSTILE = _nonhostile()
assert NONHOSTILE == {50106: 7, 2914: 190}, NONHOSTILE  # a new one needs its own read: is DoClear's skip the reason it lives?


def apart(g, e):
    """Why no circle can take the spawn: 'link' (DoClear's K_LINK keep), 'neutral' (DoClear's hostile skip), else None."""
    if g in LINK_KEPT or e in LINK_KEPT_ENTRIES:
        return "link"
    if e in NONHOSTILE:
        return "neutral"
    return None


def _route_points(g):
    """The places of a spawn's route, every 2 yd: its own waypoint path and its formation leader's (none for a still or wandering spawn)."""
    x, y, z = SPAWN[g][:3]
    out = []
    for path in (PATHS.get(g, []), PATHS.get(_GM.get(g), [])):
        pts = [(x, y, z)] + path if path else []
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(SC.d3(a, b) / 2.0))
            out += [tuple(a[q] + (b[q] - a[q]) * j / n for q in range(3)) for j in range(n + 1)]
    return out


def _route_units(g, whole=True):
    """(name, (x, y, z), slack) of a spawn: a still or wandering one at its spawn (wander + 0.5); a waypoint walker by its route, one sphere
    round the whole route (`whole`, + 6 yd) or every 2 yd of it (+ 6 yd)."""
    x, y, z, wd = SPAWN[g][:4]
    pts = _route_points(g)
    if not pts:
        return [("%d" % g, (x, y, z), wd + 0.5)]
    if not whole:
        return [("%d route %d" % (g, i), p, 6.0) for i, p in enumerate(pts)]
    c = tuple((min(p[q] for p in pts) + max(p[q] for p in pts)) / 2.0 for q in range(3))
    return [("%d" % g, c, max(SC.d3(c, p) for p in pts) + 6.0)]


def _clear_units(key, only=None):
    return [u for g, _e in CLEAR[key] if only is None or g in only for u in _route_units(g)]


def _clear_never(key):
    """The units no circle may reach: the card's own (CLEAR_KEEP) and the NEVER entries' spawns."""
    out = []
    for g in sorted(CLEAR_KEEP[key]):
        out += [(nm, p, s + 0.5) for nm, p, s in _route_units(g, whole=False)]
    out += [("never %d" % g, v[:3], v[3] + 1.0) for g, v in sorted(SPAWN.items()) if v[5] in NEVER]
    return out


def _cands(units, never):
    """The circle centres to try: each unit's own place, and points 2-8 yd beyond it straight away from the nearest kept unit (2D)."""
    out = []
    for _nm, p, _s in units:
        out.append(p)
        if never:
            q = min(never, key=lambda n: SC.d3(p, n[1]))[1]
            d = SC.d2(p, q)
            if d > 0.1:
                for t in (2.0, 4.0, 6.0, 8.0):
                    out.append((p[0] + (p[0] - q[0]) / d * t, p[1] + (p[1] - q[1]) / d * t, p[2]))
    return out


def _cover(key, guids):
    units = _clear_units(key, guids)
    never = _clear_never(key)
    return SC.aoe_cover("clear %s" % key, units, never, CLEAR_R_MAX, margin=CLEAR_MARGIN, cands=_cands(units, never))


_SPLIT = {}


def split_clear(key):
    """(circles [((x, y, z), r, [unit names])], kills [(guid, entry)]) of CLEAR[key]; see the block comment."""
    if key in _SPLIT:
        return _SPLIT[key]
    kills = []
    for g, e in CLEAR[key]:
        if apart(g, e):
            kills.append((g, e))
            continue
        try:
            _cover(key, {g})
        except SystemExit:
            kills.append((g, e))
    left = {g for g, _e in CLEAR[key]} - {g for g, _e in kills}
    circles = _cover(key, left) if left else []
    kept = set(CLEAR_KEEP[key])
    for at, r, _names in circles:
        for g, v in SPAWN.items():
            if SC.d3(at, v[:3]) > r:
                continue
            lead = _GM.get(g, g)
            mates = {lead} | {m for m, ld in _GM.items() if ld == lead}
            bad = sorted(mates & kept)
            if bad:
                raise SystemExit("clear %s: spawn %d within r %g of %s shares a formation with the kept %s" % (key, g, r, at, bad))
    hk = hops(key, kills)
    hop_n = sum(1 if g in WALKERS else 2 for gs, _es in hk for g in gs)
    die_n = sum(len(gs) for gs, _es in hk)
    if hop_n + 1 > SETUP_MAX_HOPS or die_n > SETUP_MAX_DIES:
        linked = [g for g, e in kills if apart(g, e) == "link"]
        neutral = [g for g, e in kills if apart(g, e) == "neutral"]
        if not linked and not neutral:
            raise SystemExit("clear %s: %d `.go creature` / %d `.die` left for the per-spawn kill (lint setup-size: %d with the one hop, %d `.die`)"
                             % (key, hop_n, die_n, SETUP_MAX_HOPS, SETUP_MAX_DIES))
        # r308/r309: the linked and the neutral units are the overflow (no circle can take them, see _link_kept / _nonhostile); the
        # card says so in `setup_reason`
        why = []
        if linked:
            why.append("%s %s creature_linking unit%s that the server's clear keeps (`.trace clear` replies `link N`, DoClear's K_LINK: a master "
                       "or a FLAG_TO_AGGRO_ON_AGGRO slave, flag 3 on map 269), and a slave of the pulled unit or of a kept one joins the pull "
                       "1 s in (r308)" % (", ".join(str(g) for g in linked), "is a" if len(linked) == 1 else "are", "" if len(linked) == 1 else "s"))
        if neutral:
            why.append("%s %s not hostile to players (faction %s), which the server's clear passes over without a count (DoClear's "
                       "`hostile(c)`; the reply still says `0 creatures cleared`), and a living one near the fight draws its casts (r309 "
                       "bm-epochronos: the Arcane Blast lost on the Time Anomalies)"
                       % (", ".join(str(g) for g in neutral), "is" if len(neutral) == 1 else "are",
                          " / ".join(sorted({str(NONHOSTILE[e]) for g, e in kills if g in neutral}))))
        SETUP_WHY[key] = ("the trash clear's per-spawn kill (SHEET 5.1): %s; no circle can take %s, so each dies by its own "
                          "`.go creature` hop and a name-gated `.die` (%d `.go creature` with the one hop to the subject, %d `.die`)"
                          % ("; ".join(why), "it" if len(linked) + len(neutral) == 1 else "them", hop_n + 1, die_n))
    _SPLIT[key] = (circles, kills)
    return _SPLIT[key]


SETUP_MAX_HOPS, SETUP_MAX_DIES = 6, 3  # trt lint setup-size (lint.rs SETUP_MAX_HOPS / SETUP_MAX_DIES)
SETUP_WHY = {}


def setup_reason(key):
    """The card's `setup_reason` when the per-spawn kill of CLEAR[key] passes lint setup-size's limits (only the linked units may), else None."""
    split_clear(key)
    return SETUP_WHY.get(key)


# ---------------------------------------------------------------- the way in / out
def stage_out():
    """Onto map 1 at the landing of the way out (outside 1632's radius), the unbind from outside, the marks out, in. Returns (actions, checks)."""
    acts = [say(".go xyz %g %g %g 1" % OUT_LAND, "FALLBACK, setup: onto the Tanaris landing of the way out, 87 yd from the trigger 1632"), w(6),
            until("return not IsInInstance()", every=1, mx=30, mk="out"),
            say(UNBIND, "from outside: the next entry is a new instance"),
            wait_for("chat", "instances unbound: ", 10),
            mark("in")]
    chk = [E("instances unbound: ", "chat", after="out", within=12, mn=1, premise=True,
             quote="the unbind answered from outside the Morass: the entry is a new instance; otherwise the card cannot judge")]
    return acts, chk


def walk_in(mk="s"):
    """The walk into 1632 (the mark `s` before it), then X1: the map and the place the trigger put One at. Returns (actions, checks)."""
    acts = [mark(mk), walk_to(WALK_IN[0], WALK_IN[1], "a player's walk into the area trigger 1632 (it fires 70 yd from its centre)"), w(3),
            lua("if not IsInInstance() then SendChatMessage('.go xyz %g %g %g 269', 'SAY') return 'in=hop' end return 'in=walked'" % ENTRANCE,
                FALL_HOP % "the walk did not enter the trigger 1632 (the card is not about the walk): the trigger's own target"),
            until("return IsInInstance() and true or false", every=1, mx=30), w(5),
            mark("gp0"), say(".gps", "FALLBACK, a GM read: the map the entrance put One on"), wait_for("chat", "Map: ", 20, after="gp0"), w(0.5)]
    chk = [E("Map: 269 (", "chat", after="gp0", within=22, mn=1, premise=True,
             quote="X1: the way in takes One into map 269; otherwise the card cannot judge"),
           E("X: -2002.5", "chat", after="gp0", within=22, mn=1,
             quote="X1: and puts him at the trigger's target -2002.5 6575.3 -154.9 (`areatrigger_teleport` 1632, from the walk at -8769 -4169.4)"),
           E("Y: 6575.29", "chat", after="gp0", within=22, mn=1, quote="X1: Y 6575.3 (the float32 prints 6575.299805)")]
    return acts, chk


def enter_map():
    a1, c1 = stage_out()
    a2, c2 = walk_in()
    return a1 + a2, c1 + c2


def bm_head(pal=False, god_off=False):
    """head() and, for a card that needs mana or a cast-time spell, One's class read (SHEET 4, lab question 7.2). `god_off`: head()."""
    acts, chk = head(god_off)
    if pal:
        acts += [mark("cl"), lua("return 'class=' .. UnitClass('player')", "One's class: a Paladin has mana and a cast-time spell (SHEET 4)"), w(1)]
        # r217: the lab's One is a Warrior on every world (lua `class=Warrior`); a Setup premise made the whole card red. The class is now
        # recorded here, and only the clauses that need a Paladin (RG4, AN4, WH3) are guarded by `when = class=Paladin`, read in their own window.
        chk += [E("class=", "lua", after="cl", within=3, mn=0, mx=1,
                  quote="recorded, not asserted: One's class (UnitClass; SHEET 4, lab question 7.2). RG4, AN4 and WH3 need a Paladin (mana, a cast-time "
                        "spell, `Unit::IsCaster`); on any other class they are n/a (`when`), the rest of the card is judged")]
    return acts, chk


def proof_unit(name, entry, classes, tag=""):
    acts = lab_proof(name, tag)
    chk = w2_sv(classes, name, tag)
    chk.append(E("seen %d hp" % entry, after="in", before="su", mn=1, premise=True,
                 quote="a new instance: the wire's first look at %s; otherwise cannot judge" % name))
    return acts, chk


def summon(entry, mk="n", where="One's feet", cmd=None):
    """A GM summon of an entry with no spawn (GM on; SHEET 5.1): the mark `mk`, `.npc summon`, the wire's `seen`. Returns (actions, checks)."""
    acts = [mark(mk), say(cmd or ".npc summon %d" % entry,
                          "FALLBACK, setup: %s %d has no spawn in sql/base (SHEET 1.1, BM2 item 19): summoned at %s with GM on" % (NM(entry), entry, where)), w(3)]
    chk = [E("seen %d hp" % entry, after=mk, within=8, mn=1, premise=True,
             quote="the summon brought %s %d (it has no spawn, SHEET 1.1); otherwise cannot judge" % (NM(entry), entry))]
    return acts, chk


def proof_summoned(name, entry, tag=""):
    """W2 at a summoned unit (the summon's `seen` is its own premise). Returns (actions, checks)."""
    return lab_proof(name, tag, hmax=DEADLOOK.get(entry)), w2_sv(cls(CLASS[entry]), name, tag)


def bm_setup(text, key=None, unit=None, classes=None, pal=False, pre=(), pre_chk=(), post=(), post_chk=(), back=True, god_off=False):
    """Setup: head, the way in, [the trash clear `key`], [a hop to the unit (guid, entry, name, ...) and the world proof there, a step back], post."""
    acts, chk = bm_head(pal, god_off)
    a2, c2 = enter_map()
    acts += a2
    chk += c2
    acts += list(pre)
    chk += list(pre_chk)
    if key and CLEAR.get(key):
        a3, c3 = trash_clear(key)
        acts += a3
        chk += c3
    if unit:
        guid, entry, name = unit[0], unit[1], unit[2]
        acts += hop(guid, "%s's spawn (%d)" % (name, guid))
        la, lc = level_at_spawn(guid, "0", name)
        acts += la
        chk += lc
        if classes:
            a4, c4 = proof_unit(name, entry, classes)
            acts += a4
            chk += c4
        if back:
            acts += back_off(name)
    acts += list(post)
    chk += list(post_chk)
    return setup_step(text, acts, chk)


def tw(entry, spell, p0, span, q, mn=1, **kw):
    return T(att(entry), "start %d by %d" % (spell, entry), p0, span, q, mn=mn, **kw)


def out_kill(name, entry, text, checks=(), pre=(), hold=5, step="Death", die=True):
    """The gated kill after the windows (rejoin, `.die` said only on a living target, the end mark `de`); the premise: the unit died."""
    acts = list(pre) + rejoin(name) + boss_kill(name, entry, hold=hold, die=die) + [MELEE_OFF]
    chk = [E("hp- %d 0/" % entry, after="d", before="de", mn=1, premise=True,
             quote="the gated GM kill landed (FALLBACK); otherwise cannot judge")] + list(checks)
    return Step(step, text, acts, chk)


def push_step(name, entry, pct, n, checks, text, step, wait=3.5, healit=True, plain=False):
    """A health push to pct % (marks h<n>, h<n>e, h<n>x), One healed before it, melee held while it lands."""
    a = ([mark("lo%d" % n)] + heal() if healit else []) + rejoin(name) + push_window(name, pct, n, plain=plain, wait=wait) + [MELEE_OFF]
    c = [E("hp- %d " % entry, after="h%d" % n, before="h%dx" % n, mn=1, premise=True,
           quote="the push landed (a hit on %s); otherwise cannot judge" % name)] + list(checks)
    return Step(step, text, a, c)


def est_of(base, *keys):
    return base + sum(clear_est(k) for k in keys if CLEAR.get(k))


# ================================================================ the cards
def card_instance():
    py = unit_at(PYTHON_2562798)
    name = py[2]
    sa, sc = bm_head()
    a, c = stage_out()
    setup = setup_step("Setup: onto map 1 at the landing of the way out, the unbind from outside (a new instance, SHEET 5.1)", sa + a, sc + c)
    wa, wc = walk_in()
    walk = Step("WalkIn", "One walks into the area trigger 1632 as a player: the entrance (X1)", wa, wc)
    a = [mark("e0")] + hop(PYTHON_2562798, "the Swamp Python %d, the module unit nearest the Entity (W2 is read here, 72 yd off)" % PYTHON_2562798)
    a += lab_proof(name)
    a += [say(".go xyz %g %g %g 269" % ENTITY, "FALLBACK, setup: the Entity's summon place, no door on the route"), w(5), mark("in1"),
          say(".npc near 30", "FALLBACK, a GM read: every creature within 30 yd of the Entity's place"), w(2)] + barrier("nb1") + [mark("en1")]
    c = w2_sv(cls("npc_swamp_mobAI"), name) + [
        E("X: ", "chat", after="in1", before="en1", mn=1, premise=True, quote="a `.gps` reply follows the `.npc near` read (the chat log is alive in the window, so a missing 66003 line is read, not assumed)"),
        E("seen 66003", after="e0", before="en1", mn=1, mx=1,
          quote="IN1: the first player in: one An Unknown Entity 66003 (`inst:22-33` / 269003 under 10026909, `rows:533-534`, D1: the map or the first "
                "player summons it): `seen 66003` once from the arrival to the read"),
        E("entry 66003,", "chat", after="in1", before="en1", mn=1, mx=1,
          quote="IN1: and exactly one 66003 within 30 yd of its place (`.npc near 30`)")]
    entity = Step("Entity", "A hop to the Swamp Python for W2, then to the Entity's place: exactly one An Unknown Entity (IN1)", a, c)

    def out_and_in(tag, wait_out, back_at):
        """The way out by 1629 (x<tag>), the read on map 1, the way in again (r<tag>) and the Entity's place read (in<tag>)."""
        acts = [say(".go xyz %g %g %g 269" % ENTRANCE, "FALLBACK, setup: the entrance, 84 yd from the trigger 1629's centre"), w(4),
                mark("x" + tag), walk_to(WALK_OUT[0], WALK_OUT[1], "a player's walk into the area trigger 1629 (it fires 70 yd from its centre)"), w(3),
                lua("if IsInInstance() then SendChatMessage('.go xyz %g %g %g 1', 'SAY') return 'out=hop' end return 'out=walked'" % OUT_LAND,
                    FALL_HOP % "the walk did not enter the trigger 1629 (the card is not about the walk): the trigger's own target"),
                until("return not IsInInstance()", every=1, mx=30), w(1.5),
                mark("go" + tag), say(".gps", "FALLBACK, a GM read: the map the way out put One on"), wait_for("chat", "Map: ", 20, after="go" + tag), w(1)]
        chk = [E("Map: 1 (", "chat", after="go" + tag, within=22, mn=1, premise=True, quote="X2: the way out takes One to map 1; otherwise cannot judge"),
               # r217: the client prints the float32 in full, "X: -8756.799805" (i1 18:40:31.780, 18:41:04.761): "X: -8756.8" never matched.
               E("X: -8756.79", "chat", after="go" + tag, within=22, mn=1,
                 quote="X2: at the target of the trigger 1629, -8756.8 -4191.3 -209.4 (`areatrigger_teleport` 1629; the float32 prints -8756.799805)")]
        acts += [w(wait_out), mark("r" + tag),
                 walk_to(WALK_IN[0], WALK_IN[1], "a player's walk into 1632 again (back in at x+%s)" % back_at), w(3),
                 lua("if not IsInInstance() then SendChatMessage('.go xyz %g %g %g 269', 'SAY') return 'in=hop' end return 'in=walked'" % ENTRANCE,
                     FALL_HOP % "the walk did not enter 1632 again (the card is not about the walk): the trigger's own target"),
                 until("return IsInInstance() and true or false", every=1, mx=30), w(4),
                 say(".go xyz %g %g %g 269" % ENTITY, "FALLBACK, setup: the Entity's place, no door on the route"), w(5), mark("in" + tag),
                 say(".npc near 30", "FALLBACK, a GM read: every creature within 30 yd of the Entity's place"), w(2)] + barrier("nb" + tag) + [mark("en" + tag)]
        return acts, chk
    a, c = out_and_in("2", 0.5, "8 s")
    c += [E("X: ", "chat", after="in2", before="en2", mn=1, premise=True, quote="a `.gps` reply follows the `.npc near` read (the chat log is alive in the window)"),
          E("entry 66003,", "chat", after="in2", before="en2", mn=1, mx=1,
            quote="IN2: out and back in within the unload delay (the way out at x2, in again 8 s later): still exactly one An Unknown Entity "
                  "(the map keeps its instance script / slot 0 is 1: 10026909 false)")]
    outin = Step("OutIn", "One walks out by 1629 and back in by 1632 at once: still one Entity (X2, IN2)", a, c)
    a, c = out_and_in("3", 45, "55 s")
    c += [E("X: ", "chat", after="in3", before="en3", mn=1, premise=True, quote="a `.gps` reply follows the `.npc near` read (the chat log is alive in the window)"),
          E("entry 66003,", "chat", after="in3", before="en3", mn=1, mx=1,
            quote="IN3: out, 45 s on map 1 (the instance unloads after Instance.UnloadDelay 20 s) and in again: exactly one Entity again (a new map, "
                  "`Initialize` again / slot 0 transient, flags 4, back to 0 at load, `ObjectMgr.h:674-683`, `InstanceData.cpp:85-96`)")]
    reload = Step("Reload", "One leaves the instance for 45 s, longer than the unload delay, and comes in again: one Entity again (X2, IN3)", a, c)
    # IN4 (BM2 item 21, ecc873f73; rows bm-rows-r2; REVIEW-bm2 C3): the core's undermap rule owns the fall. In zone 2366 `ZFelldownLimit`
    # is -250 (`Player.cpp:8214-8222` UpdateZone); the movement packet below it takes half of One's health (`MovementHandler.cpp:1143-1154`,
    # EnvironmentalDamage DAMAGE_FALL_TO_VOID, health / 2, none for a GM), logs "[UNDERMAP/Teleport]" (:1169) and repops him alive at the
    # zone's graveyard (:1170, `Player::RepopAtGraveyard`): GRAVE on map 1. The log line comes before the repop and prints even when no grave
    # is found (C3), so the clauses read where One lands (the `.gps` after the landing) and his health from the landing on (the lowest
    # UnitHealth the client sees once out of the instance, an OnUpdate record: a regeneration tick after the landing cannot hide the half).
    # r217 (before item 21): i1 landed on map 1 0.08 s after the hop; i3 read the entrance on 269 (the old module check's place).
    fall_arm = ("if not trtFL then trtFL = CreateFrame('Frame') trtFL:SetScript('OnUpdate', function() if trtFLon and not IsInInstance() then "
                "local h, m = UnitHealth('player'), UnitHealthMax('player') if h and m and h > 0 and m > 0 and (not trtFLh or h < trtFLh) then "
                "trtFLh = h trtFLm = m end end end) end trtFLh = nil trtFLm = nil trtFLon = true trtGX = nil trtGY = nil return 'fall armed'")
    fall_read = ("trtFLon = nil if trtFL then trtFL:SetScript('OnUpdate', nil) end local d = nil if trtGX and trtGY then d = math.sqrt((trtGX - (%g)) * (trtGX - (%g)) + (trtGY - (%g)) * (trtGY - (%g))) end "
                 "return 'in4 land=' .. (d and ((d <= %g) and 'near' or 'far') or 'nogps') .. ' d=' .. (d and math.floor(d) or -1) "
                 ".. ' hp=' .. ((trtFLh and trtFLm and trtFLh * 10 <= trtFLm * 6) and 'half' or 'over') .. ' h=' .. tostring(trtFLh) .. '/' .. tostring(trtFLm) "
                 ".. ' dead=' .. (UnitIsDeadOrGhost('player') and 'yes' or 'no')") % (GRAVE[0], GRAVE[0], GRAVE[1], GRAVE[1], GRAVE_TOL)
    a = [say(".gm off", "FALLBACK, setup: One is a player below the map (IN4 reads a player; a GM takes no fall damage, `Player.cpp` EnvironmentalDamage)"),
         w(1), say(".gm visible on"), w(1),
         mark("fh"), lua("return trthp0()", "One's health before the fall (full: the card's `.modify hp 500000`, no fight since)"), w(0.5),
         lua(fall_arm, "the landing record: from the first frame out of the instance, the lowest health the client sees; the `.gps` parse cleared"), w(0.5),
         mark("f0"), say(".go xyz %g %g -290 269" % (ENTITY[0], ENTITY[1]),
                         "FALLBACK, setup (IN4's premise, lab question 7.5): One at z -290, below zone 2366's undermap limit z -250; "
                         "floor-ok: under the map on purpose, IN4's undermap fall"),
         until("return (not IsInInstance()) and trtFLh ~= nil", every=0.5, mx=60), w(2), mark("gf"),
         # REVIEW-bm-in4 C2: benilla leaves the instance at SMSG_NEW_WORLD, but acks the worldport only after the ground settles (up to
         # 6 s) and the core drops chat until the ack (`WorldSession.cpp:519-523`): the `.gps` is said again until its reply is parsed.
         until("return trtGX ~= nil", every=2, mx=8, sayc=".gps", c="FALLBACK, a GM read: where the fall put One (said again until it answers)"),
         w(0.5),
         mark("fr"), lua(fall_read, "IN4's read: One's distance from the graveyard (the `.gps` reply), his lowest health since the landing")]
    c = [E("h0=100", "lua", after="fh", within=3, mn=1, premise=True,
           quote="One is at full health before the fall (UnitHealth / UnitHealthMax); otherwise the half cannot be judged"),
         E("Map: 1 (", "chat", after="gf", within=30, mn=1,
           quote="IN4: the fall takes One off the Morass to map 1 (the core's undermap repop, `MovementHandler.cpp:1143-1170`, BM2 item 21: "
                 "the module's -281 check and the rows' 269001 are gone)"),
         E("in4 land=near", "lua", after="fr", within=5, mn=1,
           quote="IN4: One lands within %g yd of zone 2366's graveyard %g %g on map 1 (`game_graveyard_zone` 945 in sql/base, 145 since "
                 "20260803161618_world.sql, WorldSafeLocs.dbc 145 Caverns of Time; `Player::RepopAtGraveyard`), not on map 269 (REVIEW-bm2 C3)"
                 % (GRAVE_TOL, GRAVE[0], GRAVE[1])),
         E("hp=half", "lua", after="fr", within=5, mn=1,
           quote="IN4: and with about half of his maximum health from the landing on, at most 60 % (EnvironmentalDamage health / 2, "
                 "`MovementHandler.cpp:1149-1154`; the lowest UnitHealth seen out of the instance; the margin keeps a regeneration tick at the "
                 "landing from reading over, REVIEW-bm-in4 C3)"),
         E("dead=no", "lua", after="fr", within=5, mn=1, quote="IN4: alive (the fall halves, it does not kill a player at full health)"),
         E("[UNDERMAP/Teleport]", "console", after="f0", within=12, mn=1,
           quote="IN4: the core's undermap rule is what moved One (the console line, `MovementHandler.cpp:1169`); alone it proves no landing, "
                 "it is logged before the repop (REVIEW-bm2 C3)")]
    fall = Step("Fall", "One falls below the map: the core lands him at the Caverns of Time graveyard on map 1 with about half his health (IN4)", a, c)
    hd = ("Measures W2 (at the Swamp Python 2562798, the module unit nearest the Entity; W3 recorded), X1, X2, IN1-IN4. IN5 (a restart) and SN1 "
          "(no sound packet in wire.log, lab question 7.1) are not read. Nothing is cleared: the two Time Anomalies 50106 within 40 yd of the Entity "
          "are base units with no script (SHEET 5.1). The trigger 1632 is walked into from the landing of the way out (87 yd from its centre; the "
          "SHEET's staging point -8780 -4125 is 21 yd from the centre, inside the 70 yd radius, and a `.go xyz` there would take the trigger without "
          "a walk); the walk is a player's, the marked hop only if it did not enter.")
    add("bm-instance", "_events", "The Black Morass: the instance -- one Entity, out and in, the unload, the fall (IN1-IN4, X1, X2)",
        finish(setup, [walk, entity, outin, reload, fall]), 260, "both", [hd], trash="keep",
        trash_why="nothing is cleared: the Entity's place has two Time Anomalies 50106 (base, no script) within 40 yd and nothing hostile (SHEET 5.1); "
                  "the card reads `seen 66003` and `.npc near 30` only")


def card_soldier():
    e = 50109
    name = NM(e)
    sa, sc = bm_head()
    a, c = enter_map()
    setup = setup_step("Setup: a new Black Morass instance, the way in by the trigger 1632 (X1)", sa + a, sc + c)
    # r217 C++ i1: no plea at all in SO2's window and none in the client's chat log. The C++ `MoveInLineOfSight` (`tra:48-50`) asks
    # neither GM nor hostility, and the core calls it for every unit the soldier can see (`GridNotifiersImpl.h:63-67`): the summon at a
    # visible GM's feet spent the once-per-Reset plea before the client knew the unit. The rows' OOC LOS event waited for GM off. The
    # summon is now made with GM invisible (no unit sees One, no `MoveInLineOfSight`) until the walk away; GM_OFF makes him visible at 20 yd.
    a, c = summon(e, "n", "the entrance")
    a = [say(".gm visible off", "FALLBACK, setup: the soldier must not see One before the Plea step (r217: the C++ plea went off at the summon)"), w(1)] + a
    pa, pc = proof_summoned(name, e)
    # r217: `sohp=none` on both modes: the proof's last action clears the target; the soldier is picked again before the read.
    # (lint straight-walk-in): Touch walks in from 8 yd; the summon stands at One's feet, read here as the same-level premise.
    la, lc = level_read("n", name, read_target=[pick(name, every=0.5, mx=8)], after_what="the summon at One's feet")
    c = c + lc
    a += pa + la + [pick(name, every=0.5, mx=8), w(0.5), mark("so"), lua("local m = UnitHealthMax('target') if not m or m < 1 then return 'sohp=none' end return 'sohp=' .. "
                              "((UnitHealth('target') * 100 / m <= 1) and 'low' or 'high')", "SO1: the soldier's health as the client sees it (a raw percent)"),
               w(1), mark("soe"), w(0.5),
               walk_to(ENTRANCE[0] + 20, ENTRANCE[1], "a player's walk 20 yd away from the soldier (the summon put him at One's feet)"), w(1)]
    c = c + pc + [E("sohp=low", "lua", after="so", before="soe", mn=1,
                    quote="SO1: he lies as dead at 1 hp (`tra:28-34` / 5010901, `rows:159`): UnitHealth('target') at most 1 % of its maximum")]
    summ = Step("Summon", "50109 is summoned at the entrance (no spawn), W2 is read, he lies at 1 hp (SO1)", a, c)
    plea_texts = ["end with my life", "AT LAST", "Careful with the drake", "This is suicide", "handle this suffering anymore"]
    a = [mark("q")] + list(GM_OFF) + [walk_to(ENTRANCE[0] + 8, ENTRANCE[1], "a player's walk from 20 yd to 8 yd of the soldier (inside his 12 yd)"), w(5), mark("qe")]
    c = [chat(plea_texts[0], "q", "SO2: a player within 12 yd: one of his five pleas, once (`tra:48-88`, no LOS check, once per Reset / 5010904, `rows:162`, "
              "`rows:307-308`, generic 269004 / 269005), in q..q+8", before="qe", any_=plea_texts[1:])]
    plea = Step("Plea", "One walks from 20 yd to 8 yd of the soldier: one plea (SO2)", a, c)
    a = [mark("p2"), walk_to(ENTRANCE[0] + 20, ENTRANCE[1], "a player's walk away again (the plea comes once per Reset)"), w(1),
         walk_to(ENTRANCE[0] + 8, ENTRANCE[1], "and back to 8 yd"), w(3)] + gps_probe("p2g") + [mark("p2e")]
    c = [F(plea_texts[0], "chat", after="p2", before="p2e", any_=plea_texts[1:],
           quote="SO2: and no second plea after going away and coming back (`tra:48-88` once per Reset / 5010904): p2..p2e holds a `.gps` reply, so the "
                 "silence is read")]
    again = Step("Again", "One walks away to 20 yd and back to 8 yd: no second plea (SO2)", a, c)
    a = engage_here(name, e, first="hp- %d 0/" % e) + [w(3), mark("ae")]
    # r217: his death came at the swing (i1 18:48:05.180, i3 18:37:07.883), the mark `a` 14 s later (the pull's grace loop waits for a
    # combat that the shatter ends at once): the window is p..ae.
    c = [E("hp- %d 0/" % e, after="p", before="ae", mn=1, quote="SO3: touched: his death (`tra:40-45` / 5010903, `rows:161`, `rows:304-306`) in p..ae (the swing kills him at once)"),
         chat("shatters as soon as you try to touch it", "p", "SO3: and the shatter emote (`tra:43` / broadcast 269001) in p..a+3", before="ae")]
    touch = Step("Touch", "One's swing touches him: the shatter emote and his death (SO3)", a, c)
    hd = ("Measures W2 (at the summoned soldier; W3 recorded), X1, SO1-SO3. SO4 (an evade) is U: he dies at his first aggro. 50109 has no spawn (SHEET "
          "1.1): `.npc summon` at the entrance with GM on; the walk-away and the pleas are played (GM off for Plea, Again and Touch).")
    add("bm-soldier", "_dungeon", "The Black Morass: the Frostbitten Bronze Soldier -- lies at 1 hp, pleads once, shatters (SO1-SO3)",
        finish(setup, [summ, plea, again, touch]), 120, "both", [hd], trash="keep",
        trash_why="nothing is cleared: nothing stands within 40 yd of the entrance (the nearest 65128 / 65126 at 173 yd, SHEET 5.1)")



# ================================================================ primitives of the fight cards
def _q(rid, what, a, b, anchor="a"):
    return "%s: %s, in %s+%g..%s+%g" % (rid, what, anchor, a, anchor, b)


def _al(entry, al):
    return al or att(entry)


def Wn(rid, entry, spell, a, b, what, since="p", anchor="a", anc=None, al=None, **kw):
    """A cast window a+a..a+b: `start <spell> by <entry>`, anchored on the first `attack start` of `anc` (or the line `al`) after the mark `since`."""
    mn = kw.pop("mn", 1)
    return T(_al(anc or entry, al), "start %d by %d" % (spell, entry), a, b - a, _q(rid, what, a, b, anchor), since=since, mn=mn, **kw)


def Wa(rid, entry, who, spell, a, b, what, since="p", anchor="a", anc=None, al=None, **kw):
    """An aura window: `aura+ <who> <spell>` (who: `player` or an entry)."""
    mn = kw.pop("mn", 1)
    return T(_al(anc or entry, al), "aura+ %s %d" % (who, spell), a, b - a, _q(rid, what, a, b, anchor), since=since, mn=mn, **kw)


def Wc(rid, entry, text, a, b, what, since="p", anchor="a", anc=None, al=None, **kw):
    """A chat window (a say, a yell, an emote, a whisper)."""
    mn = kw.pop("mn", 1)
    return T(_al(anc or entry, al), text, a, b - a, _q(rid, what, a, b, anchor), since=since, mn=mn, log="chat", **kw)


def Rec(rid, text, a, b, since, what, mx=1, before=None):
    """A chance line, recorded: it may come once or not at all (min 0). `before`: the window runs to that mark instead of `within` b s
    (r243: a min-0 chat clause is judged only on a chat log that has a line in the window, judge.rs:2495-2511; the death windows end at de<tag>,
    after the kill's `.gps` barrier reply)."""
    return E(text, "chat", after=since, within=(None if before else b), before=before, mn=0, mx=mx, quote="%s: %s (recorded: a chance line, not asserted)" % (rid, what))


def Hs(n, text, quote, log="wire", **kw):
    """A window between a push's marks h<n> and h<n>x."""
    mn = kw.pop("mn", 1)
    return E(text, log, after="h%d" % n, before="h%dx" % n, mn=mn, quote=quote, **kw)


def pull_at(tag, name, entry, hold, checks, text, step="Pull", trash=None, drop=(), first=None, heal_at=(), mids=(), own=None):
    """The pull as a player with the marks p<tag> / a<tag> / pe<tag>; `mids`: [(seconds after the combat start, actions)]; held to a+hold."""
    mk, ma, pe = "p" + tag, "a" + tag, "pe" + tag
    acts = engage_here(name, entry, mk=mk, ma=ma, first=first)
    ev = [(t, heal()) for t in heal_at] + [(t, list(m)) for t, m in mids]
    for t, ac in sorted(ev, key=lambda x: x[0]):
        acts += [hold_until("trtA", t)] + ac
    acts += [hold_until("trtA", hold), mark(pe)]
    chk = [E(first or att(entry), after=mk, before=pe, mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % name)]
    if trash:
        chk.append(no_trash(trash, mk, pe, drop, own, entry))
    return Step(step, text, acts, chk + list(checks))


def kills(names, tag="", hold=5):
    """The gated `.die` kills of the named units one after the other (names: [(name, entry)]); marks d<tag> .. de<tag>."""
    acts = [mark("d" + tag)]
    for i, (nm, e) in enumerate(names):
        acts += kill_named(nm, e, hold if i == len(names) - 1 else 1, die=True)
    # r243 (bm-dragonspawn-pali i3-20261108-041411): a min-0 chat clause in the death window (DS2, RG2, RW2, RL2) is judged only on a chat
    # log that has a line there (judge.rs:2495-2511); the barrier's `.gps` reply is that line.
    return acts + barrier("kb" + tag, "FALLBACK, a GM read: the chat speaks inside the death window (a chance line's absence needs a live log)") + [mark("de" + tag)]


def acquire_kills(name, entry, n, tag, hold=1):
    """r243 (bm-harbinger-pali i1-20261108-041412): a by-name pick takes the nearest corpse of the name and TAB stays on the on-screen boss
    (benilla scan.rs:112-118), so 2 of 5 larvae died. The pick is the attacker acquire (scan.rs:751-790): the selection is cleared and the
    next swing at One selects its attacker; another attacker (the boss) is let go and the wait goes on. One `.die` per unit.

    r299 (bm-harbinger-pali C++ i1-20261108-212700, core 80b7bf9e): 4 of 5 larvae died; the fifth, 0xf13000fe5b7a167d, swung at One every
    2 s from the step's start (21:30:59.084) to its end (del 21:31:15) and was never selected: the Harbinger swung at One 0.15-0.35 s before
    each of its swings (21:31:00.734 / 01.085, 02.735 / 03.085 ... 14.961 / 15.145), his swing took the empty selection first, and the
    poll that let him go came every 0.5 s, so at each larva swing the boss was still selected (no acquire while something is). Two's Cleave
    20569 hit the larva at 21:31:19, after the step: it then chased Two, a consequence, not the cause. The two earlier misses
    (i1-20261108-184943 and -205548, core e4527f0a) were another larva: spawned off the navmesh, it ran a 53-point path of 40 s away and
    evaded (the reviewer’s 80b7bf9ea moved the spawn onto the victim's mesh). The rows runs are green by phase, not by a rule: on i3-20261108-083139,
    -194737, -201837 and -202751 the boss swung 0.35-1.3 s after the last larva (19:59:57.139 larva / 19:59:58.339 boss), so the larva's
    swing found the selection empty; the C++ green i1-20261108-202752 had the same luck (larva 20:35:40.222, boss 41.022). Both modes swing
    every 2.0 s and the larvae spawn at once, so the lock is a matter of the boss's phase, on either mode.
    Now the poll runs every 0.2 s and, each time, first takes the nearest of the name (TargetByName: a corpse is let go at once, a living
    larva is kept): the boss's selection lives at most 0.2 s, so only a larva swing within 0.2 s of his finds it taken, and a living larva
    nearer than the corpses is picked without a swing. The wait stays 15 s a larva."""
    nm = esc(name)
    live = "UnitName('target') == '%s' and not UnitIsDead('target')" % nm
    acts = [mark("d" + tag)]
    for _ in range(n):
        acts += [lua("ClearTarget() return 'clear'", "the pick is the attacker acquire"),
                 until("if %s then return true end TargetByName('%s', true) if %s then return true end "
                       "if UnitExists('target') then ClearTarget() end return false" % (live, nm, live), every=0.2, mx=75,
                       c="a living %s's swing selects it, or the pick by its name finds it living; any other selection (the boss, a "
                         "corpse) is let go at once" % name),
                 w(0.5),
                 until("return not (%s)" % live, every=1, mx=1, sayc=".die", face=True,
                       c="FALLBACK: one GM `.die`, said only while the target is a living %s" % name)]
    return acts + [w(hold), mark("de" + tag)]


def out_at(tag, name, entry, text, checks=(), pre=(), hold=5, step="Death", n=1):
    """A gated GM kill (`.die`) of n living units named `name`; the premise: n deaths between d<tag> and de<tag>. A dead-looking entry
    (DEADLOOK) dies by deadlook_kill: its own pick premise is added."""
    if entry in DEADLOOK:
        assert n == 1
        ka, kc = deadlook_kill(name, entry, tag, hold)
        acts, checks = list(pre) + ka, kc + list(checks)
    else:
        acts = list(pre) + kills([(name, entry)] * n, tag, hold)
    chk = [E("hp- %d 0/" % entry, after="d" + tag, before="de" + tag, mn=n, per_unit=(n > 1), premise=True,
             quote="the gated GM kill landed (FALLBACK); otherwise cannot judge")] + list(checks)
    return Step(step, text, acts, chk)


def deadlook_kill(name, entry, tag="", hold=5):
    """The kill of a dead-looking unit in a fight (DEADLOOK, r223): the client reads him dead while he lives, so no UnitIsDead gate and no
    pick by name (TargetByName takes the nearest of the name: the corpse of the same name in r223). The selection is cleared and his next
    swing selects him (the attacker acquire: with no selection the victim's client selects the swinging attacker, benilla `scan.rs:750-790`,
    1.12 `0x6259c9`, no dead test there), gated on his name and max health; then one `.die` through a flag (UnitIsDead cannot end the loop:
    it is true while he lives). The pick line records `dead=` (the flag read: dead=1 every run; a lab that sees dead=0 has a wrong cause).
    Marks d<tag> .. de<tag>. Returns (actions, checks)."""
    hm = DEADLOOK[entry]
    n = esc(name)
    gate = "UnitName('target') == '%s' and UnitHealthMax('target') == %d" % (n, hm)
    acts = [mark("d" + tag),
            lua("ClearTarget() return 'clear'", "the pick is the attacker acquire: his next swing selects him (a pick by name takes the corpse "
                                                "of the same name; TAB skips a dead-looking unit)"),
            until("return %s" % gate, every=0.5, mx=12, c="his swing selects him: the name and his max health %d (the corpse has another)" % hm),
            w(0.5),
            lua("trtDL = (%s) or nil return 'dlpick%s=' .. (trtDL and 'yes' or 'no') .. ' dead=' .. (UnitIsDead('target') and 1 or 0)" % (gate, tag),
                "the kill's pick read: the living %d (max health %d), and the dead flag as the client reads it" % (entry, hm)),
            until("if trtDL then trtDL = nil return false end return true", every=1, mx=3, sayc=".die", face=True,
                  c="FALLBACK: one GM `.die`, said only when the pick read found him (a flag: UnitIsDead cannot gate a dead-looking unit)"),
            w(hold), mark("de" + tag)]
    chk = [E("dlpick%s=yes" % tag, "lua", after="d" + tag, before="de" + tag, mn=1, premise=True,
             quote="the kill's pick is the living %s %d (max health %d, by the attacker acquire; r223: dynamic_flags 32 reads him dead to the "
                   "client); otherwise cannot judge" % (name, entry, hm))]
    return acts, chk


def summon_block(entry, tag="", gm=True, w2=True, back=True):
    """GM on, `.npc summon <entry>` (mark n<tag>), W2 at it (tag), the same-level premise (level_read sln<tag>: the summon stands at
    One's feet), a step back. Returns (actions, checks)."""
    name = NM(entry)
    a, c = summon(entry, "n" + tag)
    acts = (gm_on() if gm else []) + a
    chk = list(c)
    if w2:
        pa, pc = proof_summoned(name, entry, tag)
        acts += pa
        chk += pc
    la, lc = level_read("n" + tag, name, read_target=[pick_alive(name, every=0.5, mx=16, hmax=DEADLOOK.get(entry))],
                        after_what="the summon at One's feet")
    acts += la
    chk += lc
    if back:
        acts += back_off(name, hmax=DEADLOOK.get(entry))
    return acts, chk


# r218 (bm-shades rows w1, 20:35:02.140): the Lich King shade's fight at the entrance drifted north-west (about -2004.8 6591.8; Death Coil
# 28412 is a horror) and One crossed the way out 1629 (radius 70, the entrance only 14 yd outside it): he was put on map 1 (-8756.8
# -4191.3), Kael'thas and Vashj were summoned there and nothing after it was judged. `spot`: One walks from the entrance to a spot 43 yd
# further in first (the open ground the Commander's fight walked on, gerastrasz i2 -1947.9 6553.3), 126 yd from 1629's centre, so a
# drifting fight keeps 55 yd from it; a walk that falls short of it hops back to the entrance (the old place).
SUMMON_SPOT = (-1964.0, 6556.0)


def sum_setup(text, entries, pal=False, pre=(), pre_chk=(), key=None, spot=None, god_off=False):
    """Setup of a summoned unit: head, the way in, [the walk to `spot`], [the clear `key`], [pre], the summons of `entries` (the first
    with W2)."""
    acts, chk = bm_head(pal, god_off)
    a, c = enter_map()
    acts += a
    chk += c
    if spot:
        acts += go_to("ss", spot[0], spot[1], ".go xyz %g %g %g 269" % ENTRANCE, 10.0,
                      "the summon spot %g %g, 43 yd in from the entrance and 126 yd from the way out 1629" % spot)
    if key and CLEAR.get(key):
        a, c = trash_clear(key)
        acts += a
        chk += c
    acts += list(pre)
    chk += list(pre_chk)
    for i, e in enumerate(entries):
        a, c = summon_block(e, "" if i == 0 else str(i + 1), gm=(i == 0 and False), w2=(i == 0), back=(i == len(entries) - 1))
        acts += a
        chk += c
    return setup_step(text, acts, chk)


def spawn_setup(text, key, guid, pal=False, post=(), post_chk=(), god_off=False):
    u = unit_at(guid)
    return bm_setup(text, key, unit=u, classes=cls(CLASS[u[1]]), pal=pal, post=post, post_chk=post_chk, god_off=god_off)


# r227 (bm-dragonspawn-pali i3-20261107-235034): Rushing Charge 22911 has SpellRange.dbc 95 = 8-25 yd and `CreatureAI.cpp:116-119` refuses it in melee
# (CAST_FAIL_TOO_CLOSE), so a caster One in melee with the pair never draws it. At k a GM `.go xyz` puts One 24 yd straight back from the pair (180 deg,
# west; the pair stands at -1445.6 6968.4, z -191, its spawns 25.1 and 23.5 yd from the spot), and the cast follows at once. The range is a combat
# distance (`Object.h:908`, CombatReach): the Riftguard's reach is 2 x scale 1.8 = 3.6 (display 18040, `Unit.cpp:10010`) plus One's 1.5, so 8 yd is a
# centre distance of 13.1 and 25 yd one of 30.1. Review bm-pali-r227: the first spot, 18 yd at 210 deg, left 4.9 yd = 0.6 s of an 8 yd/s chase before
# 8 yd, under a 500 ms EventAI tick (6510103 re-arms 15 s on a failed cast, `CreatureEventAI.cpp:318-325`); 24 yd leaves 10.9 yd = 1.4 s, and the
# platform ends at 21 yd on 210 deg. The z is the one floor within +-2 yd (`vmapfloor.exe point 269 -1469.6 6968.4 -187.64`: -187.89, the slab's
# underside 8 yd below) plus 0.25; the floor from both spawns and the midpoint rises smoothly -191.3 .. -187.9 with 5.7 yd or more of clear height
# over the eye line (no wall, `vmapfloor batch`).
RG_BACK = (-1469.60, 6968.40, -187.64)


def rg_back_cast(mk):
    """RG4: the mark `mk`, a GM `.go xyz` 24 yd back from the Riftguard pair (FALLBACK), then One's Holy Light on himself at once (one cast)."""
    return [mark(mk), say(".go xyz %g %g %g 269" % RG_BACK,
                          "FALLBACK, a GM move said in the card (card Lua cannot move One): 24 yd straight back from the pair, outside the 8 yd minimum range of "
                          "Rushing Charge 22911 (SpellRange.dbc 95 = 8-25 yd, a combat distance: 13.1-30.1 yd centre to centre; `CreatureAI.cpp:116-119` refuses it in melee)"),
            w(0.3), lua("CastSpellByName('Holy Light', 1) return 'cast class=' .. UnitClass('player')",
                        "One's cast-time spell on himself (SHEET 4), cast once from 24 yd: the pair's reaction to a caster; the class read in the same window (`when`)")]


def lh_cast(mk):
    """One casts Holy Light on himself (cast time; the selection stays on the unit): the mark `mk` right before."""
    return [mark(mk), lua("CastSpellByName('Holy Light', 1) return 'cast class=' .. UnitClass('player')",
                          "One's cast-time spell on himself (SHEET 4): the unit's reaction to a caster; the class read in the same window (`when`)")]


def list_auras(mk, who, pick_name=None):
    """A GM read of the unit's auras (`.list auras` takes the server's selection): marks `mk`..`mk`e."""
    acts = ([pick_alive(pick_name, every=0.5, mx=8), w(0.5)] if pick_name else []) + [
        mark(mk), say(".list auras", "FALLBACK, a GM read: %s's auras as the server holds them" % who), w(2), mark(mk + "e")]
    return acts


def aura_has(spell, mk, rid, who, what):
    return E("id: %d " % spell, "chat", after=mk, before=mk + "e", mn=1, quote="%s: %s (`.list auras` on %s)" % (rid, what, who))


def pct_lua(tag, unit="target", power=False):
    """One Lua read: the unit's health (or mana) percent as `<tag>=<n>`."""
    f = ("UnitMana(%s)" % repr(unit), "UnitManaMax(%s)" % repr(unit)) if power else ("UnitHealth(%s)" % repr(unit), "UnitHealthMax(%s)" % repr(unit))
    return lua("local m = %s if not m or m < 1 then return '%s=none' end return '%s=' .. math.floor(%s * 100 / m)" % (f[1], tag, tag, f[0]),
               "a client read of the percent (%s)" % tag)


def lo_hi(tag, lo, hi, unit="target", power=False):
    """One Lua read: `<tag>=ok` when the percent is within lo..hi, else `<tag>=out<n>`."""
    f = ("UnitMana(%s)" % repr(unit), "UnitManaMax(%s)" % repr(unit)) if power else ("UnitHealth(%s)" % repr(unit), "UnitHealthMax(%s)" % repr(unit))
    return lua("local m = %s if not m or m < 1 then return '%s=none' end local p = %s * 100 / m "
               "if p >= %g and p <= %g then return '%s=ok' end return '%s=out' .. math.floor(p)" % (f[1], tag, f[0], lo, hi, tag, tag),
               "a client read of the percent against %g..%g (%s)" % (lo, hi, tag))


# ================================================================ bm-dragonspawn
REND_ON = "aura+ player 16509"  # the first Rend that lands; a miss leaves none and the AI casts Rend again (tra:166-169, rows :312 CF_AURA_NOT_PRESENT)


def card_dragonspawn():
    d1, d2, rg = NM(65100), NM(65127), NM(65101)
    setup = spawn_setup("Setup: a new Black Morass instance, the trash clear (SHEET 5.1), a hop to the Dragonspawn, the world proof (W2 at the Dragonspawn)",
                        "dragon", DR_PICK, pal=True)
    # r241 (bm-dragonspawn-pali i3-20261108-032157): the first Rend missed (`spell 16509 by 65100 Miss`), so the AI cast Rend again (C++ `tra:166-169`, rows
    # `:312` CF_AURA_NOT_PRESENT) and the Cleave came ~10 s after the second one. The Cleave is counted from the first Rend that lands (REND_ON), +9..+12 s;
    # one miss still fits the 25 s hold. No landed Rend = no anchor = nelze posoudit, never red.
    w1 = [Wn("DS3", 65100, 16509, 0, 3, "Rend 16509 on the first look (`tra:160-180` / 6510003, `rows:165`)"),
          Wn("DS3", 65100, 19642, 9, 12, "Cleave 19642 on the timer's next tick after a Rend lands (the else branch of the same timer, `tra:166-173`, `rows:311` condition 26910); "
             "r241: a missed first Rend is cast again, so the window counts from the aura", al=REND_ON),
          Rec("DS1", "endless", 0, 4, "p", "one of his two aggro lines ('Our numbers are endless!' / 'Our mission cannot be compromised!') or none, DS1 `tra:128-140`, "
              "read from the pull to its end (r268: a silent roll left a 4 s window with no chat line, see RW1)", before="pe")]
    s1 = pull_at("", d1, 65100, 25, w1, "The Dragonspawn is pulled as a player: Rend and Cleave (DS3, DS1 recorded)", step="Dragon", trash="dragon", heal_at=(7, 17),
                own=(65100, DR_PICK))
    k1 = out_at("", d1, 65100, "The Dragonspawn dies to a gated GM kill (DS2 recorded)", step="DragonDeath",
                checks=[Rec("DS2", "too late", 0, 7, "d", "his death yell half the time (DS2 `tra:149-152`)", before="de")])
    a, c = summon_block(65127, "2")
    s2 = Step("Dragon2", "65127 is summoned beside the dead one (no spawn): W2 at it, then pulled: the same two windows (DS4)",
              gm_on() + a, c)
    # r218: the waypoint walker 65100 2567942 joined this fight on both C++ worlds and took the name-gated kill meant for 65127 (ROUTE): it is
    # in the clear now, and this fight forbids the clear's entries too (a trash unit in it makes the pull and the kill unjudgeable).
    s2p = pull_at("2", d2, 65127, 25,
                  [Wn("DS4", 65127, 16509, 0, 3, "Rend 16509 from 65127 (the same AI, `rows:166-168`)", since="p2"),
                   Wn("DS4", 65127, 19642, 9, 12, "Cleave 19642 from 65127 on the next tick after a Rend lands (r241)", since="p2", al=REND_ON)],
                  "The summoned 65127 is pulled as a player: the same two windows (DS4)", step="Dragon2Pull", trash="dragon", heal_at=(7, 17))
    k2 = out_at("2", d2, 65127, "The summoned 65127 dies to a gated GM kill", step="Dragon2Death")
    la, lc = level_at_spawn(RG_PAIR, "rg", rg)
    hop_rg = gm_on() + hop(RG_PAIR, "the Riftguard pair 2562893 / 2562894") + la + back_off(rg)
    s3 = pull_at("3", rg, 65101, 14,
                 [Wn("RG3", 65101, 10967, 4, 7, "Echoing Roar 10967 at 5 s (`tra:210`, `tra:268-274` / 6510104, `rows:172`)", since="p3"),
                  E("start 22911 by 65101", after="k", within=4, mn=1, when=["class=Paladin"], when_log="lua", 
                    quote="RG4: One, 24 yd back by a GM move, casts Holy Light at a+6 (k): Rushing Charge 22911 at the caster within k..k+3 (`tra:245-262` / 6510103, `rows:171`, D3: the victim casting)"),
                  E("Your pathetic magic means nothing", "chat", after="k", within=5, mn=1, when=["class=Paladin"], when_log="lua", quote="RG4: and his line"),
                  # round A (bm-dragonspawn w2-20261108-170330): RG1's 4 s window p3..p3+4 ended at the aggro itself and the chat log had no line
                  # in it (RG4's `.go xyz` gives no reply), so the min-0 chat clause was nelze (judge.rs:2495-2511). The window runs to the pull's
                  # end pe3, and a `.gps` at a+12 is a chat line inside it: a silent pair (no roll) is then a judged 0, not nelze. The premise
                  # reads only that reply (the chat log is alive), never a Riftguard line.
                  Rec("RG1", "Our mission cannot be compromised", 0, 4, "p3", "his aggro line (RG1 `tra:216-228`): two lines at most, one per Riftguard "
                      "(r227: the pair aggroes together and each rolls its own, two in the same ms)", mx=2, before="pe3"),
                  E("X: ", "chat", after="p3", before="pe3", mn=1, premise=True,
                    quote="a `.gps` reply at a+12 (the chat log is alive in the RG1 window); otherwise the recorded RG1 cannot be judged")],
                 "The Riftguard pair is pulled; at a+6 a GM move takes One 24 yd back and he casts Holy Light: Echoing Roar and the charge (RG3, RG4; RG1 recorded)",
                 step="Riftguard", mids=[(6, rg_back_cast("k")), (12, [say(".gps", "FALLBACK, a GM read: a chat line inside the pull, so the recorded RG1 can be judged")])])
    s3.actions = hop_rg + s3.actions
    s3.checks = lc + s3.checks
    k3 = out_at("3", rg, 65101, "Both Riftguards die to gated GM kills (RG2 recorded)", step="RiftguardDeath", n=2,
                checks=[Rec("RG2", "only delaying the inevitable", 0, 8, "d3", "his death yell half the time (RG2 `tra:237-240`)", mx=2, before="de3")])
    hd = ("Measures W2 (at the Dragonspawn; W3 recorded), X1, DS3, DS4, RG3, RG4. DS1, DS2, RG1, RG2 are chance lines, recorded (min 0). "
          "The Summon of 65127 is folded into Dragon2's first step; the pull of each unit is its own step because the marks and the clock are per pull.")
    add("bm-dragonspawn", "_dungeon", "The Black Morass: the Infinite Dragonspawn and Riftguard -- Rend, Cleave, Echoing Roar, the charge (DS3, DS4, RG3, RG4)",
        finish(setup, [s1, k1, s2, s2p, k2, s3, k3]), est_of(240, "dragon"), "both", [hd], trash_why=trash_why("dragon"))


# ================================================================ bm-riftweaver
def card_riftweaver():
    wv, rl = NM(65102), NM(65105)
    setup = spawn_setup("Setup: a new Black Morass instance, the trash clear (SHEET 5.1), a hop to the Riftweaver, the world proof (W2 at the Riftweaver)",
                        "weaver", 2562899)
    w1 = [Wa("RW3", 65102, "player", 23171, 19, 22, "Time Stop 23171 on One at 20 s (`tra:346-356` / 6510203, `rows:175`)"),
          Wc("RW3", 65102, "timeways are ours", 19, 23, "and his line 'The timeways are ours to command!'"),
          Wn("RW4", 65102, 20603, 11, 14, "Shadow Shock 20603 at 12 s (`tra:360-366` / 6510204)"),
          Wn("RW5", 65102, 5514, 9, 12, "Darken Vision 5514 at 10 s (`tra:372-378` / 6510205, D4: One in melee)"),
          Wn("RW6", 65102, 10947, 11, 14, "Mind Blast 10947 at 12 s (`tra:384-390` / 6510206)"),
          Wn("RW6", 65102, 10947, 23, 26, "and again 12 s later"),
          # r268 (bm-riftweaver w1-20261108-152225): RW1's 4 s window stayed silent when he rolled no line (`tra:316` urand(0, 2): a third of the
          # pulls say nothing), and a min-0 chat clause is judged only on a chat log that speaks in its window (judge.rs:2495-2511): nelze. The
          # window runs to the pull's end `pe` now, where the heals' `.modify hp` replies (a+10, a+20) and RW3's asserted line always speak; the
          # line comes only from EnterCombat (`tra:314-332`), so max 1 still holds. DS1 is the same roll (`tra:126-145`) and has the same window.
          Rec("RW1", "Our rifts must be preserved", 0, 4, "p", "one of his aggro lines or none (RW1 `tra:318-328`), read from the pull to its end", before="pe")]
    s1 = pull_at("", wv, 65102, 28, w1, "The Riftweaver is pulled as a player and fights One 28 s: Time Stop, Shadow Shock, Darken Vision, Mind Blast (RW3-RW6)",
                 step="Weaver", trash="weaver", heal_at=(10, 20))
    k1 = out_at("", wv, 65102, "The Riftweaver dies to a gated GM kill (RW2 recorded)", step="WeaverDeath",
                checks=[Rec("RW2", "removed a grain", 0, 7, "d", "his death yell half the time (RW2 `tra:337-340`)", before="de")])
    lr_a, lr_c = level_at_spawn(2562920, "rl", rl)
    pre = gm_on() + hop(2562920, "the Rift-Lord 2562920") + lr_a + back_off(rl)
    w2 = [Wn("RL1", 65105, 19778, 0, 2, "Demoralizing Shout 19778 at the aggro (`tra:604-613` / 6510501, `rows:188`)", since="p2"),
          Wn("RL3", 65105, 24236, 5, 8, "Whirlwind 24236 at 6 s (`tra:628-634` / 6510503)", since="p2"),
          Wn("RL3", 65105, 24236, 11, 14, "and again 6 s later", since="p2"),
          Wn("RL4", 65105, 19778, 15, 18.5, "Demoralizing Shout at 16.5 s (`tra:640-647` / 6510504)", since="p2"),
          Wc("RL4", 65105, "Your courage fails", 15, 19, "and his yell", since="p2"),
          Wn("RL5", 65105, 8732, 14, 17, "Thunderclap 8732 at 15 s (`tra:653-659` / 6510505)", since="p2")]
    s2 = pull_at("2", rl, 65105, 20, w2, "The Rift-Lord is pulled as a player and fights One 20 s: the shout, Whirlwind, Thunderclap (RL1, RL3-RL5)",
                 step="RiftLord", heal_at=(8, 15))
    s2.actions = pre + s2.actions
    s2.checks = lr_c + s2.checks
    k2 = out_at("2", rl, 65105, "The Rift-Lord dies to a gated GM kill (RL2 recorded)", step="RiftLordDeath",
                checks=[Rec("RL2", "Impossible", 0, 7, "d2", "his death say half the time (RL2 `tra:617-620`)", before="de2")])
    hd = ("Measures W2 (at the Riftweaver; W3 recorded), X1, RW3-RW6, RL1, RL3-RL5. RW1, RW2, RL2 are chance lines, recorded.")
    add("bm-riftweaver", "_dungeon", "The Black Morass: the Infinite Riftweaver and Rift-Lord -- Time Stop, Shadow Shock, Mind Blast, Whirlwind (RW3-RW6, RL1, RL3-RL5)",
        finish(setup, [s1, k1, s2, k2]), est_of(200, "weaver"), "both", [hd], trash_why=trash_why("weaver"))


# ================================================================ bm-whelp
def card_whelp():
    wh = NM(65103)
    setup = spawn_setup("Setup: a new Black Morass instance, the trash clear (SHEET 5.1), a hop to the Whelp, the world proof (W2 at the Whelp)",
                        "whelp", 2562907, pal=True)
    # Review (BM1 box 2): `.modify mana <cur> <max>` with two numbers keeps the maximum (`Commands.cpp` HandleModifyManaCommand: SetMaxPower(max),
    # SetPower(cur); one number sets both). The old Holy Light loop cost a 5-second rule and up to 140 s; One's own regen (spirit, every 2 s) is
    # read for 9 s out of combat and taken off WH3's rise, which counted it as the whelp's.
    spend = [SELF_PICK, w(0.5), mark("sp0"),
             lua("local m = UnitManaMax('player') SendChatMessage('.modify mana ' .. math.floor(m / 2) .. ' ' .. m, 'SAY') return 'spend max=' .. m",
                 "FALLBACK, setup: One's mana to half, the maximum kept (`.modify mana <cur> <max>`; WH3's premise)"),
             until("return UnitMana('player') / UnitManaMax('player') <= 0.55", every=0.5, mx=20,
                   c="the hold for the `.modify mana` reply: One's mana reads half before anything selects again"),
             w(1), mark("sp1"), lua("local p = math.floor(UnitMana('player') * 100 / UnitManaMax('player')) trtPM0 = (UnitPowerType('player') == 0 and p <= 60) "
                                    "return 'pm0=' .. (UnitPowerType('player') ~= 0 and 'nomana' or (p <= 60 and 'ok' or ('out' .. p)))",
                                    "One's mana percent after the spend: at most 60 %, room for WH3's rise (r217: a Warrior's rage read 100 as a maximum)"),
             lua("trtB0 = UnitMana('player') return 'rg0=' .. trtB0", "One's mana before 9 s of his own regen"), w(9),
             lua("trtRG = UnitMana('player') - (trtB0 or 0) return 'rg=' .. trtRG", "One's own regen in 9 s, out of combat (taken off WH3's rise)")]
    mana = [pick_alive(wh, every=0.5, mx=16), w(0.5), mark("w0"), lo_hi("wm1", 0, 2, power=True), w(1), mark("w0e")]
    s_mana = Step("Mana", "One spends mana to half, then reads the whelp: it stands at 1 % mana before the pull (WH1)",
                  spend + mana,
                  # Review (Opus): as recorded clauses a Paladin's failed spend (`pm0=out70`) made WH3 `pre` under a `class=Paladin` gate, a
                  # red. Now WH3's `when` is the spend itself (`spend=set`), and a failed spend reads "cannot judge" here (`nomana` passes:
                  # a Warrior's WH3 is n/a); the rest of the card goes on.
                  [E("pm0=ok", "lua", any_=["pm0=nomana"], after="sp1", within=3, mn=1, premise=True,
                     quote="One's mana read back at most 60 % (`.modify mana` set it to half), or a class without mana (WH3 n/a); otherwise cannot judge"),
                   E("rg=", "lua", after="sp1", within=14, mn=1, premise=True, quote="One's own 9 s regen read (taken off WH3's rise); otherwise cannot judge"),
                   E("wm1=ok", "lua", after="w0", before="w0e", mn=1,
                     quote="WH1: the whelp stands at 1 % mana at the Reset (`tra:421-425` / 6510301, `rows:179`): at most 2 % of 1500 before the pull")])
    reads = [hold_until("trtA", 1), mark("m1"), lua("trtM1 = UnitMana('target') trtP1 = UnitMana('player') trtT1 = GetTime() return 'm1=' .. tostring(trtM1) .. ' p1=' .. tostring(trtP1)",
                                                   "the whelp's and One's mana, 1 s into the fight, and this read's own time (r227: the window is m1 + 9 s, not trtA + 10)"),
             hold_until("trtT1", 9), mark("m2"),
             lua("local d = UnitMana('target') - (trtM1 or 0) local q = UnitMana('player') - (trtP1 or 0) - (trtRG or 0) local pm = UnitManaMax('player') local t = math.floor(pm * 0.05) "
                 "return 'wh2=' .. ((d >= 300 and d <= 600) and 'ok' or ('out' .. d)) .. ' wh3=' .. ((not trtPM0 or not trtRG) and 'pre' or "
                 "((q >= t * 1.5 and q <= t * 4.5) and 'ok' or ('out' .. q))) .. ' tick=' .. t .. ' class=' .. UnitClass('player') .. ' spend=' .. ((trtPM0 and trtRG) and 'set' or 'no') .. ' dt=' .. math.floor((GetTime() - (trtT1 or 0)) * 10) / 10",
                 "the rise of the whelp's mana (3 ticks of 150, plus or minus 150) and of One's less his own 9 s regen (2-4 ticks of 5 % of max, a tick truncated to whole mana: r292 read 228 = 2 x 114 on a 2282 max, under the old 10 % bound of 228.2) over the 9 s from m1 (r227: m2 is held at m1's own time + 9 s, so One's regen read over 9 s fits the window exactly)"),
             w(1), mark("m2e")]
    s_pull = Step("Pull", "The Whelp is pulled as a player and left to fight One: its mana grows 150 and One's 5 % per 3 s (WH2, WH3)",
                  engage_here(wh, 65103) + reads + [hold_until("trtA", 12), mark("pe")],
                  [E(att(65103), after="p", before="pe", mn=1, premise=True, quote="%s fights One (the pull); otherwise cannot judge" % wh),
                   no_trash("whelp", "p", "pe", own=(65103, 2562907)),
                   E("wh2=ok", "lua", after="m2", before="m2e", mn=1,
                     quote="WH2: every 3 s, 150 mana for the whelp (`tra:452-474` / 6510303, `rows:181`, `rows:332`): 3 ticks (300-600) in the 9 s from m1 (m1 at a+1 or later)"),
                   E("wh3=ok", "lua", after="m2", before="m2e", mn=1, when=["spend=set"], when_log="lua",
                     quote="WH3: and 5 % of One's maximum mana per 3 s within 20 yd (`tra:458-470` / 269006, `rows:333`, `rows:535`): 2-4 ticks in 9 s (as WH2), a tick floor(5 % of max) and the bounds half a tick out "
                           "(1.5-4.5 ticks; r292: 2 whole ticks read 228 on a 2282 max, under the old 10 % bound of 228.2), "
                           "One's own 9 s regen (the Mana step) taken off. Judged when the spend is set (`spend=set`: a mana class at half mana, its regen read; "
                           "a Warrior or a failed spend: n/a, the Mana step's premise says which)")])
    # Review: a fight's long wait gets the melee hold before it (B271, a17h3c): a wait_for cannot face. The hold starts no swing (engage_here).
    wait = [mark("ex"), MELEE_ON, wait_for("chat", "begins vibrating", 60, after="ex"), mark("em"),
            wait_for("wire", "start 26643 by 65103", 40, after="ex"), MELEE_OFF, w(2), mark("xa"),
            lo_hi("wh5", 30, 70, power=False), lo_hi("wm5", 0, 2, power=True), w(1), mark("xe")]
    s_exp = Step("Explosion", "The mana passes 75 %: the vibrating emote; at full, Arcane Explosion, its mana gone, half its health (WH4, WH5)",
                 heal() + [pick_alive(wh, every=0.5, mx=16), FACE] + wait,
                 [Wc("WH4", 65103, "begins vibrating", 20, 30, "the warning emote once above 75 % mana, 24-30 s into the fight (1500 mana, 150 per 3 s from 15; `tra:435-439` / 6510304, `rows:182`)", mx=1),
                  E("start 26643 by 65103", after="ex", before="xa", mn=1,
                    quote="WH5: at full mana Arcane Explosion 26643 (`tra:441-450` / 6510305, `rows:183`, `rows:336-339`)"),
                  E("wh5=ok", "lua", after="xa", before="xe", mn=1, quote="WH5: and its health about half (30-70 % of the maximum)"),
                  E("wm5=ok", "lua", after="xa", before="xe", mn=1, quote="WH5: and its mana gone (at most 2 %) 2 s after the cast")])
    s_exp.checks[0]["after"] = "ex"
    s_exp.checks[0]["before"] = "xa"
    del s_exp.checks[0]["anchor_on"], s_exp.checks[0]["anchor_log"], s_exp.checks[0]["anchor_plus"], s_exp.checks[0]["within"]
    ev = Step("Evade", "GM on: the whelp evades and stands at 1 % mana again (WH6)",
              gm_on() + [mark("ev"), w(14), pick(wh, every=0.5, mx=16), w(0.5), mark("w6"), lo_hi("wm6", 0, 2, power=True), w(1), mark("w6e")],
              [E("wm6=ok", "lua", after="w6", before="w6e", mn=1, quote="WH6: after an evade the whelp is at 1 % mana again (`6510302`, `rows:180`): at most 2 % ten seconds on")])
    k = out_at("", wh, 65103, "The Whelp dies to a gated GM kill", step="Death")
    hd = ("Measures W2 (at the Whelp; W3 recorded), X1, WH1-WH6. The whelp's template (the lab, section 6): 1500 mana, 3843 health, so One does not fight on after the pull "
          "(the melee hold ends) and the mana climbs 150 per 3 s from 15: above 75 % at about a+24 s, full at about a+30 s (T). One's mana is set to half by "
          "`.modify mana <half> <max>` (two numbers keep the maximum), and his own 9 s regen is read out of combat and taken off WH3's rise. "
          "The Explosion step's emote window is a+20..a+30 relative to the pull, here read from the step's start; its long waits run under the melee hold (no swing).")
    add("bm-whelp", "_dungeon", "The Black Morass: the Infinite Whelp -- 1 % mana, 150 mana per 3 s, the warning, Arcane Explosion, the evade (WH1-WH6)",
        finish(setup, [s_mana, s_pull, s_exp, ev, k]), est_of(180, "whelp"), "both", [hd], trash_why=trash_why("whelp"))


# ================================================================ bm-timeripper
def card_timeripper():
    tr, g = NM(65104), NM(65123)
    pre = [say(".go xyz -1418 6903 -138 269", "FALLBACK, setup: the Timeripper's own spot, where his guards stand (SHEET 5.1)"), w(5)]
    setup = sum_setup("Setup: a new Black Morass instance, the trash clear (SHEET 5.1), a hop to the Timeripper's spot", [], key="timeripper", pre=pre)
    a, c = summon_block(65104, "", gm=True, w2=True, back=False)
    a += list_auras("ta", tr, tr)
    s_sum = Step("Summon", "65104 is summoned at his spot: W2, his guards appear, Shadowguard is on him (TR1, TR2)", a,
                 c + [aura_has(19312, "ta", "TR1", tr, "Shadowguard 19312 kept on him out of combat (`tra:541-546` / 6510401, `rows:184-187`)"),
                      E("seen 65123 hp", after="n", within=10, mn=2, mx=2,
                        quote="TR2: at his first update two Infinite Dragonspawn 65123 (`tra:548-566` / 6510401, `rows:340-345`, generic 269007): exactly two")])
    s_pull = pull_at("", tr, 65104, 7, [], "The Timeripper is pulled as a player: Shadowguard is still on him in combat (TR1)", mids=[(5, list_auras("tb", tr, tr))])
    s_pull.checks.append(aura_has(19312, "tb", "TR1", tr, "and in combat at a+5"))
    # r217: he followed during the step back itself (i1 moves 18:43:42.97-45.02, i3 18:32:55.2-57.2), before the first read c1 (45.598 /
    # 57.793): `moved=no` on both modes. His place is now read before the step back.
    ch = Step("Chase", "One steps back 15 yd: the Timeripper follows on both modes (TR4; D5 fixed by bm-rows)",
              [pick_alive(tr, every=0.5, mx=8)] + gps_unit("c1") + [lua("return trtsnap()"), mark("b"),
               A({"step_back": 15}, "a player's step back to 15 yd (b)"), w(6)] + gps_unit("c2") + [lua("return trtmoved('tr4', 5)"), w(1), mark("ce")],
              [E("tr4 moved=yes", "lua", after="c2", before="ce", mn=1,
                 quote="TR4: in combat he follows his victim (no combat-movement switch, `tra`; rows: command 43 'no combat movement' removed by bm-rows, `rows:343`, `rows:351`, D5): "
                       "moved 5 yd or more between b and b+6. Green on both modes once bm-rows is applied; before the apply a rows world still shows him standing (the D5 rows defect)")])
    ev = Step("Evade", "GM on: the Timeripper evades; his guards are two again 20 s on (TR5, D6)",
              [mark("e0")] + gm_on() + [mark("e"), w(26)] + [mark("nn"), say(".npc near 30", "FALLBACK, a GM read: the creatures within 30 yd of One"), w(2)] + barrier("nb") + [mark("ne")],
              [E("X: ", "chat", after="nn", before="ne", mn=1, premise=True, quote="a `.gps` reply follows the `.npc near` read (the chat log is alive in the window)"),
               # r217: C++ i1 never evaded (no run home, no aura wipe, the same guards 8001149 / 8001150 at the read): TR5's "two" was green for
               # the wrong reason. Rows i3 ran home at e+0.4 (`move 65104 run to -1418.0 6903.0`), new guards. The evade itself is now asked.
               # Review (Opus): the aura wipe is no evade proof: Shadowguard 19312 has charges (`aura~ 65104 19312`) and runs out in the fight
               # (rows i3: the run home came with `aura~ x3`, no `aura-`). The run home alone is asked.
               E("move 65104 run to -1418.0 6903.0", after="e0", within=12, mn=1,
                 quote="TR5: GM on: he evades (the run home to his summon spot). RED on C++: `tra:575-577` comments out "
                       "SelectHostileTarget, so he never leaves combat (BM2 item 20); D6 is not reached there"),
               E("entry 65123,", "chat", after="nn", before="ne", mn=2, mx=2,
                 quote="TR5: after the evade his guards are gone and two summoned again (`tra:508-535` / 6510402, `rows:185`, `rows:346-353`, D6): exactly two 65123. "
                       "RED on a C++ world (the old guards stay: four, D6)"),
               E("aura- 65104 19312", after="e0", before="nn", mn=0, mx=99,
                 quote="recorded, not asserted: the evade's aura wipe takes Shadowguard off him (did he evade at all? `tra:575-577` comments out "
                       "SelectHostileTarget on C++: with no evade there is no Reset, so TR5 reads two there for the wrong reason)")])
    k = out_at("", tr, 65104, "The Timeripper dies to a gated GM kill", step="Death")
    hd = ("Measures W2 (at the summoned Timeripper; W3 recorded), X1, TR1, TR2, TR4, TR5. EXPECTED RED: C++ TR5 (r217: he never evades, BM2 item 20, `tra:575-577`; once he does, D6: the old guards stay, four 65123). TR4 is green on both modes once bm-rows is applied (D5: command 43 removed); before the apply a rows world still shows him standing. "
          "The Echo of Time 61318 stands 4 yd from the spot and is no 65123. The Summon step is its own step; the SHEET's Pull-then-Chase order is kept.")
    add("bm-timeripper", "_dungeon", "The Black Morass: the Infinite Timeripper -- Shadowguard, two guards, the chase, the evade (TR1, TR2, TR4, TR5)",
        finish(setup, [s_sum, s_pull, ch, ev, k]), est_of(150, "timeripper"), "both", [hd], trash_why=trash_why("timeripper"))


# ================================================================ bm-aqir
def card_aqir():
    cl, wr, dr = NM(65107), NM(65108), NM(65109)
    setup = sum_setup("Setup: a new Black Morass instance, the way in, the three Aqir summoned at the entrance (W2 at the Cleric)", [65107, 65108, 65109])
    a1 = [mark("n"), ]
    w1 = [Wn("AQ2", 65107, 26048, 0, 3, "the Cleric's Mind Blast 26048 at 1 s (`tra:696`, `tra:719-725` / 6510703)", anc=65108),
          Wn("AQ2", 65107, 26048, 8, 11, "and again 8 s later", anc=65108),
          Wn("AQ5", 65108, 22574, 0, 3, "the Warrior's Shadow Strike 22574 at 1 s (`tra:768-774` / 6510801)"),
          Wn("AQ5", 65108, 22574, 10, 13, "and again 10 s later"),
          # r217: the cast starts at a+4.95 (i1) / a+5.13 (i3), the aura lands 2 s later (cast time) at a+7.00 / a+7.24: the aura window is 4..9.
          # Q16 (a): the aura is an effect of the cast, so the window opens on the cast's own line (`start 16429 by 65108`), not on the attack start: the cast
          # comes at a+4.95 / a+5.13, the aura 2.05-2.11 s after it (r217); the 2 s cast time lands it in cast+1..cast+4
          # Q16 review C1: the cast itself (its presence and its timer) stays a judged claim: the cast at about 5 s, a+4..a+7 (r217: a+4.95 / a+5.13)
          Wn("AQ6", 65108, 16429, 4, 7, "Piercing Shadow 16429 cast by the Warrior at about 5 s (`tra:780-797` / 6510802)"),
          Wa("AQ6", 65108, "player", 16429, 1, 4, "Piercing Shadow 16429 on One, the aura 2 s after its cast starts (`tra:780-797` / 6510802 -> 269009; the cast at about 5 s)",
             al="start 16429 by 65108", anchor="the cast"),
          Wn("AQ7", 65109, 24099, 4, 7, "the Drone's Poison Bolt Volley 24099 at 5 s (`tra:810-816` / 6510901)", anc=65108),
          # r217: the cloud 65120 never reaches the client (no `seen 65120`, no `start 23861`); its Plague Cloud does: `aura+ player 23861`
          # at a+2.08 (i1 18:44:44.182) / a+2.18 (i3).
          Wa("AQ8", 65108, "player", 23861, 1, 5, "a Poison Cloud 65120 at its victim at 2 s (`tra:820-833` / 6510902 -> 269010): its Plague Cloud 23861 on One "
             "(the cloud unit itself is not sent to the client)")]
    s_pull = pull_at("", wr, 65108, 13, w1, "The Warrior is pulled as a player, the Cleric and the Drone join: the casts of all three (AQ2, AQ5-AQ8)", step="Pull",
                     heal_at=(6,), mids=[(3, list_auras("q1", cl, cl) + [pick_alive(wr, every=0.5, mx=8)])])
    s_pull.checks.append(aura_has(15473, "q1", "AQ1", cl, "the Cleric keeps Shadowform 15473 at a+3, no melee (`tra:714-717` / 6510701-6510702)"))
    hurt = push_step(wr, 65108, 70, 1, [], "", "Hurt", wait=9)
    hurt.checks.append(E("start 11642 by 65107", after="h1", before="h1x", mn=1,
                         quote="AQ3: the Warrior under 75 %: the Cleric's Heal 11642 within 15 yd, from 15 s (`tra:729-741` / 6510704): h1..h1+9 (a+14..a+23)"))
    # r217: the Shield goes on the most hurt friend within 15 yd (`tra:749-753` FindLowestHpFriendlyUnit; 6510705 likewise): with nobody hurt
    # there is no target. a+0..a+3 caught it on C++ only after One's first hit (i1 a+3.13); the rows shielded 5.5 s after the push (i3 a+21).
    hurt.checks.append(E("start 10901 by 65107", after="h1", before="h1x", mn=1,
                         quote="AQ4: Power Word: Shield 10901 on a hurt friend within 15 yd (`tra:745-757` / 6510705): the Warrior pushed to 70 %, h1..h1+9"))
    hurt.text = "A GM push takes the Warrior to 70 %: the Cleric heals and shields him (AQ3, AQ4)"
    kill = Step("Kill", "The three Aqir die to gated GM kills",
                kills([(wr, 65108), (cl, 65107), (dr, 65109)]),
                [E("hp- 65108 0/", any_=["hp- 65107 0/", "hp- 65109 0/"], after="d", before="de", mn=3, per_unit=True, premise=True,
                   quote="the gated GM kills landed (FALLBACK); otherwise cannot judge")])
    hd = ("Measures W2 (at the Cleric; W3 recorded), X1, AQ1-AQ8. All three are summoned (no spawns, SHEET 1.1) at the entrance with GM on; the SHEET's Summon step is folded into Setup.")
    add("bm-aqir", "_dungeon", "The Black Morass: the Aqir Cleric, Warrior and Drone -- Shadowform, Mind Blast, Heal, Shield, Shadow Strike, Poison Cloud (AQ1-AQ8)",
        finish(setup, [s_pull, hurt, kill]), 150, "both", [hd], trash="keep",
        trash_why="nothing is cleared: nothing stands within 40 yd of the entrance (the nearest 65128 / 65126 at 173 yd, SHEET 5.1)")


# ================================================================ bm-swamp
def card_swamp():
    py, cr, ta = NM(65110), NM(65111), NM(65112)
    setup = spawn_setup("Setup: a new Black Morass instance, a hop to the picked Swamp Python, the world proof (W2 at the Python)", None, PY_PICK)
    s1 = pull_at("1", py, 65110, 24, [Wn("SW1", 65110, 24097, 20, 23, "Poison 24097 at 21 s (`tra:870`, `tra:884-890` / 6511001, `rows:202`)", since="p1")],
                 "The Python is pulled as a player and fights One 24 s: Poison (SW1)", step="Python", heal_at=(10, 18))
    k1 = out_at("1", py, 65110, "The Python dies to a gated GM kill", step="PythonDeath")
    s2 = pull_at("2", cr, 65111, 24, [Wn("SW2", 65111, 16549, 9, 12, "Wound 16549 at 10 s (`tra:871`, `tra:900-906` / 6511101)", since="p2"),
                                      Wn("SW2", 65111, 16549, 19, 22, "and again 10 s later", since="p2")],
                 "The Crocolisk is pulled as a player and fights One 24 s: Wound twice (SW2)", step="Croc", heal_at=(10, 18))
    la, lc = level_at_spawn(CR_PICK, "cr", cr)
    s2.actions = gm_on() + hop(CR_PICK, "the picked Swamp Crocolisk %d" % CR_PICK) + la + back_off(cr) + s2.actions
    s2.checks = lc + s2.checks
    k2 = out_at("2", cr, 65111, "The Crocolisk dies to a gated GM kill", step="CrocDeath")
    s3 = pull_at("3", ta, 65112, 38, [Wn("SW3", 65112, 3609, 34, 37, "Paralyzing Poison 3609 at 35 s (`tra:872`, `tra:916-922` / 6511201)", since="p3")],
                 "The Tarantula is pulled as a player and fights One 38 s: Paralyzing Poison (SW3)", step="Tarantula", heal_at=(10, 18, 26, 32))
    la, lc = level_at_spawn(TA_PICK, "ta", ta)
    s3.actions = gm_on() + hop(TA_PICK, "the picked Swamp Tarantula %d" % TA_PICK) + la + back_off(ta) + s3.actions
    s3.checks = lc + s3.checks
    k3 = out_at("3", ta, 65112, "The Tarantula dies to a gated GM kill", step="TarantulaDeath")
    hd = ("Measures W2 (at the Python %d; W3 recorded), X1, SW1-SW3. The generator picked one still spawn of each beast with the fewest other spawns within 40 yd; none has "
          "another within 40 yd, so nothing is cleared." % PY_PICK)
    add("bm-swamp", "_dungeon", "The Black Morass: the swamp beasts -- the Python's Poison, the Crocolisk's Wound, the Tarantula's Paralyzing Poison (SW1-SW3)",
        finish(setup, [s1, k1, s2, k2, s3, k3]), 200, "both", [hd], trash="keep",
        trash_why="nothing is cleared: each picked swamp spawn has no other spawn within 40 yd (the generator's pick, SHEET 5.1)")



# ================================================================ the boss cards
SKIP_CLEAR = ("nothing is cleared: nothing stands within 40 yd of the entrance (the nearest 65128 / 65126 at 173 yd, SHEET 5.1)")


# ---------------------------------------------------------------- bm-chronar
def card_chronar():
    n = NM(65113)
    setup = spawn_setup("Setup: a new Black Morass instance, the trash clear (SHEET 5.1), a hop to Chronar, the world proof (W2 at Chronar)", "chronar", 2562926)
    w1 = [Wc("CR1", 65113, "It seems we have visitors", 0, 3, "his aggro yell (`tra:975-978` / 6511301, `rows:205`)"),
          Wn("CR3", 65113, 18328, 4, 7, "Battle Shout 18328 at 5 s (`tra:969`, `tra:990-996` / 6511303)"),
          F("start 18328 by 65113", after="p", anchor=att(65113), plus=8, within=19,
            quote="CR3: and none again for 60 s: no Battle Shout in a+8..a+27 (`tra:990-996`)"),
          Wn("CR4", 65113, 13737, 17, 20, "Mortal Strike 13737 at 18 s (`tra:970`, `tra:1002-1008` / 6511304)"),
          Wn("CR5", 65113, 12887, 24, 27, "Sweeping Slam 12887 at 25 s (`tra:971`, `tra:1014-1022` / 6511305)"),
          Wc("CR5", 65113, "nothing compared to my might", 24, 28, "and his yell"),
          Wn("CR6", 65113, 22067, 16, 19, "Spell Reflection 22067 at 17 s (`tra:972`, `tra:1029-1037` / 6511306)"),
          Wc("CR6", 65113, "Your magic turns against you", 16, 20, "and his yell")]
    s1 = pull_at("", n, 65113, 29, w1, "Chronar is pulled as a player and fights One 29 s: the yell, Battle Shout once, Mortal Strike, Spell Reflection, Sweeping Slam (CR1, CR3-CR6)",
                 trash="chronar", heal_at=(9, 18, 25))
    s2 = push_step(n, 65113, 33, 1, [Hs(1, "aura+ 65113 28131", "CR7: under 35 % Enrage 28131 (`tra:1040-1046` / 6511307, `rows:211`)"),
                                     Hs(1, "Enough playing around", "CR7: and his yell once", log="chat", mx=1)],
                   "A GM push takes Chronar to 33 %: Enrage and his yell once (CR7)", "Enrage", wait=4)
    k = out_at("", n, 65113, "Chronar dies to a gated GM kill: his say (CR2)", checks=[
        E("Too soon", "chat", after="d", before="de", mn=1, quote="CR2: his death say 'Too soon...' (`tra:980-983` / 6511302)")])
    hd = ("Measures W2 (at Chronar; W3 recorded), X1, CR1-CR7. The SHEET's Timers step is folded into Pull: a window cannot cross a step. "
          "Section 6.7: a C++ world logs '[mod-black-morass] ... registered' at start, a rows world 'Could not load dynamic module'; section 6.5: the BM rows are the same on i3, w1 and i1.")
    add("bm-chronar", "Chronar", "The Black Morass: Chronar -- the yell, Battle Shout, Mortal Strike, Spell Reflection, Sweeping Slam, Enrage (CR1-CR7)",
        finish(setup, [s1, s2, k]), est_of(150, "chronar"), "both", [hd], trash_why=trash_why("chronar"))


# ---------------------------------------------------------------- bm-harbinger
def card_harbinger():
    n, lv = NM(65114), NM(65115)
    setup = sum_setup("Setup: a new Black Morass instance, the way in, the Harbinger summoned at the entrance (W2 at him)", [65114])
    w1 = [Wc("HB1", 65114, "Shuul og i agthu", 0, 3, "his aggro yell (`tra:1090-1100` / 6511401, `rows:212`, `rows:385-386`)"),
          Wc("HB1", 65114, "great and terrible truth", 0, 3, "and the whisper to One"),
          Wn("HB4", 65114, 28440, 4, 7, "Veil of Shadow 28440 at 5 s (`tra:1086`, `tra:1128-1136` / 6511405)"),
          Wn("HB4", 65114, 28440, 19, 22, "and again 15 s later")]
    s1 = pull_at("", n, 65114, 23, w1, "The Harbinger is pulled as a player and fights One 23 s: the yell, the whisper, Veil of Shadow (HB1, HB4)", heal_at=(10, 18))

    # Review (D7): the C++ volleys when the health is more than 20 below the last volley's (`tra:1142`, a float), the rows under 80 / 60 /
    # 40 / 20 (integer percent). A push lands in [t, t + 1) (hp_push's tolerance), so 79 / 59 / 39 / 19 left the C++ a coin toss at h2
    # (59.x < 79.x - 20?) and the rest cascading. The pushes 79 / 57 / 35.5 / 13 volley on both rules with a margin; the larvae (49),
    # Shadowform (34) and Insanity (9) pushes cross no volley threshold on either.
    def vol(k):
        return Hs(k, "start 25586 by 65114", "HB5: one Shadow Bolt Volley 25586 per 20 %% lost (`tra:1140-1149` / 6511406-6511409, D7): once in h%d..h%dx" % (k, k), mx=1)
    s2 = push_step(n, 65114, 79, 1, [vol(1)], "A GM push takes the Harbinger to 79 %: a Shadow Bolt Volley (HB5)", "Volley1", wait=5, plain=True)
    s3 = push_step(n, 65114, 57, 2, [vol(2)], "A GM push takes him to 57 % (under 60, more than 20 below the first volley): the next volley (HB5)", "Volley2", wait=5, plain=True)
    s4 = push_step(n, 65114, 49, 3, [Hs(3, "seen 65115 hp", "HB6: under 50 % five Aqir Larvae 65115 (`tra:1151-1176` / 6511410, `rows:396-402`): exactly five", mn=5, mx=5),
                                     Hs(3, "W'oq uhn'agth", "HB6: and his yell", log="chat"),
                                     Hs(3, "servants of rot", "HB6: and the whisper", log="chat")],
                   "A GM push takes him to 49 %: five Aqir Larvae, his yell and whisper (HB6)", "Larvae", wait=5, plain=True)
    # r299 (acquire_kills): the kill is the card's own GM tool, not a judged unit; HB6 (Larvae, exactly five `seen 65115`) proves the five
    # spawned. At least four must die; one stray larva left alive is allowed: it swings at One (god mode) or chases Two, and no later
    # clause reads 65115 (the three misses, i1-20261108-184943, -205548, -212700, each kept one larva alive and passed every later step).
    kl = Step("LarvaeKill", "The larvae die to gated GM kills (FALLBACK, by the attacker acquire and the name pick); one stray may live on",
              acquire_kills(lv, 65115, 5, "l", 1),
              [E("hp- 65115 0/", after="dl", before="del", mn=4, per_unit=True, premise=True,
                 quote="at least four of the five larvae die to gated GM kills (FALLBACK; a stray fifth, locked out of the pick by the boss's "
                       "swing or chasing Two, is allowed: no later clause reads a larva); otherwise cannot judge")])
    s5 = push_step(n, 65114, 35.5, 4, [vol(4)], "A GM push takes him to 35.5 % (under 40, over 34, more than 20 below 57): the third volley (HB5)", "Volley3", wait=5, plain=True)
    s6 = push_step(n, 65114, 34, 5, [], "", "Burst", wait=5, plain=True)
    # r243 (i3-20261108-041411 / i1-20261108-041412): the 35.5 % push leaves 0.5 % to 35 and Two's melee crossed it before h5 on rows (0.54 s)
    # and 1 ms after h5 on C++. HB7 is read from the 35.5 % push (h4; r292: not its landing h4e) to the end of the 34 % push, whatever crosses 35 %.
    s5.actions += s6.actions
    s5.checks += s6.checks[:1] + [
        E("aura+ 65114 16592", after="h4", before="h5x", mn=1, quote="HB7: under 35 % Shadowform 16592 (`tra:1180-1196` / 6511411), from the 35.5 % push (h4)"),
        E("start 28447 by 65114", after="h4", before="h5x", mn=1, quote="HB7: and Shadow Burst 28447"),
        E("Ak'agthshi", "chat", after="h4", before="h5x", mn=1, quote="HB7: and his yell"),
        F("aura+ 65114 16592", after="lo4", before="h4", quote="HB7: no Shadowform before the 35.5 % push (he stands near 49 %)")]
    # r292 (i3-20261108-194737): the 35.5 % push landed at 35.33 % (wire 20:00:02.306), Two's melee and Thunder Clap took him to 34.85 % 0.35 s
    # later and Shadowform came at 02.874, all before the until's next 1 s poll set h4e: a forbid over [h4, h4e) races Two's melee and is not
    # judgeable (the verdict read the same line as the expect, "0 s before h4e", and as the forbid, "2 s after h4"). "No Shadowform over 35 %"
    # is read where he stands far above it: each earlier push step, the larva kills and before h4; the expects are read from h4 to h5x.
    for st, a0, a1, hpct in ((s2, "h1", "h1x", 79), (s3, "h2", "h2x", 57), (s4, "h3", "h3x", 49)):
        st.checks.append(F("aura+ 65114 16592", after=a0, before=a1, quote="HB7: no Shadowform at %d %% (only under 35 %%)" % hpct))
    kl.checks.append(F("aura+ 65114 16592", after="dl", before="del", quote="HB7: no Shadowform at 49 % while the larvae die"))
    s5.name, s5.text = "Burst", "GM pushes take him to 35.5 % (the third volley, HB5) and 34 %: Shadowform, Shadow Burst and his yell (HB7)"
    s7 = push_step(n, 65114, 13, 6, [vol(6)], "A GM push takes him to 13 % (under 20, over 9, more than 20 below 35.5): the fourth volley (HB5)", "Volley4", wait=5, plain=True)
    # r217 (lab question 7.4): 9.0 % reached on both modes (5039/55987), no 26079 anywhere. The core refuses a charm when the caster's threat
    # list holds one unit (`CreatureAI.cpp:83` CanCastSpell: threat list size 1 and IsCharmSpell -> CAST_FAIL_OTHER): with One alone it is never
    # cast, on C++ or rows. HB8 is asserted only with Two in One's party (a second member on his threat list, the lab); n/a alone.
    # Review (Opus): recorded with mn 0 it showed green with no cast at all; it is asserted when Two is in One's party (read in the step), n/a alone.
    s8 = push_step(n, 65114, 9, 7, [Hs(7, "start 26079 by 65114", "HB8: under 10 % Cause Insanity 26079 once (`tra:1201-1210` / 6511412). Asserted when Two is "
                                    "grouped with One, alive and in the fight (a second member on his threat list); with One alone the core refuses the charm (`CreatureAI.cpp:83`): n/a",
                                    mx=1, when=["hb8two=yes"], when_log="lua")],
                   "A GM push takes him to 9 %: Cause Insanity once (HB8)", "Insanity", wait=6, plain=True)
    # Review r241: `hb8two=yes` only when Two is in the party, alive and in combat (he joins at the pull now, and a dead or idle Two is no second member
    # on the threat list: HB8 is then n/a, not red). Read right after `h7`, before the push and the charm (a Two killed by a charmed One after the cast
    # must not turn a cast into n/a). The Warrior bm-harbinger has no Two and reads `no` as before.
    i = next(j for j, a in enumerate(s8.actions) if a == mark("h7")) + 1
    s8.actions.insert(i, lua("local u = trttwo() return 'hb8two=' .. ((u and not UnitIsDeadOrGhost(u) and UnitAffectingCombat(u)) and 'yes' or 'no')",
                             "is Two in One's party, alive and in the fight (HB8 needs a second member on his threat list)"))
    s8.actions += [w(10)]
    k = out_at("", n, 65114, "The Harbinger dies to a gated GM kill: his say and the whisper (HB2)", checks=[
        E("Hul bala miz rilakich", "chat", after="d", before="de", mn=1, quote="HB2: his death say (`tra:1104-1116` / 6511402)"),
        E("How is this possible", "chat", after="d", before="de", mn=1, quote="HB2: and the whisper to One")])
    hd = ("Measures W2 (at the summoned Harbinger; W3 recorded), X1, HB1, HB2, HB4-HB8. HB3 (the force field) is U. Cause Insanity charms One alone (lab question 7.4): "
          "the card waits it out 10 s before the kill. D7: the pushes are 79 / 57 / 49 / 35.5 / 34 / 13 / 9 (the SHEET's 59 / 39 / 19 left the C++'s "
          "'20 below the last volley' a coin toss), so both rules volley in the same four steps. The SHEET's Summon step is folded into Setup; the pushes are one step each, the 35.5 and 34 % pushes together (r243, r292: HB7 is read from h4 to h5x, its forbid in the earlier steps, far above 35 %), the larva kills their own step. "
          "Section 6.5: the BM rows are the same on i3, w1 and i1.")
    add("bm-harbinger", "Harbinger", "The Black Morass: the Harbinger of Death -- the yell, Veil, the volleys, the larvae, Shadowform, Insanity (HB1, HB2, HB4-HB8)",
        finish(setup, [s1, s2, s3, s4, kl, s5, s7, s8, k]), 180, "both", [hd], trash="keep", trash_why=SKIP_CLEAR)


# ---------------------------------------------------------------- bm-epochronos
EPO_SPAWN = (-1441.63, 6984.11)   # Epochronos 2562922 (`tw_world_creature.sql`)
EPO_Z = -14.32                    # Epochronos 2562922's spawn z
EPO_FAR = 60.0                    # yd: beyond it the walk back is a hop first (C++ i2 r218 walked 8 yd, rows w1 133.6 yd and fell)
EPO_WALL = (-1432.93, 7002.09)    # the sand wall 2010865, guid 4013209 (`tw_world_gameobject.sql`), the only one on 269


def card_epochronos():
    n = NM(65116)
    shades = [NM(e) for e in (65117, 65118, 65119)]
    setup = spawn_setup("Setup: a new Black Morass instance, the trash clear (SHEET 5.1), a hop to Epochronos, the world proof (W2 at him)", "epochronos", 2562922)
    w1 = [Wc("EP1", 65116, "Time moves in our favor", 0, 3, "his aggro yell (`tra:1253-1256` / 6511601, `rows:224`)"),
          Wn("EP2", 65116, 20717, 2, 5, "Sand Breath 20717 at 3 s (`tra:1245`, `tra:1278-1284` / 6511603)"),
          Wn("EP2", 65116, 20717, 17, 20, "and again 15 s later"),
          Wn("EP3", 65116, 23919, 11, 14, "Swoop 23919 at 12 s (`tra:1246`, `tra:1290-1296` / 6511604)"),
          Wn("EP4", 65116, 24857, 9, 12, "Arcane Blast 24857 at 10 s (`tra:1247`, `tra:1300-1310` / 6511605)")]
    s1 = pull_at("", n, 65116, 22, w1, "Epochronos is pulled as a player and fights One 22 s: the yell, Sand Breath, Swoop, Arcane Blast (EP1-EP4)", trash="epochronos",
                 heal_at=(8, 15))
    s2 = push_step(n, 65116, 49, 1, [Hs(1, "Face the consequences", "EP5: under 50 % his yell (`tra:1318-1352` / 6511606, `rows:229`)", log="chat"),
                                     Hs(1, "aura+ 65116 18647", "EP5: and Banish 18647 on himself"),
                                     Hs(1, "seen 65117 hp", "EP5: and one of the three shades at his spot (which one is recorded in the wire)", any_=["seen 65118 hp", "seen 65119 hp"])],
                   "A GM push takes Epochronos to 49 %: his yell, Banish on himself, one shade (EP5)", "Shade", wait=5)
    s2.actions += [stamp("trtB")]
    live = " or ".join("UnitName('target') == '%s'" % esc(nm) for nm in shades)
    # r311 (rows w1 bm-epochronos__pc__w1__20261108-234311): `aura- 65116 18647` and `target 65116 -> player` came at 23:45:11.192, inside
    # k..ke (k 23:45:10.1, the `.die` said 23:45:11.587, `hp- 65118 0/` 23:45:11.660, ke 23:45:13.3): the old ke..be windows opened after
    # their own event. The end is not tied to the death line either: Banish 18647 is a DR spell, so a creature target gets the core's PvE
    # heartbeat (SpellAuraHolder::Update, a break roll every 5 s from the apply; C++ i2/w2 refresh it in the same tick, the shade's rows re-add
    # it up to 1 s later), and r311's break came at the 25 s beat, 0.4 s before the `.die`. So the two event clauses count from k, and two
    # state clauses at be (k+35, SHEET EP6) say the end held: the last `auras 65116:` line has no 18647, the last `target 65116 ->` is One.
    # r310 (rows w1 bm-epochronos__pc__w1__20261108-232857): no `hp- 6511x 0/` in k..ke: One had left map 269 at 23:31:04 (worldport to map 1
    # -8453.4 -4690.7 after the Death Coil horror, the undermap repop of r218), 11 s before k. One's `.gps` before k now says where he stood, and
    # a second gated try picks by the shades' names, then by tab, when the first left no dead shade.
    names = "{%s}" % ", ".join("'%s'" % esc(nm) for nm in shades)

    def kill_read(i):
        return lua("local s = (%s) if (s and UnitIsDead('target')) or (trtKS and not UnitExists('target')) then trtKD = true end "
                   "return 'kill%d=' .. (trtKD and 'dead' or (s and 'alive' or 'none')) .. ' target=' .. (UnitName('target') or 'none') "
                   ".. ' hp=' .. (UnitHealth('target') or -1)" % (live, i),
                   "the read-back of try %d: dead (trtKD) when the shade it picked is dead or gone; a second try only without it" % i)
    kill_shade = [lua("trtGX = nil trtGY = nil trtGZ = nil trtKS = nil trtKD = nil trtKC = nil return 'kpos armed'")] + gps_self("kg") + [
                  lua("return 'kpos=' .. (trtGX and (math.floor(trtGX * 10) / 10 .. ' ' .. math.floor(trtGY * 10) / 10 .. ' ' .. "
                      "math.floor((trtGZ or 0) * 10) / 10) or 'nogps')",
                      "where One stands at the kill (the `.gps` reply in chat also names the map): a missed kill can be read later (r310)"),
                  mark("k"), stamp("trtK"),
                  until("if (%s) and not UnitIsDead('target') then trtKS = true return true end TargetNearestEnemy() return false" % live, every=0.7, mx=14),
                  w(0.5),
                  until("return not ((%s) and not UnitIsDead('target'))" % live, every=1, mx=1, sayc=".die", face=True,
                        c="FALLBACK: the shade dies to a GM `.die`, said only while the target is a living shade (the one at his spot)"),
                  w(1), kill_read(1),
                  until("if trtKD then return true end if (%s) and not UnitIsDead('target') then trtKS = true return true end "
                        "trtKC = (trtKC or 0) + 1 if trtKC <= 3 then TargetByName((%s)[trtKC], true) else TargetNearestEnemy() end return false"
                        % (live, names), every=0.7, mx=14,
                        c="the second try's pick, only when the first left no dead shade: each shade's name, then the tab"),
                  w(0.5),
                  until("return trtKD or not ((%s) and not UnitIsDead('target'))" % live, every=1, mx=1, sayc=".die", face=True,
                        c="FALLBACK: the second `.die`, said only when the first left no dead shade and the target is a living shade"),
                  w(1), kill_read(2), mark("ke")]
    s3 = Step("Banish", "Banish is kept on him while the shade lives; the shade is killed: he fights again within 35 s (EP6)",
              [hold_until("trtB", 15)] + list_auras("bn", n, n) + kill_shade + [hold_until("trtK", 35), mark("be")],
              [aura_has(18647, "bn", "EP6", n, "Banish 18647 is on him 15 s after the push (`tra:1354-1366` / 6511701-6511902)"),
               E("hp- 65117 0/", any_=["hp- 65118 0/", "hp- 65119 0/"], after="k", before="ke", mn=1, premise=True,
                 quote="the shade died to the gated GM kill (FALLBACK); otherwise cannot judge"),
               # r217 (lab question EP6): Banish is an aura only; he never sends a second `attack start` (his one is at the pull). Its end is
               # `aura- 65116 18647` (C++ i2 4.8 s after the shade's death, rows w1 10.8 s), then `target 65116 -> player` and Sand Breath.
               E("aura- 65116 18647", after="k", before="be", mn=1,
                 quote="EP6: the shade dead, Banish ends within 35 s (`tra:1354-1366` / 6511701-6511902)"),
               E("target 65116 -> player", after="k", before="be", mn=1,
                 quote="EP6: and Epochronos turns on One again by k+35 (his target back on One; no new `attack start` is sent)"),
               F("aura+ 65116 18647", after="ke", before="be",
                 quote="EP6: and he is not banished again once the shade is dead (the re-add needs a living shade within 100 yd, `tra:1354-1366`)"),
               F("18647", latest="auras 65116: ", after="k", before="be",
                 quote="EP6: and at k+35 Banish is off him (the last `auras 65116:` line by then has no 18647: an end and a re-add while the shade "
                       "lived do not pass)"),
               E("target 65116 -> player", latest="target 65116 -> ", after="k", before="be",
                 quote="EP6: and at k+35 his target is One (the last `target 65116 ->` line by then)")])
    s4 = push_step(n, 65116, 24, 2, [Hs(2, "change of pace", "EP7: under 25 % 'Time for a change of pace!' once (`tra:1369-1375` / 6511607)", log="chat", mx=1)],
                   "A GM push takes him to 24 %: his yell once (EP7)", "Quarter", wait=4)

    def gobj(m):
        # r217: the wall 4013209 stands at -1432.93 7002.09 (the only 2010865 on 269); the script searches 75 yd, and the fight takes One 60-80 yd
        # from it (Epochronos at -1448.9 6924.6): within 30 yd nothing (w1) or only the doodad 4011310 (i2). The read is 100 yd.
        return [mark(m), say(".gobject near 100", "FALLBACK, a GM read: the objects within 100 yd of One (the sand wall 2010865)"), w(2), mark(m + "e")]
    # Review (Opus, r217): the 100 yd read does not bring him within his script's 75 yd of the wall: he died 79 yd from it on C++ i2
    # (-1448.9 6924.6) and about 150 yd on rows w1 (-1307.2 6924.3), so i2 would show a module red (the wall kept, rightly) and w1 no wall
    # at all. One walks back to his spawn spot (-1441.63 6984.11, 20 yd from the wall), he follows his victim, and his own distance to the
    # wall is read before the kill: a premise, so a fight that ends out of the script's reach reads "cannot judge", never red.
    # r218 (rows w1 bm-epochronos__pc__w1__20261107-202615): the Swoop knockbacks drifted the rows fight to about -1307 6924 (z -32); the
    # 133.6 yd walk back ran off the ledge (trt.log 19:28:57 "blocked at X -1276.7 Y 7062.8"), One fell, the core's undermap repop put him
    # on map 1 (-8453.4 -4690.7, 20:28:59.5) and the Death step read nothing of the Morass (`ep9near=no d=13638`, `hp- 65116 0/` 0x). C++
    # i2 needed an 8 yd walk. One's own `.gps` first: more than EPO_FAR yd from the spawn spot, a marked hop takes him there, then the walk.
    # Review (Opus, r218): after the hop he has up to 134 yd to run back (r218 w1), longer than the 6 s + pick before his `.gps`: only
    # after a hop (trtEPH), One waits until Epochronos is within 30 yd (CheckInteractDistance 4 on benilla), up to 25 s; none goes on (EP9's
    # ep9near premise then reads it). The walk branch (C++ i2, 8 yd) is unchanged.
    back = gps_self("eb") + [
            lua("trtEPH = nil if not trtGX or math.sqrt((trtGX - (%g)) ^ 2 + (trtGY - (%g)) ^ 2) > %g then SendChatMessage('.go xyz %g %g %g 269', 'SAY') "
                "trtEPH = true return 'epback=hop' end return 'epback=walk'" % (EPO_SPAWN[0], EPO_SPAWN[1], EPO_FAR, EPO_SPAWN[0], EPO_SPAWN[1], EPO_Z),
                FALL_HOP % "the fight drifted more than %g yd from Epochronos's spawn spot (the long walk back runs off the ledge, r218 w1): "
                           "the hop to it; he follows his victim" % EPO_FAR), w(4),
            walk_to(EPO_SPAWN[0], EPO_SPAWN[1], "a player's walk back to Epochronos's spawn spot, 20 yd from the sand wall: he follows his victim"),
            until("if not trtEPH then return true end if UnitName('target') == '%s' and not UnitIsDead('target') and CheckInteractDistance('target', 4) "
                  "then return true end TargetByName('%s', true) return false" % (esc(n), esc(n)), every=1, mx=25,
                  c="only after the hop: Epochronos runs back to his victim, held until he is within 30 yd, up to 25 s (none goes on)"),
            w(6), pick_alive(n, every=0.5, mx=8), lua("trtGX = nil trtGY = nil return 'gw0'")] + gps_unit("gw") + [
            lua("if not (trtGX and trtGY) then return 'ep9near=nogps' end local dx = trtGX - (%g) local dy = trtGY - (%g) "
                "local d = math.sqrt(dx * dx + dy * dy) return 'ep9near=' .. ((d <= 70) and 'yes' or 'no') .. ' d=' .. math.floor(d)" % EPO_WALL,
                "Epochronos's distance to the sand wall 4013209: his script removes it within 75 yd of him"),
            # r308 (w2-20261108-225044 bm-epochronos, trt 415977da): gn1, the ep9near window's end, stood at 22:53:33.771, 1 ms before the
            # read's lua.log line (22:53:33.772), the premise nelze; the race of level_read (r306): the wait keeps the line inside on any trt
            w(0.5)]
    death = Step("Death", "One walks back near the sand wall, Epochronos follows and dies to a gated GM kill: the sand wall is gone (EP9)",
                 back + gobj("gn1") + kills([(n, 65116)], "", 4) + gobj("gn2"),
                 [E("ep9near=yes", "lua", after="gw", before="gn1", mn=1, premise=True,
                    quote="Epochronos stands within 70 yd of the sand wall before the kill (his script searches 75 yd around himself, `tra:1258-1271`); "
                          "otherwise cannot judge"),
                  E("Found near gameobjects", "chat", after="gn1", before="gn1e", mn=1, premise=True, quote="the `.gobject near` read answers before the kill"),
                  E("Found near gameobjects", "chat", after="gn2", before="gn2e", mn=1, premise=True, quote="and after it"),
                  E("hp- 65116 0/", after="d", before="de", mn=1, premise=True, quote="the gated GM kill landed (FALLBACK); otherwise cannot judge"),
                  E("2010865", "chat", any_=["4013209"], after="gn1", before="gn1e", mn=1,
                    quote="EP9: before his death the sand wall 2010865 (guid 4013209) is within 100 yd (`.gobject near 100`; his script searches 75 yd)"),
                  F("2010865", "chat", any_=["4013209"], after="gn2", before="gn2e",
                    quote="EP9: and gone after it (`tra:1258-1271` / 6511602, `rows:225`, `rows:409-411`)"),
                  E("We are infinite", "chat", after="d", before="de", mn=1, quote="EP9: and his yell 'We are infinite...'")])
    hd = ("Measures W2 (at Epochronos; W3 recorded), X1, EP1-EP7, EP9. EP8 and EP10 are not read. The shade of EP5 is recorded by entry (any of the three). "
          "The SHEET's Timers step is folded into Pull.")
    add("bm-epochronos", "Epochronos", "The Black Morass: Time-Lord Epochronos -- Sand Breath, Swoop, Arcane Blast, the shade, Banish, the sand wall (EP1-EP7, EP9)",
        finish(setup, [s1, s2, s3, s4, death]), est_of(250, "epochronos"), "both", [hd], trash_why=trash_why("epochronos"))


# ---------------------------------------------------------------- bm-shades
def card_shades():
    lk, ka, va = NM(65117), NM(65118), NM(65119)
    setup = sum_setup("Setup: a new Black Morass instance, the way in, a walk 43 yd in from the entrance, the Lich King shade summoned there (W2 at it)",
                      [65117], spot=SUMMON_SPOT)

    def scr(tg):
        return F("aura+ player 7074", after="p" + tg, before="pe" + tg,
                 quote="SH5: no Screams 7074 on One (`tra:1431-1446`: the else sets the timer to 1000, so it fires only on an update over 1 s; no rows, D19): silent in the whole fight")
    # r217: no Plague on either mode. Death and Decay 11433 (2 s cast, then a 10 s channel: attributesEx 0x4, aura on One a+10..a+20, both
    # modes) is still channelled at a+15, so DoCastSpellIfCan fails (casting) and the timer is reset to 15 s anyway (`tra:1452-1474`; 6511703 has
    # no retry flag): the first Plague is at a+30. The fight is held to a+35.
    w1 = [Wa("SH1", 65117, "player", 19280, 29, 33, "Plague 19280 on One at 30 s: the 15 s cast falls in the Death and Decay channel and is lost "
             "(`tra:1452-1476` / 6511703, `rows:237`, D10: One alone gets one)", since="p1"),
          Wn("SH2", 65117, 11433, 7, 10, "Death and Decay 11433 at 8 s (`tra:1414`, `tra:1481-1487` / 6511704)", since="p1"),
          Wn("SH3", 65117, 28412, 4, 7, "Death Coil 28412 at 5 s (`tra:1415`, `tra:1493-1499` / 6511705)", since="p1"),
          Wn("SH4", 65117, 19777, 5, 8, "Dark Strike 19777 at 6 s (`tra:1416`, `tra:1505-1511` / 6511706)", since="p1"), scr("1")]
    s1 = pull_at("1", lk, 65117, 35, w1, "The Lich King shade is pulled as a player and fights One 35 s: Plague, Death and Decay, Death Coil, Dark Strike (SH1-SH4, SH5 silent)",
                 step="LichKing", heal_at=(8, 14, 21, 27))
    k1 = out_at("1", lk, 65117, "The Lich King shade dies to a gated GM kill", step="LichKingDeath")
    a, c = summon_block(65118, "2", w2=False)
    w2 = [Wn("SH6", 65118, 19630, 7, 10, "Cone of Fire 19630 at 8 s (`tra:1417`, `tra:1523-1529` / 6511803)", since="p2"),
          Wa("SH7", 65118, "player", 9482, 0, 3, "Amplify Flames 9482 on One at 0.5 s (`tra:1418`, `tra:1535-1552` / 6511804 -> 269020, D9)", since="p2"),
          Wn("SH8", 65118, 20228, 9, 12, "Pyroblast 20228 at 10 s (`tra:1419`, `tra:1559-1565` / 6511805)", since="p2"), scr("2")]
    s2 = pull_at("2", ka, 65118, 14, w2, "Kael'thas' shade is summoned and pulled as a player: Cone of Fire, Amplify Flames, Pyroblast (SH6-SH8)", step="Kaelthas", heal_at=(7,))
    s2.actions = a + s2.actions
    s2.checks = c + s2.checks
    k2 = out_at("2", ka, 65118, "Kael'thas' shade dies to a gated GM kill", step="KaelthasDeath")
    a, c = summon_block(65119, "3", w2=False)
    fl = "start 15234 by 65119"
    w3 = [Wn("SH10", 65119, 23106, 7, 10, "Chain Lightning 23106 at 8 s (`tra:1420`, `tra:1582-1588` / 6511905)", since="p3", al=fl),
          # r217: the cloud at fl+19.06 (C++ i2) and fl+20.95 (rows w1: the rows' bolts come about 10 % slower, flags 9 retry): window 17..23.
          Wn("SH11", 65119, 26550, 17, 23, "Lightning Cloud 26550 at 18 s (`tra:1421`, `tra:1594-1600` / 6511906)", since="p3", al=fl),
          Wn("SH12", 65119, 15234, 0, 6, "Lightning Bolt 15234 every second (`tra:1422`, `tra:1606-1612` / 6511907): at least twice", since="p3", al=fl, mn=2), scr("3")]
    s3 = pull_at("3", va, 65119, 30, w3, "Lady Vashj's shade is summoned and pulled as a player: Lightning Shield, Chain Lightning, Lightning Cloud, the bolts (SH9-SH12)",
                 step="Vashj", first=fl, heal_at=(10, 20), mids=[(3, list_auras("v1", va, va))])
    s3.actions = a + s3.actions
    s3.checks = c + s3.checks + [aura_has(20545, "v1", "SH9", va, "Lightning Shield 20545 is kept on her, no melee (`tra:1577-1580` / 6511903-6511904)")]
    k3 = out_at("3", va, 65119, "Lady Vashj's shade dies to a gated GM kill", step="VashjDeath")
    hd = ("Measures W2 (at the Lich King shade; W3 recorded), X1, SH1-SH12 (SH5 as a silence in each fight). The three shades are summoned 43 yd in from the entrance (no spawns, SHEET 1.1; r218: a fight at the entrance drifts into the way out) "
          "with GM on, one after the other; the SHEET's Summon steps are folded into the pull steps. Vashj has no melee: her pull waits for her first bolt and her windows are anchored on it.")
    add("bm-shades", "Epochronos", "The Black Morass: Epochronos's shades -- the Lich King, Kael'thas, Lady Vashj (SH1-SH12)",
        finish(setup, [s1, k1, s2, k2, s3, k3]), 200, "both", [hd], trash="keep", trash_why=SKIP_CLEAR)


# ---------------------------------------------------------------- bm-rotmaw
def card_rotmaw():
    n = NM(65122)
    setup = spawn_setup("Setup: a new Black Morass instance, the trash clear (SHEET 5.1), a hop to Rotmaw, the world proof (W2 at Rotmaw)", "rotmaw", 2577960)
    w1 = [Wn("RO1", 65122, 7102, 0, 3, "Contagion of Rot 7102 at 1 s (`tra:1655`, `tra:1670-1681` / 6512202, `rows:250`, D25: the first cast only)"),
          Wn("RO5", 65122, 25051, 4, 7, "Sunder Armor 25051 at 5 s (`tra:1658`, `tra:1742-1750` / 6512204)"),
          Wn("RO2", 65122, 25371, 9, 12, "Consume 25371 at 10 s (`tra:1683-1728` / 6512203, `rows:251`, `rows:442-449`)"),
          Wc("RO2", 65122, "is consuming", 9, 17, "the emote naming One (`PMonsterEmote`, `tra:1719`)"),
          E("ro2 moved=no", "lua", after="r2", within=4, mn=1,
            quote="RO2: One is within 2 yd of him, moved into him while he consumes (`tra:1683-1728`)"),
          Wn("RO3", 65122, 10689, 24, 28, "Knockback 10689 on the meal about 15.5 s after the Consume (`tra:1696-1712` / 269021, `rows:540-544`, D11)"),
          # r217: the Knockback at a+26 lets One out (`scale player 0.50 -> 1.00` with it, i2 18:39:58.188, w1 18:39:08.104) and Rotmaw runs
          # after him at once (`move 65122 run to` 1.1 s later): by the old distance read at a+32 he was in melee again (d=4 / 3). The let-out is
          # read on the wire now.
          T(att(65122), "scale player 0.50 -> 1.00", 24, 4, "RO3: and One is let out, his size back (`tra:1696-1712` / 269021), in a+24..a+28"),
          E("move 65122 run to", after="p", anchor="scale player 0.50 -> 1.00", plus=0, within=3, mn=1,
            quote="RO3: and Rotmaw runs after him: One is away from him again (within 3 s of the let-out)"),
          Wn("RO4", 65122, 28467, 26, 40,
             "Mortal Wound 28467 about 14 s after the Consume (`tra:1730-1740` / 6512205, `rows:253`, D12). RED on C++: the timer wraps during the consume, never again")]
    read1 = [pick_alive(n, every=0.5, mx=8)] + gps_unit("r1") + [lua("return trtsnap()")] + gps_self("r2") + [lua("return trtmoved('ro2', 2)"), w(1)]
    s1 = pull_at("", n, 65122, 46, w1, "Rotmaw is pulled as a player: Contagion, Sunder Armor, Consume with One inside him, the Knockback, Mortal Wound (RO1-RO5)",
                 trash="rotmaw", heal_at=(5, 22, 38), mids=[(14, read1)])
    ev = pull_at("2", n, 65122, 13, [Wn("RO6", 65122, 25371, 9, 12, "after an evade Consume again at 10 s: not rooted, aggressive (`tra:1651-1663` / 6512201, `rows:249`)", since="p2")],
                 "GM on: Rotmaw evades; One pulls him again and he consumes again (RO6)", step="Evade", heal_at=(5,))
    # (lint straight-walk-in): the evade pull walks in on the ground the first pull fought on, from where that fight ended; the
    # Setup's same-level read (sl0, One beside Rotmaw's spawn) is its premise. No second read: after the knockbacks One may stand farther off
    # than any honest distance bound, and the walk-in is the one the first pull already made on this ground.
    ev.actions = gm_on() + [mark("e"), w(15)] + ev.actions
    k = out_at("2", n, 65122, "Rotmaw dies to a gated GM kill")
    hd = ("Measures W2 (at Rotmaw; W3 recorded), X1, RO1-RO6. EXPECTED RED: C++ RO4 (D12: Mortal Wound never comes, the timer wraps during the first consume). "
          "RO3 and RO4 are read in the one Fight step with RO1, RO2 and RO5: the windows are anchored on the pull (a), the Consume cast at about a+10. "
          "The SHEET's Consume, Meal and Wound steps are folded into it (a window cannot cross a step). On rows the first run records RO2 / RO3 with a20's B64 in mind (lab question 7.6).")
    add("bm-rotmaw", "Rotmaw", "The Black Morass: Rotmaw -- Contagion, Sunder Armor, Consume, the meal, Mortal Wound, the evade (RO1-RO6)",
        finish(setup, [s1, ev, k]), est_of(150, "rotmaw"), "both", [hd], trash_why=trash_why("rotmaw"))


# ---------------------------------------------------------------- bm-mossheart
def card_mossheart():
    n = NM(65124)
    setup = spawn_setup("Setup: a new Black Morass instance, the trash clear (SHEET 5.1), a hop to Mossheart, the world proof (W2 at her), god mode on One",
                        "mossheart", 2577961, post=GOD_ON)
    st = Step("Stealth", "Mossheart stands in Stealth 1787 out of combat (MO1)", list_auras("ms", n, n),
              [aura_has(1787, "ms", "MO1", n, "Stealth 1787 out of combat (`tra:1833-1836` / 6512401-6512403, `rows:254-256`)")])
    w1 = [Wc("MO2", 65124, "sanctity of the morass", 0, 3, "her aggro yell (`tra:1796-1800` / 6512404)"),
          Wc("MO7", 65124, "very earth rises", 24, 28, "and the Tangle Roots yell (`tra:1790`, `tra:1875-1884` / 6512411)"),
          Wn("MO7", 65124, 20699, 24, 27, "Tangle Roots 20699 at 25 s"),
          Wn("MO8", 65124, 6866, 17, 20, "Moss Covered Hands 6866 at 18 s (`tra:1791`, `tra:1886-1910` / 6512412)"),
          Wc("MO8", 65124, "covers", 17, 21, "and her emote 'Mossheart covers <One> with moss!'"),
          Wn("MO8", 65124, 6870, 35, 38, "Moss Covered Feet 6870 at 36 s, with the hands still on One"),
          Wc("MO8", 65124, "covers", 35, 39, "and her emote again")]
    s1 = pull_at("", n, 65124, 41, w1, "Mossheart is pulled as a player and fights One 41 s: the yell, Thorns, Tangle Roots, Moss Covered Hands and Feet (MO2, MO3, MO7, MO8)",
                 trash="mossheart", heal_at=(10, 20, 30), mids=[(3, list_auras("mt", n, n))])
    s1.checks.append(aura_has(8148, "mt", "MO3", n, "Thorns 8148 kept in combat at a+3 (`tra:1841-1844` / 6512407)"))
    p1 = push_step(n, 65124, 70, 1, [Hs(1, "start 20664 by 65124", "MO4: under 75 % Rejuvenation 20664 (`tra:1789`, `tra:1846-1855` / 6512408, `rows:261`)")],
                   "A GM push takes Mossheart to 70 %: Rejuvenation (MO4)", "Push70", wait=4)
    p2 = push_step(n, 65124, 49, 2, [Hs(2, "aura+ player 14535", "MO5: under 50 % Dredge Sickness 14535 on One within 10 yd (`tra:1813-1827`, `tra:1861-1866` / 6512409 -> 269022)")],
                   "A GM push takes her to 49 %: Dredge Sickness (MO5)", "Push49", wait=4)
    p3 = push_step(n, 65124, 24, 3, [Hs(3, "aura+ player 14535", "MO6: under 25 % the same again (`tra:1868-1873` / 6512410)")],
                   "A GM push takes her to 24 %: Dredge Sickness again (MO6)", "Push24", wait=4)
    # Review: Dredge Sickness 14535 lasts 300 s (durationIndex 5), so MO5's is still on One at the 24 % push, and a second AddAura
    # (`tra:1813-1827` / command 74) may only refresh it: no `aura+`. One drops it first (player setup); the heal's reply hold after it
    # is the barrier (commands run in order), so it is gone before the push.
    p3.actions = [SELF_PICK, w(0.5), say(".unaura 14535", "FALLBACK, setup: One drops MO5's Dredge Sickness, so MO6's comes as a new aura"), w(1)] + p3.actions
    k = out_at("", n, 65124, "Mossheart dies to a gated GM kill: her say (MO10)", checks=[
        E("I failed", "chat", after="d", before="de", mn=1, quote="MO10: her death say 'I failed...' (`tra:1808-1811` / 6512406)")])
    hd = ("Measures W2 (at Mossheart; W3 recorded), X1, MO1-MO8, MO10. She is stealthed and walks a short path: her spot is her live position, and if the player's pick cannot find "
          "her the pull is the GM hit (marked FALLBACK). The SHEET's Timers step is folded into Pull. Dredge Sickness lasts 300 s: "
          "One drops MO5's (`.unaura 14535`, player setup) before the 24 % push, so MO6's is a new `aura+`.")
    add("bm-mossheart", "Mossheart", "The Black Morass: Mossheart -- Stealth, Thorns, Rejuvenation, Dredge Sickness, Tangle Roots, moss (MO1-MO8, MO10)",
        finish(setup, [st, s1, p1, p2, p3, k]), est_of(180, "mossheart"), "both", [hd], trash_why=trash_why("mossheart"))


# ---------------------------------------------------------------- bm-antnormi
def card_antnormi():
    n = NM(65125)
    setup = spawn_setup("Setup: a new Black Morass instance, the trash clear (SHEET 5.1), a hop to Antnormi, the world proof (W2 at her)", "antnormi", 2563178, pal=True)
    w1 = [Wc("AN1", 65125, "You again", 0, 3, "her first aggro yell (`tra:1961-1967` / 6512501, `rows:266`, `rows:467-469`)"),
          Wc("AN1", 65125, "We are Infinite", 0, 3, "and the second"),
          Wn("AN2", 65125, 21919, 11, 14, "Thrash 21919 at 12 s (`tra:1947`, `tra:1973-1981` / 6512503)"),
          Wc("AN3", 65125, "bellowing roar", 19, 22, "the warning emote at 20 s (`tra:1983-1995` / 6512504 -> 269023, `rows:269`, `rows:550`)"),
          Wn("AN3", 65125, 16096, 24, 28, "and Cowering Roar 16096 about 5 s after it"),
          E("start 17234 by 65125", after="k", within=4, mn=1, when=["class=Paladin"], when_log="lua",
            quote="AN4: One casts Holy Light at a+14 (k): Shadow Shock 17234 at the caster within k..k+4 (`tra:1949`, `tra:2000-2006` / 6512505)")]
    s1 = pull_at("", n, 65125, 30, w1, "Antnormi is pulled as a player and fights One 30 s: her yells, Thrash, the roar; One casts Holy Light at a+14 (AN1-AN4)", trash="antnormi",
                 heal_at=(8, 20), mids=[(14, lh_cast("k"))])
    s2 = push_step(n, 65125, 19, 1, [Hs(1, "aura+ 65125 28131", "AN5: under 20 % Enrage 28131 (`tra:2027-2033` / 6512507, `rows:272`)"),
                                     Hs(1, "Let time undo you", "AN5: and her yell once", log="chat", mx=1)],
                   "A GM push takes Antnormi to 19 %: Enrage and her yell once (AN5)", "Enrage", wait=4)
    k = out_at("", n, 65125, "Antnormi dies to a gated GM kill: her say (AN7)", checks=[
        E("My death changes nothing", "chat", after="d", before="de", mn=1, quote="AN7: her death say (`tra:1955-1959` / 6512502)")])
    hd = "Measures W2 (at Antnormi; W3 recorded), X1, AN1-AN5, AN7. AN6 (the five-minute enrage) is not read. The SHEET's Timers step is folded into Pull."
    add("bm-antnormi", "Antnormi", "The Black Morass: Antnormi -- the yells, Thrash, the roar, Shadow Shock, Enrage (AN1-AN5, AN7)",
        finish(setup, [s1, s2, k]), est_of(150, "antnormi"), "both", [hd], trash_why=trash_why("antnormi"))


# ---------------------------------------------------------------- bm-chronormu
def card_chronormu():
    n = NM(50117)
    setup = sum_setup("Setup: a new Black Morass instance, the way in, god mode on One, Chronormu summoned at the entrance (W2 at him)", [50117], pre=GOD_ON)
    # Review: CH1 max 99, not 1 -- 25148 shows on several wire lines of one spawn (the `seen` auras, `auras 50117:`, `aura+`), a recorded line must not go red.
    setup.checks.append(E("25148", after="n", within=8, mn=0, mx=99,
                          quote="CH1: at spawn asleep, Sleep Visual 25148 (`chr:54-64` only in EnterEvadeMode / 5011701, `rows:274`, `rows:485-488`, D17) "
                                "(recorded, not asserted: 230 section 6.2 found no creature_template_addon table on the lab DB and his template auras NULL)"))
    # Review: CH2 is read as a state at a+3, not as the `aura-` transition: on C++ he spawns without 25148 (230 section 6.2: no addon,
    # template auras NULL; the C++ adds it only in EnterEvadeMode), so an `aura-` never comes there and the old clause was a false red.
    w1 = [Wn("CH3", 50117, 15284, 4, 7, "Cleave 15284 at 5 s (`chr:37`, `chr:76-82` / 5011704, `rows:277`)"),
          Wn("CH3", 50117, 15284, 10, 16, "and again 6-8 s later"),
          Wn("CH4", 50117, 20717, 29, 32, "Sand Breath 20717 at 30 s (`chr:38`, `chr:88-94` / 5011705)"),
          Wn("CH5", 50117, 23310, 39, 42, "Time Lapse 23310 at 40 s (`chr:39`, `chr:100-107` / 5011706, `rows:498-499`)"),
          # r218: the frenzy came at a+124.0 (C++ i2) and a+124.9 (rows w1), 0x in a 119..122 window: its timer ends at 120 s while a cast
          # runs (C++: Sand Breath 20717 at a+120.0, a 2 s cast, then Time Lapse and Cleave at a+122; rows: Time Lapse a+120.4, Sand Breath
          # a+122.6), and DoCastSpellIfCan fails while casting, so the Enrage retries after them (`chr:114-120`). Window 119..128, held to 130.
          Wn("CH6", 50117, 12686, 119, 128, "Enrage 12686 at 120 s, or right after the cast that runs then (`chr:40`, `chr:114-120` / 5011707, `rows:280`, `rows:500-501`)"),
          Wc("CH6", 50117, "goes into a frenzy", 119, 129,
             "and the emote '%s goes into a frenzy!' (`DoScriptText(-1000001)`: no such script text, D15; rows: -1000005). RED on C++ (an error line, no emote); "
             "230 section 6.9: only -1000005 exists" % n)]
    s1 = pull_at("", n, 50117, 130, w1, "Chronormu is pulled as a player and fights One 130 s: awake, Cleave, Sand Breath, Time Lapse, the frenzy (CH2-CH6)",
                 step="Fight", heal_at=(10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 118, 125), mids=[(3, list_auras("cw", n, n))])
    s1.checks += [E("Target unit has", "chat", after="cw", before="cwe", mn=1, premise=True,
                    quote="the `.list auras` read on him at a+3 came back (`Target unit has N auras:`); otherwise CH2 cannot be judged"),
                  F("id: 25148 ", "chat", after="cw", before="cwe",
                    quote="CH2: aggro, awake: no Sleep Visual 25148 on him at a+3 (`chr:46-52`, `chr:70-74` / 5011703, `rows:276`, `rows:493-495`; "
                          "on rows the `aura- 50117 25148` of the wake is in the wire)")]
    p = push_step(n, 50117, 80, 1, [], "A GM push takes Chronormu to 80 %, GM on: he leaves the fight, asleep, his health whole (CH7)", "Evade", wait=1)
    p.actions += [mark("e")] + gm_on() + [w(14), pick(n, every=0.5, mx=16), w(0.5), mark("q"), lo_hi("ch7", 99, 100), w(2), mark("qe")]
    p.checks += [E("aura+ 50117 25148", after="e", within=16, mn=1,
                   quote="CH7: asleep again after the evade: Sleep Visual 25148 back within 16 s (`chr:54-64` / 5011702, `rows:275`, D14). "
                         "On C++ this half may pass: the override adds 25148 but never calls the base evade (D14), the health clause below is the red"),
                 E("ch7=ok", "lua", after="q", before="qe", mn=1,
                   quote="CH7: and his health whole again (99-100 %). RED on C++: he never leaves combat, his health stays")]
    k = out_at("", n, 50117, "Chronormu dies to a gated GM kill")
    hd = ("Measures W2 (at the summoned Chronormu; W3 recorded), X1, CH1 (recorded), CH2-CH7. EXPECTED RED: C++ CH6 (D15: no frenzy emote, an error line; 230 section 6.9: "
          "script_texts -1000005 exists, -1000001 does not), C++ CH7 (D14: no evade). Section 6.2: creature_template_addon does not exist on the lab DB and the template "
          "row of 50117 exists, so CH1 stays recorded. The Summon step is folded into Setup, Timers into Fight; One is healed every 10 s. 7.3: whether the summon's AI gets the instance data is for the first C++ run.")
    add("bm-chronormu", "Chronormu", "The Black Morass: Chronormu -- asleep, awake, Cleave, Sand Breath, Time Lapse, the frenzy, the evade (CH1-CH7)",
        finish(setup, [s1, p, k]), 240, "both", [hd], trash="keep", trash_why=SKIP_CLEAR)


# ---------------------------------------------------------------- bm-gerastrasz
def card_gerastrasz():
    n = NM(50080)
    setup = sum_setup("Setup: a new Black Morass instance, the way in, the Commander summoned at the entrance (W2 at him)", [50080])
    w1 = [Wc("GE1", 50080, "disrupt our majestic plan", 0, 3, "his aggro yell (`ger:54-62` / 5008001, `rows:282`)"),
          Wn("GE2", 50080, 20691, 2, 7, "Cleave 20691 at 3-6 s (`ger:46`, `ger:193-199` / 5008007, `rows:288`)"),
          Wn("GE3", 50080, 19717, 9, 13, "Rain of Fire 19717 at 10-12 s (`ger:45`, `ger:178-188` / 5008006)"),
          Wc("GE3", 50080, "sky will fall", 9, 14, "and his yell")]
    s1 = pull_at("", n, 50080, 14, w1, "The Commander is pulled as a player and fights One 14 s: the yell, Cleave, Rain of Fire (GE1-GE3)", heal_at=(7,))
    fl = "seen 50088 hp"
    echo = push_step(n, 50080, 74, 1, [Hs(1, fl, "GE4: under 75 % an echo 50088 (`ger:91-112`, `ger:119-130` / 5008003 -> 269025, `rows:284`, `rows:509`): exactly one", mn=1, mx=1),
                                       Hs(1, "I am eternal", "GE4: and his yell", log="chat"),
                                       Hs(1, "prepares to sacrifice himself", "GE4: and the echo's emote", log="chat")],
                     "A GM push takes the Commander to 74 %: the echo, his yell and its emote; the echo heals him, Blood Funnel twice (GE4, GE5)", "Echo", wait=5)
    # r217: the echo dies of its own Blood Funnel drain (500/s from its first funnel at seen+20) at seen+42.7 (C++ i2 18:47:56.662) / seen+43.4
    # (rows w1 18:38:15.839), 3-4 s before the 49 % push landed: on rows a new echo came at 49 % and was set alight at 24 % (GE6 / GE7 shifted
    # one push). The Echo step now ends at trtE+30 (trtE = h1+7; GE5's second window closes at seen+34 = trtE+28): the push lands at about
    # trtE+32.6, 4 s before the echo's death, the echo at about 1600 health.
    echo.actions += [stamp("trtE"), hold_until("trtE", 12)] + heal() + [hold_until("trtE", 24)] + heal() + [hold_until("trtE", 30), mark("fe")]
    echo.checks += [Wn("GE5", 50088, 24617, 19, 23, "Blood Funnel 24617 on the Commander from 20 s (`ger:157-175` / 5008801, `rows:281`, `rows:502-504`)", since="h1", al=fl, mx=1),
                    Wn("GE5", 50088, 24617, 29, 34, "and again 10.35 s later", since="h1", al=fl, mx=1)]
    ign = push_step(n, 50080, 49, 2, [Hs(2, "hp- 50088 0", "GE6: under 50 % his echo set alight and dead (`ger:77-89`, `ger:132-141` / 5008004, `rows:285`, `rows:515-518`)"),
                                      Hs(2, "start 18432 by 50080", "GE6: Fire Nova 18432 once. RED on C++: `IgniteEcho` runs every update, Fire Nova again and again (D18)", mx=1),
                                      Hs(2, "USELESS MINION", "GE6: and his yell once. RED on C++ (D18)", log="chat", mx=1)],
                    "A GM push takes him to 49 % with the echo alive: the echo set alight, Fire Nova and the yell once (GE6)", "Ignite", wait=15)
    third = push_step(n, 50080, 24, 3, [Hs(3, fl, "GE7: under 25 % a new echo, 50088 seen again (`ger:143-153` / 5008005). RED on C++: the guid is still set, no echo (D18)"),
                                        Hs(3, "I am eternal", "GE7: and 'I am eternal!' again", log="chat")],
                      "A GM push takes him to 24 %: a third echo (GE7)", "Third", wait=6)
    # Review: the echo leaves by DisappearAndDie (C++) / command 18 despawn (rows, `rows:507`): no damage, so `gone 50088` is the line,
    # `hp- 50088 0` the other form. On C++ no third echo lives (D18), so the echo half is asked only when the read before GM on found one.
    echo_nm = NM(50088)
    home = Step("Home", "GM on: the Commander goes home, his echo gone, 'Already? So soon...' (GE8)",
                [mark("e"), pick(echo_nm, every=0.5, mx=6), w(0.5),
                 lua("return 'ge8echo=' .. ((UnitName('target') == '%s' and not UnitIsDead('target')) and 'alive' or 'none')" % esc(echo_nm),
                     "a player's look: is an echo alive before GM on (on C++ D18 leaves none)")]
                # r217 C++ i2: he evaded at 18:48:29.881 and ran home (10 s path) from -1899 6607, 108 yd from his summon spot; the say is a
                # MonsterSay, heard about 25 yd off: One was out of earshot. With GM on One goes to the summon spot (the entrance) to hear it.
                + gm_on() + [say(".go xyz %g %g %g 269" % ENTRANCE, "FALLBACK, setup: One at the Commander's summon spot (the entrance), in earshot of his say at home"),
                             w(15), mark("ee")],
                [E("Already? So soon", "chat", after="e", before="ee", mn=1, quote="GE8: home: 'Already? So soon...' (`ger:64-75` / 5008002, `rows:283`)"),
                 E("gone 50088", any_=["hp- 50088 0"], after="e", before="ee", mn=1, when=["ge8echo=alive"], when_log="lua",
                   quote="GE8: and his echo gone (`ger:69-72` DisappearAndDie / 5008002 command 18, `rows:507`); asked only when an echo was alive at e")])
    hd = ("Measures W2 (at the summoned Commander; W3 recorded), X1, GE1-GE8. EXPECTED RED: C++ GE6 and GE7 (D18: below 50 % Fire Nova and the yell every update, no third echo). "
          "One is healed between the pushes; the card ends with GM on so the Fire Nova spam stops (7.7). The Summon step is folded into Setup; the echo summon needs the instance data (7.3). "
          "The Funnel step is folded into the Echo step. GE8's echo half is asked only when a look before GM on finds an echo alive (on C++ D18 leaves none: that half is n/a and the Home step reads unjudged there, the card is red on GE6/GE7 anyway).")
    add("bm-gerastrasz", "Gerastrasz", "The Black Morass: Commander Gerastrasz -- the yell, Cleave, Rain of Fire, the echoes, Blood Funnel, the ignition (GE1-GE8)",
        finish(setup, [s1, echo, ign, third, home]), 180, "both", [hd], trash="keep", trash_why=SKIP_CLEAR)


# ---------------------------------------------------------------- bm-neto
NETO_MAP1, NETO_269 = 2567870, 2569315


def card_neto():
    nm = NM(65130)
    acts, chk = bm_head()
    acts += hop(NETO_MAP1, "Neto's spawn on map 1 (guid %d)" % NETO_MAP1)
    acts += lab_proof(nm)
    chk += w2_sv(cls(CLASS[65130]), nm)
    setup = setup_step("Setup (map 1): a hop to Neto's spawn at the gate, the world proof (W2 at him)", acts, chk)
    guests = ["seen %d hp" % e for e in (65132, 65133, 65134, 65135, 65136, 65137)]
    sh = Step("Show", "Two cycles of Neto's show from his spawn: 'Next up', two guests (NE1, NE2)",
              [mark("sh"), w(72), mark("she")],
              [E("Next up", "chat", after="sh", before="she", mn=2,
                 quote="NE1: his show, a cycle about 31 s: 'Next up ... ' twice in 70 s (`neto:125-470` / 6513004 -> 6513020/6513021 -> 6513031-6513046, `nrows:89-223`, D20)"),
               E("seen 65131 hp", any_=guests, after="sh", before="she", mn=0, mx=20,
                 quote="NE2: guests 65131-65137 summoned; which ones is recorded in the wire, not asserted (D21: never the same twice in a row on C++, may repeat on rows)")])
    g1 = Step("Gossip1", "One talks to Neto on map 1: no option (NE3)",
              list(GM_OFF) + [pick_alive(nm, every=0.5, mx=16), click(NETO_MAP1, "One talks to Neto"), w(2), mark("g1"),
                              lua("local a = GetGossipOptions() return 'gopts=' .. (a and 'some' or 'none')"),
                              lua("return 'gtext=' .. tostring(GetGossipText())"), w(1), mark("g1e"),
                              lua("CloseGossip() return 'closed'")],
              [E("gopts=none", "lua", after="g1", before="g1e", mn=1,
                 quote="NE3: on map 1 his gossip has no option (`neto:488-501`; rows: menu 65130 has no map-1 row, D24)"),
               E("gtext=", "lua", after="g1", before="g1e", mn=1,
                 quote="NE3: the gossip text is recorded, not asserted (230 section 6.4: npc_text 91976 exists and 91978 does NOT, so D24 is confirmed: the text is missing on both modes)")])
    a, c = enter_map()
    inn = Step("In", "One walks into the area trigger 1632 on a new instance (X1)", gm_on() + a, c)
    uns = Step("Unseen", "GM off, 10 yd from Neto on map 269: no sand wall, nobody to target (NE4)",
               gm_on() + hop(NETO_269, "Neto's spawn on map 269 (-1532.3 7114.5 24.4)") + [A({"step_back": 10}, "a player's step back to 10 yd")] + list(GM_OFF)
               + [lua("ClearTarget() return 'clear'"), w(1), mark("u1"),
                  lua("TargetByName('%s', true) return 'tbn'" % esc(nm)), w(1),
                  lua("return 'neto=' .. tostring(UnitName('target'))", "the target read a call later (a frame late after TargetByName)"), w(1), mark("u1e")],
               [E("neto=nil", "lua", after="u1", before="u1e", mn=1,
                  quote="NE4: on 269 he is unseen to a player with no sand wall within 50 yd (`neto:108-118`; rows: Super Invis 8149, `nrows:82-89`, D22): TargetByName finds nobody")])
    wall = Step("Wall", "GM on: a sand wall beside him, then GM off: he is seen (NE5)",
                gm_on() + [say(".gobject tmpadd 2010865 600", "FALLBACK, setup: a sand wall 2010865 beside Neto (the premise of NE5; ar01)"), w(3)] + list(GM_OFF)
                + [lua("ClearTarget() return 'clear'"), w(3), mark("w1"),
                   lua("TargetByName('%s', true) return 'tbn'" % esc(nm)), w(1),
                   lua("return 'neto=' .. tostring(UnitName('target'))", "the target read a call later (a frame late after TargetByName)"), w(1), mark("w1e")],
                [E("neto=%s" % nm, "lua", after="w1", before="w1e", mn=1,
                   quote="NE5: with a sand wall within 50 yd he is seen: TargetByName finds him (`neto:108-118`; rows: 8149 off, 6513002)")])
    g2 = Step("Gossip269", "One talks to Neto on map 269 and picks 'I will make this right.': the whisper and the place (NE6)",
              [walk_to(-1532.3, 7114.5, "a player's walk to Neto"), w(2), pick_alive(nm, every=0.5, mx=16), click(NETO_269, "One talks to Neto"), w(2), mark("g2"),
               lua("SelectGossipOption(1) return 'picked'"), w(5)] + gps_self("g3") + [
               lua("local d = math.sqrt((trtGX - -1557.8) ^ 2 + (trtGY - 7102.3) ^ 2) return 'ne6=' .. (d <= 3 and 'ok' or ('far' .. math.floor(d)))"), w(1), mark("g2e")],
              [E("Good luck with the challenges ahead", "chat", after="g2", before="g2e", mn=1,
                 quote="NE6: the whisper 'Good luck with the challenges ahead.' (`neto:503-527` / gossip option 65130/0 -> gossip_scripts 6513001, `nrows:224-241`)"),
               E("ne6=ok", "lua", after="g3", before="g2e", mn=1, quote="NE6: and One at -1557.8 7102.3, within 3 yd")])
    hd = ("Measures W2 (at Neto on map 1; W3 recorded), X1, NE1-NE6, T4 through NE1. NE7 is never provoked: the card never kills or deletes Neto or a guest (SHEET 7.9). "
          "230 section 6.4: npc_text 91976 exists and 91978 does NOT, so D24 is confirmed and the text of NE3 is missing on both modes: recorded, not asserted. "
          "NE2 (the guests) is recorded. Section 6.5: the BM rows are the same on i3, w1 and i1.")
    add("bm-neto", "Neto", "The Black Morass: Neto the Time Weaver -- his show on map 1, the gossip, unseen on 269, the wall, the gossip (NE1-NE6, T4)",
        finish(setup, [sh, g1, inn, uns, wall, g2]), 240, "both", [hd], trash="keep",
        trash_why="nothing is cleared: on map 1 nothing hostile stands by Neto; on 269 only the Time Anomalies and the Entity are within 30 yd, read-only (SHEET 5.1)")


for _f in (card_instance, card_soldier, card_dragonspawn, card_riftweaver, card_whelp, card_timeripper, card_aqir, card_swamp, card_chronar, card_harbinger, card_epochronos, card_shades, card_rotmaw, card_mossheart, card_antnormi, card_chronormu, card_gerastrasz, card_neto):
    _f()


# the owner, 2026-11-08 via the reviewer: Black Morass is done (every bm-* green on rows and on C++), the 8 old cards go (SHEET 2)
RETIRED = [("Chronormu", "b119"), ("Neto", "a46"), ("Neto", "a46c"), ("Neto", "ar01"), ("_dungeon", "a20"), ("_dungeon", "a20i3"),
           ("_events", "b120"), ("_events", "b120b")]
assert len(RETIRED) == 8


def retire():
    for g, cid in RETIRED:
        p = os.path.join(HERE, g, cid)
        if os.path.isdir(p):
            DIRTY.append(p)
            if not CHECK_ONLY:
                shutil.rmtree(p)


def update_index(cards):
    """INDEX.md is generated by `trt cases list --index`; the Black Morass rows are kept in step here: the new ids come in id order."""
    path = os.path.join(ROOT, "INDEX.md")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    tail = raw.endswith(nl)
    lines = raw.split(nl)
    if tail:
        lines = lines[:-1]
    mine = {c.cid for c in cards}
    gone = {cid for _g, cid in RETIRED}

    def rid(line):
        return line.split("|")[1].strip() if line.startswith("| ") else None
    lines = [x for x in lines if rid(x) not in mine and rid(x) not in gone]
    for c in sorted(cards, key=lambda c: c.cid):
        row = "| %s | %s/%s/%s | %s | %s |" % (c.cid, DUNGEON, c.group, c.cid, DUNGEON, c.title)
        at_ = len(lines)
        for i, x in enumerate(lines):
            r = rid(x)
            if r and r not in ("id", "---") and not x.startswith("|---") and r > c.cid:
                at_ = i
                break
        lines.insert(at_, row)
    text = nl.join(lines) + (nl if tail else "")
    if text != raw:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)


def main():
    CARDS.extend(pali_twins(CARDS))
    plain_of(CARDS)
    for c in CARDS:
        write_card(c)
    retire()
    update_map(CARDS)
    update_index(CARDS)
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:")
            for p in DIRTY:
                print("  " + p)
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
    else:
        print("wrote %d cards%s" % (len(CARDS), (", changed " + str(len(DIRTY))) if DIRTY else ""))


main()
