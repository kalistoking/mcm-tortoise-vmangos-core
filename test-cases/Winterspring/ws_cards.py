#!/usr/bin/env python
"""The Winterspring test cards: the generator of test-cases/Winterspring/*/ws-*/card.toml (5 cards: ws-lorax, ws-rivern, ws-mauari, ws-artorius, ws-yeti).

Spec: test-cases/Winterspring/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan, 5.1 the card spec). Each card is one
card for both modes: played on a C++ world (mod-zone-winterspring loaded: i1 / i2 / w2) and on a rows world (the module not loaded: i3 / w1). The rows update
of SHEET 8.2's R1 is 20261114210000, its delta 20261115060000 (the yeti's spell target, both modes) and the delta 20261117000000 (Mau'ari's remake
option only without a cache, after the module fix), all in `depends`: every judged step is expected green on both modes; ws-artorius also depends on The Cleaner's rows, 20261115150000. ws-lorax, ws-rivern, ws-artorius and ws-yeti play One (Alliance or neutral content, alone); ws-mauari plays Orko (Horde, alone).
`python -I ws_cards.py` writes the cards and ws_floor.tsv; `--check` writes nothing and exits 1 when a file differs. The helpers up to the line
`# ==== Winterspring pieces` are those of test-cases/Ironforge/if_cards.py (which has those of test-cases/Thunder-Bluff/tb_cards.py); the floor is
test-cases/_common/floor.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Winterspring/ws_cards.py"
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
        st.checks = list(st.checks) + [FERR(mk, new_only=True)]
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



# ==== Winterspring pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)


FLOOR = FL.Floors(os.path.join(HERE, "ws_floor.tsv"), "test-cases/Winterspring/ws_cards.py", check=CHECK_ONLY)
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




def hop(guid, name, why, wait=8):
    return [say(".go creature %d" % guid, "FALLBACK, setup: the hop to %s (%s)" % (name, why)), w(wait)]


def hop_art(name, why):
    """Two hops to Artorius: he walks an active loop (the spawn's flag 1 keeps him loaded and walking), and `.go creature` follows a creature's live spot only
    on the player's own map (`Commands.cpp` `.go creature`: the map's creature, else the spawn row): the first hop from another map lands on his spawn row,
    the second, on his map, on him."""
    return hop(ART_GUID, name, why) + [
        say(".go creature %d" % ART_GUID, "FALLBACK, setup: the hop again, now on his map, so it follows his live spot on the loop"), w(1.5)]


def hop_click(why):
    """The hop to Artorius with GM already off, for a click at once: the hop lands on his live spot (w2-20261114-222544: snapped at 21:26:41.30, he was
    3.2 yd off at 42.71), he walks about 2.7 yd/s, a click needs 5.56 yd, and a click stops him while the window is open. A follow does not help: it gets
    within 3 yd of him only after about 2 s, and the 9.9 yd of CheckInteractDistance cannot tell 5 yd from 9 (the click at 45.26 was refused out of range,
    the follow arrived at 45.91)."""
    return hop(ART_GUID, "Artorius, again", why + "; GM off first, so nothing waits after it", wait=0.8)


def close_dialog():
    return [lua("return trtclose()", "the player closes the dialog (no turn-in)"), w(0.5)]




def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read of the player
    himself before the window's end mark puts one there (its reply lands in chat), so the silence is read."""
    return [SELF, w(0.3), mark(mk), say(".gps", "FALLBACK, a GM read: puts a chat line inside the window, so a silent log is read and not a dead one"),
            wait_for("chat", "X: ", 20, after=mk), w(0.5)]




ART_GUID, LOR_GUID, RIV_GUID, MAU_GUID, LEG_GUID = 42301, 42264, 42201, 41765, 42308
LOR_AT = (5042.13, -4845.89, 869.714)  # Lorax's spawn 42264 (`cre`), Winterspring, map 1
RIV_AT = (8067.48, -3862.44, 763.086)  # Rivern Frostwind's spawn 42201, Frostsaber Rock
MAU_AT = (6720.53, -4712.91, 721.976)  # Witch Doctor Mau'ari's spawn 41765, Everlook
LEG_AT = (6705.61, -4686.18, 721.974)  # Legacki's spawn 42308, Everlook (points 1 and 16 of his path)
Q_LORAX, Q_MAU1, Q_MAU2, Q_ART, Q_YETI = 5126, 969, 975, 7636, 5163
SPELL_BS = 2018  # Blacksmithing (Apprentice): the skill line 164 that 5126 asks for (RequiredSkill 164, RequiredSkillValue 285, `w0507:3368`)
ITEM_CACHE, ITEM_SHARDS, ITEM_YETI, ITEM_ART = 12384, 12334, 12928, 18708
CLS_ART = ("npc_artoriusAI", ["CreatureEventAI"])

LUA_WS = (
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
    # using the bag item with the target selected, as a player does
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return 'if use ' .. id end end end return 'if use none' end "
    # the dialog as the client has it
    "function trtdlg() if GossipFrame and GossipFrame:IsVisible() then return 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then return 'quest' end return 'none' end "
    "function trtopen() return trtdlg() ~= 'none' end "
    "function trtnopt() local t = { GetGossipOptions() } return math.floor(table.getn(t) / 2) end "
    # benilla's GetGossipActiveQuests / GetGossipAvailableQuests give two values per quest (title, level)
    "function trtnact() local t = { GetGossipActiveQuests() } return math.floor(table.getn(t) / 2) end "
    "function trtnavail() local t = { GetGossipAvailableQuests() } return math.floor(table.getn(t) / 2) end "
    "function trttxt(x) if x == '' then return '-' end if GossipFrame and GossipFrame:IsVisible() and "
    "string.find(tostring(GetGossipText()), x, 1, true) then return 'ok' end return 'no' end "
    # whether the first option's title / the first available quest's title holds a string
    "function trttl(y) if not y or y == '' then return '-' end if GossipFrame and GossipFrame:IsVisible() and "
    "string.find(tostring((GetGossipOptions())), y, 1, true) then return 'ok' end return 'no' end "
    "function trtql(z) if not z or z == '' then return '-' end if GossipFrame and GossipFrame:IsVisible() and "
    "string.find(tostring((GetGossipAvailableQuests())), z, 1, true) then return 'ok' end return 'no' end "
    "function trtgt() if GossipFrame and GossipFrame:IsVisible() then return string.sub(tostring(GetGossipText()), 1, 70) end return '-' end "
    "function trtread(x, y, z) local d = trtdlg() local o, a, v = 0, 0, 0 if d == 'gossip' then o = trtnopt() a = trtnact() v = trtnavail() end "
    "return 'if dlg=' .. d .. ' opts=' .. o .. ' act=' .. a .. ' avail=' .. v .. ' txt=' .. trttxt(x) .. ' tl=' .. trttl(y) .. ' ql=' .. trtql(z) "
    ".. ' gt=' .. trtgt() .. ' o1=' .. tostring((GetGossipOptions())) end "
    "function trtclose() local r = 'none' if GossipFrame and GossipFrame:IsVisible() then CloseGossip() r = 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then CloseQuest() r = 'quest' end return 'if closed ' .. r end "
    # the selected unit's name (Artorius changes it at the transform)
    "function trtnm() return 'if nm=' .. tostring(UnitName('target')) end "
    # two kept `.gps` readings and their distance (the same-level premise, the stand-still, the idle read)
    "function trtkeep(k) trtK = trtK or {} trtK[k] = { trtGX, trtGY, trtGZ } trtGX = nil trtGY = nil trtGZ = nil return 'if kept ' .. k end "
    "function trtcmp(a, b, md, mz, tag) local p = trtK and trtK[a] local q = trtK and trtK[b] "
    "if not (p and q and p[1] and q[1]) then return 'if ' .. tag .. ' noread' end "
    "local d = math.sqrt((p[1] - q[1]) ^ 2 + (p[2] - q[2]) ^ 2) local dz = math.abs(p[3] - q[3]) "
    "local t = ' d=' .. string.format('%.1f', d) .. ' dz=' .. string.format('%.1f', dz) "
    "if d <= md and dz < mz then return 'if ' .. tag .. ' ok' .. t end return 'if ' .. tag .. ' off' .. t end "
    # the vendor window: shown, at least one item, the saddle 13086 among them
    "function trtmerch() local s = 'hidden' if MerchantFrame and MerchantFrame:IsVisible() then s = 'shown' end local n = 0 local f = 'no' "
    "if s == 'shown' then n = GetMerchantNumItems() or 0 for i = 1, n do local l = GetMerchantItemLink(i) "
    "if l and string.find(l, 'item:13086:', 1, true) then f = 'yes' end end end "
    "return 'if merch=' .. s .. ' items=' .. (n >= 1 and 'ok' or 'none') .. ' n=' .. n .. ' saddle=' .. f end "
    # the standing with the Wintersaber Trainers (recorded: the reputation list may hide a faction under a collapsed header)
    "function trtrep() for i = 1, GetNumFactions() do local n, _, st, _, _, v = GetFactionInfo(i) "
    "if n and string.find(n, 'Wintersaber', 1, true) then trtREP = v return 'if rep=' .. n .. ' standing=' .. tostring(st) .. ' value=' .. tostring(v) end end "
    "return 'if rep=noread' end "
    # the quest log's lines that name Legacki (recorded)
    "function trtobj() local s = '' for i = 1, GetNumQuestLogEntries() do SelectQuestLogEntry(i) for j = 1, GetNumQuestLeaderBoards() do "
    "local d = GetQuestLogLeaderBoard(j) if d and string.find(d, 'Legacki', 1, true) then s = s .. d .. ';' end end end return 'if obj=' .. s end "
    "return 'if helpers'")

