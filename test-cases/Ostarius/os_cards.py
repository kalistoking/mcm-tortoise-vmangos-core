import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Ostarius/os_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []

sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "os_floor.tsv"), "test-cases/Ostarius/os_cards.py", check=CHECK_ONLY)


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


def wait_for(log, text, within, after=None, mk=None, c=None):
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    if mk:
        d["mark"] = mk
    return A({"wait_for": d}, c)


def until(code, every=1, mx=10, mk=None, sayc=None, c=None):
    d = {"until": code}
    if sayc:
        d["say"] = sayc
    d["every"] = every
    d["max"] = mx
    if mk:
        d["mark"] = mk
    return A(d, c)


def esc(name):
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=0.5, mx=16):
    """Select a unit as a player: re-pick by name until it is the target."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", any_=None, before=None, without=None, premise=False,
      per_caster=False, per_unit=False, mn=None, mx=None, when=None, when_log=None, anchor=None, anchor_log="wire", plus=None, latest=None):
    d = {"expect": text}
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
    if per_caster:
        d["per_caster"] = True
    if per_unit:
        d["per_unit"] = True
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    if latest:
        d["latest"] = latest
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", without=None, before=None, premise=False, any_=None, when=None, when_log=None):
    d = {"forbid": text}
    if any_:
        d["any"] = any_
    if without:
        d["without"] = without
    d["log"] = log
    if after:
        d["after"] = after
    if within is not None:
        d["within"] = within
    if before:
        d["before"] = before
    if premise:
        d["premise"] = True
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


class Step:
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None, ferr=True):
        self.name, self.text, self.actions = name, text, actions
        self.checks = checks or []
        self.control, self.timeout, self.ferr = control, timeout, ferr


def finish(setup, steps):
    """Setup first; every later step starts with a mark sN and ends its checks with the console clause."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + ([FERR(mk)] if st.ferr else [])
        out.append(st)
    return out


def put(path, text):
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


