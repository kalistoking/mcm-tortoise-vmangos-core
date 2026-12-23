import math
import os
import re
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Emerald-Sanctum"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Emerald Sanctum"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Emerald-Sanctum/es_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []

sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "es_floor.tsv"), "test-cases/Emerald-Sanctum/es_cards.py", check=CHECK_ONLY)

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
        d["when"] = when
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


SETUP_REASON = ("the Setup is the new-sanctum entry every card needs (the unbind, the hop into a fresh sanctum at the card's subject, the W2 read of the AI class) and kills nothing but what the card names: the easy mode needs Erennius dead by one GM hit, the hard mode leaves him alive")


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


def add(*a, **k):
    CARDS.append(Card(*a, **k))


# ---------------------------------------------------------------- the lair: places, entries, Lua


WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-emerald-sanctum loaded: boss_solnius, boss_erennius and the room's trash) and "
             "on a rows world (rows run: i3 / w1, the module not loaded: the rows package of the sanctum). The world picks the mode; the card neither "
             "cleans nor switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's unit says the module's class where the module runs and "
             "CreatureEventAI where the rows do). A step carries an `expect_fail` only where a named rows item (R1, R5, R7) or a named module defect "
             "(1: slot 8, 5: the second pull) is still open; every other step is judged on both modes. Quote keys: SHEET section 1 row ids (E Erennius, "
             "S / H / T / P / B / D / Y Solnius, the trash and the dispels), L = SHEET 1.13. Marks: pw = the pull's start, e / a = the boss's attack start, "
             "p59 = the push under 60 %, s = the sleep yell, d = his death. Windows are the C++ timer plus 1.5 s on the upper edge and minus 1 s on the lower; "
             "a spell read is `start <id> by <entry>`. No eyes clauses: the transform is the `.npc info` display line, the portals and the adds are create / "
             "destroy lines. Plays like a player: the walk-in, the gossip click, the melee hold; GM only for the setup (the unbind, the hops, `.god`), the "
             "reads (`.npc info`, `.npc aiinfo`, `.gps`, `.debug instancedata`) and the damage that stands in for the raid (`.damage` in the spell form, one hit a "
             "second, never an area one). The walk in from Hyjal is a FALLBACK (`.go` into a fresh sanctum), said in each Setup. Every card enters a sanctum of "
             "its own (the unbind, then a hop), so the cards run in parallel on one world. Do not run between 02:00 and 03:00 (event 152 makes map-0 console "
             "errors).")


# ---------------------------------------------------------------- the sanctum: places, entries, Lua

HYJAL = FLOOR.go(1, 4819.1, -1746.3, 1157.0, "Hyjal before the Sanctum: leaves any instance")
UNBIND = ".instance unbind 807"
SOL, SOL_E, SOL_G = "Solnius", 60748, 2570721
ERE, ERE_E, ERE_G = "Erennius", 60747, 2570746
# Solnius's home is (3320.08, 3042.30, 25.27); the hop lands 15 yd west of it, a fresh sanctum, Erennius (90 yd north) alive
SOL_HOP = FLOOR.go(807, 3305, 3042, 25.3, "Solnius's room, 15 yd west of his home: a hop into a fresh sanctum")
CHEST_AT = (3279.0, 3044.0)  # the chest 2020042 stands at (3276.22, 3043.95): within reach of a click
FAR_WEST = (3256.0, 3044.0)  # 64 yd west of his home: beyond the 50 yd of the sleep check (P3)
GM_HIT = ".damage %d 1 585"  # a GM hit in the spell form
GM_KILL = GM_HIT % 3000000

Y_GOSSIP = "You think you can interfere with my eternal duty"
Y_SLEEP = "The Dream beckons us all"
Y_SOL_DEATH = "I have waited so long"
Y_ERE_END = "The shadow, it fades"
Y_ERE_AGGRO = "You will not disturb the Awakener"
Y_ERE_KILL = "Your efforts will disturb everything"
Y_ERE_DEATH = "The shadow must not prevail"
OPTION = "I have come to put an end to you"
PORTAL_X = ["at 3334.9 ", "at 3329.9 ", "at 3324.8 "]  # the portals' x on the wire (`bs:31-36`): a creature or object created at one
MAJORS = [60743, 60745, 60746, 61212]
MAJOR_NAMES = "'Sanctum Dragonkin', 'Sanctum Wyrmkin', 'Sanctum Scalebane', 'Sanctum Supressor'"

LUA_ES = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'CHAT_MSG_SYSTEM' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "end end) end return 'watch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtpick(n) ClearTarget() TargetByName(n, true) if UnitIsDead('target') then TargetNearestEnemy() end "
    "return UnitName('target') == n and not UnitIsDead('target') end "
    "function trtpct(n) if UnitName('target') ~= n or UnitIsDead('target') then ClearTarget() TargetByName(n, true) end "
    "if UnitName('target') ~= n then return 100 end return UnitHealth('target') * 100 / UnitHealthMax('target') end "
    "function trtdead(n) TargetByName(n, true) if UnitName('target') == n and UnitIsDead('target') then return true end return false end "
    "function trtopts() local o = { GetGossipOptions() } return table.getn(o) / 2 end "
    "function trthas(label) local o = { GetGossipOptions() } local n = 0 for i = 1, table.getn(o), 2 do "
    "if string.find(o[i], label, 1, true) then n = n + 1 end end return n end "
    "function trtsel(label) local o = { GetGossipOptions() } for i = 1, table.getn(o), 2 do "
    "if string.find(o[i], label, 1, true) then SelectGossipOption((i + 1) / 2) return 'picked ' .. o[i] end end return 'no option ' .. label end "
    "function trtismaj(n) return n == 'Sanctum Dragonkin' or n == 'Sanctum Wyrmkin' or n == 'Sanctum Scalebane' or n == 'Sanctum Supressor' end "
    "function trtmaj() local names = { " + MAJOR_NAMES + " } "
    "for i = 1, 4 do ClearTarget() TargetByName(names[i], true) "
    "if UnitName('target') == names[i] and not UnitIsDead('target') and CheckInteractDistance('target', 4) then return true end end "
    "for k = 1, 10 do TargetNearestEnemy() local n = UnitName('target') "
    "if n and trtismaj(n) and not UnitIsDead('target') and CheckInteractDistance('target', 4) then return true end end "
    "ClearTarget() return false end "
    "function trtnear() for k = 1, 4 do TargetNearestEnemy() "
    "if UnitExists('target') and not UnitIsDead('target') and CheckInteractDistance('target', 4) then return true end end "
    "ClearTarget() return false end "
    "return 'helpers'")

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


class TL:
    """One step's clock: marks and actions at seconds after the stamp `var`. A mark is placed by the clock (a window's edge); the
    windows of a step are read between its marks (a window cannot cross a step, so a later step stamps its own)."""

    def __init__(self, var, pre, anchor=None):
        """`anchor` = (text, log, after): the line the stamp's wait_for waited for. The windows are then counted from that line itself
        (`anchor_on`, `anchor_plus`): the stamp lands up to a second or more after it (w2-20261127-112446: 1.16 s), which cut a window's
        lower edge; the clock still places the holds."""
        self.var, self.pre, self.items, self.names = var, pre, [], set()
        self.anchor = anchor

    def m(self, t):
        name = self.pre + ("%g" % t).replace(".", "p")
        if name not in self.names:
            self.names.add(name)
            self.items.append((t, 0, [mark(name)]))
        return name

    def do(self, t, acts):
        self.items.append((t, 1, list(acts)))

    def acts(self):
        out, last = [], None
        for t, _, a in sorted(self.items, key=lambda x: (x[0], x[1])):
            if t != last:
                out.append(hold_until(self.var, t))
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


def att(entry):
    return "attack start by %d on " % entry


def start_acts():
    return [mark("s0"), say(".gm on", "FALLBACK, setup: GM for the hops and the reads"), w(1),
            say(".god on", "One cannot die: the fights are read, not survived"), w(1),
            say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible)"), w(0.5),
            lua(LUA_ES, "the card's Lua helpers"), lua("return trtwatch()", "the swing and the `.gps` parse are armed"), w(0.5)]


def to_outside():
    return [say(HYJAL, "FALLBACK, setup: out of any instance, Hyjal before the Sanctum"), w(6),
            until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside: a say sent while the client still loads is lost"), w(2),
            mark("ub"), say(UNBIND, "FALLBACK, setup: the next entry is a new instance (the walk in from Hyjal is not what the card tests)"),
            wait_for("chat", "instances unbound: ", 10, after="ub", c="read from the say: the reply can land before the wait's first tick")]


def hop_to(guid, why, wait=8):
    return [say(".go creature %d" % guid, "FALLBACK, setup: %s; .go creature follows the live spot of a pathing unit" % why), w(wait)]