SETUP_WHY = ("the fixed cost of a run: god mode, two hops to the subject (Artorius, whose AI class is the world proof W2: he walks an active loop and only a hop "
             "on his own map follows his live spot), the same-level premise, "
             "the AI read and the premises")
SETUP_WHY_2 = ("the fixed cost of a run: god mode, three hops (two to Artorius for the world proof W2, the other subjects' own class being the same on "
               "both worlds: he walks an active loop and only a hop on his own map follows his live spot; then the subject), the same-level premise, the AI read and the premises")
ART_TRASH_WHY = ("Artorius's loop runs through open country with wildlife hostile to One (Elder Shardtooth 7445, Chillwind Ravager 7449, level 57, "
                 "aggro about 15 yd, wander 15 yd) within 5-15 yd of many points of the loop: nothing is swept, because he walks; god mode keeps One up, "
                 "the pull is read from the target and not from the player's combat state, and the judged lines name the Doombringer and The Cleaner by entry; "
                 "a wildlife pull is recorded (SHEET lab point)")
TRASH_WHY = ("nothing hostile to the seat stands within the reach of the subject (SHEET 4, open check 2): the subject's ground is open country or the "
             "goblin town of Everlook, friendly to the card's lead; nothing is swept")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-winterspring loaded: Lorax's, Rivern's, Mau'ari's and Artorius's gossip and Artorius's "
    "transform and fight as scripts) and on a rows world (rows run: i3 / w1, the module not loaded: the gossip, the vendor gate, the remake and the transform as the rows update 20261114210000, SHEET 8.2 R1; the delta 20261115060000 gives the yeti's 17163 its spell target on both modes; the delta 20261117000000 shows Mau'ari's remake option only without a cache, as the module's fixed hello does). "
    "The world picks the mode; the card neither cleans nor switches it, and the Setup records Artorius's AI class as the world proof (W2: `.npc aiinfo`, "
    "npc_artoriusAI on C++, CreatureEventAI on rows; every card reads Artorius, the four other cards hop to him first and then to their subject). "
    "Quote keys: ws = modules/mod-zone-winterspring/src/winterspring.cpp, misc = modules/mod-miscellaneous (The Cleaner), si = the core's item-spell script of the yeti, "
    "cre = sql/base/tw_world_creature.sql, nt / bt / gm / gmo / cond / mvs / spl / qss / rel / w05xx = the npc_text, broadcast, gossip, option, condition, movement-script, "
    "spell, quest-status-spell, quest-relation and update rows of the SHEET's Sources; the lines are those of the SHEET. "
    "Setup is the shortest legal way to the subject: god mode, two hops to Artorius (he walks an active loop; a hop from another map lands on his spawn row, only one on his map follows him), and in the cards that prove the world on him first one more to the subject, each with a `setup_reason`, "
    "the same-level premise, the AI read and the quest premises. GM is used only for the hops, the reads, the FALLBACK quest, item and standing moves and the "
    "respawn; every dialog read is made with GM off, because a GM skips the gossip conditions (`Player.cpp:14045-14235`) and a rows world would show an option "
    "whatever the quest says, and every wire window starts at least 2 s after `.gm off`: a GM in GM mode is sent what a player is not and the client drops it only "
    "at the next visibility pass (`GameObject.cpp:1278-1284`). A quest's server state is read by `.quest status <id>` (\"Quest ID: N - [COMPLETE]\", "
    "`Commands.cpp:4276`); never `.quest complete` as a premise: it leaves spell-cast counters at 0. The exact texts of the client's gossip window, the option "
    "titles, the says and the emotes are unverified until a first run records them (SHEET lab point 2); the judged reads are the dialog kind, the option and "
    "quest counts, `.quest status`, the item counts, `UnitName`, the vendor window and the wire `spell <id> by <entry>`, `seen` and `gone` records. A chat forbid "
    "carries a `.gps` reply inside its window, so an empty log cannot pass as green. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. "
    "`depends` holds the module, the rows updates 20261114210000 (R1), 20261115060000 (the yeti's spell target) and 20261117000000 (Mau'ari's remake option) and the test runner's crate.")


def q(s):
    """A Lua double-quoted literal (the texts hold apostrophes)."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def rd(x="", y="", z=""):
    return "return trtread(%s, %s, %s)" % (q(x), q(y), q(z))


def start_up():
    """The Setup's first lines: marks, GM and god mode, the Lua helpers."""
    return [mark("s0"), say(".gm on"), w(1), lua(LUA_WS, "the card's Lua helpers: the dialog read, the vendor read, the bag scan, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"),
            lua("trtOpt = nil trtS = nil trtA = nil trtPull = nil trtREP = nil trtK = nil trtGX = nil trtGY = nil trtGZ = nil trtQS = nil return 'if reset run'",
                "the card's Lua state is cleared: it lives until a relog, so a value from an earlier run must not stand for this run's"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]


def pick_art():
    return [until("local n = UnitName('target') if not (n and string.find(n, 'Artorius', 1, true)) then TargetByName('Artorius') return false end return true",
                  every=0.5, mx=16, c="a pick as a player's: Artorius by his base name (the client matches a unit by the entry of its guid, so the Doombringer is picked by this name too)"),
            w(0.5)]


def aiinfo_read(tag="ai"):
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the selected Artorius, the world proof"),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag="ai"):
    cls = CLS_ART
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: Artorius answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `ws:418-451`) or %s (the rows world: the stock AI row; the module "
                    "not loaded); neither, and the world cannot be judged" % (cls[0], cls[1][0])),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def world_proof():
    """The hop to Artorius and his AI class (W2): for the cards whose subject is another unit, the proof of the world."""
    acts = hop_art("Artorius, for the world proof (W2)", "the class of the subject is the same on both worlds, so the proof is Artorius's")
    acts += pick_art() + aiinfo_read() + [NO_TARGET, w(0.5)]
    return acts


def click_read2(tag, guid, what, x="", y="", z=""):
    """The player's click, the wait for a dialog (at most 2 s), then the read of the dialog (text x, first option's title y, first available quest z)."""
    return [mark(tag), click(guid, "the player's click on %s" % what),
            until(OPEN, every=0.5, mx=4, c="a dialog opens within 2 s of the click"),
            lua(rd(x, y, z), "the dialog as the client has it: kind, option count, quest counts, the text, the title and the quest title read (unverified)"),
            w(1), mark(tag + "e")]


def dlg(tag, quote, kind="gossip", opts=None, act=None, avail=None, txt=None, tl=None, ql=None):
    """One dialog read's checks; opts / act / avail are (count, quote), the others a quote."""
    out = [E("if dlg=%s" % kind, "lua", after=tag, before=tag + "e", mn=1, quote=quote)]
    if opts is not None:
        out.append(E("opts=%d " % opts[0], "lua", after=tag, before=tag + "e", mn=1, quote=opts[1]))
    if act is not None:
        out.append(E("act=%d " % act[0], "lua", after=tag, before=tag + "e", mn=1, quote=act[1]))
    if avail is not None:
        out.append(E("avail=%d " % avail[0], "lua", after=tag, before=tag + "e", mn=1, quote=avail[1]))
    if txt is not None:
        out.append(E("txt=ok", "lua", after=tag, before=tag + "e", mn=1, quote=txt))
    if tl is not None:
        out.append(E("tl=ok", "lua", after=tag, before=tag + "e", mn=1, quote=tl))
    if ql is not None:
        out.append(E("ql=ok", "lua", after=tag, before=tag + "e", mn=1, quote=ql))
    return out