# ==== the place (SHEET 1.2): map 1, the Pedestal of Uldum
MAP = 1
PED_GUID = 17230
NPC_PED = (-9619.19, -2815.02)
BOSS_XY = (-9637.72, -2787.4)
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.list auras`, `.unaura`, `.modify hp` and `.gps` take the server's selection, One")
CLEAR = lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's (the server keeps its own selection: ClearTarget is client-only)")
GM_OFF = [say(".gm off", "One is a player again: the clicks, the walks and the fight are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
GPS_WHY = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"
HOP_WHY = "FALLBACK, a GM hop (SHEET 5.1: the stand, the far side, the way back); the z is the server's floor + 0.25 (os_floor.tsv)"


def hop(pt, wait=4.0):
    x, y, z, what = pt
    return [say(FLOOR.go(MAP, x, y, z, what), HOP_WHY + ": " + what), w(wait)]


ST_GATE = (-9627.3, -2815.05, 11.0, "the gate cards' stand, 8 yd from the pedestal")
ST_STATION = (NPC_PED[0], NPC_PED[1], 9.3, "the pedestal NPC's spot (the boss cards' Setup and Pedestal)")
ST_INTRO = (-9627.2, -2764.6, 11.5, "os-intro's stand, 25 yd from the boss's spot, off its melee and the square")
ST_PHASES = (-9634.7, -2787.4, 7.9, "os-phases' stand, 3 yd from the boss's spot (melee)")
FAR_EMPTY = (-9573.0, -2715.0, 13.8, "110 yd from the pedestal: out of the NPC's 100 yd")
FAR_EVADE = (-9583.1, -2669.1, 47.5, "130 yd from the boss: out of its 120 yd")
NEAR_EVADE = (-9612.5, -2732.8, 20.9, "60 yd from the boss: back in sight")

PLATES = (60102, 60103)
# Pacify Self 19951 (aura 25 MOD_PACIFY on the caster, no duration, no dispel: `tw_world_spell_template.sql`): One's swing is held at
# every push. A `.damage` starts the attacker's melee when he has no victim (`Unit.cpp:926-930`), and the server's next swing check
# (`Unit.cpp:450-528`) either lands a swing on the boss (the edge crossed by it, not by the push: 22 at the b+37 push of run
# w2-20261123-045517) or, One facing away, sends `swing refused: facing` (that run's y0, f0 and q pushes). A pacified attacker gets
# `ATTACK_RESULT_CANT_ATTACK` first (`Unit.cpp:424-425`): no swing and no packet; the swing stop still goes (benilla's stop arm needs control only).
PACIFY = 19951
AURAS = [57000, 57001, 57003, 57005, 16805, 25425, 23918, 27993, 19798, 28293, PACIFY]
CLASS_PED, CLASS_BOSS = "npc_uldum_pedestalAI", "boss_ostariusAI"
ROWS_AI = "CreatureEventAI"
CPP_WORLDS = ["i1", "i2", "w2", "local"]
ROWS_WORLDS = ["i3", "w1"]
MODE_CPP, MODE_ROWS = "Mode C++", "Mode rows"
BOSS_HP = 2376000
EDGE = {"y0": 1663201, "y": 1663199, "f0": 1188001, "f": 1187999, "q": 712799, "m1": 475201, "m2": 451439, "z": 356399}


def lua_block():
    """The card's Lua helpers, one chunk: the record of the system lines, the swing, the gossip reads, the turn-in."""
    return (
        "trtGX = nil trtGY = nil trtGZ = nil trtAX = nil trtAY = nil trtNi = nil trtAi = nil trtHc = nil trtHx = nil trtSwing = nil trtHP0 = nil trtB = nil trtC = {} trtK = {} trtW0 = nil "
        "function trtwatch() if not trtW0 then trtW0 = CreateFrame('Frame') "
        "for _, e in ipairs({ 'CHAT_MSG_SYSTEM', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT' }) do trtW0:RegisterEvent(e) end "
        "trtW0:SetScript('OnEvent', function() "
        "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false else "
        "local m = tostring(arg1) "
        "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
        "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
        "local _, _, ax, ay = string.find(m, '^trace at .* ok .* at ([%-%d%.]+) ([%-%d%.]+) [%-%d%.]+$') if ax then trtAX = tonumber(ax) trtAY = tonumber(ay) end "
        "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
        "local _, _, hx, hc = string.find(m, 'Health %(base%): %d+%. %(max%): (%d+)%. %(current%): (%d+)') if hc then trtHx = tonumber(hx) trtHc = tonumber(hc) end "
        "end end) end return 'os watch' end "
        "function trtd(tag, x, y, lim) if not trtGX then return 'os ' .. tag .. ' ok=no noread end' end local d = math.sqrt((trtGX - x) ^ 2 + (trtGY - y) ^ 2) "
        "if d <= lim then return 'os ' .. tag .. ' ok=yes d=' .. string.format('%.1f', d) .. ' end' end return 'os ' .. tag .. ' ok=no d=' .. string.format('%.1f', d) .. ' end' end "
        "function trtdd(tag, lim) local r = 'no' local d = -1 if trtGX and trtAX then d = math.sqrt((trtGX - trtAX) ^ 2 + (trtGY - trtAY) ^ 2) if d <= lim then r = 'yes' end end "
        "trtK[tag] = r return 'os ' .. tag .. ' near=' .. r .. ' d=' .. string.format('%.1f', d) .. ' end' end "
        "function trtband(tag, x, y, lo, hi) local r = 'no' local d = -1 if trtGX then d = math.sqrt((trtGX - x) ^ 2 + (trtGY - y) ^ 2) if d >= lo and d <= hi then r = 'yes' end end "
        "trtK[tag] = r return 'os ' .. tag .. ' near=' .. r .. ' d=' .. string.format('%.1f', d) .. ' end' end "
        "function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
        "function trtgl(t) local a, v, o, f = 0, 0, 0, 'no' if GossipFrame and GossipFrame:IsVisible() then f = 'yes' "
        "local qa, qv, qo = { GetGossipActiveQuests() }, { GetGossipAvailableQuests() }, { GetGossipOptions() } "
        "a = math.floor(table.getn(qa) / 2) v = math.floor(table.getn(qv) / 2) o = math.floor(table.getn(qo) / 2) end "
        "return 'os gl' .. t .. ' frame=' .. f .. ' act=' .. a .. ' avail=' .. v .. ' opt=' .. o .. ' end' end "
        "function trtgt(t) local x = { GetGossipActiveQuests() } return 'os gt' .. t .. ' title=' .. tostring(x[1]) .. ' end' end "
        "function trtgo(t) local x = { GetGossipOptions() } return 'os go' .. t .. ' option=' .. tostring(x[1]) .. ' end' end "
        "function trtturnin(t) if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
        "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
        "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipActiveQuests() } for i = 1, table.getn(a), 2 do "
        "if string.find(tostring(a[i]), t, 1, true) then SelectGossipActiveQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
        "return 'os helpers'")


def hold_b(secs, c=None):
    """Hold until `secs` seconds after the boss's first sighting (the client's clock, stamped in the Pedestal step)."""
    return until("return trtB ~= nil and GetTime() - trtB >= %g" % secs, every=0.5, mx=int((secs + 45) / 0.5), c=c or "b+%g (the client's clock, stamped at the boss's first sighting)" % secs)


def hold_c(key, secs):
    return until("return trtC.%s ~= nil and GetTime() - trtC.%s >= %g" % (key, key, secs), every=0.5, mx=int((secs + 45) / 0.5),
                 c="%s+%g (the client's clock, stamped right before the push)" % (key, secs))


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def aiinfo_read(what, tag="ai", mx=80):
    return [lua("trtAi = nil return 'os ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=mx, c="the `.npc aiinfo` reply, up to %g s" % (mx * 0.25)), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, tag="ai"):
    return [E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: the `.npc aiinfo` reply came (its class is the mode read, judged by the Mode C++ and Mode rows steps)"),
            E(cls, "chat", any_=[ROWS_AI], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world; the reply prints it mangled, `(N..mod_wboss_ostarius..%sE)`, so the clause reads the plain class name) or %s (the rows world); neither, and the world cannot be judged" % (who, cls, cls, ROWS_AI))]


def npcinfo(tag, c):
    return [lua("trtNi = nil return 'os %s armed'" % tag), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def hp_read(tag, c):
    return [lua("trtHc = nil trtHx = nil return 'os %s armed'" % tag), mark(tag), say(".npc info", c),
            until("return trtHc ~= nil", every=0.25, mx=80, c="the `.npc info` health line, up to 20 s"), w(0.5), mark(tag + "e")]


def one_auras(tag, what):
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: " + what), w(2), mark(tag + "e")]


def sel_auras(tag, what, name):
    """`.list auras` on the picked unit, the Lua line inside the window says whether the client's target is `name` (a lost pick makes the clause n/a, never a read off One)."""
    n = esc(name)
    return [mark(tag), lua("return 'os %s sel=' .. ((UnitName('target') == '%s') and 'yes' or 'no') .. ' end'" % (tag, n),
                           "the read names its unit: the client's target is %s (the server's selection follows it)" % name),
            say(".list auras", "FALLBACK, a GM read: " + what), w(2), mark(tag + "e")]


def sel_when(tag):
    return {"when": ["os %s sel=yes end" % tag], "when_log": "lua"}


def aura_premise(tag, who="One"):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on %s answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged" % who)


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end mark puts one there."""
    return [SELF, w(0.5), say(".gps", GPS_WHY), w(2), mark(mk)]


def swing_off(mk_, mx=8):
    """A `.damage` push starts One's swing on the server; it is stopped again before his first swing lands, and again every 0.5 s while it is on
    (`mx` polls at most: a read due soon after the push caps it)."""
    return [w(0.4), lua("if trtSwing then AttackTarget() return 'os %s sw stop' end return 'os %s sw none'" % (mk_, mk_),
                        "the push started One's swing on the server; it goes off again before his first swing lands"),
            w(0.5),
            until("if trtSwing then AttackTarget() end return not trtSwing", every=0.5, mx=mx,
                  c="the stop again every 0.5 s while the server still has the swing on, at most %d polls (a stop sent while One is stunned never reaches the server)" % mx)]


def unaura_all():
    out = [SELF, w(0.5)]
    for sp in AURAS:
        out += [say(".unaura %d" % sp, "FALLBACK: the aura %d goes (One has it only by this card's fight)" % sp), w(0.4)]
    return out


def attack_forbid(after, before, what, sentries=False):
    """No attacker but the fight's own. With `sentries`, a sentry's `attack start` is allowed too: its first Rain of Fire / Blizzard on a random player
    (`bo:795-808`) puts it in combat with him (run w2-20261123-030249: `attack start by 80939` at the same ms as each first 24669); stunned and rooted (`bo:763`, `bo:772`) it never swings."""
    allow = ["attack start by 80935 ", "attack start by 80938 "] + (["attack start by 80939 "] if sentries else []) + ["attack start by player"]
    who = ("the boss 80935, its constructs 80938 and the sentries 80939 (their cast opens the combat, they never swing) attacks One or Two" if sentries
           else "the boss 80935 and its constructs 80938 attacks One")
    return F("attack start by", "wire", after=after, before=before, without=allow,
             quote="%s: no creature but %s (a hostile near the pedestal is open check 6.9; One's own swing is no attacker)" % (what, who))


# ==== the pedestal gameobject back to ready
# Every card that reaches the boss or Empty leaves the pedestal in use (state 0): the NPC's toggle at 23 s (`bo:1014-1018`) puts a ready
# pedestal in use and nothing in the fight puts it back, so a gate card after it finds a pedestal that takes no click. `.gobject reset`
# (`Commands.cpp:10171-10181`) resets the selected gameobject: `ResetDoorOrButton` (`GameObject.cpp:1516-1524`) returns at once on a
# loot state ready or just deactivated and otherwise turns the object back to ready; `.gobject select` (`Commands.cpp:10086-10114`) makes
# the nearest gameobject within 10 yd the selection, the pedestal at both stands.
# The two modes leave the pedestal in use apart: the module's `UseDoorOrButton` (`bo:1254`, `bo:991-1000`) sets the loot state activated,
# the rows (state 0 and the in-use flag by `SET_GO_STATE` and `MODIFY_FLAGS`: no script command sets a loot state) leave it ready, so a
# bare reset turned the module's pedestal back and left the rows' one in use (runs i2-20261123-094704: `go~ 142343 state 0 -> 1` at the
# reset; w1-20261123-140235: no line). The card first sets the pedestal in use the module's way, from any state (`.gobject set gostate`,
# `.gobject set lootstate`, `Commands.cpp`, the database guid), so the reset takes one path in both modes: in-use flag off, state 1, ready.
def pedestal_reset(tag, what):
    return [mark(tag), say(".gobject set gostate %d 0" % PED_GUID, "FALLBACK, %s: the pedestal 17230 in use (state 0), whatever state it was left in" % what), w(0.5),
            say(".gobject set lootstate %d 2" % PED_GUID, "FALLBACK, %s: the pedestal's loot state activated, as the module's use leaves it, so the reset acts in both modes" % what), w(0.5),
            say(".gobject select 10", "FALLBACK, %s: the pedestal 17230 is the server's gameobject selection (the nearest within 10 yd)" % what), w(1),
            say(".gobject reset", "FALLBACK, %s: the pedestal back to ready: in-use flag off, state 1, loot state ready" % what), w(2), mark(tag + "e")]


def pedestal_checks(tag, premise, what):
    return [E("You changed Loot State of", "chat", after=tag, before=tag + "e", mn=1, premise=premise,
              quote="%s: `.gobject set lootstate` reached the pedestal 17230 (its reply); otherwise the reset finds a ready loot state and does nothing" % what),
            E("17230, Entry 142343", "chat", after=tag, before=tag + "e", mn=1, premise=premise,
              quote="%s: `.gobject select` took the pedestal 17230 (its reply names guid and entry); otherwise the reset hit another gameobject" % what),
            E("go+ 142343 state 1 at", "wire", any_=["go~ 142343 state 0 -> 1 ["], latest="142343 state ", before=tag + "e", premise=premise,
              quote="%s: the pedestal is ready: the wire's last state line of it says state 1, its sighting or the reset's `go~ 142343 state 0 -> 1`" % what)]


# ==== Setup, the shared start
def setup_step(station, what, premise_ids, two=False, quests=()):
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(lua_block(), "the card's Lua helpers: the record of the `.gps`, `.npc info`, `.npc aiinfo` and `.trace at` lines, the swing, the gossip reads, the turn-in, Two's party unit"),
            lua("trtHP0 = UnitHealthMax('player') return trtwatch() .. ' hp0=' .. trtHP0", "the record is armed; One's own health pool is kept for the Restore"),
            SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp); One is the selection, so the command names him"), w(1)]
    # The card's own quests go first, the rewarded status too (`.quest remove`, `Commands.cpp:4179-4185`): a Restore that missed them leaves a
    # rewarded 2946 on the character (run i1-20261123-043638: the watcher was the selection and the three removes answered "Player not found!").
    for qn in quests:
        acts += [say(".quest remove %d" % qn, "FALLBACK, setup: the card's quest state starts empty (One is the selection)"), w(0.5)]
    if two:
        acts += [mark("ts"), say(".bot stay Two", "FALLBACK, setup: the bot holds where the party step left him, beside One at the run's start (a grouped bot on follow runs after its master's `.go xyz`); "
                                 "the card summons him for each of his three jobs"), w(2), mark("tse")]
    acts += hop(station)
    acts += [SELF, w(0.5), lua("trtGX = nil return 'os gps armed'"), mark("p1"), say(".gps", "FALLBACK, a GM read: One's place, the stand's landing"),
             until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3),
             lua("return trtd('p1', %g, %g, 4)" % (station[0], station[1]), "the distance of One's place from the stand"), w(1), mark("p1e")]
    acts += [mark("nn"), say(".npc near 100", "FALLBACK, a GM read: premises: no leftover of another run within 100 yd (the card stops, it does not clean another card's world)"), w(2.5),
             say(".gobject near 100", "FALLBACK, a GM read: the pedestal 17230 stands"), w(2.5)]
    acts += gps_probe("nne")
    acts += pedestal_reset("pr", "setup")
    acts += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, setup: a 500000 pool (it sets health and max): the adds, the sentries and the boss's own hits"), w(1)]
    acts += lread("hp0", "return 'os hp0 max=' .. (UnitHealthMax('player') >= 500000 and 'ok' or 'low') .. ' end'", "the pool is 500000")
    acts += unaura_all() + one_auras("a0", "One's own auras: none of the fight's before the run")
    acts += [CLEAR, w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("os p1 ok=yes", "lua", after="p1", before="p1e", mn=1, premise=True, quote="the stand was reached: One stands within 4 yd of the point; otherwise nothing can be judged"),
           E("17230", "chat", after="nn", before="nne", mn=1, premise=True, quote="the Pedestal of Uldum, gameobject guid 17230, stands (`.gobject near`)"),
           E("entry 80969,", "chat", after="nn", before="nne", mn=1, premise=True, quote="the pedestal target bunny 80969 is alive (`.npc near`, its `entry 80969,`)")]
    for e in premise_ids:
        chk.append(F("entry %d," % e, "chat", after="nn", before="nne", premise=True,
                     quote="no %d stands within 100 yd: a leftover of another run (`.npc near` lists the invisible too; the line's `entry %d,`, never a bare number: its `name` field is a pointer's digits; the card stops, it does not clean another card's world)" % (e, e)))
    chk += pedestal_checks("pr", True, "Setup (an earlier card may have left it in use)")
    chk += [E("os hp0 max=ok", "lua", after="hp0", before="hp0e", mn=1, premise=True, quote="One's pool is 500000; otherwise the fight cannot be survived on the played path"),
            aura_premise("a0")]
    chk += [F("id: %d " % sp, "chat", after="a0", before="a0e", premise=True, quote="One has no aura %d before the run (`.unaura` first)" % sp) for sp in AURAS]
    if two:
        chk.append(E("will stay.", "chat", after="ts", before="tse", mn=1, premise=True,
                     quote="the bot Two took the stay order before One's hop (`.bot stay`, TortoiseBots Party.cpp:445 \"Bot <name> will stay.\"); otherwise he follows One to the boss and cannot judge"))
    chk += [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, the hop to %s, the premises, a 500000 pool, GM off" % what, acts, chk, control=True, timeout=240)


def restore_step(station, extra_acts, quests=(), plates=False, extra_checks=()):
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1)]
    a += hop(station)
    a += extra_acts
    a += pedestal_reset("rp", "cleanup")
    if quests:
        a += [SELF, w(0.5), mark("rq")]
    for qn in quests:
        a += [say(".quest remove %d" % qn, "FALLBACK, cleanup: the card's quest state goes (One is the selection: a creature there answers \"Player not found!\")"), w(0.5)]
    if quests:
        a += [w(0.5), mark("rqe")]
    if plates:
        for p in PLATES:
            a += [say(".additem %d -1" % p, "FALLBACK, cleanup: the plate is taken again"), w(0.5)]
    a += unaura_all()
    a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') return 'os hp restore ' .. trtHP0", "FALLBACK, cleanup: One's own health pool back (`.modify hp`, the value read in the Setup)"), w(1.5)]
    a += lread("hr", "return 'os hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' end'", "One's pool is his own again")
    a += one_auras("ar", "One's own auras after the `.unaura`s")
    a += [mark("rn1"), say(".npc near 100", "FALLBACK, a GM read: what is left of the card within 100 yd"), w(2.5)]
    a += gps_probe("rn1e")
    c = [E("os hr max=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health pool is his own again"), aura_premise("ar")]
    c += [F("id: %d " % sp, "chat", after="ar", before="are", quote="Restore: the aura %d is off One again (`.unaura`; `.list auras`)" % sp) for sp in AURAS]
    if quests:
        c.append(E("Quest removed.", "chat", after="rq", before="rqe", mn=len(quests),
                   quote="Restore: each of the card's %d quests is removed (`.quest remove` answers \"Quest removed.\")" % len(quests)))
    c += pedestal_checks("rp", False, "Restore")
    c += list(extra_checks)
    return Step("Restore", "Restore: the card's quests, plates, auras and pool back as they were, the pedestal ready again; what stands is recorded", a, c, timeout=180)


def mode_steps(cls, who):
    mc = Step(MODE_CPP, "Mode C++: on a C++ world %s runs the module's script (W2)" % who, [],
              [E(cls, "chat", after="ai", before="aie", mn=1,
                 quote="W2: %s answers `.npc aiinfo` with the script's struct %s (printed mangled, `(N..mod_wboss_ostarius..%sE)`: the clause reads the plain class name, a substring of it): the C++ worlds i1 / i2 / w2 / local; on the rows worlds i3 / w1 this step is the expected red" % (who, cls, cls))],
              ferr=False)
    mr = Step(MODE_ROWS, "Mode rows: on a rows world %s runs the EventAI rows (W2)" % who, [],
              [E(ROWS_AI, "chat", after="ai", before="aie", mn=1,
                 quote="W2: %s answers `.npc aiinfo` with CreatureEventAI (the module not loaded, the rows' `ai_name` EventAI): the rows worlds i3 / w1; on the C++ worlds this step is the expected red" % who),
               F(cls, "chat", after="ai", before="aie",
                 quote="W2: and not with the script's struct %s (the module loaded, so the rows are never read)" % cls)], ferr=False)
    return mc, mr


# ==== the gate cards (os-gate, os-gate-horde)
WATCHER = "Stone Watcher of Norgannon"


def watcher_gps(tag, lim, what):
    """The living watcher picked, its place by `.gps` (the server's selection follows the pick), its distance from the pedestal; the echo says whether the pick held."""
    return [pick(WATCHER, every=0.5, mx=16), w(0.5), lua("trtGX = nil return 'os %s armed'" % tag), mark(tag),
            lua("return 'os %s sel=' .. ((UnitName('target') == '%s' and not UnitIsDead('target')) and 'yes' or 'no') .. ' end'" % (tag, WATCHER),
                "the read names its unit: the client's target is a living %s (a corpse or a lost pick makes the clause n/a)" % WATCHER),
            say(".gps", "FALLBACK, a GM read: %s" % what), until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3),
            lua("return trtd('%s', %g, %g, %g)" % (tag, NPC_PED[0], NPC_PED[1], lim), "the distance of the watcher's place from the pedestal NPC's spot"), w(1), mark(tag + "e")]


def gate_card(horde):
    q_lone, q_turn = (40114, 2966) if horde else (40106, 2946)
    ped_obj = {"object": PED_GUID}
    setup = setup_step(ST_GATE, "the stand 8 yd from the pedestal", [80935, 80938, 80939, 80970, 7918], quests=(q_lone, q_turn, 2954))
    walk = A({"walk_to": [-9622.3, -2815.05]}, "One walks to the pedestal as a player does: 3 yd short of it, inside the click's reach")
    mc, mr = mode_steps(CLASS_PED, "the pedestal NPC 80970")
    # Empty comes after the gossip steps: the card's summon starts the NPC without the quest accept's own use of the pedestal (`bo:1195`),
    # so the NPC's toggle at 23 s (`bo:1014-1018`) puts a ready pedestal in use, and a pedestal in use takes no click until the Restore's `.gobject reset`.
    # The NPC is invisible and not selectable to a player (flags_extra 128, unit flag 0x02000000): One is a GM from the summon on, so the pick
    # and `.npc aiinfo` reach it; a GM still counts as a live player for the NPC's 100 yd test, so the 110 yd hop is the test.
    e = [say(".gm on", "FALLBACK, a GM read: One sees the pedestal NPC (a GM sees the invisible and can pick it)"), w(1)]
    e += hop(ST_GATE, 2.0)
    e += [lua("trtC.s = GetTime() return 'os s clock'", "the clock of the summon, stamped right before it"), mark("s"),
          say(".npc summon 80970", "FALLBACK, a GM act: the pedestal NPC at One's stand (the quest accept's summon is not played)"), w(1.5),
          until("if UnitName('target') ~= 'Uldum Pedestal' then TargetByName('Uldum Pedestal', true) return false end return true", every=0.5, mx=8,
                c="the pedestal NPC is picked by name (a GM can: a miss leaves the premise red)"), w(0.5)]
    e += aiinfo_read("the pedestal NPC 80970", mx=24)
    e += [CLEAR, w(0.5)]
    e += hop(FAR_EMPTY)
    e += [until("return trtC.s ~= nil and GetTime() - trtC.s >= 27", every=0.5, mx=100, c="s+27: the pedestal NPC has run its 23 s")]
    e += hop(ST_GATE)
    e += list(GM_OFF) + [w(2), mark("en"), say(".npc near 100", "FALLBACK, a GM read: the boss is not there, the NPC is gone (`.npc near` lists the invisible too)"), w(2.5)] + gps_probe("ene")
    e_chk = aiinfo_checks(CLASS_PED, "the pedestal NPC 80970") + [
             F("seen 80935", "wire", after="s", within=30, quote="N4: no boss in s..s+30 (`bo:1014-1018`: no live player within 100 yd of the NPC at 23 s)"),
             E("go~ 142343", "wire", any_=["go+ 142343 state 0"], after="s+22", within=14, mn=1,
               quote="N4: the pedestal gameobject toggled at 23 s (`bo:1014-1018`): its `go~` in s+22..s+36, or, when One's stream at 110 yd held no pedestal, the pedestal seen again in use (state 0) on the way back"),
             F("entry 80935,", "chat", after="en", before="ene", quote="N4: `.npc near` lists no boss after the 23 s"),
             F("entry 80970,", "chat", after="en", before="ene", quote="N5: `.npc near` lists no pedestal NPC after its 23 s (`bo:1020`; it lists the invisible too, so its absence is the removal)")]
    s_empty = Step("Empty", "Empty: One 110 yd off, the pedestal NPC removes itself and summons no boss, the pedestal gameobject toggles (N4, N5)", e, e_chk, timeout=150)
    # Lone
    a = [say(".quest add %d" % q_lone, "FALLBACK, setup: the quest state is set, not played (the chain's earlier quests are not the subject)"), w(0.5)]
    if not horde:
        for p in PLATES:
            a += [say(".additem %d" % p, "FALLBACK, setup: the plate"), w(0.5)]
    a += [say(".quest complete %d" % q_lone, "FALLBACK, setup: complete, not rewarded"), w(1), walk, w(1),
          A({"click": ped_obj}, "One right-clicks the Pedestal of Uldum with %d complete and no group of 20 (G1)" % q_lone), w(1.5)]
    a += lread("g1", "return trtgl('1')", "G1: the counts of the gossip as One sees it")
    a += [lua("CloseGossip() return 'os close'", "the frame is closed")]
    l_chk = [E("os gl1 frame=yes act=0 avail=0 opt=0 end", "lua", after="g1", before="g1e", mn=1,
               quote="G1: %d complete and not in a group of 20: the pedestal shows its gossip with no quest and no option (`bo:1105-1113`, text 90630); a rows world offers the quest to turn in and the next one (D1)" % q_lone)]
    s_lone = Step("Lone", "Lone: %d complete, no group of 20: no quest, no option (G1)" % q_lone, a, l_chk, timeout=90)
    # Turn-in
    a = [say(".quest remove %d" % q_lone, "FALLBACK, setup: the lone quest goes"), w(0.5), say(".quest add %d" % q_turn, "FALLBACK, setup: Seeing What Happens is set, not played"), w(0.5),
         say(".quest complete %d" % q_turn, "FALLBACK, setup: complete, not rewarded"), w(1), A({"click": ped_obj}, "One right-clicks the pedestal with %d complete (G2)" % q_turn), w(1.5)]
    a += lread("g2", "return trtgl('2')", "G2: the counts") + lread("g2t", "return trtgt('2')", "G2: the title of the active quest")
    a += [mark("tin"), until("return trtturnin('Seeing What Happens') == 'reward'", every=2, mx=12, mk="t",
                             c="One works the dialog of %d to the reward (SelectGossipActiveQuest, CompleteQuest, GetQuestReward)" % q_turn), w(8), mark("tine")]
    a += watcher_gps("g3", 5, "the watcher's place after the turn-in")
    t_chk = [E("os gl2 frame=yes act=1", "lua", after="g2", before="g2e", mn=1, quote="G2: %d complete, not rewarded: the quest menu holds it (`bo:1071-1086`; the default quest giver lists it too)" % q_turn),
             E("title=Seeing What Happens", "lua", after="g2t", before="g2te", mn=1, quote="G2: the active quest is Seeing What Happens (benilla, unverified)"),
             E("Seeing What Happens completed.", "chat", after="tin", before="tine", mn=1, quote="G2: the turn-in is taken: the chat line (benilla, unverified)"),
             E("seen 7918", "wire", after="t+4", within=3.5, per_unit=True, mn=1, mx=1,
               quote="G3: the turn-in brings one Stone Watcher of Norgannon 7918 (the quest's script, data on both modes) in t+4..t+7.5"),
             E("os g3 ok=yes", "lua", after="g3", before="g3e", mn=1, when=["os g3 sel=yes end"], when_log="lua",
               quote="G3: the watcher stands within 5 yd of the pedestal (its `.gps` against (-9619.19, -2815.02); n/a when the pick did not hold a living watcher)")]
    s_turn = Step("Turn-in", "Turn-in: Seeing What Happens (%d) handed in at the pedestal, the Stone Watcher comes (G2, G3)" % q_turn, a, t_chk, timeout=120)
    # Watcher
    # The pedestal is a quest giver with INTERACT_COND (template flags 4): a client takes its click only while the server has set the
    # per-player activate bit, and `GameObject::ActivateToQuest` (`GameObject.cpp:1347-1370`) sets it only for a quest the pedestal can
    # start or one it ends that is open. After the turn-in the pedestal has neither (2977 / 2967 need 2954 rewarded), so the card first
    # takes 2954, the watcher's quest the pedestal also ends, as a player does at the watcher (D28).
    # `.quest add` names the server's selection (`Commands.cpp:4118-4120` -> `Chat.cpp:2363-2374`): after G3's pick it is the watcher, a
    # creature, and the add answers "Player not found!" (runs i1-20261123-043638 04:39:25 and -044021 04:43:09), so One is picked first.
    a = [SELF, w(0.5), mark("qa"),
         say(".quest add 2954", "FALLBACK, setup: The Stone Watcher 2954 is taken, not played (the watcher's quest, ended at the pedestal too: the click needs an open one)"), w(1), mark("qae")]
    if horde:
        a += [A({"click": ped_obj}, "One right-clicks the pedestal while the watcher of the turn-in stands within 10 yd (the Horde guard)"), w(1.5)]
        a += lread("g4a", "return trtgl('4a')", "G4: the counts with the watcher standing") + [lua("CloseGossip() return 'os close'", "the frame is closed")]
    a += [pick("Stone Watcher of Norgannon", every=0.5, mx=16), w(0.5), say(".die", "FALLBACK, a GM act: the watcher dies (a friendly summon; one unit)"), w(2),
          A({"click": ped_obj}, "One right-clicks the pedestal again: the watcher is dead (the living only count)"), w(1.5)]
    a += lread("g4", "return trtgl('4')", "G4: the counts after the watcher's death") + lread("g4o", "return trtgo('4')", "G4: the option's text")
    a += [lua("trtC.w = GetTime() return 'os w clock'", "the clock of the option, set right before the select"), mark("w"),
          lua("SelectGossipOption(1) return 'os select 1'", "One selects the option (G5)"), w(3)]
    a += watcher_gps("g5", 3, "the summoned watcher's place")
    a += [until("return GetTime() - trtC.w >= 63", every=1, mx=90, c="w+63: the watcher's 60 s")] + gps_probe("we")
    w_chk = [E("Quest 2954 added for", "chat", after="qa", before="qae", mn=1, premise=True,
               quote="the setup took: 2954 is open on One (`.quest add` with One the selection), so the pedestal takes the click; otherwise the Watcher step cannot be judged")]
    if horde:
        w_chk += [E("os gl4a frame=yes act=0 avail=0 opt=0 end", "lua", any_=["os gl4a frame=yes act=1 avail=0 opt=0 end"], after="g4a", before="g4ae", mn=1,
                    quote="G4: with the watcher standing within 10 yd the Horde pedestal offers no option (`bo:1088-1092`)")]
    w_chk += [E("opt=1 end", "lua", after="g4", before="g4e", mn=1, quote="G4: after %d rewarded and the watcher dead the pedestal offers one option (`bo:1088-1092`; living watchers only)" % q_turn),
              E("option=Summon Stone Watcher", "lua", after="g4o", before="g4oe", mn=1, quote="G4: the option reads \"Summon Stone Watcher\" (benilla, unverified)"),
              E("seen 7918", "wire", after="w", within=2.5, per_unit=True, mn=1, mx=1, quote="G5: the option summons one Stone Watcher at the pedestal (`bo:1133-1136`), in w..w+2.5"),
              E("os g5 ok=yes", "lua", after="g5", before="g5e", mn=1, when=["os g5 sel=yes end"], when_log="lua",
                quote="G5: the summoned watcher stands within 3 yd of (-9619.19, -2815.02) (`bo:1133-1136`, its `.gps`; n/a when the pick took the first watcher's corpse or none)"),
              E("gone 7918", "wire", after="w+59", within=3.5, mn=1, quote="G5: the summoned watcher is gone after its 60 s (`bo:1133-1136`)")]
    s_watch = Step("Watcher", "Watcher: the option after the turn-in and the watcher's death, the summon and its 60 s (G4, G5)", a, w_chk, timeout=240)
    # Every watcher goes, the corpses too: the turn-in's watcher killed by the Watcher step's `.die` lies as a corpse for its 900 s
    # (TIMED_OR_DEAD_DESPAWN), and the next card's Setup finds `entry 7918,` within 100 yd (runs w2-20261123-082502, w1-20261123-083347, w1-20261123-085347).
    # `.npc delete` on the selection unsummons a temporary summon (`Commands.cpp:10896-10898`); the pick takes a corpse too.
    rw = until("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') trtRW = trtRW + 1 trtRWp = false return false end "
               "if not trtRWp then TargetByName('%s', true) trtRWp = true return false end return true" % (WATCHER, WATCHER), every=1.5, mx=10,
               c="FALLBACK, cleanup: every Stone Watcher, alive or a corpse, is picked by name and deleted (`.npc delete`, one unit each); the loop ends when a pick finds none")
    rest = restore_step(ST_GATE, [CLEAR, lua("trtRW = 0 trtRWp = false return 'os rw armed'"), rw, lua("return 'os rw del=' .. tostring(trtRW) .. ' end'", "the record: how many watchers were deleted"),
                                  CLEAR, w(0.5)],
                        quests=(q_lone, q_turn, 2954), plates=not horde,
                        extra_checks=[F("entry 7918,", "chat", after="rn1", before="rn1e",
                                        quote="Restore: no Stone Watcher 7918 within 100 yd, alive or a corpse (`.npc near` lists the dead too): the next card's Setup takes 7918 as another run's leftover")])
    return setup, [s_lone, s_turn, s_watch, s_empty, mc, mr, rest]


# ==== the boss cards: the Pedestal step shared by os-intro and os-phases
def pedestal_step(stand, stand_what, say_checks):
    # The NPC is invisible to a player (flags_extra 128): One is a GM from the summon to s+19.4, at the NPC's spot, so its says (a say carries
    # about 25 yd) and its Shockwave reach him; GM off before the boss's 23 s (a GM's threat goes offline), then the hop to the stand.
    a = [say(".gm on", "FALLBACK, a GM read: One sees the pedestal NPC and its Shockwave (a GM sees the invisible)"), w(1),
         lua("trtC.s = GetTime() return 'os s clock'", "the clock of the summon"), mark("s"),
         say(".npc summon 80970", "FALLBACK, a GM act: the pedestal NPC at One's spot, the NPC's own (the quest accept's summon is not played)"), w(1),
         until("return trtC.s ~= nil and GetTime() - trtC.s >= 19.4", every=0.2, mx=120, c="s+19.4: the NPC's fourth say heard at its spot")]
    a += list(GM_OFF)
    a += hop(stand, 1.0)
    a += [wait_for("wire", "seen 80935", 30, after="s", mk="b", c="the boss arrives at the NPC's 23 s (the Pedestal step's own fail when it never does: a rows world before the rows exist); b is its mark"),
          lua("trtB = GetTime() return 'os b clock'", "the clock of the boss's first sighting: every later hold hangs on it"),
          pick("Ostarius", every=0.5, mx=16), w(0.5)]
    a += [lua("trtGX = nil return 'os gpsb armed'"), mark("gb"), say(".gps", "FALLBACK, a GM read: the boss's place (the server's selection follows the pick)"),
          until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3),
          lua("return trtd('gb', %g, %g, 3)" % BOSS_XY, "the distance of the picked unit's place from the boss's spot"), w(1), mark("gbe")]
    c = list(say_checks)
    c += [E("spell 25425 by 80970", "wire", after="s+5", within=2.5, mn=1, quote="N2: Shockwave 25425 from the pedestal NPC at its second say (`bo:979`), in s+5..s+7.5 (One a GM beside it: a player is never sent the invisible NPC's casts)"),
          E("seen 80935", "wire", after="s+22", within=2.5, per_unit=True, mn=1, mx=1, quote="N3: one boss in s+22..s+24.5 (`bo:996-1013`): a live player within 100 yd at 23 s"),
          E("os gb ok=yes", "lua", after="gb", before="gbe", mn=1, quote="N3: the picked boss stands within 3 yd of (-9637.72, -2787.4) (`bo:996-1013`; a lost pick reads One's own place and is red)")]
    return Step("Pedestal", "Pedestal: the NPC's four says, its Shockwave and the boss at 23 s (N1-N3)", a, c, timeout=180)


def gone_npc_read(tag):
    """N5 by `.npc near` (it lists the invisible too): the pedestal NPC's guid is never streamed to a player, so no `gone` line can say it left."""
    return [mark(tag), say(".npc near 100", "FALLBACK, a GM read: N5, the pedestal NPC is gone after its 23 s"), w(2.5), mark(tag + "e")]


def gone_npc_check(tag):
    return F("entry 80970,", "chat", after=tag, before=tag + "e",
             quote="N5: the pedestal NPC removes itself at 23 s (`bo:1020`): `.npc near` lists no 80970 after b (the bunny's own line is the chat line inside the window)")


SAYS = [("Initiating unlock sequence", 2, "N1"), ("Plates present, scanning", 6, "N1"), ("Plates authentication complete", 12, "N1"),
        ("Activating Gate Keeper", 19, "N1")]


def intro_card():
    setup = setup_step(ST_STATION, "the pedestal NPC's spot", [80935, 80938, 80939, 80970, 7918])
    says = [E(t, "chat", after="s+%d" % (T - 1), within=2.5, mn=1, quote="N1: the pedestal says \"%s...\" at %d s (`bo:937-994`), in s+%d..s+%.1f (benilla, unverified)" % (t, T, T - 1, T + 1.5))
            for (t, T, _r) in SAYS]
    says += [E("spell 26638 by 80935", "wire", after="s+21", within=5, mn=1, quote="I1: Teleport 26638 on the boss at its arrival (`bo:102-127`), in b-0.5..b+1.5 (read in s+21..s+26: b is the line that ends the wait)"),
             E("Welcome, honored guests", "chat", after="b+1", within=2.5, mn=1, quote="I2: yell 1 at 2 s (`bo:263-274`), in b+1..b+3.5 (benilla, unverified)")]
    ped = pedestal_step(ST_INTRO, "os-intro's stand", says)
    mc, mr = mode_steps(CLASS_BOSS, "the boss 80935")
    # Intro
    a = [hold_b(5), mark("i5"), until("return UnitName('target') == 'Ostarius'", every=0.5, mx=8, c="the boss stays the pick")]
    a += aiinfo_read("the boss 80935")
    a += sel_auras("ia", "the boss's own auras at about b+9: rooted 31366 (it arrives rooted and stunned)", "Ostarius")
    a += [mark("ca"), lua("return 'os ca can=' .. (UnitCanAttack('player', 'target') and 'yes' or 'no') .. ' end'", "P1's contrast: the boss is not attackable in the intro (`UnitCanAttack` nil: the 1.12 client returns 1 or nil)"), w(0.5), mark("cae")]
    a += npcinfo("ni1", "FALLBACK, a GM read: the boss's flags and faction at about b+7 (faction 7 until b+18)")
    a += [hold_b(12.5)] + one_auras("a57", "One's own auras at b+13: Scan of Ostarius 57000 (the stun on its victim)")
    a += gone_npc_read("nn5")
    a += [pick("Ostarius", every=0.5, mx=8), hold_b(19.5)] + npcinfo("ni2", "FALLBACK, a GM read: the boss's faction at b+20 (hostile, 14)")
    a += [hold_b(32), mark("ie")]
    chk = aiinfo_checks(CLASS_BOSS, "the boss 80935") + [
           E("Please wait for the initial scanning", "chat", after="i5+1.5", within=3.5, mn=1, quote="I3: yell at 8 s (`bo:276-281`), read in i5+1.5..i5+5: i5 is b+5 on the client's clock, stamped up to 1.5 s after b, so the window is b+6.5..b+10 at the earliest and b+8..b+11.5 at the latest (benilla, unverified)"),
           E("Curse of the flesh detected", "chat", after="i5+11.5", within=3.5, mn=1, quote="I5: yell at 18 s (`bo:290-296`), read in i5+11.5..i5+15: i5 is b+5 on the client's clock, stamped up to 1.5 s after b, so the window is b+16.5..b+20 at the earliest and b+18..b+21.5 at the latest (benilla, unverified)"),
           E("Gate locked successfully", "chat", after="i5+15.5", within=3.5, mn=1, quote="I6: yell at 22 s (`bo:298-305`), read in i5+15.5..i5+19: i5 is b+5 on the client's clock, stamped up to 1.5 s after b, so the window is b+20.5..b+24 at the earliest and b+22..b+25.5 at the latest (benilla, unverified)"),
           E("Activating defensive system", "chat", after="i5+22.5", within=3.5, mn=1, quote="I8: yell at 29 s (`bo:314-319`), read in i5+22.5..i5+26: i5 is b+5 on the client's clock, stamped up to 1.5 s after b, so the window is b+27.5..b+31 at the earliest and b+29..b+32.5 at the latest (benilla, unverified)"),
           E("go~ 142343", "wire", after="i5+20.5", within=3.5, mn=1, quote="I7: the pedestal gameobject toggled at 27 s (`bo:307-312`), read in i5+20.5..i5+24 (b+25.5..b+29 at the earliest)"),
           aura_premise("ia", "the boss"),
           E("id: 31366 ", "chat", after="ia", before="iae", mn=1, quote="I1: the boss is rooted, id 31366, at b+5 (`bo:102-127`)", **sel_when("ia")),
           E("os ca can=no end", "lua", after="ca", before="cae", mn=1, quote="I1 / P1: the boss is not attackable in the intro (`UnitCanAttack('player', 'target')` false, `bo:144-158`; the contrast of P1)"),
           E("Faction: 7", "chat", after="ni1", before="ni1e", mn=1, quote="I1: the boss arrives with faction 7 (`bo:102-127`; benilla, unverified)"),
           E("id: 57000 ", "chat", after="a57", before="a57e", mn=1, quote="I4: Scan of Ostarius 57000 on its victim at 12 s (`bo:283-288`; triggered: a read of One's auras at b+13)"),
           E("Faction: 14", "chat", after="ni2", before="ni2e", mn=1, quote="I5: the boss is hostile (faction 14) from 18 s (`bo:290-296`), read at b+20 (benilla, unverified)"),
           E("spell 57004 by 80935", "wire", after="i5+15.5", within=3.5, mn=1,
             quote="I6: Target Channel 57004 from the boss at 22 s (`bo:298-305`), aimed at the bunny 80969 (`sst`: the aura is the bunny's, never the boss's own), read in i5+15.5..i5+19 (b+20.5..b+24 at the earliest)"),
           F("spell 57004 by 80935", "wire", after="i5+24", within=3,
             quote="I7: the channel stopped at 27 s (`bo:307-312`, `bo:243-252`): no 57004 hit from the boss in i5+24..i5+27 (b+29..b+32 at the earliest; a running channel hits every 0.05 s)"),
           gone_npc_check("nn5")]
    s_intro = Step("Intro", "Intro: the boss's arrival, five yells, the scan and the channel (I1-I8)", a, chk, timeout=120)
    # Phase 1
    a = [hold_b(34), mark("p34"), hold_b(36.5), pick("Ostarius", every=0.5, mx=8)] + sel_auras("pa", "the boss's own auras at b+37: Defensive Storm 57002", "Ostarius")
    a += [mark("pc"), lua("return 'os pc can=' .. (UnitCanAttack('player', 'target') and 'yes' or 'no') .. ' end'", "P1: the boss is attackable at b+37 (`UnitCanAttack` 1)"), w(0.5), mark("pce")]
    a += [hold_b(40.5), SELF, w(0.5), lua("trtGX = nil return 'os pgps armed'"), mark("pg"), say(".gps", "FALLBACK, a GM read: One's place at b+41 (Summon Player has pulled him to the boss)"),
          until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3),
          lua("return trtd('pg', %g, %g, 6)" % BOSS_XY, "the distance of One's place from the boss's spot"), w(1), mark("pge")]
    a += [hold_b(44.5), SELF, w(0.5), mark("pw"), say(".list auras", "FALLBACK, a GM read: One's own auras at b+45: Harsh Winds 57001 and Mortality Scan 57005 (its 11 s from the scan)"), w(2), mark("pwe"),
          say(".modify hp 500000", "FALLBACK: One's pool again (it sets health and max): the constructs and the storm wear it down"), w(1)]
    a += [hold_b(55), mark("pke")]
    a += [hold_b(64.5), SELF, w(0.5), say(".modify hp 500000", "FALLBACK: One's pool again"), w(1), hold_b(77)]
    chk = [E("Guardians, awaken and smite these intruders", "chat", after="p34", within=2.5, mn=1, quote="P1: the phase 1 yell at 35 s (`bo:369-385`), in b+34..b+36.5 (benilla, unverified)"),
           aura_premise("pa", "the boss"),
           E("id: 57002 ", "chat", after="pa", before="pae", mn=1, quote="P1: Defensive Storm 57002 on the boss at b+37 (`bo:369-385`)", **sel_when("pa")),
           E("os pc can=yes end", "lua", after="pc", before="pce", mn=1, quote="P1: the boss is attackable from phase 1 (`UnitCanAttack('player', 'target')` true at b+37)"),
           E("os pg ok=yes", "lua", after="pg", before="pge", mn=1, quote="P7: One stands within 6 yd of the boss at b+41: Summon Player pulled him (`bo:358-366`)"),
           E("teleport: snapped to", "trt", after="p34+2", within=6, mn=1, quote="P7: Summon Player 26229 on a victim out of melee reach (`bo:358-366`): One's client takes the teleport, its `snapped to` line in p34+2..p34+8 (the spell itself sends no line to its victim; the card makes no hop there)"),
           E("id: 57001 ", "chat", after="pw", before="pwe", mn=1, quote="P2: Harsh Winds 57001 from the storm on One (`st:27631-27632`), read at b+42"),
           E("id: 57005 ", "chat", after="pw", before="pwe", mn=1, quote="K2: Mortality Scan 57005 from a construct on One (`bo:732-737`), read at b+42"),
           E("spell 57005 by 80938", "wire", after="p34+3.5", within=6, mn=1, quote="K2: Mortality Scan 57005 from a construct once it reaches One after its walk from a portal, in p34+3.5..p34+9.5"),
           E("go+ 3000270", "wire", after="p34", within=2.5, per_unit=True, mn=4, mx=4, quote="P3: exactly four Defense Portals at the start (`bo:378`, `bo:446-459`), in b+34..b+36.5; their place inside the square (x -9607..-9563, y -2807..-2763) is a read of the lines' coordinates"),
           E("seen 80938", "wire", after="p34+2", within=3, per_unit=True, mn=4, mx=4, quote="P4: exactly four Gate Constructs, one per live portal (`bo:540-581`), at b+37..b+39: read in p34+2..p34+5, as the hold puts p34 up to a second after b+34"),
           E("seen 80938", "wire", after="p34+14", within=3, per_unit=True, mn=4, mx=4, quote="P4: four more at b+49..b+51 (the waves are 12 s apart in phase 1), read in p34+14..p34+17"),
           E("attack start by 80938 on player", "wire", after="p34+2", within=10, per_caster=True, mn=4, any_=["target 80938 -> player", "start 57005 by 80938 at player"],
             quote="K1: each construct of the first wave goes for the nearest hostile player, One: an attack line, a `target 80938 -> player` line or its Mortality Scan on One from each (`bo:569-578`, `bo:732-737`), "
                   "read in p34+2..p34+12, before the second wave at p34+14: the attack comes in the same packet batch as the sighting (run i2-20261123-070406: all four at p34+2.99), "
                   "but the wire writes a `target` line only for a unit within 60 yd of One and the rows send no attack line at the engage (the construct's melee is off), "
                   "so a construct spawned farther off is proven by its scan once it walked to One (runs i2-20261123-075658: the last first-wave scan at p34+10.4; i3-20261123-084946: p34+9.4)"),
           E("spell 16805 by 80938", "wire", after="p34", anchor="spell 57005 by 80938", plus=10, within=3, mn=1, any_=["aura+ player 16805"],
             quote="K3: Conflagration 16805 on One 11 s after the construct's scan (`bo:715-730`): counted from the first scan's line after p34, in +10..+13"),
           E("aura- player 57005", "wire", after="p34", anchor="spell 57005 by 80938", plus=10, within=3, mn=1,
             quote="K3: the construct takes Mortality Scan off its victim before the Conflagration (`bo:719-722`, `RemoveAurasDueToSpell`), counted from the first scan's line after p34, in +10..+13 (the scan's own 11 s would end it a moment later)"),
           E("go+ 3000270", "wire", after="p34+40", within=2.5, per_unit=True, mn=3, mx=3, quote="P5: the portal wave, exactly three more 40 s after the start (`bo:446-459`), in b+74..b+76.5"),
           F("go+ 3000270", "wire", after="p34+3", within=36.5, quote="P5: none between the start's four and the wave (b+37..b+73.5)"),
           attack_forbid("p34+1", "pke", "Phase 1")]
    s_p1 = Step("Phase 1", "Phase 1: the storm, the portals, the constructs, Summon Player, the scans and the portal wave (P1-P5, P7, K1-K3)", a, chk, timeout=160)
    # Evade
    # No `.gm on` for the hop: GM mode takes One's threat offline (Player.cpp SetGameMaster, setOnlineOfflineState(false)), the boss has no target and the core's
    # evade (Unit.cpp SelectHostileTarget, OnLeaveCombat) runs before the module's 120 yd test, so the yell of P8 would never come. `.go xyz` needs the account's level only.
    # Conflagration 16805 (`bo:715-730`, a confuse, 10 s) on One at the hop: the client landed, the server kept him at the old spot under its
    # confused walk (run i3-20261123-140238: `.go xyz` at 14:06:50.03, One's server place at the stand until the Evade's end; the core's
    # teleport under a confuse, cause open). The aura comes off right before the hop, and the hop is said again 1.2 s later (the same spot:
    # a no-op when the first one held) for a confuse a construct lands in between.
    a = [hold_b(79), SELF, w(0.3), say(".unaura 16805", "FALLBACK: a construct's Conflagration 16805 off One right before the hop (a hop under the confuse did not reach the server's place)"), w(0.3),
         hold_b(80), mark("e")]
    a += hop(FAR_EVADE, 1.2)
    a += hop(FAR_EVADE, 1.8)
    a += [until("return trtB ~= nil and GetTime() - trtB >= 100", every=1, mx=60, c="b+100 (e+20): the boss has evaded")]
    a += hop(NEAR_EVADE, 3.0)
    a += [until("return trtB ~= nil and GetTime() - trtB >= 118", every=1, mx=60, c="b+118 (e+38): past the boss's 30 s")] + gps_probe("ev")
    chk = [E("Hostile units are retreating", "chat", after="e", within=4, mn=1, quote="P8: One a live player 130 yd off (GM off: a GM is no target and the core would evade first): the module's evade yell (`bo:428-435`), in e..e+4 (the hop lands in about 1 s; benilla, unverified)"),
           E("gone 80938", "wire", after="e", within=4, per_unit=True, mn=1, quote="P8: every summon removed: the constructs still seen are gone in e..e+4 (`Cr:3567-3583`)"),
           E("go- 3000270", "wire", after="e", within=4, mn=1, quote="P8: the portals still seen are deleted in e..e+4 (`Cr:3567-3583`)"),
           E("gone 80935", "wire", after="e+29", within=4, mn=1, quote="P9: out of combat and alive, the boss despawns after 30 s (`TS:124-143`), in e+29..e+33")]
    s_ev = Step("Evade", "Evade: no hostile player in 120 yd, the yell, the summons gone, the despawn after 30 s (P8, P9)", a, chk, timeout=200)
    rest = restore_step(ST_STATION, [], extra_checks=[F("entry 80935,", "chat", after="rn1", before="rn1e", quote="Restore: no boss within 100 yd after the despawn")])
    return setup, [ped, mc, mr, s_intro, s_p1, s_ev, rest]


# ==== os-phases
def push_acts(p, pre=None, tail=3.0, jump=True, post=None, probe=False, swing_mx=8):
    """One push: One's pool again, the boss picked, a fresh `.npc info`, a `.damage` of health less the edge; the swing off.
    `probe`: a `.gps` said right after the push (the boss the selection: any reply will do), so a chat forbid of p..p+3 has a chat line inside
    its window (run w2-20261123-040804: Y1's and F1's no-yell forbids at y0 and f0 had none and could not be judged)."""
    edge = EDGE[p]
    a = list(pre or []) + [SELF, w(0.5), say(".aura %d" % PACIFY, "FALLBACK: One pacified (Pacify Self): the push's own swing is held, neither landed nor refused (see PACIFY)"), w(0.4),
                           say(".modify hp 500000", "FALLBACK: the pool again (it sets health and max): the adds and the boss's own hits"), w(1),
                           say(".unaura 16805", "FALLBACK: a construct's Conflagration 16805 off One (`bo:715-730`, 10 s): a swing stop sent while he is incapacitated never reaches the server, "
                               "the push's swing then stays on and is refused for facing when it ends (run w2-20261123-030249: 16805 03:05:21.987-31.953, the refusal 31.986)"), w(0.4),
                           pick("Ostarius", every=0.5, mx=16), w(0.5)]
    a += hp_read("h" + p, "FALLBACK, a GM read: the boss's exact health (no damage reaches it from here to the push)")
    a += [lua("trtC.%s = GetTime() return 'os %s clock'" % (p, p), "the clock of the push, set before the line"), mark(p),
          lua("if not (trtHc and trtHx == %d) then return 'os %s noread' end local n = trtHc - %d "
              "if n < 1 then return 'os %s off n=' .. n .. ' end' end SendChatMessage('.damage ' .. n, 'SAY') return 'os %s sent n=' .. n .. ' end'" % (BOSS_HP, p, edge, p, p),
              "FALLBACK, a GM act: the boss to exactly %d health (a `.damage` of the read health less %d, the boss the selection; one unit, never an area)" % (edge, edge))]
    if probe:
        a.append(say(".gps", GPS_WHY))
    a += list(post or []) + swing_off(p, swing_mx) + [w(tail)]
    return a


def push_ok(p):
    return E("os %s sent" % p, "lua", after=p, within=2, mn=1, premise=True,
             quote="the boss's health was read (`.npc info`, max %d) and the push to exactly %d sent; otherwise the edge cannot be judged" % (BOSS_HP, EDGE[p]))


def pick_two(every=0.5, mx=8):
    """Two selected. The name stays a plain 'Two' in the Lua and the says: the slot renamer makes it the bot's name (never `esc()`)."""
    return until("if UnitName('target') ~= 'Two' then TargetByName('Two', true) return false end return true", every=every, mx=mx, c="Two is the pick")


def say_if_two(cmd, c):
    """A GM command said only while Two is the selection (the pick above may have given up)."""
    return lua("if UnitName('target') == 'Two' then SendChatMessage('%s', 'SAY') return 'os two said' end return 'os two not picked'" % cmd, c)


def two_to(what):
    """Two summoned to One's place and held there; One's place is a GM hop the boss's Summon Player may undo within 3 s (then Two lands beside
    the boss and the gate reads it)."""
    return [say(".summon Two", "FALLBACK, a GM act: the second player at One's place, %s (the SHEET's Pali, here the party's bot)" % what), w(0.3),
            until("local u = trttwo() return u ~= nil and CheckInteractDistance(u, 4) ~= nil", every=0.25, mx=24, c="Two landed within 30 yd of One, at most 6 s"),
            say(".bot stay Two", "FALLBACK: Two holds there (a summon puts a bot on follow, and One leaves at once)"), w(0.5)]


def two_at(hop_act, what):
    """Two placed inside the boss's 3 s gap: One hops; the boss's Summon Player pulls him back at its next 3 s tick (`bo:358-364`: a free-running
    timer, set to 3000 whether or not it casts, on the victim out of melee reach); then the same hop again and `.summon Two` at once, while the next
    tick is still about 3 s away. The pull is read on the client: One within 11 yd of the picked boss again after the hop. The trt line waits for
    the hop's arrival, so the first poll never sees the place before the hop; a tick right after the hop pulls One before that poll (run
    w2-20261123-040804: the hop at 04:10:10.148, the pull at 10.283, the poll never saw him away and ran its 60 polls, 16.7 s), so a first poll
    already within 11 yd is the pull too ('early'). Who is pulled is the victim: One's threat lead (the Portal step's `.damage`) keeps it One."""
    return [pick("Ostarius", every=0.5, mx=8), w(0.3), lua("trtPf = nil return 'os pull armed'"), hop_act, pull_wait(),
            lua("return 'os pull ' .. tostring(trtPf or 'unseen')", "the record: the pull seen (away, then back), early (back at the first poll) or unseen"),
            hop_act] + two_to(what)


def pull_wait():
    """The poll for the pull after a hop (`two_at`): the boss is the pick, and One within 11 yd of it again is the pull."""
    return until("if UnitName('target') ~= 'Ostarius' then return false end if CheckInteractDistance('target', 2) == nil then trtPf = 'seen' return false end "
                 "if trtPf == nil then trtPf = 'early' end return true",
                 every=0.1, mx=24, c="the pull came: One within 11 yd of the boss again after the hop (seen away first, or already back at the first poll); "
                                    "at most 24 polls, each about 0.28 s with the Lua round trip (run w2-20261123-040804), so about 6.5 s: two ticks")


def two_gps(tag, code, what):
    """Two's place by `.gps` (said only while Two is the pick) and the distance test `code` on it."""
    return [pick_two(), w(0.3), lua("trtGX = nil return 'os %s armed'" % tag), mark(tag), say_if_two(".gps", "FALLBACK, a GM read: %s" % what),
            until("return trtGX ~= nil", every=0.25, mx=16, c="the `.gps` reply, up to 4 s"), w(0.2), lua("return " + code, "the distance test on Two's place"), w(0.5), mark(tag + "e")]


def no_boss_hit(after, before):
    """The boss 1 health above an edge (the pushes y0, f0, m1) takes no hit before the next push: a hit then would cross the edge on its own.
    Read as the boss's health on the wire, not as who swings: a bot answers a hit with an `attack start` (Two after Sonic Burst 23918 at q+10.2,
    run w2-20261123-040804) that never lands from his stay, and a hit from anyone spoils the edge alike."""
    return F("hp- 80935", "wire", after=after + "+1", before=before, premise=True,
             quote="the boss's health stays at the push's from %s+1 to the next push (%s): no `hp- 80935` line, so the next push alone crosses the edge "
                   "(each push reads the health anew, so a hit at another time does not matter); otherwise cannot judge" % (after, before))


def kill_gc(stop, every, mx, c):
    """The constructs' `.die` sweep: a live Gate Construct as the pick dies, else the next pick alternates by name (the nearest, a corpse too)
    and the nearest enemy (the live ones, the boss too: never `.die`d, the name is tested first). `stop` is tested after each pick."""
    return until("if UnitName('target') == 'Gate Construct' and not UnitIsDead('target') then trtGn = 0 trtGk = trtGk + 1 SendChatMessage('.die', 'SAY') return false end "
                 "trtGn = trtGn + 1 if math.mod(trtGn, 2) == 1 then TargetByName('Gate Construct', true) else TargetNearestEnemy() end return " + stop,
                 every=every, mx=mx, c=c)


KILL_GC = kill_gc("trtGn >= 8", 0.4, 70,
                c="FALLBACK, a GM act: the constructs die one by one, each picked by name (`.die` on the selection, one unit, never an area; they are the boss's temporary summons): "
                  "the module's cap of 50 alive (`bh:109`, `bo:544-545`) stops every later wave otherwise, and F5 reads the frost waves (run w2-20261123-030249: 50 alive at f-5 s). "
                  "Until eight picks in a row find none alive, at most 28 s")


DAMAGE_WHY = ("FALLBACK, a GM act: One's threat lead (a `.damage` adds its damage as threat, `Commands.cpp:3042`, `Unit.cpp:944-957`; the boss "
              "stays at 99 %, far from the 70 % edge, and the y0 push reads its health anew). The boss's victim is the one Summon Player pulls; "
              "with One under a construct's Conflagration 16805 (a secondary target, `SpellAuras.cpp:6816`) and both players out of the rooted boss's "
              "reach, the top of the threat list is the victim (`ThreatManager.cpp:327-345`). Run w2-20261123-040804: One had hit nothing, Two's "
              "Battle Shout 11551 on One at 04:10:27.775 made Two the victim at the same ms, and the next tick pulled Two from the portal to the boss. "
              "Said at the portal (a GM `.damage` has no range), so the hop lands before the b+38 tick")


def two_at_cleared(hop_act, what):
    """`two_at` with the first construct wave (b+37.5) dead before Two comes, so his open has a calm window. Each construct of a wave attacks the
    player nearest its portal (`bo:540-581`, `FindNearestHostilePlayer`) and its Mortality Scan 57005 stuns from 25 yd and more; a stunned bot's
    open 6477 fails (run w2-20261123-184608: the scan on Two 0.1 s after `u go`). Order: One hops to the portal at about b+36 and takes the threat
    lead there; the b+38 tick pulls him to the boss (the Summon Player timer runs from b+35, every 3 s: pulls seen at b+41.0-41.6 in nine runs);
    at the boss, in melee reach and so never pulled, he kills the wave as it follows him; the next tick (3 s after the pull) is waited out, then
    the same hop and `.summon Two` at once, the tick after still 2-3 s away. The use then comes at about b+42-43.5, and the 5 s open ends before
    the b+49.5 wave, whose portal-side construct would take Two as the nearest player."""
    return ([pick("Ostarius", every=0.5, mx=8), w(0.3), lua("trtPf = nil return 'os pull armed'"), hop_act, say(".damage 20000", DAMAGE_WHY)]
            + swing_off("pa")
            + [pull_wait(),
               lua("trtPt = GetTime() return 'os pull ' .. tostring(trtPf or 'unseen') .. ' at b+' .. string.format('%.1f', trtPt - trtB)",
                   "the record: the pull seen (away, then back), early (back at the first poll) or unseen, and its clock (the next tick is 3 s on)"),
               mark("gk"), lua("trtGn = 0 trtGk = 0 return 'os gk armed'"),
               kill_gc("(trtGk >= 4 and trtGn >= 4) or GetTime() - trtPt >= 3.5", 0.1, 40,
                       "FALLBACK, a GM act: the first wave's four constructs die one by one as they follow One to the boss, each picked by name or "
                       "as the nearest enemy (`.die` on the selection, one unit, never an area; they are the boss's temporary summons), so none is left to "
                       "stun Two at the portal. Until four `.die` and then four picks in a row with none alive, or 3.5 s after the pull (at most 40 polls, "
                       "about 0.28 s each)"),
               lua("return 'os gk dies=' .. tostring(trtGk) .. ' at b+' .. string.format('%.1f', GetTime() - trtB) .. ' end'",
                   "the record: how many `.die` were said (a second one on a construct still dying counts too) and when the sweep ended"),
               until("return GetTime() - trtPt >= 3.15", every=0.1, mx=40,
                     c="the next tick passed: 3.15 s after the pull was read (One at the boss, so not pulled; the tick after is 3 s on)"),
               hop_act] + two_to(what))


def phases_card():
    setup = setup_step(ST_STATION, "the pedestal NPC's spot", [80935, 80938, 80939, 80970, 7918], two=True)
    ped = pedestal_step(ST_PHASES, "os-phases' stand", [])
    # drop the says (not read here): the Pedestal's N1 reads belong to os-intro
    mc, mr = mode_steps(CLASS_BOSS, "the boss 80935")
    # Portal. GM stays off: a GM's threat goes offline and the boss, rooted with nobody to hit, takes the core's evade (SelectHostileTarget) before the module's test.
    a = [pick("Ostarius", every=0.5, mx=8), w(0.5)] + aiinfo_read("the boss 80935") + gone_npc_read("nn5")
    a += [hold_b(34), mark("p34"), pick("Ostarius", every=0.5, mx=8), w(0.5),
          lua("if not trtSwing then AttackTarget() end return 'os pa swing ' .. tostring(trtSwing)", "One swings once the boss is attackable (b+35): the top of the threat list"),
          hold_b(35.6, "b+35.6: the portals stand (b+35.0, `go+ 3000270`), so the hop finds one")]
    a += two_at_cleared(A({"at": {"gameobject_entry": 3000270}, "dist": 1}, "FALLBACK, a GM hop (GM off): One 1 yd from the nearest Defense Portal; its landing is recorded"), "1 yd from the portal")
    a += [mark("u"), lua("trtC.u = GetTime() - trtB return 'os u at b+' .. string.format('%.1f', trtC.u)", "the clock of the use"),
          say(".bot command Two u go", "Two opens the nearest gameobject as a player does (TortoiseBots `u go`: within the interaction distance, else \"I'm too far away\")"), w(1)]
    a += hop(ST_PHASES, 2.0)
    a += two_gps("tp", "trtdd('tp', 3)", "Two's place: within 3 yd of the portal's landing")
    a += [lua("trtK.tpgo = (trtK.tp == 'yes' and trtC.u < 58) and 'yes' or 'no' return 'os u go=' .. trtK.tpgo .. ' end'",
              "the gate: Two stood at the portal and the use came before the wave at b+61.5"), w(3), mark("ue")]
    a += [hold_b(59.5), mark("pw2"), lua("return 'os pw2 go=' .. tostring(trtK.tpgo) .. ' end'", "the gate, inside the wave's window"), w(3.5), hold_b(64), mark("pte")]
    chk = aiinfo_checks(CLASS_BOSS, "the boss 80935") + [gone_npc_check("nn5"),
        F("by 80938 hit on player-", "wire", after="p34", before="u+6", premise=True, any_=["attack start by 80938 on player-", "by 80935 hit on player-"],
          when=["os u go=yes end"], when_log="lua",
          quote="P6's calm window: from p34 (b+34, over 6 s before the use) to u+6 no construct's or boss's spell hits Two (Mortality Scan 57005, a stun; "
                "Conflagration 16805; the boss's 57001) and no construct starts an attack on him (their swings are not on the wire). Two is the wire's only "
                "`player-<guid>` (One is `player`). The open 6477 has a 5 s cast a stun refuses and a hit breaks (run w2-20261123-184608: 57005 on Two 0.1 s "
                "after `u go`); otherwise cannot judge"),
        E("go- 3000270", "wire", after="u", within=8, mn=1, when=["os u go=yes end"], when_log="lua",
          quote="P6: a player who opens a portal closes it: the portal is deleted in u..u+8 (`bo:830-841`, GOOpen; the open's cast time and the bot's reaction); n/a when Two did not stand at it"),
        E("seen 80938", "wire", after="pw2", within=3.5, per_unit=True, mn=3, mx=3, when=["os pw2 go=yes end"], when_log="lua",
          quote="P6: the next wave has one construct fewer: three for the three portals left, not four (`bo:540-581`, `bo:830-841`): the wave of b+61.5 (12 s apart in phase 1, the first at b+37.5) "
                "read in b+59.5..b+63 on the client's clock (stamped up to 1.5 s after b); n/a when the use failed or came after b+58")]
    s_portal = Step("Portal", "Portal: Two opens a portal, the next construct wave is one short (P6)", a, chk, timeout=180)
    # Fire
    a = push_acts("y0", tail=3.5, probe=True) + push_acts("y", tail=2.6)
    # Y2's root is read off the sentries' sighting lines (`seen 80939 ... auras: 31366 [guid]`): a sentry is not selectable, so no client pick
    # reaches it for a `.list auras` (runs w2-20261123-055257, -065743, w1-20261123-085347: the pick never held).
    a += [lua("return 'os fy ok'", "the Fire group is pushed"), mark("sa"), w(2)]
    a += [CLEAR, hold_c("y", 8), lua("trtGn = 0 trtGk = 0 return 'os gc armed'"), KILL_GC, lua("return 'os gc dies=' .. tostring(trtGk) .. ' end'", "the record: how many `.die` were said (a second one on a construct still dying counts too)"),
          CLEAR, hold_c("y", 36), mark("fye")]
    chk = [push_ok("y0"), push_ok("y"),
           F("Fire will burn your corruption", "chat", after="y0", within=3, quote="Y1: no yell at the push to 1663201 (70 % is not below 70 %, `bo:388`)"),
           F("seen 80939", "wire", after="y0", within=3, quote="Y1: no sentry at the push to 1663201 (`bo:388`)"),
           E("Fire will burn your corruption", "chat", after="y", within=2.5, mn=1, quote="Y1: the yell at the push below 70 % (`bo:388-397`), in y..y+2.5 (benilla, unverified)"),
           E("seen 80939", "wire", after="y", within=2.5, per_unit=True, mn=4, mx=4, quote="Y1: exactly four sentries (`bo:615-634`); their fixed spots (`bh:112-118`) are not read: a sentry is not selectable, so no `.gps` names it"),
           E("spell 26638 by 80939", "wire", after="y", within=2.5, mn=1, quote="Y2: Teleport 26638 on a sentry at its arrival (`bo:761-778`), in y..y+2.5"),
           E("31366 [0xf130013c2b", "wire", after="y", within=2.5, per_unit=True, mn=4,
             quote="Y2: each of the four sentries arrives rooted (`bo:761-778`, Root Forever 31366): its sighting line lists the aura, `seen 80939 ... auras: 31366 [guid]` "
                   "(the guid carries the entry, 0x13c2b = 80939), in y..y+2.5; a sentry is not selectable, so the wire's sighting is the read, not `.list auras`"),
           E("spell 24669 by 80939", "wire", after="y", within=35, per_caster=True, mn=4, quote="Y3: each of the four sentries casts Rain of Fire 24669 (`bo:791-815`), a first in 0-8 s"),
           E("spell 24669 by 80939", "wire", after="y", within=35, mn=8, quote="Y3: and a second in 15.5-25 s after its first: eight casts in all in y..y+35 (`bo:791-815`; the frost push waits to y+36 so the last second cast, at y+33 at the latest, is inside)"),
           attack_forbid("y0", "sa", "Fire", sentries=True), no_boss_hit("y0", "y")]
    s_fire = Step("Fire", "Fire: the push below 70 %, the yell, the four sentries and their Rain of Fire (Y1-Y3)", a, chk, timeout=200)
    # Frost: Two at a device (F3, F4), then Two 25 yd from the boss for phase 4 (Q5)
    a = push_acts("f0", tail=3.5, probe=True) + push_acts("f", tail=2.6)
    a += two_at(A({"at": {"gameobject_entry": 3000271}, "dist": 1}, "FALLBACK, a GM hop (GM off): One 1 yd from the nearest Debilitating Device; its landing is recorded"), "1 yd from the device")
    a += two_gps("tf", "trtdd('tf', 8) .. ' ' .. trtdd('tk', 3)", "Two's place: within 8 yd of the device's landing (inside its 10 yd), within 3 yd for the use")
    a += [w(1), mark("dv"), lua("local g = (UnitName('target') == 'Two' and trtK.tf == 'yes') and 'yes' or 'no' return 'os dv go=' .. g .. ' end'",
                                "the gate: Two is the pick and stood inside the device's 10 yd"),
          say_if_two(".list auras", "FALLBACK, a GM read: Two's own auras beside the device: Piercing Cold 57003"), w(2), mark("dve")]
    a += [mark("k"), lua("trtK.kgo = trtK.tk return 'os k go=' .. tostring(trtK.kgo) .. ' end'", "the gate: Two stood within 3 yd of the device's landing (its use needs 5 yd)"),
          say(".bot command Two u go", "Two uses the nearest gameobject, the device, as a player does (TortoiseBots `u go`)"), w(3),
          lua("return 'os k2 go=' .. tostring(trtK.kgo) .. ' end'", "the gate again, inside the deletion's window")]
    a += two_at(hop(ST_INTRO)[0], "25 yd from the boss's spot, for phase 4's Chain Lightning")
    a += hop(ST_PHASES, 2.0)
    a += [w(2.5), mark("ke")]
    a += [SELF, w(0.5), say(".unaura 57003", "FALLBACK: the device's cold off One (he stood beside it for the summon); a new one now would come from 28 yd and more"), w(0.5)]
    a += [hold_c("f", 26)] + one_auras("dz", "One's own auras at f+26, in melee 28 yd and more from every device: no Piercing Cold")
    a += [hold_c("f", 30), mark("fre")]
    dv_when = {"when": ["os dv go=yes end"], "when_log": "lua"}
    chk = [push_ok("f0"), push_ok("f"),
           F("Elusive", "chat", after="f0", within=3, quote="F1: no yell at the push to 1188001 (`bo:400`)"),
           F("go+ 3000271", "wire", after="f0", within=3, quote="F1: no device at the push to 1188001 (`bo:400`)"),
           E("Elusive", "chat", after="f", within=2.5, mn=1, quote="F1: the yell at the push below 50 % (`bo:400-411`), in f..f+2.5 (benilla, unverified)"),
           E("go+ 3000271", "wire", after="f", within=2.5, per_unit=True, mn=4, mx=4,
             quote="F1: exactly four devices at the start (`bo:462-475`, `bo:636-666`), in f..f+2.5; their place on the square's grid is not read (a gameobject takes no `.gps`): the `at` hop lands beside the nearest"),
           E("go+ 3000271", "wire", after="f+19", within=2.5, per_unit=True, mn=4, mx=4, quote="F2: four more 20 s later (`bo:462-475`), in f+19..f+21.5"),
           F("go+ 3000271", "wire", after="f+3", within=15.5, quote="F2: none between the start's four and the wave (f+3..f+18.5)"),
           E("spell 21367 by 80939", "wire", after="f", within=26, mn=1, quote="Y4: the sentries cast Blizzard 21367 in the frost phase (`bo:801-825`), in f..f+26"),
           E("spell 22479 by 80939", "wire", after="f", within=30, mn=1, quote="Y4: Frost Breath 22479 on itself 2.5-3.5 s after a Blizzard (`bo:801-825`)"),
           F("spell 24669 by 80939", "wire", after="f+1", within=25, quote="Y4: no Rain of Fire in the frost phase (`bo:801-825`)"),
           E("seen 80938", "wire", after="f", within=10, per_unit=True, mn=1, quote="F5: a construct wave in f..f+10 (every 10 s in phases 2-3, `bo:437-444`)"),
           E("seen 80938", "wire", after="f+10", within=10, per_unit=True, mn=1, quote="F5: and one more 9-11.5 s after it, in f+10..f+20 (`bo:437-444`)"),
           E("Target unit has ", "chat", after="dv", before="dve", mn=1, quote="F3: the `.list auras` read on Two answers", **dv_when),
           E("id: 57003 ", "chat", after="dv", before="dve", mn=1,
             quote="F3: Piercing Cold 57003 on a live, unstealthed, non-GM player within 10 yd of a device, every 2 s (`bo:866-906`): Two beside it; n/a when Two was not the pick or not within 8 yd of the landing", **dv_when),
           aura_premise("dz"),
           F("id: 57003 ", "chat", after="dz", before="dze", quote="F3: and not on One in melee of the boss, 28 yd and more from every device (`bo:879`, 10 yd), read after the `.unaura` of the cold he took beside the device"),
           E("go~ 3000271", "wire", after="k", within=4, mn=1, when=["os k go=yes end"], when_log="lua",
             quote="F4: a use within 5 yd switches the device off (`bo:853-864`, `SetGoState(GO_STATE_ACTIVE)`), in k..k+4 (the bot's reaction); n/a when Two did not stand within 3 yd of the landing"),
           E("go- 3000271", "wire", after="k+2.5", within=5.5, mn=1, when=["os k2 go=yes end"], when_log="lua",
             quote="F4: and deletes it 3 s later (`bo:893-897`, the check timer set to 3000 at the use), in k+2.5..k+8"),
           attack_forbid("f0", "ke", "Frost", sentries=True), no_boss_hit("f0", "f")]
    s_frost = Step("Frost", "Frost: the push below 50 %, the four devices and the wave, Blizzard, Two's cold beside a device and his use of it (F1-F5, Y4)", a, chk, timeout=260)
    # Melee
    band = "trtband('%s', %g, %g, 15, 30)"
    # The constructs go at q (`bo:165-186`), so a Conflagration 16805 taken before the push is the last: off right after it, the swing stop reaches the
    # server, and the stop's polls are capped so the q+3 read comes before the unroot at q+5 (run w2-20261123-040804: 16805 cast on One at q-0.95,
    # after the push's `.unaura`; the stop polls ran 4 s and the "q+3" read landed at q+6.5, after the `aura-` of 31366 at q+5.13).
    q_post = [w(0.3), SELF, w(0.3), say(".unaura 16805", "FALLBACK: the construct's Conflagration 16805 off One again, now that the constructs are gone"), w(0.3),
              pick("Ostarius", every=0.25, mx=8), w(0.2)]
    a = push_acts("q", tail=0, post=q_post, swing_mx=2)
    a += [hold_c("q", 3)] + sel_auras("ma", "the boss's own auras at q+3: Defensive Storm 57002 off, still rooted 31366", "Ostarius")
    a += [hold_c("q", 7)] + sel_auras("mc", "the boss's own auras at q+7: the root off", "Ostarius")
    a += [hold_c("q", 11.5)] + two_gps("q5a", band % (("q5a",) + BOSS_XY), "Two's place before the first Chain Lightning: 15-30 yd from the boss's spot")
    a += [hold_c("q", 14), mark("cl1"), lua("return 'os cl1 go=' .. tostring(trtK.q5a) .. ' end'", "the gate, inside the first Chain Lightning's window"), w(3)]
    a += [hold_c("q", 26.5)] + two_gps("q5b", band % (("q5b",) + BOSS_XY), "Two's place before the second Chain Lightning")
    a += [hold_c("q", 29), mark("cl2"), lua("return 'os cl2 go=' .. tostring(trtK.q5b) .. ' end'", "the gate, inside the second Chain Lightning's window"), w(3)]
    a += [hold_c("q", 35)] + push_acts("m1", tail=2.0) + [hold_c("q", 42)] + push_acts("m2", tail=2.6) + [mark("mle")]
    cl_any = ["spell 28293 by 80935 miss on player-"]
    chk = [push_ok("q"), push_ok("m1"), push_ok("m2"),
           E("Still you persist", "chat", after="q", within=3, mn=1, quote="Q1: the yell at the push below 30 % (`bo:414-426`), in q..q+2.5 (benilla, unverified)"),
           E("gone 80938", "wire", after="q", within=3, per_unit=True, mn=1, quote="Q1: every construct still seen is gone (`bo:165-186`)"),
           E("gone 80939", "wire", after="q", within=3, per_unit=True, mn=1, quote="Q1: every sentry still seen is gone (`bo:165-186`)"),
           E("go- 3000270", "wire", after="q", within=3, mn=1, quote="Q1: the portals still seen are deleted (`bo:165-186`)"),
           E("go- 3000271", "wire", after="q", within=10, mn=1, quote="Q1: the devices still seen are deleted (`bo:165-186`), in q..q+10 (a device leaves 4-7 s after the portals, run w2-20261123-030249: q+6.5 and q+8.1)"),
           aura_premise("ma", "the boss"),
           F("id: 57002 ", "chat", after="ma", before="mae", quote="Q1: the storm is off the boss at q+3 (`bo:414-426`)", **sel_when("ma")),
           E("id: 31366 ", "chat", after="ma", before="mae", mn=1,
             quote="Q2: still rooted at q+3 (`bo:326-338`, the unroot is the 5 s event); the read is the q+3 one (run w2-20261123-030249: a separate q+4 read landed at q+5.5, after the `aura-` at q+5.15)", **sel_when("ma")),
           F("id: 31366 ", "chat", after="mc", before="mce", quote="Q2: unrooted at q+7 (`bo:326-338`, `bo:235-241`)", **sel_when("mc")),
           E("spell 27993 by 80935", "wire", after="q", within=2.5, mn=1, quote="Q3: Stomp 27993 at once (`bo:480-487`), in q..q+2.5"),
           E("spell 19798 by 80935", "wire", after="q", within=2.5, mn=1, quote="Q3: Earthquake 19798 at once (`bo:480-487`), in q..q+2.5"),
           F("spell 27993 by 80935", "wire", after="m1", within=3, quote="Q3: no second Stomp at the push to 475201 (20 % is no new 10 % step, `bo:480-487`)"),
           E("spell 27993 by 80935", "wire", after="m2", within=2.5, mn=1, quote="Q3: a second Stomp at the push to 451439 (19 %), in +0..+2.5 (`bo:480-487`)"),
           E("spell 19798 by 80935", "wire", after="m2", within=2.5, mn=1, quote="Q3: and a second Earthquake (`bo:480-487`)"),
           E("spell 23918 by 80935", "wire", after="q+9", within=2.5, mn=1, quote="Q4: Sonic Burst 23918 10 s into phase 4 (`bo:490-497`), in q+9..q+11.5"),
           E("spell 28293 by 80935 hit on player-", "wire", after="cl1", within=3, mn=1, any_=cl_any, when=["os cl1 go=yes end"], when_log="lua",
             quote="Q5: Chain Lightning 28293 15 s into phase 4 on a player 15-30 yd off (`bo:499-522`, one pick among the players 15-30 yd off on the ground in line of sight; One in melee is never a candidate): on Two (`player-`), in q+14..q+17; n/a when Two's `.gps` at q+11.5 was out of the band"),
           E("spell 28293 by 80935 hit on player-", "wire", after="cl2", within=3, mn=1, any_=cl_any, when=["os cl2 go=yes end"], when_log="lua",
             quote="Q5: a second 15 s later (a static timer, `bo:519`), in q+29..q+32; n/a when Two's `.gps` at q+26.5 was out of the band"),
           no_boss_hit("m1", "m2")]
    s_melee = Step("Melee", "Melee: the push below 30 %, the summons gone, the unroot, Stomp, Earthquake, Sonic Burst and Chain Lightning on Two (Q1-Q5)", a, chk, timeout=260)
    # Enrage
    zq = lua("return 'os zq ok=' .. ((trtC.q - trtC.f < 39.5) and 'yes' or 'no') .. ' end'",
             "the gate: the frost wave of f+40 never came (q before f+39.5), so the module's device count stands at six")
    a = [mark("zs")] + push_acts("z", tail=2.6, post=[zq]) + [mark("ze")]
    chk = [push_ok("z"),
           E("reactivates all defenses", "chat", after="z", within=3, mn=1, quote="Q6: the emote at the push below 15 % (`bo:524-535`), in z..z+2.5 (benilla, unverified)"),
           E("I will not fail again", "chat", after="z", within=3, mn=1, quote="Q6: the yell (`bo:524-535`), in z..z+2.5 (benilla, unverified)"),
           E("seen 80939", "wire", after="z", within=3, per_unit=True, mn=4, mx=4, quote="Q6: four sentries again (`bo:524-535`)"),
           E("go+ 3000271", "wire", after="z", within=3, per_unit=True, mn=4, quote="Q6: the devices again: at least four (`bo:524-535`)"),
           E("go+ 3000271", "wire", after="z", within=3, per_unit=True, mn=6, mx=6, when=["os zq ok=yes end"], when_log="lua",
             quote="Q6: exactly six: the spawn count is 2 at the start, 4 after f, 6 after f+20 (`bo:111`, `bo:464-471`; the enrage spawns it, `bo:532`); n/a when the melee push came 39.5 s or more after the frost push"),
           E("spell 21367 by 80939", "wire", after="z", within=9.5, mn=1, quote="Q6: the sentries cast Blizzard in z..z+9.5 (`bo:524-535`)")]
    s_enrage = Step("Enrage", "Enrage: the push below 15 %, the emote and the yell, the sentries and the devices again (Q6)", a, chk, timeout=120)
    # Death
    a = [SELF, w(0.5), say(".modify hp 500000", "FALLBACK: the pool again"), w(1), pick("Ostarius", every=0.5, mx=16), w(0.5)]
    a += hp_read("hd", "FALLBACK, a GM read: the boss's exact health for the last push")
    a += [lua("trtC.d = GetTime() return 'os d clock'", "the clock of the last push, set before the line"), mark("d"),
          lua("if not (trtHc and trtHx == %d) then return 'os d noread' end SendChatMessage('.damage ' .. trtHc, 'SAY') return 'os d sent n=' .. trtHc .. ' end'" % BOSS_HP,
              "FALLBACK, a GM act: the rest of the boss's health (the boss the selection; one unit)"),
          hold_c("d", 33), say(".gm on", "FALLBACK: One is a GM for the read, only after d+33: a GM sees a dead creature, so the bunny's `gone` needs him a player until then"), w(1)]
    a += gps_probe("de")
    chk = [E("os d sent", "lua", after="d", within=2, mn=1, premise=True, quote="the boss's health was read and the last push sent; otherwise the death cannot be judged"),
           E("You will bring your own", "chat", after="d", within=3, mn=1, quote="X1: the death yell (`bo:223-233`), in d..d+2.5 (benilla, unverified)"),
           E("gone 80939", "wire", after="d", within=3, per_unit=True, mn=1, quote="X1: every sentry still seen is gone (`bo:223-233`)"),
           E("go- 3000271", "wire", after="d", within=8, mn=1, quote="X1: every device still seen is deleted (`bo:223-233`), in d..d+8 (a device leaves 4-7 s after the portals, run w2-20261123-030249: d+6.7)"),
           E("gone 80969", "wire", after="d+15", within=17, mn=1,
             quote="X1: the bunny 80969 is killed (`bo:231-232`, `SetDeathState(JUST_DIED)`), seen as its corpse's removal: its health stays 1/1, so nothing reaches "
                   "the client at d (run w2-20261123-040804: no 80969 line in d..d+3); a player keeps seeing the corpse until its removal at the respawn time, "
                   "25 s (`Creature.cpp:973-977`, `:2471-2472`; a GM sees the dead, `:2455`), so `gone 80969` in d+15..d+32, One a player until d+33")]
    s_death = Step("Death", "Death: the last push, the yell and the summons gone (X1)", a, chk, timeout=120)
    two_back = [say(".summon Two", "FALLBACK, cleanup: Two back beside One"), w(3), say(".bot follow Two", "FALLBACK, cleanup: Two follows One again, as the party step left him"), w(1), pick_two(), w(0.5)]
    for sp in AURAS:
        two_back += [say_if_two(".unaura %d" % sp, "FALLBACK, cleanup: the aura %d off Two (said only while Two is picked)" % sp), w(0.3)]
    two_back += [mark("rt"), lua("return 'os rt sel=' .. ((UnitName('target') == 'Two') and 'yes' or 'no') .. ' end'", "the read names Two"),
                 say_if_two(".list auras", "FALLBACK, a GM read: Two's own auras after the `.unaura`s"), w(2), mark("rte")]
    rt_when = {"when": ["os rt sel=yes end"], "when_log": "lua"}
    rest = restore_step(ST_STATION, [CLEAR, pick("Ostarius", every=0.5, mx=8), w(0.5),
                                      lua("if UnitName('target') == 'Ostarius' then SendChatMessage('.npc delete', 'SAY') return 'os rb delete' end return 'os rb none'",
                                          "FALLBACK, cleanup: the boss's corpse, a summon of this run, is removed (one unit)"), w(1.5)] + two_back,
                        extra_checks=[F("id: %d " % sp, "chat", after="rt", before="rte", quote="Restore: the aura %d is off Two again (`.unaura`; `.list auras`)" % sp, **rt_when) for sp in AURAS])
    return setup, [ped, mc, mr, s_portal, s_fire, s_frost, s_melee, s_enrage, s_death, rest]


# ==== the cards
class Card:
    def __init__(self, cid, group, title, steps, est, header, expect_fail, party, setup_why, lead):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.header, self.expect_fail, self.party, self.setup_why, self.lead = header, expect_fail, party, setup_why, lead
        self.trash, self.trash_why = ("keep", "what open check 6.9 finds near the pedestal is not read yet; every step with a boss or construct on the wire forbids any other attacker")
        self.timeout = timeout_of(est)
        self.two = False


HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-wboss-ostarius loaded: the pedestal NPC's and the boss's scripts) and on a rows world (rows run: i3 / w1, the module not loaded). "
    "The world picks the mode; the card neither cleans nor switches it. The world proof is W2 (`.npc aiinfo`), judged by two steps: Mode C++ wants the script's struct and Mode rows wants CreatureEventAI (and not the struct); "
    "each is expect-failed on the other mode's worlds (KNOWN FAILS: the mode steps only; no rows bridge). The rows do not exist yet, so on a rows world every clause but the Mode rows step and the Setup premises is red until they land. "
    "Plays like a player: the walk, the clicks and the fight are One's; GM only for the setup (`.gm`, `.god`, `.go` to the stand, the pool), the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`, `.npc near`) and the pushes (`.damage` on the boss alone, never an area; One pacified by `.aura 19951` first, so the push's own swing neither lands nor is refused). "
    "Every other GM line is a FALLBACK, marked where it stands. The client's yell texts and the `.npc info` lines are benilla's and unverified until a first run records them, so every text is a tolerant substring read of the chat log. "
    "No clause waits on a look: every check is a wire, chat, aura, gossip or `.npc info` read. A read of a spawn or a despawn comes after `.gm off` and at least 2 s. ")
