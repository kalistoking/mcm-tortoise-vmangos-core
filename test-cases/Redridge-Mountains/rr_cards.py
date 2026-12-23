#!/usr/bin/env python
"""The Redridge Mountains test cards: the generator of test-cases/Redridge-Mountains/<subject>/<card>/card.toml (2 cards, ids `rr-*`).

Spec: test-cases/Redridge-Mountains/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan). One file per planned
unit, played on a C++ world (mod-zone-redridge-mountains loaded: i2 / w2) and on a rows world (the module not loaded: i3 / w1). Both cards play
One, the level 60 Human Warrior (`[env] party = ["One"]`, Alliance, alone). `python rr_cards.py` writes the cards; `--check` writes nothing and exits
1 when a file differs. The helpers up to the line `# ==== Redridge pieces` are those of test-cases/Blasted-Lands/bl_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Redridge-Mountains/rr_cards.py"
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





# ==== Redridge pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)
import setup_clear as SC  # noqa: E402  (the Setup's order: the trash sweep, then one hop and the same-level premise)

FLOOR = FL.Floors(os.path.join(HERE, "rr_floor.tsv"), "test-cases/Redridge-Mountains/rr_cards.py", check=CHECK_ONLY)

LEAD = "One"
KEE = "Corporal Keeshan"
KEE_ENTRY = 349
KEE_GUID = 17874
MARRIS = "Marshal Marris"
MARRIS_GUID = 6720
MARRIS_STAND = (-9281.6, -2297.4)  # 2.5 yd from Marshal Marris 6720 (-9284.03 -2298.16), 4.3 yd from WP53 / WP54 where the escort ends
QUEST = 219
SPAWN = (-8756.77, -2187.12, 139.975)  # Keeshan's spawn 17874 (`cre:59`)
# 150 yd south of the spawn on the ground: Keeshan's first 30 s of path (WP1-WP7) go west of the spawn, so the distance to him stays 144-165 yd, over
# the 100 yd of the lost check and inside the 250 yd the map updates. The floor is the server's (FD2).
AWAY = FLOOR.go(0, -8756.8, -2337.1, 161.7, "away: 150 yd south of Keeshan's spawn")
HOME = FLOOR.go(0, -8756.8, -2187.1, 140.0, "home: Keeshan's spawn")
WP1 = (-8769.59, -2185.73)  # `swp:44`, the first point
WP27 = (-8682.46, -2321.69)  # the point after the break outside
CPP_CLASS = "npc_corporal_keeshan_escortAI"
ROWS_CLASSES = ["AggressorAI", "CreatureEventAI"]
MOCK = "start 21008 by %d" % KEE_ENTRY
BASH = "start 11972 by %d" % KEE_ENTRY
ATTACK = "attack start by %d on " % KEE_ENTRY
DEAD = "hp- %d 0/" % KEE_ENTRY  # his death on the wire (One follows him, well inside the tap's 60 yd)
MOVE1 = "move %d walk to %.1f %.1f" % (KEE_ENTRY, WP1[0], WP1[1])
MOVE27 = "move %d walk to %.1f %.1f" % (KEE_ENTRY, WP27[0], WP27[1])
WALK_YD = 2.5  # yd/s: his walk (speed_walk 1 x the base 2.5 yd/s); the path's lengths below are the sums of `swp:44`'s legs
PATH_CAVE = 13.0 + 328.1  # yd: the spawn to WP1, then WP1 to WP26 (341.1 yd of path)
PATH_HOME = 918.5  # yd: WP26 to WP53
# s: text 26 comes 2.5 s (the first point's delay, `esc:519`) + 136 s of walk after the accept with no fight; about 17 orcs of the cave stand
# beyond the sweep (some 10 fights, each up to about 20 s with the first one watched), so the expected is about 300 s and the bound 480 s
CAVE_MAX = 480
# s: from text 26: the 16 s sit + 367 s of walk to WP53, plus about 26 orcs of the valley (the camp at WP29-31, Kazon, WP46-48), expected
# about 550 s, bounded at 900 s
HOME_MAX = 900
# s: Home's walk premise. The step starts at text 27, and Kazon's camp (584, 4463 and its imps, 435, 615) at WP28-29 fights him at once: on C++ the
# first walk after the step's start came 34 s in (i2-20261110-144557 wire 14:55:44.055, the step at 14:55:10), so the old 30 s read cannot judge
HOME_WALK = 60
DEAD_WHY = ("Keeshan stays alive: his death fails 219 (`esc:168-178`; the rows' map event fails on it too) and ends the escort before the step's subject, "
            "so a death reads cannot judge (One clears his fights, FALLBACK; his death on the way, KE17, is not carded)")
ESCORT_EST = 1200  # s: the expected escort is about 1000 s; at the bounds (Cave 480 s, Home 900 s) about 1550 s, inside the card's timeout of 1710 s
WALKED = 25  # yd (2D): One farther than this from the spawn has left the cave with the escort
AOE_HELP = ".aoedamage 50000 40"  # the fight tick's clear of his attackers round One (40 yd: the summoner 4463 and its imps cast from range)

LUA_RR = (
    "trtPat = { ['25'] = 'my wounds are grave', ['26'] = 'fresh air at last', ['27'] = 'Blackrock infestation', "
    "['29'] = 'Marshal Marris, sir', ['30'] = 'thank you for rescuing me' } trtSay = {} "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'CHAT_MSG_SYSTEM' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_MONSTER_SAY' then "
    "if arg2 == 'Corporal Keeshan' then for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) and not trtSay[k] then trtSay[k] = GetTime() end end end "
    "elseif event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "else local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end end) end trtSay = {} return 'watch' end "
    # the monster-say record: has the text been said, and when, against a base time (lo..hi seconds after it)
    "function trtsaid(k) return trtSay[k] ~= nil end "
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'rr say' .. k .. '=none' end if not b then return 'rr say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'rr say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'rr say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    # the quest log's state of 219: open, complete (isComplete 1), failed (isComplete -1), absent
    "function trtq219() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t, l, g, h, c, d = GetQuestLogTitle(i) "
    "if t == 'Missing In Action' then if d == 1 then return 'rr q219=complete' elseif d == -1 then return 'rr q219=failed' end return 'rr q219=open' end end "
    "return 'rr q219=absent' end "
    # Keeshan as One sees him: alive, full health in hit points, within 11 yd, in or out of combat
    "function trtkee() if UnitName('target') ~= 'Corporal Keeshan' then return 'rr kee=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'rr kee=dead' end local h = UnitHealth('target') local m = UnitHealthMax('target') "
    "local f = (m > 0 and h == m) and 'full' or 'hurt' local n = CheckInteractDistance('target', 2) and 'near' or 'far' "
    "local c = UnitAffectingCombat('target') and 'fight' or 'idle' return 'rr kee=ok ' .. f .. ' ' .. n .. ' ' .. c .. ' hp=' .. h .. '/' .. m end "
    "function trtaccept() if QuestFrameDetailPanel:IsVisible() then AcceptQuest() return 'accepted' end "
    "if QuestFrameGreetingPanel:IsVisible() then SelectAvailableQuest(1) return 'greeting' end "
    "if GossipFrame:IsVisible() then SelectGossipAvailableQuest(1) return 'gossip' end return 'none' end "
    "function trtturnin() if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then SelectActiveQuest(1) return 'greeting' end "
    "if GossipFrame and GossipFrame:IsVisible() then SelectGossipActiveQuest(1) return 'gossip' end return 'none' end "
    "function trtabandon() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) "
    "if t == 'Missing In Action' then SelectQuestLogEntry(i) SetAbandonQuest() AbandonQuest() return 'rr abandon=yes' end end return 'rr abandon=none' end "
    # the escort's player: one tick of the follow and the fights. Keeshan stays selected and One follows him. His first fight (the first tick he has
    # a hostile victim) is only watched for ten seconds: the cast checks read it. From then on, whenever he fights, One clears his attackers with
    # the GM's `.aoedamage` round One, at most every 2 s (FALLBACK). A geared level 60 player kills these orcs in a swing or two; the lab's One
    # swings for 60 to 180, and his assist (AssistUnit + AttackTarget, every other tick) did not keep Keeshan alive: four attackers at once (Kazon's
    # camp past WP27: 584, 4463 and its imps 12922, 435, 615) killed him on both worlds (i2-20261110-144557 wire 14:56:18.729 `hp- 349 0/1538`,
    # i3-20261110-144557 wire 14:56:45.492), which fails 219 (`esc:168-178`). The command hits only what One may attack (`IsValidAttackTarget`),
    # never Keeshan (faction 10, the escortee).
    "function trtkt() local now = GetTime() if UnitName('target') ~= 'Corporal Keeshan' then TargetByName('Corporal Keeshan', true) return false end "
    "if UnitIsDead('target') then return false end "
    "if trtSay['26'] and not trtSay['27'] then local c = UnitAffectingCombat('target') if trtBT and (c or trtBC) then trtBF = trtBF + (now - trtBT) end trtBT = now trtBC = c end "
    "local f = UnitExists('targettarget') and UnitCanAttack('player', 'targettarget') and not UnitIsDead('targettarget') "
    "if f then trtF = trtF or now end "
    "if trtF and now - trtF >= 10 and (f or UnitAffectingCombat('target')) and now - (trtAoe or 0) >= 2 then trtAoe = now "
    "SendChatMessage('" + AOE_HELP + "', 'SAY') end "
    "FollowUnit('target') return false end "
    # the escort ended early: 219 failed in the quest log (his death or One beyond 100 yd), so a loop that waits for his next text stops
    "function trtlost() return string.find(trtq219(), 'failed', 1, true) ~= nil end "
    # the break's fight clock: seconds Keeshan fought between text 26 and text 27, counted by the help ticks (a gap between two ticks counts
    # when either end saw him fighting, so it errs long)
    "trtBF = 0 trtBT = nil trtBC = false "
    "return 'rr helpers'")

K_SELF_PICK = lua("TargetUnit('player') return 'self'", "the GM command's target is One himself (the sweep acts round the selection's caster)")
SELF_PICK = K_SELF_PICK
GM_OFF = [say(".gm off", "One is a player again: the accept, the follow, the fights and the turn-in are a player's"), w(1),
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
            lua("if not (trtGX and trtGY and trtGZ) then return 'rr %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'rr %s ok ' .. t end return 'rr %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def walked(tag, why):
    """One's own place during the escort, read as a player's `.gps` (GM off: the command asks the account's level, not GM mode): farther
    than WALKED yd (2D) from Keeshan's spawn is 'rr <tag> walked'. Sets trtWalked. An unanswered `.gps` is 'noread' (cannot judge)."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "One's own place: the `.gps` reads the selection, One"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: One's place, the premise that the escort left the cave"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then return 'rr %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "trtWalked = d > %d return 'rr %s ' .. (trtWalked and 'walked' or 'home') .. ' d=' .. string.format('%%.1f', d)"
                % (tag, SPAWN[0], SPAWN[1], WALKED, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("rr %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def lread(tag, code, what):
    return [mark(tag), lua(code, what), w(1), mark(tag + "e")]


WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: i2 / w2, mod-zone-redridge-mountains loaded: Keeshan's escort AI and the accept hook) and on a rows "
             "world (rows run: i3 / w1, the module not loaded: the rows package rr-rows). The world picks the mode; the card neither cleans nor switches it, and "
             "the Setup records Keeshan's AI class as the world proof (W2). Lead faction: One, the level 60 Human Warrior, Alliance, alone, no bots, because the "
             "content is Alliance: quest 219 is for the Alliance races only (RequiredRaces 589), Keeshan and Marshal Marris are Stormwind (faction 12), Lakeshire "
             "is an Alliance town and the texts are in Common; a Horde lead could not take the quest. God mode keeps One alive. "
             "Quote keys: rr = modules/mod-zone-redridge-mountains/src/redridge_mountains.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, swp = "
             "sql/base/tw_world_script_waypoint.sql:44, w0510 = sql/database_updates/world/20260510092659_world.sql, w0507 = "
             "sql/database_updates/world/20260507165648_world.sql, cre = sql/base/tw_world_creature.sql:59; the lines are those of the SHEET. The quest is absent "
             "before the run (the harness's quests_absent). Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")
TRASH_WHY = ("one `.aoedamage 5000 40` at Keeshan's spawn kills the ten Blackrock orcs within 40 yd, so the accept comes out of combat (the C++ refuses to start the "
             "escort while he fights, `esc:470-474`); the orcs on the path are the escort's and stay")
GONE_HOLD = 4  # s: the lost card's `gone` window ends this long after the fail's read (the read's 1 s + 3 s): the client's 2 s fade and 2 s of margin
SWEEP_LOST = 65  # yd: the lost card's sweep; the closest unit it leaves is 24.7 yd from the path's first 50 yd (17873), past an orc's aggro reach
TRASH_WHY_LOST = ("one `.aoedamage 5000 %d` at Keeshan's spawn kills the Blackrock orcs within %d yd: the accept comes out of combat (`esc:470-474`), and no orc "
                  "reaches him in the first 50 yd of his path (the 40 yd sweep leaves orc 17872 41.4 yd from the spawn, 2.9 yd from his fifth leg), because "
                  "the lost check runs only while he is out of combat (`esc:307-327`) and a fight would hold the fail past its window" % (SWEEP_LOST, SWEEP_LOST))
SETUP_WHY = ("the fixed cost of an escort run: one hop to the subject (no game_tele names the cave), god mode, the sweep, the premises and the AI read")


def setup_step(text, r=40):
    """SHEET 5.1 Setup: god mode, the hop to Keeshan and the sweep of r yd (one hop), the same-level premise, Keeshan alive / full / near / idle, his
    npc flags, W2."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_RR, "the card's Lua helpers: the monster-say record, the quest log, the follow and fight tick"),
            lua("return trtwatch()", "the monster-say record and the `.gps` parse are armed"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    sweep, _ = SC.aoe_at(K, ".go creature %d" % KEE_GUID,
                         "FALLBACK, setup: the one hop to Corporal Keeshan in the Blackrock cave (no game_tele names the place); `.go creature` stands One beside him", r, 5000, "c",
                         settle=8, quick=True)
    acts += sweep
    acts += here("sp", SPAWN[0], SPAWN[1], SPAWN[2], 15, "the place read after the hop: One on Keeshan's level, within pull reach")
    acts += [w(3, "the sweep's deaths settle and Keeshan leaves combat"), pick(KEE, every=0.5, mx=16), w(0.5)]
    acts += lread("v0", "return trtkee()", "Keeshan: alive, full health in hit points, within 11 yd of One, out of combat")
    acts += barrier("gb")
    acts += [mark("ni"), say(".npc info", "FALLBACK, a GM read: his flags and faction before the accept"), wait_for("chat", "npcFlags: ", 20, after="ni"), w(0.5), mark("nie"),
             mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the selected Keeshan, the world proof"),
             wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie"),
             clear_target(), w(0.5)] + list(GM_OFF) + [mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on Keeshan's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre:59`); otherwise cannot judge"),
           E("rr kee=ok full near idle", "lua", after="v0", before="v0e", mn=1, premise=True,
             quote="the sweep left Keeshan alive at full health (`UnitHealth` equal to `UnitHealthMax`: real hit points; the line records h/max), within 11 yd of One and out "
                   "of combat; otherwise the accept would come in combat (`esc:470-474`) or the sweep hit him, and the card cannot be judged"),
           E("npcFlags: 2.", "chat", after="ni", before="nie", mn=1, premise=True,
             quote="before the accept Keeshan is a quest giver (npc flags 2, `w0510:2487`); otherwise cannot judge"),
           E(CPP_CLASS, "chat", any_=ROWS_CLASSES, after="ai", before="aie", mn=1, premise=True,
             quote="W2: Keeshan answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `rr:129-132`, `CreatureAISelector.cpp:44-46`) or %s (the rows world: "
                   "EventAI since the dated update 20261110170000; AggressorAI, `AggressorAI.cpp:25-32`, on a world without it); neither, and the world cannot be judged"
                   % (CPP_CLASS, " / ".join(ROWS_CLASSES))),
           E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)"),
           FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=True)


def accept_step(follow, text):
    """KE1-KE4: the accept through Keeshan's quest dialog, text 25, faction 10, npc flags 0, his first move. `follow`: One follows him afterwards."""
    acts = [lua("return trtwatch()", "the monster-say record is armed again at the accept"), pick(KEE, every=0.5, mx=16), w(0.5),
            click(KEE_GUID, "KE1: the player's click on Keeshan opens his quest dialog (a quest giver with one quest)"), w(1),
            until("local r = trtaccept() if r == 'accepted' then trtAcc = GetTime() end return r == 'accepted'", every=2, mx=10, mk="acc",
                  c="the player presses Accept on 219 \"Missing In Action\" (the clock trtAcc is the accept: the module's hook runs at it)"), w(0.5),
            hold_until("trtAcc", 3)]
    acts += gm_on()
    acts += barrier("gb1")
    acts += [mark("f1"), say(".npc info", "FALLBACK, a GM read at the accept + 3 s: his faction and npc flags"),
             wait_for("chat", "npcFlags: ", 20, after="f1"), w(0.5), mark("f1e")]
    acts += lread("q25", "return trtsayat('25', trtAcc, -1, 3)", "KE1: text 25 in the monster-say record, within 3 s of the accept")
    acts += lread("qa", "return trtq219()", "219 is in the quest log, not complete")
    acts += list(GM_OFF)
    if follow:
        acts += [pick(KEE, every=0.5, mx=16), w(0.5), lua("FollowUnit('target') return 'rr follow'", "One follows Keeshan as a player does (FollowUnit)")]
    acts += [hold_until("trtAcc", 7), w(0.5)]
    chk = [E("rr say25=ok", "lua", after="q25", before="q25e", mn=1,
             quote="KE1: at the accept of 219 Keeshan says text 25, \"my wounds are grave\" (`rr:138-140`, broadcast text 25): the client's monster-say record holds it within 3 s "
                   "of the accept; D1: rows say it from the start script of 219 (dated update 20261110170000)"),
           E("Faction: 10.", "chat", after="f1", before="f1e", mn=1,
             quote="KE2: he takes the escortee faction 10 until his respawn (`rr:141`, `Creature.cpp:2215`): `.npc info` at the accept + 3 s says \"Faction: 10.\"; D1: rows "
                   "set it in the start script"),
           E("npcFlags: 0.", "chat", after="f1", before="f1e", mn=1,
             quote="KE3: his npc flags go to 0, so there is no second accept while he walks (`esc:513`): `.npc info` says \"npcFlags: 0.\"; D1: rows clear them in the start script"),
           E("rr q219=open", "lua", after="qa", before="qae", mn=1, premise=True,
             quote="219 is in the quest log and neither complete nor failed after the accept; otherwise the accept did not happen and the step cannot be judged"),
           E(MOVE1, "wire", after="acc", within=6, mn=1,
             quote="KE4: within 6 s of the accept he walks (not runs) to the first point of `script_waypoint` 349, -8769.6 -2185.7 (`rr:142`, `Start(false, ...)`, `esc:26-46` "
                   "the first point after 2.5 s, `esc:519`, `swp:44`): wire `%s`; D2: rows start the path from the start script; this is the premise of every later step" % MOVE1)]
    return Step("Accept", text, acts, chk)


def cleanup_step_escort():
    """Not judged: One turns 219 in at Marshal Marris (his dialog, the first reward)."""
    # A lost escort (219 failed) is abandoned, and One is put beside Marris: the walk below is capped at 150 yd, so the click stopped both first runs
    # far from him ("creature 6720 not streamed within 5 s", i2-20261110-144557 and i3-20261110-144557) and left the failed 219 in the log.
    acts = [lua("if trtlost() then trtabandon() SendChatMessage('.gm on', 'SAY') SendChatMessage('.go creature %d', 'SAY') SendChatMessage('.gm off', 'SAY') "
                "return 'rr clean=lost' end return 'rr clean=done'" % MARRIS_GUID,
                "FALLBACK: a lost escort is abandoned and One is put beside Marshal Marris (`.go creature`), so the rest of the cleanup can run"), w(4),
            A({"walk_to": [MARRIS_STAND[0], MARRIS_STAND[1]]}, "the player steps up to Marshal Marris (WP53 is 6.8 yd from him, past a click's reach)"),
            pick(MARRIS, every=0.5, mx=16), w(0.5),
            click(MARRIS_GUID, "the player's click on Marshal Marris, who ends 219 (`w0507b:203`)"), w(1),
            until("return trtturnin() == 'reward'", every=2, mx=12, c="the player completes the quest and takes the first reward (not judged)"), w(2)]
    acts += lread("q9", "return trtq219()", "219 is gone from the log: turned in")
    chk = [E("rr q219=absent", "lua", after="q9", before="q9e", mn=1, premise=True,
             quote="cleanup: 219 is turned in and gone from the log, so a rerun starts clean (not a verdict)")]
    return Step("Cleanup", "Cleanup (not judged): One turns 219 in at Marshal Marris", acts, chk)


def card_escort():
    setup = setup_step("Setup: god mode, one hop to Corporal Keeshan and the sweep of the cave's orcs, Keeshan alive, full and out of combat, his npc flags and AI class read (W2)")
    accept = accept_step(True, "One accepts 219 through Keeshan's dialog: text 25, faction 10, npc flags 0, his first move (KE1-KE4)")

    acts = [until("trtkt() return trtsaid('26') or trtlost() or GetTime() - trtAcc > %d" % CAVE_MAX, every=0.5, mx=(CAVE_MAX + 30) * 2,
                  c="One follows Keeshan through the cave until he says text 26 at the break outside, at most %d s from the accept (the clock, not the ticks), "
                    "or until 219 failed. Each tick: One follows him; the first fight he has is only watched for 10 s (the casts of KE11 / KE12 are read "
                    "from it); after that, whenever he fights, FALLBACK: One clears his attackers with `%s` (the lab's One swings too weakly to keep him "
                    "alive)" % (CAVE_MAX, AOE_HELP)), w(0.5)]
    acts += lread("qc", "return trtq219()", "219 is still open after the cave (One stayed within 100 yd)")
    chk = [E("move 349 walk to", "wire", after="s2", within=20, mn=1, premise=True,
             quote="Keeshan walks his path in the step's first 20 s (a wire walk of 349 near One); otherwise the escort never started and "
                   "the step cannot be judged"),
           E(MOCK, "wire", anchor=ATTACK, plus=0, within=7, mn=1,
             quote="KE11: in his first fight Keeshan casts Mocking Blow 21008 on his victim 5 s in (`rr:109-115`, `Reset` `rr:64-68`; One only follows for 10 s): wire `%s` within 7 s "
                   "of his first `attack start by 349`; D6: rows cast it from a combat timer" % MOCK),
           E(BASH, "wire", anchor=ATTACK, plus=0, within=10, mn=1,
             quote="KE12: and Shield Bash 11972 8 s in (`rr:117-123`): wire `%s` within 10 s of the same `attack start`; D6: rows cast it from a combat timer" % BASH),
           F("rr q219=failed", "lua", after="s2", before="qce",
             quote="KE16: One stays within 100 yd of him and the quest does not fail in the cave (`esc:214-243`, `esc:307-327`)"),
           F(DEAD, "wire", after="s2", before="qce", premise=True, quote=DEAD_WHY)]
    s_cave = Step("Cave", "One follows Keeshan through the cave and helps in his fights: Mocking Blow and Shield Bash in the first fight, 219 stays open (KE11, KE12, KE14)",
                  acts, chk, timeout=CAVE_MAX + 60)

    # The orcs at the break (Kazon 584 and the 435/615 packs) attack Keeshan during his 16 s sit; the face, the shot and the
    # place read take 6 to 8 s with no help, and he died there on w1 and w2 (w1-20261110-151805 wire 15:25:48 to 15:27:17,
    # w2-20261110-151805 wire 15:25:21). One help tick between each action keeps the fallback on.
    KT_WHY = "One helps Keeshan between the actions of the break (the fallback fires once he has fought 10 s)"
    acts = [mark("b"), lua("trtkt() return 'rr kt'", KT_WHY), pick(KEE, every=0.5, mx=16), lua("trtkt() return 'rr kt'", KT_WHY), w(0.5), FACE,
            lua("CameraZoomOut(10) FlipCameraYaw(40) return 'zoom yaw'", "a face sets its own camera distance; out again right before the shot, and the camera "
                "turned 40 degrees round One, so One's body does not hide Keeshan (behind One it did, w1 and w2-20261110-155157 shots/01-b+3.png)"), w(1),
            A({"shot": "b+3"}, "KE5: Keeshan sitting at the break outside, by eyes (he sits 16 s from text 26; this is about 6 s in)"),
            lua("FlipCameraYaw(-40) return 'yaw back'", "the camera back behind One"), lua("trtkt() return 'rr kt'", KT_WHY)]
    acts += walked("ow", "the premise: One has left the cave with the escort (the break outside is 140 yd from the spawn)")
    acts += [until("trtkt() return trtsaid('27')", every=0.5, mx=120,
                   c="One follows on: Keeshan sits at WP26 for 16 s of no fight (`swp:44`), then stands up and says text 27, at most 60 s"),
             w(0.5)]
    acts += lread("sy26", "return trtsayat('26', trtAcc, 0, %d)" % CAVE_MAX, "KE5: text 26 in the monster-say record, within the card's window of the accept")
    acts += lread("sy27", "return trtsayat('27', trtSay['26'], 14, 20 + trtBF + (trtBF > 0 and 5 or 0)) .. ' fight=' .. string.format('%.1f', trtBF)",
                  "KE6: text 27 14 to 20 s after text 26, plus the seconds he fought in the break and 5 s for his walk back to the point after a fight")
    chk = [E("rr ow walked", "lua", after="ow", before="owe", mn=1, premise=True,
             quote="One stands more than %d yd (2D) from Keeshan's spawn at the step's start: the escort left the cave; otherwise the step "
                   "cannot be judged" % WALKED),
           E("rr say26=ok", "lua", after="sy26", before="sy26e", mn=1,
             quote="KE5: at WP26 (the break outside, %.0f yd of path from the spawn) he sits and says text 26, \"fresh air at last\" (`rr:90-94`, `swp:44` wait 16000): the monster-say "
                   "record holds it within %d s of the accept (%.0f s of walk at %.1f yd/s plus the first point's 2.5 s, plus the cave's fights); D3: rows from the path's point 26"
                   % (PATH_CAVE, CAVE_MAX, PATH_CAVE / WALK_YD, WALK_YD)),
           E("rr say27=ok", "lua", after="sy27", before="sy27e", mn=1,
             quote="KE6: leaving WP26 for WP27 he says text 27, \"The Blackrock infestation is thick\", and stands up (`rr:74-78`): 14 to 20 s after text 26 (the wait is 16 s), "
                   "longer by the seconds he fought in the break and 5 s for the walk back after a fight (the C++ counts the wait only out of combat, `ScriptedEscortAI.cpp` "
                   "about line 248; the rows' clock holds while he is a victim, data flag 0x80); `fight=` in the line is that count; D3"),
           F("move 349 walk to", "wire", after="b", within=8, quote="KE5: he sits at the break: no walk of his for 8 s after the step's start (text 26 is about 3 s before it)"),
           E(MOVE27, "wire", anchor="The Blackrock infestation is thick", anchor_log="chat", plus=0, within=3, mn=1,
             quote="KE6: and his walk resumes with text 27: wire `%s`, the move to WP27 (`swp:44`), within 3 s of the chat's text 27; D3" % MOVE27),
           EYES("b+3", "KE5: Keeshan sits (the sit stand state) at the break outside, One near him; read by eyes"),
           F("rr q219=failed", "lua", after="s3", before="sy27e", quote="KE16: 219 has not failed at the break outside"),
           F(DEAD, "wire", after="s3", before="sy27e", premise=True, quote=DEAD_WHY)]
    s_out = Step("Outside", "At the break outside Keeshan sits and speaks (text 26), then stands and speaks (text 27) and walks on (KE5, KE6)", acts, chk)

    acts = [lua("trtHs = GetTime() return 'rr home clock'", "the step's clock: a world where the escort never left the cave (Outside read One home) ends this step after %d s; an unread place does not end it" % (HOME_WALK + 5)),
            until("trtkt() if trtsaid('29') or trtlost() then return true end if trtWalked == false then return GetTime() - trtHs > %d end " % (HOME_WALK + 5) +
                  "return GetTime() - (trtSay['26'] or trtHs) > %d" % HOME_MAX, every=0.5, mx=(HOME_MAX + 30) * 2, mk="h",
                  c="One follows and helps on the long way down the valley to Lakeshire until Keeshan says text 29 at WP53, at most %d s after text 26, or until "
                    "219 failed (the loop no longer idles to the bound after a lost escort)" % HOME_MAX),
            lua("trtH = GetTime() return 'rr clock'", "the clock of the end: Keeshan's text 29 is now"), w(1.5)]
    acts += lread("qh", "return trtq219()", "KE7: 219 is complete in the quest log")
    acts += [until("return trtsaid('30')", every=1, mx=12, c="text 30 comes with the move to WP54, 4 s after text 29"), w(0.5)]
    acts += lread("sy29", "return trtsayat('29', trtSay['26'], 0, %d)" % HOME_MAX, "KE7: text 29 within %d s of text 26" % HOME_MAX)
    acts += lread("sy30", "return trtsayat('30', trtSay['29'], 3, 7)", "KE8: text 30 3 to 7 s after text 29")
    acts += [hold_until("trtH", 15), mark("he")]
    chk = [E("move 349 walk to", "wire", after="s4", within=HOME_WALK, mn=1, premise=True,
             quote="Keeshan walks on down the valley in the step's first %d s (a wire walk of 349 near One; Kazon's camp at WP28-29 fights him right after the break, "
                   "30 s were too short on C++: the first walk came 34 s in, i2-20261110-144557); otherwise the escort stopped before the subject and the step "
                   "cannot be judged" % HOME_WALK),
           F(DEAD, "wire", after="s4", before="he", premise=True, quote=DEAD_WHY),
           E("rr say29=ok", "lua", after="sy29", before="sy29e", mn=1,
             quote="KE7: at WP53 (%.0f yd of path after the break) he says text 29, \"Marshal Marris, sir ... reporting for duty\" (`rr:95-99`, no target): within %d s of text 26 "
                   "(16 s of sit and %.0f s of walk at %.1f yd/s, plus the valley's fights); D4: rows from the path's point 53" % (PATH_HOME, HOME_MAX, PATH_HOME / WALK_YD, WALK_YD)),
           E("rr q219=complete", "lua", after="h", within=4, mn=1,
             quote="KE7: and 219 is complete in the quest log by 3 s after text 29: `GroupEventHappens` on the escort's player (`rr:99`, `Player.cpp:15977-15992`); D4: rows complete the "
                   "event quest at point 53 (`SpecialFlags` 2)"),
           E("rr say30=ok", "lua", after="sy30", before="sy30e", mn=1,
             quote="KE8: leaving WP53 for WP54, 4 s later, he says text 30, \"Brave $c, thank you for rescuing me\" (`rr:79-82`, `swp:44`): 3 to 7 s after text 29; D4"),
           E("gone 349", "wire", after="h+5", within=9, mn=1,
             quote="KE9: after WP54's 4 s the path ends: he disappears (`esc:252-283`, `DisappearAndDie`): wire `gone 349` 5 to 14 s after text 29 (the destroy about 8 s "
                   "after it, and the tap writes `gone` when the client's 2 s fade ends), One standing at Marshal Marris; D4")]
    s_home = Step("Home", "One brings Keeshan to Lakeshire: text 29 and 219 complete, text 30, then he is gone (KE7, KE8, KE9)", acts, chk, timeout=HOME_MAX + 120)

    steps = finish(setup, [accept, s_cave, s_out, s_home, cleanup_step_escort()])
    add("rr-keeshan-escort", "Missing-In-Action",
        "Redridge Mountains: One escorts Corporal Keeshan from the Blackrock cave to Lakeshire and turns in Missing In Action (W2, KE1-KE9, KE11, KE12, KE14)",
        steps, ESCORT_EST, SETUP_WHY, TRASH_WHY,
        ["Measures W2, KE1-KE9, KE11, KE12, KE14 (SHEET 5: Setup, Accept, Cave, Outside, Home, Cleanup). Keeshan 17874, Marshal Marris 6720. "
         "FALLBACKs: the hop, god mode, the sweep, and the `.npc info` / `.npc aiinfo` / `.gps` reads. The accept, the follow, the "
         "step up to Marris and the turn-in are a player's; the fights are the GM's `.aoedamage` round One once Keeshan has fought 10 s (FALLBACK: the lab's "
         "One is too weak to keep him alive). "
         "C++ and rows (dated update 20261110170000) both expected green. Keeshan's death is a premise of Cave, Outside and Home (cannot judge, not red), and the "
         "walks end at once on a failed 219; the Cleanup abandons a failed 219 and puts One beside Marris. The windows come from the path (`swp:44`): %.0f yd to WP26 "
         "and %.0f yd on to WP53 at %.1f yd/s, %.0f s and %.0f s of walk without a fight; the bounds (%d s from the accept to text 26, %d s from text 26 to text 29) leave "
         "room for the cave's and the valley's orcs, and the first C++ run took 373 s to text 26. RERUN: run rr-keeshan-lost first on the same world; Keeshan returns 30 s "
         "after he is gone."
         % (PATH_CAVE, PATH_HOME, WALK_YD, PATH_CAVE / WALK_YD, PATH_HOME / WALK_YD, CAVE_MAX, HOME_MAX)])


def card_lost():
    setup = setup_step("Setup: god mode, one hop to Corporal Keeshan and the sweep of the cave's orcs (%d yd: none reaches his first legs), Keeshan alive, full and out of "
                       "combat, his npc flags and AI class read (W2)" % SWEEP_LOST, r=SWEEP_LOST)
    accept = accept_step(False, "One accepts 219 through Keeshan's dialog: text 25, faction 10, npc flags 0, his first move (KE1-KE4)")

    acts = [w(3, "Keeshan's walk goes on: the next move line comes inside the window below"),
            say(".gm on", "FALLBACK, the way away (SHEET DECISIONS 3): One out of the cave 150 yd in a moment; a player's hearth or a run does the same"), w(1),
            say(AWAY, "FALLBACK, setup of the fail: 150 yd south of the spawn, over the 100 yd of the lost check and inside the 250 yd the map updates"), w(0.5), mark("l"),
            say(".gm off", "One is a player again; the lost check reads One's distance and life"), w(1),
            until("return string.find(trtq219(), 'failed', 1, true) ~= nil or string.find(trtq219(), 'complete', 1, true) ~= nil", every=1, mx=11, mk="lf",
                  c="the lost check runs every 5 s out of combat (`esc:307-327`): until 219 reads failed, at most 11 s")]
    acts += lread("qf", "local r = trtq219() trtFailed = string.find(r, 'failed', 1, true) ~= nil return r", "KE16: the quest log's 219 after the lost check")
    # The server fails 219 and destroys Keeshan in one tick (`esc:316-318`, `ResetEscort` `esc:332-345`, `DestroyForNearbyPlayers`), but the wire tap
    # writes `gone` only when the client's 2 s fade of the destroyed unit ends (trt wire.rs, `the_guids_own`): on C++ the quest log read failed at
    # 14:38:42.099 and `gone 349` came at 14:38:43.898, 0.8 s after the old window's end qfe (i2-20261110-143542). The window now runs from the port
    # to GONE_HOLD s after the fail's read.
    acts += [w(GONE_HOLD - 1, "the client's fade of the destroyed Keeshan ends before the window's end"), mark("qg")]
    chk = [E("move 349 walk to", "wire", after="s2", before="l", mn=1, premise=True,
             quote="Keeshan is walking when One goes: a wire move of 349 between the step's start and the port; otherwise the step cannot be judged"),
           E("rr q219=failed", "lua", after="l", before="qfe", mn=1,
             quote="KE16: One is 150 yd away, so the lost check (the player beyond 100 yd, out of combat, every 5 s) fails 219 within 10 s of the port (`esc:214-243`, `esc:307-327`, "
                   "`esc:168-178`, `Player.cpp:15994-16008`): the quest log reads it failed (isComplete -1); D5: rows fail it from their own lost check"),
           E("gone 349", "wire", after="l", before="qg", mn=1,
             quote="KE16: and the failed escort goes home and disappears at once (`esc:318`, `ResetEscort` `esc:332-345`, `DisappearAndDie`): wire `gone 349` from the port "
                   "to %d s after the fail's read: the server destroys him in the fail's tick, and the tap writes `gone` when the client's 2 s fade ends (One at 150 yd "
                   "still sees him: the map updates to about 250 yd); D5" % GONE_HOLD),
           F("rr q219=complete", "lua", after="l", before="qfe", quote="KE16: a lost escort does not complete the quest"),
           F(ATTACK, "wire", after="s2", before="qfe", premise=True,
             quote="Keeshan has no fight from the step's start to the fail's read: the lost check runs only while he is out of combat (`esc:307-309`), so a fight would hold "
                   "the fail past its window; with one, the step cannot be judged (the %d yd sweep leaves no orc within reach of his first legs)" % SWEEP_LOST)]
    s_away = Step("Away", "One is 150 yd away from Keeshan: the quest fails (KE16)", acts, chk)

    acts = lread("ab", "trtBk = GetTime() return trtFailed and 'rr away=failed' or 'rr away=none'", "premise of the step: the quest failed in Away")
    acts += [A({"walk_to": [round(SPAWN[0], 1), round(SPAWN[1], 1)]}, "the player walks back to Keeshan's spawn; Keeshan went home when the quest failed and is back 30 s after he was gone (`cre:59` respawn 30)"),
             until("if UnitName('target') ~= 'Corporal Keeshan' then TargetByName('Corporal Keeshan', true) return false end return CheckInteractDistance('target', 4) and not UnitIsDead('target')",
                   every=2, mx=15, c="Keeshan is picked within 30 yd, at most 30 s"),
             lua("if not (UnitName('target') == 'Corporal Keeshan' and CheckInteractDistance('target', 4)) then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') "
                 "SendChatMessage('.gm off', 'SAY') return 'rr back=fallback' end return 'rr back=walked'" % HOME,
                 "FALLBACK: the walk did not bring One to him (a blocked leg): the spawn by `.go xyz`, then the player again"), w(4),
             pick(KEE, every=1, mx=15), w(0.5)]
    acts += gm_on()
    acts += barrier("gb2")
    acts += [mark("f2"), say(".npc info", "FALLBACK, a GM read: his faction and npc flags after the fail"), wait_for("chat", "npcFlags: ", 20, after="f2"), w(0.5), mark("f2e"),
             hold_until("trtBk", 61)]
    chk = [E("rr away=failed", "lua", after="ab", before="abe", mn=1, premise=True,
             quote="the quest failed in the step before; otherwise Keeshan never left and the step cannot be judged"),
           E("seen 349 hp", "wire", after="s3", within=60, mn=1,
             quote="KE10: 30 s after he is gone he is back at his spawn (`cre:59` respawn 30, `esc:180-195`): wire `seen 349 hp` within 60 s of the step's start, One walking back; D5"),
           E("Faction: 12.", "chat", after="f2", before="f2e", mn=1,
             quote="KE10: back with his template's faction 12, not the escortee's 10 (`esc:180-195`, `Creature.cpp:2215`)"),
           E("npcFlags: 2.", "chat", after="f2", before="f2e", mn=1,
             quote="KE10: and a quest giver again (npc flags 2)")]
    s_back = Step("Back", "One walks back to the spawn: Keeshan is there again, faction 12 and a quest giver (KE10)", acts, chk)

    acts = list(GM_OFF) + [lua("return trtabandon()", "the player abandons the failed 219"), w(2)]
    acts += lread("q9", "return trtq219()", "219 is gone from the log")
    chk = [E("rr q219=absent", "lua", after="q9", before="q9e", mn=1, premise=True,
             quote="cleanup: the failed 219 is abandoned and gone from the log, so a rerun starts clean (not a verdict)")]
    s_clean = Step("Cleanup", "Cleanup (not judged): One abandons the failed 219", acts, chk)

    steps = finish(setup, [accept, s_away, s_back, s_clean])
    add("rr-keeshan-lost", "Missing-In-Action",
        "Redridge Mountains: One leaves Corporal Keeshan 150 yd behind: the escort is lost, 219 fails and Keeshan comes back (W2, KE1-KE4, KE16, KE10)",
        steps, 180, SETUP_WHY, TRASH_WHY_LOST,
        ["Measures W2, KE1-KE4, KE16, KE10 (SHEET 5: Setup, Accept, Away, Back; a Cleanup step is added and not judged). Keeshan 17874. FALLBACKs: the hop, god mode, the "
         "sweep (%d yd here, not 40: the lost check skips a fighting Keeshan, and orc 17872 stands 2.9 yd from his fifth leg), "
         "the reads, and the port away by `.go xyz` 150 yd south of the spawn (SHEET DECISIONS 3; a player's run or hearth does the same), and a `.go xyz` home if the walk back is blocked. "
         "C++ and rows (dated update 20261110170000) both expected green. The port comes about 16 s after the accept and not 4 s (the Accept's reads end about 12 s after it, then 4 s to the port); "
         "Keeshan is then 10 to 20 yd along his first legs, and with no orc left near them the fail comes at the next 5 s check, within 10 s of the port. KE10's window "
         "counts from Back's start (about 8 s after the port, 26 s before the respawn), 60 s long; the walk back is about 150 yd (151 on the first runs, over the walk's "
         "150 yd cap) and a blocked or skipped walk ends on the `.go xyz` home. The `gone` of Away is the client's 2 s fade after the destroy, which comes in the fail's tick. RERUN: Keeshan returns 30 s after he is gone; run this card first on a world, then rr-keeshan-escort." % SWEEP_LOST])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Redridge-Mountains/rr_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Redridge-Mountains/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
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
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-redridge-mountains"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "rr"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Redridge Mountains"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-redridge-mountains/",')
    L.append("]")
    L.append('dungeon = "Redridge Mountains"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-redridge-mountains/", "rows:20261110170000", "rows:20261110175000", "trt:crates/trt/"]:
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
    card_lost()
    card_escort()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
    DIRTY.extend(FLOOR.finish())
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
