#!/usr/bin/env python
"""The Stonetalon Mountains test cards: the generator of test-cases/Stonetalon-Mountains/<subject>/<card>/card.toml (2 cards, ids `sn-*`).

Spec: test-cases/Stonetalon-Mountains/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan). One file per planned
unit, played on a C++ world (mod-zone-stonetalon-mountains loaded: i2 / w2) and on a rows world (the module not loaded: i3 / w1). Both cards play
One, the level 60 Human Warrior (`[env] party = ["One"]`, Alliance, alone). `python sn_cards.py` writes the cards; `--check` writes nothing and exits
1 when a file differs. The helpers up to the line `# ==== Stonetalon pieces` are those of test-cases/Redridge-Mountains/rr_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Stonetalon-Mountains/sn_cards.py"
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


def wait_for(log, text, within, after=None, c=None, mk=None):
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    if mk:
        d["mark"] = mk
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
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control
        self.timeout = timeout


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


FACE = A({"face": "target"}, "a player who watches an event turns to the unit he has selected")


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]






# ==== Stonetalon pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import setup_clear as SC  # noqa: E402  (the Setup's order: the trash sweep, then one hop and the same-level premise)

LEAD = "One"
PIZ = "Piznik"
PIZ_ENTRY = 4276
PIZ_GUID = 30013
QUEST = 1090
SPAWN = (962.967, -263.785, -5.31819)  # Piznik's spawn 30013 (`cre`)
CPP_CLASS = "npc_piznikAI"
ROWS_CLASSES = ["ReactorAI", "CreatureEventAI"]
ATTACK_PIZ = "attack start by %d" % PIZ_ENTRY
# The summons' point (`sn:63-67`): each walks there by pathfinding, makes it its home and fights from it. The wire writes a move's end
# point at one decimal; the path's last point may sit a tenth off the asked one, so the x and y are matched with a tenth either way.
SUMMON_POINT = (959.93, -261.39)
# The mine is a dead-end tunnel: one corridor at z -2 .. -6 from x 935 (where the waves appear) to Piznik at x 963 (rock east of him). It
# is not straight: west of x 953 a rock spur fills its south side, and the floor a player can walk bends north to y -258 .. -259.5 for
# x 940-950 (the kobolds' own paths stop there: wire `move 3998 stop at 947.5 -258.2`, `move 4001 stop at 944.7 -257.6`). A straight
# walk from Piznik to (944, -262) slides along that spur and ends 4 yd north of its point, blocked (2026-11-10, all four worlds:
# `walk 19.1 yd -> walked 19.1 yd, blocked at X 944.8 Y -257.8`; One stood on the floor, z -5.90 against FloorZ -5.92, before it).
# The lost card's way away is therefore a player's walk in three legs along that floor, each leg ending on the path the body took
# then: west along y -263 to the spur's foot, north-west past it, west along the bend to its end. It is taken once both kobolds are
# fighting Piznik (a creature in combat takes no new aggro by sight) and ends 15.6 yd from their home (their aggro on a level 60 is
# 5 yd, `Creature::GetAttackDistance`), 8 yd from the Digger spawn 29634 and 23 yd from 29630 (both come back 300 s after the
# Setup's sweep; the four runs stood on this spot through Gone and Back with no kobold on One).
WALK_LEGS = [(954.0, -263.0), (950.4, -259.5), (944.8, -257.8)]
WALK_AWAY = WALK_LEGS[-1]
# The ore card's way back to Piznik after the waves: One may end anywhere from x 930 to x 950 (the waves come from the west end) and a
# straight walk east from the west end runs onto the spur (2026-11-10 w2: `walk 25.3 yd -> walked 2.8 yd, blocked at X 938.6 Y -261.7`,
# the body climbing z -1.5 .. -0.7 on the rock). The Cleanup is not judged, so it takes the Setup's hop back to Piznik instead.
HOP = ".go creature %d" % PIZ_GUID
WAVE_NAMES = ["Windshear Vermin", "Windshear Tunnel Rat", "Windshear Geomancer"]


def d2(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


# The geometry the comment above states, asserted when the cards are written.
assert d2(WALK_AWAY, SUMMON_POINT) > 15 and d2(WALK_AWAY, (938.1, -253.5)) > 7.5 and d2(WALK_AWAY, (926.2, -272.4)) > 20, "the walk-away point moved"
assert all(d2(a, b) > 3 for a, b in zip(WALK_LEGS, WALK_LEGS[1:])), "a walk leg shorter than 3 yd"


def move_variants(entry):
    """The wire's `move <entry> <mode> to x y ...` line for the summon's walk to SUMMON_POINT: every mode and a tenth either way."""
    out = []
    for mode in ("walk", "?walk", "run", "?run"):
        for dx in (-0.1, 0.0, 0.1):
            for dy in (-0.1, 0.0, 0.1):
                out.append("move %d %s to %.1f %.1f " % (entry, mode, SUMMON_POINT[0] + dx, SUMMON_POINT[1] + dy))
    return out

LUA_SN = (
    "trtK = 0 trtSaw = false trtSwing = false "
    # the names of the waves' kobolds (and nothing else: the mine's own Diggers and Overlords are Windshear too)
    "trtWN = { 'Windshear Vermin', 'Windshear Tunnel Rat', 'Windshear Geomancer' } trtWAVE = {} for _, v in ipairs(trtWN) do trtWAVE[v] = true end "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    # a kill prints two lines in the 1.12 client ("You have slain X!" and "X dies."): only the "X dies." line of a wave's kobold counts
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' then local s = tostring(arg1) for _, v in ipairs(trtWN) do "
    "if string.find(s, v .. ' dies', 1, true) then trtK = trtK + 1 end end "
    "else local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, u = string.find(tostring(arg1), 'Unit Flags: (%d+)') if u then trtUF = tonumber(u) end end end) end return 'watch' end "
    # the quest log's state of 1090: open, complete (isComplete 1), failed (isComplete -1), absent
    "function trtq1090() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t, l, g, h, c, d = GetQuestLogTitle(i) "
    "if t == \"Gerenzo's Orders\" then if d == 1 then return 'sn q1090=complete' elseif d == -1 then return 'sn q1090=failed' end return 'sn q1090=open' end end "
    "return 'sn q1090=absent' end "
    # Piznik as One sees him: alive, full health in hit points, within 11 yd, in or out of combat, and One's own combat
    "function trtpz() if UnitName('target') ~= 'Piznik' then return 'sn pz=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'sn pz=dead' end local h = UnitHealth('target') local m = UnitHealthMax('target') "
    "local f = (m > 0 and h == m) and 'full' or 'hurt' local n = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "local c = UnitAffectingCombat('target') and 'fight' or 'idle' local o = UnitAffectingCombat('player') and 'oocno' or 'calm' "
    "return 'sn pz=ok ' .. f .. ' ' .. n .. ' ' .. c .. ' ' .. o .. ' hp=' .. h .. '/' .. m end "
    # the bits of the `.npc info` unit flags value (Lua 5.0: no bit library): 0x1000 PVP, 0x200 IMMUNE_TO_NPC
    "function trtuf() if not trtUF then return 'sn uf=noread' end return 'sn uf pvp=' .. math.mod(math.floor(trtUF / 4096), 2) "
    ".. ' imm=' .. math.mod(math.floor(trtUF / 512), 2) .. ' v=' .. trtUF end "
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtturnin() if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
    "if GossipFrame and GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
    "function trtabandon() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) "
    "if t == \"Gerenzo's Orders\" then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'sn abandon=yes' end end return 'sn abandon=none' end "
    # the defender's tick, under the runner's melee hold (it turns One and walks him in): keep a living kobold of the waves within 30 yd as
    # the target and press Attack in reach (AttackTarget, once per swing); any other target (Piznik, a corpse, a far or other unit) is
    # cleared, and with none the next wave name is picked (TargetByName takes the nearest of that name; the client sets it a frame late)
    "function trtdef() local n = UnitName('target') "
    "if n and trtWAVE[n] and not UnitIsDead('target') and UnitCanAttack('player', 'target') and CheckInteractDistance('target', 4) then trtSaw = true "
    "if CheckInteractDistance('target', 3) and not trtSwing then trtSWT = GetTime() AttackTarget() end return false end "
    "if UnitExists('target') then ClearTarget() return false end "
    "trtNI = math.mod(trtNI or 0, 3) + 1 TargetByName(trtWN[trtNI], true) return false end "
    "return 'sn helpers'")

SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (the sweep acts round the selection's caster)")
GM_OFF = [say(".gm off", "One is a player again: the accept, the defence and the turn-in are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]


def gm_on():
    return [say(".gm on"), w(1)]


K = SC.kit(globals())


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def hold_until(var, secs, every=0.5, mx_extra=45):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every))


def here(tag, x, y, z, near, why):
    """One's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the GM `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'sn %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'sn %s ok ' .. t end return 'sn %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("sn %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def lread(tag, code, what):
    return [mark(tag), lua(code, what), w(1), mark(tag + "e")]


