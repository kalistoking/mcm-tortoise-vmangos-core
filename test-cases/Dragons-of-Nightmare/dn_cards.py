import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATED_BY = "core:test-cases/Dragons-of-Nightmare/dn_cards.py"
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


def pick(name, every=1, mx=8, big=False):
    """Select a unit as a player: re-pick by name until it is the target (a corpse of that name is picked too).
    big: the dragon is accepted by its name or as the 300000+ health non-player unit (the first accepted dragon's guid is remembered
    when the client has UnitGUID); trtpick does one selection action per call (last target, last enemy, by name, nearest enemy), so a
    selection lands before it is read and no name cache is required."""
    n = esc(name)
    if not big:
        return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                     every=every, mx=mx)
    return until("return trtpick('%s')" % n, every=every, mx=mx)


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



GM_OFF = [say(".gm off", "One is a player again: the walk in, the pull and the fight are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.list auras`, `.unaura`, `.modify hp` and `.gps` take the server's selection, One")
CLEAR = lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")
FACE = A({"face": "target"}, "a player turns to the unit he has selected before he swings")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var` (a clock global; never reached while it is nil, then the maximum ends the hold)."""
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def aiinfo_read(what, tag="ai"):
    """`.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation, waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtAi = nil return 'rk ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, row_note, tag="ai"):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI) or %s (the rows world: %s); neither, and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def npcinfo(tag, c):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtNi = nil return 'rk ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def hp_read(tag, c):
    """`.npc info` on the selected unit for its exact health (trtHx, trtHc from the `Health (base) ... (max): M. (current): C.` line); the reply waited
    for by an `until` on the parse itself (at most 20 s), never a `wait_for`."""
    return [lua("trtHc = nil trtHx = nil return 'rk %s armed'" % tag), mark(tag), say(".npc info", c), until("return trtHc ~= nil", every=0.25, mx=80, c="the `.npc info` health line, up to 20 s"),
            w(0.5), mark(tag + "e")]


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

# ==== Dragons of Nightmare pieces
CPP_WORLDS = ["i1", "i2", "w2", "local"]  # a C++ world (local: any other server, taken as a C++ world as before)
ROWS_WORLDS = ["i3", "w1"]  # a rows world: the module not loaded, the rows applied
MODE_WORLD = "World"
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLASSES = ["boss_ysondreAI", "boss_lethonAI", "boss_emerissAI", "boss_taerarAI", "CreatureEventAI"]
DRAGON_HP = 832750
FOG, DRUID, SHADE, TSHADE = 15224, 15260, 15261, 15302
# The four spawns: guid -> map, and the side the stand lies on (a unit vector from the dragon's live spot). The side is a lab point (SHEET 7.7):
# the stand lies 35 yd from the dragon's live spot, one hop at the dragon's own z + 8 (a short fall, god mode); the SIDE is tried first, then the
# other compass sides in turn until a landing is level (the Setup's side loop).
MAPS = {52350: 0, 52359: 1, 52364: 0, 52357: 1}
SIDE = {52350: (-1, 0), 52359: (-1, 0), 52364: (-1, 0), 52357: (-1, 0)}
STAND_DIST = 35
STAND_RINGS = [35, 31, 28]  # the stand's rings, outer first: every side of a ring is tried before the next, nearer ring (Lethon's raised bough has no level ground at 35 yd)
STAND_RMIN = 27  # a landing nearer the dragon than this (a fall that slid inward) is not a stand: aggro is about 23 yd (detection 20, three levels) plus both bounding radii
STAND_DZ = 6  # a landing more than this above or below the dragon is a slope: the melee walk stops short of the aggro in 3D, and a knockback throws One downhill
# the eight compass sides, west first and then round; each guid's list starts at its SIDE, the next one tried when a landing is not level
COMPASS = [(-1, 0), (-0.7071, 0.7071), (0, 1), (0.7071, 0.7071), (1, 0), (0.7071, -0.7071), (0, -1), (-0.7071, -0.7071)]
# home distance: within 5 yd of the spot read in the Setup; the Duskwood dragon walks a 17-point path (312 yd, about 130 s a loop): its home is the
# path itself (the evade's home move goes to the last reached waypoint on it, then the loop), so home is within 5 yd of the path's segments
HOME_TOL = {52350: 5, 52359: 5, 52364: 5, 52357: 5}
# a spot whose dragon walks a path: its points (x, y; `creature_movement` id 52364, points 1-17, a loop). A stand on the fixed side can lie on the path
# (w1-20261123-045253: the west stand 35 yd off the live spot was the path's point 3, and Emeriss walked onto One). At such a spot the side loop tries
# its candidates by their distance from the path, farthest first: from every point of the loop one candidate lies at least 28.8 yd off it
PATHS = {52364: [(-10432, -397.8), (-10446.3, -408.5), (-10467.4, -402.6), (-10501.2, -405.0), (-10504, -414.7), (-10505.4, -424.0), (-10506.5, -429.9),
                 (-10506.9, -447.3), (-10510, -460.4), (-10507.3, -489.4), (-10495.8, -496.4), (-10474.3, -497.7), (-10458.5, -491.8), (-10444.1, -472.5),
                 (-10439, -457.2), (-10435.4, -426.3), (-10436.2, -405.8)]}
# the hostile spawns near a dragon's spot, killed in the Setup (`.die`, a GM act): spot guid -> camps, each (the guid hopped to, the names killed there).
# At a hop every live unit of those names within 30 yd dies (a camp of several spawns is one hop). Taerar's ledge at 52357 (`tw_world_creature.sql`):
# - the Dreamstalker 12498 (guid 34181, respawn 600 s) 8 yd from where Summon Player 24776 or a knockback lands One below the ledge;
# - the Phantim 5314 (guid 33284, respawn 5400 s), which walks a path at the slope's foot (i2-20261123-044300: it attacked One at y1+84);
# - the Emeraldon camp 12474/12475/12476 (guids 33212, 33213, 33244 within 3 yd, a random entry each, respawn 1800 s): its Oracle joined the
#   same run and healed Taerar (20664, +929 every 3 s), which lifted him off the z push's edge; its Tree Warder attacked One on w1-20261123-044526;
# - the other Emeraldon camps of the same kind the fight reaches: a knockback or the Roar's fear throws One down the slope (to 3239 -3660 z 125 north,
#   3170 -3767 z 123 west on i1-20261123-083127), so every camp within 45 yd of a point One stood on after the stand in the fourteen runs to
#   2026-11-23 is killed: 33211 (33227, 33242; 13 yd, it joined that run and its Oracle healed Taerar off the z edge), 33214 (33215, 33246; 29 yd)
#   and 33230 (33231, 33245; 40 yd). No other hostile spawn stands within 45 yd of those points (`tw_world_creature.sql`, map 1)
EMERALDON = ["Emeraldon Oracle", "Emeraldon Boughguard", "Emeraldon Tree Warder"]
# Feralas (52359, `tw_world_creature.sql`, map 1): the three Jademir camps of one spawn each within 25 yd of the stand (guids 51246 at 2 yd of where One stood,
# 51290, 51267; a random entry of 5317 Oracle, 5319 Tree Warder, 5320 Boughguard; all three joined the fight in dn-taerar-20261218-173052) and the two
# walkers that reached One later in that run: Lethlas 5312 (guid 51233, a waypoint path west of the dragon) and the Dreamroarer 12497 (guid 51341);
# `.go creature` follows a live unit, so a walker is found where it is.
JADEMIR = ["Jademir Oracle", "Jademir Tree Warder", "Jademir Boughguard"]
CAMPS = {52357: [(34181, ["Dreamstalker"]), (33284, ["Phantim"]), (33213, EMERALDON), (33211, EMERALDON), (33214, EMERALDON), (33230, EMERALDON)],
         52359: [(51246, JADEMIR), (51290, JADEMIR), (51267, JADEMIR), (51233, ["Lethlas"]), (51341, ["Dreamroarer"])]}
AURAS = [25042, 25040, 24818, 24928, 16247, 24811, 25043, 24906, 24910]  # what the fights leave on One (the `.unaura`s)
MISS_WORDS = ["Miss", "Resist", "Dodge", "Parry", "Block", "Evade", "Immune", "Deflect", "Absorb", "Reflect"]


def lua_str_table(items):
    return "{ " + ", ".join("'%s'" % i for i in items) + " }"


def lua_block(d):
    """The card's Lua helpers, one chunk. d: the dragon (name, yells, add_names)."""
    chain = ""
    for i, (k, sub) in enumerate(d.yells):
        chain += ("if " if i == 0 else "elseif ") + "string.find(lm, '%s', 1, true) then k = '%s' " % (sub, k)
    chain += "end "
    sm = "{ " + ", ".join("[%d] = %d" % (g, m) for g, m in MAPS.items()) + " }"
    sl = "{ " + ", ".join("[%d] = { %s }" % (g, ", ".join("{ %g, %g }" % (round(r * v[0], 1), round(r * v[1], 1)) for r in STAND_RINGS
                                                          for v in COMPASS[COMPASS.index(SIDE[g]):] + COMPASS[:COMPASS.index(SIDE[g])])) for g in MAPS) + " }"
    ht = "{ " + ", ".join("[%d] = %d" % (g, t) for g, t in HOME_TOL.items()) + " }"
    pp = "{ " + ", ".join("[%d] = { %s }" % (g, ", ".join("{ %g, %g }" % p for p in pts)) for g, pts in PATHS.items()) + " }"
    nadd = len(d.add_names)
    return (
        "trtYl = {} trtDie = {} trtC = {} trtGX = nil trtGY = nil trtGZ = nil trtNi = nil trtAi = nil trtSwing = nil trtA = nil trtArm = false "
        "trtBX = nil trtBY = nil trtBZ = nil trtSL = nil trtSI = 0 trtSS = 0 trtST = nil trtDZ = nil trtLv = false trtSX = nil trtSY = nil trtSZ = nil trtSM = nil trtHD = 5 trtHm = false trtF = nil trtHT = nil trtPK = nil trtPI = 0 "
        "trtAd = 0 trtAS = 0 trtAQ = 0 trtAI = 1 trtAN = " + lua_str_table(d.add_names) + " trtD = nil trtHP0 = nil trtHc = nil trtHx = nil trtEnt = nil trtUF = nil trtCls = nil "
        "trtCL = " + lua_str_table(CLASSES) + " "
        "trtPP = " + pp + " trtDG = nil "
        # the record: the dragon's yells (a yell, a say and an emote are all listened to, the text decides the key), the `.gps` parse, the replies of `.npc info`
        # (Entry, Unit Flags, the health line) and `.npc aiinfo` (the class), the "X dies." lines, the player's swing state and the pull's clock
        "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
        "for _, e in ipairs({ 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_RAID_BOSS_EMOTE', 'CHAT_MSG_SYSTEM', "
        "'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'PLAYER_REGEN_DISABLED' }) do trtW:RegisterEvent(e) end "
        "trtW:SetScript('OnEvent', function() "
        "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
        "elseif event == 'PLAYER_REGEN_DISABLED' then if trtArm and not trtA then trtA = GetTime() trtArm = false end else "
        "local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
        "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
        "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
        "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
        "local _, _, en = string.find(m, 'Entry: (%d+)') if en then trtEnt = tonumber(en) end "
        "local _, _, uf = string.find(m, 'Unit Flags: (%d+)') if uf then trtUF = tonumber(uf) end "
        "for _, c in ipairs(trtCL) do if string.find(m, c, 1, true) then trtCls = c end end "
        # the health from `Health (base): B. (max): M. (current): C.`, anchored on `Health`: the `Mana (base) ...` line after it would overwrite the read
        "local _, _, hx, hc = string.find(m, 'Health %(base%): %d+%. %(max%): (%d+)%. %(current%): (%d+)') if hc then trtHx = tonumber(hx) trtHc = tonumber(hc) end "
        "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(m, '^(.+) dies%.') "
        "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 end "
        "else local lm = string.lower(m) local k = nil " + chain +
        "if k then table.insert(trtYl, { GetTime(), k, event }) end end end end) end "
        "trtYl = {} trtDie = {} return 'dn watch' end "
        # the texts of key k heard between lo and hi seconds after the clock `base` (default: the pull's clock trtA; -1 when the clock was never set, never a silent zero)
        "function trtcnt(k, lo, hi, base) base = base or trtA if not base then return -1 end local n = 0 for i = 1, table.getn(trtYl) do local r = trtYl[i] "
        "if r[2] == k then local d = r[1] - base if d >= lo and d <= hi then n = n + 1 end end end return n end "
        "function trtunit(n) if not trtking(n, true) then return 'dn unit=wrong ' .. tostring(UnitName('target')) end "
        "if UnitHealth('target') <= 0 then return 'dn unit=dead' end return 'dn unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
        "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
        # the dragon the client has selected: by its own name (live unless the caller accepts a corpse) or as the 300000+ health non-player unit
        # (by-name names the client cache frames by the guid's entry, which the shuffled spawn row need not match the creature's own). The first
        # accepted dragon's guid is remembered in trtDG when the client has UnitGUID, and later big-unit accepts must match it; without UnitGUID
        # the big-unit clause takes an unnamed unit or one named as the card dragon, never another dragon's name
        "function trtking(n, dead) if not UnitExists('target') then return false end local u = UnitName('target') local h = UnitHealth('target') "
        "if u == n and (dead or h > 0) then if trtDG == nil and UnitGUID then trtDG = UnitGUID('target') end return true end "
        "if h <= 0 or UnitIsPlayer('target') or UnitHealthMax('target') < 300000 then return false end "
        "if UnitGUID then local g = UnitGUID('target') if trtDG then return g == trtDG end if u ~= nil and u ~= n then return false end trtDG = g return true end "
        "return u == nil or u == n end "
        # one selection action a call (a selection lands a frame later, so the next call reads it and returns true): 0 last target,
        # 1 last enemy, 2 by name, 3 nearest enemy; never a self-pick here (the card's self_stop/clear steps do that). A pick that
        # holds the dragon resets the cycle to 0: the card's self-pick, made while the dragon was selected, stamped it into the
        # last-target pair (SetSelection), so the next acquisition gets it back at once even when the adds are the nearer TAB pool
        # and the dragon is unnamed in the client's name cache (a later self-pick left the cycle at by-name, then nearest chose a
        # Demented Druid, `.npc info` read One and the push was never sent)
        "function trtpick(n, dead) if trtking(n, dead) then trtPK = 0 return true end local k = math.mod(trtPK or 0, 4) trtPK = (trtPK or 0) + 1 "
        "if k == 0 then TargetLastTarget() elseif k == 1 then TargetLastEnemy() elseif k == 2 then TargetByName(n, true) else TargetNearestEnemy() end return false end "
        "function trtback() if not trtking('" + d.name + "') then if not trtpick('" + d.name + "') then return false end end "
        "if CheckInteractDistance('target', 3) then return true end return false end "
        # the stand: 35 yd from the dragon's live spot (its `.gps`, read with the dragon selected) on the side of the guid that was found, then the nearer rings; the spot itself is the Evade's home
        "function trtstand() if not (trtGX and trtGY and trtGZ and trtF) then return 'dn stand=noread' end local sl = " + sl + " local sm = " + sm + " local ht = " + ht + " "
        "trtBX = trtGX trtBY = trtGY trtBZ = trtGZ trtSL = sl[trtF] trtSI = 0 trtSS = 0 trtLv = false trtDZ = nil trtSR = nil trtSX = nil trtSM = sm[trtF] trtHD = ht[trtF] "
        # a spot whose dragon walks a path (PATHS): each candidate gets its distance from the path's nearest segment (the loop closed), and the list is
        # sorted farthest first; the line says the best distance (Lua 5.0: math.mod, table.insert, table.sort)
        "local p = trtPP[trtF] if not p then return 'dn stand=set' end local n = table.getn(p) local t = {} "
        "for k = 1, table.getn(trtSL) do local v = trtSL[k] local x = trtBX + v[1] local y = trtBY + v[2] local b = 1000000 "
        "for i = 1, n do local a = p[i] local c = p[math.mod(i, n) + 1] local dx = c[1] - a[1] local dy = c[2] - a[2] "
        "local u = ((x - a[1]) * dx + (y - a[2]) * dy) / (dx * dx + dy * dy) if u < 0 then u = 0 elseif u > 1 then u = 1 end "
        "local e = math.sqrt((x - a[1] - u * dx) ^ 2 + (y - a[2] - u * dy) ^ 2) if e < b then b = e end end table.insert(t, { v[1], v[2], b }) end "
        "table.sort(t, function(m, o) return m[3] > o[3] end) trtSL = t return 'dn stand=path c=' .. string.format('%.1f', t[1][3]) end "
        # the side loop, one state a tick: the hop to the next side (every side at 35 yd, then at 31 and 28; the dragon's z + 8), 3.5 s for the fall, One picked, his `.gps`,
        # its z against the dragon's and its distance; a landing within STAND_DZ of the dragon's z and no nearer than STAND_RMIN is the stand, and the stand becomes that
        # landing (a fall onto a slope slides: the later hops and the reach test go to where One stood, not to the hop's point); else the next side; the list run out,
        # the last side stays and the line says lv=no
        "function trtside() if trtSS == 0 then trtSI = trtSI + 1 local v = trtSL[trtSI] if not v then trtSI = trtSI - 1 return true end "
        "trtSX = trtBX + v[1] trtSY = trtBY + v[2] trtSZ = trtBZ + 8 "
        "SendChatMessage(string.format('.go xyz %.1f %.1f %.1f %d', trtSX, trtSY, trtSZ, trtSM), 'SAY') trtST = GetTime() trtSS = 1 return false end "
        "if trtSS == 1 then if GetTime() - trtST < 3.5 then return false end TargetUnit('player') trtSS = 2 return false end "
        "if trtSS == 2 then trtGX = nil trtGY = nil trtGZ = nil SendChatMessage('.gps', 'SAY') trtST = GetTime() trtSS = 3 return false end "
        "if not trtGZ then if GetTime() - trtST > 4 then trtSS = 2 end return false end "
        "trtDZ = trtGZ - trtBZ trtSR = math.sqrt((trtGX - trtBX) ^ 2 + (trtGY - trtBY) ^ 2) "
        "if math.abs(trtDZ) <= " + str(STAND_DZ) + " and trtSR >= " + str(STAND_RMIN) + " then trtLv = true trtSX = trtGX trtSY = trtGY trtSZ = trtGZ + 1 return true end trtSS = 0 return false end "
        "function trtgostand() if not trtSX then return 'dn go=none' end SendChatMessage(string.format('.go xyz %.1f %.1f %.1f %d', trtSX, trtSY, trtSZ, trtSM), 'SAY') return 'dn go=sent' end "
        # the dragon is home: its `.gps` (the dragon is the selection) within trtHD yd of the spot read in the Setup, or, at a spot with a path
        # (PATHS), within trtHD yd of the path's nearest segment (the loop closed); one `.gps` a tick, read on the next
        "function trthome() if not trtking('" + d.name + "') then if not trtpick('" + d.name + "') then return false end end "
        "if trtGX and trtBX then local d = math.sqrt((trtGX - trtBX) ^ 2 + (trtGY - trtBY) ^ 2) local p = trtPP[trtF] "
        "if p then local n = table.getn(p) d = 1000000 for i = 1, n do local a = p[i] local c = p[math.mod(i, n) + 1] local dx = c[1] - a[1] local dy = c[2] - a[2] "
        "local u = ((trtGX - a[1]) * dx + (trtGY - a[2]) * dy) / (dx * dx + dy * dy) if u < 0 then u = 0 elseif u > 1 then u = 1 end "
        "local e = math.sqrt((trtGX - a[1] - u * dx) ^ 2 + (trtGY - a[2] - u * dy) ^ 2) if e < d then d = e end end end "
        "trtGX = nil if d <= trtHD then trtHm = true return true end end "
        "SendChatMessage('.gps', 'SAY') return false end "
        # the Restore's loop: an add left in reach picked by name one tick, killed the next; three picks in a row that find none end a name's turn; at most 16 kills
        "function trtadd() if trtAd >= 16 then return true end if trtAS == 1 then trtAS = 0 local n = trtAN[trtAI] "
        "if UnitExists('target') and UnitName('target') == n and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') trtAd = trtAd + 1 trtAQ = 0 return false end "
        "trtAQ = trtAQ + 1 if trtAQ >= 3 then trtAQ = 0 trtAI = trtAI + 1 if trtAI > " + str(nadd) + " then return true end end return false end "
        "TargetByName(trtAN[trtAI], true) trtAS = 1 return false end "
        "return 'dn helpers'")


def lua_spots():
    return ("trtSE = {} trtVr = {} trtSN = nil trtF = nil trtHT = nil trtPK = nil trtPI = 0 trtEnt = nil trtCls = nil trtNi = nil trtAi = nil trtHc = nil trtHx = nil "
            "trtCL = " + lua_str_table(CLASSES) + " "
            "function trtwatch() if not trtW then trtW = CreateFrame('Frame') trtW:RegisterEvent('CHAT_MSG_SYSTEM') "
            "trtW:SetScript('OnEvent', function() local m = tostring(arg1) "
            "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
            "local _, _, en = string.find(m, 'Entry: (%d+)') if en then trtEnt = tonumber(en) end "
            # `.variable <index>`: "Variable I value is V", or "Not found variable I" (kept as 0: the spawn keeps its own entry, `ed:240-246`)
            "local _, _, vi, vv = string.find(m, 'Variable (%d+) value is (%d+)') if vi then trtVr[tonumber(vi)] = tonumber(vv) end "
            "local _, _, vn = string.find(m, 'Not found variable (%d+)') if vn then trtVr[tonumber(vn)] = 0 end "
            "for _, c in ipairs(trtCL) do if string.find(m, c, 1, true) then trtCls = c end end "
            "local _, _, hx, hc = string.find(m, 'Health %(base%): %d+%. %(max%): (%d+)%. %(current%): (%d+)') if hc then trtHx = tonumber(hx) trtHc = tonumber(hc) end "
            "end) end return 'dn watch' end return 'dn helpers'")


PATROL = {52364}  # the Duskwood spawn walks a 17-point path ~110 yd across: a hop meets the dragon anywhere on it, so the loop waits a whole round (90 s) and takes it at any range


def locate_until(guid, names):
    """One hop of the locate loop: `.go creature <guid>`, 6 s for the units to load, then picks that alternate between a name (the names in turn) and the nearest foe (a frame late, then re-read; a dragon whose name the client has not resolved yet, the first time it is seen, is no name match: it is taken as the big unit, 300000+ health, within 30 yd), 32 picks (16 s: the client can need a moment to list a unit it was just sent, the first picks miss it); true when a name matches (trtF = the guid,
    trtSN = the name) or when the picks are used up; a hop that found it ends every later hop at once. names: the dragon names that count (one on a dragon card, four on dn-spots)."""
    nm = lua_str_table(names)
    return until(
        "if trtF then return true end local nm = " + nm + " "
        "if not trtHT then ClearTarget() trtHT = GetTime() trtPI = 0 SendChatMessage('.go creature %d', 'SAY') return false end "
        "if GetTime() - trtHT < 6 then return false end "
        "if trtPK then trtPK = nil if UnitExists('target') then for i = 1, table.getn(nm) do if UnitName('target') == nm[i] then trtF = %d trtSN = nm[i] end end "
        "if not trtF and UnitHealthMax('target') >= 300000 and %s then trtF = %d trtSN = tostring(UnitName('target')) end end end "
        "if trtF then return true end if trtPI >= %d then trtHT = nil return true end "
        "trtPI = trtPI + 1 if math.mod(trtPI, 2) == 0 then TargetNearestEnemy() else TargetByName(nm[math.mod(math.floor(trtPI / 2), table.getn(nm)) + 1], true) end trtPK = 1 return false" % (guid, guid, "true" if guid in PATROL else "CheckInteractDistance('target', 4)", guid, 180 if guid in PATROL else 32),
        every=0.5, mx=(200 if guid in PATROL else 60), c="the locate loop, one hop: `.go creature %d`, 6 s, then the dragon picked by name (a frame late); a hop that finds it ends the loop (setup_reason)" % guid)


def camp_kill():
    """The camps near the found spot (CAMPS) are killed, one hop each: `.go creature <guid>`, 6 s for the units to load, then picks that alternate
    between a name of the camp (in turn) and the nearest foe (a corpse of the name can be picked first); a pick that is alive, of a camp name and within
    30 yd (CheckInteractDistance 4) gets `.die`; a run of misses (twice the names, plus two) ends the camp. Then the hop back to the dragon's spawn and
    6 s; at a spot with no camp nothing is sent. trtDS ends as killed (at least one `.die`), gone (none alive) or none (no camp); trtDR lists the kills."""
    cp = "{ " + ", ".join("[%d] = { %s }" % (sg, ", ".join("{ %d, %s }" % (cg, lua_str_table(cn)) for cg, cn in camps)) for sg, camps in CAMPS.items()) + " }"
    where = "; ".join("%d: %s" % (sg, ", ".join("%s at %d" % ("/".join(cn), cg) for cg, cn in camps)) for sg, camps in CAMPS.items())
    return [lua("trtDS = nil trtDT = nil trtDK = nil trtDI = 0 trtDM = 0 trtDC = 1 trtDN = 0 trtDR = '' trtDB = nil trtCP = " + cp + " return 'dn ds armed'", "the camp loop is armed"),
            until("if trtDS then return true end local cl = trtCP[trtF] if not cl then trtDS = 'none' return true end "
                  "local c = cl[trtDC] if not c then if trtDN > 0 then trtDS = 'killed' else trtDS = 'gone' end return true end local nm = c[2] local nn = table.getn(nm) "
                  "if not trtDT then ClearTarget() trtDT = GetTime() trtDI = 0 trtDM = 0 trtDK = nil SendChatMessage('.go creature ' .. c[1], 'SAY') return false end "
                  "if GetTime() - trtDT < 6 then return false end "
                  "if trtDK then trtDK = nil local hit = false if UnitExists('target') and UnitHealth('target') > 0 and CheckInteractDistance('target', 4) then "
                  "for i = 1, nn do if UnitName('target') == nm[i] then hit = true end end end "
                  "if hit then trtDR = trtDR .. ' ' .. c[1] .. ':' .. UnitName('target') SendChatMessage('.die', 'SAY') trtDN = trtDN + 1 trtDM = 0 return false end "
                  "trtDM = trtDM + 1 if trtDM >= 2 * nn + 2 then trtDC = trtDC + 1 trtDT = nil return false end end "
                  "trtDI = trtDI + 1 if math.mod(trtDI, 2) == 0 then TargetNearestEnemy() else TargetByName(nm[math.mod(math.floor(trtDI / 2), nn) + 1], true) end "
                  "trtDK = 1 return false",
                  every=0.5, mx=360,
                  c="FALLBACK, setup: the camps near the found spot (%s) are killed, one unit at a time by `.die` (a GM act): `.go creature` to each camp, 6 s, "
                    "then picks by name and nearest foe, `.die` on a live one of the camp's names within 30 yd, a run of misses ends the camp; nothing at the other spots; at most 180 s" % where),
            w(1),
            lua("if trtDT or trtDC > 1 then trtDB = GetTime() SendChatMessage('.go creature ' .. trtF, 'SAY') return 'dn ds back' end return 'dn ds stay'",
                "FALLBACK, setup: the hop back to the dragon's spawn (only after a hop to a camp)"),
            until("return trtDB == nil or GetTime() - trtDB >= 6", every=0.5, mx=20, c="6 s for the units to load after the hop back"),
            mark("ds"), lua("return 'dn ds=' .. tostring(trtDS) .. ' end'", "the camps' state: killed, gone or none"), w(0.5),
            lua("return 'dn dr' .. tostring(trtDR)", "a record, not judged: each kill's camp guid and name"), w(0.5), mark("dse")]


def hold(secs, mk=None, every=0.25):
    return hold_until("trtA", secs, every=every, mk=mk, c="a+%g" % secs)


def hold_c(var, secs, mk=None, every=0.25):
    return hold_until("trtC." + var, secs, every=every, mk=mk, c="%s+%g" % (var, secs))


def aura_premise_unit(tag, who):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on %s answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged" % who)


def boss_auras(tag, what):
    """`.list auras` on the selected unit (no self-pick): marks `tag` .. `tag`e."""
    return [mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def sel_auras(tag, what, name):
    """`.list auras` on the selected unit, with a Lua line inside the window saying whether the client's target is `name`. With no
    selection the server's `.list auras` falls back to One himself, so a clause on this read is guarded by `sel_when(tag)`: a lost pick
    makes it n/a, never a pass read off One's own auras."""
    n = esc(name)
    return [mark(tag), lua("return 'dn %s sel=' .. ((UnitName('target') == '%s') and 'yes' or 'no') .. ' end'" % (tag, n),
                           "the read names its unit: the client's target is %s (the server's selection follows it)" % name),
            say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def sel_when(tag):
    return {"when": ["dn %s sel=yes end" % tag], "when_log": "lua"}


def self_stop():
    """A swing the Attack press could not end goes off by the self-pick. The press is refused by One's own state while he is stunned or asleep
    (the fogs' Sleep 24778 holds him for most of the fight, Draw Spirit 24811 for 5 s), so pressing again cannot stop it; a friendly selection
    ends the client's attack (`CMSG_ATTACKSTOP`) whatever his state (the `.list auras` self-picks did, stunned, on the C++ w2 run of
    2026-11-23 09:43:54). Nothing is sent while the swing is off."""
    return until("if trtSwing then TargetUnit('player') end return not trtSwing", every=0.25, mx=8,
                 c="a swing still on goes off by the self-pick: a friendly selection ends the attack even while One is stunned or asleep, where the Attack press is refused; at most 2 s, at once when the swing is off")


def swing_off(mk_, name):
    """A `.damage` push starts One's swing on the server; it is stopped again 0.4 s later, before his first swing lands (about 1.3 s after the push).
    A stunned or sleeping One's press is refused, so a swing still on goes off by the self-pick, and the dragon is picked again for the next push."""
    n = esc(name)
    return [w(0.4), lua("if trtSwing then AttackTarget() return 'dn %s sw stop' end return 'dn %s sw none'" % (mk_, mk_),
                        "the push started One's swing on the server; it goes off again before his first swing lands"),
            w(0.5), self_stop(),
            until("return trtpick('%s', true)" % n, every=0.25, mx=16,
                  c="the dragon is the selection again (one action a call: last target, last enemy, by name, nearest foe; a corpse of the name counts for the swing stop; at once when the self-pick was not needed): the next push and read take it")]


def wsay(text, c):
    """A GM line whispered to One himself: the client sends no SAY while its player is dead, and the server parses a whispered command the same way."""
    return lua("SendChatMessage('%s', 'WHISPER', nil, UnitName('player')) return 'dn w sent %s'" % (text, text), c)


def dead_auras(tag, what):
    """`.list auras` on the selected unit while One is dead (whispered): marks `tag` .. `tag`e."""
    return [mark(tag), wsay(".list auras", "FALLBACK, a GM read: %s (whispered: One is dead)" % what), w(2), mark(tag + "e")]


def dead_sel_auras(tag, what, name):
    """sel_auras while One is dead: the read is whispered."""
    n = esc(name)
    return [mark(tag), lua("return 'dn %s sel=' .. ((UnitName('target') == '%s') and 'yes' or 'no') .. ' end'" % (tag, n),
                           "the read names its unit: the client's target is %s (the server's selection follows it)" % name),
            wsay(".list auras", "FALLBACK, a GM read: %s (whispered: One is dead)" % what), w(2), mark(tag + "e")]


def unaura_all(auras=AURAS):
    out = [SELF, w(0.5)]
    for sp in auras:
        out += [say(".unaura %d" % sp, "FALLBACK: the aura %d goes (One has it only by this card's fight)" % sp), w(0.4)]
    return out


def aiinfo_checks(struct, who, tag="ai"):
    """W2 premise: the reply names the dragon's struct (the C++ world) or one of the rows classes (the rows world)."""
    return [E(struct, "chat", any_=ROWS_AI, after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI) or a rows class (%s); neither, and the world cannot be judged" % (who, struct, " / ".join(ROWS_AI))),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, judged by the Mode C++ and Mode rows steps)")]


class Dragon:
    """One dragon card. The common block (SHEET 5.1) is built here; each dragon adds its own through the hooks."""

    def __init__(self, cid, name, entry, struct, order, yells, add_entries, add_names, aggro_quote, quote_key, read_at=12):
        self.cid, self.name, self.entry, self.struct, self.order = cid, name, entry, struct, order
        self.yells = yells
        self.add_entries = add_entries
        self.add_names = add_names
        self.aggro_quote = aggro_quote
        self.k = quote_key
        self.read_at = read_at
        self.ATT = "attack start by %d on player" % entry
        self.not_att = (["attack start by %d " % entry, "attack start by %d " % FOG] + ["attack start by %d " % e for e in add_entries] + ["attack start by player"])

    # ---- small pieces
    def sp(self, text):
        return "%s by %d" % (text, self.entry)

    def wire(self, am, text, plus, within, quote, **kw):
        return E(text, "wire", anchor=self.ATT, after=am, plus=plus, within=within, quote=quote, **kw)

    def nowire(self, am, text, plus, within, quote, **kw):
        return F(text, "wire", anchor=self.ATT, after=am, plus=plus, within=within, quote=quote, **kw)

    def pick(self):
        return [pick(self.name, every=0.5, mx=16, big=True), w(0.5)]

    def lread(self, tag, code, what, wait=1.0):
        return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]

    def one_auras(self, tag, what):
        """`.list auras` on One himself (self-pick first)."""
        return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]

    def face_swing(self, wait):
        return [FACE, w(wait), lua("return 'dn swing ' .. trtswing()", "the swing starts once, after the turn, in reach")]

    def back_on(self):
        return [until("return trtback()", every=0.5, mx=40, c="the dragon is picked and within 9.9 yd (never from beyond reach), at most 20 s")] + self.face_swing(0.5)

    def back_off(self):
        """On the dragon again, faced, the swing stopped: the HP pushes are then its only damage. A swing the press cannot end (One stunned or
        asleep) goes off by the self-pick, and the dragon is picked again."""
        return [until("return trtback()", every=0.5, mx=40, c="the dragon is picked and within 9.9 yd, at most 20 s"), FACE, w(0.5),
                lua("if trtSwing then AttackTarget() return 'dn sw stop' end return 'dn sw none'", "One's swing is off (pressed again only if it is still on)"), w(0.5),
                self_stop(),
                until("return trtback()", every=0.25, mx=40, c="the dragon is picked again (at once when the self-pick was not needed), within 9.9 yd"), w(1.0)]

    def hp_read(self, tag, c, end_acts=None):
        return ([lua("trtHc = nil trtHx = nil return 'dn %s armed'" % tag), mark(tag), say(".npc info", c),
                 until("return trtHc ~= nil", every=0.25, mx=80, c="the `.npc info` health line, up to 20 s"), w(0.5)]
                + list(end_acts or []) + [mark(tag + "e")])

    def npcinfo(self, tag, c):
        return [lua("trtNi = nil trtEnt = nil trtUF = nil return 'dn %s armed'" % tag), mark(tag), say(".npc info", c),
                until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"), w(0.5), mark(tag + "e")]

    def aiinfo_read(self, what, tag="ai"):
        return [lua("trtAi = nil trtCls = nil return 'dn ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
                until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]

    def gps_probe(self, mk):
        """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end mark puts one there (One selects himself first)."""
        return [SELF, w(0.5), say(".gps", GPS), w(2), mark(mk)]

    def gps_read(self, tag, what):
        return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'dn %s armed'" % tag), mark(tag), say(".gps", "FALLBACK, a GM read: %s" % what),
                until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3)]

    def stand_read(self, tag, what="One's place, the stand's landing"):
        """One's `.gps` against the stand, which the side loop set to his own landing: within 3 yd of it (the fall's slide is over) and no nearer the dragon than STAND_RMIN."""
        return [SELF, w(0.3), lua("trtGX = nil trtGY = nil trtGZ = nil return 'dn %s armed'" % tag), mark(tag), say(".gps", "FALLBACK, a GM read: %s" % what),
                until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3),
                lua("if not (trtGX and trtSX) then return 'dn %s ok=no noread' end local d = math.sqrt((trtGX - trtSX) ^ 2 + (trtGY - trtSY) ^ 2) "
                    "local r = math.sqrt((trtGX - trtBX) ^ 2 + (trtGY - trtBY) ^ 2) local t = ' d=' .. string.format('%%.1f', d) .. ' r=' .. string.format('%%.1f', r) "
                    "if d <= 3 and r >= %d then return 'dn %s ok=yes' .. t end return 'dn %s ok=no' .. t" % (tag, STAND_RMIN, tag, tag),
                    "the distance of One's place from the stand"), w(1), mark(tag + "e")]

    def pull_acts(self, pm, mk, before_pick=None):
        """The pull as a player makes it: the clock is armed (the client sets it at PLAYER_REGEN_DISABLED), the dragon is picked and One holds melee, which walks him in
        from the stand; the dragon attacks him once he is in its sight. Then the swing starts once, in reach, after the turn.
        before_pick: acts played after the arm and the mark `pm`, before the pick (the Re-pull's GM off: a dragon that walks its path can take One up at once)."""
        arm = [lua("trtA = nil trtArm = true trtSwing = nil trtYl = {} return 'dn %s armed'" % mk,
                   "armed: the pull's clock is set in the client when One's combat begins (PLAYER_REGEN_DISABLED), the server call of the dragon's attack start")]
        hold_m = [A({"melee": True}, "One holds melee with the dragon: the hold walks him in from the stand and keeps him in reach and facing")]
        if before_pick is None:
            head = arm + self.pick() + hold_m + [mark(pm)]
        else:
            head = arm + [mark(pm)] + list(before_pick) + self.pick() + hold_m
        return (head
                + [wait_for("wire", self.ATT, 40, after=pm, c="the dragon attacks One on the way in (both worlds: the default AI attacks too), at most 40 s (the Duskwood spawn walks its path, so the walk in can be a chase); its time is the mark %s" % mk),
                   mark(mk),
                   until("return trtA ~= nil", every=0.1, mx=10, c="the client's clock of the pull: PLAYER_REGEN_DISABLED fires a frame or more after the attack start, at most 1 s"),
                   lua("trtArm = false if trtA then return 'dn %s client' end trtA = GetTime() return 'dn %s late'" % (mk, mk),
                       "the clock is set by the client at the pull; only if the event never came is it stamped here, late, and the line says so"),
                   until("return trtback()", every=0.5, mx=40, c="the dragon is picked and within 9.9 yd (never from beyond reach), at most 20 s")]
                + self.face_swing(0.5))

    # ---- Setup
    def setup(self, spot_note):
        names = [self.name]
        acts = [mark("s0"), say(".gm on"), w(1),
                lua(lua_block(self), "the card's Lua helpers: the record of the yells, `.gps`, `.npc info`, `.npc aiinfo` and the \"dies\" lines, the swing, the stand, the home test, the add loop"),
                lua("trtHP0 = UnitHealthMax('player') return trtwatch() .. ' hp0=' .. trtHP0", "the record is armed; One's own health pool is kept for the Restore"),
                SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp); One is the selection, so the command names him"), w(1),
                lua("trtF = nil trtHT = nil trtPK = nil return 'dn locate armed'", "the locate loop is armed")]
        for g in self.order:
            acts.append(locate_until(g, names))
        acts += [lua("if trtF then return 'dn loc ok guid=' .. trtF end return 'dn loc none'", "the dragon is found at one of the four spots, in the card's order")]
        acts += camp_kill()
        acts += [lua("TargetByName('%s', true) if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'dn setup respawn=sent' end return 'dn setup respawn=none'" % (self.name, self.name),
                     "FALLBACK, setup: a dragon left dead by an earlier run is respawned (sent only while the selection is the dead dragon)"), w(3)]
        acts += self.pick() + self.lread("v0", "return trtunit('%s')" % self.name, "the dragon: alive and out of combat after the hop")
        acts += self.npcinfo("ni0", "FALLBACK, a GM read: the dragon's entry, health and faction")
        acts += [lua("return 'dn hx ' .. tostring(trtHx) .. ' ' .. tostring(trtHc)", "a record, not judged: the health read of the premise")]
        acts += self.aiinfo_read("the selected %s" % self.name)
        acts += self.lread("ca", "return 'dn ca ok=' .. (UnitCanAttack('player', 'target') and 'yes' or 'no') .. ' end'", "One can attack the dragon (faction 50)", wait=0.5)
        acts += boss_auras("b0", "the dragon's own auras, recorded (not judged)")
        acts += self.gps_read("bg", "the dragon's own live spot (the selection is the dragon): the stand and the home of the Evade are built from it")
        acts += [lua("return trtstand()", "the dragon's spot is kept as the Evade's home; the stand is %d yd off it, its side tried from the guid's lab point round the compass, then the rings at %s yd; "
                     "at the spot of a dragon that walks a path (%s) every candidate is tried farthest from the path first (a stand on the path is walked onto)"
                     % (STAND_RINGS[0], " and ".join(str(r) for r in STAND_RINGS[1:]), ", ".join(map(str, PATHS)))), mark("bge"),
                 until("return trtside()", every=0.5, mx=360,
                       c="FALLBACK, setup: the hops to the stand (Lua-built `.go xyz`, SHEET 7.7): a side whose landing is more than %d yd above or below the dragon is a slope, "
                         "so the next side is tried (a slope stand left One 17 yd below Lethon and Taerar: no aggro on the walk in, and Arcane Blast threw him downhill out of the home area); "
                         "every side at %d yd first, then the nearer rings (Lethon's raised bough: all eight landings at 35 yd were 13-23 yd below it); a landing that slid nearer than %d yd is not taken; "
                         "%d hops at most, about 6 s each, at most 180 s" % (STAND_DZ, STAND_RINGS[0], STAND_RMIN, len(STAND_RINGS) * len(COMPASS)))]
        acts += self.lread("sd", "local v = trtSL and trtSL[trtSI] local c = (v and v[3]) and string.format(' path=%.1f', v[3]) or '' "
                           "return 'dn side i=' .. trtSI .. ' dz=' .. string.format('%.1f', trtDZ or 999) .. ' r=' .. string.format('%.1f', trtSR or 0) .. c .. ' lv=' .. (trtLv and 'yes' or 'no') .. ' end'",
                           "the side taken (its place in the list), its landing's height against the dragon's, its distance, its distance from the path (a walking dragon's spot only), and whether it is level")
        acts += self.stand_read("p1")
        acts += unaura_all() + self.one_auras("a0", "One's own auras: none of the fight's before the run")
        acts += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, setup: a 500000 pool (it sets health and max): the adds of the specials join the dragon"), w(1)]
        acts += self.lread("hp0", "return 'dn hp0 max=' .. (UnitHealthMax('player') >= 500000 and 'ok' or 'low') .. ' end'", "the pool is 500000")
        acts += [CLEAR, w(0.5)] + list(GM_OFF) + [w(2)]
        acts += self.lread("id", "return 'dn id ok=' .. (UnitAffectingCombat('player') and 'no' or 'yes') .. ' end'",
                           "One is out of combat 2 s after GM off: nothing at the stand took him up before the pull", wait=0.5)
        acts += [mark("su")]
        chk = [E("dn loc ok", "lua", after="s0", before="v0", mn=1, premise=True,
                 quote="the locate loop found %s at one of the spawns %s (the spot is decided at run time by the saved variables, SHEET 1.2); otherwise nothing can be judged" % (self.name, ", ".join(map(str, self.order)))),
               E("dn ds=killed end", "lua", after="ds", before="dse", mn=1, premise=True, any_=["dn ds=none end", "dn ds=gone end"],
                 quote="the camps near the found spot are dead before the pull (%s; `none` at a spot with no camp, `gone` when no live one stood at any of them; "
                       "`dn dr` lists the kills); otherwise a camp the fight carries One to joins it (the steps' attack forbids) or heals the dragon off a push's edge"
                       % "; ".join("%d: %s" % (sg, ", ".join("%s at %d" % ("/".join(cn), cg) for cg, cn in camps)) for sg, camps in CAMPS.items())),
               E("dn unit=ok idle", "lua", after="v0", before="v0e", mn=1, premise=True, quote="the dragon is alive and not in combat after the hop (a dead one is respawned first); otherwise cannot judge"),
               E("Entry: %d" % self.entry, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S2: the selected unit is entry %d (`.npc info`)" % self.entry),
               E("(max): %d. (current): %d." % (DRAGON_HP, DRAGON_HP), "chat", after="ni0", before="ni0e", mn=1, premise=True,
                 quote="S2: the dragon is whole: 832750 of 832750 health (`.npc info`); otherwise the HP pushes' exact edges cannot be judged"),
               E("dn ca ok=yes", "lua", after="ca", before="cae", mn=1, premise=True, quote="4.1: One can attack the dragon (`UnitCanAttack`; faction 50, hostile to both factions); otherwise the pull cannot be judged")]
        chk += aiinfo_checks(self.struct, "the selected %s" % self.name)
        chk += [aura_premise_unit("a0", "One")]
        chk += [F("id: %d " % sp, "chat", after="a0", before="a0e", premise=True, quote="One has no aura %d before the run (`.unaura` first); otherwise the fight's aura cannot be told from a leftover" % sp) for sp in AURAS]
        chk += [E("dn hp0 max=ok", "lua", after="hp0", before="hp0e", mn=1, premise=True, quote="One's pool is 500000; otherwise the fight cannot be survived on the played path"),
                E("lv=yes end", "lua", after="sd", before="sde", mn=1, premise=True,
                  quote="the stand is level: One landed within %d yd of the dragon's height on one of the eight sides; otherwise the walk in and the knockbacks cannot be judged" % STAND_DZ),
                E("dn p1 ok=yes", "lua", after="p1", before="p1e", mn=1, premise=True,
                  quote="the stand was reached: One stands within 3 yd of his landing and at least %d yd from the dragon; otherwise the walk in cannot be judged" % STAND_RMIN),
                E("dn id ok=yes end", "lua", after="id", before="ide", mn=1, premise=True,
                  quote="One is out of combat at the stand as a player (a camp near a fallback stand took him up at GM off, so the pull's clock ran before the walk in); otherwise the pull cannot be judged"),
                FERR("s0", "a console error while the Setup plays")]
        return Step("Setup", "Setup: god mode, the locate loop (up to four hops), the premises, the AI class recorded, a 500000 pool, a level stand 28-35 yd off, GM off", acts, chk, control=True, timeout=540)

    # ---- the two mode steps
    def mode_steps(self):
        # one step for every world: a world that loads the module answers the dragon's struct (both print AIName: EventAI and the ScriptName of the row),
        # a rows world answers CreatureEventAI; the step takes either class and nothing else
        mw = Step(MODE_WORLD, "World: %s runs the module's script or the EventAI rows, whichever the world is (W2)" % self.name, [],
                  [E("AIName: EventAI", "chat", after="ai", before="aie", mn=1,
                     quote="W2: %s answers `.npc aiinfo` with the AI name EventAI (the rows' ai_name; the module's script is bound by its ScriptName, not by the AI name)" % self.name),
                   E("ScriptName: boss_dragon_of_nightmare", "chat", after="ai", before="aie", mn=1,
                     quote="W2: and with the script name boss_dragon_of_nightmare, the four dragons' own (`.npc aiinfo`)"),
                   E(self.struct, "chat", after="ai", before="aie", mn=1, any_=["CreatureEventAI"],
                     quote="W2: and with the struct %s (`ed:248-257`, the factory: a world with the module) or CreatureEventAI (a rows world, the module not loaded): the class says which, either is a correct world" % self.struct)], ferr=False)
        return [mw]

    # ---- Pull and Fight: the common block, a..a+50
    def fight(self, extra_acts, extra_checks, name_extra=""):
        k = self.k
        yk = "agg"
        a = self.pull_acts("pm", "a")
        a += [hold(2)] + boss_auras("b2", "the dragon's own auras at a+2: Mark of Nature 25041 (C1)")
        a += [hold(3)] + self.lread("f1", "return 'dn f1 agg=' .. trtcnt('agg', -1, 2) .. ' end'", "the aggro yells heard in a-1..a+2 (by the text; any chat event)", wait=0.5)
        a += extra_acts.get("early", [])
        a += [hold(self.read_at)] + self.one_auras("o12", "One's own auras at a+%g: the pulse's Mark of Nature 25042 (C2) and Noxious Breath 24818 (C11)" % self.read_at) + self.back_on()
        a += extra_acts.get("late", [])
        a += [hold(19.5, mk="ga")]
        a += [hold(28, mk="gb"), hold(47)] + self.gps_probe("gpf") + [A({"melee": False}, "the melee hold ends")]
        att = self.ATT
        c = [E(att, "wire", after="pm", within=42, mn=1, quote="The pull: the dragon attacks One (wire `%s`) within 40 s of the walk in (a walking dragon is chased); both worlds, the default AI attacks too" % att),
             F("dn a late", "lua", after="a", within=15, quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late by the wait's polling is a late clock and the reads cannot be judged"),
             F("attack start by", "wire", after="pm", before="gpf", without=self.not_att,
               quote="Pull: no creature but %s, its fogs and its adds attacks One from the pull to the end of the `.gps` probe (a hostile near the spot is named by this clause, SHEET 6.8; One's own swing is no attacker)" % self.name),
             # YELL
             E("dn f1 agg=1 end", "lua", after="f1", before="f1e", mn=1, quote=self.aggro_quote),
             # C1
             aura_premise_unit("b2", "the dragon"),
             E("id: 25041 ", "chat", after="b2", before="b2e", mn=1, quote="C1: Mark of Nature 25041 is on the dragon at a+2 (`ed:45-48`, cast on itself at the pull, triggered)"),
             # C2, C11 aura reads
             aura_premise_unit("o12", "One"),
             E("id: 25042 ", "chat", after="o12", before="o12e", mn=1, quote="C2: Mark of Nature's pulse 25042 is on One at a+12 (`ed:45-48`, `st:19651-19652`: every 10 s)"),
             E("id: 24818 ", "chat", after="o12", before="o12e", mn=1, quote="C11: Noxious Breath 24818 is on One at a+12 (`ed:109-115`, first cast at 7-10 s)")]
        # C3 Aura of Nature
        c += [self.wire("pm", self.sp("spell 25044"), 0, 2.0, "C3: the first Aura of Nature 25044 in a..a+2 (not a-0.5: the window cannot look back before the anchor) (`ed:68-74`: timer 0 at the first update)", mn=1),
              self.wire("pm", self.sp("spell 25044"), 0, 40, "C3: at least eight Aura of Nature 25044 in a..a+40 (every 3-5 s, `ed:68-74`)", mn=8)]
        c += gap_checks(self.sp("spell 25044"), 2.5, None, ["ga", "gb"], "C3", "3000 to 5000 ms between the casts, `ed:68-74`: no two lines less than 2.5 s apart")
        # C11, C12
        c += [self.wire("pm", self.sp("spell 24818"), 6, 5.5, "C11: the first Noxious Breath 24818 in a+6..a+11.5 (7000 to 10000 ms, `ed:36`)"),
              self.nowire("pm", self.sp("spell 24818"), 0, 6, "C11: no Noxious Breath before a+6 (`ed:36`, 7 s at the earliest)")]
        if self.cid == "dn-taerar":
            # Arcane Blast knocks One back: a breath due before Taerar reaches him is tried with One outside its cone. Its range is self
            # (rangeIndex 1), so `CanCastSpell` passes it with no range test (`CreatureAI.cpp:97-98`), the cast itself goes nowhere (no wire
            # line), and `DoCastSpellIfCan` still returns CAST_OK (`CreatureAI.cpp:168-169`): `ed:111-112` sets the next 9-11 s. One lost
            # try, on both modes (the C++ i2 gaps 20.8 s and 19.6 s)
            c += gap_checks(self.sp("spell 24818"), 8, 23.5, ["ga"], "C11",
                            "9000 to 11000 ms between the breaths, `ed:109-115`, a second wider each side; the upper edge two periods: "
                            "a breath due while the knocked-back One is outside its cone goes nowhere, yet `DoCastSpellIfCan` returns CAST_OK, so its timer starts again (SHEET 7.9)")
        else:
            c += gap_checks(self.sp("spell 24818"), 8, 12.5, ["ga"], "C11", "9000 to 11000 ms between the breaths, `ed:109-115`, a second wider each side")
        c += [self.wire("pm", self.sp("spell 15847"), 9, 2.5, "C12: the first Tail Sweep 15847 in a+9..a+11.5 (10000 ms, `ed:117-123`)"),
              self.nowire("pm", self.sp("spell 15847"), 0, 9, "C12: no Tail Sweep before a+9 (`ed:39`)")]
        c += gap_checks(self.sp("spell 15847"), 5, 9.5, ["ga", "gb"], "C12", "6000 to 8000 ms between the sweeps, `ed:117-123`, a second wider each side")
        # C4 Seeping Fog
        c += [self.nowire("pm", "seen %d" % FOG, 0, 19, "C4: no Dream Fog 15224 is seen before a+19 (the first Seeping Fog at 20 s, `ed:99-107`)"),
              self.wire("pm", "seen %d" % FOG, 19, 2.5,
                        "C4: Seeping Fog 24813 and 24814 in a+19..a+21.5 (`ed:99-107`), read by their two new Dream Fogs 15224 (`st:19437-19438`: a guardian each); "
                        "the casts send no packet (triggered with no visual: `Spell::IsNeedSendToClient`), so no `spell 24813` line exists on either mode", mn=2, mx=2, per_unit=True),
              # C7
              self.wire("pm", "target %d -> player" % FOG, 19, 4, "C7: each fog goes for One, the only attacker of its owner: its target on One (`target 15224 -> player`) or its attack start in a+19..a+23 (`ed:157-184`)",
                        mn=2, per_caster=True, any_=["attack start by %d on player" % FOG]),
              # C6: a fog is not selectable (`unit_flags` 33554434), so no pick and no `.list auras` reaches it; its aura is read by its own 1 s trigger
              self.wire("pm", "spell 24778 by %d" % FOG, 20, 4,
                        "C6: each of the two fogs wears Dream Fog 24777 (`ed:150-153`, cast on itself, triggered): its 1 s trigger, Sleep 24778 cast by the fog itself (`st:19405`), "
                        "in a+20..a+24 for each fog guid (a fog cannot be picked, `UNIT_FLAG_NOT_SELECTABLE`, so no `.list auras` reads it)", mn=2, per_caster=True)]
        # C9 (Taerar's is judged in Banish 1 over the fogs' whole life, a+20..k3, a `latest` read: his Arcane Blast moves One through the Fight, and the slow fogs re-path at every move)
        if self.cid != "dn-taerar":
            c += [self.wire("pm", "spell 24778 by %d hit on player" % FOG, 20, 20,
                            "C9: Sleep 24778 lands on One in a+20..a+40 (the fog's aura 24777 puts it on a player it reaches, `st:19405-19406`; the line's form as the first run recorded it, SHEET 7.2)")]
        c += extra_checks
        return Step("Pull and Fight" + name_extra, "Pull and Fight: the walk in, the aggro yell, Mark of Nature, Aura of Nature, the breath, the sweep, the Seeping Fog with its two fogs (W2 aside: C1-C4, C6, C7, C9, C11, C12 and the dragon's own)", a, c, timeout=330)

    # ---- the HP pushes: x, y, z. The special is the dragon's own (hooks).
    EDGE = {"x": 624563, "y": 416375, "z": 208188}

    def push_block(self, p, pre_acts=None, tail=2.6, p1_stop=True):
        """One push group: a fresh `.npc info` for the exact health, `.damage` to the edge (no special), `.damage 1` below it (the special).
        A plain `.damage` from a One with no victim starts his melee on the server (`Unit::DealDamage` calls `Attack(victim, true)`), and his swing timer is
        ready, so a swing lands in the same update and the dragon crosses the edge with the first push. A small spell-form `.damage` first gives him the
        dragon as his victim without melee (`Attack(victim, false)`); the plain pushes after it start nothing. It comes before the health read, so the
        read is exact. With `p1_stop` off the group's reads follow the one-point push at once (no stop loop before them): the group's own first
        self-pick ends a swing still on."""
        edge = self.EDGE[p]
        a = list(pre_acts or []) + self.pick()
        a += [say(".damage 100 1 585", "FALLBACK, a GM act: a 100-point Holy push (spell form, Smite 585) makes the dragon One's victim without his melee, so the plain pushes "
                                       "after it start no swing (a plain one did, and the swing took the dragon past the edge with the first push)"), w(1.0)]
        a += self.hp_read("h" + p, "FALLBACK, a GM read: the dragon's exact health (no damage reaches it from here to the push)")
        a += [mark(p + "0"),
              lua("if not (trtHc and trtHx == %d) then return 'dn %s0 noread' end local n = trtHc - %d "
                  "if n < 1 or n > 420000 then return 'dn %s0 off n=' .. n .. ' end' end SendChatMessage('.damage ' .. n, 'SAY') return 'dn %s0 sent n=' .. n .. ' end'" % (DRAGON_HP, p, edge, p, p),
                  "FALLBACK, a GM act: the dragon to exactly %d health (a plain `.damage` of the read health less %d, the dragon the selection; one unit, never an area)" % (edge, edge))]
        a += swing_off(p + "0", self.name) + [w(4.0)]
        a += self.pick()   # the same selection as the x0 step: the dragon by its name or the 300000+ health unit (guid-checked after the first accept), not a name cache entry
        a += [lua("trtC.%s1 = GetTime() return 'dn %s1 clock'" % (p, p), "the clock of the push, set before the line"), mark(p + "1"),
              lua("if not trtking('%s') then return 'dn %s1 notarget end' end "
                  "SendChatMessage('.damage 1','SAY') return 'dn %s1 sent end'" % (esc(self.name), p, p),
                  "FALLBACK, a GM act: one point more, the dragon to %d (below the mark: the special); the dragon is selected first (r476 `dn-emeriss-20261218-235306`: the push went to One itself at 0.0 yd when the selection was not the dragon)" % (edge - 1))]
        if p1_stop:
            a += swing_off(p + "1", self.name) + [w(tail)]
        else:
            a += [w(0.4), lua("if trtSwing then AttackTarget() return 'dn %s1 sw stop' end return 'dn %s1 sw none'" % (p, p),
                              "a record: the swing is pressed off if it is on; a stunned One's press is refused, and the group's first self-pick ends it")]
            a += [w(tail)] if tail else []
        return a

    def push_checks(self, p, spk, sname):
        """The checks every group shares: the push read and sent, no special line before the one-point push, the dragon's yell."""
        edge = self.EDGE[p]
        pct = {"x": "75", "y": "50", "z": "25"}[p]
        c = [E("dn %s0 sent" % p, "lua", after=p + "0", within=2, mn=1, premise=True,
               quote="the dragon's health was read (`.npc info`, max 832750) and the push to exactly %d sent; otherwise the edge cannot be judged" % edge),
             E("dn %s1 sent" % p, "lua", after=p + "1", within=2, mn=1, premise=True,
               quote="the dragon is the selection and the one-point push was said (`dn %s1 sent`); otherwise cannot judge (r476 `dn-emeriss`: the push went to One itself when the selection was not the dragon)" % p),
             E("dn s%s in=1 pre=0 end" % p, "lua", after="s" + p, before="s%se" % p, mn=1,
               quote="%s: one yell, %s (benilla, unverified), in %s1..%s1+2.5 and none in %s0..%s1 (%s %% edge: %d is not below it, %d is, `ed:78-79`)" % (spk, sname, p, p, p, p, pct, edge, edge - 1))]
        return c

    def yell_read(self, p):
        """The yell count in p1-0.3..p1+2.7 by the push's own clock; read no earlier than p1+2.8, so a push the server takes late
        (a lab stall) still has its whole window behind the read. The record is kept from the Setup on, so a later read counts the same."""
        return [hold_c(p + "1", 2.8)] + self.lread("s" + p, "return 'dn s%s in=' .. trtcnt('sp', -0.3, 2.7, trtC.%s1) .. ' pre=' .. trtcnt('sp', -5.5, -0.3, trtC.%s1) .. ' end'" % (p, p, p),
                          "the special's yell heard in %s1-0.3..%s1+2.7, and none in the 5 s before" % (p, p), wait=0.5)

    # ---- Evade (C17): the dragon loses its only target
    def evade(self, pre=None, adds_gone=None, extra=None, label="Evade", fogs=True):
        a = list(pre or [])
        a += [mark("e"), say(".gm on", "FALLBACK, a GM act: the dragon loses its only target (a GM is no threat), so it evades at its next update (SHEET 7.7)"), w(1),
              lua("return trtgostand()", "FALLBACK, a GM act: the hop to the stand, beyond the aggro of the dragon going home, so One can be a player again at once"), w(1),
              mark("eo"), say(".gm off", "One is a player at e+2: a GM sees a despawned unit, a player does not, and `.gm off` refreshes his view at once, so the despawns reach the wire here"), w(2),
              say(".gm on", "FALLBACK, a GM act: One is a GM again from e+4, so nothing that comes back can pull him at the stand"), w(1)]
        a += self.pick() + sel_auras("b3", "the dragon's own auras at about e+5: Mark of Nature 25041 is gone (C17)", self.name)
        a += extra.get("acts", []) if extra else []
        a += [lua("trtGX = nil trtHm = false return 'dn home armed'"), until("return trthome()", every=1.5, mx=30, c="the dragon walks home: its `.gps` within its home distance (5 yd of the spot read in the Setup, or of its path's segments at the Duskwood spawn), at most 45 s")]
        a += self.lread("hm", "return 'dn hm ok=' .. (trtHm and 'yes' or 'no') .. ' end'", "the dragon is home (the loop ended on its test, not on its maximum)", wait=0.5)
        c = []
        if fogs:
            c.append(E("gone %d" % FOG, "wire", after="e", within=4.5, mn=1, per_unit=True,
                       quote="C17: the Dream Fogs still seen are gone in e..e+4.5 (`ed:50-56`, `RemoveGuardians`, `U:5601`): One is a GM at e and a player again at e+2 (`.gm off` refreshes his view at once), so the despawns reach the wire there; a fog lives 120 s (24813/24814), so the Evade follows a fresh Seeping Fog"))
        c += [aura_premise_unit("b3", "the dragon"),
              F("id: 25041 ", "chat", after="b3", before="b3e", quote="C17: Mark of Nature 25041 is off the dragon after the evade (`ed:50-56`, removed; the reset); n/a if the read is not the dragon's", **sel_when("b3")),
              E("dn hm ok=yes", "lua", after="hm", before="hme", mn=1, premise=True, quote="the dragon is home: its `.gps` within its home distance (5 yd of the spot read in the Setup, or of its path's segments at the Duskwood spawn); otherwise the next step starts on a walking dragon")]
        c += (adds_gone or [])
        c += (extra.get("checks", []) if extra else [])
        gone = ("the fogs and the adds" if fogs else "the adds") if adds_gone else "the fogs"
        return Step(label, "%s: One is a GM, the dragon evades; One hops to the stand and is a player for 2 s; %s are despawned and the dragon is home again (C17)" % (label, gone), a, c, timeout=180)

    # ---- Restore
    def restore(self):
        a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1)] + self.pick() + self.lread("ra", "return trtunit('%s')" % self.name, "the dragon is alive (the evade put it back at home)")

        a += [lua("trtAd = 0 trtAS = 0 trtAQ = 0 trtAI = 1 return 'dn add armed'", "the add loop is armed"),
              until("return trtadd()", every=1, mx=70, c="FALLBACK, cleanup: every fog and add left in reach is picked by name and killed by `.die`, one at a time (a pick one tick, the line the next), at most 16, at most 70 s")]
        a += self.lread("ak", "return 'dn ak n=' .. trtAd .. ' end'", "a record, not judged: the adds killed by the loop")
        a += self.lread("al", "return 'dn al ' .. (trtAd >= 16 and 'left' or 'none') .. ' end'", "no add is left in reach (the loop ended before its limit)", wait=0.5)
        a += [w(20)]
        a += self.npcinfo("rn", "FALLBACK, a GM read: the dragon is whole again at home (the evade's regeneration; read after the add loop and a 20 s wait, so the heal has landed)")
        a += unaura_all()
        a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') return 'dn hp restore ' .. trtHP0", "FALLBACK, cleanup: One's own health pool back (`.modify hp`, the value read in the Setup)"), w(1.5)]
        a += self.lread("hr", "return 'dn hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' end'", "One's pool is his own again")
        a += self.one_auras("ar", "One's own auras after the `.unaura`s")
        c = [E("dn unit=ok", "lua", after="ra", before="rae", mn=1, quote="Restore: %s is alive and left so (a rerun finds it at its spawn)" % self.name),
             E("(max): %d. (current): %d." % (DRAGON_HP, DRAGON_HP), "chat", after="rn", before="rne", mn=1, quote="Restore: %s is whole, 832750 of 832750 (the evade's regeneration filled it)" % self.name),
             E("dn al none", "lua", after="al", before="ale", mn=1, quote="Restore: no fog or add is left alive in reach (every one killed by `.die`, one at a time)"),
             E("dn hr max=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health pool is his own again"),
             aura_premise_unit("ar", "One")]
        c += [F("id: %d " % sp, "chat", after="ar", before="are", quote="Restore: the aura %d is off One again (`.unaura`; `.list auras`)" % sp) for sp in AURAS]
        return Step("Restore", "Restore: the dragon alive and whole, the fogs and adds dead, One's auras and pool as they were", a, c, timeout=240)