def gps_keep(tag, key, what):
    """A `.gps` of the selection, parsed and kept under `key`."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'if reset'", "the `.gps` parse is cleared"), w(0.3), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("return trtkeep(%d)" % key, "the reading is kept")]


def cmp_read(tag, a, b, md, mz, why):
    return [mark(tag), lua("return trtcmp(%d, %d, %g, %g, '%s')" % (a, b, md, mz, tag), why), w(1), mark(tag + "e")]


def accept_read(tag, why):
    return [mark(tag), lua("if QuestFrame and QuestFrame:IsVisible() then AcceptQuest() return 'if accept' end return 'if accept none'", why), w(1.5)]


def common_setup(subject, guid, at_, qpre, extra=None, extra_chk=None, direct=False):
    """The common Setup: marks and helpers, the world proof (a hop to Artorius first), the hop to the subject, the same-level premise, the premises."""
    acts = start_up()
    if direct:
        acts += hop_art(subject, "the subject: Artorius walks a loop") + pick_art()
        acts += gps_keep("ga", 1, "Artorius's place (the selection)") + [SELF, w(0.3)]
        acts += gps_keep("gb", 2, "the player's own place, read at once after his (he walks on)")
        acts += cmp_read("sp", 1, 2, 15, 3, "the same-level premise: the player within 15 yd (2D) and 3 yd of height of the live Artorius")
        acts += pick_art() + aiinfo_read()
        acts += [mark("nm0"), lua("return trtnm()", "Artorius's name as the client has it (premise)"), w(1), mark("nm0e")]
        acts += [NO_TARGET, w(0.5)]
    else:
        acts += world_proof() + hop(guid, subject, "the second hop of the Setup: the subject")
        acts += here("sp", at_, 15, "the place read after the hop: the player on the subject's level, within reach")
    for qid in qpre:
        acts += status_read("q%d" % qid, qid, "the premise: %d is not in the log and not rewarded" % qid)
    if extra:
        acts += extra
    acts += [mark("su")]
    if direct:
        chk = aiinfo_checks()
        chk += [E("if sp ok", "lua", after="sp", before="spe", mn=1, premise=True,
                  quote="same-level: the hop put the player within 15 yd (2D) and 3 yd of height of the live Artorius (`.go creature`, `cre`: a walking loop); otherwise cannot judge"),
                E("if nm=Artorius the Amiable", "lua", after="nm0", before="nm0e", mn=1, premise=True,
                  quote="premise: the selected unit's name is \"Artorius the Amiable\" (the transform has not happened); otherwise a run left him changed and the card cannot be judged")]
    else:
        chk = aiinfo_checks() + [here_check("sp", "same-level: the second hop put the player on the subject's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge")]
    for qid in qpre:
        chk += status_check("q%d" % qid, qid, "NONE", "the premise: %d is not in the quest log, the server holds it as NONE (`Commands.cpp:4276`); otherwise an earlier run's quest is there and the card cannot be judged" % qid, premise=True, rewarded="No")
    chk += (extra_chk or [])
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return acts, chk


def sel_active_complete_reward(tag_r, why):
    """The turn-in as a player does it: the active quest, complete, the reward (mark `tag_r` just before it)."""
    return [lua("if trtdlg() == 'gossip' then SelectGossipActiveQuest(1) return 'if sel gossip' end return 'if sel ' .. trtdlg()",
                "the player picks the active quest in the window"), w(1),
            lua("if QuestFrame and QuestFrame:IsVisible() then CompleteQuest() return 'if complete' end return 'if complete none'", "the player completes it"), w(1),
            mark(tag_r), lua("if QuestFrame and QuestFrame:IsVisible() then GetQuestReward(1) return 'if reward' end return 'if reward none'", why), w(1.2)]


def clean_quest(qids, items=(), extra=None):
    """The cleanup: GM on, the quests and items go, read back as NONE (not a verdict)."""
    acts = [say(".gm on"), w(1), SELF, w(0.5)]
    for qid in qids:
        acts += [say(".quest remove %d" % qid, "FALLBACK, cleanup: %d goes, so the next run starts from none" % qid), w(1.5)]
    for it in items:
        acts += [say(".additem %d -%d" % it, "FALLBACK, cleanup: the item goes"), w(1.5)]
    acts += [NO_TARGET, w(0.5)]
    chk = []
    for qid in qids:
        acts += status_read("c%d" % qid, qid, "the cleanup's read: %d is gone" % qid)
        chk += status_check("c%d" % qid, qid, "NONE", "cleanup: %d is gone for the next run (not a verdict)" % qid, premise=True, rewarded="No")
    return acts, chk


# ---------------------------------------------------------------------------------------------------------------- ws-lorax
CHAIN = [("Bite your tongue", "What do you do"), ("I brood", "I can help"), ("Lorax laughs", "What deal"),
         ("demon forge", "Then what happened"), ("rune covered breastplate", "not safe")]


def card_lorax():
    # 5126 asks for Blacksmithing 285 (`w0507:3368`: RequiredSkill 164, RequiredSkillValue 285): a player without it is not offered the quest
    extra = [SELF, w(0.5), say(".learn %d" % SPELL_BS, "FALLBACK, setup: One learns Blacksmithing (Apprentice, %d): 5126 asks for Blacksmithing 285 "
                                                       "(`w0507:3368`), and a player without it is not offered the quest" % SPELL_BS), w(1),
             mark("sk1"), say(".setskill 164 285 300", "FALLBACK, setup: Blacksmithing to 285 of 300, the shortest way to a smith of 285"), w(1.5), mark("sk1e"),
             NO_TARGET, w(0.5)]
    extra_chk = [E("current maximum set to", "chat", after="sk1", before="sk1e", mn=1, premise=True,
                   quote="premise: One is a smith of 285, 5126's RequiredSkillValue (`w0507:3368`): `.setskill 164 285 300` answers the set line (LANG_SET_SKILL, "
                         "`Commands.cpp:498-555`); the error line means the `.learn` gave no skill, the quest is not offered and the card cannot be judged")]
    acts, chk = common_setup("Lorax on his ledge", LOR_GUID, LOR_AT, [Q_LORAX], extra=extra, extra_chk=extra_chk)
    setup = Step("Setup", "Setup: god mode, a hop to Artorius (W2) and one to Lorax, 5126 not taken and not rewarded, One a smith of 285", acts, chk, control=True)

    # Before: no option without 5126 (LX3), the default text (LX6), the quest offered; the accept
    acts = [mark("g")] + list(GM_OFF) + [w(2)] + click_read2("k", LOR_GUID, "Lorax (GM off), 5126 not taken", z="Tale")
    acts += [lua("if trtdlg() == 'gossip' then SelectGossipAvailableQuest(1) return 'if sel gossip' end return 'if sel ' .. trtdlg()",
                 "the player picks the available quest in Lorax's window"), w(1)]
    acts += [mark("a")] + accept_read("ac", "the player accepts 5126")[1:]
    acts += status_read("q1", Q_LORAX, "LX2's premise: 5126 is INCOMPLETE after the accept")
    chk = dlg("k", "LX1, LX6: a click on Lorax opens his gossip window with the quest list on both worlds (`ws:42-43`, `Player.cpp:14045`; the text is the default greeting, "
                   "recorded in the line)",
              opts=(0, "LX3: without 5126 in the log there is no gossip option (`ws:45`; rows: the option under the quest-taken condition): no option in the window, read with GM off "
                       "because a GM skips the rows' conditions"),
              avail=(1, "LX1: the window lists one available quest, 5126 (the halved count of benilla's two values per quest)"),
              ql="LX1: the available quest's title holds \"Tale\" (\"Lorax's Tale\", unverified string)")
    chk += status_check("q1", Q_LORAX, "INCOMPLETE", "premise: the server holds 5126 as INCOMPLETE after the accept (`Commands.cpp:4276`); otherwise Tale's option cannot be judged", premise=True)
    s_before = Step("Before", "One clicks Lorax without 5126: no option, the quest offered, accepted (LX3, LX6)", acts, chk, timeout=90)

    # Tale: the option (LX2), the five texts and titles (LX4), the sixth select closes the window (LX5)
    acts = click_read2("k2", LOR_GUID, "Lorax (GM off), 5126 incomplete", y="Talk to me")
    chk = dlg("k2", "LX2: a click on Lorax opens his gossip window",
              opts=(1, "LX2: with 5126 incomplete the window shows exactly one gossip option (`ws:45-46`; rows today: none, D1)"),
              tl="LX2: the option's title holds \"Talk to me\" (unverified string)")
    for i, (txt, ttl) in enumerate(CHAIN, 1):
        tag = "t%d" % i
        acts += [mark(tag), lua("SelectGossipOption(1) return 'if sel %d'" % i, "the player picks option 1 (select %d of 6)" % i), w(1.5),
                 lua(rd(txt, ttl), "the window after select %d: its text and the next option's title" % i), w(1), mark(tag + "e")]
        chk += [E("txt=ok", "lua", after=tag, before=tag + "e", mn=1,
                  quote="LX4: after select %d the window's text holds \"%s\" (text %d, `ws:57-76`, `nt:54`, `bt:49`; unverified string)" % (i, txt, 3758 + i)),
                E("tl=ok", "lua", after=tag, before=tag + "e", mn=1,
                  quote="LX4: after select %d the window's option title holds \"%s\" (`ws:57-76`; unverified string)" % (i, ttl))]
    acts += [mark("e"), lua("SelectGossipOption(1) return 'if sel 6'", "the sixth select: the last option, which closes the window and credits 5126"), w(1),
             lua("return 'if frame=' .. ((GossipFrame and GossipFrame:IsVisible()) and 'shown' or 'hidden')", "the gossip window as the client has it"), w(1), mark("ee")]
    chk.append(E("if frame=hidden", "lua", after="e", before="ee", mn=1,
                 quote="LX5: the sixth select closes the window (`ws:77-80`; rows: a gossip script, D1): the gossip window is gone in e..e+2"))
    s_tale = Step("Tale", "One takes Lorax's talk: the option, five texts with their titles, the window closes (LX2, LX4, LX5)", acts, chk, timeout=120)

    # Done: the credit
    acts = status_read("q2", Q_LORAX, "LX5: 5126 is COMPLETE after the last option (QUEST_EXPLORED)")
    chk = status_check("q2", Q_LORAX, "COMPLETE", "LX5: the last option credits 5126: the server holds it COMPLETE (`ws:77-80`, `Commands.cpp:4276`; rows today: not credited, D1)")
    s_done = Step("Done", "5126 is complete on the server (LX5)", acts, chk)

    # Turn-in: LX7
    acts = status_read("q3", Q_LORAX, "the turn-in's premise: 5126 is COMPLETE")
    acts += click_read2("k3", LOR_GUID, "Lorax (GM off), 5126 complete") + sel_active_complete_reward("r", "the player takes the reward")
    acts += status_read("q4", Q_LORAX, "5126 after the reward (Rewarded: Yes)")
    chk = status_check("q3", Q_LORAX, "COMPLETE", "premise: the server holds 5126 as COMPLETE before the turn-in (the credit of Done); otherwise the turn-in cannot be judged (rows today)", premise=True)
    chk += dlg("k3", "LX7: a click on Lorax opens a dialog with the quest list", kind="gossip",
               act=(1, "LX7: 5126 is listed as an active quest, exactly one"))
    chk += [E("Rewarded: Yes", "chat", after="q4", before="q4e", mn=1,
              quote="LX7: the turn-in went through: `.quest status 5126` says \"Rewarded: Yes\" after the reward (`rel`)")]
    s_turn = Step("Turn-in", "One turns 5126 in at Lorax (LX7)", acts, chk, timeout=90)

    acts, chk = clean_quest([Q_LORAX])
    acts += [SELF, w(0.5), say(".unlearn %d" % SPELL_BS, "FALLBACK, cleanup: Blacksmithing goes, so One is no smith again"), w(1),
             mark("sk3"), say(".setskill 164 1 1", "FALLBACK, a GM read: One has no Blacksmithing again (the error line)"), w(1.5), mark("sk3e"), NO_TARGET, w(0.5)]
    chk += [E("before using this command", "chat", after="sk3", before="sk3e", mn=1, premise=True,
              quote="cleanup: One has no Blacksmithing for the next run: `.setskill 164 1 1` answers \"... must have skill 164 (Blacksmithing) before using this command.\" "
                    "(`Commands.cpp:498-555`, LANG_SET_SKILL_ERROR; not a verdict, the set line means a rank is left)")]
    s_clean = Step("Clean", "Cleanup (not judged): 5126 is removed and Blacksmithing unlearned, so a rerun starts from none", acts, chk)

    steps = finish(setup, [s_before, s_tale, s_done, s_turn, s_clean])
    add("ws-lorax", "Lorax", "Winterspring: One takes Lorax's talk and turns Lorax's Tale in (W2, LX1-LX7)", steps, 150,
        SETUP_WHY_2, TRASH_WHY, {}, [Q_LORAX], "One", [
            "Measures W2, LX1-LX7 (SHEET 5: Setup, Before, Tale, Done, Turn-in, Clean; Lorax 42264, the quest 5126). Lead faction: One, the level 60 Human Warrior, alone, because Lorax is "
            "faction 35 and 5126 has no race mask (neutral content). Two hops: Artorius first for the world proof, then Lorax. 5126 asks for Blacksmithing 285 (`w0507:3368`, "
            "RequiredSkill 164, RequiredSkillValue 285): the Setup teaches it by GM (FALLBACK `.learn 2018` and `.setskill 164 285 300`, premise: the set line) and Clean "
            "unlearns it (`.unlearn 2018`, read back by the `.setskill` error line). The clicks, the selects and the quest accept, complete and "
            "reward are a player's, GM off; the reads are GM's. Every window hangs on a mark set by the act (k, t1-t5, e, q4) and ends inside its step. "
            "KNOWN FAILS: none (the rows updates 20261114210000, R1, 20261115060000 and 20261117000000 are in `depends`). Not covered: the E rows (SHEET 3): none judged on their own."])


# ---------------------------------------------------------------------------------------------------------------- ws-rivern
def card_rivern():
    extra = [mark("rp0"), lua("return trtrep()", "the player's recorded standing with the Wintersaber Trainers (lab point 1)"), w(1), mark("rp0e"),
             SELF, w(0.5), say(".modify rep 589 0", "FALLBACK, setup: the standing is Neutral (0), the premise of RV2's vendor gate"), w(1.5),
             mark("rp1"), lua("return trtrep()", "the standing after the move (recorded)"), w(1), mark("rp1e"), NO_TARGET, w(0.5)]
    acts, chk = common_setup("Rivern Frostwind at Frostsaber Rock", RIV_GUID, RIV_AT, [], extra=extra)
    setup = Step("Setup", "Setup: god mode, a hop to Artorius (W2) and one to Rivern, the standing set to Neutral", acts, chk, control=True)

    acts = [mark("g")] + list(GM_OFF) + [w(2)] + click_read2("k", RIV_GUID, "Rivern (GM off), Neutral", y="browse") + close_dialog()
    chk = dlg("k", "RV1: a click on Rivern opens his gossip window (`ws:91-92`)",
              opts=(0, "RV2: at Neutral the vendor option is hidden (`ws:94-95`, faction 589 needs Friendly): no gossip option in the window, read with GM off "
                       "(rows today: the default vendor option at any standing, D3)"))
    s_below = Step("Below", "One clicks Rivern at Neutral: no vendor option (RV2)", acts, chk)

    acts = [say(".gm on"), w(1), SELF, w(0.5), say(".modify rep 589 3000", "FALLBACK, setup of the step: Friendly (3000) with the Wintersaber Trainers"), w(1.5),
            mark("rp2"), lua("return trtrep()", "the standing after the move (recorded)"), w(1), mark("rp2e"), NO_TARGET, w(0.5)]
    acts += [mark("g2")] + list(GM_OFF) + [w(2)] + click_read2("k2", RIV_GUID, "Rivern (GM off), Friendly", y="browse")
    acts += [mark("sv"), lua("SelectGossipOption(1) return 'if sel vendor'", "the player picks the vendor option"), w(1.2),
             lua("return trtmerch()", "the vendor window as the client has it"), w(0.7), mark("ve"),
             lua("if MerchantFrame and MerchantFrame:IsVisible() then CloseMerchant() end return 'if closed merchant'", "the player closes the vendor window"), w(0.5)]
    acts += close_dialog()
    chk = dlg("k2", "RV2: a click on Rivern opens his gossip window",
              opts=(1, "RV2: at Friendly the window shows exactly one gossip option (`ws:94-95`)"),
              tl="RV2: the option's title holds \"browse\" (\"I want to browse your goods.\", unverified string)")
    chk += [E("if merch=shown", "lua", after="sv", before="ve", mn=1, quote="RV3: the select opens the vendor window: MerchantFrame is shown in s..s+2 (`ws:102-105`; rows: the default vendor action)"),
            E("items=ok", "lua", after="sv", before="ve", mn=1, quote="RV3: the vendor list holds at least one item (`GetMerchantNumItems()`)"),
            E("saddle=yes", "lua", after="sv", before="ve", mn=1, quote="RV3: the list holds 13086, the Winterspring Frostsaber's reins (`w0509:9051`)")]
    s_friend = Step("Friendly", "One at Friendly: the vendor option and the vendor window with the saddle (RV2, RV3)", acts, chk, timeout=90)

    acts = [say(".gm on"), w(1), SELF, w(0.5),
            lua("SendChatMessage('.modify rep 589 ' .. tostring(trtREP or 0), 'SAY') return 'if restore ' .. tostring(trtREP or 0)",
                "FALLBACK, cleanup: the standing goes back to the value recorded in Setup (0 if none was read)"), w(1.5),
            mark("rp3"), lua("return trtrep()", "the standing after the cleanup (recorded)"), w(1), mark("rp3e"), NO_TARGET, w(0.5)]
    s_clean = Step("Clean", "Cleanup (not judged): the standing is put back", acts, [])

    steps = finish(setup, [s_below, s_friend, s_clean])
    add("ws-rivern", "Rivern-Frostwind", "Winterspring: One at Rivern Frostwind: the vendor option by standing, the vendor list (W2, RV2, RV3)", steps, 100,
        SETUP_WHY_2, TRASH_WHY, {}, [], "One", [
            "Measures W2, RV2, RV3 (SHEET 5: Setup, Below, Friendly, Clean; Rivern 42201, faction 589, item 13086). Lead faction: One, the level 60 Human Warrior, alone, because Rivern is "
            "of the Wintersaber Trainers (faction 874), hostile to the Horde, and his quests are Alliance only. Two hops: Artorius first for the world proof, then Rivern. The standing "
            "is read from the reputation list by name (recorded; a faction under a collapsed header is not listed, then 0 is put back) and set by `.modify rep 589`: 0 (Neutral) for Below, "
            "3000 (Friendly) for Friendly. The clicks and the select are a player's, GM off. Every window hangs on a mark set by the act (k, k2, sv) and ends inside its step. "
            "KNOWN FAILS: none (the rows updates 20261114210000, R1, 20261115060000 and 20261117000000 are in `depends`). Not covered: the E rows (RV1, RV4, RV5)."])


# ---------------------------------------------------------------------------------------------------------------- ws-mauari
def card_mauari():
    extra = [mark("i0"), lua("return 'if item=' .. trtcount(%d)" % ITEM_CACHE, "the premise: the bags hold no cache 12384"), w(1), mark("i0e"),
             SELF, w(0.5), say(".additem %d 10" % ITEM_SHARDS, "FALLBACK, setup: the ten Frostmaul Shards of 969 (their gathering is not the module's)"), w(1.5),
             say(".quest add %d" % Q_MAU1, "FALLBACK, setup: 969 by GM (its items are in the bags)"), w(1.5), NO_TARGET, w(0.5)]
    extra += status_read("qa", Q_MAU1, "969 is COMPLETE after the add (the ten shards are in the bags)")
    chk0 = [E("if item=0", "lua", after="i0", before="i0e", mn=1, premise=True, quote="premise: no cache 12384 is in the bags before the card; otherwise the cache's arrival cannot be told from an old one")]
    chk0 += status_check("qa", Q_MAU1, "COMPLETE", "premise: the server holds 969 as COMPLETE after the add (the ten shards are in the bags); otherwise Luck cannot be judged", premise=True)
    acts, chk = common_setup("Witch Doctor Mau'ari in Everlook", MAU_GUID, MAU_AT, [Q_MAU1, Q_MAU2], extra=extra, extra_chk=chk0)
    setup = Step("Setup", "Setup: god mode, a hop to Artorius (W2) and one to Mau'ari, 975 not taken, 969 taken and complete", acts, chk, control=True)

    acts = [mark("g")] + list(GM_OFF) + [w(2)] + click_read2("k", MAU_GUID, "Mau'ari (GM off), 969 complete", x="great knowledge")
    chk = dlg("k", "MA1, MA7: a click on Mau'ari opens her gossip window (`ws:116-117`)",
              opts=(0, "MA1: before 975 is rewarded the window has no gossip option (`ws:124-125`)"),
              act=(1, "MA7: 969 is listed as an active quest, exactly one"),
              txt="MA1: the window's text holds \"great knowledge\" (text 3375, `ws:124-125`, `nt:54`, `bt:49`; rows: the default greeting, D5; unverified string)")
    s_hello = Step("Hello", "One clicks Mau'ari with 969 complete: her text 3375, no option (MA1)", acts, chk, timeout=60)

    # Luck: turn 969 in, the chain offers 975 (MA5), accept (the clock a)
    acts = sel_active_complete_reward("r", "the player takes the reward of 969")
    acts += [mark("n0"), lua("return 'if next=' .. trtdlg() .. ' ' .. tostring(GetTitleText())", "the window after the reward: the next quest's detail, if the client chains it"), w(1), mark("n0e")]
    acts += [mark("a"), lua("if QuestFrame and QuestFrame:IsVisible() then trtA = GetTime() AcceptQuest() return 'if accept' end return 'if accept none'", "the player accepts 975 (the clock a)"), w(1.5)]
    acts += status_read("q5", Q_MAU1, "969 after the reward (Rewarded: Yes)")
    acts += [mark("fb"), click(MAU_GUID, "FALLBACK: the player clicks Mau'ari again; the window offers 975 only if the reward did not chain it"),
             until(OPEN, every=0.5, mx=4, c="a dialog opens within 2 s of the click"),
             lua("if trtA then return 'if fb none' end if trtdlg() == 'gossip' and trtnavail() >= 1 then SelectGossipAvailableQuest(1) end "
                 "if QuestFrame and QuestFrame:IsVisible() then trtA = GetTime() AcceptQuest() return 'if fb accept' end return 'if fb none'",
                 "FALLBACK: the player takes 975 from the quest list when the reward did not chain it, and the clock starts then"), w(1.5),
             lua("return trtclose()", "the player closes whatever is open"), w(0.5), mark("fbe")]
    acts += status_read("q6", Q_MAU2, "975 after the accept (INCOMPLETE until its timer ends)")
    chk = [E("Rewarded: Yes", "chat", after="q5", before="q5e", mn=1, quote="MA5: 969 is rewarded after the reward click (the turn-in went through, `rel`)"),
           E("if next=quest", "lua", after="n0", before="n0e", mn=1,
             quote="MA5: 969's turn-in offers 975: the quest detail is shown right after the reward (`w0507:1921`, `rel`; when benilla does not chain it the FALLBACK click offers it, the line records which)"),
           E("[INCOMPLETE]", "chat", after="q6", before="q6e", mn=1, quote="MA5, premise: the server holds 975 as INCOMPLETE after the accept (the clock of MA6 is running)", premise=True)]
    s_luck = Step("Luck", "One turns 969 in and accepts 975 (MA5)", acts, chk, timeout=90)

    # Cache: 975 completes ten seconds after the accept (MA6), the turn-in gives the cache
    acts = [SELF, w(0.5), hold_until("trtA", 9, every=0.25), mark("c9")]
    for i in range(5):
        acts += [say(".quest status %d" % Q_MAU2, "FALLBACK, a GM read: the poll of 975's state, one read a second"), w(1)]
    acts += [mark("c9e"), NO_TARGET, w(0.5)]
    acts += click_read2("k2", MAU_GUID, "Mau'ari (GM off), 975 complete") + sel_active_complete_reward("r2", "the player takes the reward of 975: the cache")
    acts += [mark("i1"), lua("return 'if item=' .. trtcount(%d)" % ITEM_CACHE, "the cache in the bags after the reward"), w(1), mark("i1e")]
    acts += status_read("q7", Q_MAU2, "975 after the reward (Rewarded: Yes)")
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_MAU2, "chat", after="c9", within=5, mn=1,
             quote="MA6: 975 completes 10 s after the accept (`qss`): `.quest status 975` says [COMPLETE] in a+9..a+14 (the poll starts at a+9 on the clock set at the accept, one read a second)"),
           E("Quest ID: %d - [" % Q_MAU2, "chat", after="c9", before="c9e", mn=1, premise=True, quote="the poll's replies came inside the window (a chat line, not silence from a dead log)")]
    chk += dlg("k2", "MA6: a click on Mau'ari opens her window with 975 complete", act=(1, "MA6: 975 is listed as an active quest, exactly one"))
    chk += [E("if item=1", "lua", after="i1", before="i1e", mn=1, quote="MA6: the turn-in gives the cache 12384, one in the bags (`rel`)"),
            E("Rewarded: Yes", "chat", after="q7", before="q7e", mn=1, quote="MA6: 975 is rewarded after the turn-in")]
    s_cache = Step("Cache", "975 completes by itself after ten seconds; One turns it in and gets the cache (MA6)", acts, chk, timeout=120)

    # Again: text 3377 with the cache held and no option (MA2, MA4), the option once the cache is gone (MA2), the select casts 16351 (MA3)
    acts = click_read2("k3", MAU_GUID, "Mau'ari (GM off), 975 rewarded, a cache in the bags", x="E'ko")
    acts += [mark("i2"), lua("return 'if item=' .. trtcount(%d)" % ITEM_CACHE, "the cache is still in the bags while the window shows no option (MA4)"), w(1), mark("i2e")]
    acts += close_dialog()
    acts += [say(".gm on"), w(1), SELF, w(0.5), say(".additem %d -1" % ITEM_CACHE, "FALLBACK, setup of the step: the cache goes, so the option's cast is the only source of the next"), w(1.5), NO_TARGET, w(0.5)]
    acts += [mark("i3"), lua("return 'if item=' .. trtcount(%d)" % ITEM_CACHE, "the premise: no cache in the bags before the select"), w(1), mark("i3e")]
    acts += [mark("g2")] + list(GM_OFF) + [w(2)] + click_read2("k4", MAU_GUID, "Mau'ari (GM off), no cache held", x="E'ko", y="Cache")
    acts += [mark("c"), lua("SelectGossipOption(1) return 'if sel cast'", "the player picks the option: Mau'ari casts the cache on him"), w(3.2),
             mark("ci"), lua("return 'if item=' .. trtcount(%d)" % ITEM_CACHE, "the cache in the bags at c+3"), w(1), mark("cie")]
    acts += close_dialog()
    chk = dlg("k3", "MA2, MA4: a click on Mau'ari with a cache held opens her gossip window",
              opts=(0, "MA4: while a cache 12384 is held (bank included) the window shows no option: the cache is unique (max_count 1, `w0505:8988`) and the hello offers "
                       "a new one only when none is held (`ws:119-123` at 8bb8a7b11, the module fix: `HasItemCount(12384, 1, true)`; rows: option 0 of menu 6180008 under the AND 6180027 of 6180012 and "
                       "the reversed bank-item condition 6180026, update 20261117000000)"),
              txt="MA2: the window's text holds \"E'ko\" (text 3377 on 975 rewarded alone, `ws:124` at 8bb8a7b11; rows: the default greeting, D5; unverified string)")
    chk += [E("if item=1", "lua", after="i2", before="i2e", mn=1, premise=True,
              quote="for MA4: the bags hold the cache 12384 while opts=0 was read; otherwise the missing option says nothing about the held cache"),
            E("if item=0", "lua", after="i3", before="i3e", mn=1, premise=True, quote="premise: no cache in the bags before the select; otherwise the cast's gift cannot be told from an old cache"),
            ] + dlg("k4", "MA2: a click on Mau'ari with no cache held opens her gossip window",
                    opts=(1, "MA2: once 975 is rewarded and no cache is held the window shows exactly one gossip option (`ws:119-123` at 8bb8a7b11; rows: option 0 of menu 6180008, condition 6180027)"),
                    txt="MA2: the window's text holds \"E'ko\" (text 3377, `ws:124` at 8bb8a7b11; rows: the default greeting, D5; unverified string)",
                    tl="MA2: the option's title holds \"Cache\" (\"I'd like you to make me a new Cache of Mau'ari please.\", unverified string)") + [
            E("spell 16351 by 10307", "wire", after="c", within=3, mn=1,
              quote="MA3: the select makes Mau'ari cast 16351 on the player in c..c+3 (`ws:132-136`, `spl`; rows: a gossip script's CAST_SPELL, D6)"),
            E("if item=1", "lua", after="ci", before="cie", mn=1, quote="MA3: the cast gives the cache: one 12384 in the bags at c+3")]
    s_again = Step("Again", "One asks Mau'ari for a new cache: her text, the option, the cast and the cache (MA2, MA3, MA4)", acts, chk, timeout=120)

    acts, chk = clean_quest([Q_MAU2, Q_MAU1], items=[(ITEM_CACHE, 1)])
    s_clean = Step("Clean", "Cleanup (not judged): 975, 969 and the cache are removed so a rerun starts from none", acts, chk)

    steps = finish(setup, [s_hello, s_luck, s_cache, s_again, s_clean])
    add("ws-mauari", "Witch-Doctor-Mauari", "Winterspring: Orko at Witch Doctor Mau'ari: the chain 969 and 975 and the cache (W2, MA1-MA6)", steps, 180,
        SETUP_WHY_2, TRASH_WHY, {}, [Q_MAU1, Q_MAU2], "Orko", [
            "Measures W2, MA1-MA6 (SHEET 5: Setup, Hello, Luck, Cache, Again, Clean; Mau'ari 41765, the quests 969 and 975, the cache 12384, the spell 16351). Lead faction: Orko, the level 60 "
            "Orc Warrior, Horde, alone, because the witch doctor's chain starts with the Horde quest 6606 (969 and 975 are its tail). Two hops: Artorius first for the world proof, then "
            "Mau'ari. The ten Frostmaul Shards of 969 and the quest itself come by FALLBACK (`.additem`, `.quest add`: their gathering is not the module's), read back by `.quest status`; "
            "the turn-ins, the accept and the option are a player's, GM off. 975 completes by itself 10 s after the accept: the card polls it from a clock set at the accept (a, trtA). "
            "Every window hangs on a mark set by the act (k, a, c9, k3, k4, c) and ends inside its step. KNOWN FAILS: none (the rows updates 20261114210000, R1, 20261115060000 and 20261117000000 are in `depends`). Not covered: the E rows (SHEET 3): none judged on their own."])


# ---------------------------------------------------------------------------------------------------------------- ws-artorius
def hello_premise(tag):
    """Hello's option (kept in the Lua global trtOpt when its window was read) as the premise of a later step: a window cannot leave its own step."""
    acts = [mark(tag), lua("return 'if hello=' .. tostring(trtOpt)", "Hello's option count, kept when the window was read"), w(1), mark(tag + "e")]
    chk = [E("if hello=1", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="premise: Hello read the gossip option (opts=1): without it the select cannot unmask him (the rows today), so this step cannot be judged")]
    return acts, chk


