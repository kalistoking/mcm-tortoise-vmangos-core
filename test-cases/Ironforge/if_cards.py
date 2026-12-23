#!/usr/bin/env python
"""The Ironforge test cards: the generator of test-cases/Ironforge/*/if-*/card.toml (5 cards: if-magni-fight, if-hateforge-turnin, if-mekkatorque, if-myolor, if-krathok).

Spec: test-cases/Ironforge/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan, 5.1 the card spec). Each card is one
card for both modes: played on a C++ world (mod-zone-ironforge loaded: i1 / i2 / w2) and on a rows world (the module not loaded: i3 / w1); the rows
updates of SHEET 8.2's R1 (20261114160000) and of the specialisation switch (20261115100000) are in `depends`, and the expect_fails they close (SHEET 5) are lifted. if-hateforge-turnin, if-mekkatorque and if-myolor play
One (Alliance, alone); if-magni-fight and if-krathok play Orko (Horde, alone). `python -I if_cards.py` writes the cards and if_floor.tsv; `--check` writes nothing and
exits 1 when a file differs. The helpers up to the line `# ==== Ironforge pieces` are those of test-cases/Thunder-Bluff/tb_cards.py; the floor is
test-cases/_common/floor.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Ironforge/if_cards.py"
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


def at(var, secs, mk):
    """The card's clock: hold until `secs` seconds after the stamp, then set the mark a window hangs on (a wait_for cannot place a window).
    The hold polls every 0.25 s, so the mark is at most a quarter second late."""
    return [hold_until(var, secs, every=0.25), mark(mk)]


# ==== Ironforge pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "if_floor.tsv"), "test-cases/Ironforge/if_cards.py", check=CHECK_ONLY)

MAGNI = "King Magni Bronzebeard"
M_ENTRY, M_GUID = 2784, 2088
M_AT = (-4865.73, -1022.67, 505.798)  # Magni's spawn 2088 (`cre`), o 5.42797, on the throne dais, respawn 86400 s
MEK_ENTRY, MEK_GUID = 7937, 2575772
MEK_AT = (-4851.31, 609.855, 386.639)  # Mekkatorque's spawn 2575772 (`cre`), Dun Morogh, 1630 yd west of Magni
MYO_ENTRY, MYO_GUID = 11145, 2010
MYO_AT = (-4787.71, -1122.46, 498.89)  # Myolor's spawn 2010 (`cre`), the Great Forge, o 5.48033, respawn 430 s
IRO_GUID = 2029
IRO_AT = (-4799.05, -1111.48, 498.89)  # Ironus 11146, spawn 2029 (`cre`), 15.8 yd from Myolor
KRA_ENTRY, KRA_GUID = 11176, 3428
KRA_AT = (2055.53, -4802.11, 22.4662)  # Krathok's spawn 3428 (`cre`), Orgrimmar
FIGHT_XY = (-4863.11, -1025.69)  # 4 yd in front of Magni on the dais (o 2.29 faces him), under .gm on
AWAY_XY = (-4870.0, -950.0)  # the Clean hop: 76 yd west of the fight spot (+Y is west), on the hall floor inside the city (floor 501.44, the next surface 60 yd up)
# 2 yd short of each unit on the line between Myolor and Ironus: the walk's two stops (the forge floor, 15.8 yd)
IRO_STOP = (-4797.61, -1112.87)
MYO_STOP = (-4789.15, -1121.07)
Q_HATE, ITEM_HATE = 40489, 60694
Q_ARM, Q_SPEC2 = 5284, 5283
Q_GN1, Q_GN2 = 40371, 40374
SPELLS_SMITH = (2018, 3100, 3538)  # Blacksmithing Apprentice, Journeyman, Expert
# what 5284 asks for (ReqItemId 1-4 / ReqItemCount 1-4 of its quest_template row, `w0507:3459`): the four swords alone leave it INCOMPLETE
ARM_ITEMS = ((3853, 4, "the four Moonsteel Broadswords"), (3855, 4, "the four Massive Iron Axes"), (7941, 2, "the two Heavy Mithril Axes"),
             (7945, 2, "the two Big Black Maces"))
ARM_ITEMS_OK = " ".join("%d=%d" % (i, n) for (i, n, _) in ARM_ITEMS)
BAG_READ = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
            "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
            "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
            "function trtfree() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do if not GetContainerItemLink(b, s) then n = n + 1 end end end return n end "
            "function trtitems() local t = {} for _, i in ipairs({ %s }) do table.insert(t, i .. '=' .. trtcount(i)) end return table.concat(t, ' ') end "
            "function trtdrop() local t = {} for _, i in ipairs({ %s }) do local n = trtcount(i) if n > 0 then SendChatMessage('.additem ' .. i .. ' -' .. n, 'SAY') end "
            "table.insert(t, i .. '=' .. n) end return 'if drop ' .. table.concat(t, ' ') end "
            % ((", ".join(str(i) for (i, _, _) in ARM_ITEMS),) * 2))
# the GM's own cleanup of the weapons left in the bags (an earlier run whose turn-in did not happen leaves them): `.additem <id> -<n>` per kind, n read from the bags
DROP_ITEMS = [lua(BAG_READ + "return trtdrop()", "FALLBACK, cleanup: any of 5284's weapons left in the bags go by `.additem <id> -<n>` (a run whose turn-in did not happen leaves them)"), w(2)]
SW_SPELL, AS_SPELL = 9787, 9785  # Weaponsmith, Armorsmith

CLS_MAGNI = ("boss_magni_bronzebeardAI", ["CreatureEventAI"])

HOP_FIGHT = FLOOR.go(0, FIGHT_XY[0], FIGHT_XY[1], 505.8, "the fight spot: 4 yd in front of Magni (o 2.29) on the throne dais, under .gm on")
HOP_AWAY = FLOOR.go(0, AWAY_XY[0], AWAY_XY[1], 501.4, "the Clean hop: 76 yd west of the fight spot, on the hall floor inside the city")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-ironforge loaded: Magni's combat AI boss_magni_bronzebeardAI, the 40489 turn-in hook, "
    "Mekkatorque's hello and the two blacksmiths' specialisation switch) and on a rows world (rows run: i3 / w1, the module not loaded: Magni is a "
    "CreatureEventAI whose one rule is Knock Away's threat cut, the turn-in is silent and the blacksmiths show the core's default text, until SHEET 8.2's R1 lands). "
    "The world picks the mode; the card neither cleans nor switches it, and the Setup records Magni's AI class as the world proof (W2: `.npc aiinfo`, "
    "boss_magni_bronzebeardAI on C++, CreatureEventAI on rows, today and after R1; every card reads Magni, the other cards hop to him first and then to their subject). "
    "Quote keys: if = modules/mod-zone-ironforge/src/ironforge.cpp, ldr = src/mod_zone_ironforge_loader.cpp, sh = sql/database_updates/world/ (the Knock Away rule), "
    "w0510 = sql/database_updates/world/20260510092659_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, cre = sql/base/tw_world_creature.sql, "
    "fac = sql/base/tw_world_faction_template.sql, gm / gmo / cond / gs / nt / bt = the gossip, option, condition, script, npc_text and broadcast rows of the SHEET's Sources; "
    "the lines are those of the SHEET. "
    "Setup is the shortest legal way to the subject: god mode, one hop to the subject (two in the cards that prove the world on Magni first, each with a "
    "`setup_reason`), the same-level premise, the AI read and the quest premises. GM is used only for the hops, the reads, the guard clear, the FALLBACK quest, skill and "
    "item moves, the killing blow and the respawn; every dialog read is made with GM off, because a GM skips the gossip conditions (`Player.cpp:14045-14235`) and a "
    "rows world would show Mekkatorque's option 2 whatever the quests say, and every wire window starts at least 2 s after `.gm off`: a GM in GM mode is sent what a "
    "player is not and the client drops it only at the next visibility pass (`GameObject.cpp:1278-1284`); the one exception is the fight's pull, whose window starts at `.gm off` "
    "and reads only Magni's attack on the player, which a GM is never sent. A quest's server state is read by `.quest status <id>` "
    "(\"Quest ID: N - [COMPLETE]\", `Commands.cpp:4276`); never `.quest complete` as a premise: it leaves spell-cast counters at 0. The exact texts of the client's "
    "gossip window, the option's title and Magni's say are unverified until a first run records them (SHEET lab point 2); the judged reads are the dialog kind, the option "
    "and quest counts, `.quest status`, the `.setskill` reply, the Lua health percentage and the wire `spell <id> by <entry>` records. A chat forbid carries a `.gps` reply "
    "inside its window, so an empty log cannot pass as green. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. `depends` holds the module and the "
    "test runner's crate and the rows updates of R1 (20261114160000) and of the specialisation switch (20261115100000, D9 closed).")
SETUP_WHY = "the fixed cost of a run: god mode, the hop to the subject, the same-level premise, the AI read (W2) and the premises"
SETUP_WHY_2 = ("the fixed cost of a run: god mode, two hops (Magni for the world proof W2, the subject's own class being the same on both worlds, then the subject), "
               "the same-level premise, the AI read and the premises")
TRASH_WHY_PLAIN = ("nothing hostile to the seat stands within the reach of the subject (SHEET 4, 1.2): the card's seat is friendly to the subject's faction and the "
                   "level 60 seat is not within the sight of anything hostile; nothing is swept")
TRASH_WHY_FIGHT = ("every unit that joined the fight in the first runs, or summons a guard on the sight of a Horde player, is killed by `.damage 6000` under .gm on, "
                   "each after its own `.go creature` hop (the clear's pick is then the unit at the hop, never a corpse of the same name farther off): the ten "
                   "Ironforge Guards 5595 within 58 yd of Magni (faction 57, hostile to the Horde, detection 18 yd; guids 1757, 2027, 2025, 2086, 2028, 2081, 2085, "
                   "2024, 2023, 2079; the fight drifts 35 yd toward the floor with every Knock Away), Royal Historian Archesonus 8879 (1753) and Senator Barin "
                   "Redstone 1274 (2087), NO_AGGRO but SUMMON_GUARD (`flags_extra` 524298: a guard on sight, `CreatureEventAI.cpp:1405-1408`, `GuardMgr.cpp:413-452`), "
                   "Deliana 16013 (2026) and Senator Ryedol 61051 (2573515, faction 55, Magni's own, so his call for assistance brings him); each read dead after "
                   "its hit (SHEET 5.1). What stays is Magni's own guard call: his `flags_extra` 557064 holds SUMMON_GUARD, so the core summons one "
                   "Ironforge Guard 5 yd from him when he enters combat with a player (`Creature.cpp:3558-3559`), in both modes; it attacks Orko and is not "
                   "on Magni's threat list (Alone reads that list)")

LUA_IF = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') trtW:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtW:RegisterEvent('PLAYER_ENTER_COMBAT') trtW:RegisterEvent('PLAYER_LEAVE_COMBAT') "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true return end if event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false return end "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "local _, _, qs = string.find(tostring(arg1), 'Quest ID: %d+ %- %[(%a+)%]') if qs then trtQS = qs end end) end return 'watch' end "
    # the swing: AttackTarget() toggles it, so it is started only when it is off
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the dialog as the client has it: which frame, the option count, the available- and active-quest counts of a gossip window, whether its text holds a string
    "function trtdlg() if GossipFrame and GossipFrame:IsVisible() then return 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then return 'quest' end return 'none' end "
    "function trtopen() return trtdlg() ~= 'none' end "
    "function trtnopt() local t = { GetGossipOptions() } return math.floor(table.getn(t) / 2) end "
    # benilla's GetGossipActiveQuests / GetGossipAvailableQuests give two values per quest (title, level)
    "function trtnact() local t = { GetGossipActiveQuests() } return math.floor(table.getn(t) / 2) end "
    "function trtnavail() local t = { GetGossipAvailableQuests() } return math.floor(table.getn(t) / 2) end "
    "function trttxt(x) if x == '' then return '-' end if GossipFrame and GossipFrame:IsVisible() and "
    "string.find(tostring(GetGossipText()), x, 1, true) then return 'ok' end return 'no' end "
    "function trtread(x) local d = trtdlg() local o, a, v = 0, 0, 0 if d == 'gossip' then o = trtnopt() a = trtnact() v = trtnavail() end "
    "return 'if dlg=' .. d .. ' opts=' .. o .. ' act=' .. a .. ' avail=' .. v .. ' txt=' .. trttxt(x) .. ' o1=' .. tostring((GetGossipOptions())) end "
    "function trtclose() local r = 'none' if GossipFrame and GossipFrame:IsVisible() then CloseGossip() r = 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then CloseQuest() r = 'quest' end return 'if closed ' .. r end "
    # Magni as the client has him: health against the maximum, whether he is in combat, and the percentage read of Last
    "function trthp() if UnitName('target') ~= '" + MAGNI + "' then return 'if hp=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'if hp=dead' end local h, m = UnitHealth('target'), UnitHealthMax('target') "
    "return 'if hp=' .. ((m > 0 and h >= m) and 'full' or ('low ' .. h .. '/' .. m)) .. ' combat=' .. (UnitAffectingCombat('target') and 'yes' or 'no') end "
    "function trtpct() if UnitName('target') ~= '" + MAGNI + "' then return 'if pct=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'if pct=dead' end local h, m = UnitHealth('target'), UnitHealthMax('target') "
    "return 'if pct=' .. ((m > 0 and h / m >= 0.95) and 'ok' or 'low') .. ' ' .. h .. '/' .. m end "
    # a living Ironforge Guard as the target (the clear's pick: a corpse of that name is skipped by calling TargetByName again, a frame late)
    "function trtpickg() if UnitName('target') == 'Ironforge Guard' and not UnitIsDead('target') then return true end "
    "TargetByName('Ironforge Guard') return false end "
    # Orko's distance from Magni's spawn after a `.gps` of himself: the premise of MA7 (the Charge needs 8 yd of combat distance, about 15 yd centre to centre)
    "function trtfar() if not (trtGX and trtGY) then return 'if far=noread' end "
    "local d = math.sqrt((trtGX - (" + ("%.2f" % M_AT[0]) + ")) ^ 2 + (trtGY - (" + ("%.2f" % M_AT[1]) + ")) ^ 2) "
    "return 'if far=' .. (d >= 15 and 'yes' or 'no') .. ' d=' .. string.format('%.1f', d) end "
    # the spellbook: whether a spell of that name is in it (recorded)
    "function trtsb(n) local f = 'no' local i = 1 while i < 600 do local s = GetSpellName(i, BOOKTYPE_SPELL or 'spell') if not s then break end "
    "if string.find(s, n, 1, true) then f = 'yes' end i = i + 1 end return 'if sb ' .. n .. '=' .. f end "
    "return 'if helpers'")

# the fight card's own helpers (loaded by its Setup only, so the other cards' Lua stays as it is)
LUA_FIGHT = (
    # the clear's read after each hit: the unit at the hop is the target and dead. The client clears a target at its death, so the corpse is
    # picked again by name first (at the hop it is the nearest of its name); dead is read by health (i1-20261114-140313 and i3-20261114-140311
    # read `if up nil 0` fourteen times while every unit had died on the wire)
    "function trtdown(n) if UnitName('target') ~= n then TargetByName(n, true) end "
    "if UnitName('target') == n and UnitHealth('target') <= 0 then return 'if down ' .. n end "
    "return 'if up ' .. tostring(UnitName('target')) .. ' ' .. tostring(UnitHealth('target')) end "
    # MA7's premise: from Knock Away's mark on, every frame asks whether Magni (the target) is beyond 11.1 yd of the player
    # (CheckInteractDistance 2, centre to centre; the Charge needs 8 yd of combat distance), and 0.4 s of it in a row
    # (longer than the part of a short knockback's flight that is far) is 'far'; the read ends the watch
    "function trtfararm() trtFar = false trtFS = nil if not trtFF then trtFF = CreateFrame('Frame') "
    "trtFF:SetScript('OnUpdate', function() if not trtFOn then return end "
    "if UnitName('target') ~= '" + MAGNI + "' or UnitIsDead('target') or CheckInteractDistance('target', 2) then trtFS = nil return end "
    "if not trtFS then trtFS = GetTime() elseif GetTime() - trtFS >= 0.4 then trtFar = true end end) end "
    "trtFOn = true return 'if far watch' end "
    "function trtfarw() trtFOn = false return 'if far=' .. (trtFar and 'yes' or 'no') end "
    # Last's blow: armed, it is said the moment one of the player's own swings has landed (hit or miss), so the swing timer has just
    # begun and no swing can land before Lay on Hands does; a `.damage` said with no swing running would start one that lands at
    # once (`Unit.cpp:926-931`: the attacker with no victim attacks, and a ready swing timer hits in the same update) and kill him at 1 health;
    # the swing is stopped right after the blow
    "function trtblow() trtL = nil trtBA = true if not trtB then trtB = CreateFrame('Frame') "
    "trtB:RegisterEvent('CHAT_MSG_COMBAT_SELF_HITS') trtB:RegisterEvent('CHAT_MSG_COMBAT_SELF_MISSES') "
    "trtB:SetScript('OnEvent', function() if not trtBA then return end "
    "if UnitName('target') ~= '" + MAGNI + "' or UnitIsDead('target') then return end "
    "trtBA = false SendChatMessage('.damage 999300', 'SAY') trtL = GetTime() if trtSwing then AttackTarget() end end) end "
    "return 'if blow armed' end "
    "return 'if fight helpers'")

GM_OFF = [say(".gm off", "the player is a player again: the dialogs, the pull and the fight are a player's"), w(1),
          say(".gm visible on", "the player is visible first: a unit sees him as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names the player: `.quest add` / `.quest remove` / `.quest status` / `.additem` / `.gps` take the server's selection, himself")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
OPEN = ("local g = GossipFrame and GossipFrame:IsVisible() local q = QuestFrame and QuestFrame:IsVisible() "
        "return (g or q) and true or false")
MELEE_ON = A({"melee": True}, "the player holds melee on him")
MELEE_OFF = A({"melee": False}, "the hold ends and the swing stops, as a player's does")
SWING = lua("if CheckInteractDistance('target', 3) then return trtswing() end return 'if swing out of reach'",
            "the swing: started once and only within 9.9 yd (the swing state: AttackTarget() toggles it)")
FACE_T = A({"face": "target"}, "a player faces the unit he fights")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def status_read(tag, qid, what):
    """The server's own quest state: the player selects himself, `.quest status <id>` answers "Quest ID: N - [<state>]" (`Commands.cpp:4276`)."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def status_check(tag, qid, state, text, premise=False, rewarded=None):
    out = [E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=premise, quote=text)]
    if rewarded:
        out.append(E("Rewarded: %s" % rewarded, "chat", after=tag, before=tag + "e", mn=1, premise=True,
                     quote="the seat has %s quest %d rewarded; otherwise the seat is spent and the card cannot be judged" % ("not had" if rewarded == "No" else "had", qid)))
    return out


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def here(tag, at_, near, why):
    """The player's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    x, y, z = at_
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the GM `.gps` reads the selection, himself"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the player's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'if %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'if %s ok ' .. t end return 'if %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("if %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def aiinfo_read(tag="ai", c="FALLBACK, a GM read: W2, the AI class of the selected Magni, the world proof"):
    """W2: `.npc aiinfo` on the selected Magni, the class the premise of every C++ / rows expectation."""
    return [mark(tag), say(".npc aiinfo", c), wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag="ai", what="Magni"):
    cls = CLS_MAGNI
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `if:359-363`, `if:221-224`, `CreatureAISelector.cpp:37-70`) or %s (the rows "
                    "world: `ai_name` 'EventAI', `sh:33-36`, today and after R1); neither, and the world cannot be judged" % (what, cls[0], cls[1][0])),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def hop(guid, name, why):
    return [say(".go creature %d" % guid, "FALLBACK, setup: the hop to %s (%s)" % (name, why)), w(8)]


def click_read(tag, guid, pat, what):
    """The player's click, the wait for a dialog (at most 2 s), then the read of the dialog."""
    return [mark(tag), click(guid, "the player's click on %s" % what),
            until(OPEN, every=0.5, mx=4, c="a dialog opens within 2 s of the click"),
            lua("return trtread('%s')" % pat, "the dialog as the client has it: kind, option count, quest counts, the text read (unverified)"),
            w(1), mark(tag + "e")]


