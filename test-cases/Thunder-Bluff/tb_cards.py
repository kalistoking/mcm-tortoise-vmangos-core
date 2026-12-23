#!/usr/bin/env python
"""The Thunder Bluff test cards: the generator of test-cases/Thunder-Bluff/*/tb-*/card.toml (3 cards: tb-hoofprint, tb-saern, tb-cairne-fight).

Spec: test-cases/Thunder-Bluff/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan, 5.1 the card spec). Each card is one
card for both modes: played on a C++ world (mod-zone-thunder-bluff loaded: i1 / i2 / w2) and on a rows world (the module not loaded: i3 / w1; the rows
update 20261111160000, SHEET 8.2's R1, is applied on all five worlds, so no step carries expect_fail). tb-hoofprint and tb-saern play Orko (Horde, alone); tb-cairne-fight plays
One with the companion Two (Alliance). `python -I tb_cards.py` writes the cards; `--check` writes nothing and exits 1 when a file differs. The helpers up to
the line `# ==== Thunder Bluff pieces` are those of test-cases/Balor/ba_cards.py (which has those of Hillsbrad-Foothills/hb_cards.py); the clock and
quest reads are those of test-cases/Teldrassil/td_cards.py; `gps_probe` is that of test-cases/Blackrock-Spire/bs_cards.py.
"""
import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Thunder-Bluff/tb_cards.py"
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









# ==== Thunder Bluff pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "tb_floor.tsv"), "test-cases/Thunder-Bluff/tb_cards.py", check=CHECK_ONLY)

CAIRNE, SAERN = "Cairne Bloodhoof", "Saern Priderunner"
C_ENTRY, C_GUID = 3057, 26895
S_ENTRY, S_GUID = 8664, 26660
Q_HOOF, Q_PLAIN = 925, 3581
ITEM = 18643
CAIRNE_AT = (-1209.64, -112.698, 163.882)  # Cairne's spawn 26895 (`cre`), o 1.5708, still, respawn 86400 s
SAERN_AT = (-1408.02, -143.932, 159.337)  # Saern's spawn 26660 (`cre`), 201 yd west of Cairne, respawn 250 s
FIGHT_XY = (-1209.64, -108.7)  # 4 yd in front of Cairne
PIN_XY = (-1209.64, -84.2)  # where Two is pinned: 28.5 yd from Cairne (his aggro radius on a level 60 is 23 yd), 24.5 yd behind One's fight spot; the bot may walk 2.6 yd
# on its own after the summon, before the stay (w1-20261115-044304: summoned at -1209.0 -87.2, then at -1210.1 -89.6, 23.1 yd from Cairne, and taken), so the pin keeps 5 yd over the radius
STAND_XY = (-1209.0, -134.5)  # where One steps out to in Pair: the back of Cairne's tent, 21.8 yd south of his spawn, the line of sight to him clear wherever he stands at Two
AWAY_XY = (-1149.64, -108.7)  # 60 yd off the fight spot, for the Clean hop (the Elder Rise has ground there)

CLS_CAIRNE = ("boss_cairne_bloodhoofAI", ["EventAI"])

HOP_FIGHT = FLOOR.go(1, FIGHT_XY[0], FIGHT_XY[1], 163.9, "the fight spot: 4 yd in front of Cairne (o 1.5708) on the Elder Rise, under .gm on")
HOP_PIN = FLOOR.go(1, PIN_XY[0], PIN_XY[1], 161.6, "Two's pin: 28.5 yd from Cairne, 24.5 yd behind the fight spot, on the Elder Rise")
HOP_AWAY = FLOOR.go(1, AWAY_XY[0], AWAY_XY[1], 163.9, "the Clean hop: 60 yd off the fight spot")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-thunder-bluff loaded: Cairne's combat AI, his hoofprint gossip and Saern's "
    "gossip) and on a rows world (rows run: i3 / w1, the module not loaded: Cairne is an AggressorAI with no spell and no hoofprint option, Saern a "
    "ReactorAI with the core's default dialog, until the rows updates 20261111160000 and 20261116140000, SHEET 8.2 R1, which are applied on all five worlds, so a rows world now runs the rows: Cairne is an EventAI that fights by precise timers (3057, events 305701-305706) and gives the hoofprint by menu 3057001, Saern answers by menu 3057010). The world picks the mode; the card neither cleans nor "
    "switches it, and the Setup records Cairne's AI class as the world proof (W2: `.npc aiinfo`, boss_cairne_bloodhoofAI on C++, EventAI on rows). "
    "Quote keys: tb = modules/mod-zone-thunder-bluff/src/thunder_bluff.cpp, ldr = src/mod_zone_thunder_bluff_loader.cpp, w0510 = "
    "sql/database_updates/world/20260510092659_world.sql, w0507 = sql/database_updates/world/20260507165648_world.sql, cre = sql/base/tw_world_creature.sql, "
    "fac = sql/base/tw_world_faction_template.sql; the lines are those of the SHEET. "
    "Setup is the shortest legal way to the subject: god mode, one hop to the subject (two in tb-saern, and the fight's staging of Two, each with a "
    "`setup_reason`), the same-level premise, the AI read and the quest premises. GM is used only for the hops, the reads, the AoE clear and the "
    "FALLBACK quest moves; every dialog read is made with GM off, because a GM skips the gossip conditions (`Player.cpp:14045-14235`), and every wire "
    "window starts at least 2 s after `.gm off`: a GM in GM mode is sent what a player is not and the client drops it only at the next visibility pass "
    "(`GameObject.cpp:1278-1284`). A quest's server state is read by `.quest status <id>` (\"Quest ID: N - [COMPLETE]\", `Commands.cpp:4276`); never "
    "`.quest complete` as a premise: it leaves spell-cast counters at 0. The exact texts of the client's gossip window, the option's title and the "
    "combat-log speaker strings are unverified until a first run records them (SHEET lab point 2); the judged reads are the dialog kind, the option and "
    "quest counts, `.quest status`, the bag scan for item 18643 (benilla has no GetItemCount) and the wire `spell <id> by <entry>` records. A chat "
    "forbid carries a `.gps` reply inside its window, so an empty log cannot pass as green. Do not run between 02:00 and 03:00: event 152 makes "
    "map-0 console errors. `depends` holds the rows updates 20261111160000 (SHEET 8.2's R1) and 20261116140000 (the precise timers), applied on all five worlds.")
SETUP_WHY = "the fixed cost of a run: one hop to the subject (no game_tele names the place), god mode, the premises and the AI read"
TRASH_WHY_HORDE = ("Thunder Bluff is the Horde's own city (the guards are faction 105, friendly to a Horde seat) and the seat is level 60: nothing hostile "
                   "stands within the reach of the subject (SHEET 4, 1.2); nothing is swept")
TRASH_WHY_FIGHT = ("the five Honor Guards 3083 (faction 105, hostile to the Alliance, 6.5-25 yd round Cairne) would join the fight on sight: the Setup kills "
                   "them by `.aoedamage 7000 30` under .gm on, from the fight spot, with their five deaths read in the combat log (SHEET 5.1); the same "
                   "AoE also reaches the two Bluffwatchers 3084 inside its 30 yd (24704 and 24687, 28.8 and 28.9 yd off the fight spot); the other two "
                   "(24692, 24701) stand 37 yd off the fight spot and 30-32 yd off Two's pin, outside their sight, and come by Cairne's guard call when he is "
                   "pulled (with the Bluffwatchers he summons): they fight beside him and are not judged (CA12)")

