#!/usr/bin/env python
"""The Dun Morogh test cards: the generator of test-cases/Dun-Morogh/Narm-Faulk/<card>/card.toml (3 cards, ids `do-*`).

Spec: test-cases/Dun-Morogh/SHEET.md (the row ids of section 1 are cited in the quotes, with the module / rows lines; section 5 is the card
plan). One file per planned unit, played on a C++ world (mod-zone-dun-morogh loaded) and on a rows world (the module not loaded,
`sql/database_updates/world/20261020150500_world.sql` applied). `python do_cards.py` writes the cards; `--check` writes nothing and exits 1
when a file differs. The helpers up to the line `# ==== Dun Morogh pieces` are copied from test-cases/Grim-Reaches/gr_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATED_BY = "core:test-cases/Dun-Morogh/do_cards.py"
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


# ==== Dun Morogh pieces
NARM = "Narm Faulk"
NARM_ENTRY = 6177
NARM_GUID = 6129
SYMBOL = 6866
SPELL = 8593
CPP_CLASS = "npc_narm_faulkAI"
ROWS_CLASS = "CreatureEventAI"
THANKS = "%s says: Thank you, dear Warrior, you just saved my life." % NARM
HIT = "spell %d by player hit on %d " % (SPELL, NARM_ENTRY)

LUA_DM = (
    "function trtbag() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:" + str(SYMBOL) + ":') then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtsym() for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:" + str(SYMBOL) + ":') then UseContainerItem(b, s) return 'dm use=used' end end end "
    "return 'dm use=none' end "
    "return 'dm helpers'")

WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-zone-dun-morogh loaded: npc_narm_faulkAI) and on a rows world (the module not loaded, "
             "`sql/database_updates/world/20261020150500_world.sql` applied, the world restarted after it: CreatureEventAI). The world picks the mode; the "
             "card neither cleans nor switches it. WORLD PROOF (W2): `.npc aiinfo` on Narm Faulk in the Setup; the AI class is the mode read "
             "(npc_narm_faulkAI on C++, CreatureEventAI on rows), the presence of the rows is not (they are in the database of both). Quote keys: "
             "dm = modules/mod-zone-dun-morogh/src/dun_morogh.cpp, r150 = sql/database_updates/world/20261020150500_world.sql, cre = sql/base/tw_world_creature.sql, "
             "w0505 = the world update of the Symbol item; the lines are those of the SHEET. Henze Faulk 6172 (Elwynn Forest) runs the same row scripts "
             "9026101 / 9026103; no step of this card reaches him, so a rows fix on those scripts is checked for him on the Elwynn sheet.")
SETUP_WHY = ("the fixed cost of a Narm Faulk run: one hop to his spawn, the Symbol, god mode, the world read (W2) and his corpse premise; "
             "a one-unit subject cannot make it smaller")
TRASH = ("the card plays at one spot (Narm Faulk's spawn, reached by one hop) and keeps the trash: nothing but Narm is read, and no unit near "
         "the spawn is selected or attacked")


def sel(tag):
    """A player's pick of Narm, then the `.gps` barrier so the server's selection is his before a GM command."""
    return [pick(NARM, every=0.5, mx=16), w(0.5)] + barrier("gb" + tag)


def gm_on():
    return [say(".gm on"), w(1)]


def gm_off():
    return [say(".gm visible on", "One is visible first: a GM is not attacked, so no pull can come at `.gm off`"), w(1), say(".gm off"), w(1)]


def info(tag, c="FALLBACK, a GM read: his flags / faction"):
    return [mark(tag), say(".npc info", c), w(2.5), mark(tag + "e")]


def dead_read(tag, what):
    """UnitIsDead answers 1 or nil (health 0 with a max; the dead flag is not read), so it is folded to true / false here; the
    target's name is printed beside it, so a read with no target or the wrong one cannot pass as Narm's."""
    return [mark(tag), lua("return 'dm %s dead=' .. tostring(UnitIsDead('target') and true or false) .. ' name=' .. tostring(UnitName('target'))" % tag,
                           what), w(1), mark(tag + "e")]


def dead(tag, yes):
    return "dm %s dead=%s name=%s" % (tag, "true" if yes else "false", NARM)


def use_and_hit(tag, what):
    """A Symbol used from the bag at the mark `tag`, the wait for its hit, 3 s more, the mark `tag`x. Spell 8593 has castingTimeIndex 7
    (`spl:7160`), the Hearthstone's (8690): a 10 s cast, so the hit comes about 10 s after the use. A hit that never comes stops the
    timeline; the hit premise then makes the step cannot judge."""
    return [mark(tag), lua("return trtsym()", what),
            A({"wait_for": {"log": "wire", "text": HIT, "within": 15, "after": tag, "mark": tag + "hit"}},
              "the Symbol's 10 s cast: its hit's own line"),
            w(3), mark(tag + "x")]


def zoom_shot(name, text):
    return [FACE, lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(1),
            A({"shot": name}, text), w(1)]


def setup():
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_DM, "the card's Lua helpers: the Symbol count and use"),
            say(".god on", "FALLBACK, setup: god mode (SHEET 4)"), w(1),
            say(".go creature %d" % NARM_GUID, "FALLBACK, setup: the one hop to Narm Faulk's spawn %d (`cre:57`); `.go creature` follows the live spot" % NARM_GUID),
            w(8),
            lua("ClearTarget() return 'clear'", "a fresh pick: the loop below waits for the unit itself"),
            pick(NARM, every=0.5, mx=20)] + barrier("gb") + [
        w(1), mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the unit"),
        wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie")] + \
        dead_read("c0", "NF1: he lies dead at the spawn; a Narm still alive from a run inside his 300 s fails this premise (`.respawn` is no "
                        "help: a no-op on a living unit and on a dead-by-default corpse)") + \
        info("i0", "FALLBACK, a GM read: NF1, his dynamic flags at spawn") + [
        lua("if trtbag() < 1 then SendChatMessage('.additem %d', 'SAY') return 'dm symbol added' end return 'dm symbol held'" % SYMBOL,
            "FALLBACK, setup: the Symbol of Life comes from the Paladin chain 1779 (SHEET Q2), not played; added only if the bag has none"), w(2),
        mark("b0"), lua("return 'dm b0 bag=' .. trtbag()", "the Symbol is in the bag"), w(1), mark("b0e")] + gm_off()
    chk = [E("seen %d" % NARM_ENTRY, "wire", after="s0", before="su", mn=1,
             quote="NF1: one Narm Faulk 6177 comes into view at the live spot of guid 6129 after the hop (`cre:57`)"),
           E(CPP_CLASS, "chat", any_=[ROWS_CLASS], after="ai", before="aie", mn=1, premise=True,
             quote="W2: Narm answers `.npc aiinfo` with %s (the C++ world, `dm:66-69`) or %s (the rows world, `r150:77`); neither, and the world cannot be judged" % (CPP_CLASS, ROWS_CLASS)),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True,
             quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           E(dead("c0", True), "lua", after="c0", before="c0e", mn=1, premise=True,
             quote="NF1: Narm lies dead at spawn, a corpse with health 0 (`spawn_flags` 128, `cre:57`; `dm:30-31` / `r150:52-53`); a Narm alive (lying or standing) "
                   "from an earlier run inside his 300 s is cannot judge: wait for his corpse and rerun (SHEET 7 point 5)"),
           E("Dynamic Flags: 32.", "chat", after="i0", before="i0e", mn=1, premise=True,
             quote="NF1: `.npc info` reads Dynamic Flags 32 (UNIT_DYNFLAG_DEAD, `dm:30`, `r150:53`); otherwise cannot judge"),
           E("dm b0 bag=1", "lua", after="b0", before="b0e", mn=1, premise=True,
             quote="Q1: One holds the one Symbol of Life 6866 before the use (`w0505`, max_count 1)"),
           FERR("s0", "a console error while the Setup plays")]
    acts.append(mark("su"))
    return Step("Setup", "Setup: god mode, one hop to Narm Faulk, the world read (W2), his corpse, the Symbol", acts, chk, control=True)


def rescue_step():
    """The Symbol used from the bag with Narm selected: the mark h, the hit premise, the thanks; the card's clock starts at the hit."""
    acts = [pick(NARM, every=0.5, mx=16), w(0.5), FACE] + \
        use_and_hit("h", "the Symbol is used from the bag with Narm selected, as a player (UseContainerItem over the bags for item 6866)") + \
        [lua("trtH = GetTime() - 3 return 'dm clock'", "the card's clock: the hit, 3 s ago (his 120 s and the 300 s corpse delay count from it)")]
    chk = [E("dm use=used", "lua", after="h", within=3, mn=1, premise=True,
             quote="NF3: the Symbol was used from the bag on the selected Narm; otherwise cannot judge"),
           E(HIT, after="h", before="hx", mn=1, premise=True,
             quote="NF3: the Symbol of Life 8593 hit Narm Faulk 6177 (`Spell.cpp:785-797`: a corpse target) after its 10 s cast (castingTimeIndex 7, `spl:7160`); "
                   "a missing hit is cannot judge (SHEET 7 point 1)"),
           E(THANKS, "chat", after="h", before="hx", mn=1,
             quote="NF5: Narm says the thanks to the caster, say, Common (C++ `dm:60` + `txt:52`; rows 9026103 TALK 9026901 `r150:56`, `r150:32`); equal on both worlds (D2)")]
    return acts, chk