def close_dialog():
    return [lua("return trtclose()", "the player closes the dialog (no turn-in)"), w(0.5)]


def dlg_check(tag, kinds, quote, opts=None, act=None, txt=False, extra=None):
    """One dialog read's checks: the kind (`kinds` = the accepted ones), then the counts / the text."""
    first = kinds[0]
    out = [E("if dlg=%s" % first, "lua", any_=["if dlg=%s" % k for k in kinds[1:]] or None, after=tag, before=tag + "e", mn=1, quote=quote)]
    if opts is not None:
        out.append(E("opts=%d" % opts, "lua", after=tag, before=tag + "e", mn=1, quote=extra["opts"]))
    if act is not None:
        out.append(E("act=%d" % act, "lua", after=tag, before=tag + "e", mn=1, quote=extra["act"]))
    if txt:
        out.append(E("txt=ok", "lua", after=tag, before=tag + "e", mn=1, quote=extra["txt"]))
    return out


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read of the player
    himself before the window's end mark puts one there (its reply lands in chat), so the silence is read."""
    return [SELF, w(0.3), mark(mk), say(".gps", "FALLBACK, a GM read: puts a chat line inside the window, so a silent log is read and not a dead one"),
            wait_for("chat", "X: ", 20, after=mk), w(0.5)]


