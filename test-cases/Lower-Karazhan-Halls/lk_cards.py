import math
import os
import re
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Lower-Karazhan-Halls"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Lower Karazhan Halls"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Lower-Karazhan-Halls/lk_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []

sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "lk_floor.tsv"), "test-cases/Lower-Karazhan-Halls/lk_cards.py", check=CHECK_ONLY)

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
                 setup_reason=None, lead="One", lead_why=None, keep_binds=False):
        self.keep_binds = keep_binds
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


COMPANIONS = {"lk-moroes": ["Two"], "lk-leaper": ["Two"]}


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

    def __init__(self, var, pre, anchor=None, keep=None):
        """`anchor` = (text, log, after): the line the stamp's wait_for waited for. The windows are then counted from that line itself
        (`anchor_on`, `anchor_plus`): the stamp lands up to a second or more after it (w2-20261127-112446: 1.16 s), which cut a window's
        lower edge; the clock still places the holds. `keep` = the boss's name: every hold is a keep hold (`keep_hold`)."""
        self.var, self.pre, self.items, self.names = var, pre, [], set()
        self.anchor = anchor
        self.keep = keep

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
                out.append(keep_hold(self.var, t, self.keep) if self.keep else hold_until(self.var, t))
                last = t
            out += a
        return out


def W(tl, text, lo, hi, quote, mn=1, mx=None, log="wire", **kw):
    if tl.anchor:
        tl.m(max(lo, 0)), tl.m(hi)
        at, alog, aft = tl.anchor
        return E(text, log, anchor=at, anchor_log=alog, after=aft, plus=lo, within=hi - lo, mn=mn, mx=mx, quote=quote, **kw)
    return E(text, log, after=tl.m(lo), before=tl.m(hi), mn=mn, mx=mx, quote=quote, **kw)


def FW(tl, text, lo, hi, quote, log="wire", **kw):
    if tl.anchor:
        tl.m(max(lo, 0)), tl.m(hi)
        at, alog, aft = tl.anchor
        return F(text, log, anchor=at, anchor_log=alog, after=aft, plus=lo, within=hi - lo, quote=quote, **kw)
    return F(text, log, after=tl.m(lo), before=tl.m(hi), quote=quote, **kw)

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


def to_outside(pre_out=(), tag=""):
    return list(pre_out) + [say(STREET, "FALLBACK, setup: out of any instance, the Lower Karazhan street before the halls"), w(6),
            until("return not IsInInstance()", 1, 30, c="the cross-map hop has landed outside: a say sent while the client still loads is lost"), w(2),
            mark("ub" + tag), say(UNBIND, "FALLBACK, setup: the next entry is a new instance (there is no door to walk through)"),
            wait_for("chat", "instances unbound: ", 10, after="ub" + tag, c="read from the say: the reply can land before the wait's first tick")]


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


def prem_att(entry, mk_after="pw", within=30):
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
    return until("return trtdead('%s')" % n, every=1, mx=20, mk=mk, sayc=GM_KILL, face=True,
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


NEAR = ("local u = trtpm('%s') if not u then return 'party=absent' end return 'party=%s near=' .. (CheckInteractDistance(u, 4) and 'yes' or 'no')")


def god_premise(name):
    return E("Mode GOD : [ON]", "chat", after="gd_%s" % name, within=2, mn=1, premise=True,
             quote="%s is god after he was added again (`.god on` answers `Mode GOD : [ON]`); otherwise a bot that dies to the pack cannot be judged" % name)


def near_premise(name):
    return E("party=%s near=yes" % name, "lua", after="nr", within=5, mn=1, premise=True,
             quote="%s is in the raid and stands beside One after he joined (a raid map takes him only then); otherwise cannot judge" % name)


def join_acts(names, role="dps", extra=None, attack=True):
    """The bots come in: add, group, revive, role, wait for them beside One, then the player's own attack command."""
    a = []
    for n in names:
        a += [say(".bot add %s" % n, "FALLBACK: the bot logs in and follows One"), w(1)]
    for n in names:
        a += [say(".bot invite %s" % n, "FALLBACK: the group again, a new bind"), w(2)]
    # `.bot invite` makes a party; a raid map takes a non-GM player only in a raid group (MapManager::CanPlayerEnter), else the bot's summon is rejected
    a += [lua("ConvertToRaid() return 'raid asked'", "FALLBACK: the party becomes a raid, so the bots may enter the raid map"), w(2)]
    a += [mark("pt")]
    for n in names:
        a += [say(".revive %s" % n, "FALLBACK"), w(0.5), say(".bot role %s %s" % (n, role), "FALLBACK: the bot's role"), w(0.5)]
        for cmd in (extra or {}).get(n, []):
            a += [say(cmd % n, "FALLBACK: the bot's strategy"), w(0.5)]
    for n in names:
        a += [until("local u = trtpm('%s') return u ~= nil and CheckInteractDistance(u, 4) ~= nil" % n, every=1, mx=20,
                    c="the wait for %s beside One (the bot follows One once in the world)" % n)]
    for n in names:
        # a bot added again is a fresh, mortal player (`.god on` is a field of the live unit): selected by name, then told `.god on` (the command
        # takes the selected player, else One)
        a += [lua("ClearTarget() TargetByName('%s', true) return 'god pick %s'" % (n, n), "FALLBACK: %s is selected (a GM line's target)" % n),
              w(0.7), mark("gd_%s" % n),
              lua("if UnitName('target') == '%s' then SendChatMessage('.god on','SAY') end return 'god %s'" % (n, n),
                  "FALLBACK: %s is god (only with him selected: else the line would hit One)" % n), w(1)]
    a += [mark("nr")] + [lua(NEAR % (n, n)) for n in names] + [w(1)]
    for n in names if attack else []:
        a += [say(".bot attack %s" % n, "the player's own bot command: %s attacks One's target (he must be on the list)" % n), w(0.5)]
    a += [stamp("trtJ")]
    return a


# ==== the cards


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
# ---------------------------------------------------------------- the halls: places, entries, Lua

WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: w2, mod-lower-karazhan-halls loaded: the boss, trash and instance scripts) and on a rows "
             "world (rows run: w1, the module not loaded: the rows package of the halls); WINLIMIT: the Windows lab only. The world picks the mode; the "
             "card neither cleans nor switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's unit says the module's class where the "
             "module runs and CreatureEventAI where the rows do). A step carries an `expect_fail` on one world only where the SHEET names an R item of "
             "the rows package or a module defect for that check. Quote keys: SHEET section 1 row ids (Q Araxxna, B Blackwald, H Howlfang, Z Grizikil, "
             "M Moroes, R the champion, T trash, L loot, I the instance). Marks: pw = the pull's start, a = the subject's attack start, p / q = a "
             "health push begun. Windows are the C++ timer, +1.5 s on the upper edge and -1 s on the lower, read from the subject's attack start line "
             "(`anchor_on`) or from a named line; a pack member's upper edge is moved out by the seconds it takes to join the pull. A cast that has to "
             "come is read as its `start <id> by <entry> ` line; a triggered cast (57074, 57098, 57078, 2565, 12493, 8216) sends no start and is "
             "read as an aura line. A whole-second script delay fires up to 1 s early. No eyes clauses. Plays like a player: the melee hold, the "
             "walks, the clicks and the gossip; GM only for the setup (the unbind, the hops, `.god`), the reads (`.npc aiinfo`, `.gps`, "
             "`.debug instancedata`) and what stands in for the raid: its damage (`.damage` in the spell form, one hit a second, never an area one) "
             "and the kills one by one. The walk in from the Lower Karazhan street is a FALLBACK (`.go creature` into a fresh instance, there is no "
             "door), said in each Setup. Do not run between 02:00 and 03:00 (event 152 makes map-0 console errors).")

STREET = FLOOR.go(0, -11118.5, -2010.8, 47.1, "the Lower Karazhan street: leaves any instance")
UNBIND = ".instance unbind all"
GM_HIT = ".damage %d 1 585"  # a GM hit in the spell form
GM_KILL = GM_HIT % 3000000

ARA, ARA_E, ARA_G = "Brood Queen Araxxna", 61221, 2574504
BLK, BLK_E = "Lord Blackwald II", 61222
HOW, HOW_E, HOW_G = "Clawlord Howlfang", 61223, 2574535
GRI, GRI_E, GRI_G = "Grizikil", 61224, 2574509
MOR, MOR_E, MOR_G = "Moroes", 61225, 2574705
CHA, CHA_E, CHA_G = "Dark Rider Champion", 61204, 2574092
APP, APP_E = "Dark Rider Apprentice", 61203
EGG, EGG_E = "Skitterweb Egg", 30008
SPIDERS = [61206, 61207, 61209]
HELPERS = [61192, 61193, 61194, 61211]
BLK_POINT = (-11088.2, -1995.74, 76.18)
GRI_LEASH = (-10892.8, -2025.1, 92.2)  # a Grellkin spawn (2574363) 95 yd from Grizikil: the old card's leash move
CHN_HEX = "0xf13000ef0d2747fb"  # the Grellkin Channeler of the Primalist's pack (spawn 2574331), the one the push picks
CHN2_HEX = "0xf13000ef0d274821"  # the pack's second Channeler (spawn 2574369), killed before the Shield step
CHN_G, CHN2_G = 2574331, 2574369
GRI_FULL = ("if UnitName('target') ~= '%s' then return 'gri=none' end local h, m = UnitHealth('target'), UnitHealthMax('target') "
            "return 'gri=' .. (h == m and 'full' or (h .. '/' .. m))" % GRI)
HOW_FAR_G = 2574297  # a Shadowbane Darkcaster spawn on Howlfang's level, 55 yd from him (his leash is 50)
RELOAD_UNLOAD_DELAY_MS = 20000  # the most `Instance.UnloadDelay` may be on the world for the reload card
RELOAD_AWAY = 60  # One is out this long: the unload delay plus room
MARK_SLOT = 2  # the load marker: Howlfang's slot, untouched by the card; IN_PROGRESS is not saved (C++) and is reset by Load (both)

Y_ARA_AGGRO = "What goes there, new prey to be entangled?"
Y_ARA_EGG = "My minions shall consume you!"
Y_ARA_DEATH = "My Brood... Destroyed."
Y_BLK_ARRIVE = "I sense a disturbance here, who dares intrude?!"
Y_BLK_AGGRO = "You dare disturb the Dark Rider Lord?"
Y_BLK_CALL = "I call upon the Scythe of Elune, grant me your power!"
Y_BLK_DEATH = "Master, this was not fortold, this was not supposed to be my fate..."
Y_HOW_AGGRO = "So it was you I smelled! Such a foul taint."
Y_HOW_HALF = "My pack shall tear you apart, bone by bone!"
Y_HOW_DEATH = "You vile, disgusting creatures, how could I lose to you?"
Y_GRI_AGGRO = "ITS MINE, Grellkin, get them!"
Y_GRI_HALF = "You-you-you no defeat me, I am strong!"
Y_GRI_DEATH = "Orb is mine, no take orb..."
Y_MOR_CHALLENGE = "New guests? It has been a while"
Y_MOR_HALF = "Most impressive, it would appear your skills do match your bravery."
Y_MOR_DEATH = "Medivh, I have failed you..."
OPTION = "I am here to challenge you."

LUA_UK = (
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "local ev = { 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT' } "
    "for i = 1, table.getn(ev) do trtW:RegisterEvent(ev[i]) end "
    "trtW:SetScript('OnEvent', function() if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true "
    "elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false end end) end return 'watch' end "
    "function trtswing() if not trtSwing then trtSWT = GetTime() if AttackTarget then AttackTarget() else CastSpellByName('Attack') end end return tostring(trtSwing) end "
    "function trtpct(n) if UnitName('target') ~= n or UnitIsDead('target') then ClearTarget() TargetByName(n, true) end "
    "if UnitName('target') ~= n then return 100 end return UnitHealth('target') * 100 / UnitHealthMax('target') end "
    "function trtdead(n) TargetByName(n, true) if UnitName('target') == n and UnitIsDead('target') then return true end return false end "
    "function trtpm(n) for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == n then return 'party' .. i end end return nil end "
    # One kill tick: a selection is paid after the chunk that made it, so one tick selects and the next reads it and hits a living one;
    # the selection alternates between the nearest enemy and the name, so a dead unit of the same name does not hold it. A run that finds no
    # living unit of the name in 20 ticks ends.
    "function trtkn(n, cmd) if UnitName('target') == n and not UnitIsDead('target') then SendChatMessage(cmd, 'SAY') trtkc = 0 return true end "
    "trtkc = (trtkc or 0) + 1 if trtkc > 20 then trtkc = 0 return true end "
    "if math.floor(trtkc / 2) * 2 == trtkc then TargetNearestEnemy() else TargetByName(n, true) end return false end "
    "trtkc = 0 "
    "function trtbag() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtbuff(id) for i = 1, 40 do local _, _, _, _, _, _, _, _, _, sid = UnitBuff('target', i) if sid == id then return true end end return false end "
    "return 'helpers'")

TRASH_WHY = ("the card plays in a fresh instance at its subject (a hop lands there); the Setup does only its subject and nothing is cleared: the party "
             "is god, and no window reads an entry but the card's own or one its pack or the boss summons")


def lead_note():
    return ("Lead faction: One (Alliance): Karazhan lies in Deadwind Pass, every boss and trash is hostile to both factions and the friendly NPCs of the "
            "halls are Darkshire's council, so the content leans Alliance and One leads (SHEET 4.1).")


PALI_LEAD = ("Lead faction: Pali (Alliance): Karazhan lies in Deadwind Pass, every boss and trash is hostile to both factions and the friendly NPCs of "
             "the halls are Darkshire's council, so the content is Alliance. The lead is Pali, the Paladin, not One: Drain Mana (T6) is cast on a random "
             "player with mana and One, a Warrior, has none; where the card's text says One, it means the lead (SHEET 4).")

GOD_OFF = ("the card judges a wipe: the lead dies (`.die`) so the boss evades; the card puts god mode back on and raises him")


# ---------------------------------------------------------------- helpers of the halls

