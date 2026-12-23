#!/usr/bin/env python3
"""Generate the Undercity test cards (Sylvanas gossip, Sylvanas fight) from test-cases/Undercity/SHEET.md.

Run `python -I test-cases/Undercity/uc_cards.py` to write the cards, `--check` to verify they are up to date.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Undercity/uc_cards.py"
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


CHECK_ORDER = ["expect", "forbid", "any", "without", "eyes", "forbid_err", "new_only", "log", "anchor_on", "anchor_log", "after",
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


def FERR(after, quote="a console error while the card plays", new_only=False):
    d = {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}
    if new_only:
        d["new_only"] = True
    return ordered(d)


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








# ==== Undercity pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "uc_floor.tsv"), "test-cases/Undercity/uc_cards.py", check=CHECK_ONLY)

SYL = "Lady Sylvanas Windrunner"
S_ENTRY, S_GUID = 10181, 32039
VARI = 2425
SYL_AT = (1290.41, 316.247, -57.2376)  # her spawn 32039 (`cre`), o 1.309, still, respawn 86400 s
# The spots are measured in 3D against every unit that could join (`cre`, the floors from uc_floor.tsv). A unit's sight aggro is its
# detection range less the level gap, centre to centre (`Creature.cpp:2070-2117`, `ScriptedAI.cpp:29`); a NO_AGGRO unit's ReactorAI
# and an EventAI's out-of-combat guard call add both bounding radii (`ReactorAI.cpp:39-52`, `CreatureEventAI.cpp:1405-1409`).
# Sharlindra 2227 (NO_AGGRO | SUMMON_GUARD, 18 yd + 0.5 + 0.306) calls a guard at 18.8 yd; Varimathras 2425 aggroes at 22 yd and
# calls at 21.5 yd; Sir Malory Wheeler 15007 (faction 412, hostile to the Alliance, level 61) aggroes at 21 yd.
FIGHT_XY = (1295.5, 309.0)  # 9.0 yd south-east of her, on the dais steps (floor -59.06, |dz| 1.8): Varimathras 25.7, Sharlindra 21.3, Malory 28.1, the Dreadguard 33824 34.4 yd
RANGE2_XY = (1308.0, 320.0)  # the second leg, 9 yd north-east of RANGE_XY on the same -60.08 platform: the fight spot 16.6, her spawn 18.0, Varimathras 24.3, Sharlindra 30.5, the Dreadguards 41959 35.0 and 33824 43.4, Malory 43.7 yd
RANGE_XY = (1304.0, 312.0)  # 9 yd east of the fight spot on the -60 platform, clear of the tall object at (1300-1305, 303-308): her spawn 14.5, Varimathras 26.9, Sharlindra 27.8, Malory 35.1, the Dreadguards 33824 35.6 and 41959 37.9 yd
AWAY_XY = (1420.0, 284.0)  # the Clean hop: the ring walk east of the Royal Quarter, 134 yd from her (beyond the fight's view, so a rerun's hop sees her Skeletons and guard anew), no spawn within 39 yd
Q_NONE = 80800
ITEM_IN, ITEM_OUT = 83020, 83024
QUESTS = (5961, 80728, 41841, 80727)

CLS_SYL = ("boss_sylvanasAI", ["AggressorAI", "CreatureEventAI"])

HOP_FIGHT = FLOOR.go(0, FIGHT_XY[0], FIGHT_XY[1], -59.0, "the fight spot: 9 yd south-east of Sylvanas, 25.7 yd from Varimathras, 21.3 yd from Sharlindra, under .gm on")
HOP_AWAY = FLOOR.go(0, AWAY_XY[0], AWAY_XY[1], -62.2, "the Clean hop: the ring walk 134 yd east of her")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-undercity loaded: Sylvanas's combat AI boss_sylvanasAI and her gossip hooks) and on a "
    "rows world (rows run: i3 / w1, the module not loaded: Sylvanas is an AggressorAI with melee alone and the core's own gossip window, until the rows update 20261111210000 "
    "(SHEET 8.2 R1), which is applied on all five worlds, so a rows world now runs the rows: her combat as the EventAI events 1018101-1018105 and the Fade script 1018102, her window as menu 1018130). The world picks the mode; the card neither cleans nor switches it, and the Setup records her AI class as the world proof (W2: "
    "`.npc aiinfo`, boss_sylvanasAI on C++, CreatureEventAI on rows). "
    "Quote keys: uc = modules/mod-zone-undercity/src/undercity.cpp, ldr = src/mod_zone_undercity_loader.cpp, w0510 = "
    "sql/database_updates/world/20260510092659_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, cre = sql/base/tw_world_creature.sql, "
    "st = sql/base/tw_world_spell_template.sql, it = sql/database_updates/world/20260505222630_world.sql, gmo = sql/base/tw_world_gossip_menu_option.sql; "
    "the lines are those of the SHEET. "
    "Setup is the shortest legal way to the subject: god mode, one hop to the subject, the same-level premise, the AI read and the premises. GM is used only "
    "for the hops, the reads and the FALLBACK item moves; every dialog read and every fight is played with GM off: a GM skips the gossip conditions "
    "(`Player.cpp:14045-14235`), and a GM in GM mode is sent what a player is not and the client drops it only at the next visibility pass about 2 s after "
    "`.gm off` (`GameObject.cpp:1278-1284`), so no wire window starts earlier than that. A quest's server state is read by `.quest status <id>` "
    "(\"Quest ID: N - [COMPLETE]\", `Commands.cpp:4276`; for a quest with no template \"Quest N not found.\"), never by `.quest complete`, which leaves spell-cast "
    "counters at 0. The exact texts of the client's gossip window, the quest titles and counts, the combat-log speaker strings and the guard's text are "
    "unverified until a first run records them (SHEET lab point 2); the judged reads are the dialog kind, the option count, `.quest status`, the bag scan "
    "(benilla has no GetItemCount) and the wire `start <id> by <entry>`, `spell <id> by <entry>`, `seen <entry>` and `attack start by` records. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. `depends` holds the rows update 20261111210000; no step carries `expect_fail`.")
SETUP_WHY = "the fixed cost of a run: god mode, one hop to the subject, the same-level premise, the AI read (W2) and the premises"
TRASH_WHY_GOSSIP = ("Undercity is the Horde's own city (the guards are friendly to a Horde seat) and the seat is level 60: nothing hostile stands within the reach "
                    "of the subject (SHEET 4, 1.2); nothing is swept")
TRASH_WHY_FIGHT = ("no trash stands in her 20 yd sight from the landing spot; the hostiles near her are Varimathras (a named boss, 518000 hp, not trash, "
                   "17.5 yd north of her, 25.7 yd from the spot; he joins at the GM-off reveal on both worlds and is recorded, not judged), Sharlindra (21.3 yd, her "
                   "guard call reaches 18.8 yd), Sir Malory Wheeler (28.1 / 35.1 yd, aggro 21 yd) and the Royal Dreadguards (the nearest 33824 at 34.4 yd), kept out of "
                   "reach by the spots (SHEET 1.2) and read as premises (on the walk no `attack start` by 15007 or 13839); an AoE clear is not played: it would hit her and Varimathras")

LUA_UC = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') trtW:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtW:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end return 'watch' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the dialog as the client has it: which frame, the option count, the available- and active-quest counts of a gossip window
    "function trtdlg() if GossipFrame and GossipFrame:IsVisible() then return 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then return 'quest' end return 'none' end "
    "function trtopen() return trtdlg() ~= 'none' end "
    "function trtnopt() local t = { GetGossipOptions() } return math.floor(table.getn(t) / 2) end "
    # benilla's GetGossipAvailableQuests / GetGossipActiveQuests give two values per quest (title, level)
    "function trtnavail() local t = { GetGossipAvailableQuests() } return math.floor(table.getn(t) / 2) end "
    "function trtnact() local t = { GetGossipActiveQuests() } return math.floor(table.getn(t) / 2) end "
    "function trtread() local d = trtdlg() local o, a, v = 0, 0, 0 if d == 'gossip' then o = trtnopt() a = trtnact() v = trtnavail() end "
    "return 'uc dlg=' .. d .. ' opts=' .. o .. ' act=' .. a .. ' avail=' .. v .. ' o1=' .. tostring((GetGossipOptions())) end "
    "function trtclose() local r = 'none' if GossipFrame and GossipFrame:IsVisible() then CloseGossip() r = 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then CloseQuest() r = 'quest' end return 'uc closed ' .. r end "
    # Sylvanas as the client has her: health against the maximum, and whether she is in combat
    "function trthp() if UnitName('target') ~= 'Lady Sylvanas Windrunner' then return 'uc hp=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'uc hp=dead' end local h, m = UnitHealth('target'), UnitHealthMax('target') "
    "return 'uc hp=' .. ((m > 0 and h >= m) and 'full' or ('low ' .. h .. '/' .. m)) .. ' combat=' .. (UnitAffectingCombat('target') and 'yes' or 'no') end "
    # how far she stands from the player, as the client has it: benilla's CheckInteractDistance 3 is 10 yd and 4 is 30 yd (1 or nil)
    "function trtrange() if UnitName('target') ~= 'Lady Sylvanas Windrunner' then return 'uc range=wrong ' .. tostring(UnitName('target')) end "
    "local n, f = CheckInteractDistance('target', 3), CheckInteractDistance('target', 4) "
    "return 'uc range=' .. ((f and not n) and 'ok' or 'off') .. ' in10=' .. tostring(n) .. ' in30=' .. tostring(f) end "
    # the player's auto-attack state (trtSwing by PLAYER_ENTER/LEAVE_COMBAT): AttackTarget() toggles the swing, so trtswing() starts it only when it is off
    "function trtswing() if not trtSF then trtSF = CreateFrame('Frame') trtSF:RegisterEvent('PLAYER_ENTER_COMBAT') trtSF:RegisterEvent('PLAYER_LEAVE_COMBAT') "
    "trtSF:SetScript('OnEvent', function() trtSwing = (event == 'PLAYER_ENTER_COMBAT') end) end "
    "if not trtSwing then AttackTarget() end return 'uc swing=' .. tostring(trtSwing) end "
    "return 'uc helpers'")

GM_OFF = [say(".gm off", "the player is a player again: the dialogs, the pull and the fight are a player's"), w(1),
          say(".gm visible on", "the player is visible first: a unit sees him as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names the player: `.quest status` / `.additem` / `.gps` take the server's selection, himself")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
OPEN = ("local g = GossipFrame and GossipFrame:IsVisible() local q = QuestFrame and QuestFrame:IsVisible() "
        "return (g or q) and true or false")
SWING = lua("return trtswing()", "the swing: AttackTarget() only while the swing is off (it toggles; the melee hold alone starts none)")
MELEE_ON = A({"melee": True}, "the player holds melee on her")
MELEE_OFF = A({"melee": False}, "the hold ends and the swing stops, as a player's does")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def at(var, secs, mk):
    """The card's clock: hold until `secs` seconds after the stamp, then set the mark a window hangs on (a wait_for cannot place a window).
    The hold polls every 0.25 s, so the mark is at most a quarter second late."""
    return [hold_until(var, secs, every=0.25), mark(mk)]


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def status_read(tag, qid, what):
    """The server's own quest state: the player selects himself, `.quest status <id>` answers "Quest ID: N - [<state>]" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def here(tag, at_, near, why):
    """The player's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    x, y, z = at_
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the GM `.gps` reads the selection, himself"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the player's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'uc %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'uc %s ok ' .. t end return 'uc %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("uc %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def aiinfo_read():
    """W2: `.npc aiinfo` on the selected Sylvanas, the class the premise of every C++ / rows expectation."""
    return [mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the selected Sylvanas, the world proof"),
            wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie")]


def aiinfo_checks():
    cls = CLS_SYL
    return [E(cls[0], "chat", any_=cls[1], after="ai", before="aie", mn=1, premise=True,
              quote="W2: Sylvanas answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `uc:151-154`, `CreatureAISelector.cpp:44-46`) or %s (the rows world: "
                    "the rows' EventAI, `CreatureEventAI`); neither, and the world cannot be judged" % (cls[0], " / ".join(cls[1]))),
            E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def hop(guid, name, why):
    return [say(".go creature %d" % guid, "FALLBACK, setup: the hop to %s (%s)" % (name, why)), w(8)]


def click_read(tag, guid, what):
    """The player's click, the wait for a dialog (at most 2 s), then the read of the dialog."""
    return [mark(tag), click(guid, "the player's click on %s" % what),
            until(OPEN, every=0.5, mx=4, c="a dialog opens within 2 s of the click"),
            lua("return trtread()", "the dialog as the client has it: kind, option count, available- and active-quest counts (unverified until a first run)"),
            w(1), mark(tag + "e")]


