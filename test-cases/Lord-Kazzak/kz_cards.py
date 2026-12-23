import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Lord-Kazzak/kz_cards.py"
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



# ==== the floor table: the one literal teleport (the stand 28 yd from the boss's spawn) takes its z from the server's floor
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "kz_floor.tsv"), "test-cases/Lord-Kazzak/kz_cards.py", check=CHECK_ONLY)

# ==== Lord Kazzak pieces
BOSS, BOSS_ENTRY, BOSS_GUID = "Lord Kazzak", 12397, 156950
LEAD = "Pali"  # the Alliance Human Paladin lead: the Mark of Kazzak takes mana players only
ONE = "ONE_WARRIOR_BASE"  # the Warrior lead in a text of a card led by another lead (kept apart from the lead swap, written back as the base name)
SPAWN_XY = (-12226.8, -2433.57)  # the spawn row of guid 156950 (map 0), point 1 of its 20-point path
# the stand: 28 yd from the spawn to the west-south-west, on plain terrain (the +y side is a rock rising 12 m in 28 yd, the east and south are the path). No hostile unit is within 90 yd of it
# (the nearest, Dreadlord 3661 at (-12180.7, -2516.42), is 91 yd off); path point 20 (the end of the loop, where the boss waits 90 s) is 18 yd from it and point 2 is 49 yd
STAND_XY = (-12246.6, -2453.37)
STAND_GO = FLOOR.go(0, STAND_XY[0], STAND_XY[1], 1.9, "the stand, 28 yd from the spawn of Lord Kazzak on plain terrain with no demon within 90 yd")
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_BOSS = ("boss_lordkazzakAI", ROWS_AI)
ATT = "attack start by %d on player" % BOSS_ENTRY
NOT_ATT = ["attack start by %d " % BOSS_ENTRY, "attack start by player"]
NOT_TGT = ["target %d -> player" % BOSS_ENTRY]
AURAS = [21056, 21063, 8078]  # the Mark, the Reflection and Thunderclap's slow: the only auras the fight leaves on One

# The Soul step's kill: One's pool goes to 1500 in the client, 0.7 s after each melee blow of the boss (1800 ms base attack time), so the next
# blow kills him. 1500 is above the boss's instant spells (the volley 638-862, a crit about 1293; Thunderclap 67-69 on the lab's One) and below
# its melee (a plain hit 1818-1984 on the lab's One, w1/w2-20261121-142832; 2000 left him alive and a spell made the kill) and Cleave (2070 or
# more; an on-next-swing spell, kept apart from the generic spells, so Capture Soul still comes after it). A drop that meets no blow is put back
# to 500000 1.6 s after it, before the next spell could kill: Void Bolt (2770-3222) has a 4 s cast that starts after the last blow, so it lands
# after the pool is back, and its "begins to cast" line also puts the pool back and blocks a drop for 4.7 s; no kill falls while a cast would
# refuse Capture Soul (a kill by a spell's hit: the cast starts and the evade cancels it, wire `start 21054` with no `spell 21054`). A GM line acts on the selection, and the death poll keeps the boss selected: each send selects
# One first, sends on the next frame and picks the boss again on the frame after (trtKq; the poll leaves the selection alone while one is queued).
KILL_LUA = (
    "trtKA = true trtKm = nil trtKsp = nil trtKn = nil trtKl = nil trtKlow = false trtKs = 0 trtKe = false trtKfb = false trtK0 = GetTime() trtKc = 0 trtKq = nil "
    "function trtkq(v) trtKq = { v = v, ph = 0, t = GetTime() } end "
    "if not trtKF then trtKF = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS', 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_MISSES', 'CHAT_MSG_SPELL_CREATURE_VS_SELF_DAMAGE', "
    "'CHAT_MSG_SPELL_CREATURE_VS_SELF_BUFFS', 'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_DAMAGE', 'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_BUFFS' }) do trtKF:RegisterEvent(e) end "
    "trtKF:SetScript('OnEvent', function() if not trtKA then return end local m = tostring(arg1) if not string.find(m, '" + BOSS + "', 1, true) then return end "
    "local t = GetTime() "
    "if event == 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS' then trtKe = true trtKm = t trtKn = t + 0.7 "
    "elseif event == 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_MISSES' then trtKe = true trtKn = t + 0.7 "
    "elseif string.find(m, 'begins to cast', 1, true) then trtKc = t if trtKlow and UnitHealth('player') > 0 then trtkq(500000) trtKlow = false trtKl = nil end "
    "elseif string.find(m, 'Cleave', 1, true) then trtKe = true trtKm = t trtKn = t + 0.7 "
    "elseif string.find(m, ' hits you', 1, true) or string.find(m, ' crits you', 1, true) then trtKsp = t end end) "
    "trtKF:SetScript('OnUpdate', function() local t = GetTime() "
    "if trtKq then local q = trtKq "
    "if q.ph == 0 then TargetUnit('player') q.ph = 1 q.t = t "
    "elseif q.ph == 1 and t - q.t >= 0.15 then if not (q.v > 1500 and UnitHealth('player') <= 0) then SendChatMessage('.modify hp ' .. q.v, 'SAY') end q.ph = 2 q.t = t "
    "elseif q.ph == 2 and t - q.t >= 0.15 then TargetByName('" + BOSS + "', true) trtKq = nil end return end "
    "if not trtKA then return end "
    "if trtKn and t >= trtKn then trtKn = nil if UnitHealth('player') > 0 and not trtKlow and t - trtKc > 4.7 then trtkq(1500) trtKlow = true trtKl = t trtKs = trtKs + 1 end end "
    "if trtKlow and trtKl and not trtKfb and t - trtKl >= 1.6 and UnitHealth('player') > 0 then trtkq(500000) trtKlow = false trtKl = nil return end "
    "if not trtKe and not trtKfb and t - trtK0 > 4 and t - trtKc > 4.7 then trtKfb = true trtKlow = true trtkq(1500) end end) end "
    "return 'kz kill armed'")

# The Lua helpers. The record: the boss's texts (the time, the key, the chat event: a yell, a say and an emote are counted apart), the `.gps` parse, the replies of `.npc info` and
# `.npc aiinfo` by their first field, the "X dies." lines by name, the player's auto-attack state, and the pulls' clocks: PLAYER_REGEN_DISABLED (the boss's attack start puts One
# in combat in the same server call) sets trtClk[trtArmN] on its first fire after a step arms it. The mana sampler (OnUpdate) logs UnitMana('player') once a second from a+8.
LUA_KZ = (
    "trtDie = {} trtYl = {} trtClk = {} trtArmN = nil trtGX = nil trtGY = nil trtGZ = nil trtNi = nil trtAi = nil trtSwing = nil trtK = nil trtD = nil trtRsp = nil trtRz = nil "
    "trtH0 = nil trtR = nil trtRl = {} trtRs = 0 trtKd0 = 0 trtMs = {} trtMnx = nil trtHP0 = nil trtMP0 = nil trtFb = false trtGz = nil "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'PLAYER_REGEN_DISABLED' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'PLAYER_REGEN_DISABLED' then if trtArmN and not trtClk[trtArmN] then trtClk[trtArmN] = GetTime() trtArmN = nil end else "
    "local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(m, '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 end "
    "else local lm = string.lower(m) local k = nil "
    "if string.find(lm, 'sting of defeat', 1, true) then k = 'int' "
    "elseif string.find(lm, 'legion will conquer all', 1, true) or string.find(lm, 'all mortals will perish', 1, true) or string.find(lm, 'for the legion', 1, true) then k = 'agg' "
    "elseif string.find(lm, 'all life must be eradicated', 1, true) or string.find(lm, 'flesh from your bones', 1, true) or string.find(lm, 'kazzak is supreme', 1, true) then k = 'sup' "
    "elseif string.find(lm, 'your own strength feeds me', 1, true) then k = 'kil' "
    "elseif string.find(lm, 'will never', 1, true) then k = 'dth' "
    "elseif string.find(lm, 'goes into a frenzy', 1, true) then k = 'frz' "
    "elseif string.find(lm, 'reuse me', 1, true) then k = 'reu' end "
    "if k then table.insert(trtYl, { GetTime(), k, event }) end end end end) "
    "trtW:SetScript('OnUpdate', function() if trtMnx and trtClk.a then local d = GetTime() - trtClk.a "
    "if d >= trtMnx and d <= 41 then table.insert(trtMs, { d, UnitMana('player') }) trtMnx = trtMnx + 1 end end end) end "
    "trtDie = {} trtYl = {} return 'kz watch' end "
    # the texts of key k heard between lo and hi seconds after the clock `base` (nil base: the line says so, never a silent zero), a yell, a say and an emote apart
    "function trty(tag, k, base, lo, hi) if not base then return 'kz ' .. tag .. ' ' .. k .. ' noclock end' end local y = 0 local s = 0 local e = 0 "
    "for i = 1, table.getn(trtYl) do local r = trtYl[i] if r[2] == k then local d = r[1] - base if d >= lo and d <= hi then "
    "if r[3] == 'CHAT_MSG_MONSTER_YELL' then y = y + 1 elseif r[3] == 'CHAT_MSG_MONSTER_SAY' then s = s + 1 else e = e + 1 end end end end "
    "return 'kz ' .. tag .. ' ' .. k .. ' y=' .. y .. ' s=' .. s .. ' e=' .. e .. ' end' end "
    # the selected unit as the lead sees it: the name, alive, in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'kz unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'kz unit=dead' end return 'kz unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the same, and whether the living boss is within 28 yd (CheckInteractDistance 4): a unit beyond the client's update range keeps its last place, and its death is never shown
    "function trtnear(n) local u = trtunit(n) if string.find(u, 'unit=ok', 1, true) then u = u .. (CheckInteractDistance('target', 4) and ' near=yes' or ' near=no') end return u end "
    # the swing: started once, never toggled off
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    # one tick that puts the lead back on the boss after a read on himself: the boss picked by name and in reach (the face and the swing follow)
    "function trtback() if UnitName('target') ~= '" + BOSS + "' or UnitHealth('target') <= 0 then TargetByName('" + BOSS + "', true) return false end "
    "if CheckInteractDistance('target', 3) then return true end return false end "
    # the boss's health in per cent of its maximum, read only while the boss is the selection (the fields may come as raw values or as per cent: the ratio is the same)
    "function trtbr() if UnitExists('target') and UnitName('target') == '" + BOSS + "' and UnitHealth('target') > 0 and (UnitHealthMax('target') or 0) > 0 then "
    "return 100 * UnitHealth('target') / UnitHealthMax('target') end return nil end "
    # K1: one sample of the boss's health; every rise of 5 points or more between two samples (0.1 s apart) is kept with its time (trtRl): a Twisted Reflection
    # heal (21064, about 5 points) can come before the kill (w1/w2-20261121-145239: the first rise was one, 3-4 s before d), so the read looks at the rises of d-0.5..d+1.5
    "function trtk1t() local r = trtbr() if not r then return false end if trtR and r - trtR >= 5 then table.insert(trtRl, { r - trtR, GetTime() }) end trtR = r return true end "
    # K1: the read: a rise in d-0.5..d+1.5 of 12 to 22 points (70000 of 486610 is 14.4, a crit 21.6; a Reflection heal in the same sample makes about 19-27, so up to 27)
    # or 45 to 56 (the heal and one regeneration tick of a third in the same sample); a Reflection heal (about 5) or a regeneration tick (33) alone is no heal. Every rise is printed.
    "function trtk1() local f = function(x) if x then return string.format('%.1f', x) end return 'nil' end "
    "if not trtD or not trtH0 or trtRs < 5 then return 'kz k1 read=no h0=' .. f(trtH0) .. ' rs=' .. trtRs .. ' end' end "
    "local ok = 'no' local all = '' local rise = nil local dt = nil for i = 1, table.getn(trtRl) do local x = trtRl[i] local d = x[2] - trtD all = all .. f(x[1]) .. '@' .. f(d) .. ',' "
    "if d >= -0.5 and d <= 1.5 and ((x[1] >= 12 and x[1] <= 27) or (x[1] >= 45 and x[1] <= 56)) and ok == 'no' then ok = 'yes' rise = x[1] dt = d end end "
    "return 'kz k1 read=yes ok=' .. ok .. ' h0=' .. f(trtH0) .. ' rise=' .. f(rise) .. ' dt=' .. f(dt) .. ' all=' .. all .. ' last=' .. f(trtR) .. ' rs=' .. trtRs .. ' end' end "
    # F7 / F8: the mana samples of a+8..a+41: a fall of 600 or more over 3 s (the sample 2.9-3.4 s later) from a sample in a+10..a+28, and a sample of 100 or less in a+20..a+32
    "function trtmn() local fall = 0 local low = 'no' local n = table.getn(trtMs) for i = 1, n do local s = trtMs[i] "
    "if s[1] >= 10 and s[1] <= 28 then for j = i + 1, n do local t = trtMs[j] local g = t[1] - s[1] if g >= 2.9 and g <= 3.4 and s[2] - t[2] > fall then fall = s[2] - t[2] end end end "
    "if s[1] >= 20 and s[1] <= 32 and s[2] <= 100 then low = 'yes' end end "
    "return 'kz mn fall=' .. (fall >= 600 and 'yes' or 'no') .. ' low=' .. low .. ' smp=' .. (n >= 25 and 'yes' or 'no') .. ' n=' .. n .. ' drop=' .. fall .. ' end' end "
    "return 'kz helpers'")