CARD_IDS = ["os-gate", "os-gate-horde", "os-intro", "os-phases"]


def not_with(cid):
    others = [x for x in CARD_IDS if x != cid]
    return ("NOT WITH: %s, %s, %s (they share the pedestal spot and its gameobject, the watcher's 10 yd guard and the module's `in progress` test). " % tuple(others) +
            "No global state is touched (no event, no saved variable, no clock): not alone on its world; run them one after another. ")
WHERE = {"os-gate": "ONE", "os-gate-horde": "ORKO"}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Ostarius/os_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Ostarius/SHEET.md (the rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    for ln in wrap_comment("# ", c.lead):
        L.append(ln)
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    for ln in wrap_comment("# ", not_with(c.cid)):
        L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    if c.two:
        L.append('companion = [{ name = "Two", role = "dps" }]   # the party\'s bot; trt\'s "Parta" step brings him in, groups him and puts god mode on him')
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append("trash_why = %s" % jstr(c.trash_why))
    L.append("setup_reason = %s" % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-wboss-ostarius"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = %s" % ("true" if c.cid == "os-phases" else "false"))
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "os"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Ostarius"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-wboss-ostarius/",')
    L.append("]")
    L.append('dungeon = "Ostarius"')
    L.append("depends = [")
    for d in ["core:modules/mod-wboss-ostarius/", "rows:20261119200000", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    if c.two:
        L.append('party = ["%s", "Two"]' % c.party)
        L.append("group = true")
    else:
        L.append('party = ["%s"]' % c.party)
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


GATE_WHY = "the quest states are set by `.quest add` / `.quest complete`: the chain's earlier quests are not the subject"
BOSS_WHY = "the real start is a raid quest accepted at the pedestal by a group of 20 or more; `.npc summon 80970` starts the same pedestal AI, which summons the boss"
LEAD_ONE = "Lead faction: One (Alliance): the boss is hostile to both factions on contested ground. "
LEAD_ORKO = "Lead faction: Orko (Horde): the module's Horde gate branch, 40114 and 2966. "
LEAD_TWO = ("Lead faction: One (Alliance): the boss is hostile to both factions on contested ground; the second player is the party's bot Two "
            "(the SHEET's Pali: a card has one own character, the rest of the party are bots). ")


def build_cards():
    ef = {w_: [MODE_ROWS] for w_ in CPP_WORLDS}
    ef.update({w_: [MODE_CPP] for w_ in ROWS_WORLDS})
    cards = []
    s, st = gate_card(False)
    cards.append(Card("os-gate", "Gate", "Ostarius: the pedestal's gossip and the Stone Watcher (Alliance)", finish(s, st), 190,
                      ["Measures W2, G1-G5, N4, N5 (SHEET 5: Setup; Lone; Turn-in; Watcher; Empty; Mode C++; Mode rows; Restore). "
                       "Empty plays last: the card's `.npc summon` skips the quest accept's own use of the pedestal, so the NPC's toggle at 23 s leaves it in use, and a pedestal in use takes no click (the client refuses it) until a `.gobject reset`: the Setup and the Restore of every card reset it (first set in use the module's way, state 0 and loot state 2, so the reset acts in both modes). "
                       "The pedestal NPC is invisible and not selectable to a player: One is a GM from the summon to the hop back, so the pick and `.npc aiinfo` reach it; N5 is read by `.npc near`. Not played: the raid branch G6-G10 (a group of 20), the lockout G11. "
                       "The Alliance Lone read uses 40106 with the two plates added by `.additem` (taken again in the Restore). "], ef, "One", GATE_WHY, LEAD_ONE))
    s, st = gate_card(True)
    cards.append(Card("os-gate-horde", "Gate", "Ostarius: the pedestal's gossip and the Stone Watcher (Horde)", finish(s, st), 190,
                      ["Measures W2, G1-G5, N4, N5 as os-gate does, with the Horde quests 40114 and 2966 and the 10 yd guard of G4 read with the watcher still standing. "], ef, "Orko", GATE_WHY, LEAD_ORKO))
    s, st = intro_card()
    cards.append(Card("os-intro", "Intro", "Ostarius: the pedestal, the intro and phase 1", finish(s, st), 260,
                      ["Measures W2, N1-N3, N5, I1-I8, P1-P5, P7-P9, K1-K3 (SHEET 5: Setup; Pedestal; Mode C++; Mode rows; Intro; Phase 1; Evade; Restore). "
                       "The boss reads are taken a few seconds later than the SHEET's marks where a read needs a pick first (b+5 for I1); every state read holds in the whole span. "
                       "K3 reads Conflagration on One and the scan's removal 10-13 s after the first scan's own line (a construct scans once it reaches One after its walk); which construct cast it is not on the wire (7.5). "
                       "The pedestal NPC is invisible to a player: One is a GM at its spot from the summon to s+19.4 (its says carry about 25 yd, its Shockwave reaches a GM only), then GM off and the hop to the stand before the boss's 23 s; N5 is read by `.npc near`. "
                       "I6 / I7 read the boss's Target Channel 57004 on the wire (its aura is the bunny's); P7 reads the pull as One's client's teleport (Summon Player sends its victim no spell line). "
                       "Evade: One hops 130 yd off with GM off (a GM's threat goes offline and the core's own evade, without the module's yell, would come first). "], ef, "One", BOSS_WHY, LEAD_ONE))
    s, st = phases_card()
    cards.append(Card("os-phases", "Phases", "Ostarius: the phases, the adds and the death", finish(s, st), 450,
                      ["Measures W2, N3, N5, P6, Y1-Y4, F1-F5, Q1-Q6, X1 (SHEET 5: Setup; Pedestal; Mode C++; Mode rows; Portal; Fire; Frost; Melee; Enrage; Death; Restore); the device read is part of the Frost step. "
                       "TWO PLAYERS: One is the victim (the boss's whole threat list); the party's bot Two plays the SHEET's Pali: he opens a portal (P6), stands beside a device and uses it (F3, F4) "
                       "and stands 25 yd off for Chain Lightning (Q5). Each job: One hops (GM off) 1 yd from the gameobject or to os-intro's stand; the boss's Summon Player "
                       "(every 3 s on a victim out of melee reach, `bo:358-366`) pulls him back; the same hop again and `.summon Two` at once, inside the 3 s gap; `.bot stay Two`, One back to melee "
                       "(run w2-20261123-030249 summoned after the first hop, and the pull won the race twice: Two landed beside the boss and swung at it once phase 4 made it attackable). "
                       "The pull goes to the boss's victim: One takes a threat lead by `.damage 20000` (run w2-20261123-040804: with no lead, Two's Battle Shout made Two the victim and the tick pulled Two). "
                       "Portal: Two comes only after the first construct wave is dead (One at the boss kills it by `.die` between the b+38 pull and the next tick), "
                       "so no construct stuns his 5 s open (run w2-20261123-184608: Mortality Scan on Two 0.1 s after `u go`); the open ends before the b+49.5 wave, "
                       "and a premise makes a hit on Two from b+34 to u+6 cannot judge. "
                       "Two's place is then read by `.gps`, "
                       "and each job's clauses are gated on it: a failed choreography leaves them n/a, never red. "
                       "Fire kills the constructs one by one by `.die` (the module's cap of 50 alive stops the frost waves otherwise, `bh:109`). "
                       "No `.gm on` from the pull to the death: a GM's threat goes offline and the rooted boss takes the core's evade before the module's 120 yd test. "
                       "The Fire group's frost push comes 36 s after the fire push (not 30) so the sentries' second Rain of Fire is read inside Y3's window. "
                       "WORLD: the Portal and Frost hops are `.trace at` (the portals and devices stand at random points): the world needs ServerTrace.Enable = 1 in its conf (w2 has it; i1 and i3 had it off on 2026-11-23, and the run stops at the first hop with \"trace is off\"). "], ef, "One", BOSS_WHY, LEAD_TWO))
    cards[-1].two = True
    return cards


def main():
    cards = build_cards()
    for c in cards:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
    DIRTY.extend(FLOOR.finish())
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:")
            for p in DIRTY:
                print("  " + p)
            sys.exit(1)
        print("up to date: %d cards" % len(cards))
    else:
        print("wrote %d cards%s" % (len(cards), (", changed " + str(len(DIRTY))) if DIRTY else ""))


if __name__ == "__main__":
    main()
