import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Snowball/sb_cards.py"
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



# ==== the floor table (One's hops are built in Lua from the boss's own `.gps`; the one literal point is the bystander's stand in sb-lock)
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "sb_floor.tsv"), "test-cases/Snowball/sb_cards.py", check=CHECK_ONLY)

# ==== Snowball pieces
BOSS, BOSS_ENTRY, BOSS_GUID = "Snowball", 50112, 2573642
ONE = "ONE_WARRIOR_BASE"  # the Warrior lead in a text of a card led by another lead (kept apart from the lead swap, written back as the base name)
# the bystander's stand, 34 yd south-east of the boss's spawn (-3236.91 958.56 84.38), on the flat ground above the boss's hollow. Frost Breath
# 22479 is a cone on the victim's side of radius 20 yd (SpellRadius 9), which reaches a centre 24.6 yd off (both bounding radii, the boss's 4.16 at
# scale 3.2, added); at 16 yd it hit the bystander with every breath, and its damage breaks the Frost Nova root 865 the block event gives him.
# The boss keeps within 5 yd of its spawn (wander 5, and in the fight it holds at the lead's side) and the summoned bot lands up to 3.2 yd off his
# stand, so his centre stays 25.8 yd or more from the boss and from s0 and within the block event's 50 yd; the block event's 6 yd skip
# (`GetDistance2d`) is far below. Every yeti path recorded in the runs stays 42 yd or more from it (the nearest yeti, killed by the Setup, aside).
TWO_AT = (-3212.81, 934.57)
TWO_GO = FLOOR.go(813, TWO_AT[0], TWO_AT[1], 91.7, "the bystander's stand, 34 yd south-east of the boss's spawn")
# the boss's spawn point: the caster card's stand. The boss wanders at most 5 yd from it, so a lead rooted there keeps the boss in melee reach
# (at least the 5 yd ATTACK_DISTANCE) whatever the wander does before the pull
SPAWN_AT = (-3236.91, 958.56)
SPAWN_GO = FLOOR.go(813, SPAWN_AT[0], SPAWN_AT[1], 84.4, "the boss's spawn point")
YETI, YETI_ENTRY = "Abominable Snow Yeti", 61135
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_BOSS = ("boss_xmas_wolfAI", ROWS_AI)
ATT = "attack start by %d on player" % BOSS_ENTRY
NOT_ATT = ["attack start by %d " % BOSS_ENTRY, "attack start by player"]
FIRE_AURAS = [865, 22479, 28479, 30094]

LUA_SB = (
    "trtLk = {} trtIr = {} trtSe = {} trtFE = {} trtFB = {} trtFR = {} trtMel = {} trtSy = {} trtDie = {} trtFB6 = nil trtFRf = nil trtFEn = nil trtYH = nil trtSpF = nil trtSpR = nil trtSpT = nil trtSpF0 = nil trtDd = nil "
    "trtGX = nil trtGY = nil trtGZ = nil trtSX = nil trtSY = nil trtSZ = nil trtNi = nil trtAi = nil trtSwing = nil trtA = nil trtArm = false trtH1 = nil trtEv = 0 "
    "trtYS = 0 trtYk = 0 trtYn = 0 trtYnear = 1 trtYe = nil trtLC = 0 trtHR = {} trtHq = nil trtHC = nil return 'sb state'")

LUA_FNS = (
    # the fight's clock trtA is set by PLAYER_REGEN_DISABLED on its first fire after the Fight arms it (trtArm); the record: the four boss emotes by their words, the
    # `.gps` parse, the `.npc info` and `.npc aiinfo` markers, the SpawnTime reply, the "X dies." lines, One's fire and frost hits on the boss (the 6th fire hit is trtFB6),
    # the boss's melee lines at One, the Frost Reflector gain, One's first melee hit, and the system lines (a proof that the recorder hears); every frame, the moments the
    # selected boss's health rose by more than half a point (trtHR: the heal ticks, read as 100 * UnitHealth / UnitHealthMax, valid for raw values and for per cent)
    "function trtem(t) local n = table.getn(t) if n > 0 and GetTime() - t[n] < 0.2 then return end table.insert(t, GetTime()) end "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_RAID_BOSS_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_FRIENDLY_DEATH', "
    "'CHAT_MSG_SPELL_SELF_DAMAGE', 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS', 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_MISSES', 'CHAT_MSG_COMBAT_SELF_HITS', "
    "'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_BUFF', 'CHAT_MSG_SPELL_CREATURE_VS_PARTY_BUFF', 'CHAT_MSG_SPELL_PERIODIC_CREATURE_BUFFS', "
    "'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'PLAYER_REGEN_DISABLED' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() trtEv = trtEv + 1 "
    "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'PLAYER_REGEN_DISABLED' then if trtArm and not trtA then trtA = GetTime() trtArm = false end else "
    "local m = tostring(arg1) "
    "if event == 'CHAT_MSG_MONSTER_EMOTE' or event == 'CHAT_MSG_RAID_BOSS_EMOTE' then "
    "if string.find(m, 'cozy ice block', 1, true) then trtem(trtLk) elseif string.find(m, 'irritated', 1, true) then trtem(trtIr) "
    "elseif string.find(m, 'reek of mana', 1, true) then trtem(trtSe) "
    "elseif string.find(m, 'throwing ice', 1, true) then if table.getn(trtFE) == 0 then trtFEn = table.getn(trtFR) end trtem(trtFE) end "
    "elseif event == 'CHAT_MSG_SYSTEM' then table.insert(trtSy, GetTime()) "
    "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
    "local _, _, f, r = string.find(m, 'Full:(%S+)%s+Remain:(%S+)') if f then trtSpF = f trtSpR = r trtSpT = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(m, '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 end "
    "elseif event == 'CHAT_MSG_SPELL_SELF_DAMAGE' then "
    "if string.find(m, 'Fire Blast', 1, true) and (string.find(m, ' hits ', 1, true) or string.find(m, ' crits ', 1, true)) then table.insert(trtFB, GetTime()) "
    "if table.getn(trtFB) == 6 then trtFB6 = GetTime() end "
    "elseif string.find(m, 'Frostbolt', 1, true) and (string.find(m, ' hits ', 1, true) or string.find(m, ' crits ', 1, true)) then table.insert(trtFR, GetTime()) end "
    "elseif event == 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS' or event == 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_MISSES' then "
    "if string.find(m, '^" + BOSS + " ') then table.insert(trtMel, GetTime()) end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' then if string.find(m, '" + BOSS + "', 1, true) then trtYH = true end "
    "else if string.find(m, 'Frost Reflector', 1, true) and string.find(m, 'gains', 1, true) and not trtFRf then trtFRf = GetTime() end end end end) "
    "trtW:SetScript('OnUpdate', function() if UnitName('target') == '" + BOSS + "' and UnitHealth('target') > 0 and UnitHealthMax('target') > 0 then "
    "local p = 100 * UnitHealth('target') / UnitHealthMax('target') if trtHq and p - trtHq > 0.5 then table.insert(trtHR, GetTime()) end trtHq = p else trtHq = nil end end) end "
    "return 'sb watch' end "
    # the entries of a time list that lie between lo and hi seconds after the fight's clock (-1 before the clock is set)
    "function trtc(t, lo, hi) if not trtA then return -1 end local n = 0 for i = 1, table.getn(t) do local d = t[i] - trtA if d >= lo and d <= hi then n = n + 1 end end return n end "
    # the player's health class: high above 100000 (the pool of `.modify hp 500000`), low at 1 hp or less (god mode's floor), else mid
    "function trthp() local h = UnitHealth('player') if h > 100000 then return 'high' elseif h <= 1 then return 'low' end return 'mid' end "
    # the selected unit as the lead sees it: the name, alive, in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'sb unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'sb unit=dead' end return 'sb unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the boss's health in per cent, 100 * UnitHealth / UnitHealthMax (right whether the client holds raw values or per cent); -1 when the boss is not the selection
    "function trtpct() if UnitName('target') ~= '" + BOSS + "' or UnitHealthMax('target') <= 0 then return -1 end return math.floor(100 * UnitHealth('target') / UnitHealthMax('target') + 0.5) end "
    # the swing starts once, in reach; the pick back on the boss
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    "function trtback() if UnitName('target') ~= '" + BOSS + "' or UnitHealth('target') <= 0 then TargetByName('" + BOSS + "', true) return false end "
    "if CheckInteractDistance('target', 3) then return true end return false end "
    # the Setup's yeti loop, one state a half second: a pick by name (TargetByName takes the nearest unit of the name, a corpse too, and the
    # selection shows a frame late), then the check: a living yeti within 30 yd (CheckInteractDistance 4) is killed by `.die` and the next tick
    # waits for its death; a corpse, a living yeti beyond 30 yd or no yeti at all ends the loop with trtYnear = 0 (nothing living in a yeti's
    # pull of the boss's spot); more than 8 picks ends it with trtYnear = 1
    "function trtyeti() if trtYS == 2 then trtYS = 0 return false end "
    "if trtYS == 1 then trtYS = 0 if not (UnitExists('target') and UnitName('target') == '" + YETI + "') then trtYe = 'none' trtYnear = 0 return true end "
    "if UnitHealth('target') <= 0 then trtYe = 'corpse' trtYnear = 0 return true end "
    "if not CheckInteractDistance('target', 4) then trtYe = 'far' trtYnear = 0 return true end "
    "SendChatMessage('.die', 'SAY') trtYk = trtYk + 1 trtYS = 2 return false end "
    "trtYn = trtYn + 1 if trtYn > 8 then trtYe = 'max' return true end TargetByName('" + YETI + "', true) trtYS = 1 return false end "
    # a hop built from the boss's own `.gps` (s0): dx yards along +x, dy along +y, dz up
    "function trthop(dx, dy, dz) if not trtSX then return 'sb hop none' end SendChatMessage('.go xyz ' .. string.format('%.2f', trtSX + dx) .. ' ' .. string.format('%.2f', trtSY + dy) .. ' ' .. "
    "string.format('%.2f', trtSZ + dz), 'SAY') return 'sb hop sent' end "
    # the respawn read: `5h12m3s` to seconds; the range of 5 to 6 h on both; the fixed behaviour: the stored delay less the time left is the time since the `.die` went out
    # (el: the `.die` send to the reply's arrival, a few seconds), within 3 s (whole seconds on the server, a send and a reply in flight); f0 is the Setup's stored delay of the living boss
    "function trtsecs(s) if not s then return -1 end local t = 0 local _, _, d = string.find(s, '(%d+)d') if d then t = t + d * 86400 end "
    "local _, _, h = string.find(s, '(%d+)h') if h then t = t + h * 3600 end local _, _, mi = string.find(s, '(%d+)m') if mi then t = t + mi * 60 end "
    "local _, _, sc = string.find(s, '(%d+)s') if sc then t = t + sc end return t end "
    "function trtsp() if not trtSpF then return 'sb sp none end' end local f = trtsecs(trtSpF) local r = trtsecs(trtSpR) "
    "local el = (trtDd and trtSpT) and (trtSpT - trtDd) or -1 local dl = f - r - el "
    "local rng = (f >= 18000 and f <= 21600 and r >= 17900 and r <= 21600) and 'ok' or 'off' local eq = (el < 0) and 'nodie' or ((dl >= -3 and dl <= 3) and 'ok' or 'off') "
    "return 'sb sp rng=' .. rng .. ' eq=' .. eq .. ' full=' .. f .. ' rem=' .. r .. ' el=' .. string.format('%.1f', el) .. ' dlt=' .. string.format('%.1f', dl) .. ' f0=' .. trtsecs(trtSpF0) .. ' end' end "
    # the fire hits at the Frost Reflector gain: exactly 6 landed fire hits come first, the gain within 1.5 s of the 6th (a client without the gain line answers nogain)
    "function trtfb() local nf = table.getn(trtFB) if not trtFRf then return 'sb fb nogain n=' .. nf .. ' end' end local n = 0 for i = 1, nf do if trtFB[i] <= trtFRf + 0.05 then n = n + 1 end end "
    "local g = trtFB[6] and (trtFRf - trtFB[6]) or 99 return 'sb fb n=' .. n .. ' g=' .. ((g >= -0.3 and g <= 1.5) and 'ok' or 'off') .. ' end' end "
    # the second lock's distance from the 6th fire hit (sb-lock: the unlock), 18.5 to 37.0 s
    "function trtl2() local a = trtLk[2] if not a then return 'sb l2=none' end if not trtFB6 then return 'sb l2=nofb' end local d = a - trtFB6 "
    "return 'sb l2=' .. ((d >= 18.5 and d <= 37.0) and 'ok' or ('off' .. string.format('%.1f', d))) end "
    # sb-caster: the second lock 19.5 to 38 s after the first lock's emote (the first lock's frozen second included)
    "function trtl2c() local a = trtLk[1] local b = trtLk[2] if not a or not b then return 'sb l2=none n=' .. table.getn(trtLk) end local d = b - a "
    "return 'sb l2=' .. ((d >= 19.5 and d <= 38.0) and 'ok' or ('off' .. string.format('%.1f', d))) end "
    # the frost emote against the 30th frost hit: at the emote's time (+0.3 s) the landed frost hits are exactly 30, and the emote comes within 1.5 s after the 30th
    "function trtfe() local e = trtFE[1] if not e then return 'sb fe none n=' .. table.getn(trtFR) .. ' end' end local n = 0 for i = 1, table.getn(trtFR) do "
    "if trtFR[i] <= e + 0.3 then n = n + 1 end end local last = trtFR[30] local d = last and (e - last) or 99 "
    "return 'sb fe n30=' .. (n == 30 and 'ok' or ('off' .. n)) .. ' d=' .. ((d >= -0.3 and d <= 1.5) and 'ok' or 'off') .. ' end' end "
    # sb-caster's Frost loop, a tick a half second: the boss picked again if it is not the selection, else the frost cast once a second at it; true when the frost emote was heard
    # (the loop's mark is then the emote's moment, to half a second)
    "function trtfrost() if table.getn(trtFE) > 0 then return true end local now = GetTime() "
    "if UnitName('target') ~= '" + BOSS + "' or UnitHealth('target') <= 0 then TargetByName('" + BOSS + "', true) return false end "
    "if now - trtLC >= 1 then SendChatMessage('.cast 116 triggered', 'SAY') trtLC = now end return false end "
    # sb-lock's fire loop, one state a tenth of a second: one Fire Blast a heal tick, 0.35 s after the client saw the tick's rise (trtHC is the rise already answered), so the
    # unlocking 6th hit lands in the second half of a heal second and leaves the heal timer well under 1 s (module defect 2); true at n landed fire hits
    "function trtfire(n) if table.getn(trtFB) >= n then return true end if UnitName('target') ~= '" + BOSS + "' or UnitHealth('target') <= 0 then TargetByName('" + BOSS + "', true) return false end "
    "local k = table.getn(trtHR) if k > 0 and trtHR[k] ~= trtHC and GetTime() - trtHR[k] >= 0.35 then trtHC = trtHR[k] SendChatMessage('.cast 2136 triggered', 'SAY') end return false end "
    # the second lock's first heal tick (module defect 2, the FIXED behaviour): the first rise at or after the second lock's emote comes 0.9 to 1.9 s after it (the C++'s fresh 1000 ms
    # timer, up to 0.4 s of update and transport, 0.5 s of a rows tick); early proves a stale timer whatever the phase; ok also needs the phase that makes a stale timer short:
    # the 6th fire hit 0.25 to 0.8 s after the last rise before it (else unphased: a stale timer could have been long, so a late tick proves nothing)
    "function trth2() local l = trtLk[2] if not l then return 'h2=none' end if not trtFB6 then return 'h2=nofb' end local f = nil local lr = nil "
    "for i = 1, table.getn(trtHR) do if trtHR[i] <= trtFB6 then lr = trtHR[i] end if not f and trtHR[i] >= l - 0.05 then f = trtHR[i] end end "
    "local ph = lr and (trtFB6 - lr) or -1 local pt = ' ph=' .. string.format('%.2f', ph) if not f then return 'h2=norise' .. pt end local d = f - l local dt = ' d=' .. string.format('%.2f', d) "
    "if d < 0.9 then return 'h2=early' .. dt .. pt end if d > 1.9 then return 'h2=late' .. dt .. pt end if ph < 0.25 or ph > 0.8 then return 'h2=unphased' .. dt .. pt end return 'h2=ok' .. dt .. pt end "
    "return 'sb helpers'")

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


