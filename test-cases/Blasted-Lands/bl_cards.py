#!/usr/bin/env python
"""The Blasted Lands test cards: the generator of test-cases/Blasted-Lands/<subject>/<card>/card.toml (2 cards, ids `bl-*`).

Spec: test-cases/Blasted-Lands/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan). One file per planned unit,
played on a C++ world (mod-zone-blasted-lands loaded: i2 / w2) and on a rows world (the module not loaded: i3 / w1). Both cards play One, the level
60 Human Warrior (`[env] party = ["One"]`, Alliance, alone). `python bl_cards.py` writes the cards; `--check` writes nothing and exits 1 when a
file differs. The helpers up to the line `# ==== Blasted Lands pieces` are those of test-cases/Mulgore/mu_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATED_BY = "core:test-cases/Blasted-Lands/bl_cards.py"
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


def pick(name, every=1, mx=8, c=None):
    """Select a unit as a player: re-pick by name until it is the target (a corpse of that name is picked too)."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx, c=c)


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



# ==== Blasted Lands pieces
LEAD = "One"
SV = "Servant of Allistarj"
SV_ENTRY = 7670
QUEST = 2681
STONE1_GUID, STONE1_XYZ = 42466, (-11612.1, -3402.23, 7.48)
STONE2_GUID, STONE2_XYZ = 42467, (-11337.3, -3417.56, 11.54)
# 3.2 yd from stone 42466 on the side of the servant that stands at -11612.3 -3395.03 (the hop lands One on the stone itself); inside the
# 5 yd of the lock's opener (spell 8386, range 12 "Interact Range") and clear of the stone's own model.
CLICK_SPOT = (-11612.2, -3399.0)
CPP_CLASS = "ServantAI"
ROWS_CLASSES = ["CreatureEventAI"]
SHOCK = "start 10794 by %d" % SV_ENTRY
# The hook's Fel Curse is a triggered cast (`bl:65`, CastSpell(.., true)): no SMSG_SPELL_START is sent for it, only the GO (`Spell.cpp:3680-3700`,
# its SpellVisual is set), so the wire line is the hit, on the servant itself (effect target 38, the script target). Its cast time is 4 s
# (castingTimeIndex 15), after the opener's 5 s (8386 "Attacking", castingTimeIndex 6): the line comes some 9 s after the click.
CURSE = "spell 12938 by %d hit on %d" % (SV_ENTRY, SV_ENTRY)
OPENER = "start 8386 by player"
# The Shadowsworn camp round stone 42466 (`cre:57`, entries 6004 / 6005 / 6006, faction 90 like the servant, respawn 300 s). When the servant
# enters combat it calls for help within 10 yd (`Creature.cpp:2307`, CreatureFamilyAssistanceRadius 10, `mangosd.conf.dist.in:935`): spawns
# 2666, 3035 and 2895 stand 10.3, 5.1 and 6.3 yd from it and come in at the swing, then hit One through the Click. The opener 8386 has
# interruptFlags 0x1F (ABORT_ON_DMG), so a hit ends it (`cast failed 8386 reason 0x23`, SPELL_FAILED_INTERRUPTED) and the stone is never used.
# The servant stands inside the triangle of the three, so no `.aoedamage` circle takes them and spares it. The sweep's hit reaches the
# servant's own guard, and the two modes answer differently:
#   - C++: `DamageTaken` returns at once while the servant has no victim (`bl:103-104`), so the floor does not hold and it dies
#     (wire `hp- 7670 0/3966 (-3966)`); `.respawn` with its corpse selected (`Commands.cpp:4976-4989`) brings it back alone, fresh as at
#     its natural respawn (SV9).
#   - rows: the INVINCIBILITY clamp is set from spawn (`cev:52`, at 10 % after the dated update), so it lives at floor(max / 10) (wire
#     `hp- 7670 384/3841 (-3457)`), casts Spirit Shock at once and is left alive by `.respawn` (a living selection is left as it is). The
#     GM-on that ends the sweep takes its victim, so it evades home, the shock falls and it regenerates to full in some 6 s (`hp+ 7670
#     3841/3841`). `.die` is clamped the same way, so there is no GM kill to respawn it from.
# The Setup therefore sweeps 20 yd round the stone (the three, 2893 and 2752 too), says `.respawn` with the servant selected, and then waits
# until the servant stands alive at full health: at once on C++, after the evade on rows. Either way no helper is left in its 10 yd.
SWEEP = {"x": STONE1_XYZ[0], "y": STONE1_XYZ[1], "z": STONE1_XYZ[2], "r": 20, "map": 0}
SV_FULL = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end if UnitIsDead('target') then return false end "
           "local m = UnitHealthMax('target') return m > 0 and UnitHealth('target') == m" % (SV, SV))
