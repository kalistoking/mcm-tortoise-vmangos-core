import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Pompa/po_cards.py"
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


# ==== the floor table: the one literal teleport (the stand 40 yd south of Zorbin Fandazzle) takes its z from the server's floor
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "po_floor.tsv"), "test-cases/Pompa/po_cards.py", check=CHECK_ONLY)

# ==== Pompa pieces
BOSS, BOSS_ENTRY = "Avatar of Pompa", 50055
ZORBIN_GUID = 50014
ZORBIN_AT = (-4378.62, 2327.33)  # the spawn row of guid 50014 (entry 14637, map 1): the live spot is read by `.gps` after the hop
STAND_XY = (-4378.62, 2287.33)  # 40 yd south of Zorbin, on land (the coast and the sea lie north of him: terrain 7.1 at the stand, below 0 at 40 yd north)
STAND_GO = FLOOR.go(1, STAND_XY[0], STAND_XY[1], 7.1, "the stand, 40 yd south of Zorbin Fandazzle")
STAND_Z = float(STAND_GO.split()[4])
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_BOSS = ("boss_avatar_of_pompaAI", ROWS_AI)
ATT = "attack start by %d on player" % BOSS_ENTRY
SPELLS = {"cleave": 16044, "clap": 8078, "nova": 23858, "smite": 20696, "soul": 21054}
HIT_SPELL = 8078  # the only aura of the boss that stays on One (Thunderclap's slow)

# the worn-item kit: (the equipment slot as the client counts it, 1-19; the item) in the order tried. Cloth, shirts, rings, a necklace, a cloak and a tabard: white or grey,
# not bound, level 1, no class, race, skill or reputation need, no max count (checked in sql/base/tw_world_item_template.sql), so any class wears them at level 60
KIT = [(4, 38), (19, 5976), (2, 9333), (11, 7338), (12, 7339), (16, 1372), (5, 193), (7, 39), (8, 40), (10, 711)]
KIT_LUA = "{ " + ", ".join("{ %d, %d }" % k for k in KIT) + " }"

# The Soul step's kill: One's pool goes to 2000 in the client, 0.7 s after each melee blow of the boss (1800 ms base attack time), so the next
# blow kills him. 2000 is above every instant spell of the boss (Holy Nova 875-1125, a crit 1688; Thunderclap 24-26) and below its melee
# (2491 and more in every run) and Cleave (an on-next-swing spell, kept apart from the generic spells, so Capture Soul still comes after it).
# Holy Smite (1350-1650, a crit up to 2475) has a 1.5 s cast: its "begins to cast" line puts the pool back to 500000 and no drop is sent while
# one may be casting. A GM line acts on the selection, and the death poll keeps the boss selected: each send selects One first, sends on the
# next frame and picks the boss again on the frame after (trtKq; the poll leaves the selection alone while one is queued).
KILL_LUA = (
    "trtKA = true trtKm = nil trtKsp = nil trtKn = nil trtKlow = false trtKs = 0 trtKe = false trtKfb = false trtK0 = GetTime() trtKc = 0 trtKq = nil "
    "function trtkq(v) trtKq = { v = v, ph = 0, t = GetTime() } end "
    "if not trtKF then trtKF = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS', 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_MISSES', 'CHAT_MSG_SPELL_CREATURE_VS_SELF_DAMAGE', "
    "'CHAT_MSG_SPELL_CREATURE_VS_SELF_BUFFS', 'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_DAMAGE', 'CHAT_MSG_SPELL_CREATURE_VS_CREATURE_BUFFS' }) do trtKF:RegisterEvent(e) end "
    "trtKF:SetScript('OnEvent', function() if not trtKA then return end local m = tostring(arg1) if not string.find(m, '" + BOSS + "', 1, true) then return end "
    "local t = GetTime() "
    "if event == 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS' then trtKe = true trtKm = t trtKn = t + 0.7 "
    "elseif event == 'CHAT_MSG_COMBAT_CREATURE_VS_SELF_MISSES' then trtKe = true trtKn = t + 0.7 "
    "elseif string.find(m, 'begins to cast', 1, true) then trtKc = t if trtKlow and UnitHealth('player') > 0 then trtkq(500000) trtKlow = false end "
    "elseif string.find(m, 'Cleave', 1, true) then trtKe = true trtKm = t trtKn = t + 0.7 "
    "elseif string.find(m, ' hits you', 1, true) or string.find(m, ' crits you', 1, true) then trtKsp = t end end) "
    "trtKF:SetScript('OnUpdate', function() local t = GetTime() "
    "if trtKq then local q = trtKq "
    "if q.ph == 0 then TargetUnit('player') q.ph = 1 q.t = t "
    "elseif q.ph == 1 and t - q.t >= 0.15 then SendChatMessage('.modify hp ' .. q.v, 'SAY') q.ph = 2 q.t = t "
    "elseif q.ph == 2 and t - q.t >= 0.15 then TargetByName('" + BOSS + "', true) trtKq = nil end return end "
    "if not trtKA then return end "
    "if trtKn and t >= trtKn then trtKn = nil if UnitHealth('player') > 0 and not trtKlow and t - trtKc > 2.2 then trtkq(2000) trtKlow = true trtKs = trtKs + 1 end end "
    "if not trtKe and not trtKfb and t - trtK0 > 4 then trtKfb = true trtKlow = true trtkq(2000) end end) end "
    "return 'po kill armed'")

