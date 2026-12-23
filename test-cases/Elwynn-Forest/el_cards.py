#!/usr/bin/env python
"""The Elwynn Forest test cards: the generator of test-cases/Elwynn-Forest/Henze-Faulk/<card>/card.toml (3 cards, ids `el-*`).

Spec: test-cases/Elwynn-Forest/SHEET.md (the row ids of section 1 are cited in the quotes, with the module / rows lines; section 5 is the card
plan). One file per planned unit, played on a C++ world (mod-zone-elwynn-forest loaded) and on a rows world (the module not loaded, the three
rows updates of the SHEET applied). `python el_cards.py` writes the cards; `--check` writes nothing and exits 1 when a file differs. The helpers
up to the line `# ==== Elwynn Forest pieces` are those of test-cases/Dun-Morogh/do_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATED_BY = "core:test-cases/Elwynn-Forest/el_cards.py"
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


# ==== Elwynn Forest pieces
HENZE = "Henze Faulk"
HENZE_ENTRY = 6172
HENZE_GUID = 81163
HENZE_HP = 205
HENZE_FACTION = 123
HENZE_FLAGS = 4864
SYMBOL = 6866
SPELL = 8593
CPP_CLASS = "npc_henze_faulkAI"
ROWS_CLASS = "CreatureEventAI"
THANKS = "%s says: Thank you, dear Warrior, you just saved my life." % HENZE
THANKS_SHORT = "%s says: Thank you, dear Warrior" % HENZE
HIT = "spell %d by player hit on %d " % (SPELL, HENZE_ENTRY)
# Stormwind's Trade District: game_tele 246 'Stormwind' (-8833.38 628.628 94.0066, `sql/base/tw_world_game_tele.sql`), the hop the Deadmines
# cards play (test-cases/Deadmines/dm_cards.py STORM, run dm-smite w2-20261109-003842: its Setup passed). Map 0, about 1640 yd from Heroes' Vigil.
AWAY_XYZ = ".go xyz -8833.4 628.6 94.1 0"
HENZE_XYZ = (-9129.59, -984.313, 76.1811)

LUA_EL = (
    "function trtbag() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:" + str(SYMBOL) + ":') then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtsym() for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:" + str(SYMBOL) + ":') then UseContainerItem(b, s) return 'el use=used' end end end "
    "return 'el use=none' end "
    "if not trtGW then trtGW = CreateFrame('Frame') trtGW:RegisterEvent('CHAT_MSG_SYSTEM') trtGW:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end "
    "return 'el helpers'")

WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: i2 / w2, mod-zone-elwynn-forest loaded: npc_henze_faulkAI) and on a rows world "
             "(rows run: i3 / w1, the module not loaded, the rows updates 20261020150500, 20261109220000 and 20261110000000 applied, the world "
             "restarted after them: CreatureEventAI). The world picks the mode; the card neither cleans nor switches it. WORLD PROOF (W2): "
             "`.npc aiinfo` on Henze Faulk in the Setup; the AI class is the mode read (npc_henze_faulkAI on C++, CreatureEventAI on rows), the "
             "presence of the rows is not (they are in the database of both). Quote keys: el = modules/mod-zone-elwynn-forest/src/elwynn_forest.cpp, "
             "r150 = sql/database_updates/world/20261020150500_world.sql, r220 = .../20261109220000_world.sql, r100 = .../20261110000000_world.sql, "
             "cre = sql/base/tw_world_creature.sql, w0510 = the world update of his template, w0505 = the world update of the Symbol item; the lines "
             "are those of the SHEET. Henze is immune to players and creatures (unit_flags 4864), so no fight can start with him on either world.")
SETUP_WHY = ("the fixed cost of a Henze Faulk run: one hop to his spawn, the Symbol, god mode, the world read (W2) and his corpse premise; "
             "a one-unit subject cannot make it smaller")
TRASH = ("the card plays at one spot (Henze Faulk's spawn on Heroes' Vigil, reached by one hop) and keeps the trash: the seven Defias Rogue "
         "Wizards 33-55 yd away are out of reach and cannot touch him (IMMUNE_TO_NPC); nothing but Henze is read, selected or attacked")


def sel(tag):
    """A player's pick of Henze, then the `.gps` barrier so the server's selection is his before a GM command."""
    return [pick(HENZE, every=0.5, mx=16), w(0.5)] + barrier("gb" + tag)


def gm_on():
    return [say(".gm on"), w(1)]


def gm_off():
    return [say(".gm visible on", "One is visible first: a GM is not attacked, so no pull can come at `.gm off`"), w(1), say(".gm off"), w(1)]


def info(tag, c="FALLBACK, a GM read: his flags / faction"):
    return [mark(tag), say(".npc info", c), w(2.5), mark(tag + "e")]


def dead_read(tag, what):
    """UnitIsDead answers 1 or nil (health 0 with a max; the dead flag is not read), so it is folded to true / false here; the
    target's name is printed beside it, so a read with no target or the wrong one cannot pass as Henze's."""
    return [mark(tag), lua("return 'el %s dead=' .. tostring(UnitIsDead('target') and true or false) .. ' name=' .. tostring(UnitName('target'))" % tag,
                           what), w(1), mark(tag + "e")]


def dead(tag, yes):
    return "el %s dead=%s name=%s" % (tag, "true" if yes else "false", HENZE)


def use_and_hit(tag, what):
    """A Symbol used from the bag at the mark `tag`, the wait for its hit, 3 s more, the mark `tag`x. Spell 8593 has castingTimeIndex 7
    (`spl:7160`): a 10 s cast, so the hit comes about 10 s after the use. A hit that never comes stops the timeline; the hit premise then
    makes the step cannot judge."""
    return [mark(tag), lua("return trtsym()", what),
            A({"wait_for": {"log": "wire", "text": HIT, "within": 15, "after": tag, "mark": tag + "hit"}},
              "the Symbol's 10 s cast: its hit's own line"),
            w(3), mark(tag + "x")]


def zoom_shot(name, text):
    return [FACE, lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(1),
            A({"shot": name}, text), w(1)]


def wait_to(sec, mx=150):
    return until("return trtH ~= nil and GetTime() - trtH >= %d" % sec, every=1, mx=mx, c="the card's clock: %d s after the hit" % sec)


def fresh_pick():
    """ClearTarget lands a frame late: the first tick after it can still read the unit it cleared (test-cases/Tirisfal-Glades/ti_cards.py
    pick_alive, a914e3260), so the pick waits a second before its first tick."""
    return [lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"), w(1)]


def same_level(tag, near):
    """One's own place after the hop, against Henze's spawn (`cre:59`): the GM `.gps` reads the selection, so One selects himself first."""
    x, y, z = HENZE_XYZ
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place after the hop"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'el same-level noread' end local dz = math.abs(trtGZ - %.4f) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'el same-level ok ' .. t end return 'el same-level off ' .. t" % (z, x, y, near),
                "the same-level read of Henze's spot"),
            w(1), mark(tag + "e")]


def setup(near=15, why="the Symbol's use and the reads are made from his spot"):
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_EL, "the card's Lua helpers: the Symbol count and use"),
            say(".god on", "FALLBACK, setup: god mode (SHEET 4)"), w(1),
            say(".go creature %d" % HENZE_GUID, "FALLBACK, setup: the one hop to Henze Faulk's spawn %d (`cre:59`); `.go creature` follows the live spot" % HENZE_GUID),
            w(8)] + fresh_pick() + [
            pick(HENZE, every=0.5, mx=20)] + barrier("gb") + [
        w(1), mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
        wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie")] + \
        dead_read("c0", "HF1: he lies dead at the spawn; a Henze still alive from a run inside his 300 s fails this premise (`.respawn` is no "
                        "help: a no-op on a living unit and on a dead-by-default corpse)") + \
        info("i0", "FALLBACK, a GM read: HF1, his dynamic flags at spawn") + [
        lua("if trtbag() < 1 then SendChatMessage('.additem %d', 'SAY') return 'el symbol added' end return 'el symbol held'" % SYMBOL,
            "FALLBACK, setup: the Symbol of Life comes from the Paladin chain 1781 (SHEET Q2), not played; added only if the bag has none"), w(2),
        mark("b0"), lua("return 'el b0 bag=' .. trtbag()", "the Symbol is in the bag"), w(1), mark("b0e")] + same_level("sl", near) + gm_off()
    chk = [E("seen %d" % HENZE_ENTRY, "wire", after="s0", before="su", mn=1,
             quote="HF1: one Henze Faulk 6172 comes into view at the live spot of guid 81163 after the hop (`cre:59`)"),
           E(CPP_CLASS, "chat", any_=[ROWS_CLASS], after="ai", before="aie", mn=1, premise=True,
             quote="W2: Henze answers `.npc aiinfo` with %s (the C++ world, `el:90-93`) or %s (the rows world, `r150:77`); neither, and the world cannot be judged" % (CPP_CLASS, ROWS_CLASS)),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
             quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           E(dead("c0", True), "lua", after="c0", before="c0e", mn=1, premise=True,
             quote="HF1: Henze lies dead at spawn, a corpse with health 0 (`spawn_flags` 128, `cre:59`; `el:53-54` / `r150:52-53`); a Henze alive (lying or standing) "
                   "from an earlier run inside his 300 s is cannot judge: wait for his corpse and rerun (SHEET 5, run order)"),
           E("Dynamic Flags: 32.", "chat", after="i0", before="i0e", mn=1, premise=True,
             quote="HF1: `.npc info` reads Dynamic Flags 32 (UNIT_DYNFLAG_DEAD, `el:53`, `r150:53`); otherwise cannot judge"),
           E("el b0 bag=1", "lua", after="b0", before="b0e", mn=1, premise=True,
             quote="Q1: One holds the one Symbol of Life 6866 before the use (`w0505:6234`, max_count 1)"),
           E("el same-level ok", "lua", after="sl", before="sle", mn=1, premise=True,
             quote="the hop put One on Henze's level (|dz| < 3 yd) within %d yd (2D) of his spawn -9129.59 -984.313 76.1811 (`cre:59`; `.go creature` lands on the "
                   "live spot, `Commands.cpp:9286`): %s; otherwise cannot judge" % (near, why)),
           FERR("s0", "a console error while the Setup plays")]
    acts.append(mark("su"))
    return Step("Setup", "Setup: god mode, one hop to Henze Faulk, the world read (W2), his corpse, the Symbol", acts, chk, control=True)


def rescue_step():
    """The Symbol used from the bag with Henze selected: the mark h, the hit premise, the thanks; the card's clock starts at the hit."""
    acts = [pick(HENZE, every=0.5, mx=16), w(0.5), FACE] + \
        use_and_hit("h", "the Symbol is used from the bag with Henze selected, as a player (UseContainerItem over the bags for item 6866)") + \
        [lua("trtH = GetTime() - 3 return 'el clock'", "the card's clock: the hit, 3 s ago (his 120 s and the 300 s corpse delay count from it)")]
    chk = [E("el use=used", "lua", after="h", within=3, mn=1, premise=True,
             quote="HF3: the Symbol was used from the bag on the selected Henze; otherwise cannot judge"),
           E(HIT, after="h", before="hx", mn=1, premise=True,
             quote="HF3: the Symbol of Life 8593 hit Henze Faulk 6172 (`Spell.cpp:785-797`: a corpse target) after its 10 s cast (castingTimeIndex 7, `spl:7160`); "
                   "a missing hit is cannot judge (SHEET 7 point 1)"),
           E(THANKS, "chat", after="h", before="hx", mn=1,
             quote="HF5: Henze says the thanks to the caster, say, Common (C++ `el:83` + `txt:52`; rows 9026103 TALK 9026901 `r150:56`, `r150:32`); equal on both worlds (D2)")]
    return acts, chk


