import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Dark-Reaver/rk_cards.py"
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



# ==== the floor table (no literal teleport point: the stand is built in Lua from the boss's own `.gps`; the table is kept so the generator checks like its siblings)
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "rk_floor.tsv"), "test-cases/Dark-Reaver/rk_cards.py", check=CHECK_ONLY)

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

# ==== Dark Reaver pieces
BOSS, BOSS_ENTRY, BOSS_GUID = "Dark Reaver of Karazhan", 80936, 2561449
BOSS_HP = 1610432  # health_min = health_max of entry 80936 (the rows package's gen.py asserts it)
STRIKE_EDGE = 1449389  # 90.0000076 % of BOSS_HP: no strike; one point less (89.9999466 %) strikes on both modes (condition 65 value2 1 = the C++ float test)
SPIRIT, SPIRIT_ENTRY = "Forlorn Spirit", 80937
SHADOW, SHADOW_ENTRY = "Lurking Shadow", 81266
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_BOSS = ("boss_dark_reaverAI", ROWS_AI)
ATT = "attack start by %d on player" % BOSS_ENTRY
SHADOW_ATT = "attack start by %d on player" % SHADOW_ENTRY
NOT_ATT = ["attack start by %d " % BOSS_ENTRY, "attack start by %d " % SPIRIT_ENTRY, "attack start by %d " % SHADOW_ENTRY, "attack start by player"]
SPAWN_XY = (-11120.1, -2011.99)  # the spawn row of guid 2561449 (map 0), the Karazhan door
# The stand: 36 yd west-south-west of the spawn, up the open slope (floor 53.53, nothing over it). The straight way down to the boss is one floor
# all along (47.1 to 53.5), and every hostile spawn of the fork's rows (the Unliving Residents 12380, Wailing Spectres 12377, Damned Souls 12378,
# Unliving Caretakers 12379, Ley Sprites 12381 and Restless Shades 7370, faction 21) is 5.9 yd or more beyond its wander plus a 20 yd aggro
# radius from the stand and from every point of that way. The east side (y -2047) is not: Unliving Residents stand 7.3 and 12.7 yd from it.
STAND_XY = (-11126.4, -1976.5)
STAND_GO = FLOOR.go(0, STAND_XY[0], STAND_XY[1], 53.5, "the stand, 36 yd WSW of Dark Reaver of Karazhan on the open slope, clear of the courtyard's undead")
MISS_WORDS = ["Miss", "Resist", "Dodge", "Parry", "Block", "Evade", "Immune", "Deflect", "Absorb", "Reflect"]  # the wire's words for a launch that did not hit (wire.rs miss_word)
AURAS = [26613, 6016]  # the strike and Pierce Armor: the only auras of the fight that sit on One
CPP_WORLDS = ["i1", "i2", "w2", "local"]  # a C++ world (local: any other server, taken as a C++ world as before)
ROWS_WORLDS = ["i3", "w1"]  # a rows world: the module not loaded, the rows package applied
MODE_WORLD = "World"

LUA_RK = (
    "trtYl = {} trtDie = {} trtGX = nil trtGY = nil trtGZ = nil trtNi = nil trtAi = nil trtSwing = nil trtA = nil trtArm = false trtBX = nil trtBY = nil trtSX = nil trtSY = nil trtSZ = nil "
    "trtAd = 0 trtAS = 0 trtAQ = 0 trtAI = 1 trtAN = { '" + SPIRIT + "', '" + SHADOW + "' } trtD = nil trtH8 = nil trtKd0 = 0 trtHP0 = nil trtHc = nil trtHx = nil trtSO = nil "
    # the record: the boss's yells, the shadow's emote, the boss emote (a yell, a say and an emote are all listened to, the text decides the key, the event is kept), the `.gps` parse,
    # the replies of `.npc info` and `.npc aiinfo`, the "X dies." lines, the player's auto-attack state and the pull's clock (PLAYER_REGEN_DISABLED, armed by the step)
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
    # the boss's health from the `.npc info` line `Health (base): B. (max): M. (current): C.` (the HP pushes' exact edge is computed from it);
    # anchored on `Health`: the `Mana (base) ... (max) ... (current)` line right after it would overwrite the read
    "local _, _, hx, hc = string.find(m, 'Health %(base%): %d+%. %(max%): (%d+)%. %(current%): (%d+)') if hc then trtHx = tonumber(hx) trtHc = tonumber(hc) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(m, '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 end "
    "else local lm = string.lower(m) local k = nil "
    "if string.find(lm, 'defile these lands', 1, true) or string.find(lm, 'filthy footsteps', 1, true) then k = 'agg' "
    "elseif string.find(lm, 'rise, spirits', 1, true) or string.find(lm, 'spirits, rise', 1, true) then k = 'sum' "
    "elseif string.find(lm, 'i have failed', 1, true) or string.find(lm, 'is not... well', 1, true) then k = 'dth' "
    "elseif string.find(lm, 'becomes angered', 1, true) then k = 'ang' "
    "elseif string.find(lm, 'shadow appears next to', 1, true) then k = 'shd' end "
    "if k then table.insert(trtYl, { GetTime(), k, event }) end end end end) end "
    "trtYl = {} trtDie = {} return 'rk watch' end "
    # the texts of key k heard between lo and hi seconds after the clock `base` (default: the pull's clock trtA; -1 when the clock was never set, never a silent zero)
    "function trtcnt(k, lo, hi, base) base = base or trtA if not base then return -1 end local n = 0 for i = 1, table.getn(trtYl) do local r = trtYl[i] "
    "if r[2] == k then local d = r[1] - base if d >= lo and d <= hi then n = n + 1 end end end return n end "
    # a unit as the lead sees it: the selected unit is the name, alive, in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'rk unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'rk unit=dead' end return 'rk unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the swing: started once, never toggled off
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    # one tick that puts the lead back on the boss after a read on himself: the boss picked by name and in reach (the face and the swing follow)
    "function trtback() if UnitName('target') ~= '" + BOSS + "' or UnitHealth('target') <= 0 then TargetByName('" + BOSS + "', true) return false end "
    "if CheckInteractDistance('target', 3) then return true end return false end "
    # the boss's own spot from its `.gps` (trtGX, trtGY, read with the boss selected) is kept as the home of the Evade; the stand is the fixed,
    # floor-checked point STAND_XY (its hop is a literal `.go xyz` line of the card)
    "function trtstand() if not (trtGX and trtGY) then return 'rk stand=noread' end trtBX = trtGX trtBY = trtGY "
    "trtSX = " + repr(STAND_XY[0]) + " trtSY = " + repr(STAND_XY[1]) + " return 'rk stand=set' end "
    # the boss is home: its `.gps` (the boss is the selection) within 3 yd of the spot read in the Setup; one `.gps` a tick, read on the next
    "function trthome() if UnitName('target') ~= '" + BOSS + "' or UnitHealth('target') <= 0 then TargetByName('" + BOSS + "', true) return false end "
    "if trtGX and trtBX then local d = math.sqrt((trtGX - trtBX) ^ 2 + (trtGY - trtBY) ^ 2) trtGX = nil if d <= 3 then trtHm = true return true end end "
    "SendChatMessage('.gps', 'SAY') return false end "
    # the Restore's loop: a spirit or a shadow left in reach picked by name one tick, killed the next (the pick reaches the server before the line); three picks in a row
    # that find none end a name's turn; at most 16 kills
    "function trtadd() if trtAd >= 16 then return true end if trtAS == 1 then trtAS = 0 local n = trtAN[trtAI] "
    "if UnitExists('target') and UnitName('target') == n and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') trtAd = trtAd + 1 trtAQ = 0 return false end "
    "trtAQ = trtAQ + 1 if trtAQ >= 3 then trtAQ = 0 trtAI = trtAI + 1 if trtAI > 2 then return true end end return false end "
    "TargetByName(trtAN[trtAI], true) trtAS = 1 return false end "
    "return 'rk helpers'")


def hold(secs, mk=None):
    return hold_until("trtA", secs, mk=mk, c="a+%g" % secs)


def aura_premise_unit(tag, who):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on %s answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged" % who)