def card_artorius():
    acts, chk = common_setup("Artorius the Amiable on his loop", ART_GUID, None, [Q_ART], direct=True)
    setup = Step("Setup", "Setup: god mode, a hop to Artorius (his AI class is W2), 7636 not taken", acts, chk, control=True)

    # Without: a second hop (the Setup took a while and he walks), GM off first, the click at once after the hop
    acts = [mark("g")] + list(GM_OFF)
    acts += hop_click("he walks a loop: the Setup took a while, the hop on his map follows his live spot")
    acts += click_read2("k", ART_GUID, "Artorius (GM off), 7636 not taken", y="real face") + close_dialog()
    chk = dlg("k", "AR3: a click on Artorius opens a window (`ws:358-359`)",
              opts=(0, "AR3: without 7636 incomplete the window has no gossip option (`ws:358-359`): no option, read with GM off because a GM skips the rows' conditions"))
    s_without = Step("Without", "One clicks Artorius without 7636: no option (AR3)", acts, chk, timeout=90)

    # Hello: 7636 by GM, the click; the option count is kept for the later steps' premise
    acts = [say(".gm on"), w(1), SELF, w(0.5), say(".quest add %d" % Q_ART, "FALLBACK, setup of the step: 7636 by GM (the non-hunter's path)"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("q1", Q_ART, "AR1's premise: 7636 is INCOMPLETE after the add")
    acts += list(GM_OFF)
    acts += [mark("g2")] + hop_click("he walked on while the quest was added: the hop on his map follows his live spot")
    acts += click_read2("kh", ART_GUID, "Artorius (GM off), 7636 incomplete", y="real face")
    acts += [lua("trtOpt = (trtdlg() == 'gossip') and trtnopt() or 0 return 'if kept opt ' .. trtOpt", "the option count of this window is kept for the later steps' premise"), w(0.5)]
    chk = dlg("kh", "AR1: a click on Artorius opens his gossip window",
              opts=(1, "AR1: with 7636 incomplete the window shows exactly one gossip option (`ws:358`, `ws:360-361`; rows today: none, D8)"),
              tl="AR1: the option's title holds \"real face\" (\"Show me your real face, demon.\", unverified string)")
    chk += status_check("q1", Q_ART, "INCOMPLETE", "premise: the server holds 7636 as INCOMPLETE after the add (`Commands.cpp:4276`); otherwise the option cannot be judged", premise=True)
    s_hello = Step("Hello", "One clicks Artorius with 7636 incomplete: the option (AR1)", acts, chk, timeout=90)

    # Unmask: the select; he stops (AR4); no Cleaner say before the transform (forbid)
    pa, pc = hello_premise("hp")
    acts = pa + pick_art()
    acts += [mark("ms"), lua("SelectGossipOption(1) trtS = GetTime() return 'if sel unmask'", "the player picks the option: the stop, the roar and the transform follow (the clock ms)"), w(1.2)]
    acts += gps_keep("g3", 3, "Artorius's place 1.5 s after the select (the selection)")
    acts += [mark("ni"), say(".npc info", "FALLBACK, a GM read: Artorius's NPC flags after the select (no wait: a miss must not stop the run before Clean)"), w(1.5), mark("nie")]
    acts += [hold_until("trtS", 5, every=0.25)] + gps_keep("g4", 4, "Artorius's place at s+5 (the selection)")
    acts += [mark("st"), lua("return trtcmp(3, 4, 2, 5, 'still')", "AR4: how far he moved between the two readings"), w(1), mark("ste"), mark("pe")]
    chk = pc + [
        E("npcFlags: 0.", "chat", after="ni", before="nie", mn=1,
          quote="AR4: the select takes his gossip flag: `.npc info` says the NPC flags are 0 (`ws:227-234`, `ws:366-371`; rows: MODIFY_FLAGS; the format of the reply is unverified)"),
        E("if still ok", "lua", after="st", before="ste", mn=1,
          quote="AR4: he stops: his place at s+5 is within 2 yd of his place at s+1.5 (the `.gps` of the selection, read twice; a walk at 2.75 yd/s would move him about 9 yd)"),
        F("You dare interfere", "chat", after="ms", before="pe", quote="AR17: the Cleaner says nothing before the transform: no \"You dare interfere\" line from the select to about s+7 (the window carries the `.gps` replies as its own premise)"),
        E("X: ", "chat", after="ms", before="pe", mn=2, premise=True, quote="the two `.gps` replies came inside the forbid's window: chat lines, not silence from a dead log")]
    s_unmask = Step("Unmask", "One asks Artorius to show his real face: he stops and gives no Cleaner say before the transform (AR4); he stays selected", acts, chk, timeout=90)

    # Cleaner: the windows hang on the clock mark t (s+8.5, before the transform at s+10); AR6 is the server's entry; the fallback swing; the Cleaner (AR8, AR17)
    pa, pc = hello_premise("hp2")
    acts = pa + [lua("if not UnitExists('target') then TargetByName('Artorius') end return 'if keep ' .. tostring(UnitName('target'))",
                     "Artorius stays selected from Unmask (picked again by his base name only if the target went)"), w(0.3)]
    acts += at("trtS", 8.5, "t")
    acts += [until("if not UnitExists('target') then TargetByName('Artorius') return false end local n = UnitName('target') "
                   "if (n and string.find(n, 'Doombringer', 1, true)) or UnitIsEnemy('player', 'target') then return true end return false",
                   every=0.25, mx=40, mk="tn", c="the transform at s+10 as the client sees it: the selected unit is named the Doombringer or turns hostile (its faction 90)"),
             mark("n9"), lua("return trtnm() .. ' enemy=' .. tostring(UnitIsEnemy('player', 'target'))", "the selected unit's name and hostility as the client has them (recorded)"), w(1), mark("n9e"),
             mark("ni3"), say(".npc info", "FALLBACK, a GM read: AR6, the entry of the selected unit after the transform (no wait: the unit may be gone already)"), w(1.5), mark("ni3e")]
    acts += [lua("if UnitExists('target') and UnitIsEnemy('player', 'target') and not UnitAffectingCombat('target') then trtPull = 'fallback' return 'if pull=fallback' end "
                 "if UnitExists('target') and UnitIsEnemy('player', 'target') then trtPull = 'sight' return 'if pull=sight' end trtPull = 'none' return 'if pull=none'",
                 "the pull is read from the target, not the player (wildlife may have pulled the player): a hostile Doombringer not yet in combat takes the fallback swing"), w(0.3),
             MELEE_ON, w(1),
             lua("if trtPull == 'fallback' and CheckInteractDistance('target', 3) then return trtswing() end return 'if no swing'",
                 "the fallback: the swing is started once and only within 9.9 yd, after the turn, and only when nothing pulled"), w(7), MELEE_OFF, w(0.5), mark("xe")]
    chk = pc + [
        E("Entry: 14535.", "chat", after="ni3", before="ni3e", mn=1,
          quote="AR6: at 10 s the transform: the selected unit is the Doombringer, `.npc info` says \"Entry: 14535.\" (`ws:218-225`, `ws:305-312`: UPDATE_ENTRY 14535; rows today: not at all, D8); its client name is recorded in n9"),
        E("attack start by 14535 on player", "wire", after="t", before="xe", mn=1,
          quote="AR8: the Doombringer attacks the player (any non-hunter in his fight, `ws:237-245`): `attack start by 14535 on player` from the mark t (s+8.5) on, by sight or after the fallback swing"),
        E("gone 14535", "wire", after="t", before="xe", mn=1,
          quote="AR8: the Doombringer is gone: 14535 destroyed (`ws:252-279`: DESPAWN; rows today: not at all, D8)"),
        E("seen 14503 ", "wire", after="t", before="xe", mn=1,
          quote="AR8: The Cleaner stands where he stood: 14503 created (`ws:252-279`: TEMP_SUMMON; the Cleaner is `misc:1287-1353`)"),
        E("melee by 14503 on player", "wire", any_=["attack start by 14503 on player"], after="t", before="xe", mn=1,
          quote="AR8: The Cleaner attacks the player (`ws:252-279`: AttackStart on the Doombringer's list; `misc:1287-1353`, `st:52`): his blow `melee by 14503 on "
                "player`, or the attack start; the attack start of a unit summoned already fighting reaches the client before the unit's create and is not logged "
                "(w1-20261114-224700: `22:48:56.069 seen 14503`, then `22:48:58.117 melee by 14503 on player`, no attack start)"),
        E("You dare interfere", "chat", after="t", before="xe", mn=1,
          quote="AR17: The Cleaner says -1289010, \"You dare interfere with this being's testing?\" (`misc:1287-1353`; unverified string, D14: needs mod-miscellaneous)")]
    s_cleaner = Step("Cleaner", "The Doombringer fights One and The Cleaner takes his place (AR6, AR8, AR17)", acts, chk, timeout=90)

    # Leave: the Cleaner leaves when the fight ends (AR17)
    pa, pc = hello_premise("hp3")
    acts = pa + [say(".gm on"), mark("e"), w(5), mark("ee")]
    chk = pc + [E("gone 14503", "wire", after="e", before="ee", mn=1,
                  quote="AR17: with the player a GM the fight ends and The Cleaner leaves: 14503 destroyed in e..e+4 (its evade despawn, `misc:1287-1353`)")]
    s_leave = Step("Leave", "The fight ends: The Cleaner leaves (AR17)", acts, chk)

    # Clean: the respawn (AR16)
    acts = [say(".gm on"), w(1),
            lua("TargetByName('The Cleaner', true) if UnitName('target') == 'The Cleaner' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') "
                "return 'if cleaner=die' end return 'if cleaner=none'",
                "FALLBACK, cleanup: a Cleaner still standing at the fight's place (his own script despawns him on evade; without it he stays 20 min, "
                "`ws:252-279`) dies, so the next card on the world finds the loop clear"), w(1.5), NO_TARGET, w(0.5)]
    acts += hop(ART_GUID, "Artorius, dead", "the Doombringer's despawn leaves him dead at his spawn (w1-20261114-224700: `.npc info` Entry 14535, health 0, "
                "at 7909.7, -4598.7), so the hop lands there and the dead unit can be picked", wait=3) + pick_art()
    acts += [say(".respawn", "FALLBACK, cleanup: the selected dead Artorius respawns (`Commands.cpp` `.respawn`: the selected dead creature; with none "
                 "selected it acts on the grid around the player, which missed him)"), w(3)] + pick_art()
    acts += [mark("n1"), lua("return trtnm()", "the selected unit's name after the respawn (AR16)"), w(1), mark("n1e")]
    acts += [mark("ni2"), say(".npc info", "a GM read: his entry and NPC flags after the respawn"), w(1.5), mark("ni2e")]
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_ART, "FALLBACK, cleanup: 7636 goes"), w(1.5), say(".additem %d -1" % ITEM_ART, "FALLBACK, cleanup: 7636's source item goes"), w(1.5), NO_TARGET, w(0.5)]
    acts += status_read("qc", Q_ART, "the cleanup's read: 7636 is gone")
    chk = [E("if nm=Artorius the Amiable", "lua", after="n1", before="n1e", mn=1,
             quote="AR16: the respawn brings the Amiable back: the selected unit's name is \"Artorius the Amiable\" (`Creature.cpp:895-906`, `ws:186-205`; equal on both worlds)"),
           E("Entry: 14531.", "chat", after="ni2", before="ni2e", mn=1,
             quote="AR16: the server's read of the same: `.npc info` says \"Entry: 14531.\", the Amiable (`ws:186-205`)")]
    chk += status_check("qc", Q_ART, "NONE", "cleanup: 7636 is gone for the next run (not a verdict)", premise=True, rewarded="No")
    s_clean = Step("Clean", "Cleanup: he respawns as the Amiable (AR16); 7636 is removed", acts, chk, timeout=60)

    steps = finish(setup, [s_without, s_hello, s_unmask, s_cleaner, s_leave, s_clean])
    add("ws-artorius", "Artorius", "Winterspring: One unmasks Artorius the Amiable: the option, the transform and the Cleaner (W2, AR1-AR17)", steps, 210,
        SETUP_WHY, ART_TRASH_WHY, {}, [Q_ART], "One", [
            "Measures W2, AR1, AR3, AR4, AR6, AR8, AR16, AR17 (SHEET 5: Setup, Without, Hello, Unmask, Cleaner, Clean; Artorius 42301, the Doombringer 14535, The Cleaner 14503, the quest 7636). "
            "Lead faction: One, the level 60 Human Warrior, alone, because Artorius is of no side and 7636 has no race mask (neutral content); the card plays the non-hunter's path. "
            "Two hops: Artorius walks an active loop and `.go creature` follows a creature's live spot only on the player's own map, so the first hop (from another map) lands "
            "on his spawn row and the second on him; the Setup selects him, reads his place and the player's back to back (the same-level premise), then the W2 class and the "
            "name; Without and Hello hop to him again with GM already off and click 0.8 s after the hop, while he is within the click's 5.56 yd (he walks about 2.7 yd/s; "
            "a click on him stops him while the window is open). The steps after Hello "
            "take Hello's option count as their premise (kept in a Lua global: a window cannot leave its step), so on a rows world they cannot be judged. The SHEET's steps differ in four "
            "places. (1) AR6 is judged in Cleaner, not Unmask, by the server's entry (`.npc info` \"Entry: 14535.\"; the client's name after an entry change is recorded only): "
            "the pull windows of AR8 hang on the clock mark t, set at s+8.5 by the clock of the select, before the transform at s+10, so a pull with the transform is inside "
            "them; a window cannot leave the step that sets its mark. Unmask keeps Artorius selected and ends by about s+7. (2) The leave of The Cleaner "
            "(AR17, `gone 14503`) is its own step, Leave, between Cleaner and Clean, so that its premise stops it on a rows world while Clean's AR16 is read on both. (3) AR4's "
            "second click is a server read, `.npc info` (the NPC flags 0), because a click on a unit with no gossip flag is a click error that stops a run, plus the stand-still "
            "read of the `.gps` twice (the GM `.gps` reads the selected creature). (4) The order of the ordering `gone 14535` then `seen 14503` within 2 s is not read: an `anchor_plus` cannot be negative, so each is judged "
            "inside the window. Clean first kills a Cleaner still standing (where his script is not loaded he stays 20 min), then hops to Artorius, who lies dead at his "
            "spawn after the despawn, picks him and respawns him (AR16). Every window hangs on a mark set by the act or the clock (k, kh, ms, ni3, t, e) and ends inside its step. KNOWN FAILS: none. The Cleaner is scripted by mod-miscellaneous (`npc_the_cleaner`, `misc:1287-1353`), which a rows world does not load; "
            "there his rows, 20261115150000 (SHEET D14), give the immunity, the say and the leave, so Cleaner and Leave (AR8, AR17) are expected green on both modes, "
            "as is every other judged step (the rows updates 20261114210000, R1, 20261115060000 and 20261115150000 are in `depends`)."
            " Not covered: the U rows (SHEET 3): the hunter's claim, Demonic Frenzy and Doom, "
            "Stinging Trauma, the 20 minute leave and his death (no hunter seat); the roar (AR5) is a shot only."],
        timeout=timeout_of(250))