def rescue_premise(chk, what="the first rescue is normal"):
    """The same rescue as a premise (the card's subject is later)."""
    chk[2] = E(THANKS, "chat", after="h", before="hx", mn=1, premise=True,
               quote="HF5: %s: the thanks come (`el:83`, `txt:52` / 9026103 TALK `r150:56`); otherwise cannot judge" % what)
    return chk


# ---------------------------------------------------------------- el-henze-rescue
def card_rescue():
    acts, chk = rescue_step()
    chk.append(F("attempt to cast spell 32343", "console", after="h", before="hx",
                 quote="HF6: no error line for the self-cast 32343 at the rescue (`el:79` -> `CreatureAI.cpp:172` \"spell does not exist\"); red on a C++ world "
                       "whose module still has the cast (SHEET 7 point 2, 8.2 item 1) and whose console carries the line, until EL2 item 1 is installed; D1; green on rows"))
    s1 = Step("Rescue", "One uses the Symbol of Life on the dead Henze Faulk: he thanks One (HF3, HF5, HF6)", acts, chk)
    acts = gm_on() + sel("a") + dead_read("sd", "HF3: after the rescue he is not dead") + [lua("return 'el sd bag=' .. trtbag()", "Q1: the Symbol is used up"), w(1)] + \
        info("f1", "FALLBACK, a GM read: HF4, his dynamic flags standing") + zoom_shot("standing", "Henze Faulk standing, alive, after the rescue")
    s2 = Step("Standing", "He stands: alive, dynamic flags 0, the Symbol used up (HF3, HF4, Q1)", acts, [
        E(dead("sd", False), "lua", after="sd", before="sde", mn=1,
          quote="HF3: the Symbol brought him back to life: UnitIsDead is false on the selected Henze (`SpellEffects.cpp:724-729` -> SetDeathState JUST_ALIVED, "
                "`Creature.cpp:2202-2232`)"),
        E("el sd bag=0", "lua", after="sd", before="sde", mn=1,
          quote="Q1: the Symbol is used up after its one use (charges -1, `w0505:6234`)"),
        E("Dynamic Flags: 0.", "chat", after="f1", before="f1e", mn=1,
          quote="HF4: the dead flag is gone (the core's JUST_ALIVED `Creature.cpp:2202-2232`, which C++ `el:80-81` repeats; rows 9026103 stand 0 and field 143 = 0, "
                "`r150:54-55`); D3 equal on both"),
        EYES("standing", "HF4: Henze Faulk stands on his feet at the spawn; read by eyes")])

    acts = [wait_to(96)] + gm_on() + sel("b") + [wait_to(108)] + info("e1", "FALLBACK, a GM read: HF8, flags 108 s after the hit (he still stands)") + \
        [wait_to(123)] + info("l", "FALLBACK, a GM read: HF8, flags 123 s after the hit (he lies down)") + zoom_shot("lying", "Henze Faulk lying on the ground, alive")
    s3 = Step("Lie-down", "120 s after the rescue he lies down again, alive (HF8)", acts, [
        E("Dynamic Flags: 0.", "chat", after="e1", before="e1e", mn=1,
          quote="HF8: 108 s after the hit he still stands, dynamic flags 0 (not early: `el:60-69`, `r150:44` timer 120 s, counted in phase 1 only)"),
        E("Dynamic Flags: 32.", "chat", after="l", before="le", mn=1,
          quote="HF8: 123 s after the hit he lies down: dynamic flags 32 (C++ `el:60-69` EnterEvadeMode -> Reset `el:53-54`; rows 9026105 `r150:58-60`); D3 equal "
                "on both (the reads are 12 s before and 3 s after the 120 s)"),
        EYES("lying", "HF8: Henze Faulk lies on the ground, alive; read by eyes")])
    acts = [say(".additem %d" % SYMBOL, "FALLBACK, the second Symbol (the first was used up)"), w(1.5)] + gm_off() + [pick(HENZE, every=0.5, mx=16), w(0.5), FACE, mark("h2"),
            lua("return trtsym()", "the second Symbol is used on the living Henze, as a player"),
            w(13, "past the 10 s cast: a use the server wrongly took would hit and spend the item inside the window"),
            lua("return 'el r bag=' .. trtbag()", "HF2: the refused use did not use the item up"), w(1),
            mark("g2"), say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"),
            wait_for("chat", "X: ", 20, after="g2"), w(0.5), mark("h2x")]
    s4 = Step("Refused", "A second Symbol on the living Henze is refused: no hit, no thanks, the item stays (HF2)", acts, [
        E("el use=used", "lua", after="h2", within=3, mn=1, premise=True, quote="HF2: the second Symbol was used from the bag on the selected Henze; otherwise cannot judge"),
        F(HIT, after="h2", before="h2x",
          quote="HF2: the Symbol takes only a corpse (`spell_script_target` type 2, `sst:42`; `Spell.cpp:691-735`: IsCorpse): no hit on the living Henze, over its 10 s cast and 3 s more"),
        F("%s says" % HENZE, "chat", after="h2", before="h2x",
          quote="HF2: no thanks to the refused use (C++ `el:77` needs a spell hit; rows 9026104 needs one)"),
        E("el r bag=1", "lua", after="h2", before="h2x", mn=1,
          quote="HF2: the refusal does not use the item up: the Symbol is still in the bag 13 s after the use (SHEET 7 point 3)")])
    g0 = until("return trtH ~= nil and GetTime() - trtH >= 270", every=1, mx=200, c="the card's clock: 270 s after the hit (Corpse.Decay.NORMAL is 300 s on every world)")
    g1 = until("return trtH ~= nil and GetTime() - trtH >= 335", every=1, mx=80, c="the card's clock: 335 s after the hit, the removal and the respawn behind")
    acts = [g0, mark("g0"), g1, mark("c")] + \
        gm_on() + fresh_pick() + sel("c") + dead_read("cd", "HF9: the new Henze is a corpse") + \
        info("fc", "FALLBACK, a GM read: HF9, his dynamic flags as a corpse") + [say(".additem %d -1" % SYMBOL, "FALLBACK, clean up: the unused second Symbol goes"), w(1.5)]
    s5 = Step("Corpse", "About 300 s after the rescue he is removed and comes back as a corpse (HF9)", acts, [
        E("hp- %d 0/" % HENZE_ENTRY, "wire", any_=["seen %d hp 0/" % HENZE_ENTRY], after="g0", before="c", mn=1,
          quote="HF9: the alive dead-by-default Henze is removed 300 s after the hit and is back at once as a corpse, health 0 (`Creature.cpp:2144-2162` sets the 300 s decay "
                "at the rescue, `:998-1015` removes him, the respawn is due already, `:881-945`); the client sees the new corpse inside the old "
                "one's 2 s fade as `hp- 6172 0/205`, or after a `gone` as `seen 6172 hp 0/205`; window 270..335 s after the hit"),
        E(dead("cd", True), "lua", after="cd", before="cde", mn=1,
          quote="HF9: the new Henze is a corpse, health 0 (UnitIsDead), the spawn's dead-by-default state"),
        E("Dynamic Flags: 32.", "chat", after="fc", before="fce", mn=1,
          quote="HF9: his dynamic flags read 32 again (`el:53`, `r150:53`)")])
    add("el-henze-rescue", "Elwynn Forest: Henze Faulk is brought back to life with the Symbol of Life -- thanks, stands, lies down after 120 s, is refused a second Symbol, returns as a corpse (W2, HF1-HF6, HF8, HF9, Q1)",
        finish(setup(), [s1, s2, s3, s4, s5]), 385,
        ["Measures W2, HF1-HF6, HF8, HF9, Q1 (SHEET 5; the Standing and Lie-down steps read his state, not the Symbol's start). The Symbol has a 10 s cast: every window "
         "of a use runs to its hit's own line and 3 s more. The card's clock (a Lua timestamp taken at the hit, where the server's timers start) places the lie-down "
         "reads at 108 s and 123 s and the corpse window at 270..335 s, so the waits are not stacked up from the steps. HF6 is read on the console (the error line of "
         "the self-cast, D1): the clause is the same on both worlds; a C++ world whose module still has `el:79` is red on it until EL2 item 1 is installed (no allow-line), "
         "a rows world and a fixed C++ world are green. Run it first on a world; the next card on that world needs Henze a corpse again, which this card's last step waits for."])


