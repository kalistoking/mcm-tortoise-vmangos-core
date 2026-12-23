#!/usr/bin/env python
"""The Tirisfal Glades test cards: the generator of test-cases/Tirisfal-Glades/Mausoleum/<card>/card.toml (2 cards, ids `ti-*`).

Spec: test-cases/Tirisfal-Glades/SHEET.md (the row ids of section 1 are cited in the quotes; section 5 is the card plan). One file per
planned unit, played on a C++ world (mod-zone-tirisfal-glades loaded: w2 / i2) and on a rows world (the module not loaded: w1 / i3).
`python ti_cards.py` writes the cards; `--check` writes nothing and exits 1 when a file differs. The generic helpers are the ones of
test-cases/Grim-Reaches/gr_cards.py, cut down to what these two cards use.
"""
import math
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATED_BY = "core:test-cases/Tirisfal-Glades/ti_cards.py"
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


def until(code, every=1, mx=10, mk=None, c=None, face=False):
    d = {"until": code, "every": every, "max": mx}
    if mk:
        d["mark"] = mk
    if face:
        d["face"] = True
    return A(d, c)


def wait_for(log, text, within, after=None, c=None):
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    return A({"wait_for": d}, c)


def esc(name):
    """A unit name inside a Lua '...' literal; a whole-word One / Two / Three is split so the slot renamer passes it."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick_alive(name, every=1, mx=8):
    """Select a living unit of that name: a corpse of the same name is passed over (TargetByName takes the nearest, a corpse too).
    The pick holds only when two ticks (0.3-3 s apart) both read it: a Lua ClearTarget lands a frame late, so the first tick after
    one can still read the unit it cleared, and a one-tick test passes on a selection that is gone by the next line (ti-ulag, step
    Ulag after the Door step's `clear`: the until done at once, then `ti pick=none`)."""
    n = esc(name)
    return until("local n = '%s' local t = GetTime() "
                 "if UnitName('target') == n and not UnitIsDead('target') then "
                 "if trtPB and t - trtPB > 0.3 and t - trtPB < 3 then trtPA = nil trtPB = nil return true end "
                 "if not trtPB or t - trtPB >= 3 then trtPB = t end return false end "
                 "trtPB = nil "
                 "if trtPA and t - trtPA < 3 and UnitExists('target') and not UnitIsDead('target') then "
                 "trtPA = t TargetNearestEnemy() return false end "
                 "trtPA = t TargetByName(n, true) if UnitIsDead('target') then TargetNearestEnemy() end "
                 "if UnitName('target') == n and not UnitIsDead('target') then trtPB = t end return false" % n,
                 every=every, mx=mx)


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", before=None, mn=None, premise=False, mx=None, any_=None):
    d = {"expect": text}
    if any_:
        d["any"] = any_
    d["log"] = log
    if after:
        d["after"] = after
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
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", before=None, any_=None, anchor_on=None, premise=False, without=None):
    d = {"forbid": text}
    if any_:
        d["any"] = any_
    if without:
        d["without"] = without
    d["log"] = log
    if anchor_on:
        d["anchor_on"] = anchor_on
    if after:
        d["after"] = after
    if within is not None:
        d["within"] = within
    if before:
        d["before"] = before
    if premise:
        d["premise"] = True
    d["quote"] = qt("P" if premise else "F", quote)
    return d


def FERR(after, quote="a console error while the card plays"):
    return {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name, self.text, self.actions, self.checks, self.control = name, text, actions, checks or [], control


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


class Card:
    def __init__(self, cid, group, title, steps, est, header, trash_why):
        self.cid, self.group, self.title, self.steps, self.est, self.header, self.trash_why = cid, group, title, steps, est, header, trash_why
        self.timeout = timeout_of(est)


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


# ==== Tirisfal Glades pieces
TRIG = 44766  # guid of the Mausoleum Trigger 104593 (bgo:57)
# The trigger's spot: its row's x, y with z on the floor + 0.25. The row's z 37.81 is 0.28 yd under the terrain,
# past the 0.25 yd a teleport is held at, so `.go object` to it left One under the ground.
TRIG_HOP = ".go xyz 2376.07 359.997 38.34 0"
DOOR = 44816  # guid of the Doors 176594 (bgo:56)
ULAG = "Ulag the Cleaver"
ULAG_ENTRY = 6390
QUEST = 1819
# The straight line trigger -> door spot runs into a tall model (a V-shaped hull, 6-9 yd high, apex near 2381.2 351.0; vmapfloor
# columns over 2380.7 352.3 and 2381.2 351.4 hold up-facing tops at 43.97 and 46.12 over the 38.09 floor): the walk stalls 8.8 yd out.
# Every walk between the two objects goes by WAY, north-west of the apex: each leg keeps 1.6 yd or more from the hull's columns.
TRIG_SPOT = (2378.5, 359.0)  # 2.6 yd north of the trigger, 2.3 yd off the hull's east arm, 23.6 yd from the door
DOOR_SPOT = (2387.6, 340.5)  # 3 yd from the door on the trigger's side, at the top of its steps
WAY = (2383.0, 354.5)  # 2.2 yd north-west of the hull's apex: the bend of every walk between the two objects

LUA_TI = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'CHAT_MSG_SYSTEM' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "else local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end end) end return 'watch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end "
    "return tostring(trtSwing) end "
    "function trtqk() ExpandQuestHeader(0) for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) if t == 'Ulag the Cleaver' then "
    "for j = 1, GetNumQuestLeaderBoards(i) do local d, ty = GetQuestLogLeaderBoard(j, i) "
    "if ty == 'monster' then local _, _, a, b = string.find(tostring(d), '(%d+)/(%d+)') return 'ti q kill=' .. tostring(a) .. '/' .. tostring(b) end end "
    "return 'ti q kill=noobj' end end return 'ti q kill=absent' end "
    "function trtulag() ClearTarget() TargetByName('Ulag the Cleaver', true) "
    "if UnitName('target') == 'Ulag the Cleaver' and not UnitIsDead('target') then return 'ti ulag=living' end return 'ti ulag=none' end "
    "function trtspot() if not trtGX then return 'ti spot none' end local d = math.sqrt((trtGX - 2390.26) ^ 2 + (trtGY - 336.47) ^ 2) "
    "return 'ti spot d=' .. string.format('%.1f', d) end "
    "return 'helpers'")

GM_OFF = [say(".gm visible on", "Orko is visible first: a GM is not attacked, a unit sees Orko as it sees any player"), w(1),
          say(".gm off", "Orko is a player again: the uses, the walks and the fight are a player's"), w(1)]
MELEE_ON = A({"melee": True}, "the player holds melee on him")
MELEE_OFF = A({"melee": False}, "the hold ends")
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")
FACE = A({"face": "target"}, "the player turns to the unit he has selected")
REACH = "return CheckInteractDistance('target', 2) and true or false"

WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (mod-zone-tirisfal-glades loaded: w2 / i2) and on a rows world (the module not loaded, the rows "
             "applied: w1 / i3). The world picks the mode; the card neither cleans nor switches it. THERE IS NO IN-GAME WORLD PROOF (SHEET 1.3, "
             "DECISIONS 1): no GM read tells the worlds apart once the rows exist, so the world is the run's world plus the lab’s startup-line read "
             "(SHEET 6.9). The C++ is the reference and the card judges the C++ behaviour as it is (DECISIONS 2: the door's flag removal is a no-op "
             "there and the rows copy it). Quote keys: tg = modules/mod-zone-tirisfal-glades/src/tirisfal_glades.cpp, bgo = "
             "sql/base/tw_world_gameobject.sql, w0508 = sql/database_updates/world/20260508192404_world.sql, w0507 = "
             "sql/database_updates/world/20260507165648_world.sql, w0510 = sql/database_updates/world/20260510092659_world.sql; the lines are those of the SHEET.")
ROWS_PENDING = ("Expected green on the C++ world. On the rows world both cards stay red until the rows package for 104593 / 176594 / 6390 is applied "
                "(SHEET 1.8, R1; D1: MT4, MD3, MD4, MD6 fall): a red rows run before it measures that gap, it is not a card defect. A premise that "
                "fails is `nelze posoudit`, not red. The Setup is the shortest legal way to the subject: `.gm on`, `.quest add` / "
                "`.quest remove` only as the card needs it, one `.go object` hop to the trigger. Run the two cards one after the other, never in "
                "parallel: they share the two gameobjects and the summoned Ulag. "
                "On one world ti-door goes first: a ti-ulag stopped between its Trigger and Door steps leaves the trigger open with no timer "
                "(MT4), and only a door use with 1819 incomplete or a world restart closes it again, so MT1 fails until then. No window reads a rat's position: the rats 4075 wander.")
SETUP_WHY = ("the fixed cost of a Mausoleum run: one hop to the trigger, the two gameobject reads (MT1, MD1), the Ulag-absent premise and the quest "
             "state; two objects and one summon cannot make it smaller")
TRASH_WHY = ("the card plays at one place (the Mausoleum, one hop from the trigger) and keeps the trash: nothing but the two gameobjects and Ulag is "
             "read, the Deathguards are friendly to Orko (Kel stands still 52 yd away, an Elite 7980 stands about 2364 360), the rats 4075 wander and "
             "Deathguard Bartholomew 1742 patrols about 41 yd west of the door (a guard's attack on Ulag is the Mount step's premise, not a position "
             "read), so no window reads any unit's position but Ulag's")
LEAD = "Orko"
LEAD_TXT = ("THE LEAD: Orko, the level 60 Orc Warrior (`[env] party = [\"Orko\"]`, Horde, alone: a Horde lead takes no bots). The Deathguards "
            "around the Mausoleum are friendly to him, so no guard turns on him after `.gm off` and the trigger's Opening cast is not broken by "
            "combat (an Alliance lead was attacked there by Deathguard Elite 7980: cast failed 6478 reason 0x23, REVIEW-cards.md). Quest 1819 is a "
            "Horde Warrior quest (races 434, class 1) he may hold; it is still given by `.quest add` (the chain 1818 -> 1819 is not the subject). "
            "Ulag (faction 14) is hostile to every player and the hooks test only the quest (`tg:51-52`, `tg:69-70`), so the lead's side changes nothing "
            "the card judges. No `.god on`: Ulag hits for 21-25 (`melee by 6390 on player` in the earlier runs), the guards are friendly and the "
            "zone's beasts are grey to a level 60.")


def info(tag, guid, why):
    """A `.gobject info <guid>` read waited for: marks tag / tag + 'e' bound the reply."""
    return [mark(tag), say(".gobject info %d" % guid, "FALLBACK, a GM read: " + why), w(2.5), mark(tag + "e")]


def setup_step(quest, subject):
    """GM on, the helpers, the quest as the card needs it, the hop, the premises (MT1, MD1, no living Ulag)."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_TI, "the card's Lua helpers: the swing record, the `.gps` parse, the quest-log and Ulag reads"),
            lua("return trtwatch()", "the swing record and the `.gps` parse are armed"),
            lua("TargetUnit('player') return 'self'", "the GM command names Orko: a `.gobject` or creature pick before it leaves the server selection on that object (Player not found!)"), w(0.5),
            say(".quest remove %d" % QUEST, "FALLBACK, setup: a rerun may still hold the quest (done or not): it is removed first"), w(1)]
    chk = []
    if quest:
        acts += [lua("TargetUnit('player') return 'self'", "the GM command names Orko: a `.gobject` or creature pick before it leaves the server selection on that object (Player not found!)"), w(0.5),
                 say(".quest add %d" % QUEST, "FALLBACK, setup: Ulag the Cleaver is a Horde Warrior quest and Orko may take it, but the chain (1818 first, Deathguard Dillinger 120 yd away) is not the subject (Q1)"), w(2)]
    acts += [say(TRIG_HOP, "FALLBACK, setup: the one hop to the Mausoleum Trigger (no game_tele names the place; its spot on the floor, the row's z "
                                "is under the terrain); the door stands 25.65 yd "
                                          "from it, inside the hooks' 30 yd"), w(5),
             mark("q0"), lua("return trtqk()", "the quest log: Ulag the Cleaver 0/1 with the quest, absent without"), w(1), mark("q0e")]
    want = "ti q kill=0/1" if quest else "ti q kill=absent"
    chk.append(E(want, "lua", after="q0", before="q0e", mn=1, premise=True,
                 quote="Q1: quest 1819 is %s (`w0507:2450`: ReqCreatureOrGOId1 6390 x1); otherwise the card cannot be judged"
                       % ("in the log with the kill 0/1" if quest else "not in the log")))
    acts += info("m1", TRIG, "MT1, the trigger's state")
    chk.append(E("GO State: 1, Loot State: 1", "chat", after="m1", before="m1e", mn=1, premise=True,
                 quote="MT1: the Mausoleum Trigger 44766 stands closed and loot-ready (`bgo:57` state 1, goober `w0508:3656`); an earlier use inside its 10 s "
                       "or a world that has run the door leaves it open, then the card cannot be judged"))
    acts += info("m2", DOOR, "MD1, the door's state and flags")
    chk.append(E("GO State: 1", "chat", after="m2", before="m2e", mn=1, premise=True,
                 quote="MD1: the Doors 176594 (guid 44816) stand closed (`bgo:56` state 1)"))
    chk.append(E("Flags: No Despawn", "chat", after="m2", before="m2e", mn=1, premise=True,
                 quote="MD1: the door's flags are 32 = No Despawn (`w0508:7012`); the Interact Condition flag is not on it, so the read in MT5 cannot fall (SHEET 8.2 item 1)"))
    acts += [mark("u0"), lua("return trtulag()", "no living Ulag the Cleaver near Orko (a living one of an earlier run: wait for his 300 s)"), w(1), mark("u0e"),
             lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's"), w(0.5), mark("su")]
    chk.append(E("ti ulag=none", "lua", after="u0", before="u0e", mn=1, premise=True,
                 quote="MD4: no living Ulag the Cleaver 6390 stands near Orko before the card starts (`tg:58-59`: a living one within 100 yd stops the summon)"))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Setup: %s" % subject, acts, chk, control=True)


def go_to(spot, why, mk=None):
    """A player's walk to `spot` by WAY: two legs, as a player goes round the hull. With `mk`, the marks mk / mk + 'e' bound the last
    leg alone, for a `reached X` premise (`reached_check`) where a use out of range would pass unnoticed."""
    acts = [A({"walk_to": list(WAY)}, "the first leg: round the north-west of the tall hull between the trigger and the door"), w(1)]
    if mk:
        acts.append(mark(mk))
    acts += [A({"walk_to": list(spot)}, why), w(2)]
    if mk:
        acts.append(mark(mk + "e"))
    return acts


def reached_check(mk, what):
    return E("reached X", "trt", after=mk, before=mk + "e", mn=1, premise=True,
             quote="the walk's last leg ends within a yard of %s (trt.log `walk ... reached X`); a blocked walk leaves Orko out of the use's "
                   "range and the use proves nothing, so the step cannot be judged" % what)


def click(guid, mk, why):
    return [mark(mk), A({"click": {"object": guid}}, why)]


def use(guid, mk, why):
    return [mark(mk), A({"use": {"object": guid}}, why)]


def quest_read(tag):
    return [mark(tag), lua("return trtqk()", "the quest log after the kill"), w(1), mark(tag + "e")]


def fight(mk_a, mk_d):
    """The pull as a player: the pick, the melee hold, Orko walks into reach, the swing, then the hold until he is dead (260 hp)."""
    return [pick_alive(ULAG, every=0.5, mx=16), w(0.5), FACE, MELEE_ON,
            until(REACH, every=0.5, mx=80, face=True, c="the hold walks Orko in until he is within 11.1 yd: the swing comes in reach, never before"), w(1.5),
            FACE, lua("return trtswing()", "the swing: AttackTarget() in reach (the melee hold alone starts none)"), mark(mk_a),
            until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return UnitIsDead('target') and true or false" % (ULAG, ULAG),
                  every=1, mx=45, mk=mk_d, face=True, c="the hold goes on until Ulag is dead (260 hp, Orko's own melee)"),
            SWING_SETTLE, MELEE_OFF]


def same_level(tag):
    """Orko's own place after the walk to the door: on the summon spot's level (|dz| < 3) within 15 yd (2D), so the straight walk-in of the fight is flat ground."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "Orko's own place: the GM `.gps` reads the selection, Orko"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: Orko's place at the door"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY and trtGZ) then return 'same-level noread' end local dz = math.abs(trtGZ - 40.01) "
                "local d = math.sqrt((trtGX - 2390.26) ^ 2 + (trtGY - 336.47) ^ 2) local t = 'dz=' .. string.format('%.1f', dz) .. ' d=' .. string.format('%.1f', d) "
                "if dz < 3 and d <= 15 then return 'same-level ok ' .. t end return 'same-level off ' .. t", "the same-level read of the spot where Ulag stands"),
            w(1), mark(tag + "e")]