LUA_TB = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') trtW:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtW:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end return 'watch' end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount)
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    # the dialog as the client has it: which frame, the option count and the active-quest count of a gossip window, whether the window's text holds a string
    "function trtdlg() if GossipFrame and GossipFrame:IsVisible() then return 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then return 'quest' end return 'none' end "
    "function trtopen() return trtdlg() ~= 'none' end "
    "function trtnopt() local t = { GetGossipOptions() } return math.floor(table.getn(t) / 2) end "
    # benilla's GetGossipActiveQuests gives two values per quest (title, level) and it has no GetNumGossipActiveQuests
    "function trtnact() local t = { GetGossipActiveQuests() } return math.floor(table.getn(t) / 2) end "
    "function trttxt(x) if x == '' then return '-' end if GossipFrame and GossipFrame:IsVisible() and "
    "string.find(tostring(GetGossipText()), x, 1, true) then return 'ok' end return 'no' end "
    "function trtread(x) local d = trtdlg() local o, a = 0, 0 if d == 'gossip' then o = trtnopt() a = trtnact() end "
    "return 'tb dlg=' .. d .. ' opts=' .. o .. ' act=' .. a .. ' txt=' .. trttxt(x) .. ' o1=' .. tostring((GetGossipOptions())) end "
    "function trtclose() local r = 'none' if GossipFrame and GossipFrame:IsVisible() then CloseGossip() r = 'gossip' end "
    "if QuestFrame and QuestFrame:IsVisible() then CloseQuest() r = 'quest' end return 'tb closed ' .. r end "
    # Cairne as the client has him: his health against the maximum, and whether he is in combat
    "function trthp() if UnitName('target') ~= 'Cairne Bloodhoof' then return 'tb hp=wrong ' .. tostring(UnitName('target')) end "
    "if UnitIsDead('target') then return 'tb hp=dead' end local h, m = UnitHealth('target'), UnitHealthMax('target') "
    "return 'tb hp=' .. ((m > 0 and h >= m) and 'full' or ('low ' .. h .. '/' .. m)) .. ' combat=' .. (UnitAffectingCombat('target') and 'yes' or 'no') end "
    # Two's party unit by name
    "function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
    "return 'tb helpers'")

GM_OFF = [say(".gm off", "the player is a player again: the dialogs, the pull and the fight are a player's"), w(1),
          say(".gm visible on", "the player is visible first: a unit sees him as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names the player: `.quest add` / `.quest remove` / `.quest status` / `.additem` / `.gps` take the server's selection, himself")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")
OPEN = ("local g = GossipFrame and GossipFrame:IsVisible() local q = QuestFrame and QuestFrame:IsVisible() "
        "return (g or q) and true or false")
SWING = lua("AttackTarget() return 'swing'", "the swing: AttackTarget() (the melee hold alone starts none)")
MELEE_ON = A({"melee": True}, "the player holds melee on him")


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


def here(tag, at, near, why):
    """The player's own place after a hop: the GM `.gps` reads the selection, so he selects himself first."""
    x, y, z = at
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the player's own place: the GM `.gps` reads the selection, himself"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the player's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'tb %s noread' end local dz = math.abs(trtGZ - (%.5f)) "
                "local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.3f)) ^ 2) local t = 'dz=' .. string.format('%%.1f', dz) .. ' d=' .. string.format('%%.1f', d) "
                "if dz < 3 and d <= %d then return 'tb %s ok ' .. t end return 'tb %s off ' .. t" % (tag, z, x, y, near, tag, tag), why),
            w(1), mark(tag + "e")]


