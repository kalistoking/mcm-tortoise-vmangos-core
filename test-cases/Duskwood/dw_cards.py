import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Duskwood/dw_cards.py"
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


def wait_for(log, text, within, after=None, c=None, mark=None):
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    if mark:
        d["mark"] = mark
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
        st.checks = list(st.checks) + [FERR(mk)]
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
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None):
        self.name = name
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control
        self.timeout = timeout


def EYES(mk, text):
    return {"eyes": mk, "quote": qt("E", text)}


FACE = A({"face": "target"}, "a player who watches an event turns to the unit he has selected")


def barrier(tag, c="FALLBACK, a GM read: a barrier, the command before it has run before anything selects again"):
    """A `.gps` round trip: the chat commands run in order, so its reply says the one before it has run."""
    return [mark(tag), say(".gps", c), wait_for("chat", "X: ", 20, after=tag), w(0.5)]






# ==== Duskwood pieces
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402  (the server's floor under the literal teleport points, test-cases/_common/floor.py)

FLOOR = FL.Floors(os.path.join(HERE, "dw_floor.tsv"), "test-cases/Duskwood/dw_cards.py", check=CHECK_ONLY)

LEAD = "One"
TWO = "Two"
# the places (SHEET 1.2); every z is the server's floor under the point (vmapfloor), the spots checked offline against the creature table
TRIG = (-10636.2, -391.3)  # trigger 4017's centre
S_AT = (-10626.2, -408.6)  # 20 yd from the centre on the south-east ramp, outside the 10 + 5 yd (the SHEET's point 20 yd west stands 24 yd higher, on the basin's rim)
G_AT = (-10365.0, -475.0)
K_AT = (-10335.9, -489.05)  # the Corrupter's summon spot
# where One stands for Two's summon in Swallow: `.summon` puts her 0.6 yd in front of him at the server's floor under that point, searched down from
# his height + 2 (`GetNearPoint` -> `UpdateAllowedPositionZ`, `GetHeightStatic`); in the grove's west part that floor has holes, and she lands
# 22-33 yd lower (i3-20261115-203420: One -10360.5 -478.4 Z 48.6, Two Z 21.28 = FloorZ 21.23 + 0.05, twice). Beside his summon spot she landed
# on his floor (i1-20261115-195147: One -10333.7 -489.0 Z 50.66 facing 6.04, Two -10333.1 -489.1 Z 50.68). The walk from SB_A to SB_P faces
# One the same way (east), so she lands at the same point.
SB_A = (-10340.0, -487.4)
SB_P = (-10333.7, -489.0)
C_AT = (-10929.0, -405.0)  # the Night Watch camp's watch spot
D_AT = (-10600.0, -1210.0)  # Darkshire's watch spot
DODDS_CAMP = (-10903.0, -377.5)
ELLO_G = 4186
FELS_G = 5126
FB_S = FLOOR.go(0, S_AT[0], S_AT[1], 94.5, "the Setup's start, 21.5 yd (3D) from the trigger centre, on the ramp south-east of it")
FB_G = FLOOR.go(0, G_AT[0], G_AT[1], 48.4, "the Grove hop, 32 yd from the Corrupter's spot")
FB_C = FLOOR.go(0, C_AT[0], C_AT[1], 41.4, "the camp's watch spot: 21 yd from Blomberg's summon, 26 yd from the road")
FB_D = FLOOR.go(0, D_AT[0], D_AT[1], 27.7, "Darkshire's watch spot: 30 yd from Selkin's point, 45 yd from Stitches' last point")
Q_ELLO, QT_ELLO = 252, "Translation to Ello"
LETTER = 3248  # 252's reward, Translated Letter from The Embalmer: max_count 1 (item_template, world update 20260505222630)
Q_NC, QT_NC = 8735, "The Nightmare's Corruption"
FRAGS = (21146, 21147, 21148)
CORR, CORR_E = "Twilight Corrupter", 15625
MAXHP_CORR = 1000616  # his health (the FALLBACK's 1100000 is above it)
FELS, FELS_E = "Commander Felstrom", 771
ELLO = "Lord Ello Ebonlocke"
STITCHES = "Stitches"
CRIER = "Town Crier"
MAXHP_FELS = 1382  # health_min / health_max of 771 as the dated update of 2026-05-10 sets them (the base table's 1162 is overwritten)
GM_HIT_SPELL = 585  # Smite (Rank 1), holy: `.damage N 1 585` is the spell form, which opens no swing of One's (the plain form is a melee hit)
FB_SW = "Watcher Sarys", "Watcher Corwin"  # the two watchers summoned at Stitches' point 61, by their full names
DODDS, PAIGE = "Watcher Dodds", "Watcher Paige"
PAIGE_CAMP = (-10906.2, -376.0)
K_WALK = (-10343.4, -485.4)  # on the line from G to the Corrupter's spot, 8.4 yd short of it: inside the client's 28 yd, so the fight tick selects him
# where the Night Watch meets Stitches: Watcher Sarys and Corwin, summoned at his point 61 (`dw:443-444`, -10574.3 -1179.1 and -10575.1 -1170.1), stand
# just past his point 64 (-10593.9 -1177.6), and he dies there to them before his last point (-10560.3 -1187.8): i1-20261115-122752 at -10588.7
# -1174.9 (wire `hp- 412 0/14516` 12:49:10, 56 s after their first blow), w1-20261115-125331 at -10589.6 -1175.2, 31 yd short of it on both modes
WATCH_FIGHT = (-10588.7, -1174.9)
WATCH_WALK = (-10591.4, -1182.6)  # on the line from D to WATCH_FIGHT, 8.2 yd short of it and 5.6 yd off his road at point 64
FB_W = FLOOR.go(0, WATCH_WALK[0], WATCH_WALK[1], 27.3, "the fight spot by Stitches' point 64, 8.2 yd short of where the Night Watch meet him")

TXT = {  # the monster record: a plain word of each text (benilla's client: unverified)
    "wh": "See what the Nightmare brings",
    "11269": "The Nightmare cannot be stopped",
    "277": "I HUNGER",
    "278": "ROARRRRR",
    "89": "Rouse and to arms",
    "90": "overrun the Night Watch camp",
    "91": "gather in the center of town",
    "92": "The abomination has come",
    "93": "The beast is slain",
    "276": "Beware! Beware!",
    "66163": "The abomination is coming",
    "549": "Make Way",
    "265": "scouts report strange activity",
    "63": "Undead are crawling all over the land",
    "sw": "swallows their soul",
}


def _pat():
    return "trtPat = { " + ", ".join("['%s'] = '%s'" % (k, v.replace("'", "\\'")) for k, v in TXT.items()) + " } "


LUA_DW = (
    _pat() + "trtSay = {} trtCnt = {} trtSpk = {} trtTm = {} trtDie = {} trtDieN = 0 "
    # the record: monster says, yells, emotes and whispers (the time of the first hearing, every hearing's time, the count, the speaker), the `.gps` parse,
    # the "X dies." lines, One's blows
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_MONSTER_SAY', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_WHISPER', 'CHAT_MSG_SYSTEM', "
    "'CHAT_MSG_COMBAT_HOSTILE_DEATH', 'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'CHAT_MSG_COMBAT_SELF_HITS', 'CHAT_MSG_COMBAT_SELF_MISSES' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(tostring(arg1), 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    # `.npc info`: the selected creature's guid counter (its database guid for a spawn) and its dynamic flags (bit 1: lootable)
    "local _, _, g = string.find(tostring(arg1), 'Guid: (%d+)%)') if g then trtNG = tonumber(g) end "
    "local _, _, df = string.find(tostring(arg1), 'Dynamic Flags: (%d+)') if df then trtNDF = tonumber(df) end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(tostring(arg1), '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 trtDieN = trtDieN + 1 end "
    "elseif event == 'CHAT_MSG_COMBAT_SELF_HITS' or event == 'CHAT_MSG_COMBAT_SELF_MISSES' then trtHL = GetTime() "
    "else for k, p in pairs(trtPat) do if string.find(tostring(arg1), p, 1, true) then trtCnt[k] = (trtCnt[k] or 0) + 1 "
    "trtTm[k] = trtTm[k] or {} table.insert(trtTm[k], GetTime()) "
    "if not trtSay[k] then trtSay[k] = GetTime() trtSpk[k] = tostring(arg2) end end end end end) end "
    "trtSay = {} trtCnt = {} trtSpk = {} trtTm = {} trtDie = {} trtDieN = 0 return 'watch' end "
    # the first hearing of a text against a Lua clock `b`, and the n-th hearing
    "function trtsayat(k, b, lo, hi) local t = trtSay[k] if not t then return 'dw say' .. k .. '=none' end if not b then return 'dw say' .. k .. '=nobase' end "
    "local d = t - b if d >= lo and d <= hi then return 'dw say' .. k .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'dw say' .. k .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtnth(k, n, b, lo, hi) local l = trtTm[k] local t = l and l[n] if not t then return 'dw nth' .. k .. '#' .. n .. '=none' end "
    "if not b then return 'dw nth' .. k .. '#' .. n .. '=nobase' end local d = t - b "
    "if d >= lo and d <= hi then return 'dw nth' .. k .. '#' .. n .. '=ok dt=' .. string.format('%.1f', d) end "
    "return 'dw nth' .. k .. '#' .. n .. '=off dt=' .. string.format('%.1f', d) end "
    "function trtyes(k) return 'dw said ' .. k .. '=' .. (trtSay[k] and 'yes' or 'no') .. ' n=' .. tostring(trtCnt[k] or 0) .. ' |' end "
    # the dialogs of a quest by its title (benilla's gossip lists give two values per quest)
    "function trtturnin(t) if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then GetQuestReward(1) return 'reward' end "
    "if QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then CompleteQuest() return 'progress' end "
    "if QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then for i = 1, GetNumActiveQuests() do "
    "if string.find(tostring(GetActiveTitle(i)), t, 1, true) then SelectActiveQuest(i) return 'greeting' end end return 'none' end "
    "if GossipFrame and GossipFrame:IsVisible() then local a = { GetGossipActiveQuests() } for i = 1, table.getn(a), 2 do "
    "if string.find(tostring(a[i]), t, 1, true) then SelectGossipActiveQuest((i + 1) / 2) return 'gossip' end end end return 'none' end "
    "function trtdlg() local t if QuestFrameRewardPanel and QuestFrameRewardPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameProgressPanel and QuestFrameProgressPanel:IsVisible() then t = GetTitleText() "
    "elseif QuestFrameGreetingPanel and QuestFrameGreetingPanel:IsVisible() then t = GetActiveTitle(1) "
    "elseif GossipFrame and GossipFrame:IsVisible() then t = GetGossipActiveQuests() end return 'dw dlg=' .. tostring(t) end "
    # the count of an item in the bags (a bag scan: benilla's 1.12 API has no GetItemCount); a loot window's rows taken
    "function trtcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do "
    "local l = GetContainerItemLink(b, s) if l and string.find(l, 'item:' .. id .. ':', 1, true) then "
    "local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function trtloot() local n = GetNumLootItems() if not n or n < 1 then return 'dw loot=none' end for i = n, 1, -1 do LootSlot(i) end return 'dw loot=' .. n end "
    # the follow tick and the click's reach (the client's service range is 5.56 yd: five ticks inside 9.9 yd)
    "function trtfd(n, r) if UnitName('target') ~= n then TargetByName(n, true) return false end "
    "FollowUnit('target') return CheckInteractDistance('target', r) and true or false end "
    "function trtnear(n, nm) if trtfd(nm, 3) then trtNc = (trtNc or 0) + 1 else trtNc = 0 end return trtNc >= n end "
    # a unit by its full name selected alive or selected dead (a name pick takes the nearest unit of that name, a corpse too: it never cycles)
    "function trtpa(n) if UnitName('target') == n and UnitHealth('target') > 0 then return true end TargetByName(n, true) "
    "return UnitName('target') == n and UnitHealth('target') > 0 end "
    "function trtpd(n) if UnitName('target') == n and UnitHealth('target') <= 0 then return true end TargetByName(n, true) "
    "return UnitName('target') == n and UnitHealth('target') <= 0 end "
    "function trtlive(n) TargetByName(n, true) return UnitName('target') == n and UnitHealth('target') > 0 end "
    # a living unit of a name that a corpse of the same name stands beside: one press of the enemy cycler (TAB, living units only) per tick until it is selected
    "function trtpe(n) if UnitName('target') == n and UnitHealth('target') > 0 then return true end TargetNearestEnemy() "
    "return UnitName('target') == n and UnitHealth('target') > 0 end "
    # one tick of the read of the corpse that was selected when it died: the death deselects it and keeps it as the last target, so it is selected
    # again by TargetLastTarget (not by name: the nearest of the name may be another corpse); `.npc info` on a later tick than the pick (the server's
    # selection must be the corpse first); true once the reply's guid and flags are in
    "function trtnl(nm) if UnitName('target') == nm and UnitHealth('target') <= 0 then if trtNG and trtNDF then return true end "
    "if not trtNQ then trtNQ = true SendChatMessage('.npc info', 'SAY') end return false end "
    "trtNG = nil trtNDF = nil trtNQ = nil if not UnitExists('target') then TargetLastTarget() end return false end "
    # one `.gps` read per tick of a unit selected by name: true at the second reply within `r` yd (2D) of the point that comes 5 s or more after the first
    "function trtgq(nm, x, y, r) if UnitName('target') ~= nm then TargetByName(nm, true) return false end "
    "if trtGX then local d = math.sqrt((trtGX - x) ^ 2 + (trtGY - y) ^ 2) trtDl = d if d <= r then if not trtP1 then trtP1 = GetTime() "
    "elseif GetTime() - trtP1 >= 5 then return true end else trtP1 = nil end end "
    "trtGX = nil trtGY = nil trtGZ = nil SendChatMessage('.gps', 'SAY') return false end "
    # one tick of a fight: a living enemy within 28 yd (the client's range 4) selected (by the full names when `nm` is a list, else the nearest enemy), the
    # swing started only within 9.9 yd and again while no blow of One's has been read for 4 s, at most once in 2.5 s; the lab's FALLBACK blow
    # (`.aoedamage <dmg> 10`, the player's valid targets only) after `aoe` seconds of the fight, at most once in 5 s, counted in trtAoeN. No swing while a foe
    # still runs in (a swing beyond 9.9 yd is refused): the swing is started only inside it
    "function trtfg(nm, aoe, idle, dmg) local function ok() if not (UnitExists('target') and UnitCanAttack('player', 'target') and UnitIsEnemy('player', 'target') "
    "and UnitHealth('target') > 0 and CheckInteractDistance('target', 4)) then return false end if not nm then return true end "
    "for _, n in ipairs(nm) do if UnitName('target') == n then return true end end return false end "
    "if not ok() then trtFg0 = nil if nm then for _, n in ipairs(nm) do TargetByName(n, true) if ok() then break end end else TargetNearestEnemy() end "
    "if not ok() then ClearTarget() return idle and true or false end end "
    "trtFg0 = trtFg0 or GetTime() "
    "if aoe and GetTime() - trtFg0 >= aoe and GetTime() - (trtAoe or 0) >= 5 then trtAoe = GetTime() trtAoeN = (trtAoeN or 0) + 1 "
    "SendChatMessage('.aoedamage ' .. tostring(dmg or 20000) .. ' 10', 'SAY') end "
    "if CheckInteractDistance('target', 3) and GetTime() - (trtHL or 0) >= 4 and GetTime() - (trtSwT or 0) >= 2.5 then "
    "trtSwT = GetTime() trtSwN = (trtSwN or 0) + 1 AttackTarget() end return false end "
    # a unit by its full name: alive, a corpse, or gone (no unit of the name to select)
    "function trtst(n) ClearTarget() TargetByName(n, true) if UnitName('target') ~= n then return 'gone' end "
    "if UnitHealth('target') > 0 then return 'alive' end return 'corpse' end "
    # one tick of a corpse pick by `.npc info`: true once the selected corpse of the name has been read and is the wanted one (want 'first': the
    # spawn of database guid g; 'other': any other); else the corpse of the name is picked and read (the nearest one: a name pick does not cycle)
    "function trtni(nm, want, g) if trtNG and trtNDF and UnitName('target') == nm and UnitHealth('target') <= 0 and ((want == 'first') == (trtNG == g)) then return true end "
    "trtNG = nil trtNDF = nil TargetByName(nm, true) if UnitName('target') == nm and UnitHealth('target') <= 0 then SendChatMessage('.npc info', 'SAY') end return false end "
    "trtNc = 0 trtAoeN = 0 trtSwN = 0 return 'dw helpers'")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-zone-duskwood loaded) and on a rows world (rows run: i3 / w1, the module not loaded: "
    "the units run their template AI, the trigger, the walk and the turn-in their base rows, until the rows package of SHEET 8.3 R1 is applied). The world picks the "
    "mode; the card neither cleans nor switches it. Quote keys: dw = modules/mod-zone-duskwood/src/duskwood.cpp, esc = src/game/AI/ScriptedEscortAI.cpp, "
    "swp = the script_waypoint rows of 412 and 1100, w0507 / w0510 = the dated world updates of 2026-05, rel / qss / qes / cmt / cms / bt / aie / ais / cs / st / fac / at "
    "/ sat / loot = the base tables as SHEET 1 lists them; the rows of SHEET 1 (W, TC, ST, FE, EL, Q) are cited in the quotes. Setup is the shortest legal way to the subject "
    "(the hops, god mode, the premises, the clears); the walks into the trigger, the turn-ins, the fights and the loot are a player's, GM off. A quest's server state is read "
    "by `.quest status` (never `.quest complete` as a premise). The speakers' lines as benilla shows them are unverified until a first run, so the monster record matches a "
    "plain word of each text and the chat clauses a tolerant phrase. A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player "
    "is not); the trigger does not fire for a GM, so every walk into it is a player's. Every window hangs on a mark set inside its own step and ends inside it; a chat or "
    "Lua forbid has a `.gps` reply or a Lua read inside its window. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The fights: a swing starts "
    "only within 9.9 yd and again while no blow has been read for 4 s; the lab's FALLBACK blow `.aoedamage` is named where it stands and its count is recorded; deaths "
    "are the combat log's \"X dies.\" lines only. THE FIXED BEHAVIOUR IS JUDGED (decisions of 2026-11-15): the module is fixed and the rows copy the fix for the defects a "
    "player sees -- the trigger does not fire for a GM and whispers only at the summon (item 5), the soul swallow (item 1), a failed Aura of Rot does not stop the melee "
    "(item 2), Dodds and Paige go home after Stitches dies (item 3), a Stitches removed without dying does not lock Ello (item 4), Ello says 63 on the row's timer "
    "(item 10). The module fix has landed (fork/1181dev 51470d369, live on i1 / i2 / w2 from build 0123e049); the steps that judge it are named per card below, "
    "and no step is expect-failed on a C++ world. Items 6, 7 and 8 are notes, never met by a card. No KNOWN FAILS: the rows package of SHEET 8.3 (R1, update 20261118070000) "
    "is applied on all five worlds, so every step is judged on both modes. Open, never accepted: D9 (Stitches' hardcore rule needs a core hardcore condition; the 50 yd rule is not copied); the fixes no card can meet "
    "-- item 2 (a failed Aura of Rot: in melee reach the cast never fails for a player without a class ability), item 3 (Stitches kills Dodds and Paige at the "
    "camp before his own death, so none is alive to be sent home) and item 4 (Stitches removed without dying: only a "
    "GM removes him) -- are open fixes read in the code, not accepted. Item 1 (the soul swallow) is judged in dw-corrupter with a mortal second player; One keeps god "
    "mode. D11: Felstrom's first body cannot be looted on either mode, its loot recipient cleared on both (the rows' SET_LOOT_BLOCK, R1, with the core flag SET_LOOT_BLOCK datalong2 that also clears the recipient, update 20261118320000). No old card covers this module. `depends` holds the "
    "module, the runner and the rows updates.")