def start_up():
    """The Setup's first lines: marks, GM and god mode, the Lua helpers."""
    return [mark("s0"), say(".gm on"), w(1), lua(LUA_IF, "the card's Lua helpers: the dialog read, Magni's health read, the swing state, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]


def world_proof(tag="ai"):
    """The hop to Magni and his AI class (W2): for the cards whose subject is another unit, the proof of the world."""
    acts = hop(M_GUID, "Magni, for the world proof (W2)", "the class of the subject is the same on both worlds, so the proof is Magni's")
    acts += pick_unit(MAGNI) + aiinfo_read(tag) + [NO_TARGET, w(0.5)]
    return acts


# ---------------------------------------------------------------------------------------------------------------- if-hateforge-turnin
def card_turnin():
    acts = start_up() + hop(M_GUID, "Magni on the throne dais", "no game_tele names the place; `.go creature` stands One at him: friendly ground for an Alliance seat")
    acts += here("sp", M_AT, 15, "the place read after the hop: One on Magni's level, within reach")
    acts += pick_unit(MAGNI) + aiinfo_read()
    acts += status_read("q0", Q_HATE, "MQ1's premise: 40489 is not in the log and not rewarded")
    acts += [SELF, w(0.5), lua("if trtQS ~= 'NONE' then SendChatMessage('.quest remove %d', 'SAY') return 'if q fallback' end return 'if q none'" % Q_HATE,
                               "FALLBACK, setup: a 40489 left by an earlier run (an `hq-hargesh` run) goes; the selection is the player himself"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("q1", Q_HATE, "the premise read again after the fallback")
    acts += [mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on Magni's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 2088 (`.go creature`, `cre`); otherwise cannot judge")]
    chk += aiinfo_checks()
    chk += status_check("q1", Q_HATE, "NONE", "MQ1's premise: 40489 is not in the quest log, the server holds it as NONE (`Commands.cpp:4276`); otherwise an earlier run's quest is there and the card cannot be judged", premise=True, rewarded="No")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, a hop to Magni, his AI class read (W2), 40489 not taken and not rewarded", acts, chk, control=True)

    acts = [SELF, w(0.5), say(".quest add %d" % Q_HATE, "FALLBACK, setup of the step: 40489 by GM (Har'gesh, its kill, is Hateforge Quarry's subject)"), w(1.5),
            say(".quest complete %d" % Q_HATE, "FALLBACK, setup of the step: the objective done by GM (read back by `.quest status`)"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("q2", Q_HATE, "MQ1's premise: 40489 is COMPLETE after the GM moves")
    acts += lread("i0", "return 'if item=' .. trtcount(%d)" % ITEM_HATE, "the premise: the bags hold no 60694")
    chk = status_check("q2", Q_HATE, "COMPLETE", "premise: the server holds 40489 as COMPLETE after the GM add and complete (`Commands.cpp:4110-4156`, read back as `.quest complete` leaves spell counters at 0); otherwise the turn-in cannot be judged", premise=True)
    chk.append(E("if item=0", "lua", after="i0", before="i0e", mn=1, premise=True, quote="premise: no 60694 is in the bags before the turn-in; otherwise the reward's arrival cannot be told from an old one"))
    s_ready = Step("Ready", "40489 is put in the log by FALLBACK and read back as COMPLETE (premise)", acts, chk)

    # Turn-in: the click, the active quest, the reward; MQ1 the say, MQ3 no second one.
    acts = list(GM_OFF) + [w(2)] + click_read("k", M_GUID, "", "Magni (GM off), 40489 complete")
    acts += [lua("if trtdlg() == 'gossip' then SelectGossipActiveQuest(1) return 'if sel gossip' end return 'if sel ' .. trtdlg()",
                 "the player picks the active quest in Magni's window"), w(1),
             lua("if QuestFrame and QuestFrame:IsVisible() then CompleteQuest() return 'if complete' end return 'if complete none'", "the player completes it"), w(1),
             mark("r"), lua("if QuestFrame and QuestFrame:IsVisible() then GetQuestReward(1) return 'if reward' end return 'if reward none'", "the player takes the reward: the hook's moment (`if:103-107`)"), w(0.6)]
    acts += status_read("q3", Q_HATE, "40489 after the reward (Rewarded: Yes)")
    acts += [w(1.5)] + gps_probe("pr") + [mark("rqe")]
    chk = dlg_check("k", ["gossip", "quest"], "MQ1: a click on Magni opens a dialog within 2 s (his gossip window with 61481 and the quest list on both worlds)", act=1,
                    extra={"act": "MQ1: 40489 is listed as an active quest, exactly one (the halved count of benilla's two values per quest)"})
    chk += [E("Rewarded: Yes", "chat", after="r", before="q3e", mn=1, premise=True,
              quote="the reward went through: `.quest status 40489` says \"Rewarded: Yes\" after the reward (the premise of the rest); otherwise the hook was never called and the step cannot be judged"),
            E("Good fortunes to you", "chat", any_=["Magni Bronzebeard says", "Bronzebeard says:"], after="r", within=3, mn=1,
              quote="MQ1: Magni says 66155 at the turn-in (`if:103-107`, `bt:49-50`; rows: R1's `quest_end_scripts` 5200010; D6: none today): a monster say from him in r..r+3 whose text holds "
                    "\"Good fortunes to you\" (the text and the speaker string are unverified until a first run); his talk emote is recorded, not judged"),
            E("Good fortunes to you", "chat", any_=["Magni Bronzebeard says", "Bronzebeard says:"], after="r", before="rqe", mn=1, mx=1,
              quote="MQ3: and exactly one say from him from the reward to the window's end (about r+6.5): the hook returns false, so 40489's `CompleteScript` would run too on a C++ world "
                    "(`if:109`, `Player.cpp:15309-15320`); R1's steps carry condition 5200001 (D7): a doubled line is red (counted from r, so a first say that arrives late is not taken for a second)"),
            E("X: ", "chat", after="pr", before="rqe", mn=1, premise=True,
              quote="the `.gps` reply came inside MQ3's window: a chat line, not silence from a dead log")]
    s_turn = Step("Turn-in", "One turns 40489 in at Magni: he says 66155 once (MQ1, MQ3)", acts, chk, timeout=90)

    acts = [say(".gm on"), w(1), SELF, w(0.5), say(".quest remove %d" % Q_HATE, "FALLBACK, cleanup: 40489 goes, so the next run starts from none"), w(1.5),
            say(".additem %d -1" % ITEM_HATE, "FALLBACK, cleanup: the reward goes"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("qc", Q_HATE, "the cleanup's read: 40489 is gone") + lread("ic", "return 'if item=' .. trtcount(%d)" % ITEM_HATE, "the cleanup's read: the bags hold no 60694")
    chk = status_check("qc", Q_HATE, "NONE", "cleanup: 40489 is gone for the next run (not a verdict)", premise=True, rewarded="No")
    chk.append(E("if item=0", "lua", after="ic", before="ice", mn=1, premise=True, quote="cleanup: the reward is gone for the next run (not a verdict)"))
    s_clean = Step("Clean", "Cleanup (not judged): 40489 and its reward are removed so a rerun starts from none", acts, chk)

    steps = finish(setup, [s_ready, s_turn, s_clean])
    add("if-hateforge-turnin", "Assaulting-Hateforge", "Ironforge: One turns in Assaulting Hateforge at King Magni: his say, once (W2, MQ1, MQ3)", steps, 60,
        SETUP_WHY, TRASH_WHY_PLAIN, {}, [Q_HATE], "One", [
            "Measures W2, MQ1, MQ3 (SHEET 5: Setup, Ready, Turn-in, Clean; Magni 2088, the quest 40489, the item 60694). Lead faction: One, the level 60 Human Warrior, Alliance, alone, because "
            "40489 is an Alliance quest (RequiredRaces 589) ended at the Alliance's king, whose gossip an Alliance seat can open; Pali would do the same as One. 40489 comes by FALLBACK "
            "`.quest add` and `.quest complete` (Har'gesh, its kill, is Hateforge Quarry's: `hq-hargesh` takes it too and must not run on one world at the same time), read back by `.quest status`. "
            "The click, the select, the complete and the reward are a player's, GM off; the reads are GM's. Every window hangs on a mark set by the act (k, r) and ends inside its step. "
            "KNOWN FAILS: none. Since the rows update 20261114160000 (R1) 40489's `CompleteScript` makes Magni say 66155 on a rows world too (D6 closed), so every judged step "
            "is expected green on both modes. "
            "Not covered: the E and U rows (SHEET 3): other quests Magni ends (MQ2), his own gossip (MQ4)."])


# ---------------------------------------------------------------------------------------------------------------- if-mekkatorque
def card_mekkatorque():
    acts = start_up() + world_proof()
    acts += hop(MEK_GUID, "High Tinker Mekkatorque in Dun Morogh, 1630 yd west of Magni", "the second hop of the Setup: the subject")
    acts += here("sp", MEK_AT, 15, "the place read after the hop: One on Mekkatorque's level, within reach")
    acts += status_read("q0", Q_GN2, "MK3's premise: 40374 is not rewarded (condition 83029 is false)")
    acts += status_read("q1", Q_GN1, "MK3's premise: 40371 read (recorded)")
    acts += [mark("su")]
    chk = aiinfo_checks()
    chk += [here_check("sp", "same-level: the second hop put One on Mekkatorque's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 2575772 (`.go creature`, `cre`); otherwise cannot judge")]
    chk += [E("Rewarded: No", "chat", after="q0", before="q0e", mn=1, premise=True,
              quote="MK3's premise: 40374 is not rewarded (`cond:45`, condition 83029 needs it rewarded and 40371 not): option 2 is hidden; otherwise the seat shows it and the read cannot be judged"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, a hop to Magni (W2) and one to Mekkatorque, 40374 not rewarded", acts, chk, control=True)

    acts = list(GM_OFF) + [w(2)] + click_read("k", MEK_GUID, "Gnomeregan Reclamation Facility", "Mekkatorque (GM off)") + close_dialog()
    chk = dlg_check("k", ["gossip"], "MK1: a click on Mekkatorque opens his gossip window (`if:47-50`, text 60002; rows: menu 41449, `gm:41`; D10: equal on both), the available and active quest counts "
                                     "are recorded (2929 depends on the seat)", opts=0, txt=True,
                    extra={"opts": "MK3: option 2 is hidden with 40374 not rewarded (`if:44-45`, `cond:45`; rows: `gmo:52` under condition 83029): no gossip option in the window, read with GM off "
                                   "because a GM skips the rows' conditions",
                           "txt": "MK1: the window's text holds \"Gnomeregan Reclamation Facility\" (text 60002, `nt:54`, `bt:49-50`; unverified string)"})
    s_hello = Step("Hello", "One clicks Mekkatorque: his window with text 60002 and no option (MK1, MK3)", acts, chk)

    acts = [say(".gm on"), w(1)]
    s_clean = Step("Clean", "Cleanup (not judged): nothing to undo", acts, [])

    steps = finish(setup, [s_hello, s_clean])
    add("if-mekkatorque", "Mekkatorque", "Ironforge: One clicks High Tinker Mekkatorque: his window and the hidden option (W2, MK1, MK3)", steps, 40,
        SETUP_WHY_2, TRASH_WHY_PLAIN, {}, [], "One", [
            "Measures W2, MK1, MK3 (SHEET 5: Setup, Hello, Clean; Mekkatorque 2575772, Magni 2088 for W2). Lead faction: One, the level 60 Human Warrior, Alliance, alone, because Mekkatorque is "
            "Gnomeregan's (faction 64), friendly to the Alliance only; Pali would do the same as One. Two hops: Magni first for the world proof (Mekkatorque's class is the same on both "
            "worlds: no `GetAI`, `if:359-363`), then Mekkatorque. The click and the close are a player's, GM off (2 s after `.gm off`); the reads are GM's. Every window hangs on the mark k and "
            "ends inside its step. KNOWN FAILS: none declared (D10: his hello, option 2 and its script are equal on both worlds today). Not covered: the E and U rows (SHEET 3): option 1 "
            "(MK2, MK5: dead, module defects 4 and 5), option 2 shown and selected (MK4: no ender for 40374, no GM reward), his AI (MK6)."])


# ---------------------------------------------------------------------------------------------------------------- if-myolor
def card_myolor():
    acts = start_up() + world_proof()
    acts += hop(MYO_GUID, "Myolor Sunderfury at the Great Forge, 150 yd south-east of Magni", "the second hop of the Setup: the subject")
    acts += here("sp", MYO_AT, 15, "the place read after the hop: One on Myolor's level, within reach")
    acts += status_read("q0", Q_ARM, "BS4's premise: 5284 is not in the log and not rewarded")
    acts += status_read("q1", Q_SPEC2, "BS4's premise: 5283 is not in the log")
    acts += [SELF, w(0.5), mark("sk0"), say(".setskill 164 1 1", "FALLBACK, a GM read: One has no Blacksmithing (the error line; a set line ends the run as cannot judge)"), w(1.5), mark("sk0e"), NO_TARGET, w(0.5), mark("su")]
    chk = aiinfo_checks()
    chk += [here_check("sp", "same-level: the second hop put One on Myolor's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 2010 (`.go creature`, `cre`); otherwise cannot judge")]
    chk += status_check("q0", Q_ARM, "NONE", "BS4's premise: 5284 is NONE and not rewarded (`Commands.cpp:4276`); otherwise the seat has taken or done it and the card cannot be judged", premise=True, rewarded="No")
    chk += status_check("q1", Q_SPEC2, "NONE", "BS4's premise: 5283 is NONE; otherwise the seat is already a smith of the other side and the card cannot be judged", premise=True)
    chk += [E("before using this command", "chat", after="sk0", before="sk0e", mn=1, premise=True,
              quote="premise: One has no Blacksmithing: `.setskill 164 1 1` answers \"Player ... must have skill 164 (Blacksmithing) before using this command.\" (`Commands.cpp:496-560`, LANG_SET_SKILL_ERROR); a set line "
                    "means the skill is there and the card cannot be judged (SHEET lab point 6)"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, a hop to Magni (W2) and one to Myolor, 5284 / 5283 not taken, no Blacksmithing", acts, chk, control=True)

    # Hello: BS1, BS3.
    acts = list(GM_OFF) + [w(2)] + click_read("k", MYO_GUID, "keeper of the Great Forge", "Myolor (GM off), no specialisation") + close_dialog()
    chk = dlg_check("k", ["gossip"], "BS1: a click on Myolor opens a gossip window (`if:258-261`, text 3937; rows: R1 menu 5200020 -> 3937, D8 closed)", opts=0, txt=True,
                    extra={"opts": "BS3: with no specialisation there is no option (`if:248-256`; rows: both options of the menu fail their conditions 5200037 / 5200038, update 20261115100000): no gossip option in the window",
                           "txt": "BS1: the window's text holds \"keeper of the Great Forge\" (text 3937, `nt:54`; unverified string; rows: the same text since R1)"})
    s_hello = Step("Hello", "One clicks Myolor with no specialisation: text 3937 and no option (BS1, BS3)", acts, chk)

    # Prepare: a weaponsmith of 225 by GM, 5284 with its weapons.
    acts = [say(".gm on"), w(1), SELF, w(0.5)]
    for sid in SPELLS_SMITH:
        acts += [say(".learn %d" % sid, "FALLBACK, setup of the step: Blacksmithing rank %d by GM (the shortest way to a smith of 225, lab point 6)" % sid), w(1)]
    acts += [mark("sk1"), say(".setskill 164 225 225", "FALLBACK, a GM move: the skill to 225"), w(1.5), mark("sk1e"),
             ] + DROP_ITEMS + [mark("bf"), lua(BAG_READ + "return 'if bags free=' .. trtfree()", "recorded: the free bag slots before the items (5284's twelve weapons take twelve)"), w(1), mark("bfe")]
    for (item, n, name) in ARM_ITEMS:
        acts += [say(".additem %d %d" % (item, n), "FALLBACK, setup of the step: %s, part of what 5284 asks for (ReqItemId / ReqItemCount, `w0507:3459`)" % name), w(1.5)]
    acts += lread("bi", BAG_READ + "return 'if items ' .. trtitems()", "premise: the twelve weapons of 5284 are in the bags")
    acts += [say(".quest add %d" % Q_ARM, "FALLBACK, setup of the step: 5284 by GM; with its twelve weapons in the bags it completes at once (`Commands.cpp:4144-4146`)"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("q2", Q_ARM, "BS4's premise: 5284 is COMPLETE with its weapons in the bags")
    chk = [E("current maximum set to", "chat", after="sk1", before="sk1e", mn=1, premise=True,
             quote="premise: Blacksmithing came with the ranks and the skill is 225: `.setskill 164 225 225` answers the set line (LANG_SET_SKILL); the error line means the ranks gave no skill (lab point 6)")]
    chk += [E("if items " + ARM_ITEMS_OK, "lua", after="bi", before="bie", mn=1, premise=True,
              quote="premise: the bags hold what 5284 asks for, 4 Moonsteel Broadswords 3853, 4 Massive Iron Axes 3855, 2 Heavy Mithril Axes 7941 and 2 Big Black Maces "
                    "7945 (`w0507:3459`); otherwise an `.additem` found no free slot (the `if bags free=` line before it is the record) and 5284 cannot complete")]
    chk += status_check("q2", Q_ARM, "COMPLETE", "premise: 5284 is COMPLETE after `.quest add` with its twelve weapons in the bags (`Commands.cpp:4144-4146`); otherwise the weaponsmith's turn-in cannot be made", premise=True)
    s_prep = Step("Prepare", "FALLBACK: One is a Blacksmithing 225 and has 5284 with its weapons, COMPLETE (premise)", acts, chk, timeout=120)

    # Weaponsmith: the walk to Ironus, the turn-in (5284 rewarded, 9787 learned), the walk back.
    acts = list(GM_OFF) + [w(2), mark("wi"), A({"walk_to": list(IRO_STOP)}, "a player's walk 15.8 yd along the forge floor to Ironus, to 2 yd short of him"), mark("wie"),
                           mark("kw"), click(IRO_GUID, "the player's click on Ironus"), until(OPEN, every=0.5, mx=4, c="a dialog opens within 2 s of the click"),
                           lua("if trtdlg() == 'gossip' then SelectGossipActiveQuest(1) return 'if sel gossip' end return 'if sel ' .. trtdlg()", "the player picks 5284 in Ironus's window"), w(1),
                           mark("w"), lua("if QuestFrame and QuestFrame:IsVisible() then CompleteQuest() return 'if complete' end return 'if complete none'", "the player completes it"), w(1),
                           lua("if QuestFrame and QuestFrame:IsVisible() then GetQuestReward(1) return 'if reward' end return 'if reward none'", "the player takes the reward (it casts 9789, which teaches the weaponsmith)"), w(1.5)]
    acts += status_read("q3", Q_ARM, "5284 after the reward (Rewarded: Yes)")
    acts += [mark("wb"), A({"walk_to": list(MYO_STOP)}, "a player's walk back along the forge floor to Myolor, 2 yd short of him"), mark("wbe")]
    chk = [E("reached X", "trt", after="wi", before="wie", mn=1, premise=True,
             quote="the walk to Ironus ends at (%.1f, %.1f), 2 yd short of him (the `reached X` line of the walk); otherwise the click cannot be made and the step cannot be judged" % IRO_STOP),
           E("Rewarded: Yes", "chat", after="w", before="q3e", mn=1, premise=True,
             quote="premise: 5284 is rewarded after the turn-in (`.quest status 5284`, \"Rewarded: Yes\"); otherwise One is not a weaponsmith and the later steps cannot be judged"),
           E("spell 9789", "wire", after="w", within=4, mn=1, premise=True,
             quote="premise: the reward casts 9789 (RewSpellCast, `w0507:3458-3461`), which teaches Weaponsmith 9787; otherwise One is no weaponsmith and the later steps cannot be judged"),
           E("reached X", "trt", after="wb", before="wbe", mn=1, premise=True,
             quote="the walk back ends at (%.1f, %.1f), 2 yd short of Myolor; otherwise the click cannot be made and the step cannot be judged" % MYO_STOP)]
    s_smith = Step("Weaponsmith", "One walks to Ironus, turns 5284 in and becomes a weaponsmith, then walks back to Myolor (premises)", acts, chk, timeout=120)

    # Offer: BS4.
    acts = [w(1)] + click_read("ko", MYO_GUID, "", "Myolor (GM off), a weaponsmith of 225 with 5284 rewarded")
    chk = dlg_check("ko", ["gossip"], "BS4: a click on Myolor opens a gossip window (`if:258-261`)", opts=1,
                    extra={"opts": "BS4: with Weaponsmith known, 5284 rewarded and Blacksmithing at 225 or more the option \"I wish to become an armorsmith.\" is there, exactly one (`if:248-251`; the title is "
                                   "recorded in the Lua line's o1, unverified); rows: option 0 of menu 5200020 under condition 5200037 (update 20261115100000, D9 closed)"})
    s_offer = Step("Offer", "One clicks Myolor as a weaponsmith of 225: the armorsmith option is offered (BS4)", acts, chk)

    # Switch: BS6.
    acts = lread("pre", "return 'if opt=' .. trtnopt()", "the premise: the window still holds the option")
    acts += [mark("s"), lua("trtS = GetTime() if trtnopt() > 0 then SelectGossipOption(1) return 'if select' end return 'if select none'", "the player picks the option (the switch, `if:303-322`)"), w(0.5)]
    acts += lread("fr", "return 'if frame=' .. trtdlg()", "the window after the select")
    acts += status_read("qs", Q_ARM, "BS6: 5284 after the switch (NONE, not rewarded)")
    acts += [hold_until("trtS", 3.2), say(".gm on"), w(1), SELF, w(0.5), mark("sk2"), say(".setskill 164 225 225", "FALLBACK, a GM read at s+3: the skill is back after the 1 s lambda (the set line, not the error)"), w(1.5), mark("sk2e"), NO_TARGET, w(0.5)]
    acts += list(GM_OFF) + [w(2)] + click_read("k2", MYO_GUID, "", "Myolor (GM off) after the switch") + close_dialog()
    acts += lread("sb", "return trtsb('Weaponsmith') .. ' ' .. trtsb('Armorsmith')", "recorded: the spellbook's specialisation names")
    chk = [E("if opt=1", "lua", after="pre", before="pree", mn=1, premise=True,
             quote="the premise of BS6: the option is in the window (the Offer's read); otherwise there is no switch to judge and the step cannot be judged"),
           E("if frame=none", "lua", after="s", within=1.5, mn=1,
             quote="BS6: the select closes the window (`if:303-322`, CloseGossipMenuFor; rows: gossip script 5200050's last step CLOSE_GOSSIP, one map update after the select): the GossipFrame is hidden in s..s+1"),
           E("[NONE] - Rewarded: No", "chat", after="qs", before="qse", mn=1,
             quote="BS6: 5284 is back to NONE and not rewarded in s..s+2 (`SetSkill(164, 0, 0)` resets every quest with RequiredSkill 164, `Player.cpp:7206-7227`, `if:309`; module defects 2, 3, 11 are recorded, not judged)"),
           E("current maximum set to", "chat", after="sk2", before="sk2e", mn=1,
             quote="BS6: at s+3 the skill is back: `.setskill 164 225 225` answers the set line, not the error (the player's event queue restores it 1000 ms after the wipe, `if:312-321`; rows: RESET_SKILL's 1000 ms restore, script 5200050)")]
    chk += dlg_check("k2", ["gossip"], "BS6: a fresh click on Myolor opens a gossip window", opts=0,
                     extra={"opts": "BS6: after the switch the option is gone (`if:248-256`: the player is an armorsmith now): no gossip option in the window"})
    s_switch = Step("Switch", "One picks the option: the window closes, 5284 is reset, the skill is back after 1 s, the option is gone (BS6)", acts, chk, timeout=120)

    # Clean.
    acts = [say(".gm on"), w(1), SELF, w(0.5)]
    for sid in (SW_SPELL, AS_SPELL) + tuple(reversed(SPELLS_SMITH)):
        acts += [say(".unlearn %d" % sid, "FALLBACK, cleanup: spell %d goes, so One has no Blacksmithing again (lab point 6)" % sid), w(1)]
    acts += DROP_ITEMS
    acts += [say(".quest remove %d" % Q_ARM, "FALLBACK, cleanup: 5284 goes"), w(1.5), mark("sk3"), say(".setskill 164 1 1", "FALLBACK, a GM read: One has no Blacksmithing again (the error line)"), w(1.5), mark("sk3e"), NO_TARGET, w(0.5)]
    acts += status_read("qc", Q_ARM, "the cleanup's read: 5284 is gone")
    acts += list(GM_OFF)
    chk = [E("before using this command", "chat", after="sk3", before="sk3e", mn=1, premise=True, quote="cleanup: One has no Blacksmithing for the next run (not a verdict; a set line means a spell is left, SHEET lab point 6)")]
    chk += status_check("qc", Q_ARM, "NONE", "cleanup: 5284 is gone for the next run (not a verdict)", premise=True, rewarded="No")
    s_clean = Step("Clean", "Cleanup (not judged): the spells and 5284 are removed so a rerun starts from none", acts, chk, timeout=60)

    steps = finish(setup, [s_hello, s_prep, s_smith, s_offer, s_switch, s_clean])
    add("if-myolor", "Myolor-Sunderfury", "Ironforge: One at Myolor Sunderfury: his text, the armorsmith offer and the switch (W2, BS1, BS3, BS4, BS6)", steps, 130,
        SETUP_WHY_2, TRASH_WHY_PLAIN, {}, [Q_ARM], "One", [
            "Measures W2, BS1, BS3, BS4, BS6 (SHEET 5: Setup, Hello, Prepare, Weaponsmith, Offer, Switch, Clean; Myolor 2010, Ironus 2029, Magni 2088 for W2, the quests 5284 / 5283). "
            "Lead faction: One, the level 60 Human Warrior, Alliance, alone, because Myolor is Ironforge's (faction 55, hostile to the Horde) and 5284 is an Alliance quest (RequiredRaces 589); Pali would do "
            "the same as One. Two hops (Magni first for the world proof, the blacksmith's class being the same on both worlds). One learns Blacksmithing by GM for the card (`.learn` 2018, 3100, 3538 and "
            "`.setskill 164 225 225`, FALLBACK, the shortest way to a smith of 225) and unlearns it in Clean; 5284 is taken by FALLBACK `.quest add` with the twelve weapons it asks for in the bags (4 Moonsteel Broadswords 3853, 4 Massive Iron Axes "
            "3855, 2 Heavy Mithril Axes 7941, 2 Big Black Maces 7945, `w0507:3459`; leftovers of an earlier run go first, and again in Clean) "
            "and turned in at Ironus by click after a walk of 15.8 yd along the forge floor, which teaches the weaponsmith (9787). The clicks, the selects and the walk are a player's, GM off; the reads are GM's. "
            "Every window hangs on a mark set by the act (k, w, s) and ends inside its step. "
            "KNOWN FAILS: none. Since the rows update 20261115100000 (D9 closed: the armorsmith and weaponsmith options under conditions 5200037 / 5200038 and the switch as "
            "gossip scripts 5200050 / 5200051) Offer and Switch are expected green on a rows world too, and Hello since 20261114160000 (R1, D8: menu 5200020 -> 3937), so every judged "
            "step is expected green on both modes. The update's two open divergences are not read: a GM sees both options whatever the conditions (every click here is GM off), "
            "and the rows' switch runs one map update after the select (inside every window of Switch). "
            "RECORDED ONLY, module defects 2 and 3 (SHEET 8.2: the switch's `SetSkill(164, 0, 0)` wipes every Blacksmithing quest and every trainer recipe; to be fixed in the module by not wiping the skill, "
            "and these reads stay true after the fix) and defect 11 (a logout inside the 1 s): none is an expect_fail on a C++ world. "
            "Not covered: the E and U rows (SHEET 3): the mirror switch (BS5), the dropped recipes (BS7), the reset quests (BS8), the logout (BS9), the Horde side (BS10)."])


# ---------------------------------------------------------------------------------------------------------------- if-krathok
def card_krathok():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_IF, "the card's Lua helpers: the dialog read, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += hop(M_GUID, "Magni, for the world proof (W2)", "under GM the hop is safe: Magni is hostile to Orko, a hop is GM-only and short; Krathok's class is the same on both worlds, so the proof is Magni's")
    acts += pick_unit(MAGNI) + aiinfo_read() + [NO_TARGET, w(0.5)]
    acts += hop(KRA_GUID, "Krathok Moltenfist in Orgrimmar (map 1)", "the second hop of the Setup: the subject")
    acts += here("sp", KRA_AT, 15, "the place read after the hop: Orko on Krathok's level, within reach")
    acts += [mark("su")]
    chk = aiinfo_checks()
    chk += [here_check("sp", "same-level: the second hop put Orko on Krathok's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 3428 (`.go creature`, `cre`); otherwise cannot judge"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, a hop to Magni (W2) and one to Krathok, nothing hostile near", acts, chk, control=True)

    acts = list(GM_OFF) + [w(2)] + click_read("k", KRA_GUID, "expert craftsmanship", "Krathok (GM off), no specialisation") + close_dialog()
    chk = dlg_check("k", ["gossip"], "BS2: a click on Krathok opens a gossip window (`if:261`, text 3953; rows: R1 menu 5200021 -> 3953, D8 closed)", opts=0, txt=True,
                    extra={"opts": "BS3: with no specialisation there is no option (`if:248-256`; rows: both options of the menu fail their conditions 5200037 / 5200038, update 20261115100000): no gossip option in the window",
                           "txt": "BS2: the window's text holds \"expert craftsmanship\" (text 3953, `nt:54`; unverified string; rows: the same text since R1)"})
    s_hello = Step("Hello", "Orko clicks Krathok with no specialisation: text 3953 and no option (BS2, BS3)", acts, chk)

    s_clean = Step("Clean", "Cleanup (not judged): nothing to undo", [say(".gm on"), w(1)], [])

    steps = finish(setup, [s_hello, s_clean])
    add("if-krathok", "Krathok-Moltenfist", "Ironforge: Orko clicks Krathok Moltenfist in Orgrimmar: his text and no option (W2, BS2, BS3)", steps, 40,
        SETUP_WHY_2, TRASH_WHY_PLAIN, {}, [], "Orko", [
            "Measures W2, BS2, BS3 (SHEET 5: Setup, Hello, Clean; Krathok 3428, Magni 2088 for W2). Lead faction: Orko, the level 60 Orc Warrior, Horde, alone, because Krathok is Orgrimmar's "
            "(faction 29), friendly to the Horde only; Rogo would do the same, Orko is the default Horde lead. Two hops: Magni first under GM for the world proof (Magni is hostile to Orko: the hop is GM-only and short), "
            "then Krathok on map 1. The click and the close are a player's, GM off (2 s after `.gm off`); the reads are GM's. Every window hangs on the mark k and ends inside its step. "
            "KNOWN FAILS: none. Since the rows update 20261114160000 (R1, D8: menu 5200021 -> 3953) every judged step is expected green on both modes. "
            "Not covered: the E and U rows (SHEET 3): the Horde specialisation option and switch (BS10)."])


# ---------------------------------------------------------------------------------------------------------------- if-magni-fight
ATT_ANY = "attack start by %d on " % M_ENTRY
ATT = ATT_ANY + "player ["  # on Orko alone: the wire names another player `player-<guid>`
ATT_OTHER = ATT_ANY + "player-"
SP = "spell %d by %d"
START = "start %%d by %d" % M_ENTRY
TC, KA, AV, CH, SBT, LOH = 23931, 20686, 19135, 22911, 20685, 17233
ROGO = ["by player-"]  # the wire's caster form of a second player: Rogo's opener (the Pair's `when`)
# Pair (MA9, MA10) needs a second Horde attacker on Magni's list. The runner plays a Horde lead alone, so Pair could only ever read "cannot be
# judged" (round 1 and 2) and would keep the card from green; it is played once a lab puts a second Horde player in the group
PAIR = False


def sp(spell):
    return SP % (spell, M_ENTRY)


def T(text, p0, span, quote, since="g", mn=1, **kw):
    """A timed line: the window starts p0 s after the first `attack start by 2784 on player [` after the mark and lasts `span` s."""
    return E(text, after=since, anchor=ATT, plus=p0, within=span, mn=mn, quote=quote, **kw)


def melee_in():
    """The walk into melee: the hold walks the player in with face until Magni is within 11.1 yd, a breath for its last step, then the swing
    starts once within 9.9 yd (a swing from beyond the reach is refused and reddens the step)."""
    return [pick(MAGNI, every=0.5, mx=16), w(0.5), FACE_T, MELEE_ON,
            until("return CheckInteractDistance('target', 2) and true or false", every=0.5, mx=24, face=True,
                  c="the hold walks the player in until Magni is within 11.1 yd, at most 12 s"),
            w(1.5, "a breath for the hold's last step in"),
            until("if CheckInteractDistance('target', 3) then trtswing() return true end return false", every=0.5, mx=12,
                  c="the swing starts once Magni is within 9.9 yd, at most 6 s")]


# the fight's clock: the moment the player enters combat (Magni's pull), stamped by the client, so the holds keep step with the judge's anchor
CLOCK = lua("trtA = nil if not trtR then trtR = CreateFrame('Frame') trtR:RegisterEvent('PLAYER_REGEN_DISABLED') "
            "trtR:SetScript('OnEvent', function() if not trtA then trtA = GetTime() end end) end "
            "return 'if clock ' .. (UnitAffectingCombat('player') and 'in combat' or 'armed')",
            "the fight's clock is armed: the player's entry into combat stamps it (the pull), a combat left from the Setup is recorded")


# the clear: every unit that joined the fight in the first runs or summons a guard on sight (guid, name); see TRASH_WHY_FIGHT
CLEAR = [(1757, "Ironforge Guard"), (2027, "Ironforge Guard"), (2025, "Ironforge Guard"), (2086, "Ironforge Guard"), (2028, "Ironforge Guard"),
         (2081, "Ironforge Guard"), (2085, "Ironforge Guard"), (2024, "Ironforge Guard"), (2023, "Ironforge Guard"), (2079, "Ironforge Guard"),
         (1753, "Royal Historian Archesonus"), (2087, "Senator Barin Redstone"), (2026, "Deliana"), (2573515, "Senator Ryedol")]


def clear_one(guid, name):
    """One unit of the clear: the hop onto it (so the nearest of its name is it, not a corpse farther off), the pick, the hit, the read."""
    n = esc(name)
    return [say(".go creature %d" % guid, "FALLBACK, setup: the hop onto %s %d (the clear's pick is the unit at the hop)" % (name, guid)), w(2.5),
            pick(name, every=0.5, mx=8), w(0.3),
            say(".damage 6000", "FALLBACK, the trash: %s %d dies (6000 is more than its health); Magni is not hit (`.damage` hits the selected unit)" % (name, guid)),
            w(1), lua("return trtdown('%s')" % n, "the clear's read: %s %d is the target and dead" % (name, guid)), w(0.3)]


def card_fight():
    acts = start_up() + [lua(LUA_FIGHT, "the fight's own Lua helpers: the clear's read, MA7's distance watch, Last's blow on a landed swing"),
                         say(HOP_FIGHT, "FALLBACK, setup: the hop to the fight spot 4 yd in front of Magni, GM on (his pull is not yet possible)"), w(8)]
    acts += [mark("cl")]
    for guid, name in CLEAR:
        acts += clear_one(guid, name)
    acts += [mark("cle"), say(HOP_FIGHT, "FALLBACK, setup: the hop back to the fight spot, GM on"), w(8)]
    acts += here("sp", M_AT, 15, "the place read after the hop: Orko on Magni's level, within reach (2D to his spawn)")
    acts += pick_unit(MAGNI) + aiinfo_read()
    acts += [w(1)]
    acts += pick_unit(MAGNI) + lread("hp", "return trthp()", "the premise: Magni is out of combat with full health after the clear")
    acts += [NO_TARGET, w(0.5), mark("su")]
    chk = [here_check("sp", "same-level: the hop put Orko on Magni's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 2088 (`.go xyz`, `cre`); otherwise cannot judge")]
    chk += aiinfo_checks()
    chk += [E("if down ", "lua", after="cl", before="cle", mn=len(CLEAR), premise=True,
              quote="the clear: each of the %d units is read dead after its hit, the ten Ironforge Guards, Archesonus, Barin, Deliana and Ryedol "
                    "(SHEET 5.1; a corpse from an earlier run reads dead too); otherwise one stands and joins the fight or summons a guard, and the card cannot be judged" % len(CLEAR)),
            E("if hp=full combat=no", "lua", after="hp", before="hpe", mn=1, premise=True,
              quote="Magni is out of combat with full health at the Setup's end (the clear hit only guards); otherwise a timer may already run and the card cannot be judged"),
            F(ATT_ANY, "wire", after="s0", before="su", premise=True,
              quote="nobody pulled Magni in the Setup: no `attack start by 2784` from the first line to the Setup's end; otherwise a timer already runs and the card cannot be judged"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the guards and the guard-summoning nobles round Magni killed, the fight spot in front of him, his AI class (W2)", acts, chk, control=True, timeout=200)

    # Alone: only Orko goes in; MA1-MA3, MA5-MA8.
    acts = [CLOCK, mark("g")] + list(GM_OFF) + melee_in()
    acts += [wait_for("wire", ATT, 12, after="g"), mark("a"),
             lua("if not trtA then trtA = GetTime() return 'if stamp late' end return 'if stamp ' .. string.format('%.1f', GetTime() - trtA)",
                 "the clock of the fight: the stamp of the entry into combat (or now, when none came), and how long ago it was")]
    for t in (6, 12, 18):
        acts += [hold_until("trtA", t), SWING]
    # the swing stops before Knock Away (a+19..a+22): a knocked-back player's running swing is refused for range
    acts += at("trtA", 19, "k") + [MELEE_OFF, lua("return trtfararm()", "MA7, a record: from k on, the client watches Orko's distance to Magni every frame")]
    acts += [hold_until("trtA", 23.3)]
    acts += lread("fr", "return trtfarw()", "MA7, a record: whether Orko was 11.1 yd or more from Magni for 0.4 s in a row between k and a+23.3")
    acts += melee_in()
    acts += [hold_until("trtA", 28), SWING]
    acts += [hold_until("trtA", 31), mark("lt"), say(".list threat", "FALLBACK, a GM read: Magni's threat list at a+31 (the selection is Magni), Rogo must not be on it"), w(1.5), mark("lte"),
             hold_until("trtA", 32.5)]
    if not PAIR:
        # no Pair: the second Knock Away (a+39..a+42) falls here; the swing stops before it and starts again in reach after the landing
        acts += [hold_until("trtA", 38.5), MELEE_OFF, hold_until("trtA", 43.5)] + melee_in() + [hold_until("trtA", 47), SWING, hold_until("trtA", 47.5)]
    acts += [mark("ae")]
    chk = [E(ATT, "wire", after="g", within=4, mn=1, quote="MA1: Magni aggroes the Horde player in his sight by the GM-off mark and attacks him (`if:207`; rows: `CreatureEventAI` melee): wire `attack start by 2784 on player [` (Orko) in g..g+4"),
           T("Magni Bronzebeard hits you", 0, 12, "MA1: and he melees Orko: three of his hits in the combat log in a..a+12 (the speaker string and the verb are unverified until a first run)", mn=3, log="combat",
             any_=["Magni Bronzebeard crits you"]),
           T(sp(TC), 14, 3, "MA2: Thunder Clap 23931 at 15 s (`if:124`, `if:191-197`; rows: R1 rule 5200004, D1): wire `spell 23931 by 2784` in a+14..a+17"),
           T(sp(TC), 29, 3, "MA2: and again 15 s later: in a+29..a+32"),
           T(sp(KA), 19, 3, "MA3: Knock Away 20686 at 20 s (`if:123`, `if:175-181`; rows: R1 rule 5200002, D1): wire `spell 20686 by 2784` in a+19..a+22"),
           T(sp(AV), 24, 3, "MA5: Avatar 19135 at 25 s (`if:125`, `if:183-189`; rows: R1 rule 5200003, D1): wire `spell 19135 by 2784` in a+24..a+27"),
           F(sp(CH), "wire", after="g", anchor=ATT, within=19,
             quote="MA6: no Charge while the victim stands in melee (`if:199-205`: the 8 yd minimum): no `spell 22911 by 2784` from a to Knock Away's mark k (the timer is due from a+10)"),
           # MA7 (the Charge on a victim 8-25 yd off) is not judged: Knock Away throws Orko about 13 yd and Magni runs under the flight, so
           # he stands beside Orko at the landing (i1-20261114-131435: his moves follow 0.6 s after the knock), and a Knock Away that misses
           # throws no one (the first one in both runs of round 2). The far read `if far=` stays a record
           F(sp(SBT), "wire", any_=["start 20685 by %d" % M_ENTRY], after="g", anchor=ATT, within=32,
             quote="MA8: no Storm Bolt while one attacker is on his list (`if:153-173`: position 1 of a list of one is null): no `spell 20685 by 2784` and no `start` of it in a..a+32"),
           E("Player Orko (", "chat", after="lt", before="lte", mn=1, premise=True,
             quote="the threat read came: Orko is on Magni's list at a+31 (`.list threat`, `Commands.cpp:1381-1398`); otherwise cannot judge"),
           F("Player Rogo (", "chat", after="lt", before="lte", premise=True,
             quote="and Rogo is not (a second attacker on the list would make MA8 and the timers not the one-attacker case); otherwise cannot judge")]
    s_alone = Step("Alone", "Only Orko goes in: Magni melees, Thunder Clap, Knock Away, Avatar on their timers, no Charge in melee, no Storm Bolt with one attacker (MA1-MA3, MA5, MA6, MA8)", acts, chk, timeout=120)

    # Pair: Rogo's opener at a+33 puts a second attacker on the list; MA9, MA10. A Horde lead plays alone (no bots), so without Rogo the step is not applicable.
    acts = [MELEE_ON, SWING] + at("trtA", 33, "t")
    acts += [say(".bot attack Rogo", "the player's own bot command: Rogo attacks Magni from the pin (harmless chat error when no Rogo is in the party)"),
             mark("lt2"), say(".list threat", "FALLBACK, a GM read, recorded: Magni's threat list at t+1"), w(1.5), mark("lt2e"),
             # the swing stops before the second Knock Away (a+39..a+42) and starts again after the landing, in reach
             hold_until("trtA", 38.5), MELEE_OFF, hold_until("trtA", 43.5)] + melee_in()
    acts += [hold_until("trtA", 47), SWING, hold_until("trtA", 47.5), mark("pe")]
    chk = [E(sp(SBT), "wire", after="t", within=3, mn=1, when=ROGO, when_log="wire",
             quote="MA9: with a second attacker on his list Storm Bolt (`if:153-173`; rows: R1 rule 5200001, D1, D2): `spell 20685 by 2784` in t..t+3 after Rogo's opener (Rogo's opener on the wire is the guard; without it not applicable)"),
           E(sp(SBT), "wire", after="t", anchor=sp(SBT), plus=0.8, within=2.7, mn=1,
             quote="MA9: and a second bolt on the victim 0.8..3.5 s after the first (D2, accepted: the window holds both bolts; with no first bolt the anchor is missing and the clause is not judged)"),
           F(sp(SBT), "wire", after="t", anchor=sp(SBT), plus=4.5, within=5.5,
             quote="MA10: no third Storm Bolt in b1+4.5..b1+10 (the next pair is 10 s after the second bolt, `if:160-163`; rows: repeat 11 s, D1, D2): the next one is recorded, not judged")]
    s_pair = Step("Pair", "Rogo's opener puts a second attacker on his list: Storm Bolt on a random one, then on the victim, no third within 10 s (MA9, MA10); not applicable without Rogo", acts, chk, timeout=75)

    # Errors: the fight goes on 6 s; MA14 recorded only.
    acts = [MELEE_ON, SWING, mark("e"), w(2.5)] + gps_probe("pr") + [pick(MAGNI, every=0.5, mx=16), w(0.5), SWING, w(2.5), mark("ee"),
                                                                     MELEE_OFF]
    chk = [E("X: ", "chat", after="e", before="ee", mn=1, premise=True,
             quote="the `.gps` reply came inside the window: the GM reads still answer 6 s into the fight (a chat line, not silence from a dead one)")]
    s_errors = Step("Errors", "The fight goes on 6 s more: no new console error; the area check's line (MA14) is recorded, not judged", acts, chk, timeout=60)

    # Last: a killing blow; MA11.
    acts = melee_in() + [mark("l0"), lua("return trtblow()", "the blow is armed: it is said the moment one of Orko's swings has landed"), mark("lb"),
                         until("return trtL ~= nil", every=0.25, mx=40, mk="l", c="the blow went out (`.damage 999300`, FALLBACK, the killing blow by the shortest way: "
                               "the subject is what Magni does with it), at most 10 s"), MELEE_OFF, w(0.3)]
    acts += lread("bl", "if trtL then return 'if blow sent' end return 'if blow none'", "the blow's own read: it went out")
    acts += [hold_until("trtL", 2)] + lread("p1", "return trtpct()", "Magni's health at l+2")
    acts += [hold_until("trtL", 4)] + lread("p2", "return trtpct()", "Magni's health at l+4")
    chk = [E("if blow sent", "lua", after="bl", before="ble", mn=1, premise=True,
             quote="premise: the blow went out on a landed swing (no swing landed in 10 s, and nothing was hit); otherwise cannot judge"),
           F(START % SBT, "wire", after="l0", before="l", premise=True,
             quote="premise: no `start 20685 by 2784` from the arming to the blow (a Storm Bolt in its cast keeps Lay on Hands off, MA12's case); otherwise cannot judge"),
           E(sp(LOH), "wire", after="lb", within=12, mn=1,
             quote="MA11: a killing blow: Lay on Hands 17233 (`if:131-139`, `Spell.cpp:3683-3710`; rows: R1 rule 5200007, D3): `spell 17233 by 2784` from the arming "
                   "to 2 s after the blow (the blow comes on the first landed swing, at most 10 s after the arming)"),
           E("if pct=ok", "lua", after="p1", before="p1e", mn=1,
             quote="MA11: and his health is at least 95% at l+2 (the hit cut to 1 health, then healed to full at his next spell update)"),
           E("if pct=ok", "lua", after="p2", before="p2e", mn=1, quote="MA11: and at l+4")]
    s_last = Step("Last", "A killing blow: Magni casts Lay on Hands and stands at full health (MA11)", acts, chk, timeout=60)

    # Clean.
    acts = [say(".gm on", "FALLBACK, cleanup: the GM mode makes Magni let go of Orko"), w(1), pick(MAGNI, every=0.5, mx=16), w(0.5),
            lua("if UnitIsDead('target') then SendChatMessage('.respawn', 'SAY') return 'if resp' end return 'if alive'", "FALLBACK, cleanup: a dead Magni is respawned (the selection is Magni)"), w(3),
            pick(MAGNI, every=0.5, mx=16), w(0.5)]
    acts += aiinfo_read("ai2", "FALLBACK, a GM read: Magni answers again (premise: he is back)")
    acts += [say(HOP_AWAY, "FALLBACK, cleanup: Orko goes 76 yd west onto the hall floor"), w(5), pick(MAGNI, every=0.5, mx=16), w(0.5),
             until("return trthp() == 'if hp=full combat=no'", every=1, mx=30, c="the wait for Magni to leave combat and heal")]
    acts += lread("hq", "return trthp()", "Magni has let go and is whole again") + [NO_TARGET, w(0.5)]
    chk = [E("AIName: ", "chat", after="ai2", before="ai2e", mn=1, premise=True, quote="cleanup: Magni answers `.npc aiinfo` again, so he is alive (not a verdict)"),
           E("if hp=full combat=no", "lua", after="hq", before="hqe", mn=1, premise=True,
             quote="cleanup: Magni is out of combat with full health within 30 s (not a verdict); the guards come back after 300 s (`cre`)")]
    s_clean = Step("Clean", "Cleanup (not judged): a dead Magni is respawned, Orko goes 76 yd off and Magni heals", acts, chk, timeout=90)

    steps = finish(setup, [s_alone] + ([s_pair] if PAIR else []) + [s_errors, s_last, s_clean])
    # the known console line of module defect 1 arrives every 2.5 s of the fight on C++, first in Alone: Alone reads no console;
    # the later steps read only new texts (`new_only`)
    for st in steps:
        if st.name == "Alone":
            st.checks = [c for c in st.checks if not c.get("forbid_err")]
        elif st.name in ("Pair", "Errors", "Last", "Clean"):
            st.checks = [FERR(c["after"], "a new console error while the step plays (the area check's known line of module defect 1 is an earlier text)", new_only=True)
                         if c.get("forbid_err") else c for c in st.checks]
    add("if-magni-fight", "Magni-Bronzebeard", "Ironforge: Orko fights King Magni Bronzebeard: Thunder Clap, Knock Away, Avatar, Charge, Lay on Hands (W2, MA1-MA3, MA5, MA6, MA8, MA11, MA14)",
        steps, 260, "the fixed cost of a run: god mode, the clear of the guards and the guard-summoning nobles round Magni, the fight spot and his AI class (W2)",
        TRASH_WHY_FIGHT, {}, [], "Orko", [
            "Measures W2, MA1-MA3, MA5, MA6, MA8, MA11, MA14 (SHEET 5: Setup, Alone, Errors, Last, Clean; Magni 2088, the Ironforge Guards round him). Lead faction: Orko, the level 60 Orc Warrior, Horde, "
            "ALONE, because only the Horde can attack the Alliance's king (faction 55 is hostile to the Horde only); Rogo would do the same, Orko is the default Horde lead. "
            "SHEET POINT NOT FOLLOWED: the SHEET groups Orko with Rogo as the second attacker, but the runner plays a Horde lead alone (a `party` naming anyone after it and `companion` bots, all Human, are refused), "
            "so no Rogo can join and Pair has no second attacker: without one its clauses could only read \"cannot be judged\" (rounds 1 and 2), so Pair (MA9, MA10) is left out until a lab puts a second Horde player in the group by hand (SHEET lab point 1; the generator's PAIR switch). Setup: GM on, the clear (each unit of `trash_why` after its own `.go creature` hop, "
            "picked by name at the hop, `.damage 6000`, read dead; round 1 picked by name from the fight spot and hit the first guard's corpse five times more), the hop back, "
            "Magni's AI class (W2), then a fresh `trthp()` premise. Magni is not alone in the room: his own guard call (SUMMON_GUARD in his `flags_extra`, `Creature.cpp:3558-3559`) "
            "brings one summoned Ironforge Guard at the pull in both modes, which fights Orko and stays off Magni's threat list; the threat read at a+31 is the proof that Magni fights one attacker. The pull is Orko's: mark g, then `.gm off` and `.gm visible on`, the pick, the hold "
            "`{ melee = true }` walking him in with face to 11.1 yd, and `AttackTarget()` once and only within 9.9 yd (every later swing too). Alone: every window hangs on the first "
            "`attack start by 2784 on player [` after g (a); the holds run on the client's stamp of Orko's entry into combat (PLAYER_REGEN_DISABLED), the same moment. Knock Away's mark k is set on "
            "that clock at a+19 and the swing stops there, so the knockback finds no running swing; MA7 (the Charge on a victim 8-25 yd off) is recorded, not judged: Knock Away throws Orko about 13 yd and Magni runs under the flight, so he stands beside "
            "Orko at the landing (round 1), and a Knock Away that misses throws no one (round 2); the far read `if far=` stays a record. Then Orko walks back in. The second "
            "Knock Away (a+40) falls in Alone too: the swing stops at a+38.5 and starts again in reach after a+43.5; the third (a+60) may fall in Last, whose swing runs only "
            "from the walk in to the blow. "
            "The rows' timers are the EventAI 500 ms rules of R1, so the windows are the C++ time -1..+2 s. "
            "KNOWN FAILS: none. Since the rows update 20261114160000 (R1) Thunder Clap, Knock Away, Avatar, the Charge and Lay on Hands at the blow exist as rows (D1, D3 closed), "
            "so every judged step is expected green on both modes. "
            "RECORDED ONLY, module defect 1 (SHEET 8.2): on C++ `if:208` calls `EnterEvadeIfOutOfCombatArea` and the core writes \"EnterEvadeIfOutOfCombatArea used for creature entry 2784\" every 2.5 s "
            "of the fight; Alone reads no console and the later steps read only new texts (`new_only`), so that line is left out and any other error is red. "
            "Last: a killing blow `.damage 999300` is cut to 1 health in both modes (C++ `if:131-139`, rows R1 5200007) and healed at his next spell update (Lay on Hands, once per life). "
            "The blow is said by the client the moment one of Orko's swings lands, so his swing timer has just begun: round 1 said it with no swing running, the `.damage` started "
            "Orko's swing (`Unit.cpp:926-931`), its ready timer hit for 29 in the same update and killed Magni at 1 health before Lay on Hands landed. A dead Magni is respawned by Clean. "
            "Run it alone on its world: the fight and the guard call reach the whole Royal Quarter, and the clear kills the guards for 300 s, Archesonus and Barin for 430 s, "
            "Ryedol for 300 s and Deliana for 25000 s (no Ironforge card uses them). "
            "Not covered: the E and U rows (SHEET 3): the threat cut (MA4), the stacked Storm Bolt in the cast (MA12), the second killing blow (MA13), a second pull (MA15), the guard call (MA16)."],
        timeout=timeout_of(200))


# ---------------------------------------------------------------------------------------------------------------- render
def render(c):
    L = []
    L.append("# GENERATED by test-cases/Ironforge/if_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Ironforge/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the clicks, the select, the pull and the fight where the flow can be played; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    L.append("# Lead faction: %s." % ("Orko, the Horde lead (Horde content), alone" if c.lead == "Orko" else "One, the Alliance lead (Alliance content), alone"))
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = %d" % (1 if c.cid == "if-krathok" else 0))
    L.append("instanced = false")
    L.append('module = "mod-zone-ironforge"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "if"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Ironforge"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-ironforge/",')
    L.append("]")
    L.append('dungeon = "Ironforge"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-ironforge/", "trt:crates/trt/", "rows:20261114160000", "rows:20261115100000"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv([c.lead]))
    L.append("group = false")
    L.append("")
    if c.quest:
        L.append("[setup]")
        L.append("quests_absent = [%s]" % ", ".join(str(q) for q in c.quest))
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, quest, lead, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = "clear" if cid == "if-magni-fight" else "n/a"
        self.quest, self.lead = quest, lead
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quest, lead, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quest, lead, header, timeout))


def main():
    card_fight()
    card_turnin()
    card_mekkatorque()
    card_myolor()
    card_krathok()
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