def here_check(tag, text):
    return E("tb %s ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=text)


def aiinfo_read():
    """W2: `.npc aiinfo` on the selected Cairne, the class the premise of every C++ / rows expectation."""
    return [mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of the selected Cairne, the world proof"),
            wait_for("chat", "AIName: ", 20, after="ai"), w(0.5), mark("aie")]


def aiinfo_checks():
    cls = CLS_CAIRNE
    return [E(cls[0], "chat", any_=cls[1], after="ai", before="aie", mn=1, premise=True,
              quote="W2: Cairne answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `tb:131-134`, `CreatureAISelector.cpp:44-46`) or %s (the rows "
                    "world: `ai_name` 'EventAI' on creature_template 3057, set by update 20261116140000, `CreatureAISelector.cpp:37-106`); neither, and the world cannot be judged" % (cls[0], cls[1][0])),
            E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def hop(guid, name, why):
    return [say(".go creature %d" % guid, "FALLBACK, setup: the hop to %s (%s)" % (name, why)), w(8)]


def click_read(tag, guid, pat, what):
    """The player's click, the wait for a dialog (at most 2 s), then the read of the dialog."""
    return [mark(tag), click(guid, "the player's click on %s" % what),
            until(OPEN, every=0.5, mx=4, c="a dialog opens within 2 s of the click"),
            lua("return trtread('%s')" % pat, "the dialog as the client has it: kind, option count, active-quest count, the text read (unverified)"),
            w(1), mark(tag + "e")]


def close_dialog():
    return [lua("return trtclose()", "the player closes the dialog (no turn-in)"), w(0.5)]


def dlg_check(tag, kinds, quote, opts=None, act=None, txt=False, extra=None):
    """One dialog read's checks: the kind (`kinds` = the accepted ones), then the counts / the text."""
    first = kinds[0]
    out = [E("tb dlg=%s" % first, "lua", any_=["tb dlg=%s" % k for k in kinds[1:]] or None, after=tag, before=tag + "e", mn=1, quote=quote)]
    if opts is not None:
        out.append(E("opts=%d" % opts, "lua", after=tag, before=tag + "e", mn=1, quote=extra["opts"]))
    if act is not None:
        out.append(E("act=%d" % act, "lua", after=tag, before=tag + "e", mn=1, quote=extra["act"]))
    if txt:
        out.append(E("txt=ok", "lua", after=tag, before=tag + "e", mn=1, quote=extra["txt"]))
    return out


# ---------------------------------------------------------------------------------------------------------------- tb-hoofprint
def card_hoofprint():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TB, "the card's Lua helpers: the dialog read, the bag scan, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += hop(C_GUID, "Cairne on the Elder Rise", "no game_tele names the place; `.go creature` stands Orko at him: friendly ground, nothing hostile to a Horde seat")
    acts += here("sp", CAIRNE_AT, 15, "the place read after the hop: Orko on Cairne's level, within reach")
    acts += pick_unit(CAIRNE) + aiinfo_read()
    acts += status_read("q0", Q_HOOF, "HO2's premise: 925 is not in the log")
    acts += lread("i0", "return 'tb item=' .. trtcount(%d)" % ITEM, "HO4's premise: the bags hold no Cairne's Hoofprint")
    acts += [lua("if trtcount(%d) > 0 then SendChatMessage('.additem %d -1', 'SAY') return 'tb item cleared' end return 'tb item none'" % (ITEM, ITEM),
                 "FALLBACK, setup: a hoofprint left by an earlier run goes (the selection is the player himself)"), w(1.5)]
    acts += lread("i1", "return 'tb item=' .. trtcount(%d)" % ITEM, "the premise read again after the fallback")
    acts += [NO_TARGET, w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [here_check("sp", "same-level: the hop put Orko on Cairne's level (|dz| < 3 yd) within 15 yd (2D) of his spawn (`.go creature`, `cre`); otherwise cannot judge")]
    chk += aiinfo_checks()
    chk += status_check("q0", Q_HOOF, "NONE", "HO2's premise: 925 is not in the quest log, the server holds it as NONE (`Commands.cpp:4276`); otherwise an earlier run's quest is there and the card cannot be judged", premise=True)
    chk += [E("tb item=0", "lua", after="i1", before="i1e", mn=1, premise=True,
              quote="HO4's premise: no Cairne's Hoofprint 18643 is in the bags before the card; otherwise the item's arrival cannot be told from an old one"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, one hop to Cairne, Cairne's AI class read (W2), 925 and the item absent", acts, chk, control=True)

    # Without: the click with no 925 in the log.
    acts = click_read("k", C_GUID, "", "Cairne (GM off)") + close_dialog()
    chk = dlg_check("k", ["gossip", "quest"],
                    "HO1: a click on Cairne opens a dialog within 2 s (`tb:141-144`, a gossip window with text 7013 and his quests on C++; on a rows world today the quest list "
                    "may open instead when Orko has a quest at him, `Player.cpp:14248-14254`, D4: either is accepted, the dialog kind is recorded)",
                    opts=0, extra={"opts": "HO2: with 925 not in the log there is no hoofprint option (`tb:138`): no gossip option in the window (on a rows world today none at all)"})
    s_without = Step("Without", "Orko clicks Cairne with no 925 in the log: a dialog, and no hoofprint option (HO1, HO2)", acts, chk)

    # Add: 925 by FALLBACK.
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest add %d" % Q_HOOF, "FALLBACK, setup of the step: 925 by GM (the orphan, the event and 915 before it are not the module's)"), w(1.5)]
    acts += status_read("qa", Q_HOOF, "925 as the server holds it after the add (INCOMPLETE)")
    acts += list(GM_OFF)
    chk = status_check("qa", Q_HOOF, "INCOMPLETE", "premise: the server holds 925 as INCOMPLETE after the add (`.quest add`, `Commands.cpp:4110-4156`; the state the module's `tb:138` asks); otherwise cannot judge", premise=True)
    s_add = Step("Add", "925 is put in the log by FALLBACK and read back as INCOMPLETE (premise)", acts, chk)

    # Hoofprint: the option, the select, the cast, the item, COMPLETE, text 7014.
    acts = click_read("k2", C_GUID, "a young ward", "Cairne with 925 incomplete")
    acts += [lua("trtS = GetTime() return 'tb clock'", "the clock of the select, for the step's hold to s+5"),
             mark("s"), lua("if trtnopt() > 0 then SelectGossipOption(1) return 'tb select' end return 'tb select none'",
                            "the player picks the hoofprint option (the select hook, `tb:151-153`); with no option in the window (a rows world before R1) nothing is selected"),
             until("return string.find(tostring(GetGossipText()), 'young warrior to be', 1, true) ~= nil", every=0.25, mx=6,
                   c="up to 1.5 s for text 7014 to reach the window (HO5)"),
             lua("return 'tb text=' .. trttxt('young warrior to be')", "HO5: the gossip window's text after the select (unverified string)"), w(0.3),
             lua("return trtclose()", "the player closes the window"), w(0.2)]
    acts += [SELF, w(0.3), mark("qs"), say(".quest status %d" % Q_HOOF, "FALLBACK, a GM read: 925 after the select (COMPLETE)"),
             until("return trtcount(%d) >= 1" % ITEM, every=0.5, mx=4, c="up to 2 s for the hoofprint to reach the bags (s+3 at the latest)"),
             mark("ri"), lua("return 'tb item=' .. trtcount(%d)" % ITEM, "HO4: Cairne's Hoofprint in the bags"), w(1), mark("rie"), mark("qse"),
             NO_TARGET, hold_until("trtS", 5), w(0.5)]
    chk = dlg_check("k2", ["gossip"], "HO1 / HO3: with 925 incomplete a click on Cairne opens his gossip window (`tb:138-144`)", opts=1,
                    extra={"opts": "HO3: the hoofprint option is there, exactly one (`tb:138-139`, \"I know this is rather silly but a young ward who is a bit shy would like "
                                   "your hoofprint.\", the client's option text is recorded, not judged); D5: on rows today none (R1: option 0 of menu 3057001 under condition 3057001)"})
    chk += [E("spell 23123 by player", "wire", after="s", within=2, mn=1,
              quote="HO4: the select makes the player cast 23123 on himself (`tb:153`, `CastSpell(pPlayer, 23123, true)`): wire `spell 23123 by player` in s..s+2; D5, D10: on rows "
                    "nothing until R1 (`gossip_scripts` 3057001, CAST_SPELL with the swap flag)"),
            E("tb item=1", "lua", after="ri", before="rie", mn=1,
              quote="HO4: Cairne's Hoofprint 18643 is in the bags by s+3 (`SPELL_EFFECT_CREATE_ITEM`, `st:17926`); D5"),
            E("Quest ID: %d - [COMPLETE]" % Q_HOOF, "chat", after="s", within=4, mn=1,
              quote="HO4: and 925 turns COMPLETE (the item is the objective, `w0507:1878`): `.quest status 925` says \"[COMPLETE]\" in s+1..s+4; D5"),
            E("tb text=ok", "lua", after="s", within=2, mn=1,
              quote="HO5: after the select the window shows text 7014, \"Ah, a young warrior to be no doubt!\" (`tb:154`, `nt:54`): the window's text holds \"young warrior to be\" "
                    "in s..s+2 (the string is unverified until a first run); D5, D12")]
    s_hoof = Step("Hoofprint", "Orko picks the hoofprint option: the cast, the item, 925 complete, text 7014 (HO3, HO4, HO5)", acts, chk, timeout=120)

    # After: the second click, 5 s after the select.
    acts = status_read("qb", Q_HOOF, "HO6's premise: 925 is COMPLETE before the second click")
    acts += click_read("k3", C_GUID, "", "Cairne with 925 complete") + close_dialog()
    chk = status_check("qb", Q_HOOF, "COMPLETE", "HO6's premise: the server holds 925 as COMPLETE before the click (`Commands.cpp:4276`); otherwise the option's absence "
                                                 "says nothing of the complete branch and the step cannot be judged (a rows world before R1: 925 stays INCOMPLETE)", premise=True)
    chk += dlg_check("k3", ["gossip", "quest"],
                    "HO6: a fresh click on Cairne at s+5 opens a dialog (`tb:141-144`; on a rows world today the same dialog as before)",
                    opts=0, extra={"opts": "HO6: with 925 complete the option is gone (`tb:138`: the status is no longer INCOMPLETE): no gossip option in the window"})
    s_after = Step("After", "Orko clicks Cairne again with 925 complete: the option is gone (HO6)", acts, chk)

    # Clean.
    acts = [say(".gm on"), w(1), SELF, w(0.5),
            say(".quest remove %d" % Q_HOOF, "FALLBACK, cleanup: 925 goes, so the next run starts from none"), w(1.5),
            say(".additem %d -1" % ITEM, "FALLBACK, cleanup: the hoofprint goes"), w(1.5)]
    acts += status_read("qc", Q_HOOF, "the cleanup's read: 925 is gone") + lread("ic", "return 'tb item=' .. trtcount(%d)" % ITEM, "the cleanup's read: the bags hold no hoofprint")
    acts += list(GM_OFF)
    chk = status_check("qc", Q_HOOF, "NONE", "cleanup: 925 is gone for the next run (not a verdict)", premise=True)
    chk.append(E("tb item=0", "lua", after="ic", before="ice", mn=1, premise=True, quote="cleanup: the hoofprint is gone for the next run (not a verdict)"))
    s_clean = Step("Clean", "Cleanup (not judged): 925 and the hoofprint are removed so a rerun starts from none", acts, chk)

    steps = finish(setup, [s_without, s_add, s_hoof, s_after, s_clean])
    add("tb-hoofprint", "Hoofprint", "Thunder Bluff: Orko asks Cairne Bloodhoof for his hoofprint: the option, the cast, the item, quest 925 complete (W2, HO1-HO6)",
        steps, 70, SETUP_WHY, TRASH_WHY_HORDE, {}, Q_HOOF, "Orko", ["Orko"], False, [
            "Measures W2, HO1-HO6 (SHEET 5: Setup, Without, Add, Hoofprint, After, Clean; Cairne 26895, the quest 925, the item 18643). Lead faction: Orko, the level 60 Orc "
            "Warrior, Horde, alone, no bots (a Horde lead plays alone), because 925 is a Horde quest (RequiredRaces 434) and Cairne, faction 104, talks to the Horde "
            "alone; Rogo would do the same, Orko is the default Horde lead. 925 comes by FALLBACK `.quest add` (the orphan, the event and 915 are not the module's). The "
            "clicks, the select and the closes are a player's, GM off; the reads are GM's. Every window hangs on a mark set by the act (k, s) and ends inside its step. "
            "KNOWN FAILS: none declared. The rows update 20261111160000 (R1, SHEET 8.2: `npc_flags` 3, menu 3057001, `gossip_scripts` 3057001) is applied "
            "on every world, so every step is expected green on both modes (the dialog kind is accepted either way, D4); After keeps its premise (925 COMPLETE). "
            "Not covered: the E and U rows (SHEET 3): a second hoofprint round (HO7), an unknown action (HO8), 925's orphan "
            "chain (HO9)."])


# ---------------------------------------------------------------------------------------------------------------- tb-saern
def card_saern():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TB, "the card's Lua helpers: the dialog read, the quest-count read, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)]
    acts += hop(C_GUID, "Cairne, for the world proof (W2)", "Saern's class is the same on both worlds (`ReactorAI`, no GetAI, `tb:186-189`), so the proof is Cairne's")
    acts += pick_unit(CAIRNE) + aiinfo_read() + [NO_TARGET, w(0.5)]
    acts += hop(S_GUID, "Saern Priderunner, 201 yd west of Cairne", "the second hop of the Setup: the subject")
    acts += here("sp", SAERN_AT, 15, "the place read after the hop: Orko on Saern's level, within reach")
    acts += status_read("q0", Q_PLAIN, "SA1's premise: 3581 is not in the log and not rewarded")
    acts += list(GM_OFF) + [w(2), mark("su")]
    chk = aiinfo_checks()
    chk += [here_check("sp", "same-level: the second hop put Orko on Saern's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 26660 (`.go creature`, `cre`); otherwise cannot judge")]
    chk += status_check("q0", Q_PLAIN, "NONE", "SA1's premise: 3581 is not in the quest log, the server holds it as NONE (`Commands.cpp:4276`); otherwise cannot judge", premise=True, rewarded="No")
    chk.append(FERR("s0", "a console error while the Setup plays"))
    setup = Step("Setup", "Setup: god mode, a hop to Cairne (W2) and one to Saern, 3581 not taken and not rewarded", acts, chk, control=True)

    # None: the click with 3581 not taken (module defect 2).
    # recorded only: the dialog read lands in the Lua log, no clause judges it (module defect 2 is a note, SHEET 8.2, D6)
    acts = click_read("k", S_GUID, "I sense no Blessing", "Saern (GM off), 3581 not taken") + close_dialog()
    chk = []
    s_none = Step("None", "Orko clicks Saern with 3581 not taken: the dialog (silent on C++ today, the default text on rows) is recorded, not judged (SA1)", acts, chk)

    # Complete: 3581 by FALLBACK, COMPLETE at once, then 90151 and the quest in the list.
    acts = [say(".gm on"), w(1), SELF, w(0.5), lua("trtQ = GetTime() return 'tb clock'", "the clock of the add, for the Lapse step"),
            mark("q"), say(".quest add %d" % Q_PLAIN, "FALLBACK, setup of the step: 3581 by GM (an Orc cannot take it from Jorn, Tauren only; `CanAddQuest` skips race, `Player.cpp:14668-14711`)"),
            w(1), say(".quest status %d" % Q_PLAIN, "FALLBACK, a GM read: 3581 right after the add (COMPLETE: no objective)"), w(1.5), mark("qe"), NO_TARGET, w(0.5)]
    acts += list(GM_OFF)
    acts += click_read("k2", S_GUID, "Imagine yourself racing", "Saern with 3581 complete") + close_dialog()
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_PLAIN, "chat", after="q", within=2, mn=1,
             quote="SA2: 3581 has no objective, so it is COMPLETE as soon as it is in the log (`QuestHandler.cpp:189-190`, `Commands.cpp:4110-4156`): `.quest status 3581` says "
                   "\"[COMPLETE]\" in q..q+2 after `.quest add`")]
    chk += dlg_check("k2", ["gossip"], "SA3: with 3581 complete a click on Saern opens his gossip window (`tb:165-169`: the quest menu and text 90151); D7: on rows today the reward window "
                                       "opens at once (one quest, no GOSSIP flag, `Player.cpp:14248-14254`, `:14523`), R1 matches the C++", act=1, txt=True,
                     extra={"act": "SA3: and 3581 is in his list as an active quest, exactly one (`PrepareQuestMenu`); D7",
                            "txt": "SA3: the window's text holds \"Imagine yourself racing\" (text 90151, `nt:54`; unverified string); D7"})
    s_complete = Step("Complete", "3581 is put in the log by FALLBACK: complete at once; Saern shows text 90151 and the quest (SA2, SA3)", acts, chk)

    # Lapse: 390 s after the add, 3581 fails although complete (real time).
    acts = [mark("c0"), lua("return 'tb clock=' .. (trtQ and 'ok' or 'none')", "the clock of the add is still set (set in the Complete step)"), w(1),
            mark("c0e"), SELF, w(0.5),
            hold_until("trtQ", 378, every=1, mx_extra=60), mark("r1"),
            say(".quest status %d" % Q_PLAIN, "FALLBACK, a GM read at q+380: 3581 has not failed early (COMPLETE)"), w(2), mark("r1e"),
            hold_until("trtQ", 392, every=1, mx_extra=60), mark("f"),
            say(".quest status %d" % Q_PLAIN, "FALLBACK, a GM read at q+393: 3581 has failed (FAILED, although it was complete)"), w(2), mark("fe"), NO_TARGET, w(0.5)]
    chk = [E("tb clock=ok", "lua", after="c0", before="c0e", mn=1, premise=True,
             quote="the clock of the add (q, the Complete step) is set; otherwise the 390 s cannot be counted and the step cannot be judged"),
           E("Quest ID: %d - [COMPLETE]" % Q_PLAIN, "chat", after="r1", before="r1e", mn=1,
             quote="SA4: at q+380 3581 is still COMPLETE (`LimitTime` 390, `w0507:2931`): the quest has not failed early; the real-time wait is DECISIONS 4"),
           E("Quest ID: %d - [FAILED]" % Q_PLAIN, "chat", after="f", before="fe", mn=1,
             quote="SA4: at q+393 3581 is FAILED although it was COMPLETE (`Player.cpp:1691-1712`, SpecialFlags 0: a timed quest fails at 0 unless it has the EXPLORATION_OR_EVENT flag); "
                   "the window is the clock's q+380 / q+393 from the add (lab point 8: widen it if a world reads earlier or later)")]
    s_lapse = Step("Lapse", "Orko waits out the quest's 390 s: still complete at q+380, failed at q+393 (SA4)", acts, chk, timeout=520)

    # Failed: the click with 3581 failed.
    acts = [w(1)] + click_read("k3", S_GUID, "I sense no Blessing", "Saern with 3581 failed") + close_dialog()
    chk = [E("Quest ID: %d - [FAILED]" % Q_PLAIN, "chat", after="f", before="fe", mn=1, premise=True,
             quote="the server holds 3581 as FAILED before the click (the Lapse step's `.quest status`); otherwise the failed branch cannot be judged")]
    chk += dlg_check("k3", ["gossip"], "SA5: with 3581 failed a click on Saern opens a gossip window (`tb:170-171`: text 90150, `SEND_GOSSIP_MENU(90150)`); D7: on rows today the default text, R1 "
                                       "matches (QUEST_NONE is true for FAILED)", act=0, txt=True,
                     extra={"act": "SA5: and no quest is listed (`PrepareQuestMenu` lists no FAILED quest, `Player.cpp:14452-14521`): no active quest in the window",
                            "txt": "SA5: the window's text holds \"I sense no Blessing\" (text 90150; unverified string); D7"})
    s_failed = Step("Failed", "Orko clicks Saern with 3581 failed: text 90150 and no quest (SA5)", acts, chk)

    # Clean.
    acts = [say(".gm on"), w(1), SELF, w(0.5), say(".quest remove %d" % Q_PLAIN, "FALLBACK, cleanup: 3581 goes, so the next run starts from none"), w(1.5)]
    acts += status_read("qc", Q_PLAIN, "the cleanup's read: 3581 is gone") + list(GM_OFF)
    chk = status_check("qc", Q_PLAIN, "NONE", "cleanup: 3581 is gone for the next run (not a verdict)", premise=True)
    s_clean = Step("Clean", "Cleanup (not judged): 3581 is removed so a rerun starts from none", acts, chk)

    steps = finish(setup, [s_none, s_complete, s_lapse, s_failed, s_clean])
    add("tb-saern", "Saern-Priderunner", "Thunder Bluff: Saern Priderunner's dialogs for quest 3581 not taken, complete and failed (W2, SA1-SA5)",
        steps, 450, "the fixed cost of a run: god mode, two hops (Cairne for the world proof W2, Saern's class being the same on both worlds, then Saern), the premises and the AI read",
        TRASH_WHY_HORDE, {}, Q_PLAIN, "Orko", ["Orko"], False, [
            "Measures W2 (Cairne's class), SA1-SA5 (SHEET 5: Setup, None, Complete, Lapse, Failed, Clean; Saern 26660, Cairne 26895, the quest 3581). Lead faction: Orko, the level 60 "
            "Orc Warrior, Horde, alone, no bots, because Saern is a Thunder Bluff NPC (faction 104, friendly only to the Horde) and his hook reads a Horde-side quest; no seat is a "
            "Tauren, so 3581 comes by FALLBACK `.quest add` (the hook reads the status alone, `tb:165`, `tb:170`). Real time: the card waits out the quest's 390 s (DECISIONS 4: one card, "
            "about 7.5 min); the Lapse windows hang on the clock of the add (q, a Lua stamp set in the Complete step) and on marks set inside the step (r1 at q+380, f at q+393). "
            "The clicks and the closes are a player's, GM off; nothing is turned in (SA6, SA7). RECORDED ONLY: None (SA1). With 3581 not taken Saern's click opens nothing "
            "on C++ today (module defect 2, SHEET 8.2, D6: `tb:163-173` falls through and returns true) and the core's default text on rows; the click and the dialog read "
            "are recorded in the Lua log and no clause judges them (a module defect is a note, not a declared fail); SA1 becomes a judged clause when module defect 2 is "
            "fixed. C++ worlds: every judged step is expected green. KNOWN FAILS: none declared. The rows update 20261111160000 (R1, SHEET 8.2: "
            "`npc_flags` 3, menu 3057010, conditions 3057002 / 3057003) is applied on every world, so every judged step is expected green on both modes; Lapse is the core's. "
            "Not covered: the E and U rows (SHEET 3): the rewarded branch (SA6), the turn-in and the skill (SA7), the dead define (SA8), "
            "Saern's AI (SA9)."])


# ---------------------------------------------------------------------------------------------------------------- tb-cairne-fight
def att(entry):
    return "attack start by %d on " % entry


ATT_ANY = att(C_ENTRY)
ATT = ATT_ANY + "player ["  # on One alone: the wire names another player `player-<guid>`
ATT_TWO = ATT_ANY + "player-"
SP = "spell %d by %d"  # a wire spell record
START = "start %%d by %d" % C_ENTRY  # a wire cast start (SMSG_SPELL_START): the moment the timer cast it


def sp(spell):
    return SP % (spell, C_ENTRY)


def T(text, p0, span, quote, since="g", mn=1, **kw):
    """A timed line: the window starts p0 s after the first `attack start by 3057` (the wire line) and lasts `span` s."""
    return E(text, after=since, anchor=ATT, plus=p0, within=span, mn=mn, quote=quote, **kw)


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there (its reply lands in chat), so the silence is read."""
    return [mark(mk), say(".gps", "FALLBACK, a GM read: puts a chat line inside the window, so a silent log is read and not a dead one"),
            wait_for("chat", "X: ", 20, after=mk), w(0.5)]


def card_fight():
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_TB, "the card's Lua helpers: the dialog read, Cairne's health read, Two's party unit, the `.gps` parse"),
            lua("return trtwatch()", "the `.gps` parse is armed"), say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            mark("ts"), say(".bot stay Two", "FALLBACK, setup: Two holds where he stands (a grouped bot follows its master's `.go xyz`: the stay is given before the first hop)"),
            wait_for("chat", "will stay.", 5, after="ts"), w(0.5)]
    acts += [say(HOP_FIGHT, "FALLBACK, setup: the hop to the fight spot 4 yd in front of Cairne, GM on (his pull is not yet possible)"), w(8)]
    acts += here("sp", CAIRNE_AT, 15, "the place read after the hop: One on Cairne's level, within reach (2D to his spawn)")
    acts += pick_unit(CAIRNE) + aiinfo_read()
    acts += [mark("cl"), say(".aoedamage 7000 30", "FALLBACK, the trash: the five Honor Guards (6714 hp, at most 25 yd from Cairne) die; Cairne takes 7000 of 999300 and cannot fight a GM"),
             w(3), mark("cle"), w(7)]
    acts += lread("hp", "return trthp()", "the premise: Cairne's health is full after his evade (10 s after the clear)")
    acts += [NO_TARGET, w(0.5),
             say(HOP_PIN, "FALLBACK, setup: Two's pin: One hops 28.5 yd from Cairne, outside his 23 yd aggro radius on a level 60"), w(4),
             mark("sm"), say(".summon Two", "FALLBACK, setup: a bot cannot walk in behind One: Two is summoned to the pin"), w(4),
             until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=1, mx=15, c="the wait for Two beside the player (the summon)"),
             lua("local u = trttwo() return 'tb roster two=' .. tostring(u) .. ' near=' .. ((u and CheckInteractDistance(u, 4)) and 'yes' or 'no')", "Two is in the party and within 30 yd"),
             w(0.5), mark("sme"),
             lua("local u = trttwo() if u then TargetUnit(u) end return 'tb two picked=' .. tostring(u ~= nil)", "Two is selected for the GM command"), w(1),
             mark("tg"), say(".god on", "FALLBACK, setup: god mode for Two too (`.god` takes the selected player, `Commands.cpp:14372-14394`): a Charge and a War Stomp land on him"),
             wait_for("chat", "Mode GOD : [ON]", 5, after="tg"), w(0.5), mark("tge"), NO_TARGET, w(0.5),
             mark("ts2"), say(".bot stay Two", "FALLBACK, setup: Two is pinned where he stands (28.5 yd from Cairne)"),
             wait_for("chat", "will stay.", 5, after="ts2"), w(0.5),
             say(HOP_FIGHT, "FALLBACK, setup: One goes back to the fight spot; Two stays at the pin"), w(5),
             lua("TargetUnit('player') return 'self'", "the player selects himself"), w(0.5)]
    acts += [pick(CAIRNE, every=0.5, mx=16), w(0.5)] + lread("hf", "return trthp()", "Cairne is out of combat right before the pull: nobody pulled him in the Setup")
    acts += [lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's"), w(0.5), mark("su")]
    chk = [here_check("sp", "same-level: the hop put One on Cairne's level (|dz| < 3 yd) within 15 yd (2D) of his spawn 26895 (`.go xyz`, `cre`); otherwise cannot judge")]
    chk += aiinfo_checks()
    chk += [E("will stay.", "chat", after="ts", before="ts2", mn=1, premise=True, quote="Two took the stay order before the first hop; otherwise he follows One's hop and meets the Honor Guards, and cannot judge"),
            E("Honor Guard dies", "combat", any_=["Honor Guard is slain"], after="cl", within=2, mn=5, premise=True,
              quote="the clear: five Honor Guard deaths in the combat log within 2 s of the AoE (SHEET lab point 3; the string \"<name> dies.\" is the 1.12 client's); otherwise one stands "
                    "and joins the fight, and the card cannot be judged"),
            E("tb hp=full", "lua", after="hp", before="hpe", mn=1, premise=True,
              quote="Cairne's health is full 10 s after the clear (the AoE took 7000 of 999300 and he evaded: he cannot fight a GM); otherwise the timers start from a wounded boss and the card cannot be judged"),
            E("near=yes", "lua", after="sm", before="sme", mn=1, premise=True, quote="Two stands within 30 yd of One after the summon (both at the pin); otherwise cannot judge"),
            E("Mode GOD : [ON]", "chat", after="tg", before="tge", mn=1, premise=True,
              quote="the god mode reply came for the selected Two (`Commands.cpp:14389`); otherwise Two may die under the Charge and the War Stomp and cannot judge"),
            E("will stay.", "chat", after="ts2", before="su", mn=1, premise=True, quote="Two took the stay order at the pin; otherwise he follows One to Cairne and cannot judge"),
            F(ATT_TWO, "wire", after="sm", before="su", premise=True,
              quote="Cairne does not take Two before the pull: no `attack start by 3057 on player-<Two>` from the summon to the Setup's end (the pin is 28.5 yd off, his radius 23 yd: "
                    "`Creature.cpp:2070-2117`, detection 20 + 3 levels, a 3D centre distance, `ScriptedAI.cpp:29`); otherwise the pin is wrong and cannot judge"),
            E("combat=no", "lua", after="hf", before="hfe", mn=1, premise=True,
              quote="Cairne is out of combat right before the pull (his health and combat state as the client has them); otherwise a timer may already run and cannot judge"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the fight spot in front of Cairne, his AI class (W2), the Honor Guards killed, Two pinned 28.5 yd from Cairne", acts, chk, control=True, timeout=150)

    # Alone: only One goes in; CA1-CA5.
    acts = [mark("g"), say(".gm off", "the player is a player again: the pull is his own"), w(1), say(".gm visible on", "the player is visible first"), w(1)]
    acts += [pick(CAIRNE, every=0.5, mx=16), w(0.5), A({"face": "target"}, "a player faces the unit he fights"), MELEE_ON, SWING,
             wait_for("wire", ATT, 12, after="g"), mark("a"), lua("trtA = GetTime() return 'tb stamp'", "the clock of the fight")]
    for t in (6, 12, 18, 24):
        acts += [hold_until("trtA", t), SWING]
    acts += [hold_until("trtA", 26), mark("lt"), say(".list threat", "FALLBACK, a GM read: Cairne's threat list at a+26 (the selection is Cairne), Two must not be on it"),
             w(1.5), mark("lte"), hold_until("trtA", 30), mark("ae")]
    chk = [E(ATT, "wire", after="g", within=4, mn=1, quote="CA1: Cairne aggroes the Alliance player in his 23 yd by sight once the GM is off and starts to attack him (`ScriptedAI.cpp:27-45` sight aggro, `tb:119`; "
                                                          "EventAI's sight aggro on rows, `CreatureEventAI.cpp:736-748`): wire `attack start by 3057 on player [` (One, not `player-<Two>`) in g..g+4 after `.gm off` (the window "
                                                          "carries the 2 s the GM mode's visibility pass needs)"),
           E("Player One (", "chat", after="lt", before="lte", mn=1, premise=True,
             quote="the threat read came: One is on Cairne's list at a+26 (`.list threat`, `Commands.cpp:1381-1398`, \"<threat> - Player One (Guid: N)\"); otherwise cannot judge"),
           F("Player Two (", "chat", after="lt", before="lte", premise=True,
             quote="and Two is not (a bot's assist under the stay or a shout on One in combat, `Spell.cpp:1866` `threatAssist`, would put him there): with a second attacker "
                   "on the list CA5's no-Charge and the timers are not the one-attacker case, and the step cannot be judged"),
           T("Cairne Bloodhoof hits you", 0, 12, "CA1: and he melees One: three of his hits in the combat log in a..a+12 (`tb:119`; the speaker string and the verb are unverified until a first run)", mn=3, log="combat",
             any_=["Cairne Bloodhoof crits you"]),
           T(sp(22916), 4, 3, "CA2: Uppercut 22916 on the victim at 5 s (`tb:57`, `tb:89-95`): wire `spell 22916 by 3057` in a+4..a+7; rows: event 305703, a precise timer of 5000 ms (rows 305703)"),
           T(sp(22916), 24, 3, "CA2: and again 20 s later, at a+25 (`tb:94`): in a+24..a+27; rows: event 305703 repeats at 20000 ms, precise (rows 305703)"),
           T(START % 15284, 9, 3, "CA3: Cleave 15284 at 10 s (`tb:55`, `tb:73-79`): its cast, wire `start 15284 by 3057` (or its hit, which waits for his next swing, up to 2 s "
                                  "later), in a+9..a+12; rows: event 305701, a precise timer of 10000 ms (rows 305701)", any_=[sp(15284)]),
           T(START % 15284, 19, 3, "CA3: and every 10 s: again at a+20 (`tb:78`), in a+19..a+22; rows: event 305701 repeats at 10000 ms, precise (rows 305701)", any_=[sp(15284)]),
           T(sp(16856), 14, 3, "CA4: Mortal Strike 16856 at 15 s (`tb:56`, `tb:81-87`): `spell 16856 by 3057` in a+14..a+17; rows: event 305702, a precise timer of 15000 ms (rows 305702)"),
           F(sp(16727), "wire", after="g", anchor=ATT, within=28,
             quote="CA7: and no War Stomp before a Charge (`tb:62-66`: the timer is off until a Charge hits): no `spell 16727 by 3057` in a..a+28, while no Charge is cast"),
           F(sp(22911), "wire", any_=["start 22911 by %d" % C_ENTRY], after="g", anchor=ATT, within=28,
             quote="CA5: no Charge while one attacker is on his list (`tb:99`: position 1 of a list of one is null, `Creature.cpp:3030-3110`; D8 equal on both): no `spell 22911 by 3057` and no `start` "
                   "of it in a..a+28 (the timer is due at a+20)")]
    s_alone = Step("Alone", "Only One goes in: Cairne melees, Uppercut, Cleave, Mortal Strike on their timers and no Charge with one attacker (CA1-CA5)", acts, chk, timeout=120)

    # Pair: Two takes the top of Cairne's list; One steps out to the back of the tent (22 yd): the expired Charge fires on him; War Stomp; no second Charge.
    # The stand is inside the tent: a stand north of it is behind the tent's front flaps for Cairne's line of sight as soon as he steps west to Two
    # (vmapfloor columns, the Charge's LoS check `Spell.cpp:5764`); from the back of the tent the line is clear for Cairne anywhere at x -1217..-1207.
    acts = [MELEE_ON, SWING,
            lua("function trttt() local u = trttwo() local s = 'none' if UnitExists('targettarget') then if u and UnitIsUnit('targettarget', u) then s = 'two' "
                "elseif UnitIsUnit('targettarget', 'player') then s = 'one' else s = 'other' end end return s end return 'tb tt helper'",
                "the read of Cairne's own target (the top of his list): Two, One or another unit"),
            mark("t"), lua("trtC = GetTime() return 'tb stamp'", "the clock of Two's act"),
            say(".bot attack Two", "the player's own bot command: Two attacks One's target (Cairne); the order ends his stay (TortoiseBots `Party.cpp:449-450`, `:610`), so he runs in "
                                   "from the pin and fights in melee")]
    for _ in range(5):
        acts += [until("return trttt() == 'two'", every=0.5, mx=24, c="the hold until Cairne turns to Two (Two's damage and his Thunder Clap pass One's threat)"), SWING]
    acts += lread("tt", "return 'tb tt=' .. trttt()", "Cairne's target once the hold ends: Two is the top of his list")
    acts += [mark("lp"), say(".list threat", "FALLBACK, a GM read, recorded: Cairne's threat list once Two leads it"), w(1.5), mark("lpe"),
             A({"melee": False}, "One stops his swing and lets Two hold Cairne"),
             mark("wo"), A({"walk_to": list(FIGHT_XY)}, "a player's walk to the tent's doorway first (the fight spot, 4 yd in front of Cairne's spawn): an Uppercut's knockback may have put him beside a front flap"),
             mark("wi"), A({"walk_to": list(STAND_XY)}, "a player's walk out of melee, straight through the doorway to the back of Cairne's tent, 22 yd from him: inside the Charge's 8-25 yd, in his sight"), w(3),
             A({"walk_to": list(STAND_XY)}, "the walk again, if a net or the Charge's stun stopped the first one short"), w(0.5), mark("woe"),
             w(5), mark("we"), w(15), mark("ce")]
    chk = [E("tb tt=two", "lua", after="tt", before="tte", mn=1, premise=True,
             quote="Two leads Cairne's list (Cairne's target is Two) before One steps out; otherwise One is the top attacker, the Charge (`ATTACKING_TARGET_RANDOM, 1` skips the top) "
                   "has no other target in range, and the step cannot be judged"),
           E("reached X", "trt", after="wi", before="woe", mn=1, premise=True,
             quote="One's walk into the tent ends at the stand point %.1f %.1f, 22 yd from Cairne's spawn (the `reached X` line of the walk from the doorway or of its repeat); short of "
                   "it he may stand inside the Charge's 8 yd minimum or behind the doorway and the step cannot be judged" % STAND_XY),
           E(sp(22911), "wire", after="t", before="we", mn=1,
             quote="CA6: the expired Charge fires as soon as an attacker that is not the top one stands in its range (`tb:97-106`, `SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 1)`, "
                   "the timer is due at a+20 and is tried again each update; D8, D9): wire `spell 22911 by 3057` from Two's act to 5 s after One's walk out. Two leads the list, so "
                   "One is the only candidate; at 22 yd centre to centre One is 8-25 yd off by the combat distance (`CreatureAI.cpp:105-119`, centre distance minus both combat "
                   "reaches; CAST_FAIL_TOO_CLOSE under 8 yd), whatever Cairne's reach, and in his sight (the Charge's own LoS check, `Spell.cpp:5764`: the stand at the back of the tent is "
                   "clear of the front flaps wherever Cairne stands at Two). Rows: slot 1, `TARGET_T_HOSTILE_RANDOM_NOT_TOP` (`ScriptMgr.cpp:6068-6070`), tried on "
                   "each update (event 305704, EFLAG_PRECISE | EFLAG_CHECK_RESULT, rows 305704)"),
           E(sp(16727), "wire", any_=["start 16727 by %d" % C_ENTRY], after="t", anchor=sp(22911), plus=0.5, within=1.5, mn=1,
             quote="CA7: War Stomp 16727 on himself 0.5 s after the Charge hits (`tb:62-66`, `tb:108-117`): wire `spell 16727 by 3057` (or its cast start) in c+0.5..c+2.0 "
                   "(the C++ `SpellHitTarget` sets the timer to 500 ms, `tb:62-66`; rows: event 305705 (spell hit 22911) arms event 305706 at 500 ms, precise, rows 305705-305706). "
                   "c is the Charge's cast line, before its travel: the hit (One's `aura+ player 22911`) comes 0.7 s after c at 22 yd and the stomp's start 0.4-0.45 s after the "
                   "hit, c+1.12 on both modes; the window carries the travel, the 500 ms and the poll"),
           F(sp(22911), "wire", after="t", anchor=sp(22911), plus=1, within=13,
             quote="CA8: no second Charge in c+1..c+14 (`tb:102`, `urand(15000, 25000)`; rows: slot 1 repeat 15-25 s). The next Charge itself (c+15..c+25) is recorded on the wire "
                   "and not judged (the step ends 15 s or more after the first)")]
    s_pair = Step("Pair", "Two takes the top of Cairne's list and One steps out to the back of the tent, 22 yd: the expired Charge fires on him, War Stomp follows it, no second Charge within 14 s (CA6-CA8)", acts, chk, timeout=180)

    # Errors: the fight goes on; the console is read for new errors. CA9 is recorded only (module defect 1 is a note).
    acts = [MELEE_ON, until("return CheckInteractDistance('target', 3) ~= nil", every=0.5, mx=24,
                            c="the walk back into melee: the hold walks One from the back of the tent to Cairne; the swing waits until he is within 9.9 yd (his reach is 10.7)"),
            FACE, w(1), SWING, mark("e"), w(2.5)] + gps_probe("pr") + [FACE, w(1), SWING, w(1.5), mark("ee")]
    chk = [E("X: ", "chat", after="e", before="ee", mn=1, premise=True,
             quote="the `.gps` reply came inside the window: the GM reads still answer 6 s into the fight (a chat line, not silence from a dead one)")]
    s_errors = Step("Errors", "One walks back into melee and the fight goes on 6 s more: no new console error; the area check's line (CA9) is recorded, not judged", acts, chk, timeout=75)

    # Clean: nothing judged beyond a read.
    acts = [say(".gm on", "FALLBACK, cleanup: the GM mode makes Cairne let go of One"), w(1),
            say(HOP_AWAY, "FALLBACK, cleanup: One goes 60 yd off"), w(5),
            say(".summon Two", "FALLBACK, cleanup: Two comes off Cairne to One (the summon keeps him in combat, `Commands.cpp` TELE_TO_NOT_LEAVE_COMBAT, so the combat stop follows it)"), w(3),
            say(".combatstop Two", "FALLBACK, cleanup: Two leaves combat and every list (`Commands.cpp:13168-13181`, CombatStop and deleteReferences) 60 yd from Cairne and his guards, "
                                   "so nothing pulls him back"), w(1),
            say(".bot follow Two", "FALLBACK, cleanup: Two follows again"), w(1)]
    acts += [pick(CAIRNE, every=0.5, mx=16), w(0.5),
             until("return trthp() == 'tb hp=full combat=no'", every=1, mx=20, c="the wait for Cairne to leave combat and heal (his evade)")]
    acts += lread("hq", "return trthp()", "Cairne has let go and is whole again (his health and combat state as the client has them)")
    acts += [NO_TARGET, w(0.5)]
    chk = [E("tb hp=full combat=no", "lua", after="hq", before="hqe", mn=1, premise=True,
             quote="cleanup: Cairne is out of combat with full health within 20 s of Two's combat stop (not a verdict); Two's stop is made 60 yd off, where no guard sees him, "
                   "so he does not walk back into the fight; the Honor Guards come back after 250 s (`cre`)")]
    s_clean = Step("Clean", "Cleanup (not judged): the GM mode and Two's combat stop 60 yd off make Cairne let go; he is whole again", acts, chk)

    steps = finish(setup, [s_alone, s_pair, s_errors, s_clean])
    # the known console line of module defect 1 arrives every 2.5 s of the fight on C++, first in Alone: Alone reads no console; Pair, Errors
    # and Clean read only new texts (`new_only`), so that line, already written in Alone, is not theirs and any other error is
    for st in steps:
        if st.name == "Alone":
            st.checks = [c for c in st.checks if not c.get("forbid_err")]
        elif st.name in ("Pair", "Errors", "Clean"):
            st.checks = [FERR(c["after"], "a new console error while the step plays (the area check's known line of module defect 1 is an earlier text)", new_only=True)
                         if c.get("forbid_err") else c for c in st.checks]
    add("tb-cairne-fight", "Cairne-Bloodhoof", "Thunder Bluff: One and Two fight Cairne Bloodhoof: Uppercut, Cleave, Mortal Strike, Charge, War Stomp and the area check (W2, CA1-CA9)",
        steps, 195, "the fixed cost of a run: god mode, the fight spot, the clear of the Honor Guards, Cairne's AI class (W2) and the companion's staging (summoned to a pin 28.5 yd from Cairne, given god mode and held there)",
        TRASH_WHY_FIGHT, {}, None, "One", ["One", "Two"], True, [
            "Measures W2, CA1-CA9 (SHEET 5: Setup, Alone, Pair, Errors, Clean; Cairne 26895, the Honor Guards round him). Lead faction: One, the level 60 Human Warrior, Alliance, with the "
            "companion Two in his group (a grouped login: the lab seeds the group rows for One and Two before the run, a lab setup note and no SQL of the card), because the content is an attack on "
            "the Horde's High Chieftain and faction 104 is hostile to the Alliance only: no Horde seat can start the fight (the Hillsbrad lesson); Pali would do the same as One. Two is the "
            "second unit on Cairne's threat list (CA6). Setup: GM on, Cairne's AI class (W2), the AoE clear of the five Honor Guards (`.aoedamage 7000 30`), then Two's staging: he is held "
            "by `.bot stay Two` before the first hop (a grouped bot follows its master's `.go xyz`), summoned to a pin 28.5 yd from Cairne (24.5 yd behind the fight spot: outside his "
            "23 yd aggro radius on a level 60, `Creature.cpp:2070-2117`, and inside the Charge's 8-25 yd), given god mode (`.god` takes the selected player), held there, and One goes "
            "back to the fight spot (the staging is the SHEET's silence on how Two gets there; the SHEET's 15 yd pin is 19 yd from Cairne, inside his radius). Premises: no "
            "`attack start by 3057 on player-<Two>` before the pull, Cairne out of combat at the Setup's end, and (Alone) Two not on Cairne's `.list threat` at a+26. The pull is One's: `.gm off` (mark g), the pick, `AttackTarget()`; the "
            "holds carry `{ melee = true }`. Alone: every window hangs on the first `attack start by 3057 on player [` (One) after g (a). "
            "Cleave is read by its cast start (its hit waits for his next swing); the rows run the same timers as precise EventAI timers (update 20261116140000), so the windows are the C++ ones on both modes. "
            "Pair: Two's act is `.bot attack Two` (mark t), which ends his stay; Two runs in and joins the list in melee, under the Charge's 8 yd minimum, and the "
            "Charge skips the top attacker, so the card holds One in the fight until Cairne turns to Two (his target is Two: Two leads the list), then One stops his swing "
            "and walks out through the doorway to the back of Cairne's tent, 22 yd from him: the only attacker that is not the top one, inside the Charge's 8-25 yd and in his "
            "sight (a stand north of the tent is behind its front flaps once Cairne steps west to Two: the Charge's LoS check fails there, on both modes). The War Stomp and the no-second-Charge forbid "
            "hang on the Charge's own wire line (no wait_for waits for the Charge: a missed wait_for would stop the run before Errors); the next Charge itself is "
            "recorded, not judged. \"No War Stomp before a Charge\" is read in Alone, where no Charge is cast (a..a+28). Two's act is at a+30: the "
            "Alone step ends there and Pair starts at once. "
            "RECORDED ONLY: CA9. On C++ `tb:120` calls `EnterEvadeIfOutOfCombatArea` for an entry with no case and the core writes \"EnterEvadeIfOutOfCombatArea used for "
            "creature entry 3057, but does not have any definition.\" every 2.5 s of the fight (module defect 1, SHEET 8.2, D3; `ScriptedAI.cpp:294-342`); a module defect is a "
            "note, so no clause judges the line, and the console log keeps it. The console clause: the Setup reads it whole; Alone reads none (the line's first copy lands "
            "there on C++); Pair, Errors and Clean read only new texts (`new_only`: a text the console wrote before the window is not the window's), so the known line is "
            "left out and any other error is red. Errors first walks One back into melee (the hold, and the swing only once he is within 9.9 yd), then goes on 6 s with a `.gps` reply inside the window as its premise. Each swing follows a turn to Cairne and a 1 s wait: his Charge can land him on One's back while One walks in, and a swing with no turn is refused for facing (i1-20261115-070750). C++ worlds: every judged step is expected green. "
            "KNOWN FAILS: none declared. The rows update 20261111160000 (R1, SHEET 8.2: the spell list 3057001; War Stomp's moment is D2, accepted) is applied on every world, "
            "so every judged step is expected green on both modes. Run it alone on its world: his fight and the guard call reach everyone on the Elder Rise and the clear kills "
            "the Honor Guards for 250 s (the two Horde cards may run beside it only before the clear). Not covered: the E and U rows (SHEET 3): Thunderclap (CA10), a second pull (CA11), "
            "the guard call (CA12: it does happen, Cairne's guard flag summons Bluffwatchers on both modes and the far guards come to Two's pin, but no clause judges it; on a rows world Cairne is an EventAI, which also calls the nearest guards on a hostile player in its sight before the pull, `CreatureEventAI.cpp:1472-1475`, so CA12 is recorded only)."],
        timeout=timeout_of(195))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Thunder-Bluff/tb_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Thunder-Bluff/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the clicks, the select, the pull and the fight where the flow can be played; GM only for the setup (`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    L.append("# Lead faction: %s." % ("Orko, the Horde lead (Horde content), alone" if c.lead == "Orko" else "One, the Alliance lead, with the companion Two"))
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
    if c.group_run:
        L.append("companion = [{ name = \"Two\", role = \"dps\" }]   # the bot of the party; trt's \"Parta\" step brings him in and groups him")
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-zone-thunder-bluff"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = %s" % ("true" if c.cid == "tb-cairne-fight" else "false"))
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "tb"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Thunder-Bluff"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-thunder-bluff/",')
    L.append("]")
    L.append('dungeon = "Thunder Bluff"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-thunder-bluff/", "rows:20261111160000", "rows:20261116140000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(c.party))
    L.append("group = %s" % ("true" if c.group_run else "false"))
    L.append("")
    if c.quest:
        L.append("[setup]")
        L.append("quests_absent = [%d]" % c.quest)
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
    def __init__(self, cid, group, title, steps, est, setup_why, trash_why, expect_fail, quest, lead, party, group_run, header, timeout=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.trash = "clear" if cid == "tb-cairne-fight" else "n/a"
        self.quest, self.lead, self.party, self.group_run = quest, lead, party, group_run
        self.setup_why, self.trash_why, self.expect_fail, self.header = setup_why, trash_why, expect_fail, header
        self.timeout = timeout or timeout_of(est)


def add(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quest, lead, party, group_run, header, timeout=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash_why, expect_fail, quest, lead, party, group_run, header, timeout))


def main():
    card_hoofprint()
    card_saern()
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
