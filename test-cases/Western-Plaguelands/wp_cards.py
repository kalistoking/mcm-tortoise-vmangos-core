#!/usr/bin/env python
"""The Western Plaguelands test cards: the generator of test-cases/Western-Plaguelands/*/wp-*/card.toml (6 cards: wp-cauldrons-alliance, wp-cauldrons-horde,
wp-watchtowers, wp-focuser-arbington, wp-focuser-dithers, wp-lorik-fight).

Spec: test-cases/Western-Plaguelands/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan, 5.1 the card spec). Each card is one
card for both modes: played on a C++ world (mod-zone-western-plaguelands loaded: i1 / i2 / w2) and on a rows world (the module not loaded: i3 / w1; the rows do
not exist yet, SHEET R1). wp-cauldrons-alliance, wp-watchtowers and wp-focuser-arbington play One (Alliance, alone); wp-cauldrons-horde and wp-focuser-dithers
play Orko (Horde, alone); wp-lorik-fight plays Pali (Alliance, alone). `python -I wp_cards.py` writes the cards; `--check` writes nothing and exits 1 when a file
differs. The helpers up to the line `# ==== Western Plaguelands pieces` are those of test-cases/Thunder-Bluff/tb_cards.py; `gps_probe` is that of
test-cases/Blackrock-Spire/bs_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Western-Plaguelands/wp_cards.py"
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


# ==== Western Plaguelands pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "wp_floor.tsv"), "test-cases/Western-Plaguelands/wp_cards.py", check=CHECK_ONLY)

TRIG = "The Scourge Cauldron"
# the four cauldrons: the trigger's spawn guid (`cre`) and position, the start spot 70 yd out (SHEET 5), the Lord, the quests (Alliance / Horde), the key, the bottle
CAULDRONS = {
    "felstone": dict(guid=45420, trig=(1726.79, -1179.0, 59.3389), start=(1662.1, -1152.2), zh=59.0, lord=11075, lname="Cauldron Lord Bilemaw",
                     qa=5216, qh=5229, key=13194, bottle=13186, area="Felstone Field"),
    # the Haunt and Gahrron start spots sit on a line clear of objects (vmap height none, 1.5 yd each side, 22-72 yd out): the first lines met an object 46-50 yd from the trigger
    "haunt": dict(guid=45422, trig=(1474.86, -1867.65, 58.6227), start=(1484.6, -1798.3), zh=61.5, lord=11076, lname="Cauldron Lord Razarch",
                  qa=5222, qh=5233, key=13197, bottle=13188, area="the Writhing Haunt"),
    "dalson": dict(guid=45421, trig=(1867.25, -1563.51, 59.4606), start=(1867.2, -1493.5), zh=59.0, lord=11077, lname="Cauldron Lord Malvinious",
                   qa=5219, qh=5231, key=13195, bottle=13187, area="Dalson's Tears"),
    "gahrron": dict(guid=45419, trig=(1680.6, -2282.77, 59.1679), start=(1690.9, -2213.5), zh=60.0, lord=11078, lname="Cauldron Lord Soulwrath",
                    qa=5225, qh=5235, key=13196, bottle=13189, area="Gahrron's Withering"),
}


def legs_of(C):
    """The walk-in legs: the points 50, 30 and 25 yd from the trigger on the line from the start spot (70 yd)."""
    t, s = C["trig"], C["start"]
    d = math.hypot(s[0] - t[0], s[1] - t[1])
    assert 69.5 <= d <= 70.5, (C["area"], d)
    return [(round(t[0] + (s[0] - t[0]) * r / d, 1), round(t[1] + (s[1] - t[1]) * r / d, 1)) for r in (50, 30, 25)]


for _k, _C in CAULDRONS.items():
    _C["legs"] = legs_of(_C)
    _what = "%s: the start spot, 70 yd from the trigger" % _C["area"]
    _C["fb_start"] = FLOOR.go(0, _C["start"][0], _C["start"][1], _C["zh"], _what)
    _C["start_z"] = FLOOR.z(0, _C["start"][0], _C["start"][1], _C["zh"], _what)

# the four towers: the unit's spawn (`cre`), the torch spot between the unit and its focus object (SHEET 5), a hint for the floor
TOWERS = [
    dict(n=1, name="Andorhal Tower One", entry=10902, guid=45429, pos=(1314.08, -1305.33, 63.7871), spot=(1309.5, -1311.8), zh=63.8),
    dict(n=2, name="Andorhal Tower Two", entry=10903, guid=45427, pos=(1467.73, -1403.47, 67.0566), spot=(1474.6, -1409.1), zh=67.8),
    dict(n=3, name="Andorhal Tower Three", entry=10904, guid=45428, pos=(1553.46, -1488.11, 67.7152), spot=(1555.7, -1479.3), zh=67.7),
    dict(n=4, name="Andorhal Tower Four", entry=10905, guid=45426, pos=(1329.93, -1587.96, 61.1981), spot=(1320.9, -1588.9), zh=61.2),
]
for _T in TOWERS:
    _what = "the torch spot of tower %d, between its unit and its focus object" % _T["n"]
    _T["fb_spot"] = FLOOR.go(0, _T["spot"][0], _T["spot"][1], _T["zh"], _what)
    _T["spot_z"] = FLOOR.z(0, _T["spot"][0], _T["spot"][1], _T["zh"], _what)
    dx, dy = _T["spot"][0] - _T["pos"][0], _T["spot"][1] - _T["pos"][1]
    dd = math.hypot(dx, dy)
    _T["dist"] = dd
    # the step 3 yd on past the spot (the credit waits for One's next move) and the walk 12 yd past the tower on its far side
    _T["step"] = (round(_T["spot"][0] + dx / dd * 3, 1), round(_T["spot"][1] + dy / dd * 3, 1))
    _T["past"] = (round(_T["pos"][0] - dx / dd * 12, 1), round(_T["pos"][1] - dy / dd * 12, 1))
    assert 6 <= dd <= 11, (_T["n"], dd)

ARB_G, ARB_E, ARB_AT = 45242, 11056, (965.135, -1417.87, 66.5527)
VAL_G, VAL_AT = 45239, (957.713, -1419.47)
DIT_G, DIT_E, DIT_AT = 28415, 11057, (1751.82, -729.987, 60.1524)
DER_G, DER_AT = 28421, (1760.79, -723.177)
LOR_G, LOR_E, LOR_AT = 48616, 1846, (2857.62, -1515.51, 145.785)
PAL1_G, PAL1_AT = 48595, (2843.01, -1528.43, 151.38)  # a platform his loop crosses: 5.7 yd from it at the nearest
LOR_FAR, LOR_NEAR, LOR_AOE = 42, 36, 27  # Setup: the clear when he is over 42 yd off, the fight's start when he comes back under 36
Q_ARB_REWARD, Q_DIT_REWARD = 5237, 5238
Q_ARB_PREV, Q_DIT_PREV = 5226, 5236  # each reward quest's PrevQuestId: 5237 needs 5226 rewarded, 5238 needs 5236 (`w0516:3348-3357`)
QT_REWARD = "Mission Accomplished!"
Q_TOWER = 5097
ITEM_FOCUSER, ITEM_TORCH, ITEM_MEDAL = 13370, 12815, 15799
ITEM_SWORDS = (15800, 15801)  # the choice rewards of 5237 / 5238 (Intrepid / Valiant Shortsword)
TORCH_CD = 125  # the torch's spell 17016 has a 120 s cooldown (`it` 12815 spellcooldown_1 120000): the next tower waits for it, under .gm on
SPELL_FOCUSER, SPELL_TORCH = 17529, 17016
S_AURA, S_BLAST, S_SHIELD, S_HOLY, S_SLAM = 8990, 10833, 13874, 15493, 15655
LORIK = "High Protector Lorik"


def stand_between(a, b, d):
    """The point d yd from a on the line to b (2D)."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    return (round(a[0] + (b[0] - a[0]) / L * d, 1), round(a[1] + (b[1] - a[1]) / L * d, 1))


VAL_STAND = stand_between(VAL_AT, ARB_AT, 2.5)  # 2.5 yd from Valorfist toward Arbington (7.6 yd apart)
ARB_STAND = stand_between(ARB_AT, VAL_AT, 2.5)
DER_STAND = stand_between(DER_AT, DIT_AT, 2.5)
DIT_STAND = stand_between(DIT_AT, DER_AT, 2.5)

CLS_TRIG = ("npc_the_scourge_cauldronAI", ["AggressorAI", "CreatureEventAI"])
CLS_TOWER = ("npc_andorhal_towerAI", ["AggressorAI", "CreatureEventAI"])
CLS_LORIK = ("npc_highprotectorlorikAI", ["AggressorAI", "CreatureEventAI"])

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-western-plaguelands loaded: the cauldron trigger's, the towers' and Lorik's AIs and the "
    "gossip of Dithers and Arbington) and on a rows world (rows run: i3 / w1, the module not loaded: the triggers and the towers are AggressorAIs that never get a "
    "sight call, Lorik fights by melee alone, Dithers and Arbington offer only the vendor option; the rows update 20261114120000 of SHEET 8.2 R1 is applied on all five worlds, so a rows world now runs the rows, and `depends` holds `rows:20261114120000`). The world picks the mode; the card neither cleans nor switches it, and the Setup records the AI class of its "
    "subject as the world proof (W2: `.npc aiinfo`; Dithers and Arbington have no `GetAI`, so their cards hop first to a trigger or a tower for it). "
    "Quote keys: wp = modules/mod-zone-western-plaguelands/src/western_plaguelands.cpp, ldr = src/mod_zone_western_plaguelands_loader.cpp, w0510 = "
    "sql/database_updates/world/20260510092659_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, cre = sql/base/tw_world_creature.sql; "
    "the rows of SHEET 1 (W, CA, AT, GO, LO) and the D numbers are cited in the quotes. "
    "Setup is the shortest legal way to the subject: god mode, the quest premises before any hop near a cauldron (a GM with the quest still triggers it, CA11), the hop to "
    "the subject (two where W2 needs another unit, each with a `setup_reason`), the same-level premise, the AI read and, where hostiles stand on the way, the AoE clear by "
    "`.aoedamage` under .gm on with its deaths as a premise. GM is used only for the hops, the reads, the clears and the FALLBACK quest and item moves; every dialog read "
    "and every walk-in is made with GM off (a GM skips the gossip conditions), and every wire window starts at least 2 s after `.gm off`, because a GM is sent what a "
    "player is not and the client drops it only at the next visibility pass (`GameObject.cpp:1278-1284`); the one exception is a unit's `attack start` on the player, "
    "which a GM cannot draw, so Lorik's pull window opens at the mark just before `.gm off` (he pulls 1-2 s after it). A quest's server state is read by `.quest status <id>` "
    "(\"Quest ID: N - [COMPLETE]\", `Commands.cpp:4276`); never `.quest complete` as a premise: it leaves spell-cast counters at 0. A creature aggroes a level 60 "
    "from about 23 yd (`Creature.cpp:2070-2117`), so every start spot and every walk leg ends on cleared open ground. The client's texts (the gossip texts, the option "
    "titles, the quest-log objective strings) are unverified until a first run records them: the judged reads are the dialog kind, the option counts, a tolerant "
    "word of each text, the objective's done flag, `.quest status`, the bag scan (benilla has no GetItemCount) and the wire `seen <entry>` / `spell <id> by <entry>` "
    "records; the wire's creation word is `seen`, as in the other zone cards (SHEET lab point 9). A chat or wire forbid carries a `.gps` reply inside its window, so "
    "an empty log cannot pass as green. A rows spell-list or event tick is 1.25-1.35 s, so a window that a rows world needs later is 1.5 s wider at its end. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.")