def reset_wave():
    return lua("trtK = 0 trtSaw = false return 'sn wave reset'", "the kill count and the sighting of this stage start from nothing")


WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: i2 / w2, mod-zone-stonetalon-mountains loaded: Piznik's ScriptedAI and the accept hook) and on a rows "
             "world (rows run: i3 / w1, the module not loaded: the rows package sn-rows). The world picks the mode; the card neither cleans nor switches it, and "
             "the Setup records Piznik's AI class as the world proof (W2). Lead faction: One, the level 60 Human Warrior, Alliance, alone, no bots, by default, "
             "because the content belongs to no side: quest 1090 is open to both factions (RequiredRaces 0), Piznik is faction 35 (friendly to all), the chain "
             "comes from Sputtervalve in Ratchet and the kobolds are enemies of both sides; a Horde lead (Orko alone) would play the same steps with the same "
             "expectations. God mode keeps One alive. "
             "Quote keys: sn = modules/mod-zone-stonetalon-mountains/src/stonetalon_mountains.cpp, w0510 = sql/database_updates/world/20260510092659_world.sql, "
             "w0507 = sql/database_updates/world/20260507165648_world.sql, cre = sql/base/tw_world_creature.sql:57, fac = sql/base/tw_world_faction_template.sql:51; "
             "the lines are those of the SHEET. The quest is absent before the run (the harness's quests_absent). The mine's own kobolds come back 300 s after the "
             "Setup's sweep; the cards end before that or are unaffected by it.")
