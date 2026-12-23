import math
import os
import re
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Upper-Karazhan-Halls"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Upper Karazhan Halls"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Upper-Karazhan-Halls/uk_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []

sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "uk_floor.tsv"), "test-cases/Upper-Karazhan-Halls/uk_cards.py", check=CHECK_ONLY)

# ---------------------------------------------------------------- TOML writing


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


CHECK_ORDER = ["expect", "forbid", "any", "without", "eyes", "forbid_err", "log", "anchor_on", "anchor_log", "after", "anchor_plus",
               "within", "before", "min", "max", "premise", "literal", "per_unit", "per_caster", "when", "when_log", "latest", "quote"]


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
    """`mk`: the named mark takes the stamp of the line the wait matched, not the frame that saw it."""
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


def walk_to(x, y, c=None):
    return A({"walk_to": [x, y]}, c)


def esc(name):
    """A unit name inside a Lua '...' literal (the slot renamer turns whole-word One / Two / Three into the slot's name)."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=0.5, mx=16):
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n), every=every, mx=mx)


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, premise=False, when=None, when_log=None, per_unit=False):
    d = {"expect": text}
    if any_:
        d["any"] = any_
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
    if per_unit:
        d["per_unit"] = True
    if when:
        d["when"] = list(when) if isinstance(when, (list, tuple)) else [when]
        if when_log:
            d["when_log"] = when_log
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, before=None, any_=None, premise=False):
    d = {"forbid": text}
    if any_:
        d["any"] = any_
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
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name, self.text, self.actions = name, text, actions
        self.checks = checks or []
        self.control = control


SETUP_REASON = ("the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the card's boss, the W2 read of the AI class) and kills nothing")


class Card:
    def __init__(self, cid, group, title, steps, est, header, expect_fail=None, covers="", companion=None, god_off=None, trash_why="",
                 setup_reason=None, lead="One", lead_why=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.lead, self.lead_why = lead, lead_why
        self.header = header
        self.expect_fail = expect_fail or {}
        self.companion = companion or []
        self.god_off = god_off
        self.trash_why = trash_why
        self.setup_reason = setup_reason or SETUP_REASON
        self.timeout = timeout_of(est)
        self.covers = covers


def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause. A step that holds melee
    lets go and stops the swing at its end (the step's end would leave the swing on, unheld, into the next step: refused swings there);
    a later fight step holds again by `rehold`."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        # a melee hold only keeps facing and range: the swing itself is pressed by the player, so every hold is followed by his Attack
        st.actions = [x for a in st.actions for x in ((a, SWING_ON) if a[0].get("melee") is True else (a,))]
        if not any(d.get("melee") is True for d, _ in st.actions):
            st.actions = [(d, cm) for d, cm in st.actions if d.get("melee") is not False and "trtSwing == true" not in str(d.get("until", ""))]
        else:
            last = [d.get("melee") for d, _ in st.actions if "melee" in d][-1]
            if last is True:
                st.actions = list(st.actions) + stop_melee()
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    return out


CARDS = []


COMPANIONS = {"uk-anomalus": ["Two"], "uk-anomalus-zone": ["Two", "Three"], "uk-anomalus-bands": ["Two", "Three"],
              "uk-kruul": ["Mago"], "uk-council-pieces": ["Mago"], "uk-council-rook-dead": ["Mago"]}


def add(*a, **k):
    k.setdefault("companion", COMPANIONS.get(a[0], []))
    CARDS.append(Card(*a, **k))




LUA_LOOT = (
    "trtB = trtB or {} "
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtuse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) return true end "
    "end end return false end "
    "function trtclear(id) local n = trtcount(id) if n > 0 then SendChatMessage('.additem ' .. id .. ' -' .. n, 'SAY') end return 'clear ' .. id end "
    "function trtbase(id) trtB[id] = trtcount(id) return 'base ' .. id end "
    "function trtgot(id) return trtcount(id) - (trtB[id] or 0) end "
    "function trtfree() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "if not GetContainerItemLink(b, s) then n = n + 1 end end end return n end "
    "return 'loot helpers'")
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"

MELEE_ON = A({"melee": True}, "the player holds melee on his target")
MELEE_OFF = A({"melee": False}, "the hold ends")
SWING_ON = lua("return trtswing()", "the player presses Attack on his target: the hold alone does not swing (the swing watch reads it back)")
FACE = A({"face": "target"}, "the player turns to the unit he has selected")
SWING_SETTLE = A({"until": "return trtSwing == true or trtSWT == nil or GetTime() - trtSWT > 2", "every": 0.2, "max": 15},
                 "the swing has reached the client (or none is coming) before the hold ends: `melee = false` then stops it")
SELF = lua("TargetUnit('player') return 'self'", "FALLBACK, a GM line's target: One himself")
CLEAR = lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


def stamp(var):
    return lua("%s = GetTime() return 'stamp %s'" % (var, var), "the card's clock: %s is now" % var)


def hold_until(var, secs, every=0.5, extra=45):
    """Hold the step until `secs` seconds after the stamp `var` (a wait_for cannot place a window; the clock can)."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + extra) / every))


KEEP_HIT = 1500


def keep_hold(var, secs, name, extra=45):
    """A hold that keeps One the boss's victim: a GM hit of KEEP_HIT a second on the boss until `secs` after the stamp. The bots'
    damage would else take his victim slot, and the victim is the one player his picks skip (`ba:46`) or his strikes hit (`bu:143`)."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end return GetTime() - %s >= %g" % (n, n, var, secs),
                 every=1, mx=int(secs + extra), sayc=GM_HIT % KEEP_HIT, face=True,
                 c="FALLBACK: One stays his victim: a GM hit of %d a second (the raid's tank threat) to %g s" % (KEEP_HIT, secs))


class TL:
    """One step's clock: marks and actions at seconds after the stamp `var`. A mark is placed by the clock (a window's edge); the
    windows of a step are read between its marks (a window cannot cross a step, so a later step stamps its own)."""

    def __init__(self, var, pre, anchor=None, keep=None, placed0=False):
        """`anchor` = (text, log, after): the line the stamp's wait_for waited for. The windows are then counted from that line itself
        (`anchor_on`, `anchor_plus`): the stamp lands up to a second or more after it (w2-20261127-112446: 1.16 s), which cut a window's
        lower edge; the clock still places the holds. `keep` = the boss's name: every hold is a keep hold (`keep_hold`)."""
        self.var, self.pre, self.items, self.names = var, pre, [], set()
        self.anchor = anchor
        self.keep = keep
        self.placed0 = placed0  # the mark at t = 0 and the stamp are placed by the card (`join_acts(tl0=...)`)

    def m(self, t):
        name = self.pre + ("%g" % t).replace(".", "p")
        if name not in self.names:
            self.names.add(name)
            if not (self.placed0 and t == 0):
                self.items.append((t, 0, [mark(name)]))
        return name

    def do(self, t, acts):
        self.items.append((t, 1, list(acts)))

    def acts(self):
        out, last = [], None
        for t, _, a in sorted(self.items, key=lambda x: (x[0], x[1])):
            if t != last:
                out.append(keep_hold(self.var, t, self.keep) if self.keep else hold_until(self.var, t))
                last = t
            out += a
        return out


def W(tl, text, lo, hi, quote, mn=1, mx=None, log="wire", **kw):
    if tl.anchor:
        tl.m(lo), tl.m(hi)
        at, alog, aft = tl.anchor
        return E(text, log, anchor=at, anchor_log=alog, after=aft, plus=lo, within=hi - lo, mn=mn, mx=mx, quote=quote, **kw)
    return E(text, log, after=tl.m(lo), before=tl.m(hi), mn=mn, mx=mx, quote=quote, **kw)


def FW(tl, text, lo, hi, quote, log="wire", **kw):
    if tl.anchor:
        tl.m(lo), tl.m(hi)
        at, alog, aft = tl.anchor
        return F(text, log, anchor=at, anchor_log=alog, after=aft, plus=lo, within=hi - lo, quote=quote, **kw)
    return F(text, log, after=tl.m(lo), before=tl.m(hi), quote=quote, **kw)

# ---------------------------------------------------------------- the halls: places, entries, Lua

WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: w2, mod-upper-karazhan-halls loaded: the boss scripts and the spell hooks) and on a rows world "
             "(rows run: w1, the module not loaded: the rows package of the halls). The world picks the mode; the card neither cleans nor switches it. "
             "The Setup records the world: W2 (`.npc aiinfo` at the card's unit says the module's class where the module runs and CreatureEventAI "
             "where the rows do). No step carries an `expect_fail`: every rows item of the SHEET (R1-R19) and every module defect a card reads is fixed, so the "
             "rows must read as the C++ does. Quote keys: SHEET section 1 row ids (G Gnarlmoon, A Anomalus, H Kruul, E Echo, L loot). Marks: pw = the pull's start, "
             "a = the boss's attack start, p = a phase push passed. Windows are read from the boss's attack start line (`anchor_on`) where the "
             "clock is his; where a bot joins late they are read from the card's own stamp. A cast that only has to come is read as `spell <id> by "
             "<entry>` or `start <id> by <entry>`; a cast that is counted is read as its `start` line alone (every cast that is not triggered "
             "sends a start and a launch line, so the two forms together count it twice, `Spell.cpp:3693`). No eyes clauses. Plays like a player: "
             "the melee hold, the bots' own commands; GM only for the setup (the unbind, the hops, `.god`), the reads (`.npc aiinfo`, `.gps`) and "
             "what stands in for the raid: its damage (`.damage` in the spell form, one hit a second, never an area one), its tank threat (a "
             "keep hit of 1500 a second on the boss while a bot fights, so One stays the victim) and its interrupts (`.cast 8042 triggered`). "
             "The walk in from the Lower Karazhan street is a "
             "FALLBACK (`.go creature` into a fresh instance, there is no door), said in each Setup. Do not run between 02:00 and 03:00 (event 152 "
             "makes map-0 console errors).")

STREET = FLOOR.go(0, -11118.5, -2010.8, 47.1, "the Lower Karazhan street: leaves any instance")
UNBIND = ".instance unbind all"
GNA, GNA_E, GNA_G = "Keeper Gnarlmoon", 61939, 2583091
OWL_NEAR = (-11101.1, -1877.6)  # the near Red Owl
OWL_SPOT = (-11112.7, -1880.7)  # 12 yd from the near Red Owl, 33-57 yd from the other three
OWL_GO = FLOOR.go(814, OWL_SPOT[0], OWL_SPOT[1], 165.8, "the place among the owls, 12 yd from the near Red Owl")
ANO, ANO_E, ANO_G = "Anomalus", 61951, 2583092
KRU, KRU_E, KRU_G = "Kruul", 59991, 2583556  # the creature_template name; "Highlord" is only his title
ECH, ECH_E, ECH_G = "Echo of Medivh", 61958, 2583093
GM_HIT = ".damage %d 1 585"  # a GM hit in the spell form
GM_KILL = GM_HIT % 3000000  # the add-sized kill: every add and council piece has under 1.6 M health
# A boss's kill is one hit over his whole max health (the wire's `hp a/b`; the template's health for the ones not read): his max + 1 M.
BOSS_HP = {"Keeper Gnarlmoon": 3739000, "Anomalus": 4289000, "Kruul": 4700000, "Echo of Medivh": 2165150,
           "Ley-Watcher Incantagos": 3412228, "Sanv Tas'dal": 3835051}


def gm_kill(name=None):
    return GM_HIT % (BOSS_HP[name] + 1000000) if name in BOSS_HP else GM_KILL
KRUUL_YELL = "The Legion will burn this world"

LUA_UK = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'CHAT_MSG_SYSTEM' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false elseif event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end end) end return 'watch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtpct(n) if UnitName('target') ~= n or UnitIsDead('target') then ClearTarget() TargetByName(n, true) end "
    "if UnitName('target') ~= n then return 100 end return UnitHealth('target') * 100 / UnitHealthMax('target') end "
    "function trtdead(n) TargetByName(n, true) if UnitName('target') == n and UnitIsDead('target') then return true end return false end "
    "function trtpm(n) for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == n then return 'party' .. i end end "
    "for i = 1, GetNumRaidMembers() do if UnitName('raid' .. i) == n then return 'raid' .. i end end return nil end "
    # The owl kill: a selection is paid after the chunk that made it, so a read in the same chunk still sees the old target and a GM
    # hit said there lands on it. One tick selects (the nearest enemy and the two owl names in turn), the next tick reads the selection
    # and hits a living owl; 16 ticks with no owl end it.
    "function trtkillowl(cmd) local n = UnitName('target') "
    "if n and (n == 'Red Owl' or n == 'Blue Owl') and not UnitIsDead('target') then SendChatMessage(cmd, 'SAY') trtko = 0 return false end "
    "trtko = (trtko or 0) + 1 if trtko > 16 then trtko = 0 return true end "
    "local h = math.floor(trtko / 2) if h * 2 == trtko then TargetNearestEnemy() elseif h - math.floor(h / 2) * 2 == 0 then "
    "TargetByName('Red Owl', true) else TargetByName('Blue Owl', true) end return false end "
    "trtko = 0 "
    "return 'helpers'")


def cast(i, ent):
    """A cast that has to come: its start line (a cast that is not triggered) or its launch line (any cast)."""
    return {"text": "spell %d by %d" % (i, ent), "any_": ["start %d by %d" % (i, ent)]}


def starts(i, ent):
    """A cast that is counted: its start line alone (one per cast that is not triggered; the launch adds a line per target)."""
    return "start %d by %d " % (i, ent)


def start_acts():
    return [mark("s0"), say(".gm on", "FALLBACK, setup: GM for the hops and the reads"), w(1),
            say(".god on", "One cannot die: the fights are read, not survived"), w(1),
            say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible)"), w(0.5),
            lua(LUA_UK, "the card's Lua helpers"), lua("return trtwatch()", "the swing watch is armed"), w(0.5)]


def to_outside(pre_out=()):
    return list(pre_out) + [say(STREET, "FALLBACK, setup: out of any instance, the Lower Karazhan street before the halls"), w(6),
            until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside: a say sent while the client still loads is lost"), w(2),
            mark("ub"), say(UNBIND, "FALLBACK, setup: the next entry is a new instance (there is no door to walk through)"),
            wait_for("chat", "instances unbound: ", 10, after="ub", c="read from the say: the reply can land before the wait's first tick")]


def att(entry):
    return "attack start by %d on " % entry


def hop_to(guid, why, wait=8):
    return [say(".go creature %d" % guid, "FALLBACK, setup: %s" % why), w(wait)]