SETUP_WHY = "the fixed cost of a run: the hop to the subject, god mode, the premises and the world proof"


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def click(guid, c=None):
    return A({"click": guid}, c)


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window, else the judge cannot tell silence from a dead log: a `.gps` reply puts one there.
    The lead selects himself first (`.gps` reads the selection); a plain wait, not a wait_for, so a missing reply leaves the forbids cannot judge."""
    return [mark(mk), lua("TargetUnit('player') return 'self'", "FALLBACK, a GM read's target: the lead himself (`.gps` reads the selection)"),
            say(".gps", "FALLBACK, a GM read: a chat line inside the window the chat forbid needs"), w(2), mark(mk + "e")]


def status_read(tag, qid, what):
    return [SELF, w(0.5), mark(tag), say(".quest status %d" % qid, "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e"), NO_TARGET, w(0.5)]


def aiinfo_read(tag, what):
    return [mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            wait_for("chat", "AIName: ", 20, after=tag), w(0.5), mark(tag + "e")]


def aiinfo_checks(tag, cls, who, row_note):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the module's GetAI) or %s (the rows world: %s); neither, "
                    "and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def lab_proof():
    """No knob boss stands here, so there is no `.npc aiinfo` to read the build from before the subject exists: the mark alone sets where `lab = false`
    is judged, the chat to the step's end, which no knob line may hold."""
    return [mark("ai", "the build proof: no knob boss stands here; `lab = false` is judged on the chat from here to the step's end (no test-knob line)")]


def walk(x, y, c):
    return A({"walk_to": [x, y]}, c)


def near_read(tag, x, y, r, what):
    """One's own place by `.gps` on himself (GM off: the command asks the account's level): 'dw <tag> ok|off d=' against a point, 2D."""
    return [lua("trtGX = nil trtGY = nil trtGZ = nil TargetUnit('player') return 'self read'", "the lead's own place: the `.gps` reads the selection, him"),
            w(0.5), mark(tag), say(".gps", "FALLBACK, a GM read: the lead's place, %s" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if not (trtGX and trtGY) then return 'dw %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if d <= %d then return 'dw %s ok d=' .. string.format('%%.1f', d) end return 'dw %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, r, tag, tag), what),
            w(1), mark(tag + "e")]


def unit_gps(tag, x, y, near, what, lo=None):
    """`.gps` on the selected unit (it answers with the unit's own place), its distance (2D) to a point as 'dw <tag> ok|off'; with `lo` the distance
    must lie between `lo` and `near`."""
    ok = "d <= %d" % near if lo is None else "d <= %d and d >= %d" % (near, lo)
    return [lua("trtGX = nil trtGY = nil trtGZ = nil return 'gps clear'", "the last `.gps` reply goes"), w(0.5), mark(tag),
            say(".gps", "FALLBACK, a GM read: %s" % what), wait_for("chat", "X: ", 20, after=tag), w(0.5),
            lua("if not (trtGX and trtGY) then return 'dw %s noread' end local d = math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) "
                "if %s then return 'dw %s ok d=' .. string.format('%%.1f', d) end return 'dw %s off d=' .. string.format('%%.1f', d)" % (tag, x, y, ok, tag, tag), what),
            w(1), mark(tag + "e")]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def near_click(name, click_target, click_c, what=""):
    """The player's way to a click on a unit: selected, followed into the client's 9.9 yd and on for 2 s more (five ticks inside 9.9 yd), so he is within
    the 5.56 yd the client's quest-giver cursor needs, then the click."""
    return pick_unit(name) + [
        lua("trtNc = 0 return 'dw near armed'", "the follow's tick count starts afresh"),
        until("return trtnear(5, '%s')" % esc(name), every=0.5, mx=80,
              c="the lead follows %s%s (FollowUnit, a player's) until he has been within 9.9 yd of him for five ticks in a row (2 s of follow: the client's "
                "service range is 5.56 yd), at most 40 s" % (name, what)),
        A({"click": click_target}, click_c), w(1)]


def P_FLAG(text, tag, quote):
    return E(text, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote=quote)


def setup_open(hop, what, clear=False):
    """The first part of every Setup: GM on, the helpers, god mode, the hop, the wait for the streaming."""
    acts = [mark("s0"), say(".gm on"), w(1), lua(LUA_DW, "the card's Lua helpers: the monster record, the dialogs, the follow and fight ticks"),
            lua("trtS0 = GetTime() return trtwatch()", "the monster record, the deaths and the `.gps` parse are armed; the Setup's clock"),
            say(".god on", "FALLBACK, setup: god mode on in every card"), w(1),
            say(hop, "FALLBACK, setup: the one hop to %s" % what), w(8)]
    return acts


def pali_summon(tag, what):
    """Two is a bot of One's group: a hop leaves her where she stood, so the second player is summoned to One and read (30 yd, CheckInteractDistance 4)."""
    return [say(".summon %s" % TWO, "FALLBACK, setup: the second player stands at One (a bot cannot follow a hop of 300 yd)"), w(5),
            mark(tag), lua("if UnitName('party1') ~= '%s' then return 'dw pali=absent' end return 'dw pali=' .. (CheckInteractDistance('party1', 4) and 'near' or 'far')" % TWO,
                           what), w(1), mark(tag + "e")]


AUTO_LOOT = "CloseLoot() SetCVar('autoLootDefault', '%s') return 'autoloot %s'"

