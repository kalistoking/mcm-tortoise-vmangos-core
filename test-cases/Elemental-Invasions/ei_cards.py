import re
import itertools
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Elemental-Invasions/ei_cards.py"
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
    into the slot's name; no unit name here holds one, but the escape stays so a name never breaks the literal."""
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


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import lead_reset  # noqa: E402


def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    setup.actions = lead_reset.actions(lua, w) + setup.actions
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + ([dict(FERR(mk), **({"before": st.ferr_before} if st.ferr_before else {}))] if st.ferr else [])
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
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None, ferr=True, ferr_before=None):
        self.name = name
        self.ferr = ferr
        self.ferr_before = ferr_before
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control
        self.timeout = timeout




# ==== the floor table: every literal teleport takes its z from the server's floor
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "ei_floor.tsv"), "test-cases/Elemental-Invasions/ei_cards.py", check=CHECK_ONLY)

ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_INV = ("npc_invaderAI", ROWS_AI)
TICK = 1.35  # one rows AI tick (1.25-1.35 s)
# The creature_spells list, as the core runs it (CreatureAI.h:63, :146; CreatureAI.cpp:187-207 SetSpellsList/UpdateSpellsList,
# :210-286 DoSpellsListCasts):
#  - each spell's timer starts at urand(init min, init max) when the list is set (the spawn); out of combat the list is not updated;
#  - the delay is armed at 1200 ms, so the first update in combat checks at once and takes a full 1.2 s off every timer: a spell
#    can come 1.2 s before its init min (on i1 Trample and Cone of Cold, init min 8 s, came 7.53 s after the attack line);
#  - then a check comes each time 1.2 s of update time has gathered (the update that runs it adds nothing), 1.22-1.30 s apart in
#    the runs (TICK = 1.35 is the bound); each check takes the gathered time (1.2 s or more) off every timer still running;
#  - a timer at or under the check's time makes its spell ready (timer 0): a ready spell waits, its timer neither runs nor is
#    reset, until a check casts it and draws urand(repeat min, repeat max) for the next one;
#  - a check walks the list in its order and casts the first ready spell only: no later spell in the same check, and none at all
#    while a cast bar runs (all four boss lists have castFlags 0, so no triggered or interrupting row; probability 100, no re-roll);
#  - a ready spell whose cast fails (Boulder at a victim in melee) is passed over: it keeps no other spell back and stays ready.
# So a low spell can wait behind every higher one that is ready and behind any bar: Shock, last of the Windreaver's four, came
# 12.66 s after the attack line on i3 behind Enveloping Winds (2 s bar), Chain Lightning (2 s bar) and Lightning Cloud.
LIST_CHECK = 1.2
# Boss spells with a minimum range: never cast at a victim in melee (SpellRange.dbc). Boulder 23392, rangeIndex 54, 5-30 yd:
# no cast in any run while One held melee, so it is recorded, not judged (and it keeps no other spell back).
MIN_RANGE = {23392: 5}
# The cast bars of the boss spells (spell_template castingTimeIndex through SpellCastTimes.dbc; start to hit in every run:
# 9574 2.16-2.23 s, 23103 and 23106 1.99-2.06 s, 23102 0.97-1.05 s); a spell not here is instant.
CAST = {9574: 2.2, 23103: 2.0, 23106: 2.0, 23392: 2.0, 23102: 1.0}
# The wire line a boss clause counts is the spell's hit, which comes after the bar ends: at most one update and a missile's
# flight at melee range later (measured 0.09 s at most over all runs), plus the jitter of the anchor line.
HIT_LAG = 0.25
# The first check in combat comes with the first update after the attack line: at most one update (TICK - 1.2 s) later.
FIRST_CHECK = round(TICK - LIST_CHECK, 2)


def _checks(secs, per):
    return max(0, math.ceil(round(secs / per, 6)))


def list_worst(spells, need):
    """The latest check (0 = the first in combat) by which a spell of the list has been cast n times, over every legal run.

    spells: the list in its order, (id, init lo, init hi, repeat lo, repeat hi). need: {id: n}. Returns {id: [check of cast 1 .. n]}.
    A timer of t s makes its spell ready after between ceil(t / TICK) and ceil(t / 1.2) checks (each check takes 1.2-1.35 s off);
    every timer draw is free in that range, independently (a superset of the core's runs, where one check's time is shared by all
    timers), so the result is an upper bound. A bar of c s keeps back the following checks that start before it ends: those
    under c s at 1.35 s a check at least, those under c + 0.15 s (the bar ends on an update) at 1.2 s a check at most. The search walks every reachable state of the list check by check."""
    n = len(spells)
    never = [s[0] in MIN_RANGE for s in spells]
    init = [range(_checks(s[1] - LIST_CHECK, TICK), _checks(s[2] - LIST_CHECK, LIST_CHECK) + 1) for s in spells]
    rep = [range(max(1, _checks(s[3], TICK)), _checks(s[4], LIST_CHECK) + 1) for s in spells]
    bar = []
    for s in spells:
        c = CAST.get(s[0], 0)
        bar.append(range(sum(1 for k in range(1, 10) if c and k * TICK < c), sum(1 for k in range(1, 10) if c and k * LIST_CHECK < c + 0.15) + 1))
    out = {}
    for ti in range(n):
        sid = spells[ti][0]
        if never[ti] or not need.get(sid):
            continue
        want = need[sid]
        # a state: the checks until each spell is ready (0 = ready; a spell that never casts is never ready), the checks still under a bar,
        # the casts of the spell judged (capped at the count wanted)
        states = {(tuple(c), 0, 0) for c in itertools.product(*[(10 ** 6,) if never[j] else init[j] for j in range(n)])}
        res = []
        k = 0
        while len(res) < want:
            if k > 400:
                raise SystemExit("list_worst: spell %d never reaches %d casts" % (sid, want))
            new = set()
            for rem, blk, cnt in states:
                caster = None
                if blk == 0:
                    for j in range(n):
                        if rem[j] <= 0:
                            caster = j
                            break
                base = tuple(0 if r <= 0 else r - 1 for r in rem)
                if caster is None:
                    new.add((base, max(0, blk - 1), cnt))
                    continue
                c2 = min(cnt + (caster == ti), want)
                for m in rep[caster]:
                    b = list(base)
                    b[caster] = m - 1
                    for nb in bar[caster]:
                        new.add((tuple(b), nb, c2))
            states = new
            low = min(s[2] for s in states)
            while len(res) < low:
                res.append(k)
            k += 1
        out[sid] = res
    return out

# ---- the four elements. Spells: (id, name, first lo, first hi, repeat lo, repeat hi, repeats judged, lower bound judged);
# the boss spells in their creature_spells list's order (spellId_1, _2, ...), which is the order a check casts them in
EL = {
    "fire": dict(
        folder="Fire", ev=68, bev=72, rift=179666, rift_guid=399340, inv=14460, invn="Blazing Invader", boss=14461, bossn="Baron Charr",
        stage=30008, kills=30012, guards=3, loot=(83550, "Primordial Flame"), nrifts=15,
        rstand=(-7031.1, -1271.5, -266.0, "30 yd from rift 399340 on open ground, floor -266"),
        bstand=(-7384.7, -1196.2, -270.9, "35 yd from the spawn of Baron Charr"),
        pts=[(-7039.0, -1301.4), (-7037.2, -1353.2), (-7081.1, -1481.0), (-7215.3, -1502.1), (-7286.9, -1486.6), (-7349.7, -1472.0), (-7313.7, -1407.9),
             (-7338.0, -1327.4), (-7293.0, -1275.8), (-7297.6, -1167.3), (-7236.4, -1191.5), (-7203.4, -1138.9), (-7111.9, -1125.2), (-7098.7, -1184.1), (-7055.4, -1253.8)],
        ispells=[(11968, "Fire Shield", 0, 2.1, 6, 8, 2, False), (23113, "Blast Wave", 1, 6.8, 13, 18, 1, True)],
        bspells=[(9574, "Flame Buffet", 8, 12, 8, 12, 2), (15285, "Fireball Volley", 6, 10, 15, 20, 1)],
        texts=[("i come to burn this land of its impurity", "sp"), ("all shall be consumed in the end", "dth")], sp_kind="y", dth_kind="y",
        sp_text='"Hear me, denizens of the Crater! I come to burn this land of its impurity!" (9662)', dth_text='"You have not seen the last of me fools! All shall be consumed in the end!" (9661)',
        rows_ids="BF1-BF5", trash=("n/a", "the ring pick found no native spawn within 40 yd of the rift stand (the open check 6.7 of the SHEET), and no native within 40 yd of the boss stand (the nearest is 58 yd); the guards and invaders are the event's own"),
    ),
    "air": dict(
        folder="Air", ev=69, bev=73, rift=179667, rift_guid=58000, inv=14455, invn="Whirling Invader", boss=14454, bossn="The Windreaver",
        stage=30011, kills=30015, guards=3, loot=(83553, "Unyielding Gust"), nrifts=16,
        rstand=(-6393.5, 1480.7, 4.66, "about 30 yd from the rift at (-6417.8, 1498.3), floor 4.66"),
        bstand=(-6728.2, 1773.4, 0.25, "35 yd from the spawn of The Windreaver"),
        pts=[(-6417.8, 1498.3), (-6330.5, 1488.4), (-6340.0, 1401.0), (-6506.6, 1498.9), (-6561.3, 1591.5), (-6598.1, 1729.6), (-6646.2, 1804.0), (-6564.0, 1789.1),
             (-6619.9, 1870.8), (-6483.5, 1806.0), (-6491.2, 1903.2), (-6559.6, 1957.2), (-6687.4, 1905.8), (-6266.9, 1403.9), (-6593.4, 1520.9), (-6614.8, 1662.5)],
        ispells=[(17207, "Whirlwind", 0, 2.3, 9, 12, 1, False)],
        bspells=[(23106, "Chain Lightning", 8, 12, 8, 12, 2), (23103, "Enveloping Winds", 6, 10, 18, 24, 1), (23105, "Lightning Cloud", 10, 16, 14, 20, 1), (23104, "Shock", 6, 8, 6, 8, 3)],
        texts=[("appear amidst a tumultuous conflagration", "sp"), ("dissipates into the ether", "dth")], sp_kind="e", dth_kind="e",
        sp_text='the emote "%s and his invading forces appear amidst a tumultuous conflagration in the northwest of Silithus." (9669)', dth_text='the emote "%s dissipates into the ether, his howling winds still ringing in your ears." (9668)',
        rows_ids="BA2-BA7", trash=("n/a", "the nearest native to the rift stand is 33 yd away (entry 11744), inside the 40 yd of the ring rule: no point of the ring is cleaner, and an invader's pull is told from a native's by the entry of every attack line; the boss stand has no native within 64 yd"),
    ),
    "earth": dict(
        folder="Earth", ev=70, bev=74, rift=179664, rift_guid=399355, inv=14462, invn="Thundering Invader", boss=14464, bossn="Avalanchion",
        stage=30010, kills=30014, guards=3, loot=(83551, "Evershifting Stone"), nrifts=10,
        rstand=(4662.1, -7201.6, 127.0, "about 30 yd from rift 399355, floor 127.5"),
        bstand=(4569.3, -7411.9, 89.5, "35 yd from the spawn of Avalanchion"),
        pts=[(4683.3, -7180.4), (4763.4, -7308.3), (4676.9, -7352.2), (4638.6, -7403.4), (4585.7, -7399.0), (4548.6, -7278.1), (4575.9, -7196.5), (4635.9, -7176.6),
             (4699.5, -7287.8), (4608.0, -7310.4)],
        ispells=[(11428, "Knockdown", 0, 2.3, 11, 15, 1, False), (23114, "Earth Shock", 3, 6.8, 9, 13, 1, True)],
        bspells=[(6524, "Ground Tremor", 8, 12, 10, 15, 1), (23392, "Boulder", 6, 10, 15, 20, 1), (5568, "Trample", 8, 12, 8, 12, 2)],
        texts=[("tiny mortals - me here", "sp"), ("you no can beat me", "dth")], sp_kind="y", dth_kind="y",
        sp_text='"Tiny mortals - me HERE! Doom you meet!" (9658)', dth_text='"What?! You no can beat me! Me will return!" (9660)',
        rows_ids="BE1-BE6", trash=("n/a", "the nearest native to the rift stand is 53 yd away and to the boss stand 45 yd (beyond the 40 yd of the ring rule); the guards and invaders are the event's own"),
    ),
    "water": dict(
        folder="Water", ev=71, bev=75, rift=179665, rift_guid=399365, inv=14458, invn="Watery Invader", boss=14457, bossn="Princess Tempestria",
        stage=30009, kills=30013, guards=4, loot=(83552, "Unmelting Ice"), nrifts=14,
        rstand=(6527.7, -3965.9, 658.3, "30 yd from rift 399365, floor 658.29"),
        bstand=(6512.9, -4072.3, 658.35, "35 yd from the spawn of Princess Tempestria"),
        pts=[(6527.7, -3935.9), (6454.4, -3965.6), (6532.1, -4069.7), (6603.9, -4095.3), (6564.0, -4151.6), (6530.6, -4265.0), (6463.1, -4146.9), (6579.6, -4214.0),
             (6543.4, -4247.0), (6475.8, -4196.9), (6521.7, -4136.1), (6521.8, -4044.1), (6500.3, -3969.9), (6596.6, -4112.1)],
        ispells=[(20005, "Chilled", 2, 6.8, 5, 8, 2, True), (19133, "Frost Shock", 3, 6.8, 8, 15, 1, True)],
        bspells=[(22746, "Cone of Cold", 8, 12, 14, 18, 1), (14907, "Frost Nova", 6, 10, 15, 20, 1), (23102, "Frostbolt", 4, 6, 6, 8, 3), (10987, "Geyser", 10, 14, 10, 14, 1)],
        texts=[("this frozen land shall suffice for a start", "sp"), ("you will all pay dearly when i return from the depths", "dth")], sp_kind="y", dth_kind="y",
        sp_text='"This frozen land shall suffice for a start..." (9666)', dth_text='"You will all pay dearly when I return from the depths!" (9664)',
        rows_ids="BW1-BW7", trash=("n/a", "the nearest native to the rift stand is 53 yd away and to the boss stand 49 yd (beyond the 40 yd of the ring rule); the guards and invaders are the event's own"),
    ),
}
RIFT_IDS = {"fire": "IF1, IF2", "air": "IA2 (IA1 recorded)", "earth": "IE1, IE2", "water": "IW1, IW2"}
BOSS_IDS = {"fire": "BF1-BF5", "air": "BA1 (recorded), BA2-BA7", "earth": "BE1-BE6", "water": "BW1-BW7"}