def pick_two(every=0.5, mx=16):
    """The bystander bot picked as a player: the plain base name, so the slot renamer gives the slot's own name (esc() would split it)."""
    return [until("if UnitName('target') ~= 'Two' then TargetByName('Two', true) return false end return true", every=every, mx=mx), w(0.5)]


def aiinfo_read(what, tag="ai"):
    """`.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation, waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtAi = nil return 'sb ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, row_note, tag="ai"):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's AI) or %s (the rows world: %s); neither, and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def npcinfo(tag, c):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtNi = nil return 'sb ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def auras_read(tag, what):
    """One's own auras by `.list auras` (self-pick first): marks `tag` .. `tag`e."""
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def boss_auras(tag, what):
    """The selected boss's auras by `.list auras` (the boss is the selection: no self pick, no re-pick)."""
    return [mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def aura_premise(tag):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged")


def face_swing(wait):
    """Face the boss first (the pick is made, the hold is on), wait for the turn, then start the swing: a swing before the turn is refused."""
    return [FACE, w(wait), lua("return 'sb swing ' .. trtswing()", "the swing starts once, after the turn, in reach")]


def back_on_boss(swing=True, c="the lead is on the boss again, faced, and the swing starts in reach (a read on himself dropped both)"):
    out = [until("return trtback()", every=0.5, mx=12, c=c)]
    return out + (face_swing(0.5) if swing else [FACE, w(0.5)])


def sp(spell, plus, within, quote, mn=1, mx=None, anchor=ATT, after=None):
    return E("spell %d by %d" % (spell, BOSS_ENTRY), "wire", after=after, anchor=anchor, plus=plus, within=within, mn=mn, mx=mx, quote=quote)


def unaura_all(auras):
    out = [SELF, w(0.5)]
    for s_ in auras:
        out += [say(".unaura %d" % s_, "FALLBACK: the aura %d goes (One has it only by this card's fight)" % s_), w(0.5)]
    return out


def setup_common(two):
    """The Setup both cards share: the hop to the boss, the premises, the AI read, the yetis killed, the boss's spot, One's auras and pool."""
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_SB, "the card's Lua state"),
            lua(LUA_FNS, "the card's Lua helpers: the record of the emotes, the hits and the combat-log lines, `.gps`, `.npc info`, `.npc aiinfo`, the \"dies\" lines and the SpawnTime reply"),
            lua("trtHP0 = UnitHealthMax('player') return trtwatch() .. ' hp0=' .. trtHP0", "the record is armed; One's own health pool is kept for the Restore"),
            say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp)"), w(1),
            say(".go creature %d" % BOSS_GUID, "FALLBACK, setup: the hop to the boss (1.2: no player way into map 813 exists; Frosty is unspawned)"), w(8)]
    acts += pick_unit(BOSS) + [lua("TargetByName('%s', true) if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'sb setup respawn=sent' end return 'sb setup respawn=none'" % (BOSS, BOSS),
                                   "FALLBACK, setup: a boss left dead by an earlier run is respawned (sent only while the selection is the dead boss)"), w(3)]
    acts += pick_unit(BOSS) + lread("v0", "return trtunit('%s')" % BOSS, "the boss: alive and out of combat after the hop")
    acts += npcinfo("ni0", "FALLBACK, a GM read: the boss's entry and faction")
    acts += aiinfo_read("the selected Snowball")
    acts += pick_unit(BOSS) + boss_auras("ba0", "the boss's auras: the template's Snowball Cloud 26000, none of the fight's")
    acts += [lua("trtYS = 0 trtYk = 0 trtYn = 0 trtYnear = 1 trtYe = nil return 'sb yeti armed'", "the yeti loop is armed"),
             until("return trtyeti()", every=0.5, mx=40,
                   c="FALLBACK, setup (GM on): the nearest Abominable Snow Yeti picked by name and killed by `.die` while it is alive and within 30 yd, until the nearest is a corpse, beyond 30 yd or none, at most 8 picks (a pick by name takes the nearest unit, a corpse too); they pull a level 60 from about 23 yd and return after 300 s"),
             w(1)]
    acts += lread("yk", "return 'sb yk near=' .. trtYnear .. ' n=' .. trtYk .. ' last=' .. tostring(trtYe) .. ' end'", "the yetis killed by the loop, and how it ended (the last pick: a corpse, a yeti beyond 30 yd, none, or the loop's maximum)", wait=0.5)
    acts += pick_unit(BOSS)
    acts += [lua("trtGX = nil return 'sb gps armed'"), mark("g0"), say(".gps", "FALLBACK, a GM read: the boss's own spot (s0), every hop of the card is built from it"),
             until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5),
             lua("trtSX = trtGX trtSY = trtGY trtSZ = trtGZ return 'sb s0 ' .. tostring(trtSX)", "s0 kept"), mark("g0e")]
    if two:
        acts += [say(".tele name Two Stormwind", "FALLBACK, setup: the bystander is put where a friendly place holds him before he logs in (a pdump copy of One, offline: saved by the DB)"), w(2),
                 say(".bot add Two", "FALLBACK, setup: the bystander bot logs in"), w(8),
                 say(".revive Two", "FALLBACK, setup: he is alive"), w(2),
                 say(TWO_GO, "FALLBACK, setup: One goes to the bystander's stand, 34 yd south-east of the boss's spawn (from the floor table), where the bot is to land"), w(4),
                 say(".bot summon Two", "FALLBACK, setup: the bot is brought to One"), w(10),
                 say(".bot strategy +stay Two", "FALLBACK, setup: Two stays where he landed and does not follow One to the boss (saved with the bot: the Restore takes it off)"), w(2),
                 say(".bot strategy +passive Two", "FALLBACK, setup: Two takes no action but staying: no swing, no Taunt, no walk in (a bystander in melee is within 6 yd and gets no block)"), w(2)]
        acts += pick_two() + [say(".god on", "FALLBACK, setup: god mode for the bystander too (Mass Frostbolt and the Frost Breath cone cannot kill him)"), w(1),
                              say(".modify hp 500000", "FALLBACK, setup: a 500000 pool for the bystander as well, so a hit never sends the bot to a heal with a cast time (a casting player is a caster to `Unit::IsCaster`)"), w(1)]
        acts += lread("tw", "return trtunit('Two')", "the bystander is alive and selected")
        acts += two_place("tp", "the bystander's place after the summon")
        acts += [CLEAR, w(0.5)]
    acts += unaura_all(FIRE_AURAS) + auras_read("a0", "One's own auras: none of the fight's before the run")
    acts += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, setup: a 500000 pool (it sets health and max): Mass Frostbolt (2550-3450 on everyone) and Berserk's bolts cannot reach 1 hp from it"), w(1)]
    acts += lread("hp0", "return 'sb hp0 max=' .. (UnitHealthMax('player') >= 500000 and 'ok' or 'low') .. ' hp=' .. trthp() .. ' end'", "the pool is 500000: health high")
    return acts