GM_OFF = [say(".gm off", "One is a player again: the accepts, the walk, the uses, the gossips, the fights, the loot and the turn-ins are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.quest status` / `.gps` take the server's selection, One")
NO_TARGET = lua("ClearTarget() return 'clear'", "the client target goes (the server selection stays)")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var`."""
    return until("return GetTime() - %s >= %g" % (var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


# ---------------------------------------------------------------------------------------------------------------------------------------- dw-corrupter
WH = "See what the Nightmare brings"


def P_WH():
    return E("dw said wh=yes", "lua", after="a1r", before="a1re", mn=1, premise=True,
             quote="the trigger summoned him: Enter heard the whisper at the summon; otherwise (rows today: no trigger row) there is no Corrupter and the step cannot be judged")


def P_PALI(tag):
    return E("dw pali=near", "lua", after=tag, before=tag + "e", mn=1, premise=True,
             quote="Two stands within 30 yd of One (the Corrupter must never lose his last foe to Creature of Nightmare: with One charmed he would reset); otherwise cannot judge")


def P_NOEVADE(a, b, tail=""):
    return F("hp+ %d %d/%d " % (CORR_E, MAXHP_CORR, MAXHP_CORR), "wire", after=a, before=b, premise=True,
             quote="the Corrupter did not evade (an evade heals him to his full %d): with One charmed he keeps Two as his foe only if she is on his threat list "
                   "(the charm clears the charmed player's threat, `SpellAuras.cpp` HandleModCharm); an evade leaves the step cannot judge%s" % (MAXHP_CORR, tail))


def reset_wh():
    return lua("trtCnt['wh'] = nil trtSay['wh'] = nil trtSpk['wh'] = nil trtTm['wh'] = nil return 'dw wh reset'", "the whisper's record starts afresh")


def card_corrupter():
    S = {n: "s%d" % (i + 1) for i, n in enumerate(["Gm", "Enter", "Again", "Grove", "Fight", "Swallow", "Kill", "Loot", "After"])}
    # Setup: god mode, Two, the quest and the fragments, the start spot
    acts = setup_open(FB_S, "S, 21.5 yd (3D) from the trigger centre: no game_tele names the place; the Grove has no hostile spawn within 45 yd of it (offline table)")
    acts += [SELF, w(0.5), say(".quest add %d" % Q_NC, "FALLBACK, setup: the quest is the premise, not the subject (the accept is not played)"), w(1)]
    acts += status_read("qs", Q_NC, "Q4: the quest as the server holds it (INCOMPLETE: the three fragments below leave only 21149)")
    acts += [SELF, w(0.5)]
    for f in FRAGS:
        acts += [say(".additem %d 1" % f, "FALLBACK, setup: one of the three other fragments, so 21149 completes 8735"), w(0.5)]
    acts += [NO_TARGET, w(0.5)]
    acts += pali_summon("pa", "a record: Two beside One, the second player of the group")
    acts += [lua("SetLootMethod('freeforall') return 'dw lootm set'",
                 "One, the party's leader, sets free for all: under group loot the epic 21149 goes to a roll, not to the looter "
                 "(i3-20261115-122923: \"Everyone passed on: [Fragment of the Nightmare's Corruption]\" at the Loot step)"), w(1.5),
             mark("lm"), lua("return 'dw lootm=' .. tostring(GetLootMethod())", "the party's loot rule read back"), w(0.5), mark("lme")]
    acts += list(GM_OFF) + [w(2)]
    acts += lab_proof()
    acts += [mark("sw"), reset_wh()] + gps_probe("sg") + [mark("su")]
    chk = [E("Quest ID: %d - [INCOMPLETE]" % Q_NC, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="Q4: 8735 is open and incomplete after `.quest add` (the fragments are not added yet); otherwise cannot judge (the card needs the quest and the Alliance-neutral flow)"),
           P_PALI("pa"),
           E("dw lootm=freeforall", "lua", after="lm", before="lme", mn=1, premise=True,
             quote="the party loots free for all (`GetLootMethod`), so the loot click takes 21149 itself; otherwise TC14 cannot be judged"),
           F(WH, "chat", after="sw", before="su", quote="no whisper while One stands outside the trigger (S is 21.5 yd from the centre, outside its 10 + 5 yd): a `.gps` reply is inside the window"),
           FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: god mode, 8735 with three fragments, Two beside One, one hop to S outside the trigger", acts, chk, control=True)

    # Gm: a GM in the trigger (item 5)
    acts = [say(".gm on", "FALLBACK: One is a GM for this step only (the trigger does not fire for a GM)"), w(1), mark("g0"), reset_wh(),
            walk(TRIG[0], TRIG[1], "TC2 / item 5: One walks into the trigger as a GM")]
    acts += [w(3)] + near_read("gn", TRIG[0], TRIG[1], 12, "the lead stands in the trigger's centre (GM)")
    acts += [w(3)] + lread("g1", "return trtyes('wh')", "the whisper's record after the GM stood in the trigger")
    acts += [walk(S_AT[0], S_AT[1], "One leaves the trigger again before he is a player"), w(1)] + GM_OFF + [w(2)] + gps_probe("gp")
    chk = [E("dw gn ok", "lua", after="gn", before="gne", mn=1, premise=True, quote="One stood in the trigger's centre (within 12 yd by `.gps`) as a GM; otherwise cannot judge"),
           F("dw said wh=yes", "lua", after="g1", before="g1e",
             quote="item 5 (the fixed behaviour): the trigger does not fire for a GM, so no whisper while One, a GM, stands in it (`MiscHandler.cpp:770-804` gets the GM test; fixed in the module (fork/1181dev 51470d369), the rows copy it)"),
           F(WH, "chat", after="g0", before="gpe",
             quote="item 5: and no whisper line in the chat log from the GM's walk in to the end (a `.gps` reply is inside the window)")]
    s_gm = Step("Gm", "One, a GM, walks into the trigger: nothing fires (item 5)", acts, chk, timeout=180)

    # Enter
    acts = [reset_wh(), walk(S_AT[0], S_AT[1], "One at S, a player (GM off, visible)"), walk(TRIG[0], TRIG[1], "TC1: One walks into the trigger as a player"),
            mark("a1"), lua("trtA = GetTime() return 'dw a1 clock'", "the arrival's clock")]
    acts += [w(6)] + near_read("en", TRIG[0], TRIG[1], 12, "the lead stands in the trigger's centre")
    acts += lread("a1r", "return trtyes('wh') .. ' ' .. trtsayat('wh', trtA, -10, 4) .. ' spk=' .. tostring(trtSpk['wh']) .. ' |'",
                  "TC1 / TC5: the whisper as the monster record holds it: how many, the first one's time against the arrival (-10 .. +4 s) and the speaker")
    acts += [lua("trtOK = (trtCnt['wh'] or 0) >= 1 return 'dw ok=' .. tostring(trtOK)", "the later steps run only when the Corrupter was summoned (a rows world has none: they would only wait)"), w(0.5)]
    chk = [E("dw en ok", "lua", after="en", before="ene", mn=1, premise=True, quote="One stands in the trigger's centre (within 12 yd by `.gps`); otherwise cannot judge"),
           E("dw said wh=yes n=1 |", "lua", after="a1r", before="a1re", mn=1,
             quote="TC1 / TC5: the whisper comes once, at the summon: exactly one in the monster record (the C++ summon, `dw:56-59`; D1 / D3: rows have no trigger row, R1)"),
           E("dw saywh=ok", "lua", after="a1r", before="a1re", mn=1,
             quote="TC5: its time is within -10 .. +4 s of the arrival (the trigger fires on the way in); benilla, unverified"),
           E("spk=Twilight Corrupter |", "lua", after="a1r", before="a1re", mn=1,
             quote="TC5: the whisper's speaker is \"Twilight Corrupter\" (benilla, unverified)")]
    s_enter = Step("Enter", "One walks into the trigger as a player: one whisper at the summon (TC1, TC5)", acts, chk, timeout=240)

    # Again
    acts = [reset_wh(), walk(S_AT[0], S_AT[1], "One walks out of the trigger again"), w(1), walk(TRIG[0], TRIG[1], "item 5: One walks into the trigger a second time")]
    acts += [mark("a2"), w(6)] + near_read("ag", TRIG[0], TRIG[1], 12, "the lead stands in the trigger's centre again")
    acts += lread("a2r", "return trtyes('wh')", "item 5: the whisper's record of the second entry")
    acts += gps_probe("a2p")
    chk = [E("dw ag ok", "lua", after="ag", before="age", mn=1, premise=True, quote="One stands in the trigger's centre again (within 12 yd by `.gps`); otherwise cannot judge"),
           P_WH(),
           E("dw said wh=no n=0 |", "lua", after="a2r", before="a2re", mn=1,
             quote="item 5 (the fixed behaviour): the second entry does not whisper (the whisper comes only at the summon, and a Corrupter lives within 350 yd, `dw:41`); fixed in the module (fork/1181dev 51470d369), the rows copy it"),
           F(WH, "chat", after="a2", before="a2pe", quote="item 5: and no whisper line in the chat log from the second entry to the end (a `.gps` reply is inside the window)")]
    s_again = Step("Again", "One walks into the trigger a second time: no second whisper (item 5)", acts, chk, timeout=240)

    # Grove
    acts = [mark("gh"), say(".gm on", "FALLBACK, the 316 yd of road down to the Grove is a hop (a walk is not planned until the way is known)"), say(FB_G, "FALLBACK: the hop to G, 32 yd from the Corrupter's spot"),
            w(8)] + list(GM_OFF) + [w(2)]
    acts += pali_summon("pg", "a record: Two beside One again, the second player of the group")
    acts += [pick(CORR, every=0.5, mx=16), w(0.5)]
    acts += aiinfo_read("gai", "the selected Twilight Corrupter")
    acts += unit_gps("gk", K_AT[0], K_AT[1], 8, "TC3: the Corrupter's place, against his summon spot (-10335.9, -489.05)")
    acts += [NO_TARGET, w(0.5), mark("gz")]
    chk = [P_WH(), P_PALI("pg"),
           E("seen %d " % CORR_E, "wire", after="gh", before="gz", mn=1, mx=1, per_unit=True,
             quote="TC3 / TC4: exactly one Twilight Corrupter 15625 guid is seen from the hop to the end of the step, after two entries (`dw:41-53`: none while one lives within 350 yd); D1: rows have none (R1)"),
           E("dw gk ok", "lua", after="gk", before="gke", mn=1,
             quote="TC3: `.gps` with him selected: within 8 yd of the summon spot (-10335.9, -489.05); D1 (R1)")]
    chk += aiinfo_checks("gai", ("npc_twilight_corrupterAI", ["AggressorAI", "CreatureEventAI"]), "the Corrupter", "AggressorAI today (ai_name ''), CreatureEventAI after R1")
    s_grove = Step("Grove", "One and Two hop to the Grove: exactly one Corrupter at his spot, his AI class read (TC3, TC4, W2)", acts, chk, timeout=240)

    # Fight
    GATE = "if not trtOK then return true end "
    acts = [lua("trtAoeN = 0 trtSwN = 0 trtHL = nil trtFg0 = nil trtF = nil trtCnt['11269'] = nil trtSay['11269'] = nil trtSpk['11269'] = nil return 'dw fight armed'",
                "the fight's counts start afresh"),
            walk(K_WALK[0], K_WALK[1], "One walks 24 yd from G toward the Corrupter (to 8.4 yd of his spot): the fight tick selects only within the client's 28 yd, and G is 32 yd away"),
            until("if not trtOK then return true end return trtpa('%s')" % CORR, every=0.5, mx=24, c="the Corrupter selected alive by his full name"), w(0.5),
            A({"melee": True}, "One holds melee with him the player's way: turned, in reach, never swinging from beyond 9.9 yd"),
            FACE, w(1, "One turns to him before the first swing: the walk can end with him behind One, and a swing in the same instant as the hold's turn "
                       "is refused (i3-20261115-155622 wire 16:00:46.142 `swing refused: facing`, the turn of -180 deg at the same millisecond)"),
            until(GATE + "trtfg({'%s'}, nil, false) return trtHL ~= nil and GetTime() - trtHL < 3" % CORR, every=0.5, mx=120, mk="f",
                  c="the swing loop: a swing only within 9.9 yd, restarted until a combat-log blow of One's lands; mark f at the first blow"),
            lua("trtF = GetTime() return 'dw f clock'", "f's clock"),
            until(GATE + "trtfg({'%s'}, nil, false) return GetTime() - trtF >= 45" % CORR, every=0.5, mx=130, mk="f45",
                  c="the fight to f+45 (Two fights beside One; no FALLBACK blow before the Kill step); the loop swings again while no blow has been read for 4 s")]
    acts += lread("fr", "return trtsayat('11269', trtF, -15, 3) .. ' spk=' .. tostring(trtSpk['11269']) .. ' swings=' .. tostring(trtSwN or 0) .. ' tt=' .. tostring(UnitName('targettarget')) .. ' |'",
                  "TC8 / TC11: the aggro yell against the first blow (-15 .. +3 s: the aggro comes as One walks in), its speaker, the swings and the Corrupter's target (a record, not judged, TC11)")
    chk = [P_WH(), P_PALI("pg"), P_NOEVADE("f", "fre"),
           E("dw say11269=ok", "lua", after="fr", before="fre", mn=1,
             quote="TC8: \"The Nightmare cannot be stopped!\" (11269) is in the monster record within -15 .. +3 s of the first blow (`dw:101-108`; benilla, unverified); D1 (R1)"),
           E("spell 25805 by %d" % CORR_E, "wire", anchor="attack start by %d on " % CORR_E, anchor_log="wire", after=S["Fight"], plus=5, within=14, mn=1,
             quote="TC9: the first Soul Corruption 25805 comes 5-19 s after his aggro (`dw:86-93` Reset sets 6-18 s, `dw:116-124` counts it down only while he "
                   "has a victim: the clock is his first `attack start`, which comes as One walks in, before One's first blow; i2-20261115-123301: aggro "
                   "12:37:36.562, first blow 12:37:39); D2 (R1 retimes the rows' 9-16 / 5-9 s)"),
           F("spell 25805 by %d" % CORR_E, "wire", anchor="spell 25805 by %d" % CORR_E, anchor_log="wire", after=S["Fight"], plus=1, within=18,
             quote="TC9: the next Soul Corruption comes at least 19 s after the first (20-30 s, `dw:131-137`): none in the 18 s after the first one's packet; D2 (the rows' 5-9 s break it until R1)"),
           E(" 25806 x", "wire", any_=["spell 25806 by %d " % CORR_E], anchor="attack start by %d on " % CORR_E, anchor_log="wire", after=S["Fight"], plus=9,
             within=12, mn=1,
             quote="TC10: Creature of Nightmare 25806 is on One or Two 9-21 s after his aggro (`dw:86-93`: first 10-20 s from Reset, counted only while he has a "
                   "victim, `dw:116`; i2-20261115-123301: aggro 12:37:36.562, the charm 12:37:47.594, 2 s before the old first-blow window opened; the wire's `aura+ <who> 25806 x<n>` line of either, "
                   "`player` or `player-<guid>`, or the cast's own line: tolerant of the stack form); D2 (R1)")]
    s_fight = Step("Fight", "One and Two fight the Corrupter for 45 s: the aggro yell, Soul Corruption's timing, the charm (TC8, TC9, TC10)", acts, chk, timeout=300)

    # Swallow (item 1): Two, mortal for this step only, dies to the Corrupter
    CH = "local function ch(u) local ok, c = pcall(UnitIsCharmed, u) return ok and c end "
    ME = "UnitName('player')"
    acts = [lua("trtCnt['sw'] = nil trtSay['sw'] = nil trtSpk['sw'] = nil trtTm['sw'] = nil trtCS = nil trtCW = nil trtCU = nil trtCUt = nil trtTD = nil trtTC = nil return 'dw sw reset'",
                "the swallow's record and the charm watch start afresh"), mark("sw0"),
            A({"melee": True}, "One holds melee with him the player's way while the charms run out"),
            until(GATE + CH + "trtfg({'%s'}, nil, false) return not ch('player') and not ch('party1')" % CORR, every=0.5, mx=60,
                  c="One fights on until neither One nor Two is charmed (at most 30 s): a charmed One would strike Two, and the kill must be the Corrupter's"),
            A({"melee": False}, "One stops his swing: from here on he deals no blow, so he gains no threat"), w(0.5),
            until(GATE + CH + "if trtCW then if ch('party1') then if UnitName('target') == '%s' then trtCU = 'two' return true end "
                  "TargetUnit('party1') return false end trtCW = nil trtCS = nil return false end "
                  "if ch('player') then if trtCS then trtCU = 'one' return true end return false end "
                  "if ch('party1') then if trtCS then trtCW = true TargetUnit('party1') end return false end trtCS = nil "
                  "if UnitName('target') ~= %s then TargetUnit('player') return false end trtCS = true return false" % (TWO, ME),
                  every=0.25, mx=800, mk="cu",
                  c="One waits, no swing, his selection on himself, for a fresh Creature of Nightmare 25806 on One or on Two (a charmed tick right after "
                    "a tick with both free and One selected), at most 200 s: the cast picks One or Two at random every 35-40 s (`dw:146-156`; "
                    "i1-20261115-184740: One 18:52:42.934, Two 18:53:19.523, One 18:53:57.962; i3-20261115-190327: Two 19:07:57.770, One "
                    "19:08:35.107). A charmed client's target cannot change (i3-20261115-172721: the charm landed on One 2.4 s after the charm gate, "
                    "at 17:32:38.836; Two's `.gps`, `.combatstop` and `.modify hp` then missed, and the `.god off` fell to One: \"Mode GOD : [OFF]\" "
                    "17:32:57.429, One died at 17:33:21.974), so the selection is put on One before the charm; a fresh charm on Two, with One free, "
                    "moves the selection to her and waits for it there; mark cu at the charm"),
            lua(CH + "trtCUt = GetTime() if trtOK and trtCU == 'one' and ch('player') and UnitName('target') == %s then "
                "SendChatMessage('.unaura 25806', 'SAY') return 'dw cu=one unaura' end "
                "if trtOK and trtCU == 'two' and ch('party1') and not ch('player') and UnitName('target') == '%s' then "
                "SendChatMessage('.unaura 25806', 'SAY') return 'dw cu=two unaura' end return 'dw cu=none'" % (ME, TWO),
                "FALLBACK, named: the fresh charm taken off at once from whichever player it fell on (the server's selection: One, or Two with One "
                "free; chat is a charmed client's own). The next cast is 35-40 s away (`dw:153-154`), so Two's death below comes in a window with "
                "no charm on either player, and the module puts the charmed player's threat back as at the cast (`dw:129-140`)"),
            w(1),
            until(GATE + CH + "return not ch('player') and not ch('party1')", every=0.25, mx=20, c="both players free again (at most 5 s)"),
            lua(CH + "if not trtCU then return 'dw cu off=none' end if ch('player') or ch('party1') then return 'dw cu still=' .. trtCU end "
                "return 'dw cu off=' .. trtCU", "the charm's end as the client sees it: the charmed player is free again"), w(0.5), mark("cue"),
            mark("cs"),
            lua("if trtOK and trtCU then SendChatMessage('.combatstop ' .. %s, 'SAY') end return 'dw one combatstop'" % ME,
                "FALLBACK, named: One leaves the Corrupter's threat list by his own name (`HandleCombatStopCommand` takes a name: CombatStop and the "
                "hostile references deleted), so Two, on it by her own blows, is his only foe. One's blows outweigh hers (i2-20261115-123301: 65 "
                "blows of One's against 6 of hers), so without it he kept One from 12:38:23 to the step's end. It comes before Two is made mortal: in "
                "i3-20261115-155622 Two died to his first blow after `.god off` (16:01:38.288 `hp- player-12 0/2769 (-1)`), before the `.combatstop` "
                "(lua 16:01:40.521), which then left him no foe: he evaded (16:01:40.852 `hp+ 15625 1000616/1000616`)"), w(1),
            until(GATE + "return trtpa('%s')" % CORR, every=0.5, mx=12, c="the Corrupter selected alive by his full name"),
            walk(SB_A[0], SB_A[1], "One walks, no swing, to 6.5 yd west of the Corrupter's summon spot: the first leg of the walk that faces him east"),
            walk(SB_P[0], SB_P[1], "One stands beside the Corrupter's summon spot, facing east: there `.summon` put Two on his floor "
                                   "(i1-20261115-195147); in the grove's west part the server's floor under the point in front of him has holes and she "
                                   "lands 22-33 yd lower (i3-20261115-203420, four tries). The Corrupter, whose only foe is Two, comes to her beside One: "
                                   "the soul swallow is a text emote, heard only within the world's text-emote range (25 yd by default, `World.cpp` "
                                   "ListenRange.TextEmote; w2-20261115-172432: One about 40 yd off heard no emote)"), w(0.5),
            mark("tb"),
            lua("function trtsb() local t = GetTime() " + CH +
                "if not (trtOK and trtCU) then trtBR = trtBR or 'skip' return true end "
                "if UnitName('party1') ~= '%(two)s' then trtBR = 'absent' return true end "
                "if ch('player') or ch('party1') then trtBR = 'charm' return true end "
                "if trtBS == 0 then if trtBN >= 4 or t - (trtCUt or 0) > 25 then trtBR = trtBR or 'noread' return true end "
                "trtBN = trtBN + 1 SendChatMessage('.summon %(two)s', 'SAY') trtBT = t trtBS = 1 return false end "
                "if trtBS == 1 then if t - trtBT < 3 then return false end TargetUnit('player') trtBS = 2 trtBT = t return false end "
                "if trtBS == 2 then if UnitName('target') ~= %(me)s then TargetUnit('player') if t - trtBT > 5 then trtBS = 0 end return false end "
                "trtGX = nil trtGY = nil trtGZ = nil SendChatMessage('.gps', 'SAY') trtBS = 3 trtBT = t return false end "
                "if trtBS == 3 then if trtGX then trtOX = trtGX trtOY = trtGY trtOZ = trtGZ trtGX = nil TargetUnit('party1') trtBS = 4 trtBT = t "
                "elseif t - trtBT > 10 then trtBS = 0 end return false end "
                "if trtBS == 4 then if UnitName('target') ~= '%(two)s' then TargetUnit('party1') if t - trtBT > 5 then trtBS = 0 end return false end "
                "trtGX = nil trtGY = nil trtGZ = nil SendChatMessage('.gps', 'SAY') trtBS = 5 trtBT = t return false end "
                "if trtBS == 5 then if trtGX then local d = math.sqrt((trtGX - trtOX) ^ 2 + (trtGY - trtOY) ^ 2 + (trtGZ - trtOZ) ^ 2) trtBD = d "
                "trtBL = trtBL .. ' ' .. string.format('%%.1f/%%.1f', d, trtOZ - trtGZ) if d <= 11.1 then trtBR = 'near' return true end trtBR = 'far' trtBS = 0 "
                "elseif t - trtBT > 10 then trtBS = 0 end return false end return false end "
                "trtBS = 0 trtBN = 0 trtBR = nil trtBD = nil trtBL = '' trtOX = nil return 'dw sb armed'" % {"two": TWO, "me": ME},
                "the summon-and-read tick: Two summoned to One (FALLBACK, named), then after 3 s One's place and Two's place by the server's `.gps` "
                "(each only with its player selected: `.gps` reads the selection), their distance in three dimensions; far, and she is summoned "
                "and read again, at most four tries, a new try only within 25 s of the charm's removal (the next charm is 35-40 s after it, "
                "`dw:153-154`), and only while neither player is charmed. Soul Corruption 25805 (every 20-30 s, `dw:121-122`) knocks both "
                "players back at any moment: in i1-20261115-184740 it came 2.7 s after the summon (\"You are summoning\" 18:54:01.296, `start "
                "25805` 18:54:03.972) and threw One from -10383.9 -467.7 to -10405.8 -459.6 (track 18:54:04.044 .. 18:54:05.980) and Two under "
                "the Grove's floor; One's `.gps` read him in the air (18:54:04.870, Z 54.0) and Two's read her at Z 26.3 (18:54:05.660): `d=28.1`, "
                "the premise unmet with a single read. Not a client distance: after a summon CheckInteractDistance measured Two's old place "
                "(w2-20261115-155249: `dw two at=far` at 15:56:29.6 while on the server she stood beside One)"),
            until("return trtsb()", every=0.25, mx=240,
                  c="Two summoned beside One and read near, at most four tries and 60 s (a knock-back between the summon and the reads is summoned "
                    "and read again)"),
            lua("return 'dw two at=' .. tostring(trtBR or 'noread') .. ' d=' .. (trtBD and string.format('%.1f', trtBD) or 'none') .. "
                "' tries=' .. tostring(trtBN or 0) .. ' reads=' .. tostring(trtBL) .. ' |'",
                "Two within 11.1 yd of One in three dimensions at the last read (under the floor she is 20-33 yd below), the tries and every "
                "distance read with the height difference (One's Z minus hers)"), w(1), mark("tbe"),
            mark("tg"), lua("if trtOK then TargetUnit('party1') end return 'dw two selected'", "FALLBACK, a GM command's target: Two (the server's selection)"), w(0.5),
            lua(CH + "if trtOK and trtCU and not ch('player') and UnitName('target') == '%s' and UnitHealthMax('target') and UnitHealthMax('target') > 1 then "
                "SendChatMessage('.modify hp 1 ' .. UnitHealthMax('target'), 'SAY') end return 'dw two hp 1'" % TWO,
                "FALLBACK, named: Two's health to 1 of her own maximum while her god mode still holds (she cannot die before the command lands; only with Two "
                "selected: in i3-20261115-155622 it came after her death, the selection had gone, and it set One's: \"You changed HP of Onei to 1/2769\"), so "
                "the Corrupter's next blow or Soul Corruption kills her (no `.damage`: its killer would be One)"), w(1),
            lua(CH + "if trtOK and trtCU and not ch('player') and UnitName('target') == '%s' then SendChatMessage('.god off', 'SAY') end return 'dw two god off'" % TWO,
                "FALLBACK: Two's god mode off for this step only (One keeps his): Two is the player the Corrupter kills. Only with Two selected and One "
                "free: `HandleGodCommand` takes the selection if it is a player, else the speaker"), w(0.5),
            until(GATE + "return trtpa('%s')" % CORR, every=0.5, mx=12, c="the Corrupter selected again"),
            A({"melee": True}, "One stays by him, no swing, while she dies: a knock-back of Soul Corruption is walked back"),
            until(GATE + CH + "if ch('party1') then trtTC = true end if UnitIsDead('party1') or UnitIsGhost('party1') then trtTD = (UnitName('target') == '%s' and CheckInteractDistance('target', 4)) "
                  "and 'near' or 'far' return true end return false" % CORR, every=0.1, mx=600, mk="td",
                  c="One stands by, no swing, until Two is dead, at most 60 s (the Corrupter's next blow on her kills her); mark td at her death, read every "
                    "0.1 s: with her dead he has no foe and evades (his full heal came 0.33 s after his last foe went in i3-20261115-155622); One's "
                    "distance to him at that tick is recorded (within 28 yd: near), and any tick with Two charmed"),
            w(5)]
    acts += lread("sr", "return trtyes('sw') .. ' two=' .. ((UnitIsDead('party1') or UnitIsGhost('party1')) and 'dead' or 'alive') .. ' one_at_death=' .. tostring(trtTD) .. ' two_charmed=' .. (trtTC and 'yes' or 'no')",
                  "item 1: the swallow emote in the monster record, whether Two is dead, One's distance to the Corrupter at her death (a record), "
                  "and whether Two was charmed while she was mortal")
    acts += [say(".revive %s" % TWO, "FALLBACK, cleanup: Two lives again (by name: a released ghost is not selectable)"), w(2),
             say(".summon %s" % TWO, "FALLBACK, cleanup: Two back beside One"), w(4),
             mark("tn"), lua("TargetUnit('party1') return 'dw two selected'", "FALLBACK, a GM command's target: Two"), w(0.5),
             lua("if UnitName('target') == '%s' then SendChatMessage('.god on', 'SAY') end return 'dw two god on'" % TWO,
                 "FALLBACK, cleanup: Two's god mode on again for the rest of the card (only with Two selected)"), w(1.5), mark("tne")]
    chk = [P_WH(), P_NOEVADE("sw0", "tg", " (from the step's start to Two's god off: until then she cannot die. Not up to td: One left his threat list at cs, so with Two dead he has no foe and evades in the same tick, before the client's 0.1 s read marks td; i3-20261115-211751: her death and 21307 21:23:30.996, his heal to full 21:23:31.045. An evade while she is mortal leaves her alive, and two=dead cannot be met)"),
           E("aura- player 25806", "wire", after="cu", before="cue", mn=1, premise=True, when=["dw cu=one"], when_log="lua",
             quote="the charm fell on One and was taken off as it began (its `aura-` line), so no charm falls in the next 35 s (`dw:153-154`); otherwise there is no free window and the step cannot be judged"),
           E("dw cu off=two", "lua", after="cu", before="cue", mn=1, premise=True, when=["dw cu=two"], when_log="lua",
             quote="the charm fell on Two and was taken off as it began (her client reads her free again; the wire names her by a guid the card cannot know), so no charm falls in the next 35 s (`dw:153-154`); otherwise there is no free window and the step cannot be judged"),
           E("dw two at=near", "lua", after="tb", before="tbe", mn=1, premise=True,
             quote="Two stands beside One after the summon (within 11.1 yd, in three dimensions, both places by the server's `.gps`; summoned and read again up to four times, so a Soul Corruption knock-back between the summon and the reads is not read as her place); otherwise the Corrupter cannot reach her and the step cannot be judged"),
           E("Mode GOD : [OFF]", "chat", after="tg", before="sr", mn=1, premise=True,
             quote="Two's god mode went off (`HandleGodCommand`'s answer); otherwise she cannot die and the step cannot be judged"),
           E("two=dead", "lua", after="sr", before="sre", mn=1, premise=True, quote="Two died within 60 s at 1 health; otherwise nothing killed her and the step cannot be judged"),
           F("aura+ player 25806 ", "wire", after="tg", before="sre", premise=True,
             quote="One was not charmed while Two was mortal (a charmed One strikes her and the kill would be his); otherwise cannot judge"),
           F("two_charmed=yes", "lua", after="sr", before="sre", premise=True,
             quote="Two was not charmed while she was mortal (a charmed Two is no foe of his: with One off his threat list he would evade, and her death would not be his kill); otherwise cannot judge"),
           E("dw said sw=yes", "lua", after="sr", before="sre", mn=1,
             quote="item 1 (the fixed behaviour): the Corrupter's kill of a player gives the emote 11270 \"... squeezes the last bit of life out of <name> and swallows their soul\" "
                   "(`KilledUnit`; the old module's `dw:173-193` never fired); fixed in the module (fork/1181dev 51470d369), the rows copy it (`aie` 1562505); benilla, unverified"),
           E("spell 21307 by %d " % CORR_E, "wire", any_=["aura+ %d 21307 " % CORR_E], after="tg", before="sre", mn=1,
             quote="item 1 / TC12 (the fixed behaviour): and he casts Swell of Souls 21307 on himself (its launch or its aura on him); fixed in the module (fork/1181dev 51470d369), the rows copy it")]
    s_swallow = Step("Swallow", "Two, mortal for this step, dies to the Corrupter: the soul swallow emote and Swell of Souls (item 1)", acts, chk, timeout=480)

    # Kill
    acts = [mark("k0"), until("if not trtOK then return true end local ok, c = pcall(UnitIsCharmed, 'player') if ok and c then return false end return true", every=1, mx=25,
                  c="a charmed One cannot act: the step waits (at most 25 s) until he is not charmed; if benilla has no UnitIsCharmed the wait is a no-op"),
            A({"melee": True}, "One holds melee with him again (Swallow let it go): after Two's death he may have evaded to his spot, 8.4 yd off"),
            until("if not trtOK then return true end return trtpa('%s') and CheckInteractDistance('target', 4) and true or false" % CORR, every=0.5, mx=60,
                  c="the Corrupter selected by his full name at any range, and the melee hold walks One in to the fight tick's 28 yd (at most 30 s): Soul "
                    "Corruption's knock-backs in Swallow, with no melee held, leave One beyond it (i3-20261115-144229: 38.4 and 46.4 yd at the step's start, "
                    "the fight tick never selected him, `dw kill aoe=0 swings=3 dies=0`)"), w(0.5),
            until("if not trtOK then return true end trtfg({'%s'}, 0, false, 1100000) return (trtDie['%s'] or 0) >= 1" % (CORR, CORR), every=0.5, mx=120, mk="k",
                  c="FALLBACK, named: the Corrupter has 1000616 hp: `.aoedamage 1100000 10` by the lead from f+45 (the first tick of this loop), so the event reaches its end; "
                    "the swing loop goes on and the count is recorded; mark k at his death line")]
    acts += [w(3.5)] + lread("kr", "return 'dw kill aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' dies=' .. tostring(trtDie['%s'] or 0) .. ' |'" % CORR,
                             "a record, not judged: the FALLBACK blows, the swings and the death count")
    chk = [P_WH(),
           E("%s dies." % CORR, "combat", after="k0", before="kre", mn=1, mx=1,
             quote="TC14 (the kill): exactly one \"Twilight Corrupter dies.\" in the step; the FALLBACK blow, if any, is counted in the record (One's blows came first, so One holds the loot)")]
    s_kill = Step("Kill", "The Corrupter dies: exactly one death line", acts, chk, timeout=240)

    # Loot
    acts = [lua(AUTO_LOOT % ("1", "on"), "the player's loot: take all"), w(0.5),
            until("if not trtOK then return true end return trtpd('%s')" % CORR, every=0.5, mx=16, c="the corpse selected (a client clears the target on a death, so the corpse is picked again)"), w(0.5),
            lua("trtGX = nil trtGY = nil trtGZ = nil if trtOK and trtpd('%s') then SendChatMessage('.gps', 'SAY') return 'dw corpse read' end return 'dw corpse none'" % CORR,
                "FALLBACK, a GM read: the corpse's place (`.gps` reads the selection, the corpse)"),
            until("return trtGX ~= nil or not trtOK", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"),
            lua("if trtOK and trtGX then SendChatMessage(string.format('.go xyz %.1f %.1f %.1f', trtGX, trtGY, trtGZ + 0.5), 'SAY') "
                "return string.format('dw corpse hop %.1f %.1f %.1f', trtGX, trtGY, trtGZ) end return 'dw corpse nohop'",
                "FALLBACK, setup: One onto the corpse. Soul Corruption's knock-back can throw him far off at the kill: in i1-20261115-213240 it came "
                "0.6 s before the death (21:38:48.234, the death 21:38:48.834) and threw him from -10332.6 -489.6 to -10309.8 -493.0, 26 yd away, "
                "and the click was out of range. The judged part is the loot itself"), w(2),
            until("if not trtOK then return true end return trtpd('%s')" % CORR, every=0.5, mx=16, c="the corpse selected again after the hop"), w(0.5),
            A({"click": CORR}, "One right-clicks the Corrupter's corpse (21149 at 100 %, `loot`)"), w(3),
            lua("return trtloot()", "the pending rows confirmed (benilla's LootSlot)"), w(1.5), lua("CloseLoot() return 'closed'"), w(0.5), lua(AUTO_LOOT % ("0", "off")), w(0.5)]
    acts += lread("li", "return 'dw items21149=' .. trtcount(21149)", "a record, not judged: the bag count of the fragment 21149")
    acts += [mark("l")] + status_read("ls", Q_NC, "TC14: the quest as the server holds it after the loot (COMPLETE)")
    chk = [P_WH(),
           E("Quest ID: %d - [COMPLETE]" % Q_NC, "chat", after="ls", before="lse", mn=1,
             quote="TC14 / Q5: One loots 21149 (100 %, `loot:69157`) and with the three fragments of the Setup 8735 is complete: `.quest status` says \"[COMPLETE]\"; D1 (rows: no Corrupter, R1)")]
    s_loot = Step("Loot", "One loots the corpse: 8735 is complete (TC14)", acts, chk, timeout=180)

    # After
    acts = [say(".gm on", "FALLBACK: the hop back to S (the way is 316 yd)"), say(FB_S, "FALLBACK: the hop back to S"), w(6)] + list(GM_OFF) + [w(2)]
    acts += [reset_wh(), walk(TRIG[0], TRIG[1], "TC1: One walks into the trigger as a player with 8735 complete"), mark("a3"), w(6)]
    acts += near_read("af", TRIG[0], TRIG[1], 12, "the lead stands in the trigger's centre")
    acts += lread("a3r", "return trtyes('wh')", "TC1: the whisper's record of the entry with 8735 complete")
    acts += gps_probe("a3p")
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_NC, "FALLBACK, cleanup (not judged): the quest goes"), w(1)]
    for f in FRAGS + (21149,):
        acts += [say(".additem %d -1" % f, "FALLBACK, cleanup (not judged): the fragment goes"), w(0.5)]
    acts += [NO_TARGET]
    chk = [E("Quest ID: %d - [COMPLETE]" % Q_NC, "chat", after="ls", before="lse", mn=1, premise=True, quote="8735 is complete (the Loot step's read); otherwise the trigger's quest gate is not tested and the step cannot be judged"),
           E("dw af ok", "lua", after="af", before="afe", mn=1, premise=True, quote="One stands in the trigger's centre (within 12 yd by `.gps`); otherwise cannot judge"),
           E("dw said wh=no n=0 |", "lua", after="a3r", before="a3re", mn=1,
             quote="TC1: only a living player with 8735 incomplete triggers it (`dw:36-39`): with it complete there is no whisper (equal on both modes once the rows have the quest condition, R1)"),
           F(WH, "chat", after="a3", before="a3pe", quote="TC1: and no whisper line in the chat log from the entry to the end (a `.gps` reply is inside the window)")]
    s_after = Step("After", "With 8735 complete One walks into the trigger again: nothing (TC1)", acts, chk, timeout=240)

    allsteps = finish(setup, [s_gm, s_enter, s_again, s_grove, s_fight, s_swallow, s_kill, s_loot, s_after])
    names = [s.name for s in allsteps[1:]]
    assert names == ["Gm", "Enter", "Again", "Grove", "Fight", "Swallow", "Kill", "Loot", "After"], names
    add("dw-corrupter", "The-Nightmares-Corruption",
        "Duskwood: The Nightmare's Corruption -- the trigger summons the Twilight Corrupter once, with one whisper, and not for a GM; he swallows a slain player's soul (TC1-TC5, TC8-TC10, TC12, TC14)",
        allsteps, 420, SETUP_WHY + "; 8735 and its three fragments by GM (the accept is not the subject), the bot summoned", "n/a",
        "the spots are on open ground: S, the trigger and G have no creature within 45 yd in the offline table (sql/base creature rows of map 0); the Corrupter stands 32 yd from G, outside the "
        "level 60 aggro of about 23 yd; the Grove's own hostiles stand beyond 45 yd",
        {}, [
            "Lead faction: One (Alliance) with Two, grouped. 8735 has no race gate (neutral content), so One leads by default; Two is the second player Creature of Nightmare needs "
            "(the Corrupter must never lose his last foe: the charm clears the charmed player's threat) and the player he kills in the Swallow step. `party = [\"One\", \"Two\"]`, "
            "`group = true`, `[setup]`: `quests_rewarded = [8734]`, `quests_absent = [8735]`. Measures TC1, TC2 (item 5), TC3, TC4, TC5, TC8, TC9, TC10, TC12 (item 1), TC14, Q4, Q5 and W2 "
            "(SHEET 5: Setup, Gm, Enter, Again, Grove, Fight, Swallow, Kill, Loot, After; the trigger 4017, the Corrupter 15625, the fragments 21146-21149). "
            "S is not the SHEET's point 20 yd west of the trigger: that point stands 24 yd higher (z 126, the basin's rim); S is 20 yd south-east on the ramp (z about 94.5), 21.5 yd (3D) from the "
            "centre, outside its radius 10 + the server's 5 yd slop (`MiscHandler.cpp` IsPointInAreaTriggerZone); the client sends the trigger on the walk in, inside 10 yd. FALLBACKs: the "
            "hops (S, G, back to S), god mode, `.quest add`, `.additem`, `.summon Two` (at G, and again in Swallow, up to four times until a read finds her beside One: Soul Corruption knocks the bot under the Grove's floor), the reads, Two's `.god off` / `.modify hp 1 <max>` / `.revive` / `.god on`, One's `.unaura 25806` (a fresh charm on One or on Two taken off, so the next is 35-40 s away) and One's `.combatstop` (off the Corrupter's threat list, so Two is his foe) in Swallow, "
            "`.aoedamage 1100000 10` at the Kill step's start (count recorded). The walks into the trigger, the walk in from G, the fight and the loot are a player's, GM off; the Gm step "
            "is the one GM walk and judges item 5. JUDGED AS FIXED (the module fix fork/1181dev 51470d369, live on i1 / i2 / w2 from build 0123e049; a world on the old module goes red there): Gm (item 5: the trigger does not fire "
            "for a GM), Again (item 5: no second whisper, the whisper only at the summon) and Swallow (item 1: the emote 11270 and Swell of Souls 21307 at a player's death); Enter (the "
            "one whisper) is the fixed module's too. No KNOWN FAILS: the rows of R1 (update 20261118070000) play the trigger, the Corrupter and the swallow on i3 / w1, "
            "so every step is judged on both modes. TC11 (threat after the charm, D5) is recorded only; "
            "item 2 belongs to Stitches. The charm: in Swallow One fights until neither player is charmed, then waits with no swing for a fresh charm on either player, takes it off and makes Two mortal in the free window after it; a charm of either while she is mortal leaves Swallow cannot judge; the party loots free for all (set by One in the Setup: under group loot the epic 21149 went to a roll, i3-20261115-122923); "
            "an evade (the full-heal line) leaves Fight and Swallow cannot judge. Charm and Two's fight are unverified until a first run (SHEET 7.7). About 8-11 min (the wait for a fresh charm is up to 200 s). "
            "RERUN: the Corrupter's corpse decays and the trigger summons one only when none lives within 350 yd; the Setup re-adds 8735 and the fragments.",
        ], companion=["Two"],
        god_off="the second player (a bot) dies to the Twilight Corrupter in the Swallow step so the soul swallow (item 1) can be judged; the lead keeps god mode in every step")