def close_dialog():
    return [lua("return trtclose()", "the player closes the dialog (no accept)"), w(0.5)]


def zoom_shot(name, why):
    return [mark(name), lua("CameraZoomOut(10) return 'zoom'", "a face sets its own camera distance; out again right before the shot"), A({"shot": name}, why)]


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


# ---------------------------------------------------------------------------------------------------------------- uc-sylvanas-gossip
def card_gossip():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_UC, "the card's Lua helpers: the dialog read, the bag scan, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += hop(S_GUID, "Sylvanas in the Royal Quarter", "no game_tele names the place; `.go creature` stands Orko at her: friendly ground, nothing hostile to a Horde seat")
    acts += here("sp", SYL_AT, 15, "the place read after the hop: Orko on her level, within reach")
    acts += pick_unit(SYL) + aiinfo_read()
    acts += status_read("q0", Q_NONE, "GO3's premise: 80800 has no template, the reply is \"Quest 80800 not found.\"")
    for i, q in enumerate(QUESTS, 1):
        acts += status_read("qr%d" % i, q, "recorded only: Orko's state of %d (open check 3: which quests she is offered)" % q)
    acts += lread("i0", "return 'uc item=' .. trtcount(%d) .. ' out=' .. trtcount(%d)" % (ITEM_IN, ITEM_OUT), "GO3's premise: the bags hold neither 83020 nor 83024")
    acts += [SELF, w(0.5),
             lua("local r = 'none' if trtcount(%d) > 0 then SendChatMessage('.additem %d -1', 'SAY') r = 'in' end "
                 "if trtcount(%d) > 0 then SendChatMessage('.additem %d -1', 'SAY') r = r .. 'out' end return 'uc item cleared ' .. r" % (ITEM_IN, ITEM_IN, ITEM_OUT, ITEM_OUT),
                 "FALLBACK, setup: a parchment or a response left by an earlier run goes (the selection is the player himself)"), w(1.5)]
    acts += lread("i1", "return 'uc item=' .. trtcount(%d) .. ' out=' .. trtcount(%d)" % (ITEM_IN, ITEM_OUT), "the premise read again after the fallback")
    acts += [NO_TARGET, w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [here_check("sp", "same-level: the hop put Orko on her level (|dz| < 3 yd) within 15 yd (2D) of her spawn 32039 (`.go creature`, `cre`); otherwise cannot judge")]
    chk += aiinfo_checks()
    chk += [E("Quest %d not found." % Q_NONE, "chat", after="q0", before="q0e", mn=1, premise=True,
              quote="GO3's premise: 80800 has no template on either world (`Commands.cpp:4228-4250`, string 471 \"Quest %%u not found.\"); if a world answers a state, the quest exists, "
                    "the Revantusk branch is live and the SHEET must be redone for it, so the run cannot be judged"),
            E("uc item=0 out=0", "lua", after="i1", before="i1e", mn=1, premise=True,
              quote="GO3's premise: neither 83020 nor 83024 is in the bags before the card; otherwise a parchment of an earlier run says nothing about the option"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to Sylvanas, her AI class read (W2), quest 80800 absent, no parchment in the bags", acts, chk, control=True)

    # Window: GO1.
    acts = click_read("k", S_GUID, "Sylvanas (GM off)") + close_dialog()
    chk = [E("uc dlg=gossip", "lua", any_=["uc dlg=quest"], after="k", before="ke", mn=1,
             quote="GO1: a click on Sylvanas opens a dialog within 2 s (`uc:167-170`: her quest menu and the default text, `Player.cpp:14406-14415`; on a rows world the core's window, "
                   "menu 0 adds no line, `gmo:52`, D6): the gossip window, or the quest window if the client shows one offered quest alone, the kind is recorded"),
           E("opts=0", "lua", after="k", before="ke", mn=1,
             quote="GO1: and no gossip option in it (`uc:164`: the Revantusk option is not added, GO3; the rows' menu has none either): the option count is 0 (benilla's `GetGossipOptions()` gives two values per option, `trtnopt`; the SHEET's `GetNumGossipOptions()`). The count of "
                   "available quests (open check 3: 5961 and 80728 if Orko has neither done) and the active ones are in the same Lua line, recorded and not judged until a first run says what the client counts")]
    s_window = Step("Window", "Orko clicks Sylvanas with GM off: a dialog opens, and it has no option (GO1)", acts, chk)

    # Parchment: GO3.
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".additem %d" % ITEM_IN, "FALLBACK, setup of the step: the Well Sealed Parchment 83020 by GM (the world gives it from no source, `it:21673`)"), w(1.5), NO_TARGET, w(0.5)]
    acts += list(GM_OFF)
    acts += lread("ip", "return 'uc item=' .. trtcount(%d) .. ' out=' .. trtcount(%d)" % (ITEM_IN, ITEM_OUT), "GO3's premise: the parchment is in the bags")
    acts += click_read("k2", S_GUID, "Sylvanas with the parchment in the bags") + close_dialog()
    chk = [E("uc item=1 out=0", "lua", after="ip", before="ipe", mn=1, premise=True,
             quote="GO3's premise: 83020 is in the bags and 83024 is not before the click; otherwise the option's absence says nothing about the item's part of the gate"),
           E("uc dlg=gossip", "lua", any_=["uc dlg=quest"], after="k2", before="k2e", mn=1,
             quote="GO3: with 83020 held a click on Sylvanas still opens a dialog (`uc:162-172`)"),
           E("opts=0", "lua", after="k2", before="k2e", mn=1,
             quote="GO3: and still no Revantusk option: the option count is 0 (benilla's `GetGossipOptions()` gives two values per option, `trtnopt`; the SHEET's `GetNumGossipOptions()`), because the gate needs quest 80800 incomplete too (`uc:164`, `Player.cpp:15886-15895`: QUEST_STATUS_NONE for "
                   "an unknown quest; rows: condition 1018120 false for the same reason), D7")]
    s_parch = Step("Parchment", "Orko holds the Well Sealed Parchment and clicks Sylvanas: still no Revantusk option, the branch is dead (GO3)", acts, chk)

    # Clean.
    acts = [say(".gm on"), w(1), SELF, w(0.5), say(".additem %d -1" % ITEM_IN, "FALLBACK, cleanup: the parchment goes, so the next run starts from none"), w(1.5), NO_TARGET, w(0.5)]
    acts += lread("ic", "return 'uc item=' .. trtcount(%d) .. ' out=' .. trtcount(%d)" % (ITEM_IN, ITEM_OUT), "the cleanup's read: the bags hold no parchment") + list(GM_OFF)
    chk = [E("uc item=0 out=0", "lua", after="ic", before="ice", mn=1, premise=True, quote="cleanup: the parchment is gone for the next run (not a verdict)")]
    s_clean = Step("Clean", "Cleanup (not judged): the parchment is removed so a rerun starts from none", acts, chk)

    steps = finish(setup, [s_window, s_parch, s_clean])
    add("uc-sylvanas-gossip", "Sylvanas-Gossip", "Undercity: Orko clicks Lady Sylvanas Windrunner: her window, and the Revantusk option that never shows (W2, GO1, GO3)",
        steps, 70, SETUP_WHY, "n/a", TRASH_WHY_GOSSIP, {}, False, "Orko", ["Orko"], [
            "Measures W2, GO1, GO3 (SHEET 5: Setup, Window, Parchment, Clean; Sylvanas 32039, the quest 80800, the items 83020 and 83024). Lead faction: Orko, the level 60 Orc "
            "Warrior, Horde, alone, no bots (a Horde lead plays alone), because Sylvanas is the Forsaken's queen, faction 118, friendly to the Horde only, and her quests are Horde "
            "quests (5961 RequiredRaces 434); Rogo would do the same, Orko is the default Horde lead. The clicks and the closes are a player's, GM off; the reads are GM's. Every "
            "window hangs on a mark set by the act (k, k2) and ends inside its step. The Revantusk branch (GO3-GO7) is dead on both worlds: quest 80800 is in no quest_template, so "
            "`uc:164` is never true and the card measures that absence (the Setup's \"Quest 80800 not found.\" is its premise: a world where the quest exists makes the run nelze "
            "posoudit and the SHEET must be redone). The scene, the flags, the item swap and the five lines (GO4-GO7) are unreachable and are not read. Orko's state of 5961, 80728, "
            "41841 and 80727 and the dialog's available- and active-quest counts are recorded in the logs (open check 3), not judged: the client's counts and texts are unverified "
            "until a first run. "
            "KNOWN FAILS: none declared. The rows update 20261111210000 (SHEET 8.2 R1) is applied on every world, so every step is expected green on both modes; the rows' menu 1018130 and its option under condition 1018123 must read the same as the module's window (this card is the proof that they do). "
            "The card changes nothing on her and may run beside any card except the fight. "
            "Not covered: the E and U rows (SHEET 3): a GM's click (GO2, GM only), the select, the item swap and the lines (GO4-GO8), her quests' flow (GO9)."])


# ---------------------------------------------------------------------------------------------------------------- uc-sylvanas-fight
ATT_ANY = "attack start by %d on " % S_ENTRY
ATT = ATT_ANY + "player ["  # on One alone
SP = "spell %d by %d"
ST = "start %d by %d"
HIT = "Lady Sylvanas Windrunner hits you"
# Her melee as the combat log has it (1.12 GlobalStrings: a hit, a crit, a miss, and "attacks. You dodge / parry / block"); the strings are unverified until a first run.
HIT_ANY = ["Lady Sylvanas Windrunner crits you", "Lady Sylvanas Windrunner misses you", "Lady Sylvanas Windrunner attacks. You"]


def sp(spell):
    return SP % (spell, S_ENTRY)


def stt(spell):
    return ST % (spell, S_ENTRY)


def card_fight():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_UC, "the card's Lua helpers: the dialog read, her health read, the range read, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            mark("hp"), say(HOP_FIGHT, "FALLBACK, setup: the hop to the fight spot 9 yd south-east of Sylvanas, GM on (her pull is not yet possible)"), w(8)]
    acts += here("sp", SYL_AT, 15, "the place read after the hop: One on her level, within reach (2D to her spawn)")
    acts += pick_unit(SYL) + aiinfo_read()
    acts += lread("hq", "return trthp()", "she is whole and out of combat before the pull (her health and combat state as the client has them)")
    acts += [NO_TARGET, w(0.5), mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on her level (|dz| < 3 yd) within 15 yd (2D) of her spawn 32039 (`.go xyz`, `cre`); otherwise cannot judge")]
    chk += aiinfo_checks()
    chk += [E("uc hp=full combat=no", "lua", after="hq", before="hqe", mn=1, premise=True,
              quote="the fight's premise: she is out of combat with full health before the pull (an earlier run's fight or another player's has ended); otherwise her timers do not "
                    "count from this pull and the run cannot be judged"),
            F("seen 6412", "wire", any_=["seen 7980"], after="hp", before="su", premise=True,
              quote="the fight's premise: no Skeleton 6412 and no Deathguard Elite 7980 is seen after the hop (SHEET 5.1: an earlier run's Summon Skeleton lasts 240 s, the guard 2 min; "
                    "the Clean hop is 134 yd off, beyond the view, so the hop shows whatever is still up); otherwise a fight run before has not ended and the counts of SY5 and SY16 cannot be judged"),
            F("attack start by %d on " % VARI, "wire", after="s0", before="su", premise=True,
              quote="the Setup's premise: Varimathras 2425, 25.7 yd from the spot, does not attack while One is a GM (he joins at the GM-off reveal, recorded in the fight)"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the fight spot 9 yd south-east of Sylvanas, her AI class (W2), she is whole, no Skeleton and no guard about", acts, chk, control=True, timeout=90)

    # Pull: SY1, SY16. The clock is stamped as soon as her attack line comes: the wait comes before the pick, so the stamp does not lag by the pick. The step
    # ends at a+6.5, well before her first Multi-Shot (a+10), which the Volleys step reads as its own anchor.
    acts = [mark("g"), say(".gm off", "the player is a player again: the pull is his own"), w(1), say(".gm visible on", "the player is visible: she sees him as she sees any player"),
            wait_for("wire", ATT, 12, after="g"), mark("a"),
            lua("trtA = GetTime() return 'uc stamp'", "the clock of the fight: a, the first `attack start by 10181 on player [` (One), stamped within a poll of the line")]
    acts += [w(1.5), pick(SYL, every=0.5, mx=16), w(0.5), FACE, MELEE_ON, SWING, hold_until("trtA", 6.5)]
    chk = [E(ATT, "wire", after="g", within=8, mn=1,
             quote="SY1: Sylvanas aggroes the Alliance player in her 20 yd by sight once the GM is off and starts to attack him (`uc:138`, `ScriptedAI` sight aggro; `CreatureEventAI` on rows): wire "
                   "`attack start by 10181 on player [` in g..g+8 (the SHEET's g+2..g+6 with the two seconds of the GM mode's visibility pass inside the wait; an earlier line would be a real aggro)"),
           E(HIT, "combat", any_=HIT_ANY, after="g", anchor=ATT, plus=0, within=6, mn=2,
             quote="SY1: and she melees One: two of her swings in the combat log in a..a+6, a hit, a crit, a miss or a dodge / parry / block (`uc:138`; the first runs had three in a..a+6 on "
                   "both worlds)"),
           E("seen 7980", "wire", after="g", anchor=ATT, plus=0, within=3, mn=1,
             quote="SY16: at her aggro the guard call (`SUMMON_GUARD`, `Creature.cpp:3558-3559`, `GuardMgr.cpp:413-450`): a Deathguard Elite 7980 is seen in a..a+3 (the text \"Intruders\" is "
                   "unverified; a missing guard with \"no charge left\" is a lab note, not the module's, SHEET lab point 3); D12: the same on both worlds")]
    s_pull = Step("Pull", "The GM is off: Sylvanas aggroes One by sight and melees him, and her guard comes (SY1, SY16)", acts, chk, timeout=90)

    # Volleys: SY2-SY6. Every window reads from her own first Multi-Shot in the step (m), not from the client's clock: a client hitch delays the client's
    # marks, but the gaps between her own lines stay hers (the first runs, rows / C++: m+4.5 / 4.5 Black Arrow, m+10.1 / 10.7 Multi-Shot, m+14.6 / 15.9
    # Summon, m+19.5 / 19.7 Black Arrow, m+22.1 / 22.0 Multi-Shot after its cast).
    MS = sp(20735)
    acts = [MELEE_ON, SWING, hold_until("trtA", 43), MELEE_OFF]
    chk = [E(MS, "wire", after="s2", within=7, mn=1,
             quote="SY2: Multi-Shot 20735 at 10 s (`uc:64`, `uc:119-128`): wire `spell 20735 by 10181` within 7 s of the step's start (a+6.5; mark m, the step's anchor); D1: on rows "
                   "event 1018104"),
           E(MS, "wire", after="s2", anchor=MS, plus=9, within=4, mn=1,
             quote="SY2: and again 10 s later, in m+9..m+13 (`uc:127`); D1"),
           E(stt(20733), "wire", after="s2", anchor=MS, plus=3.5, within=3, mn=1,
             quote="SY3: Black Arrow 20733 starts at 15 s, a 2 s cast (`uc:63`, `uc:108-117`, `st:16389`): wire `start 20733 by 10181` in m+3.5..m+6.5 (mark b); D1: on rows event 1018103"),
           E(sp(20733), "wire", after="s2", anchor=stt(20733), plus=1.5, within=1.3, mn=1,
             quote="SY3: and the cast lands 2 s later: wire `spell 20733 by 10181` in b+1.5..b+2.8 (its range is Self Only, so no range or sight check stops it, `st:16389`); D1"),
           E(sp(20464), "wire", after="s2", anchor=MS, plus=13, within=4.5, mn=1,
             quote="SY5: Summon Skeleton 20464 at 25 s (`uc:60`, `uc:85-91`): wire `spell 20464 by 10181` in m+13..m+17.5 (mark s); D1: on rows event 1018101"),
           E("seen 6412", "wire", after="s2", anchor=sp(20464), plus=0, within=3, mn=3, per_unit=True,
             quote="SY5: and three Skeletons 6412 are seen in s..s+3 (`st:16154`: SUMMON_GUARDIAN 6412, base points 2, three of them, 240 s); D1"),
           E(stt(20733), "wire", after="s2", anchor=MS, plus=18, within=4.5, mn=1,
             quote="SY4: the collision at 30 s: Black Arrow is due again (`uc:108-117`): `start 20733 by 10181` in m+18..m+22.5 (mark b2); D1"),
           E(MS, "wire", after="s2", anchor=MS, plus=20, within=6, mn=1,
             quote="SY4: Multi-Shot is due in the same second: it fires before the cast if its timer ran out first, else it fails on `IS_CASTING`, retries on every update and fires when "
                   "the cast ends (`uc:119-128`, `CreatureAI.cpp:128-170`): `spell 20735 by 10181` in m+20..m+26 (the first runs: right after the cast, m+22 on both worlds); D1, D2"),
           F(MS, "wire", after="s2+16", anchor=stt(20733), plus=0, within=1.5,
             quote="SY4: and none while the cast runs, b2..b2+1.5 (the retry fails on `IS_CASTING`; b2 is the first Black Arrow start 16 s or more into the step, the first one comes "
                   "about 8 s in); D1, D2"),
           F(sp(20463), "wire", after="s2", before="e2",
             quote="SY6: no Shoot 20463 by 10181 from the step's start to its end (a+6.5..a+43) with One in her melee, and she chases him: its 5 yd minimum range fails the "
                   "cast and the timer stays expired (`uc:130-136`, `CreatureAI.cpp:111-119`); D9. One's hold ends at a+43 and he stands: she stays in her melee")]
    s_volleys = Step("Volleys", "The fight goes on: Multi-Shot every 10 s, Black Arrow every 15 s, Summon Skeleton at 25 s, the collision at 30 s, no Shoot in melee (SY2-SY6)", acts, chk, timeout=120)

    # Fade: SY7, SY5 again, SY8, SY9, SY10 and SY11 (eyes). One stands and does not swing: the fear runs her off and he does not chase her; he picks and
    # faces her only for the shot after the pause. Every window reads from her own Fade line (f, a wait on the wire), in this one step.
    acts = [wait_for("wire", sp(20672), 15, after="s3"), mark("f"), lua("trtF = GetTime() return 'uc fade stamp'", "the clock of the shots: her Fade line, stamped within a poll"),
            hold_until("trtF", 0.6)] + zoom_shot("uc_fade", "SY10: her Fade, eyes: a shot at about f+1, she runs off invisible")
    acts += [hold_until("trtF", 5), pick(SYL, every=0.5, mx=8), w(0.3), FACE, hold_until("trtF", 6.2)]
    acts += zoom_shot("uc_after", "a record, not judged: at about f+6 she stands where the fear's end brought her back, by One (One has not moved, so the shot cannot show the chase; SY11 is judged in Range)") + [hold_until("trtF", 10.5)]
    chk = [E(sp(20672), "wire", after="s3", within=10, mn=1,
             quote="SY7: Fade 20672 at 50 s, after the Summon when both fall in one update (`uc:61`, `uc:93-106`): wire `spell 20672 by 10181` within 10 s of the step's start (a+44; mark f); D1: "
                   "on rows event 1018102"),
           E(sp(20464), "wire", after="s3", before="f+6.5", mn=1,
             quote="SY5: Summon Skeleton again, 25 s after the first (`uc:85-91`): either in the Fade's update and before it, or in the first update after the pause, "
                   "before its Black Arrow (`uc:69-80`: the pause returns before the timers; the Summon timer is re-armed to 25 s in the update it fires, so its second "
                   "expiry falls one update after the Fade's whenever the first Summon's overshoot is the larger, the C++ run i1 10:22:55.305, f+4.96): `spell 20464 by "
                   "10181` from the step's start to f+6.5 (the mark f is up to a poll late; the pause's own forbid below keeps f+0.5..f+4.5 clear); D1"),
           F(stt(20733), "wire", any_=[MS, sp(20463), sp(20464)], after="s3", anchor=sp(20672), plus=0.5, within=4,
             quote="SY8: the faded pause, 5 s with no cast (`uc:71-80`): no `start 20733`, `spell 20735`, `spell 20463` or `spell 20464 by 10181` in f+0.5..f+4.5; D3: on rows COMBAT_HOLD"),
           F(HIT, "combat", any_=HIT_ANY, after="s3", anchor=sp(20672), plus=0.5, within=4,
             quote="SY8: and no melee swing by her on One in f+0.5..f+4.5 (`uc:71-73`: no melee in the pause; the Skeletons', the guard's and Varimathras's swings are not hers, the string "
                   "names her, and they give the window its combat lines); D3"),
           E(stt(20733), "wire", after="s3", anchor=sp(20672), plus=4.5, within=2.5, mn=1,
             quote="SY9: after the pause Black Arrow starts at once, its timer is 0 (`uc:101-104`, `uc:108-117`): wire `start 20733 by 10181` in f+4.5..f+7 (mark b3); D3, D4: the rows' "
                   "release script casts it at f+5, the same"),
           E(MS, "wire", after="f", anchor=stt(20733), plus=1.5, within=2, mn=1,
             quote="SY9: and Multi-Shot follows its cast, `spell 20735 by 10181` in b3+1.5..b3+3.5 (`uc:101-104`, `uc:119-128`; b3 is the first Black Arrow start after f, the one before "
                   "came at a+45); D3, D4 accepted: the rows' own phase after the first casts"),
           EYES("uc_fade", "SY10: at about f+1 she has run off or is invisible (Fade's fear and invisibility, `uc:98`, `MotionMaster.cpp:438-455`); the path is random, so a person reads the shot; D1")]
    s_fade = Step("Fade", "At 50 s she fades: Fade, the second Summon, a pause of 5 s with no cast and no melee, then Black Arrow at once and Multi-Shot after it (SY7-SY9)",
                  acts, chk, timeout=90)

    # Range: SY12, SY11 (eyes). Two legs, a range read after each: on C++ the chase comes back at the fear's end and brings her next to One before `Clear()`,
    # so 9 yd east she is still within 10 yd (the first C++ run: in10=1); the second leg ends 16.6 yd from the fight spot. Shoot is read from the first leg's
    # end to the step's end, so a Shoot at either stand counts, and the premise is that she was 10-30 yd off after one of the legs.
    acts = [w(0.5), mark("wi"), A({"walk_to": list(RANGE_XY)}, "a player's walk 9 yd east onto the platform, away from where the pause left her: 26.9 yd from Varimathras's spawn, "
                                                              "35.1 yd from Malory, 35.6 yd from the Dreadguard 33824"), mark("r")]
    acts += lread("rd", "return trtrange()", "how far she stands after the first leg: outside 10 yd and inside 30 yd (Shoot's 5-30 yd; benilla's CheckInteractDistance 3 and 4)")
    acts += [w(5), mark("wi2"), A({"walk_to": list(RANGE2_XY)}, "the second leg, 9 yd north-east along the platform: 16.6 yd from the fight spot, 24.3 yd from Varimathras's spawn, "
                                                               "35.0 yd from the Dreadguard 41959, 43.7 yd from Malory"), mark("r2")]
    acts += lread("rd2", "return trtrange()", "how far she stands after the second leg")
    acts += [pick(SYL, every=0.5, mx=8), w(0.3), FACE, w(0.5)]
    acts += zoom_shot("uc_range", "SY11 / SY12: at about r2+2 One stands off her and she does not come after him, eyes") + [w(10)]
    chk = [E("reached X", "trt", after="wi", before="r", mn=1, premise=True,
             quote="the first leg ends within a yard of (%.1f, %.1f) (the walk's `reached X` line); otherwise the step cannot be judged" % RANGE_XY),
           E("reached X", "trt", after="wi2", before="r2", mn=1, premise=True,
             quote="the second leg ends within a yard of (%.1f, %.1f); otherwise the step cannot be judged" % RANGE2_XY),
           E("uc range=ok", "lua", after="rd", before="rd2e", mn=1, premise=True,
             quote="the range premise: she is more than 10 yd and less than 30 yd from One after one of the legs (her place after the pause differs by world, SY10); otherwise Shoot's "
                   "5-30 yd is not known to be met and the step cannot be judged"),
           F("attack start by 15007 on ", "wire", any_=["attack start by 13839 on "], after="s4", before="e4", premise=True,
             quote="the walk's premise: Sir Malory Wheeler 15007 (35.1 yd off) and the Royal Dreadguards 13839 (35.0 yd) stay out of it; otherwise the step cannot be judged"),
           E(sp(20463), "wire", after="r", within=24, mn=1,
             quote="SY12: with One 10-30 yd off, Shoot 20463 fires (`uc:130-136`, `st:16153`): wire `spell 20463 by 10181` from the first leg's end to 10 s after the second's (its timer "
                   "is 10 s, it retries while out of range); D1: on rows event 1018105"),
           EYES("uc_range", "SY11: one shot at about r2+2, she stands where the pause left her and One off her; a person reads it")]
    s_range = Step("Range", "One walks 9 and then 16.6 yd off: Shoot fires at 5-30 yd (SY12)", acts, chk, timeout=75)

    # Clean: the hop goes beyond the view, so the next run's hop shows the Skeletons and the guard if they are still up; the next Setup reads her state.
    acts = [say(".gm on", "FALLBACK, cleanup: the GM mode makes her let go of One"), w(2),
            say(HOP_AWAY, "FALLBACK, cleanup: One goes 134 yd off, beyond the fight's view"), w(8)]
    s_clean = Step("Clean", "Cleanup (not judged): the GM mode makes her let go; One leaves the Royal Quarter", acts, [])

    steps = finish(setup, [s_pull, s_volleys, s_fade, s_range, s_clean])
    names = {"Pull": 1, "Volleys": 2, "Fade": 3, "Range": 4}
    for st in steps:
        if st.name in names:
            st.actions = st.actions + [mark("e%d" % names[st.name])]
    add("uc-sylvanas-fight", "Sylvanas-Windrunner", "Undercity: One fights Lady Sylvanas Windrunner: Multi-Shot, Black Arrow, Summon Skeleton, Fade and its pause, Shoot (W2, SY1-SY9, SY12, SY16)",
        steps, 170, "the fixed cost of a run: god mode, one hop to the fight spot, the same-level premise, the AI read (W2) and her state",
        "n/a", TRASH_WHY_FIGHT, {}, False, "One", ["One"], [
            "Measures W2, SY1-SY9, SY12, SY16 (SHEET 5: Setup, Pull, Volleys, Fade, Range, Clean; the SHEET's After is read inside Fade; Sylvanas 32039). Lead faction: One, the level 60 "
            "Human Warrior, Alliance, alone (her random-target spells pick One, the module has no mechanic that needs a second attacker), because the content is an attack on the "
            "Forsaken's leader and faction 118 is hostile to the Alliance only: no Horde seat can start the fight; Pali would do the same as One. Setup: GM on, god mode, the hop to "
            "the spot 9 yd south-east of her (measured in 3D: 25.7 yd from Varimathras, his aggro 22 yd; 21.3 yd from Sharlindra, whose ReactorAI guard call reaches 18.8 yd; 28.1 yd "
            "from Sir Malory Wheeler, aggro 21 yd; 34.4 yd from the nearest Royal Dreadguard; `Creature.cpp:2070-2117`, `ReactorAI.cpp:39-52`), her AI class (W2), her health and "
            "combat state, and the premise that no Skeleton and no guard of an earlier run is about. The pull is hers: `.gm off` (mark g) and she aggroes One by sight; the wait for "
            "her attack line comes before One's pick, so the fight's clock (a stamp at a) lags the line by one poll, not by the pick. One then picks her and starts his swing once (a "
            "swing state: AttackTarget() toggles, so it is called only while the swing is off), `{ melee = true }`, and lets go at a+43: through the Fade he stands, so the fear runs "
            "her off without him chasing her. Every window hangs on her own lines, not on the client's clock (a client hitch of 2.4 s in the first C++ run moved clock marks past her "
            "casts): Pull on the first `attack start by 10181 on player [` (a); Volleys on her first Multi-Shot in the step (m), the second Black Arrow on its own cast; Fade on her "
            "Fade line (f, a wire wait), so no step boundary falls between f+4.5 and f+7. She casts on her own timers: Multi-Shot 10 s, Black Arrow 15 s, Summon Skeleton 25 s, Fade "
            "50 s (`uc:59-67`). Range: One walks 9 yd east and then 9 yd north-east (16.6 yd from the fight spot) and reads her distance after each leg (more than 10 and less than 30 "
            "yd after one of them, the premise): on C++ the chase comes back at the fear's end and brings her next to One before `Clear()`, so the first leg alone leaves her within "
            "10 yd. Eyes (shots, not judged): SY10 at about f+1 and SY11 at r2+2; the f+6 shot is a record. Varimathras 2425 joins the pull on both worlds (lab point 7: his `attack start by "
            "2425 on player` comes in the same packet as hers, at the GM-off reveal) and melees and casts on One for the whole fight; none of her clauses reads him (her entry's lines, "
            "her name in the combat log), so he is recorded, not judged, and the Setup premise (GM on) alone forbids him. "
            "Module defects are recorded and are never an expect_fail on a C++ world: the dead area check (`uc:139`, `ScriptedAI.cpp:307-335`, defect 1; it writes no console line), the "
            "standing still after the pause (defect 2, DECISIONS 3; on both modes the fear's end brings her back next to One before the pause ends (C++ i1-20261114-110033: seen at 1298.8 321.3 at f+3.0; rows "
            "w1-20261114-114611: seen at 1301.9 309.4 at f+3.1), and she does not follow him after it: SY11 is judged by the range reads and the eyes in Range. The f+6 shot is a record only). Her Revantusk branch is dead on both worlds and is the gossip card's. "
            "KNOWN FAILS: none declared. The rows update 20261111210000 (SHEET 8.2 R1) is applied on every world, so every step is expected green on both modes. "
            "The open D2 decides whether SY4's window holds on a rows world (the wip check comes first). Run it alone on its world: her fight, the guard it summons, her Skeletons (240 s) and her Fade reach everyone near her, and the next fight run waits "
            "until no 6412 or 7980 is seen and she is out of combat (the Setup premises). "
            "Not covered: the E and U rows (SHEET 3): Black Arrow's damage over time (SY14), the area check (SY15), a second pull (SY17), the Skeletons' hits (SY19), the Black Arrow "
            "range read (SY13), Varimathras (SY18: he is pulled on both worlds, see above)."],
        timeout=timeout_of(170))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Undercity/uc_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Undercity/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the clicks, the pull, the fight and the walk where the flow can be played; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    L.append("# Lead faction: %s." % ("Orko, the Horde lead (Horde content), alone" if c.lead == "Orko" else "One, the Alliance lead, alone"))
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-undercity"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "uc"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Undercity"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-undercity/",')
    L.append("]")
    L.append('dungeon = "Undercity"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-undercity/", "rows:20261111210000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(c.party))
    L.append("group = false")
    L.append("")
    if c.quest:
        L.append("[setup]")
        L.append("quests_absent = [%d]" % Q_NONE)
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, quest, lead, party, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = trash
        self.quest, self.lead, self.party = quest, lead, party
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, quest, lead, party, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, quest, lead, party, header, timeout))


def main():
    card_gossip()
    card_fight()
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