LUA_PO = (
    "trtDie = {} trtYl = {} trtGX = nil trtGY = nil trtGZ = nil trtNi = nil trtAi = nil trtSwing = nil trtA = nil trtB = nil trtK = nil trtD = nil "
    "trtHd = nil trtH0 = nil trtN0 = 0 trtFc = 0 trtKd0 = 0 trtArmA = false trtArmB = false "
    "trtR = nil trtRise = nil trtRt = nil trtRs = 0 trtMv = {} trtMvBad = {} trtMvLost = 0 trtMvFull = false "
    "trtKit = {} trtKp = nil trtKi = 0 trtKw = 0 trtKt = 0 trtE0 = 0 trtKc = " + KIT_LUA + " "
    # the record: the boss's yells (the time, the key who / beh, the chat event: a say or an emote is counted apart from a yell), the `.gps` parse,
    # the replies of `.npc info` and `.npc aiinfo` by their first field, the "X dies." lines by name, and the player's auto-attack state
    # (PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT: AttackTarget() toggles it, so trtswing() starts it only when it is off).
    # The pulls' clocks: PLAYER_REGEN_DISABLED (One's first blow puts him in combat in the same server call as the boss's attack start)
    # sets trtA (the Fight) or trtB (the Rematch) on its first fire after that step arms it
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'PLAYER_REGEN_DISABLED' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false "
    "elseif event == 'PLAYER_REGEN_DISABLED' then if trtArmA and not trtA then trtA = GetTime() trtArmA = false end "
    "if trtArmB and not trtB then trtB = GetTime() trtArmB = false end else "
    "local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(m, '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 end "
    "else local k = nil if string.find(m, 'challenge the powerful Pompa', 1, true) then k = 'who' elseif string.find(m, 'power of Pompa', 1, true) then k = 'beh' end "
    "if k then table.insert(trtYl, { GetTime(), k, event }) end end end end) end "
    "trtDie = {} trtYl = {} return 'po watch' end "
    # the yells of key k heard between lo and hi seconds after the clock `base` (nil base: none), as yells and as other chat events
    "function trty(tag, k, base, lo, hi) local n = 0 local o = 0 if base then for i = 1, table.getn(trtYl) do local y = trtYl[i] if y[2] == k then local d = y[1] - base "
    "if d >= lo and d <= hi then if y[3] == 'CHAT_MSG_MONSTER_YELL' then n = n + 1 else o = o + 1 end end end end end "
    "return 'po ' .. tag .. ' ' .. k .. '=' .. n .. ' other=' .. o .. ' end' end "
    # the yells of key k heard so far, as yells
    "function trtyt(tag, k) local n = 0 for i = 1, table.getn(trtYl) do local y = trtYl[i] if y[2] == k and y[3] == 'CHAT_MSG_MONSTER_YELL' then n = n + 1 end end "
    "return 'po ' .. tag .. ' ' .. k .. '=' .. n .. ' end' end "
    # a unit as the lead sees it: the selected unit is the name, alive, in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'po unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'po unit=dead' end return 'po unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    "function trtgone(n) if UnitExists('target') and UnitName('target') == n then return 'po gone=no' end return 'po gone=yes' end "
    # the swing: started once and only in reach (9.9 yd), never toggled off
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    # one tick that puts the lead back on the boss after a read on himself: the boss picked by name and in reach (the face and the swing follow)
    "function trtback() if UnitName('target') ~= '" + BOSS + "' or UnitHealth('target') <= 0 then TargetByName('" + BOSS + "', true) return false end "
    "if CheckInteractDistance('target', 3) then return true end return false end "
    # the items: the 16 backpack slots (the client's bag 0, slots 1-16 = the server's 23-38) and the 19 equipment slots (the client's 1-19 = the server's 0-18)
    "function trtbp() local n = 0 for i = 1, 16 do if GetContainerItemLink(0, i) then n = n + 1 end end return n end "
    "function trteq() local n = 0 for i = 1, 19 do if GetInventoryItemLink('player', i) then n = n + 1 end end return n end "
    # the kit: one step per tick. An item is added only for an empty slot, sent by `.additem`, found in a bag, worn by UseContainerItem (a pick and AutoEquipCursorItem
    # after three tries), and its id kept (trtKit) for the Restore; the next is added only when that one is worn (or given up after 4 s), so the backpack never holds two of them
    "function trtkitw(id) for i = 1, 19 do local l = GetInventoryItemLink('player', i) if l and string.find(l, 'item:' .. id .. ':', 1, true) then return i end end return nil end "
    "function trtkitbag(id) for b = 0, 4 do local ns = GetContainerNumSlots(b) or 0 for s = 1, ns do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then return b, s end end end return nil end "
    "function trtkit() if CursorHasItem() then ClearCursor() return false end "
    "if trtKp then if trtkitw(trtKp) then trtKp = nil return false end local b, s = trtkitbag(trtKp) "
    "if b then trtKt = trtKt + 1 if trtKt <= 3 then UseContainerItem(b, s) else PickupContainerItem(b, s) AutoEquipCursorItem() end if trtKt >= 8 then trtKp = nil end return false end "
    "trtKw = trtKw + 1 if trtKw >= 8 then trtKp = nil end return false end "
    "if trteq() >= 10 then return true end "
    "while trtKi < table.getn(trtKc) do trtKi = trtKi + 1 local c = trtKc[trtKi] "
    "if not GetInventoryItemLink('player', c[1]) and not trtkitw(c[2]) then "
    "SendChatMessage('.additem ' .. c[2], 'SAY') table.insert(trtKit, c[2]) trtKp = c[2] trtKw = 0 trtKt = 0 return false end end "
    "return true end "
    # the Restore of the kit: the last added item first, taken from the slot it is worn in (else from a bag) and destroyed; only the ids this card added
    "function trtkitb() if CursorHasItem() then ClearCursor() return false end local n = table.getn(trtKit) if n == 0 then return true end local id = trtKit[n] "
    "local i = trtkitw(id) if i then PickupInventoryItem(i) DeleteCursorItem() return false end "
    "local b, s = trtkitbag(id) if b then PickupContainerItem(b, s) DeleteCursorItem() return false end table.remove(trtKit) return false end "
    # the gate's side of the card: backpack items beyond nine are moved, one per tick, into free slots of the bags 1-4, as a player moves them;
    # every move is kept (from, bag, slot) for the Restore; a drop the bag refuses (a quiver) puts the item back and that bag is skipped
    "function trtmvused(b, s) for i = 1, table.getn(trtMv) do local m = trtMv[i] if m[2] == b and m[3] == s then return true end end return false end "
    "function trtmvfrom(i) for k = 1, table.getn(trtMv) do if trtMv[k][1] == i then return true end end return false end "
    "function trtmvo() if CursorHasItem() then ClearCursor() local n = table.getn(trtMv) if n > 0 then trtMvBad[trtMv[n][2]] = true table.remove(trtMv) end return false end "
    "if trtbp() <= 9 then return true end local si = nil for i = 16, 1, -1 do if GetContainerItemLink(0, i) and not trtmvfrom(i) then "
    "local _, _, lk = GetContainerItemInfo(0, i) if not lk then si = i break end end end if not si then return false end "
    "for b = 1, 4 do if not trtMvBad[b] then local ns = GetContainerNumSlots(b) or 0 for s = 1, ns do if not GetContainerItemLink(b, s) and not trtmvused(b, s) then "
    "PickupContainerItem(0, si) PickupContainerItem(b, s) table.insert(trtMv, { si, b, s }) return false end end end end trtMvFull = true return true end "
    # the Restore: the moves undone, last first; an item whose old backpack slot is taken is left in its bag and counted
    "function trtmvb() if CursorHasItem() then ClearCursor() return false end local n = table.getn(trtMv) if n == 0 then return true end "
    "local m = trtMv[n] local _, _, lk = GetContainerItemInfo(m[2], m[3]) if lk then return false end "
    "if GetContainerItemLink(0, m[1]) or not GetContainerItemLink(m[2], m[3]) then trtMvLost = trtMvLost + 1 table.remove(trtMv) return false end "
    "PickupContainerItem(m[2], m[3]) PickupContainerItem(0, m[1]) table.remove(trtMv) return false end "
    # the boss's health in per cent of its maximum, read only while the boss is the selection (the fields may come as raw values or as per cent: the ratio is the same)
    "function trtbr() if UnitExists('target') and UnitName('target') == '" + BOSS + "' and UnitHealth('target') > 0 and (UnitHealthMax('target') or 0) > 0 then "
    "return 100 * UnitHealth('target') / UnitHealthMax('target') end return nil end "
    # K1: one sample of the boss's health; the first rise of 5 points or more between two samples (0.1 s apart) is the heal, kept with its time
    "function trtk1t() local r = trtbr() if not r then return false end if trtR and not trtRise and r - trtR >= 5 then trtRise = r - trtR trtRt = GetTime() end trtR = r return true end "
    # K1: the read: 12 to 22 points (70000 of 512000 is 13.7, a crit 20.5) or 45 to 56 (the heal and one regeneration tick of a third in the same sample), in d-0.5..d+1.5
    "function trtk1() local f = function(x) if x then return string.format('%.1f', x) end return 'nil' end "
    "if not trtD or not trtH0 or trtRs < 5 then return 'po k1 read=no h0=' .. f(trtH0) .. ' rs=' .. trtRs .. ' end' end "
    "local ok = 'no' local dt = nil if trtRise then dt = trtRt - trtD if dt >= -0.5 and dt <= 1.5 and ((trtRise >= 12 and trtRise <= 22) or (trtRise >= 45 and trtRise <= 56)) then ok = 'yes' end end "
    "return 'po k1 read=yes ok=' .. ok .. ' h0=' .. f(trtH0) .. ' rise=' .. f(trtRise) .. ' dt=' .. f(dt) .. ' last=' .. f(trtR) .. ' rs=' .. trtRs .. ' end' end "
    "return 'po helpers'")

