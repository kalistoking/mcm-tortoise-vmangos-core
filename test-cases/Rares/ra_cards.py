import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATED_BY = "core:test-cases/Rares/ra_cards.py"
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

def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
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



GM_OFF = [say(".gm off", "One is a player again: the walk in, the pull and the fight are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.list auras`, `.unaura`, `.modify hp` and `.gps` take the server's selection, One")
CLEAR = lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")
FACE = A({"face": "target"}, "a player turns to the unit he has selected before he swings")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var` (a clock global; never reached while it is nil, then the maximum ends the hold).
    The mark `mk` is a plain `mark` right after the hold (expanded by `render`), never the `until`'s own: an `until`'s mark used as a window's
    `after` starts the window 2 s early (the judge's lead for a moment seen), which would widen every timed window and move every gap's anchor."""
    d, cm = until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), c=c)
    if mk:
        d["then_mark"] = mk
    return (d, cm)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def auras_read(tag, what):
    """One's own auras by `.list auras` (self-pick first): marks `tag` .. `tag`e."""
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def face_swing(wait):
    """Face the boss first (the pick is made, the hold is on), wait for the turn, then start the swing: a swing before the turn is refused."""
    return [FACE, w(wait), lua("return 'rk swing ' .. trtswing()", "the swing starts once, after the turn, in reach")]


def back_on_boss(c="the lead is on the boss again, faced, and the swing starts in reach (a read on himself dropped both)"):
    return [until("return trtback()", every=0.5, mx=12, c=c)] + face_swing(0.5)


def aura_premise(tag):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on One answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged")



def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there; One selects himself first (`.gps` reads the selection); a plain wait, not a wait_for. The window ends on the mark `mk`."""
    return [SELF, w(0.5), say(".gps", GPS), w(2), mark(mk)]



def gap_checks(text, lo, hi, marks, what, why):
    """A gap of the C++ timer read on the wire: from each mark, the first line past it is the anchor, and the next one must not come before
    `lo` s (a forbid from anchor+0.3, past the anchor's own launch lines) and must come by `hi` s (an expect in anchor+lo..anchor+hi).
    `lo` or `hi` None: that edge is not judged (the C++ itself leaves it open). One gap per mark: four gaps of the fight, each read whole."""
    out = []
    for mk in marks:
        if lo is not None:
            out.append(F(text, "wire", anchor=text, after=mk, plus=0.3, within=round(lo - 0.3, 2),
                         quote="%s: no line before %g s after the first one past the mark %s (%s)" % (what, lo, mk, why)))
        if hi is not None:
            lo_ = lo if lo is not None else 0.3
            out.append(E(text, "wire", anchor=text, after=mk, plus=lo_, within=round(hi - lo_, 2), mn=1,
                         quote="%s: the next line comes %g to %g s after the first one past the mark %s (%s; the upper edge +1.5 s for the rows tick)" % (what, lo_, hi, mk, why)))
    return out



GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


# ==== Rares pieces
CPP_WORLDS = ["i1", "i2", "w2", "local"]  # a C++ world (local: any other server, taken as a C++ world as before)
ROWS_WORLDS = ["i3", "w1"]  # a rows world: the module not loaded, the rows applied
MODE_CPP, MODE_ROWS = "Mode C++", "Mode rows"
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
STAND_FLOOR = 2  # a landing more than this off the stand's floor (the lint's floor under the point) fell through or onto a doodad: the next stand is tried
STAND_SLIP = 3  # a landing more than this off the stand's x/y slid: the next stand is tried
STAND_RMIN = 20  # a landing nearer the unit's live spot than this (a wanderer walked towards the stand) is not a stand
# each rare's spawn (x, y, z; the creature row) and its stands, best first: (x, y, floor), 26-34 yd off the spawn, each picked on the teleport-floor
# lint's floors, the point and its eight neighbours 2 yd round it on one floor within 2.5 yd, the straight walk to the spawn with no step over 2 yd a yard.
# A walk in climbs nothing steeper than the client walks (50 degrees, 1.19 yd a yard): Crendus stands on a knoll whose banks rise 1.4 yd a yard out of
# a ditch on every side but the south, where a saddle at about z 26 meets it at most 0.85 yd a yard; its stands are on the hill south of the saddle,
# from where One walks down into it and up the knoll (from the west stand -6582.6 189.7 he stopped at the bank 10 yd off, where only the C++ world's
# aggro by sight, which has no height gate, ever pulled the unit)
SPAWN = {
    "ra-tarangos": (2639.09, -5401.57, 87.97), "ra-kargron": (-7654.18, -1589.64, 150.95), "ra-mallon": (5652.46, -4385.75, 842.29),
    "ra-grugthok": (-5659.05, 1374.8, 78.45), "ra-crendus": (-6554.62, 189.67, 29.77), "ra-knight": (1262.92, -2338.57, 58.76),
    "ra-larsarius": (2255.71, -4024.24, 102.3), "ra-kintozo": (-13521.5, 507.57, 98.5), "ra-zareth": (-11889.9, -3087.96, 30.38),
    "ra-jalakar": (586.395, -3629.12, 116.61), "ra-ashbeard": (-6367.02, -1915.26, 275.85), "ra-molly": (13977.4, -6458.33, 218.52)}
STANDS = {
    "ra-tarangos": [(2668.5, -5395.7, 88.27), (2609.7, -5407.4, 87.16), (2665.0, -5412.3, 91.48)],
    "ra-kargron": [(-7654.2, -1615.6, 153.01), (-7647.5, -1556.3, 156.91)],
    "ra-mallon": [(5642.5, -4361.7, 843.76), (5657.5, -4360.2, 842.9), (5630.8, -4371.3, 839.26)],
    "ra-grugthok": [(-5640.7, 1393.2, 78.42), (-5644.6, 1353.2, 78.02)],
    "ra-crendus": [(-6546.0, 163.0, 45.89), (-6547.8, 162.5, 45.12), (-6544.1, 163.7, 46.69)],
    "ra-knight": [(1246.3, -2363.5, 56.35)],
    "ra-larsarius": [(2270.2, -4002.6, 102.12), (2222.4, -4017.6, 108.46)],
    "ra-kintozo": [(-13505.9, 484.3, 94.38)],
    "ra-zareth": [(-11908.3, -3069.6, 23.73), (-11895.4, -3060.5, 21.35), (-11880.0, -3063.9, 23.75)],
    "ra-jalakar": [(592.2, -3658.5, 116.39), (603.1, -3604.2, 113.39), (574.9, -3656.8, 110.49)],
    "ra-ashbeard": [(-6377.0, -1891.2, 276.24), (-6361.9, -1889.8, 279.44), (-6398.4, -1902.2, 277.35)],
    "ra-molly": [(13977.4, -6488.3, 221.59), (13949.9, -6463.8, 220.26), (14003.3, -6469.0, 219.39)]}
STEP_NO = {"fight": 3}


def lua_str_table(items):
    return "{ " + ", ".join("'%s'" % esc(i) for i in items) + " }"


class Unit:
    """One rare: its facts (SHEET 1) and its card plan (SHEET 5, 5.1)."""

    def __init__(self, **kw):
        self.__dict__.update(kw)
        self.ATT = "attack start by %d on player" % self.entry
        self.not_att = ["attack start by %d " % self.entry, "attack start by player"] + ["attack start by %d " % e for e in kw.get("friends", [])]
        self.spells = kw.get("spells", [])
        self.samples = kw.get("samples", [])      # (spell id, lo, hi, row, tag): One's debuff, `.list auras` every 3 s over lo..hi+3
        self.unit_reads = kw.get("unit_reads", [])  # (t, tag, spell id, row, what): the unit's own aura at a+t
        self.one_auras = kw.get("one_auras", [])
        self.evade_spells = kw.get("evade_spells", [])
        self.evade_auras = kw.get("evade_auras", [])
        self.push = kw.get("push")
        self.repull = kw.get("repull", False)
        self.cw = kw.get("cw", 0)
        self.tol = kw.get("tol", 5)
        self.low_one = kw.get("low_one", False)
        self.extra_marks = kw.get("extra_marks", [])  # (t, name): more gap marks of the fight, named by a spell's gap_marks
        self.fight_checks = kw.get("fight_checks", [])  # clauses of the fight the timer reads do not make (a summon, a spell that must not come)
        self.no_regen = kw.get("no_regen", False)  # the template's regeneration is 0: an evade leaves the unit hurt, so a GM fills it before a read of "whole"
        self.knock = kw.get("knock", False)  # its Knockback throws One beyond its leash: the fight, the push and the re-pull keep the knock watch (knock_lua)
        self.camps = kw.get("camps", [])  # (guid, name): a patroller that walks into the pull, killed in the Setup by `.die` (camp_kill)
        self.trash_why = kw.get("trash_why")
        self.spawn = SPAWN[self.cid]
        self.stands = STANDS[self.cid]

    def sp(self, sid):
        return "spell %d by %d" % (sid, self.entry)

    def wire(self, am, text, plus, within, quote, **kw):
        return E(text, "wire", anchor=self.ATT, after=am, plus=plus, within=within, quote=quote, **kw)

    def nowire(self, am, text, plus, within, quote, **kw):
        return F(text, "wire", anchor=self.ATT, after=am, plus=plus, within=within, quote=quote, **kw)


def stand_go(u, st):
    """The literal hop of one stand: 0.5 yd above the floor the teleport-floor lint reads under its x/y, so the lint checks every stand."""
    x, y, f = st
    return ".go xyz %.1f %.1f %.1f %d" % (x, y, f + 0.5, u.map)


KNOCK_HOP = ("FALLBACK, a GM act: after a knock One is hopped onto the unit's live spot (`.go creature`, said by the watch only when the unit is in combat, "
             "out of 11.1 yd for 1 s and no hop came in the last 4 s): a knocked One stood about 50 yd off, the unit chased him past its leash of 40 yd from "
             "the combat start and evaded, and its timers reset (world data: the template's leash_range, not the module's)")


def knock_lua(u):
    """The knock watch (a unit whose Knockback throws One beyond its leash): trtkb() runs at the head of every poll of the fight, the push and the
    re-pull. It reads only while the unit is the target, alive and in combat; out of 11.1 yd (CheckInteractDistance 2) for 1 s it says
    `.go creature <guid>` once (a hop onto the unit's live spot), then waits 4 s before it may hop again. trtKN counts the hops."""
    if not u.knock:
        return ""
    nm = esc(u.name)
    return ("function trtkb() if UnitName('target') ~= '" + nm + "' or UnitHealth('target') <= 0 or not UnitAffectingCombat('target') then trtKF = nil return end "
            "if CheckInteractDistance('target', 2) then trtKF = nil return end "
            "if trtKT and GetTime() - trtKT < 4 then return end "
            "if not trtKF then trtKF = GetTime() return end if GetTime() - trtKF < 1 then return end "
            "trtKT = GetTime() trtKF = nil trtKN = trtKN + 1 SendChatMessage('.go creature %d', 'SAY') end " % u.guid)


def kb_wait(n):
    return until("trtkb() if not trtKW then trtKW = GetTime() end if GetTime() - trtKW >= %g then trtKW = nil return true end return false" % n,
                 every=0.25, mx=int(n / 0.25) + 8, c="a %g s wait that keeps the knock watch (trtkb, the hop onto the unit after a knock)" % n)


def knock_watch(u, acts):
    """For a knock unit: every `until` of `acts` runs trtkb() first and every wait of 0.5 s or more becomes a polled wait that does; else `acts` as they are."""
    if not u.knock:
        return acts
    out = []
    for (d, c) in acts:
        if "until" in d:
            d2 = dict(d)
            d2["until"] = "trtkb() " + d["until"]
            out.append((d2, c))
        elif "wait" in d and d["wait"] >= 0.5:
            out.append(kb_wait(d["wait"]))
        else:
            out.append((d, c))
    return out


def lua_block(u):
    sl ="{ " + ", ".join("{ '%s', %.1f, %.1f, %.2f }" % (stand_go(u, st), st[0], st[1], st[2]) for st in u.stands) + " }"
    nm = esc(u.name)
    return (
        "trtNi = nil trtAi = nil trtGX = nil trtGY = nil trtGZ = nil trtSwing = nil trtA = nil trtArm = false trtBX = nil trtBY = nil trtBZ = nil "
        "trtSL = nil trtSI = 0 trtSS = 0 trtST = nil trtDZ = nil trtDF = nil trtSR = nil trtLv = false trtSX = nil trtSY = nil trtSF = nil trtSG = nil trtSP = nil trtHD = 5 trtHm = false "
        "trtF = nil trtHT = nil trtPK = nil trtPI = 0 trtHP0 = nil trtHc = nil trtHx = nil trtC = {} trtE = nil "
        "trtKT = nil trtKF = nil trtKN = 0 trtKW = nil trtLS = nil trtLQ = nil trtCP = nil trtCT = nil trtCK = nil trtCI = 0 "
        + knock_lua(u) +
        # the record: the replies of `.gps`, `.npc info` (the health line) and `.npc aiinfo`, the player's swing state and the pull's clock
        "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
        "for _, e in ipairs({ 'CHAT_MSG_SYSTEM', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'PLAYER_REGEN_DISABLED' }) do trtW:RegisterEvent(e) end "
        "trtW:SetScript('OnEvent', function() "
        "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
        "elseif event == 'PLAYER_REGEN_DISABLED' then if trtArm and not trtA then trtA = GetTime() trtArm = false end else "
        "local m = tostring(arg1) "
        "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
        "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
        "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
        # the health from `Health (base): B. (max): M. (current): C.`, anchored on `Health`: the `Mana (base) ...` line after it would overwrite the read
        "local _, _, hx, hc = string.find(m, 'Health %(base%): %d+%. %(max%): (%d+)%. %(current%): (%d+)') if hc then trtHx = tonumber(hx) trtHc = tonumber(hc) end "
        "end end) end return 'ra watch' end "
        "function trtunit(n) if UnitName('target') ~= n then return 'ra unit=wrong ' .. tostring(UnitName('target')) end "
        "if UnitHealth('target') <= 0 then return 'ra unit=dead' end return 'ra unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
        # the swing, pressed only in reach (benilla's AttackTarget does nothing beyond melee range), again 1.5 s after a press that started nothing
        "function trtswing() if trtSwing then return true end if CheckInteractDistance('target', 3) and (not trtSP or GetTime() - trtSP > 1.5) then "
        "AttackTarget() trtSP = GetTime() end return false end "
        "function trtback() if UnitName('target') ~= '" + nm + "' or UnitHealth('target') <= 0 then TargetByName('" + nm + "', true) return false end "
        "if CheckInteractDistance('target', 3) then return true end return false end "
        # the stands: fixed points round the unit's spawn, each 0.5 yd above the floor the teleport-floor lint reads under it (so a hop never lands under the
        # terrain nor falls onto a slope); the unit's live spot (its `.gps`, read with the unit selected) is the Evade's home and the distance test's centre
        "function trtstand() if not (trtGX and trtGY and trtGZ) then return 'ra stand=noread' end "
        "trtBX = trtGX trtBY = trtGY trtBZ = trtGZ trtSL = " + sl + " trtSI = 0 trtSS = 0 trtLv = false trtDZ = nil trtDF = nil trtSR = nil trtSX = nil trtSG = nil trtHD = " + str(u.tol) + " "
        "return 'ra stand=set n=' .. table.getn(trtSL) end "
        # the stand loop, one state a tick: the hop to the next stand, 3.5 s for the landing, One picked, his `.gps`; a landing within STAND_FLOOR of the stand's
        # floor, within STAND_SLIP of its x/y and no nearer the unit than STAND_RMIN is the stand, else the next one; the list run out, the line says lv=no
        "function trtside() if trtSS == 0 then trtSI = trtSI + 1 local v = trtSL[trtSI] if not v then trtSI = trtSI - 1 return true end "
        "trtSG = v[1] trtSX = v[2] trtSY = v[3] trtSF = v[4] SendChatMessage(trtSG, 'SAY') trtST = GetTime() trtSS = 1 return false end "
        "if trtSS == 1 then if GetTime() - trtST < 3.5 then return false end TargetUnit('player') trtSS = 2 return false end "
        "if trtSS == 2 then trtGX = nil trtGY = nil trtGZ = nil SendChatMessage('.gps', 'SAY') trtST = GetTime() trtSS = 3 return false end "
        "if not trtGZ then if GetTime() - trtST > 4 then trtSS = 2 end return false end "
        "trtDZ = trtGZ - trtBZ trtDF = trtGZ - trtSF trtSR = math.sqrt((trtGX - trtBX) ^ 2 + (trtGY - trtBY) ^ 2) "
        "local sl = math.sqrt((trtGX - trtSX) ^ 2 + (trtGY - trtSY) ^ 2) "
        "if math.abs(trtDF) <= " + str(STAND_FLOOR) + " and sl <= " + str(STAND_SLIP) + " and trtSR >= " + str(STAND_RMIN) + " then trtLv = true return true end trtSS = 0 return false end "
        "function trtgostand() if not trtSG then return 'ra go=none' end SendChatMessage(trtSG, 'SAY') return 'ra go=sent' end "
        # the unit is home: its `.gps` (the unit is the selection) within trtHD yd of the spot read in the Setup; one `.gps` a tick, read on the next
        "function trthome() if UnitName('target') ~= '" + nm + "' or UnitHealth('target') <= 0 then TargetByName('" + nm + "', true) return false end "
        "if trtGX and trtBX then local d = math.sqrt((trtGX - trtBX) ^ 2 + (trtGY - trtBY) ^ 2) trtGX = nil if d <= trtHD then trtHm = true return true end end "
        "SendChatMessage('.gps', 'SAY') return false end "
        "return 'ra helpers'")


def locate_until(guid, names):
    """One hop: `.go creature <guid>`, 6 s for the unit to load, then a pick by name (a frame late); true when the name matches (trtF = the guid) or was tried."""
    nm = lua_str_table(names)
    return until(
        "if trtF then return true end local nm = " + nm + " "
        "if not trtHT then ClearTarget() trtHT = GetTime() trtPI = 0 SendChatMessage('.go creature %d', 'SAY') return false end "
        "if GetTime() - trtHT < 6 then return false end "
        "if trtPK then trtPK = nil if UnitExists('target') then for i = 1, table.getn(nm) do if UnitName('target') == nm[i] then trtF = %d end end end "
        "if trtF then return true end if trtPI >= table.getn(nm) then trtHT = nil return true end end "
        "trtPI = trtPI + 1 TargetByName(nm[trtPI], true) trtPK = 1 return false" % (guid, guid),
        every=0.5, mx=60, c="the locate loop: `.go creature %d`, 6 s, then the unit picked by name (a frame late); a wanderer is found where it walks" % guid)


def hold(secs, mk=None, every=0.25):
    return hold_until("trtA", secs, every=every, mk=mk, c="a+%g" % secs)


def hold_c(var, secs, mk=None, every=0.25):
    return hold_until("trtC." + var, secs, every=every, mk=mk, c="%s+%g" % (var, secs))


def aura_premise_unit(tag, who):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on %s answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged" % who)


def sel_auras(tag, what, name):
    """`.list auras` on the selected unit, with a Lua line inside the window saying whether the client's target is `name`. With no
    selection the server's `.list auras` falls back to One himself, so a clause on this read is guarded by `sel_when(tag)`."""
    n = esc(name)
    return [mark(tag), lua("return 'ra %s sel=' .. ((UnitName('target') == '%s') and 'yes' or 'no') .. ' end'" % (tag, n),
                           "the read names its unit: the client's target is %s (the server's selection follows it)" % name),
            say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def sel_when(tag):
    return {"when": ["ra %s sel=yes end" % tag], "when_log": "lua"}


def swing_off(mk_):
    """A `.damage` push starts One's swing on the server; it is stopped again 0.4 s later, before his first swing lands (about 1.3 s after the push), and
    again every 0.5 s while the client still has the swing on (a stop sent while One sleeps or is stunned never reaches the server)."""
    return [w(0.4), lua("if trtSwing then AttackTarget() return 'ra %s sw stop' end return 'ra %s sw none'" % (mk_, mk_),
                        "the push started One's swing on the server; it goes off again before his first swing lands"),
            w(0.5),
            until("if trtSwing then AttackTarget() end return not trtSwing", every=0.5, mx=8,
                  c="the stop again every 0.5 s while the server still has the swing on, at most 4 s; the 0.5 s before it lets the first stop's answer come back")]


def aiinfo_read(what, tag="ai"):
    return [lua("trtAi = nil return 'ra ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(u):
    return [E(u.struct, "chat", any_=ROWS_AI, after="ai", before="aie", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI) or a rows class (%s); neither, and the world cannot be judged" % (u.name, u.struct, " / ".join(ROWS_AI))),
            E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, judged by the Mode C++ and Mode rows steps)")]


def npcinfo(tag, c):
    return [lua("trtNi = nil return 'ra %s armed'" % tag), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def hp_read(tag, c):
    return [lua("trtHc = nil trtHx = nil return 'ra %s armed'" % tag), mark(tag), say(".npc info", c),
            until("return trtHc ~= nil", every=0.25, mx=80, c="the `.npc info` health line, up to 20 s"), w(0.5), mark(tag + "e")]


def gps_read(tag, what):
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'ra %s armed'" % tag), mark(tag), say(".gps", "FALLBACK, a GM read: %s" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3)]


def stand_read(tag, what="One's place, the stand's landing"):
    return [SELF, w(0.3), lua("trtGX = nil trtGY = nil trtGZ = nil return 'ra %s armed'" % tag), mark(tag), say(".gps", "FALLBACK, a GM read: %s" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3),
            lua("if not (trtGX and trtSX) then return 'ra %s ok=no noread' end local d = math.sqrt((trtGX - trtSX) ^ 2 + (trtGY - trtSY) ^ 2) "
                "if d <= 3 then return 'ra %s ok=yes d=' .. string.format('%%.1f', d) end return 'ra %s ok=no d=' .. string.format('%%.1f', d)" % (tag, tag, tag),
                "the distance of One's place from the stand"), w(1), mark(tag + "e")]


def one_auras_read(tag, what):
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def unaura_all(auras):
    out = [SELF, w(0.5)]
    for sp in auras:
        out += [say(".unaura %d" % sp, "FALLBACK: the aura %d goes (One has it only by this card's fight)" % sp), w(0.4)]
    return out


def pickU(u):
    return [pick(u.name, every=0.5, mx=16), w(0.5)]


def swing_in_reach():
    return [FACE, until("return trtswing()", every=0.25, mx=160,
                        c="the swing starts in reach: the melee hold walks One in and he presses the attack once within 9.9 yd (again after 1.5 s if it started nothing), at most 40 s"),
            lua("return 'ra swing ' .. tostring(trtSwing)", "the swing state after the walk in")]


def pull_acts(u, pm, mk):
    """The pull as a player makes it: the clock is armed (the client sets it at PLAYER_REGEN_DISABLED), the unit is picked and One holds melee, which walks him in
    from the stand; he presses the attack once in reach (a press from the stand starts nothing, so a unit that does not aggro by itself was never pulled).
    The unit's own attack start is the mark."""
    return ([lua("trtA = nil trtArm = true trtSwing = nil trtSP = nil return 'ra %s armed'" % mk,
                 "armed: the pull's clock is set in the client when One's combat begins (PLAYER_REGEN_DISABLED), the server call of the unit's attack start")]
            + pickU(u)
            + [A({"melee": True}, "One holds melee with the unit: the hold walks him in from the stand and keeps him in reach and facing"), mark(pm)]
            + swing_in_reach()
            + [wait_for("wire", u.ATT, 40, after=pm, c="the unit attacks One once he swings, or at its aggro on the walk in (both worlds: the attack start is the unit's own); at most 40 s; its time is the mark %s" % mk),
               mark(mk),
               until("return trtA ~= nil", every=0.1, mx=10, c="the client's clock of the pull: PLAYER_REGEN_DISABLED fires a frame or more after the attack start, at most 1 s"),
               lua("trtArm = false if trtA then return 'ra %s client' end trtA = GetTime() return 'ra %s late'" % (mk, mk),
                   "the clock is set by the client at the pull; only if the event never came is it stamped here, late, and the line says so"),
               until("return trtback()", every=0.5, mx=40, c="the unit is picked and within 9.9 yd (never from beyond reach), at most 20 s")])


def pull_checks(u, pm, mk, what):
    return [E(u.ATT, "wire", after=pm, within=42, mn=1, premise=True,
              quote="%s: the unit attacks One (wire `%s`) within 40 s of the walk in (One swings: the grey units may not pull on their own)" % (what, u.ATT)),
            F("ra %s late" % mk, "lua", after=mk, within=15,
              quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late by the wait's polling is a late clock and the reads cannot be judged")]


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end mark puts one there (One selects himself first)."""
    return [SELF, w(0.5), say(".gps", GPS), w(2), mark(mk)]


def id_read(tag):
    return lread(tag, "return 'ra %s ok=' .. (UnitAffectingCombat('player') and 'no' or 'yes') .. ' end'" % tag,
                 "One is out of combat 2 s after GM off: nothing at the stand took him up before the pull", wait=0.5)


def id_check(tag):
    return E("ra %s ok=yes end" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="One is out of combat at the stand as a player (an aggro there at GM off would start the pull's clock before the walk in); otherwise the pull cannot be judged")


def stand_span(u):
    rs = [round(math.hypot(x - u.spawn[0], y - u.spawn[1])) for (x, y, f) in u.stands]
    return (min(rs), max(rs))


def camp_kill(u):
    """A patroller whose path crosses the pull (u.camps) is killed before the hop to the unit: `.go creature <guid>` (its live spot), 6 s, a pick
    by name (a frame late, three tries; the nearest of that name is the one One stands on), `.die` when it is alive. trtCP ends as killed / dead / gone."""
    out = []
    for (cg, cn) in u.camps:
        n = esc(cn)
        out += [lua("trtCP = nil trtCT = nil trtCK = nil trtCI = 0 return 'ra cp armed'", "the patroller loop is armed"),
                until("if trtCP then return true end "
                      "if not trtCT then ClearTarget() trtCT = GetTime() SendChatMessage('.go creature %d', 'SAY') return false end "
                      "if GetTime() - trtCT < 6 then return false end "
                      "if trtCK then trtCK = nil if UnitName('target') == '%s' then if UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') trtCP = 'killed' else trtCP = 'dead' end return true end "
                      "if trtCI >= 3 then trtCP = 'gone' return true end end "
                      "trtCI = trtCI + 1 TargetByName('%s', true) trtCK = 1 return false" % (cg, n, n),
                      every=0.5, mx=40,
                      c="FALLBACK, setup: the %s %d, a patroller whose path passes 10 yd from the spawn and which joined the pull, is killed, one unit by `.die` "
                        "(a GM act; its respawn of 600 s outlasts the card): `.go creature` to its live spot, 6 s, a pick by name (three tries)" % (cn, cg)),
                w(1), mark("cp"), lua("return 'ra cp ok=' .. tostring(trtCP) .. ' end'", "the patroller's state: killed, dead or gone"), w(0.5), mark("cpe")]
    return out


def camp_checks(u):
    if not u.camps:
        return []
    return [E("ra cp ok=killed end", "lua", any_=["ra cp ok=dead end"], after="cp", before="cpe", mn=1, premise=True,
              quote="the patroller %s is dead before the pull (killed by `.die`, or dead from an earlier run); otherwise it walks into the pull and the Pull's forbid names it"
                    % " and ".join("%s %d" % (cn, cg) for (cg, cn) in u.camps))]


# ---- Setup
def setup(u):
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(lua_block(u), "the card's Lua helpers: `.gps`, `.npc info` and `.npc aiinfo` records, the swing, the stand and its side loop, the home test"),
            lua("trtHP0 = UnitHealthMax('player') return trtwatch() .. ' hp0=' .. trtHP0", "the record is armed; One's own health pool is kept for the Restore"),
            SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp); One is the selection, so the command names him"), w(1)]
    acts += camp_kill(u)
    acts += [lua("trtF = nil trtHT = nil trtPK = nil return 'ra locate armed'", "the locate loop is armed"),
            locate_until(u.guid, [u.name]),
            lua("if trtF then return 'ra loc ok guid=' .. trtF end return 'ra loc none'", "the unit is found at its spot"),
            lua("TargetByName('%s', true) if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'ra setup respawn=sent' end return 'ra setup respawn=none'" % (esc(u.name), esc(u.name)),
                "FALLBACK, setup: a unit left dead by an earlier run is respawned (sent only while the selection is the dead unit)"), w(3)]
    acts += pickU(u) + lread("v0", "return trtunit('%s')" % esc(u.name), "the unit: alive and out of combat after the hop")
    acts += npcinfo("ni0", "FALLBACK, a GM read: the unit's entry, health and faction")
    acts += aiinfo_read("the selected %s" % u.name)
    acts += lread("ca", "return 'ra ca ok=' .. (UnitCanAttack('player', 'target') and 'yes' or 'no') .. ' end'", "One can attack the unit (4.1)", wait=0.5)
    acts += gps_read("bg", "the unit's own live spot (the selection is the unit): the stand and the home of the Evade are built from it")
    acts += [lua("return trtstand()", "the unit's spot is kept as the Evade's home; the stands are fixed points %d-%d yd off the spawn, tried in their order" % stand_span(u)), mark("bge"),
             until("return trtside()", every=0.5, mx=24 * len(u.stands),
                   c="FALLBACK, setup: the hops to the stand (literal `.go xyz`, each 0.5 yd above its floor): a landing more than %d yd off the floor or %d yd off the point, "
                     "or nearer the unit than %d yd, is refused and the next stand is tried; about 7 s a stand" % (STAND_FLOOR, STAND_SLIP, STAND_RMIN))]
    acts += lread("sd", "return 'ra side i=' .. trtSI .. ' dz=' .. string.format('%.1f', trtDZ or 999) .. ' df=' .. string.format('%.1f', trtDF or 999) "
                  ".. ' r=' .. string.format('%.1f', trtSR or 0) .. ' lv=' .. (trtLv and 'yes' or 'no') .. ' end'",
                  "the stand taken (its place in the list), its landing's height against the unit's and against its floor, its distance from the unit, and whether it holds")
    acts += stand_read("p1")
    acts += unaura_all(u.one_auras) + one_auras_read("a0", "One's own auras: none of the fight's before the run")
    acts += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, setup: a 500000 pool (it sets health and max)"), w(1)]
    acts += lread("hp0", "return 'ra hp0 max=' .. (UnitHealthMax('player') >= 500000 and 'ok' or 'low') .. ' end'", "the pool is 500000")
    acts += [CLEAR, w(0.5)] + list(GM_OFF) + [w(2)] + id_read("id") + [mark("su")]
    chk = [E("ra loc ok", "lua", after="s0", before="v0", mn=1, premise=True,
             quote="the locate loop found %s at its spawn %d; otherwise nothing can be judged" % (u.name, u.guid)),
           E("ra unit=ok idle", "lua", after="v0", before="v0e", mn=1, premise=True, quote="the unit is alive and not in combat after the hop (a dead one is respawned first); otherwise cannot judge"),
           E("Entry: %d" % u.entry, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S2: the selected unit is entry %d (`.npc info`)" % u.entry),
           E("(max): %d. (current): %d." % (u.hp, u.hp), "chat", after="ni0", before="ni0e", mn=1, premise=True,
             quote="S2: the unit is whole: %d of %d health (`.npc info`); otherwise the HP marks' exact edges cannot be judged" % (u.hp, u.hp)),
           E("ra ca ok=yes", "lua", after="ca", before="cae", mn=1, premise=True, quote="S4, 4.1: One can attack the unit (`UnitCanAttack`; hostile to both factions); otherwise the pull cannot be judged")]
    chk += aiinfo_checks(u)
    chk += camp_checks(u)
    chk += [aura_premise_unit("a0", "One")]
    chk += [F("id: %d " % sp, "chat", after="a0", before="a0e", premise=True, quote="One has no aura %d before the run (`.unaura` first); otherwise the fight's aura cannot be told from a leftover" % sp) for sp in u.one_auras]
    chk += [E("ra hp0 max=ok", "lua", after="hp0", before="hp0e", mn=1, premise=True, quote="One's pool is 500000; otherwise the fight cannot be survived on the played path"),
            E("lv=yes end", "lua", after="sd", before="sde", mn=1, premise=True,
              quote="the stand holds: One landed on one of the fixed stands, within %d yd of its floor and %d yd of its point, at least %d yd from the unit; otherwise the walk in cannot be judged"
                    % (STAND_FLOOR, STAND_SLIP, STAND_RMIN)),
            E("ra p1 ok=yes", "lua", after="p1", before="p1e", mn=1, premise=True, quote="the stand was reached: One stands within 3 yd of the point; otherwise the walk in cannot be judged"),
            id_check("id"),
            FERR("s0", "a console error while the Setup plays")]
    return Step("Setup", "Setup: god mode, the hop to %s, the premises, the AI class recorded, a 500000 pool, a fixed stand %d-%d yd off, GM off" % ((u.name,) + stand_span(u)),
                acts, chk, control=True, timeout=300)


def mode_steps(u):
    mc = Step(MODE_CPP, "Mode C++: on a C++ world %s runs the module's script (W2)" % u.name, [],
              [E(u.struct, "chat", after="ai", before="aie", mn=1,
                 quote="W2: %s answers `.npc aiinfo` with the module's struct %s: the C++ world i1 / i2 / w2 / local; on the rows worlds i3 / w1 this step is the expected red" % (u.name, u.struct))], ferr=False)
    mr = Step(MODE_ROWS, "Mode rows: on a rows world %s runs the EventAI rows (W2)" % u.name, [],
              [E("CreatureEventAI", "chat", after="ai", before="aie", mn=1,
                 quote="W2: %s answers `.npc aiinfo` with CreatureEventAI (the module not loaded, the rows' `ai_name` EventAI): the rows world i3 / w1; on the C++ worlds this step is the expected red" % u.name),
               F(u.struct, "chat", after="ai", before="aie", quote="W2: and not with the module's struct %s (the module loaded, so the rows are never read)" % u.struct)], ferr=False)
    return [mc, mr]


# ---- Pull and Fight
def spell_checks(u, sp, marks):
    """The reads of one timed spell (5.1 'Timer windows'): its first line in a+lo-1 .. a+hi+1.5 (+ the cast wait), none before, then the repeat as a gap."""
    sid, row, lo, hi, rep = sp["id"], sp["row"], sp["lo"], sp["hi"], sp.get("rep")
    cw = sp.get("cw", u.cw)
    text = sp.get("text") or u.sp(sid)
    lo1 = max(lo - 1, 0)
    out = [u.wire("pm", text, lo1, (hi - lo1) + 1.5 + cw, "%s: the first %s %d in a+%g..a+%g (%s%s)" % (row, sp["name"], sid, lo1, hi + 1.5 + cw, sp["why"], ", plus the cast wait" if cw else ""), mn=1)]
    if lo1 > 1:
        out.append(u.nowire("pm", text, 0, lo1, "%s: no %s %d before a+%g (%s)" % (row, sp["name"], sid, lo1, sp["why"])))
    if rep:
        ms = ["pm"] + [m for (m, t) in marks if t + 2 * rep + cw + 2.5 <= u.F + 3 or m in sp.get("gap_marks", [])]
        out += gap_checks(text, rep - 1, rep + 1.5 + cw, ms, sp.get("rep_row", row), "%d s between the casts, %s" % (rep, sp["why"]))
    return out


def schedule(u, marks):
    """The fight's timeline: (time, kind, payload), sorted; a blocking read defers what follows it. Returns the events with their real times."""
    ev = []
    for (t, tag, sid, row, what) in u.unit_reads:
        ev.append((t, "ur", dict(tag=tag, sid=sid, row=row, what=what)))
    for (sid, lo, hi, row, tag) in u.samples:
        ev.append((lo, "sm", dict(sid=sid, lo=lo, hi=hi, row=row, tag=tag)))
    for (t, n) in marks:
        ev.append((t, "mk", dict(name=n)))
    if u.low_one:
        ev += [(5, "lo5", {}), (30, "lo30", {}), (50, "lo50", {})]
    ev.sort(key=lambda e: e[0])
    cur, real = 3.5, []
    for (t, k, p) in ev:
        st = max(t, cur)
        real.append((st, k, p))
        if k == "ur":
            cur = st + 4
        elif k == "sm":
            cur = max(st, p["hi"] + 3) + 3
        elif k == "lo30":
            cur = st + 6
        elif k == "lo50":
            cur = st + 4
        elif k == "lo5":
            cur = st + 1.5
    return real


def fight(u):
    a = pull_acts(u, "pm", "a")
    a += [hold(2)] + swing_off("ss") + [A({"melee": False}, "the melee hold ends: the unit keeps One as its victim, he swings no more")]
    n0 = len(a)
    marks = [(0.4 * u.F, "g1"), (0.7 * u.F, "g2")] + u.extra_marks
    real = schedule(u, marks)
    gm = []
    c_extra = []
    for (st, k, p) in real:
        if k == "mk":
            a += [hold(st, mk=p["name"])]
            gm.append((p["name"], st))
        elif k == "ur":
            a += [hold(st)] + pickU(u) + sel_auras(p["tag"], p["what"], u.name)
            c_extra += [aura_premise_unit(p["tag"], "the unit"),
                        E("id: %d " % p["sid"], "chat", after=p["tag"], before=p["tag"] + "e", mn=1, quote="%s: %s" % (p["row"], p["what"]), **sel_when(p["tag"]))]
        elif k == "sm" and u.knock:
            # One is the selection only for the moment of each `.list auras`: the knock watch reads the unit as the target between them.
            # Three polls a read: One picked, the read 0.5 s later, the unit picked again. A `.list auras` said in the same chunk as the
            # pick overtakes the client's selection packet and reads the unit, not One.
            code = ("if trtLQ == 2 then trtLQ = nil TargetByName('%s', true) return false end "
                    "if trtLQ == 1 then if GetTime() - trtLS < 0.5 then return false end SendChatMessage('.list auras', 'SAY') trtLQ = 2 return false end "
                    "local t = GetTime() - trtA if t > %g then return true end "
                    "if not trtLS or GetTime() - trtLS >= 3 then trtLS = GetTime() TargetUnit('player') trtLQ = 1 end return false"
                    % (esc(u.name), p["hi"] + 3))
            a += [hold(p["lo"]), lua("trtLS = nil trtLQ = nil return 'ra %s armed'" % p["tag"], "the sample loop is armed"), mark(p["tag"]),
                  until(code, every=0.25, mx=int((p["hi"] + 3 - p["lo"]) / 0.25) + 40,
                        c="One's auras by `.list auras` every 3 s from a+%g to a+%g (One picked, the read 0.5 s later, the unit picked again on the next poll): the debuff's first cast is random, its aura lasts seconds"
                          % (p["lo"], p["hi"] + 3)),
                  w(2), mark(p["tag"] + "e")]
            c_extra += [aura_premise_unit(p["tag"], "One"),
                        F("Target unit has 0 auras:", "chat", after=p["tag"], before=p["tag"] + "e", premise=True,
                          quote="every read names One: a player always carries his passives (his stance, his race's), so a reply of 0 auras is the unit's list, a read that overtook the pick of One"),
                        E("id: %d " % p["sid"], "chat", after=p["tag"], before=p["tag"] + "e", mn=1, quote="%s: the aura %d is on One within 3 s of the first cast (`.list auras`, sampled every 3 s over a+%g..a+%g)" % (p["row"], p["sid"], p["lo"], p["hi"] + 3))]
        elif k == "sm":
            code = ("local t = GetTime() - trtA if t > %g then return true end SendChatMessage('.list auras', 'SAY') return false" % (p["hi"] + 3))
            a += [hold(p["lo"]), SELF, w(0.5), mark(p["tag"]),
                  until(code, every=3, mx=int((p["hi"] - p["lo"]) / 3) + 8, c="One's auras by `.list auras` every 3 s from a+%g to a+%g: the debuff's first cast is random, its aura lasts seconds" % (p["lo"], p["hi"] + 3)),
                  w(2), mark(p["tag"] + "e")]
            c_extra += [aura_premise_unit(p["tag"], "One"),
                        E("id: %d " % p["sid"], "chat", after=p["tag"], before=p["tag"] + "e", mn=1, quote="%s: the aura %d is on One within 3 s of the first cast (`.list auras`, sampled every 3 s over a+%g..a+%g)" % (p["row"], p["sid"], p["lo"], p["hi"] + 3))]
        elif k == "lo5":
            a += [hold(5), lua("return 'ra lo5 hi=' .. (UnitHealth('player') >= 0.2 * UnitHealthMax('player') and 'yes' or 'no') .. ' end'", "One is at or above 20 % at the look (LA5)"), w(0.5)]
            c_extra += [E("ra lo5 hi=yes end", "lua", after="s%d" % STEP_NO["fight"], mn=1, premise=True,
                          quote="LA5: One is at or above 20 % at a+5 (the unit's melee has hit him, his pool is 500000), so the first look finds nobody below 20 % (`br:562-587`)")]
        elif k == "lo30":
            a += [hold(30), SELF, w(0.5), mark("lw"), say(".damage 420000", "FALLBACK, a GM act: One to 16 % of 500000 (a `.damage` of 420000, One the selection): a player below 20 % on the threat list for LA5")] + swing_off("lw") + [
                lua("return 'ra lo ok=' .. ((UnitHealth('player') / UnitHealthMax('player') < 0.2 and UnitHealth('player') > 0) and 'yes' or 'no') .. ' end'", "One is below 20 % and alive"), w(1)]
            c_extra += [E("ra lo ok=yes end", "lua", after="lw", within=12, mn=1, premise=True, quote="LA5: One stands below 20 % after the push (16 %); otherwise the low-health look cannot be judged"),
                        F("spell 24239 by %d" % u.entry, "wire", anchor=u.ATT, after="pm", plus=30, within=20,
                          quote="LA5: no Hammer of Wrath 24239 in a+30..a+50 with One below 20 %: the look is once, at a+5, and the event is never re-armed (judged as the C++ stands; this clause changes with the module fix)")]
        elif k == "lo50":
            a += [hold(50), SELF, w(0.5), say(".modify hp 500000", "FALLBACK, a GM act: One's pool whole again (it sets health and max)"), w(1)]
    for sp in u.spells:
        c_extra += spell_checks(u, sp, gm)
    a += [hold(u.F)]
    if u.knock:
        a = a[:n0] + knock_watch(u, a[n0:]) + [lua("return 'ra kb n=' .. trtKN .. ' end'", "the hops after a knock in the fight (a record)"), w(0.5)]
    a += gps_probe("gpf")
    c = pull_checks(u, "pm", "a", "Pull") + [
        F("attack start by", "wire", after="pm", before="gpf", without=u.not_att,
          quote="Pull: no creature but %s attacks One from the pull to the end of the `.gps` probe (a hostile near the spot is named by this clause; One's own swing is no attacker)" % u.name)]
    c += c_extra + u.fight_checks
    return Step("Pull and Fight", "Pull and Fight: the walk in, the pull, %s on their timers (%s)" % (u.fight_text, u.rows_text), a, c, timeout=int(u.F * 1.3 + 150))


# ---- HP push
def push_group(u, p, x0, x1, between, after, single=False):
    """A push group. `.npc info` for the exact health, `.damage` to x0 (no special), `.damage 1` to x1 (the special). single: from a whole pull straight to x1.
    The clock and the mark of each push are set before it is sent. A plain `.damage` from a One with no victim starts his melee on the server
    (`Unit::DealDamage` calls `Attack(victim, true)`), and his swing timer is ready, so a swing lands in the same update and the unit crosses the edge with
    the first push. A small spell-form `.damage` first gives him the unit as his victim without melee; the plain pushes after it start nothing. It comes
    before the health read, so the read is exact."""
    a = pickU(u) + [mark(p + "s"), say(".damage 1000 1 585", "FALLBACK, a GM act: a 1000-point Holy push (spell form, Smite 585) makes the unit One's victim without his melee, so the plain "
                                                             "pushes after it start no swing (a plain one did, and the swing took the unit past the edge with the first push); 1000, as a push wholly "
                                                             "absorbed deals no damage and makes no victim (Spellstone 128 absorbs 400)"), w(1.0)]
    a += hp_read("h" + p, "FALLBACK, a GM read: the unit's exact health (no damage reaches it from here to the push)")
    first = x1 if single else x0
    a += [lua("trtC.%s0 = GetTime() return 'ra %s0 clock'" % (p, p), "the clock of the push, set before it"), mark(p + "0"),
          lua("if not (trtHc and trtHx == %d) then return 'ra %s0 noread' end local n = trtHc - %d "
              "if n < 1 or n > %d then return 'ra %s0 off n=' .. n .. ' end' end SendChatMessage('.damage ' .. n, 'SAY') return 'ra %s0 sent n=' .. n .. ' end'" % (u.hp, p, first, u.hp, p, p),
              "FALLBACK, a GM act: the unit to exactly %d health (a plain `.damage` of the read health less %d, the unit the selection; one unit, never an area)" % (first, first))]
    a += swing_off(p + "0")
    c = [E("hp- %d " % u.entry, "wire", after=p + "s", before="h" + p, mn=1, premise=True,
           quote="the spell-form push hit the unit (wire `hp- %d`): an absorbed one makes no victim, and the plain push after it starts One's swing; otherwise the edge cannot be judged" % u.entry),
         E("ra %s0 sent" % p, "lua", after=p + "0", within=2, mn=1, premise=True,
           quote="the unit's health was read (`.npc info`, max %d) and the push to exactly %d sent; otherwise the edge cannot be judged" % (u.hp, first))]
    if single:
        return a, c
    a += between + [w(1.0), lua("trtC.%s1 = GetTime() return 'ra %s1 clock'" % (p, p), "the clock of the push, set before the line"), mark(p + "1"),
                    say(".damage 1", "FALLBACK, a GM act: one point more, the unit to %d (below the mark)" % x1)]
    a += swing_off(p + "1") + after
    return a, c


def melee_on():
    return [A({"melee": True}, "One holds melee with the unit: the hold keeps him in reach and facing")]


def melee_ready(u):
    return [until("return trtback()", every=0.5, mx=40, c="the unit is picked and within 9.9 yd, at most 20 s"), FACE, w(0.5),
            lua("if trtSwing then AttackTarget() return 'ra sw stop' end return 'ra sw none'", "One's swing is off (pressed again only if it is still on)"), w(1.5)]


def push_step(u):
    pu = u.push
    sp_text = "spell %d by %d" % (pu["spell"], u.entry)
    if pu["kind"] == "aura":
        between = pickU(u) + sel_auras("ax0", "the unit's own auras 3 s after the push to the edge: no %s yet" % pu["names"], u.name)
        after = [w(0.8)] + pickU(u) + sel_auras("ax1", "the unit's own auras about 2 s after the push below the edge: %s" % pu["names"], u.name)
    else:
        between = [w(2.5)]
        after = [w(2.0)]
    g, c = push_group(u, "x", pu["x0"], pu["x1"], between, after)
    acts = [mark("qp")] + knock_watch(u, melee_on() + melee_ready(u) + g + [A({"melee": False}, "the melee hold ends")]) + gps_probe("pz")
    if pu["kind"] == "wire":
        c += [F(sp_text, "wire", after="x0", before="x1", quote="%s: no %s in x0..x1: %d is the lowest health at or above %s (the check is a strict float `<`)" % (pu["row"], pu["name"], pu["x0"], pu["pct"])),
              E(sp_text, "wire", after="x1", within=2.5, mn=1, quote="%s: %s %d in x1..x1+2.5 after one point more (%d, below %s)" % (pu["row"], pu["name"], pu["spell"], pu["x1"], pu["pct"]))]
    else:
        c += [aura_premise_unit("ax0", "the unit"), aura_premise_unit("ax1", "the unit")]
        for sid in pu["auras"]:
            c += [F("id: %d " % sid, "chat", after="ax0", before="ax0e", quote="%s: the aura %d is not on the unit at x0+3 (%d is not below %s)" % (pu["row"], sid, pu["x0"], pu["pct"]), **sel_when("ax0")),
                  E("id: %d " % sid, "chat", after="ax1", before="ax1e", mn=1, quote="%s: the aura %d is on the unit at x1+2 (%d, below %s; triggered, no wire line)" % (pu["row"], sid, pu["x1"], pu["pct"]), **sel_when("ax1"))]
    return Step("HP push", "HP push: the unit to exactly %d (no %s), then one point below (%d): %s (%s)" % (pu["x0"], pu["name"], pu["x1"], pu["name"], pu["row"]), acts, c, timeout=180)


# ---- Evade
def evade(u, extra_acts=None, extra_checks=None):
    a = [lua("trtE = GetTime() return 'ra e clock'", "the clock of the evade"), mark("e"), say(".gm on", "FALLBACK, a GM act: the unit loses its only target (a GM is no threat), so it evades at its next update"), w(2), mark("e2")]
    a += [hold_until("trtE", 6.5, c="e+6.5")] + pickU(u)
    a += sel_auras("b3", "the unit's own auras at about e+8: the fight's auras are gone (C4)", u.name)
    a += (extra_acts or [])
    a += [hold_until("trtE", 15.5, mk="e15", c="e+15.5")]
    a += [lua("trtGX = nil trtHm = false return 'ra home armed'"), until("return trthome()", every=1.5, mx=30, c="the unit walks home: its `.gps` within its home distance of the spot read in the Setup, at most 45 s")]
    a += lread("hm", "return 'ra hm ok=' .. (trtHm and 'yes' or 'no') .. ' end'", "the unit is home (the loop ended on its test, not on its maximum)", wait=0.5)
    a += [lua("return trtgostand()", "FALLBACK, a GM act: the hop to the stand, beyond the aggro of the unit at home (One stays a GM)"), w(2)]
    c = [F(u.sp(sid), "wire", after="e2", before="e15", quote="C4: no spell %d from the unit in e+2..e+15 (the evade resets every timer; a unit with no victim runs no AI step)" % sid) for sid in u.evade_spells]
    c += [aura_premise_unit("b3", "the unit")]
    c += [F("id: %d " % sid, "chat", after="b3", before="b3e", quote="C4: the aura %d is off the unit at e+8 (%s)" % (sid, u.evade_row), **sel_when("b3")) for sid in u.evade_auras]
    c += [E("ra hm ok=yes", "lua", after="hm", before="hme", mn=1, premise=True, quote="the unit is home: its `.gps` within its home distance of the spot read in the Setup; otherwise the next step starts on a walking unit")]
    c += (extra_checks or [])
    return Step("Evade", "Evade: One is a GM, the unit evades and walks home; its timers and auras are reset (C4%s)" % u.evade_note, a, c, timeout=180)


# ---- Re-pull
def regen_fill(u):
    if not u.no_regen:
        return []
    return [say(".modify hp %d" % u.hp, "FALLBACK, a GM act: the unit whole again (`.modify hp`, the unit the selection): its template's regeneration is 0, so the evade "
                                        "left it at the health the fight left (world data, not the module's)"), w(1)]


def whole_why(u):
    return "the GM fill after the evade: its template's regeneration is 0" if u.no_regen else "the evade's regeneration filled it"


def repull(u, body_acts, body_checks, label="Re-pull"):
    a = [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, a GM act: the pool is whole again for the second fight (it sets health and max)"), w(1)]
    a += stand_read("rp") + pickU(u) + regen_fill(u)
    a += hp_read("rh", "FALLBACK, a GM read: the unit's exact health before the re-pull, whole after the evade")
    a += [CLEAR, w(0.5)] + list(GM_OFF) + [w(2)] + id_read("rid")
    a += pull_acts(u, "pm2", "p") + knock_watch(u, [hold(2)] + swing_off("ps") + [A({"melee": False}, "the melee hold ends")] + body_acts)
    a += [say(".gm on", "FALLBACK, a GM act: the unit loses its only target again, so the Restore finds it evaded"), w(1)]
    c = pull_checks(u, "pm2", "p", "Re-pull") + [id_check("rid")]
    c += [E("ra rp ok=yes", "lua", after="rp", before="rpe", mn=1, premise=True, quote="the stand was reached again: One stands within 3 yd of the point; otherwise the re-pull cannot be judged"),
          E("(max): %d. (current): %d." % (u.hp, u.hp), "chat", after="rh", before="rhe", mn=1, premise=True,
            quote="the unit is whole before the re-pull (`.npc info`: %s); otherwise the second push's edge cannot be judged" % whole_why(u))]
    c += body_checks
    return Step(label, "%s: One at the stand again, GM off, the pull again; the evade re-armed the unit (%s)" % (label, u.repull_row), a, c, timeout=int(u.repull_s * 1.3 + 150))


def repull_push(u):
    pu = u.push
    g, c = push_group(u, "z", pu["x0"], pu["x1"], [], [], single=True)
    acts = [hold(10)] + g
    if pu["kind"] == "aura":
        acts += [w(0.8)] + pickU(u) + sel_auras("az", "the unit's own auras at about z+3: %s again after the evade" % pu["names"], u.name) + [w(0.5)]
        c += [aura_premise_unit("az", "the unit")]
        for sid in pu["auras"]:
            c.append(E("id: %d " % sid, "chat", after="az", before="aze", mn=1, quote="%s: the aura %d is on the unit again after the evade (%d, below %s: the flag came back at the reset)" % (pu["repull_row"], sid, pu["x1"], pu["pct"]), **sel_when("az")))
    else:
        acts += [w(2.5)]
        c.append(E("spell %d by %d" % (pu["spell"], u.entry), "wire", after="z0", within=2.5, mn=1, quote="%s: %s %d in z..z+2.5 after the push to %d (the flag came back at the reset: the second pull enrages again)" % (pu["repull_row"], pu["name"], pu["spell"], pu["x1"])))
    return acts, c


# ---- Restore
def restore(u):
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1)] + pickU(u) + lread("ra", "return trtunit('%s')" % esc(u.name), "the unit is alive")
    a += [lua("trtGX = nil trtHm = false return 'ra home2 armed'"), until("return trthome()", every=1.5, mx=30, c="the unit is home (evaded), at most 45 s")]
    a += lread("hm2", "return 'ra hm2 ok=' .. (trtHm and 'yes' or 'no') .. ' end'", "the unit is home", wait=0.5)
    a += pickU(u) + regen_fill(u) + npcinfo("rn", "FALLBACK, a GM read: the unit is whole again at home (%s)" % whole_why(u))
    a += unaura_all(u.one_auras)
    a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') return 'ra hp restore ' .. trtHP0", "FALLBACK, cleanup: One's own health pool back (`.modify hp`, the value read in the Setup)"), w(1.5)]
    a += lread("hr", "return 'ra hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' end'", "One's pool is his own again")
    a += one_auras_read("ar", "One's own auras after the `.unaura`s")
    c = [E("ra unit=ok", "lua", after="ra", before="rae", mn=1, quote="Restore: %s is alive and left so (a rerun finds it at its spawn; no card kills a rare)" % u.name),
         E("ra hm2 ok=yes", "lua", after="hm2", before="hm2e", mn=1, quote="Restore: %s is home again, evaded" % u.name),
         E("(max): %d. (current): %d." % (u.hp, u.hp), "chat", after="rn", before="rne", mn=1, quote="Restore: %s is whole, %d of %d (%s)" % (u.name, u.hp, u.hp, whole_why(u))),
         E("ra hr max=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health pool is his own again"),
         aura_premise_unit("ar", "One")]
    c += [F("id: %d " % sp, "chat", after="ar", before="are", quote="Restore: the aura %d is off One again (`.unaura`; `.list auras`)" % sp) for sp in u.one_auras]
    return Step("Restore", "Restore: the unit alive, whole and home, One's auras and pool as they were", a, c, timeout=200)


def sp_(sid, row, name, lo, hi, rep, why, **kw):
    return dict(id=sid, row=row, name=name, lo=lo, hi=hi, rep=rep, why=why, **kw)


# ==== the twelve units
def units():
    U = []
    U.append(Unit(
        cid="ra-tarangos", folder="Tarangos", name="Tarangos", entry=49001, guid=2563284, map=1, hp=27019, struct="boss_tarangosAI", tol=14, F=125, est=420,
        title="Rares: Tarangos 'The Dampener', Azshara: Freeze and Rend on their timers, the evade (W2, C1, C4, TG1, TG2)",
        spells=[sp_(16350, "TG1", "Freeze", 15, 60, 60, "`br:123`, `br:137-145`: a random 15-60 s, then 60 s"),
                sp_(17153, "TG2", "Rend", 10, 45, 45, "`br:124`, `br:146-153`: a random 10-45 s, then 45 s")],
        samples=[(17153, 10, 45, "TG2", "sr")], one_auras=[17153, 16350], evade_spells=[16350, 17153], evade_auras=[], evade_row="Tarangos keeps no aura of its own",
        evade_note="", fight_text="Freeze and Rend", rows_text="TG1, TG2", camps=[(36421, "Draconic Mageweaver")],
        trash_why=("open check by the runs: the Draconic Mageweaver 6131 (guid 36421) patrols a path that passes 10 yd from Tarangos's spawn and joined the pull 2 s after the walk in "
                   "(w2, the second round), so the Setup kills it (one `.die`, respawn 600 s); the three static Mageweavers stand 55-86 yd off on the slope above and were not pulled, "
                   "and the Pull's forbid names any other attacker"),
        notes="TG1, TG2. Tarangos wanders 5 yd and is found where it walks. The patroller 36421 is killed in the Setup."))
    U.append(Unit(
        cid="ra-kargron", folder="Kargron", name="Blademaster Kargron", entry=49002, guid=2565066, map=0, hp=31475, struct="boss_blademaster_kargronAI", F=65, est=330, repull=True, repull_s=40,
        title="Rares: Blademaster Kargron, Burning Steppes: Thrash, the 20 % Enrage and Claw Cover, again after the evade (W2, C1, C4, KG1-KG3)",
        spells=[sp_(21919, "KG1", "Thrash", 5, 30, 30, "`br:182`, `br:205-213`: a random 5-30 s, then 30 s")],
        push=dict(kind="aura", x0=6295, x1=6294, pct="20 %", spell=28131, name="Claw Cover and Enrage", names="Enrage 28131 and Claw Cover 5256", auras=[28131, 5256], row="KG2", repull_row="KG3"),
        evade_spells=[21919, 28131], evade_auras=[28131, 5256], evade_row="KG3, `br:172-176`", evade_note=", KG3's reset", repull_row="KG3",
        fight_text="Thrash", rows_text="KG1", notes="KG1-KG3. NOT with bp-grark and bp-grark-lost."))
    U.append(Unit(
        cid="ra-mallon", folder="Mallon", name="Mallon The Moontouched", entry=49004, guid=2563304, map=1, hp=30182, struct="boss_mallon_the_moontouchedAI", F=58, est=560, repull=True, repull_s=40,
        title="Rares: Mallon The Moontouched, Winterspring: Moonfire and Wrath, the 50 % form change, Healing Touch, the 10 % Regrowth, the reset (W2, C1, C4, ML1-ML7)",
        evade_spells=[27737, 24085, 25297], evade_auras=[27637], evade_row="ML6, ML7, `br:238-244`", evade_note=", ML7's reset", repull_row="ML7",
        fight_text="Moonfire and the Wrath", rows_text="ML1, ML2", notes="ML1-ML7."))
    U.append(Unit(
        cid="ra-grugthok", folder="Grugthok", name="Grug'thok the Seer", entry=49005, guid=2563305, map=1, hp=18425, struct="boss_grugthok_the_seerAI", F=125, est=420, cw=3, friends=[3909],
        title="Rares: Grug'thok the Seer, Feralas: Lightning Bolt, Lightning Shield, the Healing Stream Totem (W2, C1, C4, GT1-GT3)",
        spells=[sp_(15207, "GT1", "Lightning Bolt", 2, 10, 10, "`br:342`, `br:357-365`: a random 2-10 s, then 10 s"),
                sp_(10432, "GT2", "Lightning Shield", 10, 30, 30, "`br:343`, `br:366-374`: a random 10-30 s, then 30 s"),
                sp_(10463, "GT3", "Healing Stream Totem", 30, 60, 60, "`br:344`, `br:375-383`: a random 30-60 s, then 60 s", cw=0)],
        unit_reads=[(36, "ls", 10432, "GT2", "Lightning Shield 10432 is on the unit at a+36 (`.list auras`, past the first cast's upper edge a+34.5 with the cast wait; it lasts)")],
        fight_checks=[E("seen 3909 ", "wire", anchor="spell 10463 by 49005", after="pm", plus=0, within=2.5, mn=1,
                        quote="GT3: the totem 3909 comes into sight within 2.5 s of the first Healing Stream Totem 10463 (`br:375-383`, the spell's summon; its spell line comes before the summon's object)")],
        evade_spells=[15207, 10432, 10463], evade_auras=[10432], evade_row="GT2, `br:324-389`", evade_note="", fight_text="Lightning Bolt, Lightning Shield and the totem", rows_text="GT1-GT3",
        notes="GT1-GT3. The Healing Stream Totem 3909 is the unit's own summon (the Pull's forbid names it)."))
    U.append(Unit(
        cid="ra-crendus", folder="Crendus", name="Twilight-Watcher Crendus", entry=49006, guid=2565702, map=1, hp=29480, struct="boss_twilight_watcher_crendusAI", F=85, est=330, cw=3.5,
        title="Rares: Twilight-Watcher Crendus, Silithus: Fireball, Immolate, Fire Nova (W2, C1, C4, CR1-CR3)",
        spells=[sp_(20678, "CR1", "Fireball", 20, 40, 40, "`br:409`, `br:424-432`: a random 20-40 s, then 40 s"),
                sp_(20294, "CR2", "Immolate", 5, 25, 25, "`br:410`, `br:433-441`: a random 5-25 s, then 25 s"),
                sp_(23462, "CR3", "Fire Nova", 10, 15, 15, "`br:411`, `br:442-450`: a random 10-15 s, then 15 s")],
        samples=[(20294, 5, 25, "CR2", "si")], one_auras=[20294], evade_spells=[20678, 20294, 23462], evade_auras=[], evade_row="Crendus keeps no aura of its own", evade_note="",
        fight_text="Fireball, Immolate and Fire Nova", rows_text="CR1-CR3", notes="CR1-CR3. Rank 0, a 300-600 s respawn: never killed."))
    U.append(Unit(
        cid="ra-knight", folder="Wandering-Knight", name="The Wandering Knight", entry=49007, guid=2565697, map=0, hp=26070, struct="boss_the_wandering_knightAI", F=95, est=400, repull=True, repull_s=40,
        title="Rares: The Wandering Knight, Western Plaguelands: Cleave, Shield Block, Spellstone, the 10 % Enrage, again after the evade (W2, C1, C4, KN1-KN5)",
        spells=[sp_(26350, "KN1", "Cleave", 10, 20, 20, "`br:478`, `br:502-510`: a random 10-20 s, then 20 s"),
                sp_(12169, "KN2", "Shield Block", 5, 15, 15, "`br:479`, `br:511-519`: a random 5-15 s, then 15 s"),
                sp_(128, "KN3", "Spellstone", 20, 45, 45, "`br:480`, `br:520-528`: a random 20-45 s, then 45 s")],
        push=dict(kind="wire", x0=2607, x1=2606, pct="10 %", spell=28131, name="Enrage", row="KN4", repull_row="KN5"),
        evade_spells=[26350, 12169, 128, 28131], evade_auras=[28131], evade_row="KN5, `br:468-472`", evade_note=", KN5's reset", repull_row="KN5",
        fight_text="Cleave, Shield Block and Spellstone", rows_text="KN1-KN3", notes="KN1-KN5."))
    U.append(Unit(
        cid="ra-larsarius", folder="Larsarius", name="Crusader Larsarius", entry=49008, guid=2565698, map=0, hp=30954, struct="boss_crusader_larsariusAI", F=85, est=330, cw=2.5, low_one=True,
        title="Rares: Crusader Larsarius, Eastern Plaguelands: Devotion Aura, Holy Strike, Hammer of Justice, Holy Light, Hammer of Wrath, the evade (W2, C1, C4, LA1-LA5, LA7)",
        spells=[sp_(17284, "LA2", "Holy Strike", 8, 20, 20, "`br:556`, `br:599-607`: a random 8-20 s, then 20 s"),
                sp_(10308, "LA3", "Hammer of Justice", 10, 30, 30, "`br:557`, `br:608-616`: a random 10-30 s, then 30 s"),
                sp_(25292, "LA4", "Holy Light", 20, 40, 40, "`br:558`, `br:617-625`: a random 20-40 s, then 40 s")],
        unit_reads=[(2, "da", 10293, "LA1", "Devotion Aura 10293 is on the unit at a+2 (`br:554`, a triggered cast on itself at the pull, read as an aura)")],
        one_auras=[10308], evade_spells=[17284, 10308, 25292, 24239], evade_auras=[10293], evade_row="LA7, `br:545-549`", evade_note=", LA7's reset",
        fight_text="Devotion Aura, Holy Strike, Hammer of Justice, Holy Light and the Hammer of Wrath", rows_text="LA1-LA5",
        notes="LA1-LA5, LA7. LA5 judges the C++ as it stands."))
    U.append(Unit(
        cid="ra-kintozo", folder="Kintozo", name="Kin'Tozo", entry=80269, guid=2568713, map=0, hp=21987, struct="boss_kintozoAI", tol=14, F=95, est=400, repull=True, repull_s=40, no_regen=True,
        title="Rares: Kin'Tozo, Stranglethorn Vale: Enrage and Sunder Armor on their timers, the 20 % Enrage, again after the evade (W2, C1, C4, KT1-KT4)",
        spells=[sp_(12686, "KT1", "Enrage", 20, 45, 45, "`br:665`, `br:688-696`: a random 20-45 s, then 45 s"),
                sp_(11596, "KT2", "Sunder Armor", 10, 20, 20, "`br:666`, `br:697-705`: a random 10-20 s, then 20 s")],
        samples=[(11596, 10, 20, "KT2", "ss")], one_auras=[11596],
        push=dict(kind="wire", x0=4398, x1=4397, pct="20 %", spell=28131, name="Enrage", row="KT3", repull_row="KT4"),
        evade_spells=[12686, 11596, 28131], evade_auras=[28131], evade_row="KT4, `br:655-659`", evade_note=", KT4's reset", repull_row="KT4",
        fight_text="Enrage and Sunder Armor", rows_text="KT1, KT2", notes="KT1-KT4. Kin'Tozo wanders 5 yd and is found where it walks. Its template's regeneration is 0 (every other rare has 3): the Re-pull and the Restore fill it by `.modify hp`."))
    U.append(Unit(
        cid="ra-zareth", folder="Zareth", name="Zareth Terrorblade", entry=49009, guid=2565699, map=0, hp=27861, struct="boss_zareth_terrorbladeAI", F=95, est=330, cw=2,
        title="Rares: Zareth Terrorblade, Blasted Lands: Fire Shield, Evasion, Slice and Dice, Sweeping Strikes, Immolate, the evade (W2, C1, C4, ZA1, ZA3-ZA6, ZA8)",
        spells=[sp_(15087, "ZA3", "Evasion", 20, 45, 40, "`br:733`, `br:749-757`: a random 20-45 s, then 40 s"),
                sp_(6434, "ZA4", "Slice and Dice", 15, 30, 30, "`br:734`, `br:758-766`: a random 15-30 s, then 30 s"),
                sp_(12292, "ZA5", "Sweeping Strikes", 25, 45, 45, "`br:735`, `br:767-775`: a random 25-45 s, then 45 s"),
                sp_(20294, "ZA6", "Immolate", 5, 20, 20, "`br:736`, `br:776-787`: a random 5-20 s, then 20 s, at a random attacker")],
        unit_reads=[(2, "fs", 19626, "ZA1", "Fire Shield 19626 is on the unit at a+2 (`br:732`, `AddAura` at the pull: no wire line)")],
        samples=[(20294, 5, 20, "ZA6", "si")], one_auras=[20294], evade_spells=[15087, 6434, 12292, 20294], evade_auras=[19626], evade_row="ZA8, `br:722-726`", evade_note=", ZA8's reset",
        fight_text="Fire Shield, Evasion, Slice and Dice, Sweeping Strikes and Immolate", rows_text="ZA1, ZA3-ZA6", notes="ZA1, ZA3-ZA6, ZA8."))
    U.append(Unit(
        cid="ra-jalakar", folder="Jalakar", name="Jal'akar", entry=49010, guid=2565701, map=0, hp=22333, struct="boss_jalakarAI", F=75, est=380, repull=True, repull_s=40,
        title="Rares: Jal'akar, The Hinterlands: Thunder Clap, Knockback, Demoralizing Shout, the 15 % Enrage, again after the evade (W2, C1, C4, JA1-JA5)",
        spells=[sp_(11581, "JA1", "Thunder Clap", 5, 15, 15, "`br:815`, `br:839-847`: a random 5-15 s, then 15 s"),
                sp_(19813, "JA2", "Knockback", 10, 20, 20, "`br:816`, `br:848-856`: a random 10-20 s, then 20 s"),
                sp_(11556, "JA3", "Demoralizing Shout", 15, 35, 35, "`br:817`, `br:857-865`: a random 15-35 s, then 35 s")],
        samples=[(11556, 15, 35, "JA3", "sj")], one_auras=[11556],
        push=dict(kind="wire", x0=3350, x1=3349, pct="15 %", spell=28131, name="Enrage", row="JA4", repull_row="JA5"),
        evade_spells=[11581, 19813, 11556, 28131], evade_auras=[28131], evade_row="JA5, `br:805-809`", evade_note=", JA5's reset", repull_row="JA5",
        fight_text="Thunder Clap, Knockback and Demoralizing Shout", rows_text="JA1-JA3", knock=True,
        notes="JA1-JA5. Its Knockback throws One beyond its leash: the fight, the push and the re-pull hop One back onto it (SHEET D20)."))
    U.append(Unit(
        cid="ra-ashbeard", folder="Ashbeard", name="Explorer Ashbeard", entry=49011, guid=2565700, map=0, hp=19587, struct="boss_explorer_ashbeardAI", F=75, est=330, repull=True, repull_s=40,
        title="Rares: Explorer Ashbeard, Searing Gorge: Demoralizing Shout, the 15 % Enrage, again after the evade (W2, C1, C4, AB1-AB3)",
        spells=[sp_(11556, "AB1", "Demoralizing Shout", 15, 35, 35, "`br:893`, `br:915-923`: a random 15-35 s, then 35 s")],
        push=dict(kind="wire", x0=2939, x1=2938, pct="15 %", spell=28131, name="Enrage", row="AB2", repull_row="AB3"),
        evade_spells=[11556, 28131], evade_auras=[28131], evade_row="AB3, `br:883-887`", evade_note=", AB3's reset", repull_row="AB3",
        fight_text="Demoralizing Shout", rows_text="AB1", notes="AB1-AB3. NOT with sg-suntara and sg-suntara-lost."))
    U.append(Unit(
        cid="ra-molly", folder="Molly", name="M-0L1Y", entry=61498, guid=2576992, map=1, hp=3200, struct="mob_molly_winterveilAI", tol=14, F=55, est=270,
        title="Rares: M-0L1Y 'Weather Tracking Unit': Strike every 8 s, Overclock at 3 s and every 24 s, no spell list (W2, C4, MO1, MO2, MO4, MO8)",
        spells=[sp_(11976, "MO1", "Strike", 0, 0, 8, "`br:1013-1020`: at the first update with a victim, then every 8 s; read on its start line, as the hit waits for the next swing",
                    text="start 11976 by 61498"),
                sp_(46266, "MO2", "Overclock", 3, 3, 24, "`br:1023-1039`: at 3 s, then every 24 s", gap_marks=["g0"], rep_row="MO4")],
        extra_marks=[(20, "g0")],
        fight_checks=[F("spell %d by 61498" % sid, "wire", anchor="attack start by 61498 on player", after="pm", plus=0, within=55,
                        quote="MO8: no %s %d by M-0L1Y in a+0..a+55: its spell list 180181 is inert under the C++ AI (`SAI:82-83`; on a rows world R1 sets `spell_list_id` 0)" % (nm, sid))
                      for (sid, nm) in [(12553, "Shock"), (8398, "Frostbolt Volley")]],
        evade_spells=[11976, 46266], evade_auras=[46266], evade_row="MO7, `br:1003-1007`", evade_note="", fight_text="Strike and Overclock", rows_text="MO1, MO2, MO4, MO8",
        notes="MO1, MO2, MO4, MO8. M-0L1Y runs no SetInCombatWithZone."))
    return U


# ==== Mallon: the form change is its own series of steps
def mallon_steps(u):
    t27, t24, t25 = u.sp(27737), u.sp(24085), u.sp(25297)
    a = pull_acts(u, "pm", "a")
    a += [hold(2)] + swing_off("ss") + [A({"melee": False}, "the melee hold ends: the unit keeps One as its victim, he swings no more")]
    a += [hold(10, mk="g1"), hold(58)] + gps_probe("gpf")
    c = pull_checks(u, "pm", "a", "Pull") + [
        F("attack start by", "wire", after="pm", before="gpf", without=u.not_att,
          quote="Pull: no creature but %s attacks One from the pull to the end of the `.gps` probe (a hostile near the spot is named by this clause; One's own swing is no attacker)" % u.name),
        u.wire("pm", t27, 14, 2.5, "ML1: a Moonfire 27737 in a+14..a+16.5 (`br:250`, `br:285-293`: 15 s)", mn=1),
        u.wire("pm", t27, 4, 17.5, "ML2: the first 27737 in a+4..a+21.5 (the \"Wrath\" at the victim, 5-20 s, `br:251`, `br:294-302`: the id 27737 as it stands; this clause changes with the module fix)", mn=1),
        u.wire("pm", t27, 0, 58, "ML2: at least three 27737 lines in a..a+58 (the Moonfire at 15 s and the \"Wrath\" every 20 s; as the C++ stands)", mn=3)]
    c += gap_checks(t27, None, 21.5, ["pm", "g1"], "ML2", "no two 27737 lines more than 21.5 s apart (the \"Wrath\" every 20 s, `br:294-302`)")
    fight1 = Step("Pull and Fight", "Pull and Fight: the walk in, the pull, Moonfire and the Wrath in the first form (ML1, ML2)", a, c, timeout=int(58 * 1.3 + 150))
    pa = [mark("qp")] + melee_on() + melee_ready(u)
    g, pc = push_group(u, "x", 15091, 15090, [w(2.5)], [])
    pa += g
    pa += [hold_c("x1", 2.0, mk="q2")] + pickU(u) + npcinfo("dsp", "FALLBACK, a GM read: the unit's `.npc info` at about x1+3: its display") + [hold_c("x1", 13.5, mk="q13"), hold_c("x1", 14.0, mk="q14"), hold_c("x1", 16.5, mk="q16")]
    pa += [A({"melee": False}, "the melee hold ends")] + gps_probe("pz")
    pc += [F(t24, "wire", after="x0", before="x1", quote="ML3: no Transform Visual 24085 in x0..x1 (15091 is the lowest health at or above 50 %: the check is a strict float `<`)"),
           E(t24, "wire", after="x1", within=2.5, mn=1, quote="ML3: Transform Visual 24085 in x1..x1+2.5 after one point more (15090, below 50 %; a cast with a start, `br:259-270`)"),
           F(t27, "wire", after="q2", before="q13", quote="ML3: no 27737 in x1+2..x1+13.5 (the \"Wrath\" timer is cancelled at the change, `br:259-270`)"),
           E(t27, "wire", after="q14", before="q16", mn=1, quote="ML3: a 27737 in x1+14..x1+16.5 (the Moonfire rescheduled to 15 s, `br:259-270`)"),
           E("DisplayID: 18750 (", "chat", after="dsp", before="dspe", mn=1, quote="ML4: `.npc info` at about x1+3 shows display 18750 (`br:268`, `br:312-316`; the core prints `DisplayID: <current> (Native: <native>).`)")]
    hp1 = Step("HP push 1", "HP push 1: the unit to exactly 15091 (no form change), then one point below (15090): the form change (ML3, ML4)", pa, pc, timeout=200)
    pa2 = [hold_c("x1", 28.5, mk="h29"), hold_c("x1", 75.0, mk="h75")] + gps_probe("gq")
    pc2 = [E(t25, "wire", after="h29", before="h75", mn=1,
             quote="ML5: Healing Touch 25297 in x1+29..x1+75 (30-70 s after the mark, `br:266`, `br:303-311`, plus the cast wait of 3.5 s)")]
    ph2 = Step("Phase 2", "Phase 2: the second form's Healing Touch (ML5)", pa2, pc2, timeout=180)
    pa3 = [mark("qp2")] + melee_on() + melee_ready(u)
    between = pickU(u) + sel_auras("ay0", "the unit's own auras 3 s after the push to the edge: no Regrowth 27637 yet", u.name)
    after = [w(0.8)] + pickU(u) + sel_auras("ay1", "the unit's own auras about 2 s after the push below 10 %: Regrowth 27637", u.name)
    g, pc3 = push_group(u, "y", 3019, 3018, between, after)
    pa3 += g + [A({"melee": False}, "the melee hold ends")] + gps_probe("pz2")
    pc3 += [aura_premise_unit("ay0", "the unit"), aura_premise_unit("ay1", "the unit"),
            F("id: 27637 ", "chat", after="ay0", before="ay0e", quote="ML6: Regrowth 27637 is not on the unit at y0+3 (3019 is the lowest health at or above 10 %)", **sel_when("ay0")),
            E("id: 27637 ", "chat", after="ay1", before="ay1e", mn=1, quote="ML6: Regrowth 27637 is on the unit at y1+2 (3018, below 10 %; triggered, no wire line, `br:271-277`)", **sel_when("ay1"))]
    hp2 = Step("HP push 2", "HP push 2: the unit to exactly 3019 (no Regrowth), then one point below (3018): Regrowth (ML6)", pa3, pc3, timeout=200)
    ev = evade(u, extra_acts=npcinfo("dsp2", "FALLBACK, a GM read: the unit's `.npc info` at about e+9: its display, the native one again"),
               extra_checks=[E("DisplayID: 12237 (", "chat", after="dsp2", before="dsp2e", mn=1, quote="ML7: `.npc info` at about e+9 shows the native display 12237 again (`br:238-244`; the core prints `DisplayID: <current> (Native: <native>).`)")])
    ra = [hold(25)] + gps_probe("gr")
    rc = [u.wire("pm2", t27, 4, 17.5, "ML7: a 27737 in p+4..p+21.5 (the first form's \"Wrath\" timer again after the evade, `br:238-244`)", mn=1),
          u.nowire("pm2", t24, 0, 25, "ML7: no Transform Visual 24085 in p..p+25 (no push: the second form is not entered again by itself)")]
    rp = repull(u, ra, rc)
    return [fight1, hp1, ph2, hp2, ev, rp]


def card_of(u):
    if u.cid == "ra-mallon":
        mid = mallon_steps(u)
    else:
        mid = [fight(u)]
        if u.push:
            mid.append(push_step(u))
        mid.append(evade(u))
        if u.repull:
            pa, pc = repull_push(u)
            mid.append(repull(u, pa, pc))
    return finish(setup(u), mode_steps(u) + mid + [restore(u)])


# ==== header and render
HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-wboss-rares loaded: the twelve rares' scripts) and on a rows world (rows run: i3 / w1, the module not loaded, the rows of the rares' package applied). "
    "The world picks the mode; the card neither cleans nor switches it. The world proof is W2 (`.npc aiinfo`), judged by two steps: Mode C++ wants the unit's struct (a plain substring of the mangled class name) and Mode rows wants CreatureEventAI (and not the struct); "
    "each is expect-failed on the other mode's worlds (KNOWN FAILS: the mode steps only; no rows bridge, the rows must meet the C++). The rows package is not built yet, so on a rows world every clause but the Mode rows step, C1, C4 and the Setup premises is red until it lands. "
    "Plays like a player: the walk in, the pull and the fight are One's; GM only for the setup (`.gm`, `.god`, `.go` to the place, the pool), the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`), the pushes (`.damage` on the unit alone, never an area) and the evade (`.gm on`). "
    "Every other GM line is a FALLBACK, marked where it stands. The `.npc info`, `.npc aiinfo` and `.list auras` clauses follow the core's strings (`DisplayID: %u (Native: %u).`, `Health (base): %u. (max): %u. (current): %u.`, `AIName: %s (%s) ScriptName: %s`, `Target unit has %d auras:`, `id: %d eff: ...`). "
    "Every window hangs on the unit's own attack line (`anchor_on`) or on a mark set inside its own step; the only `wait_for`s are the pulls' `attack start by <entry> on player`, which both modes produce. "
    "C1 (the pull's `SetInCombatWithZone` error line on a C++ world) is read by `forbid_err` from the Setup, with no `world_noise` row: the module fix that drops the calls lands before the first C++ run; until it lands, a C++ run's Pull is red on that line (the module's red, not the card's). "
    "The module's defects judged as they stand: ML2 (the Wrath id) and LA5 (the Hammer of Wrath); the red clauses stay red until the module is fixed. "
    "No event, saved variable, world state, overlay or restart is touched: no \"alone on its world\". ")