def ai_read(name, tag=""):
    """W2: a fresh pick of the unit (as a GM), a `.gps` round trip as the barrier, then `.npc aiinfo` waited for."""
    return [CLEAR, pick(name, every=0.5, mx=20),
            mark("gb" + tag), say(".gps", "FALLBACK, a GM read: the barrier, the selection reaches the server before `.npc aiinfo`"),
            wait_for("chat", "X: ", 20, after="gb" + tag),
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


def kill_ere_acts():
    """Erennius dead at his spot, as a GM (unseen, nothing aggroes), one hit over his whole health: the hard mode is not the subject."""
    return hop_to(ERE_G, "into a fresh sanctum at Erennius") + [
        CLEAR, mark("ek"),
        until("if UnitName('target') ~= 'Erennius' then TargetByName('Erennius', true) end return UnitName('target') == 'Erennius' and UnitIsDead('target')",
              every=1, mx=10, sayc=GM_KILL, face=True,
              c="FALLBACK, setup: one GM hit over his whole health, said until he is dead (the card is Solnius's, slot 8 = 3 means no hard mode)"),
        w(1.5), mark("eke"), CLEAR]


def sol_setup(text, kill_ere=True):
    """A new sanctum at Solnius's room: Erennius dead (the easy mode) or alive and not pulled (the hard mode), the AI read on Solnius."""
    acts = start_acts() + to_outside()
    chk = []
    if kill_ere:
        acts += kill_ere_acts()
        chk.append(E("hp- 60747 0/", after="ek", before="eke", mn=1, premise=True,
                     quote="Erennius is dead before the pull (the GM hit landed): the easy mode; otherwise cannot judge"))
    acts += [say(SOL_HOP, "FALLBACK, setup: Solnius's room, 15 yd west of his home"), w(6)]
    acts += ai_read(SOL)
    return setup_step(text, acts, chk + ai_checks("Solnius"))


def er_setup(text):
    acts = start_acts() + to_outside() + hop_to(ERE_G, "into a fresh sanctum at Erennius") + ai_read(ERE)
    return setup_step(text, acts, ai_checks("Erennius"))


def trash_setup(text, guid, name):
    acts = start_acts() + to_outside() + hop_to(guid, "into a fresh sanctum at the pack's guid %d" % guid) + ai_read(name)
    return setup_step(text, acts, ai_checks(name))


# ---- the gossip, the pulls

def walk_in(tag):
    """One walks to Solnius as a player does (FollowUnit refuses creatures): he turns to him, then legs of 8, 4, 2 yd."""
    return [pick(SOL, every=0.5, mx=16), w(0.5), FACE] + [A({"walk": y}, "One walks %g yd toward Solnius" % y) for y in (8, 4, 2)] + [w(0.5)]


def gossip_acts(tag="", judged=False):
    """The gossip as a player plays it: GM off, the walk to Solnius, the click, the one option picked, then the first swing.
    The pick turns him hostile (faction 14) but a faction change sends no sight notice (`Unit::SetFactionTemplateId` schedules no AI
    notify, only a move does), so a player standing still is not seen: the player's swing pulls him, as in the old a40c's first blow.
    The marks: g0 the start, n0 / n1 / n2 the reads, f0 / f1 the faction reads, a his attack start."""
    a = [mark("g0" + tag), mark("gm" + tag), say(".gm off", "One is a player for the gossip: a GM never sees the click's flags"), w(1), say(".gm visible on"), w(0.5)] + walk_in(tag)
    if judged:
        a += [mark("n0" + tag), lua("if UnitName('target') ~= 'Solnius' then TargetByName('Solnius', true) end return 'n0 attack=' .. tostring(UnitCanAttack('player', 'target'))",
                                    "S1: before the gossip he cannot be attacked"), w(0.5), mark("n0e" + tag),
              mark("f0" + tag), say(".npc info", "FALLBACK, a GM read: his faction"), wait_for("chat", "Faction Template: ", 10, after="f0" + tag), w(0.5), mark("f0e" + tag)]
    a += [mark("n1" + tag), A({"click": SOL_G}, "One right-clicks Solnius"),
          until("return GossipFrame:IsVisible()", every=1, mx=8, c="the gossip window opens")]
    if judged:
        a += [lua("return 'n1 opts=' .. trtopts() .. ' has=' .. trthas('%s')" % OPTION, "S2: the window's options"), w(0.5), mark("n1e" + tag)]
    a += [mark("n2" + tag), lua("return trtsel('%s')" % OPTION, "One picks the one option"), w(2)]
    if judged:
        a += [lua("if UnitName('target') ~= 'Solnius' then TargetByName('Solnius', true) end return 'n2 attack=' .. tostring(UnitCanAttack('player', 'target')) .. ' open=' .. (GossipFrame:IsVisible() and 1 or 0)",
                  "S3: he is attackable after the pick, the window is closed"), w(0.5), mark("n2e" + tag),
              mark("f1" + tag), say(".npc info", "FALLBACK, a GM read: his faction"), wait_for("chat", "Faction Template: ", 10, after="f1" + tag), w(0.5), mark("f1e" + tag)]
    a += [lua("CloseGossip() return 'closed'", "the window closed"), w(0.5)] + swing_pull(SOL, "a" + tag, "gm" + tag) + [stamp("trtA"), mark("ga" + tag)]
    return a


def swing_pull(name, mk, after):
    """The player's pull: he picks the unit, turns to it and holds melee; the first blow starts the fight. The mark is the unit's attack start."""
    return [pick(name, every=0.5, mx=16), w(0.5), FACE, MELEE_ON,
            wait_for("wire", att(SOL_E if name == SOL else ERE_E), 30, after=after, mk=mk,
                     c="the player's first blow pulls him (no sight notice follows a faction change); the mark is his attack start")]


def rehold(name, why="the player holds melee on him again: a hold never crosses a step"):
    """A later fight step's own melee hold (the step before let go of its hold and stopped the swing)."""
    return [pick(name, every=0.5, mx=16), w(0.5), FACE, A({"melee": True}, why)]


def pull_ere(mk="e"):
    # he walks a path (WAYPOINT_MOTION_TYPE): during the setup's reads he walked ~22 yd off, out of his sight
    # (w2-20261127-104642), so One, still an unseen GM, hops to his live spot again right before the pull
    return hop_to(ERE_G, "One beside Erennius again, where he walks now", wait=1) + [
            mark("pw"), say(".gm off", "One is a player beside Erennius"), w(1), say(".gm visible on"), w(0.5),
            wait_for("wire", att(ERE_E), 30, after="pw", mk=mk, c="his sight takes the player; the mark is his attack start"),
            stamp("trtA"), pick(ERE, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]


# movement_type 2 (a path) in `creature`: Erennius 2570746 and the Wyrm 2570738; the other units of the cards stand
WALKERS = {ERE_G, 2570738}


def pull_pack(entry, name, guid):
    # a walking pack walks off during the setup's reads (the Wyrm ~40 yd, w2-20261127-112141), so One, still an unseen GM, hops to its
    # live spot again right before the pull, as pull_ere does
    a = hop_to(guid, "One beside the pack again, where it walks now", wait=1) if guid in WALKERS else []
    return a + [mark("pw"), say(".gm off", "One is a player beside the pack"), w(1), say(".gm visible on"), w(0.5),
            wait_for("wire", att(entry), 30, after="pw", mk="a", c="a member's sight takes the player; the mark is its attack start"),
            stamp("trtA"), pick(name, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]


def stop_melee():
    return [SWING_SETTLE, MELEE_OFF]


def push_to(name, pct, mk=None, coarse=None, dmg=30000):
    """His health to below `pct` by GM hits (the spell form), a hit a second; `coarse`: a bigger hit first, down to pct + 6."""
    n = esc(name)
    acts = []
    if coarse:
        acts.append(until("return trtpct('%s') < %d" % (n, pct + 6), every=1, mx=40, sayc=GM_HIT % coarse, face=True,
                          c="FALLBACK: a GM hit of %d, a second, down to %d %% (the setup of the fight)" % (coarse, pct + 6)))
    acts.append(until("return trtpct('%s') < %d" % (n, pct), every=1, mx=80, mk=mk, sayc=GM_HIT % dmg, face=True,
                      c="FALLBACK: a GM hit of %d, a second, until his health is below %d %%" % (dmg, pct)))
    return acts


def kill_to_death(name, mk=None):
    n = esc(name)
    return until("return trtdead('%s')" % n, every=1, mx=20, mk=mk, sayc=GM_KILL, face=True,
                 c="FALLBACK: one GM hit over his whole health, said until he is dead (the raid's damage; the death is read)")


def lead_note():
    return ("Lead faction: One (Alliance): the green dragonflight is hostile to both factions and the raid is entered from Hyjal by both: neutral "
            "content, so One leads (SHEET 4.1).")


TRASH_WHY = ("the card plays in a fresh sanctum at its subject (a hop lands there); the Setup does only its subject and nothing is cleared: the party "
             "is god, and no window reads an entry but the card's own or one a Solnius pull brings")


def info_read(tag):
    """`.npc info` on Solnius (a fresh pick, the `.gps` barrier): the reply carries the display line."""
    return [pick(SOL, every=0.5, mx=20), mark("gb" + tag), say(".gps", GPS), wait_for("chat", "X: ", 20, after="gb" + tag), w(1),
            mark("if" + tag), say(".npc info", "FALLBACK, a GM read: his display"), wait_for("chat", "DisplayID: ", 20, after="if" + tag), w(0.5),
            mark("ife" + tag)]


def data_read(slot, tag):
    return [mark("d" + tag), say(".debug instancedata %d" % slot, "FALLBACK, a GM read: the instance's slot %d" % slot),
            wait_for("chat", "Instance data %d = " % slot, 6, after="d" + tag), w(0.5), mark("d%se" % tag)]


# ==== the cards

# ---------------------------------------------------------------- Erennius
def card_erennius():
    setup = er_setup("Setup: a new sanctum at Erennius, the world proof (W2 at Erennius)")
    tl = TL("trtA", "k", anchor=(att(ERE_E), "wire", "pw"))
    tl.do(8, data_read(8, "1"))
    c = [E(att(ERE_E), "wire", after="pw", within=30, mn=1, premise=True, quote="he attacks One (the pull); otherwise cannot judge"),
         E(Y_ERE_AGGRO, "chat", after="pw", before=tl.m(3), mn=1, mx=1,
           quote="E1 (`sc:327-339` / `ra:47`, 6074701): his aggro yell, once, within 3 s of his attack start"),
         E("Instance data 8 = 1", "chat", after="d1", before="d1e", mn=1, quote="E1 / I2 (`sc:338` / `rs:230-241`): slot 8 = 1 in the fight"),
         W(tl, "start 46079 by 60747", 0, 60, "E2 (`sc:316`, `sc:373-380` / 6074707): Call of Nightmare 46079 at 7 s, then every 7 s: seven to nine in 60 s (a count: "
           "the timer waits while he casts or chases)", mn=7, mx=9),
         W(tl, "start 24099 by 60747", 0, 60, "E3 (`sc:314`, `sc:382-388` / 6074708): Poison Bolt Volley 24099 every 9-13 s: four to seven in 60 s", mn=4, mx=7),
         W(tl, "start 56506 by 60747", 36, 38.5, "E4 (`sc:315`, `sc:390-396` / 6074709): Howl of Erennius 56506 at 37 s: e+36..e+38.5", mx=1),
         W(tl, "start 56506 by 60747", 66, 72.5, "E4: the second Howl 30-33 s after the first: e+66..e+72.5", mx=1),
         FW(tl, "46080 by 60747", 0, 90, "E8 (`sc:351` / condition 129001): no Wall of Erennius while Solnius is out of the fight (e..e+90)"),
         FW(tl, "46082 by 60747", 0, 90, "E8: no Green Dragon Binding while Solnius is out of the fight (e..e+90)")]
    a = pull_ere() + tl.acts() + stop_melee() + [mark("pe")]
    st = Step("Pull", "One is a player beside Erennius and holds melee: his yell, Call of Nightmare, Poison Bolt Volley, Howl; no Wall and no Binding without Solnius", a, c)
    hd = ["Measures W2, E1-E4, E8, I2 (slot 8 = 1). Erennius is pulled by his sight on One (GM off), One holds melee 90 s. The windows are read from his "
          "attack start line itself (`anchor_on`); the card's clock (`trtA`, stamped at the wait's return) only holds the step."]
    # tl.m marks are placed by the clock inside the step: finish() puts the step's mark first
    add("es-erennius", "Erennius", "Emerald Sanctum: Erennius -- his yell, Call of Nightmare, Poison Bolt Volley, Howl, no Wall without Solnius (E1-E4, E8)",
        finish(setup, [st]), 100, hd, trash_why=TRASH_WHY)


def card_erennius_curse():
    setup = er_setup("Setup: a new sanctum at Erennius, the world proof (W2 at Erennius)")
    a = pull_ere() + [hold_until("trtA", 5), mark("ph")]
    c = [E(att(ERE_E), "wire", after="pw", within=30, mn=1, premise=True, quote="he attacks One (the pull); otherwise cannot judge")]
    st1 = Step("Pull", "One is a player beside Erennius and holds melee", a, c)
    tl = TL("trtP", "c")
    c = [FW(tl, "start 56505 by 60747 ", 0, 79, "E9 (`sc:319`, `sc:398-406` / 6074712 under 807003): no Curse of Erennius before 80 s under 50 %: nothing between the push and p+79"),
         W(tl, "start 56505 by 60747 ", 80, 93.5, "E9 (`sc:398-406`): Curse of Erennius 56505 once, 81-92 s after the health went under 50 % (the timer counts only there; the rows "
           "count it from his aggro, R1)", mn=1, mx=1),
         FW(tl, "start 56505 by 60747 ", 93.5, 100, "E9: no second Curse (it is cast once)")]
    a = rehold(ERE) + push_to(ERE, 49, mk="p", coarse=300000) + [stamp("trtP")] + tl.acts() + [mark("ce")]
    st2 = Step("Curse", "His health goes under 50 %: the Curse of Erennius once, 81-92 s later, none before (E9)", a, c)
    a = [mark("kw"), kill_to_death(ERE, mk="kd"), w(3), mark("kde")] + data_read(8, "3")
    c = [E("hp- 60747 0/", "wire", after="kw", before="kde", mn=1, premise=True, quote="he is dead (the GM hit landed); otherwise cannot judge"),
         E(Y_ERE_DEATH, "chat", after="kw", before="kde", mn=1, mx=1, quote="E11 (`sc:423-429` / `ra:51`, 6074705): his death yell 30173, once"),
         E("Instance data 8 = 3", "chat", after="d3", before="d3e", mn=1, quote="E11 / I2 (`sc:428` / `ra:51`): slot 8 = 3 at his death")]
    st3 = Step("Death", "He dies: the yell once, slot 8 = 3 (E11)", a, c)
    hd = ["Measures E9, E11. The push under 50 % is the setup of E9 (GM hits); the Curse window is counted from the push, not from his attack start. The "
          "Curse step is expected red on a rows world until R1 (the timer counts from his aggro there: 81-92 s after it, not after the push)."]
    add("es-erennius-curse", "Erennius", "Emerald Sanctum: Erennius -- the Curse of Erennius under 50 %, his death (E9, E11)",
        finish(setup, [st1, st2, st3]), 130, hd, trash_why=TRASH_WHY,
        expect_fail={"i3": ["Curse"], "w1": ["Curse"]})


def card_erennius_kill():
    setup = er_setup("Setup: a new sanctum at Erennius, the world proof (W2 at Erennius)")
    a = pull_ere() + [hold_until("trtA", 5), mark("ph")]
    c = [E(att(ERE_E), "wire", after="pw", within=30, mn=1, premise=True, quote="he attacks One (the pull); otherwise cannot judge")]
    st1 = Step("Pull", "One is a player beside Erennius and holds melee", a, c)
    a = stop_melee() + [SELF, mark("gd"), say(".god off", "FALLBACK: One's death is this step's subject (E10): god off, then one hit point"),
                        wait_for("chat", "Mode GOD : [OFF]", 10, after="gd"), w(0.5), SELF,
                        say(".modify hp 1", "FALLBACK: One's one hit point, so his next blow kills him"), w(1.5),
                        wait_for("wire", "hp- player 0/", 60, after="gd", mk="k", c="One's death: the mark is the line of the killing blow"), w(14), mark("ke")]
    a += data_read(8, "0")
    c = [E("Mode GOD : [OFF]", "chat", after="gd", within=10, mn=1, premise=True, quote="One's god mode is off; otherwise a kill of One cannot be judged"),
         E("hp- player 0/", "wire", after="gd", before="ke", mn=1, premise=True, quote="One dies to him; otherwise cannot judge"),
         E(Y_ERE_KILL, "chat", anchor="hp- player 0/", after="gd", within=5, mn=1, mx=1,
           quote="E10 (`sc:413-421` / `ra:50`, 6074704): the kill yell 30172, once, within 5 s of the killing blow"),
         E("Instance data 8 = 0", "chat", after="d0", before="d0e", mn=1,
           quote="E12 (`sc:312-325` / `ra:49`, 6074703): after One's death he evades and resets: slot 8 = 0")]
    st2 = Step("Kill", "One dies to him: the kill yell once; he evades and resets: slot 8 = 0 (E10, E12)", a, c)
    a = [SELF, say(".god on", "FALLBACK, before the revive: the next blow cannot kill One again"), w(1), SELF,
         say(".revive", "FALLBACK, after the death: One is up again"), w(2), SELF, say(".modify hp 500000", "FALLBACK: One's health back"), w(1),
         mark("rv"), lua("return 'alive=' .. (UnitIsDead('player') and 'no' or 'yes')", "One is alive"), w(1.5), mark("rve")]
    c = [E("alive=yes", "lua", after="rv", before="rve", mn=1, premise=True, quote="One is up after the card (the Restore); otherwise the next run starts dead")]
    st3 = Step("Restore", "Restore: One revived, god on", a, c, control=True)
    hd = ["Measures E10, E12. One dies in the Kill step only (`god_off_reason`): the `.god off` and one hit point, his next blow kills; the Restore revives him."]
    add("es-erennius-kill", "Erennius", "Emerald Sanctum: Erennius -- the kill yell on a killed player, the evade (E10, E12)",
        finish(setup, [st1, st2, st3]), 70, hd, trash_why=TRASH_WHY,
        god_off="the player dies to him in the Kill step: E10, the yell on a killed player (the `.god off` and one hit point; the Restore revives him)")


def card_erennius_first():
    UNSTUN_TALK = (UNSTUN[0], "FALLBACK: a stunned player cannot speak to an NPC (`Player.cpp` CanInteractWithNPC: UNIT_STAT_CAN_NOT_REACT_OR_"
                   "LOST_CONTROL), the gossip and its pick need One free of Erennius's Call 46079 and the Dreamers' Dreamstate 56500 "
                   "(w2-20261127-114846: the window never opened)")
    setup = er_setup("Setup: a new sanctum at Erennius, the world proof (W2 at Erennius)")
    a = pull_ere() + [hold_until("trtA", 40), mark("k40")]
    c = [E(att(ERE_E), "wire", after="pw", within=30, mn=1, premise=True, quote="he attacks One (the pull); otherwise cannot judge"),
         F("46080 by 60747", after="pw", before="k40", quote="E8 (`sc:351` / condition 129001): no Wall of Erennius in the 40 s without Solnius"),
         F("46082 by 60747", after="pw", before="k40", quote="E8: no Green Dragon Binding in the 40 s without Solnius")]
    st1 = Step("Pull", "One is a player beside Erennius and holds melee 40 s: Solnius is not in the fight", a, c)
    a = [say(".go creature %d" % SOL_G, "FALLBACK: a hop to Solnius (90 yd; Erennius follows: he runs and cannot be left behind for long); onto him, "
             "not 15 yd off: Erennius's Call of Nightmare 46079 and the Dreamers' Dreamstate 56500 (stuns) hold a lone player, who cannot walk the "
             "last yards (w2-20261127-112708: walked 0.0 yd)"), w(5)] + \
        [pick(SOL, every=0.5, mx=16), w(0.3), FACE, w(0.3), lua("trtdone = nil return 'done reset'"), mark("n1"), mark("n2")]
    # Call of Nightmare 46079 every 7 s and the Dreamers' Dreamstate 56500 every 10 s (E2, Y2) leave a lone player no 3 s free: the
    # unstun came 1.2-1.6 s before the click and a new 46079 was on him at it (w2-20261127-131639 13:18:01.022 aura+, click 01.438;
    # w1-20261127-124528 12:46:50.834, click 51.117): no window, no pick. The unstun goes right before the click and the pick follows the
    # window's open at once. A pick sent is not a pick taken: the seven Dreamers' 56500 landed in the tick of the pick, the server refused
    # it and no yell came, and the later tries saw the pick flag and did nothing (w2-20261127-190700, 19:08:35.120 start 56500, the pick
    # 35.921). A try ends the tries only when the pick took: Solnius attackable (`bs:576-577`: NON_ATTACKABLE_2 off, faction 14), read on
    # the target the try before selected by its click. A pick the server ignored leaves the window up with no option, so every try closes it first
    # and waits for a window that holds the option (w2-20261127-195616: tries 7-8 read the stale frame, "no option", and never clicked)
    a += [lua(*SLEPT_FN)]
    for k in range(6):
        a += [lua("CloseGossip() if UnitName('target') == 'Solnius' and UnitCanAttack('player', 'target') then trtdone = true end "
                  "if trtdone then return 'Solnius attackable: the pick took' end return 'not yet'", "a fresh try: the stale window shut; the pick took? (Solnius attackable)"),
              until("return trtdone or trtslept()", every=0.2, mx=55, c=SYNC_WHY),
              SELF, w(0.2), lua(*UNSTUN_TALK), w(0.2), A({"click": SOL_G}, "One right-clicks Solnius (try %d)" % (k + 1)),
              until("return trtdone or (GossipFrame:IsVisible() and trthas('%s') > 0)" % OPTION, every=0.25, mx=8, c="the gossip window opens with the option"),
              lua("if trtdone then return 'done' end if trtslept() then return 'stunned' end "
                  "if GossipFrame:IsVisible() then return trtsel('%s') end return 'no window'" % OPTION,
                  "One picks the one option, not while a stun holds him (the server would ignore it: the next try comes)"), w(0.6)]
    a += [mark("n3"), lua("CloseGossip() return 'closed'"), w(0.5), SELF, w(0.2), lua(*UNSTUN_TALK), w(0.2)] + swing_pull(SOL, "a", "n2") + [stamp("trtB")]
    # One step from the hop to the Wall, its windows counted from Solnius's own attack start: as two steps the pull's premise held its
    # step 23.6 s past its last action and the Wall step's clock began 4.6 s after the attack start, so its s+34 fell 29 s late
    # (w1-20261127-191950: attack start 19:21:22.298, the Wall 57.288, 34.99 s after it)
    tl = TL("trtB", "w", anchor=(att(SOL_E), "wire", "n2"))
    c = [E(att(SOL_E), "wire", after="n2", within=30, mn=1, premise=True, quote="Solnius attacks One (the pull): Erennius's timers count from here (C++); otherwise cannot judge"),
         E(Y_GOSSIP, "chat", after="n2", before="n3", mn=1, premise=True, quote="the gossip pick reached him (his yell); otherwise cannot judge"),
         FW(tl, "46080 by 60747", 0, 33, "E6 (`sc:349-358` / 6074710 under 129001, D1): no Wall of Erennius in the first 33 s after Solnius's attack start (the C++ "
            "counts only while Solnius fights)"),
         W(tl, "start 46080 by 60747", 34, 36.5, "E6: the Wall of Erennius 46080 at 35 s after Solnius's attack start: s+34..s+36.5", mx=1)]
    a += tl.acts() + [mark("we")]
    st2 = Step("Wall", "One hops to Solnius, picks the option while Erennius fights him, pulls Solnius: the Wall of Erennius comes 35 s after "
               "Solnius's pull, not before (E6)", a, c)
    hd = ["Measures E6, the D1 difference: the C++ Wall timer counts only while Solnius lives and fights. Erennius is pulled 40 s alone (no Wall), "
          "then Solnius is pulled by the gossip; the Wall must come 35 s after Solnius's attack start. The Wall step is expected red on i3 until "
          "the rows delta 20261127150000 (R1) is applied there."]
    add("es-erennius-first", "Erennius", "Emerald Sanctum: Erennius -- his Wall counts from Solnius's pull (E6, D1)",
        finish(setup, [st1, st2]), 200, hd, trash_why=TRASH_WHY,
        expect_fail={"i3": ["Wall"]})


# ---- loot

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


# Dreamstate 56500 (every ~10 s from the whole Dreamer group, Y2) and Call of Nightmare 46079 (every ~7 s, E2) both carry the client icon
# 44, Spell_Nature_Sleep (client Spell.dbc field 117, SpellIcon.dbc 44); no other aura on One in these fights does
# (w2-20261127-195616, -195834, w1-20261127-200514, -200733: the `auras player:` ids). A server ignores a player's gossip pick and a cast
# while one holds him, and a stun landing between the unstun and the pick or the click undid both (w2-20261127-195616: 56500 hit at
# 19:57:42.208, the pick 42.477; w1-20261127-200514: 20:06:40.690, the pick 40.977). So a try waits for one to land, takes both off and
# acts at once: the next Dreamstate is ~10 s off.
SLEPT_FN = ("function trtslept() for i = 1, 16 do local t = UnitDebuff('player', i) "
            "if t and string.find(t, 'Spell_Nature_Sleep', 1, true) then return true end end return false end return 'stun read'",
            "the card's stun read: Dreamstate 56500 or Call of Nightmare 46079 on One (their icon)")
SYNC_WHY = ("FALLBACK: the try waits for a fresh Dreamstate 56500 or Call 46079 on One (at most 11 s, the Dreamstate's ~10 s cycle), "
            "so the unstun right after it leaves the act ~10 s clear")


# The chest's take (2020042, `u0511:430873-430881`): each open confirms one bind-on-pickup row (the piece 61522-61527, 61196, 42165 at
# 60 %; 61197 has bonding 0, `u0505:20168`, and the sweep takes it). The chest despawns on the release of its last row (`LootHandler.cpp`
# DoLootRelease, `loot->isLooted()`), and a click on it after that stops the run (w2-20261127-190502 `go- 2020042` 19:06:41.517, then
# "not streamed within 5 s"; trt has no action that skips a click, `timeline.rs` Click/Use). So a pass takes a row only while two or more
# are left, and the last row waits for the last pass: a pass that failed to open (w2-20261127-190502 pass 2, no 6478) costs a held pass,
# not a row. A pass opens right after a fresh stun is taken off (the windows that never opened came with the Dreamstate flood,
# w2-20261127-195834, w1-20261127-200733: some 30 `start 56500 by 60742` at 20:00:04.5-04.9).
CHEST_TAKE = ("local last = %s local n = GetNumLootItems() or 0 local r = 0 for i = 1, n do if LootSlotIsItem(i) then "
              "local _, _, id = string.find(tostring(GetLootSlotLink(i)), 'item:(%%d+)') if id ~= '%s' then r = r + 1 end end end "
              "if r == 0 then return true end if r == 1 and not last then return true end "
              "for i = 1, n do if LootSlotIsItem(i) then LootSlot(i) end end if trtll and r < trtll then return true end trtll = r return false")


def chest_acts(click, why, plain, passes=7, pre=()):
    a = [lua(AUTO_LOOT % ("1", "1"), "auto loot on")]
    for i in range(passes):
        last = i == passes - 1
        ck = {"click": click} if i == 0 else {"click": click, "no_service": "continue"}
        a += list(pre) + [A(ck, why + (" (pass %d of %d)" % (i + 1, passes))), w(1),
              lua("trtll = nil local n = GetNumLootItems() if not n or n < 1 then return 'loot=none' end local ids = '' for i = 1, n do "
                  "local _, _, id = string.find(tostring(GetLootSlotLink(i)), 'item:(%d+)') ids = ids .. ' ' .. (id or 'money') end "
                  "return 'loot=' .. n .. ':' .. ids", "the rows of the window, by item id"),
              until(CHEST_TAKE % ("true" if last else "false", plain), every=0.5, mx=8,
                    c="the last pass takes every row left; an earlier one confirms the pending bind-on-pickup row while two or more are left, "
                      "and holds the last"),
              w(0.5), lua("CloseLoot() return 'closed'"), w(0.5)]
    return a + [lua(AUTO_LOOT % ("0", "0"), "auto loot back")]


def base_acts(ids):
    return [lua(LUA_LOOT, "the card's item helpers")] + [lua("return trtbase(%d)" % i, "the base count of %d" % i) for i in ids]


def corpse_hop(guid, why):
    return [say(".go creature %d" % guid, "FALLBACK: %s" % why), w(4)]


# ---------------------------------------------------------------- Erennius loot
def card_loot_erennius():
    ids = [61652, 61198]
    setup = er_setup("Setup: a new sanctum at Erennius, the world proof (W2 at Erennius)")
    a = base_acts(ids) + [mark("kk"), kill_to_death(ERE, mk="kd"), w(3), mark("kde")] + corpse_hop(ERE_G, "One onto the corpse") + \
        [say(".gm off", "One is a player for the loot click"), w(1)] + loot_acts(ERE_G, "One right-clicks the corpse") + [
        lua("return 'g61652=' .. trtgot(61652) .. ' g61198=' .. trtgot(61198) .. ((trtgot(61198) >= 5 and trtgot(61198) <= 12) and ' shard=ok' or ' shard=bad')", "the deltas"),
        w(1), mark("ge")]
    c = [E("hp- 60747 0/", "wire", after="kk", before="kde", mn=1, premise=True, quote="he is dead; otherwise cannot judge"),
         E("g61652=1", "lua", after="kd", before="ge", mn=1, quote="L1 (SHEET 1.13): the Claw of Erennius 61652 once from his corpse"),
         E("shard=ok", "lua", after="kd", before="ge", mn=1, quote="L1: Small Dream Shards 61198, five to twelve from his corpse")]
    st = Step("Loot", "One kills Erennius, loots the corpse: the Claw of Erennius once, Dream Shards 5-12", a, c)
    a = [lua("return tostring(trtuse(61652))", "One uses the Claw: its quest page opens"), w(2),
         mark("cl"), lua("return 'title=' .. tostring(GetTitleText())", "the quest text's title"), w(0.5), mark("cle"), lua("CloseQuest() return 'closed'")]
    c = [E("title=The Claw of Erennius", "lua", after="cl", before="cle", mn=1, quote="L1: the Claw starts the quest `The Claw of Erennius` (41038)")]
    st2 = Step("Claw", "One uses the Claw: the quest 'The Claw of Erennius' is offered", a, c)
    add("es-loot-erennius", "Erennius", "Emerald Sanctum: Erennius -- his loot, the Claw (L1)",
        finish(setup, [st, st2]), 70,
        ["Measures the loot of Erennius: the Claw once and 5-12 Dream Shards, the Claw's quest. Item counts are deltas from Lua base counts."],
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Solnius
def easy_setup():
    return sol_setup("Setup: a new sanctum at Solnius's room, Erennius dead (the easy mode), the world proof (W2 at Solnius)")


def hard_setup():
    return sol_setup("Setup: a new sanctum at Solnius's room, Erennius alive and not pulled (the hard mode), the world proof (W2 at Solnius)", kill_ere=False)


# The pull's premise ends at `ga`, the pull's end: a `within = 30` held the Pull step 30 s from `gm` and the next step's clock (a stamp)
# was then past (w2-20261127-121202, -115855: the Pull held 14-16 s)
PREM = E(att(SOL_E), "wire", after="gm", before="ga", mn=1, premise=True, quote="he attacks One (the pull); otherwise cannot judge")


def card_gossip():
    setup = easy_setup()
    a = gossip_acts(judged=True) + [hold_until("trtA", 3)] + data_read(1, "1") + stop_melee()
    c = [PREM,
         E("n0 attack=nil", "lua", after="n0", before="n0e", mn=1, quote="S1 (`bs:112-113`): before the gossip he cannot be attacked"),
         E("Faction Template: 7.", "chat", after="f0", before="f0e", mn=1, quote="S1 (`rs:22`): his faction is 7 before the gossip"),
         E("opts=1 has=1", "lua", after="n1", before="n1e", mn=1, quote="S2 (`bs:553-563`): the window offers one option, the one the sheet names"),
         E(Y_GOSSIP, "chat", after="n2", within=3, mn=1, mx=1, quote="S3 (`bs:570-580`): the yell 30169 once within 3 s of the pick"),
         E("n2 attack=1 open=0", "lua", after="n2", before="n2e", mn=1, quote="S3: after the pick he can be attacked and the window is closed"),
         E("Faction Template: 14.", "chat", after="f1", before="f1e", mn=1, quote="S3: his faction is 14 after the pick"),
         E("Instance data 1 = 1", "chat", after="d1", before="d1e", mn=1, quote="S4 (`bs:154`): slot 1 = 1 after the aggro"),
         E("attack start by 60742", "wire", after="gm", within=15, mn=1, quote="S5 (`bs:159-169`): the Dreamers of the room attack the puller")]
    st = Step("Gossip", "One walks to Solnius, clicks, picks the option: he becomes attackable, yells, aggroes; slot 1 = 1; his trash joins", a, c)
    add("es-gossip", "Solnius", "Emerald Sanctum: Solnius -- the gossip, the pick, the aggro (S1-S5)", finish(setup, [st]), 70,
        ["Measures S1-S5. The pick is made by a player; the aggro is the faction-14 sight on One (GM off)."], trash_why=TRASH_WHY)


def card_solnius_p1():
    setup = easy_setup()
    tl = TL("trtA", "p")
    c = [PREM,
         W(tl, "start 56507 by 60748", 0, 40, "S6 (`bs:441-448`): Corrosive Bolt 56507 at 6 s, then 6 s after a cast: five to seven in 40 s", mn=5, mx=7),
         W(tl, "aura+ player 56508", 14, 16.5, "S7 (`bs:450-462`): Emerald Rot 56508 on One at 15 s: a+14..a+16.5", mx=1),
         W(tl, "spell 56508 by 60748 ", 29, 31.5, "S7: the second Rot at 30 s: a+29..a+31.5, read by the cast's line (the first Rot still lasts: "
           "the second refreshes it and shows no `aura+`, w2-20261127-110737)", mx=1),
         W(tl, "start 46079 by 60748", 0, 40, "S8 (`bs:364-371`): Call of Nightmare 46079 at 6 s, then 6 s: five to seven in 40 s", mn=5, mx=7),
         FW(tl, "start 46081 by 60748", 0, 40, "S9 (`bs:373-381`): no Expulsion of Corruption without the hard mode"),
         FW(tl, "start 24839 by 60748", 0, 40, "T6 (`bs:385-464`): no Acid Breath in the human phase (he is not pushed)")]
    a = gossip_acts() + tl.acts() + stop_melee()
    st = Step("Pull", "One holds melee 40 s: Corrosive Bolt, Emerald Rot, Call of Nightmare; no Expulsion, no Acid Breath", a, c)
    add("es-solnius-p1", "Solnius", "Emerald Sanctum: Solnius -- the human phase, Bolt, Rot, Call, no Expulsion (S6-S9, T6)", finish(setup, [st]), 80,
        ["Measures S6-S9 in the human phase (not pushed: he stays over 90 % for the 40 s of the card)."], trash_why=TRASH_WHY)


def card_solnius_hard():
    setup = hard_setup()
    tl = TL("trtA", "h")
    c = [PREM, E(att(ERE_E), "wire", after="gm", before=tl.m(8), mn=1, quote="H1 (`bs:171-180`): Erennius is alive at the pull: he enters the fight and attacks the puller"),
         FW(tl, "46080 by 60747", 0, 33, "E6 / H3 (`sc:349-358`): no Wall of Erennius before 35 s after Solnius's pull: a..a+33"),
         W(tl, "start 46080 by 60747", 34, 36.5, "E6 / H3: the Wall of Erennius 46080 at 35 s after Solnius's pull: a+34..a+36.5", mx=1),
         W(tl, "start 46082 by 60747", 69, 77.5, "E7 / H3 (`sc:360-365`): Green Dragon Binding 46082 once, at 70 s; the second Wall comes due on the same tick "
           "or the one after, and the first of the two to cast holds the other for its cast (Wail 6 s, Binding 2 s): a+69..a+77.5", mn=1, mx=1),
         W(tl, "start 46081 by 60748", 0, 77.5, "H2 (`bs:373-381`): Expulsion of Corruption at 17 s, then 17 s after a cast: four in a..a+77.5 "
           "(17, 34, 51, 68; a count, the timer waits while he casts)", mn=4, mx=4)]
    a = gossip_acts() + tl.acts()
    st = Step("Hard mode", "Erennius alive at the pull: he joins; Expulsion every 17 s, the Wall at 35 s, the Binding at 70 s (H1-H3, E6, E7)", a, c)
    add("es-solnius-hard", "Solnius", "Emerald Sanctum: Solnius -- the hard mode, Erennius joins, Expulsion, Wall, Binding (H1-H3)",
        finish(setup, [st]), 110,
        ["Measures H1-H3 (E6, E7 in the hard mode). One step on both modes, no `expect_fail`: in the hard mode Erennius's aggro is Solnius's "
         "pull (`bs:171-180`; the rows `rs:83-93`), so the rows' timers counted from his aggro (`ra:56-57`) and the C++ gate (Solnius in the fight) "
         "start together; the D1 difference is es-erennius-first's."],
        trash_why=TRASH_WHY)


# The death windows open at `kk`, the kill's start: the yell and the chest land on the killing blow, before the stamp after the kill
# (w2-20261127-111633: the yell 0.64 s before `dd0`).
DEATH_WIN = "from the kill's start: "


def card_hard_end():
    setup = hard_setup()
    ids = [61196, 61197] + list(range(61522, 61528))
    a = gossip_acts() + [hold_until("trtA", 5), mark("ph")] + base_acts(ids)
    c = [PREM, E(att(ERE_E), "wire", after="gm", before="ph", mn=1, premise=True, quote="Erennius is in the fight (the hard mode); otherwise cannot judge")]
    st1 = Step("Pull", "The hard mode: Erennius attacks One", a, c)
    tl = TL("trtD", "dd")
    c = [E("hp- 60748 0/", "wire", after="s2", before=tl.m(0), mn=1, premise=True, quote="Solnius is dead (the GM hit landed); otherwise cannot judge"),
         E(Y_SOL_DEATH, "chat", after="kk", before=tl.m(25), mn=1, mx=1, quote=DEATH_WIN + "H6 (`bs:187-193`): his death yell 30171, once"),
         E(Y_ERE_END, "chat", after="kk", before=tl.m(25), mn=1, mx=1, quote="H4: Erennius's yell 30174 once after Solnius's death in the hard mode"),
         E("ere name=Erennius attack=nil", "lua", after=tl.m(8), before=tl.m(10), mn=1, quote="H4: Erennius is not attackable after the end (passive, faction 7)"),
         W(tl, "gone 60747", 19, 21.5, "H4: Erennius is gone in 20 s", mn=1),
         E("go+ 2020042", "wire", after="kk", before=tl.m(25), mn=1, mx=1, quote="H4: the chest 2020042 appears once"),
         E("Instance data 1 = 3", "chat", after="d1", before="d1e", mn=1, quote="H6: slot 1 = 3 after his death")]
    tl.do(7, [lua("TargetByName('Erennius', true) return 'ere pick'", "Erennius selected a pass before the read: a read in the same chunk sees the old target")])
    tl.do(8, [lua("return 'ere name=' .. tostring(UnitName('target')) .. ' attack=' .. tostring(UnitCanAttack('player', 'target'))", "H4: Erennius's attackability")])
    tl.do(12, data_read(1, "1"))
    tl.m(25)
    a = [mark("kk"), kill_to_death(SOL, mk="kd"), stamp("trtD")] + tl.acts()
    st2 = Step("Kill", "Solnius dies in the hard mode: his yell, Erennius's yell, the chest, slot 1 = 3 (H4, H6)", a, c)
    c = [E("Instance data 8 = 3", "chat", after="d8", before="d8e", mn=1, quote="H5 (`rs:104`): slot 8 = 3 after the hard-mode end (the C++ has no `SetData` for Erennius)")]
    st3 = Step("Slot", "Slot 8 = 3 after the hard-mode end (H5)", data_read(8, "8"), c)
    a = [say(FLOOR.go(807, CHEST_AT[0], CHEST_AT[1], 28.0, "beside the chest 2020042"),
             "FALLBACK: One hops beside the chest: the room's Dreamers stun a lone player with Dreamstate 56500 (Y2), who cannot walk there "
             "(w2-20261127-111633: walked 0.0 yd)"), w(3),
         SELF, say(".gm options cast", "FALLBACK: the chest's Opening 6478 is a cast, and the Dreamers' and majors' hits on a lone player "
                   "interrupt it (SPELL_FAILED_INTERRUPTED 0x23: w2-20261127-133510, w1-20261127-130357, three clicks, three `cast failed 6478`); "
                   "no cast time (PLAYER_CHEAT_NO_CAST_TIME, `Commands.cpp:14403-14404`, `Spell.cpp:3620`). An immunity cannot stand in: "
                   "no chest opens under it (`GameObject.h:427`)"), w(1)] + \
        [lua(*SLEPT_FN)] + chest_acts({"object_entry": 2020042}, "One right-clicks the chest", "61197",
                                      pre=[until("return trtslept()", every=0.2, mx=55, c=SYNC_WHY), SELF, w(0.2), lua(*UNSTUN), w(0.2)]) + [
        SELF, say(".gm options cast off", "FALLBACK, the cast time back"), w(1),
        lua("local g = 0 for i = 61522, 61527 do g = g + trtgot(i) end return 'g61196=' .. trtgot(61196) .. ' g61197=' .. trtgot(61197) .. ' gchest=' .. g", "the deltas"),
        w(1), mark("ge")]
    c = [E("g61196=1 g61197=1 gchest=1", "lua", after="s4", before="ge", mn=1, quote="L5 (SHEET 1.13, `u0511:430873-430881`: 61196 and 61197 at 100 % in groups 3 and 4): the chest yields 61196, 61197 and one of 61522-61527")]
    st4 = Step("Chest", "One loots the chest: the head, the shard item and one of the chest pieces", a, c)
    add("es-hard-end", "Solnius", "Emerald Sanctum: Solnius -- the end of the hard mode: Erennius leaves, the chest, slot 8 (H4-H6)",
        finish(setup, [st1, st2, st3, st4]), 170,
        ["Measures H4-H6. Solnius is killed by one GM hit; the Slot step is expected red on the C++ worlds until module defect 1 (slot 8 stays 1 there)."],
        trash_why=TRASH_WHY, expect_fail={"i1": ["Slot"], "i2": ["Slot"], "w2": ["Slot"]})


def card_dragon():
    setup = easy_setup()
    tl = TL("trtA", "t")
    c = [PREM,
         F("DisplayID: 15364 ", "chat", after="if1", before="ife1", quote="T1 (`bs:218-243`): before the transform at 12 s his display is not the dragon's 15364"),
         E("DisplayID: 15364 ", "chat", after="if2", before="ife2", mn=1, quote="T1: after the transform his display is 15364 (the dragon)"),
         W(tl, "start 24839 by 60748", 26, 28.5, "T4 (`bs:387-394`): Acid Breath 24839 at 15 s of the dragon phase (transform at 12 s): a+26..a+28.5", mx=1),
         W(tl, "aura+ player 56510", 38, 40.5, "T5 (`bs:395-410`): Bane of Eranikus 56510 on One at 27 s of the dragon phase", mx=1),
         W(tl, "aura+ player 56512", 38, 40.5, "T5: Sanctum Mind Decay 56512 on One", mx=1),
         W(tl, "aura+ player 56514", 38, 40.5, "T5: Dreamfever 56514 on One", mx=1),
         W(tl, "spell 56516 by 60748 hit on player", 38, 40.5, "T5: Emerald Instability 56516 hits One", mx=1),
         FW(tl, "start 56507 by 60748", 13, 42, "T6: no Corrosive Bolt in the dragon phase"),
         FW(tl, "aura+ player 56508", 13, 42, "T6: no Emerald Rot in the dragon phase before the rot of the phase")]
    tl.do(3, push_to(SOL, 89, coarse=200000, dmg=20000))
    tl.do(7, info_read("1"))
    tl.do(14, info_read("2"))
    a = gossip_acts() + tl.acts() + stop_melee()
    st = Step("Dragon", "He is pushed under 90 %: the transform, Acid Breath, the four curses; no Bolt, no Rot (T1, T4-T6)", a, c)
    add("es-dragon", "Solnius", "Emerald Sanctum: Solnius -- the dragon phase, Acid Breath and the four curses (T1, T4-T6)", finish(setup, [st]), 80,
        ["Measures T1, T4-T6 after a push under 90 % at a+3. The display is read by `.npc info` (a GM read)."], trash_why=TRASH_WHY)


# The sleep check comes 12 s after the transform (a+12): at a+24. The push under 59 % starts at a+13 with hits of 40000 (1.7 %) after the
# coarse ones: about six hits, done near a+19, before the check (with 20000 hits from a+17 it crossed 60 % at the check itself and the yell
# came before the push's end mark: w2-20261127-105256). `pz` is the push's start; the wait for the yell reads from it. The slot read at
# `pz` puts a chat line inside the premise's window: a chat forbid with no line in its window cannot be judged (w2-20261127-115224).
SLEEP_PUSH_PREM = ("the push under 59 % ended before the sleep yell (the Sleep step's clock starts at the yell: a yell inside the push makes it late); "
                   "otherwise cannot judge")


def sleep_pull_step():
    tl = TL("trtA", "u")
    tl.do(3, push_to(SOL, 89, coarse=200000, dmg=20000))
    tl.do(13, [mark("pz")] + data_read(1, "z") + push_to(SOL, 59, mk="p59", coarse=200000, dmg=40000))
    c = [PREM, F(Y_SLEEP, "chat", after="pz", before="p59", premise=True, quote=SLEEP_PUSH_PREM)]
    return Step("Pull", "Pushed under 89 % and then under 60 %: the sleep follows", gossip_acts() + tl.acts(), c)


def sleep_wait_acts(maxs=60):
    return [wait_for("chat", Y_SLEEP, maxs, after="pz", mk="s", c="the sleep yell: the mark is its line"), stamp("trtS")]


def sleep_steps_to_portals():
    """The sleep step and, for the cards that go on, the clock of the portals."""
    a = sleep_wait_acts() + [
        lua("return 'p1=' .. ((trtS - trtA >= 23 and trtS - trtA <= 29) and 'ok' or ('late ' .. (trtS - trtA)))", "P1: the sleep comes 12 s after the transform"),
        w(1), mark("sz"), lua("TargetByName('Solnius', true) return 'sleep attack=' .. tostring(UnitCanAttack('player', 'target'))", "P1: he is not attackable"),
        w(0.5), mark("sze")]
    c = [E("p1=ok", "lua", after="s2", before="sz", mn=1, quote="P1 (`bs:244-249`): the sleep check 12 s after the transform: the yell comes 23-29 s after the pull"),
         F("start 26638 by 60748", after="s2", before="s", quote="P2 (`bs:260-261`): within 50 yd of home no Twin Teleport Visual before the sleep"),
         E(Y_SLEEP, "chat", after="s2", before="sz", mn=1, mx=1, quote="P4 (`bs:470-481`): the sleep yell 30170 once"),
         E("aura+ 60748 25148", "wire", after="s2", before="sz", mn=1, quote="P4: the sleep aura 25148 on him"),
         E("sleep attack=nil", "lua", after="sz", before="sze", mn=1, quote="P1 / P4: he cannot be attacked while he sleeps")]
    return Step("Sleep", "Under 60 % he walks home and sleeps: the yell once, the aura, not attackable (P1, P2, P4)", a, c)


def portals_step():
    tl = TL("trtS", "q")
    c = [W(tl, "go+ 177243", 4, 6.5, "P6 (`bs:289-325`): three Demon Portals 177243 at s+5", mn=3, mx=3),
         E("creatures at the portals", "wire", after=tl.m(4), before=tl.m(6.5), mn=9, any_=PORTAL_X,
           quote="P6: at the three portals appear a major and a Dreamer each (a count by position, the portals' x on the wire: the lines of the three portals and six creatures)"),
         E("attacks of the summons", "wire", after=tl.m(4), before=tl.m(8), mn=6,
           any_=[att(60742), att(60743), att(60745), att(60746), att(61212)], quote="P6: each of the six summons attacks a player")]
    return Step("Portals", "s+5: three portals, a major and a Dreamer at each (P6)", tl.acts(), c)


SOL_CASTS = ["start 46079 by 60748", "start 46081 by 60748", "start 24839 by 60748", "start 56507 by 60748",
             "aura+ player 56510", "aura+ player 56512", "aura+ player 56514", "aura+ player 56508"]


def asleep_step(pre, lo, hi, name, what):
    """P5: asleep he neither casts nor swings. GoSleep's CAN_NOT_MOVE carries STUNNED, so SelectHostileTarget starts no attack, the
    victim stays empty and UpdateAI returns before every timer and the melee; only his events (the wake, the portals, the waves) run."""
    tl = TL("trtS", pre)
    c = [F("a cast of his", after=tl.m(lo), before=tl.m(hi), any_=SOL_CASTS,
           quote="P5 (`bs:361`, `bs:478`, `UnitDefines.h:360`, `Unit.cpp:8215-8219`): asleep he casts nothing: no Call of Nightmare, Expulsion, "
                 "Acid Breath, Corrosive Bolt, curse or Rot of his in s+%g..s+%g (the timers stand still behind the victim gate)" % (lo, hi)),
         F("melee by %d on player" % SOL_E, after=tl.m(lo), before=tl.m(hi),
           quote="P5 (`bs:361`, `bs:467`): asleep he does not swing at One (One stands where his swing pulled him, beside his home: in reach) in s+%g..s+%g" % (lo, hi))]
    return Step(name, what, tl.acts(), c)


def card_sleep():
    setup = easy_setup()
    st3 = portals_step()
    st4 = asleep_step("n", 8.5, 33.5, "Asleep", "Asleep: no cast and no swing of his while he sleeps, s+8.5..s+33.5 (P5)")
    tl = TL("trtS", "m")
    c = [E("Dreamers at the first and third portal", "wire", after=tl.m(34), before=tl.m(36.5), mn=2, any_=[PORTAL_X[0], PORTAL_X[2]],
           quote="P7 (`bs:326-352`): at 35 s a Dreamer at the first and the third portal")]
    st5 = Step("Dreamers", "The second Dreamer wave at s+35 (P7)", tl.acts(), c)
    st5b = asleep_step("j", 37, 44, "Still asleep", "Still asleep: no cast and no swing of his until the wake, s+37..s+44 (P5)")
    tl = TL("trtS", "k")
    c = [W(tl, "aura- 60748 25148", 44, 46.5, "P9 (`bs:268-288`): the wake at s+45: the sleep aura goes", mn=1, mx=1),
         E(att(SOL_E), "wire", after=tl.m(44), before=tl.m(52), mn=1, quote="P9: after the wake he attacks a player (from s+44, as the aura's end: "
           "the attack start comes on the wake's tick, 0.1 s before the aura's end line, w2-20261127-115224)")]
    st6 = Step("Wake", "He wakes at s+45 and attacks (P9)", tl.acts() + stop_melee(), c)
    add("es-sleep", "Solnius", "Emerald Sanctum: Solnius -- the sleep, the portals, the Dreamers, the wake (P1-P9)",
        finish(setup, [sleep_pull_step(), sleep_steps_to_portals(), st3, st4, st5, st5b, st6]), 130,
        ["Measures P1-P9. The sleep is brought on by pushes (89 % at a+3, 59 % at a+13). Asleep and Still asleep (P5: no cast, no swing "
         "while he sleeps) are judged on both modes; Dreamers (R5) is expected red on a rows world."],
        trash_why=TRASH_WHY, expect_fail={"i3": ["Dreamers"], "w1": ["Dreamers"]})


def ctl(step):
    step.control = True
    return step


def fac_read(tag):
    """`.npc info` on Solnius (a fresh pick, the `.gps` barrier): the reply carries the faction line."""
    return [pick(SOL, every=0.5, mx=20), mark("gb" + tag), say(".gps", GPS), wait_for("chat", "X: ", 20, after="gb" + tag), w(1),
            mark("fa" + tag), say(".npc info", "FALLBACK, a GM read: his faction"), wait_for("chat", "Faction Template: ", 20, after="fa" + tag), w(0.5),
            mark("fae" + tag)]


def card_sleep_far():
    setup = easy_setup()
    tl = TL("trtA", "u")
    tl.do(3, push_to(SOL, 89, coarse=200000, dmg=20000))
    tl.do(14, stop_melee())
    st1 = Step("Pull", "Pushed under 89 %: he is a dragon", gossip_acts() + tl.acts(), [PREM])
    a = [say(FLOOR.go(807, FAR_WEST[0], FAR_WEST[1], 25.0, "64 yd west of Solnius's home (P3)"),
             "FALLBACK: One hops 64 yd west of his home: Call of Nightmare 46079 and the Dreamers' Dreamstate 56500 (stuns) hold a lone player, who "
             "cannot walk there (w2-20261127-105528: walked 0.0 yd); he chases One, his one target"), w(8), pick(SOL, every=0.5, mx=16), w(0.5), mark("gp"), say(".gps", GPS + " (Solnius selected: the reply is his place)"),
         wait_for("chat", "X: ", 10, after="gp"), w(0.5), mark("gpe"),
         lua("return 'far=' .. ((trtGX and trtGX < 3270) and 'yes' or 'no')", "Solnius stands 50 yd or more west of his home: he followed One"), w(0.5), mark("fz")]
    a += [mark("pz")] + push_to(SOL, 59, mk="p59", coarse=200000, dmg=40000)
    a += [wait_for("chat", Y_SLEEP, 60, after="pz", mk="s", c="the sleep yell (the check every 12 s can fall inside the push): the mark is its line"), w(1), mark("sz")]
    c = [E("far=yes", "lua", after="gpe", before="fz", mn=1, premise=True, quote="Solnius stands more than 50 yd west of his home (the `.gps` of the selected unit; he followed One); otherwise cannot judge"),
         E("start 26638 by 60748", "wire", after="pz", before="sz", mn=1, mx=1,
           quote="P3 (`bs:254-258`): beyond 50 yd of home Twin Teleport Visual 26638 once, a teleport home, the sleep at once"),
         E(Y_SLEEP, "chat", anchor="start 26638 by 60748", after="pz", within=1.5, mn=1, mx=1, quote="P3: the yell 30170 within 1.5 s of the visual")]
    st2 = Step("Far", "One stands 60 yd from his home when he goes under 60 %: the visual, the teleport, the sleep at once (P3)", a, c)
    add("es-sleep-far", "Solnius", "Emerald Sanctum: Solnius -- the sleep far from home: the teleport (P3)", finish(setup, [st1, st2]), 90,
        ["Measures P3. One hops 64 yd west of his home (he follows); the push under 60 % comes there."], trash_why=TRASH_WHY)


def card_portals_close():
    setup = easy_setup()
    st1 = ctl(sleep_pull_step())
    st2 = ctl(sleep_steps_to_portals())
    st3 = ctl(portals_step())
    # The pull sends every living trash of the sanctum at the puller (`bs:154-168`: EnterCombat's AttackStart for each trash guid), so
    # placed majors of the same entries stand in melee beside the three summons and a pick by name cannot tell them apart (the three
    # kills of w2-20261127-115633 were placed ones). Every major in reach dies, one GM hit each, the summons among them.
    # trtmaj read the target in the chunk that selected it, which still holds the old one (a selection is paid after the chunk), and
    # TargetByName takes the nearest of the name, a corpse too: it gave up with a summoned Scalebane alive 16 yd off and the portals
    # stayed (w2-20261127-132128: 0xf13000ed4a7a1667 never hit); trtkillmaj selects on one tick and hits on the next.
    # The Dreamers die too: some twenty of them attack One, TAB ranks attackers first and skips only the last 4 s of picks, and a
    # TargetByName finds a placed major's corpse first, so 16 tries gave up with two summons alive in melee (w1-20261127-192516:
    # 0xf13000ed4a7a1667 and 0xf13000ed477a1669 hitting One through 19:27:24, eight placed majors and one summon dead). Neither
    # world counts a placed major (`bs:497-509`, rows 6074816-6074819 summoned only)
    killmaj = ("function trtkillmaj(cmd) local n = UnitName('target') "
               "if n and (trtismaj(n) or n == 'Sanctum Dreamer') and not UnitIsDead('target') and CheckInteractDistance('target', 4) then "
               "SendChatMessage(cmd, 'SAY') trtkm = 0 return false end "
               "trtkm = (trtkm or 0) + 1 if trtkm > 24 then trtkm = 0 return true end "
               "local names = { " + MAJOR_NAMES + " } local h = math.floor(trtkm / 3) "
               "if h * 3 ~= trtkm then TargetNearestEnemy() else TargetByName(names[h - math.floor(h / 4) * 4 + 1], true) end return false end "
               "trtkm = 0 return 'kill helper'")
    a = [mark("kd0"), lua(killmaj, "the kill helper: one selection a tick, the GM hit on the next tick's read of it"),
         until("return trtkillmaj('%s')" % GM_KILL, every=0.6, mx=150,
               c="FALLBACK: one GM hit over a major's or a Dreamer's whole health, one in reach after the other until none is found in 24 tries (the raid's "
                 "damage; the portal closing is read)"), w(2), mark("kdz"), hold_until("trtS", 40), w(3), mark("kz")]
    c = [E("hp- of three majors", "wire", after="kd0", before="kdz", mn=3, premise=True,
           any_=["hp- 60743 0/", "hp- 60745 0/", "hp- 60746 0/", "hp- 61212 0/"], quote="three majors or more are dead (the GM hits landed); otherwise cannot judge"),
         E("go- 177243", "wire", after="kd0", before="kdz", mn=3, mx=3, quote="P8 (`bs:524-543`): the last major dead: the three portals are deleted"),
         F("creatures at the portals", after="kdz", before="kz", any_=PORTAL_X, quote="P8: no more Dreamers or majors at the portals after the third major's death (through s+40)")]
    st4 = Step("Close", "The three majors die: the portals are deleted, no more Dreamers (P8)", a, c)
    add("es-portals-close", "Solnius", "Emerald Sanctum: Solnius -- the portals close with the last major (P8)",
        finish(setup, [st1, st2, st3, st4]), 110, ["Measures P8; the steps up to the portals are the control of the card."], trash_why=TRASH_WHY)


def card_late():
    setup = easy_setup()
    st1 = ctl(sleep_pull_step())
    st2 = ctl(sleep_steps_to_portals())
    a = [wait_for("wire", "aura- 60748 25148", 70, after="s3", mk="w", c="the wake: the mark is the line of the aura's end"), stamp("trtW"), mark("wk")]
    # the premise ends at `wk`: a `within = 70` held the step 26 s and the push came at w+27 (w2-20261127-120127)
    st3 = ctl(Step("Wake", "He wakes: the clock of the late phase", a, [E("aura- 60748 25148", "wire", after="s3", before="wk", mn=1, premise=True, quote="he wakes; otherwise cannot judge")]))
    tl = TL("trtW", "r")
    # The wake sets the Rot timer to 30 s, counted only while he is under 40 % (`bs:286`, `bs:423-438`): the clock is the hit that takes
    # him under 40 %. The push stops just above 40 % and one hit of 40000 (1.7 %) crosses it; the windows count from that hit's line.
    # The Rot is read by its cast line: a Rot that refreshes one still on shows no `aura+` (w2-20261127-110737).
    tl.do(1, rehold(SOL) + push_to(SOL, 41, dmg=20000, coarse=200000) +
          [mark("x40"), say(GM_HIT % 40000, "FALLBACK: one GM hit of 40000 takes him under 40 %: the Rot's clock"), w(1),
           lua("return 'u40=' .. (trtpct('%s') < 40 and 1 or 0)" % esc(SOL), "his health is under 40 %"), w(0.5), mark("x40e")])
    rot = "spell 56508 by 60748 "
    c = [E("u40=1", "lua", after="x40", before="x40e", mn=1, premise=True, quote="the one hit took him under 40 %, the Rot's clock; otherwise cannot judge"),
         E(rot, "wire", anchor="hp- 60748 ", after="x40", plus=29, within=3.5, mn=1, mx=1,
           quote="P10 (`bs:286`, `bs:423-438`): under 40 % Emerald Rot 30 s after the hit under 40 %: x+29..x+32.5"),
         E(rot, "wire", anchor="hp- 60748 ", after="x40", plus=59, within=3.5, mn=1, mx=1, quote="P10: the second Rot 30 s later: x+59..x+62.5")]
    tl.m(80)
    st4 = Step("Late Rot", "Under 40 % the Rot comes every 30 s on the players (P10)", tl.acts(), c)
    tl = TL("trtD", "dd")
    c = [E("hp- 60748 0/", "wire", after="s5", before=tl.m(0), mn=1, premise=True, quote="Solnius is dead; otherwise cannot judge"),
         E(Y_SOL_DEATH, "chat", after="kk", before=tl.m(25), mn=1, mx=1, quote=DEATH_WIN + "H6 (`bs:187-193`): his death yell 30171, once"),
         E("Instance data 1 = 3", "chat", after="d1", before="d1e", mn=1, quote="H6: slot 1 = 3 after his death"),
         F(Y_ERE_END, "chat", after="kk", before=tl.m(25), quote="H4: no Erennius yell 30174 in the easy mode"),
         F("go+ 2020042", after="kk", before=tl.m(25), quote="H4: no chest in the easy mode (Erennius is dead)")]
    tl.do(12, data_read(1, "1"))
    st5 = Step("Death", "He dies in the easy mode: the yell, slot 1 = 3, no chest and no Erennius yell (H6)",
               stop_melee() + [mark("kk"), kill_to_death(SOL, mk="kd"), stamp("trtD")] + tl.acts(), c)
    add("es-late", "Solnius", "Emerald Sanctum: Solnius -- under 40 %: the Rot, his death in the easy mode (P10, H6)",
        finish(setup, [st1, st2, st3, st4, st5]), 175,
        ["Measures P10 and H6 (easy mode). The Late Rot step is expected red on a rows world until R7 (the Rot under 40 % there)."],
        trash_why=TRASH_WHY, expect_fail={"i3": ["Late Rot"], "w1": ["Late Rot"]})


def card_evade():
    setup = easy_setup()
    st1 = ctl(sleep_pull_step())
    st2 = ctl(sleep_steps_to_portals())
    a = [hold_until("trtS", 8), SELF, mark("gd"), say(".god off", "FALLBACK: One's death is this step's subject: god off, then one hit point"),
         wait_for("chat", "Mode GOD : [OFF]", 10, after="gd"), w(0.5), SELF, say(".modify hp 1", "FALLBACK: One's one hit point"), w(1.5),
         wait_for("wire", "hp- player 0/", 60, after="gd", mk="k", c="One's death: the mark is the line of the killing blow"), stamp("trtK"), mark("ke")]
    # the windows end at `ke`: a `within = 60` held the step 57 s and the Evade's clock was past (w2-20261127-120712); the evade comes on
    # the killing blow's tick, before the stamp, so its windows count from that line. The death is in the Evade step itself: a window is
    # cut at the end of the step that holds its `after` mark, and with `gd` in a Die step of its own the 40 s were cut at that step's end
    # (w2-20261127-133021, w1-20261127-125907: 3 of 3 `go- 177243` read, the clause not judged)
    die = a
    c = [E("Mode GOD : [OFF]", "chat", after="gd", before="ke", mn=1, premise=True, quote="One's god mode is off; otherwise a kill of One cannot be judged"),
         E("hp- player 0/", "wire", after="gd", before="ke", mn=1, premise=True, quote="One dies to the adds; otherwise cannot judge")]
    tl = TL("trtK", "v", anchor=("hp- player 0/", "wire", "gd"))
    c += [W(tl, "go- 177243", 0, 40, "B1 (`bs:524-543`): the portals are deleted when he evades", mn=3, mx=3),
         E("majors gone", "wire", after=tl.m(0), before=tl.m(40), mn=3, any_=["gone 60743", "gone 60745", "gone 60746", "gone 61212"], quote="B1: the majors leave the world at the reset"),
         E("Instance data 1 = 0", "chat", after="d1", before="d1e", mn=1, quote="B1: slot 1 = 0 after the evade"),
         E("Faction Template: 7.", "chat", after="fa1", before="fae1", mn=1, quote="B1 (`rs:22`): his faction is 7 again after the evade (read by `.npc info`: UnitCanAttack is meaningless on a dead player)")]
    tl.do(25, fac_read("1"))
    tl.do(33, data_read(1, "1"))
    tl.m(40)
    st4 = Step("Evade", "One dies in the sleep's adds; all of the party is dead: he evades and resets: portals and majors gone, slot 1 = 0, faction 7 (B1)",
               die + tl.acts(), c)
    a = [SELF, say(".god on", "FALLBACK, before the revive"), w(1), SELF, say(".revive", "FALLBACK, after the death"), w(2), SELF,
         say(".modify hp 500000", "FALLBACK: One's health back"), w(1), mark("rv"), lua("return 'alive=' .. (UnitIsDead('player') and 'no' or 'yes')", "One is alive"), w(1.5), mark("rve")]
    st5 = Step("Restore", "Restore: One revived, god on", a, [E("alive=yes", "lua", after="rv", before="rve", mn=1, premise=True, quote="One is up again; otherwise the next run starts dead")], control=True)
    a = [say(SOL_HOP, "FALLBACK: back to the setup's spot, 15 yd west of his home: One was revived beside him and the walk in overran him "
             "(w2-20261127-120712: out of range)"), w(4)] + \
        gossip_acts("b") + [hold_until("trtA", 3)] + stop_melee() + [mark("sb"), walk_to(3298.0, 3042.0), w(3), mark("sbe")]
    c = [E(att(SOL_E), "wire", after="gmb", before="gab", mn=1, premise=True, quote="he attacks One (the second pull); otherwise cannot judge"),
         E("a move of his", "wire", after="sb", before="sbe", mn=1, any_=["move 60748 run to ", "move 60748 ?run to ", "move 60748 walk to ", "move 60748 ?walk to "],
           quote="B2 (module defect 5): after the second pull he chases One 20 yd away, a move to a point (a `stop at` line is no chase; the hold "
                 "has let go first, so One's own walk is not undone); an unfixed Reset leaves him standing")]
    st6 = Step("Second pull", "A second pull after the evade: he moves to One when One steps back (B2)", a, c)
    add("es-solnius-evade", "Solnius", "Emerald Sanctum: Solnius -- all dead: the evade, the reset, a second pull (B1, B2)",
        finish(setup, [st1, st2, st4, st5, st6]), 120,
        ["Measures B1 and B2. One dies in the Evade step only (`god_off_reason`); the Second pull step is expected red on the C++ worlds until module defect 5."],
        trash_why=TRASH_WHY, god_off="the player dies to the sleep's adds in the Evade step: B1, the reset of a wiped raid (the `.god off` and one hit point; the Restore revives him)",
        expect_fail={"i1": ["Second pull"], "i2": ["Second pull"], "w2": ["Second pull"]})


CLEANSE_HAS = ("local h = false for i = 1, 300 do local n = GetSpellName(i, 'spell') if not n then break end "
               "if n == 'Cleanse' then h = true end end")


UNSTUN = ("SendChatMessage('.unaura 46079', 'SAY') SendChatMessage('.unaura 56500', 'SAY') return 'unstun'",
          "FALLBACK: the stuns go (Call of Nightmare 46079, a stun every 6-7 s on a random attacker for 10 s, and the Dreamers' Dreamstate 56500): "
          "a raid shares them, a lone player is held by one after the other and can neither walk nor cast (w2-20261127-110011, -105528)")


MANA = ("SendChatMessage('.unaura 56501', 'SAY') SendChatMessage('.modify mana 20000', 'SAY') return 'mana'",
        "FALLBACK: Emerald Supression 56501 (a mana leech of 417 a second a stack) has emptied a lone healer, a raid's mana is shared; "
        "the drain goes and his mana is full (w2-20261127-115855: the Cleanses after the first did not go off)")


def cleanse(why):
    """Pali casts Cleanse on himself as a player does: himself selected a pass before, the stuns gone (UNSTUN), his mana back (MANA),
    the spell by name."""
    return [SELF, w(0.5), lua(*UNSTUN), w(0.4), lua(*MANA), w(0.4), lua("CastSpellByName('Cleanse') return 'cleanse'", why), w(1.8)]


def card_dispel():
    base = sol_setup("Setup: a new sanctum at Solnius's room, Erennius dead (the easy mode), Cleanse in Pali's spellbook, the world proof (W2 at Solnius)")
    base.actions = base.actions[:-1] + [
        SELF, w(0.5), mark("cl0"), lua(CLEANSE_HAS + " trtCl0 = h return 'cl0=' .. (h and 'yes' or 'no') .. ' end'",
                                       "Pali's spellbook before the kit: Cleanse or not (the Restore unlearns it only if the kit gave it)"), w(0.5), mark("cl0e"),
        say(".learn 4987", "FALLBACK, the kit: Cleanse 4987 (a trainer spell; the dispel's counterpart is the subject, not the training)"), w(1.5),
        mark("cl1"), lua(CLEANSE_HAS + " return 'cl=' .. (h and 'yes' or 'no') .. ' end'", "Cleanse is in the spellbook now"), w(0.5), mark("cl1e"),
        mark("su")]
    base.checks = base.checks[:-1] + [
        E("cl0=", "lua", after="cl0", before="cl0e", mn=1, premise=True, quote="the spellbook read before the kit answers; otherwise the Restore cannot tell what to unlearn"),
        E("cl=yes end", "lua", after="cl1", before="cl1e", mn=1, premise=True, quote="Cleanse is in Pali's spellbook; otherwise no dispel can be played")] + base.checks[-1:]
    a = gossip_acts() + [wait_for("wire", "aura+ player 56508", 60, after="a", mk="r", c="Emerald Rot on Pali: the mark is its line"), w(0.5)] + \
        stop_melee() + [mark("rc")] + cleanse("Pali cleanses himself: the one disease on him is the Rot") + [w(1), mark("re")]
    c = [PREM, E("aura+ player 56508", "wire", after="a", before="rc", mn=1, premise=True, quote="Emerald Rot is on Pali; otherwise cannot judge"),
         F("aura- player 56508", after="r", before="rc", premise=True, quote="the Rot is still on Pali at the Cleanse; otherwise cannot judge"),
         E("spell 4987 by player ", "wire", after="rc", before="re", mn=1, premise=True, quote="Pali's Cleanse went off; otherwise cannot judge"),
         E("aura- player 56508", "wire", after="rc", before="re", mn=1, quote="X1 (`sp:9-31`): the Cleanse takes the Rot (a disease, the only one on him)"),
         E("aura+ player 56509", "wire", anchor="aura- player 56508", after="rc", within=1.5, mn=1, mx=1,
           quote="X1 (`sp:9-31`, `u1020:116-120`): a dispelled Emerald Rot leaves 56509 on the target, within 1.5 s")]
    st1 = Step("Rot", "Emerald Rot on Pali is cleansed by Pali: the counterpart 56509 (X1)", a, c)
    a = rehold(SOL) + push_to(SOL, 89, coarse=200000, dmg=20000) + [
        wait_for("wire", "aura+ player 56514", 70, after="s2", mk="cu", c="the four curses land: Dreamfever on Pali is their line"), w(0.5)] + \
        stop_melee() + [mark("c1")] + \
        cleanse("the first Cleanse: one disease, one poison, one magic effect, each at random among his of that kind") + \
        cleanse("the second Cleanse: the rest, if another poison or magic effect was picked first") + \
        cleanse("the third Cleanse (a Fever Dream stun refuses it: nothing is lost)") + [w(1.5), mark("c2")]
    c = [E("aura+ player 56512", "wire", after="s2", before="c1", mn=1, premise=True, quote="Sanctum Mind Decay is on Pali; otherwise cannot judge"),
         E("aura+ player 56514", "wire", after="s2", before="c1", mn=1, premise=True, quote="Dreamfever is on Pali; otherwise cannot judge"),
         E("spell 4987 by player ", "wire", after="c1", before="c2", mn=1, premise=True, quote="Pali's Cleanse went off; otherwise cannot judge"),
         E("aura+ player 56513", "wire", anchor="aura- player 56512", after="c1", within=1.5, mn=1, mx=1,
           quote="X2 (`sp:9-31`): a dispelled Sanctum Mind Decay (a disease) leaves 56513, within 1.5 s"),
         E("aura+ player 56515", "wire", anchor="aura- player 56514", after="c1", within=1.5, mn=1, mx=1,
           quote="X3 (`sp:9-31`): a dispelled Dreamfever (a poison) leaves 56515 Fever Dream, within 1.5 s"),
         E("aura+ player 56516", "wire", after="s2", before="c1", mn=1, premise=True,
           quote="X4: Emerald Instability is shown on Pali (its one charge can go on a Nature hit before the client shows it: T5); otherwise X4 is not judged"),
         F("aura- player 56516", after="s2", before="c1", premise=True, quote="X4: the Instability is still on Pali at the first Cleanse; otherwise not judged"),
         E("aura- player 56516", "wire", after="c1", before="c2", mn=1, quote="X4: a Cleanse takes Emerald Instability (magic)"),
         F("aura+ player 56517", after="c1", before="c2", quote="X4 (`sp:9-31`, `u1021:70-72`): 56517 has no aura: a dispelled Instability leaves nothing on Pali"),
         F("spell 56517 ", after="c1", before="c2", quote="X4: and no 56517 cast or hit (the counterpart is added as an aura, never cast)")]
    st2 = Step("Curses", "The curses on Pali are cleansed by Pali: Mind Decay leaves 56513, Dreamfever 56515, the Instability nothing (X2-X4)", a, c)
    a = [SELF, w(0.5), lua("if trtCl0 == false then SendChatMessage('.unlearn 4987', 'SAY') return 'cl unlearn=sent' end return 'cl unlearn=kept'",
                           "FALLBACK, cleanup: Cleanse goes if the kit gave it"), w(1.5),
         mark("cg"), lua(CLEANSE_HAS + " if trtCl0 == nil then return 'cg=noread end' end return 'cg=' .. ((h == trtCl0) and 'ok' or 'off') .. ' end'",
                         "the spellbook as before the kit"), w(0.5), mark("cge")]
    c = [E("cg=ok end", "lua", after="cg", before="cge", mn=1, premise=True, quote="Restore: Pali's spellbook holds Cleanse exactly as before the kit")]
    st3 = Step("Restore", "Restore: Cleanse unlearned if the kit gave it", a, c, control=True)
    add("es-dispel", "Solnius", "Emerald Sanctum: Solnius -- the dispel counterparts of the Rot and the curses (X1-X4)", finish(base, [st1, st2, st3]), 140,
        ["Measures X1-X4. Pali leads and cleanses himself: a played Cleanse (one disease, one poison and one magic effect at random per cast, "
         "so three casts, and each counterpart is read from the removal of its own aura). X5 (Bane, a curse) has no dispeller in a Paladin's kit."],
        trash_why=TRASH_WHY, lead="Pali",
        lead_why=("Lead faction: Pali (Alliance): neutral content as SHEET 4.1 says, but the dispeller must be the seat trt plays. SHEET 4's One "
                  "and Pali grouped needs two played seats and a t1_char group write the lab worlds do not have (the grouped login of guids 1 and 4 is "
                  "One and the bot Two), so Pali, the Paladin seat, takes Solnius's Rot and curses and cleanses himself."))


def card_loot_solnius():
    ids = [61215, 20381, 61197, 41388, 42298]
    setup = easy_setup()
    a = [lua(LUA_LOOT, "the card's item helpers"), SELF] + [lua("return trtclear(%d)" % i) for i in (41388, 42298, 61215)] + [w(1.5)] + \
        [say(".quest add 41341", "FALLBACK: the quest of the drop"), w(1), say(".quest add 42005", "FALLBACK: the quest of the drop"), w(1),
         say(".quest remove 40963", "FALLBACK: the Head drops only to a looter who never had its quest 40963 (`LootMgr.cpp:425-430`: a quest-starting "
             "item is withheld once the quest's status is not none); a One of an earlier run may hold it"), w(1)] + \
        [lua("return trtbase(%d)" % i) for i in ids] + [mark("bf"), lua("return 'free=' .. trtfree() .. ' end'", "One's free bag slots"), w(0.5), mark("bfe")] + \
        gossip_acts() + [hold_until("trtA", 3)] + stop_melee()
    c = [PREM, E("free=", "lua", after="bf", before="bfe", mn=1, premise=True, any_=["free=%d end" % n for n in range(12, 81)],
                 quote="One's bags hold 12 free slots or more, room for the corpse's loot (a full bag leaves items in the corpse); otherwise cannot judge")]
    st1 = Step("Pull", "Solnius is pulled", a, c)
    a = [mark("kk"), kill_to_death(SOL, mk="kd"), w(3), mark("kde")] + corpse_hop(SOL_G, "One onto the corpse") + loot_acts(SOL_G, "One right-clicks the corpse") + [
        lua("return 'g61215=' .. trtgot(61215) .. ' g20381=' .. trtgot(20381) .. ' g61197=' .. trtgot(61197) .. ' q41388=' .. trtgot(41388) .. ' q42298=' .. trtgot(42298)", "the deltas"),
        w(1), mark("ge")]
    c = [E("hp- 60748 0/", "wire", after="kk", before="kde", mn=1, premise=True, quote="he is dead; otherwise cannot judge"),
         E("g61215=1 g20381=1 g61197=1 q41388=1 q42298=1", "lua", after="kd", before="ge", mn=1, quote="L2, L3 (SHEET 1.13): the Head 61215, 20381, 61197 (L2) and the two quest items 41388, 42298 (L3) once each from his corpse")]
    st2 = Step("Loot", "One kills Solnius and loots: the Head, 20381, 61197, the two quest items once each", a, c)
    a = [lua("return tostring(trtuse(61215))", "One uses the Head: its quest page opens"), w(2), mark("cl"),
         lua("return 'title=' .. tostring(GetTitleText())", "the quest text's title"), w(0.5), mark("cle"), lua("CloseQuest() return 'closed'")]
    c = [E("title=Head of Solnius", "lua", after="cl", before="cle", mn=1, quote="L2: the Head starts the quest `Head of Solnius` (40963)")]
    st3 = Step("Head", "One uses the Head: the quest 'Head of Solnius' is offered", a, c)
    add("es-loot-solnius", "Solnius", "Emerald Sanctum: Solnius -- his loot, the Head, the quest drops (L2, L3)", finish(setup, [st1, st2, st3]), 90,
        ["Measures the loot of Solnius. Item counts are deltas from Lua base counts; the quests are added by GM so the quest drops are in."], trash_why=TRASH_WHY)


# ---------------------------------------------------------------- trash
def trash_kill():
    return [until("return not trtnear()", every=1, mx=40, sayc=GM_KILL, face=True,
                  c="FALLBACK: the nearest enemy dies by one GM hit, one by one (the raid's damage), until none is near")]


def trash_card(cid, guid, name, entry, est, title, tl_end, build, header):
    setup = trash_setup("Setup: a new sanctum at the pack, the world proof (W2 at the pack)", guid, name)
    tl = TL("trtA", "y", anchor=(att(entry), "wire", "pw"))
    c = [E(att(entry), "wire", after="pw", within=30, mn=1, premise=True, quote="the pack attacks One (the pull); otherwise cannot judge")] + build(tl)
    tl.m(tl_end)
    a = pull_pack(entry, name, guid) + tl.acts() + stop_melee() + trash_kill()
    add(cid, "_trash", title, finish(setup, [Step("Pull", "One pulls the pack as a player and holds melee", a, c)]), est, header, trash_why=TRASH_WHY)


def card_trash_wyrmkin():
    trash_card("es-trash-wyrmkin", 2570739, "Sanctum Wyrmkin", 60745, 80, "Emerald Sanctum: the Wyrmkin pack -- the spell volley and the aura (Y6, Y7)", 50,
               lambda tl: [W(tl, "start 26050 by 60745", 0, 50, "Y6 (SHEET 1.11): the Wyrmkin's spell 26050 twelve to sixteen times in 50 s", mn=12, mx=16),
                           W(tl, "aura+ player 56503", 24, 26.5, "Y7: the aura 56503 on One at 25 s (two Wyrmkins cast it: the first application is read, no max)"),
                           W(tl, "spell 56503 by 60745 hit on player", 24, 26.5, "Y7 (`sc:216-228`): each Wyrmkin's venom hits One, in melee within 5 yd centre to centre, at 25 s",
                             mn=1, mx=2),
                           W(tl, "spell 56503 by 60745 hit on player", 45, 47.5, "Y7: and again 21 s after its cast (the timer re-armed by a cast that took, `sc:227-228`)",
                             mn=1, mx=2),
                           W(tl, "spell 56503 by 60745 hit on player", 0, 50, "Y7: one hit per Wyrmkin per 21 s: two Wyrmkins, at most four in 50 s", mx=4)],
               ["Measures Y6, Y7 on the Wyrmkin pack (guid 2570739)."])


def card_trash_scalebane():
    trash_card("es-trash-scalebane", 2570778, "Sanctum Scalebane", 60746, 80, "Emerald Sanctum: the Scalebane pack -- the Supressor's casts, the Scalebane's casts (Y5, Y8)", 50,
               lambda tl: [W(tl, "start 56501 by 61212", 14, 16.5, "Y5 (SHEET 1.11): the Supressor's 56501 at 15 s", mx=1),
                           W(tl, "start 56501 by 61212", 28, 31, "Y5: the second 56501 14-15 s later", mx=1),
                           W(tl, "start 19983 by 60746", 0, 50, "Y8: the Scalebane's Cleave 19983 at 6 s, then 6 s: seven to nine in 50 s", mn=7, mx=9),
                           W(tl, "start 56504 by 60746", 24, 26.5, "Y8: the Scalebane's 56504 at 25 s", mx=1)],
               ["Measures Y5, Y8 on the Scalebane pack (guid 2570778)."])


def card_trash_wyrm():
    trash_card("es-trash-wyrm", 2570738, "Sanctum Wyrm", 60744, 80, "Emerald Sanctum: the Wyrm -- Acid Breath, Poison Bolt Volley (Y4)", 50,
               lambda tl: [W(tl, "start 24839 by 60744", 19, 21.5, "Y4 (SHEET 1.11): Acid Breath 24839 at 20 s", mx=1),
                           W(tl, "start 24839 by 60744", 39, 42, "Y4: the second Acid Breath at 40 s", mx=1),
                           W(tl, "start 24099 by 60744", 0, 50, "Y4: Poison Bolt Volley 24099 three times in 50 s", mn=3, mx=3)],
               ["Measures Y4 on the Wyrm (guid 2570738)."])


def card_trash_dragonkin():
    def build(tl):
        return [E(att(60742), "wire", after="pw", before=tl.m(3), mn=4, quote="Y9 (SHEET 1.11): four Dreamers of the pack attack One in the pull"),
                E(att(60743), "wire", after="pw", before=tl.m(3), mn=2, quote="Y9: two Dragonkin attack One in the pull"),
                W(tl, "aura+ player 56500", 9, 11.5, "Y2: the aura 56500 on One at 10 s (four Dreamers cast it: the first application is read, no max)"),
                W(tl, "start 27564 by 60743", 0, 30, "Y3: the Dragonkin's 27564 four to six times in 30 s", mn=4, mx=6)]
    trash_card("es-trash-dragonkin", 2570733, "Sanctum Dragonkin", 60743, 60, "Emerald Sanctum: the Dragonkin pack -- the aura and the spell, the pack joins (Y2, Y3, Y9)", 30, build,
               ["Measures Y2, Y3, Y9 on the Dragonkin pack (guid 2570733)."])


BUILDERS = [card_erennius, card_erennius_curse, card_erennius_kill, card_erennius_first, card_loot_erennius,
            card_gossip, card_solnius_p1, card_solnius_hard, card_hard_end, card_dragon, card_sleep, card_sleep_far, card_portals_close,
            card_late, card_evade, card_dispel, card_loot_solnius,
            card_trash_wyrmkin, card_trash_scalebane, card_trash_wyrm, card_trash_dragonkin]


NEEDS_KNOBS = (
    ("clock", r"\.(?:lab|debug) clock\b"),
    ("trace_toggle", r"\.trace (?:on|off|dir)\b"),
    ("timescale", r"\.debug timescale\b"),
    ("roll", r"\.lab roll\b"),
    ("pick", r"\.lab pick\b"),
    ("castfail", r"\.lab castfail\b"),
)


def needs_lines(c, map_id, instanced, module, exclusive=False):
    """The card's `[needs]` table: what the parallel runner reads to schedule it beside other cards."""
    says = []
    for st in c.steps:
        for d, _ in st.actions:
            if isinstance(d, dict):
                for k in ("say", "lua"):
                    v = d.get(k)
                    if isinstance(v, str):
                        says.append(v)
    text = "\n".join(says)
    knobs = [word for word, pat in NEEDS_KNOBS if re.search(pat, text)]
    if re.search(r"(?i)(?:\bUPDATE\s+\S+\s+SET\b|\bINSERT\s+INTO\b|\bDELETE\s+FROM\b)", text):
        knobs.append("rows_edit")
    reload = bool(re.search(r"\.reload\b", text))
    if knobs or reload or re.search(r"\.event (?:start|stop|enable|disable)\b", text):
        exclusive = True
    companion = list(getattr(c, "companion", []) or [])
    two = "Two" in companion or bool(re.search(r"\bTwo\b", text))
    out = ["[needs]"]
    if map_id is not None:
        out.append("map = %d" % map_id)
    out.append("instanced = %s" % ("true" if instanced else "false"))
    out.append("module = %s" % jstr(module))
    out.append("exclusive_world = %s" % ("true" if exclusive else "false"))
    out.append("knobs = [%s]" % ", ".join(jstr(k) for k in knobs))
    out.append("needs_two_bot = %s" % ("true" if two else "false"))
    out.append("reload = %s" % ("true" if reload else "false"))
    out.append("")
    return out


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Emerald-Sanctum/es_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Emerald-Sanctum/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i2 (or i1 / w2). Rows run: i3 (or w1).")
    for h in [c.lead_why or lead_note(), WORLD_TXT] + list(c.header):
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    if c.companion:
        L.append("companion = [%s]   # the bots of the party; trt's \"Parta\" step brings them in and groups them"
                 % ", ".join("{ name = %s, role = \"heal\" }" % jstr(n) for n in c.companion))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "keep"')
    L.append("trash_why = %s" % jstr(c.trash_why))
    if c.setup_reason:
        L.append("setup_reason = %s" % jstr(c.setup_reason))
    if c.god_off:
        L.append("god_off_reason = %s" % jstr(c.god_off))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "es"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Emerald-Sanctum"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-emerald-sanctum/",')
    L.append("]")
    L.append("dungeon = %s" % jstr(DISPLAY))
    L.append("depends = [")
    for d in ["core:modules/mod-emerald-sanctum/", "rows:es-rows", "trt:crates/trt/"]:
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
    L += needs_lines(c, 807, True, "mod-emerald-sanctum")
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