LUA_WP = (
    # the watch: the `.gps` parse, the cast counter, whether the client swings (PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT: AttackTarget() toggles, so a
    # swing is started only when none runs) and the last red error text (UI_ERROR_MESSAGE: a refused quest reward, a full bag)
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') end "
    "for _, e in ipairs({ 'CHAT_MSG_SYSTEM', 'SPELLCAST_START', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'UI_ERROR_MESSAGE' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'SPELLCAST_START' then trtCast = (trtCast or 0) + 1 return end "
    "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true return end if event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false return end "
    "if event == 'UI_ERROR_MESSAGE' then trtUE = tostring(arg1) return end "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) trtCast = 0 return 'watch' end "
    # the free bag slots (a quest reward needs one per item it gives)
    "function trtfree() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do if not GetContainerItemLink(b, s) then n = n + 1 end end end return n end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the item used by hand from the bags
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'wp use ok' end end end "
    "return 'wp use none' end "
    # the dialog as the client has it: which frame, the option count and the active-quest count of a gossip window, whether the window's text holds one of the words
    "function trtdlg() if GossipFrame and GossipFrame:IsVisible() then return 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then return 'quest' end return 'none' end "
    "function trtnopt() local t = { GetGossipOptions() } return math.floor(table.getn(t) / 2) end "
    # benilla's GetGossipActiveQuests and GetGossipAvailableQuests give two values per quest (title, level)
    "function trtnact() local t = { GetGossipActiveQuests() } return math.floor(table.getn(t) / 2) end "
    "function trttxt(words) if GossipFrame and GossipFrame:IsVisible() then "
    "local x = tostring(GetGossipText()) for _, w in ipairs(words) do if string.find(x, w, 1, true) then return 'ok' end end end return 'no' end "
    "function trtread(words) local d = trtdlg() local o, a = 0, 0 if d == 'gossip' then o = trtnopt() a = trtnact() end "
    "return 'wp dlg=' .. d .. ' opts=' .. o .. ' act=' .. a .. ' txt=' .. trttxt(words) end "
    "function trtclose() local r = 'none' if GossipFrame and GossipFrame:IsVisible() then CloseGossip() r = 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then CloseQuest() r = 'quest' end return 'wp closed ' .. r end "
    # the select, only when the window is the one the step means (the options count and a word of the text)
    "function trtsel(n, words, need) if trtdlg() == 'gossip' and trtnopt() >= need and (not words or trttxt(words) == 'ok') then SelectGossipOption(n) return 'wp select ' .. n end "
    "return 'wp select none' end "
    # the turn-in by the quest's title (the greeting's and the gossip's lists; the gossip lists give two values per quest)
    "function trtturnin(t) if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumActiveQuests() do "
    "if string.find(tostring(GetActiveTitle(i)), t, 1, true) then SelectActiveQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipActiveQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipActiveQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    # the watchtower quest's objectives by their done flags (the texts are unverified and only recorded)
    "function trtobjs() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local ti = GetQuestLogTitle(i) "
    "if ti and string.find(ti, 'Watchtowers', 1, true) then SelectQuestLogEntry(i) local n = GetNumQuestLeaderBoards() local d = 0 local tx = '' "
    "for j = 1, n do local a, b, done = GetQuestLogLeaderBoard(j) if done then d = d + 1 end tx = tx .. tostring(a) .. ';' end "
    "return 'wp objs=' .. d .. ' of ' .. n .. ' txt=' .. tx end end return 'wp objs=noquest' end "
    # one tick of a fight with the named Lord: the pick, the swing only when the client is not swinging (AttackTarget() on a running swing stops it);
    # true when he is dead, or when no such unit was found in 6 ticks (no Lord comes: nothing to fight)
    "function trtlord(n) if UnitName('target') ~= n then trtNL = (trtNL or 0) + 1 TargetByName(n, true) return trtNL >= 6 end "
    "trtNL = 0 if UnitIsDead('target') then return true end if not trtSwing then AttackTarget() end return false end "
    "function trtlstate(n) if UnitName('target') ~= n then return 'wp lord=none' end if UnitIsDead('target') then return 'wp lord=dead' end return 'wp lord=alive' end "
    # Lorik as the client has him: his health against the maximum, and whether he is in combat
    "function trtlhp() if UnitName('target') ~= 'High Protector Lorik' then return 'wp lhp=wrong' end "
    "if UnitIsDead('target') then return 'wp lhp=dead' end local h, m = UnitHealth('target'), UnitHealthMax('target') "
    "return 'wp lhp=' .. ((m > 0 and h >= m) and 'full' or ('low ' .. h .. '/' .. m)) .. ' combat=' .. (UnitAffectingCombat('target') and 'yes' or 'no') end "
    # one tick of the distance read: the selected Lorik's own `.gps` against the point (px, py); nil while the pick or the reply is pending
    "function trtdist(px, py) if UnitName('target') ~= 'High Protector Lorik' then trtGX = nil TargetByName('High Protector Lorik', true) return nil end "
    "if trtGX == nil then SendChatMessage('.gps', 'SAY') return nil end "
    "trtLD = math.sqrt((trtGX - px) ^ 2 + (trtGY - py) ^ 2) trtGX = nil return trtLD end "
    # true when that read says he is farther than lim from the point (trtfar) or nearer than lim (trtnear)
    "function trtfar(px, py, lim) local d = trtdist(px, py) return d ~= nil and d > lim end "
    "function trtnear(px, py, lim) local d = trtdist(px, py) return d ~= nil and d < lim end "
    "return 'wp helpers'")