# ==== the steps the dragons share and the ones each adds
def rename_marks(st, suf, names):
    """Give a builder step's marks a suffix, so one card can hold two of its kind (the actions' marks and the checks' windows)."""
    acts = []
    for (d, cm) in st.actions:
        if "mark" in d and d["mark"] in names:
            d = dict(d, mark=d["mark"] + suf)
        acts.append((d, cm))
    st.actions = acts
    for c in st.checks:
        for k in ("after", "before"):
            if c.get(k) in names:
                c[k] = c[k] + suf
    return st


def step_start(d):
    """One is in melee with the dragon again, faced, the swing off: the HP pushes are then its only damage."""
    return d.pick() + [A({"melee": True}, "One holds melee with the dragon: the hold keeps him in reach and facing")] + d.back_off()


def attack_forbid(d, after, before, what):
    return F("attack start by", "wire", after=after, before=before, without=d.not_att,
             quote="%s: no creature but %s, its fogs and its adds attacks One in this step (a hostile near the spot is named by this clause, SHEET 6.8)" % (what, d.name))


def pushes_group(d, p, first, tail, body_acts, body_checks, p1_stop=True):
    pre = [] if first else ([SELF, w(0.5), say(".modify hp 500000", "FALLBACK: the pool again (it sets health and max): the adds of the next special join the dragon"), w(1)] + d.back_off())
    # the yell read after the body: the body's reads keep their times after the push, and the read comes past its window's end
    acts = d.push_block(p, pre_acts=pre, tail=tail, p1_stop=p1_stop) + body_acts + d.yell_read(p)
    return acts, body_checks