GM_OFF = [say(".gm off", "One is a player again: the pull is a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(0.5)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.list auras`, `.unaura`, `.modify hp`, `.revive` and `.gps` take the server's selection, One")
CLEAR = lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"
FACE = A({"face": "target"}, "a player turns to the unit he has selected before he swings")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var` (a clock global; never reached while it is nil, then the maximum ends the hold)."""
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there; One selects himself first (`.gps` reads the selection); a plain wait, not a wait_for. The window ends on the mark `mk`."""
    return [SELF, w(0.5), say(".gps", GPS), w(2), mark(mk)]


def gps_read(tag, tx, ty, hi, what):
    """One's own place by `.gps` (self-pick first) and its distance from (tx, ty): `kz <tag> ok=yes` within `hi` yd."""
    return [SELF, w(0.3), lua("trtGX = nil trtGY = nil trtGZ = nil return 'kz %s armed'" % tag), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.3),
            lua("if not trtGX then return 'kz %s ok=no noread' end local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) "
                "if d <= %g then return 'kz %s ok=yes d=' .. string.format('%%.1f', d) end return 'kz %s ok=no d=' .. string.format('%%.1f', d)"
                % (tag, tx, ty, hi, tag, tag), "the distance of One's place from (%g, %g)" % (tx, ty)), w(1), mark(tag + "e")]


def aiinfo_read(what, tag="ai"):
    """`.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation, waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtAi = nil return 'kz ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, row_note, tag="ai"):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI, `bk:333-336`) or %s (the rows world: %s); neither, and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def npcinfo(tag, c):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtNi = nil return 'kz ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def auras_read(tag, what):
    """One's own auras by `.list auras` (self-pick first): marks `tag` .. `tag`e."""
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def face_swing(wait):
    """Face the boss first (the pick is made, the hold is on), wait for the turn, then start the swing: a swing before the turn is refused."""
    return [FACE, w(wait), lua("return 'kz swing ' .. trtswing()", "the swing starts once, after the turn, in reach")]


def back_on_boss(c="the lead is on the boss again, faced, and the swing starts in reach (a read on himself dropped both)"):
    return [until("return trtback()", every=0.5, mx=24, c=c)] + face_swing(0.5)


def aura_premise(tag):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on One answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged")


def unaura_all():
    out = [SELF, w(0.5)]
    for s_ in AURAS:
        out += [say(".unaura %d" % s_, "FALLBACK: the aura %d goes (One has it only by this card's fight)" % s_), w(0.3)]
    return out


def revive_whisper():
    """The client sends no SAY while its player is dead: `.gm on` and the revive go by a whisper to himself, and the other GM lines follow by SAY once he lives.
    One is a GM before he lives: the boss evades at the kill and walks back onto its path within its aggro range of the body, so a revived player is taken up and killed again."""
    return [SELF, w(1), lua("SendChatMessage('.gm on', 'WHISPER', nil, UnitName('player')) return 'kz gm sent'",
                            "FALLBACK, a GM act: One is a GM before he lives again (whispered to himself, the dead client sends no SAY), so the boss, back on its path a few yards off, cannot take him up again"), w(1),
            lua("SendChatMessage('.revive', 'WHISPER', nil, UnitName('player')) return 'kz revive sent'",
                "FALLBACK, a GM act: One is revived on the spot; whispered to himself, the dead client sends no SAY"),
            until("return not UnitIsDeadOrGhost('player')", every=0.5, mx=20, c="One lives again, at most 10 s"), w(1.5),
            say(".god on", "FALLBACK, a GM act: god mode on again"), w(0.5),
            say(".modify hp 500000", "FALLBACK, a GM act: the pool is 500000 again (it sets health and max)"), w(1),
            say(".repairitems", "FALLBACK, a GM act: the death's durability loss is repaired"), w(1)]


def evade_poll(secs, c):
    """The boss leaves combat (its evade: `Reset()` runs, B1): the pick shows no combat; at most `secs` seconds."""
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end if UnitAffectingCombat('target') then return false end return true" % (BOSS, BOSS),
                 every=0.5, mx=int(secs * 2), c=c)


def die_boss(stamp, why):
    """`.die` on the boss, sent only while the living boss is the selection; the Lua clock `stamp` is set at the send."""
    return lua("if UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') %s = GetTime() return 'kz die=sent' end return 'kz die=none'" % (BOSS, stamp), why)


def respawn_boss(stamp, why):
    """`.respawn` on the selected corpse of the boss (a selected dead creature respawns at the next tick, its saved respawn time cleared)."""
    return lua("if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') %s = GetTime() return 'kz rs=sent' end return 'kz rs=none'" % (BOSS, stamp), why)


def near_hop(mx=20, c="FALLBACK, setup: the living boss is picked by name and within 11 yd (CheckInteractDistance 2), so it is still within 28 yd at the read while it walks on; if it is not, One hops to its live spot again (`.go creature`, 4 s apart), at most 20 s"):
    """The living boss picked and within 11 yd (CheckInteractDistance 2), a margin for the walking boss before the 28 yd read (w2-20261121-145239: 28 yd at the hop,
    out of it 0.5 s later); else `.go creature` again. `.go creature` lands on the live object only when the server's
    map holds it, else on the spawn row's point: a lead left 124 yd from a walking boss sees neither its death nor its health (the rows rerun's Kill)."""
    return until("if UnitName('target') ~= '%s' or UnitHealth('target') <= 0 then TargetByName('%s', true) return false end "
                 "if not CheckInteractDistance('target', 2) then if not trtGz or GetTime() - trtGz > 4 then trtGz = GetTime() SendChatMessage('.go creature %d', 'SAY') end return false end return true"
                 % (BOSS, BOSS, BOSS_GUID), every=1, mx=mx, c=c)


def fresh_boss(stamp, mk, gtag, what):
    """A fresh boss at its spawn and One at the stand: the boss's evade after One's death, `.die` on it, `.respawn` on the corpse (mark `mk`), the hop to the stand
    and its read (`gtag`). After an evade the boss walks on along its path, past the camp of Dreadlord 3085 (entry 8716, 7 yd off the path near (-12162, -2490)):
    a pull there takes the demon up too (the rows rerun's Soul)."""
    a = [evade_poll(20, "B1: the boss left combat after One's death (the evade), at most 20 s")] + pick_unit(BOSS)
    a += [die_boss(stamp, "FALLBACK, a GM act: `.die` on the evaded boss (no combat, fresh state): its new life is put at the spawn, away from the demon camp"), w(2.5)]
    a += pick_unit(BOSS) + [mark(mk), respawn_boss(stamp, "FALLBACK, a GM act: `.respawn` on the selected corpse (a respawn at the spawn, the saved respawn cleared)"), w(3)]
    a += [say(STAND_GO, "FALLBACK, setup: the hop to the stand again (the floor is the server's, kz_floor.tsv)"), w(3)]
    a += gps_read(gtag, STAND_XY[0], STAND_XY[1], 3, "One's place, the stand's landing")
    c = [E("kz rs=sent", "lua", after=mk, within=2, mn=1, premise=True, quote="the `.respawn` went to the boss's corpse and to no other unit; otherwise cannot judge"),
         E("kz %s ok=yes" % gtag, "lua", after=gtag, before=gtag + "e", mn=1, premise=True, quote="the stand was reached: One stands within 3 yd of the point; otherwise %s cannot be judged" % what)]
    return a, c