# ---------------------------------------------------------------- el-henze-hostile
# One's swing as a player: AttackTarget() once, guarded by the client's own combat state (PLAYER_ENTER_COMBAT), so a second call
# never toggles the swing off. The same guard and settle as test-cases/Dun-Morogh/do_cards.py (trtswing, SWING_SETTLE).
LUA_SWING = (
    "function trtswatch() if not trtSW then trtSW = CreateFrame('Frame') trtSW:RegisterEvent('PLAYER_ENTER_COMBAT') "
    "trtSW:RegisterEvent('PLAYER_LEAVE_COMBAT') trtSW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "else trtSwing = false end end) end return 'el swatch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end "
    "return 'el swing=' .. tostring(trtSwing) end "
    "return trtswatch()")
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")
FIGHT_HP = 100000
# The live unit flags are the template's plus UNIT_FLAG_USE_SWIM_ANIMATION 0x8000, which the core adds to every creature with
# inhabit_type & INHABIT_WATER (`Creature.cpp:719-720` on fork/1181dev 71173b2be; Henze's inhabit_type is 3, `w0510:6877`): 4864 | 32768 = 37632. Narm's template
# 4096 read "Unit Flags: 36864." (4096 | 32768) in do-narm-hostile w2-20261109-222910. Both values carry IMMUNE_TO_PLAYER and IMMUNE_TO_NPC.
LIVE_FLAGS = HENZE_FLAGS | 0x8000
SWINGS = ["%s misses you" % HENZE, "%s crits you" % HENZE, "%s attacks." % HENZE]