TRASH_WHY = ("one `.aoedamage 5000 40` at Piznik's side kills the mine's own Windshear Diggers and the nearer Overlord, so that none joins the event: "
             "at faction 495 Piznik is their enemy (`fac`), and a fight on him would pause the event's clock (`sn:98-100`); the three waves are the subject and stay")
SETUP_WHY = ("the fixed cost of an event run: one hop to the subject (no game_tele names the mine), god mode, the sweep, the premises and the AI read")
SWEEP_R = 40


def setup_step(text):
    """SHEET 5.1 Setup: god mode, the hop to Piznik and the sweep of 40 yd (one hop), the same-level premise, Piznik alive / full / near / idle and One
    out of combat, his npc flags and faction, W2."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_SN, "the card's Lua helpers: the quest log, the unit-flag bits, the defender's tick"),
            lua("return trtwatch()", "the `.gps`, `.npc info` and kill-count readers are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    sweep, sweep_chk = SC.aoe_at(K, HOP, "FALLBACK, setup: the one hop to Piznik in Windshear Mine (no game_tele names the place); `.go creature` stands One beside him",
                         SWEEP_R, 5000, "c", deaths=[(3999, 1, "Windshear Diggers, one of them 8 yd from him")], settle=8, quick=True)
    acts += sweep
    acts += here("sp", SPAWN[0], SPAWN[1], SPAWN[2], 15, "the place read after the hop: One on Piznik's level (the mine has a level above), within pull reach")
    acts += [w(3, "the sweep's deaths settle and the fights end"), pick(PIZ, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtpz()", "Piznik: alive, full health in hit points, within 11 yd of One, out of combat, and One out of combat")
    acts += barrier("gb")
    acts += [lua("trtUF = nil return 'uf reset'", "the unit-flag read starts empty"), mark("ni"),
             say(".npc info", "FALLBACK, a GM read: his flags and faction before the accept"), wait_for("chat", "Unit Flags: ", 20, after="ni"), w(0.5), mark("nie"),
             mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the selected Piznik, the world proof"),
             wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie"),
             clear_target(), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on Piznik's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge"),
           E("sn pz=ok full near idle calm", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="the sweep left Piznik alive at full health (`UnitHealth` equal to `UnitHealthMax`: real hit points; the line records h/max), within 11 yd of One and out "
                   "of combat, One out of combat too; otherwise the accept would come in a fight and the card cannot be judged"),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="before the accept Piznik is a quest giver (npc flags 2, `w0510`); otherwise cannot judge"),
           E("Faction: 35.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="before the accept Piznik is faction 35, friendly to all (`w0510`); otherwise cannot judge"),
           E(CPP_CLASS, "chat", any_=ROWS_CLASSES, after="ai", before="aie", mn=1, premise=True,
             quote="W2: Piznik answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `sn:140-143`, `CreatureAISelector.cpp:44-46`) or %s (the rows world: "
                   "`ai_name` '' today, so ReactorAI, `ReactorAI.cpp:26-32`; EventAI after the rows package); neither, and the world cannot be judged"
                   % (CPP_CLASS, " / ".join(ROWS_CLASSES))),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, sweep_chk + chk, control=True)


def info_reads(tag, extra_why):
    """Piznik picked, GM on, `.npc info` of the selected Piznik, the unit-flag bits read, GM off."""
    acts = [pick(PIZ, every=0.5, mx=16), w(0.5)] + gm_on() + barrier(tag + "g")
    acts += [lua("trtUF = nil return 'uf reset'", "the unit-flag read starts empty"), mark(tag),
             say(".npc info", "FALLBACK, a GM read: his faction and unit flags %s" % extra_why), wait_for("chat", "Unit Flags: ", 20, after=tag), w(0.5), mark(tag + "e")]
    acts += lread(tag + "u", "return trtuf()", "the bits of his unit flags: 0x1000 (PVP) and 0x200 (IMMUNE_TO_NPC)")
    acts += list(GM_OFF)
    return acts


MELEE_ON = A({"melee": True}, "the player holds melee on his target (the runner turns him to it and walks him in)")
MELEE_OFF = A({"melee": False}, "the hold ends and stops the swing")
# `melee = false` stops only a swing the client already sees (it sees it on the server's attack start, about 0.1 s after AttackTarget()):
# the hold ends once the swing is seen, or 2 s after the last press, or at once when no press came.
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")


def no_fight_back(step_mark, end_mark):
    return F(ATTACK_PIZ, "wire", after=step_mark, before=end_mark,
             quote="PZ5: he does not fight back while the event runs (`sn:89-95`, `sn:98-99`): no `%s` in the step; D3" % ATTACK_PIZ)


def piz_alive(step_mark, end_mark):
    return F("hp- %d 0/" % PIZ_ENTRY, "wire", after=step_mark, before=end_mark, premise=True,
             quote="Piznik lives through the step (his death ends the event and fails 1090, `sn:69-75`); otherwise the event is over and the step cannot be "
                   "judged")


def mine_off(step_mark, end_mark):
    return F("attack start by 3999 on %d" % PIZ_ENTRY, "wire", any_=["attack start by 4004 on %d" % PIZ_ENTRY], after=step_mark, before=end_mark,
             premise=True,
             quote="no kobold of the mine itself (a Digger 3999 or an Overlord 4004 the sweep missed, or one a fleeing Geomancer called) takes Piznik on "
                   "(at faction 495 he is their enemy, `fac`); otherwise his clock pauses on a fight the module did not make and the step cannot be judged")


def saw_premise(tag):
    return E("sn saw=yes", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="a kobold of the stage was in front of One (the defender's tick held a living Windshear Vermin, Tunnel Rat or Geomancer within 30 yd); "
                   "otherwise (rows today: no wave came) the stage cannot be judged")


def defend(n, cap, c):
    """One meets the stage's kobolds as a player under the melee hold: the tick keeps a living kobold of the waves as the target and swings in
    reach, until `n` of them died ("X dies."), at most `cap` s."""
    return until("trtdef() return trtK >= %d" % n, every=0.5, mx=int(cap * 2), c=c)


def fight(n, cap, c):
    """The defence of one stage: the GM pick goes, the hold, the tick, the swing settled, the hold ends."""
    return [clear_target(), w(0.5), MELEE_ON, defend(n, cap, c), SWING_SETTLE, MELEE_OFF, w(0.5)]


SAW = "return trtSaw and 'sn saw=yes' or 'sn saw=no'"


def accept_acts():
    """The accept through Piznik's quest dialog; the clock trtAcc is the accept (the module's hook runs at it)."""
    return [pick(PIZ, every=0.5, mx=16), w(0.5),
            click(PIZ_GUID, "the player's click on Piznik opens his quest dialog (a quest giver with one quest)"), w(1),
            until("local r = trtaccept() if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'", every=2, mx=10, mk="acc",
                  c="the player presses Accept on 1090 \"Gerenzo's Orders\" (the clock trtAcc is the accept: the module's hook runs at it)")]


def wave1_seen():
    return [E("seen 3998", "wire", after="acc", within=3, mn=1,
              quote="PZ3: wave 1 comes at once: a Windshear Vermin 3998 is seen within 3 s of the accept (`sn:102-107`, the first out-of-combat update); D1: red "
                    "on a rows world today (no hook, no start script)"),
            E("seen 4001", "wire", after="acc", within=3, mn=1,
              quote="PZ3: and a Windshear Tunnel Rat 4001 with it (`sn:102-107`); D1")]


def cleanup_ore():
    """Not judged: One turns 1090 in at Piznik (his dialog), the quest's own end."""
    acts = [say(HOP, "FALLBACK, cleanup (not judged): the Setup's hop back to Piznik; the fights may have left One at the west end, where a "
                     "straight walk east runs onto a rock spur on the corridor's south side, and the click needs him in reach"), w(3),
            pick(PIZ, every=0.5, mx=16), w(0.5),
            click(PIZ_GUID, "the player's click on Piznik, who ends 1090 (`w0507b`)"), w(1),
            until("return trtturnin() == 'reward'", every=2, mx=12, c="the player completes the quest and takes the reward (not judged); 1092 is not taken"), w(2)]
    acts += lread("q9", "return trtq1090()", "1090 is gone from the log: turned in")
    chk = [E("sn q1090=absent", "lua", after="q9", before="q9e", mn=1, premise=True,
             quote="cleanup: 1090 is turned in and gone from the log, so a rerun starts clean (not a verdict)")]
    return Step("Cleanup", "Cleanup (not judged): One turns 1090 in at Piznik", acts, chk)