# ---------------------------------------------------------------------------------------------------------------------------------------- dw-stitches
def gated_hop(cmd, c):
    """A hop only when the run got this far (a rows world that never produced the first text has nothing to watch)."""
    return lua("if trtOK then SendChatMessage('.gm on', 'SAY') SendChatMessage('%s', 'SAY') end return 'dw hop'" % cmd, c)


def P_ROAD():
    return E("dw say277=ok", "lua", after="rd", before="rde", mn=1, premise=True,
             quote="the first \"I HUNGER\" was heard (the Road step's read); otherwise Stitches never started and the step cannot be judged")


def P_KILL():
    return E("Stitches dies.", "combat", after="k0", before="kre", mn=1, premise=True,
             quote="Stitches died in the Kill step; otherwise the step cannot be judged")


STATUS_OPEN = "Quest ID: %d - [COMPLETE] - Rewarded: No" % Q_ELLO  # `.quest status`'s main line (Commands.cpp); a bare "[COMPLETE]" also matches 401's chain line


def npc_at(tag, name, pt, r, what, var=None, pre=None):
    """A unit by its full name and its place by `.gps` (the selected unit answers with its own place): 'dw <tag> ok|off d=' when it is alive, out of
    combat and within `r` yd (2D) of a point; with `var` the answer is kept in that Lua variable ('camp' or 'no'), with `pre` that variable is printed."""
    n = esc(name)
    code = ("local d = trtGX and math.sqrt((trtGX - (%.2f)) ^ 2 + (trtGY - (%.2f)) ^ 2) or -1 "
            "local ok = UnitName('target') == '%s' and UnitHealth('target') > 0 and not UnitAffectingCombat('target') and d >= 0 and d <= %d " % (pt[0], pt[1], n, r))
    if var:
        code += "%s = ok and 'camp' or 'no' " % var
    code += "return 'dw %s ' .. (ok and 'ok' or 'off') .. ' d=' .. string.format('%%.1f', d)" % tag
    if pre:
        code += " .. ' pre=' .. tostring(%s)" % pre
    return [lua("trtGX = nil trtGY = nil trtGZ = nil ClearTarget() TargetByName('%s', true) return 'dw sel ' .. tostring(UnitName('target'))" % n,
                "%s selected by the full name (a GM read's target)" % name), w(0.5), mark(tag),
            lua("if UnitName('target') == '%s' then SendChatMessage('.gps', 'SAY') end return 'dw %s gps'" % (n, tag), "FALLBACK, a GM read: %s" % what),
            until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s (none when the name selected nobody)"),
            lua(code, what), w(1), mark(tag + "e")]