# ---- Ysondre
def ys_group(d, p, first):
    sp = "YS3"
    chk = [E("seen %d" % DRUID, "wire", after=p + "1", within=2.5, mn=3, mx=3, per_unit=True,
             quote="%s: exactly three new Demented Druids 15260 in %s1..%s1+2.5 (a lone player: the count is three, `ys:63-74`)" % (sp, p, p)),
           F("seen %d" % DRUID, "wire", after=p + "0", before=p + "1", quote="%s: no druid is seen between %s0 and %s1 (the edge: %d is not below 75/50/25 %%)" % (sp, p, p, d.EDGE[p])),
           E("target %d -> player" % DRUID, "wire", after=p + "1", within=3, mn=3, per_caster=True, any_=["attack start by %d on player" % DRUID],
             quote="YS5: each of the three druids has One as its target (`target 15260 -> player`) or attacks him in %s1..%s1+3 (`ys:52-59`)" % (p, p))]
    chk += d.push_checks(p, sp, "Come forth, ye Dreamers - and claim your vengeance! (the dash as benilla shows it, 7.1)")
    acts = []
    if p == "x":
        chk += [E("spell 24957 by %d" % DRUID, "wire", after="x1", within=6.5, mn=1, quote="YS6: Moonfire 24957 by a druid in x1..x1+6.5 (`ys:106-158`, 1-5 s; the window opens at x1: looser than 5.1 on the early side)"),
                E("spell 16247 by %d" % DRUID, "wire", after="x1", within=12.5, mn=1, quote="YS7: Curse of Thorns 16247 by a druid in x1..x1+12.5 (`ys:106-158`, 4-10 s, then its 2 s cast: the wire line is its end)"),
                E("spell 6726 by %d" % DRUID, "wire", after="x1", within=13.5, mn=1, quote="YS8: Silence 6726 by a druid in x1..x1+13.5 (`ys:106-158`, 5-12 s, on a random player with mana, `SELECT_FLAG_POWER_MANA`: the card's lead is Pali, the Paladin; One, a Warrior, has no mana and is never chosen)"),
                aura_premise_unit("ox", "One"),
                E("id: 16247 ", "chat", after="ox", before="oxe", mn=1, quote="YS7: Curse of Thorns 16247 is on One at about x1+13 (the first of three druids, 4-10 s and a 2 s cast)")]
        acts += [hold_c("x1", 12.5)] + d.one_auras("ox", "One's auras at about x1+13: Curse of Thorns 16247 (YS7)") + d.back_off()
    else:
        acts += [hold_c(p + "1", 4.0)]
    return pushes_group(d, p, first, 2.6, acts, chk)