BAG_COUNT = ("local function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
             "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':') then "
             "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end ")
AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"


def q(s):
    return "'" + s.replace(chr(92), chr(92) * 2).replace("'", chr(92) + "'") + "'"


def lua_ei(e):
    """The card's Lua helpers. The record: the boss texts by key (time, key, chat event), the `.gps` parse, the `Variable N value is M` replies (trtV; not found = -1),
    the replies of `.npc info` / `.npc aiinfo`, the "X dies." lines by name, the swing state and the pull clocks (PLAYER_REGEN_DISABLED sets trtClk[trtArmN] on its first fire after a step arms it)."""
    tx = "trtTx = { " + ", ".join("{ %s, %s }" % (q(a), q(b)) for a, b in e["texts"]) + " } "
    pts = "trtPts = { " + ", ".join("%g, %g" % p for p in e["pts"]) + " } "
    return (
        "trtDie = {} trtYl = {} trtClk = {} trtV = {} trtArmN = nil trtGX = nil trtGY = nil trtGZ = nil trtGH = nil trtNi = nil trtAi = nil trtSwing = nil trtDT = nil trtB0 = nil "
        "trtKb = nil trtKg = nil trtKt = nil trtKf = nil trtTh = nil trtCx = {} trtPk = 0 trtBoss = " + q(e["bossn"]) + " " + tx + pts
        + "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
        "for _, ev in ipairs({ 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
        "'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'PLAYER_REGEN_DISABLED' }) do trtW:RegisterEvent(ev) end "
        "trtW:SetScript('OnEvent', function() "
        "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
        "elseif event == 'PLAYER_REGEN_DISABLED' then if trtArmN and not trtClk[trtArmN] then trtClk[trtArmN] = GetTime() trtArmN = nil end else "
        "local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
        "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
        "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) trtGH = nil end "
        "local _, _, gg, gf = string.find(m, 'GroundZ: ([%-%d%.]+)%s+FloorZ: ([%-%d%.]+)') if gg and trtGZ then trtGH = trthz(trtGZ, tonumber(gf), tonumber(gg)) end "
        "local _, _, vi, vv = string.find(m, 'Variable (%d+) value is (%d+)') if vi then trtV[tonumber(vi)] = tonumber(vv) end "
        "local _, _, ni = string.find(m, 'Not found variable (%d+)') if ni then trtV[tonumber(ni)] = -1 end "
        "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
        "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(m, '^(.+) dies%.') "
        "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 if nm == trtBoss then trtDT = GetTime() end end "
        "else local lm = string.lower(m) local k = nil "
        "for i = 1, table.getn(trtTx) do if string.find(lm, trtTx[i][1], 1, true) then k = trtTx[i][2] end end "
        "if k then table.insert(trtYl, { GetTime(), k, event }) end end end end) end "
        "trtDie = {} trtYl = {} return 'ei watch' end "
        # the texts of key k heard between lo and hi seconds after the clock `base`: a yell, a say and an emote counted apart
        "function trty(tag, k, base, lo, hi) if not base then return 'ei ' .. tag .. ' ' .. k .. ' noclock end' end local y = 0 local s = 0 local e = 0 "
        "for i = 1, table.getn(trtYl) do local r = trtYl[i] if r[2] == k then local d = r[1] - base if d >= lo and d <= hi then "
        "if r[3] == 'CHAT_MSG_MONSTER_YELL' then y = y + 1 elseif r[3] == 'CHAT_MSG_MONSTER_SAY' then s = s + 1 else e = e + 1 end end end end "
        "return 'ei ' .. tag .. ' ' .. k .. ' y=' .. y .. ' s=' .. s .. ' e=' .. e .. ' end' end "
        "function trtvar(id) return 'ei var ' .. id .. '=' .. tostring(trtV[id]) .. ' end' end "
        "function trtn(id) local v = trtV[id] if v == nil or v < 0 then return 0 end return v end "
        "function trtunit(n) if UnitName('target') ~= n then return 'ei unit=wrong ' .. tostring(UnitName('target')) end "
        "if UnitHealth('target') <= 0 then return 'ei unit=dead' end return 'ei unit=ok' end "
        "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
        # a living unit of the name: by name (the nearest, dead or alive) and by TAB (living enemies only, by the screen) in turn, each read a frame later
        "function trtpick(n) if UnitName('target') == n and UnitHealth('target') > 0 then return true end trtPk = trtPk + 1 "
        "if math.mod(trtPk, 2) == 1 then TargetByName(n, true) else TargetNearestEnemy() end return false end "
        # the z a hop onto a `.gps` spot lands at: the floor under the unit (FloorZ; the unit's own z when no floor was found within 10 yd under it),
        # the terrain (GroundZ) when that is above it and at most 8 yd over the unit, plus 0.25 yd
        "function trthz(z, f, g) local h = z if f and f > -100000 and z - f < 10 then h = f end if g and g > h and g - z <= 8 then h = g end return h + 0.25 end "
        # the distance in 2D from (x, y) to the nearest guard corpse the card made (none: far)
        "function trtcd(x, y) local b = 1000000 for i = 1, table.getn(trtCx) do local p = trtCx[i] local d = math.sqrt((x - p[1]) ^ 2 + (y - p[2]) ^ 2) if d < b then b = d end end return b end "
        "function trtr3(n) if UnitName('target') ~= n or not trtGX then return 'ei r3 ok=no nounit end' end local b = 1000000 "
        "for i = 1, table.getn(trtPts), 2 do local d = math.sqrt((trtGX - trtPts[i]) ^ 2 + (trtGY - trtPts[i + 1]) ^ 2) if d < b then b = d end end "
        "return 'ei r3 ok=' .. (b <= 32 and 'yes' or 'no') .. ' d=' .. string.format('%.1f', b) .. ' end' end "
        "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'ei loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'ei loot=' .. n end "
        + BAG_COUNT + "return 'ei helpers'")


