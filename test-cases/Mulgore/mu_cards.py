#!/usr/bin/env python
"""The Mulgore test cards: the generator of test-cases/Mulgore/<subject>/card.toml (2 cards, ids `mu-*`).

Spec: test-cases/Mulgore/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan). One file per planned unit,
played on a C++ world (mod-zone-mulgore loaded: i2 / w2) and on a rows world (the module not loaded: i3 / w1). Both cards play Orko, the
level 60 Orc Warrior (`[env] party = ["Orko"]`, Horde, alone: a Horde lead takes no bots), so Skorn Whitecloud, Zarlman and the guards of
Bloodhoof Village are friendly and no faction change or GM walk is needed. `python mu_cards.py` writes the cards; `--check` writes nothing and
exits 1 when a file differs. The helpers up to the line `# ==== Mulgore pieces` are those of test-cases/Elwynn-Forest/el_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATED_BY = "core:test-cases/Mulgore/mu_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []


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



def esc(name):
    """A unit name inside a Lua '...' literal. The runner's slot renamer turns every whole-word One / Two / Three of a card string
    into the slot's name, so "Elder 'One Eye'" would become "Elder 'Onem Eye'" and no pick would match. A base
    name inside a unit name is split into two literals ('...On' .. 'e...'), which the renamer passes and Lua joins."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=1, mx=8):
    """Select a unit as a player: re-pick by name until it is the target (a corpse of that name is picked too)."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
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


def timeout_of(seconds):
    return int(math.ceil((seconds * 1.3 + 150) / 10.0)) * 10


def duration_of(seconds):
    return "s" if seconds < 120 else "m" if seconds < 600 else "l" if seconds < 1800 else "x"

def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    return out


def put(path, text):
    """Write a card (LF line ends); a file that already holds exactly this text is left alone."""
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
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


FACE = A({"face": "target"}, "a player who watches an event turns to the unit he has selected")


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]



# ==== Mulgore pieces
LEAD = "Orko"
VISION = "The Plains Vision"
VISION_ENTRY = 2983
VISION_SPELL = 4981
SKORN_GUID = 26779
SKORN_XYZ = (-2335.79, -354.018, -8.70432)
MAUR_GUID = 26893
MAUR_XYZ = (-2227.54, -365.72, -9.27941)
FIRE_XYZ = (-2240.45, -400.991, -9.42564)
# The drink spot: on the straight line from Maur Raincaller's spawn to the Tribal Fire, 7 yd short of the fire (30.6 yd of walk, 7.8 yd
# from the wolf's first point). The line to Zarlman's spot passes 1.0 yd from the fire 37.5 yd into the walk, and the fire stops it.
DRINK_XY = (-2238.04, -394.42)
WATER = 4823
CPP_CLASS = "plainVisionAI"
ROWS_CLASSES = ["ReactorAI", "CreatureEventAI"]
SKORN_TEXT = "Come closer, young one"
STORY_TEXT = "I have run through these plains"
STORY_OPTION = "Tell me a story, Skorn."
QUEST_861 = "The Hunter's Way"

# The wolf's path (`swp:44`, script_waypoint 2983), as the wire writes a point (one decimal).
P0 = "move 2983 walk to -2237.2 -402.2"
P1 = "move 2983 walk to -2177.2 -454.2"
P2 = "move 2983 walk to -2122.7 -446.4"
P4 = "move 2983 walk to -2052.3 -354.8"
P9 = "move 2983 walk to -1828.6 -30.1"
P18 = "move 2983 walk to -1516.2 350.1"
P18_XY = (-1516.17, 350.146)
START_END = 19
ROWS_PATH = "Motion type = WAYPOINT_MOTION_TYPE"

LUA_MU = (
    "function trtbag() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:" + str(WATER) + ":') then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtwater() for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:" + str(WATER) + ":') then UseContainerItem(b, s) return 'mu use=used' end end end "
    "return 'mu use=none' end "
    "if not trtGW then trtGW = CreateFrame('Frame') trtGW:RegisterEvent('CHAT_MSG_SYSTEM') trtGW:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end "
    "return 'mu helpers'")

SETUP_WHY_PV = ("the fixed cost of a Plains Vision run: one hop to Maur Raincaller in Bloodhoof Village (a new character has no short way there), "
                "god mode, the Water (its quest chain needs a gathering round of Mulgore, SHEET 4.1) and the place read; a one-unit subject "
                "cannot make it smaller")
SETUP_WHY_SK = ("the fixed cost of a Skorn run: one hop to Skorn Whitecloud in Bloodhoof Village (a new character has no short way there), "
                "god mode and the place read; a one-unit subject cannot make it smaller")
TRASH_PV = ("the card plays in Bloodhoof Village and then follows the wolf 1170 yd over the plains to Seer Wiserunner; nothing there is cleared, "
            "and Orko (level 60, god mode, Horde, so the guards and the villagers are friendly) is not stopped by what he passes")
TRASH_SK = ("the card plays at one spot (Skorn Whitecloud's, reached by one hop); nothing near him is read, selected or attacked, and the "
            "Horde villagers are friendly to Orko")

WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: i2 / w2, mod-zone-mulgore loaded: the module's scripts) and on a rows world (rows run: "
             "i3 / w1, the module not loaded, the core's own AI and gossip). The world picks the mode; the card neither cleans nor switches it. "
             "The card plays Orko, the level 60 Orc Warrior (Horde, alone, no bots): Skorn Whitecloud, Zarlman and the guards are friendly to him. "
             "Quote keys: mu = modules/mod-zone-mulgore/src/mulgore.cpp, swp = sql/base/tw_world_script_waypoint.sql:44, spl = sql/base/tw_world_spell_template.sql:4168, "
             "itm = sql/base/tw_world_item_template.sql:169, cre = sql/base/tw_world_creature.sql:58, bgo = sql/base/tw_world_gameobject.sql:56, "
             "w0507 / w0507b / w0508 / w0510 = the world updates of 2026-05-07 (165648 / 184157), 2026-05-08 and 2026-05-10, fac = sql/base/tw_world_faction_template.sql:51, "
             "ngo = sql/base/tw_world_npc_gossip.sql:39, gmo = sql/base/tw_world_gossip_menu_option.sql:52, bt = sql/base/tw_world_broadcast_text.sql:49; the lines are those of the SHEET.")


def fresh_pick():
    """ClearTarget lands a frame late: the first tick after it can still read the unit it cleared, so the pick waits a second before its first tick."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"), w(1)]