# ---------------------------------------------------------------------------------------------------------------- ws-yeti
def card_yeti():
    extra = [SELF, w(0.5), say(".quest add %d" % Q_YETI, "FALLBACK, setup: 5163 by GM (its giver Umi needs 977 first; the quest gives its source item)"), w(1.5),
             lua("if trtcount(%d) < 1 then SendChatMessage('.additem %d 1', 'SAY') return 'if item fallback' end return 'if item given'" % (ITEM_YETI, ITEM_YETI),
                 "FALLBACK: the source item 12928 comes by `.additem` when the quest add did not give it"), w(1.5), NO_TARGET, w(0.5)]
    extra += status_read("qa", Q_YETI, "5163 is INCOMPLETE after the add")
    extra += [mark("i0"), lua("return 'if item=' .. trtcount(%d)" % ITEM_YETI, "the premise: the bags hold one yeti item 12928"), w(1), mark("i0e")]
    extra += pick_unit("Legacki") + gps_keep("gl", 5, "Legacki's place (the selection)") + [w(2)] + gps_keep("gm", 6, "Legacki's place 2 s later (the selection)")
    extra += [SELF, w(0.5)] + gps_keep("gn", 7, "the player's own place") + [NO_TARGET, w(0.5)]
    extra += [mark("id"), lua("return trtcmp(5, 6, 1, 5, 'idle') .. ' ' .. trtcmp(5, 7, 10, 5, 'near')", "Legacki stands idle (two readings 2 s apart) and within 10 yd of the player"), w(1), mark("ide")]
    chk0 = [E("if item=1", "lua", after="i0", before="i0e", mn=1, premise=True, quote="premise: the bags hold exactly one yeti item 12928 before the use; otherwise the release cannot be judged"),
            E("if idle ok", "lua", after="id", before="ide", mn=1, premise=True, quote="premise: Legacki stands idle at his spawn (point 1 and 16 of his path): his place does not move between two readings 2 s apart; otherwise a walking Legacki cannot be targeted for the use"),
            E("if near ok", "lua", after="id", before="ide", mn=1, premise=True, quote="premise: Legacki is within 10 yd of the player (the use needs him in reach)")]
    chk0 += status_check("qa", Q_YETI, "INCOMPLETE", "premise: the server holds 5163 as INCOMPLETE after the add (`Commands.cpp:4276`)", premise=True)
    acts, chk = common_setup("Legacki at his spawn in Everlook", LEG_GUID, LEG_AT, [Q_YETI], extra=extra, extra_chk=chk0)
    setup = Step("Setup", "Setup: god mode, a hop to Artorius (W2) and one to Legacki, 5163 taken, the yeti item in the bags, Legacki idle in reach", acts, chk, control=True)

    acts = [mark("g")] + list(GM_OFF) + [w(2)] + gps_probe("pr") + pick_unit("Legacki")
    acts += [mark("r"), lua("return trtuse(%d)" % ITEM_YETI, "the player uses the yeti item with Legacki selected")]
    acts += [w(5.2), mark("re"), lua("return trtobj()", "the quest log's lines that name Legacki (UY5, recorded)"), w(1), mark("obje")]
    chk = [F("RAAAAAAAR!", "chat", after="g", before="r", quote="UY1: the yeti says nothing before the use: no \"RAAAAAAAR!\" line in g..r (the window carries the `.gps` reply as its own premise)"),
           E("X: ", "chat", after="pr", before="r", mn=1, premise=True, quote="the `.gps` reply came inside the forbid's window: a chat line, not silence from a dead log"),
           E("spell 17166 by player", "wire", after="r", within=4, mn=1, quote="UY1: the item's spell 17166 goes off from the player in r..r+4 (its cast time is 2 s, cast time index 5; `si:1323-1361`, core)"),
           E("seen 10980 ", "wire", after="r", within=4, mn=1, quote="UY1: the yeti 10980 appears in r..r+4, when the 2 s cast goes off (`si:1323-1361`)"),
           E("RAAAAAAAR!", "chat", after="r", within=5, mn=1, quote="UY1: the yeti says \"RAAAAAAAR!\" in r..r+5, after the 2 s cast (`si:1323-1361`, `bt:49`; unverified string)"),
           E("marches around", "chat", after="r", within=5, mn=1, quote="UY1: the yeti's emote \"%s marches around...\" in r..r+5, after the 2 s cast (unverified string)"),
           E("jumps in fright", "chat", after="r", within=5, mn=1, quote="UY1: Legacki's emote \"%s jumps in fright!\" in r..r+5, after the 2 s cast (unverified string)")]
    s_release = Step("Release", "One uses the yeti item on Legacki: the yeti appears, roars and Legacki jumps (UY1, UY5)", acts, chk, timeout=60)

    # Chase: Legacki runs; at his point 14 he casts 17163 and the yeti is gone (UY2, UY3)
    acts = [mark("cs"), wait_for("wire", "spell 17163 by 10978", 60, after="cs"), mark("u"), w(4), mark("ue")]
    chk = [E("spell 17163 by 10978", "wire", after="cs", before="ue", mn=1,
             quote="UY3: Legacki casts 17163 at the end of his run (`ws:399-406`, `mvs:58` 303: base rows on both modes), expected near r+25"),
           E("gone 10980", "wire", after="u", within=3, mn=1,
             quote="UY2, UY3: the yeti is hit by 17163, stops and is gone 1 s later: 10980 destroyed in u..u+3 (`ws:399-406`; rows: `sh:59`, `sh:124-125`); a yeti still there at u+5 did not keep up with Legacki (D12) or was not hit")]
    s_chase = Step("Chase", "Legacki runs, the yeti follows and is gone at his spell (UY2, UY3)", acts, chk, timeout=150)

    acts, chk = clean_quest([Q_YETI], items=[(ITEM_YETI, 1)])
    acts += [mark("lg"), lua("TargetByName('Legacki') return 'if repick'", "the player picks Legacki to read where he is"), w(0.7)]
    acts += gps_keep("gz", 8, "Legacki's place after the run (the selection)") + [w(0.5), mark("lge")]
    s_clean = Step("Clean", "Cleanup (not judged): 5163 and the yeti item are removed; Legacki's place is recorded", acts, chk)

    steps = finish(setup, [s_release, s_chase, s_clean])
    add("ws-yeti", "Umis-Yeti", "Winterspring: One releases Umi's yeti on Legacki: the yeti follows and is gone at his spell (W2, UY1-UY3, UY5)", steps, 170,
        SETUP_WHY_2, TRASH_WHY, {}, [Q_YETI], "One", [
            "Measures W2, UY1, UY2, UY3, UY5 (SHEET 5: Setup, Release, Chase, Clean; Legacki 42308, the yeti 10980, the item 12928, the spells 17166 and 17163, the quest 5163). Lead faction: "
            "One, the level 60 Human Warrior, alone, because Umi and Legacki are Everlook's goblins and 5163 has no race mask (neutral content). Two hops: Artorius first for the "
            "world proof, then Legacki's spawn (point 1 and 16 of his path, off the legs 11-14 where the run goes). 5163 comes by FALLBACK `.quest add` (its giver Umi needs 977 first); "
            "the item is used from the bag with Legacki selected, GM off, as a player does (lab point 4). The chase waits on Legacki's own `spell 17163 by 10978` (base rows, both modes), "
            "timeout 60 s, expected near r+25; the Release's reads come 2 s after `.gm off`. Every window hangs on a mark set by the act (g, r, u) and ends inside its step. KNOWN FAILS: none "
            "declared (UY1, UY3 and UY5 are equal on both modes; UY2 differs by D12 but is read through UY3). The Chase's hit on the yeti needs the `spell_script_target` "
            "row of 20261115060000 (in `depends`, on both modes: without it 17163 hit Mau'ari, round 1). Not covered: the U rows (UY4: the yeti's empty AI) and the E row UY6 (Legacki's lines)."],
        timeout=timeout_of(230))