# The fight's place: 2.7 yd from the servant on the line to the stone, where the melee hold's walk-in ended on w1, w2 and i2. One walks
# there himself before the swing. The hold sizes its walk-in by the servant's combat reach, and 7670 has four displays: 6855's combat reach
# is 4.05, the others' 1.5 (`creature_display_info_addon`), 5.47 at scale 1.35. With 6855 the hold's reach is 8.3 yd and it leaves One on
# the stone at 7.2 yd; the server answers NOT_IN_RANGE there (`swing refused: range`, said once; `Unit.cpp:422-423` covers both reach and
# line of sight), so no blow lands and the servant never takes One. The reach half passes by the numbers (7.2 yd < 1.5 + 5.47 + 4/3,
# dz 0.95, `Unit.cpp:11140-11155`), so it is the line of sight from the stone's spot; the fight's place stands off the stone, where
# One's swings landed on w1, w2 and i2.
FIGHT_SPOT = (-11612.2, -3397.7)
STRAY = ["by %d on player" % e for e in (6004, 6005, 6006)] + ["by %d hit on player" % e for e in (6004, 6005, 6006)]
DEATH = "hp- %d 0/" % SV_ENTRY
ATTACK = "attack start by %d on " % SV_ENTRY

LUA_BL = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'CHAT_MSG_SYSTEM' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "else local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end end) end return 'watch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end "
    "trtA = GetTime() return tostring(trtSwing) end "
    "if not trtMF then trtMF = CreateFrame('Frame') trtMF:SetScript('OnUpdate', function() "
    "if trtMON and UnitExists('target') and UnitName('target') == '" + SV + "' then "
    "if UnitIsDead('target') then trtDIED = true else local h = UnitHealth('target') if not trtMIN or h < trtMIN then trtMIN = h trtMM = UnitHealthMax('target') end end end end) end "
    "function trtarm() trtMIN = nil trtMM = nil trtDIED = false trtFB = 0 trtDT = 0 trtLH = nil trtLT = GetTime() trtMON = true return 'bl monitor armed' end "
    "function trtfloor() trtMON = false local r = ' min=' .. tostring(trtMIN) .. '/' .. tostring(trtMM) .. ' fb=' .. tostring(trtFB) "
    "if trtDIED then return 'bl floor=died' .. r end if not (trtMIN and trtMM and trtMM > 0) then return 'bl floor=none' .. r end "
    "if trtMIN * 100 >= trtMM * 10 then return 'bl floor=ok' .. r end return 'bl floor=low' .. r end "
    "function trtsv() if UnitName('target') ~= '" + SV + "' then return 'bl sv=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'bl sv=dead' end local h = UnitHealth('target') local m = UnitHealthMax('target') "
    "local f = (m > 0 and h == m) and 'full' or 'hurt' local d = CheckInteractDistance('target', 4) and 'near' or 'far' "
    "return 'bl sv=ok ' .. f .. ' ' .. d .. ' hp=' .. h .. '/' .. m end "
    "function trtshocked() if UnitName('target') ~= '" + SV + "' then return 'bl shocked=wrong' end if UnitIsDead('target') then return 'bl shocked=dead' end "
    "local h = UnitHealth('target') local m = UnitHealthMax('target') "
    "if m > 0 and h * 100 < 15 * m then return 'bl shocked=ok hp=' .. h .. '/' .. m end return 'bl shocked=high hp=' .. h .. '/' .. m end "
    "function trtearly() if UnitName('target') ~= '" + SV + "' then return 'bl early=wrong' end if UnitIsDead('target') then return 'bl early=dead' end "
    "local h = UnitHealth('target') local m = UnitHealthMax('target') "
    "if m > 0 and h * 100 >= 95 * m then return 'bl early=ok hp=' .. h .. '/' .. m end return 'bl early=low hp=' .. h .. '/' .. m end "
    "function trtdead() if UnitName('target') ~= '" + SV + "' then return 'bl dead=wrong' end return 'bl dead=' .. (UnitIsDead('target') and 1 or 0) end "
    "function trtq() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) "
    "if t and string.find(t, 'Stones That Bind Us', 1, true) then local s = '' "
    "for j = 1, GetNumQuestLeaderBoards(i) do local d = GetQuestLogLeaderBoard(j, i) s = s .. '[' .. tostring(d) .. ']' end return 'bl q=' .. s end end "
    "return 'bl q=absent' end "
    "return 'bl helpers'")