# ---- Lethon
SHADE_SPELLS = ["spell %d by 14888" % s for s in (24820, 24821, 24822, 24823, 24835, 24836, 24837, 24838)]


def le_group(d, p, first):
    sp = "LE5"
    chk = [E("spell 24811 by %d" % d.entry, "wire", after=p + "1", within=2.5, mn=1, quote="LE5: Draw Spirit 24811 by Lethon in %s1..%s1+2.5 (`le:77-87`)" % (p, p)),
           F("spell 24811 by %d" % d.entry, "wire", after=p + "0", before=p + "1", quote="LE5: no Draw Spirit between %s0 and %s1 (the edge)" % (p, p)),
           F("seen %d" % SHADE, "wire", after=p + "1", within=2, quote="LE8: no Spirit Shade 15261 is seen in %s1..%s1+2 (hidden 2.5 s, `le:100-102`)" % (p, p)),
           E("seen %d" % SHADE, "wire", after=p + "1", within=4, mn=1, mx=1, per_unit=True, quote="LE6: exactly one new Spirit Shade 15261 (a lone player: one) in %s1..%s1+4 (`le:46-69`)" % (p, p)),
           aura_premise_unit("o" + p, "One"),
           E("id: 24811 ", "chat", after="o" + p, before="o%se" % p, mn=1, quote="LE5: Draw Spirit's stun 24811 is on One right after %s1 (`le:77-87`, `st:19436`; read at about +1.5 to +3.5)" % p)]
    chk += d.push_checks(p, sp, "Your wicked souls shall feed my power!")
    acts = []
    if p == "x":
        chk += [E("spell 24804 by %d" % SHADE, "wire", after="x1", within=10, mn=1, quote="LE9: Dark Offering 24804 by the shade in x1..x1+10 (`le:71-75`, `le:111-131`)"),
                E("gone %d" % SHADE, "wire", anchor="spell 24804 by %d" % SHADE, after="x1", within=3.5, mn=1,
                  quote="LE10: the shade is gone within 3.5 s of its Dark Offering line (`le:105-109`, ForcedDespawn 300 ms; the client's destroy of a despawned unit reaches the wire about 2.3 s after the offering on every shade of the first runs)"),
                E("dn h1 ", "lua", after="l1", before="ox", mn=1, premise=True, quote="LE9: the first health of Lethon is read (`.npc info`) right after the push"),
                E("dn hh d=15000 end", "lua", after="l2", before="l2e", mn=1,
                  quote="LE9: Lethon's second health (x1+9) is 15000 above the first (about x1+0.5, before the shade's offering at about x1+2.6): the offering heals 15000 (`le:71-75`), One's swing off so nothing else changed it")]
        acts = (d.hp_read("l1", "FALLBACK, a GM read: Lethon's health right after the push (h1)") + [lua("trtH1 = trtHc return 'dn h1 ' .. tostring(trtH1)", "h1 is kept")]
                + d.one_auras("ox", "One's auras right after the push: Draw Spirit's stun 24811 (LE5)")
                + [hold_c("x1", 8.5)] + d.back_off()
                + d.hp_read("l2", "FALLBACK, a GM read: Lethon's health at x1+9 (h2)",
                            end_acts=[lua("return 'dn hh d=' .. tostring((trtHc and trtH1) and (trtHc - trtH1) or 'none') .. ' end'", "h2 less h1"), w(3.0)]))
    else:
        acts += [w(0.7)] + d.one_auras("o" + p, "One's auras right after the push: Draw Spirit's stun 24811 (LE5)") + [hold_c(p + "1", 4.5)] + d.back_off()
    # Draw Spirit stuns One at the one-point push, so a press cannot end a swing there: the reads come at once, h1 before the shade's offering and the
    # aura read inside the 5 s stun; the aura read's self-pick ends a swing still on (a stop loop before them held both reads past their moments)
    return pushes_group(d, p, first, 0, acts, chk, p1_stop=False)