def pull_gen(hop, entry, name, pw="pw", am="a", tv="trtA"):
    """The pull of a unit: the hop given, GM off, his attack start read, the stamp, the pick and the melee hold."""
    return list(hop) + [
        mark(pw), say(".gm off", "One is a player beside the unit"), w(1), say(".gm visible on"), w(0.5),
        wait_for("wire", att(entry), 30, after=pw, mk=am, c="his sight takes the player; the mark is his attack start"),
        stamp(tv), pick(name, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]


def hop_guid(guid, wait=1):
    return hop_to(guid, "One beside the unit again, where it stands now", wait=wait)


def hop_point(pt, why, wait=6):
    x, y, z = pt
    return [say(FLOOR.go(532, x, y, z, why), "FALLBACK, setup: %s" % why), w(wait)]


def slot_read(n, mk, v, quote, tl=None, t=None):
    acts = [mark(mk), say(".debug instancedata %d" % n, "FALLBACK, a GM read: instance slot %d" % n), w(1.5)]
    chk = E("Instance data %d = %d" % (n, v), "chat", after=mk, within=5, mn=1, quote=quote)
    if tl is not None:
        tl.do(t, acts)
    return acts, chk


def gm_kill(name, mk=None, c=None):
    """One unit of the name killed: a GM hit over its health, said on a fresh selection."""
    return until("return trtkn('%s', '%s')" % (esc(name), GM_KILL), every=0.6, mx=40, mk=mk,
                 c=c or "FALLBACK: one %s killed by one GM hit (one tick selects, the next hits): the raid's damage" % name)


def die_acts(gd, wp, why=GOD_OFF):
    """One's death: the melee hold ends, then god off and a guarded `.die` on himself (the wipe). His death clears his own selection and the
    killing swing's self-defence acquire then selects the boss (the client's ATTACKERSTATEUPDATE acquire on an empty selection), so a `.die`
    said after a melee death lands on the boss. The `.die` is therefore said only while the selection is One and he is alive: if the boss's
    melee killed him first, the wipe happened all the same and nothing is said."""
    return stop_melee() + [SELF, w(0.5), mark(gd), say(".god off", "FALLBACK: One can die: the wipe"),
            wait_for("chat", "Mode GOD : ", 20, after=gd), w(0.5), mark(wp),
            lua("if UnitIsUnit('target', 'player') and not UnitIsDead('player') then SendChatMessage('.die', 'SAY') return 'die' end "
                "return 'skip ' .. tostring(UnitName('target'))",
                "FALLBACK: One dies (the wipe): the raid's death, `.die` said only on his own selection and only while he lives (the boss's melee may kill him first)"),
            w(1)]


def die_checks(gd, ent, boss, upto):
    """The wipe's two premises: One is dead (by the boss's melee or by `.die`), and the boss did not die of the `.die` (a selection that
    moved to him): both nelze, not red, since neither is the clause under test. `upto`: the end of the step's last evade read (a mark
    reference), so the boss's life is a premise of every evade claim of the step."""
    return [E("hp- player 0/", "wire", after=gd, within=25, mn=1, premise=True,
              quote="One died (the boss's melee or `.die`); otherwise the wipe cannot be judged"),
            F("hp- %d 0/" % ent, "wire", after=gd, before=upto, premise=True,
              quote="%s did not die in the wipe (a `.die` said on the boss's selection kills the boss, not One), up to the last evade read; "
                    "otherwise cannot judge" % boss)]


def up_acts(secs, ret=None):
    """After a wipe: a wait, then One raised, GM and god again."""
    return [w(secs), SELF, w(0.5), say(".revive", "FALLBACK: One is raised"), w(1.5),
            say(".gm on", "FALLBACK: GM for the hop"), w(0.5), say(".god on", "One cannot die again"), w(1)]


def god_check(gd):
    return E("Mode GOD : [OFF]", "chat", after=gd, within=22, mn=1, premise=True,
             quote="One's god mode is off (`.god off`, its reply); otherwise the wipe cannot be judged")


def entry_check(ent, after="ub", within=60):
    return E("seen %d hp" % ent, "wire", after=after, within=within, mn=1, premise=True,
             quote="the world made the unit (%d) in the new instance; otherwise cannot judge" % ent)


def solo_setup(text, guid, name, extra_chk=(), pre_out=()):
    st = boss_setup(text, guid, name, pre_out=pre_out)
    st.checks = list(st.checks) + list(extra_chk)
    return st


def pushed(name, pct, pre, mk, extra=None, dmg=30000, coarse=None):
    return push_to(name, pct, mk=mk, dmg=dmg, coarse=coarse, pre=pre)


# ---------------------------------------------------------------- Brood Queen Araxxna

def card_araxxna():
    setup = solo_setup("Setup: a new instance at Brood Queen Araxxna, the world proof (W2)", ARA_G, ARA)
    tl = TL("trtA", "k", anchor=(att(ARA_E), "wire", "pw"))
    a1, c1 = slot_read(0, "d0", 1, "Q1 (`bq:33-40`): `.debug instancedata 0` = 1 (IN_PROGRESS) once she fights", tl, 6)
    c = [prem_att(ARA_E),
         E(Y_ARA_AGGRO, "chat", after="pw", before=tl.m(1.5), mn=1, quote="Q1 (`bq:33-40` / 6122101): her aggro yell (60421) at her attack start"), c1,
         W(tl, starts(57063, ARA_E), 8, 12.5, "Q2 (`bq:89-95` / 6122104): Brood Venom Volley 57063 on herself 9-11 s after her attack start", mn=1),
         W(tl, starts(57063, ARA_E), 8, 26, "Q2: then 9-12 s later again: two Volleys in a+8..a+26 (a cast with a cast time: counted, no exact gap)", mn=2),
         W(tl, starts(57056, ARA_E), 10, 12.5, "Q3 (`bq:97-106` / 6122105): Leeching Bite 57056 at a player in melee 11 s after", mn=1),
         W(tl, "spell 57056 by %d" % ARA_E, 10, 14, "Q3: the bite is on its way to One, the only player in melee", mn=1),
         W(tl, Y_ARA_EGG, 29, 31.5, "Q4 (`bq:42-48` / 6122106): the egg yell (60420) at a+30", log="chat")]
    c.append(E("seen %d hp" % EGG_E, "wire", anchor=Y_ARA_EGG, anchor_log="chat", after="pw", plus=0, within=2.5, mn=2, mx=2,
               quote="Q4: two Skitterweb Eggs 30008 appear within 1 s of the yell (their distance to her, 15 yd, is not on the wire)"))
    tl.do(45, [])
    a = pull_boss(ARA_E, ARA, ARA_G) + tl.acts() + stop_melee()
    st = Step("Fight", "One is a player in melee of the Brood Queen for 45 s: her yell, the Volley, the bite, the eggs and their yell", a, c)
    add("lk-araxxna", "Brood-Queen-Araxxna", "Lower Karazhan Halls: Brood Queen Araxxna -- aggro, Volley, bite, the eggs (Q1-Q4)",
        finish(setup, [st]), 60,
        ["Measures W2, Q1-Q4. The windows are her timers from her attack start: Volley 9-11 s then 9-12 s, Leeching Bite 11 s, the eggs at 30 s. "
         "The Volley has a cast time, so its second is read as a count over a..a+26, never as an exact gap (SHEET 5.1). The eggs' distance to her (15 yd) "
         "is not a wire fact: their two create lines are counted."])


def card_araxxna_eggs():
    setup = solo_setup("Setup: a new instance at Brood Queen Araxxna, the world proof (W2)", ARA_G, ARA)
    spid = ["seen %d hp" % s for s in SPIDERS]
    egg_seen = "seen %d hp" % EGG_E
    # step 1: the first lay hatches (Q5)
    tl = TL("trtA", "h", anchor=(att(ARA_E), "wire", "pw"))
    c = [prem_att(ARA_E),
         E(egg_seen, "wire", after="pw", within=60, mn=2, premise=True, quote="the first lay brought two eggs (a+30); otherwise cannot judge"),
         E("gone %d " % EGG_E, "wire", anchor=egg_seen, anchor_log="wire", after="pw", plus=19, within=2.5, mn=1, any_=["hp- %d 0/" % EGG_E],
           quote="Q5 (`bq:145-150` / 3000830): an egg left alone dies at its 20 s (e+19..e+21.5)"),
         E(spid[0], "wire", anchor=egg_seen, anchor_log="wire", after="pw", plus=19, within=2.5, mn=1, any_=spid[1:],
           quote="Q5 (`bq:155-169` / 3000831-33): a Crawler, Darkfang or Leaper appears at the egg at e+20 (e+19..e+21.5)"),
         E("target %d -> player" % SPIDERS[0], "wire", after="pw", within=75, mn=1, any_=["target %d -> player" % s for s in SPIDERS[1:]],
           quote="Q5 (`bq:157-166`): the hatched spider goes at One (zone combat: its attack start goes out before its create packet, so the client "
                 "logs `target <spider> -> player`, not `attack start`)")]
    tl.do(54, [])
    a = pull_boss(ARA_E, ARA, ARA_G) + tl.acts() + stop_melee()
    st1 = Step("Hatch", "One holds melee on the Brood Queen: the first lay's eggs hatch at 20 s and the spider goes at him", a, c)
    # step 2: one egg of the second lay killed as a player: only the other hatches (Q6)
    a = [mark("m2"), wait_for("wire", egg_seen, 45, after="m2", mk="e2", c="the second lay: its eggs"), w(0.5), CLEAR,
         gm_kill(EGG, mk="ek", c="FALLBACK: one egg killed by one GM hit (the player's kill of the egg, before e+15)"), w(1), stamp("trtE"),
         hold_until("trtE", 24)]
    c = [E(egg_seen, "wire", after="m2", within=45, mn=2, premise=True, quote="the second lay's two eggs stand; otherwise cannot judge"),
         E("hp- %d 0/" % EGG_E, "wire", after="e2", within=20, mn=1, premise=True, quote="One killed one egg before it hatched; otherwise Q6 cannot be judged"),
         E(spid[0], "wire", anchor=egg_seen, anchor_log="wire", after="m2", plus=18, within=7, mn=1, mx=1, any_=spid[1:],
           quote="Q6 (`bq:157` / condition 116): of the two eggs of the lay one was killed by a player: one spider only, from the egg left alone (e+18..e+26)")]
    st2 = Step("Kill", "One kills one of the second lay's two eggs: only the other hatches", a, c)
    # step 3: the lay of the next pull; its spider is left to hatch early (Q5's lower edge, D6)
    a = [mark("m3"), wait_for("wire", egg_seen, 45, after="m3", mk="e3", c="the third lay"), w(26)]
    c = [E(egg_seen, "wire", after="m3", within=45, mn=2, premise=True, quote="a lay of two eggs stands; otherwise cannot judge"),
         E(spid[0], "wire", anchor=egg_seen, anchor_log="wire", after="m3", plus=19.5, within=2, mn=1, any_=spid[1:],
           quote="Q5 / D6 (`bq:140`: 20000 ms, precise): the spider comes at e+19.5..e+21.5, never earlier"),
         F(spid[0], "wire", anchor=egg_seen, anchor_log="wire", after="m3", plus=0, within=19.5, any_=spid[1:],
           quote="Q5 / D6: no spider from the egg's create to e+19.5")]
    st3 = Step("Early", "A third lay stands: its spider does not come before the egg's 19.5th second", a, c)
    # step 4: the wipe (Q7, D4, D19)
    a = [mark("m4"), wait_for("wire", egg_seen, 45, after="m4", mk="e4", c="the fourth lay: living eggs beside the third lay's spider")]
    a += die_acts("gd", "wp") + [w(10), mark("ew"), say(".debug instancedata 0", "FALLBACK, a GM read: slot 0"), w(2)]
    c = [E(egg_seen, "wire", after="m4", within=45, mn=2, premise=True, quote="a lay of two eggs stands when she is wiped; otherwise cannot judge"),
         god_check("gd")] + die_checks("gd", ARA_E, ARA, "ew+5") + [
         E("gone %d " % EGG_E, "wire", after="wp", within=10, mn=1,
           quote="Q7 (`bq:50-68` / 6122130): the living egg is destroyed after One's death, within 10 s (her evade; her egg would live to e+20)"),
         E("gone %d " % SPIDERS[0], "wire", after="wp", within=10, mn=1, any_=["gone %d " % s for s in SPIDERS[1:]],
           quote="Q7 / D4 (`bq:50-68`, `bq:163`): the hatched spider is destroyed within 10 s of One's death (her evade)"),
         E("Instance data 0 = 0", "chat", after="ew", within=5, mn=1, quote="Q7 / D19 (`bq:50-68`): slot 0 back to 0 after the evade")]
    st4 = Step("Evade", "One is wiped: the Brood Queen evades and her living egg and the hatched spider go with her", a, c)
    # step 5: the pull again, dead (Q8)
    a = up_acts(6) + pull_gen(hop_guid(ARA_G), ARA_E, ARA, pw="pw5", am="a5", tv="trtA5") + [
        gm_kill(ARA, mk="dd", c="FALLBACK: one GM hit over her whole health (the raid's damage; the death is read)"), w(1.5),
        mark("sl"), say(".debug instancedata 0", "FALLBACK, a GM read: slot 0"), w(2)]
    c = [E(att(ARA_E), "wire", after="pw5", within=30, mn=1, premise=True, quote="she attacks One again (the pull); otherwise cannot judge"),
         E(Y_ARA_DEATH, "chat", after="pw5", before="sl", mn=1, quote="Q8 (`bq:70-77` / 6122102): her death yell (60419)"),
         E("Instance data 0 = 3", "chat", after="sl", within=5, mn=1, quote="Q8: slot 0 DONE (3)")]
    st5 = Step("Death", "One pulls the Brood Queen again and kills her: her yell, slot 0 done", a, c)
    add("lk-araxxna-eggs", "Brood-Queen-Araxxna", "Lower Karazhan Halls: Brood Queen Araxxna -- the hatch, the egg a player kills, her evade, her death (Q5-Q8)",
        finish(setup, [st1, st2, st3, st4, st5]), 220,
        ["Measures W2, Q5-Q8. Step Hatch reads the egg's 20 s from the egg's own create line (e+19..e+21.5). Step Early reads the lower edge alone: the egg's 20 s is precise on both worlds (D6). Step Evade: her evade destroys the living egg and "
         "the hatched spider (her summon list; D4). Her evade is not "
         "a health line (she was never hurt): it is read from One's death. The spider lines read whichever of the three entries hatched."],
        god_off=GOD_OFF)


# ---------------------------------------------------------------- the Dark Rider Champion and Lord Blackwald

APP_NEAR = ("TargetByName('Dark Rider Apprentice', true) return 'appr=' .. ((UnitName('target') == 'Dark Rider Apprentice' and "
            "CheckInteractDistance('target', 2)) and 'yes' or 'no')")


APP_LIVE = ("TargetByName('Dark Rider Apprentice', true) return 'appl=' .. ((UnitName('target') == 'Dark Rider Apprentice' and "
            "not UnitIsDead('target') and CheckInteractDistance('target', 2)) and 'yes' or 'no')")


def champ_setup(text="Setup: a new instance at the Dark Rider Champion, the world proof (W2)"):
    return solo_setup(text, CHA_G, CHA, extra_chk=[
        E("seen %d hp" % APP_E, "wire", after="ub", within=60, mn=2, premise=True,
          quote="R1 (`in:33-41` / 6120410): the two Apprentices are made with the champion; otherwise cannot judge")])


def card_champion():
    setup = champ_setup()
    tl = TL("trtA", "k", anchor=(att(CHA_E), "wire", "pw"))
    a6, c6 = slot_read(5, "d5", 3, "R6 (`in:1064-1068` / 6120411): `.debug instancedata 5` = 3 after the champion dies")
    c = [prem_att(CHA_E),
         E("appr=yes", "lua", after="s1", within=30, mn=2,
           quote="R1 (`in:33-41`, `in:1070-1098` / 6120410, 6120430-31): an Apprentice follows beside the patrolling champion: read twice, 10 s "
                 "apart, each from One's hop to where the champion stands then (within 11 yd of One at his side; their exact 1.571 / 4.712 rad "
                 "slots and the 6 yd are not on the wire)"),
         W(tl, starts(57066, CHA_E), 2, 6.5, "R2 (`in:1116-1122` / 6120401): Reaver Storm 57066 at 3-5 s", mn=1),
         W(tl, starts(26211, CHA_E), 7, 13.5, "R4 (`in:1132-1138` / 6120403): Hamstring 26211 at 8-12 s", mn=1),
         W(tl, starts(57065, APP_E), 6, 15.5, "R5 (`in:1165-1178` / 6120301): an Apprentice's Soul Exchange 57065 at 7-14 s", mn=1),
         W(tl, starts(57067, CHA_E), 14, 21.5, "R3 (`in:1124-1130` / 6120402): Scream of the Dark Rider 57067 at 15-20 s", mn=1)]
    tl.do(25, [])
    a = hop_guid(CHA_G) + [lua(APP_NEAR, "R1: an Apprentice stands beside the champion, read from One's spot at his side"), w(10)] + \
        hop_guid(CHA_G) + [lua(APP_NEAR, "R1: ten seconds of patrol later, an Apprentice is still beside him"), w(1)] + pull_gen([], CHA_E, CHA) + \
        tl.acts() + stop_melee()
    st1 = Step("Fight", "One holds melee on the Dark Rider Champion for 25 s: his casts and an Apprentice's Soul Exchange", a, c)
    # the champion dies: slot 5
    a = [mark("kw")] + [gm_kill(APP, c="FALLBACK: one Apprentice killed by one GM hit (they die before the champion)"), w(1.5)] * 2 + [
        gm_kill(CHA, mk="kd", c="FALLBACK: the champion killed by one GM hit over his health (the raid's damage; the death is read)"), w(2)] + a6
    c = [E("hp- %d 0/" % CHA_E, "wire", after="kw", within=40, mn=1, premise=True, quote="the champion is dead; otherwise cannot judge"), c6]
    st2 = Step("Death", "One kills the Apprentices and the champion: slot 5 is done", a, c)
    add("lk-champion", "Lord-Blackwald", "Lower Karazhan Halls: the Dark Rider Champion -- his Apprentices, his casts, his death (R1-R6)",
        finish(setup, [st1, st2]), 80,
        ["Measures W2, R1-R6. The champion patrols (movement type 2): One hops to where he is now. The two Apprentices are read as create lines in the "
         "Setup and as a yes/no read of one beside One (within 11 yd, CheckInteractDistance 2); their exact follow slots and the 6 yd are not wire facts. "
         "The windows are the champion's timers from his attack start."])


def card_champion_wipe():
    setup = champ_setup()
    # step 1: out of combat, one Apprentice killed: the champion's 1 s check removes the dead summon, it is never raised (R7)
    a = hop_guid(CHA_G, wait=2) + [
        mark("rk"), gm_kill(APP, mk="rkd", c="FALLBACK: one Apprentice killed by one GM hit while the champion is out of combat (the dead one the check finds)"),
        w(7)]
    kill = "hp- %d 0/" % APP_E
    c = [E(kill, "wire", after="rk", within=15, mn=1, premise=True, quote="One killed an Apprentice; otherwise R7 cannot be judged"),
         F("attack start by %d " % CHA_E, "wire", after="rk", within=10, premise=True, any_=["attack start by %d " % APP_E],
           quote="the champion and his Apprentices stay out of combat (his check runs only then); otherwise cannot judge"),
         E("gone %d " % APP_E, "wire", anchor=kill, anchor_log="wire", after="rk", plus=0, within=4, mn=1,
           quote="R7 (`in:1059-1080`, D7): out of combat the champion checks his Apprentices every second and calls Respawn on a dead one; Respawn "
                 "removes the corpse first (Creature.cpp:2322, RemoveCorpse sets DEAD) and a dead-despawn temporary summon is unsummoned once DEAD "
                 "(TemporarySummon.cpp:92-98), so the dead Apprentice is gone at the first check, within 4 s of the kill (2.0-2.9 s seen; a corpse "
                 "left to its own decay in combat went at 4.6-4.8 s)"),
         F("hp+ %d " % APP_E, "wire", anchor=kill, anchor_log="wire", after="rk", plus=0, within=7, any_=["seen %d hp" % APP_E],
           quote="R7 (D7): the dead Apprentice is not raised: no health line and no new create of an Apprentice after the kill")]
    st1 = Step("Raise", "One kills one Apprentice while the champion is out of combat: the champion's check removes the dead one, it is not raised", a, c)
    # step 2: the wipe: both Apprentices follow the champion again (R7)
    a = hop_guid(CHA_G) + pull_gen([], CHA_E, CHA, pw="pw") + [
        w(5)]
    a += die_acts("gd", "wp") + [w(8)] + up_acts(6) + hop_guid(CHA_G, wait=4) + [
        mark("rb"), lua(APP_NEAR, "R7: an Apprentice follows beside the champion again"), w(1)]
    c = [prem_att(CHA_E), god_check("gd")] + die_checks("gd", CHA_E, CHA, "rb+4") + [
         E("appr=yes", "lua", after="rb", within=4, mn=1,
           quote="R7 (`in:1059-1080`, D7): after the wipe an Apprentice is beside the champion again, following (within 11 yd of One at his side)")]
    st2 = Step("Wipe", "One is wiped and raised: the Apprentices follow the champion again", a, c)
    add("lk-champion-wipe", "Lord-Blackwald", "Lower Karazhan Halls: the champion's Apprentices out of combat and after a wipe (R7)",
        finish(setup, [st1, st2]), 80,
        ["Measures R7 (D7). Step Raise: One kills one Apprentice while the champion is out of combat; his check (5 s after a reset, then every second) calls "
         "Respawn on the dead one, which removes the corpse and so unsummons the temporary summon: the dead Apprentice is gone within 4 s of the kill and never "
         "raised, the same on both worlds (the rows' RESPAWN_CREATURE goes through the same Respawn). Step Wipe: One dies and is raised; the champion's check "
         "sends the living Apprentices back to follow him."],
        god_off=GOD_OFF)


def kill_pack_acts(kw, kd):
    """The champion's Apprentices and the champion killed one by one (B1's cited prerequisite)."""
    return [mark(kw), gm_kill(APP, c="FALLBACK: one Apprentice killed by one GM hit (they die before the champion)"), w(1.5),
            gm_kill(APP, c="FALLBACK: the other Apprentice"), w(1.5),
            gm_kill(CHA, mk=kd, c="FALLBACK: the champion killed by one GM hit over his health (the raid's damage; his death is the trigger of Blackwald)")]


def card_blackwald():
    setup = champ_setup("Setup: a new instance at the Dark Rider Champion (Blackwald comes when he dies), the world proof (W2)")
    # step 1: the champion dies, Blackwald comes (B1)
    a = kill_pack_acts("kw", "kd") + [w(4)]
    c = [E("hp- %d 0/" % CHA_E, "wire", after="kw", within=40, mn=1, premise=True, quote="the champion is dead; otherwise cannot judge"),
         E("seen %d hp" % BLK_E, "wire", after="kd", within=4, mn=1, quote="B1 (`in:119-130` / 6120411, 6120432): Lord Blackwald II is made within 2 s of the champion's death "
           "(his place, -11088.2 -1995.74 76.18, is a create line's coordinates, not read)"),
         E(Y_BLK_ARRIVE, "chat", after="kd", within=4, mn=1, quote="B1: his arrival yell (532101) within 2 s of the champion's death")]
    st1 = Step("Arrival", "One kills the Apprentices and the champion: Lord Blackwald II is made at his place and yells", a, c)
    # step 2: the fight (B2-B6)
    tl = TL("trtA", "k", anchor=(att(BLK_E), "wire", "pw"))
    a1, c1 = slot_read(1, "d1", 1, "B2 (`bb:36-43`): `.debug instancedata 1` = 1 (IN_PROGRESS) once he fights", tl, 6)
    s73 = starts(57073, BLK_E)
    c = [prem_att(BLK_E),
         E(Y_BLK_AGGRO, "chat", after="pw", before=tl.m(1.5), mn=1, quote="B2 (`bb:36-43` / 6122201): his aggro yell (60412) at his attack start"), c1,
         W(tl, starts(57066, BLK_E), 5, 12.5, "B3 (`bb:92-98` / 6122204): Reaver Storm 57066 on himself at 6-11 s", mn=1),
         W(tl, s73, 19, 21.5, "B4 (`bb:100-112` / 6122205): Blackwalds Boon 57073 at a random player at a+20", mn=1),
         W(tl, "aura+ %d 57074" % BLK_E, 19, 24.5, "B4: then Blackwald's Blessing 57074 on himself (triggered: no start, the aura line)", mn=1),
         F(s73, "wire", anchor=s73, anchor_log="wire", after="pw", plus=1, within=20,
           quote="B4 (D17, `bb:100-112`): no second Boon from the first's start +1 s to +21 s (it is due 22 s after the first, both casts landed)"),
         E(s73, "wire", anchor=s73, anchor_log="wire", after="pw", plus=21, within=14.5, mn=1, mx=1,
           quote="B4 (D17): the next Boon, once, 21-35.5 s after the first: due at +22, cast at the first update free of the 10 s Empowered Soul "
                 "channel and a 1.5 s Reaver Storm, which come first in UpdateAI (`bb:92-123`)"),
         W(tl, starts(57075, BLK_E), 26, 41.5, "B5 (`bb:114-123` / 6122206): Empowered Soul 57075 at 27-40 s", mn=1),
         W(tl, Y_BLK_CALL, 30, 32.5, "B6 (`bb:79-85` / 6122207): the call yell (60413) at a+31", log="chat")]
    helper = ["seen %d hp" % h for h in HELPERS]
    c.append(E(helper[0], "wire", anchor=Y_BLK_CALL, anchor_log="chat", after="pw", plus=0, within=2, mn=1, any_=helper[1:],
               quote="B6 (`bb:125-133` / 6122230-33): one of the four helpers is made within 1 s of the yell (the 15 yd is not on the wire)"))
    c.append(E("target %d -> player" % HELPERS[0], "wire", anchor=Y_BLK_CALL, anchor_log="chat", after="pw", plus=0, within=10, mn=1,
               any_=["target %d -> player" % h for h in HELPERS[1:]],
               quote="B6 (`bb:125-133`): the helper goes at One (zone combat: its attack start goes out before its create packet, so the client logs "
                     "`target <helper> -> player`, not `attack start`)"))
    tl.do(58, [])
    a = hop_point(BLK_POINT, "Blackwald's place on the champion's stair") + pull_gen([], BLK_E, BLK) + tl.acts() + stop_melee()
    st2 = Step("Fight", "One holds melee on Lord Blackwald II for 58 s: his yells, Reaver Storm, the boon pair, Empowered Soul, the call and its helper", a, c)
    add("lk-blackwald", "Lord-Blackwald", "Lower Karazhan Halls: Lord Blackwald II -- his arrival, Reaver Storm, the boon pair, Empowered Soul, the call (B1-B6)",
        finish(setup, [st1, st2]), 120,
        ["Measures W2, B1-B6. Blackwald is summoned only when the champion dies (B1's cited prerequisite: the Apprentices and the champion are killed one by one "
         "in the first judged step, so his arrival is read). One then walks to his place and pulls him. The boon pair: the Boon is read as its start, the Blessing "
         "as an aura line (CF_TRIGGERED sends no start). The windows are his timers from his attack start."])


def card_blackwald_wipe():
    setup = champ_setup("Setup: a new instance at the Dark Rider Champion (Blackwald comes when he dies), the world proof (W2)")
    # the champion dies in the Setup's next step (a prerequisite, not judged here), then the fight to the call and the wipe
    # the helper's create: waited by the clock (a wait_for takes one text only); the four entries are read in the checks
    a = kill_pack_acts("kw", "kd") + [w(4)] + hop_point(BLK_POINT, "Blackwald's place on the champion's stair") + pull_gen([], BLK_E, BLK) + [
        until("return GetTime() - trtA >= 36", every=0.5, mx=100, c="the call at a+31 has made its helper (the stamp is his attack start)"), w(1)]
    a += die_acts("gd", "wp") + [w(10), mark("ew"), say(".debug instancedata 1", "FALLBACK, a GM read: slot 1"), w(2)]
    helper = ["seen %d hp" % h for h in HELPERS]
    gone = ["gone %d " % h for h in HELPERS]
    c = [prem_att(BLK_E), god_check("gd")] + die_checks("gd", BLK_E, BLK, "ew+5") + [
         E(helper[0], "wire", after="pw", within=60, mn=1, any_=helper[1:], premise=True, quote="the call made a helper; otherwise B7 cannot be judged"),
         E(gone[0], "wire", after="wp", within=10, mn=1, any_=gone[1:],
           quote="B7 (`bb:45-63`, D5): the helper is destroyed within 10 s of One's death (his evade; his helper would live on)"),
         E("Instance data 1 = 0", "chat", after="ew", within=5, mn=1, quote="B7 / D19: slot 1 back to 0 after the evade")]
    st1 = Step("Evade", "One is wiped after Blackwald's call: he evades and his helper goes with him", a, c)
    a = up_acts(6) + hop_point(BLK_POINT, "Blackwald's place on the champion's stair") + pull_gen([], BLK_E, BLK, pw="pw3", am="a3", tv="trtA3") + [
        gm_kill(BLK, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"), w(1.5),
        mark("sl"), say(".debug instancedata 1", "FALLBACK, a GM read: slot 1"), w(2)]
    c = [E(att(BLK_E), "wire", after="pw3", within=30, mn=1, premise=True, quote="he attacks One again (the pull); otherwise cannot judge"),
         E(Y_BLK_DEATH, "chat", after="pw3", before="sl", mn=1, quote="B8 (`bb:70-77` / 6122202): his death yell (60414)"),
         E("Instance data 1 = 3", "chat", after="sl", within=5, mn=1, quote="B8: slot 1 DONE (3)")]
    st2 = Step("Death", "One pulls Lord Blackwald II again and kills him: his yell, slot 1 done", a, c)
    # the first step carries the champion's kill: its premise is the champion's death
    st1.checks.insert(0, E("hp- %d 0/" % CHA_E, "wire", after="s1", within=60, mn=1, premise=True, quote="the champion is dead; otherwise cannot judge"))
    add("lk-blackwald-wipe", "Lord-Blackwald", "Lower Karazhan Halls: Lord Blackwald II -- his evade after the call, his death (B7, B8)",
        finish(setup, [st1, st2]), 150,
        ["Measures B7, B8 (D5, D19). The champion and his Apprentices are killed first (Blackwald's cited prerequisite), One pulls Blackwald, waits for the call's "
         "helper (a+31) and dies: his evade destroys the helper (his summon list; D5) and sets slot 1 to 0. His evade is not a health line (he was never hurt): it is read from One's death. Then One pulls "
         "him again and kills him: his death yell and slot 1 done."],
        god_off=GOD_OFF)


def card_blackwald_restart():
    # the Setup leaves any instance and unbinds; the fresh instance is judged in its own step (B11)
    setup = boss_setup("Setup: a new instance at the Dark Rider Champion, the world proof (W2); the next step leaves it, unbinds and enters a fresh one", CHA_G, CHA)
    a = [mark("en0")] + to_outside(tag="2") + hop_to(CHA_G, "into a fresh instance at the champion's guid (nothing is killed yet)", wait=4) + [w(30)]
    c = [E("seen %d hp" % CHA_E, "wire", after="en0", within=20, mn=1, premise=True, quote="the fresh instance made the champion; otherwise cannot judge"),
         F("seen %d hp" % BLK_E, "wire", after="en0", within=34,
           quote="B11 (`in:46-55`, `in:121` / 532007): in a fresh instance (slot 5 not done) no Lord Blackwald II is made in 30 s")]
    st1 = Step("Fresh", "A fresh instance: no Lord Blackwald II is made", a, c)
    # the champion dies; Blackwald stands; the slots; the load marker
    a = hop_guid(CHA_G) + kill_pack_acts("kw", "kd") + [w(4), mark("sl"), say(".debug instancedata 5", "FALLBACK, a GM read: slot 5"), w(1.5),
                                       say(".debug instancedata 1", "FALLBACK, a GM read: slot 1"), w(2),
                                       say(".debug instancedata %d 1" % MARK_SLOT, "FALLBACK: the load marker (slot %d = 1: IN_PROGRESS is never saved "
                                           "on C++ and is turned back to 0 by the Load on both worlds)" % MARK_SLOT), w(1), mark("mk"),
                                       say(".debug instancedata %d" % MARK_SLOT, "FALLBACK, a GM read: the marker"), w(1.5)]
    c = [E("hp- %d 0/" % CHA_E, "wire", after="kw", within=40, mn=1, premise=True, quote="the champion is dead; otherwise cannot judge"),
         E(Y_BLK_ARRIVE, "chat", after="kd", within=5, mn=1, premise=True, quote="Lord Blackwald II has come (his arrival yell); otherwise cannot judge"),
         E("Instance data 5 = 3", "chat", after="sl", within=6, mn=1, quote="I1 (`in:57-117`): slot 5 = 3 once the champion is dead"),
         E("Instance data 1 = 0", "chat", after="sl", within=6, mn=1, quote="I1: slot 1 = 0 while Blackwald lives"),
         E("Instance data %d = 1" % MARK_SLOT, "chat", after="mk", within=4, mn=1, premise=True,
           quote="the load marker is set in the loaded map; otherwise the reload cannot be proven")]
    st2 = Step("Kill", "One kills the champion: Blackwald comes, slot 5 is done and slot 1 is not; the load marker is set", a, c)
    # the instance unloads while One is out (Instance.UnloadDelay) and loads from the save at his return
    a = [mark("lo"), lua("return 'out'", "the mark of the logout"),
         A({"relog": RELOAD_AWAY}, "One hangs up and logs in again %d s later: the empty instance unloads after Instance.UnloadDelay (<= %d ms on the "
                                   "world) and his return builds a new map from the save (Load of the six slots, the instance's first update)"
           % (RELOAD_AWAY, RELOAD_UNLOAD_DELAY_MS)), w(2), say(".gm on"), w(1),
         say(".god on"), w(1), mark("lb"), w(30), mark("fin"), say(".debug instancedata 5", "FALLBACK, a GM read: slot 5"), w(1.5),
         say(".debug instancedata 1", "FALLBACK, a GM read: slot 1"), w(2), mark("sl2"), SELF]
    c = [E("seen %d hp" % BLK_E, "wire", after="lo", before="fin", mn=1, mx=1,
           quote="B10 (`in:119-130`, D9; rows: the hook 6120433): after the return the new map makes Lord Blackwald II again: one create and no "
                 "second to 30 s (on w2 the hook row is not there: this reads the C++ alone, 7.2). His yell is not read: on the rows the hook runs "
                 "at the champion's grid load, which can come before One is in the map"),
         E("Instance data 5 = 3", "chat", after="fin", within=8, mn=1, quote="I1 (D22): slot 5 = 3 after the return"),
         E("Instance data 1 = 0", "chat", after="fin", within=8, mn=1, quote="I1: slot 1 = 0 after the return (a DONE or running Blackwald is not saved)")]
    st3 = Step("Back", "One logs out, the instance unloads, he logs back in: Lord Blackwald II is made again, once; slot 5 done, slot 1 not", a, c)
    # the same load, the champion dead: no Apprentices (R8, module defect 1)
    a = [say(".go creature %d" % CHA_G, "FALLBACK: One beside the dead champion, where his Apprentices would stand"), w(4), CLEAR, w(0.5),
         mark("ap"), lua(APP_LIVE, "R8: a living Apprentice beside the dead champion?"), w(1), mark("ape")]
    c = [E("appl=", "lua", after="ap", before="ape", mn=1, premise=True, quote="the read ran; otherwise cannot judge"),
         E("appl=no", "lua", after="ap", before="ape", mn=1,
           quote="R8 (`in:33-41`, D8; module defect 1): no living Dark Rider Apprentice stands at a champion that was dead when the instance loaded")]
    st4 = Step("Apprentices", "After the same load: no living Apprentice stands at the dead champion", a, c)
    # the load is proven: the marker is back to 0 (a new map); 1 = the map never unloaded: every step cannot judge
    a = [mark("lc"), say(".debug instancedata %d" % MARK_SLOT, "FALLBACK, a GM read: the load marker"), w(2)]
    c = [E("Instance data %d = 0" % MARK_SLOT, "chat", after="lc", within=4, mn=1,
           quote="State: the load marker reads 0: the map One came back to is a new one, built from the save. Still 1: the map did not unload while "
                 "One was out (Instance.UnloadDelay too long on this world; the card needs <= %d ms); the card cannot judge" % RELOAD_UNLOAD_DELAY_MS)]
    st5 = Step("Load", "the map One logged back into is a new one, built from the save (the load marker reads 0)", a, c, control=True)
    add("lk-blackwald-restart", "Lord-Blackwald", "Lower Karazhan Halls: Lord Blackwald II's return -- a fresh instance, a reload, the dead champion's Apprentices (B10, B11, R8, I1)",
        finish(setup, [st1, st2, st3, st4, st5]), 270,
        ["Measures B10, B11, R8, I1 (D8, D9, D22). NEEDS `Instance.UnloadDelay <= %d` in the world's mangosd.conf (a lab conf value, set on w1 and w2; "
         "release default 1800000). A card cannot restart a world (a `server` restart belongs to the dispatcher), and needs none: a "
         "map unloaded while One is out and built again from the save at his return runs the same Load and first update as a boot. One's `relog` "
         "of %d s is that wait. The load marker (slot %d = 1 before the logout, 0 in a new map on both worlds) is read by the last, control step: a "
         "map that did not unload makes the card cannot judge, never red. No global state: the card runs beside others on its world, in its own "
         "instance. Step Fresh: no Blackwald in a new instance (B11). Step Back: one Blackwald create and no second (on w2 the hook row 6120433 / "
         "condition 532007 is not there, so this reads the C++ alone: 7.2). Step Apprentices: the C++ summons two Apprentices for the dead champion "
         "(module defect 1; the rows follow it, 7.1)."
         % (RELOAD_UNLOAD_DELAY_MS, RELOAD_AWAY, MARK_SLOT)])


# ---------------------------------------------------------------- Clawlord Howlfang

def card_howlfang():
    setup = solo_setup("Setup: a new instance at Clawlord Howlfang, the world proof (W2)", HOW_G, HOW)
    tl = TL("trtA", "k", anchor=(att(HOW_E), "wire", "pw"))
    a1, c1 = slot_read(2, "d2", 1, "H1 (`bh:35-42`): `.debug instancedata 2` = 1 (IN_PROGRESS) once he fights", tl, 5)
    c = [prem_att(HOW_E),
         E(Y_HOW_AGGRO, "chat", after="pw", before=tl.m(1.5), mn=1, quote="H1 (`bh:35-42` / 6122301): his aggro yell (60415) at his attack start"), c1,
         W(tl, starts(57083, HOW_E), 1, 3.5, "H2 (`bh:71-77` / 6122306): Terrifying Presence 57083 on himself at a+2", mn=1),
         W(tl, starts(57083, HOW_E), 10, 20, "H2 (D15): then each second: eight to thirteen casts over a+10..a+20 (the rows' 500 ms tick may fire fewer or more)", mn=8, mx=13),
         W(tl, starts(57076, HOW_E), 7, 11.5, "H3 (`bh:79-88` / 6122307): Slavering Bite 57076 at a random player in melee at 8-10 s", mn=1),
         W(tl, starts(57084, HOW_E), 49, 51.5, "H4 (`bh:90-96` / 6122308): Shadowbane Curse 57084 on himself at a+50", mn=1),
         F(Y_HOW_HALF, "chat", after="pw", within=52, quote="H5 (`bh:58-63`): no 50 % line before his health is pushed")]
    tl.do(52, [])
    a = pull_boss(HOW_E, HOW, HOW_G) + tl.acts() + stop_melee()
    st1 = Step("Fight", "One holds melee on Clawlord Howlfang for 52 s: his yell, Terrifying Presence each second, the bite, the curse", a, c)
    # the 50 % line (H5)
    a = push_to(HOW, 49, mk="p1", dmg=30000, pre="pp") + [w(1.5), mark("pe")]
    c = [E(Y_HOW_HALF, "chat", after="pp", before="pe", mn=1, mx=1, quote="H5 (`bh:58-63` / 6122304, D10): the 50 % line (60416), once, as his health crosses 50 %")]
    st2 = Step("Half", "Howlfang's health is pushed under 50 %: his line comes", a, c)
    # Bloodfrenzy (H6)
    a = push_to(HOW, 29, mk="q1", dmg=30000, pre="qp") + [w(1.5), mark("qe"), w(10), mark("qe2")]
    c = [E(starts(57082, HOW_E), "wire", after="qp", before="qe2", mn=1, mx=1,
           quote="H6 (`bh:65-69` / 6122305, D10): Bloodfrenzy 57082 once as his health crosses 30 % (a cast, one only to q+10)"),
         E("aura+ %d 57082" % HOW_E, "wire", after="qp", before="qe2", mn=1, quote="H6: the aura is on him")]
    st3 = Step("Frenzy", "Howlfang's health is pushed under 30 %: Bloodfrenzy, once", a, c)
    # his evade: One 55 yd off (H8)
    a = [mark("mv"), say(".gm on", "FALLBACK: GM for the hop"), w(0.5)] + hop_to(HOW_FAR_G, "One 55 yd from Howlfang (his leash is 50), beside a Darkcaster spawn", wait=2) + [
        w(25), mark("ev"), say(".debug instancedata 2", "FALLBACK, a GM read: slot 2"), w(2)]
    c = [E("hp+ %d 250981/250981" % HOW_E, "wire", after="mv", within=28, mn=1,
           quote="H8 (`bh:23-33` / 6122303): One 55 yd off: the leash check (3 s) ends the fight and he heals to full (the old card's 28 s window)"),
         E("Instance data 2 = 0", "chat", after="ev", within=5, mn=1, quote="H8: slot 2 back to 0 after the evade")]
    st4 = Step("Leash", "One stands 55 yd from Howlfang: he evades, slot 2 back to 0", a, c)
    # the pull again, dead (H7)
    a = pull_gen(hop_guid(HOW_G), HOW_E, HOW, pw="pw5", am="a5", tv="trtA5") + [
        gm_kill(HOW, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"), w(1.5),
        mark("sl"), say(".debug instancedata 2", "FALLBACK, a GM read: slot 2"), w(2)]
    c = [E(att(HOW_E), "wire", after="pw5", within=30, mn=1, premise=True, quote="he attacks One again (the pull); otherwise cannot judge"),
         E(Y_HOW_DEATH, "chat", after="pw5", before="sl", mn=1, quote="H7 (`bh:44-51` / 6122302): his death yell (60417)"),
         E("Instance data 2 = 3", "chat", after="sl", within=5, mn=1, quote="H7: slot 2 DONE (3)")]
    st5 = Step("Death", "One pulls Clawlord Howlfang again and kills him: his yell, slot 2 done", a, c)
    add("lk-howlfang", "Clawlord-Howlfang", "Lower Karazhan Halls: Clawlord Howlfang -- Terrifying Presence, the bite, the 50 % line, Bloodfrenzy, his evade, his death (H1-H8)",
        finish(setup, [st1, st2, st3, st4, st5]), 190,
        ["Measures W2, H1-H8 (D10, D15). The first step reads his timers from his attack start; the pushes are One's GM hits in the spell form, a hit a "
         "second, and the 50 % line and Bloodfrenzy are read inside the push (a phase line comes at the crossing, a hit before the loop's own read). "
         "Terrifying Presence is a count. The leash: One hops 55 yd away (a spawn of the Shadowbane Darkcaster on his level); his leash is 50 and the "
         "evade is read as his full health within 28 s. Whether he walks off with One's hit rate is not read."])


# ---------------------------------------------------------------- Grizikil

def card_grizikil():
    setup = solo_setup("Setup: a new instance at Grizikil, the world proof (W2)", GRI_G, GRI)
    tl = TL("trtA", "k", anchor=(att(GRI_E), "wire", "pw"))
    a1, c1 = slot_read(3, "d3", 1, "Z1 (`bz:34-50`): `.debug instancedata 3` = 1 (IN_PROGRESS) once he fights", tl, 6)
    c = [prem_att(GRI_E),
         E(Y_GRI_AGGRO, "chat", after="pw", before=tl.m(1.5), mn=1, quote="Z1 (`bz:34-50` / 6122401): his aggro yell (60409) at his attack start"), c1,
         E("attack start by 61195 on ", "wire", after="pw", within=45, mn=1, any_=["attack start by 61196 on ", "attack start by 61197 on "],
           quote="Z1 (`bz:39-46`, D18 / 6122430): every Grellkin within 190 yd is in zone combat and comes: one of them attacks One (the far Grellkin is out of "
                 "reach of a Lua read, so the come is the proof)"),
         W(tl, starts(57094, GRI_E), 1, 3.5, "Z2 (`bz:73-79` / 6122405): Grellkin Fireball 57094 at his victim at a+2", mn=1),
         W(tl, starts(57094, GRI_E), 1, 12, "Z2: then every 4-6 s: at least two Fireballs in a+1..a+12 (a cast: counted)", mn=2),
         W(tl, starts(57093, GRI_E), 14, 16.5, "Z3 (`bz:81-90` / 6122406): Grellkin Rain of Fire 57093 at a random player at a+15", mn=1),
         W(tl, starts(57091, GRI_E), 29, 35.5, "Z4 (`bz:92-98` / 6122407, D11): Flamewave 57091 on himself, due at a+30 and cast at the first update free of a "
           "Rain of Fire (3 s cast) and a Fireball (1.5 s), which come before it in UpdateAI (`bz:73-98`)", mn=1),
         F(Y_GRI_HALF, "chat", after="pw", within=34, quote="Z5 (`bz:66-71`): no 50 % line before his health is pushed")]
    tl.do(34, [])
    a = pull_boss(GRI_E, GRI, GRI_G) + tl.acts() + stop_melee()
    st1 = Step("Fight", "One holds melee on Grizikil for 34 s: his yell, the Grellkin come, Fireball, Rain of Fire, Flamewave", a, c)
    a = push_to(GRI, 49, mk="p1", dmg=30000, pre="pp") + [w(1.5), mark("pe")]
    c = [E(Y_GRI_HALF, "chat", after="pp", before="pe", mn=1, mx=1, quote="Z5 (`bz:66-71` / 6122404, D10): the 50 % line (60410), once, as his health crosses 50 %")]
    st2 = Step("Half", "Grizikil's health is pushed under 50 %: his line comes", a, c)
    x, y, z = GRI_LEASH
    a = [mark("mv"), say(".gm on", "FALLBACK: GM for the hop"), w(0.5), say(FLOOR.go(532, x, y, z, "a Grellkin spawn 95 yd from Grizikil"),
                                                                       "FALLBACK: One 95 yd from Grizikil (the old card's leash move; his leash is 50)"), w(25),
         mark("ev"), say(".debug instancedata 3", "FALLBACK, a GM read: slot 3"), w(2)] + hop_guid(GRI_G, wait=4) + [
         pick(GRI, every=0.5, mx=16), w(0.5), mark("hb"), lua(GRI_FULL, "Z7: his health against his maximum, beside him again"), w(1)]
    c = [E("gri=full", "lua", after="hb", within=4, mn=1,
           quote="Z7 (`bz:23-32`, D21 / 6122403): One 95 yd off: the leash ends the fight (slot 3 back to 0) and he heals to full from below 49 %; the "
                 "wire writes no health line beyond 60 yd and he is not made again on the hop back, so the full health is read on the client beside him"),
         E("Instance data 3 = 0", "chat", after="ev", within=5, mn=1, quote="Z7: slot 3 back to 0 after the evade")]
    st3 = Step("Leash", "One stands 95 yd from Grizikil: he evades, slot 3 back to 0", a, c)
    a = pull_gen(hop_guid(GRI_G), GRI_E, GRI, pw="pw4", am="a4", tv="trtA4") + [
        gm_kill(GRI, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"), w(1.5),
        mark("sl"), say(".debug instancedata 3", "FALLBACK, a GM read: slot 3"), w(2)]
    c = [E(att(GRI_E), "wire", after="pw4", within=30, mn=1, premise=True, quote="he attacks One again (the pull); otherwise cannot judge"),
         E(Y_GRI_DEATH, "chat", after="pw4", before="sl", mn=1, quote="Z6 (`bz:52-59` / 6122402): his death yell (60411)"),
         E("Instance data 3 = 3", "chat", after="sl", within=5, mn=1, quote="Z6: slot 3 DONE (3)")]
    st4 = Step("Death", "One pulls Grizikil again and kills him: his yell, slot 3 done", a, c)
    add("lk-grizikil", "Grizikil", "Lower Karazhan Halls: Grizikil -- the Grellkin come, Fireball, Rain of Fire, Flamewave, the 50 % line, the leash, his death (Z1-Z7)",
        finish(setup, [st1, st2, st3, st4]), 170,
        ["Measures W2, Z1-Z7 (D10, D11, D18, D21). He pulls every living Grellkin within 190 yd (40 spawns): One is god, the card does not kill them. The "
         "Grellkin's zone combat is read as one of them attacking One (their far spawns are out of reach of a Lua read). The leash move is the old card's "
         "(a Grellkin spawn 95 yd away, 63 yd was a14's failed first try)."])



# ---------------------------------------------------------------- Moroes

GOSSIP = ("local a = GetGossipOptions() return '%s gossip=' .. (GossipFrame:IsVisible() and 'yes' or 'no') .. ' opt=' .. tostring(a)")
WAIT_GOSSIP = until("return GossipFrame:IsVisible() and true or false", every=1, mx=6)


def mo_slots(n):
    a = []
    for i in range(n):
        a += [say(".debug instancedata %d 3" % i, "FALLBACK: slot %d done (a boss before Moroes: the gate's cited prerequisite)" % i), w(1)]
    return a


def click_read(tag, mk):
    return [say(".gm off", "One is a player for the click"), w(1), say(".gm visible on"), w(0.5), mark(mk), A({"click": MOR_G}, "One right-clicks Moroes (a player's click)"), WAIT_GOSSIP, w(0.5), lua(GOSSIP % tag, "the gossip window's options")]


def mor_take(g, tag):
    """One a player, the click, the read, the choice: his fight begins at the mark g + 'g'."""
    return [say(".gm off", "One is a player for the challenge"), w(1), say(".gm visible on"), w(0.5)] + click_read(tag, g) + [
        mark(g + "g"), lua("SelectGossipOption(1) return 'sel'", "One takes the challenge"), w(2), pick(MOR, every=0.5, mx=16), w(0.5), FACE]


def mor_prem(g, tag):
    return [E(att(MOR_E), "wire", after=g + "g", within=20, mn=1, premise=True, quote="the challenge made him attack One; otherwise cannot judge"),
            E("%s gossip=yes opt=%s" % (tag, OPTION), "lua", after=g, within=12, mn=1, premise=True,
              quote="M2: with the four bosses done the option is on his menu; otherwise the challenge cannot be taken")]


def mor_setup(pre_out=()):
    return solo_setup("Setup: a new instance at Moroes, the world proof (W2)", MOR_G, MOR, pre_out=pre_out)


def card_moroes_gate():
    setup = mor_setup()
    a = [mark("gs")] + mo_slots(3) + [say(".debug instancedata 3", "FALLBACK, a GM read: slot 3 (still 0)"), w(1.5)] + click_read("g0", "g0") + [
        lua("CloseGossip() return 'closed'", "the window closes"), w(1)]
    c = [E("g0 gossip=yes opt=nil", "lua", after="g0", within=12, mn=1,
           quote="M1 (`bm:534-563` / gossip menu 6122500): with slots 0-2 done and slot 3 not, the gossip window opens with no option (GetGossipOptions() = nil)"),
         E("Instance data 3 = 0", "chat", after="gs", within=15, mn=1, premise=True, quote="slot 3 is not done; otherwise M1 cannot be judged")]
    st1 = Step("Gate", "Slots 0-2 are done and slot 3 is not: Moroes's menu has no option", a, c)
    a = [say(".debug instancedata 3 3", "FALLBACK: slot 3 done"), w(1), mark("s3"), say(".debug instancedata 3", "FALLBACK, a GM read: slot 3"), w(1.5),
         say(".gm off", "One is a player for the challenge"), w(1), say(".gm visible on"), w(0.5)] + click_read("g1", "g1") + [
        mark("g"), lua("SelectGossipOption(1) return 'sel'", "One takes the challenge"), w(2), pick(MOR, every=0.5, mx=16), w(0.5),
        lua("return 'ca=' .. tostring(UnitCanAttack('player', 'target'))", "the challenge turned his faction"), w(8)]
    c = [E("Instance data 3 = 3", "chat", after="s3", within=5, mn=1, premise=True, quote="slot 3 is done; otherwise M2 cannot be judged"),
         E("g1 gossip=yes opt=%s" % OPTION, "lua", after="g1", within=12, mn=1,
           quote="M2 (`bm:543-547` / 6122500, condition 532004): with the four bosses done his menu holds the option \"%s\"" % OPTION),
         E(Y_MOR_CHALLENGE, "chat", after="g", within=4, mn=1, quote="M3 (`bm:515-532` / 6122530): the challenge yell (60402) as One takes it"),
         E("sound music 60418", "wire", after="g", within=6, mn=1, quote="M3: his music 60418 on the wire (a14 Krok 3's line; the log proves the command, not the hearing)"),
         E("ca=1", "lua", after="g", within=12, mn=1, quote="M3 (`bm:125-138`): after the challenge he can be attacked (UnitCanAttack = 1)"),
         E(att(MOR_E), "wire", after="g", within=14, mn=1, quote="M3: One is in his fight (his attack start, zone combat)")]
    st2 = Step("Challenge", "All four bosses are done: the option is on the menu, One takes the challenge, Moroes yells and fights", a, c)
    add("lk-moroes-gate", "Moroes", "Lower Karazhan Halls: Moroes's gate and challenge -- no option with three bosses, the option with four, the challenge (M1-M3)",
        finish(setup, [st1, st2]), 80,
        ["Measures W2, M1-M3. The four slots before Moroes are set by GM (M1's cited prerequisite; lk-loot plays the same gate by real kills). The gossip is a "
         "player's click on him (`click`), read by `GetGossipOptions()`. Moroes is friendly until the challenge: One is a GM until then and a player for the "
         "click, so nothing aggroes; the challenge starts his fight (One is god)."])


def card_moroes():
    setup = mor_setup(pre_out=pre_out_bots(["Two"]))
    party = party_step(["Two"])
    tl = TL("trtA", "k", anchor=(att(MOR_E), "wire", "g1g"), keep=MOR)
    a1, c1 = slot_read(4, "d4", 1, "M4 (`bm:116-123` / 6122501): `.debug instancedata 4` = 1 (IN_PROGRESS) once he fights", tl, 6)
    s95 = starts(57095, MOR_E)
    c98 = "spell 57098 by %d hit on " % MOR_E
    c = mor_prem("g1", "ch") + [god_premise("Two"), near_premise("Two"), c1,
         W(tl, s95, 19, 27.5, "M5 (`bm:465-480` / 6122504): Glittering Dust 57095 at his victim at 20-26 s", mn=1),
         W(tl, "aura+ player 57095", 19, 30, "M5: the stun aura on One (his victim)", mn=1),
         E("attack start by %d on player-" % MOR_E, "wire", anchor=s95, anchor_log="wire", after="g1g", plus=0, within=5, mn=1,
           quote="M5 (D16): after the Dust his threat on One is gone: he attacks the second on his list, Two (a bot is `player-`)"),
         W(tl, starts(57096, MOR_E), 14, 19.5, "M6 (`bm:451-463` / 6122505): Smoke Bomb 57096 at a random player at 15-18 s", mn=1),
         W(tl, c98, 6, 14.5, "M7 (`bm:219-234` / 6122506): the kick's turn at a random player in melee at 7-13 s, read by its Concussion 57098 "
           "(triggered on the pick once DoCastSpellIfCan answers CAST_OK; a kick at a player he does not face is refused by the spell's facing check "
           "and sends no start, while the module's timer resets)", mn=1),
         E(" 57098 x1 [", "wire", anchor=c98, anchor_log="wire", after="g1g", plus=0, within=1, mn=1,
           quote="M8 (`bm:228` / 6122506): Agonizing Concussion 57098 on the kick's pick at the kick's turn, as an aura (`aura+ <who> 57098 x1 [`) on the hit's target "
                 "(One or a bot) within 1 s of its hit"),
         E("Target unit has ", "chat", after="ua", before="ul", mn=1, premise=True,
           quote="the list said with the `.unaura` answered; otherwise M9 cannot be judged"),
         F("id: 9617 eff: ", "chat", after="ua", before="ul", premise=True,
           quote="the `.unaura` took 9617 off him: the list said in the same breath, handled in the same server update, does not name it; otherwise M9 cannot be judged"),
         E("id: 9617 eff: ", "chat", after="ul", within=1.5, mn=1,
           quote="M9 (`bm:210-213`, D13 / 5320104): the Ghost Visual 9617 taken off him mid-fight is on him again 1.2 s later: `.list auras` names it "
                 "(the wire shows neither the removal nor the re-add: both land in one server update)")]
    tl.do(10, [pick(MOR, every=0.5, mx=16), w(0.5), mark("ua"),
               lua("SendChatMessage('.unaura 9617', 'SAY') SendChatMessage('.list auras', 'SAY') return 'm9 unaura'",
                   "FALLBACK: the Ghost Visual taken off Moroes (his server selection) and his auras listed in the same breath; the module and the rows put it back"),
               w(1.2), mark("ul"), say(".list auras", "FALLBACK, a GM read: his auras as the server holds them 1.2 s after the `.unaura`"), w(1)])
    tl.do(30, [])
    a = mo_slots(4) + join_acts(["Two"], role="dps", attack=False) + mor_take("g1", "ch") + [
        say(".bot attack Two", "the player's own bot command: Two attacks One's target"), w(0.5), stamp("trtA")] + tl.acts() + stop_melee()
    st = Step("Fight", "The four bosses before Moroes are done, Two stands beside One and One takes the challenge: 30 s of the fight with Two", a, c)
    add("lk-moroes", "Moroes", "Lower Karazhan Halls: Moroes -- Glittering Dust and the second target, Smoke Bomb, Shuffle Kick, the Concussion, the Ghost Visual (M4-M9)",
        finish(setup, [party, st]), 120,
        ["Measures M4-M9 (D2, D13, D14, D16). Two is the second on his threat list for Glittering Dust: offline in Stormwind until the fight, then added, grouped "
         "and told to attack once the challenge is taken. One's keep hits (a GM hit a second on the boss) keep One his victim. The stun and the kick's "
         "Concussion are aura lines (triggered casts send no start). The windows are read from his first attack start after the challenge. The Concussion "
         "after a kick that missed (M19) is not read. M9: at 10 s a GM `.unaura 9617` on Moroes with a `.list auras` in the same breath (no 9617: the "
         "removal took), and a second `.list auras` 1.2 s later names 9617 again. Both are server reads: the removal and the re-add land in one "
         "server update, so the wire shows neither."])


def card_moroes_half():
    setup = mor_setup()
    tl = TL("trtQ", "q", anchor=(Y_MOR_HALF, "chat", "pp"))
    a6, c6 = slot_read(4, "d4", 1, "M16 / M18 (`bm:380`, D21): slot 4 is still 1 fifty seconds after the half: he does not evade (the 120 yd leash branch, a14 Krok 3)", tl, 50)
    c = mor_prem("g1", "ch") + [
         E(Y_MOR_HALF, "chat", after="pp", before="pe", mn=1, mx=1, quote="M10 (`bm:382`, `bm:388-395` / 6122509, D10): the half line (60403), once, as his health crosses 50 %"),
         W(tl, starts(57099, MOR_E), 9, 17.5, "M11 (`bm:401-410` / 6122512): Shadow Blast 57099 at a random player 10-16 s after the half", mn=1),
         W(tl, starts(27564, MOR_E), 24, 26.5, "M13 (`bm:420-426` / 6122514): Reflection 27564 on himself 25 s after the half", mn=1),
         W(tl, starts(57100, MOR_E), 34, 49.5, "M12 (`bm:412-418` / 6122513): Moroes Curse 57100 on himself 35-48 s after the half", mn=1),
         W(tl, starts(57097, MOR_E), 0, 45, "M14 (`bm:399`, `bm:482-495` / 6122507, D3): the kick past the half: three to six in q..q+45 (a count, the first gap not read)", mn=3, mx=6),
         c6]
    tl.do(52, [])
    a = mo_slots(4) + mor_take("g1", "ch") + push_to(MOR, 49, mk="p1", dmg=40000, pre="pp") + [stamp("trtQ"), mark("pe")] + tl.acts()
    st = Step("Half", "The challenge is taken and Moroes's health is pushed under 50 %: the half line, Shadow Blast, Reflection, Moroes Curse, the kick; no evade", a, c)
    add("lk-moroes-half", "Moroes", "Lower Karazhan Halls: Moroes past the half -- his line, Shadow Blast, Moroes Curse, Reflection, the kick (M10-M14)",
        finish(setup, [st]), 150,
        ["Measures M10-M14 (D3, D10). One alone takes the challenge and pushes his health under 50 % with GM hits; the windows are read from the half line. "
         "The kick past the half is a count (the rows carry the running kick wait over the half as the C++'s one timer does: D3, R3). Slot 4 = 1 at q+50 is a14 Krok 3's "
         "no-evade clause (the leash's 120 yd branch, M18)."])


def card_moroes_end():
    setup = mor_setup()
    a = mo_slots(4) + mor_take("g1", "ch") + [w(3)]
    st1 = Step("Challenge", "The four bosses before Moroes are done and One takes the challenge: Moroes fights", a, mor_prem("g1", "ch"))
    a = die_acts("gd", "wp") + up_acts(14) + hop_to(MOR_G, "One beside Moroes again, where he stands now", wait=3) + [
        pick(MOR, every=0.5, mx=16), w(0.5), mark("ca"),
        lua("return 'ca2=' .. tostring(UnitCanAttack('player', 'target'))", "after the evade he can no longer be attacked"), w(1),
        mark("ew"), say(".debug instancedata 4", "FALLBACK, a GM read: slot 4"), w(2), say(".gm off", "One is a player for the click"), w(1)] + click_read("g2", "g2") + [
        lua("CloseGossip() return 'closed'"), w(1)]
    c = [god_check("gd")] + die_checks("gd", MOR_E, MOR, "g2+12") + [
         E("ca2=nil", "lua", after="ca", within=4, mn=1, quote="M16 (`bm:48-73`, `bm:125-128`): after the evade his faction is back: he cannot be attacked"),
         E("Instance data 4 = 0", "chat", after="ew", within=5, mn=1, quote="M16 (`bm:48-73` / 6122503): slot 4 back to 0 after the evade"),
         E("g2 gossip=yes opt=%s" % OPTION, "lua", after="g2", within=12, mn=1,
           quote="M16 (`bm:369-375`, D12 / 6122503): the gossip flag comes at the evade on both worlds; read once he stands at home out of combat: the challenge option is on his menu again")]
    st2 = Step("Evade", "One is wiped: Moroes evades, slot 4 back to 0, the challenge is offered again", a, c)
    a = [say(".gm visible on")] + click_read("g3", "g3") + [mark("g3g"), lua("SelectGossipOption(1) return 'sel'", "One takes the challenge again"), w(2),
         gm_kill(MOR, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"), w(1.5),
         mark("sl"), say(".gm on", "FALLBACK: GM for the read"), w(0.5), say(".debug instancedata 4", "FALLBACK, a GM read: slot 4"), w(2)]
    c = [E(Y_MOR_DEATH, "chat", after="g3g", before="sl", mn=1, quote="M15 (`bm:162-169` / 6122502): his death yell (60408)"),
         E("Instance data 4 = 3", "chat", after="sl", within=6, mn=1, quote="M15: slot 4 DONE (3)")]
    st3 = Step("Death", "One takes the challenge again and kills Moroes: his yell, slot 4 done", a, c)
    add("lk-moroes-end", "Moroes", "Lower Karazhan Halls: Moroes's evade and his death (M15, M16)",
        finish(setup, [st1, st2, st3]), 150,
        ["Measures M15, M16 (D12). One takes the challenge alone, dies and is raised: Moroes evades (faction back, slot 4 = 0, the option offered again at "
         "home); then One takes the challenge again and kills him: his yell, slot 4 done. His evade is not a health line (he was never hurt): it is read from "
         "the faction and the slot. D12: the gossip flag comes at the evade on both worlds (R8); the option is still read after he has stood at home for 15 s."],
        god_off=GOD_OFF)


# ---------------------------------------------------------------- the trash

ALPHA_G, GLUT_G = 2574250, 2574221


def card_trash_shadowbane():
    setup = solo_setup("Setup: a new instance at the Shadowbane Alpha, the world proof (W2)", ALPHA_G, "Shadowbane Alpha", extra_chk=[
        E("57078 [", "wire", after="ub", within=60, mn=1, premise=True, quote="T2 (`in:233-265`, `in:247` / 6119110): the Alpha's area aura 57078 stands before the pull; otherwise cannot judge"),
        E("8216 [", "wire", after="ub", within=60, mn=1, premise=True, quote="T5 (`in:801-853` / 6119310): the Ambusher's Stealth 8216 stands before the pull; otherwise cannot judge")])
    tl = TL("trtA", "k", anchor=(att(61191), "wire", "pw"))
    # each member's windows are read from its own attack start: a member that did not join within 10 s of the pull is "cannot judge", not red
    tld, tla, tlr = (TL("trtA", p, anchor=(att(e), "wire", "pw")) for p, e in (("d", 61192), ("m", 61193), ("r", 61194)))
    c = [prem_att(61191)] + [E(att(e), "wire", after="pw", within=10, mn=1, premise=True, quote="the %s joined the Alpha's pack within 10 s of the pull; otherwise cannot judge" % n)
                              for e, n in ((61192, "Darkcaster"), (61193, "Ambusher"), (61194, "Ragefang"))] + [
         W(tl, starts(57079, 61191), 13, 21.5, "T2 (`in:233-265` / 6119101): Shadowbane Roar 57079 at 14-20 s", mn=1),
         W(tld, starts(57080, 61192), 7, 9.5, "T3 (`in:272-304` / 6119201): Darkbolt 57080 of a Darkcaster at 8 s of his own attack start", mn=1),
         W(tla, starts(18106, 61193), 0, 5, "T5 (`in:801-853` / 6119301): Rend 18106 of the Ambusher at 1 s of his own attack start (the upper edge: the 1 s timer, "
           "+1.5 s, and 2 s to run in to melee from up to 14 yd)", mn=1),
         W(tla, "aura+ player 18106", 0, 5.5, "T5: the Rend aura on One", mn=1),
         W(tlr, starts(57081, 61194), 10, 15.5, "T4 (`in:311-348` / 6119401): Claw Flurry 57081 of the Ragefang at 11-14 s of his own attack start", mn=1)]
    tl.do(28, [])
    hop = [say(".gm on", "FALLBACK: GM for the hop"), w(0.5),
           say(FLOOR.go(532, -11011, -1920, 79.5, "beside the Alpha's patrol, 8-14 yd from the camp when he leaves his spawn end"),
               "FALLBACK, setup: One at a fixed spot beside the patrol (`.go creature` lands him wherever the Alpha walks: out of the camp's sight on some tries)"), w(6),
           mark("mw"), wait_for("wire", "move 61191 walk to -10953.7 ", 60, after="mw", c="the Alpha starts his outbound leg: the camp stands 8-14 yd from the spot")]
    a = pull_gen(hop, 61191, "Shadowbane Alpha") + tl.acts() + stop_melee()
    st1 = Step("Pack", "One holds melee on the Shadowbane Alpha's pack for 25 s: Roar, Darkbolt, Rend, Claw Flurry", a, c)
    a = push_to("Shadowbane Ragefang", 29, mk="p1", dmg=4000, pre="rp") + [w(1.5), mark("re")]
    c = [E("aura+ 61194 57082", "wire", after="rp", before="re", mn=1, quote="T4 (`in:311-348` / 6119410, D10): Bloodfrenzy 57082 on a Ragefang as his health crosses 30 %")]
    st2 = Step("Frenzy", "A Ragefang's health is pushed under 30 %: Bloodfrenzy", a, c)
    tl2 = TL("trtB", "g", anchor=(att(61211), "wire", "pw3"))
    c = [E(att(61211), "wire", after="pw3", within=30, mn=1, premise=True, quote="the Glutton attacks One; otherwise cannot judge"),
         W(tl2, starts(57076, 61211), 11, 16.5, "T1 (`in:145-187` / 6121101): Slavering Bite 57076 at 12-15 s", mn=1),
         W(tl2, starts(57077, 61211), 14, 26.5, "T1 (`in:145-187` / 6121102): Devouring Hunger 57077 at 15-25 s", mn=1)]
    tl2.do(27, [])
    a = pull_gen(hop_guid(GLUT_G), 61211, "Shadowbane Glutton", pw="pw3", am="a3", tv="trtB") + tl2.acts() + stop_melee()
    st3 = Step("Glutton", "One holds melee on the Shadowbane Glutton for 27 s: Slavering Bite, Devouring Hunger", a, c)
    add("lk-trash-shadowbane", "_dungeon", "Lower Karazhan Halls: the Shadowbane trash -- Alpha, Darkcaster, Ambusher, Ragefang, Glutton (T1-T5)",
        finish(setup, [st1, st2, st3]), 100,
        ["Measures T1-T5 (D10). The pack at the Alpha is pulled from a fixed spot as the Alpha starts his outbound leg (the camp is then 8-14 yd from One); each member's windows are read from its own attack start. "
         "The Alpha's aura and the Ambusher's Stealth are read as auras on the create lines (a triggered cast has no start); the Ragefang's Bloodfrenzy as its aura "
         "when his health is pushed to 29 %. The Glutton is pulled on its own after."],
        lead="One")


def card_trash_grellkin():
    setup = solo_setup("Setup: a new instance at a Grellkin Shadow Weaver 320 yd from Grizikil, the world proof (W2)", 2574387, "Grellkin Shadow Weaver")
    tl = TL("trtA", "k", anchor=(att(61195), "wire", "pw"))
    c = [prem_att(61195),
         W(tl, starts(57080, 61195), 1, 7, "T6 (`in:860-905` / 6119502): Darkbolt 57080 at 2-4 s (the upper edge moved out for the pack's join)", mn=1),
         W(tl, starts(17682, 61195), 5, 12, "T6 (`in:860-905` / 6119501): Drain Mana 17682 at a random mana player (Pali) at 6-9 s", mn=1)]
    tl.do(14, [])
    a = pull_boss(61195, "Grellkin Shadow Weaver", 2574387) + tl.acts() + stop_melee()
    st1 = Step("Weaver", "The lead holds melee on the Grellkin Shadow Weaver: Darkbolt and Drain Mana", a, c)
    tl2 = TL("trtB", "c", anchor=(att(61196), "wire", "pw2"))
    c = [E(att(61196), "wire", after="pw2", within=30, mn=1, premise=True, quote="the Primalist attacks the lead; otherwise cannot judge"),
         W(tl2, starts(57087, 61196), 0, 5, "T7 (`in:912-975` / 6119601): Earthshield 57087 on a friend at 1-2 s (a retry at 500 ms)", mn=1),
         W(tl2, "aura+ 61195 57087", 0, 12, "T7: the Earthshield is on a Grellkin", mn=1, any_=["aura+ 61196 57087", "aura+ 61197 57087"]),
         W(tl2, starts(23115, 61196), 2, 9, "T7 (6119602): Frost Shock 23115 at 3-5 s", mn=1),
         W(tl2, starts(57088, 61196), 24, 29.5, "T7 (6119603): Lightning Storm 57088 at 25 s", mn=1),
         W(tl2, starts(57089, 61197), 0, 6.5, "T8 (`in:982-1035` / 6119702): Grellfire 57089 at 1-3 s", mn=1)]
    tl2.do(30, [])
    a = pull_gen(hop_guid(2574329), 61196, "Grellkin Primalist", pw="pw2", am="a2", tv="trtB") + tl2.acts() + stop_melee()
    st2 = Step("Casters", "The lead holds melee on the Grellkin Primalist and Channeler: Earthshield, Frost Shock, Lightning Storm, Grellfire", a, c)
    a = push_to("Grellkin Shadow Weaver", 60, mk="p1", dmg=4000, pre="hp") + [w(10), mark("he")]
    c = [E(starts(57090, 61197), "wire", after="hp", before="he", mn=1, quote="T8 (`in:982-1035` / 6119701): Grellkin Heal 57090 of the Channeler once a Grellkin is hurt (pushed to 60 %)")]
    st3 = Step("Heal", "A Grellkin is pushed to 60 %: the Channeler heals", a, c)
    # The pack holds two Channelers and both heal (`in:971-1024`, a Heal at every 9-11 s on a friend under 70 %). The second one (spawn 2574369) is killed
    # first, so only the measured Channeler can heal. His health is then set to its full 20908 and cut to 2908 (13.9 %) in one breath right after one of his
    # own Grellfires lands: a Grellfire is a 6.05 s cast and the next is at least 1.95 s after its hit, so the shield is not refused by a cast in progress.
    # His one possible self-heal (5800-6200) leaves him under 50 %. A refused shield (a cast in progress) does not set `shielded` (`in:1016-1020`: only
    # CAST_OK does), so the next update tries again: the shield follows the casts he is in (his order is heal, Grellfire, shield). `.modify hp` sets the health and the maximum both.
    a2 = [A({"click": CHN2_G}, "One selects the pack's second Channeler (a click sets the server's selection; the waits after it let it land)"), w(0.7), mark("k2"),
          lua("if UnitName('target') == 'Grellkin Channeler' then SendChatMessage('.die', 'SAY') end return 'k2 ' .. tostring(UnitName('target'))",
              "FALLBACK: the second Channeler killed by `.die` on the server's selection (the raid's damage), so only one Channeler can heal; not a `.damage`, so the click's swing on a Channeler still running in is no judged fight"),
          mark("kd"), w(1.5)]
    c2 = [E("k2 Grellkin Channeler", "lua", after="k2", within=3, mn=1, premise=True,
            quote="the second Channeler is the selection when the kill is said; otherwise the kill hit nobody and both Channelers heal"),
          F("start 57090 by 61197 at 61197 [%s" % CHN2_HEX, "wire", after="kd", within=1.5, premise=True,
            any_=["start 57089 by 61197 at player [%s" % CHN2_HEX],
            quote="the second Channeler casts neither a Heal nor a Grellfire after the kill: only the measured Channeler can heal; otherwise cannot judge")]
    st_second = Step("Second", "The pack's second Channeler is killed, so only the measured one can heal", a2, c2)
    a = [mark("sh"),
         A({"click": CHN_G}, "One selects the measured Channeler by his spawn (the server's selection, which `.damage` reads)"), w(0.7),
         A({"melee": True}, "a click on a hostile unit also starts One's swing: the hold is taken so that its end stops the swing (no swing may cut his health before the crossing)")] + stop_melee() + [
        mark("mp"),
        say(".modify mana 5800 5800", "FALLBACK: his mana full again (his template's 5800): the earlier steps' Grellfires and Heals spent it, a dry Channeler casts no Grellfire"),
        w(1),
        say(".modify hp 20908 20908", "FALLBACK: his health full (20908) before the wait, so the crossing's one hp line runs from 20908 (two commands in one breath make one hp line, read from the last look)"),
        w(1), mark("mm"),
        wait_for("wire", "spell 57089 by 61197 hit on player [%s" % CHN_HEX, 45, after="mm", mk="gf",
                 c="a Grellfire of this Channeler has landed: he is free of a cast for 2 s or more")]
    a += [mark("sp"), lua("SendChatMessage('.modify hp 20908 20908', 'SAY') SendChatMessage('%s', 'SAY') return 'cross'" % (GM_HIT % 18000),
                          "FALLBACK: his health set to 20908/20908, then one GM hit of 18000: 2908 (13.9 %), across 50 % in one breath (the raid's damage)"),
          w(10), mark("se")]
    c = [F("start 57090 by 61197 at 61197 [%s" % CHN2_HEX, "wire", after="sh", before="se", premise=True,
           any_=["start 57089 by 61197 at player [%s" % CHN2_HEX],
           quote="the second Channeler casts neither a Heal nor a Grellfire from this step's start to its end: only the measured Channeler can heal; otherwise cannot judge"),
         E("to 5800/5800", "chat", after="mp", within=3, mn=1, premise=True,
           quote="the Channeler's mana is full again (`.modify mana` answers `You changed MANA of <creature> to 5800/5800.`, mangos_string 120); otherwise his Grellfire cannot be waited for"),
         E("HP of <creature> to 20908/20908", "chat", after="sp", within=2, mn=1, premise=True,
           quote="`.modify hp` sets the health and the maximum both and answers `You changed HP of <creature> to 20908/20908.` (mangos_string 118, Commands.cpp:7508); otherwise the cut starts from another level"),
         E("2908/20908 (-18000) [%s]" % CHN_HEX, "wire", after="sp", within=3, mn=1, premise=True,
           quote="the hit lands on the measured Channeler and takes him from 20908 to 2908 (13.9 %); a resisted or missed hit, or another target, cannot judge"),
         F("start 57089 by 61197 at player [%s" % CHN_HEX, "wire", after="gf", before="sp", premise=True,
           quote="no Grellfire start of the Channeler between the Grellfire's hit and the crossing (a cast in progress refuses the shield); otherwise cannot judge"),
         E("aura+ 61197 13874", "wire", after="sp", within=10, mn=1,
           quote="T8 (`in:982-1035` / 6119710, D10, D11): Divine Shield 13874 as his health crosses 50 %: at once, or after the casts he is in, "
                 "since a refused cast leaves `shielded` unset and the next update tries again (`in:1016-1020`); his update order is heal, Grellfire, shield, "
                 "so a self-heal (2.55 s) can be followed by a due Grellfire (6.05 s) before the shield: 8.6 s at most")]
    st4 = Step("Shield", "With the second Channeler dead, the first one's health is cut across 50 % right after his Grellfire: Divine Shield", a, c)
    add("lk-trash-grellkin", "_dungeon", "Lower Karazhan Halls: the Grellkin trash -- Shadow Weaver, Primalist, Channeler (T6-T8)",
        finish(setup, [st1, st2, st3, st_second, st4]), 110,
        ["Measures T6-T8 (D10, D11). The lead is Pali, a mana user (Drain Mana picks a player with mana). The Weaver pack stands 320 yd from Grizikil "
         "(beyond his 190 yd pull); the Primalist's pack (2574329, with a Channeler) stands 127 yd from him and has no Primalist or Channeler farther away: "
         "Grizikil does not see it. The Heal and the Shield are read as the Channeler's start and aura inside a push of a Grellkin's health."],
        lead="Pali", lead_why=PALI_LEAD)


def pull_step(sname, text, g, entry, name, rows, hold, tag):
    """A later step of a trash card: One, a GM again, hops to another unit of the pack's area and pulls that unit itself; the rows are read
    from its own attack start (marks and stamp carry the `tag`, the first pull's carry none)."""
    tl = TL("trtA" + tag, "k" + tag, anchor=(att(entry), "wire", "pw" + tag))
    c = [prem_att(entry, mk_after="pw" + tag)]
    for (txt, lo, hi, q, kw) in rows:
        c.append(W(tl, txt, lo, hi, q, **kw))
    tl.do(hold, [])
    a = [say(".gm on", "FALLBACK: One is a GM again for the hop (the first pack may still stand on him)"), w(0.5)] +         pull_gen(hop_guid(g), entry, name, pw="pw" + tag, am="a" + tag, tv="trtA" + tag) + tl.acts() + stop_melee()
    return Step(sname, text, a, c)


def simple_trash(cid, title, g, entry, name, rows, hold, est, text, header, premise=(), expect_fail=None, quote_key="", more=()):
    setup = solo_setup("Setup: a new instance at %s, the world proof (W2)" % name, g, name, extra_chk=list(premise))
    tl = TL("trtA", "k", anchor=(att(entry), "wire", "pw"))
    c = [prem_att(entry)]
    for (txt, lo, hi, q, kw) in rows:
        c.append(W(tl, txt, lo, hi, q, **kw))
    tl.do(hold, [])
    a = pull_boss(entry, name, g) + tl.acts() + stop_melee()
    st = Step("Fight", text, a, c)
    add(cid, "_dungeon", title, finish(setup, [st] + list(more)), est, header, expect_fail=expect_fail)


def card_trash_shattercage():
    simple_trash("lk-trash-shattercage", "Lower Karazhan Halls: the Shattercage trash -- Spearman and Magiskull (T9, T10)", 2574102, 61198, "Shattercage Spearman",
                 [(starts(57071, 61198), 9, 16.5, "T9 (`in:484-516` / 6119801): Shattercage Impale 57071 at 10-12 s (the upper edge moved out for the join)", {}),
                  (starts(25679, 61199), 7, 16.5, "T10 (`in:523-552` / 6119901): Arcane Explosion 25679 at 8-12 s (the upper edge moved out for the join)", {})],
                 25, 50, "One holds melee on the Shattercage pair for 25 s: Impale and Arcane Explosion",
                 ["Measures T9, T10. The pair stands in a crowd of the Shattercage and Phantom packs: the windows read the card's two entries only."])


def card_trash_phantoms_guard():
    tender = pull_step("Tender", "One pulls the Haunted Stable Tender itself and holds melee for 25 s: the Spectral Steed", 2574095, 61201, "Haunted Stable Tender",
                       [(starts(57070, 61201), 13, 19.5, "T12 (`in:448-477` / 6120101): Call Spectral Steed 57070 at 14-18 s of his own attack start", {}),
                        ("seen 61220 hp", 13, 24, "T12: a Spectral Steed 61220 is made by the call", {})],
                       25, "2")
    simple_trash("lk-trash-phantoms-guard", "Lower Karazhan Halls: the Phantom guards -- Guardsman, Stable Tender, Blacksmith (T11-T13)", 2574080, 61200, "Phantom Guardsman",
                 [("aura+ 61200 2565", 4, 9.5, "T11 (`in:399-441` / 6120001): Shield Block 2565 on himself at 5 s (triggered: no start, the aura line)", {}),
                  ("aura+ player 12493", 13, 24.5, "T11 (6120002): Curse of Weakness 12493 on One at 14-20 s (triggered: the aura line)", {}),
                  (starts(57068, 61202), 5, 13.5, "T13 (`in:355-392` / 6120201): Spectral Armor 57068 on a friend at 6-9 s (the upper edge moved out for the join)",
                   {}),
                  ("aura+ 61200 57068", 5, 16, "T13: the armor is on a phantom", {"any_": ["aura+ 61201 57068", "aura+ 61202 57068", "aura+ 61205 57068"]})],
                 26, 90, "One holds melee on the Phantom guards' pack for 26 s: Shield Block, Curse of Weakness, Spectral Armor",
                 ["Measures T11-T13. The guards' pack holds the Guardsman and the Blacksmith; the Stable Tenders stand 46 yd south in their own pack and do not join it, "
                  "so step Tender pulls the Tender itself (T12). Shield Block and Curse of Weakness are triggered casts: aura lines, never a start."],
                 more=[tender])


def card_trash_phantoms_hall():
    simple_trash("lk-trash-phantoms-hall", "Lower Karazhan Halls: the hall phantoms -- Servant and Cook (T14, T15)", 2574153, 61205, "Phantom Servant",
                 [(starts(57062, 61205), 6, 16.5, "T14 (`in:755-794` / 6120501): Phantom Scream 57062 at 7-12 s (the upper edge moved out for the join)", {}),
                  (starts(57061, 61205), 24, 36.5, "T14 (6120510): The Servant's Curse 57061 once at 25-35 s", {}),
                  ("start 57061 by 61205 at 61205 [0xf13000ef15274749", 24, 60, "T14 (`in:755-794`): and no second Curse from the same Servant (2574153) to a+60: "
                   "each Servant of the pack casts its Curse once (a 3600 s re-arm), so the count is per caster", {"mx": 1}),
                  (starts(20623, 61210), 14, 34.5, "T15 (`in:194-226` / 6121001): Fire Blast 20623 of the Cook at 15-30 s (the upper edge moved out for the join)", {})],
                 60, 100, "One holds melee on the Phantom Servant's pack for 60 s: the Scream, the Curse once, the Cook's Fire Blast",
                 ["Measures T14, T15. The Cook stands 15 yd from the Servant and joins the pull: its Fire Blast is read from the Servant's attack start."])


def card_trash_skitterweb():
    venom = pull_step("Venomfang", "One pulls the Skitterweb Venomfang itself and holds melee for 25 s: Corrosive Bolt and the Volley", 2574163, 61208, "Skitterweb Venomfang",
                      [(starts(56507, 61208), 1, 10, "T18 (`in:667-709` / 6120802): Corrosive Bolt 56507 at 2 s of his own attack start (a cast)", {}),
                       (starts(57063, 61208), 13, 21.5, "T18 (6120801): Brood Venom Volley 57063 at 14-18 s of his own attack start", {})],
                      25, "2")
    simple_trash("lk-trash-skitterweb", "Lower Karazhan Halls: the Skitterweb nest -- Crawler, Darkfang, Venomfang (T16-T18)", 2574162, 61206, "Skitterweb Crawler",
                 [(starts(57056, 61206), 1, 9.5, "T16 (`in:559-588` / 6120601): Leeching Bite 57056 at 2-5 s (the upper edge moved out for the join)", {}),
                  (starts(57058, 61207), 0, 10, "T17 (`in:595-660` / 6120701): Darkfang Venom 57058 at 1 s (a cast; the upper edge moved out for the join)", {}),
                  (starts(57059, 61207), 4, 17.5, "T17 (6120702): Venom Influx 57059 at 5 s, then 12-14 s", {})],
                 30, 90, "One holds melee on the Skitterweb nest for 30 s: Leeching Bite, Darkfang Venom, Venom Influx",
                 ["Measures T16-T18. The Darkfang's Stealth (triggered, T17) is read as an aura on the create line before the pull. The Venomfang stands 17 yd from the "
                  "Crawler, beyond the 10 yd assist, and does not join the nest's pull: step Venomfang pulls it itself (T18)."],
                 premise=[E("8216 [", "wire", after="ub", within=60, mn=1, premise=True, quote="T17 (`in:595-660` / 6120710): a Darkfang's Stealth 8216 stands before the pull; otherwise cannot judge")],
                 more=[venom])


LEAP_E, LEAP = 61209, "Skitterweb Leaper"
LEAP_G1 = 2574164  # the Leaper One fights alone
LEAP_G2 = 2574376  # the Leaper Two holds while One stands off (-10869.6 -1723.68 90.47, facing 2.85)
LEAP_OUT = (-10888.0, -1722.5)  # 18 yd from LEAP_G2 (round 4: the old point's line from his w2 step-out crossed a 20 yd tall object, no line of sight, no leap): out of his melee even after his step-out and Two's pull, on his floor, the line clear from his spawn and both step-outs
LEAP_OUT_Z = FLOOR.z(532, LEAP_OUT[0], LEAP_OUT[1], 90.47, "the walk's end 18 yd from the second Leaper: a standable floor within 2 yd of his spawn z")
TWO_HOLDS = ("local u = trtpm('Two') return 'tt=' .. ((u and UnitIsUnit('targettarget', u)) and 'two' or 'other') .. "
             "' far=' .. (CheckInteractDistance('target', 2) and 'no' or 'yes')")


def card_leaper():
    setup = solo_setup("Setup: a new instance at the Skitterweb Leaper, the world proof (W2)", LEAP_G1, LEAP, pre_out=pre_out_bots(["Two"]))
    party = party_step(["Two"])
    # step 1: One alone in melee (the farthest player on the threat list is One on both worlds)
    tl = TL("trtA", "k", anchor=(att(LEAP_E), "wire", "pw"))
    c = [prem_att(LEAP_E),
         W(tl, starts(57060, LEAP_E), 14, 23.5, "T19 (`in:716-748` / 6120910, D1): Skitter Leap 57060 once at 15-22 s, at One: the farthest player on "
           "his threat list, on both worlds", mn=1)]
    tl.do(25, [])
    a = pull_boss(LEAP_E, LEAP, LEAP_G1) + tl.acts() + stop_melee()
    st1 = Step("Alone", "One alone holds melee on the first Skitterweb Leaper for 25 s: Skitter Leap at him", a, c)
    # step 2: Two holds the second Leaper, One stands off out of melee: both worlds leap at One
    tl = TL("trtA2", "k2", anchor=(att(LEAP_E), "wire", "pw2"))
    tl.do(1, [say(".summon Two", "FALLBACK: the second player stands at One (a bot cannot walk in behind One)"), w(1.5),
              say(".bot follow Two", "the player's own bot command: Two follows again"), w(0.5),
              say(".bot attack Two", "the player's own bot command: Two attacks One's target; his damage takes the Leaper from One"), w(0.5)])
    tl.do(6, [mark("wk"), walk_to(LEAP_OUT[0], LEAP_OUT[1], "One walks 18 yd off, west of the Leaper: out of his melee, still on his list")])
    tl.do(12, [mark("tt"), lua(TWO_HOLDS, "the Leaper's target is Two and One stands beyond 11 yd of him"), w(1), mark("tte"),
               pick(LEAP, every=0.5, mx=4), w(0.5), mark("ls"),
               say(".los", "FALLBACK: a GM read: the server says whether the selected Leaper is in One's line of sight (Commands.cpp:6876)"), w(1), mark("lse")])
    tl.do(25, [])
    c = [prem_att(LEAP_E, mk_after="pw2"), god_premise("Two"), near_premise("Two"),
         E("yd, reached X", "trt", after="wk", within=10, mn=1, premise=True,
           quote="One's walk of 18 yd to the point west of the Leaper was made (a blocked walk stops short and cannot judge the leap); otherwise cannot judge"),
         E("Target is in line of sight.", "chat", after="ls", before="lse", mn=1, premise=True,
           quote="the server's `.los` (Commands.cpp:6876) says the selected Leaper is in One's line of sight; a wall between them stops the C++ and the rows alike (CAST_FAIL_NOT_IN_LOS, "
                 "`Spell::CheckCast`) and no leap can come: then it cannot judge (`Target is NOT in line of sight.` does not contain this text)"),
         E("tt=two far=yes", "lua", after="tt", before="tte", mn=1, premise=True,
           quote="Two holds the Leaper and One stands out of his melee before the leap's window; otherwise cannot judge"),
         W(tl, starts(57060, LEAP_E), 14, 23.5, "T19 (`in:716-748` / 6120910, D1): Skitter Leap 57060 once at 15-22 s at One, the farthest "
           "player on his threat list, on both worlds", mn=1)]
    a = [gm_kill(LEAP, c="FALLBACK: the first Leaper killed by one GM hit (the raid's damage)"), w(1.5), say(".gm on"), w(1)] + \
        join_acts(["Two"], role="dps", attack=False) + [say(".bot stay Two", "the player's own bot command: Two waits here"), w(1)] + \
        hop_to(LEAP_G2, "One, an unseen GM, beside the second Leaper (Two stays at the first)", wait=4) + [
            mark("pw2"), say(".gm off", "One is a player beside the Leaper"), w(1), say(".gm visible on"), w(0.5),
            wait_for("wire", att(LEAP_E), 30, after="pw2", mk="a2", c="his sight takes the player; the mark is his attack start"),
            stamp("trtA2"), pick(LEAP, every=0.5, mx=16)] + tl.acts()
    st2 = Step("Ranged", "Two holds the second Skitterweb Leaper while One stands 18 yd off: Skitter Leap at One on both worlds", a, c)
    add("lk-leaper", "_dungeon", "Lower Karazhan Halls: the Skitterweb Leaper -- Skitter Leap alone in melee and at the player out of melee (T19)",
        finish(setup, [party, st1, st2]), 150,
        ["Measures T19 (D1). Step Alone: with One the only player the leap goes at him on the C++ (the farthest on the threat list); the rows "
         "(6120910, target 35: the farthest player) leap at him too (D1, R1). Step Ranged: Two is grouped "
         "and summoned after One pulls the second Leaper without a swing; Two's damage takes the Leaper and One walks 18 yd off: the farthest player "
         "is One, out of melee, so both worlds leap at him. Two is offline in Stormwind until the second step."])


# ---------------------------------------------------------------- the loot

def card_loot():
    setup = champ_setup("Setup: a new instance at the Dark Rider Champion, the world proof (W2)")
    a = [lua(LUA_LOOT, "the card's item helpers"), SELF, w(0.5), mark("bf"), lua("return 'free=' .. trtfree() .. ' end'", "One's free bag slots"), w(0.5), mark("bfe")]
    c = [E("free=", "lua", after="bf", before="bfe", mn=1, premise=True, any_=["free=%d end" % n for n in range(20, 121)],
           quote="One's bags hold 20 free slots or more, room for six corpses' loot (a full bag leaves items in the corpse); otherwise cannot judge")]
    st0 = Step("Bags", "The bags have room for the loot", a, c, control=True)

    def boss_loot(name, entry, tag, quote_row, where, click, quote_text, passes=5, kills=(), corpse=()):
        a = list(where) + [lua("trtb0 = trtbag() return 'bag0'", "the bag count before the kill"), CLEAR] + list(kills)
        a += [mark("kk" + tag), kill_to_death(name, mk="kd" + tag), w(3), mark("kde" + tag)] + list(corpse)
        a += [say(".gm off", "One is a player for the loot click"), w(1), lua(AUTO_LOOT % ("1", "1"), "auto loot on")]
        a += loot_pass(click, "One right-clicks the corpse") + [mark("l1" + tag)]
        for _ in range(passes):
            a += loot_pass(click, "One right-clicks the corpse", first=False)
        a += [lua(AUTO_LOOT % ("0", "0"), "auto loot back"), lua("return '%s got=' .. (trtbag() - trtb0) .. ' end'" % tag, "the bag delta"), w(1), mark("ge" + tag),
              say(".gm on", "FALLBACK: One is a GM again for the next hop"), w(1)]
        c = [E("hp- %d 0/" % entry, "wire", after="kk" + tag, before="kde" + tag, mn=1, premise=True, quote="%s is dead; otherwise cannot judge" % name),
             E("loot=", "lua", after="kd" + tag, before="l1" + tag, mn=1, any_=["loot=%d:" % n for n in range(1, 21)],
               quote="%s: the corpse's first window holds loot rows (%s)" % (quote_row, quote_text)),
             E("%s got=" % tag, "lua", after="l1" + tag, before="ge" + tag, mn=1, any_=["%s got=%d end" % (tag, n) for n in range(1, 81)],
               quote="%s: One's bags hold more items than before the kill (the loot reached the player)" % quote_row)]
        return a, c

    # the champion's corpse is the one looted: the Apprentices go first, one by one (Blackwald's cited prerequisite)
    pre = [mark("kwc"), gm_kill(APP, c="FALLBACK: one Apprentice killed by one GM hit"), w(1.5),
           gm_kill(APP, c="FALLBACK: the other Apprentice"), w(1.5)]
    a, c = boss_loot(CHA, CHA_E, "ch", "L0 (SHEET 1.13, loot_id 2000242: 560 rows, 184 bonding 0, 12 BoP, 364 BoE)",
                     hop_guid(CHA_G, wait=6), CHA_G, "plain and bind-on-equip rows need no confirm; a bind-on-pickup row takes its own pass", kills=pre,
                     corpse=corpse_hop(CHA_G, "One beside the corpse (the patrolling champion walked on while he died)"))
    st1 = Step("Champion", "One kills the Dark Rider Champion and loots his corpse", a, c)
    a, c = boss_loot(BLK, BLK_E, "bk", "L2 (SHEET 1.13, 31 rows)", hop_point(BLK_POINT, "Blackwald's place on the champion's stair"), BLK,
                     "his own loot window", corpse=hop_point(BLK_POINT, "Blackwald's corpse, where he stands", wait=4))
    st2 = Step("Blackwald", "One kills Lord Blackwald II and loots his corpse", a, c)
    a, c = boss_loot(ARA, ARA_E, "ar", "L1 (SHEET 1.13, 30 rows)", hop_guid(ARA_G, wait=6), ARA_G, "her rows",
                     corpse=corpse_hop(ARA_G, "One beside the corpse"))
    st3 = Step("Araxxna", "One kills Brood Queen Araxxna and loots her corpse", a, c)
    a, c = boss_loot(HOW, HOW_E, "ho", "L3 (SHEET 1.13, 30 rows)", hop_guid(HOW_G, wait=6), HOW_G, "his rows",
                     corpse=corpse_hop(HOW_G, "One beside the corpse"))
    st4 = Step("Howlfang", "One kills Clawlord Howlfang and loots his corpse", a, c)
    a, c = boss_loot(GRI, GRI_E, "gr", "L4 (SHEET 1.13, 29 rows)", hop_guid(GRI_G, wait=6), GRI_G, "his rows",
                     corpse=corpse_hop(GRI_G, "One beside the corpse"))
    st5 = Step("Grizikil", "One kills Grizikil and loots his corpse", a, c)
    # Moroes: the gate by real kills, then the challenge, his death and his loot
    a = hop_guid(MOR_G, wait=6) + click_read("gl", "gl") + [lua("CloseGossip() return 'closed'"), w(1)]
    c = [E("gl gossip=yes opt=%s" % OPTION, "lua", after="gl", within=12, mn=1,
           quote="M2 (`bm:543-547`): with the four bosses killed (slots 0-3 done by the kills above) the option is on his menu")]
    st6 = Step("Gate", "The four bosses before Moroes are dead: the option is on his menu", a, c)
    a = mor_take("gl2", "gl2") + [w(2)]
    a2, c2 = boss_loot(MOR, MOR_E, "mo", "L5 (SHEET 1.13, loot_id 2000244: 38 rows)", a, MOR_G, "his rows", corpse=corpse_hop(MOR_G, "One beside the corpse"))
    st7 = Step("Moroes", "One takes the challenge, kills Moroes and loots his corpse", a2, mor_prem("gl2", "gl2") + c2)
    add("lk-loot", "_dungeon", "Lower Karazhan Halls: the loot of the champion, Blackwald, Araxxna, Howlfang, Grizikil and Moroes (L0-L5)",
        finish(setup, [st0, st1, st2, st3, st4, st5, st6, st7]), 300,
        ["Measures the loot of the halls. One kills each boss in turn by one GM hit and loots the corpse as a player: a pass per bind-on-pickup row "
         "plus a spare. The corpse's window is judged as rows (a first window with rows) and by the bag delta, not by item id. Moroes is reached by the real "
         "kills of the four bosses before him and the challenge. Setup holds the champion's pack; the Apprentices die first (Blackwald's prerequisite)."],
        lead="One")


# ---------------------------------------------------------------- build, render, write

BUILDERS = [card_araxxna, card_araxxna_eggs, card_champion, card_champion_wipe, card_blackwald, card_blackwald_wipe, card_blackwald_restart,
            card_howlfang, card_grizikil, card_moroes_gate, card_moroes, card_moroes_half, card_moroes_end,
            card_trash_shadowbane, card_trash_grellkin, card_trash_shattercage, card_trash_phantoms_guard, card_trash_phantoms_hall,
            card_trash_skitterweb, card_leaper, card_loot]

RELEASE = chr(92).join(["dist", "trt-0.2.1-b0e07d24e-b4fe2e2d05"])


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Lower-Karazhan-Halls/lk_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Lower-Karazhan-Halls/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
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
                 % ", ".join("{ name = %s, role = %s }" % (jstr(n), jstr("dps")) for n in c.companion))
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
    L.append('family = "lk"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Lower-Karazhan-Halls"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-lower-karazhan-halls/",')
    L.append("]")
    L.append("dungeon = %s" % jstr(DISPLAY))
    L.append("depends = [")
    for d in ["core:modules/mod-lower-karazhan-halls/", "rows:lk-rows", "trt:crates/trt/"]:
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
    L.append("map = 532")
    L.append("instanced = true")
    L.append('module = "mod-lower-karazhan-halls"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = %s" % ("true" if "Two" in c.companion else "false"))
    L.append("")
    if c.keep_binds:
        L.append("[setup]")
        L.append("keep_binds = true")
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