def setup_checks(two):
    chk = [E("sb unit=ok idle", "lua", after="v0", before="v0e", mn=1, premise=True, quote="S1: the boss is alive and not in combat after the hop (a dead one is respawned first); otherwise cannot judge"),
           E("Entry: %d" % BOSS_ENTRY, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the selected unit is entry 50112 (`.npc info`)"),
           E("Faction: 7.", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the boss is faction 7, neutral to both factions (`.npc info`)")]
    chk += aiinfo_checks(CLS_BOSS, "Snowball", "the default or EventAI class")
    chk += [aura_premise("ba0"),
            E("id: 26000 ", "chat", after="ba0", before="ba0e", mn=1, premise=True, quote="F26: the boss carries Snowball Cloud 26000 from its template (`.list auras`)")]
    chk += [F("id: %d " % s_, "chat", after="ba0", before="ba0e", premise=True,
              quote="the boss has no aura %d before the run (a leftover of an earlier fight would shift every window)" % s_) for s_ in (22856, 23131, 28498)]
    chk += [E("sb yk near=0 ", "lua", after="yk", before="yke", mn=1, premise=True,
              quote="no living yeti is left within 30 yd of the boss's spot (the Setup's kill loop ended on a corpse, a yeti beyond 30 yd or none): a living yeti pulls a level 60 from about 23 yd; otherwise the Pull's forbid names the one that came"),
            E("X: ", "chat", after="g0", before="g0e", mn=1, premise=True, quote="the boss's `.gps` reply came: s0, the base of every hop")]
    if two:
        chk += [E("sb unit=ok", "lua", after="tw", before="twe", mn=1, premise=True, quote="the bystander is logged in, alive and picked as a player (`.bot add Two`, `.bot summon Two`)"),
                two_place_check("tp", "the bystander landed at his stand, 25 yd or more from s0 (`.gps`), beyond the Frost Breath cone's 24.6 yd; otherwise the block event's root cannot be judged")]
    chk += [aura_premise("a0")]
    chk += [F("id: %d " % s_, "chat", after="a0", before="a0e", premise=True,
              quote="One has no aura %d before the run (`.unaura` first); otherwise the fight's aura cannot be told from a leftover" % s_) for s_ in FIRE_AURAS]
    chk += [E("sb hp0 max=ok hp=high", "lua", after="hp0", before="hp0e", mn=1, premise=True, quote="One's pool is 500000 and his health high; otherwise the kit's survival cannot be read")]
    return chk


def two_place(tag, what):
    """The selected bystander's place by `.gps`, against s0: `sb tp ok` at 25 yd or more (the Frost Breath cone's 20 yd plus both bounding radii, 24.6 yd: a breath on him breaks the block event's root)."""
    return [lua("trtGX = nil return 'sb tp armed'"), mark(tag), say(".gps", "FALLBACK, a GM read: %s" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5),
            lua("if not (trtGX and trtSX) then return 'sb tp noread' end local d = math.sqrt((trtGX - trtSX) ^ 2 + (trtGY - trtSY) ^ 2) "
                "if d >= 25 then return 'sb tp ok d=' .. string.format('%.1f', d) end return 'sb tp near d=' .. string.format('%.1f', d)", "the distance of the bystander from s0"), w(1), mark(tag + "e")]


def two_place_check(tag, quote):
    return E("sb tp ok", "lua", after=tag, before=tag + "e", mn=1, premise=True, quote=quote)


def stand(at_spawn=False):
    """The last hop of the Setup, read back by `.gps`: One 3 yd east of s0 (in reach of the boss), or with `at_spawn` on the boss's spawn point (a
    lead rooted there keeps the wandering boss in reach)."""
    if at_spawn:
        hop = [say(SPAWN_GO, "FALLBACK, setup: the hop to the boss's spawn point (from the floor table), the place the fight is held: the boss wanders at most 5 yd from it (every yeti the loop leaves walks 33.9 yd or more from it, beyond the 23 yd pull, 1.2)"), w(4)]
        far = ("local d = math.sqrt((trtGX - %.2f) ^ 2 + (trtGY - %.2f) ^ 2) if d <= 1.5 then return 'sb st ok d=' .. string.format('%%.1f', d) end "
               "return 'sb st off d=' .. string.format('%%.1f', d)" % SPAWN_AT)
        return hop + [SELF, w(0.5), lua("trtGX = nil return 'sb st armed'"), mark("p1"), say(".gps", "FALLBACK, a GM read: One's place, the hop's landing"),
                      until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5),
                      lua("if not trtGX then return 'sb st noread' end " + far, "the distance of One's place from the boss's spawn point"), w(1), mark("p1e"),
                      CLEAR, w(0.5), mark("su")]
    return [lua("return trthop(3, 0, 3)", "FALLBACK, setup: the hop to 3 yd east of s0, the place the fight is held (every yeti the loop leaves walks 31 yd or more from it, beyond the 23 yd pull, 1.2)"), w(4),
            SELF, w(0.5), lua("trtGX = nil return 'sb st armed'"), mark("p1"), say(".gps", "FALLBACK, a GM read: One's place, the hop's landing"),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5),
            lua("if not (trtGX and trtSX) then return 'sb st noread' end local d = math.sqrt((trtGX - trtSX) ^ 2 + (trtGY - trtSY) ^ 2) "
                "if d <= 8 then return 'sb st ok d=' .. string.format('%.1f', d) end return 'sb st off d=' .. string.format('%.1f', d)", "the distance of One's place from s0"), w(1), mark("p1e"),
            CLEAR, w(0.5), mark("su")]


def stand_check(at_spawn=False):
    if at_spawn:
        return E("sb st ok", "lua", after="p1", before="p1e", mn=1, premise=True,
                 quote="One landed within 1.5 yd of the boss's spawn point, where the root holds him with the wandering boss in reach; otherwise the reach cannot be judged")
    return E("sb st ok", "lua", after="p1", before="p1e", mn=1, premise=True, quote="One landed within 8 yd of s0 (3 yd east of the boss's spot); otherwise the walk in and the reach cannot be judged")


RESET = ("trtLk = {} trtIr = {} trtSe = {} trtFE = {} trtFB = {} trtFR = {} trtMel = {} trtSy = {} trtFB6 = nil trtFRf = nil trtFEn = nil trtYH = nil trtH1 = nil "
         "trtLC = 0 trtHR = {} trtHq = nil trtHC = nil trtSwing = nil trtA = nil trtArm = true return 'sb fight armed'")
SWING_LATE = ("trtArm = false if trtA then return 'sb a client' end trtA = GetTime() return 'sb a late'")
DIE_IF_ALIVE = ("if UnitName('target') == '%s' and UnitHealth('target') > 0 then trtDd = GetTime() trtDw = true SendChatMessage('.die', 'SAY') return 'sb die=sent' end trtDw = nil return 'sb die=none'" % BOSS)


def die_wait():
    """After DIE_IF_ALIVE: the boss's death on the client (its health 0), at most 10 s; a fixed wait lost it when the reply rode a slow round trip
    (2.6 s on i1). Nothing to wait for when no `.die` went out."""
    return [until("if not trtDw then return true end if UnitName('target') ~= '%s' or UnitHealth('target') <= 0 then trtDw = nil return true end return false" % BOSS,
                  every=0.25, mx=40, c="the boss's death after the `.die`, up to 10 s"), w(0.5)]
RESPAWN_IF_DEAD = ("if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'sb rs=sent' end return 'sb rs=none'" % BOSS)
DF_SCAN = "local df = false for i = 1, 300 do local n = GetSpellName(i, 'spell') if not n then break end if string.find(n, 'Divine Favor', 1, true) then df = true end end "
DF = DF_SCAN + "return 'sb df=' .. (df and 'yes' or 'no') .. ' end'"
# before the learn: kept for the Restore, which unlearns the spell only if the kit gave it
DF0 = DF_SCAN + "trtDf0 = df return 'sb df0=' .. (df and 'yes' or 'no') .. ' end'"
# after the unlearn: the spellbook as the Setup found it
DFG = DF_SCAN + "if trtDf0 == nil then return 'sb dg=noread end' end return 'sb dg=' .. (df == trtDf0 and 'ok' or 'off') .. ' end'"
CLS = "return 'sb cls=' .. tostring(UnitClass('player')) .. ' end'"  # the localized name, as the Black Morass Paladin cards read it (`class=Paladin`)
UNLEARN = "if trtDf0 == false then SendChatMessage('.unlearn 20216', 'SAY') return 'sb unlearn=sent' end return 'sb unlearn=kept'"


def pull_actions(root):
    """The arm, GM off, the walk in, the swing and the wait for the boss's attack line (mark a). With `root` One is rooted in reach first and his auras read (sb-caster)."""
    a = [lua(RESET, "armed: the fight's clock is set in the client when the boss's attack puts One in combat (PLAYER_REGEN_DISABLED); the emote, hit and combat-log lists start empty")] + list(GM_OFF) + [w(2)]
    if root:
        a += [SELF, w(0.5), say(".aura 23973", "FALLBACK, the caster kit: Root Self 23973 (an endless root) on One at the boss's spawn point, before any walk, so the knock cannot throw him out of the mana check's 8 yd (`Unit::KnockBackFrom` returns for a rooted unit; Divine Shield does not stop the throw: the second round's knocks hit through it) and the boss, wandering at most 5 yd from the spawn, stays in his reach"), w(0.5)]
        a += auras_read("rt", "One's auras after the root: Root Self 23973")
    a += pick_unit(BOSS) + [A({"melee": True}, "One holds melee with the boss (walks in from the stand, as a player does; it is the hold that brings him in reach; rooted, it only faces)")]
    a += [until("return trtback()", every=0.5, mx=40, c="the boss is picked and within 9.9 yd (never from beyond reach), at most 20 s"), FACE, w(1)]
    a += [lua("return 'sb swing ' .. trtswing()", "One attacks the neutral boss (a player's swing, in reach, faced)"),
          wait_for("wire", ATT, 20, after="s1", c="F24: the boss attacks One back (both worlds: the default AI attacks too), at most 20 s; its time is a"),
          mark("a"), lua(SWING_LATE, "the clock is set by the client at the pull; only if the event never came is it stamped here, late, and the line says so")]
    return a


def pull_checks(last):
    return [E(ATT, "wire", after="s1", within=40, mn=1, quote="F24: the boss attacks One (wire `attack start by 50112 on player`); both worlds, the default AI attacks too"),
            F("attack start by", "wire", anchor=ATT, plus=0, within=last, without=NOT_ATT,
              quote="Pull: no creature but the boss attacks One in a..a+%d (One's own swing, `attack start by player`, is not an attacker; a yeti that came early is named here)" % last),
            F("sb a late", "lua", after="a", within=15, quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late by the wait's polling is a late clock and the reads cannot be judged")]


def no_caster_forbids(last):
    """sb-lock: One is a Warrior, no caster (instant casts only), so the knock, Blizzard and the mana check stay silent (F14, F16, F17)."""
    return [F("spell %d by %d" % (s_, BOSS_ENTRY), "wire", anchor=ATT, plus=0, within=last,
             quote="%s: no %s from the boss in a..a+%d (a Warrior is no caster to `Unit::IsCaster`, `U:11313`, and a GM triggered cast is no cast by casting; `bsb:179-250`)" % (q, n, last))
            for s_, q, n in ((25677, "F14", "knock 25677"), (26607, "F16", "Blizzard 26607"), (10887, "F17", "Crowd Pummel 10887"))]


# ---------------------------------------------------------------------------------------------------------------------------------------- sb-lock
def card_lock():
    acts = setup_common(True) + stand()
    chk = setup_checks(True) + [stand_check(), FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: the hop to the boss, god mode, the premises, the AI class recorded, no living yeti within 30 yd, the bystander Two at his own stand 34 yd from the boss, staying and passive, a 500000 pool", acts, chk, control=True, timeout=300)

    # ---- Fight: the pull (F24) and the timed abilities, anchored on the boss's own attack line; the unlock's wire line is the anchor `u`
    a = pull_actions(False)
    a += [hold_until("trtA", 8.5, c="a+8.5"), say(".damage 163411", "FALLBACK, a+9: 20 % of the boss's 817056 hp, so the lock lasts long enough to be read (the damage is flat; the module has no damage hook)"), w(0.5)]
    a += [hold_until("trtA", 10, c="a+10")] + lread("h0", "return 'sb h0 pct=' .. trtpct() .. ' end'", "the boss's health percent at a+10 (a unit outside the party reports a percent)", wait=0.5)
    a += [hold_until("trtA", 17, c="a+17")] + lread("r17", "trtH1 = trtpct() return 'sb r17 lk=' .. trtc(trtLk, 14, 16.5) .. ' pct=' .. trtH1 .. ' end'",
                                                    "the lock emotes heard in a+14..a+16.5 and the boss's health percent at a+17", wait=0.5)
    a += boss_auras("a17", "the boss's auras at about a+17: Ice Lock 22856") + [mark("m2")]
    a += [hold_until("trtA", 21, c="a+21")] + lread("r21", "local p = trtpct() return 'sb r21 d=' .. string.format('%d', p - (trtH1 or 0)) .. ' mel=' .. trtc(trtMel, 16.5, 21) .. ' sy=' .. trtc(trtSy, 16.5, 21) .. ' end'",
                                                    "the health gained since a+17 (+1 % a second while frozen), the boss's melee lines at One and the system lines (a proof that the recorder hears) in a+16.5..a+21", wait=0.5)
    a += [mark("c0"), until("return trtfire(5)", every=0.1, mx=220,
                           c="FALLBACK, from a+21.5: Fire Blast (2136, fire, instant) at the frozen boss, one a heal tick, 0.35 s after its rise, until 5 landed hits (a triggered cast makes One no caster, `U:11305`)"),
          mark("h5"), until("return trtfire(6)", every=0.1, mx=80, c="FALLBACK: the same, until the 6th landed hit, which unlocks the boss"),
          hold_until("trtFB6", 1.5, every=0.1, mx_extra=5, c="1.5 s after the 6th hit"), mark("h6e")]
    a += lread("fb", "return trtfb()", "the Frost Reflector gain against the fire hits: exactly 6 landed hits before it, within 1.5 s of the 6th (the client's gain line is unverified: `nogain` is read tolerantly)", wait=0.5)
    a += [hold_until("trtFB6", 10.5, c="u+10.5 (u is the 6th fire hit, 0.1 s before the unlock line)")] + pick_two()
    a += boss_auras("a10", "the bystander's auras at about u+10.5: the Frost Nova root 865 (put on at u+7)") + two_place("tq", "the bystander's place after the block event")
    a += back_on_boss()
    a += [until("return trtLk[2] ~= nil and GetTime() - trtLk[2] >= 20", every=0.5, mx=140, c="the second lock's emote, then 20 s: the heal unlock (about 8 % at 1 % a second) is over and the next lock is not due")]
    a += lread("r2", "return trtl2() .. ' pct99=' .. (trtpct() >= 99 and 'ok' or 'low') .. ' ' .. trth2() .. ' end'",
               "the second lock's emote 18.5..37 s after the 6th fire hit, the boss's health percent 20 s into the second lock, and that lock's first heal tick after its emote", wait=0.5)
    a += boss_auras("a2", "the boss's auras 21 s into the second lock: no Ice Lock 22856")
    a += [hold_until("trtFB6", 54, c="u+54: the first ice block's last go- window (u+7 + 43.5) is over")]
    a += lread("rz", "return 'sb rz irr=' .. table.getn(trtIr) .. ' sen=' .. table.getn(trtSe) .. ' end'", "the \"irritated\" and \"senses\" emotes heard in the whole fight", wait=0.5)
    a += [A({"melee": False}, "the melee hold ends")]
    U = "spell 23131 by %d" % BOSS_ENTRY
    c = pull_checks(86)
    c += [
        # F1
        sp(22479, 2, 2.5, "F1: the first Frost Breath 22479 in a+2..a+4.5 (`bsb:199-207`, 3000 ms from the first update with a victim; a cone cast on the victim, the wire line is the spell go)"),
        F("spell 22479 by %d" % BOSS_ENTRY, "wire", anchor="spell 22479 by %d" % BOSS_ENTRY, plus=1, within=4.5,
          quote="F1: no second Frost Breath in 1..5.5 s after the first (`urand(6000, 16000)`, `bsb:205`); the lock only lengthens the gap"),
        E("spell 22479 by %d" % BOSS_ENTRY, "wire", anchor=ATT, plus=2, within=34, mn=2,
          quote="F1: at least two Frost Breaths in a+2..a+36 (the second after at most 16 s of unfrozen time; the frozen span, a+15 to the unlock at about a+28, is 13 s of the 34 s)"),
        # pull's hp read
        E("sb h0 pct=78 end", "lua", any_=["sb h0 pct=79 end", "sb h0 pct=80 end"], after="h0", before="h0e", mn=1, premise=True,
          quote="`.damage 163411` took the boss to 78..80 % (20 % of 817056) on both modes; otherwise the heal reads cannot be judged"),
        # F2
        sp(22856, 14, 2.5, "F2: Ice Lock 22856 on the boss itself in a+14..a+16.5 (`bsb:162-172`, 15000 ms, a self cast; the wire line is the spell go)"),
        E("sb r17 lk=1 ", "lua", after="r17", before="r17e", mn=1,
          quote="F2: the emote \"Snowball starts to rest in his cozy ice block.\" once in a+14..a+16.5 (a CHAT_MSG_MONSTER_EMOTE from the boss, `bsb:171`; benilla, unverified)"),
        aura_premise("a17"),
        E("id: 22856 ", "chat", after="a17", before="a17e", mn=1, quote="F2: the Ice Lock 22856 is on the boss at about a+17 (`.list auras`)"),
        # F4
        F("spell 22479 by %d" % BOSS_ENTRY, "wire", anchor=ATT, plus=16.5, within=4.5, quote="F4: no Frost Breath in a+16.5..a+21: a frozen boss runs no timer (`bsb:136-156`)"),
        F("melee by %d " % BOSS_ENTRY, "wire", anchor=ATT, plus=16.5, within=4.5, quote="F4: no swing of the boss on the wire (`melee by 50112`) in a+16.5..a+21: Ice Lock stuns it"),
        F("sb r21 sy=0 ", "lua", after="r21", before="r21e", premise=True, quote="the recorder heard system lines in a+16.5..a+21 (the `.list auras` reply), so a silence of the boss's melee is read, not a dead recorder"),
        E("mel=0 ", "lua", after="r21", before="r21e", mn=1, quote="F4: no \"Snowball hits you\" / \"Snowball misses you\" line in a+16.5..a+21: a frozen boss swings at no one (`bsb:136-156`; benilla, unverified)"),
        # F5
        E("sb r21 d=3 ", "lua", any_=["sb r21 d=4 ", "sb r21 d=5 "], after="r21", before="r21e", mn=1,
          quote="F5: the boss's health percent is 3 to 5 points higher at a+21 than at a+17: +1 % of the maximum every 1000 ms while frozen (`bsb:138-149`)"),
        # F7
        F(U, "wire", after="c0", before="h5", quote="F7: no Frost Reflector 23131 from the first Fire Blast to the 5th landed hit (h5, seen by the client): the lock needs 6 fire hits (`bsb:110-120`)"),
        E(U, "wire", after="h5", before="h6e", mn=1, mx=1, quote="F7: one Frost Reflector 23131 on the boss between the 5th landed hit and 1.5 s after the 6th: the 6th unlocks (`bsb:116-119`; the anchor `u`)"),
        E("sb fb n=6 g=ok end", "lua", any_=["sb fb nogain"], after="fb", before="fbe", mn=1,
          quote="F7: exactly 6 landed \"Your Fire Blast hits/crits Snowball\" lines before the \"Snowball gains Frost Reflector\" line, which comes within 1.5 s of the 6th (benilla, unverified: a client without the gain line answers nogain and the wire windows carry F7)"),
        # F19..F21
        E("spell 30094 by %d" % BOSS_ENTRY, "wire", anchor=U, plus=6, within=2.5, mn=1,
          quote="F19: Frost Nova 30094 in u+6..u+8.5 (the block event at 22 s of unfrozen fight: 15 s before the lock, 7 s after the unlock; `bsb:252-259`)"),
        E("go+ 181247", "wire", anchor=U, plus=6, within=3, mn=1, mx=1,
          quote="F21: exactly one Ice Block 181247 appears in u+6..u+9: Two's, 4 yd in front of him; none for One, the victim (`bsb:256-274`)"),
        aura_premise("a10"),
        two_place_check("tq", "the bystander still stands 25 yd or more from s0 after the block event (`.bot strategy +stay`, `+passive`); otherwise a breath could reach him, or he was within the 6 yd the block event skips, and F20, F21 cannot be judged"),
        E("id: 865 ", "chat", after="a10", before="a10e", mn=1, quote="F20: Two has the Frost Nova root 865 at about u+10.5 (`AddAura` for each non-victim player more than 6 yd away, within 50 yd, `bsb:256-264`)"),
        E("go- 181247", "wire", anchor="go+ 181247", plus=23, within=20.5, mn=1,
          quote="F21: that block goes 23..43.5 s after it came (the next interval in whole seconds, 24-42 s, `bsb:266-274`; the first run records whether the despawn reaches the client as go-)"),
        # F3, F6
        E("spell 22856 by %d" % BOSS_ENTRY, "wire", anchor=U, plus=19, within=17.5, mn=1, quote="F3: the second Ice Lock 22856 in u+19..u+36.5 (20-35 s of unfrozen fight after the unlock, `bsb:168`)"),
        E("sb l2=ok ", "lua", after="r2", before="r2e", mn=1, quote="F3: the second lock's emote comes 18.5..37 s after the 6th fire hit (the Lua clock reads the emote's own time)"),
        sp(28479, 1, 24, "F6: Mass Frostbolt 28479 in l2+1..l2+25 (a line for One and one for Two): the heal unlock when the boss is above 99 % (`bsb:142-146`; the anchor is the first Ice Lock after the fire unlock, h6e: the second)",
           mn=1, mx=2, anchor="spell 22856 by %d" % BOSS_ENTRY, after="h6e"),
        E("h2=ok ", "lua", after="r2", before="r2e", mn=1,
          quote="F5, D8, module defect 2 (the heal timer is not reset at a lock, SHEET 8.2): the FIXED behaviour: the second lock's first heal tick comes 0.9..1.9 s after its emote (a fresh 1000 ms timer); "
                "red on a C++ world until its module is built with the fix (the fire loop leaves the stale timer at 0.2..0.75 s: `h2=early`); `h2=unphased` is the loop's own miss and proves nothing"),
        E("pct99=ok ", "lua", after="r2", before="r2e", mn=1, quote="F6: the boss's health percent is 99 or more 20 s into the second lock: the heal ran to its end"),
        aura_premise("a2"),
        F("id: 22856 ", "chat", after="a2", before="a2e", quote="F6: no Ice Lock 22856 on the boss 21 s into the second lock: it unlocked"),
        # F14, F16, F17 at a non-caster
        E("sb rz irr=0 sen=0 ", "lua", after="rz", before="rze", mn=1, quote="F17: neither \"Snowball becomes irritated with mana.\" nor \"Snowball senses magicians reek of mana.\" in the whole fight: no caster within 8 yd (`bsb:209-230`; benilla, unverified)"),
    ]
    c = c[:3] + no_caster_forbids(86) + c[3:]
    fight = Step("Fight", "Fight: the pull, Frost Breath, the lock and its heal, the fire unlock, the block event, the second lock; no knock, Blizzard or mana check at a non-caster (F1-F7, F14, F16, F17, F19-F21, F24)", a, c, timeout=420)
    # module defects: item 2 is met by the Fight's `h2=ok` clause, item 1 by Kill's `eq=ok` clause (both judge the fixed behaviour)

    # ---- Kill: the respawn (K1)
    a = [lua("trtKd0 = trtDie['%s'] or 0 trtSpF0 = trtSpF trtSpF = nil trtSpR = nil trtSpT = nil trtDd = nil trtNi = nil return 'sb kill armed'" % BOSS, "armed: the dies-lines and the respawn line already heard are not this kill's (the Setup's stored delay is kept as f0)")]
    a += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, the pool is whole again before the kill (it sets health and max)"), w(1)] + pick_unit(BOSS)
    a += [mark("d"), lua(DIE_IF_ALIVE, "FALLBACK, the kill (817056 hp, the boss's health is not the subject: the timed abilities are judged first): `.die` on the boss, sent only while the living boss is the selection")] + die_wait() + [w(1)]
    a += pick_unit(BOSS) + npcinfo("n1", "FALLBACK, a GM read: the corpse's respawn line at about d+3 (`SpawnTime: Full:<delay> Remain:<left>`)")
    a += lread("sp", "return trtsp()", "the respawn delay and the time left of the corpse, in seconds", wait=0.5)
    c = [E("sb die=sent", "lua", after="d", within=3, mn=1, premise=True, quote="the `.die` went to the living boss and to no other unit; otherwise cannot judge"),
         E("npcFlags: ", "chat", after="n1", before="n1e", mn=1, premise=True, quote="the `.npc info` reply on the corpse came; otherwise its respawn line cannot be judged"),
         E("rng=ok", "lua", after="sp", before="spe", mn=1,
           quote="K1: the respawn delay and the time left both between 5 and 6 h (18000-21600 s: the module's `urand(5 h, 6 h)` on a C++ world, the spawn's own draw on a rows world; `bsb:86-96`; the format `5h12m3s` is a lab point, SHEET 7.3)"),
         E("eq=ok", "lua", after="sp", before="spe", mn=1,
           quote="K1, module defect 1 (the DRRS `if` without braces guards `SetRespawnDelay`, SHEET 8.2): the FIXED behaviour: the stored delay (Full) and the time left (Remain) are the same draw, "
                 "Full less Remain within 3 s of the time since the `.die` went out (`el`); a C++ world without the module fix stores no new delay (Full is the spawn's load-time draw, `f0`, and Remain the new draw), "
                 "so its two draws agree only by chance (the first round's 20 s apart, against 4 s elapsed, was one); red there until its module is built with the fix; the rows and the fixed module give now + the stored delay")]
    kill = Step("Kill", "Kill: the boss dies and its corpse respawns in 5 to 6 hours (K1)", a, c, timeout=120)

    # ---- Dies: exactly one dies-line (kept apart: green on both modes)
    a = lread("dk", "return 'sb dk dies=' .. ((trtDie['%s'] or 0) - (trtKd0 or 0)) .. ' end'" % BOSS, "the dies-lines of the boss since the kill was armed", wait=0.5)
    c = [E("sb dk dies=1 end", "lua", after="dk", before="dke", mn=1, quote="K1: exactly one \"Snowball dies.\" line since the kill (count the \"dies\" lines, not \"You have slain\"; benilla, unverified)")]
    dies = Step("Dies", "Dies: one \"dies\" line for the boss (K1)", a, c, timeout=60)

    # ---- Restore
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1)] + pick_unit(BOSS)
    a += lread("rs", RESPAWN_IF_DEAD, "FALLBACK, cleanup: the boss's corpse is respawned (`Respawn()` clears the saved respawn time and brings it back at its spawn point), sent only while the selection is the dead boss")
    a += [say(".go creature %d" % BOSS_GUID, "FALLBACK, cleanup: One goes to the respawned boss's spawn point, where the corpse's creature appears"), w(4), CLEAR, w(0.5)] + pick_unit(BOSS)
    a += lread("ba", "return trtunit('%s')" % BOSS, "the boss is back: alive and selected")
    a += [w(44, "the ice blocks are the boss's and outlive its death: the last one lives at most 42 s after the kill's second block event, the wait is the longest of them (a plain wait: a block is no unit to pick)")]
    a += unaura_all(FIRE_AURAS)
    a += pick_two() + [say(".unaura 865", "FALLBACK, cleanup: the bystander's root goes"), w(0.5), say(".unaura 22479", "FALLBACK, cleanup: the bystander's breath aura goes"), w(0.5),
                       say(".unaura 28479", "FALLBACK, cleanup: the bystander's Mass Frostbolt aura goes"), w(0.5), say(".unaura 30094", "FALLBACK, cleanup: the bystander's Frost Nova aura goes"), w(0.5),
                       say(".bot strategy -passive Two", "FALLBACK, cleanup: the bystander acts again (`+passive` is saved with the bot)"), w(1),
                       say(".bot strategy -stay Two", "FALLBACK, cleanup: the bystander follows again (`+stay` is saved with the bot)"), w(1),
                       say(".tele name Two Stormwind", "FALLBACK, cleanup: the bystander goes back to Stormwind, where the Setup took him from"), w(4), say(".bot remove Two", "FALLBACK, cleanup: the bystander logs out"), w(2)]
    a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') return 'sb hp restore ' .. trtHP0", "FALLBACK, cleanup: One's own health pool back (`.modify hp`, the value read in the Setup)"), w(1.5)]
    a += lread("hr", "return 'sb hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' end'", "One's pool is his own again")
    a += auras_read("ar", "One's own auras after the `.unaura`s")
    c = [E("sb rs=sent", "lua", after="rs", before="rse", mn=1, premise=True, quote="the `.respawn` went to the dead boss; otherwise the boss is not put back and cannot be judged"),
         E("sb unit=ok", "lua", after="ba", before="bae", mn=1, quote="Restore: the boss is alive again after the `.respawn`"),
         E("sb hr max=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health pool is his own again"),
         aura_premise("ar")]
    c += [F("id: %d " % s_, "chat", after="ar", before="are", quote="Restore: the aura %d is off One again (`.unaura`; `.list auras`)" % s_) for s_ in FIRE_AURAS]
    restore = Step("Restore", "Restore: the boss respawned, the ice blocks gone, One's and Two's auras and One's pool as they were, Two logged out", a, c, timeout=240)

    steps = finish(setup, [fight, kill, dies, restore])
    add("sb-lock", "Lock", "Snowball vs a non-caster with a bystander: the lock, heal, fire unlock, breath, block event, the silence of the caster abilities, and the respawn (W2, F1-F7, F14, F16, F17, F19-F21, F24, K1)",
        steps, 330, SETUP_WHY, HEADER_LOCK, {}, party=["One", "Two"])


# ---------------------------------------------------------------------------------------------------------------------------------------- sb-caster
def card_caster():
    acts = setup_common(False)
    acts += lread("cl", CLS, "the lead's class: a Paladin (a Warrior is never a caster to `Unit::IsCaster`)", wait=0.5)
    acts += lread("df0", DF0, "the lead's spellbook before the kit: Divine Favor or not (the Restore unlearns it only if the kit gave it)", wait=0.5)
    acts += [SELF, w(0.5), say(".learn 20216", "FALLBACK, the caster kit: Divine Favor 20216 (a Paladin counts as a caster to `Unit::IsCaster` only with it, `U:11305`; the lab has no Mage or Priest slot)"), w(2)]
    acts += lread("df", DF, "One's spellbook holds Divine Favor now", wait=0.5)
    acts += stand(at_spawn=True)
    chk = setup_checks(False) + [E("sb cls=Paladin end", "lua", after="cl", before="cle", mn=1, premise=True,
                                    quote="F14, F16, F17: the lead is a Paladin (`UnitClass`): `Unit::IsCaster` returns false for a Warrior before any spell test (`U:11313`), so " + ONE + ", the Human Warrior, can never be the caster; Pali leads this card"),
                                 E("sb df0=", "lua", after="df0", before="df0e", mn=1, premise=True, quote="the spellbook read before the kit answers; otherwise the Restore cannot tell what to unlearn"),
                                 E("sb df=yes", "lua", after="df", before="dfe", mn=1, premise=True,
                                    quote="Divine Favor is in One's spellbook after `.learn 20216` (SHEET 7.6: if a deprecated spell shows no entry the premise cannot be judged and the card names it)"),
                                 stand_check(at_spawn=True), FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: the hop to the boss, god mode, the premises, the AI class recorded, no living yeti within 30 yd, Pali (a Paladin) a caster by Divine Favor, a 500000 pool", acts, chk, control=True, timeout=240)

    # ---- Fight: the pull with One rooted, the knock, Blizzard, the mana check, the lock and its heal unlock, the block event for the victim alone (F2, F6, F14, F16, F17, F19, F20)
    a = pull_actions(True)
    a += [until("if trtYH or (trtA and GetTime() - trtA >= 2) then if trtSwing then AttackTarget() end return true end return false", every=0.25, mx=16,
                c="One's swings stop at the first \"You hit Snowball\" line or at a+2 (benilla has no StopAttack: AttackTarget while swinging turns the swing off; they must keep the boss above 99 %, F6)")]
    a += [hold_until("trtA", 14, c="a+14")] + lread("r14", "return 'sb r14 pct99=' .. (trtpct() >= 99 and 'ok' or 'low') .. ' end'", "the boss's health percent at about a+14: 99 or more (the lock is at a+15)", wait=0.5)
    a += [hold_until("trtA", 17, c="a+17")] + lread("r17", "return 'sb r17 irr=' .. trtc(trtIr, 2, 4.5) .. ' irrall=' .. table.getn(trtIr) .. ' se0=' .. trtc(trtSe, 0, 4.5) .. ' sen=' .. ((trtc(trtSe, 5, 13.5) >= 2 and trtc(trtSe, 5, 13.5) <= 3) and 'ok' or trtc(trtSe, 5, 13.5)) .. ' lk=' .. trtc(trtLk, 14, 16.5) .. ' end'",
                                                    "the mana check's emotes heard by their windows and the lock emote in a+14..a+16.5", wait=0.5)
    a += [hold_until("trtA", 30.5, c="a+30.5: the Nova window, the block window and Blizzard's third try (a+29) are over")]
    c = pull_checks(26)
    c += [
        aura_premise("rt"),
        E("id: 23973 ", "chat", after="rt", before="rte", mn=1, premise=True, quote="Root Self 23973 is on One before the swing (`.list auras`); otherwise a knock throws him out of the mana check's 8 yd and F14, F16, F17 cannot be judged"),
        sp(25677, 1, 2.5, "F14: the first knock 25677 in a+1..a+3.5 (`bsb:179-197`, 2000 ms; a caster on the threat list: One by Divine Favor; rooted, he is not thrown)"),
        E("spell 25677 by %d" % BOSS_ENTRY, "wire", anchor="spell 25677 by %d" % BOSS_ENTRY, plus=1.3, within=0.7, mn=1, quote="F14: the second knock 1.3..2 s after the first (every 1500 ms)"),
        E("spell 25677 by %d" % BOSS_ENTRY, "wire", anchor=ATT, plus=1, within=13.5, mn=7, mx=10, quote="F14: 7 to 10 knocks in a+1..a+14.5 (one at 2 s, then every 1.5 s)"),
        # F17
        E("sb r17 irr=1 ", "lua", after="r17", before="r17e", mn=1, quote="F17: the emote \"Snowball becomes irritated with mana.\" once in a+2..a+4.5 (the first mana check, 3 s, `bsb:209-222`; benilla, unverified)"),
        E("irrall=1 ", "lua", after="r17", before="r17e", mn=1, quote="F17: the \"irritated\" emote only the first time (every later check pummels and says \"senses\", `bsb:220`)"),
        E("se0=0 ", "lua", after="r17", before="r17e", mn=1, quote="F17: no \"Snowball senses magicians reek of mana.\" emote in a+0..a+4.5: the first mana check (3 s) only says \"irritated\" (`bsb:209-222`)"),
        E("sen=ok ", "lua", after="r17", before="r17e", mn=1, quote="F17: the emote \"Snowball senses magicians reek of mana.\" two or three times in a+5..a+13.5: the checks at a+6, a+9 and a+12 pummel and say it only when `DoCastSpellIfCan` gives CAST_OK (`bsb:211-214`), and a check during the boss's own cast (Frost Breath 22479 at a random 6-16 s, `bsb:197-200`, or a knock) is refused and lost, the timer reset to 3000 all the same (`bsb:223`)"),
        F("spell 10887 by %d" % BOSS_ENTRY, "wire", anchor=ATT, plus=0, within=4.5, quote="F17: no Crowd Pummel 10887 in a+0..a+4.5: the first mana check (3 s) only emotes (`bsb:216-220`)"),
        sp(10887, 5, 8.5, "F17: Crowd Pummel 10887 two or three times in a+5..a+13.5 (`bsb:213`, the checks at a+6, a+9, a+12, every 3000 ms): a check during the boss's own cast is refused (`DoCastSpellIfCan`) and lost, so one of the three may be missing", mn=2, mx=3),
        # F16
        sp(26607, 3, 2.5, "F16: Blizzard 26607 in a+3..a+5.5 (`bsb:232-250`, 4000 ms)"),
        sp(26607, 11, 19.5, "F16: Blizzard 26607 again in a+11..a+30.5: the 8000 ms timer tries at a+12, a+21 (a+20 plus the frozen second) and a+29; it is reset to 8000 whether the cast went out or not (`bsb:232-250`), "
           "and `DoCast` returns at once while the boss casts (`CreatureAI.cpp:356`), so a try in the update of the a+12 Crowd Pummel, a knock or a Frost Breath is lost (C++ i1-20261121-141707: a+12 lost; rows i3-20261121-142230: a+12 and a+21 lost, a+29 came): one to three come", mn=1, mx=3),
        # F2, F6
        E("sb r14 pct99=ok", "lua", after="r14", before="r14e", mn=1, premise=True, quote="the boss is at 99 % or more at about a+14 (One's swings stopped at the first hit); otherwise the heal unlock cannot be judged"),
        sp(22856, 14, 2.5, "F2: Ice Lock 22856 in a+14..a+16.5 (`bsb:162-172`, 15000 ms)"),
        E("lk=1 ", "lua", after="r17", before="r17e", mn=1, quote="F2: the lock emote \"Snowball starts to rest in his cozy ice block.\" once in a+14..a+16.5 (benilla, unverified)"),
        sp(28479, 15, 2.5, "F6: Mass Frostbolt 28479 in a+15..a+17.5: the boss is above 99 %, so the first heal tick (1 s) unlocks it (`bsb:142-146`)", mn=1, mx=2),
        # F19, F20
        sp(30094, 22, 2.5, "F19: Frost Nova 30094 in a+22..a+24.5 (22 s of unfrozen fight plus the frozen second, `bsb:252-259`)"),
        F("go+ 181247", "wire", anchor=ATT, plus=22, within=4, quote="F20: no Ice Block 181247 in a+22..a+26: One alone, the victim, is skipped (`bsb:256-264`)"),
    ]
    fight = Step("Fight", "Fight: the pull, One rooted, the knock, Blizzard, the mana check, the lock and its heal unlock, the Nova without a block for the victim (F2, F6, F14, F16, F17, F19, F20)", a, c, timeout=300)

    # ---- Frost: the 30 frost hits, the emote, Berserk and the second lock (F10, F11, F3, F12)
    a = [mark("f0"), lua("trtLC = 0 return 'sb frost armed'", "the frost loop is armed")]
    a += [until("return trtfrost()", every=0.5, mx=260,
                c="FALLBACK, from about a+31: Frostbolt (116, frost) at the boss once a second by `.cast 116 triggered` until the frost emote (at most 130 s); One stays rooted in reach"),
          mark("em", "the emote's moment, to half a second after it (a plain mark: a window from it starts here, not 2 s before)")]
    a += pick_unit(BOSS)
    a += lread("fr", "return trtfe()", "the frost emote against the landed frost hits: exactly 30 at its time, within 1.5 s of the 30th", wait=0.5)
    a += [until("return trtFE[1] ~= nil and GetTime() - trtFE[1] >= 2", every=0.25, mx=40, c="2 s after the frost emote")] + boss_auras("fa", "the boss's auras at e+2: Berserk 28498")
    a += [until("return trtFE[1] ~= nil and GetTime() - trtFE[1] >= 10.5", every=0.25, mx=60, c="10.5 s after the frost emote: the Berserk window is over")]
    a += [until("return trtLk[2] ~= nil", every=0.5, mx=90, c="the second lock's emote (due 20-37 s after the first lock at a+15)")]
    a += lread("r2", "return trtl2c() .. ' end'", "the second lock's emote comes 19.5..38 s after the first lock's (20-35 s of unfrozen fight after the first unlock, which is 1 s long)", wait=0.5)
    a += lread("rz", "return 'sb rz irr=' .. table.getn(trtIr) .. ' fe=' .. table.getn(trtFE) .. ' end'", "the \"irritated\" emotes and the frost emotes heard in the whole card", wait=0.5)
    c = [E("sb fe n30=ok d=ok end", "lua", after="fr", before="fre", mn=1,
           quote="F10: the emote \"Snowball doesn't like others throwing ice at him.\" comes within 1.5 s after the 30th \"Your Frostbolt hits/crits Snowball\" line and never before it (exactly 30 landed hits at the emote's time; the boss's own Ice Lock, frost on itself, does not count; `bsb:122-131`, `U:11382`; benilla, unverified)"),
         aura_premise("fa"),
         E("id: 28498 ", "chat", after="fa", before="fae", mn=1, quote="F11: Berserk 28498 is on the boss at e+2 (`AddAura`, `bsb:129`; `.list auras`)"),
         E("spell 28479 by %d" % BOSS_ENTRY, "wire", after="em", within=9.5, mn=3, mx=5, quote="F11: 3 to 5 Mass Frostbolts 28479 in e..e+9.5: Berserk's periodic bolt every 2 s (`st`)"),
         E("sb l2=ok", "lua", after="r2", before="r2e", mn=1, quote="F3: the second lock's emote 19.5..38 s after the first (20-35 s of unfrozen fight after the unlock, `bsb:168`)"),
         E("irr=1 fe=1 ", "lua", after="rz", before="rze", mn=1, quote="F12: one frost emote only (under Berserk frost counts nothing, `bsb:122`) and the \"irritated\" emote still once"),
         F("attack start by", "wire", after="f0", before="rz", without=NOT_ATT, quote="Pull: no creature but the boss attacks One during the frost loop (a yeti that came is named here)")]
    frost = Step("Frost", "Frost: thirty frost hits, the emote, Berserk's bolts, the second lock (F3, F10, F11, F12)", a, c, timeout=330)

    # ---- Restore
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1)] + pick_unit(BOSS)
    a += [lua(DIE_IF_ALIVE, "FALLBACK, cleanup: a living boss is killed (`.die` ends Berserk and a lock; 817056 hp), sent only while the living boss is the selection")] + die_wait() + pick_unit(BOSS)
    a += lread("rs", RESPAWN_IF_DEAD, "FALLBACK, cleanup: the boss's corpse is respawned (`Respawn()` clears the saved respawn time and brings it back at its spawn point), sent only while the selection is the dead boss")
    a += [say(".go creature %d" % BOSS_GUID, "FALLBACK, cleanup: One goes to the respawned boss's spawn point"), w(4), CLEAR, w(0.5)] + pick_unit(BOSS)
    a += lread("ba", "return trtunit('%s')" % BOSS, "the boss is back: alive and selected")
    a += [SELF, w(0.5), say(".unaura 23973", "FALLBACK, cleanup: the root goes (the kit's)"), w(0.5), lua(UNLEARN, "FALLBACK, cleanup: Divine Favor goes if the kit gave it (`.unlearn 20216`, sent only when the Setup's read found no Divine Favor)"), w(2)]
    a += unaura_all([28479, 30094, 22479, 865])
    a += lread("dg", DFG, "the lead's spellbook after the unlearn: as the Setup found it", wait=0.5)
    a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') return 'sb hp restore ' .. trtHP0", "FALLBACK, cleanup: One's own health pool back (`.modify hp`, the value read in the Setup)"), w(1.5)]
    a += lread("hr", "return 'sb hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' end'", "One's pool is his own again")
    a += auras_read("ar", "One's own auras after the `.unaura`s")
    c = [E("sb rs=sent", "lua", after="rs", before="rse", mn=1, premise=True, quote="the `.respawn` went to the dead boss; otherwise the boss is not put back and cannot be judged"),
         E("sb unit=ok", "lua", after="ba", before="bae", mn=1, quote="Restore: the boss is alive again after the `.respawn`"),
         E("sb dg=ok end", "lua", after="dg", before="dge", mn=1, quote="Restore: the lead's spellbook holds Divine Favor exactly as before the kit (`.unlearn 20216` when the kit gave it)"),
         E("sb hr max=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health pool is his own again"),
         aura_premise("ar")]
    c += [F("id: %d " % s_, "chat", after="ar", before="are", quote="Restore: the aura %d is off One again (`.unaura`; `.list auras`)" % s_) for s_ in (23973, 28479, 30094, 22479, 865)]
    restore = Step("Restore", "Restore: the boss respawned, the root and Divine Favor off One, his pool as it was", a, c, timeout=200)

    steps = finish(setup, [fight, frost, restore])
    add("sb-caster", "Caster", "Snowball vs a caster: the knock, Blizzard, the mana check, the lock and its heal unlock, the block event skipping the victim, the frost count and Berserk (W2, F2, F3, F6, F10, F11, F14, F16, F17, F19, F20)",
        steps, 330, SETUP_WHY, HEADER_CASTER, {}, party=["Pali"])


SETUP_WHY = ("the fixed cost of the run: no player way into map 813 exists, so the hop to the boss, the premises, the AI read, the yetis within 30 yd killed (GM on), the boss's spot, the pool and the hop to a stand "
             "3 yd east of the boss (and, in sb-lock, a bystander bot logged in, summoned to a stand of his own and told to stay, passive)")
TRASH = ("n/a", "the Abominable Snow Yetis (hostile, they pull a level 60 from about 23 yd) within 30 yd of the boss's spot are killed by the Setup, GM on, as a FALLBACK (one in the first round, 20 yd south of the boss): "
         "the vale has no player way in; every other yeti walked 31 yd or more from the fight's stand in the first round's four runs; the Pull's forbid names any other attacker, so a yeti that came is named, not cleared")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-wboss-snowball loaded: the boss's script) and on a rows world (rows run: i3 / w1, the module not loaded). The world picks the mode; the card neither cleans nor switches it, "
    "and the AI read (`mark(\"ai\")`) records the boss's class as the world proof (W2). `depends` holds the module, the rows update that gives the boss its abilities (20261118800000, ids 5502301-5502369), the rows delta 20261118830000 (the mana check's miss without a console line: data_flags 8 -> 24 on step 0 of 5502315 and 5502316), the rows delta 20261118940000 and the harness crate. "
    "Quote keys: W / F / K / S / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; R1 = the rows package (update 20261118800000). "
    "Setup is the shortest legal way to the subject: no player way into map 813 exists (the teleporter Frosty is unspawned), so a GM hop to the boss, god mode, the premises, the AI read, the yetis within 30 yd killed, the pool and a hop to a stand 3 yd east of the boss; "
    "`.gm off` opens the Fight, and the walk in, the pull, the swing and the fight are a player's. "
    "The client's emote, combat-log and \"dies\" texts and the `.npc info` respawn line are benilla's and unverified until a first run records them, so every text is a tolerant substring or a server read. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not). "
    "Every window hangs on the boss's own attack line (`anchor_on`), on an anchor line that is read and never waited for (the unlock's `spell 23131`, the second lock's `spell 22856`), or on a mark set inside its own step; the one `wait_for` is the pull's `attack start by 50112 on player`, which both modes produce (the default AI attacks back too). "
    "The Lua clock of the fight is stamped by PLAYER_REGEN_DISABLED in the watcher, never after a wire `wait_for`. "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

COMMON_TAIL = [
    "NOT WITH the other Snowball card, nor with any card that fights the boss (guid 2573642; no other exists): the boss is unique, and each card kills or locks it. Neither card changes world-wide state (no event clock, overlay, time, restart or module switch), "
    "so neither needs its world alone, and no `RUN WITH` line applies. ",
    "FALLBACKs: the hop, god mode, the yeti kills, the `.go xyz` hops, the `.modify hp 500000`, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`), the casts and `.damage` where named, the kill by `.die` (817056 hp, the boss's health is not the subject), and the clean-up. "
    "The walk in, the pull, the swing and the fight are One's own, GM off; the melee hold walks him in from the stand and keeps him in reach, and the swing starts once, only within 9.9 yd. Every read of his own auras selects him (`TargetUnit('player')`) and then the boss again. ",
    "KNOWN FAILS: none: the rows package (ids 5502301-5502369, update 20261118800000) is applied, so every step is judged on both modes and `expect_fail` is empty. The rows equal the C++ as fixed (the module fix of items 1 and 2 is on the line with them); the two differences the module's README names (the 1 % heal's rounding to whole hit points, the ice block's height) are read by no clause. A rows world without that update fails the Fight and Frost steps (a plain melee AI). A C++ world whose module is built without the fix shows items 1 and 2 red (below); that is the module's defect, not an `expect_fail`. ",
    "OPEN DIFFERENCES THE CORE MUST CLOSE (named open, never accepted): D2 (does a respawn draw the delay again: both lie in 5-6 h, K1's range holds on both), D3 (the frost count's feeder: any caster but the boss on the C++, a player or a player's pet on R1; they differ only for a frost spell from another creature, none at the spot), "
    "D4 (the block's interval and lifetime as whole seconds: judged with windows that hold the C++'s range exactly), D5 (the block's owner), D6 and D7 (the victim test and the 50 yd search; equal on the flat ground with one victim). D8 (the first heal tick of a later lock) is the module's own defect, item 2: the module fix closes it and the rows copy the fix. ",
    "MODULE DEFECTS (SHEET 8.2): item 1 (the DRRS `if` without braces guards `SetRespawnDelay`): judged as the FIXED behaviour where a step meets it; item 2 (the heal timer is not reset at a lock): judged as the FIXED behaviour in sb-lock's Fight. Items 3-9 are notes read by no step. ",
]

HEADER_LOCK = [
    "Lead faction: One (Alliance): the boss is faction 7, neutral to both factions: no faction branch exists in the module, so One leads and no Horde card is built. "
    "Measures W2, F1-F7, F14, F16, F17 (none at a non-caster), F19-F21, F24 and K1 (SHEET 5.1: Setup; Fight with the Pull in it; Kill; Dies; Restore). Two is the bystander the block event needs: a bot, left ungrouped, god mode on, at his own stand 34 yd south-east of the boss's spawn (a floor-table point, beyond the reach of the Frost Breath cone, whose damage breaks the block event's root), held there by `.bot strategy +stay` and `+passive` "
    "(a following bot walks into melee and is within the 6 yd the block event skips, `GetDistance2d` less both bounding radii), his place read by `.gps` in the Setup and after the block event. ",
    "THE TIMELINE (a = the boss's attack line; C++ timers count unfrozen time from the first update with a victim): breath at a+3; `.damage 163411` at a+9; the lock at a+15; the heal +1 % a second; Fire Blasts from a+21.5, one a heal tick 0.35 s after the client sees its rise, the 6th landed hit at about a+27 unlocks (Frost Reflector, the anchor `u`); "
    "the block event 22 s of unfrozen fight in, so at u+7 (Frost Nova, Two rooted, one Ice Block by Two); the second lock 20-35 s after the unlock, the heal unlock about 8 s later (Mass Frostbolt); the kill at about u+54. "
    "Each timer's window is a+T-1 .. a+T+1.5; the 1.5 s upper edge also holds a rows spell-list tick of 1.25-1.35 s. The second breath is judged by bounds (a window cannot subtract the frozen span): none in 1..5.5 s after the first, two in a+2..a+36. ",
    "MODULE DEFECTS, the steps that meet them: item 1 is met by Kill's `eq=ok` clause (the stored delay and the time left are one draw): the FIXED behaviour, red on a C++ world until its module is built with the fix, green on rows; not an `expect_fail`. The clause asks that Full less Remain is the time since the `.die` (within 3 s), not that the two lie within 90 s: two unfixed draws of 5-6 h fall within 90 s of each other by chance (the first round's C++ run did, 20 s apart). "
    "Item 2 (the heal timer is not reset at a lock) is met by the Fight's `h2=ok` clause: the fire unlock leaves the timer at what was left of a heal second, and the loop casts so that this is 0.2 to 0.75 s, "
    "so on the C++ the second lock's first heal tick comes that soon after its emote; the clause asks for the FIXED 0.9 to 1.9 s: red on a C++ world until its module is built with the fix, not an `expect_fail` there; green on rows (the rows reset the heal timer at a lock, as the fixed module). ",
    "WHAT THE CARD LEAVES AND HOW THE RESTORE PUTS IT BACK: the boss (killed by `.die`: its corpse is respawned by `.respawn` and appears at its spawn point; the delay of 5-6 h it saved is cleared by `Respawn()`; the delay on the live object is the spawn's own until the next restart), "
    "the ice blocks (the boss's, up to 42 s each, two block events: the Restore waits 44 s after the kill), Two's root and auras (`.unaura`), his saved `+stay` and `+passive` (`.bot strategy -passive`, `-stay`) and Two himself (sent back to Stormwind, `.bot remove Two`), One's pool (`.modify hp` to the value read in the Setup), One's auras. "
    "The yeti killed by the Setup returns after 300 s by itself. What stays: god mode (every card keeps it) and One's place at the boss's spawn point. ",
    "SHEET POINTS NOT FOLLOWED: (1) the Pull and the Fight are one step, because a window counted from the boss's attack line cannot be read from a mark another step set; (2) the Dies check is a step of its own, outside the `expect_fail`s; "
    "(3) the emotes (F2, F17) and the melee lines (F4) are read by the Lua recorder's counts, not by a chat forbid ending on a `.gps` probe: a recorder heard in the same window (system lines, premise) proves its silence; F4 is also a wire forbid on `melee by 50112`; "
    "(4) the second lock is read by the Lua clock (6th fire hit to the emote, 18.5-37 s) and a wire anchor on the unlock line; (5) no `.god off` in the Restore (the linter refuses it outside a card about One's death). ",
] + COMMON_TAIL + [
    "Not played (SHEET section 3): F8 (a second fire unlock), F22, F23 (a GM bystander), W1, W3, K6. About 5 to 6 min. Lab risks: the yeti loop's picks (a pick by name takes the nearest unit, a corpse too: a living yeti behind the nearest corpse is not seen, and the Pull's forbid names it); the bot's own moves (the place reads name a bot that left his stand); the client's per-frame health samples (OnUpdate) that phase the fire loop.",
]

HEADER_CASTER = [
    "Lead faction: Pali (Alliance, the Human Paladin lead): the boss is faction 7, neutral to both factions: no faction branch exists in the module, so an Alliance lead and no Horde card. "
    "Pali leads, not " + ONE + ": " + ONE + " is a Human Warrior, and `Unit::IsCaster` returns false for a Warrior before any spell test (`U:11313`), so the first round's C++ run with " + ONE + " had no knock, no Blizzard and no mana check; a Paladin is a caster with Divine Favor (`U:11324`). "
    "Measures W2, F2, F3, F6, F10-F12, F14, F16, F17, F19, F20 (no block at the victim) (SHEET 5.1: Setup; Fight with the Pull in it; Frost; Restore). One alone is a caster by `.learn 20216` (FALLBACK) and stays in the mana check's 8 yd rooted by Root Self `.aura 23973` (FALLBACK, once, in reach before the swing): `Unit::KnockBackFrom` returns for a rooted unit, and Divine Shield did not stop the throw (the second round's knocks hit through it, threw One out of the 8 yd and towards the yetis). God mode and the 500000 pool carry the knocks', Blizzard's and the Pummels' damage. ",
    "THE TIMELINE (a = the boss's attack line): knock from a+2 every 1.5 s; the mana check at a+3 (\"irritated\"), then a+6, a+9, a+12 (Crowd Pummel and \"senses\"); Blizzard at a+4, a+12 and a+21 (the timer is reset whether the cast went or not: a try in the update of a Crowd Pummel or a knock is lost); the lock at a+15, unlocked by its first heal tick (the boss is above 99 %: Mass Frostbolt at a+16); "
    "Frost Nova at a+23. One's swings stop at the first hit or a+2 (AttackTarget while swinging turns the swing off: benilla has no StopAttack), so the boss stays above 99 %. The Frost step casts Frostbolt once a second from about a+31 (after Blizzard's third try, a+29) until the frost emote (the 30th landed hit); the second lock falls inside the loop and its self-cast Ice Lock does not count. ",
    "MODULE DEFECTS, the steps that meet them: none. Item 1 (the respawn draw) is met by no step of this card (the kill is sb-lock's K1). Item 2 (the heal timer is not reset at a lock) cannot show here: the first lock ends by its own heal tick, which sets the timer to 1000, so the second lock starts with a fresh timer (sb-lock's Fight judges it). ",
    "WHAT THE CARD LEAVES AND HOW THE RESTORE PUTS IT BACK: the boss (the Restore kills it if it lives, which ends Berserk and a lock, then `.respawn` brings it back at its spawn point; the 5-6 h delay its death saved is cleared), the root (`.unaura 23973`), "
    "Divine Favor (`.unlearn 20216`, only if the Setup's read found none), One's pool (`.modify hp`) and any aura of the boss's on him. The yeti killed by the Setup returns after 300 s by itself. What stays: god mode and One's place at the boss's spawn point. ",
    "SHEET POINTS NOT FOLLOWED: (1) the Pull and the Fight are one step (a window counted from the boss's attack line is cut at that step's end); (2) the frost cast is a Lua loop's own (the boss picked again when it is not the selection), so the Frost step's mark `em` is the emote's moment to half a second and Berserk's window hangs on it; (3) the emotes are read by the Lua recorder's counts; (4) the second lock is read by the Lua clock (first lock's emote to the second, 19.5-38 s); "
    "(5) no `.god off` in the Restore. ",
] + COMMON_TAIL + [
    "Not played (SHEET section 3): F8, F15, F22, F23, W1, W3, K6. About 5 min. Lab risks: the benilla spellbook lists a deprecated spell or not (the Setup premise names it), a root that a later aura of the boss's breaks (the Fight's aura read shows it only at the start; a thrown One shows as a yeti or a missed mana check), the chat log holding the frost emote, and a third lock's Mass Frostbolt inside Berserk's window (F11 allows one).",
]

CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, party=("One",)):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.header, self.expect_fail, self.party = setup_why, header, expect_fail, list(party)
        self.trash, self.trash_why = TRASH
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, header, expect_fail, party=("One",)):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, header, expect_fail, party))