def card_ore():
    setup = setup_step("Setup: god mode, one hop to Piznik and the sweep of the mine's kobolds, Piznik alive, full and out of combat, his flags, faction and AI class read (W2)")

    # Accept: the defence starts at the accept. Wave 1 reaches Piznik some 6-8 s after it and two kobolds kill his 532 hp in seconds more,
    # so no GM read comes between the accept and the fight; the faction and the flags are read once wave 1 is dead (they hold to the credit).
    acts = [reset_wave()] + accept_acts()
    acts += fight(2, 35, "One meets the two kobolds of wave 1 on their way, as a player (the melee hold, the tick's pick and swing), until both are dead, "
                         "at most 35 s")
    acts += [hold_until("trtAcc", 4), mark("x1")]
    acts += lread("sw1", SAW, "the premise: a kobold of wave 1 was met")
    chk = wave1_seen() + [
        saw_premise("sw1"),
        E("hp- 3998 0/", "wire", after="acc", before="x1", mn=1, premise=True,
          quote="One's defence killed the Vermin of wave 1 (a player's act, not the module's); otherwise a kobold is left on Piznik, his clock pauses on it "
                "and the later stages cannot be timed"),
        E("hp- 4001 0/", "wire", after="acc", before="x1", mn=1, premise=True, quote="and the Tunnel Rat of wave 1; otherwise cannot judge"),
        piz_alive("acc", "x1"), mine_off("acc", "x1"), no_fight_back("acc", "x1")]
    accept = Step("Accept", "One accepts 1090 through Piznik's dialog: wave 1 comes at once and One meets and kills it before it can kill him (PZ3)", acts, chk,
                  timeout=120)

    acts = info_reads("f1", "with the event running, wave 1 dead")
    acts += lread("qa", "return trtq1090()", "1090 is in the quest log, not failed")
    acts += [hold_until("trtAcc", 50), mark("x2")]
    chk = [E("Faction: 495.", "chat", after="f1", before="f1e", mn=1,
             quote="PZ1: at the accept he takes faction 495 until his respawn (`sn:87`, `Creature.cpp:3406-3410`, `Creature.cpp:2215`): `.npc info` once wave 1 "
                   "is dead says \"Faction: 495.\" (nothing restores it before the credit, `sn:126-128`); D1: rows keep faction 35 today"),
           E("sn uf pvp=1 imm=0", "lua", after="f1u", before="f1ue", mn=1,
             quote="PZ2: at the accept he takes UNIT_FLAG_PVP (0x1000) and drops UNIT_FLAG_IMMUNE_TO_NPC (0x200) (`sn:85-86`): the bits of his unit flags read "
                   "pvp 1, imm 0; D1: rows keep the flags (0x200 set) today"),
           E("sn q1090=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="1090 is in the quest log and neither complete nor failed; otherwise the event is not running and the step cannot be judged"),
           F("seen 3998", "wire", after="s2", before="x2",
             quote="PZ7: no new Vermin before wave 2: the event's clock counts out-of-combat time and wave 2 comes after more than 60 s (`sn:108-114`)"),
           F("seen 4001", "wire", after="s2", before="x2", quote="PZ7: and no new Tunnel Rat before wave 2 (`sn:108-114`)"),
           piz_alive("s2", "x2"), mine_off("s2", "x2"), no_fight_back("s2", "x2")]
    s_fac = Step("Faction", "With wave 1 dead Piznik is faction 495, PVP on and IMMUNE_TO_NPC off; nothing new comes for 50 s after the accept (PZ1, PZ2, "
                 "PZ7's lower bound)", acts, chk)

    # Each later stage hangs on the one before: wave 2 at the accept's 60 s plus wave 1's pause, wave 3 at wave 2 plus 60 s plus wave 2's
    # pause, the credit at wave 3 plus 60 s plus wave 3's pause. The wire wait marks the stage's first line itself; the Lua clock of the
    # stage is stamped a poll later, so the next stage's lower bound stands 3 s short of the 60 s.
    acts = [reset_wave(), hold_until("trtAcc", 59), mark("e60"),
            wait_for("wire", "seen 3998", 50, after="e60", mk="w2", c="wave 2: the first new Vermin after 60 s from the accept, at most 50 s more"),
            lua("trtW2 = GetTime() return 'sn w2 stamp'", "the clock of wave 2")]
    acts += fight(3, 40, "One meets the three kobolds of wave 2 and kills them, at most 40 s")
    acts += [hold_until("trtW2", 48), mark("x3")]
    acts += lread("sw2", SAW, "the premise: a kobold of wave 2 was met")
    chk = [saw_premise("sw2"),
           F("seen 3998", "wire", after="s3", before="e60", quote="PZ7: wave 2 does not come before 60 s after the accept (`sn:108-114`, more than 60000 ms)"),
           F("seen 4001", "wire", after="s3", before="e60", quote="PZ7: and no Tunnel Rat before 60 s"),
           E("seen 3998", "wire", after="e60", within=45, mn=1,
             quote="PZ7: wave 2 comes after more than 60 s of the event's time out of combat (`sn:108-114`): a Vermin is seen within 45 s of the 60 s mark "
                   "(wave 1's fight may pause the clock; One meets it on its way, so the pause is short; the first C++ run measures it); D2: red on a rows world "
                   "until the rows package"),
           E("seen 3998", "wire", after="e60", anchor="seen 3998", plus=0, within=3, mn=2, per_unit=True,
             quote="PZ7: wave 2 is three new summons: two Windshear Vermin (a second at the third spot, `sn:108-114`) within 3 s of the first; D2"),
           E("seen 4001", "wire", after="e60", anchor="seen 3998", plus=0, within=3, mn=1, quote="PZ7: and a Windshear Tunnel Rat with them; D2"),
           F("seen 4003", "wire", after="s3", before="x3", quote="PZ8: no Windshear Geomancer 4003 in wave 2: it comes with wave 3 (`sn:115-121`)"),
           piz_alive("s3", "x3"), mine_off("s3", "x3"), no_fight_back("s3", "x3")]
    s_w2 = Step("Wave 2", "After a minute wave 2 comes: two Vermin and a Tunnel Rat, no Geomancer yet; One kills them (PZ7)", acts, chk, timeout=200)

    acts = [reset_wave(), hold_until("trtW2", 57), mark("e120"),
            wait_for("wire", "seen 4003", 50, after="e120", mk="w3", c="wave 3: the Geomancer, a minute after wave 2, at most 50 s more"),
            lua("trtW3 = GetTime() return 'sn w3 stamp'", "the clock of wave 3")]
    acts += fight(3, 40, "One meets the three kobolds of wave 3 and kills them, at most 40 s")
    acts += [hold_until("trtW3", 48), mark("x4")]
    acts += lread("sw3", SAW, "the premise: a kobold of wave 3 was met")
    chk = [saw_premise("sw3"),
           F("seen 4003", "wire", after="s4", before="e120",
             quote="PZ8: the Geomancer does not come before 60 s of the event's time after wave 2 (`sn:115-121`, more than 120000 ms in all)"),
           F("seen 3998", "wire", after="s4", before="e120", quote="PZ8: and no new Vermin before it"),
           E("seen 4003", "wire", after="e120", within=45, mn=1,
             quote="PZ8: wave 3 comes after more than 120 s of the event's time (`sn:115-121`): a Windshear Geomancer 4003 is seen within 45 s of the mark 57 s "
                   "after wave 2 (wave 2's fight may pause the clock; the first C++ run measures it); D2"),
           E("seen 4003", "wire", after="e120", anchor="seen 3998", plus=0, within=3, mn=1,
             quote="PZ8: the Geomancer comes with a Vermin and a Tunnel Rat, within 3 s of the first (`sn:115-121`); D2"),
           E("seen 4001", "wire", after="e120", anchor="seen 3998", plus=0, within=3, mn=1, quote="PZ8: and the Tunnel Rat; D2"),
           piz_alive("s4", "x4"), mine_off("s4", "x4"), no_fight_back("s4", "x4")]
    s_w3 = Step("Wave 3", "A minute after wave 2, wave 3 comes: a Vermin, a Tunnel Rat and a Geomancer; One kills them (PZ8)", acts, chk, timeout=200)

    acts = [hold_until("trtW3", 56)]
    acts += lread("qp", "return trtq1090()", "1090 is still open 56 s after wave 3: the credit is not early")
    acts += [until("return string.find(trtq1090(), 'complete', 1, true) ~= nil", every=1, mx=50, mk="c",
                   c="the event ends after more than 180 s out of combat (`sn:122-129`): until 1090 reads complete, at most 50 s"), w(1)]
    acts += lread("qc", "return trtq1090()", "PZ9: the quest log's 1090 after the credit")
    acts += lread("qd", "return GetTime() - trtW3 <= 105 and 'sn c=inwindow' or 'sn c=late'", "the credit came within 105 s of wave 3")
    acts += [w(2)]
    acts += info_reads("f2", "after the credit")
    acts += [mark("x5")]
    chk = [E("sn q1090=open", "lua", after="qp", before="qpe", mn=1,
             quote="PZ9: 1090 is not complete before the event's 180 s of out-of-combat time have passed (`sn:122-125`): still open 56 s after wave 3"),
           E("sn q1090=complete", "lua", after="qc", before="qce", mn=1,
             quote="PZ9: after more than 180 s the starter gets 1090 complete (`GroupEventHappens`, `sn:122-125`, `Player.cpp:15977-15992`): the quest log reads it "
                   "complete; D4: rows never complete an event quest (`SpecialFlags` 2)"),
           E("sn c=inwindow", "lua", after="qd", before="qde", mn=1,
             quote="PZ9: and it comes within 105 s of wave 3 (60 s plus the pause of the third fight; the first C++ run measures it); D4"),
           E("Faction: 35.", "chat", after="f2", before="f2e", mn=1,
             quote="PZ10: at the credit the template faction 35 comes back (`sn:126-128`, `Unit.cpp:5565-5574`): `.npc info` says \"Faction: 35.\"; D5"),
           E("sn uf pvp=0 imm=0", "lua", after="f2u", before="f2ue", mn=1,
             quote="PZ10: and PVP is off while IMMUNE_TO_NPC stays off until his respawn (`sn:126-128`, as the code stands): the bits read pvp 0, imm 0; D5"),
           piz_alive("s5", "x5"), mine_off("s5", "x5"), no_fight_back("s5", "x5")]
    s_ore = Step("Ore", "A minute after wave 3 1090 completes, Piznik is faction 35 again and PVP is off (PZ9, PZ10)", acts, chk, timeout=200)

    steps = finish(setup, [accept, s_fac, s_w2, s_w3, s_ore, cleanup_ore()])
    add("sn-piznik-ore", "Gerenzos-Orders",
        "Stonetalon Mountains: One keeps Piznik safe through three waves of Windshear kobolds and 1090 completes (W2, PZ1-PZ3, PZ5, PZ7-PZ10)",
        steps, 330, SETUP_WHY, TRASH_WHY,
        ["Measures W2, PZ1-PZ3, PZ7-PZ10, with PZ5 as a forbid (SHEET 5: Setup, Accept, Faction, Wave 2, Wave 3, Ore, Cleanup). Piznik 4276 (spawn 30013). "
         "FALLBACKs: the hop (in the Setup, and back to Piznik in the not judged Cleanup), god mode, the sweep, and the `.npc info` / `.npc aiinfo` / `.gps` reads. The accept, the defence (the melee hold, the pick of "
         "the waves' kobolds by name, AttackTarget in reach) and the turn-in are a player's. "
         "C++ expected green. Rows expected RED at Accept today (D1: no summon), then at Faction (\"Faction: 35.\", the unit flags keep 0x200); the wire "
         "wait for wave 2 then ends the run, and Wave 2, Wave 3 and Ore read cannot judge. Green after the rows package. "
         "The defence starts at the accept (wave 1 reaches Piznik 6-8 s after it); the faction and flags are read after wave 1. Wave 2 hangs on the accept "
         "(e60 = acc+59), wave 3 on wave 2's first line (e120 = w2+57), the credit on wave 3's: each stage may be late by the pause its fight adds to the "
         "clock (it counts only Piznik's time out of combat, PZ6, D8), 45 s allowed per stage; the first C++ run measures it. The kills are counted from "
         "the client's \"X dies.\" lines of the waves' kobolds. Between the stages One holds still (no kobold of the waves is alive). "
         "RERUN: Piznik lives through this card; run sn-piznik-ore first on a world, then sn-piznik-lost."])


def walk_away():
    """One walks away from Piznik as a player, in the legs of WALK_LEGS along the corridor's floor (a straight line runs onto the rock spur)."""
    acts = []
    for i, leg in enumerate(WALK_LEGS):
        why = ("One walks away as a player, leg %d of %d along the corridor the kobolds came by, to %.1f %.1f" % (i + 1, len(WALK_LEGS), leg[0], leg[1]))
        if i == len(WALK_LEGS) - 1:
            why += ": 15.6 yd from their home, out of their aggro, and he does not fight"
        acts += [A({"walk_to": list(leg)}, why), w(0.5)]
    return acts


def card_lost():
    setup = setup_step("Setup: god mode, one hop to Piznik and the sweep of the mine's kobolds, Piznik alive, full and out of combat, his flags, faction and AI class read (W2)")

    # Lost: One stays by Piznik until both kobolds of wave 1 are fighting him (they take him at 18 yd, before they come within One's 5 yd),
    # then walks away west along their own path (in combat they take no aggro by sight), and the death is waited from the accept.
    acts = accept_acts()
    acts += [wait_for("wire", "attack start by 3998 on %d" % PIZ_ENTRY, 30, after="acc", c="the Vermin of wave 1 takes Piznik on"),
             wait_for("wire", "attack start by 4001 on %d" % PIZ_ENTRY, 30, after="acc", c="and the Tunnel Rat"), w(0.5),
             mark("wk")] + walk_away() + [w(1), mark("wke"),
             wait_for("wire", "hp- %d 0/" % PIZ_ENTRY, 60, after="acc", mk="d", c="Piznik's death, counted from the accept"),
             lua("trtD = GetTime() return 'sn d stamp'", "the clock of the fail: Piznik's death is now"), w(1)]
    acts += lread("qf", "return trtq1090()", "PZ11: the quest log's 1090 right after his death")
    chk = wave1_seen() + [
        E(move_variants(3998)[0], "wire", any_=move_variants(3998)[1:], after="acc", within=5, mn=1,
          quote="PZ4: the Vermin walks by pathfinding to its point (959.93, -261.39), 3.9 yd from Piznik (`sn:63-67`): the wire's move to that point (a tenth "
                "either way) within 5 s of the accept; D2"),
        E(move_variants(4001)[0], "wire", any_=move_variants(4001)[1:], after="acc", within=5, mn=1,
          quote="PZ4: and the Tunnel Rat to the same point (`sn:63-67`); D2"),
        E("attack start by 3998 on %d" % PIZ_ENTRY, "wire", after="acc", within=30, mn=1,
          quote="PZ4: and they fight Piznik (`sn:63-67`, `fac`: 495 is the monsters' enemy): `attack start by 3998 on 4276` within 30 s of the accept; D2"),
        E("attack start by 4001 on %d" % PIZ_ENTRY, "wire", after="acc", within=30, mn=1, quote="PZ4: and `attack start by 4001 on 4276`; D2"),
        F("attack start by 3998 on player", "wire", any_=["attack start by 4001 on player"], after="acc", before="d", premise=True,
          quote="the kobolds of wave 1 never take One on (he waits out of their aggro and walks off once they fight Piznik); otherwise Piznik is not left to "
                "them and the step cannot be judged"),
        E(", reached", "trt", after="wk", before="wke", mn=len(WALK_LEGS), premise=True,
          quote="each of the %d legs of the walk away reached its point (trt.log `walk ... reached X`, one line per leg); a blocked walk may leave One in the "
                "kobolds' aggro, so the step cannot be judged" % len(WALK_LEGS)),
        E("hp- %d 0/" % PIZ_ENTRY, "wire", after="acc", within=60, mn=1, premise=True,
          quote="Piznik dies to the kobolds within a minute of the accept, with no defender (two kobolds against 532 hp, some 15-25 s); otherwise he survives "
                "and the fail cannot be judged"),
        mine_off("acc", "d"),
        no_fight_back("acc", "d"),
        E("sn q1090=failed", "lua", after="qf", before="qfe", mn=1,
          quote="PZ11: his death in the event fails 1090 for the starter (`FailQuest`, `sn:69-75`, `Player.cpp:15398`): the quest log reads it failed "
                "(isComplete -1); D6: red on a rows world until the rows package")]
    s_lost = Step("Lost", "One accepts 1090 and leaves Piznik to wave 1: the kobolds walk to his side and fight him, he does not fight back, he dies and 1090 "
                  "fails (PZ3, PZ4, PZ5, PZ11)", acts, chk, timeout=150)

    acts = [pick(PIZ, every=1, mx=15), w(0.5)]
    acts += lread("pd", "return trtpz()", "the premise: Piznik's corpse is picked")
    acts += [hold_until("trtD", 98), mark("g0")]
    chk = [E("sn pz=dead", "lua", after="pd", before="pde", mn=1, premise=True,
             quote="Piznik is dead (his corpse is picked); otherwise the step cannot be judged"),
           E("gone 3998", "wire", after="g0", within=102, mn=1,
             quote="PZ15: a summon out of combat for 120 s goes (`sn:104-119`, 120000 ms, `TemporarySummon.cpp:101-123`): with Piznik dead the kobolds lose their target, "
                   "and the Vermin is gone 100 to 200 s after his death; D2"),
           E("gone 4001", "wire", after="g0", within=102, mn=1, quote="PZ15: and the Tunnel Rat with it; D2")]
    s_gone = Step("Gone", "The kobolds have no one to fight and time out: gone 100 to 200 s after Piznik's death (PZ15)", acts, chk, timeout=300)

    acts = [hold_until("trtD", 289, mx_extra=60),
            until("if UnitName('target') ~= 'Piznik' then TargetByName('Piznik', true) return false end "
                  "return (not UnitIsDead('target')) and UnitHealthMax('target') > 0 and UnitHealth('target') == UnitHealthMax('target')",
                  every=2, mx=21, mk="r", c="One waits where he is and watches Piznik: alive at full health, from 290 s to 330 s after his death (300 s respawn, `cre`), at most 42 s"),
            w(0.5)]
    acts += lread("qr", "return trtpz()", "PZ12: Piznik as One sees him after the respawn")
    acts += [w(2)]
    acts += info_reads("f3", "after the respawn")
    chk = [E("sn pz=ok full", "lua", after="qr", before="qre", mn=1,
             quote="PZ12: 300 s after his death Piznik respawns (`cre` respawn 300, `Creature.cpp:2215`): alive at full health, 290 to 330 s after it; D6: never reached on a "
                   "rows world today (he is not killed)"),
           E("Faction: 35.", "chat", after="f3", before="f3e", mn=1,
             quote="PZ12: back with his template faction 35, not the event's 495 (`Creature.cpp:2215`)"),
           E("npcFlags: 2.", "chat", after="f3", before="f3e", mn=1, quote="PZ12: and a quest giver again (npc flags 2)"),
           E("sn uf pvp=1 imm=1", "lua", after="f3u", before="f3ue", mn=1,
             quote="PZ12: IMMUNE_TO_NPC is back (`sn:57-61`, `JustRespawned`) and PVP is still on: the accept set it (`sn:85`), only the credit removes it "
                   "(`sn:127`), his death does not (`sn:69-75`) and the respawn does not reload the template's unit flags (`Creature.cpp:2202-2235` "
                   "removes only SKINNABLE); the bits read pvp 1, imm 1 (SHEET 8.2, module defect 7)")]
    s_back = Step("Back", "Piznik respawns after 300 s: faction 35, quest giver, IMMUNE_TO_NPC back, PVP still on (PZ12)", acts, chk, timeout=240)

    acts = list(GM_OFF) + [lua("return trtabandon()", "the player abandons the failed 1090"), w(2)]
    acts += lread("q9", "return trtq1090()", "1090 is gone from the log")
    chk = [E("sn q1090=absent", "lua", after="q9", before="q9e", mn=1, premise=True,
             quote="cleanup: the failed 1090 is abandoned and gone from the log, so a rerun starts clean (not a verdict)")]
    s_clean = Step("Cleanup", "Cleanup (not judged): One abandons the failed 1090", acts, chk)

    steps = finish(setup, [s_lost, s_gone, s_back, s_clean])
    add("sn-piznik-lost", "Gerenzos-Orders",
        "Stonetalon Mountains: One leaves Piznik to the kobolds: he does not fight back, dies, 1090 fails and he returns (W2, PZ3-PZ5, PZ11, PZ15, PZ12)",
        steps, 400, SETUP_WHY, TRASH_WHY,
        ["Measures W2, PZ3-PZ5, PZ11, PZ15, PZ12 (SHEET 5: Setup, Lost, Gone, Back; a Cleanup step is added and not judged). PZ1 and PZ2 are judged in "
         "sn-piznik-ore: here no GM read may come between the accept and the walk away. Piznik 4276 (spawn 30013). "
         "FALLBACKs: the hop, god mode, the sweep and the reads. The accept, the wait by Piznik and the walk away are a player's: One stays at his side "
         "until both kobolds of wave 1 fight him, then walks west along their corridor in three legs (a straight line runs onto a rock spur) to %.1f %.1f "
         "(15.6 yd from their home, out of their 5 yd aggro). "
         "C++ expected green. Rows expected RED at Lost today (D1: no summon); the wire wait for the kobolds' attack then ends the run, and Gone and Back "
         "read cannot judge. Green after the rows package. "
         "The windows count from the accept (the summons' move and attack, the death within 60 s) and from the death (Gone from 98 s after it: the kobolds "
         "time out 120 s after they leave combat; Back from 289 s after it). The first C++ run measures the death's time and the move line's form. Piznik is "
         "dead 5 minutes: run sn-piznik-ore first on a world, then this card; the mine's own kobolds come back 300 s after the Setup, 8 yd and more from "
         "the walk's end." % WALK_AWAY])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Stonetalon-Mountains/sn_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Stonetalon-Mountains/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    for ln in wrap_comment("# ", WORLD_TXT):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "clear"')
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-stonetalon-mountains"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sn"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Stonetalon Mountains"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-stonetalon-mountains/",')
    L.append("]")
    L.append('dungeon = "Stonetalon Mountains"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-stonetalon-mountains/", "rows:20261110180000", "rows:20261117090000", "trt:crates/trt/"]:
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
    L.append("[setup]")
    L.append("quests_absent = [%d]" % QUEST)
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
        if st.timeout:
            L.append("timeout = %d" % st.timeout)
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
    card_ore()
    card_lost()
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