def boss_auras(tag, what):
    """`.list auras` on the selected unit (no self-pick): marks `tag` .. `tag`e."""
    return [mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def wire(am, text, plus, within, quote, mn=1, mx=None, per_unit=False, per_caster=False, any_=None):
    return E(text, "wire", anchor=ATT, after=am, plus=plus, within=within, mn=mn, mx=mx, per_unit=per_unit, per_caster=per_caster, any_=any_, quote=quote)


def nowire(am, text, plus, within, quote, without=None):
    return F(text, "wire", anchor=ATT, after=am, plus=plus, within=within, without=without, quote=quote)


def unaura_all():
    out = [SELF, w(0.5)]
    for sp in AURAS:
        out += [say(".unaura %d" % sp, "FALLBACK: the aura %d goes (One has it only by this card's fight)" % sp), w(0.5)]
    return out


def stand_read(tag, what="One's place, the stand's landing"):
    """One's own place by `.gps` (self-pick first) and its distance from the stand (trtSX, trtSY): `rk <tag> ok=yes` within 3 yd."""
    return [SELF, w(0.3), lua("trtGX = nil trtGY = nil trtGZ = nil return 'rk %s armed'" % tag), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3),
            lua("if not (trtGX and trtSX) then return 'rk %s ok=no noread' end local d = math.sqrt((trtGX - trtSX) ^ 2 + (trtGY - trtSY) ^ 2) "
                "if d <= 3 then return 'rk %s ok=yes d=' .. string.format('%%.1f', d) end return 'rk %s ok=no d=' .. string.format('%%.1f', d)" % (tag, tag, tag),
                "the distance of One's place from the stand"), w(1), mark(tag + "e")]


def pull_acts(pm, mk):
    """The pull as a player makes it: the clock is armed (the client sets it at PLAYER_REGEN_DISABLED, the call of the boss's attack start), the boss is picked and One holds melee,
    which walks him in from the stand; the boss attacks him once he is in its sight. Then the swing starts once, in reach, after the turn."""
    return ([lua("trtA = nil trtArm = true trtSwing = nil trtYl = {} return 'rk %s armed'" % mk,
                 "armed: the pull's clock is set in the client when One's combat begins (PLAYER_REGEN_DISABLED), the server call of the boss's attack start")]
            + pick_unit(BOSS)
            + [A({"melee": True}, "One holds melee with the boss: the hold walks him in from the stand and keeps him in reach and facing"), mark(pm),
               wait_for("wire", ATT, 15, after=pm, c="the boss attacks One on the way in (both worlds: the default AI attacks too), at most 15 s; its time is the mark %s" % mk),
               mark(mk),
               until("return trtA ~= nil", every=0.1, mx=10, c="the client's clock of the pull: PLAYER_REGEN_DISABLED fires a frame or more after the attack start, at most 1 s"),
               lua("trtArm = false if trtA then return 'rk %s client' end trtA = GetTime() return 'rk %s late'" % (mk, mk),
                   "the clock is set by the client at the pull; only if the event never came is it stamped here, late, and the line says so"),
               until("return trtback()", every=0.5, mx=40, c="the boss is picked and within 9.9 yd (never from beyond reach), at most 20 s")]
            + face_swing(0.5))