def same_level_check(tag):
    return E("same-level ok", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="Orko stands on the level of the summon spot (|dz| < 3 yd, 2D distance <= 15 yd; 2390.26 336.47 40.01, `tg:60`): the fight's straight walk-in is flat ground, "
                   "otherwise the fight is not the subject")


def quiet(n):
    """UL2: his silence. A chat forbid needs a chat line inside its window, so a `.gps` reply closes the step."""
    return [mark("g%d" % n), say(".gps", "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"),
            wait_for("chat", "X: ", 20, after="g%d" % n), w(0.5), mark("e%d" % n)]


# The trigger's lock 43 is LockType 13 "Open Kneeling" (Lock.dbc), which the client opens with the Opening spell (6478 or 22810,
# castingTimeIndex 6 = 5000 ms): the server's use comes about 5 s after the click.
OPEN_CAST_WAIT = 7
TRIG_OPENS = "go~ 104593 state 1 -> 0"
TRIG_CLOSES = "go~ 104593 state 0 -> 1"
ULAG_SPOT = (2390.26, 336.47)
ULAG_HP = 260


def spot_grid(x, y, hp, steps=2):
    """The wire's one-decimal `/<max hp> at x y ` text of a `seen` line for every point within 0.1 * steps yd of (x, y) on each axis."""
    out = []
    for i in range(-steps, steps + 1):
        for j in range(-steps, steps + 1):
            out.append("/%d at %.1f %.1f " % (hp, round(x, 1) + i * 0.1, round(y, 1) + j * 0.1))
    return out