GM_OFF = [say(".gm off", "the player is a player again: the dialogs, the walk-ins and the fight are a player's"), w(1),
          say(".gm visible on", "the player is visible first: a unit sees him as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names the player: `.quest add` / `.quest remove` / `.quest status` / `.additem` / `.gps` take the server's selection, himself")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
OPEN = "return ((GossipFrame and GossipFrame:IsVisible()) or (QuestFrame and QuestFrame:IsVisible())) and true or false"
MELEE_ON = A({"melee": True}, "the player holds melee on his target")
SWING = lua("AttackTarget() return 'swing'", "the swing: AttackTarget() (the melee hold alone starts none)")
REACH = "return CheckInteractDistance('target', 2) and true or false"


def walk(x, y, c=None):
    return A({"walk_to": [x, y]}, c)


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def poll(tag, code, what, n, gap=1.0):
    """The same Lua read n times, gap s apart, between the marks tag and tag+e: a state that comes some second after an act is caught by one of them."""
    out = [mark(tag)]
    for _ in range(n):
        out += [lua(code, what), w(gap)]
    return out + [mark(tag + "e")]


def click(guid, c=None):
    """A click on a creature by its database guid (the runner stops if it is not streamed in 5 s or out of reach)."""
    return A({"click": guid}, c)


def status_read(tag, qid, what):
    """The server's own quest state: the player selects himself, `.quest status <id>` answers "Quest ID: N - [<state>] - Rewarded: <Yes|No> (...)"."""
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def status_check(tag, qid, state, text, premise=False):
    return E("Quest ID: %d - [%s]" % (qid, state), "chat", after=tag, before=tag + "e", mn=1, premise=premise, quote=text)


def rewarded_check(tag, yes, text):
    return E("Rewarded: %s" % ("Yes" if yes else "No"), "chat", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def here(tag, at, near, why):
    """The player's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    x, y, z = at
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the GM `.gps` reads the selection, himself"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the player's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'wp %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'wp %s ok ' .. t end return 'wp %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("wp %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def hop(guid, name, why):
    return [say(".go creature %d" % guid, "FALLBACK, setup: the hop to %s (%s)" % (name, why)), w(8)]


def aiinfo_read(tag, what):
    """W2: `.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation."""
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI, `CreatureAISelector.cpp:37-106`) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note))]


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    The player selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: the player himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the forbid needs"), w(2)]


def click_read(tag, guid, wds, what):
    """The player's click, the wait for a dialog (at most 2 s), then the read of the dialog."""
    return [mark(tag), click(guid, "the player's click on %s" % what),
            until(OPEN, every=0.5, mx=4, c="a dialog opens within 2 s of the click"),
            lua("return trtread(%s)" % wds, "the dialog as the client has it: kind, option count, active-quest count, a word of the text (unverified)"),
            w(1), mark(tag + "e")]


def close_dialog():
    return [lua("return trtclose()", "the player closes the dialog (no turn-in)"), w(0.5)]


def dlg_checks(tag, opts, quote_opts, wds=None, quote_txt=None):
    out = [E("wp dlg=gossip", "lua", after=tag, before=tag + "e", mn=1, quote="the dialog is a gossip window (a click on the NPC opens his gossip, `wp:24-44`)"),
           E("opts=%d " % opts, "lua", after=tag, before=tag + "e", mn=1, quote=quote_opts)]
    if wds:
        out.append(E("txt=ok", "lua", after=tag, before=tag + "e", mn=1, quote=quote_txt))
    return out


def words(*ws):
    return "{ " + ", ".join("'%s'" % x for x in ws) + " }"


def clear_checks(tag_c, tag_ce, mn, what):
    return E(" dies", "combat", any_=[" is slain"], after=tag_c, before=tag_ce, mn=mn, premise=True,
             quote="the clear: at least %d death%s in the combat log within the AoE's 3 s (%s; the string \"<name> dies.\" is the 1.12 client's, SHEET lab point 1); "
                   "otherwise one stands and pulls, and the card cannot be judged" % (mn, "" if mn == 1 else "s", what))


def item_zero(item, tag, what):
    """FALLBACK: every unit of the item in the bags goes (the player selects himself), then the count is read."""
    return [SELF, w(0.5),
            lua("local n = trtcount(%d) if n > 0 then SendChatMessage('.additem %d -' .. n, 'SAY') return 'wp item cleared ' .. n end return 'wp item none'" % (item, item),
                "FALLBACK, setup: %s left by an earlier run goes" % what), w(1.5)] + \
        lread(tag, "return 'wp item=' .. trtcount(%d)" % item, "the bag count of %s" % what) + [NO_TARGET, w(0.5)]


def item_one(item, tag, what):
    """FALLBACK: one unit of the item if the bags hold none, then the count is read."""
    return [SELF, w(0.5),
            lua("if trtcount(%d) == 0 then SendChatMessage('.additem %d 1', 'SAY') return 'wp item added' end return 'wp item held'" % (item, item),
                "FALLBACK, setup: %s, one unit if the bags hold none" % what), w(1.5)] + \
        lread(tag, "return 'wp item=' .. trtcount(%d)" % item, "the bag count of %s" % what) + [NO_TARGET, w(0.5)]


SETUP_WHY_HOP = ("the fixed cost of a run: one hop to the trigger (no game_tele names the place), one to the walk's start spot 70 yd out (the walk-in is the subject), god mode, "
                 "the premises, the AoE clears and the AI read")
SETUP_WHY_TOWER = ("the fixed cost of a run: one hop to the first tower's torch spot (no game_tele names the place), god mode, the premises, the AoE clear, the AI read, "
                   "the quest and the torch by FALLBACK")
SETUP_WHY_FOC = ("the fixed cost of a run: one hop to %s for the AI read (W2: %s has no GetAI, so his class is the same on both worlds), one hop to him (no game_tele names "
                 "either), god mode and the premises")


# ---------------------------------------------------------------------------------------------------------------- the cauldron cards
def area_prep(C, p, first):
    """The hops and the reads for one cauldron: the trigger (the clear and W2), then the start spot 70 yd out (the clear): the GM part of the walk-in."""
    a, k = [], []
    a += hop(C["guid"], "the %s trigger" % C["area"], "no game_tele names the place; a GM with no quest in the log summons nothing")
    a += here(p + "sp", C["trig"], 15, "the place read after the hop: One or Orko on the trigger's level, within reach")
    k.append(here_check(p + "sp", "same-level: the hop put the seat on the %s trigger's level (|dz| < 3 yd) within 15 yd (2D) of its spawn %d (`.go creature`, `cre`); otherwise cannot judge"
                        % (C["area"], C["guid"])))
    a += [mark(p + "c"), say(".aoedamage 12000 45", "FALLBACK, the trash: the faction-21 undead round the trigger die (the trigger is immune, SHEET lab point 1)"), w(3), mark(p + "ce")]
    k.append(clear_checks(p + "c", p + "ce", 1, "the undead of %s" % C["area"]))
    a += [pick(TRIG, every=1, mx=8), w(0.5)] + aiinfo_read("ai" if first else "ai2", "the %s trigger" % C["area"])
    k += aiinfo_checks("ai" if first else "ai2", CLS_TRIG, "the %s trigger" % C["area"], "no `GetAI` of the module: the row's AI name or the core's default")
    a += [NO_TARGET, w(0.5),
          say(C["fb_start"], "FALLBACK, setup: the second hop, to the walk's start spot 70 yd from the trigger (the walk-in is the subject, so it is the shortest legal way to it)"), w(8)]
    a += here(p + "st", (C["start"][0], C["start"][1], C["start_z"] - 0.25), 15, "the place read after the hop: the start spot")
    k.append(here_check(p + "st", "the start spot is reached: within 15 yd (2D) of %g %g on the floor's level; otherwise the walk's legs are not the 70 / 50 / 30 / 25 yd of the SHEET and cannot judge" % C["start"]))
    a += [mark(p + "c2"), say(".aoedamage 12000 30", "FALLBACK, the trash: the hostiles round the start spot die (a level 60 pulls from about 23 yd)"), w(3), mark(p + "c2e")]
    return a, k


def walk_in(C, p, mk_start):
    """The three legs of the walk-in: 70 -> 50 -> 30 -> 25 yd. Marks: mk_start at the start, <p>30 at the 30 yd arrival (1.5 s later)."""
    l50, l30, l25 = C["legs"]
    return [mark(mk_start), walk(l50[0], l50[1], "a player's walk, 70 -> 50 yd from the trigger"),
            walk(l30[0], l30[1], "50 -> 30 yd (the notify's edge, 40-50 yd, SHEET 1.3, lies on this leg)"), w(1.5), mark(p + "30"),
            lua("trtGX = nil TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: the player"), say(".gps", "FALLBACK, a GM read, recorded: where the player stands 30 yd out (the reach, CA10)"), w(1.5),
            lua("if trtGX then return 'wp reach d=' .. string.format('%%.1f', math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2)) end return 'wp reach noread'"
                % (C["trig"][0], C["trig"][1]), "recorded, not judged: the player's 2D distance to the trigger at the 30 yd mark"), NO_TARGET,
            walk(l25[0], l25[1], "30 -> 25 yd")]


def cauldron_card(cid, group, lead, faction, first, second, est, titletxt):
    C1, C2 = CAULDRONS[first], CAULDRONS[second]
    qk = "qa" if faction == "A" else "qh"
    q1, q2 = C1[qk], C2[qk]
    allq = [C1["qa"], C1["qh"], C2["qa"], C2["qh"]]
    who = "One" if lead == "One" else "Orko"
    rowsrun = "rows"
    # ---- Setup
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_WP, "the card's Lua helpers: the dialog read, the bag scan, the Lord's fight tick, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    chk = []
    for i, qq in enumerate(allq):
        acts += status_read("q%d" % i, qq, "the premise: %d is not in the log (a GM with the quest still triggers a cauldron, CA11; the Setup's list removed leftovers)" % qq)
        chk.append(status_check("q%d" % i, qq, "NONE", "the premise: the server holds %d as NONE (`Commands.cpp:4276`) before any hop near a cauldron (CA11); otherwise an earlier "
                                "run's quest is there and the card cannot be judged" % qq, premise=True))
    a1, k1 = area_prep(C1, "a", True)
    acts += a1
    chk += k1
    acts += list(GM_OFF) + [w(2), mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, the quests out of the log, the hop to the %s trigger and its AI class (W2), the clears, the hop to the start spot 70 yd out" % C1["area"],
                 acts, chk, control=True, timeout=200)

    # ---- Without
    l50, l30, l25 = C1["legs"]
    acts = walk_in(C1, "w", "wa") + [w(6)] + gps_probe("pr") + [mark("wz"),
            walk(C1["start"][0], C1["start"][1], "a player's walk back out to the start spot"), w(2)]
    chk = [F("seen %d " % C1["lord"], "wire", after="wa", before="wz",
             quote="CA6: with no Target quest in the log nothing comes (`wp:112-142`, the status test): no wire `seen %d` (%s) in the walk 70 -> 25 yd; the `.gps` reply inside the "
                   "window is its premise (D1: on rows there is no Lord at all, so the line holds there too)" % (C1["lord"], C1["lname"])),
           E("X: ", "chat", after="pr", before="wz", mn=1, premise=True, quote="the `.gps` reply came inside the window (a chat line the forbid can read against); otherwise silence cannot be told from a dead log"),
           F(" on player [", "wire", after="wa", before="wz", premise=True,
             quote="no hostile pulled the seat on the walk (the clears took the undead round the legs); otherwise a stray fight fills the window and the card cannot be judged")]
    s_without = Step("Without", "%s walks 70 -> 25 yd to the %s trigger with no Target quest in the log: no Lord (CA6)" % (who, C1["area"]), acts, chk, timeout=120)

    # ---- Felstone / Dalson: the first area
    acts = [SELF, w(0.5), say(".quest add %d" % q1, "FALLBACK, setup of the step: the Target quest by GM (a GM-level command, the GM mode stays off)"), w(1.5)]
    acts += status_read("fqa", q1, "the premise: the quest is in the log as INCOMPLETE after the add") + [w(2)]
    acts += walk_in(C1, "f", "fw") + [w(8), mark("fz")]
    chk = [status_check("fqa", q1, "INCOMPLETE", "the premise: the server holds %d as INCOMPLETE after the add (`.quest add`, `Commands.cpp:4110-4156`; the state the module asks, `wp:112-118`); otherwise cannot judge" % q1, premise=True),
           E("seen %d " % C1["lord"], "wire", after="fw", before="fz", mn=1,
             quote="CA%d: with %d INCOMPLETE a walk-in brings %s: wire `seen %d` (the Lord is created beside the trigger, `wp:112-118`, `TemporarySummon`) in fw..fz, the walk 70 -> 25 yd plus 8 s "
                   "(D1: on rows nothing until R1's event)" % (1 if first == "felstone" else 3, q1, C1["lname"], C1["lord"])),
           E("seen %d " % C1["lord"], "wire", after="fw", before="f30", mn=1,
             quote="CA10: and the summon falls in the leg from 70 yd to 30 yd (the 30 yd mark carries 1.5 s after the arrival): the notify's reach is 40-50 yd with no line of sight (`wp:103-146`, "
                   "`Unit.cpp:10909-10976`; D3 equal on both by R1's spec); the player's 2D distance to the trigger at the mark is recorded (`wp reach d=` in the lua log)")]
    s_first = Step(C1["area"].replace("Felstone Field", "Felstone").replace("Dalson's Tears", "Dalson"),
                   "%s has %d in the log and walks 70 -> 25 yd to the %s trigger: %s comes (CA%d, CA10)" % (who, q1, C1["area"], C1["lname"], 1 if first == "felstone" else 3), acts, chk, timeout=150)
    s_first.name = "Felstone" if first == "felstone" else "Dalson"

    # ---- Again
    acts = [walk(C1["start"][0], C1["start"][1], "a player's walk back out to the start spot (70 yd)"), w(2)] + walk_in(C1, "g", "ga") + [w(6)] + gps_probe("pr2") + [mark("gz")]
    chk = [F("seen %d " % C1["lord"], "wire", after="ga", before="gz",
             quote="CA8: the trigger died at the summon (`wp:93-101`), so a second walk-in brings no second Lord: no wire `seen %d` in ga..gz (the walk out and in again, 70 -> 25 yd plus 6 s; "
                   "a `.gps` reply inside the window is its premise). Risk recorded: the live Lord may leave and enter the client's sight, and the wire may show his `seen` again" % C1["lord"]),
           E("X: ", "chat", after="pr2", before="gz", mn=1, premise=True, quote="the `.gps` reply came inside the window; otherwise silence cannot be told from a dead log")]
    s_again = Step("Again", "%s walks out to 70 yd and in again: no second Lord (CA8)" % who, acts, chk, timeout=150)

    # ---- Key
    lord = C1["lname"]
    acts = item_one(C1["bottle"], "kb", "the bottle %d (the quest's second item, from the earlier Target quests; the key is the Lord's)" % C1["bottle"])
    acts += [mark("kf"), lua("trtNL = 0 return 'wp lord reset'", "the Lord pick counter is reset"), pick(lord, every=1, mx=6), w(0.5), FACE, MELEE_ON,
             until(REACH, every=0.5, mx=40, face=True, c="the hold walks the player to the Lord (he waits about 25 yd off after Again) before any swing, so the first swing is not refused for range; up to 20 s"),
             w(1.5),
             until("return trtlord('%s')" % lord, every=2, mx=100,
                   c="the fight: the Lord is picked by name and a swing started whenever the client is not swinging (a second AttackTarget() would stop it), up to 200 s "
                     "(about 3940 health at some 57 a hit); with no Lord the loop ends after 6 ticks"),
             mark("x")]
    acts += lread("ls", "return trtlstate('%s')" % lord, "the Lord as the client has him: dead after the fight")
    # the click below stops the run when no corpse of that name is near: with no Lord (a rows world before R1) one is summoned for the loot, after the judged read
    acts += [lua("if trtlstate('%s') == 'wp lord=none' then SendChatMessage('.npc summon %d', 'SAY') return 'wp lord summoned' end return 'wp lord came'" % (lord, C1["lord"]),
                 "FALLBACK, named: no Lord came, so a temporary one is summoned at the player (`.npc summon`, never `.npc add`) for the loot; the step stays red on lord=none above"),
             w(2), lua("trtNL = 0 return 'wp lord reset'", "the Lord pick counter is reset"), pick(lord, every=1, mx=6),
             until("return trtlord('%s')" % lord, every=2, mx=100, c="the summoned Lord's fight, the same tick; a Lord already dead ends it at once")]
    acts += [lua("SetCVar('autoLootDefault', '1') return 'wp autoloot'", "the player's loot is 1.12's auto-loot (a card cannot take a row by hand)"), w(0.5),
             mark("kl"), click(lord, "the player's click on the Lord's corpse: the loot window opens and auto-loot takes the rows (lab point 7)"),
             until("return trtcount(%d) >= 1" % C1["key"], every=0.5, mx=12, c="up to 6 s for the key to reach the bags")]
    acts += lread("kk", "return 'wp key=' .. trtcount(%d)" % C1["key"], "CA14: the key %d in the bags after the loot" % C1["key"])
    acts += [SELF, w(0.5),
             lua("if trtcount(%d) == 0 then SendChatMessage('.additem %d 1', 'SAY') return 'wp key added' end return 'wp key held'" % (C1["key"], C1["key"]),
                 "FALLBACK, named: the key by GM when the loot gave none, so the quest read below is the module's question and not the loot's"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("kq", q1, "CA14: the quest after the key and the bottle")
    chk = [E("wp lord=dead", "lua", after="ls", before="lse", mn=1,
             quote="CA14: the seat killed %s (the Lord is picked by name, the swing and the melee hold, god mode); D1: on rows no Lord comes, the loop ends after 6 ticks and the read says lord=none (the summon for the loot comes after this read)" % lord),
           E("wp key=1", "lua", after="kk", before="kke", mn=1,
             quote="CA14: the loot gave the key %d (`loot`, the core's loot; the click and the auto-loot are unverified until a first run, lab point 7)" % C1["key"]),
           status_check("kq", q1, "COMPLETE", "CA14: with the key and the bottle held %d turns COMPLETE (the item objectives): `.quest status %d` says \"[COMPLETE]\" (D1: on rows no Lord, no key)" % (q1, q1))]
    s_key = Step("Key", "%s kills %s and loots the key: %d turns COMPLETE (CA14)" % (who, lord, q1), acts, chk, timeout=560)

    # ---- the second area
    acts = [say(".gm on"), w(1)]
    acts += status_read("hq0", q2, "the premise: %d is not in the log before the second cauldron's hop" % q2)
    ah, kh = area_prep(C2, "b", False)
    acts += ah + list(GM_OFF) + [w(2), SELF, w(0.5),
                                 say(".quest add %d" % q2, "FALLBACK, setup of the step: the second Target quest by GM (a GM-level command, the GM mode stays off)"), w(1.5)]
    acts += status_read("hqa", q2, "the premise: the quest is in the log as INCOMPLETE after the add") + [w(1)]
    acts += walk_in(C2, "h", "hw") + [w(8), mark("hz")]
    chk = [status_check("hq0", q2, "NONE", "the premise: the server holds %d as NONE before the hop near the %s trigger (CA11); otherwise cannot judge" % (q2, C2["area"]), premise=True)] + kh
    chk += [status_check("hqa", q2, "INCOMPLETE", "the premise: the server holds %d as INCOMPLETE after the add (`Commands.cpp:4110-4156`); otherwise cannot judge" % q2, premise=True),
            E("seen %d " % C2["lord"], "wire", after="hw", before="hz", mn=1,
              quote="CA%d: with %d INCOMPLETE a walk-in brings %s: wire `seen %d` in hw..hz, the walk 70 -> 25 yd plus 8 s (D1: on rows nothing until R1's event). The Lord is left to his 10 min despawn"
                    % (2 if second == "haunt" else 4, q2, C2["lname"], C2["lord"]))]
    s_second = Step("Haunt" if second == "haunt" else "Gahrron",
                    "%s hops to the %s trigger and walks in with %d in the log: %s comes (CA%d)" % (who, C2["area"], q2, C2["lname"], 2 if second == "haunt" else 4), acts, chk, timeout=240)

    # ---- Clean
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest remove %d" % q1, "FALLBACK, cleanup: the first Target quest goes, so the next run starts from none"), w(1),
            say(".quest remove %d" % q2, "FALLBACK, cleanup: the second Target quest goes"), w(1.5)]
    acts += status_read("cq1", q1, "the cleanup's read: the first quest is gone") + status_read("cq2", q2, "the cleanup's read: the second quest is gone")
    for it, nm in [(C1["key"], "the first key"), (C1["bottle"], "the first bottle"), (C2["bottle"], "the second bottle"), (C2["key"], "the second key")]:
        acts += item_zero(it, "ci%d" % it, nm)
    chk = [status_check("cq1", q1, "NONE", "cleanup: the first quest is gone for the next run (not a verdict)", premise=True),
           status_check("cq2", q2, "NONE", "cleanup: the second quest is gone for the next run (not a verdict)", premise=True)]
    for it in (C1["key"], C1["bottle"], C2["bottle"], C2["key"]):
        chk.append(E("wp item=0", "lua", after="ci%d" % it, before="ci%de" % it, mn=1, premise=True, quote="cleanup: item %d is gone for the next run (not a verdict)" % it))
    s_clean = Step("Clean", "Cleanup (not judged): the two quests and the keys and bottles are removed so a rerun starts from none", acts, chk, timeout=120)

    steps = finish(setup, [s_without, s_first, s_again, s_key, s_second, s_clean])
    exp_fail = {}
    trash = ("the faction-21 undead round the %s and %s triggers and their start spots 70 yd out (the Scourge units of 5.1, level 55-60) are killed by `.aoedamage 12000 45` at the "
             "trigger and `.aoedamage 12000 30` at the start spot under .gm on, with the deaths read in the combat log; the triggers are immune and stay" % (C1["area"], C2["area"]))
    add(cid, group, titletxt, steps, est, SETUP_WHY_HOP, trash, exp_fail, allq, lead, [lead], False, [
        "Measures W2, CA%d, CA%d, CA6, CA8, CA10, CA14 (SHEET 5: Setup, Without, %s, Again, Key, %s, Clean; the triggers %d and %d, the Lords %d and %d, the quests %d and %d, the keys %d "
        "and %d). Lead faction: %s, alone, no bots: %d and %d are %s quests (%s), the other faction's two of each area are in `quests_absent` so a leftover cannot summon. "
        "Each walk-in is three legs, 70 -> 50 -> 30 -> 25 yd from the trigger; CA10 reads the summon in the first two legs, CA1 / CA3 / CA2 / CA4 in all of it plus 8 s, CA6 and CA8 are "
        "forbids with a `.gps` reply inside their window. The Key fight is played (the Lord is picked by name, the melee hold walks the player into reach first, and a swing is started whenever the client is not swinging, god mode, auto-loot, a click on the corpse); the key by "
        "FALLBACK `.additem` only after the loot read, so the loot is judged and the quest read stands on its own. The loot text and the click on a corpse are unverified until a first run "
        "(lab points 2 and 7). The trigger's respawn (CA9, 8-10 min) and the Lord's despawn (CA13) are not played: a rerun on the same world waits 10 min. "
        "KNOWN FAILS: none on a rows world: the rows update 20261114120000 (SHEET 8.2 R1) is applied on all five worlds. Without and Again are green on both (a forbid). No `expect_fail` on a C++ world: the module's defects (SHEET 8.2) are recorded, not "
        "expect-failed, and no step judges one. A click at no corpse would stop the run, so when no Lord came the Key step summons one by FALLBACK `.npc summon` "
        "after its judged read (lord=none keeps the step red) and plays the loot on it; the second area and Clean then run on both worlds." % (
            1 if first == "felstone" else 3, 2 if second == "haunt" else 4, s_first.name, s_second.name, C1["guid"], C2["guid"], C1["lord"], C2["lord"], q1, q2, C1["key"], C2["key"],
            "One, the Alliance lead" if lead == "One" else "Orko, the Horde lead", q1, q2, "Alliance" if faction == "A" else "Horde",
            "MacDonnell's chain" if faction == "A" else "Vandis's chain")])


# ---------------------------------------------------------------------------------------------------------------- the towers
def tower_prep(T, p, first):
    a, k = [], []
    if first:
        a += [say(T["fb_spot"], "FALLBACK, setup: the hop to Tower One's torch spot (no game_tele names the place; 8 yd from the tower unit, 8 yd from its focus object)"), w(8)]
    else:
        a += [say(".gm on"), w(1),
              hold_until("(trtTU or 0)", TORCH_CD, every=1, mx_extra=10),
              say(T["fb_spot"], "FALLBACK, setup of the step: the hop to the torch spot of tower %d" % T["n"]), w(8)]
    a += here(p + "sp", (T["spot"][0], T["spot"][1], T["spot_z"] - 0.25), 15, "the place read after the hop: the torch spot")
    k.append(here_check(p + "sp", "the torch spot of tower %d is reached: within 15 yd (2D) of %g %g on the floor's level; otherwise the torch lands off the focus and cannot judge" % ((T["n"],) + tuple(T["spot"]))))
    a += [mark(p + "c"), say(".aoedamage 12000 30", "FALLBACK, the trash: the faction-21 undead round the torch spot die (a level 60 pulls from about 23 yd; the towers are immune triggers)"), w(3), mark(p + "ce")]
    if first:
        k.append(clear_checks(p + "c", p + "ce", 1, "the undead of Tower One (the Skeletal Warlord, the Executioners)"))
    a += item_one(ITEM_TORCH, p + "ti", "the torch %d" % ITEM_TORCH)
    k.append(E("wp item=1", "lua", after=p + "ti", before=p + "tie", mn=1, premise=True, quote="the torch %d is in the bags (the item is played, the FALLBACK adds one if none is held); otherwise the cast cannot be played" % ITEM_TORCH))
    return a, k


def tower_play(T, p):
    """GM off, wait, the torch used by hand, the cast, the step 3 yd on, the objective polled."""
    n = T["n"]
    acts = [lua("trtCast = 0 trtTU = GetTime() return 'wp cast reset'", "the cast counter is reset; the clock of the torch's use (its 120 s cooldown)"), SELF, w(0.5), mark(p + "c"),
            lua("return trtuse(%d)" % ITEM_TORCH, "the player uses the torch from the bags (item use by hand, lab point 8)"),
            until("return trtCast > 0", every=0.5, mx=4, c="up to 2 s for the cast to start"),
            lua("if trtCast == 0 then trtTU = GetTime() SendChatMessage('.cast %d', 'SAY') return 'wp cast fallback' end return 'wp cast played'" % SPELL_TORCH,
                "FALLBACK, named: the cast by GM when the item use started none (the player himself is selected)"), w(6), mark(p + "ce"), NO_TARGET, w(0.5),
            walk(T["step"][0], T["step"][1], "a player's step 3 yd on from the torch spot: the credit waits for his next move (AT7)"), w(0.5)]
    acts += poll(p + "t", "return trtobjs()", "the watchtower quest's objectives by their done flags, polled once a second", 5)
    return acts


def tower_steps():
    steps = []
    # ---- Setup
    T1 = TOWERS[0]
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_WP, "the card's Lua helpers: the bag scan, the item use, the objective read, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    chk = []
    acts += status_read("q0", Q_TOWER, "the premise: 5097 is not in the log")
    chk.append(status_check("q0", Q_TOWER, "NONE", "the premise: the server holds 5097 as NONE (`Commands.cpp:4276`) before the hop; otherwise an earlier run's quest is there and the card cannot be judged", premise=True))
    a1, k1 = tower_prep(T1, "a", True)
    acts += a1[:]
    # the tower's AI class and the quest go in before the torch premise reads: the pick follows the clear
    acts += [pick(T1["name"], every=1, mx=8), w(0.5)] + aiinfo_read("ai", "Andorhal Tower One")
    chk += k1 + aiinfo_checks("ai", CLS_TOWER, "Andorhal Tower One", "no `GetAI` of the module: the row's AI name or the core's default")
    acts += [NO_TARGET, w(0.5), SELF, w(0.5), say(".quest add %d" % Q_TOWER, "FALLBACK, setup: 5097 by GM (a GM-level command)"), w(1.5)]
    acts += status_read("qa", Q_TOWER, "the premise: 5097 is in the log as INCOMPLETE after the add")
    chk.append(status_check("qa", Q_TOWER, "INCOMPLETE", "the premise: the server holds 5097 as INCOMPLETE after the add (`Commands.cpp:4110-4156`); otherwise cannot judge", premise=True))
    acts += [SELF, w(0.5), mark("go"), say(".gobject near 25", "FALLBACK, a GM read, recorded: no torch object stands within 25 yd of the spot before the card's own cast (lab point 3)"), w(2), mark("goe"), NO_TARGET, w(0.5)]
    acts += list(GM_OFF) + [w(2), mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    steps.append(Step("Setup", "Setup: god mode, 5097 absent then added, the hop to Tower One's torch spot, the clear and the tower's AI class (W2), the torch", acts, chk, control=True, timeout=200))

    # ---- Untorched
    acts = [mark("ua"), walk(T1["past"][0], T1["past"][1], "a player's walk 12 yd past the tower on its far side, with no torch burning"), w(1),
            walk(T1["spot"][0], T1["spot"][1], "and back to the torch spot"), w(3)]
    acts += lread("uo", "return trtobjs()", "AT5: the quest's objectives after the walk past the tower with no torch")
    acts += status_read("uq", Q_TOWER, "AT5: the quest after the walk past")
    chk = [E("wp objs=0 ", "lua", after="uo", before="uoe", mn=1,
             quote="AT5: no torch, no credit (`wp:168`): the quest log shows no objective done (the done flags, not the text \"Tower One marked: 0/1\", which is unverified) after the walk 12 yd past Tower One"),
           status_check("uq", Q_TOWER, "INCOMPLETE", "AT5: and `.quest status 5097` says \"[INCOMPLETE]\" (`Commands.cpp:4276`)")]
    steps.append(Step("Untorched", "One walks 12 yd past Tower One with no torch: no credit (AT5)", acts, chk, timeout=120))

    # ---- the four towers
    for T in TOWERS:
        n = T["n"]
        p = "t%d" % n
        word = ["One", "Two", "Three", "Four"][n - 1]
        acts, chk = [], []
        if n > 1:
            ap, kp = tower_prep(T, p + "p", False)
            acts += ap + list(GM_OFF) + [w(2)]
            chk += kp
        acts += tower_play(T, p)
        chk += [E("wp use ok", "lua", after=p + "c", before=p + "ce", mn=1, premise=True, quote="the torch was found in the bags and used by hand (`UseContainerItem`); otherwise the cast was the FALLBACK's and the played use is unproved"),
                E("wp objs=%d " % n, "lua", after=p + "t", before=p + "te", mn=1,
                  quote="AT%d: the torch burns within 20 yd of tower %d and One's step 3 yd on gives the credit (`wp:165-172`; the credit waits for the player's next move, AT7): the quest log shows %d objective%s done "
                        "(done flags; \"Tower %s marked: 1/1\" is the unverified text) in t..t+4; D4: on rows nothing until R1's event" % (n, n, n, "" if n == 1 else "s", word))]
        if n == 3:
            acts += status_read("q3", Q_TOWER, "AT9: the quest after the third credit")
            chk.append(status_check("q3", Q_TOWER, "INCOMPLETE", "AT9: after Tower Three the quest is still INCOMPLETE (three of four credits)"))
        if n == 4:
            acts += status_read("q4", Q_TOWER, "AT9: the quest after the fourth credit")
            chk.append(status_check("q4", Q_TOWER, "COMPLETE", "AT9: after Tower Four the quest is COMPLETE (the four `ReqCreatureOrGOId`; `.quest status 5097` says \"[COMPLETE]\"); D4: on rows never"))
        steps.append(Step("Tower %d" % n, "One torches Tower %s and steps 3 yd on: its credit (AT%d%s)" % (word, n, ", AT9" if n >= 3 else ""), acts, chk, timeout=320))

    # ---- Clean
    acts = [say(".gm on"), w(1), SELF, w(0.5), say(".quest remove %d" % Q_TOWER, "FALLBACK, cleanup: 5097 goes, so the next run starts from none"), w(1.5)]
    acts += status_read("cq", Q_TOWER, "the cleanup's read: 5097 is gone") + item_zero(ITEM_TORCH, "ci", "the torch")
    chk = [status_check("cq", Q_TOWER, "NONE", "cleanup: 5097 is gone for the next run (not a verdict)", premise=True),
           E("wp item=0", "lua", after="ci", before="cie", mn=1, premise=True, quote="cleanup: no torch is left in the bags (not a verdict)")]
    steps.append(Step("Clean", "Cleanup (not judged): 5097 and the torch are removed so a rerun starts from none", acts, chk, timeout=120))
    return steps


def card_watchtowers():
    ts = tower_steps()
    steps = finish(ts[0], ts[1:])
    trash = ("the faction-21 undead round Andorhal's four torch spots (the Skeletal Warlord 10031 hp and the Executioners at Tower One, 5.1) are killed by `.aoedamage 12000 30` at each spot under "
             ".gm on, the deaths read at Tower One; the tower units are immune triggers and stay")
    add("wp-watchtowers", "Watchtowers", "Western Plaguelands: One torches the four Andorhal towers: the credits of All Along the Watchtowers (W2, AT1-AT5, AT9)", steps, 500,
        SETUP_WHY_TOWER, trash, {}, [Q_TOWER], "One", ["One"], False, [
            "Measures W2, AT1-AT5, AT9 (SHEET 5: Setup, Untorched, One, Two, Three, Four, Clean; the towers 45429 / 45427 / 45428 / 45426, the quest 5097, the torch 12815). Lead faction: One, "
            "the Alliance lead, alone, no bots: 5097 is Valorfist's Alliance quest. The torch is used by hand from the bags (`UseContainerItem`), with the FALLBACK `.cast 17016` only when no "
            "SPELLCAST_START came in 2 s (named in the step); the credit is read by the quest log's done flags, polled once a second for 5 s after the step 3 yd on (the objective "
            "text \"Tower One marked: 1/1\" is unverified and only recorded). The tower is not selectable by a player, so no facing is played: the torch lands within 11 yd of the unit "
            "from the spot between the unit and the focus object anyway. AT9 reads `.quest status 5097` after Three (INCOMPLETE) and after Four (COMPLETE). The step 3 yd on is "
            "the credit's trigger (the notify waits for a move, AT7); a credit that came before the step is recorded by the read in the cast's window only if the poll starts earlier, "
            "so AT7 is not judged. KNOWN FAILS: none on a rows world: the rows update 20261114120000 (SHEET 8.2 R1) is applied on all five worlds. Untorched is green on both. No `expect_fail` on a C++ world. The torch spots are 8 yd from the tower unit and from "
            "its focus object (SHEET 5): the cast must land a focus within 20 yd of the tower, so a spot more than 20 yd off would judge AT6, which the SHEET leaves out. The torch burns "
            "out by itself, so Clean removes only the quest and the item. The torch's spell 17016 has a 120 s cooldown (`it` 12815 spellcooldown_1 120000; a use "
            "inside it fails with SPELL_FAILED_NOT_READY, 0x3c), so each tower after the first waits under .gm on until 125 s after the last use before its hop; "
            "a rerun on the same seat starts 2 min after the last run's Tower Four."])


FREE_READ = "local n = trtfree() return 'wp free=' .. (n >= 2 and 'ok ' or 'low ') .. n"


def turnin_play(tag, npc):
    """The turn-in, logged tick by tick: the window's panel is answered once (gossip list, progress, reward), the later ticks only read; then the window
    after it and the last red error text (a reward the server refuses re-opens the reward panel and fires UI_ERROR_MESSAGE, `QuestHandler.cpp:403-452`)."""
    acts = [lua("trtUE = nil trtTD = nil return 'wp turnin reset'", "the turn-in's state and the error text are reset"), mark(tag)]
    for _ in range(10):
        acts += [lua("if trtTD then return 'wp turnin=done' end local r = trtturnin('%s') if r == 'reward' then trtTD = true end return 'wp turnin=' .. r" % QT_REWARD,
                     "the turn-in is played through %s's windows (gossip list, progress, reward), one panel a tick, the reward taken once" % npc), w(0.7)]
    acts += [w(1.5), lua("return 'wp after=' .. trtdlg() .. ' ue=' .. tostring(trtUE)", "recorded: the window after the turn-in and the last error text (nil when the reward was taken)"),
             w(0.5), mark(tag + "e")]
    return acts


def free_check(tag):
    return E("wp free=ok", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the premise: the bags hold two free slots for the reward (the sword chosen and the medal 15799; `Player::CanRewardQuest` refuses the reward without them, "
                   "`Player.cpp:14786-14890`); otherwise the turn-in cannot be played")


def swords_zero():
    acts, chk = [], []
    for it in ITEM_SWORDS:
        acts += item_zero(it, "cs%d" % it, "the reward sword %d" % it)
        chk.append(E("wp item=0", "lua", after="cs%d" % it, before="cs%de" % it, mn=1, premise=True, quote="cleanup: no reward sword %d is left in the bags (not a verdict)" % it))
    return acts, chk


def options_premise(q):
    acts = status_read("op", q, "the premise: %d is rewarded before the options are read" % q)
    chk = [rewarded_check("op", True, "the premise: the seat has %d rewarded (`Rewarded: Yes`); otherwise the reward did not land and the five options cannot be judged" % q)]
    return acts, chk


# ---------------------------------------------------------------------------------------------------------------- the focuser cards
def w2_hop(guid, name, cls, row_note):
    a = [say(".go creature %d" % guid, "FALLBACK, setup: the hop to %s for the AI read (W2, `setup_reason`)" % name), w(8), pick(name, every=1, mx=8), w(0.5)]
    a += aiinfo_read("ai", name) + [NO_TARGET, w(0.5)]
    return a, aiinfo_checks("ai", cls, name, row_note)


def focuser_setup(npc_name, npc_g, npc_at, w2_g, w2_name, w2_cls, reward_q, other_q, lead_who):
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_WP, "the card's Lua helpers: the dialog read, the select, the turn-in, the bag scan"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    chk = []
    for i, qq in enumerate([reward_q] + other_q):
        acts += status_read("q%d" % i, qq, "the premise: %d is read before any hop" % qq)
    chk.append(status_check("q0", reward_q, "NONE", "the premise: the server holds %d as NONE (not in the log, `Commands.cpp:4276`); otherwise an earlier run's quest is there and the card cannot be judged" % reward_q, premise=True))
    for i, qq in enumerate(other_q, 1):
        chk.append(status_check("q%d" % i, qq, "NONE", "the premise: the server holds %d as NONE before the hop to a cauldron / a tower (CA11); otherwise it cannot be judged" % qq, premise=True))
    acts += item_zero(ITEM_FOCUSER, "i0", "the focuser %d" % ITEM_FOCUSER)
    chk.append(E("wp item=0", "lua", after="i0", before="i0e", mn=1, premise=True, quote="the bags hold no Dimensional Disruptor Focuser 13370 (max count 1: a held one would hide the item's arrival, GO7)"))
    a2, k2 = w2_hop(w2_g, w2_name, w2_cls, "no `GetAI` of the module: the row's AI name or the core's default")
    acts += a2
    chk += k2
    acts += hop(npc_g, npc_name, "no game_tele names the place")
    acts += here("sp", npc_at, 15, "the place read after the hop: the seat on the NPC's level, within reach")
    chk.append(here_check("sp", "same-level: the hop put the seat on %s's level (|dz| < 3 yd) within 15 yd (2D) of his spawn %d (`.go creature`, `cre`); otherwise cannot judge" % (npc_name, npc_g)))
    acts += [NO_TARGET, w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Setup: god mode, the quests read, the AI class of %s (W2), the hop to %s" % (w2_name, npc_name), acts, chk, control=True, timeout=150)


def card_focuser_arbington():
    q = Q_ARB_REWARD
    other = [CAULDRONS["felstone"]["qa"], CAULDRONS["haunt"]["qa"], CAULDRONS["dalson"]["qa"], CAULDRONS["gahrron"]["qa"]]
    T1 = TOWERS[0]
    setup = focuser_setup("Alchemist Arbington", ARB_G, ARB_AT, T1["guid"], T1["name"], CLS_TOWER, q, other, "One")
    # ---- Without
    acts = status_read("w0", q, "GO1's premise: 5237 is not rewarded") + click_read("k", ARB_G, words("sixteen-five"), "Arbington (GM off)") + close_dialog()
    chk = [status_check("w0", q, "NONE", "GO1's premise: 5237 is not in the log (`Commands.cpp:4276`); otherwise the step cannot be judged", premise=True),
           rewarded_check("w0", False, "GO1's premise: the seat has not had 5237 rewarded; otherwise a crash left it rewarded and the card cannot be judged (Clean puts it back, `Commands.cpp:4182-4185`)")]
    chk += dlg_checks("k", 1, "GO1: with 5237 not rewarded Arbington offers the vendor option only (`wp:26-30`, `wp:40-41`; the same on rows today, `ng`, menu 0): one gossip option", words("sixteen-five"),
                      "GO1: his own text is on the window (\"sixteen-five a year\", unverified until a first run): the window's text holds \"sixteen-five\"")
    s_without = Step("Without", "One clicks Arbington before 5237 is rewarded: his own text and the vendor option only (GO1)", acts, chk, timeout=100)
    # ---- Reward
    acts = [SELF, w(0.5), say(".quest add %d" % q, "FALLBACK, setup of the step: 5237 by GM (no objective: COMPLETE at once); the turn-in is played"), w(1.5)]
    acts += status_read("rq", q, "the premise: 5237 is COMPLETE after the add")
    acts += status_read("rp", Q_ARB_PREV, "the premise: 5226, the quest before 5237, is rewarded (written by the card's setup)")
    acts += [walk(VAL_STAND[0], VAL_STAND[1], "a player's walk 2.5 yd from Valorfist (7.6 yd from Arbington, out of the click's reach)"), w(1)]
    acts += lread("fr", FREE_READ, "the premise: the free bag slots for the reward")
    acts += click_read("vk", VAL_G, words(), "Valorfist (GM off)")
    acts += turnin_play("tn", "Valorfist")
    acts += status_read("rw", q, "the premise: 5237 is rewarded after the turn-in")
    acts += [walk(ARB_STAND[0], ARB_STAND[1], "a player's walk back 2.5 yd from Arbington"), w(1)]
    chk = [status_check("rq", q, "COMPLETE", "the premise: 5237 is COMPLETE after the add (no objective, `w0507:3436`); otherwise the turn-in cannot be played", premise=True), free_check("fr"),
           status_check("rp", Q_ARB_PREV, "COMPLETE", "the premise: 5226 is held as done (`[setup] quests_rewarded`); 5237 is an auto-complete quest whose reward re-checks CanTakeQuest, PrevQuestId 5226 included (`QuestHandler.cpp:439-450`, `Player.cpp:14793-14796`, `w0516:3348-3357`): without it the server silently sends the reward window again and the turn-in cannot be played", premise=True),
           rewarded_check("rp", True, "the premise: and 5226 is rewarded (`Rewarded: Yes`); otherwise the turn-in cannot be played"),
           rewarded_check("rw", True, "the premise: the seat has 5237 rewarded after the turn-in (`Rewarded: Yes`, `Commands.cpp:4276`); otherwise Valorfist's window did not take it and the options cannot be judged")]
    s_reward = Step("Reward", "One takes 5237 in at Valorfist: the reward flag (premise of Options)", acts, chk, timeout=140)
    # ---- Options
    acts, chk0 = options_premise(q)
    acts += click_read("o1", ARB_G, words("cauldrons"), "Arbington with 5237 rewarded")
    acts += [mark("o2"), lua("return trtsel(2, nil, 2)", "the player picks the second option, Felstone (the vendor is the first, GO2); no pick when the window has fewer options (a rows world before R1)"),
             until("return trttxt(%s) == 'ok'" % words("osseous", "agitators"), every=0.25, mx=8, c="up to 2 s for the Felstone text (3980)"),
             lua("return trtread(%s)" % words("osseous", "agitators"), "GO3: the window after the select: kind, options, a word of the text"), w(1), mark("o2e")]
    chk = chk0 + dlg_checks("o1", 5, "GO2: with 5237 rewarded the window holds five options, the vendor first and the four cauldrons (`wp:32-38`; D6: on rows today one, R1 menus 2800030 / 2800031)",
                     words("cauldrons"), "GO2: his text 3985 (\"get to work on those cauldrons\", unverified): the window's text holds \"cauldrons\"")
    chk += [E("txt=ok", "lua", after="o2", before="o2e", mn=1, quote="GO3: the Felstone option shows text 3980 (\"osseous agitators\", unverified, `wp:53-56`; D6)"),
            E("opts=1 ", "lua", after="o2", before="o2e", mn=1, quote="GO3: and one option, the focuser (`wp:53-56`)")]
    s_opt = Step("Options", "One clicks Arbington after 5237: five options, and the Felstone text with the focuser option (GO2, GO3)", acts, chk, timeout=100)
    # ---- Focuser
    acts = [lua("trtS = GetTime() return 'wp stamp'", "the clock of the select"), mark("s"),
            lua("return trtsel(1, %s, 1)" % words("osseous", "agitators"), "the player picks the focuser option (GO7); no pick unless the window is the Felstone one"),
            w(1), mark("sh"), lua("return 'wp dlg after=' .. trtdlg()", "the window one second after the select"), w(0.5), mark("she"),
            until("return trtcount(%d) >= 1" % ITEM_FOCUSER, every=0.5, mx=10, c="up to 5 s for the focuser to reach the bags"),
            mark("ri"), lua("return 'wp item=' .. trtcount(%d)" % ITEM_FOCUSER, "GO7: the focuser in the bags"), w(1), mark("rie"), hold_until("trtS", 5), w(0.5)]
    acts += [lua("return trtclose()", "the player closes a window left open")]
    chk = [E("wp select 1", "lua", after="s", before="sh", mn=1, premise=True, quote="the premise: the Felstone window was on screen and the focuser option was picked; otherwise GO7 cannot be judged"),
           E("wp dlg after=none", "lua", after="sh", before="she", mn=1, quote="GO7: the window is gone one second after the select (the option closes it, `wp:69-72`)"),
           E("spell %d by %d" % (SPELL_FOCUSER, ARB_E), "wire", any_=["start %d by %d" % (SPELL_FOCUSER, ARB_E)], after="s", within=5.5, mn=1,
             quote="GO7: Arbington casts 17529 on the player (`wp:69-72`): wire `spell 17529 by 11056` in s..s+4 (+1.5 s for a rows world; D7: on rows nothing until R1's `gossip_scripts` 2800040)"),
           E("wp item=1", "lua", after="ri", before="rie", mn=1, quote="GO7: and the focuser 13370 lands in the bags by s+5 (the bag scan; benilla has no GetItemCount; D7)")]
    s_foc = Step("Focuser", "One picks the focuser option: the window closes, Arbington casts 17529, the item comes (GO7)", acts, chk, timeout=100)
    # ---- Clean
    acts = [say(".gm on"), w(1), SELF, w(0.5), say(".quest remove %d" % q, "FALLBACK, cleanup: 5237 goes and the seat is not rewarded again (`Commands.cpp:4182-4185`)"), w(1.5),
            say(".quest remove %d" % Q_ARB_PREV, "FALLBACK, cleanup: 5226, which the setup wrote as rewarded, goes too"), w(1.5)]
    acts += status_read("cq", q, "the cleanup's read: 5237 is gone and not rewarded")
    acts += status_read("cp", Q_ARB_PREV, "the cleanup's read: 5226 is gone and not rewarded") + item_zero(ITEM_FOCUSER, "ci", "the focuser") + item_zero(ITEM_MEDAL, "cm", "the medal 15799")
    a_sw, k_sw = swords_zero()
    acts += a_sw
    chk = k_sw + [status_check("cq", q, "NONE", "cleanup: 5237 is gone for the next run (not a verdict)", premise=True),
           status_check("cp", Q_ARB_PREV, "NONE", "cleanup: 5226 is gone for the next run (not a verdict)", premise=True),
           rewarded_check("cq", False, "cleanup: the seat is not rewarded again for the next run (not a verdict)"),
           E("wp item=0", "lua", after="ci", before="cie", mn=1, premise=True, quote="cleanup: no focuser is left in the bags (not a verdict)"),
           E("wp item=0", "lua", after="cm", before="cme", mn=1, premise=True, quote="cleanup: no medal is left in the bags (not a verdict)")]
    s_clean = Step("Clean", "Cleanup (not judged): 5237, 5226, the focuser, the medal and the reward sword are removed so a rerun starts from none", acts, chk, timeout=120)
    steps = finish(setup, [s_without, s_reward, s_opt, s_foc, s_clean])
    add("wp-focuser-arbington", "Focuser-Arbington",
        "Western Plaguelands: One asks Alchemist Arbington for the focuser: the vendor option alone, then four cauldron options and the cast (W2, GO1-GO3, GO7)", steps, 150,
        SETUP_WHY_FOC % ("the first tower", "Arbington"), "n/a: Chillwind Camp is friendly ground; the hop to Tower One for W2 is under .gm on, a GM pulls nothing", {},
        [q] + other, "One", ["One"], False, rewarded=[Q_ARB_PREV], header=[
            "Measures W2, GO1, GO2, GO3, GO7 (SHEET 5: Setup, Without, Reward, Options, Focuser, Clean; Arbington 45242, Valorfist 45239, Tower One 45429 for the AI read). Lead faction: One, the "
            "Alliance lead, alone, no bots: Arbington is Stormwind's and 5237 is turned in at Valorfist, 7.6 yd from him. The AI class is read at Tower One (W2: Arbington has no `GetAI`, so his "
            "class is the same on both worlds; the tower is the module's own). The clicks, the select, the turn-in and the closes are a player's, GM off; the quest enters the log by FALLBACK "
            "`.quest add 5237` (the Target chain before it is not the module's) and is turned in through the quest window (lab point 2). 5237 is an auto-complete quest whose reward re-checks "
            "CanTakeQuest with its PrevQuestId 5226 (`QuestHandler.cpp:439-450`, `Player.cpp:14793-14796`): the setup writes 5226 as rewarded (`quests_rewarded`), and a Reward premise reads it; "
            "Clean's `.quest remove` takes 5237 and 5226 away and puts the seat back to not rewarded. The Options step leaves the Felstone window open for the Focuser step, which picks only when that window is on screen (a tolerant word of its text). The wire word is "
            "`spell 17529 by 11056`, or its cast `start`. The client's texts (\"sixteen-five a year\", \"get to work on those cauldrons\", \"osseous agitators\") are unverified until a first "
            "run. KNOWN FAILS: none on a rows world: the rows update 20261114120000 (SHEET 8.2 R1) is applied on all five worlds. Without is green on both. No `expect_fail` on a C++ world."])


def card_focuser_dithers():
    q = Q_DIT_REWARD
    other = [CAULDRONS["felstone"]["qh"], CAULDRONS["dalson"]["qh"], CAULDRONS["haunt"]["qh"], CAULDRONS["gahrron"]["qh"]]
    C1 = CAULDRONS["felstone"]
    setup = focuser_setup("Apothecary Dithers", DIT_G, DIT_AT, C1["guid"], TRIG, CLS_TRIG, q, other, "Orko")
    # ---- Without
    acts = status_read("w0", q, "GO1's premise: 5238 is not rewarded") + click_read("k", DIT_G, words("cauldrons"), "Dithers (GM off)") + close_dialog()
    chk = [status_check("w0", q, "NONE", "GO1's premise: 5238 is not in the log; otherwise the step cannot be judged", premise=True),
           rewarded_check("w0", False, "GO1's premise: the seat has not had 5238 rewarded; otherwise the card cannot be judged (Clean puts it back, `Commands.cpp:4182-4185`)")]
    chk += dlg_checks("k", 1, "GO1: with 5238 not rewarded Dithers offers the vendor option only (`wp:26-30`, `wp:40-41`; the same on rows today, menu 0): one gossip option", words("cauldrons"),
                      "GO1: his default text (6525, \"get to work on those cauldrons\", unverified): the window's text holds \"cauldrons\"")
    s_without = Step("Without", "Orko clicks Dithers before 5238 is rewarded: his own text and the vendor option only (GO1)", acts, chk, timeout=100)
    # ---- Reward
    acts = [SELF, w(0.5), say(".quest add %d" % q, "FALLBACK, setup of the step: 5238 by GM (no objective: COMPLETE at once); the turn-in is played"), w(1.5)]
    acts += status_read("rq", q, "the premise: 5238 is COMPLETE after the add")
    acts += status_read("rp", Q_DIT_PREV, "the premise: 5236, the quest before 5238, is rewarded (written by the card's setup)")
    acts += [walk(DER_STAND[0], DER_STAND[1], "a player's walk 2.5 yd from Derrington (11 yd from Dithers)"), w(1)]
    acts += lread("fr", FREE_READ, "the premise: the free bag slots for the reward")
    acts += click_read("vk", DER_G, words(), "Derrington (GM off)")
    acts += turnin_play("tn", "Derrington")
    acts += status_read("rw", q, "the premise: 5238 is rewarded after the turn-in")
    acts += [walk(DIT_STAND[0], DIT_STAND[1], "a player's walk back 2.5 yd from Dithers"), w(1)]
    chk = [status_check("rq", q, "COMPLETE", "the premise: 5238 is COMPLETE after the add (no objective, `w0507:3437`); otherwise the turn-in cannot be played", premise=True), free_check("fr"),
           status_check("rp", Q_DIT_PREV, "COMPLETE", "the premise: 5236 is held as done (`[setup] quests_rewarded`); 5238 is an auto-complete quest whose reward re-checks CanTakeQuest, PrevQuestId 5236 included (`QuestHandler.cpp:439-450`, `Player.cpp:14793-14796`, `w0516:3348-3357`): without it the server silently sends the reward window again and the turn-in cannot be played", premise=True),
           rewarded_check("rp", True, "the premise: and 5236 is rewarded (`Rewarded: Yes`); otherwise the turn-in cannot be played"),
           rewarded_check("rw", True, "the premise: the seat has 5238 rewarded after the turn-in; otherwise Derrington's window did not take it and the options cannot be judged")]
    s_reward = Step("Reward", "Orko takes 5238 in at Derrington: the reward flag (premise of Options)", acts, chk, timeout=140)
    # ---- Options
    acts, chk = options_premise(q)
    txts = [(2, "o1", words("osseous", "agitators"), "GO3", "3980", "osseous agitators", "Felstone"),
            (3, "o2", words("somatic", "intensifiers"), "GO4", "3981", "somatic intensifiers", "Dalson's"),
            (4, "o3", words("somatic", "intensifiers"), "GO5", "3982", "somatic intensifiers (the same words as 3981, a data note)", "the Writhing Haunt"),
            (5, "o4", words("ectoplasmic", "resonators"), "GO6", "3983", "ectoplasmic resonators", "Gahrron's")]
    for i, (opt, tg, wd, go, tid, tx, area) in enumerate(txts):
        acts += click_read("%sk" % tg, DIT_G, words("cauldrons"), "Dithers with 5238 rewarded (option %d next)" % opt)
        if i == 0:
            chk += dlg_checks("%sk" % tg, 5, "GO2: with 5238 rewarded the window holds five options, the vendor first and the four cauldrons (`wp:32-38`; D6: on rows today one)", words("cauldrons"),
                              "GO2: his text 3985 (\"get to work on those cauldrons\", unverified)")
        acts += [mark(tg), lua("return trtsel(%d, nil, %d)" % (opt, opt), "the player picks option %d, %s (no pick when the window has fewer options: a rows world before R1)" % (opt, area)),
                 until("return trttxt(%s) == 'ok'" % wd, every=0.25, mx=8, c="up to 2 s for text %s" % tid),
                 lua("return trtread(%s)" % wd, "%s: the window after the select: kind, options, a word of the text" % go), w(1), mark(tg + "e")]
        chk += [E("txt=ok", "lua", after=tg, before=tg + "e", mn=1, quote="%s: the %s option shows text %s (\"%s\", unverified, `wp:53-68`; D6)" % (go, area, tid, tx)),
                E("opts=1 ", "lua", after=tg, before=tg + "e", mn=1, quote="%s: and one option, the focuser (`wp:53-68`)" % go)]
        if i < 3:
            acts += close_dialog()
    s_opt = Step("Options", "Orko clicks Dithers after 5238: five options, then the four cauldron texts, each with the focuser option (GO2-GO6)", acts, chk, timeout=200)
    # ---- Focuser (from GO6's window)
    acts = [lua("trtS = GetTime() return 'wp stamp'", "the clock of the select"), mark("s"),
            lua("return trtsel(1, %s, 1)" % words("ectoplasmic", "resonators"), "the player picks the focuser option from Gahrron's window (GO7); no pick unless that window is on screen"),
            w(1), mark("sh"), lua("return 'wp dlg after=' .. trtdlg()", "the window one second after the select"), w(0.5), mark("she"),
            until("return trtcount(%d) >= 1" % ITEM_FOCUSER, every=0.5, mx=10, c="up to 5 s for the focuser to reach the bags"),
            mark("ri"), lua("return 'wp item=' .. trtcount(%d)" % ITEM_FOCUSER, "GO7: the focuser in the bags"), w(1), mark("rie"), hold_until("trtS", 5), w(0.5),
            lua("return trtclose()", "the player closes a window left open")]
    chk = [E("wp select 1", "lua", after="s", before="sh", mn=1, premise=True, quote="the premise: Gahrron's window was on screen and the focuser option was picked; otherwise GO7 cannot be judged"),
           E("wp dlg after=none", "lua", after="sh", before="she", mn=1, quote="GO7: the window is gone one second after the select (the option closes it, `wp:69-72`)"),
           E("spell %d by %d" % (SPELL_FOCUSER, DIT_E), "wire", any_=["start %d by %d" % (SPELL_FOCUSER, DIT_E)], after="s", within=5.5, mn=1,
             quote="GO7: Dithers casts 17529 on the player (`wp:69-72`): wire `spell 17529 by 11057` in s..s+4 (+1.5 s for a rows world; D7)"),
           E("wp item=1", "lua", after="ri", before="rie", mn=1, quote="GO7: and the focuser 13370 lands in the bags by s+5 (the bag scan; D7)")]
    s_foc = Step("Focuser", "Orko picks the focuser option from the last window: it closes, Dithers casts 17529, the item comes (GO7)", acts, chk, timeout=100)
    # ---- Again
    acts = click_read("rk", DIT_G, words("cauldrons"), "Dithers with the focuser held")
    acts += [lua("return trtsel(2, nil, 2)", "the player picks the Felstone option again"), until("return trttxt(%s) == 'ok'" % words("osseous", "agitators"), every=0.25, mx=8, c="up to 2 s for the text"), w(0.5),
             mark("r"), lua("return trtsel(1, %s, 1)" % words("osseous", "agitators"), "the player picks the focuser option again, with 13370 held (max count 1)"),
             w(1), mark("ri2"), lua("return 'wp item=' .. trtcount(%d)" % ITEM_FOCUSER, "GO8: the bag count after the second pick"), w(4.5), mark("rie2"), lua("return trtclose()", "the player closes a window left open")]
    chk = [E("wp select 1", "lua", after="r", before="ri2", mn=1, premise=True, quote="the premise: Felstone's window was on screen and the focuser option was picked again; otherwise GO8 cannot be judged"),
           E("spell %d by %d" % (SPELL_FOCUSER, DIT_E), "wire", any_=["start %d by %d" % (SPELL_FOCUSER, DIT_E)], after="r", within=5.5, mn=1,
             quote="GO8: asked again with 13370 held the cast comes (`wp:69-72`): wire `spell 17529 by 11057` in r..r+4 (+1.5 s on rows; D7)"),
           E("wp item=1", "lua", after="ri2", before="rie2", mn=1, quote="GO8: and the item does not come twice: the bag count is still 1 at r+5 (max count 1, `it`; D7)")]
    s_again = Step("Again", "Orko picks the focuser option again with 13370 held: the cast comes, the item does not (GO8)", acts, chk, timeout=100)
    # ---- Vendor
    acts = click_read("vk2", DIT_G, words("cauldrons"), "Dithers for the vendor")
    acts += [mark("v"), lua("return trtsel(1, nil, 1)", "the player picks the vendor option (the first)"), w(0.5),
             lua("return 'wp merch=' .. ((MerchantFrame and MerchantFrame:IsVisible()) and 'shown' or 'hidden')", "GO9: the vendor window as the client has it (MerchantFrame, unverified API)"), w(1),
             lua("return 'wp merch=' .. ((MerchantFrame and MerchantFrame:IsVisible()) and 'shown' or 'hidden')", "GO9: the same read a second later"), w(0.5), mark("ve"),
             lua("if MerchantFrame and MerchantFrame:IsVisible() then CloseMerchant() end return trtclose()", "the player closes the vendor window")]
    chk = [E("wp merch=shown", "lua", after="v", before="ve", mn=1, quote="GO9: the vendor option opens the vendor list (`wp:50-52`; the core's vendor option on rows): the MerchantFrame is shown in v..v+2 (unverified API)")]
    s_vend = Step("Vendor", "Orko picks the vendor option: the vendor list opens (GO9)", acts, chk, timeout=100)
    # ---- Clean
    acts = [say(".gm on"), w(1), SELF, w(0.5), say(".quest remove %d" % q, "FALLBACK, cleanup: 5238 goes and the seat is not rewarded again (`Commands.cpp:4182-4185`)"), w(1.5),
            say(".quest remove %d" % Q_DIT_PREV, "FALLBACK, cleanup: 5236, which the setup wrote as rewarded, goes too"), w(1.5)]
    acts += status_read("cq", q, "the cleanup's read: 5238 is gone and not rewarded")
    acts += status_read("cp", Q_DIT_PREV, "the cleanup's read: 5236 is gone and not rewarded") + item_zero(ITEM_FOCUSER, "ci", "the focuser") + item_zero(ITEM_MEDAL, "cm", "the medal 15799")
    a_sw, k_sw = swords_zero()
    acts += a_sw
    chk = k_sw + [status_check("cq", q, "NONE", "cleanup: 5238 is gone for the next run (not a verdict)", premise=True),
           status_check("cp", Q_DIT_PREV, "NONE", "cleanup: 5236 is gone for the next run (not a verdict)", premise=True),
           rewarded_check("cq", False, "cleanup: the seat is not rewarded again for the next run (not a verdict)"),
           E("wp item=0", "lua", after="ci", before="cie", mn=1, premise=True, quote="cleanup: no focuser is left in the bags (not a verdict)"),
           E("wp item=0", "lua", after="cm", before="cme", mn=1, premise=True, quote="cleanup: no medal is left in the bags (not a verdict)")]
    s_clean = Step("Clean", "Cleanup (not judged): 5238, 5236, the focuser, the medal and the reward sword are removed so a rerun starts from none", acts, chk, timeout=120)
    steps = finish(setup, [s_without, s_reward, s_opt, s_foc, s_again, s_vend, s_clean])
    add("wp-focuser-dithers", "Focuser-Dithers",
        "Western Plaguelands: Orko asks Apothecary Dithers for the focuser: the vendor option alone, then four cauldron options, the cast, the second ask and the vendor (W2, GO1-GO9)", steps, 210,
        SETUP_WHY_FOC % ("the Felstone trigger", "Dithers"), "n/a: the Bulwark is friendly ground; the hop to the Felstone trigger for W2 is under .gm on, a GM pulls nothing and no clear is needed for a read",
        {}, [q] + other, "Orko", ["Orko"], False, rewarded=[Q_DIT_PREV], header=[
            "Measures W2, GO1-GO9 (SHEET 5: Setup, Without, Reward, Options, Focuser, Again, Vendor, Clean; Dithers 28415, Derrington 28421, the Felstone trigger 45420 for the AI read). Lead "
            "faction: Orko, the Horde lead, alone, no bots: Dithers is the Undercity's and 5238 is turned in at Derrington, 11 yd from him. The AI class is read at the Felstone trigger (W2: "
            "Dithers has no `GetAI`, so his class is the same on both worlds); the four Horde Target quests are in `quests_absent` so the hop there summons nothing (CA11). The clicks, the "
            "selects, the turn-in and the closes are a player's, GM off. 5238 is an auto-complete quest whose reward re-checks CanTakeQuest with its PrevQuestId 5236 "
            "(`QuestHandler.cpp:439-450`, `Player.cpp:14793-14796`): the setup writes 5236 as rewarded (`quests_rewarded`), a Reward premise reads it, and Clean removes it with 5238. The Options step opens the window four times, one cauldron text each (GO3-GO6: option 2, 3, 4, 5), and leaves "
            "Gahrron's window open for the Focuser step, which picks only when that window is on screen. The wire word is `spell 17529 by 11057`, or its cast `start`. GO8's second pick "
            "starts from Felstone's window. The client's texts are unverified until a first run. KNOWN FAILS: none on a rows world: the rows update 20261114120000 (SHEET 8.2 R1) is applied on all five worlds. Without and Vendor are green on both "
            "(the vendor option is the core's). No `expect_fail` on a C++ world."])


# ---------------------------------------------------------------------------------------------------------------- Lorik
ATT_L = "attack start by %d on player [" % LOR_E


def spL(s):
    return "spell %d by %d" % (s, LOR_E)


def stL(s):
    return "start %d by %d" % (s, LOR_E)


def card_lorik():
    P = PAL1_AT
    far = "%.2f, %.2f" % (P[0], P[1])
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_WP, "the card's Lua helpers: Lorik's health and distance reads, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += hop(PAL1_G, "the first Scarlet Paladin", "setup_reason: the fight's spot, a platform his loop crosses 5.7 yd off; the clear must not touch Lorik")
    acts += here("sp", P, 15, "the place read after the hop: Pali on the Paladins' platform")
    acts += [mark("lf"), until("return trtfar(%s, %d)" % (far, LOR_FAR), every=1, mx=120,
                               c="up to 120 s for Lorik to walk more than %d yd from the platform (his 39-point loop, 142 s; a read every 2 s, he walks 2.5 yd/s, the AoE reaches %d)" % (LOR_FAR, LOR_AOE)),
             lua("return 'wp lfar=' .. ((trtLD or 0) > %d and 'ok' or 'near') .. ' d=' .. string.format('%%.1f', trtLD or 0)" % LOR_FAR, "the premise: his distance from the platform"),
             w(1), mark("lfe")]
    acts += [mark("c"), say(".aoedamage 8000 %d" % LOR_AOE, "FALLBACK, the trash: the three Scarlet Paladins round the platform die (48595 under Pali, 48448 at 11.2 yd, 51479 at 21.1 yd "
                                                       "with a 5 yd wander); Lorik, more than %d yd off, is out of the %d yd" % (LOR_FAR - 8, LOR_AOE)), w(3), mark("ce")]
    acts += aiinfo_read("ai", "High Protector Lorik (the selection the distance read made)")
    acts += lread("hp", "return trtlhp()", "the premise: Lorik's health is full and he is out of combat")
    acts += [mark("ln"), until("return trtnear(%s, %d)" % (far, LOR_NEAR), every=1, mx=170,
                               c="up to 170 s for his loop to bring him back under %d yd: the first time after the far read is his walk up to the platform (he stays within 21 yd of it for 22 s)" % LOR_NEAR),
             lua("return 'wp lnear=' .. ((trtLD or 99) < %d and 'ok' or 'far') .. ' d=' .. string.format('%%.1f', trtLD or 0)" % LOR_NEAR, "the premise: he is coming up to the platform"),
             w(1), mark("lne")]
    chk = [here_check("sp", "same-level: the hop put Pali on the Paladins' platform (|dz| < 3 yd) within 15 yd (2D) of 48595's spawn (`cre`), the spot his loop crosses at its z; otherwise cannot judge"),
           E("wp lfar=ok", "lua", after="lf", before="lfe", mn=1, premise=True,
             quote="the premise: Lorik stands more than %d yd from the platform before the AoE (his live `.gps` against it); otherwise the AoE could take 8000 of his 8300 hp and the card cannot be judged" % LOR_FAR),
           clear_checks("c", "ce", 1, "the Scarlet Paladins 48595, 48448 and 51479 round the platform (11.2 and 21.1 yd apart: the SHEET's 0.2 yd is wrong, so the AoE is %d yd and not 8)" % LOR_AOE)]
    chk += aiinfo_checks("ai", CLS_LORIK, "High Protector Lorik", "no `GetAI` of the module: the row's AI name or the core's default")
    chk += [E("wp lhp=full", "lua", after="hp", before="hpe", mn=1, premise=True, quote="the premise: Lorik is at full health and out of combat before the card (the Paladins' AoE did not reach him); otherwise cannot judge"),
            E("wp lnear=ok", "lua", after="ln", before="lne", mn=1, premise=True,
              quote="the premise: his loop brings him back under %d yd of the platform, so he is within his 21 yd pull of Pali when GM goes; otherwise Alone cannot be judged" % LOR_NEAR),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the hop to the Paladins' platform, the Paladins killed while Lorik is far, his AI class (W2) and full health, the wait for his loop to bring him back",
                 acts, chk, control=True, timeout=360)

    # ---- Aura (still under GM)
    acts = [pick(LORIK, every=1, mx=8), w(0.5), mark("u"), say(".unaura %d" % S_AURA, "FALLBACK, the act: the Retribution Aura is taken off him (the selection is Lorik); the module puts it back at once"), w(5), mark("ue")]
    chk = [E(spL(S_AURA), "wire", after="u", within=3.5, mn=1,
             quote="LO2: the aura comes back at once (`wp:228-229`, every update, with or without a victim): wire `spell 8990 by 1846` in u..u+2 (+1.5 s on rows: R1 `MISSING_AURA` event, D9: whether it runs "
                   "out of combat is open); D9: on rows today the template aura only, nothing re-applies it")]
    s_aura = Step("Aura", "The Retribution Aura is taken off Lorik: it comes back at once (LO2)", acts, chk, timeout=100)

    # ---- Alone
    acts = [NO_TARGET, w(0.5), mark("g")] + list(GM_OFF) + [w(2), pick(LORIK, every=0.5, mx=16), w(0.5), MELEE_ON,
            wait_for("wire", ATT_L, 20, after="g"), mark("a"), lua("trtA = GetTime() return 'wp stamp'", "the clock of the fight"), hold_until("trtA", 22.5), mark("ae")]
    chk = [E(ATT_L, "wire", after="g", within=8, mn=1,
             quote="LO1: Lorik pulls the player in 20 yd and melees (`wp:228-229`, `AggressorAI.cpp:34-57`; the same on rows today): wire `attack start by 1846 on player [` in g..g+8, g the mark "
                   "just before `.gm off` (he pulls 1-2 s after it: he walks up the platform's ramp, 6-10 yd off; a GM cannot be attacked, so no line in the window is a GM's)"),
           E("High Protector Lorik", "combat", after="g", before="ae", mn=1, quote="LO1: and his melee is in the combat log (the speaker string is unverified until a first run)"),
           E(spL(S_BLAST), "wire", any_=[stL(S_BLAST)], after="g", anchor=ATT_L, plus=6, within=5, mn=1,
             quote="LO3: Arcane Blast 10833 7 s after the pull (`wp:219`, `wp:262-274`): wire `spell 10833 by 1846` in a+6..a+11 (a is his `attack start`; +1.5 s on rows; D8: on rows nothing until R1's event 2800060)"),
           E(spL(S_BLAST), "wire", any_=[stL(S_BLAST)], after="g", anchor=spL(S_BLAST), plus=10, within=3.5, mn=1,
             quote="LO3: and again 10-12 s after the first (`wp:262-274`): in c1+10..c1+13.5 (c1 is the first cast; +1.5 s on rows; D8); the hold runs to a+22.5, past the latest c1+13.5")]
    s_alone = Step("Alone", "Pali stands in his reach without a swing: he pulls her, melees, and casts Arcane Blast twice (LO1, LO3)", acts, chk, timeout=120)

    # ---- Slam
    acts = [pick(LORIK, every=0.5, mx=16), w(0.5), MELEE_ON, lua("trtCast = 0 trtH = GetTime() return 'wp stamp'", "the clock of the cast, the cast counter reset"), mark("h"),
            lua("CastSpellByName('Holy Light', 1) return 'wp holy cast'", "Pali casts Holy Light on herself (the victim casts a non-melee spell, LO4's trigger, `wp:294`)"), hold_until("trtH", 5), mark("he")]
    acts += lread("hc", "return 'wp cast=' .. ((trtCast or 0) > 0 and 'started' or 'none')", "the premise: Pali's cast started (SPELLCAST_START)")
    chk = [E(spL(S_SLAM), "wire", after="h", within=4, mn=1,
            quote="LO4: Shield Slam 15655 on a victim that casts (`wp:292-304`): wire `spell 15655 by 1846` in h..h+2.5 (+1.5 s on rows; D8, D10: the shared 1 s cooldown and the 2 s first delay are inside the window; D14: "
                  "on rows R1's `TARGET_CASTING`)"),
           E("wp cast=started", "lua", after="hc", before="hce", mn=1, premise=True, quote="the premise: Pali's Holy Light started (the client's SPELLCAST_START); otherwise nothing cast and LO4 cannot be judged")]
    s_slam = Step("Slam", "Pali casts Holy Light on herself: Lorik answers with Shield Slam (LO4)", acts, chk, timeout=100)

    # ---- Shield
    acts = [pick(LORIK, every=0.5, mx=16), w(0.5),
            A({"melee": True}, "Pali holds melee with Lorik, as a player does: turned to him and within reach, and in again after his Arcane Blast throws her back "
                               "(the `.damage` below starts her swing)")]
    acts += lread("sh0", "local h, m = UnitHealth('target'), UnitHealthMax('target') if UnitName('target') ~= '%s' or m == 0 then return 'wp lpct=wrong' end "
                         "local p = math.floor(100 * h / m) return 'wp lpct=' .. (p >= 65 and 'high ' or 'low ') .. p" % LORIK,
                  "the premise: Lorik's health in percent before the damage")
    acts += [mark("d"), lua("local h, m = UnitHealth('target'), UnitHealthMax('target') local hp = (m > 100) and h or math.floor(8300 * h / m) "
                            "SendChatMessage('.damage ' .. (hp - 900), 'SAY') return 'wp damage ' .. (hp - 900)",
                            "FALLBACK, the act: his health less 900 (he is left near 900 of 8300, 11 %, under Divine Shield's 15 % and Holy Light's 60 %; the client gives a mob's health in percent, "
                            "so 8300 is the template's; the selection is Lorik)"),
             w(8), mark("de")]
    chk = [E("wp lpct=high", "lua", after="sh0", before="sh0e", mn=1, premise=True,
             quote="the premise: Lorik stands at 65 % or more before the damage (his melee on Pali may cost him her aura's few points), above Holy Light's 60 %, so both casts come from the damage; otherwise cannot judge"),
           E(spL(S_SHIELD), "wire", after="d", within=4, mn=1,
             quote="LO6: Divine Shield 13874 at 15 % or below (`wp:247-259`): wire `spell 13874 by 1846` in d..d+2.5 (+1.5 s on rows; D8, D10; D8: on rows nothing until R1's event 2800061)"),
           E(stL(S_HOLY), "wire", any_=[spL(S_HOLY)], after="d", within=7.5, mn=1,
             quote="LO5: Holy Light 15493 on himself at 60 % or below, with mana (`wp:277-289`): wire `start 15493 by 1846` in d..d+6 (+1.5 s on rows; the SHEET's d+1 start is not a mark: nothing happens in the world there; D8; D11: the 700-mana gate is open on a full-mana Lorik, "
                   "the rows' mana condition is a wip check)")]
    s_shield = Step("Shield", "Lorik is cut to about 11 %: Divine Shield and Holy Light (LO6, LO5)", acts, chk, timeout=120)

    # ---- Clean
    acts = [say(".gm on", "cleanup: a GM cannot be fought, so Lorik leaves combat by himself and walks his loop again"), w(10), pick(LORIK, every=1, mx=10), w(0.5)]
    acts += lread("cl", "return trtlhp()", "the cleanup's read: Lorik's combat state after GM came on")
    chk = [E("combat=no", "lua", after="cl", before="cle", mn=1, premise=True, quote="cleanup: Lorik has left combat 10 s after `.gm on` (not a verdict); the Paladins come back by themselves")]
    s_clean = Step("Clean", "Cleanup (not judged): GM on; Lorik leaves combat; the Paladins respawn by themselves", acts, chk, timeout=100)

    steps = finish(setup, [s_aura, s_alone, s_slam, s_shield, s_clean])
    trash = ("the three Scarlet Paladins round the platform Lorik's loop crosses (48595 on it, 48448 at 11.2 yd, 51479 at 21.1 yd, level 55) are killed by `.aoedamage 8000 %d` under .gm on "
             "once Lorik has walked more than %d yd off, with the deaths read in the combat log; they respawn by themselves" % (LOR_AOE, LOR_FAR))
    add("wp-lorik-fight", "High-Protector-Lorik", "Western Plaguelands: Pali fights High Protector Lorik: the aura, Arcane Blast, Shield Slam, Divine Shield and Holy Light (W2, LO1-LO6)", steps, 240,
        "the fixed cost of a run: one hop to the Scarlet Paladins' platform his loop crosses (no game_tele names it; the clear must not touch Lorik), god mode, the clear, the same-level and health "
        "premises, the AI read, and the wait for his 142 s loop: first away for the clear, then back to the platform",
        trash, {}, [], "Pali", ["Pali"], False, [
            "Measures W2, LO1-LO6 (SHEET 5: Setup, Aura, Alone, Slam, Shield, Clean; Lorik 48616 / 1846, the Scarlet Paladins 48595, 48448 and 51479). Lead faction: Pali, the Alliance lead, alone, "
            "no bots: the Scarlets are hostile to both factions and Pali has the cast LO4 needs (Holy Light on herself). SHEET points not followed as written: the Paladins are 11.2 yd "
            "apart (`cre`), not 0.2 yd, and a third stands 21.1 yd off, so the clear is `.aoedamage 8000 %d` from the first Paladin's spot (not 8). Lorik walks a 39-point loop (142 s at 2.5 yd/s) "
            "and most of it runs 9-16 yd past other Scarlets, so the card never hops to him: Pali stays on the Paladins' platform, which his loop crosses 5.7 yd off at its z on the one "
            "quiet stretch (no other hostile within 26 yd of it). The Setup waits until his live `.gps` says he is more than %d yd off, clears, reads his class and health, then waits until he "
            "comes back under %d yd; Aura runs under GM (he cannot fight a GM) as he walks up, and Alone drops GM while he is within his 21 yd pull. Alone stands with a melee hold and no swing "
            "(a hold alone starts none): LO1 is his `attack start`, LO3 the Arcane Blast 7 s after it (+6 within 5) and again 10-12 s later (+10 within 3.5), rows +1.5 s at the end. Slam's "
            "cast is read as started (a premise). Shield's `.damage` is a FALLBACK (mark d) sized from his health in percent, so it leaves about 900 whatever her aura took. The `.damage` also starts Pali's swing, so Shield holds melee as Alone and Slam do: Arcane Blast 10833 (knockback) throws her out of reach in the step's "
            "8 s, and the hold walks her back in (rows run i3-20261114-122142: the swing refused for range 2.0 s after the Blast, with no hold). Clean only turns GM on. "
            "KNOWN FAILS: none on a rows world: the rows update 20261114120000 (SHEET 8.2 R1) is applied on all five worlds. No `expect_fail` on a C++ world. LO7, LO8 and LO10 are not judged (D10, D11 accepted per DECISIONS)."
            % (LOR_AOE, LOR_FAR, LOR_NEAR)])


# ---------------------------------------------------------------------------------------------------------------- render
def render(c):
    L = []
    L.append("# GENERATED by test-cases/Western-Plaguelands/wp_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Western-Plaguelands/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the walk-ins, the clicks, the selects, the turn-ins, the item use and the fight where the flow can be played; GM only for the setup (`.gm`, `.god`, `.go` to the place),")
    L.append("# the clears and the reads (`.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    L.append("# Lead faction: %s." % {"One": "One, the Alliance lead, alone", "Orko": "Orko, the Horde lead, alone", "Pali": "Pali, the Alliance lead, alone"}[c.lead])
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr("clear" if c.cid != "wp-focuser-arbington" and c.cid != "wp-focuser-dithers" else "n/a"))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-western-plaguelands"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "wp"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Western-Plaguelands"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-western-plaguelands/",')
    L.append("]")
    L.append('dungeon = "Western Plaguelands"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-western-plaguelands/", "rows:20261114120000", "trt:crates/trt/"]:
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
    if c.quests or c.rewarded:
        L.append("[setup]")
        if c.rewarded:
            L.append("quests_rewarded = %s" % tv(c.rewarded))
        if c.quests:
            L.append("quests_absent = %s" % tv(c.quests))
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, quests, lead, party, group_run, header, timeout=None, rewarded=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.rewarded = rewarded or []
        self.quests, self.lead, self.party, self.group_run = quests, lead, party, group_run
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quests, lead, party, group_run, header, timeout=None, rewarded=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quests, lead, party, group_run, header, timeout, rewarded))


def main():
    cauldron_card("wp-cauldrons-alliance", "Cauldrons-Alliance", "One", "A", "felstone", "haunt", 480,
                  "Western Plaguelands: One walks in on the Felstone and Writhing Haunt cauldrons: the Lords come on the Target quests, not without (W2, CA1, CA2, CA6, CA8, CA10, CA14)")
    cauldron_card("wp-cauldrons-horde", "Cauldrons-Horde", "Orko", "H", "dalson", "gahrron", 480,
                  "Western Plaguelands: Orko walks in on the Dalson's Tears and Gahrron's Withering cauldrons: the Lords come on the Target quests, not without (W2, CA3, CA4, CA6, CA8, CA10, CA14)")
    card_watchtowers()
    card_focuser_arbington()
    card_focuser_dithers()
    card_lorik()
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