def card_hostile():
    acts, chk = rescue_step()
    s1 = Step("Rescue", "One uses the Symbol of Life on the dead Henze Faulk: the first rescue is normal (HF3, HF5)", acts, rescue_premise(chk))
    acts = gm_on() + sel("x") + info("fa", "FALLBACK, a GM read: HF14, his flags before the faction change") + [
        mark("x"), say(".modify faction 14", "FALLBACK: a Horde passer-by's case: Henze becomes hostile to everyone (only the faction argument: his flags are kept, SHEET 5.1)"), w(1)] + \
        info("fx", "FALLBACK, a GM read: his faction and flags after the change") + gm_off() + [
        w(10), mark("g3"), say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"),
        wait_for("chat", "X: ", 20, after="g3"), w(0.5), mark("x10")]
    s2 = Step("Hostile", "Henze Faulk is made hostile and One stands 10 s in his sight, not attacking: he must not attack One (HF10, sight; HF14)", acts, [
        E("Unit Flags: %d." % LIVE_FLAGS, "chat", any_=["Unit Flags: %d." % HENZE_FLAGS], after="fa", before="fae", mn=1,
          quote="HF14: the immunity (IMMUNE_TO_PLAYER | IMMUNE_TO_NPC | PVP, 4864, `w0510:6877`) survived the rescue (`Creature.cpp:2202-2232` leaves unit_flags alone): "
                "%d, the template's flags plus the swim-animation bit 0x8000 the core adds to a creature that can swim (`Creature.cpp:719-720`), or %d without it" % (LIVE_FLAGS, HENZE_FLAGS)),
        E("Faction Template: 14.", "chat", after="fx", before="fxe", mn=1, premise=True,
          quote="HF10: Henze's faction is 14 after `.modify faction 14` (the hostile case); otherwise cannot judge"),
        E("Unit Flags: %d." % LIVE_FLAGS, "chat", any_=["Unit Flags: %d." % HENZE_FLAGS], after="fx", before="fxe", mn=1,
          quote="HF14: the immunity survived the faction change too (`Commands.cpp:7263-7320`: with one argument the flags stay, %d or %d as before), so he starts no "
                "fight; D4" % (LIVE_FLAGS, HENZE_FLAGS)),
        F("attack start by %d on " % HENZE_ENTRY, "wire", after="x", before="x10",
          quote="HF10: he never aggroes by sight: C++ empty `MoveInLineOfSight` `el:58`; rows: r220 SET_DETECTION (sight aggro off) in 9026101 / 9026103 and, on both "
                "worlds, `CanInitiateAttack` false for IMMUNE_TO_NPC (`Creature.cpp:2541`, `CreatureEventAI.cpp:1427`); One is visible, not a GM and inside his 5 yd "
                "floor for 10 s, so a sight pull would start here; D4")])
    acts = gm_on() + sel("f") + [
        say(".modify hp %d" % FIGHT_HP, "FALLBACK, setup of the fight: his %d hp would fall to One's first swings; %d keeps him alive through 10 s of them "
                                        "(sets health and max)" % (HENZE_HP, FIGHT_HP)), w(1)] + \
        info("fh", "FALLBACK, a GM read: his health before the fight") + gm_off() + [
        lua(LUA_SWING, "the card's Lua helpers: One's swing as a player, guarded by the client's combat state"),
        pick(HENZE, every=0.5, mx=16), w(0.5), FACE,
        A({"melee": True}, "the player holds melee on him"),
        lua("return trtswing()", "the swing: AttackTarget() (the melee hold alone starts none)"),
        mark("a"), w(10), FACE,
        mark("g4"), say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"),
        wait_for("chat", "X: ", 20, after="g4"), w(0.5), mark("a10")] + \
        dead_read("ad", "his fight was a fight with a living Henze to its end") + [
        SWING_SETTLE, A({"melee": False}, "the hold ends: One's swing stops")]
    s3 = Step("Attacked", "One attacks the hostile Henze Faulk for 10 s as a Horde passer-by would: his immunity to players holds, his health does not "
                          "move, One's swing never lands and he never swings at One (HF14, a player's attack; HF10, melee)", acts, [
        E("(max): %d." % FIGHT_HP, "chat", after="fh", before="fhe", mn=1, premise=True,
          quote="HF14: `.npc info` reads his raised health (`.modify hp`), the value the window's health clause reads against: a landed swing would move "
                "it and none could end the fight early; otherwise cannot judge"),
        E("el swing=nil", "lua", any_=["el swing=false"], after="fhe", before="a10", mn=1, premise=True,
          quote="HF14: One really tried: the card's `trtswing()` answered with One not yet in combat (nil or false), so its guard let `AttackTarget()` "
                "run on the selected Henze, with the melee hold on him (One within melee reach: the hop put him on Henze's spot, the hold keeps him "
                "beside it); `el swing=true` would mean One was already fighting and no new swing was asked; otherwise cannot judge"),
        E(dead("ad", False), "lua", after="ad", before="ade", mn=1, premise=True,
          quote="HF14: Henze is alive at the window's end (the 10 s were an attack on him, not on a corpse); otherwise cannot judge"),
        F("hp- %d " % HENZE_ENTRY, "wire", any_=["hp+ %d " % HENZE_ENTRY], after="a", before="a10",
          quote="HF14: his health does not move under One's attack: no health change of his on the wire in the 10 s (the setup's `hp+ %d %d/%d` "
                "lies before a, the restore's `hp- %d %d/%d` after a10); his IMMUNE_TO_PLAYER (unit_flags %d, read at fx) keeps a player's "
                "melee off him" % (HENZE_ENTRY, FIGHT_HP, FIGHT_HP, HENZE_ENTRY, HENZE_HP, HENZE_HP, LIVE_FLAGS)),
        F("melee by player on %d " % HENZE_ENTRY, "wire", any_=["attack start by player on %d " % HENZE_ENTRY], after="a", before="a10",
          quote="HF14: One's swing never lands and never starts: no melee packet of One's on him (the server's form of \"You hit / crit / miss Henze "
                "Faulk\", which the client writes only into the combat log, and a combat log with no line in the window judges nothing) and "
                "no attack start of One's on him"),
        F("You hit %s" % HENZE, "chat", any_=["You crit %s" % HENZE], after="a", before="a10",
          quote="HF14: no hit or crit of One's on him as a chat line in the 10 s"),
        F("attack start by %d on " % HENZE_ENTRY, "wire", any_=["melee by %d on " % HENZE_ENTRY], after="a", before="a10",
          quote="HF10: he never swings, also when attacked: C++ `el:60-69` has no `DoMeleeAttackIfReady`; rows: r220 SET_MELEE_ATTACK off (9026101 / "
                "9026103; 9026107 at every combat stop) against `CreatureEventAI.cpp:1735-1812`: no attack start and no melee packet of his in 10 s "
                "of One's attack; D4"),
        F("%s hits you" % HENZE, "chat", any_=SWINGS, after="a", before="a10",
          quote="HF10: his swing as a chat line (hits, misses, crits you, or attacks), none in the 10 s; D4")])
    acts = gm_on() + sel("r") + [say(".modify faction %d" % HENZE_FACTION, "FALLBACK, restore: Henze's own faction %d (SHEET 5.1)" % HENZE_FACTION), w(1),
                                 say(".modify hp %d" % HENZE_HP, "FALLBACK, restore: his template's %d hp (`w0510:6877`)" % HENZE_HP), w(1)] + \
        info("fr", "FALLBACK, a GM read: his faction and health after the restore") + [
        say(".combatstop One", "FALLBACK, restore: One out of any fight with him, his threat on One dropped so he evades; the command takes a player, so it "
                               "names One (with Henze selected it would find no player)"), w(1.5)]
    s4 = Step("Restore", "His faction is put back to %d and his health to %d" % (HENZE_FACTION, HENZE_HP), acts, [
        E("Faction Template: %d." % HENZE_FACTION, "chat", after="fr", before="fre", mn=1,
          quote="HF10: the restore took: Henze's faction %d (`w0510:6877`, `fac:51`) is back for the next card" % HENZE_FACTION),
        E("(max): %d." % HENZE_HP, "chat", after="fr", before="fre", mn=1,
          quote="HF10: the restore took: his template's %d hp (`w0510:6877`) is back" % HENZE_HP)])
    add("el-henze-hostile", "Elwynn Forest: a hostile Henze Faulk never aggroes by sight and never swings, also when attacked; a player's attack does not land on him (W2, HF1, HF3, HF5, HF10, HF14)",
        finish(setup(4, "the Hostile step's sight read needs One inside his 5 yd floor (SHEET 7 point 7), and One does not move before it"),
               [s1, s2, s3, s4]), 110,
        ["Measures W2, HF1, HF3, HF5 (premise), HF10, HF14 (the SHEET's Setup, Rescue, Hostile, Attacked, Restore). Both worlds are expected green: the C++ never aggroes and "
         "never swings, the rows do the same with r220 applied, and on both his IMMUNE_TO_NPC alone keeps him from starting a fight. HF10 has two halves: Hostile reads "
         "the sight aggro (One stands, does not attack), Attacked reads the swing (One attacks him as a Horde passer-by would, for 10 s, on a Henze whose health "
         "is raised). Attacked is also HF14's player-visible check: One's attack does not land on him (his IMMUNE_TO_PLAYER), so the step reads his health "
         "unmoved, no swing of One's on the wire or in chat, and no swing of his; its premise is One's attempt (the card's `el swing=` reply). The combat "
         "log stays silent in that window, so no clause reads it (a silent combat log judges nothing). On a C++ world whose module still casts 32343 at the rescue (`el:79`, SHEET 8.2 item 1), the Rescue step's console "
         "clause reads its error line and is red there until EL2 item 1 is installed (SHEET 7 point 2; no allow-line). One is under god mode. One stands where the hop put him, on Henze's own spot: his sight radius against a level 60 is the 5 yd floor (SHEET 7 "
         "point 7). The Symbol has a 10 s cast: the rescue's window runs to its hit's own line and 3 s more. He is left alive and friendly again, with his own health. "
         "RUN ORDER: wait 300 s after the last hit of the world's previous el- card, so he is a corpse again (his corpse delay, HF9)."])