def summon_checks(mk, rows):
    """MD4: one Ulag the Cleaver comes within 3 s of the door use, at the hook's fixed spot, at full health."""
    grid = spot_grid(ULAG_SPOT[0], ULAG_SPOT[1], ULAG_HP)
    return [
        E("seen %d" % ULAG_ENTRY, "wire", after=mk, within=3, mn=1, mx=1,
          quote="%s: the door summons one Ulag the Cleaver 6390 within 3 s (`tg:58-60` SummonCreature; no `creature` row of 6390 exists, `w0510:6998`); "
                "exactly one: a second `seen 6390` is a second summon" % rows),
        E(grid[0], "wire", after=mk, within=3, mn=1, any_=grid[1:],
          quote="MD4 / D2: he is first seen at the hook's spot 2390.26 336.47 (`tg:60`), within 0.2 yd, at full health 260 (`w0510:6998`): a summon at "
                "the player or at the door is red"),
    ]


# D9: Ulag's mount. His template carries mount_display_id 10720 (`w0510:6998`); with no creature_addon row a summon mounts it at
# creation (Creature::LoadCreatureAddon) and loses it only on entering combat (Creature::OnEnterCombat, Unmount). No client call
# reads a unit's mount, so the GM read `.debug fields show` gives UNIT_FIELD_MOUNTDISPLAYID (index 133 = OBJECT_END 0x06 + 0x7F,
# UpdateFields.h) of the selected unit. The read comes before Orko moves after the summon: a move of his schedules the aggro check
# that, through the open door, starts the fight and unmounts him on both worlds.
MOUNT_FIELD = 133
ULAG_MOUNT = 10720


