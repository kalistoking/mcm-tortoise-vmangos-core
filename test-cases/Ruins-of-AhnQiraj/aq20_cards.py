import math
import os
import re
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "Ruins-of-AhnQiraj"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Ruins of Ahn'Qiraj"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/Ruins-of-AhnQiraj/aq20_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []

sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "aq20_floor.tsv"), "test-cases/Ruins-of-AhnQiraj/aq20_cards.py", check=CHECK_ONLY)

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
      any_=None, before=None, premise=False, when=None, when_log=None, per_unit=False, per_caster=False):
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
    if per_caster:
        d["per_caster"] = True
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


COMPANIONS = {}
COMPANION_ROLES = {}  # a bot's role by name: the render writes it into `companion`; join_acts takes it per name


def add(*a, **k):
    k.setdefault("companion", COMPANIONS.get(a[0], []))
    CARDS.append(Card(*a, **k))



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


def start_acts(tag=""):
    return [mark("s0" + tag), say(".gm on", "FALLBACK, setup: GM for the hops and the reads"), w(1),
            say(".god on", "One cannot die: the fights are read, not survived"), w(1),
            say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible)"), w(0.5),
            lua(LUA_AQ, "the card's Lua helpers"), lua("return trtwatch()", "the swing watch is armed"), w(0.5)]


def to_outside(pre_out=(), tag=""):
    return list(pre_out) + [say(STREET, "FALLBACK, setup: out of any instance, Silithus before the Ruins' entrance trigger 4008"), w(6),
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


def boss_setup(text, guid, name, pre_out=(), arr=None):
    acts = start_acts() + to_outside(pre_out) + ([mark(arr)] if arr else []) + hop_to(guid, "into a fresh instance at the boss's guid %d" % guid) + ai_read(name)
    return setup_step(text, acts, ai_checks(name))


def pull_boss(entry, name, guid, pw="pw", att_text=None, swing=False):
    # a pathing boss walks off during the setup's reads: One, still an unseen GM, hops to his live spot again right before the pull
    # `att_text`: the pull's own line where the rows send no attack start (Ayamiss's pack, row 1536931 step 3 sends SET_MELEE_ATTACK 0)
    # `swing`: One starts his real auto-attack (a held melee alone keeps the position but never swings: 0 threat)
    out = hop_to(guid, "One beside the boss again, where he stands now", wait=1) + [
        mark(pw), say(".gm off", "One is a player beside the boss"), w(1), say(".gm visible on"), w(0.5),
        wait_for("wire", att_text or att(entry), 30, after=pw, mk="a", c="his sight takes the player; the mark is his attack start"),
        stamp("trtA"), pick(name, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]
    if swing:
        out += [lua("return trtswing()", "One starts his swing (AttackTarget): the hold alone never swings"), SWING_SETTLE]
    return out


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read puts one there
    (its reply lands in chat). One selects himself first: `.gps` reads the selection, and a unit gone in the same tick leaves none."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: One himself (`.gps` reads the selection)"),
            say(".gps", GPS), w(2)]


def rehold(name, why="the player holds melee on him again: a hold never crosses a step"):
    return [pick(name, every=0.5, mx=16), w(0.5), FACE, A({"melee": True}, why)]


def prem_att(entry, mk_after="pw", within=30, att_text=None):
    return E(att(entry), "wire", after=mk_after, within=within, mn=1, premise=True,
             any_=[att(entry), att_text] if att_text else None,
             quote="he attacks One (the pull); otherwise cannot judge")


def stop_melee():
    return [SWING_SETTLE, MELEE_OFF]


def push_to(name, pct, mk=None, dmg=30000, coarse=None, pre=None):
    """His health to below `pct` by GM hits (the spell form), a hit a second. `coarse` = (hit, pct): a bigger hit first, down to that
    percent. When `coarse` is set, its stop must be at least the target plus one coarse hit (100 * hit / max hp) and a margin, so the
    fine loop starts above the target. `pre`: a mark before the first hit. A phase line comes at the crossing, a hit or two before the
    loop's own read says so, so a phase is read from `pre`, never from the loop's mark."""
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


# ---- the bots (Two, Three, Mago): offline until the pull, then added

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


def god_premise(name, tag=""):
    return E("Mode GOD : [ON]", "chat", after="gd_%s%s" % (name, tag), within=4, mn=1, premise=True,
             quote="%s is god after he was added again (`.god on` answers `Mode GOD : [ON]`); otherwise a bot that dies to the pack cannot be judged" % name)


def near_premise(name, tag=""):
    return E("party=%s near=yes" % name, "lua", after="nr%s" % tag, within=5, mn=1, premise=True,
             quote="%s is in the raid and stands beside One after he joined (a raid map takes him only then); otherwise cannot judge" % name)


def bot_role_word(role):
    """The word `.bot role` takes: the module has no `ranged`, a ranged bot is a damage dealer (as the runner's Party step sends it)."""
    return "dps" if role == "ranged" else role


def join_acts(names, role="dps", extra=None, attack=True, tag=""):
    """The bots come in: add, group, revive, role, wait for them beside One, then the player's own attack command. `tag`: a second
    join in one card needs its own marks (`pt`, `gd_<name>`, `nr` would else be set twice)."""
    a = []
    for n in names:
        a += [say(".bot add %s" % n, "FALLBACK: the bot logs in and follows One"), w(1)]
    for n in names:
        a += [say(".bot invite %s" % n, "FALLBACK: the group again, a new bind"), w(2)]
    # `.bot invite` makes a party; a raid map takes a non-GM player only in a raid group (MapManager::CanPlayerEnter), else the bot's summon is rejected
    a += [lua("ConvertToRaid() return 'raid asked'", "FALLBACK: the party becomes a raid, so the bots may enter the raid map"), w(2)]
    a += [mark("pt" + tag)]
    for n in names:
        a += [say(".revive %s" % n, "FALLBACK"), w(0.5),
              say(".bot role %s %s" % (n, bot_role_word(role.get(n, "dps") if isinstance(role, dict) else role)), "FALLBACK: the bot's role"), w(0.5)]
        for cmd in (extra or {}).get(n, []):
            a += [say(cmd % n, "FALLBACK: the bot's strategy"), w(0.5)]
    for n in names:
        a += [until("local u = trtpm('%s') return u ~= nil and CheckInteractDistance(u, 4) ~= nil" % n, every=1, mx=20,
                    c="the wait for %s beside One (the bot follows One once in the world)" % n)]
    for n in names:
        # a bot added again is a fresh, mortal player (`.god on` is a field of the live unit): selected by name, then told `.god on` (the command
        # takes the selected player, else One)
        a += [lua("ClearTarget() TargetByName('%s', true) return 'god pick %s'" % (n, n), "FALLBACK: %s is selected (a GM line's target)" % n),
              w(0.7), mark("gd_%s%s" % (n, tag)),
              until("if UnitName('target') ~= '%s' then ClearTarget() TargetByName('%s', true) return false end SendChatMessage('.god on','SAY') return true" % (n, n),
                    every=0.5, mx=6,
                    c="FALLBACK: %s is god: the line goes out only with him selected (else it would hit One); a target that slipped away is picked again" % n), w(1)]
    a += [mark("nr" + tag)] + [lua(NEAR % (n, n)) for n in names] + [w(1)]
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


# ---------------------------------------------------------------- the raid: places, Lua, texts
STREET = ".go xyz -8370 1500 17 1"  # Silithus before the Ruins' entrance trigger 4008: leaves any instance (z on the floor, lint teleport-floor)
UNBIND = ".instance unbind all"
GM_HIT = ".damage %d 1 585"  # a GM hit in the spell form
GM_KILL = GM_HIT % 3000000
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

LUA_AQ = (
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
    # One kill tick: a fresh selection, then a hit on the living unit of the name; the run ends only once the hit target is dead (two
    # kills back to back would else hit a unit already dying and leave one alive). A hit that shows no death after about 5 s is said
    # again; the selection alternates between the nearest enemy and the name, so a dead unit of the same name does not hold it. A run
    # that finds no living unit of the name in 20 ticks ends.
    "function trtkn(n, cmd) "
    "if trtks then "
    "if UnitName('target') ~= n or UnitIsDead('target') then trtks = nil trtkc = 0 return true end "
    "trtks = trtks + 1 if trtks > 8 then trtks = nil end return false end "
    "if UnitName('target') == n and not UnitIsDead('target') then SendChatMessage(cmd, 'SAY') trtks = 0 return false end "
    "trtkc = (trtkc or 0) + 1 if trtkc > 20 then trtkc = 0 return true end "
    "if math.floor(trtkc / 2) * 2 == trtkc then TargetNearestEnemy() else TargetByName(n, true) end return false end "
    "trtks = nil trtkc = 0 "
    "function trtbag() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtbuff(id) for i = 1, 40 do local _, _, _, _, _, _, _, _, _, sid = UnitBuff('target', i) if sid == id then return true end end return false end "
    "return 'helpers'")

WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: w2, mod-ruins-of-ahnqiraj loaded: the boss, trash and instance scripts) and on a rows "
             "world (rows run: w1, the module not loaded: the rows package of the raid); WINLIMIT: the Windows lab only. The world picks the mode; the "
             "card neither cleans nor switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's unit says the module's class where the "
             "module runs and CreatureEventAI where the rows do). Quote keys: SHEET section 1 row ids (K Kurinnaxx, R Rajaxx, M Moam, I instance).")

TRASH_WHY = ("the card plays in a fresh instance at its subject (a hop lands there); the Setup does only its subject and nothing is cleared: the party "
             "is god, and no window reads an entry but the card's own or one its pack or the boss summons")


def lead_note():
    return ("Lead faction: One (Alliance): SHEET 4 counts the Ruins as Alliance content (lead One).")


GOD_OFF = ("the card judges a wipe: the lead dies (`.die`) so the boss evades; the card puts god mode back on and raises him")


def slot_read(n, mk, v, quote, tl=None, t=None, premise=False):
    acts = [mark(mk), say(".debug instancedata %d" % n, "FALLBACK, a GM read: instance slot %d" % n), w(1.5)]
    chk = E("Instance data %d = %d" % (n, v), "chat", after=mk, within=5, mn=1, quote=quote, premise=premise)
    if tl is not None:
        tl.do(t, acts)
    return acts, chk


def gm_kill(name, mk=None, c=None):
    """One unit of the name killed: a GM hit over its health, said on a fresh selection."""
    return until("return trtkn('%s', '%s')" % (esc(name), GM_KILL), every=0.6, mx=60, mk=mk,
                 c=c or "FALLBACK: one %s killed by one GM hit (one tick selects, the next hits): the raid's damage" % name)


ARMY_NAMES = ["Swarmguard Needler", "Qiraji Warrior", "Colonel Zerran", "Major Yeggeth", "Major Pakkon", "Captain Drenn",
              "Captain Xurrem", "Captain Qeez", "Captain Tuubid"]   # the names of the wave entries (creature_template 15344, 15385-15392)


def clear_army(mk, mke):
    """The raid kills the wave army before Rajaxx. A fast tab pass first: every living hostile in One's tab range except Rajaxx gets one
    GM hit (pick, then hit: the server's selection follows the client's a frame late). The tab pass reaches only 41 yd inside the camera
    (benilla scan.rs), and the wave's knockbacks move One, so a name sweep decides: each of the army's nine names is picked by
    TargetByName (no range; the instance streams 250 yd) and a living one gets one GM hit; after a hit the same name is picked again 6 s
    later (the despawn, so no fresh corpse shadows a living namesake). The sweep ends after two whole rounds in a row with no living army
    unit (a kill resets the count). A live army unit leaving combat while the wave event runs fails Andorov's event, so nobody is evaded
    or leashed."""
    tab = ("if trtAK == 1 then trtAK = 0 "
           "if UnitExists('target') and not UnitIsDead('target') and UnitCanAttack('player', 'target') and UnitName('target') ~= '%s' "
           "then trtAE = 0 SendChatMessage('%s', 'SAY') else trtAE = trtAE + 1 end return trtAE >= 6 end "
           "trtAK = 1 TargetNearestEnemy() return false") % (esc(RAJ), GM_KILL)
    names = ", ".join("'%s'" % esc(n) for n in ARMY_NAMES)
    sweep = ("if trtSP == 2 then if GetTime() - trtST < 6 then return false end trtSP = 0 return false end "
             "local n = trtSN[trtSI] "
             "if trtSP == 0 then ClearTarget() TargetByName(n, true) trtSP = 1 return false end "
             "trtSP = 0 "
             "if UnitName('target') == n and not UnitIsDead('target') and UnitCanAttack('player', 'target') then "
             "SendChatMessage('%s', 'SAY') trtSK = trtSK + 1 trtSR = trtSR + 1 trtST = GetTime() trtSP = 2 return false end "
             "trtSI = trtSI + 1 "
             "if trtSI > table.getn(trtSN) then trtSI = 1 "
             "if trtSR == 0 then trtSZ = trtSZ + 1 else trtSZ = 0 end trtSR = 0 "
             "if trtSZ >= 2 then return true end trtST = GetTime() trtSP = 2 end "
             "return false") % GM_KILL
    return [lua("trtAK = 0 trtAE = 0 ClearTarget() return 'army'", "the clear's counters"), mark(mk),
            until(tab, every=0.6, mx=240,
                  c="FALLBACK, setup: the raid kills the wave army before Rajaxx, one GM hit per unit (the raid's damage), Rajaxx spared"),
            w(6, "Needlers and Warriors despawn after death (C++ ForcedDespawn(3000), in:300-304; rows ~5 s): no fresh corpse is left "
                 "for the sweep's first round"),
            lua("trtSN = {%s} trtSI = 1 trtSP = 0 trtSK = 0 trtSR = 0 trtSZ = 0 trtST = 0 return 'sweep'" % names,
                "the sweep's nine army names and its counters"),
            until(sweep, every=0.6, mx=500,
                  c="FALLBACK, setup: the raid finds the army's last units wherever they stand (by name, any range) and kills them one by "
                    "one; two whole rounds with no living army unit end it"),
            mark(mke),
            lua("return 'army ' .. (((trtSZ or 0) >= 2) and 'clear' or 'left') .. ' swept=' .. (trtSK or 0)", "the clear's end state"),
            lua("ClearTarget() return 'cleared'", "the selection freed for the reads")]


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


def solo_setup(text, guid, name, extra_chk=(), pre_out=(), arr=None):
    st = boss_setup(text, guid, name, pre_out=pre_out, arr=arr)
    st.checks = list(st.checks) + list(extra_chk)
    return st


def pushed(name, pct, pre, mk, extra=None, dmg=30000, coarse=None):
    return push_to(name, pct, mk=mk, dmg=dmg, coarse=coarse, pre=pre)


# ---------------------------------------------------------------- Kurinnaxx
KUR_E = 15348
KUR = "Kurinnaxx"
KUR_G = 90805
KUR_DOOR = 176149
KUR_TRAP = 180647
KUR_WOUND = 25646
KUR_SLASH = 25814
KUR_ENRAGE = 8269


def card_kurinnaxx():
    setup = solo_setup("Setup: a new instance at Kurinnaxx, the world proof (W2)", KUR_G, KUR)
    tl = TL("trtA", "k", anchor=(att(KUR_E), "wire", "pw"))
    # K1 slot 0 in progress; the door stands while he fights (I1); the first trap stands at One's spot at 7 s (K3)
    a1, c1 = slot_read(0, "k1s", 1, "K1 (`bk:79-84`): `.debug instancedata 0` = 1 (IN_PROGRESS) once he fights", tl, 5)
    tl.do(3, [mark("d1"), say(".gobject near 400", "FALLBACK, a GM read: the door 176149 while he fights"), w(2.5), mark("d1e")])
    tl.do(8, [mark("t1"), say(".gobject near 400", "FALLBACK, a GM read: a Sand Trap 180647"), w(2.5), mark("t1e")])
    c = [prem_att(KUR_E), c1,
         E("Found near gameobjects", "chat", after="d1", before="d1e", mn=1, premise=True, quote="the `.gobject near` read answered"),
         E("Entry %d" % KUR_DOOR, "chat", after="d1", within=4, mn=1,
           quote="I1 (`in:476-496, 533-548`): the door 176149 stands while Kurinnaxx fights; otherwise its drop at his death cannot be judged"),
         W(tl, starts(KUR_WOUND, KUR_E), 6, 12, "K2 (`bk:124-130`): Mortal Wound 25646 on his victim once in a+6..a+12 (his 8-10 s timer)", mn=1, mx=1),
         W(tl, starts(KUR_SLASH, KUR_E), 9, 16, "K5 (`bk:148-154`): Wide Slash 25814 once in a+9..a+16 (his first at 10-15 s)", mn=1, mx=1),
         W(tl, "go+ %d " % KUR_TRAP, 6.5, 8.5, "K3 (`bk:134-145` / 1534814): the first Sand Trap 180647 at a+7, at One's spot (he is the only attacker)", mn=1),
         E("Found near gameobjects", "chat", after="t1", before="t1e", mn=1, premise=True, quote="the `.gobject near` read answered"),
         E("Entry %d" % KUR_TRAP, "chat", after="t1", within=4, mn=1,
           quote="K3 (`bk:134-145` / 1534814): a Sand Trap 180647 stands at a random attacker's spot (one every 5.1-7 s, the first at 7 s)")]
    tl.do(20, [])
    a = pull_boss(KUR_E, KUR, KUR_G) + tl.acts() + stop_melee()
    st1 = Step("Fight", "One holds melee on Kurinnaxx for 20 s: Mortal Wound, a Sand Trap, Wide Slash, the door up", a, c)
    # the enrage at 30 %: a GM push to 25 % (the aura line, the cast line and the emote 10645)
    a = push_to(KUR, 25, mk="p1", dmg=30000, pre="pp") + [w(1.5), mark("pe"), w(10), mark("pe2")]
    c = [E("goes into a frenzy!", "chat", after="pp", before="pe", mn=1, mx=1,
           quote="K7 (`bk:118`): the frenzy emote 10645, once"),
         E(starts(KUR_ENRAGE, KUR_E), "wire", after="pp", before="pe2", mn=1, mx=1,
           quote="K7 (`bk:114-121` / HP event 29): Enrage 8269 once as his health crosses 30 %"),
         E("aura+ %d %d" % (KUR_E, KUR_ENRAGE), "wire", after="pp", before="pe", mn=1,
           quote="K7 (`bk:114-121` / HP event 29): Enrage 8269 (the aura) once his health is at or under 30 %")]
    st2 = Step("Enrage", "Kurinnaxx's health is pushed to 25 %: Enrage 8269 lands on him", a, c)
    # the door up before the kill, his death and yell, slot 0 done, the door gone
    a = [mark("d2"), say(".gobject near 400", "FALLBACK, a GM read: the door 176149 before his death"), w(2.5), mark("d2e"),
         gm_kill(KUR, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"), w(1.5)]
    acts, sl_chk = slot_read(0, "sl", 3, "K8 (`bk:86-94`): `.debug instancedata 0` = 3 (DONE) once he is dead")
    a += acts + [mark("d3"), say(".gobject near 400", "FALLBACK, a GM read: the door 176149 after his death"), w(2.5), mark("d3e")]
    c = [E("Found near gameobjects", "chat", after="d2", before="d2e", mn=1, premise=True, quote="the `.gobject near` read answered"),
         E("Entry %d" % KUR_DOOR, "chat", after="d2", within=4, mn=1, premise=True,
           quote="I1 (`in:476-496, 533-548`): the door 176149 still stands before his death; otherwise its drop cannot be judged"),
         E("hp- %d 0/" % KUR_E, "wire", after="dd", within=10, mn=1, quote="K8 (`bk:86-94`): he died (the raid's damage, `.damage`)"),
         E("The walls have been breached!", "chat", after="dd", before="sl", mn=1, mx=1,
           quote="K8 (`bk:91`): text 11720 over the map as Ossirian"),
         sl_chk,
         E("Found near gameobjects", "chat", after="d3", before="d3e", mn=1, premise=True, quote="the `.gobject near` read answered"),
         F("Entry %d" % KUR_DOOR, "chat", after="d3", before="d3e",
           quote="I1 (`in:476-496`): after Kurinnaxx's death the door 176149 is gone")]
    st3 = Step("Death", "One kills Kurinnaxx: slot 0 is done and the door is gone", a, c)
    add("aq20-kurinnaxx", "Kurinnaxx",
        "Ruins of Ahn'Qiraj: Kurinnaxx -- Mortal Wound, Sand Trap, Wide Slash, Enrage, the door, his death (K1-K3, K5, K7, K8, I1)",
        finish(setup, [st1, st2, st3]), 150,
        ["Measures W2, K1-K3, K5, K7, K8, I1: his AI class, slot 0 in progress, Mortal Wound, a Sand Trap, Wide Slash, Enrage, the door up while "
         "he fights and gone after his death, instance slot 0 done.",
         "The pushes and the kill are One's GM hits in the spell form, standing in for the raid's damage; the windows are his timers from his attack "
         "start and the door and trap are `.gobject near 400` reads.",
         "K4 and K6 are not read: One's melee spot consumes the trap by its charge before the 5 s clean, and Thrash has no line of its own."])


# ---------------------------------------------------------------- Andorov
AND_E = 15471
AND_G = 1242569
AND_ELITE = 15473
AND_GOSSIP = ("local a = GetGossipOptions() return 'andorov gossip=' .. (GossipFrame:IsVisible() and 'yes' or 'no') .. ' opt=' .. tostring(a)")


def andorov_click(mk, why):
    """One, a player, right-clicks Andorov: the options are read once the frame is open. The click needs 5 yd, so the hop onto his live
    spot comes right before it, and the click follows at once: he runs his path at about 8 yd/s (run 1.14286), so a 1 s wait between
    the hop and the click can leave his reach."""
    return [say(".gm off", "One is a player for the click"), w(1), say(".gm visible on"), w(0.5),
            say(".go creature %d" % AND_G, "FALLBACK: onto Andorov's live spot again, right before the click"),
            w(0.5), mark(mk), A({"click": AND_G}, why),
            until("return GossipFrame:IsVisible() and true or false", every=1, mx=6, c="the window opened before its options are read"),
            w(0.5), lua(AND_GOSSIP, "the gossip window's options (the old card's read)")]


def andorov_reclick(mk, why):
    """One has been a player and beside Andorov since step 2: the click without the hop (he starts walking at pick+2, so the click
    lands at ~pick+1.5), then the window's read."""
    return [mark(mk), A({"click": AND_G}, why),
            until("return GossipFrame:IsVisible() and true or false", every=1, mx=6, c="the window opened before its options are read"),
            w(0.5), lua(AND_GOSSIP, "the gossip window's options (the old card's read)")]


def andorov_load_acts():
    """R1: Kurinnaxx's death loads Andorov and his group; he is selected and walks his path."""
    return [gm_kill(KUR, mk="kd", c="FALLBACK: one GM hit over Kurinnaxx's whole health (the raid's damage; the death is read)"),
            stamp("trtK"), w(2), mark("and"),
            say(".go creature %d" % AND_G, "FALLBACK: Andorov and his Elites load beside Kurinnaxx and walk 246 yd to his stop; he is a "
                                            "data-only spawn until the death loads him"),
            w(3), lua("ClearTarget() TargetByName('Lieutenant General Andorov', true) return 'asked'",
                      "FALLBACK: Andorov selected by name (a GM line's target)"),
            w(1), lua("return 'andorov sel=' .. tostring(UnitName('target'))", "his name read off the client's selection: he is on the world"),
            w(2)]


def andorov_offer_acts():
    """R2: his path runs out 37 yd from Kurinnaxx and his menu 6629 offers the one option; slot 1 is still not in progress."""
    a = [hold_until("trtK", 46),
         # his path (~292 yd, ~38 s) ends 37 yd from Kurinnaxx, where his menu turns 6629 (movement script 1547101)
         say(".go creature %d" % AND_G, "FALLBACK: One beside Andorov's live spot, where his path ends"), w(3),
         say(".go creature 1178361", "FALLBACK: One beside the first Wasp of his stop's pack, so the wire's `hp-` line is in range"), w(2),
         gm_kill("Hive'Zara Wasp", mk="tw1", c="FALLBACK: the raid's clearing at Andorov's stop, one by one"),
         say(".go creature 1178362", "FALLBACK: One beside the second Wasp of the pack, in the wire's range"), w(2),
         gm_kill("Hive'Zara Wasp", mk="tw2", c="FALLBACK: the raid's clearing at Andorov's stop, one by one"),
         say(".go creature 1178360", "FALLBACK: One beside the Stinger, in the wire's range"), w(2),
         gm_kill("Hive'Zara Stinger", mk="tw3", c="FALLBACK: the raid's clearing at Andorov's stop, one by one"),
         say(".go creature %d" % AND_G, "FALLBACK: back beside Andorov, the step's own spot"), w(2),
         lua("ClearTarget() TargetByName('Lieutenant General Andorov', true) return 'asked'",
             "FALLBACK: Andorov selected for the `.npc info` read"),
         w(1), mark("nf0"), say(".npc info", "FALLBACK, a GM read: his unit flags before the pick"), w(1.5),
         mark("sl0"), say(".debug instancedata 1", "FALLBACK, a GM read: instance slot 1 before the start"), w(1.5)]
    return a + andorov_click("g0", "One right-clicks Andorov as a player")


def andorov_start_acts(quote=None, premise=False):
    """R3/R5: the pick starts the event (slot 1 in progress, he walks again); the in-progress gossip read follows."""
    a = [mark("pick"), lua("SelectGossipOption(1) return 'picked 1'", "One takes the option: the event starts"),
         w(1), lua("CloseGossip() return 'closed'", "the start's gossip window goes")]
    a += andorov_reclick("g1", "One right-clicks him again, in progress: he starts walking at pick+2, so the click lands before that")
    a += [lua("ClearTarget() TargetByName('Lieutenant General Andorov', true) return 'asked'",
              "FALLBACK: Andorov selected for the `.npc info` read"),
          w(1), mark("nf1"), say(".npc info", "FALLBACK, a GM read: his unit flags and npc flags in progress"), w(1.5), mark("g1e")]
    # he walks off at pick+2 and the window closes beyond about 2.4 yd: wait for his path's end, then read the window there
    a += [wait_for("wire", "move %d run to -8940.0 1551.1" % AND_E, 60, after="g1e", mk="g2w",
                   c="R5: he walks his start path to its end at -8940.0 1551.1 (the wire's run line); the in-progress window is read there, "
                     "out of the walk-away that closes it"),
          w(3)]
    a += andorov_click("g2", "One right-clicks Andorov at his path's end as a player: the in-progress window 7048")
    a += [mark("g2e")]
    acts, sl = slot_read(1, "sl1", 1, quote or "R3 (`base generic 154710`) / R5 (`in:352-370`): the pick starts the event, "
                                                       "`.debug instancedata 1` = 1 (IN_PROGRESS)", premise=premise)
    return a + acts, sl


def kurinnaxx_dead(mk="kd"):
    """Kurinnaxx killed by one GM hit: his death is the Rajaxx event's prerequisite and loads Andorov (`in:498-505`)."""
    return gm_kill(KUR, mk=mk, c="FALLBACK: one GM hit over Kurinnaxx's whole health (the raid's damage; the death is read)")


def card_andorov():
    setup = solo_setup("Setup: a new instance at Kurinnaxx, the world proof (W2)", KUR_G, KUR)
    a = andorov_load_acts()
    c = [E("hp- %d 0/" % KUR_E, "wire", after="kd", within=10, mn=1, premise=True,
           quote="Kurinnaxx died (the card's prerequisite: only his death loads Andorov); otherwise R1 cannot be judged"),
         E("andorov sel=Lieutenant General Andorov", "lua", after="and", within=6, mn=1,
           quote="R1 (`in:498-505`): within 6 s of the hop after Kurinnaxx's death Andorov is on the world and can be selected"),
         E("seen 15473 hp", "wire", after="kd", within=10, mn=1,
           quote="R1 (`in:498-505`): his Kaldorei Elites 15473 load with him (LoadCreatureSpawnWithGroup) beside Kurinnaxx; One sees them "
                 "at the kill, about 2 s before the hop to Andorov"),
         E("move %d run to " % AND_E, "wire", after="and", within=12, mn=1,
           any_=["move %d walk to " % AND_E, "move %d ?run to " % AND_E, "move %d ?walk to " % AND_E],
           quote="R1 (`in:498-505`): he walks his path (the wire's run/walk move line), not stands still where he was loaded")]
    st1 = Step("Load", "Kurinnaxx dies by a GM hit: Andorov and his group load beside him, and they walk 246 yd to his stop", a, c)
    a = andorov_offer_acts()
    c = [E("Instance data 1 = 0", "chat", after="sl0", within=5, mn=1, premise=True,
           quote="R2 (`in:354-358` / movement script 1547101): before the start slot 1 is not in progress; otherwise his offer cannot be judged"),
         E("Unit Flags: 37376.", "chat", after="nf0", within=4, mn=1, premise=True,
           quote="R5 (`in:362`): before the pick his unit flags read 37376 (512 + 4096 + 32768; IMMUNE_TO_NPC is the 512, creature_template "
                 "15471); the judge matches the whole field, so the read is the field; otherwise immunity off cannot be judged"),
         E("hp- 15325 0/", "wire", after="tw1", within=30, mn=2, premise=True,
           quote="R2/R5: the two Hive'Zara Wasps beside his stop are dead (the creature rows 1178361, 1178362); otherwise he may fight them once his immunity goes"),
         E("hp- 15327 0/", "wire", after="tw2", within=30, mn=1, premise=True,
           quote="R2/R5: the Hive'Zara Stinger beside his stop is dead (the creature row 1178360); otherwise he may fight it once his immunity goes"),
         E("andorov gossip=yes opt=Let's find out", "lua", after="g0", within=12, mn=1,
           quote="R2 (`in:354-358` / movement script 1547101 / menu 6629): his menu at the path's end holds one option, \"Let's find out.\" (gossip script 6629 "
                 "starts generic 154710)")]
    st2 = Step("Offer", "One waits out Andorov's path and clicks him as a player: his menu 6629 offers \"Let's find out.\"", a, c)
    a, sl = andorov_start_acts()
    c = [sl,
         E("move %d run to " % AND_E, "wire", after="pick", within=10, mn=1,
           any_=["move %d walk to " % AND_E, "move %d ?run to " % AND_E, "move %d ?walk to " % AND_E],
           quote="R3 (`base generic 154710`): the start releases him to walk his path again (the wire's run/walk move line) within 10 s of the pick"),
         E("when I said I'd kill you last", "chat", after="pick", within=6, mn=1,
           quote="R3 (`base generic 154710`): text 11028 at the start"),
         E("I lied...", "chat", after="pick", within=8, mn=1,
           quote="R3: text 11477, 3 s after the start"),
         E("andorov gossip=yes opt=nil", "lua", after="g2", within=12, mn=1,
           quote="R5 (`in:352-370` / menu 7048): in progress his window opens with no option (GetGossipOptions() = nil), read at his path's "
                 "end because a player's window closes beyond about 2.4 yd (SERVICE_RANGE_SQ, latch.rs) and he walks off at pick+2"),
         E("Unit Flags: 36864.", "chat", after="nf1", within=4, mn=1, any_=["Unit Flags: 561152."],
           quote="R5 (`in:362, 567-575`): in progress the immunity is off (`.npc info` Unit Flags: 36864 = 4096 + 32768, the 512 bit gone; "
                 "in combat the same field reads 561152, 36864 + 0x80000)"),
         E("npcFlags: 1.", "chat", after="nf1", within=4, mn=1,
           quote="R5 (`in:366`): in progress his npc flags are gossip only, no vendor bit"),
         F("attack start by %d " % AND_E, "wire", after="pick", before="g2e", premise=True,
           quote="Andorov did not fight before the in-progress click at his path's end (a creature in combat refuses a gossip, "
                 "Player.cpp:3354); otherwise R5 cannot be judged")]
    st3 = Step("Start", "One takes the option: slot 1 in progress and he walks again; at his path's end the in-progress gossip is empty, his npc flags are gossip only and his immunity is off", a, c)
    add("aq20-andorov", "Rajaxx",
        "Ruins of Ahn'Qiraj: Lieutenant General Andorov -- loaded after Kurinnaxx, the gossip, the start, in progress (R1-R3, R5)",
        finish(setup, [st1, st2, st3]), 170,
        ["Measures W2, R1-R3, R5: Kurinnaxx's death loads Andorov and his group beside him and they walk 246 yd to his stop (R1); his menu "
         "6629 offers \"Let's find out.\" (R2); the option starts the event -- instance slot 1 in progress, his two texts and he walks again "
         "(R3) -- and in progress his gossip is an empty window, his npc flags are gossip only and his immunity is off (R5).",
         "Kurinnaxx's kill is a GM hit in the spell form (the pushes' form), standing in for the raid's damage; the three trash units at "
         "Andorov's stop are killed one by one before the in-progress click (the raid's clearing there), the rest of his path's trash is "
         "left standing (the old card's AoE clear is gone).",
         "Menu 7048 has no option rows (checked on both worlds), so \"gossip 7048\" is read as the empty window. His template has no vendor "
         "bit (npcflag 1), so `npcFlags: 1.` guards a regression only: the vendor bit comes at Rajaxx's death (R14). His unit flags 37376 "
         "(IMMUNE_TO_NPC plus 4096 and 32768) before the pick and 36864 after read the immunity off; `.npc info` prints both."],
        trash_why="the trash at Andorov's stop -- two Hive'Zara Wasps (15325) and a Hive'Zara Stinger (15327) -- is killed one by one "
                  "before the in-progress click: otherwise he fights it once his immunity goes and a creature in combat refuses the gossip "
                  "(Player.cpp:3354); the rest of his path's trash is left standing")


# ---------------------------------------------------------------- Rajaxx
RAJ_E = 15341
RAJ = "General Rajaxx"
RAJ_G = 90871
RAJ_TC = 25599
RAJ_ENRAGE = 8269
TUUBID_E = 15392
TUUBID = "Captain Tuubid"
ZERRAN_E = 15385
ZERRAN = "Colonel Zerran"
YEGGETH_E = 15386
YEGGETH = "Major Yeggeth"
WAVE_ENTRIES = [15344, 15385, 15386, 15387, 15388, 15389, 15390, 15391, 15392]
RAJ_EVADE_YELL = "Run if you want cowards! It will do you no good!"

RAJ_LUA = (
    "function trtrep() for i = GetNumFactions(), 1, -1 do local _, _, _, _, _, _, _, _, h, c = GetFactionInfo(i) if h and c then ExpandFactionHeader(i) end end for i = 1, GetNumFactions() do local n, d, s, mn, mx, v = GetFactionInfo(i) if n == 'Cenarion Circle' then return v end end return -1 end "
    "function trtdelta() local d = trtrep() - TRTR0 local ok = 'no' local ob = {50, 55} for k = 1, 5 do local w = 150 + 45 * k for j = 1, 2 do "
    "if math.abs(d - w - ob[j]) <= 1 then ok = 'yes k=' .. k .. ' kill=' .. ob[j] end end end "
    "return 'rep delta=' .. d .. ' ok=' .. ok end "
    "function trttc() if not TRTK then TRTK = CreateFrame('Frame') TRTK:RegisterEvent('CHAT_MSG_SPELL_CREATURE_VS_SELF_DAMAGE') "
    "TRTK:SetScript('OnEvent', function() local a, b, n = string.find(tostring(arg1), 'Thundercrash %a+ you for (%d+)') "
    "if a then TRTN = tonumber(n) end end) end TRTN = nil return 'tc armed' end "
    "function trttcr() local n = TRTN if not n then return 'tc none ok=no' end local m = UnitHealthMax('player') "
    "return 'tc n=' .. n .. ' max=' .. m .. ' half=' .. ((n >= m * 0.45 and n <= m * 0.55) and 'yes' or 'no') end "
    "return 'rajaxx helpers'")


def card_rajaxx():
    pull_z = FLOOR.floor_of(509, -9137.0, 1599.2, 26.84, "One south of Rajaxx for the pull")
    away_z = FLOOR.floor_of(509, -9038.84, 1554.66, 21.4, "One 40 yd north of Tuubid's spot, out of his reach")
    acts = start_acts() + to_outside() + hop_to(KUR_G, "into a fresh instance at the boss's guid %d" % KUR_G) + ai_read(KUR)
    acts += andorov_load_acts()
    # No pick: the wave chain sits on the gossip start's special path (generic 154710, delay 2 -> 1547103 -> 153911), so a
    # loaded Andorov left at his stop never starts Qeez's wave. His load path (~292 yd, ~38 s) ends at that stop, where the
    # four Elites are posted: 266 yd from Rajaxx, inside the 400 yd R12 counts.
    acts += [wait_for("wire", "move %d run to -8870.7 1648.4" % AND_E, 75, after="and", mk="astop",
                      c="his load path's last leg reaches his stop (the wire's run line; the server sends no stop line); the four Elites "
                        "are sent to their posts there"),
             w(4)]
    acts += [say(".go creature %d" % AND_G, "FALLBACK, setup: One beside Andorov at his stop for the before-read"), w(2),
             lua("ClearTarget() TargetByName('Lieutenant General Andorov', true) return 'asked'",
                 "FALLBACK: Andorov selected for the `.npc info` read"), w(1),
             mark("nfb"), say(".npc info", "FALLBACK, a GM read: his npc flags before Rajaxx's death"), w(1.5)]
    acts += [say(".go creature %d" % RAJ_G, "FALLBACK, setup: One at General Rajaxx's spot, the pull's place"), w(3)]
    # brd's big_hp form: god mode floors every hit at 1 HP (Unit.cpp:918-920), so the Thundercrash ratio needs a large pool;
    # `.modify hp` sets One's maximum and health (fine on One, never on a boss).
    acts += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, setup: One's health buffer for the Thundercrash ratio"), w(1.5),
             mark("hm"), lua("return 'hpmax=' .. UnitHealthMax('player')", "One's maximum health, read back"), w(0.5)]
    acts += [lua(RAJ_LUA, "the card's reputation and combat-log Thundercrash helpers"), w(0.5)]
    chk = ai_checks(KUR) + [
        E("hp- %d 0/" % KUR_E, "wire", after="kd", within=10, mn=1, premise=True,
          quote="Kurinnaxx died (the prerequisite: only his death loads Andorov); otherwise cannot judge"),
        E("andorov sel=Lieutenant General Andorov", "lua", after="and", within=6, mn=1, premise=True,
          quote="Andorov is on the world and selectable after Kurinnaxx's death (`in:498-505`); otherwise cannot judge"),
        E("seen 15473 hp", "wire", after="kd", within=10, mn=1, premise=True,
          quote="his Kaldorei Elites 15473 load with him (`in:498-505`) beside Kurinnaxx and walk to his stop; they are the four helpers "
                "R12 counts"),
        E("move %d run to -8870.7 1648.4" % AND_E, "wire", after="and", within=75, mn=1, premise=True,
          quote="Andorov reached his stop before the pull: his load path's last run line ends there (the server sends no stop line) and the "
                "four Elites are posted beside him, 266 yd from Rajaxx and inside the 400 yd R12 counts; otherwise the helper count cannot "
                "be judged"),
        E("npcFlags: 1.", "chat", after="nfb", within=4, mn=1, premise=True,
          quote="R14: before Rajaxx's death Andorov's npc flags are gossip only (creature_template 15471 npc_flags 1); "
                "otherwise the vendor bit cannot be attributed to his death"),
        E("hpmax=500000", "lua", after="hm", within=3, mn=1, premise=True,
          quote="One has 500000 health (`.modify hp`, read by UnitHealthMax); otherwise the Thundercrash ratio cannot be judged"),
        F("hp- %d 0/" % AND_E, "wire", after="and", before="su", premise=True,
          quote="R12 (`in:588-658`): Andorov is alive from his load to the end of the Setup (he counts in the helpers); otherwise the delta cannot be judged"),
        F("hp- %d 0/" % AND_ELITE, "wire", after="and", before="su", premise=True,
          quote="R12 (`in:588-658`): Andorov's four Kaldorei Elites are alive from load to the end of the Setup (they count in the helpers); "
                "otherwise the delta cannot be judged")]
    setup = setup_step("Setup: a new instance at Kurinnaxx, the world proof (W2), Kurinnaxx dead, Andorov and his Elites loaded and "
                       "left not started at his stop, his npc flags read before, the leader's health buffered, and the leader at "
                       "General Rajaxx", acts, chk)
    # R10 aggro: slot 2 before and after the pull; R11: the first Thundercrash's cast and its damage against One's buffered health
    a = []
    acts, r20 = slot_read(2, "r20", 0, "R10 (`base 1534101`): slot 2 is not started before his aggro (`.debug instancedata 2` = 0)",
                          premise=True)
    a += acts
    acts, r1s = slot_read(1, "r1s", 0, "R4 (`in:159-169`): Andorov is not started before the pull (`.debug instancedata 1` = 0); "
                                       "otherwise his start yells may have been heard before the pull and the count cannot be judged",
                          premise=True)
    a += acts
    a += hop_to(RAJ_G, "One beside the boss again, where he stands now", wait=1) + [
        say(".go xyz -9137.0 1599.2 %s 509" % pull_z,
            "FALLBACK, setup: One 4 yd south of Rajaxx: Thundercrash's knockback (25 yd/s, away from him, Unit.cpp:10751) then "
            "throws One south, where no wave stands; from his own spot it throws One north into Zerran's wave"), w(1),
        mark("pw"), say(".gm off", "One is a player beside the boss"), w(1), say(".gm visible on"), w(0.5),
        wait_for("wire", att(RAJ_E), 30, after="pw", mk="a", c="his sight takes the player; the mark is his attack start"),
        stamp("trtA"), pick(RAJ, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]
    acts, r2s = slot_read(2, "r2s", 1, "R10 (`base 1534101`): his aggro sets instance slot 2 IN_PROGRESS (`.debug instancedata 2` = 1)")
    a += acts
    a += [lua("return trttc()", "R11: the combat log's Thundercrash reader is armed"), w(0.3)]
    a += [keep_hold("trtA", 4, RAJ)]
    # `.modify hp` changes the selected unit: One is selected, or the line would set Rajaxx's health
    a += [SELF, w(0.5), mark("rf"),
          until("return TRTN ~= nil", every=0.5, mx=60, mk="tc", sayc=".modify hp 500000",
                c="R11: One's health is refilled to 500000 every 0.5 s up to the Thundercrash, so its amount is read against his maximum"),
          w(0.5), lua("return trttcr()", "the Thundercrash amount from the combat log against One's maximum health (a half, R11)")]
    a += push_to(RAJ, 25, mk="p1", dmg=30000, pre="pp")
    a += [w(1.5), mark("pe"), w(10), mark("pe2")] + stop_melee() + [mark("f1e")]
    c = [E("attack start by %d on player " % RAJ_E, "wire", after="pw", within=30, mn=1, premise=True,
           quote="R10 (`base 1534101`): his aggro takes One, the only player (the pull); otherwise the fight cannot be judged"), r20, r1s, r2s,
         E("spell %d by %d hit on player [" % (RAJ_TC, RAJ_E), "wire", after="r2s", within=30, mn=1,
           quote="R11 (`ra:242-256`): Thundercrash 25599 is cast and hits One (the wire's `spell 25599 by 15341 hit on player` line)"),
         F("spell %d by %d hit on player [" % (RAJ_TC, RAJ_E), "wire", after="r2s", before="rf", premise=True,
           quote="R11: no Thundercrash before the refill loop started (creature_spells 153410: the first 25599 at 8 s); otherwise its "
                 "amount is not read against a refilled health"),
         E("tc n=", "lua", after="tc", within=10, mn=1, premise=True,
           quote="R11: the combat log's `Thundercrash hits you for N` line was read (the amount 25599 dealt); otherwise the half cannot be "
                 "judged"),
         E(" half=yes", "lua", after="tc", within=10, mn=1,
           quote="R11 (`ra:242-256`, `spell_effect_health_damage 25599 (25599, 0, 50, 200)`): the hit takes half of One's health, "
                 "max(200, health/2); his health is refilled to the 500000 maximum up to the cast, so the combat log's amount is half of "
                 "500000"),
         E("becomes enraged!", "chat", after="pp", before="pe", mn=1, mx=1,
           quote="R10 (`base 1534103`): the enrage emote, broadcast_text 2384 \"%s becomes enraged!\", once"),
         E("aura+ %d %d" % (RAJ_E, RAJ_ENRAGE), "wire", after="pp", before="pe", mn=1,
           quote="R10 (`base 1534103`, HP event 30..1, once): Enrage 8269 (the aura) once his health is at or under 30 %"),
         F("hp- %d 0/" % AND_E, "wire", after="s1", before="f1e", premise=True,
           quote="R12 (`in:588-658`): Andorov is alive through the fight (he counts in the helpers); otherwise the delta cannot be judged"),
         F("hp- %d 0/" % AND_ELITE, "wire", after="s1", before="f1e", premise=True,
           quote="R12 (`in:588-658`): Andorov's four Kaldorei Elites are alive through the fight (they count in the helpers); "
                 "otherwise the delta cannot be judged"),
         E("Remember, Rajaxx, when I said I'd kill you last?", "chat", after="pw", before="f1e", mn=1, mx=1,
           quote="R4 (`in:159-169`): a wave unit's aggro starts Andorov once (SetData(1, IN_PROGRESS) at once): generic 154710's first "
                 "text 11028, once per pull; the rows start it from every aggroing wave unit's x31 event unless the first run takes slot 1"),
         E("I lied...", "chat", after="pw", before="f1e", mn=1, mx=1,
           quote="R4 (`in:166`, generic 154710 delay 3, text 11477): his second start text, once"),
         F("Remember, Rajaxx, when I said I'd kill you last?", "chat", after="s1", before="pw", premise=True,
           quote="Andorov was not started before the pull (the Setup leaves him at his stop, slot 1 = 0); otherwise the count cannot be judged")]
    st1 = Step("Fight", "One pulls Rajaxx: slot 2 in progress, Thundercrash 25599 halves One's buffered health, his health is pushed "
                        "to 25 % and he enrages at 30 %", a, c)

    # R8: a wave captain's evade resets Rajaxx 2 s later (`in:175-205, 507-517`; rows 15392xx33 -> 5090037)
    def helpers_alive(since, until_):
        return [F("hp- %d 0/" % AND_E, "wire", after=since, before=until_, premise=True,
                  quote="R12 (`in:588-658`): Andorov is alive through the step (he counts in the helpers); otherwise the delta cannot be judged"),
                F("hp- %d 0/" % AND_ELITE, "wire", after=since, before=until_, premise=True,
                  quote="R12 (`in:588-658`): Andorov's four Kaldorei Elites are alive through the step; otherwise the delta cannot be judged")]

    def evade_acts(who, mk, mke, why):
        gate = ("if UnitName('target') == '%s' and not UnitIsDead('target') then SendChatMessage('.npc evade', 'SAY') "
                "return 'evade said at %s' end return 'evade not said: ' .. (UnitName('target') or 'none')") % (esc(who), who.split()[-1].lower())
        return [pick(who, every=0.5, mx=16),
                w(0.3, "the client's pick reaches the server a frame late; `.npc evade` reads the server's selection"),
                mark(mk), lua(gate, why)] + gps_probe(mk + "g") + [mark(mke)]

    def reset_clauses(who, ent, mk, enrage, since, yell_since):
        anc = "attack stop by %d on player [" % ent
        c = [E("evade said at %s" % who.split()[-1].lower(), "lua", after=mk, within=2, mn=1, premise=True,
               quote="R8: the `.npc evade` line went to %s, a living wave member; otherwise the reset cannot be judged" % who),
             F("select a creature", "chat", after=mk, within=3, premise=True,
               quote="R8: the server took the selection (no `select a creature` reply)"),
             F("attack stop by %d on " % ent, "wire", after=since, before=mk, premise=True,
               quote="R8: %s was still in combat at the evade line" % who),
             F("hp- %d 0/" % RAJ_E, "wire", after=since, before=mk, premise=True,
               quote="R8: Rajaxx alive through the read (a dead Rajaxx is the corpse case, not R8)"),
             F("attack stop by %d on player [" % RAJ_E, "wire", after=since, before=mk, premise=True,
               quote="R8: Rajaxx in combat on One up to the wave member's evade"),
             F(RAJ_EVADE_YELL, "chat", after=yell_since, before=mk,
               quote="R8 (`in:507-517`): no reset while no wave member evaded: his evade yell (base 1534107, broadcast_text 11660) "
                     "never comes before the wave member's evade"),
             F(RAJ_EVADE_YELL, "chat", after=mk, anchor=anc, plus=0, within=0.8,
               quote="R8 (`in:189`, rows 5090037 delay 2): the reset is not at the evade (the first 0.8 s are quiet; the rows' delay is whole seconds, "
                     "1-2 s after the evade, a rows residual, the C++ waits 2000 ms)"),
             F("attack stop by %d on player [" % RAJ_E, "wire", after=mk, anchor=anc, plus=0, within=0.8,
               quote="R8: Rajaxx still in combat in the first 0.8 s after the wave member's evade"),
             E("attack stop by %d on player [" % RAJ_E, "wire", after=mk, anchor=anc, plus=1.0, within=2.0, mn=1,
               quote="R8 (`in:175-205, 507-517`; rows 15%d33 -> 5090037): a wave member's evade resets Rajaxx 2 s later: he leaves "
                     "combat (EnterEvadeMode); the window is 1.0-3.0 s because the rows' delay is whole seconds (1-2 s, a rows residual)" % ent),
             F("attack start by 15344 on ", "wire", after=mk, within=2.2, premise=True,
               any_=["attack start by %d on " % e for e in WAVE_ENTRIES],
               quote="R8 (`in:132-169`): no wave unit aggroes inside the 2 s window (an aggro cancels the pending reset); otherwise the "
                     "reset cannot be judged"),
             E(RAJ_EVADE_YELL, "chat", after=mk, anchor=anc, plus=1.0, within=2.0, mn=1, mx=1,
               quote="R8: the reset is his EnterEvadeMode: base 1534107's evade yell, broadcast_text 11660, once")]
        if enrage:
            c.append(E("aura- %d %d" % (RAJ_E, RAJ_ENRAGE), "wire", after=mk, anchor=anc, plus=1.0, within=2.0, mn=1,
                       quote="R8 (regression guard): the evade clears his Enrage 8269"))
        return c

    def rehop(secs):
        return ([lua("return 'rehop'", "marks the cleanup: the wait below is for his walk home"), w(secs, "he resets 2 s after the captain's evade and walks home (2-3 s)")]
                + hop_to(RAJ_G, "One beside Rajaxx again: the wave's knockbacks leave One 40-70 yd off, out of his sight", wait=1)
                + [say(".go xyz -9137.0 1599.2 %s 509" % pull_z, "FALLBACK: One on the Fight's pull spot, 4 yd south of him"), w(1)])

    acts, rs1 = slot_read(2, "rs1", 1, "R8: slot 2 IN_PROGRESS before the wave captain's evade (`.debug instancedata 2` = 1)")
    a = acts + evade_acts(TUUBID, "ev", "eve", "FALLBACK: a wave captain leaves combat (`.npc evade` = Creature::OnLeaveCombat, the natural "
                                        "evade's call): the raid pulling away from a wave")
    acts, rs2 = slot_read(2, "rs2", 1, "R8: the reset is an evade only, no slot write: slot 2 stays IN_PROGRESS (`.debug instancedata 2` = 1)")
    a += acts + rehop(3) + rehold(RAJ)
    a += [wait_for("wire", att(RAJ_E), 25, after="eve", mk="ra2",
                   c="he walks home and takes One again (the player beside his spot); the next step needs him in combat"),
          w(1)] + stop_melee() + [mark("rse")]
    c = helpers_alive("s2", "rse") + reset_clauses(TUUBID, TUUBID_E, "ev", True, "s2", "s2") + [
        rs1, rs2, E(att(RAJ_E), "wire", after="eve", within=25, mn=1, premise=True,
               quote="cleanup: he takes One again after walking home; the next step needs him in combat")]
    st_r = Step("Reset", "A wave captain (Tuubid) leaves combat mid-fight: 2 s later Rajaxx resets: out of combat, his evade yell, "
                         "the Enrage gone; then he takes One again", a, c)
    # the C++ arms the same reset for Zerran and Yeggeth (`in:181-187`); the rows have no reset row for 15385/15386
    a = rehold(RAJ) + push_to(RAJ, 25, mk="p3", dmg=30000, pre="pp3") + stop_melee()
    acts, rs3 = slot_read(2, "rs3", 1, "R8: slot 2 stays IN_PROGRESS before the second evade (`.debug instancedata 2` = 1)")
    a += acts
    a += evade_acts(ZERRAN, "ez", "ezo", "FALLBACK: Zerran, a wave captain, leaves combat (`.npc evade`, the natural evade's call)")
    a += rehop(5) + rehold(RAJ) + [wait_for("wire", att(RAJ_E), 25, after="ezo", mk="ra3",
                                 c="he walks home and takes One again: the next evade needs him in combat"), w(1)] + stop_melee()
    acts, rs4 = slot_read(2, "rs4", 1, "R8: slot 2 stays IN_PROGRESS before the third evade (`.debug instancedata 2` = 1)")
    a += acts
    a += evade_acts(YEGGETH, "ey", "eyo", "FALLBACK: Yeggeth, a wave captain, leaves combat (`.npc evade`, the natural evade's call)")
    a += rehop(5) + rehold(RAJ) + [wait_for("wire", att(RAJ_E), 25, after="eyo", mk="ra4",
                                 c="he walks home and takes One again; the Death step needs him in combat"), w(1)] + stop_melee() + [mark("rse2")]
    c = helpers_alive("s3", "rse2") + [E("aura+ %d %d" % (RAJ_E, RAJ_ENRAGE), "wire", after="pp3", before="ez", mn=1, premise=True,
                                        quote="R8: Rajaxx enraged again at 30 % after his first reset; otherwise the Enrage removal "
                                              "cannot be judged")] + reset_clauses(ZERRAN, ZERRAN_E, "ez", True, "s3", "s3") + reset_clauses(YEGGETH, YEGGETH_E, "ey", False, "rs4", "ra3") + [
        rs3, rs4,
        E(att(RAJ_E), "wire", after="eyo", within=25, mn=1, premise=True,
          quote="cleanup: he takes One again after walking home; the Death step needs him in combat")]
    st_r2 = Step("Reset 2", "Zerran and Yeggeth leave combat in turn: each resets Rajaxx 2 s later (the C++ arms it for both, `in:181-187`; "
                            "the rows lack the reset for 15385/15386: red on w1 is the defect)", a, c)
    # R10 death + R12 reputation + R14 Andorov's vendor and flags
    a = clear_army("ac", "ace")   # first: each Warrior gives Cenarion Circle reputation, so the baseline is read after the clear
    a += [lua("TRTR0 = trtrep() return 'rep0=' .. TRTR0", "the Cenarion Circle standing before his death (the delta's base)"), w(1)]
    acts, _a1k = slot_read(1, "a1k", 1, "x")
    a += acts
    a += [gm_kill(RAJ, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"), w(1.5)]
    acts, sl2 = slot_read(2, "sl2", 3, "R10 (`base 1534102`): his death sets instance slot 2 DONE (`.debug instancedata 2` = 3)")
    a += acts
    a += [w(3), mark("rep"), lua("return trtdelta()", "the Cenarion Circle delta and the helper count")]
    # after the death he may still be fighting the wave army: hop beside his live spot, select him and wait until he is out of combat
    a += [say(".go creature %d" % AND_G, "FALLBACK, setup: One beside Andorov's live spot before the R14 click, inside the wire's range"), w(2),
          lua("ClearTarget() TargetByName('Lieutenant General Andorov', true) return 'asked'",
              "FALLBACK: Andorov selected for the combat read"), w(1),
          until("return UnitName('target') == 'Lieutenant General Andorov' and not UnitAffectingCombat('target')", every=1, mx=90,
                c="R14: Andorov is out of combat before the click (a creature in combat refuses a gossip, Player.cpp:3354)"),
          mark("qm"), w(3), mark("qme"),
          lua("return 'andorov combat=' .. tostring(UnitAffectingCombat('target'))", "R14: his combat flag right before the click"), w(0.5)]
    a += andorov_click("gos", "One right-clicks Andorov after Rajaxx's death: his menu 7047")
    a += [lua("SelectGossipOption(1) return 'picked 1'", "One takes the option: the vendor opens"), w(3),
          lua("return 'andorov merchant=' .. tostring(MerchantFrame:IsVisible() and true or false)", "the vendor window after the click"),
          w(1), lua("CloseMerchant() CloseGossip() return 'closed'", "the vendor and gossip close"), mark("ve")]
    a1k = E("Instance data 1 = 3", "chat", any_=["Instance data 1 = 1"], after="a1k", within=5, mn=1, premise=True,
            quote="R12 (`in:341-433`): Andorov's event did not fail: DONE (3, the dead army completed the wave chain) or still IN_PROGRESS (1); "
                  "FAIL (2) means 153912 ran and the helpers despawned")
    c = [E("army clear", "lua", after="ace", within=3, mn=1, premise=True,
           quote="the raid killed the wave army before Rajaxx: after the tab pass, a sweep over the nine army names (TargetByName, any range) "
                 "found no living army unit in two whole rounds after its last kill; otherwise survivors follow One to Andorov and their "
                 "hits close his window"),
         F("hp- %d 0/" % RAJ_E, "wire", after="ac", before="a1k", premise=True,
           quote="Rajaxx lived through the clear (its GM hits went to army units only); otherwise the death clauses cannot be judged"),
         F(att(15344), "wire", any_=[att(e) for e in WAVE_ENTRIES], after="ace", before="ve", premise=True,
           quote="no wave unit takes One between the clear and the vendor read; otherwise the clear was incomplete and the click cannot be judged"),
         E("hp- %d 0/" % RAJ_E, "wire", after="dd", within=10, mn=1, premise=True,
           quote="he died (the raid's damage, `.damage`); otherwise the death clauses cannot be judged"),
         E("andorov combat=nil", "lua", after="qme", within=3, mn=1, premise=True,
           quote="R14: Andorov is out of combat at the click (Player.cpp:3354); otherwise his window cannot be judged"),
         F("move %d run to " % AND_E, "wire", after="qm", before="qme", premise=True,
           quote="R14: his path had ended (no move line for 3 s before the click); otherwise the gossip window may close under him"),
         E("Warriors, Captains, continue the fight!", "chat", after="dd", within=10, mn=1, mx=1,
           quote="R10 (`base 1534102`): his death text 11434, broadcast_text \"Warriors, Captains, continue the fight!\" (a zone yell)"),
         sl2,
         a1k,
         E("rep0=", "lua", after="ace", within=3, mn=1, premise=True,
           quote="R12 (`in:588-658`): the Cenarion Circle standing is read before the death (the delta's base)"),
         F("rep0=-1", "lua", after="ace", within=3, premise=True,
           quote="Cenarion Circle is in One's reputation list before the death; otherwise the delta cannot be judged"),
         F("hp- %d 0/" % AND_E, "wire", after="s4", before="dd", premise=True,
           quote="R12 (`in:588-658`): Andorov is alive up to Rajaxx's death (he counts in the helpers); otherwise the delta cannot be judged"),
         F("hp- %d 0/" % AND_ELITE, "wire", after="s4", before="dd", premise=True,
           quote="R12 (`in:588-658`): Andorov's four Kaldorei Elites are alive up to Rajaxx's death (they count in the helpers); "
                 "otherwise the delta cannot be judged"),
         E("ok=yes k=5 ", "lua", after="rep", within=8, mn=1,
           quote="R12 (`in:588-658`): 150 + 45 x 5 (Andorov and his four Elites alive, within 400 yd) + his kill reputation 50/55 "
                 "(creature_onkill_reputation 15341), to the loot owner's group"),
         E("andorov gossip=yes opt=Let's see what you have", "lua", after="gos", within=12, mn=1,
           quote="R14 (`in:378-392`, vendor `in:385`, gossip 7047 `in:387`): after Rajaxx DONE Andorov's menu is 7047, whose option "
                 "is \"Let's see what you have.\""),
         F("melee by 15344 on player", "wire", after="gos", within=6, premise=True,
           quote="R14: no Swarmguard Needler of the wave army reached One in the 6 s of the click; otherwise a wave overlap closes the "
                 "gossip window and the click cannot be judged"),
         F("spell 10966 by 15387 hit on player", "wire", after="gos", within=6, premise=True,
           quote="R14: no Qiraji Warrior's Uppercut 10966 hit One in the 6 s of the click; otherwise the knockback closes the gossip "
                 "window and the click cannot be judged"),
         E("andorov merchant=true", "lua", after="gos", within=12, mn=1,
           quote="R14 (`in:378-392`, vendor `in:385`): the 7047 option opens a vendor window (`MerchantFrame:IsVisible()`)")]
    st2 = Step("Death", "One kills Rajaxx: the death yell 11434, slot 2 done, the Cenarion Circle delta, Andorov's vendor 7047, "
                        "his npc flags 5 through the vendor; R14's squad immunity is not measured", a, c)
    # R8 after the death: a wave leader's evade must not reset the corpse (`in:509-519`, rows 5090037 under 509056)
    a = [say(".go creature %d" % RAJ_G, "FALLBACK, setup: One at General Rajaxx's spot: his corpse in reach of the client"), w(2),
         lua("ClearTarget() TargetByName('%s', true) return 'rajaxx dead=' .. tostring(UnitIsDead('target')) .. ' name=' .. "
             "(UnitName('target') or 'none')" % esc(RAJ), "his corpse is still on the map (the C++ evades whatever GetCreature returns)"),
         w(0.5), mark("cp0"),
         say(".go creature %d" % TUU_G, "FALLBACK, setup: One at Captain Tuubid's corpse (the army is dead)"), w(2),
         lua("ClearTarget() TargetByName('Captain Tuubid', true) return 'asked'", "FALLBACK: Tuubid's corpse selected"), w(1),
         lua("if UnitName('target') == 'Captain Tuubid' and UnitIsDead('target') then SendChatMessage('.respawn', 'SAY') "
             "return 'respawn said at tuubid' end return 'respawn not said: ' .. (UnitName('target') or 'none')",
             "FALLBACK, setup: a wave leader alive after Rajaxx; gated, since an unselected `.respawn` respawns everything in sight "
             "(Commands.cpp:5007)"),
         mark("tr"),
         w(6.5, "a respawned creature is pacified 5 s (Creature.cpp:948-950, CanInitiateAttack false, :2602): One lands after it, "
                "so his sight can take One"),
         say(".go creature %d" % TUU_G, "FALLBACK, setup: One beside the respawned Tuubid at his spawn point (Respawn's RemoveCorpse "
                                        "moves him home, Creature.cpp:488-490)"), w(1),
         pick(TUUBID, every=0.5, mx=16), w(0.5), FACE,
         A({"melee": True}, "One attacks Tuubid himself: the fight starts by One's swing even if his sight does not take One"),
         wait_for("wire", att(TUUBID_E), 25, after="tr", mk="ta",
                  c="he takes One (a fight before the evade: the rows' one-shot evade row 1539233 is armed by a fight)"),
         w(1)] + stop_melee() + [
         say(".go xyz -9038.84 1554.66 %s 509" % away_z, "FALLBACK: One steps 40 yd out of his reach, so the evaded leader walks home "
                                                      "without taking One again"), w(1.5),
         pick(TUUBID, every=0.5, mx=16), w(0.3), mark("tc0"),
         lua("return 'tuubid pre alive=' .. tostring(not UnitIsDead('target')) .. ' combat=' .. tostring(UnitAffectingCombat('target'))",
             "Tuubid alive and in combat right before the evade"), w(0.3)]
    a += evade_acts(TUUBID, "dv", "dve", "FALLBACK: a wave leader leaves combat after Rajaxx's death (`.npc evade` = "
                                         "Creature::OnLeaveCombat, the natural evade's call, Commands.cpp:10710-10724)")
    a += [lua("return 'tuubid combat=' .. tostring(UnitAffectingCombat('target'))", "his combat flag at the evade (the rows' evade "
              "event needs a fight before it; the C++ arms regardless)"), w(10), mark("cpe")]
    c = [E("rajaxx dead=1 name=General Rajaxx", "lua", after="s5", before="cp0", mn=1, premise=True,
           quote="Rajaxx's corpse is on the map at the read; otherwise a missing yell proves nothing"),
         F(att(TUUBID_E), "wire", after="dv", within=2.5, premise=True,
           quote="the evaded leader did not take One again within 2.5 s: an attack on One cancels the C++ reset, so the step would pass "
                 "without the guard and prove nothing"),
         F(att(15344), "wire", after="dv", within=2.5, premise=True,
           quote="no Swarmguard Needler of his group took One within 2.5 s (the group's re-aggro cancels the reset too)"),
         F(att(15387), "wire", after="dv", within=2.5, premise=True,
           quote="no Qiraji Warrior of his group took One within 2.5 s (the group's re-aggro cancels the reset too)"),
         E(att(TUUBID_E), "wire", after="tr", within=25, mn=1, premise=True,
           quote="the respawned Tuubid took One (his sight after the 5 s respawn pacify, or One's own swing): a fight before the evade arms "
                 "the rows' one-shot evade row; otherwise the evade cannot be judged"),
         E("tuubid pre alive=true combat=1", "lua", after="tc0", within=2, mn=1, premise=True,
           quote="Tuubid is alive and in combat right before the evade (CreatureEventAI.cpp:1438-1446 re-arms the evade row at a fight); "
                 "otherwise a silent corpse could be a vacuous pass"),
         E("respawn said at tuubid", "lua", after="cp0", within=6, mn=1, premise=True,
           quote="Tuubid's corpse was selected and respawned (the army is dead, so a living wave leader must be made); otherwise the "
                 "evade cannot be judged"),
         E("evade said at tuubid", "lua", after="dv", within=2, mn=1, premise=True,
           quote="the `.npc evade` line went to Captain Tuubid, a living wave member (`in:181-193`): the C++ arms the reset"),
         F("select a creature", "chat", after="dv", within=3, premise=True, quote="the server took the selection"),
         F(RAJ_EVADE_YELL, "chat", after="dv", before="cpe",
           quote="R8 (`in:509-519`, rows 5090037 under 509056 = slot 2 != DONE, command 33 needs a live source): a wave evade after "
                 "Rajaxx's death resets nothing: no evade text 11660 from his corpse within 10 s"),
         F(RAJ_EVADE_YELL, "chat", after="s5", before="dv",
           quote="R8: no evade text from his corpse before the provoked evade either (a natural wave leash)")]
    st_c = Step("Corpse", "After Rajaxx's death a wave leader (Tuubid) leaves combat: his corpse stays silent (no reset, no evade yell)", a, c)
    add("aq20-rajaxx", "Rajaxx",
        "Ruins of Ahn'Qiraj: General Rajaxx -- aggro, the 30 % Enrage, Thundercrash's half-health damage, his death, the reputation and "
        "Andorov's vendor (R10-R12, R14)",
        finish(setup, [st1, st_r, st_r2, st2, st_c]), 1300,
        ["Measures W2, R8, R10-R12, R14: a wave captain's evade (Tuubid; Zerran and Yeggeth in Reset 2, which the rows lack: red on w1 is the "
         "defect) resets Rajaxx 2 s later, out of combat with his evade yell and the Enrage gone (R8); after his death a wave "
         "leader's evade resets nothing, his corpse stays silent (the Corpse step: red on w2 until the module checks he is alive); "
         "Andorov's start runs once at the pull, his two start yells once each (R4); his aggro sets slot 2 in progress; Thundercrash 25599 takes half of One's buffered health; Enrage "
         "8269 at <= 30 % (the emote 2384); his death sets slot 2 done with text 11434; the Cenarion Circle delta is 150 + 45 x 5 "
         "(Andorov and his four Elites alive at his stop, within 400 yd) plus his kill reputation 50/55; after it Andorov's menu 7047 "
         "offers \"Let's see what you have.\", opens a vendor, and his npc flags are 5 (gossip 1 + vendor 4).",
         "Premises, never red for a missing setup: Kurinnaxx dead (the prerequisite), Andorov loaded and left not started at his stop "
         "(slot 1 still 0), his four Elites loaded at his stop, his helpers alive from the load to the death, slot 2 not started before "
         "the pull, slot 1 in progress from the wave army's aggro before the death, Andorov's npc flags gossip-only before the death, "
         "and the standing before the death read. The enrage aura and the vendor window are regression guards beside their text/option "
         "clauses.",
         "The Setup takes no gossip pick: Kurinnaxx dies, Andorov and his Elites load and walk to his stop, and the wave chain (generic "
         "153911) never runs: only the pick or a wave member's aggro (R4, `in:132-169`; rows 1534431, 1538731..1539231) starts it, "
         "Rajaxx's own aggro pulls all seven wave leaders and their groups (creature_linking_template flag 1, range 130), so the fight is "
         "the whole army and slot 1 goes in progress (R12's premise reads 1). One's health is buffered with `.modify hp "
         "500000` before the pull so the Thundercrash ratio is read far above god mode's 1 HP floor. One stands 4 yd south of Rajaxx "
         "for the pull: Thundercrash 25599's knockback (25 yd/s, away from him, Unit.cpp:10751) then throws him south, where no wave "
         "stands; from Rajaxx's own spot it throws him north into Zerran's wave. The wave army is killed one by one before Rajaxx's death (the raid's order; a live army unit leaving combat fails Andorov's event, so it is never evaded or leashed); the three trash units at Andorov's "
         "stop are left standing, where Andorov and his Elites stay immune to NPCs without the pick; at the R14 click One is a player "
         "at Andorov's stop, and the two Hive'Zara Wasps (15325) and the Hive'Zara Stinger (15327) there attack him and are not "
         "killed.",
         "The death text 11434 is broadcast_text \"Warriors, Captains, continue the fight!\" and the enrage emote 2384 is \"%s becomes "
         "enraged!\"; both are in the base data. R10's slay text 11433 and its zone pulse are not read (they need a player death; One is "
         "god), so R10 is partly measured. R14's 4-day respawn is not read either, so R14 is partly measured by the vendor bit, menu 7047 "
         "and the vendor window. R14's npc flags are read through the vendor itself (the 7047 option needs flag 4 and the vendor opens "
         "only on it); `.npc info` after the death answers a dead copy with the same guid, both modes. "
         "R14's squad immunity is not measured: the card reads no squad flag at DONE. "
         "The menu id itself is not read before Rajaxx's death, "
         "but since the 7047 option needs the vendor bit 4, the `npcFlags: 1.` before-read covers \"7047 only after DONE\" as far as a "
         "player can see it.",
         "R11 is read from One's combat log: `Thundercrash hits you for N` against `UnitHealthMax('player')` = 500000, One's health "
         "refilled by `.modify hp 500000` every 0.5 s from a+4 up to the cast. The R12 delta reads the faction before and after the "
         "death; the 50/55 kill reputation is creature_onkill_reputation 15341.",
         "Colonel Zerran's and Major Yeggeth's own start rows (`in:142/144`) are not isolable on a card: their soldiers aggro with them "
         "and start Andorov in the same update, so the pull's single start proves the code path of every unit together, not theirs alone."],
        setup_reason="the Setup is the prerequisite chain the Rajaxx fight needs: the W2 entry, Kurinnaxx dead (only his death loads "
                     "Andorov), Andorov and his four Elites loaded and left not started at his stop (the wave chain runs only after the "
                     "gossip pick or a wave member's aggro (R4, `in:132-169`; rows 1534431, 1538731..1539231), Rajaxx's own aggro pulls all "
                     "seven wave leaders and their groups (creature_linking_template flag 1, range 130), so the fight is the whole army and slot 1 "
                     "goes in progress (R12's premise reads 1)), his npc flags read before, the leader's health buffered, "
                     "and the leader at Rajaxx",
        trash_why="the card kills Rajaxx, the prerequisite Kurinnaxx and, in the Death step, the wave army one by one; the three units at "
                  "Andorov's stop are left standing (Andorov and his Elites stay immune to NPCs, since the card never takes the gossip "
                  "pick) the wave army joins Rajaxx's pull by design; at the R14 click One is a player at Andorov's stop: the two Hive'Zara Wasps and the "
                  "Hive'Zara Stinger there attack him and are not killed")




# ---------------------------------------------------------------- the waves
QEEZ_E = 15391
TUU_E = 15392
TUU_G = 1178462
WAR_E = 15387
NEED_E = 15344
PIN_G = 1178465  # Tuubid's own warrior (creature_groups leader 1178462), east of him: the soldier Two holds for R23
PIN_ICON = 8     # skull: One (the raid leader) marks the pinned soldier, so each read proves the unit
R23_READ = ("local u = trtpm('Two') if not u then return 'r23 absent' end local t = u .. 'target' "
            "return 'r23 unit=' .. tostring(UnitName(t)) .. ' icon=' .. tostring(GetRaidTargetIndex(t)) .. ' on=' .. "
            "(UnitIsUnit(t .. 'target', 'player') and 'one' or (UnitIsUnit(t .. 'target', u) and 'two' or 'other'))")
PIN_READ = "return 'pin sel=' .. tostring(UnitName('target')) .. ' icon=' .. tostring(GetRaidTargetIndex('target'))"


def card_waves():
    setup = boss_setup("Setup: a new instance at Kurinnaxx, the world proof (W2); Kurinnaxx killed (the wave's prerequisite)",
                       KUR_G, KUR, pre_out=pre_out_bots(["Two"]))
    setup.actions = setup.actions[:-1] + [
        kurinnaxx_dead(), stamp("trtK"), w(2),
        say(".go creature %d" % AND_G, "FALLBACK: Andorov's load spot, where his load after Kurinnaxx's death is read"), w(3),
        lua("ClearTarget() TargetByName('Lieutenant General Andorov', true) return 'asked'",
            "FALLBACK: Andorov selected by name (a GM line's target)"), w(1),
        lua("return 'andorov sel=' .. tostring(UnitName('target'))", "his name read off the client's selection: he is on the world"), w(1),
        setup.actions[-1]]
    setup.checks = setup.checks + [
        E("hp- %d 0/" % KUR_E, "wire", after="kd", within=12, mn=1, premise=True,
          quote="R4 premise (SHEET 5): Kurinnaxx is dead before the wave; only his death loads Andorov (`in:498-505`), and the wave's aggro "
                "starts him only while Rajaxx is not done; otherwise R4 cannot be judged"),
        E("andorov sel=Lieutenant General Andorov", "lua", after="kd", within=20, mn=1, premise=True,
          quote="R4 premise: Andorov is on the world before the wave's aggro (Kurinnaxx's death loads him, `in:498-505`; he is selected at his "
                "load spot); otherwise the wave has no Andorov to start")]
    party = party_step(["Two"])
    # One fight: Tuubid's own pull is the R4 trigger. Two joins at Kurinnaxx's spot before any pull; One is a player from the hop
    # to Tuubid on, so the landing in his pack is the pull and no GM click ever drops a wave. R23's soldier is Tuubid's warrior
    # PIN_G, clicked by guid and skull-marked, so the other packs joining (Xurrem's at ~pull+16 s, Qeez's by 153911 at ~pull+35 s)
    # do not touch the reads.
    tl = TL("trtT", "t", anchor=(att(TUU_E), "wire", "pw2"), keep="Captain Tuubid")
    a = [hold_until("trtK", 46), mark("idle")]
    a += hop_to(KUR_G, "back to Kurinnaxx's spot, where Two joins out of the camp", wait=8)
    a += [say(".go creature 1178361", "FALLBACK: One beside the first Wasp at the join spot, so the wire's `hp-` line is in range"), w(2),
          gm_kill("Hive'Zara Wasp", mk="tw1", c="FALLBACK: the raid's clearing at Two's join spot, one by one"),
          say(".go creature 1178362", "FALLBACK: One beside the second Wasp at the join spot"), w(2),
          gm_kill("Hive'Zara Wasp", mk="tw2", c="FALLBACK: the raid's clearing at Two's join spot, one by one"),
          say(".go creature 1178360", "FALLBACK: One beside the Stinger at the join spot"), w(2),
          gm_kill("Hive'Zara Stinger", mk="tw3", c="FALLBACK: the raid's clearing at Two's join spot, one by one"),
          say(".go creature %d" % KUR_G, "FALLBACK: back at Kurinnaxx's spot, where Two joins"), w(2)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Kurinnaxx's spot, out of the camp"), w(1),
          mark("sl0"), say(".debug instancedata 1", "FALLBACK, a GM read: instance slot 1 before the wave's aggro"), w(1.5),
          mark("rj0"), say(".debug instancedata 2", "FALLBACK, a GM read: instance slot 2 (Rajaxx) before the wave's aggro"), w(1.5)]
    a += [mark("pw2"), say(".gm off", "One is a player from the hop on: the landing in Tuubid's pack is the pull"), w(1),
          say(".gm visible on", "One stays visible"), w(0.5)]
    a += hop_to(TUU_G, "One beside Tuubid among his soldiers; he is a player, so his sight pulls the wave", wait=1)
    a += [wait_for("wire", att(TUU_E), 30, after="pw2", c="his sight takes the player; the mark is his attack start"),
          stamp("trtT"), pick("Captain Tuubid", every=0.5, mx=10), w(0.5), FACE, MELEE_ON]
    tl.do(0.5, [say(".summon Two", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
                say(".bot follow Two", "the player's own bot command: Two follows One again"), w(0.5),
                A({"click": PIN_G}, "One clicks Tuubid's own warrior %d by its database guid: it is his selection (a player's right click, which also swings)" % PIN_G),
                w(0.5)] + stop_melee() + [
                say(".bot attack Two", "the player's own bot command: Two attacks One's target, Tuubid's warrior"), mark("ta"),
                lua("SetRaidTarget('target', %d) return 'pin set'" % PIN_ICON,
                    "the raid leader's own mark: skull on the warrior Two holds, so every read proves the unit"), w(0.5),
                lua(PIN_READ, "the mark read off One's selection"), w(0.5), w(4)] +
          rehold("Captain Tuubid"))
    _, qs1 = slot_read(1, "qs1", 1, "R4 (`in:132-173` / 1539231): the wave's aggro starts the event, `.debug instancedata 1` = 1 "
            "(IN_PROGRESS), read 3 s after Tuubid's attack start", tl, 3)
    a += tl.acts()
    # R20 picks a random attacker (`tr:410`): the reads wait for an order that marks One (on the lab runs about one order in five went to One, 4 of 20; an order every ~9 s, so 100 s is about eleven orders)
    a += [mark("rw1"), wait_for("wire", "spell 25471 by %d hit on player [" % TUU_E, 100, after="rw1", mk="mo1",
                   c="R23: a fresh Attack Order on One, waited from rw1 (the lead's own `player [` line)"), w(2),
          mark("r23"), lua(R23_READ, "the soldier's target against the mark"), w(0.7),
          lua(R23_READ, "again, 0.7 s later"), w(0.7), lua(R23_READ, "again, past the C++'s 1.4 s re-aim"), w(0.2), mark("r23e"),
          wait_for("wire", "spell 25471 by %d hit on player [" % TUU_E, 100, after="r23e", mk="mo2",
                   c="R23: the next Attack Order on One"), w(2),
          mark("r23b"), lua(R23_READ, "the soldier's target against the next mark on One"), w(0.7),
          lua(R23_READ, "again, 0.7 s later"), w(0.7), lua(R23_READ, "again, past the C++'s 1.4 s re-aim"), w(0.2), mark("r23be"),
          hold_until("trtT", 24), mark("twe")]
    c = [prem_att(TUU_E, mk_after="pw2", within=30),
         god_premise("Two"), near_premise("Two"),
         E("Instance data 1 = 0", "chat", after="sl0", within=5, mn=1, premise=True,
           quote="R4 (`in:132-173`): before the wave's aggro Andorov is NOT_STARTED, so his start comes from the wave and not from a gossip; "
                 "otherwise cannot judge"),
         E("Instance data 2 = 0", "chat", after="rj0", within=5, mn=1, premise=True,
           quote="R4 (`in:132-173`): Rajaxx is not DONE (a fresh instance); otherwise the wave's aggro would not start Andorov"),
         E("when I said I'd kill you last", "chat", after="pw2", within=20, mn=1,
           quote="R4 (`in:132-173` / 1539231 / base generic 154710): Tuubid's own aggro starts him: text 11028 at the start (a zone yell, broadcast type 6)"),
         E("move %d run to " % AND_E, "wire", after="pw2", within=20, mn=1,
           any_=["move %d walk to " % AND_E, "move %d ?run to " % AND_E, "move %d ?walk to " % AND_E],
           quote="R4: the start releases him to walk his path (the wire's run move line, not a stop line)"),
         F("move %d run to " % AND_E, "wire", after="idle", before="pw2", premise=True,
           any_=["move %d walk to " % AND_E, "move %d ?run to " % AND_E, "move %d ?walk to " % AND_E],
           quote="R4 premise: Andorov stands idle at his stop before the pull (trtK + 46 s); otherwise his walk cannot be told from his load path"),
         E("hp- 15325 0/", "wire", after="tw1", within=30, mn=2, premise=True,
           quote="Join premise: the two Hive'Zara Wasps at Two's join spot are dead (the creature rows 1178361, 1178362); otherwise a non-GM Two can be aggroed while he joins"),
         E("hp- 15327 0/", "wire", after="tw2", within=30, mn=1, premise=True,
           quote="Join premise: the Hive'Zara Stinger at Two's join spot is dead (the creature row 1178360); otherwise a non-GM Two can be aggroed while he joins"),
         E("spell 11597 by player-", "wire", after="ta", before="r23be", mn=2, premise=True,
           any_=["spell 11581 by player-", "spell 11556 by player-"],
           quote="R23 premise: Two's threat moves (Sunder 11597, Heroic Strike, Thunder Clap 11581, Demo Shout 11556) hit the soldier: the "
                 "wire's `spell ... by player-<guid>` lines of Two's moves (his own guid differs per world, so the text stops at the dash), which carry his threat. The C++ soldier of Tuubid's group keeps its "
                 "victim until a mark moves it, so its attack start on Two shows only when an order marks Two, a luck of the order; these hits "
                 "are the evidence that does not depend on it, and the window runs to r23be so the second set is covered"),
         F("by player hit on %d " % WAR_E, "wire", after="ta", before="r23be", premise=True,
           quote="R23 premise: One adds no threat to the soldier after the click: no spell hit of his (`by player hit`, never `player-64`) on a "
                 "Qiraji Warrior, through the second set, the one that proves the clause; otherwise the soldier on One could be One's threat, "
                 "not the mark"),
         F("melee by player on %d " % WAR_E, "wire", after="ta", before="r23", premise=True,
           quote="R23 premise: One's own swing on the soldier ended with the click (stop_melee before `ta`): after it he adds no melee threat, so "
                 "the soldier on One is the mark, not One's threat"),
         E("pin sel=Qiraji Warrior icon=%d" % PIN_ICON, "lua", after="ta", within=4, mn=1, premise=True,
           quote="R23 premise: One clicked Tuubid's own warrior %d (creature_groups leader %d) by its database guid and marked it skull; "
                 "otherwise Two's soldier cannot be told from Xurrem's or Qeez's (all share one name)" % (PIN_G, TUU_G)),
         E("spell 25471 by %d hit on player [" % TUU_E, "wire", after="ta", before="r23", mn=1, premise=True,
           quote="R20 premise: an order marks One before the reads (the wire's hit line names `player [` = the lead alone, "
                 "wire.rs:167-178, 353; the order picks a random attacker, `tr:410`); otherwise the soldier's target cannot be read "
                 "against the mark"),
         qs1,
         F("spell 25471 by %d hit on player-" % TUU_E, "wire", after="mo1", before="r23e", premise=True,
           quote="R23 premise: no order in the first set marked a bot (no `spell 25471 by ... hit on player-` line): the set's own order marked "
                 "One alone, so no order moved the mark off One; otherwise the soldier's stay cannot be read"),
         F("spell 25471 by %d hit on player-" % TUU_E, "wire", after="mo2", before="r23be", premise=True,
           quote="R23 premise: no order in the second set marked a bot (no `spell 25471 by ... hit on player-` line): the set's own order marked "
                 "One alone, so no order moved the mark off One; otherwise the soldier's stay cannot be read"),
         E("r23 unit=Qiraji Warrior icon=%d on=" % PIN_ICON, "lua", after="r23", before="r23e", mn=2, premise=True,
           quote="R23 premise: at two of the three samples of the first set Two's target is the skull, Tuubid's own warrior %d; otherwise (Two strayed onto "
                 "another pack's soldier, which runs threat selection in the C++) the mark-follow cannot be read" % PIN_G),
         E("r23 unit=Qiraji Warrior icon=%d on=" % PIN_ICON, "lua", after="r23b", before="r23be", mn=2, premise=True,
           quote="R23 premise: at two of the three samples of the set after the next order on One Two's target is the skull, Tuubid's own warrior %d" % PIN_G),
         E("r23 unit=Qiraji Warrior icon=%d on=one" % PIN_ICON, "lua", after="r23", before="r23e", mn=2,
           quote="R23 (`tr:514-537`): Tuubid's own warrior %d runs no threat selection and re-aims at the mark every 1.4 s; Two holds its threat "
                 "by spells and One adds none, so two of the three samples of the first set (the mark moves on a 1.4 s cadence, two samples prove the follow), spanning the re-aim after a fresh order on One, reads the marked "
                 "One. The rows fix the in-group soldier at its aggro (hold with fixate, 1538715/1534412) and re-aim it every 1.4 s at Tuubid's "
                 "remembered mark (1539204 -> 5090058 -> 5090002): a red on either world is a defect" % PIN_G),
         E("r23 unit=Qiraji Warrior icon=%d on=one" % PIN_ICON, "lua", after="r23b", before="r23be", mn=2,
           quote="R23 (`tr:514-537`): the same read on the second set, after the next order on One; this set alone proves the clause, since no "
                 "order in it moves the mark off One: two of the three samples read the marked One though Two holds its threat by spells and One adds none. "
                 "The rows fix the in-group soldier at its aggro (hold with fixate, 1538715/1534412) and re-aim it every 1.4 s at Tuubid's "
                 "remembered mark (1539204 -> 5090058 -> 5090002): a red on either world is a defect"),
         W(tl, "Tuubid says: Kill", 4, 7.5, "R20 (`tr:381-451` / row 1539201): the first Attack Order at 5 s, SAY -1900117 'Kill <name>!'",
           mn=1, mx=1, log="chat", any_=["Tuubid yells: Kill"]),
         W(tl, "Tuubid says: Kill", 12.5, 16.5, "R20: then every 9 s, the second order at ~14 s", mn=1, mx=1, log="chat",
           any_=["Tuubid yells: Kill"]),
         W(tl, "spell 25471 by %d hit on player" % TUU_E, 4, 7.5,
           "R20 (`tr:406-430` / row 1539201): the first Attack Order at 5 s, its cast 25471 on a random player", mn=1),
         W(tl, "spell 25471 by %d hit on player" % TUU_E, 12.5, 16.5,
           "R20 (`tr:406-430`): then every 9 s, the second order at ~14 s", mn=1),
         W(tl, starts(26350, TUU_E), 7, 10, "R21 (`tr:432-437`): Cleave 26350 at 8 s", mn=1),
         W(tl, starts(26350, TUU_E), 16, 20.5, "R21 (`tr:432-437`): then 10 s later, ~18 s", mn=1),
         W(tl, "start 24317 by %d at player" % TUU_E, 4, 8,
           "R22 (D2): Sunder Armor 24317 starts on Tuubid's victim One; the C++ casts it on himself (`tr:442`), so a red on the C++ world is the "
           "finding for MF1", mn=1),
         W(tl, "start 24317 by %d at player" % TUU_E, 19, 23,
           "R22 (D2): the second Sunder at ~21 s (6 s then 15 s, `tr:398`)", mn=1),
         W(tl, starts(15588, WAR_E), 5, 18, "R25 (`tr:543-552` / row 1538713): Thunderclap 15588 of a warrior 6-12 s after the pull", mn=1),
         W(tl, starts(10966, WAR_E), 9, 22, "R26 (`tr:554-560` / row 1538714): Uppercut 10966 10-15 s after the pull", mn=1),
         W(tl, starts(20684, NEED_E), 3, 18, "R27 (`tr:639-645` / `tr:611-634` / row 1534411): a Needler's Cleave 20684 4-16 s after the pull", mn=1)]

    st2 = Step("Tuubid", "One pulls Tuubid as a player (his own aggro starts Andorov); Two holds a warrior while the mark lands on One: Attack "
               "Order, Cleave, Sunder, the mark-follow, Thunderclap, Uppercut, a Needler's Cleave", a, c)
    # R24 and R17: a fine push leaves a Warrior in [20,21) %, an extra 10 hit lands from a pre-hit health of 20 %, then the same Warrior is
    # killed by one guarded GM hit on the held selection and its ~5 s despawn is read
    a = [mark("nn0"), say(".npc near 30", "FALLBACK, a GM read: the soldiers near One (the SHEET's R17 form; its list is not the absence judge)"),
         w(2)]
    a += push_to("Qiraji Warrior", 21, mk="en", dmg=300, coarse=(3000, 32), pre="ep")
    a += [mark("wpct"), lua("return 'war band=' .. tostring(math.floor(trtpct('Qiraji Warrior')))", "the pushed warrior's health band off the client"),
          w(0.5), say(GM_HIT % 10, "FALLBACK: the raid's next hit, from a pre-hit health in [20,21) %"), w(1),
          mark("sd"),
          lua(("if UnitName('target') == 'Qiraji Warrior' and not UnitIsDead('target') then SendChatMessage('%s', 'SAY') return 'kill' end "
               "return 'skip ' .. tostring(UnitName('target'))") % GM_KILL,
              "FALLBACK: the same Qiraji Warrior killed by one GM hit on One's held selection (the raid's damage, for the death despawn)"),
          w(6), mark("sde")]
    acts, a1z = slot_read(1, "a1z", 1, "R4 (`in:132-173`): Andorov's event did not fail (153912 sets FAIL and despawns him); slot 1 is still "
                          "1 (IN_PROGRESS) at the card's end", premise=True)
    a += acts
    c = [E("Found near", "chat", after="nn0", within=4, mn=1, premise=True,
           quote="the `.npc near` read answered; its list is not the absence judge (Commands.cpp:11111 has no alive test: a despawned creature "
                 "is still listed), so the despawn is the wire's `gone`"),
         E("war band=20", "lua", after="wpct", within=3, mn=1, premise=True,
           quote="R24 premise: the fine push leaves the Warrior in [20,21) % (the client's health read of that band is 20); the C++ tests the "
                 "pre-hit health, so the next hit lands from 20 %"),
         E("aura+ %d 8599" % WAR_E, "wire", after="ep", within=25, mn=1,
           quote="R24 (`tr:502-508` / row 1538712 HP 20): a Qiraji Warrior's Enrage 8599 at health <= 20 % (the extra hit's pre-hit health is "
                 "20 %; a rows HP 19 would not enrage here, which is red)"),
         E("hp- %d 0/" % WAR_E, "wire", after="sd", within=3, mn=1, premise=True,
           quote="R17 premise: the guarded GM hit on One's held selection killed a Qiraji Warrior (the hit stands in for the raid's damage, and "
                 "the selection is the pushed warrior, not a client retarget); otherwise the despawn cannot be judged"),
         E("gone %d " % WAR_E, "wire", after="sd", within=7, mn=1,
           quote="R17 (`in:284-319` / row 1538734): a killed Warrior or Needler is ForcedDespawn(3000): the wire's `gone` about 5 s after the "
                 "death (4.98 s measured), within 7 s of the kill; `.npc near` cannot show it"),
         a1z]
    st3 = Step("Despawn", "One pushes a Qiraji Warrior into [20,21) % and an extra hit enrages it; one guarded GM hit kills it and the corpse is "
               "gone about 5 s later; Andorov's event did not fail", a, c)
    add("aq20-waves", "Rajaxx",
        "Ruins of Ahn'Qiraj: the Rajaxx waves -- Tuubid's own pull starts Andorov, his mark and his soldiers (R4, R17, R20-R27)",
        finish(setup, [party, st2, st3]), 320,
        ["Measures W2, R4, R17 and R20-R27: Tuubid's own pull is the wave aggro that starts Andorov (his yell 11028, slot 1 in progress, his "
         "path); Tuubid's Attack Order ('Kill <name>!') and its 9 s cadence, Cleave, Sunder on his victim, the in-group soldier's stickiness to "
         "the mark (Two holds its threat), a Warrior's Enrage at <= 20 % (a fine push into [20,21) % and one more hit), Thunderclap and "
         "Uppercut, a Needler's Cleave; a killed soldier's ~5 s despawn.",
         "One fight, as the review decided: Tuubid's pull is the R4 trigger (SHEET 5's Setup is already 'Kurinnaxx dead; Tuubid's wave'). Two "
         "joins at Kurinnaxx's spot before the pull, One stays a player from the hop to Tuubid on. The other packs join the fight on both "
         "worlds: Xurrem's by proximity (~pull+16-19 s), Qeez's by Andorov's chain (153911 zone-pulls it ~35 s after his start), and the R23 "
         "reads may come later than either because they wait for an order on One. So R23's soldier is pinned by identity: One right-clicks "
         "Tuubid's own warrior 1178465 by its database guid (one or two swings of his own land on it before the swing stops, small next to Two's hold), Two attacks it, One (the raid leader) marks it skull, and every sample reads the "
         "icon of Two's target. A sample on any other soldier reads no icon and makes the set nelze. The end premise slot 1 = 1 guards 153912 "
         "(an evading Qeez member fails Andorov).",
         "Premises: Kurinnaxx dead and Andorov loaded; Andorov idle at his stop before the pull (trtK + 46 s); the three Hive'Zara trash at Two's "
         "join spot dead; slot 1 NOT_STARTED and Rajaxx not done before the pull; Tuubid's attack start; Two holds Tuubid's warrior 1178465, "
         "clicked by guid and skull-marked (the mark read off One's selection; his spell hits on it carry his threat, and One adds none after the "
         "click); each set's own order marks One and no order in the set marks a bot; Two's target is the skull at two of the three samples and two "
         "samples of each set are on One; the R24 Warrior in [20,21) %; the soldier R17 reads is killed by one guarded GM hit. The pushes and "
         "kills are One's GM hits in the "
         "spell form, standing in for the raid's damage; Two is offline in Stormwind until the wave step.",
         "R8 (a wave member's evade resets Rajaxx 2 s later) is read in aq20-rajaxx, where Rajaxx is in combat with every captain alive; "
         "nothing in this card puts Rajaxx into combat (a wave's aggro starts Andorov, `in:132-173`).",
         "R17: the absence is the wire's `gone` line, not `.npc near`. `.npc near` lists a despawned creature (Commands.cpp:11111, "
         "AllCreaturesInRange has no alive test), so a `.npc near` absence clause could never go red; its read stays as the premise that the reply "
         "came. The kill is one guarded GM hit on the held selection (`UnitName('target') == 'Qiraji Warrior'` and alive), so the death and the "
         "despawn read the same unit; the wire's `gone` comes about 5 s after the death (ForcedDespawn(3000), 4.98 s measured on both runs).",
         "D2 (R22): the card expects Sunder Armor 24317 on Tuubid's victim One, the truth; the C++ casts it on himself (`tr:442`), so a red on the "
         "C++ world is the finding for MF1. Its second window [19,23] matches the C++'s 6 s then 15 s; a rows red at [4,8] is the rows' 15 s "
         "first Sunder, a rows timer defect separate from D2.",
         "R23, and what this card separates: the SHEET's D3 says the rows follow the mark whoever leads them and the C++ only in Tuubid's group; "
         "out of the group both worlds read the threat victim, so no target read separates them. What the card reads is the in-group case, in two "
         "sets of three samples, each waited from its own fresh order on One (the second one a later order) and spanning the C++'s 1.4 s re-aim: "
         "the C++ soldier runs no threat selection and re-aims at the mark every 1.4 s (`tr:514-537`, `tr:611-634`), so it stays on the marked "
         "One though Two holds its threat; the rows fix the in-group soldier at its aggro (hold with fixate) and re-aim it every 1.4 s at Tuubid's remembered mark, "
         "so a red on either world is a defect. Two of the three samples of a set must read the marked One (mn=2; a joining captain's Shockwave and disarm can empty Two's selection for one sample, w2-20261201-073726 at 07:40:55.99), and two premises guard each "
         "set: Two's target is the skull (Tuubid's warrior 1178465) at two of the three samples, so a switch to another soldier is nelze; and no order in the "
         "set hit a bot (`player-`), so no order moved the mark off One. On rows Two attacks it continuously, so he is its top threat.",
         "R20 is partly measured: the old-mark removal is not read because the 10 s aura outlasts the 9 s cadence and a repeat mark on One removes "
         "and recasts in one update (no aura field changes); the card reads the cast's go line on any player, and each set's own order's hit on "
         "`player [` (One) as the R23 premise, with a forbid on any `player-` hit in the set. `tr:406-430` (old mark `tr:410-411`). R21: the rows' "
         "first Cleave is at 10 s (1539202 "
         "initial 10000) against the C++'s 8 s, so [7,10] is red on rows: a rows timer defect, not a card defect.",
         "The door 176149 (guid 5090001, rows) is not read here: I1 is aq20-kurinnaxx's row and R29 is E (SHEET 1). R24's threshold is separated: "
         "the coarse GM push stops below 24 %, the 300 hits stop below 21 %, and the client's health read of that band is 20; the extra 10 hit's "
         "pre-hit health is then 20 %, so the C++ (pre-hit health <= 20, `tr:502-508`) enrages on it and a rows HP 20 crosses too, while a rows HP "
         "19 would not enrage here (red). The band premise makes an overshoot nelze, not red.",
        ],
        companion=["Two"],
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the card's boss, the W2 read of "
                     "the AI class) and kills Kurinnaxx: his death is aq20-waves' cited prerequisite (SHEET 5) and the load of Andorov "
                     "(`in:498-505`), whose start the wave's aggro triggers (R4)",
        trash_why="the Setup kills Kurinnaxx as the wave's cited prerequisite (SHEET 5); before Two joins, the three Hive'Zara trash at "
                  "Kurinnaxx's spot (two Wasps 15325, a Stinger 15327) are killed one by one, so a non-GM Two is not aggroed while he joins; the "
                  "card pushes one Qiraji Warrior into [20,21) % (300 hits after a coarse 3000) and kills it with one GM hit, for its Enrage and the "
                  "death despawn (R24, R17); Qeez's and Tuubid's waves are otherwise left standing (the party is god)")




# ---------------------------------------------------------------- Moam
MOAM_E = 15340
MOAM = "Moam"
MOAM_G = 90909
MOAM_X, MOAM_Y = -8851.26, 2263.29  # his spawn (creature row 90909); the card's walk legs and the distance read
MOAM_OUT = (MOAM_X, MOAM_Y - 95.0)  # 95 yd south: beyond his 60 yd sight (bm:93-105)
MOAM_GO = 181069
MOAM_TRAMPLE = 15550
MOAM_DRAIN = 25676
MOAM_DRAIN_POWER = 25671  # 25676's script effect casts this per target (SpellEffects.cpp:3818-3822)
MOAM_FIEND = 15527
MOAM_ENERGIZE = 25685
MOAM_ERUPTION = 25672

MOAM_LUA = (
    "function trtgps() if not trtGF then trtGF = CreateFrame('Frame') trtGF:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtGF:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end return 'gps watch' end "
    "function trtdist() if not (trtGX and trtGY) then return -1 end "
    "return math.sqrt((trtGX + 8851.26) ^ 2 + (trtGY - 2263.29) ^ 2) end "
    "function trtunit(n) for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == n then return 'party' .. i end end "
    "for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and UnitName(u) == n then return u end end return nil end "
    "function trtcombat(n) local u = trtunit(n) if not u then return 'none' end "
    "return (UnitAffectingCombat(u) and 'yes' or 'no') end "
    "function trtpt(n) local u = trtunit(n) if not u then return -1 end return UnitPowerType(u) end "
    "return 'moam helpers'")

COMPANIONS["aq20-moam"] = ["Mago", "Two"]
COMPANION_ROLES.update({"Mago": "ranged", "Two": "tank"})


def arrival_seat(mk, form):
    """The engine's arrival seat at Moam's spot (his spawn Z 21.3093 is ~0.09 yd under the floor): One stands, is not sent to the graveyard."""
    return [E("settle: arrival seated", "trt", after=mk, within=14, mn=1,
              quote="B72: the arrival at Moam's spot (%s) is seated onto the floor by the engine (`settle: arrival seated +0.0xx yd`)" % form),
            F("[UNDERMAP", "console", after=mk,
              quote="B72: One does not fall under Moam after the arrival (%s): no server UNDERMAP line" % form),
            F("worldport: mapId 1 @ [-7991", "trt", after=mk,
              quote="B72: One does not fall to -500 and is not sent to the graveyard (map 1, -7991.57 1557.8) after the arrival (%s)" % form)]


def card_moam():
    setup = solo_setup("Setup: a new instance at Moam, the world proof (W2)", MOAM_G, MOAM,
                       pre_out=pre_out_bots(["Mago", "Two"]), arr="arr1",
                       extra_chk=arrival_seat("arr1", "a worldport from Silithus (map 1) into the new instance"))
    party = party_step(["Mago", "Two"])
    # M1/M2, the first pull: One, still a GM, walks out of Moam's sight, the bots join out there, and he walks back in as a player.
    a = [lua(MOAM_LUA, "the card's Moam helpers: the `.gps` parse, the party units, One's distance to Moam"),
         lua("return trtgps()", "the `.gps` watch is armed: the system reply is parsed in Lua"),
         w(0.5),
         say(".go creature 1178667", "FALLBACK, setup: One beside Flesh Hunter 1178667, the patrol at Moam's outside spot (movement 2, no group)"), w(2),
         gm_kill("Flesh Hunter", mk="kh1", c="FALLBACK: Flesh Hunter 1178667 killed one by one before One walks out, so it cannot aggro the bots at MOAM_OUT"), w(1),
         say(".go creature 1178663", "FALLBACK, setup: One beside the second Flesh Hunter 1178663"), w(2),
         gm_kill("Flesh Hunter", mk="kh2", c="FALLBACK: Flesh Hunter 1178663 killed one by one before One walks out, so it cannot hit One through the wipe"), w(1),
         mark("arr2"), say(".go creature %d" % MOAM_G, "FALLBACK, setup: back at Moam's spot, where his mana read is taken"), w(2),
         mark("pre"), pick(MOAM, every=0.5, mx=16), w(0.5),
         lua("return 'pre mana=' .. UnitMana('target') .. '/' .. UnitManaMax('target')",
             "M2: his mana before the run in: the pool is full (creature_template 15340)"), w(0.5),
         CLEAR, w(0.5),
         walk_to(MOAM_OUT[0], MOAM_OUT[1],
                 "One, still a GM, walks 95 yd south of Moam: the walk-in starts beyond his 60 yd sight (bm:93-105)"), w(14),
         SELF, w(0.5), mark("go1"), say(".gps", GPS), wait_for("chat", "X: ", 20, after="go1"), w(1),
         lua("local d = trtdist() return 'out d=' .. math.floor(d) .. ' ok=' .. ((d >= 65) and 'yes' or 'no')",
             "One's distance to Moam's spot: the walk-in must start beyond his 60 yd sight")]
    a += join_acts(["Mago", "Two"], role={"Mago": "ranged", "Two": "tank"}, attack=False, tag="a")
    a += [mark("off"), say(".gm off", "One is a player 95 yd from Moam"), w(1), say(".gm visible on"), w(0.5),
          mark("in"), walk_to(MOAM_X, MOAM_Y - 50.0,
                              "the walk in, first leg to 50 yd: at 60 yd his sight takes One (bm:93-105)"),
          mark("at50"),
          wait_for("wire", att(MOAM_E), 30, after="in", mk="a", c="his sight takes the player; the mark is his attack start"),
          stamp("trtA"),
          mark("z0"), lua("return 'zone mago=' .. trtcombat('Mago') .. ' two=' .. trtcombat('Two')",
                          "M2: the aggro's zone: both bots in combat, before any `.bot attack` (they were told nothing yet)"), w(1),
          pick(MOAM, every=0.5, mx=16), w(0.5),
          mark("m1r"), lua("return 'mana1 ok=' .. ((GetTime() - trtA < 4.5 and UnitMana('target') * 100 < UnitManaMax('target')) and 'yes' or 'no') "
                          ".. ' m=' .. UnitMana('target')",
                          "M2: his mana on the first aggro, under 1 % of the pool and before the first drain (a+5)"), w(0.5),
          walk_to(MOAM_X, MOAM_Y, "the rest of the walk in to his spot"),
          say(".bot attack Mago", "the player's own bot command: Mago attacks One's target (his mana is the drain's)"), w(0.5),
          say(".bot attack Two", "the player's own bot command: Two attacks One's target (the second threat, the tank)"), w(0.5),
          mark("bm0"), lua("return 'botmana ok=' .. ((trtpt('Mago') == 0 and trtpt('Two') ~= 0) and 'yes' or 'no') "
                          ".. ' mago=' .. trtpt('Mago') .. ' two=' .. trtpt('Two')",
                          "the bots' power types: Mago a mana user, Two not (M4's attribution)"), w(1),
          hold_until("trtA", 14)]
    acts, m1s = slot_read(4, "m1s", 1, "M2 (`bm:79-91` / 1534002): `.debug instancedata 4` = 1 (IN_PROGRESS) at his aggro")
    a += acts + [hold_until("trtA", 24), mark("m1e")]
    c = arrival_seat("arr2", "a same-map `.go` from the Flesh Hunter's spot in map 509") + [
         E("out d=", "lua", after="go1", within=10, mn=1, premise=True,
           quote="One's distance to Moam was read (`.gps` parsed in Lua); otherwise the walk-in cannot be judged"),
         E("ok=yes", "lua", after="go1", within=10, mn=1, premise=True,
           quote="One stands more than 60 yd from Moam before the walk-in; otherwise M1 cannot be judged"),
         E("pre mana=26200/26200", "lua", after="pre", within=4, mn=1, premise=True,
           quote="M2 (`bm:83-87`, creature_template 15340): his pool is full (26200) before the run in; otherwise the emptied-mana read "
                 "cannot be judged"),
         F(att(MOAM_E), "wire", after="off", before="in", premise=True,
           quote="Moam's sight did not take One before he walked in (One was beyond 60 yd); otherwise M1 cannot be judged"),
         E(att(MOAM_E), "wire", after="in", before="at50+3", mn=1,
           quote="M1 (`bm:93-105` / 1534004): a player 50-60 yd away is taken (beyond any default aggro radius)"),
         F("attack start by 15335 ", "wire", after="kh1", before="z0", premise=True,
           quote="the two Flesh Hunter patrols (1178667, 1178663) are dead before One walks out: neither pulls the bots at MOAM_OUT nor "
                 "hits One through the wipe (15335 Flesh Hunter); otherwise the zone and the wipe cannot be judged"),
         E("hp- 15335 0/", "wire", after="kh1", within=30, mn=2, premise=True,
           quote="both Flesh Hunters 1178667/1178663 are dead before the walk out"),
         # M2's emote is a text emote heard within 40 yd, Moam pulls One at 50-60 yd: not measurable by One
         m1s,
         E("mana1 ok=yes", "lua", after="m1r", within=4, mn=1,
           quote="M2 (`bm:71`, `bm:83-87`, ScriptedAI.cpp:105): his mana is emptied at the aggro (under 1 % of 26200; the rows 1534002 do "
                 "too)"),
         E("zone mago=yes two=yes", "lua", after="z0", within=5, mn=1,
           quote="M2 (`bm:79-91`): the aggro takes the zone (SetInCombatWithZone): both bots in combat, before any `.bot attack` (they "
                 "were told nothing yet)"),
         E("botmana ok=yes", "lua", after="bm0", within=6, mn=1, premise=True,
           quote="Mago's power type is mana (0) and Two's is not (`UnitPowerType` by raid name; a warrior's `UnitManaMax` is his rage "
                 "maximum); otherwise a bot Drain Mana hit cannot be attributed to Mago (M4)"),
         E("spell %d by %d hit on player-" % (MOAM_DRAIN_POWER, MOAM_E), "wire", after="a", before="m1e", mn=1,
           quote="M4 (`bm:213-219`, `ra:229-240`): Drain Mana (25676's per-target effect 25671) drains Mago, the mana user (the bot's name "
                 "has a per-world suffix, so the combat log's name cannot match; One's combat log has no power-drain line)"),
         E("spell %d by %d" % (MOAM_DRAIN, MOAM_E), "wire", after="a", before="m1e", mn=1,
           quote="M4 (`bm:213-219` / 1534012): Drain Mana 25676 is cast in the pull; partly measured: one mana user, no cap or 1 % read"),
         F("spell %d by %d hit on player [" % (MOAM_DRAIN, MOAM_E), "wire", after="a", before="m1e",
           quote="M4 (`ra:229-240` / spell_target_condition 25676): One, a warrior with no mana, is never a Drain Mana target"),
         F("spell %d by %d hit on player [" % (MOAM_DRAIN_POWER, MOAM_E), "wire", after="a", before="m1e",
           quote="M4 (`ra:229-240` / spell_target_condition 25676): the per-target effect 25671 never hits One, a warrior with no mana"),
         god_premise("Mago", "a"), god_premise("Two", "a"), near_premise("Mago", "a"), near_premise("Two", "a")]
    st_aggro = Step("Aggro", "One walks into Moam as a player 95 yd out: the aggro at 50-60 yd, his mana emptied, the zone, the first "
                             "Drain Mana read on Mago by the wire's 25671 hit line", a, c)
    # The wipe: the bots log out and wait in Stormwind, One dies, Moam evades and resets (slot 4 back to 0), One is raised.
    a = pre_out_bots(["Mago", "Two"]) + [
        mark("tw"), say(".tele name Mago Stormwind",
                        "FALLBACK, setup: Mago waits offline in Stormwind, out of the instance and Moam's 60 yd sight"), w(2),
        say(".tele name Two Stormwind",
            "FALLBACK, setup: Two waits offline in Stormwind, out of the instance and Moam's 60 yd sight"), w(2)]
    a += die_acts("gd", "wp") + [
        wait_for("wire", "attack stop by %d" % MOAM_E, 25, after="gd", mk="ev",
                 c="the wipe: with the bots offline and One dead he evades (the wire's attack stop)"),
        w(2)]
    a += [w(8), SELF, w(0.5), say(".gm on", "FALLBACK: GM before the raise: One's corpse lies inside his 60 yd sight (bm:93-105)"), w(0.5),
          mark("rv"), say(".revive", "FALLBACK: One is raised"), w(1.5), say(".god on", "One cannot die again"), w(1)]
    acts, w0 = slot_read(4, "w0", 0,
                         "M2 (`bm:64-77`, `bm:76` Reset / 1534001): after the wipe and his evade `.debug instancedata 4` = 0 (NOT_STARTED)",
                         premise=True)
    a += acts + [w(4)]
    c = [E("(offline) to Stormwind", "chat", after="tw", within=8, mn=2, premise=True,
           quote="both bots wait offline in Stormwind before the second pull (an online bot follows One back to the boss and pulls him "
                 "early)"),
         F("attack start by 15335 ", "wire", after="tw", before="w0", premise=True,
           quote="the two Flesh Hunter patrols (1178667, 1178663) are dead: no 15335 attacks One through the wipe (15335 Flesh "
                 "Hunter); otherwise the wipe cannot be judged"),
         god_check("gd"),
         E("hp- player 0/", "wire", after="gd", before="w0", mn=1, premise=True,
           quote="One died (the wipe); otherwise the second aggro cannot be judged"),
         E("attack stop by %d" % MOAM_E, "wire", after="gd", before="w0", mn=1, premise=True,
           quote="Moam evaded after the wipe (the wire's attack stop); otherwise his reset cannot be judged"),
         F(att(MOAM_E), "wire", after="rv", before="w0", premise=True,
           quote="Moam did not pull again after his evade (One raised as a GM); otherwise his reset cannot be judged"),
         w0]
    st_wipe = Step("Wipe", "The bots log out and One dies: Moam evades and slot 4 is back to 0; One is raised, GM and god again",
                   a, c)
    # D10: a wipe inside the stone. One pulls alone (the bots wait offline in Stormwind since the Wipe), stays at the 50 yd leg so the
    # stone stands 50 yd from his home, and dies once Energize 25685 is on him. C++: the next SelectHostileTarget finds an empty threat
    # list and evades (Unit.cpp:8245-8248 -> ScriptedAI.cpp:88-106): the aura goes (RemoveAurasAtReset), he runs home, Reset sets slot 4
    # to 0, and no eruption or full-mana emote follows (bm:142-143). Rows: the stone's hold (1534005 step 7, COMBAT_HOLD 1 with flag 0x4)
    # never self-evades; he evades only after 1534006 releases him at full mana. The step waits for that release so both modes leave Moam
    # reset for the Fight.
    a = [say(".go creature %d" % MOAM_G, "FALLBACK, setup: One beside Moam's spot after the Wipe's raise"), w(2), CLEAR, w(0.5),
         walk_to(MOAM_OUT[0], MOAM_OUT[1],
                 "One, a GM, walks 95 yd south of Moam: the solo pull starts beyond his 60 yd sight (bm:93-105)"), w(14),
         mark("off3"), say(".gm off", "One is a player 95 yd from Moam (the bots stay offline: One is the whole party)"), w(1),
         say(".gm visible on"), w(0.5),
         mark("in3"), walk_to(MOAM_X, MOAM_Y - 50.0,
                              "the solo walk in to 50 yd, and One stays there: the stone stands 50 yd south of his home"),
         wait_for("wire", att(MOAM_E), 30, after="in3", mk="a3", c="the solo pull: his sight takes the player"),
         wait_for("wire", "aura+ %d %d" % (MOAM_E, MOAM_ENERGIZE), 110, after="a3", mk="st3",
                  c="the stone: Energize 25685 is on him (a+90, bm:177-201 / 1534005)"), w(1.5)]
    a += die_acts("gd3", "wp3") + [w(4)]
    acts, w3s = slot_read(4, "w3s", 0,
                          "D10 (`bm:64-77` via the evade, Unit.cpp:8245-8248): a wipe inside the stone evades him at once: `.debug "
                          "instancedata 4` = 0 (NOT_STARTED) about 5 s after One's death, while the stone would still last")
    a += acts + [
        wait_for("wire", "aura- %d %d" % (MOAM_E, MOAM_ENERGIZE), 80, after="st3", mk="r3",
                 c="the stone is over in both modes before the Fight: at the evade (C++, already seen) or at the full-mana release (rows)"),
        w(8), SELF, w(0.5), say(".gm on", "FALLBACK: GM before the raise: One's corpse lies inside his 60 yd sight (bm:93-105)"), w(0.5),
        mark("rv3"), say(".revive", "FALLBACK: One is raised"), w(1.5), say(".god on", "One cannot die again"), w(1),
        say(".go creature %d" % MOAM_G, "FALLBACK, setup: One back beside Moam's spot, as the Wipe leaves him for the Fight"), w(2)]
    acts, w3e = slot_read(4, "w3e", 0, "Moam is reset before the Fight (slot 4 = 0 in both modes, after the rows' late evade too)",
                          premise=True)
    a += acts + [w(2), mark("z3")]
    c = [F(att(MOAM_E), "wire", after="off3", before="in3", premise=True,
           quote="Moam's sight did not take One before the solo walk-in (One was beyond 60 yd); otherwise the stone wipe cannot be judged"),
         E(att(MOAM_E), "wire", after="in3", within=30, mn=1, premise=True,
           quote="the solo pull took One (his attack start); otherwise the stone wipe cannot be judged"),
         E("aura+ %d %d" % (MOAM_E, MOAM_ENERGIZE), "wire", after="a3", within=110, mn=1, premise=True,
           quote="the stone came (Energize 25685 on him, bm:177-201 / 1534005); otherwise a wipe inside it cannot be judged"),
         F("aura- %d %d" % (MOAM_E, MOAM_ENERGIZE), "wire", after="st3", before="gd3", premise=True,
           quote="the stone still stood when One's god mode went off (no Energize removal before it; his death, by the fiends or "
                 "`.die`, follows within seconds); otherwise the wipe was not inside it"),
         god_check("gd3")] + die_checks("gd3", MOAM_E, MOAM, "z3") + [
         E("aura- %d %d" % (MOAM_E, MOAM_ENERGIZE), "wire", anchor="hp- player 0/", anchor_log="wire", after="gd3", plus=0, within=4, mn=1,
           quote="D10 (Unit.cpp:8245-8248, ScriptedAI.cpp:88-90, Creature.cpp:3548-3566): with the party dead inside the stone he evades in "
                 "the next tick and the evade strips Energize 25685 (no NOT_REMOVED_ON_EVADE flag): the stone ends at the wipe, not at full mana"),
         E("move %d run to %.1f %.1f" % (MOAM_E, MOAM_X, MOAM_Y), "wire", anchor="hp- player 0/", anchor_log="wire", after="gd3", plus=0,
           within=4, mn=1,
           quote="D10 (ScriptedAI.cpp:95-96): the evade sends him home from the stone, 50 yd, at once (MoveTargetedHome to his spawn "
                 "-8851.3 2263.3)"),
         w3s,
         F("bristles with energy!", "chat", after="gd3", before="z3",
           quote="D10 (`bm:142-143`, `bm:146-163`): after a wipe inside the stone no full-mana emote -1509001 follows: the evade took the "
                 "aura first, so the stone's end branch is never entered"),
         F("spell %d by %d" % (MOAM_ERUPTION, MOAM_E), "wire", after="gd3", before="z3", any_=["start %d by %d" % (MOAM_ERUPTION, MOAM_E)],
           quote="D10 (`bm:146-163`): no Arcane Eruption 25672 after a wipe inside the stone"),
         F(att(MOAM_E), "wire", after="rv3", before="z3", premise=True,
           quote="Moam did not pull again after the raise (One a GM); otherwise his reset cannot be judged"),
         w3e]
    st_stone = Step("Stone wipe", "One pulls Moam alone and dies inside the stone: Moam evades at once -- Energize goes, he runs home, "
                                  "slot 4 is back to 0, no eruption or full-mana emote; One is raised, GM and god again", a, c)
    # The stone's 90 s end. One pulls alone again and stays at the 50 yd leg; once Energize 25685 is on him, his mana is set back to 1 every
    # 15 s (the Energize gives 500/s, so he never reaches full mana), and the stone must end by its own 90 s: the C++'s timer clamp
    # (the timer no longer wraps under 0) and the rows' timeout event (1534007) both release him at 90 s. Then One dies, as in the
    # Stone wipe, and Moam is reset for the Fight.
    a = [say(".go creature %d" % MOAM_G, "FALLBACK, setup: One beside Moam's spot"), w(2), CLEAR, w(0.5),
         walk_to(MOAM_OUT[0], MOAM_OUT[1],
                 "One, a GM, walks 95 yd south of Moam: the solo pull starts beyond his 60 yd sight (bm:93-105)"), w(14),
         mark("off4"), say(".gm off", "One is a player 95 yd from Moam"), w(1),
         say(".gm visible on"), w(0.5),
         mark("in4"), walk_to(MOAM_X, MOAM_Y - 50.0, "the solo walk in to 50 yd, where One stays"),
         wait_for("wire", att(MOAM_E), 30, after="in4", mk="a4", c="the solo pull: his sight takes the player"),
         wait_for("wire", "aura+ %d %d" % (MOAM_E, MOAM_ENERGIZE), 110, after="a4", mk="st4",
                  c="the stone: Energize 25685 is on him (a+90, bm:177-201 / 1534005)")]
    for k in range(6):
        a += [w(4.0 if k == 0 else 12.0), pick(MOAM, every=0.5, mx=16), w(0.5),
              say(".modify mana 1 26200", "FALLBACK: Moam's mana back to 1 so the Energize never fills it (the stone must end by its 90 s)"), w(1),
              lua("return 'tm4 low=' .. tostring(UnitManaMax('target') == 26200 and UnitMana('target') < 9000)",
                  "his mana on the client's selection right after the reset: low, so the selection is Moam"), w(1.5)]
    a += [wait_for("wire", "aura- %d %d" % (MOAM_E, MOAM_ENERGIZE), 40, after="st4", mk="r4",
                   c="the stone ends by its timer, with his mana far from full"), w(2)]
    a += die_acts("gd4", "wp4") + [w(4)]
    acts, w4s = slot_read(4, "w4s", 0, "after One's death he evades: slot 4 = 0")
    a += acts + [
        w(8), SELF, w(0.5), say(".gm on", "FALLBACK: GM before the raise"), w(0.5),
        mark("rv4"), say(".revive", "FALLBACK: One is raised"), w(1.5), say(".god on", "One cannot die again"), w(1),
        say(".go creature %d" % MOAM_G, "FALLBACK, setup: One back beside Moam's spot, as the Wipe leaves him for the Fight"), w(2)]
    acts, w4e = slot_read(4, "w4e", 0, "Moam is reset before the Fight (slot 4 = 0)", premise=True)
    a += acts + [w(2), mark("z4")]
    c = [F(att(MOAM_E), "wire", after="off4", before="in4", premise=True,
           quote="Moam's sight did not take One before the solo walk-in; otherwise the stone's timeout cannot be judged"),
         E(att(MOAM_E), "wire", after="in4", within=30, mn=1, premise=True,
           quote="the solo pull took One (his attack start); otherwise the stone's timeout cannot be judged"),
         E("aura+ %d %d" % (MOAM_E, MOAM_ENERGIZE), "wire", after="a4", within=110, mn=1, premise=True,
           quote="the stone came (Energize 25685 on him); otherwise its timeout cannot be judged"),
         E("tm4 low=true", "lua", after="st4", before="r4", mn=5, premise=True,
           quote="the mana resets reached Moam (his mana read low after at least five of the six); otherwise the stone's timeout cannot be "
                 "told from a full-mana end"),
         E("aura- %d %d" % (MOAM_E, MOAM_ENERGIZE), "wire", anchor="aura+ %d %d" % (MOAM_E, MOAM_ENERGIZE), anchor_log="wire", after="a4",
           plus=88, within=4, mn=1,
           quote="the stone's timeout (`bm:146-167` with the timer clamped; rows event 1534007): with his mana held at 1 the stone ends "
                 "90 s after the Energize aura (88-92 s), not at full mana (~50 s) and not never"),
         E("aura- %d %d" % (MOAM_E, MOAM_ENERGIZE), "wire", after="st4", before="r4+1", mn=1, mx=1,
           quote="the stone ends exactly once"),
         E("spell %d by %d" % (MOAM_ERUPTION, MOAM_E), "wire", after="st4", before="r4+3", mn=1,
           quote="the stone's end casts Arcane Eruption 25672 (any result: a resist line still counts)"),
         god_check("gd4")] + die_checks("gd4", MOAM_E, MOAM, "z4") + [
         w4s,
         F(att(MOAM_E), "wire", after="rv4", before="z4", premise=True,
           quote="Moam did not pull again after the raise (One a GM); otherwise his reset cannot be judged"),
         w4e]
    st_timeout = Step("Stone timeout", "One pulls Moam alone, his mana is held at 1 inside the stone: the stone ends by its own 90 s, "
                                       "with Arcane Eruption; One dies, Moam resets, One is raised", a, c)
    # The second pull and the long fight: M2's second mana read, M3, M4, M6-M9.
    a = [mark("pre2"), pick(MOAM, every=0.5, mx=16), w(0.5),
         lua("return 'pre mana=' .. UnitMana('target') .. '/' .. UnitManaMax('target')",
             "M2: his mana before the second run in: the pool is full again after the evade"), w(0.5), CLEAR, w(0.5),
         walk_to(MOAM_OUT[0], MOAM_OUT[1],
                 "One, a GM again, walks 95 yd south of Moam: the bots join out of his 60 yd sight"), w(14)]
    a += join_acts(["Mago", "Two"], role={"Mago": "ranged", "Two": "tank"}, attack=False, tag="b")
    a += [mark("off2"), say(".gm off", "One is a player 95 yd from Moam"), w(1), say(".gm visible on"), w(0.5),
          mark("in2"), walk_to(MOAM_X, MOAM_Y - 50.0, "the second walk in, first leg to 50 yd: at 60 yd his sight takes One (bm:93-105)"),
          wait_for("wire", att(MOAM_E), 30, after="in2", mk="a2", c="the second pull: his sight takes the player"),
          stamp("trtA"), pick(MOAM, every=0.5, mx=16), w(0.5),
          mark("m2r"), lua("return 'mana2 ok=' .. ((GetTime() - trtA < 4.5 and UnitMana('target') * 100 < UnitManaMax('target')) and 'yes' or 'no') "
                          ".. ' m=' .. UnitMana('target')",
                          "M2: his mana on the second aggro, emptied again by the evade's Reset (`UnitMana('target')`)"), w(1),
          walk_to(MOAM_X, MOAM_Y, "the rest of the second walk in to his spot"),
          say(".bot attack Mago", "Mago attacks One's target"), w(0.5),
          say(".bot attack Two", "Two attacks One's target (the tank, the top aggro before the stone)"), w(0.5)]
    acts, m2s = slot_read(4, "m2s", 1,
                          "M2 (`bm:79-91` / 1534002): `.debug instancedata 4` = 1 (IN_PROGRESS) again at the second aggro")
    a += acts
    tl = TL("trtA", "g", anchor=(att(MOAM_E), "wire", "a2"))
    tl.do(87, [pick(MOAM, every=0.5, mx=16), w(0.5), mark("b0"),
               lua("return 'boss target=' .. tostring(UnitName('targettarget'))",
                   "the boss's victim before the stone (a+87): the client's target-of-target with Moam selected"), w(1)])
    a += tl.acts()
    a += [wait_for("wire", "aura+ %d %d" % (MOAM_E, MOAM_ENERGIZE), 100, after="a2", mk="st0",
                   c="M6: the stone at 90 s (bm:177-201): read from the wire, because the emote -1509028 is a text emote heard only within 40 yd and the tank holds him about 35 yd from One"), w(0.5),
          mark("n0"), say(".npc near 60", "FALLBACK, a GM read: the three Mana Fiends at his side (the tank holds him about 35 yd from "
                                          "One's spot; `.npc near` replies with a 'gameobjects' footer)"), w(2.5), mark("n0e"),
          mark("f0"), pick("Mana Fiend", every=0.5, mx=16),
          lua("return 'fiend sel=' .. tostring(UnitName('target'))",
              "M7: a Mana Fiend selected (`TargetByName` until it is on the client)"), w(0.5),
          lua("return 'fiend target=' .. tostring(UnitName('targettarget'))",
              "M7: the fiend's target, the client's target-of-target"), w(0.5),
          pick(MOAM, every=0.5, mx=16), w(0.5), FACE,
          wait_for("wire", "aura- %d %d" % (MOAM_E, MOAM_ENERGIZE), 240, after="st0", mk="st1",
                   c="M8: the stone ends (Energize 25685 removed, bm:160): read from the wire, because the full-mana emote -1509001 is "
                     "a text emote heard only within 40 yd and One stands about 50 yd off"),
          w(0.5), pick(MOAM, every=0.5, mx=16), w(0.5), mark("v1"),
          lua("return 'boss target=' .. tostring(UnitName('targettarget'))", "M8: his victim after the stone"), w(1),
          w(10), mark("f1e")]
    # M5: his mana is set to full by a GM command outside the stone (the drain gives about 12 of the 26 needed in 90 s); `.modify mana`
    # sets the maximum too, so the real maximum is passed twice. One stands beside Two, who tanks him, so the text emote (40 yd) is heard.
    a += [say(".appear Two", "FALLBACK: One beside Two, the tank, within 40 yd of Moam where the full-mana text emote is heard"), w(1.5),
          pick(MOAM, every=0.5, mx=16), w(0.5), mark("m5"),
          say(".modify mana 26200 26200", "FALLBACK, a GM command: Moam's mana set to his full 26200 outside the stone (the real drain "
                                          "cannot fill it in a fight)"), w(3), mark("m5e")]
    c = [F(att(MOAM_E), "wire", after="off2", before="in2", premise=True,
           quote="Moam's sight did not take One before the second walk-in (One was beyond 60 yd); otherwise the fight cannot be judged"),
         E(att(MOAM_E), "wire", after="in2", before="m2s", mn=1, premise=True,
           quote="the second pull took One (his attack start); otherwise the fight cannot be judged"),
         # M2's emote is a text emote heard within 40 yd, Moam pulls One at 50-60 yd: not measurable by One
         E("pre mana=26200/26200", "lua", after="pre2", within=4, mn=1, premise=True,
           quote="M2 (`bm:64-77`, `bm:83-87`): after the wipe's evade his mana is full again (out of combat he refills 1/3 a tick); "
                 "otherwise the second emptied-mana read cannot be judged"),
         E("mana2 ok=yes", "lua", after="m2r", within=4, mn=1,
           quote="M2 (`bm:71`, `bm:83-87`, ScriptedAI.cpp:105): the evade's Reset clears the first-aggro flag, so the second aggro "
                 "empties his mana too (same in the rows, 1534002)"),
         m2s,
         W(tl, starts(MOAM_TRAMPLE, MOAM_E), 4, 88,
           "M3 (`bm:204-210` / 1534011): Trample at 6 s then every 15 s (casts at a+6, 21, 36, 51, 66, 81)", mn=5, mx=6),
         W(tl, starts(MOAM_DRAIN, MOAM_E), 4, 41,
           "M4 (`bm:213-219` / 1534012): Drain Mana 25676 every 7 s, first at 5 s (casts at a+5, 12, 19, 26, 33, 40; partly measured: "
           "one mana user, no 6-target cap or 1 % filter read)", mn=5, mx=6),
         F("spell %d by %d hit on player [" % (MOAM_DRAIN, MOAM_E), "wire", after="a2", before="f1e",
           quote="M4 (`ra:229-240` / spell_target_condition 25676): One, a warrior with no mana, is never a Drain Mana target"),
         F("spell %d by %d hit on player [" % (MOAM_DRAIN_POWER, MOAM_E), "wire", after="a2", before="f1e",
           quote="M4 (`ra:229-240` / spell_target_condition 25676): the per-target effect 25671 never hits One, a warrior with no mana"),
         E("boss target=Two", "lua", after="b0", within=6, mn=1, premise=True,
           quote="Two (the tank) holds the top aggro before the stone (a+87); otherwise M6/M7/M8's kept victim cannot be judged"),
         W(tl, "aura+ %d %d" % (MOAM_E, MOAM_ENERGIZE), 88, 94,
           "M6 (`bm:177-201` / 1534005): the stone at 90 s", log="wire"),
         E("aura+ %d %d" % (MOAM_E, MOAM_ENERGIZE), "wire", after="a2", within=100, mn=1,
           quote="M6 (`bm:177-201`): Energize 25685 (the stone's aura) is on him"),
         E("attack stop by %d" % MOAM_E, "wire", anchor=starts(MOAM_ENERGIZE, MOAM_E), anchor_log="wire", after="a2", plus=0,
           within=2, mn=1, quote="M6 (`bm:184-197`): at the stone he AttackStops: the stop comes in the same tick as the Energize 25685 "
                 "cast start, before its aura (CAST_OK first, then AttackStop); both worlds"),
         E("Found near", "chat", after="n0", before="n0e", mn=1, premise=True,
           quote="the `.npc near` read answered"),
         E("entry %d" % MOAM_FIEND, "chat", after="n0", within=4, mn=3, mx=3,
           quote="M6 (`bm:177-201`): three Mana Fiends 15527 at x+2 (the `.npc near` lines)"),
         E("fiend sel=Mana Fiend", "lua", after="f0", within=10, mn=1, premise=True,
           quote="a Mana Fiend is on the client's selection for M7's target read; otherwise cannot judge"),
         E("fiend target=Two", "lua", after="f0", within=12, mn=1,
           quote="M7 (`bm:116-138`): a Mana Fiend attacks the top-aggro target Two (the client's target-of-target)"),
         E("melee by %d on player-" % MOAM_FIEND, "wire", after="st0", within=8, mn=1,
           quote="M7 (`bm:116-138`): a fiend's swing lands on a bot, the top aggro (the summon attacks in its spawn tick, so the wire "
                 "has no attack-start line for it; `player-<guid>` is a bot)"),
         F("spell %d by %d" % (MOAM_TRAMPLE, MOAM_E), "wire", after="st0", before="st1",
           quote="M9 (`bm:146-167`): no Trample in the stone"),
         F("spell %d by %d" % (MOAM_DRAIN, MOAM_E), "wire", after="st0", before="st1",
           quote="M9 (`bm:146-167`): no Drain Mana in the stone"),
         E("aura- %d %d" % (MOAM_E, MOAM_ENERGIZE), "wire", after="st0", within=240, mn=1,
           quote="M8 (`bm:146-167`): the stone ends at full mana (Energize 25685 removed with the eruption; Energize 500/s from ~13k: "
                 "~25-35 s, the wait's 240 s covers the worst case). The emote -1509001 is a text emote (40 yd) and One stands ~50 yd "
                 "off, so the wire's aura line is read"),
         E("spell %d by %d" % (MOAM_ERUPTION, MOAM_E), "wire", after="st0", before="st1+3", mn=1,
           quote="M8 (`bm:146-167`): Arcane Eruption 25672 at the stone's end (any result: a resist line still counts)"),
         E("melee by %d on player-" % MOAM_E, "wire", after="st1", within=10, mn=1,
           quote="M8 (`bm:146-167`): after the stone he swings at a bot again (w1 first swing +6 s after the eruption's knockback, w2 in its tick)"),
         E("boss target=Two", "lua", after="v1", within=4, mn=1,
           quote="M8 (`bm:146-167`): after the stone he attacks the kept victim Two again (partly measured: Two is also the top aggro)"),
         E("spell %d by %d" % (MOAM_ERUPTION, MOAM_E), "wire", after="m5", before="m5e", mn=1,
           any_=["start %d by %d" % (MOAM_ERUPTION, MOAM_E)],
           quote="M5 (`bm:170-174` / 1534006): outside the stone with his mana at the maximum he casts Arcane Eruption 25672 (the "
                 "rows' event 1534006 fires at mana 100-99 %)"),
         E("bristles with energy!", "chat", after="m5", before="m5e", mn=1,
           quote="M5 (`bm:170-174` / 1534006): the full-mana emote -1509001 follows the eruption (a text emote, heard within 40 yd: One "
                 "stands beside Two)"),
         god_premise("Mago", "b"), god_premise("Two", "b"), near_premise("Mago", "b"), near_premise("Two", "b")]
    st_fight = Step("Fight", "The second pull: mana emptied again after the reset, Trample and Drain Mana, the stone at 90 s with three "
                             "fiends and a fiend on Two, the full-mana end and the kept victim, then his mana set to full outside the "
                             "stone: Arcane Eruption and the emote", a, c)
    # M10: his death, the spoils and slot 4 done.
    a = [say(".go creature %d" % MOAM_G, "FALLBACK, setup: One beside Moam's live spot for the kill, inside the wire's 60 yd hp range "
                                         "(the eruption's knockback and the tank leave him 60-90 yd off)"), w(2),
         gm_kill(MOAM, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"), w(1.5)]
    acts, sl = slot_read(4, "sl", 3, "M10 (`bm:107-114` / 1534003): `.debug instancedata 4` = 3 (DONE) once he is dead")
    a += acts + [mark("d1"), say(".gobject near 400", "FALLBACK, a GM read: his spoils 181069"), w(2.5), mark("d1e")]
    c = [E("hp- %d 0/" % MOAM_E, "wire", after="dd", before="d1", mn=1,
           quote="M10 (`bm:107-114`): he died (the raid's damage, `.damage`)"),
         sl,
         E("Found near gameobjects", "chat", after="d1", before="d1e", mn=1, premise=True,
           quote="the `.gobject near` read answered"),
         E("Entry %d" % MOAM_GO, "chat", after="d1", before="d1e", mn=1,
           quote="M10 (`bm:107-114`): his spoils GO 181069 stands at his spot (the 4-day respawn is not read)")]
    st_death = Step("Death", "One kills Moam: slot 4 done and his spoils 181069 stand at his spot", a, c)
    add("aq20-moam", "Moam",
        "Ruins of Ahn'Qiraj: Moam -- the walk-in, mana emptied at both aggroes, Trample, Drain Mana, the stone and its fiends, the "
        "full-mana eruption, a wipe inside the stone (D10), his death (M1-M10)",
        finish(setup, [party, st_aggro, st_wipe, st_stone, st_timeout, st_fight, st_death]), 1100,
        ["Measures the arrival at Moam's spot (the engine's arrival seat: `settle: arrival seated` in trt.log within 14 s, no `[UNDERMAP` "
         "in the world console, no graveyard worldport), both as a worldport from Silithus (the Setup) and as a same-map `.go` (the first "
         "aggro's start); W2, M1-M10: a player who walks within 60 yd takes his aggro (M1, the first leg stops 50 yd out); slot 4 in progress "
         "and his mana emptied at the first aggro (M2; the aggro emote is not measurable by One: a text emote is heard within 40 yd and "
         "he pulls One at 50-60 yd); Trample's cadence (M3); Drain Mana draining Mago, the only "
         "mana user, read by the wire's 25671 hit line, and never One (M4; the 7 s cadence is counted, the 6-target cap and the 1 % filter "
         "are not read); the stone at 90 s with Energize, three Mana Fiends, AttackStop and a fiend on the top-aggro tank (M6, M7); no "
         "Trample/Drain Mana inside the stone (M9); the stone's end at full mana (the Energize aura's removal), Arcane Eruption and the kept victim "
         "(M8); Arcane Eruption and the full-mana emote when a GM command sets his mana to the maximum outside the stone (M5); his death with slot 4 done and the spoils 181069 (M10). His mana is emptied at BOTH aggroes: the SHEET's D4 (first "
         "aggro only) is false and under correction by the maintainer; the C++'s first-aggro guard is dead code (Reset at `bm:71` clears "
         "it on every evade, ScriptedAI.cpp:105) and the rows empty it at every aggro (1534002), so `UnitMana` is read emptied at the "
         "first and at the second pull. A wipe inside the stone (D10, its own solo pull between the Wipe and the Fight): with One, the "
         "whole party, dead while Energize 25685 is on him, he evades in the next tick: the aura goes, he runs 50 yd home, slot 4 is 0 "
         "about 5 s later, and neither the full-mana emote nor Arcane Eruption follows (Unit.cpp:8245-8248, ScriptedAI.cpp:88-106, bm:142-143).",
         "Premises, never red for a missing setup: One beyond 60 yd before each walk-in and no aggro before it; Moam's mana full "
         "(26200) before each pull; the `.gps` distance and the `.npc near`/`.gobject near` replies; both bots offline in Stormwind "
         "before each pull, and in the raid, near One and god after each join (both joins read); One's death in the wipe and Moam's "
         "evade; the bot Two as the boss's victim before the stone (the client's target-of-target); Mago's power type is mana and Two's "
         "is not, so a bot drain in the log is Mago's; the solo pull's aggro and its stone (Energize on him) before One's death, and "
         "Moam reset (slot 4 = 0) at the end of the Stone wipe. Two is the tank and Mago the ranged companion.",
         "Partly measured: M1's feign-death half (D7: accepted, the rows' pull cannot leave out a feigning player; not claimed); M6's "
         "'every 90 s' repetition (only the first stone is read; the stone is a phase in the rows and the C++ timer underflows, D5/MF2, "
         "so only its full-mana end is claimed); M4's 6-target cap and 1 % filter (the 7 s cadence is counted); M8's kept victim (Two is "
         "both the memorized victim and the top aggro, so `bm:154-156` cannot be told from a plain threat pick); M10's 4-day respawn "
         "(only the GO at the death is read). M5 cannot be reached by the drain: full mana outside the stone needs ~26 drains in 90 s "
         "and one mage gives ~12, and at the stone's end the eruption has already spent 25000, so `bm:170-174` is not entered by play. "
         "The card sets his mana with the GM command `.modify mana 26200 26200` after the stone (the first number sets the maximum "
         "too) and reads the eruption and the emote; the drain itself is M4's.",
         "Both stop at the stone; C++ re-takes the top-aggro target one tick later (SelectHostileTarget, `bm:131`), the rows hold no "
         "target until the release; neither swings in the stone; both end on the same victim. D10 is read by the Stone wipe step: the rows' "
         "stone hold (1534005 step 7, COMBAT_HOLD 1 with flag 0x4 NO_SELF_EVADE) skips the self-evade on an empty threat list and no Moam row "
         "checks a wipe, so on the rows he stays in the stone until 1534006 releases him at full mana and evades only then; the C++ evades at "
         "once. The step is not expect_fail (the rows must equal the C++); a red on w1 there is a rows defect for the package. The spot needs a release with "
         "the arrival seat (b72, SHEET 7): the TC release `trt-0.2.1-b0e07d24e` is named but not shown to carry it - check before the "
         "first run.",
         "One is a player for every pull (`.gm off`); the GM is used for the setup, the `.gps`/`.npc near`/`.gobject near` reads, the "
         "wipe's `.die` and the kill. The wire names One as `hit on player [` and a bot as `player-<guid> [`, so the Drain Mana target "
         "forbids read One's lines only (a warrior has no mana); the drain on Mago is read on the wire (`spell 25671 by 15340 hit on "
         "player-`: a bot's line; the bot's name has a per-world suffix and One's combat log has no power-drain line). The bots' mana and "
         "combat flags are read from One's client by raid name (`UnitMana`, `UnitAffectingCombat`, `UnitPowerType`); `UnitManaMax` on a "
         "warrior is his rage maximum, so power types name the mana user. The walk-in starts 95 yd south of his spawn (90909: -8851.26 "
         "2263.29) and the first leg stops 50 yd out, where his 60 yd sight must take One."],
        god_off=GOD_OFF)





# ---------------------------------------------------------------- the Obsidian Destroyer
OBS_E = 15338
OBS = "Obsidian Destroyer"
OBS_G = 1178626
OBS_NEIGH_G = 1178627
OBS_CHUNK = 181068
OBS_MANA = 12430
OBS_JOIN = (-9160.0, 1715.0)  # 57 yd from the nearest patrol point (16), west-south of the pair's patrols, clear of the camp: Mago waits here until the pull
OBS_FAR = ("TargetByName('Obsidian Destroyer', true) return 'far=' .. ((UnitName('target') == 'Obsidian Destroyer' and "
           "not CheckInteractDistance('target', 4)) and 'yes' or 'no')")
OBS_POOL_READ = ("return 'mana ' .. UnitMana('target') .. ' pool ' .. UnitManaMax('target') .. ' dead=' .. "
                 "tostring(UnitIsDead('target'))")
OBS_MANA_READ = "return 'mana0=' .. ((not UnitIsDead('target') and UnitMana('target') < UnitManaMax('target') / 100) and 'yes' or 'no')"
OBS_MAGO_MANA = ("local u = trtpm('Mago') if not u then return 'mago=absent' end "
                 "return 'mago=' .. ((UnitPowerType(u) == 0 and (UnitManaMax(u) or 0) > 0 and UnitMana(u) * 100 >= UnitManaMax(u)) and 'mana' or 'no')")
OBS_ONE_POWER = "return 'one power=' .. tostring(UnitPowerType('player'))"


def card_obsidian():
    join_hop = FLOOR.go(509, OBS_JOIN[0], OBS_JOIN[1], 41.7, "One on the lowest up-facing surface above the join spot, west of the Destroyer pair")
    setup = solo_setup("Setup: a new instance at the Obsidian Destroyer pair (1178626/1178627), the world proof (W2)", OBS_G, OBS,
                       pre_out=pre_out_bots(["Mago"]), extra_chk=[
                           E("seen %d hp" % OBS_E, "wire", after="ub", within=60, mn=1, premise=True,
                             quote="the Destroyer pair (1178626/1178627) is in the new instance; otherwise its reads cannot be judged")])
    party = party_step(["Mago"])
    tl = TL("trtA", "o", anchor=(att(OBS_E), "wire", "pw"))
    a = hop_to(OBS_NEIGH_G, "One on the pair's neighbour 1178627, 15 yd from the pulled 1178626", wait=1)
    # T4's independent before-state: no chunk stands in the fresh instance before any death (a hit on the pair makes the first)
    a += [mark("g0"), say(".gobject near 400", GPS), w(2.5), mark("g0e")]
    # the Setup left the pulled one selected; without the clear the kill would hit it, not the neighbour at 0 yd
    a += [CLEAR, gm_kill(OBS, mk="nk", c="FALLBACK: the pair's neighbour 1178627 killed by one GM hit over its health (the raid's clearing, "
                                         "one by one); the pulled one then fights alone"),
          w(1.5), CLEAR]
    a += hop_to(OBS_G, "One on the pulled Destroyer 1178626, where it stands now", wait=2)
    a += [pick(OBS, every=0.5, mx=16), w(0.5),
          mark("m0"), lua(OBS_POOL_READ, "T1: the Destroyer's mana before the pull: full"), w(0.5)]
    # the join is out of the camp: an online bot at the Destroyer would be aggroed by it and start its drain timer before the pull
    a += [say(join_hop,
              "FALLBACK, setup: One out of the camp (57 yd from the subject's nearest patrol point) to join Mago clear of the Destroyer"), w(3),
          mark("far0"), lua(OBS_FAR, "the Destroyer's distance after the hop: outside 28 yd"), w(0.5)]
    a += join_acts(["Mago"], role="dps", attack=False)
    a += [say(".bot stay Mago", "the player's own bot command: Mago waits at the join spot, out of the camp"), w(1),
          mark("mm"), lua(OBS_MAGO_MANA, "Mago's power type and pool: Drain Mana's mana user"), w(0.5),
          mark("op"), lua(OBS_ONE_POWER, "One's power type: a warrior, no mana"), w(0.5)]
    a += hop_to(OBS_G, "One beside the Destroyer again, where it stands now", wait=1)
    a += [mark("pw"), say(".gm off", "One is a player beside the Destroyer"), w(1), say(".gm visible on"), w(0.5),
          wait_for("wire", att(OBS_E), 30, after="pw", mk="a", c="its sight takes a player; the mark is its attack start"),
          stamp("trtA"), pick(OBS, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]
    a += [mark("ma"), lua(OBS_MANA_READ, "T1: the Destroyer's mana at aggro, before the first drain"), w(0.5),
          say(".summon Mago", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
          say(".bot follow Mago", "the player's own bot command: Mago follows One again"), w(0.5),
          say(".bot attack Mago", "the player's own bot command: Mago attacks One's target"), w(1),
          mark("mn"), lua(NEAR % ("Mago", "Mago"), "Mago beside One after the summon"), w(0.5)]
    tl.do(18, [])
    a += tl.acts() + stop_melee() + [mark("oe")]
    c = [E(att(OBS_E), "wire", after="pw", within=30, mn=1, premise=True,
           quote="the Destroyer's attack start after the pull (it takes One or Mago); otherwise the pull cannot be judged"),
         E("hp- %d 0/" % OBS_E, "wire", after="nk", within=10, mn=1, premise=True,
           quote="the pair's neighbour 1178627 is dead (one GM hit, the raid's clearing one by one); otherwise both act; the two share one "
                 "name, so the premise reads that one of the pair died, not which"),
         E("Found near gameobjects", "chat", after="g0", before="g0e", mn=1, premise=True,
           quote="the `.gobject near` read answered before any death"),
         F("Entry %d" % OBS_CHUNK, "chat", after="g0", before="g0e", premise=True,
           quote="no chunk stands in the fresh instance before any death"),
         E("mana %d pool %d dead=nil" % (OBS_MANA, OBS_MANA), "lua", after="m0", within=3, mn=1, premise=True,
           quote="before the pull the Destroyer is full: the rows spawn at mana_percent 100, the C++ refills Reset's 0 out of combat, max/3 "
                 "every 2 s, Creature.cpp:1186-1192; so the 0 at aggro is the aggro's own zeroing"),
         E("far=yes", "lua", after="far0", within=4, mn=1, premise=True,
           quote="the join spot is >28 yd from the Destroyer (CheckInteractDistance 4), outside its aggro; otherwise its drain timer "
                 "could start before the pull"),
         god_premise("Mago"), near_premise("Mago"),
         E("party=Mago near=yes", "lua", after="mn", within=5, mn=1, premise=True,
           quote="Mago stands beside One after `.summon Mago`, before the first drain at ~7 s; otherwise T2 cannot be judged"),
         E("mago=mana", "lua", after="mm", within=5, mn=1, premise=True,
           quote="Mago has >= 1 % mana (ra:238 / condition 329040); otherwise T2 cannot be judged"),
         E("one power=1", "lua", after="op", within=3, mn=1, premise=True,
           quote="T2 premise: One is a warrior (power type 1, no mana), so the drain's target condition must keep him out"),
         E("mana0=yes", "lua", after="ma", within=3, mn=1,
           quote="T1 (`tr:55-63`, the flag Reset clears at `tr:52`, so every aggro / base row 1533801 at aggro): its mana is 0 at aggro on "
                 "both worlds (< 1 %, alive); read before the first drain at ~7 s"),
         W(tl, "spell 25754 by 15338 hit on player-", 4, 10,
           "T2 (`tr:37-90`, the timer 7000 at Reset, decremented only with a victim / row 1533813): the first Drain Mana 25754 at ~7 s after "
           "the pull hits Mago, a mana user (the wire's `hit on player-`)", mn=1),
         W(tl, "spell 25754 by 15338 hit on player-", 11, 17,
           "T2 (`tr:37-90` / row 1533813): then every 7 s: the second drain at ~14 s, again on Mago", mn=1),
         F("spell 25754 by 15338 hit on player [", "wire", after="a", before="oe",
           quote="T2 (`tr:37-90` / spell_mod 25754 = 6, target condition 329040): only mana users with >= 1 % mana; One is a warrior and has "
                 "none, so no drain line names him (`hit on player [`)")]
    st1 = Step("Fight", "One clears the pair's neighbour, joins Mago, pulls 1178626 as a player and holds melee for 18 s: its mana is 0 at "
               "aggro; Drain Mana 25754 at ~7 s and ~14 s on Mago, never on One", a, c)
    a = [mark("d2"), say(".gobject near 400", "FALLBACK, a GM read: the chunk 181068 before its death"), w(2.5), mark("d2e"),
         gm_kill(OBS, mk="dd", c="FALLBACK: one GM hit over its whole health (the raid's damage; the death is read)"), w(1.5),
         mark("d3"), say(".gobject near 400", "FALLBACK, a GM read: the chunk 181068 its death leaves"), w(2.5), mark("d3e")]
    c = [E("Found near gameobjects", "chat", after="d2", before="d2e", mn=1, premise=True,
           quote="the `.gobject near` read answered before the kill"),
         E("Entry %d" % OBS_CHUNK, "chat", after="d2", before="d2e", mn=1, mx=1,
           quote="T4 (`tr:65-69` / row 1533814): the neighbour's death left one chunk 181068"),
         E("hp- %d 0/" % OBS_E, "wire", after="dd", within=10, mn=1, premise=True,
           quote="the Destroyer died of the GM hit; otherwise T4 cannot be judged"),
         E("Found near gameobjects", "chat", after="d3", before="d3e", mn=1, premise=True,
           quote="the `.gobject near` read answered after the kill"),
         E("Entry %d" % OBS_CHUNK, "chat", after="d3", before="d3e", mn=2,
           quote="T4 (`tr:37-90` / row 1533814): its death leaves the Small Obsidian Chunk 181068 (respawn 345600 s); with the first chunk "
                 "standing before, the kill makes two")]
    st2 = Step("Death", "One kills the Destroyer: its death leaves the Small Obsidian Chunk 181068 beside the first", a, c)
    add("aq20-obsidian", "_trash",
        "Ruins of Ahn'Qiraj: the Obsidian Destroyer -- mana 0, Drain Mana on a mana user, the obsidian chunk (T1, T2, T4)",
        finish(setup, [party, st1, st2]), 130,
        ["Measures T1, T2, T4: the Obsidian Destroyer's mana pool 12430 and its mana 0 at aggro, Drain Mana 25754's first hit at ~7 s and its "
         "7 s cadence on Mago (a mana user), never on One (a warrior, no mana), and the Small Obsidian Chunk 181068 at its death. T1: the reset "
         "half is a <= 6 s transient on the C++ (Reset's 0 refills out of combat, regeneration 3) and absent on the rows; before a pull both "
         "stand full, so T1 is read at aggro only; not a parity difference.",
         "The pair at 1178626/1178627 stands 15 yd apart; the card clears 1178627 first by one GM hit (a premise, the raid's clearing one by "
         "one) and pulls 1178626, so one acts. T4 is read with `.gobject near 400`: the neighbour's chunk is T4's first reading (exactly one), "
         "the subject's the second; the 345600 s respawn is not read, so T4 is partly measured.",
         "T2's timing is the C++'s (`tr:37-90`): the timer is 7000 at Reset and 7000 again after each cast, decremented only while the unit has "
         "a victim, so the first drain is ~7 s after the pull and then every 7 s; row 1533813 carries the same 7000 ms. The drain hits at most "
         "6 mana users with >= 1 % mana (spell_mod 25754 = 6, target condition 329040); Mago is read by the wire's `hit on player-`, One "
         "forbidden by `hit on player [` (the base combat log also carries party lines, so no spell name is matched).",
         "T3 (Purge 25756 at full mana) is not carded: its mana fills from the drains and the card's 18 s window does not read the full-mana "
         "state; the row stays U in the SHEET.",
         "Premises, never red for a missing setup: the pair's neighbour dead (one GM hit; the two share one name, so the read is not "
         "guid-attributed), Mago in the raid beside One and god, Mago a mana user, One a warrior (power type 1), no chunk 181068 in the fresh "
         "instance before any death, and both `.gobject near` replies. The drain's two windows are anchored on the Destroyer's attack start; "
         "One pulls and reads as a player (GM only for the setup and the reads)."],
        companion=["Mago"],
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the Destroyer pair, the W2 read "
                     "of the AI class) and kills nothing",
        trash_why="the pair's neighbour 1178627 is killed first by one GM hit (the raid's clearing, one by one) so the pulled 1178626 fights "
                  "alone; nothing else is cleared. The neighbour's chunk 181068 is T4's first reading; the subject's death adds the second chunk.")




# ---------------------------------------------------------------- the trash: Qiraji Gladiator and Qiraji Swarmguard
GLAD_E = 15324
GLAD = "Qiraji Gladiator"
GLAD_A_G = 1178318
GLAD_TRAMPLE = 5568
GLAD_UPPERCUT = 10966
GLAD_VENGEANCE = 25164
GLAD_COUNT = 8
SWARM_E = 15343
SWARM = "Qiraji Swarmguard"
SWARM_G = 1178338
SWARM_CLEAVE = 25174
SCARAB_E = 15168
SCARAB = "Vile Scarab"


def pull_one(entry, name, guid, pw, why):
    """The pull of one trash unit: a hop onto its live spot, the player state, its attack start, then melee on it."""
    return hop_to(guid, why, wait=1) + [
        mark(pw), say(".gm off", "One is a player beside the unit"), w(1), say(".gm visible on"), w(0.5),
        wait_for("wire", att(entry), 30, after=pw, mk=pw + "a", c="its sight takes the player; the mark is its attack start"),
        stamp("trtA"), pick(name, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]


def pick_nearest_live(name, why=None):
    n = esc(name)
    return until("if UnitName('target') == '%s' and not UnitIsDead('target') then return true end TargetNearestEnemy() return false"
                 % n, every=0.5, mx=16, face=True, c=why or "the nearest living unit of the name is One's target")


def kill_current_pick(name, mk=None, why=None):
    n = esc(name)
    return until("if UnitName('target') == '%s' and not UnitIsDead('target') then SendChatMessage('%s', 'SAY') return true end return false"
                 % (n, GM_KILL), every=0.6, mx=10, mk=mk, face=True,
                 c=why or "FALLBACK: one GM hit on the selected unit (the raid's damage; the death is read)")


def card_gladiators():
    setup = boss_setup("Setup: a new instance at the Qiraji Gladiator pair and the world proof (W2)", GLAD_A_G, GLAD)
    setup.checks = setup.checks + [entry_check(GLAD_E, after="ub")]
    acts, c0 = slot_read(GLAD_COUNT, "c0", 0, "T11 (`tr:247-311` / instance counter 8 / rows 1532411-13): in a fresh instance no gladiator "
                          "has fallen yet, so the count is 0 (the pair's Aggro resets it too); otherwise the count after one death cannot be "
                          "read", premise=True)
    a = acts + pull_one(GLAD_E, GLAD, GLAD_A_G, "gpw", "One beside the pair again, where it stands now")
    # both gladiators fight One from the pull (creature group 1178318/1178319, flags 14 = aggro together): T10's two timers run on
    # both, so its windows count two casts. At a+11 the nearest dies by one GM hit; the other is the survivor, and T11's Vengeance
    # lands on it. T10's second Uppercut is read after that, with no read between a+11 and its window.
    tl = TL("trtA", "g", anchor=(att(GLAD_E), "wire", "gpw"))
    tl.do(11, [lua("ClearTarget() return 'clear'", "the selection goes before the nearest pick"), w(0.2),
               lua("TargetNearestEnemy() return 'nearest'", "FALLBACK: a gladiator of the pair selected (the nearest enemy in front)"),
               w(0.3), kill_current_pick(GLAD, mk="gd",
                                          why="FALLBACK: one GM hit over the nearest gladiator's health (the raid's damage; its death is T11's trigger)"),
               w(1), lua("ClearTarget() return 'clear'", "the selection goes before the survivor pick"), w(0.2),
               lua("TargetNearestEnemy() return 'nearest'", "FALLBACK: the survivor selected (the only living gladiator in front)"), w(0.5),
               pick_nearest_live(GLAD, "the survivor is back on One's target"), w(0.5), FACE])
    acts, c1 = slot_read(GLAD_COUNT, "c1", 1, "T11 (`tr:247-311` / instance counter 8 / rows 1532414): one gladiator's death increments the "
                          "counter to 1 (a count, not saved); the survivor's Vengeance is condition 509000, counter 8 >= 1", tl, 26)
    tl.do(28, [])
    c = [prem_att(GLAD_E, mk_after="gpw", within=30),
         E(att(GLAD_E), "wire", after="gpw", within=30, mn=2, per_caster=True, premise=True,
           quote="both gladiators of the pair attack One (group aggro); otherwise the two-cast windows cannot be judged"), c0,
         W(tl, starts(GLAD_TRAMPLE, GLAD_E), 3, 6, "T10 (`tr:293-299` / rows 1532416): both gladiators of the pair fight from the pull "
           "(creature group 1178318/1178319, flags 14 = aggro together, CreatureGroups.cpp:44-55): their first Tramples at 4 s, one each, "
           "two in a+3..a+6 (a single gladiator cannot cast twice in these windows: the repeats are >= 4 s and >= 10 s)", mn=2, mx=2),
         W(tl, starts(GLAD_TRAMPLE, GLAD_E), 7, 11, "T10 (`tr:293-299` / rows 1532416): both gladiators' second Tramples: one each in "
           "a+7..a+11, two (the repeats are >= 4 s)", mn=2, mx=2),
         W(tl, starts(GLAD_UPPERCUT, GLAD_E), 8, 11, "T10 (`tr:301-307` / rows 1532417): both gladiators' first Uppercuts at 9 s, one each, "
           "two in a+8..a+11 (a single gladiator's repeat is >= 10 s)", mn=2, mx=2),
         W(tl, starts(GLAD_UPPERCUT, GLAD_E), 19, 26, "T10 (`tr:301-307` / rows 1532417): then every 10-15 s, the survivor's second in "
           "a+19..a+26 (the other one died at a+11)", mn=1, mx=1),
         E("hp- %d 0/" % GLAD_E, "wire", after="gd", within=10, mn=1, premise=True,
           quote="T11 (`tr:247-311` / rows 1532414): one gladiator of the pair died by the GM hit (the raid's damage); otherwise Vengeance cannot be judged"),
         E("aura+ %d %d" % (GLAD_E, GLAD_VENGEANCE), "wire", after="gd", within=12, mn=1, mx=1,
           quote="T11 (`tr:287-291` / rows 1532415, instance counter 8): once one gladiator is dead the survivor casts Vengeance 25164 on "
                 "itself, the aura `aura+ 15324 25164`, on the survivor"),
         E(starts(GLAD_VENGEANCE, GLAD_E), "wire", after="gd", before=tl.m(26), mn=1, mx=1,
           quote="T11 (`tr:287-291` / rows 1532415, not repeatable): the survivor casts Vengeance once (one start line up to a+26; a recast "
                 "on a live aura refreshes it and writes no `aura+`)"),
         F("attack start by 15344 on ", "wire", after="gpw", before=tl.m(26),
           any_=["attack start by 15386 on ", "attack start by 15387 on "], premise=True,
           quote="the Rajaxx wave pack 36-42 yd south (captain 1178622, Needler 1178488, Warrior 1178491) did not join: its aggro starts "
                 "Andorov and the event (in:143-165); otherwise cannot judge"),
         c1]
    a += tl.acts()
    pair = Step("Pair", "One pulls one gladiator as a player: both fight (group aggro), Trample and Uppercut on both; the nearest gladiator "
                "dies by a GM hit: the survivor gets Vengeance and the instance count reads 1", a, c)
    # a second raid entry for the second subject: outside, unbound, a fresh instance at 1178338, its loop-mate 1178337 and the Vile
    # Scarab cleared
    # the Lua helpers and god mode are already on from the first Setup (nothing turned them off); only GM comes back for the reads
    acts2 = [say(".gm on", "FALLBACK, setup: GM for the hop and the reads"), w(1),
             say(".gm visible on", "FALLBACK, setup: One is visible"), w(0.5)]
    acts2 += to_outside(tag="2")
    acts2 += hop_to(SWARM_G, "into a fresh instance at the Swarmguard's guid %d" % SWARM_G)
    acts2 += hop_to(1178337, "onto the Swarmguard 1178337 that runs 1178338's loop", wait=1)
    acts2 += [gm_kill(SWARM, mk="sk", c="FALLBACK: the raid's clearing of Swarmguard 1178337 (it runs 1178338's loop, half a lap off)"),
              w(1)]
    acts2 += hop_to(SWARM_G, "back at Swarmguard 1178338, where it stands now", wait=1)
    acts2 += [gm_kill(SCARAB, mk="vs", c="FALLBACK: the raid's clearing of the Vile Scarab 15168 that stands 19 yd from the Swarmguard's spot"),
              w(1)]
    chk2 = [entry_check(SWARM_E, after="ub2"),
            E("hp- %d 0/" % SWARM_E, "wire", after="sk", within=10, mn=1, mx=1, premise=True,
              quote="Swarmguard 1178337, whose 27 path points all lie on 1178338's loop (creature_movement), is dead before the pull; otherwise "
                    "it runs past the pull every ~12 s and joins"),
            E("hp- %d 0/" % SCARAB_E, "wire", after="vs", within=10, mn=1, premise=True,
              quote="T9 premise: the Vile Scarab 15168 at 19 yd from 1178338 is dead before the pull (the Setup's clearing); otherwise it may "
                    "join the fight and the cleave windows cannot be judged")]
    setup2 = Step("Setup 2", "a new instance at the Qiraji Swarmguard 1178338 (a mover), its loop-mate 1178337 and the Vile Scarab beside "
                  "it cleared", acts2, chk2, control=True)
    a = [mark("mv"), wait_for("wire", "move %d run to " % SWARM_E, 20, after="mv",
                              c="the mover's next run line (T9): its waypoint patrol")]
    a += pull_one(SWARM_E, SWARM, SWARM_G, "spw", "One beside the Swarmguard again, where it stands now")
    tl = TL("trtA", "w", anchor=(att(SWARM_E), "wire", "spw"))
    tl.do(24, [mark("swe")])
    c = [prem_att(SWARM_E, mk_after="spw", within=30),
         E(att(SWARM_E), "wire", after="spw", before="swe", mn=1, mx=1, per_caster=True, premise=True,
           quote="only one Swarmguard fights One (1178452's route crosses the loop once); otherwise the cleave windows cannot be judged"),
         E("move %d run to " % SWARM_E, "wire", after="mv", before="spw", mn=1,
           quote="T9 (`tr:199-236` / row 1534301): the Swarmguard runs, not walks (`IsWalking` -> `SetWalk(false)` each update; the rows' "
                 "spawn action 25 sets run), so its moves are `move 15343 run to`. The lines are every loaded Swarmguard's (a named entry's "
                 "moves are written wherever it is), read before the pull: the patrol's moves (the chase sets run on any world, "
                 "TargetedMovementGenerator.cpp:540, so only the patrol is read)"),
         F("move %d walk to " % SWARM_E, "wire", after="mv", before="swe",
           quote="T9 (`tr:199-236` / row 1534301): no walk move of the Swarmguard: the C++ clears its walk flag and the rows' spawn action "
                 "sets run. The lines are every loaded Swarmguard's (a named entry's moves are written wherever it is); `?walk` is never "
                 "written (RUNMODE is always set)"),
         W(tl, starts(SWARM_CLEAVE, SWARM_E), 1, 4, "T9 (`tr:199-236` / row 1534303): Sundering Cleave 25174 at 2 s, once in a+1..a+4", mn=1, mx=1),
         W(tl, starts(SWARM_CLEAVE, SWARM_E), 9, 15, "T9 (`tr:199-236` / row 1534303): then every 8-12 s, the second in a+9..a+15", mn=1, mx=1),
         F(att(SCARAB_E), "wire", after="spw", before="swe", premise=True,
           quote="T9 premise: no other Vile Scarab joined the fight; otherwise the cleave windows cannot be judged")]
    a += tl.acts()
    swarm = Step("Swarmguard", "One pulls Qiraji Swarmguard 1178338 as a player: it runs, not walks, and Sundering Cleave lands at 2 s then "
                 "again 8-12 s later", a, c)
    add("aq20-gladiators", "_trash",
        "Ruins of Ahn'Qiraj: Qiraji Gladiator and Qiraji Swarmguard -- Trample, Uppercut, Vengeance; Sundering Cleave and the run (T9-T11)",
        finish(setup, [pair, setup2, swarm]), 170,
        ["Measures W2, T9-T11: the Qiraji Gladiator's Trample 5568 at 4 s then every 4-6 s,",
         "Uppercut 10966 at 9 s then every 10-15 s, and Vengeance 25164 on the survivor once the other gladiator",
         "of the pair is dead (the aura and instance counter 8 = 1); the Qiraji Swarmguard's run (not walk) and",
         "Sundering Cleave 25174 at 2 s then every 8-12 s.",
         "The pair: One pulls 1178318 as a player; both gladiators fight One from the pull",
         "(creature group 1178318/1178319, flags 14 = aggro together, CreatureGroups.cpp:44-55), so T10's windows count",
         "two casts, one per gladiator. At a+11 the nearest dies by one GM hit; the other is the survivor and",
         "casts Vengeance on itself, so either may be the survivor. The counter is read 0 before the pull and 1 after",
         "the death; the aura is the survivor's, `aura+ 15324 25164`, and ``once'' is one start line.",
         "Swarmguard choice, from the five spawn coordinates: 1178338 at (-8661,1406), the farthest of the five",
         "from every other (nearest 1178337 at 60.9 yd; 1178445's nearest is 42.5 yd, the tightest; 1178451/1178452 are",
         "54.6 yd apart), so no other Qiraji Swarmguard is within 40 yd of it. Its loop has no standing trash",
         "closer than the Vile Scarab. All five are waypoint movers (creature.movement_type 2, speed_run 2.28571 ~16",
         "yd/s), and 1178337's 27 path points all lie on 1178338's loop, so 1178337 is killed in Setup 2 as the raid's",
         "clearing; the Stinger packs 87515 and 1178336 cross the loop and may join (they change no 15343 count). A Vile",
         "Scarab 15168 stands 19 yd off; it is killed in Setup 2 too, and any other scarab that would join is",
         "premise-forbidden.",
         "Two raid entries, one per subject: the first Setup enters fresh at 1178318 and reads W2 there, the second",
         "leaves, unbinds again and enters fresh at 1178338 (the world read is the first Setup's: one run, one world);",
         "neither kills a boss (Kurinnaxx is not needed for trash). The GM is used for the hops, the world read and the",
         "GM hits (the nearest gladiator, 1178337, the scarab); One is a player for both pulls and holds melee.",
         "Premises, never red for a missing setup: both gladiators attack One (group aggro); one gladiator died by the GM",
         "hit; instance counter 8 is 0 before the pull; 1178337 and the Vile Scarab are dead and no other scarab joins;",
         "only one Swarmguard fights One. The run/walk clauses read the wire's move lines of every loaded Swarmguard",
         "(a named entry's moves are written wherever it is): run on the patrol before the pull (the chase sets run on",
         "any world), no walk line through the pull; the count is a count, not saved, so the card reads it in the same run.",
         "Partial: T9's ``runs'' is read as the wire's `move 15343 run to` on the patrol before the pull (plus no walk",
         "line through the pull), and its cadence only as the first two casts; T10 likewise (two Tramples, two Uppercuts,",
         "the first pair by both gladiators). T11's ``once'' is one start line up to a+26 (a recast on a live aura",
         "writes no `aura+`), the aura the on-the-survivor half; the death itself is a GM hit standing in for the raid's",
         "damage. No `.aoedamage`, no boss kill, no companion."],
        trash_why="the card kills only its subjects, one by one: the nearest gladiator of the pair by one GM hit (T11's trigger; the other is "
                  "the survivor, left alive), Qiraji Swarmguard 1178337 (its path runs 1178338's loop and it would join the pull) and the Vile "
                  "Scarab 15168 at 19 yd from 1178338 (the raid's clearing); 1178338 is left alive after its casts. The other three "
                  "Swarmguards are never pulled; nothing else is cleared (the party is one player with god mode)",
        setup_reason="two raid entries, one per subject: out of the instance and unbound, a fresh instance at the card's unit, the W2 AI class "
                     "read at the first; Setup 2 also clears Swarmguard 1178337 (its loop-mate) and the Vile Scarab beside the Swarmguard's "
                     "spawn. No boss is killed: the Kurinnaxx kill is not needed for trash")




# ---------------------------------------------------------------- the Hive'Zara trash
SOL_E = 15320
SOL = "Hive'Zara Soldier"
SOL_G = 1178513  # (-9142.4 1292.9): the Soldier beside the Sandstalkers 1178514/1178515 (12/15 yd); its pair 1178521/1178522 is 215-220 yd off
SOL_VENOM = 25497
SOL_RET = 22857
SOL_FINE = 400  # 1.27 % of the Soldier's 31440: the hit that crosses the 20 % line from the band read
STING_E = 15327
STING = "Hive'Zara Stinger"
STING_G = 1178336  # (-8565.5 1371.8): a 73-point patrol (585 yd loop, walk 6 yd/s) on a corridor shared with Stinger and Swarmguard patrols
STING_CHARGE = 25190


def card_hive():
    setup = solo_setup("Setup: a new instance at the Hive'Zara Soldier 1178513, the world proof (W2)", SOL_G, SOL)
    # T5 and T6: the Soldier is held for 29 s (three or more Venom Spits), then pushed through 20 % by GM hits. One's swing is off
    # before the push: a swing's damage would cross the line between the band read and the 400 hit, and the boundary read would
    # judge a hit of One's instead of the card's.
    # The Soldier is not alone: the two Sandstalkers 1178514/1178515 stand 12/15 yd off (detection 20) and the Flesh Hunter patrol
    # 85885 passes 13 yd off. The Sandstalkers and that patrol are killed one by one while One is still GM, before the pull.
    a = [say(".go creature 1178514", "FALLBACK: One beside the first Sandstalker (12 yd off the Soldier), so the wire's `hp-` line is in range"), w(2),
         gm_kill("Hive'Zara Sandstalker", mk="ks1",
                 c="FALLBACK: the two Sandstalkers 1178514/1178515 beside the Soldier (12, 15 yd) killed one by one before the pull"),
         say(".go creature 1178515", "FALLBACK: One beside the second Sandstalker (15 yd off the Soldier)"), w(2),
         gm_kill("Hive'Zara Sandstalker", mk="ks2", c="FALLBACK: the second Sandstalker killed one by one before the pull"),
         say(".go creature 85885", "FALLBACK: One beside the Flesh Hunter patrol 85885 (13 yd off the Soldier), in the wire's range"), w(2),
         gm_kill("Flesh Hunter", mk="kf", c="FALLBACK: the Flesh Hunter patrol 85885 killed one by one before the pull"), w(1),
         say(".go creature %d" % SOL_G, "FALLBACK: back on the Soldier's spot, where the pull lands"), w(2)]
    a += pull_boss(SOL_E, SOL, SOL_G)
    a += [w(0.5)] + stop_melee() + [hold_until("trtA", 29), mark("pe")]
    # the push's stages: 3000 to <40 %, 1000 to <25 %, 100 (0.32 %) to <20.6 %. The last hit of a stage lands from at least the
    # stage's stop line, so the push ends in [20.28,20.6) %: under 21, over 20, and no hit of it can fire Retaliation.
    a += push_to(SOL, 25, dmg=1000, coarse=(3000, 40), pre="ep")
    a += push_to(SOL, 20.6, dmg=100)
    a += [mark("bd"), lua("return 'soldier band=' .. tostring(math.floor(trtpct('%s')))" % esc(SOL),
                          "T6: the Soldier's health band after the fine push (the client's read)"), w(0.5),
          mark("xh"), say(GM_HIT % SOL_FINE,
                          "FALLBACK: the raid's next hit, 400 (1.3 %), from a pre-hit health in [20,21) %"),
          w(2), gm_kill(SOL, mk="dd"), w(1)]
    c = [prem_att(SOL_E),
         E("hp- 15323 0/", "wire", after="ks1", within=30, mn=2, premise=True,
           quote="the two Sandstalkers 1178514/1178515 beside the Soldier are dead before the pull"),
         E("hp- 15335 0/", "wire", after="kf", within=10, mn=1, premise=True,
           quote="the Flesh Hunter patrol 85885 is dead before the pull (it passes 13 yd off and attacks One at pw+48 s on both worlds); "
                 "otherwise the hold is not One alone with the Soldier"),
         F("attack start by 15335 ", "wire", after="pw", before="xh", premise=True,
           quote="the Flesh Hunter 15335 did not join; otherwise the hold is not One alone with the Soldier"),
         F(starts(SOL_VENOM, SOL_E), "wire", anchor=att(SOL_E), anchor_log="wire", after="pw", plus=0, within=4.5,
           quote="T5 (`tr:99-148` / row 1532002): no Venom Spit before a+4.5 (the 5 s timer, `m_uiVenomSpit_Timer = 5000`)"),
         E(starts(SOL_VENOM, SOL_E), "wire", anchor=att(SOL_E), anchor_log="wire", after="pw", plus=4.5, within=2.0, mn=1,
           quote="T5 (`tr:99-148` / row 1532002): Venom Spit 25497 at a random attacker (One is the only player), the first cast at "
                 "its 5 s timer, a+4.5..a+6.5 from the pull's attack start"),
         E(starts(SOL_VENOM, SOL_E), "wire", anchor=starts(SOL_VENOM, SOL_E), anchor_log="wire", after="pw", plus=4.5, within=6.0,
           mn=1, quote="T5 (`tr:99-148` / row 1532002): then 5-10 s after the cast (`m_uiVenomSpit_Timer = urand(5000, 10000)` "
                       "after a successful cast): the second at first+4.5..first+10.5"),
         E(starts(SOL_VENOM, SOL_E), "wire", after="a", before="pe", mn=3,
           quote="T5 (`tr:99-148` / row 1532002): the 5-10 s cadence repeats: at least three casts from the pull to the push"),
         E("soldier band=20", "lua", after="bd", within=3, mn=1, premise=True,
           quote="T6: the three-stage push (3000 to <40 %, 1000 to <25 %, 100 to <20.6 %) ends with the Soldier in "
                 "[20.28,20.6) % (the client's band read is 20), so every hit of the push is above 20 % and the next hit's pre-hit "
                 "health is 20 %"),
         F("aura+ %d %d" % (SOL_E, SOL_RET), "wire", after="a", before="xh",
           quote="T6 (`tr:99-148` / row 1532003): no Retaliation while the Soldier is at 20 % or more. The C++ tests "
                 "GetHealthPercent() < 20.0f after the hit (the block is duplicated, MD6) and the rows' HP event 1532003 is max 19: "
                 "both fire only under 20. The fine push stops in [20,21) %, so an aura before the 400 hit is a <= 20 test (a rows HP "
                 "20): the SHEET's 19-vs-20 boundary read"),
         E("aura+ %d %d" % (SOL_E, SOL_RET), "wire", after="xh", within=5, mn=1, mx=1,
           quote="T6 (`tr:99-148` / row 1532003): Retaliation 22857 once, as the 400 hit takes the health under 20 %"),
         E("hp- %d 0/" % SOL_E, "wire", after="dd", within=10, mn=1, premise=True,
           quote="the Soldier is dead (the GM hit, the raid's damage); the instance is left clean")]
    st_sol = Step("Soldier", "One, a player, holds the Soldier for 29 s: Venom Spit's first cast at its 5 s timer and the "
                             "5-10 s cadence; then a fine push into [20,21) % and one more 400 hit: Retaliation only under 20 %",
                  a, c)

    # The Stinger's own instance: a second raid entry (the unbind, the hop) and nothing else: its W2 read follows the pull, so no
    # read sits between the fresh load and the pull (marks tagged `b`, the first Setup's stay its own).
    acts2 = start_acts("b") + to_outside(tag="b") \
        + hop_to(STING_G, "into a fresh instance at the Hive'Zara Stinger 1178336; the pull follows, no W2 read in between")
    setup2 = Step("Setup 2", "Setup: a new instance at the Hive'Zara Stinger 1178336; its W2 read follows the pull",
                  acts2, [entry_check(STING_E, after="ubb", within=60)], control=True)

    # T12: the Stinger walks its loop from the load (6 yd/s), so the pull is by landing: One stays a GM and visible, is hopped onto
    # the Stinger's live spot as a GM, then `.gm off` is the pull (his sight, at 0 yd; no melee hold: the hold walks him back
    # into melee and the Charge waits at < 5 yd). Its two group Wasps are killed first at the first hop (AGGRO_TOGETHER, flags 15),
    # and a joined Wasp, Swarmguard or Stinger is a premise (the per_caster read). The kite: a player's speed buff (said; the god
    # mode stops the rear daze that would drop it) and three 20 yd steps back (`step_back`, relative to the Stinger), the first 2 s
    # after the attack start and the others 4 s after a Charge, so the next 5 s timer fires at 5-30 yd. The W2 read follows the last
    # cast.
    a = hop_to(STING_G, "One on the Stinger's live spot right after the fresh load, where the Wasp kills happen", wait=1)
    a += [say(".go creature 1178334", "FALLBACK: One beside the first group Wasp (7 yd off the Stinger), in the wire's range"), w(2),
          gm_kill("Hive'Zara Wasp", mk="w1", c="FALLBACK: the Stinger's group's two Wasps (1178334, 1178335, 7 yd off) killed one "
                                            "by one at the Stinger's live spot, so the pack cannot join"),
          say(".go creature 1178335", "FALLBACK: One beside the second group Wasp"), w(2),
          gm_kill("Hive'Zara Wasp", mk="w2", c="FALLBACK: the second group Wasp killed one by one at the same spot"),
          say(".go creature %d" % STING_G, "FALLBACK: back on the Stinger's live spot, where the pull lands"), w(2),
          SELF, w(0.5), say(".modify speed 3", "FALLBACK, player setup, the kite only: One kites as a player with a speed buff would; "
                                             "the Charge needs 5-30 yd and fires only at range"), w(0.5)]
    # the pull's marks are its own (`pw2`, `a2`): the Soldier step's `pw`/`a` must keep their stamps
    a += [say(".gm visible on", "One stays visible (said while still a GM: no aggro yet)"), w(0.5)]
    a += hop_to(STING_G, "One on the Stinger's live spot again, still a GM (it walks 6 yd/s): the pull lands at 0 yd", wait=1)
    a += [mark("pw2"), say(".gm off", "One is a player on the Stinger's live spot: his sight is the pull, at 0 yd")]
    a += [wait_for("wire", att(STING_E), 30, after="pw2", mk="a2", c="his sight takes the player; the mark is his attack start"),
          stamp("trtA"), pick(STING, every=0.5, mx=16), hold_until("trtA", 2.0),
          A({"step_back": 20}, "T12: the kite, step 1, 2 s after the attack start: One walks 20 yd away (21 yd/s against the chase's "
                               "12, he stops ~8-12 yd off), so the 3 s timer finds 5-30 yd")]
    a += [wait_for("wire", starts(STING_CHARGE, STING_E), 10, after="a2", mk="c1",
                   c="T12: the first Charge, its 3 s timer fired at range"),
          stamp("trtC1"), w(0.2)]
    a += [hold_until("trtC1", 4.0), A({"step_back": 20}, "T12: the kite, step 2, 4 s after the first Charge: One walks 20 yd away, so "
                                                         "the next 5 s timer finds 5-30 yd"),
          wait_for("wire", starts(STING_CHARGE, STING_E), 10, after="c1", mk="c2",
                   c="T12: the second Charge, 5 s after the first"),
          stamp("trtC2"), w(0.2)]
    a += [hold_until("trtC2", 4.0), A({"step_back": 20}, "T12: the kite, step 3, 4 s after the second Charge: One walks 20 yd away, so "
                                                         "the third 5 s timer finds 5-30 yd"),
          wait_for("wire", starts(STING_CHARGE, STING_E), 12, after="c2", mk="c3",
                   c="T12: the third Charge, 5 s after the second"), w(0.5)]
    a += [mark("pe2"), SELF, w(0.5), say(".modify speed 1", "FALLBACK: One's run speed back"), w(0.5),
          say(".gm on", "FALLBACK, setup: GM for the W2 read that follows the pull"), w(1)]
    a += hop_to(STING_G, "onto the Stinger's live spot for the W2 read after the pull", wait=1)
    a += ai_read(STING, "b")
    a += [gm_kill(STING, mk="dd2"), w(1)]
    c = [prem_att(STING_E, mk_after="pw2", within=30),
         E("hp- 15325 0/", "wire", after="w1", within=45, mn=2, premise=True,
           quote="T12: the two Hive'Zara Wasps of the Stinger's creature group (1178334, 1178335, 7 yd off) are dead at the pull; "
                 "otherwise the pack can join the fight and the Charge cadence cannot be told"),
         E(starts(STING_CHARGE, STING_E), "wire", after="a2", before="pe2", mn=0, mx=1, per_caster=True, premise=True,
           quote="at most one Stinger cast Charge (the subject); a patrol of the corridor that joined is another caster, so the "
                 "cadence cannot be told"),
         E(starts(STING_CHARGE, STING_E), "wire", anchor=att(STING_E), anchor_log="wire", after="pw2", plus=2.5, within=2.0, mn=1,
           quote="T12 (`tr:319-370` / row 1532711): Charge 25190 at a random attacker (One is the only player), its timer 3 s, so "
                 "the first cast at a2+2.5..a2+4.5 from the pull's attack start, cast at 5-30 yd"),
         E(starts(STING_CHARGE, STING_E), "wire", anchor=starts(STING_CHARGE, STING_E), anchor_log="wire", after="pw2", plus=4.5,
           within=3.5, mn=1,
           quote="T12 (`tr:319-370` / row 1532711): then every 5 s (`m_uiCharge_Timer = 5000` after a successful cast, the cast "
                 "retried until 5-30 yd): the second at first+4.5..first+8"),
         E(starts(STING_CHARGE, STING_E), "wire", anchor=starts(STING_CHARGE, STING_E), anchor_log="wire", after="pw2", plus=9.5,
           within=3.5, mn=1,
           quote="T12 (`tr:319-370` / row 1532711): the third 5 s after the second: first+9.5..first+13"),
         E(starts(STING_CHARGE, STING_E), "wire", after="a2", before="pe2", mn=3, mx=3,
           quote="T12 (`tr:319-370` / row 1532711): three Charges from the pull to the kite's end and no more (the step ends "
                 "before a fourth 5 s timer)"),
         E("hp- %d 0/" % STING_E, "wire", after="dd2", within=10, mn=1, premise=True,
           quote="the Stinger is dead (the GM hit, the raid's damage); the instance is left clean")]
    c = list(c) + ai_checks(STING, "b")
    st_sting = Step("Stinger", "One pulls the Hive'Zara Stinger as a player at its live spot and kites it with three 20 yd steps "
                               "back: Charge at its 3 s timer, then every 5 s; its two group Wasps are killed first, and the W2 "
                               "read follows the pull", a, c)
    add("aq20-hive", "_trash",
        "Ruins of Ahn'Qiraj: the Hive'Zara trash -- the Soldier's Venom Spit and Retaliation, the Stinger's Charge (T5, T6, T12)",
        finish(setup, [st_sol, setup2, st_sting]), 310,
        ["Measures W2, T5, T6, T12. Soldier: Venom Spit 25497 at a random attacker, first cast at its 5 s timer then",
         "5-10 s; Retaliation 22857 only under 20 % -- a fine push into [20,21) %, the band read, then a 400 hit.",
         "Stinger: Charge 25190 at its 3 s timer then every 5 s, in a kite. One is a player for every pull; the GM only",
         "enters, reads and hits, never fights, except the subjects' kill and the pushes. The Stinger's W2 read follows",
         "its pull, so no read sits between the fresh load and the pull.",
         "The Soldier 1178513 (-9142.4 1292.9) is not alone: the Sandstalkers 1178514/1178515 stand 12 and 15 yd beside",
         "it (detection 20, EventAI) and the Flesh Hunter patrol 85885 (15335) passes 13 yd off; the Sandstalkers and the",
         "patrol 85885 are killed one by one before the pull; a second Flesh Hunter joining is a premise forbid.",
         "The Stinger 1178336 (-8565.5 1371.8) is a 73-point patrol (585 yd loop, walk 6 yd/s) on a corridor shared with",
         "the Stinger patrols 87514, 87515, 1178333, 1178446, 1178447 and the Swarmguard patrols 1178337, 1178338,",
         "1178451, 1178452. The Stinger walks its loop from the load (6 yd/s); One is hopped to its live spot right",
         "before the pull and kites it with three 20 yd steps back, the first at a2+2 s and the others 4 s after each",
         "Charge; the kite is on the patrol corridor, a joined Stinger is a premise (its Charge is another caster,",
         "`per_caster`); a joined Swarmguard or Wasp is allowed: T12 reads only the Stinger's Charge casts and One is the",
         "only player and god.",
         "T12's range: Charge 25190's SpellRange 54 is 5-30 yd (spell_mod's comment; CreatureAI::CanCastSpell checks it),",
         "so it does not go at a target in melee. One kites with `.modify speed 3` (a player's speed buff, said; the god",
         "mode stops the rear daze that would drop it) and `step_back = 20`: a step turns One away, walks 20 yd on the",
         "forward key as a player and faces the Stinger again, so no fixed leg, pocket or `walk_to` is used and there",
         "is no floor or 150 yd cap to prove. At One's 21 yd/s against the Stinger's 12 yd/s, the next 5 s timer finds",
         "5-30 yd. Charge 25190 also knocks One back (effect 98); the relative step starts from wherever One is.",
         "A joined patrol fails a premise (the step cannot be judged); it never reddens the cadence.",
         "T12's 'chases after 0.5 s' (m_uiChargeCasted_Timer 500 then MoveChase, tr:319-370) is not read: the wire's move",
         "line cannot be told from the Charge's own movement and there is no sub-second position read; the Charge casts",
         "and their cadence are the row's measured part.",
         "T6's threshold: the C++ tests GetHealthPercent() < 20.0f after the hit (tr:134-144; the block is duplicated,",
         "MD6), the rows' creature_ai_events 1532003 an HP event max 19: both fire only under 20. The push (3000 to",
         "<40 %, 1000 to <25 %, 100 to <20.6 %) ends in [20.28,20.6) % (the band read is 20), its own hits all above 20 %;",
         "the 400 hit then crosses. The forbid before that hit is the boundary read: a <= 20 test (or a rows HP 20) would",
         "fire at the band and redden; the SHEET's '19 vs 20' question sits here.",
         "Trash: the Soldier's two Sandstalkers (1178514/1178515, 12/15 yd) and the Stinger's group Wasps",
         "(1178334/1178335, 7 yd) are killed one by one before their pulls as premises (the pack would join); a joined",
         "Flesh Hunter is a premise forbid at the Soldier; a Swarmguard or Wasp joining the Stinger's kite is allowed. The",
         "two subjects are killed by one GM hit each (the raid's damage); nothing else is cleared. The two Setups kill",
         "nothing and each enters a fresh instance (`.instance unbind all`); the Stinger's W2 read is after its pull. The",
         "windows are read from the pull's attack start line; the cadence windows anchor on the first cast's own line",
         "(`anchor_plus`), so the stamp's lag cannot cut them."],
        setup_reason="the raid entry every card needs (the unbind, the hop into a fresh instance at the step's subject, the W2 read "
                     "of the AI class): a fresh instance at the Soldier with its W2 read, and a second at the Stinger whose W2 read "
                     "follows its pull (the Stinger walks its loop, so the lead turns player and visible, then is hopped to its live "
                     "spot: the landing is the pull); the two Setups kill nothing",
        trash_why="the Soldier step kills the two Sandstalkers 1178514/1178515 (12 and 15 yd beside it) one by one before the pull; "
                  "the Stinger step kills its group's two Hive'Zara Wasps (1178334, 1178335, 7 yd off) one by one at the Stinger's live "
                  "spot before the re-hop and the pull, so the pack cannot join the fight read for the Charge cadence; the two "
                  "subjects are killed by one GM hit each (the raid's damage), and nothing else is cleared (the party is god)")


# ---------------------------------------------------------------- Buru
BURU_E = 15370
BURU = "Buru the Gorger"
BURU_G = 90873  # his spawn, map 509: (-9240.79, 1230.42, -63.7576)
EGG_E = 15514
EGG = "Buru Egg"
HATCH_E = 15521
ONE_SPOT = (-9245.89, 1289.27)  # 9 yd beyond the C++ Eggs[3] (50 yd from his spawn) on the line: the egg lies between Buru and One

BURU_LUA = (
    "function trtbhp() TargetByName('Buru the Gorger', true) "
    "if UnitName('target') ~= 'Buru the Gorger' then return -1 end return UnitHealth('target') end "
    "function trtbhp0() trtBH0 = trtbhp() return 'bh0=' .. tostring(trtBH0) end "
    "function trtbhps() local h = trtbhp() "
    "if not trtBH0 or trtBH0 <= 0 or h < 0 then return 'bhp same=none' end "
    "return 'bhp same=' .. tostring(h == trtBH0) .. ' h=' .. tostring(h) .. ' of=' .. tostring(trtBH0) end "
    "function trtbfight() TargetByName('Buru the Gorger', true) "
    "if UnitName('target') ~= 'Buru the Gorger' then return 'buru=absent' end "
    "return 'buru=yes combat=' .. tostring(UnitAffectingCombat('target') and 'yes' or 'no') end "
    "function trtgps() if not trtGF then trtGF = CreateFrame('Frame') trtGF:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtGF:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end return 'gps watch' end "
    "return 'buru helpers'")

# B6 reads his health as a one-hit drop; it overrides trtbhps inside aq20-buru-eggs only, because aq20-buru shares BURU_LUA above
# (its card stays byte-identical).
BURU_B6_LUA = (
    "function trtbhps() local h = trtbhp() "
    "if not trtBH0 or trtBH0 <= 0 or h < 0 then return 'bhp onehit=none' end "
    "local m = UnitHealthMax('target') local d = (trtBH0 - h) / ((m and m > 0) and m or 1) "
    "return 'bhp onehit=' .. ((d > 0 and d <= 0.12) and 'yes' or 'no') .. ' h=' .. h .. ' of=' .. trtBH0 .. ' d=' .. string.format('%.3f', d) end "
    "return 'b6 helpers'")

NEAR_BURU = ("if UnitName('target') ~= 'Buru the Gorger' then TargetByName('Buru the Gorger', true) end "
             "if UnitName('target') ~= 'Buru the Gorger' then return false end ")
NEAR_11 = NEAR_BURU + "return CheckInteractDistance('target', 2) and true or false"
EGG_PICK = ("if UnitName('target') ~= 'Buru the Gorger' then TargetByName('Buru the Gorger', true) end "
            "local near = UnitName('target') == 'Buru the Gorger' and CheckInteractDistance('target', 2) and true or false "
            "ClearTarget() TargetByName('Buru Egg', true) "
            "local egg = UnitName('target') == 'Buru Egg' and CheckInteractDistance('target', 2) and true or false "
            "if near and egg then return 'egg hit=yes near=yes' end "
            "return 'egg hit=no near=' .. tostring(near) .. ' egg=' .. tostring(egg)")
# the hit is its own Lua tick, after the pick: a pick and a `.damage` in one tick landed on Buru on both worlds (the client's hit still
# carried the old target)
EGG_HIT = "SendChatMessage('%s', 'SAY') return 'egg hit sent'"
EGG_READ = ("ClearTarget() TargetByName('Buru Egg', true) if UnitName('target') ~= 'Buru Egg' then return 'egg none' end "
            "if not CheckInteractDistance('target', 2) then return 'egg far' end "
            "return 'egg alive=' .. tostring(not UnitIsDead('target')) .. ' hp=' .. UnitHealth('target')")


def buru_setup():
    return solo_setup("Setup: a new instance at Buru's room, the world proof (W2)", BURU_G, BURU)


def card_buru_eggs():
    setup = buru_setup()
    # B1 is read after a wipe (step 3); a fresh instance only sets the read up. The display 15654 is his template's.
    a = [lua(BURU_LUA, "the card's Buru helpers: his health, his combat state and the `.gps` watch"), w(0.5),
         lua(BURU_B6_LUA, "B6: his health read as a one-hit drop from the pre-death value"), w(0.5),
         lua("return trtgps()", "the `.gps` watch is armed: the system reply is parsed in Lua"), w(0.5),
         mark("b1n"), say(".npc near 120", "FALLBACK, a GM read: Buru's six eggs at his spawn"), w(2.5), mark("b1ne")]
    acts, b1s = slot_read(3, "b1s", 0, "(`bb:62-93` / 1537032): a fresh instance's Reset is NOT_STARTED "
                                       "(`.debug instancedata 3` = 0); the wipe's B1 read needs a fight before it",
                          premise=True)
    a += acts
    # One walks to the egg's spot while still a GM; the same-level premise is read there, in the step before the boss's walk-in
    a += [walk_to(ONE_SPOT[0], ONE_SPOT[1],
                  "One, still a GM, walks 9 yd beyond the C++ Eggs[3]: 59 yd from Buru's spawn, outside his sight"),
          w(10),
          lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'",
              "One's own place after the walk: the `.gps` reads the selection, One"), w(0.3),
          mark("sp0"), say(".gps", "FALLBACK, a GM read: One's place at the egg's spot"),
          until("return trtGX ~= nil", every=0.25, mx=40, c="One's `.gps` reply, up to 10 s"),
          lua("if not (trtGX and trtGY and trtGZ) then return 'same-level noread' end "
              "local d = math.sqrt((trtGX + 9245.89) ^ 2 + (trtGY - 1289.27) ^ 2) "
              "if d < 2 and math.abs(trtGZ + 63.33) < 3 then return 'same-level spot ok d=' .. string.format('%.1f', d) end "
              "return 'same-level spot off d=' .. string.format('%.1f', d) .. ' dz=' .. string.format('%.1f', math.abs(trtGZ + 63.33))",
              "same-level: the walk's end puts One within 2 yd of (-9245.89, 1289.27) on the egg's level (|dz| < 3)"), w(0.5)]
    c = [E("same-level spot ok", "lua", after="sp0", within=4, mn=1, premise=True,
           quote="same-level: One stands 9 yd beyond Eggs[3] on its level (within 2 yd of its spot); otherwise the egg is not "
                 "between him and Buru and the straight walk-in is not the subject"),
         E("Found near", "chat", after="b1n", before="b1ne", mn=1, premise=True,
           quote="the `.npc near` read answered"),
         E("entry %d" % EGG_E, "chat", after="b1n", before="b1ne", mn=6, mx=6,
           quote="B1 (`bb:62-93` / 1537031): Reset summons his six Buru Eggs 15514 at the C++ Eggs[] points"),
         b1s]
    st1 = Step("Spawn", "A fresh instance: Buru's six eggs and slot 3 not started; One walks 9 yd beyond the egg between him and "
                        "Buru and reads the same-level premise there", a, c)

    # B3-B6 and B9: one egg hit far away pulls him, the egg between him and One dies at his 11 yd, and it is back 120 s later
    a = [say(".gm off", "One is a player 59 yd from Buru, outside his sight"), w(1), say(".gm visible on"), w(0.5),
         mark("b3p"), lua("return trtbfight()", "B3 premise: Buru is out of combat before the egg is hit"), w(0.5),
         pick(EGG, every=0.5, mx=16), w(0.5), mark("b3"),
         say(GM_HIT % 100, "FALLBACK: the raid's first hit, 100, on the egg 9 yd off: not lethal, it pulls Buru into the fight"),
         until("local r = trtbfight() return string.find(r, 'combat=yes') ~= nil", every=0.5, mx=12, mk="b3c"),
         lua("return trtbfight()", "B3: Buru's combat state after the egg is hit"), w(0.5),
         wait_for("wire", "spell 1834 by 15370", 30, after="b3", mk="sp",
                  c="B5 premise: B8's Gain Speed 1834 is on him; it is the aura the egg's death takes off"), w(0.3),
         lua("return trtbhp0()", "B6: his health before the egg's death"), w(0.2),
         until(NEAR_11, every=0.25, mx=240, mk="near", face=True,
               c="Buru walks in: at his 11 yd the egg 9 yd from One is 2 yd ahead of him"),
         mark("eh"), lua(EGG_PICK, "the egg is selected in its own tick (Buru read within 11 yd, the egg 9 yd off)"), w(0.3),
         lua(EGG_HIT % GM_KILL, "the GM hit a tick later: the client's hit carries the selected egg, not Buru"),
         w(0.3),
         wait_for("wire", "hp- %d 0/" % EGG_E, 8, after="eh", mk="ed",
                  c="the egg's death (the client's hp- line 9 yd off)"),
         stamp("trtE"), w(0.4),
         mark("bh1"), lua("return trtbhps()", "B6: his health just after the egg's death, against the pre-death value"), w(0.5),
         mark("n4"), say(".npc near 30", "FALLBACK, a GM read: the Hive'Zara Hatchling of the dead egg"), w(2), mark("n4e"),
         hold_until("trtE", 4.5), mark("e5"), hold_until("trtE", 9), mark("em2")]
    a += [hold_until("trtE", 100), mark("b9m"),
          lua(EGG_READ, "B9: the egg at the killed spot is still a corpse at 100 s"), w(0.5)]
    a += [hold_until("trtE", 123), mark("b9n"), say(".npc near 120", "FALLBACK, a GM read: his eggs 120 s after the death"),
          w(2.5), mark("b9ne"),
          lua(EGG_READ, "B9: the egg at the killed spot is alive again, not its corpse"), w(0.5)]
    c = [E("buru=yes combat=no", "lua", after="b3p", before="b3", mn=1, premise=True,
           quote="B3 premise (`bb:307-368`): Buru is out of combat before the egg is damaged; otherwise his combat state "
                 "cannot be attributed to the egg"),
         E(att(BURU_E), "wire", after="b3", within=10, mn=1,
           quote="B3 (`bb:307-368` / 1551432): damage to an egg pulls Buru into the fight (his attack start)"),
         E("buru=yes combat=yes", "lua", after="b3", within=6, mn=1,
           quote="B3 (`bb:307-368` / 1551432): the hurt egg puts Buru in combat"),
         E("aura+ %d 1834" % BURU_E, "wire", after="b3", before="eh", mn=1, premise=True,
           quote="Gain Speed 1834 is on him before the egg dies; otherwise its removal cannot be judged"),
         E("Found near", "chat", after="n4", before="n4e", mn=1, premise=True,
           quote="the `.npc near` read answered"),
         E("entry %d" % HATCH_E, "chat", after="n4", before="n4e", mn=1,
           quote="B4 (`bb:307-368` / 1551433): the egg's death summons a Hive'Zara Hatchling 15521"),
         E("egg hit=yes near=yes", "lua", after="eh", within=3, mn=1, premise=True,
           quote="the kill's geometry: Buru within 11 yd and the egg within 11 yd of One, the egg selected one tick before the hit, "
                 "so the egg 9 yd off is then 2 yd ahead of him; otherwise the death's 5 yd cannot be judged"),
         E("hp- %d 0/" % EGG_E, "wire", after="eh", within=8, mn=1,
           quote="the egg died of the GM hit (the raid's damage)"),
         E("spell 19593 by 15514", "wire", after="eh", before="bh1", mn=1, any_=["start 19593 by 15514"],
           quote="B4 (`bb:307-368` / 1551433): the egg's Explode 19593"),
         E("aura- %d 1834" % BURU_E, "wire", after="eh", before="bh1", mn=1,
           quote="B5 (`bb:117-134`, 240-255 / 5090100): the egg's death within 5 yd above 20 % takes Gain Speed 1834 off "
                 "(with 1557) and sets his speed to 0.5"),
         E(starts(7155, BURU_E), "wire", after="eh", before="bh1", mn=1, mx=1,
           quote="B5 (`bb:117-134` / 5090100): his Creature Special 7155 at the egg's death"),
         F("sets eyes on", "chat", after="ed", within=4.5,
           quote="B5: no new target within 4.5 s of the egg's death (`bb:133`, the 6 s timer; the rows' delay-6 step fires 5.0-6.0 s "
                 "after its start on the script's whole-second grid)"),
         E("sets eyes on", "chat", after="ed", before="em2", mn=1,
           quote="B5 (`bb:117-134`, 240-255 / 5090100 delay 6): about six seconds after the egg's death he takes a new random target, "
                 "the emote 11074 again"),
         E("bhp onehit=yes", "lua", after="bh1", within=4, mn=1,
           quote="B6 (`bb:340-362`, the SetHealthPercent line commented out): his health drops only by the egg's Explode 19593 "
                 "(about 9 % of his maximum, both worlds), not by the commented line's further 8-10 %"),
         E("Found near", "chat", after="b9n", before="b9ne", mn=1, premise=True,
           quote="the `.npc near` read answered at 125 s"),
         E("entry %d" % EGG_E, "chat", after="b9n", before="b9ne", mn=6, mx=6,
           quote="B9 (`bb:178-304` / 1551433 delay 120 / 5090102-07): the egg is back 120 s after its death, read at ~125 s"),
         E("egg alive=false", "lua", after="b9m", within=4, mn=1,
           quote="B9: at 100 s the killed egg is still a corpse (the 120 s timer, `bb:191-197` / 5090105 delay 120)"),
         E("egg alive=true", "lua", after="b9ne", within=4, mn=1,
           quote="B9 (`bb:178-304`): the egg at the killed spot is alive again 120 s later, not a corpse, pinned by "
                 "CheckInteractDistance 2 (the next egg is 18 yd off)")]
    st2 = Step("Eggs", "An egg 9 yd off is hit while Buru is 59 yd away and pulls him; he walks in, and at his 11 yd the "
                       "egg 2 yd ahead of him dies: Explode, a Hatchling, Gain Speed off, the 7155 special and no new target "
                       "before 6 s; his health's drop read; and 120 s later the egg is back", a, c)

    # B1 after a wipe: a fresh corpse, One's death makes Buru evade and reset (the six eggs back, slot 3 not started)
    a = [gm_kill(EGG, mk="kx", c="FALLBACK: one more Buru Egg killed (a fresh corpse for the reset); the raid's damage"), w(1)]
    acts, w1s = slot_read(3, "w1s", 1, "(`bb:95-104` / 1537033): the fight is in progress before the wipe "
                                        "(`.debug instancedata 3` = 1)", premise=True)
    a += acts + die_acts("gdw", "wpw") + up_acts(8)
    a += [mark("w2n"), say(".npc near 120", "FALLBACK, a GM read: his six eggs after the wipe"), w(2.5), mark("w2ne"),
          lua(EGG_READ, "B1: the egg nearest One is alive again (Reset's re-summon), not the fresh corpse"), w(0.5)]
    acts, w2s = slot_read(3, "w2s", 0, "B1 (`bb:91-92` / 1537032): after the wipe's Reset slot 3 is NOT_STARTED "
                                        "(`.debug instancedata 3` = 0)")
    a += acts
    c = [E("Found near", "chat", after="w2n", before="w2ne", mn=1, premise=True,
           quote="the `.npc near` read answered after the wipe"),
         E("entry %d" % EGG_E, "chat", after="w2n", before="w2ne", mn=6, mx=6,
           quote="B1 (`bb:62-93` / 1537031): after the wipe Reset removed the fresh corpse and summoned six eggs (a 7th line is red)"),
         E("egg alive=true", "lua", after="w2ne", within=4, mn=1,
           quote="B1 (`bb:91-92` / 1537032): the egg nearest One is alive again -- Reset replaced the fresh corpse at the C++ "
                 "point, not a corpse left there; pinned by CheckInteractDistance 2"),
         w1s, w2s, god_check("gdw")] + die_checks("gdw", BURU_E, BURU, "w2s")
    st3 = Step("Wipe", "One kills one more egg and dies: Buru evades and resets -- the six eggs back at his spawn, the egg "
               "nearest One alive, slot 3 back to 0", a, c)
    add("aq20-buru-eggs", "Buru",
        "Ruins of AhnQiraj: Buru -- the Reset after a wipe, an egg's damage and death, the egg dying beside him, his health, "
        "the eggs back (B1, B3-B6, B9)",
        finish(setup, [st1, st2, st3]), 260,
        ["Measures W2, B1, B3-B6, B9:",
         "B3: an egg's damage pulls Buru into the fight;",
         "B4: the egg's death (Explode 19593, a Hatchling 15521);",
         "B5: an egg dying within 5 yd above 20 % (Gain Speed 1834 off, the Creature Special 7155,",
         "no new target before 6 s, the new target after it); B6: his health's drop from the egg;",
         "B9: the egg still a corpse at 100 s and back alive at ~123 s;",
         "B1: after a wipe his Reset -- six eggs back and slot 3 NOT_STARTED.",
         "Premises, never red for a missing setup: Buru out of combat before the egg is hit,",
         "the `.npc near` replies, and Gain Speed on him before the egg dies. B5's geometry is",
         "the kill's `near=true` premise: Buru within 11 yd (CheckInteractDistance 2) and the",
         "egg within 11 yd of One, one Lua tick, so the egg dies 2 yd ahead of him; a kill",
         "further out would be a card defect (the spot is chosen for it).",
         "The walk-in premise: after the walk One's own `.gps` reads him within 2 yd of",
         "(-9245.89, 1289.27) and 3 yd of z -63.33 -- 9 yd beyond Eggs[3] on its level;",
         "otherwise the egg is not between him and Buru and the straight walk-in is not the subject.",
         "B1's display 15654 is his template's (creature_template 15370), so it is not a B1 read",
         "on a fresh spawn; B1 is read after a wipe -- the fresh corpse gone, the six eggs back,",
         "the egg nearest One alive and slot 3 back to 0 -- and the fresh-spawn slot 3 = 0 is a",
         "premise. B1's run speed 0.5 is not read (`.npc info` prints no speed, the wire has no speed line).",
         "B5's root is not read either: its 7155 stun line, Gain Speed off, no new target before",
         "4.5 s and the new target after 6 s are.",
         "B9's 120 s is bounded both ways: still a corpse at 100 s and back at ~123 s, the egg",
         "pinned by CheckInteractDistance 2 (the next egg is 18 yd off); the C++ Respawn() and",
         "the rows' re-summon both put it back at the same point.",
         "B6: UnitHealth('target') just before the killing hit and again just after the death,",
         "compared in the client; One holds no melee (a swing would move his health between the",
         "reads), and the egg's Explode 19593 hits Buru for about 9 % of his maximum (the same on",
         "both worlds). A drop above 12 % is the commented SetHealthPercent line alive, or another",
         "damage source on him.",
         "One is a GM for the setup, the walk and the reads; a player from the egg hit on (59 yd",
         "from Buru, outside his sight), so the hit is the card's, not his sight. God mode keeps",
         "him alive for the 120 s wait; nothing is killed but his eggs. The card ends with a wipe:",
         "One dies, Buru resets (B1) and is left out of combat.",
         "The egg and the kill: One stands 9 yd beyond the C++ Eggs[3] on the line from Buru's",
         "spawn, so the egg lies between them. One Lua tick reads Buru within 11 yd, selects the",
         "egg within 11 yd and sends the GM hit in the same call: at 11 yd Buru is 2 yd short of",
         "the egg, and the hit lands within a tick or two, still inside 5 yd, so the death's",
         "`distance < 5` holds. The same spot is the B9 read's and the wipe's; the nearest egg",
         "there is the killed one."],
        trash_why="the card kills only Buru's eggs: the egg between him and One takes a 100 hit (B3's trigger) and later one GM hit "
                  "beside him (B4/B5/B6); after its 120 s respawn it is killed again for the wipe's reset (B1) -- the raid's damage "
                  "in the spell form. Buru is left reset and out of combat; nothing else is cleared (the party is god).",
        god_off="the card judges B1 after a wipe: the lead dies (`.die`) so Buru evades and Resets; the card puts god mode back on "
                "and raises him")


def card_buru():
    setup = buru_setup()
    acts, b0s = slot_read(3, "b0s", 0, "B2 premise (`bb:95-104` / 1537033): a fresh instance's Buru is NOT_STARTED "
                                        "(`.debug instancedata 3` = 0) before the pull", premise=True)
    a = [lua(BURU_LUA, "the card's Buru helpers: his health and his combat state"), w(0.5)] + acts
    a += hop_to(BURU_G, "One beside Buru, where he stands now", wait=1) + [
        mark("pw"), say(".gm off", "One is a player beside Buru"), w(1), say(".gm visible on"), w(0.5),
        pick(BURU, every=0.5, mx=16), w(0.3), say(GM_HIT % 100, "a GM hit: Buru cannot path into the slime, so the hit starts the fight"),
        wait_for("wire", att(BURU_E), 20, after="pw", mk="a", c="his attack start"), stamp("trtA"), FACE, MELEE_ON]
    acts, b2s = slot_read(3, "b2s", 1, "B2 (`bb:95-104` / 1537033): his aggro sets slot 3 IN_PROGRESS "
                                       "(`.debug instancedata 3` = 1)")
    a += acts
    # B2's threat lock: Buru selected, `.list threat` shows the puller's threat at +1000000
    a += [lua("ClearTarget() TargetByName('Buru the Gorger', true) return 'asked'",
              "FALLBACK: Buru selected for the `.list threat` read"), w(0.5),
          mark("th1"), say(".list threat", "FALLBACK, a GM read: his threat list after the pull"), w(1.5)]
    tl = TL("trtA", "b", anchor=(att(BURU_E), "wire", "pw"))
    c = [prem_att(BURU_E), b0s,
         E("sets eyes on One", "chat", after="pw", within=6, mn=1,
           quote="B2 (`bb:95-104` / 1537033, emote 11074): he locks the puller One and names him"),
         E("aura+ %d 25640" % BURU_E, "wire", after="pw", within=6, mn=1,
           quote="B2 (`bb:95-104` / 1537033): Thorns 25640 on him at the aggro"),
         b2s,
         E("Threat list for", "chat", after="th1", within=3, mn=1, premise=True,
           quote="the `.list threat` read at th1 answered"),
         E("e+06 - Player", "chat", after="th1", within=3, mn=1,
           quote="B2 (`bb:155-168` / 1537033 step 3): the puller's threat is locked at +1000000"),
         W(tl, starts(96, BURU_E), 0.4, 3.0, "B7 (`bb:178-304` / 1537035): Dismember 96 at his victim, first at 1 s; the window "
                                                "opens more than the half-second timing tolerance before the due time; a "
                                                "non-triggered cast: its start line, one per cast",
           mn=1, mx=1),
         W(tl, starts(96, BURU_E), 6.4, 9.0, "B7: then every 6 s, the second at ~7 s", mn=1, mx=1),
         W(tl, starts(96, BURU_E), 12.4, 15.0, "B7: the third at ~13 s", mn=1, mx=1),
         W(tl, "spell 1834 by 15370", 8.0, 10.5, "B8 (`bb:178-304` / 1537036): Gain Speed 1834 at 9 s; a triggered cast: one "
                                                  "`spell` line per cast", mn=1, mx=1),
         W(tl, "spell 1834 by 15370", 17.0, 19.5, "B8: then every 9 s, the second at ~18 s", mn=1, mx=1),
         E("aura+ %d 1834" % BURU_E, "wire", after="pw", within=12, mn=1,
           quote="B8 (`bb:178-304` / 1537036): the aura 1834 on him after the first cast")]
    a += tl.acts() + stop_melee()
    st1 = Step("Fight", "One pulls Buru as a player: the emote names him, Thorns 25640, Dismember every 6 s from 1 s, "
                        "Gain Speed every 9 s", a, c)

    # B10-B12: the health push under 20 %, the transform and the eggs killed, the plague, the death
    a = push_to(BURU, 19, dmg=30000, coarse=(60000, 35), pre="pp") + [w(1), mark("pe"),
         wait_for("wire", att(BURU_E), 30, after="pe", mk="rl",
                  c="B10: six seconds after the Transform he is free -- the zone takes a victim again"),
         stamp("trtT"), hold_until("trtT", 4.5), mark("p4"),
         w(1), mark("n5"), say(".npc near 300", "FALLBACK, a GM read: his eggs at the transform's end"), w(2.5), mark("n5e"),
         lua("ClearTarget() TargetByName('Buru the Gorger', true) return 'asked'",
             "FALLBACK: Buru selected for the `.list threat` read after the completion"), w(0.5),
         mark("th2"), say(".list threat", "FALLBACK, a GM read: his threat list after the completion"), w(1.5),
         hold_until("trtT", 18)]
    acts, b3s = slot_read(3, "b3s", 3, "B12 (`bb:106-115` / 1537034): his death sets slot 3 DONE "
                                       "(`.debug instancedata 3` = 3)")
    a += [mark("dk"),
          gm_kill(BURU, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"),
          w(1.5)] + acts
    c = [E("aura- %d 25640" % BURU_E, "wire", after="pp", within=30, mn=1,
           quote="B10 (`bb:178-304` / 1537037): at the 20 % crossing Transform takes Thorns 25640 off"),
         E("spell 24721 by 15370", "wire", after="pp", within=30, mn=1, any_=["start 24721 by 15370"],
           quote="B10 (`bb:178-304` / 1537037): the Transform 24721 at the crossing"),
         E(att(BURU_E), "wire", after="pe", within=10, mn=1,
           quote="B10 (`bb:178-304` / 5090112 delay 6): six seconds later he is free -- the zone takes a victim again (his attack start)"),
         E("spell 19593 by 15514", "wire", after="pe", before="n5e", mn=1, any_=["start 19593 by 15514"],
           quote="B10 (`bb:178-304`, the completion's DoKillUnit / 5090112): his remaining eggs are killed (their Explode)"),
         E("Found near", "chat", after="n5", before="n5e", mn=1, premise=True,
           quote="the `.npc near` read answered after the transform's end"),
         F("entry %d" % EGG_E, "chat", after="n5", before="n5e",
           quote="B10 (`bb:178-304` / 5090112): at the transform's end his remaining eggs are killed (none is near)"),
         E("Threat list for", "chat", after="th2", within=3, premise=True,
           quote="the `.list threat` read answered after the completion"),
         F("e+06 - Player", "chat", after="th2", within=3,
           quote="B10 (`bb:210` / 5090112): the threat list is wiped at the completion"),
         E(starts(20512, BURU_E), "wire", anchor=att(BURU_E), anchor_log="wire", after="pe", plus=5, within=2.5, mn=1, mx=1,
           quote="B11 (`bb:178-304` / 1537038): the C++'s first Creeping Plague 20512 six seconds after the completion (the "
                 "attack start at it), completion+5..+7.5"),
         E(starts(20512, BURU_E), "wire", anchor=att(BURU_E), anchor_log="wire", after="pe", plus=11, within=2.5, mn=1, mx=1,
           quote="B11: then every 6 s: the second at completion+12 (completion+11..+13.5)"),
         F(starts(20512, BURU_E), "wire", after="pp", before="p4",
           quote="B11 (`bb:291-301` / 1537038): no Creeping Plague before completion+5 s; the C++ timer counts only after the "
                 "transform ends, so the first cast is completion+6 (the rows count from the phase-2 entry, SHEET D11; with "
                 "D11's first timer of 12 s they cast at completion+6 too)"),
         E("aura+ player 20512", "wire", after="rl", within=14, mn=1, premise=True,
           quote="B12 premise (`bb:178-304` / 1537038): Creeping Plague 20512 is on One before the death; otherwise its removal "
                 "cannot be judged"),
         E("hp- %d 0/" % BURU_E, "wire", after="dk", within=10, mn=1, premise=True,
           quote="his death (the raid's damage, `.damage`); otherwise the death clauses cannot be judged"),
         E("aura- player 20512", "wire", after="dk", within=3, mn=1,
           quote="B12 (`bb:106-115` / 1537034): at his death Creeping Plague is taken off every player (One's aura- line; the "
                 "JustDied removal is in the death tick, the rows' 1537034 at once)"),
         b3s]
    st2 = Step("Transform", "One pushes Buru under 20 %: Thorns off, Transform 24721, six seconds later free and his eggs "
                             "killed; Creeping Plague every 6 s; his death takes the plague off One and slot 3 is done", a, c)
    add("aq20-buru", "Buru",
        "Ruins of Ahn'Qiraj: Buru -- the aggro, Dismember, Gain Speed, the 20 % transform, Creeping Plague and his death "
        "(B2, B7, B8, B10-B12)",
        finish(setup, [st1, st2]), 170,
        ["Measures W2, B2, B7, B8, B10-B12:",
         "B2: the pull's emote 11074 naming One, Thorns 25640, slot 3 in progress and the threat lock at +1e6;",
         "B7: Dismember 96 at 1 s then every 6 s; B8: Gain Speed 1834 every 9 s;",
         "B10: the under-20 % transform -- Thorns off, Transform 24721, six seconds later free",
         "(the zone takes a victim again), the threat wiped and his eggs killed;",
         "B11: Creeping Plague 20512 at completion+6 and every 6 s after;",
         "B12: his death taking the plague off One and slot 3 done.",
         "Premises, never red for a missing setup: slot 3 not started before the pull, Thorns' aura+",
         "and the pull's attack start, the `.npc near` and `.list threat` replies, One's Creeping",
         "Plague aura before the death, and his death line. The pull, Thorns, the slot and the",
         "threat lock are B2's; the windows of B7/B8 are counted from the attack start line (`anchor_plus`).",
         "Partly measured: B10's root and speed 1.0 are read as Thorns off + the Transform + the",
         "re-aggro + eggs gone, not by their own fields; the threat wipe is read with `.list threat`",
         "(the +1e6 line gone at the completion); B12's removal is One's aura only (the rest are the same one-player party).",
         "The push is One's GM hits in the spell form from 100 % to 19 % (a 60000 coarse hit to",
         "below 35 %, then 30000 to 19), standing in for the raid's damage; at the crossing the C++",
         "transforms him and, six seconds later, DoKillUnit kills every living egg (the rows' 5090112",
         "does the same). One holds melee for the B7/B8 windows only and stops it before the push,",
         "so his swing cannot be read as the Transform's damage.",
         "B11's first Creeping Plague is six seconds after the completion: the C++'s plague timer",
         "was 6000 at Reset and counts only after the transform ends (`bb:291-301`); the two cast",
         "windows are anchored on the attack start line at the completion and read completion+5..+7.5",
         "and +11..+13.5. The rows' 1537038 counts from the phase-2 entry (SHEET D11); with D11's",
         "first timer of 12 s they cast at completion+6 too, so both worlds hold the same windows and",
         "the forbid before completion+5 s is green on w1 as well.",
         "B12: the aura+ player 20512 read is the premise that the plague is on One; the death's",
         "RemoveAurasDueToSpell(20512) over every player is read as One's aura- line, and",
         "`.debug instancedata 3` = 3 is the DONE slot."],
        trash_why="the card kills only Buru; his eggs are killed by his own transform (B10), not by the card, and the Hatchlings "
                  "of the killed eggs stay in combat with the god One at the end. One holds melee for the Dismember/Gain Speed "
                  "windows; the rest of the damage is One's GM hits in the spell form (the push and the kill); nothing else is "
                  "cleared (the party is god)")


# ---------------------------------------------------------------- Ayamiss
AY_E = 15369
AY = "Ayamiss the Hunter"
AY_G = 90891  # (-9698.38 1535.55 21.444), map 509: the base creature row, found in tw_world_creature.sql
AY_POISON = 25748
AY_SPRAY = 25749
AY_PARA = 25725
AY_FRENZY = 8269
AY_LASH = 25852
AY_TRASH = 3391

THREAT_ARM = ("if not trtTQ then trtTQ = CreateFrame('Frame') trtTQ:RegisterEvent('CHAT_MSG_SYSTEM') trtTQ:SetScript('OnEvent', function() "
              "local m = arg1 or '' if string.find(m, '^Threat list for') then trtTV = {} return end if not trtTV then return end "
              "local _, _, v, n = string.find(m, '^%s*([%d%.e%+%-]+) %- Player (%a+) %(') if n then trtTV[n] = tonumber(v) end end) end "
              "trtTV = nil return 'threat armed'")

AY_LUA = (
    # her height: `.npc info` prints `Position: %f %f %f.`
    "function trtzp() if not trtZF then trtZF = CreateFrame('Frame') trtZF:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtZF:SetScript('OnEvent', function() local _, _, x, y, z = string.find(tostring(arg1), 'Position: ([%-]?%d+%.?%d*) ([%-]?%d+%.?%d*) ([%-]?%d+%.?%d*)') "
    "if x then trtPZ = tonumber(z) end end) end return 'z watch' end "
    "function trtzh(tag) local p = trtPZ or 0 local d = trtZ0 and (p - trtZ0) or 0 "
    "return tag .. ' got=' .. (trtPZ and 'yes' or 'no') .. ' ' .. tag .. ' up=' .. ((p > 40) and 'yes' or 'no') .. ' ' .. tag .. ' ok=' .. ((d > 15 and d < 25) and 'yes' or 'no') .. ' z=' .. string.format('%.1f', p) .. ' rise=' .. string.format('%.1f', d) end "
    "function trtzg() local p = trtPZ or 99 local d = trtZ0 and (p - trtZ0) or 0 "
    "return 'a9 z=' .. string.format('%.1f', p) .. ' got=' .. (trtPZ and 'yes' or 'no') .. ' down=' .. ((d <= -10) and 'yes' or 'no') .. ' drop=' .. string.format('%.1f', d) end "
    # the Paralyze aura, read from the server's own list (`.list auras` prints `id: %d eff: ...`)
    "function trtaura() if not trtAF then trtAF = CreateFrame('Frame') trtAF:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtAF:SetScript('OnEvent', function() local _, _, id = string.find(tostring(arg1), 'id: (%d+)') if id and tonumber(id) == 25725 then trtAP = true end end) end return 'aura watch' end "
    "function trtset() trtPN = nil if trtA1 then trtPN = UnitName('player') elseif trtA2 then local u = trtpm('Mago') trtPN = u and UnitName(u) or 'Mago' end "
    "return 'para=' .. tostring(trtPN) .. ' one=' .. tostring(trtA1) .. ' two=' .. tostring(trtA2) end "
    # A6: the threat table before, right after and 10 s later
    "function trtsnap(t) local d = {} for k, v in pairs(trtTV or {}) do d[k] = v end "
    "if t == 0 then trtT0 = d elseif t == 1 then trtT1 = d else trtT2 = d end return 'snap ' .. t end "
    "function trtpre() local o = (trtT0 or {})[UnitName('player')] or 0 local t = 0 "
    "for k, v in pairs(trtT0 or {}) do if k ~= UnitName('player') then t = t + v end end "
    "return 'a6 pre ok=' .. ((o > 0 and t > 0) and 'yes' or 'no') .. ' one=' .. o .. ' other=' .. t end "
    "function trthit() local n = trtPN local b = (trtT0 or {})[n] or 0 local a = (trtT1 or {})[n] or 0 "
    "local ob, oa = 0, 0 for k, v in pairs(trtT0 or {}) do if k ~= n then ob = ob + v end end "
    "for k, v in pairs(trtT1 or {}) do if k ~= n then oa = oa + v end end "
    "return 'a6 hit ok=' .. ((n and b > 0 and a <= b * 0.05 and ob > 0 and oa >= ob * 0.9) and 'yes' or 'no') .. ' n=' .. tostring(n) .. ' b=' .. b .. ' a=' .. a .. ' ob=' .. ob .. ' oa=' .. oa end "
    "function trtback() local n = trtPN local b = (trtT0 or {})[n] or 0 local f = (trtT2 or {})[n] or 0 "
    "return 'a6 back ok=' .. ((n and b > 0 and f >= b * 0.9) and 'yes' or 'no') .. ' n=' .. tostring(n) .. ' b=' .. b .. ' f=' .. f end "
    "return 'ayamiss helpers'")

AY_WHY = ("the card plays in a fresh instance at Ayamiss (a hop lands there); neither card clears anything and nothing is killed but the "
          "card's own subject: the party is god and no window reads an entry but Ayamiss's or one her own Paralyze or 60 s timer summons")


def ay_aura_on_player(mk):
    """The Paralyze aura on One, read from the server's `.list auras` (the aura's id 25725), the selected unit being One."""
    return [lua("trtAP = nil TargetUnit('player') return 'aura one'", "One is selected for the aura read"), w(0.5),
            mark(mk), say(".list auras", "FALLBACK, a GM read: One's auras as the server holds them"), w(1.5), mark(mk + "e"),
            lua("trtA1 = trtAP and true or false trtA2 = nil return trtset()", "A5: the Paralyze aura (25725) is on One, or on no player")]


def ay_aura_both(mk):
    """The hit Paralyze's victim: each player's server aura list, then the name of the one with 25725."""
    return [lua("trtAP = nil TargetUnit('player') return 'aura one'", "One is selected for the aura read"), w(0.5),
            mark(mk), say(".list auras", "FALLBACK, a GM read: One's auras"), w(1.5), mark(mk + "e"),
            lua("trtA1 = trtAP and true or false return 'one=' .. tostring(trtA1)", "A6: whether One carries 25725"),
            lua("local u = trtpm('Mago') if u then trtAP = nil TargetUnit(u) end return 'aura mago'",
                "A6: Mago is selected for the second aura read (his unit from the party)"), w(0.5),
            mark(mk + "2"), say(".list auras", "FALLBACK, a GM read: Mago's auras"), w(1.5), mark(mk + "2e"),
            lua("trtA2 = trtAP and true or false return trtset()", "A6: the Paralyze's victim, by the aura")]


def card_ayamiss_air():
    setup = solo_setup("Setup: a new instance at Ayamiss, the world proof (W2)", AY_G, AY, pre_out=pre_out_bots(["Mago"]))
    party = party_step(["Mago"])
    a = [lua(AY_LUA, "the card's height and Paralyze and threat verdicts"), lua("return trtaura()", "the `.list auras` watch is armed"),
         lua("return trtzp()", "the `.npc info` Position watch is armed"), w(0.5)]
    # Mago joins before the pull (a bot added after it is refused: the instance is in combat, Map.cpp:2573), at the Ruins' entrance,
    # far out of her sight; `.summon Mago` brings him in for A6
    a += [say(".go xyz -8436.5 1519.2 31.9 509",
              "FALLBACK, setup: One hops to the Ruins' entrance (the entrance trigger's target, floor z), 1260 yd from her, where Mago "
              "joins out of any creature's sight"), w(2)]
    a += join_acts(["Mago"], role="dps", attack=False)
    a += [say(".bot stay Mago", "the player's own bot command: Mago waits at the entrance"), w(1)]
    a += pull_boss(AY_E, AY, AY_G, att_text="target %d -> player" % AY_E, swing=True)
    # E: her threat starts at 0 (she flies 20 yd up, out of the hold's reach): a GM hit puts One on her list
    a += [pick(AY, every=0.5, mx=16), w(0.3), say(GM_HIT % 5000, "a GM hit puts One on her list (her threat starts at 0)")]
    # A3: her height at a+1.2 (before the 5 s rise) and at a+8.5 (after it), by `.npc info` Position
    a += [hold_until("trtA", 1.2), mark("z0"), say(".npc info", "FALLBACK, a GM read: her Position before the rise"), w(1.5),
          lua("trtZ0 = trtPZ return trtzh('pre')", "A3: her height at a+1.2")]
    a += [hold_until("trtA", 8), lua("trtPZ = nil return 'z reset'",
                                     "the old Position is dropped: a lost reply must read got=no"),
          mark("z1"), say(".npc info", "FALLBACK, a GM read: her Position after the rise"), w(1.5),
          lua("return trtzh('post')", "A3: her height at a+8.5, the rise due 5 s after the pull")]
    a += [wait_for("wire", "25725 by 15369", 10, after="a", c="A5: the first Paralyze at 10 s"), w(1),
          mark("n1"), say(".npc near 70", "FALLBACK, a GM read: the Larva 15555 at one of her two points"), w(2.5), mark("n1e")]
    a += ay_aura_on_player("ua1")
    acts, sl5 = slot_read(5, "sl5", 1, "A2 (`ba:186-190` / 1536933): the pull sets instance slot 5 IN_PROGRESS "
                                      "(`.debug instancedata 5` = 1)")
    a += acts
    # the second Paralyze: the clock the third is counted from; its stun ends before the bot's attack command
    a += [wait_for("wire", "25725 by 15369", 15, after="ua1e", mk="pz0", c="A6: the second Paralyze (~25 s)"), w(1), mark("pz0e")]
    # the melee hold is ended before it is set again (the runner refuses a second hold while one is on)
    a += stop_melee()
    # the aura read left One selected as himself: the boss is picked again before the bot's attack command reads his target
    a += [pick(AY, every=0.5, mx=16), w(0.5), FACE,
          A({"melee": True}, "One holds melee on Ayamiss again after the aura read"),
          say(".summon Mago", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
          say(".bot follow Mago", "the player's own bot command: Mago follows One again"), w(0.5),
          say(".bot attack Mago", "the player's own bot command: Mago attacks One's target (he must be on her list)"), w(0.5)]
    # A6: one bot spell has to land for Mago to hold threat, and it can be knocked back or fully resisted (a resist adds 0 threat,
    # Spell.cpp:1351). So the threat list is read every 2 s (up to 30 s) until Mago stands on it above 0, and `.bot attack` is sent again
    # every third pass. Every Paralyze saves, zeroes and restores a victim's threat (`ba:159-171`), so the read follows the first
    # Paralyze after Mago holds threat, and the one after that is the hit.
    a += [lua(THREAT_ARM, "the `.list threat` reply is read into trtTV"), lua("trtMT = 0 return 'retry count reset'"),
          until("if trtTV and (trtTV['Mago'] or 0) > 0 then return true end "
                "if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
                "trtMT = trtMT + 1 if math.mod(trtMT, 3) == 0 then SendChatMessage('.bot attack Mago', 'SAY') end "
                "trtTV = nil SendChatMessage('.list threat', 'SAY') return false" % (esc(AY), esc(AY)), every=2, mx=15,
                c="FALLBACK, a GM read: Mago's hit is on her threat list (above 0); a bot knocked back or resisted is told to attack again"),
          lua("local m = trtTV and trtTV['Mago'] if m and m > 0 then return 'mago threat ' .. m end return 'mago nothreat'",
              "A6: Mago's threat on her list, read once the loop ends"),
          mark("mt")]
    a += [wait_for("wire", "25725 by 15369", 17, after="mt", mk="pz1", c="A6: the Paralyze after Mago holds threat (~15 s apart)"),
          stamp("trtP3"), hold_until("trtP3", 11.5),
          mark("t0"), say(".list threat", "FALLBACK, a GM read: her threat list before the next Paralyze"), w(1.5),
          lua("return trtsnap(0)", "A6: the threat table before the hit"), lua("return trtpre()", "A6: both players are on her list"),
          wait_for("wire", "25725 by 15369", 8, after="t0", mk="pz2", c="A6: the Paralyze after the before-read"),
          stamp("trtP"), w(1),
          mark("af"), say(".list threat", "FALLBACK, a GM read: her threat list right after the hit"), w(1.5),
          lua("return trtsnap(1)", "A6: the threat table after the hit")]
    # the aura reads select One and Mago: the hold ends first and is set again on her after them
    a += stop_melee()
    a += ay_aura_both("ua2")
    a += [pick(AY, every=0.5, mx=16), w(0.5), FACE, A({"melee": True}, "One attacks her again after the aura reads"),
          w(1), lua("return trthit()", "A6: the hit player's threat and the other's, compared")]
    a += [hold_until("trtA", 62), mark("n0"), say(".npc near 130", "FALLBACK, a GM read: the 60 s swarm"), w(2.5), mark("n0e")]
    a += [hold_until("trtP", 12), say(".list threat", "FALLBACK, a GM read: her threat list 12 s after the hit"), w(1.5),
          lua("return trtsnap(2)", "A6: the threat table at the restore"), lua("return trtback()", "A6: the hit player's threat back"),
          hold_until("trtA", 67)]
    c = [prem_att(AY_E, mk_after="pw", within=30, att_text="target %d -> player" % AY_E),
         sl5,
         E("pre got=yes", "lua", after="z0", within=3, mn=1, premise=True,
           quote="A3 premise: her Position was parsed from `.npc info` before the rise; otherwise the rise cannot be judged"),
         E("pre up=no", "lua", after="z0", within=3, mn=1, premise=True,
           quote="A3 premise: she is still down at a+1.2 (Position z under 40); otherwise the rise cannot be judged"),
         E("post up=yes", "lua", after="z1", within=3, mn=1,
           quote="A3 (`ba:192-207`): 5 s after the pull she moves 20 yd up (`SetFly`, `MovePoint` and `MonsterMove` to z + 20); her Position at a+8.5 is above 40"),
         E("post ok=yes", "lua", after="z1", within=3, mn=1,
           quote="A3: the rise is 20 yd (the Position's z goes from 21.4 to 41.4: a 15-25 yd gain)"),
         E(starts(AY_POISON, AY_E), "wire", anchor="target %d -> player" % AY_E, anchor_log="wire", after="pw", plus=4, within=2.5, mn=1,
           quote="A4 (`ba:192-344` / 1536939): Poison Stinger 25748 at her victim, its 5 s timer, a+4..a+6.5"),
         E(starts(AY_POISON, AY_E), "wire", after="a", within=55, mn=8,
           quote="A4 (`ba:192-344` / 1536939): then every 2-3 s (`m_uiPoisonStinger_Timer = urand(2000, 3000)`): eight or more casts in the first 55 s"),
         E(starts(AY_SPRAY, AY_E), "wire", anchor="target %d -> player" % AY_E, anchor_log="wire", after="pw", plus=9, within=4.5, mn=1,
           quote="A4 (`ba:192-344` / 1536940): Stinger Spray 25749 at her victim, its 10 s timer, a+9..a+13.5 (a 2 s Poison Stinger cast slips it)"),
         E(starts(AY_SPRAY, AY_E), "wire", anchor=starts(AY_SPRAY, AY_E), anchor_log="wire", after="a", plus=14, within=8, mn=1,
           quote="A4 (`ba:192-344` / 1536940): then every 15-20 s (`urand(15000, 20000)`): the second 15-20 s after the first"),
         F("melee by 15369", "wire", after="a", within=64,
           quote="A4 (`ba:192-344`): no melee in phase 1 (she is in the air and `IsCombatMovementEnabled()` is off until the 70 % landing)"),
         E("Found near", "chat", after="n1", before="n1e", mn=1, premise=True,
           quote="the `.npc near` read answered"),
         E("entry 15555", "chat", after="n1", before="n1e", mn=1,
           quote="A5 (`ba:192-344`, `ba:347-427` / 1536945 / 5090050-51): a Hive'Zara Larva 15555 spawns at one of her two points on the Paralyze"),
         E("at -9700.2 1568.0", "wire", after="a", before="n0", mn=1,
           any_=["at -9659.2 1530.9", "at -9659.3 1530.9"],
           quote="A5 (`ba:192-344`, `ba:347-427` / 5090050-51): the Larva's first look on the wire is at one of her two spawn points "
                 "(-9700.2 1568.0 or -9659.2 1530.9), not anywhere else"),
         E("by 15546 on player", "wire", after="a", before="n0e", mn=1,
           quote="A8 (`ba:192-344` / 1536947): a summoned Swarmer 15546 attacks the player (the first is seen only by its attack, "
                 "at the 60 s summon, before the read at a+62)"),
         E("Target unit has ", "chat", after="ua1", before="ua1e", mn=1, premise=True,
           quote="the `.list auras` read answered; otherwise the Paralyze aura cannot be judged"),
         E("one=true", "lua", after="ua1", within=6, mn=1,
           quote="A5 (`ba:159-171`): the first Paralyze's aura 25725 is on One (alone on her list at 10 s)"),
         E(starts(AY_PARA, AY_E), "wire", anchor="target %d -> player" % AY_E, anchor_log="wire", after="pw", plus=9, within=4.5, mn=1,
           quote="A5 (`ba:192-344` / 1536944): the first Paralyze at 10 s (`m_uiSummonPlayer_Timer = 10000`)"),
         E(starts(AY_PARA, AY_E), "wire", after="a", within=50, mn=3,
           quote="A5: then every 15 s (`m_uiSummonPlayer_Timer = 15000`): three casts by a+50"),
         E("move 15555 walk to -9697.0 1537.3", "wire", after="n1", within=8, mn=1,
           any_=["move 15555 run to -9697.0 1537.3", "move 15555 ?walk to -9697.0 1537.3",
                 "move 15555 ?run to -9697.0 1537.3"],
           quote="A7 partial (MD7): the Larva walks to her altar foot; the feed leg and Feed 25721 are not claimed"),
         E("a6 pre ok=yes", "lua", after="t0", within=5, mn=1, premise=True,
           quote="A6 premise: both players hold threat on her before the Paralyze that hits (Mago has fought since the join); otherwise the hit's threat cannot be judged"),
         E("mago threat ", "lua", after="pz0e", within=45, mn=1, premise=True,
           quote="A6 premise: Mago's hit is on her threat list (above 0) before the Paralyze the read follows; a bot that never lands a hit "
                 "(knocked back, resisted) leaves the hit's threat unjudgeable"),
         E("Target unit has ", "chat", after="ua2", before="ua2e", mn=1, premise=True,
           quote="One's `.list auras` read answered"),
         E("Target unit has ", "chat", after="ua22", before="ua22e", mn=1, premise=True,
           quote="Mago's `.list auras` read answered"),
         E("a6 hit ok=yes", "lua", after="ua22e", within=6, mn=1,
           quote="A6 (`ba:159-171`): the Paralyze's victim's threat is set -100 % (0, or gone from the list) while the other player keeps his; the victim by the aura, not by the drop"),
         E("a6 back ok=yes", "lua", after="pz2", within=20, mn=1,
           quote="A6 (`ba:159-171`): 10 s later in phase 1 the saved threat is added back (`addThreatDirectly`, `m_fSacrificeAggro`); the read is 12 s after the cast"),
         E("Found near", "chat", after="n0", before="n0e", mn=1, premise=True,
           quote="the `.npc near` read answered"),
         E("entry 15546", "chat", after="n0", before="n0e", mn=20, mx=20,
           quote="A8 (`ba:192-344` / 1536947): at 60 s twenty Hive'Zara Swarmers 15546 are summoned at (-9650 1577 47); the read is at a+62 or later"),
         god_premise("Mago"), near_premise("Mago")]
    add("aq20-ayamiss-air", "Ayamiss",
        "Ruins of Ahn'Qiraj: Ayamiss -- the pull, the 20 yd rise, Poison Stinger and Stinger Spray, Paralyze and the Larva, the saved "
        "threat, the Larva's spawn point, the 60 s swarm and its attack (A2-A6, A8)",
        finish(setup, [party, Step("Fight", "Mago joins before the pull at the Ruins' entrance; One pulls Ayamiss as a player, holds melee and "
                                        "reads her rise: Poison Stinger and Stinger Spray, Paralyze and a Larva, the threat "
                                        "saved and restored on the Paralyze after Mago holds it, twenty Swarmers at 60 s", a, c)]),
        120,
        ["Measures W2, A2-A6 and A8: the pull sets slot 5 in progress (A2); 5 s in she rises 20 yd, her Position read before and after (A3); "
         "Poison Stinger 25748 at 5 s then every 2-3 s and Stinger Spray 25749 at 10 s then every 15-20 s, with no melee (A4); Paralyze 25725 "
         "at 10 s then every 15 s, its aura on a player and a Larva 15555 first seen at one of her two points, -9700.2 1568.0 or -9659.2 1530.9 (A5); on the Paralyze after Mago holds threat the victim's "
         "threat is set to 0 while the other player keeps his, and the saved threat is back 10 s later (A6); twenty Swarmers 15546 at 60 s, one of them attacking the player (A8).",
         "Party: One + the bot Mago (ranged dps), as SHEET 4 plans for A6 (a second threat holder; a melee tank cannot reach her 20 yd up). "
         "Mago waits offline in Stormwind, joins before the pull at the Ruins' entrance, 1260 yd from her and out of any creature's sight (a "
         "bot added after the pull is refused: the instance is in combat, Map.cpp:2573) and is parked there with `.bot stay`: an online bot at "
         "her spawn would take the pull first. So the first "
         "Paralyze (10 s) hits One alone and its aura is read on him; A6 is read on the first Paralyze after Mago holds threat (about 55-70 s: his one hit can be knocked back or resisted, so the card "
         "reads her threat list every 2 s up to 30 s, telling him to attack again every third pass), after the previous one's restore: the victim is identified from the server's `.list auras` (25725), "
         "never from the threat drop itself, then the before/after/restored threats are compared for both players. The card ends with Ayamiss "
         "in combat (she is not killed) and up to twenty Swarmers; the next card's `.instance unbind` starts a new instance.",
         "A2 and D7: the pull is made at her spawn (0 yd), so the 40 yd sight is not measured; nor is the C++'s feign-death/unattackable "
         "exclusion (D7: the rows' condition 509072 cannot leave out a feigning player). The card reads in combat and slot 5 = 1, which both "
         "worlds share.",
         "A7 partial (MD7): the Larva's first walk leg to (-9697.0 1537.3) is the same on both worlds and is read; the later legs (`ba:347-427`'s "
         "exact float compares) and Feed 25721 (the rows' Larva 1555531 carries no Feed) are not claimed. A8's 15 s out-of-combat despawn is "
         "not read either (the swarmers are summoned into the zone's combat and stay): only the first wave's twenty are counted, and its 60 s "
         "repetition is not read.",
         "The reads: `.npc info` Position (z, parsed in Lua), `.list auras` (the aura's id 25725 on a player), `.list threat` (parsed in Lua, "
         "one line a player) and `.npc near`; the combat-log cast lines, the Larva's wire move and the chat emote. The `.npc near` for the "
         "Larva is 70 yd from the altar where the first Paralyze puts One (its two points are 51 and 57 yd off); the swarmers' point is "
         "97-104 yd off, read at 130 yd. One is a player for the fight; the GM is used for the reads, the join and the aura lists."],
        companion=["Mago"],
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at Ayamiss's spawn, the W2 read of "
                     "the AI class) and the companion's logout before it (a grouped online bot follows the lead in and takes the pull)",
        trash_why=AY_WHY)


def card_ayamiss_ground():
    setup = solo_setup("Setup: a new instance at Ayamiss, the world proof (W2)", AY_G, AY)
    a = [lua(AY_LUA, "the card's height and threat verdicts"), lua("return trtzp()", "the `.npc info` Position watch is armed"), w(0.5)]
    a += pull_boss(AY_E, AY, AY_G, att_text="target %d -> player" % AY_E, swing=True)
    # A9: three hits to 73 % (9 % each of her 333100) right after the pull, so no hit falls into the first Paralyze's stun
    a += push_to(AY, 74, dmg=30000)
    # the air phase: she is 20 yd up and the first Paralyze puts One at the altar; a held swing would be refused at range when the
    # stun ends, so the hold ends here and is set again on the ground (the re-hold after the crossing)
    a += stop_melee()
    # her height after the rise and before the landing: the landing is a drop of 10 yd or more from this read
    a += [hold_until("trtA", 8), mark("zu"), say(".npc info", "FALLBACK, a GM read: her Position after the rise"), w(1.5),
          lua("trtZ0 = trtPZ return trtzh('up')", "A9: her height after the rise (above 40)")]
    # the first Paralyze stuns One and puts him at the altar; its restore is over 11 s after the cast
    a += [wait_for("wire", "25725 by 15369", 15, after="a", mk="pz1", c="A9: the first Paralyze"),
          stamp("trtP"), hold_until("trtP", 11)]
    # threat before the crossing, after the Paralyze's restore
    a += [lua(THREAT_ARM, "the `.list threat` reply is read into trtTV"),
          mark("t0"), say(".list threat", "FALLBACK, a GM read: her threat list after the first Paralyze's restore"), w(1.5),
          lua("trtVN = UnitName('player') trtB = (trtTV or {})[trtVN] or 0 "
              "return 'a9 before ok=' .. ((trtB > 0) and 'yes' or 'no') .. ' b=' .. trtB",
              "A9: One's threat before the crossing (a value above 0)")]
    # the crossing hit: 73 % to ~64 %, the 70 % line and the wipe
    a += push_to(AY, 69, mk="p69", dmg=30000, pre="pp")
    a += [mark("af"), say(".list threat", "FALLBACK, a GM read: her threat list after the 70 % crossing"), w(1.5),
          lua("local a = (trtTV or {})[trtVN] or 0 "
              "return 'a9 after ok=' .. ((trtB and trtB > 0 and a < trtB * 0.1) and 'yes' or 'no') .. ' a=' .. a .. ' b=' .. tostring(trtB)",
              "A9: her threat list right after the landing is 0 (the -100 % wipe)")]
    a += [pick(AY, every=0.5, mx=16), w(0.5), FACE,
          A({"melee": True}, "One attacks her again: the wiped list keeps the current victim"),
          w(3)]
    a += stop_melee()
    a += [w(2),
          lua("trtPZ = nil return 'z reset'", "the old Position is dropped: a lost reply must read got=no"),
          mark("z0"), say(".npc info", "FALLBACK, a GM read: her Position after the landing"), w(1.5),
          lua("return trtzg()", "A9: her height after the landing")]
    a += [pick(AY, every=0.5, mx=16), w(0.5), FACE, A({"melee": True}, "One holds melee on her on the ground"), w(35)]
    # A11: the 20 % Frenzy; A12: her death
    a += push_to(AY, 19, mk="p20", dmg=30000, pre="pp2")
    a += [w(1.5), mark("pe"), w(8), mark("pe2")]
    a += [gm_kill(AY, mk="dd", c="FALLBACK: one GM hit over her whole health (the raid's damage; the death is read)"), w(1.5)]
    acts, sl = slot_read(5, "sl", 3, "A12 (`ba:153-157` / 1536934): `.debug instancedata 5` = 3 (DONE) once she is dead")
    a += acts
    c = [prem_att(AY_E, mk_after="pw", within=30, att_text="target %d -> player" % AY_E),
         E("a9 before ok=yes", "lua", after="t0", within=3, mn=1, premise=True,
           quote="A9 premise: One holds threat on her before the crossing (restored after the first Paralyze); otherwise the wipe cannot "
                 "be read"),
         E("a9 after ok=yes", "lua", after="af", within=4, mn=1,
           quote="A9 (`ba:192-344` / 1536937): at <= 70 % her threat is set -100 % for every player (`.list threat` says 0; One is the only "
                 "player, SHEET 5)"),
         E("up got=yes", "lua", after="zu", within=4, mn=1, premise=True,
           quote="A9 premise: her Position was parsed from `.npc info` after the rise; without it a landing cannot be told from a world "
                 "where she never rose"),
         E("up up=yes", "lua", after="zu", within=4, mn=1, premise=True,
           quote="A9 premise: she is above 40 after the rise (5 s in, `ba:192-207`); the landing is judged as a drop from this read"),
         E("a9 z=", "lua", after="z0", within=4, mn=1, premise=True,
           quote="A9 premise: her Position is read after the chase"),
         E("got=yes", "lua", after="z0", within=4, mn=1, premise=True,
           quote="A9 premise: her Position was parsed from `.npc info` after the chase; otherwise the landing cannot be judged"),
         E("down=yes", "lua", after="z0", within=4, mn=1,
           quote="A9 (`ba:192-344` / 1536937): she lands: her Position drops 10 yd or more from the read after the rise (above 40)"),
         E("move 15369 fly to ", "wire", after="pp", within=20, mn=1,
           any_=["move 15369 fly to ", "move 15369 run to ", "move 15369 walk to ", "move 15369 ?run to ", "move 15369 ?walk to "],
           quote="A9 (`ba:192-344` / 1536937): combat movement comes back and she chases One after the 70 % crossing (the wire's move line)"),
         E(starts(AY_SPRAY, AY_E), "wire", after="p69", within=40, mn=2,
           quote="A10: the ground Spray's 6-12 s cadence: two casts by the phase's 40 s (SHEET D12: the C++ carries the air timer, "
                 "the rows start fresh; the first cast is not judged)"),
         E(starts(AY_LASH, AY_E), "wire", after="pp", within=20, mn=1,
           quote="A10 (`ba:192-344` / 1536942): Lash 25852 at her victim, its 15 s timer (its timer runs only from the landing, so the window "
                 "starts before the crossing mark at the push's `pp`)"),
         E(starts(AY_LASH, AY_E), "wire", after="pp", within=40, mn=2,
           quote="A10: then every 8-15 s (`urand(8000, 15000)`): a second cast by the phase's 36 s"),
         E(starts(AY_TRASH, AY_E), "wire", after="pp", within=18, mn=1,
           quote="A10 (`ba:192-344` / 1536943): Thrash 3391 at her victim, its 10 s timer (the window starts before the crossing mark)"),
         E(starts(AY_TRASH, AY_E), "wire", after="pp", within=34, mn=2,
           quote="A10: then every 5-7 s (`urand(5000, 7000)`)"),
         E("melee by 15369", "wire", after="p69", within=20, mn=1,
           quote="A10 (`ba:192-344`): she melees on the ground (`DoMeleeAttackIfReady`)"),
         E("goes into a frenzy!", "chat", after="pp2", before="pe", mn=1, mx=1,
           quote="A11 (`ba:210-218`): the enrage emote 10645, once"),
         E(starts(AY_FRENZY, AY_E), "wire", after="pp2", before="pe2", mn=1, mx=1,
           quote="A11 (`ba:210-218` / 1536938): Frenzy 8269 once at <= 20 % (`m_bIsEnraged`)"),
         E("aura+ 15369 8269", "wire", after="pp2", within=8, mn=1,
           quote="A11: the Enrage aura on her"),
         E("hp- 15369 0/", "wire", after="dd", within=10, mn=1, premise=True,
           quote="A12 premise: she died of the GM hit (the raid's damage)"),
         sl]
    add("aq20-ayamiss-ground", "Ayamiss",
        "Ruins of Ahn'Qiraj: Ayamiss -- the 70 % landing and the threat wipe, the ground spells, the 20 % Frenzy, her death (A9-A12)",
        finish(setup, [Step("Fight", "One pulls Ayamiss as a player and pushes her to 69 %: she lands, chases and her threat is wiped; the "
                                       "ground phase's Spray, Lash, Thrash and melee; a push to 19 % brings the Frenzy; her death",
                             a, c)]),
        150,
        ["Measures W2, A9-A12: at <= 70 % she lands (her Position drops 10 yd or more from the read after the rise, which was above 40), "
         "combat movement returns and she chases, and every player's threat is set -100 % (`.list threat` 0; One is the only player, SHEET 5); "
         "the ground phase's Stinger Spray 25749 every 6-12 s, Lash 25852 every 8-15 s (first at 15 s), Thrash 3391 every 5-7 s (first at "
         "10 s) and her melee (A10); at <= 20 % Enrage 8269 once with emote 10645 (A11); her death sets slot 5 DONE (A12).",
         "D1: the C++ compares the health percent at <= 70 and <= 20 (`ba:192-344`, `ba:210-218`); the pushes stop at 73 % then 64 % and at "
         "19 %, so the crossing is the same on a rows world with an HP 69/19 event and no claim is made on the exact-percent boundary. The "
         "hits are One's GM hits in the spell form (30000, 9 % of her 333100), standing in for the raid's damage; the three hits to 73 % come "
         "right after the pull, before the first Paralyze's stun, and the crossing hit waits for its restore.",
         "A9's wipe read: the threat entry stays at 0 rather than vanishing (ThreatManager's -100 % is a percent change), and the current "
         "victim is kept by the next victim pick, so she neither evades nor loses One. The read after the crossing is taken with One's swing "
         "off (the crossing push starts after `melee = false`); One then re-adds threat by a short melee, stops again and pushes her across "
         "the 70 % line, so the chase is a real move line and the landing is read after it. The first Paralyze puts One at the altar (spell "
         "25725), so the landing is a drop from the read after the rise, not an absolute z: the altar is higher than her spawn.",
         "A10's timers are read from the phase crossing mark `p69`, not from the pull: Lash and Thrash are not decremented in the air phase "
         "(`ba:192-344` only decreases the air branch), so they start at their Reset values 15 s and 10 s after the landing; the rows' ground "
         "rows carry the same 15000/10000. The first ground Spray's own timing differs by world (SHEET D12: the C++ carries the air "
         "Spray timer across the landing, the rows start the ground Spray fresh at 6-12 s), so the first cast is not judged; the "
         "6-12 s cadence is read from the second cast on.",
         "The landing is read with `.npc info` Position parsed in Lua, the threat with `.list threat` parsed in Lua, the chase with the wire's "
         "move line. One is a player for the pull and the fight; the GM is used for the hops, the pushes, the reads and the kill. Nothing is "
         "cleared: the party is One with god mode. The card ends with her dead and the 60 s Swarmers still in combat (they are not linked to "
         "her); the next card's `.instance unbind` starts a new instance."],
        setup_reason="the Setup is the raid entry the card needs (the unbind, the hop into a fresh instance at Ayamiss's spawn, the W2 read of "
                     "the AI class) and kills nothing",
        trash_why=AY_WHY)


# ---------------------------------------------------------------- Ossirian
OSS_E = 15339
OSS = "Ossirian the Unscarred"
OSS_G = 90893  # (-9493.6 2030.27 105.48), creature row 90893
OSS_SLOT = 6  # TYPE_OSSIRIAN (ruins_of_ahnqiraj.h:24)
OSS_VORTEX = 15428
OSS_CRYSTAL = 180619
OSS_TRIGGER = 15590
OSS_STRENGTH = 25176
OSS_WEAKNESSES = (25177, 25178, 25180, 25181, 25183)
OSS_CURSE = 25195
OSS_STOMP = 25188
OSS_WINDS = 25189
OSS_SANDSTORM = 25160
OSS_SANDSTORM2 = 10092

OSS_LUA = (
    "function trtswatch() if not trtSF then trtSF = CreateFrame('Frame') trtSF:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtSF:SetScript('OnEvent', function() local _, _, v = string.find(tostring(arg1), '^Run: ([%d%.]+)') if v then trtSV = tonumber(v) end end) end "
    "trtSV = nil return 'speed watch' end "
    "function trtspeed(tag, fast) local v = trtSV trtSV = nil if not v then return tag .. ' unread ok=no' end "
    "local ok = (fast and v > 10) or ((not fast) and v > 6 and v < 7.5) return tag .. ' ok=' .. (ok and 'yes' or 'no') .. ' run=' .. v end "
    "function trtthwatch() if not trtTF then trtTF = CreateFrame('Frame') trtTF:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtTF:SetScript('OnEvent', function() local _, _, v = string.find(tostring(arg1), '^([%d%.e%+%-]+) %- ') if v then trtTV = tonumber(v) end end) end "
    "trtTV = nil return 'threat watch' end "
    "function trtth0() local v = trtTV trtTV = nil trtTH0 = v if not v then return 'th0 unread ok=no' end "
    "return 'th0 ok=' .. ((v > 0) and 'yes' or 'no') .. ' thr=' .. v end "
    "function trtthw() local v = trtTV trtTV = nil if not v then return 'thw=none drop=yes' end "
    "return 'thw=' .. v .. ' drop=' .. (((trtTH0 and trtTH0 > 0) and v < trtTH0 * 0.05) and 'yes' or 'no') end "
    "function trtth1() local v = trtTV trtTV = nil if not v or not trtTH0 then return 'th1 unread ok=no' end "
    "return 'th1 ok=' .. ((v >= trtTH0 * 1.2) and 'yes' or 'no') .. ' thr=' .. v end "
    "return 'ossirian helpers'")

OSS_CRY = (
    "trtL = {} "
    "function trtcapg() if not trtGF then trtGF = CreateFrame('Frame') trtGF:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtGF:SetScript('OnEvent', function() local s = tostring(arg1) "
    "local _, _, g, x, y, z = string.find(s, 'Entry 180619 .-gameobject:(%d+)|h%[Ossirian Crystal X:([%-%d%.]+) Y:([%-%d%.]+) Z:([%-%d%.]+)') "
    "if g then local n = tonumber(g) local dup = false for i = 1, table.getn(trtL) do if trtL[i][1] == n then dup = true end end "
    "if not dup then table.insert(trtL, {n, tonumber(x), tonumber(y), tonumber(z)}) end end end) end trtL = {} return 'crystal watch' end "
    "function trtlist() trtL = {} SendChatMessage('.gobject near 400', 'SAY') return 'listed' end "
    "function trtsort() table.sort(trtL, function(p, q) return p[1] < q[1] end) end "
    "function trtsnap(tag) trtsort() return tag .. ' n=' .. table.getn(trtL) end "
    "function trtsave() trtB = trtL return 'before saved' end "
    "function trtused() if table.getn(trtL) < 1 then return 'used none' end trtU = trtL[1] return 'used g' .. trtU[1] end "
    "function trtgps() if not trtGP then trtGP = CreateFrame('Frame') trtGP:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtGP:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end return 'gps watch' end "
    "function trtgo() trtsort() if table.getn(trtL) < 1 then return 'crystal=none' end local c = trtL[1] "
    "SendChatMessage('.go xyz ' .. c[2] .. ' ' .. c[3] .. ' ' .. c[4] .. ' 509', 'SAY') return 'crystal=go g' .. c[1] end "
    "function trtdiff(tag) trtsort() if not trtU or not trtB then return tag .. ' new=unread ' end local new = 0 local d = '' "
    "for i = 1, table.getn(trtL) do local c = trtL[i] local seen = false "
    "for j = 1, table.getn(trtB) do if trtB[j][1] == c[1] then seen = true end end "
    "if not seen then new = new + 1 local dr = -1 "
    "if table.getn(trtB) >= 2 then dr = math.floor(math.sqrt((c[2] - trtB[2][2]) ^ 2 + (c[3] - trtB[2][3]) ^ 2)) end "
    "local du = math.floor(math.sqrt((c[2] - trtU[2]) ^ 2 + (c[3] - trtU[3]) ^ 2)) "
    "d = d .. ' g' .. c[1] .. ' du=' .. du .. ' dr=' .. dr .. ' dnear=' .. (((du < 10) or (dr >= 0 and dr < 10)) and 'yes' or 'no') .. ' ' end end "
    "return tag .. ' new=' .. new .. ' ' .. d end "
    # uses 2-5: the state seeded from use 1, the next unused crystal picked, and the per-use read (the old card's r2-r5 rule, plus the
    # history: the new crystal is also not at the previous use's used or remaining spot, `in:676-766` keeps those four out)
    "function trtcopy() trtOLD = {} for i = 1, table.getn(trtL) do trtOLD[i] = trtL[i] end end "
    "function trtdd(p, q) if not p or not q then return 999 end return math.sqrt((p[2] - q[2]) ^ 2 + (p[3] - q[3]) ^ 2) end "
    "function trtseed() if not trtU or not trtB then return 'seed unread' end trtUS = {} trtUS[trtU[1]] = true local rem = nil "
    "for i = 1, table.getn(trtB) do if trtB[i][1] ~= trtU[1] and not rem then rem = trtB[i] end end "
    "trtHS = {{trtU, rem}} trtcopy() return 'seeded n=' .. table.getn(trtOLD) end "
    "function trtnext(tag) if not trtUS then return tag .. ' go unseeded' end trtsort() local c, st = nil, nil "
    "for i = 1, table.getn(trtL) do if not trtUS[trtL[i][1]] then if not c then c = trtL[i] elseif not st then st = trtL[i] end end end "
    "if not c then return tag .. ' go none' end trtUS[c[1]] = true trtCUR = c table.insert(trtHS, {c, st}) trtcopy() "
    "TargetUnit('player') SendChatMessage('.unaura 25189', 'SAY') "
    "SendChatMessage('.go xyz ' .. c[2] .. ' ' .. c[3] .. ' ' .. (c[4] + 1) .. ' 509', 'SAY') return tag .. ' go g' .. c[1] end "
    "function trtagain() if not trtCUR then return 'again none' end local c = trtCUR "
    "SendChatMessage('.unaura 25189', 'SAY') "
    "SendChatMessage('.go xyz ' .. c[2] .. ' ' .. c[3] .. ' ' .. (c[4] + 1) .. ' 509', 'SAY') return 'again g' .. c[1] end "
    "function trtreach(tag) if not trtCUR then return tag .. ' reach=no' end trtGX = nil TargetUnit('player') "
    "SendChatMessage('.gps', 'SAY') return tag .. ' gps asked' end "
    "function trtreach2(tag) if not (trtCUR and trtGX) then return tag .. ' reach=no' end "
    "local d = math.sqrt((trtGX - trtCUR[2]) ^ 2 + (trtGY - trtCUR[3]) ^ 2) "
    "return tag .. ' reach=' .. ((d <= 4) and 'yes' or 'no') .. ' d=' .. math.floor(d) end "
    "function trtchk2(tag) trtsort() local n, nw, new = 0, 0, nil "
    "for i = 1, table.getn(trtL) do local c = trtL[i] if not trtUS[c[1]] then n = n + 1 local old = false "
    "for j = 1, table.getn(trtOLD) do if trtOLD[j][1] == c[1] then old = true end end if not old then nw = nw + 1 new = c end end end "
    "local k = table.getn(trtHS) local cur, prev = trtHS[k], trtHS[k - 1] local near, hist = false, false local du, dr = -1, -1 "
    "if new and cur[2] then du = math.floor(trtdd(new, cur[1])) dr = math.floor(trtdd(new, cur[2])) "
    "near = (du < 10) or (dr < 10) end "
    "if new and prev then hist = (trtdd(new, prev[1]) < 10) or (trtdd(new, prev[2]) < 10) end "
    "return tag .. ' unused=' .. n .. ' new=' .. nw .. ' du=' .. du .. ' dr=' .. dr .. ' dnear=' .. (near and 'yes' or 'no') "
    ".. ' hist=' .. (hist and 'yes' or 'no') end "
    "return 'crystal helpers'")


def oss_aura_read(mk, why):
    """A GM `.list auras` read on the selected unit (the caller picks the boss first): its reply is the mark's window."""
    return [mark(mk), say(".list auras", "FALLBACK, a GM read: %s" % why), w(1.5)]


def oss_aura_premise(mk):
    return E("Target unit has ", "chat", after=mk, within=3, mn=1, premise=True,
             quote="the `.list auras` read on Ossirian answered (`Target unit has N auras:`); otherwise his aura clauses cannot be judged")


def oss_pre_pull(setup, tag, quote):
    """Before the pull: the run speed at 1.0 and no crystal 180619 stands (I3)."""
    setup.actions = setup.actions[:-1] + [
        lua(OSS_LUA, "the card's Ossirian helpers: the run-speed read"), lua("return trtswatch()", "the `.speedinfo` Run "
            "lines are captured for O6"), w(0.5),
        mark("sp" + tag), pick(OSS, every=0.5, mx=20), w(0.5),
        say(".unit speedinfo", "FALLBACK, a GM read: his run speed before the pull (O6)"), w(1.5),
        lua("return trtspeed('slow', false)", "O6: the run speed read off the reply"), w(0.5), mark("spe" + tag),
        mark("g" + tag), say(".gobject near 400", "FALLBACK, a GM read: the crystals 180619 before the pull (I3)"), w(2.5),
        mark("ge" + tag), w(3), setup.actions[-1]]
    setup.checks = setup.checks + [
        E("Speed info for ", "chat", after="sp" + tag, before="spe" + tag, mn=1, premise=True,
          quote="the `.speedinfo` reply came (its Run line is the O6 read)"),
        E("slow ok=yes", "lua", after="sp" + tag, within=6, mn=1,
          quote="O6 (`bo:95-133`; the C++ Reset's SetSpeedRate 1.0 and baseMoveSpeed MOVE_RUN 7.0, Unit.cpp:72): before the pull the run "
                "speed is 1.0, the client's Run value 7 (`.npc info` prints no speed, `.speedinfo` does)"),
        E("Found near gameobjects", "chat", after="g" + tag, before="ge" + tag, mn=1, premise=True,
          quote="the `.gobject near` read answered"),
        F("Entry %d" % OSS_CRYSTAL, "chat", after="g" + tag, before="ge" + tag,
          quote=quote)]


def card_ossirian():
    setup = solo_setup("Setup: a new instance at Ossirian, the world proof (W2)", OSS_G, OSS,
                       extra_chk=[entry_check(OSS_E, after="ub")])
    oss_pre_pull(setup, "0", "I3 (`in:261-282`): the crystals 180619 are hidden at create; the branch that respawns guid 399461 compares the "
                             "full 64-bit guid with a low one and is dead (docs/audit-20e/g8.md L2), and the base world has no 180619 "
                             "gameobject row, so nothing stands before the pull on either world")
    tl = TL("trtA", "o", anchor=(att(OSS_E), "wire", "pw"))
    a = pull_boss(OSS_E, OSS, OSS_G, swing=True) + [
         lua(OSS_LUA, "the card's Ossirian helpers: the run-speed and threat reads"), w(0.5),
         lua("return trtthwatch()", "the `.list threat` replies are captured for O8"), w(0.2),
         lua("return trtswatch()", "the `.speedinfo` Run lines are captured for O6"), w(0.2),
         mark("n0"), say(".npc near 400", "FALLBACK, a GM read: the two Sand Vortices 15428 (O4)"), w(2.5), mark("n0e"),
         mark("g1"), say(".gobject near 400", "FALLBACK, a GM read: the first two crystals 180619 (O4)"), w(2.5), mark("g1e"),
         mark("st"), pick(OSS, every=0.5, mx=16), w(0.5)] + oss_aura_read("sa", "his Strength of Ossirian 25176 at the aggro (O4/O13)") + [
         mark("ste")]
    acts, o6 = slot_read(OSS_SLOT, "o6", 1, "O4 (`bo:178-212`): his aggro sets instance slot 6 IN_PROGRESS (`.debug instancedata 6` = 1)")
    a += acts
    tl.do(12, [mark("sp"), pick(OSS, every=0.5, mx=16), w(0.5), say(".unit speedinfo", "FALLBACK, a GM read: his run speed at a+12 (O6)"),
               w(1.5), lua("return trtspeed('fast', true)", "O6: the ramp's end read off the reply"), w(0.5), mark("spe")])
    tl.do(14, [pick(OSS, every=0.5, mx=16), w(0.5), mark("th0"),
               say(".list threat", "FALLBACK, a GM read: One's threat before the first Enveloping Winds (O8)"), w(2),
               lua("return trtth0()", "the threat value off the reply, captured in Lua")])
    tl.do(33, [pick(OSS, every=0.5, mx=16), w(0.5), mark("th1"),
               say(".list threat", "FALLBACK, a GM read: One's threat after the first Winds' stun (O8)"), w(2),
               lua("return trtth1()", "the restored threat, compared with the pre-Winds value")])
    tl.do(51, [pick(OSS, every=0.5, mx=16), w(0.5), mark("st2")] +
              oss_aura_read("sa2", "his Strength of Ossirian 25176 at a+51 (O13)") + [mark("st2e")])
    tl.do(64, [])
    c = [prem_att(OSS_E),
         E(att(OSS_E), "wire", after="pw", within=30, mn=1,
           quote="O3 (`bo:164-176` / 509072): he takes a player into combat on sight and attacks him (the 45 yd radius is not measured: "
                 "One is hopped onto the boss; the feign-death exclusion is D7 and not claimed)"),
         E("Sands of the desert rise", "chat", after="pw", within=5, mn=1, mx=1,
           quote="O4 (`bo:178-212`): his aggro yell -1509025, the script text `Sands of the desert rise and block out the sun!` (base script_texts)"),
         E("Found near gameobjects", "chat", after="n0", before="n0e", mn=1, premise=True,
           quote="the `.npc near` read answered"),
         E("entry %d" % OSS_VORTEX, "chat", after="n0", within=4, mn=2, mx=2,
           quote="O4 (`bo:183-207`): two Sand Vortices 15428 at the fixed points -9444 1857 and -9352 2012"),
         E("Found near gameobjects", "chat", after="g1", before="g1e", mn=1, premise=True,
           quote="the `.gobject near` read answered"),
         E("Entry %d" % OSS_CRYSTAL, "chat", after="g1", within=4, mn=2, mx=2,
           quote="O4 (`bo:207-212`, `in:676-766`): his aggro spawns the first two crystals 180619 (the instance keeps two active)"),
         o6,
         oss_aura_premise("sa"),
         E("id: 25176 ", "chat", after="sa", within=3, mn=1,
           quote="O4 (`bo:178-212`, `bo:95-133`): Strength of Ossirian 25176 is on him from the reset and the aggro (`.list auras` on him as "
                 "a GM names its id)"),
         E("Speed info for ", "chat", after="sp", within=4, mn=1, premise=True, quote="the `.speedinfo` reply came at a+12"),
         E("fast ok=yes", "lua", after="sp", within=6, mn=1,
           quote="O6 (`bo:237-302`): the run speed ramps 1.0 -> 2.0 over 10 s; at a+12 the client's Run value is about 14 (2.0 x 7; the "
                 "C++'s last step leaves a small residue, so the read is the threshold, not 14.0)"),
         W(tl, starts(OSS_CURSE, OSS_E), 28, 34,
           "O5 (`bo:237-302`): Curse of Tongues 25195 at his victim, his 30 s timer, once in a+28..a+34", mn=1, mx=1),
         W(tl, starts(OSS_CURSE, OSS_E), 48, 62,
           "O5 (`bo:237-302`): then every 20-30 s, the second in a+48..a+62", mn=1, mx=1),
         W(tl, starts(OSS_STOMP, OSS_E), 23, 28,
           "O7 (`bo:237-302`): War Stomp 25188 at his 25 s timer, once in a+23..a+28", mn=1, mx=1),
         W(tl, starts(OSS_STOMP, OSS_E), 52, 58,
           "O7 (`bo:237-302`): then every 30 s, the second in a+52..a+58", mn=1, mx=1),
         W(tl, "spell %d by %d hit on player" % (OSS_WINDS, OSS_E), 18, 23,
           "O8 (`bo:237-302`): Enveloping Winds 25189 hits his victim One at his 20 s timer, once in a+18..a+23", mn=1, mx=1),
         W(tl, "spell %d by %d hit on player" % (OSS_WINDS, OSS_E), 38, 43,
           "O8 (`bo:237-302`): then every 20 s, the second hit in a+38..a+43", mn=1, mx=1),
         W(tl, "aura+ player %d" % OSS_WINDS, 18, 43,
           "O8 (`bo:237-302`): the aura lands on One at least once over the two casts (a melee hit of his in the apply moment, 0.27 to 0.34 s "
           "after the hit, breaks it before the wire sees it: one cast in thirty; both casts lost would be a real absence)", mn=1, mx=2),
         E("th0 ok=yes", "lua", after="th0", within=6, mn=1, premise=True,
           quote="O8 premise: One is on his threat list before the first Winds; otherwise the restore cannot be judged"),
         E("th1 ok=yes", "lua", after="th1", within=6, mn=1,
           quote="O8 (`bo:135-143, 237-302`): the Winds' -100 % is put back once the aura is gone: at a+33 his threat on One is at least "
                 "1.2x the pre-Winds value (the restored value is the pre-Winds threat plus the swings after it, about 1.4x to 2.5x in the runs, a miss streak included) (without the restore it would be under 1x: 0 at the Winds plus nine seconds of swings). The 0 "
                 "inside the stun cannot be read solo: the aura breaks on his next melee hit within 2 s."),
         oss_aura_premise("sa2"),
         E("id: 25176 ", "chat", after="sa2", within=3, mn=1,
           quote="O13: no crystal is used in this card, so no weakness strips Strength and the 45 s recast branch is never entered: the aura "
                 "still stands at a+51 (`.list auras` on him; O10's off/back after a weakness is aq20-ossirian-crystals')"),
         F("aura- %d %d" % (OSS_E, OSS_STRENGTH), "wire", after="st", before="st2e",
           quote="O13: Strength is not removed at all in a no-weakness fight (the C++ recasts it only after a weakness, `bo:145-162`)"),
         F("aura+ %d %d" % (OSS_E, OSS_WEAKNESSES[0]), "wire", after="st", before="st2e",
           any_=["aura+ %d %d" % (OSS_E, i) for i in OSS_WEAKNESSES[1:]],
           quote="no crystal is used in this card: no weakness aura is applied to him (O9 is aq20-ossirian-crystals')"),
         E("seen %d hp" % OSS_VORTEX, "wire", after="a", within=10, mn=2, premise=True,
           quote="O16 premise: both Sand Vortices 15428 enter the instance's view after the aggro; otherwise their auras cannot be judged"),
         E("auras: %d" % OSS_SANDSTORM, "wire", after="a", within=10, mn=2, any_=["aura+ %d %d" % (OSS_VORTEX, OSS_SANDSTORM)],
           quote="O16 (`ruins_of_ahnqiraj_guardian_tornado.cpp:173-243` / 5090011): a Sand Vortex has Sand Storm 25160 on it from its birth "
                 "(the C++ constructor casts it; the rows' 5090011), so the wire's first sight of each of the two carries `auras: 25160`"),
         E("aura+ %d %d" % (OSS_VORTEX, OSS_SANDSTORM2), "wire", after="a", within=6, mn=1, mx=2,
           quote="O16 (`ruins_of_ahnqiraj_guardian_tornado.cpp:173-243`, `...:195-204` / 1542810): one second after the spawn the same vortex "
                 "casts 10092, a diff the wire sees")]
    a += tl.acts() + stop_melee()
    st_fight = Step("Fight", "One pulls Ossirian as a player: the aggro yell, two Sand Vortices and their storms, the first crystals, "
                     "the speed ramp, Curse of Tongues, War Stomp, Enveloping Winds with the threat restored after it, Strength through a+51",
                     a, c)
    # O2: the wipe. The bots are absent (One alone); he dies, the boss evades and resets.
    a = die_acts("gd", "wp") + [
        wait_for("wire", "attack stop by %d" % OSS_E, 25, after="gd", mk="ev",
                 c="the wipe: with One dead he evades (the wire's attack stop; counted from the god-off, since the boss's melee may kill One before the `.die` mark)"), w(2)]
    acts, w0 = slot_read(OSS_SLOT, "w0", 2,
                         "O2 (`bo:95-133` / 1533903): the reset sets slot 6 FAIL (2) (`.debug instancedata 6` = 2)")
    a += acts
    a += [mark("n1"), say(".npc near 400", "FALLBACK, a GM read: no Sand Vortex after the reset (O2)"), w(2.5), mark("n1e")]
    a += [mark("g2"), say(".gobject near 400", "FALLBACK, a GM read: no crystal after the reset (O2)"), w(2.5), mark("g2e")]
    a += [w(6), SELF, w(0.5), say(".gm on", "FALLBACK: GM before the raise: One's corpse lies inside the 45 yd aggro"), w(0.5),
          mark("rv"), say(".revive", "FALLBACK: One is raised"), w(1.5), say(".god on", "One cannot die again"), w(1)]
    a += [mark("sp2"), pick(OSS, every=0.5, mx=16), w(0.5), lua("return trtswatch()", "the run-speed capture is armed again after the "
          "revive"), w(0.2), say(".unit speedinfo", "FALLBACK, a GM read: his run speed after the reset (O2)"), w(1.5),
          lua("return trtspeed('back', false)", "O2: the reset speed read off the reply"), w(0.5), mark("sp2e")]
    a += [mark("st3"), pick(OSS, every=0.5, mx=16), w(0.5)] + oss_aura_read("sa3", "his Strength of Ossirian 25176 after the reset (O2)") + [
          mark("st3e"), w(6)]
    c = [god_check("gd")] + die_checks("gd", OSS_E, OSS, "w0") + [
         w0,
         E("Found near gameobjects", "chat", after="n1", before="n1e", mn=1, premise=True,
           quote="the `.npc near` read answered"),
         F("entry %d" % OSS_VORTEX, "chat", after="n1", before="n1e",
           quote="O2 (`bo:95-133`): the reset removes the Sand Vortices (`.npc near` shows none)"),
         E("Found near gameobjects", "chat", after="g2", before="g2e", mn=1, premise=True,
           quote="the `.gobject near` read answered"),
         F("Entry %d" % OSS_CRYSTAL, "chat", after="g2", before="g2e",
           quote="O2 (`bo:95-133`, `in:341-433`): the FAIL removes the crystals; no 180619 stands after the wipe"),
         E("Speed info for ", "chat", after="sp2", before="sp2e", mn=1, premise=True, quote="the `.speedinfo` reply came"),
         E("back ok=yes", "lua", after="sp2", within=8, mn=1,
           quote="O2 (`bo:95-133`): Reset sets the run speed back to 1.0 (the client's Run value 7)"),
         F(att(OSS_E), "wire", after="rv", before="st3e", premise=True,
           quote="no re-pull after the revive: One is raised as a GM, out of the boss's sight, so the wipe's reset reads are not a second pull"),
         oss_aura_premise("sa3"),
         E("spell %d by %d Evade" % (OSS_STRENGTH, OSS_E), "wire", after="gd", within=30, mn=1,
           quote="O2: Reset recasts Strength, but the cast is refused while he evades (both worlds the same)"),
         F("id: 25176 ", "chat", after="sa3", before="st3e",
           quote="O2: so he stands with no Strength until the next aggro")]
    st_wipe = Step("Wipe", "One dies: Ossirian evades and resets -- slot 6 FAIL, no vortex, no crystal, speed 1.0, Strength refused at the "
                   "reset; One is raised",
                   a, c)
    # O15: the second pull, then his death with the vortices of that pull alive. Its marks are its own (`pw2`, `a2`, `trtB`): the
    # first pull's `pw`, `a` and `trtA` must keep their stamps for the Fight step's windows.
    a = hop_to(OSS_G, "One beside the boss again, where he stands after the reset", wait=1) + [
        mark("pw2"), say(".gm off", "One is a player beside the boss"), w(1), say(".gm visible on"), w(0.5),
        wait_for("wire", att(OSS_E), 30, after="pw2", mk="a2", c="his sight takes the player; the mark is his attack start"),
        stamp("trtB"), pick(OSS, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]
    a += [w(1.5), mark("n2"), say(".npc near 400", "FALLBACK, a GM read: the two vortices of the second pull (O15's premise)"),
          w(2.5), mark("n2e")]
    a += stop_melee() + [gm_kill(OSS, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"), w(2)]
    acts, d0 = slot_read(OSS_SLOT, "d0", 3,
                         "O15 (`bo:214-229`, `in:341-433` / 1533904): his death sets slot 6 DONE (3) (`.debug instancedata 6` = 3)")
    a += acts
    a += [mark("n3"), say(".npc near 400", "FALLBACK, a GM read: the vortices after his death (O15)"), w(2.5), mark("n3e")]
    a += [mark("g3"), say(".gobject near 400", "FALLBACK, a GM read: the crystals after his death (O15)"), w(2.5), mark("g3e")]
    a += [w(4)]
    c = [prem_att(OSS_E, mk_after="pw2", within=30),
         E("Found near gameobjects", "chat", after="n2", before="n2e", mn=1, premise=True,
           quote="the `.npc near` read answered before the kill"),
         E("entry %d" % OSS_VORTEX, "chat", after="n2", within=4, mn=2, mx=2, premise=True,
           quote="O15 premise: the second pull's two vortices are alive before the kill; otherwise their despawn cannot be judged"),
         E("hp- %d 0/" % OSS_E, "wire", after="dd", within=10, mn=1,
           quote="O15 (`bo:214-229`): he died (the raid's damage, `.damage`)"),
         E("I...have...failed.", "chat", after="dd", within=6, mn=1, mx=1,
           quote="O15 (`bo:214-229`): his death yell -1509027, the script text `I...have...failed.` (base script_texts)"),
         d0,
         E("Found near gameobjects", "chat", after="n3", before="n3e", mn=1, premise=True,
           quote="the `.npc near` read answered after the kill"),
         E("gone %d" % OSS_VORTEX, "wire", after="n2e", before="n3e", mn=2, mx=2,
           quote="O15 (`bo:214-229`): his death despawns the two Sand Vortices (the wire's `gone` line); the despawn takes them out of "
                 "the map, so the `.npc near` read lists none (the forbid below)"),
         F("entry %d" % OSS_VORTEX, "chat", after="n3", before="n3e",
           quote="O15: the despawn leaves the map at once, so the `.npc near` read after his death lists no vortex"),
         F("seen %d" % OSS_VORTEX, "wire", after="dd", before="n3e",
           quote="O15: no vortex comes back after his death"),
         E("Found near gameobjects", "chat", after="g3", before="g3e", mn=1, premise=True,
           quote="the `.gobject near` read answered after the kill"),
         F("Entry %d" % OSS_CRYSTAL, "chat", after="g3", before="g3e",
           quote="O15 (`bo:214-229`, `in:341-433`): the DONE removes the crystals; no 180619 stands after his death")]
    st_death = Step("Death", "One pulls him again and kills him with the pull's vortices alive: the death yell, slot 6 done, no vortex "
                    "and no crystal left", a, c)
    add("aq20-ossirian", "Ossirian",
        "Ruins of Ahn'Qiraj: Ossirian -- the aggro, the vortices and their storms, the speed ramp, Curse of Tongues, War Stomp, "
        "Enveloping Winds, the wipe's reset, his death (O2-O8, O13, O15, O16)",
        finish(setup, [st_fight, st_wipe, st_death]), 600,
        ["Measures W2, O2-O8, O13, O15, O16: aggro on sight (the 45 yd radius is not measured) with yell -1509025 (O3/O4), Strength 25176 "
         "(O4), two Sand Vortices 15428 at their fixed points with Sand Storm 25160 and 10092 (O4/O16), the first two crystals 180619 (O4), "
         "slot 6 in progress (O4); the run ramp's ends (1.0 before the pull, 2.0 at a+12, O6); Curse of Tongues 25195 at 30 s then 20-30 s "
         "(O5); War Stomp 25188 at 25 s then 30 s (O7); Enveloping Winds 25189 at 20 s then 20 s, its threat put back after the aura "
         "goes (the drop inside the stun is not measurable solo, O8); the wipe's reset (slot 6 FAIL, no vortex, no crystal, speed 1.0, "
         "Strength refused at the reset, O2); his death with the pull's vortices alive (yell -1509027, slot 6 done, no vortex, no crystal, O15).",
         "The Setup kills nothing and uses no crystal: the first read is before the pull (no 180619 stands; the C++ branch that would "
         "respawn guid 399461 is dead, docs/audit-20e/g8.md L2, so I3's exception cannot be seen). No weakness is ever applied, so "
         "Strength is never removed and O13 is read as its persistence through a+51; O10's Strength off and back after a weakness is "
         "aq20-ossirian-crystals'.",
         "Premises, never red for a missing setup: the W2 AI read, the boss on the world, the `.npc near`/`.gobject near`/`.speedinfo` "
         "replies, slot 6 = 1 at the pull, the vortices and crystals counts, One on the threat list before the first Winds, his death in "
         "the wipe, the second pull's attack start and its two vortices. One is a player for both pulls; the GM is used only for the "
         "hops, the reads and the kills (`.damage` works with GM mode off, as in the other cards).",
         "Partly measured: O6 reads the ramp's two ends only (the eleven intermediate rates are not read); O16 reads the two auras at the "
         "spawn, not the 55 yd wander, the zone or the melee; O2's fine weather is O17, no client read; O3 is read on sight only (One is "
         "hopped onto the boss, so its 45 yd radius is not measured), and its feign-death exclusion is SHEET D7, not covered by the rows "
         "and not claimed.",
         "The wipe: One's god mode is off (`.god off`, its reply read), he dies by `.die` or the boss's melee, and the boss evades and "
         "resets; the card raises One and puts GM and god back. The second pull then kills him with that pull's vortices alive, so O15's "
         "despawn is not vacuous.",
         "The Setup kills nothing: the trash around Ossirian's arena is left standing (Anubisath Guardian 1178588 at -9352 2011 85.6, on "
         "vortex 2's spawn point, does not reach the platform fight) and the party is one player with god mode."],
        god_off=GOD_OFF,
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at Ossirian, the W2 read of "
                     "the AI class) and kills nothing; the pre-pull reads are the speed at 1.0 and the create state of the crystals")


def card_ossirian_crystals():
    setup = solo_setup("Setup: a new instance at Ossirian, the world proof (W2)", OSS_G, OSS,
                       extra_chk=[entry_check(OSS_E, after="ub")])
    oss_pre_pull(setup, "0", "I3 (`in:261-282`): the crystals 180619 are hidden at create; the respawn branch for guid 399461 is dead "
                             "(docs/audit-20e/g8.md L2), and the base world has no 180619 gameobject row, so nothing stands before the "
                             "pull on either world")
    # two Anubisath Guardians stand by the crystal spots: killed while One is still GM (a guardian on One breaks the click and the reads)
    setup.actions = setup.actions[:-1] + (
        hop_to(1178588, "onto Anubisath Guardian 1178588, 31 yd from crystal spot 2", wait=4) + [
            gm_kill("Anubisath Guardian",
                    c="FALLBACK: Anubisath Guardian 1178588 killed by one GM hit (the trash's damage; a guardian on One breaks the click)")]
        + hop_to(1178592, "onto Anubisath Guardian 1178592, 14 yd from crystal spot 10", wait=4) + [
            gm_kill("Anubisath Guardian",
                    c="FALLBACK: Anubisath Guardian 1178592 killed by one GM hit (the trash's damage; a guardian on One breaks the reads)")]
    ) + [setup.actions[-1]]
    a = pull_boss(OSS_E, OSS, OSS_G)
    a += [lua(OSS_CRY, "the card's crystal helpers: the `.gobject near` capture, the hop to a crystal, the old/new diff"), w(0.5),
          lua("return trtcapg()", "the crystal list capture is armed"), w(0.5),
          lua("return trtgps()", "the `.gps` watch is armed: the system reply is parsed in Lua"), w(0.5)]
    a += [mark("c0"), lua("return trtlist()", "O11: the crystals after the pull, listed"), w(2.5), mark("c0e"),
          lua("return trtsnap('before')", "the before count"), w(0.3), lua("return trtsave()", "the before list kept"), w(0.3),
          lua("return trtused()", "the used crystal is the first of the before list (the lowest guid, which the click picks too)"), w(0.3),
          ] + stop_melee() + [
          lua("return trtgo()", "FALLBACK: One hops to the used crystal's spot (`.go xyz`, the GO needs him within reach)"), w(3),
          until("if UnitName('target') ~= 'Ossirian the Unscarred' then TargetByName('Ossirian the Unscarred', true) end "
                "return CheckInteractDistance('target', 4) ~= nil", every=1, mx=90,
                c="the boss chases One to the crystal and is within 30 yd (CheckInteractDistance 4): the weakness's area is small and only "
                  "reaches him then"),
          lua("return trtgo()", "FALLBACK: back on the crystal's spot after the chase (a War Stomp may have knocked One off it)"), w(2),
          until("if UnitName('target') ~= 'Ossirian the Unscarred' then TargetByName('Ossirian the Unscarred', true) end "
                "return CheckInteractDistance('target', 3) ~= nil", every=1, mx=30,
                c="the boss is within 10 yd of the crystal before the use (a second attempt after the first stun or a knockback)"),
          mark("nr"), lua("return 'near=' .. ((UnitName('target') == 'Ossirian the Unscarred' and CheckInteractDistance('target', 3)) "
                          "and 'yes' or 'no')", "the boss within 10 yd of the crystal before the use"), w(0.5)]
    a += oss_aura_read("sb", "his auras before the crystal's use (O10's premise: Strength still stands)") + [
          lua("return trtgo()", "FALLBACK: back on the crystal's spot right before the use (a War Stomp may have knocked One off it)"),
          w(0.5), lua("trtGX = nil TargetUnit('player') return 'self'",
                      "One is selected: the `.gps` reads the selection"), w(0.3),
          mark("rc"), say(".gps", "FALLBACK, a GM read: One's own place at the crystal"),
          until("return trtGX ~= nil", every=0.25, mx=12, c="One's own `.gps` reply, up to 3 s"),
          lua("if not (trtU and trtGX) then return 'reach=no' end local d = math.sqrt((trtGX - trtU[2]) ^ 2 + (trtGY - trtU[3]) ^ 2) "
              "return 'reach=' .. ((d <= 4) and 'yes' or 'no') .. ' d=' .. math.floor(d)",
              "O9: One's distance to the captured crystal before the click (the use needs 4 yd)"),
          w(0.5), mark("cb"), A({"click": {"object_entry": OSS_CRYSTAL}}, "O9: One uses the crystal (a player's GO click at his reach)"),
          stamp("trtC"), w(1.5)]
    a += [mark("n0"), say(".npc near 400", "FALLBACK, a GM read: the Crystal Trigger 15590 at the used crystal (O9)"), w(2.5), mark("n0e")]
    a += [wait_for("wire", "by %d hit on %d" % (OSS_TRIGGER, OSS_E), 12, after="cb", mk="wk",
                   c="the trigger's weakness lands (it casts 5 s after the click)"),
          stamp("trtW"), w(0.5)]
    a += [mark("w0"), pick(OSS, every=0.5, mx=16), w(0.5)] + oss_aura_read(
          "wa", "his auras while the weakness is on him (O10: Strength off)") + [mark("w0e")]
    a += [lua("return trtlist()", "O11: the crystals after the use, listed again"), w(2.5),
          lua("return trtdiff('after')", "O11: the new crystals against the before list, with their distances to the used and remaining ones"),
          w(0.5)]
    a += [hold_until("trtW", 5), mark("n1"), say(".npc near 400", "FALLBACK, a GM read: the trigger after its 8 s (O9)"), w(2.5),
          mark("n1e")]
    a += [hold_until("trtW", 47), mark("w1"), pick(OSS, every=0.5, mx=16), w(0.5)] + oss_aura_read(
          "wa2", "his auras at the 45 s recast (O10: Strength back)") + [mark("w1e"), w(6)]
    c = [prem_att(OSS_E),
         E("Found near gameobjects", "chat", after="c0", before="c0e", mn=1, premise=True,
           quote="the `.gobject near` read answered"),
         E("Entry %d" % OSS_CRYSTAL, "chat", after="c0", within=4, mn=2, mx=2,
           quote="O4/O11 (`bo:178-212`, `in:676-766`): the first pull spawns two crystals 180619 (two active)"),
         E("before n=2", "lua", after="c0", within=6, mn=1, premise=True,
           quote="the captured list holds the two crystals the click can pick; otherwise the diff cannot be judged"),
         E("crystal=go ", "lua", after="c0", within=8, mn=1, premise=True,
           quote="One went to a crystal (the `.gobject near` capture gave its spot); otherwise the GO use is out of reach"),
         E("near=yes", "lua", after="nr", before="cb", mn=1, premise=True,
           quote="the boss is within 10 yd of the crystal before the use (CheckInteractDistance 3): the weakness's area is small (radius index "
                 "10; the spell script target is only 15339); otherwise O9's aura cannot be judged"),
         oss_aura_premise("sb"),
         E("id: 25176 ", "chat", after="sb", within=3, mn=1, premise=True,
           quote="O10 premise: Strength of Ossirian 25176 is on him before the crystal's use (`.list auras` on him); otherwise its removal "
                 "cannot be judged"),
         E("reach=yes", "lua", after="rc", before="cb", mn=1, premise=True,
           quote="O9: One stands within 4 yd of the captured crystal at the click (`.gps` against the captured x, y); a War Stomp's "
                 "20 yd knockback (25188) can push him off, and the use is then dropped silently (SpellHandler.cpp:314-315), so the GO "
                 "clause cannot be judged"),
         E("Found near gameobjects", "chat", after="n0", before="n0e", mn=1, premise=True,
           quote="the `.npc near` read answered"),
         E("entry %d" % OSS_TRIGGER, "chat", after="n0", within=4, mn=1,
           quote="O9 (`bo:310-357`): the use summons the Crystal Trigger 15590 (8 s) at the crystal"),
         E("aura+ %d %d" % (OSS_E, OSS_WEAKNESSES[0]), "wire", after="cb", within=12, mn=1,
           any_=["aura+ %d %d" % (OSS_E, i) for i in OSS_WEAKNESSES[1:]],
           quote="O9: the weakness aura reaches him (the wire's `aura+ 15339 <weakness>`)"),
         oss_aura_premise("wa"),
         F("id: 25176 ", "chat", after="wa", before="w0e",
           quote="O10 (`bo:145-162`): a weakness removes Strength of Ossirian 25176 (`.list auras` on him names no 25176)"),
         E("aura- %d %d" % (OSS_E, OSS_STRENGTH), "wire", after="cb", within=12, mn=1,
           quote="O10 (`bo:145-162`): Strength is removed when the weakness lands"),
         E("after new=1 ", "lua", after="cb", within=12, mn=1,
           quote="O11 (`in:676-766`): the used crystal leaves the active pair, so exactly one new crystal spawns (the pair stays two)"),
         F("dnear=yes", "lua", after="cb", within=12,
           quote="O11: the new crystal is not at the used crystal's spot nor at the remaining crystal's spot (the history holds both): "
                 "each is 10 yd or more away (the spawn points stand 57 yd or more apart)"),
         E("Found near gameobjects", "chat", after="n1", before="n1e", mn=1, premise=True,
           quote="the `.npc near` read answered after the trigger's 8 s"),
         F("entry %d" % OSS_TRIGGER, "chat", after="n1", before="n1e",
           quote="O9 (`bo:310-357`): the trigger lives 8 s (TEMPSUMMON_TIMED_DESPAWN 8000) and is gone at cb+10"),
         oss_aura_premise("wa2"),
         E("id: 25176 ", "chat", after="wa2", within=3, mn=1,
           quote="O10 (`bo:145-162, 237-302`): the weakness timer is 45 s and Strength is recast then; at wk+47 (about cb+52) it is back "
                 "(`.list auras` on him)"),
         F("aura+ %d %d" % (OSS_E, OSS_STRENGTH), "wire", after="wk", within=43,
           quote="O10: no early recast. Strength is not applied again in wk..wk+43: the C++'s 45 s timer, the rows' 45 s weakness aura then "
                 "the 1 s check (`bo:145-162`, 1533914)"),
         E("aura+ %d %d" % (OSS_E, OSS_STRENGTH), "wire", after="wk", within=50, mn=1,
           quote="O10 (`bo:145-162, 237-302` / 1533914): Strength is applied again in wk+43..wk+50, about wk+45 (the C++ does not wait for "
                 "the weakness's end)")]
    st_use = Step("Crystal", "One pulls Ossirian and uses a crystal as a player: the trigger 15590 stands 8 s and casts a weakness, "
                   "Strength goes and comes back at 45 s, one new crystal stands", a, c)
    # Uses 2-5: the old card's r2-r5. The O9/O10 reads stay on use 1 (the weakness's 45 s timer overlaps the next use)
    a = [mark("u0"), lua("return trtseed()", "O11: the state of use 1 kept: the used spots, the listed crystals"), w(0.3)]
    c = [E("seeded n=", "lua", after="u0", within=3, mn=1, premise=True,
           quote="use 1's lists were read; otherwise the repeated uses cannot be judged")]
    for k in range(2, 6):
        tag = "u%d" % k
        a += [mark(tag), lua("return trtnext('%s')" % tag, "FALLBACK: One hops to the next unused crystal's spot (`.go xyz`; a crystal "
                                                          "once used is never gone to again; `.unaura 25189` so a stun cannot stop the click)"),
              w(3), lua("return trtagain()", "FALLBACK: back on the spot after any knockback, right before the use"), w(1),
              mark(tag + "r"), lua("return trtreach('%s')" % tag, "One is selected: the `.gps` reads the selection"), w(0.3),
              say(".gps", "FALLBACK, a GM read: One's own place at the crystal"),
              until("return trtGX ~= nil", every=0.25, mx=12, c="One's own `.gps` reply, up to 3 s"),
              lua("return trtreach2('%s')" % tag, "O11: One's distance to the crystal before the click (the use needs 4 yd)"), w(0.3),
              A({"click": {"object_entry": OSS_CRYSTAL}}, "O11: One uses the crystal (a player's GO click at his reach)"), w(6),
              lua("return trtlist()", "O11: the crystals after the use, listed"), w(2.5),
              lua("return trtchk2('%s')" % tag, "O11: the new crystal against the old list, the used, remaining and the previous "
                                              "use's spots"), w(1)]
        win = {"before": "u%d" % (k + 1)} if k < 5 else {"within": 32}
        c += [E("%s reach=yes" % tag, "lua", after=tag + "r", within=8, mn=1, premise=True,
                quote="One stands within 4 yd of the crystal at the click (`.gps` against the captured spot); a knockback can push him "
                      "off and the use is then dropped, so use %d cannot be judged" % k),
              E("%s go g" % tag, "lua", after=tag, within=5, mn=1, premise=True,
                quote="One hopped to an unused crystal (the `.gobject near` capture gave its spot); otherwise use %d cannot be judged" % k),
              E("%s unused=2 new=1 " % tag, "lua", after=tag, within=32, mn=1,
                quote="O11 (`in:676-766`), use %d: after the use exactly two unused crystals stand and exactly one is new (the used "
                      "one can stay listed, the C++ keeps it)" % k),
              F("dnear=yes", "lua", after=tag, **win,
                quote="O11, use %d: the new crystal is neither at the remaining nor at the used crystal's spot (10 yd or more from "
                      "each, as the old card read)" % k),
              F("hist=yes", "lua", after=tag, **win,
                quote="O11 (`in:676-766`), use %d: the history keeps the previous use's two spots (its used and its remaining "
                      "crystal) out too; the card reads those four and no older spot (the history is three, resized to two "
                      "before each use)" % k)]
    st_more = Step("Uses 2-5", "One uses four more crystals as a player, one by one: after each use exactly two unused crystals stand, "
                   "the new one neither at the remaining nor at the used spot nor at the previous use's two spots", a, c)
    # The clean end: One back in GM, the boss evades and the reset removes the crystals, so the next card starts on a clean instance.
    a = [mark("ev"), SELF, w(0.5), say(".gm on", "FALLBACK: One is a GM again: the boss's sight leaves him and he evades"), w(3)]
    acts, e0 = slot_read(OSS_SLOT, "e0", 2,
                         "O2 (`bo:95-133` / 1533903): the evade's reset sets slot 6 FAIL (2) (`.debug instancedata 6` = 2)")
    a += acts
    a += [mark("cg"), say(".gobject near 200", "FALLBACK, a GM read: no crystal after the reset (the clean end)"), w(2.5), mark("cge")]
    c = [e0,
         E("go- %d" % OSS_CRYSTAL, "wire", after="ev", within=25, mn=2,
           quote="O11/O2 (`bo:95-133`, `in:341-433`): the reset removes every crystal 180619 (the wire's go-; `.gobject near` lists unspawned "
                 "GOs too)"),
         E("Found near gameobjects", "chat", after="cg", before="cge", mn=1, premise=True,
           quote="the `.gobject near` read answered"),
         F("Entry %d" % OSS_CRYSTAL, "chat", after="cg", before="cge",
           quote="O2/I3 (`bo:95-133`, `in:341-433`): the reset removes the crystals 180619; none stands at the card's end")]
    st_end = Step("End", "One turns GM: Ossirian evades and resets -- slot 6 FAIL and no crystal left for the next card", a, c)
    add("aq20-ossirian-crystals", "Ossirian",
        "Ruins of Ahn'Qiraj: Ossirian's crystals -- the GO use, the trigger's weakness, Strength off and back, five uses with the new "
        "crystal each time, the create state (O9, O10, O11, I3)",
        finish(setup, [st_use, st_more, st_end]), 900,
        ["Measures W2, O9, O10, O11, I3: no crystal 180619 stands before the pull (I3's hidden-at-create; the C++ branch that would "
         "respawn guid 399461 compares a full guid with a low one and is dead, docs/audit-20e/g8.md L2, and the base world has no 180619 "
         "gameobject row); the pull spawns two; a GO click summons the Crystal Trigger 15590 for 8 s, which casts one of the five weaknesses "
         "on Ossirian (the wire's `aura+ 15339 <weakness>`) and removes Strength 25176 (O9, O10); Strength is recast at 45 s while the "
         "weakness's 45 s aura expires (O10); the used crystal leaves the active pair and exactly one new crystal spawns, not at the used or "
         "the remaining spot (O11), and the same is read for four more uses, one by one, with the new crystal also not at the previous use's "
         "two spots (O11's history); at the end One turns GM, the boss evades and the reset leaves slot 6 FAIL and no crystal.",
         "I3 as written (`one crystal before the pull`) is not what either world does: the C++ comparison is dead and no crystal stands at "
         "create, so the card reads the create state as none. O11's `two new crystals within 80 yd` is not the code: SpawnNewCrystals "
         "keeps two active and, with the other crystal still active, it spawns one (in:725-766; the rows' own comments say `the new "
         "one`). Its 80 yd is the initial search limit and it widens after 5 failed tries, and when another crystal stands the search is "
         "centred on that other one (in:697-706), so a fixed 80 yd window to the used crystal is not held; the card reads the count and "
         "the spots and records the distances.",
         "Premises, never red for a missing setup: the W2 AI read, the boss on the world, the before list of two crystals, the hop to a "
         "crystal, One's 4 yd reach at the click, the `.npc near`/`.gobject near`/`.list auras` replies, the trigger's presence at the "
         "click. The used crystal's fate is not read: the C++ keeps it, the rows delete it after 6 s (SHEET D6/O12, not carded).",
         "O9's own guards (the boss within 300 yd and fighting, no trigger within 5 yd) are not read separately: the trigger's presence "
         "and its weakness prove them for this click. O11's history is read as `in:676-766` builds it: before each use it is cut to two "
         "entries, then the used crystal's spot and the remaining crystal's spot are put in, so the new crystal is out of the spots of the "
         "current use and of the previous use (each 10 yd or more away; the eleven spawn points stand 57 yd or more apart); an older "
         "spot may legitimately come back and is not forbidden. The 5-try widening of the distance window is not read separately (the "
         "card does not read a distance window: the old card did not either). The O9/O10 reads (trigger, weakness, Strength) stay on use 1: "
         "its 45 s timer overlaps the next use. Uses 2-5 are One's GO clicks on the next unused crystal by guid, as the old card did them; "
         "a used crystal can stay listed (the C++ keeps it), so a read counts the unused ones. The card does not kill him: the End step turns One GM, so the boss evades and the reset leaves slot 6 FAIL and no crystal for the next card.",
         "Trash: Anubisath Guardian 1178588 stands 31 yd from crystal spot 2 and 1178592 stands 14 yd from spot 10 (which the widened "
         "search can pick in the first pair); both are killed in the Setup while One is still GM, one GM hit each, so a guardian on One "
         "cannot break the click or the weakness reads. Sand Vortex 2 wanders within 55 yd of -9352 2012, knocks One back and melees him.",
         "The boss chase is long: Ossirian stands at -9493.6 2030.3 105.5 and must come down off his 20 yd high platform, 112-168 yd from "
         "crystal spots 2 and 1. IsOutOfThreatArea returns false in a dungeon (Creature.cpp:2784-2786), so there is no leash; the 300 yd "
         "check in OnUse holds for every spot. The waits cover the walk.",
         "The one GO click is a player's use (One stays a player for the pull and the click; a GM click would run the same AI, "
         "GameObject.cpp:1529, and PlayerCanUse's GM shortcut is not needed). `.go xyz` is an OBSERVER command and works with GM mode "
         "off, so the hop to the crystal needs no GM mode."],
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at Ossirian, the W2 read of "
                     "the AI class); before the pull it reads the run speed at 1.0 and the create state of the crystals, and kills the two "
                     "Anubisath Guardians that stand by the crystal spots (1178588, 1178592) while the lead is still GM",
        trash_why="the Setup kills the two Anubisath Guardians 1178588 and 1178592 one by one while One is still GM: they stand 31 and 14 yd "
                  "from crystal spots 2 and 10, and a guardian on One breaks the GO click and the weakness reads; nothing else is cleared "
                  "(One is god), the card pulls Ossirian, uses one crystal, and the End step turns One GM so the boss evades and resets")


# ---------------------------------------------------------------- the Flesh Hunter (T13-T15)
FH_E = 15335
FH = "Flesh Hunter"
FH_G = 1179138  # (-9392.43 1373.75): an 18-point patrol down to z -33 in the south of the silk field; Sandstalker 1178525 is
                # 20.5 yd and Soldier 1178526 32 yd off (hostile 310, detection 20), and no trash lies within 30 yd of a loop point
FH_JOIN_G = 85897  # a stationary Silicate Feeder (faction 7, not hostile), 113.6 yd from the Flesh Hunter's spawn; the Tail
                   # Lashers 1178528/1178529 (19.7/19.9 yd, wander 10) and Drone 86288 (24.6 yd) beside it can take the waiting Two
FH_POISON = 25424
FH_CONSUME = 25371
FH_CONSUME_DMG = 25373
FH_SPLIT = 25383
FH_HP = 500000

COMPANIONS["aq20-flesh-hunter"] = ["Two"]

# The Consume's health read: a frame samples the unit's health and counts falls of 8-12 % of its maximum (a 10 % Consume tick, not a
# refill and the melee after it). The C++ subtracts a tenth of the victim's maximum on each 25373 tick (`ra:156-181`); Two's own health
# is moved by melee too (it floored him at 1 HP in round 5), so he gets a 500000 pool before the second Consume.
FH_LUA = (
    "trtDR = {} "
    "function trtarm(tag, u) trtDR[tag] = { u = u, last = UnitHealth(u) or 0, n = 0 } return 'arm ' .. tag end "
    "function trtdread(tag) local d = trtDR[tag] if not d then return tag .. ' drain absent' end "
    "return tag .. ' drain ok=' .. ((d.n >= 2) and 'yes' or 'no') .. ' n=' .. d.n end "
    "function trtdzero(tag) local d = trtDR[tag] if not d then return tag .. ' flat absent' end "
    "return tag .. ' flat ok=' .. ((d.n == 0) and 'yes' or 'no') .. ' n=' .. d.n end "
    "function trtunit2(n) for i = 1, GetNumPartyMembers() do local u = 'party' .. i if UnitName(u) == n then return u end end "
    "for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and UnitName(u) == n then return u end end return nil end "
    "if not trtDF then trtDF = CreateFrame('Frame') trtDF:SetScript('OnUpdate', function() "
    "for k, d in pairs(trtDR) do local h = UnitHealth(d.u) local m = UnitHealthMax(d.u) "
    "if h and m and m > 0 and d.last - h >= m * 0.08 and d.last - h <= m * 0.12 then d.n = d.n + 1 end if h then d.last = h end end end) end "
    "return 'drain watch'")


def card_flesh_hunter():
    setup = solo_setup("Setup: a new instance at the Flesh Hunter 1179138, the world proof (W2)", FH_G, FH,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(FH_E, after="ub")])
    # The join spot's neighbours can take the waiting Two: killed one by one while One is still GM (the crystals setup's form).
    setup.actions = setup.actions[:-1] + (
        hop_to(1178528, "onto Hive'Zara Tail Lasher 1178528, 19.7 yd from the feeder join spot", wait=4) + [
            gm_kill("Hive'Zara Tail Lasher",
                    c="FALLBACK: Hive'Zara Tail Lasher 1178528 killed by one GM hit (the trash's damage; it can take the waiting Two)")]
        + hop_to(1178529, "onto Hive'Zara Tail Lasher 1178529, 19.9 yd from the join spot", wait=4) + [
            gm_kill("Hive'Zara Tail Lasher",
                    c="FALLBACK: Hive'Zara Tail Lasher 1178529 killed by one GM hit (the trash's damage; it can take the waiting Two)")]
        + hop_to(86288, "onto Hive'Zara Drone 86288, 24.6 yd from the join spot", wait=4) + [
            gm_kill("Hive'Zara Drone",
                    c="FALLBACK: Hive'Zara Drone 86288 killed by one GM hit (the trash's damage; it can take the waiting Two)")]
    ) + [setup.actions[-1]]
    party = party_step(["Two"])
    # One joins Two at the feeder 113.6 yd from the Flesh Hunter's spawn, leaving Two there; after the first Consume ends
    # (Split) Two is summoned into the fight as the second threat holder, and the 30 s Consume goes to him.
    a = [lua(FH_LUA, "the card's Consume health watch: falls of 8-12 % of a unit's maximum are counted"), w(0.5),
         say(".go creature %d" % FH_JOIN_G,
             "FALLBACK, setup: One at the Silicate Feeder 85897, 113.6 yd from the Flesh Hunter's spawn, where Two joins out of its sight"), w(3)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at the join spot, out of the Flesh Hunter's patrol"), w(1),
          SELF, w(0.5), say(".modify hp %d" % FH_HP,
                            "FALLBACK, setup: One's health pool, so each Consume tick is a clean 10 % of his maximum"), w(1.5),
          mark("hm"), lua("return 'hpmax=' .. UnitHealthMax('player')", "One's maximum health, read back"), w(0.5)]
    # The pull without god: a god-mode player's health cannot fall, so the Consume's 10 % a tick would never show. One's
    # 500000 pool absorbs the Flesh Hunter's melee and poison through both reads.
    a += hop_to(FH_G, "One at the Flesh Hunter's live spot, where it patrols now", wait=1)
    a += [mark("pw"), say(".gm off", "One is a player beside the Flesh Hunter"), w(1),
          wait_for("wire", att(FH_E), 30, after="pw", mk="a", c="its sight takes the player; the mark is its attack start"),
          stamp("trtA"),
          SELF, w(0.5), say(".god off", "One can be drained: god mode is off through the Consume"), w(1),
          say(".gm visible on", "One stays visible"), w(0.5),
          pick(FH, every=0.5, mx=16), w(0.5), FACE, MELEE_ON]
    tl = TL("trtA", "f", anchor=(att(FH_E), "wire", "pw"))
    tl.do(3.5, [MELEE_OFF, mark("onea"), lua("return trtarm('one', 'player')")])
    tl.do(19, [lua("return trtdread('one')"), w(0.5), mark("oner"),
               lua("TargetUnit('player') if UnitIsDead('player') then SendChatMessage('.revive', 'SAY') return 'revive' end return 'alive'",
                   "FALLBACK: One is raised at once if a Consume tick killed him (a tick is 10 % of his maximum)"), w(1.5),
               SELF, w(0.5), say(".god on", "One cannot die: the first drain is read and god mode is back on"), w(0.5),
               pick(FH, every=0.5, mx=16), w(0.5),
               say(".summon Two", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
               lua("ClearTarget() TargetByName('Two', true) return 'pool pick Two'",
                   "FALLBACK: Two is selected (a GM line's target)"), w(0.7),
               lua("if UnitName('target') == 'Two' then SendChatMessage('.modify hp 500000', 'SAY') end return 'pool Two'",
                   "FALLBACK, setup: Two's health pool (only with him selected): the Flesh Hunter's melee cannot floor him in 30 s, so a "
                   "Consume tick is a clean 10 % step"), w(1),
               mark("hm2"), lua("local u = trtunit2('Two') return 'two hpmax=' .. tostring(u and UnitHealthMax(u))",
                                "Two's maximum health, read back"), w(0.5),
               pick(FH, every=0.5, mx=16), w(0.5),
               say(".bot follow Two", "the player's own bot command: Two follows One again"), w(0.5),
               say(".bot attack Two", "the player's own bot command: Two attacks One's target, the Flesh Hunter"), w(1),
               mark("nrs"), lua(NEAR % ("Two", "Two")), w(1)])
    # armed before the 30 s Consume (the first drain is over by ~21 s even at the latest first cast): the second window's
    # steps on Two and the absence of steps on One
    tl.do(31, [mark("twoa"), lua("local u = trtunit2('Two') if not u then return 'two unit absent' end return trtarm('two', u)"),
               lua("return trtarm('one2', 'player')")])
    tl.do(47, [lua("return trtdread('two')"), lua("return trtdzero('one2')"), w(0.5), mark("twor"),
               gm_kill(FH, mk="dd", c="FALLBACK: one GM hit over the Flesh Hunter's whole health (the raid's damage; the death is read)")])
    c = [E("hpmax=500000", "lua", after="hm", within=3, mn=1, premise=True,
           quote="One has 500000 health (`.modify hp`, read by UnitHealthMax); otherwise the 10 % a tick read cannot be judged"),
         E("two hpmax=500000", "lua", after="hm2", within=3, mn=1, premise=True,
           quote="Two's pool is 500000 before the second Consume (a 10 % tick is 50000, the hunter's melee under 1 %); otherwise his "
                 "steps cannot be told from melee or a floor at 1 HP"),
         E("Mode GOD : [OFF]", "chat", after="pw", within=6, mn=1, premise=True,
           quote="One is not god through the Consume (`.god off`); a god-mode player cannot lose health, so otherwise the 10 % a tick cannot show"),
         god_premise("Two"), near_premise("Two"),
         E("party=Two near=yes", "lua", after="nrs", within=6, mn=1, premise=True,
           quote="Two stands beside One after `.summon Two`; otherwise the second threat holder cannot be told to take the 30 s Consume"),
         W(tl, starts(FH_POISON, FH_E), 2, 5.5,
           "T13 (`ra:69-205` / row 1533532): Poison Bolt 25424 at a random attacker, first at its 3 s timer; Two is on its list "
           "from the zone call (SetInCombatWithZone) but out of its 45 yd range, and the C++ retries a refused bolt (a w1 red "
           "there would be a rows parity finding: row 1533532 resets its timer whether or not the cast lands)", mn=1, mx=1),
         W(tl, starts(FH_POISON, FH_E), 4.5, 8.5,
           "T13 (`ra:69-205` / row 1533532): then every 3 s (the timer is 3000 again after a cast): the second cast", mn=1, mx=1),
         E(starts(FH_POISON, FH_E), "wire", after="a", before="oner", mn=3,
           quote="T13 (`ra:69-205` / row 1533532): the 3 s cadence repeats: at least three casts from the pull to the first Split"),
         E("start 25371 by 15335", "wire", after="a", within=8, mn=1, mx=1,
           quote="T14 (`ra:156-181` / row 1533534): the first Consume 25371 at its 3 s timer, after the first Poison Bolt's 2 s cast, on "
                 "the top aggro One (the only player in range: Two is on the list from the zone call but 113 yd off)"),
         E("aura+ player 25371", "wire", after="a", within=8, mn=1,
           quote="T14 (`ra:156-181`): the Consume aura 25371 is on One"),
         E(starts(FH_CONSUME_DMG, FH_E), "wire", after="a", within=20, mn=2,
           quote="T14 (`ra:156-181`): 25373 is cast each tick through the drain"),
         E("one drain ok=yes", "lua", after="onea", before="oner", mn=1,
           quote="T14 (`ra:156-181`): One's health falls in steps of 10 % of his 500000 maximum (the C++ SetHealth), at least twice"),
         E(starts(FH_SPLIT, FH_E), "wire", after="a", within=26, mn=1, mx=1,
           quote="T15 (`ra:184-191`): the Consume ends with One alive and the Flesh Hunter casts Split 25383"),
         W(tl, starts(FH_CONSUME, FH_E), 30, 38,
           "T14 (`ra:156-181` / row 1533534): the second Consume 30 s after the first", mn=1, mx=1),
         E("two drain ok=yes", "lua", after="twoa", before="twor", mn=1,
           quote="T14 (`ra:156-181`): the second Consume goes to Two, the second threat holder (One's threat was -100 % and he "
                 "stopped meleeing), and Two's health falls in 10 % steps"),
         E("one2 flat ok=yes", "lua", after="twoa", before="twor", mn=1,
           quote="T14 (`ra:156-181`): One is not the second victim (no 10 % step on him in the second window)"),
         E("hp- %d 0/" % FH_E, "wire", after="dd", within=10, mn=1, premise=True,
           quote="the Flesh Hunter died of the GM hit; the card ends clean")]
    a += tl.acts() + [mark("fend")]
    st = Step("Fight", "One pulls the Flesh Hunter as a player: Poison Bolt every 3 s, the first Consume at its 3 s timer (about "
              "a+5, after the first Poison Bolt's 2 s cast) drains One's health in 10 % steps and ends with Split; the 30 s Consume "
              "then goes to the summoned Two, still alive", a, c)
    add("aq20-flesh-hunter", "_trash",
        "Ruins of Ahn'Qiraj: the Flesh Hunter -- Poison Bolt, Consume on the top aggro with its 10 % a tick, Split (T13-T15)",
        finish(setup, [party, st]), 240,
        ["Measures W2, T13-T15: Poison Bolt 25424 at a random attacker, first at 3 s then every 3 s; Consume 25371 at its "
         "3 s timer, after the first Poison Bolt's 2 s cast, on the top aggro One, its 25373 casts each tick, One's health in "
         "10 % steps, and Split 25383 when it ends with the victim alive; the 30 s Consume goes to the second threat holder Two "
         "and drains him in the same steps.",
         "One is not god through the first Consume: a god-mode player cannot lose health, so the 10 % a tick would never show. His "
         "health is 500000 (`.modify hp`, a setup line) and the Flesh Hunter's melee and poison are read, not survived; god mode "
         "is back on at once after the 19 s read, and a guarded `.revive` raises him first if a tick killed him (a tick is 10 % "
         "of his maximum). Two gets a 500000 pool (`.modify hp`, selected) before the second Consume, so the hunter's melee stays under 1 % and each tick is a clean 10 % step. The first Consume is read on One, the "
         "second on Two: the card ends after the second cast and its first ticks (the second Split is not read; T15 is read on "
         "the first).",
         "C++: one Consume tick per ~3 s (the Poison Bolt cast blocks the tick cast); rows: one per second (SHEET D14). The card "
         "stays on the C++: the second drain is read at +47, still inside the 15 s Consume aura on the C++'s cadence.",
         "Not read: the threat -100 % (no threat field in the wire; a `.list threat` poll would see it refilled by a player's "
         "own swings) and the stop of the victim's movement. T14 is therefore partly measured on those two halves. T16 "
         "(the victim dying into Consume Heal 25378) and T17 (Thrash 3391) are the SHEET's U rows and are not read.",
         "Spawn 1179138 (-9392.43 1373.75) patrols an 18-point loop down to z -33 in the south of the silk field; the nearest "
         "other trash at the spawn is Sandstalker 1178525 20.5 yd and Soldier 1178526 32 yd off (both hostile 310, detection "
         "20), and no trash lies within 30 yd of any loop point, so the hop onto its live spot is safe once it has left the "
         "spawn. The FH's patrol is accepted (no stationary spawn at a usable z: 1178527 is at z -63): the hop lands on its "
         "live spot and its aggro is by sight at 0 yd.",
         "Two joins at the Silicate Feeder 85897, 113.6 yd from the FH's spawn; Tail Lashers 1178528/1178529 (19.7/19.9 yd, "
         "wander 10) and Drone 86288 (24.6 yd) stand by it, so they are killed in the Setup one by one while One is still GM."],
        companion=["Two"],
        god_off="Consume's tick can only be read on a player who can lose health; the player is put back under .god on and revived at once "
                "after the read; the card judges the Consume victim, not the player's death",
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the Flesh Hunter, "
                     "the W2 read of the AI class) and the companion's logout before it; before the the bot join it kills the three "
                     "trash at the feeder join spot (1178528, 1178529, 86288) one by one so the waiting the bot cannot be taken",
        trash_why="the Setup kills Hive'Zara Tail Lashers 1178528 and 1178529 and Hive'Zara Drone 86288 one by one while the player is "
                  "still GM: they stand 19.7/19.9 and 24.6 yd from the feeder join spot and can take the waiting the bot. The card "
                  "then kills only its subject, the Flesh Hunter 1179138, at the end of the second Consume window (one GM hit, "
                  "the raid's damage). the bot joins at the Silicate Feeder 85897 (faction 7, not hostile) 113.6 yd from the Flesh "
                  "Hunter's spawn, out of its sight; the feeder is left alive. No trash lies within 30 yd of any loop point. "
                  "the player's health is buffered and the bot is god, so no other unit's damage is read.")


# ---------------------------------------------------------------- the Silicate Feeder (T7-T8)
SIL_E = 15333
SIL = "Silicate Feeder"
SIL_G = 85897  # (-9504.36 1354.09): a stationary feeder; the Hive'Zara Tail Lashers 1178528/1178529 (19.7/19.9 yd, wander
               # 10) and Hive'Zara Drone 86288 (24.6 yd) beside it are hostile 310, detection 20
SIL_CLOUD = 17742


def card_silicate():
    setup = solo_setup("Setup: a new instance at the Silicate Feeder 85897, the world proof (W2)", SIL_G, SIL)
    # Six hostiles stand within 33 yd of the feeder (detection 20): at `.gm off` they would aggro and stun One, and the feeder would
    # never be hit. Killed one by one while One is still a GM (the raid's clearing; names from creature_template 15318/15319/15336).
    setup.actions = setup.actions[:-1] + (
        hop_to(1178528, "onto Hive'Zara Tail Lasher 1178528, 19.7 yd from the feeder", wait=4) + [
            gm_kill("Hive'Zara Tail Lasher",
                    c="FALLBACK: Hive'Zara Tail Lasher 1178528 killed by one GM hit (the trash's damage; it would join at .gm off)")]
        + hop_to(1178529, "onto Hive'Zara Tail Lasher 1178529, 19.9 yd from the feeder", wait=4) + [
            gm_kill("Hive'Zara Tail Lasher",
                    c="FALLBACK: Hive'Zara Tail Lasher 1178529 killed by one GM hit (the trash's damage; it would join at .gm off)")]
        + hop_to(86288, "onto Hive'Zara Drone 86288, 24.6 yd from the feeder", wait=4) + [
            gm_kill("Hive'Zara Drone",
                    c="FALLBACK: Hive'Zara Drone 86288 killed by one GM hit (the trash's damage; it would join at .gm off)")]
        + hop_to(86279, "onto Hive'Zara Drone 86279, 33.2 yd from the feeder", wait=4) + [
            gm_kill("Hive'Zara Drone",
                    c="FALLBACK: Hive'Zara Drone 86279 killed by one GM hit (the trash's damage; it would join at .gm off)")]
        + hop_to(86081, "onto Hive'Zara Collector 86081, 31.9 yd from the feeder", wait=4) + [
            gm_kill("Hive'Zara Collector",
                    c="FALLBACK: Hive'Zara Collector 86081 killed by one GM hit (the trash's damage; it would join at .gm off)")]
        + hop_to(86082, "onto Hive'Zara Collector 86082, 33.4 yd from the feeder", wait=4) + [
            gm_kill("Hive'Zara Collector",
                    c="FALLBACK: Hive'Zara Collector 86082 killed by one GM hit (the trash's damage; it would join at .gm off)")]
    ) + hop_to(SIL_G, "back beside the feeder 85897 for the pull (the last kill leaves One 6 yd from feeder 86076)", wait=2) + [setup.actions[-1]]
    a = [CLEAR, pick(SIL, every=0.5, mx=20), w(0.5),
         mark("n0"), say(".npc info", "FALLBACK, a GM read: its faction before the fight"), w(2), mark("n0e"),
         mark("pw"), say(".gm off", "One is a player: the neutral feeder is attacked by One's own swing"), w(1),
         say(".gm visible on", "One is visible"), w(0.5),
         pick(SIL, every=0.5, mx=20), w(0.5), FACE, MELEE_ON,
         lua("return trtswing()", "One swings: the faction-7 feeder engages only when hit"), SWING_SETTLE,
         wait_for("wire", att(SIL_E), 20, after="pw", mk="a",
                  c="damaged, the feeder turns hostile (faction 14) and attacks One: its attack start"),
         stamp("trtA"), pick(SIL, every=0.5, mx=20), w(1),
         mark("f2"), say(".npc info", "FALLBACK, a GM read: its faction while it fights"), w(2), mark("f2e"),
         w(0.5),
         gm_kill(SIL, mk="dd", c="FALLBACK: one GM hit over its whole health (the raid's damage; the death is read)"), w(1)]
    c = [E("Faction: 7.", "chat", after="n0", before="n0e", mn=1,
           quote="T7 (`tr:156-191` / row 1533311-12): at reset its faction is 7"),
         E(att(SIL_E), "wire", after="pw", within=20, mn=1,
           quote="T7 (`tr:156-191` / row 1533313): when it is attacked it turns hostile and fights back (its attack start on One)"),
         E("Faction: 14.", "chat", after="f2", before="f2e", mn=1,
           quote="T7 (`tr:156-191` / row 1533313): while it fights its faction is 14 (and it called the zone)"),
         E("hp- %d 0/" % SIL_E, "wire", after="dd", within=10, mn=1, premise=True,
           quote="the feeder died of the GM hit; otherwise T8 cannot be judged"),
         E("spell %d by %d" % (SIL_CLOUD, SIL_E), "wire", after="dd", within=6, mn=1,
           any_=["start %d by %d" % (SIL_CLOUD, SIL_E), "aura+ player %d" % SIL_CLOUD],
           quote="T8 (`tr:156-191` / base 1533301): on death it casts Cloud of Disease 17742")]
    st = Step("Fight", "One attacks the neutral feeder as a player: its faction is 7 at rest and 14 in the fight; its death casts "
              "Cloud of Disease 17742", a, c)
    add("aq20-silicate", "_trash",
        "Ruins of Ahn'Qiraj: the Silicate Feeder -- faction 7 at rest, 14 in the fight, Cloud of Disease at its death (T7, T8)",
        finish(setup, [st]), 70,
        ["Measures W2, T7, T8: the Silicate Feeder's faction 7 before the fight and 14 once it fights (`.npc info`, read as a "
         "player: the command's permission is the account's), and Cloud of Disease 17742 on its death (the C++ JustDied and the "
         "base death event 1533301, which the rows keep).",
         "One pulls as a player: a faction-7 feeder does not aggro by itself, so One's own swing takes it, and its attack start is "
         "the proof it fights. The faction reads are `.npc info` with the feeder selected; no GM mode is toggled in the fight. "
         "The zone half of T7 is not separable from One's own combat with one player: the faction 14 and the fight are read, not "
         "the zone."],
        trash_why="the Setup kills the six hostiles around the feeder one by one while the player is still GM: Hive'Zara Tail Lashers "
                  "1178528/1178529 (19.7/19.9 yd), Hive'Zara Drones 86288/86279 (24.6/33.2 yd) and Hive'Zara Collectors 86081/86082 "
                  "(31.9/33.4 yd) are hostile 310 with detection 20 and would aggro and stun One at `.gm off`, so the feeder would never "
                  "be hit. The feeder 85897 is the card's only subject and is killed by one GM hit (the raid's damage) for its death "
                  "Cloud; nothing else is cleared",
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the feeder, the W2 read "
                     "of the AI class); before the pull it kills the six hostiles around the feeder (15336/15318/15319) one by one while "
                     "the lead is still GM, so they cannot aggro and stun him at `.gm off`")


# ---------------------------------------------------------------- the Anubisath Guardian (T19-T24)
ANU_E = 15355
ANU = "Anubisath Guardian"
ANU_G = 87491  # (-9226.32 1884.06, z 85.56): a short patrol on the upper terrace; the patrol Guardian 1178587 spawns 30.3 yd
               # off (its summon and cast lines would double the read counts), so the Setup kills it
ANU_METEOR = 24340
ANU_PLAGUE = 22997
ANU_STORM = 26546
ANU_CLAP = 26554
ANU_REFLECT_A = 13022
ANU_REFLECT_B = 19595
ANU_ENRAGE = 8269
ANU_INIT = 25698
ANU_EXPLODE = 25699
ANU_WAR = 15537
ANU_SWARM = 15538
ANU_CHUNK = 181068


def card_anubisath():
    setup = setup_step(
        "Setup: a new instance at the Anubisath Guardian 87491, the world proof (W2)",
        start_acts() + to_outside() + hop_to(
            1178587, "onto the patrol Anubisath Guardian 1178587, 30.3 yd from 87491", wait=4) + [
            gm_kill("Anubisath Guardian",
                    c="FALLBACK: Anubisath Guardian 1178587 killed by one GM hit (the trash's damage; its casts and summons would "
                      "double the read counts)")]
        + hop_to(ANU_G, "into a fresh instance at the Guardian 87491's guid, where its own patrol starts", wait=8)
        + ai_read(ANU),
        ai_checks(ANU))
    tl = TL("trtA", "n", anchor=(att(ANU_E), "wire", "pw"))
    # The Guardian is held by One's presence, not by damage: One's melee goes off after the pull, so its health stays at 100 %
    # through the summon and the timer reads; the push to under 10 % then draws its branch. The Init hand's Explode 25699
    # is an INSTAKILL on the caster, so its death is waited for; only the Enrage hand still needs the GM hit.
    a = pull_boss(ANU_E, ANU, ANU_G) + [MELEE_OFF, w(0.5)]
    tl.do(57, [mark("n0"), say(".npc near 30", "FALLBACK, a GM read: the Guardian's summons (four by 57 s)"), w(2.5),
               mark("n0e")])
    tl.do(66, [mark("g0"), w(10), mark("g1")])
    tl.do(78, push_to(ANU, 9, dmg=1000, coarse=(3000, 25), pre="pp") + [
        mark("lo"), say(GM_HIT % 500, "FALLBACK: the raid's next hit, from a pre-hit health under 10 %"),
        mark("br"), w(4), mark("br2"),
        w(6),
        until("if trtdead('%s') then return true end return trtkn('%s', '%s')" % (esc(ANU), esc(ANU), GM_KILL), every=0.6, mx=60,
              mk="dd", c="FALLBACK: one GM hit over its whole health only while it lives (the Explode hand's corpse is already dead at "
                         "br+8); the raid's damage"),
        wait_for("wire", "hp- %d 0/" % ANU_E, 10, after="br", mk="dd0",
                 c="the death line: the Init hand's Explode 25699 is an INSTAKILL on the caster and kills it about br+4; the Enrage "
                   "hand's GM hit above makes it at br+8 (the wait comes after the hit, so neither hand can time out)"),
        w(1), mark("d1"), say(".gobject near 400", "FALLBACK, a GM read: its chunk 181068 after its death"), w(2.5),
        mark("d1e"), w(9), mark("dend")])
    c = [E("aura+ %d %d" % (ANU_E, ANU_REFLECT_A), "wire", after="a", within=4, mn=1, mx=1,
           any_=["aura+ %d %d" % (ANU_E, ANU_REFLECT_B)],
           quote="T21 (`gt:78-81`): at the aggro it casts one of its Reflect auras (13022 or 19595) on itself"),
         F("aura- %d %d" % (ANU_E, ANU_REFLECT_A), "wire", after="a", before="lo",
           any_=["aura- %d %d" % (ANU_E, ANU_REFLECT_B)],
           quote="T21 (`gt:78-81`): the Reflect aura holds from the aggro to the push under 10 % (nothing in the timer or "
                 "summon reads drops it; the drop at the Guardian's death is after the window)"),
         W(tl, "start %d by %d" % (ANU_METEOR, ANU_E), 9, 13,
           "T19 (`gt:126-139` / row 1535511): Meteor 24340 at a random attacker, first at its 10 s timer (the draw is Meteor or "
           "Plague: either world's hand passes)", mn=1, mx=1, any_=["start %d by %d" % (ANU_PLAGUE, ANU_E)]),
         W(tl, "start %d by %d" % (ANU_METEOR, ANU_E), 24, 29,
           "T19 (`gt:126-139` / row 1535511): then every 15 s: the second cast", mn=1, mx=1,
           any_=["start %d by %d" % (ANU_PLAGUE, ANU_E)]),
         W(tl, "start %d by %d at player" % (ANU_STORM, ANU_E), 19, 23,
           "T20 (`gt:141-147` / row 1535513): Shadow Storm 26546 on its victim One, first at its 20 s timer (the draw is Shadow "
           "Storm or Thunder Clap)", mn=1, mx=1, any_=["start %d by %d at player" % (ANU_CLAP, ANU_E)]),
         W(tl, "start %d by %d at player" % (ANU_STORM, ANU_E), 34, 40,
           "T20 (`gt:141-147` / row 1535513): then every 15 s: the second cast", mn=1, mx=1,
           any_=["start %d by %d at player" % (ANU_CLAP, ANU_E)]),
         E("Found near", "chat", after="n0", before="n0e", mn=1, premise=True,
           quote="the `.npc near` read answered"),
         E("entry %d" % ANU_WAR, "chat", after="n0", before="n0e", mn=4, mx=4,
           any_=["entry %d" % ANU_SWARM],
           quote="T23 (`gt:149-167` / rows 1535515-16): a Warrior 15537 or Swarmguard 15538 every 15 s from 10 s, at most 4: "
                 "four alive at 57 s (summons at 10, 25, 40 and 55)"),
         E("gone %d " % ANU_WAR, "wire", after="g0", before="g1", mn=1, any_=["gone %d " % ANU_SWARM],
           quote="T23 (`gt:149-167`): the first summon's 60 s life ends about 70 s after the pull: it is gone in 66..76 s"),
         E(starts(ANU_ENRAGE, ANU_E), "wire", after="pp", before="br2", mn=1, mx=1,
           when=[starts(ANU_ENRAGE, ANU_E)], when_log="wire",
           quote="T22 (`gt:94-124` / row 1535504): on the Enrage hand Enrage 8269 starts once (m_bIsEnraged blocks every later "
                 "event)"),
         E("start %d by %d" % (ANU_INIT, ANU_E), "wire", after="pp", before="br2", mn=1,
           when=["start %d by %d" % (ANU_INIT, ANU_E)], when_log="wire",
           quote="T22 (`gt:94-124`): on the Init Explode hand Init 25698 starts at every damage event under 10 % (no cap; "
                 "gt:110-118)"),
         E(starts(ANU_ENRAGE, ANU_E), "wire", after="pp", before="br2", mn=1,
           any_=["start %d by %d" % (ANU_INIT, ANU_E)], premise=True,
           quote="T22 premise: under 10 % one of the two branches started (Enrage 8269 or Init Explode 25698); otherwise the "
                 "branch clauses cannot be judged"),
         E("goes into a frenzy!", "chat", after="pp", before="br2", mn=1, mx=1,
           when=[starts(ANU_ENRAGE, ANU_E)], when_log="wire",
           quote="T22 (`gt:94-124`): the Enrage branch's emote 10677 (%s goes into a frenzy!)"),
         E("spell %d by %d" % (ANU_EXPLODE, ANU_E), "wire", after="pp", within=40, mn=1,
           when=[starts(ANU_INIT, ANU_E)], when_log="wire",
           quote="T22 (`gt:94-124`): the Init Explode hand: Explode 25699 6 s after 25698; the 25698 aura triggers it, so only a "
                 "`spell` line exists; the 25699 INSTAKILL on the caster kills the Guardian, so no second Explode can come"),
         F("go+ %d " % ANU_CHUNK, "wire", after="pw", before="br", premise=True,
           quote="T24 premise: no chunk 181068 appears during the fight before its death (the Setup's patrol kill drops one earlier)"),
         E("go+ %d " % ANU_CHUNK, "wire", anchor="hp- %d 0/" % ANU_E, anchor_log="wire", after="br", plus=0, within=2, mn=1, mx=1,
           quote="T24 (`gt:72-76`): its death summons the Small Obsidian Chunk 181068 at its spot"),
         E("hp- %d 0/" % ANU_E, "wire", after="br", within=25, mn=1, premise=True,
           quote="it died (the Init hand's own Explode or the Enrage hand's GM hit); otherwise T24 cannot be judged"),
         E("gone %d " % ANU_E, "wire", anchor="hp- %d 0/" % ANU_E, anchor_log="wire", after="br", plus=8, within=4, mn=1,
           quote="T24 (`gt:72-76`): ForcedDespawn(8000): the corpse is gone 8 s after the death")]
    a += tl.acts()
    st = Step("Fight", "One pulls the Anubisath Guardian and holds it at full health with no damage: Reflect at the aggro, Meteor/"
              "Plague at 10 and 25 s, Shadow Storm/Thunder Clap at 20 and 35 s, four summons by 57 s (the first gone at ~70 s); "
              "then a push under 10 % draws Enrage or Explode (the Explode kills it), and its death leaves one chunk and despawns "
              "it at 8 s", a, c)
    add("aq20-anubisath", "_trash",
        "Ruins of Ahn'Qiraj: the Anubisath Guardian -- the drawn Reflect, Meteor/Plague, Shadow Storm/Thunder Clap, the under-10 % "
        "branch, the summons and its death (T19-T24)",
        finish(setup, [st]), 260,
        ["Measures W2, T19-T24: Reflect 13022 or 19595 at the aggro, kept until the push under 10 %; Meteor 24340 or Plague 22997 at 10 and 25 s; Shadow Storm "
         "26546 or Thunder Clap 26554 on the victim One at 20 and 35 s; under 10 % Enrage 8269 with the emote 10677 or Init "
         "Explode 25698 then Explode 25699 at 6 s; a Warrior 15537 or Swarmguard 15538 every 15 s from 10 s, four alive "
         "at 57 s and the first gone at ~70 s; its death's GO 181068 and the 8 s despawn.",
         "Every pair is a draw at Reset (`gt:47-63`): each cast clause accepts either kind ('one of the pair') and the branch's "
         "clauses are judged only when their branch's cast line is in the log (`when`), so neither draw can redden the card. "
         "The two branch clauses are split: Enrage 8269 once on the Enrage hand (m_bIsEnraged blocks the rest), Init 25698 "
         "with no cap on the Init hand (every damage event under 10 % re-casts it, gt:110-118). The C++ is the truth; the rows "
         "draw the same pairs with conditions 5090004-06 and 5090009-10.",
         "The Init hand's Explode 25699 is an INSTAKILL on the caster (Spell.dbc effect 2, implicit target 1): the Guardian dies "
         "about 6 s after the branch, so the card waits for its death line (`hp- 15355 0/`) and only the Enrage hand still needs "
         "the GM hit. T22's 'every 15 s' therefore cannot happen on that draw (SHEET T22 note). The rows have no cap of 4 on the "
         "summons (1535515/16); it cannot be seen at 57 s and is not claimed.",
         "One is god throughout: the fight is held by presence, not by damage, so the Guardian stays at full health until the "
         "push. One's melee is off after the pull (a swing would move its health during the 70 s of the timer reads). The push is "
         "1000 hits after a coarse 3000, then one 500 hit from a pre-hit health under 10 % (the branch is checked in DamageTaken, "
         "so a damage event after the line is needed). The chunk's absence is read on the wire before the death (the Setup's patrol kill "
         "drops one earlier), so its presence at the death is the death's. The adds are its own summons, not cleared; they hit a god-mode "
         "One for 1. T19's visual is not "
         "separately read (the cast line is). The Setup kills the patrol Guardian 1178587 (30.3 yd off) while One is still GM: "
         "its own Meteor/Storm casts and summons would double the mx=1 windows and the mx=4 count."],
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the Guardian, "
                     "the W2 read of the AI class); it kills the patrol Guardian 1178587 (30.3 yd from 87491) while the player is still "
                     "GM, so its casts and summons cannot double the read counts",
        trash_why="the Setup kills the patrol Anubisath Guardian 1178587 with one GM hit while the player is still GM: it stands 30.3 yd "
                  "from 87491, and its own Meteor/Storm casts and summons would double the mx=1 windows and the mx=4 count. The "
                  "card's subject, 87491, is then killed by its own Explode or, on the Enrage hand, by one GM hit; its four "
                  "summons are its own (read, not killed).")


BUILDERS = [card_kurinnaxx, card_andorov, card_rajaxx, card_waves, card_moam, card_obsidian, card_gladiators, card_hive,
            card_buru_eggs, card_buru, card_ayamiss_air, card_ayamiss_ground, card_ossirian, card_ossirian_crystals,
            card_flesh_hunter, card_silicate, card_anubisath]

RELEASE = chr(92).join(["dist", "trt-0.2.1-b0e07d24e-b4fe2e2d05"])


NEEDS_KNOBS = ("clock", "trace_toggle", "timescale", "roll", "pick", "castfail", "rows_edit")


def needs_of(c):
    knobs, texts = set(), []
    reload = exclusive = False
    for st in c.steps:
        for d, _ in st.actions:
            for key in ("say", "lua", "console"):
                v = d.get(key)
                if isinstance(v, str):
                    texts.append(v)
    for s in texts:
        if ".debug timescale" in s:
            knobs.add("timescale")
        if ".debug clock" in s or ".lab clock" in s:
            knobs.add("clock")
        if ".lab roll force" in s:
            knobs.add("roll")
        if ".lab pick force" in s:
            knobs.add("pick")
        if ".lab castfail" in s:
            knobs.add("castfail")
        if any(x in s for x in (".trace on", ".trace off", ".trace dir", ".trace toggle")):
            knobs.add("trace_toggle")
        if ".reload" in s or s.strip().startswith("reload "):
            reload = True
        if ".event start" in s:
            knobs.add("clock")
    scaled = getattr(c, "scaled_toml", None)
    if scaled:
        exclusive = True
        if "db:" in scaled:
            knobs.add("rows_edit")
    if getattr(c, "env_sql", None) or getattr(c, "sql_files", None):
        knobs.add("rows_edit")
    if knobs or reload:
        exclusive = True
    return {"map": 509, "instanced": True, "module": "mod-ruins-of-ahnqiraj", "exclusive": exclusive,
            "knobs": [k for k in NEEDS_KNOBS if k in knobs], "two": "Two" in (c.companion or []), "reload": reload}


def needs_lines(c):
    n = needs_of(c)
    return ["[needs]", "map = %d" % n["map"], "instanced = %s" % tv(n["instanced"]),
            "module = %s" % jstr(n["module"]), "exclusive_world = %s" % tv(n["exclusive"]),
            "knobs = %s" % tv(n["knobs"]), "needs_two_bot = %s" % tv(n["two"]),
            "reload = %s" % tv(n["reload"]), ""]


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Ruins-of-AhnQiraj/aq20_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/Ruins-of-AhnQiraj/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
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
                 % ", ".join("{ name = %s, role = %s }" % (jstr(n), jstr(COMPANION_ROLES.get(n, "dps"))) for n in c.companion))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "keep"')
    L.append("trash_why = %s" % jstr(c.trash_why or TRASH_WHY))
    if c.setup_reason:
        L.append("setup_reason = %s" % jstr(c.setup_reason))
    if c.god_off:
        L.append("god_off_reason = %s" % jstr(c.god_off))
    L.append("")
    L += needs_lines(c)
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "aq20"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Ruins-of-AhnQiraj"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-ruins-of-ahnqiraj/",')
    L.append("]")
    L.append("dungeon = %s" % jstr(DISPLAY))
    L.append("depends = [")
    for d in ["core:modules/mod-ruins-of-ahnqiraj/", "rows:Ruins of Ahn'Qiraj", "trt:crates/trt/"]:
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