# ---- Emeriss
def em_group(d, p, first):
    sp = "EM5"
    chk = [E("spell 24910 by %d" % d.entry, "wire", after=p + "1", within=2.5, mn=1, quote="EM5: Corruption of the Earth 24910 by Emeriss in %s1..%s1+2.5 (`em:47-57`)" % (p, p)),
           F("spell 24910 by %d" % d.entry, "wire", after=p + "0", before=p + "1", quote="EM5: no Corruption between %s0 and %s1 (the edge)" % (p, p))]
    chk += d.push_checks(p, sp, "Taste your world's corruption!")
    acts = []
    if p == "x":
        chk += [aura_premise_unit("ox", "One"), E("id: 24910 ", "chat", after="ox", before="oxe", mn=1, quote="EM5: Corruption of the Earth 24910 is on One at x1+2 (`st:19522`)")]
        acts += d.one_auras("ox", "One's auras at about x1+2: Corruption of the Earth 24910 (EM5)") + [hold_c("x1", 5)] + d.back_off()
    else:
        acts += [hold_c(p + "1", 3.5)]
    return pushes_group(d, p, first, 1.0, acts, chk)


def pushes_step(d, group):
    acts = [mark("qp")] + step_start(d)
    chk = []
    for i, p in enumerate("xyz"):
        a, c = group(d, p, i == 0)
        acts += a
        chk += c
    acts += d.gps_probe("pz")
    chk.append(attack_forbid(d, "qp", "pz", "Pull"))
    return Step("HP pushes", "HP pushes: One in melee with his swing off; the dragon to exactly 75, 50 and 25 per cent (no special), then one point below each (the special) (C15, %s)" % d.k, acts, chk, timeout=330)


# ---- Taerar
AON_WHY = ("Aura of Nature 25044 is tried at every update before the banish test and is refused while Taerar is stunned "
           "(`CreatureAI.cpp:59-60`, CAST_FAIL_STATE), so its wire line is the banish's own clock: none while banished, the next one at the first update after it ends")