def mount_read(tag):
    """D9: pick Ulag as a player does, record the pick, then the GM read of his mount field. Marks: tag + '0' the start, tag + 'p' /
    tag + 'pe' the recorded pick, tag / tag + 'e' the reply."""
    return [mark(tag + "0"), pick_alive(ULAG, every=0.5, mx=16), w(0.5), mark(tag + "p"),
            lua("if UnitName('target') == '%s' and not UnitIsDead('target') then return 'ti mount pick=ulag' end return 'ti mount pick=none'" % ULAG,
                "recorded: the read below is Ulag's only if he is selected (no pick reads Orko's own field, 0)"), w(1), mark(tag + "pe"),
            mark(tag), say(".debug fields show %d uint" % MOUNT_FIELD,
                           "FALLBACK, a GM read: D9, UNIT_FIELD_MOUNTDISPLAYID of the selected Ulag (no client call reads a unit's mount)"),
            w(2.5), mark(tag + "e"), lua("ClearTarget() return 'clear'", "the GM pick goes")]


def on_one(after, before=None):
    """D9: Ulag does not turn on Orko (his target, his swing start, his melee on the player) in the window."""
    return F("target %d -> player" % ULAG_ENTRY, "wire", after=after, before=before,
             any_=["attack start by %d on player" % ULAG_ENTRY, "melee by %d on player" % ULAG_ENTRY],
             quote="D9: Ulag does not take Orko as his target between the door use and the mount read (Orko does not move in between): the closed "
                   "door blocked his sight of Orko at the summon (`tg:60` before UseDoorOrButton), and nothing starts a new aggro check before Orko "
                   "moves (SHEET 1.7 D9, R2). His fight with another unit is not this clause's: the Mount step's premise reads that")


# The patrol of Deathguard Bartholomew 1742 (GuardAI, level 55, `base/tw_world_creature.sql` guid 34111, movement type 2) passes
# about 41 yd west of the door. A guard's aggro radius on the level 11 Ulag is detection 18 + the 25-level cap = 43 yd
# (`GuardAI.cpp:62`, `Creature.cpp:2085-2099`); through the door, open 3 s after the use, he may see Ulag, attack him and kill him.
# That fight unmounts Ulag on either world; it says nothing about the order of the summon and the door, so it is a premise.
OTHERS_ON_ULAG = "on %d [" % ULAG_ENTRY