UNTIL_DEAD = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitIsDead('target') and true or false" % (SV, SV))
# The fight's loop, one tick a second. `UnitHealth` is the real health, not a percent (ShowHealthValues 1 in mangosd.conf.dist: the wire
# of every lab world reads `hp- <entry> <h>/<max>`), so every percent is worked from h and the max. Spirit Shock comes below 15 %
# (C++ `HealthBelowPct(15)`, `bl:93`: h * 100 < max * 15), so the loop ends there. One's swing makes some 42 dps against the
# servant's 3800-4000 health and armour: 15 % is 80-95 s away, the cap is 180 s. FALLBACK (the stall above 15 %, SHEET DECISIONS 3):
# the health at 25 % or less and above 15 %, unchanged for 8 s, 20 s or more into the fight: `.damage 60` every 2 s, counted in trtFB.
FIGHT_LOOP = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end local h = UnitHealth('target') local m = UnitHealthMax('target') "
              "local now = GetTime() local t = now - trtA if m > 0 and h * 100 < 15 * m then return true end "
              "if h ~= trtLH then trtLH = h trtLT = now end "
              "if t >= 20 and m > 0 and h * 100 <= 25 * m and now - trtLT >= 8 and now - trtDT >= 2 then trtDT = now trtFB = trtFB + 1 SendChatMessage('.damage 60', 'SAY') end "
              "return t >= 180" % (SV, SV))
FIGHT_MAX = 185
# The client's clock at the click: the steps after a click wait on it, not on a fixed wait.
CLOCK_ARM = "trtC = GetTime() return 'bl clock'"

GM_OFF = [say(".gm visible on", "One is visible first: a GM is not attacked, a unit sees One as it sees any player"), w(1),
          say(".gm off", "One is a player again: the walk, the click and the fight are a player's"), w(1)]
MELEE_ON = A({"melee": True}, "the player holds melee on the servant")
MELEE_OFF = A({"melee": False}, "the hold ends and stops the swing (the player's StopAttack)")
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends")
REACH = "return CheckInteractDistance('target', 2) and true or false"

WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: i2 / w2, mod-zone-blasted-lands loaded: the module's servant AI and stone hook) and on a rows world "
             "(rows run: i3 / w1, the module not loaded, the servants' EventAI and the dated update's rows). The world picks the mode; the card neither "
             "cleans nor switches it, and the Setup records the servant's AI class as the world proof (W2). The card plays One, the level 60 Human Warrior "
             "(Alliance, alone, no bots): the servants are faction 90, hostile to every player, so the fight is real, and god mode keeps One alive. "
             "Quote keys: bl = modules/mod-zone-blasted-lands/src/blasted_lands.cpp, cev / csc = sql/base/tw_world_creature_ai_events.sql:52 and "
             "tw_world_creature_ai_scripts.sql:58, w0510 = sql/database_updates/world/20260510092659_world.sql, w0507 = "
             "sql/database_updates/world/20260507165648_world.sql, bgo = sql/base/tw_world_gameobject.sql:56, cre = sql/base/tw_world_creature.sql:57; the lines are "
             "those of the SHEET. A stone used is gone for 300 s and the servant respawns after 300 s, so a rerun waits 5 minutes (or `.gobject respawn` and "
             "`.respawn` by hand). Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")
SETUP_WHY = ("the fixed cost of a Stones of Binding run: one hop to the stone (no game_tele names the place), god mode, the quest by GM (its chain is "
             "not the subject), the premises and the AI read; a one-servant subject cannot make it smaller")
TRASH_WHY = ("the card plays at one stone and one servant (the only creatures within 30 yd of the stone in `cre:57`); nothing else is read, "
             "selected or attacked, and the servant is the subject")
SETUP_WHY_FREED = ("the fixed cost of a Stones of Binding run: one hop to the stone (no game_tele names the place), god mode, the sweep of the "
                   "Shadowsworn camp round the stone and the servant's respawn or evade with the wait for its full health (it stands among them), the quest by GM (its chain is not the subject), "
                   "the premises and the AI read; a one-servant subject cannot make it smaller")
TRASH_WHY_FREED = ("the stone stands in a Shadowsworn camp (6004-6006, `cre:57`): three of them stand within the servant's 10 yd call for help "
                   "and break the stone's opener with their hits, so the Setup sweeps 20 yd round the stone and waits until the servant, respawned (C++) "
                   "or back from its evade (rows), stands alone at full health; "
                   "the rest stand 20 yd or more from the stone and out of the fight")