def render(c):
    text = render_one(c)
    lead = c.party[0]
    if lead != "One":
        # no action names the lead by name (his own reads select him by `TargetUnit('player')`), so every whole-word One of the text is the lead
        assert not re.search(r'(say|lua) = "(?:[^"\\]|\\.)*\bOne\b', text), c.cid
        text = re.sub(r"\bOne\b", lead, text)
    return text.replace(ONE, "One")


def render_one(c):
    L = []
    L.append("# GENERATED by test-cases/Snowball/sb_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Snowball/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-wboss-snowball loaded. Rows run: i3 / w1, the world with the module not loaded.")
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
    L.append("[needs]")
    L.append("map = 813")
    L.append("instanced = false")
    L.append('module = "mod-wboss-snowball"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = %s" % ("true" if c.cid == "sb-lock" else "false"))
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "sb"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Snowball"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-wboss-snowball/",')
    L.append("]")
    L.append('dungeon = "Snowball"')
    L.append("depends = [")
    for d in ["core:modules/mod-wboss-snowball/", "core:sql/database_updates/world/20261118800000_world.sql", "core:sql/database_updates/world/20261118830000_world.sql", "core:sql/database_updates/world/20261118940000_world.sql", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = [%s]" % ", ".join('"%s"' % p for p in c.party))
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
    card_lock()
    card_caster()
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