def mount_step(use_mk, use_end, tag, use_step):
    """D9 in a step of its own after the use's step: its premises (Ulag picked, no other unit fighting him) never turn the use step's
    summon reds into nelze."""
    others = ("no other unit attacks Ulag (`attack start by <entry> on 6390`; Orko does not attack before the read). A guard, as the patrolling "
              "Deathguard Bartholomew 1742 (GuardAI, 43 yd aggro on Ulag, `GuardAI.cpp:53-87`), can see him through the open door and kill "
              "him (Ulag's faction 14 is hostile to the guards whoever the player is); that fight unmounts him on both worlds and is not D9's subject, so the read cannot be judged")
    return Step("Mount", "Ulag stands mounted before Orko moves (D9)", mount_read(tag), [
        F(OTHERS_ON_ULAG, "wire", after=use_mk, before=use_end, premise=True,
          quote="from the door use to the end of the %s step %s" % (use_step, others)),
        F(OTHERS_ON_ULAG, "wire", after=tag + "0", before=tag + "e", premise=True,
          quote="from this step's start to the read %s" % others),
        E("ti mount pick=ulag", "lua", after=tag + "p", before=tag + "pe", mn=1, premise=True,
          quote="a living Ulag is selected: without the pick `.debug fields show` reads Orko's own field (0), so the read cannot be judged"),
        E("Value of index %d : %d" % (MOUNT_FIELD, ULAG_MOUNT), "chat", after=tag, before=tag + "e", mn=1,
          quote="D9: Ulag stands mounted after the summon (mount display %d, his template's mount_display_id, `w0510:6998`; no creature_addon "
                "row, so Creature::LoadCreatureAddon mounts him) until he enters combat (Creature::OnEnterCombat unmounts). The C++ summons him "
                "inside the use, before the door opens (`tg:60`, then UseDoorOrButton): the closed door blocks his first sight of Orko and he "
                "stays mounted. A rows world that opens the door before the summon reads 0 here, he has already turned on Orko "
                "(SHEET 1.7 D9, R2)" % ULAG_MOUNT),
        on_one(tag + "0", tag + "e")])


def ul2(after, before):
    """UL2 over one step's window: no say or yell of his, no cast of his."""
    return [
        F("%s says:" % ULAG, "chat", after=after, before=before, any_=["%s yells:" % ULAG],
          quote="UL2: Ulag says and yells nothing (no text, no creature_ai_events row, `w0510:6998`); one clause per step, a window never leaves its step"),
        F("by %d hit on" % ULAG_ENTRY, "wire", after=after, before=before, any_=["by %d at " % ULAG_ENTRY, "by %d no targets" % ULAG_ENTRY],
          quote="UL2: Ulag casts nothing (spell_list_id 0, no creature_ai_events row, `w0510:6998`): no `spell X by 6390 hit on`, no `start X by 6390 at`, "
                "no `spell X by 6390 no targets` (his melee is `melee by 6390 on`, not matched)"),
    ]