def stamp_clock(key, mk):
    """The pull's clock is the client's own (PLAYER_REGEN_DISABLED); only if that event never came is it stamped here, late, and the line says so.
    The event fires a frame or more after the attack start reaches the client, while `wait_for` sees the packet at once, so the stamp waits up to 1 s
    for it (w1-20261121-142832: the stamp ran 35 ms after the attack start, before the event)."""
    return until("return trtClk.%s ~= nil" % key, every=0.1, mx=10,
                 c="the client's clock of the pull: PLAYER_REGEN_DISABLED fires a frame or more after the attack start, at most 1 s"), lua("trtArmN = nil if trtClk.%s then return 'kz %s client' end trtClk.%s = GetTime() return 'kz %s late'" % (key, key, key, key),
               "the clock is set by the client at the pull; only if the event never came is it stamped here, late, and the line says so")


GAP_MARKS = ["g30", "g75", "g100", "g140"]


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


def pull_acts(key, pm, mk, why, wait_s=26):
    """The pull as a player makes it: One is a player again, picks the boss, holds melee (the hold brings him into reach and keeps him facing); the boss attacks him once he is in its
    sight (a level 63 boss sees a level 60 from 23 yd). The clock of the step is armed first: the client sets it at PLAYER_REGEN_DISABLED, the server call of the attack start."""
    return ([lua("trtArmN = '%s' trtSwing = nil return 'kz %s armed'" % (key, key),
                 "armed: the pull's clock is set in the client when One's combat begins (PLAYER_REGEN_DISABLED), the server call of the boss's attack start")]
            + list(GM_OFF) + pick_unit(BOSS)
            + [A({"melee": True}, "One holds melee with the boss: the hold keeps him in reach and facing"), mark(pm),
               wait_for("wire", ATT, wait_s, after=pm, c="%s: the boss attacks One, at most %d s from the mark; its time is the mark %s" % (why, wait_s, mk)),
               mark(mk), *stamp_clock(key, mk)])


DEATH_POLL = ("if UnitName('target') ~= '%s' then TargetByName('%s', true) end if UnitHealth('player') <= 0 then trtD = GetTime() return true end return false" % (BOSS, BOSS))

SETUP_WHY = ("the fixed cost of the run: the hop to the boss's live spot (a world boss walks a 20-point path; no game_tele names the place), a respawn first if a saved respawn left it dead, the premises and the AI read; "
             "the boss is then killed and respawned in the Kill and Respawn steps, which are judged themselves, so the pulls start at its spawn on open ground")
TRASH = ("n/a", "the stand is 28 yd from the spawn on plain terrain (the nearest hostile unit, Dreadlord 3661, is 91 yd away); every pull and the Fight forbid any other attacker, so a pull would be named, not cleared")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-wboss-lord-kazzak loaded: the boss's script) and on a rows world (rows run: i3 / w1, the module not loaded). The world picks the mode; the card neither cleans nor switches it, "
    "and the AI read (`mark(\"ai\")`) records the boss's class as the world proof (W2). `depends` holds the module, the rows update of the rows package (R1, `kz-rows`, ids 5502501-5502599, update 20261118840000, and its delta 20261118920000) and the harness crate. "
    "Quote keys: W / A / F / K / B / S / G / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; R1 = the rows package. "
    "Setup is the shortest legal way to the subject: god mode, one hop to the boss's live spot (a respawn first if a saved respawn left it dead), the premises and the AI read; the Kill and the Respawn put the boss at its spawn, one hop puts One at the stand, and `.gm off` ends the GM part: the pulls and the fight are a player's. "
    "The client's yell texts and the \"dies\" line are benilla's and unverified until a first run records them, so every text is a tolerant substring read by a recorder on the chat events (a yell, a say and an emote are counted apart and a say is no yell); "
    "the `.npc info`, `.npc aiinfo` and `.list auras` lines are the core's strings (539, 582, 1504-1505, 467-468) and \"Mode GOD : [OFF]\" is `HandleGodCommand`'s literal. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not). "
    "Every window hangs on the boss's own attack line (`anchor_on`) or on a mark set inside its own step; the only `wait_for`s are the boss's `attack start by 12397 on player` of the pulls, which both modes produce (the default AI attacks too). "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

HEADER_CARD = [
    "Lead faction: Pali (Alliance, the Human Paladin lead): the boss is a demon (faction 90), hostile to both factions; nothing in the module reads the player's faction or race, so an Alliance lead and no Horde card. "
    "Pali leads, not " + ONE + ": " + ONE + " is a Human Warrior, and the Mark of Kazzak 21056 picks a threat-list player with mana only (`SELECT_FLAG_POWER_MANA`, `bk:261`): the first round read `kz mp ok=no mp0=100` (a Warrior's `UnitManaMax` is his rage), "
    "and `.modify mana` sets the unit's own power type, so `.modify mana 3000 3000` gave him 300 rage, not 3000 mana (F7, F8 and the Restore's mana pool could not be read). "
    "The card casts none of Pali's spells (no Seal, Blessing, aura or Divine Shield; the lab's Pali carries only passives, and a Paladin has no auto-cast); his lower health (about 2360 against 2700) changes nothing in the god-off steps, "
    "whose pools are set by `.modify hp` (800 in the Reset pull, 1500 in the Soul) below every melee blow of the boss (a plain hit 1818-1984 on the lab's One). "
    "Measures W2, A1-A5, F1, F3-F8, F10, K1, K5 and the fixed behaviour of module defects 1 and 2 (SHEET 5.1: Setup; Kill; Corpse; Respawn; Reset pull; Soul; Home; Fight; Reborn; Restore). ",
    "THE EVENT IN THE LAB: nothing starts or stops this event (G1): the boss is a spawned world boss (guid 156950, (-12226.8, -2433.57), map 0) that walks a 20-point path. The Setup does the shortest legal way: `.go creature 156950` lands One at its live spot when the server's map holds the live object, else at the spawn row's point "
    "(the first round's rows rerun: 124 yd from the walking boss, whose death the client never showed), so the Setup and the Kill hop again until the boss is within 28 yd (CheckInteractDistance 4). "
    "The Kill (`.die`) and the Respawn (`.respawn` on the selected corpse, `HandleRespawnCommand`) are judged steps and put the boss at its spawn, alive; `.die` saves the boss's respawn time (3 to 7 days, `creature_respawn`), "
    "and `.respawn` on its corpse clears it again. A boss left dead by an aborted run (saved respawn) is respawned by the Setup. "
    "NOT WITH: no other card fights guid 156950 or stands within 100 yd of it (none exists); a second run of this card on the same world would meet this run's boss (both pick it by name). "
    "A world boss's saved respawn is the boss's own state, not a world clock: the card leaves none (the Restore ends with the boss alive). ",
    "WHAT THE RESTORE UNDOES: the boss (the Reborn step ends with it fighting One: the Restore makes One a GM, waits for its evade, and if it has not evaded in 15 s falls back to `.die` and `.respawn`, which leaves a C++ boss with the last fight's timers "
    "until its next evade while module defect 1 is open, item 1), the three auras the fight leaves on One (`.unaura` 21056, 21063, 8078), One's health pool (`.modify hp` to the value read in the Setup) and One's mana pool (`.modify mana` to the value read in the Setup). "
    "What stays: god mode (every card keeps it, the Restore sends no `.god off`) and One's place at the stand. Nothing else to undo: no event, no summon, no item, no quest, no database row, no module switch. ",
    "FALLBACKs: god mode, the hops, `.respawn` (a dead boss at the Setup), `.die` (the Kill, the Soul, the Home, the Reborn and the Restore's fallback), `.respawn` after them, `.damage 150000` on the boss in the Soul step (its health is not the subject: the Capture Soul heal is read against a lowered pool), "
    "`.god off`, `.modify hp`, `.modify mana`, `.revive`, `.repairitems` and the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`). "
    "The pulls, the swing and the fight are One's own, GM off; the melee hold keeps him in reach and facing; the swing starts once, only in reach (9.9 yd) and after the turn. One alone: he is the whole threat list, the Mark's mana target and the Reflection's target. "
    "Every read of his own auras selects him (`TargetUnit('player')`) and then the boss again. ",
    "THE SPOT: the stand is 28 yd from the spawn to the west-south-west, (-12246.6, -2453.37) with z from the server's floor (`kz_floor.tsv`). The SHEET names the north side; the ground there is a rock that rises 12 m in 28 yd (the server's floor under (-12226.8, -2405.57) is 14.4, the spawn's 1.8), so the stand is on plain terrain where the floor is 1.9. The nearest hostile unit, Dreadlord 3661 at (-12180.7, -2516.42), is 91 yd from it, and Dreadlord 3085, 2746 and 2989 are 98 yd or more; path point 20 (the end of the loop, where the boss waits 90 s) is 18 yd from it but the boss reaches it only at the end of a full round. "
    "After a respawn or an evade the boss walks on toward point 2 at once (away from the stand, 49 yd), so each pull comes within about 10 s of the respawn; the Soul and the Home steps put a fresh boss at the spawn before their pulls, so no pull starts near the demon camp. The stand is one literal `.go xyz`, so the hop is checked against the floor; the card reads One's place after each hop. ",
    "TIMES: every window of the Fight is counted from the boss's own attack line `a` (the first update with a victim is that moment), each C++ time T in a+T-1 .. a+T+1.5: Cleave 3 s, Thunderclap 4-8 s, Void Bolt 10 s, the Mark 10 s, the Reflection 12 s, the volley 8-12 s, the enrage 180 s; "
    "the first cast of each is read on its own window, the total over a+T..a+179 on a count, and the C++'s gaps on the wire: from each of four marks (a+30, a+75, a+100, a+140) the first line past the mark is an anchor, and the next line must not come before the timer's lower edge "
    "and must come by its upper edge (+1.5 s for the rows tick), an edge the C++ itself leaves open not judged (the volley's upper edge: a try lost in a Void Bolt bar or a Thunderclap's global cooldown; Cleave's lower edge: a Cleave held through a bar lands at its end). "
    "The edges hold the module's own timeline: while Void Bolt's 4 s bar runs, Cleave, Thunderclap, the Mark and the Reflection wait for its end (up to 4 s late) and the volley is lost. "
    "The Lua reads (the yells, the auras, the mana) are timed from a Lua clock set by the client at the pull itself (PLAYER_REGEN_DISABLED, armed by the step), never after a `wait_for` (about 3 s late); the line `kz a late` / `kz p1 late` is forbidden. "
    "The Soul's clock is the poll that sees One's death (mark d, a client tick after the kill); the Capture Soul window opens at the poll's start and ends at d+1.5, the yell window is d-0.5..d+2.5, and the heal is the first rise of the boss's health in the 0.1 s samples of the poll and of 1.6 s after it, in d-0.5..d+1.5. ",
    "THE SOUL: the boss is brought to about 69 per cent by `.damage 150000` so the 70000 heal (14.4 per cent) shows; One's death is real (god mode off, a pool of 1500, a melee blow or a Cleave of the boss). "
    "The client sends `.modify hp 1500` 0.7 s after each melee blow of the boss, so the next blow kills him, and `.modify hp 500000` 1.6 s after a drop that met no blow; each send selects One first and picks the boss again a frame later (a GM line acts on the selection, and the death poll keeps the boss selected). "
    "1500 survives the instant spells (the volley 638-862, a crit about 1293; Thunderclap 67-69) and no plain blow (1818-1984; 2000 did, w1/w2-20261121-142832, and a spell made the kill), so only a melee blow or Cleave (an on-next-swing spell, outside the module's IsNonMeleeSpellCasted check) kills; Void Bolt's \"begins to cast\" puts the pool back to 500000 and no drop is sent within 4.7 s of it, "
    "so no kill falls while a cast would refuse Capture Soul; a kill by another spell is a premise failure, not a red K1. "
    "The evade after the kill regenerates a third of the pool every 2 s: a regeneration tick alone (33 points) is no heal, and a heal with a tick in the same sample (45 to 56) still is. ",
    "THE FIGHT: the lead keeps god mode and a pool of 500000 (refilled at a+60 and a+120), 3000 mana (`.modify mana 3000 3000` in the Home step, so the Mark drains him in about 12 s, F7, F8). The long waits hold melee. The timed abilities are read on the wire, each in a window from the C++ timers plus the rows tick tolerance (+1.5 s up, -1 s down); "
    "the enrage's supreme yell (A5) is read exactly once in a+179..a+181.5 as a yell and never in a+3..a+177 (the recorder and a chat forbid ending on a `.gps` probe); "
    "the enraged volleys (F3, D9) are three or more in S+3.9..S+9.9, S the first Void Bolt start after a+182 (the bar-free span after a bar: the 1 s cadence puts four or five tries there, a Thunderclap's cooldown takes at most two; three lines in 6 s need a gap under 3.9 s, which the old cadence never gives); "
    "the frenzy text (A6, module defect 2, fixed) is an emote \"goes into a frenzy\" in a+179..a+181.5 and no \"REUSE ME\" say. ",
    "THE REBORN (module defect 1, fixed): the Fight ends with the boss enraged and in combat; the Reborn kills it (`.die`) while One is still a player, so no evade runs `Reset()` before the death (`.gm on` would drop One from the threat list and the boss would evade), "
    "then makes One a GM, respawns the boss (`.respawn`), pulls it again and forbids a volley in b..b+7, b the new life's attack line on the wire: the fixed module runs `Reset()` at a respawn, so the new life is fresh "
    "(first volley at 8-12 s); the old one keeps the enrage and a spent volley timer and fires the volley on its first update. On a rows world the clause reads the default AI (no volley) and is green; with R1 the EventAI resets its events at a respawn. ",
    "KNOWN FAILS: (1) none on either mode: R1 (the rows package `kz-rows`, ids 5502501-5502599, update 20261118840000) gives a rows world the boss's abilities, yells and Capture Soul, so `expect_fail` is empty; "
    "the Setup, Kill, Corpse, Home, Reborn and Restore are green on rows (the default AI attacks, the spawn row is the same). "
    "(2) Module defects 1 and 2 (SHEET 8.2, DECISIONS 3 and 4) are fixed in the module on the line and the rows copy the fix: a C++ world built before that fix fails the Reborn step (defect 1) and the frenzy clauses of the Fight (defect 2), with no `expect_fail` for it; "
    "(3) D6 (which creature victims count: a pet or guardian a creature owns) is open with a core request to be filed with the rows, not accepted; One alone has no pet, so the card cannot show it. "
    "(4) D9's timer proof (the first enraged volley) is judged on the C++'s window, never widened for a rows form. Where a step falls to cannot judge by a failed premise no `expect_fail` is needed. ",
    "SHEET POINTS NOT FOLLOWED: (1) the stand is a literal `.go xyz` with a floor row to the west-south-west of the spawn, not a Lua-built point to the north (a rock rises there); (2) a Corpse step apart from the Kill (the respawn delay K5 is read two seconds after the death, so the green kill is not hidden); "
    "(3) the Soul and the Home steps start with a fresh boss (`.die`, `.respawn`, the stand; the Home adds the mana pool): after an evade the boss walks on along its path past the camp of Dreadlord 3085 (entry 8716, 7 yd off the path near (-12162, -2490)), "
    "and a pull there takes the demon up too (the first round's rows rerun: `attack start by 8716 on player` in the Soul); "
    "(4) the Reborn step (the fixed behaviour of defect 1); (5) the pulls are the melee hold on the live boss, not a scripted walk to the spawn; (6) the gap checks of F1, F4-F7 and F10 are read on four sampled gaps each, an edge the module's own timeline leaves open (the volley's upper, Cleave's lower) not judged, "
    "and F4's \"no pair under 5 s\" is not judged (a Cleave held through a Void Bolt bar can land 1.8 s before the next); F3's \"4 or more in a+180..a+196\" and its pair 0.8..1.6 s are three or more in the bar-free span after a Void Bolt start (a count over a+180..a+196 falls to three when two bars and a Thunderclap take the tries); (7) the Restore sends no `.god off` (god mode stays, as in every card); "
    "(8) the A2 yells of both pulls are read in the Soul step (both pulls on both modes); (9) A6 is judged, not recorded (DECISIONS 3, item 2 fixed); (10) `trash` is `n/a`, the camp demons are 90 yd or more from the stand. ",
    "Not played (SHEET section 3): W1 (a log read for the lab), W3, F2, F9, F11, F12, F14, F15, K2-K4, K6, B2, B3 and the E rows of S and G (reading only, unforced, no pet or mana-less party member, or unreachable by design). About 10 min.",
]