def here(tag, x, y, z, near, why):
    """Orko's own place after a hop or a walk, against a spot: the GM `.gps` reads the selection, so he selects himself first."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "Orko's own place: the GM `.gps` reads the selection, Orko"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: Orko's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'mu %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'mu %s ok ' .. t end return 'mu %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("mu %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def bag_read(tag, what):
    return [mark(tag), lua("return 'mu %s bag=' .. trtbag()" % tag, what), w(1), mark(tag + "e")]


def hop_name(g):
    return {SKORN_GUID: "Skorn Whitecloud's spawn %.2f %.2f" % SKORN_XYZ[:2], MAUR_GUID: "Maur Raincaller's spawn %.2f %.2f" % MAUR_XYZ[:2]}[g]


def setup(text, hop_guid, spot, near, why_spot, want_water):
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_MU, "the card's Lua helpers: the Water's count and use, the `.gps` reader"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go creature %d" % hop_guid, "FALLBACK, setup: the one hop to the subject's spot in Bloodhoof Village (`cre:58`); `.go creature` follows the live spot"), w(8)]
    chk = []
    if want_water:
        acts += [lua("if trtbag() < 1 then SendChatMessage('.additem %d', 'SAY') return 'mu water added' end return 'mu water held'" % WATER,
                     "FALLBACK, setup: the Water of the Seers comes from the Rite of Vision chain (771 asks for a gathering of Well Stones and Ambercorn round Mulgore, "
                     "then Zarlman's brew, SHEET Q1), a long round; added only if the bag has none (max_count 1)"), w(2)] + \
            bag_read("b0", "the Water is in the bag")
        chk.append(E("mu b0 bag=1", "lua", after="b0", before="b0e", mn=1, premise=True,
                     quote="Q1: Orko holds the one Water of the Seers 4823 before the use (`itm:169`, max_count 1)"))
    acts += here("sp", spot[0], spot[1], spot[2], near, "the place read after the hop") + [say(".gm off"), w(1), mark("su")]
    if want_water:
        chk.append(F("seen %d " % VISION_ENTRY, "wire", after="s0", before="su", premise=True,
                     quote="no Plains Vision stands in Bloodhoof Village before the card's own drink: a wolf left by a stopped run would be picked instead of the "
                           "new one; otherwise cannot judge"))
    chk.append(here_check("sp", "the hop put Orko on the level (|dz| < 3 yd) within %d yd (2D) of %s (`.go creature`, `Commands.cpp:9286`): %s; otherwise cannot judge" %
                          (near, hop_name(hop_guid), why_spot)))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, acts, chk, control=True)


# ---------------------------------------------------------------- mu-plains-vision
LOOP = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end FollowUnit('target') "
        "if trtGX and ((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) <= 400 then trtEnd = true return true end return false" % (VISION, VISION, P18_XY[0], P18_XY[1]))


def card_vision():
    setup_st = setup("Setup: god mode, one hop to Maur Raincaller 38 yd from the Tribal Fire, the Water of the Seers", MAUR_GUID, MAUR_XYZ, 15,
                     "the Far step's use is made from the far spot, 37.6 yd from the fire (PV1)", True)

    # Far: the Water used from the bag away from the fire.
    acts = [mark("f"), lua("return trtwater()", "the Water is used from the bag as a player (UseContainerItem over the bags for item 4823), 37.6 yd from the fire"),
            w(7)] + barrier("gf") + [mark("fx")] + bag_read("b1", "PV1: the failed use did not use the Water up")
    chk = [E("mu use=used", "lua", after="f", within=3, mn=1, premise=True, quote="PV1: the Water was used from the bag; otherwise cannot judge"),
           F("seen %d" % VISION_ENTRY, "wire", after="f", before="fx",
             quote="PV1: no vision comes 37.6 yd from the fire: the spell needs a Tribal Fire within its focus radius 10 yd (`spl:4168` requiresSpellFocus 9, `w0508:832` radius 10); "
                   "the window is the 8 s after the use"),
           E("X: ", "chat", after="f", before="fx", mn=1, premise=True,
             quote="PV1: a `.gps` reply lands inside the window, so the silence of the forbid above is read, not assumed"),
           E("cast failed %d reason 0x5e" % VISION_SPELL, "wire", after="f", before="fx", mn=1,
             quote="PV1: the server refuses the cast for its missing focus: wire `cast failed 4981 reason 0x5e`, SPELL_FAILED_REQUIRES_SPELL_FOCUS "
                   "(`SpellDefines.h:380`, reason 94 = 0x5e; `spl:4168` requiresSpellFocus 9)"),
           E("mu b1 bag=1", "lua", after="b1", before="b1e", mn=1,
             quote="PV1: the failed cast kept the Water (`spl:4168` focus 9: the cast fails before the item is spent)")]
    s_far = Step("Far", "Orko uses the Water 38 yd from the Tribal Fire: no vision comes, the Water stays (PV1)", acts, chk)

    # Drink: the walk to the fire, the use, the cast's start. The vision comes at the cast's end, in Start, where its first move is read.
    acts = [mark("wb"), A({"walk_to": [DRINK_XY[0], DRINK_XY[1]]}, "a player's walk straight toward the Tribal Fire, stopping 7 yd short of it (`bgo:56`): the straight line to Zarlman's spot met the fire"),
            w(2), mark("wbe")] + \
        here("fp", FIRE_XYZ[0], FIRE_XYZ[1], FIRE_XYZ[2], 9, "the use is made inside the fire's 10 yd focus radius") + [
        mark("u1"), lua("return trtwater()", "PV2: the Water is used from the bag as a player, at the fire"),
        wait_for("wire", "start %d by player" % VISION_SPELL, 5, after="u1", c="PV2: the cast starts on the wire (the step ends with it; the summon comes 30 s later, in Start)")]
    chk = [E("reached X", "trt", after="wb", before="wbe", mn=1, premise=True,
             quote="the walk ends within a yard of the drink spot %.2f %.2f, 7 yd short of the fire (trt.log `walk ... reached X`); a blocked walk leaves Orko away from it and the use proves nothing, so the step cannot be judged" % DRINK_XY),
           here_check("fp", "Orko stands inside the Tribal Fire's focus radius 10 yd (2D within 9 yd of -2240.45 -400.991, `bgo:56`, `w0508:832`) on its level: the Water's focus is met (PV1); otherwise cannot judge"),
           E("mu use=used", "lua", after="u1", within=3, mn=1, premise=True, quote="PV2: the Water was used from the bag at the fire; otherwise cannot judge"),
           E("start %d by player" % VISION_SPELL, "wire", after="u1", within=3, mn=1, mx=1,
             quote="PV2: the drink at the fire starts the cast of Inducing Vision, its focus met (`spl:4168` 4981, castingTimeIndex 9): wire `start 4981 by player` within 3 s of the use")]
    s_drink = Step("Drink", "Orko walks to the fire and drinks the Water: the vision's cast begins (PV2)", acts, chk)

    # Start: the cast's end and the summon, the Water used up, the world read, the first points. The summon is waited for here, so the
    # first move (2.5 s after it) is read from the summon itself, not from where a step happens to start.
    acts = [A({"wait_for": {"log": "wire", "text": "seen %d " % VISION_ENTRY, "within": 40, "after": "s3", "mark": "d"}},
              "PV2: the vision's first sighting at the cast's end (a miss stops the timeline: the summon is the card's subject); the cast takes 30 s"),
            lua("trtD = GetTime() - 0.3 return 'mu clock'", "the card's clock: the summon, 0.3 s ago (the wolf's 2.5 s start, its 10 s wait and its walk count from it)"),
            w(2.7)] + bag_read("b2", "PV3: the Water is used up") + [
        say(".gm on"), w(1), pick(VISION, every=0.5, mx=16), w(0.5)] + barrier("gb2") + [
        mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2 / PV4, the AI class of the selected vision and its escort line"),
        wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie"),
        say(".gm off", "the follow is a player's: GM off (the guards of Bloodhoof and Thunder Bluff are friendly to Orko)"), w(1)] + fresh_pick() + [
        lua("trtGX = nil trtGY = nil trtGZ = nil return 'reset'", "the `.gps` reader is clean before the Walk"),
        pick(VISION, every=0.5, mx=16), w(0.5), FACE,
        lua("FollowUnit('target') return 'mu follow'", "Orko follows the wolf as a player (card Lua cannot move him otherwise; the follow starts while the wolf waits at its first point)"),
        until("FollowUnit('target') return trtD ~= nil and GetTime() - trtD >= %d" % START_END, every=1, mx=40,
              c="the card's clock: %d s after the summon (the wolf's first move, its 10 s wait and its move on, about 14 s after the summon, lie behind; "
                "the window of the move to point 1 ends inside this step), the follow renewed each second" % START_END),
        mark("sx")]
    chk = [E("seen %d " % VISION_ENTRY, "wire", after="s3", within=40, mn=1, mx=1,
             quote="PV2: the cast's end summons one vision at the drinker (`spl:4168` SUMMON_WILD 2983 at the caster, `SpellEffects.cpp:2583-2660`; castingTimeIndex 9, a 30 s cast): "
                   "one first sighting of 2983 within 40 s of the step's start, which follows the cast's start by about 3 s"),
           E("mu b2 bag=0", "lua", after="b2", before="b2e", mn=1,
             quote="PV3: the Water is used up (`itm:169` charges -1) three seconds after the summon (the cast's end)"),
           E(CPP_CLASS, "chat", any_=ROWS_CLASSES, after="ai", before="aie", mn=1, premise=True,
             quote="W2: the vision answers `.npc aiinfo` with %s (the C++ world, `mu:92-95`, `CreatureAISelector.cpp:44-46`) or %s (the rows world: `ReactorAI`, `CreatureEventAI` after R1); neither, and the world cannot be judged" %
                   (CPP_CLASS, " / ".join(ROWS_CLASSES))),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           E("EscortAI. Player 0 [", "chat", any_=[ROWS_PATH], after="ai", before="aie", mn=1,
             quote="PV4: the vision has started its walk with no player tied to it. C++: the escort line `EscortAI. Player 0 [maxDist=...]` (`mu:79-83` Start(false, 0, ...), "
                   "`ScriptedEscortAI.cpp:468-527`, `GetAIInformation` `:550-555`). Rows (R1): no escort; the walk is the entry's path started by the SPAWNED rule, "
                   "read as `%s (2)` (`.npc aiinfo` motion line); the C++ escort walks by point moves and never shows it. D1: neither line on a rows world "
                   "without R1 (`ReactorAI` stands where it was summoned, motion type idle)" % ROWS_PATH),
           E(P0, "wire", anchor="seen %d " % VISION_ENTRY, plus=1.5, within=3, mn=1,
             quote="PV5: 2.5 s after the summon the vision walks to point 0 by the fire, -2237.22 -402.207 (`ScriptedEscortAI.cpp:30`, `:44`, `:292-297`, `swp:44`): wire `move 2983 walk to` its end point, "
                   "1.5 to 4.5 s after the first sighting of 2983 (rows R1: the path's start delay 2500 ms, the same move); D1: red on a rows world until R1"),
           F("move %d " % VISION_ENTRY, "wire", without=[" stop at "], anchor=P0, plus=0.5, within=8.5,
             quote="PV5: it waits 10 s at point 0 (`swp:44` wait 10000, `ScriptedEscortAI.cpp:429`): no move of 2983 in the 9 s after the first one; D1"),
           E(P1, "wire", anchor=P0, plus=9, within=7, mn=1,
             quote="PV5: after the wait it walks on to point 1, -2177.19 -454.185 (`swp:44`): the move comes 9 to 16 s after the first (the walk to point 0 is about 1.6 s, the wait 10 s); D1"),
           F("attack start by %d on " % VISION_ENTRY, "wire", after="s3", before="sx",
             quote="PV10: the vision never attacks by sight: NO_AGGRO, `CanInitiateAttack` false (`Creature.cpp:2547`, `ScriptedEscortAI.cpp:143`); the window is the Start step")]
    s_start = Step("Start", "The cast ends: one Plains Vision appears, the Water is used up; the vision walks to the fire's point 0, waits 10 s, walks on; its AI is read (W2, PV2, PV3, PV4, PV5, PV10)", acts, chk)

    # Walk: the follow to the Seer.
    acts = [lua("trtGX = nil trtGY = nil trtGZ = nil trtEnd = nil return 'reset'", "the `.gps` reader and the end flag are clean"), w(0.5),
            until(LOOP, sayc=".gps", every=2, mx=148, mk="e",
                  c="Orko follows the wolf as a player; every 2 s a `.gps` of the selected wolf, and the loop ends when the wolf is within 20 yd of point 18, by Seer Wiserunner (PV6)"),
            w(2.5, "the move to point 18 is sent when the wolf reaches point 17, 13.8 yd before it: at most about 1.3 s after the loop's last read"), mark("e2")]
    chk = [E(P2, "wire", after="s4", within=25, mn=1, premise=True,
             quote="PV6: the vision walks on: its move to point 2, -2122.69 -446.433 (`swp:44`), is seen within 25 s of the Walk's start; a wolf that does not walk (D1) makes the Walk cannot judge"),
           E(P4, "wire", after="s4", within=45, mn=1,
             quote="PV6: it walks to point 4, -2052.26 -354.836, 250.5 yd from point 0 at 5 yd/s (`swp:44`, `Unit.cpp:7724`): the move is sent as it reaches point 3, about 28 s into the Walk, the window allows 45 s; walk, never run"),
           E(P9, "wire", after="s4", within=135, mn=1,
             quote="PV6: it walks to point 9, -1828.63 -30.0814, 649.7 yd from point 0 (`swp:44`): the move is sent as it reaches point 8, about 107 s into the Walk, the window allows 135 s (25 % for the pathing)"),
           E(P18, "wire", after="s4", before="e2", mn=1,
             quote="PV6: it walks to point 18, -1516.17 350.146, 1171.7 yd from point 0 (`swp:44`), 234 s at 5 yd/s: the move is sent as it reaches point 17, about 227 s into the Walk, before the loop's end near the Seer plus 2.5 s"),
           F("move %d run to " % VISION_ENTRY, "wire", after="s4", before="e2",
             quote="PV6: the vision walks the whole path, never runs (`ScriptedEscortAI.cpp:519` SetWalk, `speed_walk` 2)"),
           F("attack start by %d on " % VISION_ENTRY, "wire", after="s4", before="e2",
             quote="PV10: the vision never attacks by sight on the whole way (NO_AGGRO, `Creature.cpp:2547`); the window is the Walk")]
    s_walk = Step("Walk", "Orko follows the vision over the plains: it walks the points 2, 4, 9 and 18, never runs, never attacks (PV6, PV10)", acts, chk)

    # End: its removal.
    acts = [mark("ge0"), lua("return 'mu end=' .. tostring(trtEnd and true or false)", "the Walk's loop ended near point 18 (the flag it sets)"), w(1), mark("ge0e"),
            FACE, lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(1),
            A({"shot": "seer"}, "the wolf at Seer Wiserunner's path end, by eyes (taken here, not in the Walk: the shot may take 5 s, and the removal comes 5 s after the arrival)"),
            w(1), w(18), mark("ge"),
            lua("ClearTarget() return 'clear'", "the pick goes: the cleanup picks the wolf again, if it is still there"), w(1),
            lua("TargetByName('%s', true) return 'asked'" % VISION, "the cleanup: a vision still standing (a rows world, D2) is picked"), w(1),
            lua("if UnitName('target') == '%s' then SendChatMessage('.gm on', 'SAY') SendChatMessage('.die', 'SAY') SendChatMessage('.gm off', 'SAY') return 'mu cleanup=die' end "
                "return 'mu cleanup=none'" % VISION, "FALLBACK, clean up: a wolf left standing is killed (a temporary summon is removed once dead), not judged; none stands on a C++ world"), w(2)]
    chk = [E("mu end=true", "lua", after="ge0", before="ge0e", mn=1, premise=True,
             quote="PV7: the Walk's loop ended with the wolf within 20 yd of point 18 (the C++ walk was followed to its end); a wolf that never got there (D1) makes the End cannot judge"),
           E("gone %d " % VISION_ENTRY, "wire", after="s5", before="ge", mn=1,
             quote="PV7: at point 18 it waits 5 s and is removed (C++: `ScriptedEscortAI.cpp:256-283` ResetCreature, DisappearAndDie; rows R1: the last point's DESPAWN_CREATURE "
                   "5000 ms, an unsummon; `swp:44` wait 5000): wire `gone 2983`, 5 to 9 s after the Walk's loop ended, after the End's start (about 2.6 s after it); "
                   "neither removal leaves a corpse, so both read the same; D2: a rows world without R1 keeps the summon, red there"),
           F("seen %d" % VISION_ENTRY, "wire", anchor="gone %d " % VISION_ENTRY, plus=0.2, within=5.5,
             quote="PV7: no corpse, no return and no second wolf after the removal (DisappearAndDie or unsummon of a temporary summon); D2"),
           EYES("seer", "PV7: the wolf at Seer Wiserunner's path end (arriving or in its 5 s wait), Orko near it; read by eyes")]
    s_end = Step("End", "The vision is removed at Seer Wiserunner: gone, no second wolf (PV7)", acts, chk)

    add("mu-plains-vision", "Plains-Vision",
        "Mulgore: the Water of the Seers is refused away from the fire, drunk at it; the Plains Vision walks to Seer Wiserunner and is removed (W2, PV1-PV7, PV10)",
        finish(setup_st, [s_far, s_drink, s_start, s_walk, s_end]), 460, SETUP_WHY_PV, TRASH_PV,
        ["Measures W2, PV1-PV7, PV10 (SHEET 5: Setup, Far, Drink, Start, Walk, End). Orko is a Horde lead: Zarlman, Skorn and the Bloodhoof and Thunder Bluff guards are friendly, so the follow "
         "is made as a player with GM off and no faction is changed. FALLBACKs: the hop to Maur Raincaller, god mode, and the Water by `.additem` "
         "(the chain's 771 asks for a gathering round of Mulgore). C++ expected green; rows after R1 expected green too (the walk read off the rows' path motion type, the removal by unsummon). Rows without R1 expected RED at Start (D1: no `move 2983`, no walk line), and the Walk and End then "
         "cannot be judged by their premises (no move to point 2, no flag from the loop); a rows wolf stands at the fire, so the Walk's loop runs its 296 s and the End's cleanup kills it. "
         "The steps are cut where a window needs its anchor inside one step: the summon and the first two moves are read in Start (the first move anchored on the summon, the second on the first move), the later ones in Walk from its start "
         "(19 s after the summon; the windows allow 25 % or more on the walk), the removal in End. The wolf walks only while its grid is active and the wire writes a ground move only within 60 yd of the "
         "player, so Orko follows it from the first point on (SHEET 7 point 3). RUN ORDER: mu-skorn-story first, then this card, one Orko at a time; a rerun waits until no Plains Vision stands at the fire (its Setup refuses one); no other card or player stands within 200 yd "
         "of the wolf's path while it runs. Nothing is left behind: the Water is used up, the wolf is removed (or killed by the cleanup)."])


# ---------------------------------------------------------------- mu-skorn-story
def lread(tag, code, what):
    return [mark(tag), lua(code, what), w(1), mark(tag + "e")]


LUA_OPEN = "return 'mu open=' .. tostring(GossipFrame and GossipFrame:IsVisible() and true or false)"
LUA_TEXT = "return 'mu text=[' .. string.gsub(tostring(GetGossipText()), '%s+', ' ') .. ']'"
LUA_OPTS = ("local o = { GetGossipOptions() } local s = '' local n = 0 for i = 1, table.getn(o), 2 do s = s .. '[' .. tostring(o[i]) .. ']' n = n + 1 end "
            "return 'mu opts n=' .. n .. ' ' .. s")
LUA_QUESTS = ("local a = { GetGossipAvailableQuests() } local b = { GetGossipActiveQuests() } "
              "return 'mu quests avail1=' .. tostring(a[1]) .. ' act1=' .. tostring(b[1])")
LUA_SELECT = ("local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do if string.find(tostring(o[i]), 'Tell me a story', 1, true) then "
              "SelectGossipOption((i + 1) / 2) return 'mu sel=ok ' .. ((i + 1) / 2) end end return 'mu sel=none'")


def card_skorn():
    setup_st = setup("Setup: god mode, one hop to Skorn Whitecloud in Bloodhoof Village", SKORN_GUID, SKORN_XYZ, 20,
                     "the click is made from beside him", False)
    # `.npc aiinfo` on Skorn: the build proof of `lab = false` (no test knob line) and the AI recorded against the run's world (W3: ReactorAI on both); no clause reads the class.
    ai = [w(0.5), say(".gm on"), w(1), pick("Skorn Whitecloud", every=0.5, mx=16), w(0.5)] + barrier("gb") + [
        mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: the build proof of `lab = false` and Skorn's AI recorded (W3), not a verdict"),
        wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie")] + fresh_pick() + [say(".gm off"), w(1)]
    setup_st.actions = setup_st.actions[:-1] + ai + setup_st.actions[-1:]
    setup_st.checks.insert(-1, E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
                                 quote="W3: Skorn answers `.npc aiinfo` (the reply is the build proof of `lab = false`; his AI class, ReactorAI on both worlds, is recorded in the chat log, `mu:107-111` gives him no AI)"))

    acts = [mark("k"), A({"click": SKORN_GUID}, "the player's click on Skorn Whitecloud: the client opens his gossip (a click by his database guid, 5 s to stream, within reach after the hop)"), w(2)] + \
        lread("go", LUA_OPEN, "the gossip frame is open") + \
        lread("tx", LUA_TEXT, "SK1: the greeting text as the client shows it") + \
        lread("qs", LUA_QUESTS, "SK2: the quest menu of the gossip frame") + \
        lread("op", LUA_OPTS, "SK3: the options of the gossip frame")
    chk = [E("mu open=true", "lua", after="go", before="goe", mn=1, premise=True,
             quote="SK1: Skorn's gossip frame is open after the click (Skorn is friendly to a Horde player: faction 104 is hostile only to the Alliance, `fac:51`, `Player.cpp:3351-3352`); otherwise cannot judge"),
           E(SKORN_TEXT, "lua", after="tx", before="txe", mn=1,
             quote="SK1: the greeting is text 522 \"Come closer, young one. ...\" (C++ `mu:46` SEND_GOSSIP_MENU(522); rows: the core's `npc_gossip` (26779, 522), `ngo:39`, `Player.cpp:14406-14415`; `bt:49` 2467); D5 equal on both"),
           E("mu quests avail1=%s act1=nil" % QUEST_861, "lua", after="qs", before="qse", mn=1,
             quote="SK2: the quest menu comes with the greeting: for a Horde Orko Skorn offers 861 'The Hunter's Way' (races 434, `w0507:1816`, `w0507b:7182`) and Orko has taken none of his quests (C++ `mu:40-41` "
                   "PrepareQuestMenu; rows `PrepareQuestMenu` in `Player.cpp:14232`); D6 equal on both"),
           E("mu opts n=1 [%s]" % STORY_OPTION, "lua", after="op", before="ope", mn=1,
             quote="SK3: exactly one option, \"Tell me a story, Skorn.\", while 770 is not rewarded (C++ `mu:43-44`; rows: menu 0 has no option for the GOSSIP flag, `gmo:52`); D7: red on a rows world until R2")]
    s_greet = Step("Greeting", "Orko clicks Skorn Whitecloud: the greeting, the quest menu and the one option \"Tell me a story, Skorn.\" (SK1, SK2, SK3)", acts, chk)

    acts = [mark("t"), lua(LUA_SELECT, "the option is chosen by its text, as a player clicks it (SelectGossipOption)"), w(3)] + \
        lread("tx2", LUA_TEXT, "SK4: the story text as the client shows it") + [
        FACE, A({"shot": "story"}, "Skorn's story in the gossip frame, by eyes"), w(1),
        lua("CloseGossip() return 'closed'", "the window is closed the way a player closes it"), w(1)]
    chk = [E("mu sel=ok", "lua", after="t", within=3, mn=1, premise=True,
             quote="SK4: the option \"Tell me a story, Skorn.\" was there and was chosen; D7: a rows world has none (R2), then the Story cannot be judged on top of the Greeting's red"),
           E(STORY_TEXT, "lua", after="tx2", before="tx2e", mn=1,
             quote="SK4: the story text 523 \"I have run through these plains ...\" follows (C++ `mu:53-54` SEND_GOSSIP_MENU(523); `bt:49` 2471); D7"),
           EYES("story", "SK4: Skorn's story shown in the gossip frame; read by eyes")]
    s_story = Step("Story", "Orko chooses the option: Skorn tells the story of the plains (SK4)", acts, chk)

    add("mu-skorn-story", "Skorn-Whitecloud",
        "Mulgore: Skorn Whitecloud greets Orko, offers his quest and the story, and tells it (SK1-SK4)",
        finish(setup_st, [s_greet, s_story]), 60, SETUP_WHY_SK, TRASH_SK,
        ["Measures SK1-SK4 (SHEET 5: Setup, Greeting, Story). Orko is a Horde lead, so Skorn (faction 104) talks to him and no faction change is made; the SHEET's Restore step has nothing to restore "
         "and is dropped. FALLBACKs: the hop to Skorn and god mode. No in-game world proof (W3: Skorn has no module AI); the run is recorded against its world (i2 / w2 C++, i3 / w1 rows). C++ expected green. "
         "Rows expected RED at the Greeting's option read (D7) until R2, and the Story cannot be judged by its premise (no option to choose); the greeting text and the quest menu (D5, D6) are green on both. "
         "The quest menu clause expects 861 'The Hunter's Way' on Orko; a world whose 861 does not show to a level 60 Orc Warrior reds it on both worlds alike (SHEET 7 point 7). "
         "RUN ORDER: this card first (about a minute), then mu-plains-vision; one Orko at a time. Nothing is left behind."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Mulgore/mu_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Mulgore/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "keep"')
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-mulgore"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "mu"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Mulgore"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-mulgore/",')
    L.append("]")
    L.append('dungeon = "Mulgore"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-mulgore/", "rows:20261110150000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % LEAD)
    L.append("group = false")
    L.append("")
    for st in c.steps:
        luaends = set(d.get("before") for d in st.checks if d.get("log") == "lua" and d.get("before"))
        acts2 = []
        for (d, cm) in st.actions:
            if "mark" in d and d["mark"] in luaends and acts2 and "lua" in acts2[-1][0]:
                acts2.append(({"wait": 1}, "margin: the chunk's line lands before the mark"))
            acts2.append((d, cm))
        st.actions = acts2
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in st.actions:
            if "shot" in d and "+" not in d["shot"]:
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


CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, header):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.trash_why, self.header = setup_why, trash_why, header
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, header):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, header))


def main():
    card_skorn()
    card_vision()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:")
            for p in DIRTY:
                print("  " + p)
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
    else:
        print("wrote %d cards%s" % (len(CARDS), (", changed " + str(len(DIRTY))) if DIRTY else ""))


if __name__ == "__main__":
    main()