def ta_group(d, p, first, banish_end):
    """TA4 for one push: the stun, the three shades, the yell, and no Aura of Nature from p1+2 to `banish_end` (a mark or a mark+N)."""
    aon = d.sp("spell 25044")
    chk = [E("spell 24883 by %d" % d.entry, "wire", after=p + "1", within=2.5, mn=1, quote="TA4: Self Stun 24883 by Taerar in %s1..%s1+2.5 (`ta:66-84`)" % (p, p)),
           F("spell 24883 by %d" % d.entry, "wire", after=p + "0", before=p + "1", quote="TA4: no Self Stun between %s0 and %s1 (the edge)" % (p, p)),
           E("seen %d" % TSHADE, "wire", after=p + "1", within=2.5, mn=3, mx=3, per_unit=True, quote="TA4: exactly three new Shades of Taerar 15302 in %s1..%s1+2.5 (`ta:66-84`, 24841-24843)" % (p, p)),
           F(aon, "wire", after=p + "1+2", before=banish_end,
             quote="TA4: no Aura of Nature 25044 by Taerar from %s1+2 to %s: he is banished (%s; Self Stun 24883 is hidden client-side, so no `aura` line carries it)" % (p, banish_end, AON_WHY))]
    chk += d.push_checks(p, "TA4", "Children of Madness - I release you upon this world!")
    return chk


def kill_shade(d, tag, secs):
    """At x1+secs a live Shade of Taerar is picked and killed; the mark `tag` is the moment right before its `.die`."""
    return [hold_c("x1", secs), lua("trtKT = nil return 'dn kt armed'"),
            until("if UnitName('target') == 'Shade of Taerar' and UnitHealth('target') > 0 then return true end if trtKT then TargetNearestEnemy() else TargetByName('Shade of Taerar', true) trtKT = true end return false",
                  every=0.3, mx=40, c="a live Shade of Taerar is picked (by name, then the nearest foe: a corpse of that name may be picked first; the fogs are not selectable), at most 12 s"),
            w(0.4), mark(tag), say(".die", "FALLBACK, a GM act: one shade dies (one unit at a time)"), w(0.4)]


def ta_swing(d):
    """One's swing on Taerar again in the live gap after a banish (k3 to the y push, y1+120 to the z push). The dragon evades when it and its victim
    are both more than ThreatRadius (100 yd) from the pull point for 12 s after the last leash extension (`Creature.cpp:2779-2797`,
    `ThreatManager.cpp:322-326`), and the knockbacks carry the fight down the slope past it (i2-20261123-031828: evaded at y1+142). Damage by One extends
    the leash (`Unit.cpp:833-838`, SetInCombatWithAggressor; the `.damage` pushes too, `Commands.cpp:3042`), so his swing keeps it while the
    pushes wait; step_start stops it before the next push. A hop back to the stand does not: Summon Player 24776 takes One back down to a dragon
    whose walk up is long (i2-20261123-044300: the hop at y1-4, the summon 6 s later)."""
    return d.back_on()


def pick_taerar(d):
    return [lua("trtpick('Taerar') return 'dn tp'", "the pick is tried: a banished Taerar is not selectable (SHEET 7.4); the read after it says whose auras it lists"), w(0.7)]


def ta_read(tag, what):
    return sel_auras(tag, what, "Taerar")


def taerar_steps(d):
    steps = []
    aon = d.sp("spell 25044")
    # Banish 1
    a = [mark("tq")] + step_start(d) + d.push_block("x", tail=2.6) + d.yell_read("x")
    a += [mark("tb"), hold_c("x1", 1.6)] + ta_read("tx", "Taerar's own auras at about x1+3.5 (the selection kept from the push): Self Stun 24883 (TA4)")
    a += d.npcinfo("tf", "FALLBACK, a GM read: the dragon's unit flags (TA4: not selectable while banished)")
    a += [lua("local f = trtUF if not f then return 'dn tf banish=no noread end' end if math.mod(math.floor(f / 33554432), 2) == 1 then return 'dn tf banish=yes end' end return 'dn tf banish=no end'",
              "the flag UNIT_FLAG_NOT_SELECTABLE (0x2000000) is read from `Unit Flags` (Lua 5.0: no bit operator)"), w(1), mark("tfl")]
    a += kill_shade(d, "k1", 20) + kill_shade(d, "k2", 23) + pick_taerar(d) + ta_read("t2", "Taerar's own auras after the second shade: Self Stun 24883 still on (TA6)")
    a += kill_shade(d, "k3", 26) + [w(0.8)] + pick_taerar(d) + ta_read("t3", "Taerar's own auras after the third shade: Self Stun 24883 gone (TA6)")
    a += ta_swing(d)
    a += [hold_c("x1", 30)] + d.gps_probe("tz")
    c = ta_group(d, "x", True, "k3")
    c += [E("target %d -> player" % TSHADE, "wire", after="x1", within=3, mn=3, per_caster=True, any_=["attack start by %d on player" % TSHADE],
            quote="TA12: each of the three shades has One as its target or attacks him in x1..x1+3 (`ta:147-155`)"),
          E("spell 24839 by %d" % TSHADE, "wire", after="x1", within=13.5, mn=1, quote="TA10: Acid Breath 24839 by a shade in x1..x1+13.5 (`ta:147-180`, 10-12 s)"),
          E("spell 24840 by %d" % TSHADE, "wire", after="x1", within=16.5, mn=1, quote="TA11: Poison Cloud 24840 by a shade in x1..x1+16.5 (`ta:147-180`, 8-15 s)"),
          aura_premise_unit("tx", "the selected unit"),
          E("id: 24883 ", "chat", after="tx", before="txe", mn=1, quote="TA4: Self Stun 24883 is on Taerar at about x1+3.5; n/a if the client dropped the banished target (SHEET 7.4)", **sel_when("tx")),
          E("dn tf banish=yes end", "lua", after="tf", before="tfl", mn=1, when=["Entry: %d" % d.entry], when_log="chat",
            quote="TA4: the unit flags of Taerar hold UNIT_FLAG_NOT_SELECTABLE (0x2000000) at about x1+4 (`.npc info`); n/a when the reply is not Taerar's (the selection lost, 7.4)"),
          aura_premise_unit("t2", "the selected unit"),
          E("id: 24883 ", "chat", after="t2", before="t2e", mn=1, quote="TA6: Self Stun 24883 is still on Taerar after the second shade died (k2; `ta:86-98`); n/a if the read is not Taerar's", **sel_when("t2")),
          aura_premise_unit("t3", "the selected unit"),
          F("id: 24883 ", "chat", after="t3", before="t3e", quote="TA6: Self Stun 24883 is gone from Taerar after the third shade died (k3; `ta:86-98`); n/a if the read is not Taerar's", **sel_when("t3")),
          E(aon, "wire", after="k3", within=2.5, mn=1, quote="TA6: the third shade's death ends the banish: Aura of Nature 25044 by Taerar again in k3..k3+2.5 (`ta:86-98`, DoUnbanish; %s)" % AON_WHY),
          E("gone %d" % FOG, "wire", after="k3", within=2.5, mn=1, per_unit=True,
            quote="TA6: every Dream Fog still seen is gone in k3..k3+2.5 (the third shade removes every guardian, `U:1420-1437`, item 3 as the C++ stands; the first two fogs live until a+140, so both are still there)")]
    for sp in (24818, 15847, 24857, 22686, 24813):
        c.append(F("spell %d by %d" % (sp, d.entry), "wire", after="tb", before="k3", quote="TA5: no spell %d by Taerar from about x1+3.5 to k3 (banished, `ta:109-120`; the window opens at tb: later than 5.1's x1+1)" % sp))
    # a window never leaves its step, so the fogs' whole life is read as a state: the last fog hit on One at or before k3, wherever it lies
    c.append(E("hit on player", "wire", before="k3", latest="spell 24778 by %d hit on player" % FOG,
               quote="C9: Sleep 24778 lands on One at least once by k3, read as the last such line at or before k3 (`latest`): the fogs live from a+20 to the third shade (TA6), so that is their whole life "
                     "(the fog's aura 24777 puts it on a player it reaches, `st:19405-19406`): Arcane Blast knocks One about in the Fight and the slow fogs "
                     "re-path, so where they reach him first is the run's own (i2: in Banish 1 at a+106; w1: 40 hits in the Fight, then a 67 s path to him at x1)"))
    c.append(attack_forbid(d, "tq", "tz", "Pull"))
    steps.append(Step("Banish 1", "Banish 1: the special at 75 per cent (Self Stun, three shades, the yell), the banish read, the shades killed one at a time, the banish ends at the third; the fogs' Sleep on One in their whole life (C9)", a, c, timeout=300))
    # Banish 2
    a = ([mark("ur"), SELF, w(0.5), say(".modify hp 500000", "FALLBACK: the pool again (it sets health and max)"), w(1)] + step_start(d) + d.push_block("y", tail=2.6) + d.yell_read("y"))
    a += ([hold_c("y1", 115)] + pick_taerar(d) + ta_read("ty", "Taerar's own auras at y1+115: Self Stun 24883 still on (TA7)")
          + [hold_c("y1", 121.5)] + pick_taerar(d) + ta_read("tw", "Taerar's own auras at y1+122: Self Stun 24883 gone (TA7)") + ta_swing(d))
    a += d.gps_probe("uz")
    c = ta_group(d, "y", False, "y1+119")
    c += [aura_premise_unit("ty", "the selected unit"),
          E("id: 24883 ", "chat", after="ty", before="tye", mn=1, quote="TA7: Self Stun 24883 is on Taerar at y1+115 (the 120 s banish, `ta:78`, `ta:111-118`); n/a if the read is not Taerar's", **sel_when("ty")),
          aura_premise_unit("tw", "the selected unit"),
          F("id: 24883 ", "chat", after="tw", before="twe", quote="TA7: Self Stun 24883 is gone at y1+122 (the banish ended after 120 s with the shades alive); n/a if the read is not Taerar's", **sel_when("tw")),
          E(aon, "wire", after="y1+119", within=3.5, mn=1, quote="TA7: the banish ends by its own 120 s with the shades alive: Aura of Nature 25044 by Taerar again in y1+119..y1+122.5 (`ta:111-118`; %s)" % AON_WHY),
          attack_forbid(d, "ur", "uz", "Pull")]
    steps.append(Step("Banish 2", "Banish 2: the special at 50 per cent, the shades left alive, the banish ends by its own 120 s (TA7)", a, c, timeout=360))
    # Banish 3 and Evade. No fog is alive here: the third shade's RemoveGuardians took the first two (TA6), and the Seeping Fog timer stands
    # still while Taerar is banished (it lies after the banish test, `ed:99-107`), so it has run about 80 of its 120.3 s by the evade.
    st = d.evade(adds_gone=[E("gone %d" % TSHADE, "wire", after="e", within=4.5, mn=1, per_unit=True, quote="TA9: every Shade of Taerar still seen is gone in e..e+4.5 (the evade removes the guardians, `ta:59-64`, `U:5601`)")],
                 extra={"acts": [], "checks": [F("id: 24883 ", "chat", after="b3", before="b3e", quote="TA9: Self Stun 24883 is off Taerar after the evade (`ta:59-64`); n/a if the read is not Taerar's", **sel_when("b3"))]},
                 label="Banish 3 and Evade", fogs=False)
    a = ([mark("vq"), hold_c("y1", 125)] + step_start(d) + d.push_block("z", tail=2.6) + d.yell_read("z") + [hold_c("z1", 4.5)]
         + [A({"melee": False}, "the melee hold ends before the evade: the hop to the stand must not be walked back")])
    st.actions = a + st.actions
    st.checks = ta_group(d, "z", False, "e") + [attack_forbid(d, "vq", "e", "Pull")] + st.checks
    steps.append(st)
    return steps