def rescue_premise(chk):
    """The same rescue as a premise (the card's subject is later)."""
    chk[2] = E(THANKS, "chat", after="h", before="hx", mn=1, premise=True,
               quote="NF5: the first rescue is normal: the thanks come (`dm:60`, `txt:52` / 9026103 TALK `r150:56`); otherwise cannot judge")
    return chk


# ---------------------------------------------------------------- do-narm-rescue
def card_rescue():
    acts, chk = rescue_step()
    chk.append(F("attempt to cast spell 32343", "console", after="h", before="hx",
                 quote="NF6: no error line for the self-cast 32343 at the rescue (`dm:56` -> `CreatureAI.cpp:172` \"spell does not exist\"); red on a C++ world "
                       "whose module still has the cast and whose console carries the line (SHEET 7 point 2, 8.2 item 1); D1"))
    s1 = Step("Rescue", "One uses the Symbol of Life on the dead Narm Faulk: he thanks One (NF3, NF5, NF6)", acts, chk)
    acts = gm_on() + sel("a") + dead_read("sd", "NF3: after the rescue he is not dead") + [lua("return 'dm sd bag=' .. trtbag()", "Q1: the Symbol is used up"), w(1)] + \
        info("f1", "FALLBACK, a GM read: NF4, his dynamic flags standing") + zoom_shot("standing", "Narm Faulk standing, alive, after the rescue")
    s2 = Step("Standing", "He stands: alive, dynamic flags 0, the Symbol used up (NF3, NF4, Q1)", acts, [
        E(dead("sd", False), "lua", after="sd", before="sde", mn=1,
          quote="NF3: the Symbol brought him back to life: UnitIsDead is false on the selected Narm (`SpellEffects.cpp:724-731` -> SetDeathState JUST_ALIVED, "
                "`Creature.cpp:2202-2232`)"),
        E("dm sd bag=0", "lua", after="sd", before="sde", mn=1,
          quote="Q1: the Symbol is used up after its one use (charges -1, `w0505`)"),
        E("Dynamic Flags: 0.", "chat", after="f1", before="f1e", mn=1,
          quote="NF4: the dead flag is gone (the core's JUST_ALIVED `Creature.cpp:2202-2232`, which C++ `dm:57-58` repeats; rows 9026103 stand 0 and field 143 = 0, "
                "`r150:54-55`); D3 equal on both"),
        EYES("standing", "NF4: Narm Faulk stands on his feet at the spawn; read by eyes")])

    def wait_to(sec):
        return until("return trtH ~= nil and GetTime() - trtH >= %d" % sec, every=1, mx=150, c="the card's clock: %d s after the hit" % sec)
    acts = [wait_to(96)] + gm_on() + sel("b") + [wait_to(108)] + info("e1", "FALLBACK, a GM read: NF8, flags 108 s after the hit (he still stands)") + \
        [wait_to(123)] + info("l", "FALLBACK, a GM read: NF8, flags 123 s after the hit (he lies down)") + zoom_shot("lying", "Narm Faulk lying on the ground, alive")
    s3 = Step("Lie-down", "120 s after the rescue he lies down again, alive (NF8)", acts, [
        E("Dynamic Flags: 0.", "chat", after="e1", before="e1e", mn=1,
          quote="NF8: 108 s after the hit he still stands, dynamic flags 0 (not early: `dm:39-45`, `r150:43` timer 120 s, counted in phase 1 only)"),
        E("Dynamic Flags: 32.", "chat", after="l", before="le", mn=1,
          quote="NF8: 123 s after the hit he lies down: dynamic flags 32 (C++ `dm:39-45` EnterEvadeMode -> Reset `dm:30-31`; rows 9026105 `r150:58-60`); D3 equal "
                "on both (the reads are 12 s before and 3 s after the 120 s)"),
        EYES("lying", "NF8: Narm Faulk lies on the ground, alive; read by eyes")])
    acts = [say(".additem %d" % SYMBOL, "FALLBACK, the second Symbol (the first was used up)"), w(1.5)] + gm_off() + [pick(NARM, every=0.5, mx=16), w(0.5), FACE, mark("h2"),
            lua("return trtsym()", "the second Symbol is used on the living Narm, as a player"),
            w(13, "past the 10 s cast: a use the server wrongly took would hit and spend the item inside the window"),
            lua("return 'dm r bag=' .. trtbag()", "NF2: the refused use did not use the item up"), w(1),
            mark("g2"), say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"),
            wait_for("chat", "X: ", 20, after="g2"), w(0.5), mark("h2x")]
    s4 = Step("Refused", "A second Symbol on the living Narm is refused: no hit, no thanks, the item stays (NF2)", acts, [
        E("dm use=used", "lua", after="h2", within=3, mn=1, premise=True, quote="NF2: the second Symbol was used from the bag on the selected Narm; otherwise cannot judge"),
        F(HIT, after="h2", before="h2x",
          quote="NF2: the Symbol takes only a corpse (`spell_script_target` type 2, `sst:42`; `Spell.cpp:691-735`: IsCorpse): no hit on the living Narm, over its 10 s cast and 3 s more"),
        F("%s says" % NARM, "chat", after="h2", before="h2x",
          quote="NF2: no thanks to the refused use (C++ `dm:54` needs a spell hit; rows 9026103 needs one)"),
        E("dm r bag=1", "lua", after="h2", before="h2x", mn=1,
          quote="NF2: the refusal does not use the item up: the Symbol is still in the bag 13 s after the use (SHEET 7 point 3)")])
    g0 = until("return trtH ~= nil and GetTime() - trtH >= 270", every=1, mx=200, c="the card's clock: 270 s after the hit (Corpse.Decay.NORMAL is 300 s on every world)")
    g1 = until("return trtH ~= nil and GetTime() - trtH >= 335", every=1, mx=80, c="the card's clock: 335 s after the hit, the removal and the respawn behind")
    acts = [g0, mark("g0"), g1, mark("c")] + \
        gm_on() + [lua("ClearTarget() return 'clear'", "a fresh pick of the new Narm")] + sel("c") + dead_read("cd", "NF9: the new Narm is a corpse") + \
        info("fc", "FALLBACK, a GM read: NF9, his dynamic flags as a corpse") + [say(".additem %d -1" % SYMBOL, "FALLBACK, clean up: the unused second Symbol goes"), w(1.5)]
    s5 = Step("Corpse", "About 300 s after the rescue he is removed and comes back as a corpse (NF9)", acts, [
        E("hp- %d 0/" % NARM_ENTRY, "wire", any_=["seen %d hp 0/" % NARM_ENTRY], after="g0", before="c", mn=1,
          quote="NF9: the alive dead-by-default Narm is removed 300 s after the hit and is back at once as a corpse, health 0 (`Creature.cpp:2144` sets the 300 s decay "
                "and the 270 s respawn at the rescue, `:997-1015` removes him, the respawn is due already, `:881-945`); the client sees the new corpse inside the old "
                "one's 2 s fade as `hp- 6177 0/163`, or after a `gone` as `seen 6177 hp 0/163`; window 270..335 s after the hit"),
        E(dead("cd", True), "lua", after="cd", before="cde", mn=1,
          quote="NF9: the new Narm is a corpse, health 0 (UnitIsDead), the spawn's dead-by-default state"),
        E("Dynamic Flags: 32.", "chat", after="fc", before="fce", mn=1,
          quote="NF9: his dynamic flags read 32 again (`dm:30`, `r150:53`)")])
    add("do-narm-rescue", "Dun Morogh: Narm Faulk is brought back to life with the Symbol of Life -- thanks, stands, lies down after 120 s, is refused a second Symbol, returns as a corpse (W2, NF1-NF6, NF8, NF9, Q1)",
        finish(setup(), [s1, s2, s3, s4, s5]), 385,
        ["Measures W2, NF1-NF6, NF8, NF9, Q1 (SHEET 5; the Standing and Lie-down steps read his state, not the Symbol's start). The Symbol has a 10 s cast: every window "
         "of a use runs to its hit's own line and 3 s more. The card's clock (a Lua timestamp taken at the hit, where the server's timers start) places the lie-down "
         "reads at 108 s and 123 s and the corpse window at 270..335 s, so the waits are not stacked up from the steps. NF6 is read on the console (the error line of "
         "the self-cast); it is expected gone once the module fix named in SHEET 8.2 item 1 is in. Run it first on a world; the next card on that world needs Narm a "
         "corpse again, which this card's last step waits for."])


