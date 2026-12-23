import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Turtlhu/tu_cards.py"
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



# ==== the floor table: the one literal teleport (the stand) takes its z from the server's floor
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "tu_floor.tsv"), "test-cases/Turtlhu/tu_cards.py", check=CHECK_ONLY)

# ==== Turtlhu pieces
BOSS, BOSS_ENTRY, BOSS_GUID = "Concavius", 92213, 2567951
BOSS_AT = (-1962.77, 545.571)  # the spawn row of guid 2567951 (map 1): the boss stands still (movement 0, wander 0)
SUMMONERS = [("Gozzo", 92210, 2567309), ("Liang", 92211, 2567313), ("Jabiry", 92212, 2567315)]
# the camp: the three summoners (alive), the two Burning Blade Summoners (4668) and the Invoker (4705), each by its spawn guid. The last three are
# corpses by design: their spawn rows carry spawn_flags 128 (SPAWN_FLAG_DEAD, `Creature.cpp:1781`: the creature is loaded dead and stays a corpse,
# `IsDeadByDefault`), so the Camp reads them dead and sends them nothing, and the Restore leaves them as they are (a `.respawn` on one does not raise it)
CAMP = [("Gozzo", 2567309, False), ("Liang", 2567313, False), ("Jabiry", 2567315, False), ("Burning Blade Summoner", 27748, True),
        ("Burning Blade Summoner", 27750, True), ("Burning Blade Invoker", 28306, True)]
# the stand: 32 yd from the boss at 55 degrees (NE). The plateau there is open to r = 54 (an offline probe of the extracted maps over every 11 degrees:
# the other sides have an overhead object at 8-12 yd from the boss), the camp's units lie on the west and south sides, and the nearest other hostile spawns
# (Bael'dun Diggers) are 83 yd away and about 30 yd lower.
STAND_XY = (BOSS_AT[0] + 32 * math.cos(math.radians(55)), BOSS_AT[1] + 32 * math.sin(math.radians(55)))
STAND_GO = FLOOR.go(1, round(STAND_XY[0], 2), round(STAND_XY[1], 2), 165.5, "the stand, 32 yd from Concavius at 55 degrees")
STAND_PT = (round(STAND_XY[0], 2), round(STAND_XY[1], 2))
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_BOSS = ("boss_concaviusAI", ROWS_AI)
# One's own form on the wire: One is `player [`, a second player `player-<guid> [` (so `on player` alone would match the boss's attack on Two)
ATT = "attack start by %d on player [" % BOSS_ENTRY
ATT_TWO = "attack start by %d on player-" % BOSS_ENTRY
SNAP = "teleport: snapped to"  # One's own client takes a teleport (the tool's own log): the trace of Summon Player 21150 on One
AURAS = [26049, 22687, 16429, 15269, 17483]  # One's own, from the boss's casts
FORM = 16592