def card_ulag():
    setup = setup_step(True, "one hop to the Mausoleum Trigger, the quest taken, MT1 / MD1 and no living Ulag as premises")
    # Trigger: MT3, MT4, MT5
    acts = list(GM_OFF) + click(TRIG, "t", "the player's click on the Mausoleum Trigger (lock 43, quest 1819 incomplete): the client casts Opening, "
                                         "5 s, and the finished cast is the server's use") + \
        [w(OPEN_CAST_WAIT, "the 5 s Opening cast and a margin: the reads come after the use, never during the cast")]
    acts += info("i1", TRIG, "MT3 / MT4, the trigger's state after the use")
    acts += info("i2", DOOR, "MT5, the door's flags after the use")
    s1 = Step("Trigger", "Orko opens the trigger with the quest taken: it opens and stays open, no 10 s reset, the door keeps its flags (MT3, MT4, MT5)", acts, [
        E(TRIG_OPENS, "wire", after="t", within=OPEN_CAST_WAIT + 2, mn=1,
          quote="MT3: with 1819 incomplete and the door within 30 yd the trigger opens, state 1 -> 0, once the 5 s Opening cast ends (`tg:72` `tg:74` "
                "SetGoState(ACTIVE))"),
        E("GO State: 0, Loot State: 1", "chat", after="i1", before="i1e", mn=1,
          quote="MT3 / MT4: the trigger is open (State 0) and `tg:76` return true skips the goober's loot state change (Loot State stays 1, READY, "
                "`GameObject.cpp:1777-1778`)"),
        F("In Use", "chat", after="i1", before="i1e",
          quote="MT4: the hook ends the use, the goober's `GO_FLAG_IN_USE` is never set (`tg:76`, `GameObject.cpp:1777`)"),
        F(TRIG_CLOSES, "wire", after="t", within=14, anchor_on=TRIG_OPENS,
          quote="MT4: for 14 s from its opening the trigger does not close: `tg:76` skips the goober's 10 s autoclose reset (`GameObject.cpp:675-713`, "
                "autoclose 655360 = 10 s, `w0508:3656`); counted from the wire's own open line, nelze if it never opened"),
        F("Interact Condition", "chat", after="i2", before="i2e",
          quote="MT5: the door's Interact Condition flag is off (`tg:75`; it never was on, flags 32, `w0508:7012`: a recorded read that cannot fall)"),
        E("Flags: No Despawn", "chat", after="i2", before="i2e", mn=1,
          quote="MT5: the door's remaining flag is No Despawn (32, `w0508:7012`)")])
    # Door: MD4, MD7, MD3, UL2
    acts = go_to(DOOR_SPOT, "a player's walk to 3 yd from the door on the trigger's side") + \
        click(DOOR, "u", "the player's click on the Doors: the quest is taken, the trigger within 30 yd") + [w(1)]
    acts += info("d1", DOOR, "MD7, the door opens (the hook returns false)")
    acts += info("d2", TRIG, "MD3, the trigger is put back")
    s2 = Step("Door", "Orko opens the door with the quest taken: one Ulag is summoned at the door and does not turn on Orko, the door opens, the "
                      "trigger is put back (MD4, MD7, MD3, D9)",
              acts, summon_checks("u", "MD4") + [on_one("u", "d2e")] + [
        E(TRIG_CLOSES, "wire", after="u", within=3, mn=1,
          quote="MD3: the door use puts the trigger back, state 0 -> 1 at the use (`tg:54` `tg:56` SetGoState(READY)); a trigger that had closed by "
                "itself before (the goober's 10 s reset) writes no line here"),
        E("GO State: 0", "chat", after="d1", before="d1e", mn=1,
          quote="MD7: with the quest the door still opens (`tg:61` return false -> `UseDoorOrButton`, `GameObject.cpp:1597-1604`)"),
        E("GO State: 1", "chat", after="d2", before="d2e", mn=1,
          quote="MD3: the trigger reads closed after the door use (`tg:56`)")] + ul2("u", "d2e"))
    # Ulag: UL1, D2's despawn type, the place for the fight
    acts = [pick_alive(ULAG, every=0.5, mx=16), w(0.5), mark("pk"),
            lua("if UnitName('target') == '%s' and not UnitIsDead('target') then return 'ti pick=ulag' end return 'ti pick=none'" % ULAG,
                "a living Ulag is selected, as a player selects him"), w(1), mark("pke"),
            mark("ps"), say(".gps", "FALLBACK, a GM read: Ulag's place, recorded, and the barrier before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="ps"), w(0.5), lua("return trtspot()", "his distance from the summon spot, recorded"), w(1),
            mark("ai"), say(".npc aiinfo", "FALLBACK, a GM read: UL1 and D2, the AI and the despawn type of the selected Ulag"), w(2.5), mark("aie"),
            lua("ClearTarget() return 'clear'", "the GM pick goes")] + same_level("sl") + [w(0.5), A({"shot": "ulag"}, "Ulag at the door, by eyes")]
    s3 = Step("Ulag", "The summoned Ulag: the core's own AI, a timed-or-dead despawn; Orko stands on his level for the fight (UL1, D2)", acts, [
        E("ti pick=ulag", "lua", after="pk", before="pke", mn=1, premise=True,
          quote="MD4: a living Ulag the Cleaver can be selected; without him (the rows world before its package) this step cannot be judged, the Door "
                "step is the red"),
        F("AIName: EventAI", "chat", after="ai", before="aie", any_=["ScriptName: npc_", "ScriptName: boss_"],
          quote="UL1: his AI is the core's default: no `ai_name`, no `script_name` (`w0510:6998`)"),
        E("Despawn Type: Timed or Dead Despawn (1)", "chat", after="ai", before="aie", mn=1,
          quote="D2 / MD9: he is a temporary summon of type TEMPSUMMON_TIMED_OR_DEAD_DESPAWN (`tg:60`); the 300 s itself is not waited for"),
        same_level_check("sl"),
        EYES("ulag", "one Ulag the Cleaver at the Mausoleum door (behind it if the door has closed, or beside Orko if he came out); read by eyes")] +
        ul2("s4", "sle"))
    # Again: MD5
    acts = [mark("lv0"), lua("return trtulag()", "Ulag is alive (a living one is what stops the second summon)"), w(1), mark("lv"),
            lua("ClearTarget() return 'clear'"), w(4, "the door of the Door step has long closed (autoclose 3 s)")] + \
        click(DOOR, "u2", "the player's second click on the Doors with a living Ulag within 100 yd") + [w(1)] + \
        info("a1", DOOR, "MD7, the door opens again") + [w(3)]
    s4 = Step("Again", "Orko opens the door a second time while Ulag lives: no second Ulag (MD5)", acts, [
        E("ti ulag=living", "lua", after="lv0", before="lv", mn=1, premise=True,
          quote="MD5: Ulag lives before the second use (a living Ulag within 100 yd is what `tg:58-59` tests)"),
        F("seen %d" % ULAG_ENTRY, "wire", after="u2", within=6,
          quote="MD5: a living Ulag within 100 yd of the player stops the summon (`tg:58-59`, `FindNearestCreature` living only): no second `seen 6390` in "
                "6 s after the second use"),
        E("GO State: 0", "chat", after="a1", before="a1e", mn=1,
          quote="MD7: the door opens again (`tg:61` return false), so the use reached the hook")] + ul2("s5", "a1e"))
    # Fight: UL2, UL3
    acts = click(DOOR, "u3", "the player opens the door to reach Ulag behind it; he lives, so no summon") + [w(1)] + \
        fight("a", "d") + [w(3)] + quest_read("q1") + quiet(1)
    s5 = Step("Fight", "Orko opens the door and kills Ulag with his own melee: he says and casts nothing, the quest counts him (UL2, UL3, MD5)", acts, [
        E("hp- %d 0/" % ULAG_ENTRY, "wire", after="a", before="e1", mn=1, premise=True,
          quote="UL3: Ulag died to Orko's melee (260 hp, `w0510:6998`); otherwise the quest read cannot be judged"),
        F(OTHERS_ON_ULAG, "wire", after="s6", before="e1", premise=True, without=["by player on %d" % ULAG_ENTRY],
          quote="UL3: from this step's start to the end of the fight no unit but Orko strikes Ulag (`attack start by <entry> on 6390`, "
                "`melee by <entry> on 6390`, `spell X by <entry> hit on 6390`; Orko's own `by player on 6390` lines are not counted). A guard "
                "(Ulag's faction 14 is hostile to them, `GuardAI.cpp:53-87`) that reaches him through the open door may kill him before Orko's "
                "swing lands, and then no credit is due: the quest read cannot be judged"),
        F("seen %d" % ULAG_ENTRY, "wire", after="u3", within=4,
          quote="MD5: the third door use with Ulag alive summons none either (`tg:58-59`)"),
        E("ti q kill=1/1", "lua", after="q1", before="q1e", mn=1,
          quote="UL3: his death credits quest 1819, the log reads 1/1 (`w0507:2450`: ReqCreatureOrGOId1 6390 x1)")] + ul2("s6", "e1"))
    # After: MT2
    acts = [A({"walk_to": list(DOOR_SPOT)}, "the way back starts at the door spot (0 yd when the fight left Orko there)"), w(1)] + \
        go_to(TRIG_SPOT, "a player's walk back to 2.6 yd from the trigger", mk="wb") + quest_read("qa") + \
        use(TRIG, "t2", "FALLBACK, a GM-hand use (CMSG_GAMEOBJ_USE, no lock cast): with the quest done the client greys the trigger (Interact Condition) "
                        "and a refused click stops the run; the server's own quest test is what is judged") + [w(3)] + \
        info("z1", TRIG, "MT2, the trigger's state after the use with the quest complete")
    s6 = Step("After", "With the quest done a use of the trigger changes nothing (MT2)", acts, [
        reached_check("wb", "the trigger spot 2378.5 359.0, 2.6 yd from the trigger"),
        E("ti q kill=1/1", "lua", after="qa", before="qae", mn=1, premise=True,
          quote="MT2: the quest is complete (1/1) before the use; on a world where Ulag never came the quest is still incomplete and MT2 cannot be judged"),
        F(TRIG_OPENS, "wire", after="t2", within=6,
          quote="MT2: with 1819 complete the use changes nothing: `tg:69-70` false and the core's goober breaks before any change (`GameObject.cpp:1749-1754`)"),
        E("GO State: 1", "chat", after="z1", before="z1e", mn=1,
          quote="MT2: the trigger reads closed after the use (`GameObject.cpp:1749-1754`)"),
        F("GO State: 0", "chat", after="z1", before="z1e",
          quote="MT2: the trigger does not open without an incomplete 1819")])
    add("ti-ulag", "Mausoleum", "Tirisfal Glades: the Mausoleum quest path -- trigger, door, Ulag, credit (W2, MT1-MT5, MD1, MD3-MD5, MD7, UL1-UL3)",
        finish(setup, [s1, s2, mount_step("u", "d2e", "mt", "Door"), s3, s4, s5, s6]), 160,
        ["Measures MT1-MT5, MD1, MD3, MD4, MD5, MD7, UL1-UL3 and D2's summon spot and despawn type (W2: the setup's `.gobject info` reads are recorded, "
         "not a world proof). SHEET's steps: Setup; Trigger; Door; Again; Fight; After, with a step Ulag after Door that holds every read needing a living "
         "Ulag (its premise must not turn the Door step's red into nelze on a world without him). The trigger's state is read on the wire (`go~ 104593`) "
         "as well as by `.gobject info`. Decisions: the SHEET's Lua count of units named Ulag is not built (no client call lists units): MD5 is `seen 6390` "
         "exactly once in the Door step plus a forbid of another after the second and third door uses. The click on the trigger casts Opening (lock 43, "
         "5 s); the reads wait 7 s. The use with the quest done is a GM-hand `use` (FALLBACK): the client greys the trigger then and a refused click stops "
         "the run, so the player's own refusal is not read. Before the fight Orko opens the door again, as a player would to reach Ulag behind it. "
         "First-run points (SHEET 7): the Opening cast, the `.go object` landing, whether Ulag comes out through the door. "
         "D9 (REVIEW-mount.md): the Door step forbids Ulag's turning on Orko; the Mount step after it reads his mount (`.debug fields show 133`, "
         "10720 expected on both worlds) before Orko moves, with the same forbid up to the read; a rows world that opens the door before the "
         "summon is red there (R2). The read is a step of its own: its premises (Ulag picked; no other unit, as the patrolling Deathguard "
         "Bartholomew 1742, attacking him) must not turn the Door step's summon reds into nelze."],
        TRASH_WHY)


def card_door():
    setup = setup_step(False, "one hop to the Mausoleum Trigger, no quest, MT1 / MD1 and no living Ulag as premises")
    # Closed: MD2, MT2
    acts = list(GM_OFF) + go_to(DOOR_SPOT, "a player's walk to 3 yd from the door") + \
        click(DOOR, "n", "the player's click on the Doors without the quest") + [w(1)]
    acts += info("c1", DOOR, "MD2, the door opens") + [w(2.5)] + info("c2", DOOR, "MD2, the door has closed again (autoclose 3 s)") + [w(2)]
    s1 = Step("Closed", "Without the quest the door opens and closes by itself and brings no Ulag (MD2)", acts, [
        E("GO State: 0", "chat", after="c1", before="c1e", mn=1,
          quote="MD2: without the quest the door opens (`tg:51-52` false -> `UseDoorOrButton`, `GameObject.cpp:1597-1604`, `:1504-1540`)"),
        E("GO State: 1", "chat", after="c2", before="c2e", mn=1,
          quote="MD2: the door has closed again 6 s after the use (autoclose 196608 = 3 s, `w0508:7012`; `GameObject.cpp:663-673`)"),
        F("seen %d" % ULAG_ENTRY, "wire", after="n", within=8,
          quote="MD2: without the quest no Ulag the Cleaver is summoned (`tg:51-52` returns false before `tg:60`)")])
    # Trigger: MT2, in a step of its own so that the walk's premise never turns the door's claims into nelze
    acts = go_to(TRIG_SPOT, "a player's walk to 2.6 yd from the trigger", mk="wb") + \
        use(TRIG, "n2", "FALLBACK, a GM-hand use (CMSG_GAMEOBJ_USE, no lock cast): without the quest the client greys the trigger (Interact Condition) "
                        "and a refused click stops the run; the server's own quest test is what is judged") + [w(3)]
    acts += info("c3", TRIG, "MT2, the trigger's state after the use without the quest")
    s1b = Step("Trigger", "Without the quest a use of the trigger changes nothing (MT2)", acts, [
        reached_check("wb", "the trigger spot 2378.5 359.0, 2.6 yd from the trigger"),
        F(TRIG_OPENS, "wire", after="n2", within=6,
          quote="MT2: without 1819 the use changes nothing: `tg:69-70` false, the core's goober breaks before any change (`GameObject.cpp:1749-1754`)"),
        E("GO State: 1", "chat", after="c3", before="c3e", mn=1,
          quote="MT2: the trigger reads closed after the use (`GameObject.cpp:1749-1754`)"),
        F("GO State: 0", "chat", after="c3", before="c3e",
          quote="MT2: the trigger does not open without the quest")])
    # Quest
    acts = [lua("TargetUnit('player') return 'self'", "the GM command names Orko: a `.gobject` or creature pick before it leaves the server selection on that object (Player not found!)"), w(0.5),
            say(".quest add %d" % QUEST, "FALLBACK, setup of the next step: the quest Ulag the Cleaver (Q1), the chain is not played"), w(2),
            mark("k0"), lua("return trtqk()", "the quest log: 0/1"), w(1), mark("k0e")]
    s2 = Step("Quest", "Orko takes quest 1819 (by GM: the chain is not the subject)", acts, [
        E("ti q kill=0/1", "lua", after="k0", before="k0e", mn=1, premise=True,
          quote="Q1: quest 1819 is in the log with the kill 0/1 (`w0507:2450`); otherwise the next step cannot be judged")])
    # Door alone: MD6, MD4
    acts = go_to(DOOR_SPOT, "a player's walk to 3 yd from the door, the trigger is NOT used") + \
        click(DOOR, "u", "the player's click on the Doors with the quest, the trigger never used") + [w(4), A({"shot": "ulag"}, "Ulag at the door, by eyes"), w(0.5), mark("ue")]
    s3 = Step("Door alone", "With the quest the door alone brings Ulag, who does not turn on Orko, the trigger is not needed (MD6, MD4, D9)", acts,
              summon_checks("u", "MD6 / MD4 (the door finds the trigger whatever its state, `tg:54`, and needs no trigger use; the Interact Condition "
                                 "removal of `tg:75` is a no-op, the door never had it)") + [
        EYES("ulag", "one Ulag the Cleaver at the Mausoleum door; read by eyes"), on_one("u", "ue")])
    # Place: the fight's walk-in premise, in a step of its own so that it never turns the Door alone step's red into nelze. The
    # `.npc aiinfo` after the mark `ai` is the release-build proof of `lab = false` only (no knob line may come); no clause reads it.
    acts = [pick_alive(ULAG, every=0.5, mx=16), w(0.5), mark("ai"),
            say(".npc aiinfo", "FALLBACK, a GM read: the build proof of `lab = false` (no test knob line), not a verdict"), w(2.5), mark("aie"),
            lua("ClearTarget() return 'clear'", "the GM pick goes")] + same_level("sl")
    s4 = Step("Place", "Orko stands on Ulag's level before the fight (the walk-in premise)", acts, [same_level_check("sl")])
    # Kill: cleanup
    acts = click(DOOR, "u3", "the player opens the door to reach Ulag behind it; he lives, so no summon") + [w(1)] + \
        fight("a", "d") + [w(1)] + quiet(1) + [say(".quest remove %d" % QUEST, "FALLBACK, cleanup: the quest is taken out again for the next card"), w(1)]
    s5 = Step("Kill", "Orko opens the door and kills Ulag (cleanup for the next card, not judged)", acts, [
        E("hp- %d 0/" % ULAG_ENTRY, "wire", after="a", before="e1", mn=1, premise=True,
          quote="cleanup: Ulag died to Orko's melee so no living Ulag is left for the next card (`tg:58-59`); not a verdict")])
    add("ti-door", "Mausoleum", "Tirisfal Glades: the door without and with the quest, the trigger not needed (W2, MT1, MT2, MD1, MD2, MD4, MD6)",
        finish(setup, [s1, s1b, s2, s3, mount_step("u", "ue", "mt", "Door alone"), s4, s5]), 120,
        ["Measures MT1, MT2, MD1, MD2, MD4, MD6 (W2 as in ti-ulag). SHEET's steps: Setup; Closed; Quest; Door alone; Kill, with the Closed step's "
         "trigger use (MT2) in a step Trigger of its own after it (its walk-back premise must not turn MD2 into nelze), and a step Place before Kill "
         "that holds the walk-in's same-level premise and the `.npc aiinfo` that `lab = false` is read on. UL1 is ti-ulag's: no clause reads the AI here. The use of the trigger without the quest is a GM-hand "
         "`use` (FALLBACK): the client greys the trigger then and a refused click stops the run, so the player's own refusal is not read. First-run points "
         "(SHEET 7): the click on the door, whether Ulag comes out through the door. D9 (REVIEW-mount.md): the Door alone step forbids Ulag's "
         "turning on Orko; the Mount step after it reads his mount (`.debug fields show 133`, 10720 expected on both worlds) before Orko moves, "
         "with the same forbid up to the read; a rows world that opens the door before the summon is red there (R2). The read is a step of "
         "its own: its premises (Ulag picked; no other unit, as the patrolling Deathguard Bartholomew 1742, attacking him) must not turn "
         "the summon reds into nelze."],
        TRASH_WHY)


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Tirisfal-Glades/ti_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Tirisfal-Glades/SHEET.md (rows of section 1 are cited in the quotes; section 5 is the card's plan).")
    L.append("# C++ run: w2 / i2. Rows run: w1 / i3.")
    for text in [WORLD_TXT, LEAD_TXT, ROWS_PENDING] + list(c.header):
        for ln in wrap_comment("# ", text):
            L.append(ln)
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "keep"')
    L.append("trash_why = %s" % jstr(c.trash_why))
    L.append("setup_reason = %s" % jstr(SETUP_WHY))
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-tirisfal-glades"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "ti"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Tirisfal-Glades"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-tirisfal-glades/",')
    L.append("]")
    L.append('dungeon = "Tirisfal Glades"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-tirisfal-glades/", "rows:Tirisfal Glades", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = [%s]' % jstr(LEAD))
    L.append("group = false")
    L.append("")
    for st in c.steps:
        luaends = set(d.get("before") for d in st.checks if d.get("log") == "lua" and d.get("before"))
        acts2 = []
        for (d, cm) in st.actions:
            if "mark" in d and d["mark"] in luaends and acts2 and "lua" in acts2[-1][0]:
                acts2.append(({"wait": 1}, "margin: the chunk's line lands before the mark"))
            acts2.append((d, cm))
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        L.append("actions = [")
        for (d, cm) in acts2:
            line = "  %s," % tv(d)
            if "shot" in d:
                line = "  %s, %s," % (tv({"mark": d["shot"]}), tv(d))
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


def add(cid, group, title, steps, est, header, trash_why):
    CARDS.append(Card(cid, group, title, steps, est, header, trash_why))


def main():
    card_ulag()
    card_door()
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