LEAD = "Lead faction: One (Alliance): %s is hostile to both factions on contested ground. "
SETUP_WHY = ("the fixed cost of the run: one hop to the rare's spawn, the premises, the AI read, the pool and the hops to a fixed stand 26-34 yd off "
             "(a rare is one spawn at its own spot; its spot is read live, a wanderer is found where it walks)")
TRASH = ("keep", "none known: what the open check at each spot finds is not read yet; the Pull's forbid names any other attacker (the rare stands in the open on its own)")
NOT_WITH = {
    "ra-kargron": "NOT WITH: bp-grark and bp-grark-lost (their escort passes 121 yd from Kargron's spawn), and a second run of this card on the same world. ",
    "ra-ashbeard": "NOT WITH: sg-suntara and sg-suntara-lost (their escort passes 72 yd from Ashbeard's spawn), and a second run of this card on the same world. ",
}
NOT_WITH_DEFAULT = "NOT WITH: a second run of this card on the same world; the twelve cards may run together (each claims its own unit at its own spot). "
MAP0_NOTE = "Not between 02:00 and 03:00 on map 0 (event 152's map-0 console errors redden forbid_err): this card plays on map 0. "

CARDS = []


class Card:
    def __init__(self, u, steps):
        self.u = u
        self.cid, self.title, self.steps = u.cid, u.title, steps
        self.group = u.folder
        self.est = u.est
        self.timeout = timeout_of(self.est)
        self.trash, self.trash_why = TRASH[0], (u.trash_why or TRASH[1])
        self.setup_why = SETUP_WHY
        self.expect_fail = {}
        for w_ in CPP_WORLDS:
            self.expect_fail[w_] = [MODE_ROWS]
        for w_ in ROWS_WORLDS:
            self.expect_fail[w_] = [MODE_CPP]
        self.header = [
            LEAD % u.name + "Measures W2, C4%s and %s." % ("" if u.cid == "ra-molly" else ", C1", u.notes.split(". ")[0].rstrip(".")),
            NOT_WITH.get(u.cid, NOT_WITH_DEFAULT) + (MAP0_NOTE if u.map == 0 else ""),
            "WHAT THE RESTORE UNDOES: the rare evaded, alive and whole at home (no card kills a rare: the respawns of 5 min to 48 h are never started), the auras (`.unaura`), One's health pool (`.modify hp`, the value read in the Setup). "
            "What stays: god mode (the linter refuses `.god off` outside a card about One's death) and One a GM where the last fight left him, the stand after the evade or the unit's spot after a re-pull (a player there could pull the rare after the card); the slot reset at the teardown puts One's flags back, and every Setup starts with `.gm on`. ",
            "THE STAND is one of %d fixed points %d-%d yd off the spawn, each a literal `.go xyz` 0.5 yd above the floor the teleport-floor lint reads under it (a Lua-built hop 8 yd above the unit landed under the terrain or slid down a slope); "
            "they are tried in their order until One lands within %d yd of the stand's floor and %d yd of its point, at least %d yd from the unit's live `.gps`; One is out of combat there 2 s after GM off. "
            % ((len(u.stands),) + stand_span(u) + (STAND_FLOOR, STAND_SLIP, STAND_RMIN)) +
            "THE EVADE is `.gm on` on One: the unit loses its only target and walks home; One hops to the stand, still a GM. ",
            "TIMES: every window of the Pull and Fight is counted from the unit's own attack line `a` (the first update with a victim is that moment), each C++ time T in a+T-1 .. a+T+1.5, a random first timer lo-hi in a+lo-1 .. a+hi+1.5, a repeat R as a gap of R-1 .. R+1.5 between two lines; "
            "a unit with cast-time spells widens each upper edge by its longest cast time. Fire Shield (`AddAura`) sends no cast packet; Devotion Aura, Claw Cover and Regrowth are triggered casts whose wire line the card does not rely on: all four are read by `.list auras`. "
            "One presses the attack only in reach of the unit (from the stand it starts nothing). One's swing stops at a+2 (every push stops it again; a spell-form `.damage` before each push group makes the unit his victim without his melee): the unit keeps One as its victim and the pushes are its only damage. ",
            "Not played: the reading-only, unforced or two-player rows of the SHEET, the module's startup line, the conf and the data rows. About %.1f min." % (u.est / 60.0)]
        if u.knock:
            self.header.insert(-1, "THE KNOCK WATCH: every poll of the fight, the HP push and the re-pull runs trtkb() first. " + KNOCK_HOP + ". "
                                   "Its Knockback is judged as it comes; a hop only puts One where the unit stands (One's combat stops at the teleport and the unit "
                                   "attacks him again: the windows hang on its first attack line). ")
        if u.camps:
            self.header.insert(-1, "THE PATROLLER: the Setup kills %s before the hop to the unit (`.go creature` to its live spot, a pick by name, `.die`); the Restore leaves it "
                                   "to its own respawn of 600 s. " % " and ".join("the %s %d" % (cn, cg) for (cg, cn) in u.camps))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Rares/ra_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Rares/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    for h in [HEADER_WORLD] + c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append("trash_why = %s" % jstr(c.trash_why))
    L.append("setup_reason = %s" % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = %d" % (1 if c.cid in ("ra-crendus", "ra-grugthok", "ra-mallon", "ra-molly", "ra-tarangos") else 0))
    L.append("instanced = false")
    L.append('module = "mod-wboss-rares"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "ra"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Rares"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-wboss-rares/",')
    L.append("]")
    L.append('dungeon = "Rares"')
    L.append("depends = [")
    for d in ["core:modules/mod-wboss-rares/", "trt:crates/trt/"]:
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
    for st in c.steps:
        flat = []
        for (d, cm) in st.actions:
            if "then_mark" in d:
                mk = d.pop("then_mark")
                flat += [(d, cm), ({"mark": mk}, "the hold's moment as a plain mark (no lead): the windows after it start here")]
            else:
                flat.append((d, cm))
        st.actions = flat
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
    for u in units():
        CARDS.append(Card(u, card_of(u)))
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