# ---------------------------------------------------------------- el-henze-return
def card_return():
    acts, chk = rescue_step()
    s1 = Step("Rescue", "One uses the Symbol of Life on the dead Henze Faulk: the first rescue is normal (HF3, HF5)", acts, rescue_premise(chk))
    acts = dead_read("ld", "HF3: the first rescue brought him back: he is alive when One leaves") + gm_on() + [
        mark("w"), say(AWAY_XYZ, "FALLBACK, a player who walks off: Stormwind's Trade District on map 0 (game_tele 246), about 1640 yd away; at once, far below "
                                 "his 120 s of AI time"), w(3),
        wait_to(320, mx=330)]
    s2 = Step("Away", "One leaves at once and stays away past his 300 s corpse delay (HF15)", acts, [
        E(dead("ld", False), "lua", after="ld", before="lde", mn=1, premise=True,
          quote="HF15: the first rescue brought him back to life (UnitIsDead false on the selected Henze, `SpellEffects.cpp:724-729`); otherwise cannot judge"),
        E("gone %d " % HENZE_ENTRY, "wire", after="w", within=12, mn=1, premise=True,
          quote="HF15: One left him: the client drops Henze after the hop (wire `gone`; a same-map hop writes it about 2 s later: ti-door w1-20261109-222840, `.go object` at 22:30:52.7, `gone 8524` at 22:30:54.9). The map updates only the "
                "cells within its grid activation distance of a player (`Map.cpp:914-940`; at most the continents' visibility distance, below one grid of 533 yd, "
                "`World.cpp:700-709`, `Object.h:55`), so at 1640 yd his cell is not updated and his AI clock stops (`Creature.cpp:1105`); his grid needs no unload "
                "(`GridUnload` 0, SHEET 6 point 8: an unloaded grid would bring him back as a fresh corpse and fail Back's premise); otherwise cannot judge")])
    acts = [mark("r"), say(".go creature %d" % HENZE_GUID, "FALLBACK, a player who walks back: the hop to Henze's live spot"),
            A({"wait_for": {"log": "wire", "text": "seen %d " % HENZE_ENTRY, "within": 15, "after": "r", "mark": "rs"}},
              "his first sighting on One's return: the mark takes that line's own stamp"),
            w(5)] + fresh_pick() + sel("r") + dead_read("rd", "HF15: the Henze One finds is a corpse") +         info("fr", "FALLBACK, a GM read: HF15, his dynamic flags as a corpse")
    s3 = Step("Back", "One is back: the Henze of the first life is first seen alive, then removed on One's return, a corpse in his place (HF15, D8)", acts, [
        E("seen %d hp %d/" % (HENZE_ENTRY, HENZE_HP), "wire", after="rs", within=1, mn=1, premise=True,
          quote="HF15: his first sighting on One's return (the mark rs is that line) is the living, standing Henze of the first rescue (health %d: his AI clock did "
                "not run while One was away); a first sighting at `hp 0/` means that clock ran, and the card cannot judge (SHEET 7 point 8)" % HENZE_HP),
        E("hp- %d 0/" % HENZE_ENTRY, "wire", any_=["seen %d hp 0/" % HENZE_ENTRY], after="rs", within=6, mn=1, premise=True,
          quote="HF15: after that sighting, the first update of his cell removes him by his 300 s corpse delay (real time, `Creature.cpp:998-1015`) and he is a "
                "corpse at once: the D8 path (the first life's phase 1 is still set on rows, the respawn must clear it); the client sees `hp- 6172 0/205` (Narm in "
                "r357: 0.1 s after the sighting, SHEET 7 point 9) or, after a `gone`, `seen 6172 hp 0/205`; the window opens on the sighting, so the order is read; "
                "otherwise cannot judge"),
        E(dead("rd", True), "lua", after="rd", before="rde", mn=1, premise=True,
          quote="HF15: the new Henze is a corpse, health 0 (UnitIsDead); otherwise cannot judge"),
        E("Dynamic Flags: 32.", "chat", after="fr", before="fre", mn=1, premise=True,
          quote="HF15: `.npc info` reads Dynamic Flags 32 on the new Henze (`el:53`, `r150:53`); otherwise cannot judge")])
    acts = [say(".additem %d" % SYMBOL, "FALLBACK, the second Symbol: the first was used up"), w(1.5)] + gm_off() + [pick(HENZE, every=0.5, mx=16), w(0.5), FACE] + \
        use_and_hit("h3", "the second Symbol is used on the corpse, as a player") + gm_on() + sel("d") + info("f3", "FALLBACK, a GM read: HF4, his flags after the second rescue")
    s4 = Step("Again", "The Henze removed on One's return is rescued again: he thanks One again (HF15)", acts, [
        E("el use=used", "lua", after="h3", within=3, mn=1, premise=True, quote="HF15: the second Symbol was used from the bag on the selected corpse; otherwise cannot judge"),
        E(HIT, after="h3", before="h3x", mn=1, premise=True,
          quote="HF15: the Symbol hit the new Henze (`Spell.cpp:691-735`: a corpse) after its 10 s cast; a missing hit is cannot judge"),
        E(THANKS_SHORT, "chat", after="h3", before="h3x", mn=1,
          quote="HF15: the thanks come again after a removal and respawn: C++ `ScriptedAI::JustRespawned` -> `Reset` clears `spellHit` (`ScriptedAI.cpp:108-110`, `el:55`); "
                "rows r100 step 9026101 p4 SET_PHASE 0 at every respawn (`r100:12-14`; without it phase 1 survives and the rescue is silent: a rows world without r100 "
                "is red here); D8"),
        E("Dynamic Flags: 0.", "chat", after="f3", before="f3e", mn=1,
          quote="HF4: he stands up again (`Creature.cpp:2202-2232`; rows `r150:54-55`)")])
    add("el-henze-return", "Elwynn Forest: Henze Faulk rescued, left alone, removed by his corpse delay at One's return, rescued again -- the thanks come again (W2, HF1, HF3, HF5, HF15)",
        finish(setup(), [s1, s2, s3, s4]), 400,
        ["Measures W2, HF1, HF3, HF5, HF15 (the SHEET's Setup, Rescue, Away, Back, Again; the D8 path). Both worlds are expected green: C++ by `ScriptedAI.cpp:108-110`, rows "
         "by r100; a rows world without r100 is red at Again. On a C++ world whose module still casts 32343 at the rescue (`el:79`, SHEET 8.2 item 1), the console "
         "clause of Rescue and Again reads its error line and is red there until EL2 item 1 is installed (SHEET 7 point 2; no allow-line). One walks off (a GM hop "
         "to Stormwind's Trade District, about 1640 yd away, far past any cell the map updates around a player) before the first 120 s of his AI time and "
         "stays until 320 s after the hit, so his 300 s corpse delay (real time) runs while his grid does not update; on One's return the first update removes him and "
         "he is a corpse (Back's premises: first seen living, then `hp- 6172 0/`; a first sighting dead means his clock ran and the card cannot judge). No other player or bot may stand "
         "within about 200 yd of Heroes' Vigil meanwhile, and the Turtle recording card y6-ralthas (114 yd south) must not run beside it (SHEET 7 point 8). He is left alive: "
         "the world's next el- card waits 300 s after the last hit."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Elwynn-Forest/el_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Elwynn-Forest/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the rows applied and the module not loaded.")
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "keep"')
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(SETUP_WHY))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "el"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Elwynn-Forest"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-elwynn-forest/",')
    L.append("]")
    L.append('dungeon = "Elwynn Forest"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-elwynn-forest/", "rows:20261020150500", "rows:20261109220000", "rows:20261110000000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-elwynn-forest"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["One"]')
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
    def __init__(self, cid, group, title, steps, est, header, trash_why):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.header, self.trash_why = header, trash_why
        self.timeout = timeout_of(est)


def add(cid, title, steps, est, header):
    CARDS.append(Card(cid, "Henze-Faulk", title, steps, est, header, TRASH))


def main():
    card_rescue()
    card_hostile()
    card_return()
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