def card_kazzak():
    # ---- Setup: god mode, the hop to the live boss (a respawn first if a saved respawn left it dead), the premises, the AI read
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_KZ, "the card's Lua helpers: the record of the boss's texts, the `.gps` parse, the replies of `.npc info` and `.npc aiinfo`, the \"dies\" lines, the swing, the pull clocks, the heal and mana reads"),
            lua("trtHP0 = UnitHealthMax('player') trtMP0 = UnitManaMax('player') return trtwatch() .. ' hp0=' .. trtHP0 .. ' mp0=' .. trtMP0",
                "the record is armed; One's own health and mana pools are kept for the Restore"),
            SELF, w(0.5),
            say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp)"), w(1),
            say(".go creature %d" % BOSS_GUID, "FALLBACK, setup: the hop to the boss's live spot (a world boss walks a 20-point path; no game_tele names the place)"), w(8),
            until("if trtRz and GetTime() - trtRz > 3 then trtRz = nil SendChatMessage('.go creature %d', 'SAY') return false end "
                  "if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end "
                  "if UnitHealth('target') <= 0 then if not trtRz then trtRz = GetTime() SendChatMessage('.respawn', 'SAY') end return false end "
                  "if not CheckInteractDistance('target', 2) then if not trtGz or GetTime() - trtGz > 4 then trtGz = GetTime() SendChatMessage('.go creature %d', 'SAY') end return false end return true"
                  % (BOSS_GUID, BOSS, BOSS, BOSS_GUID),
                  every=1, mx=30, c="FALLBACK, setup: the boss is picked by name (a frame late, re-read); a corpse of an aborted run is respawned (`.respawn` on the selected corpse, its saved respawn cleared) and One hops to it again; "
                                    "a boss beyond 28 yd (`.go creature` lands on the spawn row's point when the server's map does not hold the live object) is hopped to again, 4 s apart; at most 30 s"),
            w(0.5)]
    acts += lread("v0", "return trtnear('%s')" % BOSS, "the boss: alive and out of combat at its live spot, within 28 yd")
    acts += npcinfo("ni0", "FALLBACK, a GM read: the boss's entry and faction")
    acts += aiinfo_read("Lord Kazzak")
    acts += lread("mp", "return 'kz mp ok=' .. ((trtMP0 or 0) >= 500 and UnitPowerType('player') == 0 and 'yes' or 'no') .. ' mp0=' .. tostring(trtMP0) .. ' hp0=' .. tostring(trtHP0) .. ' cls=' .. tostring(UnitClass('player')) .. ' end'",
                  "One's own pools as the Setup kept them: a mana pool (power type 0, mana), for the Mark's target rule; the class recorded", wait=0.5)
    chk = [E("kz unit=ok idle", "lua", after="v0", before="v0e", mn=1, premise=True, quote="S1: the boss is alive and not in combat at its live spot (UnitAffectingCombat nil); otherwise cannot judge"),
           E("near=yes", "lua", after="v0", before="v0e", mn=1, premise=True, quote="One stands within 28 yd of the living boss (CheckInteractDistance 4): a boss beyond the client's update range keeps its last place in the client; otherwise cannot judge"),
           E("Entry: %d" % BOSS_ENTRY, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the selected unit is entry 12397 (`.npc info`)"),
           E("Faction: 90", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the boss is faction 90 (demon) (`.npc info`)"),
           E("kz mp ok=yes", "lua", after="mp", before="mpe", mn=1, premise=True, quote="One has a mana pool of 500 or more, his power type mana (the Mark of Kazzak takes mana players only, `SELECT_FLAG_POWER_MANA`, `bk:261`; a Warrior's `UnitManaMax` is his rage); otherwise F7 and F8 cannot be judged")]
    chk += aiinfo_checks(CLS_BOSS, "Lord Kazzak", "no script is loaded: the default or EventAI class")
    chk += [FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, the hop to the boss's live spot, the boss alive and out of combat, its entry and faction, the AI class recorded", acts, chk, control=True, timeout=150)

    # ---- Kill: the boss dies once (K5); the death yell is read in the Respawn step so this step stays green on a rows world
    a = [lua("trtKd0 = trtDie['%s'] or 0 trtK = nil return 'kz kill armed'" % BOSS, "armed: the dies-lines already heard are not this kill's")]
    a += [near_hop(), w(0.5)] + lread("kv", "return trtnear('%s')" % BOSS, "the boss is the selection, alive, within 28 yd", wait=0.5)
    a += [mark("k"), die_boss("trtK", "FALLBACK, the kill (486610 hp): `.die` on the boss (JustDied runs as at a player's kill), sent only while the living boss is the selection"), w(2.5)]
    a += lread("dk", "return 'kz dk dies=' .. ((trtDie['%s'] or 0) - (trtKd0 or 0)) .. ' end'" % BOSS, "the dies-lines of the boss since the kill was armed", wait=0.5)
    c = [E("kz unit=ok", "lua", after="kv", before="kve", mn=1, premise=True, quote="the selection is the living Lord Kazzak before the `.die`; otherwise cannot judge"),
         E("near=yes", "lua", after="kv", before="kve", mn=1, premise=True,
           quote="One stands within 28 yd of the living boss at the `.die` (CheckInteractDistance 4): the client prints no \"dies.\" line for a unit beyond its update range; otherwise K5 cannot be judged"),
         E("kz die=sent", "lua", after="k", within=4, mn=1, premise=True, quote="the `.die` went to the living boss and to no other unit; otherwise cannot judge"),
         E("kz dk dies=1 end", "lua", after="dk", before="dke", mn=1, quote="K5: exactly one \"Lord Kazzak dies.\" line in k..k+4 (count the \"dies\" lines, not \"You have slain\"; benilla, unverified)")]
    kill = Step("Kill", "Kill: the boss dies once (K5)", a, c, timeout=70)

    # ---- Corpse: the respawn delay (K5), kept apart so the green kill is not hidden in an expected red
    a = [hold_until("trtK", 2, c="k+2")]
    a += pick_unit(BOSS) + npcinfo("n1", "FALLBACK, a GM read: the corpse's respawn line at about k+2 (`SpawnTime: Full:<delay> Remain:<left>`)")
    c = [E("npcFlags: ", "chat", after="n1", before="n1e", mn=1, premise=True, quote="the `.npc info` reply on the corpse came; otherwise its respawn line cannot be judged"),
         E("Entry: %d" % BOSS_ENTRY, "chat", after="n1", before="n1e", mn=1, premise=True, quote="the selection is the boss's corpse (entry 12397); otherwise the respawn delay is another unit's"),
         E("Full:3d", "chat", any_=["Full:4d", "Full:5d", "Full:6d", "Full:7d"], after="n1", before="n1e", mn=1,
           quote="K5: the corpse's respawn delay is 3 to 7 days (the spawn row's 259200-604800 s, no DRRS and no spread flag, K6; the reply is `SpawnTime: Full:<delay> Remain:<left>`, the delay's days 3d to 7d; the form is recorded on the first run, 7.3)")]
    corpse = Step("Corpse", "Corpse: the corpse carries a respawn delay of 3 to 7 days (K5)", a, c, timeout=60)

    # ---- Respawn: the corpse is respawned (the saved respawn cleared), the intro yell (A1), the death yell of the Kill (A4), the stand
    a = pick_unit(BOSS)
    a += [mark("rm"), respawn_boss("trtRsp", "FALLBACK, a GM act: `.respawn` on the selected corpse (the creature respawns at the next tick at its spawn, its saved respawn time cleared)"), w(4)]
    a += lread("y0", "return trty('y0', 'int', trtRsp, -0.5, 3.5)", "A1: the intro yell heard in r-0.5..r+3.5 (as a yell), r the `.respawn`", wait=0.5)
    a += lread("y4", "return trty('y4', 'dth', trtK, -0.5, 2)", "A4: the death yell heard in k-0.5..k+2 (as a yell), k the `.die` of the Kill step", wait=0.5)
    a += [say(STAND_GO, "FALLBACK, setup: the hop to the stand, 28 yd from the spawn (the floor is the server's, kz_floor.tsv): a respawned boss stands at its spawn, not where it died"), w(3)]
    a += gps_read("p0", STAND_XY[0], STAND_XY[1], 3, "One's place, the stand's landing")
    a += pick_unit(BOSS) + lread("rv", "return trtunit('%s')" % BOSS, "the respawned boss, picked from the stand (TargetByName takes the nearest): alive and out of combat", wait=0.5) + [CLEAR]
    c = [E("kz rs=sent", "lua", after="rm", within=3, mn=1, premise=True, quote="the `.respawn` went to the boss's corpse and to no other unit; otherwise cannot judge"),
         E("kz unit=ok idle", "lua", after="rv", before="rve", mn=1, premise=True, quote="the respawned boss is alive and out of combat; otherwise cannot judge"),
         E("kz p0 ok=yes", "lua", after="p0", before="p0e", mn=1, premise=True, quote="the stand was reached: One stands within 3 yd of the point; otherwise the pulls cannot be judged"),
         E("kz y0 int y=1 s=0 e=0 end", "lua", after="y0", before="y0e", mn=1,
           quote="A1: the intro yell \"I remember well the sting of defeat ...\" (`bk:140-143`, `Cr:915-945`; a CHAT_MSG_MONSTER_YELL, a say or an emote is no yell; benilla, unverified) exactly once in r-0.5..r+3.5"),
         E("kz y4 dth y=1 s=0 e=0 end", "lua", after="y4", before="y4e", mn=1,
           quote="A4: the death yell \"The Legion... will never... fall.\" (`bk:208-211`; benilla, unverified) exactly once, as a yell, in k-0.5..k+2")]
    respawn = Step("Respawn", "Respawn: the boss respawns at its spawn and yells (A1) and its death yell of the Kill is heard (A4)", a, c, timeout=70)

    # ---- Reset pull: the first aggro (A2 is read in the Soul step), One dies to the boss, the boss evades, no other attacker
    a = pull_acts("p1", "pm1", "p", "Pull: the boss attacks One once he is in its sight")
    a += [SELF, w(0.5), mark("gd1"), say(".god off", "FALLBACK, a GM act: god mode off, because One's death is this step's subject (the boss must evade from a kill)"), w(1),
          say(".modify hp 800", "FALLBACK, a GM act: One's pool is 800: the boss's next blow kills him"), mark("dp1"),
          until(DEATH_POLL, every=0.2, mx=100, mk="d1", c="One's death is a Lua poll of UnitHealth('player') <= 0, every 0.2 s, at most 20 s (UnitHealth, never UnitIsDead)"), w(1.5)]
    a += lread("dd1", "if UnitHealth('player') <= 0 then return 'kz dd1 dead=yes' end return 'kz dd1 dead=no'", "One is dead at about d+2 (the premise of the evade)", wait=0.5)
    a += [A({"melee": False}, "the melee hold ends")] + revive_whisper()
    a += lread("al1", "return 'kz al1 alive=' .. (UnitHealth('player') > 100000 and 'yes' or 'no') .. ' end'", "One is alive with a pool above 100000 again", wait=0.5)
    a += [evade_poll(15, "B1: the boss left combat after One's death (the evade): the pick shows no combat, at most 15 s")]
    a += lread("ev1", "return trtunit('%s')" % BOSS, "the boss is alive and out of combat after the evade", wait=0.5)
    a += gps_probe("gpe1")
    c = [E(ATT, "wire", after="pm1", within=28, mn=1, quote="A2 (first pull): the boss attacks One (wire `attack start by 12397 on player`); both worlds, the default AI attacks too"),
         F("kz p1 late", "lua", after="p", within=15, quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late by the wait's polling is a late clock and the reads cannot be trusted"),
         E("Mode GOD : [OFF]", "chat", after="gd1", within=6, mn=1, premise=True, quote="One's god mode is off (`.god off`, its reply); otherwise a kill of One cannot be judged"),
         E("kz dd1 dead=yes", "lua", after="dd1", before="dd1e", mn=1, premise=True, quote="One died to the boss's blow (800 hp, god mode off); otherwise the evade cannot be judged"),
         E("kz al1 alive=yes", "lua", after="al1", before="al1e", mn=1, premise=True, quote="One is alive again with his pool; otherwise the Soul cannot be judged"),
         E("kz unit=ok idle", "lua", after="ev1", before="ev1e", mn=1,
           quote="B1: the boss leaves combat after One's death (the evade; `Reset()` runs, every timer fresh, `Mode_Enrage` false, `first_aggro` true: `SAI:88-106`, `bk:127-138`); both worlds"),
         F("attack start by", "wire", after="pm1", before="gpe1", without=NOT_ATT,
           quote="Pull: no creature but the boss attacks One from the pull to the end of the `.gps` probe (the camp demons are 90 yd or more from the stand; a joiner is named by this clause)"),
         F("-> player", "wire", after="pm1", before="gpe1", without=NOT_TGT,
           quote="Pull: no creature but the boss takes aim at One from the pull to the end of the `.gps` probe (a summon's attack shows as `target <entry> -> player`)")]
    reset = Step("Reset pull", "Reset pull: the boss attacks One, kills him and evades; no other creature joins", a, c, timeout=130)

    # ---- Soul: a fresh boss at the spawn, the second aggro (A2), the boss at 69 per cent kills One by a melee blow: Capture Soul (K1) and the kill yell (A3)
    a, c0 = fresh_boss("trtSd", "sm", "p2s", "the Soul's pull")
    a += pull_acts("p2", "pm2", "p2", "Pull: the boss attacks One once he is in its sight (the second aggro)")
    a += [hold_until("trtClk.p2", 0.5, c="p2+0.5")] + pick_unit(BOSS)
    a += [say(".damage 150000", "FALLBACK, a GM act: 150000 off the boss's 486610 (to about 69 per cent), so a 70000 heal does not stop at full health"), w(1)]
    a += lread("h0", "trtH0 = trtbr() return 'kz h0 ok=' .. ((trtH0 and trtH0 >= 60 and trtH0 <= 75) and 'yes' or 'no') .. ' h0=' .. tostring(trtH0) .. ' end'",
               "h0: the boss's health in per cent of its maximum after the damage (60 to 75)", wait=0.5)
    a += [SELF, w(0.5), mark("gd"), say(".god off", "FALLBACK, a GM act: god mode off, because One's death is this step's subject (Capture Soul needs a killed player)"), w(1.5)]
    a += [lua(KILL_LUA, "FALLBACK, a GM act: One's pool is set to 1500 by the client, `.modify hp 1500` 0.7 s after each melee blow of the boss (the next comes 1.8 s after it, its base attack time), and back to 500000 1.6 s after a drop that met no blow; "
                        "each send selects One first and picks the boss again a frame after it (a GM line acts on the selection); a Void Bolt's \"begins to cast\" puts the pool back to 500000 and no drop is sent within 4.7 s of it. "
                        "1500 survives the boss's instant spells and no plain blow, so only a melee blow or Cleave (an on-next-swing spell, outside the module's IsNonMeleeSpellCasted check) kills One, and Capture Soul is not refused by a cast"),
          lua("TargetByName('%s', true) trtD = nil trtR = nil trtRl = {} trtRs = 0 return 'kz pick before the poll'" % BOSS,
              "the boss is picked again right after the pool line (the line reaches the server before the pick); the heal record starts empty"),
          mark("dp"),
          until("if not trtKq and UnitName('target') ~= '%s' then TargetByName('%s', true) end trtk1t() if UnitHealth('player') <= 0 then trtD = GetTime() return true end return false" % (BOSS, BOSS),
                every=0.1, mx=200, mk="d",
                c="One's death is a Lua poll of UnitHealth('player') <= 0, every 0.1 s, at most 20 s; its time is d (UnitHealth, never UnitIsDead); every tick samples the boss's health; the pick waits while a pool line is queued"),
          until("if not trtD then return true end if not trtKq and UnitName('target') ~= '%s' then TargetByName('%s', true) end if trtk1t() then trtRs = trtRs + 1 end "
                "return GetTime() - trtD >= 1.6" % (BOSS, BOSS), every=0.1, mx=25,
                c="K1: the boss's health sampled every 0.1 s until d+1.6 (the heal comes at the kill; the evade's regeneration of a third every 2 s is told apart by its size)")]
    a += lread("k1", "return trtk1()", "K1: the first rise of the boss's health since the poll began, its size in points and its time against d", wait=0.5)
    a += [hold_until("trtD", 2.5, c="d+2.5")] + lread("k2", "return trty('k2', 'kil', trtD, -0.5, 2.5)", "A3: the kill yell heard in d-0.5..d+2.5 (as a yell)", wait=0.5)
    a += lread("y1", "return trty('y1', 'agg', trtClk.p1, -0.5, 2)", "A2: the aggro yells of the Reset pull, heard in p1-0.5..p1+2 on the client's clock (as yells)", wait=0.5)
    a += lread("y2", "return trty('y2', 'agg', trtClk.p2, -0.5, 2)", "A2: the aggro yells of this pull, heard in p2-0.5..p2+2 on the client's clock (as yells)", wait=0.5)
    a += lread("kk", "trtKA = false local ok = trtKm and trtD and trtKm >= trtD - 1.5 and (not trtKsp or trtKm >= trtKsp) "
               "return 'kz kk melee=' .. (ok and 'yes' or 'no') .. ' sets=' .. trtKs .. ' fb=' .. tostring(trtKfb) .. ' end'",
               "the killing blow: the last damage line of the boss before One's death was a melee hit or Cleave (an instant spell hit after it would make the kill a spell's); the client's pool sends stop", wait=0.5)
    a += lread("dd", "if UnitHealth('player') <= 0 then return 'kz dd dead=yes' end return 'kz dd dead=no'", "One is still dead at about d+5 (the premise of the kill clauses)", wait=0.5)
    a += revive_whisper()
    a += lread("al", "return 'kz al alive=' .. (UnitHealth('player') > 100000 and 'yes' or 'no') .. ' end'", "One is alive with a pool above 100000 again", wait=0.5)
    c = c0 + [E(ATT, "wire", after="pm2", within=28, mn=1, premise=True, quote="A2 (second pull): the boss attacks One (wire `attack start by 12397 on player`); otherwise the Soul cannot be judged"),
         F("kz p2 late", "lua", after="p2", within=15, quote="the clock of the Soul's reads is the client's own combat start at the pull; a stamp made late by the wait's polling is a late clock"),
         E("kz h0 ok=yes", "lua", after="h0", before="h0e", mn=1, premise=True, quote="h0: the boss stands at 60 to 75 per cent after the 150000 damage (486610 hp: about 69); otherwise the heal cannot be measured"),
         E("Mode GOD : [OFF]", "chat", after="gd", within=6, mn=1, premise=True, quote="One's god mode is off (`.god off`, its reply); otherwise a kill of One cannot be judged"),
         E("kz kk melee=yes", "lua", after="kk", before="kke", mn=1, premise=True,
           quote="One died to a melee blow or a Cleave of the boss (the last damage line before his death is a melee hit or Cleave, not the volley, Thunderclap or Void Bolt; 1500 hp survives the instant spells and a drop that meets no blow is put back after 1.6 s, and no drop is sent within 4.7 s of a Void Bolt's start, so no cast refuses Capture Soul); otherwise K1 and A3 cannot be judged"),
         E("kz dd dead=yes", "lua", after="dd", before="dde", mn=1, premise=True, quote="One died to the boss's blow (1500 hp, god mode off); otherwise K1 and A3 cannot be judged"),
         E("spell 21054 by %d" % BOSS_ENTRY, "wire", after="dp", before="d+1.5", mn=1,
           quote="K1: Capture Soul 21054 on One's death (`bk:171-185`, `bk:203`; wire `spell 21054 by 12397`; the poll's mark d is a client tick after the kill, so the window opens at the poll's start, where no Capture Soul has come before). R1 5502540 on a rows world"),
         E("kz k1 read=yes", "lua", after="k1", before="k1e", mn=1, premise=True,
           quote="the boss was the selection for at least five samples after One's death and h0 was read; otherwise the heal's size cannot be judged"),
         E("kz k1 read=yes ok=yes ", "lua", after="k1", before="k1e", mn=1,
           quote="K1: the boss's health rose by 12 to 27 points in d-0.5..d+1.5 (70000 of 486610 is 14.4, a crit 21.6, a Twisted Reflection heal of about 5 in the same 0.1 s sample up to 27; 21054 is an instant self heal), or by 45 to 56 when the evade's regeneration tick (a third) lands in the same sample; a Reflection heal (about 5, the aura 21063 on One: w1/w2-20261121-145239 rose so 3-4 s before the kill) or a regeneration tick (33) alone is no heal"),
         E("kz k2 kil y=1 s=0 e=0 end", "lua", after="k2", before="k2e", mn=1,
           quote="A3: the kill yell \"Your own strength feeds me!\" (`bk:203-205`, even when the cast fails; a CHAT_MSG_MONSTER_YELL; benilla, unverified) exactly once in d-0.5..d+2.5"),
         E("kz y1 agg y=1 s=0 e=0 end", "lua", after="y1", before="y1e", mn=1,
           quote="A2: exactly one of \"The Legion will conquer all!\", \"All mortals will perish!\", \"For the Legion! For Kil'Jaeden!\" (`bk:145-165`; yells; benilla, unverified) in p1-0.5..p1+2 of the Reset pull"),
         E("kz y2 agg y=1 s=0 e=0 end", "lua", after="y2", before="y2e", mn=1,
           quote="A2: exactly one aggro yell of the three in p2-0.5..p2+2 of this pull: the module yells at every `Aggro` (`bk:145-165`; `first_aggro` gates only the enrage timer), here a new life's first"),
         E("kz al alive=yes", "lua", after="al", before="ale", mn=1, premise=True, quote="One is alive again with his pool; otherwise the next steps cannot be judged"),
         F("attack start by", "wire", after="pm2", before="dd", without=NOT_ATT,
           quote="Pull: no creature but the boss attacks One from the pull to the death read (a joiner's blow could be the kill, and Capture Soul follows only the boss's own kill)"),
         F("-> player", "wire", after="pm2", before="dd", without=NOT_TGT,
           quote="Pull: no creature but the boss takes aim at One from the pull to the death read (a summon's attack shows as `target <entry> -> player`)")]
    soul = Step("Soul", "Soul: a fresh boss at the spawn, the second aggro yell, the boss at 69 per cent kills One by a melee blow, casts Capture Soul (70000 heal) and yells (A2, A3, K1)", a, c, timeout=190)

    # ---- Home: a fresh boss at the spawn for the long fight, One at the stand with 3000 mana
    a, c0 = fresh_boss("trtH", "hm", "p3", "the fight")
    a += [SELF, w(0.5), say(".modify mana 3000 3000", "FALLBACK, a GM act: 3000 mana (current and max), so the Mark of Kazzak drains One in about 12 s (F7, F8)"), w(1)]
    a += lread("mp3", "return 'kz mp3 ok=' .. ((UnitManaMax('player') == 3000 and UnitMana('player') >= 2900) and 'yes' or 'no') .. ' max=' .. UnitManaMax('player') .. ' end'", "One's mana is 3000", wait=0.5)
    a += pick_unit(BOSS) + lread("hu", "return trtunit('%s')" % BOSS, "the fresh boss: alive and out of combat", wait=0.5) + [CLEAR]
    c = c0 + [E("kz mp3 ok=yes", "lua", after="mp3", before="mp3e", mn=1, premise=True, quote="One has 3000 mana; otherwise F7 and F8 cannot be judged"),
         E("kz unit=ok idle", "lua", after="hu", before="hue", mn=1, quote="B1: the boss is alive and out of combat at the Fight's start (a respawn at its spawn, a fresh life)")]
    home = Step("Home", "Home: a fresh boss at the spawn, One at the stand with 3000 mana", a, c, timeout=120)

    # ---- Fight: the pull, the seven timers on the wire, the aura reads, the mana, the enrage and its yell (A5, A6), the enraged volleys (F3)
    a = [lua("trtArmN = 'a' trtSwing = nil trtMs = {} trtMnx = 8 return 'kz fight armed'",
             "armed: the fight's clock is set in the client when One's combat begins (PLAYER_REGEN_DISABLED), the server call of the boss's attack start; the mana sampler starts with it")]
    a += list(GM_OFF) + pick_unit(BOSS)
    a += [A({"melee": True}, "One holds melee with the boss: the hold keeps him in reach and facing, the swing is his own"), mark("fm"),
          until("return trtback()", every=0.5, mx=60, c="the boss is picked and within 9.9 yd (never from beyond reach), at most 30 s")]
    a += face_swing(1)
    a += [wait_for("wire", ATT, 20, after="fm", c="Pull: the boss attacks One (both worlds), at most 20 s from the mark; its time is a"), mark("a"), *stamp_clock("a", "a")]
    a += back_on_boss()
    a += [hold_until("trtClk.a", 16.5, c="a+16.5")] + auras_read("a17", "One's own auras at about a+17: the Mark 21056 (first cast a+9..a+15.5) and the Reflection 21063 (first cast a+11..a+15.5)") + back_on_boss()
    a += [hold_until("trtClk.a", 30, c="a+30"), mark("g30")]
    a += [hold_until("trtClk.a", 42, c="a+42")] + lread("mn", "return trtmn()", "F7 / F8: the mana samples of a+8..a+41: a fall of 600 or more over 3 s, a sample of 100 or less in a+20..a+32", wait=0.5) + back_on_boss()
    a += [hold_until("trtClk.a", 60, c="a+60"), SELF, w(0.5), say(".modify hp 500000", "FALLBACK, a GM act: the pool is refilled (about 2000 a second against 500000)"), w(1)] + back_on_boss()
    a += [hold_until("trtClk.a", 75, c="a+75"), mark("g75"), hold_until("trtClk.a", 100, c="a+100"), mark("g100")]
    a += [hold_until("trtClk.a", 120, c="a+120"), SELF, w(0.5), say(".modify hp 500000", "FALLBACK, a GM act: the pool is refilled again"), w(1)] + back_on_boss()
    a += [hold_until("trtClk.a", 140, c="a+140"), mark("g140")]
    a += [hold_until("trtClk.a", 174, c="a+174")] + [mark("bq")] + gps_probe("bqe") + back_on_boss()
    a += lread("y5n", "return trty('y5n', 'sup', trtClk.a, 3, 177) .. ' ' .. trty('y5m', 'frz', trtClk.a, 3, 177)", "A5 (the negative): no supreme yell and no frenzy text in a+3..a+177", wait=0.5)
    a += [hold_until("trtClk.a", 182, c="a+182"), mark("f3m"), hold_until("trtClk.a", 183, c="a+183")]
    a += lread("y5", "return trty('y5', 'sup', trtClk.a, 179, 181.5)", "A5: the supreme yell heard in a+179..a+181.5 (as a yell)", wait=0.5)
    a += lread("y6", "return trty('y6', 'frz', trtClk.a, 179, 181.5) .. ' ' .. trty('y6r', 'reu', trtClk.a, 170, 190)",
               "A6 (module defect 2, fixed): the frenzy text heard in a+179..a+181.5 as an emote, and no \"REUSE ME\" in a+170..a+190", wait=0.5)
    a += [hold_until("trtClk.a", 207, c="a+207: the last window is over (the F3 window ends by a+204.6)"), A({"melee": False}, "the melee hold ends")]
    ABOSS = "by %d" % BOSS_ENTRY
    c = [E(ATT, "wire", after="fm", within=40, mn=1, premise=True, quote="Pull: the boss attacks One (wire `attack start by 12397 on player`); otherwise the fight cannot be judged"),
         F("kz a late", "lua", after="a", within=15, quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late by the wait's polling (about 3 s) is a late clock and the reads cannot be trusted"),
         F("attack start by", "wire", anchor=ATT, plus=0, within=205, without=NOT_ATT,
           quote="Pull: no creature but the boss attacks One in a..a+205 (the camp demons are 90 yd or more from the stand and Dreadlord 3085 is out of the boss's path at the pull; a joiner is named by this clause)"),
         F("-> player", "wire", anchor=ATT, plus=0, within=205, without=NOT_TGT,
           quote="Pull: no creature but the boss takes aim at One in a..a+205 (a summon's attack shows as `target <entry> -> player`)"),
         # F4 Cleave
         E("spell 16044 %s" % ABOSS, "wire", anchor=ATT, plus=3, within=3.5, mn=1,
           quote="F4: the first Cleave 16044 in a+3..a+6.5 (`bk:231-238`, 3000 ms from the first update with a victim; it lands on the next swing, up to 1.8 s on; wire `spell 16044 by 12397`)"),
         E("spell 16044 %s" % ABOSS, "wire", anchor=ATT, plus=3, within=176, mn=12, mx=26,
           quote="F4: 12 to 26 Cleaves in a+3..a+179 (3 s, then every 7 to 10 s after a cast that went; a Cleave on every swing would give about 95)")]
    c += gap_checks("spell 16044 %s" % ABOSS, None, 17, GAP_MARKS, "F4: Cleave",
                    "7 to 10 s after each cast, a cast due in a Void Bolt bar waits for its end (up to 4 s) and the blow lands on the next swing; the lower edge is not judged: "
                    "a Cleave held through a bar lands at its end and the next can follow 1.8 s later (the module's own timeline)")
    c += [E("spell 8078 %s" % ABOSS, "wire", anchor=ATT, plus=4, within=5.5, mn=1,
            quote="F5: the first Thunderclap 8078 in a+4..a+9.5 (`bk:240-247`, 4000-8000 ms; wire `spell 8078 by 12397`)"),
          E("spell 8078 %s" % ABOSS, "wire", anchor=ATT, plus=4, within=175, mn=12, quote="F5: twelve or more Thunderclaps in a+4..a+179 (4-8 s, then 7.5-12 s)")]
    c += gap_checks("spell 8078 %s" % ABOSS, 7, 17.5, GAP_MARKS, "F5: Thunderclap", "7.5 to 12 s after each cast, up to 4 s more when it falls due in a Void Bolt bar: 7.5 to 16 s")
    # F1 the volley
    c += [F("spell 21341 %s" % ABOSS, "wire", anchor=ATT, plus=0, within=7, quote="F1: no Shadow Bolt Volley 21341 in a..a+7 (`bk:219-229`, 8000-12000 ms from the first update with a victim)"),
          E("spell 21341 %s" % ABOSS, "wire", anchor=ATT, plus=7, within=172, mn=5,
            quote="F1: five or more volleys in a+7..a+179 (8-12 s, then every 4-6 s; a volley due during a Void Bolt bar or within 1.5 s after a Thunderclap is lost and its timer re-armed anyway, F2, so the count is low by design: the module's own timeline gives 7 to 25)")]
    c += gap_checks("spell 21341 %s" % ABOSS, 3.9, None, GAP_MARKS[:3], "F1: the volley",
                    "4 to 6 s after each try; the upper edge is not judged: a lost try (a Void Bolt bar, a Thunderclap's 1.5 s global cooldown) leaves a gap of 8 s or more; the marks stop at a+100 so the gap is read before the enrage")
    # F6 Void Bolt
    c += [E("start 22709 %s" % ABOSS, "wire", anchor=ATT, plus=9, within=2.5, mn=1,
            quote="F6: the first Void Bolt 22709 starts in a+9..a+11.5 (`bk:249-256`, 10000 ms; wire `start 22709 by 12397`, the cast's start)"),
          E("start 22709 %s" % ABOSS, "wire", anchor=ATT, plus=9, within=170, mn=13, mx=19, quote="F6: 13 to 19 Void Bolts in a+9..a+179 (10 s, then 9-12 s after each start)")]
    c += gap_checks("start 22709 %s" % ABOSS, 8.9, 13.5, GAP_MARKS, "F6: Void Bolt", "9 to 12 s after each start; its own 4 s bar ends first and the other spells are instant, so nothing delays it")
    # F7 the Mark, F8 its explosion
    c += [E("spell 21056 %s" % ABOSS, "wire", anchor=ATT, plus=9, within=6.5, mn=1,
            quote="F7: the first Mark of Kazzak 21056 in a+9..a+15.5 (`bk:258-266`, 10000 ms, on a random threat-list player with mana: One alone; due on the update the first Void Bolt starts, it waits for the bar's end, about a+14; wire `spell 21056 by 12397`)")]
    c += gap_checks("spell 21056 %s" % ABOSS, 9.9, 15.5, GAP_MARKS, "F7: the Mark", "every 10 s after a cast that went, up to 4 s more when it falls due in a Void Bolt bar")
    c += [aura_premise("a17"),
          E("id: 21056 ", "chat", after="a17", before="a17e", mn=1, quote="F7: the Mark of Kazzak 21056 is on One at about a+17 (`.list auras`; the explosion at 0 mana comes later, F8)"),
          E("kz mn fall=", "lua", after="mn", before="mne", mn=1, premise=True, quote="the mana read came; otherwise F7 and F8's mana clauses cannot be judged"),
          E("smp=yes", "lua", after="mn", before="mne", mn=1, premise=True, quote="the mana sampler logged 25 or more samples in a+8..a+41; otherwise a fall cannot be told from a gap"),
          E("kz mn fall=yes", "lua", after="mn", before="mne", mn=1, quote="F7: One's mana fell by 600 or more over some 3 s in a+10..a+28 (the Mark leeches his mana; `UnitMana('player')` sampled every 1 s from a+8)"),
          E("low=yes", "lua", after="mn", before="mne", mn=1, quote="F8: One's mana is 100 or less at some sample in a+20..a+32 (3000 mana, the Mark's drain)"),
          E("spell 21058 by player", "wire", anchor=ATT, plus=20, within=13, mn=1,
            quote="F8: the Mark's explosion 21058 is cast by One on himself in a+20..a+33 at 0 mana (`SA:6321-6326`; triggered: the line's form is recorded on the first run, 7.2)")]
    # F10 the Reflection
    c += [E("spell 21063 %s" % ABOSS, "wire", anchor=ATT, plus=11, within=4.5, mn=1,
            quote="F10: the first Twisted Reflection 21063 in a+11..a+15.5 (`bk:296-304`, 12000 ms, on a random attacker: One alone; it waits for the first Void Bolt bar's end, about a+14; wire `spell 21063 by 12397`)"),
          E("spell 21063 %s" % ABOSS, "wire", anchor=ATT, plus=11, within=168, mn=9, mx=12, quote="F10: 9 to 12 Reflections in a+11..a+179 (12 s, then every 15 s)")]
    c += gap_checks("spell 21063 %s" % ABOSS, 14.9, 20.5, GAP_MARKS, "F10: the Reflection", "every 15 s after a cast that went, up to 4 s more when it falls due in a Void Bolt bar")
    c += [E("id: 21063 ", "chat", after="a17", before="a17e", mn=1, quote="F10: the Twisted Reflection 21063 is on One at about a+17 (`.list auras`)")]
    # A5, A6, F3
    c += [E("kz y5n sup y=0 s=0 e=0 end", "lua", after="y5n", before="y5ne", mn=1, quote="A5 (the negative): no supreme yell in a+3..a+177 (the recorder; the enrage is at 180 s)"),
          E("kz y5m frz y=0 s=0 e=0 end", "lua", after="y5n", before="y5ne", mn=1, quote="A6 (the negative): no frenzy text in a+3..a+177"),
          F("All life must be eradicated", "chat", any_=["flesh from your bones", "Kazzak is Supreme"], after="a", before="bqe",
            quote="A5 (the negative): no supreme yell in the chat log from a to a+177 (a forbid ending on a `.gps` probe, so its silence is read)"),
          E("kz y5 sup y=1 s=0 e=0 end", "lua", after="y5", before="y5e", mn=1,
            quote="A5: one of \"All life must be eradicated!\", \"I'll rip the flesh from your bones!\", \"Kazzak is Supreme!\" (`bk:274-290`; a CHAT_MSG_MONSTER_YELL; benilla, unverified) exactly once in a+179..a+181.5, the enrage at 180 s"),
          E("kz y6 frz y=0 s=0 e=1 end", "lua", after="y6", before="y6e", mn=1,
            quote="A6 (module defect 2, fixed): the frenzy text \"goes into a frenzy\" (broadcast text 1191) is an emote, once, in a+179..a+181.5. Red on the C++ until the module fix lands"),
          E("kz y6r reu y=0 s=0 e=0 end", "lua", after="y6", before="y6e", mn=1,
            quote="A6 (module defect 2, fixed): no \"REUSE ME\" text, as a say or in any other chat type, in a+170..a+190. Red on the C++ until the module fix lands"),
          E("spell 21341 %s" % ABOSS, "wire", anchor="start 22709 %s" % ABOSS, after="f3m", plus=3.9, within=6, mn=3,
            quote="F3 / D9: three or more volleys in S+3.9..S+9.9, S the first Void Bolt start after a+182 (`bk:227`, `bk:274-283`: enraged, the volley is tried every 1 s; the pending 4-6 s timer has run out by a+186; "
                  "S+4..S+9 is free of a bar, the next start comes 9 s or more after S, and a Thunderclap's global cooldown takes at most two tries): three lines in 6 s need a gap under 3.9 s, which the old cadence never gives")]
    fight = Step("Fight", "Fight: the seven timers on the wire (Cleave, Thunderclap, volley, Void Bolt, the Mark and its explosion, the Reflection), the supreme yell, the frenzy emote and the enraged volleys (A5, A6, F1, F3-F8, F10)", a, c, timeout=360)

    # ---- Reborn: module defect 1, fixed: a death in an enraged fight, a respawn, a new life with fresh timers
    # One stays a player (GM off, god mode on) until the boss is dead: `.gm on` would drop him from the threat list and make the boss evade, and the
    # evade runs `Reset()`, the very thing a respawn must do itself; the old module would then pass. `.gm on` comes after the death.
    a = [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, a GM act: the pool is refilled (One is a player still: the boss keeps fighting him)"), w(1)] + pick_unit(BOSS)
    a += lread("rb", "return trtunit('%s')" % BOSS, "the boss at the end of the fight: alive and in combat, enraged (its enrage state is what a respawn used to keep)", wait=0.5)
    a += [die_boss("trtRb", "FALLBACK, a GM act: `.die` on the enraged boss in combat, One still a player (a death with this fight's timers and `Mode_Enrage` set, no evade before it)"), w(2.5)]
    a += [say(".gm on", "FALLBACK, a GM act: One is a GM for the respawn and the hop (the new life must not aggro on its own)"), w(1)]
    a += pick_unit(BOSS) + [mark("rbm"), respawn_boss("trtRb", "FALLBACK, a GM act: `.respawn` on the selected corpse (`JustRespawned`: module defect 1, `Reset()` at a respawn, fixed)"), w(3)]
    a += [say(STAND_GO, "FALLBACK, setup: the hop to the stand again (the floor is the server's, kz_floor.tsv)"), w(3)]
    a += pull_acts("b", "bm", "b", "Pull: the boss of the new life attacks One once he is in its sight", wait_s=30)
    a += [hold_until("trtClk.b", 9.5, c="b+9.5: the window (attack line +7) is over"), A({"melee": False}, "the melee hold ends")]
    c = [E("kz unit=ok fight", "lua", after="rb", before="rbe", mn=1, premise=True, quote="the boss is alive and in combat when the Reborn begins (no evade before the death); otherwise cannot judge"),
         E("kz die=sent", "lua", after="rbe", within=3, mn=1, premise=True, quote="the `.die` went to the living boss in combat; otherwise cannot judge"),
         E("kz rs=sent", "lua", after="rbm", within=2, mn=1, premise=True, quote="the `.respawn` went to the boss's corpse and to no other unit; otherwise cannot judge"),
         E(ATT, "wire", after="bm", within=32, mn=1, quote="the boss of the new life attacks One (wire `attack start by 12397 on player`); both worlds"),
         F("kz b late", "lua", after="b", within=3, quote="the Lua clock of the pull is the client's own combat start; a late stamp is named"),
         F("spell 21341 %s" % ABOSS, "wire", anchor=ATT, after="bm", plus=0, within=7,
           quote="Module defect 1, fixed (B2, D4): no volley 21341 in b..b+7, b the new life's attack line: `JustRespawned` runs `Reset()`, so the new life is fresh (first volley 8-12 s after its first update with a victim); "
                 "the old module keeps `Mode_Enrage` and a spent volley timer and fires the volley on its first update. Red on the C++ until the module fix lands")]
    reborn = Step("Reborn", "Reborn: a respawned boss starts a fresh life, no enraged volley in its first 7 s (module defect 1, fixed)", a, c, timeout=130)

    # ---- Restore
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up (a GM is not a threat: the boss evades)"), w(1), SELF, w(0.5)]
    a += [mark("rf"), until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end if UnitAffectingCombat('target') then return false end return true" % (BOSS, BOSS),
                            every=0.5, mx=30, c="the boss leaves combat (its evade: `Reset()` runs, B1), at most 15 s")]
    a += [lua("if UnitName('target') == '%s' and UnitHealth('target') > 0 and UnitAffectingCombat('target') then SendChatMessage('.die', 'SAY') trtFb = true return 'kz fb=die' end trtFb = false return 'kz fb=none'" % BOSS,
              "FALLBACK, cleanup: a boss that has not evaded in 15 s is killed (`.die`, sent only while the living boss in combat is the selection) and respawned: it then holds this fight's state until its next evade while module defect 1 is open"), w(2.5)]
    a += pick_unit(BOSS) + [lua("if trtFb and UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'kz fb=respawn' end return 'kz fb=skip'" % BOSS,
                                "FALLBACK, cleanup: the boss the fallback killed is respawned (its saved respawn cleared)"), w(2.5)]
    a += pick_unit(BOSS) + lread("ru", "return trtunit('%s')" % BOSS, "the boss is alive and out of combat after the Restore", wait=0.5)
    a += unaura_all()
    a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') SendChatMessage('.modify mana ' .. trtMP0 .. ' ' .. trtMP0, 'SAY') return 'kz pools restore ' .. trtHP0 .. ' ' .. trtMP0",
                            "FALLBACK, cleanup: One's own health and mana pools back (`.modify hp`, `.modify mana`, the values read in the Setup)"), w(2)]
    a += lread("hr", "return 'kz hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' mp=' .. (UnitManaMax('player') == trtMP0 and 'ok' or 'off') .. ' end'", "One's pools are his own again")
    a += auras_read("ar", "One's own auras after the `.unaura`")
    c = [E("kz fb=", "lua", after="rf", before="ru", mn=1, premise=True, quote="the Restore's fallback decision is recorded (`kz fb=die` or `kz fb=none`)"),
         E("kz unit=ok idle", "lua", after="ru", before="rue", mn=1, quote="Restore: the boss is alive and out of combat (it evaded, or the fallback respawned it at its spawn)"),
         E("kz hr max=ok mp=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health and mana pools are his own again"),
         aura_premise("ar"),
         F("id: 21056 ", "chat", any_=["id: 21063 ", "id: 8078 "], after="ar", before="are", quote="Restore: the Mark, the Reflection and Thunderclap's slow are off One again (`.unaura`; `.list auras`)")]
    restore = Step("Restore", "Restore: the boss alive and out of combat, the three auras off, One's health and mana pools as they were", a, c, timeout=120)

    steps = finish(setup, [kill, corpse, respawn, reset, soul, home, fight, reborn, restore])
    add("kz-kazzak", "Kazzak", "Lord Kazzak: the world boss's yells, seven timers on the wire, Capture Soul, the enrage and its yell, the fresh life after a respawn, and the respawn delay (W2, A1-A6, F1, F3-F8, F10, K1, K5)",
        steps, 600, SETUP_WHY, HEADER_CARD,
        {},
        party=LEAD, god_off="The lead dies to the boss's own blows in the Reset pull and the Soul step so the boss's evade and Capture Soul with its yell (K1, A3) can be judged; god mode is on in every other step")


CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, party="One", god_off=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.header, self.expect_fail, self.party = setup_why, header, expect_fail, party
        self.god_off = god_off
        self.trash, self.trash_why = TRASH
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, header, expect_fail, party=LEAD, god_off=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, header, expect_fail, party, god_off))


def render(c):
    text = render_one(c)
    if c.party != "One":
        # no action names the lead by name (his own reads select him by `TargetUnit('player')`), so every whole-word One of the text is the lead
        assert not re.search(r'(say|lua|until) = "(?:[^"\\]|\\.)*\bOne\b', text), c.cid
        text = re.sub(r"\bOne\b", c.party, text)
    return text.replace(ONE, "One")


def render_one(c):
    L = []
    L.append("# GENERATED by test-cases/Lord-Kazzak/kz_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Lord-Kazzak/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-wboss-lord-kazzak loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the pulls, the swing and the fight, One's death to the boss's blows; GM only for the setup (`.gm`, `.god`, `.go` to the place, the kill and respawn of the boss, the pools) and the reads")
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
    if c.god_off:
        L.append('god_off_reason = %s' % jstr(c.god_off))
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "kz"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Lord-Kazzak"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-wboss-lord-kazzak/",')
    L.append("]")
    L.append('dungeon = "Lord-Kazzak"')
    L.append("depends = [")
    for d in ["core:modules/mod-wboss-lord-kazzak/", "core:sql/database_updates/world/20261118840000_world.sql", "core:sql/database_updates/world/20261118920000_world.sql", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-wboss-lord-kazzak"')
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
    card_kazzak()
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
