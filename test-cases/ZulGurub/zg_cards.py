import math
import os
import re
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
DUNGEON = "ZulGurub"  # the folder name, the MAP.tsv dungeon column
DISPLAY = "Zul'Gurub"  # the card's `dungeon`
GENERATED_BY = "core:test-cases/ZulGurub/zg_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []

sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "zg_floor.tsv"), "test-cases/ZulGurub/zg_cards.py", check=CHECK_ONLY)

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
               "within", "before", "min", "max", "num_after", "premise", "literal", "per_unit", "per_caster", "when", "when_log", "unless", "when_after", "when_before", "when_anchor_on", "when_anchor_log", "when_anchor_plus", "when_within", "branch", "latest", "quote"]


def ordered(d):
    keys = [k for k in CHECK_ORDER if k in d] + [k for k in d if k not in CHECK_ORDER]
    return {k: d[k] for k in keys}


def A(d, c=None):
    return (d, c)


# The bot backend of the cards that place and steer bots. `tortoisebots`: the TortoiseBots module's `.bot ...` lines go out as
# written. `partybot`: the vmangos core's party bots, which know no `.bot`: a line is turned into the selection of the bot (a raid or
# party member by name) and the matching `.partybot` command. A generator sets Z.BOT_BACKEND; the environment variable
# TRT_BOT_BACKEND overrides it.
BOT_BACKEND = "tortoisebots"


def _select_bot(who):
    code = ("local f = 0 for i = 1, GetNumRaidMembers() do local n = UnitName('raid' .. i) if n and string.find(n, '^%s') then TargetUnit('raid' .. i) f = 1 end end "
            "for i = 1, GetNumPartyMembers() do local n = UnitName('party' .. i) if n and string.find(n, '^%s') then TargetUnit('party' .. i) f = 1 end end "
            "return 'bot sel %s ' .. f") % (who, who, who)
    return {"lua": code}


def expand_bot_actions(actions):
    backend = os.environ.get("TRT_BOT_BACKEND", BOT_BACKEND)
    if backend != "partybot":
        return list(actions)
    out = []
    for d, cm in actions:
        t = d.get("say", "") if isinstance(d, dict) else ""
        m = re.match(r"^\.bot (summon|stay|strategy \+stay|strategy \+passive|attack|add|invite|remove|role) (\w+)(?: (\w+))?$", t)
        if not m:
            out.append((d, cm))
            continue
        verb, who, arg = m.groups()
        why = "party bot: " + t + (" - " + cm if cm else "")
        if verb == "summon":
            # the bot is brought to One at once (a walk from where the Party step left it takes 30 s and the pause below froze it half-way, on the wrong side of the gate)
            out += [({"say": ".namego %s" % who}, why), ({"wait": 1}, None)]
        elif verb == "attack":
            out += [({"say": ".partybot unpause all"}, why + " (every party bot attacks One's target)"), ({"wait": 0.3}, None), ({"say": ".partybot attackstart"}, None)]
        elif verb == "add":
            out += [({"say": ".partybot load %s" % who}, why + " (the core's party bot joins One's group itself)"), ({"wait": 2}, None)]
        elif verb == "invite":
            out += [({"wait": 0.5}, why + " (nothing to do: a loaded party bot is already in the group)")]
        elif verb == "remove":
            out += [(_select_bot(who), why), ({"wait": 0.5}, None), ({"say": ".partybot remove"}, None)]
        elif verb == "role":
            role = {"tank": "tank", "heal": "healer", "healer": "healer"}.get(arg or "", "dps")
            out += [(_select_bot(who), why), ({"wait": 0.5}, None), ({"say": ".partybot setrole %s" % role}, None)]
        else:
            out += [(_select_bot(who), why), ({"wait": 0.5}, None), ({"say": ".partybot pause 1800000"}, None)]
    return out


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


SLOT_WORDS = ("One", "Two", "Three")


def esc(name):
    """A unit name inside a Lua '...' literal. A bot's own name (exactly a slot word) stays whole, so the slot renamer turns it into
    the slot's name; a slot word inside a longer unit name is split so the renamer passes it."""
    out = name.replace("'", "\\'")
    if name in SLOT_WORDS:
        return out
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=0.5, mx=16):
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n), every=every, mx=mx)


def vis_poll(name, want, mk, sayc=None, every=1, mx=10, c=None):
    """A select poll: `want` true for "selectable", false for "not in sight" (the vanish / return reads). Exact by name:
    TargetByName(..., true) never picks a namesake."""
    n = esc(name)
    return until("ClearTarget() TargetByName('%s', true) return UnitName('target') %s '%s'" % (n, "==" if want else "~=", n),
                 every=every, mx=mx, mk=mk, sayc=sayc, c=c)


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def cond_keys(d, when, unless, when_log, when_after, when_before, branch, cw=None):
    """The judge's F1-F3 keys: `unless` (the clause is n/a when a text shows up), the condition window
    (`when_after` / `when_before`, mark references), and the branch tag."""
    if unless:
        d["unless"] = list(unless) if isinstance(unless, (list, tuple)) else [unless]
        if when_log and "when_log" not in d:
            d["when_log"] = when_log
    if when_after:
        d["when_after"] = when_after
    if when_before:
        d["when_before"] = when_before
    for k, v in (cw or {}).items():
        d[k] = v
    if branch:
        d["branch"] = branch


def cwin(tl, lo, hi):
    """The condition window counted from the card clock's anchor event (the same base the claim windows of `W` use);
    marks sit later than the event by the lab's own latency, so a mark-based window misses what the wire shows."""
    at, alog, aft = tl.anchor
    cw = {"when_anchor_on": at, "when_anchor_log": alog, "when_anchor_plus": lo, "when_within": hi - lo}
    if aft:
        cw["when_after"] = aft
    return cw


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, premise=False, when=None, when_log=None, per_unit=False, per_caster=False,
      unless=None, when_after=None, when_before=None, branch=None, cw=None, num_after=None, max_per_unit=None):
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
    if num_after:
        d["num_after"] = dict(num_after)
    if premise:
        d["premise"] = True
    if per_unit:
        d["per_unit"] = True
    if per_caster:
        d["per_caster"] = True
    if max_per_unit is not None:
        d["max_per_unit"] = max_per_unit
    if when:
        d["when"] = list(when) if isinstance(when, (list, tuple)) else [when]
        if when_log:
            d["when_log"] = when_log
    cond_keys(d, when, unless, when_log, when_after, when_before, branch, cw)
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, before=None, any_=None, premise=False,
      when=None, when_log=None, unless=None, when_after=None, when_before=None, branch=None, cw=None):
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
    if when:
        d["when"] = list(when) if isinstance(when, (list, tuple)) else [when]
        if when_log:
            d["when_log"] = when_log
    cond_keys(d, when, unless, when_log, when_after, when_before, branch, cw)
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
    # the dispatcher's cap is the header timeout minus about 80 s, so the margin carries that too
    return int(math.ceil((seconds * 1.3 + 250) / 10.0)) * 10


def duration_of(seconds):
    return "s" if seconds < 120 else "m" if seconds < 600 else "l" if seconds < 1800 else "x"


class Step:
    def __init__(self, name, text, actions, checks=None, control=False):
        self.name, self.text, self.actions = name, text, actions
        self.checks = checks or []
        self.control = control
        self.ferr_after = None  # a mark that starts the console forbid later than the step's own start (a logged error that is the subject)


SETUP_REASON = ("the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the card's boss, the W2 read of the AI class) and kills nothing")


class Card:
    def __init__(self, cid, group, title, steps, est, header, expect_fail=None, covers="", companion=None, god_off=None, trash_why="",
                 setup_reason=None, lead="One", lead_why=None, keep_binds=False, rows_only=False, release=None, both=False,
                 triage=None, rows_note=None):
        self.keep_binds = keep_binds
        self.both = both  # a layer-2 card that is world-neutral: it runs on w1 (rows) and on w2 (C++)
        self.triage = triage  # the clause a w2 red on which means the C++ differs from the rows premise
        self.rows_note = rows_note  # the header line of a rows-only card that says why the C++ is not run
        self.rows_only = rows_only  # a layer-2 card: it proves a rows delta, so only the rows world (w1) runs it
        self.release = release  # the `dist\` release the card is tested on, when it is not the file-wide RELEASE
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
        if st.ferr_after:
            st.checks = list(st.checks) + [FERR(st.ferr_after, "a console error after the instance is created (its own `No madness "
                                                "event active!` line, the C++ path of this step's subject, is logged before it)")]
        else:
            st.checks = list(st.checks) + [FERR(mk)]
        out.append(st)
    return out


CARDS = []


COMPANIONS = {"zg-thekal": ["Mago"], "zg-thekal-tiger": ["Mago"], "zg-jeklik-bat": ["Mago"], "zg-jeklik-los-probe": ["Mago"], "zg-marli": ["Two"],
              "zg-marli-spider": ["Two"], "zg-witch-doctor": ["Two"], "zg-arlokk": ["Two"],
              "zg-arlokk-vanish": ["Two"], "zg-renataki": ["Two"], "zg-berserker": ["Two"],
              "zg-mandokir-watch": ["Two"], "zg-mandokir-spirits": ["Two"], "zg-ohgan": ["Two"],
              "zg-jindo-totem": ["Two"], "zg-hakkar": ["Two"], "zg-hakkar-aspects": ["Two"], "zg-piles": ["Two"]}
COMPANION_ROLES = {"Mago": "ranged", "Two": "tank"}  # a bot's role by name: the render writes it into `companion`; join_acts takes it per name


RETIRED = {
    "zg-lab-walk-thekal": "the proof of the tiger's Charge on a mover is done (TK10 mover part M by the earlier green w1/w2 8/0); its landed-Charge clauses are n/a by construction when the pick is not the walker, so it is not rerun",
    "zg-lab-walk-thekal-farthest": "superseded by zg-lab-selector (the lab’s .lab selector, w1-20261203-194615): the tiger retargets (One, the walker) so the farthest-of-two cannot be built with a real tiger; red by construction, never to be run",
}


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


def keep_hold(var, secs, name, extra=45, hit=KEEP_HIT):
    """A hold that keeps One the boss's victim: a GM hit of KEEP_HIT a second on the boss until `secs` after the stamp. The bots'
    damage would else take his victim slot, and the victim is the one player his picks skip (`ba:46`) or his strikes hit (`bu:143`)."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) end return GetTime() - %s >= %g" % (n, n, var, secs),
                 every=1, mx=int(secs + extra), sayc=GM_HIT % hit, face=True,
                 c="FALLBACK: One stays his victim: a GM hit of %d a second (the raid's tank threat) to %g s" % (hit, secs))


class TL:
    """One step's clock: marks and actions at seconds after the stamp `var`. A mark is placed by the clock (a window's edge); the
    windows of a step are read between its marks (a window cannot cross a step, so a later step stamps its own)."""

    def __init__(self, var, pre, anchor=None, keep=None, keep_hit=KEEP_HIT):
        """`anchor` = (text, log, after): the line the stamp's wait_for waited for. The windows are then counted from that line itself
        (`anchor_on`, `anchor_plus`): the stamp lands up to a second or more after it (w2-20261127-112446: 1.16 s), which cut a window's
        lower edge; the clock still places the holds. `keep` = the boss's name: every hold is a keep hold (`keep_hold`)."""
        self.var, self.pre, self.items, self.names = var, pre, [], set()
        self.anchor = anchor
        self.keep = keep
        self.keep_hit = keep_hit

    def m(self, t):
        name = self.pre + ("%g" % t).replace(".", "p")
        if name not in self.names:
            self.names.add(name)
            self.items.append((t, 0, [mark(name)]))
        return name

    def do(self, t, acts):
        self.items.append((t, 1, list(acts)))

    def flush(self):
        """A later step of the same clock takes the clock on: its items are its own, so a mark is set once, in the step that owns it
        (card-parse: a mark set twice is refused; the earlier step's holds are already behind the clock)."""
        self.items, self.names = [], set()
        self.anchor = None

    def acts(self):
        out, last = [], None
        for t, _, a in sorted(self.items, key=lambda x: (x[0], x[1])):
            if t != last:
                out.append(keep_hold(self.var, t, self.keep, hit=self.keep_hit) if self.keep else hold_until(self.var, t))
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
            lua(ZG_LUA, "the card's Lua helpers"), lua("return trtgps()", "the `.gps` watch is armed"),
            lua("return trtwatch()", "the swing watch is armed"), w(0.5)]


def to_outside(pre_out=(), tag="", street_why=None):
    return list(pre_out) + [say(ZG_STREET, street_why or "FALLBACK, setup: out of any instance, the old ZG cards' exit hop"), w(6),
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


def card_lab_castfail_jeklik():
    setup = solo_setup("Setup: a new instance at High Priestess Jeklik, the world proof (W2)", JK_G, JK,
                       extra_chk=[entry_check(JK_E, after="ub")])
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point (a `.go xyz` on map 309: it names the map whose trace the run harvests)"), w(3)]
    a += hop_to(JK_G, "One (GM) at Jeklik's spot, where the lab aid is armed", wait=2)
    a += [pick(JK, every=0.5, mx=16), w(0.5),
          mark("fa"), say(".lab castfail %d %d out_of_range 2" % (JK_E, JK_PIERCE),
                          "FALLBACK, a lab aid: Jeklik's next two Pierce Armor attempts are refused as out of range"),
          w(0.5), say(".lab castfail list", "FALLBACK, a lab aid: the table is read back"), w(1)]
    c = [E("lab castfail %d %d out_of_range x2" % (JK_E, JK_PIERCE), "chat", after="fa", within=3, mn=1, premise=True,
           quote="the lab aid took the order (`.lab castfail` answers with the row)"),
         E("[%d %d out_of_range x2]" % (JK_E, JK_PIERCE), "chat", after="fa", within=4, mn=1, premise=True,
           quote="the lab aid's table holds the row (`.lab castfail list`)")]
    a += pull_boss(JK_E, JK, JK_G) + [w(26)]
    c += [prem_att(JK_E),
         E("lab_castfail by %d %d out_of_range" % (JK_E, JK_PIERCE), "trace", after="fa", within=45, mn=2, mx=2,
           quote="the lab aid forced exactly two refusals of Jeklik's Pierce Armor (the row's two tries), no more"),
         E("%d try out_of_range" % JK_PIERCE, "trace", after="fa", within=45, mn=2, mx=2, any_=["%d ai out_of_range" % JK_PIERCE],
           quote="J1 (jk:95 / 1451714 9000, eflags JK_TIMER `a refused cast is retried on the next tick`): the first due try (9 s) and the "
                 "retry are both refused, written as cast tries with the refusal word (rows `try`, C++ module `ai`)"),
         E("%d try ok" % JK_PIERCE, "trace", after="fa", within=45, mn=1, any_=["%d ai ok" % JK_PIERCE],
           quote="J1: the third try of the retried spell is ok: a refused cast in a timer event is retried, not re-armed for a full interval"),
         E("%d try ok" % JK_PIERCE, "trace", anchor="lab_castfail by %d %d out_of_range" % (JK_E, JK_PIERCE), anchor_log="trace",
           after="fa", within=2, mn=1, any_=["%d ai ok" % JK_PIERCE],
           quote="J1 interval (C++ boss_jeklik.cpp: a refused cast is tried at the next UpdateAI; w2 ok 1.05 s after the first refusal; rows before the "
                 "core change 5.3 s): the third try is ok within 2 s of the FIRST refusal, so the two refusals and the ok are one update apart each"),
         E("start %d by %d" % (JK_PIERCE, JK_E), "wire", after="fa", within=45, mn=1,
           quote="the Pierce Armor cast reaches the wire after the refusals; a refused cast leaves nothing behind")]
    st2 = Step("Pull", "The lab aid is armed (two forced refusals of Pierce Armor); One pulls Jeklik as a player and holds melee: refused twice, then cast", a, c)
    a = [mark("fc"), say(".lab castfail clear", "FALLBACK, a lab aid: the table is emptied again"), w(0.5),
         say(".lab castfail list", "FALLBACK, a lab aid: the table is read back empty"), w(1), say(".gm on", "FALLBACK: GM for the end"), w(1)]
    st3 = Step("End", "The lab aid is cleared", a, [E("lab castfail: none", "chat", after="fc", within=4, mn=1, premise=True,
                                                       quote="the table is empty after `.lab castfail clear`")], control=True)
    add("zg-lab-castfail-jeklik", "Jeklik",
        "Zul'Gurub: Jeklik's Pierce Armor with two forced refusals -- two refused cast tries, then the retry goes through (`.lab castfail`, J1)",
        finish(setup, [st2, st3]), 150,
        ["Layer-1 scene for J1 (the held-back refused-spell retry in a spaced event): rows event 1451714 carries the JK_TIMER flags (a refused cast "
         "is retried on the next tick, counted only while able to cast); the table row `14517 12097 out_of_range 2` refuses her first two Pierce "
         "Armor attempts; both worlds write `lab_castfail` and `cast_try ... out_of_range` twice, then a cast try that is ok and the cast.",
         "Alone with One in melee (no companion): Pierce Armor is a bat-form spell on the tank, so no second unit is needed. The other bat-form "
         "spells are not armed and run as usual. ALONE: no."],
        both=True, triage="the lab_castfail / cast_try clauses (the tool's own lines)", release=L2_RELEASE, trash_why=TRASH_WHY)


def card_jeklik_charge_refused():
    setup = solo_setup("Setup: a new instance at High Priestess Jeklik, the world proof (W2)", JK_G, JK,
                       pre_out=pre_out_bots(["Mago"]),
                       extra_chk=[entry_check(JK_E, after="ub")])
    party = party_step(["Mago"])
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Jeklik's sight, where Mago joins"), w(4)]
    a += join_acts(["Mago"], role="dps", attack=False)
    a += [say(".bot stay Mago", "the player's own bot command: Mago waits at Pagle's Point"), w(1),
          mark("mc"), lua("return 'mago combat=' .. trtcombat('Mago')", "Mago is out of any fight before the pull"), w(0.5)]
    c = [god_premise("Mago"), near_premise("Mago"),
         E("mago combat=no", "lua", after="mc", within=3, mn=1, premise=True,
           quote="Mago stands out of any fight at Pagle's Point before the pull")]
    st1 = Step("Join", "Mago joins at Pagle's Point and stays there", a, c)
    tl = TL("trtA", "b", anchor=(att(JK_E), "wire", "pw"))
    a = hop_to(JK_G, "One (GM) at Jeklik's spot, where the lab aid is armed", wait=2)
    a += [pick(JK, every=0.5, mx=16), w(0.5),
          mark("fa"), say(".lab castfail %d %d out_of_range 6" % (JK_E, JK_CHARGE),
                          "FALLBACK, a lab aid: Jeklik's next six Charge attempts are refused as out of range (Mago stands in the Charge's 10-40 yd window, so the tries are made and refused)"),
          w(0.5), say(".lab castfail list", "FALLBACK, a lab aid: the table is read back"), w(1)]
    a += pull_boss(JK_E, JK, JK_G)
    a += [say(FB_JK_MAGO, "FALLBACK: One at Mago's spot, 20 yd beyond the pull point away from her home"), w(1),
          say(".summon Mago", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
          say(".bot stay Mago", "the player's own bot command: Mago holds on the platform floor where the summon put him"), w(0.5),
          say(FB_JK_PULL, "FALLBACK: One (GM) steps 17 yd north-west on the platform; Jeklik follows him and leaves Mago 10-40 yd behind"), w(1.5),
          until("local u = trtpm('Mago') return u ~= nil and not CheckInteractDistance(u, 2) and CheckInteractDistance(u, 4) ~= nil",
                every=1, mx=12, c="Mago takes his casting range: past 11.1 yd from One and within 28 yd"),
          pick(JK, every=0.5, mx=10), say(".list threat", "FALLBACK, a GM read: Mago on her threat list"), w(1.5)]
    c = [E("lab castfail %d %d out_of_range x6" % (JK_E, JK_CHARGE), "chat", after="fa", within=3, mn=1, premise=True,
           quote="the lab aid took the order"),
         prem_att(JK_E),
         E("- Player Mago", "chat", after="pw", within=40, mn=1, premise=True,
           quote="Mago is on her threat list: the Charge picks the nearest victim from it at 10-40 yd; otherwise no Charge is tried"),
         E("lab_castfail by %d %d out_of_range" % (JK_E, JK_CHARGE), "trace", after="fa", within=40, mn=1,
           quote="Premise (J1): her Charge is tried and refused (at least once). Since the delta zg-checked-cast-refusal a refused cast after a found target re-arms her own "
                 "15-30 s (as the C++), so the refusals are no longer a series within 40 s (the series of aborted pops is judged by zg-jeklik-charge-nobody; the early-retry "
                 "absence by zg-jeklik-charge-los)"),
         E("%d try out_of_range" % JK_CHARGE, "trace", after="fa", within=40, mn=1, any_=["%d ai out_of_range" % JK_CHARGE],
           quote="the refused Charge try is written as a cast try with the refusal word (rows `try`, C++ module `ai`)"),
         W(tl, starts(JK_SWOOP, JK_E), 7, 12, "JK6 (`jk:94` / 1451713 8000): Swoop first at 8 s although the Charge is refused again and again "
           "(C++: a failed Charge costs the other spells nothing; rows with an abort that takes the queue gap delay them)", mn=1),
         W(tl, starts(JK_PIERCE, JK_E), 8, 14, "JK7 (`jk:95` / 1451714 9000): Pierce Armor first at 9 s with the Charge refused", mn=1),
         W(tl, starts(JK_SONIC, JK_E), 11, 17, "JK5 (`jk:93` / 1451712 12000): Sonic Burst first at 12 s with the Charge refused", mn=1),
         E("High Priestess Jeklik hits you", "combat", after="pw", within=20, mn=4,
           quote="J1 (the Charge refused again and again): her melee swing is not stopped; the C++ swings in every update")]
    tl.do(30, [])
    a += tl.acts()
    st2 = Step("Charge refused", "The lab aid refuses her Charge six times while Mago stands in its window; her other bat spells keep their times and she keeps swinging", a, c)
    a = [mark("fc"), say(".lab castfail clear", "FALLBACK, a lab aid: the table is emptied again"), w(0.5),
         say(".lab castfail list", "FALLBACK, a lab aid: the table is read back empty"), w(1), say(".gm on", "FALLBACK: GM for the end"),
         say(".bot remove Mago", "the end: Mago logs out"), w(2)]
    st3 = Step("End", "The lab aid is cleared; Mago leaves", a, [E("lab castfail: none", "chat", after="fc", within=4, mn=1, premise=True,
                                                                    quote="the table is empty after `.lab castfail clear`")], control=True)
    add("zg-jeklik-charge-refused", "Jeklik",
        "Zul'Gurub: Jeklik's Charge refused again and again -- the other bat spells keep their times and her melee goes on (J1, the aborted pop)",
        finish(setup, [party, st1, st2, st3]), 200,
        ["Proof for the aborted-pop core change (queue opt-in `dataint2`, delta zg-jeklik-retry): `.lab castfail 14517 24408 out_of_range 6` makes her Charge "
         "(Mago stands in the 10-40 yd window, so it is tried) abort six times. In the C++ a failed Charge sets only its own 2 s timer: Swoop, Pierce Armor and Sonic "
         "Burst come at 8, 9 and 12 s and she swings every update. Rows before the core change: every abort takes the queue's 1 s gap and stops the swing for the update.",
         "The first version (no companion, no castfail) was green on both worlds but proved nothing: no Charge was ever tried. ALONE: no."],
        companion=["Mago"], both=True, triage="the refused Charge tries and the first-cast windows", release=L2_RELEASE, trash_why=TRASH_WHY)


def card_jeklik_charge_nobody():
    """LJ3: her Charge finds nobody 10-40 yd off (the whole party inside 10 yd) and is retried after 2 s, not at every update; once Mago steps out she charges."""
    setup = solo_setup("Setup: a new instance at High Priestess Jeklik, the world proof (W2)", JK_G, JK,
                       pre_out=pre_out_bots(["Mago"]),
                       extra_chk=[entry_check(JK_E, after="ub")])
    party = party_step(["Mago"])
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Jeklik's sight, where Mago joins"), w(4)]
    a += join_acts(["Mago"], role="dps", attack=False)
    a += [say(".bot stay Mago", "the player's own bot command: Mago waits at Pagle's Point"), w(1),
          mark("mc"), lua("return 'mago combat=' .. trtcombat('Mago')", "Mago is out of any fight before the pull"), w(0.5)]
    c = [god_premise("Mago"), near_premise("Mago"),
         E("mago combat=no", "lua", after="mc", within=3, mn=1, premise=True,
           quote="Mago stands out of any fight at Pagle's Point before the pull")]
    st1 = Step("Join", "Mago joins at Pagle's Point and stays there", a, c)
    a = hop_to(JK_G, "One (GM) at Jeklik's spot", wait=2)
    a += pull_boss(JK_E, JK, JK_G)
    a += [say(FB_JK_PULL, "FALLBACK: One (GM) on the platform's floor 17 yd north-west of her home; Jeklik follows him"), w(1.5),
          say(".summon Mago", "FALLBACK: Mago onto One, inside her 10 yd: nobody on her threat list stands 10-40 yd off, her Charge finds no one"), w(1.5),
          say(".bot stay Mago", "the player's own bot command: Mago holds where the summon put him"), w(0.5),
          pick(JK, every=0.5, mx=10), say(".list threat", "FALLBACK, a GM read: Mago on her threat list"), w(1.5),
          lua("return 'mago in melee reach=' .. (CheckInteractDistance(trtpm('Mago'), 2) and 'yes' or 'no')", "Mago stands inside 11 yd of One (and of her)"),
          w(14), mark("so")]
    c = [prem_att(JK_E),
         E("- Player Mago", "chat", after="pw", within=40, mn=1, premise=True,
           quote="Mago is on her threat list: the Charge looks for a victim 10-40 yd off among it"),
         E("mago in melee reach=yes", "lua", after="pw", within=40, mn=1, premise=True,
           quote="Mago stands inside 11 yd of One at the pull spot, so inside her 10 yd: nobody qualifies for the Charge"),
         E("eai by %d on 0 %d 0 aborted" % (JK_E, 1451711), "trace", after="pw", before="se", mn=4, mx=30,
           when=["eai by %d" % JK_E], when_log="trace",
           quote="LJ3, rows (w1): a refusal series exists (Jeklik flies, so who stands 10-40 yd off at the start varies: 4 or more `aborted` pops of event 1451711) and "
                 "it is paced, not at every update: at most 30 in the ~50 s window (every 2.0-2.1 s: 17-18 lines in w1-20261203-164517/165916/171234/172430; an at-every-update retry gives hundreds)"),
         E("%d try no_target" % JK_CHARGE, "trace", after="pw", before="se", mn=4, mx=30,
           when=["%d try no_target" % JK_CHARGE], when_log="trace",
           quote="LJ3, C++ (w2): the refusal series exists (4 or more `try no_target`) and is paced by `Charge_Timer = 2000`: at most 30 in the ~50 s window "
                 "(every 2.0-2.1 s: 17 lines in the w2 runs of 2026-12-03)")]
    a2 = [until("return trtpm('Mago') ~= nil", every=0.5, mx=12, c="Mago is streamed before he is selected"),
          pick("Mago", every=0.5, mx=16), w(1.2), pick("Mago", every=0.2, mx=4), mark("sx"),
          say(".lab walk %g %g %g 60" % (-12315.9, -1356.1, 145.0),
              "FALLBACK, a lab aid: Mago walks 20 yd out from the pull spot, past her 10 yd, into the Charge's 10-40 yd window"),
          pick(JK, every=0.5, mx=16), w(10), mark("se"), say(".lab walk stop", "FALLBACK, a lab aid: the walker stands where it is"), w(2)]
    c += [E("lab_walk", "trace", after="sx", within=15, mn=1, premise=True,
            quote="the lab aid moved Mago (trace lines start/leg)"),
          E("moving 1", "trace", after="sx", within=12, mn=1, premise=True,
            quote="the walker really moved (a trace sample with `moving 1`)")]
    st2 = Step("Nobody 10-40 yd off, then Mago steps out", "Everybody stands inside 10 yd: her Charge is refused and retried every 2 s; then Mago walks out of her 10 yd "
               "(she flies, so a Charge may land before: the card judges the pacing of the refusal series that exists, the empty window is not a verdict)", a + a2, c)
    a = [say(".lab walk stop", "FALLBACK, a lab aid: the walker stands where it is"), w(0.5), say(".gm on", "FALLBACK: GM for the end"),
         say(".bot remove Mago", "the end: Mago logs out"), w(2)]
    st4 = Step("End", "Mago leaves", a, [], control=True)
    add("zg-jeklik-charge-nobody", "Jeklik",
        "Zul'Gurub: Jeklik's Charge finds nobody 10-40 yd off, retries after 2 s, and charges once Mago steps out (LJ3)",
        finish(setup, [party, st1, st2, st4]), 200,
        ["Proof for core spec docs/spec-event-retry-delay.md (command 102 dataint3/dataint4, delta zg-jeklik-retry-delay 20261222120000): the REAL refusal of the "
         "C++ Charge is nobody on the threat list 10-40 yd off (`CastSpellOnNearestVictim`, then `Charge_Timer = 2000`); `.lab castfail` never reaches that path. "
         "The party stays inside 10 yd, then Mago walks out (`.lab walk`). Both worlds judge the PACING of the refusal series that exists (4-30 lines in the ~50 s pull-to-step-out window; Jeklik flies, so a Charge may land before the step-out and the empty window is no verdict): rows count the aborted pops of event 1451711, the "
         "C++ counts `try no_target` (measured 2.0-2.1 s on w2). ALONE: no."],
        companion=["Mago"], both=True, triage="the refused Charge and the step-out", release=L2_RELEASE, trash_why=TRASH_WHY)



def card_jeklik_charge_los():
    """LJ4: a Charge that finds Mago (10-40 yd off, on her list) but is refused for line of sight is not retried early: the next try is her own 15-30 s away (the C++: CastSpellOnNearestVictim ignores the result)."""
    setup = solo_setup("Setup: a new instance at High Priestess Jeklik, the world proof (W2)", JK_G, JK,
                       pre_out=pre_out_bots(["Mago"]),
                       extra_chk=[entry_check(JK_E, after="ub")])
    party = party_step(["Mago"])
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Jeklik's sight, where Mago joins"), w(4)]
    a += join_acts(["Mago"], role="dps", attack=False)
    a += [say(".bot stay Mago", "the player's own bot command: Mago waits at Pagle's Point"), w(1),
          mark("mc"), lua("return 'mago combat=' .. trtcombat('Mago')", "Mago is out of any fight before the pull"), w(0.5)]
    c = [god_premise("Mago"), near_premise("Mago"),
         E("mago combat=no", "lua", after="mc", within=3, mn=1, premise=True,
           quote="Mago stands out of any fight at Pagle's Point before the pull")]
    st1 = Step("Join", "Mago joins at Pagle's Point and stays there", a, c)
    a = hop_to(JK_G, "One (GM) at Jeklik's spot", wait=2)
    a += pull_boss(JK_E, JK, JK_G)
    a += [say(FB_JK_PULL, "FALLBACK: One (GM) on the platform's floor 17 yd north-west of her home; Jeklik follows him"), w(1.5),
          say(".summon Mago", "FALLBACK: Mago onto One, inside her 10 yd, on her threat list"), w(1.5),
          say(".bot stay Mago", "the player's own bot command: Mago holds where the summon put him"), w(0.5),
          pick(JK, every=0.5, mx=10), say(".list threat", "FALLBACK, a GM read: Mago on her threat list"), w(1.5),
          lua("return 'mago in melee reach=' .. (CheckInteractDistance(trtpm('Mago'), 2) and 'yes' or 'no')", "Mago stands inside 11 yd of One (and of her)"),
          w(2), mark("so")]
    c = [prem_att(JK_E),
         E("- Player Mago", "chat", after="pw", within=40, mn=1, premise=True,
           quote="Mago is on her threat list: the Charge looks for a victim 10-40 yd off among it"),
         E("mago in melee reach=yes", "lua", after="pw", within=40, mn=1, premise=True,
           quote="Mago stands inside 11 yd of One at the pull spot, so inside her 10 yd: nobody qualifies for the Charge")]
    a2 = [until("return trtpm('Mago') ~= nil", every=0.5, mx=12, c="Mago is streamed before he is selected"),
          pick("Mago", every=0.5, mx=16), w(1.2), pick("Mago", every=0.2, mx=4), mark("sx"),
          say(".lab walk %g %g %g 60" % (-12289.7, -1366.18, FLOOR.z(309, -12289.7, -1366.18, 145.58, "the 16 yd north spot of her home, out of line of sight (the retired LoS probe's c2)")),
              "FALLBACK, a lab aid: Mago walks to the spot 16 yd north of her home, where he has no line of sight to her home: his distance is 10-40 yd, so he is the Charge's candidate, and the cast is refused"),
          pick(JK, every=0.5, mx=16), w(55), mark("se"), say(".lab walk stop", "FALLBACK, a lab aid: the walker stands where it is"), w(2)]
    c += [E("lab_walk", "trace", after="sx", within=15, mn=1, premise=True,
            quote="the lab aid moved Mago (trace lines start/leg)"),
          E("spell_fail by %d on 0 %d" % (JK_E, JK_CHARGE), "trace", after="sx", within=58, mn=1, premise=True,
            quote="Premise: a real refusal exists: her Charge 24408 found Mago and the cast failed (`spell_fail`, written by both worlds via SendCastResult); without one (the Charge "
                  "landed, or nobody qualified) the run says nothing about LJ4"),
          F("spell_fail by %d on 0 %d" % (JK_E, JK_CHARGE), "trace", anchor="spell_fail by %d on 0 %d" % (JK_E, JK_CHARGE), anchor_log="trace",
            after="sx", plus=0.5, within=9.5,
            quote="LJ4 (boss_jeklik.cpp:234-241 CastSpellOnNearestVictim ignores the cast result: a found target re-arms Charge_Timer = urand(15000, 30000) plus the 1 s gap): "
                  "after the first refused Charge no second try within 10 s. Rows before the delta zg-checked-cast-refusal retried every ~2 s (the aborted pop); "
                  "C++ never did")]
    st2 = Step("A refused Charge", "Mago stands 16 yd north of her home, out of her line of sight, on her threat list: her Charge picks him and is refused; "
               "the next try is her own 15-30 s away, not 2 s", a + a2, c)
    a = [say(".lab walk stop", "FALLBACK, a lab aid: the walker stands where it is"), w(0.5), say(".gm on", "FALLBACK: GM for the end"),
         say(".bot remove Mago", "the end: Mago logs out"), w(2)]
    st4 = Step("End", "Mago leaves", a, [], control=True)
    add("zg-jeklik-charge-los", "Jeklik",
        "Zul'Gurub: Jeklik's Charge at Mago refused for line of sight is not retried early (LJ4)",
        finish(setup, [party, st1, st2, st4]), 200,
        ["Proof for the spec docs/spec-checked-cast-refusal.md (delta zg-checked-cast-refusal 20261223120000: the Charge's pick aborts on nobody, the cast at the remembered unit is unchecked). "
         "A REAL refusal, not `.lab castfail` (rows-only): Mago on her list 10-40 yd off with no line of sight to her home, so the Charge picks him and `Spell::CheckCast` refuses it. "
         "Both worlds are judged on `spell_fail by 14517 on 0 24408` (w2 writes no `cast_try` for the C++ Charge). Hard clause: no second `spell_fail` within 10 s of the first. "
         "Without any refusal the run is nelze (premise): she flies, so line of sight is not guaranteed. Needs the rows delta applied on w1. ALONE: no."],
        companion=["Mago"], both=True, triage="the refused Charge and the next try", release=L2_RELEASE, trash_why=TRASH_WHY)


def card_lab_castfail_hakkar():
    setup = solo_setup("Setup: a new instance at Hakkar 49678, slots 1 and 2 set done", HK_G, HK,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(HK_E, after="ub")])
    party = party_step(["Two"])
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Hakkar's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    a += hop_to(HK_G, "One (GM) back at Hakkar", wait=4)
    a += [say(".debug instancedata 1 3", "FALLBACK, setup: Arlokk's slot done (a GM setup)"),
          say(".debug instancedata 2 3", "FALLBACK, setup: Jeklik's slot done"), w(1)]
    c = [god_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight before the pull")]
    st1 = Step("Join", "Two joins at Pagle's Point; slots 1 and 2 are set done; One (GM) is back beside Hakkar", a, c, control=True)
    a = [mark("fa"), say(".lab castfail %d %d out_of_range 2" % (HK_E, HK_INSANITY),
                         "FALLBACK, a lab aid: Hakkar's next two Cause Insanity attempts are refused as out of range"),
         w(0.5), say(".lab castfail list", "FALLBACK, a lab aid: the table is read back"), w(1),
         mark("pw"), say(".summon Two", "FALLBACK: Two beside One at Hakkar"), w(1.5), say(".bot follow Two"),
         say(".bot attack Two", "the player's own bot command: Two pulls Hakkar"),
         wait_for("wire", att(HK_E), 15, after="pw", c="Hakkar takes Two"),
         w(1), say(".gm off", "One is a player beside Hakkar"), pick(HK), MELEE_ON, w(28)]
    c = [E("lab castfail %d %d out_of_range x2" % (HK_E, HK_INSANITY), "chat", after="fa", within=3, mn=1, premise=True,
           quote="the lab aid took the order"),
         prem_att(HK_E),
         E("lab_castfail by %d %d out_of_range" % (HK_E, HK_INSANITY), "trace", after="fa", within=40, mn=2, mx=2,
           quote="the lab aid forced exactly two refusals of Hakkar's Cause Insanity (the row's two tries)"),
         E("%d try out_of_range" % HK_INSANITY, "trace", after="fa", within=40, mn=2, mx=2, any_=["%d ai out_of_range" % HK_INSANITY],
           quote="H1 (hk:201-218 / 1483435): the refused tries are written as cast tries with the refusal word (rows `try`, C++ module `ai`)"),
         E("%d try ok" % HK_INSANITY, "trace", after="fa", within=40, mn=1, any_=["%d ai ok" % HK_INSANITY],
           quote="H1: a refused Cause Insanity is tried again (rows: the repeat is 500 ms and the cast step aborts on a refusal; C++: the next update) "
                 "and the third try is ok"),
         E("start %d by %d" % (HK_INSANITY, HK_E), "wire", after="fa", within=40, mn=1, mx=1,
           quote="H1: exactly one Cause Insanity reaches the wire, after the refusals: a refused cast leaves nothing behind (no cast, no threat step)"),
         ]
    st2 = Step("Insanity refused", "Two pulls Hakkar: his Cause Insanity is refused twice, then cast once", a, c)
    a = [mark("fc"), say(".lab castfail clear", "FALLBACK, a lab aid: the table is emptied again"), w(0.5),
         say(".lab castfail list", "FALLBACK, a lab aid: the table is read back empty"), w(1), say(".gm on", "FALLBACK: GM for the end"),
         say(".bot remove Two", "the end: Two logs out"), w(2)]
    st3 = Step("End", "The lab aid is cleared; Two leaves", a, [E("lab castfail: none", "chat", after="fc", within=4, mn=1, premise=True,
                                                                  quote="the table is empty after `.lab castfail clear`")], control=True)
    add("zg-lab-castfail-hakkar", "Hakkar",
        "Zul'Gurub: Hakkar's Cause Insanity with two forced refusals -- two refused cast tries, then one cast (`.lab castfail`, H1)",
        finish(setup, [party, st1, st2, st3]), 200,
        ["Layer-1 scene for H1 (the abort path of the rows delta's Cause Insanity event 1483435): `.lab castfail 14834 24327 out_of_range 2` refuses the "
         "first two tries; both worlds write `lab_castfail` and `cast_try ... out_of_range` twice, then a cast try that is ok and exactly one cast on the wire.",
         "Two tanks, One is a player in melee. Cause Insanity picks its target in reach, so the refusals come from the lab aid, not the geometry. ALONE: no."],
        companion=["Two"], both=True, triage="the lab_castfail / cast_try clauses (the tool's own lines)", release=L2_RELEASE, trash_why=TRASH_WHY)


def pull_boss(entry, name, guid, pw="pw", att_text=None, swing=False, mk="a", within=30, wait_after=None):
    # a pathing boss walks off during the setup's reads: One, still an unseen GM, hops to his live spot again right before the pull
    # `guid` None: the boss stands where One is (a brazier's own summon, no creature row to hop to)
    # `att_text`: the pull's own line where the rows send no attack start (Ayamiss's pack, row 1536931 step 3 sends SET_MELEE_ATTACK 0)
    # `swing`: One starts his real auto-attack (a held melee alone keeps the position but never swings: 0 threat)
    # a second pull can come from another map: a `.gm off` said while the loading screen is still up is dropped by the server
    out = (hop_to(guid, "One beside the boss again, where he stands now", wait=1 if pw == "pw" else 3) if guid is not None else []) + [
        mark(pw), say(".gm off", "One is a player beside the boss"), w(1), say(".gm visible on"), w(0.5),
        wait_for("wire", att_text or att(entry), within, after=(wait_after or pw), mk=mk, c="his sight takes the player; the mark is his attack start"),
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


def push_to(name, pct, mk=None, dmg=30000, coarse=None, pre=None, flat=False):
    """His health to below `pct` by GM hits (the spell form), a hit a second. `coarse` = (hit, pct): a bigger hit first, down to that
    percent. When `coarse` is set, its stop must be at least the target plus one coarse hit (100 * hit / max hp) and a margin, so the
    fine loop starts above the target. `pre`: a mark before the first hit. A phase line comes at the crossing, a hit or two before the
    loop's own read says so, so a phase is read from `pre`, never from the loop's mark."""
    n = esc(name)
    hit = GM_HIT_FLAT if flat else GM_HIT
    acts = [mark(pre)] if pre else []
    acts.append(pick(name, every=0.5, mx=16))
    if coarse:
        acts.append(until("return trtpct('%s') < %g" % (n, coarse[1]), every=1, mx=40, sayc=hit % coarse[0], face=True,
                          c="FALLBACK: a GM hit of %d, a second, down to %g %% (the setup of the phase)" % (coarse[0], coarse[1])))
    acts.append(until("return trtpct('%s') < %g" % (n, pct), every=1, mx=90, mk=mk, sayc=hit % dmg, face=True,
                      c="FALLBACK: a GM hit of %d, a second, until his health is below %g %% (the setup of the phase)" % (dmg, pct)))
    return acts


def kill_to_death(name, mk=None):
    n = esc(name)
    return until("return trtdead('%s')" % n, every=1, mx=40, mk=mk, sayc=GM_KILL, face=True,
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


def join_acts(names, role="dps", extra=None, attack=True, tag="", summon=False, summon_mx=6):
    """The bots come in: add, group, revive, role, wait for them beside One, then the player's own attack command. `tag`: a second
    join in one card needs its own marks (`pt`, `gd_<name>`, `nr` would else be set twice)."""
    a = []
    for n in names:
        a += [say(".bot add %s" % n, "FALLBACK: the bot logs in and follows One"), w(1)]
    for n in names:
        a += [say(".bot invite %s" % n, "FALLBACK: the group again, a new bind"), w(2)]
    # `.bot invite` makes a party; a raid map takes a non-GM player only in a raid group (MapManager::CanPlayerEnter), else the bot's summon is rejected
    a += [until("if GetNumRaidMembers() > 0 then return true end if GetNumPartyMembers() > 0 then ConvertToRaid() end return false", every=1, mx=20,
                mk="rz" + tag, c="FALLBACK: the party becomes a raid, so the bots may enter the raid map; asked again each second until the raid stands, "
                "since the bot joins the group a few seconds after .partybot load and a ConvertToRaid before that does nothing (zg-berserker the lab notes run 3: raid asked 5 s after the load, Two's own summons rejected for 28 s)"), w(2)]
    a += [mark("pt" + tag)]
    for n in names:
        a += [say(".revive %s" % n, "FALLBACK"), w(0.5),
              say(".bot role %s %s" % (n, role.get(n, "dps") if isinstance(role, dict) else role), "FALLBACK: the bot's role"), w(0.5)]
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
    for n in names if summon else []:
        a += [until("local u = trtpm('%s') return u ~= nil and CheckInteractDistance(u, 4) == 1" % n, every=5, mx=summon_mx, sayc=".summon %s" % n,
                    c="FALLBACK, a GM summon (works in combat): %s onto One's spot until he stands within 30 yd, one summon every 5 s: a burst of one a second restarts his map transfer each time and he never lands (zg-berserker the lab notes run 3: 28 summons, never near; TeleportTo of Namego)" % n)]
    for n in names if summon else []:
        # q358 w1: the twins killed the bot on his arrival (`I am dead`, every attack order refused): revived and made a god again after the summon
        a += [say(".revive %s" % n, "FALLBACK: %s alive again (the bot may have died on the summon)" % n), w(1),
              lua("ClearTarget() TargetByName('%s', true) return 'god2 pick %s'" % (n, n), "FALLBACK: %s is selected again" % n), w(0.7),
              until("if UnitName('target') ~= '%s' then ClearTarget() TargetByName('%s', true) return false end SendChatMessage('.god on','SAY') return true" % (n, n),
                    every=0.5, mx=6, c="FALLBACK: %s is god again after the revive" % n), w(1),
              until("local u = trtpm('%s') return u ~= nil and CheckInteractDistance(u, 4) == 1" % n, every=5, mx=summon_mx, sayc=".summon %s" % n,
                    c="FALLBACK, a GM summon: %s onto One's spot again until he stands within 30 yd (q360 w1: near=no right after the revive)" % n), w(1)]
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
ZG_STREET = FLOOR.go(0, -11885, -1236, 85.14, "the old ZG cards' exit hop: leaves any instance, on the floor (was z 115: One dropped 29.9 yd)")
ZG_JOIN = ".go xyz -11690 -1760 12 309"  # Pagle's Point inside the instance, out of every boss's sight (b221)
UNBIND = ".instance unbind all"
GM_HIT = ".damage %d 1 585"  # a GM hit in the spell form
GM_HIT_FLAT = ".damage %d"  # a GM hit without a school: DealDamage directly (the spell form does nothing on the friendly bot Two)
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

LUA_BASE = (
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
    "function trtbuff(id) for i = 1, 40 do local _, _, _, _, _, _, _, _, _, sid = UnitBuff('target', i) if sid == id then return true end end return false end ")


# ZG_LUA: the base helpers plus the `.gps` parse (the system reply), the party/raid unit by name, its combat state, its
# power type, and a distance to any point (the ZG cards read a boss's distance from where One stands).
ZG_LUA = (LUA_BASE +
    "function trtgps() if not trtGF then trtGF = CreateFrame('Frame') trtGF:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtGF:SetScript('OnEvent', function() "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end end) end return 'gps watch' end "
    "function trtunit(n) for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == n then return 'party' .. i end end "
    "for i = 1, 40 do local u = 'raid' .. i if UnitExists(u) and UnitName(u) == n then return u end end return nil end "
    "function trtcombat(n) local u = trtunit(n) if not u then return 'none' end "
    "return (UnitAffectingCombat(u) and 'yes' or 'no') end "
    "function trtpt(n) local u = trtunit(n) if not u then return -1 end return UnitPowerType(u) end "
    "function trtdistto(x, y) if not (trtGX and trtGY) then return -1 end return math.sqrt((trtGX - x) ^ 2 + (trtGY - y) ^ 2) end "
    "return 'helpers'")

# THREAT_LUA: the `.list threat` parse of ML13. A CHAT_MSG_SYSTEM watcher stores, per line with a party name, the number before ` - `;
# `trtthr(name)` answers it, nil when no line named him. The line shape is UNSOURCED beyond the Buru clause's `e+06 - Player`
# (aq20_cards.py:2818): value, ` - `, `Player`, then the name.
THREAT_LUA = ("function trtthr0() trtTH = {} if not trtTF then trtTF = CreateFrame('Frame') trtTF:RegisterEvent('CHAT_MSG_SYSTEM') "
              "trtTF:SetScript('OnEvent', function() local s = tostring(arg1) "
              "local _, _, v, n = string.find(s, '([%d%.e%+%-]+) %- Player (%a+)') "
              "if v and n then trtTH[n] = tonumber(v) end end) end trtTH = {} return 'threat watch' end "
              "function trtthr(n) return trtTH and trtTH[n] end")

# EVENT_LUA: the `.event list` reply parse for the Edge of Madness clock. The reply names only the active events
# (`Hgameevent:N|h`), so a fresh read is the lines heard since the last save. trtevsave() stores 29-32 in trtEV and clears the
# buffer; trtevnone() answers whether the latest reply named none of 29-32; trtevrestore() says `.event start/stop N` back to trtEV.
EVENT_LUA = ("trtEVEN = {} "
             "if not trtEF then trtEF = CreateFrame('Frame') trtEF:RegisterEvent('CHAT_MSG_SYSTEM') "
             "trtEF:SetScript('OnEvent', function() local s = tostring(arg1) "
             "local _, _, n = string.find(s, 'Hgameevent:(%d+)|h') "
             "if n then trtEVEN[tonumber(n)] = true end end) end "
             "function trtevsave() local t = trtEVEN or {} trtEV = {} local out = '' "
             "for n = 29, 32 do trtEV[n] = t[n] and true or false "
             "out = out .. (out == '' and '' or ' ') .. n .. ':' .. (trtEV[n] and 'x' or '-') end "
             "trtEVEN = {} return 'ev saved=' .. out end "
             "function trtevnone() local t = trtEVEN or {} "
             "for n = 29, 32 do if t[n] then return 'ev none=no' end end return 'ev none=yes' end "
             "function trtevrestore() local out = '' "
             "for n = 29, 32 do local on = (trtEV and trtEV[n]) and true or false "
             "out = out .. (out == '' and '' or ' ') .. n .. ':' .. (on and 'x' or '-') "
             "if on then SendChatMessage('.event start ' .. n, 'SAY') else SendChatMessage('.event stop ' .. n, 'SAY') end end "
             "return 'ev restored=' .. out end "
             "return 'event helpers'")

ZG_WORLD_TXT = ("ONE CARD, RUN TWICE: on a C++ world (C++ run: w2, mod-zulgurub loaded: the boss, trash and instance scripts) and on a rows "
                "world (rows run: w1, the module not loaded: the rows package of Zul'Gurub); WINLIMIT: the Windows lab only. The world picks the "
                "mode; the card neither cleans nor switches it. The Setup records the world: W2 (`.npc aiinfo` at the card's unit says the module's "
                "class where the module runs and CreatureEventAI where the rows do). Quote keys: SHEET section 1 row ids (VX Venoxis, JK Jeklik, "
                "ML Mar'li, T trash).")

TRASH_WHY = ("the card plays in a fresh instance at its subject (a hop lands there); the Setup does only its subject and nothing is cleared: the party "
             "is god, and no window reads an entry but the card's own or one its pack or the boss summons")


def lead_note():
    return ("Lead faction: One: SHEET 4 counts Zul'Gurub as neutral (Zandalar) content, the old cards ran One (lead One).")


GOD_OFF = ("the card judges a wipe: the lead dies (`.die`) so the boss evades; the card puts god mode back on and raises him")


def slot_read(n, mk, v, quote, tl=None, t=None, premise=False):
    acts = [mark(mk), say(".debug instancedata %d" % n, "FALLBACK, a GM read: instance slot %d" % n), w(1.5)]
    chk = E("Instance data %d = %d" % (n, v), "chat", after=mk, within=5, mn=1, quote=quote, premise=premise)
    if tl is not None:
        tl.do(t, acts)
    return acts, chk


def slot_reads(ns, v, quote):
    """The Setup's control reads: every slot in `ns` at `v`, each with its own mark `p<N>`."""
    acts, chk = [], []
    for n in ns:
        a, c = slot_read(n, "p%d" % n, v, quote, premise=True)
        acts += a
        chk.append(c)
    return acts, chk


def gm_kill(name, mk=None, c=None):
    """One unit of the name killed: a GM hit over its health, said on a fresh selection."""
    return until("return trtkn('%s', '%s')" % (esc(name), GM_KILL), every=0.6, mx=60, mk=mk,
                 c=c or "FALLBACK: one %s killed by one GM hit (one tick selects, the next hits): the raid's damage" % name)


def kill_neighbours(pairs, mk="c0"):
    """A pack cleared one neighbour at a time, as a GM: hop onto the spawn, clear the pick, one GM hit over its health."""
    a = [mark(mk)]
    for guid, name in pairs:
        a += hop_to(guid, "One (GM) on neighbour %d" % guid, wait=2) + [CLEAR, gm_kill(name, mk="k%d" % guid), w(1.5), CLEAR]
    return a


def dies_premises(mk, counts):
    """The neighbours' deaths, from the combat log: without them the pull is not the subject alone."""
    return [E("%s dies" % n, "combat", after=mk, within=120, mn=c, premise=True,
              quote="the neighbour %s was killed before the pull; otherwise the pull is not the subject alone" % n)
            for n, c in counts]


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


SEL_NAME = "Frog"
SEL_G = 49028  # the Frog, entry 13321 (230 "Quieter source": ZG map 309 -11600.7 -1403.8 z 67.7, no wanderer within 45 yd in the DB)

# ---------------------------------------------------------------- Venoxis
VX_E = 14507
VX = "High Priest Venoxis"
VX_G = 49194
COBRA_E = 11373  # the four Razzashi Cobras, guids 49195-49198 (as_rows:549-552)
SERPENT_E = 14884  # the Parasitic Serpent (vx:279 / as_rows:577)
VX_NOVA = 23858
VX_DISPEL = 23859
VX_HFIRE = 23860
VX_RENEW = 23895
VX_HWRATH = 23979
VX_SNAKE = 23849
VX_THRASH = 3391
VX_CLOUD = 23861
VX_SPIT = 23862
VX_FRENZY = 8269
VX_PARA = 23865
VX_SLOT = 3  # TYPE_VENOXIS (as_rows:545 `37, 3, 1`)
VX_YELL = "coils of hate unfurl"  # text 309102 (as_rows:276)
VX_DEATH = "at lassst"  # text 309101 (as_rows:275); the C++ -1309001 is not read here
VX_PUSH = 20000  # the old a25w1 `.damage 20000`


def card_venoxis():
    setup = solo_setup("Setup: a new instance at High Priest Venoxis, the world proof (W2)", VX_G, VX,
                       extra_chk=[entry_check(VX_E, after="ub"),
                                  E("seen %d hp" % COBRA_E, "wire", after="ub", within=60, mn=4, premise=True,
                                    quote="VX14 premise: his four Razzashi Cobras 11373 (guids 49195-49198, as_rows:549-552) stand in "
                                          "the new instance; otherwise their despawn and return at the wipe cannot be judged")])
    # ---- VX1-VX7: the troll phase, 43 s from the attack start
    tl = TL("trtA", "v", anchor=(att(VX_E), "wire", "pw"))
    a1, c1 = slot_read(VX_SLOT, "v1s", 1,
                       "VX1 (`vx:124-128` / 1450701, `37, 3, 1`): the aggro writes slot 3 = 1; read 5 s in", tl, 5)
    c = [prem_att(VX_E), c1,
         W(tl, starts(VX_NOVA, VX_E), 6.5, 12.5,
           "VX2 (`vx:204-210` / 1450711 7500): the first Holy Nova starts at 7.5 s; the next is 14-16 s later, so exactly one in this window",
           mn=1, mx=1),
         W(tl, starts(VX_NOVA, VX_E), 24.5, 31.5,
           "VX2 (`vx:204-210` / 1450711 14000-16000): the second Holy Nova, 14-16 s after the first; the C++ freezes his timers through "
           "each 3.5 s Holy Fire cast (`vx:178`), so the window counts that freeze (C++ at 28.9 s)",
           mn=1, mx=1),
         W(tl, "start %d by %d at player" % (VX_HFIRE, VX_E), 9, 16,
           "VX4 (`vx:220-226` / 1450713 target type 1): Holy Fire on his victim (One is the only attacker), first at 10 s; the next "
           "is >= 18 s later", mn=1, mx=1),
         W(tl, "start %d by %d at player" % (VX_HWRATH, VX_E), 36, 43,
           "VX6 (`vx:236-242` / 1450715 30000): Holy Wrath on his victim, first at 30 s plus the frozen Holy Fire casts (C++ at 40.2 s); "
           "the next is >= 45 s later", mn=1, mx=1),
         W(tl, starts(VX_RENEW, VX_E), 36.5, 44,
           "VX5 (`vx:228-234` / 1450714 30500): Renew on himself first at 30.5 s plus the frozen Holy Fire casts (C++ at 40.7 s); the "
           "next is >= 50.5 s later", mn=1, mx=1),
         W(tl, "aura+ %d %d" % (VX_E, VX_RENEW), 36.5, 46,
           "VX5 (`vx:228-234` / 1450714 target 0 = self): the Renew aura on him, the card's own read of the self cast", mn=1),
         FW(tl, starts(VX_CLOUD, VX_E), 0, 46,
            "VX7 (`vx:244-289` / 1450721 inverse phase mask 1): no Poison Cloud in the troll phase; the snake timers run only in phase 2"),
         FW(tl, starts(VX_SPIT, VX_E), 0, 46,
            "VX7 (`vx:244-289` / 1450723 phase mask 2): no Venom Spit in the troll phase; the snake timers run only in phase 2"),
         F(VX_YELL, "chat", after="pw", before=tl.m(46), premise=True,
           quote="he did not cross 50 % in the troll phase (slot 3's reply is the chat line in the window); otherwise this step's spell "
                 "windows are the snake's")]
    a = pull_boss(VX_E, VX, VX_G)
    tl.do(46, [])
    a += tl.acts()
    st1 = Step("Troll", "One pulls Venoxis as a player and holds melee (no swing) for 46 s: Holy Nova, Holy Fire, Holy Wrath, Renew "
               "on his timers, slot 3 in progress, no snake spell. VX3 (`vx:212-218` / 1450712 35000, Dispel Magic 23859) is not "
               "readable: a self-dispel with nothing to dispel is refused before any packet, and neither world cast it", a, c)
    # ---- VX7-VX12: the snake phase, 16 s from the Snake Form aura (the snake timers start only in phase 2)
    tl2 = TL("trtS", "n", anchor=("aura+ %d %d" % (VX_E, VX_SNAKE), "wire", "pp"))
    c = [E(VX_YELL, "chat", after="pp", within=25, mn=1, mx=1,
           quote="VX7 (`vx:189-199` / 1450705 step 0, text 309102): the transform yell, once"),
         E("aura+ %d %d" % (VX_E, VX_SNAKE), "wire", after="pp", within=25, mn=1,
           quote="VX7 (`vx:189-199` / 1450705 step 2): Snake Form 23849 on him"),
         E("scale %d 1.40 -> 2.80" % VX_E, "wire", after="pp", within=25, mn=1,
           quote="VX7 (`vx:189-199` / 1450705 step 4): his size changes at the transform, from his default 1.40 (C++ "
                 "`m_fDefaultSize * 2`) to 2.80 (the first run's w2 line; the rows' 2.0 is a rows defect)"),
         W(tl2, starts(VX_CLOUD, VX_E), 0.5, 5,
           "VX8 (`vx:248-254` / 1450721 2000): Poison Cloud first at 2 s; the next is >= 9 s later", mn=1, mx=1),
         W(tl2, starts(VX_THRASH, VX_E), 3.5, 9,
           "VX9 (`vx:256-262` / 1450722 5000): Thrash first at 5 s; the next is >= 15 s later", mn=1, mx=1),
         E("extra attacks through Thrash", "combat", after="sn", before=tl2.m(16), mn=1,
           quote="VX9 (`vx:256-262`): the combat log's extra-attacks line (SMSG_SPELLLOGEXECUTE from EffectAddExtraAttacks is not a "
                 "wire line kind, cpp-rm1-GO-review.md:171)"),
         W(tl2, "start %d by %d at player" % (VX_SPIT, VX_E), 4, 10,
           "VX10 (`vx:264-271` / 1450723 5500): Venom Spit at a random attacker (One is the only one), first at 5.5 s; the next is "
           ">= 20.5 s later", mn=1, mx=1),
         W(tl2, "start %d by %d at player" % (VX_PARA, VX_E), 8.5, 14,
           "VX11 (`vx:273-288` / 1450724 10000): Parasitic Serpent at 10 s; the next at 20 s is outside", mn=1, mx=1),
         W(tl2, "seen %d hp" % SERPENT_E, 8.5, 16,
           "VX11 (`vx:273-288` / 1450724 step 2): the serpent 14884 is summoned", mn=1),
         W(tl2, "target %d -> player" % SERPENT_E, 8.5, 16,
           "VX11 (`vx:273-288` / 1450724 step 2 target 31): the serpent is set on the remembered attacker, One", mn=1),
         FW(tl2, starts(VX_NOVA, VX_E), 0, 16,
            "VX7 (`vx:201` / 1450711 phase mask 2): no Holy Nova in the snake phase; the phase-1 timers run only in `!m_bPhaseTwo`"),
         FW(tl2, starts(VX_HFIRE, VX_E), 0, 16,
            "VX7 (`vx:220-226` / 1450713 phase mask 2): no Holy Fire in the snake phase"),
         F("aura+ %d %d" % (VX_E, VX_FRENZY), "wire", after="pp", before=tl2.m(16),
           quote="VX12 (`vx:291-296` / 1450706 HP 19): no Frenzy above 20 % (he is at <= 45 % and > 20 % through the step)")]
    a = push_to(VX, 45, mk="p45", dmg=VX_PUSH, pre="pp") + [
        wait_for("wire", "aura+ %d %d" % (VX_E, VX_SNAKE), 20, after="pp", mk="sn",
                 c="the snake form's aura: phase 2's clock starts here"),
        stamp("trtS")] + rehold(VX)
    tl2.do(16, [])
    a += tl2.acts()
    st2 = Step("Snake", "One pushes Venoxis under 50 %: the yell, Snake Form 23849, twice his size; then 16 s of the snake: Poison "
               "Cloud, Thrash, Venom Spit, a Parasitic Serpent on One, no troll spell", a, c)
    # ---- VX12: Frenzy at the < 20 % crossing
    a = push_to(VX, 15, mk="p15", dmg=VX_PUSH, pre="pf") + [w(1.5), mark("pfe"), w(4), mark("pfe2")]
    c = [E(starts(VX_FRENZY, VX_E), "wire", after="pf", before="pfe2", mn=1, mx=1,
           quote="VX12 (`vx:291-296` / 1450706 HP 19, non-repeatable: flags 8 has no REPEATABLE bit): the Frenzy cast once as his "
                 "health crosses 20 %"),
         E("aura+ %d %d" % (VX_E, VX_FRENZY), "wire", after="pf", before="pfe2", mn=1,
           quote="VX12: the aura on him, the card's own read of the Frenzy")]
    st3 = Step("Frenzy", "One pushes Venoxis under 20 %: Frenzy 8269 lands on him", a, c)
    # ---- VX14/VX15: the wipe -- the evade, the cobras gone and home, the serpents and the own size
    # one cobra is killed before the wipe: a live cobra that evades looks the same on the wire as one that is despawned and
    # respawned inside one visibility tick, a dead one stands up again only when the reset brings it back
    a = stop_melee() + [gm_kill("Razzashi Cobra", mk="kc", c="FALLBACK: one Razzashi Cobra killed by one GM hit before the "
                                "wipe: the reset has a dead cobra to bring back"), w(1)] + die_acts("gd", "wp") + up_acts(10)
    acts, ws = slot_read(VX_SLOT, "ws", 0, "VX14 (`vx:156-157` / 1450703 step 4, `37, 3, 0`): home; slot 3 not started")
    a += acts + gps_probe("wz") + [w(3), mark("wend")]
    c = [god_check("gd")] + die_checks("gd", VX_E, VX, "ws") + [
        E("hp- 11373 0/", "wire", after="kc", before="gd", mn=1, premise=True,
          quote="one Razzashi Cobra is dead before the wipe; otherwise cannot judge"),
        E("hp+ 11373 ", "wire", after="gd", within=45, mn=1, any_=["hp+ 11373 ", "seen 11373 hp "],
          quote="VX14 (`vx:130-158` / 1450702 step 0 generic 3090001, 1450703 steps 0-3): the evade despawns the cobras and "
                "the dead one stands again"),
        E("gone %d " % SERPENT_E, "wire", after="wp", within=30, mn=1,
          quote="VX15 (`vx:114-121` / 1450702 step 1): the parasitic serpents are removed by the reset"),
        F("seen %d hp" % SERPENT_E, "wire", after="ws", before="wend",
          quote="VX15: none comes back after the reset"),
        E("-> 1.40 [0xf1300038ab00c02a]", "wire", after="gd", within=30, mn=1,
          quote="VX15 (`vx:110` / 1450703 step 5): his own size again, 1.40 (the C++ default; the reset lands at the death, before the "
                "`.die` mark)"),
        ws]
    st4 = Step("Wipe", "One dies: Venoxis evades; his cobras despawn and come back, the serpent is gone, his size is his own, slot 3 "
               "is not started", a, c)
    # ---- VX16: his death -- the yell, the triggered Poison Cloud, slot 3 done
    a = hop_to(VX_G, "One beside Venoxis at his spawn again", wait=2) + [
        say(".gm off", "One is a player beside Venoxis"), w(1), say(".gm visible on"), w(0.5),
        gm_kill(VX, mk="dd", c="FALLBACK: one GM hit over his whole health (the raid's damage; the death is read)"), w(2)]
    acts, ds = slot_read(VX_SLOT, "ds", 3, "VX16 (`vx:160-172` / 1450704 step 2): slot 3 done (`37, 3, 3`)")
    a += acts
    c = [E("hp- %d 0/" % VX_E, "wire", after="dd", within=10, mn=1, premise=True,
           quote="he died (the raid's damage, `.damage`); the yell, the Poison Cloud and slot 3 are read from the marks around it"),
         E(VX_DEATH, "chat", after="dd", within=10, mn=1, mx=1,
           quote="VX16 (`vx:160-172` / 1450704 step 0, text 309101): the death yell, once"),
         E("spell %d by %d" % (VX_CLOUD, VX_E), "wire", after="dd", within=6, mn=1,
           quote="VX16 (`vx:160-172` / 1450704 step 1, cast flags 2): Poison Cloud cast at his death, triggered: a `spell` line, not a "
                 "`start`"),
         ds]
    st5 = Step("Death", "One kills Venoxis: his death yell, Poison Cloud, slot 3 done", a, c)
    add("zg-venoxis", "Venoxis",
        "Zul'Gurub: High Priest Venoxis -- the troll spells, the snake at 50 %, Frenzy at 20 %, the wipe's reset, his death "
        "(VX1-VX12, VX14-VX16)",
        finish(setup, [st1, st2, st3, st4, st5]), 230,
        ["Measures W2, VX1-VX12, VX14-VX16: slot 3 in progress; the troll spells on their timers (Holy Nova, Holy Fire and Holy "
         "Wrath on One, Renew on himself, Dispel Magic); the snake at 50 % (the yell, Snake Form 23849, his size) and its spells "
         "(Poison Cloud, Thrash with its extra attacks, Venom Spit, a Parasitic Serpent set on One); Frenzy at 20 %; the wipe's evade "
         "and reset (cobras despawned and back, serpent gone, own size, slot 3 not started); his death (yell, Poison Cloud, slot 3 done).",
         "One holds melee without swinging, so his health moves only by the GM pushes (20000 a hit, the old a25w1 value); the phase "
         "windows are counted from the attack start (troll) and from the Snake Form aura (snake: the snake timers start only in phase 2 "
         "on both worlds).",
         "VX13 (the height leash) is E: no route out of the z 27-43 band. VX3 (Dispel Magic 23859) is E: a self-dispel with nothing "
         "to dispel is refused before any packet.",
         "D1 (HP 49 vs < 50, 19 vs < 20): the pushes go to 45 % and 15 %, under both."],
        god_off="the card judges a wipe (VX14, VX15): the lead dies (`.die`) so Venoxis evades and resets; the card puts god mode "
                "back on and raises him",
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Thekal
TK_E = 14599  # NPC_THEKAL (zulgurub.h:21); 14509 is the tiger (tk:361)
TIGER_E = 14509
TK = "High Priest Thekal"
TK_G = 49310  # base creature (49310, 14599, map 309); old a25e5 `.go creature 49310`
LK_E = 11347
LK = "Zealot Lor'Khan"
LK_G = 49314  # base creature (49314, 11347), beside 49310
ZA_E = 11348
ZA = "Zealot Zath"  # the name is UNSOURCED: no card selects Zath by name before this one
ZA_G = 49313  # base creature (49313, 11348)
TK_SLOT, ZA_SLOT, LK_SLOT = 6, 7, 8  # zulgurub.h; old a25e5 `.debug instancedata 6/7/8`
TK_CLEAVE = 22859
TK_SILENCE = 22666
TK_RAISE = 24173
RAISE_VISUAL = 20770
LK_SHIELD = 25020
LK_BLOODLUST = 24185
LK_HEAL = 24208
LK_DISARM = 22691
ZA_SWEEP = 18765
ZA_STRIKE = 15667
ZA_GOUGE = 24698
ZA_BLIND = 21060
TK_TIGER_FORM = 24169  # SPELL_TIGER_FORM, cast at the transform (tk:351-366)
TK_NO_RAISE = 10000  # the no-raiser wait before the tiger (tk:146-150)
GUARD_E = 15068  # NPC_TIGER: the Zulian Guardian, two of them (tk:44, :409-420)
TK_CHARGE = 24408  # the tiger's Charge (tk:477-490)
TK_FRENZY = 24185  # the tiger's Frenzy, every 30 s (tk:497-503)
TK_PUNCH = 24189  # Force Punch, triggered (tk:505-511)
TK_ENRAGE = 8269  # Enrage below 11 % (tk:513-517)
TK_YELL = "fill me with your RAGE"  # 309409 / -1309009 (tk:381-388)
TK_DEATH_YELL = "Hakkar binds me no more"  # 309410 / -1309010 (tk:317-336)
TK_POWER = 24693  # Hakkar Power Down at the real death (1459901)


def card_thekal():
    setup = solo_setup("Setup: a new instance at High Priest Thekal 49310, the world proof (W2)", TK_G, TK,
                       pre_out=pre_out_bots(["Mago"]),
                       extra_chk=[entry_check(TK_E, after="ub"), entry_check(LK_E, after="ub"),
                                  entry_check(ZA_E, after="ub")])
    party = party_step(["Mago"])
    # ---- TK1: Mago joins at Pagle's Point, out of the priests' sight; One is no caster
    a = hop_to(TK_G, "One (GM) at Thekal's spot, where Mago joins", wait=2)
    a += [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of the priests' sight, where Mago joins"), w(4)]
    a += join_acts(["Mago"], role="dps", attack=False)
    a += [say(".bot stay Mago", "the player's own bot command: Mago waits at Pagle's Point"), w(1),
          mark("mc"), lua("return 'mago combat=' .. trtcombat('Mago')", "Mago is out of any fight before the pull"), w(0.5),
          lua("return 'one caster=' .. ((UnitPowerType('player') == 0) and 'yes' or 'no')",
              "One's power type: mana = a caster for the Silence pick"), w(0.5)]
    c = [god_premise("Mago"), near_premise("Mago"),
         E("mago combat=no", "lua", after="mc", within=3, mn=1, premise=True,
           quote="Mago stands out of any fight at Pagle's Point before the pull; otherwise TK5's bystander cannot be judged"),
         E("one caster=no", "lua", after="mc", within=3, mn=1, premise=True,
           quote="One is no caster (no mana); otherwise the Silence has two candidates and TK9 is not one pick")]
    st1 = Step("Join", "Mago joins at Pagle's Point, out of the priests' sight, and stays there; One is no caster", a, c, control=True)
    # ---- TK1, TK8, TK9, TK17-TK22, TK25, TK26: the pull -- the joint aggro, slots 6-8, the first timers of the three
    tl = TL("trtA", "t", anchor=(att(TK_E), "wire", "pw"))
    a = pull_boss(TK_E, TK, TK_G)
    a += [say(".summon Mago", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
          say(".bot follow Mago", "the player's own bot command: Mago follows One again"), w(0.5),
          say(".bot attack Mago", "the player's own bot command: Mago attacks One's target"), w(0.5),
          CLEAR, pick("Mago"), w(0.3),
          say(".freeze Mago", "FALLBACK, a GM line: Mago takes no action from here, before Zath's 5 s Blind: a bot that Blinks away "
              "when the pack turns on him leaves Lor'Khan running at his one 6 s Disarm try"), w(0.3),
          mark("mn"), lua(NEAR % ("Mago", "Mago"), "Mago beside One after the summon"), w(0.5)]
    slot_chk = []
    # the slot marks are `sl6`-`sl8`: the step marks are `s1`-`s6` (a mark is set once)
    for n, mk, quote in ((TK_SLOT, "sl6", "TK1 (tk:381-388 / 1459933): Thekal's slot in progress at the aggro"),
                         (ZA_SLOT, "sl7", "TK26 (tk:125-130 / 1134832): Zath's slot in progress at the aggro"),
                         (LK_SLOT, "sl8", "TK26 (1134732): Lor'Khan's slot in progress at the aggro")):
        _, chk = slot_read(n, mk, 1, quote, tl, 31)
        slot_chk.append(chk)
    c = [prem_att(TK_E),
         E("attack start by 11347 on player [", "wire", after="pw", within=6, mn=1,
           quote="TK1 (tk:196-211 EnterCombat -> all three AttackStart(who) / 1459933 -> 3091085): Lor'Khan takes One at once"),
         E("attack start by 11348 on player [", "wire", after="pw", within=6, mn=1,
           quote="TK1 (tk:196-211 / 1459933 -> 3091085): Zath takes One at once")] + slot_chk + [
         E("party=Mago near=yes", "lua", after="mn", within=3, premise=True,
           quote="Mago within 28 yd: inside the Silence's 0-40 yd pick tk:469"),
         W(tl, "aura+ %d %d" % (LK_E, LK_SHIELD), 0, 4,
           "TK17 (tk:583-589 / 1134733 1000): Lightning Shield first at 1 s", mn=1),
         W(tl, starts(TK_CLEAVE, TK_E), 3, 8,
           "TK8 (tk:457-466 / 1459937): Mortal Cleave first at 4 s; the next is >= 19 s later", mn=1, mx=1),
         W(tl, starts(ZA_BLIND, ZA_E), 4, 9,
           "TK25 (tk:720-726 / 1134837 5000): Blind first at 5 s", mn=1, mx=1),
         W(tl, starts(LK_DISARM, LK_E), 5, 32,
           "TK20 (tk:618-621 / rows): Disarm at 6 s on the victim in reach; when the Blind moves the victim away the C++ resets the "
           "timer anyway and the next comes 15-25 s later", mn=1, mx=2),
         W(tl, "%d try" % ZA_STRIKE, 7, 12,
           "TK22 (tk:689-695 / 1134834 8000): Zath's Sinister Strike is tried at 8 s whatever its result (ok on the victim in reach, a refusal when "
           "Mago's Blink has put the victim out of reach): the `cast_try` line (rows `try`, C++ `ai`) is one clause for both branches; the "
           "timer is re-armed 8-16 s either way", log="trace", mn=1, any_=["%d ai" % ZA_STRIKE]),
         W(tl, "start %d by %d at player-" % (TK_SILENCE, TK_E), 8, 16,
           "TK9 (tk:467-476 `CastSpellOnHostileCasterInRange` / 1459938 CONDITION_IS_CASTER 105): Silence on the caster within "
           "40 yd, Mago; first at 9 s, retried every 2 s until a caster stands in range", mn=1),
         FW(tl, "start %d by %d at player [" % (TK_SILENCE, TK_E), 0, 40, "TK9: never on One (no caster)"),
         E("attack start by %d on player [" % ZA_E, "wire", after="cs10", within=3, mn=1, premise=True,
           quote="Zath is on One right after the `.combatstop Mago` (the C++ world shows one same-millisecond start on Mago first, then One; the rows world shows none); otherwise its positive cast at the "
                 "frozen, school-immune Mago fails (Spell.cpp:5906-5908) and tk:685 re-arms it 22-26 s"),
         W(tl, "aura+ %d %d" % (ZA_E, ZA_SWEEP), 12, 17,
           "TK21 (tk:681-687 / 1134833 13000): Sweeping Strikes first at 13 s", mn=1),
         W(tl, "start %d by %d at %d [" % (LK_BLOODLUST, LK_E, LK_E), 15, 20,
           "TK18 (tk:591-597 / 1134734 16000): Bloodlust on himself first at 16 s", mn=1)]
    # the pull's hold is already on; a second `melee = true` in one step is refused (card-parse), so the pick is re-held
    a += [pick(TK, every=0.5, mx=16), w(0.5), FACE]
    tl.do(9.5, [SELF, w(0.3),
                say(".unaura %d" % ZA_BLIND, "FALLBACK, a GM line: One shakes off Zath's first Blind, so he stands still in melee"),
                w(0.3), CLEAR, pick("Mago"), w(0.5),
                say(".combatstop Mago", "FALLBACK, a GM line: Mago leaves every threat list after Thekal's 9 s Silence (its pick reads "
                    "the threat list, Creature.cpp:3497-3510) and before Zath's 13 s Sweeping Strikes: Zath's victim is One"),
                mark("cs10"), w(0.5), pick(TK, every=0.5, mx=16), w(0.5), FACE])
    tl.do(16, [CLEAR, pick("Mago"), w(0.5),
               say(".bot stay Mago"), w(0.5),
               say(".combatstop Mago", "FALLBACK, a GM line: Mago leaves every threat list: Zath's victim is One alone for the Gouge"),
               w(0.5), pick(TK, every=0.5, mx=16), w(0.5), FACE])
    # the pick is re-held without a second `melee = true` (card-parse): the hold of the pull is still on
    repick = [pick(TK, every=0.5, mx=16), w(0.5), FACE]
    zface = [pick(ZA, every=0.5, mx=6), w(0.5), FACE]
    # Zath's second Blind comes 15-25 s (tk:720-725 / 1134837 10000-20000), beside the 25 s Gouge: One shakes it off. One picks
    # himself, the GM line a tick later (it acts on the selection the server has), then Zath again; once more from 22.6 s anyway
    unblind = ("local b = false for i = 1, 16 do local t = UnitDebuff('player', i) if t and string.find(t, 'MindSteal') then b = true end end "
               "trtUB = trtUB or 0 "
               "if trtUB == 1 then SendChatMessage('.unaura %d', 'SAY') trtUB = 2 "
               "elseif trtUB == 2 then TargetByName('%s', true) trtUB = 0 "
               "elseif b or (not trtUBf and GetTime() - trtA >= 22.6) then "
               "if GetTime() - trtA >= 22.6 then trtUBf = true end TargetUnit('player') trtUB = 1 end " % (ZA_BLIND, esc(ZA)))
    tl.do(19, [lua(THREAT_LUA, "the `.list threat` parse"), lua("return trtthr0()"), CLEAR, pick(ZA, every=0.5, mx=6),
               say(".damage 1", "FALLBACK: One's one hit on Zath: threat before the Gouge"), w(0.5), mark("zp"),
               say(".list threat", "FALLBACK, a GM read: Zath's threat list before his Gouge"), w(1.5),
               lua("local v = trtthr(UnitName('player')) return 'tk23 pre=' .. ((v and v > 0) and 'yes' or 'no')",
                   "TK23: One has threat on Zath before the Gouge"),
               until(unblind + "if trtSwing and trtUB == 0 then AttackTarget() end "
                     "return trtSwing ~= true and trtUB == 0 and trtUBf == true and GetTime() - trtA >= 23.8",
                     every=0.5, mx=30, face=True,
                     c="FALLBACK, GM lines: One stops swinging and shakes off each Blind of Zath's (`.unaura` on himself) until just "
                       "before the 25 s Gouge, so he stays Zath's victim and faces him")] + zface)
    # Gouge 24698 is refused unless its target faces the caster (attributes 0x150010): One stays on Zath from here to the
    # end of the Gouge window, and the Lor'Khan push waits until the threat read is done
    tl.do(23, zface + [mark("zs"), w(0.8),
                       lua("return 'tk23 sel=' .. tostring(UnitName('target'))",
                           "TK23: One has Zath selected and faces him at the Gouge")])
    tl.do(27, pushed(LK, 45, pre="lp0", mk="lp", dmg=10000))
    tl.do(29, [CLEAR, pick(ZA), w(0.3), mark("zt"),
               say(".list threat", "FALLBACK, a GM read: Zath's threat list after his Gouge"), w(1.5),
               lua("return 'tk23 one=' .. tostring(trtthr(UnitName('player')))",
                   "TK23: One's threat on Zath after the Gouge")] + repick)
    tl.do(40, [])
    c += [W(tl, starts(TK_CLEAVE, TK_E), 18, 25,
            "TK8 (tk:457-466 / 1459937): the second Mortal Cleave 15-20 s after the first", mn=1),
          E("tk23 sel=Zealot Zath", "lua", after="zs", within=3, mn=1, premise=True,
            quote="One has Zath selected and faces him at the Gouge tick: the Gouge needs its target facing the caster"),
          E("tk23 pre=yes", "lua", after="zp", within=4, mn=1, premise=True,
            quote="One has threat on Zath before the Gouge; otherwise its wipe cannot be judged"),
          F("melee by player on 11348", "wire", after=tl.m(24), before="zt", premise=True,
            quote="One adds no threat between the Gouge and the read"),
          W(tl, "start %d by %d at player [" % (ZA_GOUGE, ZA_E), 24, 28,
            "TK23 (tk:697-707 / 1134835 25000): Zath's Gouge first at 25 s on his victim, One", mn=1, mx=1),
          E("Threat list for", "chat", after="zt", within=3, mn=1, premise=True, quote="the `.list threat` read answered"),
          E("tk23 one=0", "lua", after="zt", within=4, mn=1, unless=["start %d by %d at player [" % (ZA_BLIND, ZA_E)],
            when_log="wire", cw=cwin(tl, 23.5, 25), branch="tk23:no-blind",
            quote="TK23 (tk:703 `modifyThreatPercent(-100)` / 1134835 step 1 cmd 29 -100): the Gouge takes One's threat on Zath to 0; "
                  "read only when no Blind landed on One in 23.5-25 s (then his victim stays One)"),
          W(tl, "start %d by %d at player [" % (ZA_GOUGE, ZA_E), 24, 28,
            "TK23 (tk:697-707 / 1134835 25000, tk:720-725 / 1134837): a Blind on One in 23.5-25 s (15 % of the runs, both worlds alike) "
            "is not shaken off, so Zath's victim is not One: the Gouge still comes at 25 s on his victim, and One's threat is not asked",
            mn=1, mx=1, when=["start %d by %d at player [" % (ZA_BLIND, ZA_E)], when_log="wire", cw=cwin(tl, 23.5, 25), branch="tk23:blind"),
          E("hp- 11347 ", "wire", after="lp0", within=20, mn=1, premise=True, quote="the push hit him"),
          W(tl, starts(LK_HEAL, LK_E), 31, 38,
            "TK19 (tk:599-615 / 1134735 32000): Greater Heal first at 32 s, on himself below 50 %", mn=1),
          F("hp- 11347 0/", "wire", after="lp0", before=tl.m(40), premise=True,
            quote="the push did not kill him (a fake death would move the heal's caster)")]
    a += tl.acts()
    st2 = Step("Pull", "One pulls Thekal and holds melee; both zealots join on One at once; Mago is summoned and casts from range; "
               "slots 6, 7, 8 in progress; the first spells of the three; then Zath gouges One at 25 s and One's threat on Zath is "
               "gone, Lor'Khan, hit below half, heals himself at 32 s, Thekal's second Mortal Cleave", a, c)
    # ---- TK2, TK4, TK5: the fake death -- Lor'Khan dies and Zath raises him, then Thekal dies and Lor'Khan raises him
    a = [CLEAR, mark("lk0"), gm_kill(LK, mk="lk", c="FALLBACK: Lor'Khan killed alone by one GM hit (the raid's damage)"), w(3),
         mark("lk3"),
         lua("ClearTarget() TargetByName('Zealot Lor\\'Khan', true) return 'tk2 lk=' .. "
             "((UnitName('target') and not UnitIsDead('target')) and 'up' or 'gone')",
             "TK2: the dead zealot cannot be selected"), w(6)]
    a += rehold(TK)
    # TK5 (Mago as a fresh bystander) is closed by reading, not built here: see the card header
    a += [pick(TK)]
    a += [CLEAR, mark("tk0"), gm_kill(TK, mk="tk", c="FALLBACK: Thekal killed alone by one GM hit (the raid's damage)"), w(3)]
    acts, s6 = slot_read(TK_SLOT, "s6f", 1, "TK2 (tk:317-350 DONE only in phase two): Thekal's slot after his first death")
    a += acts + gps_probe("g6") + [mark("g6e"), w(8)]
    # the hold is already on from the step's start: the pick is re-held without a second `melee = true` (card-parse)
    a += [pick(TK, every=0.5, mx=16), w(0.5), FACE, w(2)]
    c = [E("Zealot Lor'Khan dies.", "chat", after="lk0", within=5, mn=1, mx=1,
           quote="TK2 (tk:132-152 / 3091080 step 0, 309407): the death emote, once"),
         E("hp- 11347 0/", "wire", after="lk0", within=5, mn=1, premise=True, quote="he died"),
         E("tk2 lk=gone", "lua", after="lk3", within=3, mn=1,
           quote="TK2: unselectable in the fake death (old a25e5: the client drops the target)"),
         E("start %d by %d" % (TK_RAISE, ZA_E), "wire", anchor="hp- 11347 0/", anchor_log="wire", after="lk0", plus=4,
           within=3.5, mn=1,
           quote="TK2, TK4 (tk:169-181 / 3091080 +5 s, 3091084): the raiser is Zath (Lor'Khan dead, in:446-458), Resurrection 2 s "
                 "before the raise"),
         E("hp+ 11347", "wire", anchor="hp- 11347 0/", anchor_log="wire", after="lk0", plus=6, within=4, mn=1,
           quote="TK4 (tk:153-195 / 3091080): raised at full health 7 s after the death (old a25e5: `hp+ 11347 88060/88060` 7 s after)"),
         E("is resurrected by a nearby ally", "chat", after="lk0", within=12, mn=1,
           quote="TK4 (tk:234-260 / 3091082, 309408): the raise emote"),
         E("spell %d by " % RAISE_VISUAL, "wire", after="lk0", within=12, mn=1,
           quote="TK4 (tk:234-260 / 3091082): the raise visual 20770"),
         E("High Priest Thekal dies.", "chat", after="tk0", within=5, mn=1, mx=1,
           quote="TK2 (tk:132-152 / 3091080 step 0): Thekal's own fake death emote, once"),
         s6,
         F("Instance data 6 = 3", "chat", after="s6f", before="g6e",
           quote="TK2: Thekal is not done after the first death (DONE only in phase two)"),
         E("spell_start by %d on 14599 %d" % (LK_E, TK_RAISE), "trace", any_=["spell_fail by %d on 14599 %d" % (LK_E, TK_RAISE)],
           anchor="hp- 14599 0/", anchor_log="wire", after="tk0", plus=4, within=3.5, mn=1,
           quote="TK2 (tk:169-181 / in:446-458): Thekal's raiser is Lor'Khan, alive again: his Resurrection on Thekal is tried "
                 "(the cast starts, or is refused for line of sight at the corpse: the raise itself is the timer, TK4)"),
         E("hp+ 14599", "wire", anchor="hp- 14599 0/", anchor_log="wire", after="tk0", plus=6, within=4, mn=1,
           quote="TK4 (tk:153-195 / 3091080): Thekal stands again at full health 7 s after the death")]
    st4 = Step("Fake death", "Lor'Khan is killed alone: he dies, Zath raises him 7 s later; then Thekal is killed alone: he is not done, "
               "Lor'Khan raises him", a, c)
    # ---- TK16, TK26: the wipe -- the three evade; slots 6, 7, 8 not started; the three alive at home
    a = [say(".bot strategy -passive Mago"), w(0.5),
         say(".bot remove Mago", "FALLBACK: Mago logs out, so One's death empties the three's threat lists"), w(3)]
    a += die_acts("gd", "wp") + up_acts(12)
    acts6, w6 = slot_read(TK_SLOT, "w6", 0, "TK16 (tk:220-224 / 1459935): Thekal's reset: slot 6 not started")
    acts7, w7 = slot_read(ZA_SLOT, "w7", 0, "TK26 (tk:220-224 / 1134737): Zath's slot not started after the reset")
    acts8, w8 = slot_read(LK_SLOT, "w8", 0, "TK26 (1134738): Lor'Khan's slot not started after the reset")
    a += acts6 + acts7 + acts8
    a += [mark("nn"), say(".npc near 30", "FALLBACK, a GM read: the three at home"), w(2.5), mark("wend")]
    c = [god_check("gd")] + die_checks("gd", TK_E, TK, "wend") + [
        w6, w7, w8,
        E("entry 14599", "chat", after="nn", within=4, mn=1,
          quote="TK16: Thekal is the troll entry after the reset"),
        E("entry 11347", "chat", after="nn", within=4, mn=1,
          quote="TK16 (tk:296-315): the zealots at home (Thekal's reset respawns them within 100 yd)"),
        E("entry 11348", "chat", after="nn", within=4, mn=1,
          quote="TK16 (tk:296-315): the zealots at home (Thekal's reset respawns them within 100 yd)")]
    st5 = Step("Wipe", "Mago leaves, One dies: the three evade; slots 6, 7, 8 not started; Thekal (14599) and both zealots alive "
               "at home", a, c)
    add("zg-thekal", "Thekal",
        "Zul'Gurub: High Priest Thekal and his zealots, phase 1 -- the joint aggro and slots, the zealots' and Thekal's spells, "
        "the fake death and the raise, the 20 s combat on Thekal's first death, the reset (TK1, TK2, TK4, TK5, TK8, TK9, "
        "TK16-TK23, TK25, TK26)",
        finish(setup, [party, st1, st2, st4, st5]), 280,
        ["Measures W2, TK1, TK2, TK4, TK5, TK8, TK9, TK16-TK23, TK25, TK26: the joint aggro on One and slots 6-8 in progress, the "
         "first timers of Thekal, Lor'Khan and Zath, the Silence on the caster bot, the Gouge's threat wipe, the self heal below half, "
         "the fake death (emote, unselectable) and the raise by the next priest, the 20 s combat on a bystander at Thekal's first "
         "death, the reset.",
         "Mago joins at Pagle's Point and is summoned after the pull; for TK5 he logs out and in again beside One, out of every "
         "threat list.",
         "Not read: TK3 (loot block, U), TK24 (Kick, U), the tiger's revert in TK16.",
         "TK5 (class U): CLOSED BY READING, no step. Thekal's first death puts every player within 200 yd in combat for 20 s "
         "(`boss_thekal.cpp:338-348`, SetCombatTimer(20000) + IN_COMBAT, at the C++ module file of the 1181dev line); the same module code runs "
         "on both worlds. The premise (a fresh bystander out of combat) cannot be built in the lab: the zone's combat pulse "
         "(SetInCombatWithZone, no feign-death exclusion) re-enters combat after `.combatstop` and after a Feign Death aura "
         "(run w1-20261202-233708: `tk5 pre=yes`). Reopens when those lines change."],
        god_off=GOD_OFF, trash_why=TRASH_WHY)


def _thekal_tiger_prefix(two=False, combat=False):
    """Setup, Party, Join, Pull and Down of the tiger card (the three killed together); `two`: a second bot, Two, joins and stays at
    Pagle's Point, outside the instance (a member beyond any 200 yd)."""
    names = ["Mago", "Two"] if two else ["Mago"]
    setup = solo_setup("Setup: a new instance at High Priest Thekal 49310, the world proof (W2)", TK_G, TK,
                       pre_out=pre_out_bots(names),
                       extra_chk=[entry_check(TK_E, after="ub")])
    party = party_step(names)
    # ---- Step 1: Mago joins at Pagle's Point, out of the priests' sight; no caster read (the Silence is not in this card)
    a = hop_to(TK_G, "One (GM) at Thekal's spot, where Mago joins", wait=2)
    a += [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of the priests' sight, where Mago joins"), w(4)]
    a += join_acts(names, role="dps", attack=False)
    a += [say(".bot stay %s" % n, "the player's own bot command: %s waits at Pagle's Point" % n) for n in names] + [w(1),
          mark("mc"), lua("return 'mago combat=' .. trtcombat('Mago')", "Mago is out of any fight before the pull"), w(0.5)]
    c = [x for n in names for x in (god_premise(n), near_premise(n))] + [
         E("mago combat=no", "lua", after="mc", within=3, mn=1, premise=True,
           quote="Mago stands out of any fight at Pagle's Point before the pull; otherwise the Charge on him cannot be judged")]
    st1 = Step("Join", "Mago joins at Pagle's Point, out of the priests' sight, and stays there", a, c, control=True)
    # ---- Step 2: the pull -- One takes Thekal and the zealots; Mago is summoned and takes his range
    a = pull_boss(TK_E, TK, TK_G)
    a += [say(".summon Mago", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
          say(".bot follow Mago", "the player's own bot command: Mago follows One again"), w(0.5),
          say(".bot attack Mago", "the player's own bot command: Mago attacks One's target"), w(1),
          ] + ([say(".bot stay Mago", "the player's own bot command: Mago holds beside One (his place at the kills is part of the 200 yd read)")] if combat else []) + [
          mark("mn"), lua(NEAR % ("Mago", "Mago"), "Mago beside One after the summon"), w(0.5), w(3)]
    c = [prem_att(TK_E),
         E("party=Mago near=yes", "lua", after="mn", within=5, mn=1, premise=True,
           quote="Mago is in the raid and stands beside One after the summon; otherwise the Charge's moving unit cannot be judged")]
    st2 = Step("Pull", "One pulls Thekal and the zealots; Mago is summoned to range", a, c, control=True)
    # ---- Step 3: the three down together -- no raiser stands, so Thekal's death starts the 10 s tiger wait
    a = [CLEAR] + ([say(".bot remove Mago", "the player's own bot command: Mago logs out before the kills, so the only members left are One and Two (his place at the kill moved between runs)"), w(2)] if combat else []) + [
         say(".gps", "FALLBACK, evidence: One's position before the kills (the 200 yd rule is read from it)"), w(0.5), mark("k0"),
         gm_kill(LK, mk="k1"), w(0.3), CLEAR,
         gm_kill(ZA, mk="k2"), w(0.3), CLEAR,
         ] + [
         gm_kill(TK, mk="k3"), w(1.5), CLEAR, mark("k3e")]
    c = [E("hp- %d 0/" % LK_E, "wire", after="k0", before="k3e", mn=1, premise=True,
           quote="Lor'Khan died (one GM hit); the three dead inside the raise window are this card's no-raiser case"),
         E("hp- %d 0/" % ZA_E, "wire", after="k0", before="k3e", mn=1, premise=True,
           quote="Zath died (one GM hit); the three dead inside the raise window are this card's no-raiser case"),
         E("hp- %d 0/" % TK_E, "wire", after="k0", before="k3e", mn=1, premise=True,
           quote="Thekal died (one GM hit); the 10 s tiger wait runs from his death"),
         F("hp+ 1134", "wire", after="k0", before="k3e", premise=True,
           quote="no zealot stood up while the three were killed (each kill well inside the 7 s raise); otherwise the tiger is not "
                 "the no-raiser case")]
    if combat:
        c = [x for x in c if not x.get("expect", "").startswith("hp- %d 0/" % TK_E)]
        c += [E("combat_timer on 0 20000", "trace", after="k0", before="k3e", mn=1, premise=True,
                quote="Thekal's fake death happened (he is out of One's sight, so there is no wire hp line of his): the timer line is the premise"),
              E("combat_timer on 0 20000", "trace", after="k0", before="k3e", mn=1, mx=1,
                quote="TK5 (`boss_thekal.cpp:338-348` / 3091080 COMBAT_20S, command 158): exactly ONE member gets the 20 s timer: Two, who tanks "
                      "Thekal where he falls (about -11730 -1810 -12). One (-11700.8 -1998.9 62.4, `.gps`; 204.5 yd from there) is beyond the 200 yd "
                      "and gets none (one line, not two). Mago is logged out before the kills: his place at the kill moved between runs "
                      "(w1/w2 of 20261203 gave him a line and none)"),
              E("combat_timer on 0 20000 1", "trace", after="k0", before="k3e", mn=1,
                quote="TK5: the member in reach is traced as in combat when the timer is set (rows command 158 sets the flag too)")]
    st3 = Step("Down", "The raid kills Lor'Khan, Zath and Thekal one after the other within a few seconds: nobody is left to raise",
               a, c, control=True)
    return setup, party, st1, st2, st3


# the condition window of the two landed-Charge clauses: from the walk's start (mark lw) to 0.5 s after the first Charge (mark ch) (w2-20261203-190902: the old window started
# at the first `attack start ... on player-`, which came AFTER the cast, so the Charge itself was outside it and the clauses were n/a). `when` = the Charge
# line (inside the window), `unless` = a walker's `attack start` BEFORE it (the tiger already turned to him: no old victim to return to).
LW_CW = {"when_after": "lw", "when_before": "ch+0.5"}


def card_lab_walk_thekal():
    """TK10, layer 1: the tiger's Charge needs a MOVING unit of its threat list 5-35 yd off; `.lab walk` makes Mago one."""
    setup, party, st1, st2, st3 = _thekal_tiger_prefix()
    # a point on the tiger's own platform (his runs of w1-20261203-143825 / -150956: z 61-63 along x -11704..-11694, y -2002..-1981): 18 yd from Mago's stay spot
    # (-11696.5, -1995.9, 62), inside line of sight of the tiger; the earlier target (-11710, -1810, -12) lay 190 yd north and 74 yd lower, a walk off the platform
    W_FROM = (-11696.5, -1995.9, 62.0)
    W_TO = (-11705.9, -1980.9, 61.0)
    a = [mark("tg0")] + hop_to(
        TK_G, "One onto Thekal's corpse: the nearest player at his rise", wait=1) + [
         wait_for("wire", "spell %d by 145" % TK_TIGER_FORM, 20, after="tg0", mk="tg", c="the tiger: Tiger Form"), w(1)]
    a += rehold(TK)
    a += [say(".summon Mago", "FALLBACK: Mago beside One, on the tiger's threat list"), w(1.5),
          say(".bot stay Mago", "the player's own bot command: Mago holds still: the walk is the lab aid's; he does NOT attack: the tiger's victim stays One "
              "(a Mago with threat on top is the tiger's victim and is meleed inside 5 yd, where nobody is chargeable: w1-20261203-134649 vs w2)"), w(1),
          until("return trtpm('Mago') ~= nil", every=0.5, mx=12, c="Mago is streamed to the client before he is selected (w2-20261203-151001: the select raced the summon, `.lab walk` then saw One selected)"),
          pick("Mago", every=0.5, mx=16), w(1.2), pick("Mago", every=0.2, mx=4), mark("lw"),
          say(".lab walk %g %g %g 8" % (W_TO[0], W_TO[1], W_TO[2]),
              "FALLBACK, a lab aid: Mago walks 20 yd out and back every 8 s on a real spline (a moving unit 5-35 yd from the tiger)"),
          pick(TK, every=0.5, mx=16), w(0.5), FACE,
          wait_for("wire", "start 24408 by 14509 at", 35, after="lw", mk="ch", c="the tiger's first Charge (the mark the two landed-Charge clauses end their condition window on)"),
          w(8), mark("ls"), say(".lab walk stop", "FALLBACK, a lab aid: the walker stands where it is"), w(8)]
    c = [E("lab_walk", "trace", after="lw", within=40, mn=2, premise=True,
           quote="the lab aid moved Mago (trace lines start/leg); otherwise the Charge's moving unit is not there"),
         E("moving 1", "trace", after="lw", within=45, mn=1, premise=True,
           quote="the walker really moved: a trace sample with `moving 1` (leg lines alone do not prove a walk: the stayed bot's AI cancels a spline, "
                 "w1/w2-20261203-135506)"),
         E("reissue", "trace", after="lw", within=45, mn=1, premise=True, num_after={"min": 1},
           quote="the lab aid had to re-issue the spline against the bot's cancel at least once (`reissue <n>` on the stop line is the total; "
                 "core fix/lab-walk-2 b2ed44db0): otherwise the bot's AI may have held him still"),
         E("24408 try", "trace", after="lw", before="ls", mn=1, any_=["24408 ai"],
           quote="TK10 \"charges a mover\": the Charge is ATTEMPTED (rows `try`, C++ module `ai`; ok or refused:50 for line of sight, the same rule on both worlds) "
                 "while the walker moves. WHO is picked is not judged here (the farthest-mover part is closed by reading, SHEET TK10): the pick varies with where "
                 "Force Punch lands One"),
         E("attack start by 14509 on player [", "wire", anchor="start 24408 by 14509 at player-", anchor_log="wire", plus=0, within=4, mn=1,
           when=["start 24408 by 14509 at player-"], when_log="wire", unless=["attack start by 14509 on player-"],
           cw=LW_CW,
           quote="TK10 (4), judged ONLY WHEN THE CHARGE LANDED (a wire `start 24408` at a player; w1 refuses about half with no_los): the Charge effect itself "
                 "attacks the charged unit, but the C++ leaves all threat at 0 after the wipe (`modifyThreatPercent(target, 100)` is 100 % of 0), so the tiger turns "
                 "back to his old victim One within the next updates: `attack start ... on player [` (One has no -N suffix). Judged only if One was his victim at the cast: "
                 "a wire `attack start ... on player-` that comes BEFORE the cast (the first one is then not the Charge's own; a `start 24408` follows it within 6 s) means a walker's wand threat had already turned him (w2-20261203-152623: `attack start` on "
                 "Mago 0.9 s before the Charge), there is no old victim to return to and the clause is n/a"),
         F("melee by 14509 on player-", "wire", anchor="start 24408 by 14509 at player-", anchor_log="wire", plus=3, within=4,
           when=["start 24408 by 14509 at player-"], when_log="wire", unless=["attack start by 14509 on player-"],
           cw=LW_CW,
           quote="TK10 (4), only when the Charge landed: 3-7 s after it the tiger does not melee the walker (rows before delta 20261221120000 kept the charged unit as "
                 "his only threat and meleed it, w1-20261203-143825); a Force Punch re-targets nobody (it hits the victim)")]
    st4 = Step("Charge walk", "The tiger is up; Mago on its list walks 20 yd out and back: the tiger attempts its Charge", a, c)
    a = [say(".bot remove Mago", "the end: Mago logs out"), w(2)]
    st5 = Step("End", "Mago leaves", a, [], control=True)
    add("zg-lab-walk-thekal", "Thekal",
        "Zul'Gurub: Thekal's tiger Charges a moving unit of its threat list (`.lab walk`, TK10)",
        finish(setup, [party, st1, st2, st3, st4, st5]), 240,
        ["Layer-1 proof for `.lab walk` (core fix/lab-walk f91e22269): the tiger's Charge 24408 needs a unit of its threat list that moves and stands 5-35 yd "
         "off; Mago, on `.bot stay`, is sent 20 yd out and back (back every 8 s, the walk is ~2.5 yd/s) on a real spline; expected on both worlds: `lab_walk` lines, "
         "the Charge attempted (cast_try 24408: rows `try`, C++ `ai`; ok or refused:50 for line of sight, the same rule on both worlds). WHO is picked is NOT judged: "
         "the farthest-mover rule is closed by reading (SHEET TK10, rows delta 20261220120000) because Force Punch flings One and the pick varies run to run "
         "(w2-20261203-144538: One, 16 yd farther than the walker, a mover walking back in). The walk starts BEFORE the "
         "tiger's first Charge tick (12 s after Tiger Form), so Mago is already a mover 5+ yd off when it comes; after a Charge the walker was the tiger's "
         "only threat and it meleed him (rows before delta 20261221120000; the two clauses on the old victim judge ONLY a landed Charge: the wire `start 24408`, "
         "w1 refuses about half with no_los) (< 5 yd: no further Charge until he outruns it), so the card judges the FIRST Charge (w1-20261203-133825: rows picked Mago "
         "at 12.1 s, refused no_los; 500 ms retries from 27.7 s found nobody, Mago being in melee reach).",
         "w1/w2 n/a when the pick is not the walker: the two landed-Charge clauses need the Charge at the walker, and the card cannot force who is picked (w1-20261203-190906: no_los twice, "
         "w2-20261203-190902: One first); TK10 `a mover is charged` stays M by the earlier green w1 run (8/0). This card is kept, NOT to be rerun for the landed-Charge clauses. "
         "The coordinates of the walk (-11730 -1810 -12 to -11710 -1810 -12) are the corpse spot and 20 yd east; the card has no floor read of the target: a "
         "wrong z shows in the `lab_walk` lines. ALONE: no."],
        companion=["Mago"], both=True, triage="the lab_walk premise and the Charge clauses", release=L2_RELEASE, trash_why=TRASH_WHY)


def card_thekal_tiger():
    setup, party, st1, st2, st3 = _thekal_tiger_prefix()
    # ---- Step 4: the tiger -- its clock is the Tiger Form line 10 s after Thekal's death
    tl = TL("trtT", "g", anchor=("spell %d by 145" % TK_TIGER_FORM, "wire", "tg0"), keep=TK)
    a = [mark("tg0")] + hop_to(
        TK_G, "One onto Thekal's corpse: the nearest player at his rise (Mago stood in the pack, w1 23:55:46 / w2 23:56:07)", wait=1) + [
         wait_for("wire", "spell %d by 145" % TK_TIGER_FORM, 20, after="tg0", mk="tg", c="the tiger: its clock"),
         stamp("trtT")]
    a += rehold(TK)
    # the step's melee hold is the `rehold` above; a step takes one `melee = true` (card-parse), so the later picks only re-select
    def again():
        return [pick(TK, every=0.5, mx=16), w(0.5), FACE]
    tl.do(1, [mark("nn"), say(".npc near 40", "FALLBACK, a GM read: the tiger's entry"), w(2)] + again())
    # TK10 has its own step after this one (the Charge step): its walk is a step of its own, so the step can be expect_fail alone
    tl.do(36, [])
    c = [E("spell %d by 145" % TK_TIGER_FORM, "wire", after="tg0", within=14, mn=1,
           quote="TK6 (`tk:146-150`, `:351-366` / 1459932 -> 3091081 %g s + 3091083): Tiger Form 24169 10 s after Thekal's death "
                 "with no raiser; tg0 is the step's start, <= 1 s after the death (k3e)" % (TK_NO_RAISE / 1000.0)),
         F("spell %d by 145" % TK_TIGER_FORM, "wire", after="tg0", within=7,
           quote="TK6: not before ~8 s after the death"),
         E("scale %d 1.40 -> 1.43" % TIGER_E, "wire", after="tg", within=20, mn=1, any_=["scale %d 1.40 -> 1.43" % TK_E],
           quote="TK6 (`tk:396` / 3091083): his size at the transform: the wire of both worlds shows 1.40 -> 1.43 (w1/w2-20261203-190357); the card used to say 2.0 and passed "
                 "on any `scale 145..` line (an `any` that contained the broad text); 2.0 comes only at the enrage (1.64 -> 2.00, 47 s). The wire's entry may still be the troll's"),
         E("entry 14509", "chat", after="nn", within=4, mn=1,
           quote="TK6 (`tk:361` / 3091083 step 1): SetEntry(14509), the tiger's entry in `.npc near`"),
         E("gone %d" % LK_E, "wire", after="tg", within=30, mn=1,
           quote="TK6 (`tk:403-406` / 3091076): Lor'Khan despawned with the transform"),
         E("gone %d" % ZA_E, "wire", after="tg", within=30, mn=1,
           quote="TK6 (`tk:403-406` / 3091076): Zath despawned with the transform"),
         E("attack start by %d on player [" % TIGER_E, "wire", after="tg0", within=14, mn=1,
           any_=["attack start by %d on player [" % TK_E, "melee by %d on player " % TIGER_E],
           quote="TK6 (`tk:427-455` / 3091083 last step): the tiger takes the nearest player within 200 yd, One"),
         E(TK_YELL, "chat", after="tg0", within=14, mn=1, mx=1,
           quote="TK7 (`tk:381-388` / 1459934 -> 309409): the phase-2 aggro yell, once"),
         W(tl, "spell %d by %d" % (TK_PUNCH, TIGER_E), 3, 8,
           "TK12 (`tk:505-511` / 1459941 4000): the first Force Punch 4 s into the tiger, triggered (`CastSpell(..., true)`): "
           "its launch line", mn=1),
         W(tl, "spell %d by %d" % (TK_PUNCH, TIGER_E), 19, 30,
           "TK12 (`tk:505-511` / 1459941 16000-21000): the next Force Punch 16-21 s later", mn=1),
         W(tl, "spell %d by %d " % (TK_FRENZY, TIGER_E), 29, 34,
           "TK11 (`tk:497-503` / 1459940 30000): Frenzy 30 s into the tiger; the cast is read on its spell line (a triggered cast "
           "writes no start line), not the aura (24185 is the Bloodlust spell and lands as `no targets`)", mn=1),
         W(tl, "seen %d hp" % GUARD_E, 24, 30,
           "TK14 (`tk:409-420`, `:519-526` / 1459943 25000 -> 3091087): the first guardian check at 25 s summons two Zulian "
           "Guardians", mn=2, mx=2),
         FW(tl, "seen %d hp" % GUARD_E, 30, 36,
            "TK14: the 35 s check adds none while both guardians live; the two from 25 s stand"),
         FW(tl, starts(TK_SILENCE, 145), 0, 36,
            "TK6: no troll spell as the tiger; Silence 22666 belongs to the phase-1 branch (`tk:467-476`)"),
         F("aura+ %d %d" % (TIGER_E, TK_ENRAGE), "wire", after="tg", before=tl.m(36),
           quote="TK13: no Enrage in the tiger phase before the push (the push's e0 is the next step): split from it so the window "
                 "stays in the step that sets its after mark")]
    a += tl.acts()
    st4 = Step("Tiger", "About 10 s after Thekal fell he rises as the tiger: Tiger Form, size 2, the yell, the zealots gone, on the "
               "nearest player; Force Punch at 4 s; Frenzy at 30 s; two guardians at 25 s", a, c)
    # ---- Step 4b: the Charge on the moving player (TK10), its own step: the Charge is due at 12 s and retried every 500 ms until a
    # moving unit stands 5-35 yd off, so the walk after the tiger step's clock still draws it
    # TK10: One is the mover (`.bot role` moves nobody): 15 yd from Thekal, then legs of 5 yd between 15 and 10 yd of him
    # TK10's Charge has no step: the tiger chases One, so no moving unit stands 5-35 yd off; closed by reading (see the header).
    # ---- Step 5: Enrage below 11 %, then the real death -- its yell, slots 6-8
    a = pushed(TK, 9, pre="e0", mk="e9", dmg=5000, coarse=(20000, 30)) + [w(2)]
    a += [mark("d0"), kill_to_death(TK, mk="dd"), w(2)]
    slot_chk = []
    for n in (TK_SLOT, ZA_SLOT, LK_SLOT):
        acts, chk = slot_read(n, "x%d" % n, 3,
                              "TK15 (`tk:317-336` / 1459936 steps, 1459901): slot %d done at the real death" % n)
        a += acts
        slot_chk.append(chk)
    a += [say(".bot remove Mago", "the end: Mago logs out"), w(2)]
    c = [E("aura+ %d %d" % (TIGER_E, TK_ENRAGE), "wire", after="e0", within=60, mn=1, mx=1,
           quote="TK13 (`tk:513-517` / 1459942): Enrage 8269 below 11 %. D1: rows HP 10 vs the C++ < 11; the push ends below 9 %, "
                 "past both"),
         E(TK_DEATH_YELL, "chat", after="d0", within=8, mn=1, mx=1,
           quote="TK15 (`tk:317-336` / 1459936, 309410): the real death's yell, once")] + slot_chk
    st5 = Step("Enrage and death", "The raid takes the tiger below 9 %: Enrage; then kills him: his death yell, slots 6, 7, 8 "
               "done", a, c)
    add("zg-thekal-tiger", "Thekal",
        "Zul'Gurub: High Priest Thekal, the tiger -- the three down together, Tiger Form 10 s later, the yell, "
        "Frenzy, Force Punch, the guardians, Enrage below 11 %, the real death and the slots (TK6, TK7, TK11-TK15)",
        finish(setup, [party, st1, st2, st3, st4, st5]), 220,
        ["Measures W2, TK6, TK7, TK11-TK15: the three killed inside the raise window, the tiger 10 s after Thekal's death (Tiger "
         "Form, entry 14509, size 2, the zealots gone, the nearest player), the yell, Force Punch, "
         "Frenzy at 30 s, two guardians at 25 s, Enrage below 9 %, the death yell, slots 6-8 done.",
          "Not read: the +40 % damage (no log line), TK16's revert from the tiger (no wipe), TK15's Hakkar Power Down 24693 (a "
         "triggered cast with no target sends no line).",
         "Closed by reading, not by a run (TK10; the card carries no Charge clause, the policy: a clause that cannot be observed is not "
         "written): the Charge on One cannot be shown on a run, because the tiger chases One, so One stays under 5 yd of him "
         "through every walk and no moving unit stands 5-35 yd off. What is compared instead: the rows retry every 500 ms while nobody "
         "qualifies and 15-22 s after a cast (delta 20261217120000, 1459939 and 3091086) against boss_thekal.cpp:479-495, and the "
         "layer-1 no-target case."],
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Jeklik
JK_E = 14517
JK = "High Priestess Jeklik"
JK_G = 49199
JK_HOME = (-12289.7, -1382.18)  # as_rows:611, row 1451702 step 4 teleport home
JK_PULL_AT = (-12301.7, -1370.2)  # 17 yd north-west of her home, on one floor (vmapfloor 144.867, nothing above); the LoS probe's spot c3: `.los` from here sees Mago at her home on both worlds
FB_JK_MAGO = FLOOR.go(309, -12315.9, -1356.1, 145, "20 yd beyond the pull point on the home-to-pull axis: where Mago is summoned, past her 10 yd dead zone with the bounding radii taken off")
FB_JK_PULL = FLOOR.go(309, JK_PULL_AT[0], JK_PULL_AT[1], 144.87, "17 yd north-west of Jeklik's home, on the platform's floor")
BAT_E = 11368
JK_SLOT = 2  # TYPE_JEKLIK (as_rows:606 `37, 2, 2`)
JK_CHANNEL = 13540
JK_BATFORM = 23966
JK_CHARGE = 24408
JK_SONIC = 23918
JK_SWOOP = 23919
JK_PIERCE = 12097
JK_SWP = 23952
JK_YELL = "wings of venga"  # rows 309201 "wings of vengance!" (as_rows broadcast)
JK_BATS = "calling for help"  # rows 309203 "Jeklik emits a deafening shriek, calling for help."; the C++ text -1309026 is UNSOURCED
JK_MIND = 23953
JK_HEAL = 23954
JK_CURSE = 16098
JK_SCREECH = 6605
JK_THROW = 23970
JK_POWER = 24693
BOMB_E = 14965
FIRE_GO = 177764
JK_PUSH = 20000  # the old a25w2 `.damage 20000`
JK_HEAL_EMOTE = "begins to cast a Great Heal"  # rows 309204; the C++ -1309025 text is UNSOURCED
JK_BOMB_YELL = "rain fire down"  # rows 309205
JK_DEATH_YELL = "Curse you Hakkar"  # rows 309202; the C++ -1309004 text is UNSOURCED


def card_jeklik_bat():
    setup = solo_setup("Setup: a new instance at High Priestess Jeklik, the world proof (W2)", JK_G, JK,
                       pre_out=pre_out_bots(["Mago"]),
                       extra_chk=[entry_check(JK_E, after="ub")])
    party = party_step(["Mago"])
    # ---- JK1: her rest -- Green Channeling, slot 2 failed, Mago joined at Pagle's Point out of her sight
    a = hop_to(JK_G, "One (GM) at Jeklik's spot: her rest state is read", wait=2)
    a += [pick(JK, every=0.5, mx=16), w(0.5),
          mark("r0"), CLEAR]
    acts, r0s = slot_read(JK_SLOT, "r0s", 2, "JK1 (`jk:109-110` / 1451701 step 2, `37, 2, 2`): slot 2 failed at the Rest")
    a += acts
    a += [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Jeklik's sight, where Mago joins"), w(4)]
    a += join_acts(["Mago"], role="dps", attack=False)
    a += [say(".bot stay Mago", "the player's own bot command: Mago waits at Pagle's Point"), w(1),
          mark("mc"), lua("return 'mago combat=' .. trtcombat('Mago')", "Mago is out of any fight before the pull"), w(0.5)]
    c = [E("aura+ %d %d" % (JK_E, JK_CHANNEL), "wire", after="ub", within=60, mn=1,
           quote="JK1 (`jk:66` / 1451701 step 0): Green Channeling 13540 on her out of combat at rest, read from the wire (`UnitBuff` does "
                 "not list a channel aura: both worlds said `jk1 channel=no`; the wire has `aura+ 14517 13540` right after the spawn)"),
         F("aura- %d %d" % (JK_E, JK_CHANNEL), "wire", after="r0", before="mc",
           quote="JK1: the channel stays on her through the Rest step (its only removal is at the aggro, in the next step)"),
         r0s,
         god_premise("Mago"), near_premise("Mago"),
         E("mago combat=no", "lua", after="mc", within=3, mn=1, premise=True,
           quote="Mago stands out of any fight at Pagle's Point before the pull; otherwise the Charge on him cannot be judged")]
    st1 = Step("Rest", "Before any pull: Jeklik channels Green Channeling, slot 2 failed; Mago joins at Pagle's Point and stays there",
               a, c)
    # ---- JK2-JK7, JK10 gate: the pull -- the aggro, the bat form, her three phase-1 spells, the Charge on Mago
    tl = TL("trtA", "b", anchor=(att(JK_E), "wire", "pw"))
    a = pull_boss(JK_E, JK, JK_G)
    a += [say(FB_JK_MAGO, "FALLBACK: One at Mago's spot, 20 yd beyond the pull point away from her home"), w(1),
          say(".summon Mago", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
          # the player's own bot command: Mago holds on the platform floor where the summon put him, 20 yd beyond the pull point
          say(".bot stay Mago", "the player's own bot command: Mago holds on the platform floor where the summon put him, 20 yd beyond the pull point"), w(0.5),
          mark("mn"), lua(NEAR % ("Mago", "Mago"), "Mago beside One after the summon"), w(0.5),
          say(FB_JK_PULL, "FALLBACK: One (GM) steps 17 yd north-west on the platform; Jeklik follows him and leaves Mago 10-40 yd behind"), w(1.5),
          until("local u = trtpm('Mago') return u ~= nil and not CheckInteractDistance(u, 2) and CheckInteractDistance(u, 4) ~= nil",
                every=1, mx=12, c="Mago, a ranged bot, takes his casting range: past 11.1 yd from One and within 28 yd"),
          mark("mf"), lua("local u = trtpm('Mago') return 'mago far=' .. ((u and not CheckInteractDistance(u, 2) and CheckInteractDistance(u, 4)) and 'yes' or 'no')",
                          "Mago's distance from One (One in melee with Jeklik)"), w(0.5),
          pick("Mago", every=0.5, mx=6), mark("ml"), say(".los", "FALLBACK, a GM read: One, in melee with her, sees Mago"), w(1),
          pick(JK, every=0.5, mx=10), say(".list threat", "FALLBACK, a GM read: Mago on her threat list"), w(1.5)]
    acts, b1s = slot_read(JK_SLOT, "b1s", 1,
                          "JK2 (`jk:130` / 1451704 step 5, `37, 2, 1`): slot 2 in progress at the aggro", tl, 5)
    c = [prem_att(JK_E), b1s,
         E(JK_YELL, "chat", after="pw", within=10, mn=1, mx=1,
           quote="JK2 (`jk:124` / 1451704 step 1, text 309201): the aggro yell, once"),
         E("aura+ %d %d" % (JK_E, JK_BATFORM), "wire", after="pw", within=10, mn=1,
           quote="JK2 (`jk:125` AddAura / 1451704 step 2 cmd 74): Bat Form 23966 on her"),
         E("scale %d 1.50 -> 2.00" % JK_E, "wire", after="pw", within=10, mn=1,
           quote="JK2 (`jk:127` / 1451704 step 4): her size 1.5 at rest (`jk:112` / 1451701 step 1) to 2.0"),
         W(tl, starts(JK_SWOOP, JK_E), 7, 12, "JK6 (`jk:94` / 1451713 8000): Swoop first at 8 s; the next is >= 20 s later",
           mn=1, mx=1),
         W(tl, starts(JK_SWOOP, JK_E), 19, 27, "JK6 (`jk:271` / 1451713 12000-15000): then 12-15 s later, the second Swoop",
           mn=1),
         W(tl, starts(JK_PIERCE, JK_E), 8, 14, "JK7 (`jk:95` / 1451714 9000): Pierce Armor first at 9 s; the next is >= 25 s later",
           mn=1, mx=1),
         W(tl, starts(JK_SONIC, JK_E), 11, 17, "JK5 (`jk:93` / 1451712 12000): Sonic Burst first at 12 s; the next is >= 32 s later",
           mn=1, mx=1),
         E("mago far=yes", "lua", after="mf", within=3, mn=1, premise=True,
           quote="Mago stands 12+ yd beyond One, away from her, within 11-28 yd of One: the Charge's 10-40 yd window has him; otherwise JK4 cannot be judged"),
         E("- Player Mago", "chat", after="mf", within=4, mn=1, premise=True,
           quote="Mago is on her threat list: the Charge picks the nearest victim from it at 10-40 yd (`jk:241`, Creature.cpp:3646 "
                 "GetNearestVictimInRange reads the threat list); otherwise the Charge cannot be judged"),
         E("Target is in line of sight.", "chat", after="ml", within=3, mn=1, premise=True,
           quote="Mago is in her line of sight from One's side (Spell.cpp:5764 refuses the Charge without it, silently); otherwise JK4 cannot be judged"),
         E("start %d by %d at player-" % (JK_CHARGE, JK_E), "wire", after="mf", within=32, mn=1,
           quote="JK4 (`jk:234` `CastSpellOnNearestVictim(24408, 10, 40)` / 1451711 with the delta's target 36 + condition 309692): the "
                 "Charge on the nearest player at 10-40 yd, Mago (`player-<guid>` on the wire, wire.rs `who`); first due at 10 s, retried "
                 "every 2 s while nobody stands in the window (`jk:241`), so the window is from Mago's placement, not from the pull"),
         F("start %d by %d at player [" % (JK_CHARGE, JK_E), "wire", after="pw", before=tl.m(36),
           quote="JK4: the Charge is never on One (in melee, < 10 yd)"),
         FW(tl, starts(JK_SWP, JK_E), 0, 36,
            "JK10 gate (`jk:296` / 1451721 phase mask 2): no priest spell above 50 %; Shadow Word: Pain only in phase 2")]
    tl.do(36, [])
    a += tl.acts()
    st2 = Step("Bat", "One pulls Jeklik as a player and holds melee (no swing); Mago is summoned and attacks from range: her yell, Bat "
               "Form, size 2, slot 2 in progress; Swoop, Pierce Armor and Sonic Burst on their timers; the Charge on Mago, never on One",
               a, c)
    # ---- JK8: the cave bats at 40 s -- each on a random party member
    a = [mark("cb0")] + rehold(JK)
    tl2 = TL("trtA", "c", anchor=(att(JK_E), "wire", "pw"))
    tl2.do(36.5, [])
    tl2.do(52, [])
    c = [E(JK_BATS, "chat", after="cb0", within=12, mn=1, mx=1,
           quote="JK8 (`jk:169-171` / 1451715 step 0, text 309203): the emote at 40 s, once; cb0 is 36-37.7 s after the attack, so "
                 "this is the 40 s emote"),
         E("seen %d hp" % BAT_E, "wire", after="cb0", within=14, mn=6, mx=6,
           quote="JK8 (`jk:172` loop of 6 / 1451715 steps 1-6): the six Bloodseeker Bats 11368"),
         E("target %d -> player" % BAT_E, "wire", anchor="seen %d hp" % BAT_E, anchor_log="wire", after="cb0", within=3, mn=6,
           per_caster=True,
           quote="JK8 RANDOM (`jk:177-178` random attacker / 1451715 attack target random): each of the six bats on a party member "
                 "(`player` is One, `player-<guid>` Mago; counted per bat, the first guid: six bats on one player are six); which one "
                 "is the roll, the step reads only that every bat took a party member (both first runs rolled all six on Mago)"),
         E("entry %d" % BAT_E, "chat", after="cn", before="cne", mn=1,
           quote="JK8 (`jk:166-185` / 1451715): the bats in `.npc near` (a presence read only: it lists dead units too, so no count is "
                 "taken from it)")]
    # the read comes after the step's 52 s hold: at the step's start (36.5 s) the six bats are not yet spawned at 40 s
    a += tl2.acts() + [mark("cn"), say(".npc near 40", "FALLBACK, a GM read: the bats near her"), w(2.5), mark("cne")]
    st3 = Step("Cave bats", "At 40 s Jeklik calls six Bloodseeker Bats from the cave; each goes for One or Mago", a, c)
    # ---- JK1, JK3: the wipe -- the evade home at once, Bat Form off, her size, slot 2 failed, channeling again
    a = [say(".bot remove Mago", "FALLBACK: Mago logs out, so One's death empties her threat list (a god bot would hold her)"), w(3)]
    a += die_acts("gd", "wp") + up_acts(10)
    a += [pick(JK, every=0.5, mx=16), w(0.5), mark("hg"), say(".gps", GPS), wait_for("chat", "X: ", 20, after="hg"), w(1),
          lua("return 'jk3 home=' .. ((trtdistto(%g, %g) < 5) and 'yes' or 'no')" % JK_HOME,
              "JK3: her distance to her home (as_rows:611)"), w(0.5),
          CLEAR]
    acts, ws = slot_read(JK_SLOT, "ws", 2, "JK1 (`jk:110` / 1451702 step 2, `37, 2, 2`): slot 2 failed after the wipe")
    a += acts + [w(1), mark("wend")]
    c = [god_check("gd")] + die_checks("gd", JK_E, JK, "wend") + [
         E("jk3 home=yes", "lua", after="hg", within=25, mn=1,
           quote="JK3 (`jk:148-149` Respawn + NearTeleportTo home / 1451702 step 4 teleport home): the evade, home at once"),
         E("aura- %d %d" % (JK_E, JK_BATFORM), "wire", after="gd", within=20, mn=1,
           quote="JK3 (C++: Respawn; rows: the evade removes her auras): Bat Form 23966 is gone at the evade; UNSOURCED: that the C++ "
                 "`Respawn()` of a live creature clears Bat Form (`jk:148`) -- if red on w2 only, the C++ is read before it is called a rows defect"),
         E("-> 1.00 [0xf1300038b500c02f]", "wire", after="gd", within=25, mn=1,
           quote="JK1 (`jk:112`/`118` / 1451702 step 1, 1451703 step 1): her size changes back from 2.0 (Reset 1.5, then home 1.0); the "
                 "reset lands at the death, before the `.die` mark"),
         E("aura+ %d %d" % (JK_E, JK_CHANNEL), "wire", after="gd", within=30, mn=1,
           quote="JK1 (`jk:117` / 1451703 step 0): Green Channeling again at home, read from the wire (`UnitBuff` does not list a channel "
                 "aura)"),
         ws]
    st4 = Step("Wipe", "Mago leaves, One dies: Jeklik evades, is home at once, Bat Form off, her size her own, slot 2 failed, channeling again",
               a, c)
    add("zg-jeklik-bat", "Jeklik",
        "Zul'Gurub: High Priestess Jeklik, the bat -- at rest, the aggro, her four bat spells, the Charge on Mago, the cave bats, the "
        "wipe (JK1-JK8)",
        finish(setup, [party, st1, st2, st3, st4]), 190,
        ["Measures W2, JK1-JK8: her rest (Green Channeling, slot 2 failed), the aggro (yell, Bat Form, size 1.5 -> 2.0, slot 2 in "
         "progress), Swoop / Pierce Armor / Sonic Burst on their timers, the Charge on the nearest player 10-40 yd (Mago), the six cave "
         "bats at 40 s each on a party member, the wipe's evade (home at once, Bat Form off, her size, slot 2 failed, channeling again).",
         "JK9 (the 1 s gap between her spells) is U and claimed by no card (D3). D2 and D21 are fixed in the rows delta; the card reads "
         "the Charge's target and the bats' count and targets.",
         "Mago joins at Pagle's Point (b221's spot), out of her sight, and is summoned after the pull; he is god. He leaves before the "
         "wipe so One's death ends the fight."],
        god_off=GOD_OFF,
        trash_why=TRASH_WHY)


# the spots the LoS probe reads from: (label, x, y, floor, why). The platform is bumpy and has floor only on its west, north and
# south-west side; the first eight spots with one standable floor near 144.8 (vmapfloor), nearest to the planned 12-17 yd marks
JK_LOS_SPOTS = [("c1", -12291.7, -1370.18, 146.15, "12 yd north"),
                ("c2", -12289.7, -1366.18, 145.58, "16 yd north"),
                ("c3", -12301.7, -1370.2, 144.87, "17 yd north-west"),
                ("c4", -12301.7, -1382.18, 145.18, "12 yd west"),
                ("c5", -12306.7, -1380.18, 143.36, "17 yd west"),
                ("c6", -12299.7, -1386.18, 144.8, "11 yd south-west"),
                ("c7", -12303.6, -1392.1, 144.72, "17 yd south-west"),
                ("c8", -12301.6, -1390.1, 144.74, "14 yd south-west")]


def card_jeklik_los():
    setup = solo_setup("Setup: a new instance at High Priestess Jeklik, the world proof (W2)", JK_G, JK,
                       pre_out=pre_out_bots(["Mago"]),
                       extra_chk=[entry_check(JK_E, after="ub")])
    party = party_step(["Mago"])
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Jeklik's sight, where Mago joins"), w(4)]
    a += join_acts(["Mago"], role="ranged", attack=False)
    a += hop_to(JK_G, "One (GM) at Jeklik's spot, beside her home", wait=2)
    a += [mark("jn"), say(".summon Mago", "FALLBACK: Mago onto One, who stands at her home"), w(1.5),
          say(".bot stay Mago", "the player's own bot command: Mago holds where the summon put him, at her home"), w(0.5),
          mark("mn"), lua(NEAR % ("Mago", "Mago"), "Mago beside One at her home"), w(0.5),
          mark("mc"), lua("return 'mago combat=' .. trtcombat('Mago')", "Mago is out of any fight"), w(0.5)]
    c = [god_premise("Mago"), near_premise("Mago"),
         E("party=Mago near=yes", "lua", after="mn", within=3, mn=1, premise=True,
           quote="Mago stands beside One at Jeklik's home after the summon; otherwise the reads below do not measure her home"),
         E("mago combat=no", "lua", after="mc", within=3, mn=1, premise=True,
           quote="Mago is out of any fight at her home; otherwise the spot he stands on is not a read of rest")]
    st1 = Step("Join", "Mago joins at Pagle's Point, is summoned to Jeklik's home and stays there; no combat", a, c)
    a = []
    c = []
    for lab, x, y, fz, why in JK_LOS_SPOTS:
        fb = FLOOR.go(309, x, y, fz, "%s of Jeklik's home, on the platform's floor" % why)
        a += [say(fb, "FALLBACK: One (GM) at the spot %s, %s of her home" % (lab, why)), w(2),
              CLEAR, mark("g" + lab), say(".gps", GPS), wait_for("chat", "X: ", 20, after="g" + lab), w(0.5),
              lua("return 'los %s dist=' .. string.format('%%.1f', trtdistto(%g, %g))" % (lab, JK_HOME[0], JK_HOME[1]),
                  "One's distance to Jeklik's home, where Mago stands (a GM `.gps` with nothing selected reads One)"), w(0.5),
              pick("Mago", every=0.5, mx=8), mark("l" + lab), say(".los", "FALLBACK, a GM read: One at %s sees Mago, or not" % lab),
              wait_for("chat", "Target is", 4, after="l" + lab), w(0.5)]
        c.append(E("Target is", "chat", after="l" + lab, within=4, mn=1, premise=True,
                   quote="the `.los` read from %s (%s of her home) was answered, in line of sight or not; the answer is the result, read in the chat log"
                         % (lab, why)))
    st2 = Step("LoS", "One stands on eight spots 12-17 yd from Jeklik's home and reads `.los` on Mago, who stands at her home", a, c)
    add("zg-jeklik-los-probe", "Jeklik",
        "Zul'Gurub: Jeklik, a probe: records `.los` for 8 spots; judged: each read answered",
        finish(setup, [party, st1, st2]), 110,
        ["A PROBE, not a measure: it finds a pull spot on the platform that has line of sight to Jeklik's home, where the Bat card's Mago stands "
         "(the Bat card's pull spot has none: the server answers \"Target is NOT in line of sight.\").",
         "One stands on eight spots (11-17 yd north, north-west, west and south-west of her home; there is no floor south or east of it), selects Mago and says `.los`. "
         "The card judges only that each read was answered; the answers themselves (in line of sight or NOT) are the result, in the chat log, "
         "with One's distance to her home beside each.",
         "No pull, no combat: Jeklik is never attacked."],
        god_off=None,
        trash_why=TRASH_WHY)


def card_jeklik_priest():
    setup = solo_setup("Setup: a new instance at High Priestess Jeklik, the world proof (W2)", JK_G, JK,
                       extra_chk=[entry_check(JK_E, after="ub")])
    # ---- JK10-JK17: the transform at 50 % and 34 s of phase 2 from its aura line
    tl = TL("trtP", "q", anchor=("aura- %d %d" % (JK_E, JK_BATFORM), "wire", "pp"))
    a = pull_boss(JK_E, JK, JK_G)
    a += [w(2)] + push_to(JK, 30, mk="p30", dmg=JK_PUSH, pre="pp")
    a += [wait_for("wire", "aura- %d %d" % (JK_E, JK_BATFORM), 5, after="pp", mk="pt",
                   c="the transform at 50 %: phase 2's clock"), stamp("trtP")]
    a += [pick(JK, every=0.5, mx=16), w(0.5), FACE]  # the melee hold is already on from the pull; a second `melee = true` is refused
    tl.do(34, [])
    c = [prem_att(JK_E),
         E("aura- %d %d" % (JK_E, JK_BATFORM), "wire", after="pp", within=60, mn=1,
           quote="JK10: Bat Form off under 50 % (`jk:159` / 1451706 step 0)"),
         E("scale %d 2.00 -> 1.50" % JK_E, "wire", after="pp", within=60, mn=1,
           quote="JK10: size 1.5 (`jk:161` / 1451706 step 2)"),
         W(tl, "start %d by %d at player" % (JK_MIND, JK_E), 1, 7,
           "JK13: Mind Flay first 2 s on the random attacker = One (`jk:101`, `:341-343` / 1451723 2000, target 4); next >= 27 s",
           mn=1, mx=1),
         W(tl, "start %d by %d at player" % (JK_SWP, JK_E), 8, 15,
           "JK11: SW:P first 9 s (`jk:99` / 1451721 9000); next >= 17 s", mn=1, mx=1),
         W(tl, starts(JK_SCREECH, JK_E), 11, 34,
           "JK15: Screech first 12 s (`jk:97` / 1451725 12000); next 30 s later; the C++ screech comes last in a priority chain "
           "(`jk:373-389`), so it can come at the end of the step (C++ at +28 s)", mn=1, mx=1),
         W(tl, starts(JK_HEAL, JK_E), 19, 27,
           "JK12: Great Heal first 20 s (`jk:102` / 1451722 20000); next >= 39 s", mn=1, mx=1),
         W(tl, JK_HEAL_EMOTE, 19, 27, "JK12: its emote (`jk:326` / 1451722 step 1)", log="chat", mn=1, mx=1),
         W(tl, "start %d by %d at player" % (JK_CURSE, JK_E), 25, 34,
           "JK14: Curse of Blood first 26 s (`jk:100` / 1451724 26000); the Great Heal's 4 s cast (`jk:55` comment) can hold it",
           mn=1, mx=1),
         W(tl, "Curse of Blood", 25, 34,
           "JK14: the SHEET reads the curse on One; the combat log's affliction line", log="combat", mn=1),
         W(tl, JK_BOMB_YELL, 9, 12.5,
           "JK16: first bomb bat at 10 s with her yell (`jk:103`, `:190-198` / 1451726 10000, step 1 309205)",
           log="chat", mn=1, mx=1),
         W(tl, JK_BOMB_YELL, 0, 34,
           "JK16: every 10 s: 10, 20, 30 (the C++ timer runs before the cast hold, `jk:188-205`; rows repeat 10000 exact)",
           log="chat", mn=3, mx=3),
         W(tl, "seen %d hp" % BOMB_E, 9, 34,
           "JK16: the bomb bats themselves (`jk:194` / 1451726 step 0)", mn=3, mx=3),
         W(tl, "spell %d by %d" % (JK_THROW, BOMB_E), 11, 34,
           "JK17: Throw Liquid Fire, first 2 s after the bat (`jk:410` / 1496502 2000)", mn=1),
         W(tl, "go+ %d " % FIRE_GO, 11, 34,
           "JK17: the fire GO where it landed (`jk:444` SPELL_BOMB 19629 summons 177764 / 1496503 cmd 76)", mn=1),
         FW(tl, starts(JK_SWOOP, JK_E), 1, 34,
            "JK10: no bat spell after the transform (phase 1 spells only in `!PhaseTwo`, `jk:227` / 1451713 phase mask 1)"),
         FW(tl, "seen %d hp" % BAT_E, 0, 34,
            "JK10: no cave bats under 50 % (`jk:167` `> 50` / 1451715 phase mask). If red on w2 only with her health over 50 % "
            "after a Great Heal, the push target is too high, not a defect")]
    a += tl.acts()
    st1 = Step("Priestess",
               "One pulls Jeklik, holds melee and pushes her under 30 %: at 50 % Bat Form goes, she lands at size 1.5; then 34 s of "
               "the priestess: Mind Flay, Shadow Word: Pain, Screech, Great Heal with its emote, Curse of Blood, a bomb bat every 10 s "
               "with her yell, its Liquid Fire leaving fire on the ground", a, c)
    # ---- JK18/JK19: her death -- the yell, Hakkar Power Down, slot 2, the bomb bats gone
    a = [mark("dpre"),
         gm_kill(JK, mk="dd", c="FALLBACK: one GM hit over her whole health (the raid's damage; the death is read)"),
         w(3), w(8)]
    acts, ds = slot_read(2, "ds", 3, "JK19: slot 2 done (`jk:139` / 1451705 step 1)")
    a += acts + gps_probe("dz") + [mark("dend")]
    c = [E("hp- %d 0/" % JK_E, "wire", after="dpre", within=20, mn=1, premise=True,
           quote="she died (the raid's damage, `.damage`); otherwise the death's yell, Hakkar Power Down and slot 2 cannot be judged"),
         E(JK_DEATH_YELL, "chat", after="dpre", within=20, mn=1, mx=1,
           quote="JK19: death yell (`jk:136` / 1451705 step 0, 309202)"),
         ds,
         E("gone %d " % BOMB_E, "wire", after="dpre", within=20, mn=1,
           quote="JK18: the bomb bats are removed when she is not in progress (`jk:457-464` / 1496504-05, condition 309311, "
                 "every 0.5 s)"),
         F("spell %d by %d" % (JK_THROW, BOMB_E), "wire", after="dpre", before="dend",
           anchor="hp- %d 0/" % JK_E, anchor_log="wire", plus=3,
           quote="JK18: no throw 3 s after her death")]
    st2 = Step("Death", "One kills Jeklik: her death yell, slot 2 done; the bomb bats leave. JK19 (Hakkar Power Down 24693, `jk:142` / "
               "1451705 step 2) is not readable: a triggered cast that finds no target (Hakkar far away) sends nothing on the wire", a, c)
    add("zg-jeklik-priest", "Jeklik",
        "Zul'Gurub: High Priestess Jeklik, the priestess -- under 50 %, her five priest spells, the bomb bats and their fire, her "
        "death (JK10-JK19)",
        finish(setup, [st1, st2]), 150,
        ["Measures W2, JK10-JK19: under 50 % Bat Form off and size 1.5; Mind Flay, Shadow Word: Pain, Screech, Great Heal with its "
         "emote, Curse of Blood on their first timers (counted from the transform: the phase-2 timers run only in phase 2 on both "
         "worlds); a bomb bat every 10 s with her yell, its Liquid Fire and the fire GO 177764; her death (yell, slot 2 "
         "done) and the bomb bats removed. JK19 (Hakkar Power Down) is E: a triggered cast with no target sends nothing.",
         "One alone: every random-attacker pick has one candidate. The push goes to 30 % (D1 and the Great Heal's margin)."],
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Marli
ML_E = 14510
ML = "High Priestess Mar'li"
ML_G = 49258
SPAWN_E = 15041
SPAWN = "Spawn of Mar'li"
EGG_GO = 179985  # ml:32; state 1 = ready, 0 = active (ml:113-114 / :148)
ML_SLOT = 4  # TYPE_MARLI (as_rows:785 `37, 4, 1`)
ML_HATCH = 24083
ML_LEVEL = 24312
ML_VOLLEY = 24099
ML_DRAIN = 24300
ML_AGGR = 24109
ML_THRASH = 3391
ML_POWER = 24693
ML_YELL = "Unleash your venom"  # rows 309403; the C++ -1309005 text is UNSOURCED
ML_HATCH_YELL = "Aid me my brood"  # rows 309404 (3091062 step 0); the C++ -1309007 text is UNSOURCED
ML_DEATH = "Hakkar controls me no longer"  # rows 309406; the C++ -1309008 text is UNSOURCED
ML_SPIDER = 24084  # Spider Form (ml:42-48)
ML_BACK = 24085  # Transform Back
ML_WEBS = 24110  # Enveloping Webs
ML_CHARGE = 22911  # Charge
ML_POISON = 24111  # Corrosive Poison
ML_SPIDER_YELL = "make of me your avatar"  # rows 309405 "Shadra, make of me your avatar!" (3091064 step 1); the C++ -1309006 text is UNSOURCED


def card_marli():
    setup = solo_setup("Setup: a new instance at High Priestess Mar'li, the world proof (W2)", ML_G, ML,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(ML_E, after="ub"),
                                  E("go+ %d state 1" % EGG_GO, "wire", after="ub", within=60, mn=4, premise=True,
                                    quote="ML1 premise: her eggs stand ready (state 1) in the new instance")])
    party = party_step(["Two"])
    # ---- ML1: before the pull -- Two joins at Pagle's Point, out of her sight
    a = hop_to(ML_G, "One (GM) at Marli's spot", wait=2)
    acts, j0s = slot_read(ML_SLOT, "j0s", 0,
                          "ML1 (ml:101-103 / 1451032 -> 3091060 step 0, `37, 4, 0`): slot 4 not started before the pull", premise=True)
    a += acts + [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Marli's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    c = [j0s, god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight at Pagle's Point before the pull; otherwise ML4 has one candidate")]
    st1 = Step("Join", "Two joins at Pagle's Point and stays there; slot 4 not started before the pull", a, c)
    # ---- ML2, ML5, ML6, ML9, ML15: the pull -- the aggro, slot 4, the four eggs and their spawn, her troll spells
    tl = TL("trtA", "t", anchor=(att(ML_E), "wire", "pw"))
    a = pull_boss(ML_E, ML, ML_G)
    a += [say(".summon Two", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
          say(".bot follow Two", "the player's own bot command"), w(0.5),
          say(".bot attack Two", "the player's own bot command: Two attacks One's target (the second threat, the tank)"), w(1),
          mark("tn"), lua(NEAR % ("Two", "Two"), "Two beside One after the summon"), w(0.5)]
    acts, t1s = slot_read(ML_SLOT, "t1s", 1,
                          "ML2 (ml:136-137 / 1451033 step 1, `37, 4, 1`): slot 4 in progress at the aggro", tl, 5)
    tl.do(6, [mark("lv1"), lua("TargetByName('%s', true) trtL1 = UnitLevel('target') return 'ml5 lv1=' .. tostring(trtL1)" % esc(SPAWN),
                               "ML5: a spawn's level"), w(0.5)])
    tl.do(16, [pick(SPAWN, every=0.5, mx=4), mark("lv2"),
               say(".npc info", "FALLBACK, a GM read: the server's level of the spawn One targets, 16 s after the hatch"), w(1.5),
               lua("return 'ml5 client lv2=' .. tostring(UnitLevel('target'))", "info only: the client's level of the same spawn"), w(0.5)])
    tl.do(18.5, [])
    c = [prem_att(ML_E),
         E(ML_YELL, "chat", after="pw", within=10, mn=1, mx=1,
           quote="ML2 (ml:133 / 1451033 step 0, text 309403): the aggro yell, once; the C++ -1309005 text is UNSOURCED"),
         t1s,
         W(tl, ML_HATCH_YELL, 0, 5,
           "ML2 (ml:141 / 3091062 step 0, text 309404): the hatch line, once; the SHEET calls it an emote, the rows a yell, the chat "
           "match does not depend on the type", log="chat", mn=1, mx=1),
         W(tl, lo=0, hi=5, quote="ML2 (ml:142 / 3091062 step 1): Hatch 24083 cast by her", mn=1, **cast(ML_HATCH, ML_E)),
         W(tl, "seen %d hp" % SPAWN_E, 0, 5,
           "ML2 (ml:144-150 / 3091062 steps 2-5): the four Spawn of Mar'li at the pull", mn=4, mx=4),
         W(tl, "go~ %d state 1 -> 0" % EGG_GO, 0, 5,
           "ML2 (ml:148 / 3091063 step 1): the four nearest eggs open (state 1 -> 0)", mn=4, mx=4),
         W(tl, "spell %d by %d" % (ML_LEVEL, SPAWN_E), 2, 18,
           "ML5 (ml:385-389 / 1504131 3000): Level Up every 3 s per spawn; four spawn x five ticks in 16 s, at least eight read (a "
           "spawn out of the stream is not counted)", mn=8),
         E("Level: 63.", "chat", after="lv2", within=3, mn=1, any_=["Level: 64.", "Level: 65."],
           quote="ML5 (ml:385-389 `SetLevel(GetLevel()+1)` every 3 s / 1504131 3000 -> 3091070): five ticks by 16 s on a template 59-60 spawn "
                 "(creature_template 15041), read on the server (`.npc info`); >= 63 allows one missed tick"),
         E("Entry: 15041.", "chat", after="lv2", within=3, mn=1, premise=True,
           quote="the `.npc info` read is on a Spawn of Mar'li"),
         W(tl, lo=0, hi=5, mn=1, quote="ML9 (ml:95, :250-253 / 1451038 first 0): Aggrandir 24109 cast by her at once (its start; the cast "
                                       "finds no targets on both worlds, so no aura lands)", **cast(ML_AGGR, ML_E)),
         FW(tl, starts(ML_AGGR, ML_E), 5, 9.5,
            "ML9 (ml:255 `urand(10000, 20000)` / 1451038 repeat 10000-20000): the cast finds no target, so no aura lands and "
            "`!HasAura` never blocks; the next cast is the 10-20 s repeat, never before 10 s"),
         W(tl, starts(ML_AGGR, ML_E), 0, 18.5, "ML9: the first cast at once and at most one repeat (>= 10 s) within 18.5 s", mn=1, mx=2),
         W(tl, starts(ML_THRASH, ML_E), 4, 9,
           "ML15 (ml:94 / 1451044 5000): Thrash first at 5 s, once in this window; the next is >= 15 s", mn=1, mx=1),
         W(tl, "extra attacks through Thrash", 4, 18.5,
           "ML15 (ml:94): the SHEET's read of Thrash in the combat log (the extra attacks)", log="combat", mn=1),
         W(tl, starts(ML_VOLLEY, ML_E), 14, 18.5,
           "ML6 (ml:87 / 1451036 15000): Poison Volley first at 15 s, once in this window", mn=1, mx=1),
         E("party=Two near=yes", "lua", after="tn", within=5, mn=1, premise=True,
           quote="Two is beside One after `.summon Two`, before the 20 s eggs; otherwise ML4 has one candidate")]
    # the melee hold is already on from the pull; a second `melee = true` is refused (card-parse), so the reads' pick is re-held
    a += tl.acts() + [pick(ML, every=0.5, mx=6), w(0.5), FACE]
    st2 = Step("Troll", "One pulls Mar'li and holds melee (no swing); Two is summoned and tanks: her yell, slot 4 in progress, four "
               "eggs hatch into spawn that level up every 3 s; Aggrandir at once, Thrash at 5 s, Poison Volley at 15 s", a, c)
    # ---- ML4, ML7, ML8: the 20 s eggs -- one to four more, each spawn on a party member; Drain Life at 30 s
    tl2 = TL("trtA", "s", anchor=(att(ML_E), "wire", "pw"))
    tl2.do(34.5, [])
    c = [W(tl2, "go~ %d state 1 -> 0" % EGG_GO, 19, 25,
           "ML8 (ml:88, :233-245 / 1451039 20000 -> 3091071-74): one to four more eggs open at 20 s", mn=1, mx=4),
         W(tl2, "seen %d hp" % SPAWN_E, 19, 25, "ML8 (ml:88, :233-245): the new spawn", mn=1, mx=4),
         W(tl2, "target %d -> player" % SPAWN_E, 19, 28,
           "ML4 RANDOM (ml:177-180 / 3091063 step 0, attack target random): each new spawn goes for a random attacker, `player` "
           "(One) or `player-<guid>` (Two); which one is the roll", mn=1),
         E(starts(ML_DRAIN, ML_E), "wire", after=tl2.m(28), within=6, mn=1, mx=1,
           quote="ML7 (ml:91, :225-228 / 1451037 30000): Drain Life first at 30 s on her victim, once in this window (counted from this "
                 "step's own clock mark: a window after `pw` is cut at the end of the Troll step)"),
         F("aura+ %d 24084" % ML_E, "wire", after=tl2.m(19), before=tl2.m(33),
           quote="ML10 gate (still the troll before 35 s): Hakkar Power Down 24084 is not cast")]
    a = tl2.acts()
    st3 = Step("Spawn", "At 20 s one to four more eggs hatch; each new spawn goes for One or Two; Drain Life at 30 s", a, c)
    # ---- ML1: the wipe -- her reset: eggs ready, spawn gone, slot 4 not started
    a = [say(".modify drunk 0", "FALLBACK: One sober first: the Venombroods' Intoxicating Venom 24596 makes him drunk and the "
                                "client slurs a drunk line (`.bot remove Twob ...hic!` found no character, Two stayed and held her)"),
         w(0.5),
         say(".bot remove Two", "FALLBACK: Two logs out, so One's death empties her threat list"), w(3)]
    a += die_acts("gd", "wp") + up_acts(10)
    acts, ws = slot_read(ML_SLOT, "ws", 0,
                         "ML1 (ml:101-103 / 1451032 -> 3091060 step 0, `37, 4, 0`): slot 4 not started after the reset")
    a += acts + [w(1), mark("wend")]
    c = [god_check("gd")] + die_checks("gd", ML_E, ML, "wend") + [
        E("Removal requested for bot", "chat", after="s5", within=6, mn=1, premise=True,
          quote="Premise: Two logged out (`.bot remove`'s reply); a bot left in the fight holds her and she never resets"),
        E("go~ %d state 0 -> 1" % EGG_GO, "wire", after="gd", within=25, mn=5,
          quote="ML1 (ml:105-115 / 1451045 -> 3091060 step 1): every opened egg ready again (state 0 -> 1), at least the 4 + 1 opened"),
        E("gone %d " % SPAWN_E, "wire", after="wp", within=25, mn=5,
          quote="ML1 (ml:119-125 UnSummon / 3091060 step 2): her spawn removed"),
        ws]
    st4 = Step("Wipe", "Two leaves, One dies: Mar'li resets: slot 4 not started, her eggs ready again, her spawn gone", a, c)
    # ---- ML16: her death -- the yell, Hakkar Power Down, slot 4 done
    a = hop_to(ML_G, "One beside Marli at her spot again", wait=2) + [
        mark("dp"), say(".gm off", "One is a player beside Marli"), w(1), say(".gm visible on"), w(0.5),
        wait_for("wire", att(ML_E), 30, after="dp", mk="a2", c="the second pull"), w(1),
        gm_kill(ML, mk="dd", c="FALLBACK: one GM hit over her whole health (the raid's damage; the death is read)"), w(3)]
    acts, ds = slot_read(ML_SLOT, "ds", 3, "ML16 (ml:189 / 1451001 step 0, `37, 4, 3`): slot 4 done")
    a += acts
    c = [E("hp- %d 0/" % ML_E, "wire", after="dp", within=40, mn=1, premise=True,
           quote="she died (the raid's damage, `.damage`); the yell, Hakkar Power Down and slot 4 are read from the marks around it"),
         E(ML_DEATH, "chat", after="dp", within=40, mn=1, mx=1,
           quote="ML16 (ml:186 / 1451034, text 309406): the death yell, once; the C++ -1309008 text is UNSOURCED"),
         ds]
    st5 = Step("Death", "One pulls her again and kills her: her death yell, slot 4 done. ML16 (Hakkar Power Down 24693, ml:192 / 1451001 "
               "step 1) is not readable: a triggered cast that finds no target (Hakkar far away) sends nothing on the wire", a, c)
    add("zg-marli", "Marli",
        "Zul'Gurub: High Priestess Mar'li, the troll -- the aggro and her first four spawn, the spawn levelling up, her troll "
        "spells, the eggs at 20 s, the wipe's reset, her death (ML1, ML2, ML4-ML9, ML15, ML16)",
        finish(setup, [party, st1, st2, st3, st4, st5]), 240,
        ["Measures W2, ML1, ML2, ML4-ML9, ML15, ML16: the aggro (yell, slot 4, the hatch line and Hatch, four spawn, four eggs open), "
         "Level Up on the spawn, Aggrandir at once and not again while she has it, Thrash and Poison Volley on their first timers, "
         "1-4 eggs at 20 s and each new spawn on a party member (RANDOM), Drain Life at 30 s, the wipe's reset (eggs ready, spawn "
         "gone, slot 4 not started), her death.",
         "Two joins at Pagle's Point (b221's spot) and is summoned after the pull, so the first four spawn have One alone to pick and "
         "the 20 s batch has two. Her trash joins the pull (ML3, zg-marli-trash) and is not read here."],
        god_off=GOD_OFF,
        trash_why=TRASH_WHY + "; her own trash joins the pull (ML3) and is read only by zg-marli-trash")


def card_marli_spider():
    setup = solo_setup("Setup: a new instance at High Priestess Mar'li, the world proof (W2)", ML_G, ML,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(ML_E, after="ub")])
    party = party_step(["Two"])
    # ---- ML10: Two joins at Pagle's Point, out of her sight
    a = hop_to(ML_G, "One (GM) at Marli's spot", wait=2)
    a += [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Marli's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight at Pagle's Point before the pull; otherwise the webbed hit on him cannot be judged")]
    st1 = Step("Join", "Two joins at Pagle's Point and stays there, out of Mar'li's sight", a, c, control=True)
    # ---- ML10: the pull and the troll phase, 33 s from the attack start (the transform at 35 s is the next step's)
    tl = TL("trtA", "t", anchor=(att(ML_E), "wire", "pw"))
    a = pull_boss(ML_E, ML, ML_G)
    a += [say(".summon Two", "FALLBACK: onto One (.bot summon is refused in combat)"), w(1.5),
          say(".bot follow Two", "the player's own bot command"), w(0.5),
          say(".bot attack Two", "the player's own bot command: Two attacks One's target (the second threat, the tank)"), w(1),
          mark("tn"), lua(NEAR % ("Two", "Two"), "Two beside One after the summon"), w(0.5)]
    tl.do(33, [])
    a += tl.acts()
    c = [prem_att(ML_E),
         E("party=Two near=yes", "lua", after="tn", within=5, mn=1, premise=True,
           quote="Two is beside One after `.summon Two`, in melee with her; otherwise the webs' wipe on his threat cannot be judged"),
         FW(tl, "aura+ %d %d" % (ML_E, ML_SPIDER), 0, 33,
            "ML10 (ml:90, :310-349 / 1451042 phase 0, 35000): no Spider Form 24084 before 35 s; the transform timer runs from the Reset, "
            "decremented in both forms")]
    st2 = Step("Troll", "One pulls Mar'li and holds melee (no swing); Two is summoned and tanks for 33 s", a, c)
    # ---- ML10, ML12-ML14: the spider from its aura line -- its yell, Corrosive Poison at 1 s, the webs at 5 s, the Charge 1 s after
    # the webs, and the webs' threat wipe on the webbed player (ML13)
    tl2 = TL("trtS", "p", anchor=("aura+ %d %d" % (ML_E, ML_SPIDER), "wire", "sp0"))
    a = [mark("sp0"), lua(THREAT_LUA + " return 'threat fns'", "the `.list threat` parse"), lua("return trtthr0()", "the parse armed"), w(0.2),
         wait_for("wire", "aura+ %d %d" % (ML_E, ML_SPIDER), 10, after="sp0", mk="sp", c="the spider's aura: its clock"), stamp("trtS"),
         say(".bot strategy +passive Two", "FALLBACK: Two takes no action from the spider on (no swing, no Revenge), so his threat right after the webs is the webs' own"), w(0.5)]
    a += rehold(ML)
    a += [wait_for("wire", "spell %d by %d hit on" % (ML_WEBS, ML_E), 15, after="sp", mk="wb", c="the webs landed"), w(0.3),
          pick(ML, every=0.5, mx=16), w(0.3), mark("th"), say(".list threat", "FALLBACK, a GM read: her threat list right after the webs"), w(1.5),
          lua("return 'ml13 two=' .. tostring(trtthr('Two'))", "ML13: Two's threat on her after the webs hit him"), w(0.5),
          say(".bot strategy -passive Two", "FALLBACK, restore: Two acts again (`+passive` is saved with the bot)"), w(0.5)]
    # the melee hold is already on from this step's first rehold; a second `melee = true` in one step is refused (card-parse),
    # so the reads' pick is re-held without it
    a += [pick(ML, every=0.5, mx=16), w(0.5), FACE]
    tl2.do(30, [])
    a += tl2.acts()
    c = [E("aura+ %d %d" % (ML_E, ML_SPIDER), "wire", after="sp0", within=6, mn=1, mx=1,
           quote="ML10 (ml:90, :318 / 1451042 35000 -> 3091064 step 2): Spider Form 24084 on her at 35 s; counted from this step's own "
                 "mark sp0 (= the attack + 33-34.2 s): a window after `pw` is cut at the end of the Troll step"),
         E(ML_SPIDER_YELL, "chat", after="sp0", within=10, mn=1, mx=1,
           quote="ML10 (ml:317 / 3091064 step 1, text 309405): the transform yell, once; the C++ -1309006 text is UNSOURCED"),
         W(tl2, starts(ML_POISON, ML_E), 0.5, 5,
           "ML14 (ml:92, :301-307 / 1451041 phase 1 1000): Corrosive Poison 24111 first 1 s after the transform; the next is >= 26 s later",
           mn=1, mx=1),
         W(tl2, starts(ML_WEBS, ML_E), 4, 9,
           "ML12 (ml:93, :262-272 / 1451040 phase 1 5000): Enveloping Webs 24110 at 5 s of the spider", mn=1, mx=1),
         E("Threat list for", "chat", after="th", within=3, mn=1, premise=True,
           quote="the `.list threat` read answered; otherwise its silence and the parse cannot be judged"),
         E("spell %d by %d hit on player-" % (ML_WEBS, ML_E), "wire", after="sp", within=15, mn=1, premise=True,
           quote="Two was webbed: the webs' hit on a bot (`player-<guid>`); otherwise the threat wipe cannot be judged"),
         E("ml13 two=0", "lua", after="th", within=4, mn=1,
           quote="ML13 (ml:195-206 `modifyThreatPercent(-100)` / 1451035 event 36 on 24110 -> cmd 29 -100): the webs' hit takes the "
                 "webbed player's threat to 0"),
         FW(tl2, starts(ML_VOLLEY, ML_E), 0, 30,
            "ML10 (ml:215 / 1451036 phase mask): no troll spell (Poison Volley 24099) as the spider; the troll timers run in the troll "
            "branch only")]
    st3 = Step("Spider", "At 35 s Mar'li yells and takes Spider Form; Corrosive Poison at 1 s, Enveloping Webs at 5 s; the webbed "
               "players' threat is gone. ML12's Charge 22911 (ml:268, :274-282 / 3091066 steps 1-4 delay 1, on her top attacker) is not "
               "readable: with a melee top attacker the cast is refused before a start (Charge has a minimum range), and neither world "
               "shows a line; the webs' threat wipe (ML13) is the read of that branch", a, c)
    # ---- ML11: back to the troll at 70 s (35 s after the spider)
    a = [mark("tb0")] + rehold(ML)
    tl.do(79, [])
    a += tl.acts()
    c = [E("start %d by %d" % (ML_BACK, ML_E), "wire", after="tb0+3", within=8, mn=1, mx=1,
           quote="ML11 (ml:334 / 3091065 step 1): Transform Back 24085 cast by her, 35 s after the spider came (the spider's step ends "
                 "30 s in, so this step's start is spider + 30 s; counted from its own mark: a window after `pw` is cut at the end of the "
                 "Troll step). Not read: the aura 24084's removal, the transform is not an aura removal on the wire"),
         F(starts(ML_WEBS, ML_E), "wire", after="tb0+8", within=5,
           quote="ML11 (ml:329-343 / 1451043): no Enveloping Webs 24110 as the troll; its timer runs only in the spider branch")]
    st4 = Step("Troll again", "At 70 s Mar'li casts Transform Back: Spider Form gone, her own model", a, c)
    add("zg-marli-spider", "Marli",
        "Zul'Gurub: High Priestess Mar'li, the spider -- to the spider at 35 s, Corrosive Poison, the webs and the Charge, the webbed "
        "threat, back to the troll at 70 s (ML10-ML14)",
        finish(setup, [party, st1, st2, st3, st4]), 200,
        ["Measures W2, ML10-ML14: Spider Form at 35 s with its yell, Corrosive Poison at 1 s and the webs at 5 s of the spider, the "
         "webbed bot's threat at 0 on her list, Transform Back at 70 s.",
         "Not read: the weapon damage changes (+35 % / +1 %); the Charge 1 s after the webs (ML12), refused before any line with a melee "
         "top attacker."],
        trash_why=TRASH_WHY + "; her own trash joins the pull (ML3) and is read only by zg-marli-trash")


def card_marli_trash():
    setup = solo_setup("Setup: a new instance at High Priestess Mar'li, the world proof (W2)", ML_G, ML,
                       extra_chk=[entry_check(ML_E, after="ub"),
                                  E("seen 14880 hp", "wire", after="ub", within=60, mn=1, premise=True,
                                    any_=["seen 14532 hp", "seen 11338 hp", "seen 11370 hp"],
                                    quote="ML3 premise: her trash stands in the new instance")])
    a = pull_boss(ML_E, ML, ML_G) + [w(15), mark("pe")]
    c = [prem_att(ML_E),
         E("attack start by 14880 on", "wire", after="a", within=14, mn=1,
           any_=["attack start by 14532 on", "attack start by 11338 on", "attack start by 11370 on"],
           quote="ML3: Mar'li in progress sends her idle live trash at her victim (in:202-216 / 1451031 -> 3091003 -> 3091004 cmd 26)"),
         E("attack start by 14880 on player", "wire", after="a", within=14, mn=1,
           any_=["attack start by 14532 on player", "attack start by 11338 on player", "attack start by 11370 on player"],
           quote="ML3: the trash takes her victim (One, the only player)")]
    st = Step("Pull", "One pulls Mar'li alone and holds melee (no swing) for 15 s: her idle trash comes at One", a, c)
    add("zg-marli-trash", "Marli", "Zul'Gurub: High Priestess Mar'li's trash joins her fight (ML3)",
        finish(setup, [st]), 90,
        ["Measures W2, ML3: at Mar'li's pull her idle trash (14880, 14532, 11338, 11370) attacks her victim within 14 s.",
         "D5 (rows 200 yd vs the C++ area 3379) is not separable by this card: it reads that the trash comes, not from how far."],
        trash_why="the card's subject is her trash: it stays alive so the pull can bring it in")


# ---------------------------------------------------------------- Gurubashi Bat Rider (trash)
BR_E = 14750
BR = "Gurubashi Bat Rider"
BR_G = 49193
BR_NEIGHBOURS = [(49121, "Gurubashi Headhunter"), (49120, "Gurubashi Headhunter"),
                 (49190, "Bloodseeker Bat"), (49192, "Bloodseeker Bat"), (49191, "Bloodseeker Bat"),
                 (49122, "Hakkari Witch Doctor")]
BR_SHOUT = 23511  # Demoralizing Shout
BR_COMMAND = 5115  # Battle Command
BR_BITE = 16128  # Infected Bite
BR_THRASH = 3391  # Thrash
BR_CONCOCTION = 24024  # Unstable Concoction
BR_EMOTE_FIRE = "becomes fully engulfed in flames"  # rows 309103
BR_EMOTE_CRAZED = "gets a crazed look in his eye"  # rows 309104
BR_EMOTE_STEM = "gets a crazed look"  # the gate's short form of 309104
BR_PUSH = 1000  # the push's hit: his max health is UNSOURCED


def card_bat_rider():
    setup = solo_setup("Setup: a new instance at Gurubashi Bat Rider 49193, the world proof (W2)", BR_G, BR,
                       extra_chk=[entry_check(BR_E, after="ub")])
    # ---- the pack around him, one by one as a GM, the Witch Doctor last for its Voodoo Spirit
    a = kill_neighbours(BR_NEIGHBOURS, mk="c0")
    a += [w(15, "the Witch Doctor's Voodoo Spirit (on its killer, One) ends before the pull (tr:258-295)"), mark("clr")]
    c = dies_premises("c0", [("Gurubashi Headhunter", 2), ("Bloodseeker Bat", 3), ("Hakkari Witch Doctor", 1)])
    st1 = Step("Clear", "The raid clears the Bat Rider's six neighbours one by one (GM)", a, c, control=True)
    # ---- the pull: T12-T16 in 28 s from the attack start
    tl = TL("trtA", "r", anchor=(att(BR_E), "wire", "pw"))
    a = pull_boss(BR_E, BR, BR_G)
    tl.do(26, gps_probe("r26"))
    # the pull's hold is still on in this step; a second `melee = true` is refused by the card reader, so the pick and the
    # face are the spec's rehold without it (the hold follows the player's selection)
    tl.do(27, [pick(BR, every=0.5, mx=16), w(0.5), FACE])
    tl.do(28, [])
    c = [prem_att(BR_E),
         E(log="wire", after="pw", within=12, mn=1,
           quote="T12 (br:41-45 / 1475011 aggro event): the shout at aggro", **cast(BR_SHOUT, BR_E)),
         E("afflicted by Demoralizing Shout", "combat", after="pw", within=12, mn=1,
           quote="T12 (br:41-45 / 1475011 aggro event): the SHEET's read: the debuff on One"),
         W(tl, starts(BR_COMMAND, BR_E), 7, 11,
           "T14 (br:36, :63-66 / 1475013 8000): Battle Command first at 8 s; the next is 25 s later", mn=1, mx=1),
         W(tl, "spell %d by %d no targets" % (BR_COMMAND, BR_E), 7, 12,
           "T14 (br:36, :63-66 / 1475013): the cast finds no targets on both worlds (Battle Command buffs nearby allies only, and the "
           "pack is dead), so no aura lands on him", mn=1),
         W(tl, "start %d by %d at player" % (BR_BITE, BR_E), 5.5, 9.5,
           "T15 (br:37, :71-74 / 1475014 6500): Infected Bite first at 6.5 s on One", mn=1, mx=1),
         W(tl, "start %d by %d at player" % (BR_BITE, BR_E), 20, 25,
           "T15 (br:37, :71-74 / 1475014 6500): then 15 s later", mn=1, mx=1),
         W(tl, starts(BR_THRASH, BR_E), 5, 27,
           "T16 (br:38, :79-82 / 1475015 6000/6000): Thrash at 6 s then every 6 s: 6, 12, 18, 24; a cast that fails waits a "
           "tick", mn=3, mx=5),
         W(tl, "extra attacks through Thrash", 5, 28,
           "T16 (br:38, :79-82 / 1475015): the SHEET's read: the extra attacks through Thrash", log="combat", mn=1),
         FW(tl, "becomes fully engulfed", 0, 28,
            "T13 gate (br:52-58 / 1475012 step 0): no emote above 40 % (one held melee, no swing: he stays near full health); "
            "the `.gps` probe puts a chat line in the window", log="chat", any_=[BR_EMOTE_STEM])]
    a += tl.acts()
    st2 = Step("Fight", "One pulls the Bat Rider as a player and holds melee (no swing) for 28 s: Demoralizing Shout at aggro, "
               "Battle Command at 8 s, Infected Bite at 6.5 s and 21.5 s, Thrash every 6 s", a, c)
    # ---- under 35 %: one emote, the concoction once, then his death
    a = push_to(BR, 35, mk="p35", dmg=BR_PUSH, pre="pc") + [w(6), mark("pce")]
    a += [gm_kill(BR, mk="bk", c="FALLBACK: the Bat Rider killed by one GM hit if the concoction left him alive"), w(2)]
    c = [E(BR_EMOTE_FIRE, "chat", after="pc", before="pce", mn=1, mx=1, any_=[BR_EMOTE_CRAZED],
           quote="T13 (br:52-58 / 1475012 step 0, 309103 or 309104): one of the two emotes under 40 %; the count is of either "
                 "line: one emote, once"),
         E(log="wire", after="pc", before="pce", mn=1,
           quote="T13 (br:60 / 1475012 step 1): Unstable Concoction", **cast(BR_CONCOCTION, BR_E)),
         E(starts(BR_CONCOCTION, BR_E), "wire", after="pc", before="pce", mx=1, quote="once")]
    st3 = Step("Concoction", "One pushes the Bat Rider under 35 %: one of his two emotes, Unstable Concoction; then he is killed",
               a, c)
    add("zg-bat-rider", "_trash",
        "Zul'Gurub: Gurubashi Bat Rider -- the shout at aggro, Battle Command, Infected Bite, Thrash, the concoction under 40 % "
        "(T12-T16)",
        finish(setup, [st1, st2, st3]), 170,
        ["Measures W2, T12-T16: Demoralizing Shout at aggro, Battle Command, Infected Bite and Thrash on their timers, under 40 % "
         "one of his two emotes and Unstable Concoction once.",
         "The six static neighbours of Witch Doctor 49122 (a25k3-bot's list) are killed one by one first, the Witch Doctor last "
         "with 15 s for its Voodoo Spirit; then the pull is the Bat Rider alone. D1: the push goes to 35 %."],
        trash_why="the subject is a trash unit in a pack: its six static neighbours are killed one by one first (GM, one hit each), "
                  "so the pull is the Bat Rider alone")


# ---------------------------------------------------------------- Hakkari Witch Doctor (trash)
WD_E = 11831
WD = "Hakkari Witch Doctor"
WD_G = 49122
WD_NEIGHBOURS = [(49121, "Gurubashi Headhunter"), (49120, "Gurubashi Headhunter"),
                 (49190, "Bloodseeker Bat"), (49192, "Bloodseeker Bat"), (49191, "Bloodseeker Bat"),
                 (49193, "Gurubashi Bat Rider")]
WD_OUT = ".go xyz -11990.1 -1480.2 82.5 309"  # a25k3-bot: One 15 yd east of 49122 (green)
TOAD_E = 15010
WD_SPIRIT_E = 15009


def card_witch_doctor():
    setup = solo_setup("Setup: a new instance at Hakkari Witch Doctor 49122, the world proof (W2)", WD_G, WD,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(WD_E, after="ub")])
    party = party_step(["Two"])
    # ---- Step 1: Two joins at Pagle's Point, out of the Witch Doctor's sight
    a = hop_to(WD_G, "One (GM) at the Witch Doctor's spot", wait=2)
    a += [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of the Witch Doctor's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight at Pagle's Point before the pull; otherwise the pull's tank cannot be judged")]
    st1 = Step("Join", "Two joins at Pagle's Point and stays there", a, c, control=True)
    # ---- Step 2: the pack around him, one by one as a GM
    a = kill_neighbours(WD_NEIGHBOURS, mk="c0") + [mark("clr")]
    c = dies_premises("c0", [("Gurubashi Headhunter", 2), ("Bloodseeker Bat", 3), ("Gurubashi Bat Rider", 1)])
    st2 = Step("Clear", "The raid clears the Witch Doctor's five neighbours one by one (GM)", a, c, control=True)
    # ---- Step 3: the pull -- Two summoned and tanking, One 15 yd out and one hit on the list
    a = hop_to(WD_G, "One (GM) beside the Witch Doctor", wait=2) + [
        mark("pa"), say(".summon Two", "FALLBACK: Two onto One, beside the Witch Doctor"), w(1.5),
        say(".bot follow Two", "the player's own bot command"), w(0.5),
        pick(WD, every=0.5, mx=10),
        say(".bot attack Two", "the player's own bot command: Two attacks One's target, the tank"), w(2),
        say(WD_OUT, "FALLBACK, setup: One 15 yd east of the Witch Doctor (a25k3-bot's spot)"), w(1.5),
        mark("pw"), say(".gm off", "One is a player 15 yd out"), w(1), say(".gm visible on"), w(0.5),
        pick(WD, every=0.5, mx=10), say(".damage 1", "FALLBACK: One's one hit puts One on his threat list"), w(0.5),
        wait_for("wire", "attack start by 11831 on player-", 15, after="pa", mk="a", c="the Witch Doctor fights Two"), stamp("trtA"),
        w(1), mark("d3"),
        lua("TargetByName('%s', true) return 'd3 tt=' .. tostring(UnitName('targettarget'))" % WD, "his target is Two"),
        lua("return 'd3 far=' .. (CheckInteractDistance('target', 3) and 'no' or 'yes')", "One is out of 10 yd"),
        until("if trtSwing then AttackTarget() end return trtSwing ~= true", every=1, mx=15,
              c="the player presses Attack again until the swing is off (a Hex in between swallows the toggle)"),
        lua("return 'd1 swing=' .. tostring(trtSwing)",
            "One, 15 yd out, has stopped the auto-attack the hit started"), w(0.5)]
    c = [E("attack start by 11831 on player-", "wire", after="pa", within=15, mn=1, premise=True,
           quote="the Witch Doctor fights Two (a25k3-bot's read: his target is the tank); otherwise the farthest at 10-20 yd cannot be judged"),
         E("d3 tt=Two", "lua", after="d3", within=3, mn=1, premise=True,
           quote="his target is Two, the tank in melee; otherwise the Hex and the Shadow Shock on the farthest cannot be judged"),
         E("d3 far=yes", "lua", after="d3", within=3, mn=1, premise=True,
           quote="One is out of 10 yd (a25k3-bot's second read); otherwise he is not the farthest at 10-20 yd")]
    a3, c3 = a, c
    # ---- Step 4: 40 s with One 15 yd out -- the Hex and the Shadow Shock on him, four toads and their Liberation
    # the windows run from his attack line after `pa`, a mark of the Pull step: a window after a mark is cut at the end of the step that
    # sets it, so the 40 s fight is the Pull step's own tail (one step: the pull's premises and the fight's windows)
    tl = TL("trtA", "f", anchor=("attack start by 11831 on player-", "wire", "pa"))
    tl.do(23, [mark("tn"), say(".npc near 40", "FALLBACK, a GM read: no Hakkari toad left within 40 yd"), w(1.5)])
    tl.do(40, [])
    a = tl.acts()
    c = [W(tl, "start 24053 by 11831 at player [", 4, 10,
           "T6 (`tr:200`, `:222-229` / 1183101 + delta cond 309693): Hex of Jammal'an first 5 s on the farthest at 10-20 yd = One; the "
           "next is >= 20 s", mn=1, mx=1),
         FW(tl, "start 24053 by 11831 at player-", 0, 40,
            "T6: never on the tank (Two at melee range is not 10-20 yd)"),
         W(tl, "spell 17289 by 11831 hit on player [", 3, 9,
           "T9 (`tr:201`, `:266-272` / 1183103): Shadow Shock first 4 s, triggered (no start line) on the farthest, One", mn=1),
         FW(tl, "spell 17289 by 11831 hit on player-", 0, 40, "T9: never on the tank"),
         W(tl, "attack start by %d on player [" % TOAD_E, 14, 20,
           "T7 (`tr:202`, `:235-242` / 1183102 four summons): four toads at 15 s", mn=4, mx=4,
           any_=["seen %d hp" % TOAD_E, "spell 24065 by %d" % TOAD_E], per_caster=True),
         W(tl, "target %d -> player [" % TOAD_E, 14, 22,
           "T7: each toad attacks the farthest = One (`SummonCreatureAndAttack` / 1183102 attack target)", mn=4,
           any_=["attack start by %d on player [" % TOAD_E], per_caster=True),
         W(tl, "spell 24065 by %d" % TOAD_E, 14, 40,
           "T8 (`tr:245-262` / 1183104): each toad within 40 yd casts Liberation on itself, 1 s checks from 15 s (the first check runs in "
           "the toad's spawn tick, so the window opens 1 s early)", mn=4, per_caster=True),
         E("Found near", "chat", after="tn", within=3, mn=1, premise=True, quote="the GM read was answered"),
         F("entry %d, name" % TOAD_E, "chat", after="tn", within=3,
           quote="T8: the toads are removed after Liberation (DisappearAndDie / 1183104 despawn)")]
    st4 = Step("Fight", "Two is summoned to the Witch Doctor and tanks; One stands 15 yd out and hits him once, then for 40 s stays "
               "there: Hex of Jammal'an and Shadow Shock go to One, the farthest; four toads at 15 s come at One and cast Liberation",
               a3 + a, c3 + c)
    # ---- Step 5: his death -- the Voodoo Spirit on his killer, its 24050 within 5 yd, its removal
    a = [mark("dd0"), gm_kill(WD, mk="dd", c="FALLBACK: one GM hit over his whole health, said by One (not GM): One is his killer"), w(2),
         wait_for("wire", "spell 24050 by player", 40, after="dd0", mk="sp", c="the spirit reached One"), w(4),
         mark("sg"), say(".npc near 15", "FALLBACK, a GM read: no Voodoo Spirit left within 15 yd"), w(2.5), mark("send"),
         say(".bot remove Two", "the end: Two logs out"), w(2)]
    c = [E("hp- 11831 0/", "wire", after="dd0", within=5, mn=1, premise=True, quote="he died"),
         E("attack start by %d on player [" % WD_SPIRIT_E, "wire", after="dd0", within=5, mn=1, mx=1,
           any_=["seen %d hp" % WD_SPIRIT_E], per_caster=True,
           quote="T10: the Voodoo Spirit on his death (`tr:213-216` / 1183105)"),
         E("attack start by %d on player [" % WD_SPIRIT_E, "wire", after="dd0", within=8, mn=1,
           any_=["target %d -> player [" % WD_SPIRIT_E],
           quote="T10: it goes for his killer, One"),
         E("spell 24050 by player", "wire", after="dd0", within=40, mn=1,
           quote="T11: within 5 yd its victim casts 24050 (`tr:285-290` / 1500902 cond 409020, target 1 flags 6)"),
         E("Found near", "chat", after="sg", within=3, mn=1, premise=True,
           quote="the GM's `.npc near 15` answered after the spirit's 24050; otherwise its absence cannot be judged"),
         F("entry %d, name" % WD_SPIRIT_E, "chat", after="sg", within=3,
           quote="T11 (tr:291 / 1500902): the spirit is removed")]
    st5 = Step("Spirit", "One kills the Witch Doctor: his Voodoo Spirit comes for One and takes effect within 5 yd, then is gone", a, c)
    add("zg-witch-doctor", "_trash",
        "Zul'Gurub: Hakkari Witch Doctor -- Hex of Jammal'an and Shadow Shock on the farthest, the toads and their Liberation, the "
        "Voodoo Spirit on his killer (T6-T11)",
        finish(setup, [party, st1, st2, st4, st5]), 200,
        ["Measures W2, T6-T11: Hex of Jammal'an and Shadow Shock on the farthest at 10-20 yd (One) and never the tank (Two), four "
         "toads at 15 s on One and their Liberation, the Voodoo Spirit on his death going for his killer, its 24050 within 5 yd and "
         "its removal.",
         "The Witch Doctor's five other static neighbours (a25k3-bot's list) are killed one by one first. One stands at a25k3-bot's "
         "spot 15 yd east."],
        trash_why="the subject is a trash unit in a pack: its five static neighbours are killed one by one first (GM, one hit each), "
                  "so the pull is the Witch Doctor alone")


# ---------------------------------------------------------------- Arlokk
AR_E = 14515  # NPC_ARLOKK (zulgurub.h)
AR = "High Priestess Arlokk"
GONG_G = 28667  # the Gong of Bethekk (GO 180526; base gameobject -11569.2 -1627.87 41.28); old a25e2 `.go object 28667`
FIELD_G = 28665  # the forcefield (GO 180497)
FIELD_GO = 180497
PROWLER_E = 15101  # the Zulian Prowler, two every 5 s while fewer than 30 (ar:162-195, :291-300)
AR_SLOT = 1  # TYPE_ARLOKK (zulgurub.h; zulgurub_gong.cpp GOHello / 9066 step 1)
AR_SWP = 24212  # Shadow Word: Pain, first 8000, then 15 s (ar:96-121, :202-212)
AR_MARK = 24210  # Mark of Arlokk, first 35000, then 15 s (ar:223-248)
AR_SNEAK = 22766  # Sneak, at spawn and every 2 s onto the marked player (ar:368-439)
AR_YELL = "calls upon your might"  # 309301; the C++ -1309011 = rows 309301 is UNSOURCED
AR_FEAST = "Feast on"  # 309401; the C++ -1309012 = rows 309401 is UNSOURCED
# The a25e2 watcher's `Feast on <name>` parse, widened to the card's two candidates: the yell stores the marked party member.
AR_WATCH = ("if not trtAF then trtAF = CreateFrame('Frame') trtAF:RegisterEvent('CHAT_MSG_MONSTER_YELL') "
            "trtAF:RegisterEvent('CHAT_MSG_MONSTER_SAY') trtAF:SetScript('OnEvent', function() local s = tostring(arg1) "
            "if string.find(s, 'Feast on', 1, true) then local _, _, n = string.find(s, 'Feast on ([^,]+)') trtAN = nil "
            "if n then if n == UnitName('player') then trtAN = n elseif trtunit(n) then trtAN = n end end end end) end "
            "return 'ar watch'")
AR_PANTHER = 24190  # Panther Form, her return at the vanish (ar:330-336 / 3091018 step 3)
AR_AMBUSH = 15582  # Backstab, the Ambush on a random player (ar:337-345 / 3091018 step 8)
AR_WHIRLWIND = 15589  # the panther's Whirlwind, first 4 s then 16 s (ar:279-289 / 1451541)
AR_THRASH = 3391  # the panther's Thrash, 5-9 s (ar:249-256 / 1451538)
AR_GOUGE = 12540  # the panther's Gouge, first 14 s then 17-27 s (ar:266-278 / 1451540)
AR_RAVAGE = 24213  # the panther's Ravage, first 15 s then 16 s (ar:257-265 / 1451539)
AR_POWER = 24693  # Hakkar Power Down at her death (ar:145-160 / 1451503 step 3)
AR_DEATH_YELL = "free of the Soulflayer"  # 309302; the C++ -1309013 = rows 309302 is UNSOURCED


def _arlokk_to_gong():
    """Setup, Party, Join (Two beside One at the gong) and Gong (Arlokk arrives) of the Arlokk card."""
    setup = setup_step("Setup: a new instance at the Gong of Bethekk",
                       start_acts() + to_outside(pre_out_bots(["Two"])) +
                       [say(".go object %d" % GONG_G, "FALLBACK, setup: into a fresh instance at the gong (guid %d)" % GONG_G), w(8)], [])
    # The pre-gong read is the Setup's own window: the instance loads under One at the gong, so a creature row would be seen there.
    # It stays in the step of its `after` mark (lint `window-step`: a window never leaves the step that sets its `after`).
    setup.checks = [F("seen %d hp" % AR_E, "wire", after="s0", before="su", premise=True,
                      quote="no Arlokk before the gong: she has no creature row and exists only once the gong calls her")] + setup.checks
    party = party_step(["Two"])
    # ---- Step 1: Two joins at Pagle's Point, then beside One at the gong (two candidates for the mark)
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Arlokk's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the gong"), w(0.5),
          say(".go object %d" % GONG_G, "FALLBACK: One and Two beside the Gong of Bethekk"), w(4),
          say(".summon Two", "FALLBACK: Two beside One at the gong"), w(1.5),
          say(".bot stay Two", "the player's own bot command: Two stands by the gong"), w(1),
          mark("tn"), lua(NEAR % ("Two", "Two"), "Two beside One at the gong")]
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight at Pagle's Point before the gong; otherwise the card's control is not clean"),
         E("party=Two near=yes", "lua", after="tn", within=4, mn=1, premise=True,
           quote="Two stands by the gong with One: two candidates for the mark")]
    st1 = Step("Join", "Two joins at Pagle's Point and is summoned beside One at the Gong of Bethekk", a, c, control=True)
    # ---- Step 2: the gong -- she exists only after the use (AR1, W2); the second use is cut until a used gong can be clicked again
    q = "AR1 (zulgurub_gong.cpp GOHello -> event 9066 / 9066 step 1 `37, 1, 1`): the use starts slot 1"
    # A click with GM on is a lint error (`gm-target`): `as_player` runs the click with GM off and puts the mode back.
    a = [mark("g0"), A({"as_player": [{"click": {"object": GONG_G}}]},
                       "One uses the gong as a player (a25e2's green form)"), w(1)]
    acts, s1 = slot_read(AR_SLOT, "g1", 1, q)
    s1["within"] = 4
    a += acts
    a += [wait_for("wire", "seen %d hp" % AR_E, 25, after="g0", mk="ar", c="she arrives in sight of the gong"), w(3)]
    a += ai_read(AR)
    c = [E("seen %d hp" % AR_E, "wire", after="g0", within=20, mn=1,
           quote="AR1 (zulgurub_gong.cpp GOHello -> event 9066 / 9066 step 1 + the base summon): the gong calls her, about 10 s after "
                 "the click"),
         s1,
         ] + ai_checks(AR)
    st2 = Step("Gong", "One (GM, unseen) uses the Gong of Bethekk: Arlokk arrives about 10 s later", a, c)
    return setup, party, st1, st2


def card_arlokk():
    setup, party, st1, st2 = _arlokk_to_gong()
    # ---- Step 3: the pull, the panthers and the mark -- one step: every window is anchored on the attack start after "pw", set in
    # this step (a window never leaves the step of its `after` mark)
    tl = TL("trtA", "p", anchor=(att(AR_E), "wire", "pw"))
    a = [pick(AR), w(0.5),
         walk_to(-11548.0, -1627.7, "One walks to 7 yd west of her landing spot (-11540.7, -1627.7), inside her aggro reach"), w(0.5),
         mark("pw"), say(".gm off", "One is a player beside her"), w(1), say(".gm visible on"), w(0.5),
         wait_for("wire", att(AR_E), 30, after="pw", mk="a", c="she takes the player: the pull's attack start"),
         stamp("trtA"), pick(AR), w(0.5), FACE, MELEE_ON,
         say(".bot attack Two", "the player's own bot command: Two tanks her"), w(1),
         lua(AR_WATCH, "the a25e2 yell watcher: the name after `Feast on `, installed before the mark can come")]
    # the hold of the pull stays on; a second `melee = true` in one step is refused, so the re-aim is pick + face
    tl.do(32, [pick(AR, every=0.5, mx=16), w(0.5), FACE])
    tl.do(44, [])
    a += tl.acts() + [mark("mk1"), lua("return 'ar7 named=' .. (trtAN and 'yes' or 'no')")]
    c = [prem_att(AR_E, within=6),
         E(AR_YELL, "chat", after="pw", within=6, mn=1, mx=1,
           quote="AR2 (ar:123-129 / 1451501 step 0, 309301): the aggro yell, once"),
         E("go~ %d" % FIELD_GO, "wire", after="pw", within=6, mn=1,
           quote="AR2 (ar:127 UseDoorOrButton / 1451501 step 1 cmd 12 on 28665): the forcefield up"),
         W(tl, "melee by %d on player" % PROWLER_E, 5, 34,
           "AR8 (ar:291-300 / 1451537 5000): at least two prowlers fight a party member (One = `player [`, Two = `player-`); the first "
           "two come five seconds in. RANDOM: which member is the roll, the step reads only that each took one", mn=2, per_unit=True),
         W(tl, starts(AR_SWP, AR_E), 7, 12,
           "AR5 (ar:202-212 / 1451533 8000): Shadow Word: Pain first at 8 s", mn=1, mx=1),
         W(tl, starts(AR_SWP, AR_E), 22, 27,
           "AR5 (ar:202-212 / 1451533): the next 15 s later", mn=1),
         FW(tl, starts(AR_MARK, AR_E), 5, 32,
            "AR7 (ar:223-248 / 1451535 35000): no mark before 35 s"),
         W(tl, "start %d by %d at player" % (AR_MARK, AR_E), 34, 40,
           "AR7 (ar:223-248 / 1451535 35000 -> 3091011, a random player): the mark at 35 s on a party member. RANDOM: One "
           "(`player [`) or Two (`player-`)", mn=1, mx=1),
         W(tl, AR_FEAST, 34, 41, "AR7 (309401): the yell", log="chat", mn=1, mx=1),
         E("ar7 named=yes", "lua", after="mk1", within=3, mn=1,
           quote="AR7 (309401 `Feast on $n`): the yell names a party member (One or Two)"),
         W(tl, "spell %d by %d" % (AR_SNEAK, PROWLER_E), 35, 44,
           "AR9 (ar:410-425 / 1510132 -> 3091030 step 2): the prowlers re-cast Sneak as they turn onto the marked player every 2 s", mn=2),
         W(tl, "melee by %d on player" % PROWLER_E, 37, 44,
           "AR9 (ar:368-439 / 1510131-34): they fight on", mn=1)]
    st3 = Step("Pull, panthers and mark",
               "One shows himself: Arlokk yells and attacks, the forcefield goes up, Two is sent in; from 5 s two Zulian Prowlers "
               "every 5 s go for a random party member, Shadow Word: Pain at 8 s and 23 s; at 35 s she marks One or Two and yells "
               "\"Feast on <name>\"; the prowlers sneak onto the marked player", a, c)
    # ---- Step 6: home -- the evade, slot 1, the field down, the gong back
    a = [say(".bot remove Two", "FALLBACK: Two logs out, so One's death empties her threat list"), w(3)]
    a += die_acts("gd", "wp") + up_acts(15)
    acts, h1 = slot_read(AR_SLOT, "h1", 0, "AR3 (1451502 step 0): slot 1 not started at home")
    a += acts
    a += [mark("hn"), say(".npc near 40", "FALLBACK, a GM read: Arlokk is gone from the creatures near One"), w(2.5)]
    a += [say(".go object %d" % GONG_G, "FALLBACK: back at the Gong of Bethekk"), w(3), mark("h2"),
          A({"as_player": [{"click": {"object": GONG_G}}]}, "the gong again, as a player"), w(14), mark("hend")]
    c = [god_check("gd")] + die_checks("gd", AR_E, AR, "hend") + [
         E("Found near", "chat", after="hn", within=3, mn=1, premise=True,
           quote="the `.npc near 40` read answered; otherwise her absence cannot be judged"),
         F("entry %d" % AR_E, "chat", after="hn", within=3,
           quote="AR3 (ar:131-143 ForcedDespawn / 1451502 step 3): she is gone at home: not among the creatures near One (the C++ "
                 "despawns her invisible, so no `gone` line is sent there)"),
         h1,
         E("go~ %d" % FIELD_GO, "wire", after="gd", within=45, mn=1,
           quote="AR3 (1451502 step 1): the forcefield down"),
         E("seen %d hp" % AR_E, "wire", after="h2", within=20, mn=1,
           quote="AR3 (1451502 step 2 Respawn): the gong is back and usable; a use calls her again")]
    st6 = Step("Home", "Two leaves, One dies: Arlokk evades, slot 1 not started, the forcefield down, she is gone and the gong is back: "
               "a use calls her again", a, c)
    add("zg-arlokk", "Arlokk",
        "Zul'Gurub: High Priestess Arlokk -- the Gong of Bethekk calls her once, the aggro, the forcefield and slot 1, Shadow Word: "
        "Pain, the Zulian Prowlers, the Mark of Arlokk at 35 s, the wipe home and the gong back (AR1-AR3, AR5, AR7-AR9)",
        finish(setup, [party, st1, st2, st3, st6]), 200,
        ["Measures W2, AR1-AR3, AR5, AR7-AR9: the gong calls Arlokk (the second-use half of AR1 waits for the click lookup fix), slot 1, the aggro yell and the "
         "forcefield, Shadow Word: Pain at 8 s and 15 s later, the prowlers every 5 s on party members, the Mark at 35 s with its yell "
         "and the prowlers' Sneak onto the mark, the wipe home (despawn, slot 1 at 0, the field down, the gong back).",
         "The marked player and the prowlers' targets are rolls: the step Pull, panthers and mark reads that a party member was "
         "taken, not which.",
         "Not read: AR4 (reset, E), AR6 (Backstab, U), AR18 (E)."],
        god_off=GOD_OFF, trash_why=TRASH_WHY)


def card_arlokk_vanish():
    setup = setup_step("Setup: a new instance at the Gong of Bethekk",
                       start_acts() + to_outside(pre_out_bots(["Two"])) +
                       [say(".go object %d" % GONG_G, "FALLBACK, setup: into a fresh instance at the gong (guid %d)" % GONG_G), w(8)], [])
    # The pre-gong read is the Setup's own window: the instance loads under One at the gong, so a creature row would be seen there.
    setup.checks = [F("seen %d hp" % AR_E, "wire", after="s0", before="su", premise=True,
                      quote="no Arlokk before the gong: she has no creature row and exists only once the gong calls her")] + setup.checks
    party = party_step(["Two"])
    # ---- Step 1: Two joins at Pagle's Point, then beside One at the gong
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Arlokk's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the gong"), w(0.5),
          say(".go object %d" % GONG_G, "FALLBACK: One and Two beside the Gong of Bethekk"), w(4),
          say(".summon Two", "FALLBACK: Two beside One at the gong"), w(1.5),
          say(".bot stay Two", "the player's own bot command: Two stands by the gong"), w(1),
          mark("tn"), lua(NEAR % ("Two", "Two"), "Two beside One at the gong")]
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight at Pagle's Point before the gong; otherwise the card's control is not clean"),
         E("party=Two near=yes", "lua", after="tn", within=4, mn=1, premise=True,
           quote="Two stands by the gong with One: two candidates for the Ambush")]
    st_join = Step("Join", "Two joins at Pagle's Point and is summoned beside One at the Gong of Bethekk", a, c, control=True)
    # ---- Step 2: the gong -- she exists only after the use (the AR1 clauses belong to zg-arlokk)
    a = [mark("g0"), A({"as_player": [{"click": {"object": GONG_G}}]},
                       "One uses the gong as a player (a25e2's green form)"), w(2),
         wait_for("wire", "seen %d hp" % AR_E, 25, after="g0", mk="ar", c="she arrives in sight of the gong")]
    a += ai_read(AR)
    c = [E("seen %d hp" % AR_E, "wire", after="g0", within=20, mn=1, premise=True,
           quote="AR1 (zulgurub_gong.cpp GOHello -> event 9066 / 9066 step 1 + the base summon): the gong calls her, about 10 s after "
                 "the click")] + ai_checks(AR)
    st_gong = Step("Gong", "One uses the Gong of Bethekk as a player: Arlokk arrives about 10 s later", a, c, control=True)
    # ---- Step 3: the pull -- only the attack start is read
    tl = TL("trtA", "v", anchor=(att(AR_E), "wire", "pw"))
    a = [pick(AR), w(0.5),
         walk_to(-11548.0, -1627.7, "One walks to 7 yd west of her landing spot (-11540.7, -1627.7), inside her aggro reach"), w(0.5),
         mark("pw"), say(".gm off", "One is a player beside her"), w(1), say(".gm visible on"), w(0.5),
         wait_for("wire", att(AR_E), 30, after="pw", mk="a", c="she takes the player: the pull's attack start"),
         stamp("trtA"), pick(AR), w(0.5), FACE, MELEE_ON,
         say(".bot attack Two", "the player's own bot command: Two tanks her"), w(1)]
    tl.do(5, [])
    c = [prem_att(AR_E)]
    a += tl.acts()
    st_pull = Step("Pull", "One shows himself: Arlokk attacks; Two is sent in", a, c, control=True)

    def sel(tag, why):
        n = esc(AR)
        return lua("ClearTarget() TargetByName('%s', true) return '%s=' .. ((UnitName('target') == '%s') and 'yes' or 'no')" % (n, tag, n), why)

    # ---- Step 4: the vanish at 35 s -- unselectable and out of sight; no swing while vanished
    tl.flush()
    a = rehold(AR)
    # the hold is already on from the step's start: a second `melee = true` in one step is refused (card-parse), so the pick and the
    # face are re-held without it
    tl.do(33, [mark("v33"), sel("ar10 v33", "she is there before 35 s"), pick(AR), w(0.5), FACE])
    tl.do(38, [mark("v38"), sel("ar10 v38", "AR10: gone from sight after 35 s")])
    # Two has tanked her and is not needed after the vanish. Left standing, the return's random Ambush victim is Two half the time (the lab notes: 3 of 3
    # Linux batches), Two turns to face her, and Gouge is refused NOT_BEHIND for 35 s (Spell.cpp IsFromBehindOnlySpell), so AR15's 14 s window fails.
    # One alone is the only possible victim: One does not auto-face, the Gouge lands at +14 s as on Windows.
    tl.do(66, [mark("v66"), sel("ar10 v66", "AR10: still gone 31 s later (35-50 s of vanish)"),
               say(".bot remove Two", "the player's own bot command: Two logs out, One is the only Ambush victim"), w(1.5)])
    c = [E("ar10 v33=yes", "lua", after="v33", within=3, mn=1, premise=True,
           quote="she was selectable before 35 s: the gong's Arlokk stands in sight at 33 s"),
         E("ar10 v38=no", "lua", after="v38", within=3, mn=1,
           quote="AR10 (ar:306-330 / 3091013 steps 2-3): unselectable / out of sight at 35 s"),
         E("ar10 v66=no", "lua", after="v66", within=3, mn=1,
           quote="AR10 (ar:306-330 / 3091013-17): still gone at 66 s: the vanish lasts at least 35 s"),
         F("melee by %d on" % AR_E, "wire", after="v38", before="v66",
           quote="AR10 (ar:306-330 / 3091013 step 4): no swing while vanished (threat wiped)")]
    a += tl.acts() + [w(0.5)]
    st_vanish = Step("Vanish", "At 35 s Arlokk vanishes: she cannot be selected and does not swing until she returns", a, c)
    # ---- Step 5: the return as a panther, her four spells, the troll again -- one step: every window is anchored on the panther
    # line after "b0", set in this step (a window never leaves the step of its `after` mark)
    PAN = "spell %d by %d hit on %d" % (AR_PANTHER, AR_E, AR_E)
    a = [mark("b0"),
         wait_for("wire", PAN, 22, after="b0", mk="pan", c="her return as a panther: the clock starts at this line"),
         stamp("trtP"),
         until("ClearTarget() TargetByName('%s', true) return UnitName('target') == '%s'" % (esc(AR), esc(AR)),
               every=1, mx=10, mk="back", c="the poll for her return (a failed select is 'not in sight')")]
    a += rehold(AR)
    tl2 = TL("trtP", "q", anchor=(PAN, "wire", "b0"))
    c = [E(PAN, "wire", after="b0", before="back", mn=1, mx=1,
           quote="AR11 (ar:330-336 / 3091013 step 6 + 3091014-17 -> 3091018 step 3): Panther Form 35-50 s after the vanish at 35 s; "
                 "b0 is 66.5-68 s after the attack, the v66 read covers an early return"),
         E("%d on player" % AR_E, "wire", anchor=PAN, anchor_log="wire", after="b0", within=1, mn=1,
           quote="AR11 (ar:337-345 / 3091018 steps 8-9): she attacks the Ambush's random pick in the return tick: its attack start, "
                 "or her swing on it when the pick is the victim she had (no new attack start then). RANDOM: "
                 "One or Two. The Backstab 15582 itself is cast before the client creates her: not readable"),
         E("scale %d " % AR_E, "wire", anchor=PAN, anchor_log="wire", after="b0", within=1, mn=1,
           quote="AR11 (ar:333 / 3091018 step 4): her size set at the return; UNSOURCED: the wire value (1.21 on both worlds) for "
                 "the 1.7 field"),
         W(tl2, lo=3, hi=7, quote="AR16 (ar:279-289 / 1451541 4000): Whirlwind first at 4 s", mn=1,
           **cast(AR_WHIRLWIND, AR_E)),
         W(tl2, "High Priestess Arlokk gains 2 extra attacks through Thrash", 4, 20,
           "AR13 (ar:249-256 / 1451538): Thrash every 5-9 s; the combat log's extra-attacks line (the name prefix is UNSOURCED)",
           log="combat", mn=1),
         W(tl2, starts(AR_GOUGE, AR_E), 13, 20, "AR15 (ar:266-278 / 1451540 14000): Gouge first try at 14 s, cast when the C++ accepts it (its timer restarts only on a cast that went through, so a refused cast is retried every tick)", mn=1, mx=1),
         W(tl2, lo=14, hi=19, quote="AR14 (ar:257-265 / 1451539 15000): Ravage first at 15 s", mn=1,
           **cast(AR_RAVAGE, AR_E)),
         FW(tl2, starts(AR_SWP, AR_E), 0, 20,
            "AR12 (ar:191-201 / 1451533 phase mask 3): no troll spell (Shadow Word: Pain) as the panther"),
         W(tl2, "aura- %d %d" % (AR_E, AR_PANTHER), 44, 48,
           "AR12 (ar:350-356 / 3091018 +45 -> 3091019 step 0): troll again 45 s after the return (Panther Form off)", mn=1),
         W(tl2, "scale %d " % AR_E, 44, 48,
           "AR12 (3091019 step 1): her size 1.0 again", mn=1)]
    tl2.do(48, [])
    a += tl2.acts()
    st_ambush = Step("Ambush, panther and troll again",
                     "35-50 s after the vanish she returns as a panther and ambushes One or Two; Whirlwind at 4 s, Thrash every "
                     "5-9 s, Gouge at 14 s, Ravage at 15 s; 45 s after the return she is a troll again (Panther Form off, her own "
                     "size). The size after the return reads 1.21 on both worlds and is not judged until that value is explained", a, c)
    # ---- Step 6: the next vanish 75 s after the return
    tl2.flush()
    a = rehold(AR)
    # the hold is already on from the step's start: a second `melee = true` in one step is refused (card-parse)
    tl2.do(72, [mark("w72"), sel("ar12 v72", "AR12: not yet gone 72 s after the return"), pick(AR), w(0.5), FACE])
    tl2.do(78, [mark("w78"), sel("ar12 v78", "AR12: gone by 78 s")])
    c = [E("ar12 v72=yes", "lua", after="w72", within=3, mn=1,
           quote="AR12 (ar:358-362 / 3091018 +75 -> 3091013): not yet gone 72 s after the return"),
         E("ar12 v78=no", "lua", after="w78", within=3, mn=1,
           quote="AR12 (ar:358-362 / 3091018 +75 -> 3091013): gone by 78 s: the next vanish 75 s after the return")]
    a += tl2.acts()
    st_vanish2 = Step("Second vanish", "75 s after her return she vanishes again", a, c)
    # ---- Step 7: her death -- the yell, slot 1 done, the forcefield down, the prowlers gone
    a = [until("ClearTarget() TargetByName('%s', true) return UnitName('target') == '%s'" % (esc(AR), esc(AR)),
               every=1, mx=60, mk="b2", c="the poll for her return after the second vanish")]
    a += rehold(AR) + [mark("d0"), kill_to_death(AR, mk="dd"), w(2)]
    acts, d1 = slot_read(AR_SLOT, "d1", 3, "AR17 (ar:145-160 / 1451503 step 1): slot 1 done")
    a += acts + [w(8), mark("dend"), w(2)]
    c = [E("hp- %d 0/" % AR_E, "wire", after="d0", within=25, mn=1, premise=True,
           quote="she died (the raid's damage, `.damage`); the death's yell, slot 1, the field and the prowlers are read from "
                 "the marks around it"),
         E(AR_DEATH_YELL, "chat", after="d0", within=25, mn=1, mx=1,
           quote="AR17 (ar:145-160 / 1451503 step 0, 309302): the death yell, once; the C++ -1309013 = rows 309302 is UNSOURCED"),
         d1,
         E("go~ %d" % FIELD_GO, "wire", after="d0", within=25, mn=1,
           quote="AR17 (ar:145-160 / 1451503 step 2): the forcefield down; the door line `go~` is UNSOURCED (as zg-arlokk)"),
         E("gone %d" % PROWLER_E, "wire", after="d0", within=12, mn=1,
           quote="AR9 (ar:380-395 / 1510134, condition 309622): the prowlers are removed when she is not alive"),
         # the spec's `plus = 6` is read from her death line (an `anchor_plus` needs an `anchor_on`: card.rs refuses it alone)
         F("melee by %d on" % PROWLER_E, "wire", anchor="hp- %d 0/" % AR_E, anchor_log="wire", after="d0", plus=6, before="dend",
           quote="AR9: and none fights on after her death")]
    st_death = Step("Death", "When she is back the raid kills her: her death yell, slot 1 done, the forcefield down, "
                    "the prowlers gone", a, c)
    add("zg-arlokk-vanish", "Arlokk",
        "Zul'Gurub: High Priestess Arlokk, the panther -- the vanish at 35 s, the return as a panther with the Ambush, the panther's "
        "four spells, the troll again 45 s later, the next vanish 75 s after the return, her death (AR10-AR17)",
        finish(setup, [party, st_join, st_gong, st_pull, st_vanish, st_ambush, st_vanish2, st_death]), 320,
        ["Measures W2, AR10-AR17: the vanish at 35 s (no select, no swing), the return as a panther 35-50 s later with the Ambush on a "
         "party member and size 1.7, Whirlwind / Thrash / Gouge / Ravage as the panther, the troll again 45 s after the return, the "
         "next vanish 75 s after it, her death (yell, slot 1, field, the prowlers gone).",
         "The ambushed player is a roll: the step Ambush, panther and troll again reads that a party member was taken.",
         "Not read: the damage +35 % (no log line), AR15's -80 % threat (no threat on One to cut), AR17's Hakkar Power Down 24693 "
         "(a triggered cast with no target sends no line)."],
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Renataki (Edge of Madness)
RN_E = 15084  # NPC_RENATAKI (zulgurub.h); old a25e3
RN = "Renataki"
VENOX_G = 49194  # old a25e3 `.go creature 49194` (the entry hop)
RN_EVENT = 31  # Renataki's game event; the Edge of Madness rotation is 29-32
RN_BRAZIER_G = 21609  # GO 180327 (spawned under event 31), base gameobject (-11887.1, -1889.8, 63.5)
RN_ITEM = 19931  # the brazier's offering; old a25e3 `.additem 19931`
RN_BLADES = 24649  # rn:143-148 / 1508436
RN_GOUGE = 24698  # rn:110-115 / 1508434
RN_ENRAGE = 8269  # rn:90-91 / 1508432
RN_AMBUSH = "Renataki's Ambush"  # the combat log: a next-swing cast has no wire start
RN_SWAP = "attack start by 15084 on player ["  # rn:126-139 AttackStart(target) -> SMSG_ATTACKSTART; the target field can be lost in a one-tick swap


def card_renataki():
    setup = setup_step(
        "Outside the instance: the active Edge of Madness events are noted, all four are stopped, then 31 (Renataki) is started; a new instance",
        start_acts() + [lua(EVENT_LUA)] + to_outside(
            pre_out_bots(["Two"]),
            street_why="FALLBACK, setup: out of any instance, the old ZG cards' exit hop. # floor-ok: a25's exit spot (-11885 -1236 115) "
                       "is a high ledge over the vmap column (floor 85.14): the hop only leaves the instance and the 29.86 yd drop is "
                       "not walked or read") + [
            mark("ev0"), say(".event list", "FALLBACK, a GM read: the active events"), w(2), lua("return trtevsave()"),
        ] + [
            say(".event stop %d" % n, "FALLBACK, setup: the Edge of Madness off (the world's clock)") for n in (29, 30, 31, 32)
        ] + [w(1),
             mark("ev1"), say(".event list", "FALLBACK, a GM read: the reply names only the active events"), w(2),
             lua("return 'ev none=' .. trtevnone()"),
             say(".event enable %d" % RN_EVENT, "FALLBACK, setup: the lab world's event 31 can be disabled in its data (`Event 31 is disabled!`)"), w(1),
             say(".event start %d" % RN_EVENT,
                 "FALLBACK, setup: Renataki's event, before the instance is made (the instance's create reads it)"), w(2),
             mark("ev2"), say(".event list", "FALLBACK, a GM read: event 31 active"), w(2),
             say(".go creature %d" % VENOX_G, "FALLBACK, setup: into a fresh instance"), w(8)],
        [E("ev saved=", "lua", after="ev0", within=4, mn=1, premise=True,
           quote="the four events' state is noted before the card starts (`.event list` + `trtevsave`); otherwise the restore at the "
                 "end cannot be judged"),
         E("ev none=yes", "lua", after="ev1", within=4, mn=1, premise=True,
           quote="no madness event active"),
         F("is disabled!", "chat", after="ev1", before="ev2", premise=True,
           quote="event 31 is enabled in the world's data (the start does not answer `Event 31 is disabled!`)"),
         E("Hgameevent:%d|h" % RN_EVENT, "chat", after="ev2", within=4, mn=1, premise=True,
           quote="event 31 is active after the start (`.event list` names it); otherwise Renataki cannot stand at the brazier")])
    party = party_step(["Two"])
    # ---- Step 1: Two joins at Pagle's Point, then beside One at the Brazier of Madness
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Renataki's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the brazier"), w(0.5),
          say(".go object %d" % RN_BRAZIER_G, "FALLBACK: One beside the Brazier of Madness")]
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight at Pagle's Point before the brazier; otherwise the card's control is not clean"),
         ]
    st_join = Step("Join", "Two joins at Pagle's Point; One goes to the Brazier of Madness", a, c, control=True)
    # ---- Step 2: the brazier -- the item and the use; Renataki stands up about 20 s later
    a = [SELF,
         say(".additem %d" % RN_ITEM, "FALLBACK, setup: the brazier's offering, into One's own bags"), w(1),
         lua(LUA_LOOT, "the card's item helpers (trtcount)"),
         mark("m0"), lua("return 'mojo=' .. trtcount(%d)" % RN_ITEM, "the item is in One's bags"),
         mark("b0"),
         click_go(RN_BRAZIER_G, "One right-clicks the Brazier of Madness with the Mojo in the bags: "
                                "the key lock uses the item at it (Extinguish 24264)"),
         wait_for("wire", "seen %d hp" % RN_E, 30, after="b0", mk="rn", c="he stands up: the summon"), w(20)]
    a += ai_read(RN)
    c = [E("mojo=1", "lua", after="m0", within=3, mn=1, premise=True,
           quote="the brazier's offering is in One's bags (not in a selected player's)"),
         E("start 24264 by player", "wire", after="b0", within=5, mn=1, premise=True,
           quote="the player cast Extinguish on the brazier; otherwise the summon cannot be judged"),
         E("seen %d hp" % RN_E, "wire", after="b0", within=30, mn=1, premise=True,
           quote="the brazier's use summons Renataki, 18-20 s later (old a25e3); otherwise RN3-RN9 cannot be judged")] + ai_checks(RN)
    st_brazier = Step("Brazier", "One loads the brazier with the item and uses it: Renataki stands up about 20 s later", a, c)
    # ---- Step 3: the pull, the vanish, the Ambush and the second vanish -- one step: the later windows are anchored on lines set in
    # this step (a window never leaves the step of its `after` mark); the hold of the pull stays on through it
    tl = TL("trtA", "r", anchor=(att(RN_E), "wire", "pw"))
    a = [say(".go xyz -11899.5 -1904.0 65.4 309", "FALLBACK, setup: One (GM, unseen) beside Renataki's summon spot "
                "(gameobject_scripts 21609: -11901.3 -1906.5 65.36)"), w(1)]
    a += pull_boss(RN_E, RN, None)
    a += [say(".summon Two", "FALLBACK: Two beside One, after the pull"), w(1.5),
          say(".bot attack Two", "the player's own bot command: Two tanks him"), w(0.5),
          mark("tn"), lua(NEAR % ("Two", "Two"), "Two beside One after the pull")]
    tl.do(26, [])
    a += tl.acts()
    a += [vis_poll(RN, False, "v0", "trtpoll vanished", c="the poll for the vanish"),
          lua("return 'rn poll vanished ' .. GetTime()", "the line the poll's success is read from"), stamp("trtV"), mark("vs")]
    tlv = TL("trtV", "u", anchor=("rn poll vanished", "lua", "v0"))
    # the hold of the pull is still on: a second `melee = true` in one step is refused, so the re-aim is pick + face
    a += [vis_poll(RN, True, "back", "trtpoll back", every=1, mx=30,
                   c="the poll for his return (a failed select is 'not in sight')"),
          lua("return 'rn poll back ' .. GetTime()", "the line the poll's success is read from"),
          stamp("trtB"), pick(RN), FACE, w(2), mark("abe")]
    tlb = TL("trtB", "x", anchor=("rn poll back", "lua", "back"))
    a += [vis_poll(RN, False, "v2", "trtpoll vanished2", every=1, mx=50, c="the poll for the second vanish"),
          lua("return 'rn poll vanished2 ' .. GetTime()", "the line the poll's success is read from"),
          vis_poll(RN, True, "back2", every=1, mx=30, c="the poll for his return after the second vanish"),
          pick(RN), FACE] + stop_melee() + [mark("sve")]
    c = [E("attack start by %d on player [" % RN_E, "wire", after="pw", within=30, mn=1, premise=True,
           quote="he attacks One (the pull); otherwise cannot judge"),
         E("attack start by %d on player-" % RN_E, "wire", after="pw", within=12, mn=1, premise=True,
           quote="Two (the tank) takes him before the threat drop"),
         E("party=Two near=yes", "lua", after="tn", within=4, mn=1, premise=True,
           quote="Two stands by One after the pull: the second candidate for the threat drop and the Ambush"),
         W(tl, lo=3, hi=9, quote="RN7 (`rn:143-148` / 1508436): Thousand Blades 24649 first at 4-8 s (its start line, or its launch "
                                 "for a triggered cast)", mn=1, **cast(RN_BLADES, RN_E)),
         W(tl, starts(RN_GOUGE, RN_E), 8, 12,
           "RN5 (`rn:110-115` / 1508434): Gouge 24698 on the zone at 9-11 s", mn=1),
         W(tl, RN_SWAP, 14, 26,
           "RN6 (`rn:127-141` / 1508435): the threat drop at 15-25 s takes 50 % of his victim's threat and turns him on a random "
           "other attacker, the other player. The wire's AttackStart line for the new victim, One; he turns back to the tank on the "
           "next tick (Two's halved threat is still the top)", mn=1),
         W(tl, "rn poll vanished", 27, 33,
           "RN3 (`rn:117-125` / 1508433 -> 3091040 steps 0-3): the first vanish at 28-32 s; the lua line printed right after the poll's "
           "success (UNSOURCED: within 1 s of the state change)", log="lua", mn=1),
         W(tlv, RN_AMBUSH, 18, 23,
           "RN4 (`rn:93-108` / 3091040 +20 s, 24337): the Ambush about 20 s after the vanish, behind a random player. RANDOM: "
           "One or Two; the combat log line is UNSOURCED beyond the SHEET's shape", log="combat", mn=1, mx=1),
         W(tlv, "rn poll back", 18, 24, "RN4: selectable again 20 s after the vanish (the return poll's line)", log="lua", mn=1),
         FW(tlv, starts(RN_BLADES, RN_E), 1, 18,
            "RN3 (D11): no Thousand Blades 24649 while unseen; the C++ pauses his timers in the vanish"),
         FW(tlv, starts(RN_GOUGE, RN_E), 1, 18, "RN3 (D11): no Gouge 24698 while unseen"),
         W(tlb, "rn poll vanished2", 29, 43,
           "RN3 (D11, `rn:117-125` / 1508433): the next vanish 30-42 s after the RETURN; the C++ timer stands still while he is "
           "unseen, the rows keep it running (counted from the vanish, 10-22 s after the return)", log="lua", mn=1),
         F("aura+ %d %d" % (RN_E, RN_ENRAGE), "wire", after="pw", before="sve",
           quote="RN9: no Enrage before the push: he is above 30 % (D1: the push ends below 28 %, under both the C++ 30 and the rows "
                 "29) through the pull, both vanishes and the returns")]
    st_fight = Step("Pull, vanish, ambush, second vanish",
                    "Two tanks Renataki, One hits too: Blades, Gouge, Thrash; at 15-25 s he drops his victim's threat and turns on the "
                    "other; about 30 s in he vanishes (no Blades and no Gouge while unseen), 20 s later he appears behind One or Two "
                    "and ambushes; 30-42 s after he came back he vanishes again", a, c)
    # ---- Step 7: Enrage below 28 % (D1), the death
    a = pushed(RN, 28, pre="e0", mk="e28", dmg=20000) + [
        w(2), mark("d0"), kill_to_death(RN, mk="dd"), w(3), say(".bot remove Two")]
    c = [E("aura+ %d %d" % (RN_E, RN_ENRAGE), "wire", after="e0", within=40, mn=1, mx=1,
           quote="RN9 (`rn:90-91` / 1508432): Enrage 8269 below 30 %. D1: rows HP 29 vs the C++ < 30; the push ends below 28 %, past "
                 "both"),
         E("hp- %d 0/" % RN_E, "wire", after="d0", within=45, mn=1,
           quote="he died (the raid's damage, `.damage`); the card's last read")]
    st_enrage = Step("Enrage and death", "The raid takes him below 28 %: Enrage; then kills him", a, c)
    # ---- Step 8: the world's events put back
    a = [say(".event stop %d" % RN_EVENT, "FALLBACK, setup: event 31 off before the restore"), w(1), mark("r0"),
         lua("return trtevrestore()", "the saved events put back"), w(3),
         say(".event list", "FALLBACK, a GM read: the restored list"), w(2)]
    c = [E("ev restored=", "lua", after="r0", within=5, mn=1, premise=True,
           quote="the four events are put back to the state noted at the start; otherwise the card leaves the world's clock "
                 "changed")]
    st_restore = Step("Restore", "The world's Edge of Madness events are put back as they were", a, c, control=True)
    add("zg-renataki", "EdgeOfMadness",
        "Zul'Gurub: Renataki of the Thousand Blades -- called at the brazier under event 31, Blades, Gouge, Thrash, the threat drop, "
        "the vanish and the Ambush from behind, no spells while unseen, the next vanish, Enrage below 30 %, the death (RN3-RN9)",
        finish(setup, [party, st_join, st_brazier, st_fight, st_enrage, st_restore]), 317,
        ["Measures W2, RN3-RN9: Renataki at the brazier under event 31, Blades, Gouge, Thrash, the threat drop onto the other "
         "attacker, the vanish at 28-32 s, the Ambush 20 s later on a party member, no spells while unseen, the next vanish 30-42 s "
         "after the return, Enrage below 28 %.",
         "ALONE on the world: the game event clock (events 29-32, the Edge of Madness rotation) is world state; the card stops and "
         "starts events 29-32 and restores them at the end. Not with zg-edge-of-madness.",
         "ALONE (event clock): Setup stops 29-32, starts 31 before the instance exists, and the last step restores them.",
         "Not read: RN1, RN2, RN10 (zg-edge-of-madness / E rows); RN8 (Thrash, U): Thrash 3391 is cast triggered without a visual, so "
         "it leaves no execute log line and no wire line; the observable is a same-tick burst of 3 or more melee lines, which needs a "
         "judge feature (a count in one tick).",
         "The run needs 561 s: the card's timeout is 670 (est 317); a 490 s cap cut the last run."],
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Hazza'rah (Edge of Madness)
HAZZA_E = 15083  # NPC_HAZZARAH (zulgurub_brazier_tablets.cpp BOSS_HAZZARAH): the brazier's summon
HAZZA = "Hazza'rah"
ILLUSION_E = 15163  # the Nightmare Illusion (boss_hazzarah.cpp SummonCreature(15163); base 1508303)
ILLUSION = "Nightmare Illusion"  # UNSOURCED: the name `gm_kill` selects by (only the entry is sourced)
TRIGGER_E = 987800  # the brazier's lightning trigger (3099001-04)
BRAZIER = {29: 28704, 30: 21608, 31: 21609, 32: 21610}  # base gameobject guids, all at (-11887.1, -1889.8, 63.5)
TABLET = {"Renataki": 28659, "Gri'lek": 28660, "Hazza'rah": 28661, "Wushoolay": 28664}  # base gameobject guids
HAZZA_ITEM = 19931  # the brazier's offering (old a25e3; UNSOURCED for event 30's brazier)
ALCHEMY = 2259  # the Alchemy skill spell (UNSOURCED: the cond 309357 grant)
MOJO_MADNESS = 24266  # the tablet's recipe (gossip 309500 casts 24267 and teaches 24266)


def gossip_read(tag, c=None):
    """The open gossip's text under the tag (a tablet's own read)."""
    return lua("return '%s=' .. (GetGossipText() or '')" % tag, c)


def click_go(guid, c=None):
    """A gameobject click as a player: lint `gm-target` reports a click with GM on whatever came before, and `as_player`
    runs the click with GM off and puts the mode back (a25e2's green form, the click's mode fixed by the lint)."""
    return A({"as_player": [{"click": {"object": guid}}]}, c)


def card_edge_of_madness():
    setup = setup_step(
        "Outside: the active Edge of Madness events are noted and all four stopped; One knows Alchemy and not Mojo Madness",
        start_acts() + [lua(EVENT_LUA)] + to_outside() + [
            mark("ev0"), say(".event list", "FALLBACK, a GM read: the active events"), w(2), lua("return trtevsave()"),
        ] + [
            say(".event stop %d" % n, "FALLBACK, setup: the Edge of Madness off (the world's clock)") for n in (29, 30, 31, 32)
        ] + [w(1),
             mark("ev1"), say(".event list", "FALLBACK, a GM read: the reply names only the active events"), w(2),
             lua("return 'ev none=' .. trtevnone()"),
             say(".learn %d" % ALCHEMY, "FALLBACK, setup: Alchemy (the recipe's cond 309357; UNSOURCED as the grant)"),
             say(".setskill 171 300 300", "FALLBACK, setup: Alchemy at 300 (the tablet needs it for the recipe)"),
             say(".unlearn %d" % MOJO_MADNESS, "FALLBACK, setup: Mojo Madness unknown before the tablet"), w(1)],
        [E("ev saved=", "lua", after="ev0", within=4, mn=1, premise=True,
           quote="the four events' state is noted before the card starts (`.event list` + `trtevsave`); otherwise the restore at "
                 "the end cannot be judged"),
         E("ev none=yes", "lua", after="ev1", within=4, mn=1, premise=True,
           quote="no madness event active (`.event list` names only the active events; `trtevnone`)")])
    # ---- Step 1: the tablets -- Hazza'rah's near text under event 30, the recipe, Gri'lek's far text with 29 off
    a = [say(".event enable 30", "FALLBACK, setup: the lab world's events 30 and 31 can be disabled in its data (`Event 30 is disabled!`)"),
         say(".event enable 31"), w(1),
         say(".event start 30", "FALLBACK, setup: Hazza'rah's event on (his tablet's near text)"),
         say(".event start 31", "FALLBACK, setup: two events, so a tablet shows the other's near text"), w(2),
         say(".go creature %d" % VENOX_G, "FALLBACK, setup: into a fresh instance"), w(8)] + ai_read(VX) + [
         say(".go object %d" % TABLET["Hazza'rah"], "FALLBACK: One at Hazza'rah's tablet"), w(4),
         mark("t1"), click_go(TABLET["Hazza'rah"], "One reads Hazza'rah's tablet"), w(2),
         gossip_read("em4 hz", "the tablet's text"), w(0.5),
         lua("local o = { GetGossipOptions() } return 'em3 opts=' .. table.getn(o)", "the tablet's options"),
         lua("SelectGossipOption(1) return 'em3 picked'", "One takes the recipe"), w(3),
         say(".go object %d" % TABLET["Gri'lek"], "FALLBACK: One at Gri'lek's tablet"), w(4),
         mark("t2"), click_go(TABLET["Gri'lek"], "Gri'lek's tablet"), w(2),
         gossip_read("em4 gk", "Gri'lek's text"), lua("CloseGossip() return 'x'", "the menu closed")]
    c = ai_checks(VX) + [F("is disabled!", "chat", after="s1", before="t1", premise=True,
           quote="events 30 and 31 are enabled in the world's data (the starts do not answer `Event N is disabled!`)"),
         E("Hazza'rah now dreams near the edge of madness.", "lua", after="t1", within=5, mn=1,
           quote="EM4 (gossip_menu 309502 cond 10309351 / OnGossipHello_go_table_madness sends 7675 under event 30): the near text. "
                 "`t1` stands before the click's `as_player` block (1 s to the click, 1 s of GM back): the read is 4 s after the click"),
         E("Gurubashi Mojo Madness", "chat", after="t1", within=6, mn=1,
           quote="EM3 (gossip_scripts 309500 casts 24267 and teaches 24266, cond 309357 Alchemy; the C++ learns it at the click). "
                 "D13: the order is accepted. UNSOURCED: the chat line on learning"),
         E("Gri'lek now dwells far from here", "lua", after="t2", within=6, mn=1,
           quote="EM4 (gossip_menu 309501 cond 309350: event 29 off sends 7643, `Gri'lek now dwells far from here`). The read is 4.07 s after `t2` "
                 "(w1-20261203-201955: t2 20:20:58.011, the line 20:21:02.078; w2 4.03 s); the text is the sentence itself: the old clause "
                 "had a literal `...` that is in no line")]
    st1 = Step("Tablets", "With events 30 and 31 on, a new instance: Hazza'rah's tablet says he dreams near the edge; Gri'lek's says he "
               "is far; the tablet teaches Mojo Madness", a, c)
    # ---- Step 2: the brazier -- the trigger stands ~25 s, Hazza'rah called
    a = [say(".additem %d" % HAZZA_ITEM, "FALLBACK, setup: the brazier's offering"),
         say(".go object %d" % BRAZIER[30], "FALLBACK: One beside Hazza'rah's brazier"), w(3),
         mark("b0"), click_go(BRAZIER[30], "One loads the brazier as a player"), w(4.5),
         mark("b2"),
         A({"as_player": [{"click": {"object": BRAZIER[30]}, "no_service": "continue"}]},
           "the click again: with GM off for the click a world pack can hit One and refuse the 2 s cast (`cast failed 24264 reason 0x23`, "
           "w2-20261203-195529); 4.5 s after the first click (the cast takes 2.02 s: a click inside it would interrupt it) a good first cast "
           "has left a used brazier with no service: the run goes on"), w(2)]
    a += gps_probe("bp") + [w(23), mark("b27"), w(2), mark("b29")]
    c = [E("seen %d hp" % TRIGGER_E, "wire", after="b0", within=14, mn=1,
           quote="EM5 (3099001-04; the C++ npc_brazierAI: 12 lightning a second, 4 after 3.5 s): the trigger 987800 comes at the "
                 "brazier (the wire's create line; it spawns about 2 s after the click)"),
         E("gone %d" % TRIGGER_E, "wire", anchor="seen %d hp" % TRIGGER_E, after="b0", plus=23, within=4, mn=1,
           quote="EM5 (3099004 at 24.5 s): the trigger is gone 24.5 s after it came (measured 24.85 s on both worlds)"),
         E("seen %d hp" % HAZZA_E, "wire", after="b0", within=40, mn=1,
           quote="EM5 (the C++ brazier script): Hazza'rah is called at the brazier")]
    st2 = Step("Brazier", "One loads Hazza'rah's brazier: the lightning trigger stands for about 25 s", a, c)
    # ---- Step 3: Hazza'rah -- the illusions, one killed and its corpse gone, then he is killed
    tl = TL("trtA", "h", anchor=(att(HAZZA_E), "wire", "pw"))
    a = pull_boss(HAZZA_E, HAZZA, None)
    tl.do(26, [])
    c = [W(tl, "seen %d hp" % ILLUSION_E, 19, 26,
           "the illusions (base 1508303; boss_hazzarah.cpp SummonCreature(15163) every 20-25 s, the rows 24728/24681/24729; premise)",
           mn=1),
         E("gone %d" % ILLUSION_E, "wire", anchor="hp- %d 0/" % ILLUSION_E, anchor_log="wire", after="i0", plus=1.5, within=3,
           mn=1,
           quote="EM8 (instance_zulgurub.cpp OnCreatureDeath 15163: ForcedDespawn(3000) / rows 1516331 cmd 18, 3000): an illusion's "
                 "corpse is gone 3 s after its death (measured 1.99 s from the `hp- 0` line to the `gone` line on both worlds)"),
         E("hp- %d 0/" % HAZZA_E, "wire", after="hd", within=20, mn=1, premise=True,
           quote="he died (the raid's damage, `.damage`); the corpse and the kill are read from the marks around it")]
    a += tl.acts() + [mark("i0"), gm_kill(ILLUSION, mk="ik"), w(6), CLEAR, mark("hd"), kill_to_death(HAZZA, mk="hk"), w(2)]
    st3 = Step("Hazza'rah", "One pulls Hazza'rah: Nightmare Illusions come at 20-25 s; one killed despawns 3 s later; then he is "
               "killed", a, c)
    # ---- Step 4: the instance's own pick (EM1) and the other three held off (EM2)
    a = [say(".event stop 30", "FALLBACK, setup: Hazza'rah's event off"),
         say(".event stop 31", "FALLBACK, setup: Renataki's event off")]
    a += to_outside(tag="2")  # the Setup's `ub` is taken: a mark is set once
    a += [say(UNBIND, "FALLBACK, setup: the group's bind again, so the next entry makes a new instance"),
          say(".gm on", "FALLBACK, setup: GM for the entry (a raid instance takes a non-GM only in a raid group)"), w(1),
          mark("p0"), say(".event list", "FALLBACK, a GM read: no madness event active"), w(2),
          lua("return 'ev none=' .. trtevnone()"),
          say(".go creature %d" % VENOX_G, "FALLBACK: into a fresh instance"), w(8),
          mark("p1"), say(".event list", "FALLBACK, a GM read: the instance's own pick"), w(2),
          say(".event start 30", "FALLBACK, a GM try: event 30 would be disabled by the instance (EM2)"), w(2),
          mark("p2"), say(".event list", "FALLBACK, a GM read: event 30 held off"), w(2)] + gps_probe("pp") + [mark("ppe")]
    c = [E("ev none=yes", "lua", after="p0", within=4, mn=1, premise=True,
           quote="no madness event active before the new instance (the stops above; the reply names only the active events)"),
         E("Hgameevent:29|h", "chat", after="p1", within=4, mn=1,
           quote="EM1 (instance_zulgurub.cpp Initialize / D12 delta 3091001 step 0): a new instance with no madness event starts 29"),
         F("Hgameevent:30|h", "chat", after="p2", before="ppe",
           quote="EM2 (D12: three rows of 3091001, command 53 mode 1, disable 30-32): a GM start of event 30 does not take")]
    st4 = Step("Instance pick", "All four events off, a new instance: the instance starts event 29 itself; a GM start of event 30 "
               "does not take (held off)", a, c)
    st4.ferr_after = "p1"
    # ---- Step 5: the world's events put back
    a = [say(".event stop 29", "FALLBACK, setup: the instance's event 29 off before the restore"), w(1), mark("r0"),
         lua("return trtevrestore()", "the saved events put back"), w(3),
         say(".event list", "FALLBACK, a GM read: the restored list"), w(2)]
    c = [E("ev restored=", "lua", after="r0", within=5, mn=1, premise=True,
           quote="the four events are put back to the state noted at the start; otherwise the card leaves the world's clock "
                 "changed")]
    st5 = Step("Restore", "The world's Edge of Madness events are put back as they were", a, c, control=True)
    add("zg-edge-of-madness", "EdgeOfMadness",
        "Zul'Gurub: the Edge of Madness -- the tablets' texts and Mojo Madness, the brazier's lightning, Hazza'rah's illusions "
        "despawning, the instance's own event pick and the other three held off (EM1, EM2, EM3, EM4, EM5, EM8)",
        finish(setup, [st1, st2, st3, st4, st5]), 240,
        ["Measures W2, EM1, EM2, EM3, EM4, EM5, EM8: the tablet texts near/far by event, Mojo Madness taught, the brazier's "
         "lightning trigger for ~25 s, an illusion's corpse gone after 3 s, the instance's own start of event 29 and the other "
         "three held off.",
         "ALONE on the world: the game event clock (events 29-32) is world state; the card stops and starts them, and EM2 disables "
         "30-32 in the world's memory until a restart. Not with zg-renataki; run last on its world.",
         "ALONE (event clock); EM2 leaves events 30-32 disabled until the world restarts: run last on its world.",
         "Not read: EM6, EM7, EM9-EM12 (other cards / E rows)."],
        setup_reason="the Setup is the raid entry every card needs (the unbind, the event clock noted and all four events stopped, "
                     "Alchemy granted and Mojo Madness unlearned) and kills nothing",
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Gahz'ranka
GZ_E = 15114
GZ = "Gahz'ranka"
GZ_G = 2530122  # the base creature, at (-11673.3, -1726.28, -5.9)
LURE = 19974  # the Mudskunk Lure: spell 24325 (reagents 5 x 19975, SEND_EVENT 9104)
MUDSKUNK = 19975
GZ_SLOT = 12  # TYPE_GAHZRANKA: 1 aggro / 0 evade / 3 death (1511404-06)
GZ_SHAKE = 12816  # the lure's camera shake (event_scripts 9104 step 1)
GZ_HOME = (-11688.95, -1777.21, 12.59)  # MovePoint 1, the shore, his home (1511403; MovePoint 0 is the lagoon at 1511402)
GZ_FROST = 16099
GZ_GEYSER = 22421
GZ_SLAM = 24326


def card_gahzranka():
    # the tag on start_acts: its own s0 would collide with the read's s0 at the Setup's end (a mark is set once)
    setup = setup_step(
        "Setup: a new instance at Gahz'ranka, the lure and its reagents in the bags",
        start_acts("z") + to_outside([]) + [
            say(".go creature %d" % VX_G, "FALLBACK, setup: into a fresh instance (the old ZG cards' entry hop)"), w(8)]
        + ai_read(VX) + [
            say(ZG_JOIN, "FALLBACK, setup: Pagle's Point, where the lure is used"), w(4),
            say(".additem %d" % LURE, "FALLBACK, setup: the Mudskunk Lure"),
            say(".additem %d 5" % MUDSKUNK, "FALLBACK, setup: its five Zulian Mudskunks"),
            lua(LUA_LOOT, "the card's item helpers (trtuse)")],
        ai_checks(VX))
    # on a GM client the despawned body shows with hp 0; the card reads the live-hp form
    a = [mark("s0"),
         lua("ClearTarget() TargetByName('%s', true) return 'gz2 seen=' .. "
             "((UnitName('target') == '%s' and not UnitIsDead('target')) and 'yes' or 'no')" % (esc(GZ), esc(GZ)),
             "GZ2: is Gahz'ranka in the new instance before the lure (an exact select; a corpse counts as absent)"), w(1), mark("s0e")]
    c = [E("gz2 seen=no", "lua", after="s0", within=3, mn=1,
           quote="GZ2 (1511401: a Gahz'ranka spawned without the lure is despawned): he is not in the instance before the lure"),
         F("seen 15114 hp 333100/333100", "wire", after="s0", before="s0e",
           quote="GZ2 (1511401): the world makes no Gahz'ranka in the fresh instance before the lure; a body awaiting respawn "
                 "(hp 0) is the despawn itself")]
    st0 = Step("Absent", "Before the lure: no Gahz'ranka in the fresh instance (GZ2)", a, c)
    # ---- GZ1, GZ2: the lure -- the shake, slot 12, his spawn and the walk to the shore
    a = [say(".gm off", "One is a player at Pagle's Point: the lure is a player's use"), w(1), mark("l0"),
         lua("return tostring(trtuse(%d))" % LURE, "One uses the Mudskunk Lure"),
         w(6),
         say(".gm on", "FALLBACK: GM for the walk read (`.gps`), so the spawn walks it out: the pull's own `.gm off` is Step 2's")]
    acts, l1 = slot_read(GZ_SLOT, "l1", 1,
                         "GZ1 (event_scripts 9104 step 2; 1511404 `37, 12, 1`): the lure sets slot 12 in progress")
    a += acts + [
        wait_for("wire", "move 15114 walk to", 20, after="l0", mk="gz",
                 c="GZ1: respawned, he walks to the shore"),
        until("if UnitName('target') ~= '%s' then ClearTarget() TargetByName('%s', true) return false end "
              "SendChatMessage('.gps', 'SAY') return trtdistto(%.2f, %.2f) >= 0 and trtdistto(%.2f, %.2f) < 5"
              % (esc(GZ), esc(GZ), GZ_HOME[0], GZ_HOME[1], GZ_HOME[0], GZ_HOME[1]),
              every=1, mx=30, mk="gw", sayc="trtpoll shore",
              c="he reaches the shore point (his own `.gps` distance home under 5 yd; UNSOURCED: the 5)"),
        lua("return 'gz2 home=' .. ((trtdistto(%.2f, %.2f) >= 0 and trtdistto(%.2f, %.2f) < 5) and 'yes' or 'no')"
            % (GZ_HOME[0], GZ_HOME[1], GZ_HOME[0], GZ_HOME[1]),
            "GZ2: his distance to the shore point at the end of the walk")]
    c = [E("spell %d by" % GZ_SHAKE, "wire", after="l0", within=8, mn=1,
           quote="GZ1 (`in:465-491`, event_scripts 9104 step 1): the lure casts 12816 on One, the camera shake"),
         l1,
         E("hp+ 15114 333100/333100", "wire", after="l0", within=20, mn=1, mx=1,
           any_=["seen 15114 hp 333100/333100"],
           quote="GZ1 (event_scripts 9104 step 3, 2530122): Gahz'ranka (15114) is respawned, once"),
         E("gz2 home=", "lua", after="gw", within=3, mn=1, premise=True,
           quote="the walk's end read ran (yes or no); otherwise the distance read cannot be judged"),
         E("gz2 home=yes", "lua", after="gw", within=3, mn=1,
           quote="GZ2 (`gz:83-112`, 1511402-03: the MovePoint to the lagoon then the home at the shore): his `.gps` distance to the "
                 "shore point is under 5 yd; UNSOURCED: the 5 yd")]
    st1 = Step("Lure", "At Pagle's Point One (a player, GM off) casts the Mudskunk Lure: the ground shakes, slot 12 in progress, "
               "Gahz'ranka rises and walks to the shore", a, c)
    # ---- GZ4, GZ5, GZ6: the fight -- Frost Breath at 8 s, Slam at 17 s, Massive Geyser at 25 s
    tl = TL("trtA", "f", anchor=(att(GZ_E), "wire", "pw"))
    a = pull_boss(GZ_E, GZ, None)
    tl.do(30, [])
    a += tl.acts()
    c = [W(tl, lo=7, hi=12, mn=1, quote="GZ4 (`gz:114-125`, 1511411; C++ boss_gahzranka: 8000 then 8000-20000 ms): Frost Breath 16099 "
                                         "on his victim first at 8 s", **cast(GZ_FROST, GZ_E)),
         W(tl, lo=16, hi=21, mn=1, quote="GZ6 (`gz:141-151`, 1511413; C++: 17000 then 12000-20000 ms): Slam 24326 on his victim first "
                                          "at 17 s", **cast(GZ_SLAM, GZ_E)),
         W(tl, lo=24, hi=30, mn=1, quote="GZ5 (`gz:126-140`, 1511412; C++: 25000 then 16000-24000 ms): Massive Geyser 22421 on a random "
                                          "attacker (One is alone) first at 25 s, with the threat wipe", **cast(GZ_GEYSER, GZ_E))]
    st2 = Step("Fight", "One pulls Gahz'ranka as a player and holds melee (no swing) for 30 s: Frost Breath, Slam, Massive Geyser",
               a, c)
    # ---- GZ3, GZ7: his death -- slot 12 done, and a second lure raises nothing
    a = [mark("d0"), kill_to_death(GZ, mk="dd"), w(2)]
    acts, d1 = slot_read(GZ_SLOT, "d1", 3,
                         "GZ3 (`gz:63-81`, 1511406: his death sets slot 12 done, `37, 12, 3`)")
    a += acts + [w(2), say(".additem %d 5" % MUDSKUNK, "FALLBACK, setup: the second lure's five Zulian Mudskunks"), mark("l2"),
                 lua("return tostring(trtuse(%d))" % LURE, "a second lure (slot 12 done: the event must be refused)"),
                 w(20), mark("lend")]
    c = [d1,
         F("seen 15114 hp", "wire", after="l2", before="lend",
           quote="GZ7 (`in:465-470`, 9104 condition 10309041: the lure is refused unless slot 12 is NOT_STARTED): no second Gahz'ranka "
                 "after the second lure; UNSOURCED: that the refused use prints no wire line (the forbid needs only no spawn)"),
         F("hp+ 15114 ", "wire", after="l2", before="lend", quote="GZ7: no respawn of his body either")]
    st3 = Step("Death", "One kills Gahz'ranka: slot 12 done; a second lure raises nothing", a, c)
    add("zg-gahzranka", "Gahzranka",
        "Zul'Gurub: Gahz'ranka -- not there before the lure, the Mudskunk Lure at Pagle's Point calls him, the walk to the shore, "
        "Frost Breath, Slam, Massive Geyser, slot 12, no second Gahz'ranka (GZ1-GZ7)",
        finish(setup, [st0, st1, st2, st3]), 170,
        ["Measures W2, GZ1-GZ7: Gahz'ranka absent before the lure, the lure's shake, slot 12, his spawn and walk to the shore, Frost "
         "Breath, Slam, Massive Geyser, slot 12 done, no second one after a second lure.",
         "Not read: GZ3's evade reset (slot 12 = 0).",
         "On a GM client the despawned body shows with hp 0 and the card reads the live-hp form."],
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the card's boss, the "
                     "lure and its reagents in the bags) and kills nothing",
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Gurubashi Berserker (trash)
BZ_E = 11352
BZ = "Gurubashi Berserker"
BZ_G = 49761  # the base creature at (-12101.0, -1478.76, 128.79); nothing else within 40 yd


def card_berserker():
    setup = solo_setup("Setup: a new instance at the lone Gurubashi Berserker 49761", BZ_G, BZ,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(BZ_E, after="ub")])
    party = party_step(["Two"])
    # ---- T1: Two joins at Pagle's Point, ~430 yd off, out of the berserker's sight
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of the berserker's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1)]
    a += hop_to(BZ_G, "One (GM) beside the berserker for the pull", wait=2)
    a += [mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight at Pagle's Point before the pull; otherwise the zone aggro (T1) cannot be judged")]
    st1 = Step("Join", "Two joins at Pagle's Point and stays there", a, c, control=True)
    # ---- T1-T4: the fight, 24 s from the attack start
    tl = TL("trtA", "b", anchor=(att(BZ_E), "wire", "pw"))
    c = [E("- Player Two (", "chat", after="t1", within=3, mn=1,
           quote="T1 (zulgurub_trash.cpp:112-115 SetInCombatWithZone, Creature.cpp:2912-2966 no distance limit / 1135211 cmd 49): his "
                 "aggro puts Two at Pagle's Point, ~430 yd off, on his threat list (the slot renamer makes it `Twob`/`Twoe`)"),
         W(tl, lo=4, hi=8, mn=1, mx=1, quote="T3 (`trash.cpp` / 1135213 5000): Thunderclap first at 5 s; the next is 14-16 s later",
           text=starts(15588, BZ_E)),
         W(tl, lo=18, hi=24, mn=1, mx=1, quote="T3 (`trash.cpp` / 1135213 14000-16000): the next Thunderclap, 14-16 s after the first",
           text=starts(15588, BZ_E)),
         W(tl, lo=9, hi=13, mn=1, mx=1, quote="T2 (`trash.cpp` / 1135212 10000): Knock Away first at 10 s, with its threat reset; "
                                              "the next is 10 s later", text=starts(11130, BZ_E)),
         W(tl, lo=19, hi=23, mn=1, mx=1, quote="T2 (`trash.cpp` / 1135212 10000): the next Knock Away, 10 s after the first, with its "
                                              "threat reset", text=starts(11130, BZ_E)),
         W(tl, lo=14, hi=19, mn=1, mx=1, quote="T4 (`trash.cpp` / 1135214 15000): Intimidating Roar first at 15 s, with its threat "
                                              "reset; the next is 25-30 s later", text=starts(16508, BZ_E)),
         F("aura+ %d %d" % (BZ_E, 8269), "wire", after="pw", within=24,
           quote="T5 (`trash.cpp` / 1135215): no Enrage above 50 %: the pull stays at full health to its end")]
    a = pull_boss(BZ_E, BZ, BZ_G, swing=True)
    tl.do(2, [mark("t1"), say(".list threat", "FALLBACK, a GM read: Two on his threat list"), w(1.5)])
    tl.do(3, [say(".bot remove Two", "FALLBACK: Two logs out after the T1 read: 430 yd off he would take the Roar's threat reset"), w(1)])
    tl.do(24, [])
    a += tl.acts()
    st2 = Step("Pull", "One pulls the Gurubashi Berserker as a player and holds melee (with a swing) for 24 s: the zone aggro on "
               "Two at Pagle's Point, Thunderclap at 5 s and 19 s, Knock Away at 10 s and 20 s, Intimidating Roar at 15 s", a, c)
    # ---- T5: under 50 %, Enrage once; then his death
    # The module casts Enrage once, in the tick HP first falls under 50 %; a cast already running in that tick eats it and is never retried
    # (the lab notes: HP crossed in the tick Knock Away started, 0x Enrage, red at 4 and 8 slots). The push waits for a Knock Away start and
    # crosses 50 % 2.5 s later, clear of it; the next Thunderclap (~20 s after the Knock Away) and Roar are further off.
    # the lab notes run 1: the push from full health takes ~18 s, so a wait done BEFORE it did not put the crossing near a Knock Away: the hit
    # that crossed 50 % landed in the very tick the next Knock Away started (05:33:51.869), 0x Enrage. The push now stops at 53 %, waits for
    # the next Knock Away start and only then makes the crossing, 2.5 s after that start.
    a = pushed(BZ, 53, pre="e00", mk="e53", dmg=5000) + [mark("kk"), wait_for("wire", starts(11130, BZ_E), 14, after="kk", c="a Knock Away has just started: the push crosses 50 % with no cast running"), w(2.5)]
    # the lab notes run 1: the Knock Away threw One out of melee reach and the held swing was refused for range (1x, the only red); One is put beside
    # the berserker again after the knock, before the crossing and before every later push
    a += hop_to(BZ_G, "One (GM) beside the berserker again after the Knock Away threw him back, so his swing reaches", wait=1)
    a += pushed(BZ, 45, pre="e0", mk="e45", dmg=5000) + [w(4)]
    a += hop_to(BZ_G, "One (GM) beside the berserker again (a later Knock Away may have thrown him back)", wait=1)
    a += pushed(BZ, 30, pre="e1", mk="e30", dmg=5000) + [w(2), mark("d0")]
    a += hop_to(BZ_G, "One (GM) beside the berserker for the kill (the lab notes run 2: the enraged berserker ran off and the held swing of the kill phase was refused for range, 1 of 3 runs)", wait=1)
    a += [kill_to_death(BZ, mk="dd")]
    c = [E("aura+ %d %d" % (BZ_E, 8269), "wire", after="e0", within=30, mn=1, mx=1,
           quote="T5 (`trash.cpp` / 1135215 HP 49): Enrage 8269 below 50 %, once; D1 (rows HP 49 vs C++ < 50) is why the push goes "
                 "to 45 %"),
         E("aura+ %d %d" % (BZ_E, 8269), "wire", after="e0", before="d0", mn=1, mx=1,
           quote="T5 (`trash.cpp` / 1135215): Enrage once only: the two pushes to 45 % and 30 % add one aura, no more")]
    st3 = Step("Enrage", "One pushes the Gurubashi Berserker under 45 % and 30 %: Enrage 8269 once; then he is killed and Two "
               "logs out", a, c)
    add("zg-berserker", "Trash",
        "Zul'Gurub: Gurubashi Berserker -- the zone aggro, Thunderclap, Knock Away, Intimidating Roar, Enrage below 50 % once "
        "(T1-T5)",
        finish(setup, [party, st1, st2, st3]), 120,
        ["Measures W2, T1-T5: the zone aggro on a far party member, Thunderclap, Knock Away, Intimidating Roar on their timers, "
         "Enrage below 45 % once.",
         "Two stays at Pagle's Point (~430 yd off) for T1; that is why the card has a party."],
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Jin'do
JD_E = 11380  # NPC_JINDO (zulgurub.h); base creature 49655, at (-11515.8, -1275.48, 79.66)
JD = "Jin'do the Hexxer"
JD_G = 49655  # old a25e6 `.go creature 49655`
SHADE_E = 14986  # mob_shade_of_jindo, the summon of 24308
TOTEM_E = 15112  # mob_brain_wash (the totem; zg-jindo-totem)
TOTEM = "Brain Wash Totem"  # the totem's unit name (jd:28)
WARD_E = 14987  # the Powerful Healing Ward, the summon of 24309
JD_YELL = "Welcome to the great show, friends. Step right up to die!"  # SAY_AGGRO, broadcast_text 10449 (tw_world_broadcast_text.sql)

# JINDO_THREAT: THREAT_LUA plus the Hex reads. The Hex itself is read on the wire (`aura+ player 17172`): benilla's UnitDebuff
# carries no spell id. `trtthr0()` starts a 1 s `.list threat` read (old a25e6's cadence) and keeps One's highest threat in trtHM;
# the card freezes it into trtHB when the Hex lands; `trtthr(tag)` stops the reads and answers `'<tag> ok=yes'` at >= 95 % of
# that stored value (`in:355-376` / 3091091). The tag form overrides THREAT_LUA's name form for this card only.
JINDO_THREAT = (
    "trtHM = 0 trtHV = nil trtHB = nil "
    "function trtthr0() trtTH = {} trtHM = 0 trtHV = nil trtHB = nil "
    "if not trtTF then trtTF = CreateFrame('Frame') trtTF:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtTF:SetScript('OnEvent', function() local s = tostring(arg1) "
    "local _, _, v, n = string.find(s, '([%d%.e%+%-]+) %- Player (%a+)') "
    "if v and n then local num = tonumber(v) trtTH[n] = num "
    "if n == UnitName('player') then trtHV = num if not trtHB and num > trtHM then trtHM = num end end end end) end "
    "if not trtTU then trtTU = CreateFrame('Frame') trtTU:SetScript('OnUpdate', function() "
    "if GetTime() - (trtTL or 0) >= 1 then trtTL = GetTime() SendChatMessage('.list threat', 'SAY') end end) end "
    "trtTL = 0 SendChatMessage('.list threat', 'SAY') return 'threat watch' end "
    "function trtthr(n) local v = trtTH and trtTH[n] if v ~= nil then return v end "
    "if trtTU then trtTU:SetScript('OnUpdate', nil) end "
    "local base = trtHB or trtHM local ok = 'no' "
    "if trtHV and base and base > 0 and trtHV >= base * 0.95 then ok = 'yes' end "
    "return n .. ' ok=' .. ok .. ' thr=' .. tostring(trtHV) .. ' max=' .. tostring(base) end")


def card_jindo():
    setup = solo_setup("Setup: a new instance at Jin'do the Hexxer 49655", JD_G, JD,
                       extra_chk=[entry_check(JD_E, after="ub")])
    # ---- JD1, JD5-JD8, JD12, JD15, JD4, JD9: the pull, 62 s from the attack start
    tl = TL("trtA", "b", anchor=(att(JD_E), "wire", "pw"))
    acts, s11 = slot_read(11, "s11", 1,
                          "JD1 (`jd:153-158` / 1138001, `37, 11, 1`): the aggro writes slot 11 (TYPE_JINDO) to IN_PROGRESS; read 2 s in")
    tl.do(2, acts)
    tl.do(9, [lua("ClearTarget() TargetByName('Shade of Jin\\'do', true) return 'sh=' .. tostring(UnitName('target'))",
                  "JD6, JD12 (`sj:32-50` / 1498601-03): One selects the Shade while deluded"),
              pick(JD)])
    tl.do(15, [mark("t0"), lua("return trtthr0()", "JD4: the `.list threat` reads of One's threat before any Hex"),
               wait_for("wire", "aura+ player 17172", 60, after="pw", mk="hx",
                        c="JD4 (`jd:130-144, 228-234` / 1138033-34): the Hex 17172 lands on One (the wire's aura line)"),
               lua("if not trtHB and trtHM > 0 then trtHB = trtHM end return 'hx stored'",
                   "JD4: the pre-Hex threat is frozen at the Hex itself"),
               wait_for("wire", "aura- player 17172", 15, after="hx", mk="hx1",
                        c="JD4 (`in:355-376`, aura event 17172 -> 3091091): the Hex's aura ends and the stored threat is restored"),
               w(1), mark("t1"), lua("return trtthr('t1')",
                                    "JD4: One's threat after the Hex against the value stored before it")])
    tl.do(62, [])
    a = [lua(THREAT_LUA + " " + JINDO_THREAT, "the `.list threat` parse and the Hex's threat reads")]
    a += pull_boss(JD_E, JD, JD_G, swing=True)
    c = [E(JD_YELL, "chat", after="pw", within=3, mn=1, mx=1,
           quote="JD1 (`jd:153-158` / 1138001, SAY_AGGRO, broadcast_text 10449): the aggro yell, once"),
         s11,
         W(tl, lo=2, hi=8, quote="JD5 (`jd:236-250` / 1138002, 3000-6000 then 3000-9000): Delusions of Jin'do 24306 on a random "
                                 "player; One is alone, so it is One, first at 3-6 s", mn=1, **cast(24306, JD_E)),
         W(tl, lo=5, hi=17, quote="JD6 (`jd:97-110, 252-261` / 1138003 condition 309320, 1138004 -> 3090007): the Shade 24308 on "
                                  "the deluded One at 6-8 s, or the next 7-8 s if the first Delusions came late", mn=1,
           **cast(24308, JD_E)),
         E("seen 14986 hp", "wire", after="pw", within=20, mn=1,
           quote="JD6 (`jd:97-110` / 1138004 -> 3090007): the Shade of Jin'do 14986 is summoned"),
         E("sh=Shade of Jin'do", "lua", after="pw", within=12, mn=1,
           quote="JD6, JD12 (`sj:32-50` / 1498601-03): the deluded One selects the Shade"),
         E("spell 24458 by 14986", "wire", after="pw", within=24, mn=3,
           quote="JD15 (`sj:68-75` / 1498605): Shadow Shock 24458 every 2 s, first 1 s after the Shade comes (three in its first "
                 "~7 s)"),
         W(tl, lo=14, hi=31, quote="JD7 (`jd:263-273` / 1138035, 15000-30000 then 15000-35000): Banish 24466 on a random player; "
                                   "One, alone, first at 15-30 s", mn=1, **cast(24466, JD_E)),
         W(tl, lo=19, hi=31, quote="JD8 (`jd:216-226` / 1138032 condition 309660, 20000-30000): the Powerful Healing Ward 24309 "
                                   "when none is within 200 yd, first at 20-30 s", mn=1, mx=1, text=starts(24309, JD_E)),
         E("seen 14987 hp", "wire", after="pw", within=33, mn=1, mx=1,
           quote="JD8 (`jd:216-226` / 1138032): the ward 14987 once, no other"),
         E("spell 17172 by 11380", "wire", after="pw", within=52, mn=1,
           quote="JD4 (`jd:130-144, 228-234` / 1138033-34, 20000-50000 then 20000-60000): Hex 17172 on his victim, One"),
         E("aura+ player 17172", "wire", after="pw", within=52, mn=1, premise=True,
           quote="the Hex lands on One in its 20-50 s window; otherwise the restore cannot be judged"),
         E("t1 ok=yes", "lua", after="t1", within=3, mn=1,
           quote="JD4 (`in:355-376`, aura event 17172 -> 3091091): One's threat is back at >= 95 % of the value stored before the Hex")]  # JD9 (no totem with a single unit) is judged by zg-jindo-totem, green on both worlds; the w1 run 20261202-073015 saw totem 15112 here with an unreadable list size (wire has no threat list)
    a += tl.acts()
    st1 = Step("Pull", "One pulls Jin'do alone: his say, slot 11 in progress; Delusions on One and the Shade at him (seen only with "
               "Delusions), Shadow Shock every 2 s; Banish, the Ward, Hex on One with his threat restored after it; no Brain Wash "
               "Totem", a, c)
    # ---- JD2: the wipe -- the reset, the summons gone, slot 11 not started
    a = die_acts("gd", "wp")
    a += up_acts(30)
    a += [say(".god on", "One cannot die again"), say(".gm on", "FALLBACK: GM for the read")]
    acts, r11 = slot_read(11, "r11", 0,
                          "JD2 (`jd:78-96, 111-128` / 1138005, 1138036 -> 3090008, 3091090): the reset leaves slot 11 NOT_STARTED")
    a += acts
    c = die_checks("gd", JD_E, JD, "r11") + [
        E("gone 14986", "wire", after="wp", within=40, mn=1,
          quote="JD2 (`jd:78-96, 111-128` / 1138036-37): the Shade 14986 is gone with the reset"),
        E("gone 14987", "wire", after="wp", within=40, mn=1,
          quote="JD2 (`jd:78-96, 111-128` / 1138036-37): the Ward 14987 is gone with the reset"),
        r11]
    st2 = Step("Reset", "One dies (the wipe): the Shade, the Ward and the Hex store gone, slot 11 not started", a, c)
    # ---- JD3: his death -- slot 11 done, the summons gone
    a = pull_boss(JD_E, JD, JD_G, pw="pw2", swing=True, mk="a2")
    a += [w(12), kill_to_death(JD, mk="jd"), w(3)]
    acts, d11 = slot_read(11, "d11", 3,
                          "JD3 (`jd:146-151` / 1138006, 1138037): his death sets slot 11 DONE (`37, 11, 3`)")
    a += acts
    c = [E("Jin'do the Hexxer dies", "combat", after="pw2", within=60, mn=1, premise=True,
           quote="he died (the raid's damage, `.damage`); slot 11 and the summons are read from the marks around it"),
         d11,
         E("gone 14986", "wire", after="jd", within=8, mn=1,
           quote="JD3 (`jd:146-151` / 1138037): his summons, the Shade 14986, are gone at his death")]
    st3 = Step("Death", "Jin'do pulled again and killed: slot 11 done, his summons gone", a, c)
    add("zg-jindo", "Jindo",
        "Zul'Gurub: Jin'do the Hexxer -- the aggro say and slot 11, Delusions and the Shade (invisible, Shadow Shock every 2 s), "
        "Hex with the threat stored and restored, Banish, the Healing Ward, no totem alone, the reset and the death (JD1-JD8, "
        "JD12, JD15)",
        finish(setup, [st1, st2, st3]), 240,
        ["Measures W2, JD1-JD8, JD12, JD15: the aggro, Delusions and the Shade, Banish, the Ward, Hex with the threat restored, no "
         "totem alone, the reset and the death.",
         "One fights alone, so every random player pick is One and the totem's second-unit rule is shown in its negative "
         "(zg-jindo-totem has the positive).",
         "The Shade is selected only while One has Delusions. JD12 (its Invisible 24307) is not read: the aura is in the client's aura "
         "fields on neither world (every Shade create says `auras: none`), and the card has no window with a non-deluded player."],
        god_off="the wipe in the Reset step (`die_acts`): the lead dies so Jin'do evades and resets; `.god on` and the raise follow it",
        trash_why=TRASH_WHY)


JD_RECALL = ("local near2 = CheckInteractDistance('party1', 2) "
             "if not near2 then SendChatMessage('.summon ' .. UnitName('party1'), 'SAY') end "
             "TargetByName('Brain Wash Totem', true) "
             "if UnitName('target') == 'Brain Wash Totem' and near2 then return true end "
             "TargetByName(\"Jin'do the Hexxer\", true) "
             "SendChatMessage('.bot attack ' .. UnitName('party1'), 'SAY') return false")


def card_jindo_totem():
    setup = solo_setup("Setup: a new instance at Jin'do the Hexxer 49655", JD_G, JD,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(JD_E, after="ub")])
    party = party_step(["Two"])
    # ---- Step 1: Two joins beside One and holds there
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Jin'do's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two holds at Pagle's Point"), w(1),
          mark("nw"), lua(NEAR % ("Two", "Two"), "Two beside One after the join"), w(1)]
    c = [god_premise("Two"), near_premise("Two")]
    st1 = Step("Join", "Two joins at Pagle's Point, out of Jin'do's sight, and holds there; One stays a GM for the reads", a, c,
               control=True)
    # ---- Step 2: one unit on Jin'do's list -- no totem in 25 s of the fight
    tl = TL("trtA", "b", anchor=(att(JD_E), "wire", "pw"))
    a = hop_to(JD_G, "One (GM) back at Jin'do, where Two is summoned", wait=4)
    a += [mark("p0"), say(".summon Two", "FALLBACK: Two beside One at Jin'do (the pull: his pack takes a non-GM within its sight)"), w(1.5),
          pick(JD), say(".bot follow Two", "the player's own bot command: Two follows One (a bot on `.bot stay` refuses the attack)"),
         say(".bot attack Two", "the player's own bot command: Two attacks One's target, Jin'do; Two is the only unit on "
                                "his list"),
         wait_for("wire", att(JD_E), 15, after="p0", mk="pw",
                  c="his sight takes Two (One is a GM and is not seen); the mark is his attack start"),
         stamp("trtA")]
    tl.do(25, [mark("o0")])
    a += tl.acts()
    c = [F("spell 24262 by 11380", "wire", after="pw", before="o0",
           quote="JD9 (`jd:172-180` / 1138031 -> 3091094): no Brain Wash Totem 24262 with one unit on his list (Two); the "
                 "10-20 s first timer is over by 25 s")]
    st2 = Step("Two alone", "Two pulls and tanks alone for 25 s: no totem", a, c)
    # ---- Step 3: two units -- the totem comes, rooted, Brain Wash on One or Two, gone at the fight's end
    a = [say(".summon Two", "FALLBACK: Two back from the skeleton pit (Banish 24466): with no reachable target Jin'do evades and "
                            "his AI does not run"), w(1.5),
         pick(JD), say(".bot attack Two", "the player's own bot command: Two takes Jin'do again"), w(1),
         pick(JD), say(".gm off", "One is a player: the token hit puts him on Jin'do's list"),
         pick(JD),
         lua(THREAT_LUA, "the `.list threat` parse"), mark("oh"),
         until("if trtthr(UnitName('player')) then if trtSwing then AttackTarget() end return true end trtthr0() "
               "SendChatMessage('.damage 50', 'SAY') SendChatMessage('.list threat', 'SAY') return false",
               every=2, mx=40, mk="o1",
               c="FALLBACK: One's token hit (the flat form: DealDamage, its threat proven on Zath) and the GM read, every 2 s "
                 "until Jin'do's list names One; a hit while he evades lands nothing (DealSpellDamage / evade), so it is repeated; "
                 "the hit starts One's own auto-attack, which the player stops at once"),
         until("if trtSwing then AttackTarget() end return trtSwing ~= true", every=0.5, mx=10,
               c="One stops swinging: his own swing is not the subject (it would be refused as Jin'do turns, and carried to "
                 "the totem by the by-name pick)"),
         w(0.5),
         until(JD_RECALL, every=0.5, mx=35, mk="tt",
               c="the Brain Wash Totem 15112 is selectable by name, polled every 0.5 s so that One picks it before its first "
                 "Brain Wash (a charmed client cannot change its target); Two is summoned back whenever a Banish has put him out "
                 "of reach (30 yd), so Jin'do's AI keeps running"),
         mark("tn"), lua("return 'two near=' .. (CheckInteractDistance('party1', 2) and 'yes' or 'no')",
                         "Two stands beside One at the totem (the totem's list can take him)"),
         w(1), mark("la"), say(".list auras", "FALLBACK, a GM read: the totem's auras as the server holds them"), w(1.5),
         w(16), say(".gm on", "FALLBACK: GM for the removal and the reads"),
         say(".bot remove Two", "the fight ends: Two logs out and Jin'do has no hostile target"), mark("end"), w(8)]
    c = [E("- Player One", "chat", after="oh", within=42, mn=1, premise=True,
           quote="One is the second unit on Jin'do's list (the read that ended the until)"),
         E("spell 24262 by 11380", "wire", after="o1", within=35, mn=1,
           quote="JD9 (`jd:172-180` / 1138031 -> 3091094): the totem once One is the second unit on his list (the first "
                 "timer was over: at once, else the 10-30 s repeat plus the cast, widened to 35 s for the slack)"),
         E("two near=yes", "lua", after="tn", within=3, mn=1, premise=True,
           quote="Two is within 11 yd of One when the totem stands: Brain Wash is a charm spell, and the core refuses a charm "
                 "when the caster's own list holds one unit (CreatureAI.cpp CanCastSpell); otherwise JD10 cannot be judged"),
         F("Evade", "combat", after="o1", within=35, premise=True,
           quote="Jin'do is not evading in the totem window (an unreachable list freezes his AI)"),
         E("seen 15112 hp", "wire", after="o1", within=33, mn=1,
           quote="JD9 (`jd:172-180` / 1138031 -> 3091094): the totem 15112 is in the world"),
         F("move 15112 ", "wire", after="tt", within=18,
           quote="JD10 (`jd:280-348`): the totem is rooted: no `move 15112` line while the fight goes on"),
         E("spell 24261 by 15112", "wire", anchor="seen 15112 hp", anchor_log="wire", after="s4", plus=0, within=12, mn=1,
           quote="JD10 (`jd:280-348` / 1511231 -> 3091092): Brain Wash 24261 on a random player of Jin'do's list who is not "
                 "hexed and not brainwashed: One or Two (RANDOM: either guid), within 12 s of the totem's arrival (the C++ "
                 "casts on its first update)"),
         E("id: 23973 ", "chat", after="la", within=3, mn=1, premise=True,
           quote="the `.list auras` reply is the totem's own: it holds the totem's root 23973 (a read on Jin'do or on a player "
                 "cannot be judged, e.g. when One was brainwashed before he picked the totem)"),
         E("id: 23198 ", "chat", after="la", within=3, mn=1,
           quote="JD10 (`jd:298` / base EAI 1511206): the totem's avoidance aura 23198; it is never on the wire, so it is read by "
                 "`.list auras` on the selected totem"),
         E("gone 15112", "wire", after="tt", within=30, mn=1, mx=1,
           quote="JD10 (`jd:305-309` / 1511232): the totem is gone once it has no hostile target, at the latest 8 s after the fight ends "
                 "(tt to the end is about 18 s, plus 8, plus slack)")]
    st3 = Step("Brain Wash", "One joins with a token hit (two on his list): a Brain Wash Totem comes within ~30 s, does not "
               "move, and brainwashes One or Two; when the fight ends it is gone", a, c)
    add("zg-jindo-totem", "Jindo",
        "Zul'Gurub: Jin'do's Brain Wash Totem -- only with two on his list, rooted, Brain Wash on a random player who is "
        "not hexed, gone with no hostile target (JD9, JD10)",
        finish(setup, [party, st1, st2, st3]), 210,
        ["Measures W2, JD9-JD10: no totem with one unit on Jin'do's list, the totem with two, rooted, Brain Wash on a "
         "random unhexed player, gone when the fight ends.",
         "RANDOM step Brain Wash: the brainwashed player is One or Two; the clause accepts either.",
         "One's token hit is the second unit; no Hex is expected before the totem (Hex first 20-50 s from the pull, on "
         "Two).",
         "The run needs 421 s: the card's timeout is 530 (est 210); a 350 s cap cut the last run."],
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- Mandokir / Ohgan
MD_E = 11382  # NPC_MANDOKIR (zulgurub.h); guid 49286, home (-12195, -1948, 130) after the Speaker's death
MD = "Bloodlord Mandokir"
MD_G = 49286
SPEAKER_E = 11391  # NPC_VILETREE_SPEAKER; guid 49288, his death unlocks Mandokir (md:207-229 / 1138201)
SPEAKER_G = 49288
OHGAN_E = 14988  # mob_ohgan / 1498801-06
OHGAN = "Ohgan"
OHGAN_SLOT = 5  # TYPE_OHGAN (as_rows: `37, 5, ...`)
OHGAN_OFF = (-12210, -1948)  # 15 yd west of Mandokir's unlocked home (-12195, -1948, 130); UNSOURCED: that he follows One there
MD_LOW = (-12205, -1948, 130)  # 10 yd west of the low home (-12195, -1948, 130), ~44 yd from the ledge (-12167.8, -1927.25, 153.73)
MD_MAGO_GO = FLOOR.go(309, MD_LOW[0] - 18, MD_LOW[1], MD_LOW[2], "18 yd west of the foot of the stairs: where Mago is summoned")
MD_LOW_GO = FLOOR.go(309, MD_LOW[0], MD_LOW[1], MD_LOW[2], "the foot of the stairs, 10 yd west of Mandokir's low home")
MD_WALK = (-12190, -1948)  # five yd east of One's spot at the low home (-12195, -1948), the walk the Watch's 2 yd rule catches
MD_MOUNT = 23243  # the mount aura (md:125-127 / 1138205)
MD_LEVEL = 63
MD_CHARGE = 24408
MD_FEAR = 19134
MD_WHIRLWIND = 13736
MD_STRIKE = 16856
CHAIN_E = 15117  # the Chained Spirit (md:38-56 / 3091100); 19 of them
CHAINED = 19
SPIRIT_E = 15117  # the Chained Spirit of the kill's whisper and Revive (md:38-56 / 3091100)
SPIRIT = "Chained Spirit"


def unlock_mandokir():
    """The Speaker's death unlocks Mandokir and sends him to his home (md:207-229 / 1138201 -> 3090009-10); the Setup stands at the Speaker."""
    return [pick("Vilebranch Speaker", every=0.5, mx=20), w(0.5),
            say(".die", "FALLBACK, setup: the raid kills the Speaker; Mandokir is unlocked and walks to his home"), w(12)]


def spirit_near(mk):
    """The nearest Chained Spirit within 11 yd of One (CheckInteractDistance 2), re-picked on every 0.5 s poll: the spirit
    that shut his walk at the corpse (md:665-700 / 3091106, 3091108)."""
    n = esc(SPIRIT)
    return until("local n = UnitName('target') == '%s' and CheckInteractDistance('target', 2) "
                 "ClearTarget() TargetByName('%s', true) if n then return true end return false" % (n, n),
                 every=0.5, mx=30, mk=mk,
                 c="the nearest Chained Spirit reaches One (within 11 yd): the spirit walks to the corpse")


def rez_popup(tag):
    """The resurrect offer's popup kind under `tag` (the client's own read of the request)."""
    return lua("local w = 'nil' for _, k in ipairs({ 'RESURRECT', 'RESURRECT_NO_SICKNESS', 'RESURRECT_NO_TIMER' }) do "
               "if StaticPopup_Visible(k) then w = k end end return '%s popup=' .. w" % tag,
               "the resurrect popup's kind (the offer reached One)")


def one_dies_to(name, mk, dmg, god_mark, hmark):
    """One, at 1 hp with god off, takes the top threat of `name` and dies; `mk` stamps the death (ar25b's Krok 1/2 form)."""
    return [SELF, mark(god_mark), say(".god off", "One can die: the next swing is the card's death"),
            say(".modify hp 1", "FALLBACK, setup: One dies on the next swing"),
            pick(name), say(".gm off", "One is a player beside the boss"),
            say(".cometome", "FALLBACK: the boss is brought to One, where his swing reaches the 1 hp"),
            until("return CheckInteractDistance('target', 3) and true or false", every=1, mx=12, face=True,
                  c="the boss is in melee reach of One before the hit that makes him the top threat"),
            mark(hmark), say(".damage %d" % dmg, "FALLBACK: One the top threat"),
            until("return UnitIsDead('player')", every=0.5, mx=20, mk=mk,
                  c="One's death (the boss's swing on the top threat)")]


def card_mandokir():
    setup = solo_setup("Setup: a new instance, One by the Vilebranch Speaker on the ledge", SPEAKER_G, "Vilebranch Speaker",
                       pre_out=pre_out_bots(["Two", "Mago"]),
                       extra_chk=[entry_check(SPEAKER_E, after="ub")])
    # the Gurubashi Champion patrol (guids 49793-49796, spawn at (-12222, -1910, 133)) walks to the foot of the stairs and takes a player
    # there: the raid kills it first, one by one
    setup.actions = list(setup.actions[:-1]) + kill_neighbours([(g, "Gurubashi Champion") for g in (49793, 49794, 49795, 49796)], mk="cp0")         + list(setup.actions[-1:])
    setup.checks = list(setup.checks[:-1]) + dies_premises("cp0", [("Gurubashi Champion", 4)]) + list(setup.checks[-1:])
    party = party_step(["Two", "Mago"])
    low = MD_LOW_GO
    # ---- Step 1: the lock -- the Speaker lives, Mandokir cannot be selected and does not pull
    a = [say(low, "FALLBACK, setup: the foot of the stairs"), w(4),
         say(".gm off", "One is a player at the foot of the stairs"), w(2), mark("l0"),
         lua("ClearTarget() TargetByName('Bloodlord Mandokir', true) return 'l0 sel=' .. tostring(UnitName('target'))"),
         w(6), mark("l1"),
         lua("return 'l1 combat=' .. (UnitAffectingCombat('player') and 'yes' or 'no')"),
         say(".gm on", "FALLBACK: GM for the Speaker's kill"), w(1)]
    c = [E("l0 sel=nil", "lua", after="l0", within=3, mn=1,
           quote="MD1 (`md:224` / 3090010): NOT_SELECTABLE while the Speaker lives; his name is not in the player's selection"),
         F(att(MD_E), "wire", after="l0", before="l1",
           quote="MD2 (`md:358-376`, condition 309634 = not NOT_SELECTABLE): no pull while locked; the sight condition refuses him"),
         F(att(11356) + "player", "wire", after="l0", before="l1", premise=True,
           quote="the patrol of Gurubashi Champions 11356 was killed in the Setup: none takes One at the foot of the stairs"),
         E("l1 combat=no", "lua", after="l1", within=3, mn=1,
           quote="MD2: One is not in combat at the foot of the stairs while the Speaker lives")]
    st1 = Step("Locked", "The Speaker lives: Mandokir on the ledge can not be selected; One, GM off at the foot of the "
               "stairs, is not pulled", a, c)
    # ---- Step 2: the unlock -- the Speaker dies, Mandokir is selectable and walks to the foot of the stairs
    a = hop_to(SPEAKER_G, "the Speaker", wait=6) + [pick("Vilebranch Speaker"), mark("sd"),
         say(".die", "FALLBACK, setup: the raid kills the Speaker"), w(12), say(low), w(4), mark("u0"),
         lua("ClearTarget() TargetByName('Bloodlord Mandokir', true) return 'u0 near=' .. "
             "tostring(CheckInteractDistance('target', 4) and 1 or nil)",
             "MD1: where Mandokir stands after the unlock (a GM selects everything and sees every unit attackable, so only his "
             "place is read; the pull in the Pull step proves the unlock)")]
    c = [E("Vilebranch Speaker dies", "combat", after="sd", within=4, mn=1, premise=True,
           quote="the Speaker is dead (the raid's `.die`); the unlock is read from his death"),
         E("u0 near=1", "lua", after="u0", within=3, mn=1,
           quote="MD1 (`md:207-229` / 1138201 -> 3090009-10): his home is the foot of the stairs; he is within 28 yd of the low "
                 "spot (the ledge is ~44 yd); selectable and attackable are not read under GM (the pull is their proof)")]
    st2 = Step("Unlocked", "The Speaker dies: Mandokir is unlocked and walks down to the foot of the stairs", a, c)
    # ---- Step 3: the join -- Two and Mago beside One at the low spot, out of the pull until their own attack
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Mandokir's sight, where the bots join"), w(4)]
    a += join_acts(["Two", "Mago"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          say(".bot stay Mago", "the player's own bot command: Mago waits at Pagle's Point"), w(1),
          pick("Two"), mark("hm"),
          say(".modify hp 200000", "FALLBACK, setup: Two's health and max before the pull: Mandokir's sight takes him at the "
                                   "summon, before any later line"), w(1.5),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"),
          mark("mc"), lua("return 'mago combat=' .. trtcombat('Mago')", "Mago is out of any fight before the pull"), w(0.5)]
    c = [god_premise("Two"), god_premise("Mago"), near_premise("Two"), near_premise("Mago"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight before the pull; otherwise the pull's anchor cannot be judged"),
         E("mago combat=no", "lua", after="mc", within=3, mn=1, premise=True,
           quote="Mago stands out of any fight before the pull; otherwise the pull's anchor cannot be judged"),
         E("200000/200000", "wire", after="hm", within=3, mn=1, premise=True,
           quote="Two holds 200000 of 200000 before the pull: a Mortal Strike under 50 % then needs the card's own push")]
    st3 = Step("Join", "Two and Mago join at Pagle's Point, out of Mandokir's sight, and wait there; Two is the tank, Mago "
               "keeps at range", a, c, control=True)
    # ---- Step 4: the pull by sight -- the yell, the spirits, Ohgan; Charge and Fear on Mago, Whirlwind, Mortal Strike
    tl = TL("trtA", "b", anchor=(att(MD_E), "wire", "pw"))
    a = [say(low, "FALLBACK, setup: One (GM) at the foot of the stairs again, where Two is summoned"), w(4),
         mark("pw"), say(".summon Two", "FALLBACK: Two beside One at the foot of the stairs"), w(1.5),
         pick("Two"), say(".modify hp 200000", "FALLBACK, setup: one number is health and max (Two survives the pull above 50 %)"), w(1),
         say(".gm off", "One is a player inside his 40 yd sight"),
         say(".bot attack Two", "the player's own bot command: Two pulls"),
         wait_for("wire", att(MD_E), 10, after="pw", mk="pa",
                  c="MD2 (`md:358-376` / 1138238): Mandokir's sight takes a non-GM player in LOS within 40 yd; the attack "
                    "start is the pull"),
         say(".gm on", "FALLBACK: GM for the hits and the reads after the pull"), stamp("trtA"),
         # Mago comes after the pull (in sight of Mandokir he would be taken at the summon, before the pull's own line): 18 yd west of
         # the stairs, 15-25 yd from Mandokir, so the Charge has him in its 8-40 yd window
         say(MD_MAGO_GO, "FALLBACK: One (GM) 18 yd west of the foot of the stairs, where Mago is summoned (15-25 yd from Mandokir)"), w(2),
         say(".summon Mago", "FALLBACK: Mago beside One, away from Mandokir"), w(1.5),
         say(".bot stay Mago", "the player's own bot command: Mago holds there"), w(0.5),
         say(low, "FALLBACK: One (GM) at the foot of the stairs again"), w(1)]
    tl.do(1, [say(".bot attack Two", "the player's own bot command: Two takes him"), w(0.5),
              say(".bot attack Mago", "the player's own bot command: Mago attacks from range"), w(0.5),
              mark("oh0"), lua("ClearTarget() TargetByName('Ohgan', true) return 'oh=' .. tostring(UnitName('target'))",
                  "MD5: Ohgan selectable by One after the pull")])
    tl.do(2, [pick("Two"), say(".modify hp 500000", "FALLBACK, setup: Two survives the fight; one number is health and max"),
              mark("h0"), *push_to("Two", 45, mk="ms0", dmg=30000, flat=True), pick("Bloodlord Mandokir")])
    tl.do(13, [mark("vt"), lua("TargetByName('Bloodlord Mandokir', true) return 'md victim=' .. tostring(UnitName('targettarget'))",
                               "Mandokir's victim before the Charge window")])
    tl.do(31, [])
    c = [E(att(MD_E), "wire", after="pw", within=15, mn=1,
           quote="MD2 (`md:358-376` / 1138238): the pull by sight, the first attack start of the step; One holds no melee"),
         E("md victim=Two", "lua", after="vt", within=3, mn=1, premise=True,
           quote="MD10's premise: Two holds Mandokir (Mago, put on his list by the zone pull at Pagle's Point, can take the top "
                 "threat before his summon, and then no unit is 8-40 yd off)"),
         E("I'll feed your souls to Hakkar himself!", "chat", after="pw", within=20, mn=1, mx=1,
           quote="MD4 (`md:180` / 309303): the aggro yell, once"),
         E("seen %d hp" % CHAIN_E, "wire", after="pa", within=6, mn=CHAINED,
           quote="MD4 (`md:38-56` / 3091100): the 19 Chained Spirits 15117 at their fixed points, once each"),
         E("seen %d hp" % OHGAN_E, "wire", after="pa", within=6, mn=1, mx=1,
           quote="MD5 (`md:187-205` / 1138204 step 3): Ohgan 14988 comes with the dismount"),
         E("aura- %d %d" % (MD_E, MD_MOUNT), "wire", after="pa", within=6, mn=1,
           quote="MD5 (`md:187-205`): the mount aura 23243 is removed at the dismount (the wire form is UNSOURCED)"),
         W(tl, lo=14, hi=19, quote="MD10 (`md:540-583` / 1138235 -> 3091105): Charge 24408 first at 15 s",
           mn=1, mx=1, text=starts(MD_CHARGE, MD_E)),
         E("spell %d by %d hit on" % (MD_CHARGE, MD_E), "wire", after="pa", within=19, mn=1,
           quote="MD10: the Charge lands on Mago, the only unit 8-40 yd off (D9: the farthest and a random one are the same); rows delta 20261217120000 picks the farthest on the threat list and retries 5-10 s after a miss like md:540-566, so a red here is read from the server trace summary of the run: the 3091105 p0 line at the 15 s fire (ran / skip_condition, and whom)"),
         W(tl, lo=14, hi=21, quote="MD10 (`md:585-621` / 3091105 condition 35017, delay 1): Fear 19134 at once after "
           "the Charge, Mago within 4 yd after it", mn=1, **cast(MD_FEAR, MD_E)),
         W(tl, starts(MD_WHIRLWIND, MD_E), 19, 22, "MD11 (`md:623-637` / 1138236 20000; rows event_flags 9 and cast data_flags 12 "
           "since 20261214120000: a refused cast is retried, as the C++ keeps its timer until CAST_OK): Whirlwind 13736 first at "
           "20 s, once (19.9-20.5 s after the attack start on both worlds in 15 runs)", mn=1, mx=1),
         F(cast(MD_WHIRLWIND, MD_E)["text"], "wire", after="pa", within=18,
           quote="MD11 (`md:623-637` / 1138236, first 20 s): no Whirlwind before 20 s, the retry included"),
         E("spell %d by %d" % (MD_STRIKE, MD_E), "wire", after="ms0", within=16, mn=1,
           quote="MD12 (`md:639-653` / 1138237 condition 70043 HP <= 49): Mortal Strike 16856 once Two is under 50 % (the "
                 "first 1 s timer is long gone; a moving bot, the Whirlwind and the 3 s cooldown delay the first cast, which the C++ retries "
                 "until it goes through)"),
         F("spell %d by %d" % (MD_STRIKE, MD_E), "wire", after="pa", before="h0",
           quote="MD12 (`md:639-653` / 1138237 condition 70043 HP <= 49): none while Two is above 50 %"),
         E("spell %d by %d" % (MD_STRIKE, MD_E), "wire", anchor="spell %d by %d" % (MD_STRIKE, MD_E), after="ms0", plus=14, within=4, mn=1,
           quote="MD12 (`md:639-653` / 1138237, 15000): the next Mortal Strike 15 s after the first"),
         E("oh=Ohgan", "lua", after="oh0", within=3, mn=1,
           quote="MD5 (`md:187-205` / 1138204 step 3): Ohgan 14988 selectable by One")]
    a += tl.acts()
    st4 = Step("Pull", "One (GM off, god on) stands at the foot of the stairs, the bots are summoned beside him and Mandokir pulls "
               "by sight: the yell, 19 Chained Spirits, Ohgan; Two takes him, Mago stays at range; Charge and Fear on Mago at ~15 s, Whirlwind at ~20 s, "
               "Mortal Strike once Two is below 50 %", a, c)
    # ---- Step 5: the reset -- the raid wipes; Mandokir home, level 63, mounted, without Ohgan and the spirits
    a = [say(".bot remove Two", "the wipe: Two logs out"), say(".bot remove Mago", "the wipe: Mago logs out"), w(2)]
    a += die_acts("gd", "wp")
    a += up_acts(30)
    a += [say(".gm on", "FALLBACK: GM for the hop and the reads"), w(0.5)]
    a += hop_to(MD_G, "Mandokir after the reset", wait=6)
    a += [pick(MD), mark("r0"), say(".npc info", "FALLBACK, a GM read: his level after the reset"), w(1.5),
          mark("r0n"), say(".npc near 40", "FALLBACK, a GM read: no Ohgan and no Chained Spirit within 40 yd of him"), w(2)]
    acts, sl5 = slot_read(OHGAN_SLOT, "sl5", 0,
                          "MD3 (`md:98-136` / 1138232, 1138240): slot 5 (TYPE_OHGAN) is not started after the reset")
    a += acts
    c = [god_check("gd")] + die_checks("gd", MD_E, MD, "r0") + [
        E("Level: %d." % MD_LEVEL, "chat", after="r0", within=3, mn=1,
          quote="MD3 (`md:125-127` / 1138203): level 63 back after the reset"),
        E("aura+ %d %d" % (MD_E, MD_MOUNT), "wire", after="s6", within=40, mn=1,
          quote="MD3 (`md:125-127` / 1138205): the mount aura 23243 is cast again at the reset (the wire's aura line)"),
        E("Found near", "chat", after="r0n", within=3, mn=1, premise=True, quote="the GM read was answered"),
        F("entry %d" % OHGAN_E, "chat", after="r0n", within=3,
          quote="MD3 (`md:98-136` / 1138232): Ohgan is removed at the reset"),
        F("entry %d" % CHAIN_E, "chat", after="r0n", within=3,
          quote="MD3 (`md:98-136` / 1138240): the Chained Spirits are removed at the reset"),
        sl5]
    st5 = Step("Reset", "The raid wipes: the bots leave, One dies; Mandokir back home, level 63, mounted, without Ohgan and "
               "the spirits, slot 5 not started", a, c)
    add("zg-mandokir", "Mandokir",
        "Zul'Gurub: Bloodlord Mandokir -- locked until the Vilebranch Speaker dies, the pull by sight, the aggro yell, 19 "
        "spirits, Ohgan, Charge and Fear on the far player, Whirlwind, Mortal Strike under 50 %, the reset (MD1-MD5, "
        "MD10-MD12)",
        finish(setup, [party, st1, st2, st3, st4, st5]), 200,
        ["Measures W2, MD1-MD5, MD10-MD12: the lock and unlock by the Speaker, the pull by sight, the aggro, the spirits, "
         "Ohgan, Charge and Fear, Whirlwind, Mortal Strike, the reset.",
         "The fight is ended at 31 s on purpose: the Watch at 33 s would pick One or Mago at random (zg-mandokir-watch "
         "owns it).",
         "Mago is the only unit 8-40 yd off, so the Charge's target is the same under C++ (farthest) and rows (random) "
         "(D9)."],
        god_off=GOD_OFF, trash_why=TRASH_WHY)


def card_ohgan():
    # the zg-mandokir-watch setup: a fresh instance, the Speaker's AI read, then the Speaker killed (Mandokir unlocked)
    setup = solo_setup("Setup: a new instance, the Speaker dead (Mandokir unlocked)", SPEAKER_G, "Vilebranch Speaker",
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(SPEAKER_E, after="ub")])
    # the Gurubashi Champion patrol is killed first: left alone it joins Mandokir's pull and kills Two before the mark
    setup.actions = (list(setup.actions[:-1]) + unlock_mandokir()
                     + kill_neighbours([(g, "Gurubashi Champion") for g in (49793, 49794, 49795, 49796)], mk="cp0")
                     + list(setup.actions[-1:]))
    setup.checks = list(setup.checks[:-1]) + dies_premises("cp0", [("Gurubashi Champion", 4)]) + list(setup.checks[-1:])
    party = party_step(["Two"])
    # ---- Step 1: Two joins beside Mandokir and waits there (out of the pull until the bot's own attack)
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Mandokir's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    a += hop_to(MD_G, "One (GM) back at Mandokir at the foot of the stairs", wait=2)
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight before the pull; otherwise the pull's anchor cannot be judged")]
    st1 = Step("Join", "Two joins at Pagle's Point, out of Mandokir's sight, and waits there; One (GM) is back beside Mandokir",
               a, c, control=True)
    # ---- Step 2: the pull -- Ohgan comes, Sunder Armor and Thrash on Two
    tl = TL("trtA", "b", anchor=("seen %d hp" % OHGAN_E, "wire", "oh0"))
    c = [E("og1 tt=Two", "lua", after="oh0", within=5, mn=1,
           quote="OG1 (`oh:55-77` / 1498806 -> 3090004, every 1 s): Ohgan attacks Mandokir's victim, Two; the read is "
                 "Ohgan's target's target 2 s after he comes (D15: the rows poll the victim every 1 s, the C++ every tick)"),
         E("target %d -> player-" % OHGAN_E, "wire", anchor="seen %d hp" % OHGAN_E, after="pw", within=2, mn=1,
           quote="OG1 (`oh:55-77` / 1498806 -> 3090004): Ohgan's target on the wire right after he comes is a player, Two (Mandokir's "
                 "victim)"),
         W(tl, starts(24317, OHGAN_E), 4, 8,
           "OG2 (`oh:79-90` / 1498803, 5000 then 10000-15000): Sunder Armor 24317 on his victim first at 5 s", mn=1, mx=1),
         W(tl, starts(24317, OHGAN_E), 14, 21,
           "OG2 (`oh:79-90` / 1498803, 10000-15000): the next Sunder Armor 10-15 s after the first", mn=1, mx=1),
         E("gains 2 extra attacks through Thrash", "combat", after="oh0", within=20, mn=2,
           quote="OG3 (`oh:91-101` / 1498804, 5000-9000): Thrash 3391 on himself at 5-9 s and again 5-9 s later; the "
                 "combat log's extra-attacks line (SMSG_SPELLLOGEXECUTE from EffectAddExtraAttacks is not a wire line kind, "
                 "cpp-rm1-GO-review.md:171)"),
         # the pull step's part of the three windows the spec writes across steps (a window never leaves the step of its
         # `after` mark): Execution, the Watch and the Enrage are read again from the next step's start
         F("spell 7160 by %d" % OHGAN_E, "wire", after="pw", before="b21",
           quote="OG4: no Execute 7160 while Two is above 20 % during the pull"),
         F("spell 24315 by %d" % MD_E, "wire", after="pw", before="b21", premise=True,
           quote="no Decapitate 24315 on Two during the pull (the Watch's first pick at ~33 s is always Two once One is top); "
                 "otherwise the kill's Level Up cannot be judged"),
         F("aura+ %d %d" % (MD_E, 24318), "wire", after="pw", before="b21",
           quote="MD6: no Enrage 24318 before Ohgan's death (the pull step)")]
    a = [mark("pw"), say(".summon Two", "FALLBACK: Two beside One at Mandokir"), w(1.5),
         pick("Two"), say(".modify hp 200000", "FALLBACK, setup: one number is health and max (Two survives the pull above 20 %)"), w(1),
         say(".bot follow Two"), say(".bot attack Two", "the player's own bot command: Two attacks One's target, the pull"),
         wait_for("wire", att(MD_E), 15, after="pw",
                  c="MD2 (`md:358-376` / 1138238): Mandokir's sight takes Two, a non-GM player within 40 yd; the attack start is the pull"),
         stamp("trtA"),
         wait_for("wire", "seen %d hp" % OHGAN_E, 20, after="pw", mk="oh0",
                  c="MD5 (`md:187-205` / 1138204): Ohgan 14988 comes with the dismount, on Mandokir's victim")]
    tl.do(2, [lua("ClearTarget() TargetByName('%s', true) return 'og1 tt=' .. tostring(UnitName('targettarget'))" % esc(OHGAN),
                  "OG1: Ohgan's target's target, 2 s after he comes")])
    tl.do(20, [])
    a += tl.acts()
    st2 = Step("Ohgan", "Two pulls Mandokir: Ohgan comes and attacks Two; Sunder Armor at ~5 s, Thrash every 5-9 s", a, c)
    # ---- Step 3: One takes Mandokir off, Two is cut under 20 % (Execute) and under 3 % (Ohgan's kill)
    # `.gm off` first: a target picked with GM on is one a player cannot pick (lint `gm-target`)
    a = [say(".gm off", "One is a player: Mandokir's victim"), pick(MD),
         say(GM_HIT % 60000, "FALLBACK: One the top on Mandokir's list (god on)"),
         walk_to(OHGAN_OFF[0], OHGAN_OFF[1], "Mandokir follows One 15 yd west, his Whirlwind out of Two's reach"),
         MELEE_ON]
    a += [pick("Two"), mark("go0"), say(".modify hp 200000", "FALLBACK, setup: one number is health and max"), w(1),
          say(".god off", "FALLBACK: Two can die: the line goes out with him selected (the pick above), else it would hit One"), w(1), mark("x18"),
          say(GM_HIT_FLAT % 170000, "FALLBACK: Two from 100 % to 15 % in one hit, so no Execute can land before the mark"),
          say(".bot stay Two", "the player's own bot command: Two holds his spot, so the Watch's Gaze finds no move and Decapitate 24315 never lands on him")]
    # the second Execute starts 10 s after the first (10.0-10.5 s on the wire): the wait covers both starts before Two is pushed lower
    a += [pick(MD), wait_for("wire", starts(7160, OHGAN_E), 5, after="x18", mk="x2a"), w(11.5), mark("x1")]
    a += [pick("Two")]
    a += push_to("Two", 3, mk="k0", dmg=2500, flat=True)   # a hit is said only while he is >= 3 % (6000 of 200000): 2500 never kills
    a += [pick(MD), until("return trtdead('%s')" % esc("Two"), every=0.5, mx=30, mk="kd")]
    c = [E("Mode GOD : [OFF]", "chat", after="go0", within=5, mn=1, premise=True,
           quote="Two is mortal (`.god off` answers `Mode GOD : [OFF]`); a god bot never dies, so the kill cannot be judged"),
         F("spell 7160 by %d" % OHGAN_E, "wire", after="s4", before="x18",
           quote="OG4 (`oh:103-116` / 1498805, condition 309401 HP <= 19): no Execute 7160 while Two is above 20 %, "
                 "from this step's start to the crossing (x18)"),
         E(starts(7160, OHGAN_E), "wire", after="x18", within=3, mn=1,
           quote="OG4 (`oh:103-116` / 1498805 flags 9): the first Execute starts on the first tick under 20 % (rows) or 1 s after the "
                 "crossing (fixed C++); the start line, since its hit line trails it by up to 2.4 s"),
         E(starts(7160, OHGAN_E), "wire", after="x18", within=13, mn=2,
           quote="OG4 (`oh:103-116` / 1498805, 10000): the next Execute 10 s after the first (its start; the hit is cut by the Watch's "
                 "Decapitate when it lands on Two)"),
         E("spell 24312 by %d" % MD_E, "wire", after="x18", within=52, mn=1, mx=1,
           unless=["spell 24315 by %d" % MD_E], when_log="wire", branch="og:ohgan-kill",
           quote="OG5 (D16, `oh:41-53` / 1498801 -> 3090002): Mandokir's Level Up 24312 when Ohgan's kill reaches his KilledUnit "
                 "(read when no Decapitate 24315 took Two first: the kill is then Ohgan's)"),
         E("DING!", "chat", after="x18", within=52, mn=1, mx=1,
           unless=["spell 24315 by %d" % MD_E], when_log="wire", branch="og:ohgan-kill",
           quote="OG5 (D16, `oh:41-53` / 1498801 -> 3090002): Mandokir's SAY_DING_KILL after Ohgan's kill (same condition)"),
         E("spell 24315 by %d" % MD_E, "wire", after="x18", within=52, mn=1, mx=1,
           when=["spell 24315 by %d" % MD_E], when_log="wire", branch="og:decapitate",
           quote="OG5 / MD7 (`md:517`): when Mandokir's Watch lets the Decapitate 24315 land on Two before Ohgan's kill (both legal on both "
                 "worlds), it comes once; the kill is then Mandokir's, and the Ohgan-kill clauses are not asked"),
         F("aura+ %d %d" % (MD_E, 24318), "wire", after="s4", before="kd",
           quote="MD6: no Enrage 24318 before Ohgan's death (this step)")]
    st3 = Step("Execute and his kill",
               "One takes Mandokir (a big hit) and walks 15 yd off with him; Two, left to Ohgan, is cut under 20 %: Execute "
               "about 1 s later and 10 s after; then cut to under 3 % and Ohgan kills him: Mandokir's Level Up and DING", a, c)
    # ---- Step 4: Ohgan's death -- slot 5 done, Mandokir's Enrage
    a = [pick(MD), say(GM_HIT % 60000, "FALLBACK: One the top on Mandokir's list again, so he stays on One"), FACE, MELEE_ON, pick(OHGAN), mark("od")]
    a += [kill_to_death(OHGAN, mk="odd")]
    a += [w(3)]
    acts, sl5 = slot_read(OHGAN_SLOT, "sl5", 3,
                          "OG6 (`oh:35-39` / 1498802): Ohgan's death sets slot 5 (TYPE_OHGAN) = 3 (DONE)")
    a += acts
    a += [say(".gm on", "FALLBACK: GM for the end"), say(".bot remove Two", "the end: Two logs out")]
    c = [sl5,
         E("aura+ %d %d" % (MD_E, 24318), "wire", after="od", within=6, mn=1, mx=1,
           quote="MD6 (`md:187-205` / 1138206): Mandokir's Enrage 24318 when his raptor is dead"),
         E("goes into a rage after seeing his raptor fall in battle!", "chat", after="od", within=6, mn=1, mx=1,
           quote="MD6 (`md:187-205` / 1138206, text 309304): his emote as Ohgan falls in battle"),
         F("aura+ %d %d" % (MD_E, 24318), "wire", after="s5", before="od",
           quote="MD6: no Enrage before Ohgan's death, from this step's start to od")]
    st4 = Step("His death", "Ohgan is killed: slot 5 done, Mandokir enrages with his emote", a, c)
    add("zg-ohgan", "Mandokir",
        "Zul'Gurub: Ohgan -- on Mandokir's victim, Sunder Armor, Thrash, Execute under 20 %, his kill reaches Mandokir, his "
        "death: slot 5 done and Mandokir's Enrage (MD6, OG1-OG6)",
        finish(setup, [party, st1, st2, st3, st4]), 240,
        ["Measures W2, MD6, OG1-OG6: Ohgan on Mandokir's victim, Sunder, Thrash, Execute under 20 % and 10 s after, his kill "
         "reaching Mandokir, his death and the Enrage.",
         "OG4 reads the Execute timer on both worlds (the module fix and the rows flags are installed).",
         "One holds Mandokir 15 yd off so Ohgan alone lands Two's death before the 33 s Watch.",
         "The run needs 461 s: the card's timeout is 570 (est 240); a 390 s cap cut the last run."],
        god_off="the bot's death is judged (Ohgan's kill reaches Mandokir's KilledUnit): `.god off` goes to the bot alone, selected "
                "by name, in the Execute step; the lead stays god",
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the "
                     "Vilebranch Speaker, the W2 read of the AI class) and kills the Speaker, which unlocks Mandokir",
        trash_why=TRASH_WHY)


def card_mandokir_watch():
    # the Setup: the Speaker's AI read, then the Speaker killed (Mandokir unlocked)
    setup = solo_setup("Setup: a new instance, the Speaker dead (Mandokir unlocked)", SPEAKER_G, "Vilebranch Speaker",
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(SPEAKER_E, after="ub")])
    setup.actions = list(setup.actions[:-1]) + unlock_mandokir() + list(setup.actions[-1:])
    party = party_step(["Two"])
    # ---- Step 1: the join -- Two beside One at the foot of the stairs, out of the pull until his own attack
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Mandokir's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    a += hop_to(MD_G, "One (GM) back at Mandokir at the foot of the stairs")
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight before the pull; otherwise the pull's anchor cannot be judged")]
    st1 = Step("Join", "Two joins at Pagle's Point, out of Mandokir's sight, and waits there; One (GM) is back beside Mandokir",
               a, c, control=True)
    # ---- Step 2: the Watch on the player who stands still -- no Decapitate, One lives
    tl = TL("trtA", "b", anchor=(att(MD_E), "wire", "pw"))
    a = [mark("pw"), say(".summon Two", "FALLBACK: Two beside One at Mandokir"), w(1.5),
         say(".bot follow Two"), say(".bot attack Two", "the player's own bot command: Two pulls Mandokir"),
         wait_for("wire", att(MD_E), 15, after="pw",
                  c="MD2 (`md:358-376` / 1138238): Mandokir's sight takes Two, a non-GM player within 40 yd; the attack start is the pull"),
         stamp("trtA")]
    tl.do(3, [say(".gm off", "One is a player: the Watch's non-top candidate"),
              pick(MD),
              say(GM_HIT % 1, "FALLBACK: One on his list with a token threat, far under Two"),
              CLEAR])
    tl.do(30, [mark("w1")])
    tl.m(45)  # a mark between the first Gaze's end and the second one's landing: the next step waits for the second Gaze after it
    tl.do(45, [mark("w1e"), lua("return 'w1 dead=' .. (UnitIsDead('player') and 'yes' or 'no')")])
    c = [W(tl, starts(24314, MD_E), 31, 37, "MD8 (`md:465-493` / 1138233 -> 3091102): the Watch 24314 on the player who is not on top, "
           "first at 33 s; the first one only", mn=1, mx=1),
         E("I'm watching you!", "chat", after="w1", within=8, mn=1, mx=1,
           quote="MD8 (309411 `$N! I'm watching you!`): the yell names One (the client's `$N` is UnitName('player'), One)"),
         E("Don't make me angry. You won't like it when I'm angry.", "chat", after="w1", within=8, mn=1,
           quote="MD8 (309412): the whisper to the watched player, One"),
         F("spell 24315 by 11382", "wire", after="w1", before="w1e",
           quote="MD9 (`md:378-392` / aura event 24314 -> 3091104): no Decapitate 24315 on a player who stood still"),
         E("w1 dead=no", "lua", after="w1e", within=3, mn=1,
           quote="MD9: One lives (god on; the clause is the Decapitate forbid, this is the read)")]
    a += tl.acts()
    st2 = Step("Watch, standing still",
               "Two pulls and tanks; One adds a token hit and stands still in melee range: at ~33 s Mandokir names One and "
               "whispers to him; One does not move and lives", a, c)
    # ---- Step 3: the Watch's walk -- One moves and dies by Decapitate
    a = [mark("w2s"), lua("TargetUnit('player') return 'self'", "One selects himself"),
         say(".modify hp 2699", "FALLBACK: One is healed from the 1 hp of the first Watch step before god goes off (one number is health and max)"),
         pick(MD), FACE, MELEE_ON, say(GM_HIT % 1, "One in melee with him"),
         wait_for("wire", "aura+ player 24314", 35, after="b45", mk="gz", c="the second Gaze lands on One"),
         mark("gd"), say(".god off", "FALLBACK: One can die: the Watch's Decapitate is the step's own kill"), MELEE_OFF,
         pick(MD), A({"step_back": 5}, "One moves in the second Watch (on him for 6 s from the hit): the rule's trigger, a step of 5 "
                                      "yd from where he stands (over 2 and under 8)")]
    tl.flush()
    tl.do(76, [mark("w2e"), lua("return 'w2 dead=' .. (UnitIsDead('player') and 'yes' or 'no')")])
    a += tl.acts()
    a += up_acts(30)
    a += [say(".god on", "One cannot die again"), say(".bot remove Two", "the end: Two logs out")]
    c = [god_check("gd"),
         E(starts(24314, MD_E), "wire", after="w2s", within=26, mn=1,
           quote="MD8 (`md:465-493` / 1138233, 20000, gated on no Watch target): the second Watch ~20 s after the first, on One "
                 "(counted in this step: the first step ends with the first Gaze)"),
         E("spell 24315 by 11382", "wire", after="gd", within=25, mn=1, any_=["start 24315 by 11382"],
           quote="MD9 (`md:495-538` / 1138234 -> 3091103, condition 450028 within 40 yd): Decapitate after the move, while the "
                 "second Watch is still on One"),
         E("w2 dead=yes", "lua", after="w2e", within=3, mn=1,
           quote="MD9: One is dead (the Watch's Decapitate)")]
    st3 = Step("Watch, walking",
               "The second Watch lands on One (6 s from the hit): One steps 5 yd at once and dies by Decapitate", a, c)
    add("zg-mandokir-watch", "Mandokir",
        "Zul'Gurub: Bloodlord Mandokir's Watch -- on the player who is not on top at 33 s, the yell and the whisper, "
        "standing still lives, walking dies by Decapitate (MD8, MD9)",
        finish(setup, [party, st1, st2, st3]), 210,
        ["Measures W2, MD8-MD9: the Watch on the non-top player at 33 s and 20 s later, the yell and the whisper, standing "
         "still lives, walking dies.",
         "One stays within melee range so no Charge (8-40 yd) and no Fear move him; his own walk is the only move.",
         "God goes off only for the second Watch; the reset after gd is the bots' removal and One's revive.",
         "Risk: with god off a Whirlwind can kill One before the Decapitate is judged.",
         "The run needs 421 s: the card's timeout is 530 (est 210); a 350 s cap cut the last run. The rows repeat the Watch 27 s "
         "after the first, the C++ 20 s: the second-Watch clause is red on w1 until the rows are fixed."],
        god_off="the lead's death is judged (the Watch's Decapitate): god goes off only for the second Watch, and the "
                "up_acts raise him after gd",
        trash_why=TRASH_WHY,
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the "
                     "Vilebranch Speaker, the W2 read of the AI class) and kills the Speaker, which unlocks Mandokir")


def card_mandokir_spirits():
    # the Setup: the Speaker's AI read, then the Speaker killed (Mandokir unlocked)
    setup = solo_setup("Setup: a new instance, the Speaker dead (Mandokir unlocked)", SPEAKER_G, "Vilebranch Speaker",
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(SPEAKER_E, after="ub")])
    setup.actions = list(setup.actions[:-1]) + unlock_mandokir() + list(setup.actions[-1:])
    party = party_step(["Two"])
    # ---- Step 1: the join -- Two beside One at the foot of the stairs, out of the pull until his own attack
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Mandokir's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    a += hop_to(MD_G, "One (GM) back at Mandokir at the foot of the stairs")
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight before the pull; otherwise the pull's anchor cannot be judged")]
    st1 = Step("Join", "Two joins at Pagle's Point, out of Mandokir's sight, and waits there; One (GM) is back beside Mandokir",
               a, c, control=True)
    # ---- Step 2: MD7, MD13, MD14 on the bot -- Two dies, the kill, a spirit walks and revives him
    a = [mark("pw"), say(".summon Two", "FALLBACK: Two beside One at Mandokir"), w(1.5),
         say(".bot follow Two"), say(".bot attack Two", "the player's own bot command: Two pulls Mandokir and tanks"),
         wait_for("wire", att(MD_E), 15, after="pw", mk="pa",
                  c="MD2 (`md:358-376` / 1138238): Mandokir's sight takes Two, a non-GM player within 40 yd; the attack "
                    "start is the pull"),
         w(3), say(".gm off", "One is a player: Mandokir keeps a target on his list when Two dies"), pick(MD),
         say(GM_HIT % 1, "FALLBACK: One on his list with a token threat, so he holds One after Two's death"), mark("l0"),
         say(".npc info", "FALLBACK, a GM read: his level before the kill"), w(1.5)]
    a += [mark("sl0"),
          lua("return 'sl near=' .. tostring(CheckInteractDistance('target', 4) and 'yes' or 'no')",
              "same-level: One stands beside Mandokir at his spawn before the kill"), w(0.5), mark("sl1")]
    a += [mark("go0"), pick("Two"), w(0.5),
          say(".god off", "FALLBACK: Two can die: the line goes out with him selected (the pick above), else it would hit One"),
          w(1)]
    a += push_to("Two", 5, mk="k0", dmg=1000, coarse=(3000, 30), flat=True)
    a += [wait_for("combat", "Two dies", 20, after="go0", mk="kd",
                   c="the bot's first death in the combat log; the kill's Level Up and DING are read from it"),
          pick("Two"), say(".god on", "FALLBACK: Two cannot die again once the spirit raises him; a second death takes "
                                      "him off Mandokir's list, and One's death would then be a wipe (Reset clears the "
                                      "player to raise and despawns the spirits)"),
          w(1), pick(MD), mark("l1"),
          say(".npc info", "FALLBACK, a GM read: his level after the kill"), w(1.5),
          wait_for("wire", "spell 24341 by %d hit on player-" % SPIRIT_E, 20, after="kd", mk="rv",
                   c="the spirit's Revive on Two: the bot is up again"),
          pick("Two"), say(".modify hp 500000", "FALLBACK: one number is health and max"), pick(MD)]
    c = [E("Mode GOD : [OFF]", "chat", after="go0", within=5, mn=1, premise=True,
           quote="Two is mortal (`.god off` answers `Mode GOD : [OFF]`); a god bot never dies, so the kill cannot be judged"),
         E("Level: 63.", "chat", after="l0", within=3, mn=1, premise=True,
           quote="MD3 premise (`md:125` / 3090012): his level is 63 before the kill; otherwise the +1 cannot be judged"),
         E("sl near=yes", "lua", after="sl0", before="sl1", mn=1, premise=True,
           quote="same-level: One stands beside Mandokir at his spawn (within 28 yd, CheckInteractDistance 4) before the kill; "
                 "otherwise the `.cometome` walk-ins in steps 3 and 4 would be a line over the stairs, not the subject"),
         E("spell 24312 by 11382", "wire", after="go0", within=12, mn=1, mx=1,
           quote="MD7 (`md:146-176` / 1138207 -> 3090012): Mandokir's Level Up 24312 on the kill, once; the pushed bot's "
                 "death reaches KilledUnit"),
         E("DING!", "chat", after="go0", within=12, mn=1, mx=1,
           quote="MD7 (`md:146-176`, text 309305): his SAY_DING_KILL on the kill, once"),
         E("Level: 64.", "chat", after="l1", within=3, mn=1,
           quote="MD7 (`md:152` / 3090012): his level +1 after the kill"),
         E("move %d " % SPIRIT_E, "wire", after="kd", within=12, mn=1,
           quote="MD13 (`md:407-447`, 665-700 / 1138239 -> 3091106, 3091108): the nearest ready spirit walks to Two's corpse"),
         E("spell 24341 by %d" % SPIRIT_E, "wire", after="kd", within=20, mn=1,
           quote="MD14 (`md:700-750` / 1511731 -> 3091107, delay 3, condition 121): Revive 24341 at the corpse of a bot "
                 "still a corpse")]
    st2 = Step("Two dies",
               "Two tanks; his health is cut to under 5 % and Mandokir's swings kill him: Level Up and DING, level 64; a "
               "Chained Spirit walks to Two's corpse and casts Revive", a, c)
    # ---- Step 3: One dies; a spirit walks and revives him
    a = [mark("t2"), lua("return 'two up=' .. (UnitIsDeadOrGhost('party1') and 'no' or 'yes')",
                         "Two is up and on Mandokir's list before One's death")] + one_dies_to(MD, "d1", 20000, "gd", "h1")
    a += [spirit_near("sp1"),
          until("for _, k in ipairs({ 'RESURRECT', 'RESURRECT_NO_SICKNESS', 'RESURRECT_NO_TIMER' }) do "
                "if StaticPopup_Visible(k) then return true end end return false", every=0.5, mx=30, mk="rvo",
                c="the spirit's Revive on One: the request reaches the client as its popup (not fatal: a missing Revive is "
                  "read by its own MD14 clause, and step 4 still runs)"),
          w(0.3), rez_popup("rz1"),
          SELF, say(".god on", "One cannot die again: at 1 max hp the next Whirlwind would kill him after the accept"),
          mark("acc1"),
          lua("AcceptResurrect() return 'acc1 asked'", "One accepts the offer"),
          w(2), lua("return 'acc1 alive=' .. (UnitIsDeadOrGhost('player') and 'no' or 'yes')",
                    "One is alive after the accept"),
          SELF, say(".revive", "FALLBACK: One up for step 4 if no Revive came (a Lua `.revive` from a dead One never runs; "
                               "on a live One it is a no-op heal)")]
    c = [E("two up=yes", "lua", after="t2", within=3, mn=1, premise=True,
           quote="Two is alive before One dies; otherwise One's death empties Mandokir's list, he evades and his Reset clears "
                 "the player to raise (`md:122`, 133), so no spirit can be judged"),
         god_check("gd"),
         E("I am released through you! Avenge me!", "chat", after="gd", within=10, mn=1, mx=1,
           quote="MD13 (`md:430` / 309413): exactly one spirit whispers to the corpse"),
         F("spell 24341", "wire", after="d1", before="sp1",
           quote="MD14 (`md:690-698`, 707-716): no Revive from afar; the spirit walks first"),
         F("spell 24341", "wire", after="sp1", within=2,
           quote="MD14 (`md:713`, 720-723 / 3091107 delay 3): the spirit waits ~2.5 s at the corpse; the until's 0.5 s "
                 "poll is the margin"),
         E("spell 24341 by %d hit on player" % SPIRIT_E, "wire", after="sp1", within=12, mn=1,
           quote="MD14 (`md:727-729` / 3091107 condition 121): Revive 24341 on One, still a corpse with no rez pending"),
         E("rz1 popup=RESURRECT", "lua", after="sp1", mn=1,
           quote="MD14 (SpellEffects.cpp:4882-4883): the resurrect request reaches One as the client's popup"),
         E("acc1 alive=yes", "lua", after="acc1", within=3, mn=1,
           quote="MD14: One is alive after he accepts the offer"),
         E("gone %d" % SPIRIT_E, "wire", after="sp1", within=12, mn=1, mx=1,
           quote="MD14 (`md:701-704` / 3091107 gone at 4): the one spirit that cast is removed, no other")]
    st3 = Step("One dies, revived",
               "One, at 1 hp, takes the top threat and dies to Mandokir: exactly one spirit whispers to him, walks to his "
               "corpse, waits ~2.5 s and casts Revive; One accepts and is alive; that spirit is gone", a, c)
    # ---- Step 4: One dies again, up before the spirit -- no Revive, the spirit gone
    a = [SELF, mark("al2"), lua("return 'al2 alive=' .. (UnitIsDeadOrGhost('player') and 'no' or 'yes')",
                                "One is up before the second death")] + one_dies_to(MD, "d2", 30000, "gd2", "h2")
    a += [SELF, w(1), say(".god on", "One cannot die again: the revive below leaves him Mandokir's top threat"),
          say(".revive", "FALLBACK: One is up before the spirit"), mark("rv2"),
          spirit_near("sp2"), w(12),
          say(".god on", "One cannot die again"), say(".gm on", "FALLBACK: GM for the end"),
          say(".bot remove Two", "the end: Two logs out")]
    c = [E("al2 alive=yes", "lua", after="al2", within=3, mn=1, premise=True,
           quote="One is alive at the step's start; otherwise the second death cannot happen"),
         E("I am released through you! Avenge me!", "chat", after="gd2", within=10, mn=1, mx=1,
           quote="MD13 (`md:404-434` / 309413): the next ready spirit whispers to the second corpse"),
         F("spell 24341", "wire", after="rv2", within=12,
           quote="MD14 (`md:720` / 3091107 condition 121): no Revive on a player who is up; the spirit removes itself"),
         E("gone %d" % SPIRIT_E, "wire", after="sp2", within=12, mn=1, mx=1,
           quote="MD14 (`md:731-734` / 3091107 gone at 4): the spirit that came to the live player is gone, no cast (about 4.4 s "
                 "of walking plus the 2.5 s timer, so 12 s)")]
    st4 = Step("One dies, up already",
               "One dies a second time and revives himself (.revive) before the next spirit arrives: that spirit comes, "
               "casts no Revive and is gone within ~3 s", a, c)
    add("zg-mandokir-spirits", "Mandokir",
        "Zul'Gurub: Bloodlord Mandokir's kills and the Chained Spirits -- Level Up and DING on a kill, the nearest spirit "
        "walks to the corpse, Revive after 2.5 s, gone without a Revive when the player is up already (MD7, MD13, MD14)",
        finish(setup, [party, st1, st2, st3, st4]), 301,
        ["Measures W2, MD7, MD13-MD14: the kill (Level Up, DING, level +1), the nearest spirit's whisper and walk, Revive "
         "after 2.5 s, no Revive on a player already up.",
         "Two's death proves MD7 (the bot is the SHEET's victim); One's two deaths are the readable whisper and popup.",
         "God is off from step 3; each reset follows its gd (One's revive, god on). Two is made mortal in step 2 and One holds "
         "Mandokir's threat list (GM off, a token hit), so he does not evade when Two dies.",
         "Risk: a bot that releases its spirit before the Chained Spirit reaches it; UNSOURCED: that TargetByName picks the "
         "nearest Chained Spirit when more than one is near.",
         "The run needs 541 s: the card's timeout is 650 (est 301); a 470 s cap cut the last run."],
        god_off="the lead dies in steps 3 and 4: god goes off for each death (`.god off`, gd / gd2) and back on after the "
                "reset (the accepted Revive / the `.revive` before the next spirit)",
        trash_why=TRASH_WHY,
        setup_reason="the Setup is the raid entry every card needs (the unbind, the hop into a fresh instance at the "
                     "Vilebranch Speaker, the W2 read of the AI class) and kills the Speaker, which unlocks Mandokir")


# ---------------------------------------------------------------- Hakkar
HK_E = 14834  # NPC_HAKKAR (zulgurub.h); guid 49678, z 54: inside his leash 45.8-57.28
HK = "Hakkar"
HK_G = 49678
HK_SLOT = 9  # TYPE_HAKKAR (as_rows: `37, 9, ...`)
HK_SIPHON = 24324  # Blood Siphon (hk:179-186 / 1483436)
HK_BLOOD = 24328  # Corrupted Blood (hk:188-199 / 1483437)
HK_INSANITY = 24327  # Cause Insanity (hk:201-218 / 1483435); not judged (HK7)
HK_JEKLIK = 24687  # Aspect of Jeklik (hk:230-240 / 1483439)
HK_VENOXIS = 24688  # Aspect of Venoxis (hk:242-252 / 1483440)
HK_MARLI = 24686  # Aspect of Mar'li (hk:254-264 / 1483441)
HK_THEKAL = 24689  # Aspect of Thekal (hk:266-276 / 1483442)
HK_EV_JEKLIK = 1483439  # the rows event of the Aspect of Jeklik (AND condition 10309653)
HK_EV_ARLOKK = 1483443  # the rows event of the Aspect of Arlokk (AND condition 10309657)
HK_ARLOKK = 24690  # Aspect of Arlokk (hk:278-288 / 1483443)

def card_hakkar():
    q = ("HK9-HK13 premise (`hk:230-288` / 1483439-1483443, the slots 1, 2, 3, 4, 6 of the five priests): every priest is alive, so "
         "each aspect comes at its full timer")
    setup = solo_setup("Setup: a new instance at Hakkar 49678, every priest alive", HK_G, HK,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(HK_E, after="ub")])
    acts, pre = slot_reads((1, 2, 3, 4, 6), 0, q)
    setup.actions = setup.actions[:-1] + acts + setup.actions[-1:]
    # slot 2 (Jeklik) reads FAIL (2), not 0, at the create: her Reset writes it (`jk:109-110`), the same on both worlds; FAIL is "not
    # done" for the Power count
    pre[1]["any"] = ["Instance data 2 = 2"]
    pre[1]["quote"] = qt("P", pre[1]["quote"][len("Premise: "):] + "; slot 2 reads FAIL (2) at the create: Jeklik's Reset writes it "
                         "(`jk:109-110`), and FAIL is not done for the Power count")
    setup.checks = setup.checks[:-1] + pre + setup.checks[-1:]
    party = party_step(["Two"])
    # ---- Step 1: Two joins beside One and stays out of the pull
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Hakkar's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    a += hop_to(HK_G, "One (GM) back at Hakkar", wait=4)
    c = [god_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight before the pull; otherwise the pull's anchor cannot be judged")]
    st1 = Step("Join", "Two joins at Pagle's Point, out of Hakkar's sight, and stays there; One (GM) is back beside Hakkar",
               a, c, control=True)
    # ---- Step 2: the pull -- the yell and slot 9, the five aspects, Corrupted Blood, the Siphon at 90 s
    tl = TL("trtA", "b", anchor=(att(HK_E), "wire", "pw"))
    a = [mark("pw"), say(".summon Two", "FALLBACK: Two beside One at Hakkar"), w(1.5), say(".bot follow Two"),
         say(".bot attack Two", "the player's own bot command: Two pulls Hakkar"),
         wait_for("wire", att(HK_E), 15, after="pw", c="Hakkar takes Two: the pull's attack start is the windows' anchor"),
         stamp("trtA")]
    tl.do(1, [say(".gm off", "One is a player beside Hakkar"), pick(HK), MELEE_ON])
    tl.do(3, slot_read(HK_SLOT, "s9", 1, "HK1 (`hk:123-130` / 1483432, `37, 9, 1`): the aggro writes slot 9 = 1")[0])
    tl.do(96, [])
    c = [E("PRIDE HERALDS THE END OF YOUR WORLD.", "chat", after="pw", within=3, mn=1, mx=1,
           quote="HK1 (`hk:123-130` / 1483432, text 309402): the aggro yell, once"),
         E("Instance data 9 = 1", "chat", after="s9", within=5, mn=1,
           quote="HK1 (`hk:123-130` / 1483432, `37, 9, 1`): slot 9 in progress"),
         W(tl, starts(HK_JEKLIK, HK_E), 3, 7, "HK9 (`hk:230-240` / 1483439): Aspect of Jeklik 24687 on the victim at 4 s", mn=1, mx=1),
         W(tl, lo=13, hi=22, quote="HK9 (`hk:230-240` / 1483439, the next 10-14 s): Aspect of Jeklik again", mn=1,
           **cast(HK_JEKLIK, HK_E)),
         W(tl, lo=6, hi=10, quote="HK10 (`hk:242-252` / 1483440): Aspect of Venoxis 24688 at 7 s", mn=1, mx=1,
           text=starts(HK_VENOXIS, HK_E)),
         W(tl, lo=14, hi=20, quote="HK10 (`hk:242-252` / 1483440, the next 8 s): Aspect of Venoxis again", mn=1,
           **cast(HK_VENOXIS, HK_E)),
         W(tl, lo=7, hi=11, quote="HK12 (`hk:266-276` / 1483442): Aspect of Thekal 24689 on himself at 8 s", mn=1, mx=1,
           text=starts(HK_THEKAL, HK_E)),
         W(tl, lo=22, hi=29, quote="HK12 (`hk:266-276` / 1483442, the next 15 s): Aspect of Thekal again", mn=1,
           **cast(HK_THEKAL, HK_E)),
         W(tl, lo=11, hi=15, quote="HK11 (`hk:254-264` / 1483441): Aspect of Mar'li 24686 at 12 s", mn=1, mx=1,
           text=starts(HK_MARLI, HK_E)),
         W(tl, lo=21, hi=28, quote="HK11 (`hk:254-264` / 1483441, the next 10 s): Aspect of Mar'li again", mn=1,
           **cast(HK_MARLI, HK_E)),
         W(tl, lo=14, hi=18, quote="HK6 (`hk:188-199` / 1483437): Corrupted Blood 24328 on a random attacker at 15 s (One or Two)",
           mn=1, mx=1, text=starts(HK_BLOOD, HK_E)),
         W(tl, lo=28, hi=37, quote="HK6 (`hk:188-199` / 1483437, the next 14-16 s): Corrupted Blood again", mn=1,
           **cast(HK_BLOOD, HK_E)),
         W(tl, lo=17, hi=24, quote="HK13 (`hk:278-288` / 1483443): Aspect of Arlokk 24690 on himself at 18 s (the Cause Insanity "
                                  "cast at 17 s may hold it on w2)", mn=1, mx=1, text=starts(HK_ARLOKK, HK_E)),
         W(tl, lo=89, hi=96, quote="HK5 (`hk:179-186` / 1483436): Blood Siphon 24324 at 90 s", mn=1, mx=1,
           text=starts(HK_SIPHON, HK_E)),
         F(cast(HK_SIPHON, HK_E)["text"], "wire", after="pw", within=88,
           quote="HK5 (`hk:179-186` / 1483436): no Blood Siphon before 88 s; the first is at 90 s")]
    a += tl.acts()
    st2 = Step("Pull", "Two pulls Hakkar, One joins: the yell and slot 9 in progress; Jeklik at ~4 s, Venoxis ~7 s, Thekal ~8 s, "
               "Mar'li ~12 s, Corrupted Blood ~15 s, Arlokk ~18 s, each again on its timer; Blood Siphon at ~90 s", a, c)
    # ---- Step 3: the reset -- the bot leaves, One dies, slot 9 not started
    a = [say(".bot remove Two", "FALLBACK: the bot logs out (the wipe's death is One's alone)"), w(2)]
    a += die_acts("gd", "wp") + up_acts(30)
    a += [say(".god on", "One cannot die again"), say(".gm on", "FALLBACK: GM for the hop"), w(5)]
    acts, r9 = slot_read(HK_SLOT, "r9", 0,
                         "HK2 (`hk:101-121` / 1483431, 1483444: the reset at the evade), `37, 9, 0`: slot 9 not started")
    a += acts
    c = [god_check("gd")] + die_checks("gd", HK_E, HK, "r9") + [r9]
    st3 = Step("Reset", "The bot leaves and One dies: slot 9 not started", a, c)
    # ---- Step 4: the death -- pulled again and killed, slot 9 done
    a = pull_boss(HK_E, HK, HK_G, pw="pw2", swing=True)
    a += [w(3), kill_to_death(HK, mk="hd"), w(3)]
    acts, d9 = slot_read(HK_SLOT, "d9", 3,
                         "HK3 (`hk:132-136` / 1483433, 1483444: the death), `37, 9, 3`: slot 9 done")
    a += acts
    c = [E("Hakkar dies", "combat", after="pw2", within=60, mn=1, premise=True,
           quote="HK3 premise: Hakkar's death in the combat log (the raid's damage); otherwise slot 9 = 3 cannot be judged"),
         d9]
    st4 = Step("Death", "Hakkar pulled again and killed: slot 9 done", a, c)
    add("zg-hakkar", "Hakkar",
        "Zul'Gurub: Hakkar -- the aggro yell and slot 9, the five aspects with every priest alive, Corrupted Blood, Blood Siphon "
        "at 90 s, the reset and the death (HK1-HK3, HK5, HK6, HK9-HK13)",
        finish(setup, [party, st1, st2, st3, st4]), 317,
        ["Measures W2, HK1-HK3, HK5, HK6, HK9-HK13: the aggro, the five aspects with every priest alive, Corrupted Blood, Blood "
         "Siphon at 90 s, the reset and the death.",
         "The windows carry D20's slack (the C++ pauses its timers while Hakkar casts; Cause Insanity at ~17 s is the cast in reach).",
         "HK7 (Cause Insanity's threat restore), HK4 (the height leash) and HK8 (Berserk at 10 min) are not judged here.",
         "The run needs 561 s: the card's timeout is 670 (est 317); a 490 s cap cut the last run."],
        companion=["Two"],
        god_off="the wipe (the Reset, `die_acts`): the lead dies (`.die`) so Hakkar evades and resets; the card puts god mode back "
                "on and raises him",
        trash_why=TRASH_WHY)


def card_hakkar_aspects():
    setup = solo_setup("Setup: a new instance at Hakkar 49678", HK_G, HK,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(HK_E, after="ub")])
    # the Power's stacks are read on the wire (`aura+ 14834 24692 xN`): benilla's UnitBuff returns no spell id and read 0 everywhere
    setup.checks = [E("aura+ %d 24692 x5" % HK_E, "wire", after="s0", before="su", premise=True, any_=["auras: 24692"],
                      quote="every priest alive: Hakkar's Power 24692 stands at 5 stacks at his create")] + setup.checks
    party = party_step(["Two"])
    a = [pick(HK),
         say(".debug instancedata 1 3"), say(".debug instancedata 2 3"),
         gm_kill(HK, mk="k1"),
         say(".debug instancedata 9 0", "FALLBACK, setup: his own slot back (the GM kill is not the test)"),
         pick(HK), mark("rs"), say(".respawn", "FALLBACK, setup: Hakkar alive again"), w(4),
         say(".debug instancedata 0 0", "FALLBACK, setup: the recount a priest's death (24693) sends: SetData(TYPE_HAKKAR_POWER)"),
         w(1), pick(HK)]
    c = [E("aura+ %d 24692 x3" % HK_E, "wire", after="rs", within=10, mn=1,
           quote="recounted by the priest-death SetData (`in:189-191`): 5 - 2; `.respawn` alone is not his create on the C++ world "
                 "(Creature.cpp:270-271), so the recount is sent by hand")]
    st1 = Step("Two priests done",
               "Slots 1 and 2 (Arlokk, Jeklik) set done, Hakkar killed and respawned, the recount sent (24693's SetData): "
               "Hakkar's Power shows 3 stacks",
               a, c)
    a = [say(".debug instancedata 3 3"), say(".debug instancedata 4 3"), say(".debug instancedata 6 3"),
         gm_kill(HK, mk="k2"), say(".debug instancedata 9 0"), mark("rs2"), say(".respawn"), w(4),
         say(".debug instancedata 0 0", "FALLBACK, setup: the recount a priest's death (24693) sends: SetData(TYPE_HAKKAR_POWER)"),
         w(1), pick(HK)]
    a += [mark("pj")] + join_acts(["Two"], role="tank", attack=True)
    a += [wait_for("wire", att(14834), 15, after="pj"), mark("pw"), w(30), say(".bot remove Two"), say(".gm on")]
    c = [F("aura+ %d 24692" % HK_E, "wire", after="rs2", within=10,
           quote="no priest alive: no Power 24692 on him after the recount"),
         F("spell 24687 by 14834", any_=["spell 24688 by 14834", "spell 24686 by 14834", "spell 24689 by 14834",
                                         "spell 24690 by 14834"], log="wire", after="pw", within=30,
           quote="no aspect once every priest is done (all five first timers are under 18 s)"),
         E("spell 24328 by 14834", "wire", after="pw", within=20, mn=1, premise=True,
           quote="the fight is on (Corrupted Blood at 15 s)")]
    st2 = Step("Every priest done",
               "Slots 3, 4 and 6 set done too, Hakkar respawned and the recount sent: no Power; Two pulls him and for 30 s no aspect "
               "comes",
               a, c)
    add("zg-hakkar-aspects", "Hakkar",
        "Zul'Gurub: Hakkar's Power and the dead priests -- 24692 stacks = the priests not done, recounted by the priest-death SetData; no "
        "aspect once its priest is done (HK14, I1)",
        finish(setup, [party, st1, st2]), 210,
        ["Measures W2, HK14 and I1: Hakkar's Power stacks equal the priests not done, recounted by the priest-death SetData (`.debug instancedata 0 0`); no "
         "aspect with every priest done.",
         "The slots are set by .debug instancedata (a GM setup; the priests' kills are their own cards); the recount is sent by hand "
         "after a GM kill and .respawn (a respawn is not his create on the C++ world).",
         "Hakkar's own slot 9 is set back to 0 after each GM kill.",
         "UNSOURCED: what a slot-0 write does on the rows world; its respawn recount runs anyway. Read both worlds' i1 on the "
         "first run.",
         "The run needs 421 s: the card's timeout is 530 (est 210); a 350 s cap cut the last run."],
        trash_why=TRASH_WHY)


# ---------------------------------------------------------------- the Gurubashi piles
GURU_E = 15047  # NPC_GURUBASHI: never on the wire (unselectable / spawning), read by `.npc near 15` (pd:19 / 3091110)
PILES = [28673, 28741, 28737, 28679, 28686, 28681, 28675, 28688]  # the old a25e8 eight, of the 17 with gameobject_scripts


def use_go(guid, c=None):
    """A gameobject use as a player: the `use` form, where a click never reached the pile's OnUse (old a25e8 round 3)."""
    return A({"as_player": [{"use": {"object": guid}}]}, c)


def card_piles():
    # W2 has no unit of its own here (a gameobject is the subject): the read is Venoxis's, the old a25e8 world proof, before the
    # pile hop. (The spec's `solo_setup(..., None, None, ...)` cannot run: its AI read picks by name.)
    setup = solo_setup("Setup: a new instance at High Priest Venoxis, the world proof (W2), then the first pile 28673",
                       VX_G, VX, pre_out=pre_out_bots(["Two"]))
    setup.actions = list(setup.actions[:-1]) + [say(".go object %d" % PILES[0], "FALLBACK, setup: the first pile"), w(3)] + \
                    list(setup.actions[-1:])
    party = party_step(["Two"])
    # ---- Step 1: the join -- Two beside One at the first pile, out of the fight until the card's own summons
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, no trash near, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits there"), w(1)]
    c = [god_premise("Two"), near_premise("Two")]
    st1 = Step("Join", "Two joins at Pagle's Point, away from the piles' trash, and waits there; One is the lead", a, c, control=True)
    # ---- Step 2: PL1, PL2 -- four fresh piles with Two near (RANDOM step "Gurubashi")
    a = []
    for i, g in enumerate(PILES[:4]):
        a += [say(".gm on", "FALLBACK: GM for the hop and the summon"),
              say(".go object %d" % g, "FALLBACK: pile %d of the four" % (i + 1)),
              say(".summon Two", "FALLBACK, setup: Two beside the pile (within 60 yd, in sight)"),
              w(3),
              say(".gm off", "One is a player at the pile"),
              use_go(g, "One uses pile %d as a player: the `use` form (a click never reached its OnUse)" % g),
              w(2), mark("u%d" % i),
              say(".npc near 15", "FALLBACK, a GM read: the Gurubashi (the wire never sees him)"),
              w(1.5),
              lua("return 'u%d mc=' .. (UnitIsCharmed('player') and 'yes' or 'no') .. ' two=' .. trtcombat('Two') .. ' td=' .. tostring(trtdead('Two'))" % i,
                  "PL2: the charm on One and Two's combat state, after the pile's 2 s"),
              w(20)]
    a += [say(".gm on", "FALLBACK: GM for the logout"), say(".bot remove Two", "the bot logs out"), w(4)]
    c = [E("entry %d" % GURU_E, "chat", after="u0", within=100, mn=1,
           quote="PL1 (pd:17 / gameobject_scripts chance 66): a Gurubashi 15047 in four openings (2 in 3 each: 98.8 %), read by "
                 "`.npc near 15` after each use (the wire never sees him)"),
         E("mc=yes two=yes", "lua", after="u0", within=100, mn=1, when=["entry 15047"], when_log="chat",
           quote="PL2 (pd:23-46 / 3091111 -> 3091112, 3091113): with a player near, Will of Hakkar 24178 is on the user and the "
                 "Gurubashi is in combat with the other (Two); loosened by trash: `two=yes` is also true when trash pulls Two at a "
                 "pile, so a pile with no trash within 30 yd is the better read"),
         F("mc=yes two=no", "lua", after="u0", within=100,
           quote="PL2: never One charmed while Two is left out: the charm and the Gurubashi's attack go to the two of them"),
         F("td=true", "lua", after="u0", within=100, premise=True,
           quote="Two is alive at every use: a dead Two is the pile's alone branch (the other player must be alive, pd:29)")]
    st2 = Step("Gurubashi", "With Two beside him, One (GM off) uses up to four fresh piles, Two following: a Gurubashi comes at "
               "least once; then Will of Hakkar is on One and Two is in combat", a, c)
    # ---- Step 3: PL3, PL5 -- alone, one fresh pile five times, 22 s apart
    a = [say(".gm on", "FALLBACK, setup: GM for the hop; One is out of the previous step's fight"),
         say(".combatstop", "FALLBACK, setup: One leaves the combat the last pile's trash pulled him into"),
         w(5, "outlasts a fear spline: a server move that ends the hop's hold"),
         say(".go object %d" % PILES[4], "FALLBACK, setup: a fresh pile (UNSOURCED: a listed troll within 45 yd)"), w(3),
         mark("pnp"), say(".gobject near 5", "FALLBACK, a GM read: the pile within 5 yd of One before the first use"), w(2.5),
         say(".gm off", "One is a player alone at the pile")]
    for j in range(5):
        a += [mark("ua%d" % j), use_go(PILES[4], "One uses the pile as a player, use %d of five" % (j + 1)), w(2), mark("a%d" % j),
              say(".npc near 15", "FALLBACK, a GM read: the Gurubashi (the wire never sees him)"),
              w(1.5),
              lua("return 'a%d mc=' .. (UnitIsCharmed('player') and 'yes' or 'no')" % j, "PL3: the charm on One"),
              mark("pn%d" % j), say(".gobject near 5", "FALLBACK, a GM read: the pile within 5 yd of One at this use (the script's reach)"),
              w(2.5), w(15.5)]
    a += [say(".gm on", "FALLBACK: the card's end")]
    c = [E("Entry 180229", "chat", after="pnp", within=3, mn=1, premise=True,
           quote="PL5: the pile stands within 5 yd of One before the first use (`.gobject near 5` lists it); otherwise the step stops "
                 "and no use is judged"),
         E("entry %d" % GURU_E, "chat", after="a0", within=110, mn=1,
           quote="PL5 (pd:17 / chance 66): the pile gives one in five uses (99.6 %)")] + [
         E("Entry 180229", "chat", after="pn%d" % j, within=3, mn=1, premise=True,
           quote="PL5: the pile stands within 5 yd of One at use %d (`.gobject near 5` lists it; the script needs the user within 5 yd), "
                 "so a use with no Gurubashi is the roll and not the position" % (j + 1)) for j in range(5)] + [
         E("entry %d" % GURU_E, "chat", after="a0", within=110, mx=1,
           quote="PL5 (pd:95-99): at most one: Actif on success and the pile is spent; the rows carry the once-per-pile flag in "
                 "the package's deltas 20261208120000 and 20261209120000 (3091110, the priority-2 step), so a w1 red before they "
                 "are applied is the missing delta and not a card fault"),
         E("aura+ player 24178", "wire", after="ua0", within=110, mn=1, when=["entry 15047"], when_log="chat",
           quote="PL3 (pd:47-93 / 3091114 -> 3091115): alone, Will of Hakkar 24178 lands on One when the Gurubashi found a listed troll "
                 "within 45 yd; read on the wire (the aura breaks within 0.15 s of the landing, before a Lua read)")]
    st3 = Step("Alone, one pile again and again",
               "Two gone: One uses one fresh pile five times, 22 s apart: it gives at most one Gurubashi (a failed roll before it "
               "leaves the pile usable); with that Gurubashi a troll nearby is attacked and Will of Hakkar is on One", a, c)
    add("zg-piles", "_events",
        "Zul'Gurub: the Gurubashi piles -- a use within 5 yd rolls 2 in 3 for a rooted Gurubashi (20 s); with a player near, Will "
        "of Hakkar on the user and the Gurubashi on the other; alone, on a troll within 45 yd; one success per pile, a failed roll "
        "leaves it usable (PL1-PL3, PL5)",
        finish(setup, [party, st1, st2, st3]), 301,
        ["Measures W2, PL1-PL3, PL5: the 2-in-3 Gurubashi from a pile, Will of Hakkar on the user with Two near, the troll branch "
         "alone, one Gurubashi per pile.",
         "RANDOM step Gurubashi: the roll; four piles in step 2 and five uses in step 3 make a miss of every roll under 2 %.",
         "Reuse after a failed roll is judged in the runs whose first roll fails (mn=1 over five uses, with mx=1): a pile that "
         "locked on a failed roll gives no Gurubashi at all in those runs and the card goes red.",
         "PL4 needs a second client and is not judged.",
         "The run needs 541 s: the card's timeout is 650 (est 301); a 470 s cap cut the last run."],
        companion=["Two"], trash_why="the piles are the subject; no boss.")


# ---------------------------------------------------------------- layer 2: the rows delta 20261218120000
# NEW small cards that prove the zg-layer2 rows delta (package d6-wip/zg-layer2) on the setup of an existing green card, which stays
# byte-identical. They run on the rows world (w1) after the delta is applied; the world-neutral ones also run on w2 (the C++ is the reference).
# C++ citations are at core-1181-ro, modules/mod-zulgurub/src.
L2_RELEASE = chr(92).join(["dist", "trt-0.2.1-ae8eacd72-b4fe2e2d05"])
L2_BOTH_TXT = ("LAYER 2, BOTH WORLDS: the card proves one item group of the rows delta 20261218120000 (package d6-wip/zg-layer2) against the C++ "
               "of mod-zulgurub; it reads only the wire, the chat and Lua, so it is world-neutral. It runs on w1 (the rows package, the module not "
               "loaded) after the delta is applied and on w2 (C++, the module loaded): the claim is observable behaviour and the C++ line is the "
               "reference. The Setup records the world: W2 (`.npc aiinfo` at the card's unit says the module's class on w2 and "
               "CreatureEventAI where the rows run). Quote keys: the SHEET section L2 row ids.")
L2_WORLD_TXT = ("LAYER 2, ROWS WORLD ONLY: the card proves one item group of the rows delta 20261218120000 (package d6-wip/zg-layer2) "
                "against the C++ of mod-zulgurub; it runs on w1 (the rows package, the module not loaded) after the delta is applied, and w2 "
                "is not run (the header's first line says why). The Setup records the world: W2 (`.npc aiinfo` at the card's unit says CreatureEventAI where the rows run). "
                "Quote keys: the SHEET section L2 row ids.")
I13_LUA = ("if not trtIF then trtIF = CreateFrame('Frame') trtIF:RegisterEvent('CHAT_MSG_SYSTEM') trtIF:SetScript('OnEvent', function() "
           "local _, _, n = string.find(tostring(arg1), 'Instance data 13 = (%d+)') if n then trtI13 = tonumber(n) end end) end "
           "trtI13 = nil return 'i13 watch'")
PROWLER = "Zulian Prowler"


def arlokk_front():
    """The Setup, Party, Join, Gong and Pull steps of zg-arlokk-vanish as that card builds them: a fresh instance at the gong, Two in the
    party and beside One, the gong used as a player, the pull (Arlokk's attack start is the windows' anchor)."""
    setup = setup_step("Setup: a new instance at the Gong of Bethekk",
                       start_acts() + to_outside(pre_out_bots(["Two"])) +
                       [say(".go object %d" % GONG_G, "FALLBACK, setup: into a fresh instance at the gong (guid %d)" % GONG_G), w(8)], [])
    setup.checks = [F("seen %d hp" % AR_E, "wire", after="s0", before="su", premise=True,
                      quote="no Arlokk before the gong: she has no creature row and exists only once the gong calls her")] + setup.checks
    party = party_step(["Two"])
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Arlokk's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the gong"), w(0.5),
          say(".go object %d" % GONG_G, "FALLBACK: One and Two beside the Gong of Bethekk"), w(4),
          say(".summon Two", "FALLBACK: Two beside One at the gong"), w(1.5),
          say(".bot stay Two", "the player's own bot command: Two stands by the gong"), w(1),
          mark("tn"), lua(NEAR % ("Two", "Two"), "Two beside One at the gong")]
    c = [god_premise("Two"), near_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight at Pagle's Point before the gong; otherwise the card's control is not clean"),
         E("party=Two near=yes", "lua", after="tn", within=4, mn=1, premise=True,
           quote="Two stands by the gong with One: Two tanks the pull")]
    st_join = Step("Join", "Two joins at Pagle's Point and is summoned beside One at the Gong of Bethekk", a, c, control=True)
    a = [mark("g0"), A({"as_player": [{"click": {"object": GONG_G}}]}, "One uses the gong as a player (a25e2's green form)"), w(2),
         wait_for("wire", "seen %d hp" % AR_E, 25, after="g0", mk="ar", c="she arrives in sight of the gong")]
    a += ai_read(AR)
    c = [E("seen %d hp" % AR_E, "wire", after="g0", within=20, mn=1, premise=True,
           quote="the gong calls her (zulgurub_gong.cpp GOHello -> event 9066 / 9066 step 1 + the base summon), about 10 s after the click; "
                 "otherwise the card cannot judge")] + ai_checks(AR)
    st_gong = Step("Gong", "One uses the Gong of Bethekk as a player: Arlokk arrives about 10 s later", a, c, control=True)
    tl = TL("trtA", "p", anchor=(att(AR_E), "wire", "pw"))
    a = [pick(AR), w(0.5),
         walk_to(-11548.0, -1627.7, "One walks to 7 yd west of her landing spot (-11540.7, -1627.7), inside her aggro reach"), w(0.5),
         mark("pw"), say(".gm off", "One is a player beside her"), w(1), say(".gm visible on"), w(0.5),
         wait_for("wire", att(AR_E), 30, after="pw", mk="a", c="she takes the player: the pull's attack start"),
         stamp("trtA"), pick(AR), w(0.5), FACE, MELEE_ON,
         say(".bot attack Two", "the player's own bot command: Two tanks her"), w(1)]
    tl.do(5, [])
    a += tl.acts()
    st_pull = Step("Pull", "One shows himself: Arlokk attacks; Two is sent in", a, [prem_att(AR_E)], control=True)
    return [setup, party, st_join, st_gong, st_pull]


def card_arlokk_return():
    front = arlokk_front()
    PAN = "spell %d by %d hit on %d" % (AR_PANTHER, AR_E, AR_E)
    # ---- LA2: the return from the vanish, 35-50 s after it (rows event 1451543: 35000-50000 ms, counted while vanished). World-neutral:
    # the vanish is read by the poll on the wire side (a failed select is 'not in sight'), no trace line and no slot is read.
    a = rehold(AR)
    a += [vis_poll(AR, False, "v0", every=1, mx=50, c="the poll for the vanish at 35 s (a failed select is 'not in sight')"),
          lua("return 'ar2 poll vanished ' .. GetTime()", "the line the poll's success is read from"), stamp("trtV"), mark("vs"),
          wait_for("wire", PAN, 60, after="vs", mk="pan", c="her return as a panther: Panther Form 24190 on herself"),
          lua("return 'ar2 gap=' .. string.format('%.1f', GetTime() - trtV) .. ' s'",
              "the observed vanish-to-return gap, for a tally over runs (one run cannot show the distribution)"), w(1)]
    c = [E("ar2 poll vanished", "lua", after="v0", within=52, mn=1, premise=True,
           quote="she vanished after the pull (not selectable: the 35 s vanish, ar:306-319 / 1451536); otherwise the return cannot be timed"),
         F(PAN, "wire", anchor="ar2 poll vanished", anchor_log="lua", after="v0", plus=0, within=33.5,
           quote="LA2 (boss_arlokk.cpp:306-319 `Visible_Timer = urand(35000, 50000)`): no return before 33.5 s after the poll's success line "
                 "(35 s less the poll's lag: the poll lags the vanish by at most 1 s, so the vanish is at most 1 s before the line; 0.5 s clock slack)"),
         E(PAN, "wire", anchor="ar2 poll vanished", anchor_log="lua", after="v0", plus=33.5, within=17.5, mn=1, mx=1,
           quote="LA2 (boss_arlokk.cpp:306-319 / rows event 1451543 35000-50000): Panther Form 24190 comes 35-50 s after the vanish, i.e. "
                 "33.5-51 s after the poll's success line (the poll lags the vanish by at most 1 s). The bound is the whole claim of one run: "
                 "the old rows' fixed points 35, 40, 45, 50 s lie inside it too, so uniform against stepped is not provable in one run (the "
                 "gap is printed as `ar2 gap=`)"),
         E("eai by %d on 0 1451543 0 fire 1451543 1" % AR_E, "trace", after="v0", within=70, mn=1, mx=1,
           num_after={"min": 35000, "max": 50000, "not_multiple_of": 1000}, when=["eai by %d on 0 1451543 0 fire" % AR_E], when_log="trace",
           branch="la2d:rows",
           quote="LA2d (rows event 1451543 35000-50000): the re-armed time of the return event is a number inside 35-50 s and not a multiple of 1000 ms "
                 "(the old rows' fixed points were 35000, 40000, 45000, 50000 ms: stepped values are red); read from the event's own trace line, "
                 "so one run proves a uniform draw (a stepped one would have to hit a multiple of 1000 by chance: 1 in 1000). The C++ world writes no "
                 "event line: its draw is `urand(35000, 50000)` in the module (boss_arlokk.cpp:306-319), read by the bound clause above"),
         E(PAN, "wire", anchor="ar2 poll vanished", anchor_log="lua", after="v0", plus=33.5, within=17.5, mn=1, mx=1,
           unless=["eai by %d on 0 1451543 0 fire" % AR_E], when_log="trace", branch="la2d:cpp",
           quote="LA2, the C++ world (no rows event line to read: `unless` the rows' 1451543 line is in the trace): the same bound as above, the return 33.5-51 s after "
                 "the poll's success line, so that the step is judged on this world too (the rows-only LA2d clause is n/a here and a step whose only guarded clause is n/a is nelze)"),
         E("ar2 gap=", "lua", after="vs", within=62, mn=1, premise=True,
           quote="the gap is printed for the tally: an observation, not a pass claim")]
    st_return = Step("Vanish and return",
                     "35 s into the fight Arlokk vanishes (not selectable); 35-50 s later she is back as a panther (Panther Form 24190)", a, c)
    a = [say(".bot remove Two", "the end: Two logs out"), say(".gm on", "FALLBACK: GM again"), w(2)]
    st_end = Step("End", "Two leaves", a, [], control=True)
    add("zg-arlokk-return", "Arlokk",
        "Zul'Gurub: High Priestess Arlokk, layer 2 -- the return from the vanish comes 35-50 s after it (LA2)",
        finish(front[0], front[1:] + [st_return, st_end]), 200,
        ["Proves LA2 of the rows delta 20261218120000 (layer 2, both worlds): LA2 = A2, the return from the vanish is the new event "
         "1451543 (35000-50000 ms, counted in the vanished phase only), C++ boss_arlokk.cpp:306-319 (`Visible_Timer = urand(35000, "
         "50000)`).",
         "Built on zg-arlokk-vanish's setup (gong, Two tanks, pull); the vanish poll starts right after the pull. The windows count from the "
         "poll's success line, not from a trace line: the poll lags the vanish by at most 1 s, so no return before 33.5 s and one return "
         "within 33.5-51 s of that line.",
         "GAP LA2: one run measures only that the return lies in the 35-50 s bound; that it is uniform and not the old four steps 35, 40, "
         "45, 50 s is a distribution over many runs, printed here as `ar2 gap=` and not judged.",
         "ALONE: no."],
        companion=["Two"], both=True, release=L2_RELEASE, trash_why=TRASH_WHY)


def card_arlokk_prowlers():
    front = arlokk_front()
    # ---- LA3: the cap on summoned prowlers (30, boss_arlokk.cpp:53/:291) frees a place when one dies (:397-401 / rows event 1510135).
    # Observable on both worlds: pairs come every 5 s until 30 have come; then nothing more; one prowler dies; a new pair comes.
    a = [mark("pn0"), w(70), mark("pq0"), lua("return 'la3 quiet start'", "the quiet window opens: thirty prowlers have come"), w(6), mark("pk0"), CLEAR,
         gm_kill(PROWLER, c="FALLBACK: one Zulian Prowler killed by one GM hit (one tick selects, the next hits): the raid's damage"),
         w(8)]
    c = [E("seen %d hp" % PROWLER_E, "wire", after="pn0", before="pq0", mn=18, premise=True,
           quote="the stream came: at least eighteen prowlers more after this step began (the first twelve or so came during the Pull step, a pair every 5 s, thirty in all about 80 s after the pull); otherwise the cap is not read"),
         F("seen %d hp" % PROWLER_E, "wire", anchor="la3 quiet start", anchor_log="lua", within=6,
           quote="LA3 (boss_arlokk.cpp:53, :291 `m_uiSummonCount <= MAX_PANTHER_COUNT - 1`): at the cap no new prowler comes"),
         E("hp- %d 0/" % PROWLER_E, "wire", after="pk0", within=5, mn=1, premise=True,
           quote="a prowler died of the one hit; otherwise the refill is not read"),
         E("seen %d hp" % PROWLER_E, "wire", after="pk0", within=8, mn=1,
           quote="LA3 (boss_arlokk.cpp:397-401 `m_uiSummonCount--` / rows event 1510135): a prowler's death frees a place and a new "
                 "pair comes within one summon timer (without the delta the count stays at the cap and none comes)")]
    st_pair = Step("Prowler cap", "Thirty prowlers have come and no more; one is killed; a new pair comes", a, c)
    a = [say(".bot remove Two", "the end: Two logs out"),
         say(ZG_STREET, "FALLBACK: out of the instance first, so no prowler has a GM for its pick (the rows log an error for an unattackable pick)"), w(6),
         say(".gm on", "FALLBACK: GM again"), w(2)]
    st_end = Step("End", "Two leaves", a, [], control=True)
    add("zg-arlokk-prowlers", "Arlokk",
        "Zul'Gurub: High Priestess Arlokk, layer 2 -- a prowler's death frees a place under the cap (LA3)",
        finish(front[0], front[1:] + [st_pair, st_end]), 300,
        ["Proves LA3 of the rows delta 20261218120000 (layer 2), on both worlds: a prowler's death frees a place under the cap of thirty "
         "summoned prowlers (C++ boss_arlokk.cpp:53, :291, :397-401; rows event 1510135).",
         "Built on zg-arlokk-vanish's setup (gong, Two tanks, pull). A pair of prowlers comes every 5 s from the pull until thirty have come (about 80 s after the pull); "
         "for 6 s no more come; one prowler is killed; a new pair comes within 8 s. What is judged is what the wire shows, not the counter.",
         "GAP LA3: the C++ rule that only a prowler that found a target is counted (:177-194) is not mirrored by the delta (its residual) "
         "and is not read.",
         "ALONE: no."],
        companion=["Two"], both=True, triage="the refill clause (a new pair after a death)",
        release=L2_RELEASE, trash_why=TRASH_WHY)


def card_jeklik_cavebats():
    setup = solo_setup("Setup: a new instance at High Priestess Jeklik, the world proof (W2)", JK_G, JK,
                       extra_chk=[entry_check(JK_E, after="ub")])
    tl = TL("trtA", "c", anchor=(att(JK_E), "wire", "pw"))
    # summoned bats carry a dynamic guid (counter 0x7a1xxx); the world's own cave bats (0x00bf..) wander into sight and are not hers
    BATS = "auras: none [0xf130002c687a1"   # = seen <11368>, a summoned one (BAT_E is 0x2c68)
    a = pull_boss(JK_E, JK, JK_G)
    # her health to under 30 % at 46 s (the first batch of bats is out by 42 s); the 65 s timer (due at about 105 s) stands while she is at
    # or below half; the heal at 108 s puts her over half again and the timer runs on
    tl.do(46, push_to(JK, 30, mk="p30", dmg=JK_PUSH, pre="pp"))
    tl.do(108, [pick(JK), mark("hl"),
                say(".modify hp 500000", "FALLBACK: her health to 500000 and her maximum with it (`.modify hp` sets both): over half again"),
                w(1.5),
                lua("local p = trtpct('%s') return 'j2 healed=' .. (p >= 50 and 'yes' or 'no')" % esc(JK), "her health percent after the heal")])
    tl.do(185, [])
    c = [prem_att(JK_E),
         W(tl, JK_BATS, 38, 46, "LJ2 (boss_jeklik.cpp:167-171 / rows event 1451715 40000): the emote at 40 s, her health above 50 %, once",
           log="chat", mn=1, mx=1),
         W(tl, BATS, 38, 47, "LJ2 (boss_jeklik.cpp:167-185 / rows event 1451715): the six Bloodseeker Bats of the first batch at 40 s, her "
                             "health above 50 %", mn=6, mx=6),
         FW(tl, BATS, 0, 37.5, "LJ2: no cave bats before the first timer"),
         E("aura- %d %d" % (JK_E, JK_BATFORM), "wire", after="pp", within=60, mn=1, premise=True,
           quote="the push took her under 50 % (Bat Form goes at the phase change, JK10); otherwise 'none below half' cannot be judged"),
         FW(tl, BATS, 49, 107,
            "LJ2 (boss_jeklik.cpp:167 `GetHealthPercent() > 50.0f` / rows condition 309772 + flags 0x4000): no cave bats while her health is "
            "at or below half, in the window where the unfrozen 65 s timer (due at about 105 s) would have fired"),
         E("j2 healed=yes", "lua", after="hl", within=6, mn=1, premise=True,
           quote="her health is over half again after `.modify hp 500000`; otherwise the resume cannot be judged"),
         E(JK_BATS, "chat", after="hl", within=76, mn=1, mx=1,
           quote="LJ2 (boss_jeklik.cpp:167-171 / rows event 1451715 with the health condition, not the phase): the emote of the next batch "
                 "once her health is over half again (the old rows' phase mask never ran it again)"),
         E(BATS, "wire", after="hl", within=76, mn=6, mx=6,
           quote="LJ2 (boss_jeklik.cpp:167-185): the six bats come again when her health is over half again: the timer ran on from where it "
                 "stood, so about 57 s after the heal")]
    a += tl.acts()
    st = Step("Bats by health",
              "One pulls Jeklik: at 40 s she calls the six bats (her health above 50 %); One pushes her under 30 %: no bats in the window where "
              "the 65 s timer would have fired; her health is put over half again: the next batch comes", a, c)
    add("zg-jeklik-cavebats", "Jeklik",
        "Zul'Gurub: High Priestess Jeklik, layer 2 -- the cave bats are gated by her health above 50 %, not by the phase (LJ2)",
        finish(setup, [st]), 270,
        ["Proves LJ2 of the rows delta 20261218120000 (layer 2, both worlds): LJ2 = J2, the cave bats' event 1451715 runs on the condition "
         "'her health is above 50 %' (new condition 309772, event flags 0x4000 = its timer stands while the condition is false) and no longer "
         "by phase mask 2; C++ boss_jeklik.cpp:167-185 (`if (GetHealthPercent() > 50.0f) { if (SpawnBats_Timer < lastDiff) ... else "
         "SpawnBats_Timer -= lastDiff; }`).",
         "Built on zg-jeklik-priest's setup (One alone, pull and push to 30 %). Above half the first batch at 40 s; the push at 46 s; no bats "
         "to 107 s (the unfrozen timer would fire at about 105 s); her health is then put over half by `.modify hp 500000` and the next "
         "batch is expected within 76 s.",
         "NOTE: her own Great Heal lifts her over half again on its own (run w1-20261203-123008: 59 % at 12:33:02, 50 s before the batch at 12:33:52): "
         "the timer resumes then, not at the GM heal; the no-batch window to 107 s is what proves the freeze (a counting timer is due at about 105 s).",
         "ALONE: no."],
        companion=[], both=True, triage='the clause "no cave bats while her health is at or below half" (the health condition 309772 with flags 0x4000, the unfrozen 65 s timer) or the "next batch after the heal" clause', release=L2_RELEASE, trash_why=TRASH_WHY)


def card_renataki_enrage():
    setup = setup_step(
        "Outside the instance: the active Edge of Madness events are noted, all four are stopped, then 31 (Renataki) is started; a new instance",
        start_acts() + [lua(EVENT_LUA)] + to_outside(
            (),
            street_why="FALLBACK, setup: out of any instance, the old ZG cards' exit hop. # floor-ok: a25's exit spot (-11885 -1236 115) "
                       "is a high ledge over the vmap column (floor 85.14): the hop only leaves the instance and the 29.86 yd drop is "
                       "not walked or read") + [
            mark("ev0"), say(".event list", "FALLBACK, a GM read: the active events"), w(2), lua("return trtevsave()"),
        ] + [
            say(".event stop %d" % n, "FALLBACK, setup: the Edge of Madness off (the world's clock)") for n in (29, 30, 31, 32)
        ] + [w(1),
             mark("ev1"), say(".event list", "FALLBACK, a GM read: the reply names only the active events"), w(2),
             lua("return 'ev none=' .. trtevnone()"),
             say(".event enable %d" % RN_EVENT, "FALLBACK, setup: the lab world's event 31 can be disabled in its data (`Event 31 is disabled!`)"), w(1),
             say(".event start %d" % RN_EVENT,
                 "FALLBACK, setup: Renataki's event, before the instance is made (the instance's create reads it)"), w(2),
             mark("ev2"), say(".event list", "FALLBACK, a GM read: event 31 active"), w(2),
             say(".go creature %d" % VENOX_G, "FALLBACK, setup: into a fresh instance"), w(8)],
        [E("ev saved=", "lua", after="ev0", within=4, mn=1, premise=True,
           quote="the four events' state is noted before the card starts (`.event list` + `trtevsave`); otherwise the restore at the "
                 "end cannot be judged"),
         E("ev none=yes", "lua", after="ev1", within=4, mn=1, premise=True, quote="no madness event active"),
         F("is disabled!", "chat", after="ev1", before="ev2", premise=True,
           quote="event 31 is enabled in the world's data (the start does not answer `Event 31 is disabled!`)"),
         E("Hgameevent:%d|h" % RN_EVENT, "chat", after="ev2", within=4, mn=1, premise=True,
           quote="event 31 is active after the start (`.event list` names it); otherwise Renataki cannot stand at the brazier")])
    a = [say(".go object %d" % RN_BRAZIER_G, "FALLBACK: One beside the Brazier of Madness"), w(3), SELF,
         say(".additem %d" % RN_ITEM, "FALLBACK, setup: the brazier's offering, into One's own bags"), w(1),
         lua(LUA_LOOT, "the card's item helpers (trtcount)"),
         mark("m0"), lua("return 'mojo=' .. trtcount(%d)" % RN_ITEM, "the item is in One's bags"),
         mark("b0"),
         click_go(RN_BRAZIER_G, "One right-clicks the Brazier of Madness with the Mojo in the bags: the key lock uses the item at it "
                                "(Extinguish 24264)"),
         wait_for("wire", "seen %d hp" % RN_E, 30, after="b0", mk="rn", c="he stands up: the summon"), w(20)]
    a += ai_read(RN)
    c = [E("mojo=1", "lua", after="m0", within=3, mn=1, premise=True,
           quote="the brazier's offering is in One's bags (not in a selected player's)"),
         E("start 24264 by player", "wire", after="b0", within=5, mn=1, premise=True,
           quote="the player cast Extinguish on the brazier; otherwise the summon cannot be judged"),
         E("seen %d hp" % RN_E, "wire", after="b0", within=30, mn=1, premise=True,
           quote="the brazier's use summons Renataki, 18-20 s later (old a25e3); otherwise the Enrage cannot be judged")] + ai_checks(RN)
    st_brazier = Step("Brazier", "One loads the brazier with the item and uses it: Renataki stands up about 20 s later", a, c)
    ENR = "aura+ %d %d" % (RN_E, RN_ENRAGE)
    a = [say(".go xyz -11899.5 -1904.0 65.4 309", "FALLBACK, setup: One (GM, unseen) beside Renataki's summon spot "
                                                 "(gameobject_scripts 21609: -11901.3 -1906.5 65.36)"), w(1)]
    a += pull_boss(RN_E, RN, None)
    a += [w(2)] + push_to(RN, 28, mk="e28", dmg=20000, pre="e0")
    a += [pick(RN), w(1), mark("u0"), say(".unaura %d" % RN_ENRAGE, "FALLBACK, a GM line on her selection: the Enrage aura is taken off her"),
          w(6)]
    c = [prem_att(RN_E, "pw", 30),
         F(ENR, "wire", after="pw", before="e0",
           quote="LR1 (boss_renataki.cpp:90-91 `GetHealthPercent() < 30`): no Enrage above 30 % (through the pull, before the push)"),
         E(ENR, "wire", after="e0", before="u0", mn=1, mx=1,
           quote="LR1 (boss_renataki.cpp:90-91 `DoCastSpellIfCan(m_creature, SPELL_ENRAGE, CF_AURA_NOT_PRESENT)` / rows event 1508432 HP 29): "
                 "Enrage 8269 once below 30 % (the push ends under 28 %, past the rows' 29, D1)"),
         E("aura- %d %d" % (RN_E, RN_ENRAGE), "wire", after="u0", within=6, mn=1, premise=True,
           quote="the Enrage is off her (the GM line took it); otherwise the recast cannot be judged"),
         E(ENR, "wire", after="u0", within=7, mn=1,
           quote="LR1 (boss_renataki.cpp:90-91 / rows event 1508432 repeat 500 ms, mask 0, flags 1): with the aura gone and her health still "
                 "under 30 % the Enrage is cast again on the next update (the old rows cast it once, in phase 0 only)")]
    st_fight = Step("Enrage and recast",
                    "One pulls Renataki and pushes her under 28 %: Enrage once; the aura is taken off her: she casts it again within seconds",
                    a, c)
    a = [mark("d0"), kill_to_death(RN, mk="dd"), w(3)]
    c = [E("hp- %d 0/" % RN_E, "wire", after="d0", within=45, mn=1, premise=True,
           quote="he died (the raid's damage, `.damage`); the card's last read")]
    st_death = Step("Death", "The raid kills him", a, c)
    a = [say(".event stop %d" % RN_EVENT, "FALLBACK, setup: event 31 off before the restore"), w(1), mark("r0"),
         lua("return trtevrestore()", "the saved events put back"), w(3),
         say(".event list", "FALLBACK, a GM read: the restored list"), w(2)]
    c = [E("ev restored=", "lua", after="r0", within=5, mn=1, premise=True,
           quote="the four events are put back to the state noted at the start; otherwise the card leaves the world's clock changed")]
    st_restore = Step("Restore", "The world's Edge of Madness events are put back as they were", a, c, control=True)
    add("zg-renataki-enrage", "EdgeOfMadness",
        "Zul'Gurub: Renataki, layer 2 -- Enrage once below 30 % and cast again when the aura is gone, in every phase (LR1)",
        finish(setup, [st_brazier, st_fight, st_death, st_restore]), 220,
        ["Proves LR1 of the rows delta 20261218120000 (layer 2, both worlds): LR1 = R1, Renataki's Enrage event 1508432 loses its phase mask "
         "and checks every 500 ms (flags 1, repeat 500) like the C++ per-update test, boss_renataki.cpp:90-91 "
         "(`if (m_creature->GetHealthPercent() < 30) DoCastSpellIfCan(m_creature, SPELL_ENRAGE, CF_AURA_NOT_PRESENT);`, before the "
         "`if (Invisible)` block at :93).",
         "Built on zg-renataki's setup (event 31, the brazier, the pull) with One alone. Claims: no Enrage above 30 %; one Enrage after the "
         "push under 28 %; with the aura taken off by `.unaura 8269` it is cast again within 7 s (the repeat the old rows lacked).",
         "GAP: the other half of R1 (Enrage while she is vanished) has no observable: she is unselectable and out of sight then, so neither "
         "the push nor the aura line is readable; the recast claim is the readable consequence of the repeat. The old rows' D1 (HP 29 vs "
         "the C++ 30) is not touched by the delta.",
         "ALONE on the world: the game event clock (events 29-32) is world state; the card stops and starts events 29-32 and restores "
         "them at the end. Not with zg-edge-of-madness or zg-renataki."],
        companion=[], both=True, triage='the recast clause (rows event 1508432: no phase mask, repeat 500 ms)', release=L2_RELEASE, trash_why=TRASH_WHY)


def _hakkar_castfreeze(held=False):
    setup = solo_setup("Setup: a new instance at Hakkar 49678, slots 1 and 2 set done", HK_G, HK,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(HK_E, after="ub")])
    party = party_step(["Two"])
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Hakkar's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two waits at Pagle's Point"), w(1),
          mark("tc"), lua("return 'two combat=' .. trtcombat('Two')", "Two is out of any fight before the pull"), w(0.5)]
    a += hop_to(HK_G, "One (GM) back at Hakkar", wait=4)
    a += [say(".debug instancedata 1 3", "FALLBACK, setup: Arlokk's slot done (a GM setup; the priests' kills are their own cards)"),
          say(".debug instancedata 2 3", "FALLBACK, setup: Jeklik's slot done"), w(1)]
    acts1, r1 = slot_read(1, "q1", 3, "slot 1 (Arlokk) is done", premise=True)
    acts2, r2 = slot_read(2, "q2", 3, "slot 2 (Jeklik) is done", premise=True)
    a += acts1 + acts2
    c = [god_premise("Two"),
         E("two combat=no", "lua", after="tc", within=3, mn=1, premise=True,
           quote="Two stands out of any fight before the pull; otherwise the pull's anchor cannot be judged"),
         r1, r2]
    st1 = Step("Join", "Two joins at Pagle's Point; slots 1 and 2 are set done; One (GM) is back beside Hakkar", a, c, control=True)
    tl = TL("trtA", "b", anchor=(att(HK_E), "wire", "pw"))
    a = [mark("pw"), say(".summon Two", "FALLBACK: Two beside One at Hakkar"), w(1.5), say(".bot follow Two"),
         say(".bot attack Two", "the player's own bot command: Two pulls Hakkar"),
         wait_for("wire", att(HK_E), 15, after="pw", c="Hakkar takes Two: the pull's attack start is the windows' anchor"),
         stamp("trtA")]
    tl.do(1, [say(".gm off", "One is a player beside Hakkar"), pick(HK), MELEE_ON])
    if held:
        tl.do(10, [say(".debug instancedata 2 0", "FALLBACK, a GM setup: Jeklik's slot not done again, mid-fight")])
        tl.do(20, [say(".debug instancedata 2 3", "FALLBACK, a GM setup: Jeklik's slot done again, mid-fight")])
    tl.do(32, [])
    c = [W(tl, starts(HK_VENOXIS, HK_E), 6, 10,
           "LH2 regression (`hk:242-252` / 1483440 with the AND condition 10309654): Aspect of Venoxis 24688 at 7 s (its priest lives, the "
           "cast gate is open)", mn=1, mx=1),
         W(tl, lo=14, hi=20, quote="LH2 regression (1483440): Aspect of Venoxis again, the cadence goes on", mn=1, **cast(HK_VENOXIS, HK_E)),
         W(tl, starts(HK_THEKAL, HK_E), 7, 11,
           "LH2 regression (`hk:266-276` / 1483442 with 10309656): Aspect of Thekal 24689 at 8 s", mn=1, mx=1),
         W(tl, lo=22, hi=29, quote="LH2 regression (1483442): Aspect of Thekal again", mn=1, **cast(HK_THEKAL, HK_E)),
         W(tl, starts(HK_MARLI, HK_E), 11, 15,
           "LH2 regression (`hk:254-264` / 1483441 with 10309655): Aspect of Mar'li 24686 at 12 s", mn=1, mx=1),
         W(tl, lo=21, hi=28, quote="LH2 regression (1483441): Aspect of Mar'li again", mn=1, **cast(HK_MARLI, HK_E)),
         W(tl, starts(HK_BLOOD, HK_E), 14, 18,
           "LH2 regression (`hk:188-199` / 1483437 with the cast gate 5500918): Corrupted Blood 24328 at 15 s", mn=1, mx=1),
         FW(tl, starts(HK_JEKLIK, HK_E), 0, 31,
            "LH2 (`hk:231`, the AND condition 10309653 on 1483439): no Aspect of Jeklik 24687 with slot 2 done: the slot half of the AND "
            "condition holds (its first timer is 4 s)"),
         FW(tl, starts(HK_ARLOKK, HK_E), 0, 31,
            "LH2 (`hk:279`, the AND condition 10309657 on 1483443): no Aspect of Arlokk 24690 with slot 1 done: the slot half of the AND "
            "condition holds (its first timer is 18 s)")]
    if held:
        RW = dict(when=["eai by %d" % HK_E], when_log="trace")
        c = [W(tl, starts(HK_JEKLIK, HK_E), 12, 18,
               "LH2 (`hk:231-241`, the AND condition 10309653 on 1483439): Jeklik's slot not done again at 10 s: her Aspect 24687 comes "
               "once the frozen 4 s timer has run out (both worlds: the C++ block is skipped while the slot is done, the timer stands)", mn=1, mx=1),
             FW(tl, starts(HK_JEKLIK, HK_E), 0, 11,
                "LH2 (`hk:231`): no Aspect of Jeklik while her slot is done (to the 10 s release)"),
             FW(tl, starts(HK_JEKLIK, HK_E), 21, 31,
                "LH2 (`hk:231`): no Aspect of Jeklik after her slot is done again at 20 s (its next timer 10-14 s runs only while the slot is open)"),
             W(tl, "%d 0 held" % HK_EV_JEKLIK, 0, 5, "LH2: the Aspect-of-Jeklik timer is traced as held while her slot is done "
               "(a rows event with a false condition; the C++ writes no such line, so the clause is a rows one)", log="trace", mn=1, **RW),
             W(tl, "%d 0 released" % HK_EV_JEKLIK, 9, 13, "LH2: the timer is traced as released when the slot opens at 10 s (the window opens 1 s early: the toggle is a chat command)",
               log="trace", mn=1, mx=1, **RW),
             W(tl, "%d 0 held" % HK_EV_JEKLIK, 19, 23, "LH2: held again when the slot is done again at 20 s (the window opens 1 s early: the toggle is a chat command)", log="trace", mn=1, **RW),
             W(tl, "%d 0 held" % HK_EV_ARLOKK, 0, 5, "LH2: the Aspect-of-Arlokk timer (slot 1 done the whole fight) is traced as held",
               log="trace", mn=1, **RW),
             FW(tl, "%d 0 released" % HK_EV_ARLOKK, 0, 31, "LH2: it is never released: slot 1 stays done", log="trace", **RW),
             E(att(HK_E), "wire", after="pw", within=30, mn=1, unless=["eai by %d" % HK_E], when_log="trace", branch="lh2:no-eai-lines",
               quote="w2 (the C++ writes no `eai` line): the held and released words are rows-only; the same hold is read by the wire clauses above "
                     "(no Aspect of Jeklik while her slot is done, one after the thaw)")]
    a += tl.acts()
    st2 = Step("Pull", "Two pulls Hakkar, One joins: with slots 1 and 2 done the aspects of Venoxis, Thekal and Mar'li come on their timers "
                       "(and again), Corrupted Blood at 15 s; no aspect of Jeklik or Arlokk", a, c)
    a = [say(".bot remove Two", "the end: Two logs out"), say(".gm on", "FALLBACK: GM again"), w(2)]
    st_end = Step("End", "Two leaves", a, [], control=True)
    if held:
        add("zg-hakkar-eai-held", "Hakkar", "Zul'Gurub: Hakkar, layer 2 -- the aspect timers of the done priests are held and released with their slot (LH2, the trace)",
            finish(setup, [party, st1, st2, st_end]), 200,
            ["Proves LH2 on both worlds: Jeklik's slot toggled mid-fight (done at the start, not done at 10 s, done again at 20 s) freezes and thaws the Aspect of Jeklik: none while done, one 4 s after the thaw, none after the second freeze (C++ boss_hakkar.cpp:231-241 skips the block, rows hold the timer by the AND condition 10309653). On the rows world the trace adds `eai by 14834 ... 1483439 0 held` / `released` (core 885f36c9f) and the Aspect-of-Arlokk timer (slot 1 done all fight) is held and never released.",
             "The cast-in-progress half of LH2 (Hakkar casting) has no honest observable: his casts last a few tenths of a second; the slot toggle is the observable of the same hold. ALONE: no."],
            companion=["Two"], both=True, triage="the aspect of Jeklik and the eai held/released lines", release=L2_RELEASE, trash_why=TRASH_WHY)
        return
    add("zg-hakkar-castfreeze", "Hakkar",
        "Zul'Gurub: Hakkar, layer 2 -- the cast-gated timers and the AND conditions of the aspects still pass and block as they did "
        "(LH2, regression; the freeze itself is a named gap)",
        finish(setup, [party, st1, st2, st_end]), 200,
        ["Proves LH2 of the rows delta 20261218120000 (layer 2, both worlds): LH2 = H2, Hakkar's timers are held while he casts "
         "(C++ boss_hakkar.cpp:176-177 `if (m_creature->IsNonMeleeSpellCasted(false)) return;`): events 1483435-1483438 get the condition "
         "5500918 (not casting) and flags 0x4000, the aspect events 1483439-1483443 get the AND condition of their old slot condition and "
         "5500918 (new ids 10309653-10309657).",
         "Built on zg-hakkar's pull with the slot setup of zg-hakkar-aspects (`.debug instancedata`): slots 1 and 2 done, the other three "
         "priests alive. Claims, a regression of the new AND conditions: the aspects of the living priests (Venoxis, Thekal, Mar'li) still "
         "come on their timers and again, Corrupted Blood comes on its timer, and the done priests' aspects (Jeklik 1483439 = 10309653, "
         "Arlokk 1483443 = 10309657) never come: the slot half of the AND condition holds.",
         "GAP LH2, the freeze itself: every cast of Hakkar's timers has cast time 0 in spell_template (castingTimeIndex 1), and only "
         "Corrupted Blood (speed 30) and the Venoxis aspect (speed 40) have a travel time of a fraction of a second; his "
         "`IsNonMeleeSpellCasted` window is a few tenths of a second, the wire and the judge resolve whole seconds, and no timer can be "
         "placed inside it. So 'no timer starts inside his cast' has no honest observable: the card does not claim it; it is closed by "
         "reading (condition 5500918 is the C++ condition; the SQL shape is proven in the package).",
         "Not read: Blood Siphon (1483436), Cause Insanity (1483435) and event 1483438.",
         "ALONE: no."],
        companion=["Two"], both=True, triage="the aspect clauses of Venoxis, Thekal, Mar'li, Jeklik and Arlokk (the AND conditions 10309653-10309657 are rows ids)", release=L2_RELEASE, trash_why=TRASH_WHY)


def card_hakkar_castfreeze():
    _hakkar_castfreeze(False)


def card_hakkar_eai_held():
    _hakkar_castfreeze(True)


def _jindo_totem_retry(castfail=False):
    setup = solo_setup("Setup: a new instance at Jin'do the Hexxer 49655", JD_G, JD,
                       pre_out=pre_out_bots(["Two"]),
                       extra_chk=[entry_check(JD_E, after="ub")])
    party = party_step(["Two"])
    a = [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point, out of Jin'do's sight, where Two joins"), w(4)]
    a += join_acts(["Two"], role="tank", attack=False)
    a += [say(".bot stay Two", "the player's own bot command: Two holds at Pagle's Point"), w(1),
          mark("nw"), lua(NEAR % ("Two", "Two"), "Two beside One after the join"), w(1)]
    c = [god_premise("Two"), near_premise("Two")]
    st1 = Step("Join", "Two joins at Pagle's Point, out of Jin'do's sight, and holds there; One stays a GM for the reads", a, c, control=True)
    tl = TL("trtA", "b", anchor=(att(JD_E), "wire", "pw"))
    a = hop_to(JD_G, "One (GM) back at Jin'do, where Two is summoned", wait=4)
    a += [mark("p0"), say(".summon Two", "FALLBACK: Two beside One at Jin'do (the pull: his pack takes a non-GM within its sight)"), w(1.5),
          pick(JD), say(".bot follow Two", "the player's own bot command: Two follows One (a bot on `.bot stay` refuses the attack)"),
          say(".bot attack Two", "the player's own bot command: Two attacks One's target, Jin'do; Two is the only unit on his list"),
          wait_for("wire", att(JD_E), 15, after="p0", mk="pw",
                   c="his sight takes Two (One is a GM and is not seen); the mark is his attack start"),
          stamp("trtA")]
    tl.do(33, [mark("o0")])
    a += tl.acts()
    c = [F("spell 24262 by 11380", "wire", after="pw", before="o0",
           quote="LT1 premise (boss_jindo.cpp:172-180 `SelectAttackingTarget(ATTACKING_TARGET_TOPAGGRO, 1)`): no Brain Wash Totem 24262 "
                 "with one unit on his list (Two): the cast is refused every update, and the first timer (10-20 s) is long over by 33 s")]
    st2 = Step("Two alone", "Two pulls and tanks alone for 33 s: the refused cast is retried, no totem", a, c)
    arm = []
    if castfail:
        arm = [mark("fa"), say(".lab castfail %d 24262 out_of_range 2" % JD_E, "FALLBACK, a lab aid: Jin'do's next two Brain Wash Totem attempts are refused as out of range"),
               w(0.5), say(".lab castfail list", "FALLBACK, a lab aid: the table is read back"), w(1)]
    a = arm + [say(".summon Two", "FALLBACK: Two back from the skeleton pit (Banish 24466): with no reachable target Jin'do evades and "
                            "his AI does not run"), w(1.5),
         pick(JD), say(".bot attack Two", "the player's own bot command: Two takes Jin'do again"), w(1),
         ] + ([mark("oh")] if castfail else []) + [
         pick(JD), say(".gm off", "One is a player: the token hit puts him on Jin'do's list"),
         pick(JD),
         lua(THREAT_LUA, "the `.list threat` parse"), ] + ([] if castfail else [mark("oh")]) + [
         until("if trtthr(UnitName('player')) then if trtSwing then AttackTarget() end return true end trtthr0() "
               "SendChatMessage('.damage 50', 'SAY') SendChatMessage('.list threat', 'SAY') return false",
               every=2, mx=40, mk="o1",
               c="FALLBACK: One's token hit (the flat form: DealDamage) and the GM read, every 2 s until Jin'do's list names One; a hit "
                 "while he evades lands nothing, so it is repeated; the hit starts One's own auto-attack, which the player stops at once"),
         until("if trtSwing then AttackTarget() end return trtSwing ~= true", every=0.5, mx=10,
               c="One stops swinging: his own swing is not the subject"),
         w(8)]
    c = [E("- Player One", "chat", after="oh", within=12 if castfail else 42, mn=1, premise=True,
           quote="One is the second unit on Jin'do's list (the read that ended the until)"),
         F("Evade", "combat", after="oh", within=14, premise=True,
           quote="Jin'do is not evading in the retry window (an unreachable list freezes his AI)"),
         E("spell 24262 by 11380", "wire", after="oh", within=14, mn=1,
           quote="LT1 (boss_jindo.cpp:172-180 `if (DoCastSpellIfCan(...) == CAST_OK) timer = urand(10, 30) s`, else tried again on the next "
                 "update / rows event 1138031 repeat 500 ms + abort on a refused cast): the totem is cast within seconds of One's first hit "
                 "(hit, list read and the 500 ms retry); the old rows re-armed 10-30 s after the refusal and would come later")]
    if castfail:
        c += [E("lab castfail %d 24262 out_of_range x2" % JD_E, "chat", after="fa", within=3, mn=1, premise=True,
                quote="the lab aid took the order (`.lab castfail` answers with the row)"),
              E("[%d 24262 out_of_range x2]" % JD_E, "chat", after="fa", within=4, mn=1, premise=True,
                quote="the lab aid's table holds the row (`.lab castfail list`)"),
              E("lab_castfail by %d 24262 out_of_range" % JD_E, "trace", after="fa", within=20, mn=2, mx=2,
                quote="the lab aid forced exactly two refusals of Jin'do's totem cast (the row's two tries), no more"),
              E("24262 try out_of_range", "trace", after="fa", within=20, mn=2, mx=2, any_=["24262 ai out_of_range"],
                quote="J1/LT1: the two refused attempts are written as cast tries with the refusal word (rows `try`, C++ module `ai`)"),
              E("24262 try ok", "trace", after="fa", within=20, mn=1, any_=["24262 ai ok"],
                quote="LT1 (boss_jindo.cpp:172-180 / 1138031 repeat 500 ms): after the two refusals the retry goes through: a cast try that is ok "
                      "within seconds of the first refusal (rows: 500 ms apart; C++: the next update)"),
              E("spell 24262 by 11380", "wire", after="fa", within=20, mn=1,
                quote="the totem is cast after the refusals: a refused cast leaves nothing behind (no totem from a refusal), the retry makes one")]
    st3 = Step("Retry", "One joins with a token hit (two on his list): the totem is cast within seconds", a, c)
    a = [say(".gm on", "FALLBACK: GM for the end"), say(".bot remove Two", "the end: Two logs out"), w(2)]
    if castfail:
        a = [mark("fc"), say(".lab castfail clear", "FALLBACK, a lab aid: the table is emptied again"), w(0.5),
             say(".lab castfail list", "FALLBACK, a lab aid: the table is read back empty"), w(1)] + a
    st_end = Step("End", "Two leaves", a, [E("lab castfail: none", "chat", after="fc", within=4, mn=1, premise=True,
                                              quote="the table is empty after `.lab castfail clear`")] if castfail else [], control=True)
    if castfail:
        add("zg-lab-castfail-retry", "Jindo",
            "Zul'Gurub: Jin'do's Brain Wash Totem with two forced refusals -- two refused cast tries, then the retry goes through (`.lab castfail`)",
            finish(setup, [party, st1, st2, st3, st_end]), 220,
            ["Layer-1 scene for `.lab castfail` (core fix/lab-castfail, in the trace bundle f20f95b48): the table row `11380 24262 out_of_range 2` refuses "
             "Jin'do's next two totem attempts; both worlds write `lab_castfail` and a `cast_try ... out_of_range` twice, then a cast try that is ok "
             "and the totem. The retry loop is the one of LT1 (rows event 1138031 repeats every 500 ms; the C++ tries again on the next update).",
             "Chosen over the tiger's Charge: the tiger chases One, so no moving unit stands in the Charge's 5-35 yd band (the named TK10 gap), and its "
             "Frenzy and Force Punch are not retried. The two-failures-then-ok shape needs a retry loop; Jin'do's totem is one.",
             "Clear and list close the card: the table is empty (`lab castfail: none`). ALONE: no."],
            companion=["Two"], both=True, triage="the lab_castfail / cast_try clauses (the tool's own lines)", release=L2_RELEASE, trash_why=TRASH_WHY)
        return
    add("zg-jindo-totem-retry", "Jindo",
        "Zul'Gurub: Jin'do's Brain Wash Totem, layer 2 -- a refused cast aborts and is retried every 500 ms: the totem comes within "
        "seconds of the second unit (LT1)",
        finish(setup, [party, st1, st2, st3, st_end]), 200,
        ["Proves LT1 of the rows delta 20261218120000 (layer 2, both worlds): LT1 = T1, Jin'do's totem event 1138031 repeats every 500 ms "
         "(was 10-30 s) and its cast script aborts on a refused cast and sets the next try 10-30 s after a cast that went through; "
         "C++ boss_jindo.cpp:172-180 (the cast is refused while he has no second unit on his list and is tried again on the next update).",
         "Built on zg-jindo-totem's setup (Two tanks; One a GM until the token hit). The refusal is provoked legally: with one unit on his "
         "list (Two) the cast has no second target; the first timer (10-20 s) is over by 33 s (no totem in the window); then One's token "
         "hit makes two units and the totem comes within 14 s of the hit (the old rows: 10-30 s after the refusal).",
         "This is the abort-path card of the layer-2 delta, chosen because its refusal can be provoked legally (the missing second unit). "
         "A1 (Mark of Arlokk) and H1 (Cause Insanity) are not carded: A1 would need Arlokk's mark target missing, H1 a refused cast on the "
         "victim, and neither can be made without moving the party.",
         "GAP: the card proves the retry's speed, not its 500 ms; the 10-30 s re-arm after a cast that went through is not read.",
         "ALONE: no."],
        companion=["Two"], both=True, triage='the totem-within-14 s clause (rows event 1138031: repeat 500 ms and the abort on a refused cast)', release=L2_RELEASE, trash_why=TRASH_WHY)


def card_jindo_totem_retry():
    _jindo_totem_retry(False)


def card_lab_castfail_retry():
    _jindo_totem_retry(True)


def card_arlokk_mark_abort():
    setup, party, st1, st2 = _arlokk_to_gong()
    tl = TL("trtA", "p", anchor=(att(AR_E), "wire", "pw"))
    a = [mark("fa"), say(".lab castfail %d %d out_of_range 1" % (AR_E, AR_MARK), "FALLBACK, a lab aid: Arlokk's next Mark cast is refused as out of range"),
         w(0.5), say(".lab castfail list", "FALLBACK, a lab aid: the table is read back"), w(1),
         pick(AR), w(0.5),
         walk_to(-11548.0, -1627.7, "One walks to 7 yd west of her landing spot (-11540.7, -1627.7), inside her aggro reach"), w(0.5),
         mark("pw"), say(".gm off", "One is a player beside her"), w(1), say(".gm visible on"), w(0.5),
         wait_for("wire", att(AR_E), 30, after="pw", mk="a", c="she takes the player: the pull's attack start"),
         stamp("trtA"), pick(AR), w(0.5), FACE, MELEE_ON,
         say(".bot attack Two", "the player's own bot command: Two tanks her"), w(1)]
    tl.do(32, [pick(AR, every=0.5, mx=16), w(0.5), FACE])
    tl.do(50, [])
    a += tl.acts()
    MK = "start %d by %d at player" % (AR_MARK, AR_E)
    c = [prem_att(AR_E, within=6),
         E("lab castfail %d %d out_of_range x1" % (AR_E, AR_MARK), "chat", after="fa", within=3, mn=1, premise=True,
           quote="the lab aid took the order"),
         E("[%d %d out_of_range x1]" % (AR_E, AR_MARK), "chat", after="fa", within=4, mn=1, premise=True,
           quote="the lab aid's table holds the row"),
         W(tl, "lab_castfail by %d %d out_of_range" % (AR_E, AR_MARK), 33, 41, "A1 (ar:223-248 / 1451535 -> 3091011 cast 24210, abort on a refused cast): "
           "the one forced refusal of the Mark at the 35 s mark", log="trace", mn=1, mx=1),
         W(tl, "%d try out_of_range" % AR_MARK, 33, 41, "A1: the refusal is written as a cast try with the refusal word (rows `try`, C++ `ai`)",
           log="trace", mn=1, mx=1, any_=["%d ai out_of_range" % AR_MARK]),
         FW(tl, "%d try ok" % AR_MARK, 0, 49, "A1: no Mark cast goes through: she vanishes at the same 35 s (rows 1451536 / C++ the vanish at 35 s), so the "
            "refused Mark has no retry before her return", log="trace", any_=["%d ai ok" % AR_MARK]),
         FW(tl, MK, 0, 49, "A1: a refused cast sends no cast start and leaves no aura: no Mark on a player in 0-49 s"),
         FW(tl, AR_FEAST, 0, 49, "A1 (309401, step 4 of 3091011 after the cast): no yell: a refused cast aborts before the yell", log="chat")]
    st3 = Step("Pull and mark", "One shows himself, Two tanks: at 35 s Arlokk's Mark is refused once (lab aid): no cast, no yell, no aura", a, c)
    a = [mark("fc"), say(".lab castfail clear", "FALLBACK, a lab aid: the table is emptied again"), w(0.5),
         say(".lab castfail list", "FALLBACK, a lab aid: the table is read back empty"), w(1),
         say(".bot remove Two", "the end: Two logs out"), say(".gm on", "FALLBACK: GM again"), w(2)]
    st_end = Step("End", "Two leaves, the table is empty", a, [E("lab castfail: none", "chat", after="fc", within=4, mn=1, premise=True,
                                                               quote="the table is empty after `.lab castfail clear`")], control=True)
    add("zg-lab-castfail-mark", "Arlokk",
        "Zul'Gurub: High Priestess Arlokk's Mark with one forced refusal -- no cast, no yell, no aura from a refused cast (A1 abort path)",
        finish(setup, [party, st1, st2, st3, st_end]), 240,
        ["Abort path of A1 (the layer-2 delta's Mark of Arlokk: the cast script aborts on a refused cast): `.lab castfail 14515 24210 out_of_range 1` "
         "refuses the first Mark cast at 35 s. Both worlds: one `lab_castfail` and one `cast_try ... out_of_range`, no `start 24210` on a player, no "
         "yell, no Mark in 0-49 s.",
         "Why one, not two (run w1-20261203-091053): the first Mark and the first vanish both fall at 35 s (rows 1451535 / 1451536, C++ the same "
         "tick), so after the refusal she vanishes and the 500 ms retry never runs; the card says so. The retry after a refusal is the Jin'do card's.",
         "ALONE: no."],
        companion=["Two"], both=True, triage="the A1 abort-path clauses (rows script 3091011, event 1451535)", release=L2_RELEASE, trash_why=TRASH_WHY)


def card_lab_selector():
    """TK10 farthest, layer 1 selector proof (the lab’s `.lab selector`, w1 lab build only): the real selector draws (type 36 with UPC_FARTHEST) over creatures
    placed around a living source. Honest scope: the candidates are the creatures around the source (CollectUnitsPassingCondition), NOT a threat list; both routes end in
    SelectUnitPassingCondition, the FARTHEST scan (strict >, the first in walk order stays). The 35.0 yd radius edge is not tested (it cannot be placed)."""
    acts = start_acts() + to_outside() + [say(ZG_JOIN, "FALLBACK, setup: One (GM) at Pagle's Point (a `.go xyz` on map 309: it names the map whose trace the run harvests)"), w(3)]
    acts += hop_to(SEL_G, "into the instance at the standing Frog, guid %d, the source S (the server trace writes dungeon maps only: map 309)" % SEL_G)
    acts += [say(".trace on", "FALLBACK, setup: the server trace is on (the command refuses without it)"), w(1)]
    acts += ai_read(SEL_NAME)
    setup = setup_step("Setup: the instance at the Frog, the trace on", acts, [])
    a = [pick(SEL_NAME, every=0.5, mx=20), w(0.5), mark("nn"), say(".npc near 40", "FALLBACK, a GM read: what stands within 40 yd of the source (a scripted summon or pet is not in the DB)"), w(2.5),
         pick(SEL_NAME, every=0.5, mx=20), w(0.5), mark("sg"),
         say(".lab selector 20", "FALLBACK, a lab aid (w1 lab build): five rabbits A-E placed around the selected Frog, then real FARTHEST and random draws, a mover pair at the end"),
         w(10), mark("se")]
    # w1-20261203-194128 (S = an Axe Thrower, 28.8 yd from a real moving ZG unit): the real unit won every round-i draw (dist 28.83, 20/20) over B 23.44 and A 20.45, and
    # round iii (23.67 beat X 23.466 / Y 23.451): the controlled pair and the tie were NOT shown. S is now the Frog (guid 49028): the DB has no wanderer within 45 yd.
    c = [E("Creature: GuidLow", "chat", after="nn", within=6, mn=1, mx=3, premise=True,
           quote="Premise: only the Frog and at most its two static neighbours stand within 40 yd (`.npc near 40`): a busier spot (a scripted summon, a pet, a patrol) could be a mover inside the 35 yd radius, "
                 "which a draw would pick over B (w1-20261203-194128): then the run says nothing about B over A and is nelze, not red"),
         E("lab_selector_sum", "trace", after="sg", within=14, mn=1, premise=True,
           quote="the lab aid ran (trace lines lab_selector_sum); no line means the build has no `.lab selector` or the trace was off: nelze"),
         E("done", "trace", after="sg", within=14, mn=1, premise=True,
           quote="the final `done` line: all three rounds ran to the end"),
         E("round i param2 0x402 n 20 A 0 B 20 C 0 D 0 E 0 other 0 none 0", "trace", after="sg", within=14, mn=1,
           quote="TK10 round i (type 36 with UPC_FARTHEST 0x2|0x400, radius 35, mover-only): B, the farther of the movers A (21 yd) and B (24 yd), in all 20 draws; never A, C (40 yd, out of the "
                 "radius), D (24 yd, standing) or E (3 yd, under the 5 yd minimum)"),
         E("round ii param2 0x12 n 20", "trace", after="sg", within=14, mn=1,
           quote="round ii: the same candidates drawn at random (0x2|0x10, no 0x400)"),
         F("round ii param2 0x12 n 20 A 0 ", "trace", after="sg", within=14, quote="round ii draws A at least once (A > 0)"),
         E("pick B", "trace", after="sg", within=14, mn=1,
           quote="round ii draws B (24 yd) at least once (B > 0)"),
         E("C 0 D 0 E 0 other 0", "trace", after="sg", within=14, mn=2,
           quote="rounds i and ii never draw C, D, E or another unit"),
         E(" none 0", "trace", after="sg", within=14, mn=3, quote="no round ever draws nobody")]
    st = Step("The selector", "the lab’s `.lab selector` draws FARTHEST over five rabbits (A 21, B 24, C 40, E 3 yd, D 24 standing) then random, then FARTHEST again over a mover pair (not judged)", a, c)
    add("zg-lab-selector", "Thekal", "Zul'Gurub TK10: the FARTHEST selector never draws a nearer unit (the lab’s .lab selector, w1)",
        finish(setup, [st]), 60,
        ["TK10 farthest, selector proof: needs the lab build with `.lab selector` and the trace on; w1 only. ALONE on the world (the command must not run twice at once). "
         "Source S is the Frog (guid 49028, ZG map 309: the DB has no wanderer within 45 yd; the `.npc near 40` premise reads what really stands there). Honest scope: the candidates are creatures around the "
         "source, NOT a threat list. The first green (w1-20261203-194128, S an Axe Thrower) showed FARTHEST over nearer units with a real moving ZG unit that won every draw, not the controlled B-over-A "
         "pair nor the tie. The Frog run (w1-20261203-194615) showed the controlled B over A (round i B 20/20; setup dists A 20.616, B 23.615, C 41.492, D 23.566 standing, E 3.001) "
         "and the default mode drawing A and B. Round iii (the tie) is NOT judged: an unmapped unit stood 33.9 yd away and won all 20 draws, and X 23.651 / Y 23.712 were not equal. "
         "The tie order (strict >, first in walk order) stays by reading. The 35.000 yd radius edge is not tested."],
        rows_only=True, rows_note="the lab aid exists in the w1 lab build only", release=L2_RELEASE, trash_why=TRASH_WHY)


def card_lab_walk_thekal_farthest():
    """TK10 farthest, layer 1: two movers in the SAME 5 yd band, the Charge goes to the farther one (core UPC_FARTHEST, rows delta zg-thekal-charge-farthest).
    The farther mover is ONE (a wire line `at player [` has no -N suffix, so the judge can tell him from the bots); Two tanks, Mago is the nearer mover."""
    setup, party, st1, st2, st3 = _thekal_tiger_prefix(two=True)
    # the tiger fights on the LOWER level where Two tanks him: -11732.6 -1814.5 z -11.5 (w1-20261203-164903 first Charge; Mago stood at -11732.4 -1815.5).
    # The floor north of it (angle 90) is open and level (-13..-17): Mago 21 yd out, One 23-24 yd out, one 5 yd band, both ten-odd seconds' walk from the tiger.
    T = (-11732.6, -1814.5)
    M_TO = (T[0], T[1] + 21.0, FLOOR.z(309, T[0], T[1] + 21.0, -16.4, "21 yd north of the tiger's fighting spot: Mago's walk point"))
    O_A = (T[0], T[1] + 24.0)
    O_B = (T[0], T[1] + 23.0)
    O_NEAR = FLOOR.go(309, T[0], T[1] + 8.0, -14.0, "8 yd north of the tiger's fighting spot: One stands in its reach and takes threat before he walks out")
    a = [mark("tg0")] + hop_to(TK_G, "One onto Thekal's corpse: the nearest player at his rise", wait=1) + [
         wait_for("wire", "spell %d by 145" % TK_TIGER_FORM, 20, after="tg0", mk="tg", c="the tiger: Tiger Form"), w(1)]
    a += [say(".summon Two", "FALLBACK: Two beside One"), w(1.5), say(".summon Mago", "FALLBACK: Mago beside One"), w(1.5),
          say(".bot stay Mago", "the player's own bot command: Mago holds still: the walk is the lab aid's"), w(0.5),
          say(".bot attack Two", "the player's own bot command: Two attacks One's target and becomes the tiger's victim: One only moves"), w(0.5)]
    a += [say(O_NEAR, "FALLBACK, setup: One to the lower level, 8 yd from the tiger, where he stands in his reach"), w(2)]
    a += [until("return trtpm('Mago') ~= nil", every=0.5, mx=12, c="Mago is streamed before he is selected"),
          pick("Mago", every=0.5, mx=16), w(1.2), pick("Mago", every=0.2, mx=4)]
    # the first tiger Charge comes ~17 s after Tiger Form (w1-20261203-170302: form 42.2, Charge 59.5, second 77.4): the movers start in the last ten seconds
    # before it and are still moving when it casts; only the FIRST Charge is judged (it hits one of the movers, who then become the tiger's target)
    a += [wait_for("wire", "spell %d by 145" % TK_TIGER_FORM, 5, after="tg0", mk="tg9", c="the tiger form is in the log (the clock of the first Charge)"), w(7),
          mark("lw"),
          say(".lab walk %g %g %g 30" % M_TO, "FALLBACK, a lab aid: Mago walks out to 21 yd from the tiger"),
          pick(TK, every=0.5, mx=16)]
    a += [walk_to(*O_A, c="One walks out to 24 yd from the tiger: the farther mover"), w(1.5), walk_to(*O_B, c="and a yard back: always moving"), w(1.5)]
    a += [walk_to(*O_A, c="out again"), w(1.5), walk_to(*O_B, c="and back"), w(1.5),
          wait_for("wire", "start 24408 by 14509 at", 14, after="lw", mk="lc", c="the tiger's first Charge"), w(0.5), mark("ls")]
    a += [say(".lab walk stop", "FALLBACK, a lab aid: the walker stands where it is"), w(2)]
    c = [E("lab_walk", "trace", after="lw", within=40, mn=2, premise=True,
           quote="the lab aid moved Mago (trace lines start/leg)"),
         E("moving 1", "trace", after="lw", within=45, mn=1, premise=True,
           quote="the walker really moved: a trace sample with `moving 1`"),
         E("start 24408 by 14509 at", "wire", after="lw", before="ls", mn=1, premise=True,
           quote="the tiger's first Charge lands in the window; otherwise the pick cannot be judged"),
         E("start 24408 by 14509 at player [", "wire", after="lw", before="ls", mn=1,
           quote="TK10 farthest (`boss_thekal.cpp:71-106`, strict `>`): of two movers in one 5 yd band the Charge goes to the farther one every time: One "
                 "(`player [`), at 24 yd, not Mago (21 yd). Rows before UPC_FARTHEST picked a random mover of the band"),
         F("start 24408 by 14509 at player-", "wire", after="lw", before="ls",
           quote="TK10 farthest: the nearer mover (Mago, up to 21 yd) is never charged while One moves 24 yd out; the tank Two is inside 5 yd and not chargeable")]
    st4 = Step("Two movers", "Mago and One move 21 and 24 yd from the tiger: the Charge picks One, the farther", a, c)
    a = [say(".bot remove Two", "the end: Two logs out"), say(".bot remove Mago", "the end: Mago logs out"), say(".gm on", "FALLBACK: GM again"), w(2)]
    st5 = Step("End", "The bots leave", a, [], control=True)
    add("zg-lab-walk-thekal-farthest", "Thekal",
        "Zul'Gurub: Thekal's tiger Charges the FARTHER of two movers in one 5 yd band (TK10, UPC_FARTHEST)",
        finish(setup, [party, st1, st2, st3, st4, st5]), 300,
        ["Proof for core spec docs/spec-type36-farthest.md and delta zg-thekal-charge-farthest: two movers inside the same 5 yd band (21 and 24 yd), so the six ordered "
         "draws of the earlier rows (a random mover of the farthest band) cannot pass by luck more than half the time per Charge; at least two Charges are judged. "
         "The farther mover is One (the only unit the wire names without a suffix); Two tanks, Mago walks (`.lab walk`). VERSION 3: the FIRST Charge only, the movers walk in the ten seconds before it (it comes ~17 s after Tiger Form), judged on the one cast; VERSION 2 geometry (tiger on the lower level at about "
         "-11732.6 -1814.5 z -11.5, movers 21 and 23-24 yd due north, floors from vmapfloor, One goes there by `.go xyz`) is read from the w1-20261203-164903 wire (v1 had them on the platform, 187 yd off); line of sight can refuse a Charge on w1. ALONE: no."],
        companion=["Mago", "Two"], both=True, triage="the Charges and who they hit", release=L2_RELEASE, trash_why=TRASH_WHY)


def card_lab_combat_timer_thekal():
    setup, party, st1, st2, st3 = _thekal_tiger_prefix(two=True, combat=True)
    a = [say(".bot remove Two", "the end: Two logs out"), say(".gm on", "FALLBACK: GM again"), w(2)]
    st_end = Step("End", "Two leaves", a, [], control=True)
    add("zg-lab-combat-timer-thekal", "Thekal",
        "Zul'Gurub: Thekal's fake death sets the 20 s combat timer on the members within 200 yd (TK5, the trace line `combat_timer`)",
        finish(setup, [party, st1, st2, st3, st_end]), 240,
        ["Layer-1 scene for the `combat_timer` trace line (core fix/combat-timer-trace, in the bundle f20f95b48; `Unit::SetCombatTimer` writes it on both worlds). "
         "The three die together (the tiger card's Down step); the fake death of Thekal sets the 20 s timer on every member within 200 yd: One, Mago and Two "
         "(ONE `combat_timer on 0 20000` line, Two's: Thekal falls at about -11730 -1810 -12 where Two tanks him; One and Mago stand at his spawn, -11700.8 -1998.9 62.4, 204-210 yd away in 3D, and get none, which is the 200 yd rule read from both sides. The first runs of 20261203 showed it: the lines follow the 3D distance on both worlds).",
         "Not read: `was_in_combat 0` (a member out of combat inside 200 yd): no bot can be kept out of the zone's combat pulse near Thekal; that part of TK5 stays P.",
         "The numeric `num_after` is not used (the dist b51fb61c4 is not installed yet): plain text clauses. ALONE: no."],
        companion=["Mago", "Two"], both=True, triage="the combat_timer count and flag clauses (the trace line itself)", release=L2_RELEASE, trash_why=TRASH_WHY)


BUILDERS = [card_venoxis, card_thekal, card_thekal_tiger, card_jeklik_bat, card_jeklik_priest, card_marli, card_marli_spider,
            card_marli_trash, card_bat_rider, card_witch_doctor, card_arlokk, card_arlokk_vanish, card_renataki,
            card_edge_of_madness, card_gahzranka, card_jindo, card_jindo_totem, card_berserker, card_mandokir, card_ohgan,
            card_mandokir_watch, card_mandokir_spirits, card_hakkar, card_hakkar_aspects, card_piles,
            card_arlokk_return, card_arlokk_prowlers, card_jeklik_cavebats, card_renataki_enrage, card_hakkar_castfreeze, card_jindo_totem_retry,
            card_lab_castfail_retry, card_lab_castfail_jeklik, card_jeklik_charge_refused, card_jeklik_charge_nobody, card_jeklik_charge_los, card_lab_castfail_hakkar, card_arlokk_mark_abort, card_hakkar_eai_held, card_lab_combat_timer_thekal, card_lab_walk_thekal, card_lab_walk_thekal_farthest, card_lab_selector]

RELEASE = chr(92).join(["dist", "trt-0.2.1-b0e07d24e-b4fe2e2d05"])


def with_teardown(text):
    """A card that sets the lab timer factor (`.debug timescale set`) clears it at every run end, a
    timeout abort included: the header's `teardown_say` (trt)."""
    if "timescale set" not in text or "teardown_say" in text:
        return text
    return re.sub(r"^(timeout = [0-9]+)$", lambda m: m.group(1) + chr(10) + 'teardown_say = [".debug timescale clear"]', text, count=1, flags=re.M)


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
    L.append("# GENERATED by test-cases/ZulGurub/zg_cards.py -- edit the script and run it again, never this file.")
    L.append("# Spec: test-cases/ZulGurub/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    if c.both:
        L.append("# Runs on w1 (rows) and w2 (C++): the claim is observable behaviour; the C++ line is the reference.")
    elif c.rows_only:
        L.append("# Rows run: w1 only; %s." % (c.rows_note or "w2 not needed"))
    else:
        L.append("# C++ run: w2. Rows run: w1.")
    L.append("# TC release: the %s release." % (c.release or RELEASE))
    wt = L2_BOTH_TXT if c.both else (L2_WORLD_TXT if c.rows_only else ZG_WORLD_TXT)
    tri = ["On w2 a red on %s means the C++ differs from the rows premise: triage by the C++ source before touching the card." % c.triage] if c.triage else []
    for h in [c.lead_why or lead_note(), wt] + tri + list(c.header):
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
    if c.cid in RETIRED:
        L.append('state = "retired"')
        L.append("retired_why = %s" % jstr(RETIRED[c.cid]))
    if c.setup_reason:
        L.append("setup_reason = %s" % jstr(c.setup_reason))
    if c.god_off:
        L.append("god_off_reason = %s" % jstr(c.god_off))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "zg"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["ZulGurub"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zulgurub/",')
    L.append("]")
    L.append("dungeon = %s" % jstr(DISPLAY))
    L.append("depends = [")
    for d in ["core:modules/mod-zulgurub/", "rows:Zul'Gurub"]:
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
    L += needs_lines(c, 309, True, "mod-zulgurub")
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
        for (d, cm) in expand_bot_actions(st.actions):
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
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), with_teardown(render(c)))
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