# ---------------------------------------------------------------------------------------------------------------- render
def render(c):
    L = []
    L.append("# GENERATED by test-cases/Winterspring/ws_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Winterspring/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the clicks, the selects, the accepts and the turn-ins where the flow can be played; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc aiinfo`, `.npc info`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    L.append("# Lead faction: %s." % ("Orko, the Horde lead (Horde content), alone" if c.lead == "Orko" else "One, the Alliance lead (neutral or Alliance content), alone"))
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr("n/a"))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-winterspring"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "ws"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Winterspring"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-winterspring/",')
    if c.cid == "ws-artorius":
        L.append('  "modules/mod-miscellaneous/",')
    L.append("]")
    L.append('dungeon = "Winterspring"')
    L.append("depends = [")
    deps = ["core:modules/mod-zone-winterspring/"] + (["core:modules/mod-miscellaneous/"] if c.cid == "ws-artorius" else []) + ["rows:20261114210000", "rows:20261115060000", "rows:20261117000000"] + (["rows:20261115150000"] if c.cid == "ws-artorius" else []) + ["trt:crates/trt/"]
    for d in deps:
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
        L.append("quests_absent = [%s]" % ", ".join(str(q_) for q_ in c.quest))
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
        self.quest, self.lead = quest, lead
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quest, lead, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quest, lead, header, timeout))


def main():
    card_lorax()
    card_rivern()
    card_mauari()
    card_artorius()
    card_yeti()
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