# ---- Emeriss: Death, Re-pull, Mushroom
def emeriss_steps(d):
    steps = []
    a = [mark("dq")] + step_start(d) + [hold(141.5)] + d.one_auras("do", "One's auras before his death: Emeriss Aura 24906 (EM6) and the pulse 25042 (C21)")
    a += [A({"melee": False}, "the melee hold ends before the death: a dead One holds nothing"),
          say(".modify hp 500000", "FALLBACK, a GM act: the pool is full again (god mode held One at 1 hp under the dragon, so its next hit after `.god off` killed him before `.die` and before the clock); One is the selection"), w(0.5),
          mark("dg"), say(".god off", "FALLBACK: One dies to the dragon's own aura mark (the card is about his death, EM6 and C21)"), wait_for("chat", "Mode GOD : ", 20, after="dg"),
          lua("trtC.d = GetTime() return 'dn d clock alive=' .. (UnitIsDeadOrGhost('player') and 'no' or 'yes') .. ' end'", "the clock of the death, and One still alive at it"),
          mark("d"), say(".die", "FALLBACK, a GM act: One dies with 24906 and 25042 on him (the death is a kill by `.die`, the dragon's victim is gone)"), w(1.5),
          SELF, w(0.5)] + dead_auras("dc", "One's auras as a corpse at about d+2: Mark of Nature 25040 (C21)") + d.pick() + dead_sel_auras("db", "the dragon's auras at about d+4: Mark of Nature 25041 gone (C17)", d.name)
    a += [SELF, w(0.5), wsay(".gps", GPS + " (whispered: One is dead)"), w(2), mark("dz")]
    c = [E("Mode GOD : [OFF]", "chat", after="dg", within=22, mn=1, premise=True, quote="One's god mode is off (`.god off`, its reply); otherwise his death cannot be judged"),
         aura_premise_unit("do", "One"),
         E("dn d clock alive=yes end", "lua", after="dg", before="d", mn=1, premise=True,
           quote="One is still alive at the clock of the death (a full pool after `.god off`); otherwise the death came before the clock and its windows cannot be judged"),
         E("id: 24906 ", "chat", after="do", before="doe", mn=1, premise=True, quote="EM6: Emeriss Aura 24906 is on One before the death (`em:59-81`); otherwise the mushroom's cause is absent"),
         E("id: 25042 ", "chat", after="do", before="doe", mn=1, premise=True, quote="C21: the pulse 25042 is on One before the death; otherwise 25040 cannot follow"),
         E("go+ 180517", "wire", after="d", within=2.5, mn=1, quote="EM6: a Putrid Mushroom 180517 appears at One's body in d..d+2.5 (`SA:1844-1849`, `st:19516`; its distance to the body, 10 yd, is not read: the only caster is One's death)"),
         F("go- 180517", "wire", after="d", before="dz", quote="EM7: the mushroom is not deleted early (it lives 121 s, `ed:202-213`)"),
         aura_premise_unit("dc", "One"),
         E("id: 25040 ", "chat", after="dc", before="dce", mn=1, quote="C21: One dies with 25042, so Mark of Nature 25040 is on his corpse at d+2 (`SA:1851-1855`)"),
         E("gone %d" % FOG, "wire", after="d", within=4.5, mn=1, per_unit=True, quote="C17: the Dream Fogs still seen are gone in d..d+4.5 (the dragon lost its only target, `ed:50-56`)"),
         aura_premise_unit("db", "the dragon"),
         F("id: 25041 ", "chat", after="db", before="dbe", quote="C17: Mark of Nature 25041 is off the dragon after it lost its target (`ed:50-56`); n/a if the read is not the dragon's", **sel_when("db"))]
    steps.append(Step("Death", "Death: One dies to the dragon with Emeriss Aura and the pulse on him; the mushroom, the death mark, the dragon's evade (EM6, C21, C17)", a, c, timeout=300))
    # Re-pull
    a = [mark("rq"), hold_c("d", 8), SELF, w(0.5),
         wsay(".gm on", "FALLBACK, a GM act: One is a GM until the dragon is home (nothing can pull him or be pulled); whispered to himself: the dead client sends no SAY"), w(1),
         wsay(".revive", "FALLBACK, a GM act: One lives again (SELF first); whispered to himself: the dead client sends no SAY"),
         until("return not UnitIsDeadOrGhost('player')", every=0.5, mx=20, c="One lives again, at most 10 s"), w(1)]
    a += d.lread("rv", "return 'dn rv alive=' .. (UnitIsDeadOrGhost('player') and 'no' or 'yes') .. ' end'", "One lives again after the revive", wait=0.5)
    a += [say(".god on", "FALLBACK: god mode again"), w(1),
          say(".modify hp 500000", "FALLBACK: the pool again"), w(1)]
    for sp in (24928, 24910):
        a += [say(".unaura %d" % sp, "FALLBACK: the aura %d goes (not 25040: C22 follows the mark)" % sp), w(0.4)]
    a += [lua("return trtgostand()", "FALLBACK, a GM act: the hop to the stand"), w(3)] + d.pick()
    a += [lua("trtGX = nil trtHm = false return 'dn home armed'"), until("return trthome()", every=1.5, mx=40, c="the dragon is home: its `.gps` within its home distance, at most 60 s")]
    a += d.lread("rh", "return 'dn rh ok=' .. (trtHm and 'yes' or 'no') .. ' end'", "the dragon is home", wait=0.5)
    a += d.pull_acts("pp", "p", before_pick=list(GM_OFF) + [w(2)])
    a += [hold(2)] + boss_auras("rb", "the dragon's own auras at p+2: Mark of Nature 25041 (C18)") + [hold(3)]
    a += d.lread("rf", "return 'dn rf agg=' .. trtcnt('agg', -1, 2) .. ' end'", "the aggro yell heard in p-1..p+2", wait=0.5)
    a += [hold(8)] + d.gps_probe("rz")
    c = [E("dn rv alive=yes end", "lua", after="rv", before="rve", mn=1, premise=True, quote="One lives again after the revive; otherwise the re-pull cannot be judged"),
         E("dn rh ok=yes", "lua", after="rh", before="rhe", mn=1, premise=True, quote="the dragon is home before the re-pull (its `.gps` within its home distance); otherwise the re-pull starts on a walking dragon"),
         E(d.ATT, "wire", after="pp", within=21, mn=1, quote="C18: the dragon attacks One again (the re-pull, wire `%s`) within 21 s of the mark, which comes before the GM off: a dragon on its path can take One up at the GM off itself" % d.ATT),
         F("dn a late", "lua", after="p", within=15, quote="the clock of the re-pull is the client's own combat start; a late stamp cannot be judged"),
         E("dn rf agg=1 end", "lua", after="rf", before="rfe", mn=1, quote="C18, EM1: the aggro yell again in p-1..p+2 (`em:40-45`; the next pull starts over, `ed:34-43`)"),
         aura_premise_unit("rb", "the dragon"),
         E("id: 25041 ", "chat", after="rb", before="rbe", mn=1, quote="C18: Mark of Nature 25041 is on the dragon again at p+2 (`ed:34-43`)"),
         d.wire("pp", d.sp("spell 25044"), 0, 2.0, "C18: the first Aura of Nature 25044 in p..p+2 (not p-0.5: the window cannot look back before the anchor) (the timers start over, `ed:68-74`)", mn=1),
         d.wire("pp", "spell 25043", 0, 8, "C22: Aura of Nature's stun 25043 lands on the marked One in p..p+8 (`SE:1084-1090`; the line's form is recorded on the first run, SHEET 7.2)", mn=1),
         F("go- 180517", "wire", after="rq", before="p", quote="EM7: the mushroom is not deleted early (to the re-pull's clock p, about d+90: the step may run past d+121 when the walk home is long)"),
         attack_forbid(d, "pp", "rz", "Pull")]
    steps.append(Step("Re-pull", "Re-pull: One lives again, the dragon is home, the second pull starts over (C18, C22)", a, c, timeout=300))
    # Mushroom
    st = d.evade(label="Mushroom")
    keep = [c for c in st.checks if str(c.get("expect", "")).startswith("dn hm ok")]
    st.checks = keep
    rename_marks(st, "2", ["e", "eo", "b3", "b3e", "hm", "hme"])
    # The mushroom's marks come before this step's evade: the Re-pull ends at d+110 to d+118 and the evade's walk home takes
    # 10 s more, so marks set after it fell at d+120 (i2) and d+129 (w1-20261123-031715, after the go- at d+126). A window cannot
    # count from the death's mark d itself: a clause's window belongs to the step of its `after` mark and ends with it.
    st.actions = ([mark("mq")] + d.lread("mt", "local t = GetTime() - trtC.d return 'dn mt early=' .. (t < 121 and 'yes' or 'no') .. ' t=' .. math.floor(t) .. ' end'",
                                         "the step starts before the mushroom's 121 s (the clock of the death, trtC.d)", wait=0.5)
                  + [hold_c("d", 114.5), mark("mk1"), hold_c("d", 119), mark("mk2")] + st.actions + [hold_c("d", 131.5)] + d.gps_probe("mz"))
    st.checks += [E("dn mt early=yes", "lua", after="mt", before="mte", mn=1, premise=True,
                    quote="the Mushroom step starts before d+121 (the mushroom's own 121 s, `ed:202-213`); otherwise its go- may have come in the Re-pull and EM7 cannot be judged"),
                  F("go- 180517", "wire", after="mq", before="mk1", quote="EM7: the mushroom's guid is still there at d+115 (`ed:202-213`: 121 s): no `go-` from the step's start to d+114.5"),
                  E("go- 180517", "wire", after="mk2", within=12.5, mn=1, quote="EM7: the mushroom is gone in d+119..d+131.5 (`ed:202-213`, 121 s; its own update deletes it, and the first C++ run saw the `go-` at d+126: the client's destroy comes some seconds after; the wire form `go-` is a lab point, 7.2; One at the stand, within 60 yd of the body)")]
    st.name, st.text = "Mushroom", "Mushroom: the wait to d+119 for the mushroom's 121 s, the second evade, the mushroom gone by d+131.5 (EM7)"
    st.timeout = 240
    steps.append(st)
    return steps


# ---- the dragons
def agg(sheet, text):
    return "%s: one yell, \"%s\", in a-1..a+2 (benilla, unverified; both modes: the aggro yell)" % (sheet, text)


def build_dragons():
    ys = Dragon("dn-ysondre", "Ysondre", 14887, "boss_ysondreAI", [52364, 52350, 52359, 52357],
                [("agg", "strands of life have been severed"), ("sp", "claim your vengeance")], [DRUID], ["Dream Fog", "Demented Druid"],
                agg("YS1", "The strands of LIFE have been severed! The Dreamers must be avenged!"), "YS")
    le = Dragon("dn-lethon", "Lethon", 14888, "boss_lethonAI", [52350, 52359, 52364, 52357],
                [("agg", "i can sense the shadow on your hearts"), ("sp", "your wicked souls shall feed my power")], [SHADE], ["Dream Fog", "Spirit Shade"],
                agg("LE1", "I can sense the SHADOW on your hearts. There can be no rest for the wicked!"), "LE")
    em = Dragon("dn-emeriss", "Emeriss", 14889, "boss_emerissAI", [52357, 52364, 52350, 52359],
                [("agg", "hope is a disease of the soul"), ("sp", "taste your world")], [], ["Dream Fog"],
                agg("EM1", "Hope is a DISEASE of the soul! This land shall wither and die!"), "EM", read_at=15)
    ta = Dragon("dn-taerar", "Taerar", 14890, "boss_taerarAI", [52359, 52357, 52350, 52364],
                [("agg", "peace is but a fleeting dream"), ("sp", "children of madness")], [TSHADE], ["Dream Fog", "Shade of Taerar"],
                agg("TA1", "Peace is but a fleeting dream! Let the NIGHTMARE reign!"), "TA")
    return ys, le, em, ta


def fight_extras(d):
    """(acts, checks) the dragon adds to the common Fight."""
    ex = {}
    chk = []
    if d.cid == "dn-ysondre":
        t = d.sp("spell 24819")
        chk += [d.wire("pm", t, 9, 5.5, "YS2: the first Lightning Wave 24819 in a+9..a+14.5 (`ys:38-43`, 10-13 s)"), d.nowire("pm", t, 0, 9, "YS2: no Lightning Wave before a+9 (`ys:38-43`)")]
        chk += gap_checks(t, 7, 13.5, ["ga", "gb"], "YS2", "8000 to 12000 ms between the waves, `ys:86-100`, a second wider each side")
    if d.cid == "dn-lethon":
        chk += [E("id: 24834 ", "chat", after="b2", before="b2e", mn=1, quote="LE2: Shadow Bolt Whirl 24834 is on Lethon at a+2 (`le:38-44`, cast on itself at the pull)"),
                E(SHADE_SPELLS[0], "wire", any_=SHADE_SPELLS[1:], anchor=d.ATT, after="pm", within=40, mn=6, quote="LE3: at least six whirl volleys (24820-24823 / 24835-24838) by Lethon in a..a+40 (`SA:1270-1274`, every 5 s)")]
    if d.cid == "dn-emeriss":
        t = d.sp("spell 24906")
        chk += [d.wire("pm", t, 0, 2.0, "EM2: the first Emeriss Aura 24906 in a..a+2 (not a-0.5: the window cannot look back before the anchor) (`em:59-81`)", mn=1),
                d.wire("pm", t, 0, 40, "EM2: four Emeriss Auras 24906 in a..a+40 (every 10 s)", mn=4),
                E("id: 24906 ", "chat", after="o12", before="o12e", mn=1, quote="EM2: Emeriss Aura 24906 is on One at about a+15 (5.1: a+2; one read serves C2, C11, EM2 and EM3)"),
                E("id: 24928 ", "chat", after="o12", before="o12e", mn=1, quote="EM3: Volatile Infection 24928 is on One at a+15 (`em:59-81`, 11-13 s)"),
                d.wire("pm", d.sp("spell 24928"), 10, 4.5, "EM3: the first Volatile Infection 24928 in a+10..a+14.5 (`em:59-81`)")]
        chk += gap_checks(t, 9, 11.5, ["ga", "gb"], "EM2", "10000 ms between the auras, `em:59-81`, a second wider each side")
    if d.cid == "dn-taerar":
        t = d.sp("spell 24857")
        chk += [d.wire("pm", t, 10, 4.5, "TA2: the first Arcane Blast 24857 in a+10..a+14.5 (`ta:41-50`, 11-13 s)"), d.nowire("pm", t, 0, 10, "TA2: no Arcane Blast before a+10"),
                d.wire("pm", d.sp("spell 22686"), 26, 7, "TA3: the first Bellowing Roar 22686 in a+26..a+33 (`ta:41-50`, 27-30 s, then its 1.5 s cast: the wire line is its end)"), d.nowire("pm", d.sp("spell 22686"), 0, 26, "TA3: no Roar before a+26")]
        chk += gap_checks(t, 9, 17.5, ["ga", "gb"], "TA2", "10000 to 16000 ms between the blasts, `ta:109-141`, a second wider each side")
    return ex, chk


def fog2_step(d):
    a = [mark("fb")] + step_start(d) + [hold(139.0), mark("fa"), hold(142.8)] + d.gps_probe("fz")
    c = [E("seen %d" % FOG, "wire", after="fa", within=3.0, mn=2, mx=2, per_unit=True,
           quote="C5: two new Dream Fogs 15224 in a+139..a+142 (the first Seeping Fog in a+19..a+21.5, then every 120.3 s, `ed:105`; a plain mark on the pull's clock, not an anchor: the pull's attack line lies in the step before; the step comes right after the Pull, so the HP pushes cannot run past a+139)"),
         F("seen %d" % FOG, "wire", after="fb", before="fa", quote="C5: no new Dream Fog in this step before a+139 (the next Seeping Fog is 120.3 s after the first)"),
         attack_forbid(d, "fb", "fz", "Pull")]
    return Step("Fog 2", "Fog 2: One in melee, the swing off, until the second Seeping Fog at a+140 (C5)", a, c, timeout=300)


def dragon_card(d):
    setup = d.setup("")
    modes = d.mode_steps()
    ex, fx = fight_extras(d)
    fight = d.fight(ex, fx)
    steps = modes + [fight]
    if d.cid == "dn-ysondre":
        steps += [fog2_step(d), pushes_step(d, ys_group), d.evade(adds_gone=[E("gone %d" % DRUID, "wire", after="e", within=3, mn=1, per_unit=True,
                                                                              quote="YS9: every Demented Druid still seen is gone in e..e+3 (`ys:78`, 30 ms after leaving combat; the window is wider: One's view)")])]
    elif d.cid == "dn-lethon":
        pre = [mark("lq")] + step_start(d) + [hold(141.5), A({"melee": False}, "the melee hold ends before the evade: the hop to the stand must not be walked back")]
        steps += [pushes_step(d, le_group), d.evade(pre=pre, extra={"acts": [], "checks": [
                  F("id: 24834 ", "chat", after="b3", before="b3e", quote="LE4: Shadow Bolt Whirl 24834 is off Lethon after the evade (`le:31-36`); n/a if the read is not Lethon's", **sel_when("b3"))]})]
    elif d.cid == "dn-emeriss":
        steps += [pushes_step(d, em_group)] + emeriss_steps(d)
    else:
        steps += taerar_steps(d)
    steps.append(d.restore())
    return setup, steps


# ==== dn-spots
SPOT_NAMES = ["Ysondre", "Lethon", "Emeriss", "Taerar"]
# each spawn's own entry and the saved variable its own entry names (`ed:14-23` GetDrakeVar); the map itself is the world's,
# read in Setup with `.variable` (the core keeps `variables` in the characters database, not the world seed of open check 6.3)
OWN = {52350: 14887, 52359: 14888, 52364: 14889, 52357: 14890}
SPOT_VAR = {52350: 30004, 52359: 30005, 52364: 30006, 52357: 30007}