GM_OFF = [say(".gm off", "One is a player again: no GM, so the invaders are his enemies and take him up"), w(2)]
GM_ON = [say(".gm on", "FALLBACK, setup: One is a GM until the fight, so no invader, guard or boss takes him up while the event starts (the reads there are of new spawns, which a player is sent as well)"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.unaura`, `.additem` and `.gps` take the server's selection, One")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"
FACE = A({"face": "target"}, "a player turns to the unit he has selected before he swings")


def hold_until(var, secs, every=0.5, mx_extra=10, mk=None, c=None):
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end mark puts one there."""
    return [SELF, w(0.5), say(".gps", GPS), w(2), mark(mk)]


def aiinfo_read(what, tag="ai"):
    return [lua("trtAi = nil return 'ei ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, row_note, tag="ai"):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world, `ei:309-372`) or %s (the rows world: %s); neither, and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def read_var(tag, vid, what):
    """`.variable <id>` and its parsed reply: `ei var <id>=<n> end` (n = -1: not found; none: no reply)."""
    return [lua("trtV[%d] = nil return 'ei rd %s armed'" % (vid, tag)), mark(tag), say(".variable %d" % vid, "FALLBACK, a GM read: %s" % what), w(1.5),
            lua("return trtvar(%d)" % vid, "the parsed reply"), w(1), mark(tag + "e")]


def var_is(tag, vid, vals, quote, premise=False):
    return E("ei var %d=%s end" % (vid, vals[0]), "lua", any_=["ei var %d=%s end" % (vid, v) for v in vals[1:]] or None, after=tag, before=tag + "e", mn=1, premise=premise, quote=quote)


def pick_acts(name, mx=16):
    return [until("return trtpick(%s)" % q(name), every=0.5, mx=mx, c="a living %s is picked: by name (the nearest, which may be a corpse) and by TAB (living enemies only) in turn, each read a frame later, at most %d s" % (name, mx // 2)), w(0.5)]


def name_pick(name, mx=16):
    """A living unit picked by its exact name (the nearest; a frame late, then re-read): the pick a GM can make, whom no creature is an enemy of."""
    return [until("if UnitName('target') == %s and UnitHealth('target') > 0 then return true end TargetByName(%s, true) return false" % (q(name), q(name)), every=0.5, mx=mx,
                  c="the nearest %s picked by name, alive, at most %d s" % (name, mx // 2)), w(0.5)]


def hop_to(name, tag, what):
    """One hops onto the live spot of the selected unit: `.gps` reads the selection's place and the floor under it, `.go xyz` lands there on the floor.
    The invaders wander within 30 yd of their rift and the bosses walk a path, so a stand chosen before the start is 30-100 yd from them:
    there no invader takes One up (their aggro radius is about 15 yd against a level 60), the melee hold does not catch a walker, and a death
    that far gives no "dies." line (i1-20261121-150402, i1-20261121-151442).
    The z is the floor's (trthz: FloorZ, or GroundZ above it), plus 0.25 yd, never the unit's: a unit's z is its spline's and can sit over
    or under the floor. i3-20261122-141324: a Blazing Invader stood at z -261.45 over the floor -262.48 on a 50-degree slope under Fire Plume
    Ridge (vmapfloor: -259.6 one yard up the slope, -263.7 one yard down); One hopped onto its z, fell the yard, slid down the slope to -263.8
    and the 2.35 yd drop read as a fall through the floor under the snap, in the Fight and the Kill."""
    return [lua("trtGX = nil return 'ei %s armed'" % tag), mark(tag), say(".gps", "FALLBACK, setup: the place of %s and the floor under it (`.gps` reads the selection)" % what),
            until("return trtGX ~= nil and trtGH ~= nil", every=0.25, mx=40, c="the `.gps` reply with its floor line, up to 10 s"),
            lua("if UnitName('target') == %s and UnitHealth('target') > 0 and trtGX then SendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtGX, trtGY, trtGH or trtGZ), 'SAY') return 'ei %s hop=sent' end return 'ei %s hop=none'"
                % (q(name), tag, tag), "FALLBACK, setup: One hops onto the live spot of %s, on the floor under it (the shortest legal way to the subject)" % what), w(2), mark(tag + "e")]


def unaura_all():
    return [SELF, w(0.5), say(".unaura all", "FALLBACK, the auras the fight left on One go"), w(0.5)]


def spell_checks(sp, anc, anc_log, pm, who, rows_note, worst=None, ahead=None):
    """The windows of one timed spell from the anchor line. An invader's: the first in [lo, hi], the Nth by a count at the cumulative
    upper edge, no cast before lo. A boss's (worst: the latest check of each cast, list_worst; ahead: the spells before it in the list):
    cast n within the time of its worst check plus the cast bar and the hit's lag, no cast before init lo less the first check's 1.2 s."""
    sid, name, flo, fhi, rlo, rhi, nrep = sp[:7]
    low = sp[7] if len(sp) > 7 else True
    txt = "spell %d by %d" % (sid, who)
    out = []
    boss = worst is not None or sid in MIN_RANGE
    who_anchor = "boss's attack line" if boss else "first puller's target line"
    cast = CAST.get(sid, 0) if boss else 0
    if boss and sid in MIN_RANGE:
        win = fhi + TICK + cast + nrep * (rhi + TICK + cast)
        out.append(E(txt, "wire", anchor=anc, anchor_log=anc_log, after=pm, plus=0, within=round(win, 2), mn=0, mx=99,
                     quote="%s, recorded: the casts of %s (%d) within %g s of the %s (the creature_spells range is %g-%g s, then %g-%g s); the spell needs its victim %d yd away or more "
                           "(SpellRange.dbc), and One holds melee on the boss, so a player in melee sees none; the count is the read" % (
                               rows_note, name, sid, win, who_anchor, flo, fhi, rlo, rhi, MIN_RANGE[sid])))
        return out
    if not boss:
        top = fhi
        out.append(E(txt, "wire", anchor=anc, anchor_log=anc_log, after=pm, plus=0, within=round(top, 2), mn=1,
                     quote="%s: %s (%d) is cast within %g s of the %s (the C++ range is %g-%g s; for a boss one rows tick of %g s is added)" % (
                         rows_note, name, sid, top, who_anchor, flo, fhi, TICK)))
    else:
        top = boss_win(worst[0], sid)
        out.append(E(txt, "wire", anchor=anc, anchor_log=anc_log, after=pm, plus=0, within=top, mn=1,
                     quote="%s: %s (%d) is cast within %g s of the %s: the creature_spells range is %g-%g s, and the latest first cast over every draw of the list's timers "
                           "is at check %d (%s; the first check %g s after the line, then %g s a check at most%s, and %g s to the hit line)" % (
                               rows_note, name, sid, top, who_anchor, flo, fhi, worst[0], ahead, FIRST_CHECK, TICK, ", the bar %g s" % cast if cast else "", HIT_LAG)))
    if low and flo > 0:
        early = flo - 0.3 - (LIST_CHECK if boss else 0)
        why = (" less the spell list's first check in combat, which takes %g s off at once" % LIST_CHECK) if boss else ""
        if early > 0:
            out.append(F(txt, "wire", anchor=anc, anchor_log=anc_log, after=pm, plus=0, within=round(early, 2),
                         quote="%s: no %s (%d) before %g s (the first window opens at %g s%s)" % (rows_note, name, sid, round(early, 2), flo, why)))
    for k in range(1, nrep + 1):
        if not boss:
            win = round(top + k * rhi, 2)
            q_ = "the first window plus %d repeats of %g-%g s" % (k, rlo, rhi)
        else:
            win = boss_win(worst[k], sid)
            q_ = "repeats of %g-%g s; the latest legal run of the list puts cast %d at check %d, with the same waits as the first" % (rlo, rhi, k + 1, worst[k])
        out.append(E(txt, "wire", anchor=anc, anchor_log=anc_log, after=pm, plus=0, within=win, mn=k + 1,
                     quote="%s: %d casts of %s (%d) within %g s (%s)" % (rows_note, k + 1, name, sid, win, q_)))
    return out


def boss_win(check, sid):
    """The time from the boss's attack line by which the hit line of a cast made at the given check has come."""
    return round(FIRST_CHECK + check * TICK + CAST.get(sid, 0) + HIT_LAG, 2)


_WORST = {}


def boss_worst(e):
    """The latest check of each judged cast of every boss spell, the names of the spells before each in the list, and the Fight's
    hold (s from the pull): the last window plus 3 s, 62 s at least."""
    if e["boss"] in _WORST:
        return _WORST[e["boss"]]
    sp = e["bspells"]
    worst = list_worst([(s[0], s[2], s[3], s[4], s[5]) for s in sp], {s[0]: s[6] + 1 for s in sp if s[0] not in MIN_RANGE})
    ahead = {}
    for i, s in enumerate(sp):
        before = [t[1] for t in sp[:i] if t[0] not in MIN_RANGE]
        ahead[s[0]] = ("behind %s ahead of it in the list and any cast bar" % " and ".join(before)) if before else "first in the list, behind any cast bar"
    last = max(boss_win(v[-1], s) for s, v in worst.items())
    _WORST[e["boss"]] = (worst, ahead, last, max(62, int(math.ceil(last + 3))))
    return _WORST[e["boss"]]


def setup_step(e, boss):
    """Setup, the shortest legal way to the subject: god mode, the invisibility that keeps the invaders off One while the event starts, one hop to the stand, the premises."""
    st = e["bstand"] if boss else e["rstand"]
    go = FLOOR.go(1, st[0], st[1], st[2], "the %s stand, %s" % ("boss" if boss else "rift", st[3]))
    subj = ("seen %d" % e["boss"]) if boss else ("go+ %d" % e["rift"])
    acts = [mark("s0"), say(".gm on"), w(1), say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible, and `.gm off` keeps that): a unit sees, pulls and touches One as any player"), w(0.5),
            lua(lua_ei(e), "the card's Lua helpers: the record of the boss texts, the variable replies, the `.gps` parse, the replies of `.npc aiinfo`, the dies-lines, the swing and the pull clocks"),
            lua("return trtwatch()", "the record is armed"), SELF, w(0.5),
            say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp)"), w(1),
            say(".gm off", "One is no GM before he arrives: under `.gm on` the server sends unspawned objects, so a rift of the stopped event would show"), w(2),
            mark("g0"), say(go, "FALLBACK, setup: the hop to the stand (the floor is the server's, ei_floor.tsv)"), w(8), mark("g0e")]
    acts += read_var("v1", e["stage"], "the stage variable %d" % e["stage"])
    if not boss:
        acts += read_var("v2", e["kills"], "the kill variable %d" % e["kills"])
    chk = [var_is("v1", e["stage"], ["1", "-1"], "V1: `.variable %d` reads \"value is 1\" or \"Not found\" (the world is clean); else cannot judge, and the Restore still runs" % e["stage"], True),
           F(subj, "wire", after="g0", before="g0e", premise=True,
             quote="G2: %s is not seen at the stand (the event %d is off, One is no GM); otherwise the world is dirty and the Start cannot be judged" % ("the boss" if boss else "the rift", e["bev"] if boss else e["ev"]))]
    if not boss:
        chk.append(var_is("v2", e["kills"], ["0", "-1"], "V1: `.variable %d` reads \"value is 0\" or \"Not found\" (no kill is counted); else cannot judge" % e["kills"], True))
    acts += GM_ON
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", "Setup: god mode, the hop to the stand, the stage%s clean, the %s not there (read with One no GM), then One a GM until the fight" % ("" if boss else " and kill variables", "boss" if boss else "rift"),
                acts, chk, control=True, timeout=150)


def rift_card(k):
    e = EL[k]
    inv, invn, K, S, ev = e["inv"], e["invn"], e["kills"], e["stage"], e["ev"]
    ANC = "target %d -> player [" % inv
    # ---- Start
    a = [mark("sm"), say(".event start %d" % ev, "FALLBACK, a GM act: the event starts by hand (event 13 stays disabled, so nothing else starts it)"), w(3.6)]
    a += name_pick(invn, 16)
    a += [lua("trtGX = nil return 'ei r3 armed'"), mark("r3"), say(".gps", "FALLBACK, a GM read: the picked invader's place (`.gps` reads the selection)"),
          until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3), lua("return trtr3(%s)" % q(invn), "the picked invader's distance from the nearest rift of the element"), w(1), mark("r3e")]
    a += aiinfo_read("the picked invader")
    c = [E("event started %d" % ev, "chat", after="sm", within=10, mn=1, premise=True, quote="G2: `.event start %d` answers `event started %d` (the event was off); a refusal and the Start cannot be judged" % (ev, ev)),
         E("go+ %d" % e["rift"], "wire", after="sm", within=10, mn=1, quote="R1: the rift %d is seen within 10 s of `.event start %d` (G2: the event's rows spawn at once)" % (e["rift"], ev)),
         E("seen %d" % inv, "wire", after="sm", within=10, mn=3, quote="R2: three or more %s are created within 10 s of the start (the first tick 0.5 s after the AI starts: stage 1 has min(2 + 1, 6) = 3 slots per rift)" % invn),
         E("ei r3 ok=yes", "lua", after="r3", before="r3e", mn=1,
           quote="R3: a picked %s, a few seconds after its creation, stands within 32 yd of the nearest rift of the element: the C++ summons it at the rift (`ei:66-67`) and wanders it within 30 yd of that point (`MoveRandom(true, 30)`); the point more than 15 yd away is only its home (`SetHomePosition`), where an evade walks it; the distance is recorded in the line" % invn)]
    c += aiinfo_checks(CLS_INV, invn, "AggressorAI today, the EventAI classes after the rows package")
    start = Step("Start", "Start: the event begins, the rift and its invaders appear, the AI class is recorded", a, c, timeout=120)

    # ---- Fight
    a = name_pick(invn, 12) + hop_to(invn, "ph", "the picked invader (One is still a GM, so it does not take him up)")
    a += [lua("trtArmN = 'p' trtSwing = nil return 'ei p armed'", "armed: the pull's clock is set in the client when One's combat begins (PLAYER_REGEN_DISABLED)"),
          mark("pm", "the windows open here: nothing takes One up before the `.gm off` below")]
    a += GM_OFF
    a += pick_acts(invn)
    a += [A({"melee": True}, "One holds melee on the invader: the hold walks him in and keeps him facing; no swing for 36 s"),
          until("return trtClk.p ~= nil", every=0.5, mx=80, c="the pull: an invader attacks One (his combat starts), at most 40 s; the clock is the client's"),
          lua("trtArmN = nil if trtClk.p then return 'ei p client' end return 'ei p none'", "the clock was set by the client at the pull"),
          hold_until("trtClk.p", 36, c="p+36: the spell windows are read from the invader's first target line")]
    a += lread("deb", "local n = 0 for i = 1, 16 do if UnitDebuff('player', i) then n = n + 1 end end return 'ei deb n=' .. n .. ' end'", "One's debuffs counted (recorded: the slows and the stun)", wait=0.5)
    a += [mark("fe")]
    c = [E("ei p client", "lua", after="pm", before="fe", mn=1, premise=True, quote="the pull happened and its clock is the client's; otherwise (no invader on a rows world today) the fight cannot be judged"),
         E(ANC, "wire", after="pm", before="fe", mn=1, premise=True, quote="the first puller's target line: its guid is the one the windows hang on (a summon's attack shows as `target <entry> -> player`)")]
    for sp in e["ispells"]:
        c += spell_checks(sp, ANC, "wire", "pm", inv, {11968: "IF1", 23113: "IF2", 17207: "IA2", 11428: "IE1", 23114: "IE2", 20005: "IW1", 19133: "IW2"}[sp[0]])
    if k == "air":
        c += [E("spell 12550 by %d" % inv, "wire", anchor=ANC, after="pm", plus=0, within=30, mn=0, mx=1000,
                quote="IA1 (recorded, not judged): Lightning Shield 12550 costs 5 mana and the invader has none, so the C++ never casts it (module defect 2); the lines are recorded"),
              E("spell 15576 by %d" % inv, "wire", anchor=ANC, after="pm", plus=0, within=30, mn=0, mx=1000, quote="IA2 (recorded): the Whirlwind's 15576 damage lines")]
    c += [E("%s hits you" % invn, "combat", any_=["%s crits you" % invn, "%s misses you" % invn], after="pm", before="fe", mn=1, quote="I8: the invader swings at One (the combat log; melee is not in the wire)"),
          E("ei deb n=", "lua", after="deb", before="debe", mn=1, quote="recorded: One's debuffs (Blast Wave, Chilled, Knockdown's stun) counted")]
    fight = Step("Fight", "Fight: the invader pulls One and casts its two element spells on the C++ timers, and swings", a, c, timeout=200)

    # ---- Kill
    a = read_var("kb", K, "the kill variable before the kill")
    a += [lua("trtKb = trtn(%d) return 'ei kb=' .. trtKb .. ' end'" % K, "the kill count before the kill is kept")]
    a += pick_acts(invn) + hop_to(invn, "kh", "the picked invader")
    a += [lua("trtKg = (UnitName('target') == %s and UnitHealth('target') > 0) trtKt = nil trtKf = nil return 'ei kg ok=' .. tostring(trtKg) .. ' end'" % q(invn), "an invader is picked, alive (else the kill is skipped)"),
          until("if not trtKg then return true end if (trtDie[%s] or 0) >= 1 then return true end "
                "if not trtpick(%s) then return false end if not trtSwing then AttackTarget() end "
                "if not trtKt then trtKt = GetTime() end if GetTime() - trtKt > 60 and not trtKf then trtKf = true SendChatMessage('.damage 99999', 'SAY') end return false" % (q(invn), q(invn)),
                every=1, mx=120, mk="d1", face=True,
                c="One swings until \"%s dies.\" (a real kill); FALLBACK, a GM act: after 60 s without a death `.damage 99999` on the selection, the count recorded (`fb=true`)" % invn),
          w(2.5)]
    a += lread("kd", "return 'ei kd dies=' .. (trtDie[%s] or 0) .. ' fb=' .. tostring(trtKf) .. ' end'" % q(invn), "the dies-lines of the invader and whether the fallback was used")
    a += read_var("ka", K, "the kill variable after the kill")
    a += lread("kc", "return 'ei kc ok=' .. (trtn(%d) == trtKb + 1 and 'yes' or 'no') .. ' end'" % K, "the count after the kill is the count before + 1")
    c = [E("ei kg ok=true", "lua", after="kb", before="kce", mn=1, premise=True, quote="an invader was picked alive; otherwise (no invader on a rows world today) the kill cannot be judged"),
         F("ei var %d=none end" % K, "lua", after="kb", before="kbe", premise=True, quote="the kill variable answered before the kill; otherwise I3 cannot be judged"),
         E("ei kd dies=1 ", "lua", after="kd", before="kde", mn=1, quote="I3: exactly one \"%s dies.\" line (count the \"dies\" lines)" % invn),
         E("ei kc ok=yes", "lua", after="kc", before="kce", mn=1, quote="I3, V1: `.variable %d` is one more than before the kill (the death counts while the rift event runs)" % K)]
    kill = Step("Kill", "Kill: one invader dies and the kill count rises by one", a, c, timeout=180)

    # ---- Threshold
    a = lread("th", "trtKt = nil trtKf = nil trtTh = (trtKb ~= nil and trtn(%d) == trtKb + 1) if trtTh then SendChatMessage('.variable %d 49', 'SAY') end return 'ei th set=' .. tostring(trtTh) .. ' end'" % (K, K),
              "FALLBACK, a GM act: only after one real count (the Kill's read was + 1) the kill variable is set to 49, so the next real kill is the 50th; on a world that did not count it is skipped", wait=1.5)
    a += pick_acts(invn) + hop_to(invn, "thh", "the picked invader")
    a += [until("if not trtTh then return true end if (trtDie[%s] or 0) >= 2 then return true end "
                "if not trtpick(%s) then return false end if not trtSwing then AttackTarget() end "
                "if not trtKt then trtKt = GetTime() end if GetTime() - trtKt > 120 and not trtKf then trtKf = true SendChatMessage('.damage 99999', 'SAY') end return false" % (q(invn), q(invn)),
                every=1, mx=180, mk="d2", face=True, c="One kills a second invader (a real kill, the 50th); FALLBACK `.damage 99999` after 120 s, the count recorded"),
          lua("trtTd = GetTime() return 'ei td'", "the 72 s window starts at the second death"),
          until("return not trtTh or GetTime() - trtTd >= 74", every=1, mx=90, c="72 s for the next tick of every rift (the 70 s refill and the stage bump)"), w(0.5)]
    a += lread("tn", "return 'ei tn dies=' .. (trtDie[%s] or 0) .. ' fb=' .. tostring(trtKf) .. ' end'" % q(invn), "the dies-lines of the invader")
    a += read_var("t1", S, "the stage after the bump") + read_var("t2", K, "the kill variable after the bump")
    c = [E("ei th set=true", "lua", after="th", before="the", mn=1, premise=True, quote="the Kill counted (+1), so the count was set to 49; otherwise the threshold cannot be judged (a world that does not count skips it)"),
         E("ei tn dies=2 ", "lua", after="tn", before="tne", mn=1, quote="R7: two \"%s dies.\" lines: the second is the 50th kill, a real one" % invn),
         E("seen %d" % inv, "wire", after="d2", within=72, mn=1, mx=e["nrifts"] * 2,
           quote="R4, R9: within 72 s of the 50th death a rift's tick (70 s) refills: at least one new %s (stage 2: min(2 + 2, 6) = 4 slots; a corpse still holds its slot, so no rift refills it); at most two per rift (the corpse part of R4 is a count bound, not a distance check)" % invn),
         var_is("t1", S, ["2"], "R7, V2: `.variable %d` reads 2 (the stage rose by one at the 50th kill)" % S),
         var_is("t2", K, ["0"], "R7, V2: `.variable %d` reads 0 (the kills restarted at the bump; \"Not found\" is not 0)" % K)]
    thr = Step("Threshold", "Threshold: the 50th kill raises the stage and resets the kills; the next tick refills the new slot", a, c, timeout=260)

    # ---- Restore
    a = list(GM_OFF)
    a += read_var("rk", K, "the kill variable before the Restore")
    a += [lua("if trtn(%d) > 0 then SendChatMessage('.variable %d 1', 'SAY') trtRf = true else trtRf = false end return 'ei rf=' .. tostring(trtRf) .. ' end'" % (K, S),
              "FALLBACK, a GM act: if the kills are not 0 the stage goes to 1 (the next line sets the kills)"), w(1.2),
          lua("if trtRf then SendChatMessage('.variable %d 50', 'SAY') end return 'ei rf2 ' .. tostring(trtRf)" % K, "FALLBACK, a GM act: the kills go to 50, so the next tick resets them (stage 2, kills 0) while the event runs"),
          until("if not trtRf then return true end if not trtRq then trtRq = GetTime() trtV[%d] = nil SendChatMessage('.variable %d', 'SAY') return false end "
                "if GetTime() - trtRq < 2 then return false end trtRq = nil local v = trtV[%d] if v == nil or v <= 0 then return true end return false" % (K, K, K),
                every=2, mx=36, c="the tick resets the kills to 0 (read every 4 s), at most 72 s")]
    a += pick_acts(invn)
    a += [lua("trtI6 = (UnitName('target') == %s and UnitHealth('target') > 0 and CheckInteractDistance('target', 4) ~= nil) return 'ei i6 pre=' .. tostring(trtI6) .. ' end'" % q(invn),
              "a living invader within 30 yd is the selection before the stop (its removal would clear the client's target; one this near does not walk out of sight in 4 s)")]
    a += [mark("x"), say(".event stop %d" % ev, "FALLBACK, a GM act: the event stops (the card started it)"), w(3.6), mark("xe")]
    a += lread("i6", "return 'ei i6 kept=' .. tostring(trtI6 and UnitName('target') == %s) .. ' end'" % q(invn), "the invader selected before the stop is still there (alive or a corpse)", wait=0.5)
    a += [say(".variable %d 1" % S, "FALLBACK, a GM act: the stage back to 1 (the rows stay, the value is the first)"), w(1.5)]
    a += read_var("r1", K, "the kill variable before the leftover's death") + [lua("trtKb = trtn(%d) return 'ei r1 kb=' .. trtKb .. ' end'" % K)]
    a += pick_acts(invn)
    a += [mark("ix"), lua("if UnitName('target') == %s and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'ei die=sent' end return 'ei die=none'" % q(invn),
                          "FALLBACK, a GM act: `.die` on one leftover invader, sent only while the living invader is the selection"), w(2.5)]
    a += read_var("r2", K, "the kill variable after the leftover's death")
    a += lread("ik", "return 'ei ik same=' .. (trtn(%d) == trtKb and 'yes' or 'no') .. ' end'" % K, "the count after the leftover's death is the count before") + [mark("ixe")]
    a += [lua("trtDm = 0 trtDl = nil trtDn = 0 return 'ei del armed'"),
          until("if trtDl and GetTime() - trtDl < 0.7 then return false end "
                "if UnitName('target') == %s then SendChatMessage('.npc delete', 'SAY') trtDl = GetTime() trtDn = trtDn + 1 trtDm = 0 ClearTarget() return false end "
                "trtDm = trtDm + 1 TargetByName(%s, true) if trtDm >= 4 then return true end return false" % (q(invn), q(invn)), every=1, mx=170,
                c="FALLBACK, a GM act: `.npc delete` on every invader and corpse of the card, picked by exact name (the delete is sent only while an invader is the selection), at most 170 s"),
          lua("return 'ei del n=' .. trtDn .. ' end'")]
    a += read_var("f1", S, "the stage at the end") + read_var("f2", K, "the kill variable at the end")
    a += unaura_all() + gps_probe("rpe")
    c = [E("go- %d" % e["rift"], "wire", after="x", within=3, mn=1, quote="R1, G2: the rift %d is gone within 3 s of `.event stop %d`" % (e["rift"], ev)),
         E("ei i6 kept=true", "lua", after="i6", before="i6e", mn=1, when=["ei i6 pre=true"], when_log="lua",
           quote="I6: an invader is not removed by `.event stop` (the C++ keeps no list of its summons and unspawns only the event's own rows; a summon outlives its event): the invader selected within 30 yd before the stop is still the client's target 4 s after it (guarded on that selection; a `gone` wire line is not read, since an invader at the edge of sight, 250 yd here, leaves it by walking)"),
         E("ei ik same=yes", "lua", after="ix", before="ixe", mn=1, when=["ei die=sent"], when_log="lua",
           quote="I4: the leftover's death after the stop is not counted: `.variable %d` is what it was (guarded on the `.die` having been sent)" % K),
         var_is("f1", S, ["1"], "V5: `.variable %d` reads \"value is 1\" (the Restore leaves the stage row at 1)" % S),
         var_is("f2", K, ["0", "-1"], "V5: `.variable %d` reads 0 or \"Not found\" (the Restore leaves the kills row at 0)" % K)]
    rest = Step("Restore", "Restore: the event stops, the rift goes, the invaders are removed, the variables are back at stage 1 and kills 0", a, c, timeout=480)
    return [setup_step(e, False), start, fight, kill, thr, rest]


def boss_card(k):
    e = EL[k]
    B, BN, G, GN, bev, S, K = e["boss"], e["bossn"], e["inv"], e["invn"], e["bev"], e["stage"], e["kills"]
    ATT = "attack start by %d on player [" % B
    item, itemn = e["loot"]
    # ---- Spawn
    a = [lua("trtSp = GetTime() return 'ei sp stamp'", "the clock of the spawn text: the `.event start` send"), mark("sm"),
         say(".event start %d" % bev, "FALLBACK, a GM act: the boss event starts by hand (G2)"), w(3.6)]
    a += lread("ys", "return trty('ys', 'sp', trtSp, -0.5, 3.5)", "the spawn text heard in -0.5..3.5 s of the start", wait=0.5)
    a += [lua("ClearTarget() return 'ei sc clear'", "no selection, so the next `.respawn` takes every dead creature in sight"), w(1),
          say(".respawn", "FALLBACK, setup: a guard or boss an earlier aborted run left dead keeps a saved respawn (7 days) and spawns dead with the event; "
              "`.respawn` with no selection brings every dead creature in sight back, so the Guards step meets living guards only"), w(2)]
    kind = e["sp_kind"]
    c = [E("event started %d" % bev, "chat", after="sm", within=10, mn=1, premise=True, quote="G2: `.event start %d` answers `event started %d`; a refusal and the Spawn cannot be judged" % (bev, bev)),
         E("seen %d" % B, "wire", after="sm", within=10, mn=1, quote="BF1, G2: %s is seen within 10 s of `.event start %d`" % (BN, bev)),
         E("seen %d" % G, "wire", after="sm", within=10, mn=e["guards"], quote="BF1: %d %s are seen within 10 s (the guards of the boss event)" % (e["guards"], GN))]
    if kind == "y":
        c.append(E("ei ys sp y=1 s=0 e=0 end", "lua", after="ys", before="yse", mn=1, quote="BF1: the spawn text %s as a yell, once, in 0-3 s (benilla, unverified)" % e["sp_text"]))
    else:
        c.append(E("ei ys sp ", "lua", after="ys", before="yse", mn=1, quote="BA1 (recorded, not judged): the spawn emote %s (an emote's range is short; benilla, unverified); the counts are in the line" % e["sp_text"]))
    spawn = Step("Spawn", "Spawn: the event starts, the boss and its guards appear, the boss's text is heard", a, c, timeout=100)

    # ---- Guards
    a = name_pick(GN, 24)
    a += aiinfo_read("the first guard")
    a += read_var("gk0", K, "the kill variable before the guards die") + [lua("trtKb = trtn(%d) return 'ei gk kb=' .. trtKb .. ' end'" % K)]
    NG = e["guards"]
    done = "(trtDie[%s] or 0) >= %d" % (q(GN), NG)
    for i in range(NG + 2):
        n = i + 1
        a += [lua("trtGs = 'pick' trtG0 = GetTime() trtGq = nil trtGd = nil trtDs = false return 'ei gb%d armed'" % n),
              until("if " + done + " then return true end "
                    "if trtGs == 'pick' then if UnitName('target') ~= %(b)s then TargetByName(%(b)s, true) return false end "
                    "trtGX = nil trtGs = 'gps' trtGq = GetTime() SendChatMessage('.gps', 'SAY') return false end "
                    "if trtGs == 'gps' then if not (trtGX and trtGH) then if GetTime() - trtGq > 5 then trtGs = 'pick' end return false end "
                    "trtGd = trtcd(trtGX, trtGY) if trtGd >= 32 or GetTime() - trtG0 > 60 then return true end trtGs = 'wait' trtGq = GetTime() return false end "
                    "if GetTime() - trtGq >= 3 then trtGs = 'pick' end return false" % {"b": q(BN)}, every=0.5, mx=140,
                    c="the boss picked by name (it is alive and alone of its name), then `.gps` on it a frame later, every 3 s, until it stands 32 yd or more from every guard corpse "
                      "the card made (none for the first guard), at most 60 s: its guards walk in its formation within 16 yd of it, so from its spot the nearest guard of the name is a living one"),
              lua("if " + done + " then return 'ei gb%d skip end' end "
                  "if UnitName('target') == %s and trtGX then SendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', trtGX, trtGY, trtGH or trtGZ), 'SAY') "
                  "return 'ei gb%d hop=sent d=' .. string.format('%%.0f', trtGd or -1) .. ' end' end return 'ei gb%d hop=none end'" % (n, q(BN), n, n),
                  "FALLBACK, setup: One (a GM) hops onto the boss's spot; `d=` records its distance from the nearest guard corpse"), w(2)]
        a += name_pick(GN, 8)
        a += hop_to(GN, "gh%d" % n, "guard %d (One is a GM), so its death is in the combat log's range" % n)
        a += [lua("trtDs = false if " + done + " then return 'ei die=skip' end "
                  "if UnitName('target') == %s and UnitHealth('target') > 0 then trtDs = true trtC0 = { trtGX, trtGY, trtGH or trtGZ } SendChatMessage('.die', 'SAY') return 'ei die=sent' end return 'ei die=none'" % q(GN),
                  "FALLBACK, a GM act: `.die` on a living guard, sent only while one is the selection (the guards are not the subject: the shortest legal way to the boss alone); "
                  "the pass is one of the guard count plus two spares, and a pass after every guard's \"dies.\" line does nothing"), w(1.5),
              lua("trtGX = nil if trtDs then SendChatMessage('.gps', 'SAY') return 'ei gc%d gps' end return 'ei gc%d none'" % (n, n),
                  "FALLBACK, a GM read: the place of the guard's corpse; `.gps` reads the server's selection, still the guard the `.die` was sent on, "
                  "although the client drops its own selection at the death (i1-20261121-180712: the read gated on the client's selection kept no corpse)"),
              until("return (trtGX ~= nil and trtGH ~= nil) or not trtDs", every=0.25, mx=20, c="the `.gps` reply with its floor line, up to 5 s"),
              lua("if trtDs then table.insert(trtCx, trtGX and { trtGX, trtGY, trtGH or trtGZ } or trtC0) end return 'ei gc%d n=' .. table.getn(trtCx) .. ' end'" % n,
                  "the corpse's place is kept (the guard's spot at the hop when no `.gps` reply came): the next pick waits until the boss has walked away from it, and the Restore respawns it there")]
    a += lread("gd", "return 'ei gd dies=' .. (trtDie[%s] or 0) .. ' end'" % q(GN), "the dies-lines of the guards")
    a += read_var("gk1", K, "the kill variable after the guards died")
    a += lread("gi", "return 'ei gi same=' .. (trtn(%d) == trtKb and 'yes' or 'no') .. ' end'" % K, "the count after the guards' deaths is the count before")
    c = aiinfo_checks(CLS_INV, GN, "AggressorAI or the EventAI classes (the guards are rows creatures)")
    c += [E("ei gd dies=%d end" % e["guards"], "lua", after="gd", before="gde", mn=1, quote="I9: %d \"%s dies.\" lines (the guards)" % (e["guards"], GN)),
          E("ei gi same=yes", "lua", after="gi", before="gie", mn=1, quote="I4: the guards died while the rift event %d is off: `.variable %d` is unchanged" % (e["ev"], K))]
    guards = Step("Guards", "Guards: the guards are killed, none of their deaths is counted", a, c, timeout=60 + 95 * (NG + 2))

    # ---- Fight
    worst, ahead, last, hold = boss_worst(e)
    a = name_pick(BN, 16) + hop_to(BN, "bh", "the boss (it walks its path; One is still a GM, so it does not take him up)")
    a += [lua("trtArmN = 'p' trtSwing = nil return 'ei p armed'", "armed: the pull's clock is set in the client when One's combat begins (PLAYER_REGEN_DISABLED)"),
          mark("pm", "the wait below counts from here: the `.gm off` right after it lets the boss take One up")]
    a += GM_OFF
    a += [until("if UnitName('target') ~= %s or UnitHealth('target') <= 0 then TargetByName(%s, true) return false end return true" % (q(BN), q(BN)), every=0.5, mx=16, c="the boss is picked by name"),
         w(0.5), say(".damage 1", "FALLBACK, a GM act on the selected boss: the pull. The boss runs its path faster than a player runs (about 8 yd/s) and takes no player up on it: "
                     "no boss card on i1 or i3 saw its `attack start` in 60 s of a melee hold (i1-20261121-180712, i3-20261121-161243); one point of damage turns it on One"),
         w(0.5), A({"melee": True}, "One holds melee on the boss: it comes to him after the pull, the hold keeps him in reach and facing; no swing in this step"),
         wait_for("wire", ATT, 60, after="pm", c="the boss attacks One, at most 60 s; both modes produce it (the boss is rows on both)"),
         lua("trtArmN = nil if trtClk.p then return 'ei p client' end return 'ei p none'", "the clock was set by the client at the pull"),
         hold_until("trtClk.p", hold, mx_extra=10, c="p+%d: the pull's clock starts at the `.damage`, before the boss's attack line (it runs back to One), so the last repeat window, %g s after that line, ends before it" % (hold, last))]
    a += [mark("fe")]
    c = [E("ei p client", "lua", after="pm", before="fe", mn=1, premise=True, quote="the pull's clock is the client's; otherwise the windows are not hung on the pull")]
    for sp in e["bspells"]:
        c += spell_checks(sp, ATT, "wire", "pm", B, {9574: "BF2", 15285: "BF3", 23106: "BA2", 23103: "BA3", 23105: "BA4", 23104: "BA5", 22746: "BW2", 14907: "BW3", 23102: "BW4",
                                                       10987: "BW5", 6524: "BE2", 23392: "BE3", 5568: "BE4"}[sp[0]], worst.get(sp[0]), ahead[sp[0]])
    fight = Step("Fight", "Fight: the boss attacks One and casts its timed spells", a, c, timeout=160)

    # ---- Death
    # The boss leashes when the fight drifts too far from where it began (Creature.cpp: the leash range from the combat start; Tempestria's
    # Geyser knocks One about 8 yd every 10-14 s and she follows, i1-20261121-211043: reset about 100 yd out, 110 s into this step). The melee
    # hold walks One after her when she runs home, and the fallback waits until she is within 28 yd: a kill far off drops the "dies." line (out
    # of the combat log's range) and leaves the corpse out of the Loot's reach. A send on her while she evades does nothing (she is immune on the
    # way home), so it is tried every 6 s: she runs her path again at home, a little faster than One runs, and the next send lands before she is out of reach.
    a = [lua("trtKt = nil trtKf = nil trtKn = 0 trtKh = 0 return 'ei death armed'"),
         A({"melee": True}, "One holds melee on the boss as a player does: after each knockback he walks back in, and when the boss leashes and runs home he follows it there"),
         until("if (trtDie[%s] or 0) >= 1 then return true end if UnitName('target') ~= %s or UnitHealth('target') <= 0 then TargetByName(%s, true) return false end "
               "if not trtSwing then AttackTarget() end if not trtKt then trtKt = GetTime() end "
               "if GetTime() - trtKt > 150 and (not trtKf or GetTime() - trtKf > 6) then "
               "if CheckInteractDistance('target', 4) then trtKf = GetTime() trtKn = trtKn + 1 SendChatMessage('.damage 100000', 'SAY') else trtKh = trtKh + 1 end end return false" % (q(BN), q(BN), q(BN)),
               every=1, mx=330, mk="d", c="One swings until \"%s dies.\"; FALLBACK, a GM act: from 150 s on `.damage 100000` every 6 s on the selection, sent only while the boss is "
                                        "within 28 yd (after a leash One follows it home first), the count recorded (`fb=`), the held seconds too (`fh=`)" % BN),
         w(3)]
    a += lread("dt", "return trty('dt', 'dth', trtDT, -0.5, 2.5)", "the death text heard in -0.5..2.5 s of the dies-line", wait=0.5)
    a += lread("dd", "return 'ei dd dies=' .. (trtDie[%s] or 0) .. ' fb=' .. trtKn .. ' fh=' .. trtKh .. ' end'" % q(BN), "the dies-lines of the boss, the fallback count and the seconds it was held")
    a += read_var("st", S, "the stage variable after the death")
    dk = e["dth_kind"]
    c = [E("ei dd dies=1 ", "lua", after="dd", before="dde", mn=1, quote="%s: exactly one \"%s dies.\" line (the boss's death by One's swings; `fb=` records whether the fallback helped)" % (BOSS_ID[k][0], BN)),
         E("ei dt dth y=1 s=0 e=0 end" if dk == "y" else "ei dt dth y=0 s=0 e=1 end", "lua", after="dt", before="dte", mn=1,
           quote="%s: the death text %s as a %s, once, in 0-2.5 s of the dies-line (benilla, unverified)" % (BOSS_ID[k][0], e["dth_text"], "yell" if dk == "y" else "emote")),
         var_is("st", S, ["6"], "%s, V2: `.variable %d` reads 6 (the boss's death sets the stage, saved)" % (BOSS_ID[k][0], S))]
    death = Step("Death", "Death: the boss dies to One's swings, its text is heard, the stage reads 6", a, c, timeout=420)

    # ---- Loot
    a = lread("b0", BAG_COUNT + "trtB0 = trtcount(%d) return 'ei b0=' .. trtB0 .. ' end'" % item, "%s in the bag before the loot" % itemn)
    a += [lua(AUTO_LOOT % ("1", "on"), "auto loot on: the click takes the loot"), w(0.5), lua("TargetByName(%s, true) return 'ei lt pick'" % q(BN)), w(1),
          A({"click": BN}, "One clicks the corpse as a player does (the click walks him to it)"), w(2.5), lua("return trtloot()", "every item of the window is taken"), w(1.5),
          lua("CloseLoot() return 'ei lt closed'"), lua(AUTO_LOOT % ("0", "off"), "auto loot back off"), w(1)]
    a += lread("b1", BAG_COUNT + "return 'ei b1 ok=' .. (trtcount(%d) == (trtB0 or -5) + 1 and 'yes' or 'no') .. ' end'" % item, "%s in the bag after the loot is one more" % itemn)
    c = [E("ei b0=", "lua", after="b0", before="b0e", mn=1, premise=True, quote="the bag was counted before the loot"),
         E("ei b1 ok=yes", "lua", after="b1", before="b1e", mn=1, quote="%s: One loots %s (%d, 100 %%) from the corpse: the bag holds one more" % (BOSS_ID[k][1], itemn, item))]
    loot = Step("Loot", "Loot: One loots the boss's corpse and the bag holds %s" % itemn, a, c, timeout=100)

    # ---- Restore
    st = e["bstand"]
    a = [say(".gm on", "FALLBACK: One is a GM for the Restore: the respawned boss and guards do not take him up"), w(1),
         lua("TargetByName(%s, true) return 'ei rb pick'" % q(BN)), w(1),
         lua("trtGX = nil trtBc = nil if UnitName('target') == %s and UnitHealth('target') <= 0 then SendChatMessage('.gps', 'SAY') return 'ei rb gps' end return 'ei rb none'" % q(BN),
             "FALLBACK, a GM read: the place of the boss's corpse (`.gps` reads the selection, the dead boss One looted); the boss is respawned last, right before the stop"),
         until("return trtGX ~= nil and trtGH ~= nil", every=0.25, mx=20, c="the `.gps` reply with its floor line, up to 5 s"),
         lua("if trtGX then trtBc = { trtGX, trtGY, trtGH or trtGZ } end return 'ei rb kept=' .. (trtBc and 'yes' or 'no') .. ' end'", "the corpse's place is kept for the boss's respawn")]
    for i in range(e["guards"]):
        n = i + 1
        a += [lua("local p = trtCx[%d] if p then SendChatMessage(string.format('.go xyz %%.1f %%.1f %%.1f', p[1], p[2], p[3]), 'SAY') return 'ei rx%d hop=sent' end return 'ei rx%d hop=none'" % (n, n, n),
                  "FALLBACK, setup: One hops to the corpse of guard %d kept by the Guards step (the guards died along the boss's path, maybe out of sight of the stand)" % n), w(3),
              lua("ClearTarget() return 'ei rx%d clear'" % n, "no selection, so the next `.respawn` takes every dead creature in sight"), w(1),
              lua("if trtCx[%d] then SendChatMessage('.respawn', 'SAY') return 'ei rx%d respawn=sent' end return 'ei rx%d respawn=none'" % (n, n, n),
                  "FALLBACK, a GM act: `.respawn` with no selection respawns every dead creature within sight, the guard's corpse too (its saved respawn of 7 days is cleared)"), w(2)]
    a += [say(FLOOR.go(1, st[0], st[1], st[2], "the boss stand, %s" % st[3]), "FALLBACK: back to the stand: the respawned guards stand at their spawns near it, in sight from here"), w(8),
         lua("ClearTarget() return 'ei rc clear'", "no selection, so the next `.respawn` takes every dead creature in sight"), w(1),
         say(".respawn", "FALLBACK, a GM act, a net: `.respawn` with no selection respawns every dead creature within sight of the stand, a guard whose corpse decayed too (its saved respawn is cleared); with a selection left it acts on that unit only"), w(3),
         lua("trtRm = 0 trtRl = nil trtRn = 0 return 'ei rg armed'"),
         until("if trtRl and GetTime() - trtRl < 1.2 then return false end "
               "if UnitName('target') == %s and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') trtRl = GetTime() trtRn = trtRn + 1 trtRm = 0 ClearTarget() return false end "
               "trtRm = trtRm + 1 TargetByName(%s, true) if trtRm >= 5 then return true end return false" % (q(GN), q(GN)), every=1, mx=40,
               c="FALLBACK, a GM act, the second net: `.respawn` on every guard corpse still picked by name (sent only while a dead guard is the selection), so the saved respawns (7 days) are cleared; at most 40 s")]
    a += [lua("return 'ei rg n=' .. trtRn .. ' end'", "how many guard corpses the second net respawned (0 when the unselected `.respawn` took them all)")]
    a += [lua("local p = trtBc if p then SendChatMessage(string.format('.go xyz %.1f %.1f %.1f', p[1], p[2], p[3]), 'SAY') return 'ei rb hop=sent' end return 'ei rb hop=none'",
              "FALLBACK, setup: One hops back to the boss's corpse, kept at the start of the step"), w(3),
          lua("TargetByName(%s, true) return 'ei rb pick2'" % q(BN)), w(1),
          lua("if UnitName('target') == %s and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'ei rs=sent' end return 'ei rs=none'" % q(BN),
              "FALLBACK, a GM act: `.respawn` on the boss's corpse (its saved respawn cleared), sent only while the dead boss is the selection (an unselected `.respawn` above may have taken it); the boss comes back at its spawn"), w(2)]
    a += name_pick(BN, 16) + hop_to(BN, "rh", "the living boss: it runs its path with its guards in formation (within 16 yd of it) and is 250 yd from the stand half a minute after a respawn, "
                                    "where the client gets no `gone` for a unit at the edge of sight (i1-20261121-185938: the boss and two guards never gone; i1-20261121-191642: a guard gone before the stop); "
                                    "an unselected `.respawn` above may have brought the boss back already")
    a += [w(1)]
    a += [mark("x"),
          say(".event stop %d" % bev, "FALLBACK, a GM act: the boss event stops (the card started it)"), w(3.6), mark("xe"),
          say(FLOOR.go(1, st[0], st[1], st[2], "the boss stand, %s" % st[3]), "FALLBACK: back to the stand, where the run ends"), w(2)]
    a += [say(".variable %d 1" % S, "FALLBACK, a GM act: the stage back to 1"), w(1.5)] + read_var("f1", S, "the stage at the end")
    a += [SELF, w(0.5), lua(BAG_COUNT + "local n = trtcount(%d) - (trtB0 or 0) if trtB0 and n > 0 then SendChatMessage('.additem %d -' .. n, 'SAY') end return 'ei drop n=' .. n .. ' end'" % (item, item),
                            "FALLBACK, a GM act: the item the loot added goes (`.additem` takes the selection, One)"), w(1.5)]
    a += unaura_all() + gps_probe("rpe") + GM_OFF
    c = [E("gone %d" % B, "wire", after="x", within=3, mn=1, quote="G2: %s is gone within 3 s of `.event stop %d` (the respawned boss, in sight: One hopped onto its spot a second before)" % (BN, bev)),
         E("gone %d" % G, "wire", after="x", within=3, mn=e["guards"],
           quote="G2: the %d guards are gone within 3 s of the stop (the event's creatures leave the map; the respawned guards walk in the boss's formation within 16 yd of it, in sight of One on the boss's spot)" % e["guards"]),
         var_is("f1", S, ["1"], "V5: `.variable %d` reads \"value is 1\" (the Restore leaves the stage row at 1)" % S)]
    rest = Step("Restore", "Restore: the boss is respawned and the event stops, the stage is back at 1, the looted item goes", a, c, timeout=260)
    return [setup_step(e, True), spawn, guards, fight, death, loot, rest]


BOSS_ID = {"fire": ("BF4", "BF5"), "air": ("BA6", "BA7"), "earth": ("BE5", "BE6"), "water": ("BW6", "BW7")}


CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, trash, element, boss, covers):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.header, self.expect_fail = setup_why, header, expect_fail
        self.trash, self.trash_why = trash
        self.element, self.boss, self.covers = element, boss, covers
        self.timeout = timeout_of(est)


HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-event-elemental-invasions loaded: the rift and invader scripts) and on a rows world (rows run: i3 / w1, the module not loaded). "
    "The world picks the mode; the card neither cleans nor switches it, and the AI read (`mark(\"ai\")`) records the invader's class as the world proof (W2). "
    "`depends` holds the module, the rows update of the rows package (R1, `ei-rows`, ids 5502601-5502699, update 20261118850000: the rifts' triggers and the invaders' EventAI, which the boss cards' guards run too on a rows world), its delta 20261118960000 and the harness crate. "
    "Quote keys: R / I / IF / IA / IE / IW / BF / BA / BE / BW / G / V / W = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; R1 = the rows package. "
    "Setup is the shortest legal way to the subject: god mode, one hop to the stand with One no GM, the premises, then `.gm on` until the fight (so no invader, guard or boss takes him up while the event starts); the fight begins at its own `.gm off`. "
    "The client's texts, the emote and the `.variable` replies are benilla's and unverified until a first run records them: every text is a tolerant substring read by a recorder on the chat events "
    "(a yell, a say and an emote are counted apart); the `.event` replies are the core's strings (587, 588, 1130, 1131) and the `.variable` replies are `Variable N value is M` and `Not found variable N`. "
    "A read of an absence comes with One not a GM (under `.gm on` the server sends unspawned objects): the Setup's. The Start's and the Spawn's reads are of new spawns, which a player is sent as well, made under `.gm on`; the Restore's despawn reads are of the event's own creatures. "
    "Every window hangs on a mark set inside its own step or on the first attack line of the fight (`anchor_on`); no `wait_for` waits on a line one mode may never produce (none hangs on an invader's line); the only `wait_for` is the boss's `attack start`, which both modes produce. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")


def header_for(e, boss):
    k = e["folder"]
    ev, bev = e["ev"], e["bev"]
    mine = bev if boss else ev
    other = "ei-%s" % {"Fire": "charr", "Air": "windreaver", "Earth": "avalanchion", "Water": "tempestria"}[k] if not boss else "ei-%s-rift" % k.lower()
    sv = "%d and %d" % (e["stage"], e["kills"]) if not boss else "%d (and, read only, %d)" % (e["stage"], e["kills"])
    h = [
        "Lead faction: One (neutral content: faction 91 is hostile to both factions)",
        "THE EVENT IN THE LAB: this card ALONE ON ITS WORLD for its own global state: game_event %d and the variables %s (the element's stage and kill rows), the units the event spawns (%s) and, for the "
        "run's length, nothing else of the world; NOT WITH %s (the rift card and the boss card of one element share the stage variable %d); cards of different elements share nothing and may run side by side. "
        "The event's own game_event window cannot start or stop it during the run (G1): `.event start %d` is by hand, the event's time rows do not apply (event 13 stays disabled, so nothing else starts or stops it; no card here reads the hourly timer). "
        "A summon outlives `.event stop` (I6): the Restore removes what the card made itself."
        % (mine, sv, "the rift %d and the invaders %d" % (e["rift"], e["inv"]) if not boss else "%s %d and %d guards %d" % (e["bossn"], e["boss"], e["guards"], e["inv"]), other, e["stage"], mine),
    ]
    if not boss:
        h += [
            "WHAT THE RESTORE UNDOES: if the kills are not 0 it sets the stage to 1 and the kills to 50, so the next 70 s tick of a loaded rift resets them (stage 2, kills 0) while the event still runs, waits up to 72 s, then stops the event "
            "(the rift is gone), sets the stage to 1 (`.variable %d 1`), reads that the living invader selected within 30 yd before the stop is still there (I6), kills one leftover invader by `.die` to prove that a death after the stop is not counted (I4), `.npc delete`s every invader and corpse of the card by exact name, "
            "reads the variables (stage 1, kills 0 or not found), takes the auras off One. What stays: the stage row at 1 and the kills row at 0 (the rows exist after a run; the Setup accepts \"Not found\" or 1 / 0, so the next run starts clean), One's place at the stand. "
            "A GM cannot set a variable to 0, which is why the kills are brought to 0 by the module's own bump, not set. If no rift is loaded the kills stay at 50 and the last read says so (a red V5, honest)."
            % e["stage"],
            "THE FIGHT: the lead keeps god mode and holds melee on the nearest invader (no swing for 36 s, so the invader's timers are read from the pull). Each window hangs on the first puller's target line (`target %d -> player [`, an invader's attack shows as that line; "
            "the first after the step's `.gm off` is the pull) and is the C++ range of SHEET 1.5, plus nothing (the first windows of the SHEET already hold one rows tick and 0.5 s of slack); the repeats are counts at the cumulative upper edge over all the invaders in sight "
            "(more than one rift's invaders can join: the stand is within 30-60 yd of other rifts of the element, so the counts are lower bounds, and the per-unit view is not judged). "
            "Whirlwind, Blast Wave and Chilled and Knockdown fire only with the victim in range (10, 8 and 5 yd) and re-arm on a success: the melee hold keeps One in range." % e["inv"],
            "KNOWN FAILS: none expected on either mode. (1) R1 (the rows package `ei-rows`, ids 5502601-5502699, update 20261118850000) is applied on i3 and w1: the rows carry the rift's spawn of its trigger, the invaders' EventAI, the kill count and the stage, "
            "so the `expect_fail` on i3 and w1 for Start, Fight, Kill and Threshold is lifted; a rows run green on every step closes the card side of R1. "
            "(2) EI-RANDPOINT, a bridge (a core request still open, not accepted): the C++ summons an invader at the rift and gives it a random walkable home more than 15 yd away (D5), where an evade walks it; "
            "the rows keep the home at the rift. No clause judges the home (R3 judges the creation at the rift and the 30 yd wander), so no step stays red for it. "
            "(3) The rows package's other core requests (the corpse delay on a realm whose decay is not 300 s, a stored stage of 0) are not met by a clause: the lab's decay is the default and no card writes stage 0. "
            "(4) Module defects are notes: the card judges the C++ as it is (the hourly bump per rift raises the stage N steps for N rifts, item 1; Lightning Shield's mana, item 2).",
            "SHEET POINTS NOT FOLLOWED: (1) the stand is a literal `.go xyz` on the floor of the server (a hop to a ring point found by the generator is the SHEET's wording; the point here is the best one of the ring found by hand, see `trash_why`); "
            "(2) One is a GM (`.gm on`) from the end of the Setup to the Fight's `.gm off`, which the SHEET does not say: the invaders are created at the rift 30 yd from the stand and wander 30 yd, so without it they would pull One in the Start and start their timers before the Fight; "
            "the Setup's absence read is made with One no GM; "
            "(3) R3 is read once, from the nearest invader a few seconds after its creation, and judged as within 32 yd of the nearest rift: the C++ summons at the rift and wanders 30 yd from it (the SHEET's \"more than 15 yd\" is the home point, `SetHomePosition`, not the spawn); the distance is recorded; "
            "(4) the corpse part of R4 is a count bound (at most two new invaders per rift in the 72 s window), not a distance check; (5) the per-unit and per-caster counts of the spell windows are not judged (the hit line and the self-pulse give two lines for one cast; joiners add casts), only totals over all the invaders; "
            "(6) the Restore sets the stage to 1 after the stop, not before, and sends no `.god off` (the lint allows it only for a card about One's death; god mode stays, as in every card); (7) the hourly bump (R8) is a note: an hour of C++ time with no lab knob; (8) Lightning Shield (IA1) is recorded only. "
            "(9) the invaders out of One's sight (the other rifts' summons and the bump's new slots) are left to their own 2 h despawn or their grid's unload: `.npc delete` reaches only what the client holds; they hold no counter and a rerun's new rifts fill new slots; "
            "(10) I6 is read as one living invader, selected within 30 yd before the stop, still being the client's target 4 s after it, not as the absence of a `gone` wire line (an invader at the edge of sight, 250 yd here, leaves it by walking). "
            "Not played (SHEET section 3): R5, R6, R8, R10-R13, I2, I5, I7, I9, I10 (reading only, or an hour of time). About 7 min.",
        ]
    else:
        h += [
            "WHAT THE RESTORE UNDOES: One is a GM again; the place of the boss's corpse is read (`.gps` on the selected dead boss); One hops to each guard corpse the Guards step kept (the guards die along the boss's path), clears his selection and says `.respawn` with none there, "
            "which respawns every dead creature in sight (the guard's saved respawn of 7 days is cleared); then he hops back to the stand and says `.respawn` with none again, a net for a guard whose corpse decayed (300 s after its death); each guard corpse still picked by name is respawned as a second net (TargetByName takes the nearest, dead or alive, so the count is recorded); One hops back to the boss's corpse and respawns it if it is still dead (`.respawn` on the selected dead boss, its saved respawn cleared; it comes back at its spawn), then hops onto the living boss's spot (a respawned boss runs its path with its guards, 250 yd from the stand within half a minute, and a unit at the edge of sight sends no `gone`); the event stops (`.event stop %d`: the boss and the guards are gone), the stage is set to 1 (`.variable %d 1`) and read, the looted item is taken out again (`.additem` of the difference to the bag count of the Loot step), "
            "the auras go, and One is no GM. What stays: the stage row at 1 (and the kill row untouched), One's place at the stand (he hops back after the stop). "
            "That no guard keeps a saved respawn (7 days) is the open check SHEET 6.4 after a run: the unselected `.respawn` needs the client's ClearTarget to reach the server."
            % (bev, e["stage"]),
            "THE FIGHT: the lead keeps god mode, the boss is picked by name and pulled by `.damage 1` (FALLBACK: it runs its path faster than a player and takes no player up on it), and One holds melee on it without swinging for %d s from the pull. Each window hangs on the boss's own `attack start by %d on player [` line (the C++ is not involved: the boss is rows on both modes) "
            "and is the latest a legal run of the whole spell list allows (CreatureAI.cpp:187-286): the list is checked at once in combat and then every 1.2 s of update time (at most 1.35 s apart), each check casts only the first ready spell in the list's order and none while a cast bar runs, "
            "and a ready spell waits with its timer stopped; so a spell's first cast and each repeat count are bounded by a search over every draw of every timer of the list, each timer worth ceil(t / 1.35) to ceil(t / 1.2) checks, "
            "a cast at check k hit by %g + 1.35 k s plus its bar (spell_template's castingTimeIndex through SpellCastTimes.dbc: Flame Buffet 2.2 s, Chain Lightning, Enveloping Winds and Boulder 2 s, Frostbolt 1 s, the rest instant) plus %g s to the hit line (the last window of this card %g s); "
            "no cast before the init min less 1.2 s (the list's first check in combat takes a full 1.2 s off every timer) less 0.3 s; Boulder (5-30 yd) is recorded, not judged: One in melee is too close for it. The Death step swings until \"%s dies.\"; FALLBACK `.damage 100000` from 150 s on, every 6 s, sent only while the boss is within 28 yd (One holds melee, so after a leash he follows it home), the count recorded. "
            "The text clauses are `benilla, unverified`; the Windreaver's emotes are read as emotes, the other bosses' texts as yells." % (boss_worst(e)[3], e["boss"], FIRST_CHECK, HIT_LAG, boss_worst(e)[2], e["bossn"]),
            "KNOWN FAILS: none expected on either mode: the bosses, their guards, the texts and the death are rows on both modes (D9), nothing in this card depends on the module; no `expect_fail`. A step that falls to cannot judge by a failed premise needs none. "
            "The guards' `.npc aiinfo` records the mode (W2). Module defects are notes; this card meets none.",
            "SHEET POINTS NOT FOLLOWED: (1) One is a GM (`.gm on`) from the end of the Setup to the Fight's `.gm off`, so the guards, which wander up to 10-15 yd and pull from 23 yd, and the boss on its path do not take him up in the Spawn and Guards steps; the Setup's absence read is made with One no GM; "
            "(2) the cast bars are read from the spell rows (the SHEET's \"longest cast time in the list\"); "
            "(3) the guards are picked by name with a health check from the boss's own spot, in one pass per guard plus two spares (a pass after the last guard's death does nothing): TargetByName takes the nearest of the name, dead or alive, so before each pick One (a GM) waits until the boss, whose guards walk in its formation within 16 yd, "
            "stands 32 yd or more from every guard corpse the card made (`.gps` on the boss every 3 s, at most 60 s, the distance recorded as `d=`) and hops onto its spot; each corpse's place is kept for the Restore; "
            "the Spawn step says `.respawn` with no selection, so a guard an earlier aborted run left dead (a saved respawn of 7 days) is alive again; (4) the Death is a swing poll with a recorded fallback, not a timed kill; "
            "(5) the Restore's loot drop is the bag difference; (6) the Restore sends no `.god off` (god mode stays, as in every card). Not played (SHEET section 3): the hourly timer, stage 6 behaviour (a note), out-of-combat texts (U). About 8 min.",
        ]
    return h


def add(card):
    CARDS.append(card)


def make_all():
    for k in ("fire", "air", "earth", "water"):
        e = EL[k]
        folder = e["folder"]
        covers = ["modules/mod-event-elemental-invasions/", "sql:world.game_event:68-75", "sql:world.game_event_gameobject:68-71", "sql:world.game_event_creature:72-75",
                  "sql:world.creature_spells:144540-144640"]
        add(Card("ei-%s-rift" % k, folder, "Elemental Invasions: the %s rift, its invaders and the kill count" % k, rift_card(k), 420,
                 "the fixed cost of the run: god mode, the hop to the stand 30 yd from the rift, the premises on the stage and kill variables, then the lead a GM until the fight; the event is started in the Start step and stopped in the Restore",
                 header_for(e, False), {}, e["trash"], k, False, covers))
        covers2 = covers + ["sql:world.creature_ai_events:%d" % {"fire": 1446101, "air": 1445401, "earth": 1446401, "water": 1445701}[k]]
        add(Card("ei-%s" % {"fire": "charr", "air": "windreaver", "earth": "avalanchion", "water": "tempestria"}[k], folder,
                 "Elemental Invasions: %s, his guards, his spells, his death and his loot" % e["bossn"] if k != "water" else "Elemental Invasions: %s, her guards, her spells, her death and her loot" % e["bossn"],
                 boss_card(k), 480,
                 "the fixed cost of the run: god mode, the hop to the stand 35 yd from the boss's spawn, the premise on the stage variable, then the lead a GM until the fight; the boss event is started in the Spawn step and stopped in the Restore",
                 header_for(e, True), {}, e["trash"], k, True, covers2))


def render(c):
    e = EL[c.element]
    L = []
    L.append("# GENERATED by test-cases/Elemental-Invasions/ei_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Elemental-Invasions/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-event-elemental-invasions loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the walk, the pull, the swings and the loot; GM only for the setup (`.gm`, `.god`, `.go` to the stand), the event and the variables, the guards' `.die`, the Restore, and the reads")
    L.append("# (`.variable`, `.npc aiinfo`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()) if c.expect_fail else "")
    if not c.expect_fail:
        L.pop()
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append("trash_why = %s" % jstr(c.trash_why))
    L.append("setup_reason = %s" % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append('module = "mod-event-elemental-invasions"')
    L.append("exclusive_world = true")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "ei"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Elemental-Invasions"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append('dungeon = "Elemental-Invasions"')
    L.append("depends = [")
    for d in ["core:modules/mod-event-elemental-invasions/", "core:sql/database_updates/world/20261118850000_world.sql", "core:sql/database_updates/world/20261118960000_world.sql", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["One"]')
    L.append("group = false")
    L.append("")
    for st in finish(c.steps[0], c.steps[1:]):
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


def main():
    make_all()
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