def here(tag, x, y, z, near, why):
    """One's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'bl %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'bl %s ok ' .. t end return 'bl %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("bl %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def lread(tag, code, what):
    return [mark(tag), lua(code, what), w(1), mark(tag + "e")]


def quest_check(tag, text, premise):
    return E("Servants of Allistarj Freed: %s" % text, "lua", after=tag, before=tag + "e", mn=1, premise=premise,
             quote="Q2: the quest log reads \"Servants of Allistarj Freed: %s\" (`w0507:2619`: the third objective, ReqCreatureOrGOId3 7670, count 3, its ObjectiveText3)%s" %
                   (text, "; otherwise cannot judge" if premise else ""))


def sweep_and_respawn():
    """The camp's sweep from the stone, then the servant brought back to full health alone (see SWEEP): on C++ the sweep kills it and
    `.respawn` with its corpse selected brings it back; on rows its clamp keeps it alive and it evades home to full health. Before the
    quest is added, so the GM kill counts for nothing."""
    return [A({"clear_trash": dict(SWEEP)}, "FALLBACK, setup: GM off, `.aoedamage 50000 20` round the stone twice and a third, proving pass (trt's idiom, the "
                                            "step gets its `hp-` forbid), GM on again: the Shadowsworn within the servant's 10 yd call for help die; the servant dies with them "
                                            "on C++ and stays at its 10 % clamp on rows"),
            pick(SV, every=0.5, mx=16), w(0.5),
            say(".respawn", "FALLBACK, setup: the selected corpse alone respawns (`Commands.cpp:4976-4989`), at full health with its AI reset, as at its natural "
                            "respawn (SV9); a living selection is left as it is"), w(1)] + \
        barrier("rb", "FALLBACK, a GM read: a barrier, the respawn has run before anything selects again") + [
            until(SV_FULL, every=0.5, mx=60, c="the servant stands alive at full health before the quest and the reads: at once after the respawn on C++, "
                                               "on rows once its evade home has regenerated it (some 6 s from the GM-on), at most 30 s; the Setup's SV1 premise reads it")]


def setup(text, stone_guid, stone_xyz, why_hop, clear=False):
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_BL, "the card's Lua helpers: the swing record, the floor monitor, the quest log and servant reads"),
            lua("return trtwatch()", "the swing record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(".go object %d" % stone_guid, "FALLBACK, setup: the one hop to the Stone of Binding (`bgo:56`); %s" % why_hop), w(8)]
    acts += here("sp", stone_xyz[0], stone_xyz[1], stone_xyz[2], 6, "the place read after the hop")
    if clear:
        acts += sweep_and_respawn()
    acts += [
        lua("TargetUnit('player') return 'bl self'", "One selects himself: a GM `.quest` command acts on the selected player (a gameobject or creature pick leaves the server selection there)"),
        w(0.5), say(".quest remove %d" % QUEST, "FALLBACK, setup: a rerun may still hold the quest, with its counts"), w(1),
        lua("TargetUnit('player') return 'bl self'", "One selects himself again before the add"), w(0.5),
        say(".quest add %d" % QUEST, "FALLBACK, setup: The Stones That Bind Us is the Fallen Hero's step of a long chain (prev 2801); the chain is not the subject"), w(2)]
    acts += lread("q0", "return trtq()", "Q2: the quest log before the card's act")
    acts += [pick(SV, every=0.5, mx=16), w(0.5)] + lread("v0", "return trtsv()", "the servant: alive, health, reach") + barrier("gb") + [
        mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the selected servant, the world proof"),
        wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie"), mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on the level (|dz| < 3 yd) within 6 yd (2D) of the stone (`.go object`, `bgo:56`); otherwise cannot judge"),
           quest_check("q0", "0/3", True),
           E("bl sv=ok full near", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="SV1: the servant %s is alive at full health (`UnitHealth` equal to `UnitHealthMax`: real hit points, ShowHealthValues 1; the line records h/max) "
                   "within 28 yd of One (`CheckInteractDistance` 4); otherwise cannot judge" % SV),
           E(CPP_CLASS, "chat", any_=ROWS_CLASSES, after="ai", before="aie", mn=1, premise=True,
             quote="W2: the servant answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `bl:125-128`, `CreatureAISelector.cpp:44-46`) or %s (the rows world: "
                   "`ai_name` 'EventAI', `w0510:7500`); neither, and the world cannot be judged" % (CPP_CLASS, " / ".join(ROWS_CLASSES))),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=True)


def cleanup_actions():
    """Not judged: a servant left alive is killed, the quest goes, One is a player as he came."""
    return [say(".gm on"), w(1), lua("ClearTarget() return 'clear'", "the pick goes: the cleanup picks the servant again, if it is still there"), w(1),
            pick(SV, every=0.5, mx=16), w(0.5),
            lua("if UnitName('target') == '%s' and not UnitIsDead('target') then SendChatMessage('.die', 'SAY') return 'bl cleanup=die' end return 'bl cleanup=none'" % SV,
                "FALLBACK, clean up: a servant left alive is killed (a stunned one would otherwise stand there for its 300 s), not judged"), w(2),
            lua("TargetUnit('player') return 'bl self'", "One selects himself: `.quest remove` acts on the selected player"), w(0.5),
            say(".quest remove %d" % QUEST, "FALLBACK, clean up: the quest goes, so a rerun starts from none"), w(1),
            lua("TargetUnit('player') return 'bl self'", "One selects himself"), w(0.5)] + \
        lread("q9", "return trtq()", "the quest log after the cleanup") + [say(".gm off"), w(1)]


def cleanup_check():
    return E("bl q=absent", "lua", after="q9", before="q9e", mn=1, premise=True,
             quote="cleanup: the quest 2681 is gone from the log, so a rerun starts clean (not a verdict)")


def fight(mk_a, mk_s, after_shock, walk_in=None):
    """The fight as a player: (a walk up to the servant,) the pick, the melee hold, the swing in reach (AttackTarget), then the loop to the
    shock and `after_shock` s more."""
    acts = []
    if walk_in:
        acts += [mark("wi"), A({"walk_to": list(walk_in)}, "the player walks off the stone up to the servant, 2.7 yd from it, before he swings (see FIGHT_SPOT)"),
                 w(1.5), mark("wie")]
    return acts + [pick(SV, every=0.5, mx=16), w(0.5), FACE, MELEE_ON,
            until(REACH, every=0.5, mx=80, face=True, c="the hold walks One in until the servant is within 11.1 yd: the swing comes in reach, never before"), w(1.5),
            FACE, lua("return trtarm()", "the health monitor is armed: the servant's lowest health from the swing on"),
            lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)"), mark(mk_a),
            until(FIGHT_LOOP, every=1, mx=FIGHT_MAX, mk=mk_s, face=True,
                  c="the hold goes on until the servant's health is below 15 % of its max (Spirit Shock is cast there), at most 180 s. FALLBACK, the stall above 15 %: "
                    "20 s or more into the fight, the health at 25 % or less and unchanged for 8 s, `.damage 60` every 2 s (counted, recorded in the floor read as fb=N)"),
            w(1.5, "the shock is cast within this wait: the loop's poll is 1 s and the cast comes on the update that sees the health below 15 %"), mark("hs"),
            w(after_shock - 1.5, "the swing goes on past the shock: from 15 % the 10 % floor is some 5 s of swings away, the rest of the wait hits the floor"),
            SWING_SETTLE, MELEE_OFF, w(0.5)]


def fight_checks(mk_a, extra_secs):
    return [E(SHOCK, "wire", after=mk_a, before="hs", mn=1,
              quote="SV2: below 15 %% the servant casts Spirit Shock 10794 on itself on the update that sees it (C++ `UpdateAI`, `bl:90-96`; rows: the precise in-combat timer "
                    "E+4 under condition 2800026, ids 766804, 766904, 767004, 767104, tried on every update), the cast line from the swing to 1.5 s after the loop saw the health "
                    "below 15 %% (mark hs, the fight at most 180 s)"),
            F(DEATH, "wire", after=mk_a, before="fe",
              quote="SV4: the servant does not die in the fight: a hit that would take it below 10 %% is zeroed (C++ `bl:101-110`, `Unit.h:453`; rows: the DAMAGE_TAKEN absorb, events E+6 766806, 766906, 767006, 767106, percent 10, mode ABSORB); "
                    "the window is the swing to %d s after the health went below 15 %%" % extra_secs),
            E("bl floor=ok", "lua", after="fl", before="fle", mn=1,
              quote="SV4: the servant's lowest health in the fight (a monitor from the swing to %d s after it went below 15 %%) stays at 10 %% of its max or more (the C++'s strict floor, `Unit.h:453`: "
                    "a hit is zeroed when (health - damage) * 100 < max * 10, so min * 100 >= max * 10 on both modes) and it is alive; a death reads red; the line records min=h/max and "
                    "fb=N, the `.damage` FALLBACK's count, if the stall above 15 %% made it run" % extra_secs)]


FLOOR_READ = lread("fl", "return trtfloor()", "SV4: the monitor's lowest health, whether it died, and the FALLBACK's count")


def card_freed():
    setup_st = setup("Setup: god mode, one hop to the Stone of Binding 7 yd from the Servant of Allistarj, the Shadowsworn camp round it swept and the "
                     "servant back alone at full health, the quest by GM, the servant and the world read",
                     STONE1_GUID, STONE1_XYZ, "the servant 2967 stands 7.2 yd from it and does not move (`cre:57`)", clear=True)

    acts = list(GM_OFF) + fight("a", "h", 7, walk_in=FIGHT_SPOT) + [mark("fe")] + FLOOR_READ
    chk = [E("reached X", "trt", after="wi", before="wie", mn=1, premise=True,
             quote="the walk ends within a yard of the fight's place %.1f %.1f, 2.7 yd from the servant and off the stone (the walk's `reached X` line); "
                   "from the stone the swing is refused and the fight never starts, so the step cannot be judged" % FIGHT_SPOT),
           E(ATTACK, "wire", after="s1", within=20, mn=1, premise=True,
             quote="SV1: the servant fights back: wire `attack start by 7670 on ` within 20 s of the step's start (it stands 7.2 yd from One and may take him at the GM-off; "
                   "the walk-in and the swing come some 8 s in); otherwise cannot judge")] + \
        fight_checks("a", 7)
    s_fight = Step("Fight", "One fights the Servant of Allistarj down to the floor: it casts Spirit Shock below 15 %, its health never goes under 10 %, it does not die (SV1, SV2, SV4)", acts, chk)

    acts = [mark("wb"), A({"walk_to": list(CLICK_SPOT)}, "the player walks back to the stone, 3.2 yd from it (the servant stands 7.2 yd away: the walk is clear)"), w(1.5), mark("wbe"),
            pick(SV, every=0.5, mx=16), w(0.5)] + lread("pr", "return trtshocked()", "premise: the servant is alive and still below 15 % of its max") + [
        mark("c"), A({"click": {"object": STONE1_GUID}}, "ST1: the player's click on the Stone of Binding (quest 2681 in the log, the lock's 5 s opener, then the use); the hook finds the servant within 30 yd"),
        until(UNTIL_DEAD, every=0.5, mx=40, mk="d", c="SV6: until the servant is dead (the opener's 5 s, the Fel Curse's 4 s, then the kill at once on the C++ world), at most 20 s"),
        w(1.5)] + lread("q1", "return trtq()", "Q2: the quest log after the kill") + [
        pick(SV, every=0.5, mx=16, c="the player selects the servant's corpse by name: the client drops a selected unit that dies, a corpse picked after the death stays"),
        w(0.5)] + lread("dd", "return trtdead()", "SV6: the servant is dead") + [
        FACE, lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), w(1),
        A({"shot": "corpse"}, "the freed servant's corpse beside the stone, by eyes")]
    chk = [E("reached X", "trt", after="wb", before="wbe", mn=1, premise=True,
             quote="the walk ends within a yard of the click spot %.1f %.1f, 3.2 yd from the stone (the walk's `reached X` line); a blocked walk leaves One out of the click's reach and the click proves nothing, so the step cannot be judged" % CLICK_SPOT),
           E("bl shocked=ok", "lua", after="pr", before="pre", mn=1, premise=True,
             quote="SV6: the servant is alive and below 15 % of its max when the stone is used (the shock itself is SV2, judged in the Fight); otherwise the Fel Curse has nothing to kill and the step cannot be judged"),
           E(OPENER, "wire", after="c", within=3, mn=1, premise=True,
             quote="ST1: the click starts the lock's opener, 8386 \"Attacking\" (lock 99, LockType 14), wire `start 8386 by player` within 3 s; without it the stone is not used and the step cannot be judged"),
           F(STRAY[0], "wire", any_=STRAY[1:], after="c", within=6, premise=True,
             quote="no Shadowsworn (6004-6006) attacks or hits One during the opener's 5 s: a hit breaks it (8386 interruptFlags 0x1F, ABORT_ON_DMG: "
                   "`cast failed 8386 reason 0x23`, SPELL_FAILED_INTERRUPTED) and the stone is not used. The Setup swept the camp within 20 yd of the stone, "
                   "so such a line is a stray one (a respawn, a wanderer) and the step cannot be judged"),
           E(CURSE, "wire", after="c", within=14, mn=1,
             quote="ST1: the stone's use makes the servant cast Fel Curse 12938 on itself (C++ `bl:44-67`: the nearest servant of its type within 30 yd; rows R1: the use rows): the cast is "
                   "triggered, so the wire shows its hit `spell 12938 by 7670 hit on 7670` and no start line; it comes within 14 s of the click (the opener 8386's 5 s and the curse's 4 s, "
                   "DBC castingTimeIndex 6 and 15, and the latency); D1: red on a rows world until the rows give it"),
           E(DEATH, "wire", anchor=CURSE, plus=0, within=3, mn=1,
             quote="SV6: the Fel Curse on a servant that has Spirit Shock kills it at once, its victim One the killer (C++ `bl:112-122`, `Unit.cpp:714-722`): wire `hp- 7670 0/` within 3 s of the Fel Curse line; D5"),
           E("bl dead=1", "lua", after="dd", before="dde", mn=1,
             quote="SV6: the client reads the servant dead (`UnitIsDead` on its corpse, picked by name after the kill; the read says `wrong` if the pick found no "
                   "servant), One no longer attacking (the hold was let go before the walk); D5"),
           quest_check("q1", "1/3", False),
           EYES("corpse", "SV6: the freed servant's corpse lies beside the Stone of Binding, One near it; read by eyes")]
    s_click = Step("Click", "One walks back to the stone and uses it: the servant casts Fel Curse on itself and dies, the quest counts it (ST1, SV6, Q2)", acts, chk)

    s_clean = Step("Cleanup", "Cleanup (not judged): a servant left alive is killed, the quest is removed", cleanup_actions(), [cleanup_check()])
    steps = finish(setup_st, [s_fight, s_click, s_clean])
    add("bl-servant-freed", "Stones-of-Binding",
        "Blasted Lands: One fights the Servant of Allistarj to its Spirit Shock and frees it with the Stone of Binding (W2, SV1, SV2, SV4, ST1, SV6, Q2)",
        steps, 250, SETUP_WHY_FREED, TRASH_WHY_FREED,
        ["Measures W2, SV1, SV2, SV4, ST1, SV6, Q2 (SHEET 5: Setup, Fight, Click; a Cleanup step is added and not judged). Servant 2967, stone 42466. "
         "The stone stands in a Shadowsworn camp: the Setup sweeps 20 yd round it (`clear_trash`) before the quest is added. On C++ that kills the servant too "
         "and `.respawn` on its corpse brings it back alone; on rows its clamp keeps it alive and it evades home to full health. The Setup waits for its full health, "
         "so no Shadowsworn is in its 10 yd call for help and none hits One during the "
         "stone's 5 s opener (SHEET 1.2, REVIEW-cards 6). The swept ones respawn 300 s after the sweep, past the click of any fight under the 180 s cap. "
         "FALLBACKs: the hop, god mode, the sweep and the respawn, the quest by GM, and `.damage 60` against the stall above 15 % (SHEET DECISIONS 3), which a run that needs it records in the floor read (fb=N). "
         "The health reads are real hit points (ShowHealthValues 1): every percent is worked from the health and its max. "
         "C++ expected green, and rows expected green. RERUN: the stone is gone for 300 s; run again 5 minutes later (the Setup respawns the servant itself). "
         "One card at a time per world; bl-stone-early may run in parallel (the two places are 281 yd apart)."], trash="clear")


def card_early():
    setup_st = setup("Setup: god mode, one hop to the Stone of Binding 20 yd from the Servant of Allistarj, the quest by GM, the servant and the world read",
                     STONE2_GUID, STONE2_XYZ, "the servant 2813 wanders 2 yd round a spawn 20.6 yd from it (`cre:57`)")

    acts = list(GM_OFF) + [
        lua(CLOCK_ARM, "the client's clock at the click"), mark("c"),
        A({"click": {"object": STONE2_GUID}}, "ST1: the player's click on the Stone of Binding at once, the servant at full health and out of its aggro reach (the stone is under One's feet after the hop)"),
        w(6.5, "the lock's opener (8386, 5 s, broken by a move or a hit) ends before One moves"), mark("ce"),
        pick(SV, every=0.5, mx=16), w(0.5), FACE, MELEE_ON,
        until(REACH, every=0.5, mx=40, face=True, c="the hold walks One to the servant (no swing): it takes him and has a victim when the curse lands, so the C++ aura check is the gate read, not the victim guard"),
        until("return GetTime() - trtC >= 16", every=0.5, mx=40, c="the clock: 16 s after the click, at least 2 s after the latest Fel Curse the window allows"),
        MELEE_OFF, w(0.5), pick(SV, every=0.5, mx=16), w(0.5)] + \
        lread("er", "return trtearly()", "SV7: the servant is alive and still at 95 % of its max or more after the early use")
    chk = [E(OPENER, "wire", after="c", within=3, mn=1, premise=True,
             quote="ST5: the click starts the lock's opener, 8386 \"Attacking\" (lock 99, LockType 14, the one One knows), wire `start 8386 by player` within 3 s; without it the stone is not used and the step cannot be judged"),
           F(ATTACK, "wire", after="s1", before="ce", premise=True,
             quote="the servant does not take One before the opener has ended (a hit breaks the opener: its interrupt flags hold ABORT_ON_DMG, god mode still takes the hit); "
                   "if it does, the stone is not used and the step cannot be judged"),
           E(CURSE, "wire", after="c", within=14, mn=1,
             quote="ST1: the stone's use makes the servant cast Fel Curse 12938 on itself even at full health (C++ `bl:44-67`; rows R1): triggered, so the wire shows the hit "
                   "`spell 12938 by 7670 hit on 7670` and no start line, within 14 s of the click (the opener's 5 s, the curse's 4 s, the latency); D1: red on a rows world until the rows give it"),
           E("bl early=ok", "lua", after="er", before="ere", mn=1,
             quote="SV7: the early Fel Curse does nothing: the servant stands alive at 95 % of its max or more at least 2 s after it (C++ `bl:116-117`, no Spirit Shock yet; rows after R2: the ward's drop is gated on the aura, D4)")]
    s_early = Step("Early", "One uses the stone at once, then walks to the servant: it casts Fel Curse on itself and stays alive and unhurt (ST1, SV7)", acts, chk)

    acts = fight("a", "h", 12) + [mark("fe")] + FLOOR_READ
    chk = [E("melee by %d on player" % SV_ENTRY, "wire", after="a", within=10, mn=1,
             quote="SV1: the servant fights back in melee: wire `melee by 7670 on player` within 10 s of One's swing (it took One in the Early step, so no new `attack start` comes here)")] + \
        fight_checks("a", 12)
    s_fight = Step("Fight", "One fights the Servant of Allistarj: the early Fel Curse did not unward it; Spirit Shock below 15 %, health never under 10 %, no death (SV1, SV2, SV4, SV7)", acts, chk)

    s_clean = Step("Cleanup", "Cleanup (not judged): the servant is killed if alive, the quest is removed", cleanup_actions(), [cleanup_check()])
    steps = finish(setup_st, [s_early, s_fight, s_clean])
    add("bl-stone-early", "Stones-of-Binding",
        "Blasted Lands: an early use of the Stone of Binding on a healthy servant does nothing, the servant still reaches its floor and does not die (W2, ST1, SV7, SV1, SV2, SV4)",
        steps, 250, SETUP_WHY, TRASH_WHY,
        ["Measures W2, ST1, SV7, SV1, SV2, SV4 (SHEET 5: Setup, Early, Fight, Cleanup). Servant 2813, stone 42467. The GM-off is the Early step's first action; the click comes "
         "at once, with the servant 20 yd off and out of its aggro reach, so no hit breaks the 5 s opener; then One walks to it and it takes him before the curse lands. "
         "FALLBACKs: the hop, god mode, the quest by GM, `.damage 60` against the stall above 15 % (SHEET DECISIONS 3, recorded as fb=N), and the cleanup's `.die`. "
         "C++ expected green, and rows expected green. RERUN: the stone is gone for 300 s and the servant respawns "
         "after 300 s; run again 5 minutes later. bl-servant-freed may run in parallel (281 yd apart)."])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Blasted-Lands/bl_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Blasted-Lands/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("timeout = %d" % c.timeout)
    L.append('trash = %s' % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "bl"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Blasted Lands"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-blasted-lands/",')
    L.append("]")
    L.append('dungeon = "Blasted Lands"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-blasted-lands/", "rows:20261110160000", "rows:20261116150000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-blasted-lands"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, header, trash="keep"):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.trash_why, self.header, self.trash = setup_why, trash_why, header, trash
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, header, trash="keep"):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, header, trash))


def main():
    card_freed()
    card_early()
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