def ai_read(name, tag=""):
    """W2: a fresh pick of the unit (as a GM), a `.gps` round trip as the barrier, then `.npc aiinfo` waited for."""
    return [CLEAR, pick(name, every=0.5, mx=20),
            mark("gb" + tag), say(".gps", GPS), wait_for("chat", "X: ", 20, after="gb" + tag),
            w(1), mark("ai" + tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s" % name),
            wait_for("chat", "AIName: ", 20, after="ai" + tag), w(0.5), mark("aie" + tag), CLEAR, w(0.5)]


def ai_checks(who, tag=""):
    return [E("AIName: ", "chat", after="ai" + tag, before="aie" + tag, mn=1, premise=True,
              quote="W2: the `.npc aiinfo` reply of %s came (its class is the mode read, in the chat log: the module's class on a C++ world, "
                    "CreatureEventAI on a rows world)" % who)]


def setup_step(text, acts, chk):
    acts = list(acts) + [mark("su")]
    chk = list(chk) + [FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", text, acts, chk, control=True)


def boss_setup(text, guid, name, pre_out=()):
    acts = start_acts() + to_outside(pre_out) + hop_to(guid, "into a fresh instance at the boss's guid %d" % guid) + ai_read(name)
    return setup_step(text, acts, ai_checks(name))


def pull_boss(entry, name, guid, pw="pw"):
    # a pathing boss walks off during the setup's reads: One, still an unseen GM, hops to his live spot again right before the pull
    return hop_to(guid, "One beside the boss again, where he stands now", wait=1) + [
        mark(pw), say(".gm off", "One is a player beside the boss"), w(1), say(".gm visible on"), w(0.5),
        wait_for("wire", att(entry), 30, after=pw, mk="a", c="his sight takes the player; the mark is his attack start"),
        stamp("trtA"), pick(name, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]


def rehold(name, why="the player holds melee on him again: a hold never crosses a step"):
    return [pick(name, every=0.5, mx=16), w(0.5), FACE, A({"melee": True}, why)]


def prem_att(entry, mk_after="pw", within=30, before=None):
    """`before`: the pull's read ends at a mark of the card (the runner holds a step to the end of every `within` window, so a 30 s window
    keeps a step 30 s that has to go on at once)."""
    if before:
        return E(att(entry), "wire", after=mk_after, before=before, mn=1, premise=True, quote="he attacks One (the pull); otherwise cannot judge")
    return E(att(entry), "wire", after=mk_after, within=within, mn=1, premise=True, quote="he attacks One (the pull); otherwise cannot judge")


def stop_melee():
    return [SWING_SETTLE, MELEE_OFF]


def push_to(name, pct, mk=None, dmg=30000, coarse=None, pre=None):
    """His health to below `pct` by GM hits (the spell form), a hit a second. `coarse` = (hit, pct): a bigger hit first, down to that
    percent. `pre`: a mark before the first hit. A phase line comes at the crossing, a hit or two before the loop's own read says so,
    so a phase is read from `pre`, never from the loop's mark."""
    n = esc(name)
    acts = [mark(pre)] if pre else []
    acts.append(pick(name, every=0.5, mx=16))
    if coarse:
        acts.append(until("return trtpct('%s') < %g" % (n, coarse[1]), every=1, mx=40, sayc=GM_HIT % coarse[0], face=True,
                          c="FALLBACK: a GM hit of %d, a second, down to %g %% (the setup of the phase)" % (coarse[0], coarse[1])))
    acts.append(until("return trtpct('%s') < %g" % (n, pct), every=1, mx=90, mk=mk, sayc=GM_HIT % dmg, face=True,
                      c="FALLBACK: a GM hit of %d, a second, until his health is below %g %% (the setup of the phase)" % (dmg, pct)))
    return acts


def kill_to_death(name, mk=None):
    n = esc(name)
    return until("return trtdead('%s')" % n, every=1, mx=20, mk=mk, sayc=gm_kill(name), face=True,
                 c="FALLBACK: one GM hit over his whole health, said until he is dead (the raid's damage; the death is read)")


# ---- the bots (Two, Three, Mago): offline until the pull, then added; Two as the pattern of the Dragonmaw cards

def pre_out_bots(names):
    out = []
    for n in names:
        out += [lua("UninviteByName('%s') return '%s kicked'" % (n, n.lower()),
                    "FALLBACK, setup: %s leaves the group first (the group's instance bind outlives `.instance unbind`)" % n), w(2),
                say(".bot remove %s" % n, "FALLBACK, setup: the bot logs out"), w(4)]
    return out


def party_step(names):
    a = [mark("ps")]
    c = []
    for n in names:
        a += [say(".tele name %s Stormwind" % n, "FALLBACK, setup: %s waits offline in Stormwind until the pull, out of any fight" % n), w(2)]
        c.append(E("(offline) to Stormwind", "chat", after="ps", within=4 + 2 * len(names), mn=1, premise=True,
                   quote="%s is offline in Stormwind before the pull (an online bot follows One to the boss and pulls him early)" % n))
    return Step("Party", "the bots %s wait offline in Stormwind while One stands at the boss" % ", ".join(names), a, c, control=True)


NEAR = ("local u = trtpm('%s') if not u then return 'party=absent' end return 'party=%s near=' .. "
        "((CheckInteractDistance(u, 4) and not (UnitIsDead(u) or UnitIsGhost(u))) and 'yes' or 'no')")
ALIVE = ("local u = trtpm('%s') if not u then return 'party=%s alive=absent' end return 'party=%s alive=' .. "
         "((UnitIsDead(u) or UnitIsGhost(u)) and 'no' or 'yes')")


def alive_acts(names, tag):
    """A read of every bot's life, right before the clauses that need him (a bot that died is read as dead, never as 'near')."""
    return [mark(tag)] + [lua(ALIVE % (n, n, n), "the premise: %s lives" % n) for n in names] + [w(0.5)]


def alive_checks(names, tag, why):
    return [E("party=%s alive=yes" % n, "lua", after=tag, within=4, mn=1, premise=True,
              quote="%s is alive %s; otherwise cannot judge" % (n, why)) for n in names]


def god_acts(names, boss):
    """A bot added again is a fresh, mortal player (`.god on` is a field of the live unit, the Setup's one went with the logout): each one is
    selected by his party unit and told `.god on` as a GM line (the command takes the selected player, else One); One's own selection goes back
    to the boss, since the bots' attack command follows it."""
    a = []
    for i, n in enumerate(names):
        a += [lua("local u = trtpm('%s') if u then TargetUnit(u) end return 'uk god pick %s'" % (n, n),
                  "FALLBACK: %s is selected (a GM line's target)" % n), w(0.7), mark("gd%d" % i),
              lua("if UnitName('target') == '%s' then SendChatMessage('.god on', 'SAY') end return 'uk god %s'" % (n, n),
                  "FALLBACK: %s is god (only with him selected: else the line would hit One)" % n), w(1)]
    a += [mark("gdz")]
    if boss:
        a += [pick(boss), w(0.5)]
    return a


def god_checks(names):
    # each answer is read between its own mark and the next bot's (the reply names no player: an open window would take the next bot's)
    return [E("Mode GOD : [ON]", "chat", after="gd%d" % i, within=5, before="gd%d" % (i + 1) if i + 1 < len(names) else "gdz", mn=1, premise=True,
              quote="%s is god after he logged in again (`.god on` answers `Mode GOD : [ON]`); otherwise a bot that dies to the boss cannot be judged" % n)
            for i, n in enumerate(names)]


def near_premise(name):
    return E("party=%s near=yes" % name, "lua", after="nr", within=5, mn=1, premise=True,
             quote="%s is in the raid and stands beside One after he joined (a raid map takes him only then); otherwise cannot judge" % name)


def join_acts(names, role="dps", extra=None, boss=None, stay=False, tl0=None, near=None):
    """The bots come in: add, group, god, revive, role, wait for them beside One, then the player's own attack command.
    `role`: the server's word (`.bot role` takes tank/healer/dps/clear; the card's companion word "ranged" is the runner's, which sends dps in
    its own Parta step); None sends no role line. `near`: actions read the moment the bots stand beside One, before the stay and the attack
    (they must leave One's selection on `boss` again, since the attack command follows it).
    `tl0` = (stamp var, window prefix): the step's clock starts at the group's mark pt, before the bots stand in the instance (a bot attacks
    on its own the moment it arrives, and the boss answers at once: a window opened after the commands misses it). `stay`: the player's own `.bot stay`
    before the attack (the attack order lifts it again: in combat a ranged bot holds his casting place)."""
    a = []
    for n in names:
        a += [say(".bot add %s" % n, "FALLBACK: the bot logs in and follows One"), w(1)]
    for n in names:
        a += [say(".bot invite %s" % n, "FALLBACK: the group again, a new bind"), w(2)]
    # `.bot invite` makes a party; a raid map takes a non-GM player only in a raid group (MapManager::CanPlayerEnter), else the bot's summon is rejected
    a += [lua("ConvertToRaid() return 'raid asked'", "FALLBACK: the party becomes a raid, so the bots may enter the raid map"), w(2)]
    a += [mark("pt")]
    if tl0:
        a += [stamp(tl0[0]), mark(tl0[1] + "0")]
    a += god_acts(names, boss)
    for n in names:
        a += [say(".revive %s" % n, "FALLBACK"), w(0.5)]
        if role:
            a += [say(".bot role %s %s" % (n, role), "FALLBACK: the bot's role"), w(0.5)]
        for cmd in (extra or {}).get(n, []):
            a += [say(cmd % n, "FALLBACK: the bot's strategy"), w(0.5)]
    for n in names:
        a += [until("local u = trtpm('%s') return u ~= nil and CheckInteractDistance(u, 4) ~= nil" % n, every=1, mx=20,
                    c="the wait for %s beside One (the bot follows One once in the world)" % n)]
    a += [mark("nr")] + [lua(NEAR % (n, n)) for n in names] + list(near or []) + [w(1)]
    if stay:
        for n in names:
            a += [say(".bot stay %s" % n, "the player's own bot command: %s holds where he landed" % n), w(1)]
    for n in names:
        a += [say(".bot attack %s" % n, "the player's own bot command: %s attacks One's target (he must be on the list)" % n), w(0.5)]
    if not tl0:
        a += [stamp("trtJ")]
    return a


# ==== the cards

# ---------------------------------------------------------------- Gnarlmoon
def card_gnarl_moons():
    setup = boss_setup("Setup: a new instance at Keeper Gnarlmoon, the world proof (W2)", GNA_G, GNA)
    tl = TL("trtA", "k", anchor=(att(GNA_E), "wire", "pw"))
    c = [prem_att(GNA_E),
         W(tl, "aura+ player 51081", 0, 1.5, "G1 (`bg:36-50` / 6193901): One, alone, takes the Red Moon 51081 within 1.5 s of his attack start (with one or two players all are Red; "
           "the rows count the players as the C++ does, R1)", mn=1),
         FW(tl, "aura+ player 51080", 0, 6, "G1: no Blue Moon 51080 on One alone")]
    a = pull_boss(GNA_E, GNA, GNA_G) + tl.acts() + stop_melee()
    st = Step("Moons", "One is a player beside Keeper Gnarlmoon and holds melee: he takes the Red Moon, never the Blue", a, c)
    add("uk-gnarlmoon-moons", "Gnarlmoon", "Upper Karazhan Halls: Keeper Gnarlmoon -- the moon on aggro (G1)", finish(setup, [st]), 40,
        ["Measures W2, G1. One alone is the only player: the C++ script gives every player of the first half Red, and the rows "
         "count the players the same way (R1)."])


def card_gnarl_kit():
    setup = boss_setup("Setup: a new instance at Keeper Gnarlmoon, the world proof (W2)", GNA_G, GNA)
    tl = TL("trtA", "k", anchor=(att(GNA_E), "wire", "pw"))
    c = [prem_att(GNA_E)]
    for sid, nm, row in ((51082, "Blood Boil", "G3"), (51084, "Blood Siphon", "G3"), (51083, "Flock of Ravens", "G5"), (51086, "Lunar Shift", "G3")):
        k = cast(sid, GNA_E)
        c.append(W(tl, k["text"], 0, 62, "%s (`bg:106-107` / list 619390): %s %d cast at least once in 60 s" % (row, nm, sid), mn=1, any_=k["any_"]))
    # Lunar Shift has a 5 s cast: its start line comes 5 s before the swap, so the swap is read from the launch line
    c += [E("aura+ player 51080", "wire", anchor="spell 51086 by 61939", anchor_log="wire", after="pw", plus=0, within=2, mn=1,
            any_=["aura+ player 51081"], quote="G4 (`sp:105-130` / 9262020): within 2 s of Lunar Shift's launch One's moon is swapped (a moon aura comes)"),
          E("51085 by 61939", "wire", anchor="spell 51086 by 61939", anchor_log="wire", after="pw", plus=0, within=3, mn=1,
            quote="G4: 51085 on himself after Lunar Shift"),
          E("seen 59999 hp", "wire", anchor="spell 51083 by 61939", anchor_log="wire", after="pw", plus=0, within=4, mn=1,
            quote="G5 (`sp:132-163` / 9262030): a Blood Raven 59999 appears after each Flock of Ravens"),
          E("melee by 59999 on player", "wire", after="pw", before=tl.m(62), mn=1,
            quote="G6 (`bg:118-140` / 5999901): a raven attacks One (a summoned raven is created already engaged: no attack-start line, its swing line on One is the read)")]
    a = pull_boss(GNA_E, GNA, GNA_G) + tl.acts() + stop_melee()
    st = Step("Kit", "One holds melee 60 s: Blood Boil, Blood Siphon, Flock of Ravens, Lunar Shift, the swap, the ravens", a, c)
    # The Red Moon first, then a raven: a raven lives 30 s and a moon about 27.5 s (Lunar Shift's cadence), so a raven seen before the swap may be gone
    # when One turns Red. The hits are Smites cast by the GM command, triggered: a triggered spell skips the caster's stun check, so Blood Siphon's stun
    # cannot hold them back, and each one writes its own hit line (a `.damage` hit writes only the health line, which the raven never shows).
    a = [mark("rb"), wait_for("wire", "aura+ player 51081", 90, after="rb", mk="rr", c="One holds the Red Moon (a Lunar Shift swaps it): only then does a raven take no damage from him"),
         until("TargetByName('Blood Raven', true) return UnitName('target') == 'Blood Raven' and not UnitIsDead('target')", every=0.5, mx=40, mk="rv",
               c="a living raven selected: the one beside One or the next Flock's (20 s at most, inside the Red Moon)"),
         w(0.5), FACE, A({"melee": True}, "One, Red, holds melee on the raven (the swing is pressed after the hold)"), w(1),
         until("return false", every=1, mx=5, sayc=".cast 585 triggered",
               c="FALLBACK: One's hits on the raven: a triggered Smite a second (the raven has 12034 health)"),
         w(3), mark("rz")]
    c = [F("aura+ player 51080", "wire", after="rr", before="rz", premise=True, quote="One keeps the Red Moon through the hits (no Lunar Shift swaps him to Blue); otherwise cannot judge"),
         E("spell 585 by player hit on 59999", "wire", after="rr", before="rz", mn=2, premise=True,
           quote="One's Smites hit the raven (two or more in the window); otherwise cannot judge"),
         F("hp- 59999 ", "wire", after="rr", before="rz",
           quote="G6 (`bg:129-133` / 5999901): a raven takes no damage from a player with the Red Moon: its health never drops under One's hits")]
    st2 = Step("Raven", "One, Red, hits a Blood Raven: it loses no health", a, c)
    add("uk-gnarlmoon-kit", "Gnarlmoon", "Upper Karazhan Halls: Keeper Gnarlmoon -- his kit, Lunar Shift, the ravens (G3-G6)", finish(setup, [st, st2]), 190,
        ["Measures G3-G6. His spell list is judged as a count over a..a+60 (the timers wait while he casts or chases), never as a gap. The raven's "
         "zero damage (G6) is read as its health under One's Smites: One holds the Red Moon alone, so no `hp-` line of a raven may come. The Raven step "
         "waits for the next Red Moon (up to 55 s after the Kit step), then for a living raven."])


def push_gate(name, pct, gate, mk, pre, dmg=30000):
    """The push to a phase gate by GM hits, a hit a second, that ends at `pct` or when his health stops falling under `gate` percent: past the
    gate Worgen Dimension makes him immune (school immunity), so no later hit lands and the read of `pct` would wait out the whole loop."""
    n = esc(name)
    code = ("local p = trtpct('%s') if p < %g then return true end local h = UnitHealth('target') "
            "if p < %g and h == trtHP then trtSt = trtSt + 1 else trtSt = 0 end trtHP = h return trtSt >= 2" % (n, pct, gate))
    return [mark(pre), pick(name, every=0.5, mx=16), lua("trtHP = nil trtSt = 0 return 'push reset'", "the stall count of the push starts again"),
            until(code, every=1, mx=90, mk=mk, sayc=GM_HIT % dmg, face=True,
                  c="FALLBACK: a GM hit of %d, a second, until his health is below %g %% or has stopped falling under %g %% (immune in the Dimension)" % (dmg, pct, gate))]


def owl_phase(tag, pct, gate, row):
    """A push under `pct`: Worgen Dimension on him, four owls, the Gaze, the owls killed one by one, the dimension gone."""
    # the owls stand 45-80 yd from the boss's spot and Owl Gaze reaches 20 yd: One walks among them (12 yd from the near Red Owl, every owl
    # inside 60 yd, so each one's health line is written), then waits for the first Gaze on him
    a = push_gate(GNA, pct, gate, mk="p" + tag, pre="pb" + tag) + [mark("o" + tag),
         say(OWL_GO, "FALLBACK: One is put among the owls by `.go xyz` (Blood Siphon 51084 stuns him, a walk is blocked at 0 yd; the teleport is a GM command "
                     "that a stun and the GM flag do not stop), 12 yd from the near Red Owl: inside the Gaze's 20 yd"),
         w(1), lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self'", "FALLBACK, a GM line's target: One himself (the last `.gps` read cleared)"),
         w(0.7), mark("og" + tag), say(".gps", "FALLBACK, a GM read: One's place"), wait_for("chat", "X: ", 20, after="og" + tag), w(0.5),
         lua("if not (trtGX and trtGY) then return 'uk og%s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
             "if d <= 20 then return 'uk og%s ok d=' .. string.format('%%.1f', d) end return 'uk og%s off d=' .. string.format('%%.1f', d)"
             % (tag, OWL_NEAR[0], OWL_NEAR[1], tag, tag), "One's distance to the near Red Owl (the Gaze reaches 20 yd)"),
         w(8), mark("ow" + tag),
         until("return trtkillowl('%s')" % GM_KILL, every=0.6, mx=80,
               c="FALLBACK: the owls one by one: a tick selects, the next one hits the selected living owl with one GM hit over its health "
                 "(never an area hit), until no owl is found in 16 ticks"),
         w(2), mark("ok" + tag)]
    c = [E("aura+ 61939 51096", "wire", after="pb" + tag, before="o" + tag, mn=1,
           quote="%s (`bg:53-66`, `bg:92-104`): Worgen Dimension 51096 on him when his health passes the gate (read from the push's start: "
                 "the crossing comes a hit or two before the push stops)" % row),
         E("seen 59997 hp", "wire", after="pb" + tag, before="o" + tag, mn=4, any_=["seen 59998 hp"],
           quote="%s: four owls (Red 59997, Blue 59998) appear at the gate" % row),
         E("uk og%s ok" % tag, "lua", after="og" + tag, within=25, mn=1, premise=True,
           quote="One stands within 20 yd of the near Red Owl (`.gps` on him against the owl's spot: the Gaze's range); otherwise cannot judge"),
         E("51087 by 5999", "wire", after="o" + tag, before="ow" + tag, mn=1,
           quote="G10 (base EventAI 5999701-03): an owl casts Owl Gaze 51087 (every 3 s)"),
         E("aura+ player 51080", "wire", anchor="aura- player 51087", anchor_log="wire", after="o" + tag, plus=0, within=1, mn=1,
           any_=["aura+ player 51081"],
           quote="G11 (`sp:165-188` / 9263003-05): when the first Owl Gaze on One runs out his moon is swapped (a moon aura comes within 1 s)"),
         # the wire writes an owl's `hp-` line only within 60 yd of One: a dead owl is also counted by its `gone` line (no range filter). The
         # owls are timed summons of 60 s and `gone` also comes for that despawn, which ends the Dimension too: both reads close 55 s after the
         # first owl showed, so only a death by the GM hits counts
         E("hp- 59997 0/", "wire", anchor="seen 59997 hp", anchor_log="wire", after="pb" + tag, plus=0, within=55, before="ok" + tag, mn=4,
           premise=True, per_unit=True, any_=["hp- 59998 0/", "gone 59997 ", "gone 59998 "],
           quote="the four owls are dead inside their 60 s, one by its health line or its `gone` line (the GM hits landed); otherwise cannot judge"),
         E("aura- 61939 51096", "wire", anchor="seen 59997 hp", anchor_log="wire", after="pb" + tag, plus=0, within=55, before="ok" + tag, mn=1,
           quote="G9 (`bg:68-85` / 6193904): Worgen Dimension is off again after the owls died, inside their 60 s (the 60 s edge itself is not read)")]
    return a, c


def card_gnarl_intermission():
    setup = boss_setup("Setup: a new instance at Keeper Gnarlmoon, the world proof (W2)", GNA_G, GNA)
    a = pull_boss(GNA_E, GNA, GNA_G) + [w(3)] + stop_melee()
    st1 = Step("Pull", "One is a player beside Keeper Gnarlmoon and holds melee a moment", a, [prem_att(GNA_E)])
    a, c = owl_phase("1", 65, 66.7, "G7")
    st2 = Step("First", "His health goes under 66.6 %: Worgen Dimension, four owls, the Gaze; the owls die one by one, the dimension ends", a, c)
    a, c = owl_phase("2", 32, 33.4, "G8")
    st3 = Step("Second", "His health goes under 33.3 %: the same again", a, c)
    add("uk-gnarlmoon-intermission", "Gnarlmoon", "Upper Karazhan Halls: Keeper Gnarlmoon -- the two intermissions, the owls, the Gaze (G7-G11)",
        finish(setup, [st1, st2, st3]), 170,
        ["Measures G7-G11. The pushes go to 65 % and 32 % but stop at the gate: Worgen Dimension makes him immune, so a push that is still going stops when his health no longer falls under 66.7 / 33.4 % (the rows gate below 66.6 and 33.3 in tenths of a percent, as the C++, R2). The edge itself is not "
         "read: a GM hit a second cannot stop at a chosen tenth. The phase lines "
         "are read from the push's start mark. The owls enrage at 60 s: they are killed inside it, so the 60 s edge of G9 (a C++ defect) is not "
         "read; the owl kills are one GM hit each, never an area one. G10/G11: One is put among the owls by `.go xyz` (a walk is blocked: Blood Siphon stuns him; 12 yd from the near Red Owl: the Gaze reaches 20 yd), his place read by `.gps` as a premise, and waits 9 s there, so the first Owl Gaze on him runs out "
         "(4 s cast, 2.5 s aura) and his moon is swapped before the kills."])

def loot_pass(click, why, first=True, pre=()):
    ck = {"click": click} if first else {"click": click, "no_service": "continue"}
    if not first:
        why += " again (an emptied corpse or chest has nothing to open: the click goes on, trt.log `click no-service on`)"
    # The auto loot takes the plain rows of a window open and stops at its first bind-on-pickup row: LOOT_BIND_CONFIRM for that row,
    # the rest of the sweep skips every later bind-on-pickup row (benilla `ui_loot/calls.rs` sweep_rows / Then::SweepRest, `0x4c21c2`),
    # and LootSlot confirms only that pending row (`calls.rs` confirm, `0x4c27c0`). One bind-on-pickup item per open: a pass per such
    # row (w2-20261127-133319, w1-20261127-130205: five of them, the Head the fourth, three passes took three).
    return list(pre) + [A(ck, why), w(1),
            lua("trtll = nil local n = GetNumLootItems() if not n or n < 1 then return 'loot=none' end local ids = '' for i = 1, n do "
                "local _, _, id = string.find(tostring(GetLootSlotLink(i)), 'item:(%d+)') ids = ids .. ' ' .. (id or 'money') end "
                "return 'loot=' .. n .. ':' .. ids", "the rows of the window, by item id"),
            until("local n = GetNumLootItems() or 0 local left = 0 for i = 1, n do if LootSlotIsItem(i) or LootSlotIsCoin(i) then left = left + 1 "
                  "LootSlot(i) end end if trtll and left < trtll then return true end trtll = left return left == 0", every=0.5, mx=8,
                  c="the pending bind-on-pickup row confirmed, as a player answers the confirm; over once a row went"),
            w(0.5), lua("CloseLoot() return 'closed'"), w(0.5)]


def loot_acts(click, why, passes=6, pre=()):
    a = [lua(AUTO_LOOT % ("1", "1"), "auto loot on")]
    for i in range(passes):
        a += loot_pass(click, why, first=(i == 0), pre=pre)
    return a + [lua(AUTO_LOOT % ("0", "0"), "auto loot back")]


def base_acts(ids):
    return [lua(LUA_LOOT, "the card's item helpers")] + [lua("return trtbase(%d)" % i, "the base count of %d" % i) for i in ids]


def corpse_hop(guid, why):
    return [say(".go creature %d" % guid, "FALLBACK: %s" % why), w(4)]


# ---------------------------------------------------------------- Erennius loot


# ---------------------------------------------------------------- Anomalus
ANO_BOT_X = {"Two": [".bot strategy -protection %s", ".bot strategy +arms %s"], "Three": [".bot strategy -protection %s", ".bot strategy +arms %s"]}


def ano_setup(names):
    return boss_setup("Setup: the bots leave the group, a new instance at Anomalus, the world proof (W2)", ANO_G, ANO, pre_out=pre_out_bots(names))


def card_anomalus():
    setup = ano_setup(["Two"])
    party = party_step(["Two"])
    tl = TL("trtA", "k", anchor=(att(ANO_E), "wire", "pw"))
    c = [prem_att(ANO_E)]
    for sid in (51100, 51102, 51107):
        k = cast(sid, ANO_E)
        c.append(FW(tl, k["text"], 0, 12, "A4 (`ba:39-55` / target 5): One alone, the only player on his list, gets none of Overload, Unstable Magic, Prison (a..a+12)",
                    any_=k["any_"]))
    a = pull_boss(ANO_E, ANO, ANO_G) + tl.acts()
    st1 = Step("Alone", "One is a player beside Anomalus and holds melee 12 s: no spell of his three is cast", a, c)
    tj = TL("trtJ", "j", anchor=None, keep=ANO, placed0=True)
    k2, k3 = cast(51102, ANO_E), cast(51107, ANO_E)
    c = god_checks(["Two"]) + [
         E("party=Two near=yes", "lua", after="nr", before="nrz", mn=1, premise=True, quote="Two is alive and stands beside One before he attacks; otherwise cannot judge"),
         W(tj, "spell 51100 by 61951 hit on player-", 0, 22, "A1 (`ba:29`, `ba:62-67` / 6195101): with Two on his threat list Arcane Overload 51100 is cast on Two (its timer was due, so within the first "
           "seconds: read from the group's mark, before Two stands in the instance, his own attack comes with his arrival)", mn=1),
         W(tj, "spell 51101 by player-", 0, 45, "A5 (`sp:38-49` / 9263002): when Overload ends (15 s) Arcane Dampening 51101 is on Two (his own triggered cast, or its aura line)",
           mn=1, any_=[" 51101 x1 ["]),
         W(tj, "spell 51099 ", 0, 45, "A5 (`sp:52-69` / `uab:32`): Arcane Bomb 51099 is cast at the removal and hits One within 5 yd of Two", mn=1),
         FW(tj, k3["text"], 0, 45, "A3 (`ba:46` / condition 10814003): no Arcane Prison 51107 while Two, the only player he may pick, holds Overload and then "
            "Dampening (15 s + 45 s; Overload's turn comes first when both are due, so Prison waits for a second player)", any_=k3["any_"]),
         FW(tj, k2["text"], 0, 45, "A2 (`ba:46` / condition 10814003): no Unstable Magic 51102 either while Two holds Overload or Dampening", any_=k2["any_"])]
    a = join_acts(["Two"], extra=ANO_BOT_X, boss=ANO, tl0=("trtJ", "j")) + [w(1), mark("nrz")] + tj.acts() + alive_acts(["Two"], "al")
    c += alive_checks(["Two"], "al", "at the end of the 45 s (god: the Arcane Aura cannot kill him)")
    st2 = Step("Two", "Two attacks and is on his threat list: Overload, Dampening and the Bomb land on Two and near him; Prison and Unstable Magic wait",
               rehold(ANO) + a, c)
    add("uk-anomalus", "Anomalus", "Upper Karazhan Halls: Anomalus -- the picks, Overload, Dampening, the Bomb (A1, A3-A5)",
        finish(setup, [party, st1, st2]), 80,
        ["Measures W2, A1, A3 (the pick's aura rule), A4, A5. The windows of Two's step are read from Two's attack command, not from his attack "
         "start: One alone (the first 12 s) gets no spell, and every timer is due by the join. In one update Overload is tried first "
         "(`ba:62`): Two takes it, and with Overload then Dampening on him for 60 s he is no pick for Prison or Unstable Magic, so they do not "
         "come (both modes: the rows carry the same aura condition 10814003). Prison itself is read in uk-anomalus-zone (a second player). "
         "One holds the victim slot by a keep hit a second (a picked victim is skipped, `ba:46`). The Bomb's 5 yd rule needs Two beside One: "
         "the bot follows him."])


def card_anomalus_zone():
    names = ["Two", "Three"]
    setup = ano_setup(names)
    party = party_step(names)
    tl = TL("trtJ", "z", anchor=None, keep=ANO, placed0=True)
    k2, k3 = cast(51102, ANO_E), cast(51107, ANO_E)
    c = [prem_att(ANO_E)] + god_checks(names) + [near_premise(n) for n in names] + [
         W(tl, k2["text"], 0, 40, "A2 (`ba:30`, `ba:69-74` / 6195102): Unstable Magic 51102 is cast at a player he may pick (Overload holds the first bot, so "
           "the second one takes it) within 40 s of the bots' join", mn=1, any_=k2["any_"]),
         W(tl, "spell 51107 by 61951 hit on player-", 0, 40, "A3 (`ba:31`, `ba:76-81` / 6195103): Arcane Prison 51107 on the second bot (Unstable Magic "
           "leaves no aura on its target, so he is still a pick for Prison)", mn=1),
         W(tl, "seen 59996 hp", 0, 40, "A2: the Unstable Magic Zone 59996 is created (at Anomalus, `51102` summons at its caster)", mn=1),
         E("59996 51103", "wire", anchor="seen 59996 hp", anchor_log="wire", after="pw", plus=0, within=2, mn=1, any_=["auras: 51103"],
           quote="A6 (`ba:103-115` / 5999601): 51103 on the zone itself at its spawn (cast in its constructor: in its create block's aura list, "
                 "or an `aura+` / `aura-` line of it)"),
         E("hp- 59996 0/", "wire", anchor="seen 59996 hp", anchor_log="wire", after="pw", plus=7, within=2, mn=1, any_=["gone 59996 "],
           quote="A7 (`ba:107` / 8140002): the zone dies at 8 s (7 to 9 s after its create line: its health to 0, or it leaves)"),
         E("spell 51104 by 59996 ", "wire", anchor="seen 59996 hp", anchor_log="wire", after="pw", plus=7, within=3, mn=1,
           quote="A7 (`ba:124-136` / 5999603): the zone's blast 51104 on the nearest player within 8 yd (the party stands together), or on all within 200 yd")]
    a = pull_boss(ANO_E, ANO, ANO_G) + join_acts(names, extra=ANO_BOT_X, boss=ANO, tl0=("trtJ", "z")) + tl.acts()
    st = Step("Zone", "The bots Two and Three attack: Overload on one, Unstable Magic and Prison on the other, the zone appears with its aura and dies at 8 s with its blast",
              a, c)
    add("uk-anomalus-zone", "Anomalus", "Upper Karazhan Halls: Anomalus -- Unstable Magic and its zone, Prison (A2, A3, A6, A7)", finish(setup, [party, st]), 90,
        ["Measures A2, A3, A6, A7. Unstable Magic and Prison need a second pick beside the one Overload holds (Two and Three). The zone's 8 s (the rows "
         "in milliseconds, R5) is read as 7 to 9 s after its create line. Not read: the 'outside' branch (nobody within 8 yd, 51104 on every player in 200 yd: "
         "the zone stands at Anomalus and the bots fight in melee there) and One's zero-damage hits on the zone (59996 is not selectable, unit "
         "flags 0x2000000: neither a swing nor a GM hit can take it)."],
        )


def card_anomalus_bands():
    names = ["Two", "Three"]
    setup = ano_setup(names)
    party = party_step(names)
    tl = TL("trtJ", "b", anchor=None, keep=ANO, placed0=True)
    k1 = cast(51100, ANO_E)
    c = [prem_att(ANO_E)] + god_checks(names) + [near_premise(n) for n in names] + [
         W(tl, k1["text"], 0, 30, "A8 (`ba:33-36` / 6195101): Arcane Overload cast at the full health band, within 30 s of the group's mark (the bots arrive "
           "a few seconds after it, and he picks at their arrival)", mn=1, any_=k1["any_"])]
    a = pull_boss(ANO_E, ANO, ANO_G) + join_acts(names, extra=ANO_BOT_X, boss=ANO, tl0=("trtJ", "b")) + tl.acts() + alive_acts(names, "al")
    c += alive_checks(names, "al", "at the end of the High step (god)")
    st1 = Step("High", "Two and Three attack at full health: Overload is cast in the first band", a, c)
    tl2 = TL("trtB", "l", anchor=None, keep=ANO)
    c = [W(tl2, k1["text"], 0, 45, "A8 (`ba:33-36` / 6195113-6195115): after the push under 25 % Overload is still cast (the last band), within 45 s", mn=1,
           any_=k1["any_"])]
    c += alive_checks(names, "al2", "when the push starts (the Low band needs both picks)") + alive_checks(names, "al3", "at the end of the 45 s")
    a = alive_acts(names, "al2") + push_to(ANO, 25, mk="pl", coarse=(300000, 31)) + [stamp("trtB")] + tl2.acts() + alive_acts(names, "al3")
    st2 = Step("Low", "His health goes under 25 %: Overload is cast in the last band", a, c)
    add("uk-anomalus-bands", "Anomalus", "Upper Karazhan Halls: Anomalus -- the casts go on in the last band (A8, partly)", finish(setup, [party, st1, st2]), 110,
        ["Measures A8 in part: Overload comes at full health and again under 25 %. The band's length itself (15 s times the multiplier, 13.05 to "
         "4.5 s in the rows, D4) is not read and cannot be with two bots: a picked player is no pick for 60 s (Overload 15 s, then Dampening 45 s, "
         "`ba:46`), so with two picks Overload comes about every 30 s whatever the band, and Prison (a 10 s stun against a 9 s to 2.7 s timer) "
         "is held by its own stun. Reading the band needs more picks than 60 s over the timer (five players at full health). The Low window is "
         "45 s so the next free pick falls inside it."])


# ---------------------------------------------------------------- Kruul
KRU_BOT_X = {"Mago": [".bot strategy -cure %s"]}


def kru_setup():
    return boss_setup("Setup: Mago leaves the group, a new instance at Highlord Kruul, the world proof (W2)", KRU_G, KRU, pre_out=pre_out_bots(["Mago"]))


def kru_pull():
    return pull_boss(KRU_E, KRU, KRU_G) + join_acts(["Mago"], role=None, extra=KRU_BOT_X, boss=KRU)


def card_kruul():
    setup = kru_setup()
    party = party_step(["Mago"])
    tl = TL("trtA", "k", anchor=(att(KRU_E), "wire", "pw"), keep=KRU)
    k6 = cast(51170, KRU_E)
    # the strike's own swing packet (`bu:145`): no damage, victim state 1; a real swing carries damage or another state
    real_swing = ["melee by 59991 on player %d" % d for d in range(1, 10)] + ["melee by 59991 on player 0 state %d" % s for s in (0, 2, 3, 4, 5, 6, 7)]
    c = [prem_att(KRU_E)] + god_checks(["Mago"]) + alive_checks(["Mago"], "al", "when the Mark is due (a bot that died is off his threat list, and the Mark takes only a mana user from it)") + [
         E(KRUUL_YELL, "chat", after="pw", within=15, mn=1, mx=1, quote="H1 (`bu:42-45` / 5999103): the aggro yell 50877, once, at the pull"),
         W(tl, starts(51164, KRU_E), 1, 3.5, "H2 (`bu:36`, `bu:141-150` / 5999110): Remorseless Strikes 51164 at 2 s", mn=1),
         W(tl, starts(51164, KRU_E), 0, 52, "H2: then every 4 s: nine to thirteen casts in 52 s (start lines alone: the launch line would count each twice)",
           mn=9, mx=13),
         W(tl, "melee by 59991 on player", 0, 52, "H2 (`bu:145`): each strike sends a swing animation with no damage, nine to thirteen in 52 s "
           "(the rows send it as command 160 after the cast)", mn=9, mx=13),
         FW(tl, real_swing[0], 0, 52, "H3 (`bu:152` / 5999101): no melee swing of his on One (the strike's no-damage state-1 packet excepted)",
            any_=real_swing[1:]),
         W(tl, "spell 51166 by 59991 hit on player-", 29, 31.5, "H4 (`bu:47-73` / 5999105): Mark of the Highlord 51166 on Mago at 30 s", mn=1),
         W(tl, "spell 51165 by player-", 30, 52, "H5 (`sp:236-246` / 9263006): at the Mark's tick end Shadow Nova 51165 by Mago (a mana user)", mn=1),
         W(tl, k6["text"], 24, 26.5, "H6 (`bu:38`, `bu:132-138` / 5999106): Call from the Twisting Nether 51170 at 25 s", mn=1, any_=k6["any_"]),
         W(tl, "seen 59990 hp", 24, 28, "H6: a Nether Infernal 59990 is created by the Call", mn=1),
         F("move 59990 ", "wire", after="pw", anchor="seen 59990 hp", anchor_log="wire", plus=0, within=1.5,
           quote="H7 (`sp:227-230` / 5999111): Root 22707 (1.7 s) on the Infernal at its summon: it stands still for its first 1.5 s (no `move` line of it "
                 "in 1.5 s from its create line; the Root itself is a hidden, triggered aura and never reaches the client)"),
         E("move 59990 ", "wire", after="pw", anchor="seen 59990 hp", anchor_log="wire", plus=1.5, within=4.5, mn=1, premise=True,
           quote="the Infernal moves from 1.5 to 6 s after its create line (the Root has ended and it walks to its victim); otherwise cannot judge"),
         W(tl, "spell 51167 by 59990", 24, 40, "H7 (`sp:231` / 5999111): Inferno Effect 51167 on the Infernal (its launch line, its aura line, or both "
           "auras in its create block)", mn=1, any_=["59990 51167", " 22707 51167"])]
    tl.do(27, alive_acts(["Mago"], "al"))
    a = kru_pull() + tl.acts() + [mark("cu"), say(".bot strategy +cure Mago", "FALLBACK: the strategy is saved per bot: Mago gets it back"), w(1)] + stop_melee()
    st = Step("Kit", "One holds melee beside Highlord Kruul with Mago: his yell, Remorseless Strikes, no melee, the Mark and its Nova, the Call and the Infernal", a, c)
    add("uk-kruul", "Kruul", "Upper Karazhan Halls: Highlord Kruul -- the strikes, the Mark, the Call, the Infernal (H1-H7)", finish(setup, [party, st]), 80,
        ["Measures W2, H1-H7. Kruul stands outdoors in the far part of the map. Mago is the mana user of the Mark (cure strategy off, so he does not "
         "remove it). One holds the victim slot by a keep hit a second, so the strikes and their swing packets go at One. The strike's swing "
         "animation (H2) is read as his no-damage swing lines on both worlds: the rows send it with command 160 after the cast. The windows are "
         "read from his attack start line."])


def card_kruul_enrage():
    setup = kru_setup()
    tl = TL("trtA", "k", anchor=(att(KRU_E), "wire", "pw"))
    k6 = cast(51170, KRU_E)
    wings = "start 51172 by 59991"
    c = [prem_att(KRU_E),
         E(wings, "wire", after="pb", before="k66", mn=1, mx=1,
           quote="H9 (`bu:114-122` / 5999104): under 25 % Wings of Oblivion 51172, once (read from the push's start to a+66)"),
         E("Tremble before the Legion", "chat", after="pb", before="k66", mn=1, mx=1,
           quote="H9 (`bu:119` / 5999104): his yell 50878 'Tremble before the Legion's might!' with the Wings, once"),
         W(tl, k6["text"], 24, 26.5, "H10 (`bu:96`, `bu:106`): the first Call carries the phase-0 countdown: a+24..a+26.5 (the enrage comes at about "
           "a+20; the rows carry the countdown too, R7)", mn=1, any_=k6["any_"]),
         W(tl, k6["text"], 39, 43.5, "H10 (`bu:106`): the next Call 15 s later: a+39..a+43.5 (a Volley's 2 s cast may hold it up to 2 s)", mn=1, any_=k6["any_"]),
         E(starts(51174, KRU_E), "wire", anchor=wings, anchor_log="wire", after="pb", plus=9, within=32.5, mn=3, mx=5,
           quote="H11 (`bu:39`, `bu:80-88` / 5999107): Void Bolt Volley 51174 every 10 s while enraged, the first at e+10: three to five start lines "
                 "in e+9..e+41.5 (read from the Wings' start line)")]
    # the enrage must come before the phase-0 Call at a+25 (else the carried countdown is the Call's fresh 25 s) and not in a+13..a+16.5
    # (a first Volley at e+10 would hold the a+25 Call): a big hit, then a small one, from a+3
    tl.do(3, push_to(KRU, 24, mk="p", coarse=(300000, 35), dmg=50000, pre="pb"))
    assert tl.m(66) == "k66"
    a = pull_boss(KRU_E, KRU, KRU_G) + tl.acts() + stop_melee()
    st = Step("Enrage", "One holds melee, his health goes under 25 % at about a+20: Wings of Oblivion and his yell, the Calls on the old countdown, the Void Bolt Volleys",
              a, c)
    add("uk-kruul-enrage", "Kruul", "Upper Karazhan Halls: Highlord Kruul -- under 25 %, the enraged Calls and Volleys (H9-H11)", finish(setup, [st]), 110,
        ["Measures H9-H11. One alone: no clause needs a mana user, so no bot comes and the push starts at a+3. The rows carry the "
         "phase-0 countdown as the C++ does (R7). The push: a GM hit of 300000 a second to 35 %, "
         "then of 50000 to 24 % (4,700,000 health): the enrage at about a+19..a+21."])


# ---------------------------------------------------------------- Echo of Medivh
def ech_setup(names=()):
    return boss_setup("Setup: a new instance at the Echo of Medivh, the world proof (W2)", ECH_G, ECH, pre_out=pre_out_bots(list(names)))


def card_echo():
    setup = ech_setup()
    tl = TL("trtA", "k", anchor=(att(ECH_E), "wire", "pw"))
    g = cast(51111, ECH_E)
    c = [prem_att(ECH_E), FW(tl, g["text"], 0, 30, "E3 (`be:48`, `be:81-93`): no Gaze of the Guardian 51111 over a..a+30: his timer sits below the cast return, so his seven casts "
                             "back to back hold it (the rows count only while he is not casting, R19)", any_=g["any_"])]
    a = pull_boss(ECH_E, ECH, ECH_G) + tl.acts() + stop_melee()
    st1 = Step("Gaze", "One holds melee 30 s: the first Gaze of the Guardian does not come (the C++ timer waits for a free update)", a, c)
    tl2 = TL("trtB", "m", anchor=None)
    c = [W(tl2, " by 61958 at ", i * 4, i * 4 + 4.5, "E4 (`be:120-135` / 6195866): a cast of one of his seven spells in every 4 s (a start line, with a "
           "target or without one)", mn=1, any_=["start 511"]) for i in range(7)]
    a = rehold(ECH) + [stamp("trtB")] + tl2.acts() + stop_melee()
    st2 = Step("Casts", "One holds melee 30 s more: a cast of his seven spells at least every 4 s", a, c)
    add("uk-echo", "Echo-of-Medivh", "Upper Karazhan Halls: Echo of Medivh -- the cast cadence, the Gaze (E3, E4)", finish(setup, [st1, st2]), 90,
        ["Measures W2, E3, E4. The rows count the Gaze timer only while he is not casting, as the C++ (R19). The cast "
         "windows count any cast line of his (` by 61958 at `), which are his seven spells and the Gaze; the first Gaze time is printed by the "
         "second step's cast lines, not judged.",
         "The cadence step is read from its own stamp (about a+32), not from his attack start."])


def card_echo_ire():
    setup = ech_setup(["Mago"])
    cs = ".cast 8042 triggered"  # Earth Shock: its interrupt is an effect, not the whole spell (Counterspell's mechanic 26 is on the spell: he is immune to it)
    # a stack line: the first Ire is `aura+`, a later stack of the same holder `aura~` (wire.rs diff), so x4 is read in either form
    a = pull_boss(ECH_E, ECH, ECH_G) + [
        mark("ib"),
        until("return false", every=1.5, mx=7, sayc=cs,
              c="FALLBACK: the raid's interrupts: One casts Earth Shock 8042 at the Echo (triggered: no cooldown, no mana) every 1.5 s, seven "
                "times (Ire lasts 15 s: four that hit are needed, a spell may miss)"),
        w(1), mark("i4")]
    # the pull's read ends at the first interrupt: a 30 s window would hold this step past the Ire's 15 s, and the Fury step would find no stacks
    c = [prem_att(ECH_E, before="ib"),
         E("aura+ 61958 51109", "wire", after="ib", before="i4", mn=1, quote="E1 (`be:51-63` / 6195801-57): Guardian's Ire 51109 on him after an interrupt (a stack per interrupt)"),
         E("61958 51109 x4", "wire", after="ib", before="i4", mn=1, premise=True, quote="four Ires stand on him; otherwise the Fury cannot be judged"),
         E("spell 51110 by 61958", "wire", anchor="61958 51109 x4", anchor_log="wire", after="ib", plus=0, within=1.5, mn=1,
           quote="E2 (`be:58-61` / 6195860): Medivh's Fury 51110 at the interrupt that brings the fourth stack (SpellHit adds the Ire, reads the stack and casts the Fury "
                 "in the same call; the rows cast it in the interrupt event under a four-stack condition, R9)")]
    # Guardian's Ire stacks to four at most (its spell row): a fifth stack never shows, so the Fury at four stacks and more is read in the next step
    st1 = Step("Ire", "The raid's interrupts land on him: Guardian's Ire stacks to four, the Fury comes with the fourth", a, c)
    a = [mark("fb"), until("return false", every=1.5, mx=3, sayc=cs,
                           c="FALLBACK: three more interrupts while the four stacks hold, inside the rows' 15 s"), w(1), mark("f5")]
    c = [F("aura- 61958 51109", "wire", after="fb", before="f5", premise=True,
           quote="the Ire has not fallen during these interrupts (15 s from the last stack): the four stacks still hold; otherwise cannot judge"),
         F("aura+ 61958 51109", "wire", after="fb", before="f5", premise=True,
           quote="no first Ire again (an Ire that fell between the steps comes back as `aura+ x1`): the four stacks held into this step; otherwise cannot judge"),
         E("spell 8042 by player hit on 61958", "wire", after="fb", before="f5", mn=1, premise=True,
           quote="one of these interrupts hits him (a resisted shock is no interrupt); otherwise cannot judge"),
         E("spell 51110 by 61958", "wire", after="fb", before="f5", mn=1,
           quote="E2 (`be:58-61` / 6195860): Medivh's Fury 51110 at every interrupt once four stacks hold (the rows the same: each interrupt event "
                 "casts the Fury under a four-stack condition, R9)")]
    st2 = Step("Fury", "With four stacks Medivh's Fury follows each interrupt", a, c)
    add("uk-echo-ire", "Echo-of-Medivh", "Upper Karazhan Halls: Echo of Medivh -- Guardian's Ire and Medivh's Fury (E1, E2)",
        finish(setup, [st1, st2]), 90,
        ["Measures E1, E2. The interrupts are One's Earth Shock by GM (`.cast 8042 triggered`): one interrupter cannot stack the Ire (the usual "
         "interrupts have a cooldown of 6 s or more, Guardian's Ire lasts 15 s), and a raid stacks it with several interrupters, so the GM cast stands in for "
         "them. Counterspell 2139 is no choice: its interrupt mechanic is on the whole spell and the Echo is immune to it (mechanic mask), so it never hits. 8042 is in the rows' list (6195801-57). The rows cast the Fury in each interrupt event under a four-stack "
         "condition (R9), as the C++ casts it in its SpellHit."])


def card_echo_phases():
    setup = ech_setup()
    st1 = Step("Pull", "One is a player beside the Echo and holds melee a moment",
               pull_boss(ECH_E, ECH, ECH_G) + [w(3)] + stop_melee(), [prem_att(ECH_E)])
    a = push_to(ECH, 79, mk="p1", pre="pb1") + [mark("p1e"), w(6), mark("p1x")]
    c = [E("seen 59995 hp", "wire", after="pb1", before="p1x", mn=1, quote="E5 (`be:95-100` / 6195861): an Unstoppable Infernal 59995 after the push under 80 % (read from the push's start)")]
    st2 = Step("Eighty", "His health goes under 80 %: an Unstoppable Infernal", a, c)
    a = push_to(ECH, 49, mk="p2", pre="pb2") + [mark("p2e"), stamp("trtS"), hold_until("trtS", 25), mark("p2x")]
    c = [E("aura+ 61958 51125", "wire", after="pb2", before="p2x", mn=1, any_=["spell 51125 by 61958", "61958 51125"],
           quote="E6 (`be:102-108` / 6195862): Shadowform 51125 on him after the push under 50 % (read from the push's start)"),
         E("seen 59995 hp", "wire", after="pb2", before="p2x", mn=1, quote="E6: a new Infernal after the push under 50 % (a seen line is the first sight of a creature)"),
         E("seen 59994 hp", "wire", after="pb2", before="p2x", mn=2, quote="E8 (`be:47`, `be:70-78` / 6195864): a Shade of Medivh 59994 every 10 s in Shadowform: two or more in 25 s")]
    st3 = Step("Fifty", "His health goes under 50 %: Shadowform, an Infernal, a Shade every 10 s", a, c)
    a = push_to(ECH, 19, mk="p3", pre="pb3") + [mark("p3e"), w(6), mark("p3x")]
    c = [E("aura+ 61958 8269", "wire", after="pb3", before="p3x", mn=1, any_=["spell 8269 by 61958", "61958 8269"],
           quote="E7 (`be:110-117` / 6195863): Enrage 8269 on him under 20 % (read from the push's start)"),
         E("spell 51110 by 61958", "wire", after="pb3", before="p3x", mn=1, quote="E7: Medivh's Fury 51110"),
         E("seen 59995 hp", "wire", after="pb3", before="p3x", mn=1, quote="E7: a new Infernal after the push under 20 %")]
    st4 = Step("Twenty", "His health goes under 20 %: Enrage, Medivh's Fury, an Infernal", a, c)
    add("uk-echo-phases", "Echo-of-Medivh", "Upper Karazhan Halls: Echo of Medivh -- the phases under 80, 50 and 20 % (E5-E8)",
        finish(setup, [st1, st2, st3, st4]), 80,
        ["Measures E5-E8. The pushes are GM hits (one a second); the gates also sit below his cast return, so a summon may come one cast late: the windows "
         "are 6 s and 8 s. Shadowform's Shades are counted over 25 s (two or more), not as a 10 s gap."])



# ---------------------------------------------------------------- loot of part 1
QUESTS = (41369, 41370, 41384)
QUEST_READ = ("(function() for i = 1, GetNumQuestLogEntries() do local t = GetQuestLogTitle(i) if t == 'Pricolich Gnarlmoon' then SelectQuestLogEntry(i) "
              "local _, _, d = GetQuestLogLeaderBoard(1) return 'q41384 done=' .. tostring(d) end end return 'q41384 absent' end)()")
LOOT_ITEMS = (41412, 41414)


def card_loot_1():
    setup = boss_setup("Setup: a new instance at Keeper Gnarlmoon, the world proof (W2)", GNA_G, GNA)
    # the quests of the quest drops (item 41412 is quest 41369's third required item, item 41414 quest 41370's): added by GM, removed again at the end
    a = [lua(LUA_LOOT, "the card's item helpers"), SELF] + [lua("return trtclear(%d)" % i) for i in LOOT_ITEMS] + [w(1.5)]
    for q in QUESTS:
        a += [say(".quest remove %d" % q, "FALLBACK: a clean quest log (a One of an earlier run may hold it)"), w(0.5)]
    for q in QUESTS:
        a += [say(".quest add %d" % q, "FALLBACK: the quest of the drop (41412 and 41414 drop only for a player on 41369 / 41370; 41384 counts Gnarlmoon's kill)"), w(0.5)]
    a += base_acts(LOOT_ITEMS) + [mark("bf"), lua("return 'free=' .. trtfree() .. ' end'", "One's free bag slots"), w(0.5), mark("bfe")]
    c = [E("free=", "lua", after="bf", before="bfe", mn=1, premise=True, any_=["free=%d end" % n for n in range(12, 81)],
           quote="One's bags hold 12 free slots or more, room for the corpse's loot (a full bag leaves items in the corpse); otherwise cannot judge")]
    st0 = Step("Quests", "The quests of the quest drops are in One's log, the bags have room", a, c, control=True)

    def boss_loot(name, entry, guid, tag, want, quote_row, extra_checks=(), extra_acts=()):
        a = hop_to(guid, "One beside the boss, an unseen GM", wait=6) + [CLEAR, mark("kk" + tag), kill_to_death(name, mk="kd" + tag), w(3), mark("kde" + tag)]
        a += corpse_hop(guid, "One onto the corpse") + [say(".gm off", "One is a player for the loot click"), w(1), lua(AUTO_LOOT % ("1", "1"), "auto loot on")]
        a += loot_pass(guid, "One right-clicks the corpse") + [mark("l1" + tag)]
        # one pass per bind-on-pickup row of the window plus a spare (one bind-on-pickup item per open)
        for _ in range(5):
            a += loot_pass(guid, "One right-clicks the corpse", first=False)
        a += [lua(AUTO_LOOT % ("0", "0"), "auto loot back")] + list(extra_acts)
        a += [lua("return '%s ' .. %s" % (tag, want), "the deltas"), w(1), mark("ge" + tag), say(".gm on", "FALLBACK: One is a GM again for the next hop"), w(1)]
        c = [E("hp- %d 0/" % entry, "wire", after="kk" + tag, before="kde" + tag, mn=1, premise=True, quote="%s is dead; otherwise cannot judge" % name),
             E("loot=", "lua", after="kd" + tag, before="l1" + tag, mn=1,
               any_=["loot=%d:" % n for n in range(1, 21)],
               quote="%s (SHEET 1.14): the corpse's first window holds loot rows (one gear item at least)" % quote_row)] + list(extra_checks)
        return a, c

    a, c = boss_loot(GNA, GNA_E, GNA_G, "gn", QUEST_READ, "L2")
    c.append(E("gn q41384 done=", "lua", after="kdgn", before="gegn", mn=1, any_=["gn q41384 done=true"],
               quote="L2 (SHEET 1.14): the quest 41384's creature objective is done after Gnarlmoon's death"))
    st1 = Step("Gnarlmoon", "One kills Keeper Gnarlmoon and loots: a gear item, the quest 41384's objective", a, c)
    a, c = boss_loot(ANO, ANO_E, ANO_G, "an", "'41412=' .. trtgot(41412)", "L1")
    c.append(E("an 41412=1", "lua", after="kdan", before="gean", mn=1,
               quote="L1 (SHEET 1.14): Cosmic Residue 41412 once from Anomalus's corpse with the quest 41369 (a -100 quest drop)"))
    st2 = Step("Anomalus", "One kills Anomalus and loots: a gear item, Cosmic Residue with the quest", a, c)
    a, c = boss_loot(ECH, ECH_E, ECH_G, "ec", "'41414=' .. trtgot(41414)", "L3")
    c.append(E("ec 41414=1", "lua", after="kdec", before="geec", mn=1,
               quote="L3 (SHEET 1.14): Anima of the Guardian 41414 once from the Echo's corpse with the quest 41370 (a -100 quest drop)"))
    st3 = Step("Echo", "One kills the Echo of Medivh and loots: a gear item, the Anima of the Guardian with the quest", a, c)
    a, c = boss_loot(KRU, KRU_E, KRU_G, "kr", "'done'", "L4")
    st4 = Step("Kruul", "One kills Highlord Kruul and loots: a gear item", a, c)
    a = [SELF] + [say(".quest remove %d" % q, "FALLBACK, the Restore: the quest leaves the log") for q in QUESTS] + [w(1.5)] + [lua("return trtclear(%d)" % i) for i in LOOT_ITEMS] + [
        w(1.5), say(".god on", "the Restore: god on"), w(1), mark("rs"), lua("return 'restored'"), w(0.5), mark("rse")]
    c = [E("restored", "lua", after="rs", before="rse", mn=1, premise=True, quote="the Restore ran")]
    st5 = Step("Restore", "Restore: the quests and the quest items leave One", a, c, control=True)
    add("uk-loot-1", "_dungeon", "Upper Karazhan Halls: the loot of Gnarlmoon, Anomalus, the Echo and Kruul (L1-L4)",
        finish(setup, [st0, st1, st2, st3, st4, st5]), 180,
        ["Measures L1-L4. One kills each boss of part 1 in turn by one GM hit and loots the corpse as a player: a pass per bind-on-pickup row plus a spare, "
         "gear and quest drops confirmed one per window. The quests 41369 and 41370 (the quests whose third required item is 41412 / 41414) and 41384 (Gnarlmoon's "
         "kill credit) are added by GM and removed again in the Restore. The gear is judged as loot rows (a first window with rows), not by item id: the "
         "gear tables are random; Kruul's tier items and the 3.25 % rows are not judged."],
        lead="One")


# ---------------------------------------------------------------- part 2: the Kings Council, Sanv Tas'dal, Incantagos
KC_E, KC_G, KC = 59967, 2583557, "King"
BI_E, RK_E, KN_E, PA_E, HO_E = 59971, 59970, 59968, 59972, 59969
SV_E, SV_G, SV = 59981, 383556, "Sanv Tas'dal"
RP_E = 59973
INC_E, INC_G, INC = 61946, 2583090, "Ley-Watcher Incantagos"
LS_E, LS = 59989, "Manascale Ley-Seeker"
INC_YELL = "Intruders in my chamber"
INC_YELL2 = "You are more resilient than I thought"
INC_VULN = "becomes vulnerable"
# The words of a spell result the server puts in its miss list (the wire's `spell <id> by <caster> <word> on <unit>`, trt wire.rs miss_word):
# a target in that list gets none of the spell's effects.
BASH_MISS = ["Miss", "Resist", "Dodge", "Parry", "Block", "Evade", "Immune", "Deflect", "Absorb", "Reflect"]
DRAENEI = ["seen 59975 hp", "seen 59976 hp", "seen 59977 hp", "seen 59978 hp", "seen 59979 hp"]

# One tick selects, the next hits (a selection is paid after the chunk that made it); the selection alternates between the name and
# the nearest enemy, so a dead unit of the same name does not hold it. A run that finds no living unit of the name in 20 ticks ends.
LUA_UK2 = (
    "function trtkn(n, cmd) if UnitName('target') == n and not UnitIsDead('target') then SendChatMessage(cmd, 'SAY') trtkc = 0 return true end "
    "trtkc = (trtkc or 0) + 1 if trtkc > 20 then trtkc = 0 return true end "
    "if math.floor(trtkc / 2) * 2 == trtkc then TargetNearestEnemy() else TargetByName(n, true) end return false end "
    "trtkc = 0 "
    "function trtstack() local c = 0 for i = 1, 40 do local _, n = UnitBuff('target', i) if n and n > c then c = n end end return 'stack=' .. c end "
    "return 'kill helpers'")


def kc_setup(extra=(), pre_out=()):
    st = boss_setup("Setup: a new instance at the Kings Council, the world proof (W2)", KC_G, KC, pre_out=pre_out)
    st.checks = list(st.checks[:-1]) + list(extra) + [st.checks[-1]]
    return st


def kc_pull():
    return pull_boss(RK_E, "Rook", KC_G)


# The pieces stand together at about -11060 -1900 (the Rook -11059.3 -1898.6, the Bishop -11063.6 -1902.1). One stands on the Rook's side; a bot that is
# summoned lands where One stands (the Knight's Glorious Cleave chains to the nearest ally of its target, and a bot on the tank's spot is inside the Rook's
# melee reach, so the Advance, which wants a player out of melee, would find nobody). So One first steps 15 yd west (12 yd west of the Bishop's spawn),
# the bot is summoned there and sent at a piece (a mage bot fights from range), and One walks back to the Rook: the bot stays 15-20 yd off,
# inside the Silence's 20 yd of the Bishop. The Rook follows One west (One is his victim), so Mago lands a few yards beyond One and the Rook (both worlds:
# about -11080.5 -1903, 21 yd from KC_ONE). Once due (a+20) the Advance goes at him, and its charge makes Mago the Rook's victim (both worlds,
# w1-20261129-044316 and w2-20261129-033427: `attack start by 59970 on player-`) until One's hold takes the Rook back (about a+34): the Bashes of a+22
# and a+33 go at Mago, and a stunned mage bot Blinks 20 yd, 1-3 s after the stun. A place read after a+23 may find him moved.
KC_ONE = (-11060.4, -1897.4)
KC_FAR = (-11075.6, -1902.08)
KC_BISHOP = (-11063.6, -1902.1)


def mago_far_join(boss="Rook", landing=None, walk_back=True):
    """`boss`: the piece Mago is sent at (`.bot attack` follows One's selection); his damage puts him on that piece's threat list only, and a
    piece's spell picks from its own list. `.bot attack` lifts the `.bot stay` again (the attack order ends a stay); in combat a mage bot fights
    from range, so he stays where he landed. No role line: the runner's Parta step already sends `.bot role Mago dps` (the server's word for the
    companion's "ranged"; the server has no "ranged" role), and a role line here would reset the bot's strategies after his login. `landing`:
    actions read the moment Mago stands beside One, before the stay (`join_acts(near=)`); One's selection goes back to `boss` after them. The walk
    back is done twice: the Rook's Shield Bash (a+11, a+22, 5 s) may stun One on the first. `walk_back=False`: One stays on the west spot and
    the caller walks him back (`advance_regroup`)."""
    back = "FALLBACK: One walks back to the Rook (the player's own walk); the bot stays where he landed"
    near = list(landing) + [pick(boss), w(0.5)] if landing else None
    a = stop_melee() + [walk_to(KC_FAR[0], KC_FAR[1], "FALLBACK: One walks 15 yd west of the pieces first (the player's own walk): the bot lands where One stands")] + \
        join_acts(["Mago"], role=None, boss=boss, stay=True, near=near)
    if walk_back:
        a += [walk_to(KC_ONE[0], KC_ONE[1], back), w(5.5), walk_to(KC_ONE[0], KC_ONE[1], back + " (again, if a stun cut the first walk)")]
    return a


def advance_regroup():
    """The Rook's Advance (`bk:181`, `bk:214-225`; rows 5997004) charges a player out of melee with a knockback, first due at a+20, then 20 s after
    the cast that took (`bk:221`), with a 1 s retry in between. One is still on the west spot (`mago_far_join(walk_back=False)`), so it goes at Mago,
    who landed a few yards past One and the Rook, or it may be One on either world: both are legal, the wait takes the hit on a player. After it
    Mago is called to One (`.bot follow`), One stands on the west spot (again, if the knockback took him off it), Mago closes to his follow distance
    and is told to stay, and One walks back to the Rook: Mago is where the premise reads him (8 to 20 yd of the Bishop, past 11.1 yd of One, out of
    the Rook's melee). The walk waits for a+27.5: the Bash of a+22 (`bk:203-207`, 51219 a 5 s stun) goes at the Rook's victim, and a stunned One
    cannot walk; a+27.5 to a+30 is clear of it and of the Bash of a+33. The Rook then dies about a+35, before the next Advance (about a+40), so
    that Advance cannot move Mago before the premise and the Silence step read him."""
    back = "FALLBACK: One walks back to the Rook (the player's own walk); the bot stays where he stands"
    return [wait_for("wire", "spell 51220 by 59970 hit on player", 40, after="nr", mk="adv",
                     c="the Rook's Advance has landed on a player (Mago or One): its knockback has moved him"),
            say(".bot follow Mago", "the player's own bot command: Mago follows One again"), w(1),
            walk_to(KC_FAR[0], KC_FAR[1], "FALLBACK: One stands on the west spot (the player's own walk, if the knockback took him off it): Mago follows him there"),
            until("local u = trtpm('Mago') return u ~= nil and CheckInteractDistance(u, 2) ~= nil", every=1, mx=20,
                  c="the wait for Mago back beside One at the west spot (11.1 yd)"),
            w(2, "Mago closes to his follow distance before the stay"),
            say(".bot stay Mago", "the player's own bot command: Mago holds where he stands, at the west spot"), w(1),
            hold_until("trtA", 27.5),
            walk_to(KC_ONE[0], KC_ONE[1], back)]


def mago_landing(tag):
    """Mago's landing place, read the moment he stands beside One (`mago_far_join(landing=)`), before the stay: `.gps` on him, its 2D distance to
    KC_ONE, the spot where One holds the Rook, as 'uk <tag> ok|off d='. Past 11.1 yd of it and within the Advance's 40 yd: once One holds the Rook
    there, Mago is out of the Rook's melee, the Advance's pick. Read here, before any Bash can stun him: the Rook's victim is One until the Advance
    (due a+20), and the Bash after that comes at a+22, so the Blink a stun brings cannot have moved him yet."""
    acts = [lua("trtGX = nil trtGY = nil trtGZ = nil local u = trtpm('Mago') if u then TargetUnit(u) end return 'uk %s select'" % tag, "FALLBACK, a GM read's target: Mago"), w(0.7),
            mark(tag), say(".gps", "FALLBACK, a GM read: Mago's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY) then return 'uk %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if d > 11.1 and d <= 40 then return 'uk %s ok d=' .. string.format('%%.1f', d) end "
                "return 'uk %s off d=' .. string.format('%%.1f', d)"
                % (tag, KC_ONE[0], KC_ONE[1], tag, tag), "the distance of Mago's landing place to One's hold spot at the Rook")]
    chk = E("uk %s ok" % tag, "lua", after=tag, within=25, mn=1, premise=True,
            quote="Mago landed more than 11.1 yd from One's hold spot at the Rook (%.1f %.1f) and within the Advance's 40 yd (`.gps` on Mago, read as he "
                  "stands beside One, before a Bash can stun him and his Blink move him): out of the Rook's melee once One holds it there; otherwise "
                  "cannot judge" % KC_ONE)
    return acts, chk


def mago_place(tag, lo=8, hi=20):
    """Mago's place by `.gps` on him (his own reply), its 2D distance to the Bishop as 'uk <tag> ok|off d=' (the Silence's range is 20 yd; over 8), and
    his distance to One past 11.1 yd (One stands at the Rook: so Mago is out of the Rook's melee, a pick of the Advance)."""
    acts = [lua("trtGX = nil trtGY = nil trtGZ = nil local u = trtpm('Mago') if u then TargetUnit(u) end return 'uk %s select'" % tag, "FALLBACK, a GM read's target: Mago"), w(0.7),
            mark(tag), say(".gps", "FALLBACK, a GM read: Mago's place"), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY) then return 'uk %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "local u = trtpm('Mago') local far = u ~= nil and CheckInteractDistance(u, 2) == nil "
                "if d <= %d and d >= %d and far then return 'uk %s ok d=' .. string.format('%%.1f', d) end "
                "return 'uk %s off d=' .. string.format('%%.1f', d) .. ' far=' .. tostring(far)"
                % (tag, KC_BISHOP[0], KC_BISHOP[1], hi, lo, tag, tag), "the distance of Mago to the Bishop, and to One (past 11.1 yd: out of the Rook's melee)")]
    chk = E("uk %s ok" % tag, "lua", after=tag, within=25, mn=1, premise=True,
            quote="Mago stands within %d yd of the Bishop and more than %d yd from him (`.gps` on Mago against the Bishop's spot), and past 11.1 yd of One "
                  "at the Rook, out of the Rook's melee; otherwise cannot judge" % (hi, lo))
    return acts, chk


KC_NOTE = ("The four pieces are pulled together at the King's guid; `a` is the Rook's attack start, and every piece's timer counts from the pull. "
           "One holds the Rook, kept his victim by a GM hit of 1500 a second where the step holds long.")


def kn_aura_check():
    return E("59968 51224", "wire", after="s0", before="su", mn=1, any_=["auras: 51224"],
             quote="C18 (`bk:288-294` / 5996802): Knight's Glory 51224 is on the Knight from his spawn (read on the entry's hop, where his create block comes)")


def card_council_pieces():
    setup = kc_setup([kn_aura_check()], pre_out=pre_out_bots(["Mago"]))
    party = party_step(["Mago"])
    tl = TL("trtA", "k", anchor=(att(RK_E), "wire", "pw"), keep="Rook")
    mp, mpc = mago_landing("mg1")
    c = [prem_att(RK_E)] + god_checks(["Mago"]) + [
         E("party=Mago near=yes", "lua", after="nr", before="nrz", mn=1, premise=True, quote="Mago is alive and stands within 30 yd of One after he joined; otherwise cannot judge"),
         mpc] + alive_checks(["Mago"], "al", "when the Advance is due (a dead player is no pick)") + [
         W(tl, "seen 59972 hp", 0, 60, "C3 (`bk:397`, `bk:444-453` / 5996702): Summon Pawn every 8-14 s from its cast start, the Pawn at the end of its 5 s cast: "
           "three to six Pawn creates in 60 s (starts at 14, 28, 42 up to 8, 16, ... 48)", mn=3, mx=6),
         W(tl, starts(28863, KC_E), 19, 26.5, "C4 (`bk:396`, `bk:429-441` / 5996701): Void Zone 28863 at 20 s; a refusal retries each second, so it waits "
           "behind a Summon Pawn cast (5 s) that is running then", mn=1),
         W(tl, "aura+ player 51231", 39, 56.5, "C5 (`bk:398`, `bk:455-463` / 5996703): King's Curse 51231 on One (his victim) at 40-50 s; a due timer waits "
           "behind a Summon Pawn cast (5 s)", mn=1),
         W(tl, starts(51215, BI_E), 0, 62, "C9 (`bk:45` / 5997103): Shadow Bolt Volley every 15 s: three or four casts in 60 s (the start line counts a cast once)", mn=3, mx=4),
         W(tl, starts(51219, RK_E), 10, 12.5, "C14 (`bk:178` / 5997002): Shield Bash 51219 at 11 s", mn=1),
         W(tl, "aura+ player 51219", 10, 13, "C14 (`bk:201-210`): it goes at the Rook's victim, One (the Advance, which makes Mago the victim, is not due "
           "before a+20): a hit stuns One; a Bash the server puts in its miss list on him (a miss, dodge, parry, resist, ... line) stuns nobody, so "
           "that line is the Bash's outcome instead (w1-20261129-044316: `spell 51219 by 59970 Miss on player` at a+11)", mn=1,
           any_=["spell %d by %d %s on player [" % (51219, RK_E, x) for x in BASH_MISS]),
         FW(tl, starts(51220, RK_E), 0, 19, "C15 (`bk:181`): no Advance 51220 before its 20 s timer (it counts from the pull)"),
         W(tl, "start 51220 by %d at player-" % RK_E, 19, 62, "C15 (`bk:179`, `bk:212-225` / 5997004): Advance 51220 at a player out of melee, Mago (another "
           "player's start line names him `player-`; One is the Rook's victim, in melee), once its 20 s timer is due; it retries each second, so it goes out "
           "once Mago stands out of the Rook's melee on the Rook's list (he lands about a+18 a few yards past One and the Rook, and is 20 yd off them once One "
           "walks back: read to a+62)", mn=1),
         W(tl, starts(51225, KN_E), 0, 20, "C19 (`bk:291` / 5996807): Glorious Cleave every 1.3 s: 13 to 16 casts in 20 s (a count: his timer waits while he chases)", mn=13, mx=16)]
    tl.do(18, alive_acts(["Mago"], "al"))
    a = kc_pull() + mago_far_join(landing=mp) + rehold("Rook") + [w(1), mark("nrz")] + tl.acts() + stop_melee()
    st = Step("Pieces", "One holds the Rook with Mago at range: the Pawns, the Void Zone, the Curse, the Volley, the Bash, the Advance, the Cleave", a, c)
    add("uk-council-pieces", "Kings-Council", "Upper Karazhan Halls: the Kings Council -- the pieces' timers (C3-C5, C9, C14, C15, C18, C19)",
        finish(setup, [party, st]), 100,
        ["Measures W2, C3-C5, C9, C14, C15, C18, C19. " + KC_NOTE + " Mago joins after the pull (One steps west first, the Rook following him, the bot is "
         "summoned there, a few yards past them, and sent at the Rook; One walks back): he is god, so the Knight's cleave does not kill him, and he is the one player out of melee the "
         "Advance may pick (C15; the C++ range is the Advance's own 40 yd since module defect 4 was fixed); an Advance at One (out of melee on his walk) "
         "is legal and resets the timer, so the Advance at Mago is read to a+62. Mago's place is read where he lands, before the stay: the Advance's charge "
         "makes him the Rook's victim on both modes, so the Bashes after it go at him and a stun brings his Blink; C14 reads the a+11 Bash, which goes at "
         "One before the Advance is due, as its hit's stun or the server's miss line on One. The Knight's aura (C18) is read in the "
         "Setup, where his create block comes: the Pull step's hop is inside the instance and creates nothing. The timers are read from the Rook's attack start line."])


def card_council_pawns():
    setup = kc_setup()
    a = kc_pull() + [mark("w0"),
         wait_for("wire", "seen 59972 hp", 45, after="w0", mk="c1", c="the first Pawn: the mark takes its create line"),
         wait_for("wire", "seen 59972 hp", 30, after="c1", mk="c2", c="the second Pawn"),
         wait_for("wire", "seen 59972 hp", 30, after="c2", mk="c3", c="the third Pawn"), w(8), mark("c3e")]
    c = [prem_att(RK_E),
         E("seen 59972 hp", "wire", after="w0", before="c3e", mn=3, premise=True, quote="three Pawns came (the King summons one every 8-14 s); otherwise cannot judge"),
         E("melee by 59972 on player", "wire", after="c1", before="c2", mn=1, premise=True,
           quote="C6 (`sp:202-224`): with one Pawn alive a Pawn's swing lands on One (its amount, the template's 1311-2133 times 1, is in the wire log)"),
         E("melee by 59972 on player", "wire", after="c3", before="c3e", mn=1, premise=True,
           quote="C6: with three Pawns a Pawn's swing lands on One (the amount is the template's times 2.6, in the wire log)")]
    st1 = Step("Count", "One holds the Rook alone; the third Pawn comes: the Pawns' swings at one and at three Pawns", a, c)
    a = rehold("Pawn") + push_to("Pawn", 75, mk="p", dmg=7000, pre="pb") + [mark("pe"), w(14), mark("pz")]
    c = [E("hp- 59972 ", "wire", after="pb", before="pz", mn=1, premise=True, quote="a Pawn lost health under the GM hits (below 75 %); otherwise cannot judge"),
         E(starts(51214, BI_E), "wire", after="pb", before="pz", mn=1,
           quote="C8 (`bk:44`, `bk:67-85` / 5997102): the Bishop's Heal 51214 for a Pawn under 75 % within 40 yd (its 12 s timer is due, the gate retries each second "
                 "and the Heal interrupts his bolt)")]
    st2 = Step("Heal", "A Pawn goes under 75 %: the Bishop heals", a, c)
    add("uk-council-pawns", "Kings-Council", "Upper Karazhan Halls: the Kings Council -- the Pawns' Advance, the Bishop's Heal (C6, C8)",
        finish(setup, [st1, st2]), 110,
        ["Measures C6, C8. " + KC_NOTE + " C6 (the Pawns' damage by the count of Pawns, x1, x1.3, x2.6): `.npc info` prints no damage line (`Commands.cpp:3402-3440`), "
         "so the card reads the Pawns' swing lines on One at one and at three Pawns as premises; the amounts are not judged: the wire amount is after armor and the "
         "armor is not known to the card. C8: one Pawn is hit under 75 % by GM hits of 7000 and the Heal is read. The Heal interrupts the Bishop's 2 s bolts on both "
         "modes (CF_INTERRUPT_PREVIOUS in the C++, cast flag 1 in 5997102), so its 1 s retry lands at once."])


def card_council_rook_dead():
    setup = kc_setup(pre_out=pre_out_bots(["Mago"]))
    party = party_step(["Mago"])
    mp, mpc = mago_place("mg1")
    a = kc_pull() + mago_far_join(boss="Bishop", walk_back=False) + advance_regroup() + mp + rehold("Rook") + [w(1), mark("nrz"), keep_hold("trtA", 16, "Knight"),
         mark("rk"), pick("Rook"), kill_to_death("Rook", mk="rd"), w(5), mark("rz")]
    dw = dict(anchor="hp- 59970 0/", anchor_log="wire", after="pw", plus=0, within=2.5)
    k20 = cast(51226, KN_E)
    c = [prem_att(RK_E)] + god_checks(["Mago"]) + [
         E("party=Mago near=yes", "lua", after="nr", before="nrz", mn=1, premise=True, quote="Mago is alive and stands within 30 yd of One before the Rook dies; otherwise cannot judge"),
         mpc,
         E("hp- 59970 0/", "wire", after="pw", before="rz", mn=1, premise=True, quote="the Rook is dead (a GM kill at a+16 or later); otherwise cannot judge"),
         E(starts(51229, KC_E), "wire", anchor="hp- 59970 0/", anchor_log="wire", after="pw", plus=0, within=1.5, mn=1,
           quote="C2 (`bk:413-427`, `bk:473-482` / 5997001): the King's Fury 51229 within 1.5 s of the Rook's death"),
         F(starts(51217, BI_E), "wire", after="pw", before="rk", quote="C11 (`bk:118-121`): no Silence 51217 while the Rook lives (the gate looks for a dead Rook)"),
         E(k20["text"], "wire", any_=k20["any_"], mn=1, quote="C20 (`bk:313-326` / 5996804): the Knight's Trample 51226 within 2.5 s of the Rook's death (its 11 s timer is due)", **dw)]
    st = Step("Rook", "The Rook is killed once Mago stands beside One: the Fury, the Knight's Trample, no Silence before", a, c)
    mp2, mpc2 = mago_place("mg2")
    a = [stamp("trtS"), mark("sn"), lua(NEAR % ("Mago", "Mago"))] + mp2 + [keep_hold("trtS", 27.5, "Knight"), mark("sz")] + stop_melee()
    c = [E("party=Mago near=yes", "lua", after="sn", within=5, mn=1, premise=True,
           quote="Mago, the one mana user, is alive and within 30 yd of One when the count starts (the Silence picks only a living mana user); otherwise cannot judge"),
         mpc2,
         E(starts(51217, BI_E), "wire", after="s3", before="sz", mn=2, mx=2,
           quote="C11 (`bk:118-134` / 5997105): with the Rook dead the Bishop silences a mana user every 14 s: two Silence 51217 casts in the 27.5 s from 5 s after "
                 "the death (the first comes at the death, before this step; the Silence interrupts his bolt on both modes)")]
    st2 = Step("Silence", "The Rook is dead: the Bishop's Silence every 14 s", a, c)
    add("uk-council-rook-dead", "Kings-Council", "Upper Karazhan Halls: the Kings Council -- the Rook dead: Fury, Silence, Trample (C2, C11, C20)",
        finish(setup, [party, st, st2]), 110,
        ["Measures C2, C11, C20. " + KC_NOTE + " Mago joins after the pull (15 yd off One, god, sent at the Bishop: see uk-council-pieces); One waits on the west spot for the Rook's first Advance (on Mago or One, both legal), calls Mago back beside him, "
         "tells him to stay and walks back to the Rook at a+27.5, after the Bash of a+22, so the Rook dies before the next Advance (about a+40); the Rook is killed by one GM hit at a+16 or later, when the Silence (14 s) and the "
         "Trample (11 s) are due: each gated timer then goes within a second of the death (`bk:118`, `bk:313`: a due timer retries each second), read from the death "
         "line with the 1.5 s edge above and 1 s below. One holds the Knight (a keep hit) while the Rook is killed. The Silence is counted in its own step, with "
         "Mago's place read again as its premise (alive, 8 to 20 yd from the Bishop by `.gps`). Mago is sent at the Bishop (`.bot attack` follows One's "
         "selection): the Silence picks a mana user from the Bishop's own threat list, and nothing in the council puts a player on every piece's list; "
         "that he is on it is not readable, his attack command is the proof the card has: One is no Silence target (with Mago kept out, no Silence came on either world). The Silence interrupts the Bishop's 2 s bolts on "
         "both modes (CF_INTERRUPT_PREVIOUS in the C++, cast flag 1 in 5997105)."])


def card_council_knight_dead():
    setup = kc_setup()
    a = [lua(LUA_UK2, "the card's kill helpers")] + kc_pull() + [mark("w0"),
         wait_for("wire", "seen 59972 hp", 45, after="w0", mk="c1", c="the first Pawn"),
         wait_for("wire", "seen 59972 hp", 35, after="c1", mk="c2", c="the second Pawn"),
         until("return trtkn('Pawn', '%s')" % GM_KILL, every=0.6, mx=40,
               c="FALLBACK: one Pawn killed by one GM hit (one tick selects, the next hits)"), w(1.5),
         until("return trtkn('Pawn', '%s')" % GM_KILL, every=0.6, mx=40, c="FALLBACK: the second Pawn"), w(1.5), mark("pk"),
         keep_hold("trtA", 31, "Rook"), pick("Knight"), kill_to_death("Knight", mk="kd"), stamp("trtK"), w(8), mark("kz")]
    c = [prem_att(RK_E),
         E("hp- 59972 0/", "wire", after="pw", before="pk", mn=2, premise=True, quote="two Pawns are dead (one GM hit each); otherwise cannot judge"),
         E("hp- 59968 0/", "wire", after="pk", before="kz", mn=1, premise=True, quote="the Knight is dead (a GM kill at a+31 or later); otherwise cannot judge"),
         E(starts(51216, BI_E), "wire", anchor="hp- 59968 0/", anchor_log="wire", after="pk", plus=0, within=2.5, mn=1,
           quote="C10 (`bk:98-114` / 5997104): the Bishop's Redemption 51216 within 2.5 s of the Knight's death (its 30 s timer is due; a dead Pawn lies within 40 yd)"),
         E("hp+ 59972 ", "wire", anchor=starts(51216, BI_E), anchor_log="wire", after="pk", plus=0, within=4, mn=1, mx=1,
           quote="C10 (D15): one Redemption stands up the NEAREST dead Pawn only (the C++, and the rows by a nearest-dead target, R12)")]
    st1 = Step("Redemption", "Two Pawns die, then the Knight: the Bishop's Redemption stands up one Pawn", a, c)
    tl = TL("trtK", "j")
    c = [W(tl, starts(51223, RK_E), 10, 38, "C17 (`bk:242-255` / 5996807): the Rook's Siege Equipment 51223 every 25 s once the Knight is dead (the first at the death, the next "
           "25 s later: one in 10..38 s after it)", mn=1)]
    st2 = Step("Siege", "The Rook builds Siege Equipment while the Knight stays dead", tl.acts(), c)
    add("uk-council-knight-dead", "Kings-Council", "Upper Karazhan Halls: the Kings Council -- the Knight dead: Redemption, Siege (C10, C17)",
        finish(setup, [st1, st2]), 100,
        ["Measures C10, C17. " + KC_NOTE + " Two Pawns are killed by one GM hit each (a tick selects, the next hits), then the Knight at a+31 or later, so the Bishop's "
         "30 s Redemption timer is due. C10 reads the Pawns that stand up after one Redemption: the C++ stands up the nearest one, and so do the rows (D15, "
         "R12). The Siege (C17) is read in the next step, from the Knight's death clock."])


def card_council_bishop_dead():
    setup = kc_setup()
    tl = TL("trtA", "k", anchor=(att(RK_E), "wire", "pw"), keep="Rook")
    c = [prem_att(RK_E),
         E("hp- 59971 0/", "wire", after="pw", before=tl.m(37), mn=1, premise=True, quote="the Bishop is dead (a GM kill at a+5); otherwise cannot judge"),
         W(tl, starts(51221, RK_E), 34, 36.5, "C16 (`bk:180`, `bk:227-240` / 5997006): the Rook's Fortify 51221 at 35 s once the Bishop is dead (the timer runs from the pull)", mn=1),
         W(tl, "seen 59969 hp", 19, 31.5, "C21 (`bk:293`, `bk:328-346` / 5996805): the first Ghastly Horsemen at 20-30 s: one Horseman while another piece lives "
           "(three only when the Knight is alone, `bk:338`)", mn=1, mx=1)]
    tl.do(5, [pick("Bishop"), kill_to_death("Bishop")])
    a = kc_pull() + tl.acts() + stop_melee()
    st = Step("Bishop", "The Bishop is killed at a+5: the Rook fortifies, Ghastly Horsemen come", a, c)
    add("uk-council-bishop-dead", "Kings-Council", "Upper Karazhan Halls: the Kings Council -- the Bishop dead: Fortify, the Horsemen (C16, C21)",
        finish(setup, [st]), 70,
        ["Measures C16, C21. " + KC_NOTE + " The Bishop is killed by one GM hit at a+5; the Rook's Fortify (35 s) and the Knight's Horsemen (20-30 s, three at a "
         "time only when he is alone: here one) are read from the Rook's attack start line."])


def card_council_alone():
    setup = kc_setup()
    a = kc_pull() + [w(3), pick("King"), w(1), say(GM_HIT % 1000, "FALLBACK: a GM hit on the invulnerable King"), w(1),
         lua("return 'king=' .. tostring(UnitName('target'))", "the selection was the King"), say(GM_HIT % 1000, "FALLBACK: a second hit"), w(2), mark("ih")]
    c = [prem_att(RK_E),
         E("king=King", "lua", after="pw", before="ih", mn=1, premise=True, quote="the King was selected when the GM hit came; otherwise cannot judge"),
         F("hp- 59967 ", "wire", after="pw", before="ih", quote="C1 (`bk:393-470` / 5996704): the King's Invulnerability 51228 holds while a piece lives: two GM hits take no health")]
    st1 = Step("Invulnerable", "The pieces live: a GM hit on the King takes nothing", a, c)
    tl = TL("trtD", "j", anchor=("hp- 59968 0/", "wire", "s2"))
    a = rehold("Rook") + [pick("Bishop"), kill_to_death("Bishop", mk="kb"), w(1.5), pick("Knight"), kill_to_death("Knight", mk="kn"), stamp("trtD")]
    c = [E("hp- 59971 0/", "wire", after="s2", before="ae", mn=1, premise=True, quote="the Bishop is dead; otherwise cannot judge"),
         E("hp- 59968 0/", "wire", after="s2", before="ae", mn=1, premise=True, quote="the Knight is dead: the Rook is the last piece; otherwise cannot judge"),
         E("aura+ 59970 51218", "wire", anchor="hp- 59968 0/", anchor_log="wire", after="s2", plus=0, within=3, mn=1,
           quote="C12 (`bk:139-140`, `bk:257-258` / 5997009): Episcopacy 51218 on the last piece, the Rook"),
         W(tl, starts(51219, RK_E), 0, 30, "C22 (`bk:201-210` / 5997003, D17): alone the Rook bashes every 5.5 s: four to six casts in 30 s (at the full 11 s rate there are two "
           "or three)", mn=4, mx=6)]
    a = a + tl.acts() + [mark("ae")] + stop_melee()
    st2 = Step("Alone", "The Bishop and the Knight die; the Rook is alone for 30 s", a, c)
    a = [pick("Rook"), kill_to_death("Rook", mk="kr"), w(1), pick("King"), w(1), say(GM_HIT % 1000, "FALLBACK: a GM hit on the King, alone now"), w(2), mark("kz")]
    c = [E("hp- 59970 0/", "wire", after="s3", before="kz", mn=1, premise=True, quote="the Rook is dead; the King is alone; otherwise cannot judge"),
         E("aura- 59967 51228", "wire", anchor="hp- 59970 0/", anchor_log="wire", after="s3", plus=0, within=3, mn=1,
           quote="C1: the King's Invulnerability is off when no piece lives"),
         E("hp- 59967 ", "wire", after="kr", before="kz", mn=1, quote="C1: a GM hit on the King alone takes health")]
    st3 = Step("King", "The Rook dies: the King's Invulnerability ends and a GM hit takes health", a, c)
    add("uk-council-alone", "Kings-Council", "Upper Karazhan Halls: the Kings Council -- invulnerable, Episcopacy, the alone rates (C1, C12, C22)",
        finish(setup, [st1, st2, st3]), 120,
        ["Measures C1, C12, C22. " + KC_NOTE + " The King is hit by GM hits of 1000 while the pieces live (none lands), then the Bishop and the Knight are killed one "
         "after the other and the Rook is alone for 30 s (Episcopacy, the alone bash rate: the interval is chosen at cast time, so the first gap is a normal one: the count "
         "over 30 s is four to six where the normal rate gives two or three), then the Rook dies and the King is hit again. The alone Advance (10 s) is not read: it needs a "
         "player out of melee, One is the only player. The Siege and Horsemen rates are not read: their counts in 30 s do not tell the two rates apart."])


def card_council_fury():
    setup = kc_setup()
    # The Rook dies, the King's Fury starts in the same tick, and the Knight is killed at once (pick, one GM hit): Knight's Glory (+50 % casting speed
    # while he lives, 51224) makes that first Fury a 3.3 s cast, so the Knight's death falls inside it, 1 to 2 s after its start. One step, no hold between
    # the deaths: the pull's read ends at the kill, never 30 s later.
    a = kc_pull() + [w(3), pick("Rook"), mark("kb"), kill_to_death("Rook", mk="kr"),
         wait_for("wire", starts(51229, KC_E), 6, after="kb", mk="f1", c="the King's first Fury has started (it starts in the tick of the Rook's death: read from before the kill, not from its end)"),
         mark("f1e"), pick("Knight"), kill_to_death("Knight", mk="kk"), w(8), mark("kz")]
    first = starts(51229, KC_E)
    launch = "spell 51229 by 59967 "
    c = [prem_att(RK_E, before="kb"), E("hp- 59970 0/", "wire", after="pw", before="f1e", mn=1, premise=True, quote="the Rook is dead (one GM hit); otherwise cannot judge"),
         E(first, "wire", anchor="hp- 59970 0/", anchor_log="wire", after="pw", plus=0, within=1.5, mn=1,
           quote="C2 (`bk:413-427` / 5997001): the King's Fury 51229 within 1.5 s of the Rook's death"),
         E("hp- 59968 0/", "wire", anchor=first, anchor_log="wire", after="kb", plus=0, within=3, mn=1, premise=True,
           quote="the Knight is dead within 3 s of the first Fury's start, inside its 3.3 s cast (Knight's Glory speeds it up while he lives); otherwise cannot judge"),
         F(launch, "wire", after="f1", before="kk", premise=True, quote="the first Fury has not launched before the Knight's death; otherwise cannot judge"),
         F(first, "wire", anchor=first, anchor_log="wire", after="kb", plus=0.3, within=2.7,
           quote="C2 (`bk:413-427`, D14): the second death queues the second Fury behind the first (a Fury in progress finishes): no new Fury starts between the first one's "
                 "start and its launch, 3.3 s later (the rows queue it too, R11)"),
         E(first, "wire", anchor=launch, anchor_log="wire", after="kb", plus=0, within=1.5, mn=1,
           quote="C2: the second Fury starts when the first ends (within 1.5 s of the first one's launch)")]
    st = Step("Queue", "The Rook dies, the Knight dies while the first Fury is cast: the second Fury waits for the first", a, c)
    add("uk-council-fury", "Kings-Council", "Upper Karazhan Halls: the Kings Council -- the Fury at each death, queued (C2, D14)",
        finish(setup, [st]), 60,
        ["Measures C2 (D14). " + KC_NOTE + " The Rook is killed by one GM hit, the Fury is waited for, and the Knight is killed at once (a second or two later). While the "
         "Knight lives, his Glory (+50 % casting speed) makes the first Fury a 3.3 s cast instead of 5 s (casting-time index 6), so the Knight's death falls inside it. "
         "The C++ queues the second Fury behind it, and the rows queue it by a counter on the King (R11): the second starts when the first has ended, never in between."])


NEAR_LUA = ("if UnitName('target') ~= 'Bishop' then return 'near=no-target' end "
            "return 'near=' .. (CheckInteractDistance('target', 3) and 'yes' or 'no')")
FAR_LUA = ("if UnitName('target') ~= 'Bishop' then return 'far=no-target' end "
           "return 'far=' .. ((CheckInteractDistance('target', 2) == nil) and 'yes' or 'no')")


def card_bishop_bolts():
    setup = kc_setup()
    a = kc_pull() + stop_melee() + [walk_to(-11071.6, -1902.08, "FALLBACK: One walks to 8 yd west of the Bishop's spawn (the player's own walk)"),
         pick("Bishop"), w(1), mark("pr0"), lua(NEAR_LUA, "the premise: the Bishop is within 10 yd (CheckInteractDistance 3)"), mark("n0"), w(5), mark("n1")]
    c = [prem_att(RK_E),
         E("near=yes", "lua", after="pr0", before="n1", mn=1, premise=True, quote="the Bishop is selected and within 10 yd of One; otherwise cannot judge"),
         E(starts(51212, BI_E), "wire", after="n0", before="n1", mn=1, quote="C13 (`bk:142-145`): at 8 yd centre to centre (under 10) the Bishop casts the near bolt 51212"),
         F(starts(51213, BI_E), "wire", after="n0", before="n1", quote="C13 (D16): no far bolt 51213 at 8 yd (the rows read the centre distance too, R13)")]
    st1 = Step("Near", "One stands 8 yd from the Bishop: the near bolt", a, c)
    a = [hold_until("trtA", 16), walk_to(-11078.6, -1902.08, "FALLBACK: seven yards further west, 15 yd west of the Bishop's spawn"), pick("Bishop"), w(1), mark("pr1"), lua(FAR_LUA, "the premise: the Bishop is past 11.1 yd"),
         mark("f0"), w(5), mark("f1")]
    c = [E("far=yes", "lua", after="pr1", before="f1", mn=1, premise=True, quote="the Bishop is selected and farther than 11.1 yd from One; otherwise cannot judge"),
         E(starts(51213, BI_E), "wire", after="f0", before="f1", mn=1, quote="C13: at 13-15 yd (over 10) the Bishop casts the far bolt 51213"),
         F(starts(51212, BI_E), "wire", after="f0", before="f1", quote="C13: no near bolt 51212 at 13-15 yd")]
    st2 = Step("Far", "One steps back to 15 yd from the Bishop's spawn: the far bolt", a, c)
    add("uk-bishop-bolts", "Kings-Council", "Upper Karazhan Halls: the Kings Council -- the Bishop's near and far bolt (C13)",
        finish(setup, [st1, st2]), 70,
        ["Measures C13 (D16). " + KC_NOTE + " One walks to 8 yd west of the Bishop's spawn (the walk is a player's own) and then to 15: the distances are premises "
         "(CheckInteractDistance 3 is 10 yd, 2 is 11.1 yd). Between two bolts the Bishop starts a chase at his victim and the next bolt stops it about half a yard on "
         "(both worlds, about every 12 s), so by the Far read he stands up to 2 yd west of his spawn: 15 yd from the spawn leaves 13 or more, 12 left 10.5 "
         "(w1-20261129-083727). The Near step is read about a+5, the Far step about a+30 (the Near step is held to its pull window, 30 s). "
         "The rows split the bolts by the centre distance, as the C++ (R13)."])


def sv_setup():
    return boss_setup("Setup: a new instance at Sanv Tas'dal, the world proof (W2)", SV_G, SV)


BIG_HP = 500000


def big_hp(tag):
    """One's health buffer: `.modify hp` sets the maximum and the health (on One only); read back as UnitHealthMax. The Hatred and the
    Feedback deal their damage by DealDamage, which sends no damage log on either world: the hit is One's `hp-` line, `/500000 (-6000) `."""
    acts = [SELF, w(0.5), say(".modify hp %d" % BIG_HP, "FALLBACK: One's health buffer, so a hit on him stays readable (`hp- player`) far above god mode's 1 HP floor"),
            w(1.5), mark(tag), lua("return 'hpmax=' .. UnitHealthMax('player')", "One's maximum health, read back"), w(0.5), CLEAR]
    chk = E("hpmax=%d" % BIG_HP, "lua", after=tag, within=3, mn=1, premise=True,
            quote="One has %d health (`.modify hp`, read by UnitHealthMax); otherwise cannot judge" % BIG_HP)
    return acts, chk


SV_NOTE = ("Sanv stands outdoors at the far part of the map; One pulls him as a player, one lab account alone. Phases are read from his health pushes "
           "(GM hits of the spell form, a hit a second) to 79, 49 and 19 percent.")


def card_sanv():
    setup = sv_setup()
    tl = TL("trtA", "k", anchor=(att(SV_E), "wire", "pw"))
    c = [prem_att(SV_E),
         W(tl, starts(51198, SV_E), 0.5, 3, "S1 (`bs:50` / 5998107): Netherbolt 51198 at 1.5 s", mn=1),
         W(tl, starts(51195, SV_E), 2, 4.5, "S2 (`bs:48` / 5998105): Nether Banishment 51195 at 3 s", mn=1),
         W(tl, "aura+ player 51195", 2, 5.5, "S2: One is stunned by it", mn=1),
         W(tl, starts(51194, SV_E), 4, 6.5, "S3 (`bs:47` / 5998104): Rift Entanglement 51194 at 5 s", mn=1),
         W(tl, starts(51196, SV_E), 6, 8.5, "S4 (`bs:49` / 5998106): Curse of the Rift 51196 at 7 s", mn=1)]
    a = pull_boss(SV_E, SV, SV_G) + tl.acts() + stop_melee()
    st1 = Step("Kit", "One holds melee beside Sanv: the Netherbolt, the Banishment, the Entanglement, the Curse", a, c)
    tp = TL("trtP", "m", anchor=("seen 59973 hp", "wire", "pb"))
    c = [W(tp, "seen 59973 hp", 0, 3, "S5 (`bs:57-67` / 5998101): under 80 % three Rift Portals 59973 are created", mn=3, mx=3),
         FW(tp, starts(51198, SV_E), 1, 21, "S5 (`bs:84-90`): phase 1 skips the four spells: none is cast in the 20 s after the portals",
            any_=[starts(51195, SV_E), starts(51194, SV_E), starts(51196, SV_E)]),
         W(tp, "melee by 59981 on player", 1, 21, "S5 (`bs:197`): his melee goes on in phase 1 (swing lines on One)", mn=1),
         W(tp, starts(51204, SV_E), 5, 7.5, "S6 (`bs:168-180` / 5998108): Overflowing Hatred 51204 at 6 s into phase 1", mn=1),
         E(starts(51204, SV_E), "wire", anchor="aura- 59981 51204", anchor_log="wire", after="pb", plus=0, within=1, mn=1,
           quote="S6 (`bs:172-181`): the second Hatred starts right after the first one's channel ends (51204 is a 6 s cast and a 6 s channel: its 8.5 s timer is "
                 "due at about 14.5 s, while he still channels, so the next comes about 12 s after the first)")]
    a = rehold(SV) + push_to(SV, 79, mk="p", pre="pb", coarse=(300000, 85)) + [stamp("trtP")] + tp.acts() + stop_melee()
    st2 = Step("Phase one", "His health goes under 80 %: three portals, the four spells stop, the Hatred comes", a, c)
    add("uk-sanv", "Sanv-Tasdal", "Upper Karazhan Halls: Sanv Tas'dal -- the opening kit, phase 1, the Hatred (S1-S6)",
        finish(setup, [st1, st2]), 90,
        ["Measures W2, S1-S6. " + SV_NOTE + " The kit is read from his attack start line; the phase windows from the first portal's create line."])


def card_sanv_feedback():
    setup = sv_setup()
    hp_a, hp_c = big_hp("hm")
    a = pull_boss(SV_E, SV, SV_G) + push_to(SV, 79, mk="p", pre="pb", coarse=(300000, 85)) + [stamp("trtP")] + stop_melee() + hp_a + rehold(SV) + [
        hold_until("trtP", 20), mark("he")]
    c = [prem_att(SV_E), hp_c,
         E(starts(51204, SV_E), "wire", after="pb", before="he", mn=1, premise=True, quote="Overflowing Hatred was cast in phase 1; otherwise cannot judge"),
         E("/%d (-6000) " % BIG_HP, "wire", anchor=starts(51204, SV_E), anchor_log="wire", after="pb", plus=6, within=7.5, mn=1,
           quote="S7 (`sp:262-273`, 51204 / 51203): the Hatred's 6 s cast, then its aura triggers 51203 each second: a hit of 6000 on One (DealDamage: no damage "
                 "log on either world, so the hit is One's health line; the school, D19, is not seen)")]
    st1 = Step("Hatred", "Phase 1: the Overflowing Hatred hits One for 6000 a second", a, c)
    tq = TL("trtQ", "k", anchor=("start 51209 by 59981", "wire", "qb"))
    a = rehold(SV) + push_to(SV, 49, mk="q", pre="qb", coarse=(300000, 55)) + [stamp("trtQ")]
    fb = dict(anchor=starts(51205, SV_E), anchor_log="wire", after="qb")
    c = [W(tq, "start 51209 by 59981", 0, 3, "S8 (`bs:92-100` / 5998102): under 50 % phase 2: Opening the Rift 51209", mn=1),
         W(tq, starts(51205, SV_E), 66, 71, "S8 (`bs:94-96`, `bs:182-194` / 5998110): Rift Feedback 51205 is due 60 s into phase 2; the Hatred due at 55 s is a 6 s cast "
           "and a 6 s channel, which hold it to about 67-68.6 s (a refused Feedback retries each tick)", mn=1),
         E(starts(51205, SV_E), "wire", plus=44, within=3.5, mn=1, mx=1, quote="S8: the next Feedback 45 s after the first one's start", **fb)]
    tq.m(112)
    a = a + tq.acts() + stop_melee()
    st2 = Step("Rift", "Phase 2: Opening the Rift, the first Feedback behind the Hatred, the next 45 s later", a, c)
    a = [pick(SV)] + push_to(SV, 19, mk="p3", pre="pb3", coarse=(300000, 25)) + [mark("p3e"), w(6), mark("p3x")]
    c = [E("aura+ 59981 51207", "wire", after="pb3", before="p3x", mn=1, quote="S10 (`bs:103-109` / 5998103): under 20 % Leader of the Tribe 51207 on him"),
         E("aura+ 59981 51206", "wire", after="pb3", before="p3x", mn=1, quote="S10: and Enrage 51206")]
    st3 = Step("Enrage", "His health goes under 20 %: Leader of the Tribe and Enrage", a, c)
    a = [pick(SV), kill_to_death(SV, mk="kd"), w(10), mark("kz")]
    c = [E("hp- 59981 0/", "wire", after="s4", before="kz", mn=1, premise=True, quote="Sanv is dead (a GM kill); otherwise cannot judge"),
         E("gone 59973 ", "wire", anchor="hp- 59981 0/", anchor_log="wire", after="s4", plus=0, within=1, mn=3, mx=3,
           quote="S13 (`bs:69-82`, module defect 8 fixed): JustDied despawns the three Rift Portals, in the tick of his death"),
         F(DRAENEI[0], "wire", any_=DRAENEI[1:], anchor="hp- 59981 0/", anchor_log="wire", after="s4", plus=0, within=10,
           quote="S13: with the portals gone no draenei follow his death (no create within 10 s of his death line; a draenei a living portal sent before it is legal)")]
    st4 = Step("Death", "Sanv dies by a GM hit: the three portals are gone with him and send no draenei", a, c)
    add("uk-sanv-feedback", "Sanv-Tasdal", "Upper Karazhan Halls: Sanv Tas'dal -- the Hatred, the Feedback, the enrage, his death (S7, S8, S10, S13)",
        finish(setup, [st1, st2, st3, st4]), 220,
        ["Measures S7, S8, S10, S13. " + SV_NOTE + " The Hatred and the Feedback deal their damage by DealDamage (`sp:249-273`), which sends no damage log: the hit is "
         "read as One's health line (`.modify hp 500000` first, so it stays above god mode's floor). S7 is read in phase 1, where few draenei strike One; the school "
         "(D19) has no line on either world. S9 (the Feedback's 12000 without the curse, none with it) is not read: the Curse of the Rift is recast on One every 15 s "
         "(`bs:142-151`, 600 s) and at each Feedback One stands among the draenei of Opening the Rift (one a second for 50 s) and of the portals, whose swings fall in "
         "the same update as the hit, so no health line can say 12000 or its absence. S13 is read as the module's fix (the portals go with his death) and its rows twin, the death event 8140219 (the three portals despawned within 300 yd)."])


# A Riftwalker killed from its full health in one update: only the Form's kill of its caster (the Hatred's ticks are 6000, at most two
# of them have been seen in one update). The kill that follows a Form landing on another Riftwalker.
RW_FORM_KILL = "hp- 59977 0/21305 (-21305)"
# Phase 2 is held this long after the push: a Form on another Riftwalker needs two of them alive at once (a portal sends a Riftwalker
# or a Riftstalker every 30-50 s, each by urand(0, 1)); about 0.6 such Forms a minute.
RW_HOLD = 300


def card_rift_portal():
    setup = sv_setup()
    tp = TL("trtP", "k", anchor=("seen 59973 hp", "wire", "pb"))
    c = [prem_att(SV_E),
         W(tp, "seen 59973 hp", 0, 3, "S5: the three portals are created", mn=3, mx=3),
         W(tp, "seen 59975 hp", 0, 30, "P1 (`bs:218-252` / 5997302): a lost draenei (59975, 59978, 59979) at each portal every 7 s from its create: 7, 14, 21 and "
           "28 s, twelve creates in 30 s", mn=12, mx=12, any_=["seen 59978 hp", "seen 59979 hp"]),
         W(tp, "attack start by 59975 on", 0, 31, "P1: the draenei attack One", mn=1, any_=["attack start by 59978 on", "attack start by 59979 on"]),
         W(tp, "seen 59977 hp", 29, 51.5, "P2 (`bs:254-274` / 5997303): a Riftwalker 59977 or Riftstalker 59976 at 30-50 s", mn=1, any_=["seen 59976 hp"]),
         FW(tp, "melee by 59973 ", 0, 55, "P3 (`bs:222-225` / 5997301): a portal has no melee"),
         FW(tp, "move 59973 ", 0, 55, "P3: a portal does not move")]
    a = pull_boss(SV_E, SV, SV_G) + push_to(SV, 79, mk="p", pre="pb", coarse=(300000, 85)) + [stamp("trtP")] + tp.acts() + stop_melee()
    st1 = Step("Portals", "His health goes under 80 %: the portals send draenei and walkers; they stand still and strike no blow", a, c)
    wk = dict(anchor="seen 59977 hp", anchor_log="wire", after="q")
    c = [E("start 51209 by 59981", "wire", after="qb", before="qz", mn=1, premise=True, quote="phase 2 (Opening the Rift): no Hatred for 55 s; otherwise cannot judge"),
         E(starts(51199, 59977), "wire", plus=2, within=2.5, mn=1,
           quote="P4 (599770, the Riftwalker's spell list): Form Rift Elemental 51199 3 s after the first Riftwalker of phase 2 comes", **wk),
         E("seen 59974 hp", "wire", after="qb", before="qz", mn=1, when=[RW_FORM_KILL],
           quote="P4 (`sp:275-288`): a Form that lands on another Riftwalker creates a Rift Elemental 59974. Read where a Riftwalker dies from "
                 "its full 21305 in one line: the Form kills its caster outright (`DoKillUnit`), the Hatred takes 6000 a tick (two at most in one "
                 "line here), and a Form that lands on its own caster returns before the summon and the kills (caster == target), so that "
                 "death is the Form's on another Riftwalker"),
         E("hp- 59977 0/", "wire", after="qb", anchor="seen 59974 hp", within=1, mn=2,
           quote="P4: the Form kills its caster and its target, two Riftwalkers, in the update that creates the Elemental")]
    a = rehold(SV) + push_to(SV, 49, mk="q", pre="qb", coarse=(300000, 55)) + [stamp("trtQ"), hold_until("trtQ", RW_HOLD), mark("qz")] + stop_melee()
    st2 = Step("Elemental", "Phase 2 held 5 min: the Riftwalkers' Forms, and a Rift Elemental from a Form on another Riftwalker", a, c)
    a = [say(".gm on", "FALLBACK: the raid's wipe; One is a GM again: his threat goes offline (`SetGameMaster`, `setOnlineOfflineState(false)`), so Sanv evades"),
         mark("lv"), w(5), mark("le")]
    c = [E("gone 59973 ", "wire", after="lv", before="le", mn=3, mx=3, quote="S12 (`bs:44-55`, `bs:69-77` / 5998111): the evade resets him: the three portals are destroyed")]
    st3 = Step("Leave", "One is no longer attackable: Sanv evades and the portals go", a, c)
    add("uk-rift-portal", "Sanv-Tasdal", "Upper Karazhan Halls: the Rift Portals -- the draenei, the walkers, the Elemental, the evade (P1-P4, S12)",
        finish(setup, [st1, st2, st3]), 210 + RW_HOLD - 60,
        ["Measures P1-P4, S12. " + SV_NOTE + " The draenei and walkers are read from their create lines. The Rift Elemental (P4) is read in phase 2, whose first 55 s "
         "have no Hatred and whose Hatred then comes every 30-37 s (`bs:171-182`; in phase 1 every 8.5 s, its ticks hitting his own side within 15 yd, "
         "`sp:262-273` effect 2, so a Riftwalker rarely lives through its Form): the Form's "
         "start is read from the first Riftwalker of phase 2. A Form makes an Elemental only when it lands on another Riftwalker "
         "(`sp:275-288` returns when the caster is its own target, the rows' condition 9262009 alike), which needs two Riftwalkers alive at "
         "once: the portals pick a Riftwalker or a Riftstalker by chance, so phase 2 is held 5 min after the push (about 1-3 % of runs see no "
         "such Form; the Elemental and the deaths are then cannot be judged, never FAILED). The Elemental is read where a Riftwalker dies from "
         "its full health in one line (the Form's kill of its caster), the two deaths in the Elemental's own update. The evade is made by `.gm on`, the wipe's "
         "stand-in: `Player::SetGameMaster` puts One's threat offline and stops his combat, so Sanv has no target and resets."])


def inc_pull():
    return hop_to(INC_G, "One beside the boss again, where he stands now", wait=1) + [
        mark("pw"), say(".gm off", "One is a player beside the boss (the proximity aggro)"), w(1), say(".gm visible on"), w(0.5),
        wait_for("chat", INC_YELL, 30, after="pw", mk="a", c="his aggro yell"), stamp("trtA")]


def inc_kill(n):
    return [mark("kw%d" % n), until("return trtkn('%s', '%s')" % (LS, GM_KILL), every=0.6, mx=40,
            c="FALLBACK: one watcher killed by one GM hit (one tick selects, the next hits)"), w(1.5)]


def card_incantagos_watchers():
    setup = setup_step("Setup: out of any instance, the instances unbound (the hop into the new instance is the next step: its creates are read)",
                       start_acts() + to_outside(), [])
    a = hop_to(INC_G, "into a fresh instance at Incantagos's guid") + ai_read(INC) + [lua(LUA_UK2, "the card's kill helpers"), pick(INC), w(1), mark("sk"),
         lua("return trtstack()", "the Draconic Ley Charge stacks on him (the largest count of his buffs)"), w(0.5), mark("sk2")]
    c = ai_checks(INC) + [
         E("seen 59989 hp", "wire", after="s1", before="sk", mn=4, mx=4, quote="N1 (`bi:103-137` / 6194601): four Manascale Ley-Seekers are created at the entry"),
         E("51187 51187 51187 51187", "wire", after="s1", before="sk", mn=1,
           quote="N2 (`bi:103-137` / 8140013): each watcher channels Arcane Channeling 51187 at him: four holders of the 51187 aura in his list (a seen or auras "
                 "line; the channels start at the grid load, before One is in the map, so their start lines are not sent to him)"),
         E("stack=4", "lua", after="sk", before="sk2", mn=1, quote="N1 (`bi:77-91`): the Draconic Ley Charge 51176 stands at four stacks (D20)")]
    st1 = Step("Entry", "A new instance at Incantagos: four watchers, the channels, four stacks", a, c)
    a = inc_pull()
    for i in range(1, 5):
        a += inc_kill(i)
    a += [mark("kz"), wait_for("chat", INC_VULN, 10, after="kw4", mk="v", c="the emote after the last watcher"), pick(INC), w(0.5), FACE, MELEE_ON, w(12), mark("ve")]
    c = [E(INC_YELL, "chat", after="pw", before="ve", mn=1, mx=1, quote="N5 (`bi:66-69` / 6194603): the aggro yell 52135, once"),
         E("hp- 59989 0/", "wire", after="pw", before="kz", mn=4, premise=True, quote="the four watchers are dead (one GM hit each); otherwise cannot judge"),
         E("61946 51176 x3", "wire", after="kw1", before="kw3", mn=1, quote="N3 (`bi:139-150`, `bi:77-91` / 8140014): after the first watcher's death the stacks are three"),
         E("gone 59989 ", "wire", after="kw1", before="ve", mn=4, quote="N3: each dead watcher despawns 10 s after its death (four destroys, the last 10 s after the emote)"),
         E(INC_VULN, "chat", after="kw4", before="ve", mn=1, quote="N4 (`bi:81-86` / 6194607): the last watcher's death: the emote 52134 'becomes vulnerable'"),
         E("aura- 61946 51176", "wire", after="kw4", before="ve", mn=1, quote="N4: the Draconic Ley Charge is off him"),
         F("aura+ 61946 51176", "wire", after="kz", before="ve", quote="N4: no new Ley Charge stack after the last watcher"),
         E("hp- 61946 ", "wire", after="v", before="ve", mn=1, quote="N4: One's swings now take health from him")]
    st2 = Step("Kill", "One pulls him and kills the four watchers one at a time: the yell, the stacks, the emote", a, c)
    add("uk-incantagos-watchers", "Incantagos", "Upper Karazhan Halls: Ley-Watcher Incantagos -- the four watchers, the stacks, the emote (N1-N5)",
        finish(setup, [st1, st2]), 90,
        ["Measures W2, N1-N5. The Setup only leaves the instance and unbinds: the hop into the new instance is the Entry step, so the watchers' create lines, their four "
         "channels and the stack count (read by Lua over his buffs) are read there. The pull is the proximity aggro (`.gm off` at the boss). The watchers are killed by one GM "
         "hit each, a selection tick before it. The vulnerable emote is the last watcher's death."],
        setup_reason="the Setup leaves any instance and unbinds: the hop into the fresh instance is the Entry step, whose create lines the card reads")


def card_incantagos_p1():
    setup = boss_setup("Setup: a new instance at Incantagos, the world proof (W2)", INC_G, INC)
    tg = TL("trtA", "g", anchor=(INC_YELL, "chat", "pw"))
    tv = TL("trtV", "m", anchor=(INC_VULN, "chat", "pw"))
    a = [lua(LUA_UK2, "the card's kill helpers")] + inc_pull() + tg.acts()
    for i in range(1, 5):
        a += inc_kill(i)
    a += [wait_for("chat", INC_VULN, 10, after="kw4", mk="v", c="the emote: phase 1"), stamp("trtV")] + tv.acts() + [mark("pe")]
    k78, k79, k85, k80 = cast(51178, INC_E), cast(51179, INC_E), cast(51185, INC_E), cast(51180, INC_E)
    ll = dict(anchor="spell 51185 by 61946", anchor_log="wire", after="v")
    c = [E(INC_YELL, "chat", after="pw", before="pe", mn=1, premise=True, quote="he attacks One (the aggro yell); otherwise cannot judge"),
         E("hp- 59989 0/", "wire", after="pw", before="pe", mn=4, premise=True, quote="the four watchers are dead; otherwise cannot judge"),
         E(INC_VULN, "chat", after="pw", before="pe", mn=1, premise=True, quote="the emote: he is vulnerable, phase 1; otherwise cannot judge"),
         W(tg, starts(51181, INC_E), 6, 8.5, "N9 (`bi:58`, `bi:250-258` / 6194615): Gaze of Incantagos 51181 at 7 s", mn=1),
         W(tg, "aura+ player 51181", 6, 10, "N9: One is feared", mn=1),
         W(tv, k80["text"], 13, 30, "N6 (`bi:186-230` / 6194613): Blizzard 51180 at 14-17 s into phase 1; a due timer waits behind his casts and channels "
           "(the Missiles, the Gaze), so the window is wide above", mn=1, any_=k80["any_"]),
         W(tv, k79["text"], 29, 52, "N6 (6194611): Whelps 51179 at 30-35 s; the Ley-Line (due at 30 s) is checked after it, but a Whelps due later than a "
           "free Ley-Line waits behind its 3 s cast and the 15 s siphon (Arcane Channeling), then maybe the Ley-Seeker's cast (checked first): up to about 50 s", mn=1, any_=k79["any_"]),
         W(tv, k85["text"], 29, 43.5, "N6 (6194612): Ley-Line Disturbance 51185 at 30 s, behind a channel then running", mn=1, any_=k85["any_"]),
         W(tv, k78["text"], 44, 66.5, "N6 (6194610): Summon Ley-Seeker 51178 at 45-55 s, behind his casts", mn=1, any_=k78["any_"]),
         E("seen 59982 hp", "wire", plus=0, within=1.5, mn=1, any_=["seen 59983 hp", "seen 59984 hp", "seen 59985 hp", "seen 59986 hp", "seen 59987 hp"],
           quote="N7 (`sp:72-102` / 9262001): the Ley-Line's launch creates an Affinity (59982-59987) at his home", **ll),
         E("spell 51187 by 61946", "wire", plus=0, within=1.5, mn=1, quote="N7: he siphons it (Arcane Channeling 51187, triggered: its launch line)", **ll),
         E("aura+ 61946 26662", "wire", plus=14, within=2.5, mn=1,
           quote="N8 (`sp:84-97` / 9262010, D22): 15 s on, with the Affinity alive: Berserk 26662 on him (a 300 s aura: the first Ley-Line's)", **ll),
         E("becomes enraged", "chat", plus=14, within=2.5, mn=1, quote="N8 (`sp:93`): and the emote 2384 '%s becomes enraged!'", **ll),
         E("hp- 59982 0/", "wire", plus=14, within=2.5, mn=1, any_=["hp- 5998%d 0/" % i for i in range(3, 8)],
           quote="N8 (`sp:96`): the Affinity dies (DoKillUnit)", **ll),
         W(tv, starts(51184, INC_E), 0, 29, "N10 (`bi:262-270` / 6194616): Arcane Missiles 51184 or the Guided Ley-Beam 51182 every 8-12 s, each a channel the "
           "other timers wait behind: two to four casts in the 29 s before the Ley-Line", mn=2, mx=4, any_=[starts(51182, INC_E)])]
    st1 = Step("Phase one", "The four watchers die: the Gaze, the Blizzard, the Whelps, the Ley-Line, its Affinity and the Berserk, the Ley-Seeker, the Missiles", a, c)
    tl = TL("trtL", "j", anchor=("spell 51185 by 61946", "wire", "s2"))
    a = [wait_for("wire", "spell 51185 by 61946", 45, after="s2", mk="ll", c="the next Ley-Line Disturbance"), stamp("trtL")] + tl.acts() + [mark("be")]
    c = [E("spell 51185 by 61946", "wire", after="s2", before="be", mn=1, premise=True, quote="a Ley-Line Disturbance came; otherwise cannot judge"),
         W(tl, "spell 1449 by 5998", 14, 16.5, "N8 (`sp:95`, D23): 15 s on the Affinity sends the SPELL_GO 1449 (from itself, 59982-59987; the rows by 9262010's go-only cast)", mn=1)]
    st2 = Step("Visual", "The next Affinity lives 15 s: its visual", a, c)
    add("uk-incantagos-p1", "Incantagos", "Upper Karazhan Halls: Ley-Watcher Incantagos -- phase 1: the Gaze, the timers, the Ley-Line (N6-N10)",
        finish(setup, [st1, st2]), 150,
        ["Measures N6-N10. The Gaze (N9) is read from his aggro yell (his clock); the four watchers are killed by one GM hit each, and the phase 1 timers (N6, N10) are "
         "read from the vulnerable emote; a due timer waits behind his casts and channels, so those windows are wide above. The Ley-Line Disturbance (N7) comes at 30 s: "
         "its Affinity, the siphon, the Berserk, the enraged emote and the Affinity's death are read from its launch line (the rows' 15 s is in milliseconds, R5). The SPELL_GO 1449 (N8) is read at the next Ley-Line in its own step (the rows send it by a go-only cast, R16)."])


def card_incantagos_p2():
    setup = boss_setup("Setup: a new instance at Incantagos, the world proof (W2)", INC_G, INC)
    tq = TL("trtQ", "k", anchor=(INC_YELL2, "chat", "pb"))
    a = [lua(LUA_UK2, "the card's kill helpers")] + inc_pull()
    for i in range(1, 4):
        a += inc_kill(i)
    a += push_to(INC, 39, mk="p", pre="pb", coarse=(300000, 45)) + [stamp("trtQ")] + tq.acts() + [mark("pe")]
    k86 = cast(51186, INC_E)
    c = [E(INC_YELL, "chat", after="pw", before="pe", mn=1, premise=True, quote="he attacks One (the aggro yell); otherwise cannot judge"),
         E("hp- 59989 0/", "wire", after="pw", before="pb", mn=3, premise=True, quote="three watchers are dead, one lives; otherwise cannot judge"),
         E(INC_YELL2, "chat", after="pb", before="pe", mn=1, mx=1, quote="N11 (`bi:180-184` / 6194609): under 40 % the yell 52136, once, with a watcher alive"),
         W(tq, k86["text"], 12, 24.5, "N12 (`bi:61`, `bi:236-244` / 6194614): Curse of Manascale 51186 at 13 s into phase 2; a due timer waits behind his casts and "
           "channels (the Blizzard, the Missiles)", mn=1, any_=k86["any_"])]
    st1 = Step("Push", "Three watchers die, his health goes under 40 %: the yell, phase 2, the Curse of Manascale", a, c)
    # the GM hit writes no chat line: a `.gps` reply after the death is the chat line the forbid's window needs to be a live window
    a = [mark("kk"), until("return trtkn('%s', '%s')" % (LS, GM_KILL), every=0.6, mx=40, c="FALLBACK: the last watcher killed by one GM hit"), w(1.5), mark("kd"), w(6),
         mark("gp"), say(".gps", GPS), wait_for("chat", "X: ", 20, after="gp"), w(2), mark("rz")]
    c = [E("hp- 59989 0/", "wire", after="kk", before="rz", mn=1, premise=True, quote="the fourth watcher is dead; otherwise cannot judge"),
         F(INC_YELL2, "chat", after="kk", before="rz",
           quote="N13 (D24, module defect 3): the last watcher's death under 40 % does not yell again (both modes keep phase 2)")]
    st2 = Step("Recount", "The fourth watcher dies while he is under 40 %: no second yell", a, c)
    add("uk-incantagos-p2", "Incantagos", "Upper Karazhan Halls: Ley-Watcher Incantagos -- phase 2: the yell, the Curse, the recount (N11-N13)",
        finish(setup, [st1, st2]), 130,
        ["Measures N11-N13. Three watchers are killed by one GM hit each and his health is pushed to 39 percent with one watcher alive (the yell, phase 2, the Curse of "
         "Manascale), then the fourth watcher is killed. N13 reads one yell only: the C++ keeps phase 2 on the watcher's death (module defect 3, fixed) "
         "and the rows do too."])


LOOT2_ITEMS = (41403, 41485, 69001)


def card_loot_2():
    setup = boss_setup("Setup: a new instance at Incantagos, the world proof (W2)", INC_G, INC)
    a = [lua(LUA_LOOT, "the card's item helpers"), lua(LUA_UK2, "the card's kill helpers"), SELF] + [lua("return trtclear(%d)" % i) for i in LOOT2_ITEMS] + [w(1.5)]
    a += base_acts(LOOT2_ITEMS) + [mark("bf"), lua("return 'free=' .. trtfree() .. ' end'", "One's free bag slots"), w(0.5), mark("bfe")]
    c = [E("free=", "lua", after="bf", before="bfe", mn=1, premise=True, any_=["free=%d end" % n for n in range(12, 81)],
           quote="One's bags hold 12 free slots or more; otherwise cannot judge")]
    st0 = Step("Bags", "The item counts are taken, the bags have room", a, c, control=True)

    def boss_loot(name, entry, guid, tag, want, quote_row, pre_kills=(), pre_acts=(), pull=False):
        a = hop_to(guid, "One beside the boss, an unseen GM", wait=6) + [CLEAR] + list(pre_acts)
        for pc in pre_kills:
            a += [pick(pc), kill_to_death(pc), w(1.5)]
        if pull:
            a += pull_boss(entry, name, guid, pw="pw" + tag) + [w(1.5)]
        a += [mark("kk" + tag), pick(name), kill_to_death(name, mk="kd" + tag), w(3), mark("kde" + tag)]
        a += corpse_hop(guid, "One onto the corpse") + [say(".gm off", "One is a player for the loot click"), w(1), lua(AUTO_LOOT % ("1", "1"), "auto loot on")]
        a += loot_pass(guid, "One right-clicks the corpse") + [mark("l1" + tag)]
        for _ in range(5):
            a += loot_pass(guid, "One right-clicks the corpse", first=False)
        a += [lua(AUTO_LOOT % ("0", "0"), "auto loot back"), lua("return '%s ' .. %s" % (tag, want), "the deltas"), w(1), mark("ge" + tag),
              say(".gm on", "FALLBACK: One is a GM again for the next hop"), w(1)]
        c = [E("hp- %d 0/" % entry, "wire", after="kk" + tag, before="kde" + tag, mn=1, premise=True, quote="%s is dead; otherwise cannot judge" % name),
             E("loot=", "lua", after="kd" + tag, before="l1" + tag, mn=1, any_=["loot=%d:" % n for n in range(1, 21)],
               quote="%s: the corpse's first window holds loot rows" % quote_row)]
        return a, c

    wk = []
    for i in range(1, 5):
        wk += inc_kill(i) + [w(10)]
    a, c = boss_loot(INC, INC_E, INC_G, "in", "'41403=' .. trtgot(41403)", "L5", pre_acts=wk)
    c.append(E("hp- 59989 0/", "wire", after="kw1", before="kkin", mn=4, premise=True,
               quote="the four watchers are dead first: their Draconic Ley Charge (four stacks of -25 % damage taken, 51176) is off him; otherwise cannot judge"))
    c.append(E("in 41403=1", "lua", after="kdin", before="gein", mn=1, quote="L5 (SHEET 1.14): Enchanted Amethyst 41403 once from Incantagos's corpse (100 %)"))
    st1 = Step("Incantagos", "One kills Incantagos and loots: the Enchanted Amethyst", a, c)
    a, c = boss_loot(SV, SV_E, SV_G, "sv", "'41485=' .. trtgot(41485) .. ' 69001=' .. trtgot(69001)", "L6")
    c.append(E("sv 41485=1 69001=1", "lua", after="kdsv", before="gesv", mn=1, quote="L6 (SHEET 1.14): Pristine Ley Crystal 41485 and the Tiny Warp Stalker 69001 once each (100 %)"))
    st2 = Step("Sanv", "One kills Sanv Tas'dal and loots: the Ley Crystal, the Tiny Warp Stalker", a, c)
    a, c = boss_loot(KC, KC_E, KC_G, "kg", "'41485=' .. trtgot(41485)", "L7", pre_kills=("Bishop", "Knight", "Rook"), pre_acts=[lua("return trtbase(41485)", "the base of 41485 again")],
                     pull=True)
    c.append(E(att(KC_E), "wire", after="pwkg", within=30, mn=1, premise=True,
               quote="the King, alone, attacks One: his Invulnerability goes only in his combat update (`bk:466-467`); otherwise cannot judge"))
    c.append(E("kg 41485=1", "lua", after="kdkg", before="gekg", mn=1, quote="L7 (SHEET 1.14): Pristine Ley Crystal 41485 once from the King's corpse (loot 2000205, 100 %)"))
    st3 = Step("King", "One kills the three pieces, pulls the King alone, kills him and loots: the Ley Crystal", a, c)
    a = [SELF] + [lua("return trtclear(%d)" % i) for i in LOOT2_ITEMS] + [
        w(1.5), say(".god on", "the Restore: god on"), w(1), mark("rs"), lua("return 'restored'"), w(0.5), mark("rse")]
    c = [E("restored", "lua", after="rs", before="rse", mn=1, premise=True, quote="the Restore ran")]
    st4 = Step("Restore", "Restore: the items leave One", a, c, control=True)
    add("uk-loot-2", "_dungeon", "Upper Karazhan Halls: the loot of Incantagos, Sanv Tas'dal and the King (L5-L7)",
        finish(setup, [st0, st1, st2, st3, st4]), 220,
        ["Measures L5-L7. One kills each boss of part 2 in turn by GM hits while an unseen GM (no boss aggros, so no stun or fear is on him at the loot) and loots the corpse "
         "as a player: a pass per bind-on-pickup row plus a spare. Incantagos is killed after his four watchers (their Ley Charge stacks take all his damage, `bi:77-91`); "
         "each watcher's corpse goes in 10 s before the next pick. The King is killed after the Bishop, the Knight and the Rook, and only once he is pulled: his "
         "Invulnerability is removed in his combat update alone (`bk:466-467`). His queued Furies (one per dead piece) are 5 s casts; he dies before the first ends. "
         "Draconic Focus 41373 (L5) is not read: the quest 41312 asks 41371, so no quest on One makes it drop (SHEET 1.14). Item counts are read by Lua before and "
         "after; the gear is not judged."],
        lead="One")


BUILDERS = [card_gnarl_moons, card_gnarl_kit, card_gnarl_intermission, card_anomalus, card_anomalus_zone, card_anomalus_bands,
            card_kruul, card_kruul_enrage, card_echo, card_echo_ire, card_echo_phases, card_loot_1,
            card_council_pieces, card_council_pawns, card_council_rook_dead, card_council_knight_dead, card_council_bishop_dead, card_council_alone,
            card_council_fury, card_bishop_bolts, card_sanv, card_sanv_feedback, card_rift_portal, card_incantagos_watchers, card_incantagos_p1,
            card_incantagos_p2, card_loot_2]

RELEASE = chr(92).join(["dist", "trt-0.2.1-67782d8b8-b78eea3e72"])


def lead_note():
    return ("Lead faction: One (Alliance): Karazhan lies in Deadwind Pass, every boss is hostile to both factions and the raid is neutral content, so One "
            "leads (SHEET 4.1).")


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Upper-Karazhan-Halls/uk_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Upper-Karazhan-Halls/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: w2. Rows run: w1.")
    L.append("# TC release: the %s release." % RELEASE)
    for h in [c.lead_why or lead_note(), WORLD_TXT] + list(c.header):
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    if c.companion:
        L.append("companion = [%s]   # the bots of the party, brought in by the Party step of the card"
                 % ", ".join("{ name = %s, role = %s }" % (jstr(n), jstr("ranged" if n == "Mago" else "dps")) for n in c.companion))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "keep"')
    L.append("trash_why = %s" % jstr(c.trash_why or TRASH_WHY))
    if c.setup_reason:
        L.append("setup_reason = %s" % jstr(c.setup_reason))
    if c.god_off:
        L.append("god_off_reason = %s" % jstr(c.god_off))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "uk"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Upper-Karazhan-Halls"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-upper-karazhan-halls/",')
    L.append("]")
    L.append("dungeon = %s" % jstr(DISPLAY))
    L.append("depends = [")
    for d in ["core:modules/mod-upper-karazhan-halls/", "rows:uk-rows", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv([c.lead] + list(c.companion)))
    L.append("group = %s" % ("true" if c.companion else "false"))
    L.append("")
    L.append("[needs]")
    L.append("map = 814")
    L.append("instanced = true")
    L.append('module = "mod-upper-karazhan-halls"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = %s" % ("true" if "Two" in c.companion else "false"))
    L.append("")
    for st in c.steps:
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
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


TRASH_WHY = ("the card plays in a fresh instance at its subject (a hop lands there); the Setup does only its subject and nothing is cleared: the party "
             "is god, and no window reads an entry but the card's own or one the boss summons")


def put(path, text):
    """LF, written as bytes; a file already equal is left alone."""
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


def update_map(cards):
    path = os.path.join(ROOT, "MAP.tsv")
    with open(path, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = [x for x in raw.split(nl) if x != ""]
    head, rows = lines[0], [x.split("\t") for x in lines[1:]]
    mine = {c.cid for c in cards}
    kept = [r for r in rows if r[0] not in mine]
    for c in sorted(cards, key=lambda c: (DUNGEON, c.group, c.cid)):
        key = (DUNGEON, c.group, c.cid)
        at_ = 0
        for i, r in enumerate(kept):
            if (r[1], r[2], r[0]) <= key:
                at_ = i + 1
        kept.insert(at_, [c.cid, DUNGEON, c.group])
    text = nl.join([head] + ["\t".join(r) for r in kept]) + nl
    if text != raw:
        DIRTY.append(path)
        if not CHECK_ONLY:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)


def main():
    for b in BUILDERS:
        b()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
    if "--map" in sys.argv:
        update_map(CARDS)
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