def spot_hop(guid, tag):
    a = [lua("trtF = nil trtHT = nil trtPK = nil trtPI = 0 trtEnt = nil trtCls = nil trtAi = nil trtNi = nil trtSN = nil return 'dn sp armed'", "the locate is armed"),
         locate_until(guid, SPOT_NAMES), mark(tag),
         lua("if trtF then return 'dn %s found=yes name=' .. tostring(trtSN) .. ' end' end return 'dn %s found=no end'" % (tag, tag),
             "the dragon at the spawn, found by name; the line comes after the mark, inside its own window"),
         lua("trtNi = nil trtEnt = nil return 'dn ni armed'"), say(".npc info", "FALLBACK, a GM read: the entry and the spawn's guid of the dragon at this spot"),
         until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"), w(0.5),
         lua("trtE1 = trtEnt trtCls = nil trtAi = nil return 'dn ai armed'")]
    if guid == 52350:
        a.append(mark("ai"))
    a += [say(".npc aiinfo", "FALLBACK, a GM read: the AI class, recorded"),
          until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5),
          lua("trtSE[%d] = trtE1 trtSC[%d] = trtCls return 'dn %s entry=' .. tostring(trtE1) .. ' cls=' .. tostring(trtCls) .. ' end'" % (guid, guid, tag), "the entry and the class are kept and recorded"), w(0.5)]
    if guid in SPOT_VAR:
        a.append(lua("local v = trtVr[%d] local want = (v and v > 0) and v or %d return 'dn %s p1=' .. (trtE1 == want and 'yes' or 'no') .. ' entry=' .. tostring(trtE1) .. ' want=' .. want .. ' var=' .. tostring(v) .. ' end'"
                     % (SPOT_VAR[guid], OWN[guid], tag), "P1: the entry against the world's saved variable (its own entry when the variable is unset)"))
    a += [w(1), mark(tag + "e")]
    return a


def spots_card():
    setup_acts = [mark("s0"), say(".gm on"), w(1), lua(lua_spots(), "the card's Lua helpers: `.npc info` and `.npc aiinfo` parse"), lua("trtwatch() trtSC = {} return 'dn watch'", "the record is armed"),
                  SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on (the hops land beside the dragons)"), w(1)]
    for v in (30004, 30005, 30006, 30007):
        setup_acts += [say(".variable %d" % v, "FALLBACK, a GM read: the saved variable %d, the dragon the spawn of its own entry becomes" % v), w(1)]
    setup_acts += [lua("local n = 0 for _, v in ipairs({30004, 30005, 30006, 30007}) do if trtVr[v] then n = n + 1 end end "
                       "return 'dn vars read=' .. n .. ' 30004=' .. tostring(trtVr[30004]) .. ' 30005=' .. tostring(trtVr[30005]) .. ' 30006=' .. tostring(trtVr[30006]) .. ' 30007=' .. tostring(trtVr[30007]) .. ' end'",
                       "the world's spot map, recorded"), w(0.5), mark("su")]
    setup = Step("Setup", "Setup: god mode, the record and the world's spot map", setup_acts,
                 [FERR("s0", "a console error while the Setup plays"),
                  E("dn vars read=4 ", "lua", after="s0", before="su", mn=1, premise=True, quote="the four saved variables 30004-30007 were read with `.variable`; otherwise P1 has nothing to compare")],
                 control=True, timeout=120)
    a, c = [], []
    for g in (52350, 52359, 52364, 52357):
        tag = "sp%d" % g
        a += spot_hop(g, tag)
        c += [E("dn %s found=yes" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote="the locate loop found a dragon at the spawn %d; otherwise nothing can be read" % g),
              E("dn %s p1=yes " % tag, "lua", after=tag, before=tag + "e", mn=1,
                quote="P1: the spawn %d holds the entry its saved variable %d gives, or its own %d when the variable is unset (`ed:14-23`, `ed:240-246`); the rows world before the rows package: each spot its own id, red where the variable is set" % (g, SPOT_VAR[g], OWN[g]))]
    a += [lua("local s = {} local n = 0 local ok = 0 for g, e in pairs(trtSE) do if e and e >= 14887 and e <= 14890 then ok = ok + 1 if not s[e] then s[e] = 1 n = n + 1 end end end "
              "return 'dn p2 distinct=' .. n .. ' inrange=' .. ok .. ' end'", "the four entries are told apart"), w(1), mark("p2")]
    c.append(E("dn p2 distinct=4 inrange=4 end", "lua", after="sp52357e", before="p2", mn=1, quote="P2: the four spawns hold four different dragons, each in 14887-14890 (`ed:240-246`)"))
    steps = [Step("Spots", "Spots: the dragon at each of the four spawns, its entry and class read", a, c, timeout=300)]
    # Respawn
    a = [lua("trtF = nil trtHT = nil trtPK = nil trtPI = 0 trtSN = nil return 'dn rs armed'"), mark("rs0"), locate_until(52350, SPOT_NAMES),
         lua("if trtF then return 'dn pr found=yes end' end return 'dn pr found=no end'", "the dragon at 52350 is found"), w(1), mark("rs0e"),
         say(".npc info", "FALLBACK, a GM read: the whole health before the kill"), w(2), mark("k"), say(".die", "FALLBACK, a GM act: the dragon at 52350 dies"), w(3),
         mark("r"), say(".respawn", "FALLBACK, a GM act: the dragon respawns (the spawn's id first, then the AI start applies the variable again, P3)"), w(3),
         lua("trtF = nil trtHT = nil trtPK = nil trtPI = 0 trtSN = nil return 'dn rs2 armed'"), locate_until(52350, SPOT_NAMES),
         lua("trtNi = nil trtEnt = nil return 'dn ni armed'"), mark("rn"), say(".npc info", "FALLBACK, a GM read: the entry and health after the respawn"),
         until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"), w(0.5),
         lua("trtE1 = trtEnt trtCls = nil trtAi = nil return 'dn ai armed'"), say(".npc aiinfo", "FALLBACK, a GM read: the AI class after the respawn"),
         until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5),
         lua("return 'dn p3 entry=' .. (trtE1 == trtSE[52350] and 'same' or 'off') .. ' cls=' .. (trtCls == trtSC[52350] and 'same' or 'off') .. ' alive=' .. ((UnitExists('target') and UnitHealth('target') > 0) and 'yes' or 'no') .. ' end'",
             "the entry and the class are the ones read in Spots"), w(1), mark("rne")]
    c = [E("dn pr found=yes", "lua", after="rs0", before="rs0e", mn=1, premise=True, quote="the dragon at 52350 is found; otherwise the respawn cannot be judged"),
         E("dn p3 entry=same cls=same alive=yes end", "lua", after="rn", before="rne", mn=1,
           quote="P3: after `.die` and `.respawn` the spawn 52350 holds the same entry as before the kill and the same AI class, alive (`ed:31`, `Cr:770-782`: the id goes back to the spawn's, the AI start applies the variable again)"),
         E("(max): %d. (current): %d." % (DRAGON_HP, DRAGON_HP), "chat", after="rn", before="rne", mn=1, quote="P3: the respawned dragon is whole, 832750 of 832750 (`.npc info`)")]
    steps.append(Step("Respawn", "Respawn: the dragon at 52350 dies and respawns, the spawn's entry and class unchanged (P3)", a, c, timeout=300))
    # Restore
    a = [mark("rrs"), lua("TargetByName('Ysondre', true) TargetByName('Lethon', true) TargetByName('Emeriss', true) TargetByName('Taerar', true) return 'dn rr pick'", "the dragon is picked once more"), w(1),
         lua("return 'dn rr alive=' .. ((UnitExists('target') and UnitHealth('target') > 0) and 'yes' or 'no') .. ' end'", "the dragon at 52350 is alive"), w(1), mark("rra")]
    c = [E("dn rr alive=yes end", "lua", after="rrs", before="rra", mn=1,
           quote="Restore: the dragon is alive (the kill's corpse was replaced by the respawn; nothing else to undo)")]
    steps.append(Step("Restore", "Restore: the dragon alive (nothing else was changed)", a, c, timeout=120))
    return setup, steps


# ==== cards, headers, render
HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-wboss-dragons-of-nightmare loaded: the four dragons' scripts) and on a rows world (rows run: i3 / w1, the module not loaded). "
    "The world picks the mode; the card neither cleans nor switches it. The world proof is W2 (`.npc aiinfo`), judged by one step, World, for every world: the dragon's struct (the module loaded) or CreatureEventAI (the rows), with AIName: EventAI and the ScriptName boss_dragon_of_nightmare, which both print; "
    "no step is expect-failed by world (KNOWN FAILS: none; no rows bridge, the rows must meet the C++). "
    "Plays like a player: the walk in, the pull, the swing and the fight are One's; GM only for the setup (`.gm`, `.god`, `.go` to the place, the pool), the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`) and the pushes (`.damage` on the dragon alone, never an area). "
    "Every other GM line is a FALLBACK, marked where it stands. The client's yell texts and the `.npc info` lines are benilla's and unverified until a first run records them, so every text is a tolerant substring read by a recorder on the chat events. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s. Every window hangs on the dragon's own attack line (`anchor_on`) or on a mark set inside its own step; the only `wait_for`s are the pulls' `attack start by <entry> on player`, which both modes produce. "
    "Do not run on map 0 between 02:00 and 03:00 (event 152's console errors redden forbid_err). The event is never started, stopped or advanced: no \"alone on its world\". ")

SETUP_WHY = ("the dragon's spot is decided at run time by the saved variables (the module's factory and the core's shuffle); `.go creature id` reads the spawn's id, so the Setup tries up to four spawn guids")
TRASH = ("keep", "open check 6.8 by the runs: at Taerar's ledge (52357) the knockbacks carry the fight down the slope, where the Dreamstalker 12498 (guid 34181), "
                 "the Phantim 5314 (guid 33284, a path at the slope's foot) and the Emeraldon camp 12474-12476 (guids 33212, 33213, 33244; its Oracle heals Taerar) "
                 "join it, so the Setup kills those camps when the dragon is found there (`.die`, respawns 600-5400 s); the other spots showed no other attacker, "
                 "and the steps' attack forbids name any")
LEAD = ("Lead faction: One (Alliance): the dragons are hostile to both factions, their spots contested or Alliance ground. ")

CARDS = []


class Card:
    def __init__(self, cid, title, steps, est, header, expect_fail, god_off=None, party="One"):
        self.cid, self.title, self.steps, self.est = cid, title, steps, est
        self.header, self.expect_fail, self.god_off, self.party = header, expect_fail, god_off, party
        self.group = "Alliance"
        self.setup_why = SETUP_WHY
        self.trash, self.trash_why = TRASH
        self.timeout = timeout_of(est)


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
    L.append("# GENERATED by test-cases/Dragons-of-Nightmare/dn_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Dragons-of-Nightmare/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    if c.god_off:
        L.append('god_off_reason = %s' % jstr(c.god_off))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "dn"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Dragons-of-Nightmare"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-wboss-dragons-of-nightmare/",')
    L.append("]")
    L.append('dungeon = "Dragons-of-Nightmare"')
    L.append("depends = [")
    for d in ["core:modules/mod-wboss-dragons-of-nightmare/", "core:src/game/HardcodedEvents.cpp", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % c.party)
    L.append("group = false")
    L.append("")
    L += needs_lines(c, None, False, "mod-wboss-dragons-of-nightmare", exclusive=True)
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


LEAD_PALI = ("Lead faction: Pali (Alliance): the dragons are hostile to both factions, their spots contested or Alliance ground. "
             "The lead is Pali, the Paladin, not One: the druids cast Silence on a random player with mana (YS8, `SELECT_FLAG_POWER_MANA`) and One, a Warrior, has none; "
             "where the card's text says One, it means the lead. ")


def dragon_header(d, extra, lead=LEAD):
    return [lead + "Measures W2, C1-C4, C6, C7, C9, C11, C12, C15, C17 and the %s rows (SHEET 5.1). " % d.k + extra,
            "NOT WITH: dn-spots (it hops to all four spawns and kills one) and a second run of this card on the same world; the four dragon cards may run together (their spots differ on every world, P2). "
            "dw-corrupter is not with the card of whichever dragon walks Twilight Grove. The card changes no world-wide state. ",
            "WHAT THE RESTORE UNDOES: the dragon (the evade put it back at home, alive and whole), every fog and add still in reach (killed by `.die`, one unit at a time, at most 16), the auras (`.unaura`), One's health pool (`.modify hp`, the value read in the Setup). "
            "What stays: god mode (the linter refuses `.god off` outside a card about One's death), One's place at the stand. ",
            "THE STAND is built at run time: 35 yd from the dragon's live `.gps`, its z 8 above the dragon's (a short fall in god mode); the side is tried from the guid's lab point (SHEET 7.7) round the compass until One lands within " + str(STAND_DZ) + " yd of the dragon's height (a slope stand broke the first Lethon and Taerar runs), then the same at 31 and 28 yd; "
            "the stand is the landing itself (a fall onto a slope slides), never nearer than " + str(STAND_RMIN) + " yd; there are no floor rows for a Lua-built point. "
            "THE EVADE is `.gm on` on One: the dragon loses its only target; One hops to the stand and is a player for 2 s (a GM sees a despawned unit), then a GM again. ",
            "Not played (SHEET section 3): the E and U rows (reading only, unforced, or needing a second player): W1, W3-W5, P4, C8, C10, C13, C14, C16, C19, C20, C23, G1-G3, S1-S9 and the card's own E and U rows. "]


def build_cards():
    ys, le, em, ta = build_dragons()
    ef = {}
    notes = {
        "dn-ysondre": ("YS1-YS3, YS5-YS9 (the druids' special and the second Seeping Fog, C5). Not played: YS4 (needs four players), YS10. ", "Ysondre: the common block, Lightning Wave, the three Demented Druid specials, the second Seeping Fog, the evade", 370),
        "dn-lethon": ("LE1-LE6, LE8-LE10 (the shades and Dark Offering's heal of 15000). Not played: LE7, LE11-LE13. ", "Lethon: the common block, the whirl, Draw Spirit and its shades, the Dark Offering heal, the evade", 370),
        "dn-emeriss": ("EM1-EM3, EM5-EM7, C18, C21, C22 (the death, the re-pull and the mushroom). Not played: EM4, EM8. ", "Emeriss: the common block, the auras, Corruption of the Earth, the death and the mushroom, the re-pull", 510),
        "dn-taerar": ("TA1-TA7, TA9-TA12 (the banish and the shades). Not played: TA8. ", "Taerar: the common block, Arcane Blast and the Roar, the banish three times, the shades, the evade", 510),
    }
    for d in (ys, le, em, ta):
        setup, steps = dragon_card(d)
        note, title, est = notes[d.cid]
        out = finish(setup, steps)
        god = ("the lead dies to the dragon in the Death step so the mushroom (EM6) and the death mark (C21) can be judged; it is revived and god mode is on again at once" if d.cid == "dn-emeriss" else None)
        pali = d.cid == "dn-ysondre"
        CARDS.append(Card(d.cid, title, out, est, dragon_header(d, note, LEAD_PALI if pali else LEAD), ef, god_off=god,
                          party="Pali" if pali else "One"))
    setup, steps = spots_card()
    CARDS.append(Card("dn-spots", "The four spots: which dragon each spawn holds, and a respawn that keeps it (P1-P3)", finish(setup, steps), 170,
                      [LEAD + "Measures P1-P3 (SHEET 5.1: Setup; Spots; Respawn; Restore). No Mode steps: the spots differ by mode today and are equal once the rows package lands, so a rows world is red on P1 (D4) and nothing is expect-failed. ",
                       "NOT WITH: every other dn- card (it hops to all four spawns and kills the dragon at 52350). It changes no world-wide state; the kill is undone by `.respawn` in the Respawn step. P4 is not played (reading). "], {}))


def main():
    build_cards()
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