# ---------------------------------------------------------------- do-narm-again
def card_again():
    acts, chk = rescue_step()
    s1 = Step("Rescue", "One uses the Symbol of Life on the dead Narm Faulk: the first rescue is normal (NF3, NF5)", acts, rescue_premise(chk))
    kill = until("local n = '%s' if UnitName('target') ~= n then TargetByName(n, true) return false end return UnitIsDead('target') and true or false" % NARM,
                 every=1, mx=5, sayc=".die", face=True,
                 c="FALLBACK: a Horde player's kill is a GM `.die` of the selected Narm, said only while the target is Narm and alive")
    acts = gm_on() + sel("k") + [mark("k"), kill, w(1)] + dead_read("kd", "NF12: the premise, he is dead after the kill")
    s2 = Step("Kill", "Narm Faulk is killed after the rescue (a Horde player's kill, a gated GM `.die`) -- the premise of NF12", acts, [
        E(dead("kd", True), "lua", after="kd", before="kde", mn=1, premise=True,
          quote="NF12: Narm is dead after the gated GM `.die`; otherwise cannot judge")])
    acts = [say(".additem %d" % SYMBOL, "FALLBACK, the second Symbol: the first was used up"), w(1.5)] + gm_off() + [pick(NARM, every=0.5, mx=16), w(0.5), FACE] + \
        use_and_hit("h2", "the second Symbol is used on the corpse, as a player") + gm_on() + sel("d") + info("f2", "FALLBACK, a GM read: NF4, his flags after the second rescue")
    s3 = Step("Again", "The killed Narm is rescued again: he thanks One again (NF12)", acts, [
        E("dm use=used", "lua", after="h2", within=3, mn=1, premise=True, quote="NF12: the second Symbol was used from the bag on the selected corpse; otherwise cannot judge"),
        E(HIT, after="h2", before="h2x", mn=1, premise=True,
          quote="NF12: the Symbol hit the killed Narm (a corpse again, `Spell.cpp:691-735`) after its 10 s cast; a missing hit is cannot judge"),
        E(THANKS, "chat", after="h2", before="h2x", mn=1,
          quote="NF12: the thanks come again after a death: rows JustDied resets the events and sets phase 0 (`CreatureEventAI.cpp:1209-1229`), so 9026103 fires again "
                "(`r150:41`); the C++ of `dm` keeps `spellHit` through the death (`dm:54`, `dm:61`) and is silent: D6, module wrong (SHEET 8.2 item 2), so this clause "
                "is red on a C++ world until that fix (its `JustDied` clears the guard)"),
        E("Dynamic Flags: 0.", "chat", after="f2", before="f2e", mn=1,
          quote="NF4: he stands up again (`Creature.cpp:2202-2232`; rows `r150:54-55`)")])
    add("do-narm-again", "Dun Morogh: Narm Faulk killed after the rescue and rescued again thanks again (W2, NF1, NF3, NF5, NF12)",
        finish(setup(), [s1, s2, s3]), 85,
        ["Measures W2, NF1, NF3, NF5, NF12. The C++ world is expected red on the second thanks until the module fix of SHEET 8.2 item 2 (no allow-line: the decision is that "
         "the module is wrong); the rows world is expected green. The Symbol has a 10 s cast: each use's window runs to its hit's own line and 3 s more. He is left "
         "alive: the next card on that world needs his corpse, 300 s after the second hit, and his respawn then resets either AI."])