GM_OFF = [say(".gm off", "One is a player again: the pull, the swing and the fight are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.list auras`, `.unaura`, `.modify hp`, `.revive` and `.gps` take the server's selection, One")
CLEAR = lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var` (a clock global; never reached while it is nil, then the maximum ends the hold)."""
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log. A `.gps` read before the
    window's end mark puts one there; One selects himself first (`.gps` reads the selection); a plain wait, not a wait_for: a missing
    reply leaves the forbids cannot judge instead of stopping the run. Returns the actions; the window ends on the mark `mk`."""
    return [SELF, w(0.5), say(".gps", GPS), w(2), mark(mk)]


def gps_read(tag, tx, ty, hi, what):
    """One's own place by `.gps` (self-pick first) and its distance from (tx, ty): `po <tag> ok=yes` within `hi` yd."""
    return [SELF, w(0.5), lua("trtGX = nil trtGY = nil trtGZ = nil return 'po %s armed'" % tag), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5),
            lua("if not trtGX then return 'po %s ok=no noread' end local d = math.sqrt((trtGX - %g) ^ 2 + (trtGY - %g) ^ 2) "
                "if d <= %g then return 'po %s ok=yes d=' .. string.format('%%.1f', d) end return 'po %s ok=no d=' .. string.format('%%.1f', d)"
                % (tag, tx, ty, hi, tag, tag), "the distance of One's place from (%g, %g)" % (tx, ty)), w(1), mark(tag + "e")]


def aiinfo_read(what, tag="ai"):
    """`.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation, waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtAi = nil return 'po ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, row_note, tag="ai"):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI) or %s (the rows world: %s); neither, and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def npcinfo(tag, c):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtNi = nil return 'po ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def auras_read(tag, what):
    """One's own auras by `.list auras` (self-pick first): marks `tag` .. `tag`e."""
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


FACE = A({"face": "target"}, "a player turns to the unit he has selected before he swings")


def face_swing(wait):
    """Face the boss first (the pick is made, the hold is on), wait for the turn, then start the swing: a swing before the turn is refused."""
    return [FACE, w(wait), lua("return 'po swing ' .. trtswing()", "the swing starts once, after the turn, in reach")]


def back_on_boss(c="the lead is on the boss again, faced, and the swing starts in reach (a read on himself dropped both)"):
    return [until("return trtback()", every=0.5, mx=12, c=c)] + face_swing(0.5)


def aura_premise(tag):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on One answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged")


def unaura_all():
    return [SELF, w(0.5), say(".unaura %d" % HIT_SPELL, "FALLBACK: the aura %d goes (One has it only by this card's fight)" % HIT_SPELL), w(0.5)]


def wire_start(spell, plus, within, quote, mn=1, mx=None):
    return E("start %d by %d" % (spell, BOSS_ENTRY), "wire", anchor=ATT, plus=plus, within=within, mn=mn, mx=mx, quote=quote)


def wire_next(spell, plus, within, quote):
    first = "start %d by %d" % (spell, BOSS_ENTRY)
    return E(first, "wire", anchor=first, plus=plus, within=within, mn=1, quote=quote)


# ---------------------------------------------------------------------------------------------------------------------------------------- po-avatar
def card_avatar():
    # ---- Setup: the hop to Zorbin, the stand, the premises, the items, the summon, GM off, F12
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_PO, "the card's Lua helpers: the record of the yells, the `.gps` parse, the replies of `.npc info` and `.npc aiinfo`, the \"dies\" lines, the swing, the item counts, the heal read"),
            lua("trtHP0 = UnitHealthMax('player') return trtwatch() .. ' hp0=' .. trtHP0", "the record is armed; One's own health pool is kept for the Restore"),
            say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp)"), w(1),
            say(".go creature %d" % ZORBIN_GUID, "FALLBACK, setup: the hop to Zorbin Fandazzle, the landmark of the summon spot (no game_tele names the place)"), w(5)]
    acts += gps_read("g0", ZORBIN_AT[0], ZORBIN_AT[1], 12, "One's place after the hop: Zorbin's spot, s0")
    acts += [say(STAND_GO, "FALLBACK, setup: the hop to the stand, 40 yd south of Zorbin on land (the sea lies north of him); open ground, no other creature spawn within 120 yd (the floor is the server's, po_floor.tsv)"), w(3)]
    acts += gps_read("p1", STAND_XY[0], STAND_XY[1], 3, "One's place, the stand's landing")
    # a leftover boss of an aborted run is unsummoned first
    acts += [lua("trtFc = 0 return 'po sweep armed'"),
             until("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') ClearTarget() trtFc = 0 return false end "
                   "trtFc = trtFc + 1 if trtFc >= 3 then return true end TargetByName('%s', true) return false" % (BOSS, BOSS), every=1, mx=12,
                   c="FALLBACK, setup: an Avatar of Pompa left by an aborted run is unsummoned first (the delete is sent only while the target is the boss; three empty picks end the sweep)"),
             clear_target(), w(0.5), lua("TargetByName('%s', true) return 'po pick tried'" % BOSS, "a pick by name: nothing to pick once no boss is there"), w(1)]
    acts += lread("lo", "return trtgone('%s')" % BOSS, "no Avatar of Pompa is in reach before the summon")
    # One: the pool, the items, the auras
    acts += [lua("ClearCursor() trtN0 = trtbp() trtE0 = trteq() trtKit = {} trtKp = nil trtKi = 0 trtMv = {} trtMvBad = {} trtMvLost = 0 trtMvFull = false return 'po bp0 n0=' .. trtN0 .. ' eq=' .. trteq() .. ' end'",
                 "the backpack and equipment counts as found (kept for the Restore)"),
             until("return trtmvo()", every=0.5, mx=80,
                   c="item 1, the fixed gate: One keeps at most nine items in the backpack, the rest moved one per tick into free bag slots as a player moves them (no item added, none destroyed), at most 40 s"),
             w(1)]
    acts += lread("mv", "return 'po mv moved=' .. table.getn(trtMv) .. ' bp=' .. trtbp() .. ' eq=' .. trteq() .. ' full=' .. tostring(trtMvFull) .. ' end'",
                  "the record of the moves: how many, the backpack and equipment counts after them", wait=0.5)
    acts += [until("return trtkit()", every=0.5, mx=120,
                   c="FALLBACK, setup, item 1: One wears ten or more items: `.additem` of a white cloth piece for an empty equipment slot, worn at once by UseContainerItem as a player wears it from the bag "
                     "(the next only when that one is worn, so the backpack never holds more than the one), until ten are worn, at most 60 s; every added id is kept for the Restore"), w(1)]
    acts += lread("kt", "return 'po kit eq=' .. trteq() .. ' bp=' .. trtbp() .. ' added=' .. table.getn(trtKit) .. ' ok=' .. ((trteq() >= 10 and trtbp() <= 9) and 'yes' or 'no') .. ' end'",
                  "the counts after the kit: ten or more worn, at most nine in the backpack", wait=0.5)
    acts += unaura_all() + auras_read("a0", "One's own auras: no Thunderclap before the run")
    acts += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, setup: a 500000 pool (it sets health and max), so the fight never kills One until the Soul step takes it down"), w(1)]
    acts += lread("hp0", "return 'po hp0 max=' .. (UnitHealthMax('player') >= 500000 and 'ok' or 'low') .. ' hp=' .. UnitHealth('player') .. ' end'", "the pool is 500000", wait=0.5)
    # the boss: summoned at One's spot, read, then the GM steps off
    acts += [say(".npc summon %d" % BOSS_ENTRY, "FALLBACK, setup: no spawn, no summoner and no event brings the boss (S2, S3, G1): a temporary summon at the lead's spot, as a GM does it (no DB write)"), w(1)]
    acts += pick_unit(BOSS) + lread("v0", "return trtunit('%s')" % BOSS, "the boss: alive and out of combat after the summon")
    acts += npcinfo("ni0", "FALLBACK, a GM read: the boss's entry and faction")
    acts += aiinfo_read("the summoned Avatar of Pompa")
    acts += [CLEAR, w(0.5), mark("g")] + list(GM_OFF) + [w(2)]
    acts += pick_unit(BOSS) + lread("cb", "return trtunit('%s')" % BOSS, "F12: the boss is not in combat after the GM stepped off (a player's pick, two seconds after `.gm off`)", wait=0.5)
    acts += gps_probe("gpe") + [mark("su")]
    chk = [E("po gone=", "lua", after="lo", before="loe", mn=1, premise=True, quote="the lead sees the Setup's own state: the line of the read came (`po gone=yes` or `po gone=no`)"),
           E("po gone=yes", "lua", after="lo", before="loe", mn=1, premise=True, quote="no Avatar of Pompa is in reach before the summon (a leftover of an aborted run is unsummoned first); otherwise cannot judge"),
           E("po g0 ok=yes", "lua", after="g0", before="g0e", mn=1, premise=True, quote="One stands within 12 yd of Zorbin's spawn (-4378.62, 2327.33) after the hop; otherwise the stand is not 40 yd from him and the spot cannot be judged"),
           E("po p1 ok=yes", "lua", after="p1", before="p1e", mn=1, premise=True, quote="the stand was reached: One stands within 3 yd of the point; otherwise the pull and the fight cannot be judged"),
           E("po mv moved=", "lua", after="mv", before="mve", mn=1, quote="the item moves are recorded (the gate's premises are read in the Soul step)"),
           E("ok=yes end", "lua", after="kt", before="kte", mn=1, premise=True, quote="item 1, the fixed gate: after the kit One wears ten or more items (the equipment slots 0-18) and keeps at most nine in the backpack; otherwise the gate's premise of the Soul step fails"),
           aura_premise("a0"),
           F("id: %d " % HIT_SPELL, "chat", after="a0", before="a0e", premise=True, quote="One has no aura %d before the run (`.unaura` first); otherwise the fight's slow cannot be told from a leftover" % HIT_SPELL),
           E("po hp0 max=ok", "lua", after="hp0", before="hp0e", mn=1, premise=True, quote="One's pool is 500000; otherwise the Soul step's fall to 2000 means nothing"),
           E("po unit=ok idle", "lua", after="v0", before="v0e", mn=1, premise=True, quote="S1: the boss is alive and not in combat after the summon; otherwise cannot judge"),
           E("Entry: %d" % BOSS_ENTRY, "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the selected unit is entry 50055 (`.npc info`)"),
           E("Faction: 31", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the boss is faction 31 (neutral to all, 'Prey') (`.npc info`)")]
    chk += aiinfo_checks(CLS_BOSS, "Avatar of Pompa", "no script is loaded: the default or EventAI class")
    chk += [E("po unit=ok idle", "lua", after="cb", before="cbe", mn=1, premise=True, quote="F12: the boss is not in combat two seconds after `.gm off` (`UnitAffectingCombat` nil); otherwise cannot judge"),
            F("attack start by %d" % BOSS_ENTRY, "wire", after="g", before="gpe",
              quote="F12: the boss never aggros by itself: no wire `attack start by 50055` from `.gm off` to the end of the `.gps` probe (faction 31 is neutral to all; ScriptedAI and AggressorAI attack no neutral unit in sight)"),
            F("target %d -> player" % BOSS_ENTRY, "wire", after="s0", before="gpe",
              quote="F12: the boss takes no aim at One from its summon to the end of the `.gps` probe (a summon that attacks at its creation shows only as the wire's `target 50055 -> player`, with no attack start line)"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: the hop to Zorbin Fandazzle, the stand 40 yd south, god mode, the premises, ten or more items worn and at most nine in the backpack, the summoned boss, the AI class recorded, GM off", acts, chk, control=True, timeout=270)

    # ---- Fight: the pull (F1 first), the four abilities on their timers, the slow, the negative yell, anchored on the boss's own attack line
    a = [lua("trtA = nil trtArmA = true trtSwing = nil return 'po fight armed'",
             "armed: the fight's clock is set in the client when One's first blow puts him in combat (PLAYER_REGEN_DISABLED), the server call of the boss's attack start")]
    a += pick_unit(BOSS)
    a += [A({"step_back": 4}, "a player's step back from the unit (the summon stands on One's spot; the swing starts in reach, within 9.9 yd)"), w(1),
          A({"melee": True}, "One holds melee with the boss: the hold keeps him in reach and facing, the swing is his own"),
          until("return trtback()", every=0.5, mx=40, c="the boss is picked and within 9.9 yd (never from beyond reach), at most 20 s")]
    a += face_swing(1)
    a += [wait_for("wire", ATT, 12, after="s1", c="Pull: the boss attacks One once he strikes it (the boss is neutral: One's blow pulls it; both worlds, the default AI attacks back too), at most 12 s; its time is a"),
          mark("a"), w(0.5), lua("trtArmA = false if trtA then return 'po a client' end trtA = GetTime() return 'po a late'",
                         "the clock is set by the client at the pull; only if the event never came is it stamped here, late, and the line says so (the half second lets the client's event, which trails the server's attack line by a frame, arrive first)")]
    a += back_on_boss()
    a += [hold_until("trtA", 3, c="a+3")] + lread("y1", "return trty('y1', 'who', trtA, -1, 2)", "F1: the boss's yells at the aggro, heard in a-1..a+2 (as yells)", wait=0.5)
    a += [hold_until("trtA", 10.5, c="a+10.5")] + auras_read("a10", "One's own auras at a+10.5: Thunderclap's slow 8078 (the first clap came in a+3..a+9.5, the slow lasts 10 s)") + back_on_boss()
    a += [hold_until("trtA", 27.5, c="a+27.5")] + [mark("bq")] + gps_probe("bqe")
    a += lread("k2n", "return trty('k2n', 'beh', trtA, -1, 30)", "K2 (the negative): the boss's \"Behold\" yells heard in a..a+30 (none: One does not die under god mode)", wait=0.5)
    a += back_on_boss() + [hold_until("trtA", 44.5, c="a+44.5: the last window (F4's first Nova) is over"), A({"melee": False}, "the melee hold ends")]
    c = [E(ATT, "wire", after="s1", within=30, mn=1, quote="Pull: the boss attacks One (wire `attack start by 50055 on player`; melee itself is not on the wire); both worlds, the default AI attacks back too"),
         F("attack start by", "wire", anchor=ATT, plus=0, within=30, without=["attack start by %d " % BOSS_ENTRY, "attack start by player"],
           quote="Pull: no creature but the boss attacks One in a..a+30 (One's own swing, `attack start by player`, is not an attacker; nothing else is within 120 yd of Zorbin, 6.4)"),
         F("po a late", "lua", after="a", within=15,
           quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late by the wait's polling (about 3 s) is a late clock and the reads cannot be trusted"),
         # F1
         E("po y1 who=1 ", "lua", after="y1", before="y1e", mn=1,
           quote="F1: the yell \"Who dares challenge the powerful Pompa!?\" (`bp:64`; a CHAT_MSG_MONSTER_YELL, a say or an emote is no yell; benilla, unverified) exactly once in a-1..a+2 (read at a+3 on the client's clock)"),
         # F2
         wire_start(SPELLS["cleave"], 2, 2.5, "F2: the first Cleave 16044 in a+2..a+4.5 (`bp:160-166`, Cleave_Timer 3000 from the first update with a victim, tried on every update until CAST_OK; wire `start 16044 by 50055`)"),
         wire_next(SPELLS["cleave"], 5, 8.5, "F2: the next Cleave comes 5 to 13.5 s after the first (`urand(6000, 12000)` re-rolled at CAST_OK, `bp:162-163`; +1.5 s for a wait behind a Smite bar, F7)"),
         wire_start(SPELLS["cleave"], 2, 28, "F2: two to five Cleaves 16044 in a+2..a+30 (the first at 3 s, then every 6 to 12 s)", mn=2, mx=5),
         # F3
         wire_start(SPELLS["clap"], 3, 6.5, "F3: the first Thunderclap 8078 in a+3..a+9.5 (`bp:169-175`, `urand(4000, 8000)`, on CAST_OK; wire `start 8078 by 50055`)"),
         wire_next(SPELLS["clap"], 6.5, 7, "F3: the next Thunderclap comes 6.5 to 13.5 s after the first (`urand(7500, 12000)`, `bp:172-173`)"),
         aura_premise("a10"),
         E("id: %d " % HIT_SPELL, "chat", after="a10", before="a10e", mn=1, quote="F3: Thunderclap's slow 8078 is on One at a+10.5 (`.list auras`: a 10 s aura of a clap cast in a+3..a+9.5; One stands in melee, within the 10 yd area)"),
         # F4
         F("start %d by %d" % (SPELLS["nova"], BOSS_ENTRY), "wire", anchor=ATT, plus=0, within=7,
           quote="F4: no Holy Nova 23858 in a..a+7 (`bp:151-157`, `urand(8000, 12000)` from the first update with a victim)"),
         wire_start(SPELLS["nova"], 7, 37.5, "F4: at least one Holy Nova 23858 in a+7..a+44.5 (the first try at 8 to 12 s; a try due during a Smite bar is lost and re-rolled 8 to 14 s on, item 3, `bp:145-149` DoCast without a check: two lost tries in a row put the first at up to a+40, w2-20261121-115307 a+32.4; wire `start 23858 by 50055`)"),
         F("start %d by %d" % (SPELLS["nova"], BOSS_ENTRY), "wire", anchor="start %d by %d" % (SPELLS["nova"], BOSS_ENTRY), plus=1, within=6,
           quote="F4: no second Holy Nova within 7 s of the first (`urand(8000, 14000)` re-rolled at every try, `bp:153-155`; the lines of one cast share their time, so the window opens 1 s after the first)"),
         # F5
         wire_start(SPELLS["smite"], 9, 2.5, "F5: the first Holy Smite 20696 in a+9..a+11.5 (`bp:178-184`, 10000 ms, on CAST_OK; wire `start 20696 by 50055`)"),
         wire_next(SPELLS["smite"], 8, 5.5, "F5: the next Holy Smite comes 8 to 13.5 s after the first (`urand(9000, 12000)`, `bp:181-182`)"),
         E("spell %d by %d" % (SPELLS["smite"], BOSS_ENTRY), "wire", anchor="start %d by %d" % (SPELLS["smite"], BOSS_ENTRY), plus=1, within=1.5, mn=1,
           quote="F5: the first Smite's cast bar ends 1 to 2.5 s after its start (a 1.5 s cast, cast time index 16; wire `spell 20696 by 50055`)"),
         wire_start(SPELLS["smite"], 9, 21, "F5: two to three Holy Smites 20696 start in a+9..a+30 (10 s, then 9-12 s, then 9-12 s: the third at a+28..a+34)", mn=2, mx=3),
         E("spell %d by %d" % (SPELLS["smite"], BOSS_ENTRY), "wire", anchor=ATT, plus=10, within=20, mn=2,
           quote="F5: at least two Smite casts end (a `spell 20696` line each) in a+10..a+30: the first start at a+10 to a+11.5 ends by a+13, the second ends by a+25"),
         # K2, the negative
         E("po k2n beh=0 ", "lua", after="k2n", before="k2ne", mn=1, quote="K2 (the negative): no \"Behold the power of Pompa!\" yell in a..a+30 (One does not die; read by the recorder, benilla, unverified)"),
         F("power of Pompa", "chat", after="a", before="bqe",
           quote="K2 (the negative): no \"Behold the power of Pompa!\" in the chat log from a to a+30 (a forbid ending on a `.gps` probe, so its silence is read; \"the powerful Pompa\" of the aggro yell does not match)")]
    fight = Step("Fight", "Fight: the pull and the aggro yell, Cleave, Thunderclap with its slow, Holy Nova and Holy Smite on their timers, no \"Behold\" while One lives (F1-F5, K2)", a, c, timeout=130)

    # ---- Soul: the gate's premises, the boss down to 41 per cent, One killed by it, Capture Soul and the yell (K1, K2)
    a = [hold_until("trtA", 45, c="a+45")]
    a += lread("gt", "local b, e = trtbp(), trteq() return 'po gate bp=' .. b .. ' eq=' .. e .. ' lvl=' .. UnitLevel('player') .. ' ok=' .. "
               "((b <= 9 and e >= 10 and UnitLevel('player') >= 50) and 'yes' or 'no') .. ' end'",
               "item 1, the gate One meets: at most nine items in the backpack, ten or more worn, level 50 or more", wait=0.5)
    a += pick_unit(BOSS)
    a += [say(".damage 300000", "FALLBACK, a GM act: 300000 off the boss's 512000 (to about 41 per cent), so a 70000 heal does not stop at full health"), w(1.5)]
    a += lread("h0", "trtH0 = trtbr() return 'po h0 ok=' .. ((trtH0 and trtH0 >= 35 and trtH0 <= 45) and 'yes' or 'no') .. ' h0=' .. tostring(trtH0) .. ' end'",
               "h0: the boss's health in per cent of its maximum after the damage (35 to 45)", wait=0.5)
    a += [SELF, w(0.5), mark("gd"), say(".god off", "FALLBACK, a GM act: god mode off, because One's death is this step's subject (the Soul needs a killed player)"), w(1.5)]
    a += [lua(KILL_LUA, "FALLBACK, a GM act: One's pool is set to 2000 by the client, `.modify hp 2000` (One selected first, the boss again after) about 0.7 s after each blow of the boss "
                        "(the next comes 1.8 s after it, its base attack time), never while a Holy Smite may be casting, whose start puts the pool back to 500000. Only a melee blow or Cleave kills 2000: "
                        "Holy Nova and Thunderclap cannot, and a kill inside a generic spell would leave Capture Soul refused (the module's DoCastSpellIfCan stops on IsNonMeleeSpellCasted; "
                        "Cleave is an on-next-swing spell, outside that check)"),
          lua("TargetByName('%s', true) trtHd = nil trtD = nil trtR = nil trtRise = nil trtRt = nil trtRs = 0 return 'po pick before the poll'" % BOSS,
              "the boss is picked again right after the pool line (the line reaches the server before the pick); the heal record starts empty"),
          mark("dp"),
          until("if not trtKq and UnitName('target') ~= '%s' then TargetByName('%s', true) end trtk1t() if UnitHealth('player') <= 0 then trtD = GetTime() return true end return false" % (BOSS, BOSS),
                every=0.1, mx=200, mk="d",
                c="One's death is a Lua poll of UnitHealth('player') <= 0, every 0.1 s, at most 20 s; its time is d (UnitHealth, never UnitIsDead); every tick samples the boss's health"),
          until("if not trtD then return true end if not trtKq and UnitName('target') ~= '%s' then TargetByName('%s', true) end if trtk1t() then trtRs = trtRs + 1 end "
                "return GetTime() - trtD >= 1.6" % (BOSS, BOSS), every=0.1, mx=25,
                c="K1: the boss's health sampled every 0.1 s until d+1.6 (the heal comes at the kill; the evade's regeneration of a third every 2 s is told apart by its size)")]
    a += lread("k1", "return trtk1()", "K1: the first rise of the boss's health since the poll began, its size in points and its time against d", wait=0.5)
    a += [hold_until("trtD", 2.5, c="d+2.5")] + lread("k2", "return trty('k2', 'beh', trtD, -1, 2)", "K2: the \"Behold\" yells heard in d-1..d+2 (as yells)", wait=0.5)
    a += lread("kk", "trtKA = false local ok = trtKm and trtD and trtKm >= trtD - 1.5 and (not trtKsp or trtKm >= trtKsp) "
               "return 'po kk melee=' .. (ok and 'yes' or 'no') .. ' sets=' .. trtKs .. ' fb=' .. tostring(trtKfb) .. ' end'",
               "the killing blow: the last damage line of the boss before One's death was a melee hit (the combat log's melee event; a spell hit after it would make the kill a spell's); the client's pool sends stop", wait=0.5)
    a += lread("dd", "if UnitHealth('player') <= 0 then return 'po dd dead=yes' end return 'po dd dead=no'", "One is still dead at about d+4 (the premise of the kill clauses)", wait=0.5)
    # the client sends no SAY while its player is dead: the revive goes by a whisper to himself, and the other GM lines follow it by SAY once he lives
    a += [SELF, w(1), lua("SendChatMessage('.revive', 'WHISPER', nil, UnitName('player')) return 'po revive sent'",
                          "FALLBACK, a GM act: One is revived on the spot; whispered to himself, the dead client sends no SAY"),
          until("return not UnitIsDeadOrGhost('player')", every=0.5, mx=20, c="One lives again, at most 10 s"), w(1.5), say(".god on", "FALLBACK, a GM act: god mode on again"), w(0.5),
          say(".modify hp 500000", "FALLBACK, a GM act: the pool is 500000 again (it sets health and max)"), w(1), say(".repairitems", "FALLBACK, a GM act: the death's durability loss is repaired"), w(3)]
    a += lread("al", "return 'po al alive=' .. (UnitHealth('player') > 100000 and 'yes' or 'no') .. ' end'", "One is alive with a pool above 100000 again", wait=0.5)
    c = [E("ok=yes end", "lua", after="gt", before="gte", mn=1, premise=True,
           quote="item 1, fixed: One meets the gate of the fixed module (ten or more worn items, the equipment slots 0-18) and fails the old one (at most nine in the backpack, slots 23-38), level 50 or more; "
                 "otherwise the fixed gate cannot be told from the old one and the step cannot be judged"),
         E("po h0 ok=yes", "lua", after="h0", before="h0e", mn=1, premise=True, quote="h0: the boss stands at 35 to 45 per cent after the 300000 damage (512000 hp: about 41); otherwise the heal cannot be measured"),
         E("Mode GOD : [OFF]", "chat", after="gd", within=6, mn=1, premise=True, quote="One's god mode is off (`.god off`, its reply); otherwise a kill of One cannot be judged"),
         E("po kk melee=yes", "lua", after="kk", before="kke", mn=1, premise=True,
           quote="One died to a melee blow or a Cleave of the boss (the last damage line before his death; not Holy Smite or Holy Nova: a kill inside a generic spell leaves Capture Soul refused, "
                 "`IsNonMeleeSpellCasted` holds while that spell is processed, on both modes; the pool of 2000 makes it near impossible); otherwise K1 and K2 cannot be judged"),
         E("po dd dead=yes", "lua", after="dd", before="dde", mn=1, premise=True, quote="One died to the boss's blow (2000 hp, god mode off); otherwise K1 and K2 cannot be judged"),
         E("start %d by %d" % (SPELLS["soul"], BOSS_ENTRY), "wire", after="dp", before="d+1.5", mn=1,
           quote="K1: Capture Soul 21054 starts from the boss on One's death (`bp:79-100` then `bp:124`: DoCastSpellIfCan on itself, behind the gate that the fix makes count the worn items; wire `start 21054 by 50055`; "
                 "the poll's mark d is a client tick after the kill, so the window opens at the poll's start, where no Capture Soul has come before). Red on the C++ until the module fix lands: the old gate counts the backpack"),
         E("po k1 read=yes", "lua", after="k1", before="k1e", mn=1, premise=True,
           quote="the boss was the selection for at least five samples after One's death and h0 was read; otherwise the heal's size cannot be judged"),
         E("po k1 read=yes ok=yes ", "lua", after="k1", before="k1e", mn=1,
           quote="K1: the boss's health rose first by 12 to 22 points (70000 of 512000 is 13.7, a crit 20.5; 21054 is an instant self heal) in d-0.5..d+1.5, or by 45 to 56 when the evade's regeneration tick (a third) lands in the same 0.1 s sample; "
                 "a regeneration tick alone (33) is no heal. Red on the C++ until the module fix lands"),
         E("po k2 beh=1 ", "lua", after="k2", before="k2e", mn=1,
           quote="K2: the yell \"Behold the power of Pompa!\" (`bp:126`, behind the same gate; a CHAT_MSG_MONSTER_YELL; benilla, unverified) exactly once in d-1..d+2. Red on the C++ until the module fix lands"),
         E("po al alive=yes", "lua", after="al", before="ale", mn=1, premise=True, quote="One is alive again with his pool; otherwise the rematch cannot be judged")]
    soul = Step("Soul", "Soul: past the fixed item gate, the boss at 41 per cent kills One, casts Capture Soul (70000 heal) and yells \"Behold the power of Pompa!\" (K1, K2)", a, c, timeout=140)

    # ---- Rematch: the second aggro yell (F1 again)
    a = [lua("trtB = nil trtArmB = true trtSwing = nil return 'po rematch armed'",
             "armed: the second pull's clock is set in the client when One's first blow puts him in combat again (PLAYER_REGEN_DISABLED; the death ended his combat)")]
    a += pick_unit(BOSS)
    a += [until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end if UnitAffectingCombat('target') then return false end return true" % (BOSS, BOSS),
                every=0.5, mx=20, c="the boss left combat after One's death (the evade): the pick shows no combat, at most 10 s")]
    a += lread("ev", "return trtunit('%s')" % BOSS, "the boss is alive and out of combat before the second pull", wait=0.5)
    a += [A({"melee": True}, "One holds melee with the boss again: the hold keeps him in reach and facing, the swing is his own"),
          until("return trtback()", every=0.5, mx=40, c="the boss is picked and within 9.9 yd, at most 20 s")]
    a += [FACE, w(1), mark("bs"), lua("return 'po swing ' .. trtswing()", "the swing starts once, after the turn, in reach; the mark before it is the second pull's anchor")]
    a += [wait_for("wire", ATT, 12, after="bs", c="Rematch: the boss attacks One again once he strikes it, at most 12 s from the swing's mark; its time is b"),
          mark("b"), w(0.5), lua("trtArmB = false if trtB then return 'po b client' end trtB = GetTime() return 'po b late'",
                         "the clock is set by the client at the second pull; only if the event never came is it stamped here, late, and the line says so (the half second lets the client's event, which trails the server's attack line by a frame, arrive first)")]
    a += back_on_boss()
    a += [hold_until("trtB", 3, c="b+3")] + lread("y2", "return trty('y2', 'who', trtB, -1, 2) .. ' ' .. trtyt('yt', 'who')", "F1: the yells at the second aggro, heard in b-1..b+2, and the card's total", wait=0.5)
    a += [A({"melee": False}, "the melee hold ends")]
    c = [E("po unit=ok idle", "lua", after="ev", before="eve", mn=1, premise=True, quote="the boss is alive and out of combat before the second pull (the evade after One's death); otherwise cannot judge"),
         E(ATT, "wire", after="bs", within=14, mn=1, quote="F1 (second): the boss attacks One again (wire `attack start by 50055 on player`); both worlds"),
         F("po b late", "lua", after="b", within=3,
           quote="the clock of the second pull's reads is the client's own combat start; a stamp made late by the wait's polling is a late clock and the yell read cannot be trusted (the line comes in the second after b)"),
         E("po y2 who=1 ", "lua", after="y2", before="y2e", mn=1,
           quote="F1 (second): the yell \"Who dares challenge the powerful Pompa!?\" exactly once in b-1..b+2: the evade re-arms the boss and every aggro yells (`bp:57-65`)"),
         E("po yt who=2 ", "lua", after="y2", before="y2e", mn=1, quote="F1: exactly two such yells in the whole card (one per pull; none at the summon, none at the death)")]
    rematch = Step("Rematch", "Rematch: the boss evades and yells again at the second aggro (F1)", a, c, timeout=100)

    # ---- Kill: the boss dies, one dies-line (K9)
    a = [lua("trtKd0 = trtDie['%s'] or 0 trtK = nil return 'po kill armed'" % BOSS, "armed: the dies-lines already heard are not this kill's")]
    a += [hold_until("trtB", 4, c="b+4: the kill comes after the second pull's reads")]
    a += pick_unit(BOSS)
    a += [mark("k"), lua("if UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') trtK = GetTime() return 'po die=sent' end return 'po die=none'" % BOSS,
                         "FALLBACK, the kill (512000 hp): `.die` on the boss (JustDied runs as at a player's kill), sent only while the living boss is the selection"), w(2)]
    a += lread("dk", "return 'po dk dies=' .. ((trtDie['%s'] or 0) - (trtKd0 or 0)) .. ' end'" % BOSS, "the dies-lines of the boss since the kill was armed", wait=0.5)
    c = [E("po die=sent", "lua", after="k", within=3, mn=1, premise=True, quote="the `.die` went to the living boss and to no other unit; otherwise cannot judge"),
         E("po dk dies=1 end", "lua", after="dk", before="dke", mn=1, quote="K9: exactly one \"Avatar of Pompa dies.\" line in k..k+3 (count the \"dies\" lines, not \"You have slain\"; benilla, unverified)")]
    kill = Step("Kill", "Kill: the boss dies once (K9)", a, c, timeout=70)

    # ---- Respawn: the corpse's delay (K6), kept apart so the green kill is not hidden in an expected red
    a = [hold_until("trtK", 2, c="k+2")]
    a += pick_unit(BOSS) + npcinfo("n1", "FALLBACK, a GM read: the corpse's respawn line at about k+2 (`SpawnTime: Full:<delay> Remain:<left>`)")
    c = [E("npcFlags: ", "chat", after="n1", before="n1e", mn=1, premise=True, quote="the `.npc info` reply on the corpse came; otherwise its respawn line cannot be judged"),
         E("Full:3d", "chat", any_=["Full:4d", "Full:5d", "Full:6d", "Full:7d"], after="n1", before="n1e", mn=1,
           quote="K6: the corpse's respawn delay is 3 to 7 days (`urand(3, 6) * DAY + urand(0, 24 * HOUR)`, `bp:131`, `SetRespawnDelay` at `bp:139`; the reply is `SpawnTime: Full:<delay> Remain:<left>`, the delay's days 3d to 7d; the rows' range is the same days, D5)")]
    respawn = Step("Respawn", "Respawn: the corpse carries a respawn delay of 3 to 7 days (K6)", a, c, timeout=60)

    # ---- Restore
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1)]
    a += pick_unit(BOSS)
    a += [mark("rd"), lua("if UnitName('target') == '%s' then SendChatMessage('.npc delete', 'SAY') return 'po del=sent' end return 'po del=none'" % BOSS,
                          "FALLBACK, cleanup: the corpse of the summon is unsummoned (a temporary summon, no DB row); the delete is sent only while the target is the boss"),
          w(2), CLEAR, w(0.5), lua("TargetByName('%s', true) return 'po pick tried'" % BOSS, "a pick by name: nothing to pick once the boss is gone"), w(1)]
    a += lread("rg", "return trtgone('%s')" % BOSS, "the boss is gone: the pick by name selected nothing", wait=0.5)
    a += [until("return trtkitb()", every=0.5, mx=120, c="FALLBACK, cleanup: the items the Setup added for the worn-item kit are taken off and destroyed, only those (their ids were kept), last first, one per tick, at most 60 s"), w(1)]
    a += lread("kr", "local n = trteq() return 'po kr eq=' .. n .. ' e0=' .. trtE0 .. ' left=' .. table.getn(trtKit) .. ' ok=' .. ((n == trtE0 and table.getn(trtKit) == 0) and 'yes' or 'no') .. ' end'",
               "the worn count is the Setup's again and every added item is gone", wait=0.5)
    a += [until("return trtmvb()", every=0.5, mx=80, c="cleanup: the items the Setup moved into the bags go back to their backpack slots, last first, one per tick, at most 40 s"), w(1),
          lua("ClearCursor() return 'po cursor clear'", "nothing is left on the cursor")]
    a += lread("bp2", "local n = trtbp() return 'po bp2 back=' .. ((n == trtN0 and trtMvLost == 0 and table.getn(trtMv) == 0) and 'yes' or 'no') .. ' n=' .. n .. ' n0=' .. trtN0 .. ' lost=' .. trtMvLost .. ' end'",
                   "the backpack count is the Setup's again and every move was undone", wait=0.5)
    a += unaura_all()
    a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') return 'po hp restore ' .. trtHP0", "FALLBACK, cleanup: One's own health pool back (`.modify hp`, the value read in the Setup)"), w(1.5)]
    a += lread("hr", "return 'po hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' end'", "One's pool is his own again")
    a += auras_read("ar", "One's own auras after the `.unaura`")
    c = [E("po del=sent", "lua", after="rd", before="rg", mn=1, premise=True, quote="the delete went to the boss's corpse and to no other unit; otherwise the boss is not removed and cannot be judged"),
         E("po gone=yes", "lua", after="rg", before="rge", mn=1, quote="Restore: the boss is gone after `.npc delete` (a pick by name selects nothing)"),
         E("gone %d" % BOSS_ENTRY, "wire", after="rd", within=4, mn=1, quote="Restore: the client is told the boss 50055 is destroyed within 4 s of the delete (the summon is unsummoned)"),
         E("po kr eq=", "lua", after="kr", before="kre", mn=1, premise=True, quote="Premise: the Restore's worn-item read came; otherwise the kit's removal cannot be judged"),
         E(" ok=yes end", "lua", after="kr", before="kre", mn=1, quote="Restore: the worn count is the Setup's again and every item the Setup added is destroyed (only those, by id)"),
         E("po bp2 back=yes", "lua", after="bp2", before="bp2e", mn=1, quote="Restore: the backpack holds what it held at the Setup (every item the Setup moved into a bag is back in its slot)"),
         E("po hr max=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health pool is his own again"),
         aura_premise("ar"),
         F("id: %d " % HIT_SPELL, "chat", after="ar", before="are", quote="Restore: the slow %d is off One again (`.unaura`; `.list auras`)" % HIT_SPELL)]
    restore = Step("Restore", "Restore: the corpse unsummoned, the added items destroyed, the moved items back in the backpack, the slow off, One's pool as it was", a, c, timeout=190)

    steps = finish(setup, [fight, soul, rematch, kill, respawn, restore])
    add("po-avatar", "Avatar", "Avatar of Pompa: the summoned boss's four abilities on their timers, the aggro yell, Capture Soul and its yell at a player's death, and the respawn delay (W2, F1-F5, F12, K1, K2, K6, K9)",
        steps, 270, SETUP_WHY, HEADER_CARD, {},
        god_off="The lead dies to the boss's own blows in the Soul step so Capture Soul and its yell (K1, K2) can be judged; god mode is on in every other step")


SETUP_WHY = ("the fixed cost of the run: the hop to Zorbin Fandazzle and to the stand 40 yd south (no game_tele names the place), the premises, ten or more items worn (white cloth pieces added for the empty slots) and the backpack at nine or fewer (the rest moved into the bags), the summon (nothing spawns, summons or "
             "schedules the boss, so a GM act brings it, S2, S3) and the AI read")
TRASH = ("n/a", "the stand is open ground on the Forgotten Coast of Feralas with no creature spawn within 120 yd of Zorbin Fandazzle (SHEET 6.4); the Fight forbids any other attacker, so a pull would be named, not cleared")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-wboss-pompa loaded: the boss's script) and on a rows world (rows run: i3 / w1, the module not loaded). The world picks the mode; the card neither cleans nor switches it, "
    "and the AI read (`mark(\"ai\")`) records the boss's class as the world proof (W2). `depends` holds the module, the rows update that writes the boss's abilities (20261118790000) and the harness crate. "
    "Quote keys: W / F / K / S / G / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; R1 = the rows package. "
    "Setup is the shortest legal way to the subject: the hop to Zorbin Fandazzle, one hop to the stand, god mode, the premises, ten or more items worn and the backpack at nine or fewer, the summon and the AI read; `.gm off` ends it, and the pull, the swing and the fight are a player's. "
    "The client's yell texts and the \"dies\" line are benilla's and unverified until a first run records them, so every text is a tolerant substring or a server read; the `.npc info`, `.npc aiinfo` and `.list auras` lines are the core's strings (539, 582, 1504-1505, 467-468, as another event card's run recorded them) and \"Mode GOD : [OFF]\" is `HandleGodCommand`'s literal. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not). "
    "Every window hangs on the boss's own attack line (`anchor_on`) or on a mark set inside its own step; the only `wait_for`s are the boss's `attack start by 50055 on player` for the two pulls, which both modes produce (the default AI attacks back too). "
    "Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

HEADER_CARD = [
    "Lead faction: One (Alliance): the boss is neutral to all (faction 31, 'Prey', no enemy and no hostile mask) and belongs to no faction's content; nothing in the module reads the player's faction or race. "
    "Measures W2, F1-F5, F12, K1, K2, K6 and K9 (SHEET 5.1: Setup; Fight; Soul; Rematch; Kill; Respawn; Restore). ",
    "THE EVENT IN THE LAB: the event is the summon. No spawn, no summoner and no game_event brings the boss (S2, S3, G1), so the Setup does what a GM does: `.npc summon 50055` at One's spot (`HandleNpcSummonCommand`: `SummonCreature`, TEMPSUMMON_DEAD_DESPAWN, "
    "no database write) and the Restore deletes it (`.npc delete`: a temporary summon is unsummoned). The boss's death sets its respawn delay on the live object only: `SaveRespawnTime` returns for a creature with no static spawn data (`Creature.cpp:2767-2770`), "
    "so no creature_respawn row is written and no game_event or world clock moves. The card therefore holds no world-wide state and needs no world alone. "
    "NOT WITH a second run of this card on the same world (both pick the boss by name); no other card summons or fights 50055, and nothing else stands within 120 yd of Zorbin Fandazzle. ",
    "WHAT THE RESTORE UNDOES: the boss's corpse (`.npc delete` on the pick, sent only while the target is the boss; the Setup first unsummons a boss an aborted run left), the worn-item kit (every item the Setup added is taken off from the slot it was worn in and destroyed, only those, by the ids the Setup kept, so One ends with the pieces he wore; "
    "the worn count is read back against the Setup's), the items the Setup moved from the backpack into the bags (moved back to their slots, last first, as a player moves them; "
    "the backpack count is read back against the Setup's and every move must be undone), the Thunderclap slow (`.unaura 8078`), One's health pool (`.modify hp` to the value read in the Setup) and, in the Soul step, god mode, the pool and the durability (`.god on`, `.modify hp 500000`, `.repairitems` after `.revive`). "
    "What stays: god mode (every card keeps it) and One's place at the stand. Nothing else to undo: no event, no quest, no spawn, no database row, no module switch. ",
    "FALLBACKs: the hops, god mode, the summon, `.additem` for the worn-item kit, `.modify hp`, `.damage 300000` and `.die` on the boss (its health is not the subject: the timed abilities are judged first and the Soul reads a heal against a lowered pool), `.god off`, `.revive`, `.repairitems`, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`) and the clean-up. "
    "The pull, the swing and the fight are One's own, GM off; the melee hold keeps him in reach and facing; the swing starts once, only within 9.9 yd and after the turn to the boss, following a step back (the summon stands on his spot). The boss is neutral, so One's blow is the pull. The items are moved by hand, as a player moves them. One alone: he is the whole threat list. "
    "Every read of his own auras selects him (`TargetUnit('player')`) and then the boss again. ",
    "THE SPOT: the stand is 40 yd south of Zorbin Fandazzle (guid 50014, map 1, (-4378.62, 2327.33)), (-4378.62, 2287.33) with z from the server's floor (`po_floor.tsv`). The SHEET leaves the side to a lab point: the sea lies north of Zorbin (terrain below 0 at 40 yd), "
    "so the stand is on land to the south, where the terrain is 6-7.5 yd at 20 to 60 yd and no creature is spawned within 120 yd. The stand is one literal `.go xyz`, so the hop is checked against the floor; the Setup reads One's place after each hop. The boss never pulls by itself (F12); "
    "its Thunderclap (10 yd) and Holy Nova (15 yd) hit every unit that is not its friend, and nothing else is near. ",
    "TIMES: every window is counted from the boss's own attack line `a` (the first update with a victim is that moment), each C++ time T in a+T-1 .. a+T+1.5: the first Cleave at 3 s, Thunderclap at 4-8 s, Holy Nova at 8-12 s, Holy Smite at 10 s; the later gaps are judged "
    "as min-1 .. max+1.5 after the first line (Cleave 5..13.5, Thunderclap 6.5..13.5, Smite 8..13.5; the Nova gap holds no earlier line than 7 s). The 1.5 s upper edge holds a wait behind a Smite bar (F7) and a rows spell-list tick of 1.25-1.35 s. "
    "The Lua reads (the yells, the auras) are timed from a Lua clock set by the client at the pull itself (PLAYER_REGEN_DISABLED, armed by the step: One's first blow puts him in combat in the same server call as the boss's attack start), so they sit on `a` and the yell window is a-1..a+2; "
    "the wire wait stays the gate, and a clock stamped after it (about 3 s late, the wait's polling) is the line `po a late` / `po b late`, forbidden. "
    "The Soul's clock is the poll that sees One's death (mark d, a client tick after the kill); the Capture Soul window opens at the poll's start (no heal comes before the kill) and ends at d+1.5, the yell window is d-1..d+2, and the heal is the first rise of the boss's health in the 0.1 s samples of the poll and of 1.6 s after it, in d-0.5..d+1.5. ",
    "THE SOUL: the boss is brought to about 41 per cent by `.damage 300000` so the 70000 heal (13.7 per cent) shows; One's death is real (god mode off, a pool of 2000, a melee blow of the boss). The client sends `.modify hp 2000` about 0.7 s after each blow of the boss, with One selected for the line and the boss picked again after it, so the next swing (base attack time 1800 ms) or Cleave kills him; Holy Nova and Thunderclap cannot kill 2000, and a Holy Smite's start puts the pool back to 500000. A kill inside a generic spell would leave no Capture Soul on either mode (the module's cast is refused while that spell is processed; Cleave is an on-next-swing spell, outside the check), so such a kill is a premise failure, not a red K1. The heal is the first rise of 5 points or more between two samples of the boss's health in per cent of its maximum (the fields may come as raw values or as per cent; the ratio holds either way). "
    "The evade after the kill regenerates a third of the pool every 2 s (SHEET 7.3): a regeneration tick alone (33 points) is no heal, and a heal with a tick in the same sample (45 to 56) still is; a pick lost while One lies dead (fewer than five samples) turns the size clause into cannot judge, and the wire line `start 21054 by 50055` still judges the heal. "
    "A kill during a Smite bar (item 2) is the rare edge the SHEET leaves out: a red K1 with the \"Behold\" yell and no `start 21054` is that case, read on the wire. ",
    "THE ITEM GATE (item 1): the module fix makes the 10-item gate count the equipment (slots 0-18), not the backpack (23-38), and the card judges the fixed gate: One wears ten or more items and keeps nine or fewer in the backpack "
    "(the Setup adds white cloth pieces for the empty equipment slots, a shirt, a tabard, a necklace, two rings, a cloak, a vest, trousers, boots and gloves in that order, only for empty slots and only until ten are worn, wearing each from the bag at once; "
    "it moves the rest of the backpack into his bags, the Restore destroys the added pieces and moves the moved ones back; the Soul step's premise reads both counts and his level, 50 or more). The fixed module heals and yells; the old one refuses both, so on a C++ world the Soul step (K1, K2) is red until the module fix lands, with no `expect_fail` for it; "
    "the rows heal on this path as the fixed module does (update 20261118880000 closes D6: the item gate is condition 110, ten or more items in the equipment slots). The other side (fewer than ten worn, ten or more in the backpack) would need One undressed and diverges from the rows, so no step reads it. "
    "SHEET POINTS NOT FOLLOWED: (1) the Pull and the Fight are one step, because a window counted from the boss's attack line cannot be read from a mark another step set (the runner cuts a window at its step's end); "
    "(2) the Kill's K9 and the respawn delay K6 are two steps, so the check that is green on a rows world today is not hidden in the expected red; (3) the stand is a literal `.go xyz` 40 yd south of Zorbin with a floor row, not a Lua-built point from the `.gps` read; "
    "(4) the Restore sends no `.god off` (god mode stays, as in every card; the linter allows `.god off` only in the Soul step); (5) the Capture Soul window opens at the poll's start, the marks have no negative offset; "
    "(6) the Pull waits 12 s for the boss's attack line, not 10, after One's swing has started (the boss is neutral: the swing comes first, then the wait); (7) the yells are read by a recorder on CHAT_MSG_MONSTER_YELL (a say or an emote is counted apart and is no yell), and the negative \"Behold\" check is both the recorder and a chat forbid ending on a `.gps` probe. ",
    "KNOWN FAILS: none: the rows package (ids 5502101-5502199, update 20261118790000) is applied, so the Fight, Soul, Rematch and Respawn steps are judged on both modes and `expect_fail` is empty. "
    "A rows world without that update fails the Fight step. Update 20261118880000 closes the former core differences D6 (the item gate, by condition 110) and D7 (the pet branch, by condition 111); this card still reads only One's path: he wears ten or more items, passes the gate on both modes, and has no pet. "
    "Where a step falls to cannot judge by a failed premise no `expect_fail` is needed. ",
    "MODULE DEFECTS (SHEET 8.2): items 1 (the item gate), 5 (`first_aggro`), 6 (the DRRS braces), 8 (the copied comments) and 9 (the README's task token) get a module fix on a fork branch and the rows copy the fix; the card reads none of them but item 1, whose fixed gate it judges (above). "
    "Items 2 (the \"Behold\" yell without the heal), 3 (the Nova skip while the boss casts: F4 asks only for the first Nova, by a+44.5 so that two lost tries still meet it, and the 7 s minimum gap, never for a skipped one; three lost tries in a row would be red), 4 (no spawn, no summoner: GM-only, the respawn code never acts on a summon, K8) and 7 (hard-coded yells) are notes. ",
    "NO OPEN CORE DIFFERENCES: update 20261118880000 closes D6 (the 10-item gate, by condition 110) and D7 (the pet branch, by condition 111); the pet branch still cannot show with One alone and no pet. "
    "D5 (the respawn spread) is closed: the line's SET_RESPAWN_DELAY `datalong3` is a maximum drawn with `urand`, so the rows write the C++'s range and K6's window is the C++'s 3 to 7 days (3d to 7d on the reply). ",
    "Not played (SHEET section 3): W1 (a log read for the lab), W3, F6 (the Nova skip), F7-F11, F13, K3-K5, K7, K8, K10, B1 and the E rows of S and G (reading only, a rare edge, no pet in the party, or unreachable by design). About 3 to 4 min.",
]

CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, party="One", god_off=None):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.header, self.expect_fail, self.party = setup_why, header, expect_fail, party
        self.god_off = god_off
        self.trash, self.trash_why = TRASH
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, header, expect_fail, party="One", god_off=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, header, expect_fail, party, god_off))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Pompa/po_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Pompa/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-wboss-pompa loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the pull, the swing and the fight, One's death to the boss's blows; GM only for the setup (`.gm`, `.god`, `.go` to the place, the summon, the items, the pool) and the reads")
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
    L.append("[needs]")
    L.append("map = 1")
    L.append("instanced = false")
    L.append('module = "mod-wboss-pompa"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "po"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Pompa"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-wboss-pompa/",')
    L.append("]")
    L.append('dungeon = "Pompa"')
    L.append("depends = [")
    for d in ["core:modules/mod-wboss-pompa/", "core:sql/database_updates/world/20261118790000_world.sql", "core:sql/database_updates/world/20261118880000_world.sql", "trt:crates/trt/"]:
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
    card_avatar()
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