def card_reaver():
    # ---- Setup: god mode, the hop to the boss, the premises, the AI read, the stand 35 yd off, GM off
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_RK, "the card's Lua helpers: the record of the yells and emotes, `.gps`, `.npc info`, `.npc aiinfo` and the \"dies\" lines, the swing, the stand, the home test, the add loop"),
            lua("trtHP0 = UnitHealthMax('player') return trtwatch() .. ' hp0=' .. trtHP0", "the record is armed; One's own health pool is kept for the Restore"),
            SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp); One is the selection, so the command names him"), w(1),
            say(".go creature %d" % BOSS_GUID, "FALLBACK, setup: the hop to the boss's spot (no game_tele names the place; it stands at the Karazhan door)"), w(8)]
    acts += pick_unit(BOSS) + [lua("TargetByName('%s', true) if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'rk setup respawn=sent' end return 'rk setup respawn=none'" % (BOSS, BOSS),
                                   "FALLBACK, setup: a boss left dead by an earlier run is respawned (sent only while the selection is the dead boss)"), w(3)]
    acts += pick_unit(BOSS) + lread("v0", "return trtunit('%s')" % BOSS, "the boss: alive and out of combat after the hop")
    acts += npcinfo("ni0", "FALLBACK, a GM read: the boss's entry and faction")
    acts += aiinfo_read("the selected Dark Reaver of Karazhan")
    acts += lread("ca", "return 'rk ca ok=' .. (UnitCanAttack('player', 'target') and 'yes' or 'no') .. ' end'", "S7: One can attack the boss (faction 73)", wait=0.5)
    acts += boss_auras("b0", "the boss's own auras, recorded (B5, D15: the steed at the world start is recorded, not judged)")
    acts += [lua("trtGX = nil trtGY = nil trtGZ = nil return 'rk bg armed'"), mark("bg"), say(".gps", "FALLBACK, a GM read: the boss's own spot (the selection is the boss), the stand and the home of the Evade are built from it"),
             until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3),
             lua("if not trtGX then return 'rk bg ok=no noread' end local d = math.sqrt((trtGX - (%g)) ^ 2 + (trtGY - (%g)) ^ 2) "
                 "if d <= 5 then return 'rk bg ok=yes d=' .. string.format('%%.1f', d) end return 'rk bg ok=no d=' .. string.format('%%.1f', d)" % SPAWN_XY,
                 "the boss's spot is within 5 yd of its spawn row (S1)"), w(1), mark("bge")]
    acts += [lua("return trtstand()", "the boss's spot is kept as the Evade's home; the stand is the fixed point"),
             say(STAND_GO, "FALLBACK, setup: the hop to the stand, 36 yd WSW of the boss on the open slope, the server's floor + 0.25 (rk_floor.tsv)"), w(3)]
    acts += stand_read("p1")
    acts += unaura_all() + auras_read("a0", "One's own auras: none of the fight's before the run")
    acts += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, setup: a 500000 pool (it sets health and max): up to twelve spirits and three shadows join the boss"), w(1)]
    acts += lread("hp0", "return 'rk hp0 max=' .. (UnitHealthMax('player') >= 500000 and 'ok' or 'low') .. ' end'", "the pool is 500000")
    acts += [CLEAR, w(0.5)] + list(GM_OFF) + [w(2), mark("su")]
    chk = [E("rk unit=ok idle", "lua", after="v0", before="v0e", mn=1, premise=True, quote="S1: the boss is alive and not in combat after the hop (a dead one is respawned first); otherwise cannot judge"),
           E("Entry: %d" % BOSS_ENTRY, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the selected unit is entry 80936 (`.npc info`)"),
           E("rk ca ok=yes", "lua", after="ca", before="cae", mn=1, premise=True, quote="S7: One can attack the boss (`UnitCanAttack`; faction 73, hostile to both factions); otherwise the pull cannot be judged"),
           E("rk bg ok=yes", "lua", after="bg", before="bge", mn=1, premise=True, quote="S1: the boss stands within 5 yd of its spawn row (-11120.1, -2011.99); otherwise the stand is not 31 to 41 yd from it and the home test is built from another place")]
    chk += [E("AIName: ", "chat", after="ai", before="aie", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode, judged by the World step)")]
    chk += [aura_premise_unit("a0", "One")]
    chk += [F("id: %d " % sp, "chat", after="a0", before="a0e", premise=True,
              quote="One has no aura %d before the run (`.unaura` first); otherwise the fight's aura cannot be told from a leftover" % sp) for sp in AURAS]
    chk += [E("rk hp0 max=ok", "lua", after="hp0", before="hp0e", mn=1, premise=True, quote="One's pool is 500000; otherwise the fight cannot be survived on the played path"),
            E("rk p1 ok=yes", "lua", after="p1", before="p1e", mn=1, premise=True, quote="the stand was reached: One stands within 3 yd of the point; otherwise the walk in cannot be judged"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: the hop to the boss, god mode, the premises, the AI class recorded, a 500000 pool, a stand 35 yd off, GM off", acts, chk, control=True, timeout=220)

    # ---- Pull and Fight: the walk in, the pull (F1, F2, F24) and the timed fight (F3-F6, F8, F9, F11-F13), anchored on the boss's own attack line
    a = pull_acts("pm", "a")
    a += [hold(2)] + boss_auras("b2", "the boss's own auras at a+2: the steed 46224 is gone (F2)")
    a += [hold(20, mk="g20")]
    a += [hold(25), pick(SPIRIT), w(0.3)] + boss_auras("sp", "a Forlorn Spirit's auras at a+25: Ghost Visual 22650 (F8)") + back_on_boss()
    a += [hold(29)] + boss_auras("b29", "the boss's own auras at a+29: Nimble Reflexes 6264 (F4, cast at a+26.5)")
    a += [hold(40, mk="g40"), SELF, w(0.5), say(".modify hp 500000", "FALLBACK, a+40: the pool is whole again for the second and third wave (it sets health and max)"), w(1)] + back_on_boss()
    a += [hold(79)]
    a += lread("f1", "return 'rk f1 agg=' .. trtcnt('agg', -1, 2) .. ' end'", "F1: the aggro yells heard in a-1..a+2 (by the text; any chat event)", wait=0.5)
    a += lread("f5", "return 'rk f5 w1=' .. trtcnt('sum', 19, 21.5) .. ' w2=' .. trtcnt('sum', 39, 41.5) .. ' w3=' .. trtcnt('sum', 59, 61.5) .. ' all=' .. trtcnt('sum', 0, 78) .. ' end'",
               "F5: the summon yells heard in the three windows and in a..a+78", wait=0.5)
    a += lread("f12", "return 'rk f12 w1=' .. trtcnt('shd', 24, 27.5) .. ' w2=' .. trtcnt('shd', 45, 56.5) .. ' w3=' .. trtcnt('shd', 67, 78.5) .. ' end'",
               "F12: the shadow's emote heard in the three shadow windows (+1 s)", wait=0.5)
    a += gps_probe("gpf") + [A({"melee": False}, "the melee hold ends")]
    c = [E(ATT, "wire", after="pm", within=17, mn=1, quote="F24: the boss attacks One (wire `attack start by 80936 on player`); both worlds, the default AI attacks too"),
         F("rk a late", "lua", after="a", within=15, quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late by the wait's polling is a late clock and the reads cannot be judged"),
         F("attack start by", "wire", after="pm", before="gpf", without=NOT_ATT,
           quote="Pull: no creature but the boss, its spirits and its shadows attacks One from the pull to the end of the `.gps` probe (a hostile near the door is named by this clause, SHEET 6.6; One's own swing is no attacker)"),
         # F1, F2
         E("rk f1 agg=1 end", "lua", after="f1", before="f1e", mn=1,
           quote="F1: one aggro yell, \"Mortals shall not defile these lands!\" or \"You desecrate the Master's lands with your filthy footsteps!\" (`bdr:87-89`, `bdr:37-38`; benilla, unverified), in a-1..a+2"),
         aura_premise_unit("b2", "the boss"),
         F("id: 46224 ", "chat", after="b2", before="b2e", quote="F2: the steed 46224 is off the boss at a+2 (`bdr:91`)"),
         # F3
         nowire("pm", "spell 20684 by %d" % BOSS_ENTRY, 0, 9, "F3: no Cleave 20684 before a+9 (`bdr:169-175`, 10 s from the first update with a victim)"),
         wire("pm", "spell 20684 by %d" % BOSS_ENTRY, 9, 4.5, "F3: the first Cleave 20684 in a+9..a+13.5 (10000 ms, `bdr:78`, `bdr:169-175`; 20684 is an on-next-swing spell (attributes 0x4), so its line comes at the boss's next swing, up to its 2.0 s attack time later)"),
         wire("pm", "spell 20684 by %d hit on player" % BOSS_ENTRY, 9, 69, "F3: five to seven Cleaves 20684 on One in a+9..a+78, any result (the first queued at 10 s, then every 10 to 16 s, re-armed when `DoCastSpellIfCan` queues it; each line up to one 2.0 s swing after its queue)", mn=5, mx=7,
              any_=["spell %d by %d %s on player" % (20684, BOSS_ENTRY, wd) for wd in MISS_WORDS])]
    c += gap_checks("spell 20684 by %d" % BOSS_ENTRY, 7.5, 19.5, ["g20", "g40"], "F3", "10000 to 16000 ms between the queues, `bdr:173`, and each line up to one 2.0 s swing after its queue (on next swing), so 8 to 18 s between the lines, half a second wider below; the first line past the mark is the anchor")
    c += [  # F4
        wire("pm", "spell 6264 by %d" % BOSS_ENTRY, 25.5, 2.5, "F4: Nimble Reflexes 6264 in a+25.5..a+28 (26500 ms, `bdr:178-184`)"),
        wire("pm", "spell 6264 by %d" % BOSS_ENTRY, 52, 6, "F4: the next Nimble Reflexes in a+52..a+58 (26500 to 30000 ms after the first, `bdr:182`)"),
        aura_premise_unit("b29", "the boss"),
        E("id: 6264 ", "chat", after="b29", before="b29e", mn=1, quote="F4: the parry aura 6264 is on the boss at a+29 (`.list auras`)"),
        # F5
        E("rk f5 w1=1 w2=1 w3=1 all=3 end", "lua", after="f5", before="f5e", mn=1,
          quote="F5: one summon yell, \"Rise, spirits. Defend the Master's lands!\" or \"Spirits, rise, and drive back this rabble!\" (`bdr:194-200`, `bdr:40-41`; benilla, unverified), in each of a+19..a+21.5, a+39..a+41.5 and a+59..a+61.5, and three in a..a+78")]
    for lo, nm in [(21, "first"), (43, "second"), (65, "third")]:
        c += [wire("pm", "seen %d" % SPIRIT_ENTRY, lo, 2.5, "F6: four new Forlorn Spirits 80937 are seen in a+%d..a+%.1f (the %s wave, four `SummonCreature` at 5 yd N, S, E, W, `bdr:203-261`)" % (lo, lo + 2.5, nm), mn=4, per_unit=True),
              wire("pm", "spell 23700 by %d" % SPIRIT_ENTRY, lo, 2.5, "F8: Twisting Nether 23700 from the spirits in a+%d..a+%.1f (four lines, one self-cast each, `bdr:240`)" % (lo, lo + 2.5), mn=4),
              wire("pm", "target %d -> player" % SPIRIT_ENTRY, lo, 3, "F9: the four spirits attack One in a+%d..a+%.1f: four spirits, each with its target on One (`target 80937 -> player`, the target `Unit::Attack` sets, `U:5160`) or its own attack start (`bdr:253-254`). The attack start alone is not counted: `SendMeleeAttackStart` goes only to a player whose visible list already holds the unit (`Obj:1937`), and a spirit attacks in the update that summons it, before One's client has it, so most of a wave's attack starts never reach the wire (one of four, or none, on i1 2026-11-22)" % (lo, lo + 3), mn=4, per_caster=True, any_=["attack start by %d on player" % SPIRIT_ENTRY])]
    c += [nowire("pm", "seen %d" % SPIRIT_ENTRY, 0, 21, "F6: no spirit is seen before a+21 (the first wave is at 22 s from the first update, `bdr:258`)"),
          aura_premise_unit("sp", "the selected spirit"),
          E("id: 22650 ", "chat", after="sp", before="spe", mn=1, quote="F8: Ghost Visual 22650 is on a spirit at a+25 (`bdr:239`)"),
          # F11, F12, F13
          nowire("pm", "seen %d" % SHADOW_ENTRY, 0, 24, "F11: no Lurking Shadow 81266 is seen before a+24 (the first is at 25 s, `bdr:264-288`)"),
          wire("pm", "seen %d" % SHADOW_ENTRY, 24, 2.5, "F11: one new Lurking Shadow in a+24..a+26.5", mx=1, per_unit=True),
          wire("pm", "seen %d" % SHADOW_ENTRY, 45, 10.5, "F11: one new Lurking Shadow in a+45..a+55.5 (2 to 10 s after the second wave, `bdr:285`)", mx=1, per_unit=True),
          wire("pm", "seen %d" % SHADOW_ENTRY, 67, 10.5, "F11: one new Lurking Shadow in a+67..a+77.5 (after the third wave)", mx=1, per_unit=True),
          E("rk f12 w1=1 w2=1 w3=1 end", "lua", after="f12", before="f12e", mn=1,
            quote="F12: the emote \"A $c shadow appears next to $N...\" (token-free part \"shadow appears next to\", `bdr:346`; benilla, unverified) once in each of the three shadow windows, +1 s"),
          wire("pm", "target %d -> player" % SHADOW_ENTRY, 24, 3, "F13: the shadow attacks One in a+24..a+27: its target on One (`target 81266 -> player`, the target `Unit::Attack` sets, `U:5160`) or its attack start (`bdr:280-282`); like a spirit's, the shadow's attack start comes in the update that summons it and does not reach One (`Obj:1937`)", any_=[SHADOW_ATT]),
          wire("pm", "target %d -> player" % SHADOW_ENTRY, 45, 11, "F13: the second shadow attacks One in a+45..a+56 (its target on One, or its attack start)", any_=[SHADOW_ATT]),
          wire("pm", "target %d -> player" % SHADOW_ENTRY, 67, 11, "F13: the third shadow attacks One in a+67..a+78 (its target on One, or its attack start)", any_=[SHADOW_ATT])]
    fight = Step("Pull and Fight", "Pull and Fight: the walk in, the aggro yell, the steed off, Cleave, Nimble Reflexes, the summon yell, three waves of four spirits with Ghost Visual and Twisting Nether, three Lurking Shadows with their emote (F1-F6, F8, F9, F11-F13)", a, c, timeout=300)

    # ---- Evade: the boss loses its only target (B1, B2)
    a = [mark("e"), say(".gm on", "FALLBACK, a GM act: the boss loses its only target (a GM is no threat), so it evades at its next update (SHEET 7.7)"), w(1),
         say(STAND_GO, "FALLBACK, a GM act: the hop to the stand, beyond the aggro of the boss going home, so One can be a player again at once"), w(1),
         mark("eo"), say(".gm off", "One is a player at e+2: a GM sees a despawned unit (`Cr:2454`), a player does not, and `.gm off` refreshes his view at once, so the despawns reach the wire here"), w(2),
         say(".gm on", "FALLBACK, a GM act: One is a GM again from e+4 until the Re-pull's `.gm off`, so no add that comes back (the C++ `ForcedDespawn` lets a summon respawn about 4.6 s later, until its own 5 s out-of-combat despawn) can pull him at the stand"), w(1)]
    a += pick_unit(BOSS) + boss_auras("b3", "the boss's own auras at about e+5: the steed 46224 is back (B2)")
    a += [lua("trtGX = nil trtHm = false return 'rk home armed'"), until("return trthome()", every=1.5, mx=20, c="the boss walks home: its `.gps` within 3 yd of the spot read in the Setup, at most 30 s")]
    a += lread("hm", "return 'rk hm ok=' .. (trtHm and 'yes' or 'no') .. ' end'", "the boss is home (the loop ended on its test, not on its maximum)", wait=0.5)
    c = [E("dead %d " % SPIRIT_ENTRY, "wire", any_=["hp- %d 0/" % SPIRIT_ENTRY, "gone %d " % SPIRIT_ENTRY], after="e", within=4.5, mn=4, per_unit=True,
           quote="B1: the Forlorn Spirits of the Fight are gone in e..e+4.5, read as their death on the wire (`hp- 80937 0/`, the GM view after the second `.gm on` at about e+4) or as the object leaving the view (`gone 80937`, run 20261218-150635: three died in view at e+0.06, eight went at e+3.9); the despawn of a summon is a death to a client that no longer sees it, not an object destroy, and the summon respawns after it, lab run 20261218-125954) (`DespawnAdds` within 200 yd, `bdr:94-108`; each add unsummoned, `Cr:2342` -> `TS:245`, off the map at once, never respawned; the rows' DESPAWN_CREATURE takes the same call, `SC:1770`): One is a GM at e and a player again at e+2 (`.gm off` refreshes his view at once); an add left alive goes only by its 5 s out-of-combat despawn (`TS`), never before e+5"),
         E("dead %d " % SHADOW_ENTRY, "wire", any_=["hp- %d 0/" % SHADOW_ENTRY, "gone %d " % SHADOW_ENTRY], after="e", within=4.5, mn=1, per_unit=True, quote="B1: the Lurking Shadows of the Fight are gone in e..e+4.5, read as the spirits are, as a death on the wire (`hp- 81266 0/`; `bdr:94-108`)"),
         aura_premise_unit("b3", "the boss"),
         E("id: 46224 ", "chat", after="b3", before="b3e", mn=1, quote="B2: the steed 46224 is on the boss again at about e+5 (`bdr:106`, `bdr:74`: cast triggered after the auras are cleared)"),
         E("rk hm ok=yes", "lua", after="hm", before="hme", mn=1, premise=True, quote="the boss is home: its `.gps` within 3 yd of the spot read in the Setup; otherwise the re-pull starts on a walking boss")]
    evade = Step("Evade", "Evade: One is a GM, the boss evades; One hops to the stand and is a player for 2 s; every spirit and shadow is despawned and the boss is mounted again (B1, B2)", a, c, timeout=150)

    # ---- Re-pull: the evade re-armed the boss (B3)
    a = [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, a GM act: the pool is whole again for the second fight"), w(1),
         say(STAND_GO, "FALLBACK, a GM act: the hop to the stand again"), w(3)]
    a += stand_read("rp") + pick_unit(BOSS) + hp_read("rh", "FALLBACK, a GM read: the boss's exact health before the re-pull, whole (the rows take the pull's health as the strike's first mark, the C++ 100 %; F19's exact edge is judged from a whole pull)")
    a += [CLEAR, w(0.5)] + list(GM_OFF) + [w(2)]
    a += pull_acts("pm2", "p")
    a += [hold(2)] + boss_auras("b4", "the boss's own auras at p+2: the steed 46224 is off again (B3)")
    a += [hold(4)] + lread("f1b", "return 'rk b3 agg=' .. trtcnt('agg', -1, 2) .. ' end'", "B3: the aggro yells heard in p-1..p+2", wait=0.5)
    a += [A({"melee": False}, "the melee hold ends")]
    c = [E(ATT, "wire", after="pm2", within=17, mn=1, premise=True, quote="the boss attacks One again after the evade (wire `attack start by 80936 on player`); otherwise the re-pull cannot be judged"),
         E("rk rp ok=yes", "lua", after="rp", before="rpe", mn=1, premise=True, quote="the stand was reached again: One stands within 3 yd of the point; otherwise the re-pull cannot be judged"),
         E("(max): %d. (current): %d." % (BOSS_HP, BOSS_HP), "chat", any_=["(max): %d. (current): %d." % (h, h) for h in (BOSS_HP - 1, BOSS_HP + 1)], after="rh", before="rhe", mn=1, premise=True,
           quote="the boss is whole before the re-pull (`.npc info`: max and current health equal and within 1 of 1610432, the Tortoise value; the rows world may print 1610433 until the health multiplier's rounding is fixed; the evade's regeneration filled it), so both modes take the strike's first mark at the maximum (the C++ 100 % from `SetDefaults`, `bdr:87`; the rows the health at the pull); otherwise F19's exact edge cannot be judged"),
         F("rk p late", "lua", after="p", within=15, quote="the clock of the re-pull is the client's own combat start; a late stamp is a late clock"),
         E("rk b3 agg=1 end", "lua", after="f1b", before="f1be", mn=1,
           quote="B3: the evade re-armed the aggro: one aggro yell in p-1..p+2 (`bdr:69-92`; benilla, unverified)"),
         aura_premise_unit("b4", "the boss"),
         F("id: 46224 ", "chat", after="b4", before="b4e", quote="B3: the boss dismounts again at the second pull (`bdr:91`)")]
    repull = Step("Re-pull", "Re-pull: One at the stand again, GM off, the boss yells and dismounts again (B3)", a, c, timeout=200)

    # ---- HP pushes: the boss's health by `.damage` on it alone, One's swing off (F19, F20, F21)
    # A `.damage` push starts One's swing on the server (`attack start by player` with the push), so each push is followed
    # 0.4 s later by the swing stopped again, before his first swing lands (about 1.3 s after the push).
    def swing_off(mk_):
        return [w(0.4), lua("if trtSwing then AttackTarget() return 'rk %s sw stop' end return 'rk %s sw none'" % (mk_, mk_),
                            "the push started One's swing on the server; it goes off again before his first swing lands")]
    # The swing stays off for the whole step (the Re-pull's melee hold let go of it): the pushes are then the only damage the boss takes, so its
    # health is exactly what they leave, and no swing moves Pierce Armor's record or its 10 s gate. The first push is computed from the boss's
    # exact health (`.npc info`) to leave 1449389; one point more crosses the 10 % step.
    a = [A({"melee": True}, "One holds melee with the boss again (in reach and facing; his swing stays off)"),
         until("return trtback()", every=0.5, mx=40, c="the boss is picked and within 9.9 yd, at most 20 s"), FACE, w(0.5),
         lua("if trtSwing then AttackTarget() return 'rk sw stop' end return 'rk sw none'",
             "One's swing is off (the Re-pull's let-go stopped it; pressed again only if it is still on)"), w(1.5)]
    a += lread("sw", "trtSO = GetTime() return 'rk sw off=' .. (trtSwing and 'no' or 'yes') .. ' end'",
               "the swing is off; its clock: no swing after it, so no Pierce Armor of a swing after it", wait=0.5)
    a += [hold_until("trtSO", 11, c="sw+11: 11 s or more since any swing, so a Pierce Armor a swing fired has let go of its 10 s gate on both modes")]
    a += hp_read("hc", "FALLBACK, a GM read: the boss's exact health (no damage reaches it from here to the push)")
    a += [mark("x0"),
          lua("if not (trtHc and trtHx and trtHx == trtHc and math.abs(trtHx - %d) <= 1) then return 'rk x0 noread' end local n = trtHc - %d "
              "if n < 128836 or n > 161044 then return 'rk x0 off n=' .. n .. ' end' end SendChatMessage('.damage ' .. n, 'SAY') return 'rk x0 sent n=' .. n .. ' end'" % (BOSS_HP, STRIKE_EDGE),
              "FALLBACK, a GM act: the boss to exactly %d health by a plain `.damage` of its read health less %d, the boss the selection; one unit, never an area" % (STRIKE_EDGE, STRIKE_EDGE))]
    a += swing_off("x0") + [w(11.0)]
    a += lread("xs", "return 'rk xs sw=' .. (trtSwing and 'on' or 'off') .. ' end'", "One's swing is still off right before the one-point push (no swing has moved the boss off 1449389)", wait=0.1)
    a += [mark("x1"), say(".damage 1", "FALLBACK, a GM act: one point more, the boss to %d (89.9999466 %%), 11.5 s after the push before" % (STRIKE_EDGE - 1))]
    a += swing_off("x1") + [w(2.6)]
    pushes = [("h0", 128835), ("h1", 64418), ("h2", 193252), ("h3", 193252), ("h4", 193252), ("h5", 193252), ("h6", 193252)]
    for mk_, amt in pushes:
        a += [mark(mk_), say(".damage %d" % amt, "FALLBACK, a GM act: %d off the boss's 1610432 (%.0f %%), the boss is the selection; one unit, never an area" % (amt, 100.0 * amt / 1610432))]
        a += swing_off(mk_) + [w(2.6)]
    a += [mark("h7"), lua("trtH8 = GetTime() return 'rk h7 clock'", "the clock of the last push, set before the line"), say(".damage 64418", "FALLBACK, a GM act: 64418 off the boss (to 14 %), below the anger's 15 %")]
    a += swing_off("h7") + [w(1.6)]
    a += boss_auras("ha", "the boss's own auras at h7+2: Furious Anger 16791 and Deterrence 19263 (F20)")
    a += lread("f20", "return 'rk f20 in=' .. trtcnt('ang', -0.5, 2.5, trtH8) .. ' pre=' .. trtcnt('ang', -1000000, -0.5, trtH8) .. ' end'", "F20: the anger emote heard in h7..h7+2.5, and none before the last push", wait=0.5)
    a += [A({"melee": False}, "the melee hold ends")]
    strike, pierce = "spell 26613 by %d" % BOSS_ENTRY, "spell 6016 by %d" % BOSS_ENTRY
    c = [E("rk sw off=yes", "lua", after="sw", before="swe", mn=1, premise=True,
           quote="One's swing is off for the whole step, so the pushes are the only damage the boss takes (its health is what they leave, and no swing moves Pierce Armor's record or gate); otherwise the exact edge and the record cannot be judged"),
         E("rk x0 sent", "lua", after="x0", within=2, mn=1, premise=True,
           quote="the boss's health was read (`.npc info`, max parsed into trtHx, whole and within 1 of 1610432: the rows world may print 1610433 until the health multiplier's rounding is fixed) and the push to 1449389 sent: 128836 to 161044 (the re-pull's swings took under 2 %), so the push is over 300, over any swing's record, and over the 128835 push after it; otherwise F19's edge and F21's record cannot be judged"),
         E("rk xs sw=off end", "lua", after="xs", before="xse", mn=1, premise=True,
           quote="One's swing is off right before the one-point push (each push's started swing stopped before it lands), so the boss still stands at exactly 1449389; otherwise the exact 10 % step cannot be judged"),
         E("rk f20 in=1 pre=0 end", "lua", after="f20", before="f20e", mn=1,
           quote="F20: the boss emote \"$n becomes angered!\" (token-free part \"becomes angered\", `bdr:298`; benilla, unverified) in h7..h7+2.5 and none before"),
         # F19, the exact 10 % step
         F(strike, "wire", after="x0", before="x1",
           quote="F19: no Unbalancing Strike 26613 while the boss stands at 1449389, from the push to the next, 11.5 s (90.0000076 %: 161043 lost, under 10 % of 1610432; the C++ `100 - 90.0000076 >= 10` is false, `bdr:192`, and so is the rows' condition 65 value2 1 `(mark - health) * 100 >= max * 10`, the mark at the maximum on both)"),
         E(strike, "wire", after="x1", within=2.5, mn=1, mx=1,
           quote="F19: one Unbalancing Strike 26613 in x1..x1+2.5 after one point more (1449388, 89.9999466 %: 161044 lost, the exact 10 % step on both modes, `bdr:192-196`; the C++ mark is then 89, the rows' 1449388)"),
         # F21, Pierce Armor on the hit record
         E(pierce, "wire", after="x0", within=2.5, mn=1, mx=1,
           quote="F21: one Pierce Armor 6016 on One in x0..x0+2.5 after the push to 1449389 (a plain `.damage` of 128836 to 161043: 300 or more and at least the record, 11 s or more after the last swing, `bdr:146-157`; the rows' event 5503488, minimum 300, record mode)"),
         F(pierce, "wire", after="x1", within=2.5,
           quote="F21: no Pierce Armor after the one-point push (under 300, `bdr:148`), 11.5 s after the last Pierce (the 10 s gate open on both modes)"),
         F(pierce, "wire", after="h0", within=2.5,
           quote="F21: no Pierce Armor after the 128835 push (300 or more but under the record of the x0 push, `bdr:148`), about 14.5 s after the last Pierce (the gate open)"),
         E(pierce, "wire", after="h2", within=2.5, mn=1, mx=1,
           quote="F21: one Pierce Armor after the first 193252 push (at least the record, about 20.5 s after the last Pierce, `bdr:146-157`): the record rises; the later 193252 pushes come 3 to 12 s after it and are recorded, not judged (the C++ gate counts whole wall-clock seconds, 9 to 10 s)"),
         F(strike, "wire", after="h0", within=2.5, quote="F19: no Unbalancing Strike 26613 after the 8 % push (to 82 %: 8 points lost since the strike at x1, 7 by the C++ truncated mark 89, `bdr:192`)")]
    for i in range(1, 7):
        why = "the 4 % push (to 78 %: 12 lost, 11 by the C++ mark)" if i == 1 else "a 12 %% push (to %d %%)" % (78 - 12 * (i - 1))
        c.append(E(strike, "wire", after="h%d" % i, within=2.5, mn=1,
                   quote="F19: one Unbalancing Strike 26613 in h%d..h%d+2.5 after %s (the strike at every 10 %% lost, `bdr:192-196`; these pushes sit 1 to 2 %% off the edge, D13)" % (i, i, why)))
    c += [F(strike, "wire", after="h7", within=2.5, quote="F19: no strike after the 4 % push to 14 % (4 points lost since the last strike, 3 by the C++ mark)"),
          E("spell 16791 by %d" % BOSS_ENTRY, "wire", after="h7", within=2.5, mn=1, quote="F20: Furious Anger 16791 in h7..h7+2.5 (below 15 %, `bdr:296-301`)"),
          E("spell 19263 by %d" % BOSS_ENTRY, "wire", after="h7", within=2.5, mn=1, quote="F20: Deterrence 19263 in h7..h7+2.5 (`bdr:296-301`)"),
          F("spell 16791 by %d" % BOSS_ENTRY, "wire", after="x0", before="h7", quote="F20: no Furious Anger before the last push (x0..h7)"),
          F("spell 19263 by %d" % BOSS_ENTRY, "wire", after="x0", before="h7", quote="F20: no Deterrence before the last push (x0..h7)"),
          aura_premise_unit("ha", "the boss"),
          E("id: 16791 ", "chat", after="ha", before="hae", mn=1, quote="F20: Furious Anger 16791 is on the boss at h7+2"),
          E("id: 19263 ", "chat", after="ha", before="hae", mn=1, quote="F20: Deterrence 19263 is on the boss at h7+2")]
    pushes_step = Step("HP pushes", "HP pushes: One's swing off; the boss to exactly 1449389 (no strike; Pierce Armor on the record push), one point more (the strike; no Pierce under 300), then 82, 78, 66, 54, 42, 30, 18 and 14 per cent: the strike at each 10 per cent lost, Pierce Armor under the record and on a new one, the anger below 15 (F19, F20, F21)", a, c, timeout=180)

    # ---- Kill: the death (K1-K3)
    a = [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, a GM act: the pool is whole for the kill's last spirits and shadows"), w(1)]
    a += pick_unit(BOSS) + [lua("trtKd0 = trtDie['%s'] or 0 trtD = nil return 'rk kill armed'" % BOSS, "armed: the dies-lines already heard are not this kill's"), mark("d"),
                            lua("if UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') trtD = GetTime() return 'rk die=sent' end return 'rk die=none'" % BOSS,
                                "FALLBACK, the kill (1610432 hp): `.die` on the boss (JustDied runs as at a player's kill), sent only while the living boss is the selection"), w(3)]
    a += lread("k1", "return 'rk k1 dth=' .. trtcnt('dth', -0.5, 2, trtD) .. ' end'", "K1: the death yells heard in d-0.5..d+2", wait=0.5)
    a += lread("dk", "return 'rk dk dies=' .. ((trtDie['%s'] or 0) - (trtKd0 or 0)) .. ' end'" % BOSS, "the dies-lines of the boss since the kill was armed", wait=0.5)
    a += pick_unit(BOSS) + npcinfo("n1", "FALLBACK, a GM read: the corpse's respawn line at about d+5 (`SpawnTime: Full:<delay> Remain:<left>`; the format is a lab point, SHEET 7.3)")
    c = [E("rk die=sent", "lua", after="d", within=4, mn=1, premise=True, quote="the `.die` went to the living boss and to no other unit; otherwise cannot judge"),
         E("rk k1 dth=1 end", "lua", after="k1", before="k1e", mn=1,
           quote="K1: one death yell, \"Master, I am sorry... I have failed...\" or \"The Master... is not... well...\" (`bdr:132`, `bdr:43-44`; benilla, unverified), in d..d+2"),
         E("rk dk dies=1 end", "lua", after="dk", before="dke", mn=1, quote="K1: exactly one \"Dark Reaver of Karazhan dies.\" line since the kill (count the \"dies\" lines; benilla, unverified; green on both modes)"),
         E("gone %d" % SPIRIT_ENTRY, "wire", after="d", within=4, mn=4, per_unit=True,
           quote="K3: the Forlorn Spirits of the second fight are gone in d..d+4 (`bdr:139`, `Cr:2342` -> `TS:245`, as B1): unsummoned at the death, they reach a player's client as gone at his next view update, about 2 s later (d+2.05 on i1 and i3, 2026-11-22); an add left alive keeps fighting One and never goes"),
         E("gone %d" % SHADOW_ENTRY, "wire", after="d", within=4, mn=1, per_unit=True, quote="K3: the Lurking Shadow of the second fight is gone in d..d+4, read as the spirits are (`bdr:139`)"),
         E("npcFlags: ", "chat", after="n1", before="n1e", mn=1, premise=True, quote="the `.npc info` reply on the corpse came; otherwise its respawn line cannot be judged"),
         E("Full:2d", "chat", any_=["Full:%dh" % h for h in range(48, 65)], after="n1", before="n1e", mn=1,
           quote="K2: the corpse's respawn delay is 48 to 64 h (`urand(48 * HOUR, 64 * HOUR)`, `bdr:134-137`: 2d to 2d16h, or the hours; the rows' 205941 s = 57 h 12 min is inside, green on both today; the format is recorded on the first run, 7.3)")]
    kill = Step("Kill", "Kill: the boss dies; the death yell, one \"dies\" line, every add despawned, a respawn of 48 to 64 hours (K1-K3)", a, c, timeout=150)

    # ---- Respawn: the boss's corpse respawned, mounted (B4); a step of its own, so the Restore carries no rows bridge
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the respawn and the clean-up"), w(1)] + pick_unit(BOSS)
    a += lread("rs", "if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'rk rs=sent' end return 'rk rs=none'" % BOSS,
               "FALLBACK, cleanup: the boss's corpse is respawned (`Respawn()` brings it back at the next tick), sent only while the selection is the dead boss", wait=1)
    a += [w(3), CLEAR, w(0.5)] + pick_unit(BOSS) + lread("ba", "return trtunit('%s')" % BOSS, "the boss is back: alive and selected")
    a += boss_auras("b5", "the boss's own auras about 6 s after the respawn: the steed 46224 (B4)")
    c = [E("rk rs=sent", "lua", after="rs", before="rse", mn=1, premise=True, quote="the `.respawn` went to the dead boss; otherwise the boss is not put back and cannot be judged"),
         E("rk unit=ok", "lua", after="ba", before="bae", mn=1, premise=True, quote="the boss is alive again after the `.respawn`; otherwise its auras cannot be read"),
         aura_premise_unit("b5", "the boss"),
         E("id: 46224 ", "chat", after="b5", before="b5e", mn=1, quote="B4: the respawned boss is mounted, 46224 on it about 6 s after the `.respawn` (`bdr:110-113`, `bdr:74`, triggered)")]
    respawn = Step("Respawn", "Respawn: the boss's corpse respawned; the new life is mounted (B4)", a, c, timeout=90)

    # ---- Restore: the adds dead, One's auras and pool; the boss is alive (the Respawn step)
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1)] + pick_unit(BOSS) + lread("ra", "return trtunit('%s')" % BOSS, "the boss is alive (the Respawn step put it back)")
    a += [lua("trtAd = 0 trtAS = 0 trtAQ = 0 trtAI = 1 return 'rk add armed'", "the add loop is armed"),
          until("return trtadd()", every=1, mx=60, c="FALLBACK, cleanup: every spirit and shadow left in reach is picked by name and killed by `.die`, one at a time (a pick one tick, the line the next), at most 16, at most 60 s")]
    a += lread("ak", "return 'rk ak n=' .. trtAd .. ' end'", "a record, not judged: the adds killed by the loop")
    a += lread("al", "return 'rk al ' .. (trtAd >= 16 and 'left' or 'none') .. ' end'", "no add is left in reach (the loop ended before its limit)", wait=0.5)
    a += unaura_all()
    a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') return 'rk hp restore ' .. trtHP0", "FALLBACK, cleanup: One's own health pool back (`.modify hp`, the value read in the Setup)"), w(1.5)]
    a += lread("hr", "return 'rk hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' end'", "One's pool is his own again")
    a += auras_read("ar", "One's own auras after the `.unaura`s")
    c = [E("rk unit=ok", "lua", after="ra", before="rae", mn=1, quote="Restore: the boss is alive and left so (a rerun finds it at its spawn)"),
         E("rk al none", "lua", after="al", before="ale", mn=1, quote="Restore: no spirit or shadow is left alive in reach (every one killed by `.die`, one at a time)"),
         E("rk hr max=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health pool is his own again"),
         aura_premise_unit("ar", "One")]
    c += [F("id: %d " % sp, "chat", after="ar", before="are", quote="Restore: the aura %d is off One again (`.unaura`; `.list auras`)" % sp) for sp in AURAS]
    restore = Step("Restore", "Restore: the boss alive, the adds dead, One's auras and pool as they were", a, c, timeout=200)

    # ---- the world proof, W2: the Setup's `.npc aiinfo` reply names the boss's AI. One step for every world: a world that loads the module answers the
    # script's class (`struct mod_event_dark_reaver::boss_dark_reaverAI`), a rows world the EventAI class (`class CreatureEventAI`); both print `AIName: EventAI`
    # (the rows' ai_name) and `ScriptName: boss_dark_reaver` (the reference's script name, the same row), so the step takes either class and nothing else.
    mode_world = Step(MODE_WORLD, "World: the boss runs the module's script or the EventAI rows, whichever the world is (W2)", [],
                      [E("AIName: EventAI", "chat", after="ai", before="aie", mn=1,
                         quote="W2: the boss answers `.npc aiinfo` with the AI name EventAI (the rows' ai_name; the module's script is bound by its ScriptName, not by the AI name)"),
                       E("ScriptName: boss_dark_reaver", "chat", after="ai", before="aie", mn=1,
                         quote="W2: and with the script name boss_dark_reaver, the reference's own (`.npc aiinfo`)"),
                       E(CLS_BOSS[0], "chat", after="ai", before="aie", mn=1, any_=["CreatureEventAI"],
                         quote="W2: and with the class boss_dark_reaverAI (`bdr:385-398`, GetAI: a world with the module) or CreatureEventAI (a rows world, the module not loaded): the class says which, either is a correct world")], ferr=False)
    steps = finish(setup, [mode_world, fight, evade, repull, pushes_step, kill, respawn, restore])
    ef = {}
    add("rk-reaver", "Reaver", "Dark Reaver of Karazhan: the steed, Cleave, Nimble Reflexes, the spirit waves, the Lurking Shadows, the strike at the exact 10 % step, Pierce Armor on the hit record, the anger, the evade, the death and the respawn (W2, F1-F6, F8, F9, F11-F13, F19-F21, K1-K3, B1-B4)",
        steps, 330, SETUP_WHY, HEADER_CARD, ef)


SETUP_WHY = ("the fixed cost of the run: the hop to the boss at the Karazhan door, the premises, the AI read, the pool and the hop to a stand 35 yd off "
             "(no game_tele names the place; the boss stands still on open ground)")
TRASH = ("n/a", "the boss stands still at the Karazhan door; the courtyard's undead (faction 21, levels 57-60) are left alone: the stand and the straight way down to the boss are 5.9 yd or more beyond the wander plus a 20 yd aggro radius of every one of them (the fork's spawn rows), and the Pull forbids any other attacker, so a pull of one is named, not cleared")

KARAZHAN_CARDS = ("a14, a14c, a14i3, a14ra, a14rb, a17, a17b, a17h1, a17h1c, a17h3, a17h3c, a17h4, a17h4c, a17h5, a17h5c, a17h6, a17h6c, a17h7, a17h7c, a17p, a17pc, ar22, b206")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-wboss-dark-reaver loaded: the boss's script) and on a rows world (rows run: i3 / w1, the module not loaded). The world picks the mode; the card neither cleans nor switches it, "
    "and the AI read (`mark(\"ai\")`) is the world proof (W2), judged by one step, World, for every world: the class `boss_dark_reaverAI` (the module loaded) or `CreatureEventAI` (the rows) with `AIName: EventAI` and `ScriptName: boss_dark_reaver`, which both print; no step is expect-failed by world. "
    "Quote keys: W / F / K / B / S / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; rk-rows = the rows package (update 20261119050000, ids 5503401-5503499) and its second update rk-rows-2 (20261119090000: Pierce Armor on the hit record and the strike at the exact 10 % step, on core batch 8's forms), both applied on every rows world; RK-C1 to RK-C4 = the core requests the first README named, which rk-rows-2 closed. "
    "Setup is the shortest legal way to the subject: god mode, one hop to the boss at the Karazhan door, the premises, the AI read, a 500000 pool and one hop to a stand 35 yd off; `.gm off` ends the GM part, and the walk in (the melee hold), the pull, the swing and the fight are a player's. "
    "The client's yell and emote texts and the \"dies\" line are benilla's and unverified until a first run records them, so every text is a tolerant substring read by a recorder on the chat events (a yell, a say and an emote are all listened to); "
    "the `.npc info`, `.npc aiinfo` and `.list auras` lines are the core's strings. A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not). "
    "Every window hangs on the boss's own attack line (`anchor_on`) or on a mark set inside its own step; the only `wait_for`s are the boss's `attack start by 80936 on player` of the two pulls, which both modes produce (the default AI attacks too). "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

HEADER_CARD = [
    "Lead faction: One (Alliance): Deadwind Pass is contested ground and the boss (faction 73) is hostile to both factions: neutral content, no faction branch exists in the module, so One by default and no Horde card. "
    "Measures W2, F1-F6, F8, F9, F11-F13, F19-F21, K1-K3 and B1-B4 (SHEET 5.1: Setup; World; Pull and Fight; Evade; Re-pull; HP pushes; Kill; Respawn; Restore). ",
    "NOT WITH: the boss is unique (guid 2561449, at the Karazhan door), so this card does not run with a card that hops to the door: the 23 Karazhan cards " + KARAZHAN_CARDS + " (their hop lands 2 yd from the boss, so their GM sits in the fight and a GM-off step there would join it), "
    "nor with a second run of this card on the same world. The card changes no world-wide state (no event clock, overlay, time, restart or module switch): nothing hangs on a game event (G1), so no `.event start` and no \"alone on its world\". ",
    "WHAT THE RESTORE UNDOES (with the Respawn step before it): the boss (its corpse is respawned by `.respawn` in the Respawn step: the kill saved a respawn of 48 to 64 h, and `.respawn` clears it; the Restore reads it alive), every spirit and shadow still in reach (killed by `.die`, one unit at a time, at most 16; the kill despawns them on the C++), "
    "the auras (`.unaura` 26613, 6016), One's health pool (`.modify hp` to the value read in the Setup). What stays: god mode (the linter refuses `.god off` outside a card about One's death), One's place at the stand. Nothing else to undo: no event, no item, no quest, no database row. ",
    "FALLBACKs: the hops, god mode, `.respawn` (a dead boss at the Setup and the Restore), `.modify hp 500000` (Setup, a+40, the Re-pull and the Kill: it sets health and max), `.gm on` as the evade, `.damage` (the HP pushes, on the boss alone, never an area), `.die` on the boss (the Kill, 1610432 hp) and on a leftover add (the Restore, one at a time), `.unaura`, and the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`). "
    "The walk in, the pull, the swing and the fight are One's own, GM off. One alone: he is the whole threat list, the tank, the picked player of every wave and shadow, and the shadow's class. ",
    "THE STAND: the literal point (-11126.4, -1976.5), 36 yd west-south-west of the spawn on the open slope above the courtyard, its z the server's floor + 0.25 (`rk_floor.tsv`, lint rule teleport-floor); the Setup's premise holds the boss within 5 yd of its spawn, so the stand is 31 to 41 yd from it, beyond its 23 yd aggro. "
    "The side is chosen from the fork's spawn rows (SHEET 6.6 answered from the files): the east side (y -2047) has Unliving Residents 12380 (faction 21, level 59-60) 7.3 and 12.7 yd off and would pull them; from the stand and along the straight way down to the boss every hostile spawn is 5.9 yd or more beyond its wander plus 20 yd. "
    "The north and north-west sides are under the Karazhan gate's structures. The Pull's forbid still names any other attacker. The Re-pull hops to the same point. ",
    "TIMES: every window of the Pull and Fight is counted from the boss's own attack line `a` (the first update with a victim is that moment), each C++ time T from `bdr` in a+T-1 .. a+T+1.5: Cleave 10 s then 10-16 s, Nimble Reflexes 26.5 s then 26.5-30 s, the summon yell 20 s, the waves of four spirits 22 s, the shadow 25 s then 2-10 s after each later wave, "
    "the random gaps one second wider each side. Cleave 20684 is an on-next-swing spell (attributes 0x4): `DoCastSpellIfCan` queues it and re-arms the timer at once, and its line comes at the boss's next swing, up to one 2.0 s attack time later, so its first line is read in a+9..a+13.5 and its gaps in 7.5..19.5 s (on two marks, a+20 and a+40, the first line past each mark being the anchor); its count reads every result word of the wire (hit, Miss, Dodge, Parry, Block and the rest). "
    "The Lua reads (the yells, the emotes, the auras) are timed from a Lua clock set by the client at the pull itself (PLAYER_REGEN_DISABLED), never after a `wait_for`; the line `rk a late` is forbidden. "
    "Every `.list auras` read sits off the judged wire windows' edges (a read changes no wire line), and after a read on One or on a spirit the boss is picked and attacked again. ",
    "THE EVADE is `.gm on` on One: the boss loses its only target (SHEET 7.7); One hops to the stand at e+1 and is a player again at e+2 (a GM sees a despawned unit, `Cr:2454`, a player does not, and `.gm off` refreshes his view at once), so the Evade step reads the despawns in e..e+4.5, before any add's own 5 s out-of-combat despawn; One is a GM again from e+4 to the Re-pull; then the steed at about e+5, and waits until the boss is home (its `.gps` within 3 yd of the Setup's spot, at most 30 s) before the Re-pull. "
    "THE HP PUSHES take the boss from a whole re-pull (the Re-pull's `.npc info` premise: 1610432 of 1610432, so both modes mark the strike at the maximum) to 14 per cent by `.damage` on it alone, One's swing off for the whole step (the pushes are the only damage). F19's exact step: 11 s after the swing stopped, the boss's health is read (`.npc info`) and one plain push leaves exactly 1449389 (90.0000076 %: no strike for 11.5 s), then `.damage 1` leaves 1449388 (one strike). Then 8 %, 4 %, five times 12 % and 4 % of its 1610432: 82 (none), 78, 66, 54, 42, 30, 18 (a strike each) and 14 (none; the anger); the C++ keeps a truncated mark (D13), so these sit 1 to 2 % off the edge on both modes. F21, Pierce Armor on the hit record: the first push (128836 to 161043, at least any swing's record, 11 s or more after the last swing) gives one 6016; the one-point push 11.5 s later (under 300) and the 128835 push 3 s after it (under the record) none, the gate open; the first 193252 push (a new record, about 20.5 s after the Pierce) one; the later 193252 pushes, 3 to 12 s after that, are recorded, not judged (the C++ gate counts whole wall-clock seconds, so a push 9 to 10 s after a Pierce may fire on the C++ only). No push comes before the pull (a Pierce there has no victim but spends the gate and the record). ",
    "KNOWN FAILS (`expect_fail`): none. No step carries a rows bridge: the rows package `rk-rows` (update 20261119050000) with rk-rows-2 (20261119090000) covers every played clause of F1-F6, F8, F9, F11-F13, F19-F21, K1-K3 and B1-B4 in full, so each is judged green on both modes (a rows world without 090000 fails F19's exact step and F21: apply it first). rk-rows-2 closed the four core requests: RK-C1 (Pierce Armor on the hit record, D7) and RK-C4 (the strike at the exact 10 % step, D13) are now judged in the HP pushes; RK-C2 (the shadow's weapon copy, D8) is F15, read by no step (an NPC's virtual items have no Lua read); RK-C3 (the shadow's class set by its own hit) is F16, not played (One, a player, always pulls the shadow first). What rk-rows-2 still leaves (the Pierce gate's wall-clock seconds, a shadow's class from a hit of 0, the strike mark's truncation after a strike) is never on the played path: no judged push comes 9 to 10 s after a Pierce, no pet pulls, and the pushes after the first strike sit 1 % or more off the edge. ",
    "MODULE DEFECTS (SHEET 8.2) are judged as FIXED: the module fix is built separately (`Biggest_Hit = 0` in `SetDefaults`, item 1; the shadow's target selection, item 2; the `return` after the anti-leash's evade, item 3; the player-only pick and the picked player's threat, items 4 and 5). "
    "No step reads a defect on the played path (one player, no zone exit, no second class): the Evade is clean because a `.gm on` evade is not the anti-leash's, and the anger is read at 14 % in a fight that has not evaded below 15 %. "
    "THE ANTI-LEASH (F22, item 3's `return`) has no step: it fires only while the boss fights outside zone 41, and no player can take it there. The boss has `flags_extra` 0, so the core's own threat-area evade (`Creature::IsOutOfThreatArea`, ThreatRadius 100 in the conf) ends any chase about 100 yd from where the fight began, "
    "and the zone's borders lie farther than that over the ridge; the only way would be a GM move of the spawn (`.npc move` writes the world's creature row), which no card does. The fixed `return` changes what is seen only on that path (no anger on an evading boss below 15 %). SHEET DECISIONS 6 keeps it U. ",
    "SHEET POINTS NOT FOLLOWED: (1) the Pull and the Fight are one step, because a window counted from the boss's attack line cannot be read from a mark another step set; (2) the Restore sends no `.god off` (the linter refuses it outside a card about One's death; god mode stays); "
    "(3) the stand is a literal floor-checked point, not built from the boss's `.gps` (SHEET 7.6), its side chosen from the fork's spawn rows (6.6); (4) the HP pushes start after the Re-pull's reads (about p+9), not at p+4, because the Re-pull step holds the yell and the steed reads first, and the first push waits 11 s more for the swing's Pierce gate; "
    "(5) the Respawn (B4) is a step of its own before the Restore, so the Restore carries no `expect_fail`; (6) Cleave's windows are wider than 5.1's rule (on next swing, see TIMES); (7) W2 is judged by a step of its own (World) on the Setup's read, not by a Setup premise: either of the two correct answers passes, any other class is a red step, not an open card. ",
    "Not played (SHEET section 3): W1 (a log read for the lab), W3, F7, F14, F15, F17, F18, F22, F23, B5 and the E rows (reading only, unforced, or unreachable by design). About 5.5 min.",
]

CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, party="One"):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.header, self.expect_fail, self.party = setup_why, header, expect_fail, party
        self.trash, self.trash_why = TRASH
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, header, expect_fail, party="One"):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, header, expect_fail, party))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Dark-Reaver/rk_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Dark-Reaver/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-wboss-dark-reaver loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the walk in, the pull, the swing and the fight; GM only for the setup (`.gm`, `.god`, `.go` to the place, the pool) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "rk"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Dark-Reaver"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-wboss-dark-reaver/",')
    L.append("]")
    L.append('dungeon = "Dark-Reaver"')
    L.append("depends = [")
    for d in ["core:modules/mod-wboss-dark-reaver/", "core:sql/database_updates/world/20261119050000_world.sql", "core:sql/database_updates/world/20261119090000_world.sql", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-wboss-dark-reaver"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = false")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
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


def main():
    card_reaver()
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