# ---------------------------------------------------------------- do-narm-hostile
# One's swing as a player: AttackTarget() once, guarded by the client's own combat state (PLAYER_ENTER_COMBAT), so a second call
# never toggles the swing off. The same guard and settle as test-cases/Grim-Reaches/gr_cards.py (trtswing, SWING_SETTLE).
LUA_SWING = (
    "function trtswatch() if not trtSW then trtSW = CreateFrame('Frame') trtSW:RegisterEvent('PLAYER_ENTER_COMBAT') "
    "trtSW:RegisterEvent('PLAYER_LEAVE_COMBAT') trtSW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "else trtSwing = false end end) end return 'dm swatch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end "
    "return 'dm swing=' .. tostring(trtSwing) end "
    "return trtswatch()")
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")
FIGHT_HP = 100000
SWINGS = ["%s misses you" % NARM, "%s crits you" % NARM, "%s attacks." % NARM]


def card_hostile():
    acts, chk = rescue_step()
    s1 = Step("Rescue", "One uses the Symbol of Life on the dead Narm Faulk: the first rescue is normal (NF3, NF5)", acts, rescue_premise(chk))
    acts = gm_on() + sel("x") + [mark("x"), say(".modify faction 14", "FALLBACK: a Horde passer-by's case: Narm becomes hostile to everyone (only the faction argument, SHEET 7 point 6)"), w(1)] + \
        info("fx", "FALLBACK, a GM read: his faction after the change") + gm_off() + [
        w(10), mark("g3"), say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"),
        wait_for("chat", "X: ", 20, after="g3"), w(0.5), mark("x10")]
    s2 = Step("Hostile", "Narm Faulk is made hostile and One stands 10 s in his sight, not attacking: he must not attack One (NF10, sight)", acts, [
        E("Faction Template: 14.", "chat", after="fx", before="fxe", mn=1, premise=True,
          quote="NF10: Narm's faction is 14 after `.modify faction 14` (the hostile case); otherwise cannot judge"),
        F("attack start by %d on " % NARM_ENTRY, "wire", after="x", before="x10",
          quote="NF10: he never aggroes by sight: C++ empty `MoveInLineOfSight` `dm:35`; rows: the R1 step SET_DETECTION (sight aggro off) in 9026101 / 9026103 "
                "against `CreatureEventAI.cpp:1382-1447`; One is visible, not a GM and inside his 5 yd floor for 10 s, so a sight pull would start here; D4")])
    acts = gm_on() + sel("f") + [
        say(".modify hp %d" % FIGHT_HP, "FALLBACK, setup of the fight: his 163 hp would fall to One's first swings; %d keeps him alive through 10 s of them "
                                        "(sets health and max)" % FIGHT_HP), w(1)] + \
        info("fh", "FALLBACK, a GM read: his health before the fight") + gm_off() + [
        lua(LUA_SWING, "the card's Lua helpers: One's swing as a player, guarded by the client's combat state"),
        pick(NARM, every=0.5, mx=16), w(0.5), FACE,
        A({"melee": True}, "the player holds melee on him"),
        lua("return trtswing()", "the swing: AttackTarget() (the melee hold alone starts none)"),
        mark("a"), w(10), FACE,
        mark("g4"), say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"),
        wait_for("chat", "X: ", 20, after="g4"), w(0.5), mark("a10")] + \
        dead_read("ad", "his fight was a fight with a living Narm to its end") + [
        SWING_SETTLE, A({"melee": False}, "the hold ends: One's swing stops")]
    s3 = Step("Attacked", "One attacks the hostile Narm Faulk for 10 s: he is in a fight with One and must not swing at him (NF10, melee)", acts, [
        E("(max): %d." % FIGHT_HP, "chat", after="fh", before="fhe", mn=1, premise=True,
          quote="NF10: `.npc info` reads his raised health (`.modify hp`), so One's swings cannot end the fight early; otherwise cannot judge"),
        E("You hit %s" % NARM, "combat", any_=["You crit %s" % NARM], after="a", before="a10", mn=1, premise=True,
          quote="NF10: One's melee hit Narm in the 10 s: the swing clause is judged on a fight that happened (he is attacked, so he is in combat with One); "
                "otherwise cannot judge"),
        E(dead("ad", False), "lua", after="ad", before="ade", mn=1, premise=True,
          quote="NF10: Narm is alive at the fight's end (the 10 s were a fight with him, not with a corpse); otherwise cannot judge"),
        F("%s hits you" % NARM, "combat", any_=SWINGS, after="a", before="a10",
          quote="NF10: he never swings, also in a fight: C++ `dm:37-46` has no `DoMeleeAttackIfReady` (its AttackStart may send the attack start, which is not a "
                "swing); rows: the R1 step SET_MELEE_ATTACK off (9026101 / 9026103; 9026107 at every combat stop) against `CreatureEventAI.cpp:1735-1812`: "
                "no hit, miss, crit or dodged / parried / blocked attack on One in 10 s of One's melee; D4"),
        F("%s hits you" % NARM, "chat", any_=SWINGS, after="a", before="a10",
          quote="NF10: the same swing as a chat line, none in the 10 s; D4")])
    acts = gm_on() + sel("r") + [say(".modify faction 122", "FALLBACK, restore: Narm's own faction 122 (SHEET 5.1)"), w(1),
                                 say(".modify hp 163", "FALLBACK, restore: his template's 163 hp (`w0510:6882`)"), w(1)] + \
        info("fr", "FALLBACK, a GM read: his faction and health after the restore") + [
        say(".combatstop One", "FALLBACK, restore: One out of any fight with him, his threat on One dropped so he evades; the command takes a player, so it "
                               "names One (with Narm selected it would find no player)"), w(1.5)]
    s4 = Step("Restore", "His faction is put back to 122 and his health to 163", acts, [
        E("Faction Template: 122.", "chat", after="fr", before="fre", mn=1,
          quote="NF10: the restore took: Narm's faction 122 (`w0510:6882`, `fac:51`) is back for the next card"),
        E("(max): 163.", "chat", after="fr", before="fre", mn=1,
          quote="NF10: the restore took: his template's 163 hp (`w0510:6882`) is back")])
    add("do-narm-hostile", "Dun Morogh: a hostile Narm Faulk never aggroes by sight and never swings, also when attacked (W2, NF1, NF3, NF10)",
        finish(setup(), [s1, s2, s3, s4]), 110,
        ["Measures W2, NF1, NF3, NF10 (the SHEET's Setup, Rescue, Hostile, Attacked, Restore). Both worlds are expected green: the C++ never aggroes and never "
         "swings, and the rows do the same with the rows package of SHEET 8.2 R1 (SET_DETECTION and SET_MELEE_ATTACK off steps in 9026101 / 9026103, a "
         "LEAVE_COMBAT rule 9026107) applied; without it the rows world is red. NF10 has two halves: Hostile reads the sight aggro (One stands, does not "
         "attack), Attacked reads the swing (One attacks him as a Horde passer-by would, 10 s of melee on a Narm whose health is raised so the fight lasts; "
         "a swing needs a fight, and making him hostile alone starts none). One is under god mode, so a swing on the rows world does not hurt. "
         "One stands where the hop put him, on Narm's own spot: his sight radius against a level 60 is the 5 yd floor, not the 18 yd of his template, and the hop "
         "puts One inside it (SHEET 7 point 7). The Symbol has a 10 s cast: the rescue's window runs to its hit's own line and 3 s more. He is left alive and "
         "friendly again, with his own health. RUN ORDER on a rows world: start it on a corpse whose last rescue's 120 s lie-down ran while One was there "
         "(right after do-narm-rescue, or after a world restart): a Narm removed by his corpse delay before that lie-down keeps phase 1 into his next "
         "life and the next rescue is silent (SHEET 8.2 R3), which fails the Rescue premise."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Dun-Morogh/do_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Dun-Morogh/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: the world with the module loaded. Rows run: the world with the rows applied and the module not loaded.")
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
    L.append('family = "do"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Dun-Morogh"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-dun-morogh/",')
    L.append("]")
    L.append('dungeon = "Dun Morogh"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-dun-morogh/", "rows:20261020150500", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-dun-morogh"')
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
    CARDS.append(Card(cid, "Narm-Faulk", title, steps, est, header, TRASH))


def main():
    card_rescue()
    card_again()
    card_hostile()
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