LUA_TU = (
    "trtDie = {} trtYl = {} trtGX = nil trtGY = nil trtGZ = nil trtNi = nil trtAi = nil trtSwing = nil trtA = nil trtArm = false trtH = nil trtH0 = nil trtD = nil trtR = nil "
    "trtKd = 0 trtRn = 0 "
    # the record: the monsters' yells and says with their time (the benilla events CHAT_MSG_MONSTER_YELL / _SAY, a say is not a yell), the `.gps` parse, the replies of
    # `.npc info` and `.npc aiinfo` by their first field, the "X dies." lines, and the auto-attack state (PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT: AttackTarget()
    # toggles it, so trtswing() starts it only when it is off); PLAYER_REGEN_DISABLED (the boss's attack puts One in combat) sets the fight clock trtA once armed
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'PLAYER_REGEN_DISABLED' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'PLAYER_REGEN_DISABLED' then if trtArm and not trtA then trtA = GetTime() trtArm = false end else "
    "local m = tostring(arg1) if event == 'CHAT_MSG_MONSTER_YELL' then table.insert(trtYl, { GetTime(), 'Y', m }) "
    "elseif event == 'CHAT_MSG_MONSTER_SAY' then table.insert(trtYl, { GetTime(), 'S', m }) "
    "elseif event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(m, '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 end end end end) end "
    "trtYl = {} trtDie = {} return 'tu watch' end "
    # the yells (kind 'Y') or says ('S') whose text holds `text` heard between base + lo and base + hi (-1 while the clock base is not set)
    "function trtyc(kind, text, base, lo, hi) if not base then return -1 end local n = 0 for i = 1, table.getn(trtYl) do local y = trtYl[i] "
    "if y[2] == kind and y[1] >= base + lo and y[1] <= base + hi and string.find(y[3], text, 1, true) then n = n + 1 end end return n end "
    # a unit as the lead sees it: the selected unit is the name, alive, in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'no unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'no unit=dead' end return 'no unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the swing: started once and only in reach (9.9 yd), never toggled off here; trtstop() ends it before the fear
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    "function trtstop() if trtSwing then AttackTarget() end return 'no stop ' .. tostring(trtSwing) end "
    # one tick that puts the lead back on the boss after a read on himself: the boss picked by name and in reach (the face and the swing follow)
    "function trtback() if UnitName('target') ~= '" + BOSS + "' or UnitHealth('target') <= 0 then TargetByName('" + BOSS + "', true) return false end "
    "if CheckInteractDistance('target', 3) then return true end return false end "
    # the camp, one spawn at a time (One stands on it, so the pick by name is that spawn): `.die` only on a living pick, `.respawn` only on its corpse
    "function trtkill(n) if UnitName('target') == n and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') trtKd = trtKd + 1 return 'tu kill sent' end return 'tu kill none' end "
    "function trtrise(n) if UnitName('target') == n and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') trtRn = trtRn + 1 return 'tu rise sent' end return 'tu rise none' end "
    # Two's party unit by name
    "function trttwo() for i = 1, GetNumPartyMembers() do if UnitName('party' .. i) == 'Two' then return 'party' .. i end end return nil end "
    "return 'tu helpers'")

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
    return [lua("trtAi = nil return 'tu ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, row_note, tag="ai"):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI) or %s (the rows world: %s); neither, and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def npcinfo(tag, c):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtNi = nil return 'tu ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def auras_read(tag, what):
    """One's own auras by `.list auras` (self-pick first): marks `tag` .. `tag`e."""
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def unit_auras_read(name, tag, what):
    """The auras of a creature by `.list auras` after a pick by name (the pick is read back first): marks `tag`v .. `tag`ve for the pick, `tag` .. `tag`e for the read."""
    return pick_unit(name) + lread(tag + "v", "return trtunit('%s')" % esc(name), "%s is the selected unit, alive" % name, wait=0.5) + \
        [mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def face_swing(wait):
    """Face the boss first (the pick is made, the hold is on), wait for the turn, then start the swing: a swing before the turn is refused."""
    return [FACE, w(wait), lua("return 'tu swing ' .. trtswing()", "the swing starts once, after the turn, in reach")]


def back_on_boss(c="the lead is on the boss again, faced, and the swing starts in reach (a read on himself dropped both)"):
    return [until("return trtback()", every=0.5, mx=12, c=c)] + face_swing(0.5)


def aura_premise(tag):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged")


def unaura_all():
    out = [SELF, w(0.5)]
    for sp in AURAS:
        out += [say(".unaura %d" % sp, "FALLBACK: the aura %d goes (One has it only by this card's fight)" % sp), w(0.5)]
    return out


def st(spell, plus, within, quote, mn=1, mx=None):
    """A boss cast on the wire (`start <id> by 92213`: the cast's start, sent for every non-triggered cast) counted from the boss's attack line."""
    return E("start %d by %d" % (spell, BOSS_ENTRY), "wire", anchor=ATT, plus=plus, within=within, mn=mn, mx=mx, quote=quote)


def hp_push(name, target, mk0, mk1, every=0.5):
    """One sized GM hit (spell form) takes the unit from where it stands to `target` %, as the Black Morass cards do it: the damage is computed from the client's read of
    the unit's percent (UnitHealth * 100 / UnitHealthMax, both raw for an enemy); it is said once (a guard keeps a second hit off for 8 s, or 3 s when the health has
    moved), and the next hit is corrected by what the last one did (armour and resist of the spell form). mk0 is set before the first tick, mk1 on the tick that sees the
    unit under target + 1 %, and the Lua clock trtH is stamped on that tick (trtH0 before the first)."""
    n = esc(name)
    tol = min(1.0, target / 4.0)
    code = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
            "local m = UnitHealthMax('target') if not m or m < 2 then return false end "
            "local p = UnitHealth('target') * 100 / m "
            "if p < %g then trtPT = nil trtH = GetTime() return true end "
            "if trtPT then local d = GetTime() - trtPT local moved = trtPP and trtPP - p > 0.3 "
            "if d < 3 or (d < 8 and not moved) then return false end "
            "if moved then trtEF = (trtPP - p) / trtPW end end "
            "local h = (p - %g) / (trtEF or 1) trtPT = GetTime() trtPP = p trtPW = h "
            "SendChatMessage('.damage ' .. math.floor(h * m / 100) .. ' 1 585', 'SAY') return false"
            % (n, n, target + tol, target))
    return [lua("trtPT = nil trtPP = nil trtEF = nil trtH = nil trtH0 = GetTime() return 'tu push'"), mark(mk0),
            until(code, every=every, mx=int(30 / every), mk=mk1,
                  c="FALLBACK: the push to 30 %% is one sized GM hit (spell form, Smite Rank 1: it corrects for the boss's holy resistance) to %g %%, said once (a guard), read again every tick" % target)]


# ---------------------------------------------------------------------------------------------------------------------------------------- the pieces shared by the two cards
def setup_steps(n1):
    """Setup (control) and, for the first card, the Channel and Recast steps (N1, N2); returns (setup, [extra steps])."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_TU, "the card's Lua helpers: the record of the yells, says, `.gps`, `.npc info`, `.npc aiinfo` and the \"dies\" lines, the swing, the camp loops"),
            lua("trtHP0 = UnitHealthMax('player') return trtwatch() .. ' hp0=' .. trtHP0", "the record is armed; One's own health pool is kept for the Restore"),
            SELF, w(0.5), say(".god on", "FALLBACK, setup: god mode on One in every card (a hit stops at 1 hp); `.god` takes a selected player first, so One is selected"), w(1),
            say(".go creature %d" % BOSS_GUID, "FALLBACK, setup: the hop to the boss (no game_tele names the place)"), w(8)]
    acts += pick_unit(BOSS) + [lua("TargetByName('%s', true) if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'tu setup respawn=sent' end return 'tu setup respawn=none'" % (BOSS, BOSS),
                                   "FALLBACK, setup: a boss left dead by an earlier run is respawned (sent only while the selection is the dead boss)"), w(3)]
    acts += pick_unit(BOSS) + lread("v0", "return trtunit('%s')" % BOSS, "the boss: alive and out of combat after the hop")
    acts += npcinfo("ni0", "FALLBACK, a GM read: the boss's entry and faction")
    acts += aiinfo_read("the selected Concavius")
    acts += [say(".unaura %d" % FORM, "FALLBACK, setup: Shadowform survives an evade (P9), so a boss left in form by an earlier run is cleared"), w(1),
             mark("bk"), say(".list auras", "FALLBACK, a GM read: the boss's own auras, none of them Shadowform"), w(2), mark("bke")]
    acts += unaura_all() + auras_read("a0", "One's own auras: none of the fight's before the run")
    acts += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, setup: a 500000 pool (it sets health and max), so the boss's hits stay readable far above god mode's 1 hp floor"), w(1.5)]
    acts += lread("hp0", "return 'tu hp0 max=' .. (UnitHealthMax('player') >= 500000 and 'ok' or 'low') .. ' end'", "the pool is 500000")
    chk = [E("no unit=ok idle", "lua", after="v0", before="v0e", mn=1, premise=True, quote="S1: the boss is alive and not in combat after the hop (a dead one is respawned first); otherwise cannot judge"),
           E("Entry: %d" % BOSS_ENTRY, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the selected unit is entry 92213 (`.npc info`)"),
           E("Faction: 14.", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the boss is faction 14 (`.npc info`), hostile to both factions")]
    chk += aiinfo_checks(CLS_BOSS, "Concavius", "no script is loaded: the default or EventAI class")
    chk += [aura_premise("bk"),
            F("id: %d " % FORM, "chat", after="bk", before="bke", premise=True,
              quote="P9: the boss has no Shadowform %d before the run (`.unaura` first: the form survives an evade); otherwise the form's aura cannot be told from a leftover" % FORM),
            aura_premise("a0")]
    chk += [F("id: %d " % sp, "chat", after="a0", before="a0e", premise=True,
              quote="One has no aura %d before the run (`.unaura` first); otherwise the fight's aura cannot be told from a leftover" % sp) for sp in AURAS]
    chk += [E("tu hp0 max=ok", "lua", after="hp0", before="hp0e", mn=1, premise=True, quote="One's pool is 500000; otherwise the fight's hits cannot be read"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: the hop to the boss, god mode, the premises, the AI class recorded, no Shadowform on the boss, a 500000 pool", acts, chk, control=True, timeout=200)
    extra = []
    if n1:
        a, c = [], []
        for nm, ent, g in SUMMONERS:
            tag = "n" + nm[0].lower()
            a += unit_auras_read(nm, tag, "the aura of %s: the channel 21157" % nm)
            c += [E("no unit=ok", "lua", after=tag + "v", before=tag + "ve", mn=1, premise=True, quote="N1: %s is alive and the selected unit (picked by name); otherwise its aura cannot be judged" % nm),
                  aura_premise(tag),
                  E("id: 21157 ", "chat", after=tag, before=tag + "e", mn=1,
                    quote="N1: %s channels Dark Channeling 21157 out of combat (`.list auras` on %s: \"id: 21157 \"; C++ `bt:293-296`, rows R1: TIMER_OOC, CAST_SPELL with CF_AURA_NOT_PRESENT)" % (nm, nm))]
        extra.append(Step("Channel", "Channel: Gozzo, Liang and Jabiry each hold Dark Channeling 21157 out of combat (N1)", a, c, timeout=120))
        a = [w(3.5)]
        c = [F("21157 by 9221", "wire", after="rc", within=3,
               quote="N2 (the fixed behaviour, module item 3): in 3 s the summoners, each already holding the aura (N1), cast Dark Channeling 21157 no more: no `start 21157 by 9221x` and no `spell 21157 by 9221x` line "
                     "(the module's every-update recast is the defect; the fix casts only when the aura is missing, the rows copy it)")]
        # the window's own mark sits first in the step: `rc` is set by the step's first action
        a = [mark("rc")] + a
        extra.append(Step("Recast", "Recast: no new Dark Channeling cast while the aura is on (N2, the fixed behaviour)", a, c, timeout=60))
    return setup, extra


def camp_step(two):
    """The Camp (control): the camp cleared by `.die`, One on the stand, GM off (and Two brought to him for the second card)."""
    a = [lua("trtKd = 0 return 'tu camp armed'", "the kill count is armed")]
    chk = []
    for i, (nm, g, dead) in enumerate(CAMP, 1):
        tag = "kc%d" % i
        a += [CLEAR, w(0.3), say(".go creature %d" % g, "FALLBACK, setup: the hop onto spawn %d (%s): the nearest unit of that name is this spawn, never a corpse of its twin" % (g, nm)), w(2)]
        if dead:
            a += pick_unit(nm, mx=8) + lread(tag, "return trtunit('%s')" % esc(nm), "spawn %d: a corpse by its spawn row (spawn_flags 128), read and left alone" % g, wait=0.5)
            chk.append(E("no unit=dead", "lua", after=tag, before=tag + "e", mn=1, premise=True,
                         quote="the camp's spawn %d (%s) is the corpse its spawn row makes it (spawn_flags 128, SPAWN_FLAG_DEAD: loaded dead, never alive): no living camp unit pulls One; "
                               "a living one means a world unlike the base data and the fight cannot be judged" % (g, nm)))
            continue
        a += pick_unit(nm, mx=8) + [lua("return trtkill('%s')" % esc(nm), "FALLBACK, setup: `.die` on %s, sent only while the pick is a living unit of that name" % nm), w(1.5)]
        a += lread(tag, "return trtunit('%s')" % esc(nm), "spawn %d after the kill: dead (or not there at all)" % g, wait=0.5)
        chk.append(E("no unit=dead", "lua", any_=["no unit=wrong nil"], after=tag, before=tag + "e", mn=1, premise=True,
                     quote="the camp's spawn %d (%s) is dead after `.die`, or not in the world (a corpse gone, its respawn pending): no living camp unit pulls One; otherwise the fight cannot be judged" % (g, nm)))
    a += lread("cl", "return 'tu cl n=' .. trtKd .. ' end'", "a record: the camp units killed (3 on a fresh world: the three summoners)")
    a += [CLEAR, w(0.5), say(STAND_GO, "FALLBACK, setup: the hop to the stand, 32 yd from the boss on its open side (NE): the walk in is a player's"), w(3)]
    a += [SELF, w(0.5), lua("trtGX = nil trtGY = nil trtGZ = nil return 'tu st armed'"), mark("p1"), say(".gps", "FALLBACK, a GM read: One's place, the stand's landing"),
          until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5),
          lua("if not trtGX then return 'tu st noread' end local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) "
              "if d <= 3 then return 'tu st ok d=' .. string.format('%%.1f', d) end return 'tu st off d=' .. string.format('%%.1f', d)" % STAND_PT,
              "the distance of One's place from the stand"), w(1), mark("p1e")]
    chk += [E("tu st ok", "lua", after="p1", before="p1e", mn=1, premise=True, quote="the stand was reached: One stands within 3 yd of the stand's point; otherwise the walk in cannot be judged")]
    if two:
        a += [say(".bot summon Two", "FALLBACK, setup: Two is brought to One at the stand (a bot follows its master and stands frozen while he is a GM)"), w(5)]
        a += pick_unit("Two") + [say(".god on", "FALLBACK, setup: god mode on Two (picked while in sight): he cannot die in the fight"), w(1)]
        a += [say(".bot strategy +stay Two", "FALLBACK, setup: Two stays at the stand and does not follow One to the boss (saved with the bot: the Restore takes it off)"), w(2),
              say(".bot strategy +passive Two", "FALLBACK, setup: Two takes no action but staying: no walk in, no swing, no threat, so One is the boss's victim and Two the player the warning summons"), w(2)]
        a += lread("tw", "local u = trttwo() if not u then return 'tu tw party=none end' end return 'tu tw party=' .. u .. ' alive=' .. (UnitHealth(u) > 0 and 'yes' or 'no') .. "
                         "' near=' .. (CheckInteractDistance(u, 4) and 'yes' or 'no') .. ' end'", "Two: in the group, alive and near One (CheckInteractDistance 4 = 30 yd)")
        chk += [E("tu tw party=party", "lua", after="tw", before="twe", mn=1, premise=True, quote="Two is in One's group (a party unit named Two); otherwise F8 has no second player"),
                E("alive=yes near=yes", "lua", after="tw", before="twe", mn=1, premise=True, quote="Two is alive and within 30 yd of One after `.bot summon Two`; otherwise F8 cannot be judged")]
    a += [CLEAR, w(0.5), mark("su")]
    return Step("Camp", "Camp: the three summoners killed by `.die`, the three corpses read" + (", the stand, Two beside One, staying and passive" if two else ", the stand") + ", GM off follows in the Pull",
                a, chk, control=True, timeout=240)


def camp_respawn():
    """The Restore's camp: One on each summoner's spawn in turn, its corpse picked by name and `.respawn`ed, then the spawn read alive again
    (the three corpses by their spawn rows are left as they are: the card did not touch them)."""
    a = [lua("trtRn = 0 return 'tu rise armed'", "the respawn count is armed")]
    c = []
    for i, (nm, g, dead) in enumerate(CAMP, 1):
        if dead:
            continue
        tag = "kr%d" % i
        a += [CLEAR, w(0.3), say(".go creature %d" % g, "FALLBACK, cleanup: the hop onto spawn %d (%s): the nearest unit of that name is this spawn" % (g, nm)), w(2)]
        a += pick_unit(nm, mx=8) + [lua("return trtrise('%s')" % esc(nm), "FALLBACK, cleanup: `.respawn` on the corpse of %s (`Respawn()` clears its saved respawn time), sent only while the pick is dead" % nm), w(2.5)]
        a += [CLEAR, w(0.3)] + pick_unit(nm, mx=8) + lread(tag, "return trtunit('%s')" % esc(nm), "spawn %d alive again" % g, wait=0.5)
        c.append(E("no unit=ok", "lua", after=tag, before=tag + "e", mn=1,
                   quote="Restore: the camp's spawn %d (%s) is alive at its spawn again (respawned here by `.respawn`)" % (g, nm)))
    a += lread("rn", "return 'tu rs n=' .. trtRn .. ' end'", "a record: the corpses respawned by `.respawn`")
    return a, c


def boss_back(tag, die_first):
    """The boss alive and idle at its spawn, no Shadowform on it (a death and a respawn first when `die_first`)."""
    a = []
    if die_first:
        a += pick_unit(BOSS) + lread("bd", "if UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'tu bd=sent' end return 'tu bd=none'" % BOSS,
                                     "FALLBACK, cleanup: the fight ends: `.die` on the living boss (sent only while the selection is the living boss)")
        a += [w(3)] + pick_unit(BOSS) + lread("rs", "if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'tu rs=sent' end return 'tu rs=none'" % BOSS,
                                              "FALLBACK, cleanup: the boss's corpse is respawned (sent only while the selection is the dead boss)")
    a += [say(".go creature %d" % BOSS_GUID, "FALLBACK, cleanup: the respawned boss stands at its spawn point; One goes there so the client sees it again"), w(3), CLEAR, w(0.5)]
    a += pick_unit(BOSS) + lread(tag, "return trtunit('%s')" % BOSS, "the boss is back: alive and selected")
    a += [lua("if UnitName('target') == '%s' then SendChatMessage('.unaura %d', 'SAY') return 'tu unform sent' end return 'tu unform none'" % (BOSS, FORM),
              "FALLBACK, cleanup: Shadowform off the boss (sent only while the selection is the boss)"), w(1)]
    a += [mark("bz"), say(".list auras", "FALLBACK, a GM read: the boss's own auras"), w(2), mark("bze")]
    c = [E("no unit=ok idle", "lua", after=tag, before=tag + "e", mn=1, quote="Restore: the boss is alive and not in combat again, at its spawn"),
         aura_premise("bz"),
         F("id: %d " % FORM, "chat", after="bz", before="bze", quote="Restore: no Shadowform %d on the boss (a death and a respawn, or `.unaura`)" % FORM)]
    if die_first:
        c += [E("tu bd=sent", "lua", after="bd", before="bde", mn=1, premise=True, quote="the `.die` went to the living boss; otherwise the fight is not ended and cannot be judged")]
    return a, c


def restore_tail(c0):
    """One's auras and pool as they were."""
    a = unaura_all()
    a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') return 'tu hp restore ' .. trtHP0", "FALLBACK, cleanup: One's own health pool back (`.modify hp`, the value read in the Setup)"), w(1.5)]
    a += lread("hr", "return 'tu hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' end'", "One's pool is his own again")
    a += auras_read("ar", "One's own auras after the `.unaura`s")
    c = c0 + [E("tu hr max=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health pool is his own again"), aura_premise("ar")]
    c += [F("id: %d " % sp, "chat", after="ar", before="are", quote="Restore: the aura %d is off One again (`.unaura`; `.list auras`)" % sp) for sp in AURAS]
    return a, c


# ---------------------------------------------------------------------------------------------------------------------------------------- tu-concavius
def card_concavius():
    setup, extra = setup_steps(True)
    camp = camp_step(False)
    FS = "s%d" % (len(extra) + 2)  # the Fight step's own mark: Channel, Recast, Camp, Fight

    # ---- Fight: the pull (F1, F14), the timed abilities, the form, the second cycle (F2-F8, F10, P1-P7)
    a = [lua("trtA = nil trtArm = true trtH = nil trtH0 = nil trtSwing = nil return 'tu fight armed'", "armed: the fight's clock is set in the client when the boss's attack puts One in combat (PLAYER_REGEN_DISABLED)")]
    a += list(GM_OFF) + [w(2)]
    a += pick_unit(BOSS) + [mark("wk"), A({"melee": True}, "One holds melee with the boss (walks in from the stand, as a player does; it is the hold that brings him in reach)"),
                            wait_for("wire", ATT, 40, after="wk", c="F14: the boss attacks One on the way in (both worlds: the default AI attacks too), at most 40 s from the walk's start; its time is a"),
                            mark("a"), lua("trtArm = false if trtA then return 'tu a client' end trtA = GetTime() return 'tu a late'", "the clock is set by the client at the pull; only if the event never came is it stamped here, late, and the line says so")]
    a += [until("return trtback()", every=0.5, mx=40, c="the boss is picked and within 9.9 yd (never from beyond reach), at most 20 s")] + face_swing(1)
    a += [hold_until("trtA", 29, every=0.25, c="a+29"), lua("return trtstop()", "the swing stops before the burn and its fear (a swing refused while feared would fail the step); it starts again after the fear")]
    a += [hold_until("trtA", 32.5, c="a+32.5")]
    a += auras_read("a32", "One's own auras at about a+33: the fear 26049 (the burn at a+30)")
    a += [hold_until("trtA", 39, c="a+39: the fear (index 31, about 8 s) is over")] + back_on_boss()
    a += [hold_until("trtA", 40, c="a+40")] + hp_push(BOSS, 29, "h0", "h")
    a += lread("hh", "return 'tu hh ' .. (trtH and 'reached' or 'missing') .. ' end'", "the push reached the boss's 30 % tick (the stamp h)", wait=0.5)
    a += [hold_until("trtH", 1, every=0.25, mk="h1", c="h+1"), hold_until("trtH", 1.5, every=0.25, mk="hp", c="h+1.5"), hold_until("trtH", 2, every=0.25, mk="h2", c="h+2"),
          hold_until("trtH", 4, every=0.25, mk="h4", c="h+4"),
          until("return trtH ~= nil and GetTime() - trtH >= 1 and GetTime() - trtA >= 50.5", every=0.25, mx=200, mk="p5",
                c="the later of h+4 and a+50.5: P5's start, past the Piercing Shadow cast of a+48..a+50 (its 12 s cycle is fixed from a), so no 2 s cast falls in P5's gap before a+60"),
          hold_until("trtH", 10.5, every=0.25, mk="h10", c="h+10.5")]
    a += [until("return trtH ~= nil and (GetTime() - trtH >= 13 or GetTime() - trtA >= 58.5)", every=0.25, mx=200, c="the earlier of h+13 and a+58.5"),
          lua("return trtstop()", "the swing stops before the second burn and its fear")]
    a += [hold_until("trtH", 15.5, every=0.25, c="h+15.5")] + auras_read("a14", "One's own auras at h+15.5: Veil of Shadow 22687 (cast at h+12, at the latest h+14.3; it lasts 6 s) and Piercing Shadow 16429 (30 min)")
    a += [hold_until("trtA", 68.5, c="a+68.5: the second fear is over")] + back_on_boss()
    a += [hold_until("trtH", 26, c="h+26: every window of the form is over")]
    a += lread("ys", "return 'tu ys f1=' .. trtyc('Y', 'Let the void claim you...', trtA, -2, 2) .. ';  f7=' .. trtyc('Y', 'Embrace the void!', trtA, 19, 21.5) "
                     ".. ';  f10=' .. trtyc('Y', 'Perish.', trtA, 29, 31.5) .. ';  p1=' .. trtyc('Y', 'Bask in the power of the infinite void!', trtH, -1.5, 1.5) "
                     ".. ';  p7w=' .. trtyc('Y', 'Embrace the void!', trtA, 49, 51.5) .. ';  p7b=' .. trtyc('Y', 'Perish.', trtA, 59, 61.5) .. '; end'",
               "the yells heard in their windows (counted by their time from the fight's clock trtA, or h for the form's)", wait=0.5)
    a += [A({"melee": False}, "the melee hold ends")]
    c = [E(ATT, "wire", after="wk", before="a", mn=1,
           quote="F14: the boss attacks One on the walk in, before the gate's mark `a` (wire `attack start by 92213 on player [`, One's own form; melee itself is not on the wire); both worlds, the default AI attacks too"),
         F("attack start by", "wire", anchor=ATT, plus=0, within=60, without=["attack start by %d " % BOSS_ENTRY, "attack start by player"],
           quote="Pull: no creature but the boss attacks One in a..a+60 (One's own swing, `attack start by player`, is not an attacker; the stand is 32 yd from the boss, the camp is cleared and the nearest other hostile spawns are 83 yd away)"),
         F("tu a late", "lua", after="a", within=15, quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late by the wait's polling is a late clock and the reads cannot be judged"),
         # F1
         E("f1=1;", "lua", any_=["f1=2;"], after="ys", before="yse", mn=1,
           quote="F1: the yell \"Let the void claim you...\" (CHAT_MSG_MONSTER_YELL, benilla, unverified) once in a-2..a+2 (the aggro yell, `bt:57-60`; rows R1: AGGRO -> TALK 5502401)"),
         # F2
         st(29155, 2, 5.5, "F2: Drain Life 29155 on the victim, the first line in a+2..a+7.5 (`bt:170-177`, first 3-6 s, retried while casting)"),
         st(29155, 2, 37, "F2: three to thirteen Drain Life lines in a+2..a+39 (every 3-6 s; a cast that finds the boss casting waits: Piercing Shadow's 2 s and Void Bolt's 4 s casts hold it, so three at the least)", mn=3, mx=13),
         # F3
         st(17483, 3, 9.5, "F3: Shadow Bolt 17483 on a random unit, the first line in a+3..a+12.5 (`bt:197-216`, first 4-6 s; a `DoCast` that meets another cast of the same update is lost and re-armed 3-6 s, so at least one line by a+12.5)"),
         F("start 17483 by %d" % BOSS_ENTRY, "wire", anchor="start 17483 by %d" % BOSS_ENTRY, plus=0.5, within=2.2,
           quote="F3: out of form no two Shadow Bolts are under 2.7 s apart: no second line within 0.5-2.7 s of the first (re-armed 3-6 s, less one update; the first gap only: a window cannot anchor on each next line; P5's contrast)"),
         # F4
         st(15269, 5, 55, "F4: Blackout 15269 on a random unit, at least one line in a+5..a+60 (`bt:179-195`, first 6-16 s, then 6-12 s; a `DoCast` while the boss casts Piercing Shadow, a+12..a+14, or Void Bolt, about a+14..a+18 and a+23..a+30, "
                         "is lost and re-armed 6-12 s, so the first may come late twice; the push at a+40 does not touch its timer)"),
         # F5
         st(16429, 11, 27.5, "F5: Piercing Shadow 16429, at least one line in a+11..a+38.5 (`bt:218-234`, every 12 s from a: a+12, 24, 36; a `DoCast` that meets another cast of the same update, or Void Bolt's 4 s cast, is lost and the 12 s cycle goes on)"),
         E("id: 16429 ", "chat", after="a14", before="a14e", mn=1, quote="F5: Piercing Shadow's debuff 16429 (30 min) is on One at about h+15.5 (`.list auras`; One has none before the run)"),
         # F6
         st(22709, 11, 6, "F6: Void Bolt 22709 on the victim, the first line in a+11..a+17 (`bt:265-272`, 12 s; it waits for Piercing Shadow's cast)"),
         # F7
         st(26638, 19, 2.5, "F7: the warning's visual 26638 on self in a+19..a+21.5 (`bt:236-252`, the first at about 20 s)"),
         E("f7=1;", "lua", any_=["f7=2;"], after="ys", before="yse", mn=1, quote="F7: the yell \"Embrace the void!\" (CHAT_MSG_MONSTER_YELL, benilla, unverified) in a+19..a+21.5 (rows R1: TALK 5502405)"),
         # F8
         F(SNAP, "trt", anchor=ATT, anchor_log="wire", plus=18, within=5,
           quote="F8: the warning (C++ a+20, `bt:237-252`) does not summon One in a+18..a+23: One is the victim and the only player, and Summon Player 21150 goes to every living player in 75 yd but the victim; "
                 "One's client takes no teleport (`teleport: snapped to`, trt log; the triggered 21150 has no visual, so the server sends no cast line to read on the wire); passes on a rows world today, D7 is open with its core request"),
         # F10
         st(26049, 29, 2.5, "F10: Mana Burn 26049 in a+29..a+31.5 (`bt:254-263`, the first at 30 s)"),
         E("f10=1;", "lua", any_=["f10=2;"], after="ys", before="yse", mn=1, quote="F10: the yell \"Perish.\" (CHAT_MSG_MONSTER_YELL, benilla, unverified) in a+29..a+31.5 (rows R1: TALK 5502406)"),
         aura_premise("a32"),
         E("id: 26049 ", "chat", after="a32", before="a32e", mn=1, quote="F10: the burn's fear 26049 is on One at about a+33 (`.list auras`; the fear lasts about 8 s, duration index 31)"),
         # the push
         E("tu hh reached", "lua", after="hh", before="hhe", mn=1, premise=True, quote="the push took the boss under 30 % (the client's tick h); otherwise the form's windows cannot be judged"),
         # P1, P2
         F("aura+ %d %d" % (BOSS_ENTRY, FORM), "wire", after=FS, before="h0", quote="P1: no Shadowform 16592 on the boss from the pull to the push's start (`bt:133-140`: only at 30 % health)"),
         E("aura+ %d %d" % (BOSS_ENTRY, FORM), "wire", after="h0", before="hp", mn=1,
           quote="P1: Shadowform 16592 on the boss from the push's start to h+1.5 (the form comes at 30 % health, on every update in the C++, on the 500 ms tick in rows R1: window D11 holds both, `h` is the client's tick that sees the boss under 30 %)"),
         E("p1=1;", "lua", any_=["p1=2;"], after="ys", before="yse", mn=1, quote="P1: the yell \"Bask in the power of the infinite void!\" (CHAT_MSG_MONSTER_YELL, benilla, unverified) in h-1.5..h+1.5 (rows R1: TALK 5502404)"),
         E("aura+ %d 2148" % BOSS_ENTRY, "wire", after="h0", before="hp", mn=1,
           quote="P2 (the fixed behaviour, module item 1): the Periodic Shadow Storm 2148 is applied to the boss with the form (cast triggered, DECISIONS 2): `aura+ 92213 2148` by h+1.5; "
                 "or the triggered cast's own line `spell 2148 by 92213` (the aura may carry no client slot); the module's `DoCast` comes right after Shadowform's and is lost, so 2148 is never applied (the defect); the fix and the rows copy it", any_=["spell 2148 by %d" % BOSS_ENTRY]),
         E("spell 26546 by %d" % BOSS_ENTRY, "wire", after="h4", within=7.5, mn=1,
           quote="P2 (the fixed behaviour, module item 1): the storm's first tick, Shadow Storm 26546 triggered by 2148's 9 s period, in h+4..h+11.5 (red on C++ until the fix, as above)"),
         # P3
         F("start 30138 by %d" % BOSS_ENTRY, "wire", after="h0", before="h4", quote="P3: no Shadow Shock 30138 before h+4 (`bt:142-154`: its first 6-10 s run only in form)"),
         E("start 30138 by %d" % BOSS_ENTRY, "wire", after="h4", within=17.5, mn=1,
           quote="P3: Shadow Shock 30138 on self, the first line in h+4..h+21.5 (6-10 s after the form; a `DoCast` while the boss casts Piercing Shadow, 2 s in every 12, is lost and re-armed 6-10 s)"),
         E("start 30138 by %d" % BOSS_ENTRY, "wire", after="h4", within=21, mn=1, mx=4, quote="P3: one to four Shadow Shocks in h+4..h+25 (every 6-10 s: never more than four; a lost cast leaves one)"),
         # P4
         E("start 22687 by %d" % BOSS_ENTRY, "wire", after="h10", within=4.5, mn=1, quote="P4: Veil of Shadow 22687 on the victim in h+10.5..h+15 (`bt:156-168`, 12 s after the form; retried while the boss casts, Piercing Shadow's 2 s at the most)"),
         aura_premise("a14"),
         E("id: 22687 ", "chat", after="a14", before="a14e", mn=1, quote="P4: Veil of Shadow's aura 22687 (6 s) is on One at about h+15.5 (`.list auras`)"),
         # P5
         E("start 17483 by %d" % BOSS_ENTRY, "wire", after="p5", anchor="start 17483 by %d" % BOSS_ENTRY, plus=0.5, within=2.8, mn=1,
           quote="P5: in form the next Shadow Bolt comes 0.5-3.3 s after the first one past `p5` (the later of h+4 and a+50.5: that bolt is cast in form, `bt:205-208` re-arms 1.5-3 s, one update's tolerance; no Piercing Shadow cast falls in the gap; "
                 "the first gap only; D10 is open: the first bolt in form may wait up to 6 s)"),
         # P6
         F("start 22709 by %d" % BOSS_ENTRY, "wire", after="h2", within=23, quote="P6: no Void Bolt 22709 in h+2..h+25 (`bt:266`: not in form)"),
         # P7
         st(26638, 49, 2.5, "P7: the second warning 26638 in a+49..a+51.5 (the warning keeps its 30 s cycle in form, `bt:236-263`)"),
         E("p7w=1;", "lua", any_=["p7w=2;"], after="ys", before="yse", mn=1, quote="P7: the yell \"Embrace the void!\" in a+49..a+51.5"),
         st(26049, 59, 2.5, "P7: the second Mana Burn 26049 in a+59..a+61.5"),
         E("p7b=1;", "lua", any_=["p7b=2;"], after="ys", before="yse", mn=1, quote="P7: the yell \"Perish.\" in a+59..a+61.5"),
         F(SNAP, "trt", anchor=ATT, anchor_log="wire", plus=48, within=5,
           quote="F8: no summon of One at the second warning either (C++ a+50): no `teleport: snapped to` in a+48..a+53 (One alone and the victim)")]
    fight = Step("Fight", "Fight: the pull, Drain Life, Shadow Bolt, Blackout, Piercing Shadow, Void Bolt, the warning, Mana Burn, the push to 30 % and the form with its own casts, the second cycle "
                          "(F1-F8, F10, F14, P1-P7)", a, c, timeout=420)

    # ---- Kill: the say, the death and the respawn delay (K3, K4)
    a = [lua("trtKd0 = trtDie['%s'] or 0 trtNi = nil return 'tu kill armed'" % BOSS, "armed: the dies-lines already heard are not this kill's"), SELF, w(0.5),
         say(".modify hp 500000", "FALLBACK, a pool of 500000 again before the kill (it sets health and max)"), w(1.5)]
    a += pick_unit(BOSS)
    a += [mark("d"), lua("trtD = GetTime() if UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'tu die=sent' end return 'tu die=none'" % BOSS,
                         "FALLBACK, the kill (364578 hp): `.die` on the boss (JustDied runs as at a player's kill), sent only while the living boss is the selection; its time is d"), w(3.5)]
    a += lread("ky", "return 'tu ky say=' .. trtyc('S', 'Void... awaits.', trtD, 0, 3) .. ';  end'", "the says heard in d..d+3 (a say is CHAT_MSG_MONSTER_SAY)", wait=0.5)
    a += pick_unit(BOSS) + npcinfo("n1", "FALLBACK, a GM read: the corpse's respawn line at about d+5 (`SpawnTime: Full:<delay> Remain:<left>`)")
    c = [E("tu die=sent", "lua", after="d", within=3, mn=1, premise=True, quote="the `.die` went to the living boss and to no other unit; otherwise cannot judge"),
         E("npcFlags: ", "chat", after="n1", before="n1e", mn=1, premise=True, quote="the `.npc info` reply on the corpse came; otherwise its respawn line cannot be judged"),
         E("say=1;", "lua", any_=["say=2;"], after="ky", before="kye", mn=1,
           quote="K3: the say \"Void... awaits.\" (CHAT_MSG_MONSTER_SAY, 66111, benilla, unverified) once in d..d+3 (`bt:111`; rows R1: DEATH -> TALK 66111)"),
         E("Full:3d", "chat", any_=["Full:4d", "Full:5d"], after="n1", before="n1e", mn=1,
           quote="K4: the corpse's respawn delay is 3, 4 or 5 days (`urand(3, 5) * DAY`, `bt:113-123`; the reply is `SpawnTime: Full:<delay> Remain:<left>`; the rows' three values are the same days, D12)")]
    kill = Step("Kill", "Kill: the boss dies: the say and a respawn delay of 3 to 5 days (K3, K4)", a, c, timeout=150)

    # ---- Dies: exactly one dies-line (green on both modes)
    a = lread("dk", "return 'tu dk dies=' .. ((trtDie['%s'] or 0) - (trtKd0 or 0)) .. ' end'" % BOSS, "the dies-lines of the boss since the kill was armed", wait=0.5)
    c = [E("tu dk dies=1 end", "lua", after="dk", before="dke", mn=1, quote="K3: exactly one \"Concavius dies.\" line since the kill (count the \"dies\" lines, not \"You have slain\"; benilla, unverified)")]
    dies = Step("Dies", "Dies: one \"dies\" line for the boss (K3)", a, c, timeout=60)

    # ---- Respawn (K6)
    a = [say(".gm on", "FALLBACK, K6: One is a GM for the respawn"), w(1)] + pick_unit(BOSS)
    a += [mark("r"), lua("trtR = GetTime() if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'tu respawn=sent' end return 'tu respawn=none'" % BOSS,
                         "FALLBACK, K6: the boss's corpse is respawned (sent only while the selection is the dead boss); its time is r"), w(5.5)]
    a += lread("ry", "return 'tu ry yell=' .. trtyc('Y', 'Make your peace mortals, void approaches!', trtR, 0, 5) .. ';  end'", "the yells heard in r..r+5", wait=0.5)
    a += [say(".go creature %d" % BOSS_GUID, "FALLBACK: a respawned creature appears at its spawn point; One goes there so the client sees it"), w(3), CLEAR, w(0.5)]
    a += pick_unit(BOSS) + lread("rv", "return trtunit('%s')" % BOSS, "the respawned boss: alive")
    a += [mark("rb"), say(".list auras", "FALLBACK, a GM read: the respawned boss's auras"), w(2), mark("rbe")]
    c = [E("tu respawn=sent", "lua", after="r", within=2, mn=1, premise=True, quote="the `.respawn` went to the dead boss; otherwise cannot judge"),
         E("yell=1;", "lua", any_=["yell=2;"], after="ry", before="rye", mn=1,
           quote="K6: the yell \"Make your peace mortals, void approaches!\" (CHAT_MSG_MONSTER_YELL, benilla, unverified) in r..r+5 after `.respawn` (`bt:67-71`, `JustRespawned`; rows R1: SPAWNED -> TALK 5502402)"),
         E("no unit=ok idle", "lua", after="rv", before="rve", mn=1, quote="K6: the boss is alive again at its spawn after `.respawn`"),
         aura_premise("rb"),
         F("id: %d " % FORM, "chat", after="rb", before="rbe", quote="K6: the respawned boss holds no Shadowform %d (a fresh object)" % FORM)]
    respawn = Step("Respawn", "Respawn: the corpse respawned by `.respawn`: the yell, the boss alive without Shadowform (K6)", a, c, timeout=150)

    # ---- Restore
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1)]
    ra, rc = camp_respawn()
    a += ra
    ba, bc = boss_back("ba", False)
    a += ba
    ta, tc = restore_tail(rc + bc)
    a += ta
    restore = Step("Restore", "Restore: the summoners respawned, the boss alive without Shadowform, One's auras and pool as they were", a, tc, timeout=300)

    steps = finish(setup, extra + [camp, fight, kill, dies, respawn, restore])
    steps = [s for s in steps]
    add("tu-concavius", "Concavius", "Turtlhu: Concavius's drain, bolts, stun, warning, mana burn, Shadowform and its own death and respawn on their timers (W2, N1, N2, F1-F8, F10, F14, P1-P7, K3, K4, K6)",
        steps, 360, SETUP_WHY, HEADER_CONCAVIUS, EXPECT_CONCAVIUS)


# ---------------------------------------------------------------------------------------------------------------------------------------- tu-void-summon
def card_void_summon():
    setup, extra = setup_steps(False)
    camp = camp_step(True)

    # ---- Pull
    a = [lua("trtA = nil trtArm = true trtSwing = nil return 'tu pull armed'", "armed: the fight's clock is set in the client when the boss's attack puts One in combat (PLAYER_REGEN_DISABLED)")]
    a += list(GM_OFF) + [w(2)]
    a += pick_unit(BOSS) + [mark("wk"), A({"melee": True}, "One holds melee with the boss (walks in from the stand, as a player does; Two stays at the stand, passive)"),
                            wait_for("wire", ATT, 40, after="wk", c="F14: the boss attacks One on the way in (both worlds: the default AI attacks too), at most 40 s from the walk's start; its time is a"),
                            mark("a"), lua("trtArm = false if trtA then return 'tu a client' end trtA = GetTime() return 'tu a late'", "the clock is set by the client at the pull; only if the event never came is it stamped here, late")]
    a += [until("return trtback()", every=0.5, mx=40, c="the boss is picked and within 9.9 yd, at most 20 s")] + face_swing(1)
    a += [hold_until("trtA", 4, c="a+4: every window of the step closes before its end")]
    c = [E(ATT, "wire", after="wk", before="a", mn=1,
           quote="F14: the boss attacks One on the walk in, before the gate's mark `a` (wire `attack start by 92213 on player [`, One's own form); both worlds, the default AI attacks too"),
         F(ATT_TWO, "wire", after="wk", before="a", premise=True,
           quote="the boss's first victim is One: no `attack start by 92213 on player-` (Two's form) before the gate; otherwise One is not the victim, the warning's exclusion is turned round and F8 cannot be judged"),
         F("attack start by", "wire", anchor=ATT, plus=0, within=3, without=["attack start by %d " % BOSS_ENTRY, "attack start by player"],
           quote="Pull: no creature but the boss attacks One in a..a+3 (the camp is cleared; a player's own attack, `attack start by player`, is not an attacker)"),
         F("tu a late", "lua", after="a", within=3, quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late is a late clock and the reads cannot be judged (the line comes right after `a`)")]
    pull = Step("Pull", "Pull: the walk in, the boss attacks One (F14)", a, c, timeout=150)

    # ---- Warning (F8)
    a = [A({"melee": True}, "One keeps melee with the boss for the long wait (the hold is per step: the Pull's ended with it)"),
         hold_until("trtA", 17.5, every=0.25, mk="w1", c="a+17.5: the window of the first warning opens"), hold_until("trtA", 18, c="a+18")]
    a += lread("t18", "local u = trttwo() if not u then return 'tu t18 party=none end' end return 'tu t18 near=' .. (CheckInteractDistance(u, 3) and 'yes' or 'no') .. ' end'",
               "Two still at the stand before the warning: not within 10 yd of One, who stands in melee with the boss", wait=0.5)
    a += [hold_until("trtA", 23, c="a+23")]
    a += lread("t23", "local u = trttwo() if not u then return 'tu t23 party=none end' end return 'tu t23 near=' .. (CheckInteractDistance(u, 3) and 'yes' or 'no') .. ' end'",
               "Two within 10 yd of One (who stands in melee with the boss) after the summon", wait=0.5)
    a += [A({"melee": False}, "the melee hold ends")]
    c = [E("tu t18 near=no", "lua", after="t18", before="t18e", mn=1, premise=True,
           quote="Two is still at the stand, more than 10 yd from One, at a+18 (`+stay`, `+passive`); otherwise a move to One after the warning cannot be told from his own walk"),
         F(ATT_TWO, "wire", any_=["melee by %d on player-" % BOSS_ENTRY], after="w1", before="t23e", premise=True,
           quote="One stays the boss's victim through the warning: no attack or swing of the boss on Two (`player-`) in a+17.5..a+23; otherwise the exclusion cannot be judged"),
         E("tu t23 near=yes", "lua", after="t23", before="t23e", mn=1,
           quote="F8: the warning (C++ a+20, one update after the 20 s timer, `bt:237-252`) summons Two, the living player in 75 yd who is not the victim: at a+23 Two stands within 10 yd of One, who is in melee with the boss "
                 "(CheckInteractDistance 3 = 9.9 yd; Summon Player 21150 puts him at the boss; the triggered 21150 has no visual, so the server sends no cast line and the wire has none to read; rows R1: START_SCRIPT_FOR_ALL with its condition; D7 is open with its core request)"),
         F(SNAP, "trt", after="w1", before="t23e",
           quote="F8: the victim is not summoned: One's client takes no teleport (`teleport: snapped to`, trt log) in a+17.5..a+23 (the C++ skips `GetVictim()`)")]
    warning = Step("Warning", "Warning: the boss's warning summons Two, not One (F8)", a, c, timeout=120)

    # ---- Restore
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1),
         say(".bot strategy -passive Two", "FALLBACK, cleanup: Two acts again (`+passive` is saved with the bot)"), w(1),
         say(".bot strategy -stay Two", "FALLBACK, cleanup: Two follows again (`+stay` is saved with the bot)"), w(1),
         lua("UninviteByName('Two') return 'tu two kicked'", "FALLBACK, cleanup: Two leaves the group"), w(2),
         say(".bot remove Two", "FALLBACK, cleanup: the bot logs out"), w(2)]
    ba, bc = boss_back("ba", True)
    a += ba
    ra, rc = camp_respawn()
    a += ra
    ta, tc = restore_tail(rc + bc)
    a += ta
    restore = Step("Restore", "Restore: Two's `+stay` and `+passive` off, Two out of the group, the fight ended, the boss respawned, the summoners respawned, One's auras and pool as they were", a, tc, timeout=300)

    steps = finish(setup, [camp, pull, warning, restore])
    add("tu-void-summon", "Concavius", "Turtlhu: the warning's Summon Player takes Two to the boss and not One, the victim (W2, F8)",
        steps, 200, SETUP_WHY, HEADER_VOID, EXPECT_VOID, party="Two")


SETUP_WHY = ("the fixed cost of the run: the hop to the boss, the premises, the AI read, the pool, the camp's clearing (the camp's units pull a level 60 before the boss does) "
             "and the hop to a stand 32 yd off (no game_tele names the place)")
TRASH = ("clear", "the camp is cleared in the Camp step by `.die` (Gozzo, Liang, Jabiry) and respawned in the Restore; the two Burning Blade Summoners and the Burning Blade Invoker are corpses by their spawn rows "
         "(spawn_flags 128), read dead and left alone; the nearest other hostile spawns (Bael'dun Diggers) lie 83 yd away and 30 yd lower, and the Fight forbids any other attacker")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-wboss-turtlhu loaded: the scripts' AIs) and on a rows world (rows run: i3 / w1, the module not loaded). The world picks the mode; the card neither cleans nor switches it, "
    "and the AI read (`mark(\"ai\")`) records the boss's class as the world proof (W2). `depends` holds the module, the rows update that gives the boss its abilities (20261118810000, the block 5502401-5502499), its delta 20261118930000 and the harness crate. "
    "Quote keys: W / N / F / P / K / S / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; R1 = the rows package. "
    "Setup is the shortest legal way to the subject: the hop to the boss, god mode, the premises, the AI read, the pool, the camp cleared by `.die` (it pulls a level 60 before the boss does) and the hop to a stand 32 yd off; "
    "`.gm off` opens the Pull, and the walk in, the pull, the swing and the fight are a player's. "
    "The client's yell, say and \"dies\" texts and the `.npc info` line are benilla's and unverified until a first run records them, so every text is a substring of the SHEET's quote or a server read. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not). "
    "Every window hangs on the boss's own attack line (`anchor_on`) or on a mark set inside its own step; the one `wait_for` is the pull's `attack start by 92213 on player [`, which both modes produce (the default AI attacks too); the bracket keeps it One's: a second player is `player-<guid> [` on the wire, "
    "and the bare `on player` let the boss's attack on Two pass the gate (round 1, tu-void-summon: Two walked in first, One was not yet in combat, the clock was stamped late). "
    "Summon Player 21150 is cast triggered and has no visual, so the server sends neither its start nor its go (`Spell::IsNeedSendToClient`): F8 reads its effect, One's own teleport (`teleport: snapped to`, trt log) and Two's place. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

HEADER_COMMON = [
    "Lead faction: One (Alliance): the boss (faction 14) and its summoners (faction 16) are hostile to both factions: neutral content, no faction branch exists in the module. ",
    "THE STAND: the boss stands still (movement 0, wander 0) at (-1962.77, 545.57, 166.40) on a plateau of western Mulgore with its camp around it: Gozzo, Liang and Jabiry 7-9 yd off, two Burning Blade Summoners 5 and 7 yd, "
    "the Invoker 24 yd (SHEET 1.2). The two Burning Blade Summoners and the Invoker are corpses by design: their spawn rows carry spawn_flags 128 (SPAWN_FLAG_DEAD: loaded dead, `IsDeadByDefault`, never alive; every run so far saw them at hp 0 from the first frame), so the Camp reads each dead and sends it nothing. "
    "The Camp kills the three summoners by `.die`, one spawn at a time: One hops onto each spawn by its guid, so the pick by name is that spawn, and each is read dead after it (a walk in would pull them first; `.aoedamage` would hit the boss too). One then stands 32 yd from the boss at 55 degrees: an offline probe of the extracted maps "
    "over every 11 degrees found overhead objects 8-12 yd from the boss on the other sides and open ground to 54 yd on this one; the nearest other hostile spawns (Bael'dun Diggers) are 83 yd away and 30 yd lower; the boss's aggro radius "
    "against a level 60 is about 23 yd, so the stand is out of it. ",
    "WHAT THE RESTORE UNDOES: the summoners (One on each of the three spawns in turn, its corpse picked by name and `.respawn`ed, `Respawn()` clearing the saved respawn time, then the spawn read alive; a summoner missing at the Setup, a corpse gone and its respawn of days pending, stays missing and turns that Restore clause red; the three Burning Blade corpses were not touched and are not restored), the boss (alive at its spawn, no Shadowform: `.unaura`; "
    "after a fight still on, `.die` then `.respawn`), the auras (`.unaura` 26049, 22687, 16429, 15269, 17483), One's health pool (`.modify hp` to the value read in the Setup). "
    "What stays: god mode (every card keeps it; `.god off` is sent by no card but one whose subject is One's death), One's place at the boss's spawn, the boss's respawn delay of 3 to 5 days on the live object until the next restart "
    "(set by the kill, K4; `Respawn()` clears the saved respawn row; it holds for the next natural death, as after any kill by a player), and the summoners' respawn delays of 4 to 7 days (the same). "
    "No event, item, quest or game_event is touched (G1). ",
    "NOT WITH: tu-concavius and tu-void-summon run not with each other, nor with a second run of the same card on the same world: each fights, kills and respawns guid 2567951 and the camp. "
    "The card changes no world-wide state (no event clock, overlay, time, restart or module switch), so it does not need its world alone. ",
    "TIMES: every a-window is counted from the boss's own attack line `a` (the first update with a victim is that moment, `bt` timers), each C++ time T in a+T-1 .. a+T+1.5 (a random time T1-T2 in a+T1-1 .. a+T2+1.5); "
    "the Lua reads are timed from a Lua clock set by the client at the pull itself (PLAYER_REGEN_DISABLED), so they sit on `a`; the wire wait stays the gate, and a clock stamped after it is the line `tu a late`, forbidden. "
    "A window of a `DoCast` ability is \"at least one line\" and holds the loss: a `DoCast` while the boss casts (Piercing Shadow 2 s at a+12k, Void Bolt 4 s) or on the same update as another cast is lost and only re-armed (F11), so Blackout's window runs to a+60, Piercing Shadow's to a+38.5, Shadow Shock's first to h+21.5. The yells and says are read from a recorder of CHAT_MSG_MONSTER_YELL / CHAT_MSG_MONSTER_SAY with its times, counted in the windows at the step's end. ",
    "FALLBACKs: the hop, god mode, the stand's `.go xyz`, the pool (`.modify hp 500000`), the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`), the camp's `.die`, the push to 30 %, the kill by `.die` (364578 hp: the boss's health is not "
    "the subject), `.respawn` and the clean-up. The walk in, the pull, the swing and the fight are One's own, GM off; the melee hold walks him in from the stand and keeps him in reach, and the swing starts once, only within 9.9 yd. "
    "Mana Burn's fear (index 31, about 8 s) is not in the judge's table of mechanics, so a swing refused while feared would fail the step: the swing stops before the burn and starts again after the fear (the face first), as a player stops before a fear he sees coming. One is a warrior: the burn finds no mana, so F10 is judged by the cast, the yell and the fear, not a mana loss. ",
]

HEADER_CONCAVIUS = HEADER_COMMON + [
    "One alone: he is the whole threat list, so he is the victim and every random target, and the warning's summon excludes him (F8's forbid). Every read of his own auras selects him (`TargetUnit('player')`) and then the boss again. "
    "Measures W2, N1, N2, F1-F8, F10, F14, P1-P7, K3, K4, K6 (SHEET 5.1: Setup; Channel; Recast; Camp; Fight with the Pull in it; Kill; Dies; Respawn; Restore). ",
    "THE FIGHT STEP holds the Pull, the Fight and the Form, which the SHEET lists as three: a window counted from the boss's attack line cannot be read from a mark another step set (the harness cuts it at that step's end), and the Form's windows "
    "hang on marks the push sets inside the same step (h0 at the push's start, h on the tick that sees the boss under 30 %, h+1 ... h+10.5 on the Lua stamp of that tick). The push comes at a+40, after the fear, so `h` falls at about a+43-48; "
    "when it lands after a+49 the second cycle's windows (a+49..a+51.5, a+59..a+61.5) are judged as F7 / F10 and are out of form (SHEET 7.3). The Pull's forbid, F8's forbids and P6's forbid pass on a rows world today, but the step is one verdict. "
    "P5 and F3's contrast read one gap each (a window cannot anchor on each next line): F3 the first out of form, P5 the first after `p5`, the later of h+4 and a+50.5, so no Piercing Shadow cast (a+48..a+50, a+60..a+62) falls in it. P2 judges the fixed behaviour by the 2148 aura or its triggered cast and the storm's first tick `spell 26546`. ",
    "KNOWN FAILS: (1) none from the rows: the rows package R1 (ids 5502401-5502499, update 20261118810000) is applied, so Channel, Fight, Kill and Respawn are judged on both modes and `expect_fail` is empty; a rows world without that update "
    "gives the boss no abilities, no yells, no death say and no 3-5 day respawn, and those four steps go red there. "
    "(2) Two steps judge the module fix (on the line since d85829f76) and are red on a C++ world whose build predates it: Fight's P2 (module item 1: the `DoCast` of the Periodic Shadow Storm 2148 came right after Shadowform's and was lost; "
    "the fix casts 2148 triggered, the rows copy it) and Recast (module item 3: the summoners recast Dark Channeling 21157 on every update; the fix casts only when the aura is missing, the rows copy it). "
    "(3) Open, with core requests to be filed with the rows, no divergence accepted: D7 (\"but the victim\": the exact request is a condition true when the source's `GetVictim()` is the target), D9 (the kill filter: IS_PLAYER value1 2; "
    "no card reads it, K1 / K2 need a level 50+ character the boss kills), D10 (the first Shadow Bolt in form: SET_EVENT_TIMER taking another event's remaining time; P5 starts past it), D11 (the 30 % check: `EFLAG_PRECISE` for EVENT_T_HP; "
    "P1's window holds both the C++ and today's rows' 0.5 s tick). ",
    "SHEET POINTS NOT FOLLOWED: (1) the Pull, the Fight and the Form are one step (above); (2) the Summoners step of the SHEET's Setup is two steps of their own, Channel (N1) and Recast (N2), before the Camp, because a failed clause in a control step "
    "turns every step into cannot-judge; (3) the Dies check is a step of its own, apart from the Kill step's say and delay; (4) the Restore sends no `.god off` (the linter refuses it outside a card about One's death); "
    "(5) no `gps_probe` ends a step: every forbid reads a wire or Lua log, which the judge accepts empty; (6) the camp is cleared and respawned by a hop onto each spawn and a pick by name, not one `.respawn` with no selection (the server keeps the last pick: it would be refused); "
    "(7) the Kill's `.die` stands in for the SHEET's 364578-hp kill, as the SHEET names it. About 5-7 min.",
]

HEADER_VOID = HEADER_COMMON + [
    "One and Two (the immortal bot of the harness's Parta step): One tanks, Two is the player who is not the victim. Two is brought to One at the stand by `.bot summon Two`, god mode on him, and held there by `.bot strategy +stay` and `+passive`: "
    "he does not walk in, swing or take threat, so One is the boss's victim (a premise of the Pull and the Warning: no `on player-` attack or swing by the boss) and Two, 32 yd from the boss, is inside its 75 yd. "
    "F8 reads the summon by its effect: Two at the stand (more than 10 yd from One) at a+18, within 10 yd of One at a+23, and no teleport of One in a+17.5..a+23. Measures W2, F8 (SHEET 5.1: Setup; Pull; Warning; Restore). "
    "The Pull is its own step (green on a rows world today); its F14 clause ends at the gate's mark `a` (a 45 s window held the step to the walk's start + 45 s and opened the Warning at a+42 in round 1); the Warning's windows hang on marks the Lua clock sets inside the step (a+17.5). ",
    "KNOWN FAILS: none from the rows: the rows package R1 (ids 5502401-5502499, update 20261118810000) is applied, so the Warning is judged on both modes and `expect_fail` is empty (a rows world without that update never warns: Warning red there). "
    "D7 is open with its core request (a condition true when the source's `GetVictim()` is the target); no divergence is accepted. No step here judges a module fix. ",
    "SHEET POINTS NOT FOLLOWED: (1) One drops GM at the stand, 32 yd from the boss, with Two beside him, not 50 yd off: Two stays there (`+stay`, `+passive`), inside the boss's 75 yd; "
    "(2) the SHEET's Pull and Warning keep their order, but F8 is not a count of `spell 21150` lines (the server sends none for this triggered spell without a visual): it is Two's move from the stand to the boss and no teleport of One, "
    "the window a+17.5..a+23 around the C++ a+20 (no lost try: the warning runs on its timer, no cast check); (3) the Restore sends no `.god off`, and takes Two's `+passive` and `+stay` off. About 3-4 min.",
]

EXPECT_CONCAVIUS = {}
EXPECT_VOID = {}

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
    two = c.party == "Two"
    L = []
    L.append("# GENERATED by test-cases/Turtlhu/tu_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Turtlhu/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-wboss-turtlhu loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the walk in, the pull, the swing and the fight; GM only for the setup (`.gm`, `.god`, `.go` to the place, the pool, the camp's `.die`) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    if two:
        L.append('companion = [{ name = "Two", role = "dps" }]   # the bot of the party; the Parta step brings it in and groups it')
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-wboss-turtlhu"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = %s" % ("true" if c.cid == "tu-void-summon" else "false"))
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "tu"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Turtlhu"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-wboss-turtlhu/",')
    L.append("]")
    L.append('dungeon = "Turtlhu"')
    L.append("depends = [")
    for d in ["core:modules/mod-wboss-turtlhu/", "core:sql/database_updates/world/20261118810000_world.sql", "core:sql/database_updates/world/20261118930000_world.sql", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = %s' % ('["One", "Two"]' if two else '["One"]'))
    L.append("group = %s" % ("true" if two else "false"))
    L.append("")
    for stp in c.steps:
        luaends = set(d.get("before") for d in stp.checks if d.get("log") == "lua" and d.get("before"))
        acts2 = []
        for (d, cm) in stp.actions:
            if "mark" in d and d["mark"] in luaends and acts2 and "lua" in acts2[-1][0]:
                acts2.append(({"wait": 1}, "margin: the chunk's line lands before the mark"))
            acts2.append((d, cm))
        stp.actions = acts2
        L.append("[[step]]")
        L.append("name = %s" % jstr(stp.name))
        L.append("card_text = %s" % jstr(stp.text))
        if stp.control:
            L.append("control = true")
        if stp.timeout:
            L.append("timeout = %d" % stp.timeout)
        L.append("actions = [")
        for (d, cm) in stp.actions:
            line = "  %s," % tv(d)
            if cm:
                line += "   # " + cm
            L.append(line)
        L.append("]")
        if stp.checks:
            L.append("checks = [")
            for d in stp.checks:
                L.append("  %s," % tv(ordered(d)))
            L.append("]")
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


def main():
    card_concavius()
    card_void_summon()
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