def moves(entry, pt):
    """A wire move of `entry` toward a point (rounded to 0.1 yd), in any of its forms."""
    head = "move %d " % entry
    tail = " to %.1f %.1f" % pt
    return head + "run" + tail, [head + f + tail for f in ("walk", "?run", "?walk")]


def card_stitches():
    # ---- Setup
    acts = setup_open(".go creature %d" % ELLO_G, "Lord Ello Ebonlocke's spot in Darkshire (no clear: friendly ground)")
    acts += [pick(ELLO, every=0.5, mx=16), w(0.5)]
    acts += aiinfo_read("ai", "the selected Lord Ello Ebonlocke")
    acts += [NO_TARGET, w(0.5), SELF, w(0.5), say(".quest add %d" % Q_ELLO, "FALLBACK, setup: the quest is the premise, the accept is not played"), w(1)]
    acts += status_read("qs", Q_ELLO, "Q1: 252 as the server holds it (complete, not rewarded: the turn-in is the subject)")
    acts += [mark("sw")] + gps_probe("sg") + [mark("su")]
    acts += list(GM_OFF) + [w(2), lua("trtS0 = GetTime() trtOK = false return 'dw s0 clock'", "the clock of the run, and the gate shut until the first text")]
    chk = [E(STATUS_OPEN, "chat", after="qs", before="qse", mn=1, premise=True,
             quote="Q1: 252 is complete and not rewarded (`.quest status`'s main line; an item-free hand-in), the turn-in the subject; otherwise cannot judge"),
           F("seen 412 ", "wire", after="sw", before="su",
             quote="ST1: no Stitches before the turn-in (the hand-in summons him); a `.gps` reply is inside the window"),
           FERR("s0", "a console error while the Setup plays")]
    chk += aiinfo_checks("ai", ("elloEbonlockeAI", ["CreatureEventAI"]), "Lord Ello Ebonlocke", "CreatureEventAI after R1")
    setup = Step("Setup", "Setup: god mode, the hop to Ello, 252 added", acts, chk, control=True)

    # ---- Turn-in
    acts = near_click(ELLO, ELLO_G, "One right-clicks Lord Ello Ebonlocke (a gossip with 252)", " (252)")
    acts += [until("return trtturnin('%s') == 'reward'" % QT_ELLO, every=0.5, mx=40, mk="t0",
                   c="the dialogs by the quest's title: the gossip's active quest, the progress panel, the reward; mark t0 at the reward"),
             lua("trtT0 = GetTime() return 'dw t0 clock'", "the turn-in's clock"), w(3)]
    acts += status_read("tq", Q_ELLO, "the hand-in: 252 after it")
    acts += [hold_until("trtT0", 75, c="the step holds to t0+75: Cutford's two lines (t0+30 .. +70) are in the log")]
    acts += lread("tc", "return trtsayat('549', trtT0, 25, 80) .. ' ' .. trtsayat('265', trtT0, 25, 80)",
                  "Q3: the two texts against the turn-in's clock, 25 .. 80 s")
    chk = [E("Rewarded: Yes", "chat", after="tq", before="tqe", mn=1,
             quote="the hand-in rewards 252 (`.quest status`'s main line: \"Rewarded: Yes\"), the event's start (ST1)"),
           E("seen 1436 ", "wire", after="t0+28", within=12, mn=1,
             quote="ST2: Cutford (1436) streams in at t0+28 .. t0+40 (252's end script ran); tolerant window"),
           E("dw say265=ok", "lua", after="tc", before="tce", mn=1,
             quote="Q3: Cutford's \"scouts report strange activity\" (265), said by Ello's side, in the monster record at t0+25 .. +80")]
    s_turn = Step("Turn-in", "One hands in 252 to Ello: Cutford comes, then reports (ST2, Q3)", acts, chk, timeout=300)

    # ---- Road
    acts = [until("return trtSay['277'] ~= nil", every=0.5, mx=800, mk="y1",
                  c="the first \"I HUNGER\" (277), at most 400 s after the hand-in: no wait_for, the line may never come on a rows world"),
            lua("return 'dw y1 gate'", "the gate's mark")]
    acts += lread("rd", "trtOK = (trtSay['277'] ~= nil) return trtsayat('277', trtT0, 120, 400) .. ' ok=' .. tostring(trtOK)",
                  "ST4: the first \"I HUNGER\" against the turn-in's clock (120 .. 400 s)")
    chk = [E("dw say277=ok", "lua", after="rd", before="rde", mn=1,
             quote="ST1 / ST4 / ST5: Stitches came and walks: his first \"I HUNGER!\" (277, point 10) comes 120 .. 400 s after the hand-in "
                   "(a run would bring it before t0+70; D6: the rows have no summon and no walk yet, R1)")]
    s_road = Step("Road", "Stitches starts: the first \"I HUNGER\" within 400 s of the hand-in (ST1, ST4)", acts, chk, timeout=520)

    # ---- Say (item 10)
    acts = [hold_until("trtT0", 400, c="the step holds to t0+400 so Ello's repeats are all in the record")]
    acts += lread("sy", "local l = trtTm['63'] local n = l and table.getn(l) or 0 local g = (n >= 2) and (l[2] - l[1]) or 0 "
                        "return 'dw ello63 n=' .. n .. ' gap=' .. string.format('%.0f', g) .. ' ' .. ((n >= 3 and g >= 100 and g <= 140) and 'ok' or 'off')",
                  "EL1 / item 10: how often Ello said \"Undead are crawling all over the land\" (63) since the Setup and the first gap")
    chk = [E("dw ello63 n=", "lua", after="sy", before="sye", mn=1, premise=True, quote="Ello's count was read"),
           E(" ok", "lua", after="sy", before="sye", mn=1,
             quote="EL1 / item 10 (the fixed behaviour): Ello says 63 on the row's timer, at least three times in the run and the first gap 100 .. 140 s; "
                   "fixed in the module (fork/1181dev 51470d369), the rows copy it (R1)")]
    s_say = Step("Say", "Ello repeats his line on the row's timer (EL1, item 10)", acts, chk, timeout=520)

    # ---- Camp
    acts = [until("if not trtOK then return true end return (trtCnt['277'] or 0) >= 2", every=0.5, mx=800, mk="y2",
                  c="the second \"I HUNGER\" (point 29): Stitches is on the road and near the camp"),
            lua("trtY2 = GetTime() return 'dw y2 clock'", "the clock"), mark("ch", "the camp's window opens before the hop: units already there stream in at the arrival"),
            gated_hop(FB_C, "FALLBACK: the hop to the camp's watch spot, 21 yd from Blomberg's summon"), w(8)] + list(GM_OFF) + [w(2), mark("h")]
    acts += [until("if not trtOK then return true end return trtSay['90'] ~= nil", every=0.5, mx=1200, mk="c2",
                   c="the Night Watch's call (90: \"overrun the Night Watch camp\", point 35), at most 600 s: the waypoint clock stops in every fight on the way (ST15)")]
    acts += lread("cr", "local a, b, c = trtSay['89'], trtSay['90'], trtSay['276'] "
                        "return trtsayat('89', trtY2, -5, 200) .. ' spk89=' .. tostring(trtSpk['89']) .. ' | ' .. trtsayat('90', trtY2, -5, 600) "
                        ".. ' spk90=' .. tostring(trtSpk['90']) .. ' | cut276=' .. ((a and b and c and c >= a - 5 and c <= b + 20) and 'ok' or 'off') .. ' ' .. trtyes('66163')",
                  "ST6 / ST9: the crier's 89 and 90 against the road's clock with their speaker, Cutford's 276 between them, Blomberg's 66163 (a record)")
    acts += npc_at("cd", DODDS, DODDS_CAMP, 5, "a record, not judged: the camp state of Watcher Dodds (alive, out of combat, at his camp point)")
    acts += npc_at("cp", PAIGE, PAIGE_CAMP, 5, "a record, not judged: the camp state of Watcher Paige (alive, out of combat, at her camp point)")
    chk = [P_ROAD(),
           E("dw say89=ok", "lua", after="cr", before="cre", mn=1,
             quote="ST6: the Town Crier's \"Rouse and to arms\" (89, point 30) comes after the second \"I HUNGER\""),
           E("spk89=%s " % CRIER, "lua", after="cr", before="cre", mn=1, quote="ST6: the Town Crier speaks it"),
           E("dw say90=ok", "lua", after="cr", before="cre", mn=1, quote="ST6: the crier's \"overrun the Night Watch camp\" (90, point 35)"),
           E("spk90=%s " % CRIER, "lua", after="cr", before="cre", mn=1, quote="ST6: the Town Crier speaks it"),
           E("seen 1001 ", "wire", after="ch", before="cr", mn=1, quote="ST7: Hutchins (1001) is summoned at point 31"),
           E("seen 1000 ", "wire", after="ch", before="cr", mn=1, quote="ST7: Blomberg (1000) is summoned at point 31")]
    for e, pt, who in ((1001, (-10905.52, -374.1), "Hutchins"), (1000, (-10902.21, -375.49), "Blomberg")):
        t, alt = moves(e, pt)
        chk.append(E(t, "wire", any_=alt, after="ch", before="cr", mn=1,
                     quote="ST7: %s runs to his camp point (%.1f, %.1f), his home from there (rounded to 0.1; any move form)" % (who, pt[0], pt[1])))
    for e, pt, who in ((888, DODDS_CAMP, "Dodds"), (499, PAIGE_CAMP, "Paige")):
        t, alt = moves(e, pt)
        chk.append(E(t, "wire", any_=alt, after="ch", before="cr", mn=1,
                     quote="ST8: Blomberg sends %s to the camp point (%.1f, %.1f) (rounded to 0.1; any move form)" % (who, pt[0], pt[1])))
    chk += [E("cut276=ok", "lua", after="cr", before="cre", mn=1,
              quote="ST9: Cutford's \"Beware! Beware!\" (276, at his summon at point 34) is heard between the crier's 89 and 20 s after 90 (point 35)")]
    s_camp = Step("Camp", "At the camp: the crier, Hutchins and Blomberg, Dodds and Paige, Cutford (ST6 .. ST9)", acts, chk, timeout=1150)

    # ---- Darkshire
    acts = [lua("trtC2 = GetTime() return 'dw c2 clock'"), mark("dh0", "Darkshire's window opens before the hop"),
            gated_hop(FB_D, "FALLBACK: the hop to Darkshire's watch spot, 45 yd from Stitches' last point"), w(8)] + list(GM_OFF) + [w(2), mark("dh")]
    acts += [until("if not trtOK then return true end return trtSay['91'] ~= nil", every=0.5, mx=1000, mk="c91", c="the gather call (91), at most 500 s"),
             until("if not trtOK then return true end return trtSay['92'] ~= nil", every=0.5, mx=1000, mk="cz", c="\"The abomination has come\" (92), at most 500 s"),
             lua("trtC3 = GetTime() return 'dw c3 clock'", "the clock")]
    acts += [w(3)] + lread("dr", "return trtnth('277', 3, trtSay['92'], -8, 6) .. ' ' .. trtsayat('91', trtC2, 0, 1000) .. ' ' .. trtyes('92') "
                                 ".. ' spk92=' .. tostring(trtSpk['92']) .. ' |'",
                           "ST5 / ST6 / ST12: the third \"I HUNGER\" against the abomination call, the gather call, the call's speaker")
    chk = [P_ROAD()]
    for e in (1100, 1098, 1099, 1101):
        chk.append(E("seen %d " % e, "wire", after="dh0", before="dre", mn=1, quote="ST10: the Night Watch's %d is summoned at point 39" % e))
    chk.append(E("move 1100 ", "wire", after="dh0", before="dre", mn=1, quote="ST10: the leader, Watcher Selkin (1100), runs his path (a move line)"))
    chk += [E("dw say91=ok", "lua", after="dr", before="dre", mn=1, quote="ST12: the crier's gather call (91) at Selkin's death is in the record"),
            E("dw said 92=yes", "lua", after="dr", before="dre", mn=1, quote="ST6: \"The abomination has come\" (92, point 61)"),
            E("spk92=%s " % CRIER, "lua", after="dr", before="dre", mn=1, quote="ST6: the Town Crier speaks it"),
            E("dw nth277#3=ok", "lua", after="dr", before="dre", mn=1, quote="ST5: the third \"I HUNGER\" (point 61) falls within -8 .. +6 s of the call 92"),
            E("seen 1203 ", "wire", after="dh0", before="dre", mn=1, quote="ST13: Watcher Sarys (1203) is summoned at point 61"),
            E("seen 1204 ", "wire", after="dh0", before="dre", mn=1, quote="ST13: Watcher Corwin (1204) is summoned at point 61")]
    s_dark = Step("Darkshire", "Darkshire gathers, the abomination comes (ST5, ST6, ST10, ST12, ST13)", acts, chk, timeout=1100)

    # ---- Kill
    acts = [mark("k0"), lua("trtAoeN = 0 trtSwN = 0 trtHL = nil trtFg0 = nil return 'dw fight armed'", "the fight's counts start afresh"),
            gated_hop(FB_W, "FALLBACK, named: the hop from D to the road by Stitches' point 64, where the Night Watch meets him, so the fight starts with One "
                      "in it before the watch has killed him. Not a walk: D stands against the south wall of the house between them, and the straight walk "
                      "stopped there on every run (i1-20261115-150138, i1-20261115-134809, w1-20261115-134801: `walk 28.7 yd -> walked 2.2 yd, blocked at "
                      "X -10597.9 Y -1209.4`), 44 yd from Stitches, beyond the fight tick's 28 yd, so One never fought and Aura of Rot never reached him"),
            w(3)] + list(GM_OFF) + [

            lua("trtSa0 = trtst('%s') trtCo0 = trtst('%s') ClearTarget() return 'dw sarys0=' .. trtSa0 .. ' corwin0=' .. trtCo0" % FB_SW,
                "the two watchers before the fight, by their full names: alive, a corpse or gone (a record, ST22's base)"), w(0.5),
            until("if not trtOK then return true end return trtpa('%s')" % STITCHES, every=0.5, mx=24, c="Stitches selected alive"), w(0.5),
            A({"melee": True}, "One holds melee with Stitches the player's way"),
            until("if not trtOK then return true end trtfg({'%s'}, 60, false, 15000) return (trtDie['%s'] or 0) >= 1" % (STITCHES, STITCHES), every=0.5, mx=400, mk="k",
                  c="the swing loop; the FALLBACK `.aoedamage 15000 10` after 60 s of the fight (named, counted); mark k at his death line"),
            lua("trtK = GetTime() return 'dw k clock'", "k's clock"), w(4)]
    acts += lread("wr", "local function r(n, p) if p ~= 'alive' or (trtDie[n] or 0) > 0 then return 'na' end local s = trtst(n) "
                        "if s == 'gone' then return 'ok' end return 'off(' .. s .. ')' end "
                        "local a = r('%s', trtSa0) local b = r('%s', trtCo0) ClearTarget() return 'dw st22 sarys=' .. a .. ' corwin=' .. b .. ' |'" % FB_SW,
                  "ST22: each watcher alive at the fight's start and with no death line of its own is gone 4 s after Stitches' death")
    acts += lread("kr", "return 'dw kill aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' 278=' .. tostring(trtCnt['278'] or 0) "
                        ".. ' ' .. trtsayat('93', trtK, -3, 4) .. ' spk93=' .. tostring(trtSpk['93']) .. ' |'",
                  "the FALLBACK count, the swings and the roars (ST18) recorded; the crier's 93 against the death")
    rot = "spell 3106 by 412 "
    chk = [P_ROAD(),
           E(rot + "hit on player ", "wire", any_=[rot + f + " on player " for f in ("Miss", "Resist", "Dodge", "Parry", "Block", "Evade", "Immune", "Deflect", "Absorb", "Reflect")],
             anchor="attack start by player on 412 ", anchor_log="wire", after="k0", plus=0, within=15, mn=4,
             quote="ST16: Aura of Rot (3106) on One at least four times in 15 s from One's first swing at Stitches (it is cast again every 3 s; any outcome "
                   "counts). The window hangs on One's swing, not on a hit of the aura: One resists most of them (i1-20261115-161059: 16 on One, every one "
                   "`Resist`, no `hit`, so a hit anchor found nothing; w1-20261115-160615: ten `Resist` from 16:24:41.222 before the first `hit` at 16:25:11.572)"),
           E("Stitches dies.", "combat", after="k0", before="kre", mn=1, mx=1,
             quote="ST26: exactly one \"Stitches dies.\" line in the fight (k0 comes right after the call 92 at his point 61: the Night Watch kills him "
                   "56 s after their first blow, i1-20261115-122752)"),
           E("dw say93=ok", "lua", after="kr", before="kre", mn=1, quote="ST21: the crier's \"The beast is slain\" (93) at his death"),
           E("spk93=%s " % CRIER, "lua", after="kr", before="kre", mn=1, quote="ST21: the Town Crier speaks it"),
           E("dw st22 ", "lua", after="wr", before="wre", mn=1, premise=True, quote="the watchers' read came; otherwise cannot judge"),
           F("=off", "lua", after="wr", before="wre",
             quote="ST22: no watcher alive at the fight's start without a death of its own stands after Stitches' death (n/a for one that died or was never there)")]
    s_kill = Step("Kill", "Stitches dies: one death line, the beast is slain, the watchers vanish (ST16, ST21, ST22, ST26)", acts, chk, timeout=700)

    # ---- Again
    acts = [say(".gm on", "FALLBACK: a GM for the hop only"), w(1), say(".go creature %d" % ELLO_G, "FALLBACK: the hop back to Ello's spot from the fight"), w(6)]
    acts += list(GM_OFF) + [w(2)]
    acts += [SELF, w(0.5), say(".quest remove %d" % Q_ELLO, "FALLBACK: the quest again"), w(1), say(".quest add %d" % Q_ELLO, "FALLBACK: the quest again"), w(1),
             say(".additem %d -1" % LETTER,
                 "FALLBACK: the first hand-in's reward goes. Translated Letter from The Embalmer %d is unique (max_count 1), so while One holds it the second "
                 "reward is refused (`CanRewardQuest`): in w1-20261115-160615 and i1-20261115-161059 the reward panel came (mark r2), and `.quest status` read "
                 "\"Rewarded: No\" after it" % LETTER), w(1.5)]
    acts += lread("al", "return 'dw letter=' .. trtcount(%d)" % LETTER, "the bags hold no %d before the second hand-in" % LETTER)
    acts += status_read("aq", Q_ELLO, "252 added again")
    acts += near_click(ELLO, ELLO_G, "One right-clicks Lord Ello Ebonlocke again", " (252, the second time)")
    acts += [until("return trtturnin('%s') == 'reward'" % QT_ELLO, every=0.5, mx=40, mk="r2", c="the second hand-in"), w(2)]
    acts += gps_probe("rp")
    acts += status_read("rq", Q_ELLO, "252 after the second hand-in")
    acts += [w(43), mark("r2z")]
    chk = [P_ROAD(), P_KILL(),
           E(STATUS_OPEN, "chat", after="aq", before="aqe", mn=1, premise=True, quote="252 is complete and not rewarded again; otherwise cannot judge"),
           E("dw letter=0", "lua", after="al", before="ale", mn=1, premise=True,
             quote="One holds no %d (the reward is unique), so the second reward can be taken; otherwise cannot judge" % LETTER),
           E("Rewarded: Yes", "chat", after="rq", before="rqe", mn=1, premise=True, quote="the second hand-in rewarded; otherwise cannot judge"),
           F("seen 1436 ", "wire", after="r2", before="r2z", quote="ST2 / ST3: a second hand-in within 10 min of Stitches' death brings no Cutford (the hook says handled)"),
           F("seen 412 ", "wire", after="r2", before="r2z", quote="ST3: and no second Stitches within 45 s of the hand-in; a `.gps` reply is inside the window")]
    s_again = Step("Again", "A second hand-in within 10 min of the death: no second event (ST2, ST3)", acts, chk, timeout=300)

    allsteps = finish(setup, [s_turn, s_road, s_say, s_camp, s_dark, s_kill, s_again])
    add("dw-stitches", "Translation-to-Ello",
        "Duskwood: Translation to Ello -- the hand-in starts Stitches, the road, the camp and Darkshire; he dies; no second event (ST1 .. ST26, EL1, Q1, Q3, item 10)",
        allsteps, 1320, SETUP_WHY + "; 252 added by GM (the accept is not the subject)", "n/a",
        "Ello's spot, the camp's and Darkshire's watch spots are on open road; Stitches arrives alone",
        {}, [
            "Lead faction: One (Alliance), alone: Darkshire, Lord Ello Ebonlocke and the Night Watch are Alliance content, and 252 is Alliance only "
            "(RequiredRaces 589). `[setup]`: `quests_rewarded = [401]`, `quests_absent = [252]`. Measures ST1 .. ST13, ST16, ST21, ST22, ST26, EL1, Q1, Q3 and item "
            "10 (SHEET 5: Setup, Turn-in, Road, Say, Camp, Darkshire, Kill, Again). FALLBACKs: the hops (Ello, camp, Darkshire, the fight spot by point 64, back to Ello), "
            "god mode, `.quest add` / `.quest remove`, the first reward's letter removed (`.additem 3248 -1`), the reads, `.aoedamage 15000 10` after 60 s (named, counted). The hand-in, the waits, the fight's walk in (the melee hold), the fight "
            "and the second hand-in are a player's, GM off. JUDGED AS FIXED (the module fix fork/1181dev 51470d369, live on i1 / i2 / w2 from build 0123e049; a world on the old module goes red there): Say "
            "(item 10: Ello says 63 on the row's timer). Not met by a run: item 3 (Dodds and Paige sent home at his death): Stitches kills both at the camp before "
            "his death on both modes (w1-20261115-160615 wire 16:16:54.462 `hp- 888 0/1153`, 16:16:59.988 `hp- 499 0/1153`; the Camp read never found either "
            "alive at the camp in seven runs), and a dead watcher respawns at home, so no run shows the fix; the Camp step keeps their read as a record. No KNOWN FAILS: "
            "the rows of R1 (update 20261118070000) summon and walk Stitches on i3 / w1, so every step is judged on both modes. Recorded only: 549 (said "
            "73 yd from Ello), Blomberg's 66163 (a say 30 .. 38 yd from the camp's watch spot), ST18 (the roar, random). Not judged: ST11 and ST19 (U: One is not "
            "on the road, no hardcore character; D9 stays open), ST15, ST24, ST25, ST28 (E), ST17 / item 2 (a fix with no player way to make Aura of Rot fail "
            "in melee reach), ST23 (now item 3, not met by a run, above), ST27 / item 4 (a fix met only by a GM removal of Stitches), ST14 (his stop at point 65: Sarys and Corwin kill him 31 yd short of it on both modes, i1-20261115-122752 and w1-20261115-125331, so no player run reaches it). About 22 min. RERUN: Ello summons "
            "no second Stitches for 10 min after the last death (ST3), so a rerun waits 10 min; on a world with the old module Dodds and Paige stood at the camp "
            "until a restart.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- dw-felstrom
def card_felstrom():
    acts = setup_open(".go creature %d" % FELS_G, "Commander Felstrom's spot (no clear: a clear would kill him; his guards 19-21 yd away may pull, god mode, recorded)")
    acts += [lua("TargetByName('%s', true) if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') end return 'dw respawn check'" % (FELS, FELS),
                 "FALLBACK: a dead Commander is respawned (a rerun)"), w(3), pick(FELS, every=0.5, mx=16), w(0.5)]
    acts += aiinfo_read("ai", "the selected Commander Felstrom")
    acts += [lua("return 'dw fels0=' .. ((UnitName('target') == '%s' and UnitHealth('target') > 0) and 'alive' or 'none')" % FELS, "the subject read"), w(1), mark("f0"),
             NO_TARGET, w(0.5)] + list(GM_OFF) + [w(2)]
    chk = [E("dw fels0=alive", "lua", after="ai", before="f0", mn=1, premise=True, quote="Commander Felstrom stands alive at the Setup's end; otherwise cannot judge"),
           FERR("s0", "a console error while the Setup plays")]
    chk += aiinfo_checks("ai", ("npc_commander_felstromAI", ["CreatureEventAI"]), "Commander Felstrom", "CreatureEventAI after R1")
    setup = Step("Setup", "Setup: god mode, the hop to Commander Felstrom", acts, chk, control=True)

    # ---- Down
    acts = [lua("trtAoeN = 0 trtSwN = 0 trtHL = nil trtFg0 = nil return 'dw fight armed'", "the fight's counts start afresh"),
            until("return trtpa('%s')" % FELS, every=0.5, mx=24, c="Commander Felstrom selected alive"), w(0.5),
            A({"melee": True}, "One holds melee with him the player's way"),
            until("trtfg({'%s'}, nil, false) return trtHL ~= nil and GetTime() - trtHL < 3" % FELS, every=0.5, mx=120, c="the swing loop until a blow of One's lands"),
            A({"melee": False}, "One stops the swing: the lab takes him to 9 % with one `.damage` in its spell form"),
            lua("local p = UnitHealth('target') local m = UnitHealthMax('target') local n = 0 "
                "if m == 100 then n = math.floor((p - 9) / 100 * %d) else n = p - math.floor(m * 9 / 100) end if n < 1 then n = 1 end "
                "SendChatMessage('.damage ' .. n .. ' 1 %d', 'SAY') trtD = GetTime() return 'dw down hp=' .. p .. ' max=' .. m .. ' dmg=' .. n" % (MAXHP_FELS, GM_HIT_SPELL),
                "FALLBACK, named: one `.damage <n> 1 %d` that leaves 9 %% of his health, read from UnitHealth / UnitHealthMax (benilla gives a hostile's health in "
                "points, 1306 of 1382 in i3-20261115-121930; a client that gives a percent reads 100 as the max, and %d hp is then the scale). The spell form "
                "(Smite, holy) opens no swing of One's: the plain `.damage N` is a melee hit whose attacker-state update starts One's swing again, and his "
                "blows killed him 0.8 s into 3488's 3 s cast (i3-20261115-150406 wire 15:06:15.249 `attack start by player on 771`, 15:06:16.062 "
                "`melee by player on 771 156`, `hp- 771 0/1382`; i2-20261115-145137 the same), so no copy came" % (GM_HIT_SPELL, MAXHP_FELS)),
            mark("d"), w(6)]
    chk = [E("seen 771 ", "wire", after="d", within=5, mn=1, per_unit=True,
             quote="FE1 / FE2: at about 9 % a second Commander Felstrom (771) streams in within d..d+5: the copy after 3488's 3 s cast, not triggered "
                   "(`dw:320-342`: `true` is CF_INTERRUPT_PREVIOUS, and `CreatureAI.cpp:168` casts triggered only with CF_TRIGGERED), on both modes (D10 equal)")]
    s_down = Step("Down", "Commander Felstrom taken to 9 %: his copy appears after the cast (FE1, FE2)", acts, chk, timeout=240)

    # ---- Body
    acts = [mark("l0"),
            until("return trtni('%s', 'first', %d)" % (FELS, FELS_G), every=1, mx=20,
                  c="FALLBACK, a GM read: the nearest corpse of the name (One stands at the first body) is picked and read by `.npc info` until the first body (DB guid %d) is the one read" % FELS_G),
            mark("l")]
    acts += lread("lw", "local ok = trtNG == %d and trtNDF return 'dw body=' .. (ok and 'dead' or 'none') .. ' g=' .. tostring(trtNG) .. ' df=' .. tostring(trtNDF) "
                        ".. ' loot=' .. (ok and (math.mod(trtNDF, 2) == 1 and 'yes' or 'no') or 'none') .. ' |'" % FELS_G,
                  "FE2 / FE3 / D11: the first body's `.npc info`: dead, and its dynamic flags' lootable bit (1)")
    chk = [E("dw body=dead", "lua", after="lw", before="lwe", mn=1,
             quote="FE2: the first Commander (DB guid %d) is a corpse after the copy came (3488 kills the caster)" % FELS_G),
           F("loot=yes", "lua", after="lw", before="lwe", when=["dw body=dead"], when_log="lua",
             quote="FE3 / D11 (both modes): the first body is not lootable (killer 771, its loot recipient cleared on both modes: the rows SET_LOOT_BLOCK with the core flag datalong2, update 20261118320000); a click on it would "
                   "find no service and stop the run, so the lootable flag is read instead")]
    s_body = Step("Body", "The first body is dead and cannot be looted (FE2, FE3, D11)", acts, chk, timeout=240)

    # ---- Copy
    acts = [mark("k0"),
            until("return trtpe('%s')" % FELS, every=0.5, mx=24,
                  c="the living copy selected by the enemy cycler (TAB): a name pick takes the nearest of the name, the first body, every time "
                    "(i2-20261115-155253, 14:55:44-46: `by-name ... guid 0xf130000303001406 (exact, 2.1 yd)` on every pick, the copy 0xf1300003037a166c "
                    "never; the copy was selected only when its blow on One, with no target, selected it)"), w(0.5),
            A({"melee": True}, "One holds melee with the copy"),
            until("if not trtpe('%s') then return false end trtfg({'%s'}, nil, false) return trtHL ~= nil and GetTime() - trtHL < 3" % (FELS, FELS), every=0.5, mx=120,
                  c="the swing loop until a blow of One's lands (the copy kept selected by the cycler, never by name)"),
            lua("SendChatMessage('.aoedamage 2000 10', 'SAY') trtAoeN = (trtAoeN or 0) + 1 return 'dw aoe sent'",
                "FALLBACK, named: the copy has %d hp: one `.aoedamage 2000 10` at the first blow (counted); the body is dead and the guards are 19 yd away" % MAXHP_FELS),
            until("return (trtDie['%s'] or 0) >= 1" % FELS, every=0.25, mx=240, mk="kb",
                  c="the copy's death line; mark kb. No pick while it is waited for: the death deselects the copy and keeps it as the last target, which a "
                    "pick of anything else would overwrite"),
            lua("trtNG = nil trtNDF = nil trtNQ = nil return 'dw read reset'", "the Body step's `.npc info` read goes, so only a reply of this step counts"), w(1),
            until("return trtnl('%s')" % FELS, every=0.5, mx=40,
                  c="FALLBACK, a GM read: the copy's corpse selected again as the last target (TargetLastTarget) and read by `.npc info` on the next tick")]
    acts += lread("kc", "local ok = trtNG and trtNG ~= %d and trtNDF return 'dw copy ' .. (ok and ('g=' .. trtNG .. ' loot=' .. (math.mod(trtNDF, 2) == 1 and 'yes' or 'no')) or 'none') "
                        ".. ' read=' .. tostring(trtNG) .. ' aoe=' .. tostring(trtAoeN or 0) .. ' swings=' .. tostring(trtSwN or 0) .. ' |'" % FELS_G,
                  "FE7: the copy's corpse by `.npc info` (its lootable bit); the FALLBACK count and the swings recorded")
    chk = [E("Commander Felstrom dies.", "combat", after="k0", before="kce", mn=1, mx=1,
             quote="FE7: exactly one \"Commander Felstrom dies.\" line at the copy's death (the first death is before k0, in Down)"),
           E("dw copy g=", "lua", after="kc", before="kce", mn=1, premise=True, quote="the copy's corpse was read; otherwise cannot judge"),
           E(" loot=yes", "lua", after="kc", before="kce", mn=1,
             quote="FE7: the copy's corpse is lootable (its dynamic flags' lootable bit; a click by name could pick the first body, which shares the name)")]
    s_copy = Step("Copy", "The copy dies: one death line, its corpse is lootable (FE7)", acts, chk, timeout=400)

    allsteps = finish(setup, [s_down, s_body, s_copy])
    add("dw-felstrom", "Commander-Felstrom",
        "Duskwood: Commander Felstrom -- at 9 % he leaves a body and a copy; the body cannot be looted, the copy can (FE1, FE2, FE3, FE7, D10, D11)",
        allsteps, 240, SETUP_WHY, "n/a",
        "Felstrom stands with skeleton guards 19-21 yd away; they may pull (god mode, recorded)",
        {}, [
            "Lead faction: One (Alliance), alone: Duskwood's Commander Felstrom is a neutral hostile boss and no quest gates him. `[setup]`: empty. Measures FE1, FE2, FE3, FE7, "
            "D10 and D11 (SHEET 5: Setup, Down, Body, Copy). FALLBACKs: the hop, god mode, a `.respawn` for a dead Commander, `.damage <n> 1 585` (the spell form, no swing of One's) to about 9 %, `.aoedamage 2000 10` at "
            "the copy's first blow (counted), the `.npc info` reads of the corpses. The blows are a player's. No module fix touches Felstrom: the cards judge the C++ "
            "behaviour, and the rows must equal it (D10: the resurrection keeps its cast time on both modes, equal; D11: the first body unlootable, the rows' SET_LOOT_BLOCK of R1, update 20261118070000, its recipient cleared by update 20261118320000). "
            "KNOWN FAILS: none. Body's loot recipient is now cleared on both modes (the C++ at the first death; the rows' SET_LOOT_BLOCK with the core flag datalong2, update 20261118320000), so every step is judged on both modes. Not judged: FE4 (E: equal by reading), "
            "FE5 (U: a null killer, no effect a client shows), FE6 (E). The two corpses share a name, so neither is clicked: each is told apart by its guid in `.npc info` "
            "and its lootable flag read. About 4 min.",
        ])


# ---------------------------------------------------------------------------------------------------------------------------------------- output
ROWS_UPDATES = ["rows:20261118070000", "rows:20261118320000"]
ROWS_UPDATES_BY_CARD = {"dw-stitches": ["rows:20261118480000"]}


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Duskwood/dw_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Duskwood/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with the module loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the quest dialogs, the walks, the uses, the gossips, the fights, the loot and the turn-ins where the flow can be played; GM only for the setup "
             "(`.gm`, `.god`, `.go` to the place) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.quest status`, `.gps`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    if c.companion:
        L.append("companion = [%s]   # the bots of the party; the runner's group step brings them in and groups them"
                 % ", ".join('{ name = "%s", role = "dps" }' % n for n in c.companion))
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
    L.append('family = "dw"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Duskwood"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-zone-duskwood/",')
    L.append("]")
    L.append('dungeon = "Duskwood"')
    L.append("depends = [")
    for d in ["core:modules/mod-zone-duskwood/", "trt:crates/trt/"] + ROWS_UPDATES + ROWS_UPDATES_BY_CARD.get(c.cid, []):
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-zone-duskwood"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("reload = false")
    L.append("needs_two_bot = %s" % ("true" if c.companion else "false"))
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = %s" % tv(c.party))
    L.append("group = %s" % ("true" if c.companion else "false"))
    L.append("")
    if c.setup_q[0] or c.setup_q[1]:
        L.append("[setup]")
        L.append("quests_rewarded = %s" % tv(c.setup_q[0]))
        L.append("quests_absent = %s" % tv(c.setup_q[1]))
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


CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, companion=None, god_off=None):
        self.cid, self.dir, self.title, self.steps, self.est = cid, group, title, steps, est
        self.party = [LEAD] + list(companion or [])
        self.companion = companion or []
        self.trash, self.setup_why, self.trash_why, self.expect_fail, self.header = trash, setup_why, trash_why, expect_fail, header
        self.timeout = timeout_of(est)
        self.setup_q = SETUP_Q.get(cid, ([], []))
        self.god_off = god_off


SETUP_Q = {
    "dw-corrupter": ([8734], [8735]),
    "dw-stitches": ([401], [252]),
    "dw-felstrom": ([], []),
}


def add(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, companion=None, god_off=None):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, trash, trash_why, expect_fail, header, companion, god_off))


def main():
    card_corrupter()
    card_stitches()
    card_felstrom()
    for c in CARDS:
        put(os.path.join(HERE, c.dir, c.cid, "card.toml"), render(c))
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
